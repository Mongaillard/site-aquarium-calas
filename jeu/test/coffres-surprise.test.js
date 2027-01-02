// Les coffres surprise : ceux qui s'ouvrent avec des Couronnes. Leur contenu est tiré au
// sort parmi toutes les troupes du jeu ; leurs chances, affichées avant l'achat, sont les vraies.
// Lancement : node test/coffres-surprise.test.js

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { PROGRESSION as R } from '../js/progression-config.js';
import { profilNeuf, migrerProfil, coffresSurprise, acheterCoffre, ouvrirCoffre, catalogueBoutique, probabilitesDe, aleaDeGraine, acheterTroupe } from '../js/progression.js';
import { ouvrirProgression, installerProgression, reglerPeuple } from '../js/progression-ecrans.js';
import { PRODUITS } from '../js/achats.js';
import { COLLECTIONS } from '../js/collections-config.js';
import { PROGRESSION_KEY } from '../js/save.js';
import { AGE } from '../outils/ios/fiche-appstore.mjs';

const RACINE = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
let failures = 0;
function check(label, condition, detail = '') {
  if (!condition) failures++;
  console.log(`[${condition ? '  ok  ' : ' FAIL '}] ${label}${detail ? ' — ' + detail : ''}`);
}
const egal = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const C = R.boutique.coffres;
const TYPES = Object.keys(C);
const TROUPES = Object.keys(R.troupes).filter((t) => !R.troupes[t].aVenir);
const AVANCEES = TROUPES.filter((t) => R.troupes[t].gratuite);
const riche = (n = 5000) => ({ ...profilNeuf(), couronnes: n });
const TOUS = COLLECTIONS.filter((c) => c.source === 'coffres').flatMap((c) => c.emblemes);
/** Un joueur qui a tout : chaque troupe au niveau maximum, chaque emblème. */
const comble = () => { const p = riche(); for (const t of TROUPES) { p.debloquees[t] ||= 'achat'; p.troupes[t] = { niveau: R.niveauMax, fragments: 0 }; } p.pieces = [...new Set([...p.pieces, ...TOUS])]; return p; };

console.log('--- Les réglages ---');
check('trois coffres surprise, d’argent, d’or, légendaire, du moins cher au plus cher — des Couronnes entières', egal(TYPES, ['argent', 'or', 'legendaire']) && egal(Object.values(C), [40, 150, 500]));
check('aucun coffre ne s’achète directement en argent réel : les produits des magasins sont des Couronnes et l’offre de bienvenue', PRODUITS.every((p) => p.genre === 'lot' || p.id === 'bienvenue'));
check('une nouvelle ligue paie de quoi en ouvrir un sans rien dépenser', R.boutique.parLigue >= C.argent);
check('la boutique les annonce, avec leurs chances', egal(catalogueBoutique(riche(), 1_800_000_000, '2027-01-05').coffres, coffresSurprise()) && coffresSurprise().every((c) => egal(c.chances, probabilitesDe(c.type)) && c.prixEclats === c.prix * R.boutique.change));

console.log('\n--- Le hasard, parmi toutes les troupes ---');
for (const type of TYPES) {
  const alea = aleaDeGraine(`surprise|${type}`), N = 6000, sorties = {}, vues = {};
  let tirages = 0;
  for (let k = 0; k < N; k++) {
    const r = acheterCoffre(riche(), type, alea);
    r.tirages.forEach((t) => { tirages++; sorties[t.troupe] = (sorties[t.troupe] || 0) + 1; (vues[t.genre] ||= {})[t.categorie] = (vues[t.genre][t.categorie] || 0) + 1; });
  }
  const p = probabilitesDe(type);
  const pire = Math.max(...p.groupes.flatMap((g) => g.lignes.map((l) => Math.abs(100 * (vues[g.genre][l.categorie] || 0) / (N * g.nombre) - l.pourCent))));
  check(`${R.coffres[type].nom} : les ${TROUPES.length} troupes en sortent, et leurs chances sont celles qu’on affiche`, Object.keys(sorties).length === TROUPES.length && TROUPES.length === 17 && pire < 1.5, `écart le plus grand ${pire.toFixed(2)} point`);
  const parts = R.categories.map((c) => { const n = TROUPES.filter((t) => R.troupes[t].categorie === c).map((t) => sorties[t]); return Math.max(...n) / Math.min(...n); });
  check('… dans une catégorie, chaque troupe a la même chance', Math.max(...parts) < 1.35, parts.map((x) => x.toFixed(2)).join(' '));
}
{
  // (Les chances affichées valent pour tout le monde : elles ne dépendent ni de ce qu'on a, ni du niveau.)
  const suite = (p) => { const alea = aleaDeGraine('meme'); return Array.from({ length: 40 }, () => acheterCoffre(p, 'or', alea).tirages.map((t) => t.troupe)); };
  check('un joueur neuf et un joueur comblé tirent les mêmes troupes à hasard égal', egal(suite(riche()), suite(comble())));
  const alea = aleaDeGraine('neuve');
  let r; do r = acheterCoffre(riche(), 'or', alea); while (!r.tirages.some((t) => t.nouvelle));
  const t = r.tirages.find((x) => x.nouvelle);
  check('une troupe qu’on n’avait pas est à soi : débloquée, dite nouvelle une seule fois, avec ses fragments', AVANCEES.includes(t.troupe) && r.profil.debloquees[t.troupe] === 'coffre' && r.profil.troupes[t.troupe].fragments > 0
    && r.evenements.filter((e) => e.type === 'troupeDebloquee' && e.troupe === t.troupe && e.origine === 'coffre').length === 1);
  check('… elle le reste après un aller-retour par la sauvegarde, et ne se rachète pas', migrerProfil(JSON.parse(JSON.stringify(r.profil))).debloquees[t.troupe] === 'coffre' && acheterTroupe(r.profil, t.troupe, 1_800_000_000).erreur === 'dejaDebloquee');
  const offre = { ...riche(), boutique: { ...profilNeuf().boutique, offreLigue: { troupe: t.troupe, jusqua: 1_900_000_000 } } };
  const alea2 = aleaDeGraine('offre'); let q; do q = acheterCoffre(offre, 'legendaire', alea2); while (!q.tirages.some((x) => x.troupe === t.troupe));
  check('… et l’offre de ligue qui portait sur elle s’en va', q.profil.boutique.offreLigue === null);
  const plein = acheterCoffre(comble(), 'legendaire', aleaDeGraine('plein'));
  const attendus = plein.tirages.reduce((s, x) => s + R.coffres.legendaire.fragments[x.categorie] * R.eclatsParFragment, 0) + plein.pieces.reduce((s, x) => s + x.eclats, 0) + R.collections.eclats.parCoffre.legendaire;
  check('tout au niveau maximum : les fragments deviennent des Éclats, comptés juste', plein.tirages.every((x) => x.fragments === 0 && x.eclats > 0) && plein.eclats === attendus && plein.profil.eclats === attendus && TROUPES.every((x) => plein.profil.troupes[x].fragments === 0));
  const alea3 = aleaDeGraine('rendu');
  check('un coffre ne rend jamais autant d’Éclats qu’il en coûte : pas de coffre sans fin', TYPES.every((x) => Array.from({ length: 800 }, () => acheterCoffre(comble(), x, alea3).eclats).every((n) => n < C[x] * R.boutique.change)));
}

console.log('\n--- Payer ---');
{
  const alea = () => 0.5;
  check('trop peu de Couronnes : rien ne part, l’écart est dit', egal(acheterCoffre(riche(60), 'or', alea), { erreur: 'fonds', manque: 90 }));
  const un = acheterCoffre(riche(), 'or', alea);
  check('le prix part une fois, le journal garde ce que le coffre a donné', un.profil.couronnes === 4850 && un.profil.journal.at(-1).article === 'coffre' && un.profil.journal.at(-1).couronnes === 150);
  check('on peut en ouvrir autant qu’on veut', acheterCoffre(un.profil, 'or', alea).profil.couronnes === 4700);
  const e = acheterCoffre({ ...profilNeuf(), eclats: 1500 }, 'or', alea, 'eclats');
  check('au change, avec des Éclats gagnés en jouant : dix pour une Couronne', e.profil.couronnes === 0 && e.profil.eclats === e.eclats && e.profil.journal.at(-1).payeEn === 'eclats' && e.profil.journal.at(-1).paye === 1500);
  check('rang inconnu ou hasard absent : refusé sans rien toucher', ['bois', 'toString', null].every((t) => acheterCoffre(riche(), t, alea).erreur === 'pasEnVente') && acheterCoffre(riche(), 'or').erreur === 'alea');
}
{
  const p = { ...profilNeuf(), coffres: [{ type: 'or', origine: 'semaine' }] }, alea = aleaDeGraine('gagne');
  check('un coffre GAGNÉ n’a pas changé : il ne donne que des troupes débloquées', Array.from({ length: 400 }, () => ouvrirCoffre(p, 0, alea)).every((r) => r.tirages.every((t) => p.debloquees[t.troupe]) && !r.surprise));
  check('acheter ne touche pas aux coffres gagnés', egal(acheterCoffre({ ...p, couronnes: 500 }, 'argent', alea).profil.coffres, p.coffres));
}

console.log('\n--- Les écrans ---');
{
  const memoire = new Map();
  let plein = false;
  Object.defineProperty(globalThis, 'localStorage', { value: { getItem: (k) => (memoire.has(k) ? memoire.get(k) : null), setItem: (k, v) => { if (plein) throw new Error('plein'); memoire.set(k, String(v)); }, removeItem: (k) => { memoire.delete(k); } }, configurable: true, writable: true });
  const noeud = { innerHTML: '', classList: { add() {}, remove() {} }, querySelector: () => null };
  let clic = null;
  Object.defineProperty(globalThis, 'document', { value: { getElementById: (id) => (id === 'progression' ? noeud : null), addEventListener: (t, f) => { if (t === 'click') clic = f; } }, configurable: true, writable: true });
  const toucher = (dataset) => clic({ target: { closest: () => ({ dataset }) } });
  const texte = () => noeud.innerHTML.replace(/<[^>]*>/g, ' ').replace(/\s+/g, ' ');
  const lu = () => JSON.parse(memoire.get(PROGRESSION_KEY));
  installerProgression({}); reglerPeuple('atlante');
  for (const ecran of ['coffres', 'boutique']) {
    memoire.set(PROGRESSION_KEY, JSON.stringify(riche(200)));
    ouvrirProgression(ecran);
    check(`${ecran} : les trois coffres, leurs chances et leur prix, avant tout paiement`, /<h3>Coffres surprise<\/h3>/.test(noeud.innerHTML) && (noeud.innerHTML.match(/class="prog-article prog-coffre-surprise"/g) || []).length === 3
      && /4 tirages : commune 60.%, rare 30.%, épique 10.%/.test(texte()) && TYPES.every((t) => noeud.innerHTML.includes(`data-ecran="probas" data-arg="${t}+"`)), texte().match(/4 tirages.{40}/)?.[0]);
    check(`${ecran} : rien ne dit d’avance ce qu’il y a dedans`, /Tu découvres ce qu’il y a dedans en l’ouvrant/.test(texte()) && !/prog-tirage/.test(noeud.innerHTML));
    toucher({ act: 'acheterCoffre', arg: 'legendaire' });
    check(`${ecran} : trop cher, il dit ce qu’il manque`, /Il te manque\s+300\s+pour cet achat/.test(texte()) && lu().couronnes === 200);
    toucher({ act: 'acheterCoffre', arg: 'or' });
    check(`${ecran} : premier toucher, il demande confirmation sans rien prendre`, /data-act="acheterCoffre" data-arg="or" data-i="1">Toucher encore/.test(noeud.innerHTML) && lu().couronnes === 200);
    plein = true; toucher({ act: 'acheterCoffre', arg: 'or', i: '1' }); plein = false;
    check(`${ecran} : téléphone plein, l’achat n’a pas lieu et l’écran le dit`, /cet achat n’a pas été fait/.test(texte()) && lu().couronnes === 200);
    toucher({ act: 'acheterCoffre', arg: 'or', i: '1' });
    check(`${ecran} : second toucher, le coffre s’ouvre et dit ce qu’il donne`, /class="prog-ouverture" data-type="or"/.test(noeud.innerHTML) && (noeud.innerHTML.match(/class="prog-tirage"/g) || []).length === 7 && lu().couronnes === 50 && Object.values(lu().troupes).some((t) => t.fragments > 0));
    check(`${ecran} : plus assez pour un autre : il le dit, et mène à la boutique`, /Il te manque\s+100\s+pour en ouvrir un autre/.test(texte()) && /class="btn primary" data-ecran="boutique"/.test(noeud.innerHTML) && !/data-act="acheterCoffre"/.test(noeud.innerHTML));
    memoire.set(PROGRESSION_KEY, JSON.stringify(riche(320)));
    ouvrirProgression(ecran); toucher({ act: 'acheterCoffre', arg: 'or' }); toucher({ act: 'acheterCoffre', arg: 'or', i: '1' });
    check(`${ecran} : coffre après coffre, un seul toucher à chaque fois, le prix écrit dessus`, /class="btn primary prog-encore" data-act="acheterCoffre" data-arg="or" data-i="1" data-m="0">Encore un/.test(noeud.innerHTML) && lu().couronnes === 170);
    toucher({ act: 'acheterCoffre', arg: 'or', i: '1', m: '0' });
    check(`${ecran} : … et il s’ouvre aussitôt`, /class="prog-scene"/.test(noeud.innerHTML) && lu().couronnes === 20);
  }
  ouvrirProgression('probas', 'or+');
  check('toutes les chances : les tableaux, la règle du tirage, et les dix-sept troupes qui peuvent en sortir', /parmi toutes celles du jeu/.test(texte()) && !/une de tes troupes débloquées/.test(texte()) && (noeud.innerHTML.match(/<span class="prog-sorties">([\s\S]*?)<\/li>/g) || []).join('').split('<small>').length - 1 === 17);
  ouvrirProgression('probas', 'or');
  check('un coffre gagné garde sa règle à lui', /une de tes troupes débloquées/.test(texte()) && !/Ce qui peut en sortir/.test(texte()));
}

console.log('\n--- La fiche des magasins ---');
{
  const lire = (f) => fs.readFileSync(path.join(RACINE, 'magasin/fiche', f), 'utf8');
  check('le questionnaire d’âge déclare les coffres à butin, et les réponses disent pourquoi', AGE.lootBox === true && /Coffres à butin \(« loot boxes »\) \| \*\*Oui\*\*/.test(lire('reponses.md')));
  check('les notes pour l’examen disent où se lisent les chances', /Loot boxes: [\s\S]*odds[\s\S]*before purchase/.test(lire('reponses.md')) && !/Nothing random is ever sold/.test(lire('reponses.md')));
  check('chaque description le dit au joueur : au hasard, chances affichées', /coffre surprise \(au hasard, chances affichées, pas en Belgique\)/.test(lire('fr.md')) && /surprise chest \(random contents, odds shown before you buy; not in Belgium\)/.test(lire('en.md')) && /cofre sorpresa \(al azar, probabilidades/.test(lire('es.md')));
}

console.log(`\n${failures === 0 ? 'Tous les tests passent' : failures + ' test(s) en échec'}`);
process.exit(failures === 0 ? 0 : 1);
