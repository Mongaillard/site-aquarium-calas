// ---------------------------------------------------------------------------
// Les petites scènes des missions d'histoire : des personnages du jeu, sur la
// carte de la partie, qui marchent, se parlent, se battent et tombent.
//
// Une scène ne touche à RIEN de la partie. Le monde est arrêté pendant qu'elle
// joue (js/main.js) ; ses acteurs sont de vraies troupes, mais d'un monde à
// part, et ils ne sont montrés à la place des autres que le temps de dessiner
// une image (`montrer`). Ni le hasard, ni les numéros, ni l'horloge de la
// partie n'avancent : avec ou sans scènes, la même partie.
//
// Une scène est écrite ainsi (js/histoire-scenes.js) :
//   acteurs : `{ cle: [x, y] }` pour quelqu'un qui a un nom (PERSONNAGES), ou
//             `{ cle: ['militia', 'orque', x, y] }` pour un anonyme — x et y en cases,
//             depuis le milieu de la scène, x vers l'est, y vers le sud ;
//   plans   : les uns après les autres ; dans un plan, tout se passe à la fois :
//     { qui, dit }                    une réplique (on touche pour passer à la suite) ;
//     { va: { cle: [x, y] }, vite }   ils marchent ; sans réplique, on les attend ;
//     { regarde: { cle: cle2 } }      ils se tournent ;
//     { frappe: { cle: cle2 } }       ils se battent, le temps du plan (`pause`) ;
//     { tombe: [cles] }, { parait: [cles] }, { disparait: [cles] } ;
//     { camera: { sur, zoom } }       où l'on regarde ;
//     { feu: 'allume' | 'eteint' }    le foyer sacré de la scène ;
//     { pause: secondes }             le temps que dure un plan sans réplique.
// ---------------------------------------------------------------------------

import { TILE, troupeDe, PLAYER_COLORS } from './config.js';
import { Unit, STATE, Projectile } from './entities.js';
import { TAILLE_D_UN_HEROS } from './scenarios.js';
import { PERSONNAGES } from './histoire-scenes.js';

const TOUR = Math.PI * 2;
/** À quelle distance du milieu de la scène le brouillard se lève, en cases. */
const LEVEE = 15;
/** Les pas d'un acteur : un peu plus vifs que dans la partie, une scène n'attend pas. */
const ENTRAIN = 1.25;
/** Combien de temps reste une réplique que personne ne touche : un fond, et tant par signe. */
const LIRE = { fond: 2.4, signe: 0.062 };
/** Les lettres paraissent à cette vitesse, par seconde. */
export const FRAPPE = 48;
/** La caméra s'approche plus que dans la partie : ce sont des visages que l'on regarde. */
const DE_PRES = 3.1;
const lisse = (dt, t) => 1 - Math.exp(-dt / t);

/**
 * La case la plus dégagée pour jouer une scène, à quelques pas d'ici. Ce qui se dresse juste devant (au sud) cacherait
 * les acteurs : cela compte plus que ce qui est derrière eux. Et loin du bord, surtout en bas : on y verrait le vide.
 */
export function placeDeLaScene(map, tx, ty, autour = 7) {
  let mieux = null;
  for (let y = Math.max(4, ty - autour); y <= Math.min(map.h - 5, ty + autour); y++) {
    for (let x = Math.max(4, tx - autour); x <= Math.min(map.w - 5, tx + autour); x++) {
      if (map.isBlocked(x, y)) continue;
      let gene = 0;
      for (let oy = -2; oy <= 5; oy++) {
        for (let ox = -4; ox <= 4; ox++) {
          if (!map.isBlocked(x + ox, y + oy)) continue;
          gene += (Math.abs(ox) <= 3 && oy >= -1 && oy <= 2 ? 3 : 1) * (oy > 0 ? 1.4 : 1);
        }
      }
      const bord = Math.max(0, 9 - (map.h - 1 - y)) * 4 + Math.max(0, 6 - y) * 2 + Math.max(0, 6 - Math.min(x, map.w - 1 - x)) * 2;
      const note = -gene - bord - Math.hypot(x - tx, y - ty) * 1.2;
      if (!mieux || note > mieux.note) mieux = { tx: x, ty: y, note };
    }
  }
  return mieux || { tx, ty };
}

export class Scene {
  /**
   * `monde` : la partie, arrêtée. `script` : la scène. `ou` : la case où elle se joue.
   * `camps` : `{ ami, ennemi }`, les deux places de la partie — leurs couleurs habillent les acteurs.
   */
  constructor(monde, script, { ou, camera = null, foyer = null, fini = () => {}, bruit = () => {} }) {
    this.vrai = monde;
    this.script = script;
    this.fini = fini;
    this.bruit = bruit;            // les sons des coups : ceux de la partie
    this.camera = camera;
    this.foyer = foyer;            // `{ x, y, allume }` : le feu sacré tout proche, s'il y en a un
    this.temps = 0;
    this.rang = -1;
    this.dansLePlan = 0;
    this.finie = false;
    this.x = ou.tx * TILE + TILE / 2; this.y = ou.ty * TILE + TILE / 2;
    this.acteurs = new Map();
    this.traits = [];
    this.effets = [];
    // Le monde des acteurs : il voit tout de la partie, et n'y écrit rien.
    const ami = monde.players[monde.humanIndex], face = monde.scenario ? monde.scenario.ennemi : 1 - monde.humanIndex;
    this.camps = [monde.humanIndex, face];
    this.monde = Object.create(monde, {
      nextId: { value: 9e8, writable: true }, rng: { value: { next: () => Math.random() } },
      defTroupe: { value: (type) => troupeDe(type, this.civEnCours) },
    });
    this.brouillard = this.lever(monde);
    for (const [cle, a] of Object.entries(script.acteurs)) this.engager(cle, a, ami.civ);
    this.visee = { x: this.x, y: this.y, zoom: 1 };
  }

  /** Le brouillard de la scène : celui du joueur, levé autour d'elle. */
  lever(monde) {
    const { w, h } = monde.map, explored = Uint8Array.from(monde.fog.explored), visible = Uint8Array.from(monde.fog.visible);
    const cx = this.x / TILE, cy = this.y / TILE;
    for (let y = Math.max(0, Math.floor(cy - LEVEE)); y <= Math.min(h - 1, cy + LEVEE); y++) {
      for (let x = Math.max(0, Math.floor(cx - LEVEE)); x <= Math.min(w - 1, cx + LEVEE); x++) if (Math.hypot(x - cx, y - cy) <= LEVEE) explored[y * w + x] = visible[y * w + x] = 1;
    }
    return { ...monde.fog, explored, visible, dirty: true };
  }

  engager(cle, a, civDuJoueur) {
    const connu = PERSONNAGES[cle], type = connu ? connu.type : a[0], civ = connu ? connu.civ : a[1];
    const [x, y, camp = connu && connu.camp] = connu ? a : a.slice(2);
    const sien = camp === undefined ? civ === civDuJoueur : !camp;
    const p = this.libre(x, y), numero = this.camps[sien ? 0 : 1];
    this.civEnCours = civ;
    const u = new Unit(this.monde, numero, type, p.x, p.y);
    const joueur = Object.create(this.vrai.players[numero], { civ: { value: civ }, color: { value: PLAYER_COLORS[this.vrai.bordDe(numero) === 0 ? 0 : 1] } });
    Object.defineProperty(u, 'player', { value: joueur });
    if (connu) u.taille = connu.taille || TAILLE_D_UN_HEROS;
    u.acteur = cle;
    u.facing = Math.atan2(this.y - p.y, this.x - p.x);
    this.acteurs.set(cle, { u, cap: u.facing, but: null, cible: null, la: !(this.script.absents || []).includes(cle) });
  }

  /** Un point de la scène, écarté de ce qui gêne (un arbre, un mur). */
  libre(x, y) {
    const map = this.vrai.map, px = this.x + x * TILE, py = this.y + y * TILE, tx = Math.floor(px / TILE), ty = Math.floor(py / TILE);
    // (Un arbre juste devant — au sud — le cacherait : deux cases de vue, ou l'on se décale.)
    const clair = (cx, cy) => !map.isBlocked(cx, cy) && !map.isBlocked(cx, cy + 1) && !map.isBlocked(cx, cy + 2);
    if (clair(tx, ty)) return { x: px, y: py };
    let mieux = null;
    for (let oy = -3; oy <= 3; oy++) {
      for (let ox = -3; ox <= 3; ox++) {
        const d = Math.hypot(ox, oy);
        if (clair(tx + ox, ty + oy) && (!mieux || d < mieux.d)) mieux = { d, x: px + ox * TILE, y: py + oy * TILE };
      }
    }
    if (mieux) return { x: mieux.x, y: mieux.y };
    const c = map.findFreeTile(tx, ty, 4);
    return c ? { x: c.tx * TILE + TILE / 2, y: c.ty * TILE + TILE / 2 } : { x: px, y: py };
  }

  /** Ceux qui jouent, tels qu'ils sont : `[type, civ]`, pour préparer leurs images. */
  troupes() { return [...this.acteurs.values()].map(({ u }) => [u.type, u.player.civ]); }

  get plan() { return this.script.plans[this.rang] || null; }
  /** La réplique en cours : qui parle, ce qui est dit, et combien de lettres sont déjà là. */
  get replique() {
    const p = this.plan;
    if (!p || !p.dit) return null;
    const qui = PERSONNAGES[p.qui] || null, a = this.acteurs.get(p.qui);
    return { cle: p.qui, nom: p.nom || (qui && qui.nom) || '', type: a ? a.u.type : qui && qui.type, civ: a ? a.u.player.civ : qui && qui.civ, texte: p.dit, lettres: Math.floor(this.dansLePlan * FRAPPE), rang: this.rang };
  }

  // --- Le déroulé -----------------------------------------------------------------

  /** Le doigt : la réplique s'écrit d'un coup, puis l'on passe à la suite. */
  toucher() {
    const r = this.replique;
    if (r && r.lettres < r.texte.length) { this.dansLePlan = r.texte.length / FRAPPE; return; }
    if (this.plan && !r && this.dansLePlan < 0.4) return;
    this.suivant();
  }

  /** On arrête là : tout le monde salue. */
  passer() { if (!this.finie) { this.finie = true; this.fini(); } }

  suivant() {
    for (const a of this.acteurs.values()) { if (a.cible) { a.cible = null; a.u.state = STATE.IDLE; a.u.target = null; a.u.attackCooldown = 0; } }
    this.rang++; this.dansLePlan = 0;
    const p = this.plan;
    if (!p) { this.passer(); return; }
    for (const cle of p.parait || []) this.acteurs.get(cle).la = true;
    for (const cle of p.disparait || []) this.acteurs.get(cle).la = false;
    for (const [cle, ou] of Object.entries(p.va || {})) {
      const a = this.acteurs.get(cle);
      a.la = true; a.but = this.libre(ou[0], ou[1]); a.vite = p.vite || 1;
    }
    for (const [cle, qui] of Object.entries(p.regarde || {})) this.tourner(cle, qui);
    for (const [cle, qui] of Object.entries(p.frappe || {})) {
      const a = this.acteurs.get(cle), b = this.acteurs.get(qui);
      if (!a || !b) continue;
      a.cible = b; a.but = null;
      a.u.attackCooldown = 0.01 + Math.random() * 0.35;
    }
    for (const cle of p.tombe || []) this.tomber(this.acteurs.get(cle));
    if (p.feu && this.foyer) this.foyer.allume = p.feu === 'allume';
    // Qui parle se tourne vers les autres ; les autres, vers lui.
    if (p.qui && this.acteurs.has(p.qui) && p.dit) {
      const parle = this.acteurs.get(p.qui), presents = [...this.acteurs.entries()].filter(([c, a]) => a.la && !a.mort && c !== p.qui);
      for (const [cle, a] of presents) if (!a.but && !a.cible && !(p.regarde && p.regarde[cle])) this.tourner(cle, p.qui);
      const a = p.a ? this.acteurs.get(p.a) : presents.filter(([c]) => PERSONNAGES[c]).map(([, v]) => v).sort((m, n) => this.ecart(m, parle) - this.ecart(n, parle))[0] || (presents[0] && presents[0][1]);
      if (a && !parle.but && !parle.cible && !(p.regarde && p.regarde[p.qui])) parle.cap = Math.atan2(a.u.y - parle.u.y, a.u.x - parle.u.x);
    }
  }

  ecart(a, b) { return Math.hypot(a.u.x - b.u.x, a.u.y - b.u.y); }

  tourner(cle, qui) {
    const a = this.acteurs.get(cle), b = Array.isArray(qui) ? { x: this.x + qui[0] * TILE, y: this.y + qui[1] * TILE } : this.acteurs.get(qui)?.u;
    if (a && b) a.cap = Math.atan2(b.y - a.u.y, b.x - a.u.x);
  }

  tomber(a) {
    if (!a || a.mort) return;
    const { u } = a;
    a.mort = true; a.la = false; u.dead = true;
    this.effets.push({ kind: 'cadavre', x: u.x, y: u.y, type: u.type, civ: u.player.civ, facing: u.facing, vue: u._vue3d ? u._vue3d.k : -1, joueur: u.playerIndex, life: 60, max: 60 });
  }

  /** Une image de plus : les acteurs marchent, tournent, frappent ; la réplique s'écrit ; la caméra glisse. */
  avancer(dt) {
    if (this.finie) return;
    if (this.rang < 0) this.suivant();
    this.temps += dt; this.dansLePlan += dt;
    let enRoute = false;
    for (const a of this.acteurs.values()) {
      if (!a.la) continue;
      const { u } = a;
      if (a.but) {
        const dx = a.but.x - u.x, dy = a.but.y - u.y, d = Math.hypot(dx, dy), pas = Math.min(2.4, u.def.speed * ENTRAIN) * TILE * a.vite * dt;
        a.cap = Math.atan2(dy, dx); u.state = STATE.MOVE;
        if (d <= pas) { u.x = a.but.x; u.y = a.but.y; a.but = null; u.state = STATE.IDLE; } else { u.x += (dx / d) * pas; u.y += (dy / d) * pas; enRoute = true; }
      }
      if (a.cible) this.battre(a, dt);
      const e = ((a.cap - u.facing + Math.PI * 3) % TOUR) - Math.PI;
      u.facing += e * lisse(dt, 0.09);
    }
    this.fairePartir(dt);
    for (const fx of this.effets) fx.life = Math.max(0.01, fx.life - dt);
    if (this.camera) this.cadrer(dt);
    const p = this.plan;
    if (!p) return;
    if (p.dit) { if (this.dansLePlan > p.dit.length / FRAPPE + LIRE.fond + p.dit.length * LIRE.signe) this.suivant(); return; }
    if (this.dansLePlan >= (p.pause || 0.25) && !(p.va && enRoute)) this.suivant();
  }

  /** Un coup toutes les `attackSpeed` secondes, comme dans la partie : au corps à corps l'autre accuse le coup, de loin un trait part. */
  battre(a, dt) {
    const { u } = a, v = a.cible.u;
    a.cap = Math.atan2(v.y - u.y, v.x - u.x);
    u.state = STATE.ATTACK; u.target = v;
    u.attackCooldown -= dt;
    if (u.attackCooldown > 0) return;
    u.attackCooldown = u.def.attackSpeed || 2;
    this.bruit(u.def.range > 2 ? 'shoot' : 'melee');
    if (u.def.range > 2) { const t = new Projectile(this.monde, u, v, 0); t.arrivee = v; this.traits.push(t); } else v.lastHitAt = this.heure + 0.3;
  }

  fairePartir(dt) {
    for (let i = this.traits.length - 1; i >= 0; i--) {
      const t = this.traits[i], dx = t.arrivee.x - t.x, dy = t.arrivee.y - t.y, d = Math.hypot(dx, dy), pas = t.speed * dt;
      t.travel += pas; t.angle = Math.atan2(dy, dx);
      if (d <= pas) { t.dead = true; t.arrivee.lastHitAt = this.heure; this.traits.splice(i, 1); } else { t.x += (dx / d) * pas; t.y += (dy / d) * pas; }
    }
  }

  /** L'heure qu'il est dans la scène : celle où la partie s'est arrêtée, et ce qui a passé depuis. */
  get heure() { return this.vrai.time + this.temps; }

  // --- La caméra ------------------------------------------------------------------

  /** Où regarder : ce que dit le plan ; sinon celui qui parle, sans perdre les autres de vue ; sinon tout le monde. */
  cadrer(dt) {
    const p = this.plan || {}, c = this.camera, v = this.visee, la = [...this.acteurs.values()].filter((a) => a.la);
    const voulu = p.camera || {}, large = Math.min(c.viewWidth, c.viewHeight * 0.95);
    let x = this.x, y = this.y, l = 0, h = 0;
    const sur = voulu.sur ? (Array.isArray(voulu.sur) ? { x: this.x + voulu.sur[0] * TILE, y: this.y + voulu.sur[1] * TILE } : this.acteurs.get(voulu.sur)?.u) : p.dit ? this.acteurs.get(p.qui)?.u : null;
    if (la.length) {
      const xs = la.map((a) => a.u.x), ys = la.map((a) => a.u.y), g = Math.min(...xs), d = Math.max(...xs), n = Math.min(...ys), s = Math.max(...ys);
      x = (g + d) / 2; y = (n + s) / 2; l = d - g + TILE * 1.3; h = s - n + TILE * 2.4;
    }
    // Assez large pour que tous tiennent à l'écran, tant que cela ne les éloigne pas trop.
    const cases = voulu.cases || Math.max(p.dit ? 4 : 5, Math.min(7, Math.max(l, h * 0.8) / TILE));
    const zoom = Math.max(c.minZoom, Math.min(DE_PRES, large / (cases * TILE)));
    // Vers celui qui parle, juste ce qu'il faut : ni lui ni les autres ne sortent de l'image.
    const vers = (de, a, jeu) => de + Math.max(-jeu, Math.min(jeu, (a - de) * 0.5));
    if (sur && voulu.sur) { x += (sur.x - x) * 0.85; y += (sur.y - y) * 0.85; } else if (sur) { x = vers(x, sur.x, Math.abs(c.viewWidth / zoom - l) / 2); y = vers(y, sur.y, Math.abs((c.viewHeight * 0.6) / zoom - h) / 2); }
    const q = this.temps < 0.05 ? 1 : lisse(dt, 0.55);
    v.x += (x - v.x) * q; v.y += (y - v.y) * q; v.zoom += (zoom - v.zoom) * q;
    c.zoom = v.zoom;
    // (La bulle couvre le bas de l'écran : on regarde un peu plus bas que les acteurs, pour qu'ils soient au-dessus.)
    // Le vide du bord de la carte, lui, ne se montre que derrière la bulle.
    const map = this.vrai.map, demi = c.viewHeight / 2 / v.zoom, cote = c.viewWidth / 2 / v.zoom, entre = (q, a, b) => (a > b ? (a + b) / 2 : Math.max(a, Math.min(b, q)));
    c.x = entre(v.x, cote, map.pixelWidth - cote);
    c.y = entre(v.y + (c.viewHeight * 0.09) / v.zoom, demi * 0.86, map.pixelHeight - demi * 0.56);
  }

  // --- L'image --------------------------------------------------------------------

  /**
   * Dessine une image avec les acteurs à la place des troupes de la partie, puis remet tout en place. Les bêtes et
   * les bâtiments restent ; les soldats et les ouvriers du joueur attendent hors de la vue.
   */
  montrer(dessiner) {
    const m = this.vrai, garde = { units: m.units, entities: m.entities, effects: m.effects, projectiles: m.projectiles, fog: m.fog, time: m.time };
    const acteurs = [...this.acteurs.values()].filter((a) => a.la).map((a) => a.u), betes = m.units.filter((u) => u.isAnimal && !u.dead);
    m.units = [...betes, ...acteurs];
    m.entities = [...m.buildings, ...m.units];
    m.effects = this.effets; m.projectiles = this.traits; m.fog = this.brouillard; m.time = this.heure;
    try { return dessiner(); } finally { Object.assign(m, garde); }
  }

  /** La scène est finie : la partie retrouve son brouillard à elle. */
  ranger() { this.vrai.fog.dirty = true; }
}
