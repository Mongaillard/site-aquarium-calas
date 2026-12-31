// ---------------------------------------------------------------------------
// Entités : unités (avec leur machine à états), bâtiments et projectiles.
// Aucune dépendance au rendu : ce module doit pouvoir tourner sans navigateur.
// ---------------------------------------------------------------------------

import { aspectDe } from './betes.js';
import {
  TILE, UNIT_TYPES, BUILDING_TYPES, STANCES, DEFAULT_STANCE, BUILDER_EXPONENT,
} from './config.js';
import { dist, dist2, clamp } from './utils.js';
import { BLOCK } from './map.js';
import { pointDeCoupe } from './abattage.js';
import { CAPS, capDuPort, releverLaMer } from './mer.js';
import { POUSSIERE } from './pouvoirs.js';
import { atan2, carre, cos, hypot, pow, sin } from './calcul.js';

/** Une troupe est « hors du combat » quand elle n'a plus reçu de coup depuis tant de secondes (voir `regen`). */
const HORS_DU_COMBAT = 5;

export const STATE = {
  IDLE: 'idle',
  MOVE: 'move',
  ATTACK_MOVE: 'attackMove',
  ATTACK: 'attack',
  GATHER: 'gather',
  RETURN: 'return',
  BUILD: 'build',
  GARRISON: 'garrison',
};

// Suivi de chemin. BODY : demi-côté du corps en fraction du rayon (l'unité est
// dessinée plus large qu'elle ne se cogne, comme dans AoE). LOOKAHEAD : nœuds
// examinés devant soi pour couper au plus court. MAX_REPATHS : relances de
// trajet par ordre, toutes causes confondues ; au-delà, l'unité s'arrête là où
// elle est plutôt que de tourner en rond.
const BODY = 0.6;
/** Un navire, au plus : sa carte (js/mer.js) le tient déjà loin des rives. Plus large, sa coque compterait deux fois, et il se coincerait dans un chenal d'une case que son chemin lui fait prendre. */
const COQUE = 12.6;
const LOOKAHEAD = 12;
const MAX_REPATHS = 10;

/** Au bout de ce nombre de secondes sans progrès, une cible est déclarée inatteignable. */
const UNREACHABLE_AFTER = 7;

/** Même chose pour un gisement : on réagit plus vite, il y a un plan B. */
const GATHER_RETRY_AFTER = 3;

/**
 * Distance au bord d'un bâtiment d'où l'on dépose, bâtit ou entre quand la
 * foule empêche d'aller plus près (chemin fini ou abandonné pour encombrement).
 * Seulement la foule : rien de fixe ne doit s'interposer (voir bordEnVue).
 */
const PORTEE_GENEE = TILE * 1.6;

// Les identifiants sont distribués par le monde lui-même : un compteur global
// serait partagé entre deux parties vivant dans le même processus (test de
// sauvegarde, vérification d'une reprise) et les ferait diverger.

/**
 * Métier courant d'un villageois : 'food' | 'wood' | 'gold' | 'build'
 * | 'move' (en route sur ordre) | 'idle'. Sert à l'affichage comme à l'IA.
 */
export function villagerTask(unit) {
  if (!unit || !unit.isVillager) return null;
  // À l'abri, ou en train d'y courir : ni au travail, ni disponible. Compté
  // « sans affectation », il allumait le voyant des inactifs et les boutons +
  // le choisissaient — l'ordre était pris, personne ne sortait.
  if (unit.garrisonedIn || unit.state === STATE.GARRISON) return 'abri';
  // L'état prime : un villageois à l'arrêt peut conserver la mémoire de son
  // ancien gisement, et le compter comme actif le rendrait invisible.
  if (unit.state === STATE.IDLE) return 'idle';
  if (unit.state === STATE.BUILD) return 'build';
  // Poste demandé pendant qu'il livre encore l'ancien : il compte déjà pour le
  // nouveau. Sinon « + Or » ne changeait rien aux compteurs pendant la
  // livraison, et un second appui détournait un autre villageois.
  if (unit.pendingJob && unit.pendingJob.resType) return unit.pendingJob.resType;
  if (unit.resourceTile) {
    const res = unit.world.map.resourceAt(unit.resourceTile.tx, unit.resourceTile.ty);
    if (res) return res.type;
  }
  if (unit.target && unit.target.type === 'farm') return 'food';
  if ((unit.state === STATE.GATHER || unit.state === STATE.RETURN) && unit.carry.type) return unit.carry.type;
  if (unit.state === STATE.IDLE) return 'idle';
  return 'move';
}

/** Dégâts infligés par `attackerDef` (appartenant à `player`) à `target`. `sansArmure` : un coup qui la traverse. */
export function computeDamage(attackerDef, player, target, sansArmure = false) {
  const type = attackerDef.attackType || 'melee';
  const mods = player.mods;
  let atk = (attackerDef.attack || 0) + (type === 'melee' ? mods.attackMelee : mods.attackPierce);
  if (attackerDef.bonus) {
    const cls = target.combatClass;
    if (attackerDef.bonus[cls]) atk += attackerDef.bonus[cls];
  }
  // Le bonus contre un type précis s'ajoute à celui de la classe : le Frondeur
  // vise l'Archer monté, qui est de la cavalerie. Sans ce champ, rien ne change.
  if (attackerDef.bonusType && attackerDef.bonusType[target.type]) atk += attackerDef.bonusType[target.type];
  // (Le midi des Solariens, le cri des Gorvaks : l'armée cogne plus fort, pas les bâtiments — js/pouvoirs.js.)
  if (attackerDef.class && player.force && player.force !== 100) atk = (atk * player.force) / 100;
  let armor = type === 'melee' ? target.meleeArmor() : target.pierceArmor();
  // (Les haches des Boréens : au corps à corps, leurs troupes ignorent un peu de l'armure des troupes — pas des bâtiments.)
  if (mods.perceArmure && type === 'melee' && attackerDef.class && target.kind === 'unit' && armor > 0) armor = Math.max(0, armor - mods.perceArmure);
  if (sansArmure) armor = Math.min(armor, 0);
  // (Des squelettes vont à plusieurs pour un seul prix — `paire` : contre un bâtiment, la paire cogne comme un seul soldat. Au moins un point
  // chacun, quoi qu'il arrive, et ils rasaient un Centre-Ville deux fois plus vite que les autres : neuf parties gagnées sur dix, à armées plus faibles.)
  const paire = attackerDef.paire || 1;
  if (paire > 1 && target.kind === 'building') return Math.max(1, atk * paire - armor) / paire;
  return Math.max(1, atk - armor);
}

class Entity {
  constructor(world, playerIndex, def, x, y) {
    this.id = world.newEntityId();
    this.world = world;
    this.playerIndex = playerIndex;
    this.def = def;
    this.type = def.id;
    this.x = x;
    this.y = y;
    this.maxHp = def.hp;
    this.hp = def.hp;
    this.dead = false;
    this.selected = false;
    this.lastHitAt = -999;
  }
  get player() { return this.world.players[this.playerIndex] || this.world.gaia; }
  meleeArmor() { return (this.def.meleeArmor || 0) + this.player.mods.meleeArmor; }
  pierceArmor() { return (this.def.pierceArmor || 0) + this.player.mods.pierceArmor; }
  get combatClass() { return this.kind === 'building' ? 'building' : this.def.class; }
  distanceTo(other) { return dist(this.x, this.y, other.x, other.y); }

  /**
   * Distance d'un point au bord de l'entité (0 si le point est dedans).
   * Mesurer jusqu'au centre d'un bâtiment 3x3 rendrait toute action impossible.
   */
  edgeDistanceTo(x, y) {
    if (this.kind === 'building') {
      const half = (this.size * TILE) / 2;
      const dx = Math.max(Math.abs(x - this.x) - half, 0);
      const dy = Math.max(Math.abs(y - this.y) - half, 0);
      return hypot(dx, dy);
    }
    return Math.max(0, dist(this.x, this.y, x, y) - this.radius);
  }

  takeDamage(amount, source) {
    if (this.dead) return;
    amount *= this.world.pouvoirs.fragilite(this);   // (prise dans le givre, elle casse plus vite)
    this.hp -= amount;
    this.lastHitAt = this.world.time;
    this.world.onDamaged(this, source, amount);
    if (this.hp <= 0) {
      this.hp = 0;
      this.world.killEntity(this, source);
    }
  }
}

// ===========================================================================
// UNITÉS
// ===========================================================================

export class Unit extends Entity {
  constructor(world, playerIndex, type, x, y) {
    super(world, playerIndex, world.defTroupe(type, playerIndex), x, y);
    this.kind = 'unit';
    this.radius = this.def.radius;
    this.state = STATE.IDLE;
    this.path = null;
    this.pathIndex = 0;
    this.destination = null;      // {x, y} final
    this.target = null;           // entité visée (combat, construction, ferme)
    this.resourceTile = null;     // {tx, ty} en cours de récolte
    this.gatherSpot = null;       // {x, y, tx, ty, cote} où se tenir pour la récolter
    this.snugTime = 0;            // temps passé à essayer de s'y coller
    this.carry = { type: null, amount: 0 };
    this.attackCooldown = 0;
    // Toute l'aléa de simulation passe par le générateur du monde : une même
    // graine rejoue exactement la même partie (tests reproductibles).
    this.facing = world.rng.next() * Math.PI * 2;
    this.stuckTime = 0;       // temps sans progresser vers le point de passage
    this.repathAttempts = 0;  // relances de trajet pour atteindre la destination
    this.repathCooldown = 0;
    this.approcheSuspendue = 0;   // approche directe en échec : on suit un chemin un moment
    this.meilleurReste = Infinity;  // plus courte longueur restante atteinte sur ce chemin
    this.sansProgres = 0;           // temps depuis qu'elle n'a plus raccourci
    this.scanCooldown = world.rng.next() * 0.5;
    // Attitude à la manière d'AoE : décide si l'unité engage d'elle-même,
    // jusqu'où elle poursuit, et si elle revient à son poste.
    // Une soigneuse garde son poste : elle soigne ce qui passe à portée, sans
    // suivre un blessé à l'autre bout de la carte.
    this.stance = UNIT_TYPES[type].class === 'villager' || UNIT_TYPES[type].peche ? DEFAULT_STANCE.villager
      : UNIT_TYPES[type].heal ? 'defensive' : DEFAULT_STANCE.military;
    this.guardPoint = null;      // poste à tenir
    this.autoTarget = false;     // cible prise d'initiative (poursuite limitée)
    this.groupSpeed = 0;         // vitesse imposée par le groupe (0 = libre)
    this.groupe = ''; this.recul = 0; this.allure = 1; this.escorte = false; this.place = null; this.front = null;   // l'ordre de bataille (js/formation.js)
    this.garrisonedIn = null;    // bâtiment qui l'abrite, ou navire qui la porte
    // Les troupes à bord d'un navire, et la passerelle qu'elles franchissent (js/transport.js).
    if (this.def.transport) this.garrison = [];
    this.escale = null; this.passerelle = null; this.passage = null;
    this.gatherAnim = 0;
    this.pathPending = false;
    this.pendingJob = null; // poste à prendre après la livraison en cours
    this.buildQueue = [];   // chantiers à enchaîner après celui en cours
    this.failedDropoffs = null; // dépôts que CE villageois n'a pas pu rejoindre
    this.lastResourceTile = null; // dernière case réellement exploitée
    this.blockedTime = 0;   // temps passé sans pouvoir atteindre sa cible
    this.fleeUntil = 0;     // mise à l'abri en cours (piloté par l'IA)
    this.rallyAfterFight = null;  // destination d'un déplacement interrompu par un combat
    this.cassantJusque = 0;       // frappée par un Géant de givre : cassante jusqu'à cette heure (Pouvoirs.cassante)
    this.sabreTire = -99;         // l'heure de son dernier coup de sabre (World.premierCoup)
    this.vueJusque = 0;           // elle vient de frapper : jusqu'à cette heure, la jungle ne la cache pas (Pouvoirs.cachee)
    this.venin = null;            // touchée par une fléchette empoisonnée : { jusque, camp } (World.empoisonner)
    this.jusque = 0; this.relevee = false; this.repriseDuRite = 0; this.repriseDeLAppel = 0; this.leve = 0; this.rite = -9;   // un squelette de passage, un squelette relevé, un nécromancien (js/ossements.js)
    this.breche = null;           // mur que l'on perce pour atteindre sa cible : { cible, auto, revoir } (voir percer)
    this.reprise = null;          // bâtiment délaissé le temps d'une riposte : { batiment, auto, x, y }
    this.posteAvantAbri = null;   // poste quitté au son de la cloche, repris en sortant
    this.spawnTime = world.time;
  }

  get isVillager() { return this.type === 'villager'; }

  /** La carte qu'elle arpente : la terre, ou l'une des deux cartes marines pour un navire (js/mer.js). */
  // (Et, pour une équipe qui a des portails, la terre où ils sont ouverts : voir Remparts.carteDe.)
  // (Ou le ciel, pour qui vole : rien ne l'y arrête.)
  get carte() { return this.def.naval ? this.world.map[this.def.naval] : this.def.vole ? this.world.map.ciel : this.world.remparts.carteDe(this.playerIndex); }

  speedPx() {
    // (L'ouvrier a sa brouette ; l'armée, la technologie de son peuple — en pour cent.)
    const mult = this.isVillager ? this.player.mods.villagerSpeed : (this.player.mods.vitesseArmee || 100) / 100;
    const own = this.def.speed * TILE * mult;
    // En groupe, tout le monde va au rythme du plus lent (principe d'AoE :
    // une armée arrive ensemble, pas en file indienne).
    // (À `allure` près : qui est en avance sur sa place ralentit, qui est en retard force.)
    // (Puis ce que son peuple y ajoute à ce moment, et l'eau qui la retient : js/pouvoirs.js.)
    return (this.groupSpeed > 0 ? Math.min(own, this.groupSpeed * this.allure) : own) * this.world.pouvoirs.pas(this);
  }

  get stanceDef() { return STANCES[this.stance] || STANCES.aggressive; }

  setStance(id) {
    // Réappliquer l'attitude en place redéfinirait le poste de garde à chaque
    // appel : l'IA le fait à chaque cycle de réflexion.
    if (!STANCES[id] || this.stance === id) return;
    this.stance = id;
    this.guardPoint = { x: this.x, y: this.y };
    // (En pleine riposte, on retourne au bâtiment que le joueur avait désigné.)
    if (id === 'passive' && this.autoTarget && !this.reprendreBatiment()) { this.target = null; this.state = STATE.IDLE; }
    if (id === 'standGround') { this.path = null; this.destination = null; }
  }

  rangePx() {
    let r = this.def.range;
    if (this.def.attackType === 'pierce' && this.def.projectile) r += this.player.mods.range;
    return r * TILE;
  }

  carryCapacity() {
    return this.def.carry + (this.isVillager ? this.player.mods.villagerCarry : 0);
  }

  // --- Ordres --------------------------------------------------------------

  /**
   * Tout ordre commence ici. À l'abri, une unité n'en prend aucun (false) :
   * elle ne sortirait pas, et l'ordre serait oublié à la sortie. Sinon elle
   * retrouve sa vitesse propre — le pas du groupe ne vaut que pour la marche
   * qui l'a posé ; gardé, il ralentissait pour de bon l'ouvrier envoyé au
   * bois avant d'être arrivé — et elle oublie le poste noté au son de la
   * cloche : le second coup ne la renverra pas à un travail que le joueur
   * lui a fait quitter.
   */
  prendOrdre() {
    if (this.garrisonedIn) return false;
    if (this.escale) this.world.transport.larguer(this);                       // un navire qui allait accoster
    if (this.passage && this.passage.monte) this.world.transport.rebrousser(this);   // une troupe qui y montait
    this.groupSpeed = 0;
    this.groupe = ''; this.recul = 0; this.allure = 1; this.escorte = false; this.place = null; this.front = null;
    this.posteAvantAbri = null;
    this.breche = null;
    return true;
  }

  stop() {
    if (!this.prendOrdre()) return;
    this.state = STATE.IDLE;
    this.path = null;
    this.target = null;
    this.destination = null;
    this.resourceTile = null;
    this.pendingJob = null;
    this.buildQueue.length = 0;
  }

  /**
   * Nouveau métier alors que les bras sont pleins d'une autre ressource :
   * on passe d'abord par l'entrepôt, puis on prend le poste demandé.
   * Le travail déjà fourni n'est jamais jeté.
   * @returns {boolean} true si l'ordre a été différé le temps de la livraison.
   */
  deliverBeforeJob(job) {
    if (this.carry.amount < 3 || this.carry.type === job.resType) return false;
    const drop = this.world.findNearestDropoff(this, this.carry.type);
    if (!drop) return false;
    this.pendingJob = job;
    this.resourceTile = null;
    this.target = null;
    this.returnTo = drop;
    this.blockedTime = 0;   // voir garrisonAt
    this.state = STATE.RETURN;
    this.requestPathToEntity(drop);
    return true;
  }

  moveTo(x, y, aggressive = false) {
    if (!this.prendOrdre()) return;
    this.target = null;
    this.resourceTile = null;
    this.pendingJob = null;   // un ordre plus récent que « je livre, puis… »
    this.destination = { x, y };
    this.autoTarget = false;
    this.groupSpeed = 0;   // un ordre individuel rend sa vitesse à l'unité
    this.buildQueue.length = 0;
    this.repathAttempts = 0;
    this.enGarde = false;   // (voir World.seDefendreEnMarche)
    this.guardPoint = { x, y };   // le poste devient le point d'arrivée
    this.state = aggressive ? STATE.ATTACK_MOVE : STATE.MOVE;
    this.requestPathTo(x, y);
  }

  /** Le combat fini, elle repart où elle allait — avec sa troupe : ce n'est pas un ordre nouveau (js/formation.js). */
  reprendreLaMarche(but) {
    const { groupe, recul, escorte, place, front } = this;
    this.moveTo(but.x, but.y, true);
    this.groupe = groupe; this.recul = recul; this.escorte = escorte; this.place = place; this.front = front;
  }

  /**
   * @param {boolean} auto vrai si l'unité a choisi sa cible d'elle-même : la
   *   poursuite est alors limitée par l'attitude. Un ordre du joueur, lui,
   *   est suivi jusqu'au bout.
   */
  attackEntity(target, auto = false) {
    if (!target || target.dead) return;
    if (!auto && !this.prendOrdre()) return;
    // Un nouvel engagement oublie le ralliement d'un combat précédent : seul un
    // déplacement interrompu en pose un (updateMove, juste après cet appel).
    // Sinon, une cible abattue bien plus tard renverrait l'unité vers une
    // destination abandonnée depuis longtemps.
    this.rallyAfterFight = null;
    this.reprise = null;   // et le bâtiment délaissé d'une riposte (voir riposter)
    this.breche = null;
    this.target = target;
    this.resourceTile = null;
    this.destination = null;
    this.autoTarget = auto;
    if (this.world.elementsOpposes(this, target)) this.blockedTime = 0;   // (voir updateAttack)
    if (auto && !this.guardPoint) this.guardPoint = { x: this.x, y: this.y };
    if (!auto) { this.guardPoint = null; this.groupSpeed = 0; }
    this.state = STATE.ATTACK;
    if (this.stance === 'standGround' && auto) { this.path = null; return; }
    this.requestPathToEntity(target);
  }

  /**
   * Occupée sur un bâtiment, et libre de s'en détourner pour rendre les coups
   * à cet assaillant ? Ni en « position tenue » ni « sans attaque » ; un engin
   * de siège reste à son mur — contre une troupe, il ne vaut rien. Et
   * l'assaillant doit être à sa portée ou dans son rayon de poursuite : se
   * retourner pour renoncer aussitôt ferait perdre un coup à chaque flèche.
   */
  peutRiposter(assaillant) {
    return !this.dead && this.state === STATE.ATTACK && !!this.target && this.target.kind === 'building'
      && this.stance !== 'passive' && this.stance !== 'standGround'
      && !this.def.heal && this.def.class !== 'siege'
      && dist(this.x, this.y, assaillant.x, assaillant.y)
        <= Math.max(this.stanceDef.chase * TILE, this.rangePx() + this.radius + assaillant.radius);
  }

  /**
   * Se retourne contre l'assaillant et met le bâtiment de côté : on y revient
   * la menace écartée (voir reprendreBatiment). Sans cela, un soldat occupé
   * sur un mur se laissait tuer dans le dos. C'est une cible prise
   * d'initiative : la poursuite reste bornée par l'attitude, comptée depuis
   * l'endroit où l'unité s'est retournée.
   */
  riposter(assaillant) {
    const reprise = this.reprise
      || { batiment: this.target, auto: this.autoTarget, x: this.x, y: this.y, ...(this.breche ? { breche: this.breche } : {}) };
    const rally = this.rallyAfterFight;
    this.attackEntity(assaillant, true);
    if (this.target !== assaillant) return;
    this.reprise = reprise;
    this.rallyAfterFight = rally;   // la marche interrompue avant le bâtiment reste due
  }

  /**
   * Riposte finie ou abandonnée : l'unité reprend le bâtiment délaissé, s'il
   * tient encore, comme elle l'attaquait — ordre du joueur ou cible prise
   * d'elle-même (« sans attaque » ne reprend que l'ordre du joueur).
   * @returns {boolean} vrai si elle y retourne.
   */
  reprendreBatiment() {
    const reprise = this.reprise;
    this.reprise = null;
    // (Hors combat, un ordre donné depuis a fait oublier le bâtiment.)
    if (!reprise || reprise.batiment.dead || this.state !== STATE.ATTACK) return false;
    if (reprise.auto && this.stance === 'passive') return false;
    const rally = this.rallyAfterFight;
    this.attackEntity(reprise.batiment, reprise.auto);
    this.rallyAfterFight = rally;
    this.breche = reprise.breche || null;
    return true;
  }

  /**
   * Plus aucun chemin ne mène là où elle va : elle s'en prend au mur ennemi
   * qui barre la route (voir Remparts.percee). Sa cible l'attend de l'autre
   * côté (`cible`, ou null pour une marche offensive : sa destination est
   * alors son ralliement) ; elle y revient la brèche ouverte.
   */
  percer(mur, cible, ralliement = null) {
    const auto = this.autoTarget;
    const rally = ralliement || this.rallyAfterFight;
    const { reprise, guardPoint } = this;
    this.attackEntity(mur, true);
    // (Ce n'est pas un ordre nouveau : ni le poste, ni le ralliement, ni l'initiative n'en sont changés.)
    this.autoTarget = auto;
    this.guardPoint = guardPoint;
    this.rallyAfterFight = rally;
    this.reprise = reprise;
    this.breche = { cible, auto, revoir: this.world.time + 1.5 };
  }

  /**
   * La route de sa cible est-elle barrée par un mur ? Alors elle le perce.
   * Prise d'initiative et sans mur ennemi en cause, elle renonce : inutile
   * d'attendre au pied de son propre rempart un ennemi qui passe dehors.
   * @returns {boolean} vrai si elle a changé d'occupation.
   */
  murDevant(cible) {
    const remparts = this.world.remparts;
    if (remparts.nombre === 0 || this.breche || this.def.naval) return false;
    const mur = remparts.percee(this, cible.x, cible.y, cible.kind === 'building' ? cible : null);
    // (Un soldat du joueur qui s'est trouvé une cible tout seul ne se met pas à saper les murs : on le lui demande.)
    if (mur && (!this.autoTarget || this.player.isAI || this.rallyAfterFight)) { this.percer(mur, cible); return true; }
    if (this.autoTarget && !remparts.peutRejoindre(this, cible.x, cible.y, cible.kind === 'building' ? cible : null)) {
      this.scanCooldown = 3;
      const rally = this.rallyAfterFight;
      this.rallyAfterFight = null;
      if (rally) this.moveTo(rally.x, rally.y, true); else this.returnToGuard();
      this.scanCooldown = 3;
      return true;
    }
    return false;
  }

  /** Rejoint son poste après un engagement. */
  returnToGuard() {
    this.target = null;
    this.autoTarget = false;
    const guard = this.guardPoint;
    if (!guard || dist(this.x, this.y, guard.x, guard.y) < TILE * 1.2) {
      this.state = STATE.IDLE;
      this.path = null;
      return;
    }
    this.destination = { x: guard.x, y: guard.y };
    // Ce retour-là n'est pas un ordre de marche : une unité agressive engage
    // encore ce qu'elle croise en regagnant son poste (voir updateMove).
    this.state = this.stance === 'aggressive' ? STATE.ATTACK_MOVE : STATE.MOVE;
    this.requestPathTo(guard.x, guard.y);
  }

  gatherAt(tx, ty) {
    const map = this.world.map;
    let res = map.resourceAt(tx, ty);
    if (!res || !this.isVillager) return;
    if (!this.prendOrdre()) return;
    // Case cernée (arbre au milieu d'un bois) : personne ne peut venir la
    // travailler. On reporte l'ordre sur le gisement exploitable le plus
    // proche, plutôt que d'envoyer le villageois attendre devant.
    if (!map.hasOpenNeighbour(tx, ty)) {
      const reachable = this.world.findReachableResource(tx, ty, res.type);
      if (!reachable) {
        this.state = STATE.IDLE;
        this.resourceTile = null;
        this.world.notifyIdleWorker(this);
        return;
      }
      tx = reachable.tx; ty = reachable.ty; res = reachable;
    }
    if (this.deliverBeforeJob({ kind: 'tile', tx, ty, resType: res.type })) return;
    this.buildQueue.length = 0;
    if (this.carry.type && this.carry.type !== res.type) this.carry = { type: null, amount: 0 };
    this.pendingJob = null;
    this.resourceTile = { tx, ty };
    this.target = null;
    this.blockedTime = 0;   // voir garrisonAt
    this.state = STATE.GATHER;
    this.gatherSpot = this.chooseGatherSpot(tx, ty);
    this.snugTime = 0;
    this.requestPathToSpot();
  }

  /**
   * Le point où se tenir pour récolter la case (tx, ty), collé à elle : le
   * corps touche la case, sur un de ses côtés. On préfère l'ouest ou l'est —
   * les poses de travail sont de profil, un villageois au nord regarderait à
   * côté —, puis le nord et le sud, puis les angles ; à préférence égale, le
   * plus proche. Un côté déjà pris par un autre récolteur de la même case est
   * laissé, tant qu'il en reste. Null si aucun côté n'est tenable.
   */
  chooseGatherSpot(tx, ty) {
    const map = this.carte;
    const r = this.demiCorps;
    // (Un bateau tend ses filets à côté du banc, pas dessus.)
    const marge = this.def.naval ? TILE * 1.25 : TILE / 2 + r + 1;
    const cx = tx * TILE + TILE / 2, cy = ty * TILE + TILE / 2;
    const cotes = [
      ['O', -1, 0, 0], ['E', 1, 0, 0], ['N', 0, -1, TILE], ['S', 0, 1, TILE],
      ['NO', -1, -1, 2 * TILE], ['NE', 1, -1, 2 * TILE], ['SO', -1, 1, 2 * TILE], ['SE', 1, 1, 2 * TILE],
    ];
    const pris = new Set();
    for (const u of this.world.units) {
      if (u === this || u.dead || !u.gatherSpot || !u.resourceTile) continue;
      if (u.resourceTile.tx === tx && u.resourceTile.ty === ty) pris.add(u.gatherSpot.cote);
    }
    let meilleur = null, meilleurCout = Infinity;
    for (let passe = 0; passe < 2 && !meilleur; passe++) {   // 2e passe : les côtés pris aussi
      for (const [cote, ox, oy, penalite] of cotes) {
        if (passe === 0 && pris.has(cote)) continue;
        const x = cx + ox * marge, y = cy + oy * marge;
        if (x < r || y < r || x > map.pixelWidth - r || y > map.pixelHeight - r || !map.canStand(x, y, r)) continue;
        if (this.world.glace.en(x, y)) continue;   // (on ne s'installe pas sur la glace)
        const stx = Math.floor(x / TILE), sty = Math.floor(y / TILE);
        // un côté qui débouche sur un espace fermé (poche de forêt) passe après
        const enclave = map.floodSize(stx, sty, 40) < 40 ? 4 * TILE : 0;
        const cout = penalite + enclave + dist(this.x, this.y, x, y);
        if (cout < meilleurCout) { meilleurCout = cout; meilleur = { x, y, tx, ty, cote }; }
      }
    }
    return meilleur;
  }

  /** Chemin vers le point de récolte s'il y en a un, sinon vers une case voisine. */
  requestPathToSpot() {
    const spot = this.gatherSpot, tile = this.resourceTile;
    if (spot && tile && spot.tx === tile.tx && spot.ty === tile.ty) this.requestPathTo(spot.x, spot.y, false);
    else if (tile) this.requestPathToTile(tile.tx, tile.ty, true);
  }

  /**
   * Un bateau de pêche sur un banc de poissons : il y va, remplit ses filets,
   * les vide au port et revient — la même boucle qu'un villageois à son buisson.
   */
  pecher(tx, ty) {
    const banc = this.def.peche ? this.carte.resourceAt(tx, ty) : null;
    if (!banc || !this.prendOrdre()) return;
    this.pendingJob = null;
    this.resourceTile = { tx, ty };
    this.target = null;
    this.blockedTime = 0;
    this.state = STATE.GATHER;
    this.gatherSpot = this.chooseGatherSpot(tx, ty);
    this.snugTime = 0;
    this.requestPathToSpot();
  }

  /** Un bateau rapporte ce qu'il a dans ses filets, sur ordre (le port touché du doigt). */
  livrer(port) {
    if (!this.def.peche || !port || port.dead || !port.complete || !this.prendOrdre()) return;
    if (this.carry.amount <= 0) { this.moveTo(port.x, port.y); return; }
    this.target = null;
    this.returnTo = port;
    this.blockedTime = 0;
    this.state = STATE.RETURN;
    this.requestPathToEntity(port);
  }

  gatherFarm(farm) {
    if (!this.isVillager || !farm || farm.dead) return;
    if (!this.prendOrdre()) return;
    if (this.deliverBeforeJob({ kind: 'farm', farm, resType: 'food' })) return;
    this.buildQueue.length = 0;
    if (this.carry.type && this.carry.type !== 'food') this.carry = { type: null, amount: 0 };
    this.pendingJob = null;
    this.target = farm;
    this.resourceTile = null;
    this.blockedTime = 0;   // voir garrisonAt
    this.state = STATE.GATHER;
    this.requestPathToEntity(farm);
  }

  /**
   * @param {boolean} queue vrai quand l'ordre vient d'une nouvelle pose de
   *   bâtiment : l'ouvrier termine son chantier en cours puis enchaîne.
   *   Un ordre direct (appui sur un chantier) remplace au contraire la file.
   */
  buildAt(building, queue = false) {
    if (!this.isVillager || !building || building.dead) return;
    if (!this.prendOrdre()) return;
    if (queue && this.state === STATE.BUILD && this.target && !this.target.dead
        && this.target !== building) {
      if (!this.buildQueue.includes(building)) this.buildQueue.push(building);
      return;
    }
    if (!queue) this.buildQueue.length = 0;
    this.pendingJob = null;   // un ordre plus récent que « je livre, puis… »
    this.target = building;
    this.resourceTile = null;
    this.blockedTime = 0;   // voir garrisonAt
    this.state = STATE.BUILD;
    this.requestPathToEntity(building);
  }

  /**
   * Le chantier s'achève abîmé (voir World.onBuildingCompleted) : même suite
   * que pour un chantier achevé intact dans updateBuild — la file des
   * chantiers, la ferme à cultiver, sinon on attend les ordres.
   */
  chantierAcheve(site) {
    this.target = null;
    this.state = STATE.IDLE;
    if (this.nextQueuedBuild()) return;
    if (site.type === 'farm') this.gatherFarm(site);
    else if (!this.suivreLeMur(site)) this.world.notifyIdleWorker(this);
  }

  /** Un morceau de mur fini, sa file vide : au suivant, s'il en reste un tout près (voir Remparts.suite). */
  suivreLeMur(fini) {
    const suite = fini.def.rempart ? this.world.remparts.suite(this, fini) : null;
    if (suite) this.buildAt(suite, true);
    return !!suite;
  }

  /** Passe au chantier suivant de la file. Renvoie false si elle est vide. */
  nextQueuedBuild() {
    while (this.buildQueue.length > 0) {
      const [next] = this.buildQueue.splice(this.world.remparts.prochain(this), 1);
      if (next && !next.dead && !next.complete) { this.buildAt(next, true); return true; }
    }
    return false;
  }

  // Un trajet demandé par la logique de l'unité (un ordre, une nouvelle
  // tentative de son état) rouvre le quota de relances de followPath. Avant,
  // seul un ordre de déplacement le rouvrait : après dix détours dans sa vie,
  // un villageois ne recalculait plus jamais seul son chemin quand il se
  // cognait — il attendait, planté, que son état redemande un trajet.
  // Les relances de followPath lui-même passent par world.requestPath.

  requestPathTo(x, y, adjacent = false) {
    this.repathAttempts = 0;
    this.world.requestPath(this, x, y, adjacent);
  }

  /** Variante « case » : convertit en coordonnées monde avant la requête. */
  requestPathToTile(tx, ty, adjacent = false) {
    this.repathAttempts = 0;
    this.world.requestPath(this, tx * TILE + TILE / 2, ty * TILE + TILE / 2, adjacent);
  }

  /**
   * Chemin vers une entité. Un bâtiment se rejoint par n'importe quelle case
   * de son pourtour : la plus proche PAR LE CHEMIN. Celle qui l'est à vol
   * d'oiseau peut être emmurée (arbres, bâtiment voisin) — l'unité y visait
   * un cul-de-sac et restait plantée devant, sac plein, des minutes durant.
   */
  requestPathToEntity(entity, adjacent = true) {
    if (entity.kind === 'building') {
      const rect = { x0: entity.tx, y0: entity.ty, x1: entity.tx + entity.size - 1, y1: entity.ty + entity.size - 1 };
      this.repathAttempts = 0;
      this.world.requestPath(this, entity.x, entity.y, false, rect);
      return;
    }
    this.requestPathTo(entity.x, entity.y, adjacent);
  }

  /**
   * Assez près du bâtiment pour s'en servir quand la foule empêche d'avancer :
   * à PORTEE_GENEE de son bord, et rien de fixe entre les deux — un mur de
   * maisons autour d'un Centre-Ville ne se traverse pas en « tendant le bras ».
   */
  aPorteGenee(b) {
    if (b.edgeDistanceTo(this.x, this.y) > PORTEE_GENEE) return false;
    const half = (b.size * TILE) / 2;
    const px = clamp(this.x, b.x - half, b.x + half), py = clamp(this.y, b.y - half, b.y + half);
    const d = hypot(this.x - px, this.y - py);
    if (d < 1) return true;
    // Le point visé s'arrête 2 px avant le bord : la case du bâtiment est bloquée.
    return this.carte.segmentClear(this.x, this.y, px + ((this.x - px) / d) * 2, py + ((this.y - py) / d) * 2, 1);
  }

  /**
   * Recalcule le trajet demandé en dernier, depuis la position actuelle —
   * même cible, même pourtour. Viser plutôt la dernière case du chemin en
   * cours menait droit dans un bâtiment posé dessus entre-temps.
   */
  relancerChemin() {
    const req = this.pathRequest;
    if (req) { this.world.requestPath(this, req.x, req.y, req.adjacent, req.rect); return; }
    const last = this.path && this.path[this.path.length - 1];
    if (last) {
      this.world.requestPath(this, last.tx * TILE + TILE / 2, last.ty * TILE + TILE / 2,
        this.state !== STATE.MOVE && this.state !== STATE.ATTACK_MOVE);
    }
  }

  setPath(path) {
    this.path = path;
    this.pathIndex = 0;
    this.pathPending = false;
    this.stuckTime = 0;
    this.meilleurReste = Infinity;
    this.sansProgres = 0;
  }

  /** Longueur du chemin courant du nœud j à son bout (calculée une fois par chemin). */
  resteDepuis(j) {
    const path = this.path;
    if (!this.suffixes || this.suffixes.path !== path) {
      const s = new Array(path.length).fill(0);
      for (let k = path.length - 2; k >= 0; k--) {
        s[k] = s[k + 1] + hypot(path[k + 1].tx - path[k].tx, path[k + 1].ty - path[k].ty) * TILE;
      }
      this.suffixes = { path, s };
    }
    return this.suffixes.s[j];
  }

  // --- Mise à jour ---------------------------------------------------------

  update(dt) {
    if (this.dead || this.garrisonedIn) return;   // à l'abri : hors du jeu
    if (this.attackCooldown > 0) this.attackCooldown -= dt;
    if (this.venin && !this.world.souffrirDuVenin(this, dt)) return;
    // Une troupe qui se soigne seule (l'Hydre des Atlantes) : hors du combat — plus un coup reçu depuis un moment.
    if (this.def.regen && this.hp < this.maxHp && this.world.time - this.lastHitAt >= HORS_DU_COMBAT) {
      this.hp = Math.min(this.maxHp, this.hp + this.def.regen * dt);
    }
    if (this.leve > this.world.time) return;   // (un squelette qui se remet debout : js/ossements.js)
    if (this.def.releve) this.world.ossements.oeuvrer(this, dt);   // (un nécromancien : js/ossements.js)
    if (this.repathCooldown > 0) this.repathCooldown -= dt;
    if (this.approcheSuspendue > 0) this.approcheSuspendue -= dt;
    if (this.gatherAnim > 0) this.gatherAnim -= dt;
    if (this.passage) { this.world.transport.passer(this, dt); return; }   // sur une passerelle : elle la finit d'abord
    const aQuai = this.garrison && this.world.transport.tenir(this, dt);   // un navire à quai ne bouge pas…
    if (this.world.glace.pris(this)) { this.world.glace.tenirTete(this, dt); return; }   // … ni un navire pris dans la glace
    if (aQuai) return;

    // Désempilement : les unités à l'arrêt ou au corps à corps se repoussent
    // doucement, sinon une escouade finit dessinée sur un seul pixel.
    if (this.state === STATE.IDLE || this.state === STATE.ATTACK) {
      const sep = this.world.separationForce(this);
      if (sep.x !== 0 || sep.y !== 0) this.tryMove(sep.x * 14 * dt, sep.y * 14 * dt);
    }

    switch (this.state) {
      case STATE.IDLE: this.updateIdle(dt); break;
      case STATE.MOVE: this.updateMove(dt, false); break;
      case STATE.ATTACK_MOVE: this.updateMove(dt, true); break;
      case STATE.ATTACK: this.updateAttack(dt); break;
      case STATE.GATHER: this.updateGather(dt); break;
      case STATE.RETURN: this.updateReturn(dt); break;
      case STATE.BUILD: this.updateBuild(dt); break;
      case STATE.GARRISON: this.updateGarrisonMove(dt); break;
    }
  }

  updateIdle(dt) {
    // Au repos là où un mur vient de se dresser (les bâtisseurs, le chantier fini) : elle en sort d'elle-même.
    if (this.def.vole ? this.sePoser() : this.sortirDuMur(dt)) { this.guardPoint = null; return; }
    if (!this.guardPoint) this.guardPoint = { x: this.x, y: this.y };
    this.tryAcquireTarget(dt);
  }

  /** Qui vole ne se repose que sur la terre ferme : arrêtée au-dessus de l'eau, d'un toit ou d'un bois, elle gagne la case ouverte la plus proche. */
  sePoser() {
    const { debords, remparts } = this.world, sol = remparts.carteDe(this.playerIndex), tx = Math.floor(this.x / TILE), ty = Math.floor(this.y / TILE);
    if (!sol.isBlocked(tx, ty) && !debords.en(this.x, this.y, TILE)) return false;
    const pied = this.world.map.findOpenTile(tx, ty, 30, 40, debords.cases ? (i) => debords.cases[i] !== 0 : null) || this.world.map.findOpenTile(tx, ty, 30);
    if (!pied) return false;
    this.moveTo(pied.tx * TILE + TILE / 2, pied.ty * TILE + TILE / 2);
    return true;
  }

  /** Un pas vers la case ouverte la plus proche, si elle se tient dans un mur qui dépasse de son bâtiment (js/debords.js). */
  sortirDuMur(dt) {
    const { debords } = this.world;
    if (this.def.naval || !debords.en(this.x, this.y, TILE)) return false;
    const pied = this.carte.findOpenTile(Math.floor(this.x / TILE), Math.floor(this.y / TILE), 4, 40, (i) => debords.cases[i] !== 0);
    if (!pied) return false;
    const x = this.x, y = this.y;
    this.stepToward(pied.tx * TILE + TILE / 2, pied.ty * TILE + TILE / 2, dt);
    return this.x !== x || this.y !== y;
  }

  /**
   * Prise de cible d'initiative, réglée par l'attitude :
   *  - sans attaque : jamais
   *  - position tenue : uniquement ce qui entre à portée d'arme
   *  - défensif / agressif : tout ennemi dans le champ de vision
   */
  tryAcquireTarget(dt) {
    if (this.stance === 'passive' || this.escale || this.world.glace.craqueSous(this)) return false;
    this.scanCooldown -= dt;
    if (this.scanCooldown > 0) return false;
    this.scanCooldown = 0.4;
    const radius = this.stance === 'standGround'
      ? this.rangePx() + this.radius
      : this.def.los * TILE;
    const enemy = this.chercherCible(radius);
    if (!enemy) return false;
    this.attackEntity(enemy, true);
    return true;
  }

  /** Ce que l'unité prend pour cible d'elle-même : un ennemi — ou, pour une soigneuse, un allié blessé. */
  chercherCible(radius) {
    return this.def.heal ? this.world.findWoundedAllyNear(this, radius) : this.world.findEnemyNear(this, radius);
  }

  updateMove(dt, aggressive) {
    // En déplacement offensif (« Attaquer ici ») on engage ce qui se présente.
    // Un ordre de marche, lui, se suit jusqu'au bout quelle que soit
    // l'attitude : au doigt, toucher le sol est le seul moyen de sortir ses
    // troupes d'un combat, et une unité agressive y retournait au premier pas.
    // L'attitude reprend ses droits à l'arrivée (updateIdle). Une troupe partie
    // hors de tout combat rend tout de même les coups : World.seDefendreEnMarche.
    if (aggressive) {
      const dest = this.destination;
      if (this.tryAcquireTarget(dt)) {
        this.rallyAfterFight = dest;
        return;
      }
    }
    if (this.followPath(dt)) {
      // Au pied d'un mur ennemi, sans chemin pour la suite : on le perce, et l'on reprend la marche.
      const dest = aggressive && this.world.remparts.nombre > 0 ? this.destination : null;
      const mur = dest && dist(this.x, this.y, dest.x, dest.y) > TILE * 1.2 ? this.world.remparts.percee(this, dest.x, dest.y) : null;
      if (mur) { this.percer(mur, null, dest); return; }
      // Dans un groupe, un chemin s'arrête au milieu d'une case : les derniers pas mènent à sa place exacte, puis on fait front.
      if (this.groupe && this.destination) {
        const reste = dist(this.x, this.y, this.destination.x, this.destination.y);
        if (reste > 2 && reste < TILE * 1.2 && this.approcheSuspendue <= 0) {
          this.repathCooldown = 0;
          if (this.approach(this.destination.x, this.destination.y, dt)) return;
        }
        if (this.front !== null) this.facing = this.front;
      }
      this.state = STATE.IDLE;
      this.destination = null;
      this.groupSpeed = 0;
      this.guardPoint = { x: this.x, y: this.y };
    }
  }

  updateAttack(dt) {
    const target = this.target;
    // Le bâtiment délaissé est tombé entre-temps : il n'y a plus rien à reprendre.
    if (this.reprise && this.reprise.batiment.dead) { if (this.reprise.breche) this.breche = this.reprise.breche; this.reprise = null; }
    // Un mur que l'on perçait : est-il tombé, ou la route s'est-elle ouverte ailleurs ? On revient à sa cible.
    if (this.breche && !this.reprise && (!target || target.dead || this.world.time >= this.breche.revoir)) {
      const { cible, auto } = this.breche, rally = this.rallyAfterFight;
      this.breche.revoir = this.world.time + 1.5;
      const vers = cible && !cible.dead && !cible.garrisonedIn ? cible : null;
      const tombe = !target || target.dead;
      const libre = tombe || !(vers || rally)
        || this.world.remparts.peutRejoindre(this, (vers || rally).x, (vers || rally).y, vers && vers.kind === 'building' ? vers : null);
      if (libre && vers) {
        const poste = this.guardPoint;
        this.attackEntity(vers, true);
        this.autoTarget = auto; this.rallyAfterFight = rally; this.guardPoint = poste;
        return;
      }
      if (libre && !vers) {
        this.breche = null;
        if (rally) { this.reprendreLaMarche(rally); return; }
        if (!tombe) this.target = null;   // (sa cible est tombée entre-temps : rien à aller chercher derrière ce mur)
        return;
      }
    }
    // Une soigneuse a fini quand son patient est guéri (ou n'est plus des siens).
    const gueri = this.def.heal && target && (target.hp >= target.maxHp || target.playerIndex !== this.playerIndex);
    // (La jungle vient de cacher sa cible : elle l'a perdue de vue.)
    if (!target || target.dead || target.garrisonedIn || gueri || (this.world.pouvoirs.voile && this.world.pouvoirs.cachee(target, this.playerIndex))) {
      this.target = null;
      // Riposte finie : au prochain assaillant s'il en reste, sinon on
      // retourne au bâtiment délaissé.
      if (this.reprise) {
        const suivant = this.stance === 'passive' || this.stance === 'standGround' ? null
          : this.world.findAssaillantNear(this, this.def.los * TILE * 0.8);
        if (suivant && this.withinChaseLimit(suivant)) { this.riposter(suivant); return; }
        if (this.reprendreBatiment()) return;
      }
      const rally = this.rallyAfterFight;
      this.rallyAfterFight = null;
      if (rally) { this.reprendreLaMarche(rally); return; }
      // Cible abattue : on prend la suivante si l'attitude le permet, sinon
      // on regagne son poste.
      if (this.stance !== 'passive' && this.stance !== 'standGround') {
        const next = this.chercherCible(this.def.los * TILE * 0.8);
        if (next && this.withinChaseLimit(next)) { this.attackEntity(next, true); return; }
      }
      this.returnToGuard();
      return;
    }

    // La portée part du corps de l'attaquant : mesurée depuis son centre, un
    // fantassin s'arrête à portée de bras... sans pouvoir frapper.
    const reach = this.rangePx() + this.radius;
    const d = target.edgeDistanceTo(this.x, this.y);

    // Poursuite bornée : une cible prise d'initiative n'entraîne jamais
    // l'unité au-delà de ce que son attitude autorise.
    if (d > reach && this.autoTarget) {
      // Une riposte qui entraînerait trop loin : on retourne au bâtiment, pas au poste.
      if (this.reprise && (this.stance === 'standGround' || !this.withinChaseLimit(target)) && this.reprendreBatiment()) return;
      if (this.stance === 'standGround') { this.target = null; this.state = STATE.IDLE; return; }
      if (!this.withinChaseLimit(target)) { this.returnToGuard(); return; }
    }

    if (d <= reach) {
      this.path = null;
      this.faceTowards(target.x, target.y);
      if (this.attackCooldown <= 0) {
        this.attackCooldown = this.def.attackSpeed;
        this.world.performAttack(this, target);
      }
      return;
    }
    // Un navire et une troupe à terre ne se rejoignent pas : prise d'initiative, on laisse filer la cible ;
    // sur ordre, on va au plus près de la rive, et l'on y renonce si l'arme n'y porte pas.
    const horsElement = this.world.elementsOpposes(this, target);
    if (horsElement || this.def.naval) {
      if (horsElement && this.autoTarget) { this.returnToGuard(); return; }
      if (!this.pathPending && (!this.path || this.pathIndex >= this.path.length)) {
        this.blockedTime += dt;
        if (this.blockedTime > 2.5) { this.blockedTime = 0; this.target = null; this.state = STATE.IDLE; return; }
      }
    }
    // Cible hors de portée : on la poursuit (recalcul périodique si elle bouge).
    if (!this.path || this.path.length === 0 || this.pathIndex >= this.path.length) {
      // Chemin épuisé mais toujours trop loin : les derniers pas se font en
      // ligne droite. Un chemin s'arrête sur une case voisine, ce qui peut
      // rester hors d'allonge — sans cela, l'unité reste plantée devant sa
      // cible sans jamais la toucher.
      if (!this.pathPending && this.repathCooldown <= 0 && this.murDevant(target)) return;
      if (!this.pathPending) this.stepToward(target.x, target.y, dt);
      if (this.repathCooldown <= 0) {
        this.repathCooldown = 0.6;
        this.requestPathToEntity(target);
      }
      return;
    } else if (target.kind === 'unit' && this.repathCooldown <= 0) {
      const last = this.path[this.path.length - 1];
      if (dist2(last.tx * TILE + TILE / 2, last.ty * TILE + TILE / 2, target.x, target.y) > carre(TILE * 2.5)) {
        this.repathCooldown = 0.7;
        this.requestPathTo(target.x, target.y, true);
      }
    }
    this.followPath(dt);
  }

  /** La cible reste-t-elle dans le rayon de poursuite autorisé ? */
  withinChaseLimit(target) {
    const limit = this.stanceDef.chase;
    if (limit <= 0) return false;
    // En riposte, le poste est l'endroit où l'unité s'est retournée.
    const guard = this.reprise || this.guardPoint;
    if (!guard) return true;
    return dist(target.x, target.y, guard.x, guard.y) <= limit * TILE;
  }

  updateGather(dt) {
    // Récolte sur une ferme (bâtiment) ou sur une case de ressource.
    const farm = this.target && this.target.type === 'farm' ? this.target : null;
    if (farm && farm.dead) { this.findNextResource('food'); return; }
    // Une ferme encore en chantier se bâtit avant de se cultiver : sinon on
    // récolterait ses 260 de nourriture sans l'avoir jamais construite.
    if (farm && !farm.complete) { this.buildAt(farm); return; }

    let targetX, targetY, resType, reach;
    if (farm) {
      targetX = farm.x; targetY = farm.y; resType = 'food';
      reach = -1; // les fermes se travaillent depuis leur pourtour (voir plus bas)
    } else {
      const tile = this.resourceTile;
      if (!tile) { this.state = STATE.IDLE; return; }
      const res = this.carte.resourceAt(tile.tx, tile.ty);
      if (!res) { this.findNextResource(this.carry.type); return; }
      targetX = tile.tx * TILE + TILE / 2;
      targetY = tile.ty * TILE + TILE / 2;
      resType = res.type;
      reach = TILE * 1.7; // case voisine, diagonale comprise
    }

    const d = farm ? farm.edgeDistanceTo(this.x, this.y) : dist(this.x, this.y, targetX, targetY);
    const limit = farm ? TILE * 1.1 : reach;

    // Collé au gisement : tant qu'on n'est pas au point choisi, on y va — droit
    // dessus quand il est tout près. Si on est à portée mais qu'on n'y arrive
    // pas (un coin, quelqu'un qui l'occupe), on se contente d'où l'on est.
    const spot = !farm && this.gatherSpot && this.gatherSpot.tx === this.resourceTile.tx && this.gatherSpot.ty === this.resourceTile.ty
      ? this.gatherSpot : null;
    if (spot && d <= limit && dist(this.x, this.y, spot.x, spot.y) > 2.5) {
      const enChemin = this.pathPending || (this.path && this.pathIndex < this.path.length);
      if (!enChemin) this.snugTime += dt;
      if (this.snugTime > 1.5) {
        this.gatherSpot = { ...spot, x: this.x, y: this.y };
      } else {
        if (this.approach(spot.x, spot.y, dt)) return;
        if (!this.followPath(dt)) return;
        if (this.stuckTime > 0.5) this.snugTime += dt;   // bloqué : le temps compte double
        return;
      }
    }
    if (d > limit) {
      // Approche finale : tout près mais pas encore à portée (arrêt au bord
      // d'une case, poussée par un voisin), on marche droit sur le gisement
      // plutôt que de redemander un chemin — qui reviendrait vide, la case
      // étant déjà adjacente.
      if (this.approach(spot ? spot.x : targetX, spot ? spot.y : targetY, dt, farm ? farm.radius : 0)) return;
      if (!this.followPath(dt)) return;
      // Ferme encombrée par ceux qui la cultivent déjà : chemin fini ou
      // abandonné tout près, on s'y met d'où l'on est. Sinon le fermier
      // recalculait sans fin le même chemin vers la case occupée.
      if (!farm || !this.aPorteGenee(farm)) {
        // Chemin terminé mais cible toujours hors de portée : elle est
        // probablement enclavée (buisson cerné d'arbres). On insiste un peu,
        // puis on l'abandonne définitivement pour ne pas bloquer l'économie.
        this.blockedTime += dt;
        if (this.blockedTime > (farm ? UNREACHABLE_AFTER : GATHER_RETRY_AFTER)) {
          this.blockedTime = 0;
          if (farm) {
            farm.gatherUnreachable = true;
            this.findNextResource(resType);
            return;
          }
          // Le point choisi n'est peut-être pas joignable (une poche, un coin) :
          // avant de condamner la case, on accepte n'importe quel côté.
          if (this.gatherSpot) { this.gatherSpot = null; this.requestPathToSpot(); return; }
          // Case injoignable : on la marque, puis on reprend l'ordre du joueur
          // sur le gisement exploitable le plus proche. Ce n'est pas un
          // changement de métier, c'est l'ordre donné qui se poursuit.
          const tile = this.resourceTile;
          const res = this.carte.resourceAt(tile.tx, tile.ty);
          if (res) res.inaccessible = true;
          if (this.def.peche) { this.findNextResource(resType); return; }
          const alt = this.world.findReachableResource(tile.tx, tile.ty, resType);
          if (alt && (alt.tx !== tile.tx || alt.ty !== tile.ty)) {
            this.gatherAt(alt.tx, alt.ty);
            return;
          }
          this.findNextResource(resType);
          return;
        }
        if (this.repathCooldown <= 0) {
          this.repathCooldown = 1.0;
          if (farm) this.requestPathToEntity(farm);
          else this.requestPathToSpot();
        }
        return;
      }
    }

    this.blockedTime = 0;
    this.path = null;
    if (farm || resType !== 'wood') this.faceTowards(targetX, targetY);
    else { const p = pointDeCoupe(this.carte.resourceAt(this.resourceTile.tx, this.resourceTile.ty), this.x, this.y); this.faceTowards(p.x, p.y); }   // à terre, c'est le tronc qu'on débite
    // Un puits d'étoiles : la poussière va droit à la réserve, rien ne se porte (js/pouvoirs.js).
    if (resType === POUSSIERE) {
      this.world.pouvoirs.puiser(this, this.resourceTile.tx, this.resourceTile.ty);
      this.gatherAnim = 0.4;
      return;
    }
    if (this.carry.type !== resType) this.carry = { type: resType, amount: 0 };

    const rate = this.def.gather[resType] * this.player.mods.gatherRate * (farm ? this.world.pouvoirs.champs(this.playerIndex) : 1);
    let amount = rate * dt;
    if (farm) amount = farm.takeFarmFood(amount);
    else amount = this.carte.harvest(this.resourceTile.tx, this.resourceTile.ty, amount, this);

    if (amount <= 0) { this.findNextResource(resType); return; }
    if (!farm) this.lastResourceTile = { tx: this.resourceTile.tx, ty: this.resourceTile.ty };
    this.carry.amount += amount;
    this.gatherAnim = 0.4;

    if (this.carry.amount >= this.carryCapacity()) {
      this.carry.amount = this.carryCapacity();
      this.startReturn();
    }
  }

  startReturn() {
    let drop = this.world.findNearestDropoff(this, this.carry.type, this.failedDropoffs);
    if (!drop && this.failedDropoffs) {
      // Tous les dépôts ont échoué une fois : on repart de zéro plutôt que de
      // laisser le villageois planté avec un sac plein.
      this.failedDropoffs = null;
      drop = this.world.findNearestDropoff(this, this.carry.type);
    }
    if (!drop) {
      this.state = STATE.IDLE;
      this.world.notifyIdleWorker(this);
      return;
    }
    this.returnTo = drop;
    this.blockedTime = 0;   // voir garrisonAt
    this.state = STATE.RETURN;
    this.requestPathToEntity(drop);
  }

  updateReturn(dt) {
    const drop = this.returnTo;
    if (!drop || drop.dead) { this.startReturn(); return; }
    if (drop.edgeDistanceTo(this.x, this.y) > TILE * 1.1) {
      if (this.approach(drop.x, drop.y, dt, drop.radius)) return;
      if (!this.followPath(dt)) return;
      if (!this.aPorteGenee(drop)) {
        this.blockedTime += dt;
        if (this.blockedTime > UNREACHABLE_AFTER) {
          this.blockedTime = 0;
          // Échec propre à ce trajet : on essaie un autre dépôt, sans pénaliser
          // le bâtiment pour les autres villageois.
          if (!this.failedDropoffs) this.failedDropoffs = new Set();
          this.failedDropoffs.add(drop.id);
          this.startReturn();
          return;
        }
        if (this.repathCooldown <= 0) {
          this.repathCooldown = 1.0;
          this.requestPathToEntity(drop);
        }
        return;
      }
      // Arrêtée aussi près que la foule le permet (des mineurs devant la
      // porte) : à portée de bras, elle livre — c'est ce que fait AoE.
    }
    this.blockedTime = 0;
    // Dépôt
    this.failedDropoffs = null;
    this.world.deposit(this.playerIndex, this.carry.type, this.carry.amount);
    const resType = this.carry.type;
    this.carry = { type: resType, amount: 0 };
    this.path = null;
    // Poste demandé pendant le trajet : on l'honore maintenant.
    if (this.pendingJob) {
      const job = this.pendingJob;
      this.pendingJob = null;
      if (job.kind === 'farm' && !job.farm.dead) { this.gatherFarm(job.farm); return; }
      if (job.kind === 'tile' && this.world.map.resourceAt(job.tx, job.ty)) {
        this.gatherAt(job.tx, job.ty);
        return;
      }
      this.findNextResource(job.resType);
      return;
    }
    // Retour au travail
    if (this.target && this.target.type === 'farm' && !this.target.dead) {
      this.state = STATE.GATHER;
      this.requestPathToEntity(this.target);
    } else if (this.resourceTile && this.carte.resourceAt(this.resourceTile.tx, this.resourceTile.ty)) {
      this.state = STATE.GATHER;
      const { tx, ty } = this.resourceTile;
      if (!this.gatherSpot || this.gatherSpot.tx !== tx || this.gatherSpot.ty !== ty) this.gatherSpot = this.chooseGatherSpot(tx, ty);
      this.snugTime = 0;
      this.requestPathToSpot();
    } else {
      this.findNextResource(resType);
    }
  }

  /**
   * Le gisement est épuisé (ou inaccessible). Par défaut le villageois rapporte
   * son chargement puis attend les ordres : c'est au joueur d'affecter ses
   * ouvriers. La réaffectation automatique est une option, activée pour l'IA.
   */
  findNextResource(type) {
    // Le gisement désigné est « le bosquet », même tombé avant notre premier
    // coup de hache : l'ancien, lui, peut être à l'autre bout de la carte.
    if (this.resourceTile) this.lastResourceTile = { tx: this.resourceTile.tx, ty: this.resourceTile.ty };
    if (!type) type = this.carry.type;            // on livre avant de s'arrêter
    if (!type) { this.state = STATE.IDLE; this.world.notifyIdleWorker(this); return; }
    if (this.carry.amount > 0) {
      // On rapporte d'abord ce qu'on a dans les bras.
      const drop = this.world.findNearestDropoff(this, type);
      if (drop) {
        this.resourceTile = null;
        this.target = null;
        this.returnTo = drop;
        this.blockedTime = 0;   // voir garrisonAt
        this.state = STATE.RETURN;
        this.requestPathToEntity(drop);
        return;
      }
    }
    const exhausted = this.lastResourceTile;
    this.resourceTile = null;
    this.target = null;

    // Un banc vidé : le bateau passe de lui-même au suivant, tant qu'il en reste à dix cases.
    if (this.def.peche) {
      const banc = this.world.bancLePlusProche(exhausted ? exhausted.tx : Math.floor(this.x / TILE), exhausted ? exhausted.ty : Math.floor(this.y / TILE), this.player.autoWorkers ? 24 : 10);
      if (banc) { this.pecher(banc.tx, banc.ty); return; }
      this.state = STATE.IDLE;
      this.world.notifyIdleWorker(this);
      return;
    }

    // Le gisement désigné s'épuise : on enchaîne sur son voisin immédiat, comme
    // dans AoE — le joueur a choisi ce bosquet, pas cet arbre-là précisément.
    // Au-delà de deux cases, c'est un vrai changement de poste : il lui revient.
    if (exhausted) {
      const nearby = this.world.findReachableResource(exhausted.tx, exhausted.ty, type, 2);
      if (nearby) { this.gatherAt(nearby.tx, nearby.ty); return; }
    }

    if (!this.player.autoWorkers) {
      this.state = STATE.IDLE;
      this.world.notifyIdleWorker(this);
      return;
    }
    const next = this.world.findNearestResource(this.x, this.y, type, 18 * TILE, this.playerIndex);
    if (!next) { this.state = STATE.IDLE; this.world.notifyIdleWorker(this); return; }
    if (next.kind === 'building') this.gatherFarm(next);
    else this.gatherAt(next.tx, next.ty);
  }

  updateBuild(dt) {
    const site = this.target;
    if (!site || site.dead) {
      this.state = STATE.IDLE;
      this.target = null;
      this.nextQueuedBuild();   // le chantier a disparu : on passe au suivant
      return;
    }
    if (site.complete && site.hp >= site.maxHp) {
      const finished = site;
      this.target = null;
      this.state = STATE.IDLE;
      // Chantier suivant de la file avant tout le reste : c'est la suite des
      // ordres du joueur.
      if (this.nextQueuedBuild()) return;
      // Bâtir une ferme vaut ordre de la cultiver : c'est la suite directe de
      // l'ordre du joueur, pas une réaffectation décidée par le jeu.
      if (finished.type === 'farm') this.gatherFarm(finished);
      else if (!this.suivreLeMur(finished)) this.world.notifyIdleWorker(this);
      return;
    }
    if (site.edgeDistanceTo(this.x, this.y) > TILE * 1.1) {
      if (this.approach(site.x, site.y, dt, site.radius)) return;
      if (!this.followPath(dt)) return;
      if (!this.aPorteGenee(site)) {
        this.blockedTime += dt;
        if (this.blockedTime > UNREACHABLE_AFTER) {
          this.blockedTime = 0;
          site.unreachable = true;   // le chantier sera annulé par son propriétaire
          this.state = STATE.IDLE;
          this.target = null;
          if (site.def.rempart) this.nextQueuedBuild();   // (un morceau hors d'atteinte n'arrête pas toute la ligne)
          return;
        }
        if (this.repathCooldown <= 0) {
          this.repathCooldown = 1.0;
          this.requestPathToEntity(site);
        }
        return;
      }
      // Bloquée tout près par d'autres bâtisseurs : elle bâtit d'où elle est.
    }
    this.blockedTime = 0;
    this.path = null;
    this.faceTowards(site.x, site.y);
    this.gatherAnim = 0.4;
    site.activeBuilders++;
    if (site.def.rempart && !site.fonde) this.world.remparts.fonder(site);   // (jusque-là, on marchait dessus)
    if (!site.complete) site.addBuildProgress(dt * (this.def.construction || 1));   // (ouvrier de haut niveau : il bâtit plus vite)
    else site.hp = Math.min(site.maxHp, site.hp + site.maxHp * 0.02 * dt); // réparation
  }

  // --- Garnison -------------------------------------------------------------

  /** Ordre « va t'abriter » : l'unité rejoint le bâtiment puis y entre. */
  garrisonAt(building) {
    if (!building || !building.canGarrison(this)) return false;
    const poste = this.posteAvantAbri;   // changer d'abri ne fait pas quitter l'alerte
    if (!this.prendOrdre()) return false;
    this.posteAvantAbri = poste;
    this.buildQueue.length = 0;
    this.target = building;
    this.resourceTile = null;
    this.destination = null;
    // Le compteur d'un trajet précédent ne vaut rien ici : hérité d'un dépôt
    // difficile, il faisait abandonner l'abri deux ticks après l'ordre.
    this.blockedTime = 0;
    this.state = STATE.GARRISON;
    this.requestPathToEntity(building);
    return true;
  }

  updateGarrisonMove(dt) {
    const shelter = this.target;
    if (shelter && shelter.kind === 'unit') { this.world.transport.rejoindre(this, dt); return; }
    if (!shelter || shelter.dead || !shelter.canGarrison(this)) {
      this.target = null;
      this.state = STATE.IDLE;
      // Appelé par la cloche, son abri tombé ou rempli avant lui : il court au
      // suivant, ou reprend son poste s'il n'y a plus de place nulle part.
      // Arrêté là, il restait dehors à côté d'un Centre-Ville à moitié vide.
      if (this.posteAvantAbri && !this.world.envoyerAuxAbris(this.playerIndex, [this])) this.reprendrePoste();
      return;
    }
    if (shelter.edgeDistanceTo(this.x, this.y) <= TILE * 1.2) {
      this.blockedTime = 0;
      shelter.addToGarrison(this);
      return;
    }
    if (this.approach(shelter.x, shelter.y, dt, shelter.radius)) return;
    if (this.followPath(dt)) {
      // Bloquée tout près par ceux qui entrent avant elle : elle entre aussi.
      if (this.aPorteGenee(shelter)) {
        this.blockedTime = 0;
        shelter.addToGarrison(this);
        return;
      }
      // Chemin fini, abri toujours hors d'atteinte (une poche, un abri cerné) :
      // on n'attend pas indéfiniment devant. Le villageois que la cloche avait
      // envoyé garde son poste en mémoire : le second coup l'y renverra.
      this.blockedTime += dt;
      if (this.blockedTime > UNREACHABLE_AFTER) {
        this.blockedTime = 0;
        this.target = null;
        this.path = null;
        this.state = STATE.IDLE;
        return;
      }
      if (this.repathCooldown <= 0) {
        this.repathCooldown = 1.0;
        this.requestPathToEntity(shelter);
      }
    }
  }

  enterGarrison(building) {
    const poste = this.posteAvantAbri;   // stop() l'efface, comme tout ordre
    this.stop();
    this.posteAvantAbri = poste;
    this.garrisonedIn = building;
    this.selected = false;
    this.path = null;
  }

  leaveGarrison() {
    const building = this.garrisonedIn;
    this.garrisonedIn = null;
    if (!building) return;
    const spawn = building.spawnPoint();
    this.x = spawn.x;
    this.y = spawn.y;
    this.state = STATE.IDLE;
    this.guardPoint = { x: this.x, y: this.y };
    // Abrité par la cloche : il retourne à son poste, pas n'importe où.
    this.reprendrePoste();
  }

  /**
   * Le poste qu'occupe un villageois, pour le lui rendre après l'alerte : une
   * case de gisement, une ferme, un chantier — ou rien. Les références
   * d'entités restent telles quelles ; save.js les convertit en numéros.
   */
  posteCourant() {
    if (!this.isVillager) return { kind: 'aucun' };
    const job = this.pendingJob;
    if (job) {
      return job.kind === 'farm' ? { kind: 'farm', farm: job.farm }
        : { kind: 'tile', tx: job.tx, ty: job.ty, resType: job.resType };
    }
    if (this.state === STATE.BUILD && this.target) return { kind: 'build', site: this.target };
    if (this.resourceTile) {
      const res = this.world.map.resourceAt(this.resourceTile.tx, this.resourceTile.ty);
      return { kind: 'tile', tx: this.resourceTile.tx, ty: this.resourceTile.ty, resType: res ? res.type : this.carry.type };
    }
    if (this.target && this.target.type === 'farm') return { kind: 'farm', farm: this.target };
    return { kind: 'aucun' };
  }

  /** Reprend le poste noté à l'alerte, s'il existe encore (ou son voisin immédiat). */
  reprendrePoste() {
    const poste = this.posteAvantAbri;
    this.posteAvantAbri = null;
    if (!poste) return;
    if (poste.kind === 'tile') {
      const res = this.world.map.resourceAt(poste.tx, poste.ty)
        || (poste.resType && this.world.findReachableResource(poste.tx, poste.ty, poste.resType, 2));
      if (res) this.gatherAt(res.tx, res.ty);
    } else if (poste.kind === 'farm' && poste.farm && !poste.farm.dead) {
      this.gatherFarm(poste.farm);
    } else if (poste.kind === 'build' && poste.site && !poste.site.dead
        && (!poste.site.complete || poste.site.hp < poste.site.maxHp)) {
      this.buildAt(poste.site);
    }
  }

  // --- Déplacement ---------------------------------------------------------

  faceTowards(x, y) {
    this.facing = atan2(y - this.y, x - this.x);
  }

  /** Approche directe, pour les derniers pas qu'un chemin ne couvre pas. */
  stepToward(x, y, dt) {
    const dx = x - this.x, dy = y - this.y;
    const len = hypot(dx, dy);
    if (len < 0.001) return;
    this.facing = atan2(dy, dx);
    const step = this.speedPx() * dt;
    this.tryMove((dx / len) * step, (dy / len) * step);
  }

  /**
   * Approche finale : tout près de la cible (`extra` : rayon d'un bâtiment) et
   * sans chemin en cours, on marche droit dessus. L'obstacle — arbre, mur —
   * arrête le pas au bon endroit, et l'état appelant juge ensuite la portée.
   * Renvoie true si on s'en est chargé ce tick. Sans rapprochement pendant
   * 0,8 s (arbre derrière un angle, bâtiment entre soi et le dépôt), on rend
   * la main à la logique de chemin pour trois secondes, chemin demandé tout
   * de suite. Avant, l'approche reprenait la main dès la fin d'une courte
   * pause, avant que l'appelant ait pu demander son chemin : l'unité se
   * cognait au même mur en boucle.
   */
  approach(targetX, targetY, dt, extra = 0) {
    if (this.pathPending || this.repathCooldown > 0 || this.approcheSuspendue > 0) return false;
    if (this.path && this.pathIndex < this.path.length) return false;
    const d = dist(this.x, this.y, targetX, targetY);
    if (d > TILE * 2.5 + extra || d < 0.5) return false;
    this.faceTowards(targetX, targetY);
    const step = this.speedPx() * dt;
    this.tryMove(((targetX - this.x) / d) * step, ((targetY - this.y) / d) * step);
    const after = dist(this.x, this.y, targetX, targetY);
    if (after > d - step * 0.3) {
      this.stuckTime += dt;
      if (this.stuckTime > 0.8) { this.stuckTime = 0; this.approcheSuspendue = 3; this.repathCooldown = 0; return false; }
    } else if (this.stuckTime > 0) {
      this.stuckTime = Math.max(0, this.stuckTime - dt * 2);
    }
    return true;
  }

  /**
   * Avance le long du chemin. Renvoie true quand il est terminé (ou absent).
   *
   * Le chemin est la suite COMPLÈTE des cases de l'A*, et le lissage se fait
   * ici, à chaque tick, depuis la position réelle et avec le gabarit : on vise
   * le nœud le plus lointain atteignable en ligne droite, on coupe les angles
   * quand c'est ouvert, on passe de centre en centre quand c'est étroit.
   *
   * L'ancienne version lissait une fois pour toutes entre CENTRES de cases,
   * puis validait un nœud à 17 px de son centre — sans y être entré. L'unité
   * visait alors le nœud suivant depuis une case d'où la ligne droite était
   * bouchée, glissait du mauvais côté, ne progressait pas, recalculait… et
   * retombait sur le même chemin. C'était le « personnage coincé » : jusqu'à
   * cent recalculs pour un seul ordre.
   */
  followPath(dt) {
    if (this.pathPending) return false;
    const path = this.path;
    if (!path || this.pathIndex >= path.length) {
      // Chemin épuisé sans être arrivé : on relance, dans la limite du plafond.
      if (this.destination && dist(this.x, this.y, this.destination.x, this.destination.y) > TILE * 1.2
          && this.repathCooldown <= 0 && this.repathAttempts < MAX_REPATHS) {
        this.repathCooldown = 0.9;
        this.repathAttempts++;
        this.world.requestPath(this, this.destination.x, this.destination.y, false);
        return false;
      }
      return true;
    }
    if (this.world.glace.retient(this)) return false;   // au bord d'une glace qui craque, sans le temps de passer : elle attend

    const map = this.carte;
    const r = this.demiCorps;
    const tx = Math.floor(this.x / TILE), ty = Math.floor(this.y / TILE);
    const last = path.length - 1;

    // Un bâtiment posé depuis sur le trajet : on recalcule sans attendre de
    // s'y cogner. Le chemin ne passe que par des cases libres au moment du
    // calcul ; seule une construction peut en boucher une ensuite.
    for (let j = this.pathIndex, fin = Math.min(last, this.pathIndex + LOOKAHEAD); j <= fin; j++) {
      if (!map.isBlocked(path[j].tx, path[j].ty)) continue;
      if (this.repathAttempts >= MAX_REPATHS) { this.pathIndex = path.length; return true; }
      this.repathAttempts++;
      this.stuckTime = 0;
      this.relancerChemin();
      return false;
    }

    // Entrer dans la case d'un nœud intermédiaire le valide — pas le frôler.
    // On prend le plus lointain des nœuds dont on occupe la case : on a pu
    // couper devant. Le DERNIER nœud, lui, se rejoint au centre : un villageois
    // arrêté au bord de la case voisine d'un arbre serait hors de portée.
    for (let j = Math.min(last - 1, this.pathIndex + LOOKAHEAD); j >= this.pathIndex; j--) {
      if (path[j].tx === tx && path[j].ty === ty) { this.pathIndex = j + 1; break; }
    }
    const goalX = path[last].tx * TILE + TILE / 2, goalY = path[last].ty * TILE + TILE / 2;
    const dGoal = hypot(goalX - this.x, goalY - this.y);
    if (dGoal < TILE * 0.3) { this.pathIndex = path.length; return true; }
    // Destination encombrée par des camarades : à portée de bras et sans
    // progrès, on se considère arrivé — c'est ce que fait AoE.
    if (dGoal < TILE * 1.2 && this.stuckTime > 0.6) { this.pathIndex = path.length; return true; }

    // Lissage dynamique : le nœud le plus lointain visible, avec le gabarit.
    // Examen croissant depuis le nœud courant, arrêté au premier nœud caché :
    // un ou deux tests par tick dans le cas courant. Viser un nœud lointain
    // acquiert ceux d'avant — on n'a plus à passer par leurs cases.
    // Le chemin contourne les cases que son camp évite et les murs qui dépassent (voir World.casesContournees) :
    // couper droit vers un nœud lointain ramènerait l'unité au travers. Le
    // raccourci ne passe donc par rien de pire que les nœuds qu'il saute.
    const evite = this.world.casesContournees(this);
    const fin = Math.min(last, this.pathIndex + LOOKAHEAD);
    let target = -1, pire = 0;
    for (let j = this.pathIndex; j <= fin; j++) {
      const nx = path[j].tx * TILE + TILE / 2, ny = path[j].ty * TILE + TILE / 2;
      if (!map.segmentClear(this.x, this.y, nx, ny, r)) break;
      if (evite) {
        pire = Math.max(pire, evite[map.idx(path[j].tx, path[j].ty)]);
        if (j > this.pathIndex && !this.world.segmentHorsZone(evite, this.x, this.y, nx, ny, pire)) break;
      }
      target = j;
    }
    // Rien devant (poussée hors du couloir par ses voisines, ou nœud courant
    // passé de biais) : le couloir est derrière, on y revient.
    if (target < 0) {
      for (let j = this.pathIndex - 1; j >= Math.max(0, this.pathIndex - LOOKAHEAD); j--) {
        if (map.segmentClear(this.x, this.y, path[j].tx * TILE + TILE / 2, path[j].ty * TILE + TILE / 2, r)) { target = j; break; }
      }
    }
    // Rien nulle part : on marche en aveugle vers le nœud courant — les
    // glissements font le reste — et le blocage compte double, pour recalculer
    // vite depuis ici plutôt que de rester planté.
    const aveugle = target < 0;
    if (aveugle) target = Math.min(last, this.pathIndex); else this.pathIndex = target;
    const nodeX = path[target].tx * TILE + TILE / 2;
    const nodeY = path[target].ty * TILE + TILE / 2;
    const dx = nodeX - this.x, dy = nodeY - this.y;
    // Pile au centre du nœud visé (déposée là par un recalage) : pas de 0/0,
    // qui rendait l'orientation NaN.
    const d = hypot(dx, dy) || 0.001;
    if (aveugle) this.stuckTime += dt;

    let vx = dx / d, vy = dy / d;
    const sep = this.world.separationForce(this);
    vx += sep.x; vy += sep.y;
    const len = hypot(vx, vy) || 1;
    vx /= len; vy /= len;

    this.facing = atan2(vy, vx);
    const step = this.speedPx() * dt;
    this.tryMove(vx * step, vy * step, dx, dy);

    // Ce qui compte n'est pas de bouger, mais de se RAPPROCHER du point visé :
    // en longeant un obstacle, une unité avance à pleine vitesse tout en
    // s'éloignant de sa cible. Sans progression réelle, on recalcule un chemin
    // depuis la position courante — un nombre borné de fois.
    const after = hypot(nodeX - this.x, nodeY - this.y);
    // Le progrès se juge aussi sur le trajet entier. Poussée par des voisins
    // contre un angle, une unité peut viser un nœud puis le précédent, un
    // tick sur deux : chaque pas la rapproche de celui qu'elle vise, jamais
    // du bout. Le test par pas n'y voyait rien — elle oscillait des minutes.
    const reste = after + this.resteDepuis(target);
    if (reste < this.meilleurReste - 1) { this.meilleurReste = reste; this.sansProgres = 0; }
    else this.sansProgres += dt;
    if (after > d - step * 0.3 || this.sansProgres > 1.2) {
      this.stuckTime += dt;
      if (this.stuckTime > 0.8 && this.repathCooldown <= 0) {
        this.repathCooldown = 0.8;
        this.stuckTime = 0;
        if (this.repathAttempts >= MAX_REPATHS) { this.pathIndex = path.length; return true; }
        this.repathAttempts++;
        this.relancerChemin();
      }
    } else if (this.stuckTime > 0) {
      this.stuckTime = Math.max(0, this.stuckTime - dt * 2);
    }
    return false;
  }

  /** Le demi-côté de son corps contre ce qui ne bouge pas (murs, arbres, rives), en pixels. */
  get demiCorps() { const r = this.radius * BODY; return this.def.naval ? Math.min(r, COQUE) : r; }

  /**
   * Déplacement avec contournement des obstacles.
   *
   * L'ancienne version ne gardait que la composante non bloquée du pas : le
   * long d'un mur orienté nord-sud, une unité qui voulait monter n'avançait
   * plus que de la minuscule part est-ouest de son pas — elle rampait. On
   * glisse désormais à pleine vitesse le long de l'obstacle, et on s'en écarte
   * perpendiculairement si les deux axes sont bloqués.
   */
  tryMove(dx, dy, capX = dx, capY = dy) {
    const map = this.carte;
    const r = this.demiCorps;
    // Prise dans une case bloquée (bâtiment posé dessus, partie restaurée…) :
    // aucun pas n'y serait permis. On la remet sur la case libre la plus proche.
    const tx = Math.floor(this.x / TILE), ty = Math.floor(this.y / TILE);
    if (map.isBlocked(tx, ty)) {
      const free = map.findOpenTile(tx, ty, 6);
      if (free) { this.x = free.tx * TILE + TILE / 2; this.y = free.ty * TILE + TILE / 2; }
      return;
    }
    // Centre sur du libre mais corps à cheval sur une case bloquée depuis
    // (bâtiment posé tout contre) : chaque pas exige quatre coins sur du
    // libre, et aucun pas plus court que le débord ne l'obtient — l'unité
    // restait figée contre le mur, des minutes. On la décale juste assez.
    if (!map.canStand(this.x, this.y, r)) {
      for (let d = 1; d <= Math.ceil(2 * r); d++) {
        for (const [ox, oy] of [[d, 0], [-d, 0], [0, d], [0, -d], [d, d], [-d, d], [d, -d], [-d, -d]]) {
          if (map.canStand(this.x + ox, this.y + oy, r)) { this.x += ox; this.y += oy; return; }
        }
      }
      return;
    }
    const apply = (ox, oy) => {
      if ((ox === 0 && oy === 0) || !map.canStand(this.x + ox, this.y + oy, r)) return false;
      this.x = clamp(this.x + ox, 2, map.pixelWidth - 2);
      this.y = clamp(this.y + oy, 2, map.pixelHeight - 2);
      return true;
    };

    if (apply(dx, dy)) return;
    const len = hypot(dx, dy);
    if (len < 0.0001) return;
    // Les glissements suivent le cap voulu (capX, capY), pas le pas lui-même :
    // la poussée d'un voisin, ajoutée au pas, envoyait glisser du mauvais
    // côté d'un angle — vers le bas, puis vers le haut au tick suivant, sans fin.
    const lc = hypot(capX, capY) || 1;
    const ux = capX / lc, uy = capY / lc;

    // Glissement le long de l'axe dominant, puis de l'autre.
    const slides = Math.abs(ux) >= Math.abs(uy)
      ? [[Math.sign(ux) * len, 0], [0, Math.sign(uy) * len]]
      : [[0, Math.sign(uy) * len], [Math.sign(ux) * len, 0]];
    for (const [ox, oy] of slides) if (apply(ox, oy)) return;

    // Coincé dans un angle : on s'écarte perpendiculairement pour le contourner.
    if (apply(-uy * len, ux * len)) return;
    apply(uy * len, -ux * len);
  }
}

// ===========================================================================
// ANIMAUX
// ===========================================================================

/**
 * Un animal : une unité sans camp (playerIndex -1, « la nature ») qui pâture
 * autour d'un point, détale quand on la frappe si elle est sauvage, et laisse
 * une carcasse à récolter (voir World.deposerCarcasse). Un cochon se capture :
 * il devient l'unité du premier joueur qui l'approche, cesse d'errer, se mène
 * comme une unité et s'abat au village. Toute l'aléa passe par le générateur
 * du monde : même graine, mêmes hardes, même pâture.
 */
export class Animal extends Unit {
  constructor(world, type, x, y, playerIndex = -1) {
    super(world, playerIndex, type, x, y);
    this.isAnimal = true;
    this.stance = 'passive';       // ni riposte, ni cible prise d'initiative
    this.home = { x, y };          // centre de pâture
    this.wanderTimer = 1 + world.rng.next() * 4;
    this.fleeTimer = 0;
    this.captureCooldown = 0;
  }

  get sauvage() { return this.playerIndex < 0; }

  /** Ce qu'elle est à l'écran : cerf ou biche (js/betes.js) — pour la partie, c'est le même gibier. */
  get aspect() { return aspectDe(this); }

  speedPx() { return this.def.speed * TILE * (this.fleeTimer > 0 ? 1.6 : 1); }

  takeDamage(amount, source) {
    super.takeDamage(amount, source);
    // Frappé, un animal sauvage détale — quelques cases, puis il s'arrête :
    // le chasseur le rattrape à l'arrêt, comme dans AoE.
    if (!this.dead && this.def.sauvage && this.sauvage && source) this.fuir(source, 4);
  }

  update(dt) {
    if (this.dead) return;
    if (this.repathCooldown > 0) this.repathCooldown -= dt;
    if (this.fleeTimer > 0) this.fleeTimer -= dt;
    if (this.captureCooldown > 0) this.captureCooldown -= dt;
    if (this.state === STATE.IDLE) {
      const sep = this.world.separationForce(this);
      if (sep.x !== 0 || sep.y !== 0) this.tryMove(sep.x * 14 * dt, sep.y * 14 * dt);
    }
    if (this.state === STATE.MOVE) {
      if (this.followPath(dt)) { this.state = STATE.IDLE; this.destination = null; this.repathAttempts = 0; }
    } else if (this.state !== STATE.IDLE) {
      // Un animal ne connaît que l'arrêt et la marche.
      this.state = STATE.IDLE; this.target = null; this.path = null;
    }
    if (this.def.capturable && this.captureCooldown <= 0) {
      this.captureCooldown = 0.5;
      // Une unité d'un autre camp tout près, et personne du sien pour le
      // garder : le cochon change de main — sauvage comme déjà capturé.
      const maitre = this.world.unitePres(this, TILE * 1.6);
      if (maitre && maitre.playerIndex !== this.playerIndex
          && (this.sauvage || !this.world.unitePres(this, TILE * 1.6, this.playerIndex))) {
        this.capturer(maitre.playerIndex);
        return;
      }
    }
    if (!this.sauvage) return;     // capturé : il attend les ordres de son maître
    this.wanderTimer -= dt;
    if (this.wanderTimer <= 0 && this.state === STATE.IDLE) {
      this.wanderTimer = 4 + this.world.rng.next() * 7;
      this.brouter();
    }
  }

  /** Un pas de pâture : un point à portée du centre de la harde. */
  brouter() {
    const rng = this.world.rng;
    const a = rng.next() * Math.PI * 2, r = (0.4 + rng.next() * 0.6) * (this.def.patureCases || 2) * TILE;
    this.allerVers(this.home.x + cos(a) * r, this.home.y + sin(a) * r);
  }

  fuir(menace, cases) {
    const dx = this.x - menace.x, dy = this.y - menace.y;
    const n = hypot(dx, dy) || 1;
    this.fleeTimer = 1.5;
    this.wanderTimer = 3 + this.world.rng.next() * 3;
    const x = this.x + (dx / n) * cases * TILE, y = this.y + (dy / n) * cases * TILE;
    this.home = { x, y };          // la harde ne revient pas sous le couteau
    this.allerVers(x, y);
  }

  allerVers(x, y) {
    const map = this.world.map;
    const tx = Math.max(0, Math.min(map.w - 1, Math.floor(x / TILE)));
    const ty = Math.max(0, Math.min(map.h - 1, Math.floor(y / TILE)));
    const libre = map.isOpenTile(tx, ty) ? { tx, ty } : map.findFreeTile(tx, ty, 3);
    if (!libre) return;
    this.destination = { x: libre.tx * TILE + TILE / 2, y: libre.ty * TILE + TILE / 2 };
    this.state = STATE.MOVE;
    this.repathAttempts = 0;
    this.requestPathTo(this.destination.x, this.destination.y);
  }

  /** Le cochon change de camp : il cesse d'errer et se mène comme une unité. */
  capturer(playerIndex) {
    if (playerIndex < 0 || playerIndex === this.playerIndex) return;
    this.playerIndex = playerIndex;
    this.state = STATE.IDLE; this.path = null; this.destination = null;
    this.world.onAnimalCaptured(this);
  }
}

// ===========================================================================
// BÂTIMENTS
// ===========================================================================

export class Building extends Entity {
  constructor(world, playerIndex, type, tx, ty, complete = false) {
    const def = BUILDING_TYPES[type];
    const size = def.size;
    super(world, playerIndex, def, (tx + size / 2) * TILE, (ty + size / 2) * TILE);
    this.kind = 'building';
    this.tx = tx;
    this.ty = ty;
    this.size = size;
    this.radius = (size * TILE) / 2;
    this.complete = complete;
    this.buildProgress = complete ? def.buildTime : 0;
    this.hp = complete ? def.hp : Math.max(1, def.hp * 0.05);
    this.queue = [];
    this.productionTime = 0;
    this.rally = null;
    this.attackCooldown = 0;
    this.scanCooldown = world.rng.next() * 0.5;
    this.target = null;
    this.foodLeft = def.farmFood || 0;
    this.garrison = [];          // unités à l'abri à l'intérieur
    this.activeBuilders = 0;     // bâtisseurs présents ce tick
    this.builderCount = 0;       // relevé du tick précédent (rendement)
    this.assignedBuilders = 0;   // ouvriers affectés, y compris en chemin
    this.createdAt = world.time;
    // Un mur n'est d'abord qu'un tracé au sol : il ne ferme sa case qu'au premier coup de pioche (voir Remparts.fonder).
    if (def.rempart) { this.fonde = complete; this.verrouille = false; this.axe = 2; }
    if (!def.walkable && (!def.rempart || complete)) this.occupyTiles();
    // Un port regarde l'eau : son cap se lit sur la carte, il n'est jamais sauvegardé.
    if (def.rive) { this.cap = Math.max(0, capDuPort(world.map, tx, ty)); this.plan = world.map.planDuPort(tx, ty); }
  }

  /** Ce que ses cases ferment, et à qui : à tous — sauf un portail, ouvert à son équipe tant qu'il n'est pas verrouillé. */
  get fermeture() {
    return this.def.portail && !this.verrouille ? BLOCK.PORTAIL << Math.max(0, this.player.equipe || 0) : BLOCK.BUILDING;
  }

  occupyTiles() {
    const map = this.world.map;
    for (let y = this.ty; y < this.ty + this.size; y++) {
      for (let x = this.tx; x < this.tx + this.size; x++) map.block(x, y, this.fermeture);
    }
    if (this.def.rive) releverLaMer(map, this.tx - 2, this.ty - 2, this.tx + this.size + 1, this.ty + this.size + 1);
  }

  releaseTiles() {
    const map = this.world.map;
    for (let y = this.ty; y < this.ty + this.size; y++) {
      for (let x = this.tx; x < this.tx + this.size; x++) map.unblock(x, y, this.fermeture);
    }
    if (this.def.rive) {
      releverLaMer(map, this.tx - 2, this.ty - 2, this.tx + this.size + 1, this.ty + this.size + 1);
      if (map.glace) this.world.glace.relever();   // (un gel en cours prend l'eau qu'il couvrait)
    }
  }

  rangePx() {
    // (Les flèches barbelées, et le trait d'un peuple dont les tours tirent plus loin.)
    return ((this.def.range || 0) + this.player.mods.range + (this.type === 'tower' ? this.player.mods.porteeDesTours || 0 : 0)) * TILE;
  }

  /**
   * Rendement décroissant des bâtisseurs, comme dans AoE : deux ouvriers vont
   * plus vite qu'un, mais pas deux fois plus.
   */
  buildEfficiency() {
    const n = Math.max(1, this.builderCount);
    return pow(n, BUILDER_EXPONENT) / n;
  }

  addBuildProgress(dt) {
    if (this.complete) return;
    this.unreachable = false;
    // Les coups reçus restent : le marteau AJOUTE des points de vie, il ne
    // ramène pas le chantier à ce que son avancement « devrait » valoir.
    // Avant, chaque coup était effacé au coup de marteau suivant — une
    // caserne attaquée par huit miliciens se terminait à 797/800.
    const du = (p) => this.maxHp * (0.05 + 0.95 * clamp(p / this.def.buildTime, 0, 1));
    const ecart = this.hp - du(this.buildProgress);   // négatif : les dégâts reçus
    // (Un peuple peut bâtir plus vite : sa vitesse de chantier, en pour cent.)
    this.buildProgress += dt * this.buildEfficiency() * ((this.player.mods.construction || 100) / 100);
    this.hp = Math.min(this.maxHp, du(this.buildProgress) + ecart);
    if (this.buildProgress >= this.def.buildTime) {
      this.complete = true;
      this.world.onBuildingCompleted(this);
    }
  }

  takeFarmFood(amount) {
    if (this.foodLeft <= 0) return 0;
    const taken = Math.min(this.foodLeft, amount);
    this.foodLeft -= taken;
    if (this.foodLeft <= 0) this.world.killEntity(this, null, true);
    return taken;
  }

  /** Point d'apparition des unités : juste sous le bâtiment, sur une case libre. */
  spawnPoint() {
    const map = this.world.remparts.carteDe(this.playerIndex);
    const milieu = Math.floor(this.size / 2);
    // Une case OUVERTE : la case libre la plus proche peut être une poche murée
    // par les bâtiments voisins, d'où l'unité formée — ou sortie de l'abri — ne
    // sortirait jamais.
    // (Et pas dans un mur qui dépasse, du sien ou du voisin : js/debords.js.)
    const { cases: murs } = this.world.debords, dansUnMur = murs && ((i) => murs[i] !== 0);
    let free = (murs && map.findOpenTile(this.tx + milieu, this.ty + this.size, 3, 40, dansUnMur)) || map.findOpenTile(this.tx + milieu, this.ty + this.size, 8);
    // Pour un camp qui a relevé les bâtiments ennemis qui tirent près de chez
    // lui (voir World.zoneEvitee) : si cette sortie est sous leurs flèches, ou
    // ne débouche que là, on sort par une autre case de son pourtour (ou une
    // case plus loin) qui n'y est pas, s'il en est une. Sinon chaque troupe
    // formée — chaque ouvrier, dans une cour dont la seule issue est battue —
    // tombait en sortant, l'une après l'autre.
    const evite = this.world.zoneEvitee(this.playerIndex);
    const battue = evite && ((i) => evite[i] === 2);
    if (battue && free && (battue(map.idx(free.tx, free.ty)) || map.floodSize(free.tx, free.ty, 40, battue) < 40)) {
      free = (murs && map.findOpenTile(this.tx + milieu, this.ty + milieu, milieu + 2, 40, (i) => battue(i) || dansUnMur(i)))
        || map.findOpenTile(this.tx + milieu, this.ty + milieu, milieu + 2, 40, battue) || free;
    }
    free = free || map.findFreeTile(this.tx - 1, this.ty + this.size, 10);
    if (free) return { x: free.tx * TILE + TILE / 2, y: free.ty * TILE + TILE / 2 };
    return { x: this.x, y: this.y + this.radius + TILE };
  }

  /** Où un navire de ce type prend la mer : devant le quai, en eau assez dégagée pour lui. Null s'il n'y en a pas. */
  misALeau(type) {
    const carte = this.world.map[UNIT_TYPES[type].naval];
    const [ux, uy] = CAPS[this.cap], k = ux && uy ? 2 : 3;
    const cx = this.tx + 1 + ux * k, cy = this.ty + 1 + uy * k;
    for (let r = 0; r <= 5; r++) {
      let choix = null, plusPres = Infinity;
      for (let y = cy - r; y <= cy + r; y++) {
        for (let x = cx - r; x <= cx + r; x++) {
          if (Math.max(Math.abs(x - cx), Math.abs(y - cy)) !== r || carte.isBlocked(x, y)) continue;
          const d = carre(x - cx) + carre(y - cy);
          if (d < plusPres && carte.floodSize(x, y, 40) >= 40) { plusPres = d; choix = { x: x * TILE + TILE / 2, y: y * TILE + TILE / 2 }; }
        }
      }
      if (choix) return choix;
    }
    return null;
  }

  /** Les navires du camp, au calme près du quai, y retrouvent leurs points de vie. */
  radouber(dt) {
    this.world.grid.forEachNear(this.x, this.y, TILE * 5, (u) => {
      if (u.kind !== 'unit' || !u.def.naval || u.dead || u.playerIndex !== this.playerIndex || u.hp >= u.maxHp) return;
      if (this.world.time - u.lastHitAt < HORS_DU_COMBAT || this.edgeDistanceTo(u.x, u.y) > TILE * 3.5) return;
      u.hp = Math.min(u.maxHp, u.hp + 4 * dt);
    });
  }

  enqueue(item) { this.queue.push(item); }

  // --- Garnison ---------------------------------------------------------

  canGarrison(unit) {
    const g = this.def.garrison;
    if (!g || !this.complete || this.dead || !unit || unit.dead) return false;
    if (unit.playerIndex !== this.playerIndex) return false;
    if (this.garrison.length >= g.capacity) return false;
    return g.classes.includes(unit.def.class);
  }

  addToGarrison(unit) {
    if (!this.canGarrison(unit)) return false;
    this.garrison.push(unit);
    unit.enterGarrison(this);
    return true;
  }

  releaseGarrison() {
    const released = this.garrison.slice();
    this.garrison.length = 0;
    for (const unit of released) unit.leaveGarrison();
    return released;
  }

  /** Nombre de flèches par salve : une de base, plus une par occupant. */
  arrowCount() {
    if (!this.def.attack) return 0;
    const base = this.def.garrisonOnly ? 0 : 1;
    const g = this.def.garrison;
    const extra = g && g.arrows ? Math.min(this.garrison.length, 5) : 0;
    return base + extra;
  }

  update(dt) {
    if (this.dead || !this.complete) return;
    if (this.attackCooldown > 0) this.attackCooldown -= dt;
    this.healGarrison(dt);
    if (this.def.rive) this.radouber(dt);
    this.updateProduction(dt);
    if (this.def.attack) this.updateDefense(dt);
  }

  healGarrison(dt) {
    const g = this.def.garrison;
    if (!g || !g.heal || this.garrison.length === 0) return;
    for (const unit of this.garrison) {
      if (unit.hp < unit.maxHp) unit.hp = Math.min(unit.maxHp, unit.hp + g.heal * dt);
    }
  }

  updateProduction(dt) {
    if (this.queue.length === 0) return;
    const item = this.queue[0];
    // Il faut la place de l'unité entière : une Hydre en occupe trois.
    if (item.kind === 'unit' && this.player.pop + this.world.placesDe(item.id, this.playerIndex) > this.player.popCap) {
      this.world.notifyPopBlocked(this.playerIndex);
      return;
    }
    item.timeLeft -= dt;
    if (item.timeLeft > 0) return;
    this.queue.shift();
    this.world.completeProduction(this, item);
  }

  updateDefense(dt) {
    if (this.arrowCount() <= 0) { this.target = null; return; }
    if (this.target && (this.target.dead || this.target.garrisonedIn || (this.world.pouvoirs.voile && this.world.pouvoirs.cachee(this.target, this.playerIndex))
        || this.target.edgeDistanceTo(this.x, this.y) > this.rangePx() + TILE)) {
      this.target = null;
    }
    if (!this.target) {
      this.scanCooldown -= dt;
      if (this.scanCooldown > 0) return;
      this.scanCooldown = 0.4;
      this.target = this.world.findEnemyNear(this, this.rangePx());
    }
    if (this.target && this.attackCooldown <= 0) {
      const arrows = this.arrowCount();
      if (arrows <= 0) return;         // bâtiment vide : il n'y a personne pour tirer
      this.attackCooldown = this.def.attackSpeed * this.world.pouvoirs.attenteDuTir(this);   // (les pieds dans l'eau, il tire moins vite)
      for (let i = 0; i < arrows; i++) this.world.performAttack(this, this.target);
    }
  }

  get progressRatio() { return clamp(this.buildProgress / this.def.buildTime, 0, 1); }
}

// ===========================================================================
// PROJECTILES
// ===========================================================================

export class Projectile {
  constructor(world, source, target, damage) {
    this.world = world;
    this.x = source.x;
    this.y = source.y - (source.kind === 'building' ? 10 : 6);
    this.target = target;
    this.damage = damage;
    this.source = source;
    this.speed = 13 * TILE;
    this.dead = false;
    this.lastX = target.x;
    this.lastY = target.y;
    this.startX = this.x;
    this.startY = this.y;
    this.travel = 0;
    this.totalDist = Math.max(1, dist(this.x, this.y, target.x, target.y));
    // Un boulet (`splash`, en cases) vise le SOL où se tenait la cible, bien
    // plus lentement qu'une flèche, et y frappe tout ce qui s'y trouve à
    // l'arrivée. À quatre cases par seconde, tiré de cinq cases ou plus, il
    // laisse à un fantassin en marche le temps de sortir de la zone (à 6,5,
    // seul un cheval au galop l'esquivait).
    this.splash = (source.def && source.def.splash) || 0;
    if (this.splash) { this.sol = { x: target.x, y: target.y }; this.speed = 4 * TILE; }
    // Un souffle en ligne (`ligne`, en cases) file droit sur sa cible et ne s'arrête qu'au bout : World.brulerEnPassant.
    this.ligne = (source.def && source.def.ligne) || 0;
    if (this.ligne) { this.sol = { x: source.x + ((target.x - source.x) / this.totalDist) * this.ligne * TILE, y: source.y + ((target.y - source.y) / this.totalDist) * this.ligne * TILE }; this.speed = 8 * TILE; this.brules = []; }
  }

  update(dt) {
    if (this.sol) {
      const dx = this.sol.x - this.x, dy = this.sol.y - this.y;
      const d = hypot(dx, dy);
      const step = this.speed * dt;
      this.travel += step;
      if (d <= step) {
        this.x = this.sol.x; this.y = this.sol.y;
        this.dead = true;
        if (this.ligne) this.world.brulerEnPassant(this); else this.world.impactDeZone(this);
        return;
      }
      this.x += (dx / d) * step;
      this.y += (dy / d) * step;
      this.angle = atan2(dy, dx);
      if (this.ligne) this.world.brulerEnPassant(this);
      return;
    }
    // Une cible entrée dans un abri a quitté la carte : la flèche finit sa
    // course là où elle l'a vue en dernier, sans la toucher.
    const enJeu = this.target && !this.target.dead && !this.target.garrisonedIn;
    const tx = enJeu ? this.target.x : this.lastX;
    const ty = enJeu ? this.target.y : this.lastY;
    this.lastX = tx; this.lastY = ty;
    const dx = tx - this.x, dy = ty - this.y;
    const d = hypot(dx, dy);
    const step = this.speed * dt;
    this.travel += step;
    if (d <= step) {
      this.x = tx; this.y = ty;
      this.dead = true;
      if (enJeu && this.world.pouvoirs.sousUnDome(this.target)) {   // (le trait s'éteint sur le dôme)
        this.world.effects.push({ kind: 'pare', x: tx, y: ty, life: 0.3, max: 0.3 });
        return;
      }
      if (enJeu && this.world.pouvoirs.emporte(this.target)) {   // (le vent des pétales l'emporte)
        this.world.effects.push({ kind: 'petale', x: tx, y: ty, life: 0.6, max: 0.6 });
        return;
      }
      if (enJeu) {
        this.target.takeDamage(this.damage, this.source);
        this.world.empoisonner(this.target, this.source);
        const camp = this.world.players[this.source.playerIndex];
        if (camp && camp.mods.chaine && this.source.kind !== 'building' && this.source.def && !this.source.def.naval && UNIT_TYPES[this.source.type]) this.world.rebondir(this);
      }
      return;
    }
    this.x += (dx / d) * step;
    this.y += (dy / d) * step;
    this.angle = atan2(dy, dx);
    if (this.travel > this.totalDist * 3 + TILE * 10) this.dead = true;
  }
}
