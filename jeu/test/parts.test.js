// Les parts : qui récolte quoi, en pourcentage (js/parts.js).
import { World } from '../js/game.js';
import { TILE } from '../js/config.js';
import { villagerTask } from '../js/entities.js';
import { comptesVoulus, partsLisibles } from '../js/parts.js';
import { executer } from '../js/ordres.js';
import * as Save from '../js/save.js';

let echecs = 0;
const check = (nom, ok, detail = '') => { console.log(`${ok ? '  ✓' : '  ✗'} ${nom}${ok ? '' : ` — ${detail}`}`); if (!ok) echecs++; };
const monde = (seed = 7) => { const w = new World({ difficulty: 'normal', seed, mapSize: 'small' }); w.ais.length = 0; return w; };
const miens = (w) => w.units.filter((u) => !u.dead && u.playerIndex === 0 && u.isVillager);
const postes = (w) => { const r = { food: 0, wood: 0, gold: 0, autre: 0 }; for (const u of miens(w)) { const t = villagerTask(u); r[t] === undefined ? r.autre++ : r[t]++; } return r; };
const avancer = (w, s) => { for (let i = 0; i < s * 20; i++) w.update(1 / 20); };
const embaucher = (w, n) => { const c = w.buildings.find((b) => b.playerIndex === 0 && b.type === 'towncenter'); for (let i = 0; i < n; i++) w.spawnUnit(0, 'villager', c.x + (i % 5 - 2) * 20, c.y + 3 * TILE + 10); };

console.log('\n— Le compte —');
const c = comptesVoulus(10, { food: 50, wood: 30, gold: 20 });
check('dix ouvriers à 50/30/20 : cinq, trois, deux', c.food === 5 && c.wood === 3 && c.gold === 2, JSON.stringify(c));
let juste = true;
for (let n = 0; n <= 40; n++) for (let a = 0; a <= 100; a += 5) for (let b = 0; a + b <= 100; b += 5) {
  const p = { food: a, wood: b, gold: 100 - a - b }, v = comptesVoulus(n, p);
  if (v.food + v.wood + v.gold !== n || ['food', 'wood', 'gold'].some((t) => (p[t] === 0 && v[t] > 0) || Math.abs(v[t] - (n * p[t]) / 100) >= 1)) juste = false;
}
check('tout le monde a un poste, jamais à une part de zéro, à un ouvrier près', juste);
check('une ressource introuvable : les autres se partagent ses ouvriers', (() => { const v = comptesVoulus(10, { food: 50, wood: 30, gold: 20 }, new Set(['food'])); return v.food === 0 && v.wood === 6 && v.gold === 4; })());
check('des parts qui ne font pas cent sont refusées', !partsLisibles({ food: 50, wood: 50, gold: 10 }) && !partsLisibles({ food: 100 }) && !partsLisibles(null) && partsLisibles({ food: 100, wood: 0, gold: 0 }));

console.log('\n— Dans la partie —');
{
  const w = monde(); embaucher(w, 10 - miens(w).length);
  check('au départ, personne ne travaille tout seul', (avancer(w, 3), postes(w).autre === 10), JSON.stringify(postes(w)));
  const r = w.repartirOuvriers(0, { food: 50, wood: 30, gold: 20 }), p = postes(w);
  check('le réglage envoie chacun à son poste, tout de suite', r.envoyes === 10 && p.food === 5 && p.wood === 3 && p.gold === 2, JSON.stringify([r, p]));
  avancer(w, 8);
  const avant = new Map(miens(w).map((u) => [u.id, villagerTask(u)]));
  w.repartirOuvriers(0, { food: 30, wood: 50, gold: 20 });
  const q = postes(w), bouges = miens(w).filter((u) => villagerTask(u) !== avant.get(u.id)).length;
  check('un nouveau réglage ne dérange que ceux qu’il faut', q.food === 3 && q.wood === 5 && q.gold === 2 && bouges === 2, JSON.stringify([q, bouges]));
  embaucher(w, 10); avancer(w, 2);
  const s = postes(w);
  check('les nouveaux ouvriers prennent leur poste d’eux-mêmes', s.food === 6 && s.wood === 10 && s.gold === 4, JSON.stringify(s));
  // Un ordre donné au doigt n'est pas défait.
  const deux = miens(w).filter((u) => villagerTask(u) === 'wood').slice(0, 4);
  for (const u of deux) w.assignVillager(u, 'gold');
  avancer(w, 5);
  check('un ordre donné au doigt n’est pas défait', deux.every((u) => villagerTask(u) === 'gold'), deux.map(villagerTask).join());
  const d = w.drainEvents ? w.drainEvents() : [];
  check('aucun « ouvrier inactif » tant que les parts sont tenues', !d.some((e) => e.type === 'idleWorker'));
  const repris = Save.restoreWorld(JSON.parse(JSON.stringify(Save.serializeWorld(w))));
  check('la sauvegarde garde les parts', !!repris && JSON.stringify(repris.players[0].parts) === JSON.stringify(w.players[0].parts), Object.keys(Save).join());
  w.repartirOuvriers(0, null); embaucher(w, 1); avancer(w, 2);
  check('parts lâchées : un nouvel ouvrier attend de nouveau ses ordres', postes(w).autre === 1, JSON.stringify(postes(w)));
}
{
  // Bâtir d'abord : le bâtisseur n'est pas pris, puis il rejoint les autres.
  const w = monde(11), centre = w.buildings.find((b) => b.playerIndex === 0 && b.type === 'towncenter');
  w.repartirOuvriers(0, { food: 0, wood: 100, gold: 0 });
  const v = miens(w)[0]; w.players[0].resources.wood = 500;
  let site = null; for (let r = 4; r < 12 && !site; r++) for (let dx = -r; dx <= r && !site; dx++) if (w.canPlace(0, 'house', centre.tx + dx, centre.ty + r)) site = w.placeBuilding(0, 'house', centre.tx + dx, centre.ty + r, [v]);
  w.repartirOuvriers(0, { food: 0, wood: 50, gold: 50 });
  check('un bâtisseur reste à son chantier', villagerTask(v) === 'build', villagerTask(v));
  avancer(w, 90);
  check('… puis reprend un poste, le chantier fini', site.complete && ['wood', 'gold'].includes(villagerTask(v)), `${site.complete} ${villagerTask(v)}`);
}
{
  const jouer = () => { const w = monde(23); executer(w, { place: 0, type: 'repartition', parts: { food: 40, wood: 40, gold: 20 } }); embaucher(w, 6); avancer(w, 40); return w.units.map((u) => `${u.id}:${u.x.toFixed(3)}:${u.y.toFixed(3)}`).join('|') + JSON.stringify(w.players[0].resources); };
  check('deux appareils qui reçoivent le même ordre gardent le même monde', jouer() === jouer());
  const w = monde(23);
  check('un ordre mal formé est refusé', !executer(w, { place: 0, type: 'repartition', parts: { food: 90, wood: 90, gold: 0 } }).ok && !w.players[0].parts && executer(w, { place: 0, type: 'repartition', parts: null }).ok);
}
console.log(echecs ? `\n❌ ${echecs} échec(s)` : '\n✅ Parts des ouvriers : tout passe');
process.exit(echecs ? 1 : 0);
