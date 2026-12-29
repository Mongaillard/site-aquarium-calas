#!/usr/bin/env node
// Prépare le jeu pour une page hébergée d'un seul tenant (un artefact de claude.ai) :
//
//     node outils/artefact.mjs <dossier> [Mo par envoi] [fichiers par envoi]
//
// Copie ce que le jeu charge vraiment (la liste du cache hors ligne, sw.js), sans service worker ni manifeste — une
// page hébergée les refuse —, et écrit `envois.json` : les fichiers répartis en envois assez petits pour être acceptés.
// Une version ne tient que 512 fichiers : les feuilles de style n'en font qu'une, les modèles de la vue à 360° partent en paquets, ceux qui servent ensemble
// dans le même (relus par `octets`, js/vue360.js), et les images d'une troupe en un seul fichier (`lirePlanches`, js/modele3d.js).
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';

const RACINE = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const [sortie, mo = '55', nb = '250'] = process.argv.slice(2);
if (!sortie) { console.error('Dossier de sortie ?'); process.exit(1); }
const lire = (f) => fs.readFileSync(path.join(RACINE, f), 'utf8');
const caches = [...lire('sw.js').matchAll(/'\.\/([^']+)'/g)].map((m) => m[1]);
// Les musiques et les modèles de la vue à 360° se chargent à la demande, hors du cache : on les prend aussi. Le reste des modules suit js/ en entier.
const dossier = (d, garde) => fs.readdirSync(path.join(RACINE, d), { recursive: true }).map((f) => `${d}/${f}`)
  .filter((f) => fs.statSync(path.join(RACINE, f)).isFile() && garde(f));
const fichiers = [...new Set([...caches, ...dossier('js', (f) => f.endsWith('.js')), ...dossier('assets/musique', (f) => f.endsWith('.mp4')), ...dossier('assets/vue360', () => true)])]
  .filter((f) => !['index.html', 'manifest.webmanifest', 'sw.js'].includes(f)).sort();

// Sans service worker, la page ne marche pas hors ligne : la note de l'accueil qui le promet s'en va aussi.
let page = lire('index.html').replace(/\s*<link rel="manifest"[^>]*>/, '').replace(/\s*<p class="credits" id="note-autonome"[^]*?<\/p>/, '');
const phrase = 'Un jeu de stratégie en temps réel jouable au doigt, dans l’esprit des grands classiques du genre : on récolte, on bâtit la cité de l’un des quatre peuples, on lève une armée et une flotte, et l’on affronte l’ordinateur. Deux vues, à passer d’un appui : la plongeante, et une à 360° en vraie 3D qui tourne et s’incline sous deux doigts. Décors et troupes réalistes en images calculées. Jeu de construction de base et de bataille, RTS mobile, en français.';
page = page.replace(/(<title>[^<]*<\/title>)/, `$1\n  <meta name="claude:search" content="${phrase}">`);
if (page.includes('rel="manifest"') || page.includes('note-autonome') || !page.includes('claude:search')) { console.error('index.html : en-tête inattendu'); process.exit(1); }

const base = path.resolve(sortie); fs.mkdirSync(base, { recursive: true });
for (const f of fichiers) { const d = path.join(base, f); fs.mkdirSync(path.dirname(d), { recursive: true }); fs.copyFileSync(path.join(RACINE, f), d); }
fs.writeFileSync(path.join(base, 'index.html'), page);

const LIMITE = 512, VUE = 'assets/vue360/', LOTS = {
  betes: /^(cerf|biche|cochon)/, nature: /^troncs|^(chene|cypres|olivier|parasol|sapin|saule|or|baies)-\d/, tropiques: /^(cocotier|palmier|bananier|flamboyant)-\d/, desert: /^(dattier|acacia|mort)-\d/, toundra: /^(epicea|meleze|bouleau)-\d/, neige: /^(sapin|epicea|mort)-neige-\d/, bateaux: /^(bateau-peche|trireme)/, 'grand-navire': /^grand-navire/,
  bourg: /^(centre-ville|caserne)/, vivres: /^(maison|moulin|ferme|champ)/, camps: /^camp-/, chantiers: /^chantier-/, armee: /^(archerie|ecurie|forge)/, siege: /^(atelier-siege|temple|tour-guet)/, port: /^port-/, remparts: /^remparts/,
};
// Un paquet s'ouvre sur son nom de format : c'est un contenant, pas l'image ou le modèle qui y vient en premier.
const ENTETE = Buffer.from('AEM-PAQUET-360\n\0');
const paquets = {}, registre = JSON.parse(lire(`${VUE}modeles.json`)), rangs = {};
for (const f of fichiers.filter((x) => x.startsWith(VUE) && !x.endsWith('.json'))) {
  const nom = f.slice(VUE.length), peuple = nom.match(/^(solariens|orques|mages)-/)?.[0] ?? '', lot = Object.keys(LOTS).find((l) => LOTS[l].test(nom.slice(peuple.length)));
  if (!lot) { console.error(`${f} : dans quel paquet ? (LOTS)`); process.exit(1); }
  const p = (paquets[`paquet-${peuple}${lot}.bin`] ||= { morceaux: [ENTETE], taille: ENTETE.length }), octets = fs.readFileSync(path.join(base, f));
  rangs[nom] = [`paquet-${peuple}${lot}.bin`, p.taille, octets.length]; p.morceaux.push(octets); p.taille += octets.length;
  fs.rmSync(path.join(base, f));
}
// Chaque troupe : ses planches bout à bout, leurs places dans sa fiche.
const TROUPES = 'assets/troupes/', retires = new Set(), ajoutes = [];
for (const fiche of fichiers.filter((x) => x.startsWith(TROUPES) && x.endsWith('.json'))) {
  const nom = fiche.slice(0, -5), siens = fichiers.filter((x) => x.startsWith(`${nom}-`) && x.endsWith('.webp') && !fichiers.some((y) => y.endsWith('.json') && y.length > fiche.length && y.startsWith(`${nom}-`) && x.startsWith(`${y.slice(0, -5)}-`)));
  const morceaux = [ENTETE], places = {}; let taille = ENTETE.length;
  for (const f of siens) { const octets = fs.readFileSync(path.join(base, f)); places[f.slice(nom.length + 1, -5)] = [taille, octets.length]; morceaux.push(octets); taille += octets.length; retires.add(f); fs.rmSync(path.join(base, f)); }
  fs.writeFileSync(path.join(base, `${nom}.bin`), Buffer.concat(morceaux)); ajoutes.push(`${nom}.bin`);
  fs.writeFileSync(path.join(base, fiche), JSON.stringify({ ...JSON.parse(lire(fiche)), paquet: { fichier: `${nom}.bin`, places } }));
}
for (const [n, p] of Object.entries(paquets)) fs.writeFileSync(path.join(base, VUE, n), Buffer.concat(p.morceaux));
fs.writeFileSync(path.join(base, VUE, 'modeles.json'), JSON.stringify({ ...registre, paquets: rangs }));
fichiers.splice(0, fichiers.length, ...[...fichiers.filter((f) => !f.startsWith(VUE) && !retires.has(f)), ...ajoutes, `${VUE}modeles.json`, ...Object.keys(paquets).map((n) => VUE + n)].sort());
// Les petits fichiers que le jeu lit par `fetch` — les sons, les voix, les fiches des troupes — tiennent dans trois paquets :
// js/paquets.js, lancé avant le jeu, répond à leur place. (Rien d'autre du jeu n'en sait quoi que ce soit.)
const reunis = {};
for (const [paquet, tri] of Object.entries({ 'assets/paquet-sons.bin': /^assets\/sons\/.*\.mp4$/, 'assets/paquet-voix.bin': /^assets\/voix\/.*\.mp4$/, 'assets/paquet-fiches.bin': /^assets\/troupes\/.*\.json$/ })) {
  const morceaux = [ENTETE]; let taille = ENTETE.length;
  for (const f of fichiers.filter((x) => tri.test(x))) { const octets = fs.readFileSync(path.join(base, f)); reunis[f] = [paquet, taille, octets.length]; morceaux.push(octets); taille += octets.length; fs.rmSync(path.join(base, f)); }
  fs.writeFileSync(path.join(base, paquet), Buffer.concat(morceaux));
}
fs.writeFileSync(path.join(base, 'js/paquets.js'), `(() => {
  const OU = ${JSON.stringify(reunis)}, TYPES = { mp4: 'audio/mp4', json: 'application/json' }, ouverts = {}, vrai = window.fetch.bind(window), racine = new URL('./', document.baseURI).pathname;
  const ouvrir = (p) => (ouverts[p] ||= vrai(p).then((r) => { if (!r.ok) throw new Error(p + ' : ' + r.status); return r.arrayBuffer(); }).catch((e) => { delete ouverts[p]; throw e; }));
  window.fetch = async (quoi, options) => {
    const chemin = typeof quoi === 'string' ? new URL(quoi, document.baseURI).pathname.replace(racine, '') : '', place = Object.hasOwn(OU, chemin) ? OU[chemin] : null;
    if (!place) return vrai(quoi, options);
    const [paquet, debut, taille] = place, type = TYPES[chemin.split('.').pop()] || 'application/octet-stream', headers = { 'content-type': type, 'content-length': String(taille) };
    return new Response(options?.method === 'HEAD' ? null : (await ouvrir(paquet)).slice(debut, debut + taille), { status: 200, headers });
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
page = page.replace('<script type="module" src="js/main.js"></script>', '<script src="js/paquets.js"></script>\n<script type="module" src="js/main.js"></script>');
if (!page.includes('js/paquets.js')) { console.error('index.html : où lancer le jeu ?'); process.exit(1); }
fs.writeFileSync(path.join(base, 'index.html'), page);
fichiers.splice(0, fichiers.length, ...[...fichiers.filter((f) => !reunis[f]), 'js/paquets.js', ...new Set(Object.values(reunis).map(([p]) => p).filter((p) => !fichiers.includes(p)))].sort());
if (fichiers.length + 1 > LIMITE) { console.error(`${fichiers.length + 1} fichiers : une version n'en tient que ${LIMITE}`); process.exit(1); }

// Répartis en envois ; la page est dans le premier, qui crée l'artefact.
const envois = [[]]; let poids = 0;
for (const f of ['index.html', ...fichiers]) {
  const t = fs.statSync(path.join(base, f)).size;
  if (poids + t > mo * 1e6 || envois.at(-1).length >= +nb) { envois.push([]); poids = 0; }
  envois.at(-1).push({ as: f, path: path.join(base, f) }); poids += t;
}
fs.writeFileSync(path.join(base, 'envois.json'), JSON.stringify(envois));
console.log(`${fichiers.length + 1} fichiers, ${(fichiers.reduce((s, f) => s + fs.statSync(path.join(base, f)).size, 0) / 1e6).toFixed(1)} Mo, ${envois.length} envois (${envois.map((e) => e.length).join(' + ')})`);
