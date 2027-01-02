// ---------------------------------------------------------------------------
// Un modèle de la vue à 360° (assets/vue360/<nom>.bin), relu tel que l'atelier
// l'écrit (atelier-blender/vue-360/convertit.py) : un seul bloc comprimé, où
// chaque suite de nombres est rangée par écarts — deux fois plus léger que les
// nombres eux-mêmes.
// ---------------------------------------------------------------------------

/** Cinq suites : x, y, z sur 13 bits, puis u, v sur 12. */
const FINS = [8191, 8191, 8191, 4095, 4095];

/**
 * `tampon` : le fichier ; `r` : sa ligne du registre (`n` sommets, `i` indices).
 * Rend `places` (quatre nombres par sommet, le dernier vide), `points` (la place
 * dans l'image) — tous de 0 à 65535 —, `facettes`, et `legeres` (sa version de loin, ou null : `r.loin` indices).
 */
export const decodeModele = (tampon, r) => ouvrir(tampon, (o) => demeler(o, r));

/** Décomprime, puis `lire`. Un téléphone sans décompression (iOS 16.3 et avant), ou qui s'y trompe, passe par la nôtre. */
async function ouvrir(tampon, lire) {
  try {
    const flux = new Blob([tampon]).stream().pipeThrough(new DecompressionStream('deflate'));
    return lire(new Uint8Array(await new Response(flux).arrayBuffer()));
  } catch { return lire(degonfler(new Uint8Array(tampon))); }
}

const LONG = [3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 17, 19, 23, 27, 31, 35, 43, 51, 59, 67, 83, 99, 115, 131, 163, 195, 227, 258], LONG_BITS = [0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 0];
const LOIN = [1, 2, 3, 4, 5, 7, 9, 13, 17, 25, 33, 49, 65, 97, 129, 193, 257, 385, 513, 769, 1025, 1537, 2049, 3073, 4097, 6145, 8193, 12289, 16385, 24577];
const ORDRE = [16, 17, 18, 0, 8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15];

/** Les codes d'un arbre de Huffman, d'après leurs longueurs : combien de chaque longueur, et les symboles dans l'ordre. */
function arbreDe(longueurs) {
  const combien = new Uint16Array(16), rang = new Uint16Array(16), symboles = new Uint16Array(longueurs.length);
  for (const l of longueurs) combien[l]++;
  combien[0] = 0;
  for (let l = 1; l < 16; l++) rang[l] = rang[l - 1] + combien[l - 1];
  longueurs.forEach((l, i) => { if (l) symboles[rang[l]++] = i; });
  return { combien, symboles };
}

/** La décompression « deflate » dans son enveloppe zlib (RFC 1950 et 1951), écrite ici : rien à télécharger pour l'avoir. */
export function degonfler(e) {
  let i = 2, tenus = 0, reste = 0, s = new Uint8Array(e.length * 4), n = 0;
  if ((e[0] & 15) !== 8 || ((e[0] << 8) | e[1]) % 31) throw new Error('modèle illisible');
  const bits = (k) => { while (reste < k) { if (i >= e.length) throw new Error('modèle tronqué'); tenus |= e[i++] << reste; reste += 8; } const v = tenus & ((1 << k) - 1); tenus >>>= k; reste -= k; return v; };
  const place = (k) => { if (n + k > s.length) { const t = new Uint8Array(Math.max(s.length * 2, n + k)); t.set(s); s = t; } };
  const symbole = ({ combien, symboles }) => {
    let code = 0, premier = 0, rang = 0;
    for (let l = 1; l < 16; l++) { code |= bits(1); const c = combien[l]; if (code - c < premier) return symboles[rang + code - premier]; rang += c; premier = (premier + c) << 1; code <<= 1; }
    throw new Error('modèle illisible');
  };
  for (let dernier = 0; !dernier;) {
    dernier = bits(1);
    const genre = bits(2);
    if (genre === 0) {
      tenus = reste = 0;
      const l = e[i] | (e[i + 1] << 8); i += 4;
      if (i + l > e.length) throw new Error('modèle tronqué');
      place(l); s.set(e.subarray(i, i + l), n); n += l; i += l;
      continue;
    }
    if (genre === 3) throw new Error('modèle illisible');
    let lettres, ecarts;
    if (genre === 1) { lettres = arbreDe(Array.from({ length: 288 }, (_, k) => (k < 144 ? 8 : k < 256 ? 9 : k < 280 ? 7 : 8))); ecarts = arbreDe(new Array(30).fill(5)); }
    else {
      const a = bits(5) + 257, b = bits(5) + 1, c = bits(4) + 4, courts = new Array(19).fill(0), tous = [];
      for (let k = 0; k < c; k++) courts[ORDRE[k]] = bits(3);
      const t = arbreDe(courts);
      while (tous.length < a + b) {
        const v = symbole(t);
        if (v < 16) tous.push(v);
        else { const quoi = v === 16 ? tous.at(-1) : 0; for (let k = v === 16 ? 3 + bits(2) : v === 17 ? 3 + bits(3) : 11 + bits(7); k; k--) tous.push(quoi); }
      }
      lettres = arbreDe(tous.slice(0, a)); ecarts = arbreDe(tous.slice(a));
    }
    for (let v; (v = symbole(lettres)) !== 256;) {
      if (v < 256) { place(1); s[n++] = v; continue; }
      const l = LONG[v - 257] + bits(LONG_BITS[v - 257]), d = symbole(ecarts), recul = LOIN[d] + bits(d < 4 ? 0 : (d >> 1) - 1);
      if (recul > n) throw new Error('modèle illisible');
      place(l);
      for (let k = 0; k < l; k++, n++) s[n] = s[n - recul];
    }
  }
  return s.subarray(0, n);
}

export function demeler(o, r) {
  if (r.tendu) return detendre(o, r);
  const { n, i: m, loin = 0, os = 0 } = r;
  if (o.length !== 10 * n + 3 * m + 3 * loin + (os ? 11 * n : 0)) throw new Error('modèle illisible');
  const places = new Uint16Array(n * 4), points = new Uint16Array(n * 2);
  FINS.forEach((fin, c) => {
    const faible = c * 2 * n, fort = faible + n, vers = c < 3 ? places : points, pas = c < 3 ? 4 : 2, rang = c < 3 ? c : c - 3, k = 65535 / fin;
    for (let i = 0, v = 0; i < n; i++) {
      const e = o[faible + i] | (o[fort + i] << 8);
      v += e & 1 ? -((e + 1) >> 1) : e >> 1;
      vers[i * pas + rang] = v * k;
    }
  });
  const d = 10 * n, facettes = facettesDe(o, d, m, n);
  // La liste courte (atelier-blender/vue-360/allege.mjs) : les mêmes sommets, bien moins de facettes, pour le lointain.
  // (Chez une bête ou une troupe, elle vient tout au bout, après ses os.)
  const legeres = loin ? loinDe(o, d + 3 * m + (os ? 11 * n : 0), loin, facettes) : null;
  if (!os) return { places, points, facettes, legeres };
  return { places, points, facettes, legeres, ...ossatureDe(o, d + 3 * m, n) };
}

/** La liste de loin, chaque sommet par son écart au précédent. */
function loinDe(o, q, loin, facettes) {
  const legeres = new facettes.constructor(loin);
  for (let i = 0, v = 0; i < loin; i++) {
    const e = o[q + i] | (o[q + loin + i] << 8) | (o[q + 2 * loin + i] << 16);
    v += e & 1 ? -((e + 1) >> 1) : e >> 1;
    legeres[i] = v;
  }
  return legeres;
}

/** Chaque sommet est cité pour la première fois dans l'ordre : on n'écrit que « combien en arrière ». */
function facettesDe(o, d, m, n) {
  const facettes = new (n < 65536 ? Uint16Array : Uint32Array)(m);
  for (let i = 0, haut = 0; i < m; i++) {
    const v = haut - (o[d + i] | (o[d + m + i] << 8) | (o[d + 2 * m + i] << 16));
    facettes[i] = v;
    if (v === haut) haut++;
  }
  return facettes;
}

/** Une bête, une troupe (atelier-blender/scripts/betes360.py) : pour chaque sommet, ses quatre os, la part de chacun, et le côté où il regarde. */
function ossatureDe(o, d, n) {
  const suite = (c, k, vers) => { for (let j = 0; j < k; j++) for (let i = 0; i < n; i++) vers[i * k + j] = o[d + (c + j) * n + i]; return vers; };
  return { attaches: suite(0, 4, new Uint8Array(n * 4)), parts: suite(4, 4, new Uint8Array(n * 4)), cotes: suite(8, 3, new Int8Array(n * 3)) };
}

// ---- Le même modèle, tendu : l'écriture de la page partagée (outils/tendre.mjs), un cinquième plus légère. Les facettes d'abord ; un point déjà
// cité ailleurs n'est pas récrit ; et la place de chacun dans l'image se devine d'après la forme : on n'écrit que l'écart, presque toujours nul.

/**
 * Où tombe dans l'image chaque sommet nouveau ? L'image est cousue à l'échelle : une facette y garde sa forme. `X` : les sommets, en mètres ; `U`, `V` : leurs
 * places dans l'image. Pour chacun, dans l'ordre, appelle `suite(sommet, cas, u, v)`, qui doit avoir rempli `U` et `V` en rendant la main. Cas 0 : premier d'une
 * pièce, rien à deviner ; 1 : un voisin connu, on reprend le sens d'une facette récente tournée comme lui ; 2 : deux voisins connus, tout est dit.
 * (Écrire et relire passent par ici : seulement des calculs que tous les moteurs font pareil, au dernier chiffre.)
 */
export function devinerPoints(T, m, X, U, V, suite) {
  const K = 24, B = new Float64Array(K * 9), borne = (v) => Math.max(-8192, Math.min(8192, Math.round(v)));
  let haut = 0, bases = 0;
  for (let t = 0; t < m; t += 3) {
    if (T[t] < haut && T[t + 1] < haut && T[t + 2] < haut) continue;
    const a0 = T[t] * 3, a1 = T[t + 1] * 3, a2 = T[t + 2] * 3, ax = X[a1] - X[a0], ay = X[a1 + 1] - X[a0 + 1], az = X[a1 + 2] - X[a0 + 2], bx = X[a2] - X[a0], by = X[a2 + 1] - X[a0 + 1], bz = X[a2 + 2] - X[a0 + 2];
    let nx = ay * bz - az * by, ny = az * bx - ax * bz, nz = ax * by - ay * bx; const l = Math.sqrt(nx * nx + ny * ny + nz * nz) || 1; nx /= l; ny /= l; nz /= l;
    for (let j = 0; j < 3; j++) {
      const v = T[t + j]; if (v !== haut) continue;
      const p = T[t + (j + 1) % 3], q = T[t + (j + 2) % 3], v3 = v * 3;
      if (p < haut && q < haut) {
        const p3 = p * 3, q3 = q * 3, ex = X[q3] - X[p3], ey = X[q3 + 1] - X[p3 + 1], ez = X[q3 + 2] - X[p3 + 2], dx = X[v3] - X[p3], dy = X[v3 + 1] - X[p3 + 1], dz = X[v3 + 2] - X[p3 + 2], e2 = ex * ex + ey * ey + ez * ez || 1e-12;
        const le = (ex * dx + ey * dy + ez * dz) / e2, tr = Math.sqrt(Math.max(0, (dx * dx + dy * dy + dz * dz) / e2 - le * le)), eu = U[q] - U[p], ev = V[q] - V[p];
        suite(v, 2, borne(U[p] + le * eu + tr * ev), borne(V[p] + le * ev - tr * eu));
      } else if (p < haut || q < haut) {
        const c = p < haut ? p : q, c3 = c * 3, dx = X[v3] - X[c3], dy = X[v3 + 1] - X[c3 + 1], dz = X[v3 + 2] - X[c3 + 2]; let mieux = -2, x = -1;
        for (let s = bases - 1; s >= 0 && s >= bases - K; s--) { const y = s % K * 9, f = B[y] * nx + B[y + 1] * ny + B[y + 2] * nz; if (f > mieux + 0.02) { mieux = f; x = y; } }
        suite(v, 1, x < 0 ? U[c] : borne(U[c] + B[x + 3] * dx + B[x + 4] * dy + B[x + 5] * dz), x < 0 ? V[c] : borne(V[c] + B[x + 6] * dx + B[x + 7] * dy + B[x + 8] * dz));
      } else suite(v, 0, haut ? U[haut - 1] : 0, haut ? V[haut - 1] : 0);
      haut++;
    }
    // Le sens de cette facette : d'un pas dans l'espace, combien dans l'image ?
    const a = ax * ax + ay * ay + az * az, b = ax * bx + ay * by + az * bz, c = bx * bx + by * by + bz * bz, D = a * c - b * b;
    if (!(D > 1e-10)) continue;
    const y = bases++ % K * 9; B[y] = nx; B[y + 1] = ny; B[y + 2] = nz;
    for (let k = 0; k < 2; k++) { const W = k ? V : U, w1 = W[T[t + 1]] - W[T[t]], w2 = W[T[t + 2]] - W[T[t]], f = (w1 * c - w2 * b) / D, g = (w2 * a - w1 * b) / D; B[y + 3 + 3 * k] = f * ax + g * bx; B[y + 4 + 3 * k] = f * ay + g * by; B[y + 5 + 3 * k] = f * az + g * bz; }
  }
}

/** Les sommets en mètres, d'après leurs nombres entiers (trois par sommet, de 0 à 8191). */
export const enMetres = (P, { n, min, max }) => { const X = new Float64Array(3 * n); for (let i = 0; i < 3 * n; i++) X[i] = P[i] / FINS[i % 3] * (max[i % 3] - min[i % 3]); return X; };

/** Un sommet connu de la facette qui cite celui-ci pour la première fois, ou le dernier point écrit : de là part l'écart de sa place. */
export const voisinsDe = (T, m, n) => {
  const connu = new Int32Array(n), cas = [0, 0, 0]; let haut = 0;
  for (let t = 0; t < m; t += 3) for (let j = 0; j < 3; j++) {
    if (T[t + j] !== haut) continue;
    const p = T[t + (j + 1) % 3], q = T[t + (j + 2) % 3];
    connu[haut] = p < haut ? p : q < haut ? q : -1; cas[(p < haut) + (q < haut)]++; haut++;
  }
  if (haut !== n) throw new Error('modèle illisible');
  return { connu, cas };
};

function detendre(o, r) {
  const { n, i: m, loin = 0, os = 0, tendu } = r, ecart = (e) => (e & 1 ? -((e + 1) >> 1) : e >> 1), quatre = (i) => o[i] | (o[i + 1] << 8) | (o[i + 2] << 16) | (o[i + 3] << 24);
  const neufs = quatre(0), autres = quatre(4), bout = 8 + 3 * m + (os ? 11 * n : 0) + (r.loins ? 3 * loin : loin ? Math.ceil(m / 24) + 9 * autres : 0) + 3 * n + 6 * neufs + 4 * n;
  if (o.length !== bout) throw new Error('modèle illisible');
  let q = 8;
  const facettes = facettesDe(o, q, m, n); q += 3 * m;
  const ossature = os ? ossatureDe(o, q, n) : null; q += os ? 11 * n : 0;
  // La liste de loin : lesquelles des grandes facettes elle garde, une par bit, puis les siennes. (Un rempart y prend ses pièces au numéro, `loins` : la sienne reste dans l'ordre.)
  let legeres = null;
  if (r.loins) { legeres = loinDe(o, q, loin, facettes); q += 3 * loin; } else if (loin) {
    legeres = new facettes.constructor(loin); let g = 0;
    for (let t = 0; t < m / 3; t++) if (o[q + (t >> 3)] & (1 << (t & 7))) { legeres[g++] = facettes[3 * t]; legeres[g++] = facettes[3 * t + 1]; legeres[g++] = facettes[3 * t + 2]; }
    q += Math.ceil(m / 24);
    if (g + 3 * autres !== loin) throw new Error('modèle illisible');
    const N = autres, lire = (k, i) => o[q + k * N + i] | (o[q + (3 + k) * N + i] << 8) | (o[q + (6 + k) * N + i] << 16);
    for (let i = 0, a = 0; i < N; i++) { a += lire(0, i); legeres[g++] = a; legeres[g++] = a + lire(1, i); legeres[g++] = a + lire(2, i); }
    q += 9 * N;
  }
  // Les places : combien de points neufs en arrière (0 : il est neuf), puis les neufs.
  const { connu, cas } = voisinsDe(facettes, m, n), P = new Int32Array(3 * n), qui = new Int32Array(neufs), f = q + 3 * n;
  for (let i = 0, k = 0; i < n; i++) {
    const d = o[q + i] | (o[q + n + i] << 8) | (o[q + 2 * n + i] << 16);
    if (d) { const de = qui[k - d] * 3; P[3 * i] = P[de]; P[3 * i + 1] = P[de + 1]; P[3 * i + 2] = P[de + 2]; continue; }
    const de = connu[i] >= 0 ? connu[i] : k ? qui[k - 1] : -1;
    for (let c = 0; c < 3; c++) P[3 * i + c] = (de < 0 ? 0 : P[3 * de + c]) + tendu * ecart(o[f + 2 * c * neufs + k] | (o[f + (2 * c + 1) * neufs + k] << 8));
    qui[k++] = i;
  }
  q = f + 6 * neufs;
  // Les places dans l'image : une suite par cas, ses écarts en deux moitiés.
  const U = new Int32Array(n), V = new Int32Array(n), debut = [q, q + 4 * cas[0], q + 4 * (cas[0] + cas[1])], lu = [0, 0, 0];
  devinerPoints(facettes, m, enMetres(P, r), U, V, (v, k, u, w) => {
    const d = debut[k], N = cas[k], i = lu[k]++;
    U[v] = u + ecart(o[d + i] | (o[d + N + i] << 8)); V[v] = w + ecart(o[d + 2 * N + i] | (o[d + 3 * N + i] << 8));
  });
  const places = new Uint16Array(4 * n), points = new Uint16Array(2 * n);
  for (let i = 0; i < n; i++) { for (let c = 0; c < 3; c++) places[4 * i + c] = P[3 * i + c] * (65535 / FINS[c]); points[2 * i] = U[i] * (65535 / FINS[3]); points[2 * i + 1] = V[i] * (65535 / FINS[4]); }
  return { places, points, facettes, legeres, ...ossature };
}

/**
 * Les gestes d'une bête ou d'une troupe (assets/vue360/<nom>-gestes.bin) : pour chaque image, pour chaque os, douze nombres — trois
 * lignes d'une rotation suivie d'une place, en mètres. `r` : sa ligne du registre.
 */
export const decodeGestes = (tampon, r) => ouvrir(tampon, (o) => demelerGestes(o, r));

export function demelerGestes(o, { os, portee, gestes }) {
  const images = Math.max(...Object.values(gestes).map(([debut, n]) => debut + n)), par = os * 12, N = images * par;
  if (o.length !== 2 * N) throw new Error('gestes illisibles');
  const avant = new Int32Array(par), vers = new Float32Array(N);
  for (let i = 0; i < N; i++) {
    const e = o[i] | (o[N + i] << 8), k = i % par;
    // Chaque nombre est écrit par rapport à celui de l'image d'avant ; l'écart fait le tour des 16 bits.
    avant[k] = ((avant[k] + (e & 1 ? -((e + 1) >> 1) : e >> 1)) << 16) >> 16;
    vers[i] = (avant[k] / 32767) * (k % 4 === 3 ? portee : 1);
  }
  return vers;
}

/** Le côté d'une case de la carte des toits, en mètres du modèle. */
export const PAS_TOIT = 0.4;

/**
 * Vu du ciel, à quelle hauteur est le dessus de ce modèle ? `{ x, z, w, h, hauts }`, une case tous les PAS_TOIT mètres, 0 où il n'y a rien.
 * Sert à savoir si une troupe passe sous un toit ou un auvent (plafond, js/vue360.js).
 */
export function toitsDe(places, facettes, min, max) {
  const x = min[0], z = min[2], w = Math.max(1, Math.ceil((max[0] - x) / PAS_TOIT)), h = Math.max(1, Math.ceil((max[2] - z) / PAS_TOIT)), hauts = new Float32Array(w * h);
  const kx = (max[0] - x) / 65535 / PAS_TOIT, kz = (max[2] - z) / 65535 / PAS_TOIT, ky = (max[1] - min[1]) / 65535;
  for (let i = 0; i < facettes.length; i += 3) {
    const a = facettes[i] * 4, b = facettes[i + 1] * 4, c = facettes[i + 2] * 4;
    const ax = places[a] * kx, az = places[a + 2] * kz, bx = places[b] * kx - ax, bz = places[b + 2] * kz - az, cx = places[c] * kx - ax, cz = places[c + 2] * kz - az, aire = bx * cz - bz * cx;
    if (Math.abs(aire) < 1e-9) continue;   // un mur : vu du ciel, un trait
    const y0 = min[1] + places[a + 1] * ky, yb = (places[b + 1] - places[a + 1]) * ky, yc = (places[c + 1] - places[a + 1]) * ky;
    const x0 = Math.max(0, Math.ceil(ax + Math.min(0, bx, cx) - 0.5)), x1 = Math.min(w - 1, Math.floor(ax + Math.max(0, bx, cx) - 0.5));
    const z0 = Math.max(0, Math.ceil(az + Math.min(0, bz, cz) - 0.5)), z1 = Math.min(h - 1, Math.floor(az + Math.max(0, bz, cz) - 0.5));
    for (let j = z0; j <= z1; j++) {
      for (let k = x0; k <= x1; k++) {
        const px = k + 0.5 - ax, pz = j + 0.5 - az, u = (px * cz - pz * cx) / aire, v = (bx * pz - bz * px) / aire;
        if (u < 0 || v < 0 || u + v > 1) continue;
        const y = y0 + u * yb + v * yc, n = j * w + k;
        if (y > hauts[n]) hauts[n] = y;
      }
    }
  }
  return { x, z, w, h, hauts };
}
