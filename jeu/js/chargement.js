// Un fichier qui n'arrive pas est redemandé.
//
// Une seule réponse manquée — réseau qui tousse, hébergeur débordé, page rouverte trop vite — et l'image était perdue
// pour toute la partie : des tentes à pictogramme et des pions ronds à la place des bâtiments et des troupes. Ici on
// insiste, de moins en moins souvent, et tout de suite quand le réseau revient ou que le joueur rouvre le jeu.

import { txt } from './langue.js';

const DELAIS = [400, 1200, 3000, 6000, 12000, 30000];   // ms avant chaque nouvel essai ; le dernier se répète
const ESSAIS_INTROUVABLE = 3;                           // un fichier que le serveur dit ne pas avoir n'est pas redemandé sans fin
const GENRES = { webp: 'image/webp', png: 'image/png', jpg: 'image/jpeg', svg: 'image/svg+xml' };

let recus = 0;
/** Combien de fichiers sont arrivés depuis l'ouverture de la page : tant qu'il monte, le réseau avance. */
export const fichiersRecus = () => recus;

const enAttente = new Set();
const toutRelancer = () => { for (const suite of [...enAttente]) suite(); };
if (typeof window !== 'undefined' && window.addEventListener) {
  window.addEventListener('online', toutRelancer);
  document.addEventListener?.('visibilitychange', () => { if (!document.hidden) toutRelancer(); });
}
const patienter = (ms) => new Promise((ok) => {
  const suite = () => { clearTimeout(minuterie); enAttente.delete(suite); ok(); }, minuterie = setTimeout(suite, ms);
  minuterie.unref?.();   // (Sous Node, un essai en attente ne retient pas le programme.)
  enAttente.add(suite);
});

/**
 * Lance `faire(essai)` jusqu'à ce qu'elle aboutisse. `echec(erreur)` : prévenu au premier raté, le temps de montrer autre
 * chose. `fois` : nombre d'essais au plus (sans fin sinon). Une erreur `introuvable` n'en vaut que trois. `utile()` : faux
 * dès que plus personne n'attend la réponse, et l'on cesse de demander. `rate(erreur)` : à chaque raté.
 */
export async function insister(faire, { echec, rate, fois = Infinity, utile = null } = {}) {
  for (let essai = 0; ; essai++) {
    try { return await faire(essai); } catch (erreur) {
      rate?.(erreur);
      if (essai === 0) echec?.(erreur);
      if (essai + 1 >= (erreur?.introuvable ? Math.min(fois, ESSAIS_INTROUVABLE) : fois)) throw erreur;
      await patienter(DELAIS[Math.min(essai, DELAIS.length - 1)]);
      if (utile && !utile()) throw erreur;
    }
  }
}

/** Une demande. À partir du deuxième essai on veut une réponse neuve, pas l'échec que le navigateur aurait gardé. */
async function demander(src, essai) {
  const reponse = await (essai ? fetch(src, { cache: 'reload' }) : fetch(src));
  if (reponse.ok) return reponse;
  throw Object.assign(new Error(txt`${src} : ${reponse.status}`), { code: reponse.status, introuvable: reponse.status === 404 || reponse.status === 410 });
}

/**
 * Le contenu d'un fichier, en entier (`lire` : json, blob, arrayBuffer, ou ce qu'une fonction tire de la réponse). `entetes` reçoit ce que le serveur en dit,
 * `echec` l'erreur du premier raté. `juste(contenu)` : est-ce bien lui, et en entier ? Sinon il est redemandé.
 */
export function lireFichier(src, lire = 'arrayBuffer', { fois, entetes, echec, rate, utile, juste } = {}) {
  return insister(async (essai) => {
    const r = await demander(src, essai); entetes?.(r.headers); const contenu = await (typeof lire === 'function' ? lire(r) : r[lire]());
    if (juste && !juste(contenu)) throw new Error(txt`${src} : ${contenu.byteLength ?? 0}`);   // (sa taille dit ce qui est arrivé à sa place)
    recus++; return contenu;
  }, { fois, echec, rate, utile });
}

/** Une image redemandée après un raté, sous une adresse que `<img>` peut montrer ; à rendre par URL.revokeObjectURL. */
async function adresseNeuve(src, essai) {
  const octets = await (await demander(src, essai)).arrayBuffer();
  return URL.createObjectURL(new Blob([octets], { type: GENRES[src.split('?')[0].split('.').pop()] || '' }));
}

/** Charge une image : `prete(image)` quand elle est là, `ratee(erreur)` au premier raté, puis si elle est introuvable. */
export function chargerImage(src, { prete, ratee, prioritaire = false }) {
  insister(async (essai) => {
    const lue = essai || window.EN_PAQUET?.(src), adresse = lue ? await adresseNeuve(src, essai) : src, image = new Image();   // (EN_PAQUET : l'hébergement qui réunit les images, outils/artefact.mjs)
    image.decoding = 'async';
    if (prioritaire) image.fetchPriority = 'high';
    try {
      await new Promise((ok, non) => { image.onload = ok; image.onerror = () => non(new Error(`${src} : image non reçue`)); image.src = adresse; });
    } finally { if (lue) URL.revokeObjectURL(adresse); }
    recus++;
    return image;
  }, { echec: ratee }).then(prete, (erreur) => ratee?.(erreur, true));
}

// Une page hébergée réunit des images en albums (outils/artefact.mjs) : l'adresse d'une telle image n'y existe pas, et l'iPhone montrait un point
// d'interrogation le temps de l'apprendre. Une `<img>` qui en demande une la reçoit donc de l'album, une fois lue pour toutes ; d'ici là, elle est vide.
const VIDE = 'data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw==';
const tirees = new Map(), venues = new Map(), voulue = new WeakMap();   // `venues` : celles qui sont là, posées sans attendre — un panneau redessiné ne clignote pas
function tirerDeLAlbum(img) {
  const src = img.getAttribute('src');
  if (!src || !window.EN_PAQUET(src)) return;
  voulue.set(img, src);
  if (venues.has(src)) { img.src = venues.get(src).src; return; }
  img.src = VIDE;
  if (!tirees.has(src)) tirees.set(src, insister((essai) => adresseNeuve(src, essai)).then((adresse) => { const image = new Image(); image.src = adresse; venues.set(src, image); return adresse; }).catch((erreur) => { tirees.delete(src); throw erreur; }));
  tirees.get(src).then((adresse) => { if (voulue.get(img) === src && img.getAttribute('src') === VIDE) img.src = adresse; }, () => { /* introuvable : la case reste vide */ });
}
function servirLesAlbums(racine) {
  const toutes = (n) => { if (n.nodeType !== 1) return; if (n.tagName === 'IMG') tirerDeLAlbum(n); else n.querySelectorAll('img').forEach(tirerDeLAlbum); };
  new MutationObserver((changements) => { for (const c of changements) { if (c.type === 'attributes') toutes(c.target); else c.addedNodes.forEach(toutes); } })
    .observe(racine, { subtree: true, childList: true, attributes: true, attributeFilter: ['src'] });
  racine.querySelectorAll('img').forEach(tirerDeLAlbum);
}

/** Les images de l'interface (cartes, portraits, écrans) : une `<img>` du jeu qui échoue est redemandée tant qu'elle est à l'écran. */
export function surveillerLesImages(racine = document) {
  if (window.EN_PAQUET && typeof MutationObserver === 'function') servirLesAlbums(racine);
  racine.addEventListener('error', (e) => {
    const img = e.target, src = img?.tagName === 'IMG' ? img.getAttribute('src') : null;
    if (!src || /^(data|blob):/.test(src)) return;
    insister(async (essai) => {
      if (!essai) throw new Error(src);   // le raté qu'on vient de voir : on attend un peu
      if (!img.isConnected || img.getAttribute('src') !== src) return;
      const adresse = await adresseNeuve(src, essai);
      img.addEventListener('load', () => URL.revokeObjectURL(adresse), { once: true });
      img.src = adresse;
    }).catch(() => { /* introuvable : la case reste vide */ });
  }, true);
}
