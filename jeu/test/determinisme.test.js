// Deux appareils qui partent des mêmes options et jouent le même journal d'ordres doivent obtenir le MÊME monde, au dernier
// chiffre près — sans quoi une partie en ligne se défait en silence. Cet essai fait jouer la même partie à plusieurs mondes :
// l'un avec les Math du moteur, un autre où les fonctions que le langage laisse libres (sin, atan2, hypot…) sont interdites,
// un par place d'où on peut la regarder. Des joueurs qui font n'importe quoi y essaient tous les ordres. Leurs empreintes
// (js/empreinte.js) doivent rester égales d'un bout à l'autre. Lancement : node test/determinisme.test.js

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { World } from '../js/game.js';
import { executer, ORDRES } from '../js/ordres.js';
import { lireOrdre } from '../js/ordres-forme.js';
import { empreinte, empreinteDetaillee, empreinteDuJeu } from '../js/empreinte.js';
import { TICKS_PER_SECOND } from '../js/config.js';
import * as calcul from '../js/calcul.js';
import { Hasard, ordreAuHasard, equiper, combler } from './aide/au-hasard.mjs';

const RACINE = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const DT = 1 / TICKS_PER_SECOND;
let failures = 0;
function check(label, condition, detail = '') {
  if (!condition) failures++;
  console.log(`[${condition ? '  ok  ' : ' FAIL '}] ${label}${detail ? ' — ' + detail : ''}`);
}

console.log('=== Déterminisme ===\n--- Les fonctions du moteur ---');
/** Celles dont le langage ne garantit pas le dernier chiffre — et le hasard, et l'heure. */
const LIBRES = ['sin', 'cos', 'tan', 'asin', 'acos', 'atan', 'atan2', 'sinh', 'cosh', 'tanh', 'asinh', 'acosh', 'atanh', 'hypot', 'pow', 'exp', 'expm1', 'log', 'log2', 'log10', 'log1p', 'cbrt', 'random'];
{
  const vus = new Set();
  const lire = (p) => fs.readFileSync(path.join(RACINE, 'js', p), 'utf8');
  (function suivre(p) { if (vus.has(p)) return; vus.add(p); for (const m of lire(p).matchAll(/(?:from|import)\s*'\.\/([^']+)'/g)) suivre(m[1]); })('ordres.js');
  for (const p of ['game.js', 'empreinte.js']) (function suivre(q) { if (vus.has(q)) return; vus.add(q); for (const m of lire(q).matchAll(/(?:from|import)\s*'\.\/([^']+)'/g)) suivre(m[1]); })(p);
  const interdit = new RegExp(`Math\\.(${LIBRES.join('|')})\\b|\\*\\*|localeCompare|toLocale|\\bDate\\b|\\bperformance\\b|\\bnavigator\\b`);
  // Ce qui reste, et pourquoi : l'arbre qui tombe ne tombe qu'à l'écran ; la graine par défaut est donnée par le relais, en ligne ; langue.js ne sert qu'aux textes.
  const permis = (p, ligne) => p === 'langue.js' || (p === 'abattage.js' && /DUREE_CHUTE|COUCHE|frisson/.test(ligne)) || /this\.seed = options\.seed \|\|/.test(ligne);
  const trouves = [];
  for (const p of vus) lire(p).split('\n').forEach((ligne, i) => { const code = ligne.replace(/\/\/.*$/, ''); if (!/^\s*(\*|\/\*)/.test(code) && interdit.test(code) && !permis(p, ligne)) trouves.push(`${p}:${i + 1}`); });
  check(`aucun des ${vus.size} modules de la simulation n’appelle une fonction que les moteurs calculent chacun à leur façon`, trouves.length === 0, trouves.join(', '));
}
{
  const h = new Hasard(5), ulp = (a, b) => (a === b ? 0 : Math.abs(a - b) / Math.max(Number.MIN_VALUE, Math.abs(b)) / Number.EPSILON);
  let pire = 0, cas = '';
  const noter = (nom, a, b) => { const e = ulp(a, b); if (e > pire) { pire = e; cas = nom; } };
  for (let i = 0; i < 60000; i++) {
    const x = (h.suivant() - 0.5) * 10 ** (h.entier(6) - 1), y = (h.suivant() - 0.5) * 4000;
    noter(`sin ${x}`, calcul.sin(x), Math.sin(x)); noter(`cos ${x}`, calcul.cos(x), Math.cos(x));
    noter(`atan2 ${y} ${x}`, calcul.atan2(y, x), Math.atan2(y, x)); noter(`hypot ${x} ${y}`, calcul.hypot(x, y), Math.hypot(x, y));
    noter(`pow ${Math.abs(y)}`, calcul.pow(Math.abs(y), 0.75), Math.pow(Math.abs(y), 0.75));
  }
  check('js/calcul.js donne les mêmes valeurs que le moteur d’ici, à une unité du dernier chiffre près', pire <= 2, `pire écart ${pire.toFixed(2)} (${cas})`);
}

/** Interdit les fonctions libres, l'heure et le hasard, le temps d'un calcul. */
const vraies = Object.fromEntries(LIBRES.map((n) => [n, Math[n]])), VraieDate = Date, vraiePerformance = globalThis.performance;
function sansLeMoteur(calculer) {
  for (const n of LIBRES) Math[n] = () => { throw new Error(`Math.${n} appelée par la simulation`); };
  globalThis.Date = new Proxy(VraieDate, { construct() { throw new Error('Date lue par la simulation'); }, get(o, k) { if (k === 'now') throw new Error('Date.now lue par la simulation'); return o[k]; } });
  Object.defineProperty(globalThis, 'performance', { configurable: true, writable: true, value: { now() { throw new Error('performance.now lue par la simulation'); } } });
  try { return calculer(); } finally { Object.assign(Math, vraies); globalThis.Date = VraieDate; Object.defineProperty(globalThis, 'performance', { configurable: true, writable: true, value: vraiePerformance }); }
}

console.log('--- La même partie, vue de chaque place, avec et sans les fonctions du moteur ---');
const donnes = {};
/** Joue une partie sur plusieurs mondes à la fois. `places` : 'j' un joueur, 'o' un ordinateur. */
function comparer(titre, { pas, places, ...options }) {
  const humains = places.map((p, i) => (p === 'j' ? i : -1)).filter((i) => i >= 0);
  const vueDe = (moi) => ({ ...options, enLigne: true, places: places.map((p, i) => (p === 'o' ? 'ordinateur' : i === moi ? 'local' : 'distant')) });
  const mondes = humains.map((moi) => new World(vueDe(moi)));
  mondes.push(sansLeMoteur(() => new World(vueDe(humains[0]))));
  const dernier = mondes.length - 1, h = new Hasard(options.seed * 7 + 1);
  for (let i = 0; i < mondes.length; i++) (i === dernier ? sansLeMoteur : (f) => f())(() => equiper(mondes[i]));
  let ecart = null, donnees = 0, faits = 0;
  const restants = new Set(humains);
  for (let p = 0; p < pas && !mondes[0].gameOver && !ecart; p++) {
    // Chacun donne deux ou trois ordres par seconde, tirés de ce que montre SON monde.
    const ordres = [];
    for (const [k, place] of humains.entries()) if (restants.has(place) && (p + k * 3) % 8 === 0) { const o = ordreAuHasard(mondes[k], place, h); if (o) ordres.push({ ...o, place }); }
    if (humains.length > 2 && p === Math.floor(pas * 0.6)) { ordres.push({ type: 'quitter', place: humains[1] }); restants.delete(humains[1]); }
    const lus = ordres.map((o) => { const lu = lireOrdre(JSON.parse(JSON.stringify(o))); if (!lu) throw new Error(`ordre mal fait : ${JSON.stringify(o).slice(0, 200)}`); donnees++; return { ...lu, place: o.place }; });
    mondes.forEach((w, i) => {
      const avancer = () => { if (p % 600 === 599) combler(w); for (const o of lus) { const r = executer(w, o); if (i === 0 && r.ok) { faits++; donnes[o.type] = (donnes[o.type] || 0) + (r.effet || r.effet === undefined ? 1 : 0); } } w.update(DT); w.events.length = 0; };
      if (i === dernier) sansLeMoteur(avancer); else avancer();
    });
    if (p % 40 === 39 || p === pas - 1) {
      const e = mondes.map(empreinte);
      if (e.some((v) => v !== e[0])) { const d = mondes.map(empreinteDetaillee); ecart = `au pas ${p + 1} : ${Object.keys(d[0]).filter((n) => d.some((x) => x[n] !== d[0][n])).join(', ')}, monde ${e.findIndex((v) => v !== e[0])}`; }
    }
  }
  const w = mondes[0];
  check(titre, !ecart && mondes.every((m) => !m.gameOver === !w.gameOver && (!w.gameOver || m.gameOver.winner === w.gameOver.winner)),
    ecart || `${mondes.length} mondes, ${Math.round(w.time)} s de jeu${w.gameOver ? ' (finie)' : ''}, ${donnees} ordres dont ${faits} permis, ${w.units.length} unités, ${w.buildings.length} bâtiments`);
  return mondes;
}
try {
  comparer('1 contre 1 sur la côte, Atlantes et Mages', { seed: 11, mode: 'classique', mapSize: 'small', relief: 'cote', civs: ['atlante', 'mage'], places: ['j', 'j'], pas: 3600 });
  comparer('1 contre 1 dans les îles, Boréens et Sans-Repos', { seed: 77, mode: 'classique', mapSize: 'small', relief: 'iles', civs: ['boreen', 'mort'], places: ['j', 'j'], pas: 3000 });
  comparer('Prise de positions, Orques et Samouraïs', { seed: 5, mode: 'positions', civs: ['orque', 'samourai'], places: ['j', 'j'], pas: 3000 });
  comparer('deux contre deux, tous des joueurs ; l’un s’en va, l’ordinateur prend sa place', { seed: 9, mode: 'deux', civs: ['solarien', 'mage', 'mort', 'orque'], places: ['j', 'j', 'j', 'j'], pas: 2400 });
  comparer('à deux contre l’ordinateur', { seed: 31, mode: 'deux', difficulty: 'hard', civs: ['samourai', 'boreen', 'atlante', 'solarien'], places: ['j', 'j', 'o', 'o'], pas: 2400 });
} catch (e) { check('la simulation se passe du moteur, de l’heure et du hasard', false, `${e.message} ${(e.stack || '').split('\n').slice(1, 4).map((l) => l.trim()).join(' < ')}`); }
{
  const jamais = Object.keys(ORDRES).filter((t) => t !== 'quitter' && !donnes[t]);
  check('au cours de ces parties, chaque type d’ordre a été donné et a fait effet', jamais.length === 0, jamais.length ? `jamais : ${jamais.join(', ')}` : Object.entries(donnes).map(([t, n]) => `${t} ${n}`).join(', '));
}

console.log('--- L’empreinte ---');
{
  const neuf = () => { const w = new World({ seed: 3, mode: 'express', enLigne: true, places: ['local', 'distant'] }); for (let i = 0; i < 400; i++) w.update(DT); return w; };
  const a = neuf(), b = neuf();
  check('deux mondes pareils ont la même empreinte', empreinte(a) === empreinte(b));
  const avant = empreinte(a), changements = { 'la position d’une troupe, au dernier chiffre': () => { a.units[0].x += 2 ** -40; }, 'un point de vie': () => { a.units[1].hp -= 1; }, 'une ressource': () => { a.players[1].resources.wood += 1; }, 'le hasard': () => { a.rng.s ^= 1; }, 'l’attitude d’une troupe': () => { a.units[2].stance = a.units[2].stance === 'passive' ? 'defensive' : 'passive'; } };
  let vu = avant; const manques = [];
  for (const [nom, changer] of Object.entries(changements)) { changer(); const e = empreinte(a); if (e === vu) manques.push(nom); vu = e; }
  check('le moindre changement la change', manques.length === 0, manques.join(', '));
  check('… mais pas ce qui n’appartient qu’à un écran : les effets, les avis', (() => { const e = empreinte(b); b.effects.push({ kind: 'ping', x: 1, y: 1, life: 1, max: 1 }); b.pushEvent({ type: 'notice', text: 'x' }); return empreinte(b) === e; })());
  const e1 = sansLeMoteur(() => empreinteDuJeu());
  check('l’empreinte des règles se calcule sans le moteur, et se retient', Number.isInteger(e1) && e1 > 0 && empreinteDuJeu() === e1, String(e1));
}

console.log(failures ? `\n${failures} test(s) en échec` : '\nTout est bon');
process.exit(failures ? 1 : 0);
