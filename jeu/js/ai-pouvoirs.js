// ---------------------------------------------------------------------------
// L'ordinateur et le pouvoir de son peuple (js/pouvoirs.js).
//
// `userDuPouvoir` regarde le combat et lance ce qui y sert : elle ne connaît que le monde et une place. L'ordinateur
// l'appelle à chaque réflexion, et le banc d'essai (outils/duels.mjs) aussi, pour des armées que personne ne mène.
// Le reste est affaire d'ordinateur : ses ouvriers aux puits d'étoiles, sa vague qui attend midi, sa troupe qui
// rentre par un portail quand la base est attaquée.
// ---------------------------------------------------------------------------

import { TILE } from './config.js';
import { STATE } from './entities.js';
import { POUVOIRS, POUSSIERE, TIRE_DE_LOIN, soleilA } from './pouvoirs.js';
import { dist, dist2 } from './utils.js';
import { carre } from './calcul.js';

/** Ses soldats qui se battent contre l'autre camp, à cet instant. */
const auCombat = (world, i) => world.units.filter((u) => u.playerIndex === i && !u.dead && !u.isAnimal && !u.isVillager && !u.garrisonedIn && !u.def.naval
  && u.state === STATE.ATTACK && u.target && !u.target.dead && !u.target.isAnimal && !world.allies(u.target.playerIndex, i)
  && dist2(u.x, u.y, u.target.x, u.target.y) < carre(TILE * 9));

/** Les ennemis à cette distance d'un point : troupes à terre, et bâtiments qui tirent. */
function ennemisPres(world, i, x, y, rayon) {
  const r = { troupes: [], tireurs: 0, tours: 0 };
  world.grid.forEachNear(x, y, rayon + TILE, (e) => {
    if (e.dead || e.isAnimal || e.garrisonedIn || world.allies(e.playerIndex, i) || world.pouvoirs.cachee(e, i)) return;
    if (e.kind === 'building') { if (e.complete && e.arrowCount() > 0 && e.edgeDistanceTo(x, y) <= rayon) r.tours++; return; }
    if (e.def.naval || dist2(e.x, e.y, x, y) > rayon * rayon) return;
    r.troupes.push(e);
    if (TIRE_DE_LOIN.has(e.type)) r.tireurs++;
  });
  return r;
}

/** Le meilleur endroit parmi ceux où il y a des ennemis à toucher : { x, y, compte }, ou null. */
function amasDEnnemis(world, i, combattants, rayon) {
  const vus = new Map();
  for (const u of combattants) ennemisPres(world, i, u.x, u.y, TILE * 6).troupes.forEach((e) => vus.set(e.id, e));
  let mieux = null;
  const liste = [...vus.values()].sort((a, b) => a.id - b.id);
  for (const c of liste) {
    let n = 0, x = 0, y = 0;
    for (const e of liste) if (dist2(e.x, e.y, c.x, c.y) <= rayon * rayon) { n++; x += e.x; y += e.y; }
    if (!mieux || n > mieux.compte) mieux = { x: x / n, y: y / n, compte: n };
  }
  return mieux;
}

/** Lance ce qui sert au combat en cours, s'il y en a un. Rend le geste lancé, ou null. */
export function userDuPouvoir(world, i) {
  const p = world.pouvoirs, c = p.camp(i);
  if (!c || c.genre === 'zenith') return null;
  if (c.genre === 'etoiles' ? c.poussiere < Math.min(POUVOIRS.etoiles.pluie.cout, POUVOIRS.etoiles.dome.cout) : !p.pret(i, c.genre)) return null;
  const miens = auCombat(world, i);
  if (miens.length < 3) return null;
  if (c.genre === 'rage') return miens.length >= 5 && p.lancer(i, 'rage') ? 'rage' : null;
  if (c.genre === 'maree') {
    // Là où l'ennemi est le plus nombreux — ou sous les tours que l'on assiège.
    const amas = amasDEnnemis(world, i, miens, POUVOIRS.maree.rayon * TILE);
    if (amas && amas.compte >= 4 && p.lancer(i, 'maree', amas.x, amas.y)) return 'maree';
    const sousLesTours = miens.find((u) => ennemisPres(world, i, u.x, u.y, POUVOIRS.maree.rayon * TILE).tours > 0);
    return sousLesTours && miens.length >= 5 && p.lancer(i, 'maree', sousLesTours.x, sousLesTours.y) ? 'maree' : null;
  }
  if (c.genre === 'gel') {
    // Là où l'ennemi est le plus nombreux, qu'on l'attaque ou qu'il soit chez soi : il y encaisse davantage. (Pour passer l'eau : js/ai-glace.js.)
    const amas = amasDEnnemis(world, i, miens, POUVOIRS.gel.rayon * TILE);
    return amas && amas.compte >= 4 && p.lancer(i, 'gel', amas.x, amas.y) ? 'gel' : null;
  }
  if (c.genre === 'levee') {
    // Au contact, là où l'ennemi est le plus nombreux.
    const amas = amasDEnnemis(world, i, miens, POUVOIRS.levee.rayon * TILE);
    return amas && amas.compte >= 3 && p.lancer(i, 'levee', amas.x, amas.y) ? 'levee' : null;
  }
  if (c.genre === 'petales' || c.genre === 'jungle') {
    // Sur le gros de sa troupe au contact : surtout si on lui tire dessus, sinon pour ce qu'y valent les coups de sabre — ou pour que l'ennemi l'y perde de vue.
    const loin = carre(POUVOIRS[c.genre].rayon * TILE);
    let mieux = null, n = 0;
    for (const u of miens) { const autour = miens.filter((v) => dist2(u.x, u.y, v.x, v.y) <= loin).length; if (autour > n) { n = autour; mieux = u; } }
    const menace = ennemisPres(world, i, mieux.x, mieux.y, TILE * 9), tirs = menace.tireurs + menace.tours * 2;
    return n >= (tirs >= 2 ? 3 : 5) && p.lancer(i, c.genre, mieux.x, mieux.y) ? c.genre : null;
  }
  // Les Astréens : un dôme quand les traits pleuvent sur leur troupe, sinon une pluie sur le gros de l'ennemi.
  const E = POUVOIRS.etoiles;
  if (c.poussiere >= E.dome.cout && !world.pouvoirs.zones.some((z) => z.genre === 'dome' && z.camp === i)) {
    let mieux = null, n = 0;
    for (const u of miens) {
      const autour = miens.filter((v) => dist2(u.x, u.y, v.x, v.y) <= carre(E.dome.rayon * TILE)).length;
      if (autour > n) { n = autour; mieux = u; }
    }
    const menace = mieux && n >= 5 ? ennemisPres(world, i, mieux.x, mieux.y, TILE * 9) : null;
    if (menace && menace.tireurs + menace.tours * 2 >= Math.max(4, menace.troupes.length * 0.5) && p.lancer(i, 'dome', mieux.x, mieux.y)) return 'dome';
  }
  if (c.poussiere < E.pluie.cout) return null;
  const amas = amasDEnnemis(world, i, miens, E.pluie.rayon * TILE);
  return amas && amas.compte >= (c.poussiere >= E.reserve * 0.95 ? 3 : 4) && p.lancer(i, 'pluie', amas.x, amas.y) ? 'pluie' : null;
}

/** Combien de ses ouvriers l'ordinateur envoie aux puits. */
function voulusAuxPuits(ia) {
  const c = ia.world.pouvoirs.camp(ia.index);
  if (!c || c.genre !== 'etoiles' || ia.world.time < ia.defendUntil) return 0;
  if (c.poussiere >= POUVOIRS.etoiles.reserve) return 0;
  return ia.villagers.length < 6 ? 0 : ia.villagers.length < 10 ? 2 : 3;
}

/** Ses ouvriers aux puits d'étoiles : quelques-uns, au puits le plus proche que l'ennemi ne tient pas. */
export function tenirLesPuits(ia) {
  const world = ia.world;
  if (!world.pouvoirs.puise(ia.index)) return;
  const la = ia.villagers.filter((v) => ia.jobOf(v) === POUSSIERE), voulus = voulusAuxPuits(ia);
  if (la.length > voulus) {
    // (Ils ne rentrent que si la réserve est pleine ou la base attaquée ; mostNeeded leur redonne un métier.)
    for (const v of la.slice(voulus)) v.stop();
    return;
  }
  if (la.length === voulus || !ia.townCenter) return;
  const tc = ia.townCenter;
  const puits = world.pouvoirs.puits.filter((p) => ia.niveauZone(p.x, p.y) === 0 && ennemisPres(world, ia.index, p.x, p.y, TILE * 6).troupes.length === 0)
    .sort((a, b) => dist2(a.x, a.y, tc.x, tc.y) - dist2(b.x, b.y, tc.x, tc.y))[0];
  if (!puits || dist(puits.x, puits.y, tc.x, tc.y) > TILE * 26) return;
  const libres = ia.villagers.filter((v) => !v.garrisonedIn && v.fleeUntil <= world.time && v.carry.amount < 3 && ['food', 'wood', 'gold', null].includes(ia.jobOf(v)))
    .sort((a, b) => dist2(a.x, a.y, puits.x, puits.y) - dist2(b.x, b.y, puits.x, puits.y));
  if (libres[0]) libres[0].gatherAt(puits.tx, puits.ty);   // (un par réflexion : ils ne quittent pas tous leur poste d'un coup)
}

/**
 * Les Solariens : cette vague arriverait-elle à la bonne heure ? Si midi est tout proche, elle l'attend ; sinon elle
 * part. (Attendre midi à chaque fois les faisait gagner trois Escarmouches sur quatre, et perdre en Express : c'était
 * l'heure de l'attaque qui jouait, pas le soleil.)
 */
const PATIENCE = 25;
export function heureDeLaVague(ia, vague, cible) {
  const c = ia.world.pouvoirs.camp(ia.index);
  if (!c || c.genre !== 'zenith' || !vague.length || !cible) return true;
  // (Une troupe déjà en campagne continue : l'attente la rappellerait au camp en plein combat.)
  const chez = ia.townCenter;
  if (!chez || vague.filter((u) => dist(u.x, u.y, chez.x, chez.y) < TILE * 13).length * 2 < vague.length) return true;
  const lent = Math.min(...vague.map((u) => u.def.speed)) * TILE;
  const arrivee = ia.world.time + dist(vague[0].x, vague[0].y, cible.x, cible.y) / lent;
  const s = soleilA(arrivee);
  return s.midi ? s.reste > 10 : s.avant < 8 || s.avant > PATIENCE;
}

/** La base attaquée, l'armée au loin : les Astréens la rappellent par un portail. */
export function rentrerParPortail(ia, menace) {
  const world = ia.world, p = world.pouvoirs, i = ia.index;
  if (!menace || !ia.townCenter || !p.pret(i, 'portail') || p.zones.some((z) => z.genre === 'portail' && z.camp === i)) return false;
  const loin = ia.army.filter((u) => p.franchit(u) && dist(u.x, u.y, ia.townCenter.x, ia.townCenter.y) > TILE * 20);
  if (loin.length < 5) return false;
  const chez = ia.posteAuCamp();
  return loin.some((u) => p.appeles(i, u.x, u.y).length >= 5 && p.lancer(i, 'portail', u.x, u.y, chez.x, chez.y));
}
