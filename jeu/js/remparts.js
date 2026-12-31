// ---------------------------------------------------------------------------
// Les remparts : murs, portails, et les tours qui s'y raccordent.
//
// Un mur est un bâtiment d'UNE case (config.js, `rempart`) ; une ligne de mur
// est une suite de cases voisines, à angle droit ou en diagonale. Tout ce qui
// leur est propre est ici : le tracé au doigt (tracer), le prix et les cases
// impossibles d'une ligne (Remparts.plan), sa pose et l'enchaînement des
// bâtisseurs, le portail qui s'ouvre pour son équipe, et le mur que l'ennemi
// doit percer quand plus aucun chemin ne mène à sa cible (Remparts.percee).
//
// Tant qu'aucun mur n'est posé, rien d'ici ne pèse sur une partie : la carte,
// les chemins et le hasard sont exactement ceux d'avant.
// Aucune dépendance au rendu : ce module tourne sans navigateur.
// ---------------------------------------------------------------------------

import { TILE, BUILDING_TYPES } from './config.js';
import { BLOCK } from './map.js';
import { PathFinder } from './pathfinding.js';
import { dist2, clamp } from './utils.js';
import { txt } from './langue.js';
import { carre, hypot } from './calcul.js';

/** Les huit voisins d'une case, dans le sens des aiguilles : N, NE, E, SE, S, SO, O, NO. */
export const DIRS = [[0, -1], [1, -1], [1, 0], [1, 1], [0, 1], [-1, 1], [-1, 0], [-1, -1]];

/** Combien d'assaillants au corps à corps se pressent sur un même morceau de mur avant de prendre le voisin. */
const PLACES_AU_MUR = 6;
/** Ce que vaut un morceau de mur à percer, pour le chemin de l'assaillant : autant de fois quatre cases de détour. */
const PRIX_DU_MUR = 5;

// --- Le tracé -----------------------------------------------------------------

/** Distance d'un point au segment a-b. */
function ecartAuSegment(p, a, b) {
  const dx = b.tx - a.tx, dy = b.ty - a.ty;
  const l2 = dx * dx + dy * dy;
  const t = l2 ? Math.max(0, Math.min(1, ((p.tx - a.tx) * dx + (p.ty - a.ty) * dy) / l2)) : 0;
  return hypot(p.tx - a.tx - t * dx, p.ty - a.ty - t * dy);
}

/** Les sommets qui comptent d'une trace du doigt : on ne garde que les coudes plus larges que `tolerance` cases. */
function sommets(trace, tolerance) {
  const garder = (i, j) => {
    let pire = tolerance, k = -1;
    for (let n = i + 1; n < j; n++) {
      const e = ecartAuSegment(trace[n], trace[i], trace[j]);
      if (e > pire) { pire = e; k = n; }
    }
    return k < 0 ? [] : [...garder(i, k), k, ...garder(k, j)];
  };
  return [0, ...garder(0, trace.length - 1), trace.length - 1];
}

/** Les cases de a à b : une diagonale et une ligne droite, dans l'ordre qui suit le mieux la trace du doigt. */
function relier(a, b, trace) {
  const dx = b.tx - a.tx, dy = b.ty - a.ty;
  const sx = Math.sign(dx), sy = Math.sign(dy);
  const biais = Math.min(Math.abs(dx), Math.abs(dy)), droit = Math.max(Math.abs(dx), Math.abs(dy)) - biais;
  const ox = Math.abs(dx) > Math.abs(dy) ? sx : 0, oy = ox ? 0 : sy;
  const suivre = (biaisDabord) => {
    const cases = [{ tx: a.tx, ty: a.ty }];
    let { tx, ty } = a;
    for (let n = 0; n < biais + droit; n++) {
      const enBiais = biaisDabord ? n < biais : n >= droit;
      tx += enBiais ? sx : ox; ty += enBiais ? sy : oy;
      cases.push({ tx, ty });
    }
    return cases;
  };
  const un = suivre(true);
  if (!biais || !droit) return un;
  const deux = suivre(false);
  const ecart = (cases) => trace.reduce((s, p) => s + Math.min(...cases.map((c) => carre(c.tx - p.tx) + carre(c.ty - p.ty))), 0);
  return ecart(deux) < ecart(un) ? deux : un;
}

/**
 * La ligne de mur que dessine un doigt. `trace` : les points par où il est
 * passé, en cases (à virgule). Les tremblements s'effacent, les vrais coudes
 * restent, et chaque côté devient une ligne droite ou diagonale : un trait
 * droit donne un mur droit, un tour du village en une fois donne son enceinte.
 * @returns {{tx:number,ty:number}[]} les cases, dans l'ordre, sans doublon.
 */
export function tracer(trace) {
  if (!trace.length) return [];
  const case_ = (p) => ({ tx: Math.floor(p.tx), ty: Math.floor(p.ty) });
  // (Mesuré depuis le centre des cases : un point à virgule vaut sa case moins un demi.)
  const centres = trace.map((p) => ({ tx: p.tx - 0.5, ty: p.ty - 0.5 }));
  const s = trace.length > 2 ? sommets(centres, 1.15) : trace.map((_, i) => i);
  const out = [], vues = new Set();
  const ajouter = (c) => { const k = c.tx + ',' + c.ty; if (!vues.has(k)) { vues.add(k); out.push(c); } };
  ajouter(case_(trace[0]));
  for (let i = 1; i < s.length; i++) {
    for (const c of relier(case_(trace[s[i - 1]]), case_(trace[s[i]]), centres.slice(s[i - 1], s[i] + 1))) ajouter(c);
  }
  return out;
}

// --- Les remparts d'un monde ---------------------------------------------------

export class Remparts {
  constructor(world) {
    this.world = world;
    this.pieces = new Map();     // indice de case → mur ou portail (chantiers compris)
    this.tours = new Map();      // indice de case → tour, à laquelle un mur se raccorde
    this.nombre = 0;             // murs et portails debout ou en chantier
    this.portails = 0;
    this.version = 0;            // compte les poses et les chutes : les raccords dessinés en dépendent
    this.vues = new Map();       // équipe → sa carte, dès qu'elle a un portail
    this.chemins = new Map();    // équipe → son chercheur de chemins sur cette carte
    this.zones = new Map();      // équipe → les zones d'un seul tenant de sa carte (voir zonesDe)
    this.breches = new Map();    // « zone:cible » → le morceau de mur choisi pour y percer
    this.avis = -999;            // dernier avis « village fermé » donné au joueur
  }

  // --- Qui passe où ---

  equipeDe(playerIndex) {
    const joueur = this.world.players[playerIndex];
    return joueur ? joueur.equipe : -1;
  }

  /**
   * La carte que voit ce camp : celle de tous — ou, si son équipe a un portail,
   * la même sans ces portails-là pour l'arrêter. (Les tableaux sont partagés :
   * une vue ne coûte rien et n'est jamais en retard.)
   */
  carteDe(playerIndex) {
    const carte = this.world.map;
    if (this.portails === 0) return carte;
    const equipe = this.equipeDe(playerIndex);
    if (equipe < 0) return carte;
    let vue = this.vues.get(equipe);
    if (!vue) {
      vue = Object.create(carte);
      vue.masque = 255 & ~(BLOCK.PORTAIL << equipe);
      Object.defineProperty(vue, 'dirty', { get: () => carte.dirty, set: (v) => { carte.dirty = v; } });
      this.vues.set(equipe, vue);
    }
    return vue;
  }

  /** Le chercheur de chemins de ce camp, sur sa carte à lui. */
  cheminsDe(playerIndex) {
    const vue = this.carteDe(playerIndex);
    if (vue === this.world.map) return this.world.pathfinder;
    const equipe = this.equipeDe(playerIndex);
    if (!this.chemins.has(equipe)) this.chemins.set(equipe, new PathFinder(vue));
    return this.chemins.get(equipe);
  }

  /**
   * À quelle zone d'un seul tenant appartient chaque case, pour ce camp : deux
   * cases de même numéro sont reliées, 0 est une case fermée. Refait seulement
   * quand un bâtiment ou un gisement a changé, et seulement s'il y a des murs.
   */
  zonesDe(playerIndex) {
    const carte = this.carteDe(playerIndex);
    const cle = carte === this.world.map ? -1 : this.equipeDe(playerIndex);
    let z = this.zones.get(cle);
    const { w, h, blocked, masque } = carte;
    if (z && z.version === carte.releve.version) return z.cases;
    if (!z) this.zones.set(cle, z = { cases: new Int32Array(w * h), file: new Int32Array(w * h) });
    z.version = carte.releve.version;
    const { cases, file } = z;
    cases.fill(0);
    let numero = 0;
    for (let i = 0; i < cases.length; i++) {
      if (cases[i] || (blocked[i] & masque)) continue;
      cases[i] = ++numero;
      let fin = 0;
      file[fin++] = i;
      // (Quatre voisins suffisent : une unité ne coupe jamais l'angle de deux obstacles.)
      for (let tete = 0; tete < fin; tete++) {
        const c = file[tete], x = c % w;
        for (const v of [x > 0 ? c - 1 : -1, x < w - 1 ? c + 1 : -1, c - w, c + w]) {
          if (v < 0 || v >= cases.length || cases[v] || (blocked[v] & masque)) continue;
          cases[v] = numero;
          file[fin++] = v;
        }
      }
    }
    return cases;
  }

  /** Cette unité peut-elle rejoindre ce point (ou le pourtour de ce bâtiment) sans rien abattre ? */
  peutRejoindre(unit, x, y, batiment = null) {
    const carte = this.carteDe(unit.playerIndex), zones = this.zonesDe(unit.playerIndex);
    const zone = (tx, ty) => (carte.inBounds(tx, ty) ? zones[carte.idx(tx, ty)] : 0);
    const mienne = zone(Math.floor(unit.x / TILE), Math.floor(unit.y / TILE));
    if (!mienne) return true;   // (prise dans une case fermée : elle en sera sortie, on ne juge pas)
    if (!batiment) return zone(Math.floor(x / TILE), Math.floor(y / TILE)) === mienne;
    const b = batiment;
    for (let ty = b.ty - 1; ty <= b.ty + b.size; ty++) {
      for (let tx = b.tx - 1; tx <= b.tx + b.size; tx++) if (zone(tx, ty) === mienne) return true;
    }
    return false;
  }

  /**
   * Plus aucun chemin ne mène à la cible : le morceau de mur ennemi à abattre
   * pour passer, ou null — il n'y a pas de mur en cause, ou un chemin existe,
   * fût-il long. Le chemin de percée traverse les murs ennemis au prix fort :
   * il prend l'endroit qui en a le moins, le plus près. Toute une troupe
   * retient le même, et le trop-plein s'attaque aux morceaux voisins.
   */
  percee(unit, x, y, batiment = null) {
    const world = this.world;
    if (this.nombre === 0 || unit.def.naval || unit.isAnimal || unit.isVillager || unit.def.heal) return null;
    if (this.peutRejoindre(unit, x, y, batiment)) return null;
    const carte = this.carteDe(unit.playerIndex);
    const sx = Math.floor(unit.x / TILE), sy = Math.floor(unit.y / TILE);
    const gx = clamp(Math.floor(x / TILE), 0, carte.w - 1), gy = clamp(Math.floor(y / TILE), 0, carte.h - 1);
    const cle = this.zonesDe(unit.playerIndex)[carte.idx(sx, sy)] + ':' + (batiment ? 'b' + batiment.id : unit.groupe || gx + ',' + gy);   // (une troupe partie ensemble perce au même endroit)
    let breche = this.breches.get(cle);
    if (!breche || breche.version !== this.version || (breche.mur && breche.mur.dead)) {
      if (this.breches.size > 40) this.breches.clear();
      breche = { version: this.version, mur: this.chercherBreche(unit, sx, sy, gx, gy, batiment) };
      this.breches.set(cle, breche);
    }
    const mur = breche.mur;
    if (!mur) return null;
    // Un engin ou un tireur a la place de viser le même ; au corps à corps, six s'y pressent, les autres prennent à côté.
    if (unit.def.range > 2 || unit.def.class === 'siege') return mur;
    let choix = mur, moins = Infinity;
    const occupes = (m) => world.units.reduce((n, u) => n + (!u.dead && u !== unit && u.target === m && u.def.range <= 2 ? 1 : 0), 0);
    for (const [dx, dy] of [[0, 0], ...DIRS]) {
      const m = this.pieces.get(carte.idx(mur.tx + dx, mur.ty + dy));
      if (!m || !carte.inBounds(mur.tx + dx, mur.ty + dy) || world.allies(m.playerIndex, unit.playerIndex) || !m.fonde) continue;
      const n = occupes(m);
      if (m === mur && n < PLACES_AU_MUR) return mur;
      if (n < moins) { moins = n; choix = m; }
    }
    return choix;
  }

  chercherBreche(unit, sx, sy, gx, gy, batiment) {
    const world = this.world, carte = this.carteDe(unit.playerIndex);
    const { blocked, masque } = carte;
    const ennemi = (i) => {
      const m = this.pieces.get(i);
      return m && m.fonde && !world.allies(m.playerIndex, unit.playerIndex) ? m : null;
    };
    const evite = world.zoneEvitee(unit.playerIndex);
    const cout = evite ? evite.slice() : new Uint8Array(carte.w * carte.h);
    for (const [i, m] of this.pieces) if (ennemi(i)) cout[i] = PRIX_DU_MUR + (m.def.portail ? 2 : 0);
    const chemin = this.cheminsDe(unit.playerIndex).find(sx, sy, gx, gy, {
      smooth: false, cout, adjacent: !batiment,
      rect: batiment ? { x0: batiment.tx, y0: batiment.ty, x1: batiment.tx + batiment.size - 1, y1: batiment.ty + batiment.size - 1 } : null,
      passable: (i) => (blocked[i] & masque) === 0 || !!ennemi(i),
    });
    for (const c of chemin || []) {
      const m = ennemi(carte.idx(c.tx, c.ty));
      if (m) return m;
    }
    return null;
  }

  // --- Les morceaux ---

  /** Un bâtiment vient de naître (partie neuve ou reprise). */
  ajouter(b) {
    if (!b.def.rempart && b.type !== 'tower') return;
    const table = b.def.rempart ? this.pieces : this.tours;
    this.pourChaqueCase(b, (i) => table.set(i, b));
    if (b.def.rempart) { this.nombre++; if (b.def.portail) this.portails++; }
    this.version++;
  }

  /** Un bâtiment vient de tomber. */
  retirer(b) {
    if (!b.def.rempart && b.type !== 'tower') return;
    const table = b.def.rempart ? this.pieces : this.tours;
    this.pourChaqueCase(b, (i) => { if (table.get(i) === b) table.delete(i); });
    if (b.def.rempart) { this.nombre--; if (b.def.portail) this.portails--; }
    this.version++;
  }

  pourChaqueCase(b, visite) {
    for (let y = b.ty; y < b.ty + b.size; y++) for (let x = b.tx; x < b.tx + b.size; x++) visite(this.world.map.idx(x, y));
  }

  en(tx, ty) { return this.world.map.inBounds(tx, ty) ? this.pieces.get(this.world.map.idx(tx, ty)) || null : null; }

  /** Ce qui prolonge un mur de cette équipe sur cette case : un mur, un portail ou une tour de son bord. */
  tenant(tx, ty, equipe) {
    if (!this.world.map.inBounds(tx, ty)) return null;
    const i = this.world.map.idx(tx, ty);
    const b = this.pieces.get(i) || this.tours.get(i);
    return b && this.equipeDe(b.playerIndex) === equipe ? b : null;
  }

  /**
   * Vers lesquels de ses huit voisins ce morceau se prolonge : un bit par
   * direction (voir DIRS). Deux cases en diagonale ne se relient que si rien ne
   * les relie déjà par un coin — sinon chaque angle droit porterait un travers.
   */
  raccords(tx, ty, equipe, tenant = (x, y) => !!this.tenant(x, y, equipe)) {
    const la = DIRS.map(([dx, dy]) => tenant(tx + dx, ty + dy));
    let bits = 0;
    for (let d = 0; d < 8; d++) if (la[d] && (d % 2 === 0 || (!la[d - 1] && !la[(d + 1) % 8]))) bits |= 1 << d;
    return bits;
  }

  /**
   * L'axe d'un portail sur cette case, de 0 à 3 (N-S, NE-SO, E-O, SE-NO : la
   * direction du mur, voir DIRS), ou −1 : il lui faut un appui de chaque côté —
   * un mur, une tour, ou ce qui bouche déjà le passage.
   */
  axePortail(tx, ty, equipe, prevu = () => false) {
    const map = this.world.map;
    let axe = -1, mieux = 0;
    for (const a of [2, 0, 3, 1]) {
      const force = [a, a + 4].map((d) => {
        const x = tx + DIRS[d][0], y = ty + DIRS[d][1];
        if (this.tenant(x, y, equipe) || prevu(x, y)) return 2;
        return !map.inBounds(x, y) || map.isBlocked(x, y) ? 1 : 0;
      });
      const total = force[0] && force[1] ? force[0] + force[1] : 0;
      if (total > mieux) { mieux = total; axe = a; }
    }
    return axe;
  }

  /** Un portail tient-il à moins d'une case d'ici ? (Deux portails côte à côte n'auraient pas de montant entre eux.) */
  portailVoisin(tx, ty, prevu = () => false) {
    return DIRS.some(([dx, dy]) => { const m = this.en(tx + dx, ty + dy); return (m && m.def.portail) || prevu(tx + dx, ty + dy); });
  }

  // --- Poser une ligne ---

  /**
   * Ce que donnerait cette ligne : l'état de chaque case, et le prix.
   *   'mur', 'portail' : à bâtir ; 'deja' : un rempart à soi y est ;
   *   'appui' : l'eau, un arbre, un rocher, un bâtiment y ferme déjà le passage ;
   *   'non' : impossible, et le mur aura là un trou.
   * `portails` : les cases où l'on veut une porte — dans la ligne, ou sur un
   * mur déjà debout.
   */
  plan(playerIndex, cases, portails = []) {
    const world = this.world, map = world.map, equipe = this.equipeDe(playerIndex);
    const cle = (c) => c.tx + ',' + c.ty;
    const etats = new Map(), ordre = [];
    const noter = (c) => {
      if (etats.has(cle(c))) return;
      const mien = this.tenant(c.tx, c.ty, equipe);
      const etat = mien ? 'deja'
        : world.canPlace(playerIndex, 'mur', c.tx, c.ty, playerIndex !== world.humanIndex) ? 'mur'
          : map.inBounds(c.tx, c.ty) && map.isBlocked(c.tx, c.ty) && this.connue(playerIndex, c.tx, c.ty) ? 'appui' : 'non';
      etats.set(cle(c), etat);
      ordre.push({ tx: c.tx, ty: c.ty, etat, axe: -1 });
    };
    cases.forEach(noter);
    const voulus = new Set(portails.map(cle));
    const prevu = (x, y) => etats.get(x + ',' + y) === 'mur';
    const pris = new Set();
    for (const p of portails) {
      const dessous = this.en(p.tx, p.ty);
      const possible = dessous ? dessous.playerIndex === playerIndex && dessous.type === 'mur' : prevu(p.tx, p.ty);
      const axe = possible && !this.portailVoisin(p.tx, p.ty, (x, y) => pris.has(x + ',' + y))
        ? this.axePortail(p.tx, p.ty, equipe, (x, y) => prevu(x, y) && !voulus.has(x + ',' + y)) : -1;
      let c = ordre.find((o) => o.tx === p.tx && o.ty === p.ty);
      if (!c) ordre.push(c = { tx: p.tx, ty: p.ty, etat: 'non', axe: -1 });
      if (axe >= 0) { c.etat = 'portail'; c.axe = axe; pris.add(cle(p)); }
      else if (!prevu(p.tx, p.ty)) c.etat = dessous ? 'deja' : c.etat;
    }
    const n = (etat) => ordre.filter((o) => o.etat === etat).length;
    const cout = {};
    for (const [type, k] of [['mur', n('mur')], ['portail', n('portail')]]) {
      if (k) for (const r in BUILDING_TYPES[type].cost) cout[r] = (cout[r] || 0) + BUILDING_TYPES[type].cost[r] * k;
    }
    return { cases: ordre, murs: n('mur'), portails: n('portail'), trous: n('non'), cout };
  }

  /** Une case que ce camp a déjà vue (l'ordinateur n'a pas de brouillard). */
  connue(playerIndex, tx, ty) {
    const world = this.world;
    return playerIndex !== world.humanIndex || !!world.fog.explored[world.map.idx(tx, ty)];
  }

  /**
   * Un portail posé d'un seul toucher : sur un mur à soi, il en prend la place ;
   * en terrain libre, il vient avec ses deux montants, un morceau de mur de
   * chaque côté. Rend le plan (voir ci-dessus), ou null si rien ne va.
   */
  planPortail(playerIndex, tx, ty) {
    if (this.en(tx, ty)) {
      const p = this.plan(playerIndex, [], [{ tx, ty }]);
      return p.portails ? p : null;
    }
    const equipe = this.equipeDe(playerIndex);
    for (const a of [2, 0, 3, 1]) {
      const cotes = [a, a + 4].map((d) => ({ tx: tx + DIRS[d][0], ty: ty + DIRS[d][1] })).filter((c) => !this.tenant(c.tx, c.ty, equipe));
      const p = this.plan(playerIndex, [{ tx, ty }, ...cotes], [{ tx, ty }]);
      if (p.portails && !p.trous && p.cases[0].axe === a) return p;
    }
    return null;
  }

  /**
   * Pose une ligne : ce qui est à bâtir de son plan, dans l'ordre, jusqu'où
   * vont les ressources. Les ouvriers donnés s'y répartissent et bâtissent les
   * morceaux à la suite. Rend `{ poses, manque }` : les chantiers ouverts, et
   * combien n'ont pas pu être payés.
   */
  poser(playerIndex, cases, portails = [], ouvriers = []) {
    const world = this.world, joueur = world.players[playerIndex];
    const poses = [];
    let manque = 0;
    const plan = this.plan(playerIndex, cases, portails);
    for (const c of plan.cases) {
      if (c.etat !== 'mur' && c.etat !== 'portail') continue;
      const def = BUILDING_TYPES[c.etat];
      if (Object.keys(def.cost).some((r) => joueur.resources[r] < def.cost[r])) { manque++; continue; }
      if ((def.age || 0) > joueur.age) { manque++; continue; }
      for (const r in def.cost) joueur.resources[r] -= def.cost[r];
      const dessous = c.etat === 'portail' ? this.en(c.tx, c.ty) : null;
      const tenait = dessous && dessous.fonde ? dessous.hp : 0;
      if (dessous) this.oter(dessous);
      const site = world.spawnBuilding(playerIndex, c.etat, c.tx, c.ty, false);
      if (c.etat === 'portail') site.axe = c.axe;
      // (Une porte percée dans un mur debout : le passage reste fermé à l'ennemi pendant les travaux.)
      if (tenait) { site.hp = Math.max(site.hp, tenait * 0.5); this.fonder(site); }
      poses.push(site);
    }
    if (poses.length) {
      this.confier(ouvriers, poses);
      world.pushEvent({ type: 'placed', building: poses[0], player: playerIndex });
    }
    return { poses, manque };
  }

  /** Un mur cède sa case à un portail ou à une tour : il s'en va sans ruine, et son chantier est remboursé. */
  oter(mur) {
    if (!mur.complete) this.world.cancelConstruction(mur);
    else this.world.killEntity(mur, null, true);
  }

  /** Répartit des morceaux entre des bâtisseurs : chacun commence à un bout de la ligne, le plus près du premier. */
  confier(ouvriers, morceaux) {
    const equipe = ouvriers.filter((u) => u.isVillager && !u.dead);
    if (!equipe.length || !morceaux.length) return;
    const suite = morceaux.slice();
    const bout = suite[suite.length - 1], [chef] = equipe;
    if (dist2(chef.x, chef.y, bout.x, bout.y) < dist2(chef.x, chef.y, suite[0].x, suite[0].y)) suite.reverse();
    equipe.forEach((u, k) => {
      const debut = Math.floor((k * suite.length) / equipe.length);
      for (let i = 0; i < suite.length; i++) u.buildAt(suite[(debut + i) % suite.length], true);
    });
  }

  /**
   * Quel morceau de la file d'un bâtisseur prendre ensuite : parmi ceux qui se
   * suivent en tête, le plus proche de lui que personne d'autre ne bâtit. Rend
   * son rang (0 : la file se suit telle quelle, il ne s'agit pas de murs).
   */
  prochain(unit) {
    const file = unit.buildQueue;
    if (!file.length || !file[0].def.rempart) return 0;
    let choix = 0, mieux = Infinity;
    for (let k = 0; k < file.length && file[k].def.rempart; k++) {
      const m = file[k];
      if (m.dead || m.complete) continue;
      const pris = this.world.units.some((u) => u !== unit && !u.dead && u.isVillager && u.target === m);
      const d = dist2(unit.x, unit.y, m.x, m.y) + (pris ? carre(TILE * 40) : 0);
      if (d < mieux) { mieux = d; choix = k; }
    }
    return choix;
  }

  /**
   * Un morceau de mur fini (ou réparé), la file vide : le bâtisseur continue
   * sur le voisin qui en a besoin, comme on suit un mur — un chantier de
   * préférence, sinon un morceau abîmé.
   */
  suite(unit, fini) {
    let choix = null, mieux = carre(TILE * 5);
    for (const m of new Set(this.pieces.values())) {
      if (m.dead || m === fini || m.playerIndex !== unit.playerIndex || m.unreachable) continue;
      if (m.complete && m.hp >= m.maxHp) continue;
      const pris = this.world.units.some((u) => u !== unit && !u.dead && u.isVillager && u.target === m);
      const d = dist2(fini.x, fini.y, m.x, m.y) * (pris ? 4 : 1) * (m.complete ? 3 : 1);
      if (d < mieux) { mieux = d; choix = m; }
    }
    return choix;
  }

  /**
   * Le premier coup de pioche : jusque-là un tracé au sol que tout le monde
   * traverse, le morceau ferme maintenant sa case. Ceux qui s'y tiennent en
   * sont écartés, du côté de leur village quand les deux se valent.
   */
  fonder(b) {
    if (b.fonde) return;
    b.fonde = true;
    b.occupyTiles();
    this.version++;
    this.ecarter(b);
  }

  ecarter(b) {
    const world = this.world;
    const chez = world.buildings.find((m) => !m.dead && m.playerIndex === b.playerIndex && m.type === 'towncenter');
    for (const u of world.units) {
      if (u.dead || u.garrisonedIn || u.def.naval) continue;
      const carte = u.carte;
      const tx = Math.floor(u.x / TILE), ty = Math.floor(u.y / TILE);
      if (tx !== b.tx || ty !== b.ty || !carte.isBlocked(tx, ty)) continue;
      const r = u.radius * 0.6 + 1, demi = TILE / 2 + r;
      let choix = null, mieux = Infinity;
      const cx = clamp(u.x, b.x - TILE / 2 + r, b.x + TILE / 2 - r), cy = clamp(u.y, b.y - TILE / 2 + r, b.y + TILE / 2 - r);
      for (const [px, py] of [[b.x - demi, cy], [b.x + demi, cy], [cx, b.y - demi], [cx, b.y + demi]]) {
        if (!carte.canStand(px, py, r) || carte.floodSize(Math.floor(px / TILE), Math.floor(py / TILE), 40) < 40) continue;
        const vers = chez && chez.playerIndex === u.playerIndex ? hypot(px - chez.x, py - chez.y) * 0.8 : 0;
        const d = hypot(px - u.x, py - u.y) + vers;
        if (d < mieux) { mieux = d; choix = { x: px, y: py }; }
      }
      if (!choix) continue;   // (evictUnitsFrom s'en charge, plus loin)
      u.x = choix.x; u.y = choix.y;
      if (u.path && u.state !== 'build') u.relancerChemin();
    }
    world.evictUnitsFrom(b);
  }

  /** Verrouille ou rouvre un portail : verrouillé, il est un mur pour tout le monde. */
  verrouiller(b, oui) {
    if (!b || b.dead || !b.def.portail || b.verrouille === !!oui) return false;
    if (b.fonde) b.releaseTiles();
    b.verrouille = !!oui;
    if (b.fonde) { b.occupyTiles(); this.ecarter(b); }
    return true;
  }

  /**
   * Annule un chantier de mur : lui, et ceux de sa ligne que personne n'a
   * encore entamés. Tout est remboursé. Rend le nombre de morceaux annulés.
   */
  annulerLigne(site) {
    if (!site || site.dead || site.complete || !site.def.rempart) return 0;
    const vus = new Set([site]), file = [site];
    while (file.length) {
      const m = file.pop();
      for (const [dx, dy] of DIRS) {
        const v = this.en(m.tx + dx, m.ty + dy);
        if (v && !vus.has(v) && !v.dead && !v.complete && !v.fonde && v.playerIndex === site.playerIndex) { vus.add(v); file.push(v); }
      }
    }
    for (const m of vus) this.world.cancelConstruction(m);
    return vus.size;
  }

  // --- Le village fermé ---

  /** Le village de ce camp est-il fermé par ses propres murs, sans portail ouvert pour en sortir ? */
  villageFerme(playerIndex) {
    const world = this.world;
    const centre = world.buildings.find((b) => !b.dead && b.playerIndex === playerIndex && b.type === 'towncenter');
    if (!centre || this.nombre === 0) return false;
    const carte = this.carteDe(playerIndex), zones = this.zonesDe(playerIndex);
    // Les zones qui touchent le Centre-Ville, et la plus grande de la carte : le monde du dehors.
    const tailles = new Map();
    for (const z of zones) if (z) tailles.set(z, (tailles.get(z) || 0) + 1);
    const dehors = [...tailles].reduce((a, b) => (b[1] > a[1] ? b : a), [0, 0])[0];
    const autour = new Set();
    for (let y = centre.ty - 1; y <= centre.ty + centre.size; y++) {
      for (let x = centre.tx - 1; x <= centre.tx + centre.size; x++) if (carte.inBounds(x, y)) autour.add(zones[carte.idx(x, y)]);
    }
    autour.delete(0);
    if (autour.size === 0 || autour.has(dehors)) return false;
    // Fermé, oui — mais par ses murs ? L'un d'eux doit toucher et le dedans et le dehors.
    for (const [, m] of this.pieces) {
      if (!m.fonde || this.equipeDe(m.playerIndex) !== this.equipeDe(playerIndex)) continue;
      const cotes = DIRS.map(([dx, dy]) => (carte.inBounds(m.tx + dx, m.ty + dy) ? zones[carte.idx(m.tx + dx, m.ty + dy)] : 0));
      if (cotes.some((z) => autour.has(z)) && cotes.some((z) => z && !autour.has(z))) return true;
    }
    return false;
  }

  /** Un morceau vient de s'achever : si le joueur s'est enfermé chez lui, on le lui dit, avec le remède. */
  prevenir(playerIndex) {
    const world = this.world;
    if (playerIndex !== world.humanIndex || world.time < this.avis + SILENCE || !this.villageFerme(playerIndex)) return;
    this.avis = world.time;
    world.pushEvent({ type: 'notice', text: txt('Votre rempart est fermé. Ajoutez un portail pour que les vôtres puissent sortir.') });
  }
}

/** Combien de temps se taire après avoir prévenu que le village est fermé. */
const SILENCE = 90;

/**
 * Le portail est-il ouvert ? Oui dès qu'un des siens est à deux pas, sauf
 * verrouillé ou en chantier. Affaire d'affichage : le passage, lui, ne dépend
 * que de l'équipe (voir Remparts.carteDe).
 */
export function portailOuvert(world, b) {
  if (!b.complete || b.verrouille) return false;
  let ouvert = false;
  world.grid.forEachNear(b.x, b.y, TILE * 2, (u) => {
    if (ouvert || u.kind !== 'unit' || u.dead || u.garrisonedIn || !world.allies(u.playerIndex, b.playerIndex)) return;
    if (dist2(u.x, u.y, b.x, b.y) < carre(TILE * 1.9)) ouvert = true;
  });
  return ouvert;
}
