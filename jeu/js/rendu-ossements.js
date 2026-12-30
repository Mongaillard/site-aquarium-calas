// ---------------------------------------------------------------------------
// Ce que l'on voit des ossements (js/ossements.js), pour l'œil seulement : les tas d'os laissés par les squelettes, le feu
// vert de ceux qui se relèvent, et la terre qui s'ouvre sous une Levée (js/pouvoirs.js).
//
// Mêmes règles que js/rendu-pouvoirs.js : `sous` pour la vue classique, `marques` pour celle à 360°, puis `dessus` dans
// les deux. (Un squelette relevé rejoue sa chute à l'envers : poseModele3D, js/render.js.)
// ---------------------------------------------------------------------------

import { TILE } from './config.js';
import { POUVOIRS } from './pouvoirs.js';
import { lueur, objetRendu, alea, TOUR } from './rendu-pouvoirs.js';
import { clamp } from './utils.js';

export const VERT = '#5dff8e', VERT_VIF = '#d2ffe0';
const TERRE = '#1a120a';
/** Le côté du tas d'os sur la carte, en points du monde. */
const COTE = TILE * 1.15;

export class RenduOssements {
  constructor(rendu) { this.rendu = rendu; this.fentes = new Map(); }

  get monde() { return this.rendu.world; }

  /** Les tas que l'on voit d'ici, et leur force : ils paraissent quand le corps s'efface, et partent en poussière. */
  *vus() {
    const w = this.monde;
    for (const o of w.ossements.tas) {
      const f = clamp((w.time - o.ne - 3.9) / 1.4, 0, 1) * clamp((o.fin - w.time) / 2, 0, 1);
      if (f > 0.02 && w.isVisible(o.x, o.y)) yield [o, f];
    }
  }

  /** Les Levées en cours que l'on voit : [la zone, ce qu'elle a d'ouvert]. */
  *levees() {
    const w = this.monde, l = POUVOIRS.levee;
    for (const z of w.pouvoirs.zones) {
      if (z.genre !== 'levee' || !(w.allies(z.camp, w.humanIndex) || w.isVisible(z.x, z.y))) continue;
      yield [z, clamp(z.age / l.montee, 0, 1) * clamp((z.vie - z.age) / l.reste, 0, 1)];
    }
  }

  /** La terre fendue d'une Levée : des crevasses qui partent du milieu, une lueur au fond. Peinte une fois par Levée. */
  fente(z) {
    let c = this.fentes.get(z.id);
    if (c) return c;
    if (this.fentes.size > 3) this.fentes.clear();
    c = document.createElement('canvas'); c.width = c.height = 256;
    const g = c.getContext('2d'), traits = [];
    for (let i = 0; i < 9; i++) {
      let a = (i / 9) * TOUR + alea(z.id + i) * 0.5, x = 128 + Math.cos(a) * 9, y = 128 + Math.sin(a) * 9, l = 9;
      const loin = 78 + 40 * alea(z.id * 3 + i), p = [[x, y]];
      while (l < loin) { a += (alea(l + i * 7.3 + z.id) - 0.5) * 1.1; x += Math.cos(a) * 11; y += Math.sin(a) * 11; l = Math.hypot(x - 128, y - 128); p.push([x, y]); if (p.length > 16) break; }
      traits.push(p);
      if (p.length > 4) { const m = p[p.length >> 1], b = a + (alea(i + z.id) < 0.5 ? 0.9 : -0.9); traits.push([m, [m[0] + Math.cos(b) * 15, m[1] + Math.sin(b) * 15], [m[0] + Math.cos(b + 0.4) * 27, m[1] + Math.sin(b + 0.4) * 27]]); }
    }
    g.lineCap = g.lineJoin = 'round';
    for (const [couleur, large, force, flou] of [['#0d0805', 9, 0.55, 0], [VERT, 5.4, 0.8, 10], ['#0a2414', 5, 0.9, 0], [VERT, 2.2, 1, 6], [VERT_VIF, 0.9, 1, 0]]) {
      g.strokeStyle = couleur; g.globalAlpha = force; g.shadowColor = VERT; g.shadowBlur = flou;
      for (const p of traits) for (let i = 1; i < p.length; i++) { g.lineWidth = large * (1 - 0.8 * (i / p.length)); g.beginPath(); g.moveTo(...p[i - 1]); g.lineTo(...p[i]); g.stroke(); }
    }
    this.fentes.set(z.id, c);
    return c;
  }

  // --- La vue classique : au sol, sous les troupes -------------------------------------

  sous(ctx) {
    const im = this.monde.ossements.tas.length ? objetRendu('ossements') : null;
    ctx.save();
    for (const [z, f] of this.levees()) {
      const c = this.fente(z), k = z.rayon * 2.1 * (0.55 + 0.45 * f);
      lueur(ctx, z.x, z.y, z.rayon * 1.15, VERT, 0.42 * f);
      ctx.globalAlpha = Math.min(1, f * 1.6); ctx.drawImage(c, z.x - k / 2, z.y - k / 2, k, k);
    }
    for (const [o, f] of this.vus()) {
      lueur(ctx, o.x, o.y + 3, COTE * 0.62, TERRE, 0.5 * f, 0.6);
      if (!im) continue;
      ctx.globalAlpha = f;
      ctx.save(); ctx.translate(o.x, o.y + 3); if (o.id % 2) ctx.scale(-1, 1); ctx.drawImage(im, -COTE / 2, -COTE / 2, COTE, COTE); ctx.restore();
    }
    ctx.restore();
  }

  // --- La vue à 360° : les mêmes choses, posées au sol ---------------------------------

  marques(vue) {
    const im = this.monde.ossements.tas.length ? objetRendu('ossements') : null;
    for (const [z, f] of this.levees()) {
      vue.marquer(0, z.x, z.y, z.rayon * 1.15, z.rayon * 1.15, 0, [0.36, 1, 0.56], 0.42 * f);
      vue.poserAPlat(this.fente(z), 1, z.x, z.y, z.rayon * 2.1 * (0.55 + 0.45 * f), Math.min(1, f * 1.6));
    }
    for (const [o, f] of this.vus()) {
      vue.marquer(0, o.x, o.y + 2, COTE * 0.55, COTE * 0.4, 0, [0.10, 0.07, 0.04], 0.5 * f);
      if (im) vue.poserAPlat(im, 1, o.x, o.y, COTE, f);
    }
  }

  // --- Par-dessus les troupes, dans les deux vues --------------------------------------

  dessus(ctx, P) {
    const w = this.monde, t = this.rendu.horloge || 0;
    ctx.save();
    ctx.globalCompositeOperation = 'lighter';
    for (const [z, f] of this.levees()) for (let i = 0; i < 14; i++) this.langue(ctx, P, z.x + Math.cos(i * 2.4) * z.rayon * 0.9 * Math.sqrt((i + 0.5) / 14), z.y + Math.sin(i * 2.4) * z.rayon * 0.9 * Math.sqrt((i + 0.5) / 14), t + i * 0.37, f * 0.8);
    for (const fx of w.effects) {
      if (fx.kind !== 'lever' || !w.isVisible(fx.x, fx.y)) continue;
      const v = clamp(fx.life / fx.max, 0, 1), s = P(fx.x, fx.y, 4);
      if (s) lueur(ctx, s.x, s.y, TILE * (0.9 - 0.3 * v) * s.k, VERT, 0.75 * v, 0.62);
      for (let i = 0; i < 5; i++) this.langue(ctx, P, fx.x + Math.cos(i * 1.257) * 8, fx.y + Math.sin(i * 1.257) * 5, t * 1.3 + i * 0.21, v);
    }
    ctx.restore();
  }

  /** Un feu follet : une langue de lumière verte qui monte en se tordant. */
  langue(ctx, P, x, y, t, force) {
    const u = t % 1, n = Math.floor(t), a = alea(n + x) * TOUR;
    for (let j = 0; j < 4; j++) {
      const h = 3 + (u * 26 - j * 3.2);
      if (h < 1) continue;
      const s = P(x + Math.sin(a + h * 0.22) * 2.4, y, h);
      if (s) lueur(ctx, s.x, s.y, (4.6 - j * 0.8) * (1 - u * 0.5) * s.k, j ? VERT : VERT_VIF, force * Math.sin(u * Math.PI) * (0.8 - j * 0.14));
    }
  }
}
