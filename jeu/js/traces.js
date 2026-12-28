// ---------------------------------------------------------------------------
// Les traces de pas : ce qu'une troupe laisse derrière elle dans le sable ou
// la neige, et la poussière qu'elle soulève. Présentation pure : rien n'entre
// dans la simulation, rien ne se sauvegarde.
//
// La marche des troupes est calée sur de vrais pas (assets/troupes) : à 27 %
// de sa foulée le pied droit est à plat sous le corps, à 77 % le gauche.
// L'empreinte tombe donc exactement sous le pied, à cet instant.
//
// Deux vues, les mêmes traces : la vue classique les dessine d'une petite
// planche en relief, calculée une fois (creuserLaPlanche) ; la vue à 360° les
// trace elle-même, à plat sur le sol (js/vue360-matieres.js, genre 5 à 7).
// ---------------------------------------------------------------------------

import { TAILLE_TROUPES as T } from './config.js';   // les pas sont à l'échelle de qui les fait

const PLACES = 900;                  // traces gardées ; la plus ancienne cède la place
const BOUFFEES = 90;
const PIED = 0, SABOT = 1, ORNIERE = 2, PATTE = 3;
const NAISSANCE = 0.12, FIN = 0.45;  // secondes pour se marquer ; dernière part de la vie, où le vent l'efface
const VUES = 32;                     // directions de la planche
/** Demi-longueur et demi-largeur au sol, en pixels monde. */
const TAILLES = [[4.6, 2.05], [2.7, 2.35], [4.2, 1.9], [6.2, 5.0]];
/** Où tombe chaque appui dans la foulée : [instant, en avant, à droite], en pixels monde. */
const A_PIED = [[0.27, 0, 2.5], [0.77, 0, -2.5]];
const A_CHEVAL = [[0.10, 13, 3.4], [0.35, -13, 3.0], [0.60, 13, -3.4], [0.85, -13, -3.0]];
const LOURDS = [[0.15, 12, 9], [0.40, -12, 9], [0.65, 12, -9], [0.90, -12, -9]];
const BETE = [[0.10, 6, 2.0], [0.35, -6, 1.8], [0.60, 6, -2.0], [0.85, -6, -1.8]];

/** Comment marche cette troupe : ses appuis, le genre d'empreinte, sa taille — ou null (un navire). */
function allure(u) {
  const d = u.def;
  if (d.naval) return null;
  if (d.class === 'siege') return { appuis: null, genre: ORNIERE, k: 1.15 * T, ecart: 11 * T, pas: 6.5 * T, poussiere: 1 };
  if (d.class === 'cavalry') return { appuis: A_CHEVAL, genre: SABOT, k: 1.1 * T, poussiere: 1.7 };
  if (d.class === 'monster') return { appuis: LOURDS, genre: PATTE, k: 1.1 * T, poussiere: 1.5 };
  if (d.class === 'animal') return { appuis: BETE, genre: SABOT, k: 0.62 * T, poussiere: 0 };
  return { appuis: A_PIED, genre: PIED, k: Math.max(0.85, Math.min(1.35, u.radius / 9)) * 1.1 * T, poussiere: 0.8 };
}

export class Traces {
  constructor() {
    this.x = new Float32Array(PLACES); this.y = new Float32Array(PLACES); this.angle = new Float32Array(PLACES);
    this.ne = new Float32Array(PLACES).fill(-1e9); this.duree = new Float32Array(PLACES); this.force = new Float32Array(PLACES); this.k = new Float32Array(PLACES);
    this.genre = new Uint8Array(PLACES); this.sol = new Array(PLACES).fill(null);
    this.suivante = 0; this.nombre = 0;
    this.bouffees = [];
  }

  marquer(x, y, angle, genre, k, sol, t) {
    const i = this.suivante;
    this.suivante = (i + 1) % PLACES; this.nombre = Math.min(PLACES, this.nombre + 1);
    this.x[i] = x; this.y[i] = y; this.angle[i] = angle; this.genre[i] = genre; this.k[i] = k * (sol.ampleur || 1); this.sol[i] = sol;
    this.ne[i] = t; this.duree[i] = sol.duree; this.force[i] = sol.force * (genre === ORNIERE ? 0.8 : 0.75 + 0.25 * Math.random());
  }

  /**
   * Une troupe à l'image : marque les pas qu'elle a faits depuis la précédente. `avant` et `apres` : la distance
   * parcourue ; `cycle` : celle d'une foulée complète ; `solEn(x, y)` : ce que le sol garde des pas là (climats.js), ou null.
   */
  suivre(u, avant, apres, cycle, avance, solEn, t) {
    if (!avance || !(apres > avant) || apres - avant > cycle) return;
    const a = u._allure || (u._allure = allure(u) || { rien: true });
    if (a.rien) return;
    const cap = u.facing, c = Math.cos(cap), s = Math.sin(cap), pied = u.y + u.radius * 0.45;
    const poser = (devant, droite) => {
      const x = u.x + c * devant - s * droite, y = pied + s * devant + c * droite, sol = solEn(x, y);
      if (sol) this.marquer(x, y, cap + (a.genre === PIED ? Math.sign(droite) * 0.12 + (Math.random() - 0.5) * 0.16 : 0), a.genre, a.k, sol, t);
      return sol;
    };
    let sol = null;
    if (a.appuis) {
      const p = avant / cycle, q = apres / cycle;
      for (const [quand, devant, droite] of a.appuis) if (Math.floor(q - quand) > Math.floor(p - quand)) sol = poser(devant * T, droite * a.k) || sol;
    } else if (Math.floor(apres / a.pas) > Math.floor(avant / a.pas)) { sol = poser(0, a.ecart); poser(0, -a.ecart); }
    if (sol && a.poussiere) this.souffler(u.x - c * 5, pied - s * 5 - 1, c, s, sol, a.poussiere, t);
  }

  /** La poussière d'un pas : une bouffée basse, qui traîne derrière et s'étale. */
  souffler(x, y, c, s, sol, k, t) {
    if (!sol.poussiere) return;
    if (this.bouffees.length >= BOUFFEES) this.bouffees.shift();
    this.bouffees.push({ x: x + (Math.random() - 0.5) * 6, y, vx: -c * 5 + 4, vy: -s * 4 - 2.5, ne: t, vie: 0.9 + Math.random() * 0.5, k, sol });
  }

  /** L'opacité d'une trace à l'instant t : 0, elle n'est plus. */
  opacite(i, t) {
    const age = t - this.ne[i], d = this.duree[i];
    if (!(age >= 0 && age < d)) return 0;
    return this.force[i] * Math.min(1, age / NAISSANCE) * Math.min(1, (1 - age / d) / FIN);
  }

  /** Chaque trace de ce rectangle monde, de la plus ancienne à la plus récente. */
  parcourir(x0, y0, x1, y1, t, voir) {
    for (let n = 0, i = (this.suivante - this.nombre + PLACES) % PLACES; n < this.nombre; n++, i = (i + 1) % PLACES) {
      if (this.x[i] < x0 || this.x[i] > x1 || this.y[i] < y0 || this.y[i] > y1) continue;
      const o = this.opacite(i, t);
      if (o > 0.02) voir(i, o);
    }
  }

  parcourirPoussiere(t, voir) {
    let reste = 0;
    for (const b of this.bouffees) {
      const q = (t - b.ne) / b.vie;
      if (!(q >= 0 && q < 1)) continue;
      this.bouffees[reste++] = b;
      voir(b, b.x + b.vx * q * b.vie, b.y + b.vy * q * b.vie, (2.5 + 6 * Math.sqrt(q)) * Math.sqrt(b.k), 0.30 * Math.min(1, b.k) * Math.min(1, q * 6) * (1 - q) ** 1.3);
    }
    this.bouffees.length = reste;
  }

  /** Vue classique : les empreintes au sol, puis la poussière, sous les troupes. */
  dessiner(ctx, vue, t) {
    this.parcourir(vue.left - 12, vue.top - 12, vue.right + 12, vue.bottom + 12, t, (i, o) => {
      const p = planche(this.sol[i]), g = this.genre[i], d = ((Math.round(this.angle[i] / (Math.PI * 2) * VUES) % VUES) + VUES) % VUES, k = this.k[i];
      if (!p) return;
      const l = p.cote / p.res * k, h = l * ECRASE;
      ctx.globalAlpha = o;
      ctx.drawImage(p.canvas, d * p.cote, g * p.cote, p.cote, p.cote, this.x[i] - l / 2, this.y[i] - h / 2, l, h);
    });
    this.parcourirPoussiere(t, (b, x, y, r, o) => {
      const p = planche(b.sol);
      if (!p) return;
      ctx.globalAlpha = o;
      ctx.drawImage(p.nuage, x - r, y - r * 0.72, r * 2, r * 1.44);
    });
    ctx.globalAlpha = 1;
  }
}

/** Le sol vu à 40° : ce qui y est couché s'aplatit (COUCHE, js/vue360.js). */
const ECRASE = 0.643;

// --- La planche des empreintes -----------------------------------------------

/** À quel point ce point du pied est dans l'empreinte : distance signée au bord, en pixels monde (négative : dedans). (x : vers l'avant) */
function bord(genre, x, y) {
  const [L, l] = TAILLES[genre], ellipse = (cx, cy, a, b) => (Math.hypot((x - cx) / a, (y - cy) / b) - 1) * Math.min(a, b);
  if (genre === PIED) return Math.min(ellipse(L * 0.36, 0, L * 0.64, l), ellipse(-L * 0.62, 0, L * 0.38, l * 0.84), Math.max(Math.abs(y) - l * 0.70, Math.abs(x + L * 0.12) - L * 0.6));
  if (genre === SABOT) return Math.max(ellipse(0, 0, L, l), -ellipse(-L * 0.75, 0, L * 0.75, l * 0.34));
  if (genre === ORNIERE) return Math.abs(y) - l * 0.62;   // sans bout : les tronçons se suivent (voir creuser)
  let d = ellipse(-L * 0.28, 0, L * 0.62, l * 0.66);
  for (const a of [-0.75, 0, 0.75]) d = Math.min(d, ellipse(L * 0.55 * Math.cos(a), L * 0.72 * Math.sin(a), L * 0.34, l * 0.22));
  return d;
}

const planches = new Map();
/** Les empreintes de ce sol, creusées et éclairées du même soleil que le reste : une colonne par direction, une ligne par genre. */
function planche(sol) {
  let p = planches.get(sol);
  if (p !== undefined) return p;
  p = null;
  if (typeof document !== 'undefined') {
    const res = 4, cote = 64, N = cote * VUES, c = document.createElement('canvas');
    c.width = N; c.height = cote * TAILLES.length;
    const g = c.getContext('2d');
    if (g) {
      const img = g.createImageData(c.width, c.height);
      for (let genre = 0; genre < TAILLES.length; genre++) for (let v = 0; v < VUES; v++) creuser(img, v * cote, genre * cote, cote, res, genre, v / VUES * Math.PI * 2, sol);
      g.putImageData(img, 0, 0);
      p = { canvas: c, cote, res, nuage: nuage(sol) };
    }
  }
  planches.set(sol, p);
  return p;
}

function creuser(img, X, Y, cote, res, genre, angle, sol) {
  const c = Math.cos(angle), s = Math.sin(angle), H = new Float32Array((cote + 2) * (cote + 2)), n = cote + 2;
  const fond = genre === PATTE ? 2.6 : 1.9, lisse = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
  for (let j = 0; j < n; j++) {
    for (let i = 0; i < n; i++) {
      const x = (i - n / 2 + 0.5) / res, y = (j - n / 2 + 0.5) / res, d = bord(genre, x * c + y * s, -x * s + y * c);
      // Le creux, et le bourrelet que le pied a repoussé tout autour.
      H[j * n + i] = -fond * (1 - lisse(-1.1, 0.25, d)) + 0.42 * Math.exp(-(((d - 0.85) / 0.60) ** 2));
    }
  }
  for (let j = 1; j <= cote; j++) {
    for (let i = 1; i <= cote; i++) {
      const k = j * n + i, gx = (H[k + 1] - H[k - 1]) * res / 2, gy = (H[k + n] - H[k - n]) * res / 2, m = 1 / Math.hypot(gx, gy, 1);
      // Le soleil vient de la gauche, un peu bas (studio.py).
      const lum = (-gx * -0.80 + -gy * 0.10 + 0.60) * m - 0.60, creux = Math.max(0, -H[k]) / fond;
      const a = lum < 0 ? Math.min(0.80, -lum * 0.70 + creux * 0.55) : 0, b = lum > 0 ? Math.min(0.55, lum * 0.95) : 0, sombre = lum < 0 ? a : creux * 0.52;
      const bout = genre === ORNIERE ? 1 - lisse(TAILLES[genre][0] * 0.55, TAILLES[genre][0] * 1.15, Math.abs(((i - n / 2 + 0.5) * c + (j - n / 2 + 0.5) * s) / res)) : 1;
      const o = ((Y + j - 1) * img.width + X + i - 1) * 4, [r, v, bl] = b > sombre ? sol.lumiere : sol.ombre;
      img.data[o] = r; img.data[o + 1] = v; img.data[o + 2] = bl; img.data[o + 3] = Math.min(0.92, Math.max(b, sombre) * (sol.creux || 1)) * bout * 255;
    }
  }
}

function nuage(sol) {
  const c = document.createElement('canvas'); c.width = c.height = 48;
  const g = c.getContext('2d');
  if (!g || !sol.poussiere) return c;
  const [r, v, b] = sol.poussiere;
  for (const [x, y, t, a] of [[24, 25, 23, 0.75], [16, 22, 13, 0.45], [32, 20, 12, 0.4]]) {
    const d = g.createRadialGradient(x, y, 0, x, y, t);
    d.addColorStop(0, `rgba(${r},${v},${b},${a})`); d.addColorStop(0.55, `rgba(${r},${v},${b},${a * 0.4})`); d.addColorStop(1, `rgba(${r},${v},${b},0)`);
    g.fillStyle = d; g.fillRect(0, 0, 48, 48);
  }
  return c;
}

/** Demi-axes au sol d'une empreinte, pour la vue à 360°. */
export const tailleDe = (genre) => TAILLES[genre];
