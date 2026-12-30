// Les coffres du jour : ceux qui s'ouvrent avec des Couronnes. Ce qu'on montre est ce
// qu'on donne, un de chaque rang par jour, et jamais un tirage relancé.
// Lancement : node test/coffres-du-jour.test.js

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { PROGRESSION as R } from '../js/progression-config.js';
import { profilNeuf, migrerProfil, coffresDuJour, acheterCoffreDuJour, ouvrirCoffre, catalogueBoutique } from '../js/progression.js';
import { ouvrirProgression, installerProgression, reglerPeuple } from '../js/progression-ecrans.js';
import { PRODUITS } from '../js/achats.js';
import { PIECES, COLLECTIONS } from '../js/collections-config.js';
import { PROGRESSION_KEY } from '../js/save.js';

const RACINE = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
let failures = 0;
function check(label, condition, detail = '') {
  if (!condition) failures++;
  console.log(`[${condition ? '  ok  ' : ' FAIL '}] ${label}${detail ? ' — ' + detail : ''}`);
}
const egal = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const C = R.boutique.coffres;
const TYPES = Object.keys(C);
const JOURS = Array.from({ length: 120 }, (_, k) => new Date(Date.UTC(2027, 0, 1 + k)).toISOString().slice(0, 10));
const riche = (n = 5000) => ({ ...profilNeuf(), couronnes: n });
const TOUS = COLLECTIONS.filter((c) => c.source === 'coffres').flatMap((c) => c.emblemes);

console.log('--- Les réglages ---');
check('trois coffres par jour, d’argent, d’or, légendaire, du moins cher au plus cher — des Couronnes entières', egal(TYPES, ['argent', 'or', 'legendaire']) && TYPES.every((t) => R.coffres[t]) && egal(Object.values(C), [40, 100, 250]));
check('aucun coffre ne s’achète en argent réel : les produits des magasins sont des Couronnes et l’offre de bienvenue', PRODUITS.every((p) => p.genre === 'lot' || p.id === 'bienvenue'));
check('la première nouvelle ligue paie de quoi en ouvrir un', R.boutique.parLigue >= C.argent);

console.log('\n--- Ce qu’on montre est ce qu’on donne ---');
{
  let pareils = 0, faux = '', doublons = 0;
  for (const jour of JOURS) {
    for (const x of coffresDuJour(riche(), jour)) {
      const avant = riche(), r = acheterCoffreDuJour(avant, x.type, jour);
      const donnes = Object.fromEntries(Object.keys(r.profil.troupes).map((t) => [t, r.profil.troupes[t].fragments]).filter(([, n]) => n > 0));
      const promis = Object.fromEntries(Object.keys(r.profil.troupes).filter((t) => x.contenu.fragments[t]).map((t) => [t, x.contenu.fragments[t]]));
      const pieces = [...x.contenu.pieces.map((p) => p.piece), ...x.contenu.cadeaux].sort(), recues = r.profil.pieces.filter((id) => !avant.pieces.includes(id)).sort();
      doublons += x.contenu.pieces.filter((p) => p.doublon).length;
      if (egal(donnes, promis) && egal(pieces, recues) && r.profil.eclats === x.contenu.eclats && r.profil.couronnes === avant.couronnes - C[x.type]) pareils++; else faux ||= `${jour} ${x.type}`;
    }
  }
  check('120 jours, 360 coffres : fragments, emblèmes et Éclats reçus sont, un à un, ceux qui étaient montrés', pareils === 360, faux || `${pareils} sur 360`);
  check('tant qu’il manque des emblèmes, un coffre du jour n’en donne jamais un en double', doublons === 0);
}
{
  const jour = JOURS[0], p = riche();
  check('le contenu ne dépend que du jour et du joueur : relire l’écran ne le change pas', egal(coffresDuJour(p, jour), coffresDuJour(p, jour)) && !egal(coffresDuJour(p, jour), coffresDuJour(p, JOURS[1])));
  const complet = { ...riche(), pieces: [...new Set([...profilNeuf().pieces, ...TOUS])] };
  const x = coffresDuJour(complet, jour).find((c) => c.type === 'or');
  check('tout l’album réuni : l’emblème est un doublon, dit comme tel, et ses Éclats sont comptés dans le total montré',
    x.contenu.pieces.every((q) => q.doublon && q.eclats === R.collections.eclats.doublon[PIECES[q.piece].rarete]) && x.contenu.eclats === R.collections.eclats.parCoffre.or + x.contenu.pieces.reduce((s, q) => s + q.eclats, 0));
  const autres = { ...profilNeuf() };
  check('regarder ne coûte rien et ne change rien au profil', (coffresDuJour(autres, jour), egal(autres, profilNeuf())));
}

console.log('\n--- Un de chaque par jour ---');
{
  const jour = JOURS[3];
  const un = acheterCoffreDuJour(riche(), 'or', jour);
  check('le coffre pris est retenu ; il n’est pas remplacé avant le lendemain', egal(un.profil.coffresDuJour, { jour, pris: ['or'] }) && acheterCoffreDuJour(un.profil, 'or', jour).erreur === 'dejaPris'
    && coffresDuJour(un.profil, jour).find((c) => c.type === 'or').contenu === null && acheterCoffreDuJour(un.profil, 'or', JOURS[4]).profil.coffresDuJour.pris.length === 1);
  const tous = TYPES.reduce((p, t) => acheterCoffreDuJour(p, t, jour).profil, riche());
  check('les trois le même jour : 390 Couronnes en tout, et plus rien à prendre', tous.couronnes === 5000 - 390 && coffresDuJour(tous, jour).every((c) => c.pris));
  check('un profil relu garde ses coffres pris ; un profil trafiqué ou ancien n’en garde que ce qui tient debout', egal(migrerProfil(JSON.parse(JSON.stringify(tous))).coffresDuJour, tous.coffresDuJour)
    && egal(migrerProfil({ ...tous, coffresDuJour: { jour, pris: ['or', 'bois', 7] } }).coffresDuJour, { jour, pris: ['or'] }) && egal(migrerProfil({ coffresDuJour: 'x' }).coffresDuJour, { jour: '', pris: [] }));
  check('les coffres gagnés en jouant ne bougent pas : ni vidés, ni remplacés', egal(acheterCoffreDuJour({ ...riche(), coffres: [{ type: 'bois', origine: 'victoire' }] }, 'argent', jour).profil.coffres, [{ type: 'bois', origine: 'victoire' }]));
}

console.log('\n--- Payer ---');
{
  const jour = JOURS[5];
  check('trop peu de Couronnes : rien ne part, l’écart est dit', egal(acheterCoffreDuJour(riche(60), 'or', jour), { erreur: 'fonds', manque: 40 }));
  const e = acheterCoffreDuJour({ ...profilNeuf(), eclats: 1000 }, 'or', jour, 'eclats');
  check('au change, avec des Éclats gagnés en jouant : dix pour une Couronne', e.profil.couronnes === 0 && e.profil.eclats === e.eclats && e.profil.journal.at(-1).payeEn === 'eclats' && e.profil.journal.at(-1).paye === 1000);
  check('un coffre ne rend jamais autant d’Éclats qu’il en coûte', JOURS.every((j) => coffresDuJour({ ...riche(), pieces: [...new Set([...profilNeuf().pieces, ...TOUS])] }, j).every((c) => c.contenu.eclats < c.prixEclats / 2)));
  check('rang ou jour inconnu : refusé sans rien toucher', ['bois', 'toString', null].every((t) => acheterCoffreDuJour(riche(), t, jour).erreur === 'pasEnVente') && acheterCoffreDuJour(riche(), 'or', 'demain').erreur === 'pasEnVente' && egal(coffresDuJour(riche(), undefined), []));
  check('la boutique les annonce', egal(catalogueBoutique(riche(), 1_800_000_000, jour).coffres.map((c) => c.type), TYPES));
  check('un coffre gagné s’ouvre comme avant', ouvrirCoffre({ ...profilNeuf(), coffres: [{ type: 'or', origine: 'semaine' }] }, 0, () => 0.5).profil.coffres.length === 0);
}

console.log('\n--- Les écrans ---');
{
  const memoire = new Map();
  Object.defineProperty(globalThis, 'localStorage', { value: { getItem: (k) => (memoire.has(k) ? memoire.get(k) : null), setItem: (k, v) => { memoire.set(k, String(v)); }, removeItem: (k) => { memoire.delete(k); } }, configurable: true, writable: true });
  const noeud = { innerHTML: '', classList: { add() {}, remove() {} }, querySelector: () => null };
  let clic = null;
  Object.defineProperty(globalThis, 'document', { value: { getElementById: (id) => (id === 'progression' ? noeud : null), addEventListener: (t, f) => { if (t === 'click') clic = f; } }, configurable: true, writable: true });
  const toucher = (dataset) => clic({ target: { closest: () => ({ dataset }) } });
  const texte = () => noeud.innerHTML.replace(/<[^>]*>/g, ' ').replace(/\s+/g, ' ');
  const lu = () => JSON.parse(memoire.get(PROGRESSION_KEY));
  const d = new Date(), aujourdhui = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
  installerProgression({}); reglerPeuple('atlante');
  for (const ecran of ['coffres', 'boutique']) {
    memoire.set(PROGRESSION_KEY, JSON.stringify(riche(150)));
    ouvrirProgression(ecran);
    const promis = coffresDuJour(lu(), aujourdhui).find((c) => c.type === 'or');
    check(`${ecran} : les trois coffres, leur contenu entier et leur prix, avant tout paiement`, /<h3>Coffres du jour<\/h3>/.test(noeud.innerHTML) && (noeud.innerHTML.match(/class="prog-contenu"/g) || []).length === 3
      && Object.values(promis.contenu.fragments).every((n) => noeud.innerHTML.includes(`<b>+${n}</b>`)) && promis.contenu.pieces.every((q) => texte().includes(PIECES[q.piece].nom)) && /Ce que tu vois est exactement ce que tu reçois/.test(texte()));
    toucher({ act: 'acheterCoffre', arg: 'legendaire' });
    check(`${ecran} : trop cher, il dit ce qu’il manque`, /Il te manque\s+100\s+pour cet achat/.test(texte()) && lu().couronnes === 150);
    toucher({ act: 'acheterCoffre', arg: 'or' });
    check(`${ecran} : premier toucher, il demande confirmation sans rien prendre`, /data-act="acheterCoffre" data-arg="or" data-i="1">Toucher encore/.test(noeud.innerHTML) && lu().couronnes === 150);
    toucher({ act: 'acheterCoffre', arg: 'or', i: '1' });
    check(`${ecran} : second toucher, le coffre s’ouvre et donne ce qui était montré`, /class="prog-ouverture" data-type="or"/.test(noeud.innerHTML) && lu().couronnes === 50 && Object.entries(promis.contenu.fragments).every(([t, n]) => lu().troupes[t].fragments === n));
    ouvrirProgression(ecran);
    check(`${ecran} : revenu à l’écran, il est « ouvert aujourd’hui », et les autres attendent`, /Ouvert aujourd’hui\. Un autre demain\./.test(texte()) && (noeud.innerHTML.match(/class="prog-contenu"/g) || []).length === 2);
  }
  ouvrirProgression('probas', 'or');
  check('les chances affichées disent pour quels coffres elles valent', /Ces chances sont celles des coffres gagnés en jouant/.test(texte()));
}

console.log('\n--- La fiche des magasins ---');
{
  const lire = (f) => fs.readFileSync(path.join(RACINE, 'magasin/fiche', f), 'utf8');
  check('plus aucun texte de vente ne dit que les coffres ne se vendent pas', !/Aucun coffre et aucun niveau|No chest and no level|Ningún cofre y ningún nivel|neither Crowns nor/i.test(lire('fr.md') + lire('en.md') + lire('es.md') + lire('reponses.md')));
  check('les réponses à Apple disent que le contenu est montré avant l’achat', /shows? (you )?(exactly |everything )/i.test(lire('reponses.md')) && /loot boxes/i.test(lire('reponses.md')));
}

console.log(`\n${failures === 0 ? 'Tous les tests passent' : failures + ' test(s) en échec'}`);
process.exit(failures === 0 ? 0 : 1);
