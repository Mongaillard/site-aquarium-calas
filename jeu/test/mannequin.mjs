// Un mannequin articulé pour les essais de la vue à 360°, écrit comme l'atelier écrit une vraie troupe (assets/vue360/<nom>.bin,
// -gestes.bin, l'image, la ligne du registre) : les essais des troupes animées n'attendent ainsi aucun vrai modèle, et savent
// exactement ce qu'ils doivent voir — un corps de telle hauteur, clair devant, sombre derrière, une tunique à la couleur du camp.

import zlib from 'node:zlib';

/** Les couleurs de l'image, par case de 32 points. La tunique est bleue, marquée « étoffe » (opacité 128) ; les autres ne se reteignent pas. */
export const COULEURS = { devant: [226, 206, 120, 255], derriere: [70, 46, 30, 255], cote: [128, 124, 120, 255], peau: [214, 160, 128, 255], tunique: [40, 74, 190, 128], botte: [52, 44, 40, 255] };
const NOMS = Object.keys(COULEURS), CASE = 32, LARGE = 256;

const planches = (suite, n) => { const o = new Uint8Array(suite.length * n); suite.forEach((v, i) => { for (let k = 0; k < n; k++) o[k * suite.length + i] = (v >>> (8 * k)) & 255; }); return o; };
const zigzag = (v) => (v < 0 ? -2 * v - 1 : 2 * v);
const ecarts = (suite) => suite.map((v, i) => zigzag(v - (i ? suite[i - 1] : 0)));

/** Une image PNG de `large` × `haut` points, quatre octets chacun. */
export function png(points, large, haut) {
  const bloc = (nom, d) => { const t = Buffer.concat([Buffer.from(nom), d]), o = Buffer.alloc(8 + d.length + 4); o.writeUInt32BE(d.length, 0); t.copy(o, 4); o.writeUInt32BE(zlib.crc32(t), 8 + d.length); return o; };
  const tete = Buffer.alloc(13), brut = Buffer.alloc(haut * (large * 4 + 1));
  tete.writeUInt32BE(large, 0); tete.writeUInt32BE(haut, 4); tete[8] = 8; tete[9] = 6;
  for (let y = 0; y < haut; y++) Buffer.from(points.buffer, points.byteOffset + y * large * 4, large * 4).copy(brut, y * (large * 4 + 1) + 1);
  return Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), bloc('IHDR', tete), bloc('IDAT', zlib.deflateSync(brut)), bloc('IEND', Buffer.alloc(0))]);
}

/**
 * `hauteur`, en mètres ; `gestes` : nom → { images, duree, boucle, cycle } ; `os` : combien ; `maille` : chaque face en maille² carrés
 * (de quoi peser autant qu'un vrai) ; `loin` : avec une version légère ou non. Rend `{ forme, gestes, image, ligne }`.
 */
export function mannequin({ hauteur = 2, gestes, os = 8, maille = 2, loin = false }) {
  const H = hauteur, sommets = [], facettes = [], legeres = [];
  // Chaque pièce : son os, ses bornes (part de la hauteur), ses couleurs devant / derrière / autour.
  const pieces = [
    [0, [-.09, .46, -.06], [.09, .56, .06], ['botte', 'botte', 'botte']], [1, [-.13, .54, -.075], [.13, .82, .075], ['tunique', 'tunique', 'tunique']],
    [2, [-.065, .83, -.065], [.065, 1, .065], ['devant', 'derriere', 'peau']], [3, [-.085, 0, -.05], [-.01, .5, .05], ['devant', 'derriere', 'botte']],
    [4, [.01, 0, -.05], [.085, .5, .05], ['devant', 'derriere', 'botte']], [5, [-.19, .48, -.04], [-.13, .8, .04], ['peau', 'cote', 'cote']], [6, [.13, .48, -.04], [.19, .8, .04], ['peau', 'cote', 'cote']],
  ];
  const faces = [[2, 1], [2, -1], [0, 1], [0, -1], [1, 1], [1, -1]];
  for (const [o, lo, hi, [av, ar, au]] of pieces) for (const [axe, sens] of faces) {
    const a = (axe + 1) % 3, b = (axe + 2) % 3, base = sommets.length, couleur = axe === 2 ? (sens > 0 ? av : ar) : au;
    for (let i = 0; i <= maille; i++) for (let j = 0; j <= maille; j++) {
      const p = [0, 0, 0]; p[axe] = sens > 0 ? hi[axe] : lo[axe]; p[a] = lo[a] + (hi[a] - lo[a]) * i / maille; p[b] = lo[b] + (hi[b] - lo[b]) * j / maille;
      const cote = [0, 0, 0]; cote[axe] = sens * 127;
      sommets.push({ p: p.map((v) => v * H), cote, couleur: NOMS.indexOf(couleur), o });
    }
    const carre = (i, j, pas, vers) => { const q = (x, y) => base + x * (maille + 1) + y, c = [q(i, j), q(i + pas, j), q(i + pas, j + pas), q(i, j + pas)]; if (sens < 0) c.reverse(); vers.push(c[0], c[1], c[2], c[0], c[2], c[3]); };
    for (let i = 0; i < maille; i++) for (let j = 0; j < maille; j++) carre(i, j, 1, facettes);
    carre(0, 0, maille, legeres);
  }
  // Un sommet est numéroté dans l'ordre où les facettes le citent.
  const rang = new Map(), ordre = [], I = facettes.map((v) => { if (!rang.has(v)) { rang.set(v, ordre.length); ordre.push(sommets[v]); } return rang.get(v); }), n = ordre.length;
  const min = [0, 1, 2].map((c) => Math.min(...ordre.map((s) => s.p[c]))), max = [0, 1, 2].map((c) => Math.max(...ordre.map((s) => s.p[c])));
  let haut = 0;
  const reculs = I.map((v) => { const r = haut - v; if (v === haut) haut++; return r; }), autres = Array.from({ length: os }, (_, k) => k);
  // (Quatre os par sommet, les voisins du sien, qui bougent comme lui : la carte graphique travaille autant que pour un vrai corps.)
  const freres = (o) => { const l = autres.filter((k) => k % 7 === o); return [0, 1, 2, 3].map((k) => l[k % l.length]); }, octet = (f) => Uint8Array.from(ordre, f), parts = [100, 80, 50, 25];
  const blocs = [0, 1, 2].map((c) => planches(ecarts(ordre.map((s) => Math.round((s.p[c] - min[c]) / (max[c] - min[c]) * 8191))), 2));
  blocs.push(planches(ecarts(ordre.map((s) => Math.round((s.couleur + 0.5) * CASE / LARGE * 4095))), 2), planches(ecarts(ordre.map(() => 2047)), 2), planches(reculs, 3));
  for (let k = 0; k < 4; k++) blocs.push(octet((s) => freres(s.o)[k]));
  for (let k = 0; k < 4; k++) blocs.push(octet(() => parts[k]));
  for (let k = 0; k < 3; k++) blocs.push(octet((s) => s.cote[k] & 255));
  if (loin) blocs.push(planches(ecarts(legeres.map((v) => rang.get(v))), 3));

  // Les gestes : jambes et bras balancent, le corps monte et penche, et tombe en avant quand il meurt.
  const poses = [], clips = {}, par = os * 12;
  const tourne = (a, y, z = 0) => { const c = Math.cos(a), s = Math.sin(a); return [1, 0, 0, 0, 0, c, -s, y * (1 - c) + z * s, 0, s, c, z * (1 - c) - y * s]; };   // autour d'un axe est-ouest, à cette hauteur
  const apres = (A, B) => { const o = []; for (let i = 0; i < 3; i++) for (let j = 0; j < 4; j++) { let v = j === 3 ? A[i * 4 + 3] : 0; for (let k = 0; k < 3; k++) v += A[i * 4 + k] * B[k * 4 + j]; o.push(v); } return o; };
  for (const [nom, g] of Object.entries(gestes)) {
    clips[nom] = [poses.length, g.images, g.duree, g.boucle ? 1 : 0, g.cycle || 0];
    for (let i = 0; i < g.images; i++) {
      const t = g.boucle ? i / g.images : i / Math.max(1, g.images - 1), s = Math.sin(t * Math.PI * 2), marche = nom === 'marche' || nom === 'porter';
      const corps = nom === 'mort' ? tourne(t * Math.PI / 2, 0) : tourne(nom === 'touche' ? -0.2 * Math.sin(t * Math.PI) : nom === 'repos' || marche ? 0.02 * s : 0.12 * s, 0);
      const jambe = marche ? 0.45 * s : 0, bras = marche ? 0.4 * s : nom === 'repos' ? 0.05 * s : nom === 'mort' ? 0 : -1.6 * Math.sin(t * Math.PI);
      const propres = [corps, corps, corps, apres(corps, tourne(jambe, 0.5 * H)), apres(corps, tourne(-jambe, 0.5 * H)), apres(corps, tourne(-bras * (marche ? 1 : 0.2), 0.78 * H)), apres(corps, tourne(bras, 0.78 * H))];
      poses.push(autres.flatMap((k) => propres[k % 7]));
    }
  }
  const portee = Math.max(1, ...poses.flatMap((p) => p.filter((_, k) => k % 4 === 3).map(Math.abs))) * 1.001, avant = new Int32Array(par), suite = [];
  for (const p of poses) for (let k = 0; k < par; k++) { const v = Math.round(p[k] / (k % 4 === 3 ? portee : 1) * 32767), e = ((v - avant[k]) << 16) >> 16; avant[k] = v; suite.push(zigzag(e)); }

  const points = new Uint8Array(LARGE * CASE * 4);
  for (let i = 0; i < LARGE * CASE; i++) points.set(COULEURS[NOMS[Math.min(NOMS.length - 1, Math.floor((i % LARGE) / CASE))]], i * 4);
  const forme = zlib.deflateSync(Buffer.concat(blocs)), mouvements = zlib.deflateSync(planches(suite, 2)), image = png(points, LARGE, CASE);
  return { forme, gestes: mouvements, image, ligne: { n, i: I.length, min, max, troue: false, echelle: 1, os, portee, gestes: clips, poids: forme.length + mouvements.length + image.length, troupe: true, ...(loin ? { loin: legeres.length } : {}) } };
}

/** La même troupe que ces planches-là (assets/troupes/<nom>.json) : ses gestes, sa hauteur — un corps debout rendu par l'atelier de 40° de haut. */
export function mannequinDe(fiche, options = {}) {
  const gestes = {}, { repos } = fiche.clips;
  for (const [nom, c] of Object.entries(fiche.clips)) if (!nom.endsWith('-virage')) gestes[nom] = { images: Math.max(c.images, 2), duree: c.duree, boucle: !!c.boucle, cycle: c.cycle || 0 };
  const M = 25.65;   // points du monde par mètre de l'atelier
  return mannequin({ hauteur: (repos.hauteurMonde * repos.ancreY / repos.cellH / M - 0.065 * Math.sin(40 * Math.PI / 180) * 2) / Math.cos(40 * Math.PI / 180), gestes, os: 40, maille: 7, ...options });
}
