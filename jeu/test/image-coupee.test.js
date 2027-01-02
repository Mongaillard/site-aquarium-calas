// L'image coupée (js/image-coupee.js) : reconnaître des toiles vidées par le navigateur, et rien d'autre.
import { surveillerLImage, reparationPermise, noterLaReparation, repriseApresReparation, garderLeRepere, repereApresCoupure, REPOS } from '../js/image-coupee.js';

let echecs = 0;
const check = (quoi, ok, detail = '') => { console.log(`[${ok ? '  ok  ' : ' FAIL '}] ${quoi}${detail ? ` — ${detail}` : ''}`); if (!ok) echecs++; };

/** Un navigateur de papier : des toiles, un processus graphique qu'on coupe et qu'on relance, une horloge qu'on avance. */
function monde({ webgl = true } = {}) {
  const toiles = [], attentes = [], ecoutes = {};
  let vivant = true, sans3d = false, temps = 0, relues = 0;
  const doc = {
    visibilityState: 'visible',
    createElement() {
      const c = { plein: false, entendre: null, addEventListener: (_, f) => { c.entendre = f; }, getContext(genre) {
        if (genre === 'webgl') { c.gl = true; return webgl && vivant && !sans3d ? {} : null; }
        return { fillRect() { if (vivant) c.plein = true; }, getImageData() { relues++; if (!vivant) throw new Error('coupé'); return { data: [0, 0, 0, c.plein ? 255 : 0] }; } };
      } };
      toiles.push(c); return c;
    },
    addEventListener: (nom, f) => { (ecoutes[nom] ||= []).push(f); }, removeEventListener: (nom, f) => { ecoutes[nom] = ecoutes[nom].filter((x) => x !== f); },
  };
  const m = {
    doc, attendre: (f, ms) => attentes.push([temps + ms, f]), relues: () => relues,
    avancer(ms) { const fin = temps + ms; for (;;) { attentes.sort((a, b) => a[0] - b[0]); if (!attentes.length || attentes[0][0] > fin) break; const [t, f] = attentes.shift(); temps = t; f(); } temps = fin; },
    alarmer() { for (const c of toiles.filter((c) => c.gl && c.entendre)) { const f = c.entendre; c.entendre = null; f(); } },
    couper() { vivant = false; for (const c of toiles) c.plein = false; }, relancer() { vivant = true; }, bloquer(oui) { sans3d = oui; },
    evenement(nom) { for (const f of ecoutes[nom] || []) f(); },
  };
  return m;
}
const suivre = (m) => { let coupures = 0; const g = surveillerLImage({ surCoupure: () => coupures++, doc: m.doc, attendre: m.attendre }); return { g, n: () => coupures }; };

{
  const m = monde(), s = suivre(m);
  for (let i = 0; i < 600; i++) { s.g.image(i * 16 + 1); m.avancer(16); }
  check('tant que rien n’arrive, la toile témoin n’est jamais relue', m.relues() === 0 && s.n() === 0, `${m.relues()} lecture(s)`);
  m.couper(); m.alarmer(); m.avancer(2500);
  check('processus graphique mort : on attend qu’il revienne', s.n() === 0);
  m.relancer(); m.avancer(1500);
  check('… et dès qu’il repeint, la coupure est dite', s.n() === 1);
  m.couper(); m.relancer(); m.alarmer(); m.evenement('visibilitychange'); m.avancer(9000);
  check('… une seule fois', s.n() === 1);
}
{
  // Bloqué au lieu de tué : iOS met plus de trente secondes à le remplacer (essai de l'iPhone simulé, 30/12/2026 : l'alarme part, rien
  // ne se peint, aucune toile WebGL ne s'ouvre non plus) — et rien ne prévient quand il est enfin remplacé.
  const m = monde(), s = suivre(m);
  m.couper(); m.alarmer(); m.avancer(45000);
  check('processus graphique bloqué trois quarts de minute : on attend toujours', s.n() === 0);
  m.relancer(); m.avancer(6000);
  check('… et la coupure est dite dès qu’il est remplacé', s.n() === 1);
}
{
  const m = monde(), s = suivre(m);
  m.couper(); m.evenement('visibilitychange'); m.avancer(24 * 3600e3);
  check('un appareil qui ne repeint plus jamais : on finit par ne plus regarder', m.relues() < 400 && s.n() === 0, `${m.relues()} lecture(s) en un jour`);
}
{
  const m = monde(), s = suivre(m);
  m.alarmer(); m.bloquer(true); m.avancer(20000); m.bloquer(false); m.avancer(60000);
  m.couper(); m.relancer(); m.alarmer(); m.avancer(5000);
  check('l’alarme qu’on n’a pas pu reposer tout de suite l’est plus tard', s.n() === 1);
}
{
  const m = monde(), s = suivre(m);
  m.alarmer(); m.avancer(5000);
  check('une vue 3D perdue pour une autre raison : pas de fausse alerte', s.n() === 0);
  m.couper(); m.relancer(); m.alarmer(); m.avancer(5000);
  check('… et l’alarme, reposée, prévient encore', s.n() === 1);
}
{
  const m = monde({ webgl: false }), s = suivre(m);
  m.couper(); m.relancer(); m.evenement('visibilitychange'); m.avancer(500);
  check('sans WebGL, le retour à la page suffit à la voir', s.n() === 1);
  const m2 = monde({ webgl: false }), s2 = suivre(m2);
  s2.g.image(1000); m2.couper(); m2.relancer(); s2.g.image(6000); m2.avancer(500);
  check('… un long trou entre deux images aussi', s2.n() === 1);
  const m3 = monde(), s3 = suivre(m3);
  s3.g.arreter(); m3.couper(); m3.relancer(); m3.alarmer(); m3.evenement('visibilitychange'); m3.avancer(5000);
  check('arrêtée, elle ne dit plus rien', s3.n() === 0);
}
{
  const boite = new Map(), store = { getItem: (k) => boite.get(k) ?? null, setItem: (k, v) => boite.set(k, v), removeItem: (k) => boite.delete(k) };
  check('première réparation : permise', reparationPermise(1e12, store) && repriseApresReparation(store) === null);
  noterLaReparation({ x: 5, y: 6, zoom: 1, tour: true }, 1e12, store);
  const lue = repriseApresReparation(store);
  check('la page suivante sait quoi rouvrir, une seule fois', lue?.x === 5 && lue.tour === true && repriseApresReparation(store) === null);
  check('pas deux rechargements de suite', !reparationPermise(1e12 + REPOS - 1, store) && reparationPermise(1e12 + REPOS, store));
  garderLeRepere({ x: 7, tour: true }, 1e12, store);
  const vu = repereApresCoupure(1e12 + 9000, store);
  check('la page tuée net : la suivante sait aussi quoi rouvrir, une seule fois', vu?.x === 7 && vu.tour && vu.coupee === true && repereApresCoupure(1e12 + 9000, store) === null);
  garderLeRepere({ x: 7 }, 1e12, store);
  check('… mais pas longtemps après', repereApresCoupure(1e12 + 61000, store) === null);
  garderLeRepere({ x: 7 }, 1e12, store); garderLeRepere(null, 1e12, store);
  check('… ni une partie qui ne s’enregistre pas', repereApresCoupure(1e12, store) === null);
  const muet = { getItem() { throw new Error('refusé'); }, setItem() { throw new Error('refusé'); } };
  check('un appareil qui ne retient rien ne fait rien casser', noterLaReparation({}, 1, muet) === false && repriseApresReparation(muet) === null && repriseApresReparation(null) === null && repereApresCoupure(1, muet) === null && garderLeRepere({}, 1, muet) === undefined);
}
console.log(echecs ? `\n${echecs} échec(s)` : '\n✅ Image coupée : tous les tests passent');
process.exit(echecs ? 1 : 0);
