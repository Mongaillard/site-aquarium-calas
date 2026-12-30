// Les Boréens (js/config.js, CIVILISATIONS.boreen) : leur pouvoir, le Grand Gel (js/pouvoirs.js, js/glace.js), leurs
// traits, et l'ordinateur qui s'en sert. Tant que leurs images n'existent pas, le peuple est caché : aucun écran, aucun
// tirage, aucune liste ne le propose — on le vérifie aussi.
// Lancement : node test/boreens.test.js

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { CIVILISATIONS, UNIT_TYPES, BUILDING_TYPES, TECHS, TILE, peuplesOfferts, civDe, troupeDe, techDe, nomDe, ficheDe, portraitDe, textesDesTables } from '../js/config.js';
import { World } from '../js/game.js';
import { TERRAIN, BLOCK } from '../js/map.js';
import { dresserLaMer } from '../js/mer.js';
import { PathFinder } from '../js/pathfinding.js';
import { POUVOIRS, POUVOIR_DE, GESTES, etatDuGel } from '../js/pouvoirs.js';
import { userDuPouvoir } from '../js/ai-pouvoirs.js';
import { computeDamage } from '../js/entities.js';
import { executer } from '../js/ordres.js';
import { serializeWorld, restoreWorld } from '../js/save.js';
import { carteNeuve, ouvrirCarte } from '../js/cartes.js';
import { Pinceau } from '../js/pinceau.js';
import { terreDe } from '../js/ai-debarquement.js';
import { SCENARIOS, peupleAdverseDe, defiDuJour } from '../js/scenarios.js';
import { imagesDeDepart, ficheCiv } from '../js/sprites.js';
import { FICHES_CIV } from '../js/fiches-troupes.js';

const RACINE = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const lire = (f) => fs.readFileSync(path.join(RACINE, f), 'utf8');

let failures = 0;
function check(label, condition, detail = '') {
  if (!condition) failures++;
  console.log(`[${condition ? '  ok  ' : ' FAIL '}] ${label}${!condition && detail !== '' ? ' — ' + detail : ''}`);
}
const proche = (a, b, marge = 1e-6) => Math.abs(a - b) <= marge;
const avancer = (w, s) => { for (let i = 0; i < Math.round(s * 20) && !w.gameOver; i++) w.update(1 / 20); };
const partie = (civs = ['boreen', 'orque'], extra = {}) => new World({ mode: 'express', difficulty: 'normal', seed: 4242, civs, places: ['distant', 'distant'], ...extra });
const fini = (w) => w.drainEvents();
const G = POUVOIRS.gel;
/** L'état d'une partie, sans l'heure de l'enregistrement. */
const etat = (w) => { const s = serializeWorld(w); delete s.savedAt; return JSON.stringify(s); };
const caseDe = (w, u) => w.map.idx(Math.floor(u.x / TILE), Math.floor(u.y / TILE));
const surLEau = (w, u) => w.map.terrain[caseDe(w, u)] === TERRAIN.WATER;
/** Une troupe « coincée » : à pied, vivante, et posée sur une case d'eau sans glace. */
const dansLEau = (w) => w.units.filter((u) => !u.dead && !u.def.naval && !u.garrisonedIn && !u.passage && surLEau(w, u) && !(w.map.glace && w.map.glace[caseDe(w, u)]));

/** Une plaine au milieu de la carte, sans personne : le centre, en points du monde. */
function plaine(w, rayon = 13) {
  const c = w.map.w >> 1, l = w.map.h >> 1;
  w.map.clearArea(c, l, rayon);
  for (const u of [...w.units]) if (u.isAnimal) w.killEntity(u, null, true);
  w.fog.explored.fill(1);
  return { x: (c + 0.5) * TILE, y: (l + 0.5) * TILE, c, l };
}

/** … et un bras de mer qui la coupe en deux, du nord au sud de la carte : `demi` cases de part et d'autre du milieu. */
function brasDeMer(w, demi = 3) {
  const O = plaine(w), m = w.map;
  for (let y = 0; y < m.h; y++) for (let x = O.c - demi; x <= O.c + demi; x++) {
    const i = m.idx(x, y);
    m.resources.delete(i); m.terrain[i] = TERRAIN.WATER; m.blocked[i] = BLOCK.TERRAIN;
  }
  m.releve.version++;
  dresserLaMer(m);
  w.chemins = { mer: new PathFinder(m.mer), large: new PathFinder(m.large), haute: new PathFinder(m.haute) };
  return { ...O, demi, gauche: O.x - (demi + 2) * TILE, droite: O.x + (demi + 2) * TILE };
}
/** Pose une troupe exactement là, sans qu'elle prenne d'initiative. */
function poser(w, camp, type, x, y, attitude = 'passive') {
  const u = w.spawnUnit(camp, type, x, y);
  u.x = u.px = x; u.y = u.py = y; u.guardPoint = { x, y };
  if (attitude) u.stance = attitude;
  return u;
}
/** Jauge pleine, un des siens à côté, et le Grand Gel part là. */
function geler(w, x, y, camp = 0) { w.pouvoirs.camp(camp).jauge = 1; return w.pouvoirs.lancer(camp, 'gel', x, y); }

// --- Le peuple ---------------------------------------------------------------------------------------
console.log('--- Le peuple ---');
const B = CIVILISATIONS.boreen;
check('un cinquième peuple, à son nom et à son pouvoir', !!B && B.id === 'boreen' && B.name === 'Boréens' && POUVOIR_DE.boreen === 'gel' && GESTES.gel.join() === 'gel');
check('une devise, des traits qui se lisent, son pouvoir en premier', B.devise.length > 5 && B.traits.length >= 3 && B.traits.every((t) => t.length > 15 && /\.$/.test(t)) && B.traits[0].startsWith('Pouvoir, l'));
{
  const dit = B.traits.join(' ');
  check('ses traits disent les chiffres du jeu', dit.includes(`${G.duree} secondes`) && dit.includes(`${G.cassant - 100} % de dégâts en plus`) && dit.includes(`${G.craque} secondes`)
    && dit.includes(`${troupeDe('trireme', 'boreen').transport.places} soldats`) && dit.includes(`${troupeDe('grandNavire', 'boreen').transport.places}`), dit);
  const vus = []; textesDesTables((objet, champ) => vus.push(objet[champ]));
  check('la devise, les traits et les noms passent par la traduction', [B.devise, ...B.traits, ...Object.values(B.noms).flatMap((n) => [n.name, n.desc].filter(Boolean))].every((t) => vus.includes(t)));
  const en = lire('js/langues/en/reglages.js'), es = lire('js/langues/es/reglages.js');
  check('… en anglais et en espagnol', [en, es].every((l) => l.includes('Guerrier') && l.includes('Géant de givre') && l.includes('Boréens')));
}
check('chaque troupe a son nom', ['villager', 'militia', 'spearman', 'archer', 'crossbowman', 'horseArcher', 'scout', 'knight', 'priest', 'pavoisier', 'frondeur', 'sapeur', 'ram', 'catapult', 'hydra', 'champion'].every((t) => nomDe(t, 'boreen') !== UNIT_TYPES[t].name) && nomDe('hydra', 'boreen') === 'Géant de givre' && nomDe('militia', 'boreen') === 'Guerrier');

console.log('--- Un peuple caché, tant que ses images manquent ---');
{
  check('il porte le drapeau, comme les Sans-Repos', B.enPreparation === true && Object.values(CIVILISATIONS).filter((c) => c.enPreparation).map((c) => c.id).join() === 'boreen,mort');
  check('les peuples offerts sont les quatre autres, dans l’ordre', peuplesOfferts().map((c) => c.id).join() === 'atlante,solarien,orque,mage');
  check('… mais son id est connu : un essai et une sauvegarde peuvent le jouer', civDe('boreen') === 'boreen' && partie().players[0].civ === 'boreen');
  check('aucun scénario, aucun défi ne le tire comme adversaire', ['atlante', 'solarien', 'orque', 'mage', 'boreen'].every((c) => [...Object.values(SCENARIOS), ...Array.from({ length: 60 }, (_, j) => defiDuJour(`2027-0${1 + (j % 9)}-${String(1 + (j % 28)).padStart(2, '0')}`))].every((s) => peupleAdverseDe(s, c, 'atlante') !== 'boreen')));
  // Aucun fichier du jeu ne parcourt les peuples pour les proposer sans passer par `peuplesOfferts` : ceux qui restent sont les
  // tables de config.js, qui se traduisent, et l'habillage, qui lit un seul peuple.
  const parcourent = fs.readdirSync(path.join(RACINE, 'js')).filter((f) => f.endsWith('.js') && /Object\.(keys|values|entries)\(CIVILISATIONS\)/.test(lire(`js/${f}`)));
  check('aucun écran, aucune liste ne parcourt tous les peuples', parcourent.join() === 'config.js', parcourent.join());
  check('les outils de mesure non plus', ['outils/peuples.mjs', 'outils/duels.mjs'].every((f) => !/Object\.(keys|values|entries)\(CIVILISATIONS\)/.test(lire(f))));
  check('objectifs, collections, boutique, rivaux et accueil ne le citent pas', ['js/progression-config.js', 'js/progression.js', 'js/rivaux.js', 'js/scenarios.js', 'js/campagne.js', 'index.html', 'js/fiches-troupes.js', 'js/main.js'].filter((f) => fs.existsSync(path.join(RACINE, f))).every((f) => !/bor[ée]en/i.test(lire(f))));
  check('il ne demande aucune image de plus : celles des Atlantes le servent', JSON.stringify(imagesDeDepart(['boreen', 'atlante'])) === JSON.stringify(imagesDeDepart(['atlante', 'atlante']))
    && Object.keys({ ...UNIT_TYPES, ...BUILDING_TYPES }).every((t) => !ficheCiv(t, 'boreen')) && !FICHES_CIV.boreen);
  check('… portraits compris', Object.keys({ ...UNIT_TYPES, ...BUILDING_TYPES }).every((t) => portraitDe(t, 'boreen') === portraitDe(t, 'atlante')));
  const w = partie(), tc = w.buildings.find((b) => b.playerIndex === 0), autre = partie(['atlante', 'orque']).buildings.find((b) => b.playerIndex === 0);
  check('… et les murs que ses bâtiments empruntent se contournent de même', JSON.stringify(w.debords.de(tc)) === JSON.stringify(w.debords.de(Object.assign(Object.create(autre), {}))));
}

// --- Le Grand Gel -------------------------------------------------------------------------------------
console.log('--- Le Grand Gel ---');
{
  const w = partie(), P = w.pouvoirs, O = brasDeMer(w);
  avancer(w, G.recharge / 2);
  check('la jauge se remplit seule', proche(P.camp(0).jauge, 0.5, 0.01), P.camp(0).jauge);
  avancer(w, G.recharge / 2 + 0.2);
  check('… pleine au bout du temps dit, et le jeu l’annonce', P.camp(0).jauge === 1 && fini(w).some((e) => e.type === 'pouvoirPret' && e.geste === 'gel' && e.player === 0));
  check('il ne part pas loin des siens', P.obstacle(0, 'gel', O.x, O.y) === 'appui' && !P.lancer(0, 'gel', O.x, O.y) && P.camp(0).jauge === 1);
  poser(w, 0, 'militia', O.gauche, O.y);
  check('… mais là où il a un soldat, oui ; par un ordre ordinaire', executer(w, { type: 'pouvoir', place: 0, geste: 'gel', x: O.x, y: O.y }).ok && P.camp(0).jauge === 0 && P.zones.length === 1);
  check('un autre peuple ne sait pas le lancer', (() => { const v = partie(['atlante', 'orque']), Q = plaine(v); poser(v, 0, 'militia', Q.x, Q.y); return !geler(v, Q.x, Q.y); })());
  const e = fini(w).find((v) => v.type === 'pouvoir');
  check('les deux camps l’apprennent, avec l’endroit', e && e.geste === 'gel' && e.player === 0 && proche(e.x, O.x) && proche(e.y, O.y));
}

console.log('--- Sur l’eau : la glace ---');
{
  const w = partie(), P = w.pouvoirs, O = brasDeMer(w), m = w.map, milieu = m.idx(O.c, O.l);
  const mien = poser(w, 0, 'militia', O.gauche, O.y), lui = poser(w, 1, 'spearman', O.droite, O.y + TILE);
  check('sans glace, le bras de mer ne se traverse pas à pied', m.isBlocked(O.c, O.l) && (() => { const p = w.pathfinder.find(O.c - 5, O.l, O.c + 5, O.l); return !p || p[p.length - 1].tx < O.c; })());
  check('le gel part', geler(w, O.x, O.y));
  avancer(w, G.montee - 0.2);
  check('pendant la montée, l’eau reste de l’eau', m.isBlocked(O.c, O.l) && !m.glace && etatDuGel(P.zones[0]).phase === 'montee' && etatDuGel(P.zones[0]).montee > 0.8 && etatDuGel(P.zones[0]).montee < 1);
  avancer(w, 0.4);
  check('puis elle est prise : on y marche', !m.isBlocked(O.c, O.l) && m.glace && m.glace[milieu] === 1 && etatDuGel(P.zones[0]).phase === 'prise' && etatDuGel(P.zones[0]).montee === 1);
  check('… dans le cercle, et rien que l’eau', [...m.glace].every((g, i) => !g || (m.terrain[i] === TERRAIN.WATER && Math.hypot((i % m.w) - O.c, ((i / m.w) | 0) - O.l) <= G.rayon + 0.01)) && [...m.glace].filter(Boolean).length > 40 && m.isBlocked(O.c, O.l + Math.ceil(G.rayon) + 1));
  check('le terrain, lui, n’a pas changé : le rendu peint la glace par-dessus l’eau', m.terrain[milieu] === TERRAIN.WATER);
  check('le jeu dit que la glace est prise', fini(w).some((e) => e.type === 'gelPris' && e.player === 0 && proche(e.x, O.x)));
  mien.moveTo(O.droite, O.y); lui.moveTo(O.gauche, O.y + TILE);
  let mouilles = 0;
  for (let i = 0; i < 20 * 14; i++) { w.update(1 / 20); if (dansLEau(w).length) mouilles++; }
  check('les deux camps la traversent, tout droit', proche(mien.x, O.droite, TILE) && proche(lui.x, O.gauche, TILE) && mouilles === 0, `${(mien.x - O.x) / TILE} ${(lui.x - O.x) / TILE}`);
  avancer(w, G.duree - 14 + 0.5);
  check('au bout du temps dit, elle a fondu : l’eau bloque de nouveau, et rien n’en reste', P.zones.length === 0 && m.isBlocked(O.c, O.l) && m.blocked[milieu] === BLOCK.TERRAIN && m.mer.blocked[milieu] === 0 && !m.glace);
  check('la carte est revenue case pour case à ce qu’elle était', (() => { const v = partie(), Q = brasDeMer(v); return Q.c === O.c && m.blocked.every((b, i) => b === v.map.blocked[i]) && ['mer', 'large', 'haute'].every((k) => m[k].blocked.every((b, i) => b === v.map[k].blocked[i])); })());
}
{
  // Les chemins restent justes quand la glace vient et quand elle s'en va.
  const w = partie(), O = brasDeMer(w), m = w.map;
  const marcheur = poser(w, 0, 'militia', O.gauche, O.y), attend = poser(w, 0, 'militia', O.gauche, O.y + TILE);
  geler(w, O.x, O.y);
  marcheur.moveTo(O.droite, O.y);
  avancer(w, G.montee - 0.3);
  check('un ordre de marche vers l’autre rive n’est pas refusé : la troupe attend au bord', marcheur.x < O.x - O.demi * TILE && !dansLEau(w).length);
  avancer(w, 12);
  check('… et passe d’elle-même quand la glace prend, si elle était encore en route', (() => { const v = partie(), Q = brasDeMer(v), u = poser(v, 0, 'militia', Q.gauche - 6 * TILE, Q.y); poser(v, 0, 'militia', Q.gauche, Q.y - 2 * TILE); geler(v, Q.x, Q.y); u.moveTo(Q.droite, Q.y); avancer(v, 20); return proche(u.x, Q.droite, TILE); })());
  // Un trajet tracé à travers la glace, qui fond avant qu'on y arrive : la troupe ne s'engage pas dans l'eau.
  attend.stop(); marcheur.stop();
  const zone = w.pouvoirs.zones[0]; zone.age = zone.vie - 1;
  const loin = poser(w, 0, 'militia', O.gauche - 5 * TILE, O.y);
  loin.moveTo(O.droite, O.y);
  avancer(w, 0.5);
  check('un ordre donné sur la glace qui craque n’est pas refusé non plus', loin.state === 'move' && !!loin.path);
  avancer(w, 25);
  check('la glace fondue, elle s’arrête à la rive : ni noyée, ni coincée dans l’eau', !loin.dead && loin.x < O.x - O.demi * TILE && !surLEau(w, loin) && loin.state === 'idle', `${(loin.x - O.x) / TILE} ${loin.state}`);
  check('aucune troupe ne se tient jamais dans l’eau', dansLEau(w).length === 0 && !m.glace);
}
{
  // Deux zones qui se recouvrent : la première qui fond n'emporte pas la glace de l'autre.
  const w = partie(['boreen', 'boreen']), O = brasDeMer(w), m = w.map, milieu = m.idx(O.c, O.l);
  poser(w, 0, 'militia', O.gauche, O.y); poser(w, 1, 'militia', O.droite, O.y);
  geler(w, O.x, O.y, 0); avancer(w, 10); geler(w, O.x, O.y + TILE, 1);
  avancer(w, G.montee + G.duree - 9.5);
  check('deux gels qui se recouvrent : la glace tient tant qu’il en reste un', w.pouvoirs.zones.length === 1 && m.glace && m.glace[milieu] === 1 && !m.isBlocked(O.c, O.l));
  avancer(w, 11);
  check('… puis tout a fondu', w.pouvoirs.zones.length === 0 && !m.glace && m.isBlocked(O.c, O.l));
}

console.log('--- Les navires pris ---');
{
  const w = partie(), O = brasDeMer(w, 5), m = w.map;
  const mien = poser(w, 0, 'militia', O.gauche, O.y);
  const navire = poser(w, 1, 'trireme', O.x, O.y, 'aggressive'), libre = poser(w, 1, 'trireme', O.x, O.y + 12 * TILE, null), sien = poser(w, 0, 'trireme', O.x + TILE, O.y - 2 * TILE, null);
  geler(w, O.x, O.y); avancer(w, G.montee - 0.3);
  check('pendant la montée, un navire peut encore s’en aller', !w.glace.pris(navire));
  avancer(w, 0.5);
  check('la glace prise, les navires des deux camps y sont pris ; les autres non', w.glace.pris(navire) && w.glace.pris(sien) && !w.glace.pris(libre));
  const ou = [navire.x, navire.y];
  navire.moveTo(O.x, O.y + 14 * TILE); sien.moveTo(O.x, O.y - 14 * TILE); libre.moveTo(O.x, O.y + 16 * TILE);
  avancer(w, 4);
  check('un navire pris ne bouge plus, même sur ordre ; dehors, on navigue', navire.x === ou[0] && navire.y === ou[1] && libre.y > O.y + 12.5 * TILE);
  navire.stop(); navire.stance = 'aggressive';
  const cible = poser(w, 0, 'militia', O.x + 2 * TILE, O.y + TILE);
  const vie = cible.hp + sien.hp;
  avancer(w, 4);
  check('… mais il se défend', cible.hp + sien.hp < vie, `${cible.hp + sien.hp}/${vie}`);
  const assaillant = poser(w, 0, 'champion', O.x + TILE, O.y, 'aggressive'), coque = navire.hp;
  assaillant.attackEntity(navire); avancer(w, 4);
  check('… et une troupe à pied peut venir l’y attaquer', navire.hp < coque && navire.x === ou[0]);
  const but = poser(w, 0, 'militia', O.gauche, O.y + 5 * TILE);
  check('un navire hors de la glace en fait le tour, et n’y entre pas', (() => { libre.moveTo(O.x, O.y - 14 * TILE); let dedans = 0; for (let i = 0; i < 20 * 8; i++) { w.update(1 / 20); if (w.glace.pris(libre)) dedans++; } return dedans === 0; })() && !!but);
  navire.hp = navire.maxHp; assaillant.dead || w.killEntity(assaillant, null, true); cible.dead || w.killEntity(cible, null, true);
  navire.stance = 'passive'; navire.moveTo(O.x, O.y + 14 * TILE);
  avancer(w, G.duree);
  check('la glace partie, il reprend sa route', !w.glace.pris(navire) && !m.glace && navire.y > O.y + 5 * TILE, `${(navire.y - O.y) / TILE}`);
}

console.log('--- On ne bâtit pas sur la glace ---');
{
  const w = partie(), O = brasDeMer(w, 4), p = w.players[0];
  Object.assign(p.resources, { food: 5000, wood: 5000, gold: 5000 }); p.age = 2;
  poser(w, 0, 'militia', O.gauche, O.y);
  const avant = [];
  for (const type of ['house', 'tower', 'mur', 'port'].filter((t) => BUILDING_TYPES[t])) for (let y = O.l - 5; y <= O.l + 5; y++) for (let x = O.c - 6; x <= O.c + 6; x++) if (w.canPlace(0, type, x, y, true)) avant.push(`${type}${x},${y}`);
  geler(w, O.x, O.y); avancer(w, G.montee + 0.2);
  const pendant = [];
  for (const type of ['house', 'tower', 'mur', 'port'].filter((t) => BUILDING_TYPES[t])) for (let y = O.l - 5; y <= O.l + 5; y++) for (let x = O.c - 6; x <= O.c + 6; x++) if (w.canPlace(0, type, x, y, true)) pendant.push(`${type}${x},${y}`);
  check('la glace n’ouvre aucun emplacement de plus', pendant.length > 0 && pendant.every((k) => avant.includes(k)), pendant.filter((k) => !avant.includes(k)).slice(0, 5).join(' '));
  check('… une maison en plein milieu est refusée', !w.canPlace(0, 'house', O.c, O.l, true));
  const cerf = w.spawnAnimal('deer', O.x, O.y); cerf.x = O.x; cerf.y = O.y;
  const avantC = w.map.resources.size; w.killEntity(cerf, w.units.find((u) => u.playerIndex === 0 && u.isVillager));
  check('un cerf abattu sur la glace n’y laisse pas de carcasse : elle coulerait', [...w.map.resources.values()].every((r) => w.map.terrain[w.map.idx(r.tx, r.ty)] !== TERRAIN.WATER), avantC);
}

// --- Sur terre : cassant --------------------------------------------------------------------------------
console.log('--- Sur terre : cassant ---');
{
  const w = partie(), P = w.pouvoirs, O = plaine(w);
  const mien = poser(w, 0, 'militia', O.x - TILE, O.y), lui = poser(w, 1, 'spearman', O.x + TILE, O.y), dehors = poser(w, 1, 'spearman', O.x + 9 * TILE, O.y);
  const allure = lui.speedPx(), reculer = (u) => { u.hp = u.maxHp; };
  const perte = (u, n = 8) => { reculer(u); u.takeDamage(n, mien); const p = u.maxHp - u.hp; reculer(u); return p; };
  geler(w, O.x, O.y); avancer(w, G.montee - 0.3);
  check('pendant la montée, rien encore', perte(lui) === 8 && !P.cassante(lui));
  avancer(w, 0.5);
  check('pris dans le givre, l’ennemi est cassant : il encaisse un bon quart de plus', P.cassante(lui) && proche(perte(lui), (8 * G.cassant) / 100) && G.cassant === 127);
  check('… pas les siens, ni l’ennemi resté dehors', !P.cassante(mien) && perte(mien) === 8 && !P.cassante(dehors) && perte(dehors) === 8);
  check('… et il ne marche pas moins vite : ralentir, c’est l’affaire de la Marée', proche(lui.speedPx(), allure));
  const tour = w.spawnBuilding(1, 'tower', O.c + 2, O.l + 2, true), cerf = w.spawnAnimal('deer', O.x, O.y);
  cerf.x = O.x; cerf.y = O.y;
  check('un bâtiment ne casse pas plus vite, ni le gibier', !P.cassante(tour) && !P.cassante(cerf) && perte(tour) === 8);
  lui.x = O.x + 8 * TILE;
  check('sorti du givre, il ne l’est plus', !P.cassante(lui) && perte(lui) === 8);
  lui.x = O.x + TILE; reculer(lui); avancer(w, G.duree);
  check('… et le gel passé, plus personne', P.zones.length === 0 && !P.cassante(lui) && perte(lui) === 8);
}

// --- La fin de la glace ----------------------------------------------------------------------------------
console.log('--- La glace craque, puis fond ---');
{
  const w = partie(), O = brasDeMer(w), m = w.map, milieu = m.idx(O.c, O.l);
  poser(w, 0, 'militia', O.gauche, O.y + TILE);
  geler(w, O.x, O.y); avancer(w, G.montee + 0.1); fini(w);
  const oisif = poser(w, 0, 'militia', O.x - TILE, O.y), ennemi = poser(w, 1, 'spearman', O.x + TILE, O.y), pres = poser(w, 0, 'archer', O.x, O.y + 2 * TILE);
  const garde = poser(w, 0, 'militia', O.x - 2 * TILE, O.y - 3 * TILE, 'standGround');
  avancer(w, G.duree - G.craque - 0.3);
  check('avant, personne ne bouge et rien ne craque', m.glace[milieu] === 1 && proche(oisif.x, O.x - TILE, 4) && !fini(w).some((e) => e.type === 'glaceCraque'));
  avancer(w, 0.4);
  const e = fini(w).find((v) => v.type === 'glaceCraque');
  const z = w.pouvoirs.zones[0];
  check('elle craque six secondes avant de fondre : un événement, et un état que le rendu peut lire', !!e && e.player === 0 && proche(e.x, O.x) && G.craque === 6 && m.glace[milieu] === 2 && etatDuGel(z).phase === 'craque' && etatDuGel(z).craquement >= 0 && etatDuGel(z).craquement < 0.1);
  avancer(w, 2);
  check('… et l’avancement du craquement', etatDuGel(z).craquement > 0.3 && etatDuGel(z).craquement < 0.5, etatDuGel(z).craquement);
  avancer(w, G.craque - 2 - 0.2);
  check('les troupes sans ordre ont regagné la rive la plus proche, des deux camps', [oisif, ennemi, pres, garde].every((u) => !u.dead && !surLEau(w, u)) && oisif.x < O.x && ennemi.x > O.x, [oisif, ennemi, pres, garde].map((u) => `${((u.x - O.x) / TILE).toFixed(1)},${((u.y - O.y) / TILE).toFixed(1)}`).join(' '));
  avancer(w, 1);
  const f = fini(w).find((v) => v.type === 'glaceFond');
  check('elle a fondu, sans noyer personne, et le jeu le dit', !m.glace && !!f && f.noyes.join() === '0,0' && [oisif, ennemi, pres, garde].every((u) => !u.dead));
}
{
  const w = partie(), O = brasDeMer(w), m = w.map;
  poser(w, 0, 'militia', O.gauche, O.y + TILE);
  geler(w, O.x, O.y); avancer(w, G.montee + 0.1);
  // Trop lents ou retenus : la glace fond sous eux.
  const mien = poser(w, 0, 'militia', O.x, O.y), lui = poser(w, 1, 'spearman', O.x, O.y + TILE), cerf = w.spawnAnimal('deer', O.x, O.y - TILE);
  cerf.x = O.x; cerf.y = O.y - TILE;
  for (const u of [mien, lui, cerf]) u.update = () => {};   // (rien ne les fera partir)
  const navire = w.spawnUnit(1, 'trireme', O.x, O.y - 3 * TILE), terre = poser(w, 0, 'militia', O.gauche, O.y);
  const perdus = [w.players[0].stats.lost, w.players[1].stats.lost], tues = [w.players[0].stats.killed, w.players[1].stats.killed];
  avancer(w, G.duree - 0.2);
  check('jusqu’au bout, la glace porte', !mien.dead && !lui.dead);
  fini(w); avancer(w, 0.5);
  const f = fini(w).find((v) => v.type === 'glaceFond');
  check('qui reste sur l’eau quand elle fond est perdu, des deux camps, gibier compris', mien.dead && lui.dead && cerf.dead && f && f.noyes.join() === '1,1');
  check('… pas les navires, ni ceux qui sont à terre', !navire.dead && !terre.dead);
  check('des pertes pour chacun, une victoire pour personne', w.players[0].stats.lost === perdus[0] + 1 && w.players[1].stats.lost === perdus[1] + 1 && w.players[0].stats.killed === tues[0] && w.players[1].stats.killed === tues[1]);
  check('… et pas de carcasse au fond de l’eau', [...m.resources.values()].every((r) => m.terrain[m.idx(r.tx, r.ty)] !== TERRAIN.WATER));
}
{
  // Un ordre du joueur, donné ou en cours pendant que la glace craque, est suivi — à ses risques.
  const w = partie(), O = brasDeMer(w);
  poser(w, 0, 'militia', O.gauche, O.y + 2 * TILE);
  geler(w, O.x, O.y); avancer(w, G.montee + G.duree - G.craque + 0.2);
  const u = poser(w, 0, 'militia', O.x - TILE, O.y);
  u.moveTo(O.droite, O.y); avancer(w, 2);
  check('un ordre de marche en cours est suivi, même quand la glace craque', u.x > O.x + 0.5 * TILE && u.state === 'move', (u.x - O.x) / TILE);
  avancer(w, 6);
  check('… et s’il passe à temps, il est sauf', !u.dead && proche(u.x, O.droite, TILE));
}
{
  // Une foule sur la glace, sans ordre : tout le monde sort, personne ne reste coincé.
  const w = partie(), O = brasDeMer(w), troupes = [];
  poser(w, 0, 'militia', O.gauche, O.y + 2 * TILE);
  geler(w, O.x, O.y); avancer(w, G.montee + 0.1);
  for (let i = 0; i < 24; i++) troupes.push(poser(w, i % 2, ['militia', 'archer', 'spearman', 'knight'][i % 4], O.x + ((i % 6) - 2.5) * 20, O.y + (Math.floor(i / 6) - 1.5) * 26));
  avancer(w, G.duree + 0.5);
  check('une foule de vingt-quatre troupes sort à temps', troupes.filter((u) => u.dead).length === 0 && dansLEau(w).length === 0, `${troupes.filter((u) => u.dead).length} noyés`);
}

// --- La sauvegarde et le déterminisme -----------------------------------------------------------------------
console.log('--- Sauvegarde et déterminisme ---');
/** Une vraie côte (la carte se refait de sa graine) : une rive où geler, des troupes des deux camps, un navire. */
function cote(civs = ['boreen', 'orque']) {
  const w = new World({ mode: 'express', relief: 'cote', difficulty: 'normal', seed: 11, civs, places: ['distant', 'distant'] }), m = w.map;
  w.fog.explored.fill(1);
  const tc = w.buildings.find((b) => b.playerIndex === 0);
  let lieu = null, pres = Infinity;
  for (let y = 8; y < m.h - 8; y++) for (let x = 8; x < m.w - 8; x++) {
    if (m.terrain[m.idx(x, y)] !== TERRAIN.WATER || m.large.blocked[m.idx(x, y)]) continue;
    let eau = 0, terre = 0;
    for (let dy = -5; dy <= 5; dy++) for (let dx = -5; dx <= 5; dx++) if (dx * dx + dy * dy <= 30) { if (m.terrain[m.idx(x + dx, y + dy)] === TERRAIN.WATER) eau++; else if (!m.isBlocked(x + dx, y + dy)) terre++; }
    const d = Math.hypot(x - tc.tx, y - tc.ty);
    if (eau > 45 && terre > 15 && d < pres) { pres = d; lieu = { tx: x, ty: y }; }
  }
  const pied = m.findOpenTile(lieu.tx, lieu.ty, 8);
  return { w, x: (lieu.tx + 0.5) * TILE, y: (lieu.ty + 0.5) * TILE, rx: (pied.tx + 0.5) * TILE, ry: (pied.ty + 0.5) * TILE };
}
{
  const jouer = () => {
    const { w, x, y, rx, ry } = cote();
    for (let i = 0; i < 6; i++) poser(w, i % 2, ['militia', 'archer', 'spearman'][i % 3], rx + (i % 3) * 14, ry + (i >> 1) * 12, 'aggressive');
    poser(w, 0, 'hydra', rx, ry + 20, 'aggressive');
    const navire = poser(w, 1, 'trireme', x, y, 'aggressive');
    geler(w, x, y);
    w.commandUnits(w.units.filter((u) => u.playerIndex === 0 && !u.isVillager), x, y);
    return { w, navire };
  };
  const a = jouer().w, b = jouer().w;
  avancer(a, 34); avancer(b, 34);
  check('les mêmes ordres donnent le même monde', etat(a) === etat(b));
  for (const [quand, t] of [['pendant la montée', 1], ['la glace prise', 9], ['quand elle craque', G.montee + G.duree - 3]]) {
    const { w } = jouer(); avancer(w, t);
    const copie = restoreWorld(JSON.parse(JSON.stringify(serializeWorld(w))));
    const memes = (k) => (k ? w.map[k] : w.map).blocked.every((v, i) => v === (k ? copie.map[k] : copie.map).blocked[i]);
    check(`une partie reprise ${quand} est la même : zone, glace, cartes des troupes et des navires`, etat(copie) === etat(w) && [null, 'mer', 'large', 'haute'].every(memes)
      && (w.map.glace ? copie.map.glace && w.map.glace.every((v, i) => v === copie.map.glace[i]) : !copie.map.glace));
    // (La suite aussi : une partie reprise en recharge une autre au même instant, comme le font les essais de la sauvegarde.)
    const c2 = restoreWorld(JSON.parse(JSON.stringify(serializeWorld(w))));
    avancer(copie, 40); avancer(c2, 40);
    check('… et finit de même, sans personne dans l’eau', etat(copie) === etat(c2) && copie.pouvoirs.zones.length === 0 && !copie.map.glace && dansLEau(copie).length === 0);
  }
  const { w, navire } = jouer(); avancer(w, 4);
  const copie = restoreWorld(JSON.parse(JSON.stringify(serializeWorld(w)))), jumeau = copie.units.find((u) => u.id === navire.id);
  check('une partie reprise tient le navire dans la glace, à sa place', copie.glace.pris(jumeau) && jumeau.x === navire.x && jumeau.y === navire.y);
  check('… et ses troupes sur la glace, où elles étaient', w.units.filter((u) => !u.dead && !u.def.naval && surLEau(w, u)).every((u) => { const j = copie.units.find((v) => v.id === u.id); return j && j.x === u.x && j.y === u.y; }));
  check('une sauvegarde d’avant les Boréens se relit comme avant', (() => { const v = partie(['atlante', 'mage']); avancer(v, 3); const s = JSON.parse(JSON.stringify(serializeWorld(v))); return !JSON.stringify(s).includes('cassant') && !restoreWorld(s).map.glace; })());
}

// --- Les autres traits -----------------------------------------------------------------------------------------
console.log('--- Les autres traits ---');
{
  const plus = (t) => troupeDe(t, 'boreen').hp - UNIT_TYPES[t].hp;
  check('au corps à corps, un peu plus solides (le Lancier, comme ailleurs)', ['militia', 'champion', 'knight'].every((t) => plus(t) > 0 && plus(t) <= UNIT_TYPES[t].hp * 0.12) && plus('spearman') === 0);
  check('à l’arc, un peu plus fragiles', ['archer', 'crossbowman'].every((t) => plus(t) < 0 && -plus(t) <= UNIT_TYPES[t].hp * 0.14));
  check('leurs navires portent plus de monde', troupeDe('trireme', 'boreen').transport.places === 10 && troupeDe('grandNavire', 'boreen').transport.places === 20
    && ficheDe('trireme', 'boreen').desc.includes('Transporte 10 ') && ficheDe('grandNavire', 'boreen').desc.includes('Transporte 20 '));
  const w = partie(), O = brasDeMer(w, 5), nef = poser(w, 0, 'trireme', O.x, O.y);
  for (let i = 0; i < 12; i++) { const u = poser(w, 0, 'militia', O.gauche, O.y); if (w.transport.placesLibres ? w.transport.placesLibres(nef) > 0 : nef.garrison.length < nef.def.transport.places) { nef.garrison.push(u); u.garrisonedIn = nef; } }
  check('… dix à bord d’une trirème, pas onze', nef.garrison.length === 10);
}
{
  const id = techDe('boreen'), t = TECHS[id], w = partie(), [b, o] = w.players, O = plaine(w);
  check('une technologie à eux, à la forge', !!t && t.civ === 'boreen' && t.from === 'blacksmith' && BUILDING_TYPES.blacksmith.techs.includes(id) && !['ecailles', 'marche', 'rage', 'chaine'].includes(id));
  const guerrier = poser(w, 0, 'militia', O.x, O.y), archere = poser(w, 0, 'archer', O.x, O.y), champion = poser(w, 1, 'champion', O.x + TILE, O.y), nu = poser(w, 1, 'archer', O.x + TILE, O.y), tour = w.spawnBuilding(1, 'tower', O.c + 3, O.l + 3, true);
  const coups = () => [[guerrier, champion], [guerrier, nu], [archere, champion], [guerrier, tour]].map(([a, c]) => computeDamage(a.def, w.players[a.playerIndex], c));
  const avant = coups(), chezLui = computeDamage(champion.def, o, guerrier);
  w.applyTech(b, id);
  const apres = coups();
  check('« Haches de fer noir » : le corps à corps perce l’armure des troupes', apres[0] === avant[0] + 2 && b.mods.perceArmure === 2 && t.desc.includes('2 points'), `${avant} ${apres}`);
  check('… jamais plus que l’armure qu’il y a, ni les archers, ni contre un bâtiment', apres[1] === avant[1] && apres[2] === avant[2] && apres[3] === avant[3]);
  check('… et l’adversaire n’y gagne rien', computeDamage(champion.def, o, guerrier) === chezLui && !o.mods.perceArmure);
  check('la technologie est gardée par la sauvegarde', restoreWorld(JSON.parse(JSON.stringify(serializeWorld(w)))).players[0].mods.perceArmure === 2);
}
{
  const geant = troupeDe('hydra', 'boreen'), base = UNIT_TYPES.hydra;
  check('le Géant de givre : lent, énorme, un seul ennemi à la fois', geant.speed < base.speed && geant.hp > base.hp && geant.morsures === 1 && geant.attack > base.attack && !geant.regen && !geant.balayage);
  const w = partie(), P = w.pouvoirs, O = plaine(w), g = poser(w, 0, 'hydra', O.x, O.y), lui = poser(w, 1, 'champion', O.x + TILE, O.y), voisin = poser(w, 1, 'champion', O.x + TILE, O.y + TILE), maison = w.spawnBuilding(1, 'house', O.c + 4, O.l + 4, true);
  w.rebuildGrid(); w.performAttack(g, lui);
  const premier = lui.maxHp - lui.hp;
  check('son coup laisse sa cible cassante un moment, et elle seule', P.cassante(lui) && !P.cassante(voisin) && voisin.hp === voisin.maxHp && lui.cassantJusque === w.time + geant.coupCassant && geant.coupCassant >= 2 && geant.coupCassant <= 5);
  lui.hp = lui.maxHp; w.performAttack(g, lui);
  check('… son second coup, et ceux des autres, y font donc plus mal', proche(lui.maxHp - lui.hp, (premier * G.cassant) / 100));
  const copie = restoreWorld(JSON.parse(JSON.stringify(serializeWorld(w))));
  check('la sauvegarde s’en souvient', copie.pouvoirs.cassante(copie.units.find((u) => u.id === lui.id)) && !copie.pouvoirs.cassante(copie.units.find((u) => u.id === voisin.id)));
  w.performAttack(g, maison);
  check('un bâtiment ne gèle pas', !P.cassante(maison));
  const jusque = lui.cassantJusque; lui.hp = lui.maxHp;
  w.time = jusque + 0.01;
  check('… puis c’est fini', !P.cassante(lui));
  const sans = partie(['boreen', 'orque'], { pouvoirs: false }), Q = plaine(sans), g2 = poser(sans, 0, 'hydra', Q.x, Q.y), l2 = poser(sans, 1, 'champion', Q.x + TILE, Q.y);
  sans.rebuildGrid(); sans.performAttack(g2, l2);
  check('le coup du Géant vaut même dans une partie sans pouvoirs', sans.pouvoirs.cassante(l2) && !sans.pouvoirs.actifs);
}

// --- L'ordinateur -------------------------------------------------------------------------------------------------
console.log('--- L’ordinateur ---');
{
  const w = partie(), O = plaine(w);
  w.pouvoirs.camp(0).jauge = 1;
  check('sans ennemi en vue, il garde son gel', userDuPouvoir(w, 0) === null && w.pouvoirs.camp(0).jauge === 1);
  for (let i = 0; i < 5; i++) { const u = poser(w, 0, 'militia', O.x - 2 * TILE, O.y + i * 14, 'aggressive'); u.attackEntity(poser(w, 1, 'spearman', O.x + 2 * TILE, O.y + i * 14)); }
  avancer(w, 0.2); w.pouvoirs.camp(0).jauge = 1;
  const geste = userDuPouvoir(w, 0), z = w.pouvoirs.zones[0];
  check('en pleine bataille, il le lance sur l’ennemi', geste === 'gel' && z && z.genre === 'gel' && Math.hypot(z.x - (O.x + 2 * TILE), z.y - O.y) < 3 * TILE, geste);
}
{
  // Une partie entière entre ordinateurs, sur une côte : elle va au bout de son temps sans accroc, et il s'en sert.
  const w = new World({ mode: 'escarmouche', relief: 'cote', difficulty: 'normal', seed: 11, civs: ['boreen', 'orque'], places: ['ordinateur', 'ordinateur'] });
  let gels = 0, noyade = 0;
  for (let i = 0; i < 20 * 420 && !w.gameOver; i++) { w.update(1 / 20); for (const e of w.drainEvents()) if (e.type === 'pouvoir' && e.geste === 'gel') gels++; if (dansLEau(w).length) noyade++; }
  check('deux ordinateurs jouent la partie : le Grand Gel sert, personne ne marche dans l’eau', gels >= 1 && noyade === 0, `${gels} gels, ${noyade} pas dans l’eau`);
}

{
  // Un bras d'eau sépare les deux camps d'une carte dessinée : aucun chemin à pied. Il gèle un passage, et sa vague traverse.
  const { lue, carte, betes } = ouvrirCarte(carteNeuve({ taille: 'tiny', climat: 'prairie', depart: 'vierge', graine: 5, nom: 'x' })), p = new Pinceau(carte, betes, lue);
  for (let y = 0; y < carte.h; y++) for (let x = 0; x < carte.w; x++) if (Math.abs(x - y) < 4) p.appuyer('eau', x, y, 0);
  const deuxRives = p.ecrire({ id: 'a', nom: 'a', taille: 'tiny', climat: 'prairie' });
  const w = new World({ mode: 'classique', difficulty: 'normal', seed: 3, civs: ['atlante', 'boreen'], carte: deuxRives }), ia = w.ais[0], but = w.buildings.find((b) => b.playerIndex === 0 && b.type === 'towncenter');
  const chezMoi = terreDe(w.map, [(but.ty + but.size) * w.map.w + but.tx]), passes = () => w.units.filter((u) => u.playerIndex === 1 && !u.isVillager && !u.def.naval && chezMoi[Math.floor(u.y / TILE) * w.map.w + Math.floor(u.x / TILE)] >= 0);
  let noyes = 0, noyade = 0, copie = null, pasDeCopie = 0;
  const pas = (m) => { m.update(1 / 20); for (const e of m.drainEvents()) if (m === w && e.type === 'glaceFond') noyes += e.noyes[1]; if (!m.byId.get(but.id)?.dead) m.byId.get(but.id).hp = but.maxHp; };
  while (w.time < 900 && passes().length < 3) {
    pas(w);
    if (dansLEau(w).length) noyade++;
    if (!copie && ia.gue && ia.gue.phase === 'rive') copie = restoreWorld(JSON.parse(JSON.stringify(serializeWorld(w))));
    else if (copie && pasDeCopie < 800) { pas(copie); if (++pasDeCopie === 800) check('… un passage en cours se reprend à l’identique', etat(copie) === etat(w)); }
  }
  check('aucun chemin à pied : il gèle un passage, et sa vague traverse', passes().length >= 3 && !ia.debarquement, `${passes().length} passés à ${Math.round(w.time)} s`);
  while (w.time < 1000 && (w.map.glace || pasDeCopie < 800)) { pas(w); if (dansLEau(w).length) noyade++; if (copie && pasDeCopie < 800) { pas(copie); if (++pasDeCopie === 800) check('… un passage en cours se reprend à l’identique', etat(copie) === etat(w)); } }
  check('… sans perdre personne à la fonte, ni marcher dans l’eau', noyes === 0 && noyade === 0, `${noyes} perdus, ${noyade} pas dans l’eau`);
  check('… et ceux d’en face ne sont pas rappelés chez eux', passes().length >= 3 || w.units.filter((u) => u.playerIndex === 1 && !u.isVillager).length < 3, `${passes().length}`);
}

console.log(failures ? `\n${failures} essai(s) en échec` : '\nTous les essais des Boréens passent.');
process.exit(failures ? 1 : 0);
