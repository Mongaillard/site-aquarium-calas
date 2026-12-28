// arbres-dessin.js
// ---------------------------------------------------------------------------
// Le dessin d'un arbre qu'on abat (js/abattage.js), dans la vue classique ; et,
// pour les deux vues, la chute elle-même : quand elle a commencé, où elle en
// est, la poussière et le bruit du choc.
//
// Debout, l'arbre est son image de l'atelier ; il bascule autour de son pied,
// sans son ombre peinte — elle resterait accrochée à lui — et une ombre douce
// le suit au sol. Ensuite, le tronc et la souche ont leurs propres images,
// un tronc par écorce et par côté (assets/troncs.webp ; où est chacun :
// troncs-planche.js, écrit par atelier-blender/scripts/monte_troncs.py).
// ---------------------------------------------------------------------------

import { TILE } from './config.js';
import { spriteDe } from './sprites.js';
import { nomDeLArbre, POUDRE_DE_NEIGE, POUSSIERE_DE_TERRE } from './climats.js';
import { COTES, DUREE_CHUTE, angleDeChute, etapeDe, frisson, versDe } from './abattage.js';
import { TRONCS } from './troncs-planche.js';

/** De quel tronc est fait l'arbre d'une espèce (js/climats.js) : son écorce, son épaisseur, sa neige. */
const FUTS = {
  cypres: 'resineux', sapin: 'resineux', parasol: 'resineux', olivier: 'feuillu', saule: 'feuillu', chene: 'feuillu',
  cocotier: 'palme', palmier: 'palme', bananier: 'palme', flamboyant: 'gris', dattier: 'palme', acacia: 'feuillu', mort: 'mort',
  epicea: 'resineux', meleze: 'resineux', bouleau: 'bouleau', 'sapin-neige': 'neige', 'epicea-neige': 'neige', 'mort-neige': 'neige',
};
export const futDe = (nom) => FUTS[nom.replace(/-\d$/, '')] || 'feuillu';
/** Un arbre en flèche couché plein sud a l'air planté la tête en bas : celui-là se dessine de biais, d'un côté ou de l'autre. */
const FLECHES = /^(cypres|sapin|epicea|meleze)/, PLEIN_SUD = COTES.indexOf(270), BIAIS = [COTES.indexOf(215), COTES.indexOf(325)];
export const coteDessine = (rendu, res) => (res.chute === PLEIN_SUD && FLECHES.test(nomDe(rendu, res)) ? BIAIS[(res.tx + res.ty) & 1] : res.chute);
const FEUILLAGE = { palme: '#7d9a2c', bouleau: '#c9a13a', neige: '#eef3f8', mort: '#8d7f6b' };

const MUE = 0.7;              // secondes pour qu'un arbre à terre perde sa ramure, un tronc sa moitié
const SIN = Math.sin(40 * Math.PI / 180), COS = Math.cos(40 * Math.PI / 180);   // la caméra de l'atelier

/** L'arbre de cette case : son nom (celui de son modèle en vue à 360°). */
export const nomDe = (rendu, res) => nomDeLArbre(rendu.paysage.arbres, rendu.arbreDe(res.ty * rendu.world.map.w + res.tx));

/** Une fois par image, quelle que soit la vue : ce que la partie vient d'abattre ou de débiter (`map.coupes`). */
export function suivreLesArbres(rendu) {
  const { map } = rendu.world, t = rendu.horloge;
  if (map.coupes.length) {
    for (const res of map.coupes) {
      const etape = etapeDe(res);
      rendu.arbresEnChute.set(res, { t0: t, etape, choc: etape !== 1 });
      if (etape === 1 && enVue(rendu, res) && rendu.surGeste) rendu.surGeste('craque');
    }
    map.coupes.length = 0;
    rendu.arbresVersion++;
  }
  for (const [res, v] of rendu.arbresEnChute) {
    if (!v.choc && t - v.t0 >= DUREE_CHUTE) { v.choc = true; if (enVue(rendu, res)) choc(rendu, res); }
    if (t - v.t0 > DUREE_CHUTE + 0.8) { rendu.arbresEnChute.delete(res); rendu.arbresVersion++; }
  }
}

/** Le joueur a-t-il cet arbre sous les yeux, en ce moment ? */
function enVue(rendu, res) {
  const v = rendu.visibleTileRange();
  if (res.tx < v.x0 - 1 || res.tx > v.x1 + 1 || res.ty < v.y0 - 1 || res.ty > v.y1 + 2) return false;
  return rendu.world.isVisible((res.tx + 0.5) * TILE, (res.ty + 0.5) * TILE);
}

/** La ramure touche terre : de la poussière, quelques feuilles, et le bruit. */
function choc(rendu, res) {
  const v = versDe(coteDessine(rendu, res)), x = (res.tx + 0.5) * TILE, y = (res.ty + 0.6) * TILE, fut = futDe(nomDe(rendu, res));
  const sol = fut === 'neige' ? POUDRE_DE_NEIGE : POUSSIERE_DE_TERRE;
  for (const [l, e, k] of [[34, -9, 3], [48, 11, 4.5], [64, -14, 5.5], [70, 15, 5], [88, 0, 4]]) rendu.traces.souffler(x + v.x * l - v.y * e, y + v.y * l + v.x * e * 0.7, -v.x * 0.7 + v.y * e * 0.05, -v.y * 0.7 - v.x * e * 0.05, sol, k, rendu.horloge);
  rendu.semerParticules(x + v.x * 66, y + v.y * 60 - 8, 12, { color: FEUILLAGE[fut] || '#4f7a35', speed: 44, life: 0.8, size: 1.8, gravity: 70 });
  if (rendu.surGeste) rendu.surGeste('tombe');
}

/** Où en est l'arbre : son étape, son angle avec la verticale, et de 0 à 1 le passage de l'étape d'avant à celle-ci. */
export function etatDe(rendu, res) {
  const etape = etapeDe(res), v = rendu.arbresEnChute.get(res), t = v ? rendu.horloge - v.t0 : Infinity;
  return { etape, angle: etape ? angleDeChute(v && v.etape === 1 ? t : Infinity) : 0, mue: v && v.etape === etape && etape > 1 ? Math.min(1, t / MUE) : 1 };
}

/** Jusqu'où remonte ce qui est couché, en pixels du monde : un arbre à terre se classe au plus loin de son tronc, et l'on passe devant. */
export function rangDeLArbre(res) {
  if (res.chute === undefined) return 0;
  return Math.min(0, versDe(res.chute).y) * (etapeDe(res) === 3 ? 38 : 62);
}

/** L'image d'un arbre, séparée de l'ombre qui y est peinte : { nu, ombre, x, y (le coin dans la case), rayon, haut }. */
function sansSonOmbre(sprite, colonne) {
  const cache = sprite.nus || (sprite.nus = new Map());
  if (cache.has(colonne)) return cache.get(colonne);
  const { cellW, cadres, cellH, ancreY } = sprite.def, [cx, cy, w, h] = cadres ? cadres[colonne] : [0, 0, cellW, cellH];
  let r = null;
  try {
    const toile = () => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; }, nu = toile(), ombre = toile();
    const a = nu.getContext('2d', { willReadFrequently: true }), b = ombre.getContext('2d');
    a.drawImage(sprite.variantes.bleu, colonne * cellW + cx, cy, w, h, 0, 0, w, h);
    const I = a.getImageData(0, 0, w, h), O = b.createImageData(w, h), p = I.data, q = O.data;
    let g = w, d = 0;
    for (let i = 0; i < p.length; i += 4) {
      if (p[i + 3] < 176 && p[i] < 70 && p[i + 1] < 70 && p[i + 2] < 70) { q[i] = p[i]; q[i + 1] = p[i + 1]; q[i + 2] = p[i + 2]; q[i + 3] = p[i + 3]; p[i + 3] = 0; }
      else if (p[i + 3] > 200) { const x = (i >> 2) % w; if (x < g) g = x; if (x > d) d = x; }
    }
    a.putImageData(I, 0, 0); b.putImageData(O, 0, 0);
    r = { nu, ombre, x: cx, y: cy, rayon: Math.max(8, (d - g) / 2), haut: ancreY - cy };
  } catch { /* image illisible : l'arbre tombera avec son ombre */ }
  cache.set(colonne, r);
  return r;
}

/** Une pièce de la planche des troncs, son repère au milieu de la souche. */
function piece(rendu, planche, nom, x, y, e, alpha = 1) {
  const p = TRONCS[nom];
  if (!p || alpha <= 0) return;
  const ctx = rendu.ctx, avant = ctx.globalAlpha;
  if (alpha < 1) ctx.globalAlpha = avant * alpha;
  ctx.drawImage(planche, p[0], p[1], p[2], p[3], x - p[4] * e, y - p[5] * e, p[2] * e, p[3] * e);
  if (alpha < 1) ctx.globalAlpha = avant;
}
const planche = () => { const s = spriteDe('troncs'); return s ? s.variantes.bleu : null; };

/** La souche d'un arbre dont il ne reste rien. */
export function dessinerSouche(rendu, res) {
  const s = planche();
  if (!s) return;
  const { x, y, e } = placeDuPied(res);
  piece(rendu, s, `${futDe(nomDe(rendu, res))}-souche`, x, y, e);
}

/** Le pied d'un arbre dans sa case, et la taille des images de l'atelier (deux pixels par pixel du monde) : pareil debout et couché. */
export function placeDuPied(res) {
  const jitter = 0.92 + 0.16 * ((res.variant * 37) % 8) / 7;
  return { x: (res.tx + 0.5) * TILE + (((res.variant * 53) % 16) / 7.5 - 1) * 6, y: (res.ty + 0.78) * TILE + (((res.variant * 29) % 16) / 7.5 - 1) * 3.6, e: 0.5 * jitter };
}

/** L'arbre, debout ou à terre. `sprite` : la planche des arbres du climat ; `colonne` : le sien. */
export function dessinerArbre(rendu, res, sprite, colonne) {
  const { ctx } = rendu, { cellW, cellH, ancreX, ancreY, cadres } = sprite.def, { x, y, e } = placeDuPied(res), { etape, angle, mue } = etatDe(rendu, res);
  const [cx, cy, cw, ch] = cadres ? cadres[colonne] : [0, 0, cellW, cellH], entier = () => ctx.drawImage(sprite.variantes.bleu, colonne * cellW + cx, cy, cw, ch, (cx - ancreX) * e, (cy - ancreY) * e, cw * e, ch * e);
  if (!etape) {
    const tremble = res.coup === undefined ? 0 : frisson(rendu.horloge - res.coup);
    if (!tremble) { ctx.drawImage(sprite.variantes.bleu, colonne * cellW + cx, cy, cw, ch, x + (cx - ancreX) * e, y + (cy - ancreY) * e, cw * e, ch * e); return; }
    ctx.save(); ctx.translate(x, y); ctx.rotate(tremble); entier(); ctx.restore();
    return;
  }
  const s = planche(), fut = futDe(nomDe(rendu, res)), cote = coteDessine(rendu, res), deg = COTES[cote] ?? 0, v = versDe(cote), versNous = v.y > 0;
  const souche = () => s && piece(rendu, s, `${fut}-souche`, x, y, e);
  if (versNous) souche();
  if (s && etape > 1) {
    if (etape === 3 && mue < 1) piece(rendu, s, `${fut}-long-${deg}`, x, y, e, 1 - mue);
    piece(rendu, s, `${fut}-${etape === 3 ? 'court' : 'long'}-${deg}`, x, y, e, etape === 3 ? mue : 1);
  }
  const ramure = etape === 1 ? 1 : etape === 2 ? 1 - mue : 0;
  if (ramure > 0) {
    // La pointe de l'arbre, dans l'image : elle part d'en haut, et finit du côté de sa chute (la caméra regarde de 40° au-dessus de l'horizon).
    const px = Math.sin(angle) * v.x, py = Math.sin(angle) * v.y * SIN - Math.cos(angle) * COS, long = Math.hypot(px, py) / COS, n = sansSonOmbre(sprite, colonne), avant = ctx.globalAlpha;
    if (n) {
      const k = Math.min(1, angle / 1.35), r = n.rayon * e, l = n.haut * e / COS * 0.6 * Math.sin(angle);
      if (k < 1) { ctx.globalAlpha = avant * ramure * (1 - k); ctx.drawImage(n.ombre, x + (n.x - ancreX) * e, y + (n.y - ancreY) * e, n.ombre.width * e, n.ombre.height * e); }
      const o = rendu.imageOmbre();
      if (o) { ctx.globalAlpha = avant * ramure * k * 0.95; ctx.drawImage(o, x + v.x * l + r * 0.3 - r * 1.35, y + v.y * SIN * l - r * 0.72, r * 2.7, r * 1.6); }
    }
    ctx.globalAlpha = avant * ramure;
    ctx.save(); ctx.translate(x, y); ctx.rotate(Math.atan2(px, -py)); ctx.scale(1, 1 + (long - 1) * 0.4);
    if (n) ctx.drawImage(n.nu, (n.x - ancreX) * e, (n.y - ancreY) * e, n.nu.width * e, n.nu.height * e); else entier();
    ctx.restore();
    ctx.globalAlpha = avant;
  }
  if (!versNous) souche();
}
