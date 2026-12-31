#!/usr/bin/env node
// ---------------------------------------------------------------------------
// Les pouvoirs au banc d'essai : deux armées de même valeur se rencontrent en terrain découvert, quatre fois —
//
//     sans aucun pouvoir · l'un a le sien · l'autre a le sien · les deux
//
// — pour chaque rencontre de peuples et trois armées types. Le premier cas mesure les peuples eux-mêmes, le
// dernier leurs pouvoirs l'un contre l'autre ; ceux du milieu disent ce qu'un pouvoir apporte à qui l'a seul.
//
//     npm run duels                    → toutes les rencontres, 12 terrains
//     npm run duels -- 30 orque        → 30 terrains, les rencontres des Gorvaks
//     npm run duels -- 30 orque:mage "P.rage.force = 130"
//                                      → avec un réglage retouché : `P` est POUVOIRS (js/pouvoirs.js), `C`
//                                        CIVILISATIONS (js/config.js)
//
// Les deux armées ont les mêmes troupes, donc le même prix (il est le même pour tous les peuples) ; chacune se
// tient une fois à gauche, une fois à droite. Celle qui a son pouvoir l'a prêt en arrivant : jauge ou réserve
// pleine, midi au moment du choc. Ce que coûte de le préparer se mesure en parties entières (outils/peuples.mjs).
//
// « Avance » : ce qui reste debout du vainqueur, en part de sa valeur de départ, moins ce qui reste de l'autre,
// en moyenne. Zéro : personne ne domine. Aucune dépendance : Node seul.
// ---------------------------------------------------------------------------

import path from 'node:path';
import os from 'node:os';
import { fileURLToPath } from 'node:url';
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads';

const ICI = fileURLToPath(import.meta.url);
const RACINE = path.join(path.dirname(ICI), '..');
const { CIVILISATIONS, peuplesOfferts, UNIT_TYPES } = await import(path.join(RACINE, 'js/config.js'));

/** Les armées types : la même des deux côtés. */
export const ARMEES = {
  'escarmouche': { militia: 3, spearman: 1, archer: 1 },   // (la première rencontre d'une partie : un renfort gratuit de quatre y décide de tout, sans se voir plus haut)
  'deuxième âge': { militia: 6, spearman: 5, archer: 6 },
  'troisième âge': { champion: 6, knight: 4, crossbowman: 6, priest: 1 },
  'grande armée': { militia: 6, spearman: 6, champion: 6, archer: 8, crossbowman: 6, knight: 4, priest: 2 },
};
const TOUS_LES_CAS = [['sans pouvoir', [false, false]], ['le premier', [true, false]], ['le second', [false, true]], ['les deux', [true, true]]];
/** (CAS=0,3 pour n'en jouer que quelques-uns, le temps d'un réglage.) */
const CAS = process.env.CAS ? process.env.CAS.split(',').map((k) => TOUS_LES_CAS[k]) : TOUS_LES_CAS;
const prixDe = (type) => Object.values(UNIT_TYPES[type].cost).reduce((a, b) => a + b, 0);
/** Le choc a lieu un peu après cette heure : le milieu de la journée des Solariens approche. */
const HEURE = 85;

async function combattre({ peuples, armee, terrains, retouche }) {
  const { World } = await import(path.join(RACINE, 'js/game.js'));
  const { TERRAIN } = await import(path.join(RACINE, 'js/map.js'));
  const { TILE } = await import(path.join(RACINE, 'js/config.js'));
  const { POUVOIRS } = await import(path.join(RACINE, 'js/pouvoirs.js'));
  const { userDuPouvoir } = await import(path.join(RACINE, 'js/ai-pouvoirs.js'));
  if (retouche) new Function('C', 'P', retouche)(CIVILISATIONS, POUVOIRS);
  const bilan = CAS.map(() => ({ gains: [0, 0], nuls: 0, avance: 0, gestes: [0, 0], duree: 0 }));
  for (const graine of terrains) {
    for (const ordre of [[0, 1], [1, 0]]) {
      for (let k = 0; k < CAS.length; k++) {
        const avec = ordre.map((i) => CAS[k][1][i]);
        const monde = new World({ mode: 'express', seed: graine, civs: ordre.map((i) => peuples[i]), places: ['distant', 'distant'], pouvoirs: avec });
        const { map } = monde, cx = map.w >> 1, cy = map.h >> 1, R = 13;
        let mouille = false;
        for (let y = cy - R; y <= cy + R; y++) for (let x = cx - R; x <= cx + R; x++) if (map.terrain[map.idx(x, y)] === TERRAIN.WATER) mouille = true;
        if (mouille && k === 0 && process.env.VERBEUX) console.error('terrain mouillé', graine);
        map.clearArea(cx, cy, R);
        map.dirty = true;
        for (const u of monde.units.slice()) if (u.type === 'scout' || u.isAnimal) monde.killEntity(u, null, true);
        monde.time = HEURE;
        monde.players.slice(0, 2).forEach((p) => { p.age = /deux/.test(armee) ? 1 : 2; });   // (la Levée en dépend)
        const valeur = [0, 0], armees = [0, 1].map((camp) => {
          const troupes = [], sens = camp === 0 ? -1 : 1;
          let n = 0;
          for (const [type, combien] of Object.entries(ARMEES[armee])) {
            // (Les squelettes des Sans-Repos vont par deux pour un seul prix : `paire`, js/config.js.)
            const paire = monde.defTroupe(type, camp).paire || 1;
            for (let i = 0; i < combien * paire; i++, n++) {
              const u = monde.spawnUnit(camp, type, (cx + 0.5 + sens * (8 + Math.floor(n / 8) * 1.1)) * TILE, (cy + 0.5 + ((n % 8) - 3.5) * 1.1) * TILE);
              troupes.push(u); valeur[camp] += prixDe(type) / paire;
            }
          }
          return troupes;
        });
        monde.pouvoirs.camps.forEach((c) => { if (c) { c.jauge = 1; c.poussiere = POUVOIRS.etoiles.reserve; } });
        monde.rebuildGrid();
        armees.forEach((troupes, camp) => monde.commandUnits(troupes, (cx + 0.5 + (camp === 0 ? 5 : -5)) * TILE, (cy + 0.5) * TILE, { aggressive: true }));
        let reste = [1, 1];
        for (let pas = 1; pas <= 20 * 150; pas++) {
          monde.update(1 / 20);
          if (pas % 14 === 0) for (const camp of pas % 28 ? [0, 1] : [1, 0]) if (userDuPouvoir(monde, camp)) bilan[k].gestes[ordre[camp]]++;
          if (pas % 20) continue;
          // (Avec ceux qu'un nécromancien a relevés ; un squelette de passage se bat, mais ne vaut rien.)
          const enPlus = [0, 1].map((camp) => monde.units.filter((u) => u.playerIndex === camp && (u.relevee || u.jusque)));
          const debout = armees.map((t, camp) => [...t, ...enPlus[camp]].filter((u) => !u.dead && !u.def.heal));
          reste = armees.map((t, camp) => [...t, ...enPlus[camp]].reduce((s, u) => s + (u.dead || u.jusque ? 0 : (prixDe(u.type) * u.hp) / u.maxHp / (u.def.paire || 1)), 0) / valeur[camp]);
          if (!debout[0].length || !debout[1].length) { bilan[k].duree += pas / 20; break; }
          // (Quelques-uns restés en arrière, le combat fini devant : on les renvoie se battre.)
          if (pas % 200 === 0) debout.forEach((t, camp) => { const but = debout[1 - camp][0], oisifs = t.filter((u) => u.state === 'idle'); if (oisifs.length) monde.formationMove(oisifs, but.x, but.y, true); });
        }
        const [a, b] = ordre[0] === 0 ? reste : [reste[1], reste[0]];
        bilan[k].avance += a - b;
        if (Math.abs(a - b) < 0.02) bilan[k].nuls++; else bilan[k].gains[a > b ? 0 : 1]++;
      }
    }
  }
  return bilan;
}

if (!isMainThread) {
  parentPort.postMessage(await combattre(workerData));
} else {
  const [nombre = '12', choix = '', retouche = ''] = process.argv.slice(2);
  // (Un peuple en préparation ne se mesure que si on le demande par son identifiant.)
  const tous = [...new Set([...peuplesOfferts().map((c) => c.id), ...choix.split(':').filter((id) => Object.hasOwn(CIVILISATIONS, id))])];
  let rencontres = tous.flatMap((x, i) => tous.slice(i + 1).map((y) => [x, y]));
  if (choix.includes(':')) rencontres = [choix.split(':')];
  else if (choix && choix !== 'tous') rencontres = rencontres.filter((r) => r.includes(choix));
  const inconnu = rencontres.flat().find((id) => !tous.includes(id));
  if (inconnu || !rencontres.length) { console.error(`Peuple inconnu : ${inconnu || choix} (${tous.join(', ')})`); process.exit(1); }
  const debut = Date.now(), LOT = 4, taches = [];
  const graines = Array.from({ length: Number(nombre) }, (_, i) => 5000 + i * 6151);
  rencontres.forEach((peuples, r) => Object.keys(ARMEES).forEach((armee) => {
    for (let de = 0; de < graines.length; de += LOT) taches.push({ r, peuples, armee, terrains: graines.slice(de, de + LOT), retouche });
  }));
  const neuf = () => CAS.map(() => ({ gains: [0, 0], nuls: 0, avance: 0, gestes: [0, 0], duree: 0 }));
  const totaux = rencontres.map(() => Object.fromEntries(Object.keys(ARMEES).map((a) => [a, neuf()])));
  const ouvrier = async () => {
    for (let t = taches.shift(); t; t = taches.shift()) {
      const lot = await new Promise((ok, non) => { const w = new Worker(ICI, { workerData: t }); w.once('message', ok); w.once('error', non); });
      const total = totaux[t.r][t.armee];
      lot.forEach((b, k) => { for (const c of ['gains', 'gestes']) b[c].forEach((v, i) => { total[k][c][i] += v; }); for (const c of ['nuls', 'avance', 'duree']) total[k][c] += b[c]; });
    }
  };
  await Promise.all(Array.from({ length: Number(process.env.COEURS) || Math.min(4, os.cpus().length) }, ouvrier));
  const combats = graines.length * 2, nom = (id) => CIVILISATIONS[id].name;
  console.log(`Armées de même valeur, ${combats} combats par case${retouche ? ` (réglage retouché : ${retouche})` : ''} — victoires du premier peuple, et son avance`);
  const somme = Object.fromEntries(tous.map((id) => [id, CAS.map(() => [0, 0])]));
  rencontres.forEach((peuples, r) => {
    console.log(`\n  ${nom(peuples[0])} contre ${nom(peuples[1])}`);
    for (const armee of Object.keys(ARMEES)) {
      const cases = totaux[r][armee].map((b, k) => {
        const joues = b.gains[0] + b.gains[1], part = joues ? b.gains[0] / joues : 0.5;
        peuples.forEach((id, i) => { somme[id][k][0] += b.gains[i]; somme[id][k][1] += joues; });
        const avance = Math.round((100 * b.avance) / combats);
        return `${CAS[k][0]} ${String(Math.round(100 * part)).padStart(3)} % (${avance > 0 ? '+' : ''}${avance})${process.env.GESTES ? ` [${b.gestes}] ${Math.round(b.duree / combats)} s` : ''}`;
      });
      console.log(`    ${armee.padEnd(14)} ${cases.join('  ·  ')}`);
    }
  });
  if (rencontres.length > 1) {
    const montres = CAS.flatMap(([titre, [un, autre]], k) => (un === autre ? [[titre, k]] : []));   // (les deux armées à égalité)
    if (montres.length) console.log(`\n  En tout     ${montres.map(([titre]) => titre.padStart(15)).join('')}`);
    for (const id of tous) if (montres.length && somme[id][0][1]) console.log(`  ${nom(id).padEnd(12)}${montres.map(([, k]) => `${Math.round((100 * somme[id][k][0]) / somme[id][k][1])} %`.padStart(15)).join('')}`);
  }
  console.log(`  ${Math.round((Date.now() - debut) / 1000)} s de calcul`);
}
