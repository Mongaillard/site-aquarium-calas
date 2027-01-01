// Les troupes animées de la vue à 360° (js/troupes360.js), sans navigateur : leurs poses rangées pour la carte graphique, leur
// teinture, et ce que l'atelier a livré — chaque modèle du registre a les gestes, les foulées et les durées de ses planches.
// Ce qu'on en voit à l'écran : test/troupes360.test.mjs.
//     node test/troupes360.test.js     (MODELES=<dossier> : les troupes que l'atelier vient d'y écrire, avant de les poser dans assets/vue360)
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { CIVILISATIONS, UNIT_TYPES } from '../js/config.js';
import { decodeGestes, decodeModele } from '../js/modele360.js';
import { positionImage } from '../js/render.js';
import { nomDeTroupe } from '../js/sprites.js';
import { reglesDeTeinture, acierDeTeinture } from '../js/teintures.js';
import { enDemi, ligneDe, partDe, partDEtoffe, rangerPoses, teindreModele } from '../js/troupes360.js';
import { mannequinDe } from './mannequin.mjs';

let echecs = 0;
const check = (nom, ok, detail = '') => { console.log(`[${ok ? '  ok  ' : ' FAIL '}] ${nom}${detail ? ` — ${detail}` : ''}`); if (!ok) echecs++; };
const JEU = path.join(path.dirname(fileURLToPath(import.meta.url)), '..'), lire = (f) => JSON.parse(fs.readFileSync(path.join(JEU, f))), DEPOT = process.env.MODELES || path.join(JEU, 'assets/vue360');

console.log('--- Les poses ---');
{
  // Relire un nombre de seize bits, comme la carte graphique.
  const relu = (h) => { const e = (h >> 10) & 31, m = h & 1023; return (h & 0x8000 ? -1 : 1) * (e ? (1 + m / 1024) * 2 ** (e - 15) : (m / 1024) * 2 ** -14); };
  let pire = 0; for (let i = -4000; i <= 4000; i++) { const v = i / 1000 + i * 1e-7; pire = Math.max(pire, Math.abs(relu(enDemi(v)) - v) / Math.max(1e-3, Math.abs(v))); }
  check('un nombre sur seize bits revient à un demi-millième près', pire < 5.1e-4 && relu(enDemi(0)) === 0 && relu(enDemi(1)) === 1 && relu(enDemi(-2.5)) === -2.5 && Math.abs(relu(enDemi(3e-6)) - 3e-6) < 1e-7 && enDemi(1e9) === 0x7bff, `écart ${pire.toExponential(1)}`);

  const r = { os: 1, gestes: { marche: [0, 4, 1, 1, 30], mort: [4, 3, 1.2, 0, 0] } }, g = new Float32Array(7 * 12).map((_, i) => Math.floor(i / 12)), { lignes, haut, clips } = rangerPoses(g, r), dit = (i) => lignes[i * 12];
  check('chaque geste est rangé, une boucle répète sa première image au bout', haut === 8 && clips.mort.debut === 5 && [0, 1, 2, 3, 4, 5, 6, 7].map(dit).join() === '0,1,2,3,0,4,5,6', [0, 1, 2, 3, 4, 5, 6, 7].map(dit).join());
  check('la part d’un geste donne sa ligne : une boucle se referme, un geste unique finit sur sa dernière image', ligneDe(clips.marche, 0) === 0 && ligneDe(clips.marche, 0.875) === 3.5 && ligneDe(clips.marche, 1) === 0 && ligneDe(clips.mort, 1) === 7 && ligneDe(clips.mort, 0.5) === 6 && ligneDe(clips.mort, 4) === 7);
  // Une planche de 16 images et un modèle de 24 en sont au même point du geste au même instant.
  const planche = { images: 16, duree: 1.6, boucle: true }, coup = { images: 12, duree: 0.9, boucle: false };
  check('la part est celle de la planche, quel que soit le nombre d’images', [0, 0.3, 1.1, 1.59].every((t) => Math.abs(partDe(planche, positionImage(planche, t)) - t / 1.6) < 1e-9) && [0, 0.3, 0.9].every((t) => Math.abs(partDe(coup, positionImage(coup, t)) - t / 0.9) < 1e-9) && partDe({ images: 1, boucle: false }, 0) === 0);
}

console.log('\n--- La teinture ---');
{
  const cle = 'norMilitia', regles = reglesDeTeinture('jade', cle), acier = acierDeTeinture('jade', cle), p = new Uint8Array([128, 124, 120, 255, 128, 124, 120, 128, 128, 124, 120, 191, 40, 74, 190, 128, 214, 160, 128, 255]);
  teindreModele(p, regles, acier);
  const [plein, etoffe, demi] = [0, 4, 8].map((i) => [...p.slice(i, i + 4)]);
  check('l’acier devient de jade, l’étoffe du camp ne bouge pas, entre les deux on fond', plein[1] > plein[0] + 40 && etoffe.join() === '128,124,120,128' && demi[0] < 128 && demi[0] > plein[0] && [...p.slice(12)].join() === '40,74,190,128,214,160,128,255', JSON.stringify([plein, etoffe, demi]));
  check('la doublure vue de dos est repoussée : elle ne perce pas l’étoffe', /w\.z - \.022 \* pose\.w \* clamp\(/.test(fs.readFileSync(new URL('../js/vue360-matieres.js', import.meta.url), 'utf8')));
  check('… et l’opacité, qui dit l’étoffe, reste telle quelle', [3, 7, 11, 15, 19].map((i) => p[i]).join() === '255,128,191,128,255' && partDEtoffe(255) === 0 && partDEtoffe(128) === 1 && partDEtoffe(0) === 1);
}

console.log('\n--- Le modèle, tel que l’atelier l’écrit ---');
{
  for (const loin of [false, true]) {
    const m = mannequinDe(lire('assets/troupes/nor-guerrier.json'), { loin, maille: 3 }), d = await decodeModele(m.forme, m.ligne), g = await decodeGestes(m.gestes, m.ligne), L = m.ligne;
    const parts = Array.from({ length: L.n }, (_, i) => d.parts[4 * i] + d.parts[4 * i + 1] + d.parts[4 * i + 2] + d.parts[4 * i + 3]);
    check(`un corps à ${L.os} os se relit${loin ? ', sa version légère comprise' : ''}`, d.facettes.length === L.i && Math.max(...d.facettes) === L.n - 1 && parts.every((s) => s === 255) && Math.max(...d.attaches) < L.os && g.length === L.os * 12 * Object.values(L.gestes).reduce((n, [, i]) => n + i, 0) && (loin ? d.legeres.length === L.loin && Math.max(...d.legeres) < L.n : d.legeres === null));
  }
}

console.log('\n--- Les troupes livrées ---');
{
  const registre = JSON.parse(fs.readFileSync(path.join(DEPOT, 'modeles.json'))), livrees = Object.entries(registre).filter(([, r]) => r.troupe), noms = new Set(), tous = (r) => Object.values(r.gestes);
  for (const civ of Object.keys(CIVILISATIONS)) for (const [type, d] of Object.entries(UNIT_TYPES)) if (!d.naval && d.class !== 'animal') { const n = nomDeTroupe(type, civ); if (n) noms.add(n); }
  check('un bâtiment, une troupe inconnue : pas de planche', nomDeTroupe('towncenter', 'boreen') === null && nomDeTroupe('militia', 'boreen') === 'nor-guerrier' && nomDeTroupe('ram', 'boreen') === 'nor-belier', `${noms.size} troupes au jeu`);
  // Un peuple en préparation n'a pas encore donné ses noms au jeu : ses modèles se comparent déjà à leurs planches.
  const enAtelier = (n) => [['samourai', 'sam-'], ['ocelan', 'jun-']].some(([civ, debut]) => CIVILISATIONS[civ].enPreparation && n.startsWith(debut));
  const faux = [];
  for (const [nom, r] of livrees) {
    const dire = (quoi) => faux.push(`${nom} : ${quoi}`), existe = (f) => fs.existsSync(path.join(DEPOT, f));
    if (!noms.has(nom) && !enAtelier(nom)) { dire('aucune troupe de ce nom'); continue; }
    if (!existe(`${nom}.bin`) || !existe(`${nom}-gestes.bin`) || !existe(`${r.image}.webp`)) { dire('fichier absent'); continue; }
    const { clips } = lire(`assets/troupes/${nom}.json`);
    for (const [geste, c] of Object.entries(clips)) {
      if (geste.endsWith('-virage')) continue;
      const g = r.gestes[geste]; if (!g) { dire(`pas de geste « ${geste} »`); continue; }
      if (!!g[3] !== !!c.boucle) dire(`« ${geste} » ${c.boucle ? 'doit' : 'ne doit pas'} boucler`);
      if (Math.abs(g[2] / c.duree - 1) > 0.02) dire(`« ${geste} » dure ${g[2]} s, sa planche ${c.duree}`);
      if (c.cycle && Math.abs(g[4] / c.cycle - 1) > 0.03) dire(`foulée de ${g[4]}, sa planche ${c.cycle}`);
    }
    if (!(r.n < 65536 && r.os <= 256 && r.echelle > 0.2 && r.echelle < 6)) dire(`${r.n} sommets, ${r.os} os, échelle ${r.echelle}`);
    try {
      const lu = (f) => fs.readFileSync(path.join(DEPOT, f)), d = await decodeModele(lu(`${nom}.bin`), r), g = await decodeGestes(lu(`${nom}-gestes.bin`), r);
      if (d.attaches.some((o) => o >= r.os) || g.length !== r.os * 12 * Math.max(...tous(r).map(([a, n]) => a + n))) dire('os ou gestes en trop');
    } catch (e) { dire(e.message); }
  }
  check(`${livrees.length} troupe(s) au registre : fichiers, gestes, durées et foulées de leurs planches`, faux.length === 0, faux.slice(0, 8).join(' | '));
}

console.log(echecs ? `\n❌ ${echecs} échec(s)` : '\n✅ Les troupes à 360° sont d’accord avec leurs planches');
process.exit(echecs ? 1 : 0);
