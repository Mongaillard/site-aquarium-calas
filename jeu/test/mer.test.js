// ---------------------------------------------------------------------------
// La mer : le port sur sa rive, la pêche qui rentre toute seule, les trois
// navires qui ne quittent pas l'eau, l'ordinateur qui prend la mer — et les
// cartes d'avant, au bit près.
//
//     node test/mer.test.js
// ---------------------------------------------------------------------------

import { createHash } from 'node:crypto';
import { readFileSync, existsSync } from 'node:fs';
import { World } from '../js/game.js';
import { UNIT_TYPES, BUILDING_TYPES, PORTRAITS, TILE, RELIEFS, estMilitaire } from '../js/config.js';
import { portLePlusProche, capDuPort } from '../js/mer.js';
import { serializeWorld, restoreWorld } from '../js/save.js';
import { MODELES } from '../js/modele3d.js';
import { PORTS, ficheCiv } from '../js/sprites.js';
import { ICONES } from '../js/icones.js';

let echecs = 0;
const check = (nom, ok, detail = '') => { if (!ok) echecs++; console.log(`[${ok ? '  ok  ' : ' FAIL '}] ${nom}${detail ? ` — ${detail}` : ''}`); };
const NAVIRES = ['bateauPeche', 'trireme', 'grandNavire'];
const avancer = (w, s) => { for (let i = 0; i < Math.round(s * 20); i++) w.update(0.05); };
const caseDe = (e) => [Math.floor(e.x / TILE), Math.floor(e.y / TILE)];
const surLEau = (w, u) => { const [x, y] = caseDe(u); return w.map.terrain[y * w.map.w + x] === 4; };

/** Une partie où le joueur a tout ce qu'il faut, un port achevé au bord de la mer et personne en face. */
function monde({ relief = 'cote', mode = 'classique', seed = 11, port = true } = {}) {
  const w = new World({ seed, mode, relief, difficulty: 'normal' }); w.ais = [];
  const p = w.players[0]; Object.assign(p.resources, { food: 500, wood: 5000, gold: 5000 }); p.age = 2; p.autoWorkers = false;
  const tc = w.buildings.find((b) => b.playerIndex === 0);
  for (let k = 0, n = 0; n < 4 && k < 900; k++) { const x = (k % 30) + tc.tx - 12, y = Math.floor(k / 30) + tc.ty - 12; if (w.canPlace(0, 'house', x, y, true) && capDuPort(w.map, x, y) < 0) { w.spawnBuilding(0, 'house', x, y, true); n++; } }
  const rive = portLePlusProche(w.map, tc.tx, tc.ty, 34, (x, y) => w.canPlace(0, 'port', x, y, true));
  return { w, p, tc, rive, port: port && rive ? w.spawnBuilding(0, 'port', rive.tx, rive.ty, true) : null };
}

console.log('=== La mer ===\n\n--- Les cartes ---');
{
  const empreinte = (seed, relief) => { const m = new World({ seed, mode: 'classique', relief, difficulty: 'normal' }).map; return createHash('sha1').update(m.terrain).update(JSON.stringify([...m.resources.values()].map((r) => [r.tx, r.ty, r.type, r.amount]))).digest('hex').slice(0, 10); };
  const vues = [11, 34, 2024].map((s) => empreinte(s, 'terres'));
  check('les cartes « Terres » sont celles d’avant la mer, case pour case', vues.join() === '8fa4d9bb00,f994252c6a,98259f4090', vues.join());
  check('sans relief demandé, c’est « Terres »', empreinte(11) === vues[0]);
  check('« Côte » : la mer borde les deux camps, à peu près à égale distance', [5, 11, 77].every((s) => {
    const { w } = monde({ seed: s, port: false }), eau = (b) => { let q = Infinity; for (let i = 0; i < w.map.terrain.length; i++) if (w.map.terrain[i] === 4 && !w.map.large.blocked[i]) q = Math.min(q, Math.hypot(i % w.map.w - b.tx, Math.floor(i / w.map.w) - b.ty)); return q; };
    const d = w.buildings.filter((b) => b.type === 'towncenter').map(eau); return d.length === 2 && d.every((x) => x < 30) && Math.abs(d[0] - d[1]) < 8;
  }));
  check('des bancs de poissons, tous dans l’eau', [5, 11, 77].every((s) => { const { map } = monde({ seed: s, port: false }).w; const b = [...map.mer.resources.values()]; return b.length >= 4 && b.every((r) => map.terrain[r.ty * map.w + r.tx] === 4 && r.amount > 0); }));
  check('les trois reliefs ont un nom et une phrase', Object.keys(RELIEFS).join() === 'terres,cote,iles' && Object.values(RELIEFS).every((r) => r.name && r.desc));
}

console.log('\n--- Le port ---');
{
  const { w, tc, rive } = monde({ port: false }); const m = w.map;
  check('un port se pose sur une rive', !!rive && w.canPlace(0, 'port', rive.tx, rive.ty, true), JSON.stringify(rive));
  check('… pas à l’intérieur des terres', !w.canPlace(0, 'port', tc.tx + 5, tc.ty, true) && capDuPort(m, tc.tx, tc.ty) < 0);
  const large = [...m.mer.resources.values()].find((r) => capDuPort(m, r.tx, r.ty) < 0);
  check('… ni en pleine mer', !!large && !w.canPlace(0, 'port', large.tx, large.ty, true));
  // Le bâtiment à terre, les pontons dans l'eau : partout où un port tient, sur plusieurs cartes, dans les huit sens.
  let faux = 0, vrais = 0; const sens = new Set(), PAS = [[1, 0], [1, 1], [0, 1], [-1, 1], [-1, 0], [-1, -1], [0, -1], [1, -1]];
  for (const seed of [11, 101, 13]) {
    const c = seed === 11 ? m : monde({ seed, port: false }).w.map, eau = (x, y) => c.terrain[y * c.w + x] === 4;
    for (let y = 0; y < c.h - 3; y++) for (let x = 0; x < c.w - 3; x++) {
      const cap = capDuPort(c, x, y); if (cap < 0) continue; vrais++; sens.add(cap);
      const [ux, uy] = PAS[cap]; let juste = eau(x + 1 + 2 * ux, y + 1 + 2 * uy) || (ux && uy && eau(x + 1 + 2 * ux, y + 1 + uy));
      for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) if (eau(x + 1 + i, y + 1 + j) !== (i * ux + j * uy > 0)) juste = false;
      if (!juste) faux++;
    }
  }
  check('partout, le bâtiment est à terre et seuls ses pontons sont dans l’eau', vrais > 60 && faux === 0, `${vrais} emplacements, ${faux} faux`);
  check('… et il sait se tourner dans les huit sens', sens.size === 8, [...sens].join(' '));
  check('le port reçoit la nourriture et forme les trois bateaux', BUILDING_TYPES.port.dropoff.join() === 'food' && BUILDING_TYPES.port.trains.join() === NAVIRES.join());
  check('il ne fait pas tenir un camp vaincu à terre', !estMilitaire(BUILDING_TYPES.port) && estMilitaire(BUILDING_TYPES.barracks));
}

console.log('\n--- La pêche ---');
{
  const { w, p, port } = monde(); w.humanIndex = 0;
  for (const t of NAVIRES) check(`le port construit : ${UNIT_TYPES[t].name}`, w.canTrain(port, t).ok && w.trainUnit(port, t));
  avancer(w, 110);
  const flotte = w.units.filter((u) => u.def.naval && u.playerIndex === 0);
  check('les trois sont à flot', flotte.length === 3 && flotte.every((u) => surLEau(w, u)), flotte.map((u) => u.type).join());
  const barque = flotte.find((u) => u.def.peche), banc = w.bancLePlusProche(...caseDe(barque), 30), avant = p.resources.food, plein = banc.amount;
  const ordre = w.commandUnits([barque], banc.tx * TILE + 16, banc.ty * TILE + 16); let dehors = 0;
  for (let i = 0; i < 160 * 20; i++) { w.update(0.05); if (!surLEau(w, barque)) dehors++; }
  const gagne = p.resources.food - avant;
  check('toucher un banc : le bateau part pêcher', ordre.kind === 'gather');
  check('… il rapporte sa pêche au port et repart, tout seul', gagne >= 40 && gagne % UNIT_TYPES.bateauPeche.carry === 0, `+${gagne} de nourriture en 160 s`);
  check('… le banc baisse d’autant', plein - banc.amount >= gagne - 0.01, `${plein} → ${Math.round(banc.amount)}`);
  check('… sans jamais monter sur la rive', dehors === 0);
  const copie = restoreWorld(JSON.parse(JSON.stringify(serializeWorld(w)))); copie.ais = [];
  const signe = (m) => JSON.stringify(serializeWorld(m), (k, v) => (k === 'savedAt' ? 0 : v)); avancer(w, 20); avancer(copie, 20);
  check('la partie reprise de sa sauvegarde continue à l’identique, bancs et port compris', signe(w) === signe(copie) && copie.buildings.find((b) => b.type === 'port').cap === port.cap);
  const villageois = w.units.find((u) => u.isVillager && u.playerIndex === 0); w.commandUnits([villageois], banc.tx * TILE + 16, banc.ty * TILE + 16); avancer(w, 25);
  check('un villageois envoyé sur un banc reste à pied sec', !surLEau(w, villageois));
}

console.log('\n--- La guerre sur mer ---');
{
  const { w, port } = monde(); w.humanIndex = 0;
  const loin = [...w.map.mer.resources.values()].filter((r) => !w.map.haute.blocked[r.ty * w.map.w + r.tx]).map((r) => [r.tx * TILE + 16, r.ty * TILE + 16]);
  const [x, y] = loin.sort((a, b) => Math.hypot(a[0] - port.x, a[1] - port.y) - Math.hypot(b[0] - port.x, b[1] - port.y))[0];
  const gros = w.spawnUnit(0, 'grandNavire', x, y), cible = w.spawnUnit(1, 'trireme', x + 90, y); let dehors = 0, coups = 0;
  gros.attackEntity(cible); const pv = cible.hp;
  for (let i = 0; i < 60 * 20 && !cible.dead; i++) { const q = w.projectiles.length; w.update(0.05); if (w.projectiles.length > q) coups++; if (!surLEau(w, gros) || (!cible.dead && !surLEau(w, cible))) dehors++; }
  check('le grand navire coule une trirème', cible.dead && coups > 0, `${pv} points de vie, ${coups} tirs`);
  check('… sans que l’un ou l’autre quitte l’eau', dehors === 0);
  check('le grand navire reste à deux cases de la terre, la trirème à une', UNIT_TYPES.grandNavire.naval === 'haute' && UNIT_TYPES.trireme.naval === 'large' && w.map.haute.blocked.every((b, i) => b || !w.map.large.blocked[i]) && w.map.large.blocked.every((b, i) => b || !w.map.mer.blocked[i]));
}

console.log('\n--- L’ordinateur prend la mer ---');
{
  const jouer = (relief) => { const w = new World({ seed: 11, mode: 'classique', relief, difficulty: 'normal' }); for (let i = 0; i < 560 * 20 && !w.gameOver; i++) w.update(0.05); return w; };
  const cote = jouer('cote'), terres = jouer('terres');
  check('sur une carte « Côte », il bâtit un port et pêche', cote.buildings.some((b) => b.type === 'port' && b.playerIndex === 1) && cote.units.some((u) => u.def.peche && u.playerIndex === 1), cote.units.filter((u) => u.def.naval).map((u) => u.type).join(', '));
  check('sur une carte « Terres », il reste à terre', !terres.buildings.some((b) => b.type === 'port') && !terres.units.some((u) => u.def.naval));
}

console.log('\n--- Les images ---');
{
  const la = (f) => existsSync(new URL(`../${f}`, import.meta.url)), sw = readFileSync(new URL('../sw.js', import.meta.url), 'utf8'), garde = (f) => la(f) && sw.includes(`'./${f}'`);
  for (const t of NAVIRES) {
    const m = MODELES[t], j = la(m.src) ? JSON.parse(readFileSync(new URL(`../${m.src}`, import.meta.url), 'utf8')) : { clips: {} };
    const manque = [m.src, `${m.planches}-ombre.webp`, ...m.gestes.map((g) => `${m.planches}-${g}.webp`), PORTRAITS[t]].filter((f) => !garde(f));
    check(`${UNIT_TYPES[t].name} : ses planches, son ombre et son portrait sont livrés et gardés hors ligne`, manque.length === 0 && m.gestes.every((g) => j.clips[g] && j.clips[g].colonnes.length === (g.endsWith('-virage') ? 4 : 5)), manque.join(', '));
  }
  const ports = ['', '-est', '-sud-est', '-sud-ouest', '-ouest', '-nord-ouest', '-nord', '-nord-est'].map((c) => `port${c}`).flatMap((f) => [`assets/${f}.webp`, `assets/solariens/${f}.webp`]);
  check('le port, dans ses huit sens et pour les deux peuples', ports.every(garde) && PORTS.every((c) => ficheCiv(c, 'solarien')), ports.filter((f) => !garde(f)).join(', '));
  check('les poissons, et une icône pour chacun', garde('assets/poissons.webp') && ['port', ...NAVIRES].every((c) => ICONES[c]));
}

console.log(`\n${echecs ? `${echecs} test(s) en échec` : 'Tout est bon.'}`);
process.exit(echecs ? 1 : 0);
