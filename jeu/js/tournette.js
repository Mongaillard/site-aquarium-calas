// ---------------------------------------------------------------------------
// Le personnage qu'on fait tourner du doigt, sur la fiche d'une troupe, et
// qu'on ouvre en grand d'un toucher pour l'approcher et le voir de partout.
//
// C'est un vrai modèle 3D (assets/tours, préparé par l'atelier : voir
// js/troupe3d.js, qui le dessine). On ne le prend qu'en ouvrant la fiche, avec
// three.js ; la scène suit la fiche quand elle se redessine, et rend sa mémoire
// peu après qu'on l'a quittée. Sans réseau, ou sur un téléphone qui ne sait pas
// dessiner en 3D, le portrait reste à sa place.
// ---------------------------------------------------------------------------

import { chargerImage, lireFichier } from './chargement.js';
import { iconeSVG } from './icones.js';
import { txt } from './langue.js';

/** Les troupes qui ont leur modèle : leur nom d'atelier, celui de leur portrait. */
export const TOURS = new Set(['nor-guerrier']);
export const IMAGES_DU_TOUR = ['couleur', 'relief', 'matiere'];
const TOUR = Math.PI * 2, ENTREE = 1500, DEPART = 0.22, PLONGE = 0.122, REPOS = 4000;   // (de trois quarts : c'est là qu'une troupe se tient le mieux)

/** Le nom du modèle d'une troupe d'après son portrait, ou `null` si elle n'en a pas. */
export function tourDe(portrait) {
  const m = /portrait-([\w-]+)\.\w+$/.exec(portrait || '');
  return m && TOURS.has(m[1]) ? m[1] : null;
}

/** La place de la scène dans la fiche : `portrait` y attend que le modèle arrive. */
export const htmlTournette = (nom, portrait, titre) => `
  <div class="tournette" data-tour="${nom}" data-titre="${titre}" tabindex="0" role="button" aria-label="${titre}, ${txt('voir en grand')}">
    <img class="tournette-attente" src="${portrait}" alt="">
    <small>${txt('Glisse pour tourner, touche pour voir en grand')}</small>
  </div>`;

const image = (src) => new Promise((prete, ratee) => chargerImage(src, { prete, ratee: (e, introuvable) => { if (introuvable) ratee(e); } }));
const sobre = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
const serrer = (v, bas, haut) => Math.max(bas, Math.min(haut, v));

let scene3d = null;   // la dernière montrée : { nom, vue, angle, place, … } ; la fiche se redessine après chaque amélioration, sans tout reprendre
let enCours = null;   // { nom, promesse } : un modèle en route

async function ouvrir(nom) {
  const ici = `assets/tours/${nom}`, [{ monterTroupe }, formes, ...images] = await Promise.all([import('./troupe3d.js'), lireFichier(`${ici}.json`, 'json'), ...IMAGES_DU_TOUR.map((i) => image(`${ici}-${i}.webp`))]);
  const toile = document.createElement('canvas'); toile.setAttribute('aria-hidden', 'true');
  return { nom, vue: await monterTroupe(toile, formes, images), toile, angle: DEPART, elan: 0, haut: PLONGE, pres: 1, dx: 0, dy: 0, debut: 0, image: 0, avant: 0, doigts: new Map(), place: null };
}

const demander = (s) => { s.image ||= requestAnimationFrame((t) => pas(s, t)); };
function pas(s, t) {
  s.image = 0;
  if (!s.toile.isConnected) return;
  const dt = Math.min(0.05, (t - (s.avant || t)) / 1000); s.avant = t;
  if (s.debut) {   // il se présente : un quart de tour, qui ralentit jusqu'à sa place
    const u = Math.min(1, (t - s.debut) / ENTREE); s.angle = DEPART - 1.9 * (1 - u) ** 3;
    if (u >= 1) s.debut = 0;
  } else if (!s.doigts.size && s.elan) { s.angle += s.elan * dt; s.elan *= Math.exp(-dt * 3); if (Math.abs(s.elan) < 0.04) s.elan = 0; }
  s.vue.dessiner(s);
  if (s.place) { s.place.classList.add('prete'); s.place.dataset.angle = Math.round((s.angle * 360) / TOUR); }
  if (s.debut || s.elan) demander(s); else s.avant = 0;
}

/** Pose la scène dans `place` (la fiche, ou la vue en grand). */
function poser(s, place) {
  s.place = place; s.doigts.clear(); s.elan = 0; s.pres = 1; s.dx = s.dy = 0; s.haut = PLONGE;
  place.prepend(s.toile); demander(s);
}
/** On ne la regarde plus : au bout d'un moment, sa mémoire est rendue. */
function guetterLeDepart(s) {
  clearInterval(s.guet); let absente = 0;
  s.guet = setInterval(() => {
    if (s.toile.isConnected) { absente = 0; return; }
    if ((absente += 1000) < REPOS) return;
    clearInterval(s.guet); s.vue.ranger(); if (scene3d === s) scene3d = null;
  }, 1000);
}

/** Les gestes sur `place`. De côté, la troupe tourne ; en grand (`libre`), on monte aussi au-dessus d'elle, on l'approche à deux doigts ou de deux touchers. `toucher` : un toucher sans glisser. */
function suivre(s, place, { libre = false, toucher = null } = {}) {
  const { doigts } = s; let bouge = 0, avantDernier = 0;
  const borner = () => {
    s.pres = serrer(s.pres, 1, 7); s.haut = serrer(s.haut, -0.12, 1.25);
    const x = (place.clientWidth * (s.pres - 1)) / 2, y = (place.clientHeight * (s.pres - 1)) / 2; s.dx = serrer(s.dx, -x, x); s.dy = serrer(s.dy, -y, y);
  };
  /** Approche en gardant sous les doigts ce qui s'y trouvait. */
  const approcher = (pres, x, y) => {
    const b = place.getBoundingClientRect(), avant = s.pres, u = x - b.left - b.width / 2, v = y - b.top - b.height / 2;
    s.pres = pres; borner(); const k = s.pres / avant; s.dx = (s.dx - u) * k + u; s.dy = (s.dy - v) * k + v; borner();
  };
  place.addEventListener('pointerdown', (e) => {
    if (e.target.closest('button')) return;
    if (!libre && doigts.size) return;
    if (!doigts.size) bouge = 0;
    doigts.set(e.pointerId, { x: e.clientX, y: e.clientY, t: e.timeStamp }); s.debut = 0; s.elan = 0;
    try { place.setPointerCapture(e.pointerId); } catch { /* un pointeur d'essai */ }
  });
  place.addEventListener('pointermove', (e) => {
    const d = doigts.get(e.pointerId); if (!d) return;
    const autre = [...doigts].find(([id]) => id !== e.pointerId)?.[1], x = e.clientX - d.x, y = e.clientY - d.y;
    if (autre) {
      const avant = Math.hypot(d.x - autre.x, d.y - autre.y) || 1, apres = Math.hypot(e.clientX - autre.x, e.clientY - autre.y);
      approcher((s.pres * apres) / avant, (e.clientX + autre.x) / 2, (e.clientY + autre.y) / 2); s.dx += x / 2; s.dy += y / 2; borner(); bouge = 99;
    } else {
      const tourne = ((x / serrer(place.clientWidth, 200, 620)) * TOUR * 0.9) / Math.sqrt(s.pres), dt = Math.max(0.004, (e.timeStamp - d.t) / 1000);   // (d'un bord à l'autre : presque un tour)
      s.angle += tourne; s.elan = serrer(s.elan * 0.6 + (tourne / dt) * 0.4, -9, 9); bouge += Math.abs(x) + Math.abs(y);
      if (libre) { s.haut += ((y / place.clientHeight) * 2.6) / Math.sqrt(s.pres); borner(); }
    }
    d.x = e.clientX; d.y = e.clientY; d.t = e.timeStamp;
    if (bouge > 8) place.classList.add('touchee');
    demander(s);
  });
  const lacher = (e) => {
    const d = doigts.get(e.pointerId); if (!d) return;
    doigts.delete(e.pointerId);
    if (e.type === 'pointercancel' || e.timeStamp - d.t > 90 || doigts.size || sobre()) s.elan = 0;
    if (e.type === 'pointerup' && !doigts.size && bouge <= 8) {
      s.elan = 0;
      if (toucher) { toucher(); return; }
      if (libre && e.timeStamp - avantDernier < 300) { if (s.pres > 1.05) { s.pres = 1; borner(); } else approcher(3, e.clientX, e.clientY); avantDernier = 0; } else avantDernier = e.timeStamp;
    }
    demander(s);
  };
  place.addEventListener('pointerup', lacher); place.addEventListener('pointercancel', lacher);
  if (libre) place.addEventListener('wheel', (e) => { e.preventDefault(); approcher(s.pres * Math.exp(-e.deltaY * 0.002), e.clientX, e.clientY); demander(s); }, { passive: false });
  place.addEventListener('keydown', (e) => {
    if (e.target !== place) return;
    const [x, y] = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, libre ? 1 : 0], ArrowDown: [0, libre ? -1 : 0] }[e.key] || [0, 0];
    if (toucher && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); toucher(); return; }
    if (!x && !y) return;
    e.preventDefault(); s.debut = 0; s.elan = 0; s.angle += (x * TOUR) / 24; s.haut += y * 0.08; borner(); place.classList.add('touchee'); demander(s);
  });
}

/** La troupe en grand, par-dessus la fiche. */
function enGrand(s, fiche) {
  const n = document.createElement('div'), titre = fiche.dataset.titre;
  n.className = 'tournette tournette-grande'; n.tabIndex = -1; n.setAttribute('role', 'dialog'); n.setAttribute('aria-modal', 'true'); n.setAttribute('aria-label', titre);
  n.innerHTML = `<h2>${titre}</h2><button class="icon-btn" type="button" aria-label="${txt('Fermer')}">${iconeSVG('fermer', 22)}</button><small>${txt('Glisse dans tous les sens, écarte deux doigts pour approcher')}</small>`;
  const taille = new ResizeObserver(() => demander(s));
  const fermer = () => {
    taille.disconnect(); removeEventListener('keydown', echap, true); n.remove();
    const place = fiche.isConnected ? fiche : document.querySelector(`.tournette[data-tour="${s.nom}"]`);
    if (place) { poser(s, place); place.focus({ preventScroll: true }); }
  };
  const echap = (e) => { if (e.key !== 'Escape') return; e.preventDefault(); e.stopImmediatePropagation(); fermer(); };
  n.querySelector('button').addEventListener('click', fermer); addEventListener('keydown', echap, true);
  document.body.append(n); poser(s, n); suivre(s, n, { libre: true }); taille.observe(n); n.focus({ preventScroll: true });
}

/** Anime la scène posée dans `racine`, s'il y en a une ; `encore` : la même fiche, redessinée. */
export async function animerTournette(racine, encore = false) {
  const fiche = racine && racine.querySelector ? racine.querySelector('.tournette') : null;
  if (!fiche) return;
  const { tour: nom } = fiche.dataset, reprise = scene3d?.nom === nom;
  if (!reprise) {
    try {
      if (enCours?.nom !== nom) enCours = { nom, promesse: ouvrir(nom) };
      const prete = await enCours.promesse;
      if (scene3d !== prete) { if (scene3d) { clearInterval(scene3d.guet); scene3d.vue.ranger(); } scene3d = prete; guetterLeDepart(prete); }
    } catch { return; } finally { if (enCours?.nom === nom) enCours = null; }   // sans réseau, sans 3D : le portrait reste
    if (!fiche.isConnected) return;
  }
  const s = scene3d;
  poser(s, fiche); suivre(s, fiche, { toucher: () => enGrand(s, fiche) });
  if (!(encore && reprise)) { s.angle = DEPART; if (!sobre()) { s.debut = performance.now(); s.angle -= 1.9; } }
}
