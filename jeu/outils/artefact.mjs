#!/usr/bin/env node
// Prépare le jeu pour une page hébergée d'un seul tenant (un artefact de claude.ai) :
//
//     node outils/artefact.mjs <dossier> [Mo par envoi] [fichiers par envoi]
//
// Copie ce que le jeu charge vraiment (la liste du cache hors ligne, sw.js), sans service worker ni manifeste — une
// page hébergée les refuse —, et écrit `envois.json` : les fichiers répartis en envois assez petits pour être acceptés.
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
const phrase = 'Un jeu de stratégie en temps réel jouable au doigt, dans l’esprit des grands classiques du genre : on récolte, on bâtit une cité atlante ou solarienne, on lève une armée et une flotte, et l’on affronte l’ordinateur. Deux vues, à passer d’un appui : la plongeante, et une à 360° en vraie 3D qui tourne et s’incline sous deux doigts. Décors et troupes réalistes en images calculées. Jeu de construction de base et de bataille, RTS mobile, en français.';
page = page.replace(/(<title>[^<]*<\/title>)/, `$1\n  <meta name="claude:search" content="${phrase}">`);
if (page.includes('rel="manifest"') || page.includes('note-autonome') || !page.includes('claude:search')) { console.error('index.html : en-tête inattendu'); process.exit(1); }

const base = path.resolve(sortie); fs.mkdirSync(base, { recursive: true });
for (const f of fichiers) { const d = path.join(base, f); fs.mkdirSync(path.dirname(d), { recursive: true }); fs.copyFileSync(path.join(RACINE, f), d); }
fs.writeFileSync(path.join(base, 'index.html'), page);

// Répartis en envois ; la page est dans le premier, qui crée l'artefact.
const envois = [[]]; let poids = 0;
for (const f of ['index.html', ...fichiers]) {
  const t = fs.statSync(path.join(base, f)).size;
  if (poids + t > mo * 1e6 || envois.at(-1).length >= +nb) { envois.push([]); poids = 0; }
  envois.at(-1).push({ as: f, path: path.join(base, f) }); poids += t;
}
fs.writeFileSync(path.join(base, 'envois.json'), JSON.stringify(envois));
console.log(`${fichiers.length + 1} fichiers, ${(fichiers.reduce((s, f) => s + fs.statSync(path.join(base, f)).size, 0) / 1e6).toFixed(1)} Mo, ${envois.length} envois (${envois.map((e) => e.length).join(' + ')})`);
