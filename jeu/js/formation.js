// ---------------------------------------------------------------------------
// L'ordre de bataille d'un groupe.
//
// Un groupe mêlé ne marche plus en tas : les plus solides devant, ceux qui
// cognent juste derrière, puis ceux qui tirent, puis les engins, et tout au
// fond celles qui soignent (et les ouvriers). Le devant est du côté de
// l'ennemi quand il y en a un en vue, sinon du côté où l'on va.
//
//   unite.groupe  : le nom de l'ordre reçu ensemble ('' : aucun) ;
//   unite.recul   : à combien derrière le premier rang est sa place, en pixels ;
//   unite.allure  : son pas dans le groupe — qui est en avance sur sa place
//                   ralentit, qui est en retard force : l'ordre se forme en marchant ;
//   unite.escorte : une soigneuse derrière sa troupe. Tant que la troupe se bat,
//                   elle se tient dans son dos au lieu de marcher sur le but ;
//   unite.place   : sa place à l'arrivée, qu'elle reprend le combat fini ;
//   unite.front   : de quel côté regarder une fois arrivé.
//
// Sur « attaquer », le groupe s'approche aussi en ordre — une cible au loin et
// qui ne bouge pas —, puis chacun reprend son pas au contact.
//
// Un ordre donné à une seule troupe n'est pas concerné, ni les navires entre
// eux (ils gardent seulement leurs distances). Tout se calcule sans tirage au
// sort : une même partie se rejoue à l'identique.
// ---------------------------------------------------------------------------

import { TILE } from './config.js';
import { STATE } from './entities.js';
import { clamp, dist } from './utils.js';
import { atan2, cos, hypot, sin } from './calcul.js';

/** À partir de cette portée, en cases, on se bat à distance. */
const PORTEE_DE_TIR = 3;
/** Entre deux rangs, et entre deux voisins, en cases. */
const ECART = 1.15;
/** Au corps à corps, on ne partage le rang d'un plus solide que si l'on encaisse au moins cette part de ce qu'il encaisse. */
const DU_MEME_BOIS = 0.6;
/** Autour du groupe et du but, on tient compte des ennemis jusqu'à cette distance, en cases. */
const MENACE = 9;
/** À cette distance de la cible, en cases, la troupe qui attaque rompt le pas. */
const CONTACT = 5;
/** Une soigneuse se tient à tant de cases derrière ceux qui se battent au corps à corps — à portée de les soigner — ou derrière les tireurs. */
const DERRIERE_LA_MELEE = 3.4, DERRIERE_LES_TIREURS = 1.6;
/** Des soigneuses envoyées seules sur un ennemi s'arrêtent à cette distance, en cases. */
const A_L_ECART = 6.5;
/** Le pas du groupe se règle, et les soigneuses se replacent, deux fois par seconde. */
const PERIODE = 0.5;

/** Son rang dans l'ordre de bataille : 0 au corps à corps, 1 à distance, 2 les engins, 3 ceux qui ne se battent pas. */
export function rangDe(unite) {
  const d = unite.def;
  if (d.heal || d.class === 'villager' || !(d.attack > 0)) return 3;
  if (d.class === 'siege') return 2;
  return d.range >= PORTEE_DE_TIR ? 1 : 0;
}

/** Ce qu'elle encaisse : ses points de vie, armure comprise. */
export const robustesse = (u) => u.maxHp * (1 + 0.1 * (u.meleeArmor() + u.pierceArmor()));

/** Un soldat : il se bat, à pied ou monté, et n'est pas un engin. */
const estSoldat = (u) => rangDe(u) < 2;

/**
 * Les rangs du groupe, de l'avant vers l'arrière. On remplit le premier avec
 * les plus solides ; les tireurs commencent un rang à eux, la plus longue
 * portée derrière ; de même les engins, puis ceux qui ne se battent pas.
 */
export function rangsDe(unites) {
  const large = clamp(Math.ceil(Math.sqrt(unites.length * 1.7)), 2, 10);
  const rangs = [];
  for (let r = 0; r <= 3; r++) {
    const corps = unites.filter((u) => rangDe(u) === r)
      .sort((a, b) => (r === 0 ? robustesse(b) - robustesse(a) : a.def.range - b.def.range) || a.id - b.id);
    let rang = null;
    for (const u of corps) {
      // Nettement moins solide que le premier du rang : il se met derrière, pas à côté.
      if (!rang || rang.length >= large || (r === 0 && robustesse(u) < robustesse(rang[0]) * DU_MEME_BOIS)) rangs.push(rang = []);
      rang.push(u);
    }
  }
  return rangs;
}

const centre = (l) => ({ x: l.reduce((s, u) => s + u.x, 0) / l.length, y: l.reduce((s, u) => s + u.y, 0) / l.length });

/** Le vecteur unité de `a` vers `b`, ou null s'ils se touchent. */
function vers(a, b, minimum = 1) {
  const dx = b.x - a.x, dy = b.y - a.y, d = hypot(dx, dy);
  return d < minimum ? null : { x: dx / d, y: dy / d };
}

export class Formation {
  constructor(world) { this.world = world; }

  /** De quel côté est le devant : vers les ennemis en vue près du but ou du groupe, sinon dans le sens de la marche. */
  devant(unites, but) {
    const w = this.world, camp = unites[0].playerIndex, ici = centre(unites);
    const vus = [];
    for (const e of w.units) {
      if (e.dead || e.isAnimal || e.isVillager || e.garrisonedIn || e.def.naval || !(e.def.attack > 0) || w.allies(e.playerIndex, camp)) continue;
      if (dist(e.x, e.y, but.x, but.y) > MENACE * TILE && dist(e.x, e.y, ici.x, ici.y) > MENACE * TILE) continue;
      if (!w.voit(camp, e.x, e.y) || w.pouvoirs.cachee(e, camp)) continue;   // (le brouillard ne se trahit pas, ni la jungle)
      vus.push(e);
    }
    const face = vus.length ? vers(but, centre(vus), TILE) : null;
    if (face) return face;
    return vers(ici, but, TILE) || { x: cos(unites[0].facing || 0), y: sin(unites[0].facing || 0) };
  }

  /** La place de chacun autour du but : [{ u, x, y, recul, front }]. */
  places(unites, x, y) {
    const { map } = this.world, face = this.devant(unites, { x, y }), rangs = rangsDe(unites);
    // (Des navires se tiennent plus au large l'un de l'autre.)
    let ecart = TILE * ECART;
    for (const u of unites) if (u.def.naval) ecart = Math.max(ecart, u.radius * 2.3);
    const places = [];
    rangs.forEach((rang, r) => {
      const recul = r * ecart, fond = recul - ((rangs.length - 1) / 2) * ecart;
      // Dans le rang, chacun garde son côté : personne ne se croise.
      const cote = (u) => -u.x * face.y + u.y * face.x;
      [...rang].sort((a, b) => cote(a) - cote(b) || a.id - b.id).forEach((u, i) => {
        const d = (i - (rang.length - 1) / 2) * ecart;
        places.push({
          u, recul, front: atan2(face.y, face.x),
          x: clamp(x - face.x * fond - face.y * d, TILE, map.pixelWidth - TILE),
          y: clamp(y - face.y * fond + face.x * d, TILE, map.pixelHeight - TILE),
        });
      });
    });
    return places;
  }

  /** Le pas du plus lent, en pixels par seconde. */
  pasDuPlusLent(unites) {
    let lent = Infinity;
    for (const u of unites) lent = Math.min(lent, u.def.speed * TILE * (u.isVillager ? u.player.mods.villagerSpeed : 1));
    return lent;
  }

  /** Le nom d'un ordre : deux ordres n'ont jamais le même. */
  numeroter(unites) { return `${Math.min(...unites.map((u) => u.id))}@${this.world.time.toFixed(2)}`; }

  /** Marche de groupe : tous arrivent ensemble, chacun à sa place. */
  marcher(unites, x, y, aggressive) {
    const lent = this.pasDuPlusLent(unites), places = this.places(unites, x, y);
    const numero = this.numeroter(unites);
    const soldats = unites.some(estSoldat);
    for (const p of places) {
      p.u.moveTo(p.x, p.y, aggressive);
      p.u.groupSpeed = lent;
      p.u.groupe = numero; p.u.recul = p.recul; p.u.front = p.front;
      if (p.u.def.heal && soldats) { p.u.escorte = true; p.u.place = { x: p.x, y: p.y }; }
    }
  }

  /**
   * « Attaquer » : ceux qui se battent prennent la cible, en ordre si elle est
   * loin ; les soigneuses les suivent, dans leur dos — jamais jusqu'à la cible.
   */
  attaquer(unites, cible) {
    const soigneuses = unites.filter((u) => u.def.heal && !u.garrisonedIn);
    const troupe = unites.filter((u) => !u.def.heal && !u.garrisonedIn);
    for (const u of troupe) u.attackEntity(cible);
    const soldats = troupe.filter((u) => estSoldat(u) && !u.def.naval && u.state === STATE.ATTACK);
    if (soldats.length + soigneuses.length < 2 || !soldats.length) { this.aLEcart(soigneuses, cible); return; }
    const numero = this.numeroter([...soldats, ...soigneuses]);
    const rangs = rangsDe(soldats);
    rangs.forEach((rang, r) => { for (const u of rang) { u.groupe = numero; u.recul = r * TILE * ECART; } });
    // De loin, et si la cible ne se sauve pas : au pas du groupe jusqu'au contact (voir regler).
    if (soldats.length > 1 && !this.bouge(cible) && !this.auContact(soldats, cible)) {
      const lent = this.pasDuPlusLent(soldats);
      for (const u of soldats) u.groupSpeed = lent;
    }
    for (const s of soigneuses) {
      s.stop();
      s.groupe = numero; s.escorte = true;
      this.replacer(s);
    }
  }

  /** Des soigneuses sans troupe à suivre : elles s'approchent, sans aller au contact. */
  aLEcart(soigneuses, cible) {
    for (const s of soigneuses) {
      const d = dist(s.x, s.y, cible.x, cible.y), loin = A_L_ECART * TILE;
      if (d <= loin) { s.stop(); continue; }
      s.moveTo(cible.x + ((s.x - cible.x) / d) * loin, cible.y + ((s.y - cible.y) / d) * loin);
    }
  }

  bouge(cible) { return cible.kind === 'unit' && (cible.state === STATE.MOVE || cible.state === STATE.ATTACK_MOVE || !!cible.isAnimal); }

  auContact(soldats, cible) {
    return soldats.some((u) => cible.edgeDistanceTo(u.x, u.y) <= Math.max(CONTACT * TILE, u.rangePx() + u.radius)
      || this.world.time - u.lastHitAt < 1);
  }

  // --- Deux fois par seconde -------------------------------------------------

  update(dt) {
    const w = this.world;
    if (Math.floor(w.time / PERIODE) === Math.floor((w.time - dt) / PERIODE)) return;
    const groupes = new Map();
    for (const u of w.units) {
      if (!u.groupe || u.dead || u.garrisonedIn) continue;
      if (!groupes.has(u.groupe)) groupes.set(u.groupe, []);
      groupes.get(u.groupe).push(u);
    }
    for (const g of groupes.values()) { this.regler(g); this.escorter(g); }
  }

  /** Le pas de chacun, d'après sa place : ce qui lui reste à faire, comparé aux autres. */
  regler(groupe) {
    const enMarche = groupe.filter((u) => u.groupSpeed > 0 && u.destination && (u.state === STATE.MOVE || u.state === STATE.ATTACK_MOVE));
    const enAssaut = groupe.filter((u) => u.groupSpeed > 0 && u.state === STATE.ATTACK && u.target && !u.autoTarget);
    if (enAssaut.length && (this.bouge(enAssaut[0].target) || this.auContact(enAssaut, enAssaut[0].target))) {
      for (const u of enAssaut) { u.groupSpeed = 0; u.allure = 1; }   // au contact : chacun son pas
      return;
    }
    this.accorder(enMarche, (u) => dist(u.x, u.y, u.destination.x, u.destination.y));
    this.accorder(enAssaut, (u) => dist(u.x, u.y, u.target.x, u.target.y) - u.recul);
  }

  /** On se règle sur le premier rang : personne ne va plus vite que ceux qui doivent être devant. */
  accorder(unites, reste) {
    if (unites.length < 2) { for (const u of unites) u.allure = 1; return; }
    const devant = Math.min(...unites.map((u) => u.recul)), tete = unites.filter((u) => u.recul === devant).map(reste).sort((a, b) => a - b);
    const repere = tete[tete.length >> 1];
    for (const u of unites) {
      const retard = reste(u) - repere;
      // (Tout près du but, chacun finit à son pas ; et l'on n'attend pas à l'arrêt un premier rang resté très loin.)
      u.allure = repere < TILE * 1.5 ? 1 : retard < -10 * TILE ? 0.75 : clamp(1 + retard / (TILE * 1.6), 0.25, 1.8);
    }
  }

  // --- Les soigneuses --------------------------------------------------------

  /** Tant que leur troupe se bat, elles la suivent ; le combat fini, elles reprennent leur place. */
  escorter(groupe) {
    const soigneuses = groupe.filter((u) => u.escorte);
    if (!soigneuses.length) return;
    const troupe = groupe.filter((u) => estSoldat(u));
    if (!troupe.length) {   // plus personne devant elles : elles ne continuent pas seules vers l'ennemi
      for (const s of soigneuses) { if (s.state === STATE.ATTACK_MOVE || s.state === STATE.MOVE) s.stop(); this.finir(s); }
      return;
    }
    const auCombat = troupe.some((u) => u.state === STATE.ATTACK);
    const enRoute = troupe.some((u) => u.state === STATE.MOVE || u.state === STATE.ATTACK_MOVE);
    for (const s of soigneuses) {
      if (auCombat) this.replacer(s, troupe, soigneuses);
      else if (s.state === STATE.ATTACK) continue;   // (elle soigne en chemin)
      else if (enRoute && s.place && this.tropEnAvant(s, troupe)) continue;
      else if (s.place && dist(s.x, s.y, s.place.x, s.place.y) > TILE * 1.2) this.allerA(s, s.place, true);
      else if (!enRoute && s.state === STATE.IDLE) this.finir(s);
    }
  }

  /** En marche vers un combat et devant sa troupe : elle la laisse passer, et se range derrière. */
  tropEnAvant(s, troupe) {
    const premier = Math.min(...troupe.map((u) => u.recul)), ancre = centre(troupe.filter((u) => u.recul === premier)), face = vers(ancre, s.place, TILE * 3);
    if (!face || !troupe.some((u) => u.state === STATE.ATTACK_MOVE)) return false;
    const avance = (s.x - ancre.x) * face.x + (s.y - ancre.y) * face.y;
    if (avance < -TILE) return false;
    const cote = (s.y - ancre.y) * face.x - (s.x - ancre.x) * face.y;
    this.allerA(s, { x: ancre.x - face.x * s.recul - face.y * cote, y: ancre.y - face.y * s.recul + face.x * cote }, false);
    return true;
  }

  finir(s) { s.escorte = false; s.place = null; s.groupe = ''; }

  /** Sa place pendant le combat : dans le dos de ceux qui se battent, du côté opposé à l'ennemi. */
  replacer(s, troupe = null, soigneuses = null) {
    troupe = troupe || this.world.units.filter((u) => u.groupe === s.groupe && !u.dead && !u.garrisonedIn && estSoldat(u));
    soigneuses = soigneuses || this.world.units.filter((u) => u.groupe === s.groupe && !u.dead && u.escorte);
    const combattants = troupe.filter((u) => u.state === STATE.ATTACK && u.target);
    if (!combattants.length || s.stance === 'standGround') return;
    const melee = combattants.filter((u) => rangDe(u) === 0), front = melee.length ? melee : combattants;
    const ancre = centre(front), face = vers(ancre, centre(front.map((u) => u.target)), TILE * 0.3) || vers(s, ancre) || { x: 1, y: 0 };
    const recul = (melee.length ? DERRIERE_LA_MELEE : DERRIERE_LES_TIREURS) * TILE;
    const d = (soigneuses.indexOf(s) - (soigneuses.length - 1) / 2) * TILE * ECART;
    const place = { x: ancre.x - face.x * recul - face.y * d, y: ancre.y - face.y * recul + face.x * d };
    s.guardPoint = place;   // (le poste d'où se compte ce qu'elle accepte de s'éloigner pour soigner)
    const blesse = this.blesseAPortee(s);
    if (s.state === STATE.ATTACK && s.target && !s.target.dead && s.target === blesse) return;   // elle soigne, sans bouger
    if (dist(s.x, s.y, place.x, place.y) > TILE * 1.4) {
      // Un blessé à portée passe avant sa place — sauf si l'ennemi est sur elle, ou la troupe déjà loin.
      if (blesse && dist(s.x, s.y, place.x, place.y) < TILE * 5 && !this.ennemiSur(s)) { s.attackEntity(blesse, true); return; }
      this.allerA(s, place, false);
    } else if (blesse) s.attackEntity(blesse, true);
    else if (s.state !== STATE.ATTACK) { s.state = STATE.IDLE; s.path = null; s.destination = null; }
  }

  blesseAPortee(s) { return s.stance === 'passive' ? null : this.world.findWoundedAllyNear(s, s.rangePx() + s.radius); }

  /** Un ennemi qui se bat au corps à corps, à moins de deux cases et demie d'elle. */
  ennemiSur(s) {
    let sur = false;
    this.world.grid.forEachNear(s.x, s.y, TILE * 2.5, (e) => {
      if (!sur && e.kind === 'unit' && !e.dead && !e.isAnimal && !e.garrisonedIn && e.def.attack > 0
        && !this.world.allies(e.playerIndex, s.playerIndex) && dist(e.x, e.y, s.x, s.y) < TILE * 2.5 && !this.world.pouvoirs.cachee(e, s.playerIndex)) sur = true;
    });
    return sur;
  }

  /** Elle va à sa place, sans quitter sa troupe (ce n'est pas un ordre nouveau : voir Unit.moveTo). */
  allerA(s, place, aggressive) {
    const enChemin = (s.state === STATE.MOVE || s.state === STATE.ATTACK_MOVE) && s.destination;
    if (enChemin && dist(s.destination.x, s.destination.y, place.x, place.y) < TILE * 1.2) return;
    const { map } = this.world;
    s.target = null; s.autoTarget = false; s.rallyAfterFight = null; s.groupSpeed = 0;
    s.destination = { x: clamp(place.x, TILE, map.pixelWidth - TILE), y: clamp(place.y, TILE, map.pixelHeight - TILE) };
    s.state = aggressive ? STATE.ATTACK_MOVE : STATE.MOVE;
    s.requestPathTo(s.destination.x, s.destination.y);
  }
}
