// L'ordre de bataille d'un groupe mêlé (js/formation.js) : les plus solides
// devant, ceux qui cognent derrière, puis les tireurs, et les soigneuses tout
// au fond — en marche, à l'arrivée et au combat. Sans navigateur.
// Lancement : node test/formation.test.js

import { World } from '../js/game.js';
import { serializeWorld, restoreWorld } from '../js/save.js';
import { TICKS_PER_SECOND, TILE, nomDe } from '../js/config.js';
import { dist, clamp } from '../js/utils.js';
import { STATE } from '../js/entities.js';

import { rangDe, rangsDe, robustesse } from '../js/formation.js';

const DT = 1 / TICKS_PER_SECOND;
let failures = 0;

function check(label, condition, detail = '') {
  const status = condition ? '  ok  ' : ' FAIL ';
  if (!condition) failures++;
  console.log(`[${status}] ${label}${detail ? ' — ' + detail : ''}`);
}

function advance(world, seconds, stop) {
  const ticks = Math.round(seconds * TICKS_PER_SECOND);
  for (let i = 0; i < ticks; i++) {
    world.update(DT);
    if (stop && stop()) return true;
  }
  return false;
}

/**
 * Une clairière nue au milieu d'une carte moyenne, loin des deux bases : sans
 * IA, sans bêtes (un cerf sous le point visé change l'ordre en chasse), et les
 * unités de départ rendues inoffensives.
 */
function arene(seed = 7) {
  const w = new World({ seed, mapSize: 'medium', difficulty: 'normal' });
  w.ais = [];
  w.players[0].resources = { food: 5000, wood: 5000, gold: 5000 };
  for (const a of w.units.filter((u) => u.isAnimal)) {
    a.dead = true;
    w.byId.delete(a.id);
    w.units.splice(w.units.indexOf(a), 1);
    w.entities.splice(w.entities.indexOf(a), 1);
  }
  for (const u of w.units) u.stance = 'passive';
  const c = Math.floor(w.map.w / 2);
  w.map.clearArea(c, c, 18);
  return { w, c, cx: c * TILE + TILE / 2, cy: c * TILE + TILE / 2 };
}

/** n unités du même type, en colonne autour de (x, y). */
function colonne(w, joueur, type, n, x, y) {
  const out = [];
  for (let i = 0; i < n; i++) out.push(w.spawnUnit(joueur, type, x, y + (i - (n - 1) / 2) * TILE * 1.1));
  return out;
}

const vivants = (unites) => unites.filter((u) => !u.dead);

/** Jusqu'où chacun s'avance dans la direction (dx, dy), en cases, en moyenne par rang. */
const avance = (unites, dx, dy) => { const l = vivants(unites); return l.reduce((s, u) => s + (u.x * dx + u.y * dy) / TILE, 0) / l.length; };
/** Un groupe mêlé posé à l'envers : les soigneuses devant, les plus solides au fond. */
function groupeALEnvers(w, joueur, x, y, sens = 1) {
  const g = {};
  g.soigneuses = colonne(w, joueur, 'priest', 2, x + sens * TILE * 2.2, y);
  g.tireurs = colonne(w, joueur, 'archer', 4, x + sens * TILE * 1.1, y);
  g.cogneurs = colonne(w, joueur, 'spearman', 4, x, y);
  g.solides = colonne(w, joueur, 'champion', 4, x - sens * TILE * 1.1, y);
  g.tous = [...g.soigneuses, ...g.tireurs, ...g.cogneurs, ...g.solides];
  return g;
}
const ennemisProches = (w, u) => Math.min(...w.units.filter((e) => !e.dead && !e.isAnimal && e.playerIndex !== u.playerIndex && e.def.attack > 0 && !e.isVillager).map((e) => dist(e.x, e.y, u.x, u.y))) / TILE;

console.log('=== Ordre de bataille ===');

{
  console.log('\n— Les rangs —');
  const { w, cx, cy } = arene(3);
  const l = ['priest', 'archer', 'militia', 'hydra', 'crossbowman', 'champion', 'ram', 'knight', 'villager', 'spearman', 'catapult', 'pavoisier'].map((t, i) => w.spawnUnit(0, t, cx + i * 20, cy));
  const rangs = rangsDe(l), ordre = rangs.flat().map((u) => u.type);
  check('devant, les plus solides ; puis ceux qui cognent, les tireurs, les engins, et ceux qui ne se battent pas',
    ordre[0] === 'hydra' && ordre.indexOf('knight') < ordre.indexOf('militia') && ordre.indexOf('spearman') < ordre.indexOf('archer')
    && ordre.indexOf('archer') < ordre.indexOf('crossbowman') && ordre.indexOf('crossbowman') < ordre.indexOf('ram') && ordre.indexOf('catapult') < ordre.indexOf('priest'), ordre.join(' '));
  check('un rang ne mêle jamais le corps à corps, le tir et les soins', rangs.every((r) => new Set(r.map(rangDe)).size === 1), rangs.map((r) => r.length).join('+'));
  const milicien = l[2], avant = robustesse(milicien);
  milicien.player.mods.meleeArmor += 2;
  check('l’armure apprise à la Forge compte dans la solidité', robustesse(milicien) > avant);
}

{
  console.log('\n— En marche —');
  for (const [nom, dx, dy] of [['vers l’est', 1, 0], ['vers le nord', 0, -1], ['en biais', -Math.SQRT1_2, Math.SQRT1_2]]) {
    const { w, cx, cy } = arene(4);
    const x = cx - dx * TILE * 7, y = cy - dy * TILE * 7, g = groupeALEnvers(w, 0, x, y);
    w.commandUnits(g.tous, cx + dx * TILE * 7, cy + dy * TILE * 7);
    advance(w, 9);
    const route = [g.solides, g.cogneurs, g.tireurs, g.soigneuses].map((r) => avance(r, dx, dy));
    advance(w, 30, () => g.tous.every((u) => u.state === STATE.IDLE));
    const but = [g.solides, g.cogneurs, g.tireurs, g.soigneuses].map((r) => avance(r, dx, dy));
    const enOrdre = (l, m) => l[0] > l[1] + m && l[1] > l[2] + m && l[2] > l[3] + m;
    const dit = (l) => l.map((v) => (v - l[3]).toFixed(1)).join(' / ');
    check(`${nom} : l’ordre se forme en marchant (solides devant les tireurs, tireurs devant les soigneuses)`, route[0] > route[2] && route[2] > route[3], dit(route));
    check(`${nom} : à l’arrivée, solides, cogneurs, tireurs, soigneuses`, enOrdre(but, 0.5), dit(but));
    // Dans un rang, des écarts égaux ; et tous regardent devant.
    const cotes = g.solides.map((u) => (-u.x * dy + u.y * dx) / TILE).sort((a, b) => a - b), pas = cotes.slice(1).map((c, i) => c - cotes[i]);
    check(`${nom} : le rang est régulier, et tout le monde fait front`, Math.max(...pas) - Math.min(...pas) < 0.3
      && g.tous.every((u) => Math.cos(u.facing - Math.atan2(dy, dx)) > 0.99), pas.map((e) => e.toFixed(2)).join(' '));
  }
}

{
  const { w, cx, cy } = arene(5);
  const g = groupeALEnvers(w, 0, cx - TILE * 3, cy);
  const ennemis = colonne(w, 1, 'champion', 3, cx + TILE * 5.5, cy);
  for (const e of ennemis) e.setStance('standGround');
  w.updateFog();
  for (const u of g.tous) u.setStance('passive');
  w.formationMove(g.tous, cx - TILE * 1, cy, false);   // un petit pas : l'ennemi est à l'est, en vue
  advance(w, 12);
  check('un ennemi en vue : le devant est de son côté', avance(g.solides, 1, 0) > avance(g.tireurs, 1, 0) + 0.8 && avance(g.tireurs, 1, 0) > avance(g.soigneuses, 1, 0) + 0.5);
  w.formationMove(g.tous, cx - TILE * 8, cy, false);   // on recule : les solides restent entre l'ennemi et les autres
  advance(w, 14);
  check('en reculant, les solides restent entre l’ennemi et les autres', avance(g.solides, 1, 0) > avance(g.tireurs, 1, 0) + 0.8 && avance(g.tireurs, 1, 0) > avance(g.soigneuses, 1, 0) + 0.5);
}

{
  console.log('\n— On touche un ennemi —');
  const { w, cx, cy } = arene(6);
  const g = groupeALEnvers(w, 0, cx - TILE * 8, cy);
  const ennemis = [...colonne(w, 1, 'champion', 5, cx + TILE * 7, cy), ...colonne(w, 1, 'archer', 3, cx + TILE * 8.2, cy)];
  w.updateFog();
  const r = w.commandUnits(g.tous, ennemis[2].x, ennemis[2].y, { cible: ennemis[2] });
  let auPlusPres = Infinity, premier = null, soins = 0, contact = null;
  advance(w, 60, () => {
    for (const e of w.drainEvents()) if (e.type === 'heal') soins++;
    for (const s of vivants(g.soigneuses)) auPlusPres = Math.min(auPlusPres, ennemisProches(w, s));
    if (!premier) { const p = [...g.solides, ...g.cogneurs].filter((u) => u.lastHitAt > 0 || ennemis.some((e) => e.edgeDistanceTo(u.x, u.y) < TILE)); if (p.length) { premier = p[0]; contact = [g.solides, g.cogneurs, g.tireurs, g.soigneuses].map((l) => avance(l, 1, 0)); } }
    return vivants(ennemis).length === 0;
  });
  check('l’ordre est bien une attaque', r.kind === 'attack');
  check('au contact, les solides sont devant, les tireurs derrière, les soigneuses au fond', contact && contact[0] > contact[2] + 1 && contact[0] > contact[1] && contact[2] > contact[3] - 0.5, contact && contact.map((v) => (v - contact[3]).toFixed(1)).join(' / '));
  check('les soigneuses ne vont jamais au corps à corps', auPlusPres > 2.2, `au plus près d’un ennemi : ${auPlusPres.toFixed(1)} cases`);
  check('… elles sont toutes en vie, et elles ont soigné', vivants(g.soigneuses).length === 2 && soins > 3, `${soins} soins`);
  check('… et le combat est gagné', vivants(ennemis).length === 0, `${vivants(g.tous).length}/${g.tous.length} en vie`);
}

{
  console.log('\n— « Attaquer ici » —');
  const { w, cx, cy } = arene(8);
  const g = groupeALEnvers(w, 0, cx - TILE * 9, cy);
  const ennemis = [...colonne(w, 1, 'champion', 5, cx, cy), ...colonne(w, 1, 'spearman', 3, cx + TILE * 1.2, cy)];
  w.formationMove(g.tous, cx + TILE * 8, cy, true);   // le but est derrière l'ennemi : elles ne doivent pas y aller seules
  let auPlusPres = Infinity;
  const fini = advance(w, 90, () => { for (const s of vivants(g.soigneuses)) if (vivants(ennemis).length) auPlusPres = Math.min(auPlusPres, ennemisProches(w, s)); return !vivants(ennemis).length; });
  advance(w, 25);
  check('les soigneuses ne passent pas devant la troupe qui se bat', fini && auPlusPres > 2, `au plus près d’un ennemi : ${auPlusPres.toFixed(1)} cases`);
  check('le combat fini, elles reprennent la marche avec les autres', vivants(g.soigneuses).length === 2 && g.soigneuses.every((s) => dist(s.x, s.y, cx + TILE * 8, cy) < TILE * 4),
    g.soigneuses.map((s) => (dist(s.x, s.y, cx + TILE * 8, cy) / TILE).toFixed(1)).join(' et ') + ' cases du but');
}

{
  console.log('\n— Des soigneuses seules, un engin, une troupe seule —');
  const { w, cx, cy } = arene(9);
  const s = colonne(w, 0, 'priest', 2, cx - TILE * 11, cy), e = w.spawnUnit(1, 'champion', cx + TILE * 3, cy);
  e.setStance('standGround');
  w.commandUnits(s, e.x, e.y, { cible: e });
  advance(w, 25);
  const loin = Math.min(...s.map((u) => dist(u.x, u.y, e.x, e.y))) / TILE;
  check('envoyées seules sur un ennemi, elles s’en approchent sans aller au contact', loin > 5 && loin < 8, `${loin.toFixed(1)} cases`);
  const champion = w.spawnUnit(0, 'champion', cx - TILE * 9, cy + TILE * 5), belier = w.spawnUnit(0, 'ram', cx - TILE * 9, cy + TILE * 7), milicien = w.spawnUnit(0, 'militia', cx - TILE * 9, cy + TILE * 6);
  w.commandUnits([champion, belier, milicien], e.x, e.y, { cible: e });
  check('un bélier dans le groupe n’attarde pas l’attaque des soldats', champion.speedPx() > belier.speedPx() * 1.3 && milicien.speedPx() <= champion.def.speed * TILE + 0.01);
  w.commandUnits([milicien], cx - TILE * 9, cy);
  check('une troupe seule va exactement où l’on touche', Math.abs(milicien.destination.x - (cx - TILE * 9)) < 1 && Math.abs(milicien.destination.y - cy) < 1 && milicien.groupe === '');
}

{
  console.log('\n— Sauvegarde —');
  // (Sur le terrain d'origine : la reprise le redessine d'après son numéro, sans nos clairières.)
  const w = new World({ seed: 12, mapSize: 'medium', difficulty: 'normal' });
  w.ais = [];
  const tc = w.buildings.find((b) => b.playerIndex === 0 && b.type === 'towncenter');
  const g = groupeALEnvers(w, 0, tc.x - TILE * 5, tc.y + TILE * 4, 1);
  const ennemis = colonne(w, 1, 'champion', 6, tc.x + TILE * 6, tc.y + TILE * 4);
  w.commandUnits(g.tous, ennemis[0].x, ennemis[0].y, { cible: ennemis[0] });
  const etat = (m) => m.units.map((u) => `${u.id}:${u.x.toFixed(3)},${u.y.toFixed(3)},${u.hp.toFixed(2)},${u.state}`).join('|');
  const memes = [];
  for (const attente of [3.35, 4, 5]) {   // en approche, au contact, dans la mêlée
    advance(w, attente);
    const copie = restoreWorld(JSON.parse(JSON.stringify(serializeWorld(w))));
    copie.ais = [];
    const temoin = restoreWorld(JSON.parse(JSON.stringify(serializeWorld(w))));
    temoin.ais = [];
    advance(copie, 1.7);
    const suite = restoreWorld(JSON.parse(JSON.stringify(serializeWorld(copie))));
    suite.ais = [];
    advance(suite, 8); advance(temoin, 9.7);
    memes.push(etat(suite) === etat(temoin) && g.soigneuses.some((s) => s.escorte));
  }
  check('reprise en approche, au contact et dans la mêlée : la partie se joue à l’identique', memes.every(Boolean), memes.join(' '));
}

console.log(failures ? `\n${failures} échec(s)` : '\nTout passe.');
process.exit(failures ? 1 : 0);
