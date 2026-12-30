// ---------------------------------------------------------------------------
// Le personnage qu'on fait tourner du doigt, sur la fiche d'une troupe.
//
// Ce sont des photos : la troupe, en pied sur son socle, prise au studio tout
// autour (atelier-blender/scripts/tournette.py, réunies par tournette_monte.py).
// Le téléphone n'a rien à calculer : il montre celle qui répond à l'angle du
// doigt. Seules celles voisines de l'angle restent développées en mémoire.
// ---------------------------------------------------------------------------

import { lireFichier } from './chargement.js';
import { txt } from './langue.js';

/** Les troupes photographiées tout autour : leur nom d'atelier, celui de leur portrait. */
export const TOURS = new Set(['nor-guerrier']);
const TOUR = Math.PI * 2, GARDEES = 18, ENTREE = 1500, DEPART = 0.22;   // (de trois quarts : c'est là qu'une troupe se tient le mieux)

/** Le nom du tour d'une troupe d'après son portrait, ou `null` si elle n'en a pas. */
export function tourDe(portrait) {
  const m = /portrait-([\w-]+)\.\w+$/.exec(portrait || '');
  return m && TOURS.has(m[1]) ? m[1] : null;
}

/** La place de la scène dans la fiche : `portrait` y attend que les photos arrivent. */
export const htmlTournette = (nom, portrait, titre) => `
  <div class="tournette" data-tour="${nom}" tabindex="0" role="img" aria-label="${titre}">
    <img class="tournette-attente" src="${portrait}" alt="">
    <canvas aria-hidden="true"></canvas>
    <small>${txt('Glisse le doigt pour faire tourner')}</small>
  </div>`;

let derniere = { nom: '', photos: null, angle: DEPART };   // la dernière montrée : la fiche se redessine après chaque amélioration, sans tout reprendre

/** Anime la scène posée dans `racine`, s'il y en a une ; `encore` : la même fiche, redessinée. Elle s'arrête d'elle-même quand la fiche disparaît. */
export async function animerTournette(racine, encore = false) {
  const scene = racine && racine.querySelector ? racine.querySelector('.tournette') : null;
  if (!scene) return;
  const nom = scene.dataset.tour, reprise = derniere.nom === nom;
  if (!reprise) { try { derniere = { nom, photos: await lireFichier(`assets/tours/${nom}.json`, 'json'), angle: DEPART }; } catch { return; } }   // sans réseau : le portrait reste
  const { photos } = derniere;
  if (!scene.isConnected) return;
  const { largeur, hauteur, images } = photos, n = images.length, toile = scene.querySelector('canvas'), c = toile.getContext('2d');
  toile.width = largeur; toile.height = hauteur;
  const pretes = new Map(), enRoute = new Set(), boucle = (k) => ((k % n) + n) % n, ecart = (a, b) => { const d = Math.abs(a - b) % n; return Math.min(d, n - d); };
  const sobre = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let angle = encore && reprise ? derniere.angle : DEPART, elan = 0, doigt = null, montree = -1, image = 0, avant = 0, debut = 0;

  const developper = async (k) => {
    if (pretes.has(k) || enRoute.has(k)) return;
    enRoute.add(k);
    try {
      const brut = atob(images[k]), octets = new Uint8Array(brut.length);
      for (let i = 0; i < brut.length; i++) octets[i] = brut.charCodeAt(i);
      const photo = await createImageBitmap(new Blob([octets], { type: 'image/webp' }));
      if (!scene.isConnected) { photo.close(); return; }
      pretes.set(k, photo);
      if (pretes.size > GARDEES) {
        const loin = [...pretes.keys()].sort((a, b) => ecart(b, voulue()) - ecart(a, voulue()))[0];
        pretes.get(loin).close(); pretes.delete(loin);
      }
      demander();
    } catch { /* une photo abîmée : ses voisines la remplacent */ } finally { enRoute.delete(k); }
  };
  const voulue = () => boucle(Math.round((angle / TOUR) * n));
  const montrer = () => {
    const k = voulue(); derniere.angle = angle;
    // D'abord celle qu'il faut, puis ses voisines, du côté où l'on va.
    const sens = elan < 0 ? -1 : 1;
    for (const d of [0, sens, 2 * sens, -sens, 3 * sens, 4 * sens]) if (enRoute.size < 3) developper(boucle(k + d));
    let choix = -1;
    for (const p of pretes.keys()) if (choix < 0 || ecart(p, k) < ecart(choix, k)) choix = p;
    if (choix < 0 || choix === montree) return;
    montree = choix;
    c.clearRect(0, 0, largeur, hauteur); c.drawImage(pretes.get(choix), 0, 0);
    scene.classList.add('prete');
  };
  const pas = (t) => {
    image = 0;
    if (!scene.isConnected) { for (const p of pretes.values()) p.close(); pretes.clear(); return; }
    const dt = Math.min(0.05, (t - (avant || t)) / 1000); avant = t;
    if (debut) {   // il se présente : un quart de tour, qui ralentit jusqu'à sa place
      const u = Math.min(1, (t - debut) / ENTREE); angle = DEPART - 1.9 * (1 - u) ** 3;
      if (u >= 1) debut = 0;
    } else if (!doigt && elan) { angle += elan * dt; elan *= Math.exp(-dt * 3.2); if (Math.abs(elan) < 0.5) elan = 0; }
    montrer();
    if (debut || elan || montree !== voulue()) demander(); else avant = 0;
  };
  const demander = () => { image ||= requestAnimationFrame(pas); };

  // Un doigt qui va de côté le tourne ; de haut en bas, il fait défiler la fiche comme avant (touch-action, css/progression.css).
  scene.addEventListener('pointerdown', (e) => { doigt = { id: e.pointerId, x: e.clientX, t: e.timeStamp }; debut = 0; elan = 0; try { scene.setPointerCapture(e.pointerId); } catch { /* un pointeur d'essai */ } });
  scene.addEventListener('pointermove', (e) => {
    if (!doigt || e.pointerId !== doigt.id) return;
    const d = ((e.clientX - doigt.x) / Math.max(200, scene.clientWidth)) * TOUR * 0.9, dt = Math.max(0.004, (e.timeStamp - doigt.t) / 1000);   // (d'un bord à l'autre : presque un tour)
    angle += d; elan = Math.max(-9, Math.min(9, elan * 0.6 + (d / dt) * 0.4)); doigt.x = e.clientX; doigt.t = e.timeStamp;
    scene.classList.add('touchee'); demander();
  });
  const lacher = (e) => { if (!doigt || e.pointerId !== doigt.id) return; if (e.type === 'pointercancel' || e.timeStamp - doigt.t > 90 || sobre) elan = 0; doigt = null; demander(); };
  scene.addEventListener('pointerup', lacher); scene.addEventListener('pointercancel', lacher);
  scene.addEventListener('keydown', (e) => { const d = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (!d) return; e.preventDefault(); debut = 0; elan = 0; angle += (d * TOUR) / n; scene.classList.add('touchee'); demander(); });

  if (!sobre && !(encore && reprise)) { debut = performance.now(); angle = DEPART - 1.9; }
  demander();
}
