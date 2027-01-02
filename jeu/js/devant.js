// devant.js — « passer derrière », dans la vue classique : ce qui est derrière un bâtiment ne se voit pas à travers.
//
// Une image de bâtiment déborde de son emprise : ses tours, ses angles et ses jardins empiètent sur les cases voisines.
// Classer le bâtiment d'un bloc, devant ou derrière, tombe donc faux pour qui longe ses flancs : la troupe se peignait sur la tour
// qui aurait dû la cacher. Chaque pixel de bâtiment sait ici où est son pied au sol — sa carte des hauteurs, tirée de son modèle 3D
// (atelier-blender/vue-360/hauteurs.py). On peint les bâtiments d'abord ; puis, après chaque troupe, chaque arbre, chaque rocher, on
// repasse par-dessus lui, là où il est, les pixels dont le pied est plus près de nous que le sien.
//
// Ces morceaux « de devant » sont découpés une fois et gardés : un par bâtiment et par tranche de PAS pixels, tant que BUDGET le permet.

import { HAUTEURS, PAS_HAUTEUR } from './hauteurs-planche.js';
import { chargerImage } from './chargement.js';
import { PORTS } from './sprites.js';

const PAS = 5;                    // pixels monde entre deux tranches
const MARGE = 3;                  // on n'est derrière un mur qu'à partir de là : le pied contre lui, on est devant
const RAS = 3;                    // ce qui dépasse le sol de moins que cela ne cache personne (dalles, graviers, herbe)
const MAILLE = 16;                // la grille grossière qui évite de regarder les bâtiments pour rien
const BUDGET = 14 * 1024 * 1024;  // octets de morceaux gardés

const planches = new Map();       // peuple -> { image } une fois là
const cartes = new Map();         // peuple:bâtiment -> { w, h, pieds, gros }
const morceaux = new Map();       // carte -> …, du plus ancien au plus récent
let poids = 0;

const peupleDe = (src) => src.match(/^assets\/(solariens|orques|mages|boreens|morts|samourais|ocelans)\//)?.[1] || 'atlantes';

function planche(peuple) {
  let p = planches.get(peuple);
  if (!p) {
    planches.set(peuple, p = { pixels: null });
    chargerImage(`assets/hauteurs-${peuple}.webp`, {
      prete: (image) => {
        const c = document.createElement('canvas'); c.width = image.naturalWidth; c.height = image.naturalHeight;
        const g = c.getContext('2d', { willReadFrequently: true });
        g.drawImage(image, 0, 0);
        const { data, width } = g.getImageData(0, 0, c.width, c.height), un = new Uint8Array(data.length / 4);
        for (let i = 0; i < un.length; i++) un[i] = data[i * 4];
        p.large = width; p.pixels = un; c.width = c.height = 0;
      },
    });
  }
  return p.pixels ? p : null;
}

/** Les pieds d'une carte, d'après ses hauteurs : la ligne où chaque pixel touche terre (0 : au ras du sol, il ne cache rien). */
export function piedsDe(hauteurs, large, [x0, y0, w, h]) {
  const pieds = new Uint16Array(w * h), gw = Math.ceil(w / MAILLE), gros = new Uint16Array(gw * Math.ceil(h / MAILLE));
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      const haut = hauteurs[(y0 + y) * large + x0 + x] * PAS_HAUTEUR;
      if (haut <= RAS) continue;
      const pied = pieds[y * w + x] = y + haut, g = (y / MAILLE | 0) * gw + (x / MAILLE | 0);
      if (pied > gros[g]) gros[g] = pied;
    }
  }
  return { w, h, pieds, gros, gw };
}

/** La carte de ce que montre ce bâtiment ({ sprite, u, chantier }, voir dessinBatiment), ou null tant qu'elle n'est pas là. */
export function carteDe(b, { sprite, u, chantier }) {
  const { def } = sprite, peuple = peupleDe(def.src);
  const nom = chantier ? `${b.type === 'farm' ? 'champ' : b.size >= 3 ? 'chantierGrand' : 'chantierPetit'}-${Math.round(u / def.cellW)}` : b.def.rive ? PORTS[b.cap] : b.type;
  const cle = `${peuple}:${nom}`;
  let c = cartes.get(cle);
  if (c) return c;
  const place = HAUTEURS[peuple]?.[nom], p = place && planche(peuple);
  if (!p) return null;
  cartes.set(cle, c = piedsDe(p.pixels, p.large, place));
  return c;
}

/**
 * La même carte, vue d'en haut, pour la vue à 360° : ce qui se dresse au-dessus de chaque quart de case autour du bâtiment.
 * { x, z, w, h, hauts } en cases de jeu, depuis son centre.
 */
export function reliefDe(carte, def) {
  if (carte.relief) return carte.relief;
  const { w, h, pieds } = carte, e = def.largeurMonde / def.cellW, ax = def.ancreX * e, ay = def.ancreY * e, D = 4, C = 32 / D;
  const SOL = Math.sin(40 * Math.PI / 180), MONTE = Math.cos(40 * Math.PI / 180);   // la caméra de l'atelier : ce que valent à l'écran un pas au sol et un pas en hauteur
  const x = -Math.ceil(ax / C), z = -Math.ceil(ay / SOL / C), W = Math.ceil((w - ax) / C) - x + 1, H = Math.ceil((h - ay) / SOL / C) - z + 1, hauts = new Float32Array(W * H);
  for (let j = 0, i = 0; j < h; j++) {
    for (let k = 0; k < w; k++, i++) {
      if (!pieds[i]) continue;
      const c = Math.floor((k - ax) / C) - x, l = Math.floor((pieds[i] - ay) / SOL / C) - z, haut = (pieds[i] - j) / MONTE / 32;
      if (c >= 0 && c < W && l >= 0 && l < H && haut > hauts[l * W + c]) hauts[l * W + c] = haut;
    }
  }
  return (carte.relief = { x: x / D, z: z / D, w: W, h: H, D, hauts });
}

/** Dans ce rectangle de la carte (pixels monde depuis son coin), quelque chose est-il plus près de nous que la ligne `seuil` ? */
export function cacheQuelqueChose(carte, x0, y0, x1, y1, seuil) {
  const { gw, gros } = carte, gh = gros.length / gw;
  const a = Math.max(0, x0 / MAILLE | 0), b = Math.min(gw - 1, x1 / MAILLE | 0), c = Math.max(0, y0 / MAILLE | 0), d = Math.min(gh - 1, y1 / MAILLE | 0);
  for (let y = c; y <= d; y++) for (let x = a; x <= b; x++) if (gros[y * gw + x] > seuil) return true;
  return false;
}

/** Tout ce qui, sur cette image, touche terre au-delà de la ligne `seuil` : { toile, x, y } en pixels d'image — ou null. */
function morceau(carte, source, u, def, seuil) {
  const cle = `${def.src}|${source.width}|${u}|${seuil}`, liste = morceaux.get(cle), deja = liste?.source === source ? liste : null;
  if (deja) { morceaux.delete(cle); morceaux.set(cle, deja); return deja.toile ? deja : null; }
  if (liste) { poids -= liste.poids; morceaux.delete(cle); }
  const { w, h, pieds } = carte;
  let x0 = w, y0 = h, x1 = -1, y1 = -1;
  for (let y = 0, i = 0; y < h; y++) for (let x = 0; x < w; x++, i++) if (pieds[i] > seuil) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
  const m = { source, toile: null, x: 0, y: 0, poids: 0 };
  if (x1 >= 0) {
    const l = x1 - x0 + 1, k = y1 - y0 + 1, masque = document.createElement('canvas'); masque.width = l; masque.height = k;
    const gm = masque.getContext('2d'), image = gm.createImageData(l, k);
    for (let y = 0; y < k; y++) for (let x = 0; x < l; x++) if (pieds[(y0 + y) * w + x0 + x] > seuil) image.data[(y * l + x) * 4 + 3] = 255;
    gm.putImageData(image, 0, 0);
    // (L'image a trois pixels par pixel monde ; le découpage tombe sur ses pixels entiers, pour se reposer exactement dessus.)
    const e = def.cellW / def.largeurMonde, X = Math.floor(x0 * e), Y = Math.floor(y0 * e), L = Math.min(def.cellW, Math.ceil((x1 + 1) * e)) - X, H = Math.min(def.cellH, Math.ceil((y1 + 1) * e)) - Y;
    const toile = document.createElement('canvas'); toile.width = L; toile.height = H;
    const g = toile.getContext('2d');
    g.drawImage(masque, x0 * e - X, y0 * e - Y, l * e, k * e);
    g.globalCompositeOperation = 'source-in';
    g.drawImage(source, u + X, Y, L, H, 0, 0, L, H);
    m.toile = toile; m.x = X; m.y = Y; m.poids = L * H * 4;
  }
  morceaux.set(cle, m); poids += m.poids;
  for (const [vieux, v] of morceaux) {
    if (poids <= BUDGET || v === m) break;
    morceaux.delete(vieux); poids -= v.poids; if (v.toile) v.toile.width = v.toile.height = 0;
  }
  return m.toile ? m : null;
}

/** Les bâtiments déjà peints de cette image, et ce qu'ils cachent. */
export class Devant {
  constructor() { this.batis = []; }

  vider() { this.batis.length = 0; }

  /** Ce bâtiment vient d'être peint, son image `source` posée sur ce cadre (pixels monde). */
  ajouter(carte, source, u, def, x, y, l) { this.batis.push({ carte, source, u, def, x, y, l }); }

  /** Repasse, dans ce rectangle, tout ce qui est devant quelque chose dont le pied est à la ligne `pied`. Rend vrai s'il y en avait. */
  repasser(ctx, x0, y0, x1, y1, pied) {
    let fait = false;
    for (const b of this.batis) {
      const { carte, def } = b;
      if (x1 <= b.x || x0 >= b.x + b.l || y1 <= b.y || y0 >= b.y + carte.h) continue;
      const seuil = Math.max(0, Math.ceil((pied + MARGE - b.y) / PAS) * PAS);
      if (seuil >= carte.h + 40 || !cacheQuelqueChose(carte, x0 - b.x, y0 - b.y, x1 - b.x, y1 - b.y, seuil)) continue;
      const m = morceau(carte, b.source, b.u, def, seuil);
      if (!m) continue;
      const e = def.cellW / b.l;
      const X0 = Math.max(m.x, Math.floor((x0 - b.x) * e)), Y0 = Math.max(m.y, Math.floor((y0 - b.y) * e)), X1 = Math.min(m.x + m.toile.width, Math.ceil((x1 - b.x) * e)), Y1 = Math.min(m.y + m.toile.height, Math.ceil((y1 - b.y) * e));
      if (X1 <= X0 || Y1 <= Y0) continue;
      ctx.drawImage(m.toile, X0 - m.x, Y0 - m.y, X1 - X0, Y1 - Y0, b.x + X0 / e, b.y + Y0 / e, (X1 - X0) / e, (Y1 - Y0) / e);
      fait = true;
    }
    return fait;
  }

  /** Ce point de l'écran (pixels monde) est-il caché, pour quelque chose dont le pied est à la ligne `pied` ? */
  cache(x, y, pied) {
    for (const { carte, x: bx, y: by } of this.batis) {
      const i = Math.floor(x - bx), j = Math.floor(y - by);
      if (i >= 0 && j >= 0 && i < carte.w && j < carte.h && carte.pieds[j * carte.w + i] > pied + MARGE - by) return true;
    }
    return false;
  }
}
