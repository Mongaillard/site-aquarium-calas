// ---------------------------------------------------------------------------
// Les débarquements de l'ordinateur.
//
// Quand aucun chemin à pied ne mène chez l'adversaire — deux îles, une mer au
// milieu d'une carte dessinée —, sa vague passe par la mer : elle monte à bord,
// traverse en convoi, prend pied sur une rive que rien ne bat, s'y regroupe, et
// marche ensemble sur sa cible. Là où l'on passe aussi à pied, il prend la mer
// une vague sur deux, quand elle rapproche vraiment.
//
// Les règles sont celles de tout le monde (js/transport.js) : mêmes navires,
// mêmes places, même passerelle — et un navire coulé perd tous ceux qu'il porte.
//
//   ia.mer          : ce qu'il sait de la mer — { isole, revoir, attente, voie, relance, sansRive, sansPort, traverse, sansGue } ;
//   ia.debarquement : l'opération en cours, ou null — { phase, cible, x, y, fin,
//                     navires: [{ id, troupes, pret, essais }], escorte, vu }.
// Les deux sont dans la sauvegarde : une partie reprise continue sa traversée.
// ---------------------------------------------------------------------------

import { BUILDING_TYPES, RELIEFS, TILE, UNIT_TYPES } from './config.js';
import { STATE } from './entities.js';
import { BLOCK, TERRAIN } from './map.js';
import { EAU_MINIMALE } from './mer.js';
import { encombrement } from './transport.js';
import { dist2 } from './utils.js';
import { carre, hypot } from './calcul.js';

/** Tant de secondes entre deux regards sur la carte : l'adversaire est-il joignable à pied ? */
const REVOIR = 30;
/** Il ne part pas avec moins de cette part de sa vague à bord… sauf après tant de secondes à attendre des navires. */
const PART_A_BORD = 0.75, PATIENCE = 80;
/** Au plus : pour monter à bord ; pour traverser ; sur la plage, à attendre les derniers. */
const CHARGE = 70, TRAVERSEE = 150, PLAGE = 35;
/** Ceux qu'il emmène sont au camp : à tant de cases du Centre-Ville au plus. */
const AU_CAMP = 24;
/** Là où l'on passe aussi à pied : la rive doit laisser moins de cette part du chemin à faire, et pas plus de tant de cases. */
const RACCOURCI = 0.6, MARCHE_MAX = 38;
/** … et à moins de tant de soldats au camp, le détour ne vaut pas la peine. */
const EQUIPAGE = 3;
/** Les rives qu'il évite : le prix, en cases de marche, d'une plage sous les flèches, ou au pied d'un bâtiment. */
const SOUS_LES_FLECHES = 34, TROP_PRES = 12, PRES = 6;
/** Des places à bord pour sa vague, sans dépasser : deux grands navires pleins. */
const PLACES_MAX = 32;
/** Un navire en dessous de cette part de ses points de vie n'emmène personne. */
const VALIDE = 0.35;

const caseDe = (v) => Math.floor(v / TILE);

/** L'état de la mer d'un ordinateur neuf. */
export const merNeuve = () => ({ isole: false, revoir: 0, attente: 0, voie: 'pied', relance: 0, sansRive: 0, sansPort: false, traverse: false, sansGue: 0 });

/** Une carte où il peut avoir à prendre la mer. (Sur des terres, rien de tout ceci n'est jamais regardé.) */
export const carteDeMer = (ia) => !!(RELIEFS[ia.world.reliefId].mer || ia.world.map.dessin);

/**
 * À combien de pas de ces cases est toute la terre d'un seul tenant (−1
 * ailleurs). Seuls le terrain et les ressources arrêtent : un bâtiment se
 * contourne ou se rase, un mur se perce. (La glace d'un Grand Gel est de
 * l'eau : elle aura fondu avant qu'il ait changé d'avis.)
 */
export function terreDe(map, cases) {
  const { w, h, terrain, blocked } = map, d = new Int32Array(w * h).fill(-1), file = [];
  const ferme = (n) => (blocked[n] & (BLOCK.TERRAIN | BLOCK.RESOURCE)) !== 0 || terrain[n] === TERRAIN.WATER;
  for (const c of cases) if (c >= 0 && c < d.length && d[c] < 0 && !ferme(c)) { d[c] = 0; file.push(c); }
  for (let t = 0; t < file.length; t++) {
    const c = file[t], cx = c % w, cy = (c / w) | 0;
    for (let dy = -1; dy <= 1; dy++) {
      for (let dx = -1; dx <= 1; dx++) {
        const nx = cx + dx, ny = cy + dy, n = ny * w + nx;
        if ((!dx && !dy) || nx < 0 || ny < 0 || nx >= w || ny >= h || d[n] >= 0 || ferme(n)) continue;
        if (dx && dy && (ferme(cy * w + nx) || ferme(ny * w + cx))) continue;   // (la règle des chemins : pas entre deux obstacles)
        d[n] = d[c] + 1;
        file.push(n);
      }
    }
  }
  return d;
}

/** Les cases d'une entité : l'emprise d'un bâtiment et son tour, ou la case d'une troupe. */
export function casesDe(map, e) {
  const cases = [];
  if (e.kind === 'building') {
    for (let y = e.ty - 1; y <= e.ty + e.size; y++) for (let x = e.tx - 1; x <= e.tx + e.size; x++) if (map.inBounds(x, y)) cases.push(y * map.w + x);
  } else cases.push(caseDe(e.y) * map.w + caseDe(e.x));
  return cases;
}
const touche = (map, terre, e) => casesDe(map, e).some((c) => terre[c] >= 0);

/** Le bâtiment principal d'en face, à défaut n'importe lequel des siens, à défaut une de ses unités. */
function chezLAdversaire(ia) {
  const { world } = ia, index = ia.adversaireVise(), a = (e) => !e.dead && e.playerIndex === index;
  return world.buildings.find((b) => a(b) && b.type === 'towncenter') || world.buildings.find((b) => a(b) && !b.def.rempart)
    || world.units.find((u) => a(u) && !u.isAnimal && !u.def.naval && !u.garrisonedIn) || null;
}

/**
 * À chaque réflexion, avant tout le reste : est-il coupé de l'adversaire, et
 * qui, de ses soldats, est au loin — à bord, en train de monter, sur la plage,
 * ou de l'autre côté de l'eau ? Ceux-là ne défendent pas la base, ne rentrent
 * pas au camp et ne partent pas avec la vague suivante.
 */
export function regarderLaMer(ia) {
  ia.auLoin.clear();
  ia.terre = null;
  if (!carteDeMer(ia)) return;
  const { world, mer } = ia, tc = ia.townCenter;
  if (tc && world.time >= mer.revoir) {
    mer.revoir = world.time + REVOIR;
    const cible = chezLAdversaire(ia);
    mer.isole = !!cible && !touche(world.map, terreDe(world.map, casesDe(world.map, tc)), cible);
  }
  if (tc && mer.isole) ia.terre = terreDe(world.map, casesDe(world.map, tc));
  if (ia.debarquement) for (const n of ia.debarquement.navires) for (const id of n.troupes) ia.auLoin.add(id);
  if (ia.gue) for (const id of ia.gue.troupes) ia.auLoin.add(id);
  for (const u of ia.army) {
    if ((u.garrisonedIn && u.garrisonedIn.kind === 'unit') || u.passage) ia.auLoin.add(u.id);
    else if (ia.terre && mer.traverse && ia.terre[caseDe(u.y) * world.map.w + caseDe(u.x)] < 0 && !presDeLaTerre(ia, u)) ia.auLoin.add(u.id);
  }
}

/** Poussée d'une demi-case dans un obstacle, une troupe reste de sa terre. */
function presDeLaTerre(ia, u) {
  const { map } = ia.world, x = caseDe(u.x), y = caseDe(u.y);
  for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) if (map.inBounds(x + dx, y + dy) && ia.terre[(y + dy) * map.w + x + dx] >= 0) return true;
  return false;
}

// --- Le port et la flotte qu'il lui faut -----------------------------------------------

/** Les places à bord qu'il veut avoir, coupé de l'adversaire : de quoi porter sa prochaine vague. */
export const placesVoulues = (ia) => (ia.mer.isole ? Math.min(PLACES_MAX, Math.ceil(ia.armyTarget * 1.25)) : 0);
export const placesDe = (navires) => navires.reduce((n, u) => n + (u.def.transport ? u.def.transport.places : 0), 0);

/** Ce qu'il met de côté pour traverser, avant de former un soldat de plus : son port, puis la trirème qui manque ; null s'il a ce qu'il faut. */
export function prixDeLaTraversee(ia) {
  const { player } = ia;
  if (!ia.mer.isole || player.age < UNIT_TYPES.trireme.age) return null;
  if (!ia.has('port')) return ia.mer.sansPort ? null : BUILDING_TYPES.port.cost;
  if (placesDe(ia.flotte) >= placesVoulues(ia) || player.interdites.has('trireme')) return null;
  return Object.fromEntries(Object.entries(UNIT_TYPES.trireme.cost).map(([k, n]) => [k, n + 40]));
}

/**
 * Coupé de l'adversaire : un port posé en (tx, ty) donnerait-il sur une eau qui
 * baigne aussi sa terre à lui, au bord de celle de l'ordinateur ? Rend de quoi
 * répondre à cette question, ou null si aucune eau ne mène chez lui.
 */
export function portVersLAdversaire(ia) {
  const { world, terre } = ia, { map } = world, cible = ia.mer.isole && terre && chezLAdversaire(ia);
  if (!cible) return null;
  const chezLui = terreDe(map, casesDe(map, cible)), eaux = new Set();
  for (let i = 0; i < chezLui.length; i++) {
    if (chezLui[i] < 0) continue;
    const x = i % map.w, y = (i / map.w) | 0;
    for (const [dx, dy] of [[1, 0], [0, 1], [-1, 0], [0, -1]]) {
      const k = map.planDe((x + dx) * TILE, (y + dy) * TILE);
      if (k >= 0) eaux.add(k);
    }
  }
  if (eaux.size === 0) return null;
  return (tx, ty) => {
    if (!eaux.has(map.planDuPort(tx, ty)) || map.tailleDuPlan(tx, ty) < EAU_MINIMALE) return false;
    for (let y = ty - 1; y <= ty + 3; y++) for (let x = tx - 1; x <= tx + 3; x++) if (map.inBounds(x, y) && terre[y * map.w + x] >= 0) return true;
    return false;
  };
}

/** Un navire de l'opération en cours : il ne garde pas le port. */
export const enMission = (ia, navire) => !!ia.debarquement && (ia.debarquement.escorte.includes(navire.id) || ia.debarquement.navires.some((n) => n.id === navire.id));

// --- À pied, ou par la mer ? ---------------------------------------------------------------

/** Ce que lui coûte une rive : la marche qui reste compte bien plus que la route en mer — il fait le tour de l'île pour arriver près du but. */
const PRIX = (l, m) => l + m * 0.12;

/**
 * Comment cette vague ira-t-elle à sa cible : 'pied' ; 'mer' — l'opération est
 * alors lancée — ; ou 'attendre' (aucun chemin, et pas encore de quoi traverser).
 */
export function prendreLaMer(ia, vague, cible) {
  if (!carteDeMer(ia)) return 'pied';
  const { world, mer } = ia, { map } = world, tc = ia.townCenter;
  const maison = terreDe(map, casesDe(map, tc)), pas = Math.min(...casesDe(map, cible).map((c) => (maison[c] < 0 ? Infinity : maison[c])));
  if (ia.debarquement) return pas < Infinity ? 'pied' : 'attendre';
  const partants = vague.filter((u) => !ia.auLoin.has(u.id) && dist2(u.x, u.y, tc.x, tc.y) <= carre(AU_CAMP * TILE));
  if (pas < Infinity) {
    // On y va aussi à pied : une vague sur deux par la mer, si elle rapproche pour de bon. (Ceux d'une vague d'avant se
    // battent déjà là-bas ; seuls ceux du camp prennent la mer.)
    if (mer.voie === 'mer') { mer.voie = 'pied'; return 'pied'; }
    if (partants.length < EQUIPAGE) return 'pied';
    const op = operation(ia, partants, cible, PART_A_BORD);
    const lieu = op && world.transport.accostage(world.byId.get(op.navires[0].id), terreDe(map, casesDe(map, cible)), PRIX, rivesAEviter(ia));
    if (!lieu || lieu.marche > Math.min(MARCHE_MAX, pas * RACCOURCI)) return 'pied';
    ia.debarquement = op;
    const aBord = new Set(op.navires.flatMap((n) => n.troupes)), reste = vague.filter((u) => !aBord.has(u.id) && !ia.auLoin.has(u.id));
    if (reste.length) ia.marcherSur(reste, cible);
  } else {
    if (!mer.attente) mer.attente = world.time;
    if (world.time < mer.sansRive) return 'attendre';
    const op = operation(ia, partants, cible, world.time - mer.attente >= PATIENCE ? 0 : PART_A_BORD);
    if (!op) return 'attendre';
    ia.debarquement = op;
  }
  mer.voie = 'mer'; mer.attente = 0; mer.traverse = true;
  return 'mer';
}

/** L'opération qui emmènerait ces troupes sur cette cible, ou null s'il n'y a pas à bord la place d'au moins cette part d'entre elles. */
function operation(ia, partants, cible, part) {
  const { world } = ia, pris = [];
  const besoin = partants.reduce((n, u) => n + encombrement(u), 0), de = ia.completed.find((b) => b.type === 'port') || partants[0];
  if (besoin === 0) return null;
  const libres = ia.flotte.filter((n) => n.def.transport && !enMission(ia, n) && !n.escale && n.garrison.length === 0
    && n.hp >= n.maxHp * VALIDE && world.time - n.lastHitAt > 6).sort((a, b) => dist2(a.x, a.y, de.x, de.y) - dist2(b.x, b.y, de.x, de.y) || a.id - b.id);
  let places = 0;
  for (const n of libres) { if (places >= besoin) break; pris.push({ id: n.id, troupes: [], reste: n.def.transport.places }); places += n.def.transport.places; }
  if (places === 0 || places < besoin * part) return null;
  // À tour de rôle, les plus encombrantes d'abord : chaque navire porte un peu de tout, et un seul coulé n'emporte pas tous les archers.
  let k = 0;
  for (const u of partants.slice().sort((a, b) => encombrement(b) - encombrement(a) || a.id - b.id)) {
    for (let i = 0; i < pris.length; i++) {
      const n = pris[(k + i) % pris.length];
      if (n.reste < encombrement(u)) continue;
      n.reste -= encombrement(u); n.troupes.push(u.id); k = (k + i + 1) % pris.length;
      break;
    }
  }
  const navires = pris.filter((n) => n.troupes.length).map(({ id, troupes }) => ({ id, troupes, pret: false, essais: 0 }));
  return navires.length ? { phase: 'charge', cible: cible.id, x: cible.x, y: cible.y, fin: 0, navires, escorte: [], vu: false } : null;
}

// --- L'opération, à chaque réflexion ---------------------------------------------------------

/** Ses troupes en mer et au-delà. Un ordre de navire au plus par réflexion : chacun coûte un tour d'horizon de la carte. */
export function menerLeDebarquement(ia) {
  if (!carteDeMer(ia)) return;
  const op = ia.debarquement;
  if (op) {
    op.navires = op.navires.filter((n) => ia.world.byId.has(n.id));   // (un navire coulé a perdu tout son monde)
    if (op.navires.length === 0) finir(ia, op);
    else if (op.phase === 'charge') charger(ia, op);
    else traverser(ia, op);
  }
  ramener(ia);
  relancer(ia);
}

const vivants = (world, ids) => ids.map((id) => world.byId.get(id)).filter((u) => u && !u.dead);
const surLaPasserelle = (world, navire) => world.units.some((u) => u.passage && u.passage.navire === navire);
const quiMonte = (world, navire) => world.units.some((u) => (u.state === STATE.GARRISON && u.target === navire) || (u.passage && u.passage.monte && u.passage.navire === navire));

/** On charge : chaque navire vient prendre les siens, puis tous partent ensemble — au bout d'un moment, sans les retardataires. */
function charger(ia, op) {
  const { world } = ia, suivant = op.navires.find((n) => !n.pret);
  if (suivant) {
    suivant.pret = true;
    op.fin = world.time + CHARGE;
    if (!world.transport.embarquer(vivants(world, suivant.troupes), world.byId.get(suivant.id))) op.navires.splice(op.navires.indexOf(suivant), 1);
    if (op.navires.length === 0) { ia.mer.sansRive = world.time + REVOIR; finir(ia, op); }
    return;
  }
  if (world.time < op.fin && op.navires.some((n) => quiMonte(world, world.byId.get(n.id)))) return;
  for (const n of op.navires) {
    const navire = world.byId.get(n.id);
    world.transport.larguer(navire);
    n.troupes = navire.garrison.map((u) => u.id);
    n.pret = false;
  }
  op.navires = op.navires.filter((n) => n.troupes.length);
  if (op.navires.length === 0) { finir(ia, op); return; }
  op.phase = 'mer';
  op.fin = world.time + TRAVERSEE;
}

/** Ce que coûte, en cases de marche, de prendre pied sur chaque rive : sous les flèches de l'adversaire, ou au pied de ses murs, on ne débarque qu'en dernier. */
function rivesAEviter(ia) {
  const { world } = ia, { w, h } = world.map, prix = new Float32Array(w * h);
  for (const b of world.buildings) {
    if (b.dead || world.allies(b.playerIndex, ia.index)) continue;
    const tire = b.complete && b.arrowCount() > 0 ? b.rangePx() / TILE + b.size / 2 + 2 : 0, pres = PRES + b.size / 2, r = Math.max(tire, pres);
    const cx = b.x / TILE - 0.5, cy = b.y / TILE - 0.5;
    for (let y = Math.max(0, Math.ceil(cy - r)); y <= Math.min(h - 1, cy + r); y++) {
      for (let x = Math.max(0, Math.ceil(cx - r)); x <= Math.min(w - 1, cx + r); x++) {
        const d = hypot(x - cx, y - cy), i = y * w + x;
        prix[i] = Math.max(prix[i], d <= tire ? SOUS_LES_FLECHES : d <= pres ? TROP_PRES : 0);
      }
    }
  }
  return prix;
}

/** La cible de l'opération : la sienne tant qu'elle tient debout, sinon une autre. */
function cibleDe(ia, op, troupe = []) {
  const { world } = ia, meme = world.byId.get(op.cible);
  if (meme && !meme.dead) return meme;
  const autre = ia.pickAttackTarget(troupe);
  if (autre) { op.cible = autre.id; op.x = autre.x; op.y = autre.y; }
  return autre;
}

/** La traversée : le cap, l'allure du plus lent, la plage ; et, tous à terre ou le temps passé, l'assaut. */
function traverser(ia, op) {
  const { world, mer } = ia, t = world.transport, { map } = world, suivant = op.navires.find((n) => !n.pret);
  if (suivant) {
    const navire = world.byId.get(suivant.id), cible = cibleDe(ia, op);
    suivant.pret = true;
    if (!cible || !t.debarquer(navire, op.x, op.y, { loin: terreDe(map, casesDe(map, cible)), eviter: rivesAEviter(ia), prix: PRIX })) {
      // Aucune rive ne mène à lui : on les repose à la première venue (voir ramener), et l'on n'y revient pas tout de suite.
      mer.sansRive = world.time + REVOIR * 4;
      op.navires.splice(op.navires.indexOf(suivant), 1);
      if (op.navires.length === 0) { finir(ia, op); return; }
    }
    if (op.navires.every((n) => n.pret)) enConvoi(ia, op);
    return;
  }
  prevenir(ia, op);
  let enMer = 0, aQuai = false;
  for (const n of op.navires) {
    const navire = world.byId.get(n.id);
    if (navire.escale && navire.escale.aQuai) aQuai = true;
    if (navire.garrison.length || surLaPasserelle(world, navire)) enMer++;
    // Son cap perdu en route (une rive prise entre-temps) : un autre ; à la troisième fois, la rive la plus proche.
    if (navire.garrison.length && !navire.escale && !navire.passerelle) { if (++n.essais > 2) t.debarquer(navire); else n.pret = false; }
  }
  if (aQuai) op.fin = Math.min(op.fin, world.time + PLAGE);
  if (enMer > 0 && world.time < op.fin) return;
  // Tous ceux qui sont à terre marchent ensemble.
  const aTerre = [];
  for (const n of op.navires) {
    for (const u of vivants(world, n.troupes)) if (!u.garrisonedIn && !u.passage) aTerre.push(u);
    n.troupes = n.troupes.filter((id) => { const u = world.byId.get(id); return u && (u.garrisonedIn || u.passage); });
  }
  const cible = aTerre.length ? cibleDe(ia, op, aTerre) : null;
  if (cible) ia.marcherSur(aTerre, cible);
  if (enMer === 0) finir(ia, op); else op.fin = world.time + PLAGE;
}

/** En convoi : tous au pas du plus lent, et les navires restés libres — sauf un, qui garde le port — ouvrent la route. */
function enConvoi(ia, op) {
  const { world } = ia, navires = op.navires.map((n) => world.byId.get(n.id)), tete = navires.find((n) => n.escale);
  const libres = ia.flotte.filter((n) => !enMission(ia, n) && n.state === STATE.IDLE && n.garrison.length === 0 && n.hp >= n.maxHp * VALIDE).slice(1);
  if (tete && libres.length) {
    op.escorte = libres.map((n) => n.id);
    world.formationMove(libres, tete.escale.mx, tete.escale.my, true);
  }
  const allure = Math.min(...[...navires, ...libres].map((n) => n.def.speed * TILE));
  for (const n of [...navires, ...libres]) n.groupSpeed = allure;
}

/** L'opération est finie : les navires rentrent au port chercher la suite. */
function finir(ia, op) {
  const { world } = ia, port = ia.completed.find((b) => b.type === 'port');
  ia.debarquement = null;
  if (port) for (const n of vivants(world, [...op.navires.map((q) => q.id), ...op.escorte])) if (!n.garrison.length && !n.escale) n.moveTo(port.x, port.y);
}

/** Des troupes restées à bord hors de toute opération : on les pose à la rive la plus proche. */
function ramener(ia) {
  for (const n of ia.flotte) {
    if (!n.garrison.length || n.escale || n.passerelle || enMission(ia, n)) continue;
    ia.world.transport.debarquer(n);
    return;
  }
}

/** Ceux d'outre-mer n'ont pas de camp où rentrer : au repos, ils marchent sur ce qu'il reste à prendre là où ils sont — ou reprennent la mer. */
function relancer(ia) {
  const { world, mer } = ia, { map } = world;
  if (!ia.terre || !mer.traverse || world.time < mer.relance) return;
  const enOperation = new Set(ia.debarquement ? ia.debarquement.navires.flatMap((n) => n.troupes) : []);
  const oisifs = ia.army.filter((u) => ia.auLoin.has(u.id) && !enOperation.has(u.id) && !u.garrisonedIn && !u.passage && u.state === STATE.IDLE);
  if (oisifs.length === 0) return;
  mer.relance = world.time + 5;
  const la = terreDe(map, [caseDe(oisifs[0].y) * map.w + caseDe(oisifs[0].x)]), troupe = oisifs.filter((u) => la[caseDe(u.y) * map.w + caseDe(u.x)] >= 0);
  if (troupe.length === 0) return;
  const index = ia.adversaireVise(), chef = troupe[0];
  const plusProche = (liste) => liste.reduce((a, b) => (!a || dist2(chef.x, chef.y, b.x, b.y) < dist2(chef.x, chef.y, a.x, a.y) ? b : a), null);
  const cible = plusProche(world.buildings.filter((b) => !b.dead && b.playerIndex === index && !b.def.rempart && touche(map, la, b)))
    || plusProche(world.units.filter((u) => !u.dead && !u.isAnimal && !u.def.naval && !u.garrisonedIn && u.playerIndex === index && touche(map, la, u)));
  if (cible) { ia.marcherSur(troupe, cible); return; }
  const ailleurs = !ia.debarquement && ia.pickAttackTarget(troupe);
  if (ailleurs) ia.debarquement = operation(ia, troupe, ailleurs, 0);
}

/** Sans Centre-Ville, coupé de l'adversaire : les derniers soldats prennent la mer s'il reste un navire. Vrai s'ils partent. */
export function dernierVoyage(ia, troupe, cible) {
  if (!carteDeMer(ia) || ia.debarquement || troupe.length === 0) return false;
  const { map } = ia.world, u = troupe[0];
  if (touche(map, terreDe(map, [caseDe(u.y) * map.w + caseDe(u.x)]), cible)) return false;
  ia.debarquement = operation(ia, troupe, cible, 0);
  return !!ia.debarquement;
}

/** Le joueur voit venir les voiles : on le lui dit une fois par traversée, quand un navire chargé entre dans ce qu'il voit — jamais avant. */
function prevenir(ia, op) {
  const { world } = ia;
  if (op.vu || world.allies(world.humanIndex, ia.index)) return;
  if (!op.navires.some(({ id }) => { const n = world.byId.get(id); return n.garrison.length > 0 && world.isVisible(n.x, n.y); })) return;
  op.vu = true;
  ia.annoncerLesVoiles();
}
