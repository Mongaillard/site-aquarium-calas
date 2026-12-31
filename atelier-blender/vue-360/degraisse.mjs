// degraisse.mjs <dossier des modèles> <noms…> : un modèle trop lourd perd les facettes qu'on ne voit pas, même de près
// (un crâne sculpté en a dix fois trop). La forme bouge d'au plus ECART mètres. À passer avant allege.mjs, qui refait la liste de loin.
// SEUIL : on ne touche pas aux pièces plus légères (en facettes). PART : ce qu'on garde au moins.
// MENU (mètres) : les objets d'un seul tenant plus petits que cela — les têtes de clous d'un rempart — s'en vont. Même MESHOPT qu'allege.mjs.
// ROC (mètres) : l'écart permis aux seules pierres (des objets trapus, d'une main à un mètre) ; une tuile, elle, se troue dès deux centimètres.
import fs from 'node:fs'; import zlib from 'node:zlib'; import path from 'node:path'; import { pathToFileURL } from 'node:url';
import { demeler } from '../../jeu/js/modele360.js';
const { MeshoptSimplifier: S } = await import(pathToFileURL(path.join(process.env.MESHOPT || 'node_modules/meshoptimizer', 'index.js')).href); await S.ready;
const [dossier, ...noms] = process.argv.slice(2), registre = JSON.parse(fs.readFileSync(`${dossier}/modeles.json`));
const ECART = +(process.env.ECART || 0.008), SEUIL = +(process.env.SEUIL || 6000), PART = +(process.env.PART || 0.25), MENU = +(process.env.MENU || 0), ROC = +(process.env.ROC || 0), FINS = [8191, 8191, 8191, 4095, 4095];
/** Les objets d'un seul tenant : pour chaque facette, la boîte du sien. Deux sommets à la même place n'en font qu'un : les coutures de l'image ne coupent pas un objet. */
function objets(tout, places, P) {
  const ici = new Map(), chef = new Map(), tete = (i) => { while (chef.has(i)) i = chef.get(i); return i; };
  const id = (v) => { const c = `${places[v * 4]},${places[v * 4 + 1]},${places[v * 4 + 2]}`; if (!ici.has(c)) ici.set(c, v); return ici.get(c); }, l = Array.from(tout, id);
  for (let i = 0; i < l.length; i += 3) for (const q of [1, 2]) { const a = tete(l[i]), b = tete(l[i + q]); if (a !== b) chef.set(a, b); }
  const boites = new Map();
  for (const v of new Set(l)) { const t = tete(v), b = boites.get(t) || [1e9, 1e9, 1e9, -1e9, -1e9, -1e9]; boites.set(t, b); for (let c = 0; c < 3; c++) { b[c] = Math.min(b[c], P[v * 3 + c]); b[c + 3] = Math.max(b[c + 3], P[v * 3 + c]); } }
  for (const b of boites.values()) { b.cotes = [b[3] - b[0], b[4] - b[1], b[5] - b[2]].sort((x, y) => y - x); b.facettes = 0; }
  return (i) => boites.get(tete(l[i - i % 3]));
}
/** Les facettes, sans les menus objets, en deux parts : les pierres, et le reste. */
function trie(tout, places, P) {
  if (!MENU && !ROC) return [tout, new Uint32Array(0)];
  const de = objets(tout, places, P); for (let i = 0; i < tout.length; i += 3) de(i).facettes++;
  const pierre = ({ cotes: [a, b, c], facettes }) => ROC && facettes >= 24 && a < 1.1 && b > 0.2 && c > 0.1, garde = tout.filter((_, i) => de(i).cotes[0] >= MENU), sorte = objets(garde, places, P);
  for (let i = 0; i < garde.length; i += 3) sorte(i).facettes++;
  return [garde.filter((_, i) => !pierre(sorte(i))), garde.filter((_, i) => pierre(sorte(i)))];
}

for (const nom of noms) {
  const r = registre[nom], brut = zlib.inflateSync(fs.readFileSync(`${dossier}/${nom}.bin`)).subarray(0, 10 * r.n + 3 * r.i), m = demeler(brut, { n: r.n, i: r.i });
  const P = new Float32Array(r.n * 3), U = new Float32Array(r.n * 2);
  for (let i = 0; i < r.n; i++) { for (let c = 0; c < 3; c++) P[i * 3 + c] = r.min[c] + m.places[i * 4 + c] / 65535 * (r.max[c] - r.min[c]); for (let c = 0; c < 2; c++) U[i * 2 + c] = m.points[i * 2 + c] / 65535; }
  const allege = (tout, ecart, seuil) => (!tout.length || tout.length / 3 < seuil ? tout : S.simplifyWithAttributes(tout, P, 3, U, 2, [0.5, 0.5], null, Math.floor(tout.length * PART / 3) * 3, ecart, ['ErrorAbsolute'])[0]);
  const suite = [], pieces = {};
  for (const [n, [debut, nombre]] of Object.entries(r.pieces || { tout: [0, r.i] })) { const [reste, pierres] = nombre ? trie(new Uint32Array(m.facettes.subarray(debut, debut + nombre)), m.places, P) : [[], []], g = [...allege(reste, ECART, SEUIL), ...allege(pierres, ROC, 0)]; pieces[n] = [suite.length, g.length]; for (const x of g) suite.push(x); }
  // Les sommets restants, rangés comme convertit.py : dans l'ordre où les facettes s'en servent, chaque suite de nombres par écarts.
  const rang = new Int32Array(r.n).fill(-1), garde = [], t = suite.map((v) => { if (rang[v] < 0) { rang[v] = garde.length; garde.push(v); } return rang[v]; });
  const n = garde.length, N = t.length, o = Buffer.alloc(10 * n + 3 * N);
  for (let c = 0; c < 5; c++) { const de = c < 3 ? m.places : m.points, pas = c < 3 ? 4 : 2, k = c < 3 ? c : c - 3; let avant = 0;
    for (let i = 0; i < n; i++) { const v = Math.round(de[garde[i] * pas + k] * FINS[c] / 65535), x = v - avant, z = x < 0 ? -2 * x - 1 : 2 * x; avant = v; o[c * 2 * n + i] = z & 255; o[c * 2 * n + n + i] = z >> 8; } }
  for (let i = 0, haut = 0; i < N; i++) { const z = haut - t[i], d = 10 * n; if (t[i] === haut) haut++; o[d + i] = z & 255; o[d + N + i] = (z >> 8) & 255; o[d + 2 * N + i] = z >> 16; }
  console.log(nom, r.i / 3, '->', N / 3, 'facettes ·', r.n, '->', n, 'sommets');
  r.n = n; r.i = N; if (r.pieces) r.pieces = pieces; delete r.loin; delete r.loins; fs.writeFileSync(`${dossier}/${nom}.bin`, zlib.deflateSync(o, { level: 9 }));
}
fs.writeFileSync(`${dossier}/modeles.json`, JSON.stringify(registre));
