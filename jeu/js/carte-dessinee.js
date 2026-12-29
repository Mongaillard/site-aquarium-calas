// ---------------------------------------------------------------------------
// Une carte dessinée par le joueur, telle qu'elle se range : un petit objet de
// textes et de nombres, qui tient dans le stockage du téléphone, dans une
// sauvegarde, et un jour dans un message.
//
//   { v: 1, id, nom, taille, climat, graine, sol, bois, or, baies, poissons,
//     cerfs, cochons, camps: [[tx, ty], [tx, ty]], modifiee }
//
//   sol   : les cases de gauche à droite puis de haut en bas, une lettre par
//           terrain et le nombre de cases qui se suivent (« h120e3s ») ;
//   bois… : des listes de cases, chacune notée par son écart à la précédente ;
//   camps : le joueur, puis son adversaire.
//
// `carteLue` ne laisse passer que ce qui tient debout : tout ce qui vient du
// stockage passe par elle avant de devenir une partie.
// ---------------------------------------------------------------------------

import { MAP_SIZES, CLIMATS, DEFAULT_CLIMAT, RESOURCE_TILE_AMOUNT } from './config.js';

export const VERSION_DE_CARTE = 1;
/** Le plus long nom qu'une carte puisse porter. */
export const NOM_MAX = 28;
/** Autour d'un camp, ce carré reste sec et libre : `PLACE_DU_CAMP` cases de chaque côté. */
export const PLACE_DU_CAMP = 4;
/** Un camp ne se pose pas contre le bord du monde, ni sur son voisin. */
export const BORD_DU_CAMP = 6;
export const ECART_DES_CAMPS = 16;

/** Une lettre par terrain, dans l'ordre de TERRAIN (js/map.js) : herbe, broussaille, terre, sable, eau. */
const LETTRES = 'hbtse';
const EAU = 4;

export function chiffrerSol(terrain) {
  let texte = '';
  for (let i = 0; i < terrain.length;) {
    let fin = i + 1;
    while (fin < terrain.length && terrain[fin] === terrain[i]) fin++;
    texte += LETTRES[terrain[i]] + (fin - i > 1 ? fin - i : '');
    i = fin;
  }
  return texte;
}

/** Le terrain écrit par `chiffrerSol`, ou null s'il ne couvre pas exactement `n` cases. */
export function lireSol(texte, n) {
  if (typeof texte !== 'string' || !/^(?:[hbtse]\d{0,6})+$/.test(texte)) return null;
  const terrain = new Uint8Array(n);
  let i = 0;
  for (const [, lettre, nombre] of texte.matchAll(/([hbtse])(\d*)/g)) {
    const fin = i + (nombre ? Number(nombre) : 1);
    if (fin > n) return null;
    terrain.fill(LETTRES.indexOf(lettre), i, fin);
    i = fin;
  }
  return i === n ? terrain : null;
}

/** Une liste de cases (des indices) : chacune par son écart à la précédente, en base 36. */
export function chiffrerCases(cases) {
  let avant = -1;
  // (Sans doublon : un écart nul ne se relit pas, et c'est toute la carte qui serait perdue.)
  return [...new Set(cases)].sort((a, b) => a - b).map((i) => { const d = i - avant; avant = i; return d.toString(36); }).join('.');
}

export function lireCases(texte, n) {
  if (texte === undefined || texte === '') return [];
  if (typeof texte !== 'string' || !/^[0-9a-z.]+$/.test(texte)) return null;
  const cases = [];
  let i = -1;
  for (const mot of texte.split('.')) {
    const ecart = parseInt(mot, 36);
    if (!(ecart > 0)) return null;
    i += ecart;
    if (i >= n) return null;
    cases.push(i);
  }
  return cases;
}

/** Ce que l'on pose sur une carte, et le nom de sa liste. */
export const LISTES = ['bois', 'or', 'baies', 'poissons', 'cerfs', 'cochons'];

/** Un camp tient-il là : loin du bord, et de l'autre camp ? */
export function campPossible(cote, tx, ty, autre = null) {
  if (!Number.isInteger(tx) || !Number.isInteger(ty)) return false;
  if (Math.min(tx, ty, cote - 1 - tx, cote - 1 - ty) < BORD_DU_CAMP) return false;
  return !autre || Math.max(Math.abs(autre.tx - tx), Math.abs(autre.ty - ty)) >= ECART_DES_CAMPS;
}

const nomLu = (nom) => (typeof nom === 'string' ? nom.replace(/[\u0000-\u001f<>]/g, '').replace(/\s+/g, ' ').trim().slice(0, NOM_MAX) : '');

/**
 * La carte lue et vérifiée, prête à poser : { …ses champs, cote, terrain, listes, camps }.
 * null si elle ne se lit pas, ou si elle ne peut pas porter une partie.
 */
export function carteLue(brut) {
  if (!brut || typeof brut !== 'object' || brut.v !== VERSION_DE_CARTE || !Object.hasOwn(MAP_SIZES, brut.taille || '')) return null;
  const cote = MAP_SIZES[brut.taille].tiles, n = cote * cote;
  const terrain = lireSol(brut.sol, n);
  if (!terrain) return null;
  if (!Array.isArray(brut.camps) || brut.camps.length !== 2 || !brut.camps.every((c) => Array.isArray(c) && c.length === 2)) return null;
  const camps = brut.camps.map(([tx, ty]) => ({ tx, ty }));
  if (!campPossible(cote, camps[0].tx, camps[0].ty) || !campPossible(cote, camps[1].tx, camps[1].ty, camps[0])) return null;
  const listes = {}, prises = new Set();
  for (const liste of LISTES) {
    const cases = lireCases(brut[liste], n);
    if (!cases) return null;
    // (Rien ne se pose dans l'eau, sinon les poissons ; et une case ne porte qu'une chose.)
    listes[liste] = cases.filter((i) => (terrain[i] === EAU) === (liste === 'poissons') && !prises.has(i) && prises.add(i));
  }
  return {
    v: VERSION_DE_CARTE, id: typeof brut.id === 'string' ? brut.id.slice(0, 40) : '', nom: nomLu(brut.nom), taille: brut.taille,
    climat: Object.hasOwn(CLIMATS, brut.climat || '') ? brut.climat : DEFAULT_CLIMAT,
    graine: Number.isInteger(brut.graine) && brut.graine > 0 ? brut.graine : 1,
    modifiee: Number.isFinite(brut.modifiee) ? brut.modifiee : 0,
    cote, terrain, listes, camps,
  };
}

/** L'inverse : ce qui se range. (Accepte une carte lue, ou de quoi en faire une.) */
export function carteEcrite({ id, nom, taille, climat, graine, modifiee, terrain, listes, camps }) {
  const brut = { v: VERSION_DE_CARTE, id, nom: nomLu(nom), taille, climat, graine, modifiee: modifiee || 0, sol: chiffrerSol(terrain) };
  for (const liste of LISTES) if (listes[liste] && listes[liste].length) brut[liste] = chiffrerCases(listes[liste]);
  brut.camps = camps.map((c) => [c.tx, c.ty]);
  return brut;
}

/** Un nombre de 0 à 1 propre à la case et à la graine : le même pinceau repassé ne remplit pas ce qu'il a laissé libre. */
export function hasardDeCase(i, graine, sel = 0) {
  let t = Math.imul(i + 1, 0x9e3779b1) ^ Math.imul(graine + sel * 977, 0x85ebca6b);
  t = Math.imul(t ^ (t >>> 15), t | 1);
  t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
}
/** L'allure d'une chose posée là (js/render.js en a plusieurs) : la même dans l'atelier et dans la partie. */
export const varianteDeCase = (i, graine, sel) => Math.floor(hasardDeCase(i, graine, sel) * 256);
/** Un gisement plein : un arbre, un filon ou un buisson. */
export const gisement = (type, tx, ty, variant) => ({ type, amount: RESOURCE_TILE_AMOUNT[type], max: RESOURCE_TILE_AMOUNT[type], tx, ty, variant });

/** Dans le carré gardé libre d'un des camps ? */
export const dansUnCamp = (camps, tx, ty) => camps.some((c) => Math.abs(c.tx - tx) <= PLACE_DU_CAMP && Math.abs(c.ty - ty) <= PLACE_DU_CAMP);
