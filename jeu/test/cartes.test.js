// ---------------------------------------------------------------------------
// Les cartes au choix de l'accueil : l'archipel (relief « Îles ») et les cinq
// climats. Un climat n'est qu'affichage ; les îles, elles, sont une vraie
// carte : à pied partout, un port pour chacun, du poisson plus qu'ailleurs.
//
//     node test/cartes.test.js
// ---------------------------------------------------------------------------
import { existsSync, readFileSync } from 'node:fs';
import { World } from '../js/game.js';
import { CLIMATS, DEFAULT_CLIMAT, GAME_MODES, MAP_SIZES, RELIEFS, tailleDeCarte } from '../js/config.js';
import { GameMap, TERRAIN } from '../js/map.js';
import { dresserLaMer, plansDEau, portLePlusProche, capDuPort } from '../js/mer.js';
import { ESPECES, arbreDuClimat, climatConnu, imagesDuClimat, nomDeLArbre, paysageDe } from '../js/climats.js';
import { planterDecor, essencesArbres } from '../js/decor.js';
import { serializeWorld, restoreWorld } from '../js/save.js';

let echecs = 0;
const check = (nom, ok, detail = '') => { if (!ok) echecs++; console.log(`[${ok ? '  ok  ' : ' FAIL '}] ${nom}${detail ? ` — ${detail}` : ''}`); };
const lire = (f) => readFileSync(new URL(`../${f}`, import.meta.url), 'utf8');
const la = (f) => existsSync(new URL(`../${f}`, import.meta.url));

console.log('=== Les cartes ===\n\n--- Les îles ---');
for (const [taille, camps, graines, bancs] of [[72, 2, 8, 40], [96, 2, 6, 60], [96, 4, 4, 50], [120, 2, 4, 80], [160, 2, 2, 90]]) {
  let coupe = 0, port = 0, peu = Infinity, eau = [1, 0], mer = 1, manque = Infinity;
  for (let s = 1; s <= graines; s++) {
    const m = new GameMap(taille, s * 97, camps, 'iles'); dresserLaMer(m);
    const plans = plansDEau(m), tout = plans.reduce((a, q) => a + q.length, 0), part = tout / taille ** 2;
    if (!m.startPositions.slice(1).every((q) => m.floodReaches(m.startPositions[0], q))) coupe++;
    for (const q of m.startPositions) if (portLePlusProche(m, q.tx, q.ty, 34, (x, y) => capDuPort(m, x, y) >= 0)) port++;
    peu = Math.min(peu, m.mer.resources.size); mer = Math.min(mer, plans[0].length / tout); eau = [Math.min(eau[0], part), Math.max(eau[1], part)];
    for (const type of ['gold', 'wood', 'food']) manque = Math.min(manque, [...m.resources.values()].filter((r) => r.type === type).length);
  }
  const nom = `${taille}×${taille}, ${camps} camps`;
  check(`${nom} : tous les camps se joignent à pied, chacun a sa rive pour un port`, !coupe && port === graines * camps, `${coupe} coupée(s), ${port} ports`);
  check(`${nom} : de l’eau partout, d’un seul tenant ou presque`, eau[0] > 0.38 && eau[1] < 0.78 && mer > 0.7, `${eau.map((x) => Math.round(x * 100)).join(' à ')} % d’eau, la mer en tient ${Math.round(mer * 100)} %`);
  check(`${nom} : au moins ${bancs} bancs de poissons, et de tout à terre`, peu >= bancs && manque >= 8, `${peu} bancs, ${manque} gisements du plus rare`);
}
{
  const compte = (relief) => new World({ seed: 11, mode: 'classique', relief, mapSize: 'large', difficulty: 'normal' }).map.mer.resources.size;
  const [terres, cote, iles] = Object.keys(RELIEFS).map(compte);
  check('bien plus de poisson que sur les autres cartes', iles > 3 * Math.max(terres, cote), `${terres}, ${cote}, puis ${iles} bancs`);
  const m = new GameMap(120, 194, 2, 'iles'), r = [...m.resources.values()].every((x) => m.terrain[x.ty * m.w + x.tx] !== TERRAIN.WATER);
  check('rien ne pousse dans l’eau', r);
}

console.log('\n--- Le choix ---');
{
  check('cinq climats, chacun son nom, sa phrase, sa vignette', Object.keys(CLIMATS).length === 5 && Object.entries(CLIMATS).every(([id, c]) => c.id === id && c.name && c.desc && la(`assets/climats/vignette-${id}.webp`)));
  check('la prairie d’origine reste celle qu’on propose', DEFAULT_CLIMAT === 'prairie' && climatConnu('nulle-part') === 'prairie' && climatConnu(undefined) === 'prairie' && climatConnu('neige') === 'neige');
  const tailles = Object.keys(GAME_MODES).map((mode) => [MAP_SIZES[tailleDeCarte(mode, 'tropiques')].tiles, MAP_SIZES[GAME_MODES[mode].mapSize].tiles, tailleDeCarte(mode, 'neige') === GAME_MODES[mode].mapSize]);
  check('les îles se jouent en plus grand, les autres à la taille du format', RELIEFS[CLIMATS.tropiques.relief] && tailles.every(([ile, format, autres]) => ile > format && ile >= 96 && autres), tailles.map(([a, b]) => `${b}→${a}`).join(', '));
}

console.log('\n--- Un climat n’est qu’affichage ---');
{
  const monde = (climat) => new World({ seed: 34, mode: 'classique', climat, difficulty: 'normal' });
  const empreinte = (w) => { for (let i = 0; i < 1200; i++) w.update(0.05); return JSON.stringify([[...w.map.terrain].join(''), [...w.units.values()].map((u) => [u.type, u.x, u.y]), w.players.map((p) => p.resources)]); };
  const vues = Object.keys(CLIMATS).map((c) => empreinte(monde(c)));
  check('même graine, même carte et même partie sous les cinq climats (une minute de jeu)', vues.every((v) => v === vues[0]));
  const w = monde('toundra'); check('la partie sauvée se rouvre sous le sien', restoreWorld(JSON.parse(JSON.stringify(serializeWorld(w)))).climatId === 'toundra');
  const vieille = JSON.parse(JSON.stringify(serializeWorld(w))); delete vieille.climat; check('une partie d’avant les climats se rouvre dans la prairie', restoreWorld(vieille).climatId === 'prairie');
}

console.log('\n--- Ses images ---');
{
  const sprites = lire('js/sprites.js'), modeles = JSON.parse(lire('assets/vue360/modeles.json')), cache = lire('sw.js');
  const bloc = (nom) => sprites.slice(sprites.indexOf(`const ${nom} = {`)).split('\n};')[0];
  const connues = bloc('TEXTURES') + bloc('DERIVEES');
  for (const id of Object.keys(CLIMATS)) {
    const p = paysageDe(id), { nappes, planches } = imagesDuClimat(id);
    const manquent = nappes.filter((n) => !new RegExp(`^  ${n}: `, 'm').test(connues));
    check(`${CLIMATS[id].name} : ses sols, sa carte réduite, son eau`, !manquent.length && [1, 2, 3, 4, 5, 0].every((t) => p.carte[t]?.length === 3 || !(t in p.nappes)) && p.fonds.every((f, i) => f.length === 5 && (!i || f[0] > p.fonds[i - 1][0])) && p.fonds.at(-1)[0] === 7.5, manquent.join());
    const fiches = planches.map((n) => new RegExp(`^  ${n}: \\{[^}]*?src: '([^']+)'`, 'm').exec(sprites)?.[1]);
    check('… ses arbres et son décor sont livrés, et gardés hors ligne', fiches.every((f) => f && la(f) && cache.includes(f)), fiches.join(' '));
    const { especes, par } = p.arbres, cases = +new RegExp(`^  ${p.arbres.atlas}: \\{[\\s\\S]*?cases: (\\d+)`, 'm').exec(sprites)[1];
    check('… deux silhouettes par espèce, et un modèle pour chacune en vue à 360°', cases === 2 * especes.length && par.length === 6 && par.every((k) => especes[k]) && especes.every((e) => ESPECES.has(e) && [0, 1].every((n) => modeles[`${e}-${n}`] && modeles[`${e}-${n}-loin`])), especes.filter((e) => !modeles[`${e}-0`]).join());
  }
  const w = new World({ seed: 34, mode: 'classique', difficulty: 'normal' }), neige = paysageDe('neige'), e = essencesArbres(w.map, 12), noms = new Set([...w.map.resources].filter(([, r]) => r.type === 'wood').map(([i]) => nomDeLArbre(neige.arbres, arbreDuClimat(neige.arbres, e[i]))));
  check('sous la neige, tous les arbres sont enneigés', noms.size === 6 && [...noms].every((n) => /-neige-[01]$/.test(n)), [...noms].join(' '));
  const classes = (climat) => { const p = paysageDe(climat), d = planterDecor(w.map, w.map.terrain, p.flore); return new Set([...d.debout.flat(), ...d.cuits.flat()].map((x) => x.piece.classe)); };
  const [froid, sable] = [classes('neige'), classes('desert')];
  check('ni fleur, ni herbe verte, ni nénuphar dans la neige', ![...froid].some((c) => /^fleur|^herbe|nenuphar|buisson|fougere|agave/.test(c)) && froid.has('roche'), [...froid].join(' '));
  check('ni fleur ni buisson dans les dunes', !sable.has('buisson') && ![...sable].some((c) => /^fleur/.test(c)), [...sable].join(' '));
}

console.log(`\n${echecs ? `✗ ${echecs} échec(s)` : '✓ Tout est bon'}`);
process.exit(echecs ? 1 : 0);
