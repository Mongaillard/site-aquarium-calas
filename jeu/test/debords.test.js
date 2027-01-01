// debords.test.js — on ne marche pas dans les murs (js/debords.js) : les ailes d'un bâtiment dépassent de son emprise, les troupes en font le tour.
// Lancement : node jeu/test/debords.test.js

import { World } from '../js/game.js';
import { TILE, TICKS_PER_SECOND, BUILDING_TYPES } from '../js/config.js';
import { DEBORDS } from '../js/debords-planche.js';
import { STATE } from '../js/entities.js';
import { serializeWorld, restoreWorld } from '../js/save.js';

const DT = 1 / TICKS_PER_SECOND;
let failures = 0;
const check = (label, condition, detail = '') => { if (!condition) failures++; console.log(`[${condition ? '  ok  ' : ' FAIL '}] ${label}${detail ? ' — ' + detail : ''}`); };
const milieu = (t) => t * TILE + TILE / 2;
const caseDe = (u) => [Math.floor(u.x / TILE), Math.floor(u.y / TILE)];

/** Une plaine nue, sans ordinateur, où l'on pose ce que l'on veut. */
function plaine(civ = 'solarien') {
  const w = new World({ seed: 5, mapSize: 'medium', difficulty: 'normal', civs: [civ, 'atlante'], places: ['local', 'distant'] }), m = w.map;
  for (const e of w.entities.slice()) if (!(e.kind === 'building' && e.type === 'towncenter')) w.killEntity(e, null, true);
  for (const i of [...m.resources.keys()]) m.clearResource(i);
  for (let i = 0; i < m.blocked.length; i++) { m.blocked[i] &= ~1; if (m.terrain[i] === 4) m.terrain[i] = 0; }
  m.releve.version++;
  for (const p of w.players) { p.age = 2; p.resources = { food: 5000, wood: 5000, gold: 5000 }; p.popCap = 100; }
  w.fog.explored.fill(1);
  return w;
}
const dansUnMur = (w, u) => w.debords.en(u.x, u.y, TILE);

console.log('--- Le relevé ---');
{
  let mal = 0, n = 0;
  for (const [peuple, B] of Object.entries(DEBORDS)) for (const [type, L] of Object.entries(B)) for (const [x, y] of L) {
    n++; const t = BUILDING_TYPES[type].size;
    if (x < -2 || y < -2 || x > t + 1 || y > t + 1 || (x >= 0 && y >= 0 && x < t && y < t)) { mal++; console.log('   ', peuple, type, x, y); }
  }
  check('les huit peuples y sont, chaque case touche son bâtiment sans être dans son emprise', Object.keys(DEBORDS).length === 8 && n > 60 && !mal, `${n} cases`);
  const pleins = Object.entries(DEBORDS).flatMap(([p, B]) => Object.entries(B).filter(([type, L]) => {
    const t = BUILDING_TYPES[type].size, s = new Set(L.map(String)); let libres = 0;
    for (let y = -1; y <= t; y++) for (let x = -1; x <= t; x++) if ((x < 0 || y < 0 || x === t || y === t) && !s.has(`${x},${y}`)) libres++;
    return libres < 6;
  }).map(([type]) => `${p} ${type}`));
  check('autour de chacun, il reste au moins six cases où se tenir', !pleins.length, pleins.join(', '));
}

console.log('--- Longer un bâtiment ---');
{
  const w = plaine(), B = w.spawnBuilding(0, 'barracks', 30, 30, true); w.update(DT);
  let pire = 0, arrivees = 0, n = 0;
  for (const [de, vers] of [[[29, 27], [34, 34]], [[34, 28], [28, 34]], [[31, 26], [31, 35]], [[27, 31], [35, 31]], [[33, 34], [30, 28]], [[28, 32], [34, 30]]]) {
    const u = w.spawnUnit(0, 'spearman', milieu(de[0]), milieu(de[1])); u.moveTo(milieu(vers[0]), milieu(vers[1])); n++;
    let t = 0; for (; t < 25 * TICKS_PER_SECOND && u.state === STATE.MOVE; t++) { w.update(DT); if (dansUnMur(w, u)) pire++; }
    const [x, y] = caseDe(u); if (x === vers[0] && y === vers[1]) arrivees++;
    w.killEntity(u, null, true);
  }
  check('d’un côté à l’autre de la caserne, on arrive', arrivees === n, `${arrivees} sur ${n}`);
  check('… sans jamais mettre le pied dans ses murs', pire === 0, `${pire} pas dans le mur`);

  const [dx, dy] = DEBORDS.solariens.barracks[0], cible = [30 + dx, 30 + dy], u = w.spawnUnit(0, 'spearman', milieu(26), milieu(27));
  u.moveTo(milieu(cible[0]), milieu(cible[1]));
  let t = 0; for (; t < 20 * TICKS_PER_SECOND && u.state !== STATE.IDLE; t++) w.update(DT);
  check('envoyée dans le mur, elle s’arrête au pied, et vite', u.state === STATE.IDLE && !dansUnMur(w, u) && Math.hypot(u.x - milieu(cible[0]), u.y - milieu(cible[1])) < TILE * 2.5, `${(t * DT).toFixed(1)} s, case ${caseDe(u)}`);

  for (const p of [...Array(5).keys()]) { const s = B.spawnPoint(); if (w.debords.en(s.x, s.y, TILE)) failures++; w.spawnUnit(0, 'militia', s.x, s.y); void p; }
  const s = B.spawnPoint(); check('une troupe formée ne sort pas dans le mur', !w.debords.en(s.x, s.y, TILE), `case ${Math.floor(s.x / TILE)},${Math.floor(s.y / TILE)}`);
}

console.log('--- Un chantier s’achève autour de ses bâtisseurs ---');
{
  const w = plaine(), B = w.spawnBuilding(0, 'barracks', 30, 30, false), L = DEBORDS.solariens.barracks;
  const V = L.map(([x, y]) => w.spawnUnit(0, 'villager', milieu(30 + x), milieu(30 + y)));
  w.update(DT); check('tant qu’il est en chantier, rien ne dépasse', !V.some((u) => dansUnMur(w, u)));
  for (const u of V) u.buildAt(B);
  let t = 0; for (; t < 120 * TICKS_PER_SECOND && !B.complete; t++) w.update(DT);
  for (let k = 0; k < 4 * TICKS_PER_SECOND; k++) w.update(DT);
  check('fini, plus personne ne se tient dans ses murs', B.complete && !V.some((u) => dansUnMur(w, u)), `${V.filter((u) => dansUnMur(w, u)).length} sur ${V.length} y restent`);
  const copie = restoreWorld(serializeWorld(w)); copie.update(DT);
  check('une partie reprise retrouve les mêmes murs', !!copie.debords.cases && copie.debords.cases.join('') === w.debords.cases.join(''));
  w.killEntity(B, null, true); w.update(DT);
  check('le bâtiment tombé, la place est rendue', !w.debords.en(milieu(30 + L[0][0]), milieu(30 + L[0][1]), TILE));
}

console.log('--- Jamais enfermé ---');
{
  // Un couloir dont la seule issue est un pied de mur : on y passe quand même.
  const w = plaine(), B = w.spawnBuilding(0, 'barracks', 30, 30, true), [dx, dy] = DEBORDS.solariens.barracks.find(([x]) => x === 3), y = 30 + dy; void B; void dx;
  for (let x = 0; x < w.map.w; x++) if (x < 30 || x > 33) w.map.block(x, y, 4);
  w.map.releve.version++;
  const u = w.spawnUnit(0, 'spearman', milieu(33), milieu(y - 3)); u.moveTo(milieu(33), milieu(y + 4));
  let t = 0; for (; t < 30 * TICKS_PER_SECOND && u.state !== STATE.IDLE; t++) w.update(DT);
  check('si le pied du mur est le seul passage, on le prend', caseDe(u)[1] >= y + 3, `case ${caseDe(u)}`);
}

console.log('--- Au travail ---');
for (const civ of ['atlante', 'solarien', 'orque', 'mage', 'boreen', 'mort', 'samourai', 'ocelan']) {
  const w = plaine(civ), tc = w.buildings.find((b) => b.playerIndex === 0 && b.type === 'towncenter'), avant = w.players[0].resources.wood;
  for (let k = 0; k < 4; k++) w.map.addResource(tc.tx + k, tc.ty - 6, 'wood', w.rng);
  const V = [0, 1, 2, 3].map((k) => { const u = w.spawnUnit(0, 'villager', milieu(tc.tx + k), milieu(tc.ty - 4)); u.gatherAt(tc.tx + k, tc.ty - 6); return u; });
  let dedans = 0; const pas = 90 * TICKS_PER_SECOND; for (let t = 0; t < pas; t++) { w.update(DT); for (const u of V) if (dansUnMur(w, u)) dedans++; }
  check(`${civ} : quatre bûcherons rapportent leur bois sans marcher dans le Centre-Ville`, w.players[0].resources.wood - avant >= 40 && dedans / (pas * 4) < 0.02, `${w.players[0].resources.wood - avant} bois, ${(100 * dedans / (pas * 4)).toFixed(1)} % du temps dans un mur`);
}

console.log(failures ? `\n${failures} échec(s)` : '\nTout est bon.');
process.exit(failures ? 1 : 0);
