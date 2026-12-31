// Deux moteurs pour de vrai : celui de Chrome et d'Android (V8, ici Node) et celui de l'iPhone (JavaScriptCore, ici Bun). Les
// mêmes parties doivent y donner les mêmes mondes, au dernier chiffre près ; puis un joueur de chaque côté, en ligne.
// Bun se télécharge au premier essai (environ 150 Mo) : cet essai est donc à part de « npm test ». À relancer quand les règles
// du jeu ou js/calcul.js changent.
// Lancement : node test/moteurs.test.mjs        (BUN=/chemin/vers/bun si on l'a déjà)

import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { World } from '../js/game.js';
import { empreinte, empreinteDuJeu } from '../js/empreinte.js';
import { executer } from '../js/ordres.js';
import { lireOrdre } from '../js/ordres-forme.js';
import { Hasard, ordreAuHasard } from './aide/au-hasard.mjs';
import { ClientSimule, attendre } from './aide/client-simule.mjs';

const PARTIES = [
  { nom: '1 contre 1 sur la côte, des ordres de toutes sortes', mode: 'escarmouche', relief: 'cote', climat: 'tropiques', civs: ['atlante', 'mage'], seed: 21, places: ['local', 'distant'], secondes: 150 },
  { nom: '2 contre 2, avec deux ordinateurs', mode: 'deux', relief: 'terres', climat: 'desert', civs: ['orque', 'solarien', 'boreen', 'samourai'], seed: 22, places: ['local', 'ordinateur', 'distant', 'ordinateur'], secondes: 150 },
  { nom: 'dans les îles, Sans-Repos et Gorvaks', mode: 'express', relief: 'iles', climat: 'neige', civs: ['mort', 'gorvak'], seed: 23, places: ['local', 'distant'], secondes: 150 },
];
/** Joue une partie, et rend l'empreinte du monde toutes les dix secondes. */
function jouer({ nom, secondes, ...options }) {
  const w = new World({ ...options, enLigne: true }), h = new Hasard(options.seed), suite = [];
  for (let p = 0; p < secondes * 20 && !w.gameOver; p++) {
    if (p % 6 === 0) { const place = [0, options.places.length > 2 ? 2 : 1][(p / 6) % 2], o = ordreAuHasard(w, place, h), lu = o && lireOrdre(JSON.parse(JSON.stringify(o))); if (lu && lu.type !== 'raser') executer(w, { ...lu, place }); }
    w.update(1 / 20); w.events.length = 0;
    if (p % 200 === 199) suite.push(empreinte(w));
  }
  return suite;
}

const [role, relais, code] = process.argv.slice(2);
if (role === '--parties') { console.log(JSON.stringify({ regles: empreinteDuJeu(), suites: PARTIES.map(jouer) })); process.exit(0); }
if (role === '--ami') {
  const bo = new ClientSimule('Bo', { relais, allure: 6, graine: 5, civ: 'mage' });
  bo.salon.rejoindre(code); await attendre(() => bo.salon.vue); bo.salon.pret(true);
  await attendre(() => bo.partie?.finie && bo.partie.verdict, 90000);
  console.log(JSON.stringify({ e: bo.w ? empreinte(bo.w) : null, ordres: bo.effets, ecart: bo.partie?.divergence || null })); process.exit(0);
}

let failures = 0;
function check(label, condition, detail = '') {
  if (!condition) failures++;
  console.log(`[${condition ? '  ok  ' : ' FAIL '}] ${label}${detail ? ' — ' + detail : ''}`);
}
const [commande, ...debut] = process.env.BUN ? [process.env.BUN] : ['npx', '--yes', 'bun'];
const chezBun = (...args) => new Promise((ok, non) => {
  const p = spawn(commande, [...debut, fileURLToPath(import.meta.url), ...args], { stdio: ['ignore', 'pipe', 'inherit'] });
  let texte = ''; p.stdout.on('data', (d) => { texte += d; }); p.on('error', non);
  p.on('close', () => { try { ok(JSON.parse(texte.trim().split('\n').pop())); } catch { non(new Error(`Bun n’a rien rendu : ${texte.slice(0, 300)}`)); } });
});

console.log('=== Deux moteurs, la même partie ===');
const la = await chezBun('--parties');
check('les deux se reconnaissent la même version des règles', la.regles === empreinteDuJeu());
PARTIES.forEach((p, i) => {
  const ici = jouer(p), k = ici.findIndex((e, n) => e !== la.suites[i][n]);
  check(p.nom, k < 0 && ici.length === la.suites[i].length, k < 0 ? `${ici.length} empreintes, toutes égales` : `écart entre ${k * 10} et ${k * 10 + 10} s`);
});
{
  const { ouvrirLeRelais } = await import('../serveur/local.mjs'), local = await ouvrirLeRelais({ allure: 6 });
  const ana = new ClientSimule('Ana', { relais: `ws://localhost:${local.port}`, allure: 6, graine: 6, civ: 'boreen' });
  ana.salon.creer(); await attendre(() => ana.salon.vue);
  const ami = chezBun('--ami', `ws://localhost:${local.port}`, ana.salon.code);
  await attendre(() => ana.salon.vue.joueurs[1]?.pret); ana.salon.commencer();
  await attendre(() => ana.w && (ana.w.time > 120 || ana.partie.arretee), 60000);
  ana.partie.donner({ type: 'quitter', place: 0 }); await attendre(() => ana.partie.verdict);
  const bo = await ami;
  check('en ligne, un joueur de chaque côté : aucune divergence, la même fin', !ana.partie.divergence && !bo.ecart && ana.partie.verdict?.raison === 'jouee' && bo.e === empreinte(ana.w), `${Math.round(ana.w.time)} s de jeu, ${ana.effets} et ${bo.ordres} ordres, ${ana.partie.empreintes.length} empreintes`);
  ana.arreter(); local.fermer();
}
console.log(failures ? `\n${failures} test(s) en échec` : '\nTout est bon');
process.exit(failures ? 1 : 0);
