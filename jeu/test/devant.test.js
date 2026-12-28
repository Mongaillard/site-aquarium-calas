// devant.test.js — « passer derrière » (js/devant.js) : les cartes des hauteurs, et qui cache qui.
import fs from 'node:fs';
import { HAUTEURS, PAS_HAUTEUR } from '../js/hauteurs-planche.js';
import { cacheQuelqueChose, Devant, piedsDe, reliefDe } from '../js/devant.js';

let echecs = 0;
const check = (quoi, ok, detail = '') => { console.log(`[${ok ? '  ok  ' : 'ÉCHEC '}] ${quoi}${detail ? ` — ${detail}` : ''}`); if (!ok) echecs++; };
console.log('=== Passer derrière ===\n');

console.log('--- Les cartes ---');
const code = fs.readFileSync(new URL('../js/sprites.js', import.meta.url), 'utf8'), manque = [], mal = []; let n = 0;
for (const m of code.matchAll(/(\w+): (?:\{ \.\.\.)?bati\('assets\/(?:(solariens|orques|mages)\/)?([\w-]+)\.webp', (\d+), (\d+), ([\d.]+), (\d+), (\d+)\)/g)) {
  const [, cle, peuple = 'atlantes', , W, H, L] = m;
  if (['mur', 'portail', 'remparts'].includes(cle)) continue;   // ils ont leur propre rang (js/remparts-dessin.js)
  for (const nom of cle.startsWith('champ') || cle.startsWith('chantier') ? [0, 1, 2].map((k) => `${cle}-${k}`) : [cle]) {
    const p = HAUTEURS[peuple]?.[nom]; n++;
    if (!p) { manque.push(`${peuple}:${nom}`); continue; }
    if (p[2] !== Math.ceil(+L) || p[3] !== Math.ceil(H * L / W)) mal.push(`${peuple}:${nom}`);
  }
}
check('chaque bâtiment des quatre peuples a la sienne', n > 100 && !manque.length, `${n} cartes ${manque.slice(0, 5).join(', ')}`);
check('… à la taille de son image (sinon : relancer hauteurs.py)', !mal.length, mal.slice(0, 5).join(', '));
check('leurs planches sont là', Object.keys(HAUTEURS).every((p) => fs.existsSync(new URL(`../assets/hauteurs-${p}.webp`, import.meta.url))));

console.log('\n--- Qui cache qui ---');
// Un mur de 30 pixels de haut dont le pied est à la ligne 50, sur 40 de large ; devant lui, 10 lignes de dalles.
const large = 40, haut = 64, h = new Uint8Array(large * haut);
for (let y = 20; y < 50; y++) for (let x = 0; x < large; x++) h[y * large + x] = (50 - y) / PAS_HAUTEUR;
const c = piedsDe(h, large, [0, 0, large, haut]);
check('chaque pixel du mur a son pied au bas du mur', [20, 30, 46].every((y) => Math.abs(c.pieds[y * large + 5] - 50) <= PAS_HAUTEUR));
check('les dalles ne cachent personne', c.pieds[55 * large + 5] === 0);
const d = new Devant(); d.ajouter(c, null, 0, { cellW: 120, largeurMonde: 40 }, 100, 200, 40);
check('derrière le mur : caché', d.cache(120, 235, 200 + 40));
check('devant le mur : visible', !d.cache(120, 235, 200 + 55));
check('au pied du mur, contre lui : visible', !d.cache(120, 235, 200 + 48));
check('à côté : visible', !d.cache(160, 235, 200 + 40));
check('la grille grossière dit la même chose', cacheQuelqueChose(c, 0, 20, 30, 45, 40) && !cacheQuelqueChose(c, 0, 20, 30, 45, 55) && !cacheQuelqueChose(c, 0, 0, 30, 10, 40));
let peints = 0; const ctx = { drawImage: () => { peints++; } };
check('rien à repasser pour qui est devant, ou ailleurs : pas un coup de pinceau', !d.repasser(ctx, 110, 220, 130, 262, 262) && !d.repasser(ctx, 300, 220, 330, 262, 240) && peints === 0);
const r = reliefDe(c, { cellW: 120, cellH: 192, largeurMonde: 40, ancreX: 60, ancreY: 150 });
const sommet = Math.max(...r.hauts); let ligne = -1; r.hauts.forEach((v, i) => { if (v > 0) ligne = Math.floor(i / r.w); });
check('vu d’en haut (360°), le mur est à sa place et à sa hauteur', Math.abs(sommet - 30 / Math.cos(40 * Math.PI / 180) / 32) < 0.1 && Math.abs(r.z + ligne / r.D) <= 0.3, `${sommet.toFixed(2)} case de haut`);

console.log(echecs ? `\n❌ ${echecs} test(s) en échec` : '\n✅ Tous les tests passent');
process.exit(echecs ? 1 : 0);
