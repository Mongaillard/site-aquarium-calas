// ---------------------------------------------------------------------------
// La caméra de la vue à 360° : elle tourne autour du point que regarde la
// caméra du jeu, s'incline, et s'approche avec son zoom. Rien que du calcul —
// ni WebGL ni page : le doigt, les ordres et la mini-carte s'en servent, les
// tests aussi. Le dessin est dans vue360.js.
//
// La caméra du jeu (Camera, render.js) reste la seule à savoir où l'on est :
// `x`, `y` (le point du sol au milieu de l'écran) et `zoom`. Ici ne vivent que
// le tour (`az`), l'inclinaison (`el`) et la perspective qui en découle. Passer
// d'une vue à l'autre ne change donc pas d'endroit.
//
// Repère de la scène : 1 unité = 1 case (32 pixels monde) ; x vers l'est, y vers
// le haut, z vers le sud. `az` = 0 : on regarde vers le nord, comme en vue
// classique ; il croît quand la caméra passe à l'est.
// ---------------------------------------------------------------------------

import { TILE } from './config.js';
import { clamp } from './utils.js';

/** Inclinaisons permises, en radians : de presque à plat à presque d'aplomb. */
export const INCLINAISONS = [0.3, 1.45];
/** Celle où l'on arrive : assez basse pour voir les façades, assez haute pour jouer. */
export const INCLINAISON = 0.74;
const RAPIDITE = 16;          // par seconde : la vue rejoint ce que demandent les doigts
const RAPIDITE_BOUTON = 5;    // plus posé quand c'est un bouton ou l'entrée dans la vue

/** Le même angle, ramené au plus près de `pres`. */
export function auPlusPres(angle, pres) { return angle + Math.round((pres - angle) / (2 * Math.PI)) * 2 * Math.PI; }

export class Tour {
  constructor(camera) {
    this.camera = camera;
    this.az = 0; this.el = INCLINAISON;         // ce qui est montré
    this.versAz = 0; this.versEl = INCLINAISON; // ce vers quoi l'on va
    this.pose = false;                          // un mouvement posé (bouton) plutôt que les doigts
    this.enMouvement = false;
  }

  /** Champ vertical, en radians : un écran debout voit plus haut, il lui faut un angle plus ouvert. */
  get champ() { return (this.camera.viewWidth < this.camera.viewHeight ? 40 : 30) * Math.PI / 180; }

  /** La caméra du moment : sa place, ses trois axes, et l'échelle de la perspective. */
  repere() {
    const c = this.camera, K = c.viewHeight / 2 / Math.tan(this.champ / 2), d = K / (TILE * c.zoom);
    const sa = Math.sin(this.az), ca = Math.cos(this.az), se = Math.sin(this.el), ce = Math.cos(this.el);
    const x = c.x / TILE, z = c.y / TILE;
    return {
      K, d, x, z, px: x + sa * ce * d, py: se * d, pz: z + ca * ce * d,
      fx: -sa * ce, fy: -se, fz: -ca * ce,       // devant
      rx: ca, rz: -sa,                           // à droite (toujours à plat)
      ux: -sa * se, uy: ce, uz: -ca * se,        // en haut
      w: c.viewWidth / 2, h: c.viewHeight / 2,
    };
  }

  /**
   * Le point monde (x, y), à `haut` pixels monde au-dessus du sol, sur l'écran :
   * { x, y, k, z } — `k` : pixels d'écran par pixel monde à cette distance ;
   * `z` : la distance en cases, négative derrière la caméra.
   */
  versEcran(x, y, haut = 0, r = this.repere()) {
    const a = x / TILE - r.px, b = haut / TILE - r.py, c = y / TILE - r.pz;
    const z = a * r.fx + b * r.fy + c * r.fz, q = r.K / Math.max(0.01, z);
    return { x: r.w + (a * r.rx + c * r.rz) * q, y: r.h - (a * r.ux + b * r.uy + c * r.uz) * q, k: q / TILE, z };
  }

  /** Le rayon qui part de l'œil et passe par ce point d'écran (direction non réduite : `t` compte en profondeur). */
  rayon(sx, sy, r = this.repere()) {
    const a = (sx - r.w) / r.K, b = (r.h - sy) / r.K;
    return { px: r.px, py: r.py, pz: r.pz, dx: r.fx + a * r.rx + b * r.ux, dy: r.fy + b * r.uy, dz: r.fz + a * r.rz + b * r.uz };
  }

  /**
   * Le point du sol sous ce point d'écran, en pixels monde. Au-dessus de
   * l'horizon il n'y en a pas : on rend le plus lointain dans cette direction.
   */
  versMonde(sx, sy) {
    const r = this.repere(), q = this.rayon(sx, sy, r), loin = r.d * 5;
    const t = q.dy < -1e-4 ? Math.min(loin, -q.py / q.dy) : loin;
    return { x: (q.px + q.dx * t) * TILE, y: (q.pz + q.dz * t) * TILE };
  }

  /**
   * Comment un petit morceau de sol autour de (x, y) se pose à l'écran : les
   * six nombres d'un setTransform qui peint, en coordonnées monde, à plat.
   */
  auSol(x, y, r = this.repere()) {
    const o = this.versEcran(x, y, 0, r), e = 6, a = this.versEcran(x + e, y, 0, r), b = this.versEcran(x, y + e, 0, r);
    const ax = (a.x - o.x) / e, ay = (a.y - o.y) / e, bx = (b.x - o.x) / e, by = (b.y - o.y) / e;
    return { a: ax, b: ay, c: bx, d: by, e: o.x - ax * x - bx * y, f: o.y - ay * x - by * y, k: o.k, z: o.z };
  }

  /** Les quatre coins de l'écran au sol (haut gauche, haut droite, bas droite, bas gauche), sans partir à l'infini. */
  coins() {
    const c = this.camera, w = c.viewWidth, h = c.viewHeight, haut = this.horizon() + h * 0.06;
    return [[0, Math.max(0, haut)], [w, Math.max(0, haut)], [w, h], [0, h]].map(([x, y]) => this.versMonde(x, Math.min(h, y)));
  }

  /** La hauteur de l'horizon à l'écran (négative : au-dessus du bord). */
  horizon() { const r = this.repere(); return r.h - r.K * Math.tan(this.el); }

  // --- Les gestes ------------------------------------------------------------

  /** Le sol suit le doigt : le déplacement d'écran, ramené au sol par ce qu'on voit au milieu. */
  pousser(dx, dy) {
    const c = this.camera, k = 1 / c.zoom, a = -dx * k, b = (-dy * k) / Math.max(0.34, Math.sin(this.el));
    c.x += a * Math.cos(this.az) + b * Math.sin(this.az);
    c.y += -a * Math.sin(this.az) + b * Math.cos(this.az);
  }

  tourner(da, de = 0) {
    this.pose = false;
    this.versAz += da;
    this.versEl = clamp(this.versEl + de, INCLINAISONS[0], INCLINAISONS[1]);
  }

  /** Un mouvement posé jusqu'à cet angle (et cette inclinaison), par le plus court chemin. */
  aller(az, el = this.versEl) {
    this.pose = true;
    this.versAz = auPlusPres(az, this.az);
    this.versEl = clamp(el, INCLINAISONS[0], INCLINAISONS[1]);
  }

  /** Avance vers ce qui est demandé ; rend vrai tant que la vue bouge. */
  avancer(dt) { return (this.enMouvement = this.glisser(dt)); }

  glisser(dt) {
    const q = 1 - Math.exp(-dt * (this.pose ? RAPIDITE_BOUTON : RAPIDITE)), a = this.versAz - this.az, e = this.versEl - this.el;
    if (Math.abs(a) < 2e-4 && Math.abs(e) < 2e-4) {
      // Au repos, l'angle revient dans un seul tour : sans cela il grandirait toute la partie.
      this.az = this.versAz = auPlusPres(this.versAz, 0); this.el = this.versEl;
      return false;
    }
    this.az += a * q; this.el += e * q;
    return true;
  }

  // --- Sous le doigt ---------------------------------------------------------

  /**
   * Ce que montre l'écran sous le doigt : une troupe debout, un bâtiment, un
   * arbre — ou rien, et c'est alors le sol. Un corps dressé cache le sol qui
   * est derrière lui : le point du sol, seul, désignerait la case d'à côté.
   *
   * `troupes`, `murs`, `arbres` : ce qui se voit. Troupe et arbre :
   * { x, y, haut, large, quoi } (pixels monde) ; mur : { x0, y0, x1, y1, haut,
   * quoi }. Rend { x, y, quoi, genre }.
   */
  viser(sx, sy, { troupes = [], murs = [], arbres = [], doigt = 15 }) {
    const r = this.repere(), q = this.rayon(sx, sy, r);
    // Le bâtiment touché le premier par le rayon : sa boîte, emprise et hauteur.
    let mur = null, tMur = Infinity;
    for (const m of murs) {
      const t = traverse(q, m.x0 / TILE, m.x1 / TILE, 0, m.haut / TILE, m.y0 / TILE, m.y1 / TILE);
      if (t !== null && t < tMur) { tMur = t; mur = m; }
    }
    const debout = (liste, marge) => {
      let choisi = null, mieux = Infinity;
      for (const u of liste) {
        const p = this.versEcran(u.x, u.y, 0, r);
        if (p.z < 0.5) continue;
        const s = this.versEcran(u.x, u.y, u.haut, r), l = Math.max(u.large * p.k, marge);
        if (Math.abs(sx - p.x) > l * 2 + 60 && Math.abs(sx - s.x) > l * 2 + 60) continue;
        // Derrière un mur que le doigt touche : on ne le voit pas.
        if (p.z > tMur + 1.2) continue;
        const e = ecartAuSegment(sx, sy, p.x, p.y, s.x, s.y);
        if (e > l) continue;
        // Au plus près du doigt ; à égalité, celui de devant.
        const note = e / l + p.z * 0.004;
        if (note < mieux) { mieux = note; choisi = u; }
      }
      return choisi;
    };
    const troupe = debout(troupes, doigt);
    if (troupe) return { x: troupe.x, y: troupe.y, quoi: troupe.quoi, genre: 'troupe' };
    if (mur) return { x: (mur.x0 + mur.x1) / 2, y: (mur.y0 + mur.y1) / 2, quoi: mur.quoi, genre: 'mur' };
    const arbre = arbres.length ? debout(arbres, doigt * 0.6) : null;
    if (arbre) return { x: arbre.x, y: arbre.y, quoi: arbre.quoi, genre: 'arbre' };
    return { ...this.versMonde(sx, sy), quoi: null, genre: 'sol' };
  }
}

/** Où un rayon entre dans une boîte (profondeur), ou null. */
function traverse(q, x0, x1, y0, y1, z0, z1) {
  let entre = 0, sort = Infinity;
  for (const [o, d, a, b] of [[q.px, q.dx, x0, x1], [q.py, q.dy, y0, y1], [q.pz, q.dz, z0, z1]]) {
    if (Math.abs(d) < 1e-9) { if (o < a || o > b) return null; continue; }
    const t0 = (a - o) / d, t1 = (b - o) / d;
    entre = Math.max(entre, Math.min(t0, t1)); sort = Math.min(sort, Math.max(t0, t1));
  }
  return entre <= sort ? entre : null;
}

function ecartAuSegment(x, y, ax, ay, bx, by) {
  const dx = bx - ax, dy = by - ay, l = dx * dx + dy * dy;
  const t = l > 0 ? clamp(((x - ax) * dx + (y - ay) * dy) / l, 0, 1) : 0;
  return Math.hypot(x - ax - dx * t, y - ay - dy * t);
}
