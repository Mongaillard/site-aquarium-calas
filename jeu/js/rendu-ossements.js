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
/** Le côté du tas d'os sur la carte, en points du monde. */
const COTE = TILE * 1.3;

let tas = null;
/** Le tas d'os et son ombre, sur une seule toile (la vue à 360° la pose à plat) ; null tant que la planche n'est pas arrivée. */
function imageDuTas() {
  const im = tas ? null : objetRendu('ossements');
  if (!im) return tas;
  tas = document.createElement('canvas'); tas.width = tas.height = 192;
  const g = tas.getContext('2d');
  g.shadowColor = 'rgba(12,8,4,.85)'; g.shadowBlur = 12; g.shadowOffsetX = 5; g.shadowOffsetY = 7;   // (pas de `filter` : Safari l'ignore)
  g.drawImage(im, 10, 10, 172, 172);
  return tas;
}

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
    const g = c.getContext('2d'), traits = [], n0 = z.id * 13.7;
    // Une crevasse : des pas courts qui zigzaguent sans perdre leur cap, plus fins vers le bout ; quelques branches.
    const tracer = (x, y, cap, long, large, graine) => {
      const p = [[x, y, large]];
      for (let l = 0, i = 0; l < long; i++) {
        const a = cap + (alea(graine + i * 3.1) - 0.5) * 1.7, d = 4 + 5 * alea(graine + i * 7.7);
        cap += (alea(graine + i * 1.3) - 0.5) * 0.24;
        x += Math.cos(a) * d; y += Math.sin(a) * d; l += d;
        p.push([x, y, large * (1 - l / (long + 8)) * (0.55 + 0.7 * alea(graine + i * 5.3))]);
        if (large > 4 && i > 1 && alea(graine + i * 9.1) < 0.24) tracer(x, y, cap + (alea(graine + i) < 0.5 ? 0.8 : -0.8), long * 0.32, p[p.length - 1][2] * 0.75, graine + 40 + i);
      }
      traits.push(p);
    };
    for (let i = 0; i < 8; i++) tracer(128, 128, (i / 8) * TOUR + (alea(n0 + i) - 0.5) * 0.4, 72 + 44 * alea(n0 + i * 2.7), 8.5, n0 + i * 61);
    const peindre = (couleur, k, force, flou) => {
      g.fillStyle = couleur; g.globalAlpha = force; g.shadowColor = VERT; g.shadowBlur = flou;
      for (const p of traits) {
        const bord = (cote) => p.map(([x, y, l], i) => { const [ax, ay] = p[Math.max(0, i - 1)], [bx, by] = p[Math.min(p.length - 1, i + 1)], q = Math.hypot(bx - ax, by - ay) || 1; return [x - ((by - ay) / q) * l * k * cote, y + ((bx - ax) / q) * l * k * cote]; });
        g.beginPath(); for (const [x, y] of [...bord(0.5), ...bord(-0.5).reverse()]) g.lineTo(x, y); g.closePath(); g.fill();
      }
    };
    peindre('#1d120a', 1.35, 0.45, 0);
    peindre('#070a05', 1, 0.92, 0);
    peindre('#2fae5c', 0.42, 0.85, 7);
    peindre(VERT, 0.16, 0.9, 3);
    this.fentes.set(z.id, c);
    return c;
  }

  // --- La vue classique : au sol, sous les troupes -------------------------------------

  sous(ctx) {
    const im = this.monde.ossements.tas.length ? imageDuTas() : null;
    ctx.save();
    for (const [z, f] of this.levees()) {
      const c = this.fente(z), k = z.rayon * 2.1 * (0.55 + 0.45 * f);
      lueur(ctx, z.x, z.y, z.rayon * 1.15, VERT, 0.42 * f);
      ctx.globalAlpha = Math.min(1, f * 1.6); ctx.drawImage(c, z.x - k / 2, z.y - k / 2, k, k);
    }
    if (im) for (const [o, f] of this.vus()) {
      ctx.globalAlpha = f;
      ctx.save(); ctx.translate(o.x, o.y + 3); if (o.id % 2) ctx.scale(-1, 1); ctx.drawImage(im, -COTE / 2, -COTE / 2, COTE, COTE); ctx.restore();
    }
    ctx.restore();
  }

  // --- La vue à 360° : les mêmes choses, posées au sol ---------------------------------

  marques(vue) {
    const im = this.monde.ossements.tas.length ? imageDuTas() : null;
    for (const [z, f] of this.levees()) {
      vue.marquer(0, z.x, z.y, z.rayon * 1.15, z.rayon * 1.15, 0, [0.36, 1, 0.56], 0.42 * f);
      vue.poserAPlat(this.fente(z), 1, z.x, z.y, z.rayon * 2.1 * (0.55 + 0.45 * f), Math.min(1, f * 1.6));
    }
    if (im) for (const [o, f] of this.vus()) vue.poserAPlat(im, 1, o.x, o.y, COTE, f);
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
