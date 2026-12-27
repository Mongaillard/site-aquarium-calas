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

export function demeler(o, { n, i: m, loin = 0 }) {
  if (o.length !== 10 * n + 3 * m + 3 * loin) throw new Error('modèle illisible');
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
  return { places, points, facettes, legeres };
}
