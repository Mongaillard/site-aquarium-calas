// La lumière du jour sur la carte : de grandes ombres de nuages, molles, qui
// glissent avec le vent, et entre elles un soleil doré de fin d'après-midi.
//
// Une seule petite toile (une quarantaine de points de large) est calculée à
// chaque image puis étirée sur tout l'écran : un seul dessin, sans mode de
// mélange, quel que soit le nombre de troupes. Le ciel est attaché à la CARTE,
// pas à l'écran : la caméra passe dessous, les nuages ne la suivent pas.
//
// Purement cosmétique : la simulation l'ignore, et la finesse « Légère » s'en
// passe (reglerFinesse, js/render.js).
import { bruitPeriodique } from './utils.js';

/**
 * Les réglages. `ombre` et `soleil` : couleur, puis opacité la plus forte.
 * Un voile couvre les couleurs autant qu'il les teinte : au-delà d'un cinquième,
 * l'ombre grise les toits et l'herbe ; au-delà d'un vingtième, l'or fait une brume.
 * L'ombre d'un nuage reste bien plus claire que le brouillard d'une case
 * explorée (55 %, BROUILLARD dans js/render.js) : on ne doit jamais prendre
 * l'une pour l'autre. `bord` : ce que l'ombre gagne dans les coins de l'écran.
 */
export const LUMIERE = {
  ombre: [4, 14, 46, 0.20],
  soleil: [255, 176, 40, 0.05],
  bord: 0.08,
  seuil: 0.02, fondu: 0.30,          // au-dessus du seuil commence le nuage ; sur `fondu`, il s'épaissit
  vent: [9, 3.5],                    // pixels monde par seconde, dans le sens où tombent les ombres
  colonnes: 40,
};

const N = 64, TEXEL = 44;            // le ciel : 64 × 64 points, un tous les 44 pixels monde (88 cases, puis il se répète)
const doux = (v) => { const t = v < 0 ? 0 : v > 1 ? 1 : v; return t * t * (3 - 2 * t); };

/** Le ciel : l'épaisseur du nuage (0 plein soleil, 1 cœur de nuage) sur N × N points, raccordée bord à bord. */
export function cielDuJour(n = N) {
  const bruit = bruitPeriodique(n, [{ cellules: 4, poids: 0.5 }, { cellules: 8, poids: 0.34 }, { cellules: 16, poids: 0.16 }], 41);
  const out = new Float32Array(n * n);
  for (let i = 0; i < out.length; i++) out[i] = doux((bruit[i] - LUMIERE.seuil) / LUMIERE.fondu);
  return out;
}

/** L'épaisseur du nuage au point (x, y) du monde, le vent soufflant depuis `t` secondes. */
export function nuageEn(ciel, x, y, t = 0, n = N) {
  const u = (x - LUMIERE.vent[0] * t) / TEXEL, v = (y - LUMIERE.vent[1] * t) / TEXEL;
  const i = Math.floor(u), j = Math.floor(v), fx = u - i, fy = v - j;
  const i0 = ((i % n) + n) % n, j0 = ((j % n) + n) % n, i1 = (i0 + 1) % n, j1 = (j0 + 1) % n;
  const haut = ciel[j0 * n + i0] * (1 - fx) + ciel[j0 * n + i1] * fx;
  const bas = ciel[j1 * n + i0] * (1 - fx) + ciel[j1 * n + i1] * fx;
  return haut * (1 - fy) + bas * fy;
}

/**
 * Remplit `p` (quatre octets par point, l × h) avec le voile de lumière de la
 * vue : `vue` est le rectangle du monde à l'écran { left, top, right, bottom }.
 * Sous un nuage, un voile bleu nuit ; au soleil, un voile d'or ; les coins de
 * l'écran, un peu plus sombres, ramènent l'œil au milieu.
 */
export function peindreLumiere(p, l, h, ciel, vue, t) {
  const [or, ov, ob, oa] = LUMIERE.ombre, [sr, sv, sb, sa] = LUMIERE.soleil;
  const pasX = (vue.right - vue.left) / l, pasY = (vue.bottom - vue.top) / h;
  for (let y = 0, o = 0; y < h; y++) {
    const my = vue.top + (y + 0.5) * pasY, ey = ((y + 0.5) / h) * 2 - 1;
    for (let x = 0; x < l; x++, o += 4) {
      const ex = ((x + 0.5) / l) * 2 - 1;
      const c = nuageEn(ciel, vue.left + (x + 0.5) * pasX, my, t);
      const coin = doux((ex * ex + ey * ey - 0.75) / 1.25) * LUMIERE.bord;
      const noir = c * oa + (1 - c * oa) * coin, or_ = (1 - c) * sa * (1 - coin);
      const a = noir + or_ * (1 - noir);   // l'or dessous, l'ombre par-dessus
      if (a <= 0) { p[o + 3] = 0; continue; }
      const k = noir / a, m = 1 - k;
      p[o] = or * k + sr * m; p[o + 1] = ov * k + sv * m; p[o + 2] = ob * k + sb * m; p[o + 3] = a * 255;
    }
  }
  return p;
}

/** Le voile, prêt à poser sur la toile du jeu. */
export class Lumiere {
  constructor(doc = document) {
    this.ciel = cielDuJour();
    this.toile = doc.createElement('canvas');
    this.ctx = null; this.image = null;
    // Un appareil réglé sur « moins d'animations » garde la lumière, sans le vent.
    this.fige = typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches;
  }

  /**
   * Pose la lumière sur la toile (l × h pixels) ; `vue` est le monde à l'écran, `t` l'horloge du jeu, `carte`
   * { w, h } la carte en pixels monde : au-delà de son bord, c'est la nuit, sans soleil ni nuage.
   */
  poser(ctx, l, h, vue, t, carte) {
    const L = LUMIERE.colonnes, H = Math.max(8, Math.min(120, Math.round((L * h) / Math.max(1, l))));
    if (!this.image || this.toile.height !== H) {
      this.toile.width = L; this.toile.height = H;
      this.ctx = this.toile.getContext('2d', { willReadFrequently: true });
      if (!this.ctx) return;   // mémoire graphique saturée : cette image se passe de lumière
      this.image = this.ctx.createImageData(L, H);
    }
    peindreLumiere(this.image.data, L, H, this.ciel, vue, this.fige ? 0 : t);
    this.ctx.putImageData(this.image, 0, 0);
    ctx.save();
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.globalAlpha = 1; ctx.imageSmoothingEnabled = true;
    // Un demi-point rogné de chaque côté : le lissage ne mélange pas le bord de la toile au vide.
    const ex = l / (vue.right - vue.left), ey = h / (vue.bottom - vue.top);
    const x0 = Math.max(0, Math.round(-vue.left * ex)), x1 = Math.min(l, Math.round((carte.w - vue.left) * ex));
    const y0 = Math.max(0, Math.round(-vue.top * ey)), y1 = Math.min(h, Math.round((carte.h - vue.top) * ey));
    const kx = (L - 1) / l, ky = (H - 1) / h;
    if (x1 > x0 && y1 > y0) ctx.drawImage(this.toile, 0.5 + x0 * kx, 0.5 + y0 * ky, (x1 - x0) * kx, (y1 - y0) * ky, x0, y0, x1 - x0, y1 - y0);
    ctx.restore();
  }
}
