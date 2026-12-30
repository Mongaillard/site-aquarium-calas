// Un album : plusieurs images dans un seul fichier WebP, une par vue (le format des WebP animés).
//
// Une page hébergée ne tient que 512 fichiers et 256 Mio (outils/artefact.mjs) : ses images y sont réunies en albums, sans le tiers que coûtent des images
// écrites en lettres dans un JSON. Chaque vue garde sa taille et ses octets d'origine : on la ressort telle quelle, sans la décoder.

const BLOC = (nom, corps) => {   // un morceau de RIFF : son nom, sa longueur, son corps, et un octet de bourre s'il est impair
  const o = new Uint8Array(8 + corps.length + (corps.length & 1));
  for (let i = 0; i < 4; i++) o[i] = nom.charCodeAt(i);
  new DataView(o.buffer).setUint32(4, corps.length, true); o.set(corps, 8);
  return o;
};
const bout = (...parts) => {
  const o = new Uint8Array(parts.reduce((n, p) => n + p.length, 0));
  let i = 0;
  for (const p of parts) { o.set(p, i); i += p.length; }
  return o;
};
const WEBP = Uint8Array.of(87, 69, 66, 80);

/** Les morceaux d'un RIFF, de `d` à `fin` : [nom, corps, le morceau entier]. */
function morceauxDe(o, d, fin) {
  const vue = new DataView(o.buffer, o.byteOffset, o.byteLength), liste = [];
  while (d + 8 <= fin) {
    const n = vue.getUint32(d + 4, true), suite = d + 8 + n + (n & 1);
    if (d + 8 + n > fin) throw new Error('album coupé');
    liste.push([String.fromCharCode(...o.subarray(d, d + 4)), o.subarray(d + 8, d + 8 + n), o.subarray(d, suite)]);
    d = suite;
  }
  return liste;
}

/** Les vues d'un album (`Uint8Array`), chacune un fichier WebP entier (`ArrayBuffer`), dans leur ordre. */
export function vuesDe(album) {
  if (album.length < 12 || new DataView(album.buffer, album.byteOffset).getUint32(4, true) + 8 !== album.length) throw new Error('album incomplet');
  return morceauxDe(album, 12, album.length).filter(([nom]) => nom === 'ANMF').map(([, corps]) => {
    const image = morceauxDe(corps, 16, corps.length), voile = image.some(([nom]) => nom === 'ALPH');
    const tete = voile ? [BLOC('VP8X', bout(Uint8Array.of(16, 0, 0, 0), corps.subarray(6, 12)))] : [];   // (avec transparence à part : l'en-tête étendu, et la taille)
    return BLOC('RIFF', bout(WEBP, ...tete, ...image.map(([, , entier]) => entier))).buffer;
  });
}
