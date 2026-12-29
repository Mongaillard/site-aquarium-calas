// ---------------------------------------------------------------------------
// Les cartes du joueur : en faire naître une (vierge, ou tirée au sort par le
// jeu puis retouchée), dire ce qui lui manque, et les garder sur l'appareil.
//
// Elles vivent dans le stockage du navigateur, sous leur propre clé. Dans
// l'application, elles sont recopiées dans les préférences de l'appareil
// (js/rangement-durable.js) : une carte qu'on a mis une heure à dessiner ne
// doit pas tenir à la seule vue web.
// ---------------------------------------------------------------------------

import { MAP_SIZES } from './config.js';
import { GameMap, TERRAIN, BLOCK } from './map.js';
import { dresserLaMer } from './mer.js';
import { Pinceau } from './pinceau.js';
import { carteLue, carteEcrite, gisement, varianteDeCase, LISTES, BORD_DU_CAMP } from './carte-dessinee.js';
import { RNG } from './utils.js';
import { hoteDeLApplication } from './rangement-durable.js';

/** Combien de cartes un joueur garde. */
export const CARTES_MAX = 30;
export const CARTES_KEY = 'aem.cartes';

/** De quoi partir : une page blanche, ou une carte que le jeu tire au sort. */
export const DEPARTS = ['vierge', 'terres', 'cote', 'iles'];

const tirage = () => 1 + Math.floor(Math.random() * 1e9);
const identifiant = () => `${Date.now().toString(36)}${Math.floor(Math.random() * 46656).toString(36)}`;

// --- Naissance -----------------------------------------------------------------

/**
 * Une carte neuve, prête à ranger. Vierge : de l'herbe, les deux camps dans leurs coins, et autour de chacun de quoi
 * commencer. Sinon : ce que le jeu aurait tiré pour une partie, bêtes comprises, à retoucher.
 */
export function carteNeuve({ taille, climat, depart = 'vierge', nom = '', graine = tirage() }) {
  const cote = MAP_SIZES[taille].tiles, vierge = depart === 'vierge';
  const carte = new GameMap(cote, graine, 2, vierge ? 'terres' : depart);
  if (vierge) {
    carte.terrain.fill(TERRAIN.GRASS);
    carte.blocked.fill(0);
    carte.resources.clear();
  }
  dresserLaMer(carte);
  carte.startPositions = carte.startPositions.map(({ tx, ty }) => ({ tx: borner(tx, cote), ty: borner(ty, cote) }));
  const pinceau = new Pinceau(carte), rng = new RNG(graine ^ 0x5eed);
  if (vierge) for (const c of carte.startPositions) garnir(pinceau, c, rng);
  // Les bêtes : des cochons près de chaque camp, et sur une carte tirée au sort des hardes dans les prés.
  for (const c of carte.startPositions) harde(pinceau, rng, 'pig', c, 6, 9, 4);
  if (!vierge) for (let k = Math.max(3, Math.round((cote * cote) / 1400)); k > 0; k--) harde(pinceau, rng, 'deer', { tx: rng.int(4, cote - 5), ty: rng.int(4, cote - 5) }, 0, 5, 3 + rng.int(0, 2), 14);
  pinceau.trait = null;
  return pinceau.ecrire({ id: identifiant(), nom, taille, climat, modifiee: Date.now() });
}

const borner = (v, cote) => Math.max(BORD_DU_CAMP, Math.min(cote - 1 - BORD_DU_CAMP, v));

/** Autour d'un camp, les gisements d'un départ ordinaire (GameMap.generate) : du bois, de l'or, des baies. */
export function garnir(pinceau, { tx, ty }, rng = new RNG(pinceau.carte.seed ^ (tx * 131 + ty))) {
  const { carte } = pinceau, u = tx < carte.w / 2 ? 1 : -1, v = ty < carte.h / 2 ? 1 : -1;
  // (`u`, `v` : vers le milieu de la carte. Un camp dans son coin garde ainsi toute sa part, sans la perdre au bord.)
  const semer = (dx, dy, nom, combien, rayon) => {
    for (let k = 0, poses = 0; k < combien * 14 && poses < combien; k++) {
      const a = rng.next() * Math.PI * 2, r = Math.sqrt(rng.next()) * rayon;
      poses += pinceau.appuyer(nom, Math.round(tx + dx * u + Math.cos(a) * r), Math.round(ty + dy * v + Math.sin(a) * r), 0);
    }
  };
  semer(9, -3, 'bois', 34, 4); semer(-3, 9, 'bois', 26, 3);
  semer(8, 7, 'or', 7, 2); semer(1, 7, 'or', 6, 1.6);
  semer(-5, -5, 'baies', 6, 2); semer(6, 1, 'baies', 6, 1.6);
}

/**
 * La même carte, avec de quoi commencer près de chaque camp : les gisements d'un départ ordinaire, là où il en manque et
 * où la terre est libre. Un camp entouré d'eau reçoit d'abord un peu de terre.
 */
export function garnirLesCamps(brut) {
  const { lue, carte, betes } = ouvrirCarte(brut), pinceau = new Pinceau(carte, betes);
  for (let tour = 0; tour < 2; tour++) {
    const manques = new Set(conseilsDe(carte, betes).filter((c) => c.camp !== undefined).map((c) => c.camp));
    for (const k of manques) {
      const c = carte.startPositions[k];
      if (tour) terrePres(pinceau, c);   // (le premier essai n'a pas trouvé la place)
      garnir(pinceau, c);
    }
  }
  return pinceau.ecrire({ id: lue.id, nom: lue.nom, taille: lue.taille, climat: lue.climat, modifiee: Date.now() });
}

/** De la terre à la place de l'eau, tout autour d'un camp. */
function terrePres(pinceau, { tx, ty }) {
  for (let y = ty - 13; y <= ty + 13; y++) {
    for (let x = tx - 13; x <= tx + 13; x++) {
      const { carte } = pinceau;
      if ((x - tx) ** 2 + (y - ty) ** 2 <= 13.5 ** 2 && carte.inBounds(x, y) && carte.terrain[carte.idx(x, y)] === TERRAIN.WATER) pinceau.appuyer('herbe', x, y, 0);
    }
  }
}

/** Une harde de `n` bêtes, de `de` à `a` cases de ce point, là où le sol est libre ; `loin` : à autant de cases des camps. */
function harde(pinceau, rng, type, { tx, ty }, de, a, n, loin = 0) {
  const { carte } = pinceau, nom = type === 'pig' ? 'cochons' : 'cerfs';
  for (let essai = 0; essai < 60; essai++) {
    const angle = rng.next() * Math.PI * 2, d = de + rng.next() * (a - de);
    const x = Math.round(tx + Math.cos(angle) * d), y = Math.round(ty + Math.sin(angle) * d);
    if (!carte.isOpenTile(x, y) || carte.floodSize(x, y, 40) < 40) continue;
    if (carte.startPositions.some((c) => Math.hypot(c.tx - x, c.ty - y) < loin)) continue;
    let poses = 0;
    for (let k = 0; k < n * 8 && poses < n; k++) {
      const bx = x + rng.int(-2, 2), by = y + rng.int(-2, 2);
      if (carte.isOpenTile(bx, by)) poses += pinceau.appuyer(nom, bx, by, 0);
    }
    return;
  }
}

// --- Ce qui manque ----------------------------------------------------------------

/** Ce qu'il faut à un camp, à portée de ses ouvriers : tant de cases de chaque à tant de pas. */
const BESOINS = [['bois', 'wood', 12, 22], ['or', 'gold', 3, 26], ['nourriture', 'food', 3, 26]];

/**
 * Ce que le joueur voudra savoir avant de jouer sa carte — rien ne l'empêche de jouer : [{ quoi, camp? }].
 *   'separes' : aucun chemin à pied d'un camp à l'autre ;
 *   'bois' | 'or' | 'nourriture' : un camp (0 ou 1) n'en a pas assez autour de lui.
 * Prend une GameMap dont les camps sont posés, et les bêtes (Map(case → type)).
 */
export function conseilsDe(carte, betes = new Map()) {
  const { w } = carte, conseils = [], [a, b] = carte.startPositions;
  if (!carte.floodReaches(a, b)) conseils.push({ quoi: 'separes' });
  carte.startPositions.forEach((c, camp) => {
    const vus = terreAutour(carte, c, 30);
    const atteint = (i) => { const x = i % w, y = (i / w) | 0; return [[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => carte.inBounds(x + dx, y + dy) && vus[(y + dy) * w + x + dx]); };
    const pres = (i, portee) => Math.max(Math.abs(i % w - c.tx), Math.abs(((i / w) | 0) - c.ty)) <= portee;
    for (const [quoi, type, combien, portee] of BESOINS) {
      let n = 0;
      for (const [i, res] of carte.resources) if (res.type === type && pres(i, portee) && atteint(i)) n++;
      if (type === 'food') for (const i of betes.keys()) if (pres(i, portee) && atteint(i)) n++;
      if (n < combien) conseils.push({ quoi, camp });
    }
  });
  return conseils;
}

/** Les cases où l'on va à pied depuis ce camp, à `portee` cases au plus. (Une forêt s'abat : elle ne barre pas la route.) */
function terreAutour(carte, { tx, ty }, portee) {
  const { w, h, blocked } = carte, vus = new Uint8Array(w * h), file = [ty * w + tx];
  vus[file[0]] = 1;
  for (let t = 0; t < file.length; t++) {
    const x = file[t] % w, y = (file[t] / w) | 0;
    for (const [nx, ny] of [[x + 1, y], [x - 1, y], [x, y + 1], [x, y - 1]]) {
      const n = ny * w + nx;
      if (nx < 0 || ny < 0 || nx >= w || ny >= h || vus[n] || (blocked[n] & BLOCK.TERRAIN)) continue;
      if (Math.max(Math.abs(nx - tx), Math.abs(ny - ty)) > portee) continue;
      vus[n] = 1; file.push(n);
    }
  }
  return vus;
}

/** La GameMap d'une carte rangée, sa mer dressée, et ses bêtes : ce qu'il faut au pinceau et aux conseils. null si elle ne se lit pas. */
export function ouvrirCarte(brut) {
  const lue = carteLue(brut);
  if (!lue) return null;
  const carte = new GameMap(lue.cote, lue.graine, 2, 'terres', lue);
  dresserLaMer(carte);
  return { lue, carte, betes: betesDe(lue) };
}

export function betesDe(lue) {
  const betes = new Map();
  for (const i of lue.listes.cerfs) betes.set(i, 'deer');
  for (const i of lue.listes.cochons) betes.set(i, 'pig');
  return betes;
}

// --- Rangement --------------------------------------------------------------------

const stockage = () => { try { return globalThis.localStorage || null; } catch { return null; } };
let durable = null;   // le document des préférences de l'application, s'il y en a

/** Les cartes du joueur, la dernière touchée d'abord. */
export function lireCartes() {
  const store = stockage();
  try {
    const liste = JSON.parse((store && store.getItem(CARTES_KEY)) || '[]');
    return (Array.isArray(liste) ? liste : []).filter((c) => c && typeof c.id === 'string' && carteLue(c)).sort((a, b) => (b.modifiee || 0) - (a.modifiee || 0));
  } catch { return []; }
}

function ecrireCartes(liste) {
  const store = stockage();
  if (!store) return false;
  try { store.setItem(CARTES_KEY, JSON.stringify(liste)); } catch { return false; }
  if (durable) durable.set({ cartes: liste }).catch(() => { /* le second rangement ne gêne jamais le premier */ });
  return true;
}

/** Range une carte (la remplace si elle y est déjà). false : l'appareil refuse, ou il y en a déjà trop. */
export function rangerCarte(carte) {
  const liste = lireCartes(), autres = liste.filter((c) => c.id !== carte.id);
  if (autres.length === liste.length && liste.length >= CARTES_MAX) return false;
  return ecrireCartes([carte, ...autres]);
}

export const carteRangee = (id) => lireCartes().find((c) => c.id === id) || null;
export const jeterCarte = (id) => ecrireCartes(lireCartes().filter((c) => c.id !== id));

/** Une copie, sous un autre nom : de quoi essayer sans perdre l'original. */
export function copierCarte(id, nom) {
  const carte = carteRangee(id), lue = carte && carteLue(carte);
  if (!lue) return null;
  const copie = carteEcrite({ ...lue, id: identifiant(), nom, modifiee: Date.now() });
  return rangerCarte(copie) ? copie : null;
}

/** Tout effacer (Confidentialité et données) : ici, et dans les préférences de l'application. */
export function oublierLesCartes() {
  try { stockage()?.removeItem(CARTES_KEY); } catch { /* stockage fermé : rien n'y était */ }
  if (durable) durable.set({ cartes: [] }).catch(() => {});
}

/** Dans l'application : ce que la vue web a perdu revient des préférences de l'appareil. Rend s'il est revenu quelque chose. */
export async function brancherLesCartes(hote = hoteDeLApplication()) {
  if (!hote) return false;
  try {
    const base = await hote.use('db'), doc = base.doc('cartes'), image = await doc.get();
    durable = doc;
    const store = stockage(), gardees = image.exists ? (image.data() || {}).cartes : null;
    if (store && store.getItem(CARTES_KEY) === null && Array.isArray(gardees) && gardees.length) return ecrireCartes(gardees);
    if (store && store.getItem(CARTES_KEY) !== null) await doc.set({ cartes: lireCartes() });
  } catch { /* sans elles, le stockage du navigateur suffit */ }
  return false;
}

/** Les champs qui se posent sur une carte, pour qui en fait le compte. */
export const compteDe = (lue) => Object.fromEntries(LISTES.map((l) => [l, lue.listes[l].length]));
