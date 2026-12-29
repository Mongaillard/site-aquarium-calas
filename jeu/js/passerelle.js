// ---------------------------------------------------------------------------
// La passerelle d'un navire à quai, vue : une planche de bois du plat-bord à la
// rive, et ceux qui la franchissent, à la hauteur où elle les porte. Les règles
// sont dans js/transport.js ; ici, rien que l'image, pour les deux vues.
// ---------------------------------------------------------------------------

import { TILE } from './config.js';

/** Sa demi-largeur, en pixels monde. */
export const DEMI_PASSERELLE = 7;
/** Une hauteur, à l'écran de la vue classique : la caméra est à 40° au-dessus de l'horizon. */
const DRESSE = 0.766;
/** Le pied d'une troupe est dessiné un peu au sud de sa place, celui d'un navire aussi. */
const PIED = 0.45;

/** Le haut du mât d'un navire, à l'écran, au-dessus de sa place : c'est là qu'on lit combien il porte. */
export const hautDuMat = (navire) => hauteurDuPont(navire) * 2.9 - navire.radius * PIED;
/** Le pont d'un navire au-dessus de l'eau, en pixels monde. */
export const hauteurDuPont = (navire) => (navire.def.transport ? navire.def.transport.pont : 0);

let bois;
/** Le dessus de la passerelle : des planches en travers sur deux longerons, des taquets pour les pieds. Peint une fois. */
export function plancheDeBois() {
  if (bois !== undefined) return bois;
  bois = null;
  const L = 256, l = 64, c = document.createElement('canvas');
  c.width = L; c.height = l;
  const g = c.getContext('2d');
  if (!g) return null;
  const alea = (i, k) => { const s = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return s - Math.floor(s); };
  const N = 16, pas = L / N;
  for (let i = 0; i < N; i++) {
    const v = 0.86 + 0.26 * alea(i, 1), t = [152 * v, 112 * v, 70 * v].map(Math.round);
    g.fillStyle = `rgb(${t})`; g.fillRect(i * pas, 0, pas, l);
    for (let k = 0; k < 5; k++) {   // le fil du bois, en travers
      g.fillStyle = `rgba(${alea(i, k + 9) < 0.5 ? '70,44,22' : '214,176,122'},${(0.10 + 0.16 * alea(i, k + 3)).toFixed(2)})`;
      g.fillRect(i * pas + 1 + alea(i, k + 20) * (pas - 3), 0, 1 + alea(i, k + 31), l);
    }
    g.fillStyle = 'rgba(38,22,10,0.72)'; g.fillRect(i * pas, 0, 1.6, l);
    g.fillStyle = 'rgba(236,204,152,0.35)'; g.fillRect(i * pas + 1.6, 0, 1.2, l);
    g.fillStyle = 'rgba(30,20,14,0.8)';
    for (const y of [11, l - 13]) g.fillRect(i * pas + pas / 2 - 1, y, 2.4, 2.4);   // les clous
    if (i % 3 === 1) {   // un taquet, et son ombre
      g.fillStyle = 'rgba(30,17,8,0.45)'; g.fillRect(i * pas + 6, 12, 5.5, l - 24);
      g.fillStyle = '#c39a63'; g.fillRect(i * pas + 3, 12, 5, l - 24);
      g.fillStyle = 'rgba(255,232,190,0.5)'; g.fillRect(i * pas + 3, 12, 1.4, l - 24);
    }
  }
  // Les longerons, sur les bords.
  for (const y of [0, l - 7]) {
    g.fillStyle = '#7d5830'; g.fillRect(0, y, L, 7);
    g.fillStyle = 'rgba(240,208,152,0.45)'; g.fillRect(0, y, L, 1.6);
    g.fillStyle = 'rgba(28,15,6,0.6)'; g.fillRect(0, y + 5.4, L, 1.6);
  }
  return (bois = c);
}

/** Les deux bouts de la passerelle à l'image de la vue classique : [rive x, y, bord x, y]. */
function boutsVus(navire) {
  const p = navire.passerelle;
  return [p.px, p.py + 4, p.hx, p.hy + navire.radius * PIED - hauteurDuPont(navire) * DRESSE];
}

/** Classée derrière le navire quand la rive est au nord, devant quand elle est au sud. */
export const rangDeLaPasserelle = (navire) => (navire.passerelle.py >= navire.y ? navire.y + 0.5 : Math.min(navire.passerelle.hy, navire.passerelle.py) - 14);

/** Le rang d'une troupe qui la franchit : par-dessus la planche, à son tour. */
export const rangSurLaPlanche = (u) => (u.passage.navire.passerelle ? Math.max(u.y, rangDeLaPasserelle(u.passage.navire) + 0.5 + u.passage.k * 0.1) : u.y);

/** Vue classique : son ombre sur l'eau, sa tranche, son dessus. */
export function dessinerPasserelle(ctx, navire) {
  const image = plancheDeBois(), p = navire.passerelle;
  if (!image || !p) return;
  const [x0, y0, x1, y1] = boutsVus(navire), l = Math.hypot(p.hx - p.px, p.hy - p.py) || 1;
  // (Sa largeur, en travers, dans le plan du sol : la carte se voit d'aplomb.)
  const nx = -(p.hy - p.py) / l * DEMI_PASSERELLE, ny = (p.hx - p.px) / l * DEMI_PASSERELLE * 0.8;
  const quad = (ax, ay, bx, by, dy) => { ctx.beginPath(); ctx.moveTo(ax - nx, ay - ny + dy); ctx.lineTo(bx - nx, by - ny + dy); ctx.lineTo(bx + nx, by + ny + dy); ctx.lineTo(ax + nx, ay + ny + dy); ctx.closePath(); };
  ctx.fillStyle = 'rgba(6,20,26,0.30)';
  quad(x0 + 2, y0 + 1, p.hx + 9, p.hy + navire.radius * PIED + 6, 0); ctx.fill();
  ctx.fillStyle = '#4a3018';
  quad(x0, y0, x1, y1, 2.4); ctx.fill();
  ctx.save();
  ctx.transform((x1 - x0) / image.width, (y1 - y0) / image.width, 2 * nx / image.height, 2 * ny / image.height, x0 - nx, y0 - ny);
  ctx.drawImage(image, 0, 0);
  ctx.restore();
}

/** De combien une troupe sur la passerelle se dessine à côté de sa place, en vue classique : { dx, dy }. */
export function porteeParLaPlanche(u) {
  const { navire, k } = u.passage, p = navire.passerelle;
  if (!p || !(k > 0)) return null;
  const [x0, y0, x1, y1] = boutsVus(navire);
  return { dx: x0 + (x1 - x0) * k - (p.px + (p.hx - p.px) * k), dy: y0 + (y1 - y0) * k - (p.py + (p.hy - p.py) * k) - u.radius * PIED };
}

/** Vue à 360° : la hauteur d'une troupe sur la passerelle, en cases. */
export const hauteurSurLaPlanche = (u) => (u.passage && u.passage.k > 0 && u.passage.navire.passerelle ? (u.passage.k * hauteurDuPont(u.passage.navire)) / TILE : 0);
