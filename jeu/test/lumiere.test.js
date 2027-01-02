// La lumière du jour (js/lumiere.js) : le ciel se raccorde, reste attaché à la
// carte, ne se confond jamais avec le brouillard, et coûte trois fois rien.
import { readFileSync } from 'node:fs';
import { LUMIERE, Lumiere, cielDuJour, nuageEn, peindreLumiere } from '../js/lumiere.js';
import { BROUILLARD } from '../js/render.js';

let rates = 0;
const check = (nom, ok, detail = '') => { console.log(`[ ${ok ? ' ok ' : 'FAIL'} ] ${nom}${detail ? ` — ${detail}` : ''}`); if (!ok) rates++; };
const lire = (f) => readFileSync(new URL(`../${f}`, import.meta.url), 'utf8');

const ciel = cielDuJour(), N = Math.sqrt(ciel.length), PERIODE = N * 44;
const part = (f) => ciel.filter(f).length / ciel.length;
console.log('--- Le ciel ---');
check('le soleil domine : la moitié de la carte au moins en pleine lumière, des nuages quand même',
  part((v) => v < 0.05) > 0.5 && part((v) => v > 0.5) > 0.12, `${Math.round(part((v) => v < 0.05) * 100)} % au soleil, ${Math.round(part((v) => v > 0.5) * 100)} % sous un nuage`);
check('chaque partie a le même ciel', cielDuJour().every((v, i) => v === ciel[i]));
const pts = Array.from({ length: 200 }, (_, i) => [i * 137.3 - 4000, i * 71.9 - 2500]);
check('il se raccorde bord à bord, coordonnées négatives comprises',
  pts.every(([x, y]) => Math.abs(nuageEn(ciel, x, y) - nuageEn(ciel, x + PERIODE, y - PERIODE)) < 1e-6));
check('des ombres molles : jamais de bord franc en dix pixels',
  pts.every(([x, y]) => Math.abs(nuageEn(ciel, x, y) - nuageEn(ciel, x + 10, y)) < 0.2));
check('le vent pousse les nuages du côté où tombent les ombres (vers la droite)',
  LUMIERE.vent[0] > 0 && pts.every(([x, y]) => Math.abs(nuageEn(ciel, x, y, 0) - nuageEn(ciel, x + LUMIERE.vent[0] * 30, y + LUMIERE.vent[1] * 30, 30)) < 1e-6));

console.log('--- Le voile ---');
const L = 40, H = 60, vue = { left: 300, top: 200, right: 780, bottom: 920 };
const voile = peindreLumiere(new Uint8ClampedArray(L * H * 4), L, H, ciel, vue, 0);
const alphas = Array.from({ length: L * H }, (_, i) => voile[i * 4 + 3]);
check('nulle part aussi sombre qu’une case oubliée : on ne prend pas un nuage pour le brouillard',
  LUMIERE.ombre[3] + LUMIERE.bord * (1 - LUMIERE.ombre[3]) < (BROUILLARD.explore / 255) * 0.8 && LUMIERE.ombre[3] < (BROUILLARD.explore / 255) * 0.6 && Math.max(...alphas) < BROUILLARD.explore * 0.8, `${Math.max(...alphas)} contre ${BROUILLARD.explore}`);
check('au soleil un voile d’or, sous le nuage un voile bleu', (() => {
  let or = 0, bleu = 0;
  for (let y = 20; y < 40; y++) for (let x = 10; x < 30; x++) {
    const o = (y * L + x) * 4, c = nuageEn(ciel, 300 + (x + 0.5) * 12, 200 + (y + 0.5) * 12);
    if (c < 0.01) { if (!(voile[o] > voile[o + 2])) return false; or++; }
    if (c > 0.9) { if (!(voile[o] < voile[o + 2])) return false; bleu++; }
  }
  const nuit = peindreLumiere(new Uint8ClampedArray(4 * 9), 3, 3, new Float32Array(ciel.length).fill(1), vue, 0), jour = peindreLumiere(new Uint8ClampedArray(4 * 9), 3, 3, new Float32Array(ciel.length), vue, 0);
  return or + bleu > 0 && nuit[16] < nuit[18] && jour[16] > jour[18] && jour[19] < nuit[19];
})());
{
  // La caméra glisse : le nuage reste sur la carte.
  const pas = (vue.right - vue.left) / L, decale = { ...vue, left: vue.left + 5 * pas, right: vue.right + 5 * pas };
  check('attaché à la carte : la caméra passe dessous', Math.abs(nuageEn(ciel, vue.left + 10.5 * pas, 500) - nuageEn(ciel, decale.left + 5.5 * pas, 500)) < 1e-9);
}

console.log('--- Dans le jeu ---');
{
  const appels = [], g = { createImageData: (l, h) => ({ data: new Uint8ClampedArray(l * h * 4) }), putImageData: () => {} };
  const doc = { createElement: () => ({ width: 0, height: 0, getContext: () => g }) };
  const ctx = { save() {}, restore() {}, setTransform() {}, drawImage: (...a) => appels.push(a.slice(1)) };
  const lum = new Lumiere(doc), carte = { w: 2000, h: 2000 };
  lum.poser(ctx, 1170, 2532, { left: 100, top: 100, right: 490, bottom: 944 }, 3, carte);
  check('un seul dessin par image, sur tout l’écran', appels.length === 1 && appels[0].slice(4).join() === '0,0,1170,2532', JSON.stringify(appels[0]));
  appels.length = 0; lum.poser(ctx, 1000, 1000, { left: -100, top: -200, right: 900, bottom: 800 }, 3, carte);
  check('rien au-delà du bord de la carte', appels.length === 1 && appels[0].slice(4).join() === '100,200,900,800', JSON.stringify(appels[0]));
  appels.length = 0; lum.poser(ctx, 1000, 1000, { left: 3000, top: 0, right: 4000, bottom: 1000 }, 3, carte);
  check('carte hors de l’écran : aucun dessin', appels.length === 0);
  const t0 = performance.now(); for (let i = 0; i < 200; i++) lum.poser(ctx, 1170, 2532, { left: i, top: i, right: i + 390, bottom: i + 844 }, i / 60, carte);
  const ms = (performance.now() - t0) / 200;
  check('moins de deux millisecondes de calcul par image', ms < 2, `${ms.toFixed(2)} ms`);
}
const rendu = lire('js/render.js');
check('posée sur le monde, sous le brouillard ; la finesse « Légère » s’en passe',
  /this\.eclairer\(view\);[^\n]*\n\s*this\.drawFog\(\);/.test(rendu) && /eclairer\(view\) \{\n\s*if \(!this\.eauVive\) return;/.test(rendu));
check('gardée hors ligne', lire('sw.js').includes("'./js/lumiere.js'"));

console.log(rates ? `\n${rates} échec(s)` : '\nTout est bon.');
process.exit(rates ? 1 : 0);
