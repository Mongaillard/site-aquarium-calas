// ---------------------------------------------------------------------------
// Ce que l'on voit des ossements (js/ossements.js), pour l'œil seulement : la lueur des corps qui peuvent se relever, le feu
// vert de ceux qui se relèvent, et la terre qui s'ouvre sous une Levée (js/pouvoirs.js).
//
// Mêmes règles que js/rendu-pouvoirs.js : `sous` pour la vue classique, `marques` pour celle à 360°, puis `dessus` dans
// les deux. (Un squelette relevé rejoue sa chute à l'envers : poseModele3D, js/render.js.)
// ---------------------------------------------------------------------------

import { TILE } from './config.js';
import { POUVOIRS } from './pouvoirs.js';
import { lueur, alea, TOUR } from './rendu-pouvoirs.js';
import { clamp } from './utils.js';

export const VERT = '#5dff8e', VERT_VIF = '#d2ffe0';

/** Le côté du trou d'où sort un squelette, en points du monde. */
const TROU = 44;

export class RenduOssements {
  constructor(rendu) { this.rendu = rendu; this.fentes = new Map(); }

  get monde() { return this.rendu.world; }

  /** Les Levées en cours que l'on voit : [la zone, ce qu'elle a d'ouvert]. */
  *levees() {
    const w = this.monde, l = POUVOIRS.levee;
    for (const z of w.pouvoirs.zones) {
      if (z.genre !== 'levee' || !(w.allies(z.camp, w.humanIndex) || w.isVisible(z.x, z.y))) continue;
      yield [z, clamp(z.age / l.montee, 0, 1) * clamp((z.vie - z.age) / l.reste, 0, 1)];
    }
  }

  /** Les trous d'où sort un squelette : [l'effet, son âge, ce qu'il en reste]. La terre se referme derrière lui. */
  *trous() {
    const w = this.monde;
    for (const fx of w.effects) if (fx.kind === 'lever' && fx.terre && w.isVisible(fx.x, fx.y)) yield [fx, fx.max - fx.life, clamp((fx.max - fx.life) / 0.2, 0, 1) * clamp(fx.life / 1.1, 0, 1)];
  }

  /** Un trou : la terre crevée, sombre au milieu, des mottes retournées autour, une lueur au fond. Peint une fois pour toutes. */
  trou() {
    if (this.unTrou) return this.unTrou;
    const c = this.unTrou = document.createElement('canvas'), g = c.getContext('2d'); c.width = c.height = 192;
    // Une forme cabossée, de rayon r : `n` change la bosse.
    const bosse = (x, y, r, n, couleur, force = 1) => {
      g.globalAlpha = force; g.fillStyle = couleur; g.beginPath();
      for (let i = 0; i < 11; i++) { const a = (i / 11) * TOUR, q = r * (0.72 + 0.5 * alea(n + i * 3.7)); g.lineTo(x + Math.cos(a) * q, y + Math.sin(a) * q); }
      g.closePath(); g.fill();
    };
    for (let i = 0; i < 9; i++) {   // (les fissures : des coins de terre sombre, fins au bout)
      const a = (i / 9) * TOUR + (alea(i * 2.3) - 0.5) * 0.5, l = 56 + 32 * alea(i * 5.9), b = a + (alea(i * 7.1) - 0.5) * 0.6, k = 30;
      g.globalAlpha = 0.6; g.fillStyle = '#1a1008'; g.beginPath();
      g.moveTo(96 + Math.cos(a - 0.1) * k, 96 + Math.sin(a - 0.1) * k); g.lineTo(96 + Math.cos(b) * l * 0.62 + 3, 96 + Math.sin(b) * l * 0.62); g.lineTo(96 + Math.cos(a) * l, 96 + Math.sin(a) * l); g.lineTo(96 + Math.cos(a + 0.1) * k, 96 + Math.sin(a + 0.1) * k); g.fill();
    }
    g.shadowColor = 'rgba(10,6,2,.7)'; g.shadowBlur = 6; g.shadowOffsetX = 3; g.shadowOffsetY = 4;
    for (let i = 0; i < 34; i++) {
      const a = i * 2.4, r = 36 + 15 * alea(i * 4.3), t = 4.5 + 6 * alea(i * 8.1), x = 96 + Math.cos(a) * r, y = 96 + Math.sin(a) * r;
      bosse(x, y, t, i * 17, ['#3a2815', '#4b351d', '#5d4426', '#2f2010'][i % 4]);
    }
    g.shadowColor = 'transparent';
    bosse(96, 96, 36, 900, '#120b05'); bosse(96, 98, 29, 940, '#050402');
    const d = g.createRadialGradient(96, 100, 0, 96, 100, 27); d.addColorStop(0, 'rgba(93,255,142,.5)'); d.addColorStop(1, 'rgba(93,255,142,0)');
    g.globalAlpha = 1; g.fillStyle = d; g.fillRect(60, 60, 72, 72);
    return c;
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
    ctx.save();
    for (const [z, f] of this.levees()) {
      const c = this.fente(z), k = z.rayon * 2.1 * (0.55 + 0.45 * f);
      lueur(ctx, z.x, z.y, z.rayon * 1.15, VERT, 0.42 * f);
      ctx.globalAlpha = Math.min(1, f * 1.6); ctx.drawImage(c, z.x - k / 2, z.y - k / 2, k, k);
    }
    for (const [fx, , f] of this.trous()) { ctx.globalAlpha = f; ctx.drawImage(this.trou(), fx.x - TROU / 2, fx.y + 4 - TROU * 0.3, TROU, TROU * 0.6); }
    ctx.restore();
  }

  // --- La vue à 360° : les mêmes choses, posées au sol ---------------------------------

  marques(vue) {
    for (const [z, f] of this.levees()) {
      vue.marquer(0, z.x, z.y, z.rayon * 1.15, z.rayon * 1.15, 0, [0.36, 1, 0.56], 0.42 * f);
      vue.poserAPlat(this.fente(z), 1, z.x, z.y, z.rayon * 2.1 * (0.55 + 0.45 * f), Math.min(1, f * 1.6));
    }
    for (const [fx, , f] of this.trous()) vue.poserAPlat(this.trou(), 1, fx.x, fx.y + 3, TROU, f);
  }

  // --- Par-dessus les troupes, dans les deux vues --------------------------------------

  dessus(ctx, P) {
    const w = this.monde, t = this.rendu.horloge || 0;
    ctx.save();
    // Les mottes que soulève un squelette en perçant le sol.
    for (const [fx, age] of this.trous()) for (let i = 0; i < 26 && age < 1.3; i++) {
      const n = fx.x * 0.37 + fx.y + i * 5.1, s = age - (i % 2 ? 0 : 0.45) - alea(n) * 0.25, vite = 26 + 34 * alea(n + 1), h = vite * s - 85 * s * s, a = alea(n + 2) * TOUR, d = 5 + (8 + 18 * alea(n + 3)) * s;
      const p = s > 0 && h > 0 ? P(fx.x + Math.cos(a) * d, fx.y + 3 + Math.sin(a) * d * 0.7, h) : null, r = p ? (0.35 + 0.65 * alea(n + 4) ** 2) * p.k : 0;
      if (!p) continue;
      ctx.fillStyle = ['#2e2011', '#4b351d', '#634a2a'][i % 3]; ctx.beginPath();
      for (let j = 0; j < 5; j++) { const b = j * 1.257 + a + s * 6, q = r * (0.7 + 0.6 * alea(n + j * 2.9)); ctx.lineTo(p.x + Math.cos(b) * q, p.y + Math.sin(b) * q); }
      ctx.fill();
    }
    ctx.globalCompositeOperation = 'lighter';
    for (const [z, f] of this.levees()) for (let i = 0; i < 14; i++) this.langue(ctx, P, z.x + Math.cos(i * 2.4) * z.rayon * 0.9 * Math.sqrt((i + 0.5) / 14), z.y + Math.sin(i * 2.4) * z.rayon * 0.9 * Math.sqrt((i + 0.5) / 14), t + i * 0.37, f * 0.8);
    // Un corps qui peut encore se relever luit à peine : on sait lesquels, et combien de temps.
    for (const o of w.ossements.tas) {
      const f = clamp((w.time - o.ne - 1) / 1.5, 0, 1) * clamp((o.fin - w.time) / 2, 0, 1), s = f > 0 && w.isVisible(o.x, o.y) ? P(o.x, o.y, 3) : null;
      if (s) lueur(ctx, s.x, s.y, TILE * 0.62 * s.k, VERT, f * (0.2 + 0.07 * Math.sin(t * 2.6 + o.id)), 0.6);
    }
    for (const fx of w.effects) {
      if (fx.kind !== 'lever' || !w.isVisible(fx.x, fx.y)) continue;
      const v = clamp(fx.life / fx.max, 0, 1), s = P(fx.x, fx.y, 4);
      if (s) lueur(ctx, s.x, s.y, TILE * (0.9 - 0.3 * v) * s.k, VERT, (fx.terre ? 0.42 : 0.75) * v, 0.62);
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
