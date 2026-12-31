// ---------------------------------------------------------------------------
// La glace du Grand Gel (js/pouvoirs.js, les Boréens) : l'eau qui porte.
//
// Elle se déduit des gels en cours, du terrain et des bâtiments : rien à enregistrer d'elle. `relever` la refait, et tient
// les cartes d'accord — celle des troupes, où ses cases s'ouvrent, et celles des navires, où elles se ferment. Le terrain,
// lui, ne change pas : dessous, c'est toujours de l'eau. Ce que lit le rendu : `world.map.glace` (0, PRISE ou CRAQUE par
// case ; null quand il n'y en a pas) et `etatDuGel` (js/pouvoirs.js).
//
//   Elle prend   : les trajets qui la croisent se recalculent, les navires pris ne bougent plus — ils se défendent.
//   Elle craque  : les troupes sans ordre en cours regagnent la rive la plus proche ; aucune ne s'y engage si elle n'a pas
//                  le temps de passer.
//   Elle fond    : qui est encore dessus est perdu, dans les deux camps — sauf à toucher la rive.
//
// On n'y bâtit pas, on n'y accoste pas, un gibier n'y laisse pas de carcasse : pour tout cela, c'est de l'eau.
// Aucun tirage au sort ici, et rien qui se souvienne d'un pas à l'autre : une partie reprise continue à l'identique.
// ---------------------------------------------------------------------------

import { TILE } from './config.js';
import { TERRAIN, BLOCK } from './map.js';
import { releverLaMer } from './mer.js';
import { STATE } from './entities.js';
import { dist, dist2, clamp } from './utils.js';
import { carre, hypot } from './calcul.js';

export const PRISE = 1, CRAQUE = 2;

/** Une terre où se réfugier compte au moins tant de cases : pas un rocher au milieu de l'eau, s'il y a mieux. */
const TERRE_FERME = 12;
/** Le temps gardé en réserve, en secondes, quand on juge si une troupe a le temps de passer. */
const MARGE = 0.5;
const caseDe = (v) => Math.floor(v / TILE);
const milieu = (t) => (t + 0.5) * TILE;
const VOISINES = [[1, 0], [0, 1], [-1, 0], [0, -1], [1, 1], [-1, 1], [-1, -1], [1, -1]];

export class Glace {
  constructor(world) { this.world = world; }

  // --- Ce que les autres règles demandent -------------------------------------------

  /** La glace à cet endroit : 0, PRISE ou CRAQUE. */
  en(x, y) {
    const { map } = this.world, tx = caseDe(x), ty = caseDe(y);
    return map.glace && map.inBounds(tx, ty) ? map.glace[map.idx(tx, ty)] : 0;
  }

  /** Cette troupe se tient-elle sur une glace qui craque ? */
  craqueSous(e) { return this.en(e.x, e.y) === CRAQUE; }

  /** Ce navire est-il pris ? */
  pris(e) { return !!this.world.map.glace && !!e.def.naval && !e.dead && this.en(e.x, e.y) > 0; }

  /** Y a-t-il de la glace sous ce gel ? (Sur la terre ferme, il n'y a que du givre.) */
  couvre(z) {
    const { glace } = this.world.map;
    return !!glace && this.casesDe(z).some((i) => glace[i] > 0);
  }

  /** Les cases d'un gel : celles dont le milieu est dans son cercle. */
  casesDe(z) {
    const { map } = this.world, cases = [];
    for (let y = Math.max(0, caseDe(z.y - z.rayon)); y <= Math.min(map.h - 1, caseDe(z.y + z.rayon)); y++) {
      for (let x = Math.max(0, caseDe(z.x - z.rayon)); x <= Math.min(map.w - 1, caseDe(z.x + z.rayon)); x++) {
        if (dist2(milieu(x), milieu(y), z.x, z.y) <= carre(z.rayon)) cases.push(map.idx(x, y));
      }
    }
    return cases;
  }

  // --- La glace elle-même -------------------------------------------------------------

  /**
   * Refait la glace d'après les gels en cours, et met les cartes d'accord. Rend les cases qui viennent de prendre et celles
   * qui viennent de fondre. (Aussi : un port détruit au milieu de la glace, une partie reprise.)
   */
  relever() {
    const { map, pouvoirs, remparts } = this.world, avant = map.glace, prises = [], fondues = [];
    let apres = null;
    for (const z of pouvoirs.zones) {
      if (z.genre !== 'gel' || !z.phase) continue;
      for (const i of this.casesDe(z)) {
        if (map.terrain[i] !== TERRAIN.WATER || (map.blocked[i] & BLOCK.BUILDING)) continue;
        apres ||= new Uint8Array(map.w * map.h);
        if (apres[i] !== PRISE) apres[i] = z.phase === 1 ? PRISE : CRAQUE;   // (deux gels au même endroit : le plus jeune tient)
      }
    }
    map.glace = apres;
    let x0 = map.w, y0 = map.h, x1 = -1, y1 = -1;
    for (let i = 0; i < map.terrain.length; i++) {
      const etait = avant ? avant[i] > 0 : false, est = apres ? apres[i] > 0 : false;
      if (etait === est) continue;
      if (est) { map.blocked[i] &= ~BLOCK.TERRAIN; prises.push(i); } else { map.blocked[i] |= BLOCK.TERRAIN; fondues.push(i); }
      const x = i % map.w, y = (i / map.w) | 0;
      x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y);
    }
    if (x1 >= 0) {
      releverLaMer(map, x0, y0, x1, y1);
      map.releve.version++;        // (les zones relevées de la carte, et la brèche choisie dans un mur, ne valent plus)
      remparts.breches.clear();
    }
    return { prises, fondues };
  }

  /** Un gel vient de changer de moment, ou de finir. Rend le nombre de troupes perdues, par camp. */
  changer() {
    const { prises, fondues } = this.relever(), noyes = this.world.players.map(() => 0);
    if (fondues.length) this.fondre(new Set(fondues), noyes);
    if (prises.length) this.prendre(prises);
    return noyes;
  }

  /** L'eau vient de prendre : ceux qui sont en route, et dont le trajet pourrait la croiser, cherchent de nouveau leur chemin. */
  prendre(prises) {
    const { map, units } = this.world;
    let sx = 0, sy = 0, r = 0;
    for (const i of prises) { sx += milieu(i % map.w); sy += milieu((i / map.w) | 0); }
    const cx = sx / prises.length, cy = sy / prises.length;
    for (const i of prises) r = Math.max(r, dist(cx, cy, milieu(i % map.w), milieu((i / map.w) | 0)));
    for (const u of units) {
      const but = u.pathRequest;
      if (u.def.naval || u.dead || u.garrisonedIn || u.passage || u.state === STATE.IDLE || !but) continue;
      if (!(u.destination || (u.path && u.pathIndex < u.path.length))) continue;
      const dx = but.x - u.x, dy = but.y - u.y, t = clamp(((cx - u.x) * dx + (cy - u.y) * dy) / (dx * dx + dy * dy || 1), 0, 1);
      if (dist(u.x + dx * t, u.y + dy * t, cx, cy) <= r + TILE) { u.repathAttempts = 0; u.relancerChemin(); }
    }
  }

  /** La glace vient de fondre : ce qui était dessus est perdu, et les trajets qui y passaient se refont. */
  fondre(fondues, noyes) {
    const w = this.world, { map } = w, sur = (u) => fondues.has(map.idx(caseDe(u.x), caseDe(u.y)));
    for (const u of [...w.units]) {
      if (u.dead || u.def.naval || u.def.vole || u.garrisonedIn || u.passage || !sur(u) || this.toucheLaRive(u)) continue;
      if (u.playerIndex >= 0) noyes[u.playerIndex]++;
      w.killEntity(u, null);
    }
    for (const u of w.units) {
      if (u.garrisonedIn || u.passage || u.state === STATE.IDLE || !u.pathRequest) continue;
      const coupe = u.def.naval ? sur(u) : !!u.path && u.path.slice(u.pathIndex).some((c) => fondues.has(map.idx(c.tx, c.ty)));
      if (coupe) { u.repathAttempts = 0; u.relancerChemin(); }
    }
  }

  /** À une demi-case de la rive, on s'y hisse. */
  toucheLaRive(u) {
    const carte = u.carte, r = u.demiCorps;
    for (let d = 1; d <= TILE / 2 + r; d++) {
      for (const [ox, oy] of VOISINES) {
        if (!carte.canStand(u.x + ox * d, u.y + oy * d, r)) continue;
        u.x += ox * d; u.y += oy * d;
        return true;
      }
    }
    return false;
  }

  // --- Quand elle craque ----------------------------------------------------------------

  /** Secondes avant que fonde la glace de cet endroit. */
  resteEn(x, y) {
    let reste = 0;
    for (const z of this.world.pouvoirs.zones) if (z.genre === 'gel' && z.phase > 0 && dist2(milieu(caseDe(x)), milieu(caseDe(y)), z.x, z.y) <= carre(z.rayon)) reste = Math.max(reste, z.vie - z.age);
    return reste;
  }

  /** Secondes qu'il faut à cette troupe pour être hors de la glace en suivant son chemin — Infinity s'il s'y arrête. */
  tempsDeSortie(u) {
    if (!u.path) return Infinity;
    let d = 0, x = u.x, y = u.y;
    for (let k = u.pathIndex; k < u.path.length; k++) {
      const nx = milieu(u.path[k].tx), ny = milieu(u.path[k].ty);
      d += dist(x, y, nx, ny); x = nx; y = ny;
      if (!this.en(x, y)) return d / Math.max(1, u.speedPx());
    }
    return Infinity;
  }

  /**
   * Au bord d'une glace qui craque, une troupe en marche s'arrête si elle n'a pas le temps de passer : son ordre tient,
   * elle repart (ou fait le tour) une fois l'eau revenue. Lu à chaque pas de son chemin (Unit.followPath).
   */
  retient(u) {
    if (!this.world.map.glace || u.def.naval || u.def.vole || this.en(u.x, u.y)) return false;
    const c = u.path[u.pathIndex], dx = milieu(c.tx) - u.x, dy = milieu(c.ty) - u.y, d = hypot(dx, dy) || 1, pas = Math.min(d, TILE * 0.75);
    const x = u.x + (dx / d) * pas, y = u.y + (dy / d) * pas;
    return this.en(x, y) === CRAQUE && this.tempsDeSortie(u) > this.resteEn(x, y) - MARGE;
  }

  /** Cette troupe est-elle sans ordre en cours : au repos, sur une cible qu'elle a prise d'elle-même, ou au travail sur place ? */
  sansOrdre(u) {
    // (`gatherAnim` vaut 0,4 au pas même où l'on travaille : Unit.updateGather et updateBuild.)
    return u.state === STATE.IDLE || (u.state === STATE.ATTACK && u.autoTarget) || u.gatherAnim === 0.4;
  }
  /** Un ordre du joueur se suit, à ses risques. L'ordinateur, lui, n'envoie personne au fond de l'eau : en marche, et trop loin de la sortie ? */
  condamnee(u) { return !!u.player.isAI && !u.isAnimal && this.tempsDeSortie(u) > this.resteEn(u.x, u.y) - MARGE; }

  /** Les cases de terre au bord de la glace qui craque, où l'on peut se tenir. */
  rives() {
    const { map } = this.world, { glace } = map, bord = new Set(), eau = (i) => glace[i] > 0;
    for (let i = 0; i < glace.length; i++) {
      if (glace[i] !== CRAQUE) continue;
      const x = i % map.w, y = (i / map.w) | 0;
      for (const [dx, dy] of VOISINES) if (!map.isBlocked(x + dx, y + dy) && !eau(map.idx(x + dx, y + dy))) bord.add(map.idx(x + dx, y + dy));
    }
    const cases = [...bord].sort((a, b) => a - b), fermes = cases.filter((i) => map.floodSize(i % map.w, (i / map.w) | 0, TERRE_FERME, eau) >= TERRE_FERME);
    return fermes.length ? fermes : cases;
  }

  /** À chaque pas, tant que la glace craque : chacun regagne la rive la plus proche, et s'y fait sa place. */
  evacuer() {
    const { map, units } = this.world;
    if (!map.glace) return;
    const partants = units.filter((u) => !u.dead && !u.def.naval && !u.garrisonedIn && !u.passage && !u.pathPending && this.craqueSous(u) && (this.sansOrdre(u) || this.condamnee(u)));
    if (!partants.length) return;
    const rives = this.rives(), prises = new Map();
    if (!rives.length) return;
    const compter = (x, y) => { const i = map.idx(clamp(caseDe(x), 0, map.w - 1), clamp(caseDe(y), 0, map.h - 1)); prises.set(i, (prises.get(i) || 0) + 1); };
    for (const u of units) {
      if (u.dead || u.def.naval || u.garrisonedIn) continue;
      if (u.state === STATE.MOVE && u.destination) compter(u.destination.x, u.destination.y); else if (!this.en(u.x, u.y)) compter(u.x, u.y);
    }
    for (const u of partants) {
      if (u.state === STATE.ATTACK && u.rallyAfterFight) { u.reprendreLaMarche(u.rallyAfterFight); continue; }   // (elle allait quelque part)
      let rive = rives[0], pres = Infinity;
      for (const i of rives) { const d = dist2(u.x, u.y, milieu(i % map.w), milieu((i / map.w) | 0)); if (d < pres) { pres = d; rive = i; } }
      // (En marche, elle ne fait demi-tour que si elle y gagne : elle y court peut-être déjà.)
      if (!this.sansOrdre(u) && Math.sqrt(pres) + TILE > this.tempsDeSortie(u) * u.speedPx()) continue;
      const place = this.placeLibre(rive, prises), x = milieu(place % map.w), y = milieu((place / map.w) | 0);
      prises.set(place, (prises.get(place) || 0) + 1);
      if (u.isAnimal) { u.home = { x, y }; u.allerVers(x, y); } else u.moveTo(x, y);
    }
  }

  /** La case libre la plus proche de cette rive, à terre, où personne ne va encore : les premiers arrivés ne bouchent pas le passage. */
  placeLibre(rive, prises) {
    const { map } = this.world, vus = new Set([rive]), file = [rive];
    for (let t = 0; t < file.length && t < 160; t++) {
      if (!prises.get(file[t])) return file[t];
      const x = file[t] % map.w, y = (file[t] / map.w) | 0;
      for (const [dx, dy] of VOISINES.slice(0, 4)) {
        const n = map.idx(x + dx, y + dy);
        if (!map.isBlocked(x + dx, y + dy) && !vus.has(n) && !map.glace[n]) { vus.add(n); file.push(n); }
      }
    }
    return rive;
  }

  // --- Les navires pris -------------------------------------------------------------------

  /** Un navire pris ne bouge plus : il tire de là où il est, sur sa cible si elle est à portée, sinon sur ce qui s'en approche. */
  tenirTete(navire, dt) {
    if (!navire.def.attack) return;
    const portee = navire.rangePx() + navire.radius, aPortee = (e) => !!e && !e.dead && !e.garrisonedIn && e.edgeDistanceTo(navire.x, navire.y) <= portee;
    let cible = navire.state === STATE.ATTACK && aPortee(navire.target) ? navire.target : null;
    if (!cible && navire.stance !== 'passive') {
      navire.scanCooldown -= dt;
      if (navire.attackCooldown > 0 || navire.scanCooldown > 0) return;
      navire.scanCooldown = 0.4;
      cible = this.world.findEnemyNear(navire, portee);
    }
    if (!cible) return;
    navire.faceTowards(cible.x, cible.y);
    if (navire.attackCooldown > 0) return;
    navire.attackCooldown = navire.def.attackSpeed;
    this.world.performAttack(navire, cible);
  }
}
