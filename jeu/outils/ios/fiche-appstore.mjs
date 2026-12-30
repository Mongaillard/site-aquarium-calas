#!/usr/bin/env node
// ---------------------------------------------------------------------------
// Remplit App Store Connect à partir du dépôt : les textes et les captures de
// la fiche (magasin/fiche/), la catégorie, l'âge, la version, le prix (gratuit),
// les pays, et les six achats intégrés avec leurs prix (achats/produits.mjs).
//
//     node outils/ios/fiche-appstore.mjs             dit ce qui manque, sans rien toucher
//     node outils/ios/fiche-appstore.mjs --ecrire    le remplit
//
// Se relance sans risque : ce qui est déjà juste n'est pas retouché, ce qui a
// changé dans le dépôt est mis à jour. Ne retire que ses propres captures,
// quand elles ont changé. NE SOUMET JAMAIS rien à Apple : le dernier bouton,
// c'est l'éditeur qui le touche.
//
// La clé d'équipe vient de l'environnement (les secrets de GitHub Actions :
// .github/workflows/fiche-app-store.yml), les mêmes que pour TestFlight :
// ASC_KEY_ID, ASC_ISSUER_ID, ASC_KEY_P8_BASE64. ASC_TELEPHONE, facultatif : le
// numéro où l'examinateur peut appeler (Apple l'exige, le dépôt est public).
//
// Ce que l'API d'Apple ne sait pas faire, et que le script rappelle à la fin :
// créer l'app, signer les accords, donner la banque et les impôts, dire le
// statut de commerçant, répondre au questionnaire de confidentialité, soumettre.
//
// Vérifié contre la description officielle de l'API (« App Store Connect API »
// 4.6.1, OpenAPI) et un faux App Store Connect : test/fiche-appstore.test.js.
// ---------------------------------------------------------------------------

import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { EDITEUR, IDENTIFIANT } from '../../js/edition.js';
import { PRODUITS_APPLE } from './achats/produits.mjs';

const RACINE = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', '..');
const FICHE = path.join(RACINE, 'magasin', 'fiche');
const VERSION = JSON.parse(fs.readFileSync(path.join(RACINE, 'package.json'), 'utf8')).version;
export const API = 'https://api.appstoreconnect.apple.com';

/**
 * Les pages de la fiche : la langue chez Apple, et le texte qu'elle prend. La
 * première est la langue principale — celle que voit tout pays sans page à lui.
 * Les variantes (Canada, Royaume-Uni, Amérique latine) reprennent le texte de
 * leur langue avec d'autres mots-clés : cent caractères de recherche de plus
 * chacune — l'App Store des États-Unis lit aussi es-MX, celui d'Europe en-GB.
 */
export const PAGES = Object.freeze([
  ['en-US', 'en'], ['fr-FR', 'fr'], ['es-ES', 'es'], ['en-GB', 'en'], ['es-MX', 'es'], ['fr-CA', 'fr'],
].map(([locale, langue]) => Object.freeze({ locale, langue })));
/** Les langues des achats intégrés : les mêmes. */
const LANGUES_DES_ACHATS = PAGES;
/** Le pays dont le prix sert de base : ceux des autres pays, Apple les en déduit. */
const PAYS_DE_BASE = 'FRA';
/**
 * Les deux pays où le jeu n'est pas mis en vente : la Chine continentale veut un
 * numéro d'approbation pour tout jeu à achats intégrés, le Vietnam une licence
 * pour tout jeu (App Store Connect Help, « App and compliance information »).
 */
export const PAYS_EXCLUS = Object.freeze(['CHN', 'VNM']);
/** Les captures : l'iPhone de 6,9 pouces, d'où Apple tire celles des plus petits. */
const TAILLE_DES_CAPTURES = Object.freeze({ largeur: 1320, hauteur: 2868 });
/** Le nom d'une capture dans la bibliothèque d'images de l'app : le nôtre, reconnaissable, et son empreinte. */
const PREFIXE_DES_CAPTURES = 'depot ';

/** Le questionnaire d'âge (les mêmes réponses, expliquées, dans magasin/fiche/reponses.md). */
export const AGE = Object.freeze({
  violenceCartoonOrFantasy: 'FREQUENT', gunsOrOtherWeapons: 'INFREQUENT',
  violenceRealistic: 'NONE', violenceRealisticProlongedGraphicOrSadistic: 'NONE',
  alcoholTobaccoOrDrugUseOrReferences: 'NONE', contests: 'NONE', gamblingSimulated: 'NONE', medicalOrTreatmentInformation: 'NONE',
  profanityOrCrudeHumor: 'NONE', sexualContentGraphicAndNudity: 'NONE', sexualContentOrNudity: 'NONE', horrorOrFearThemes: 'INFREQUENT', matureOrSuggestiveThemes: 'NONE',
  // (Coffres à butin : Apple parle de ceux qu'on ACHÈTE sans savoir ce qu'ils contiennent. Ici le hasard se gagne en jouant ;
  // un coffre du jour, payé en Couronnes, montre tout son contenu avant l'achat : test/coffres-du-jour.test.js.)
  gambling: false, lootBox: false, advertising: false, messagingAndChat: false, userGeneratedContent: false, unrestrictedWebAccess: false,
  parentalControls: false, ageAssurance: false, healthOrWellnessTopics: false, socialMedia: false, sharedLocation: false, datingAndRelationships: false,
});

/** Un fichier de la fiche (« ## Titre (30) », puis un bloc) : titre → texte. */
export function blocsDe(markdown) {
  return Object.fromEntries([...markdown.matchAll(/## ([^\n]+?) \(\d+\)\n+```\n([\s\S]*?)\n```/g)].map((m) => [m[1], m[2]]));
}
/** Les notes pour l'examinateur : le bloc anglais de reponses.md. */
export const notesPourLExamen = () => fs.readFileSync(path.join(FICHE, 'reponses.md'), 'utf8').match(/## Notes pour l'examen[^\n]*\n+```\n([\s\S]*?)\n```/)[1];
/** L'adresse publique de la politique de confidentialité, telle que reponses.md la donne ; elle sert aussi d'assistance. */
export const adresseDeConfidentialite = () => fs.readFileSync(path.join(FICHE, 'reponses.md'), 'utf8').match(/Adresse de confidentialité \| <([^>]+)>/)[1];

/** Le Royaume-Uni n'écrit pas comme les États-Unis. */
const BRITANNIQUE = Object.freeze({ armor: 'armour', color: 'colour', colors: 'colours', civilization: 'civilisation', civilizations: 'civilisations' });
const alAnglaise = (texte) => texte.replace(/\b[a-z]+\b/g, (mot) => BRITANNIQUE[mot] || mot);

/** Ce qu'une page de la fiche doit dire. */
export function texteDeLaPage({ locale, langue }) {
  const texte = fs.readFileSync(path.join(FICHE, `${langue}.md`), 'utf8'), b = blocsDe(texte);
  if (locale === 'en-GB') b.Description = alAnglaise(b.Description);
  return {
    nom: b.Nom, nomDeSecours: (texte.match(/ce nom est déjà pris : `([^`]+)`/) || [])[1] || null, sousTitre: b['Sous-titre'], promo: b['Texte promotionnel'], description: b.Description,
    motsCles: b[`Mots-clés, variante ${locale}`] || b['Mots-clés'],
    captures: [1, 2, 3, 4, 5, 6].map((n) => path.join(FICHE, 'captures', `${langue}-${n}.jpg`)),
  };
}
/** La capture qui montre à l'examinateur où l'achat se trouve. */
export const captureDeLAchat = (p) => path.join(FICHE, 'achats', p.type === 'CONSUMABLE' ? 'boutique.jpg' : 'offre.jpg');

// --- Parler à App Store Connect -----------------------------------------------------------

/** La clé .p8 : telle quelle, même recollée sur une ligne, ou en base64. */
export function lireLaCle(brut) {
  const texte = brut.includes('BEGIN PRIVATE KEY') ? brut : Buffer.from(brut, 'base64').toString('utf8');
  const corps = texte.replace(/-*(BEGIN|END) PRIVATE KEY-*/g, '').replace(/\s/g, '');
  return crypto.createPrivateKey({ key: Buffer.from(corps, 'base64'), format: 'der', type: 'pkcs8' });
}

/** Le client : `api(methode, chemin, corps)` rend le JSON, ou null (204, 404 en lecture). */
export function client({ cle, idDeCle, emetteur, base = API, demander = fetch, attendre = (ms) => new Promise((r) => { setTimeout(r, ms); }) }) {
  const b64 = (x) => Buffer.from(typeof x === 'string' ? x : JSON.stringify(x)).toString('base64url');
  let jeton = null, jusqua = 0;
  const signer = () => {
    const t = Math.floor(Date.now() / 1000);
    if (jeton && t < jusqua - 60) return jeton;
    jusqua = t + 15 * 60;
    const corps = `${b64({ alg: 'ES256', kid: idDeCle, typ: 'JWT' })}.${b64({ iss: emetteur, iat: t, exp: jusqua, aud: 'appstoreconnect-v1' })}`;
    jeton = `${corps}.${crypto.sign('sha256', Buffer.from(corps), { key: cle, dsaEncoding: 'ieee-p1363' }).toString('base64url')}`;
    return jeton;
  };
  async function api(methode, chemin, corps) {
    for (let essai = 1; ; essai++) {
      const r = await demander(chemin.startsWith('http') ? chemin : `${base}${chemin}`, {
        method: methode, headers: { authorization: `Bearer ${signer()}`, ...(corps ? { 'content-type': 'application/json' } : {}) }, body: corps ? JSON.stringify(corps) : undefined,
      });
      if (r.status === 204) return null;
      if (r.ok) return r.json();
      if (r.status === 404 && methode === 'GET') return null;
      // (Apple limite le débit, et tousse parfois : une lecture ou une écriture refusée ainsi n'a rien fait, on la rejoue.)
      if ((r.status === 429 || r.status >= 500) && essai < 4 && (methode !== 'POST' || r.status === 429)) { await attendre(essai * 5000); continue; }
      const texte = await r.text();
      let details = texte.slice(0, 400);
      try { details = JSON.parse(texte).errors.map((e) => `${e.detail || e.title}${e.source && e.source.pointer ? ` (${e.source.pointer})` : ''}`).join(' ; '); } catch { /* pas du JSON */ }
      const erreur = new Error(`${methode} ${chemin.replace(base, '').split('?')[0]} : ${r.status}, ${details}`);
      erreur.statut = r.status;
      throw erreur;
    }
  }
  api.toutes = async (chemin) => {
    const data = [], included = [];
    for (let suite = chemin; suite;) {
      const r = await api('GET', suite);
      if (!r) break;
      data.push(...r.data); included.push(...(r.included || []));
      suite = r.links && r.links.next;
    }
    return { data, included };
  };
  /** Dépose un fichier là où Apple l'a dit (les morceaux de `uploadOperations`). */
  api.deposer = async (operations, octets) => {
    for (const o of operations) {
      const r = await demander(o.url, { method: o.method, headers: Object.fromEntries((o.requestHeaders || []).map((h) => [h.name, h.value])), body: octets.subarray(o.offset, o.offset + o.length) });
      if (!r.ok) throw new Error(`dépôt d'une image : ${r.status}`);
    }
  };
  return api;
}

const lien = (type, id) => ({ data: { type, id } });
const empreinte = (octets) => crypto.createHash('md5').update(octets).digest('hex');
/** Ce qui se modifie encore : ni en examen, ni en vente. */
const MODIFIABLE = ['PREPARE_FOR_SUBMISSION', 'DEVELOPER_REJECTED', 'REJECTED', 'METADATA_REJECTED', 'INVALID_BINARY', 'READY_FOR_REVIEW'];
const modifiable = (x) => MODIFIABLE.includes(x.attributes.appVersionState || x.attributes.state || x.attributes.appStoreState);

// --- Remplir --------------------------------------------------------------------------------

/**
 * Compare App Store Connect au dépôt et, si `ecrire`, le met à jour. Renvoie
 * `{ faits, echecs, reste }` : ce qui a changé (ou changerait), ce qu'Apple a
 * refusé, et ce que seul l'éditeur peut faire. Un refus n'arrête pas le reste.
 */
export async function remplir({ api, ecrire = false, telephone = '', dire = () => {} }) {
  const faits = [], echecs = [], reste = [];
  let rayon = null;   // la bibliothèque d'images, ouverte à la première capture
  const fait = (phrase) => { faits.push(phrase); dire(`${ecrire ? '  ✓' : '  →'} ${phrase}`); };
  const etape = async (nom, faire) => {
    dire(nom);
    const avant = faits.length;
    try { await faire(); if (faits.length === avant) dire('  = déjà juste'); } catch (e) { echecs.push(`${nom} : ${e.message}`); dire(`  ✗ ${e.message}`); }
  };
  /** Met à jour les seuls attributs qui diffèrent. */
  const accorder = async (objet, chemin, voulus, quoi) => {
    const change = Object.fromEntries(Object.entries(voulus).filter(([k, v]) => (objet.attributes[k] ?? null) !== v));
    if (!Object.keys(change).length) return;
    if (ecrire) await api('PATCH', `${chemin}/${objet.id}`, { data: { type: objet.type, id: objet.id, attributes: change } });
    fait(`${quoi} : ${Object.keys(change).join(', ')}`);
  };

  const app = ((await api('GET', `/v1/apps?filter[bundleId]=${IDENTIFIANT}`)) || { data: [] }).data.find((a) => a.attributes.bundleId === IDENTIFIANT);
  if (!app) {
    reste.push(`Créer l'app dans App Store Connect (Apps › + › Nouvelle app), identifiant ${IDENTIFIANT} : l'API d'Apple ne sait pas le faire (voir magasin/fiche/etapes.md).`);
    return { faits, echecs, reste };
  }
  dire(`App « ${app.attributes.name} » (${IDENTIFIANT})`);

  const infos = (await api.toutes(`/v1/apps/${app.id}/appInfos?include=primaryCategory,primarySubcategoryOne,primarySubcategoryTwo`)).data;
  const info = infos.find(modifiable) || infos[0];
  await etape('Nom, sous-titre, confidentialité', async () => {
    const pages = (await api.toutes(`/v1/appInfos/${info.id}/appInfoLocalizations?limit=50`)).data;
    for (const page of PAGES) {
      const t = texteDeLaPage(page), autres = { subtitle: t.sousTitre, privacyPolicyUrl: adresseDeConfidentialite() };
      const deja = pages.find((x) => x.attributes.locale === page.locale);
      // Un nom ne peut servir qu'à une app : s'il est pris, le nom de secours de la fiche ; pris lui aussi, celui
      // que l'éditeur a donné à la création. Un nom de secours en place n'est pas remis en cause à chaque passage.
      const noms = deja && deja.attributes.name === t.nomDeSecours ? [t.nomDeSecours] : [t.nom, t.nomDeSecours].filter(Boolean);
      if (deja) noms.push(deja.attributes.name); else noms.push(app.attributes.name);
      for (const [i, name] of noms.entries()) {
        try {
          if (deja) await accorder(deja, '/v1/appInfoLocalizations', { name, ...autres }, page.locale);
          else {
            if (ecrire) await api('POST', '/v1/appInfoLocalizations', { data: { type: 'appInfoLocalizations', attributes: { locale: page.locale, name, ...autres }, relationships: { appInfo: lien('appInfos', info.id) } } });
            fait(`${page.locale} : nouvelle page, « ${name} »`);
          }
          if (i > 0) reste.push(`Le nom « ${t.nom} » est déjà pris (${page.locale}) : la page s'appelle « ${name} ». Le nom sous l'icône ne change pas.`);
          break;
        } catch (e) { if (i === noms.length - 1 || e.statut !== 409 || !/\/name/.test(e.message)) throw e; }
      }
    }
  });
  // (Après les pages : la langue principale ne se choisit qu'une fois la sienne écrite.)
  await etape('Langue principale, droits', () => accorder(app, '/v1/apps', { contentRightsDeclaration: 'USES_THIRD_PARTY_CONTENT', primaryLocale: PAGES[0].locale }, 'réglages'));
  await etape('Catégorie : Jeux › Stratégie, Simulation', async () => {
    const voulues = { primaryCategory: 'GAMES', primarySubcategoryOne: 'GAMES_STRATEGY', primarySubcategoryTwo: 'GAMES_SIMULATION' };
    const de = (r) => { const x = info.relationships && info.relationships[r]; return x && x.data ? x.data.id : null; };
    if (Object.entries(voulues).every(([r, id]) => de(r) === id)) return;
    if (ecrire) await api('PATCH', `/v1/appInfos/${info.id}`, { data: { type: 'appInfos', id: info.id, relationships: Object.fromEntries(Object.entries(voulues).map(([r, id]) => [r, lien('appCategories', id)])) } });
    fait('catégories');
  });
  await etape('Classification d’âge', async () => {
    const r = await api('GET', `/v1/appInfos/${info.id}/ageRatingDeclaration`);
    if (r && r.data) await accorder(r.data, '/v1/ageRatingDeclarations', AGE, 'réponses');
  });

  // La version à préparer : celle qui attend, sinon une neuve au numéro du dépôt.
  let version = null;
  await etape(`Version ${VERSION}`, async () => {
    const voulus = { versionString: VERSION, copyright: `${new Date().getFullYear()} ${EDITEUR.nom}`, releaseType: 'MANUAL' };
    version = (await api.toutes(`/v1/apps/${app.id}/appStoreVersions?filter[platform]=IOS&limit=50`)).data.find(modifiable) || null;
    if (version) { await accorder(version, '/v1/appStoreVersions', voulus, 'version'); return; }
    if (ecrire) version = (await api('POST', '/v1/appStoreVersions', { data: { type: 'appStoreVersions', attributes: { platform: 'IOS', ...voulus }, relationships: { app: lien('apps', app.id) } } })).data;
    fait('version à préparer');
  });
  if (version) {
    await etape('Description, mots-clés, captures', async () => {
      const pages = (await api.toutes(`/v1/appStoreVersions/${version.id}/appStoreVersionLocalizations?limit=50`)).data;
      for (const page of PAGES) {
        const t = texteDeLaPage(page), voulus = { description: t.description, keywords: t.motsCles, promotionalText: t.promo, supportUrl: adresseDeConfidentialite() };
        let la = pages.find((x) => x.attributes.locale === page.locale);
        if (la) await accorder(la, '/v1/appStoreVersionLocalizations', voulus, page.locale);
        else {
          if (ecrire) la = (await api('POST', '/v1/appStoreVersionLocalizations', { data: { type: 'appStoreVersionLocalizations', attributes: { locale: page.locale, ...voulus }, relationships: { appStoreVersion: lien('appStoreVersions', version.id) } } })).data;
          fait(`${page.locale} : nouvelle page`);
        }
        if (la) await poserLesCaptures(la, page.locale, t.captures); else fait(`${page.locale} : ${t.captures.length} captures`);
      }
    });
    await etape('Notes pour l’examinateur', async () => {
      const [prenom, ...nom] = EDITEUR.nom.split(' ');
      const r = await api('GET', `/v1/appStoreVersions/${version.id}/appStoreReviewDetail`);
      const deja = r && r.data ? r.data : null;
      const voulus = { contactFirstName: prenom, contactLastName: nom.join(' '), contactEmail: EDITEUR.courriel, demoAccountRequired: false, notes: notesPourLExamen(), ...(telephone ? { contactPhone: telephone } : {}) };
      if (deja) await accorder(deja, '/v1/appStoreReviewDetails', voulus, 'notes');
      else {
        if (ecrire) await api('POST', '/v1/appStoreReviewDetails', { data: { type: 'appStoreReviewDetails', attributes: voulus, relationships: { appStoreVersion: lien('appStoreVersions', version.id) } } });
        fait('notes et contact');
      }
      if (!telephone && !(deja && deja.attributes.contactPhone)) reste.push('Donner votre numéro de téléphone à l’examinateur : page de la version, « Informations sur la vérification » (Apple l’exige ; il n’est pas publié).');
    });
    await etape('La version de TestFlight à mettre en vente', async () => {
      const r = await api('GET', `/v1/appStoreVersions/${version.id}/build`);
      if (r && r.data) return;
      const { data: [dernier] } = (await api('GET', `/v1/builds?filter[app]=${app.id}&filter[preReleaseVersion.version]=${VERSION}&filter[processingState]=VALID&filter[expired]=false&sort=-uploadedDate&limit=1`)) || { data: [] };
      if (!dernier) { reste.push('Envoyer une version à TestFlight, puis relancer : aucune n’est encore arrivée.'); return; }
      if (ecrire) await api('PATCH', `/v1/appStoreVersions/${version.id}`, { data: { type: 'appStoreVersions', id: version.id, relationships: { build: lien('builds', dernier.id) } } });
      fait(`version de TestFlight n° ${dernier.attributes.version} choisie`);
    });
  }

  let pays = [];
  await etape('Gratuit, partout sauf Chine et Vietnam', async () => {
    pays = (await api.toutes('/v1/territories?limit=200')).data.map((x) => x.id).filter((id) => !PAYS_EXCLUS.includes(id));
    const prix = await api('GET', `/v1/apps/${app.id}/appPriceSchedule`);
    if (!prix || !prix.data) {
      const gratuit = (await api('GET', `/v1/apps/${app.id}/appPricePoints?filter[territory]=${PAYS_DE_BASE}&limit=200`)).data.find((p) => Number(p.attributes.customerPrice) === 0);
      if (!gratuit) throw new Error('prix 0 introuvable');
      if (ecrire) {
        await api('POST', '/v1/appPriceSchedules', {
          data: { type: 'appPriceSchedules', relationships: { app: lien('apps', app.id), baseTerritory: lien('territories', PAYS_DE_BASE), manualPrices: { data: [{ type: 'appPrices', id: '${prix}' }] } } },
          included: [{ type: 'appPrices', id: '${prix}', attributes: { startDate: null }, relationships: { appPricePoint: lien('appPricePoints', gratuit.id) } }],
        });
      }
      fait('prix : gratuit');
    }
    const ou = await api('GET', `/v1/apps/${app.id}/appAvailabilityV2`);
    if (!ou || !ou.data) {
      if (ecrire) {
        await api('POST', '/v2/appAvailabilities', {
          data: { type: 'appAvailabilities', attributes: { availableInNewTerritories: true }, relationships: { app: lien('apps', app.id), territoryAvailabilities: { data: pays.map((p) => ({ type: 'territoryAvailabilities', id: `\${${p}}` })) } } },
          included: pays.map((p) => ({ type: 'territoryAvailabilities', id: `\${${p}}`, attributes: { available: true }, relationships: { territory: lien('territories', p) } })),
        });
      }
      fait(`${pays.length} pays`);
    }
  });

  const achats = (await api.toutes(`/v1/apps/${app.id}/inAppPurchasesV2?limit=200`)).data;
  for (const p of PRODUITS_APPLE) await etape(`Achat ${p.produit}, ${(p.prixCentimes / 100).toFixed(2)} €`, () => achat(p));

  reste.push(
    '« Confidentialité de l’app » : répondre « Non, nous ne collectons pas de données », puis publier (l’API ne le permet pas).',
    'Statut de commerçant, accord « Apps payantes », banque et impôts : Entreprise (sans eux, ni Europe, ni ventes).',
    'Page de la version : cocher les six achats dans « Achats intégrés et abonnements », puis « Ajouter pour vérification » et « Soumettre ».',
  );
  return { faits, echecs, reste };

  /** Où Apple range nos captures : la famille d'iPhone qui accepte leur taille (son catalogue change avec les modèles, on le lui demande). */
  async function familleDesCaptures() {
    const { data: [{ attributes: c }] } = await api('GET', '/v1/appAssetLibraryRefData');
    const { largeur: l, hauteur: h } = TAILLE_DES_CAPTURES;
    const tailles = c.imageSpecs.filter(({ dimensions: d }) => d.minWidth <= l && l <= d.maxWidth && d.minHeight <= h && h <= d.maxHeight).map((x) => x.specId);
    const iphones = new Set(c.placementProfileGroups.filter((g) => g.platform === 'IOS').map((g) => g.placementProfileGroupId));
    const place = c.placementTypes.find((x) => x.placementTypeId === 'APP_SCREENSHOT').specMappings.find((m) => iphones.has(m.placementGroupId) && m.specs.some((x) => tailles.includes(x)));
    if (!place) throw new Error(`Apple ne range plus de capture de ${l} × ${h}`);
    return place.placementGroupId;
  }
  /** La bibliothèque d'images de l'app : chaque fichier n'y monte qu'une fois, et sert à toutes les pages qui le montrent. */
  async function bibliotheque() {
    const { data: { id } } = await api('GET', `/v1/apps/${app.id}/assetLibrary`);
    const images = (await api.toutes(`/v1/appAssetLibraries/${id}/images?filter[category]=APP_SCREENSHOTS_AND_PREVIEWS&limit=200`)).data;
    return { id, famille: await familleDesCaptures(), images: new Map(images.filter((x) => !['AWAITING_UPLOAD', 'FAILED', 'ARCHIVED'].includes(x.attributes.state)).map((x) => [x.attributes.referenceName, x.id])) };
  }
  /** Les captures d'une page : les nôtres, dans l'ordre. Celles que l'éditeur aurait ajoutées à la main restent, après. */
  async function poserLesCaptures(page, locale, fichiers) {
    rayon ||= await bibliotheque();
    const { data: enPlace, included } = await api.toutes(`/v1/appStoreVersionLocalizations/${page.id}/placements?filter[placementType]=APP_SCREENSHOT&filter[placementGroup]=${rayon.famille}&include=image&sort=placementGroupPosition&limit=200`);
    const nomDe = new Map(included.map((x) => [x.id, x.attributes.referenceName || '']));
    const poses = enPlace.map((x) => { const image = x.relationships.image.data.id; return { id: x.id, image, nom: nomDe.get(image) || '' }; });
    const voulues = fichiers.map((f) => { const octets = fs.readFileSync(f); return { fichier: path.basename(f), octets, nom: `${PREFIXE_DES_CAPTURES}${path.basename(f)} ${empreinte(octets).slice(0, 8)}` }; });
    if (voulues.every((v, i) => poses[i] && poses[i].nom === v.nom) && !poses.slice(voulues.length).some((x) => x.nom.startsWith(PREFIXE_DES_CAPTURES))) return;
    if (ecrire) {
      const ordre = [];
      for (const x of poses) if (x.nom.startsWith(PREFIXE_DES_CAPTURES) && !voulues.some((v) => v.nom === x.nom)) await api('DELETE', `/v1/appAssetLibraryPlacements/${x.id}`);
      for (const v of voulues) {
        const deja = poses.find((x) => x.nom === v.nom);
        if (deja) { ordre.push(deja.id); continue; }
        if (!rayon.images.has(v.nom)) {
          rayon.images.set(v.nom, await deposerUneImage('appAssetLibraryImages', { fileName: v.fichier, category: 'APP_SCREENSHOTS_AND_PREVIEWS', referenceName: v.nom }, v.octets, { assetLibrary: lien('appAssetLibraries', rayon.id) }));
        }
        ordre.push((await api('POST', '/v1/appAssetLibraryPlacements', {
          data: {
            type: 'appAssetLibraryPlacements', attributes: { placementType: 'APP_SCREENSHOT', placementGroup: rayon.famille },
            relationships: { image: lien('appAssetLibraryImages', rayon.images.get(v.nom)), appStoreVersionLocalization: lien('appStoreVersionLocalizations', page.id) },
          },
        })).data.id);
      }
      ordre.push(...poses.filter((x) => !x.nom.startsWith(PREFIXE_DES_CAPTURES)).map((x) => x.id));
      await api('POST', '/v1/appAssetLibraryPlacementOrderingRequests', {
        data: {
          type: 'appAssetLibraryPlacementOrderingRequests', attributes: { placementGroup: rayon.famille },
          relationships: { orderedPlacements: { data: ordre.map((id) => ({ type: 'appAssetLibraryPlacements', id })) }, appStoreVersionLocalization: lien('appStoreVersionLocalizations', page.id) },
        },
      });
    }
    fait(`${locale} : ${voulues.length} captures`);
  }

  /** Réserve la place d'une image, la dépose, la confirme. Renvoie son identifiant. */
  async function deposerUneImage(type, attributes, octets, relationships, confirmation = {}) {
    const place = (await api('POST', `/v1/${type}`, { data: { type, attributes: { ...attributes, fileSize: octets.length }, relationships } })).data;
    await api.deposer(place.attributes.uploadOperations, octets);
    await api('PATCH', `/v1/${type}/${place.id}`, { data: { type, id: place.id, attributes: { uploaded: true, ...confirmation } } });
    return place.id;
  }

  /** Un achat intégré : lui, ses noms, son prix, ses pays, et la capture qui montre où il se trouve. */
  async function achat(p) {
    let la = achats.find((x) => x.attributes.productId === p.produit) || null;
    if (la && la.attributes.inAppPurchaseType !== p.type) throw new Error(`existe déjà, avec un autre type (${la.attributes.inAppPurchaseType}) : à corriger à la main`);
    if (la) await accorder(la, '/v2/inAppPurchases', { name: p.reference, reviewNote: p.note }, 'fiche de l’achat');
    else {
      if (ecrire) la = (await api('POST', '/v2/inAppPurchases', { data: { type: 'inAppPurchases', attributes: { name: p.reference, productId: p.produit, inAppPurchaseType: p.type, reviewNote: p.note, familySharable: false }, relationships: { app: lien('apps', app.id) } } })).data;
      fait('créé');
      if (!la) { fait(`noms en ${LANGUES_DES_ACHATS.length} langues, prix, pays, capture`); return; }
    }
    // Les noms et les phrases vivent sur la version de l'achat.
    const versions = (await api.toutes(`/v2/inAppPurchases/${la.id}/versions?limit=50`)).data;
    let v = versions.find(modifiable) || null;
    const enVente = versions.find((x) => ['APPROVED', 'ACCEPTED'].includes(x.attributes.state)) || null;
    const source = v || enVente;
    const noms = source ? (await api.toutes(`/v1/inAppPurchaseVersions/${source.id}/localizations?limit=50`)).data : [];
    const aEcrire = LANGUES_DES_ACHATS.map(({ locale, langue }) => ({ locale, name: p.noms[langue], description: p.phrases[langue], deja: noms.find((x) => x.attributes.locale === locale) }))
      .filter((x) => !x.deja || x.deja.attributes.name !== x.name || x.deja.attributes.description !== x.description);
    if (aEcrire.length) {
      if (ecrire) {
        // (Un achat déjà en vente garde ses noms tant que sa nouvelle version n'est pas validée ; Apple y recopie les anciens.)
        if (!v) v = (await api('POST', '/v1/inAppPurchaseVersions', { data: { type: 'inAppPurchaseVersions', relationships: { inAppPurchase: lien('inAppPurchases', la.id) } } })).data;
        const siens = v === source ? noms : (await api.toutes(`/v1/inAppPurchaseVersions/${v.id}/localizations?limit=50`)).data;
        for (const x of aEcrire) {
          const deja = siens.find((y) => y.attributes.locale === x.locale), attributes = { name: x.name, description: x.description };
          if (deja) await api('PATCH', `/v2/inAppPurchaseLocalizations/${deja.id}`, { data: { type: 'inAppPurchaseLocalizations', id: deja.id, attributes } });
          else await api('POST', '/v2/inAppPurchaseLocalizations', { data: { type: 'inAppPurchaseLocalizations', attributes: { locale: x.locale, ...attributes }, relationships: { version: lien('inAppPurchaseVersions', v.id) } } });
        }
      }
      fait(`noms : ${aEcrire.map((x) => x.locale).join(', ')}`);
    }
    // Le prix.
    const voulu = p.prixCentimes / 100;
    const calendrier = await api('GET', `/v2/inAppPurchases/${la.id}/iapPriceSchedule`);
    let actuel = null;
    if (calendrier && calendrier.data) {
      const r = await api('GET', `/v1/inAppPurchasePriceSchedules/${calendrier.data.id}/manualPrices?filter[territory]=${PAYS_DE_BASE}&include=inAppPurchasePricePoint&limit=200`);
      // (Un prix peut en avoir un autre de prévu : celui d'aujourd'hui est commencé, et pas fini.)
      const jour = new Date().toISOString().slice(0, 10);
      const enCours = ((r && r.data) || []).find(({ attributes: a }) => (!a.startDate || a.startDate <= jour) && (!a.endDate || a.endDate > jour));
      const point = enCours && r.included.find((x) => x.type === 'inAppPurchasePricePoints' && x.id === enCours.relationships.inAppPurchasePricePoint.data.id);
      actuel = point ? Number(point.attributes.customerPrice) : null;
    }
    if (actuel !== voulu) {
      const point = (await api.toutes(`/v2/inAppPurchases/${la.id}/pricePoints?filter[territory]=${PAYS_DE_BASE}&limit=8000`)).data.find((x) => Number(x.attributes.customerPrice) === voulu);
      if (!point) throw new Error(`Apple n'a pas de prix à ${voulu} € en France`);
      if (ecrire) {
        await api('POST', '/v1/inAppPurchasePriceSchedules', {
          data: { type: 'inAppPurchasePriceSchedules', relationships: { inAppPurchase: lien('inAppPurchases', la.id), baseTerritory: lien('territories', PAYS_DE_BASE), manualPrices: { data: [{ type: 'inAppPurchasePrices', id: '${prix}' }] } } },
          included: [{ type: 'inAppPurchasePrices', id: '${prix}', attributes: { startDate: null }, relationships: { inAppPurchaseV2: lien('inAppPurchases', la.id), inAppPurchasePricePoint: lien('inAppPurchasePricePoints', point.id) } }],
        });
      }
      fait(`prix : ${voulu.toFixed(2)} €${actuel === null ? '' : ` (était ${actuel.toFixed(2)} €)`}`);
    }
    // Les pays.
    const ou = await api('GET', `/v2/inAppPurchases/${la.id}/inAppPurchaseAvailability`);
    if (!ou || !ou.data) {
      if (ecrire) await api('POST', '/v1/inAppPurchaseAvailabilities', { data: { type: 'inAppPurchaseAvailabilities', attributes: { availableInNewTerritories: true }, relationships: { inAppPurchase: lien('inAppPurchases', la.id), availableTerritories: { data: pays.map((id) => ({ type: 'territories', id })) } } } });
      fait(`${pays.length} pays`);
    }
    // La capture de l'examinateur.
    const fichier = captureDeLAchat(p), octets = fs.readFileSync(fichier), md5 = empreinte(octets);
    const deja = await api('GET', `/v2/inAppPurchases/${la.id}/appStoreReviewScreenshot`);
    if (!deja || !deja.data || deja.data.attributes.sourceFileChecksum !== md5) {
      if (ecrire) {
        if (deja && deja.data) await api('DELETE', `/v1/inAppPurchaseAppStoreReviewScreenshots/${deja.data.id}`);
        await deposerUneImage('inAppPurchaseAppStoreReviewScreenshots', { fileName: path.basename(fichier) }, octets, { inAppPurchaseV2: lien('inAppPurchases', la.id) }, { sourceFileChecksum: md5 });
      }
      fait('capture pour l’examinateur');
    }
  }
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const { ASC_KEY_ID: idDeCle, ASC_ISSUER_ID: emetteur, ASC_KEY_P8_BASE64: brut, ASC_TELEPHONE: telephone } = process.env;
  const manque = Object.entries({ ASC_KEY_ID: idDeCle, ASC_ISSUER_ID: emetteur, ASC_KEY_P8_BASE64: brut }).filter(([, v]) => !v).map(([k]) => k);
  if (manque.length) { console.error(`Secrets absents : ${manque.join(', ')} (GitHub › Settings › Secrets and variables › Actions ; voir magasin/fiche/etapes.md).`); process.exit(1); }
  const ecrire = process.argv.includes('--ecrire');
  const { faits, echecs, reste } = await remplir({ api: client({ cle: lireLaCle(brut), idDeCle, emetteur }), ecrire, telephone, dire: console.log });
  console.log(`\n${faits.length ? `${faits.length} ${ecrire ? 'mises à jour' : 'choses à remplir (rien n’a été touché : relancer avec --ecrire)'}` : 'Tout ce que ce script remplit est déjà juste'}.`);
  if (echecs.length) console.log(`\nREFUSÉ PAR APPLE\n${echecs.map((x) => `  - ${x}`).join('\n')}`);
  console.log(`\nIL VOUS RESTE\n${reste.map((x) => `  - ${x}`).join('\n')}`);
  process.exit(echecs.length ? 1 : 0);
}
