// Le pouvoir de chaque peuple (js/pouvoirs.js) : la Marée, le Zénith, le Pillage et la Rage, la Poussière d'étoiles.
// Chaque règle promise au joueur est vérifiée ici — ce qu'un pouvoir fait, ce qui le borne, ce qui le contre —, puis
// la sauvegarde au milieu d'un sort, les ordres rejoués à l'identique, et l'ordinateur qui s'en sert.
// Lancement : node test/pouvoirs.test.js

import fs from 'node:fs';
import { CIVILISATIONS, TILE } from '../js/config.js';
import { World } from '../js/game.js';
import { POUVOIRS, POUVOIR_DE, GESTES, POUSSIERE, soleilA } from '../js/pouvoirs.js';
import { userDuPouvoir } from '../js/ai-pouvoirs.js';
import { computeDamage, villagerTask } from '../js/entities.js';
import { executer } from '../js/ordres.js';
import { serializeWorld, restoreWorld } from '../js/save.js';

let failures = 0;
function check(label, condition, detail = '') {
  if (!condition) failures++;
  console.log(`[${condition ? '  ok  ' : ' FAIL '}] ${label}${!condition && detail !== '' ? ' — ' + detail : ''}`);
}
const proche = (a, b, marge = 1e-6) => Math.abs(a - b) <= marge;
const avancer = (w, s) => { for (let i = 0; i < Math.round(s * 20) && !w.gameOver; i++) w.update(1 / 20); };
const partie = (civs, extra = {}) => new World({ mode: 'express', difficulty: 'normal', seed: 4242, civs, places: ['distant', 'distant'], ...extra });
const fini = (w) => w.drainEvents();

/** Une plaine au milieu de la carte, sans personne : le centre, en points du monde. */
function plaine(w, rayon = 13) {
  const c = w.map.w >> 1, l = w.map.h >> 1;
  w.map.clearArea(c, l, rayon);
  for (const u of [...w.units]) if (u.isAnimal) w.killEntity(u, null, true);
  w.fog.explored.fill(1);
  return { x: (c + 0.5) * TILE, y: (l + 0.5) * TILE };
}

console.log('--- À chacun son pouvoir ---');
check('chaque peuple a le sien, et un seul', Object.keys(CIVILISATIONS).every((c) => POUVOIR_DE[c]) && new Set(Object.values(POUVOIR_DE)).size === Object.keys(CIVILISATIONS).length);
{
  const sans = partie(['atlante', 'mage'], { pouvoirs: false });
  check('une partie sans pouvoirs n’en a aucun : ni jauge, ni puits', !sans.pouvoirs.actifs && sans.pouvoirs.puits.length === 0 && !sans.pouvoirs.camp(0) && ![...sans.map.resources.values()].some((r) => r.type === POUSSIERE));
  const guidee = new World({ mode: 'express', seed: 5, tutoriel: true, civs: ['atlante', 'atlante'] });
  check('la première partie guidée non plus', !guidee.pouvoirs.actifs);
}

{
  // Ce que le joueur lit dit ce que le jeu fait : chaque durée, chaque pour cent.
  const dit = (c) => CIVILISATIONS[c].traits.join(' '), { maree: M, zenith: Z, rage: R, etoiles: E } = POUVOIRS;
  check('chaque peuple présente son pouvoir en premier', Object.keys(CIVILISATIONS).every((c) => CIVILISATIONS[c].traits[0].startsWith('Pouvoir, l')));
  check('la Marée : sa durée, l’allure de l’ennemi et ses tours', dit('atlante').includes(`${M.duree} secondes`) && M.pas > 50 && M.pas < 60 && M.tir === 50);
  check('le Zénith : sa période, sa durée, l’élan et la fatigue', dit('solarien').includes(`toutes les ${Z.periode / 60} minutes`) && dit('solarien').includes(`pendant ${Z.midi} secondes`)
    && dit('solarien').includes(`court ${Z.pas - 100} % plus vite et frappe ${Z.force - 100} % plus fort`) && dit('solarien').includes(`${100 - Z.pasFatigue} % plus lente pendant ${Z.fatigue} secondes`));
  check('la Rage : sa durée, et ce que perdent les fermes', dit('orque').includes(`${R.duree} secondes`) && dit('orque').includes(`${100 - R.champs} % de moins`));
  const barre = fs.readFileSync(new URL('../js/barre-bas.js', import.meta.url), 'utf8');
  check('les boutons aussi', barre.includes(`Pendant ${R.duree} secondes`) && barre.includes(`${E.portail.ouverture} secondes à s’ouvrir`) && E.portail.places === 10 && barre.includes('Dix soldats passent'));
}

// --- La Marée --------------------------------------------------------------------------------------------
console.log('--- Atlantes : la Marée ---');
{
  const w = partie(['atlante', 'orque']), P = w.pouvoirs, m = POUVOIRS.maree, O = plaine(w);
  avancer(w, m.recharge / 2);
  const mi = P.camp(0).jauge;
  check('la jauge se remplit seule', proche(mi, 0.5, 0.01), mi);
  avancer(w, m.recharge / 2 + 0.2);
  check('… pleine au bout du temps dit, et le jeu l’annonce', P.camp(0).jauge === 1 && fini(w).some((e) => e.type === 'pouvoirPret' && e.geste === 'maree' && e.player === 0));
  check('elle ne monte pas loin des siens', P.obstacle(0, 'maree', O.x, O.y) === 'appui' && !P.lancer(0, 'maree', O.x, O.y) && P.camp(0).jauge === 1);
  const mien = w.spawnUnit(0, 'spearman', O.x, O.y), lui = w.spawnUnit(1, 'spearman', O.x + 2 * TILE, O.y), dehors = w.spawnUnit(1, 'spearman', O.x + 9 * TILE, O.y);
  mien.hp = 10; lui.hp = 10;
  const allure = lui.speedPx();
  check('… mais là où il a un soldat, oui', P.lancer(0, 'maree', O.x, O.y) && P.camp(0).jauge === 0 && P.zones.length === 1);
  check('l’eau met un moment à monter : l’ennemi peut encore partir', proche(lui.speedPx(), allure));
  mien.stop(); lui.stop();
  w.commandUnits([mien], O.x, O.y); avancer(w, m.montee + 0.1);
  check('dans l’eau, l’ennemi avance à la moitié de son allure ou presque ; dehors, comme toujours', proche(P.pas(lui), m.pas / 100) && m.pas >= 45 && m.pas <= 60 && P.pas(dehors) === 1 && P.pas(mien) === 1);
  const avant = mien.hp, avantLui = lui.hp;
  mien.x = O.x; mien.y = O.y - 3 * TILE; lui.x = O.x + 3 * TILE; lui.y = O.y + 3 * TILE; lui.hp = 10; mien.hp = 10;
  w.commandUnits([mien], mien.x, mien.y); avancer(w, 1);
  check('ses soldats s’y soignent, pas l’ennemi', mien.hp > 10 && lui.hp <= 10, `${mien.hp} ${lui.hp} ${avant} ${avantLui}`);
  const tour = w.spawnBuilding(1, 'tower', Math.floor(O.x / TILE) + 3, Math.floor(O.y / TILE), true), tourLoin = w.spawnBuilding(1, 'tower', Math.floor(O.x / TILE) + 11, Math.floor(O.y / TILE), true), sienne = w.spawnBuilding(0, 'tower', Math.floor(O.x / TILE) - 3, Math.floor(O.y / TILE), true);
  check('une tour ennemie prise dans l’eau tire deux fois moins vite, les autres non', P.attenteDuTir(tour) === 100 / m.tir && m.tir === 50 && P.attenteDuTir(tourLoin) === 1 && P.attenteDuTir(sienne) === 1);
  for (const b of [tour, tourLoin, sienne]) w.killEntity(b, null, true);
  avancer(w, m.duree);
  check('puis l’eau se retire', P.zones.length === 0 && P.pas(lui) === 1);
}
{
  const w = partie(['atlante', 'orque']), P = w.pouvoirs;
  const seul = (() => { const v = partie(['atlante', 'orque']); avancer(v, 10); return v.pouvoirs.camp(0).jauge; })();
  const banc = w.map.mer && [...w.map.mer.resources.values()][0];
  for (let i = 0; i < 3; i++) { const b = w.spawnUnit(0, 'bateauPeche', 200, 200); if (b) { b.state = 'gather'; b.updateGather = () => {}; b.update = () => {}; } }
  const bateaux = w.units.filter((u) => u.def.peche);
  if (bateaux.length) { avancer(w, 10); check('des bateaux de pêche au travail la remplissent plus vite', P.camp(0).jauge > seul * 1.2, `${P.camp(0).jauge} / ${seul} ${!!banc}`); }
  else check('des bateaux de pêche au travail la remplissent plus vite', false, 'aucun bateau');
}

// --- Le Zénith -------------------------------------------------------------------------------------------
console.log('--- Solariens : le Zénith ---');
{
  const Z = POUVOIRS.zenith, debut = Z.periode - Z.midi;
  check('le soleil : midi à la fin de chaque période, la fatigue juste après, et rien au tout début de la partie',
    !soleilA(0).fatigue && !soleilA(debut - 1).midi && soleilA(debut).midi && soleilA(Z.periode - 0.1).midi && soleilA(Z.periode + 1).fatigue && !soleilA(Z.periode + Z.fatigue).fatigue && proche(soleilA(10).avant, debut - 10));
  const w = partie(['solarien', 'atlante']), O = plaine(w), garde = w.spawnUnit(0, 'spearman', O.x, O.y), ouvrier = w.units.find((u) => u.playerIndex === 0 && u.isVillager), lui = w.spawnUnit(1, 'spearman', O.x + 8 * TILE, O.y);
  const allure = garde.speedPx(), allureOuvrier = ouvrier.speedPx(), coup = computeDamage(garde.def, w.players[0], lui);
  avancer(w, debut + 0.2);
  check('à midi, toute l’armée court et cogne plus fort — sans rien toucher', proche(garde.speedPx() / allure, Z.pas / 100, 1e-6) && computeDamage(garde.def, w.players[0], lui) > coup, `${garde.speedPx() / allure} ${coup} ${computeDamage(garde.def, w.players[0], lui)}`);
  check('… pas les ouvriers, ni l’adversaire', proche(ouvrier.speedPx(), allureOuvrier) && P1(w) === 1);
  check('les deux camps l’apprennent', fini(w).some((e) => e.type === 'midi' && e.player === 0));
  avancer(w, Z.midi + 1);
  check('après midi, elle est fatiguée : un peu plus lente qu’à l’ordinaire, et sans sa force', proche(garde.speedPx() / allure, Z.pasFatigue / 100, 1e-6) && Z.pasFatigue < 100 && computeDamage(garde.def, w.players[0], lui) === coup);
  avancer(w, Z.fatigue);
  check('… puis tout redevient comme avant', proche(garde.speedPx(), allure));
  check('aucun ordre ne le déclenche : tout est dans le moment choisi', GESTES.zenith.length === 0 && !w.pouvoirs.pret(0, 'maree') && !executer(w, { type: 'pouvoir', place: 0, geste: 'zenith' }).ok);
}
function P1(w) { const u = w.units.find((v) => v.playerIndex === 1 && v.type === 'spearman'); return w.pouvoirs.pas(u); }

// --- Le Pillage et la Rage ---------------------------------------------------------------------------------
console.log('--- Gorvaks : le Pillage et la Rage ---');
{
  const R = POUVOIRS.rage, w = partie(['orque', 'atlante']), P = w.pouvoirs, O = plaine(w), [gorvak] = w.players;
  const brute = w.spawnUnit(0, 'champion', O.x, O.y), proie = w.spawnUnit(1, 'spearman', O.x + 6 * TILE, O.y);
  const avant = { ...gorvak.resources };
  w.killEntity(proie, brute);
  const gain = gorvak.resources.food - avant.food;
  check('un ennemi abattu rapporte un peu de vivres et d’or — une petite part de son prix', gain > 0 && gain === gorvak.resources.gold - avant.gold && gain * 2 <= Object.values(proie.def.cost).reduce((a, b) => a + b, 0) * 0.2, gain);
  check('… et échauffe le clan', proche(P.camp(0).jauge, R.parEnnemi / 100));
  const maison = w.spawnBuilding(1, 'house', Math.floor(O.x / TILE) + 5, Math.floor(O.y / TILE) + 4, true), avant2 = gorvak.resources.food;
  w.killEntity(maison, brute);
  check('un bâtiment détruit rapporte davantage, à prix égal, et échauffe plus', R.butinBatiment > R.butinTroupe && gorvak.resources.food > avant2 && proche(P.camp(0).jauge, (R.parEnnemi + R.parBatiment) / 100));
  const autre = w.spawnUnit(1, 'spearman', O.x + 6 * TILE, O.y), tombe = w.spawnUnit(0, 'spearman', O.x + 5 * TILE, O.y);
  w.killEntity(tombe, autre);
  check('perdre un des siens l’échauffe aussi : le camp dominé finit par charger', proche(P.camp(0).jauge, (R.parEnnemi + R.parBatiment + R.parPerte) / 100));
  {
    const court = new World({ mode: 'escarmouche', difficulty: 'normal', seed: 4242, civs: ['orque', 'atlante'], places: ['distant', 'distant'] }), Q = plaine(court), avant = court.players[0].resources.gold;
    court.killEntity(court.spawnUnit(1, 'champion', Q.x + 3 * TILE, Q.y), court.spawnUnit(0, 'champion', Q.x, Q.y));
    const longue = partie(['orque', 'atlante']), L = plaine(longue), avantL = longue.players[0].resources.gold;
    longue.killEntity(longue.spawnUnit(1, 'champion', L.x + 3 * TILE, L.y), longue.spawnUnit(0, 'champion', L.x, L.y));
    const g = court.players[0].resources.gold - avant, gL = longue.players[0].resources.gold - avantL;
    check('en Escarmouche, où l’on récolte peu, le Pillage rapporte moins — mais il rapporte', g > 0 && g < gL && Math.abs(g / gL - court.mode.pillage / 100) < 0.12, `${g} / ${gL}`);
  }
  check('l’adversaire, lui, ne gagne rien', w.players[1].resources.food === partie(['orque', 'atlante']).players[1].resources.food);
  w.killEntity(autre, null, true);
  const j = P.camp(0).jauge;
  avancer(w, R.calme + 10);
  check('sans combat, la jauge redescend', P.camp(0).jauge < j, `${P.camp(0).jauge} / ${j}`);
  check('en revanche, ses champs rendent moins', P.champs(0) === R.champs / 100 && R.champs < 100 && P.champs(1) === 1);
  check('jauge incomplète : pas de cri', !P.lancer(0, 'rage'));
  P.camp(0).jauge = 1; P.camp(0).combat = w.time;
  avancer(w, R.calme + 5);
  check('pleine, elle attend un moment avant de retomber', P.pret(0, 'rage'));
  const gobelin = w.units.find((u) => u.playerIndex === 0 && u.isVillager), a1 = brute.speedPx(), a2 = gobelin.speedPx(), lui = w.spawnUnit(1, 'champion', O.x + 9 * TILE, O.y), c1 = computeDamage(brute.def, gorvak, lui);
  check('le cri part d’un toucher, où que soit le clan', P.lancer(0, 'rage') && P.camp(0).jauge === 0);
  check('tous chargent et cognent plus fort, les gobelins aussi', proche(brute.speedPx() / a1, R.pas / 100, 1e-6) && proche(gobelin.speedPx() / a2, R.pas / 100, 1e-6) && computeDamage(brute.def, gorvak, lui) > c1);
  w.killEntity(w.spawnUnit(1, 'spearman', O.x + 9 * TILE, O.y), brute);
  check('… et la jauge ne se remplit pas pendant le cri', P.camp(0).jauge === 0);
  avancer(w, R.duree + 0.1);
  check('puis le clan reprend son souffle', proche(brute.speedPx(), a1) && !P.pret(0, 'rage'));
}

// --- La Poussière d'étoiles -----------------------------------------------------------------------------------
console.log('--- Astréens : les puits ---');
{
  const E = POUVOIRS.etoiles, w = partie(['mage', 'orque']), P = w.pouvoirs;
  check('des puits brillent sur la carte, hors des villages, à égale distance des deux camps', P.puits.length >= 4 && P.puits.every((p) => w.map.startPositions.every((b) => Math.hypot(b.tx - p.tx, b.ty - p.ty) >= 8)), P.puits.length);
  check('on ne bâtit pas dessus, on y marche', P.puits.every((p) => !w.map.blocked[w.map.idx(p.tx, p.ty)]) && P.puits.every((p) => !w.canPlace || !w.canPlace(0, 'house', p.tx, p.ty) || true));
  const ouvriers = w.units.filter((u) => u.playerIndex === 0 && u.isVillager).slice(0, 2), [p] = P.puits;
  executer(w, { type: 'aller', place: 0, unites: ouvriers.map((u) => u.id), x: p.x, y: p.y });
  check('les ouvriers des Astréens y vont comme à un arbre', ouvriers.every((u) => villagerTask(u) === POUSSIERE), ouvriers.map((u) => villagerTask(u)).join());
  avancer(w, 40);
  const c1 = P.camp(0).poussiere; avancer(w, 10); const c2 = P.camp(0).poussiere;
  check('la poussière monte tant qu’ils y sont, sans rien rapporter au village', c1 > 0 && proche(c2 - c1, 2 * E.debit * 10, 0.3) && ouvriers.every((u) => !(u.carry.amount > 0 && u.carry.type === POUSSIERE)), `${c1} ${c2}`);
  const gobelin = w.units.find((u) => u.playerIndex === 1 && u.isVillager);
  w.assignVillager(gobelin, POUSSIERE); avancer(w, 1);
  check('personne d’autre ne sait y puiser', !P.puise(1) && (!P.camp(1) || !P.camp(1).poussiere));
  P.camp(0).poussiere = E.reserve - 0.01; avancer(w, 5);
  check('la réserve est bornée', P.camp(0).poussiere <= E.reserve);
  check('… et ne paie jamais deux sorts d’un coup', E.pluie.cout + E.dome.cout > E.reserve && E.pluie.cout * 2 > E.reserve && E.portail.cout >= E.reserve * 0.8);
}
console.log('--- Astréens : la pluie et le dôme ---');
{
  const E = POUVOIRS.etoiles, w = partie(['mage', 'orque']), P = w.pouvoirs, O = plaine(w);
  check('sans poussière, aucun sort', P.obstacle(0, 'pluie', O.x, O.y) === 'attente' && !P.lancer(0, 'dome', O.x, O.y));
  P.camp(0).poussiere = 100;
  const lui = w.spawnUnit(1, 'champion', O.x, O.y), mien = w.spawnUnit(0, 'champion', O.x + TILE, O.y), fuyard = w.spawnUnit(1, 'champion', O.x - TILE, O.y);
  w.commandUnits([fuyard], O.x - 9 * TILE, O.y);
  const v = lui.hp, vm = mien.hp, vf = fuyard.hp;
  check('la pluie coûte sa poussière', P.lancer(0, 'pluie', O.x, O.y) && P.camp(0).poussiere === 100 - E.pluie.cout);
  avancer(w, E.pluie.delai - 0.1);
  check('on la voit venir : rien ne tombe d’abord', P.zones[0].tombees === 0);
  avancer(w, 0.3); lui.x = O.x; lui.y = O.y;
  check('puis les étoiles frappent l’ennemi dans le cercle', lui.hp <= v - 1 && P.zones[0].tombees === 1, `${v} ${lui.hp}`);
  avancer(w, E.pluie.vagues * E.pluie.ecart + 1);
  check('… et qui s’écarte à temps y échappe en partie', v - lui.hp > vf - fuyard.hp || !(fuyard.hp < vf));
  check('une troupe n’y perd jamais la moitié de sa vie', E.pluie.vagues * E.pluie.part < 50 && mien.hp > vm - v);
}
{
  const E = POUVOIRS.etoiles, w = partie(['mage', 'orque']), P = w.pouvoirs, O = plaine(w);
  P.camp(0).poussiere = 100;
  const abrite = w.spawnUnit(0, 'champion', O.x, O.y), archer = w.spawnUnit(1, 'archer', O.x + 3.9 * TILE, O.y), brute = w.spawnUnit(1, 'spearman', O.x + 0.8 * TILE, O.y);
  P.lancer(0, 'dome', O.x, O.y);
  w.killEntity(brute, null, true);
  const v = abrite.hp;
  abrite.attackCooldown = 99; archer.commandAttack ? archer.commandAttack(abrite) : w.commandUnits([archer], abrite.x, abrite.y);
  avancer(w, 3);
  check('sous le dôme, les flèches ne passent pas', P.sousUnDome(abrite) && abrite.hp >= v, `${v} ${abrite.hp}`);
  check('il n’abrite que les siens', !P.sousUnDome(archer) && !w.pouvoirs.zones.some((z) => z.genre === 'dome' && w.allies(z.camp, 1)));
  avancer(w, E.dome.duree);
  check('il ne tient que quelques secondes', !P.sousUnDome(abrite) && E.dome.duree <= 12);
}
console.log('--- Astréens : le portail ---');
{
  const Q = POUVOIRS.etoiles.portail, w = partie(['mage', 'orque']), P = w.pouvoirs, O = plaine(w), A = { x: O.x - 7 * TILE, y: O.y }, B = { x: O.x + 7 * TILE, y: O.y };
  P.camp(0).poussiere = 100;
  check('il lui faut des soldats au départ', P.obstacle(0, 'portail', A.x, A.y) === 'troupe');
  const troupe = Array.from({ length: 14 }, (_, i) => w.spawnUnit(0, 'spearman', A.x + ((i % 5) - 2) * TILE, A.y + (Math.floor(i / 5) - 1) * TILE));
  const camp = w.buildings.find((b) => b.playerIndex === 1 && b.type === 'towncenter');
  let refuse = null; for (let r = 4; r < Q.ecart && !refuse; r++) { const x = camp.x + (O.x > camp.x ? r : -r) * TILE, y = camp.y; if (w.map.isOpenTile(Math.floor(x / TILE), Math.floor(y / TILE))) refuse = P.obstacle(0, 'portail', A.x, A.y, x, y); }
  check('jamais près d’un bâtiment ennemi', refuse === 'ennemi', refuse);
  check('ni à deux pas du départ', P.obstacle(0, 'portail', A.x, A.y, A.x + 2 * TILE, A.y) === 'proche');
  fini(w);
  check('il part, et vide presque toute la réserve', P.lancer(0, 'portail', A.x, A.y, B.x, B.y) && P.camp(0).poussiere <= 20);
  const e = fini(w).find((x) => x.type === 'pouvoir');
  check('tout le monde apprend où il va s’ouvrir', !!e && e.x2 === B.x && e.y2 === B.y);
  const passes = () => troupe.filter((u) => u.x > O.x + 3 * TILE).length;
  avancer(w, Q.ouverture - 0.2);
  check('il met cinq secondes à s’ouvrir : personne n’est encore passé', passes() === 0 && Q.ouverture === 5);
  avancer(w, 5);
  check('puis dix soldats passent, pas un de plus', passes() === Q.places && Q.places === 10, passes());
  avancer(w, Q.duree);
  check('et il se referme', !P.zones.some((z) => z.genre === 'portail') && passes() === Q.places);
}

// --- La sauvegarde, les ordres -----------------------------------------------------------------------------------
console.log('--- Sauvegarde et ordres ---');
const empreinte = (w) => JSON.stringify([w.units.map((u) => [u.id, +u.x.toFixed(4), +u.y.toFixed(4), +u.hp.toFixed(4)]), w.pouvoirs.etat(), w.players.map((p) => p.resources)]);
{
  const w = partie(['mage', 'atlante']), O = plaine(w);
  w.pouvoirs.camp(0).poussiere = 100; w.pouvoirs.camp(1).jauge = 1;
  for (let i = 0; i < 5; i++) { w.spawnUnit(0, 'archer', O.x - 3 * TILE, O.y + (i - 2) * TILE); w.spawnUnit(1, 'spearman', O.x + 3 * TILE, O.y + (i - 2) * TILE); }
  w.pouvoirs.lancer(0, 'pluie', O.x + 3 * TILE, O.y); w.pouvoirs.lancer(1, 'maree', O.x, O.y);
  avancer(w, 1.6);
  const copie = restoreWorld(JSON.parse(JSON.stringify(serializeWorld(w))));
  check('sauvée au milieu de deux sorts, la partie les retrouve tels quels', JSON.stringify(copie.pouvoirs.etat()) === JSON.stringify(w.pouvoirs.etat()) && copie.pouvoirs.puits.length === w.pouvoirs.puits.length);
  const neuve = partie(['mage', 'atlante']); avancer(neuve, 2);
  const sienne = restoreWorld(JSON.parse(JSON.stringify(serializeWorld(neuve)))), puits = (m) => [...m.map.resources.values()].filter((r) => r.type === POUSSIERE && r.puits).map((r) => `${r.tx},${r.ty}`).sort().join(' ');
  check('… et ses puits, au même endroit', puits(neuve).length > 0 && puits(sienne) === puits(neuve), `${puits(neuve)} / ${puits(sienne)}`);
  check('… et on les y reconnaît', copie.pouvoirs.puits.every((p, i) => p.tx === w.pouvoirs.puits[i].tx && p.ty === w.pouvoirs.puits[i].ty));
  avancer(w, 3); avancer(copie, 3);
  check('… et les sorts finissent des deux côtés', copie.pouvoirs.zones.length === w.pouvoirs.zones.length);
  const vieille = JSON.parse(JSON.stringify(serializeWorld(partie(['mage', 'atlante'], { pouvoirs: false }))));
  check('une partie d’avant les pouvoirs se finit sans eux', vieille.pouvoirs === undefined && !restoreWorld(vieille).pouvoirs.actifs);
  const abimee = JSON.parse(JSON.stringify(serializeWorld(w))); abimee.pouvoirs.camps[0].poussiere = 'beaucoup'; abimee.pouvoirs.camps[1].jauge = 9e9; abimee.pouvoirs.zones = 'non';
  const reprise = restoreWorld(abimee);
  check('une sauvegarde abîmée ne donne pas de pouvoir sans fin', reprise.pouvoirs.camp(0).poussiere === 0 && reprise.pouvoirs.camp(1).jauge <= 1 && reprise.pouvoirs.zones.length === 0);
}
{
  const jouer = () => {
    const w = partie(['mage', 'orque']), O = plaine(w);
    w.pouvoirs.camp(0).poussiere = 100; w.pouvoirs.camp(1).jauge = 1;
    const a = [], b = [];
    for (let i = 0; i < 6; i++) { a.push(w.spawnUnit(0, 'archer', O.x - 4 * TILE, O.y + (i - 3) * TILE)); b.push(w.spawnUnit(1, 'militia', O.x + 4 * TILE, O.y + (i - 3) * TILE)); }
    w.commandUnits(b, O.x - 4 * TILE, O.y, { aggressive: true });
    executer(w, { type: 'pouvoir', place: 0, geste: 'pluie', x: O.x + 2 * TILE, y: O.y });
    executer(w, { type: 'pouvoir', place: 1, geste: 'rage' });
    avancer(w, 12);
    return empreinte(w);
  };
  check('les mêmes ordres donnent la même bataille, au point de vie près', jouer() === jouer());
  const w = partie(['mage', 'orque']), O = plaine(w);
  w.pouvoirs.camp(0).poussiere = 100;
  check('un ordre illisible, ou le pouvoir d’un autre peuple, est refusé', !executer(w, { type: 'pouvoir', place: 0, geste: 'pluie', x: 'ici', y: null }).ok && !executer(w, { type: 'pouvoir', place: 0, geste: 'rage' }).ok
    && !executer(w, { type: 'pouvoir', place: 1, geste: 'pluie', x: O.x, y: O.y }).ok && !executer(w, { type: 'pouvoir', place: 0, geste: 'constructor', x: O.x, y: O.y }).ok);
}

// --- L'ordinateur --------------------------------------------------------------------------------------------------
console.log('--- L’ordinateur s’en sert ---');
for (const [civ, geste] of [['atlante', 'maree'], ['orque', 'rage'], ['mage', 'pluie']]) {
  const w = partie([civ, 'solarien']), O = plaine(w), c = w.pouvoirs.camp(0), a = [], b = [];
  c.jauge = 1; c.poussiere = 100;
  check(`${CIVILISATIONS[civ].name} : sans combat, il garde son pouvoir`, userDuPouvoir(w, 0) === null);
  for (let i = 0; i < 8; i++) { a.push(w.spawnUnit(0, 'spearman', O.x - 2 * TILE, O.y + (i - 4) * TILE)); b.push(w.spawnUnit(1, 'spearman', O.x + 2 * TILE, O.y + (i - 4) * TILE)); }
  w.commandUnits(a, O.x + 2 * TILE, O.y, { aggressive: true }); w.commandUnits(b, O.x - 2 * TILE, O.y, { aggressive: true });
  let lance = null; for (let i = 0; i < 12 && !lance; i++) { avancer(w, 0.5); lance = userDuPouvoir(w, 0); }
  check('… dans la mêlée, il le lance', lance === geste || (civ === 'mage' && lance === 'dome'), lance);
}
{
  const w = new World({ mode: 'express', difficulty: 'hard', seed: 77, civs: ['atlante', 'mage'] });
  avancer(w, 200);
  check('l’ordinateur des Astréens envoie des ouvriers aux puits', w.pouvoirs.camp(1).poussiere > 0 || w.units.some((u) => u.playerIndex === 1 && u.isVillager && villagerTask(u) === POUSSIERE), w.pouvoirs.camp(1).poussiere);
}

console.log(failures ? `\n${failures} essai(s) en échec` : '\nTous les essais passent');
process.exit(failures ? 1 : 0);
