// ---------------------------------------------------------------------------
// Ce que l'on voit du Grand Gel (js/pouvoirs.js, js/glace.js), pour l'œil seulement : le givre gagne depuis le centre, en
// aiguilles ; sur la terre il blanchit l'herbe, sur l'eau il pose une plaque de glace ; puis la glace se fend et cède.
//
// Une seule toile par gel, vue de dessus, peinte une fois : la vue classique la pose au sol, la vue à 360° aussi. Rien ne
// se calcule d'un coup : le motif se prépare ligne à ligne dès le début d'une partie où quelqu'un peut geler, et la toile
// se peint à mesure que le givre avance.
// ---------------------------------------------------------------------------

import { TILE } from './config.js';
import { TERRAIN } from './map.js';
import { POUVOIRS, etatDuGel } from './pouvoirs.js';
import { clamp } from './utils.js';

const TOUR = Math.PI * 2, N = 384, COTE = 640;
/** Le côté de la toile, en rayons du gel : le givre déborde un peu du cercle. */
export const COTE_GEL = 2.24;
/** Ce que met un gel à s'effacer, une fois fini. */
const FONTE = 1.3;

const doux = (a, b, v) => { const u = clamp((v - a) / (b - a), 0, 1); return u * u * (3 - 2 * u); };
const alea = (n) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };

// --- Le motif : un carreau sans couture ---------------------------------------------------

const motif = { lignes: 0, glace: null, givre: null, force: null };
const hasard = (x, y, s) => { let h = (Math.imul(x, 374761393) + Math.imul(y, 668265263) + Math.imul(s, 1274126177)) | 0; h = Math.imul(h ^ (h >>> 13), 1103515245); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };

/** Du bruit lissé, qui se répète toutes les `f` mailles. */
function ondee(x, y, f, s) {
  const X = Math.floor(x), Y = Math.floor(y), u = x - X, v = y - Y, a = u * u * (3 - 2 * u), b = v * v * (3 - 2 * v);
  const x0 = ((X % f) + f) % f, x1 = (x0 + 1) % f, y0 = ((Y % f) + f) % f, y1 = (y0 + 1) % f;
  const h = hasard(x0, y0, s) * (1 - a) + hasard(x1, y0, s) * a, k = hasard(x0, y1, s) * (1 - a) + hasard(x1, y1, s) * a;
  return h * (1 - b) + k * b;
}
const nuee = (u, v, f, s) => ondee(u * f, v * f, f, s) * 0.5 + ondee(u * f * 2, v * f * 2, f * 2, s + 1) * 0.27 + ondee(u * f * 4, v * f * 4, f * 4, s + 2) * 0.15 + ondee(u * f * 8, v * f * 8, f * 8, s + 3) * 0.08;

/** Les plaques : l'écart au bord le plus proche entre deux plaques, et le numéro de la plaque. */
function plaque(x, y, f, s, r) {
  const X = Math.floor(x), Y = Math.floor(y);
  let a = 9, b = 9, n = 0;
  for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) {
    const cx = (((X + i) % f) + f) % f, cy = (((Y + j) % f) + f) % f, d = Math.hypot(X + i + hasard(cx, cy, s) - x, Y + j + hasard(cx, cy, s + 9) - y);
    if (d < a) { b = a; a = d; n = hasard(cx, cy, s + 5); } else if (d < b) b = d;
  }
  r[0] = b - a; r[1] = n;
}

/** Encore `lignes` lignes du motif ; vrai quand il est prêt. */
export function preparerLeGel(lignes = 2) {
  const m = motif;
  if (m.lignes >= N) return true;
  if (!m.glace) { m.glace = new Uint8ClampedArray(N * N * 3); m.givre = new Uint8ClampedArray(N * N * 3); m.force = new Uint8ClampedArray(N * N); }
  const p = [0, 0], q = [0, 0], fin = Math.min(N, m.lignes + lignes);
  for (let y = m.lignes; y < fin; y++) for (let x = 0; x < N; x++) {
    const u = x / N, v = y / N, o = y * N + x, c = o * 3, w = nuee(u, v, 5, 11), z = nuee(u, v, 9, 31);
    // La glace : des plaques un peu décalées de ton, un bourrelet pâle entre elles, des veines fines, de la neige soufflée.
    plaque(u * 4 + (w - 0.5) * 0.9, v * 4 + (z - 0.5) * 0.9, 4, 71, p); plaque(u * 13 + (z - 0.5) * 1.4, v * 13 + (w - 0.5) * 1.4, 13, 171, q);
    const fond = clamp(0.18 + (w - 0.3) * 1.15 + (p[1] - 0.5) * 0.26, 0, 1), joint = (1 - doux(0.004, 0.018 + 0.075 * z, p[0])) * doux(0.30, 0.52, w), creux = doux(0.03, 0.07, p[0]) * (1 - doux(0.07, 0.16, p[0]));
    const veine = (1 - doux(0.0, 0.05, q[0])) * 0.34 * doux(0.42, 0.6, z), neige = doux(0.52, 0.72, z * 0.6 + w * 0.4 + (1 - doux(0.03, 0.2, p[0])) * 0.10) * 0.86, grain = (hasard(x, y, 3) - 0.5) * 7;
    const blanc = Math.max(neige, joint * 0.70, veine), ombre = 1 - creux * 0.13;
    m.glace[c] = (((104 + 74 * fond) * ombre) * (1 - blanc) + 238 * blanc) + grain; m.glace[c + 1] = (((160 + 56 * fond) * ombre) * (1 - blanc) + 247 * blanc) + grain; m.glace[c + 2] = (((190 + 44 * fond) * ombre) * (1 - blanc) + 253 * blanc) + grain;
    // Le givre : une croûte de petits cristaux, éclairée d'en haut à gauche ; `force`, là où il prend d'abord.
    const h = nuee(u, v, 24, 51), pente = clamp((h - nuee(u + 1.6 / N, v + 1.6 / N, 24, 51)) * 3.4, -1, 1), jour = 0.80 + 0.20 * pente + (hasard(x, y, 8) - 0.5) * 0.05, eclat = hasard(x, y, 6) > 0.992 ? 26 : 0;
    m.givre[c] = 226 * jour + 8 + eclat; m.givre[c + 1] = 238 * jour + 12 + eclat; m.givre[c + 2] = 246 * jour + 20 + eclat;
    m.force[o] = clamp((h * 0.55 + z * 0.45 - 0.26) * 2.05, 0, 1) * 255;
  }
  m.lignes = fin;
  return fin >= N;
}

// --- La toile d'un gel ----------------------------------------------------------------------

export class RenduGel {
  /** @param z la zone (`world.pouvoirs.zones`, genre 'gel') : la toile n'en garde que la place et la graine. */
  constructor(map, z) {
    this.map = map; this.x = z.x; this.y = z.y; this.rayon = z.rayon; this.graine = z.id * 13 + 1;
    this.cote = z.rayon * COTE_GEL;
    this.toile = document.createElement('canvas'); this.toile.width = this.toile.height = COTE;
    this.version = 0; this.peinte = -9; this.moment = -1; this.reste = FONTE; this.eau = false;
    this.fini = document.createElement('canvas'); this.fini.width = this.fini.height = COTE;   // le givre tel qu'il sera, peint du milieu vers les bords
    this.faites = 0;
    this.pointes = Array.from({ length: 150 }, (_, i) => 0.90 + 0.10 * alea(i * 3.7 + this.graine) + (i % 2 ? 0.10 * alea(i * 1.9 + this.graine) : -0.03));
  }

  /** De l'eau sous ce point (0 à 1), rive adoucie. */
  eauEn(x, y) {
    const { map } = this, u = x / TILE - 0.5, v = y / TILE - 0.5, X = Math.floor(u), Y = Math.floor(v), a = u - X, b = v - Y;
    const e = (i, j) => (map.terrain[clamp(Y + j, 0, map.h - 1) * map.w + clamp(X + i, 0, map.w - 1)] === TERRAIN.WATER ? 1 : 0);
    return (e(0, 0) * (1 - a) + e(1, 0) * a) * (1 - b) + (e(0, 1) * (1 - a) + e(1, 1) * a) * b;
  }

  /** Peint `n` lignes de plus de chaque côté du milieu. */
  peindre(n) {
    const demi = COTE / 2;
    if (this.faites >= demi) return;
    const g = this.fini.getContext('2d'), de = this.faites, a = Math.min(demi, de + n), px = this.cote / COTE;
    for (const y0 of [demi - a, demi + de]) {
      const im = g.createImageData(COTE, a - de), D = im.data;
      for (let j = 0; j < a - de; j++) {
        const Y = y0 + j, wy = this.y + (Y + 0.5 - demi) * px, my = (Y + this.graine * 31) % N;
        for (let X = 0; X < COTE; X++) {
          const dx = X + 0.5 - demi, dy = Y + 0.5 - demi, d = Math.sqrt(dx * dx + dy * dy) * px / this.rayon;
          if (d > 1.1) continue;
          const o = (j * COTE + X) * 4, m = my * N + (X + this.graine * 17) % N, f = motif.force[m] / 255, c = m * 3, e = this.eauEn(this.x + dx * px, wy) + (f - 0.5) * 0.30;
          const terre = doux(0, 0.30, f + clamp((1.02 - d) * 2.7, 0, 1) * 1.12 - 1), G = motif.givre, V = motif.glace;
          if (e < 0.46) { D[o] = G[c]; D[o + 1] = G[c + 1]; D[o + 2] = G[c + 2]; D[o + 3] = 236 * terre; continue; }
          // La glace a un bord franc, cassé, avec un liseré de neige ; contre la rive, la neige s'amasse.
          const bord = 0.985 + (f - 0.5) * 0.10, plein = 1 - doux(bord - 0.012, bord, d);
          if (plein <= 0) continue;
          const lisere = Math.max(doux(bord - 0.055, bord - 0.018, d) * 0.8, 1 - doux(0.50, 0.74, e)), k = 1 - lisere;
          D[o] = V[c] * k + G[c] * lisere; D[o + 1] = V[c + 1] * k + G[c + 1] * lisere; D[o + 2] = V[c + 2] * k + G[c + 2] * lisere; D[o + 3] = 247 * plein;
          this.eau = true;
        }
      }
      g.putImageData(im, 0, y0);
    }
    this.faites = a;
  }

  /** Les fentes : des lignes brisées qui partent de quelques points, et leurs branches ; seulement là où il y a de la glace. */
  fentes() {
    if (this.lignes) return this.lignes;
    const l = [], g = this.graine, demi = COTE / 2, px = this.cote / COTE;
    const court = (x, y, cap, pas, quand, n, s) => {
      const pts = [[x, y]];
      for (let i = 0; i < n; i++) {
        cap += (alea(s + i * 1.7) - 0.5) * 0.95; x += Math.cos(cap) * pas; y += Math.sin(cap) * pas;
        if (Math.hypot(x - demi, y - demi) * px > this.rayon || this.eauEn(this.x + (x - demi) * px, this.y + (y - demi) * px) < 0.6) break;
        pts.push([x, y]);
        if (n > 5 && alea(s + i * 5.3) > 0.62) court(x, y, cap + (alea(s + i) > 0.5 ? 1 : -1) * (0.6 + alea(s + i * 2.2) * 0.7), pas * 0.8, quand + 0.10 + i * 0.03, 4, s * 1.3 + i * 11);
      }
      if (pts.length > 1) l.push({ pts, quand, large: n > 5 ? 1 : 0.6 });
    };
    // Les départs : pris au hasard sur la glace, loin les uns des autres.
    const departs = [];
    for (let i = 0; i < 90 && departs.length < 9; i++) {
      const a = alea(g + i * 1.3) * TOUR, r = Math.sqrt(alea(g + i * 7.1)) * demi * 0.84, x = demi + Math.cos(a) * r, y = demi + Math.sin(a) * r;
      if (this.eauEn(this.x + (x - demi) * px, this.y + (y - demi) * px) > 0.8 && !departs.some(([u, v]) => Math.hypot(u - x, v - y) < 118)) departs.push([x, y]);
    }
    departs.forEach(([x, y], i) => { const cap = alea(g + i * 2.9) * TOUR; for (const c of [cap, cap + 1.7, cap + 3.1, cap + 4.6]) court(x, y, c + alea(c) * 0.5, 15 + 7 * alea(c + i), i * 0.055, 13, g + i * 53 + c); });
    return (this.lignes = l);
  }

  /** Met la toile à l'heure de ce gel : `z`, ou null quand il est fini (elle s'efface). `image` : le numéro de l'image en cours. */
  suivre(z, image, dt) {
    if (!z) { this.reste -= dt; return; }
    const { phase, montee, craquement } = etatDuGel(z), avance = montee * montee * (3 - 2 * montee), demi = COTE / 2;
    preparerLeGel(N);
    this.peindre(Math.max(6, Math.ceil((avance * 1.12 + 0.12) * demi / (COTE_GEL / 2)) - this.faites));
    const moment = phase === 'montee' ? avance : 1 + craquement;
    if (moment === this.moment && this.complet) return;
    if (phase !== 'prise' && image - this.peinte < 3 && this.moment >= 0) return;
    this.peinte = image; this.moment = moment; this.complet = this.faites >= demi; this.version++;
    const g = this.toile.getContext('2d');
    g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.clearRect(0, 0, COTE, COTE);
    if (phase === 'montee') {
      // Le front : des aiguilles, un voile d'abord, puis le givre plein.
      for (const [k, a] of [[1.10, 0.38], [0.98, 1]]) {
        const R = (demi / (COTE_GEL / 2)) * 1.12 * avance * k, n = this.pointes.length;
        g.save(); g.beginPath();
        this.pointes.forEach((p, i) => { const b = (i / n) * TOUR; g.lineTo(demi + Math.cos(b) * R * p, demi + Math.sin(b) * R * p); });
        g.closePath(); g.clip(); g.globalAlpha = a; g.drawImage(this.fini, 0, 0); g.restore();
      }
      return;
    }
    g.drawImage(this.fini, 0, 0);
    if (craquement <= 0 || !this.eau) return;
    for (const { pts, quand, large } of this.fentes()) {
      const u = clamp((craquement - quand) / 0.28, 0, 1), n = Math.ceil(u * (pts.length - 1)), w = large * (1.4 + 6.2 * Math.max(0, craquement - quand));
      if (u <= 0) continue;
      // (Large au départ, fine au bout, les deux lèvres jamais tout à fait parallèles.)
      const fente = (d, plus) => {
        const A = [], B = [];
        for (let i = 0; i <= n; i++) {
          const [x, y] = pts[i], [x0, y0] = pts[Math.max(0, i - 1)], [x1, y1] = pts[Math.min(n, i + 1)], L = Math.hypot(x1 - x0, y1 - y0) || 1, k = (w * (1 - i / (n + 0.6)) + plus) / 2, u0 = k * (0.7 + 0.6 * alea(x)), v0 = k * (0.7 + 0.6 * alea(y));
          A.push([x + d - (y1 - y0) / L * u0, y + d + (x1 - x0) / L * u0]); B.push([x + d + (y1 - y0) / L * v0, y + d - (x1 - x0) / L * v0]);
        }
        g.beginPath(); for (const [x, y] of A.concat(B.reverse())) g.lineTo(x, y); g.closePath(); g.fill();
      };
      g.fillStyle = 'rgba(248,253,255,.80)'; fente(0.9, 1.5);
      g.fillStyle = 'rgba(16,64,96,.94)'; fente(0, 0.5);
    }
  }

  /** Ce qui reste à voir : 1 tant que le gel tient, puis la glace s'enfonce et s'efface. */
  get force() { return clamp(this.reste / FONTE, 0, 1); }
}

/** La durée d'un gel, montée comprise, sert aussi au son et aux flocons. */
export const forceDuGel = (z) => Math.min(clamp(z.age / POUVOIRS.gel.montee, 0, 1), clamp((z.vie - z.age) / 1.2, 0, 1));
