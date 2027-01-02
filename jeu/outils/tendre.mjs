// Un modèle de la vue à 360°, « tendu » : la même forme écrite plus court, pour la page partagée, qui n'a que 256 Mio (outils/artefact.mjs).
// Relu par `detendre`, js/modele360.js : tout ce qui s'y devine s'y devine ici de la même façon, par les mêmes fonctions.
import zlib from 'node:zlib';
import { demeler, devinerPoints, enMetres, voisinsDe } from '../js/modele360.js';

const zigzag = (d) => (d < 0 ? -2 * d - 1 : 2 * d);
/** Des nombres (chacun sous 2 ** (8 × k)) en k suites d'octets : les faibles, puis les forts. */
const suites = (t, k) => { const n = t.length, b = Buffer.alloc(k * n); for (let i = 0; i < n; i++) for (let q = 0; q < k; q++) b[q * n + i] = (t[i] >>> (8 * q)) & 255; return b; };

/** `octets` : le fichier `.bin` ; `r` : sa ligne du registre. Rend `{ octets, tendu }` ; `tendu`, à ajouter à sa ligne, est aussi le pas des places : 4, un centième de la taille d'un homme, ou 1 pour ce qui bouge. */
export function tendre(octets, r) {
  const o = zlib.inflateSync(octets), { n, i: m, loin = 0, os = 0 } = r, tendu = os ? 1 : 4, { places, points, facettes: T, legeres: L } = demeler(o, r);
  const P = new Int32Array(3 * n), U = new Int32Array(n), V = new Int32Array(n);
  for (let i = 0; i < n; i++) { for (let c = 0; c < 3; c++) P[3 * i + c] = tendu * Math.min(Math.floor(8191 / tendu), Math.round(places[4 * i + c] * 8191 / 65535 / tendu)); U[i] = Math.round(points[2 * i] * 4095 / 65535); V[i] = Math.round(points[2 * i + 1] * 4095 / 65535); }
  const { connu, cas } = voisinsDe(T, m, n), vus = new Map(), qui = [], recul = new Int32Array(n), ecarts = [[], [], []];
  for (let i = 0; i < n; i++) {
    const cle = (P[3 * i] * 8192 + P[3 * i + 1]) * 8192 + P[3 * i + 2], deja = vus.get(cle);
    if (deja !== undefined) { recul[i] = qui.length - deja; continue; }
    const de = connu[i] >= 0 ? connu[i] : qui.length ? qui.at(-1) : -1;
    for (let c = 0; c < 3; c++) ecarts[c].push(zigzag((P[3 * i + c] - (de < 0 ? 0 : P[3 * de + c])) / tendu));
    vus.set(cle, qui.length); qui.push(i);
  }
  const images = [0, 1, 2].map(() => [[], []]);
  devinerPoints(T, m, enMetres(P, r), U, V, (v, k, u, w) => { images[k][0].push(zigzag(U[v] - u)); images[k][1].push(zigzag(V[v] - w)); });
  // La liste de loin : ses facettes tirées de la grande, une par bit ; les autres, rangées. Un rempart y prend ses pièces au numéro : la sienne est recopiée.
  const court = loin && !r.loins;
  const tourne = (a, b, c) => (a < b && a < c ? [a, b, c] : b < c ? [b, c, a] : [c, a, b]), rang = new Map(), carte = Buffer.alloc(court ? Math.ceil(m / 24) : 0), autres = [];
  if (court) for (let t = 0; t < m; t += 3) rang.set(tourne(T[t], T[t + 1], T[t + 2]).join(), t / 3);
  if (court) for (let t = 0; t < loin; t += 3) { const f = tourne(L[t], L[t + 1], L[t + 2]), k = rang.get(f.join()); if (k === undefined) autres.push(f); else { carte[k >> 3] |= 1 << (k & 7); rang.delete(f.join()); } }
  autres.sort((x, y) => x[0] - y[0] || x[1] - y[1] || x[2] - y[2]);
  const miennes = [autres.map((f, i) => f[0] - (i ? autres[i - 1][0] : 0)), autres.map((f) => f[1] - f[0]), autres.map((f) => f[2] - f[0])].flat();
  const tete = Buffer.alloc(8); tete.writeUInt32LE(qui.length, 0); tete.writeUInt32LE(autres.length, 4);
  const brut = Buffer.concat([tete, o.subarray(10 * n, 10 * n + 3 * m + (os ? 11 * n : 0)), carte, r.loins ? o.subarray(10 * n + 3 * m + (os ? 11 * n : 0)) : suites(miennes, 3), suites(recul, 3), ...ecarts.map((e) => suites(e, 2)), ...images.flatMap(([u, v]) => [suites(u, 2), suites(v, 2)])]);
  if (images.some(([u], k) => u.length !== cas[k])) throw new Error('sommets mal comptés');
  return { octets: zlib.deflateSync(brut, { level: 9, memLevel: 9 }), tendu };
}
