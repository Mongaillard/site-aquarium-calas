// ---------------------------------------------------------------------------
// L'empreinte d'une partie : tout l'état du monde résumé en un nombre.
//
// En ligne, chaque appareil refait la partie de son côté (js/en-ligne.js). Ils
// comparent leurs empreintes toutes les quelques secondes : si l'une diffère,
// ils ne jouent plus la même partie, et le jeu le dit au lieu de continuer à
// faire semblant.
//
// On n'y met que ce qui fait avancer le monde — pas ce qui n'appartient qu'à
// un appareil : la sélection, les avis, les effets, le brouillard qu'on
// regarde, qui a « gagné » vu d'ici. Et chaque nombre y compte jusqu'à son
// dernier chiffre : une différence se voit dès qu'elle naît, bien avant de se
// voir à l'écran.
//
// `empreinteDuJeu` répond à une autre question, au moment de se rejoindre :
// ces deux appareils ont-ils les mêmes règles ? Elle réunit les chiffres du
// jeu et une courte partie témoin, jouée sur place — qui attrape aussi bien
// une règle changée dans le code qu'un moteur qui calculerait autrement.
// ---------------------------------------------------------------------------

import { World } from './game.js';
import { UNIT_TYPES, BUILDING_TYPES, TECHS, AGES, STANCES, GAME_MODES, DIFFICULTIES, MAP_SIZES, RELIEFS, CIVILISATIONS } from './config.js';
import { POUVOIRS } from './pouvoirs.js';

/** Le rang des noms de types, le même partout : l'ordre des tables. */
const RANGS = new Map([...Object.keys(UNIT_TYPES), ...Object.keys(BUILDING_TYPES), ...Object.keys(TECHS), 'food', 'wood', 'gold'].map((nom, i) => [nom, i + 1]));

const reel = new Float64Array(1), mots = new Uint32Array(reel.buffer);

/** Un résumé qui se nourrit nombre après nombre (mélange de MurmurHash3, en entiers). */
class Resume {
  constructor() { this.h = 0x811c9dc5 | 0; }
  entier(n) {
    let k = Math.imul(n | 0, 0xcc9e2d51); k = (k << 15) | (k >>> 17); k = Math.imul(k, 0x1b873593);
    let h = this.h ^ k; h = (h << 13) | (h >>> 19);
    this.h = (Math.imul(h, 5) + 0xe6546b64) | 0;
  }
  /** Un nombre, jusqu'à son dernier chiffre. (−0 et 0 sont le même ; un nombre absent en est un autre.) */
  nombre(v) {
    if (typeof v !== 'number') { this.entier(v === true ? 3 : v === false ? 5 : 7); return; }
    if ((v | 0) === v) { this.entier(v); return; }
    reel[0] = v; this.entier(mots[0]); this.entier(mots[1]);
  }
  nom(s) {
    const rang = RANGS.get(s);
    if (rang) { this.entier(rang); return; }
    if (typeof s !== 'string') { this.entier(11); return; }
    for (let i = 0; i < s.length; i++) this.entier(s.charCodeAt(i));
    this.entier(-s.length - 1);
  }
  /** Un petit objet, champ par champ, dans l'ordre de ses noms. `textes` : les chaînes comptent-elles aussi ? */
  objet(o, textes = true) {
    if (typeof o === 'number' || typeof o === 'boolean' || o === null || o === undefined) { this.nombre(o); return; }
    if (typeof o === 'string') { if (textes) this.nom(o); return; }
    if (typeof o === 'function') return;
    if (Array.isArray(o)) { this.entier(o.length); for (const v of o) this.objet(v, textes); return; }
    if (o instanceof Set || o instanceof Map) { this.objet([...o], textes); return; }
    for (const cle of Object.keys(o).sort()) { this.nom(cle); this.objet(o[cle], textes); }
  }
  fin() {
    let h = this.h;
    h ^= h >>> 16; h = Math.imul(h, 0x85ebca6b); h ^= h >>> 13; h = Math.imul(h, 0xc2b2ae35); h ^= h >>> 16;
    return h >>> 0;
  }
}

const PARTIES = {
  hasard(r, w) {
    r.nombre(w.time); r.entier(w.rng.s); r.entier(w.nextId); r.entier(w.pathQueue.length); r.nombre(w.accessResetTimer);
    for (const u of w.pathQueue) r.entier(u.id);
    for (const ia of w.ais) { r.entier(ia.index); r.entier(ia.rng.s); r.nombre(ia.timer); r.nombre(ia.attackTimer); r.nombre(ia.armyTarget); r.entier(ia.waveCount); }
    r.entier(w.gameOver ? w.gameOver.winner + 2 : 0);
  },
  camps(r, w) {
    for (const p of w.players) {
      r.nombre(p.resources.food); r.nombre(p.resources.wood); r.nombre(p.resources.gold);
      r.entier(p.age); r.nombre(p.ageProgress ? p.ageProgress.timeLeft : -1); r.entier(p.pop); r.entier(p.popCap); r.entier(p.techs.size);
      r.nombre(p.defeated); r.nombre(p.autoWorkers); r.nombre(!!p.isAI); r.objet(p.mods); r.objet(p.stats); r.objet(p.parts || null);
    }
    for (const p of w.positions) { r.entier(p.camp); r.entier(p.preneur); r.entier(p.prise); }
    r.entier(w.pasDePoints);
    if (w.pouvoirs.actifs) r.objet(w.pouvoirs.etat());
    if (w.ossements.prochain > 1) r.objet(w.ossements.etat());
  },
  troupes(r, w) {
    for (const u of w.units) {
      r.entier(u.id); r.nom(u.type); r.entier(u.playerIndex); r.nombre(u.dead); r.nombre(u.x); r.nombre(u.y); r.nombre(u.hp); r.nombre(u.facing);
      r.nom(u.state); r.nom(u.stance); r.entier(u.target ? u.target.id : 0); r.nombre(u.attackCooldown); r.nombre(u.carry ? u.carry.amount : 0);
      r.entier(u.garrisonedIn ? u.garrisonedIn.id : 0); r.entier(u.path ? u.path.length : -1); r.entier(u.pathIndex); r.nombre(u.destination ? u.destination.x : -1);
      r.nom(u.groupe || null); r.entier(u.garrison ? u.garrison.length : 0);
    }
    for (const p of w.projectiles) { r.nombre(p.x); r.nombre(p.y); r.nombre(p.travel); }
  },
  batiments(r, w) {
    for (const b of w.buildings) {
      r.entier(b.id); r.nom(b.type); r.entier(b.playerIndex); r.entier(b.tx); r.entier(b.ty); r.nombre(b.dead); r.nombre(b.complete); r.nombre(b.hp);
      r.nombre(b.buildProgress); r.nombre(b.productionTime); r.nombre(b.foodLeft); r.entier(b.queue.length); r.nombre(b.rally ? b.rally.x : -1); r.entier(b.rallyEntity ? b.rallyEntity.id : 0);
      r.entier(b.garrison.length); r.nombre(!!b.verrouille);
    }
  },
  carte(r, w) {
    r.entier(w.map.resources.size); r.entier(w.map.removed.size);
    for (const [i, res] of w.map.resources) { r.entier(i); r.nombre(res.amount); }
    for (const [i, banc] of w.map.mer.resources) { r.entier(i); r.nombre(banc.amount); }
    if (w.brouillards) w.brouillards.forEach((f, equipe) => { let n = 0; for (let i = 0; i < f.explored.length; i++) n = (Math.imul(n, 31) + f.explored[i]) | 0; r.entier(equipe); r.entier(n); });
  },
};

/** L'empreinte du monde, à prendre entre deux pas : un entier de 32 bits. */
export function empreinte(world) {
  const r = new Resume();
  for (const nom in PARTIES) PARTIES[nom](r, world);
  return r.fin();
}

/** La même, partie par partie : ce que l'on joint au journal quand deux appareils ne sont plus d'accord, pour savoir où chercher. */
export function empreinteDetaillee(world) {
  const detail = {};
  for (const nom in PARTIES) { const r = new Resume(); PARTIES[nom](r, world); detail[nom] = r.fin(); }
  return detail;
}

let duJeu = 0;

/**
 * L'empreinte des règles de ce jeu, sur cet appareil. Les textes n'y comptent pas : deux joueurs de langues différentes jouent
 * ensemble. (Quelques dixièmes de seconde la première fois : une demi-minute de jeu, à quatre ordinateurs, est jouée pour de bon.)
 */
export function empreinteDuJeu() {
  if (duJeu) return duJeu;
  const r = new Resume();
  for (const table of [UNIT_TYPES, BUILDING_TYPES, TECHS, AGES, STANCES, GAME_MODES, DIFFICULTIES, MAP_SIZES, RELIEFS, CIVILISATIONS, POUVOIRS]) r.objet(table, false);
  const w = new World({ seed: 20261008, mode: 'deux', mapSize: 'small', enLigne: true, places: ['ordinateur', 'ordinateur', 'ordinateur', 'ordinateur'], civs: ['atlante', 'mage', 'boreen', 'mort'] });
  for (let i = 0; i < 600; i++) { w.update(1 / 20); w.events.length = 0; }
  r.entier(empreinte(w));
  return (duJeu = r.fin() || 1);
}
