// ---------------------------------------------------------------------------
// Les ossements (les Sans-Repos) : une armée nombreuse et faible, que ses nécromanciens relèvent.
//
//   Un squelette tombe : son corps reste à terre (OSSEMENTS.duree). Un nécromancien arrêté non loin les relève, un à la
//   fois, avec la moitié de sa vie. Relevé une fois, il ne laisse plus rien. On bat donc cette armée en visant d'abord
//   ses nécromanciens, ou en la repoussant loin de ses morts.
//   Rien à relever, et l'ennemi en vue : il fait sortir de terre un squelette de passage, toutes les `appelle.cadence` secondes.
//   La Levée (js/pouvoirs.js) et le Dragon abattu en font sortir aussi : ils n'occupent aucune
//   place, ne rapportent rien à qui les abat, et tombent en poussière au bout de `passage` secondes.
//
// Quels types laissent des os, combien se forment à la fois : dans CIVILISATIONS (js/config.js — `os`, `paire`, `releve`,
// `laisse`). Aucun tirage au sort de plus que celui de toute troupe qui naît, et tout est dans la sauvegarde. Le rendu lit
// `world.ossements.tas` et l'effet « lever ».
// ---------------------------------------------------------------------------

import { TILE } from './config.js';
import { STATE } from './entities.js';
import { dist2 } from './utils.js';
import { atan2, carre, cos, sin } from './calcul.js';

/** Les réglages : secondes, cases, et la part de sa vie, en pour cent, que retrouve un squelette relevé. */
export const OSSEMENTS = { duree: 20, vie: 50, passage: 30, tasMax: 80, lever: 0.9, sortir: 1.5 };   // (`lever`, `sortir` : le temps de se remettre debout, ou de sortir de terre, sans rien faire d'autre)

export class Ossements {
  constructor(world) {
    this.world = world;
    this.tas = [];        // { id, x, y, type, camp, facing, ne, fin }
    this.prochain = 1;
  }

  /** Une troupe vient de tomber : ce qu'elle laisse. Rend ses os, s'ils attendent un nécromancien ; sinon rien. */
  tomber(e) {
    const w = this.world;
    if (e.kind !== 'unit' || e.isAnimal || w.map.planDe(e.x, e.y) >= 0) return null;   // (tombée à l'eau : rien ne reste)
    if (e.def.laisse && !e.jusque) this.sortir(e.playerIndex, e.x, e.y, e.def.laisse);
    if (!e.def.os || e.jusque || e.relevee) return null;
    if (this.tas.length >= OSSEMENTS.tasMax) this.tas.shift();
    const duree = OSSEMENTS.duree + (w.players[e.playerIndex].mods.osDurables || 0);
    // (`vue` : celle où le rendu montrait la troupe, pour qu'elle y tombe et y reste ; pour l'œil seulement, hors sauvegarde.)
    const o = { id: this.prochain++, x: e.x, y: e.y, type: e.type, camp: e.playerIndex, facing: e.facing, vue: e._vue3d ? e._vue3d.k : -1, ne: w.time, fin: w.time + duree };
    this.tas.push(o);
    return o;
  }

  /** Les os tombés en poussière s'en vont, et les squelettes de passage avec leur heure. */
  update() {
    const w = this.world;
    if (this.tas.length) this.tas = this.tas.filter((o) => o.fin > w.time);
    for (const u of w.units.filter((v) => v.jusque && v.jusque <= w.time)) w.killEntity(u, null, true);
  }

  /** Un nécromancien, à chaque pas : arrêté, il relève les os les plus proches, l'un après l'autre ; s'il n'y en a pas, il en appelle. */
  oeuvrer(u, dt) {
    if (u.repriseDuRite > 0) u.repriseDuRite -= dt;
    if (u.repriseDeLAppel > 0) u.repriseDeLAppel -= dt;
    if (u.repriseDuRite > 0 || (u.state !== STATE.IDLE && u.state !== STATE.ATTACK)) return;
    let choix = null, pres = carre(u.def.releve.portee * TILE);
    for (const o of this.tas) {
      if (o.camp !== u.playerIndex) continue;
      const d = dist2(o.x, o.y, u.x, u.y);
      if (d < pres) { pres = d; choix = o; }
    }
    if (!choix) { if (u.def.appelle && !(u.repriseDeLAppel > 0)) this.appeler(u); return; }
    this.officier(u, choix);
    this.relever(choix);
  }

  /** Rien à relever : l'ennemi en vue, un squelette de passage sort de terre entre lui et le nécromancien. */
  appeler(u) {
    const { vue, cadence } = u.def.appelle, e = this.world.findEnemyNear(u, vue * TILE);
    const cap = e ? atan2(e.y - u.y, e.x - u.x) : 0;
    if (!e || !this.sortir(u.playerIndex, u.x + cos(cap) * TILE * 1.4, u.y + sin(cap) * TILE * 1.4, 1, cap).length) { u.repriseDeLAppel = 0.5; return; }
    this.officier(u, e);
    u.repriseDeLAppel = cadence;
  }

  /** Le geste du nécromancien, tourné vers ceux qu'il lève. */
  officier(u, vers) {
    u.repriseDuRite = u.def.releve.cadence;
    u.attackCooldown = u.def.attackSpeed;   // (il ne soigne pas en même temps)
    u.rite = this.world.time;               // (son geste, joué en entier : ses bras montent avec le squelette. Voir poseModele3D, js/render.js)
    u.faceTowards(vers.x, vers.y);
  }

  /** Ces os se relèvent : la même troupe, à la moitié de sa vie — à toute sa vie, avec les Rites interdits. */
  relever(o) {
    const w = this.world, i = this.tas.indexOf(o);
    if (i >= 0) this.tas.splice(i, 1);
    const u = w.spawnUnit(o.camp, o.type, o.x, o.y);
    u.hp = Math.max(1, Math.round((u.maxHp * (w.players[o.camp].mods.vieRelevee || OSSEMENTS.vie)) / 100));
    u.relevee = true;
    this.montrer(u, o.facing, OSSEMENTS.lever);
    return u;
  }

  /** Des squelettes de passage sortent de terre autour d'un point. Rend ceux qui ont trouvé où se tenir. */
  sortir(camp, x, y, nombre, cap) {
    const w = this.world, sortis = [];
    for (let k = 0; k < nombre; k++) {
      const a = k * 2.4, r = nombre > 1 ? TILE * (0.5 + 0.55 * Math.sqrt(k)) : 0;
      const pied = w.map.findOpenTile(Math.floor((x + cos(a) * r) / TILE), Math.floor((y + sin(a) * r) / TILE), 3);
      if (!pied || w.map.planDe((pied.tx + 0.5) * TILE, (pied.ty + 0.5) * TILE) >= 0) continue;
      const u = w.spawnUnit(camp, 'militia', (pied.tx + 0.5) * TILE, (pied.ty + 0.5) * TILE);
      u.jusque = w.time + OSSEMENTS.passage;
      this.montrer(u, cap ?? a, OSSEMENTS.sortir);
      sortis.push(u);
    }
    w.recomputePopulation();
    return sortis;
  }

  montrer(u, facing, duree) {
    const w = this.world;
    u.facing = facing;
    u.leve = w.time + duree;
    // (`terre` : il sort du sol, qui se fend et se referme. Voir js/rendu-ossements.js et Renderer.sousTerre.)
    const reste = duree + (u.jusque ? 1.3 : 0.5);
    w.effects.push({ kind: 'lever', x: u.x, y: u.y, life: reste, max: reste, ...(u.jusque ? { terre: true } : {}) });
    w.pushEvent({ type: 'releve', x: u.x, y: u.y, player: u.playerIndex });
  }

  etat() { return { tas: this.tas.map(({ vue, ...o }) => o), prochain: this.prochain }; }

  reprendre(e) {
    if (!e || !Array.isArray(e.tas)) return;
    this.tas = e.tas.filter((o) => o && Number.isFinite(o.x) && Number.isFinite(o.y) && Number.isFinite(o.fin) && this.world.players[o.camp]).slice(0, OSSEMENTS.tasMax).map((o) => ({ ...o }));
    this.prochain = Number.isInteger(e.prochain) ? e.prochain : 1;
  }
}
