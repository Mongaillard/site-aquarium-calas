// allege.mjs <dossier des modèles> [noms…] : ajoute à chaque modèle (sauf les arbres, qui ont le leur) une seconde liste
// de facettes, deux à trois fois plus courte (une troupe, `troupe` : trois fois, on en voit deux cents à la fois), pour quand on le voit de loin. Mêmes sommets, même image : le fichier
// ne grossit que d'un dixième. Une bête, une troupe (`os`) garde ses os : la seconde liste vient tout au bout. Demande meshoptimizer (npm i meshoptimizer ; MESHOPT=son dossier).
import fs from 'node:fs'; import zlib from 'node:zlib'; import path from 'node:path'; import { pathToFileURL } from 'node:url';
import { decodeGestes, demeler } from '../../jeu/js/modele360.js';
const { MeshoptSimplifier: S } = await import(pathToFileURL(path.join(process.env.MESHOPT || 'node_modules/meshoptimizer', 'index.js')).href); await S.ready;
const [dossier, ...noms] = process.argv.slice(2), registre = JSON.parse(fs.readFileSync(`${dossier}/modeles.json`));
// Des dalles à demi enfouies sous le sable : un sol un peu trop allégé les laisserait percer, noires.
const DELICATS = { archerie: 0.001, caserne: 0.0018, ecurie: 0, 'solariens-archerie': 0.0012, 'solariens-temple': 0 };   // 0 : entier à toute distance

/**
 * L'allègement mange les pièces minces — palmes, feuilles, haubans : celles qui ont perdu près de la moitié de leur
 * surface sont rendues entières, les plus voyantes d'abord (surface par facette), tant que la liste tient sous `limite`.
 */
function rends(tout, reste, places, P, limite, troupe) {
  const n = places.length / 4, chef = new Int32Array(n).map((_, i) => i), ici = new Map();
  const tete = (i) => { while (chef[i] !== i) i = chef[i] = chef[chef[i]]; return i; }, unir = (a, b) => { a = tete(a); b = tete(b); if (a !== b) chef[a] = b; };
  for (let i = 0; i < n; i++) { const c = `${places[i * 4]},${places[i * 4 + 1]},${places[i * 4 + 2]}`; if (ici.has(c)) unir(i, ici.get(c)); else ici.set(c, i); }
  for (let i = 0; i < tout.length; i += 3) { unir(tout[i], tout[i + 1]); unir(tout[i], tout[i + 2]); }
  const aire = (l, i) => { const [a, b, c] = [l[i] * 3, l[i + 1] * 3, l[i + 2] * 3], u = [0, 1, 2].map((k) => P[b + k] - P[a + k]), v = [0, 1, 2].map((k) => P[c + k] - P[a + k]); return Math.hypot(u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]) / 2; };
  // Une lame aplatie garde sa surface et disparaît par la tranche : pour une troupe, on regarde aussi ce qu'une pièce montre de face, de côté et du dessus.
  const vue = (l) => { const v = [0, 0, 0]; for (let i = 0; i < l.length; i += 3) { const [a, b, c] = [l[i] * 3, l[i + 1] * 3, l[i + 2] * 3], p = [0, 1, 2].map((k) => P[b + k] - P[a + k]), q = [0, 1, 2].map((k) => P[c + k] - P[a + k]); for (let k = 0; k < 3; k++) v[k] += Math.abs(p[(k + 1) % 3] * q[(k + 2) % 3] - p[(k + 2) % 3] * q[(k + 1) % 3]) / 2; } return v; };
  const aplatie = (q) => { if (!troupe || q.avant < 0.01 || q.tout.length > 1350) return false; const a = vue(q.tout), b = vue(q.reste); return a.some((x, k) => b[k] < 0.7 * x); };
  const pieces = new Map(), piece = (l, i) => { const t = tete(l[i]); let q = pieces.get(t); if (!q) pieces.set(t, q = { avant: 0, apres: 0, tout: [], reste: [] }); return q; };
  for (let i = 0; i < tout.length; i += 3) { const q = piece(tout, i); q.avant += aire(tout, i); q.tout.push(tout[i], tout[i + 1], tout[i + 2]); }
  for (let i = 0; i < reste.length; i += 3) { const q = piece(reste, i); q.apres += aire(reste, i); q.reste.push(reste[i], reste[i + 1], reste[i + 2]); }
  let total = reste.length;
  for (const q of [...pieces.values()].filter((x) => x.apres < 0.55 * x.avant || aplatie(x)).sort((a, b) => b.avant / b.tout.length - a.avant / a.tout.length)) {
    if (total + q.tout.length - q.reste.length > limite) break;
    total += q.tout.length - q.reste.length; q.reste = q.tout;
  }
  return Uint32Array.from([...pieces.values()].flatMap((q) => q.reste));
}

/**
 * Les sommets les plus avancés dans chaque direction, posture de repos et gestes compris : une pointe de lance, le bout d'une
 * crosse, une main tendue ne pèsent rien, mais la silhouette tient à eux.
 */
function bouts(P, r, m, gestes) {
  const n = P.length / 3, garde = new Uint8Array(n), X = P.slice(), par = r.os * 12, images = gestes.length / par;
  const retiens = (N) => {
    for (let d = 0; d < N; d++) {
      const y = 1 - (2 * d + 1) / N, q = Math.sqrt(1 - y * y), a = d * 2.399963, ux = q * Math.cos(a), uz = q * Math.sin(a);
      let loin = -Infinity, qui = 0; for (let i = 0; i < n; i++) { const l = X[3 * i] * ux + X[3 * i + 1] * y + X[3 * i + 2] * uz; if (l > loin) { loin = l; qui = i; } }
      garde[qui] = 1;
    }
  };
  retiens(200);
  for (let f = 0; f < images; f += 2) {
    for (let i = 0; i < n; i++) for (let c = 0; c < 3; c++) {
      let v = 0; for (let k = 0; k < 4; k++) { const w = m.parts[4 * i + k]; if (w) { const b = f * par + m.attaches[4 * i + k] * 12 + 4 * c; v += w * (gestes[b] * P[3 * i] + gestes[b + 1] * P[3 * i + 1] + gestes[b + 2] * P[3 * i + 2] + gestes[b + 3]); } }
      X[3 * i + c] = v / 255;
    }
    retiens(60);
  }
  const ici = new Set(); for (let i = 0; i < n; i++) if (garde[i]) ici.add(`${P[3 * i]},${P[3 * i + 1]},${P[3 * i + 2]}`);
  for (let i = 0; i < n; i++) if (ici.has(`${P[3 * i]},${P[3 * i + 1]},${P[3 * i + 2]}`)) garde[i] = 1;   // (la couture de son image écrit le même deux fois)
  return garde;
}

for (const nom of noms.length ? noms : Object.keys(registre)) {
  const r = registre[nom], PART = +(process.env.PART || (r.troupe ? 0.2 : 0.12)), ECART = +(process.env.ECART || (r.troupe ? 0.013 : 0.0032)), PLAFOND = +(process.env.PLAFOND || (r.troupe ? 0.3 : 0.48));
  if (r.vent || registre[`${nom}-loin`] || nom.endsWith('-loin') || r.i < 9000) continue;
  const brut = zlib.inflateSync(fs.readFileSync(`${dossier}/${nom}.bin`)).subarray(0, 10 * r.n + 3 * r.i + (r.os ? 11 * r.n : 0)), m = demeler(brut, { n: r.n, i: r.i, os: r.os });
  if (DELICATS[nom] === 0) { fs.writeFileSync(`${dossier}/${nom}.bin`, zlib.deflateSync(brut, { level: 9 })); delete r.loin; continue; }
  const P = new Float32Array(r.n * 3), U = new Float32Array(r.n * 2);
  for (let i = 0; i < r.n; i++) { for (let c = 0; c < 3; c++) P[i * 3 + c] = r.min[c] + m.places[i * 4 + c] / 65535 * (r.max[c] - r.min[c]); for (let c = 0; c < 2; c++) U[i * 2 + c] = m.points[i * 2 + c] / 65535; }
  const garde = r.troupe ? bouts(P, r, m, await decodeGestes(fs.readFileSync(`${dossier}/${nom}-gestes.bin`), r)) : null;
  const taille = (tout) => S.simplifyWithAttributes(tout, P, 3, U, 2, [0.5, 0.5], garde, Math.floor(tout.length * PART / 3) * 3, Math.min(ECART, DELICATS[nom] ?? 1), ['Prune']);
  // Un bout gardé peut finir seul, toutes ses facettes repliées sur lui (la pointe d'un capuchon) : ses voisins le sont alors aussi, et l'on recommence.
  const simplifie = (tout) => {
    for (let essai = 0; ; essai++) {
      const q = taille(tout); if (!garde || essai > 7) return q;
      const lieu = (i) => `${P[3 * i]},${P[3 * i + 1]},${P[3 * i + 2]}`, la = new Set(Array.from(q[0], lieu)), perdus = new Set(); for (const i of tout) if (garde[i] && !la.has(lieu(i))) perdus.add(lieu(i));
      if (!perdus.size) return q;
      const voisins = new Set(); for (let i = 0; i < tout.length; i += 3) { const l = [0, 1, 2].map((k) => lieu(tout[i + k])); if (l.some((x) => perdus.has(x))) for (const x of l) voisins.add(x); }
      for (const i of tout) if (voisins.has(lieu(i))) garde[i] = 1;
    }
  };
  const allege = (tout) => { const [f, e] = simplifie(tout); return [rends(tout, f, m.places, P, Math.max(tout.length * PLAFOND, f.length + tout.length * 0.15), !!r.troupe), e]; };
  let f, e = 0;
  if (r.pieces) {   // un rempart : chaque pièce à part, qu'elle garde sa plage de facettes
    const suite = []; r.loins = {};
    for (const [n, [debut, nombre]] of Object.entries(r.pieces)) { const [g, q] = nombre ? allege(new Uint32Array(m.facettes.subarray(debut, debut + nombre))) : [[], 0]; r.loins[n] = [suite.length, g.length]; for (const x of g) suite.push(x); e = Math.max(e, q); }
    f = Uint32Array.from(suite);
  } else [f, e] = allege(new Uint32Array(m.facettes));
  const d = Buffer.alloc(f.length * 3); let avant = 0;
  for (let i = 0; i < f.length; i++) { const x = f[i] - avant, z = x < 0 ? -2 * x - 1 : 2 * x; avant = f[i]; d[i] = z & 255; d[f.length + i] = (z >> 8) & 255; d[2 * f.length + i] = z >> 16; }
  const tout = zlib.deflateSync(Buffer.concat([brut, d]), { level: 9 }), ancien = fs.statSync(`${dossier}/${nom}.bin`).size;
  fs.writeFileSync(`${dossier}/${nom}.bin`, tout); r.loin = f.length;
  console.log(nom, r.i / 3, '->', f.length / 3, `(${(100 * f.length / r.i).toFixed(0)} %) écart ${(e * 100).toFixed(2)} % · ${(ancien / 1024).toFixed(0)} -> ${(tout.length / 1024).toFixed(0)} ko`);
}
for (const [nom, r] of Object.entries(registre)) if (r.poids && fs.existsSync(`${dossier}/${nom}.bin`)) r.poids = ['.bin', '-gestes.bin', '.webp', '-ombre.webp', '-loin.bin'].reduce((t, q) => t + (fs.existsSync(`${dossier}/${nom}${q}`) ? fs.statSync(`${dossier}/${nom}${q}`).size : 0), 0);
fs.writeFileSync(`${dossier}/modeles.json`, JSON.stringify(registre));
