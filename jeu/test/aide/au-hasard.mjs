// Un joueur qui fait n'importe quoi, mais toujours de la même façon : des ordres de tous les types, tirés au hasard dans ce
// que le monde montre à une place. Les essais du jeu en ligne s'en servent (determinisme, en-ligne) : aucun joueur réel
// n'irait essayer tout cela en quatre minutes.
import { ORDRES } from '../../js/ordres-forme.js';
import { BUILDING_TYPES, UNIT_TYPES, TECHS, STANCES, TILE } from '../../js/config.js';
import { GESTES, POUVOIR_DE } from '../../js/pouvoirs.js';

export class Hasard {
  constructor(graine) { this.s = graine >>> 0; }
  suivant() { this.s = (this.s + 0x6d2b79f5) | 0; let t = Math.imul(this.s ^ (this.s >>> 15), 1 | this.s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }
  entier(n) { return Math.floor(this.suivant() * n); }
  un(liste) { return liste[this.entier(liste.length)]; }
  quelques(liste, max) { const n = 1 + this.entier(max), depart = this.entier(Math.max(1, liste.length)); return liste.slice(depart, depart + n); }
}

const RESSOURCES = ['food', 'wood', 'gold', 'poussiere'];
// (Ce qui fait une partie, plutôt que ce qui la finit : raser, renvoyer et la cloche sont rares.)
const TIRAGE = Object.keys(ORDRES).filter((t) => t !== 'quitter').flatMap((t) => Array(({ aller: 9, marche: 4, former: 9, batir: 9, affecter: 4, rempart: 3, pouvoir: 4, embarquer: 3, debarquer: 2, raser: 0, renvoyer: 0, cloche: 0 })[t] ?? 2).fill(t)).concat(['cloche', 'renvoyer', 'raser']);

/** Un ordre au hasard pour cette place, ou null s'il n'y a rien à en faire. */
export function ordreAuHasard(w, place, h, type = h.un(TIRAGE)) {
  const siennes = w.units.filter((u) => u.playerIndex === place && !u.dead), siens = w.buildings.filter((b) => b.playerIndex === place && !b.dead);
  const ouvriers = siennes.filter((u) => u.isVillager), navires = siennes.filter((u) => u.def.transport), soldats = siennes.filter((u) => !u.isVillager && !u.isAnimal);
  const ids = (l) => l.map((e) => e.id), foyer = siens[0] || siennes[0];
  if (!foyer) return null;
  const partout = () => ({ x: h.suivant() * w.map.pixelWidth, y: h.suivant() * w.map.pixelHeight });
  const pres = (r) => ({ x: foyer.x + (h.suivant() - 0.5) * r * TILE, y: foyer.y + (h.suivant() - 0.5) * r * TILE });
  const quelquUn = () => { const e = h.un(h.suivant() < 0.5 ? w.units : w.buildings); return e && !e.dead ? e : null; };
  switch (type) {
    case 'aller': {
      const cible = h.suivant() < 0.6 ? quelquUn() : null, p = cible || (h.suivant() < 0.5 ? partout() : pres(24));
      return siennes.length ? { type, unites: ids(h.quelques(siennes, 8)), x: p.x, y: p.y, cible: cible ? cible.id : null, garde: h.suivant() < 0.5, agressif: h.suivant() < 0.2 } : null;
    }
    case 'marche': return soldats.length ? { type, unites: ids(h.quelques(soldats, 14)), ...partout() } : null;
    case 'arreter': case 'renvoyer': return siennes.length > 6 ? { type, unites: ids(h.quelques(siennes, 2)) } : null;
    case 'attitude': return siennes.length ? { type, unites: ids(h.quelques(siennes, 6)), attitude: h.un(Object.keys(STANCES)) } : null;
    case 'abriter': { const b = siens.filter((x) => x.def.garrison); return b.length && siennes.length ? { type, unites: ids(h.quelques(siennes, 5)), batiment: h.un(b).id } : null; }
    case 'liberer': return siens.length ? { type, batiment: h.un(siens).id } : null;
    case 'cloche': return { type };
    case 'embarquer': return navires.length && soldats.length ? { type, unites: ids(h.quelques(soldats, 6)), navire: h.un(navires).id } : null;
    case 'appeler': case 'debarquer': return navires.length ? { type, navires: ids(navires) } : null;
    case 'affecter': return ouvriers.length ? { type, unite: h.un(ouvriers).id, ressource: h.un(RESSOURCES) } : null;
    case 'renfort': return ouvriers.length && siens.length ? { type, unite: h.un(ouvriers).id, chantiers: ids(siens.filter((b) => !b.complete)).concat(siens[0].id) } : null;
    case 'repartition': { const food = h.entier(60), wood = h.entier(41); return { type, parts: h.suivant() < 0.4 ? null : { food, wood, gold: 100 - food - wood } }; }
    case 'ouvriersAuto': return { type, oui: h.suivant() < 0.7 };
    case 'former': { const b = siens.filter((x) => x.complete && x.def.trains); return b.length ? ((x) => ({ type, batiment: x.id, troupe: h.un(x.def.trains) }))(h.un(b)) : null; }
    case 'annulerFile': { const b = siens.filter((x) => x.queue.length); return b.length ? ((x) => { const rang = h.entier(x.queue.length); return { type, batiment: x.id, rang, quoi: x.queue[rang].id }; })(h.un(b)) : null; }
    case 'age': return { type, batiment: (siens.find((b) => b.type === 'towncenter') || foyer).id };
    case 'recherche': return siens.length ? { type, batiment: h.un(siens).id, tech: h.un(Object.keys(TECHS)) } : null;
    case 'ralliement': { const b = siens.filter((x) => x.def.trains), cible = h.suivant() < 0.5 ? h.un(siennes) || null : null, p = cible || pres(20); return b.length ? { type, batiment: h.un(b).id, x: p.x, y: p.y, cible: cible ? cible.id : null } : null; }
    case 'batir': {
      const quoi = h.un(Object.keys(BUILDING_TYPES));
      for (let k = 0; k < 30; k++) {   // (un endroit qui convient, tant qu'à faire)
        const tx = Math.floor(foyer.x / TILE) + h.entier(34) - 17, ty = Math.floor(foyer.y / TILE) + h.entier(34) - 17;
        if (tx >= 0 && ty >= 0 && w.canPlace(place, quoi, tx, ty)) return { type, batiment: quoi, tx, ty, unites: ids(h.quelques(ouvriers, 3)) };
      }
      return null;
    }
    case 'rempart': {
      const tx = Math.floor(foyer.x / TILE) + h.entier(24) - 12, ty = Math.floor(foyer.y / TILE) + h.entier(24) - 12, n = 4 + h.entier(9), droit = h.suivant() < 0.5;
      const cases = Array.from({ length: n }, (_, i) => (droit ? [tx + i, ty] : [tx, ty + i])).filter(([x, y]) => x >= 0 && y >= 0);
      return cases.length > 3 ? { type, cases: cases.filter((_, i) => i !== 2), portails: [cases[2]], unites: ids(h.quelques(ouvriers, 3)) } : null;
    }
    case 'verrou': { const p = siens.filter((b) => b.def.portail); return p.length ? { type, batiment: h.un(p).id, ferme: h.suivant() < 0.5 } : null; }
    case 'annulerChantier': { const c = siens.filter((b) => !b.complete); return c.length ? { type, batiment: h.un(c).id } : null; }
    case 'raser': { const b = siens.filter((x) => x.complete && x.type !== 'towncenter'); return b.length ? { type, batiment: h.un(b).id } : null; }
    case 'consigne': { const a = w.players.find((p) => p.index !== place && w.allies(p.index, place)); return a ? { type, allie: a.index, consigne: h.un(['attaquer', 'defendre', 'libre']), ...partout() } : null; }
    case 'pouvoir': { const g = GESTES[POUVOIR_DE[w.players[place].civ]] || []; const a = partout(), b = pres(12); return g.length ? { type, geste: h.un(g), x: b.x, y: b.y, x2: a.x, y2: a.y } : null; }
    default: return null;
  }
}

/** Des réserves pleines, et le pouvoir de chacun prêt. */
export function combler(w) {
  for (const p of w.players) Object.assign(p.resources, { food: 6000, wood: 6000, gold: 6000 });
  for (const c of w.pouvoirs.camps) if (c) { c.jauge = 1; c.poussiere = 500; }
}

/** De quoi faire de tout, vite : une avance d'un âge ou deux, une armée et un transport chargé près de chaque base. Le même appel sur chaque copie du monde y fait la même chose. */
export function equiper(w) {
  combler(w);
  for (const p of w.players) {
    p.age = p.index % 2 ? 2 : 1;
    const d = w.map.startPositions[p.index], x = (d.tx + 0.5) * TILE, y = (d.ty + 0.5) * TILE;
    w.conditionAge(p).types.forEach((type, i) => w.spawnBuilding(p.index, type, d.tx - 9 + i * 4, d.ty - 8, true));   // (ce que l'âge suivant demande)
    let k = 0;
    for (const type of Object.keys(UNIT_TYPES)) {
      const def = UNIT_TYPES[type];
      if (type === 'villager' || !def.cost || def.naval || def.animal) continue;
      if (w.canTrain && k < 14) w.spawnUnit(p.index, type, x + ((k % 7) - 3) * TILE, y + (5 + Math.floor(k / 7)) * TILE);
      k++;
    }
    if (w.map.mer && w.reliefId !== 'terres') for (const type of Object.keys(UNIT_TYPES)) if (UNIT_TYPES[type].naval) w.spawnUnit(p.index, type, x, y);
  }
}
