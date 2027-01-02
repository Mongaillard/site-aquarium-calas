// Tout ce que le joueur demande au monde passe par un seul guichet (js/guichet.js) : seul, l'ordre s'exécute aussitôt ; en
// ligne, il part au relais. Un seul appel direct, oublié dans un bouton, ferait diverger une partie en ligne au premier
// toucher : cet essai lit toute l'interface et n'en laisse passer aucun. Il tient aussi la forme des ordres, celle que le
// relais vérifie (js/ordres-forme.js). Lancement : node test/guichet.test.js

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { World } from '../js/game.js';
import { Guichet } from '../js/guichet.js';
import { executer } from '../js/ordres.js';
import { ORDRES, lireOrdre, UNITES_MAX, CASES_MAX } from '../js/ordres-forme.js';
import { empreinte } from '../js/empreinte.js';
import { STATE } from '../js/entities.js';
import { TILE, TICKS_PER_SECOND } from '../js/config.js';

const JS = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'js');
const DT = 1 / TICKS_PER_SECOND;
let failures = 0;
function check(label, condition, detail = '') {
  if (!condition) failures++;
  console.log(`[${condition ? '  ok  ' : ' FAIL '}] ${label}${detail ? ' — ' + detail : ''}`);
}

console.log('=== Le guichet ===\n--- L’interface ne touche pas au monde ---');
{
  // La simulation : tout ce que js/ordres.js et js/empreinte.js entraînent avec eux. Le reste de js/ est de l'interface.
  const simulation = new Set();
  const suivre = (p) => { if (simulation.has(p)) return; simulation.add(p); for (const m of fs.readFileSync(path.join(JS, p), 'utf8').matchAll(/(?:from|import)\s*'\.\/([^']+)'/g)) suivre(m[1]); };
  suivre('ordres.js'); suivre('empreinte.js');
  const interface_ = fs.readdirSync(JS).filter((f) => f.endsWith('.js') && !simulation.has(f) && !['guichet.js', 'save.js'].includes(f));
  const MODIFIENT = ['commandUnits', 'formationMove', 'setStance', 'garrisonUnits', 'releaseGarrison', 'ringTownBell', 'killEntity', 'assignVillager', 'assignBuilder', 'repartirOuvriers', 'trainUnit',
    'cancelProduction', 'advanceAge', 'researchTech', 'setRally', 'placeBuilding', 'cancelConstruction', 'raserBatiment', 'consigner', 'addAI', 'spawnUnit', 'spawnBuilding', 'checkVictory', 'quitter'];
  const interdits = [
    // (`this.game.trainUnit(…)`, dans un bouton, est une action du joueur : js/main.js la porte au guichet.)
    new RegExp(`\\b(world|monde|w)\\.(${MODIFIENT.join('|')})\\(`), /\.(gatherAt|attackTarget|buildAt)\(/, /\b(e|u|v|target|unit|entity|ouvrier)\.stop\(\)/,
    /\btransport\.(embarquer|debarquer|appeler)\(/, /\bremparts\.(verrouiller|poser|annulerLigne)\(/, /\bpouvoirs\.lancer\(/, /\bworld\.resign\(/,
    /\b(autoWorkers|stance|rallyEntity|verrouille) = /, /\.(resources|mods|techs)\.\w+ [-+]?= /, /\bworld\.players\[[^\]]+\]\.\w+ = /,
  ];
  // La partie guidée pose elle-même ses cibles d'exercice ; elle ne se joue jamais en ligne. L'atelier n'est pas une partie.
  const permis = (f, ligne) => f === 'atelier.js' || (f === 'guide.js' && /monde\.spawn/.test(ligne)) || /^\s*(\/\/|\*|\/\*)/.test(ligne);
  const trouves = [];
  for (const f of interface_) fs.readFileSync(path.join(JS, f), 'utf8').split('\n').forEach((ligne, i) => {
    if (!permis(f, ligne) && interdits.some((r) => r.test(ligne.replace(/this\.donner\(.*$/, '')))) trouves.push(`${f}:${i + 1} ${ligne.trim().slice(0, 80)}`);
  });
  check(`aucun des ${interface_.length} fichiers d’interface n’appelle une fonction du monde qui le modifie`, trouves.length === 0, trouves.join(' | '));
  // (Les noms cherchés existent bien : une fonction renommée sortirait de la liste sans bruit.)
  const source = [...simulation].map((f) => fs.readFileSync(path.join(JS, f), 'utf8')).join('\n');
  const perdus = ['commandUnits', 'formationMove', 'setStance', 'garrisonUnits', 'releaseGarrison', 'ringTownBell', 'killEntity', 'assignVillager', 'assignBuilder', 'repartirOuvriers', 'trainUnit', 'cancelProduction', 'advanceAge', 'researchTech', 'setRally', 'placeBuilding', 'cancelConstruction', 'raserBatiment', 'consigner', 'verrouiller', 'annulerLigne', 'poser', 'lancer', 'embarquer', 'debarquer', 'appeler', 'resign', 'quitter']
    .filter((n) => !new RegExp(`\\n  ${n}\\(`).test(source));
  check('… et ces fonctions portent bien ces noms', perdus.length === 0, perdus.join(', '));
  const main = fs.readFileSync(path.join(JS, 'main.js'), 'utf8');
  const donnes = new Set([...main.matchAll(/type: '(\w+)'/g)].map((m) => m[1]));
  const sansBouton = Object.keys(ORDRES).filter((t) => !donnes.has(t));
  check('chaque ordre a son geste dans js/main.js', sansBouton.length === 0, sansBouton.join(', '));
}

console.log('--- Seul, l’ordre s’exécute aussitôt ---');
{
  const w = new World({ seed: 42, mode: 'classique' }), g = new Guichet(w), v = w.units.filter((u) => u.playerIndex === 0 && u.isVillager);
  let recu = 'rien';
  const ok = g.donner({ type: 'aller', unites: [v[0].id], x: v[0].x + 5 * TILE, y: v[0].y, cible: null }, (r) => { recu = r; });
  check('il s’exécute avant de rendre la main, et dit ce qu’il a donné', ok && v[0].state !== STATE.IDLE && !!recu && recu.kind !== undefined);
  recu = 'rien';
  const adverse = w.units.find((u) => u.playerIndex === 1);
  check('un ordre refusé le dit, et ne touche à rien', !g.donner({ type: 'arreter', unites: [adverse.id] }, (r) => { recu = r; }) && recu === null);
  // En ligne, il ne s'exécute pas : il part, et la suite attend.
  const partis = [], l = new Guichet(w, { donner: (o, suite) => { partis.push([o, suite]); return true; } });
  const avant = empreinte(w);
  recu = 'rien';
  l.donner({ type: 'cloche' }, (r) => { recu = r; });
  check('en ligne, il part au relais sans toucher au monde ; sa suite attend', l.differe && empreinte(w) === avant && recu === 'rien' && partis.length === 1 && partis[0][0].type === 'cloche' && partis[0][0].place === 0);
}

console.log('--- Les règles d’une partie en ligne ---');
{
  const w = new World({ seed: 42, mode: 'classique', mapSize: 'small', enLigne: true, places: ['local', 'distant'], noms: ['Ana', 'Bo'] });
  check('pas d’ordinateur, un nom pour chacun, un brouillard par équipe', w.ais.length === 0 && w.players.map((p) => p.name).join() === 'Ana,Bo' && w.brouillards.length === 2 && w.fog === w.brouillards[0]);
  const v = w.units.find((u) => u.playerIndex === 0 && u.isVillager), cache = w.buildings.find((b) => b.playerIndex === 1);
  const r = executer(w, { place: 0, type: 'aller', unites: [v.id], x: cache.x, y: cache.y, cible: cache.id });
  check('viser ce que le brouillard cache, c’est viser le sol : l’ordre ne dit pas ce qui s’y trouve', r.ok && r.effet.kind === 'move' && v.target !== cache);
  const loin = executer(w, { place: 0, type: 'aller', unites: [v.id], x: 9e5, y: -9e5, cible: null });
  check('un point hors de la carte y est ramené', loin.ok && v.destination.x < w.map.pixelWidth && v.destination.y >= 0);
  const tc = w.buildings.find((b) => b.playerIndex === 0 && b.type === 'towncenter');
  check('une troupe ne se forme que dans son bâtiment', !executer(w, { place: 0, type: 'former', batiment: tc.id, troupe: 'knight' }).ok && tc.queue.length === 0 && executer(w, { place: 0, type: 'former', batiment: tc.id, troupe: 'villager' }).ok);
  check('se rendre : l’autre camp gagne, vu des deux côtés', executer(w, { place: 1, type: 'quitter' }).ok && w.gameOver.winner === 0 && w.gameOver.victory === true && w.gameOver.resigned === true);
  const d = new World({ seed: 9, mode: 'deux', enLigne: true, places: ['distant', 'local', 'distant', 'distant'] });
  for (let i = 0; i < 100; i++) d.update(DT);
  executer(d, { place: 0, type: 'quitter' });
  check('à deux contre deux, celui qui s’en va laisse sa place à l’ordinateur, et n’est plus écouté', !d.gameOver && d.ais.map((a) => a.index).join() === '0' && !executer(d, { place: 0, type: 'cloche' }).ok);
  executer(d, { place: 1, type: 'quitter' });
  check('… et quand le dernier joueur de l’équipe s’en va, elle a perdu', !!d.gameOver && d.gameOver.equipe === 1 && d.gameOver.victory === false);
}

console.log('--- La forme des ordres ---');
{
  const bons = {
    aller: { unites: [1, 2], x: 10.5, y: 3, cible: null }, marche: { unites: [1], x: 1, y: 2 }, arreter: { unites: [1] }, attitude: { unites: [1], attitude: 'passive' }, abriter: { unites: [1], batiment: 3 }, liberer: { batiment: 3 }, cloche: {},
    embarquer: { unites: [1], navire: 2 }, appeler: { navires: [2] }, debarquer: { navires: [2] }, renvoyer: { unites: [1] }, affecter: { unite: 1, ressource: 'wood' }, renfort: { unite: 1, chantiers: [3] },
    repartition: { parts: { food: 50, wood: 30, gold: 20 } }, ouvriersAuto: { oui: true }, former: { batiment: 3, troupe: 'villager' }, annulerFile: { batiment: 3, rang: 0, quoi: 'villager' }, age: { batiment: 3 }, recherche: { batiment: 3, tech: 'loom' },
    ralliement: { batiment: 3, x: 1, y: 1, cible: 4 }, batir: { batiment: 'house', tx: 3, ty: 4, unites: [] }, rempart: { cases: [[1, 2]], portails: [] }, verrou: { batiment: 3, ferme: true }, annulerChantier: { batiment: 3 }, raser: { batiment: 3 },
    consigne: { allie: 1, consigne: 'attaquer', x: 1, y: 1 }, pouvoir: { geste: 'maree', x: 1, y: 2, x2: null, y2: null }, quitter: {},
  };
  check('chaque type du vocabulaire a sa forme', Object.keys(ORDRES).join() === Object.keys(bons).join() || Object.keys(ORDRES).every((t) => bons[t]), Object.keys(ORDRES).filter((t) => !bons[t]).join());
  const refuses = Object.entries(bons).filter(([type, corps]) => !lireOrdre({ type, ...corps })).map(([t]) => t);
  check('un ordre bien fait passe', refuses.length === 0, refuses.join());
  const propre = lireOrdre({ type: 'age', batiment: 3, place: 1, intrus: { a: 1 }, __proto__: { pas: 3 } });
  check('il est refait champ par champ : ni place, ni champ inconnu', Object.keys(propre).join() === 'type,batiment');
  // Chaque champ obligatoire, tour à tour absent puis faux.
  const passes = [];
  for (const [type, corps] of Object.entries(bons)) for (const champ of Object.keys(corps)) for (const faux of [{ a: 1 }, 'a b', NaN, Infinity, -1.5e9, [[]], '<b>']) if (lireOrdre({ type, ...corps, [champ]: faux })) passes.push(`${type}.${champ}=${JSON.stringify(faux)}`);
  check('un champ de la mauvaise sorte fait refuser l’ordre', passes.length === 0, passes.join(' '));
  check('des listes trop longues aussi', !lireOrdre({ type: 'arreter', unites: Array(UNITES_MAX + 1).fill(1) }) && !lireOrdre({ type: 'rempart', cases: Array(CASES_MAX + 1).fill([1, 1]), portails: [] }) && !lireOrdre({ type: 'arreter', unites: [] }));
  check('ce qui n’est pas un ordre n’en est pas un', [null, 3, 'aller', [], {}, { type: 'detruire' }, { type: 'constructor' }, { type: '__proto__' }, { type: ['aller'] }].every((o) => lireOrdre(o) === null));
}

console.log(failures ? `\n${failures} test(s) en échec` : '\nTout est bon');
process.exit(failures ? 1 : 0);
