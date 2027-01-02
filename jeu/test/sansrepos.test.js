// Les Sans-Repos (js/config.js, CIVILISATIONS.mort) : des squelettes nombreux et faibles, leurs ossements, les
// nécromanciens qui les relèvent (js/ossements.js), et leur pouvoir, la Levée (js/pouvoirs.js).
// Lancement : node test/sansrepos.test.js

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { CIVILISATIONS, UNIT_TYPES, TILE, peuplesOfferts, civDe, troupeDe, techDe, nomDe, portraitDe, textesDesTables } from '../js/config.js';
import { World } from '../js/game.js';
import { ficheCiv } from '../js/sprites.js';
import { computeDamage } from '../js/entities.js';
import { POUVOIRS, POUVOIR_DE, GESTES } from '../js/pouvoirs.js';
import { OSSEMENTS } from '../js/ossements.js';
import { userDuPouvoir } from '../js/ai-pouvoirs.js';
import { executer } from '../js/ordres.js';
import { serializeWorld, restoreWorld } from '../js/save.js';

const RACINE = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const lire = (f) => fs.readFileSync(path.join(RACINE, f), 'utf8');

let failures = 0;
function check(label, condition, detail = '') {
  if (!condition) failures++;
  console.log(`[${condition ? '  ok  ' : ' FAIL '}] ${label}${!condition && detail !== '' ? ' — ' + detail : ''}`);
}
const avancer = (w, s) => { for (let i = 0; i < Math.round(s * 20) && !w.gameOver; i++) w.update(1 / 20); };
const partie = (civs = ['mort', 'orque'], extra = {}) => new World({ mode: 'express', difficulty: 'normal', seed: 4242, civs, places: ['distant', 'distant'], ...extra });
const etat = (w) => { const s = serializeWorld(w); delete s.savedAt; return JSON.stringify(s); };
const fini = (w) => w.drainEvents();
const M = CIVILISATIONS.mort, L = POUVOIRS.levee;

/** Une plaine au milieu de la carte, sans personne : le centre, en points du monde. */
function plaine(w, rayon = 13) {
  const c = w.map.w >> 1, l = w.map.h >> 1;
  w.map.clearArea(c, l, rayon);
  for (const u of [...w.units]) if (u.isAnimal) w.killEntity(u, null, true);
  w.fog.explored.fill(1);
  return { x: (c + 0.5) * TILE, y: (l + 0.5) * TILE };
}
const poser = (w, i, type, x, y, stance = 'passive') => { const u = w.spawnUnit(i, type, x, y); u.stance = stance; u.guardPoint = { x: u.x, y: u.y }; return u; };
const miens = (w, type) => w.units.filter((u) => u.playerIndex === 0 && !u.dead && u.type === type);

console.log('--- Le peuple ---');
{
  check('ses noms, ses traits et sa devise passent par la traduction', (() => {
    const vus = []; textesDesTables((o, k) => vus.push(o[k]));
    return [M.devise, ...M.traits, ...Object.values(M.noms).flatMap((n) => [n.name, n.desc].filter(Boolean))].every((t) => vus.includes(t));
  })());
  const T = (t) => troupeDe(t, 'mort');
  check('les traits disent les chiffres du jeu', M.traits[0].includes('un squelette sort de terre pour trois de vos soldats alentour (douze au plus)') && L.part === 3 && L.maxi === 12 && M.traits[0].includes(`${OSSEMENTS.passage} secondes`) && M.traits[2].includes(`${OSSEMENTS.duree} secondes`) && OSSEMENTS.vie === 50
    && T('priest').heal * 2 === UNIT_TYPES.priest.heal && T('hydra').range === 3 && T('hydra').laisse === 4
    && M.noms.priest.desc.includes(`toutes les ${T('priest').releve.cadence} s`) || !M.noms.priest.desc.includes('un toutes les 3 s'));
  check('trois troupes se forment par deux, à une demi-place chacune, et laissent des os', ['militia', 'spearman', 'archer'].every((t) => T(t).paire === 2 && T(t).pop === 0.5 && T(t).os) && !UNIT_TYPES.militia.paire);
  check('chaque troupe a son nom', ['villager', 'militia', 'spearman', 'archer', 'crossbowman', 'horseArcher', 'scout', 'knight', 'priest', 'pavoisier', 'frondeur', 'sapeur', 'ram', 'catapult', 'hydra', 'champion'].every((t) => nomDe(t, 'mort') !== UNIT_TYPES[t].name));
  check('son pouvoir, son geste, sa technologie', POUVOIR_DE.mort === 'levee' && GESTES.levee.join() === 'levee' && techDe('mort') === 'rites');
  check('une partie et une sauvegarde le connaissent', civDe('mort') === 'mort' && partie().players[0].civ === 'mort');
  const types = ['villager', 'militia', 'spearman', 'archer', 'crossbowman', 'horseArcher', 'scout', 'knight', 'priest', 'pavoisier', 'frondeur', 'sapeur', 'ram', 'catapult', 'hydra', 'champion', 'bateauPeche', 'trireme', 'grandNavire'];
  check('il se choisit à l’accueil ; ses troupes et ses navires ont leurs planches et leur portrait, là et gardés hors ligne', !M.enPreparation && peuplesOfferts().includes(M)
    && types.every((t) => /^mor/.test(ficheCiv(t, 'mort').modele) && /portrait-mor-/.test(portraitDe(t, 'mort')) && fs.existsSync(path.join(RACINE, portraitDe(t, 'mort'))) && lire('sw.js').includes(portraitDe(t, 'mort'))));
  check('gardé pour jouer hors ligne', lire('sw.js').includes("'./js/ossements.js'"));
}

console.log('--- Par deux ---');
{
  const w = partie(), p = w.players[0], tc = w.buildings.find((b) => b.playerIndex === 0 && b.type === 'towncenter');
  const caserne = w.spawnBuilding(0, 'barracks', tc.tx + 6, tc.ty, true);
  Object.assign(p.resources, { food: 500, wood: 500, gold: 500 });
  const avant = p.pop, or = p.resources.gold;
  check('la Caserne accepte', w.trainUnit(caserne, 'militia'));
  avancer(w, troupeDe('militia', 'mort').trainTime + 1);
  check('deux squelettes pour le prix d’un, et pour une place', miens(w, 'militia').length === 2 && p.pop === avant + 1 && or - p.resources.gold === UNIT_TYPES.militia.cost.gold, `${miens(w, 'militia').length}, ${p.pop - avant}`);
  p.popCap = p.pop; w.recomputePopulation = () => {};
  w.trainUnit(caserne, 'militia'); avancer(w, 20);
  check('sans une place entière, aucun ne sort', miens(w, 'militia').length === 2);
}

console.log('--- Les ossements ---');
{
  const w = partie(), O = plaine(w), s = poser(w, 0, 'militia', O.x, O.y), autre = poser(w, 0, 'champion', O.x + 40, O.y);
  w.killEntity(s, null); w.killEntity(autre, null);
  check('un squelette laisse des os, un Chevalier revenant n’en laisse pas', w.ossements.tas.length === 1 && w.ossements.tas[0].type === 'militia');
  const corps = (type) => w.effects.filter((fx) => fx.kind === 'cadavre' && fx.type === type).length;
  check('son corps est ce tas d’os, on ne le voit pas deux fois ; celui du Chevalier s’efface comme les autres', corps('militia') === 0 && corps('champion') === 1);
  check('la vue où il est tombé n’entre pas dans la sauvegarde', !('vue' in w.ossements.etat().tas[0]) && 'vue' in w.ossements.tas[0]);
  avancer(w, OSSEMENTS.duree - 1); const la = w.ossements.tas.length; avancer(w, 2);
  check('ils restent leur temps, puis tombent en poussière', la === 1 && w.ossements.tas.length === 0);

  const x = partie(), P = plaine(x), n = poser(x, 0, 'priest', P.x, P.y), loin = poser(x, 0, 'priest', P.x + 12 * TILE, P.y);
  const morts = [0, 1, 2].map((k) => poser(x, 0, 'militia', P.x + (k + 1) * TILE, P.y + TILE));
  avancer(x, 0.5);
  for (const u of morts) x.killEntity(u, null);
  avancer(x, 0.3);
  check('un nécromancien proche en relève un aussitôt, avec la moitié de sa vie', miens(x, 'militia').length === 1 && miens(x, 'militia')[0].hp === Math.round(troupeDe('militia', 'mort').hp / 2) && miens(x, 'militia')[0].relevee);
  check('… et son geste part au même instant', x.time - n.rite < 0.35 && loin.rite < 0);
  avancer(x, n.def.releve.cadence * 2 + 0.5);
  check('… puis les autres, l’un après l’autre', miens(x, 'militia').length === 3 && x.ossements.tas.length === 0);
  check('… et celui qui est trop loin ne fait rien', loin.repriseDuRite <= 0);
  x.killEntity(miens(x, 'militia')[0], null);
  check('relevé une fois, il ne laisse plus rien', x.ossements.tas.length === 0);
  const y = partie(), Q = plaine(y), m = poser(y, 0, 'priest', Q.x, Q.y), mort = poser(y, 0, 'militia', Q.x + TILE, Q.y);
  m.moveTo(Q.x - 5 * TILE, Q.y); avancer(y, 0.2); y.killEntity(mort, null); avancer(y, 0.5);
  check('en marche, il ne relève personne', miens(y, 'militia').length === 0);
  const z = partie(['orque', 'mort']), R = plaine(z), sien = poser(z, 1, 'priest', R.x, R.y), g = poser(z, 0, 'militia', R.x + TILE, R.y);
  z.killEntity(g, sien); avancer(z, 1);
  check('les morts des autres peuples restent où ils sont', z.ossements.tas.length === 0 && miens(z, 'militia').length === 0);
}
{
  const w = partie(), O = plaine(w);
  w.applyTech(w.players[0], 'rites');
  poser(w, 0, 'priest', O.x, O.y);
  const s = poser(w, 0, 'archer', O.x + TILE, O.y), plus = poser(w, 0, 'militia', O.x + 9 * TILE, O.y);
  avancer(w, 0.3); w.killEntity(s, null); w.killEntity(plus, null); avancer(w, 0.3);
  check('avec les Rites interdits, il se relève avec toute sa vie', miens(w, 'archer').length === 1 && miens(w, 'archer')[0].hp === miens(w, 'archer')[0].maxHp);
  avancer(w, OSSEMENTS.duree + 5);
  check('… et les os attendent deux fois plus longtemps', w.ossements.tas.length === 1);
}

console.log('--- Sans ossements : il appelle ---');
{
  const A = troupeDe('priest', 'mort').appelle;
  check('le texte dit ses chiffres', M.noms.priest.desc.includes(`un de terre toutes les ${A.cadence} s`) && M.traits[2].includes(`toutes les ${A.cadence} secondes, pour ${OSSEMENTS.passage} secondes`));
  const w = partie(), O = plaine(w), n = poser(w, 0, 'priest', O.x, O.y), sortis = () => miens(w, 'militia').filter((u) => u.jusque);
  avancer(w, 4);
  check('personne en vue : la terre reste fermée', sortis().length === 0);
  const g = poser(w, 1, 'champion', O.x + (A.vue - 2) * TILE, O.y); g.maxHp = g.hp = 1e5;
  const pop = w.players[0].pop; avancer(w, 0.7);
  check('l’ennemi en vue, un squelette sort de terre, sans prendre de place', sortis().length === 1 && w.players[0].pop === pop && sortis()[0].leve > w.time && w.effects.some((fx) => fx.terre));
  check('… entre l’ennemi et lui, son geste avec', sortis()[0].x > n.x && w.time - n.rite < 0.8);
  avancer(w, A.cadence - 1.5); const encore = sortis().length; avancer(w, 2);
  check('un seul à la fois, le suivant à son heure', encore === 1 && sortis().length === 2);
  let plus = 0; for (let k = 0; k < 60; k++) { avancer(w, 1); plus = Math.max(plus, sortis().length); }
  check('jamais plus de deux debout pour un seul nécromancien', plus <= Math.ceil(OSSEMENTS.passage / A.cadence) && plus > 0, `${plus}`);
  const x = partie(), P = plaine(x), m = poser(x, 0, 'priest', P.x, P.y), tombe = poser(x, 0, 'militia', P.x + TILE, P.y); poser(x, 1, 'champion', P.x + 6 * TILE, P.y).hp = 1e5;
  x.killEntity(tombe, null); avancer(x, 0.2);
  check('un corps à terre passe d’abord', miens(x, 'militia').length === 1 && miens(x, 'militia')[0].relevee && !(m.repriseDeLAppel > 0));
  avancer(x, 3.5); const y = restoreWorld(serializeWorld(x)); avancer(x, 12); avancer(y, 12);
  check('la sauvegarde reprend l’appel où il en était', etat(x) === etat(y) && miens(x, 'militia').length > 1);
}

console.log('--- Contre les murs ---');
{
  // (Au moins un point par coup : une paire, vendue au prix d'un seul soldat, en ôtait deux, et rasait un Centre-Ville deux fois plus vite.)
  const w = partie(), [a, o] = w.players, tc = w.buildings.find((b) => b.playerIndex === 1 && b.type === 'towncenter'), tour = w.placeBuilding(1, 'tower', tc.tx - 6, tc.ty - 6, []) || tc;
  const paire = (t, cible) => 2 * computeDamage(w.defTroupe(t, 0), a, cible), seul = (t, cible) => Math.max(1, 2 * w.defTroupe(t, 0).attack - (w.defTroupe(t, 0).attackType === 'pierce' ? cible.pierceArmor() : cible.meleeArmor()));
  check('une paire de squelettes cogne un bâtiment comme un seul soldat de leur force à deux', ['militia', 'archer'].every((t) => [tc, tour].every((b) => paire(t, b) === seul(t, b))), ['militia', 'archer'].map((t) => `${paire(t, tc)} ${seul(t, tc)}`).join(' ; '));
  check('… et une paire d’archers pas mieux qu’un archer', paire('archer', tc) === computeDamage(w.defTroupe('archer', 1), o, tc), `${paire('archer', tc)}`);
  const cible = poser(w, 1, 'militia', 5 * TILE, 5 * TILE);
  check('contre une troupe, chacun garde son coup', computeDamage(w.defTroupe('militia', 0), a, cible) === w.defTroupe('militia', 0).attack - cible.meleeArmor());
}

console.log('--- La Levée, à la mesure de la troupe ---');
{
  const compte = (n) => { const w = partie(), O = plaine(w); for (let k = 0; k < n; k++) poser(w, 0, 'militia', O.x + (k % 8 - 4) * 12, O.y + Math.floor(k / 8) * 12); return w.pouvoirs.appeleParLaLevee(0, O.x, O.y); };
  const suite = [0, 3, 12, 30, 60].map(compte);
  check('personne autour : un seul ; trois : un ; douze : quatre ; trente : dix ; soixante : douze, pas plus', suite.join() === '1,1,4,10,12', suite.join());
}

console.log('--- La Levée ---');
{
  const w = partie(), O = plaine(w), p = w.players[0];
  for (let k = 0; k < 9; k++) poser(w, 0, 'champion', O.x + (k % 3 - 1) * TILE, O.y + 2 * TILE + Math.floor(k / 3) * TILE);
  poser(w, 0, 'champion', O.x + (L.appel + 4) * TILE, O.y);   // (trop loin pour compter)
  const mort = poser(w, 0, 'spearman', O.x + TILE, O.y); w.killEntity(mort, null);
  check('la jauge se remplit seule', (avancer(w, 10), w.pouvoirs.camp(0).jauge > 0.04));
  check('pas avant qu’elle soit pleine', w.pouvoirs.obstacle(0, 'levee', O.x, O.y) === 'attente');
  w.pouvoirs.camp(0).jauge = 1;
  check('ni loin des siens', w.pouvoirs.obstacle(0, 'levee', 3 * TILE, 3 * TILE) !== null);
  const pop = p.pop, perdues = p.stats.lost, tuees = w.players[1].stats.killed;
  check('l’ordre passe comme les autres', (executer(w, { type: 'pouvoir', place: 0, geste: 'levee', x: O.x, y: O.y }), w.pouvoirs.zones.length === 1), JSON.stringify(w.pouvoirs.zones));
  avancer(w, L.montee - 0.2);
  check('la terre s’ouvre d’abord : personne encore', miens(w, 'militia').length === 0);
  avancer(w, 0.5);
  check('neuf soldats alentour : trois squelettes sortent, et les os qui étaient là se relèvent', miens(w, 'militia').length === 3 && miens(w, 'spearman').length === 1, `${miens(w, 'militia').length} ${miens(w, 'spearman').length}`);
  check('… de passage : ils n’occupent aucune place', p.pop === pop + 0.5, `${pop} ${p.pop}`);
  const milieu = etat(w), repris = restoreWorld(JSON.parse(JSON.stringify(serializeWorld(w))));
  check('la sauvegarde les garde', repris.units.filter((u) => u.jusque).length === 3 && etat(repris) === milieu);
  const abattu = miens(w, 'militia')[0], or = w.players[1].resources.gold, rage = w.pouvoirs.camp(1).jauge;
  w.killEntity(abattu, w.buildings.find((b) => b.playerIndex === 1));
  check('en abattre un ne rapporte rien aux Gorvaks', w.players[1].resources.gold === or && w.ossements.tas.length === 0);
  avancer(w, OSSEMENTS.passage + 0.5); avancer(repris, 1);
  check('au bout d’une demi-minute, ils tombent en poussière, et ce n’est une perte pour personne', miens(w, 'militia').length === 0 && miens(w, 'spearman').length === 1 && p.stats.lost === perdues && w.players[1].stats.killed <= tuees + 1, `${p.stats.lost - perdues}`);
}
{
  const w = partie(), O = plaine(w);
  w.pouvoirs.camp(0).jauge = 1;
  for (let k = 0; k < 5; k++) { const a = poser(w, 0, 'militia', O.x - 20, O.y + (k - 2) * 24, 'aggressive'), b = poser(w, 1, 'militia', O.x + 20, O.y + (k - 2) * 24, 'aggressive'); a.attackEntity(b); }
  avancer(w, 0.3);
  check('l’ordinateur la lance au contact', userDuPouvoir(w, 0) === 'levee');
}

console.log('--- Le Dragon ---');
{
  const w = partie(), O = plaine(w), d = poser(w, 0, 'hydra', O.x, O.y);
  w.killEntity(d, null);
  check('abattu, il laisse sortir quatre squelettes de passage', miens(w, 'militia').length === 4 && miens(w, 'militia').every((u) => u.jusque > 0));
}

console.log('--- L’ordinateur ---');
{
  // (En Express : une Escarmouche ne laisse le temps ni d'un autel, ni d'un nécromancien.)
  const w = new World({ mode: 'express', difficulty: 'normal', seed: 31, civs: ['orque', 'mort'], places: ['ordinateur', 'ordinateur'] });
  let necromanciens = 0, plus = 0, trop = false, releves = 0, repris = null, levees = 0;
  for (let k = 0; k < 900 && !w.gameOver; k++) {
    avancer(w, 1);
    for (const e of fini(w)) { if (e.type === 'pouvoir' && e.geste === 'levee') levees++; if (e.type === 'releve') releves++; }
    necromanciens = Math.max(necromanciens, w.units.filter((u) => u.playerIndex === 1 && u.type === 'priest' && !u.dead).length);
    plus = Math.max(plus, w.units.filter((u) => u.playerIndex === 1 && u.def.paire && !u.jusque).length);
    if (w.players[1].pop > w.players[1].popCap + 0.01) trop = true;
    if (!repris && releves > 2 && w.ossements.tas.length) {
      repris = restoreWorld(JSON.parse(JSON.stringify(serializeWorld(w))));
      avancer(w, 10); avancer(repris, 10);
      check('une partie reprise au milieu d’un combat continue à l’identique', etat(repris) === etat(w));
    }
  }
  check('il forme des squelettes en nombre, sans dépasser sa population', plus >= 6 && !trop, `${plus}`);
  check('il bâtit son autel et forme des nécromanciens dès le deuxième âge', necromanciens >= 2 && necromanciens <= 4, `${necromanciens}`);
  check('ses tombés se relèvent, et il se sert de la Levée', releves > 2 && levees > 0 && !!repris, `${releves} relevés, ${levees} levées, ${Math.round(w.time)} s`);
}

console.log(failures ? `\n${failures} essai(s) en échec` : '\nTous les essais des Sans-Repos passent.');
process.exit(failures ? 1 : 0);
