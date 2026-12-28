// ---------------------------------------------------------------------------
// La fiche App Store remplie toute seule (outils/ios/fiche-appstore.mjs),
// contre un faux App Store Connect tenu en mémoire. Aucun réseau, aucune clé.
//
//     node test/fiche-appstore.test.js
//     ASC_SPEC=openapi.oas.json node test/fiche-appstore.test.js
//
// Avec ASC_SPEC — la description officielle de l'API, à télécharger chez Apple
// (developer.apple.com, « App Store Connect API », OpenAPI) —, chaque requête
// est en plus vérifiée contre son schéma : adresse, paramètres, corps.
// ---------------------------------------------------------------------------
import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { AGE, API, PAGES, PAYS_EXCLUS, captureDeLAchat, client, lireLaCle, notesPourLExamen, remplir, texteDeLaPage } from '../outils/ios/fiche-appstore.mjs';
import { MAGASIN_ESSAI, PRODUITS_APPLE, magasinDEssai } from '../outils/ios/achats/produits.mjs';
import { IDENTIFIANT } from '../js/edition.js';

const RACINE = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
let failures = 0;
const check = (nom, ok, extra = '') => { console.log(`${ok ? 'OK  ' : 'FAIL'}  ${nom}${extra ? ` (${extra})` : ''}`); if (!ok) failures++; };
const egal = (a, b) => JSON.stringify(a) === JSON.stringify(b);

// --- La description officielle, si elle est là ----------------------------------------------
const SPEC = process.env.ASC_SPEC ? JSON.parse(fs.readFileSync(process.env.ASC_SPEC, 'utf8')) : null;
const ecarts = [];
function conforme(schema, valeur, ou) {
  if (schema.$ref) return conforme(schema.$ref.split('/').slice(1).reduce((o, k) => o[k], SPEC), valeur, ou);
  if (valeur === null) { if (!schema.nullable) ecarts.push(`${ou} : null refusé`); return; }
  if (schema.oneOf) {   // (les objets « included » : celui du bon type)
    const s = schema.oneOf.map((x) => (x.$ref ? SPEC.components.schemas[x.$ref.split('/').pop()] : x)).find((x) => x.properties.type.enum.includes(valeur.type));
    if (!s) ecarts.push(`${ou} : type ${valeur.type} inattendu`); else conforme(s, valeur, ou);
    return;
  }
  if (schema.enum && !schema.enum.includes(valeur)) ecarts.push(`${ou} : « ${valeur} » n'est pas une valeur permise`);
  const type = Array.isArray(valeur) ? 'array' : Number.isInteger(valeur) && schema.type === 'integer' ? 'integer' : typeof valeur;
  if (schema.type && schema.type !== type) { ecarts.push(`${ou} : ${type} au lieu de ${schema.type}`); return; }
  if (type === 'array') valeur.forEach((x, i) => conforme(schema.items, x, `${ou}[${i}]`));
  if (type === 'object') {
    for (const k of schema.required || []) if (!(k in valeur)) ecarts.push(`${ou} : « ${k} » manque`);
    for (const [k, v] of Object.entries(valeur)) if (!schema.properties || !schema.properties[k]) ecarts.push(`${ou} : « ${k} » inconnu`); else conforme(schema.properties[k], v, `${ou}.${k}`);
  }
}
function verifier(methode, url, corps) {
  if (!SPEC) return;
  const chemin = Object.keys(SPEC.paths).find((p) => SPEC.paths[p][methode.toLowerCase()] && new RegExp(`^${p.replace(/\{[^}]+\}/g, '[^/]+')}$`).test(url.pathname));
  if (!chemin) { ecarts.push(`${methode} ${url.pathname} n'existe pas`); return; }
  const op = SPEC.paths[chemin][methode.toLowerCase()];
  for (const [k, v] of url.searchParams) {
    const p = (op.parameters || []).find((x) => x.name === k);
    if (!p) { ecarts.push(`${chemin} : paramètre « ${k} » inconnu`); continue; }
    if (p.schema.maximum && Number(v) > p.schema.maximum) ecarts.push(`${chemin} : ${k}=${v}, au plus ${p.schema.maximum}`);
    if (p.schema.items && p.schema.items.enum) for (const x of v.split(',')) if (!p.schema.items.enum.includes(x)) ecarts.push(`${chemin} : ${k}=${x} n'est pas permis`);
  }
  if (corps) conforme(op.requestBody.content['application/json'].schema, corps, `${methode} ${chemin}`);
}

// --- Le faux App Store Connect ----------------------------------------------------------------
const PAIR = crypto.generateKeyPairSync('ec', { namedCurve: 'P-256' });
/**
 * Tient les objets en mémoire : `type` → id → { attributes, liens }. Refuse
 * comme Apple ce qui casse un vrai passage : un champ obligatoire absent, un
 * doublon de langue, un nom pris, une image confirmée sans ses octets.
 */
function fauxApple({ app = true, nomsPris = [], refuser = () => null, pays = ['FRA', 'USA', 'DEU', 'CHN', 'VNM'] } = {}) {
  const objets = {}, journal = [], octets = {};
  let n = 0;
  const poser = (type, attributes, liens = {}, id = `${type}-${++n}`) => { (objets[type] ||= new Map()).set(id, { type, id, attributes: { ...attributes }, liens: { ...liens } }); return objets[type].get(id); };
  const de = (type, f = () => true) => [...(objets[type] || new Map()).values()].filter(f);
  const vue = (o) => ({ type: o.type, id: o.id, attributes: o.attributes, relationships: Object.fromEntries(Object.entries(o.liens).map(([k, v]) => [k, { data: Array.isArray(v) ? v : v && { type: v.type, id: v.id } }])) });
  for (const p of pays) poser('territories', { currency: 'EUR' }, {}, p);
  if (app) {
    const a = poser('apps', { name: 'Au doigt et à l’œil', bundleId: IDENTIFIANT, primaryLocale: 'fr-FR', contentRightsDeclaration: null }, {}, 'app');
    poser('appInfos', { state: 'PREPARE_FOR_SUBMISSION' }, { app: a }, 'info');
    poser('appInfoLocalizations', { locale: 'fr-FR', name: 'Au doigt et à l’œil', subtitle: null, privacyPolicyUrl: null }, { appInfo: { type: 'appInfos', id: 'info' } });
    poser('ageRatingDeclarations', {}, { appInfo: { id: 'info' } });
    poser('appStoreVersions', { versionString: '1.0', platform: 'IOS', appVersionState: 'PREPARE_FOR_SUBMISSION', copyright: null, releaseType: 'AFTER_APPROVAL' }, { app: a }, 'version');
    poser('appStoreVersionLocalizations', { locale: 'fr-FR' }, { appStoreVersion: { type: 'appStoreVersions', id: 'version' } });
    poser('appAssetLibraries', {}, { app: a }, 'rayon');
    for (const [i, x] of ['0.0', '0.99'].entries()) poser('appPricePoints', { customerPrice: x }, {}, `gratuit-${i}`);
  }
  const PRIX = ['0.99', '2.99', '4.99', '9.99', '19.99', '49.99', '5.99'];
  const erreur = (status, detail, pointer) => ({ ok: false, status, corps: { errors: [{ status: String(status), detail, source: pointer ? { pointer } : undefined }] } });
  const ENFANTS = {   // GET /v?/parents/{id}/enfants : quel type, par quel lien
    'apps/appInfos': ['appInfos', 'app'], 'appInfos/appInfoLocalizations': ['appInfoLocalizations', 'appInfo'], 'apps/appStoreVersions': ['appStoreVersions', 'app'],
    'appStoreVersions/appStoreVersionLocalizations': ['appStoreVersionLocalizations', 'appStoreVersion'], 'apps/inAppPurchasesV2': ['inAppPurchases', 'app'],
    'inAppPurchases/versions': ['inAppPurchaseVersions', 'inAppPurchase'], 'inAppPurchaseVersions/localizations': ['inAppPurchaseLocalizations', 'version'],
    'appAssetLibraries/images': ['appAssetLibraryImages', 'assetLibrary'], 'appStoreVersionLocalizations/placements': ['appAssetLibraryPlacements', 'appStoreVersionLocalization'],
  };
  const UNIQUES = {   // la même chose, quand il n'y en a qu'un
    'appInfos/ageRatingDeclaration': ['ageRatingDeclarations', 'appInfo'], 'appStoreVersions/appStoreReviewDetail': ['appStoreReviewDetails', 'appStoreVersion'], 'apps/assetLibrary': ['appAssetLibraries', 'app'],
    'apps/appPriceSchedule': ['appPriceSchedules', 'app'], 'apps/appAvailabilityV2': ['appAvailabilities', 'app'], 'inAppPurchases/iapPriceSchedule': ['inAppPurchasePriceSchedules', 'inAppPurchase'],
    'inAppPurchases/inAppPurchaseAvailability': ['inAppPurchaseAvailabilities', 'inAppPurchase'], 'inAppPurchases/appStoreReviewScreenshot': ['inAppPurchaseAppStoreReviewScreenshots', 'inAppPurchaseV2'],
  };
  function repondre(methode, url, corps) {
    const [, , type, id, enfant] = url.pathname.split('/');
    const refus = refuser(methode, url, corps);
    if (refus) return erreur(refus, 'refusé pour l’essai');
    if (methode === 'GET') {
      const page = (liste, included) => ({ ok: true, status: 200, corps: { data: liste.map(vue), included, links: {} } });
      if (type === 'apps' && !id) return page(de('apps', (a) => a.attributes.bundleId === url.searchParams.get('filter[bundleId]')));
      if (type === 'territories') return page(de('territories'));
      if (type === 'builds') return page(de('builds'));
      if (type === 'appAssetLibraryRefData') {
        return { ok: true, status: 200, corps: { data: [{ type, id: '1', attributes: {
          imageSpecs: [{ specId: 'petit', dimensions: { minWidth: 1290, maxWidth: 1290, minHeight: 2796, maxHeight: 2796 } }, { specId: 'grand', dimensions: { minWidth: 1320, maxWidth: 1320, minHeight: 2868, maxHeight: 2868 } }],
          placementProfileGroups: [{ placementProfileGroupId: 'MAC_PROFILE', platform: 'MAC_OS' }, { placementProfileGroupId: 'IPHONE_VIEUX', platform: 'IOS' }, { placementProfileGroupId: 'IPHONE_GRAND', platform: 'IOS' }],
          placementTypes: [{ placementTypeId: 'APP_PREVIEW', specMappings: [] }, { placementTypeId: 'APP_SCREENSHOT', specMappings: [{ placementGroupId: 'MAC_PROFILE', specs: ['grand'] }, { placementGroupId: 'IPHONE_VIEUX', specs: ['autre'] }, { placementGroupId: 'IPHONE_GRAND', specs: ['petit', 'grand'] }] }],
        } }], links: {} } };
      }
      if (enfant === 'pricePoints') return page(PRIX.map((x) => ({ type: 'inAppPurchasePricePoints', id: `${id}-${x}`, attributes: { customerPrice: x }, liens: {} })));
      if (enfant === 'appPricePoints') return page(de('appPricePoints'));
      if (enfant === 'manualPrices') {
        const point = objets.inAppPurchasePriceSchedules.get(id).point;
        const prix = [['ancien', { startDate: null, endDate: '2026-01-01' }, `${id}-vieux`, '5.99'], ['actuel', { startDate: '2026-01-01', endDate: null }, point, point.split('-').pop()]];
        return page(prix.map(([x, attributes, p]) => ({ type: 'inAppPurchasePrices', id: x, attributes, liens: { inAppPurchasePricePoint: { type: 'inAppPurchasePricePoints', id: p } } })), prix.map(([, , p, x]) => ({ type: 'inAppPurchasePricePoints', id: p, attributes: { customerPrice: x } })));
      }
      if (enfant === 'build') { const b = objets.appStoreVersions.get(id).liens.build; return b ? { ok: true, status: 200, corps: { data: b } } : erreur(404, 'rien'); }
      const plusieurs = ENFANTS[`${type}/${enfant}`], un = UNIQUES[`${type}/${enfant}`];
      if (plusieurs) {
        let liste = de(plusieurs[0], (o) => o.liens[plusieurs[1]] && o.liens[plusieurs[1]].id === id);
        if (enfant === 'placements') { liste = liste.sort((a, b) => a.rang - b.rang); return page(liste, liste.map((o) => vue(objets.appAssetLibraryImages.get(o.liens.image.id)))); }
        return page(liste);
      }
      if (un) { const o = de(un[0], (x) => x.liens[un[1]] && x.liens[un[1]].id === id)[0]; return o ? { ok: true, status: 200, corps: { data: vue(o) } } : erreur(404, 'rien'); }
      return erreur(500, `faux App Store Connect : ${url.pathname} n'est pas prévu`);
    }
    if (methode === 'DELETE') { objets[type].delete(id); return { ok: true, status: 204 }; }
    const { data } = corps, attributes = data.attributes || {}, liens = Object.fromEntries(Object.entries(data.relationships || {}).map(([k, v]) => [k, v.data]));
    if ('name' in attributes && type === 'appInfoLocalizations' && nomsPris.includes(attributes.name)) return erreur(409, 'The app name you entered is already being used.', '/data/attributes/name');
    if (methode === 'PATCH') {
      if (data.id !== id) return erreur(409, 'identifiant différent');
      const o = objets[type].get(id);
      if (attributes.uploaded && (octets[id] || Buffer.alloc(0)).length !== o.attributes.fileSize) return erreur(409, 'image incomplète');
      const { uploaded, ...reste } = attributes;
      Object.assign(o.attributes, reste, uploaded ? { state: 'PREPARE_FOR_SUBMISSION' } : {}); Object.assign(o.liens, liens);
      return { ok: true, status: 200, corps: { data: vue(o) } };
    }
    if (attributes.locale && de(type, (o) => o.attributes.locale === attributes.locale && Object.entries(liens).some(([k, v]) => o.liens[k] && o.liens[k].id === v.id)).length) return erreur(409, 'cette langue existe déjà');
    if (type === 'inAppPurchases' && de(type, (o) => o.attributes.productId === attributes.productId).length) return erreur(409, 'cet identifiant existe déjà');
    if (type === 'appAssetLibraryPlacementOrderingRequests') { liens.orderedPlacements.forEach((x, i) => { objets.appAssetLibraryPlacements.get(x.id).rang = i; }); return { ok: true, status: 201, corps: { data: { type, id: 'ordre' } } }; }
    const o = poser(type, attributes, liens);
    if (/Images$|Screenshots$/.test(type)) o.attributes.uploadOperations = [[0, 1000], [1000, attributes.fileSize - 1000]].map(([offset, length]) => ({ method: 'PUT', url: `https://depot.exemple/${o.id}`, offset, length, requestHeaders: [{ name: 'Content-Type', value: 'image/jpeg' }] }));
    if (type === 'appAssetLibraryPlacements') o.rang = 1000 + n;
    if (type === 'inAppPurchaseVersions') o.attributes.state = 'PREPARE_FOR_SUBMISSION';
    if (type === 'inAppPurchasePriceSchedules') { o.point = corps.included[0].relationships.inAppPurchasePricePoint.data.id; for (const x of de(type, (y) => y !== o && y.liens.inAppPurchase.id === liens.inAppPurchase.id)) objets[type].delete(x.id); }
    if (type === 'appAvailabilities') o.pays = corps.included.map((x) => x.relationships.territory.data.id);
    return { ok: true, status: 201, corps: { data: vue(o) } };
  }
  const demander = async (adresse, { method, headers, body }) => {
    const url = new URL(adresse);
    if (url.hostname === 'depot.exemple') { const id = url.pathname.slice(1); octets[id] = Buffer.concat([octets[id] || Buffer.alloc(0), body]); return { ok: !headers.authorization, status: 200 }; }
    const corps = body ? JSON.parse(body) : null;
    verifier(method, url, corps);
    journal.push({ methode: method, chemin: url.pathname, corps, jeton: headers.authorization });
    const r = repondre(method, url, corps);
    return { ok: r.ok, status: r.status, json: async () => r.corps, text: async () => JSON.stringify(r.corps) };
  };
  const api = client({ cle: PAIR.privateKey, idDeCle: 'CLE', emetteur: 'EMETTEUR', demander, attendre: async () => {} });
  return { api, journal, octets, objets, de, poser, ecritures: () => journal.filter((x) => x.methode !== 'GET') };
}

// ---------------------------------------------------------------------------------------------
console.log('--- La clé et le jeton ---');
{
  const pem = PAIR.privateKey.export({ type: 'pkcs8', format: 'pem' });
  const pareille = (k) => egal(k.export({ format: 'jwk' }), PAIR.privateKey.export({ format: 'jwk' }));
  check('la clé se lit telle qu’Apple la donne, recollée sur une ligne par un téléphone, ou en base64',
    pareille(lireLaCle(pem)) && pareille(lireLaCle(pem.replace(/\n/g, ' '))) && pareille(lireLaCle(Buffer.from(pem).toString('base64'))));
  const a = fauxApple(); await a.api('GET', '/v1/territories?limit=200');
  const [tete, corps, signature] = a.journal[0].jeton.replace('Bearer ', '').split('.');
  const lu = (x) => JSON.parse(Buffer.from(x, 'base64url').toString()), c = lu(corps);
  check('le jeton est celui qu’Apple attend : ES256, bon public, vingt minutes au plus, signature juste',
    egal(lu(tete), { alg: 'ES256', kid: 'CLE', typ: 'JWT' }) && c.aud === 'appstoreconnect-v1' && c.iss === 'EMETTEUR' && c.exp - c.iat <= 1200
    && crypto.verify('sha256', Buffer.from(`${tete}.${corps}`), { key: PAIR.publicKey, dsaEncoding: 'ieee-p1363' }, Buffer.from(signature, 'base64url')));
}

console.log('\n--- Ce qu’on enverra tient dans les limites d’Apple ---');
{
  const long = [];
  const max = (quoi, texte, n, min = 1) => { if (!texte || [...texte].length > n || [...texte].length < min) long.push(`${quoi} : ${texte ? [...texte].length : 'absent'}/${n}`); };
  for (const page of PAGES) { const t = texteDeLaPage(page); max(`${page.locale} nom`, t.nom, 30, 2); max(`${page.locale} sous-titre`, t.sousTitre, 30); max(`${page.locale} promo`, t.promo, 170); max(`${page.locale} mots-clés`, t.motsCles, 100); max(`${page.locale} description`, t.description, 4000, 10); }
  for (const p of PRODUITS_APPLE) for (const l of ['fr', 'en', 'es']) { max(`${p.produit} nom ${l}`, p.noms[l], 30, 2); max(`${p.produit} phrase ${l}`, p.phrases[l], 45); }
  for (const p of PRODUITS_APPLE) { max(`${p.produit} référence`, p.reference, 64, 2); max(`${p.produit} note`, p.note, 4000); }
  max('notes pour l’examinateur', notesPourLExamen(), 4000);
  check('noms, textes, mots-clés, achats, notes', long.length === 0, long.join(' ; '));
  check('chaque pays a ses mots-clés : deux pages de la même langue ne cherchent pas la même chose', new Set(PAGES.map((p) => texteDeLaPage(p).motsCles)).size === PAGES.length && PAGES.every((p) => { const m = texteDeLaPage(p).motsCles.split(','); return new Set(m).size === m.length && m.every((x) => x === x.trim()); }));
  check('la page britannique a l’orthographe britannique', /armour/.test(texteDeLaPage(PAGES[3]).description) && !/\b(armor|colors)\b/.test(texteDeLaPage(PAGES[3]).description));
  check('les captures des achats sont là', PRODUITS_APPLE.every((p) => fs.existsSync(captureDeLAchat(p))));
  check('la fiche dit qu’il y a des achats, et les notes disent où ils sont', PAGES.every((p) => /achats facultatifs|optional purchases|compras opcionales/i.test(texteDeLaPage(p).description)) && /in-app purchases/i.test(notesPourLExamen()) && !/no in-app purchases/i.test(notesPourLExamen()) && /Restore my purchases/.test(notesPourLExamen()));
  check('le magasin d’essai du simulateur vend les mêmes achats que la fiche', fs.readFileSync(MAGASIN_ESSAI, 'utf8') === magasinDEssai());
}

console.log('\n--- Avant que l’app existe ---');
{
  const a = fauxApple({ app: false }), r = await remplir({ api: a.api, ecrire: true });
  check('rien n’est écrit, et la première chose à faire est dite', a.ecritures().length === 0 && r.echecs.length === 0 && /Créer l'app/.test(r.reste[0]) && r.reste[0].includes(IDENTIFIANT));
}

console.log('\n--- Un premier passage ---');
{
  const a = fauxApple();
  const essai = await remplir({ api: a.api });
  check('sans --ecrire : tout est annoncé, rien n’est touché', a.ecritures().length === 0 && essai.faits.length > 20 && essai.echecs.length === 0, `${essai.faits.length} choses, ${essai.echecs.join(' ; ')}`);

  const r = await remplir({ api: a.api, ecrire: true });
  check('avec --ecrire : aucun refus', r.echecs.length === 0, r.echecs.join(' ; '));
  const app = a.objets.apps.get('app');
  check('six pages, l’anglais pour langue principale', a.de('appInfoLocalizations').length === 6 && a.de('appStoreVersionLocalizations').length === 6 && app.attributes.primaryLocale === 'en-US');
  const page = (type, l) => a.de(type, (o) => o.attributes.locale === l)[0].attributes;
  check('chacune avec ses textes', PAGES.every((p) => { const t = texteDeLaPage(p), i = page('appInfoLocalizations', p.locale), v = page('appStoreVersionLocalizations', p.locale); return i.name === t.nom && i.subtitle === t.sousTitre && /^https:/.test(i.privacyPolicyUrl) && v.description === t.description && v.keywords === t.motsCles && v.promotionalText === t.promo && /^https:/.test(v.supportUrl); }));
  const info = a.objets.appInfos.get('info').liens;
  check('la catégorie, l’âge, la version', info.primaryCategory.id === 'GAMES' && info.primarySubcategoryOne.id === 'GAMES_STRATEGY' && info.primarySubcategoryTwo.id === 'GAMES_SIMULATION' && egal(a.de('ageRatingDeclarations')[0].attributes, { ...AGE })
    && a.objets.appStoreVersions.get('version').attributes.versionString === JSON.parse(fs.readFileSync(path.join(RACINE, 'package.json'), 'utf8')).version && a.objets.appStoreVersions.get('version').attributes.releaseType === 'MANUAL');
  const captures = (l) => a.de('appAssetLibraryPlacements', (o) => a.objets.appStoreVersionLocalizations.get(o.liens.appStoreVersionLocalization.id).attributes.locale === l).sort((x, y) => x.rang - y.rang).map((o) => a.objets.appAssetLibraryImages.get(o.liens.image.id));
  check('six captures par page, dans l’ordre, montées une seule fois par langue', a.de('appAssetLibraryImages').length === 18 && PAGES.every((p) => egal(captures(p.locale).map((x) => x.attributes.fileName), [1, 2, 3, 4, 5, 6].map((i) => `${p.langue}-${i}.jpg`))), `${a.de('appAssetLibraryImages').length} images`);
  check('… rangées avec les iPhone qui prennent cette taille, octet pour octet', a.de('appAssetLibraryPlacements').every((o) => o.attributes.placementGroup === 'IPHONE_GRAND') && captures('fr-FR').every((x) => a.octets[x.id].equals(fs.readFileSync(path.join(RACINE, 'magasin/fiche/captures', x.attributes.fileName)))));
  const vendus = a.de('inAppPurchases').map((o) => ({ produit: o.attributes.productId, type: o.attributes.inAppPurchaseType, prix: Math.round(100 * Number(a.de('inAppPurchasePriceSchedules', (x) => x.liens.inAppPurchase.id === o.id)[0].point.split('-').pop())) }));
  check('les six achats, au prix du jeu', egal(vendus, PRODUITS_APPLE.map((p) => ({ produit: p.produit, type: p.type, prix: p.prixCentimes }))), vendus.map((v) => `${v.produit} ${v.prix / 100} €`).join(', '));
  check('… chacun avec ses noms dans chaque langue, ses pays, sa capture et sa note', a.de('inAppPurchaseLocalizations').length === 36 && a.de('inAppPurchaseAvailabilities').length === 6 && a.de('inAppPurchaseAppStoreReviewScreenshots').length === 6 && a.de('inAppPurchases').every((o) => o.attributes.reviewNote));
  check('gratuit ; ni Chine ni Vietnam, pour l’app comme pour les achats', egal(PAYS_EXCLUS, ['CHN', 'VNM']) && egal(a.de('appAvailabilities')[0].pays, ['FRA', 'USA', 'DEU']) && a.de('inAppPurchaseAvailabilities').every((o) => egal(o.liens.availableTerritories.map((x) => x.id), ['FRA', 'USA', 'DEU']))
    && a.journal.find((x) => x.methode === 'POST' && x.chemin === '/v1/appPriceSchedules').corps.included[0].relationships.appPricePoint.data.id === 'gratuit-0');
  check('RIEN n’est soumis à Apple', a.journal.every((x) => !/reviewSubmission|inAppPurchaseSubmissions|appStoreVersionReleaseRequests/.test(x.chemin) && !/"submitted"/.test(JSON.stringify(x.corps))));
  check('ce qui reste à l’éditeur est dit : téléphone, version d’essai, confidentialité, accords, dernier bouton', ['téléphone', 'TestFlight', 'Confidentialité', 'commerçant', 'Soumettre'].every((m) => r.reste.some((x) => x.includes(m))));

  // Un second passage, puis des changements.
  let avant = a.ecritures().length;
  const encore = await remplir({ api: a.api, ecrire: true });
  check('un second passage ne touche à rien', a.ecritures().length === avant && encore.faits.length === 0 && encore.echecs.length === 0, encore.faits.join(' ; '));

  const lot = a.de('inAppPurchases')[1];
  a.de('inAppPurchasePriceSchedules', (x) => x.liens.inAppPurchase.id === lot.id)[0].point = `${lot.id}-5.99`;
  a.de('inAppPurchaseLocalizations')[0].attributes.name = 'Autre nom';
  const fr = a.de('appStoreVersionLocalizations', (o) => o.attributes.locale === 'fr-FR')[0];
  const vieille = a.de('appAssetLibraryPlacements', (o) => o.liens.appStoreVersionLocalization.id === fr.id)[2];
  const ancienne = a.poser('appAssetLibraryImages', { referenceName: 'depot fr-3.jpg 00000000', state: 'APPROVED' }, { assetLibrary: { id: 'rayon' } });
  const main = a.poser('appAssetLibraryImages', { referenceName: 'Mon image', state: 'APPROVED' }, { assetLibrary: { id: 'rayon' } });
  vieille.liens.image = { type: 'appAssetLibraryImages', id: ancienne.id };
  a.poser('appAssetLibraryPlacements', { placementGroup: 'IPHONE_GRAND' }, { image: { type: 'appAssetLibraryImages', id: main.id }, appStoreVersionLocalization: { type: 'appStoreVersionLocalizations', id: fr.id } }).rang = 50;
  a.poser('builds', { version: '7' }, {}, 'essai-7');
  avant = a.ecritures().length;
  const apres = await remplir({ api: a.api, ecrire: true, telephone: '+33 1 00 00 00 00' });
  check('un prix changé, un nom changé, une capture refaite, une version d’essai arrivée : seuls ceux-là bougent',
    apres.echecs.length === 0 && apres.faits.length === 5 && a.de('inAppPurchasePriceSchedules', (x) => x.liens.inAppPurchase.id === lot.id)[0].point.endsWith('-4.99') && a.objets.appStoreVersions.get('version').liens.build.id === 'essai-7', apres.faits.join(' ; '));
  check('… la capture reprend sa place, celle ajoutée à la main reste, à la fin', egal(captures('fr-FR').map((x) => x.attributes.fileName || x.attributes.referenceName), [1, 2, 3, 4, 5, 6].map((i) => `fr-${i}.jpg`).concat('Mon image')) && a.de('appAssetLibraryImages').length === 20);
  check('… et le téléphone est donné à l’examinateur', a.de('appStoreReviewDetails')[0].attributes.contactPhone === '+33 1 00 00 00 00' && !apres.reste.some((x) => /téléphone/.test(x)));
}

console.log('\n--- Quand Apple refuse ---');
{
  const a = fauxApple({ nomsPris: ['Rule of Thumb'] }), r = await remplir({ api: a.api, ecrire: true });
  const nom = (l) => a.de('appInfoLocalizations', (o) => o.attributes.locale === l)[0].attributes.name;
  check('le nom est pris : celui de secours, et l’éditeur l’apprend', r.echecs.length === 0 && nom('en-US') === 'Rule of Thumb: Kingdoms' && nom('fr-FR') === 'Au doigt et à l’œil' && r.reste.some((x) => /déjà pris/.test(x)), r.echecs.join(' ; ') || nom('es-ES'));
  const avant = a.ecritures().length; await remplir({ api: a.api, ecrire: true });
  check('… sans le redemander au passage suivant', a.ecritures().length === avant, a.ecritures().slice(avant).map((x) => x.chemin).join(', '));

  const b = fauxApple({ refuser: (m, u, c) => (m === 'POST' && u.pathname === '/v2/inAppPurchases' && c.data.attributes.productId === PRODUITS_APPLE[0].produit ? 409 : null) }), s = await remplir({ api: b.api, ecrire: true });
  check('un achat refusé n’arrête pas les autres', s.echecs.length === 1 && s.echecs[0].includes(PRODUITS_APPLE[0].produit) && b.de('inAppPurchases').length === 5);

  let coups = 0;
  const c = fauxApple({ refuser: (m, u) => (u.pathname === '/v1/territories' && ++coups < 3 ? 429 : null) }), t = await remplir({ api: c.api, ecrire: true });
  check('« trop de requêtes » : il attend et recommence', t.echecs.length === 0 && coups === 3);
}

if (SPEC) check(`chaque requête suit la description officielle de l’API (${SPEC.info.version})`, ecarts.length === 0, [...new Set(ecarts)].slice(0, 12).join(' ; '));
console.log(`\n${failures === 0 ? 'Tous les tests passent' : failures + ' test(s) en échec'}`);
process.exit(failures === 0 ? 0 : 1);
