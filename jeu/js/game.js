// ---------------------------------------------------------------------------
// Le monde : état de la partie, ordres, économie, combat, brouillard, victoire.
// Ce module est volontairement « sans navigateur » : il tourne aussi en Node,
// ce qui permet de tester la simulation sans rendu (voir test/simulation.test.js).
// ---------------------------------------------------------------------------

import { aspectDe } from './betes.js';
import {
  TILE, TICKS_PER_SECOND, POP_MAX, AGES, UNIT_TYPES, BUILDING_TYPES, TECHS,
  START_RESOURCES, MAP_SIZES, RELIEFS, DEFAULT_RELIEF, CLIMATS, DEFAULT_CLIMAT, DIFFICULTIES, PLAYER_COLORS, COULEURS_EQUIPES, GAME_MODES, DEFAULT_MODE,
  DEFAULT_CIV, estMilitaire, CIVILISATIONS, civDe, nomDe, ficheDe, troupeDe,
} from './config.js';
import { adoucir, cranLu, recolteDuCran } from './adversaire.js';
import { rivalConnu, caractereDuRival, ficheDuRival } from './rivaux.js';
import { Scenario, refDeScenario, scenarioDe, formatDe, interditesDe } from './scenarios.js';
import { GameMap, BLOCK, TERRAIN } from './map.js';
import { dresserLaMer, bancPres, capDuPort } from './mer.js';
import { carteLue } from './carte-dessinee.js';
import { BUDGET_DE_CHEMIN, PathFinder } from './pathfinding.js';
import { Unit, Animal, Building, Projectile, STATE, computeDamage } from './entities.js';
import { SpatialGrid, RNG, dist, dist2, canAfford, payCost, clamp } from './utils.js';
import { AIPlayer } from './ai.js';
import { Remparts } from './remparts.js';
import { Debords } from './debords.js';
import { Transport } from './transport.js';
import { Formation } from './formation.js';
import { Pouvoirs, POUVOIRS, POUSSIERE } from './pouvoirs.js';
import { Glace } from './glace.js';
import { Ossements } from './ossements.js';
import { PROGRESSION } from './progression-config.js';
import { definitionAuNiveau } from './progression.js';
import { txt } from './langue.js';
import { repartir, tenirLesParts } from './parts.js';
import { atan2, carre, cos, hypot, sin } from './calcul.js';

const PATHS_PER_TICK = 10;
const FOG_INTERVAL = 0.25;
/** Kazéens : tant de secondes sans frapper, et le sabre est rentré au fourreau — le coup d'après porte bien plus fort (World.premierCoup). */
export const FOURREAU = 8;
/** Ce que le poison des Océlans ôte par seconde, en points de vie (World.empoisonner). */
export const VENIN = 1;
/** La plus longue vue d'une troupe, en pixels : rayon où chercher qui voit un camarade frappé. */
const VUE_MAX = Math.max(...Object.values(UNIT_TYPES).map((d) => d.los || 0)) * TILE;

/** Ce que vaut une troupe ou un bâtiment au score : son prix, toutes ressources confondues. (`paire` : à combien elles se partagent ce prix.) */
function valeurDe(def) {
  let v = 0;
  for (const k in def.cost) v += def.cost[k];
  return v / (def.paire || 1);
}

/**
 * Les niveaux de troupes d'un camp, tels qu'une partie les reçoit : type →
 * niveau, et seulement ceux au-dessus de 1. Tout le reste (type inconnu, valeur
 * illisible) est au niveau 1, c'est-à-dire absent.
 */
function niveauxLus(donnes) {
  const niveaux = {};
  if (!donnes || typeof donnes !== 'object') return niveaux;
  for (const type of Object.keys(UNIT_TYPES)) {
    const n = Math.floor(donnes[type]);
    if (n > 1) niveaux[type] = Math.min(n, PROGRESSION.niveauMax);
  }
  return niveaux;
}

/**
 * Une liste de troupes donnée à une partie (interdites, en plus) : les types
 * que le jeu connaît, sans l'ouvrier ni les animaux. Tout le reste — liste
 * illisible, type inconnu — est ignoré.
 */
/** Combien d'exemplaires de la troupe une partie d'essai pose au départ. */
export const ESSAI_NOMBRE = 3;
/** Ce que le bac à sable change au format : tous les âges ouverts, des réserves pleines, de la place, et pas d'heure. */
const BAC_A_SABLE = { startAge: AGES.length - 1, resources: { food: 20000, wood: 20000, gold: 20000 }, popMax: 100, popStart: 40, villagers: 8, batimentsDeDepart: [], timeLimit: 0, townCenterHp: 1 };

function troupesLues(liste) {
  const connue = (type) => typeof type === 'string' && Object.prototype.hasOwnProperty.call(UNIT_TYPES, type)
    && UNIT_TYPES[type].class !== 'villager' && UNIT_TYPES[type].class !== 'animal';
  return new Set(Array.isArray(liste) ? liste.filter(connue) : []);
}

function makePlayer(index, name, isAI, civ = DEFAULT_CIV) {
  return {
    index, name, isAI,
    // La civilisation : ce que l'on voit et ce que l'interface nomme (voir CIVILISATIONS).
    civ,
    // Les niveaux de ses troupes (voir World.defTroupe) : vide, tout est au
    // niveau 1 et la partie est celle de config.js. `defs` : les définitions
    // déjà calculées, une par type amélioré.
    niveaux: {},
    defs: {},
    // Les troupes que ce camp ne peut pas former : celles qu'il n'a pas encore
    // débloquées (voir canTrain). Vide, tout se forme comme avant.
    interdites: new Set(),
    // Les troupes que ce camp AJOUTE à ce que son intelligence artificielle
    // forme d'habitude (voir AIPlayer.manageMilitary) : les trois des ligues 6
    // à 8, qu'elle ne forme jamais d'elle-même. Vide, elle forme ce qu'elle a
    // toujours formé. Sans effet pour qui joue à la main : il forme ce qu'il veut.
    enPlus: new Set(),
    // Réaffectation automatique des villageois quand un gisement s'épuise.
    // Toujours active pour l'IA ; côté joueur c'est un choix, désactivé par
    // défaut : les ouvriers sont affectés à la main.
    autoWorkers: isAI,
    color: PLAYER_COLORS[index % PLAYER_COLORS.length],
    resources: { ...START_RESOURCES },
    pop: 0,
    popCap: 0,
    age: 0,
    ageProgress: null,
    techs: new Set(),
    defeated: false,
    // (Les neuf derniers sont affaire de peuple : ses traits de départ, puis sa technologie — voir CIVILISATIONS.)
    mods: {
      attackMelee: 0, attackPierce: 0, meleeArmor: 0, pierceArmor: 0,
      villagerSpeed: 1, villagerCarry: 0, range: 0, gatherRate: 1,
      porteeDesTours: 0, vieDesBatiments: 100, construction: 100, formation: 100, vieInfanterie: 0, vitesseArmee: 100, rage: 0, chaine: 0, perceArmure: 0,
      ...(CIVILISATIONS[civDe(civ)].mods || {}),
    },
    // `destroyed` : le prix cumulé des troupes et bâtiments adverses abattus (voir detailScore).
    stats: { gathered: { food: 0, wood: 0, gold: 0 }, trained: 0, lost: 0, built: 0, killed: 0, destroyed: 0 },
    // Les cases que ses unités évitent, une valeur par case (0 : libre, 1 : à
    // éviter, 2 : battue par un bâtiment ennemi qui tire). Tenu par son IA
    // (voir AIPlayer.releverZones) ; le joueur humain n'en a pas, ses unités
    // vont où il les envoie.
    zoneEvitee: null,
  };
}

export class World {
  constructor(options = {}) {
    this.nextId = 1;            // identifiants d'entités, propres à cette partie
    // Les identifiants des réglages sont conservés tels quels : une sauvegarde
    // doit pouvoir recréer exactement le même monde (voir save.js).
    // Un scénario (js/scenarios.js) : une partie écrite d'avance. Il emprunte un format, en change ce qu'il veut,
    // et peut avoir son but à lui. Sans scénario, la partie est celle d'avant, au pas près.
    const refScenario = refDeScenario(options.scenario);
    const scenario = refScenario ? scenarioDe(refScenario) : null;
    this.modeId = scenario ? scenario.base : GAME_MODES[options.mode] ? options.mode : DEFAULT_MODE;
    this.mode = scenario ? formatDe(scenario) : GAME_MODES[this.modeId];
    // La partie guidée (js/guide.js) se joue sans chronomètre : le format reste le sien, moins sa limite de temps.
    this.tutoriel = !!options.tutoriel;
    // Le rival d'une partie classée (js/rivaux.js) : son nom pour l'adversaire, son caractère pour l'ordinateur.
    // Sans rival, l'ordinateur joue comme il a toujours joué.
    this.rival = typeof options.rival === 'string' && rivalConnu(options.rival) && !GAME_MODES[this.modeId].equipes && !scenario ? options.rival : null;
    if (this.tutoriel) this.mode = { ...this.mode, timeLimit: 0 };
    // Une carte dessinée par le joueur (js/atelier.js) : elle dit le terrain, ce qu'il porte, les deux camps, la taille et le
    // climat. À deux camps seulement, et sans positions à prendre : le jeu les pose sur la ligne du milieu, qu'il a pu noyer.
    const dessin = !scenario && !this.mode.equipes && !this.mode.positions ? carteLue(options.carte) : null;
    this.carte = dessin ? options.carte : null;
    if (dessin) options = { ...options, mapSize: dessin.taille, climat: dessin.climat };
    // Le bac à sable : la carte pour soi seul — personne en face, tous les âges, des réserves, et rien qui finisse la partie.
    this.bacASable = !!options.bacASable && !scenario && !this.mode.equipes;
    if (this.bacASable) this.mode = { ...this.mode, ...BAC_A_SABLE };
    // (L'atelier : un monde sans partie, dont on ne voit que la carte.)
    this.atelier = !!options.atelier;
    this.mapSizeId = MAP_SIZES[options.mapSize] ? options.mapSize : this.mode.mapSize;
    this.difficultyId = DIFFICULTIES[options.difficulty] ? options.difficulty : 'normal';
    const mapSize = MAP_SIZES[this.mapSizeId];
    this.popMax = this.mode.popMax || POP_MAX;
    this.seed = options.seed || Math.floor(Math.random() * 1e9);
    this.rng = new RNG(this.seed);
    // Les places de la partie. Le format dit combien, et l'équipe de chacune
    // (deux places, chacune son équipe, s'il n'en dit rien) ; la partie dit qui
    // tient chaque place — option `places`, une par place :
    //   'local'      le joueur de cet appareil (une seule place : `humanIndex`) ;
    //   'ordinateur' un ordinateur, que le monde anime lui-même ;
    //   'distant'    un joueur d'un autre appareil : personne ici ne joue pour
    //                lui, ses ordres arriveront par le réseau (js/ordres.js).
    // Par défaut : la place 0 au joueur, les autres à l'ordinateur. Les règles
    // ne regardent jamais qui tient une place : alliés, vue partagée, victoire
    // et scores ne dépendent que des équipes.
    const equipes = Array.isArray(this.mode.equipes) ? this.mode.equipes : [0, 1];
    // (Un scénario sans adversaire qui bâtit : personne ne tient la place d'en face, ses vagues y entrent toutes seules.)
    const tenues = this.bacASable || (scenario && scenario.adversaire === 'aucun') ? ['local', 'distant'] : Array.isArray(options.places) ? options.places : [];
    this.places = equipes.map((equipe, i) => ({
      equipe, controle: ['local', 'ordinateur', 'distant'].includes(tenues[i]) ? tenues[i] : (i === 0 ? 'local' : 'ordinateur'),
    }));
    this.parEquipes = equipes.length > 2;
    // Une partie entre joueurs, chacun sur son appareil (js/en-ligne.js) : tous y font le même monde. Rien n'y dépend donc de
    // qui la regarde, et les règles sont les mêmes pour chaque humain — sans niveaux, ni aide, ni troupe à débloquer.
    this.enLigne = !!options.enLigne;
    // Le relief : des terres et leurs lacs, ou une côte (RELIEFS, js/config.js). Les positions à prendre se posent sur la ligne
    // du milieu, que la mer couperait : ce format et les scénarios gardent les terres.
    this.reliefId = !scenario && !this.mode.positions && Object.hasOwn(RELIEFS, options.relief || '') ? options.relief : DEFAULT_RELIEF;
    this.map = new GameMap(mapSize.tiles, dessin ? dessin.graine : this.seed, equipes.length, this.reliefId, dessin);
    if (dessin) this.reliefId = this.map.relief;
    // Le climat ne change que ce qu'on voit (js/climats.js) : la même graine donne la même carte sous tous.
    this.climatId = Object.hasOwn(CLIMATS, options.climat || '') ? options.climat : DEFAULT_CLIMAT;
    this.scenario = null;       // posé plus bas, une fois le joueur de cet appareil connu
    // Format « Prise de positions » : la carte est aménagée avant tout le reste,
    // partie neuve ou rechargée (voir GameMap.amenagerPositions). Une position :
    //   camp    : qui la tient (-1 : personne) ;
    //   preneur : qui est en train de la prendre (-1 : personne) ;
    //   prise   : depuis combien de pas de simulation ;
    //   presents: les soldats de chaque camp dans son cercle, au dernier pas.
    const reglage = this.mode.positions;
    this.positions = reglage
      ? this.map.amenagerPositions(reglage.nombre).map((p, id) => ({
        id, tx: p.tx, ty: p.ty, x: p.tx * TILE + TILE / 2, y: p.ty * TILE + TILE / 2,
        camp: -1, preneur: -1, prise: 0, presents: [0, 0],
      }))
      : [];
    this.pasDePoints = 0;       // pas de simulation écoulés depuis le dernier point distribué
    this.pathfinder = new PathFinder(this.map);
    // La mer (js/mer.js), dressée une fois la carte finie : les navires y ont leurs cartes, et leurs chemins.
    dresserLaMer(this.map);
    this.remparts = new Remparts(this);   // murs et portails (js/remparts.js)
    this.debords = new Debords(this);     // les cases où un bâtiment dépasse de son emprise (js/debords.js)
    this.transport = new Transport(this);   // les troupes à bord des navires (js/transport.js)
    this.formation = new Formation(this);   // l'ordre de bataille des groupes (js/formation.js)
    this.glace = new Glace(this);           // l'eau prise par un Grand Gel (js/glace.js)
    this.ossements = new Ossements(this);   // ce que laissent les squelettes des Sans-Repos (js/ossements.js)
    this.chemins = { mer: new PathFinder(this.map.mer), large: new PathFinder(this.map.large), haute: new PathFinder(this.map.haute), ciel: new PathFinder(this.map.ciel) };
    // De combien l'adversaire lève le pied (js/adversaire.js) ; au cran zéro, la partie est celle d'avant.
    this.adouci = cranLu(options.adouci);
    this.difficulty = adoucir(DIFFICULTIES[this.difficultyId], this.adouci);
    this.time = 0;
    this.entities = [];
    this.units = [];
    this.buildings = [];
    this.projectiles = [];
    this.byId = new Map();
    this.grid = new SpatialGrid(this.map.pixelWidth, this.map.pixelHeight, 64);
    this.pathQueue = [];
    this.events = [];
    this.effects = [];
    this.gameOver = null;      // {winner, reason}
    this.fogTimer = 0;
    this.popWarnCooldown = 0;
    // Le joueur de cet appareil : la première place « locale » (la place 0 s'il n'y en a pas — une partie entre ordinateurs).
    this.humanIndex = Math.max(0, this.places.findIndex((p) => p.controle === 'local'));

    const civs = Array.isArray(options.civs) ? options.civs : [];
    if (!this.parEquipes) {
      this.players = [
        makePlayer(0, options.playerName || txt('Vous'), false, civDe(civs[0])),
        makePlayer(1, this.rival ? ficheDuRival(this.rival).nom : txt('Adversaire'), !this.enLigne || this.places[1].controle === 'ordinateur', civDe(civs[1])),
      ];
      if (!this.enLigne || this.ordinateurDEnFace(1)) this.players[1].mods.gatherRate = this.difficulty.gatherBonus;
    } else {
      // Par équipes : un nom et une couleur par place. Un allié sans peuple dit
      // prend celui du joueur ; un adversaire, celui du premier adversaire.
      const moi = this.places[this.humanIndex].equipe;
      let allies = 0, adversaires = 0;
      this.players = this.places.map((place, i) => {
        const dela = place.equipe === moi;
        const nom = i === this.humanIndex ? (options.playerName || txt('Vous')) : dela ? txt`Allié${++allies > 1 ? ' ' + allies : ''}` : txt`Adversaire ${++adversaires}`;
        const premier = this.places.findIndex((p) => (p.equipe === moi) === dela);
        const joueur = makePlayer(i, nom, place.controle === 'ordinateur', civDe(civs[i] || civs[premier]));
        joueur.color = COULEURS_EQUIPES[i % COULEURS_EQUIPES.length];
        // (La difficulté règle la récolte des ordinateurs d'en face, pas celle d'un allié.)
        if (this.ordinateurDEnFace(i)) joueur.mods.gatherRate = this.difficulty.gatherBonus;
        return joueur;
      });
    }
    this.players.forEach((joueur, i) => { joueur.equipe = this.places[i].equipe; });
    if (this.enLigne && Array.isArray(options.noms)) this.players.forEach((joueur, i) => { if (options.noms[i]) joueur.name = String(options.noms[i]).slice(0, 24); });
    // (Prise de positions : les points de chaque camp, rangés avec ses statistiques — la sauvegarde les garde sans rien de plus.)
    if (this.positions.length) for (const joueur of this.players) joueur.stats.positions = 0;
    const niveaux = Array.isArray(options.niveaux) ? options.niveaux : [];
    this.players.forEach((joueur, i) => { joueur.niveaux = niveauxLus(niveaux[i]); });
    // Les troupes à débloquer : jamais l'ouvrier, sans lui il n'y a pas de partie.
    const interdites = Array.isArray(options.troupesInterdites) ? options.troupesInterdites : [];
    this.players.forEach((joueur, i) => { joueur.interdites = troupesLues(interdites[i]); });
    // (Une règle de scénario vaut pour les deux camps : ce qu'elle interdit s'ajoute à ce que chacun n'a pas débloqué.)
    // (Le jeu sait les distinguer : « à débloquer » pour les unes, « la règle l'interdit » pour les autres — voir canTrain.)
    this.interditesParLaRegle = new Set(scenario ? interditesDe(scenario) : []);
    for (const joueur of this.players) for (const type of this.interditesParLaRegle) joueur.interdites.add(type);
    // Les troupes en plus : celles que la partie permet à l'ordinateur de former
    // au-delà de son ordinaire. Une troupe à la fois interdite et en plus reste
    // interdite (voir canTrain).
    const enPlus = Array.isArray(options.troupesEnPlus) ? options.troupesEnPlus : [];
    this.players.forEach((joueur, i) => { joueur.enPlus = troupesLues(enPlus[i]); });
    // La force de l'ordinateur en partie classée suit la ligue : sa récolte
    // peut être donnée à part de sa difficulté (voir PROGRESSION.echelle).
    if (options.recolteAdverse > 0) this.players[1].mods.gatherRate = (options.recolteAdverse * recolteDuCran(this.adouci)) / 100;
    // (Et ses casernes, quand la difficulté les ralentit — celles de l'autre bord, jamais celles d'un allié.)
    const casernes = this.difficulty.formation || 100;
    if (casernes !== 100) this.places.forEach((place, i) => {
      if (this.ordinateurDEnFace(i)) this.players[i].mods.formation = Math.round((this.players[i].mods.formation * casernes) / 100);
    });
    // Partie d'essai : trois exemplaires de cette troupe attendent le joueur
    // près de son centre (voir setupStartingPositions). Jamais l'ouvrier. Leurs
    // places de population sont offertes (recomputePopulation) : sans cela le
    // joueur partirait au plafond, sans pouvoir former un ouvrier.
    this.essai = UNIT_TYPES[options.essai] && options.essai !== 'villager' ? options.essai : null;
    this.placesOffertes = this.essai ? ESSAI_NOMBRE * (UNIT_TYPES[this.essai].pop || 1) : 0;
    // « La nature » : le camp des animaux sauvages, qui n'est pas un joueur.
    this.gaia = makePlayer(-1, 'Nature', false);
    this.gaia.color = { main: '#8b7d66', light: '#c2b59f', dark: '#5c5142', name: 'Nature' };

    // Le pouvoir de chaque peuple (js/pouvoirs.js), et ses puits sur la carte. La partie guidée s'en passe : elle montre
    // d'abord comment on joue. `pouvoirs: false` rend la partie d'avant, au pas près — c'est ainsi qu'on les mesure.
    this.pouvoirs = new Pouvoirs(this, this.tutoriel || this.atelier ? false : options.pouvoirs ?? true);

    this.fog = this.createFog();
    // En ligne, le brouillard compte dans les règles (où l'on peut bâtir, viser un pouvoir) : chaque appareil tient donc celui
    // de chaque équipe où joue quelqu'un, et n'en montre qu'un, le sien (`fog`).
    this.brouillards = null;
    if (this.enLigne) {
      this.brouillards = [];
      for (const p of this.places) if (p.controle !== 'ordinateur') this.brouillards[p.equipe] ||= this.createFog();
      this.fog = this.brouillards[this.places[this.humanIndex].equipe] ||= this.fog;
    }
    this.ais = [];
    // (Le scénario se pose sur la carte encore neuve : ses portes ne dépendent que d'elle — partie neuve ou reprise.)
    if (scenario) this.scenario = new Scenario(this, refScenario, scenario);

    // Reprise d'une partie : le contenu du monde vient de la sauvegarde, pas
    // d'une mise en place neuve.
    if (options.restoring) return;
    if (!this.atelier) this.setupStartingPositions();
    this.updateFog(true);
  }

  /**
   * La définition d'une troupe pour un camp : celle de config.js, portée au
   * niveau que ce camp a atteint pour elle (js/progression.js). Au niveau 1,
   * et pour la nature, c'est l'objet de config.js lui-même : rien ne change.
   */
  defTroupe(type, playerIndex) {
    const joueur = this.players[playerIndex];
    // (Son peuple d'abord : il peut changer la vitesse d'une troupe, ou sa façon de frapper — troupeDe, js/config.js.)
    const base = joueur ? troupeDe(type, joueur.civ) : UNIT_TYPES[type];
    const niveau = joueur ? joueur.niveaux[type] : 1;
    if (!base || !(niveau > 1)) return base;
    return joueur.defs[type] || (joueur.defs[type] = definitionAuNiveau(base, type, niveau));
  }

  /** Les places de population que prend cette troupe quand elle sort — toute la paire, chez les squelettes. */
  placesDe(type, playerIndex) {
    const def = this.defTroupe(type, playerIndex);
    return (def.pop || 1) * (def.paire || 1);
  }

  // --- Mise en place --------------------------------------------------------

  createFog() {
    const n = this.map.w * this.map.h;
    return { explored: new Uint8Array(n), visible: new Uint8Array(n), dirty: true };
  }

  setupStartingPositions() {
    const villagers = this.mode.villagers || 4;
    for (const p of this.players) {
      p.resources = { ...(this.mode.resources || START_RESOURCES) };
      p.age = this.mode.startAge || 0;
    }
    const scenario = this.scenario ? this.scenario.def : null;
    this.map.startPositions.forEach((start, index) => {
      // (Scénario sans adversaire qui bâtit : la place d'en face reste vide, les vagues y entreront —
      // ou elle porte un camp écrit d'avance, bâti et gardé, où personne ne forme rien.)
      if (scenario && scenario.adversaire === 'aucun' && index !== this.humanIndex) {
        if (scenario.camp) this.scenario.poserLeCamp();
        return;
      }
      if (this.bacASable && index !== this.humanIndex) return;   // (au bac à sable, la place d'en face reste vide)
      if (scenario && scenario.sansBase && index === this.humanIndex) return;   // (une mission sans base : voir Scenario.poserLHistoire)
      const tc = this.spawnBuilding(index, 'towncenter', start.tx - 1, start.ty - 1, true);
      const spawn = tc.spawnPoint();
      for (let i = 0; i < villagers; i++) {
        const angle = (Math.PI * 2 * i) / villagers + 0.6;
        this.spawnUnit(index, 'villager',
          spawn.x + cos(angle) * TILE * 1.6,
          spawn.y + sin(angle) * TILE * 1.6);
      }
      if (!(scenario && scenario.sansEclaireur)) this.spawnUnit(index, 'scout', spawn.x + TILE * 2.5, spawn.y + TILE * 1.2);
      this.poserBatimentsDeDepart(index, start);
      // La troupe à l'essai : trois, en arc à l'opposé de l'éclaireur.
      if (this.essai && index === this.humanIndex) {
        for (let i = 0; i < ESSAI_NOMBRE; i++) {
          const angle = Math.PI * (0.6 + 0.15 * i);
          this.spawnUnit(index, this.essai, spawn.x + cos(angle) * TILE * 2.6, spawn.y + sin(angle) * TILE * 2.6);
        }
      }
    });
    // Un ordinateur par place qui lui est confiée (à deux camps : la place 1, comme toujours).
    this.places.forEach((place, i) => { if (place.controle === 'ordinateur') this.addAI(i); });
    if (scenario && scenario.etapes) this.scenario.poserLHistoire();
    this.spawnHerds();
    this.recomputePopulation();
  }

  /**
   * Les bâtiments que le format offre au départ (une caserne en Escarmouche),
   * achevés, posés du côté du centre de la carte : du plus près au plus loin,
   * dans l'axe d'abord, puis de part et d'autre. Jamais là où l'un d'eux
   * fermerait la seule sortie de la base entre deux forêts.
   */
  poserBatimentsDeDepart(index, start) {
    const cx = this.map.w / 2, cy = this.map.h / 2;
    const d = hypot(cx - start.tx, cy - start.ty) || 1;
    const ux = (cx - start.tx) / d, uy = (cy - start.ty) / d;
    for (const type of this.mode.batimentsDeDepart || []) {
      const demi = (BUILDING_TYPES[type].size - 1) / 2;
      let pose = null, faute = null;
      for (let k = 0; k < 12 && !pose; k++) {
        const r = k < 6 ? 5 + k : k - 1, sens = k < 6 ? 1 : -1;   // (devant la base ; et derrière, si rien ne va devant)
        for (const ecart of [0, 2, -2, 4, -4, 6, -6]) {
          const tx = Math.round(start.tx + sens * ux * r - uy * ecart - demi), ty = Math.round(start.ty + sens * uy * r + ux * ecart - demi);
          if (!this.canPlace(index, type, tx, ty, true)) continue;
          if (!this.fermeLaBase(start, type, tx, ty)) { pose = { tx, ty }; break; }
          faute = faute || { tx, ty };
        }
      }
      pose = pose || faute;
      if (pose) this.spawnBuilding(index, type, pose.tx, pose.ty, true);
    }
  }

  /** Ce bâtiment couperait-il la base du reste du terrain ? (Un recoin perdu de quarante cases n'est pas une coupure.) */
  fermeLaBase(start, type, tx, ty) {
    const map = this.map, { size } = BUILDING_TYPES[type], depart = map.findFreeTile(start.tx, start.ty), tout = map.w * map.h;
    if (!depart) return false;
    const pose = (faire) => { for (let y = ty; y < ty + size; y++) for (let x = tx; x < tx + size; x++) map[faire](x, y, BLOCK.BUILDING); };
    const avant = map.floodSize(depart.tx, depart.ty, tout);
    pose('block');
    const apres = map.isBlocked(depart.tx, depart.ty) ? 0 : map.floodSize(depart.tx, depart.ty, tout);
    pose('unblock');
    return avant - apres > size * size + 40;
  }

  /**
   * Les hardes : quatre cochons à sept ou huit cases de chaque Centre-Ville,
   * à capturer, et des hardes de cerfs loin des bases. Un tirage à part de la
   * graine : la mise en place du reste ne bouge pas d'un pixel.
   */
  spawnHerds() {
    const map = this.map;
    // (Une carte dessinée : chaque bête est où le joueur l'a mise.)
    if (map.dessin) {
      for (const [liste, type] of [['cochons', 'pig'], ['cerfs', 'deer']]) {
        for (const i of map.dessin.listes[liste]) if (!map.blocked[i]) this.spawnAnimal(type, (i % map.w + 0.5) * TILE, (Math.floor(i / map.w) + 0.5) * TILE);
      }
      return;
    }
    const rng = new RNG((this.seed ^ 0x5eed) >>> 0 || 1);
    const bases = map.startPositions;
    const loinDesBases = (tx, ty, min) => bases.every((b) => hypot(tx - b.tx, ty - b.ty) >= min);
    const poserHarde = (type, cx, cy, n) => {
      let poses = 0;
      for (let k = 0; k < n * 6 && poses < n; k++) {
        const a = rng.next() * Math.PI * 2, r = rng.next() * 1.8;
        const tx = Math.round(cx + cos(a) * r), ty = Math.round(cy + sin(a) * r);
        if (!map.isOpenTile(tx, ty)) continue;
        const animal = this.spawnAnimal(type, tx * TILE + TILE / 2, ty * TILE + TILE / 2);
        animal.home = { x: cx * TILE + TILE / 2, y: cy * TILE + TILE / 2 };
        poses++;
      }
      return poses;
    };
    for (const b of bases) {
      for (let essai = 0; essai < 40; essai++) {
        const a = rng.next() * Math.PI * 2, d = 6 + rng.next() * 3;
        const tx = Math.round(b.tx + cos(a) * d), ty = Math.round(b.ty + sin(a) * d);
        if (!map.isOpenTile(tx, ty) || map.floodSize(tx, ty, 30) < 30) continue;
        if (poserHarde('pig', tx, ty, 4) >= 3) break;
      }
    }
    const hardes = Math.max(3, Math.round((map.w * map.h) / 1400));
    let posees = 0;
    for (let essai = 0; essai < hardes * 40 && posees < hardes; essai++) {
      const tx = 3 + Math.floor(rng.next() * (map.w - 6)), ty = 3 + Math.floor(rng.next() * (map.h - 6));
      if (!map.isOpenTile(tx, ty) || !loinDesBases(tx, ty, 14) || map.floodSize(tx, ty, 40) < 40) continue;
      if (poserHarde('deer', tx, ty, 3 + Math.floor(rng.next() * 3)) >= 2) posees++;
    }
  }

  spawnAnimal(type, x, y, playerIndex = -1) {
    const animal = new Animal(this, type, x, y, playerIndex);
    this.entities.push(animal);
    this.units.push(animal);
    this.byId.set(animal.id, animal);
    return animal;
  }

  onAnimalCaptured(animal) {
    if (animal.playerIndex === this.humanIndex) {
      this.pushEvent({ type: 'notice', text: txt`Cochon capturé : menez-le au village, un ${nomDe('villager', this.players[this.humanIndex].civ).toLowerCase()} l’abattra.` });
    }
  }

  /**
   * L'unité (pas un animal) la plus proche dans le rayon : tous camps
   * confondus, ou seulement celles du joueur `playerIndex`.
   */
  unitePres(entity, radius, playerIndex = null) {
    let best = null, bestD = Infinity;
    this.grid.forEachNear(entity.x, entity.y, radius, (other) => {
      if (other.dead || other.kind !== 'unit' || other.isAnimal || other.garrisonedIn) return;
      if (playerIndex !== null && other.playerIndex !== playerIndex) return;
      const d = dist(entity.x, entity.y, other.x, other.y);
      if (d <= radius && d < bestD) { bestD = d; best = other; }
    });
    return best;
  }

  /**
   * Un animal abattu laisse sa carcasse : une case de nourriture qui ne bloque
   * pas le passage, posée là où il est tombé (ou tout à côté). Les villageois
   * qui le chassaient enchaînent dessus.
   */
  deposerCarcasse(animal) {
    const map = this.map;
    let tx = Math.floor(animal.x / TILE), ty = Math.floor(animal.y / TILE);
    // (Ni sur la glace : la viande coulerait avec elle.)
    const glace = (x, y) => !!map.glace && map.glace[map.idx(x, y)] > 0;
    if (!map.inBounds(tx, ty) || map.resources.has(map.idx(tx, ty)) || (map.blocked[map.idx(tx, ty)] & (BLOCK.BUILDING | BLOCK.TERRAIN)) || glace(tx, ty)) {
      // Pas findFreeTile : une carcasse déjà là ne bloque pas le passage, il
      // rendrait sa case, qu'addResource refuserait — la nourriture perdue.
      let libre = null;
      for (let r = 1; r <= 3 && !libre; r++) {
        for (let dy = -r; dy <= r && !libre; dy++) {
          for (let dx = -r; dx <= r && !libre; dx++) {
            const x = tx + dx, y = ty + dy;
            if (Math.max(Math.abs(dx), Math.abs(dy)) === r && !map.isBlocked(x, y)
                && !map.resources.has(map.idx(x, y)) && !glace(x, y)) libre = { tx: x, ty: y };
          }
        }
      }
      if (!libre) return null;
      tx = libre.tx; ty = libre.ty;
    }
    const res = map.addResource(tx, ty, 'food', this.rng, { amount: animal.def.food, gibier: animal.type });
    if (!res) return null;
    // Le corps, à l'écran, reste là où la bête est tombée (js/betes.js) — sauf si sa case était prise.
    const surPlace = Math.floor(animal.x / TILE) === tx && Math.floor(animal.y / TILE) === ty;
    res.corps = { aspect: aspectDe(animal), cap: animal.facing, x: surPlace ? animal.x : (tx + 0.5) * TILE, y: surPlace ? animal.y : (ty + 0.5) * TILE, t: this.time };
    for (const u of this.units) {
      if (u.dead || !u.isVillager || u.target !== animal) continue;
      u.gatherAt(tx, ty);
    }
    return res;
  }

  newEntityId() { return this.nextId++; }

  /** Cette place est-elle un ordinateur que la difficulté règle : en face du joueur — en ligne, dans une équipe où ne joue personne ? */
  ordinateurDEnFace(i) {
    if (this.places[i].controle !== 'ordinateur') return false;
    const { equipe } = this.places[i];
    return this.enLigne ? !this.places.some((p) => p.equipe === equipe && p.controle !== 'ordinateur') : equipe !== this.places[this.humanIndex].equipe;
  }

  /**
   * En ligne : ce joueur quitte la partie, de lui-même ou parce que le relais ne l'attend plus. S'il reste quelqu'un dans son
   * équipe, un ordinateur prend sa place à partir de ce pas — à armes égales, ni aide ni frein. Sinon l'équipe a perdu.
   */
  quitter(i) {
    if (this.gameOver || !this.places[i] || this.places[i].controle === 'ordinateur') return null;
    if (!this.places.some((p, j) => j !== i && p.equipe === this.places[i].equipe && p.controle !== 'ordinateur')) { this.resign(i); return 'fin'; }
    this.places[i].controle = 'ordinateur';
    const joueur = this.players[i];
    joueur.isAI = true; joueur.autoWorkers = true; joueur.parts = null;
    this.addAI(i);
    return 'ordinateur';
  }

  /** Branche une intelligence artificielle sur un joueur (mise en place ou reprise). */
  addAI(playerIndex) {
    // (Un allié garde la force choisie : seul l'autre bord s'adoucit.)
    const difficulte = this.adouci && this.allies(playerIndex, this.humanIndex) ? DIFFICULTIES[this.difficultyId] : this.difficulty;
    const ai = new AIPlayer(this, playerIndex, difficulte, this.rival ? caractereDuRival(this.rival) : null);
    this.ais.push(ai);
    return ai;
  }

  spawnUnit(playerIndex, type, x, y) {
    const naval = UNIT_TYPES[type] && UNIT_TYPES[type].naval;
    const free = (naval ? this.map[naval] : this.remparts.carteDe(playerIndex)).findFreeTile(Math.floor(x / TILE), Math.floor(y / TILE), 10);
    const px = free ? free.tx * TILE + TILE / 2 : x;
    const py = free ? free.ty * TILE + TILE / 2 : y;
    const unit = new Unit(this, playerIndex, type, px, py);
    // (La technologie des Atlantes : des points de vie en plus pour l'infanterie, celle d'avant comme celle d'après.)
    const joueur = this.players[playerIndex];
    if (joueur && joueur.mods.vieInfanterie > 0 && unit.def.class === 'infantry') { unit.maxHp += joueur.mods.vieInfanterie; unit.hp = unit.maxHp; }
    this.entities.push(unit);
    this.units.push(unit);
    this.byId.set(unit.id, unit);
    this.recomputePopulation();
    return unit;
  }

  /**
   * Sort de l'emprise d'un bâtiment les unités qui s'y trouvent — et celles
   * qu'il vient d'enfermer : posé contre des arbres, il peut clore une poche
   * de quelques cases autour d'un villageois, qui y restait ensuite, sac
   * plein, sans chemin vers aucun dépôt.
   */
  evictUnitsFrom(building) {
    const { tx, ty, size } = building;
    const MARGE = 6;
    for (const u of this.units) {
      if (u.dead || u.garrisonedIn) continue;
      const utx = Math.floor(u.x / TILE), uty = Math.floor(u.y / TILE);
      const dessous = utx >= tx && utx < tx + size && uty >= ty && uty < ty + size;
      if (this.glace.pris(u)) continue;   // (un navire pris dans la glace : rien ne l'en sort avant qu'elle fonde)
      if (u.def.naval) {   // un port posé sur un navire le pousse au large
        const libre = u.carte.isBlocked(utx, uty) ? u.carte.findOpenTile(utx, uty, 8) : null;
        if (libre) { u.x = libre.tx * TILE + TILE / 2; u.y = libre.ty * TILE + TILE / 2; u.path = null; u.pathIndex = 0; }
        continue;
      }
      if (dessous && !u.carte.isBlocked(utx, uty)) continue;   // (son propre portail : elle peut y rester)
      if (!dessous) {
        if (utx < tx - MARGE || utx >= tx + size + MARGE || uty < ty - MARGE || uty >= ty + size + MARGE) continue;
        if (u.carte.isBlocked(utx, uty) || u.carte.floodSize(utx, uty, 40) >= 40) continue;
      }
      // Une case OUVERTE : la plus proche des cases libres peut être une poche
      // fermée de la forêt voisine, d'où l'unité ne sortirait jamais.
      const free = u.carte.findOpenTile(utx, uty, 8);
      if (!free) continue;
      u.x = free.tx * TILE + TILE / 2;
      u.y = free.ty * TILE + TILE / 2;
      u.path = null; u.pathIndex = 0; u.stuckTime = 0;
      if (u.destination) u.requestPathTo(u.destination.x, u.destination.y);
    }
  }

  spawnBuilding(playerIndex, type, tx, ty, complete = false) {
    const size = BUILDING_TYPES[type].size;
    tx = clamp(tx, 0, this.map.w - size);
    ty = clamp(ty, 0, this.map.h - size);
    const b = new Building(this, playerIndex, type, tx, ty, complete);
    // Format de partie : en Express, le Centre-Ville est l'objectif, il ne peut
    // pas être une forteresse imprenable.
    // (Scénario : les bâtiments d'un camp écrit d'avance tiennent ce qu'il en dit — `camp.vie`, en pour cent.
    // Dit ici, et non à la pose du camp : une partie reprise retrouve les mêmes points de vie.)
    const camp = this.scenario && this.scenario.def.camp;
    const facteur = type === 'towncenter' ? (this.mode.townCenterHp || 1)
      : camp && camp.vie && playerIndex === this.scenario.ennemi ? camp.vie / 100 : 1;
    if (facteur !== 1) { b.maxHp = Math.round(b.maxHp * facteur); b.hp = Math.min(b.hp, b.maxHp); }
    // (Le trait d'un peuple dont les bâtiments tiennent mieux : leurs points de vie, en pour cent.)
    const solidite = (this.players[playerIndex] ? this.players[playerIndex].mods.vieDesBatiments : 0) || 100;
    if (solidite !== 100) { const part = b.hp / b.maxHp; b.maxHp = Math.round((b.maxHp * solidite) / 100); b.hp = b.maxHp * part; }
    this.entities.push(b);
    this.buildings.push(b);
    this.debords.perime = true;
    this.byId.set(b.id, b);
    this.remparts.ajouter(b);
    if (complete) this.recomputePopulation();
    this.map.dirty = true;
    return b;
  }

  // --- Affichage lissé ------------------------------------------------------

  /**
   * La simulation avance par pas de 1/20 s ; l'écran, lui, affiche soixante
   * images par seconde. Le temps d'un dessin, unités et projectiles sont placés
   * ENTRE leur position d'avant le dernier pas et l'actuelle (`a` : part du pas
   * suivant déjà écoulée, de 0 à 1) — ils glissent au lieu d'avancer par
   * à-coups. `delisser` remet aussitôt les vraies positions : la simulation
   * ne voit jamais rien de tout cela.
   */
  lisser(a) {
    const t = a < 0 ? 0 : a > 1 ? 1 : a;
    for (let i = 0; i < this.units.length; i++) {
      const u = this.units[i];
      u.rx = u.x; u.ry = u.y;
      if (u.px === undefined) continue;
      u.x = u.px + (u.x - u.px) * t;
      u.y = u.py + (u.y - u.py) * t;
    }
    for (let i = 0; i < this.projectiles.length; i++) {
      const p = this.projectiles[i];
      p.rx = p.x; p.ry = p.y; p.rTravel = p.travel;
      if (p.px === undefined) continue;
      p.x = p.px + (p.x - p.px) * t;
      p.y = p.py + (p.y - p.py) * t;
      p.travel = p.pTravel + (p.travel - p.pTravel) * t;
    }
  }

  delisser() {
    for (let i = 0; i < this.units.length; i++) { const u = this.units[i]; u.x = u.rx; u.y = u.ry; }
    for (let i = 0; i < this.projectiles.length; i++) { const p = this.projectiles[i]; p.x = p.rx; p.y = p.ry; p.travel = p.rTravel; }
  }

  // --- Boucle de simulation -------------------------------------------------

  update(dt) {
    if (this.gameOver) return;
    this.time += dt;
    // Où chacun se tenait avant ce pas : l'affichage glisse de là jusqu'à la
    // position nouvelle (voir lisser), au lieu de sauter vingt fois par seconde.
    for (let i = 0; i < this.units.length; i++) { const u = this.units[i]; u.px = u.x; u.py = u.y; }
    for (let i = 0; i < this.projectiles.length; i++) { const p = this.projectiles[i]; p.px = p.x; p.py = p.y; p.pTravel = p.travel; }
    if (this.popWarnCooldown > 0) this.popWarnCooldown -= dt;

    this.rebuildGrid();
    this.processPathQueue();

    // Relevé des bâtisseurs du tick précédent : sert au rendement décroissant.
    for (let i = 0; i < this.buildings.length; i++) {
      const b = this.buildings[i];
      if (b.complete) continue;
      b.builderCount = b.activeBuilders;
      b.activeBuilders = 0;
      b.assignedBuilders = 0;
    }
    // Et relevé des ouvriers affectés, ceux qui marchent encore compris : c'est
    // ce chiffre-là qu'on affiche, pour que le renfort se voie tout de suite.
    for (let i = 0; i < this.units.length; i++) {
      const u = this.units[i];
      if (u.dead || !u.isVillager || u.state !== STATE.BUILD) continue;
      if (u.target && u.target.kind === 'building' && !u.target.complete) u.target.assignedBuilders++;
    }

    this.formation.update(dt);
    for (let i = 0; i < this.units.length; i++) this.units[i].update(dt);
    for (let i = 0; i < this.buildings.length; i++) this.buildings[i].update(dt);

    for (let i = this.projectiles.length - 1; i >= 0; i--) {
      const p = this.projectiles[i];
      p.update(dt);
      if (p.dead) this.projectiles.splice(i, 1);
    }

    for (let i = this.effects.length - 1; i >= 0; i--) {
      this.effects[i].life -= dt;
      if (this.effects[i].life <= 0) this.effects.splice(i, 1);
    }

    this.pouvoirs.update(dt);
    this.ossements.update();
    for (const player of this.players) this.updateAgeProgress(player, dt);
    for (const player of this.players) if (player.parts) tenirLesParts(this, player, dt);
    for (const ai of this.ais) ai.update(dt);

    this.accessResetTimer = (this.accessResetTimer || 0) - dt;
    if (this.accessResetTimer <= 0) {
      this.accessResetTimer = 45;
      for (const res of this.map.resources.values()) res.inaccessible = false;
      for (const banc of this.map.mer.resources.values()) banc.inaccessible = false;
      for (const b of this.buildings) { b.unreachable = false; b.gatherUnreachable = false; }
    }

    this.fogTimer -= dt;
    if (this.fogTimer <= 0) {
      this.fogTimer = FOG_INTERVAL;
      this.updateFog();
    }

    if (this.scenario) this.scenario.avancer();
    if (this.positions.length) this.updatePositions();
    // (Un scénario qui a son but à lui dit la fin lui-même : voir Scenario.juger.)
    if (this.scenario && this.scenario.juge) return;
    this.checkVictory();
    this.checkTimeLimit();
  }

  /**
   * Format « Prise de positions », à chaque pas. Dans le cercle de chaque
   * position, on compte les soldats de chaque camp — ni ouvriers, ni
   * soigneurs, ni troupes à l'abri. Un camp seul dans le cercle d'une position
   * qui n'est pas à lui la prend en `prise` secondes ; tant que les deux camps
   * s'y trouvent, rien ne bouge ; le cercle vide, ou le propriétaire revenu
   * seul, la prise entamée se défait au même rythme. Prise, elle reste à son
   * camp même sans personne, jusqu'à ce que l'autre la reprenne.
   * Puis les points : un par position tenue toutes les `pas` secondes, et le
   * premier camp au `but` gagne. Tout se compte en pas de simulation, en
   * entiers : le résultat est le même sur tous les appareils.
   */
  updatePositions() {
    const r = this.mode.positions;
    const rayon = r.rayon * TILE, duree = r.prise * TICKS_PER_SECOND;
    for (const pos of this.positions) {
      const presents = [0, 0];
      this.grid.forEachNear(pos.x, pos.y, rayon, (e) => {
        if (e.kind !== 'unit' || e.dead || e.isAnimal || e.isVillager || e.def.heal || e.garrisonedIn || e.def.naval) return;
        if (e.playerIndex < 0 || e.playerIndex > 1) return;
        if (dist2(e.x, e.y, pos.x, pos.y) <= rayon * rayon) presents[e.playerIndex]++;
      });
      pos.presents = presents;
      if (presents[0] > 0 && presents[1] > 0) continue;                  // disputée : rien ne bouge
      const seul = presents[0] > 0 ? 0 : presents[1] > 0 ? 1 : -1;
      if (seul === -1 || seul === pos.camp) {                            // personne, ou son propriétaire : la prise se défait
        if (pos.prise > 0 && --pos.prise === 0) pos.preneur = -1;
        continue;
      }
      if (pos.preneur !== seul) { pos.preneur = seul; pos.prise = 0; }
      if (++pos.prise < duree) continue;
      const ancien = pos.camp;
      pos.camp = seul; pos.preneur = -1; pos.prise = 0;
      this.pushEvent({ type: 'position', position: pos.id, x: pos.x, y: pos.y, camp: seul, ancien });
    }
    if (++this.pasDePoints < r.pas * TICKS_PER_SECOND) return;
    this.pasDePoints = 0;
    for (const pos of this.positions) if (pos.camp >= 0) this.players[pos.camp].stats.positions++;
    if (this.gameOver) return;
    const points = this.players.map((p) => p.stats.positions);
    if (Math.max(...points) < r.but) return;
    const egalite = points[0] === points[1];
    const winner = egalite ? -1 : points[0] > points[1] ? 0 : 1;
    this.gameOver = this.avecScores({ winner, victory: winner === this.humanIndex, time: this.time, positions: true });
    this.pushEvent({ type: 'gameOver', result: this.gameOver });
  }

  rebuildGrid() {
    this.grid.clear();
    for (let i = 0; i < this.entities.length; i++) {
      const e = this.entities[i];
      if (!e.dead && !e.garrisonedIn) this.grid.insert(e);
    }
  }

  // --- Chemins (budget par tick pour éviter les à-coups) ---------------------

  /**
   * @param rect emprise d'un bâtiment ({x0,y0,x1,y1}, en cases, bornes
   *   comprises) : le chemin mène alors à la case de son pourtour la plus
   *   proche PAR LE CHEMIN — pas à vol d'oiseau, qui peut être emmurée.
   */
  requestPath(unit, x, y, adjacent = false, rect = null) {
    // Déjà en attente : la demande est mise à jour sur place. Sinon l'unité
    // occuperait deux places dans la file et son chemin serait calculé deux fois.
    const dejaEnFile = unit.pathPending;
    unit.pathPending = true;
    unit.pathRequest = { x, y, adjacent, rect, seq: (unit.pathSeq = (unit.pathSeq || 0) + 1) };
    if (!dejaEnFile) this.pathQueue.push(unit);
  }

  processPathQueue() {
    let processed = 0;
    while (this.pathQueue.length > 0 && processed < PATHS_PER_TICK) {
      const unit = this.pathQueue.shift();
      // Une unité qui a reçu son chemin entre-temps (ou s'est arrêtée) n'attend plus rien.
      if (!unit || unit.dead || !unit.pathPending || !unit.pathRequest) continue;
      // Sur une passerelle, au-dessus de l'eau : elle cherchera sa route une fois à terre.
      if (unit.passage) { unit.pathPending = false; unit.passage.chemin = true; continue; }
      const req = unit.pathRequest;
      processed++;
      // (Un navire cherche sa route sur sa carte marine.)
      const carte = unit.carte, pathfinder = unit.def.naval ? this.chemins[unit.def.naval] : unit.def.vole ? this.chemins.ciel : this.remparts.cheminsDe(unit.playerIndex);
      // Une cible derrière un mur sans passage : au corps à corps, autant aller droit au mur (un tireur, lui, tente de tirer par-dessus).
      if (this.remparts.nombre > 0 && unit.state === STATE.ATTACK && unit.target && unit.def.range <= 2) {
        unit.pathPending = false;                          // (si elle change de but, elle redemande un chemin elle-même)
        if (unit.murDevant(unit.target)) continue;
      }
      // (En marche offensive, elle va jusqu'au pied de ce mur en engageant ce qu'elle croise : voir Unit.updateMove.)
      if (this.remparts.nombre > 0 && unit.state === STATE.ATTACK_MOVE && !req.rect) {
        const mur = this.remparts.percee(unit, req.x, req.y);
        if (mur) { unit.setPath(pathfinder.find(Math.floor(unit.x / TILE), Math.floor(unit.y / TILE), mur.tx, mur.ty, { adjacent: true, smooth: false, cout: this.casesContournees(unit), budget: this.zoneEvitee(unit.playerIndex) ? 0 : BUDGET_DE_CHEMIN }) || []); continue; }
      }
      // Les cases que son camp évite (voir makePlayer), et les murs qui dépassent : le chemin en fait le tour.
      // (Les zones d'un camp sont vastes : la recherche peut s'étaler, voir PathFinder.find. Un pied de mur, lui, ne change rien à son budget.)
      const cout = this.casesContournees(unit), budget = this.zoneEvitee(unit.playerIndex) ? 0 : BUDGET_DE_CHEMIN;
      const sx = Math.floor(unit.x / TILE);
      const sy = Math.floor(unit.y / TILE);
      if (req.rect) {
        // Pourtour d'un bâtiment : le chemin le plus court vers l'une de ses
        // cases, ou au plus près si aucune n'est joignable.
        const r = req.rect;
        const gxr = clamp(Math.floor(req.x / TILE), r.x0, r.x1);
        const gyr = clamp(Math.floor(req.y / TILE), r.y0, r.y1);
        unit.setPath(pathfinder.find(sx, sy, gxr, gyr, { rect: r, smooth: false, cout, budget, angles: true }) || []);
        continue;
      }
      let gx = clamp(Math.floor(req.x / TILE), 0, this.map.w - 1);
      let gy = clamp(Math.floor(req.y / TILE), 0, this.map.h - 1);
      let adjacent = req.adjacent;
      // Envoyée dans un mur qui dépasse de son bâtiment : elle s'arrête au pied, sur la case ouverte la plus proche.
      const { cases: murs } = this.debords, but = unit.destination;
      if (murs && !adjacent && !unit.def.naval && !unit.def.vole && murs[this.map.idx(gx, gy)] && but && but.x === req.x && but.y === req.y) {
        const pied = carte.findOpenTile(gx, gy, 4, 40, (i) => murs[i] !== 0);
        if (pied) { gx = pied.tx; gy = pied.ty; unit.destination = { x: gx * TILE + TILE / 2, y: gy * TILE + TILE / 2 }; }
      }
      // Cible bloquée dont aucune case voisine n'est libre (centre d'un grand
      // bâtiment, par exemple) : l'A* explorerait toute la carte pour rien.
      // On vise alors directement la case libre la plus proche.
      if (adjacent && carte.isBlocked(gx, gy) && !carte.hasFreeNeighbour(gx, gy)) {
        const free = carte.findFreeTile(gx, gy, unit.def.naval ? 24 : 10);
        if (!free) { unit.setPath([]); continue; }
        gx = free.tx; gy = free.ty; adjacent = false;
      }
      // Chemin complet, sans lissage : l'unité lisse elle-même en marchant.
      let path = pathfinder.find(sx, sy, gx, gy, { adjacent, smooth: false, cout, budget, angles: true });
      if (!path && !adjacent) {
        const free = carte.findFreeTile(gx, gy, unit.def.naval ? 24 : 6);   // (un navire envoyé à terre s'arrête au plus près de la rive)
        if (free) path = pathfinder.find(sx, sy, free.tx, free.ty, { smooth: false, cout, budget, angles: true });
      }
      unit.setPath(path || []);
    }
  }



  // --- Voisinage et recherche -----------------------------------------------

  /** Le relevé des cases que ce camp évite (voir makePlayer), ou null. */
  zoneEvitee(playerIndex) {
    const player = this.players[playerIndex];
    return (player && player.zoneEvitee) || null;
  }

  /** Tout ce que les chemins de cette unité contournent : les cases que son camp évite et, à terre, les murs qui dépassent (js/debords.js) — ou null. */
  casesContournees(unit) {
    const zone = this.zoneEvitee(unit.playerIndex);
    return unit.def.naval || unit.def.vole ? zone : this.debords.avec(unit.playerIndex, zone);
  }

  /**
   * Ce segment ne passe-t-il par aucune case pire que `permis`, dans le
   * relevé des cases à éviter ? (Son point de départ ne compte pas : on a le
   * droit de sortir d'une zone.)
   */
  segmentHorsZone(evite, x0, y0, x1, y1, permis) {
    const { map } = this, n = Math.ceil(hypot(x1 - x0, y1 - y0) / (TILE / 4)), depart = map.idx(Math.floor(x0 / TILE), Math.floor(y0 / TILE)), M = 4;
    // (À quatre pixels près : couper court n'est pas frôler l'angle.)
    const pire = (x, y) => { const tx = Math.floor(x / TILE), ty = Math.floor(y / TILE); return map.inBounds(tx, ty) && map.idx(tx, ty) !== depart && evite[map.idx(tx, ty)] > permis; };
    for (let k = 1; k <= n; k++) {
      const x = x0 + ((x1 - x0) * k) / n, y = y0 + ((y1 - y0) * k) / n;
      if (pire(x - M, y - M) || pire(x + M, y - M) || pire(x - M, y + M) || pire(x + M, y + M)) return false;
    }
    return true;
  }

  separationForce(unit) {
    let fx = 0, fy = 0;
    const minDist = unit.radius * 1.9;
    this.grid.forEachNear(unit.x, unit.y, minDist, (other) => {
      if (other === unit || other.dead || other.kind !== 'unit') return;
      const dx = unit.x - other.x, dy = unit.y - other.y;
      const d2 = dx * dx + dy * dy;
      if (d2 > minDist * minDist || d2 < 0.0001) return;
      const d = Math.sqrt(d2);
      const push = (minDist - d) / minDist;
      fx += (dx / d) * push;
      fy += (dy / d) * push;
    });
    const len = hypot(fx, fy);
    if (len > 1) { fx /= len; fy /= len; }
    return { x: fx * 0.85, y: fy * 0.85 };
  }

  /**
   * Ce bâtiment est-il planté dans une zone que ce camp tient pour battue
   * (voir zoneEvitee) ? Ses troupes ne s'en prennent pas à lui d'elles-mêmes,
   * ni pour l'attaquer ni pour lui rendre ses flèches : c'est son IA qui
   * décide de l'assaut. Sinon chaque soldat qui passait en vue d'une tour
   * habitée, ou qu'elle touchait au camp, allait s'y faire tuer, un par un.
   */
  laisseALAssaut(playerIndex, other) {
    const evite = other.kind === 'building' ? this.zoneEvitee(playerIndex) : null;
    return !!evite && evite[this.map.idx(Math.floor(other.x / TILE), Math.floor(other.y / TILE))] === 2;
  }

  /**
   * Ces deux camps sont-ils du même bord ? Le même joueur, ou deux alliés
   * (format par équipes : `equipe` de chaque joueur). La nature (−1) n'est du
   * bord de personne. À deux joueurs, chacun son équipe : « du même bord »
   * veut dire « le même camp », comme avant.
   */
  allies(a, b) {
    if (a === b) return true;
    const ja = this.players[a], jb = this.players[b];
    return !!ja && !!jb && ja.equipe === jb.equipe;
  }

  /** Les joueurs du bord opposé à celui-ci, dans l'ordre des places. */
  adversairesDe(index) {
    return this.players.filter((p) => !this.allies(p.index, index));
  }

  /**
   * Par équipes : `de` donne une consigne à son allié `a`. Elle n'est suivie
   * que si la place de l'allié est tenue par un ordinateur (un allié humain
   * la recevra comme un simple signal : voir js/ordres.js). Les consignes :
   *   'attaquer' (x, y) : ses troupes au camp marchent sur ce point ;
   *   'defendre'        : elles viennent tenir le bâtiment principal de `de`
   *                       pendant trois minutes, comptées de leur départ ;
   *   'libre'           : il reprend sa conduite.
   * Rend true si elle a été donnée.
   */
  consigner(de, a, type, x, y) {
    if (de === a || !this.allies(de, a) || !this.players[a]) return false;
    const ia = this.ais.find((i) => i.index === a);
    if (!ia || this.players[a].defeated) return false;
    if (type === 'libre') { ia.consigne = null; for (const [id, poste] of ia.gardes) if (typeof poste !== 'number') ia.gardes.delete(id); return true; }
    if (type === 'attaquer' && Number.isFinite(x) && Number.isFinite(y)) {
      ia.consigne = { type, x, y, jusqua: this.time + 120 };
      return true;
    }
    if (type === 'defendre') {
      const centre = this.buildings.find((b) => !b.dead && b.playerIndex === de && b.type === 'towncenter')
        || this.buildings.find((b) => !b.dead && b.playerIndex === de);
      if (!centre) return false;
      ia.consigne = { type, x: centre.x, y: centre.y + TILE * 3, jusqua: this.time + 120 };
      return true;
    }
    return false;
  }

  /** Le premier joueur d'en face : à deux camps, l'autre. */
  adversaire(index) {
    return this.adversairesDe(index)[0] || this.players[index === 0 ? 1 : 0];
  }

  /**
   * De quel bord est ce camp pour l'image : 0 (tissu bleu) ou 1 (tissu
   * rouge). C'est son équipe ; à deux camps, sa place, comme avant — et la
   * nature (−1) garde son numéro.
   */
  bordDe(index) {
    const joueur = this.players[index];
    return joueur ? joueur.equipe : index;
  }

  /** Ses coéquipiers (lui non compris). */
  coequipiersDe(index) {
    return this.players.filter((p) => p.index !== index && this.allies(p.index, index));
  }

  findEnemyNear(entity, radius) {
    const troupe = entity.kind === 'unit', { voile } = this.pouvoirs;
    let best = null, bestScore = Infinity;
    this.grid.forEachNear(entity.x, entity.y, radius, (other) => {
      if (other.dead || this.allies(other.playerIndex, entity.playerIndex) || other.isAnimal) return;
      if (other.kind === 'building' && !other.complete && other.hp <= 1) return;
      if (voile && this.pouvoirs.cachee(other, entity.playerIndex)) return;
      if (other.def.rempart) return;   // un mur ne menace personne : on l'abat sur ordre, ou parce qu'il barre la route
      if (troupe && this.laisseALAssaut(entity.playerIndex, other)) return;
      const horsElement = troupe && this.elementsOpposes(entity, other);
      const d = entity.kind === 'building' || other.kind === 'building'
        ? Math.max(entity.edgeDistanceTo(other.x, other.y), other.edgeDistanceTo(entity.x, entity.y))
        : dist(entity.x, entity.y, other.x, other.y);
      if (d > radius) return;
      // Un navire et une troupe à terre : seulement si l'arme y porte d'ici, l'un ne rejoint pas l'autre.
      if (horsElement && other.edgeDistanceTo(entity.x, entity.y) > entity.rangePx() + entity.radius) return;
      const d2 = d * d;
      // Priorité aux unités : un bâtiment ne doit pas détourner une escouade.
      const score = d2 * (other.kind === 'unit' ? 1 : 3.2);
      if (score < bestScore) { bestScore = score; best = other; }
    });
    return best;
  }

  /**
   * La troupe ennemie la plus proche, dans le rayon, qui s'en prend aux nôtres
   * (unités ou bâtiments) : un ouvrier au travail ou un soldat qui passe n'en
   * est pas une. Sert à enchaîner les ripostes sans courir après tout le monde.
   */
  findAssaillantNear(entity, radius) {
    let best = null, bestD = Infinity;
    this.grid.forEachNear(entity.x, entity.y, radius, (other) => {
      if (other.dead || other.kind !== 'unit' || other.isAnimal || this.allies(other.playerIndex, entity.playerIndex)) return;
      if (other.state !== STATE.ATTACK || !other.target || !this.allies(other.target.playerIndex, entity.playerIndex)) return;
      if (this.pouvoirs.voile && this.pouvoirs.cachee(other, entity.playerIndex)) return;
      const d = dist(entity.x, entity.y, other.x, other.y);
      if (d <= radius && d < bestD) { bestD = d; best = other; }
    });
    return best;
  }

  /**
   * @param {Set<number>} [exclude] entrepôts que CETTE unité n'a pas réussi à
   *   rejoindre. On n'utilise plus de drapeau global : l'échec d'un villageois
   *   ne doit pas priver tous les autres de leur dépôt.
   */
  findNearestDropoff(unit, resType, exclude) {
    // Un dépôt battu par un bâtiment ennemi (voir batimentBattu) ne sert que
    // s'il n'en reste pas d'autre : on n'y porte pas son chargement sous les flèches.
    let best = null, bestD = Infinity, battu = null, battuD = Infinity;
    for (const b of this.buildings) {
      if (b.dead || b.playerIndex !== unit.playerIndex || !b.complete) continue;
      if (exclude && exclude.has(b.id)) continue;
      if (!b.def.dropoff || !b.def.dropoff.includes(resType)) continue;
      if (!!b.def.rive !== !!unit.def.naval) continue;   // la pêche au port, le reste à terre
      const d = dist2(unit.x, unit.y, b.x, b.y);
      if (this.batimentBattu(b)) {
        if (d < battuD) { battuD = d; battu = b; }
      } else if (d < bestD) { bestD = d; best = b; }
    }
    return best || battu;
  }

  /**
   * Ce bâtiment a-t-il une case de son pourtour sous les flèches d'un bâtiment
   * ennemi, d'après le relevé de son camp (voir zoneEvitee) ? On ne s'en
   * approche alors qu'à ses risques.
   */
  batimentBattu(b) {
    const evite = this.zoneEvitee(b.playerIndex);
    if (!evite) return false;
    const map = this.map;
    for (let y = b.ty - 1; y <= b.ty + b.size; y++) {
      for (let x = b.tx - 1; x <= b.tx + b.size; x++) {
        if (map.inBounds(x, y) && evite[map.idx(x, y)] === 2) return true;
      }
    }
    return false;
  }

  /**
   * L'un est un navire, l'autre une troupe ou un bâtiment à terre : aucun des
   * deux n'ira au contact de l'autre. (Un port est des deux mondes. Un navire
   * pris dans la glace aussi, pour une troupe : elle y va à pied. Et qui vole va partout.)
   */
  elementsOpposes(a, b) {
    if (a.kind !== 'unit' || a.def.vole || (b.kind === 'building' && b.def.rive)) return false;
    if (!a.def.naval && b.def.naval && this.glace.pris(b)) return false;
    return !!a.def.naval !== !!b.def.naval;
  }

  /** Le banc de poissons le plus proche d'une case, encore joignable, à `rayon` cases au plus — un banc déjà pris compte plus loin. */
  bancLePlusProche(tx, ty, rayon) {
    let choix = null, plusPres = rayon * rayon;
    for (const banc of this.map.mer.resources.values()) {
      if (banc.inaccessible) continue;
      let d = carre(banc.tx - tx) + carre(banc.ty - ty);
      if (d >= plusPres) continue;
      let bateaux = 0;
      for (const u of this.units) if (u.def.peche && !u.dead && u.resourceTile && u.resourceTile.tx === banc.tx && u.resourceTile.ty === banc.ty) bateaux++;
      d += carre(bateaux * 5);
      if (d < plusPres) { plusPres = d; choix = banc; }
    }
    return choix;
  }

  /** Gisement le plus proche : case de ressource ou ferme alliée pour la nourriture. */
  findNearestResource(x, y, type, maxRadius, playerIndex) {
    const map = this.map;
    // Ni gisement ni ferme dans les cases que ce camp évite (voir zoneEvitee).
    const evite = this.zoneEvitee(playerIndex);
    // Plusieurs passes : si le meilleur gisement s'avère enclavé, on le marque
    // et on relance la recherche sans lui.
    for (let attempt = 0; attempt < 4; attempt++) {
      let best = null, bestD = maxRadius * maxRadius;
      for (const res of map.resources.values()) {
        if (res.type !== type || res.inaccessible) continue;
        if (evite && evite[map.idx(res.tx, res.ty)]) continue;
        const d = dist2(x, y, res.tx * TILE + TILE / 2, res.ty * TILE + TILE / 2);
        if (d < bestD) { bestD = d; best = res; }
      }
      if (type === 'food') {
        for (const b of this.buildings) {
          if (b.dead || b.type !== 'farm' || b.playerIndex !== playerIndex || !b.complete) continue;
          if (b.foodLeft <= 0 || b.gatherUnreachable) continue;
          if (evite && evite[map.idx(Math.floor(b.x / TILE), Math.floor(b.y / TILE))]) continue;
          const d = dist2(x, y, b.x, b.y);
          if (d < bestD) { bestD = d; best = b; }
        }
      }
      if (!best) return null;
      if (best.kind === 'building' || map.hasOpenNeighbour(best.tx, best.ty)) return best;
      best.inaccessible = true;
    }
    return null;
  }

  /**
   * Gisement du même type réellement exploitable autour d'une case : un arbre
   * au cœur d'une forêt n'a aucune case voisine libre, donc personne ne peut
   * venir l'abattre. On reporte alors l'ordre sur le plus proche accessible,
   * comme le font les jeux du genre quand on clique au milieu d'un bois.
   */
  findReachableResource(tx, ty, type, maxRadius = 10) {
    const map = this.map;
    for (let r = 0; r <= maxRadius; r++) {
      let best = null, bestD = Infinity;
      for (let dy = -r; dy <= r; dy++) {
        for (let dx = -r; dx <= r; dx++) {
          if (Math.max(Math.abs(dx), Math.abs(dy)) !== r) continue;
          const x = tx + dx, y = ty + dy;
          const res = map.resourceAt(x, y);
          if (!res || res.type !== type || res.inaccessible) continue;
          if (!map.hasOpenNeighbour(x, y)) continue;
          const d = dx * dx + dy * dy;
          if (d < bestD) { bestD = d; best = res; }
        }
      }
      if (best) return best;
    }
    return null;
  }

  /**
   * L'allié blessé le plus mal en point à portée d'une soigneuse : une unité
   * de son camp (ni elle-même, ni une bête, ni un abrité), à qui il manque
   * des points de vie.
   */
  findWoundedAllyNear(entity, radius) {
    let best = null, bestRatio = 1;
    this.grid.forEachNear(entity.x, entity.y, radius, (other) => {
      if (other === entity || other.dead || other.kind !== 'unit' || other.isAnimal || other.garrisonedIn) return;
      if (other.playerIndex !== entity.playerIndex || other.hp >= other.maxHp || other.def.naval) return;
      if (dist(entity.x, entity.y, other.x, other.y) > radius) return;
      const ratio = other.hp / other.maxHp;
      if (ratio < bestRatio) { bestRatio = ratio; best = other; }
    });
    return best;
  }

  entitiesOfPlayer(playerIndex, filter) {
    return this.entities.filter((e) => !e.dead && e.playerIndex === playerIndex && (!filter || filter(e)));
  }

  /**
   * Distance² si le point touche l'entité (tolérance comprise), sinon -1.
   * La tolérance existe pour le tactile : sans elle, une unité n'offre qu'une
   * cible de neuf pixels à l'écran, invisable au doigt.
   */
  hitTest(entity, x, y, tolerance = 0) {
    const d = dist2(x, y, entity.x, entity.y);
    if (entity.kind === 'building') {
      // (Un mur ne se prend qu'en plein dessus : le sol qui le borde reste du sol, pour le doigt aussi.)
      const half = (entity.size * TILE) / 2 + (entity.def.rempart ? 0 : tolerance);
      const inside = x >= entity.x - half && x <= entity.x + half
        && y >= entity.y - half && y <= entity.y + half;
      return inside ? d : -1;
    }
    if (entity.def.naval) {
      // Un navire est tout en longueur : le doigt le prend n'importe où entre l'étrave et la poupe, voile comprise.
      const q = entity._mouillage, cap = q && q.x === entity.x && q.y === entity.y && q.f === entity.facing ? q.cap : entity.facing;   // (au mouillage, rangé le long de la rive : rendu-mer.js, capMontre)
      const demi = entity.def.longueur / 2 - entity.radius * 0.6, c = cos(cap), s = sin(cap) * 0.64;
      const t = clamp(((x - entity.x) * c + (y - entity.y) * s) / (c * c + s * s), -demi, demi), r = entity.radius * 0.95 + 4 + tolerance * 0.6;
      const e2 = carre(x - entity.x - c * t) + carre(y - entity.y - s * t);
      const voile = Math.abs(x - entity.x) < entity.radius * 1.2 && y < entity.y && y > entity.y - entity.def.longueur * 0.55;
      return e2 <= r * r || voile ? d : -1;
    }
    const r = entity.radius + 8 + tolerance;
    return d <= r * r ? d : -1;
  }

  /** (`regard` : le camp qui touche l'écran — une troupe que la jungle lui cache n'y est pour personne.) */
  entityAt(x, y, playerIndex = null, tolerance = 0, regard = playerIndex ?? this.humanIndex) {
    let best = null, bestD = Infinity;
    for (const e of this.entities) {
      if (e.dead || e.garrisonedIn) continue;
      if (playerIndex !== null && e.playerIndex !== playerIndex) continue;
      if (this.pouvoirs.cachee(e, regard)) continue;
      const d = this.hitTest(e, x, y, tolerance);
      if (d >= 0 && d < bestD) { bestD = d; best = e; }
    }
    return best;
  }

  /** Cible hostile sous le doigt : sert à donner la priorité à l'attaque. */
  enemyAt(x, y, playerIndex, tolerance = 0) {
    let best = null, bestD = Infinity;
    for (const e of this.entities) {
      if (e.dead || e.garrisonedIn || this.allies(e.playerIndex, playerIndex) || this.pouvoirs.cachee(e, playerIndex)) continue;
      const d = this.hitTest(e, x, y, tolerance);
      if (d >= 0 && d < bestD) { bestD = d; best = e; }
    }
    return best;
  }

  // --- Combat ---------------------------------------------------------------

  performAttack(attacker, target) {
    if (!target || target.dead) return;
    // Le geste d'une soigneuse rend des points de vie au lieu d'en ôter.
    if (attacker.def.heal) {
      if (target.playerIndex !== attacker.playerIndex) return;
      target.hp = Math.min(target.maxHp, target.hp + attacker.def.heal);
      target.venin = null;   // (et le soin chasse le poison)
      this.effects.push({ kind: 'soin', x: target.x, y: target.y - 8, life: 0.7, max: 0.7, civ: attacker.player.civ, source: attacker, cible: target });
      this.pushEvent({ type: 'heal', x: target.x, y: target.y, player: attacker.playerIndex });
      return;
    }
    // (Qui frappe se montre : la jungle ne le cache plus, un court moment — Pouvoirs.cachee.)
    if (attacker.kind === 'unit' && this.pouvoirs.zones.length > 0) attacker.vueJusque = this.time + POUVOIRS.jungle.decouvre;
    // (La Rage des Gorvaks : au corps à corps, une troupe sous la moitié de sa vie cogne plus fort.)
    const rage = attacker.kind === 'unit' && !attacker.def.projectile && attacker.hp * 2 < attacker.maxHp ? attacker.player.mods.rage || 0 : 0;
    const sabre = attacker.def.premierCoup && target.kind === 'unit' && this.premierCoup(attacker);
    const damage = (computeDamage(attacker.def, attacker.player, target, sabre && attacker.player.mods.lamesPliees) + rage) * (sabre ? attacker.def.premierCoup / 100 : 1);
    // Un coup entre deux camps, pas une chasse ni une bête qui mord : la musique de bataille s'y fie (js/musique.js).
    const combat = !attacker.isAnimal && !target.isAnimal;
    if (attacker.def.projectile) {
      this.projectiles.push(new Projectile(this, attacker, target, damage));
      this.pushEvent({ type: 'shoot', x: attacker.x, y: attacker.y, player: attacker.playerIndex, combat, magie: attacker.player?.civ === 'mage' && !attacker.def.naval });
    } else {
      target.takeDamage(damage, attacker);
      // (Le Géant de givre : qui survit à son coup reste cassant un moment. Ni un bâtiment, ni un navire, ni une bête : Pouvoirs.cassante.)
      if (attacker.def.coupCassant && target.kind === 'unit' && !target.dead) target.cassantJusque = this.time + attacker.def.coupCassant;
      this.effects.push({ kind: 'hit', x: target.x, y: target.y - 6, life: 0.25, max: 0.25, par: attacker.type, civ: attacker.player?.civ, ...(sabre ? { sabre: atan2(target.y - attacker.y, target.x - attacker.x) } : {}) });
      this.pushEvent({ type: 'melee', x: attacker.x, y: attacker.y, player: attacker.playerIndex, combat });
      if (attacker.def.morsures > 1) this.morsuresVoisines(attacker, target);
      else if (attacker.def.balayage) this.balayer(attacker, target);
    }
  }

  /**
   * Le premier coup des Kazéens (`premierCoup`, js/config.js) : qui n'a pas frappé depuis un moment tire son sabre du fourreau, et ce
   * coup-là porte bien plus fort. L'attente : FOURREAU secondes, moins avec les Lames pliées. Sous leurs pétales, un coup sur deux en est un.
   */
  premierCoup(u) {
    const oui = this.time - u.sabreTire >= FOURREAU - (u.player.mods.lamesPliees || 0);
    u.sabreTire = !oui && this.pouvoirs.zones.length > 0 && this.pouvoirs.sousLesPetales(u) ? -99 : this.time;   // (dans les pétales : un coup ordinaire, et le sabre est déjà rengainé)
    return oui;
  }

  /**
   * Une fléchette des Océlans vient de toucher (`poison`, en secondes, js/config.js) : la blessure continue de faire mal un moment, sans que l'armure
   * y change rien. Un second trait ne s'ajoute pas : il fait seulement repartir la durée. Un soin l'arrête. Ni les bâtiments, ni les navires, ni les
   * engins, ni les bêtes, ni les squelettes. Le Venin de grenouille la fait durer deux fois plus, et enduit aussi les javelots (`poisonAppris`).
   */
  empoisonner(cible, tireur) {
    const camp = this.players[tireur.playerIndex], def = tireur.def;
    if (!camp || cible.dead || cible.kind !== 'unit' || cible.isAnimal || cible.def.naval || cible.def.os || cible.def.class === 'siege') return;
    const duree = camp.mods.veninLong ? (def.poison || 0) * 2 || def.poisonAppris || 0 : def.poison || 0;
    if (duree > 0) cible.venin = { jusque: Math.max(cible.venin ? cible.venin.jusque : 0, this.time + duree), camp: tireur.playerIndex };
  }

  /** Le poison à l'œuvre, à chaque pas. Rend faux si elle en meurt. */
  souffrirDuVenin(u, dt) {
    const { jusque, camp } = u.venin;
    if (this.time >= jusque) { u.venin = null; return true; }
    u.hp -= VENIN * dt;
    u.lastHitAt = this.time;
    if (u.hp > 0) return true;
    u.hp = 0;
    this.killEntity(u, { playerIndex: camp, x: u.x, y: u.y, dead: true, isAnimal: false, kind: 'sort', def: {} });
    return false;
  }

  /**
   * Le souffle en ligne du Dragon à la perle (`ligne`, js/config.js) : il file droit et brûle en passant tout ce qui s'y trouve d'ennemi, une
   * fois chacun, avec son armure. Ni les siens, ni les bêtes, ni qui se tient sous un dôme.
   */
  brulerEnPassant(pr) {
    const s = pr.source, joueur = this.players[s.playerIndex], touches = [];
    this.grid.forEachNear(pr.x, pr.y, TILE * 2.6, (e) => {
      if (e.dead || e.garrisonedIn || e.isAnimal || this.allies(e.playerIndex, s.playerIndex) || pr.brules.includes(e.id)) return;
      if (e.edgeDistanceTo(pr.x, pr.y) <= TILE * 0.55 && !this.pouvoirs.sousUnDome(e)) touches.push(e);
    });
    touches.sort((a, b) => a.id - b.id);
    for (const e of touches) {
      pr.brules.push(e.id);
      e.takeDamage(computeDamage(s.def, joueur, e), s);
      this.effects.push({ kind: 'brule', x: e.x, y: e.y - 6, life: 0.25, max: 0.25 });
    }
  }

  /**
   * Le coup du Sphinx : sa patte balaie tout ce qui se tient devant lui. Chaque troupe ennemie à sa portée, du
   * côté de sa cible et pas dans son dos, reçoit le même coup (chacune avec son armure) — autant qu'il y en a.
   * Ni hasard ni tir ami ; les bâtiments et les bêtes ne comptent pas. Là où l'Hydre mord trois ennemis au
   * plus, il n'a pas de limite : il vaut d'autant plus que la mêlée est serrée.
   */
  balayer(sphinx, cible) {
    const portee = sphinx.rangePx() + sphinx.radius;
    const ax = cible.x - sphinx.x, ay = cible.y - sphinx.y;
    const touches = [];
    this.grid.forEachNear(sphinx.x, sphinx.y, portee + TILE, (e) => {
      if (e === cible || e.dead || e.garrisonedIn || e.kind !== 'unit' || e.isAnimal) return;
      if (this.allies(e.playerIndex, sphinx.playerIndex)) return;
      if (e.edgeDistanceTo(sphinx.x, sphinx.y) > portee || (e.x - sphinx.x) * ax + (e.y - sphinx.y) * ay < 0) return;
      touches.push(e);
    });
    // (Dans l'ordre de naissance : le même résultat sur tous les appareils.)
    touches.sort((a, b) => a.id - b.id);
    for (const e of touches) {
      e.takeDamage(computeDamage(sphinx.def, sphinx.player, e), sphinx);
      this.effects.push({ kind: 'hit', x: e.x, y: e.y - 6, life: 0.25, max: 0.25 });
    }
    // (L'arc de sa patte, pour l'œil : voir Renderer.drawEffects.)
    this.effects.push({ kind: 'balayage', x: sphinx.x, y: sphinx.y, angle: atan2(ay, ax), rayon: portee, life: 0.3, max: 0.3 });
  }

  /**
   * Les autres têtes de l'Hydre : à chaque morsure, les troupes ennemies les
   * plus proches d'elle — à portée de cou, et devant elle : du côté de sa
   * cible, pas dans son dos — sont mordues aussi, jusqu'à `morsures` ennemis
   * en tout (chacun avec son armure). Ni hasard ni tir ami ; les bâtiments et
   * les bêtes ne comptent pas.
   */
  morsuresVoisines(hydre, cible) {
    const portee = hydre.rangePx() + hydre.radius;
    const ax = cible.x - hydre.x, ay = cible.y - hydre.y;
    const voisins = [];
    this.grid.forEachNear(hydre.x, hydre.y, portee + TILE, (e) => {
      if (e === cible || e.dead || e.garrisonedIn || e.kind !== 'unit' || e.isAnimal) return;
      if (this.allies(e.playerIndex, hydre.playerIndex)) return;
      const d = e.edgeDistanceTo(hydre.x, hydre.y);
      if (d > portee || (e.x - hydre.x) * ax + (e.y - hydre.y) * ay < 0) return;
      voisins.push({ e, d });
    });
    // Les plus proches d'abord ; à distance égale, l'ordre de naissance tranche.
    voisins.sort((a, b) => a.d - b.d || a.e.id - b.e.id);
    for (const { e } of voisins.slice(0, hydre.def.morsures - 1)) {
      e.takeDamage(computeDamage(hydre.def, hydre.player, e), hydre);
      this.effects.push({ kind: 'hit', x: e.x, y: e.y - 6, life: 0.25, max: 0.25 });
    }
  }

  /**
   * La Chaîne d'éclairs des Astréens : le tir qui vient de toucher saute sur l'ennemi le plus proche de sa cible,
   * à deux cases et demie au plus, pour une part des dégâts (calculés pour lui : son armure à lui). Une fois,
   * jamais sur un bâtiment ni une bête ; ni hasard ni tir ami. Les navires et les tours n'en profitent pas.
   */
  rebondir(pr) {
    const tireur = pr.source, joueur = this.players[tireur.playerIndex], de = pr.target;
    const portee = TILE * 2.5;
    let proche = null, d = Infinity;
    this.grid.forEachNear(de.x, de.y, portee + TILE, (e) => {
      if (e === de || e.dead || e.garrisonedIn || e.kind !== 'unit' || e.isAnimal || this.allies(e.playerIndex, tireur.playerIndex)) return;
      const ici = e.edgeDistanceTo(de.x, de.y);
      if (ici > portee || ici > d || (ici === d && e.id > proche.id)) return;
      proche = e; d = ici;
    });
    if (!proche) return;
    proche.takeDamage(Math.max(1, Math.round((computeDamage(tireur.def, joueur, proche) * joueur.mods.chaine) / 100)), tireur);
    this.effects.push({ kind: 'eclair', x: de.x, y: de.y - 10, x2: proche.x, y2: proche.y - 10, life: 0.22, max: 0.22 });
  }

  /**
   * Le boulet d'une catapulte touche le sol : tout ce qui se trouve dans son
   * rayon encaisse le coup (calculé pour chacun : armure et bonus contre les
   * bâtiments compris) — les troupes du camp du tireur aussi : on ne tire pas
   * dans une mêlée où l'on a des hommes. Sont épargnés la catapulte elle-même,
   * les bâtiments et les bêtes de son camp, et les bêtes sauvages.
   */
  impactDeZone(pr) {
    const rayon = pr.splash * TILE;
    const tireur = pr.source;
    const def = tireur.def, joueur = this.players[tireur.playerIndex] || this.gaia;
    const touches = [];
    this.grid.forEachNear(pr.x, pr.y, rayon + TILE * 2, (e) => {
      if (e.dead || e.garrisonedIn || e === tireur) return;
      if (this.allies(e.playerIndex, tireur.playerIndex) && (e.kind !== 'unit' || e.isAnimal)) return;
      if (e.isAnimal && e.playerIndex < 0) return;
      if (e.edgeDistanceTo(pr.x, pr.y) <= rayon && !this.pouvoirs.sousUnDome(e)) touches.push(e);
    });
    let amis = 0;
    for (const e of touches) {
      const degats = def ? computeDamage(def, joueur, e) : pr.damage;
      if (!this.allies(e.playerIndex, tireur.playerIndex)) { e.takeDamage(degats, tireur); continue; }
      // Tir ami : la troupe encaisse sans passer par onDamaged — ni riposte
      // contre sa propre catapulte, ni alerte d'attaque, ni victoire comptée.
      amis++;
      e.hp -= degats * this.pouvoirs.fragilite(e);
      e.lastHitAt = this.time;
      if (e.hp <= 0) { e.hp = 0; this.killEntity(e, null); }
    }
    // Le joueur l'apprend en clair, sans être harcelé : une fois par demi-minute.
    if (amis > 0 && tireur.playerIndex === this.humanIndex && this.time >= (this.avisTirAmi || 0)) {
      this.avisTirAmi = this.time + 30;
      this.pushEvent({ type: 'notice', text: txt`Votre ${nomDe(tireur.type, joueur.civ)} a touché vos propres troupes.` });
    }
    this.effects.push({ kind: 'impact', x: pr.x, y: pr.y, rayon, life: 0.5, max: 0.5, civ: tireur.player?.civ, naval: !!tireur.def?.naval });
    this.pushEvent({ type: 'melee', x: pr.x, y: pr.y, player: tireur.playerIndex, combat: true });
  }

  onDamaged(entity, source, amount) {
    this.pouvoirs.coup(entity, source);
    // (Un tireur que la jungle a déjà repris : personne ne sait d'où venait le trait, on ne lui répond pas.)
    const connu = source && this.pouvoirs.voile && source.playerIndex !== entity.playerIndex && this.pouvoirs.cachee(source, entity.playerIndex) ? null : source;
    // Riposte : une unité inoccupée rend les coups, sauf attitude « sans
    // attaque ». Les villageois ne se défendent que contre d'autres villageois
    // (comme dans AoE : face à un soldat, mieux vaut fuir ou se réfugier).
    // (Et pas contre un bâtiment que son camp réserve à l'assaut.)
    // (Ni un navire qui accoste, ni qui est sur sa passerelle : sous les traits, on finit de débarquer.)
    if (entity.kind === 'unit' && connu && !connu.dead && !entity.garrisonedIn && !entity.escale && !entity.passage
        && entity.stance !== 'passive' && !entity.def.heal
        && (entity.state === STATE.IDLE || (entity.state === STATE.MOVE && !entity.destination))
        && !this.laisseALAssaut(entity.playerIndex, connu)) {
      entity.attackEntity(connu, true);
    } else if (entity.kind === 'unit' && entity.isVillager && connu && !connu.dead
        && connu.kind === 'unit' && connu.isVillager && entity.state === STATE.IDLE) {
      entity.attackEntity(connu, true);
    }
    if (entity.enGarde && entity.state === STATE.MOVE && connu && !connu.dead && connu.kind === 'unit' && !connu.isAnimal
        && !this.allies(connu.playerIndex, entity.playerIndex)) this.seDefendreEnMarche(entity, connu);
    // Occupés sur un bâtiment, les soldats ne regardaient plus autour d'eux :
    // on les tuait dans le dos. Frappée par une troupe ennemie, l'unité se
    // retourne — et avec elle ses camarades qui la voient, eux aussi sur un
    // bâtiment : sinon ils tombent un à un devant moins nombreux qu'eux.
    if (entity.kind === 'unit' && !entity.isAnimal && connu && !connu.dead
        && connu.kind === 'unit' && !connu.isAnimal && !this.allies(connu.playerIndex, entity.playerIndex)) {
      // Ceux qui tapent le même bâtiment qu'elle n'ont pas à la voir : autour
      // d'un bâtiment de trois cases, deux soldats sur des faces opposées sont
      // à plus de cinq cases l'un de l'autre — la vue d'un milicien — et la
      // moitié du groupe tapait le mur pendant qu'on tuait l'autre.
      const assiege = entity.state !== STATE.ATTACK ? null
        : entity.reprise ? entity.reprise.batiment : entity.target;
      this.grid.forEachNear(entity.x, entity.y, VUE_MAX, (u) => {
        if (u.kind !== 'unit' || u.playerIndex !== entity.playerIndex || !u.peutRiposter(connu)) return;
        if (u === entity || u.target === assiege
            || dist(u.x, u.y, entity.x, entity.y) <= u.def.los * TILE) u.riposter(connu);
      });
    }
    // Abattre son propre cochon n'est pas une attaque.
    const abattage = entity.isAnimal && source && source.playerIndex === entity.playerIndex;
    if (entity.playerIndex === this.humanIndex && !abattage) {
      this.pushEvent({ type: 'underAttack', x: entity.x, y: entity.y, entity, combat: !!source && !source.isAnimal && !entity.isAnimal });
    }
  }

  killEntity(entity, source, silent = false) {
    if (entity.dead) return;
    entity.dead = true;
    if (entity.kind === 'building') this.debords.perime = true;
    entity.selected = false;
    this.byId.delete(entity.id);
    const owner = this.players[entity.playerIndex] || this.gaia;
    // Ce qu'un camp abat chez l'autre lui est compté, à son prix : le score s'en sert.
    const tueur = source && !this.allies(source.playerIndex, entity.playerIndex) ? this.players[source.playerIndex] : null;
    if (tueur && !entity.isAnimal && !entity.jusque) tueur.stats.destroyed += valeurDe(entity.def);
    this.pouvoirs.chute(entity, tueur);
    const os = this.ossements.tomber(entity);

    if (entity.kind === 'unit') {
      const i = this.units.indexOf(entity);
      if (i >= 0) this.units.splice(i, 1);
      // Mort à l'abri (supprimé par le joueur, par exemple) : sa place se libère,
      // sinon il compterait encore comme occupant et comme archer.
      if (entity.garrisonedIn) {
        const g = entity.garrisonedIn.garrison;
        const k = g.indexOf(entity);
        if (k >= 0) g.splice(k, 1);
        entity.garrisonedIn = null;
      }
      // Un navire coule avec tout son monde.
      if (entity.garrison && entity.garrison.length > 0) {
        const perdus = entity.garrison.splice(0);
        for (const u of perdus) { u.garrisonedIn = null; this.killEntity(u, source); }
        if (entity.playerIndex === this.humanIndex) this.pushEvent({ type: 'notice', text: txt`Navire coulé, avec ${perdus.length} des vôtres à bord` });
      }
      if (!entity.isAnimal && !entity.jusque) {   // (un squelette de passage n'est une perte pour personne)
        owner.stats.lost++;
        if (source && this.players[source.playerIndex]) this.players[source.playerIndex].stats.killed++;
      }
      // (Perdu en mer : l'eau se referme, rien ne reste.)
      const enMer = !entity.def.naval && this.map.planDe(entity.x, entity.y) >= 0;
      if (!enMer) this.effects.push({ kind: 'death', x: entity.x, y: entity.y, life: 1.2, max: 1.2, color: owner.color.main });
      // Le corps reste un moment à terre : une unité en 3D y joue sa chute
      // (voir Renderer.dessinerCadavres) ; les autres n'en dessinent rien.
      // Un squelette dont les os attendent un nécromancien n'en a pas besoin : ses os sont son corps (js/ossements.js).
      if (!entity.isAnimal && !enMer && !os) {
        this.effects.push({
          kind: 'cadavre', x: entity.x, y: entity.y, type: entity.type, facing: entity.facing,
          // La vue sous laquelle le rendu montrait la troupe (état d'affichage seul ; -1 sans rendu).
          vue: entity._vue3d ? entity._vue3d.k : -1,
          joueur: entity.playerIndex, life: 6, max: 6,
        });
      }
      if (entity.isAnimal) this.deposerCarcasse(entity);
    } else {
      const i = this.buildings.indexOf(entity);
      if (i >= 0) this.buildings.splice(i, 1);
      // La garnison périt avec le bâtiment (règle d'AoE).
      if (entity.garrison && entity.garrison.length > 0) {
        for (const occupant of entity.garrison.slice()) {
          occupant.garrisonedIn = null;
          this.killEntity(occupant, source);
        }
        entity.garrison.length = 0;
      }
      // Une ferme ne bloquait rien : « libérer » ses cases déboucherait celles
      // d'un voisin qui les occuperait.
      if (!entity.def.walkable && (!entity.def.rempart || entity.fonde)) entity.releaseTiles();
      this.remparts.retirer(entity);
      this.map.dirty = true;
      if (!silent) {
        this.effects.push({ kind: 'rubble', x: entity.x, y: entity.y, life: 12, max: 12, size: entity.size });
      }
      // Une ferme épuisée n'est replantée d'office que si l'automatisme est actif.
      // Une fondation annulée disparaît aussi en silence : elle n'est pas épuisée.
      if (silent && entity.type === 'farm' && entity.complete && entity.foodLeft <= 0) {
        if (owner.autoWorkers) this.reseedFarm(entity);
        else if (entity.playerIndex === this.humanIndex) {
          this.pushEvent({ type: 'notice', text: txt('Ferme épuisée — reconstruisez-la pour continuer.') });
        }
      }
      // En conquête, le dernier Centre-Ville tombé ne perd pas la partie tant
      // qu'il reste un bâtiment militaire (voir checkVictory) : le joueur doit
      // savoir qu'il ne tient plus qu'à eux, et quoi faire.
      if (!silent && entity.type === 'towncenter' && entity.playerIndex === this.humanIndex
          && this.mode.victory !== 'towncenter') {
        const restants = this.buildings.filter((b) => !b.dead && b.playerIndex === entity.playerIndex);
        if (!restants.some((b) => b.type === 'towncenter') && restants.some((b) => estMilitaire(b.def))) {
          const f = ficheDe('towncenter', owner.civ);
          // Rebâtir demande un villageois, et la garnison vient de périr avec le
          // bâtiment : sans lui, le conseil serait impossible à suivre.
          const batisseur = this.units.some((u) => !u.dead && u.playerIndex === entity.playerIndex && u.isVillager);
          this.pushEvent({
            type: 'notice',
            text: batisseur
              ? txt`${f.name} perdu${f.fem ? 'e' : ''} ! Rebâtissez ${f.fem ? 'une' : 'un'} ${f.name} : il ne vous reste que vos bâtiments militaires.`
              : txt`${f.name} perdu${f.fem ? 'e' : ''} ! Plus aucun ${nomDe('villager', owner.civ).toLowerCase()} pour rebâtir : il ne vous reste que vos troupes et vos bâtiments militaires.`,
          });
        }
      }
    }

    const e = this.entities.indexOf(entity);
    if (e >= 0) this.entities.splice(e, 1);
    this.recomputePopulation();
    if (!silent) this.pushEvent({ type: 'destroyed', entity, x: entity.x, y: entity.y, player: entity.playerIndex });
  }

  reseedFarm(farm) {
    const owner = this.players[farm.playerIndex];
    const cost = BUILDING_TYPES.farm.cost;
    if (!canAfford(owner.resources, cost)) return;
    // On ne replante que si un villageois travaillait encore dessus.
    const workers = this.units.filter((u) => u.playerIndex === farm.playerIndex && u.target === farm);
    if (workers.length === 0) return;
    payCost(owner.resources, cost);
    const site = this.spawnBuilding(farm.playerIndex, 'farm', farm.tx, farm.ty, false);
    for (const w of workers) w.buildAt(site);
  }

  // --- Économie -------------------------------------------------------------

  deposit(playerIndex, type, amount) {
    if (!type || amount <= 0) return;
    const p = this.players[playerIndex];
    p.resources[type] += amount;
    p.stats.gathered[type] += amount;
  }

  recomputePopulation() {
    for (const p of this.players) { p.pop = 0; p.popCap = 0; }
    for (const u of this.units) if (!u.dead && !u.isAnimal && !u.jusque) this.players[u.playerIndex].pop += u.def.pop || 1;   // (un squelette de passage n'occupe aucune place)
    for (const b of this.buildings) {
      if (b.dead || !b.complete || !b.def.popBonus) continue;
      this.players[b.playerIndex].popCap += b.def.popBonus;
    }
    const marge = this.mode.popStart || 0;
    for (const p of this.players) p.popCap = Math.min(this.popMax, p.popCap + marge + (p.index === this.humanIndex ? this.placesOffertes : 0));
  }

  /** Un villageois vient de se retrouver sans travail (gisement épuisé). */
  notifyIdleWorker(unit) {
    if (unit.playerIndex !== this.humanIndex || this.players[unit.playerIndex].parts) return;   // (les parts vont le reprendre)
    this.pushEvent({ type: 'idleWorker', unit, x: unit.x, y: unit.y });
  }

  /**
   * Affecte un villageois à une ressource : il rejoint le gisement le plus
   * proche de lui (ou une ferme alliée pour la nourriture).
   * @returns {boolean} false si plus rien à récolter de ce type dans la zone.
   */
  assignVillager(villager, type) {
    const target = this.findNearestResource(villager.x, villager.y, type, 40 * TILE, villager.playerIndex);
    if (!target) return false;
    // On passe par la répartition : un renfort évite les cases déjà occupées.
    if (target.kind === 'building') this.spreadFarmOrder([villager], target);
    else this.spreadGatherOrder([villager], target.tx, target.ty, type);
    return true;
  }

  /** Répartit les ouvriers d'un joueur selon des parts ({food, wood, gold}, en %), et les tient ensuite ; null les lâche (js/parts.js). */
  repartirOuvriers(playerIndex, parts) { return repartir(this, playerIndex, parts); }

  /** Chantiers d'un joueur : bâtiments posés mais pas encore terminés. */
  constructionSites(playerIndex) {
    return this.buildings.filter((b) => !b.dead && !b.complete && b.playerIndex === playerIndex);
  }

  /**
   * Ouvriers affectés à un chantier — ceux qui frappent comme ceux qui y
   * marchent encore. `builderCount` ne compte que les premiers : il sert au
   * rendement, pas à savoir si un renfort est déjà en route.
   */
  buildersOn(site) {
    let n = 0;
    for (const u of this.units) {
      if (u.dead || !u.isVillager) continue;
      if (u.state === STATE.BUILD && u.target === site) n++;
    }
    return n;
  }

  /**
   * Envoie un villageois prêter main-forte. À distance comparable, le chantier
   * qui manque de bras passe devant : le rendement décroît, un septième ouvrier
   * sur la même maison ne sert plus à grand-chose.
   */
  assignBuilder(villager, sites = null) {
    const list = (sites || this.constructionSites(villager.playerIndex))
      .filter((b) => !b.dead && !b.complete);
    if (list.length === 0) return null;
    const crowdPenalty = carre(6 * TILE);
    let best = null, bestScore = Infinity;
    for (const site of list) {
      const score = dist2(villager.x, villager.y, site.x, site.y)
        + this.buildersOn(site) * crowdPenalty;
      if (score < bestScore) { bestScore = score; best = site; }
    }
    if (!best) return null;
    villager.buildAt(best);
    return best;
  }

  notifyPopBlocked(playerIndex) {
    if (playerIndex !== this.humanIndex || this.popWarnCooldown > 0) return;
    this.popWarnCooldown = 12;
    this.pushEvent({ type: 'notice', text: txt('Population maximale atteinte — construisez des maisons.') });
  }

  // --- Production -----------------------------------------------------------

  canTrain(building, unitType) {
    const player = this.players[building.playerIndex];
    const def = UNIT_TYPES[unitType];
    if (!def || !building.complete) return { ok: false, reason: txt('Bâtiment en construction') };
    if (this.interditesParLaRegle.has(unitType)) return { ok: false, reason: txt('La règle du défi l’interdit') };
    if (player.interdites.has(unitType)) return { ok: false, reason: txt('Troupe à débloquer') };
    if ((def.age || 0) > player.age) return { ok: false, reason: txt`Âge requis : ${AGES[def.age].name}` };
    if (def.naval && !building.misALeau(unitType)) return { ok: false, reason: txt('Eaux trop étroites pour ce navire') };
    if (building.queue.length >= 8) return { ok: false, reason: txt('File d’attente pleine') };
    if (!canAfford(player.resources, def.cost)) return { ok: false, reason: txt('Ressources insuffisantes') };
    return { ok: true };
  }

  /** Le temps, en secondes, que ce camp met à former cette troupe (certains peuples forment leurs soldats plus vite). */
  tempsDeFormation(playerIndex, unitType) {
    const def = UNIT_TYPES[unitType], soldat = unitType !== 'villager' && !def.naval;
    return soldat ? (def.trainTime * 100) / (this.players[playerIndex].mods.formation || 100) : def.trainTime;
  }

  trainUnit(building, unitType) {
    const check = this.canTrain(building, unitType);
    if (!check.ok) {
      if (building.playerIndex === this.humanIndex) this.pushEvent({ type: 'notice', text: check.reason });
      return false;
    }
    const def = UNIT_TYPES[unitType];
    payCost(this.players[building.playerIndex].resources, def.cost);
    const temps = this.tempsDeFormation(building.playerIndex, unitType);
    building.enqueue({ kind: 'unit', id: unitType, timeLeft: temps, total: temps, cost: def.cost });
    return true;
  }

  canResearch(building, techId) {
    const tech = TECHS[techId];
    const player = this.players[building.playerIndex];
    if (!tech || !building.complete) return { ok: false, reason: txt('Indisponible') };
    // (La technologie d'un autre peuple n'est pas pour lui.)
    if (tech.civ && tech.civ !== player.civ) return { ok: false, reason: txt('Indisponible') };
    if (player.techs.has(techId)) return { ok: false, reason: txt('Déjà recherché') };
    // En cours dans N'IMPORTE LEQUEL de ses bâtiments : deux forges (ou deux
    // Centres-Villes) la paieraient et l'appliqueraient deux fois.
    if (this.buildings.some((b) => !b.dead && b.playerIndex === building.playerIndex
        && b.queue.some((q) => q.kind === 'tech' && q.id === techId))) {
      return { ok: false, reason: txt('Déjà en cours') };
    }
    if (tech.age > player.age) return { ok: false, reason: txt`Âge requis : ${AGES[tech.age].name}` };
    if (building.queue.length >= 8) return { ok: false, reason: txt('File d’attente pleine') };
    if (!canAfford(player.resources, tech.cost)) return { ok: false, reason: txt('Ressources insuffisantes') };
    return { ok: true };
  }

  researchTech(building, techId) {
    const check = this.canResearch(building, techId);
    if (!check.ok) {
      if (building.playerIndex === this.humanIndex) this.pushEvent({ type: 'notice', text: check.reason });
      return false;
    }
    const tech = TECHS[techId];
    payCost(this.players[building.playerIndex].resources, tech.cost);
    building.enqueue({ kind: 'tech', id: techId, timeLeft: tech.time, total: tech.time, cost: tech.cost });
    return true;
  }

  completeProduction(building, item) {
    if (item.kind === 'unit') {
      // (Les squelettes sortent à plusieurs pour un seul prix : `paire`, js/config.js.)
      for (let k = this.defTroupe(item.id, building.playerIndex).paire || 1; k > 0; k--) this.sortirDuBatiment(building, item);
    } else if (item.kind === 'tech') {
      this.applyTech(this.players[building.playerIndex], item.id);
      this.pushEvent({ type: 'tech', id: item.id, player: building.playerIndex });
    }
  }

  /** Une troupe toute neuve sort de son bâtiment, et va où il l'envoie. */
  sortirDuBatiment(building, item) {
    const spawn = (UNIT_TYPES[item.id].naval && building.misALeau(item.id)) || building.spawnPoint();
    const unit = this.spawnUnit(building.playerIndex, item.id, spawn.x, spawn.y);
    this.players[building.playerIndex].stats.trained++;
    const banc = unit.def.peche && building.rally
      ? bancPres(this.map, Math.floor(building.rally.x / TILE), Math.floor(building.rally.y / TILE)) : null;
    if (banc) {
      unit.pecher(banc.tx, banc.ty);   // ralliement sur un banc de poissons : le bateau s'y met d'office
    } else if (building.rally) {
      const rallyEntity = building.rallyEntity && !building.rallyEntity.dead ? building.rallyEntity : null;
      const r = building.rallyResource;
      if (unit.isVillager && rallyEntity && rallyEntity.kind === 'building'
          && rallyEntity.playerIndex === building.playerIndex
          && (!rallyEntity.complete || rallyEntity.type === 'farm')) {
        // Ralliement sur un chantier ou une ferme : le villageois s'y met
        // direct — une ferme encore en chantier se bâtit d'abord.
        if (rallyEntity.complete) unit.gatherFarm(rallyEntity);
        else unit.buildAt(rallyEntity);
      } else if (unit.isVillager && r && this.map.resourceAt(r.tx, r.ty)) {
        // Point de ralliement sur une ressource : le villageois s'y met direct.
        unit.gatherAt(r.tx, r.ty);
      } else {
        // Tout autre point (un camp, une maison, le sol) : on s'y rend.
        unit.moveTo(building.rally.x, building.rally.y, !unit.isVillager);
      }
    }
    this.pushEvent({ type: 'trained', unit, player: building.playerIndex });
  }

  cancelProduction(building, index) {
    const item = building.queue[index];
    if (!item) return;
    building.queue.splice(index, 1);
    const stock = this.players[building.playerIndex].resources;
    for (const key in item.cost) stock[key] += item.cost[key];
  }

  applyTech(player, techId) {
    if (player.techs.has(techId)) return;   // une technologie ne s'applique qu'une fois
    player.techs.add(techId);
    const mods = player.mods;
    switch (techId) {
      case 'wheelbarrow': mods.villagerSpeed += 0.15; mods.villagerCarry += 3; break;
      case 'forging': mods.attackMelee += 1; break;
      case 'fletching': mods.attackPierce += 1; mods.range += 1; break;
      case 'scaleArmor': mods.meleeArmor += 1; mods.pierceArmor += 1; break;
      // Les Atlantes : toute l'infanterie gagne dix points de vie — celle qui est là, et celle qui viendra (spawnUnit).
      case 'ecailles':
        mods.vieInfanterie += 10;
        for (const u of this.units) {
          if (!u.dead && u.playerIndex === player.index && u.def.class === 'infantry') { u.maxHp += 10; u.hp += 10; }
        }
        break;
      // Les Solariens : toute l'armée marche dix pour cent plus vite (Unit.speedPx).
      case 'marche': mods.vitesseArmee += 10; break;
      // Les Gorvaks : une troupe blessée cogne plus fort (voir attaquer, plus haut).
      case 'rage': mods.rage += 3; break;
      // Les Astréens : le tir de leurs troupes rebondit, pour cinquante pour cent des dégâts (rebondir).
      case 'chaine': mods.chaine = 50; break;
      // Les Boréens : au corps à corps, leurs troupes ignorent un peu de l'armure d'en face (computeDamage, js/entities.js).
      case 'haches': mods.perceArmure += 2; break;
      // Sans-Repos : les os attendent plus longtemps, et se relèvent entiers (js/ossements.js).
      case 'rites': mods.osDurables = 20; mods.vieRelevee = 100; break;
      // Kazéens : leur premier coup revient plus vite, et passe l'armure (premierCoup, performAttack).
      case 'lames': mods.lamesPliees = 3; break;
      // Océlans : leur poison dure deux fois plus, et les javelots en portent aussi (empoisonner).
      case 'venin': mods.veninLong = 1; break;
    }
  }

  // --- Âges -----------------------------------------------------------------

  /**
   * Les bâtiments que l'âge suivant exige (`requis`, dans AGES) et que le
   * joueur n'a pas encore TERMINÉS : il lui en manque `manque`, à prendre
   * parmi `types`. `ok` quand il ne manque rien.
   */
  conditionAge(player) {
    const requis = (AGES[player.age + 1] || {}).requis;
    if (!requis) return { ok: true, manque: 0, types: [] };
    const types = requis.types.filter((type) => !this.buildings.some(
      (b) => !b.dead && b.complete && b.playerIndex === player.index && b.type === type));
    const manque = Math.max(0, (requis.nombre || requis.types.length) - (requis.types.length - types.length));
    return { ok: manque === 0, manque, types };
  }

  /**
   * La condition dite au joueur, avec les noms de sa civilisation : « Il faut
   * une Caserne et un Moulin », « Il faut encore un bâtiment parmi : … ». Un
   * chantier ouvert compte comme acquis — il reste à le finir, et on le dit.
   * Chaîne vide si la condition est remplie.
   */
  raisonAge(player) {
    const c = this.conditionAge(player);
    if (c.ok) return '';
    const nom = (type) => nomDe(type, player.civ);
    const enChantier = (type) => this.buildings.some(
      (b) => !b.dead && b.playerIndex === player.index && b.type === type);
    const chantiers = c.types.filter(enChantier), aPoser = c.types.filter((type) => !enChantier(type));
    const reste = c.manque - chantiers.length;
    if (reste <= 0) return txt`Chantier à terminer d’abord : ${chantiers.map(nom).join(', ')}`;
    // (Une phrase entière par cas : l'ordre des mots et les articles changent d'une langue à l'autre.)
    if (reste < aPoser.length) {
      const parmi = aPoser.map(nom).join(', ');
      return reste > 1 ? txt`Il faut ${reste} bâtiments parmi : ${parmi}` : txt`Il faut encore un bâtiment parmi : ${parmi}`;
    }
    const avecArticle = aPoser.map((type) => (ficheDe(type, player.civ).fem ? txt`une ${nom(type)}` : txt`un ${nom(type)}`));
    const dernier = avecArticle.pop();
    return avecArticle.length ? txt`Il faut ${avecArticle.join(', ')} et ${dernier}` : txt`Il faut ${dernier}`;
  }

  canAdvanceAge(building) {
    const player = this.players[building.playerIndex];
    const next = AGES[player.age + 1];
    if (!next) return { ok: false, reason: txt('Âge maximal atteint') };
    if (player.ageProgress) return { ok: false, reason: txt('Passage déjà en cours') };
    if (!building.complete || building.type !== 'towncenter') return { ok: false, reason: txt('Centre-Ville requis') };
    // Les bâtiments exigés d'abord : le message dit lesquels. Le prix ensuite.
    const raison = this.raisonAge(player);
    if (raison) return { ok: false, reason: raison };
    if (!canAfford(player.resources, next.cost)) return { ok: false, reason: txt('Ressources insuffisantes') };
    return { ok: true };
  }

  advanceAge(building) {
    const check = this.canAdvanceAge(building);
    if (!check.ok) {
      if (building.playerIndex === this.humanIndex) this.pushEvent({ type: 'notice', text: check.reason });
      return false;
    }
    const player = this.players[building.playerIndex];
    const next = AGES[player.age + 1];
    payCost(player.resources, next.cost);
    // Le prix payé est noté, comme pour une file : c'est lui que raser le porteur rend.
    player.ageProgress = { timeLeft: next.time, total: next.time, building, cost: { ...next.cost } };
    return true;
  }

  updateAgeProgress(player, dt) {
    if (!player.ageProgress) return;
    // Le Centre-Ville qui portait le passage est tombé : il s'arrête là, perdu
    // comme la file d'un bâtiment détruit. Avant, l'âge arrivait quand même.
    const porteur = player.ageProgress.building;
    if (porteur && porteur.dead) {
      player.ageProgress = null;
      if (player.index === this.humanIndex) {
        this.pushEvent({ type: 'notice', text: txt`Passage d’âge interrompu : votre ${nomDe('towncenter', player.civ)} est tombé.` });
      }
      return;
    }
    player.ageProgress.timeLeft -= dt;
    if (player.ageProgress.timeLeft > 0) return;
    player.ageProgress = null;
    player.age++;
    this.pushEvent({ type: 'age', player: player.index, age: player.age });
  }

  // --- Construction ---------------------------------------------------------

  canPlace(playerIndex, type, tx, ty, ignoreFog = false) {
    const def = BUILDING_TYPES[type], brouillard = ignoreFog ? null : this.brouillardDe(playerIndex);
    const player = this.players[playerIndex];
    if (!def) return false;
    if ((def.age || 0) > player.age) return false;
    if (def.requires && !this.buildings.some(
      (b) => b.playerIndex === playerIndex && b.type === def.requires && b.complete && !b.dead)) return false;
    if (def.limit) {
      const count = this.buildings.filter((b) => b.playerIndex === playerIndex && b.type === type && !b.dead).length;
      if (count >= def.limit) return false;
    }
    if (def.portail) return !!this.remparts.planPortail(playerIndex, tx, ty);
    // (Une tour s'insère dans un rempart : ses propres morceaux de mur lui cèdent la place.)
    const cede = (x, y) => { const m = def.surMur && this.remparts.en(x, y); return !!m && m.type === 'mur' && m.playerIndex === playerIndex; };
    for (let y = ty; y < ty + def.size; y++) {
      for (let x = tx; x < tx + def.size; x++) {
        if (!this.map.inBounds(x, y)) return false;
        if (cede(x, y)) continue;
        const i = this.map.idx(x, y);
        if (this.map.glace && this.map.glace[i]) return false;   // (on ne bâtit pas sur la glace, pas même un port)
        // (Un port tient sur l'eau comme sur la terre ferme.)
        const libre = def.rive && this.map.terrain[i] === TERRAIN.WATER ? this.map.blocked[i] & ~BLOCK.TERRAIN : this.map.blocked[i];
        if (libre !== 0) return false;
        // Une carcasse ne bloque pas sa case : elle finissait sous le bâtiment.
        if (this.map.resources.has(i)) return false;
        if (brouillard && !brouillard.explored[i]) return false;
      }
    }
    if (def.rive && capDuPort(this.map, tx, ty) < 0) return false;
    // Une ferme se traverse — elle ne bloque pas ses cases — mais elle occupe
    // le terrain : on ne bâtit pas dessus, pas même une autre ferme. Avant,
    // l'IA empilait ses fermes, et une maison posée sur une ferme devenait
    // traversable quand la ferme s'épuisait.
    // (De même un mur tracé que personne n'a commencé.)
    if (this.buildings.some((b) => !b.dead && (b.def.walkable || (b.def.rempart && !b.fonde && !cede(b.tx, b.ty)))
        && tx < b.tx + b.size && b.tx < tx + def.size && ty < b.ty + b.size && b.ty < ty + def.size)) return false;
    // Sans case libre sur le pourtour, personne ne pourrait venir le bâtir.
    if (!def.walkable && !this.hasAccessAround(tx, ty, def.size)) return false;
    return true;
  }

  /** Y a-t-il une case libre autour de l'emprise ? */
  hasAccessAround(tx, ty, size) {
    for (let y = ty - 1; y <= ty + size; y++) {
      for (let x = tx - 1; x <= tx + size; x++) {
        const inside = x >= tx && x < tx + size && y >= ty && y < ty + size;
        if (inside) continue;
        if (this.map.inBounds(x, y) && !this.map.isBlocked(x, y) && !(this.map.glace && this.map.glace[this.map.idx(x, y)])) return true;   // (la glace ne compte pas : elle fondra)
      }
    }
    return false;
  }

  /**
   * Rase un bâtiment sur ordre de son propriétaire : les occupants sortent
   * vivants, et ce qui était payé d'avance est rendu — la file, une recherche,
   * un passage d'âge en cours. Avant, « Détruire » tuait la garnison et
   * emportait la file sans rien rendre, quand annuler un chantier rend tout.
   * (Détruit par l'ennemi, le bâtiment emporte toujours sa garnison.)
   * @returns {{sortis: number, rembourse: boolean}}
   */
  raserBatiment(building) {
    if (!building || building.dead) return { sortis: 0, rembourse: false };
    const sortis = building.releaseGarrison().length;
    const player = this.players[building.playerIndex];
    let rembourse = building.queue.length > 0;
    while (building.queue.length > 0) this.cancelProduction(building, building.queue.length - 1);
    if (player && player.ageProgress && player.ageProgress.building === building) {
      // Le prix payé, pas celui du jour : une partie reprise peut dater d'avant un changement de prix.
      const cost = player.ageProgress.cost || {};
      for (const key in cost) player.resources[key] += cost[key];
      player.ageProgress = null;
      rembourse = true;
    }
    this.killEntity(building, null, false);
    return { sortis, rembourse };
  }

  /** Annule un chantier non terminé et rembourse sa mise. */
  cancelConstruction(site) {
    if (!site || site.dead || site.complete) return false;
    const stock = this.players[site.playerIndex].resources;
    for (const key in site.def.cost) stock[key] += site.def.cost[key];
    for (const u of this.units) {
      if (u.target !== site) continue;
      u.target = null;
      u.state = STATE.IDLE;
      if (u.nextQueuedBuild) u.nextQueuedBuild();   // on enchaîne sur la file
    }
    this.killEntity(site, null, true);
    return true;
  }

  placeBuilding(playerIndex, type, tx, ty, builders = []) {
    const def = BUILDING_TYPES[type];
    const player = this.players[playerIndex];
    if (def.rempart) {
      const portail = def.portail ? this.remparts.planPortail(playerIndex, tx, ty) : null;
      const { poses } = this.remparts.poser(playerIndex, portail ? portail.cases : [{ tx, ty }], portail ? [{ tx, ty }] : [], builders);
      return poses.find((b) => b.type === type) || null;
    }
    if (!this.canPlace(playerIndex, type, tx, ty)) {
      if (playerIndex === this.humanIndex) this.pushEvent({ type: 'notice', text: txt('Emplacement impossible ici.') });
      return null;
    }
    if (!canAfford(player.resources, def.cost)) {
      if (playerIndex === this.humanIndex) this.pushEvent({ type: 'notice', text: txt('Ressources insuffisantes.') });
      return null;
    }
    payCost(player.resources, def.cost);
    if (def.surMur) for (let y = ty; y < ty + def.size; y++) for (let x = tx; x < tx + def.size; x++) { const m = this.remparts.en(x, y); if (m) this.remparts.oter(m); }
    const site = this.spawnBuilding(playerIndex, type, tx, ty, false);
    // Poser un bâtiment sur des unités les emprisonnait : la grille se bloque
    // sous leurs pieds et plus aucun pas ne leur est permis. On les pousse dehors.
    // (Ici et pas dans spawnBuilding : la reprise d'une sauvegarde passe par
    // spawnBuilding, et elle doit rejouer l'état tel quel.)
    if (!def.walkable) this.evictUnitsFrom(site);
    player.stats.built++;   // (les morceaux de mur ne se comptent pas : ils ne passent pas par ici)
    // Pose d'un nouveau bâtiment : les ouvriers déjà sur un chantier
    // l'ajoutent à leur file au lieu d'abandonner ce qu'ils font.
    for (const b of builders) if (b.isVillager) b.buildAt(site, true);
    this.pushEvent({ type: 'placed', building: site, player: playerIndex });
    return site;
  }

  onBuildingCompleted(building) {
    this.debords.perime = true;
    this.recomputePopulation();
    this.map.dirty = true;
    // (Une ligne de mur s'annonce une fois, à son dernier morceau.)
    if (building.type !== 'mur' || !this.buildings.some((b) => !b.dead && !b.complete && b.type === 'mur' && b.playerIndex === building.playerIndex)) {
      this.pushEvent({ type: 'built', building, player: building.playerIndex });
    }
    if (building.def.rempart) this.remparts.prevenir(building.playerIndex);
    // Achevé sous les coups, il reste abîmé : ses bâtisseurs ont fini quand
    // même. Sans cela ils enchaînaient d'eux-mêmes sur la réparation, et les
    // coups reçus pendant le chantier s'effaçaient encore — un peu plus tard.
    if (building.hp < building.maxHp) {
      for (const u of this.units) {
        if (!u.dead && u.state === STATE.BUILD && u.target === building) u.chantierAcheve(building);
      }
    }
  }

  // --- Ordres du joueur -----------------------------------------------------

  /**
   * Ce que vise un ordre donné en ce point, ou null : le sol. À l'interface de le demander, et de le dire dans l'ordre : elle
   * seule sait ce que montre l'écran, et de combien le doigt déborde.
   */
  cibleDe(playerIndex, worldX, worldY, tolerance = TILE * 0.6) {
    // Un ennemi sous le doigt l'emporte sur un allié : quand on a ses troupes
    // en main et qu'on touche une mêlée, l'intention est d'attaquer.
    // Un animal ne se vise qu'en le touchant vraiment : avec la tolérance du
    // doigt, un cerf qui passe transformerait chaque ordre de marche en chasse.
    const sansBeteFrolee = (e) => (e && e.isAnimal && this.hitTest(e, worldX, worldY, 0) < 0 ? null : e);
    return sansBeteFrolee(this.enemyAt(worldX, worldY, playerIndex, tolerance))
      || sansBeteFrolee(this.entityAt(worldX, worldY, null, tolerance, playerIndex));
  }

  /** Ordre contextuel : la cible détermine l'action (déplacer / attaquer / récolter / construire). */
  commandUnits(units, worldX, worldY, options = {}) {
    if (!units || units.length === 0) return null;
    const playerIndex = units[0].playerIndex;
    // Tolérance par défaut généreuse : le moteur doit rester jouable même
    // appelé sans contexte d'affichage (tests, IA). L'interface la remplace par
    // une valeur calculée sur le zoom courant.
    const tolerance = options.tolerance ?? TILE * 0.6;
    // `options.cible` : l'interface a déjà reconnu ce qui est sous le doigt, ou
    // qu'il n'y a là que le sol (null) — on ne le redevine pas d'après le point.
    const target = options.cible !== undefined ? options.cible : this.cibleDe(playerIndex, worldX, worldY, tolerance);
    let res = this.resourceNear(worldX, worldY);
    if (res && res.type === POUSSIERE && !this.pouvoirs.puise(playerIndex)) res = null;   // (un puits d'étoiles : pour les autres, du sol)

    // Sa propre bête sous le doigt : les villageois l'abattent — elle finit en
    // nourriture au village.
    if (target && target.isAnimal && target.playerIndex === playerIndex && !target.dead) {
      const villagers = units.filter((u) => u.isVillager);
      if (villagers.length) {
        for (const v of villagers) v.attackEntity(target);
        return { kind: 'hunt', target, workers: villagers.length };
      }
    }
    // Un allié blessé sous le doigt, une soigneuse en main : elle va le soigner.
    if (target && target.playerIndex === playerIndex && target.kind === 'unit' && !target.isAnimal
        && !target.dead && target.hp < target.maxHp) {
      const soigneuses = units.filter((u) => u.def.heal && u !== target);
      if (soigneuses.length) {
        for (const s of soigneuses) s.attackEntity(target);
        return { kind: 'heal', target };
      }
    }
    // Un de ses navires sous le doigt, et des troupes à terre en main : elles montent à bord.
    if (target && target.playerIndex === playerIndex && target.kind === 'unit' && target.def.transport
        && units.some((u) => this.transport.peutMonter(target, u))) {
      const partis = this.transport.embarquer(units, target);
      if (partis > 0) return { kind: 'embarquer', target, workers: partis };
    }
    // (Ni soi ni un allié : on n'attaque que l'autre bord — et les bêtes.)
    if (target && !this.allies(target.playerIndex, playerIndex) && !target.dead) {
      const combattants = [];
      for (const u of units) {
        if (u.isVillager && target.kind === 'building' && !target.complete) continue;
        // Un navire chargé, une cible trop loin dans les terres pour ses armes : ce sont ses troupes qui y vont.
        if (u.garrison && u.garrison.length > 0 && this.transport.horsDePortee(u, target) && this.transport.debarquer(u, target.x, target.y)) continue;
        if (u.def.peche) { u.moveTo(worldX, worldY); continue; }
        combattants.push(u);
      }
      // Les soigneuses n'attaquent pas : elles suivent la troupe, dans son dos (js/formation.js).
      this.formation.attaquer(combattants, target);
      return { kind: target.isAnimal ? 'hunt' : 'attack', target, workers: units.filter((u) => u.isVillager).length };
    }
    if (target && target.playerIndex === playerIndex && target.kind === 'building') {
      const villagers = units.filter((u) => u.isVillager);
      // Des bateaux chargés, et leur port sous le doigt : ils y vident leurs filets.
      const charges = target.complete && target.def.rive ? units.filter((u) => u.def.peche && u.carry.amount > 0) : [];
      if (charges.length) {
        for (const u of charges) u.livrer(target);
        return { kind: 'livrer', target, workers: charges.length };
      }
      if (!target.complete && villagers.length) {
        for (const v of villagers) v.buildAt(target);
        // Les soldats du groupe se rendent sur place : ils couvrent le chantier
        // au lieu de rester plantés là où ils étaient.
        for (const u of units) if (!u.isVillager) u.moveTo(worldX, worldY, options.aggressive);
        return { kind: 'build', target, workers: villagers.length };
      }
      // Bâtiment intact pouvant abriter : on s'y réfugie (règle d'AoE).
      if (target.complete && target.def.garrison && target.hp >= target.maxHp
          && units.some((u) => target.canGarrison(u))) {
        this.garrisonUnits(units, target);
        return { kind: 'garrison', target };
      }
      if (target.type === 'farm' && villagers.length) {
        const spread = this.spreadFarmOrder(villagers, target);
        return { kind: 'gather', target, workers: villagers.length, spread };
      }
      if (target.hp < target.maxHp && villagers.length) {
        for (const v of villagers) v.buildAt(target);
        return { kind: 'repair', target, workers: villagers.length };
      }
    }
    const pecheurs = units.filter((u) => u.def.peche);
    if (pecheurs.length) {
      const banc = bancPres(this.map, Math.floor(worldX / TILE), Math.floor(worldY / TILE), 2);
      if (banc) {
        for (const u of units) if (u.def.peche) u.pecher(banc.tx, banc.ty); else u.moveTo(worldX, worldY, options.aggressive);
        return { kind: 'gather', res: banc, workers: pecheurs.length, spread: 1 };
      }
    }
    if (res) {
      const villagers = units.filter((u) => u.isVillager);
      if (villagers.length) {
        const spread = this.spreadGatherOrder(villagers, res.tx, res.ty, res.type);
        const others = units.filter((u) => !u.isVillager);
        for (const u of others) u.moveTo(worldX, worldY, options.aggressive);
        return { kind: 'gather', res, workers: villagers.length, spread };
      }
    }
    // Des navires chargés envoyés à terre : ils y posent leurs troupes. (Le reste du groupe s'y rend.)
    const charges = units.filter((u) => u.garrison && u.garrison.length > 0);
    if (charges.length && this.map.planDe(worldX, worldY) < 0) {
      const partis = charges.filter((u) => this.transport.debarquer(u, worldX, worldY));
      const autres = units.filter((u) => !partis.includes(u));
      if (autres.length) this.formationMove(autres, worldX, worldY, options.aggressive);
      if (partis.length) return { kind: 'debarquer', workers: partis.reduce((n, u) => n + u.garrison.length, 0) };
      return { kind: 'move' };
    }
    this.formationMove(units, worldX, worldY, options.aggressive);
    // Partis l'esprit libre, les soldats se défendront en chemin ; rappelés d'un combat, ils rentrent sans se retourner.
    if (options.garde) for (const u of units) u.enGarde = !u.isVillager && !u.isAnimal && !u.def.peche && u.state === STATE.MOVE;
    return { kind: 'move' };
  }

  /** Y en a-t-il un, dans ce groupe, qui se bat ou qu'on vient de frapper ? L'ordre de marche qui suit est alors un repli. */
  auCombat(units) {
    return units.some((u) => u.state === STATE.ATTACK || this.time - u.lastHitAt < 3);
  }

  /**
   * Une troupe en marche est frappée par une autre : elle rend les coups, ses
   * camarades de marche aussi, puis tous reprennent leur chemin. (Une tour qu'on
   * longe ne les arrête pas : seule une troupe se combat en passant.)
   */
  seDefendreEnMarche(unit, assaillant) {
    this.grid.forEachNear(unit.x, unit.y, VUE_MAX, (u) => {
      if (u.kind !== 'unit' || u.dead || u.garrisonedIn || u.playerIndex !== unit.playerIndex) return;
      if (!u.enGarde || u.state !== STATE.MOVE || !u.destination || u.stance === 'passive') return;
      const but = u.destination;
      u.enGarde = false;
      if (u === unit && !u.def.heal && u.stance !== 'standGround') {
        u.attackEntity(assaillant, true);
        if (u.target === assaillant) { u.rallyAfterFight = but; return; }
      }
      u.state = STATE.ATTACK_MOVE;
    });
  }

  /**
   * Toucher un des siens, des unités en main : est-ce un ordre ? Des ouvriers
   * et un bâtiment achevé mais abîmé : 'repair'. Des soigneuses seules et un
   * allié blessé : 'heal'. Sinon null — l'appui sélectionne, comme toujours.
   * Sans cette règle, réparer et soigner n'existaient qu'au clic droit : au
   * doigt, un Centre-Ville entamé ne remontait jamais. (Une ferme reste un
   * poste de récolte ; un groupe mêlé à une soigneuse garde l'appui pour
   * choisir une de ses troupes dans la mêlée.)
   */
  ordreSurAllie(units, entity) {
    if (!entity || entity.dead || !units || units.length === 0) return null;
    if (entity.playerIndex !== units[0].playerIndex || entity.hp >= entity.maxHp) return null;
    if (entity.kind === 'building') {
      return entity.complete && entity.type !== 'farm' && units.some((u) => u.isVillager) ? 'repair' : null;
    }
    return !entity.isAnimal && units.every((u) => u.def.heal) && units.some((u) => u !== entity) ? 'heal' : null;
  }

  /** Cases exploitables d'un type donné autour d'un point. */
  collectResourceTiles(tx, ty, type, radius) {
    const out = [];
    for (let y = ty - radius; y <= ty + radius; y++) {
      for (let x = tx - radius; x <= tx + radius; x++) {
        const res = this.map.resourceAt(x, y);
        if (res && res.type === type && !res.inaccessible && this.map.hasOpenNeighbour(x, y)) {
          out.push({ tx: x, ty: y });
        }
      }
    }
    return out;
  }

  /**
   * Qui travaille déjà où : nombre de villageois par case de gisement et par
   * ferme. Sert à ne pas entasser tout le monde au même endroit.
   */
  gatherOccupancy(playerIndex, exclude) {
    const tiles = new Map();
    const farms = new Map();
    for (const u of this.units) {
      if (u.dead || u.playerIndex !== playerIndex || !u.isVillager) continue;
      if (exclude && exclude.has(u)) continue;
      if (u.resourceTile) {
        const key = u.resourceTile.tx + ',' + u.resourceTile.ty;
        tiles.set(key, (tiles.get(key) || 0) + 1);
      } else if (u.target && u.target.type === 'farm') {
        farms.set(u.target.id, (farms.get(u.target.id) || 0) + 1);
      }
    }
    return { tiles, farms };
  }

  /**
   * Gisement sous le doigt, avec une case de tolérance : au zoom d'un
   * téléphone, une case fait une vingtaine de pixels à l'écran et viser juste
   * est illusoire. Sans cela, un doigt qui rate l'arbre d'un cheveu donne un
   * ordre de déplacement, et le villageois reste planté à côté.
   */
  resourceNear(worldX, worldY) {
    const tx = Math.floor(worldX / TILE), ty = Math.floor(worldY / TILE);
    const exact = this.map.resourceAt(tx, ty);
    if (exact) return exact;
    let best = null, bestD = Infinity;
    for (let dy = -1; dy <= 1; dy++) {
      for (let dx = -1; dx <= 1; dx++) {
        if (dx === 0 && dy === 0) continue;
        const res = this.map.resourceAt(tx + dx, ty + dy);
        if (!res) continue;
        const d = dist2(worldX, worldY, res.tx * TILE + TILE / 2, res.ty * TILE + TILE / 2);
        if (d < bestD) { bestD = d; best = res; }
      }
    }
    return best;
  }

  /**
   * Répartit un groupe de villageois sur un gisement.
   *
   * Chacun prend la case libre la plus proche de LUI (et non la n-ième case
   * dans l'ordre de la sélection), on élargit la zone tant qu'il n'y a pas
   * assez de cases pour tout le monde, et on ne double une case que lorsqu'il
   * n'y a plus de place ailleurs. Les villageois déjà au travail comptent :
   * un renfort ne vient pas se coller sur un arbre déjà occupé.
   */
  spreadGatherOrder(villagers, tx, ty, type) {
    if (villagers.length === 0) return;
    let tiles = [];
    for (let radius = 3; radius <= 12; radius += 3) {
      tiles = this.collectResourceTiles(tx, ty, type, radius);
      if (tiles.length >= villagers.length) break;
    }
    if (tiles.length === 0) {
      // Rien d'exploitable ici : gatherAt redirige chacun vers le plus proche.
      for (const v of villagers) v.gatherAt(tx, ty);
      return 1;
    }

    const excluded = new Set(villagers);
    const { tiles: occupancy } = this.gatherOccupancy(villagers[0].playerIndex, excluded);
    // Une case déjà prise coûte autant qu'un détour de sept cases : on préfère
    // marcher un peu plus loin plutôt que de se marcher dessus.
    const crowdPenalty = carre(7 * TILE);
    const anchorX = tx * TILE + TILE / 2, anchorY = ty * TILE + TILE / 2;
    const pris = new Set();
    // Les plus proches du point visé choisissent en premier.
    const order = [...villagers].sort(
      (a, b) => dist2(a.x, a.y, anchorX, anchorY) - dist2(b.x, b.y, anchorX, anchorY));

    for (const v of order) {
      let best = null, bestScore = Infinity;
      for (const tile of tiles) {
        const key = tile.tx + ',' + tile.ty;
        const score = dist2(v.x, v.y, tile.tx * TILE + TILE / 2, tile.ty * TILE + TILE / 2)
          + (occupancy.get(key) || 0) * crowdPenalty;
        if (score < bestScore) { bestScore = score; best = tile; }
      }
      const key = best.tx + ',' + best.ty;
      occupancy.set(key, (occupancy.get(key) || 0) + 1);
      pris.add(key);
      v.gatherAt(best.tx, best.ty);
    }
    return pris.size;
  }

  /**
   * Même principe pour les fermes : une ferme nourrit un villageois. Un groupe
   * envoyé sur une ferme se répartit sur celles qui sont libres.
   */
  spreadFarmOrder(villagers, farm) {
    if (villagers.length === 0) return;
    const playerIndex = villagers[0].playerIndex;
    const farms = this.buildings.filter(
      (b) => !b.dead && b.complete && b.type === 'farm'
        && b.playerIndex === playerIndex && b.foodLeft > 0);
    if (farms.length <= 1) {
      for (const v of villagers) v.gatherFarm(farm);
      return 1;
    }
    const excluded = new Set(villagers);
    const { farms: occupancy } = this.gatherOccupancy(playerIndex, excluded);
    const crowdPenalty = carre(10 * TILE);
    const order = [...villagers].sort(
      (a, b) => dist2(a.x, a.y, farm.x, farm.y) - dist2(b.x, b.y, farm.x, farm.y));
    const prises = new Set();
    let first = true;
    for (const v of order) {
      let best = null, bestScore = Infinity;
      for (const candidate of farms) {
        const occ = occupancy.get(candidate.id) || 0;
        // La ferme touchée revient au premier villageois, si elle est libre.
        const bonus = (first && candidate === farm && occ === 0) ? -crowdPenalty : 0;
        const score = dist2(v.x, v.y, candidate.x, candidate.y) + occ * crowdPenalty + bonus;
        if (score < bestScore) { bestScore = score; best = candidate; }
      }
      first = false;
      occupancy.set(best.id, (occupancy.get(best.id) || 0) + 1);
      prises.add(best.id);
      v.gatherFarm(best);
    }
    return prises.size;
  }

  /** Déplacement de groupe : chacun à sa place autour du but, les plus solides devant (js/formation.js). */
  formationMove(units, x, y, aggressive) {
    // Une unité à l'abri ne prend pas l'ordre (la sélection peut encore la
    // contenir) : elle n'a ni place dans la formation ni pas du groupe — elle
    // le gardait, et sortait au pas du bélier.
    units = units.filter((u) => !u.garrisonedIn);
    if (units.length === 0) return;
    if (units.length === 1) { units[0].groupSpeed = 0; units[0].moveTo(x, y, aggressive); return; }
    this.formation.marcher(units, x, y, aggressive);
  }

  /** Envoie des unités s'abriter dans un bâtiment. */
  garrisonUnits(units, building) {
    let sent = 0;
    for (const u of units) {
      if (u.kind !== 'unit' || u.garrisonedIn) continue;
      if (!building.canGarrison(u)) continue;
      if (u.garrisonAt(building)) sent++;
    }
    if (sent === 0 && building.playerIndex === this.humanIndex) {
      const g = building.def.garrison;
      this.pushEvent({
        type: 'notice',
        text: !g ? txt('Ce bâtiment n’abrite personne.')
          : building.garrison.length >= g.capacity ? txt('Bâtiment plein.')
            : txt('Ces unités ne peuvent pas s’y abriter.'),
      });
    }
    return sent;
  }

  releaseGarrison(building) {
    const released = building.releaseGarrison();
    if (released.length && building.playerIndex === this.humanIndex) {
      this.pushEvent({ type: 'notice', text: txt`${released.length} unité(s) sortie(s)` });
    }
    // « Libérer » lève l'alerte aussi bien que la cloche : plus aucun villageois
    // à l'abri ni en route sur son appel, ceux qui s'étaient arrêtés devant un
    // abri injoignable reprennent leur poste. Laissés là, leur poste noté
    // faisait de l'alerte suivante un « retour au travail », personne à l'abri.
    const appeles = this.units.filter((u) => !u.dead && u.playerIndex === building.playerIndex && u.posteAvantAbri);
    if (!appeles.some((u) => u.garrisonedIn || u.state === STATE.GARRISON)) {
      for (const u of appeles) {
        if (u.state === STATE.IDLE) u.reprendrePoste();
        else u.posteAvantAbri = null;
      }
    }
    return released;
  }

  /** Les abris d'un joueur : ses bâtiments achevés qui accueillent une garnison. */
  abrisDe(playerIndex) {
    return this.buildings.filter(
      (b) => !b.dead && b.complete && b.playerIndex === playerIndex && b.def.garrison);
  }

  /**
   * Cloche du village : les villageois restés dehors courent s'abriter. Quand
   * plus aucun ne peut l'être, le coup suivant renvoie au travail ceux qu'elle
   * a appelés — ils reprennent leur poste, pas n'importe lequel.
   * Elle ne regarde que les villageois, et ne fait sortir que ceux qu'elle a
   * abrités : ni les soldats, ni un villageois mis à l'abri à la main.
   * @returns {{sheltered: number, released: number, sansPlace: number, abris: number}}
   *   `sansPlace` : les villageois laissés dehors, abris pleins.
   */
  ringTownBell(playerIndex) {
    const shelters = this.abrisDe(playerIndex);
    const bilan = { sheltered: 0, released: 0, sansPlace: 0, abris: shelters.length };
    if (shelters.length === 0) return bilan;

    // Ceux que la cloche a appelés portent le poste qu'ils ont quitté : à
    // l'abri, encore en route, ou arrêtés devant un abri injoignable.
    // (Avant, des soldats abrités suffisaient à faire un second coup : la
    // cloche les sortait, sans abriter personne.)
    const villagers = this.units.filter((u) => !u.dead && u.playerIndex === playerIndex && u.isVillager);
    const appeles = [];
    for (const u of villagers) {
      if (!u.posteAvantAbri) continue;
      if (u.garrisonedIn || u.state === STATE.GARRISON || u.state === STATE.IDLE) appeles.push(u);
      // Occupé à autre chose (une riposte, un poste périmé dans une ancienne
      // sauvegarde) : la cloche ne le concerne plus.
      else u.posteAvantAbri = null;
    }
    // Tant qu'un villageois dehors peut être abrité, la cloche abrite : formé
    // pendant l'alerte ou envoyé ailleurs entre-temps, il ne fait pas sortir
    // tout le village sous l'attaque. Abris pleins, il ne bloque pas le
    // retour au travail des autres.
    const dehors = villagers.filter((u) => !u.garrisonedIn && u.state !== STATE.GARRISON && !u.posteAvantAbri);
    const partis = this.envoyerAuxAbris(playerIndex, dehors);
    if (partis > 0 || appeles.length === 0) {
      bilan.sheltered = partis;
      bilan.sansPlace = dehors.length - partis;
      return bilan;
    }
    for (const u of appeles) {
      const abri = u.garrisonedIn;
      if (abri) {
        // En sortant, chacun reprend le poste qu'il a quitté (voir leaveGarrison).
        const k = abri.garrison.indexOf(u);
        if (k >= 0) abri.garrison.splice(k, 1);
        u.leaveGarrison();
      } else {
        u.target = null; u.path = null; u.state = STATE.IDLE;
        u.reprendrePoste();
      }
    }
    bilan.released = appeles.length;
    return bilan;
  }

  /**
   * Envoie chacun de ces villageois au plus proche abri qui a encore une
   * place, le poste qu'il quitte noté pour le retour.
   * @returns {number} ceux qui sont partis ; les autres n'ont pas de place.
   */
  envoyerAuxAbris(playerIndex, villageois) {
    const shelters = this.abrisDe(playerIndex);
    // Les places de chaque abri, celles déjà promises à qui y court déduites :
    // sans ce compte, sept villageois partaient vers une tour de cinq places
    // et deux restaient plantés devant, le Centre-Ville vide à neuf cases.
    const places = new Map(shelters.map((b) => [b, b.def.garrison.capacity - b.garrison.length]));
    for (const u of this.units) {
      if (!u.dead && u.state === STATE.GARRISON && places.has(u.target)) places.set(u.target, places.get(u.target) - 1);
    }
    // Chacun va au plus proche abri qui a encore une place : les trajets les
    // plus courts sont servis d'abord.
    const trajets = [];
    for (const v of villageois) {
      for (const b of shelters) if (b.canGarrison(v)) trajets.push({ v, b, d: dist2(v.x, v.y, b.x, b.y) });
    }
    trajets.sort((p, q) => p.d - q.d);
    const partis = new Set();
    for (const { v, b } of trajets) {
      if (partis.has(v) || places.get(b) <= 0) continue;
      // Rappelé en route vers un abri tombé, il garde le poste du premier appel.
      const poste = v.posteAvantAbri || v.posteCourant();
      if (!v.garrisonAt(b)) continue;
      v.posteAvantAbri = poste;
      places.set(b, places.get(b) - 1);
      partis.add(v);
    }
    return partis.size;
  }

  setStance(units, stanceId) {
    for (const u of units) if (u.kind === 'unit') u.setStance(stanceId);
  }

  /** `cible` : l'un des siens que l'interface a reconnu sous le doigt, ou null — sans rien, on le devine d'après le point. */
  setRally(building, x, y, cible = undefined) {
    building.rally = { x, y };
    building.rallyEntity = cible === undefined ? this.entityAt(x, y, building.playerIndex) : cible;
    const tx = Math.floor(x / TILE), ty = Math.floor(y / TILE);
    const res = this.map.resourceAt(tx, ty);
    building.rallyResource = res ? { tx, ty } : null;
  }

  // --- Brouillard de guerre -------------------------------------------------

  updateFog(initial = false) {
    if (!this.brouillards) { this.percer(this.fog, this.humanIndex, initial); return; }
    this.brouillards.forEach((fog, equipe) => this.percer(fog, this.places.findIndex((p) => p.equipe === equipe), initial));
  }

  /** Ce que voient ce camp et ses alliés, dans ce brouillard-là. */
  percer(fog, camp, initial) {
    if (this.bacASable || this.atelier) { if (initial) { fog.visible.fill(1); fog.explored.fill(1); fog.dirty = true; } return; }   // tout se voit
    fog.visible.fill(0);
    const { w, h } = this.map;
    for (const e of this.entities) {
      // (Le joueur voit ce que voient les siens et ceux de ses alliés.)
      if (e.dead || e.garrisonedIn || !this.allies(e.playerIndex, camp)) continue;
      // Une fondation ne voit que ses abords : posée au loin puis annulée
      // (tout est rendu), elle explorait la carte sans rien coûter.
      const vue = e.kind === 'building' && !e.complete ? 1 : (e.def.los || 4);
      const radius = Math.round(vue + (e.kind === 'building' ? e.size / 2 : 0));
      const cx = Math.floor(e.x / TILE), cy = Math.floor(e.y / TILE);
      const r2 = radius * radius;
      for (let y = cy - radius; y <= cy + radius; y++) {
        if (y < 0 || y >= h) continue;
        const row = y * w;
        for (let x = cx - radius; x <= cx + radius; x++) {
          if (x < 0 || x >= w) continue;
          const dx = x - cx, dy = y - cy;
          if (dx * dx + dy * dy > r2) continue;
          fog.visible[row + x] = 1;
          fog.explored[row + x] = 1;
        }
      }
    }
    fog.dirty = true;
    if (initial) fog.dirty = true;
  }

  isVisible(x, y) {
    const tx = Math.floor(x / TILE), ty = Math.floor(y / TILE);
    if (!this.map.inBounds(tx, ty)) return false;
    return this.fog.visible[ty * this.map.w + tx] === 1;
  }

  /** Le brouillard qui arrête ce camp, ou null : l'ordinateur n'en a pas (ni, hors ligne, personne d'autre que le joueur d'ici). */
  brouillardDe(i) {
    if (!this.brouillards) return i === this.humanIndex ? this.fog : null;
    const place = this.places[i];
    return place && place.controle !== 'ordinateur' ? this.brouillards[place.equipe] || null : null;
  }

  /** Ce camp voit-il ce point ? */
  voit(i, x, y) {
    const fog = this.brouillardDe(i), tx = Math.floor(x / TILE), ty = Math.floor(y / TILE);
    return !fog || (this.map.inBounds(tx, ty) && fog.visible[this.map.idx(tx, ty)] === 1);
  }

  /** Ce camp a-t-il déjà vu cette case ? */
  connait(i, tx, ty) {
    const fog = this.brouillardDe(i);
    return !fog || (this.map.inBounds(tx, ty) && fog.explored[this.map.idx(tx, ty)] === 1);
  }

  isExplored(tx, ty) {
    if (!this.map.inBounds(tx, ty)) return false;
    return this.fog.explored[ty * this.map.w + tx] === 1;
  }

  // --- Fin de partie --------------------------------------------------------

  checkVictory() {
    if (this.bacASable) return;   // rien à gagner, rien à perdre
    // En Express, le dernier Centre-Ville tombé suffit : une partie courte se
    // joue sur un objectif clair, pas sur la chasse au dernier villageois.
    const parCentreVille = this.mode.victory === 'towncenter';
    for (const p of this.players) {
      if (p.defeated) continue;
      if (parCentreVille) {
        // Un Centre-Ville debout, pas des fondations : sans quoi un chantier
        // posé à la hâte sauverait la partie du camp qui vient de tomber.
        const hasTC = this.buildings.some(
          (b) => !b.dead && b.complete && b.playerIndex === p.index && b.type === 'towncenter');
        if (!hasTC) {
          p.defeated = true;
          // (Par équipes, la partie ne finit pas forcément là : on dit qui vient de tomber.)
          if (this.parEquipes) this.pushEvent({ type: 'campTombe', player: p.index });
        }
        continue;
      }
      // Conquête : un camp tient tant qu'il lui reste un Centre-Ville ou un
      // bâtiment militaire — caserne, archerie, écurie, atelier de siège,
      // temple : tout ce qui forme des troupes (`trains`) —, achevé ou en
      // chantier. Avant, il fallait raser jusqu'à la dernière ferme et tuer le
      // dernier villageois : des parties entières ne se terminaient pas.
      const tient = this.buildings.some((b) => !b.dead && b.playerIndex === p.index && estMilitaire(b.def));
      if (!tient) p.defeated = true;
    }
    const alive = this.players.filter((p) => !p.defeated);
    // Par équipes : une équipe tient tant qu'un de ses membres tient. La partie
    // finit quand il n'en reste qu'une — `winner` est alors son premier membre
    // debout, `equipe` son numéro.
    const equipes = new Set(alive.map((p) => p.equipe));
    if (equipes.size <= 1 && !this.gameOver) {
      const winner = alive[0] || null;
      this.gameOver = this.avecScores({
        winner: winner ? winner.index : -1,
        victory: winner ? this.allies(winner.index, this.humanIndex) : false,
        time: this.time,
        ...(this.parEquipes ? { equipe: winner ? winner.equipe : -1 } : {}),
      });
      this.pushEvent({ type: 'gameOver', result: this.gameOver });
    }
  }

  /**
   * Raser ce bâtiment (ou annuler ce chantier) ferait-il perdre son camp ?
   * La règle de checkVictory, appliquée d'avance : l'interface prévient ainsi
   * le joueur avant qu'il ne détruise lui-même ce qui le tient en jeu.
   */
  destructionFatale(building) {
    const autre = (b) => b !== building && !b.dead && b.playerIndex === building.playerIndex;
    if (this.mode.victory === 'towncenter') {
      return building.type === 'towncenter' && building.complete
        && !this.buildings.some((b) => autre(b) && b.complete && b.type === 'towncenter');
    }
    return estMilitaire(building.def) && !this.buildings.some((b) => autre(b) && estMilitaire(b.def));
  }

  /**
   * Score d'un joueur sur un format chronométré, en trois parts :
   *   recolte : la moitié de ce qu'il a récolté ;
   *   debout  : le prix de ses troupes en vie et de ses bâtiments achevés ;
   *   abattu  : deux fois le prix des troupes et des bâtiments adverses qu'il
   *             a abattus.
   * Avant, la récolte faisait 80 % du score et un soldat perdu n'en retirait
   * que dix points : le camp qui perdait le plus de soldats pouvait gagner.
   * Ici une troupe perdue coûte son prix à l'un et le rapporte deux fois à
   * l'autre : se battre paie, et un échange à égalité vaut mieux que rester
   * chez soi.
   */
  detailScore(player) {
    // (Prise de positions : le score, ce sont les points des positions tenues, et rien d'autre.)
    if (this.positions.length) return { positions: player.stats.positions, total: player.stats.positions };
    const g = player.stats.gathered;
    let debout = 0;
    for (const u of this.units) {
      if (!u.dead && !u.isAnimal && u.playerIndex === player.index) debout += valeurDe(u.def);
    }
    for (const b of this.buildings) {
      if (!b.dead && b.complete && b.playerIndex === player.index) debout += valeurDe(b.def);
    }
    const recolte = Math.round((g.food + g.wood + g.gold) / 2);
    const abattu = 2 * player.stats.destroyed;
    return { recolte, debout, abattu, total: recolte + debout + abattu };
  }

  score(player) { return this.detailScore(player).total; }

  /** Le score d'une équipe : la somme de ceux de ses membres. */
  scoreEquipe(equipe) {
    return this.players.reduce((s, p) => s + (p.equipe === equipe ? this.score(p) : 0), 0);
  }

  /**
   * Sur un format chronométré, le résultat porte les scores et leur détail,
   * quelle que soit la façon dont la partie s'arrête : ils sont à l'écran
   * pendant la partie, l'écran de fin et le palmarès les reprennent.
   */
  avecScores(resultat) {
    // (Un scénario qui a son but à lui ne se joue pas au score, même s'il a un chronomètre.)
    if (!this.mode.timeLimit || (this.scenario && this.scenario.juge)) return resultat;
    const detail = this.players.map((p) => this.detailScore(p));
    const scores = detail.map((d) => d.total);
    // (Par équipes : la somme de chacune, dans l'ordre des numéros d'équipe.)
    const parEquipe = this.parEquipes
      ? { scoresEquipes: [...new Set(this.players.map((p) => p.equipe))].sort().map((e) => this.players.reduce((s, p, i) => s + (p.equipe === e ? scores[i] : 0), 0)) }
      : {};
    return { ...resultat, scores, detail, ...parEquipe };
  }

  /** Fin au temps imparti (mode Express) : le meilleur score l'emporte. */
  checkTimeLimit() {
    const limite = this.mode.timeLimit || 0;
    if (!limite || this.gameOver || this.time < limite) return;
    if (this.parEquipes) {
      // Par équipes : la meilleure somme l'emporte ; `winner` est le premier membre de l'équipe gagnante.
      const equipes = [...new Set(this.players.map((p) => p.equipe))].sort();
      const sommes = equipes.map((e) => this.scoreEquipe(e));
      const haut = Math.max(...sommes);
      const egales = sommes.filter((s) => s === haut).length > 1;
      const gagnante = egales ? -1 : equipes[sommes.indexOf(haut)];
      this.gameOver = this.avecScores({
        winner: egales ? -1 : this.players.find((p) => p.equipe === gagnante).index,
        victory: !egales && this.players[this.humanIndex].equipe === gagnante,
        time: this.time,
        timeUp: true,
        equipe: gagnante,
      });
      this.pushEvent({ type: 'gameOver', result: this.gameOver });
      return;
    }
    const scores = this.players.map((p) => this.score(p));
    let best = 0;
    for (let i = 1; i < scores.length; i++) if (scores[i] > scores[best]) best = i;
    const egalite = scores.filter((s) => s === scores[best]).length > 1;
    this.gameOver = this.avecScores({
      winner: egalite ? -1 : best,
      victory: !egalite && best === this.humanIndex,
      time: this.time,
      timeUp: true,
    });
    this.pushEvent({ type: 'gameOver', result: this.gameOver });
  }

  /** Ce camp se rend (le joueur d'ici, si l'on ne dit rien) : la partie est finie. */
  resign(i = this.humanIndex) {
    if (this.gameOver) return;
    this.players[i].defeated = true;
    // (Le vainqueur : l'adversaire, ou le premier d'entre eux par équipes. À deux camps, c'est la place 1, comme avant.)
    const face = this.adversairesDe(i)[0], winner = face ? face.index : 1;
    this.gameOver = this.avecScores({ winner, victory: this.allies(winner, this.humanIndex), time: this.time, resigned: true,
      ...(this.parEquipes && face ? { equipe: face.equipe } : {}) });
    this.pushEvent({ type: 'gameOver', result: this.gameOver });
  }

  pushEvent(event) {
    this.events.push(event);
    if (this.events.length > 200) this.events.shift();
  }

  drainEvents() {
    const out = this.events;
    this.events = [];
    return out;
  }
}
