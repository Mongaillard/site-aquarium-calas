// ---------------------------------------------------------------------------
// Les troupes à bord des navires : monter, naviguer, débarquer là où l'on a
// touché la terre, périr avec le navire — et reprendre la partie en plein
// débarquement.
//
//     node test/transport.test.js
// ---------------------------------------------------------------------------

import { World } from '../js/game.js';
import { UNIT_TYPES, TILE } from '../js/config.js';
import { STATE } from '../js/entities.js';
import { serializeWorld, restoreWorld } from '../js/save.js';

let echecs = 0;
const check = (nom, ok, detail = '') => { if (!ok) echecs++; console.log(`[${ok ? '  ok  ' : ' FAIL '}] ${nom}${detail ? ` — ${detail}` : ''}`); };
const caseDe = (e) => [Math.floor(e.x / TILE), Math.floor(e.y / TILE)];
const surLEau = (w, u) => { const [x, y] = caseDe(u); return w.map.terrain[y * w.map.w + x] === 4; };
const avancer = (w, s, fin = () => false, suivre = () => {}) => { let t = 0; for (; t < s && !fin(); t += 0.05) { w.update(0.05); suivre(); } return t; };

/** Une partie sans adversaire actif ; un navire au large du camp du joueur, des soldats devant leur Centre-Ville. */
function monde({ relief = 'iles', seed = 11, type = 'trireme', soldats = 6, troupe = 'militia' } = {}) {
  const w = new World({ seed, mode: 'classique', relief, difficulty: 'normal' });
  w.ais = []; w.humanIndex = 0;
  const p = w.players[0]; p.autoWorkers = false; p.age = 2;
  const tc = w.buildings.find((b) => b.playerIndex === 0), carte = w.map[UNIT_TYPES[type].naval];
  let place = null, pres = Infinity;
  for (let i = 0; i < carte.blocked.length; i++) {
    const x = i % w.map.w, y = Math.floor(i / w.map.w), d = Math.hypot(x - tc.tx, y - tc.ty);
    if (!carte.isBlocked(x, y) && w.map.planDe(x * TILE, y * TILE) === 0 && d < pres) { pres = d; place = [x, y]; }
  }
  const navire = w.spawnUnit(0, type, (place[0] + 0.5) * TILE, (place[1] + 0.5) * TILE);
  const troupes = Array.from({ length: soldats }, (_, i) => w.spawnUnit(0, troupe, tc.x + (i % 5 - 2) * 26, tc.y + TILE * 3 + Math.floor(i / 5) * 26));
  return { w, p, tc, navire, troupes };
}
/** Un point à terre, loin du camp du joueur : devant le Centre-Ville d'en face. */
const enFace = (w) => { for (const u of w.units.filter((q) => q.playerIndex === 1)) w.killEntity(u, null, true); return w.buildings.find((q) => q.type === 'towncenter' && q.playerIndex === 1); };

console.log('=== Les troupes à bord des navires ===\n\n--- Qui, et combien ---');
{
  check('la trirème et le grand navire ont des places, le bateau de pêche n’en a pas', UNIT_TYPES.trireme.transport.places === 8 && UNIT_TYPES.grandNavire.transport.places === 16 && !UNIT_TYPES.bateauPeche.transport);
  const { w, navire, troupes, tc } = monde({ soldats: 11 }), t = w.transport;
  const ouvrier = w.units.find((u) => u.isVillager && u.playerIndex === 0), pecheur = w.spawnUnit(0, 'bateauPeche', navire.x, navire.y), ennemi = w.spawnUnit(1, 'militia', tc.x + 200, tc.y);
  check('un soldat et un ouvrier peuvent monter', t.peutMonter(navire, troupes[0]) && t.peutMonter(navire, ouvrier));
  check('… ni un ennemi, ni un bateau, ni personne dans une barque de pêche', !t.peutMonter(navire, ennemi) && !t.peutMonter(navire, pecheur) && !t.peutMonter(pecheur, troupes[0]));
  const ordre = w.commandUnits(troupes, navire.x, navire.y, { cible: navire });
  check('onze soldats envoyés sur une trirème : huit partent, trois restent', ordre.kind === 'embarquer' && ordre.workers === 8 && troupes.filter((u) => u.state === STATE.GARRISON).length === 8);
  const duree = avancer(w, 90, () => navire.garrison.length === 8);
  check('ils montent tous à bord', navire.garrison.length === 8 && troupes.filter((u) => u.garrisonedIn === navire).length === 8, `en ${duree.toFixed(0)} s`);
  check('plus de place : le neuvième ne monte pas', !t.peutMonter(navire, troupes.find((u) => !u.garrisonedIn)) && t.placesLibres(navire) === 0);
  check('à bord, on ne prend plus d’ordre et l’on ne se voit plus', (() => { const u = navire.garrison[0]; u.moveTo(tc.x, tc.y); return u.garrisonedIn === navire && w.entityAt(u.x, u.y, 0, 0) !== u; })());
}

console.log('\n--- La traversée ---');
for (const [type, relief, seed] of [['trireme', 'iles', 11], ['grandNavire', 'iles', 5], ['trireme', 'cote', 11], ['grandNavire', 'cote', 77]]) {
  const { w, navire, troupes } = monde({ type, relief, seed });
  w.commandUnits(troupes, navire.x, navire.y, { cible: navire });
  let mouille = 0, aSec = 0;
  const suivre = () => { if (!surLEau(w, navire)) aSec++; for (const u of troupes) if (!u.garrisonedIn && !u.passage && surLEau(w, u)) mouille++; };
  avancer(w, 120, () => navire.garrison.length === 6, suivre);
  const monte = navire.garrison.length, but = enFace(w), avant = w.players[0].pop;
  const cx = but.x, cy = but.y + TILE * 3;
  const ordre = w.commandUnits([navire], cx, cy);
  const escale = navire.escale && { ...navire.escale };
  const duree = avancer(w, 400, () => navire.garrison.length === 0 && !navire.escale && troupes.every((u) => !u.passage), suivre);
  const aTerre = troupes.filter((u) => !u.dead && !u.garrisonedIn && !surLEau(w, u)).length, ecart = Math.hypot(escale.lx - cx, escale.ly - cy) / TILE;
  check(`${relief} n° ${seed}, ${UNIT_TYPES[type].name} : ils montent, traversent et débarquent`, monte === 6 && ordre.kind === 'debarquer' && aTerre === 6, `${monte} à bord, ${aTerre} à terre après ${duree.toFixed(0)} s, rive à ${ecart.toFixed(0)} cases du but`);
  check('… le navire ne quitte pas l’eau, personne ne marche sur l’eau hors de la passerelle', aSec === 0 && mouille === 0, `${aSec} / ${mouille}`);
  avancer(w, 25 + ecart * 1.6);
  check('… une fois à terre, ils vont où l’on a touché', troupes.filter((u) => !u.dead).every((u) => Math.hypot(u.x - cx, u.y - cy) < TILE * 9 || u.state === STATE.ATTACK), troupes.map((u) => Math.round(Math.hypot(u.x - cx, u.y - cy) / TILE)).join(' '));
  check('… et la population n’a pas bougé', w.players[0].pop === avant);
}

console.log('\n--- Les boutons du navire ---');
{
  const { w, navire, troupes, tc } = monde({ soldats: 5 });
  check('« Embarquer » loin de tout soldat au repos : personne', (() => { const loin = w.spawnUnit(0, 'trireme', w.map.pixelWidth - 80, 80); return w.transport.appeler(loin) === 0; })());
  for (const u of troupes) u.moveTo(navire.x, navire.y);
  avancer(w, 60, () => troupes.every((u) => u.state === STATE.IDLE));
  const ouvriers = w.units.filter((u) => u.isVillager && u.playerIndex === 0).map((u) => u.state);
  const n = w.transport.appeler(navire);
  check('« Embarquer » appelle les soldats au repos d’à côté, et pas les ouvriers', n === 5 && w.units.filter((u) => u.isVillager && u.playerIndex === 0).every((u, i) => u.state === ouvriers[i]), `${n}`);
  avancer(w, 60, () => navire.garrison.length === 5);
  check('« Débarquer » les pose à la rive la plus proche', navire.garrison.length === 5 && w.transport.debarquer(navire) && avancer(w, 60, () => navire.garrison.length === 0 && troupes.every((u) => !u.passage)) < 59 && troupes.every((u) => !surLEau(w, u)));
  check('un navire vide n’a rien à débarquer : il va où on l’envoie', !w.transport.debarquer(navire) && w.commandUnits([navire], tc.x, tc.y).kind === 'move');
}

console.log('\n--- On change d’avis ---');
{
  const { w, navire, troupes } = monde({ soldats: 8 });
  w.commandUnits(troupes, navire.x, navire.y, { cible: navire });
  avancer(w, 90, () => navire.garrison.length >= 1);
  const loin = [...w.map.mer.resources.values()].filter((r) => !w.map.large.blocked[r.ty * w.map.w + r.tx]).map((r) => [r.tx * TILE + 16, r.ty * TILE + 16]).sort((a, b) => Math.hypot(b[0] - navire.x, b[1] - navire.y) - Math.hypot(a[0] - navire.x, a[1] - navire.y))[0];
  const quai = { x: navire.x, y: navire.y };
  navire.moveTo(...loin);
  let mouille = 0;
  avancer(w, 12, () => false, () => { for (const u of troupes) if (!u.garrisonedIn && !u.passage && surLEau(w, u)) mouille++; });
  const abord = navire.garrison.length, reste = troupes.filter((u) => !u.garrisonedIn);
  check('le navire part avant la fin : ceux qui restent s’arrêtent sur la rive', abord >= 1 && abord < 8 && reste.length === 8 - abord && reste.every((u) => u.state === STATE.IDLE && !surLEau(w, u)) && mouille === 0, `${abord} à bord, ${reste.length} à terre`);
  check('… et ceux de bord sont du voyage', navire.garrison.every((u) => Math.hypot(u.x - navire.x, u.y - navire.y) < 4) && Math.hypot(navire.x - quai.x, navire.y - quai.y) > TILE * 5);
  const m = monde({ soldats: 3 });
  m.w.commandUnits(m.troupes, m.navire.x, m.navire.y, { cible: m.navire });
  avancer(m.w, 90, () => m.troupes.some((u) => u.passage && u.passage.k > 0.3));
  const u = m.troupes.find((q) => q.passage);
  u.moveTo(m.tc.x, m.tc.y + TILE * 3);
  avancer(m.w, 40, () => Math.hypot(u.x - m.tc.x, u.y - m.tc.y) < TILE * 4.5);
  check('rappelé sur la passerelle, il fait demi-tour et rentre', !u.garrisonedIn && !u.passage && !surLEau(m.w, u) && Math.hypot(u.x - m.tc.x, u.y - m.tc.y) < TILE * 5);
}

console.log('\n--- Sous les traits ---');
{
  const { w, navire, troupes } = monde({ soldats: 5 });
  w.commandUnits(troupes, navire.x, navire.y, { cible: navire });
  avancer(w, 90, () => navire.garrison.length === 5);
  w.transport.debarquer(navire);
  avancer(w, 60, () => troupes.some((u) => u.passage));
  const e = navire.escale, archer = w.spawnUnit(1, 'archer', e.lx + TILE * 4, e.ly), hp = navire.hp;
  navire.takeDamage(6, archer); troupes.find((u) => u.passage).takeDamage(2, archer);
  check('touché à quai, le navire encaisse et finit de débarquer', navire.hp < hp && navire.escale === e && avancer(w, 30, () => navire.garrison.length === 0 && !navire.passerelle) < 29);
}

console.log('\n--- Le naufrage ---');
{
  const { w, p, navire, troupes } = monde({ soldats: 4 });
  w.commandUnits(troupes, navire.x, navire.y, { cible: navire });
  avancer(w, 90, () => navire.garrison.length === 4);
  const large = [...w.map.mer.resources.values()].find((r) => !w.map.haute.blocked[r.ty * w.map.w + r.tx]);
  navire.moveTo(large.tx * TILE + 16, large.ty * TILE + 16);
  avancer(w, 120, () => navire.state === STATE.IDLE);
  const perdus = p.stats.lost, corps = w.effects.filter((f) => f.kind === 'cadavre').length; w.events.length = 0;
  w.killEntity(navire, w.units.find((u) => u.playerIndex === 1));
  check('coulé, il emporte tout son monde', troupes.every((u) => u.dead) && !w.units.some((u) => troupes.includes(u)) && p.stats.lost === perdus + 5);
  check('… sans laisser de soldat couché sur l’eau', w.effects.filter((f) => f.kind === 'cadavre').length === corps + 1);
  check('… et le joueur l’apprend', w.events.some((e) => e.type === 'notice' && /4/.test(e.text)));
}

console.log('\n--- La sauvegarde ---');
{
  const signe = (m) => JSON.stringify(serializeWorld(m), (k, v) => (k === 'savedAt' ? 0 : v));
  const jumeau = (w) => { const c = restoreWorld(JSON.parse(JSON.stringify(serializeWorld(w)))); c.ais = []; return c; };
  const { w, navire, troupes } = monde({ soldats: 6 });
  w.commandUnits(troupes, navire.x, navire.y, { cible: navire });
  avancer(w, 90, () => navire.garrison.length >= 2 && troupes.some((u) => u.passage));
  const c = jumeau(w); avancer(w, 15); avancer(c, 15);
  check('reprise en plein embarquement : tout continue à l’identique', signe(w) === signe(c) && c.units.find((u) => u.id === navire.id).garrison.length === 6);
  const but = enFace(w); w.commandUnits([navire], but.x, but.y + TILE * 3);
  avancer(w, 400, () => navire.garrison.length === 3 && troupes.some((u) => u.passage));
  const d = jumeau(w); avancer(w, 15); avancer(d, 15);
  check('… et en plein débarquement', signe(w) === signe(d) && d.units.find((u) => u.id === navire.id).garrison.length === 0);
}

console.log(`\n${echecs === 0 ? 'Tout est bon.' : `${echecs} échec(s).`}`);
process.exit(echecs === 0 ? 0 : 1);
