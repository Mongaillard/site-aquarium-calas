// ---------------------------------------------------------------------------
// Le pouvoir de chaque peuple : ce qui n'est qu'à lui.
//
//   Atlantes  — la Marée    : une jauge se remplit seule (plus vite avec des bateaux de pêche) ; pleine, l'eau
//                             monte où l'on touche : l'ennemi y patauge, les siens s'y soignent, les tours
//                             ennemies y tirent moins vite.
//   Solariens — le Zénith   : le soleil tourne ; toutes les deux minutes il est midi, et l'armée court et cogne.
//                             Rien à toucher — tout est dans le moment choisi. Après midi, elle fatigue.
//   Gorvaks   — le Pillage et la Rage : chaque ennemi abattu rapporte, leurs champs moins. Le combat emplit la
//                             jauge de rage (les pertes aussi) ; pleine, un cri, et tous chargent.
//   Astréens  — la Poussière d'étoiles : des puits de lumière hors du village, où puisent leurs ouvriers, et
//                             trois sorts : Pluie d'étoiles, Dôme, Portail.
//   Boréens   — le Grand Gel : une jauge se remplit seule ; pleine, le givre prend où l'on touche. L'eau y devient
//                             glace (js/glace.js) : tout le monde y marche, les navires y restent pris. Sur terre,
//                             l'ennemi y est cassant. Elle craque avant de fondre ; qui reste dessus est perdu.
//   Sans-Repos — la Levée   : une jauge se remplit seule ; pleine, des squelettes sortent de terre où l'on touche, pour une
//                             demi-minute, et les os qui traînent là se relèvent avec eux (js/ossements.js).
//   Kazéens   — le Vent des pétales : une jauge se remplit seule ; pleine, un tourbillon de pétales se lève où l'on touche.
//                             Un trait ennemi sur quatre s'y perd, les siens y courent, un de leurs coups de sabre sur deux
//                             y vaut un premier coup (World.premierCoup, js/game.js).
//   Océlans   — la Jungle   : une jauge se remplit seule ; pleine, fougères et lianes poussent où l'on touche. L'ennemi n'y voit
//                             plus leurs troupes, ne les vise plus, sauf un court moment après chacun de leurs coups (`cachee`).
//
// La même règle pour tous : un moment fort d'une demi-minute, toutes les deux à trois minutes ; l'adversaire le
// voit venir et peut y répondre. TOUT ce qui se règle est dans POUVOIRS, ci-dessous : outils/duels.mjs (armées
// égales) et outils/peuples.mjs (parties entières) mesurent ce qu'un chiffre changé fait à l'équilibre.
//
// Tout se passe dans le pas de simulation, sans tirage au sort : deux appareils qui appliquent les mêmes ordres
// (js/ordres.js, « pouvoir ») gardent le même monde. Ce module ne dessine rien : js/rendu-pouvoirs.js s'en charge.
// ---------------------------------------------------------------------------

import { TILE, UNIT_TYPES } from './config.js';
import { TERRAIN } from './map.js';
import { STATE } from './entities.js';
import { dist, dist2, clamp } from './utils.js';
import { carre, cos, hypot, sin } from './calcul.js';

/** Les réglages. Durées en secondes, distances en cases, forces en pour cent. */
export const POUVOIRS = {
  maree: {
    recharge: 180,          // de vide à pleine
    parBateau: 10, bateaux: 5,   // chaque bateau de pêche au travail : tant de plus par seconde, jusqu'à tant de bateaux
    montee: 2, duree: 30,   // l'eau monte (sans effet encore), puis tient
    rayon: 5.5,
    appui: 7,               // un des siens (soldat ou bâtiment) à cette distance du point touché
    pas: 55,                // l'allure de l'ennemi dans l'eau
    soin: 3.5, soinMax: 3,  // part de sa vie qu'un soldat y retrouve par seconde, en pour cent, et au plus tant de points
    tir: 50,                // la cadence des bâtiments ennemis pris dans l'eau
  },
  zenith: {
    periode: 120, midi: 30, fatigue: 20,   // midi occupe la fin de chaque période ; la fatigue suit
    pas: 120, force: 120, pasFatigue: 90,
  },
  rage: {
    parEnnemi: 5, parPerte: 5, parBatiment: 15,   // ce que chacun ajoute à la jauge, sur cent
    calme: 25, retombe: 1.5,                      // sans combat depuis tant de secondes, elle perd tant par seconde
    garde: 50,                                    // … pleine, elle attend tout ce temps avant de retomber
    duree: 20, souffle: 60,                       // le cri dure ; ensuite la jauge ne se remplit pas tout de suite
    pas: 122, force: 142,
    butinTroupe: 16, butinBatiment: 32,           // part du prix de l'abattu, moitié en vivres, moitié en or
    champs: 92,                                   // ce que rendent leurs fermes
  },
  etoiles: {
    reserve: 100,                                 // (vide au départ)
    debit: 0.22, parPuits: 3,   // poussière par seconde et par ouvrier, et ouvriers utiles à un puits
    pluie: { cout: 60, rayon: 2.8, delai: 1.5, vagues: 3, ecart: 0.8, part: 13, plafond: 11, batiments: 20 },   // part de la vie d'une troupe, en pour cent, et au plus tant de points
    dome: { cout: 45, rayon: 3.2, duree: 9 },
    portail: { cout: 90, ouverture: 5, duree: 12, places: 10, ecart: 10, appel: 8 },
  },
  gel: {
    recharge: 180,
    montee: 2, duree: 30,   // le givre gagne (sans effet encore), puis tient
    rayon: 6.5,
    appui: 7,               // comme la Marée
    cassant: 127,           // ce qu'encaisse un ennemi pris dans le givre — ou frappé par le Géant (`coupCassant`, js/config.js)
    craque: 6,              // la glace craque pendant les dernières secondes de sa durée
  },
  levee: {
    recharge: 180,          // (une partie gagnée sur deux entre ordinateurs, leurs nécromanciens compris ; à 220, 46 sur cent — outils/peuples.mjs)
    montee: 2, reste: 1.5,  // la terre s'ouvre (on la voit venir), puis se referme
    rayon: 4,
    appui: 7,               // comme la Marée
    // Les squelettes de passage : un pour tant de soldats du camp à moins de `appel` cases, dans ces bornes (leur durée : OSSEMENTS.passage, js/ossements.js).
    // (Un nombre fixe décidait seul des petites rencontres — cinq soldats en face, quatre renforts gratuits — et ne pesait rien dans une grande bataille.)
    part: 3, mini: 1, maxi: 12, appel: 9,
  },
  petales: {
    recharge: 180,
    montee: 1.5, duree: 20, // les pétales se lèvent (sans effet encore), puis le vent tient
    rayon: 5.5,
    appui: 7,               // comme la Marée
    pas: 125,               // l'allure des siens dans le vent
    perdus: 4,              // un trait ennemi sur tant s'y perd : compté, jamais tiré au sort
  },
  jungle: {
    recharge: 180,
    montee: 2, duree: 25,   // la jungle pousse (sans effet encore), puis tient
    rayon: 5.5,
    appui: 7,               // comme la Marée
    decouvre: 0.5,          // le temps où l'on voit une troupe qui vient de frapper : tout l'équilibre du pouvoir est là
    boit: 50,               // ce qui reste des soins d'une marée ennemie dans la jungle, en pour cent (et l'eau n'y ralentit plus les siens)
  },
};

/** Le pouvoir de chaque peuple. */
export const POUVOIR_DE = { atlante: 'maree', solarien: 'zenith', orque: 'rage', mage: 'etoiles', boreen: 'gel', mort: 'levee', samourai: 'petales', ocelan: 'jungle' };
/** Les gestes de chaque pouvoir : ce que porte l'ordre « pouvoir » (js/ordres.js). Le soleil, lui, tourne tout seul. */
export const GESTES = { maree: ['maree'], zenith: [], rage: ['rage'], etoiles: ['pluie', 'dome', 'portail'], gel: ['gel'], levee: ['levee'], petales: ['petales'], jungle: ['jungle'] };
/** Ce que ramassent les ouvriers des Astréens aux puits d'étoiles : une ressource à eux seuls. */
export const POUSSIERE = 'poussiere';

const estSoldat = (u) => u.kind === 'unit' && !u.dead && !u.isAnimal && !u.isVillager && !u.garrisonedIn && !u.def.peche;

/** Où en est le soleil à cette heure : { midi, fatigue, tour (0 à 1 : la course de l'ombre), avant (secondes jusqu'à midi) }. */
export function soleilA(temps) {
  const { periode, midi, fatigue } = POUVOIRS.zenith;
  const t = temps % periode, debut = periode - midi;
  return { midi: t >= debut, fatigue: temps >= periode && t < fatigue, tour: t / periode, avant: t >= debut ? 0 : debut - t, reste: t >= debut ? periode - t : 0 };
}

/** Les moments d'un Grand Gel : le givre gagne, il tient, il craque. (Le numéro est dans `zone.phase`, et la sauvegarde.) */
const PHASES_DU_GEL = ['montee', 'prise', 'craque'];
const phaseDuGel = (z) => (z.age < POUVOIRS.gel.montee ? 0 : z.age < z.vie - POUVOIRS.gel.craque ? 1 : 2);
/**
 * Où en est un Grand Gel (une zone de `world.pouvoirs.zones` dont le `genre` est 'gel'). C'est ce que lisent le rendu et
 * le son : { phase : 'montee' | 'prise' | 'craque', montee : 0 à 1, craquement : 0 à 1, reste : secondes avant la fonte }.
 * Ce qui est glace à cette heure, case par case, est dans `world.map.glace` (js/glace.js).
 */
export function etatDuGel(z) {
  const { montee, craque } = POUVOIRS.gel;
  return { phase: PHASES_DU_GEL[z.phase || 0], montee: clamp(z.age / montee, 0, 1), craquement: clamp((z.age - (z.vie - craque)) / craque, 0, 1), reste: Math.max(0, z.vie - z.age) };
}

export class Pouvoirs {
  /**
   * @param {boolean|boolean[]} choix les pouvoirs de la partie : `false`, personne n'en a ; une liste, un oui ou un
   *   non par place (c'est ainsi que le banc d'essai compare les peuples avec et sans).
   */
  constructor(world, choix = true) {
    this.world = world;
    this.zones = [];         // ce qui est posé sur la carte : marées, pluies, dômes, portails, gels
    this.puits = [];         // les puits d'étoiles
    this.prochaine = 1;      // le numéro de la prochaine zone
    this.camps = world.players.map((p, i) => {
      const oui = Array.isArray(choix) ? choix[i] !== false : choix !== false;
      const genre = oui ? POUVOIR_DE[p.civ] : null;
      if (!genre) return null;
      return { genre, jauge: 0, jusque: 0, combat: -999, poussiere: 0 };
    });
    this.actifs = this.camps.some(Boolean);
    this.voile = false;      // une jungle cache-t-elle quelqu'un quelque part ? (Ce que `cachee` regarde d'abord : elle est demandée sans cesse.)
    if (this.camps.some((c) => c && c.genre === 'etoiles')) this.creuserLesPuits();
    this.accorder();
  }

  /** Le camp `i` a-t-il son pouvoir dans cette partie ? */
  camp(i) { return this.camps[i] || null; }

  // --- Les puits d'étoiles ------------------------------------------------------

  /**
   * Les puits : pour chaque camp, deux à une douzaine de cases de son centre — hors du village, de part et d'autre
   * du chemin de l'adversaire —, et deux sur la ligne du milieu. La carte les reçoit une fois faite, sans tirage :
   * une partie sans Astréens garde la sienne à l'identique.
   */
  creuserLesPuits() {
    const { map, positions } = this.world, bases = map.startPositions;
    const cx = map.w / 2, cy = map.h / 2, vises = [];
    for (const b of bases) {
      const d = hypot(cx - b.tx, cy - b.ty) || 1, ux = (cx - b.tx) / d, uy = (cy - b.ty) / d;
      const loin = Math.min(12, d * 0.72);
      for (const cote of [1, -1]) vises.push({ x: b.tx + (ux * 0.62 - uy * cote * 0.78) * loin, y: b.ty + (uy * 0.62 + ux * cote * 0.78) * loin, base: b });
    }
    if (bases.length === 2) {
      const [a, b] = bases, axe = hypot(b.tx - a.tx, b.ty - a.ty) || 1;
      for (const cote of [1, -1]) vises.push({ x: cx - ((b.ty - a.ty) / axe) * map.w * 0.2 * cote, y: cy + ((b.tx - a.tx) / axe) * map.w * 0.2 * cote, base: a });
    }
    const libre = (x, y) => {
      if (!map.inBounds(x - 2, y - 2) || !map.inBounds(x + 2, y + 2)) return false;
      for (let j = y - 1; j <= y + 1; j++) for (let i = x - 1; i <= x + 1; i++) {
        const k = map.idx(i, j);
        if (map.blocked[k] || map.resources.has(k) || map.terrain[k] === TERRAIN.WATER) return false;
      }
      return !bases.some((b) => hypot(b.tx - x, b.ty - y) < 8) && !positions.some((p) => hypot(p.tx - x, p.ty - y) < 6)
        && !this.puits.some((p) => hypot(p.tx - x, p.ty - y) < 7);
    };
    for (const v of vises) {
      const vx = Math.round(v.x), vy = Math.round(v.y);
      let choix = null;
      for (let r = 0; r <= 9 && !choix; r++) {
        let pres = Infinity;
        for (let y = vy - r; y <= vy + r; y++) for (let x = vx - r; x <= vx + r; x++) {
          if (Math.max(Math.abs(x - vx), Math.abs(y - vy)) !== r || !libre(x, y)) continue;
          const d = carre(x - v.x) + carre(y - v.y);
          if (d < pres && map.floodReaches(v.base, { tx: x, ty: y })) { pres = d; choix = { tx: x, ty: y }; }
        }
      }
      if (!choix) continue;
      const { tx, ty } = choix;
      this.puits.push({ tx, ty, x: (tx + 0.5) * TILE, y: (ty + 0.5) * TILE, presents: {} });
      // (On marche dessus, on ne bâtit pas dessus — comme une carcasse ; et il ne se vide jamais.)
      map.resources.set(map.idx(tx, ty), { type: POUSSIERE, amount: 1, max: 1, tx, ty, variant: 0, passable: true, puits: true });
    }
  }

  /** Ce camp sait-il puiser aux puits d'étoiles ? */
  puise(i) { const c = this.camps[i]; return !!c && c.genre === 'etoiles'; }

  /** Un ouvrier au bord d'un puits, à ce pas. */
  puiser(ouvrier, tx, ty) {
    const p = this.puits.find((q) => q.tx === tx && q.ty === ty);
    if (p && this.puise(ouvrier.playerIndex)) p.presents[ouvrier.playerIndex] = (p.presents[ouvrier.playerIndex] || 0) + 1;
  }

  // --- Ce que les autres règles demandent ----------------------------------------

  /** L'allure d'une troupe, en part de la sienne : son peuple la pousse, l'eau d'en face la retient (sauf les squelettes, qui n'ont ni souffle ni chair à y perdre). */
  pas(u) {
    if (!this.actifs) return 1;
    const c = this.camps[u.playerIndex];
    let part = c && (!u.isVillager || c.genre === 'rage') ? c.pas / 100 : 1;
    if (this.zones.length && !u.def.naval && !u.def.os && this.dansLEau(u.x, u.y, u.playerIndex)) part *= POUVOIRS.maree.pas / 100;
    if (this.zones.length && !u.def.naval && !u.isAnimal && this.sousLesPetales(u)) part *= POUVOIRS.petales.pas / 100;
    return part;
  }

  /** Cet endroit est-il sous une marée ennemie de ce camp ? */
  dansLEau(x, y, camp, marge = 0) {
    for (const z of this.zones) {
      if (z.genre !== 'maree' || z.age < POUVOIRS.maree.montee || this.world.allies(z.camp, camp)) continue;
      if (dist2(x, y, z.x, z.y) <= carre(z.rayon + marge)) return !this.jungleEn(x, y, (c) => this.world.allies(c, camp));
    }
    return false;
  }

  /** Une jungle debout couvre-t-elle cet endroit, d'un camp qui répond à `aQui` ? Elle boit l'eau : une marée n'y ralentit plus les siens, et y soigne moins l'ennemi (`boit`). */
  jungleEn(x, y, aQui) {
    return !!this.voile && this.zones.some((z) => z.genre === 'jungle' && z.age >= POUVOIRS.jungle.montee && aQui(z.camp) && dist2(x, y, z.x, z.y) <= carre(z.rayon));
  }

  /** L'attente entre deux salves d'un bâtiment, en part de la sienne. */
  attenteDuTir(b) {
    return this.zones.length && this.dansLEau(b.x, b.y, b.playerIndex, b.radius) ? 100 / POUVOIRS.maree.tir : 1;
  }

  /** Cette troupe est-elle sous un dôme des siens ? Aucun trait ne l'y atteint. */
  sousUnDome(e) {
    if (!this.zones.length || e.kind !== 'unit') return false;
    return this.zones.some((z) => z.genre === 'dome' && this.world.allies(z.camp, e.playerIndex) && dist2(e.x, e.y, z.x, z.y) <= carre(z.rayon));
  }

  /** Le tourbillon de pétales des siens où se tient cette troupe, ou null. */
  sousLesPetales(e) {
    return this.zones.find((z) => z.genre === 'petales' && z.age >= POUVOIRS.petales.montee && this.world.allies(z.camp, e.playerIndex) && dist2(e.x, e.y, z.x, z.y) <= carre(z.rayon)) || null;
  }

  /**
   * Ce camp ignore-t-il où est cette troupe ? Dans la jungle des siens, elle est cachée à l'ennemi : il ne la voit plus, ne la vise plus, et qui la
   * visait la perd — sauf `decouvre` secondes après chacun de ses coups (`vueJusque`, World.performAttack). Un trait déjà parti l'atteint, et ce qui
   * frappe une zone aussi. Ni les bâtiments, ni les navires, ni les bêtes. (Lu par les règles, l'ordinateur, le doigt et le dessin.)
   */
  cachee(e, camp) {
    if (!this.voile || e.kind !== 'unit' || e.isAnimal || e.def.naval || e.vueJusque > this.world.time || this.world.allies(e.playerIndex, camp)) return false;
    return this.sousLesFeuilles(e);
  }

  /** Cette troupe se tient-elle dans la jungle des siens ? */
  sousLesFeuilles(e) {
    return this.zones.some((z) => z.genre === 'jungle' && z.age >= POUVOIRS.jungle.montee && this.world.allies(z.camp, e.playerIndex) && dist2(e.x, e.y, z.x, z.y) <= carre(z.rayon));
  }

  /** Ce trait, qui arrive sur elle, se perd-il dans les pétales ? Un sur `perdus`, compté par tourbillon — pas de hasard. Ni les boulets, ni le souffle d'un dragon. */
  emporte(e) {
    const z = this.zones.length && e.kind === 'unit' ? this.sousLesPetales(e) : null;
    if (!z) return false;
    z.traits = (z.traits || 0) + 1;
    return z.traits % POUVOIRS.petales.perdus === 0;
  }

  /**
   * Cette troupe est-elle cassante ? Prise dans le givre d'un camp ennemi, ou frappée il y a peu par un Géant de givre
   * (`cassantJusque`). Ni les bâtiments, ni les navires, ni les bêtes. (Lu aussi par le rendu.)
   */
  cassante(e) {
    if (e.kind !== 'unit' || e.isAnimal || e.def.naval) return false;
    if (e.cassantJusque > this.world.time) return true;
    return this.zones.some((z) => z.genre === 'gel' && z.phase > 0 && !this.world.allies(z.camp, e.playerIndex) && dist2(e.x, e.y, z.x, z.y) <= carre(z.rayon));
  }

  /** Ce qu'elle encaisse, en part d'un coup ordinaire. (Deux raisons d'être cassante ne s'ajoutent pas.) */
  fragilite(e) { return this.cassante(e) ? POUVOIRS.gel.cassant / 100 : 1; }

  /** Ce que rend un champ de ce camp, en part de l'ordinaire. */
  champs(i) { const c = this.camps[i]; return c && c.genre === 'rage' ? POUVOIRS.rage.champs / 100 : 1; }

  /** Deux camps se battent : la rage ne retombe pas. */
  coup(entity, source) {
    if (!source || source.isAnimal || entity.isAnimal || this.world.allies(source.playerIndex, entity.playerIndex)) return;
    for (const i of [entity.playerIndex, source.playerIndex]) { const c = this.camps[i]; if (c && c.genre === 'rage') c.combat = this.world.time; }
  }

  /** Quelqu'un est tombé : les Gorvaks prennent leur part et s'échauffent. (`tueur` : le joueur d'en face, ou null.) */
  chute(entity, tueur) {
    if (!this.actifs || entity.isAnimal || entity.def.rempart) return;
    const w = this.world, r = POUVOIRS.rage, batiment = entity.kind === 'building';
    const sien = this.camps[entity.playerIndex], autre = tueur ? this.camps[tueur.index] : null;
    if (sien && sien.genre === 'rage' && tueur && !batiment) this.echauffer(sien, r.parPerte);
    if (!autre || autre.genre !== 'rage' || (batiment && !entity.complete)) return;
    this.echauffer(autre, batiment ? r.parBatiment : r.parEnnemi);
    if (entity.jusque) return;   // (un squelette de passage n'a rien sur lui)
    let prix = 0;
    for (const k in entity.def.cost) prix += entity.def.cost[k];
    prix /= entity.def.paire || 1;
    const taux = ((batiment ? r.butinBatiment : r.butinTroupe) * (w.mode.pillage ?? 100)) / 100;
    const part = Math.max(1, Math.round((prix * taux) / 200));
    tueur.resources.food += part;
    tueur.resources.gold += part;
    if (tueur.index === w.humanIndex) w.effects.push({ kind: 'butin', x: entity.x, y: entity.y - 10, montant: 2 * part, life: 1.4, max: 1.4 });
  }

  /** (Pendant le cri et le temps de reprendre son souffle, la jauge ne se remplit pas.) */
  echauffer(c, points) {
    if (this.world.time < c.jusque + (c.jusque ? POUVOIRS.rage.souffle : 0)) return;
    c.jauge = Math.min(1, c.jauge + points / 100);
  }

  // --- Lancer un pouvoir ------------------------------------------------------------

  /** Ce que coûte un geste, en part de la jauge ou de la réserve. */
  cout(geste) { const s = POUVOIRS.etoiles[geste]; return s && s.cout ? s.cout : 0; }

  /** La jauge ou la réserve suffit-elle pour ce geste ? */
  pret(i, geste) {
    const c = this.camps[i];
    if (!c || !GESTES[c.genre].includes(geste)) return false;
    if (c.genre === 'etoiles') return c.poussiere >= this.cout(geste);
    return c.jauge >= 1 && !(c.genre === 'rage' && this.world.time < c.jusque);
  }

  /**
   * Ce camp peut-il lancer ce geste ici ? Rend null si oui, sinon la raison :
   *   'attente'  la jauge n'est pas pleine, ou la réserve ne suffit pas ;
   *   'lieu'     hors de la carte, ou un endroit que l'on n'a pas exploré ;
   *   'appui'    la Marée, le Grand Gel, la Levée, le Vent des pétales, la Jungle : aucun des siens à proximité ;
   *   'ennemi'   le Portail : trop près d'un bâtiment ennemi ;
   *   'sol'      le Portail, la Levée : on ne peut pas s'y tenir ;
   *   'proche'   le Portail : l'arrivée touche le départ ;
   *   'troupe'   le Portail : personne à faire passer près du départ.
   */
  obstacle(i, geste, x = 0, y = 0, x2 = null, y2 = null) {
    if (!this.pret(i, geste)) return 'attente';
    if (geste === 'rage') return null;
    const w = this.world, dedans = (px, py) => Number.isFinite(px) && Number.isFinite(py) && w.map.inBounds(Math.floor(px / TILE), Math.floor(py / TILE))
      && w.connait(i, Math.floor(px / TILE), Math.floor(py / TILE));
    if (!dedans(x, y)) return 'lieu';
    if (geste === 'levee' && !w.map.isOpenTile(Math.floor(x / TILE), Math.floor(y / TILE))) return 'sol';
    if (geste === 'maree' || geste === 'gel' || geste === 'levee' || geste === 'petales' || geste === 'jungle') return this.appuyee(i, x, y, POUVOIRS[geste].appui) ? null : 'appui';
    if (geste !== 'portail') return null;
    const depart = this.boucheEn(i, x, y);
    if (depart) return depart;
    if (!this.appeles(i, x, y).length) return 'troupe';
    if (x2 === null) return null;   // (le départ seul : la visée se fait en deux touchers)
    if (!dedans(x2, y2)) return 'lieu';
    return this.boucheEn(i, x2, y2) || (dist(x, y, x2, y2) < TILE * 6 ? 'proche' : null);
  }

  /** Une bouche de portail peut-elle s'ouvrir ici ? Rend null, ou ce qui l'en empêche. */
  boucheEn(i, x, y) {
    const w = this.world, tx = Math.floor(x / TILE), ty = Math.floor(y / TILE);
    if (!w.map.isOpenTile(tx, ty)) return 'sol';
    const loin = POUVOIRS.etoiles.portail.ecart * TILE;
    return w.buildings.some((b) => !b.dead && !w.allies(b.playerIndex, i) && b.edgeDistanceTo(x, y) < loin) ? 'ennemi' : null;
  }

  /** L'un de ses soldats, ou l'un de ses bâtiments, est-il assez près de ce point ? */
  appuyee(i, x, y, appui) {
    const loin = appui * TILE;
    return this.world.units.some((u) => u.playerIndex === i && estSoldat(u) && dist2(u.x, u.y, x, y) <= loin * loin)
      || this.world.buildings.some((b) => b.playerIndex === i && !b.dead && b.complete && b.edgeDistanceTo(x, y) <= loin);
  }

  /** Ceux que le portail appelle : ses soldats les plus proches du départ, à pied ou montés — pas les engins. */
  appeles(i, x, y) {
    const { appel, places } = POUVOIRS.etoiles.portail;
    return this.world.units.filter((u) => u.playerIndex === i && this.franchit(u) && dist2(u.x, u.y, x, y) <= carre(appel * TILE))
      .sort((a, b) => dist2(a.x, a.y, x, y) - dist2(b.x, b.y, x, y) || a.id - b.id).slice(0, places);
  }

  franchit(u) { return estSoldat(u) && !u.def.naval && u.def.class !== 'siege' && !u.passage; }

  /** Lance un geste, si rien ne s'y oppose. Rend vrai s'il est parti. */
  lancer(i, geste, x = 0, y = 0, x2 = null, y2 = null) {
    if (geste === 'portail' && (x2 === null || y2 === null)) return false;
    if (this.obstacle(i, geste, x, y, x2, y2)) return false;
    const w = this.world, c = this.camps[i], E = POUVOIRS.etoiles;
    if (geste === 'maree') {
      c.jauge = 0;
      this.poser({ genre: 'maree', camp: i, x, y, rayon: POUVOIRS.maree.rayon * TILE, vie: POUVOIRS.maree.montee + POUVOIRS.maree.duree });
    } else if (geste === 'gel') {
      c.jauge = 0;
      this.poser({ genre: 'gel', camp: i, x, y, rayon: POUVOIRS.gel.rayon * TILE, vie: POUVOIRS.gel.montee + POUVOIRS.gel.duree, phase: 0 });
    } else if (geste === 'levee') {
      const l = POUVOIRS.levee;
      c.jauge = 0;
      this.poser({ genre: 'levee', camp: i, x, y, rayon: l.rayon * TILE, vie: l.montee + l.reste, levee: false });
    } else if (geste === 'petales') {
      c.jauge = 0;
      this.poser({ genre: 'petales', camp: i, x, y, rayon: POUVOIRS.petales.rayon * TILE, vie: POUVOIRS.petales.montee + POUVOIRS.petales.duree, traits: 0 });
    } else if (geste === 'jungle') {
      c.jauge = 0;
      this.poser({ genre: 'jungle', camp: i, x, y, rayon: POUVOIRS.jungle.rayon * TILE, vie: POUVOIRS.jungle.montee + POUVOIRS.jungle.duree });
    } else if (geste === 'rage') {
      c.jauge = 0;
      c.jusque = w.time + POUVOIRS.rage.duree;
      this.accorder();
    } else {
      c.poussiere -= this.cout(geste);
      if (geste === 'pluie') this.poser({ genre: 'pluie', camp: i, x, y, rayon: E.pluie.rayon * TILE, vie: E.pluie.delai + (E.pluie.vagues - 1) * E.pluie.ecart + 0.6, tombees: 0 });
      else if (geste === 'dome') this.poser({ genre: 'dome', camp: i, x, y, rayon: E.dome.rayon * TILE, vie: E.dome.duree });
      else {
        const appeles = this.appeles(i, x, y);
        this.poser({ genre: 'portail', camp: i, x, y, x2, y2, rayon: TILE * 1.3, vie: E.portail.ouverture + E.portail.duree, passes: 0, appeles: appeles.map((u) => u.id) });
        for (const u of appeles) u.moveTo(x, y);
      }
    }
    w.pushEvent({ type: 'pouvoir', geste, player: i, x, y, x2, y2 });
    return true;
  }

  poser(z) { this.zones.push({ id: this.prochaine++, age: 0, ...z }); }

  // --- À chaque pas ----------------------------------------------------------------

  update(dt) {
    if (!this.actifs) return;
    this.remplir(dt);
    for (const z of this.zones) {
      z.age += dt;
      if (z.genre === 'maree') this.soigner(z, dt);
      else if (z.genre === 'pluie') this.pleuvoir(z);
      else if (z.genre === 'portail') this.ouvrir(z, dt);
      else if (z.genre === 'levee' && !z.levee && z.age >= POUVOIRS.levee.montee) this.lever(z);
    }
    const passees = this.zones.filter((z) => z.age >= z.vie);
    for (let i = this.zones.length - 1; i >= 0; i--) if (this.zones[i].age >= this.zones[i].vie) this.zones.splice(i, 1);
    this.geler(passees.filter((z) => z.genre === 'gel'));
    this.accorder(true);
  }

  /** Les jauges et la réserve. */
  remplir(dt) {
    const w = this.world, vite = w.bacASable ? 10 : 1;   // (au bac à sable, on essaie : tout se remplit dix fois plus vite)
    this.camps.forEach((c, i) => {
      if (!c || w.players[i].defeated) return;
      if (c.genre === 'maree') {
        const m = POUVOIRS.maree, etait = c.jauge;
        let bateaux = 0;
        for (const u of w.units) if (u.playerIndex === i && u.def.peche && !u.dead && (u.state === STATE.GATHER || u.state === STATE.RETURN)) bateaux++;
        c.jauge = Math.min(1, c.jauge + (dt * vite * (1 + (Math.min(bateaux, m.bateaux) * m.parBateau) / 100)) / m.recharge);
        if (etait < 1 && c.jauge >= 1) w.pushEvent({ type: 'pouvoirPret', geste: 'maree', player: i });
      } else if (c.genre === 'gel' || c.genre === 'levee' || c.genre === 'petales' || c.genre === 'jungle') {
        const etait = c.jauge;
        c.jauge = Math.min(1, c.jauge + (dt * vite) / POUVOIRS[c.genre].recharge);
        if (etait < 1 && c.jauge >= 1) w.pushEvent({ type: 'pouvoirPret', geste: c.genre, player: i });
      } else if (c.genre === 'rage') {
        if (vite > 1) c.jauge = w.time < c.jusque ? 0 : Math.min(1, c.jauge + (dt * vite) / 100);
        else if (c.jauge > 0 && w.time - c.combat > (c.jauge >= 1 ? POUVOIRS.rage.garde : POUVOIRS.rage.calme)) c.jauge = Math.max(0, c.jauge - (POUVOIRS.rage.retombe * dt) / 100);
        if (c.jauge >= 1 && !c.dite) w.pushEvent({ type: 'pouvoirPret', geste: 'rage', player: i });
        c.dite = c.jauge >= 1;
      } else if (c.genre === 'etoiles') {
        const E = POUVOIRS.etoiles, etait = c.poussiere;
        let debit = 0;
        for (const p of this.puits) debit += Math.min(E.parPuits, p.presents[i] || 0) * E.debit;
        if (vite > 1) debit += 3;
        c.poussiere = Math.min(E.reserve, c.poussiere + debit * dt);
        if (etait < E.pluie.cout && c.poussiere >= E.pluie.cout) w.pushEvent({ type: 'pouvoirPret', geste: 'pluie', player: i });
      }
    });
    for (const p of this.puits) p.presents = {};
  }

  /** Le pas et la force de chaque armée à cette heure (lus par Unit.speedPx et computeDamage). */
  accorder(dire = false) {
    const w = this.world, Z = POUVOIRS.zenith, R = POUVOIRS.rage;
    this.voile = this.zones.some((z) => z.genre === 'jungle' && z.age >= POUVOIRS.jungle.montee);
    this.camps.forEach((c, i) => {
      if (!c) return;
      let pas = 100, force = 100;
      if (c.genre === 'zenith') {
        const s = soleilA(w.time);
        if (s.midi) { pas = Z.pas; force = Z.force; } else if (s.fatigue) pas = Z.pasFatigue;
        if (dire && s.midi !== !!c.midi) w.pushEvent({ type: s.midi ? 'midi' : 'midiPasse', player: i });
        c.midi = s.midi;
      } else if (c.genre === 'rage' && w.time < c.jusque) { pas = R.pas; force = R.force; }
      c.pas = pas;
      w.players[i].force = force;
    });
  }

  /**
   * Les gels passent d'un moment à l'autre, et la glace suit (js/glace.js). Le jeu le dit : `gelPris` (le givre tient),
   * puis, là où il y a de l'eau, `glaceCraque` et `glaceFond` (`noyes` : les troupes perdues, par camp).
   */
  geler(finis) {
    const w = this.world, changes = [];
    for (const z of this.zones) if (z.genre === 'gel' && phaseDuGel(z) !== z.phase) { z.phase = phaseDuGel(z); changes.push(z); }
    if (changes.length || finis.length) {
      const surLEau = finis.map((z) => w.glace.couvre(z)), noyes = w.glace.changer();
      for (const z of changes) if (z.phase === 1 || w.glace.couvre(z)) w.pushEvent({ type: z.phase === 1 ? 'gelPris' : 'glaceCraque', player: z.camp, x: z.x, y: z.y });
      finis.forEach((z, k) => { if (surLEau[k]) w.pushEvent({ type: 'glaceFond', player: z.camp, x: z.x, y: z.y, noyes }); });
    }
    w.glace.evacuer();
  }

  /** L'eau rend des points de vie aux soldats de son camp. */
  soigner(z, dt) {
    const w = this.world, m = POUVOIRS.maree;
    if (z.age < m.montee) return;
    w.grid.forEachNear(z.x, z.y, z.rayon, (u) => {
      if (!estSoldat(u) || u.hp >= u.maxHp || !w.allies(u.playerIndex, z.camp) || dist2(u.x, u.y, z.x, z.y) > carre(z.rayon)) return;
      const boit = this.jungleEn(u.x, u.y, (c) => !w.allies(c, z.camp)) ? POUVOIRS.jungle.boit / 100 : 1;   // (la jungle d'en face en prend sa part)
      u.hp = Math.min(u.maxHp, u.hp + Math.min(m.soinMax, (u.maxHp * m.soin) / 100) * boit * dt);
    });
  }

  /** Combien de squelettes la Levée fait sortir ici : à la mesure de la troupe qui se tient autour (ceux d'une Levée d'avant ne comptent pas). */
  appeleParLaLevee(i, x, y) {
    const l = POUVOIRS.levee, loin = carre(l.appel * TILE);
    const siens = this.world.units.filter((u) => u.playerIndex === i && !u.jusque && estSoldat(u) && dist2(u.x, u.y, x, y) <= loin).length;
    return Math.max(l.mini, Math.min(l.maxi, Math.round(siens / l.part)));
  }

  /** La terre s'ouvre : les os qui sont là se relèvent pour de bon, et des squelettes de passage sortent autour. */
  lever(z) {
    const w = this.world;
    z.levee = true;
    for (const o of w.ossements.tas.filter((t) => t.camp === z.camp && dist2(t.x, t.y, z.x, z.y) <= carre(z.rayon))) w.ossements.relever(o);
    w.ossements.sortir(z.camp, z.x, z.y, this.appeleParLaLevee(z.camp, z.x, z.y));
    w.pushEvent({ type: 'levee', player: z.camp, x: z.x, y: z.y });
  }

  /** Les étoiles tombent en plusieurs vagues : qui sort du cercle à temps n'est pas touché. */
  pleuvoir(z) {
    const w = this.world, p = POUVOIRS.etoiles.pluie;
    if (z.tombees >= p.vagues || z.age < p.delai + z.tombees * p.ecart) return;
    z.tombees++;
    const touches = [], source = { playerIndex: z.camp, x: z.x, y: z.y, dead: true, isAnimal: false, kind: 'sort', def: {} };
    w.grid.forEachNear(z.x, z.y, z.rayon + TILE * 2, (e) => {
      if (e.dead || e.garrisonedIn || e.isAnimal || w.allies(e.playerIndex, z.camp)) return;
      if (e.edgeDistanceTo(z.x, z.y) <= z.rayon) touches.push(e);
    });
    touches.sort((a, b) => a.id - b.id);
    for (const e of touches) e.takeDamage(e.kind === 'building' ? p.batiments : Math.min(p.plafond, (e.maxHp * p.part) / 100), source);
    w.pushEvent({ type: 'etoiles', player: z.camp, x: z.x, y: z.y });
  }

  /** Le portail : on l'attend, puis les appelés s'y engagent, et d'autres s'il reste des places. */
  ouvrir(z, dt) {
    const w = this.world, p = POUVOIRS.etoiles.portail;
    if (z.age < p.ouverture) return;
    if (z.age - dt < p.ouverture) {
      w.pushEvent({ type: 'portail', player: z.camp, x: z.x, y: z.y, x2: z.x2, y2: z.y2 });
      for (const id of z.appeles) {
        const u = w.byId.get(id);
        // (Un ordre donné depuis l'emporte : on n'appelle que ceux qui attendent, ou qui y viennent encore.)
        if (u && !u.dead && u.playerIndex === z.camp && (u.state === STATE.IDLE || (u.destination && dist(u.destination.x, u.destination.y, z.x, z.y) < TILE * 1.5))) u.moveTo(z.x, z.y);
      }
    }
    const devant = [];
    w.grid.forEachNear(z.x, z.y, z.rayon, (u) => { if (u.playerIndex === z.camp && this.franchit(u) && dist2(u.x, u.y, z.x, z.y) <= carre(z.rayon)) devant.push(u); });
    devant.sort((a, b) => a.id - b.id);
    for (const u of devant) {
      if (z.passes >= p.places) break;
      const angle = z.passes * 2.4, r = TILE * (0.6 + 0.28 * z.passes);
      const vise = { tx: Math.floor((z.x2 + cos(angle) * r) / TILE), ty: Math.floor((z.y2 + sin(angle) * r) / TILE) };
      const pied = w.map.findOpenTile(vise.tx, vise.ty, 4) || { tx: Math.floor(z.x2 / TILE), ty: Math.floor(z.y2 / TILE) };
      u.stop();
      u.x = u.px = (pied.tx + 0.5) * TILE; u.y = u.py = (pied.ty + 0.5) * TILE;
      u.guardPoint = { x: u.x, y: u.y };
      z.passes++;
      w.effects.push({ kind: 'passage', x: u.x, y: u.y, life: 0.6, max: 0.6 });
    }
    if (z.passes >= p.places) z.vie = Math.min(z.vie, z.age + 0.8);   // (complet : il se referme)
  }

  // --- La sauvegarde ----------------------------------------------------------------

  etat() {
    return {
      camps: this.camps.map((c) => (c ? { jauge: c.jauge, jusque: c.jusque, combat: c.combat, poussiere: c.poussiere } : null)),
      zones: this.zones.map((z) => structuredClone(z)),
      prochaine: this.prochaine,
    };
  }

  reprendre(e) {
    if (!e || !Array.isArray(e.camps)) return;
    const nombre = (v, max, defaut) => (Number.isFinite(v) ? clamp(v, -1e6, max) : defaut);
    this.camps.forEach((c, i) => {
      const s = e.camps[i];
      if (!c || !s) return;
      c.jauge = Math.max(0, nombre(s.jauge, 1, 0)); c.jusque = nombre(s.jusque, 1e6, 0); c.combat = nombre(s.combat, 1e6, -999);
      c.poussiere = Math.max(0, nombre(s.poussiere, POUVOIRS.etoiles.reserve, 0));
      c.dite = c.jauge >= 1;
    });
    this.zones = Array.isArray(e.zones) ? e.zones.map((z) => structuredClone(z)) : [];
    this.prochaine = Number.isInteger(e.prochaine) ? e.prochaine : 1;
    this.accorder();
  }
}

/** Les types de troupes qui tirent de loin (l'ordinateur s'en sert pour juger d'un dôme). */
export const TIRE_DE_LOIN = new Set(Object.values(UNIT_TYPES).filter((d) => d.projectile).map((d) => d.id));
