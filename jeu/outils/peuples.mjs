#!/usr/bin/env node
// ---------------------------------------------------------------------------
// L'équilibre des peuples : ils se rencontrent deux à deux, entre ordinateurs.
//
//     npm run peuples                       → Express, 40 cartes, toutes les rencontres
//     npm run peuples -- escarmouche 40     → un autre format, un autre nombre de cartes
//     npm run peuples -- express 40 orque   → les rencontres d'un seul peuple
//     npm run peuples -- express 40 orque:mage   → une seule rencontre
//     npm run peuples -- express 40 orque "C.orque.mods.vieDesBatiments = 80"
//                                           → la même mesure avec un réglage retouché : `C` est
//                                             CIVILISATIONS (js/config.js), et `P` POUVOIRS (js/pouvoirs.js), changés
//                                             avant la première partie
//     SANS=1 npm run peuples                → sans le pouvoir de chaque peuple (js/pouvoirs.js)
//     SANS=mage npm run peuples             → sans celui d'un seul peuple
//     GRAINES=880011 npm run peuples        → d'autres cartes : un réglage se confirme là où il n'a pas été cherché
//
// Chaque carte se joue deux fois, les peuples échangeant leurs places : la carte
// ne favorise alors personne. Sans aucun trait, le résultat est exactement
// moitié-moitié — c'est le zéro de la mesure. À 80 parties, un écart de moins de
// dix points n'est pas un écart : c'est le bruit. Pour départager deux réglages voisins,
// il en faut deux ou trois cents. Quatre rencontres se jouent à la
// fois, une par processeur (COEURS=2 pour en laisser à d'autres).
//
// Les traits des peuples (js/config.js, CIVILISATIONS) se règlent ici : aucun
// peuple ne doit l'emporter nettement. C'est une mesure entre ordinateurs — elle
// dit que les règles ne penchent pas, pas que les peuples sont aussi agréables
// à jouer les uns que les autres.
//
// Aucune dépendance : Node seul.
// ---------------------------------------------------------------------------

import path from 'node:path';
import os from 'node:os';
import { fileURLToPath } from 'node:url';
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads';

const ICI = fileURLToPath(import.meta.url);
const RACINE = path.join(path.dirname(ICI), '..');
const { CIVILISATIONS, peuplesOfferts, GAME_MODES } = await import(path.join(RACINE, 'js/config.js'));

/** Un lot de cartes entre deux peuples : ce que chacun a gagné, perdu et récolté. */
async function jouer({ format, peuples, de, a, retouche }) {
  const { World } = await import(path.join(RACINE, 'js/game.js'));
  const { POUVOIRS } = await import(path.join(RACINE, 'js/pouvoirs.js'));
  if (retouche) new Function('C', 'P', retouche)(CIVILISATIONS, POUVOIRS);
  const sans = process.env.SANS || '', pouvoirs = peuples.map((id) => sans !== '1' && sans !== id);
  const gains = [0, 0], pertes = [0, 0], recolte = [0, 0];
  let egalites = 0, nettes = 0, duree = 0;
  for (let carte = de; carte < a; carte++) {
    for (const ordre of [[0, 1], [1, 0]]) {
      const monde = new World({ mode: format, difficulty: 'normal', seed: (Number(process.env.GRAINES) || 1000) + carte * 7919, civs: ordre.map((i) => peuples[i]), places: ['ordinateur', 'ordinateur'], pouvoirs: ordre.map((i) => pouvoirs[i]) });
      // (Un format sans chronomètre s'arrête de lui-même ; à défaut, au bout de 45 minutes de jeu.)
      const plafond = 20 * 60 * (GAME_MODES[format].timeLimit ? 25 : 45);
      for (let pas = 0; pas < plafond && !monde.gameOver; pas++) monde.update(1 / 20);
      const fin = monde.gameOver;
      if (!fin || fin.winner < 0) egalites++;
      else { gains[ordre[fin.winner]]++; if (!fin.timeUp) nettes++; }
      duree += monde.time;
      monde.players.forEach((joueur, i) => {
        pertes[ordre[i]] += joueur.stats.lost;
        recolte[ordre[i]] += joueur.stats.gathered.food + joueur.stats.gathered.wood + joueur.stats.gathered.gold;
      });
    }
  }
  return { gains, pertes, recolte, egalites, nettes, duree };
}

if (!isMainThread) {
  parentPort.postMessage(await jouer(workerData));
} else {
  const [format = 'express', cartes = '40', choix = '', retouche = ''] = process.argv.slice(2);
  if (!GAME_MODES[format] || GAME_MODES[format].equipes) {
    console.error(`Format inconnu, ou par équipes : ${format}`);
    process.exit(1);
  }
  // (Un peuple en préparation ne se mesure que si on le demande par son identifiant.)
  const tous = [...new Set([...peuplesOfferts().map((c) => c.id), ...choix.split(':').filter((id) => Object.hasOwn(CIVILISATIONS, id))])];
  let rencontres = tous.flatMap((x, i) => tous.slice(i + 1).map((y) => [x, y]));
  if (choix.includes(':')) rencontres = [choix.split(':')];
  else if (choix) rencontres = rencontres.filter((r) => r.includes(choix));
  const inconnu = rencontres.flat().find((id) => !tous.includes(id));
  if (inconnu || rencontres.length === 0) {
    console.error(`Peuple inconnu : ${inconnu || choix} (${tous.join(', ')})`);
    process.exit(1);
  }
  const debut = Date.now(), LOT = 5, taches = [];
  rencontres.forEach((peuples, r) => {
    for (let de = 0; de < Number(cartes); de += LOT) taches.push({ r, format, peuples, de, a: Math.min(Number(cartes), de + LOT), retouche });
  });
  const totaux = rencontres.map(() => ({ gains: [0, 0], pertes: [0, 0], recolte: [0, 0], egalites: 0, nettes: 0, duree: 0 }));
  const ouvrier = async () => {
    for (let t = taches.shift(); t; t = taches.shift()) {
      const lot = await new Promise((ok, non) => { const w = new Worker(ICI, { workerData: t }); w.once('message', ok); w.once('error', non); });
      const total = totaux[t.r];
      for (const cle of ['gains', 'pertes', 'recolte']) lot[cle].forEach((v, i) => { total[cle][i] += v; });
      for (const cle of ['egalites', 'nettes', 'duree']) total[cle] += lot[cle];
    }
  };
  await Promise.all(Array.from({ length: Number(process.env.COEURS) || Math.min(4, os.cpus().length) }, ouvrier));
  const parties = Number(cartes) * 2, bilan = Object.fromEntries(tous.map((id) => [id, [0, 0]]));
  console.log(`${GAME_MODES[format].name} — ${parties} parties par rencontre, entre ordinateurs${process.env.SANS ? (process.env.SANS === '1' ? ', sans aucun pouvoir' : `, sans le pouvoir : ${process.env.SANS}`) : ''}${retouche ? ` (réglage retouché : ${retouche})` : ''}`);
  rencontres.forEach((peuples, r) => {
    const t = totaux[r], tranchees = t.gains[0] + t.gains[1];
    const camp = (i) => `${CIVILISATIONS[peuples[i]].name} ${t.gains[i]} (${tranchees ? Math.round((100 * t.gains[i]) / tranchees) : 0} %, ${t.pertes[i]} pertes, ${Math.round(t.recolte[i] / parties)} de récolte)`;
    console.log(`  ${camp(0)}  —  ${camp(1)}  ·  ${t.egalites} égalité(s), ${t.nettes} avant la fin du temps, ${Math.round(t.duree / parties)} s de jeu`);
    peuples.forEach((id, i) => { bilan[id][0] += t.gains[i]; bilan[id][1] += tranchees; });
  });
  if (rencontres.length > 1) for (const id of tous) if (bilan[id][1]) console.log(`  ${CIVILISATIONS[id].name.padEnd(10)} ${Math.round((100 * bilan[id][0]) / bilan[id][1])} % de victoires en tout`);
  console.log(`  ${Math.round((Date.now() - debut) / 1000)} s de calcul`);
}
