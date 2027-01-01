// Les Kazéens (js/config.js, CIVILISATIONS.samourai) : le premier coup de sabre, le souffle en ligne du Dragon à la perle, l'Esprit
// renard, les Lames pliées, et leur pouvoir, le Vent des pétales (js/pouvoirs.js).
// Lancement : node test/kazeens.test.js

import { CIVILISATIONS, UNIT_TYPES, TECHS, TILE, peuplesOfferts, civDe, troupeDe, techDe, nomDe, textesDesTables } from '../js/config.js';
import { World, FOURREAU } from '../js/game.js';
import { Projectile, computeDamage } from '../js/entities.js';
import { POUVOIRS, POUVOIR_DE, GESTES } from '../js/pouvoirs.js';
import { userDuPouvoir } from '../js/ai-pouvoirs.js';
import { executer } from '../js/ordres.js';
import { serializeWorld, restoreWorld } from '../js/save.js';

let failures = 0;
function check(label, condition, detail = '') {
  if (!condition) failures++;
  console.log(`[${condition ? '  ok  ' : ' FAIL '}] ${label}${!condition && detail !== '' ? ' — ' + detail : ''}`);
}
const avancer = (w, s) => { for (let i = 0; i < Math.round(s * 20) && !w.gameOver; i++) w.update(1 / 20); };
const partie = (civs = ['samourai', 'orque'], extra = {}) => new World({ mode: 'express', difficulty: 'normal', seed: 4242, civs, places: ['distant', 'distant'], ...extra });
const etat = (w) => { const s = serializeWorld(w); delete s.savedAt; return JSON.stringify(s); };
const K = CIVILISATIONS.samourai, V = POUVOIRS.petales, T = (t) => troupeDe(t, 'samourai');

/** Une plaine au milieu de la carte, sans personne : le centre, en points du monde. */
function plaine(w, rayon = 13) {
  const c = w.map.w >> 1, l = w.map.h >> 1;
  w.map.clearArea(c, l, rayon);
  for (const u of [...w.units]) if (u.isAnimal) w.killEntity(u, null, true);
  w.fog.explored.fill(1);
  return { x: (c + 0.5) * TILE, y: (l + 0.5) * TILE };
}
const poser = (w, i, type, x, y, stance = 'passive') => { const u = w.spawnUnit(i, type, x, y); u.stance = stance; u.guardPoint = { x: u.x, y: u.y }; return u; };
/** Un ennemi qui encaisse sans mourir ; `subis()` rend ce que chaque coup lui a ôté. */
function cible(w, i, type, x, y) {
  const u = poser(w, i, type, x, y), coups = [], prendre = u.takeDamage.bind(u);
  u.maxHp = u.hp = 1e6;
  u.takeDamage = (n, s) => { coups.push(Math.round(n * 100) / 100); prendre(n, s); };
  return { u, coups };
}

console.log('--- Le peuple ---');
{
  check('ses noms, ses traits, sa devise et sa technologie passent par la traduction', (() => {
    const vus = []; textesDesTables((o, k) => vus.push(o[k]));
    return [K.devise, K.desc, TECHS.lames.name, TECHS.lames.desc, ...K.traits, ...Object.values(K.noms).flatMap((n) => [n.name, n.desc].filter(Boolean))].every((t) => vus.includes(t));
  })());
  check('chaque troupe a son nom', ['villager', 'militia', 'spearman', 'archer', 'crossbowman', 'horseArcher', 'scout', 'knight', 'priest', 'pavoisier', 'frondeur', 'sapeur', 'ram', 'catapult', 'hydra', 'champion', 'trireme', 'grandNavire'].every((t) => nomDe(t, 'samourai') !== UNIT_TYPES[t].name));
  check('son pouvoir, son geste, sa technologie', POUVOIR_DE.samourai === 'petales' && GESTES.petales.join() === 'petales' && techDe('samourai') === 'lames');
  check('une partie et une sauvegarde le connaissent', civDe('samourai') === 'samourai' && partie().players[0].civ === 'samourai');
  check('les textes disent les chiffres du jeu', K.traits[0].includes(`${V.duree} secondes`) && K.traits[0].includes(`${V.pas - 100} % plus vite`) && V.perdus === 4 && K.traits[0].includes('sur quatre s’y perd') && K.traits[1].includes(`depuis ${FOURREAU} secondes`)
    && ['militia', 'knight', 'champion'].every((t) => T(t).premierCoup === 200) && Math.floor(T('hydra').ligne) === 4 && K.traits.some((t) => t.includes('à 4 cases'))
    && K.traits.some((t) => t.includes('10 % de points de vie en moins')) && ['militia', 'knight', 'champion'].every((t) => Math.abs(T(t).hp / UNIT_TYPES[t].hp - 0.9) < 0.015) && TECHS.lames.desc.includes(`au lieu de ${FOURREAU}`));
  check('l’Esprit renard va plus vite et voit plus loin que les autres éclaireurs', T('scout').speed > UNIT_TYPES.scout.speed && T('scout').los > UNIT_TYPES.scout.los);
  check('l’accueil le propose, et chacune de ses troupes a son portrait', !K.enPreparation && peuplesOfferts().includes(K) && Object.keys(K.portraits).length === 19);
}

console.log('--- Le premier coup ---');
{
  const w = partie(), O = plaine(w), s = poser(w, 0, 'militia', O.x, O.y, 'aggressive'), c = cible(w, 1, 'militia', O.x + 18, O.y);
  const juste = computeDamage(s.def, s.player, c.u);
  s.attackEntity(c.u); avancer(w, 6);
  check('le premier coup frappe deux fois plus fort, les suivants comme tout le monde', c.coups.length >= 3 && c.coups[0] === juste * 2 && c.coups.slice(1).every((n) => n === juste), c.coups.join());
  const avant = c.coups.length; s.stop(); s.stance = 'passive'; avancer(w, FOURREAU + 0.5);
  s.attackEntity(c.u); avancer(w, 1);
  check('après un moment sans frapper, il est de retour', c.coups[avant] === juste * 2, c.coups.slice(avant).join());
  check('le coup qui sort du fourreau se voit', (() => { const x = partie(), P = plaine(x), a = poser(x, 0, 'champion', P.x, P.y), b = cible(x, 1, 'militia', P.x + 16, P.y).u; x.performAttack(a, b); x.performAttack(a, b); const h = x.effects.filter((f) => f.kind === 'hit'); return h.length === 2 && Math.abs(h[0].sabre) < 1e-9 && h[1].sabre === undefined; })());
  const lance = poser(w, 0, 'spearman', O.x, O.y + 60), d = cible(w, 1, 'militia', O.x + 16, O.y + 60);
  w.performAttack(lance, d.u); w.performAttack(lance, d.u);
  check('une lance n’a pas de premier coup', d.coups[0] === d.coups[1]);
  const tc = w.buildings.find((b) => b.playerIndex === 1), hp = tc.hp, neuf = poser(w, 0, 'champion', O.x, O.y - 60);
  w.performAttack(neuf, tc);
  check('contre un bâtiment, un coup comme les autres', hp - tc.hp === computeDamage(neuf.def, neuf.player, tc));
}
{
  const w = partie(), O = plaine(w), s = poser(w, 0, 'champion', O.x, O.y), c = cible(w, 1, 'knight', O.x + 18, O.y);
  w.applyTech(w.players[0], 'lames');
  w.performAttack(s, c.u); w.performAttack(s, c.u);
  check('avec les Lames pliées, il passe à travers l’armure', c.coups[0] === T('champion').attack * 2 && c.coups[1] === T('champion').attack - c.u.meleeArmor(), c.coups.join());
  avancer(w, FOURREAU - 3 + 0.2); w.performAttack(s, c.u);
  check('… et revient après cinq secondes', c.coups[2] === c.coups[0]);
  const y = restoreWorld(JSON.parse(etat(w))), s2 = y.units.find((u) => u.id === s.id);
  check('la sauvegarde retient l’heure du dernier coup et la technologie', s2.sabreTire === s.sabreTire && y.players[0].mods.lamesPliees === 3 && etat(y) === etat(w));
}

console.log('--- Le souffle en ligne ---');
{
  const w = partie(), O = plaine(w), d = poser(w, 0, 'hydra', O.x, O.y);
  const a = cible(w, 1, 'militia', O.x + 2 * TILE, O.y), derriere = cible(w, 1, 'militia', O.x + 4 * TILE, O.y), cote = cible(w, 1, 'militia', O.x + 3 * TILE, O.y + 2 * TILE), dos = cible(w, 1, 'militia', O.x - 2 * TILE, O.y), loin = cible(w, 1, 'militia', O.x + 6.5 * TILE, O.y), ami = cible(w, 0, 'militia', O.x + 3 * TILE, O.y);
  w.performAttack(d, a.u);
  avancer(w, 0.2);
  const milieu = restoreWorld(JSON.parse(etat(w)));
  avancer(w, 1.5); avancer(milieu, 1.5);
  check('il touche une fois chacun de ceux qui sont alignés devant lui', a.coups.length === 1 && derriere.coups.length === 1, `${a.coups.length} ${derriere.coups.length}`);
  check('… ni ceux de côté, ni ceux de derrière, ni trop loin, ni les siens', !cote.coups.length && !dos.coups.length && !loin.coups.length && !ami.coups.length);
  check('… chacun avec son armure', a.coups[0] === computeDamage(d.def, d.player, a.u));
  check('une partie reprise pendant le souffle finit pareil', etat(milieu) === etat(w));
  const tour = w.placeBuilding(1, 'tower', Math.floor(O.x / TILE) + 2, Math.floor(O.y / TILE) - 6, []) || w.buildings.find((b) => b.playerIndex === 1), hp = tour.hp;
  d.x = tour.x - 3.4 * TILE; d.y = tour.y; w.performAttack(d, tour); avancer(w, 1.2);
  check('il brûle aussi les bâtiments', tour.hp < hp, `${hp} ${tour.hp}`);
}

console.log('--- Le Vent des pétales ---');
{
  const w = partie(), O = plaine(w);
  for (let k = 0; k < 6; k++) poser(w, 0, 'militia', O.x + (k - 3) * 20, O.y + 2 * TILE);
  check('la jauge se remplit seule', (avancer(w, 10), w.pouvoirs.camp(0).jauge > 0.04));
  check('pas avant qu’elle soit pleine', w.pouvoirs.obstacle(0, 'petales', O.x, O.y) === 'attente');
  w.pouvoirs.camp(0).jauge = 1;
  check('ni loin des siens', w.pouvoirs.obstacle(0, 'petales', 3 * TILE, 3 * TILE) !== null);
  executer(w, { type: 'pouvoir', place: 0, geste: 'petales', x: O.x, y: O.y });
  check('l’ordre passe comme les autres', w.pouvoirs.zones.length === 1 && w.pouvoirs.zones[0].genre === 'petales' && w.pouvoirs.camp(0).jauge === 0);
  const moi = cible(w, 0, 'militia', O.x, O.y), lui = cible(w, 1, 'militia', O.x + TILE, O.y), dehors = cible(w, 0, 'militia', O.x + (V.rayon + 2) * TILE, O.y), archer = poser(w, 1, 'archer', O.x, O.y - 5 * TILE);
  const tirer = (c, n) => { const av = c.coups.length; for (let k = 0; k < n; k++) w.projectiles.push(new Projectile(w, archer, c.u, 3)); avancer(w, 1.5); return c.coups.length - av; };
  const pas = moi.u.speedPx();
  avancer(w, V.montee + 0.1);
  check('les siens y vont plus vite, l’ennemi non', Math.abs(moi.u.speedPx() / pas - V.pas / 100) < 1e-9 && w.pouvoirs.pas(lui.u) === 1 && w.pouvoirs.pas(dehors.u) === 1);
  const touches = tirer(moi, 10);
  check('un trait ennemi sur quatre s’y perd', touches === 8, `${touches}`);
  check('… pas hors du vent', tirer(dehors, 6) === 6);
  const sien = poser(w, 0, 'archer', O.x, O.y - 3 * TILE), avantLui = lui.coups.length;
  for (let k = 0; k < 6; k++) w.projectiles.push(new Projectile(w, sien, lui.u, 3)); avancer(w, 1.5);
  check('… et pas les siens, sur un ennemi entré dedans', lui.coups.length - avantLui === 6);
  const h = cible(w, 1, 'champion', O.x + 14, O.y + 10), s = poser(w, 0, 'champion', O.x, O.y + 10);
  w.performAttack(s, h.u); w.performAttack(s, h.u); w.performAttack(s, h.u);
  check('un coup de sabre sur deux y vaut un premier coup', ((n) => h.coups.join() === [2 * n, n, 2 * n].join())(computeDamage(s.def, s.player, h.u)), h.coups.join());
  const milieu = restoreWorld(JSON.parse(etat(w)));
  check('la sauvegarde garde le tourbillon et son compte', etat(milieu) === etat(w) && milieu.pouvoirs.zones[0].traits === w.pouvoirs.zones[0].traits && w.pouvoirs.zones[0].traits > 0);
  avancer(w, V.duree);
  check('puis le vent retombe', w.pouvoirs.zones.length === 0 && w.pouvoirs.pas(moi.u) === 1);
}
{
  const w = partie(), O = plaine(w);
  w.pouvoirs.camp(0).jauge = 1;
  for (let k = 0; k < 5; k++) { const a = poser(w, 0, 'militia', O.x - 20, O.y + (k - 2) * 24, 'aggressive'), b = poser(w, 1, k % 2 ? 'militia' : 'archer', O.x + 20, O.y + (k - 2) * 24, 'aggressive'); a.attackEntity(b); }
  avancer(w, 0.3);
  check('l’ordinateur le lance quand on lui tire dessus', userDuPouvoir(w, 0) === 'petales');
}

console.log('--- L’ordinateur ---');
{
  const w = new World({ mode: 'express', difficulty: 'normal', seed: 31, civs: ['orque', 'samourai'], places: ['ordinateur', 'ordinateur'] });
  let vents = 0, plus = 0, repris = null;
  for (let k = 0; k < 700 && !w.gameOver; k++) {
    avancer(w, 1);
    for (const e of w.drainEvents()) if (e.type === 'pouvoir' && e.geste === 'petales') vents++;
    plus = Math.max(plus, w.units.filter((u) => u.playerIndex === 1 && !u.isVillager && !u.isAnimal).length);
    if (!repris && w.pouvoirs.zones.some((z) => z.genre === 'petales' && z.age > 3)) {
      repris = restoreWorld(JSON.parse(etat(w)));
      avancer(w, 10); avancer(repris, 10);
      check('une partie reprise dans le vent continue à l’identique', etat(repris) === etat(w));
    }
  }
  check('il mène son armée et se sert du Vent des pétales', plus >= 6 && vents > 0 && !!repris, `${plus} soldats, ${vents} vents, ${Math.round(w.time)} s`);   // (à cette difficulté, les autres peuples en lèvent de 6 à 9)
}

console.log(failures ? `\n${failures} essai(s) en échec` : '\nTous les essais des Kazéens passent.');
process.exit(failures ? 1 : 0);
