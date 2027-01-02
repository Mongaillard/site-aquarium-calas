// abattage.js
// ---------------------------------------------------------------------------
// L'arbre qu'on abat. Les premiers coups de hache le font trembler ; dès les
// premières bûches (SEUIL) il tombe, et le reste se ramasse sur le tronc au
// sol : d'abord avec sa ramure, puis ébranché, puis à moitié débité. Quand il
// n'y a plus rien, la souche reste — on peut bâtir dessus.
//
// Rien ne change aux récoltes, aux chemins ni aux règles : la case reste au
// même gisement. La carte ne retient que le côté de la chute (`res.chute`, un
// rang de COTES) et les souches (`map.souches`) ; tout le reste — l'étape,
// l'angle, la durée de la chute — se déduit de la quantité restante et
// n'appartient qu'à l'image (js/render.js, js/vue360.js).
// ---------------------------------------------------------------------------

import { TILE } from './config.js';
import { cos, hypot, sin } from './calcul.js';

/** Ce qu'on a tiré d'un arbre quand il tombe : quatre ou cinq coups de hache. */
export const SEUIL = 3;
/**
 * Les sept côtés où il peut tomber, en degrés (0 : l'est, 90 : le nord de l'écran) — ceux des troncs de l'atelier (troncs.py).
 * Jamais plein nord : vu d'en haut, un arbre couché dans ce sens a l'air encore debout, posé sur sa souche.
 */
export const COTES = [0, 35, 145, 180, 215, 270, 325];

const VERS = COTES.map((d) => { const a = d * Math.PI / 180; return { x: cos(a), y: -sin(a) }; });
/** Le côté d'une chute, en vecteur de la carte (y vers le bas). */
export const versDe = (chute) => VERS[chute] || VERS[0];

/** Un arbre entamé jusque-là est-il à terre ? */
export const estAbattu = (res) => res.type === 'wood' && res.max - res.amount >= Math.min(SEUIL, res.max * 0.1) - 1e-9;

/** 0 : debout ; 1 : à terre avec sa ramure ; 2 : le tronc nu ; 3 : le tronc à moitié débité. */
export function etapeDe(res) {
  if (res.chute === undefined) return 0;
  const reste = res.max ? res.amount / res.max : 0;
  return reste > 0.8 ? 1 : reste > 0.4 ? 2 : 3;
}

/**
 * De quel côté tombe l'arbre de cette case. Le bûcheron (`qui`, en pixels de la carte ; facultatif) se retrouve à côté du
 * tronc, jamais dessous ; et l'arbre évite l'eau, les murs, puis ses voisins. À égalité, la case décide : toujours pareil.
 */
export function coteDeChute(map, tx, ty, qui = null) {
  let mieux = 0, note = Infinity;
  const vx = qui ? qui.x / TILE - tx - 0.5 : 0, vy = qui ? qui.y / TILE - ty - 0.5 : 0, loin = hypot(vx, vy);
  VERS.forEach((v, k) => {
    let n = (((tx * 73856093) ^ (ty * 19349663) ^ (k * 83492791)) >>> 0) % 97 / 97;
    for (const l of [0.95, 1.7, 2.35]) {
      const x = Math.floor(tx + 0.5 + v.x * l), y = Math.floor(ty + 0.5 + v.y * l);
      if (!map.inBounds(x, y)) { n += 6; continue; }
      const i = map.idx(x, y), autre = map.resources.get(i);
      if (autre && !autre.passable) n += autre.type === 'wood' ? 1.2 : 2.5;
      else if (map.blocked[i]) n += 6;
    }
    if (loin > 0.2) {
      const long = vx * v.x + vy * v.y, ecart = Math.abs(vx * v.y - vy * v.x);   // le bûcheron : le long du tronc, et à quelle distance de lui
      if (long > 0 && ecart < 0.42) n += 20;
      n += long > 0.35 ? (long - 0.35) * 9 : long < -0.3 ? (-0.3 - long) * 3.5 : 0;   // au pied du tronc : ni dans la ramure, ni dans son dos
    }
    if (n < note) { note = n; mieux = k; }
  });
  return mieux;
}

/** Où l'on donne de la hache : la souche tant que l'arbre est debout, puis le tronc, au plus près de soi. */
export function pointDeCoupe(res, x, y) {
  const cx = (res.tx + 0.5) * TILE, cy = (res.ty + 0.5) * TILE;
  if (res.chute === undefined) return { x: cx, y: cy };
  const v = versDe(res.chute), fin = etapeDe(res) === 3 ? 1.3 : 1.9;
  const l = Math.max(0.45, Math.min(fin, ((x - cx) * v.x + (y - cy) * v.y) / TILE)) * TILE;
  return { x: cx + v.x * l, y: cy + v.y * l };
}

// --- L'image de la chute ---------------------------------------------------

export const DUREE_CHUTE = 0.95;                 // secondes, jusqu'au choc
const COUCHE = 81 * Math.PI / 180;               // (sa ramure le porte : le fût reste un peu en l'air)

/** L'angle de l'arbre avec la verticale, `t` secondes après le dernier coup : il hésite, part, tombe, et rebondit à peine. */
export function angleDeChute(t) {
  if (!(t < DUREE_CHUTE + 0.5)) return COUCHE;
  if (t < DUREE_CHUTE) { const k = Math.max(0, t) / DUREE_CHUTE; return COUCHE * (0.04 * Math.sin(Math.min(1, k * 2.5) * Math.PI / 2) + 0.96 * k ** 3.2); }
  const k = (t - DUREE_CHUTE) / 0.5;
  return COUCHE - 0.055 * Math.sin(k * Math.PI) * (1 - k);
}

/** Le frisson d'un arbre debout, `t` secondes après un coup de hache (radians). */
export const frisson = (t) => (t >= 0 && t < 0.4 ? 0.016 * Math.sin(t * 42) * (1 - t / 0.4) ** 2 : 0);
