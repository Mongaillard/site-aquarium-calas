// ---------------------------------------------------------------------------
// Ce qui vole (`vole`, js/config.js : le Serpent à plumes des Océlans), pour l'œil seulement : la hauteur à laquelle on le dessine.
//
// Il se pose sur l'herbe ; il monte avant d'arriver sur un arbre, un mur ou un toit, et redescend après. Son ombre et son
// anneau restent au sol : on sait toujours où il est. Les règles n'en savent rien : pour elles, il passe partout.
// ---------------------------------------------------------------------------

import { TILE } from './config.js';
import { BLOCK } from './map.js';

const MONTE = 3.4, DESCEND = 2.2;   // cases par seconde
/** Un point haut de tant de cases : de combien il monte à l'écran, dans la vue classique (penchée comme les images des bâtiments). */
export const LEVE = 0.82 * TILE;

/** Ce qu'il faut franchir à cet endroit, en cases. */
function obstacle(monde, x, y) {
  const { map } = monde, tx = Math.floor(x / TILE), ty = Math.floor(y / TILE);
  if (!map.inBounds(tx, ty)) return 0;
  const quoi = map.blocked[map.idx(tx, ty)];
  if (quoi & BLOCK.BUILDING) {
    const b = monde.buildings.find((e) => !e.dead && tx >= e.tx && tx < e.tx + e.size && ty >= e.ty && ty < e.ty + e.size);
    return b && b.complete ? Math.max(3.1, b.size * 1.05 + 0.5) : 1.6;
  }
  return quoi ? 2.3 : 0;
}

/** La hauteur où dessiner cette troupe, en cases, à cette heure de l'horloge du rendu. Zéro pour qui ne vole pas. */
export function altitudeDe(u, monde, horloge) {
  if (!u.def.vole) return 0;
  const v = u._vol || (u._vol = { h: 0, t: horloge, vise: 0, vu: null }), dt = horloge - v.t;
  if (dt === 0) return v.h;
  if (v.vu !== monde.time) {
    // Sous lui, et devant : il s'élève avant d'y être.
    const enChemin = u.path && u.path.length, c = Math.cos(u.facing) * TILE, s = Math.sin(u.facing) * TILE;
    v.vu = monde.time; v.vise = 0;
    for (const d of enChemin ? [-0.7, 0, 0.8, 1.6, 2.4] : [0]) v.vise = Math.max(v.vise, obstacle(monde, u.x + c * d, u.y + s * d));
  }
  v.t = horloge;
  const pas = Math.min(0.1, Math.max(0, dt));
  v.h = !(dt > 0 && dt < 0.5) ? v.vise : v.h < v.vise ? Math.min(v.vise, v.h + MONTE * pas) : Math.max(v.vise, v.h - DESCEND * pas);
  return v.h;
}
