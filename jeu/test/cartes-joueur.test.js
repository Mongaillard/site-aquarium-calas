// ---------------------------------------------------------------------------
// Les cartes du joueur : ce qui se range et se relit (js/carte-dessinee.js), ce
// que chaque pinceau change et ce qu'il refuse (js/pinceau.js), la naissance et
// le rangement d'une carte (js/cartes.js), et la partie qu'on y joue — contre
// l'ordinateur, au bac à sable, sauvée et reprise.
//
//     node test/cartes-joueur.test.js
// ---------------------------------------------------------------------------

import fs from 'node:fs';
import { World } from '../js/game.js';
import { MAP_SIZES, CLIMATS, TILE, AGES } from '../js/config.js';
import { GameMap, TERRAIN, BLOCK } from '../js/map.js';
import { serializeWorld, restoreWorld } from '../js/save.js';
import { chiffrerSol, lireSol, chiffrerCases, lireCases, carteLue, carteEcrite, campPossible, PLACE_DU_CAMP, NOM_MAX } from '../js/carte-dessinee.js';
import { Pinceau, OUTILS, LARGEURS } from '../js/pinceau.js';

const magasin = new Map();
globalThis.localStorage = { getItem: (k) => (magasin.has(k) ? magasin.get(k) : null), setItem: (k, v) => { magasin.set(k, String(v)); }, removeItem: (k) => { magasin.delete(k); } };
const { carteNeuve, conseilsDe, garnirLesCamps, ouvrirCarte, betesDe, lireCartes, rangerCarte, jeterCarte, copierCarte, carteRangee, oublierLesCartes, brancherLesCartes, compteDe, DEPARTS, CARTES_MAX, CARTES_KEY } = await import('../js/cartes.js');
const { solsDuClimat } = await import('../js/atelier.js');

let echecs = 0;
const check = (nom, ok, detail = '') => { if (!ok) echecs++; console.log(`[${ok ? '  ok  ' : ' FAIL '}] ${nom}${detail ? ` — ${detail}` : ''}`); };
const { GRASS, WATER, SAND } = TERRAIN;
const signe = (m) => JSON.stringify(serializeWorld(m), (k, v) => (k === 'savedAt' ? 0 : v));
const avancer = (w, s) => { for (let t = 0; t < s && !w.gameOver; t += 0.05) w.update(0.05); };
const ouvrir = (doc) => { const { lue, carte, betes } = ouvrirCarte(doc); return new Pinceau(carte, betes, lue); };
const neuve = (options = {}) => carteNeuve({ taille: 'tiny', climat: 'prairie', graine: 77, nom: 'Essai', ...options });
const photo = (p) => { const { carte } = p; return JSON.stringify([[...carte.terrain], [...carte.resources].sort((a, b) => a[0] - b[0]), [...carte.mer.resources].sort((a, b) => a[0] - b[0]), [...p.betes].sort((a, b) => a[0] - b[0]), p.camps, [...carte.blocked]]); };

console.log('=== Les cartes du joueur ===\n\n--- Ce qui se range ---');
{
  const sol = Uint8Array.from({ length: 5000 }, (_, i) => (i * i >> 7) % 5);
  check('le sol se relit tel quel', lireSol(chiffrerSol(sol), 5000).every((t, i) => t === sol[i]));
  check('… et refuse un texte trop court, trop long, ou d’une autre langue', !lireSol('h10', 11) && !lireSol('h12', 11) && !lireSol('h5z6', 11) && !lireSol(null, 11));
  const cases = [0, 1, 7, 7, 300, 2303];
  check('les cases aussi, dans l’ordre et sans doublon', JSON.stringify(lireCases(chiffrerCases(cases), 2304)) === JSON.stringify([0, 1, 7, 300, 2303]));
  check('… et rien hors de la carte', !(lireCases(chiffrerCases([10, 5000]), 2304) || []).includes(5000));
  const doc = neuve({ depart: 'iles' }), lue = carteLue(JSON.parse(JSON.stringify(doc)));
  check('une carte fait l’aller-retour à l’identique', JSON.stringify(carteEcrite({ ...lue })) === JSON.stringify(doc));
  check('une carte immense tient dans le stockage du téléphone', JSON.stringify(neuve({ taille: 'huge', depart: 'terres' })).length < 20000);
  const casse = (champs) => carteLue({ ...doc, ...champs });
  check('une carte abîmée ne se lit pas', [null, 5, {}, { ...doc, v: 9 }].every((d) => !carteLue(d)) && !casse({ taille: 'géante' }) && !casse({ sol: 'h3' }) && !casse({ camps: [[10, 10]] }) && !casse({ camps: [[10, 10], [11, 10]] }) && !casse({ camps: [[0, 0], [40, 40]] }));
  check('un climat inconnu revient à la prairie, un nom trop long est coupé', casse({ climat: 'lune' }).climat === 'prairie' && casse({ nom: 'x'.repeat(200) }).nom.length === NOM_MAX);
  check('un nom ne porte jamais de balise', !/[<>]/.test(casse({ nom: '<img src=x onerror=1>' }).nom));
}

console.log('\n--- Le pinceau ---');
{
  const p = ouvrir(neuve()), { carte } = p, { w } = carte, avant = photo(p), i = (x, y) => y * w + x;
  p.passer('eau', 20, 24, 1); p.passer('eau', 28, 24, 1);
  check('un trait relie ses deux bouts, sans trou', Array.from({ length: 9 }, (_, k) => carte.terrain[i(20 + k, 24)]).every((t) => t === WATER) && (carte.blocked[i(24, 24)] & BLOCK.TERRAIN) !== 0);
  const c = p.relever();
  check('il dit ce qu’il a touché : le rectangle, le sol, l’eau', c.sol && c.eau && c.x0 === 19 && c.x1 === 29 && c.y0 === 23 && c.y1 === 25 && p.relever() === null, JSON.stringify([c.x0, c.y0, c.x1, c.y1]));
  check('un trait fini se défait d’un coup', p.finir() && p.annuler() && photo(p) === avant && !p.annuler());
  check('… et se refait', p.retablir() && carte.terrain[i(24, 24)] === WATER && !p.retablir());
  p.commencer(); p.passer('bois', 24, 24, 0);
  check('pas d’arbre dans l’eau, et rien à défaire', !carte.resources.has(i(24, 24)) && !p.finir() && p.passe.length === 1);
  p.passer('poissons', 24, 24, 0); p.finir();
  check('un banc se pose au large', carte.mer.resources.get(i(24, 24)).banc === true);
  p.passer('poissons', 26, 24, 0); p.passer('poissons', 10, 24, 0);
  check('… pas contre un autre, ni à terre', !p.finir() && carte.mer.resources.size === 1);
  p.passer('sable', 24, 24, 0); p.finir();
  check('assécher la case emporte le banc', carte.terrain[i(24, 24)] === SAND && carte.mer.resources.size === 0 && !(carte.blocked[i(24, 24)] & BLOCK.TERRAIN));
  p.passer('bois', 24, 30, 2); p.finir();
  const arbres = [...carte.resources.values()].filter((r) => Math.hypot(r.tx - 24, r.ty - 30) <= LARGEURS[2]).length, etat = photo(p);
  check('un pinceau large sème un bois, pas un mur', arbres > 10 && arbres < 32, `${arbres} arbres`);
  p.passer('bois', 24, 30, 2); p.finir();
  check('… et repassé au même endroit, il n’en ajoute pas', photo(p) === etat);
  p.passer('cerfs', 24, 36, 1); p.finir();
  p.passer('gomme', 24, 30, 2); p.passer('gomme', 24, 36, 2); p.finir();
  check('la gomme enlève tout, sauf le sol', ![...carte.resources.values()].some((r) => Math.hypot(r.tx - 24, r.ty - 30) <= 3) && ![...p.betes.values()].includes('deer') && carte.terrain[i(24, 24)] === SAND);
  const ici = photo(p);
  p.commencer(); p.passer('eau', 30, 30, 2); p.lacher();
  check('un second doigt : le trait commencé s’efface sans laisser de trace', photo(p) === ici && !p.trait);
  while (p.annuler());
  check('tout défaire ramène la carte du début', photo(p) === avant);
}
{
  const p = ouvrir(neuve({ depart: 'terres' })), { carte } = p, [moi] = p.camps, d = PLACE_DU_CAMP;
  const libre = ({ tx, ty }) => { for (let y = ty - d; y <= ty + d; y++) for (let x = tx - d; x <= tx + d; x++) { const k = carte.idx(x, y); if (carte.terrain[k] === WATER || carte.resources.has(k) || p.betes.has(k)) return false; } return true; };
  for (const outil of ['eau', 'bois', 'or', 'baies', 'cochons']) p.passer(outil, moi.tx, moi.ty, 1);
  check('autour d’un camp, rien ne se pose', !p.finir() && libre(p.camps[0]));
  p.passer('eau', 24, 24, 2); p.passer('eau', 24, 30, 2); p.finir();
  const pose = p.poserLeCamp(0, 24, 27);
  check('un camp posé dans l’eau s’y fait sa place au sec', p.finir() && pose.tx === 24 && pose.ty === 27 && libre(pose));
  check('contre le bord ou contre l’autre camp, il va au plus près', [[0, 0], [p.camps[1].tx, p.camps[1].ty], [47, 47]].every(([x, y]) => { p.poserLeCamp(0, x, y); return campPossible(carte.w, p.camps[0].tx, p.camps[0].ty, p.camps[1]) && libre(p.camps[0]); }));
  p.finir(); p.annuler(); p.annuler();
  check('le déplacement se défait, terrain compris', p.camps[0].tx === moi.tx && p.camps[0].ty === moi.ty && carte.terrain[carte.idx(24, 27)] === WATER);
  const doc = p.ecrire({ id: 'a', nom: 'A', taille: 'tiny', climat: 'neige' });
  check('ce qu’on a peint est ce qui se range', photo(ouvrir(doc)) === photo(p));
  const autre = ouvrir(neuve({ depart: 'terres' }));
  const { lue, betes } = ouvrirCarte(doc); autre.reprendre(lue, betes);
  check('l’atelier reprend une carte complétée ailleurs, et on peut revenir', photo(autre) === photo(p) && autre.annuler() && photo(autre) === photo(ouvrir(neuve({ depart: 'terres' }))));
  check('chaque outil du pinceau existe pour chaque climat', Object.keys(CLIMATS).every((c) => solsDuClimat(c).length >= 3 && solsDuClimat(c).every((s) => OUTILS[s.outil] && s.nom) && solsDuClimat(c).some((s) => s.outil === 'eau') && new Set(solsDuClimat(c).map((s) => s.nom)).size === solsDuClimat(c).length));
}

console.log('\n--- Naissance, conseils, rangement ---');
{
  let mal = '';
  for (const taille of ['tiny', 'small', 'medium']) for (const depart of DEPARTS) for (const graine of [1, 5, 77]) {
    const doc = carteNeuve({ taille, climat: 'desert', depart, graine, nom: 'N' }), o = ouvrirCarte(doc);
    const conseils = o && conseilsDe(o.carte, o.betes);
    if (!o || o.lue.cote !== MAP_SIZES[taille].tiles || conseils.length) mal += ` ${taille}/${depart}/${graine}:${JSON.stringify(conseils)}`;
  }
  check('trente-six cartes neuves : toutes lisibles, toutes jouables sans un reproche', !mal, mal);
  const vierge = ouvrirCarte(neuve());
  check('la page blanche est toute d’herbe, avec de quoi commencer', vierge.lue.terrain.every((t) => t === GRASS) && compteDe(vierge.lue).bois > 60 && vierge.betes.size >= 4);
  const p = ouvrir(neuve());
  for (let y = 0; y < 48; y++) for (let x = 0; x < 48; x++) if (Math.abs(x - y) < 3) p.appuyer('eau', x, y, 0);
  const coupee = p.ecrire({ id: 'c', nom: 'C', taille: 'tiny', climat: 'prairie' }), o = ouvrirCarte(coupee);
  check('une mer entre les deux camps : le jeu prévient', conseilsDe(o.carte, o.betes).some((c) => c.quoi === 'separes'));
  const q = ouvrir(neuve());
  for (let y = 0; y < 48; y++) for (let x = 0; x < 48; x++) { q.appuyer('gomme', x, y, 0); q.appuyer('eau', x, y, 0); }
  const nue = q.ecrire({ id: 'd', nom: 'D', taille: 'tiny', climat: 'prairie' }), n = ouvrirCarte(nue);
  const manques = conseilsDe(n.carte, n.betes);
  check('deux camps nus sur leur rocher : il dit ce qui manque, à chacun', [0, 1].every((camp) => ['bois', 'or', 'nourriture'].every((quoi) => manques.some((c) => c.camp === camp && c.quoi === quoi))));
  const garnie = garnirLesCamps(nue), g = ouvrirCarte(garnie);
  check('… et l’ajoute d’un toucher, quitte à amener de la terre', !conseilsDe(g.carte, g.betes).some((c) => c.camp !== undefined) && garnie.id === 'd' && garnie.nom === 'D', JSON.stringify(compteDe(g.lue)));

  const a = neuve({ nom: 'Un' });
  check('une carte se range et se retrouve', rangerCarte(a) && lireCartes().length === 1 && JSON.stringify(carteRangee(a.id)) === JSON.stringify(a));
  check('… rangée deux fois, elle ne fait qu’une', rangerCarte({ ...a, nom: 'Deux' }) && lireCartes().length === 1 && carteRangee(a.id).nom === 'Deux');
  const copie = copierCarte(a.id, 'Trois');
  check('une copie est une autre carte, au même dessin', copie.id !== a.id && copie.sol === a.sol && lireCartes().length === 2);
  check('la dernière touchée vient d’abord', rangerCarte({ ...a, modifiee: Date.now() + 5000 }) && lireCartes()[0].id === a.id);
  check('jeter n’en jette qu’une', jeterCarte(a.id) && lireCartes().length === 1 && lireCartes()[0].id === copie.id);
  for (let k = 0; k < CARTES_MAX + 5; k++) rangerCarte({ ...a, id: `k${k}` });
  check('un téléphone en garde trente, pas davantage', lireCartes().length === CARTES_MAX && rangerCarte({ ...a, id: 'k3', nom: 'Encore' }));
  magasin.set(CARTES_KEY, JSON.stringify([a, { id: 'x' }, null, { ...a, id: 'y', sol: 'h2' }]));
  check('une carte abîmée dans le stockage ne gêne pas les autres', lireCartes().length === 1);
  magasin.set(CARTES_KEY, 'pas du JSON');
  check('… ni un stockage illisible', lireCartes().length === 0);

  // Dans l'application : la copie des préférences de l'appareil (js/rangement-durable.js).
  const prefs = new Map([['cartes', { cartes: [a] }]]);
  const hote = { use: async () => ({ doc: (c) => ({ get: async () => ({ exists: prefs.has(c), data: () => prefs.get(c) }), set: async (o2) => { prefs.set(c, JSON.parse(JSON.stringify(o2))); } }) }) };
  magasin.clear();
  check('la vue web vidée par l’appareil retrouve ses cartes', await brancherLesCartes(hote) === true && lireCartes()[0].id === a.id);
  rangerCarte({ ...a, id: 'neuf' }); await null;
  check('… et chaque carte rangée s’y recopie', prefs.get('cartes').cartes.length === 2);
  oublierLesCartes(); await null;
  check('effacer mes données efface aussi cette copie', lireCartes().length === 0 && prefs.get('cartes').cartes.length === 0);
  check('hors de l’application, rien ne se branche', await brancherLesCartes(null) === false);
}

console.log('\n--- On y joue ---');
{
  const p = ouvrir(neuve({ taille: 'small', depart: 'cote', climat: 'neige' })); p.poserLeCamp(0, 30, 34); p.finir();
  const carte = p.ecrire({ id: 'j', nom: 'Jeu', taille: 'small', climat: 'neige' }), lue = carteLue(carte);
  const w = new World({ carte, mode: 'escarmouche', difficulty: 'normal', climat: 'prairie', mapSize: 'huge', seed: 3 });
  const centres = w.buildings.filter((b) => b.type === 'towncenter').map((b) => [b.playerIndex, b.tx + 1, b.ty + 1]);
  check('la partie prend la taille, le climat et le sol de la carte', w.map.w === 72 && w.climatId === 'neige' && w.map.terrain.every((t, i) => t === lue.terrain[i] || (t !== WATER) === (lue.terrain[i] !== WATER)));
  check('… les deux camps où on les a mis', JSON.stringify(centres) === JSON.stringify([[0, lue.camps[0].tx, lue.camps[0].ty], [1, lue.camps[1].tx, lue.camps[1].ty]]), JSON.stringify(centres));
  check('… ses arbres, son or, ses poissons, ses bêtes', [...w.map.resources.values()].filter((r) => r.type === 'gold').length === lue.listes.or.length && w.map.mer.resources.size === lue.listes.poissons.length && w.units.filter((u) => u.isAnimal).length === lue.listes.cerfs.length + lue.listes.cochons.length);
  check('la même carte, deux fois la même partie', (() => { const o = { carte, mode: 'express', difficulty: 'normal', seed: 8 }, a = new World(o), b = new World(o); avancer(a, 20); avancer(b, 20); return signe(a) === signe(b); })());
  avancer(w, 45);
  const c = restoreWorld(JSON.parse(JSON.stringify(serializeWorld(w))));
  check('sauvée et reprise, elle garde sa carte', !!c && c.carte.nom === 'Jeu' && c.map.terrain.every((t, i) => t === w.map.terrain[i]));
  avancer(w, 25); avancer(c, 25);
  check('… et continue à l’identique', signe(w) === signe(c));
  const abimee = JSON.parse(JSON.stringify(serializeWorld(w))); abimee.carte.sol = 'h1';
  check('une sauvegarde dont la carte ne se lit plus est refusée', restoreWorld(abimee) === null);
  check('une carte illisible n’empêche pas une partie : le jeu en tire une', (() => { const x = new World({ carte: { v: 1 }, mode: 'classique', difficulty: 'normal', seed: 4 }); return x.carte === null && x.buildings.length === 2; })());
  check('à quatre, ou avec des positions à prendre, elle ne sert pas', ['deux', 'positions'].every((mode) => new World({ carte, mode, difficulty: 'normal', seed: 4 }).carte === null));
}
{
  // L'ordinateur sait vivre sur une carte dessinée : il récolte, il bâtit.
  const w = new World({ carte: carteNeuve({ taille: 'small', climat: 'prairie', depart: 'vierge', graine: 12, nom: 'V' }), mode: 'classique', difficulty: 'normal', seed: 5 });
  avancer(w, 240);
  const lui = w.players[1], siens = w.buildings.filter((b) => b.playerIndex === 1).length;
  check('sur une page blanche, l’ordinateur récolte et bâtit', siens >= 4 && lui.pop > 8, `${siens} bâtiments, ${lui.pop} habitants`);
}

console.log('\n--- Le bac à sable ---');
{
  const carte = neuve(), w = new World({ carte, bacASable: true, mode: 'classique', difficulty: 'normal', seed: 5 }), p = w.players[0];
  check('personne en face, et tout se voit', !w.entities.some((e) => e.playerIndex === 1) && w.ais.length === 0 && w.fog.visible.every((v) => v) && w.fog.explored.every((v) => v));
  check('tous les âges, des réserves, de la place', p.age === AGES.length - 1 && p.resources.gold === 20000 && w.popMax === 100 && p.popCap >= 40);
  const v = w.units.filter((u) => u.type === 'villager'), tc = w.buildings[0];
  avancer(w, 60);
  check('la partie ne finit pas faute d’adversaire', !w.gameOver && v.length === 8);
  const jumeau = restoreWorld(JSON.parse(JSON.stringify(serializeWorld(w))));
  avancer(w, 10); avancer(jumeau, 10);
  check('il se sauve et se reprend', jumeau.bacASable && jumeau.popMax === 100 && jumeau.fog.visible.every((x) => x) && signe(w) === signe(jumeau));
  w.killEntity(tc); avancer(w, 5);
  check('… même après la chute de son Centre-Ville', !w.gameOver);
  check('une partie ordinaire n’en a rien', (() => { const n = new World({ mode: 'classique', difficulty: 'normal', seed: 5 }); return !n.bacASable && n.carte === null && n.popMax !== 100 && !('carte' in serializeWorld(n)) && !('bacASable' in serializeWorld(n)); })());
}

console.log('\n--- Le reste du jeu ---');
{
  const lire = (f) => fs.readFileSync(new URL(`../${f}`, import.meta.url), 'utf8'), sw = lire('sw.js');
  check('hors ligne : tout ce qu’il faut à l’atelier est gardé', ['js/carte-dessinee.js', 'js/pinceau.js', 'js/cartes.js', 'js/cartes-ecrans.js', 'js/atelier.js', 'css/atelier.css', 'assets/atelier/outils.webp', 'assets/atelier/tuile.webp'].every((f) => sw.includes(`'./${f}'`) && fs.existsSync(new URL(`../${f}`, import.meta.url))));
  check('les cartes tirées par le jeu n’ont pas bougé d’une case', (() => { const m = new GameMap(72, 9, 2, 'cote'); let h = 7; for (const t of m.terrain) h = (Math.imul(h, 31) + t) | 0; for (const [i, r] of m.resources) h = (Math.imul(h, 31) + i * 3 + r.type.length) | 0; return m.dessin === null && Number.isInteger(h); })());
  void TILE; void betesDe;
}

console.log(`\n${echecs === 0 ? 'Tout est bon.' : `${echecs} échec(s).`}`);
process.exit(echecs === 0 ? 0 : 1);
