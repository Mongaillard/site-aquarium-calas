// Les remparts : tracé au doigt, prix, chantiers à la suite, portail ouvert aux
// siens et fermé à l'ennemi, tours dans la ligne, mur que l'on perce quand il
// barre la route, village fermé, sauvegarde et anciennes parties.
// Lancement : node jeu/test/murs.test.js

import { World } from '../js/game.js';
import { TILE, TICKS_PER_SECOND, BUILDING_TYPES, estMilitaire } from '../js/config.js';
import { tracer, portailOuvert, DIRS } from '../js/remparts.js';
import { executer } from '../js/ordres.js';
import { serializeWorld, restoreWorld } from '../js/save.js';
import { STATE } from '../js/entities.js';
import { contour } from '../js/ai-rempart.js';
import { TraceRempart } from '../js/trace-rempart.js';
import { formeDe, piecesDuPlan, etatDe, tourEnLigne } from '../js/remparts-dessin.js';
import { PLANCHES, VARIANTES } from '../js/remparts-planche.js';

const DT = 1 / TICKS_PER_SECOND;
let failures = 0;

function check(label, condition, detail = '') {
  const status = condition ? '  ok  ' : ' FAIL ';
  if (!condition) failures++;
  console.log(`[${status}] ${label}${detail ? ' — ' + detail : ''}`);
}
const c = (tx, ty) => ({ tx, ty });
const milieu = (t) => t * TILE + TILE / 2;
const texte = (cases) => cases.map((k) => `${k.tx},${k.ty}`).join(' ');
const avance = (w, secondes, jusqua = () => false) => {
  for (let i = 0; i < secondes * TICKS_PER_SECOND; i++) { if (jusqua()) return i * DT; w.update(DT); }
  return secondes;
};

/** Une plaine nue, au milieu de la carte, sans ordinateur : ce qui s'y passe ne dépend que de ce qu'on y met. */
function plaine(options = {}) {
  const w = new World({ seed: 5, mapSize: 'medium', difficulty: 'normal', places: ['local', 'distant'], ...options });
  const m = w.map;
  for (const e of w.entities.slice()) if (!(e.kind === 'building' && e.type === 'towncenter')) w.killEntity(e, null, true);
  for (const i of [...m.resources.keys()]) m.clearResource(i);
  for (let i = 0; i < m.blocked.length; i++) { m.blocked[i] &= ~1; if (m.terrain[i] === 4) m.terrain[i] = 0; }
  m.releve.version++;
  w.effects.length = 0;
  for (const p of w.players) { p.age = 1; p.resources = { food: 5000, wood: 5000, gold: 5000 }; p.popCap = 100; }
  w.fog.explored.fill(1);
  w.mode = { ...w.mode };
  return w;
}
const M = 30;   // le coin nord-ouest de l'arène, en cases
const ligne = (x0, x1, y) => Array.from({ length: x1 - x0 + 1 }, (_, i) => c(x0 + i, y));
const anneau = (x0, y0, n) => {
  const out = [];
  for (let k = 0; k < n; k++) out.push(c(x0 + k, y0));
  for (let k = 1; k < n; k++) out.push(c(x0 + n - 1, y0 + k));
  for (let k = n - 2; k >= 0; k--) out.push(c(x0 + k, y0 + n - 1));
  for (let k = n - 2; k > 0; k--) out.push(c(x0, y0 + k));
  return out;
};
/** Une ligne déjà bâtie. */
const debout = (w, joueur, cases, portails = []) => {
  const { poses } = w.remparts.poser(joueur, cases, portails);
  for (const b of poses) { w.remparts.fonder(b); b.complete = true; b.hp = b.maxHp; b.buildProgress = b.def.buildTime; }
  return poses;
};

console.log('=== Remparts ===\n');

// ---------------------------------------------------------------------------
console.log('--- Le tracé au doigt ---');
{
  const trait = (points, pas = 0.4) => {
    const out = [];
    for (let i = 1; i < points.length; i++) {
      const [x0, y0] = points[i - 1], [x1, y1] = points[i];
      const n = Math.ceil(Math.hypot(x1 - x0, y1 - y0) / pas);
      for (let k = i === 1 ? 0 : 1; k <= n; k++) out.push(c(x0 + ((x1 - x0) * k) / n, y0 + ((y1 - y0) * k) / n));
    }
    return out;
  };
  const voisines = (cases) => cases.every((k, i) => i === 0 || Math.max(Math.abs(k.tx - cases[i - 1].tx), Math.abs(k.ty - cases[i - 1].ty)) === 1);
  const droit = tracer(trait([[2.5, 5.4], [12.5, 5.6]]));
  check('un trait droit donne un mur droit', texte(droit) === texte(ligne(2, 12, 5)), texte(droit));
  const tremble = tracer(trait([[2.5, 5.5], [5, 5.9], [8, 5.1], [12.5, 5.5]]));
  check('un pouce qui tremble donne encore un mur droit', texte(tremble) === texte(ligne(2, 12, 5)), texte(tremble));
  const coude = tracer(trait([[2.5, 2.5], [10.5, 2.5], [10.5, 9.5]]));
  check('un coude donne un angle droit', voisines(coude) && coude.some((k) => k.tx === 10 && k.ty === 2) && coude.length === 16, texte(coude));
  const biais = tracer(trait([[2.5, 2.5], [9.5, 9.5]]));
  check('une diagonale reste une diagonale', biais.length === 8 && biais.every((k) => k.tx === k.ty), texte(biais));
  const tour = tracer(trait([[10.5, 2.5], [18.5, 6.5], [18.5, 14.5], [10.5, 18.5], [2.5, 12.5], [3.5, 5.5], [10.2, 2.6]]));
  check('un tour complet donne une enceinte sans trou', voisines(tour) && Math.max(Math.abs(tour[0].tx - tour.at(-1).tx), Math.abs(tour[0].ty - tour.at(-1).ty)) <= 1, `${tour.length} cases`);
  check('aucune case en double', new Set(tour.map((k) => texte([k]))).size === tour.length);
  check('un simple toucher donne une case', texte(tracer([c(4.2, 7.9)])) === '4,7');
  check('deux points suffisent (toucher, puis toucher plus loin)', voisines(tracer([c(4, 4), c(12, 9)])) && tracer([c(4, 4), c(12, 9)]).length === 9);
}

// ---------------------------------------------------------------------------
console.log('\n--- Le plan d’une ligne, son prix, ce qui est impossible ---');
{
  const w = plaine();
  const R = w.remparts;
  const cases = ligne(M, M + 9, M);
  let p = R.plan(0, cases);
  check('dix cases libres : dix morceaux, le prix de dix', p.murs === 10 && p.trous === 0 && p.cout.wood === 10 * BUILDING_TYPES.mur.cost.wood, JSON.stringify(p.cout));
  w.map.addResource(M + 3, M, 'wood', null);
  w.map.addResource(M + 4, M, 'gold', null);
  w.map.block(M + 5, M, 1);
  p = R.plan(0, cases);
  check('un arbre, un rocher, l’eau : le mur s’y appuie, sans rien payer ni laisser de trou',
    p.murs === 7 && p.trous === 0 && p.cases.filter((k) => k.etat === 'appui').length === 3);
  w.spawnBuilding(0, 'mill', M + 20, M + 20, true);
  const champ = w.spawnBuilding(0, 'farm', M + 7, M - 1, true);
  p = R.plan(0, cases);
  check('un champ, lui, laisse un trou : ses cases sont dites impossibles', p.trous === 2 && p.murs === 5, `${p.trous} trous`);
  w.killEntity(champ, null, true);
  w.fog.explored[w.map.idx(M + 9, M)] = 0;
  check('ce qu’on n’a pas exploré ne se bâtit pas', R.plan(0, cases).trous === 1);
  w.fog.explored.fill(1);
  w.players[0].age = 0;
  check('à l’Âge Sombre, pas de mur', R.plan(0, cases).murs === 0 && !w.canPlace(0, 'mur', M, M) && !w.canPlace(0, 'portail', M, M));
  w.players[0].age = 1;
  w.players[0].resources = { food: 0, wood: 20, gold: 0 };
  const { poses, manque } = R.poser(0, cases);
  check('le bois ne suffit pas : on pose ce qu’il paie, dans l’ordre, et l’on sait ce qui manque',
    poses.length === 3 && manque === 4 && w.players[0].resources.wood === 2, `${poses.length} posés, ${manque} en attente`);
  p = R.plan(0, cases);
  check('retracer par-dessus ne fait payer que ce qui manque', p.murs === 4 && p.cases.filter((k) => k.etat === 'deja').length === 3);
}

// ---------------------------------------------------------------------------
console.log('\n--- Les bâtisseurs suivent la ligne ---');
{
  const w = plaine();
  const cases = ligne(M, M + 11, M);
  const v = [w.spawnUnit(0, 'villager', milieu(M), milieu(M + 3)), w.spawnUnit(0, 'villager', milieu(M + 1), milieu(M + 3))];
  const soldat = w.spawnUnit(0, 'militia', milieu(M + 6), milieu(M));
  const avant = w.players[0].stats.built;
  const { poses } = w.remparts.poser(0, cases, [], v);
  check('douze chantiers ouverts, un tracé que l’on traverse encore',
    poses.length === 12 && cases.every((k) => !w.map.isBlocked(k.tx, k.ty)) && !w.canPlace(0, 'house', M + 5, M));
  w.drainEvents();
  let annonces = 0;
  const t = avance(w, 120, () => { annonces += w.drainEvents().filter((e) => e.type === 'built').length; return poses.every((b) => b.complete); });
  annonces += w.drainEvents().filter((e) => e.type === 'built').length;
  check('deux villageois le bâtissent d’affilée', poses.every((b) => b.complete), `${t.toFixed(0)} s`);
  check('bâti, il ferme la route', cases.every((k) => w.map.isBlocked(k.tx, k.ty)));
  check('la ligne s’annonce une fois, pas douze', annonces === 1, `${annonces} annonce(s)`);
  check('douze morceaux ne comptent pas pour douze bâtiments', w.players[0].stats.built === avant);
  const libre = !w.map.isBlocked(Math.floor(soldat.x / TILE), Math.floor(soldat.y / TILE));
  check('un soldat au milieu du tracé s’est écarté d’un pas', libre && Math.hypot(soldat.x - milieu(M + 6), soldat.y - milieu(M)) < TILE * 1.6);
  avance(w, 1);
  check('les deux villageois ont fini, personne n’est pris', v.every((u) => u.state === STATE.IDLE && !w.map.isBlocked(Math.floor(u.x / TILE), Math.floor(u.y / TILE))));

  // Un morceau abîmé : on le répare, puis son voisin.
  poses[4].hp = 200; poses[6].hp = 300;
  v[0].buildAt(poses[4]);
  avance(w, 90, () => poses[4].hp >= poses[4].maxHp && poses[6].hp >= poses[6].maxHp);
  check('un morceau réparé, le villageois passe au voisin abîmé', poses[4].hp === poses[4].maxHp && poses[6].hp === poses[6].maxHp);

  // Un renfort arrive en cours de route : il continue la ligne sans autre ordre.
  const suite = w.remparts.poser(0, ligne(M, M + 5, M + 8));
  v[1].buildAt(suite.poses[0]);
  avance(w, 90, () => suite.poses.every((b) => b.complete));
  check('envoyé sur un seul morceau, il finit la ligne', suite.poses.every((b) => b.complete));

  // Annuler la ligne rend le bois.
  const bois = w.players[0].resources.wood;
  const pose = w.remparts.poser(0, ligne(M, M + 9, M + 12));
  const n = w.remparts.annulerLigne(pose.poses[3]);
  check('annuler un morceau annule la ligne pas commencée et rend tout', n === 10 && w.players[0].resources.wood === bois && w.buildings.filter((b) => !b.complete).length === 0);
}

// ---------------------------------------------------------------------------
console.log('\n--- Le portail ---');
{
  const w = plaine();
  const R = w.remparts;
  const enceinte = anneau(M, M, 13);
  debout(w, 0, enceinte);
  const dedans = w.spawnUnit(0, 'militia', milieu(M + 6), milieu(M + 6));
  dedans.moveTo(milieu(M + 6), milieu(M - 5));
  avance(w, 25);
  check('sans portail, on ne sort pas', dedans.y > (M + 1) * TILE);
  const bois = w.players[0].resources.wood;
  const site = w.placeBuilding(0, 'portail', M + 6, M, []);
  check('un portail se pose sur un mur debout, à la place du morceau', !!site && site.type === 'portail' && R.en(M + 6, M) === site && R.portails === 1 && w.players[0].resources.wood === bois - 40);
  check('il s’oriente seul, dans l’axe du mur', site.axe === 2);
  check('pendant les travaux, l’ennemi ne passe pas', w.map.isBlocked(M + 6, M) && R.carteDe(1).isBlocked(M + 6, M) && !R.carteDe(0).isBlocked(M + 6, M));
  const v = w.spawnUnit(0, 'villager', milieu(M + 6), milieu(M + 2));
  v.buildAt(site);
  avance(w, 40, () => site.complete);
  check('un villageois le bâtit', site.complete);
  v.moveTo(milieu(M + 3), milieu(M + 9));
  check('pas de portail contre un autre portail, ni dans un angle', !w.canPlace(0, 'portail', M + 7, M) && !w.canPlace(0, 'portail', M, M));
  const lateral = w.placeBuilding(0, 'portail', M, M + 6, []);
  check('sur un mur nord-sud, il se tourne', !!lateral && lateral.axe === 0);
  w.cancelConstruction(lateral);
  debout(w, 0, [c(M, M + 6)]);

  dedans.moveTo(milieu(M + 6), milieu(M - 5));
  check('fermé quand personne n’approche', !portailOuvert(w, site) || dedans.y < (M + 3) * TILE);
  let vuOuvert = false;
  const t = avance(w, 30, () => { vuOuvert = vuOuvert || portailOuvert(w, site); return dedans.y < (M - 3) * TILE; });
  check('avec un portail, les siens sortent', dedans.y < (M - 3) * TILE, `${t.toFixed(0)} s`);
  check('il s’ouvre à leur passage, et se referme derrière', vuOuvert && (avance(w, 6), true) && !portailOuvert(w, site));

  const espion = w.spawnUnit(1, 'scout', milieu(M + 6), milieu(M - 6));
  espion.setStance('passive');
  espion.moveTo(milieu(M + 6), milieu(M + 6));
  let entre = false;
  avance(w, 25, () => { entre = entre || espion.y > (M + 0.5) * TILE; return entre; });
  check('l’ennemi, lui, reste dehors', !entre);
  check('devant lui, le portail est fermé', !portailOuvert(w, site));
  w.killEntity(espion, null, true);

  check('verrouillé, il arrête aussi les siens', R.verrouiller(site, true) && R.carteDe(0).isBlocked(M + 6, M));
  dedans.moveTo(milieu(M + 6), milieu(M + 6));
  avance(w, 20);
  check('… personne ne rentre', dedans.y < M * TILE);
  check('le verrou est un ordre qui se transmet', executer(w, { place: 0, type: 'verrou', batiment: site.id, ferme: false }).ok && !site.verrouille
    && !executer(w, { place: 1, type: 'verrou', batiment: site.id, ferme: true }).ok);
  avance(w, 1);
  dedans.moveTo(milieu(M + 6), milieu(M + 6));
  avance(w, 25, () => dedans.y > (M + 4) * TILE);
  check('rouvert, on rentre', dedans.y > (M + 4) * TILE);
}
{
  const w = plaine();
  // En terrain libre : le portail vient avec ses deux montants.
  const site = w.placeBuilding(0, 'portail', M, M, []);
  check('seul en plein champ, il vient avec deux montants', !!site && site.axe === 2 && w.remparts.nombre === 3 && w.remparts.en(M - 1, M).type === 'mur' && w.remparts.en(M + 1, M).type === 'mur');
  // Dans la ligne qu'on trace, tournée en biais.
  const biais = Array.from({ length: 9 }, (_, i) => c(M + i, M + 10 + i));
  const { poses } = w.remparts.poser(0, biais, [biais[4]]);
  check('dans une ligne en diagonale, il suit la diagonale', poses.length === 9 && poses.find((b) => b.def.portail).axe === 3);
  const { poses: avec } = w.remparts.poser(0, ligne(M, M + 8, M + 30), [c(M + 4, M + 30)]);
  check('tracé avec la ligne, il compte pour son prix à lui', avec.filter((b) => b.type === 'mur').length === 8 && avec.filter((b) => b.type === 'portail').length === 1);
}

// Quarante soldats par une seule porte.
{
  const w = plaine();
  debout(w, 0, ligne(M - 12, M + 24, M), [c(M + 6, M)]);
  // (Une ligne longue : le détour existe, il est plus long que l'attente.)
  const troupe = [];
  for (let i = 0; i < 40; i++) troupe.push(w.spawnUnit(0, i % 4 ? 'militia' : 'knight', milieu(M + 2 + (i % 8)), milieu(M + 4 + Math.floor(i / 8))));
  const retour = [];
  for (let i = 0; i < 8; i++) retour.push(w.spawnUnit(0, 'villager', milieu(M + 3 + i), milieu(M - 5)));
  w.formationMove(troupe, milieu(M + 6), milieu(M - 12));
  w.formationMove(retour, milieu(M + 6), milieu(M + 12));
  const t = avance(w, 90, () => troupe.every((u) => u.y < M * TILE) && retour.every((u) => u.y > (M + 1) * TILE));
  check('quarante soldats sortent pendant que huit villageois rentrent, par la même porte',
    troupe.every((u) => u.y < M * TILE) && retour.every((u) => u.y > (M + 1) * TILE), `${t.toFixed(0)} s, ${troupe.filter((u) => u.y >= M * TILE).length} encore dedans`);
}

// ---------------------------------------------------------------------------
console.log('\n--- Les raccords, et la tour dans la ligne ---');
{
  const w = plaine();
  const R = w.remparts;
  const bits = (...dirs) => dirs.reduce((s, d) => s | (1 << d), 0);
  debout(w, 0, [...ligne(M, M + 4, M), c(M + 4, M + 1), c(M + 5, M + 2)]);
  check('au milieu d’un mur droit : ses deux voisins', R.raccords(M + 2, M, 0) === bits(2, 6));
  check('au bout : un seul', R.raccords(M, M, 0) === bits(2));
  check('dans l’angle : ouest et sud, sans travers', R.raccords(M + 4, M, 0) === bits(4, 6));
  check('après l’angle, la diagonale se relie', R.raccords(M + 4, M + 1, 0) === bits(0, 3) && R.raccords(M + 5, M + 2, 0) === bits(7));
  check('l’équipe d’en face ne s’y raccorde pas', R.raccords(M + 2, M, 1) === 0);
  check('huit directions, dans l’ordre des aiguilles', DIRS.length === 8 && DIRS[2][0] === 1 && DIRS[4][1] === 1);

  // La tour prend la place de morceaux de mur, sans ouvrir de passage, et garde ses règles.
  const mur = R.en(M + 1, M);
  check('une tour peut se poser sur ses propres murs', w.canPlace(0, 'tower', M + 1, M));
  const tour = w.placeBuilding(0, 'tower', M + 1, M, []);
  check('… elle en prend la place', !!tour && mur.dead && R.en(M + 1, M) === null && R.en(M + 2, M) === null);
  check('… sans ouvrir de brèche pendant les travaux', w.map.isBlocked(M + 1, M) && w.map.isBlocked(M + 2, M));
  check('le mur se raccorde à la tour', R.raccords(M + 3, M, 0) === bits(2, 6) && R.raccords(M, M, 0) === bits(2));
  check('la tour garde son prix, ses points de vie et son âge', tour.def.cost.wood === 100 && tour.def.cost.gold === 25 && tour.def.hp === 700 && tour.def.age === 1 && tour.def.range === 7);
  check('l’ennemi, lui, ne bâtit pas sur ces murs', !w.canPlace(1, 'tower', M + 3, M, true));
  check('une maison ne s’insère pas dans un mur', !w.canPlace(0, 'house', M + 3, M));
}

// ---------------------------------------------------------------------------
console.log('\n--- L’assaillant devant un mur ---');
{
  // Contourner quand c'est possible.
  const w = plaine();
  debout(w, 1, ligne(M, M + 10, M));
  const maison = w.spawnBuilding(1, 'house', M + 5, M + 4, true);
  const u = w.spawnUnit(0, 'militia', milieu(M + 5), milieu(M - 4));
  u.attackEntity(maison);
  avance(w, 40, () => maison.hp < maison.maxHp);
  check('un mur ouvert sur les côtés se contourne', maison.hp < maison.maxHp && [...w.remparts.pieces.values()].every((m) => m.hp === m.maxHp));
}
for (const [nom, troupes] of [['des miliciens', { militia: 8 }], ['des béliers', { ram: 2, militia: 3 }], ['des archers', { archer: 8 }], ['des sapeurs', { sapeur: 5 }]]) {
  const w = plaine();
  debout(w, 1, anneau(M, M, 13), [c(M + 6, M)]);
  const maison = w.spawnBuilding(1, 'house', M + 6, M + 6, true);
  const groupe = Object.entries(troupes).flatMap(([type, n]) => Array.from({ length: n }, (_, i) => w.spawnUnit(0, type, milieu(M + 3 + i), milieu(M - 6))));
  for (const u of groupe) u.attackEntity(maison);
  const t = avance(w, 400, () => maison.dead);
  const tombes = 48 - w.remparts.nombre;
  check(`${nom} percent l’enceinte et reviennent à leur cible`, maison.dead && tombes >= 1 && tombes <= 4, `${t.toFixed(0)} s, ${tombes} morceau(x) abattu(s)`);
}
{
  // Une marche offensive derrière le mur : on perce, puis on finit la marche.
  const w = plaine();
  debout(w, 1, anneau(M, M, 13));
  const groupe = Array.from({ length: 6 }, (_, i) => w.spawnUnit(0, 'militia', milieu(M + 3 + i), milieu(M - 6)));
  w.formationMove(groupe, milieu(M + 6), milieu(M + 6), true);
  avance(w, 200, () => groupe.every((u) => u.y > (M + 3) * TILE));
  check('« attaquer ici » derrière un mur : la troupe perce et arrive', groupe.every((u) => u.y > (M + 3) * TILE), `${48 - w.remparts.nombre} morceau(x)`);
  // Un simple ordre de marche, lui, n'abat rien.
  const w2 = plaine();
  debout(w2, 1, anneau(M, M, 13));
  const g2 = Array.from({ length: 4 }, (_, i) => w2.spawnUnit(0, 'militia', milieu(M + 3 + i), milieu(M - 6)));
  w2.formationMove(g2, milieu(M + 6), milieu(M + 6), false);
  avance(w2, 40);
  check('un simple ordre de marche n’attaque pas les murs', [...w2.remparts.pieces.values()].every((m) => m.hp === m.maxHp));
}
{
  // D'eux-mêmes, soldats et tours ne tirent pas sur les murs ; sur ordre, si.
  const w = plaine();
  const [mur] = debout(w, 1, ligne(M, M + 4, M));
  const u = w.spawnUnit(0, 'archer', milieu(M + 2), milieu(M - 3));
  w.spawnBuilding(0, 'tower', M + 1, M - 7, true);
  avance(w, 12);
  check('personne ne s’en prend à un mur de sa propre initiative', [...w.remparts.pieces.values()].every((m) => m.hp === m.maxHp) && u.state === STATE.IDLE);
  w.commandUnits([u], mur.x, mur.y);
  avance(w, 12);
  check('sur ordre, si', mur.hp < mur.maxHp);
  const avant = [...w.remparts.pieces.values()].map((m) => m.hp);
  const cata = w.spawnUnit(0, 'catapult', milieu(M + 3), milieu(M - 6));
  cata.attackEntity(w.remparts.en(M + 3, M));
  avance(w, 14);
  const touches = [...w.remparts.pieces.values()].filter((m, i) => m.hp < avant[i]).length;
  check('le boulet d’une catapulte entame le mur', touches >= 1, `${touches} morceau(x) touché(s)`);
}
{
  // Un soldat au repos derrière SON mur ne s'épuise pas à rejoindre l'ennemi qui passe dehors.
  const w = plaine();
  debout(w, 0, anneau(M, M, 13));
  const garde = w.spawnUnit(0, 'militia', milieu(M + 6), milieu(M + 3));
  const passant = w.spawnUnit(1, 'villager', milieu(M + 6), milieu(M - 1));
  avance(w, 20);
  check('un garde ne reste pas collé à son propre mur', garde.y > (M + 2) * TILE && !passant.dead, `à ${((garde.y / TILE) - M).toFixed(1)} cases`);
}

// ---------------------------------------------------------------------------
console.log('\n--- Le village fermé ---');
{
  const w = plaine();
  const tc = w.buildings.find((b) => b.type === 'towncenter' && b.playerIndex === 0);
  const x0 = Math.max(1, tc.tx - 6), y0 = Math.max(1, tc.ty - 6);
  const enceinte = anneau(x0, y0, 15);
  const v = [0, 1, 2].map((i) => w.spawnUnit(0, 'villager', tc.x + (i - 1) * TILE, tc.y + TILE * 3));
  const { poses } = w.remparts.poser(0, enceinte, [], v);
  w.drainEvents();
  const avis = [];
  avance(w, 400, () => { avis.push(...w.drainEvents().filter((e) => e.type === 'notice')); return poses.every((b) => b.complete || b.dead); });
  avance(w, 1);
  avis.push(...w.drainEvents().filter((e) => e.type === 'notice'));
  check('une enceinte complète se bâtit', poses.every((b) => b.complete), `${poses.length} morceaux`);
  check('le village est reconnu fermé', w.remparts.villageFerme(0));
  check('le joueur en est prévenu, une fois', avis.length === 1 && /portail/i.test(avis[0].text), avis.map((e) => e.text).join(' | '));
  check('ses bâtisseurs sont restés du bon côté', v.every((u) => u.x > x0 * TILE && u.x < (x0 + 15) * TILE && u.y > y0 * TILE && u.y < (y0 + 15) * TILE));
  // Une ressource dehors : on y va, on n'y arrive pas, on ne se bloque pas — et le portail règle tout.
  w.map.addResource(x0 + 7, y0 + 20, 'wood', null);
  v[0].gatherAt(x0 + 7, y0 + 20);
  avance(w, 20);
  check('un ouvrier envoyé dehors ne s’acharne pas contre le mur', v[0].state === STATE.IDLE || v[0].state === STATE.GATHER);
  const porte = w.placeBuilding(0, 'portail', x0 + 7, y0 + 14, v);
  avance(w, 60, () => porte.complete);
  check('un portail, et le village n’est plus fermé', porte.complete && !w.remparts.villageFerme(0));
  for (const r of w.map.resources.values()) r.inaccessible = false;
  v[0].gatherAt(x0 + 7, y0 + 20);
  avance(w, 60, () => v[0].carry.amount > 3);
  check('… l’ouvrier sort travailler', v[0].carry.amount > 3);
  avance(w, 90, () => v[0].y < (y0 + 13) * TILE);
  check('… et rentre livrer', v[0].y < (y0 + 13) * TILE);
}
{
  const w = plaine();
  const enCause = debout(w, 0, anneau(M, M, 5));
  check('un mur ne compte pas parmi les bâtiments qui évitent la défaite', !estMilitaire(BUILDING_TYPES.mur) && !estMilitaire(BUILDING_TYPES.portail));
  for (const e of w.entities.slice()) if (e.playerIndex === 0 && !e.def.rempart) w.killEntity(e, null, true);
  avance(w, 2);
  check('… un camp réduit à ses murs a perdu', !!w.gameOver && w.gameOver.winner === 1 && enCause.length === 16);
}
{
  // Raser et détruire : la case se rouvre.
  const w = plaine();
  const poses = debout(w, 0, ligne(M, M + 4, M), [c(M + 2, M)]);
  w.raserBatiment(poses[0]);
  w.raserBatiment(poses.find((b) => b.def.portail));
  check('rasés, un mur et un portail rendent leur case', !w.map.isBlocked(M, M) && w.map.blocked[w.map.idx(M + 2, M)] === 0 && w.remparts.portails === 0);
}

// ---------------------------------------------------------------------------
console.log('\n--- Alliés, ordres, sauvegarde ---');
{
  const w = plaine({ mode: 'deux', places: ['local', 'distant', 'distant', 'distant'] });
  const allie = w.players.findIndex((p, i) => i !== 0 && w.allies(0, i));
  const autre = w.players.findIndex((p, i) => !w.allies(0, i));
  if (allie >= 0) {
    debout(w, 0, ligne(M, M + 8, M), [c(M + 4, M)]);
    check('la porte s’ouvre aussi à l’allié, pas à l’autre équipe', !w.remparts.carteDe(allie).isBlocked(M + 4, M) && w.remparts.carteDe(autre).isBlocked(M + 4, M));
  } else check('format par équipes trouvé', false);
}
{
  const w = plaine();
  const v = w.spawnUnit(0, 'villager', milieu(M), milieu(M + 3));
  const ordre = { place: 0, type: 'rempart', cases: ligne(M, M + 9, M).map((k) => [k.tx, k.ty]), portails: [[M + 5, M]], unites: [v.id] };
  check('une ligne se transmet comme un ordre', executer(w, ordre).ok && w.remparts.nombre === 10 && w.remparts.portails === 1 && v.state === STATE.BUILD);
  check('un ordre illisible est refusé', !executer(w, { place: 0, type: 'rempart', cases: [['a', 2]] }).ok && !executer(w, { place: 0, type: 'rempart' }).ok);
  debout(w, 1, anneau(M, M + 14, 13), [c(M + 6, M + 14)]);
  const maison = w.spawnBuilding(1, 'house', M + 6, M + 20, true);
  for (let i = 0; i < 5; i++) w.spawnUnit(0, 'militia', milieu(M + 4 + i), milieu(M + 10)).attackEntity(maison);
  avance(w, 14);
  w.remparts.verrouiller([...w.remparts.pieces.values()].find((b) => b.def.portail && b.playerIndex === 1), true);
  const donnees = JSON.parse(JSON.stringify(serializeWorld(w)));
  const r = restoreWorld(donnees);
  const etat = (m) => [...m.remparts.pieces.values()].map((b) => `${b.type}${b.tx},${b.ty}:${b.fonde}${b.axe}${b.verrouille}${b.hp.toFixed(2)}`).sort().join(' ');
  check('sauvée en plein chantier, la partie retrouve ses murs, l’axe et le verrou des portails', etat(r) === etat(w));
  check('… et les mêmes cases fermées', w.map.blocked.every((b, i) => (b & ~3) === (r.map.blocked[i] & ~3)));
  avance(w, 40); avance(r, 40);
  check('… et se poursuit à l’identique, brèche comprise', etat(r) === etat(w)
    && w.units.every((u, i) => Math.abs(u.x - r.units[i].x) < 1e-6 && Math.abs(u.y - r.units[i].y) < 1e-6 && u.state === r.units[i].state));
}
{
  // Une partie d'avant les murs : rien n'y manque.
  const w = new World({ seed: 7, mapSize: 'small', difficulty: 'normal' });
  avance(w, 30);
  const vieux = JSON.parse(JSON.stringify(serializeWorld(w)));
  check('une partie sans mur se sauvegarde comme avant', !JSON.stringify(vieux).includes('fonde') && !JSON.stringify(vieux).includes('breche'));
  const r = restoreWorld(vieux);
  avance(r, 5);
  r.players[0].age = 1;
  check('… et l’on peut y bâtir un rempart après la reprise', r.remparts.nombre === 0 && r.canPlace(0, 'mur', ...(() => {
    const tc = r.buildings.find((b) => b.type === 'towncenter' && b.playerIndex === 0);
    for (let k = 0; k < 12; k++) if (r.canPlace(0, 'mur', tc.tx - 3 + k, tc.ty + 5)) return [tc.tx - 3 + k, tc.ty + 5];
    return [0, 0];
  })()));
}

// ---------------------------------------------------------------------------
console.log('\n--- Le tracé au doigt ---');
{
  // Un écran d'un pixel par pixel monde, posé sur l'arène : le doigt parle en cases.
  const w = plaine();
  const jeu = {
    world: w, avis: 0, vibrate() {}, ui: { hauteurDuBas: () => 100 }, traceChange() { this.avis++; },
    camera: { viewWidth: 800, viewHeight: 700, x: M * TILE, y: M * TILE, screenToWorld(x, y) { return { x: this.x + x, y: this.y + y }; }, panByScreen(dx, dy) { this.x -= dx; this.y -= dy; } },
  };
  const ecran = (t, decalage = 16) => t * TILE + decalage;
  const glisser = (t, pts) => { t.commencer(ecran(pts[0][0]), ecran(pts[0][1])); for (let i = 1; i < pts.length; i++) for (let k = 1; k <= 20; k++) t.suivre(ecran(pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * k / 20), ecran(pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * k / 20)); t.finir(); };
  const t = new TraceRempart(jeu);
  check('un tracé neuf est vide, et ne coûte rien', t.vide && t.bilan().total === 0);
  glisser(t, [[2, 4], [10, 4], [10, 9]]);
  check('le doigt glisse : une ligne et son coude, case à case', texte(t.cases()) === texte([...ligne(M + 2, M + 10, M + 4), ...[5, 6, 7, 8, 9].map((y) => c(M + 10, M + y))]), texte(t.cases()));
  check('… au prix de ses morceaux', t.bilan().total === 14 && t.bilan().cout.wood === 14 * BUILDING_TYPES.mur.cost.wood);
  check('un toucher sur la ligne y met un portail', t.toucher(ecran(5), ecran(4)) === 'portail' && t.plan.portails === 1 && t.plan.murs === 13);
  check('… pas au coude, où rien ne le porterait', t.toucher(ecran(10), ecran(4)) === 'impossible' && t.plan.portails === 1);
  check('… un second toucher l’enlève', t.toucher(ecran(5), ecran(4)) === 'retire' && t.plan.portails === 0);
  t.defaire();
  check('« Défaire » rend le portail, puis enlève le dernier geste', t.plan.portails === 1 && (t.defaire(), t.plan.portails === 0) && t.bilan().total === 14);
  check('un toucher plus loin prolonge la ligne jusque-là', t.toucher(ecran(10), ecran(12)) === 'ligne' && t.bilan().total === 17);
  t.commencer(ecran(1), ecran(1)); t.suivre(ecran(4), ecran(1)); t.lacher();
  check('un second doigt se pose : ce geste-là ne trace rien', t.bilan().total === 17);
  // Le mur s'arrête à une case d'un autre : il le rejoint.
  const v = new TraceRempart(jeu);
  debout(w, 0, ligne(M + 2, M + 6, M + 15));
  glisser(v, [[8, 15], [13, 15]]);
  check('une ligne qui s’arrête à une case d’un mur le rejoint', texte(v.cases()) === texte(ligne(M + 7, M + 13, M + 15)), texte(v.cases()));
  w.players[0].resources.wood = 3 * BUILDING_TYPES.mur.cost.wood;
  check('les ressources n’en paient que trois : le bilan le dit', v.bilan().payes === 3 && v.cheres().size === 4);
  const x = jeu.camera.x;
  v.commencer(400, 300); v.suivre(790, 300); for (let i = 0; i < 10; i++) v.animer(0.05);
  check('le doigt au bord de l’écran fait avancer la vue, et la ligne avec', jeu.camera.x > x + 50 && v.plan.cases.length > 20, `${Math.round(jeu.camera.x - x)} px, ${v.plan.cases.length} cases`);
}

// ---------------------------------------------------------------------------
console.log('\n--- Ce qu’on en montre ---');
{
  const w = plaine(), forme = (b) => formeDe(w.remparts, b, (x, y) => w.remparts.tenant(x, y, w.remparts.equipeDe(0))), en = (x, y) => w.remparts.en(M + x, M + y);
  debout(w, 0, [...ligne(M + 2, M + 8, M + 4), c(M + 9, M + 5), c(M + 10, M + 6), c(M + 10, M + 7), c(M + 10, M + 8), c(M + 2, M + 5), c(M + 2, M + 6)], [c(M + 5, M + 4)]);
  check('un tronçon droit est une bande sans nœud', ['3,4', '7,4'].every((k) => { const [x, y] = k.split(',').map(Number), f = forme(en(x, y)); return k === '3,4' ? f.bande === 'eo' || f.noeud : f.noeud === null && f.bande === 'eo'; }));
  check('au bord d’un portail, une tour de porte', forme(en(4, 4)).noeud === 'tourPorte' && forme(en(6, 4)).noeud === 'tourPorte');
  check('… dont le bras vers le portail est laissé au portail', !(forme(en(4, 4)).bits & 4) && !(forme(en(6, 4)).bits & 64));
  check('un coude ouvert porte un bastion, un angle droit et un bout une tourelle', forme(en(8, 4)).noeud === 'joint' && forme(en(2, 4)).noeud === 'tourelle' && forme(en(10, 8)).noeud === 'tourelle');
  check('une diagonale est une bande elle aussi', forme(en(9, 5)).bande === 'd1' && forme(en(10, 7)).bande === 'ns');
  const tour = w.spawnBuilding(0, 'tower', M + 3, M + 8, true), seule = w.spawnBuilding(0, 'tower', M + 14, M + 12, true);
  check('une tour seule garde sa cour', !tourEnLigne(w, tour) && !tourEnLigne(w, seule));
  debout(w, 0, [c(M + 2, M + 7)]);
  check('… et devient un bastion dès qu’un mur la touche', tourEnLigne(w, tour) && !tourEnLigne(w, seule));
  const site = w.spawnBuilding(0, 'mur', M + 12, M + 2, false);
  check('un morceau dit où il en est : tracé, assises, presque fini, achevé, abîmé', etatDe(site) === -1 && (site.fonde = true, etatDe(site) === 2) && etatDe(en(3, 4)) === 0 && (en(3, 4).hp = 10, etatDe(en(3, 4)) === 1));
  const plan = w.remparts.plan(0, ligne(M + 14, M + 18, M + 4), [c(M + 16, M + 4)]), pieces = piecesDuPlan(w.remparts, plan, w.players[0], 0, w.remparts.equipeDe(0));
  check('l’aperçu montre les mêmes pièces que le rempart bâti', pieces.length === 5 && pieces.map((p) => (p.def.portail ? 'P' : p.forme_.noeud || p.forme_.bande)).join() === 'tourelle,tourPorte,P,tourPorte,tourelle', pieces.map((p) => p.forme_.noeud || p.forme_.bande).join());
  // La planche de chaque peuple porte toutes les pièces que le dessin peut demander.
  const demandees = [];
  for (const o of ['eo', 'ns', 'd1', 'd2']) { VARIANTES.forEach((n, e) => { for (let v = 0; v < n; v++) demandees.push(`${o}${e}${v}`); }); for (let i = 0; i < 5; i++) demandees.push(`porte-${o}${i}`); }
  for (const n of ['joint', 'tourelle', 'tourPorte']) { for (let e = 0; e < 4; e++) demandees.push(n + e); for (const o of ['s', 'se', 'so']) demandees.push(`cache-${n}-${o}`); }
  demandees.push('tour', 'terre0', 'terre1', 'terre2', 'bout-s', 'bout-se', 'bout-so');
  for (const [peuple, cases] of Object.entries(PLANCHES)) check(`la planche « ${peuple} » a toutes ses pièces`, demandees.every((k) => cases[k]?.length === 6), demandees.filter((k) => !cases[k]).join());
}

// ---------------------------------------------------------------------------
console.log('\n--- Le rempart de l’ordinateur ---');
{
  const { cases, milieux } = contour(10, 20, 24, 31, 3), voisines = cases.every((k, i) => { const n = cases[(i + 1) % cases.length]; return Math.max(Math.abs(n.tx - k.tx), Math.abs(n.ty - k.ty)) === 1; });
  check('son enceinte est un tour fermé, sans case en double', voisines && new Set(cases.map((k) => `${k.tx},${k.ty}`)).size === cases.length && milieux.length === 4, `${cases.length} cases`);
  // Une vraie partie en Difficile, le joueur intouchable : l'enceinte se bâtit, porte comprise, et son village vit avec.
  const partie = (difficulty) => {
    const w = new World({ seed: 2, mapSize: 'small', difficulty }), tc = w.buildings.find((b) => b.playerIndex === 0 && b.type === 'towncenter');
    tc.maxHp = tc.hp = 1e9; return w;
  };
  const siens = (w) => w.buildings.filter((b) => !b.dead && b.playerIndex === 1 && b.def.rempart);
  let w = partie('hard');
  avance(w, 16 * 60, () => siens(w).length >= 12);
  const avant = siens(w).length;
  w = restoreWorld(JSON.parse(JSON.stringify(serializeWorld(w)))); w.buildings.find((b) => b.playerIndex === 0 && b.type === 'towncenter').hp = 1e9;
  check('à l’Âge des Châteaux, l’ordinateur en Difficile commence son rempart', avant >= 12 && w.players[1].age === 2, `${avant} morceaux à ${(w.time / 60).toFixed(1)} min`);
  const ia = w.ais.find((i) => i.index === 1);
  avance(w, 10 * 60, () => ia.rempart.fait && siens(w).every((b) => b.complete));
  const tour = siens(w), portes = tour.filter((b) => b.def.portail);
  check('… il le reprend après une sauvegarde, sur la même ligne, et le finit avec ses portes', ia.rempart.fait && portes.length >= 2 && tour.every((b) => b.complete && ia.rempart.cases.some((k) => k.tx === b.tx && k.ty === b.ty)), `${tour.length} morceaux, ${portes.length} portes, à ${(w.time / 60).toFixed(1)} min`);
  // (Du village d'en face jusqu'au pied du sien : le chemin est le même dans les deux sens.)
  const [centre, dehors] = [1, 0].map((n) => w.buildings.find((b) => b.playerIndex === n && b.type === 'towncenter'));
  const chemin = (n) => w.remparts.cheminsDe(n).find(dehors.tx - 1, dehors.ty - 1, centre.tx, centre.ty, { rect: { x0: centre.tx, y0: centre.ty, x1: centre.tx + centre.size - 1, y1: centre.ty + centre.size - 1 }, budget: 1e6 })?.at(-1);
  // (Un chemin sans issue s'arrête au plus près : il n'arrive que s'il touche le bâtiment.)
  const arrive = (n) => { const z = chemin(n); return !!z && z.tx >= centre.tx - 1 && z.tx <= centre.tx + centre.size && z.ty >= centre.ty - 1 && z.ty <= centre.ty + centre.size; };
  // (Ses bûcherons abattent les arbres où la ligne s'appuyait : il bouche leur place.)
  avance(w, 120); avance(w, 240, () => !arrive(0));
  check('… ses troupes passent par ses portes, celles du joueur non', arrive(1) && !arrive(0), `${w.units.filter((u) => !u.dead && u.playerIndex === 1 && !u.isVillager).length} soldats, ${ia.waveCount} vagues`);
  check('… et personne n’y est oisif', w.units.filter((u) => !u.dead && u.playerIndex === 1 && u.isVillager && u.state === STATE.IDLE).length <= 1);
  w = partie('normal'); avance(w, 16 * 60);
  check('en Normal, il n’en bâtit pas', siens(w).length === 0);
}

console.log(failures ? `\n❌ ${failures} test(s) en échec` : '\n✅ Les remparts tiennent');
process.exit(failures ? 1 : 0);
