// Les Océlans (js/config.js, CIVILISATIONS.ocelan) : se cacher dans la jungle, leur pouvoir (js/pouvoirs.js), les fléchettes
// empoisonnées, le Venin de grenouille, et le Serpent à plumes, qui vole.
// Lancement : node test/ocelans.test.js

import { CIVILISATIONS, UNIT_TYPES, TECHS, TILE, peuplesOfferts, civDe, troupeDe, techDe, nomDe, textesDesTables } from '../js/config.js';
import { World, VENIN } from '../js/game.js';
import { Projectile, STATE, computeDamage } from '../js/entities.js';
import { POUVOIRS, POUVOIR_DE, GESTES } from '../js/pouvoirs.js';
import { userDuPouvoir } from '../js/ai-pouvoirs.js';
import { TERRAIN } from '../js/map.js';
import { executer } from '../js/ordres.js';
import { serializeWorld, restoreWorld } from '../js/save.js';

let failures = 0;
function check(label, condition, detail = '') {
  if (!condition) failures++;
  console.log(`[${condition ? '  ok  ' : ' FAIL '}] ${label}${!condition && detail !== '' ? ' — ' + detail : ''}`);
}
const avancer = (w, s) => { for (let i = 0; i < Math.round(s * 20) && !w.gameOver; i++) w.update(1 / 20); };
const partie = (civs = ['ocelan', 'orque'], extra = {}) => new World({ mode: 'express', difficulty: 'normal', seed: 4242, civs, places: ['distant', 'distant'], ...extra });
const etat = (w) => { const s = serializeWorld(w); delete s.savedAt; return JSON.stringify(s); };
const O_ = CIVILISATIONS.ocelan, J = POUVOIRS.jungle, T = (t) => troupeDe(t, 'ocelan');

/** Une plaine au milieu de la carte, sans personne : le centre, en points du monde. */
function plaine(w, rayon = 13) {
  const c = w.map.w >> 1, l = w.map.h >> 1;
  w.map.clearArea(c, l, rayon);
  for (const u of [...w.units]) if (u.isAnimal) w.killEntity(u, null, true);
  w.fog.explored.fill(1);
  return { x: (c + 0.5) * TILE, y: (l + 0.5) * TILE };
}
const poser = (w, i, type, x, y, stance = 'passive') => { const u = w.spawnUnit(i, type, x, y); u.stance = stance; u.guardPoint = { x: u.x, y: u.y }; return u; };
const solide = (u) => { u.maxHp = u.hp = 1e6; return u; };
/** La jungle pousse en ce point, et la voilà haute. */
function jungle(w, i, x, y) {
  w.pouvoirs.camp(i).jauge = 1;
  const oui = w.pouvoirs.lancer(i, 'jungle', x, y);
  avancer(w, J.montee + 0.1);
  return oui;
}

console.log('--- Le peuple ---');
{
  check('ses noms, ses traits, sa devise et sa technologie passent par la traduction', (() => {
    const vus = []; textesDesTables((o, k) => vus.push(o[k]));
    return [O_.devise, O_.desc, TECHS.venin.name, TECHS.venin.desc, ...O_.traits, ...Object.values(O_.noms).flatMap((n) => [n.name, n.desc].filter(Boolean))].every((t) => vus.includes(t));
  })());
  check('chaque troupe a son nom', ['villager', 'militia', 'spearman', 'archer', 'crossbowman', 'horseArcher', 'scout', 'knight', 'priest', 'pavoisier', 'frondeur', 'sapeur', 'ram', 'catapult', 'hydra', 'champion', 'trireme', 'grandNavire'].every((t) => nomDe(t, 'ocelan') !== UNIT_TYPES[t].name));
  check('son pouvoir, son geste, sa technologie', POUVOIR_DE.ocelan === 'jungle' && GESTES.jungle.join() === 'jungle' && techDe('ocelan') === 'venin');
  check('une partie et une sauvegarde le connaissent', civDe('ocelan') === 'ocelan' && partie().players[0].civ === 'ocelan');
  check('les textes disent les chiffres du jeu', O_.traits[0].includes(`${J.duree} secondes`) && O_.traits[1].includes(`pendant ${T('archer').poison} secondes`) && T('horseArcher').poison === T('archer').poison
    && O_.traits.some((t) => t.includes('10 % de points de vie en moins')) && ['militia', 'knight', 'champion'].every((t) => Math.abs(T(t).hp / UNIT_TYPES[t].hp - 0.9) < 0.015)
    && O_.traits.some((t) => t.includes('la Tireuse montée 15 % et la Chasseresse à la sarbacane 20 %')) && T('horseArcher').hp === UNIT_TYPES.horseArcher.hp * 0.85 && T('archer').hp === UNIT_TYPES.archer.hp * 0.8);
  check('l’accueil le propose, et chacune de ses troupes a son portrait', !O_.enPreparation && peuplesOfferts().includes(O_) && Object.keys(O_.portraits).length === 19);
}

console.log('--- La Jungle avance ---');
{
  const w = partie(), O = plaine(w), moi = solide(poser(w, 0, 'militia', O.x, O.y)), lui = poser(w, 1, 'archer', O.x + 4 * TILE, O.y, 'aggressive');
  check('la jauge se remplit seule', (avancer(w, 10), w.pouvoirs.camp(0).jauge > 0.04));
  check('pas avant qu’elle soit pleine', w.pouvoirs.obstacle(0, 'jungle', O.x, O.y) === 'attente');
  check('l’archer d’en face le vise, tant qu’il est à découvert', lui.state === STATE.ATTACK && lui.target === moi);
  w.pouvoirs.camp(0).jauge = 1;
  check('ni loin des siens', w.pouvoirs.obstacle(0, 'jungle', 3 * TILE, 3 * TILE) !== null);
  executer(w, { type: 'pouvoir', place: 0, geste: 'jungle', x: O.x, y: O.y });
  check('l’ordre passe comme les autres', w.pouvoirs.zones.length === 1 && w.pouvoirs.zones[0].genre === 'jungle' && w.pouvoirs.camp(0).jauge === 0);
  check('le temps qu’elle pousse, elle ne cache personne', !w.pouvoirs.cachee(moi, 1));
  avancer(w, J.montee + 0.2);
  check('puis l’ennemi ne sait plus où il est, les siens si', w.pouvoirs.cachee(moi, 1) && !w.pouvoirs.cachee(moi, 0));
  check('l’archer a perdu sa cible', lui.target !== moi && w.findEnemyNear(lui, 9 * TILE) !== moi, `${lui.state} ${lui.target && lui.target.type}`);
  check('le doigt de l’ennemi ne le trouve pas, celui du joueur si', w.enemyAt(moi.x, moi.y, 1, 10) !== moi && w.entityAt(moi.x, moi.y, null, 0, 1) !== moi && w.entityAt(moi.x, moi.y, null, 0, 0) === moi);
  const hp = moi.hp; avancer(w, 3);
  check('et plus rien ne le touche', moi.hp === hp);
  lui.attackEntity(moi); avancer(w, 0.2);
  check('… pas même sur un ordre', lui.target !== moi);
  lui.stop(); lui.stance = 'passive';
  w.performAttack(moi, lui);
  check('un coup le découvre', !w.pouvoirs.cachee(moi, 1));
  avancer(w, J.decouvre + 0.1);
  check('… un court moment', w.pouvoirs.cachee(moi, 1));
  const dehors = poser(w, 0, 'militia', O.x + (J.rayon + 1) * TILE, O.y), intrus = poser(w, 1, 'militia', O.x - TILE, O.y), ferme = w.buildings.find((b) => b.playerIndex === 0);
  check('dehors, on se voit ; l’ennemi entré dedans aussi ; un bâtiment aussi', !w.pouvoirs.cachee(dehors, 1) && !w.pouvoirs.cachee(intrus, 0) && !w.pouvoirs.cachee(ferme, 1));
  const y = restoreWorld(JSON.parse(etat(w)));
  check('la sauvegarde garde la jungle, et qui elle cache', etat(y) === etat(w) && y.pouvoirs.cachee(y.units.find((u) => u.id === moi.id), 1));
  avancer(w, J.duree);
  check('puis elle se retire, et tout le monde se revoit', w.pouvoirs.zones.length === 0 && !w.pouvoirs.cachee(moi, 1));
}
{
  // Un trait parti avant touche quand même ; celui qui tire caché ne se fait pas riposter dessus.
  const w = partie(), O = plaine(w), moi = solide(poser(w, 0, 'militia', O.x, O.y)), lui = solide(poser(w, 1, 'archer', O.x + 5 * TILE, O.y, 'aggressive'));
  jungle(w, 0, O.x, O.y);
  const hp = moi.hp; w.projectiles.push(new Projectile(w, lui, moi, 3)); avancer(w, 1);
  check('un trait déjà parti l’atteint', moi.hp === hp - 3, `${hp - moi.hp}`);
  const tireuse = poser(w, 0, 'archer', O.x, O.y + TILE);
  w.projectiles.push(new Projectile(w, tireuse, lui, 3)); avancer(w, 1);
  check('touché depuis la jungle, l’ennemi ne sait pas d’où', lui.target !== tireuse);
  const allie = partie(['ocelan', 'orque', 'mage', 'boreen'], { players: 4, equipes: [0, 1, 0, 1], places: ['distant', 'distant', 'distant', 'distant'] });
  if (allie.players.length === 4 && allie.allies(0, 2)) {
    const P = plaine(allie), ami = poser(allie, 2, 'militia', P.x, P.y); poser(allie, 0, 'militia', P.x + TILE, P.y);
    jungle(allie, 0, P.x, P.y);
    check('la jungle d’un allié cache aussi', allie.pouvoirs.cachee(ami, 1) && !allie.pouvoirs.cachee(ami, 0));
  }
}
{
  const w = partie(), O = plaine(w);
  w.pouvoirs.camp(0).jauge = 1;
  for (let k = 0; k < 5; k++) { const a = poser(w, 0, 'militia', O.x - 20, O.y + (k - 2) * 24, 'aggressive'), b = poser(w, 1, k % 2 ? 'militia' : 'archer', O.x + 20, O.y + (k - 2) * 24, 'aggressive'); a.attackEntity(b); }
  avancer(w, 0.3);
  check('l’ordinateur la fait pousser quand on lui tire dessus', userDuPouvoir(w, 0) === 'jungle');
}

{
  // Une marée atlante, une jungle dedans : l'eau n'y ralentit plus les Océlans, et n'y soigne plus qu'à moitié les Atlantes.
  const w = partie(['ocelan', 'atlante']), O = plaine(w, 16), sec = solide(poser(w, 0, 'militia', O.x, O.y)), lui = poser(w, 1, 'militia', O.x + TILE, O.y);
  w.pouvoirs.camp(1).jauge = 1; w.pouvoirs.lancer(1, 'maree', O.x, O.y); avancer(w, POUVOIRS.maree.montee + 0.1);
  const mouille = w.pouvoirs.pas(sec), avant = (lui.hp = 10, avancer(w, 1), lui.hp);
  jungle(w, 0, O.x, O.y); lui.hp = 10; lui.x = O.x + TILE; lui.y = O.y; sec.x = O.x; sec.y = O.y; w.rebuildGrid(); const pas = w.pouvoirs.pas(sec); avancer(w, 1);
  check('la jungle boit la marée : les siens n’y sont plus ralentis, l’ennemi n’y reçoit que la moitié des soins', mouille < 1 && avant > 10.5 && pas === 1 && Math.abs((lui.hp - 10) / (avant - 10) - J.boit / 100) < 0.06, `${mouille} ${avant} ${pas} ${lui.hp}`);
}

console.log('--- Le poison ---');
{
  const w = partie(), O = plaine(w), t = poser(w, 0, 'archer', O.x, O.y), c = solide(poser(w, 1, 'champion', O.x + 3 * TILE, O.y)), D = T('archer').poison;
  w.performAttack(t, c); avancer(w, 1);
  const coup = 1e6 - c.maxHp + computeDamage(t.def, t.player, c);
  check('la fléchette touche, puis la blessure continue', c.venin && c.venin.camp === 0 && c.hp < 1e6 - coup);
  avancer(w, D + 0.5);
  check(`en tout, ${D} points de plus, armure ou pas`, Math.abs(1e6 - c.hp - coup - D * VENIN) < 0.11 && !c.venin, `${1e6 - c.hp - coup}`);
  w.empoisonner(c, t); avancer(w, 2); w.empoisonner(c, t); const hp = c.hp; avancer(w, 1);
  check('deux fléchettes ne s’ajoutent pas : la durée repart', Math.abs(hp - c.hp - VENIN) < 0.06 && Math.abs(c.venin.jusque - w.time - D + 1) < 0.06);
  const y = restoreWorld(JSON.parse(etat(w)));
  avancer(w, 3); avancer(y, 3);
  check('une partie reprise pendant le poison finit pareil', etat(y) === etat(w));
  w.empoisonner(c, t); const soigneuse = poser(w, 1, 'priest', c.x + 20, c.y); c.hp = 100; w.performAttack(soigneuse, c);
  check('un soin l’arrête', c.venin === null);
  const faible = poser(w, 1, 'militia', O.x + 2 * TILE, O.y + 2 * TILE); faible.hp = 2; const tues = w.players[0].stats.killed; w.empoisonner(faible, t); avancer(w, 3);
  check('il peut tuer, et la victime compte pour qui a tiré', faible.dead && w.players[0].stats.killed === tues + 1);
  const belier = poser(w, 1, 'ram', O.x, O.y + 4 * TILE), os = partie(['ocelan', 'mort']), P = plaine(os), squelette = poser(os, 1, 'militia', P.x, P.y), tc = w.buildings.find((b) => b.playerIndex === 1);
  w.empoisonner(belier, t); w.empoisonner(tc, t); os.empoisonner(squelette, poser(os, 0, 'archer', P.x + 40, P.y));
  check('ni les engins, ni les bâtiments, ni les squelettes', !belier.venin && !tc.venin && !squelette.venin);
  const javelot = poser(w, 0, 'crossbowman', O.x, O.y - 40); c.venin = null; w.empoisonner(c, javelot);
  check('un javelot n’en porte pas', !c.venin);
  w.applyTech(w.players[0], 'venin'); w.empoisonner(c, javelot);
  check('… sauf avec le Venin de grenouille', c.venin && Math.abs(c.venin.jusque - w.time - T('crossbowman').poisonAppris) < 1e-9);
  w.empoisonner(c, t);
  check('… qui fait durer deux fois plus celui des fléchettes', Math.abs(c.venin.jusque - w.time - 2 * D) < 1e-9);
}

console.log('--- Le Serpent à plumes ---');
{
  const w = partie(), O = plaine(w), { map } = w, cx = Math.floor(O.x / TILE), cy = Math.floor(O.y / TILE);
  // Un mur ennemi d'un bord à l'autre de la plaine, une rivière derrière.
  for (let ty = 0; ty < map.h; ty++) { map.terrain[map.idx(cx + 5, ty)] = TERRAIN.WATER; map.blocked[map.idx(cx + 5, ty)] |= 1; map.terrain[map.idx(cx + 6, ty)] = TERRAIN.WATER; map.blocked[map.idx(cx + 6, ty)] |= 1; }
  for (let k = -9; k <= 9; k++) w.placeBuilding(1, 'mur', cx + 3, cy + k, []);
  for (const b of w.buildings) if (b.type === 'mur') { b.complete = b.fonde = true; b.hp = b.maxHp; }
  w.remparts.version++;
  const s = poser(w, 0, 'hydra', O.x, O.y), but = { x: O.x + 9 * TILE, y: O.y };
  s.moveTo(but.x, but.y);
  let droit = true; for (let k = 0; k < 400 && s.state === STATE.MOVE; k++) { w.update(1 / 20); if (Math.abs(s.y - O.y) > TILE * 1.5) droit = false; }
  check('il passe droit par-dessus le mur et la rivière', droit && Math.abs(s.x - but.x) < TILE, `${((s.x - O.x) / TILE).toFixed(1)} ${s.state}`);
  s.moveTo(O.x + 5.5 * TILE, O.y); avancer(w, 12);
  check('il ne se repose que sur la terre ferme', !map.isBlocked(Math.floor(s.x / TILE), Math.floor(s.y / TILE)) && s.state === STATE.IDLE, `${((s.x - O.x) / TILE).toFixed(1)} ${((s.y - O.y) / TILE).toFixed(1)} ${s.state}`);
  const y = restoreWorld(JSON.parse(etat(w)));
  s.moveTo(O.x, O.y); y.units.find((u) => u.id === s.id).moveTo(O.x, O.y); avancer(w, 4); avancer(y, 4);
  check('une partie reprise le fait voler pareil', etat(y) === etat(w));
  const milicien = poser(w, 0, 'militia', O.x, O.y + TILE); milicien.moveTo(but.x, but.y); avancer(w, 10);
  check('les autres restent du bon côté du mur', milicien.x < O.x + 4 * TILE);
}

console.log('--- L’ordinateur ---');
{
  const w = new World({ mode: 'express', difficulty: 'normal', seed: 31, civs: ['orque', 'ocelan'], places: ['ordinateur', 'ordinateur'] });
  let jungles = 0, plus = 0, repris = null;
  for (let k = 0; k < 700 && !w.gameOver; k++) {
    avancer(w, 1);
    for (const e of w.drainEvents()) if (e.type === 'pouvoir' && e.geste === 'jungle') jungles++;
    plus = Math.max(plus, w.units.filter((u) => u.playerIndex === 1 && !u.isVillager && !u.isAnimal).length);
    if (!repris && w.pouvoirs.zones.some((z) => z.genre === 'jungle' && z.age > 3)) {
      repris = restoreWorld(JSON.parse(etat(w)));
      avancer(w, 10); avancer(repris, 10);
      check('une partie reprise dans la jungle continue à l’identique', etat(repris) === etat(w));
    }
  }
  check('il mène son armée et se sert de la Jungle', plus >= 6 && jungles > 0 && !!repris, `${plus} soldats, ${jungles} jungles, ${Math.round(w.time)} s`);
}

console.log(failures ? `\n${failures} essai(s) en échec` : '\nTous les essais des Océlans passent.');
process.exit(failures ? 1 : 0);
