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
export async function decodeModele(tampon, r) {
  const flux = new Blob([tampon]).stream().pipeThrough(new DecompressionStream('deflate'));
  return demeler(new Uint8Array(await new Response(flux).arrayBuffer()), r);
}

export function demeler(o, { n, i: m, loin = 0, os = 0 }) {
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
  // Chaque sommet est cité pour la première fois dans l'ordre : on n'écrit que « combien en arrière ».
  const facettes = new (n < 65536 ? Uint16Array : Uint32Array)(m), d = 10 * n;
  for (let i = 0, haut = 0; i < m; i++) {
    const v = haut - (o[d + i] | (o[d + m + i] << 8) | (o[d + 2 * m + i] << 16));
    facettes[i] = v;
    if (v === haut) haut++;
  }
  // La liste courte (atelier-blender/vue-360/allege.mjs) : les mêmes sommets, bien moins de facettes, pour le lointain.
  const legeres = loin ? new facettes.constructor(loin) : null, q = d + 3 * m;
  for (let i = 0, v = 0; i < loin; i++) {
    const e = o[q + i] | (o[q + loin + i] << 8) | (o[q + 2 * loin + i] << 16);
    v += e & 1 ? -((e + 1) >> 1) : e >> 1;
    legeres[i] = v;
  }
  if (!os) return { places, points, facettes, legeres };
  // Une bête (atelier-blender/scripts/betes360.py) : pour chaque sommet, ses quatre os, la part de chacun, et le côté où il regarde.
  const suite = (c, k, vers) => { for (let j = 0; j < k; j++) for (let i = 0; i < n; i++) vers[i * k + j] = o[d + 3 * m + (c + j) * n + i]; return vers; };
  return { places, points, facettes, legeres, attaches: suite(0, 4, new Uint8Array(n * 4)), parts: suite(4, 4, new Uint8Array(n * 4)), cotes: suite(8, 3, new Int8Array(n * 3)) };
}

/**
 * Les gestes d'une bête (assets/vue360/<nom>-gestes.bin) : pour chaque image, pour chaque os, douze nombres — trois
 * lignes d'une rotation suivie d'une place, en mètres. `r` : sa ligne du registre.
 */
export async function decodeGestes(tampon, r) {
  const flux = new Blob([tampon]).stream().pipeThrough(new DecompressionStream('deflate'));
  return demelerGestes(new Uint8Array(await new Response(flux).arrayBuffer()), r);
}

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
