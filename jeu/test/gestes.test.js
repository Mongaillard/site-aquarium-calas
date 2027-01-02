// Les gestes de la partie : la barre du bas, les groupes d'armée, la marche en garde (js/barre-bas.js, js/game.js).
import { World } from '../js/game.js';
import { TILE, BUILDING_TYPES } from '../js/config.js';
import { STATE } from '../js/entities.js';
import { batimentsProposes, partsDesCurseurs, curseursDesParts, tirerCurseur, soldatsDe, formerLeGroupe, membresDuGroupe } from '../js/barre-bas.js';
import { partsLisibles } from '../js/parts.js';
import { executer } from '../js/ordres.js';
import { serializeWorld, restoreWorld } from '../js/save.js';

let echecs = 0;
const check = (nom, ok, detail = '') => { console.log(`${ok ? '  ✓' : '  ✗'} ${nom}${ok ? '' : ` — ${detail}`}`); if (!ok) echecs++; };
const avancer = (w, s, fini) => { for (let i = 0; i < s * 20; i++) { w.update(1 / 20); if (fini && fini()) return true; } return false; };
/** Un terrain nu, sans adversaire qui joue, et le milieu de la carte. */
function arene(seed) {
  const w = new World({ difficulty: 'normal', seed, mapSize: 'small' });
  w.ais.length = 0;
  for (const u of [...w.units]) w.killEntity(u, null, true);
  w.map.resources.clear(); w.map.blocked.fill(0); w.map.dirty = true;
  return { w, x: w.map.pixelWidth / 2, y: w.map.pixelHeight / 2 };
}

console.log('\n— La barre du bas —');
{
  const age0 = batimentsProposes(0), tous = batimentsProposes(9);
  check('la maison vient en premier, et rien d’un âge à venir n’est proposé', age0[0].id === 'house' && age0.every((d) => !(d.age > 0)), age0.map((d) => d.id).join());
  check('au dernier âge, tous les bâtiments y sont, une fois chacun', tous.length === Object.keys(BUILDING_TYPES).length && new Set(tous.map((d) => d.id)).size === tous.length);
}
{
  let bon = true;
  for (let a = 0; a <= 100; a += 5) for (let b = a; b <= 100; b += 5) for (const i of [0, 1]) for (const x of [-20, 0, 33, 51, 98, 140]) {
    const c = tirerCurseur([a, b], i, x), p = partsDesCurseurs(...c);
    if (!partsLisibles(p) || c[i ? 0 : 1] !== [a, b][i ? 0 : 1] || curseursDesParts(p).join() !== c.join()) bon = false;
  }
  check('où que l’on tire un curseur, les trois parts font cent et l’autre curseur ne bouge pas', bon);
}

console.log('\n— Les groupes —');
{
  const { w, x, y } = arene(5);
  const l = ['militia', 'militia', 'archer', 'archer', 'spearman'].map((t, i) => w.spawnUnit(0, t, x + i * 30, y)), v = w.spawnUnit(0, 'villager', x, y + 60), e = w.spawnUnit(1, 'militia', x, y + 400);
  check('un ouvrier, un ennemi n’entrent pas dans un groupe', soldatsDe(w, [...l, v, e]).length === 5);
  formerLeGroupe(w, 0, l.slice(0, 3)); formerLeGroupe(w, 1, l.slice(2));
  check('un soldat n’est que d’un groupe : le dernier où on l’a mis', membresDuGroupe(w, 0).length === 2 && membresDuGroupe(w, 1).length === 3);
  w.killEntity(l[4], null);
  check('un soldat tombé quitte son groupe', membresDuGroupe(w, 1).length === 2);
  const r = restoreWorld(JSON.parse(JSON.stringify(serializeWorld(w))));
  check('la sauvegarde garde les groupes', [0, 1, 2].every((i) => membresDuGroupe(r, i).map((u) => u.id).join() === membresDuGroupe(w, i).map((u) => u.id).join()) && membresDuGroupe(r, 0).length === 2);
}

console.log('\n— La marche —');
{
  const { w, x, y } = arene(9);
  const l = [0, 1, 2, 3].map((i) => w.spawnUnit(0, 'militia', x - 9 * TILE, y + i * 24)), ennemi = w.spawnUnit(1, 'archer', x, y - 3 * TILE);
  ennemi.setStance ? ennemi.setStance('standGround') : (ennemi.stance = 'standGround');
  check('au repos, personne n’est au combat', !w.auCombat(l));
  w.commandUnits(l, x + 9 * TILE, y, { tolerance: 0, garde: true });
  const attaques = avancer(w, 25, () => l.some((u) => u.state === STATE.ATTACK));
  check('frappés en marche, ils se défendent', attaques);
  const tue = avancer(w, 25, () => ennemi.dead);
  const arrives = avancer(w, 40, () => l.filter((u) => !u.dead).every((u) => u.state === STATE.IDLE));
  const vivants = l.filter((u) => !u.dead);
  check('… l’assaillant tombé, ils reprennent leur chemin jusqu’au bout', tue && arrives && vivants.every((u) => Math.abs(u.x - (x + 9 * TILE)) < 3 * TILE), `${tue} ${arrives} ${vivants.map((u) => Math.round((u.x - x) / TILE)).join()}`);
}
{
  const { w, x, y } = arene(9);
  const l = [0, 1, 2, 3].map((i) => w.spawnUnit(0, 'militia', x - 2 * TILE, y + i * 24)), ennemis = [0, 1, 2, 3].map((i) => w.spawnUnit(1, 'militia', x, y + i * 24));
  avancer(w, 6, () => w.auCombat(l));
  check('en pleine mêlée, ils sont au combat', w.auCombat(l));
  avancer(w, 2);
  w.commandUnits(l, x - 12 * TILE, y, { tolerance: 0, garde: !w.auCombat(l) });
  let retourne = false;
  avancer(w, 5, () => { if (l.some((u) => !u.dead && u.state !== STATE.MOVE)) retourne = true; return false; });
  check('rappelés du combat, ils rentrent sans se retourner', !retourne && ennemis.length === 4, l.map((u) => u.state).join());
}
{
  const { w, x, y } = arene(9);
  const l = [w.spawnUnit(0, 'militia', x, y), w.spawnUnit(0, 'villager', x, y + 40)];
  executer(w, { place: 0, type: 'aller', unites: l.map((u) => u.id), x: x + 8 * TILE, y, garde: true });
  check('l’ordre qui se transmet porte la garde, pour les soldats seulement', l[0].enGarde === true && !l[1].enGarde);
}
console.log(echecs ? `\n❌ ${echecs} échec(s)` : '\n✅ Gestes de la partie : tout passe');
process.exit(echecs ? 1 : 0);
