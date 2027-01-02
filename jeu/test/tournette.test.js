// Les troupes qu'on fait tourner du doigt : ce qui est livré (assets/tours) et ce que le code annonce (js/tournette.js).
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { TOURS, IMAGES_DU_TOUR, tourDe } from '../js/tournette.js';
import { deplier } from '../js/troupe3d.js';
import { CIVILISATIONS } from '../js/config.js';

const JEU = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), lire = (f) => fs.readFileSync(path.join(JEU, f), 'utf8');
let echecs = 0;
const check = (quoi, ok, detail = '') => { console.log(`[${ok ? '  ok  ' : ' FAIL '}] ${quoi}${detail ? ` — ${detail}` : ''}`); if (!ok) echecs++; };

const dossier = path.join(JEU, 'assets/tours'), livres = fs.existsSync(dossier) ? fs.readdirSync(dossier) : [], voulus = [...TOURS].flatMap((n) => [`${n}.json`, ...IMAGES_DU_TOUR.map((i) => `${n}-${i}.webp`)]);
check('chaque troupe annoncée a son modèle et ses trois images, et rien ne traîne', livres.sort().join() === voulus.sort().join(), livres.join(', '));
const portraits = new Set(Object.values(CIVILISATIONS).flatMap((c) => Object.values(c.portraits)).map(tourDe).filter(Boolean));
check('chacune est bien une troupe du jeu, reconnue à son portrait', [...TOURS].every((n) => portraits.has(n)), [...TOURS].filter((n) => !portraits.has(n)).join(', '));
check('une troupe sans modèle, ou sans portrait, garde sa fiche d’avant', tourDe('assets/portrait-inconnu.webp') === null && tourDe(null) === null);

for (const nom of TOURS) {
  const fichier = path.join(dossier, `${nom}.json`); if (!fs.existsSync(fichier)) continue;
  const d = await deplier(JSON.parse(fs.readFileSync(fichier, 'utf8'))), haut = d.ix.reduce((a, b) => Math.max(a, b), 0), vus = new Uint8Array(d.sommets); for (const i of d.ix) vus[i] = 1;
  check(`${nom} : ses formes se défont, chaque facette tient à de vrais sommets, aucun ne sert à rien`, d.ix.length === d.triangles * 3 && haut === d.sommets - 1 && vus.every(Boolean), `${d.triangles} facettes, ${d.sommets} sommets`);
  // Debout sur le sol, à taille d'homme (ou de géant), l'arme levée comprise.
  let z = [Infinity, -Infinity]; for (let i = 0; i < d.sommets; i++) { const q = (d.v[i * 5 + 2] / 65535) * d.cote + d.bas[2]; z = [Math.min(z[0], q), Math.max(z[1], q)]; }
  check('… debout sur son socle, à sa taille', z[0] > -0.4 && z[0] < 0.05 && z[1] > 1.4 && z[1] < 4, z.map((q) => q.toFixed(2)).join(' à '));
  let longs = 0; for (let i = 0; i < d.brins; i++) { let l = 0; for (let j = 0; j < 3; j++) l += Math.hypot(...[0, 1, 2].map((a) => d.points[i * 12 + j * 3 + 3 + a] - d.points[i * 12 + j * 3 + a])); if ((l / 65535) * d.cote > 0.5) longs++; }
  check('… ses poils sont des poils : aucun ne file à travers la scène', longs === 0 && d.brins < 130000, `${d.brins} poils, ${longs} trop longs`);
  const images = IMAGES_DU_TOUR.map((i) => fs.readFileSync(path.join(dossier, `${nom}-${i}.webp`)));
  const cotes = images.map((o) => (o.toString('latin1', 0, 4) === 'RIFF' && o.toString('latin1', 8, 16) === 'WEBPVP8 ' && o.readUInt32LE(4) + 8 === o.length ? [o.readUInt16LE(26) & 0x3fff, o.readUInt16LE(28) & 0x3fff] : [0, 1]));
  check('… ses images sont entières, carrées, et tiennent dans la mémoire d’un téléphone', cotes.every(([l, h]) => l === h && l >= 512 && l <= 2048), cotes.map((c) => c.join(' × ')).join(', '));
  const poids = fs.statSync(fichier).size + images.reduce((n, o) => n + o.length, 0);
  check('… et le tout reste léger', poids < 5e6, `${(poids / 1e6).toFixed(1)} Mo`);
}
const sw = lire('sw.js');
check('le jeu garde chaque troupe une fois ouverte, et une mise à jour ne la jette pas', /const TOURS = 'aem-tours-\d+'/.test(sw) && /k !== TOURS/.test(sw) && sw.includes("'/assets/tours/') ? TOURS") && sw.includes("'./js/tournette.js'") && sw.includes("'./js/troupe3d.js'"));
check('three.js ne se charge qu’en ouvrant une fiche', !sw.includes('trois-fiche') && lire('js/tournette.js').includes("import('./troupe3d.js')") && !/^import .*troupe3d/m.test(lire('js/tournette.js')));
console.log(echecs ? `\n❌ ${echecs} échec(s)` : '\n✅ Les troupes tournent');
process.exit(echecs ? 1 : 0);
