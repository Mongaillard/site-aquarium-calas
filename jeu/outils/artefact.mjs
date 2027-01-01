#!/usr/bin/env node
// Prépare le jeu pour une page hébergée d'un seul tenant (un artefact de claude.ai) :
//
//     node outils/artefact.mjs <dossier> [Mo par envoi] [fichiers par envoi]
//
// Copie ce que le jeu charge vraiment (la liste du cache hors ligne, sw.js), sans service worker ni manifeste — une
// page hébergée les refuse —, et écrit `envois.json` : les fichiers répartis en envois assez petits pour être acceptés.
// Une version ne tient que 512 fichiers : les feuilles de style n'en font qu'une, les modèles de la vue à 360° partent en paquets, ceux qui servent ensemble
// dans le même (relus par js/reserve.js), les images d'une troupe vont dans sa fiche (`lirePlanches`, js/modele3d.js), et les scripts sont réunis par esbuild.
// Et elle ne pèse que 256 Mio : ici seulement, les images des modèles à 360° passent en qualité 54, leurs volumes récrits plus court et dans un alphabet plus dense, les planches des troupes en qualité 46, et leurs ombres à demi-finesse.
// Tout ce qui est réuni l'est en JSON : ouverte à tous, la page ne transmet pas aux visiteurs un `.bin`, que son propriétaire, lui, reçoit
// (constaté le 29/12/2026 : ni 360°, ni troupes animées chez les autres). Une image ou un son y est écrit en `data:`, chacun sous son vrai type, lisible par qui contrôle la page.
import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os'; import { createHash } from 'node:crypto'; import { execFile, execFileSync } from 'node:child_process'; import { fileURLToPath } from 'node:url';
import { tendre } from './tendre.mjs';
import { CIVILISATIONS } from '../js/config.js';

const RACINE = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const [sortie, mo = '55', nb = '250'] = process.argv.slice(2);
if (!sortie) { console.error('Dossier de sortie ?'); process.exit(1); }
const lire = (f) => fs.readFileSync(path.join(RACINE, f), 'utf8');
const caches = [...lire('sw.js').matchAll(/'\.\/([^']+)'/g)].map((m) => m[1]);
// Les musiques et les modèles de la vue à 360° se chargent à la demande, hors du cache : on les prend aussi. Le reste des modules suit js/ en entier.
const dossier = (d, garde) => fs.readdirSync(path.join(RACINE, d), { recursive: true }).map((f) => `${d}/${f}`)
  .filter((f) => fs.statSync(path.join(RACINE, f)).isFile() && garde(f));
// Les peuples que cette page n'a plus la place de porter (256 Mio, dont 239 pris par les six premiers, et il en faut une trentaine de plus à chacun) : ici, ils restent « en préparation ».
// L'application et la page à deux (serveur/page) les ont, elles.
const HORS_PAGE = { samourai: ['samourais', 'sam-'], ocelan: ['ocelans', 'jun-'] };
const FERMES = new RegExp(`^assets/(${Object.entries(HORS_PAGE).map(([civ, [dossier, noms]]) => `vue360/(${dossier}-|${noms})|troupes/(${noms}|attente-${civ}\\.)|portrait-${noms}|affiches/${civ}[-.]|hauteurs-${dossier}\\.|${dossier}/|teintures/\\w+-${civ}\\.`).join('|')})`);
const pasEncore = (f) => FERMES.test(f);
const fichiers = [...new Set([...caches, ...dossier('js', (f) => f.endsWith('.js')), ...dossier('assets/musique', (f) => f.endsWith('.mp4')), ...dossier('assets/vue360', () => true), ...dossier('assets/tours', () => true)])]
  .filter((f) => !['index.html', 'manifest.webmanifest', 'sw.js', 'icons/icone-512.png'].includes(f) && !pasEncore(f)).sort();   // (la grande icône : le manifeste seul la demande)

// Sans service worker, la page ne marche pas hors ligne : la note de l'accueil qui le promet s'en va aussi.
let page = lire('index.html').replace(/\s*<link rel="manifest"[^>]*>/, '').replace(/\s*<p class="credits" id="note-autonome"[^]*?<\/p>/, '');
const phrase = 'Un jeu de stratégie en temps réel jouable au doigt, dans l’esprit des grands classiques du genre : on récolte, on bâtit la cité de l’un des six peuples, on lève une armée et une flotte, et l’on affronte l’ordinateur. Deux vues, à passer d’un appui : la plongeante, et une à 360° en vraie 3D qui tourne et s’incline sous deux doigts. Décors et troupes réalistes en images calculées. Jeu de construction de base et de bataille, RTS mobile, en français.';
page = page.replace(/(<title>[^<]*<\/title>)/, `$1\n  <meta name="claude:search" content="${phrase}">`);
if (page.includes('rel="manifest"') || page.includes('note-autonome') || !page.includes('claude:search')) { console.error('index.html : en-tête inattendu'); process.exit(1); }

const base = path.resolve(sortie); fs.mkdirSync(base, { recursive: true });
for (const f of fichiers) { const d = path.join(base, f); fs.mkdirSync(path.dirname(d), { recursive: true }); fs.copyFileSync(path.join(RACINE, f), d); }
for (const civ of Object.keys(HORS_PAGE)) {   // (ni à l'accueil, ni dans les missions)
  const ecrit = (f, de) => { const c = path.join(base, f), t = fs.readFileSync(c, 'utf8'), n = de(t); if (n !== t) fs.writeFileSync(c, n); };
  if (!CIVILISATIONS[civ].enPreparation) ecrit('js/config.js', (t) => t.replace(new RegExp(`(id: '${civ}', name: '[^']+', desc: '[^']+',)`), '$1 enPreparation: true,'));
  if (!new RegExp(`id: '${civ}',[^\\n]*enPreparation: true`).test(fs.readFileSync(path.join(base, 'js/config.js'), 'utf8'))) { console.error(`js/config.js : ${civ} ne se ferme pas`); process.exit(1); }
  ecrit('js/progression-config.js', (t) => t.replace(new RegExp(`^.*genre: 'gagner', civ: '${civ}'.*\\n`, 'm'), ''));
  page = page.replace(new RegExp(`^.*data-civ="${civ}".*\\n`, 'gm'), '');
}
fs.writeFileSync(path.join(base, 'index.html'), page);

const LIMITE = 512, VUE = 'assets/vue360/', LOTS = {
  betes: /^(cerf|biche|cochon)/, nature: /^troncs|^(chene|cypres|olivier|parasol|sapin|saule|or|baies)-\d/, tropiques: /^(cocotier|palmier|bananier|flamboyant)-\d/, desert: /^(dattier|acacia|mort)-\d/, toundra: /^(epicea|meleze|bouleau)-\d/, neige: /^(sapin|epicea|mort)-neige-\d/, bateaux: /^(bateau-peche|trireme)/, drakkars: /^nor-/, fantomes: /^mor-/, 'grand-navire': /^grand-navire/,
  bourg: /^(centre-ville|caserne|maison|moulin|ferme|champ)/, camps: /^(camp|chantier)-/, armee: /^(archerie|ecurie|forge|atelier-siege|temple|tour-guet)/, port: /^port-/, remparts: /^remparts/,
};
const TYPES = { webp: 'image/webp', wav: 'audio/wav', mp3: 'audio/mpeg' };
/** Quatre octets en cinq lettres (l'alphabet Z85, sans guillemet ni barre) : un volume y pèse un seizième de moins qu'en base 64. `deZ85`, js/reserve.js, le relit. */
const Z85 = '0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ.-:+=^!/*?&<>()[]{}@%$#';
const enZ85 = (octets) => {
  const bourre = (4 - octets.length % 4) % 4, o = Buffer.concat([octets, Buffer.alloc(bourre)]), t = Buffer.alloc(o.length / 4 * 5);
  for (let i = 0, j = 0; i < o.length; i += 4, j += 5) for (let v = o.readUInt32BE(i), k = 4; k >= 0; k--, v = Math.floor(v / 85)) t[j + k] = Z85.charCodeAt(v % 85);
  return `${bourre}${t.toString('latin1')}`;
};
/** Un son écrit dans un JSON. */
const enTexte = (octets, genre) => `data:${TYPES[genre]};base64,${octets.toString('base64')}`;
/** Plusieurs images WebP en une seule, une par vue, chacune avec ses octets d'origine (js/album.js les ressort telles quelles). */
const enAlbum = (images, quoi) => {
  const bloc = (nom, ...corps) => { const c = Buffer.concat(corps), t = Buffer.alloc(8); t.write(nom, 'latin1'); t.writeUInt32LE(c.length, 4); return Buffer.concat([t, c, Buffer.alloc(c.length & 1)]); };
  const trois = (...n) => Buffer.concat(n.map((v) => { const b = Buffer.alloc(3); b.writeUIntLE(v, 0, 3); return b; })), vues = [];
  let L = 1, H = 1;
  for (const w of images) {
    const garde = []; let taille = null;
    for (let d = 12; d + 8 <= w.length;) {
      const nom = w.toString('latin1', d, d + 4), n = w.readUInt32LE(d + 4), c = w.subarray(d + 8, d + 8 + n);
      if (nom === 'VP8 ') taille = [c.readUInt16LE(6) & 0x3fff, c.readUInt16LE(8) & 0x3fff];
      else if (nom === 'VP8L') { const v = c.readUInt32LE(1); taille = [1 + (v & 0x3fff), 1 + ((v >>> 14) & 0x3fff)]; }
      else if (nom === 'ICCP' || nom === 'ANMF') throw new Error(`${quoi} : image inattendue (${nom})`);
      if (['VP8 ', 'VP8L', 'ALPH'].includes(nom)) garde.push(bloc(nom, c));
      d += 8 + n + (n & 1);
    }
    if (!taille) throw new Error(`${quoi} : image illisible`);
    L = Math.max(L, taille[0]); H = Math.max(H, taille[1]);
    vues.push(bloc('ANMF', trois(0, 0, taille[0] - 1, taille[1] - 1, 1000), Buffer.from([3]), ...garde));   // (3 : chaque vue remplace la précédente)
  }
  return bloc('RIFF', Buffer.from('WEBP'), bloc('VP8X', Buffer.from([0x12, 0, 0, 0]), trois(L - 1, H - 1)), bloc('ANIM', Buffer.alloc(6)), ...vues);
};
const empreinte = (octets) => createHash('sha256').update(octets).digest('hex').slice(0, 10);
const POCHE = process.env.POCHE || path.join(os.tmpdir(), 'au-doigt-artefact'); fs.mkdirSync(POCHE, { recursive: true });   // ce qui est long à comprimer, gardé d'une fois sur l'autre
const garde = async (cle, octets, faire) => {
  const f = path.join(POCHE, `${cle}-${createHash('sha256').update(octets).digest('hex').slice(0, 24)}`);
  if (!fs.existsSync(f)) { const o = await faire(); fs.writeFileSync(`${f}.${process.pid}`, o); fs.renameSync(`${f}.${process.pid}`, f); }
  return fs.readFileSync(f);
};
const ffmpeg = (options, entree) => new Promise((ok, non) => { const p = execFile('ffmpeg', ['-v', 'error', '-threads', '1', ...options, 'pipe:1'], { maxBuffer: 1 << 28, encoding: 'buffer' }, (e, sorti) => (e ? non(e) : ok(sorti))); p.stdin.on('error', () => {}); p.stdin.end(entree); });
/** L'image d'un modèle à 360° en qualité 54, presque deux fois plus légère. (Pas en AVIF : la page partagée ne s'ouvrirait plus hors du compte, son contrôle ne lit pas ce format.) */
const enLeger = (octets) => garde('vue54', octets, () => ffmpeg(['-f', 'webp_pipe', '-i', 'pipe:0', '-pix_fmt', 'bgra', '-c:v', 'libwebp', '-quality', '54', '-compression_level', '6', '-f', 'image2pipe'], octets));
/** Les volumes, récrits plus court (outils/tendre.mjs), leurs points au quart de la finesse d'origine (un centième de la taille d'un homme) : un tiers de moins. */
const enTendu = (octets, r) => garde('tendu1', octets, () => tendre(octets, r).octets);
// Leurs images en albums, leurs volumes en JSON : un de chaque par lot.
const paquets = {}, registre = Object.fromEntries(Object.entries(JSON.parse(lire(`${VUE}modeles.json`))).filter(([nom]) => !pasEncore(VUE + nom))), ou = {}, poids = {}, marques = {};
// (Les portraits, agrandis pour les cartes des coffres, en qualité 70 : un quart de moins.)
await Promise.all(fichiers.filter((x) => /^assets\/portrait-[^/]*\.webp$/.test(x)).map(async (f) => {
  const c = path.join(base, f), o = fs.readFileSync(c), n = await garde('portrait70', o, () => ffmpeg(['-f', 'webp_pipe', '-i', 'pipe:0', '-pix_fmt', 'bgra', '-c:v', 'libwebp', '-quality', '70', '-compression_level', '6', '-f', 'image2pipe'], o));
  if (n.length < o.length) { fs.rmSync(c); fs.writeFileSync(c, n); }
}));
const allegees = new Map(), images = fichiers.filter((x) => x.startsWith(VUE) && x.endsWith('.webp') && !x.endsWith('-ombre.webp'));
await Promise.all(Array.from({ length: 4 }, async () => { for (let f; (f = images.shift());) allegees.set(f, await enLeger(fs.readFileSync(path.join(base, f)))); }));
for (const f of fichiers.filter((x) => x.startsWith(VUE) && !x.endsWith('.json'))) {
  // Les troupes d'un peuple ensemble (le préfixe de leur nom ; les Atlantes n'en ont pas), puis tout ce qui se bâtit, flotte ou pousse.
  const nom = f.slice(VUE.length), troupe = registre[nom.replace(/(-gestes)?\.(bin|webp)$/, '')]?.troupe, peuple = troupe ? nom.match(/^(sol|orc|mage|nor|mor|sam)-/)?.[0] ?? '' : nom.match(/^(solariens|orques|mages|boreens|morts)-/)?.[0] ?? '';
  const lot = troupe ? 'troupes' : Object.keys(LOTS).find((l) => LOTS[l].test(nom.slice(peuple.length)));
  if (!lot) { console.error(`${f} : dans quel paquet ? (LOTS)`); process.exit(1); }
  const image = nom.endsWith('.webp'), paquet = `paquet-${peuple}${lot}.${image ? 'webp' : 'json'}`, brut = allegees.get(f) ?? fs.readFileSync(path.join(base, f)), ligne = nom.endsWith('.bin') && registre[nom.slice(0, -4)], octets = ligne ? await enTendu(brut, ligne) : brut;
  if (ligne) ligne.tendu = ligne.os ? 1 : 4;
  (paquets[paquet] ||= []).push([nom, octets]); marques[nom] = empreinte(octets);
  fs.rmSync(path.join(base, f));
}
// Chaque troupe : ses planches dans un album, et sa fiche avec celles des autres. Une version ne pèse que 256 Mio : ici, et ici seulement, les planches passent
// en qualité 46 (l'application, elle, les garde sans perte). La transparence des bords n'a plus que cinq nuances ; sa parité, qui marque l'étoffe du camp, reste exacte. Cette étoffe est écrite en gris, et la
// fiche dit la couleur de chaque gris (`etoffe`, rendue par `lirePlanches`) : son bleu ne déborde pas sur la chemise ou la peau voisine, où il se verrait dans l'autre camp.
const TROUPES = 'assets/troupes/', retires = new Set(), POIDS_MAX = 256 * 2 ** 20;
const largeur = (w) => (w.toString('latin1', 12, 16) === 'VP8X' ? w.readUIntLE(24, 3) : w.toString('latin1', 12, 16) === 'VP8L' ? w.readUIntLE(21, 2) & 0x3fff : w.readUIntLE(26, 2) - 1 & 0x3fff) + 1;
const gris = (p, o) => Math.round(0.299 * p[o] + 0.587 * p[o + 1] + 0.114 * p[o + 2]), duCamp = (a) => a > 0 && a % 2 === 0;
const alleger = async (planches) => {   // { geste: webp } → les mêmes en qualité 46, étoffe en gris, et la couleur de chaque gris
  const sommes = new Float64Array(1024), brutes = {};
  for (const [geste, webp] of Object.entries(planches)) {
    const p = (brutes[geste] = await ffmpeg(['-f', 'webp_pipe', '-i', 'pipe:0', '-pix_fmt', 'rgba', '-f', 'rawvideo'], webp));
    for (let o = 0; o < p.length; o += 4) if (duCamp(p[o + 3])) { const g = gris(p, o); for (let c = 0; c < 3; c++) sommes[g * 4 + c] += p[o + c]; sommes[g * 4 + 3]++; p[o] = p[o + 1] = p[o + 2] = g; }
    for (let o = 3; o < p.length; o += 4) if (p[o] > 0 && p[o] < 254) { const n = Math.min(4, Math.round(p[o] / 50)) * 50; p[o] = n && n + (p[o] & 1); }
  }
  const vus = [...Array(256).keys()].filter((g) => sommes[g * 4 + 3]), ton = (g) => [0, 1, 2].map((c) => sommes[g * 4 + c] / sommes[g * 4 + 3]);
  const etoffe = vus.length && Array.from({ length: 256 }, (_, g) => {
    const a = vus.findLast((v) => v <= g) ?? vus[0], z = vus.find((v) => v >= g) ?? vus.at(-1), t = z > a ? (g - a) / (z - a) : 0, [A, Z] = [ton(a), ton(z)];
    return A.reduce((n, v, c) => n * 256 + Math.round(v + (Z[c] - v) * t), 0);
  });
  const images = {};
  for (const [geste, p] of Object.entries(brutes)) {
    const l = largeur(planches[geste]);
    if (p.length % (4 * l)) throw new Error(`${geste} : largeur ${l} ?`);
    images[geste] = await garde('troupe46', p, () => ffmpeg(['-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', `${l}x${p.length / 4 / l}`, '-i', 'pipe:0', '-pix_fmt', 'bgra', '-c:v', 'libwebp', '-quality', '46', '-compression_level', '6', '-f', 'image2pipe'], p));
  }
  return { images, etoffe: etoffe || undefined };
};
// L'ombre au sol, floue par nature : à demi-finesse et en onze nuances, quatre fois plus légère. `lirePlanches` la remet à sa taille (`ombreFois`).
const OMBRE_FOIS = 2, OMBRE_PAS = 16;
const allegerOmbre = async (webp) => {
  const p = await ffmpeg(['-f', 'webp_pipe', '-i', 'pipe:0', '-pix_fmt', 'rgba', '-f', 'rawvideo'], webp), l = largeur(webp), h = p.length / 4 / l, L = Math.ceil(l / OMBRE_FOIS), H = Math.ceil(h / OMBRE_FOIS), q = Buffer.alloc(4 * L * H);
  if (p.length % (4 * l)) throw new Error(`ombre : largeur ${l} ?`);
  for (let y = 0; y < H; y++) for (let x = 0; x < L; x++) {
    let a = 0;
    for (let v = y * OMBRE_FOIS; v < Math.min(h, (y + 1) * OMBRE_FOIS); v++) for (let u = x * OMBRE_FOIS; u < Math.min(l, (x + 1) * OMBRE_FOIS); u++) a += p[(v * l + u) * 4 + 3];
    q[(y * L + x) * 4 + 3] = Math.min(255, Math.round(a / OMBRE_FOIS ** 2 / OMBRE_PAS) * OMBRE_PAS);
  }
  return garde('ombre2', q, () => ffmpeg(['-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', `${L}x${H}`, '-i', 'pipe:0', '-pix_fmt', 'bgra', '-c:v', 'libwebp', '-lossless', '1', '-quality', '100', '-compression_level', '6', '-f', 'image2pipe'], q));
};
const fiches = fichiers.filter((x) => x.startsWith(TROUPES) && x.endsWith('.json')), aFaire = [...fiches], reunis = {}, FICHES = 'assets/troupes/fiches.json', lesFiches = {};   // `reunis[fichier]` : [celui qui le contient, sa vue]
await Promise.all(Array.from({ length: 4 }, async () => {
  for (let fiche; (fiche = aFaire.shift());) {
    const nom = fiche.slice(0, -5), siennes = fichiers.filter((x) => x.startsWith(`${nom}-`) && x.endsWith('.webp') && !fiches.some((y) => y.length > fiche.length && y.startsWith(`${nom}-`) && x.startsWith(`${y.slice(0, -5)}-`)));
    const { ombre, ...planches } = Object.fromEntries(siennes.map((f) => [f.slice(nom.length + 1, -5), fs.readFileSync(path.join(base, f))]));
    const { images, etoffe } = await alleger(planches);
    if (ombre) images.ombre = await allegerOmbre(ombre);
    for (const f of siennes) { retires.add(f); fs.rmSync(path.join(base, f)); }
    const album = `${nom}.webp`, gestes = Object.keys(images);
    if (gestes.length) fs.writeFileSync(path.join(base, album), enAlbum(gestes.map((g) => images[g]), album));
    gestes.forEach((g, i) => { reunis[`${nom}-${g}.webp`] = [album, i]; });
    lesFiches[fiche] = { ...JSON.parse(lire(fiche)), etoffe, ombreFois: ombre && OMBRE_FOIS }; reunis[fiche] = [FICHES]; retires.add(fiche); fs.rmSync(path.join(base, fiche));
  }
}));
// (L'ordre du registre est celui du téléchargement : la nature et le bourg des Atlantes d'abord, les autres peuples ensuite.)
const plusTard = (n) => /^paquet-(solariens|orques|mages|boreens|morts|(sol|orc|mage|nor|mor|sam)-troupes)/.test(n);
for (const [n, p] of Object.entries(paquets).sort(([a], [b]) => plusTard(a) - plusTard(b))) {
  const tout = n.endsWith('.webp') ? enAlbum(p.map(([, o]) => o), n) : Buffer.from(JSON.stringify(Object.fromEntries(p.map(([nom, o]) => [nom, enZ85(o)]))));
  for (const [nom] of p) ou[nom] = n;   // (dans l'ordre des vues)
  poids[n] = [tout.length, p.reduce((t, [, o]) => t + o.length, 0)];
  fs.writeFileSync(path.join(base, VUE, n), tout);
}
fs.writeFileSync(path.join(base, VUE, 'modeles.json'), JSON.stringify({ ...registre, paquets: { ou, poids, marques } }));
fs.writeFileSync(path.join(base, FICHES), JSON.stringify(Object.fromEntries(Object.entries(lesFiches).sort())));
fichiers.splice(0, fichiers.length, ...[...fichiers.filter((f) => !f.startsWith(VUE) && !retires.has(f)), `${VUE}modeles.json`, ...Object.keys(paquets).map((n) => VUE + n)].sort());
// Les petits fichiers que le jeu lit par `fetch` — les sons, les voix — tiennent dans deux paquets : js/paquets.js, lancé avant
// le jeu, répond à leur place. Les bâtiments d'un peuple et les planches des troupes aussi, en albums. (Du jeu, seul `chargerImage`, js/chargement.js, le sait.) En WAV et en MP3, les formats de son qu'une page ouverte à tous admet.
const SONS = { wav: ['-c:a', 'pcm_s16le', '-f', 'wav'], mp3: ['-c:a', 'libmp3lame', '-b:a', '64k', '-f', 'mp3'] };
for (const [paquet, tri, genre] of [['assets/paquet-sons.json', /^assets\/sons\/.*\.mp4$/, 'wav'], ['assets/paquet-voix.json', /^assets\/voix\/.*\.mp4$/, 'mp3']]) {
  const contenu = {};
  const siens = fichiers.filter((x) => tri.test(x)), file = [...siens];
  for (const f of siens) { contenu[f] = ''; reunis[f] = [paquet]; }
  await Promise.all(Array.from({ length: 6 }, async () => {
    for (let f; (f = file.shift());) {
      contenu[f] = await new Promise((ok, non) => execFile('ffmpeg', ['-v', 'error', '-nostdin', '-i', path.join(base, f), '-map_metadata', '-1', ...SONS[genre], 'pipe:1'], { maxBuffer: 1 << 26, encoding: 'buffer' }, (e, son) => (e ? non(e) : ok(enTexte(son, genre)))));
      fs.rmSync(path.join(base, f));
    }
  }));
  fs.writeFileSync(path.join(base, paquet), JSON.stringify(contenu));
}
const murs = {};
for (const f of fichiers) {
  const [, peuple, image] = f.match(/^assets\/(solariens|orques|mages|boreens|morts)\/([\w-]+)\.webp$/) ?? [], visage = f.match(/^assets\/portrait-(sol|orc|mage|nor|mor|sam)?/);
  // (Les portraits d'un peuple ensemble ; les vignettes de teinture, toutes petites, en un seul.)
  const album = peuple ? `assets/paquet-${peuple}${/^(port-|remparts)/.test(image) ? '-rives' : ''}.webp` : visage ? `assets/paquet-portraits${visage[1] ? `-${visage[1]}` : ''}.webp` : f.startsWith('assets/teintures/') ? 'assets/paquet-teintures.webp' : null;
  if (!album) continue;
  (murs[album] ||= []).push(f);
}
for (const [album, siens] of Object.entries(murs)) {
  fs.writeFileSync(path.join(base, album), enAlbum(siens.map((f) => fs.readFileSync(path.join(base, f))), album));
  siens.forEach((f, i) => { reunis[f] = [album, i]; fs.rmSync(path.join(base, f)); });
}
fs.writeFileSync(path.join(base, 'js/paquets.js'), `(() => {
  const OU = ${JSON.stringify(Object.fromEntries(Object.entries(reunis).map(([f, [p, i]]) => [f, i === undefined ? p : [p, i]])))}, ouverts = {}, vrai = window.fetch.bind(window), racine = new URL('./', document.baseURI).pathname;
  ${lire('js/album.js').slice(lire('js/album.js').indexOf('const BLOC')).replace(/^export /gm, '')}
  const ouvrir = (p, options) => {
    if (options?.cache === 'reload') delete ouverts[p];
    return (ouverts[p] ||= vrai(p, options).then(async (r) => {
      if (!r.ok) throw Object.assign(new Error(p + ' : ' + r.status), { status: r.status });
      if (!p.endsWith('.webp')) return r.json();
      setTimeout(() => delete ouverts[p], 20000);   // (ses vues sont lues d'un trait : inutile de le garder en mémoire)
      return vuesDe(new Uint8Array(await r.arrayBuffer()));
    }).catch((e) => { delete ouverts[p]; throw e; }));
  };
  window.MODELES_EN_PAQUETS = true;   // (js/main.js : à la première ouverture, proposer de les télécharger)
  window.EN_PAQUET = (src) => Object.hasOwn(OU, src);   // (js/chargement.js : une image à lire par fetch)
  window.fetch = async (quoi, options) => {
    const chemin = typeof quoi === 'string' ? new URL(quoi, document.baseURI).pathname.replace(racine, '') : '';
    if (!Object.hasOwn(OU, chemin)) return vrai(quoi, options);
    const [p, vue] = [].concat(OU[chemin]), dit = (await ouvrir(p, options))[vue ?? chemin];
    let type = 'image/webp', octets = dit;
    if (typeof dit === 'string') { const [, t, texte] = dit.match(/^data:([^;]+);base64,(.*)$/); type = t; octets = Uint8Array.from(atob(texte), (c) => c.charCodeAt(0)); }
    else if (vue === undefined) { type = 'application/json'; octets = new TextEncoder().encode(JSON.stringify(dit)); }
    return new Response(options?.method === 'HEAD' ? null : octets, { status: 200, headers: { 'content-type': type, 'content-length': String(octets.byteLength) } });
  };
})();
`);
// Une langue : ses cahiers dans le fichier qui les réunit (cinq fichiers au lieu de quarante).
for (const f of fichiers.filter((x) => /^js\/langues\/\w+\.js$/.test(x))) {
  const texte = lire(f).replace(/^import (\w+) from '\.\/(\w+\/\w+\.js)';$/gm, (_, nom, cahier) => {
    const source = lire(`js/langues/${cahier}`), corps = source.replace(/^export default /m, `const ${nom} = `);
    if (/^import /m.test(source) || corps === source) { console.error(`${cahier} : cahier inattendu`); process.exit(1); }
    fs.rmSync(path.join(base, 'js/langues', cahier)); reunis[`js/langues/${cahier}`] = [f];
    return corps;
  });
  fs.writeFileSync(path.join(base, f), texte);
}
// Les feuilles de style, dans leur ordre, en une seule (les chemins des images se lisent du même dossier).
const feuilles = [...page.matchAll(/<link rel="stylesheet" href="(css\/[\w-]+\.css)">/g)].map((m) => m[1]), ENSEMBLE = 'css/ensemble.css';
if (feuilles.length < 2 || fichiers.some((f) => f.endsWith('.css') && !feuilles.includes(f)) || feuilles.some((f) => /@import|@charset/.test(lire(f)))) { console.error('index.html : feuilles de style inattendues'); process.exit(1); }
fs.writeFileSync(path.join(base, ENSEMBLE), feuilles.map((f) => { fs.rmSync(path.join(base, f)); reunis[f] = [ENSEMBLE]; return lire(f); }).join('\n'));
feuilles.forEach((f, i) => { page = page.replace(`<link rel="stylesheet" href="${f}">`, i ? '' : `<link rel="stylesheet" href="${ENSEMBLE}">`); });
// Les scripts du jeu, réunis (quatre-vingt-dix fichiers en une quinzaine), tels qu'ils sont écrits : ni raccourcis ni brouillés. Ceux de PORTES restent joignables à leur nom.
const PORTES = ['main', 'sprites', 'audio', 'sons', 'langue', 'chargement'].map((n) => `js/${n}.js`).filter((f) => fs.existsSync(path.join(base, f)));
execFileSync('npx', ['--yes', 'esbuild@0.28.2', ...PORTES, '--bundle', '--splitting', '--format=esm', '--charset=utf8', '--outbase=js', '--outdir=js-reunis', '--chunk-names=morceaux/[name]-[hash]', '--log-level=warning'], { cwd: base, stdio: ['ignore', 'inherit', 'inherit'] });
for (const f of fichiers.filter((x) => x.startsWith('js/'))) reunis[f] ??= ['js/main.js'];
fs.copyFileSync(path.join(base, 'js/paquets.js'), path.join(base, 'js-reunis/paquets.js')); fs.rmSync(path.join(base, 'js'), { recursive: true }); fs.renameSync(path.join(base, 'js-reunis'), path.join(base, 'js'));
const scripts = fs.readdirSync(path.join(base, 'js'), { recursive: true }).map((f) => `js/${f}`).filter((f) => f.endsWith('.js'));
page = page.replace('<script type="module" src="js/main.js"></script>', '<script src="js/paquets.js"></script>\n<script type="module" src="js/main.js"></script>');
if (!page.includes('js/paquets.js')) { console.error('index.html : où lancer le jeu ?'); process.exit(1); }
fs.writeFileSync(path.join(base, 'index.html'), page);
fichiers.splice(0, fichiers.length, ...new Set([...fichiers.filter((f) => !reunis[f]), ...scripts, ...Object.values(reunis).map(([p]) => p).filter((p) => !p.startsWith('js/'))].sort()));
fichiers.sort();
if (fichiers.length + 1 > LIMITE) { console.error(`${fichiers.length + 1} fichiers : une version n'en tient que ${LIMITE}`); process.exit(1); }

// Répartis en envois ; la page est dans le premier, qui crée l'artefact.
const envois = [[]]; let charge = 0;
for (const f of ['index.html', ...fichiers]) {
  const t = fs.statSync(path.join(base, f)).size;
  if (charge + t > mo * 1e6 || envois.at(-1).length >= +nb) { envois.push([]); charge = 0; }
  envois.at(-1).push({ as: f, path: path.join(base, f) }); charge += t;
}
fs.writeFileSync(path.join(base, 'envois.json'), JSON.stringify(envois));
const pese = fichiers.reduce((s, f) => s + fs.statSync(path.join(base, f)).size, fs.statSync(path.join(base, 'index.html')).size);
if (pese > POIDS_MAX) { console.error(`${(pese / 2 ** 20).toFixed(1)} Mio : une version n'en pèse que 256 (baisser la qualité des planches)`); process.exit(1); }
console.log(`${fichiers.length + 1} fichiers, ${(pese / 2 ** 20).toFixed(1)} Mio, ${envois.length} envois (${envois.map((e) => e.length).join(' + ')})`);
