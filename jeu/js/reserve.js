// La réserve des modèles 3D : téléchargés une fois pour toutes, gardés sur le téléphone.
//
// Une page hébergée d'un seul tenant (outils/artefact.mjs) reçoit les modèles de la vue à 360° réunis en paquets : des
// fichiers JSON, images et volumes écrits en base 64, comme dans un glTF d'un seul fichier. (Le 29/12/2026, chez les amis
// à qui le joueur avait envoyé le lien, les paquets d'avant — des `.bin` — n'arrivaient pas : la page publique ne les
// transmet pas aux visiteurs, alors que le propriétaire, lui, les recevait. Les JSON et les images, si.)
// À la première ouverture, un écran propose de tout télécharger ; ensuite plus rien n'est demandé au réseau.
// Ailleurs — l'application, le site, la machine de travail — les modèles sont des fichiers séparés, et rien ici ne sert.

import { lireFichier } from './chargement.js';
import { txt } from './langue.js';

const DOSSIER = 'assets/vue360/', BASE = 'aem.modeles', RAYON = 'morceaux';
const SANS_NOUVELLE = 25000;   // ms sans un octet : la connexion est morte, on redemande
const DE_FRONT = 3;            // paquets téléchargés en même temps

// `P`, le registre des paquets (modeles.json, `paquets`) : `ou[fichier]` = son paquet ; `poids[paquet]` = [octets à recevoir, octets utiles, empreinte].
const cleDe = (P, fichier) => `${fichier}@${P.poids[P.ou[fichier]][2]}`;
const fichiersDe = (P, paquet) => Object.keys(P.ou).filter((f) => P.ou[f] === paquet);

// --- Le rangement du téléphone -------------------------------------------------

let base = null;
/** La base du navigateur, ou null : refusée (navigation privée), ou muette (il arrive à Safari de ne jamais répondre). */
const ouvrir = () => (base ||= new Promise((ok) => {
  const rien = () => ok(null);
  setTimeout(rien, 3000);
  try {
    const d = indexedDB.open(BASE, 1);
    d.onupgradeneeded = () => d.result.createObjectStore(RAYON);
    d.onsuccess = () => { d.result.onversionchange = () => d.result.close(); ok(d.result); };
    d.onerror = d.onblocked = rien;
  } catch { rien(); }
}));

/** Une opération sur la base : `faire(rayon)` rend sa demande, dont on rend le résultat ; null si la base ne veut pas. */
const surLaBase = async (mode, faire) => {
  const b = await ouvrir();
  if (!b) return null;
  return new Promise((ok) => {
    try {
      const t = b.transaction(RAYON, mode), demande = faire(t.objectStore(RAYON));
      t.oncomplete = () => ok(demande?.result ?? true); t.onerror = t.onabort = () => ok(null);
    } catch { ok(null); }
  });
};

const enMemoire = new Map();   // clé → Blob : ce que le téléphone n'a pas voulu ranger, le temps de la visite
const enRoute = new Map();     // paquet → { recu, demandeurs, contenu } : en cours, ou tout juste arrivé
const complets = new Set();    // paquets dont tout est là
let panne = null;
/** Pourquoi le dernier essai a manqué (« 403 », « réseau »), ou null si tout arrive. */
export const raisonDePanne = () => panne;

const Z85 = '0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ.-:+=^!/*?&<>()[]{}@%$#', RANG = new Uint8Array(128);
for (let i = 0; i < 85; i++) RANG[Z85.charCodeAt(i)] = i;
/** Cinq lettres → quatre octets : « ~ », le nombre d'octets de bourre, puis les lettres (outils/artefact.mjs, `enZ85`). */
function deZ85(texte) {
  const n = (texte.length - 2) / 5, o = new Uint8Array(n * 4);
  for (let i = 0, j = 2, k = 0; i < n; i++, k += 4) {
    let v = 0;
    for (const fin = j + 5; j < fin; j++) v = v * 85 + RANG[texte.charCodeAt(j)];
    o[k] = v / 16777216; o[k + 1] = v >>> 16; o[k + 2] = v >>> 8; o[k + 3] = v;
  }
  return o.buffer.slice(0, o.length - +texte[1]);
}

/** Du texte en base 64 (`data:` compris), ou en Z85 s'il s'ouvre sur « ~ », aux octets. */
export function deBase64(texte) {
  if (texte[0] === '~') return deZ85(texte);
  const nu = texte.startsWith('data:') ? texte.slice(texte.indexOf(',') + 1) : texte;
  if (Uint8Array.fromBase64) return Uint8Array.fromBase64(nu).buffer;
  const brut = atob(nu), o = new Uint8Array(brut.length);
  for (let i = 0; i < o.length; i++) o[i] = brut.charCodeAt(i);
  return o.buffer;
}

// --- Télécharger ---------------------------------------------------------------

/** Le corps d'une réponse, en comptant ce qui arrive ; une réponse qui se tait trop longtemps est abandonnée. */
async function enComptant(reponse, avance) {
  if (!reponse.body?.getReader) { const tout = await reponse.arrayBuffer(); avance(tout.byteLength); return new Uint8Array(tout); }
  const lecteur = reponse.body.getReader(), bouts = [];
  let n = 0;
  for (;;) {
    let minuterie;
    const muet = new Promise((_, non) => { minuterie = setTimeout(() => non(new Error('muet')), SANS_NOUVELLE); });
    let bout;
    try { bout = await Promise.race([lecteur.read(), muet]); } catch (e) { lecteur.cancel().catch(() => {}); throw e; } finally { clearTimeout(minuterie); }
    if (bout.done) break;
    bouts.push(bout.value); n += bout.value.length; avance(n);
  }
  const tout = new Uint8Array(n);
  let i = 0;
  for (const b of bouts) { tout.set(b, i); i += b.length; }
  return tout;
}

/** Un paquet, ouvert : `Map` fichier → octets. Demandé par plusieurs à la fois, il ne vient qu'une fois. */
function paquet(P, nom, utile) {
  let p = enRoute.get(nom);
  if (p) { p.demandeurs.push(utile); return p.contenu; }
  p = { recu: 0, demandeurs: [utile] };
  enRoute.set(nom, p);
  const noms = fichiersDe(P, nom), oublier = () => { if (enRoute.get(nom) === p) enRoute.delete(nom); };
  p.contenu = lireFichier(DOSSIER + nom, async (reponse) => {
    try {
      const dit = JSON.parse(new TextDecoder().decode(await enComptant(reponse, (n) => { p.recu = n; }))), rendu = new Map();
      for (const f of noms) { if (typeof dit[f] !== 'string') throw new Error(f); rendu.set(f, deBase64(dit[f])); }
      return rendu;
    } catch (e) { p.recu = 0; throw e; }
  }, { utile: () => p.demandeurs.some((u) => u()), rate: (e) => { panne = e.code ? String(e.code) : txt('réseau'); } }).then(async (rendu) => {
    panne = null;
    const range = await surLaBase('readwrite', (r) => { for (const [f, o] of rendu) r.put(o, cleDe(P, f)); });
    if (!range) for (const [f, o] of rendu) enMemoire.set(cleDe(P, f), new Blob([o]));
    complets.add(nom);
    setTimeout(oublier, 20000);   // (ce qu'on vient y chercher tout de suite n'a pas à repasser par la base)
    return rendu;
  });
  p.contenu.catch(oublier);
  return p.contenu;
}

/** Les octets d'un fichier de la vue à 360° : de la réserve s'ils y sont, de son paquet sinon. */
export async function morceau(P, fichier, utile = () => true) {
  const nom = P.ou[fichier], cle = cleDe(P, fichier);
  if (enRoute.has(nom)) return (await paquet(P, nom, utile)).get(fichier);
  if (enMemoire.has(cle)) return enMemoire.get(cle).arrayBuffer();
  const garde = await surLaBase('readonly', (r) => r.get(cle));
  if (garde instanceof ArrayBuffer) return garde;
  return (await paquet(P, nom, utile)).get(fichier);
}

/** Quelle part de ces fichiers est arrivée, de 0 à 1 (leurs paquets, octet par octet). */
export function partArrivee(P, fichiers) {
  let recu = 0, total = 0;
  for (const nom of new Set(fichiers.map((f) => P.ou[f]).filter(Boolean))) {
    const [t] = P.poids[nom];
    total += t; recu += complets.has(nom) ? t : Math.min(t, enRoute.get(nom)?.recu ?? 0);
  }
  return total ? recu / total : 1;
}

/** Les paquets qui ne sont pas encore, en entier, sur ce téléphone. Ce qui reste d'une version d'avant est jeté. */
async function manquants(P) {
  const cles = new Set([...(await surLaBase('readonly', (r) => r.getAllKeys())) || [], ...enMemoire.keys()]), connues = new Set(Object.keys(P.ou).map((f) => cleDe(P, f)));
  const vieilles = [...cles].filter((c) => !connues.has(c));
  if (vieilles.length) surLaBase('readwrite', (r) => { for (const c of vieilles) r.delete(c); });
  return Object.keys(P.poids).filter((nom) => {
    const la = fichiersDe(P, nom).every((f) => cles.has(cleDe(P, f)));
    if (la) complets.add(nom);
    return !la;
  });
}

async function telecharger(P, noms) {
  const file = [...noms];
  await Promise.all(Array.from({ length: DE_FRONT }, async () => { while (file.length) await paquet(P, file.shift(), () => true); }));
}

// --- L'écran de la première ouverture --------------------------------------------

const mo = (octets) => Math.max(1, Math.round(octets / 1e6));

/** À la première ouverture : télécharger les modèles, une fois pour toutes. S'ils sont déjà là, on ne voit rien. */
export async function proposerLesModeles() {
  const { paquets: P } = await lireFichier(`${DOSSIER}modeles.json`, 'json');
  if (!P) return;
  const noms = await manquants(P), utiles = noms.reduce((n, nom) => n + P.poids[nom][1], 0);
  // (Une partie s'est ouverte entre-temps : on ne la couvre pas, on proposera à la prochaine visite. D'ici là, la vue à 360° les demande elle-même.)
  if (!noms.length || document.getElementById('start-screen')?.classList.contains('hidden')) return;
  const ecran = document.createElement('div');
  ecran.id = 'telechargement';
  ecran.setAttribute('role', 'dialog'); ecran.setAttribute('aria-modal', 'true'); ecran.setAttribute('aria-labelledby', 'telechargement-titre');
  ecran.innerHTML = `<div class="attente-carte" tabindex="-1"><h2 id="telechargement-titre">${txt('Télécharge les modèles 3D')}</h2>
    <p role="status">${txt`${mo(utiles)} Mo, une seule fois. Bâtiments, arbres et animaux seront ensuite prêts à chaque partie.`}</p>
    <div class="attente-jauge hidden"><i></i></div>
    <button class="btn primary" data-oui>${txt('Télécharger')}</button><button class="invite-plus-tard" data-non>${txt('Plus tard')}</button></div>`;
  const dit = ecran.querySelector('p'), jauge = ecran.querySelector('.attente-jauge'), oui = ecran.querySelector('[data-oui]'), non = ecran.querySelector('[data-non]');
  document.body.append(ecran);
  ecran.firstElementChild.focus({ preventScroll: true });
  non.addEventListener('click', () => ecran.remove());   // (commencé, le téléchargement continue pendant qu'on joue)
  oui.addEventListener('click', async () => {
    oui.remove(); jauge.classList.remove('hidden');
    non.textContent = txt('Jouer en attendant');
    navigator.storage?.persist?.().catch(() => {});
    const total = noms.reduce((n, nom) => n + P.poids[nom][0], 0);
    const montrer = () => {
      const part = noms.reduce((n, nom) => n + (complets.has(nom) ? P.poids[nom][0] : Math.min(P.poids[nom][0], enRoute.get(nom)?.recu ?? 0)), 0) / total;
      jauge.firstElementChild.style.width = `${Math.max(3, 100 * part).toFixed(1)}%`;
      dit.textContent = panne ? txt`Le téléchargement est interrompu (${panne}). Il reprend tout seul.` : txt`${Math.round(part * utiles / 1e6)} Mo sur ${mo(utiles)}`;
    };
    montrer();
    const pouls = setInterval(montrer, 200);
    try { await telecharger(P, noms); dit.textContent = txt('Tout est prêt.'); jauge.firstElementChild.style.width = '100%'; } catch {
      dit.textContent = txt`Les modèles 3D n’ont pas pu être téléchargés (${panne || txt('réseau')}).`;
      clearInterval(pouls); non.textContent = txt('Fermer');
      return;
    }
    clearInterval(pouls);
    setTimeout(() => ecran.remove(), 900);
  });
}
