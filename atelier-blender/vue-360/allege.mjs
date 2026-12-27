// allege.mjs <dossier des modèles> [noms…] : ajoute à chaque modèle (sauf les arbres, qui ont le leur) une seconde liste
// de facettes, deux à trois fois plus courte, pour quand on le voit de loin. Mêmes sommets, même image : le fichier
// ne grossit que d'un dixième. Demande meshoptimizer (npm i meshoptimizer ; MESHOPT=son dossier).
import fs from 'node:fs'; import zlib from 'node:zlib'; import path from 'node:path'; import { pathToFileURL } from 'node:url';
import { demeler } from '../../jeu/js/modele360.js';
const { MeshoptSimplifier: S } = await import(pathToFileURL(path.join(process.env.MESHOPT || 'node_modules/meshoptimizer', 'index.js')).href); await S.ready;
const [dossier, ...noms] = process.argv.slice(2), registre = JSON.parse(fs.readFileSync(`${dossier}/modeles.json`)), PART = +(process.env.PART || 0.12), ECART = +(process.env.ECART || 0.0032);
for (const nom of noms.length ? noms : Object.keys(registre)) {
  const r = registre[nom]; if (r.vent || registre[`${nom}-loin`] || nom.endsWith('-loin') || r.i < 9000) continue;
  const brut = zlib.inflateSync(fs.readFileSync(`${dossier}/${nom}.bin`)).subarray(0, 10 * r.n + 3 * r.i), m = demeler(brut, { n: r.n, i: r.i });
  const P = new Float32Array(r.n * 3), U = new Float32Array(r.n * 2);
  for (let i = 0; i < r.n; i++) { for (let c = 0; c < 3; c++) P[i * 3 + c] = r.min[c] + m.places[i * 4 + c] / 65535 * (r.max[c] - r.min[c]); for (let c = 0; c < 2; c++) U[i * 2 + c] = m.points[i * 2 + c] / 65535; }
  const [f, e] = S.simplifyWithAttributes(new Uint32Array(m.facettes), P, 3, U, 2, [0.5, 0.5], null, Math.floor(r.i * PART / 3) * 3, ECART, ['Prune']);
  const d = Buffer.alloc(f.length * 3); let avant = 0;
  for (let i = 0; i < f.length; i++) { const x = f[i] - avant, z = x < 0 ? -2 * x - 1 : 2 * x; avant = f[i]; d[i] = z & 255; d[f.length + i] = (z >> 8) & 255; d[2 * f.length + i] = z >> 16; }
  const tout = zlib.deflateSync(Buffer.concat([brut, d]), { level: 9 }), ancien = fs.statSync(`${dossier}/${nom}.bin`).size;
  fs.writeFileSync(`${dossier}/${nom}.bin`, tout); r.loin = f.length;
  console.log(nom, r.i / 3, '->', f.length / 3, `(${(100 * f.length / r.i).toFixed(0)} %) écart ${(e * 100).toFixed(2)} % · ${(ancien / 1024).toFixed(0)} -> ${(tout.length / 1024).toFixed(0)} ko`);
}
for (const [nom, r] of Object.entries(registre)) if (r.poids) r.poids = ['.bin', '.webp', '-ombre.webp', '-loin.bin'].reduce((t, q) => t + (fs.existsSync(`${dossier}/${nom}${q}`) ? fs.statSync(`${dossier}/${nom}${q}`).size : 0), 0);
fs.writeFileSync(`${dossier}/modeles.json`, JSON.stringify(registre));
