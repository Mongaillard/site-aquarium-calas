// ---------------------------------------------------------------------------
// La mer : ce que les navires voient de la carte, les bancs de poissons, et les
// rives où un port peut se poser.
//
// Une carte marine est la carte de la partie vue par un navire : mêmes cases,
// mêmes méthodes (canStand, floodSize, findOpenTile…), mais c'est la terre qui
// bloque et l'eau qui porte. Elle se déduit de la carte et des ports posés :
// rien à sauvegarder que les poissons pêchés.
//   carte.mer   : toute l'eau — les bateaux de pêche ;
//   carte.large : l'eau à une case au moins de la terre — les navires de guerre,
//                 trop longs pour raser une rive ou passer un chenal étroit ;
//   carte.haute : à deux cases au moins — le grand navire.
// Et, sur le même principe, carte.ciel : rien n'y bloque — ce que voit une troupe qui vole (`vole`, js/config.js).
// ---------------------------------------------------------------------------

import { TERRAIN, BLOCK } from './map.js';
import { RELIEFS, TILE } from './config.js';
import { RNG } from './utils.js';
import { varianteDeCase } from './carte-dessinee.js';
import { carre, hypot } from './calcul.js';

/** Un plan d'eau plus petit n'est qu'une mare : ni poissons, ni port. */
export const EAU_MINIMALE = 60;
/** Nourriture d'un banc de poissons. */
export const BANC = 450;
/** Les huit façons de tourner un port vers l'eau : est, sud-est, sud… nord-est (PORTS, js/sprites.js, dans le même ordre). */
export const CAPS = [[1, 0], [1, 1], [0, 1], [-1, 1], [-1, 0], [-1, -1], [0, -1], [1, -1]];
const VOISINES = [[1, 0], [0, 1], [-1, 0], [0, -1]];

const cotePort = 3;
export const bancDe = (tx, ty, variant) => ({ type: 'food', amount: BANC, max: BANC, tx, ty, variant, banc: true, passable: true });

function carteMarine(carte, poissons) {
  const m = Object.create(carte);
  m.blocked = new Uint8Array(carte.w * carte.h);
  m.resources = poissons;
  return m;
}

/** Dresse les deux cartes marines d'une carte terminée, et y sème ses poissons. */
export function dresserLaMer(carte) {
  const poissons = new Map();
  carte.mer = carteMarine(carte, poissons);
  carte.large = carteMarine(carte, poissons);
  carte.haute = carteMarine(carte, poissons);
  carte.ciel = Object.create(carte);
  carte.ciel.blocked = new Uint8Array(carte.w * carte.h);
  carte.mer.removed = carte.large.removed = carte.haute.removed = new Set();   // les bancs pêchés jusqu'au dernier
  releverLaMer(carte);
  numeroterLesEaux(carte);
  semerLesPoissons(carte);
}

/**
 * Le plan d'eau d'un point (son numéro, du plus grand au plus petit ; -1 à
 * terre) : deux navires, ou un navire et un port, se rejoignent-ils ? Relevé
 * une fois, sans les ports : ils ne coupent jamais une mer en deux.
 */
function numeroterLesEaux(carte) {
  const numero = new Int16Array(carte.w * carte.h).fill(-1), plans = plansDEau(carte);
  plans.forEach((plan, k) => { for (const i of plan) numero[i] = k; });
  carte.planDe = (x, y) => {
    const tx = Math.floor(x / TILE), ty = Math.floor(y / TILE);
    return carte.inBounds(tx, ty) ? numero[ty * carte.w + tx] : -1;
  };
  /** Le plus grand plan d'eau que touche l'emprise d'un port posé là, et sa taille. */
  carte.planDuPort = (tx, ty) => {
    let choix = -1;
    for (let y = ty - 1; y <= ty + cotePort; y++) {
      for (let x = tx - 1; x <= tx + cotePort; x++) {
        const k = carte.inBounds(x, y) ? numero[y * carte.w + x] : -1;
        if (k >= 0 && (choix < 0 || k < choix)) choix = k;
      }
    }
    return choix;
  };
  carte.tailleDuPlan = (tx, ty) => { const k = carte.planDuPort(tx, ty); return k < 0 ? 0 : plans[k].length; };
}

/** Refait les cartes marines dans ce rectangle (toute la carte, par défaut) : après la pose ou la perte d'un port, ou quand la glace prend ou fond. */
export function releverLaMer(carte, x0 = 0, y0 = 0, x1 = carte.w - 1, y1 = carte.h - 1) {
  const { w, h, terrain, blocked, mer, large, haute, glace } = carte;
  const porte = (x, y) => x < 0 || y < 0 || x >= w || y >= h || (terrain[y * w + x] === TERRAIN.WATER && !(blocked[y * w + x] & BLOCK.BUILDING));
  for (let y = Math.max(0, y0); y <= Math.min(h - 1, y1); y++) {
    for (let x = Math.max(0, x0); x <= Math.min(w - 1, x1); x++) {
      const i = y * w + x;
      mer.blocked[i] = porte(x, y) ? 0 : BLOCK.TERRAIN;
      const degage = (k) => {
        for (let dy = -k; dy <= k; dy++) for (let dx = -k; dx <= k; dx++) if (!porte(x + dx, y + dy)) return false;
        return true;
      };
      large.blocked[i] = !mer.blocked[i] && degage(1) ? 0 : BLOCK.TERRAIN;
      haute.blocked[i] = !large.blocked[i] && degage(2) ? 0 : BLOCK.TERRAIN;
      // (La glace ferme ses cases, sans tenir les navires à distance comme le fait une rive.)
      if (glace && glace[i]) { mer.blocked[i] |= BLOCK.GLACE; large.blocked[i] |= BLOCK.GLACE; haute.blocked[i] |= BLOCK.GLACE; }
    }
  }
}

/** Les plans d'eau navigables, du plus grand au plus petit : chacun, la liste de ses cases. */
export function plansDEau(carte) {
  const { w, h } = carte, libre = carte.mer.blocked, vus = new Uint8Array(w * h), plans = [];
  for (let d = 0; d < w * h; d++) {
    if (libre[d] || vus[d]) continue;
    const file = [d];
    vus[d] = 1;
    for (let t = 0; t < file.length; t++) {
      const x = file[t] % w, y = (file[t] / w) | 0;
      for (const [dx, dy] of VOISINES) {
        const nx = x + dx, ny = y + dy, n = ny * w + nx;
        if (nx < 0 || ny < 0 || nx >= w || ny >= h || vus[n] || libre[n]) continue;
        vus[n] = 1; file.push(n);
      }
    }
    plans.push(file);
  }
  return plans.sort((a, b) => b.length - a.length || a[0] - b[0]);
}

/**
 * Les bancs de poissons. Un tirage à part, dérivé de la graine : le reste de la
 * carte ne bouge pas d'une case, et une partie reprise retrouve les siens au
 * même endroit. Deux bancs d'abord à portée de chaque camp qui a une eau près
 * de chez lui, puis le reste au hasard, toujours en eau dégagée.
 */
function semerLesPoissons(carte) {
  // (Une carte dessinée : les poissons sont où le joueur les a mis.)
  if (carte.dessin) {
    for (const i of carte.dessin.listes.poissons) carte.mer.resources.set(i, bancDe(i % carte.w, (i / carte.w) | 0, varianteDeCase(i, carte.seed, 3)));
    return;
  }
  const rng = new RNG((carte.seed || 1) ^ 0x5ea15ea);
  const { w } = carte, { mer, large } = carte;
  const ecart = (i, x, y) => Math.max(Math.abs((i % w) - x), Math.abs(((i / w) | 0) - y));
  const poser = (i) => {
    for (const j of mer.resources.keys()) if (ecart(j, i % w, (i / w) | 0) < 5) return false;
    mer.resources.set(i, bancDe(i % w, (i / w) | 0, rng.int(0, 255)));
    return true;
  };
  const presDuCamp = carte.relief === 'iles' ? 5 : 2;
  const plans = plansDEau(carte).filter((p) => p.length >= EAU_MINIMALE);
  for (const plan of plans) {
    const ouvertes = plan.filter((i) => !large.blocked[i] && i % w > 0 && i % w < w - 1 && i >= w && i < w * (carte.h - 1));
    if (ouvertes.length === 0) continue;
    const [parBanc, auPlus] = RELIEFS[carte.relief].poissons;
    let voulus = Math.max(1, Math.min(auPlus, Math.round(plan.length / parBanc)));
    for (const p of carte.startPositions) {
      const proches = ouvertes.map((i) => [hypot((i % w) - p.tx, ((i / w) | 0) - p.ty), i]).sort((a, b) => a[0] - b[0] || a[1] - b[1]);
      if (proches[0][0] > 32) continue;
      let poses = 0;
      for (let k = 0; k < 40 && poses < presDuCamp; k++) {
        const choix = proches[Math.min(proches.length - 1, rng.int(4, 60))][1];
        if (poser(choix)) { poses++; voulus--; }
      }
    }
    for (let k = 0; k < voulus * 12 && voulus > 0; k++) if (poser(ouvertes[rng.int(0, ouvertes.length - 1)])) voulus--;
  }
}

/** Le banc de poissons sous le doigt, ou le plus proche à `rayon` cases (poissons qui tournent : la cible est large). */
export function bancPres(carte, tx, ty, rayon = 1) {
  let choix = null, plusPres = Infinity;
  for (let y = ty - rayon; y <= ty + rayon; y++) {
    for (let x = tx - rayon; x <= tx + rayon; x++) {
      const banc = carte.inBounds(x, y) ? carte.mer.resourceAt(x, y) : null;
      if (!banc) continue;
      const d = carre(x - tx) + carre(y - ty);
      if (d < plusPres) { plusPres = d; choix = banc; }
    }
  }
  return choix;
}

// Les cases autour du centre d'un port tourné vers l'est (droit) ou vers le
// sud-est (en biais) ; les autres caps s'en déduisent. `devant` commence par la
// première rangée d'eau libre devant les pontons.
const DROIT = {
  devant: [[2, -1], [2, 0], [2, 1], [3, -1], [3, 0], [3, 1], [4, -1], [4, 0], [4, 1]], rang: 3,
  cotes: [[0, -2], [-1, -2], [0, 2], [-1, 2]], derriere: [[-2, 0], [-2, -1], [-2, 1]],
};
const BIAIS = {
  devant: [[2, 1], [1, 2], [2, 2], [2, 0], [0, 2], [3, 1], [1, 3], [3, 2], [2, 3]], rang: 3,
  cotes: [[2, -2], [1, -2], [-2, 2], [-2, 1]], derriere: [[-1, -2], [-2, -1], [-2, -2]],
};
/** À égalité, le port regarde vers le bas : son quai et ses pontons se voient mieux. */
const PREFERENCE = [3, 5, 4, 5, 3, 1, 0, 1];

/**
 * Un port peut-il se poser ici, et tourné de quel côté ? Le bâtiment tient tout
 * entier sur la terre ferme — les deux rangées de derrière, et ses flancs — et
 * seuls ses pontons, la rangée de devant, avancent dans l'eau. Devant eux, une
 * eau dégagée ; derrière, une terre d'où l'on vient le bâtir ; et l'eau est
 * assez grande pour y pêcher. Rend le cap (indice dans CAPS), ou -1.
 */
export function capDuPort(carte, tx, ty) {
  const { mer, terrain } = carte;
  if (tx < 1 || ty < 1 || tx + cotePort >= carte.w || ty + cotePort >= carte.h) return -1;   // jamais contre le bord du monde
  const cx = tx + 1, cy = ty + 1;
  const mouille = (x, y) => carte.inBounds(x, y) && terrain[carte.idx(x, y)] === TERRAIN.WATER;
  let choix = -1, meilleur = 0, eau = null, terre = null;
  for (let cap = 0; cap < 8; cap++) {
    const [ux, uy] = CAPS[cap], biais = ux !== 0 && uy !== 0, plan = biais ? BIAIS : DROIT;
    let juste = true;
    for (let dy = -1; dy <= 1 && juste; dy++) {
      for (let dx = -1; dx <= 1 && juste; dx++) juste = mouille(cx + dx, cy + dy) === (dx * ux + dy * uy >= 1);
    }
    if (!juste) continue;
    const place = ([a, b]) => (biais ? [cx + a * ux, cy + b * uy] : [cx + ux * a - uy * b, cy + uy * a + ux * b]);
    const libres = plan.devant.map(place).map(([x, y]) => !mer.isBlocked(x, y));
    const rang = libres.slice(0, plan.rang).filter(Boolean).length, devant = libres.filter(Boolean).length;
    const secs = plan.cotes.map(place).filter(([x, y]) => carte.inBounds(x, y) && !mouille(x, y)).length;
    const arrivees = plan.derriere.map(place).filter(([x, y]) => !carte.isBlocked(x, y));
    if (rang < 2 || devant < 6 || secs < 3 || arrivees.length === 0) continue;
    const note = devant * 10 + secs * 6 + arrivees.length * 3 + PREFERENCE[cap];
    if (note > meilleur) { meilleur = note; choix = cap; eau = place(plan.devant[libres.indexOf(true)]); terre = arrivees[0]; }
  }
  if (choix < 0) return -1;
  if (mer.floodSize(eau[0], eau[1], EAU_MINIMALE) < EAU_MINIMALE) return -1;
  if (carte.floodSize(terre[0], terre[1], 40) < 40) return -1;
  return choix;
}

/** L'emplacement de port le plus proche d'une case, accepté par `convient(tx, ty)`, ou null. */
export function portLePlusProche(carte, tx, ty, rayon, convient) {
  for (let r = 0; r <= rayon; r++) {
    let choix = null, plusPres = Infinity;
    for (let dy = -r; dy <= r; dy++) {
      for (let dx = -r; dx <= r; dx++) {
        if (Math.max(Math.abs(dx), Math.abs(dy)) !== r) continue;
        const d = dx * dx + dy * dy;
        if (d < plusPres && convient(tx + dx, ty + dy)) { plusPres = d; choix = { tx: tx + dx, ty: ty + dy }; }
      }
    }
    if (choix) return choix;
  }
  return null;
}
