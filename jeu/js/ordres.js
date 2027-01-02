// ---------------------------------------------------------------------------
// Les ordres des joueurs, sous une forme qui se transmet.
//
// Une partie est une simulation à pas fixe et à graine (js/game.js) : deux
// appareils qui partent des mêmes options et appliquent les mêmes ordres aux
// mêmes pas obtiennent le même monde, à l'unité près. Jouer à plusieurs, c'est
// donc échanger des ORDRES, jamais des états — et un serveur qui fait foi n'a
// qu'à rejouer le journal pour vérifier une partie.
//
// Ce module fixe ce vocabulaire. Un ordre est un objet JSON : sa `place` (qui
// le donne), son `type`, et rien d'autre que des identifiants d'unités ou de
// bâtiments, des noms de types et des nombres. `executer(world, ordre)`
// l'applique après avoir vérifié que cette place a le droit de le donner : on
// ne commande que ses propres troupes, on ne forme que dans ses bâtiments.
//
// Qui tient une place est dit à la partie (World, option `places`) :
//   'local'      — le joueur de l'appareil. Tout ce qu'il touche devient un
//                  ordre, et passe par un seul guichet (js/guichet.js) : seul,
//                  l'ordre s'exécute aussitôt ; en ligne, il part au relais et
//                  revient à tous au même pas ;
//   'ordinateur' — animé par le monde lui-même, sans ordres ;
//   'distant'    — un joueur d'un autre appareil : personne ne joue pour lui
//                  ici, ses ordres arrivent par executer(), au pas convenu.
// Les trois façons de jouer à 2 contre 2 ne diffèrent que par ces places :
//   le joueur et un ordinateur contre deux ordinateurs
//                                  ['local', 'ordinateur', 'ordinateur', 'ordinateur'] ;
//   le joueur et un ami contre deux ordinateurs
//                                  ['local', 'distant', 'ordinateur', 'ordinateur'] ;
//   deux joueurs contre deux joueurs
//                                  ['local', 'distant', 'distant', 'distant'].
// Les règles (équipes, vue partagée, victoire, scores) ne regardent jamais qui
// tient une place. La forme de chaque ordre est dans js/ordres-forme.js.
// ---------------------------------------------------------------------------

import { UNIT_TYPES, BUILDING_TYPES, TECHS, STANCES, TILE } from './config.js';
import { ORDRES, CASES_MAX } from './ordres-forme.js';
import { partsLisibles } from './parts.js';

export { ORDRES };

const fini = (v) => typeof v === 'number' && Number.isFinite(v);

/** Les entités vivantes que cette place possède, parmi ces identifiants. */
function lesSiennes(world, place, ids, sorte) {
  if (!Array.isArray(ids)) return [];
  const vues = new Set();
  const out = [];
  for (const id of ids) {
    const e = world.byId.get(id);
    if (!e || e.dead || e.playerIndex !== place || e.kind !== sorte || vues.has(id)) continue;
    vues.add(id);
    out.push(e);
  }
  return out;
}

/**
 * Applique un ordre au monde. Rend `{ ok: true, effet }`, ou `{ ok: false, raison }` quand il est mal formé ou que la place n'a
 * pas le droit de le donner — le monde n'est alors pas touché. Un ordre permis mais sans effet (plus assez de ressources,
 * emplacement pris entre-temps) est « ok » : c'est le monde qui tranche. `effet` : ce que la fonction du monde a rendu, dont
 * l'interface tire ses messages.
 */
export function executer(world, ordre) {
  const refus = (raison) => ({ ok: false, raison }), fait = (effet) => ({ ok: true, effet });
  if (!ordre || typeof ordre !== 'object') return refus('ordre illisible');
  const place = ordre.place;
  const joueur = world.players[place];
  if (!Number.isInteger(place) || !joueur) return refus('place inconnue');
  if (world.gameOver) return refus('partie finie');
  if (!Object.prototype.hasOwnProperty.call(ORDRES, ordre.type)) return refus('type inconnu');
  // (En ligne, une place rendue à l'ordinateur n'écoute plus personne.)
  if (world.enLigne && world.places[place].controle === 'ordinateur') return refus('place tenue par l’ordinateur');
  const batimentDe = (id) => {
    const b = world.byId.get(id);
    return b && !b.dead && b.kind === 'building' && b.playerIndex === place ? b : null;
  };
  const batiment = () => batimentDe(ordre.batiment);
  const unites = () => lesSiennes(world, place, ordre.unites, 'unit');
  // (Un point venu du réseau reste sur la carte.)
  const surLaCarte = (v, cote) => (world.enLigne ? Math.min(Math.max(v, 0), cote * TILE - 1) : v);
  const X = () => surLaCarte(ordre.x, world.map.w), Y = () => surLaCarte(ordre.y, world.map.h);
  // Ce que l'ordre vise : l'interface l'a reconnu sous le doigt, et l'a dit. `undefined` : personne n'a rien dit, le monde devine
  // d'après le point — jamais en ligne, où l'image d'un appareil n'est pas celle d'un autre.
  const vise = () => {
    if (ordre.cible === undefined) return world.enLigne ? null : undefined;
    const e = ordre.cible === null ? null : world.byId.get(ordre.cible);
    return e && !e.dead && !e.garrisonedIn && (!world.enLigne || seVoit(world, place, e)) ? e : null;
  };

  switch (ordre.type) {
    case 'aller': {
      const siennes = unites();
      if (!siennes.length || !fini(ordre.x) || !fini(ordre.y)) return refus('rien à déplacer');
      return fait(world.commandUnits(siennes, X(), Y(), { cible: vise(), tolerance: ordre.tolerance, aggressive: !!ordre.agressif, garde: !!ordre.garde }));
    }
    case 'marche': {
      const siennes = unites();
      if (!siennes.length || !fini(ordre.x) || !fini(ordre.y)) return refus('rien à déplacer');
      return fait(world.formationMove(siennes, X(), Y(), true));
    }
    case 'arreter': {
      const siennes = unites();
      if (!siennes.length) return refus('rien à arrêter');
      for (const u of siennes) u.stop();
      return fait(siennes.length);
    }
    case 'attitude': {
      const siennes = unites();
      if (!siennes.length || !Object.hasOwn(STANCES, ordre.attitude)) return refus('attitude inconnue');
      return fait(world.setStance(siennes, ordre.attitude));
    }
    case 'abriter': {
      const siennes = unites(), b = batiment();
      if (!siennes.length || !b) return refus('abri inconnu');
      return fait(world.garrisonUnits(siennes, b));
    }
    case 'liberer': {
      const b = batiment();
      return b ? fait(world.releaseGarrison(b)) : refus('bâtiment inconnu');
    }
    case 'cloche':
      return fait(world.ringTownBell(place));
    case 'embarquer': {
      const siennes = unites(), [navire] = lesSiennes(world, place, [ordre.navire], 'unit');
      if (!siennes.length || !navire || !navire.def.transport) return refus('navire inconnu');
      return fait(world.transport.embarquer(siennes, navire));
    }
    case 'appeler':
    case 'debarquer': {
      const navires = lesSiennes(world, place, ordre.navires, 'unit').filter((n) => n.def.transport);
      if (!navires.length) return refus('navire inconnu');
      let n = 0;
      for (const navire of navires) n += ordre.type === 'appeler' ? world.transport.appeler(navire) : world.transport.debarquer(navire) ? navire.garrison.length : 0;
      return fait(n);
    }
    case 'renvoyer': {
      const siennes = unites();
      if (!siennes.length) return refus('troupes inconnues');
      for (const u of siennes) world.killEntity(u, null, false);
      return fait(siennes.length);
    }
    case 'affecter': {
      const [v] = lesSiennes(world, place, [ordre.unite], 'unit');
      if (!v || !v.isVillager || typeof ordre.ressource !== 'string') return refus('ouvrier inconnu');
      return fait(world.assignVillager(v, ordre.ressource));
    }
    case 'renfort': {
      const [v] = lesSiennes(world, place, [ordre.unite], 'unit');
      if (!v || !v.isVillager) return refus('ouvrier inconnu');
      return fait(world.assignBuilder(v, lesSiennes(world, place, ordre.chantiers, 'building')));
    }
    case 'repartition':
      if (ordre.parts !== null && !partsLisibles(ordre.parts)) return refus('parts illisibles');
      return fait(world.repartirOuvriers(place, ordre.parts));
    case 'ouvriersAuto':
      joueur.autoWorkers = !!ordre.oui;
      return fait(joueur.autoWorkers);
    case 'former': {
      const b = batiment();
      if (!b || !Object.hasOwn(UNIT_TYPES, ordre.troupe) || (world.enLigne && !sortDIci(b, ordre.troupe))) return refus('bâtiment ou troupe inconnus');
      return fait(world.trainUnit(b, ordre.troupe));
    }
    case 'annulerFile': {
      const b = batiment();
      if (!b || !Number.isInteger(ordre.rang)) return refus('file inconnue');
      // (Le temps que l'ordre arrive, la file a pu avancer d'un cran : on retire ce que le joueur a touché, pas son voisin.)
      let rang = ordre.rang;
      if (ordre.quoi !== undefined) while (rang >= 0 && (!b.queue[rang] || b.queue[rang].id !== ordre.quoi)) rang--;
      if (rang < 0) return fait(false);
      world.cancelProduction(b, rang);
      return fait(true);
    }
    case 'age': {
      const b = batiment();
      return b ? fait(world.advanceAge(b)) : refus('bâtiment inconnu');
    }
    case 'recherche': {
      const b = batiment();
      if (!b || !Object.hasOwn(TECHS, ordre.tech) || (world.enLigne && !sEtudieIci(b, ordre.tech))) return refus('bâtiment ou recherche inconnus');
      return fait(world.researchTech(b, ordre.tech));
    }
    case 'ralliement': {
      const b = batiment();
      if (!b || !fini(ordre.x) || !fini(ordre.y)) return refus('ralliement illisible');
      const cible = vise();
      return fait(world.setRally(b, X(), Y(), cible && cible.playerIndex !== place ? null : cible));
    }
    case 'batir': {
      if (!Object.hasOwn(BUILDING_TYPES, ordre.batiment) || !Number.isInteger(ordre.tx) || !Number.isInteger(ordre.ty)) return refus('chantier illisible');
      return fait(world.placeBuilding(place, ordre.batiment, ordre.tx, ordre.ty, unites()));
    }
    case 'rempart': {
      const lire = (liste) => (Array.isArray(liste) && liste.length <= CASES_MAX
        && liste.every((c) => Array.isArray(c) && Number.isInteger(c[0]) && Number.isInteger(c[1])) ? liste.map(([tx, ty]) => ({ tx, ty })) : null);
      const cases = lire(ordre.cases || []), portails = lire(ordre.portails || []);
      if (!cases || !portails || !(cases.length + portails.length)) return refus('ligne illisible');
      return fait(world.remparts.poser(place, cases, portails, unites()));
    }
    case 'verrou': {
      const b = batiment();
      if (!b || !b.def.portail) return refus('portail inconnu');
      return fait(world.remparts.verrouiller(b, !!ordre.ferme));
    }
    case 'annulerChantier': {
      const b = batiment();
      if (!b) return refus('chantier inconnu');
      return fait(b.def.rempart ? world.remparts.annulerLigne(b) : world.cancelConstruction(b));
    }
    case 'raser': {
      const b = batiment();
      return b && b.complete ? fait(world.raserBatiment(b)) : refus('bâtiment inconnu');
    }
    case 'consigne':
      return world.consigner(place, ordre.allie, ordre.consigne, ordre.x, ordre.y) ? fait(true) : refus('consigne refusée');
    case 'pouvoir': {
      const deux = ordre.x2 !== undefined && ordre.x2 !== null;
      if (ordre.geste !== 'rage' && (!fini(ordre.x) || !fini(ordre.y) || (deux && (!fini(ordre.x2) || !fini(ordre.y2))))) return refus('pouvoir illisible');
      return world.pouvoirs.lancer(place, ordre.geste, ordre.x || 0, ordre.y || 0, deux ? ordre.x2 : null, deux ? ordre.y2 : null) ? fait(true) : refus('pouvoir refusé');
    }
    case 'quitter':
      return fait(world.enLigne ? world.quitter(place) : world.resign(place));
    default:
      return refus('type inconnu');
  }
}

/** Ce camp voit-il cette entité — ne serait-ce qu'une case d'un bâtiment ? */
export function seVoit(world, place, e) {
  if (world.allies(e.playerIndex, place)) return true;
  if (e.kind !== 'building') return world.voit(place, e.x, e.y);
  for (let y = e.ty; y < e.ty + e.size; y++) for (let x = e.tx; x < e.tx + e.size; x++) if (world.voit(place, (x + 0.5) * TILE, (y + 0.5) * TILE)) return true;
  return false;
}

// Cette troupe se forme-t-elle dans ce bâtiment, cette recherche s'y fait-elle ? (L'interface ne montre que les bons boutons ; le réseau, lui, peut dire n'importe quoi.)
const sortDIci = (b, troupe) => (b.def.trains || []).includes(troupe);
const sEtudieIci = (b, tech) => (b.def.techs || []).includes(tech) || (b.type === 'towncenter' && tech === 'wheelbarrow');

/**
 * Le journal d'une partie : ses ordres, rangés par pas de simulation. C'est ce
 * qu'un serveur garde et relaie, et ce qui suffit à refaire la partie.
 */
export class Journal {
  constructor(ordres = []) {
    this.parPas = new Map();
    for (const o of ordres) this.noter(o.pas, o);
  }

  /** Inscrit un ordre au pas dit. */
  noter(pas, ordre) {
    if (!this.parPas.has(pas)) this.parPas.set(pas, []);
    this.parPas.get(pas).push({ ...ordre, pas });
  }

  /** Les ordres de ce pas, dans l'ordre où ils ont été inscrits. */
  du(pas) { return this.parPas.get(pas) || []; }

  /** Tout le journal, à plat, dans l'ordre des pas : ce qui se transmet. */
  aPlat() {
    return [...this.parPas.keys()].sort((a, b) => a - b).flatMap((pas) => this.parPas.get(pas));
  }
}

/**
 * Fait avancer un monde de `pas` pas en lui appliquant, avant chacun, les
 * ordres que le journal porte pour lui. `depuis` : le numéro du premier pas.
 * Rend le nombre d'ordres refusés.
 */
export function avancer(world, journal, pas, depuis = 0, dt = 1 / 20) {
  let refuses = 0;
  for (let i = 0; i < pas && !world.gameOver; i++) {
    for (const ordre of journal.du(depuis + i)) if (!executer(world, ordre).ok) refuses++;
    world.update(dt);
  }
  return refuses;
}
