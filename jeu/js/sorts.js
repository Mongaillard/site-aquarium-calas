// ---------------------------------------------------------------------------
// Les tirs et les sorts, pour l'œil seulement : la lumière qui se charge au bout
// du bâton, ce qui vole (trait de flèche, pierre, hache, javelot, bloc de glace, crâne en feu, éclair, rayon, étoile,
// comète, feu, feu follet, globe), ce qui éclate à l'arrivée, le soin. Rien ici n'entre dans la
// simulation : une partie rejouée à la même graine reste la même.
//
// Tout se place en coordonnées du monde (x, y au sol, h au-dessus, en pixels
// monde) ; la vue qui dessine fournit `P(x, y, h)`, qui rend le point à l'écran
// { x, y, k } (k : l'échelle à cet endroit), ou null s'il est derrière l'œil.
// La vue classique et la vue à 360° montrent donc exactement les mêmes sorts.
// ---------------------------------------------------------------------------

import { TAILLE_NAVIRES, TAILLE_TROUPES, tailleDe } from './config.js';
import { STATE } from './entities.js';
import { clamp, dist, lerp } from './utils.js';

const CM = 0.2565;               // pixels monde par centimètre de personnage
const TOUR = Math.PI * 2;
const DEBOUT = 0.766, COUCHE = 0.643;   // la vue classique plonge de 40° : un centimètre de haut, un centimètre au sol

/**
 * Le bout de l'arme à chaque image de l'attaque, mesuré sur le personnage (atelier-blender/scripts/bouts.py) :
 * [à sa droite, devant lui, au-dessus du sol], en centimètres. `lacher` : l'instant où le jeu lance le coup.
 */
const GESTE_BATON = [[31, 24, 170], [29, 26, 170], [27, 30, 171], [24, 33, 174], [25, 34, 178], [28, 32, 194], [32, 30, 215], [34, 29, 229], [34, 29, 231], [34, 30, 232], [34, 31, 232], [34, 31, 219], [32, 31, 198], [31, 30, 187], [31, 27, 179], [31, 25, 173]];
const GESTE_FRONDE = [[28, 14, 29], [29, 23, 44], [21, 49, 93], [-16, 28, 134], [-19, -19, 144], [14, -49, 149], [58, -39, 152], [78, 3, 157], [56, 46, 161], [7, 53, 162], [-26, 17, 158], [-14, -31, 154], [33, -39, 151], [70, 13, 150], [29, 56, 139], [9, 76, 121], [3, 63, 94], [5, 50, 79], [7, 38, 78], [14, 34, 78], [21, 30, 44], [25, 21, 34]];
const GESTE_CHEVAL = [[-13, 40, 177], [-13, 45, 180], [-12, 50, 184], [5, 36, 273], [-3, 56, 262], [-19, 120, 205], [-20, 124, 202], [-19, 124, 210], [-16, 105, 212], [-13, 86, 213], [-12, 84, 213], [-10, 63, 212], [-10, 63, 212], [-10, 62, 209], [-12, 53, 196], [-13, 45, 184]];
const GESTE_NECROMANCIEN = [[32, 23, 222], [30, 26, 222], [27, 31, 223], [25, 36, 225], [26, 36, 230], [30, 34, 246], [34, 31, 267], [36, 28, 282], [37, 28, 284], [37, 29, 285], [37, 30, 285], [36, 31, 272], [34, 32, 251], [33, 31, 240], [32, 28, 231], [32, 25, 225]];
const GESTE_SORCIERE = [[31, 21, 184], [29, 23, 184], [26, 27, 185], [24, 31, 187], [25, 32, 191], [28, 30, 207], [32, 28, 227], [34, 26, 241], [34, 26, 243], [35, 27, 244], [35, 28, 244], [34, 28, 231], [32, 29, 211], [31, 27, 201], [31, 25, 193], [31, 22, 187]];
const GUEULE_PERLE = [[-2, 156, 204], [-6, 150, 209], [-8, 138, 221], [-8, 128, 230], [-6, 137, 219], [-3, 222, 166], [1, 248, 155], [4, 246, 157], [6, 242, 160], [7, 239, 163], [7, 235, 167], [5, 208, 180], [1, 173, 196], [-2, 156, 204]];   // (celle du Dragon à la perle)
const GUEULE_OS = [[-2, 185, 223], [-6, 174, 225], [-9, 151, 231], [-10, 131, 235], [-8, 134, 232], [-5, 194, 201], [0, 236, 143], [1, 235, 145], [3, 234, 149], [4, 232, 153], [5, 231, 156], [5, 225, 166], [4, 210, 189], [1, 193, 212]];   // (la gueule du dragon d'os)
const fixe = (d, a, h) => [[d, a, h]];
const LANCEURS = {
  'mage:archer': { sort: 'eclair', duree: 1.5, lacher: 0.75, bouts: GESTE_BATON },
  'mage:crossbowman': { sort: 'rayon', duree: 2.7, lacher: 0.63, bouts: fixe(7, 68, 148) },
  'mage:frondeur': { sort: 'etoile', duree: 1.45, lacher: 0.87, bouts: GESTE_FRONDE },
  'mage:horseArcher': { sort: 'comete', duree: 1.18, lacher: 0.8, bouts: GESTE_CHEVAL },
  'mage:hydra': { sort: 'feu', duree: 1.5, lacher: 0.62, bouts: fixe(0, 195, 180) },
  'mage:catapult': { sort: 'globe', duree: 2.6, lacher: 0.33, bouts: fixe(0, 120, 165) },
  'mage:priest': { sort: 'soinOr', duree: 1.5, lacher: 0.75, bouts: GESTE_BATON },
  'orque:priest': { sort: 'soinVert', duree: 1.5, lacher: 0.75, bouts: GESTE_BATON.map(([d, a, h]) => [d, a + 3, h + 17]) },
  'boreen:priest': { sort: 'soinGivre', duree: 1.5, lacher: 0.75, bouts: GESTE_BATON },
  'mort:priest': { sort: 'soinSpectral', duree: 1.5, lacher: 0.75, bouts: GESTE_NECROMANCIEN },
  'mort:frondeur': { sort: 'follet', duree: 1.5, lacher: 0.75, bouts: GESTE_SORCIERE },
  'mort:hydra': { sort: 'feuVert', duree: 1.5, lacher: 0.62, bouts: GUEULE_OS },
  'samourai:priest': { sort: 'soinPetales', duree: 1.5, lacher: 0.75, bouts: GESTE_BATON },
  'samourai:hydra': { sort: 'feuPerle', duree: 1.5, lacher: 0.62, bouts: GUEULE_PERLE },
  'ocelan:priest': { sort: 'soinVert', duree: 1.5, lacher: 0.75, bouts: GESTE_BATON },
  'ocelan:frondeur': { sort: 'follet', duree: 1.5, lacher: 0.75, bouts: GESTE_SORCIERE },
};
const SOINS = { mage: 'soinOr', orque: 'soinVert', boreen: 'soinGivre', mort: 'soinSpectral', samourai: 'soinPetales', ocelan: 'soinVert' };

/** Le cœur et le halo de chaque magie. */
const COULEURS = {
  eclair: ['#eaf7ff', '#3f9dff'], rayon: ['#fffbe6', '#ffc648'], etoile: ['#fbefff', '#a761ff'], comete: ['#effcff', '#39bdf5'],
  feu: ['#ffe9ff', '#8a4dff'], globe: ['#f2fdff', '#41c4ff'], soinOr: ['#fffdf0', '#ffd257'], soinVert: ['#f0ffe6', '#58e04c'], soinEau: ['#f0feff', '#4fd3ea'], soinGivre: ['#f4fbff', '#7fb4ff'],
  soinSpectral: ['#eefff6', '#52e0a4'], follet: ['#f2ffee', '#4be38c'], feuVert: ['#f4ffe0', '#3fdc78'],
  soinPetales: ['#fff6fa', '#ff9cc0'], feuPerle: ['#f2fcff', '#4cb4ff'],
};
/** Les autres teintes d'un feu de dragon : sa flamme, son souffle, son cœur de braise, ses étincelles, sa fumée. */
const FEUX = { feu: ['#ff7ad9', '#ff6fd2', '#c06bff', '#ffe39a', '#3a3048'], feuVert: ['#b6f56a', '#9df07a', '#23b58c', '#eaffb0', '#24302a'], feuPerle: ['#9fe4ff', '#7fd0ff', '#2f7dff', '#fff2c0', '#262c3a'] };
/** Le souffle du dragon d'os et celui du dragon à la perle ne sont pas des sorts lancés mais de vrais jets de feu : la teinte de chaque flammèche, de la gueule à la fumée. */
const SOUFFLES = { feuVert: ['#efffc0', '#a6ff62', '#3fe05f', '#149a55', '#22372e'], feuPerle: ['#f4feff', '#a4ecff', '#45aeff', '#1f55d8', '#232a3c'], feuSacre: ['#fff3c0', '#ffc650', '#ff8c22', '#d8400c', '#2e231d'] };
const JET = { duree: 0.52, debit: 130, vite: 250 };   // secondes, flammèches par seconde, pixels monde par seconde
/** Ce que les Boréens jettent à la main : la hache tourne en vol, le javelot file droit. */
const LANCES = { boreen: { crossbowman: 'hache', frondeur: 'javelot' }, samourai: { crossbowman: 'balle', frondeur: 'shuriken' }, ocelan: { crossbowman: 'javelot' } };
/** De quoi est fait ce tir ? Le peuple et la troupe le disent ; un navire tire du bois, chez tous. */
export function natureDuTir(p) {
  const s = p.source || {}, civ = s.player?.civ || p.world?.players?.[s.playerIndex]?.civ, naval = !!s.def?.naval;
  if (civ === 'mage' && !naval) return LANCEURS[`mage:${s.type}`]?.sort || (p.sol ? 'globe' : s.type === 'tower' ? 'rayon' : 'etoile');
  if ((civ === 'mort' || civ === 'ocelan') && !naval && LANCEURS[`${civ}:${s.type}`]) return LANCEURS[`${civ}:${s.type}`].sort;
  if (p.ligne) return LANCEURS[`${civ}:${s.type}`]?.sort || 'feuPerle';
  if (p.sol) return naval ? 'roc' : { boreen: 'glace', mort: 'crane' }[civ] || 'roc';
  if (!naval && LANCES[civ]?.[s.type]) return LANCES[civ][s.type];
  return s.type === 'frondeur' ? 'pierre' : 'trait';   // une flèche, un carreau : un trait clair
}
/** Les feux sacrés des peuples (missions d'histoire) : la vasque est à cette hauteur. */
const HAUT_DU_FOYER = 15;
const enLumiere = (n) => n in COULEURS;

// --- Les images toutes faites -------------------------------------------------

const cuites = new Map();
/** Une tache ronde qui s'efface vers le bord ; `franc` : lumière au cœur vif, ou bouffée de fumée. */
function tache(couleur, franc) {
  const cle = couleur + franc;
  if (cuites.has(cle)) return cuites.get(cle);
  const c = document.createElement('canvas'); c.width = c.height = 64;
  const g = c.getContext('2d'), d = g.createRadialGradient(32, 32, 0, 32, 32, 32), n = parseInt(couleur.slice(1), 16);
  const v = (a) => `rgba(${n >> 16},${(n >> 8) & 255},${n & 255},${a})`;
  if (franc) { d.addColorStop(0, v(1)); d.addColorStop(0.18, v(0.72)); d.addColorStop(0.45, v(0.24)); d.addColorStop(1, v(0)); }
  else { d.addColorStop(0, v(0.85)); d.addColorStop(0.5, v(0.55)); d.addColorStop(0.8, v(0.16)); d.addColorStop(1, v(0)); }
  g.fillStyle = d; g.fillRect(0, 0, 64, 64);
  cuites.set(cle, c);
  return c;
}
/** Une flammèche de cette couleur, la pointe en haut : trois dessins qui alternent. */
function flammeche(couleur, i) {
  const cle = `${couleur}flamme${i}`;
  if (cuites.has(cle)) return cuites.get(cle);
  const c = document.createElement('canvas'), g = c.getContext('2d'), n = parseInt(couleur.slice(1), 16), v = (a) => `rgba(${n >> 16},${(n >> 8) & 255},${n & 255},${a})`;
  c.width = 48; c.height = 72;
  for (let j = 0; j < 22; j++) {   // (des bouffées serrées en bas, de plus en plus minces vers la pointe, qui ondule)
    const t = j / 21, l = 1 - t, a = alea(i * 31 + j * 3.1) - 0.5, x = 24 + Math.sin(t * 4 + i * 2.1) * 7 * t + a * 15 * l, y = 52 - t * 44 + (alea(i * 17 + j * 5.3) - 0.5) * 9 * l, q = 4 + 12 * l * (0.6 + 0.5 * alea(i + j * 7.7));
    const d = g.createRadialGradient(x, y, 0, x, y, q); d.addColorStop(0, v(0.5)); d.addColorStop(0.55, v(0.26)); d.addColorStop(1, v(0));
    g.fillStyle = d; g.fillRect(x - q, y - q, q * 2, q * 2);
  }
  cuites.set(cle, c);
  return c;
}
let eclat = 1;   // (dans la vue à 360°, tout se dessine sur une toile à part, posée par-dessus : la lumière y pèse plus lourd)
/**
 * L'épaisseur d'un trait qui vole. À la distance ordinaire, celle d'avant ; de près, il grossit bien moins vite que les
 * personnages, et ne dépasse jamais le sixième de sa longueur : une flèche vue par l'arrière devenait un gros bâton blanc.
 */
const mince = (w, k, a, b) => Math.max(1, Math.min(w * (k > 1 ? 1 + (k - 1) * 0.3 : k), Math.hypot(b.x - a.x, b.y - a.y) / 6));

function lueur(ctx, x, y, r, couleur, force = 1, aplati = 1, franc = true) {
  if (force <= 0.01 || r <= 0.2) return;
  ctx.globalAlpha = Math.min(1, force) * eclat;
  ctx.drawImage(tache(couleur, franc), x - r, y - r * aplati, r * 2, r * 2 * aplati);
}
/** La lueur d'un sort : d'abord un voile de sa couleur, puis sa lumière. (La lumière seule, sur une herbe claire, vire au blanc.) */
function braise(ctx, x, y, r, couleur, force = 1) {
  const mode = ctx.globalCompositeOperation;
  ctx.globalCompositeOperation = 'source-over'; lueur(ctx, x, y, r * 1.12, couleur, force * 0.72);
  ctx.globalCompositeOperation = mode; lueur(ctx, x, y, r * 0.8, couleur, force * 0.6);
}
/** Une étoile à quatre branches fines. */
function etoile(ctx, x, y, r, tourne = 0, creux = 0.2) {
  ctx.beginPath();
  for (let i = 0; i < 8; i++) { const a = tourne + (i * Math.PI) / 4, q = i % 2 ? r * creux : r; ctx.lineTo(x + Math.cos(a) * q, y + Math.sin(a) * q); }
  ctx.closePath(); ctx.fill();
}
const alea = (n) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };

/** Un éclair entre deux points de l'écran : une ligne brisée, son halo, deux branches qui se perdent. `vif` : de 1 à 0. */
export function dessinerEclair(ctx, x, y, x2, y2, vif, k, graine = 0) {
  const dx = x2 - x, dy = y2 - y, l = Math.hypot(dx, dy) || 1, n = Math.max(4, Math.min(12, Math.round(l / (7 * k)))), g = graine + Math.floor(vif * 7) * 13 + (x + y2) * 0.01;
  const pts = [[x, y]];
  for (let i = 1; i < n; i++) { const e = (alea(g + i) - 0.5) * Math.min(13 * k, l * 0.42); pts.push([x + (dx * i) / n - (dy / l) * e, y + (dy * i) / n + (dx / l) * e]); }
  pts.push([x2, y2]);
  const branches = l < 18 * k ? [] : [1, 2].map((j) => {
    const i = Math.min(n - 1, 1 + Math.floor(alea(g + 40 + j) * (n - 1))), [px, py] = pts[i], a = Math.atan2(dy, dx) + (alea(g + 50 + j) - 0.5) * 2.2, q = l * (0.16 + 0.14 * alea(g + 60 + j));
    return [[px, py], [px + Math.cos(a) * q * 0.5 + (alea(g + j) - 0.5) * 4 * k, py + Math.sin(a) * q * 0.5], [px + Math.cos(a) * q, py + Math.sin(a) * q]];
  });
  const trait = (t) => { ctx.beginPath(); t.forEach(([a, b], i) => (i ? ctx.lineTo(a, b) : ctx.moveTo(a, b))); ctx.stroke(); };
  const mode = ctx.globalCompositeOperation, force = ctx.globalAlpha;
  ctx.globalCompositeOperation = 'lighter'; ctx.lineJoin = 'round'; ctx.lineCap = 'round';
  for (const [c, w, a, m] of [['#1f6bff', 6.5, 0.42, 'source-over'], ['#4aa8ff', 3.2, 0.75, 'source-over'], ['#ffffff', 1.25, 1, 'lighter']]) {
    ctx.globalCompositeOperation = m; ctx.strokeStyle = c; ctx.globalAlpha = force * a * vif; ctx.lineWidth = w * k; trait(pts);
    ctx.lineWidth = w * k * 0.55; branches.forEach(trait);
  }
  ctx.globalCompositeOperation = mode; ctx.globalAlpha = force; ctx.lineJoin = 'miter'; ctx.lineCap = 'butt';
}

// --- Le registre de ce qui se voit ----------------------------------------------

export class Sorts {
  constructor(rendu) { this.rendu = rendu; this.vider(null); }

  vider(monde) {
    this.monde = monde; this.temps = -1; this.horloge = 0;
    this.vols = new Map();     // projectile → sa nature, d'où il part, ce qu'il a semé
    this.grains = [];          // lueurs, étoiles, fumées, éclats
    this.flashs = []; this.arcs = []; this.ondes = []; this.rubans = []; this.jets = []; this.taillades = [];
    this.charges = [];         // les bâtons qui s'allument, à cette image
  }

  get a360() { return !!(this.rendu.camera?.tour && this.rendu.vue360); }
  get plafond() { return this.rendu.eauVive === false ? 110 : 280; }

  // --- À chaque image -------------------------------------------------------------

  suivre(dt) {
    const w = this.rendu.world;
    if (w !== this.monde) this.vider(w);
    const temps = w.time + (this.rendu.sousPas || 0), d = temps === this.temps ? 0 : dt;   // en pause, un sort reste suspendu
    this.temps = temps; this.horloge += d;
    this.vieillir(d);
    for (const p of w.projectiles) {
      const v = this.vols.get(p) || this.depart(p);
      v.vu = this.horloge; v.image = this.rendu.frame;
      if (d > 0) this.semerDerriere(p, v);
    }
    for (const [p, v] of this.vols) if (v.image !== this.rendu.frame) { this.vols.delete(p); if (p.dead) this.arrivee(p, v); }
    this.souffler(d);
    this.allumer(d);
    this.bruler(d);
  }

  /** Les feux sacrés allumés (missions d'histoire) : des flammes qui montent de la vasque, leur lueur, quelques étincelles. */
  bruler(d) {
    if (!d) return;
    for (const f of this.rendu.feuxSacres()) {
      if (!f.allume) continue;
      const j = () => Math.random() - 0.5, n = d * 26;
      for (let i = Math.floor(n + Math.random()); i > 0; i--) {
        const a = Math.random() * TOUR, r = Math.sqrt(Math.random()) * 7;
        this.grain('flamme', f.x + Math.cos(a) * r, f.y + Math.sin(a) * r * 0.7, HAUT_DU_FOYER + 1, { r: 5.5 + Math.random() * 3.5, vie: 0.5 + Math.random() * 0.4, couleur: 'feuSacre', vx: j() * 7, vy: j() * 4, vh: 26 + Math.random() * 20, enfle: -5, force: 0.9 });
      }
      if (Math.random() < d * 7) this.grain('lueur', f.x + j() * 8, f.y + j() * 5, HAUT_DU_FOYER + 6, { r: 17, vie: 0.5, couleur: '#ff9a3c', vh: 7, force: 0.35 });
      if (Math.random() < d * 4) this.grain('etoile', f.x + j() * 12, f.y + j() * 8, HAUT_DU_FOYER + 12, { r: 1.5, vie: 1.1, couleur: '#ffd27a', vx: j() * 16, vy: j() * 10, vh: 34, vire: 5 });
    }
  }

  vieillir(d) {
    if (!d) return;
    for (const l of [this.flashs, this.arcs, this.ondes, this.rubans, this.taillades]) for (let i = l.length - 1; i >= 0; i--) { l[i].vie -= d; if (l[i].vie <= 0) l.splice(i, 1); }
    const G = this.grains;
    for (let i = G.length - 1; i >= 0; i--) {
      const g = G[i];
      g.vie -= d;
      if (g.vie <= 0) { G[i] = G[G.length - 1]; G.pop(); continue; }
      const f = Math.exp(-g.frein * d);
      g.vx *= f; g.vy *= f; g.vh = g.vh * f - g.poids * d;
      g.x += g.vx * d; g.y += g.vy * d; g.h += g.vh * d; g.tour += g.vire * d;
      if (g.h < 0 && g.poids > 0) { g.h = 0; g.vh *= -0.32; g.vx *= 0.5; g.vy *= 0.5; }
    }
  }

  grain(genre, x, y, h, o = {}) {
    if (this.grains.length >= this.plafond) return;
    const vie = o.vie || 0.5;
    this.grains.push({ genre, x, y, h, vx: o.vx || 0, vy: o.vy || 0, vh: o.vh || 0, vie, max: vie, r: o.r || 2, couleur: o.couleur || '#ffffff', poids: o.poids || 0, frein: o.frein || 0, tour: Math.random() * TOUR, vire: o.vire || 0, enfle: o.enfle || 0, force: o.force ?? 1 });
  }

  /** Une gerbe : n grains lancés en rond depuis ce point. */
  gerbe(genre, n, x, y, h, o = {}) {
    const { v = 40, haut = 20, couleurs = ['#ffffff'] } = o;
    for (let i = 0; i < n; i++) {
      const a = Math.random() * TOUR, q = v * (0.35 + Math.random() * 0.8);
      this.grain(genre, x, y, h, { ...o, vx: Math.cos(a) * q, vy: Math.sin(a) * q, vh: haut * (0.3 + Math.random()), vie: (o.vie || 0.5) * (0.6 + Math.random() * 0.7), r: (o.r || 2) * (0.6 + Math.random() * 0.8), couleur: couleurs[i % couleurs.length], vire: (Math.random() - 0.5) * 9 });
    }
  }
  flash(x, y, h, r, couleur, vie = 0.2, astre = 0) { if (this.flashs.length < 60) this.flashs.push({ x, y, h, r, couleur, vie, max: vie, astre }); }
  onde(x, y, r, couleur, vie = 0.4, gras = 3, lumiere = true) { if (this.ondes.length < 60) this.ondes.push({ x, y, r, couleur, vie, max: vie, gras, lumiere }); }

  // --- Le bout de l'arme -----------------------------------------------------------

  /** L'écart, en pixels monde, entre la troupe et le bout de son arme à l'instant `t` de son geste ; null si elle ne lance pas de sort. */
  bout(u, t = null) {
    const L = LANCEURS[`${u.player?.civ}:${u.type}`];
    let q = [8, 42, 132];
    if (L) { const B = L.bouts, i = clamp(((t ?? L.lacher) / L.duree) * B.length, 0, B.length - 1), a = B[Math.floor(i)], b = B[Math.min(B.length - 1, Math.ceil(i))], f = i - Math.floor(i); q = a.map((v, j) => lerp(v, b[j], f)); }
    else if (u.type === 'horseArcher') q = [6, 60, 200];
    const cible = this.rendu.cibleDe?.(u) || u.target, a = cible ? Math.atan2(cible.y - u.y, cible.x - u.x) : u.facing || 0, c = Math.cos(a), s = Math.sin(a), pente = this.a360 ? 1 : COUCHE;
    const cm = CM * tailleDe(u.def);
    return { dx: (c * q[1] - s * q[0]) * cm, dy: (s * q[1] + c * q[0]) * cm * pente + (this.a360 ? 0 : (u.radius || 9) * 0.45), h: q[2] * cm };
  }

  /** Les bâtons s'allument un peu avant le coup, puis s'éteignent. */
  allumer(d) {
    this.charges.length = 0;
    const w = this.monde;
    for (const u of w.units) {
      if (u.state !== STATE.ATTACK || u.dead || u.garrisonedIn) continue;
      const L = LANCEURS[`${u.player?.civ}:${u.type}`];
      if (!L || !(u.attackCooldown > 0) || !w.isVisible(u.x, u.y)) continue;
      const cadence = u.def.attackSpeed || 2, ecoule = cadence - u.attackCooldown + (this.rendu.sousPas || 0), reste = cadence - ecoule;
      const avant = Math.min(0.6, L.lacher), f = reste <= avant ? 1 - reste / avant : ecoule < 0.16 ? 1 - ecoule / 0.16 : 0;
      if (f <= 0 || !(this.rendu.cibleDe?.(u) || u.target)) continue;
      const b = this.bout(u, reste <= avant ? L.lacher - reste : L.lacher + ecoule), x = u.x + b.dx, y = u.y + b.dy, gros = L.sort === 'globe' || L.sort in FEUX ? 1.7 : 1;
      this.charges.push({ sort: L.sort, x, y, h: b.h, sol: u, f, gros });
      // De petites lueurs filent vers le cristal.
      if (d > 0 && reste <= avant && Math.random() < d * 34) { const a = Math.random() * TOUR, r = (9 + Math.random() * 9) * gros, z = (Math.random() - 0.4) * 16, t = 0.26; this.grain('lueur', x + Math.cos(a) * r, y + Math.sin(a) * r, b.h + z, { vx: (-Math.cos(a) * r) / t, vy: (-Math.sin(a) * r) / t, vh: -z / t, vie: t, r: 2.4 * gros, couleur: COULEURS[L.sort][1] }); }
    }
  }

  /** Les jets de feu en cours : la gueule crache ses flammèches vers la cible, qui s'élargissent, foncent et partent en fumée. */
  souffler(d) {
    if (!d) return;
    for (let i = this.jets.length - 1; i >= 0; i--) {
      const z = this.jets[i], u = z.source, t = z.max - z.vie; z.vie -= d;
      if (z.vie <= 0 || u.dead) { this.jets.splice(i, 1); continue; }
      const L = LANCEURS[`${u.player?.civ}:${u.type}`], b = this.bout(u, L.lacher + t), but = z.cible, x = u.x + b.dx, y = u.y + b.dy;
      const loin = Math.max(12, dist(x, y, but.x, but.y)), cap = Math.atan2(but.y - y, but.x - x), vie = loin / JET.vite + 0.2, plein = Math.min(1, t / 0.08, z.vie / 0.12);
      for (z.reste += JET.debit * plein * d; z.reste >= 1; z.reste--) {
        const a = cap + (Math.random() - 0.5) * 0.3, q = JET.vite * (0.8 + Math.random() * 0.4), e = Math.random() * d;   // (`e` : crachée un peu plus tôt, pour un jet sans trous)
        const v = { vx: Math.cos(a) * q, vy: Math.sin(a) * q, vh: ((10 - b.h) / vie) * (0.7 + Math.random() * 0.5) };
        this.grain('flamme', x + v.vx * e, y + v.vy * e, b.h + v.vh * e, { ...v, vie: vie * (0.75 + Math.random() * 0.45), r: 2.6, enfle: 8 + Math.random() * 6, frein: 1.1, poids: -46, vire: (Math.random() - 0.5) * 3, couleur: z.nature });
      }
    }
  }

  // --- En vol -----------------------------------------------------------------------

  depart(p) {
    const s = p.source || {}, nature = natureDuTir(p), neuf = p.travel < 40, total = p.sol ? Math.max(1, dist(p.startX, p.startY, p.sol.x, p.sol.y)) : p.totalDist;
    const mur = s.kind === 'building', b = mur ? { dx: 0, dy: 0, h: s.type === 'tower' ? 74 : 46 } : s.def?.naval ? { dx: 0, dy: 0, h: 30 * TAILLE_NAVIRES } : s.def?.splash && !enLumiere(nature) ? { dx: 0, dy: 0, h: 34 * TAILLE_TROUPES } : this.bout(s);
    const but = p.target, h1 = p.sol ? 0 : but?.kind === 'building' ? 16 + Math.random() * 14 : but?.def?.naval ? 14 * TAILLE_NAVIRES : (but?.isAnimal ? 9 : 19) * TAILLE_TROUPES;
    const arc = p.sol ? Math.min(74, total * 0.34) : nature === 'etoile' || nature === 'pierre' || nature === 'follet' || nature === 'hache' || nature === 'javelot' || nature === 'shuriken' ? clamp(total * 0.12, 3, 20) : 0;
    const v = { nature, total, dx: neuf ? b.dx : 0, dy: neuf ? b.dy : 0, h0: b.h, h1, arc, seme: p.travel, graine: Math.random() * 100 };
    this.vols.set(p, v);
    v.jet = nature in SOUFFLES;
    if (v.jet && neuf && this.monde.isVisible(p.x, p.y) && this.jets.length < 12) this.jets.push({ source: s, cible: p.ligne ? p.sol : but || p, nature, vie: JET.duree, max: JET.duree, reste: 0 });
    if (nature === 'balle' && neuf && this.monde.isVisible(p.x, p.y)) {   // l'arquebuse : un éclair au bout du canon, et sa fumée
      const x = p.x + v.dx, y = p.y + 6 + v.dy; this.flash(x, y, v.h0, 9, '#ffb347', 0.12, 7);
      this.gerbe('fumee', 4, x, y, v.h0, { v: 14, haut: 12, vie: 0.7, r: 2.6, enfle: 8, frein: 2, force: 0.42, couleurs: ['#d9d4c8', '#b8b2a6'] });
    }
    if (!v.jet && neuf && enLumiere(nature) && this.monde.isVisible(p.x, p.y)) {
      const [clair, vif] = COULEURS[nature], x = p.x + v.dx, y = p.y + 6 + v.dy, gros = nature === 'globe' ? 2 : nature in FEUX ? 1.6 : 1;
      this.flash(x, y, v.h0, 17 * gros, vif, 0.2, 11 * gros); this.flash(x, y, v.h0, 8 * gros, clair, 0.14);
    }
    return v;
  }

  /** Où est ce tir, au sol et en hauteur ? `recul` : ce qu'il était quelques pixels plus tôt. */
  place(p, v, recul = 0) {
    const e = p.angle || Math.atan2((p.sol || p.target || p).y - p.y, (p.sol || p.target || p).x - p.x), q = clamp((p.travel - recul) / v.total, 0, 1), f = Math.max(0, 1 - q / 0.45) ** 2;
    return { x: p.x - Math.cos(e) * recul + v.dx * f, y: p.y - Math.sin(e) * recul + 6 * (1 - q) + v.dy * f, h: lerp(v.h0, v.h1, q) + v.arc * 4 * q * (1 - q) };
  }

  semerDerriere(p, v) {
    const pas = { eclair: 20, rayon: 17, etoile: 9, comete: 7, feu: 4, feuVert: 4, follet: 6, globe: 5, roc: 13, glace: 9, crane: 6 }[v.nature];
    if (!pas || v.jet || p.travel - v.seme < pas || !this.monde.isVisible(p.x, p.y)) return;
    v.seme = p.travel;
    const { x, y, h } = this.place(p, v), n = v.nature, j = () => (Math.random() - 0.5), c = COULEURS[n];
    if (n === 'roc') this.grain('fumee', x, y, h, { r: 3, enfle: 5, vie: 0.5, couleur: '#b8a88c', force: 0.35, vh: 4 });
    else if (n === 'glace') this.grain('fumee', x + j() * 5, y + j() * 5, h, { r: 3.4, enfle: 6, vie: 0.5, couleur: '#dcefff', force: 0.42, vh: -6 });
    else if (n === 'crane') { this.grain('lueur', x + j() * 5, y + j() * 5, h + 3 + j() * 5, { r: 4.4, vie: 0.4, couleur: Math.random() < 0.3 ? FEUX.feuVert[0] : COULEURS.feuVert[1], vh: 12, enfle: 3, force: 0.75 }); if (Math.random() < 0.4) this.grain('fumee', x, y, h, { r: 3, enfle: 6, vie: 0.55, couleur: '#4d5a50', force: 0.32, vh: 6 }); }
    else if (n === 'follet') this.grain('lueur', x + j() * 4, y + j() * 4, h + j() * 4, { r: 3, vie: 0.5, couleur: c[1], vx: j() * 8, vy: j() * 8, vh: 12, enfle: -1.6, force: 0.7 });
    else if (n === 'etoile') this.grain('etoile', x + j() * 5, y + j() * 5, h + j() * 5, { r: 2.6, vie: 0.42, couleur: c[Math.random() < 0.4 ? 0 : 1], vh: -8, vire: 5 });
    else if (n in FEUX) { this.grain('lueur', x + j() * 9, y + j() * 9, h + j() * 9, { r: 7.5, vie: 0.4, couleur: Math.random() < 0.35 ? FEUX[n][0] : c[1], vh: 14, enfle: 6, force: 0.75 }); if (Math.random() < 0.4) this.grain('etoile', x + j() * 12, y + j() * 12, h + j() * 10, { r: 2.3, vie: 0.5, couleur: FEUX[n][3], vh: 10, vire: 6 }); }
    else this.grain('lueur', x + j() * 4, y + j() * 4, h + j() * 4, { r: n === 'globe' ? 6 : 3.4, vie: n === 'globe' ? 0.6 : 0.36, couleur: c[1], vx: j() * 14, vy: j() * 14, vh: j() * 14, force: 0.8 });
  }

  // --- À l'arrivée --------------------------------------------------------------------

  arrivee(p, v) {
    const n = v.nature;
    if (p.sol || !this.monde.isVisible(p.x, p.y)) return;   // (Le globe et le rocher éclatent avec l'effet « impact » du jeu, qui connaît leur rayon.)
    const x = p.x, y = p.y, h = v.h1;
    if (n === 'trait' || n === 'hache' || n === 'javelot' || n === 'balle' || n === 'shuriken') return;
    if (n === 'pierre') { this.gerbe('eclat', 4, x, y, h, { v: 42, haut: 34, vie: 0.35, r: 1.2, poids: 170, couleurs: ['#a39a8c', '#6d665b'] }); this.grain('fumee', x, y, h, { r: 3, enfle: 9, vie: 0.35, couleur: '#c8baa0', force: 0.4 }); return; }
    const [clair, vif] = COULEURS[n];
    if (n in SOUFFLES) {   // le jet s'écrase : les flammes montent le long de la cible, quelques braises retombent
      this.flash(x, y, h * 0.6, 26, SOUFFLES[n][2], 0.42);
      this.gerbe('flamme', 12, x, y, 3, { v: 26, haut: 40, vie: 0.7, r: 4, enfle: 9, frein: 2, poids: -30, couleurs: [n] });
      this.gerbe('filante', 6, x, y, h, { v: 80, haut: 70, vie: 0.4, r: 1, frein: 1.6, poids: 120, couleurs: SOUFFLES[n].slice(0, 2) });
      return;
    }
    if (n === 'eclair') {
      this.flash(x, y, h, 24, vif, 0.24, 15); this.flash(x, y, h, 10, clair, 0.16);
      for (let i = 0; i < 4; i++) { const a = Math.random() * TOUR, r = 12 + Math.random() * 12; this.arcs.push({ x, y, h, x2: x + Math.cos(a) * r, y2: y + Math.sin(a) * r, h2: 0, vie: 0.16 + Math.random() * 0.14, max: 0.3, graine: Math.random() * 90 }); }
      this.gerbe('filante', 6, x, y, h, { v: 130, haut: 75, vie: 0.27, r: 1.2, frein: 2.2, poids: 90, couleurs: [vif, clair] });
      this.gerbe('lueur', 6, x, y, h, { v: 46, haut: 40, vie: 0.35, r: 2.2, poids: 110, couleurs: [clair, vif] });
    } else if (n === 'rayon') {
      this.flash(x, y, h, 26, vif, 0.28, 24); this.flash(x, y, h, 11, clair, 0.2); this.onde(x, y, 20, vif, 0.34, 2.4);
      this.gerbe('filante', 6, x, y, h, { v: 140, haut: 65, vie: 0.27, r: 1.2, frein: 2.2, poids: 60, couleurs: [vif, clair] });
      this.gerbe('lueur', 8, x, y, h, { v: 58, haut: 30, vie: 0.32, r: 2, frein: 3, couleurs: [clair, vif] });
    } else if (n === 'etoile') {
      this.flash(x, y, h, 17, vif, 0.22, 12);
      this.gerbe('etoile', 7, x, y, h, { v: 44, haut: 34, vie: 0.5, r: 2.8, poids: 70, couleurs: [clair, vif, '#ffe9a8'] });
    } else if (n === 'comete') {
      this.flash(x, y, h, 21, vif, 0.24, 13); this.onde(x, y, 17, vif, 0.32, 2.2);
      this.gerbe('filante', 6, x, y, h, { v: 130, haut: 75, vie: 0.27, r: 1.2, frein: 2.2, poids: 90, couleurs: [vif, clair] });
      this.gerbe('lueur', 8, x, y, h, { v: 48, haut: 34, vie: 0.42, r: 2.4, poids: 80, couleurs: [clair, vif] });
    } else if (n === 'follet') {   // la petite flamme se défait et monte
      this.flash(x, y, h, 15, vif, 0.24); this.flash(x, y, h, 7, clair, 0.16);
      this.gerbe('lueur', 7, x, y, h, { v: 26, haut: 42, vie: 0.55, r: 2.6, frein: 1.6, couleurs: [vif, clair, '#2fb487'] });
    } else {   // le feu d'un dragon
      const [flamme, , coeur, etincelle, suie] = FEUX[n];
      this.flash(x, y, h, 34, vif, 0.34); this.flash(x, y, h, 15, clair, 0.2); this.onde(x, y, 26, flamme, 0.42, 3);
      this.gerbe('lueur', 11, x, y, 6, { v: 34, haut: 46, vie: 0.6, r: 7, enfle: 4, couleurs: [vif, flamme, coeur] });
      this.gerbe('etoile', 7, x, y, h, { v: 50, haut: 52, vie: 0.7, r: 2.6, poids: 60, couleurs: [etincelle, clair] });
      this.grain('fumee', x, y, 10, { r: 8, enfle: 14, vie: 0.8, couleur: suie, force: 0.4, vh: 18 });
    }
  }

  /** Un effet du jeu vient de naître (coup, soin, boulet au sol) : ce qu'il ajoute à voir. Rend vrai s'il s'en charge en entier. */
  effet(fx) {
    const { x, y } = fx, civ = fx.civ, par = fx.par;
    if (fx.kind === 'soin') {
      const [clair, vif] = COULEURS[SOINS[civ] || 'soinEau'], s = fx.source, n = this.rendu.eauVive === false ? 8 : 15;
      this.onde(x, y + 12, 17, vif, 0.6, 2.4); this.flash(x, y + 8, 18, 24, vif, 0.5);
      for (let i = 0; i < n; i++) { const a = (i / n) * TOUR * 2, r = 11 - (i / n) * 5; this.grain(civ === 'mage' && i % 2 ? 'etoile' : 'lueur', x + Math.cos(a) * r, y + 8 + Math.sin(a) * r, (i / n) * 14, { vx: -Math.sin(a) * 20, vy: Math.cos(a) * 20, vh: 30 + Math.random() * 14, vie: 0.55 + (i / n) * 0.45, r: civ === 'mage' && i % 2 ? 2.8 : 2.6, couleur: i % 3 ? vif : clair, frein: 1.2, vire: 4 }); }
      if (s && !s.dead && s.player && s !== fx.cible) { const b = this.bout(s); this.rubans.push({ x: s.x + b.dx, y: s.y + b.dy, h: b.h, x2: x, y2: y + 8, h2: 18, couleur: vif, clair, vie: 0.45, max: 0.45 }); this.flash(s.x + b.dx, s.y + b.dy, b.h, 18, vif, 0.3, 11); }
      return true;
    }
    if (fx.kind === 'impact') {
      const r = fx.rayon;
      if (civ === 'mage' && !fx.naval) {
        const [clair, vif] = COULEURS.globe;
        this.flash(x, y, 12, r * 2.3, vif, 0.5); this.flash(x, y, 12, r * 1.1, clair, 0.28, r * 1.5); this.onde(x, y, r * 1.15, vif, 0.5, 5); this.onde(x, y, r * 0.75, clair, 0.34, 3);
        for (let i = 0; i < 6; i++) { const a = (i / 6) * TOUR + Math.random(); this.arcs.push({ x, y, h: 16, x2: x + Math.cos(a) * r, y2: y + Math.sin(a) * r, h2: 0, vie: 0.2 + Math.random() * 0.2, max: 0.4, graine: Math.random() * 90 }); }
        this.gerbe('filante', 16, x, y, 10, { v: 190, haut: 150, vie: 0.4, r: 1.7, frein: 2, poids: 150, couleurs: [vif, '#7fdcff', clair] });
        this.gerbe('fumee', 7, x, y, 5, { v: 30, haut: 26, vie: 1.1, r: 7, enfle: 16, frein: 2, force: 0.34, couleurs: ['#7fb8d2', '#8f9fd0', '#c4dbe6'] });
        this.gerbe('lueur', 14, x, y, 8, { v: 80, haut: 70, vie: 0.6, r: 3.4, poids: 130, couleurs: [clair, vif] }); this.gerbe('etoile', 6, x, y, 8, { v: 50, haut: 80, vie: 0.8, r: 3, poids: 90, couleurs: [clair, '#ffe9a8'] });
      } else if (civ === 'boreen' && !fx.naval) {   // le bloc de glace vole en éclats
        this.onde(x, y, r * 1.1, '#e6f4ff', 0.45, 4, false); this.flash(x, y, 8, r * 0.9, '#a9dcff', 0.18);
        this.gerbe('fumee', 8, x, y, 3, { v: 40, haut: 24, vie: 0.9, r: 6, enfle: 14, frein: 2.2, force: 0.5, couleurs: ['#e9f5ff', '#cfe3f2', '#ffffff'] });
        this.gerbe('eclat', 15, x, y, 5, { v: 92, haut: 105, vie: 0.8, r: 2.3, poids: 215, couleurs: ['#bfe3f7', '#8cc3e4', '#f4fcff'] });
      } else if (civ === 'mort' && !fx.naval) {   // le crâne éclate : des os, et le feu vert qui se répand au sol
        const [clair, vif] = COULEURS.feuVert;
        this.flash(x, y, 8, r * 1.5, vif, 0.36); this.flash(x, y, 8, r * 0.7, clair, 0.18); this.onde(x, y, r * 1.1, vif, 0.45, 3.4);
        this.gerbe('lueur', 11, x, y, 4, { v: 46, haut: 44, vie: 0.65, r: 6, enfle: 3, frein: 1.8, couleurs: [vif, FEUX.feuVert[0], FEUX.feuVert[2]] });
        this.gerbe('fumee', 6, x, y, 4, { v: 34, haut: 26, vie: 0.9, r: 6, enfle: 13, frein: 2.2, force: 0.42, couleurs: ['#59645a', '#3f4a43', '#8b8f7e'] });
        this.gerbe('eclat', 11, x, y, 5, { v: 78, haut: 96, vie: 0.8, r: 1.9, poids: 210, couleurs: ['#e6dcc2', '#b9ac8d', '#f6f0de'] });
      } else {
        this.onde(x, y, r * 1.1, '#d8c39c', 0.45, 4, false);
        this.gerbe('fumee', 9, x, y, 3, { v: 44, haut: 22, vie: 0.8, r: 6, enfle: 13, frein: 2.4, force: 0.5, couleurs: ['#b9a684', '#a08d6c', '#cdbd9d'] });
        this.gerbe('eclat', 10, x, y, 4, { v: 70, haut: 90, vie: 0.75, r: 1.8, poids: 210, couleurs: ['#857c6d', '#5f584d', '#a79c88'] });
      }
      return true;
    }
    if (fx.kind === 'eclair') { this.flash(fx.x2, fx.y2, 6, 18, COULEURS.eclair[1], 0.22, 11); this.gerbe('lueur', 4, fx.x2, fx.y2, 6, { v: 40, haut: 34, vie: 0.3, r: 1.9, poids: 110, couleurs: COULEURS.eclair }); return false; }
    if (fx.kind === 'brule') {   // le souffle en ligne passe sur quelqu'un
      this.flash(x, y, 10, 17, SOUFFLES.feuPerle[2], 0.3);
      this.gerbe('flamme', 6, x, y, 3, { v: 22, haut: 38, vie: 0.6, r: 3.4, enfle: 7, frein: 2, poids: -30, couleurs: ['feuPerle'] });
      return true;
    }
    if (fx.kind !== 'hit') return false;
    if (fx.sabre !== undefined) this.flashs.length < 60 && this.taillades.push({ x, y, angle: fx.sabre, vie: 0.26, max: 0.26 });
    const lourd = par === 'ram' || (par === 'hydra' && (civ === 'orque' || civ === 'boreen')) || (par === 'champion' && civ === 'mage');
    if (par === 'sapeur' && civ === 'orque') {   // la charge de l'artificier
      this.flash(x, y, 12, 34, '#ff8a2a', 0.26); this.flash(x, y, 12, 15, '#fff0c0', 0.16, 16);
      this.gerbe('filante', 12, x, y, 9, { v: 165, haut: 130, vie: 0.36, r: 1.6, frein: 2, poids: 160, couleurs: ['#ffb347', '#ff7a1c', '#ffe3a0'] });
      this.gerbe('lueur', 7, x, y, 8, { v: 40, haut: 40, vie: 0.35, r: 6, couleurs: ['#ff9a38', '#ff5a1c'] }); this.gerbe('fumee', 6, x, y, 8, { v: 26, haut: 30, vie: 0.9, r: 6, enfle: 14, frein: 1.8, force: 0.55, couleurs: ['#3c3733', '#5a524b'] });
      this.gerbe('eclat', 6, x, y, 8, { v: 70, haut: 70, vie: 0.6, r: 1.6, poids: 200, couleurs: ['#8a7a60', '#5f5342'] });
    } else if (par === 'sapeur' && civ === 'mage') {   // la fiole de l'alchimiste
      this.flash(x, y, 12, 26, '#b45cff', 0.3); this.flash(x, y, 12, 11, '#d9fff2', 0.18, 11);
      this.gerbe('fumee', 8, x, y, 7, { v: 28, haut: 30, vie: 1, r: 5, enfle: 13, frein: 1.7, force: 0.5, couleurs: ['#8d4ed6', '#2fb6a8', '#c65fb8'] }); this.gerbe('etoile', 6, x, y, 10, { v: 44, haut: 50, vie: 0.6, r: 2.5, poids: 80, couleurs: ['#d9fff2', '#e3b4ff', '#ffe39a'] });
    } else if (par === 'sapeur' && civ === 'mort') {   // la faux du spectre : un souffle froid
      this.flash(x, y, 12, 15, '#52e0a4', 0.24); this.gerbe('fumee', 4, x, y, 9, { v: 20, haut: 26, vie: 0.7, r: 3.6, enfle: 9, frein: 1.8, force: 0.4, couleurs: ['#bfeedb', '#7fc9ae'] });
      this.gerbe('lueur', 4, x, y, 10, { v: 34, haut: 40, vie: 0.4, r: 2, frein: 1.4, couleurs: ['#52e0a4', '#eefff6'] });
    } else if (lourd) {
      this.onde(x, y + 6, par === 'ram' ? 18 : 26, '#d8c8a4', 0.4, 3.4, false);
      this.gerbe('fumee', 5, x, y + 6, 2, { v: 38, haut: 14, vie: 0.6, r: 4.5, enfle: 11, frein: 2.4, force: 0.45, couleurs: ['#b9a684', '#cdbd9d'] }); this.gerbe('eclat', 6, x, y, 5, { v: 52, haut: 66, vie: 0.55, r: 1.5, poids: 200, couleurs: par === 'ram' ? ['#8a6238', '#b98d58'] : ['#857c6d', '#5f584d'] });
      if (civ === 'mage') this.flash(x, y, 10, 20, COULEURS.globe[1], 0.24, 12);
      if (civ === 'boreen' && par === 'hydra') this.gerbe('eclat', 7, x, y, 8, { v: 60, haut: 72, vie: 0.6, r: 1.9, poids: 200, couleurs: ['#bfe3f7', '#8cc3e4', '#f4fcff'] });
    } else { this.flash(x, y, 10, 8, '#ffd98a', 0.14, 7); this.gerbe('lueur', 3, x, y, 10, { v: 46, haut: 24, vie: 0.22, r: 1.5, poids: 120, couleurs: ['#ffe9b0'] }); }
    return true;
  }

  // --- Le dessin -------------------------------------------------------------------------

  /** Sous les troupes : l'ombre des pierres, la lumière que la magie jette par terre. */
  dessinerSous(ctx, P) {
    const w = this.monde;
    if (!w) return;
    eclat = this.a360 ? 0.72 : 1;
    ctx.save();
    for (const [p, v] of this.vols) {
      if (enLumiere(v.nature) || v.nature === 'trait' || v.nature === 'balle' || !w.isVisible(p.x, p.y)) continue;
      const a = this.place(p, v), s = P(a.x, a.y, 0);
      if (!s) continue;
      const r = (v.nature === 'roc' || v.nature === 'glace' || v.nature === 'crane' ? 5 : 2.6) * s.k;
      ctx.globalAlpha = 0.26; ctx.fillStyle = '#000000'; ctx.beginPath(); ctx.ellipse(s.x, s.y, r, r * 0.55, 0, 0, TOUR); ctx.fill();
    }
    ctx.globalCompositeOperation = 'lighter';
    for (const [p, v] of this.vols) {
      if (!enLumiere(v.nature) || v.jet || !w.isVisible(p.x, p.y)) continue;
      const a = this.place(p, v), s = P(a.x, a.y, 0), r = v.nature === 'globe' ? 44 : v.nature in FEUX ? 34 : v.nature === 'follet' ? 17 : 22;
      if (s) lueur(ctx, s.x, s.y, r * s.k, COULEURS[v.nature][1], 0.34, 0.62);
    }
    // (La lumière du jet sur l'herbe : une flammèche sur cinq suffit.)
    this.grains.forEach((g, i) => { if (g.genre !== 'flamme' || i % 5) return; const s = P(g.x, g.y, 0); if (s) lueur(ctx, s.x, s.y, 30 * s.k, SOUFFLES[g.couleur][2], (0.2 * g.vie) / g.max, 0.62); });
    for (const c of this.charges) { const s = P(c.sol.x, c.sol.y + 4, 0); if (s) lueur(ctx, s.x, s.y, (16 + 12 * c.f) * c.gros * s.k, COULEURS[c.sort][1], 0.36 * c.f, 0.62); }
    for (const f of this.flashs) if (f.r > 12) { const s = P(f.x, f.y, 0); if (s) lueur(ctx, s.x, s.y, f.r * 1.5 * s.k, f.couleur, (0.4 * f.vie) / f.max, 0.62); }
    for (const o of this.ondes) this.dessinerOnde(ctx, P, o);
    ctx.restore();
  }

  dessinerOnde(ctx, P, o) {
    const t = 1 - o.vie / o.max, r = o.r * (0.18 + 0.82 * (1 - (1 - t) ** 2));
    ctx.globalCompositeOperation = o.lumiere ? 'lighter' : 'source-over';
    ctx.strokeStyle = o.couleur;
    const pts = [];
    for (let i = 0; i < 26; i++) { const a = (i / 26) * TOUR, q = P(o.x + Math.cos(a) * r, o.y + Math.sin(a) * r * (this.a360 ? 1 : 0.72), 0); if (!q) return; pts.push(q); }
    for (const [g, f] of o.lumiere ? [[3, 0.22], [1, 0.9]] : [[2, 0.2], [1, 0.4]]) { ctx.globalAlpha = f * (1 - t); ctx.lineWidth = o.gras * g * (1 - t * 0.7) * pts[0].k; ctx.beginPath(); pts.forEach((q, i) => (i ? ctx.lineTo(q.x, q.y) : ctx.moveTo(q.x, q.y))); ctx.closePath(); ctx.stroke(); }
  }

  /** Par-dessus les troupes : ce qui vole, ce qui brille, ce qui éclate. */
  dessiner(ctx, P) {
    const w = this.monde;
    if (!w) return;
    eclat = this.a360 ? 0.72 : 1;
    ctx.save();
    for (const g of this.grains) if (g.genre === 'fumee' || g.genre === 'eclat') this.dessinerGrain(ctx, P, g);
    for (const [p, v] of this.vols) if (!enLumiere(v.nature) && w.isVisible(p.x, p.y)) this.dessinerMatiere(ctx, P, p, v);
    for (const g of this.grains) if (g.genre === 'flamme') this.dessinerFlamme(ctx, P, g);
    ctx.globalCompositeOperation = 'lighter';
    for (const g of this.grains) if (g.genre === 'flamme') this.dessinerFlamme(ctx, P, g, true);
    for (const g of this.grains) if (g.genre === 'lueur' || g.genre === 'etoile' || g.genre === 'filante') this.dessinerGrain(ctx, P, g);
    for (const r of this.rubans) this.dessinerRuban(ctx, P, r);
    for (const c of this.taillades) this.dessinerTaillade(ctx, P, c);
    for (const [p, v] of this.vols) if (enLumiere(v.nature) && !v.jet && w.isVisible(p.x, p.y)) this.dessinerMagie(ctx, P, p, v);
    for (const c of this.charges) this.dessinerCharge(ctx, P, c);
    for (const a of this.arcs) { const s = P(a.x, a.y, a.h), t = P(a.x2, a.y2, a.h2); if (s && t) { ctx.globalAlpha = 1; dessinerEclair(ctx, s.x, s.y, t.x, t.y, clamp(a.vie / a.max, 0, 1), 0.62 * s.k, a.graine); } }
    for (const f of this.flashs) {
      const s = P(f.x, f.y, f.h), t = f.vie / f.max;
      if (!s) continue;
      braise(ctx, s.x, s.y, f.r * (1.25 - 0.4 * t) * s.k, f.couleur, t);
      if (f.astre) { ctx.globalAlpha = t; ctx.fillStyle = '#ffffff'; etoile(ctx, s.x, s.y, f.astre * (0.6 + 0.7 * (1 - t)) * s.k, 0.2, 0.09); }
    }
    ctx.restore();
  }

  /** Une flammèche : son corps d'abord, la pointe dans le sens de sa course ; puis (`coeur`) sa lumière, tant qu'elle est jeune. */
  dessinerFlamme(ctx, P, g, coeur = false) {
    const s = P(g.x, g.y, g.h), age = 1 - g.vie / g.max, C = SOUFFLES[g.couleur];
    if (!s) return;
    if (coeur) { if (age < 0.55) lueur(ctx, s.x, s.y, (g.r + g.enfle * age) * 0.9 * s.k, C[age < 0.2 ? 0 : 1], 0.55 * (1 - age / 0.55)); return; }
    const r = (g.r + g.enfle * Math.sqrt(age)) * (1 - 0.45 * age ** 4) * s.k, z = P(g.x - g.vx * 0.03, g.y - g.vy * 0.03, g.h - g.vh * 0.03) || s, i = age < 0.16 ? 0 : age < 0.5 ? 1 : age < 0.76 ? 2 : age < 0.9 ? 3 : 4;
    ctx.save(); ctx.translate(s.x, s.y); ctx.rotate(Math.atan2(s.y - z.y, s.x - z.x) + Math.PI / 2 + Math.sin(g.tour) * 0.35);
    ctx.globalAlpha = Math.min(1, (g.vie / g.max) * 2) * (i === 4 ? 0.4 : 0.85) * eclat;
    ctx.drawImage(flammeche(C[i], Math.floor(g.tour * 7) % 3), -r, -r * 1.75, r * 2, r * 3); ctx.restore();
  }

  dessinerGrain(ctx, P, g) {
    const s = P(g.x, g.y, g.h), t = g.vie / g.max;
    if (!s) return;
    const r = (g.r + g.enfle * (1 - t)) * s.k;
    if (g.genre === 'filante') {   // une étincelle étirée le long de sa course, de plus en plus fine
      const q = Math.min(g.max - g.vie, 0.17) * (0.45 + 0.55 * t), a = P(g.x - g.vx * q, g.y - g.vy * q, g.h - g.vh * q);
      if (!a) return;
      const dx = s.x - a.x, dy = s.y - a.y, l = Math.hypot(dx, dy) || 1;
      const pointe = (w, c, f, d) => { const px = (-dy / l) * w, py = (dx / l) * w; ctx.globalAlpha = f; ctx.fillStyle = c; ctx.beginPath(); ctx.moveTo(a.x + dx * d, a.y + dy * d); ctx.lineTo(s.x + px, s.y + py); ctx.lineTo(s.x + (dx / l) * w * 2, s.y + (dy / l) * w * 2); ctx.lineTo(s.x - px, s.y - py); ctx.closePath(); ctx.fill(); };
      ctx.globalCompositeOperation = 'source-over'; pointe(r, g.couleur, Math.min(1, t * 1.8) * g.force, 0);
      ctx.globalCompositeOperation = 'lighter'; pointe(r * 0.5, '#ffffff', Math.min(1, t * 1.6), 0.35);
    } else if (g.genre === 'lueur') lueur(ctx, s.x, s.y, r * (0.5 + 0.5 * t) * 1.7, g.couleur, t * g.force);
    else if (g.genre === 'fumee') lueur(ctx, s.x, s.y, r, g.couleur, Math.min(1, t * 1.6) * g.force, 0.9, false);
    else {
      ctx.globalAlpha = Math.min(1, t * 2) * g.force; ctx.fillStyle = g.couleur;
      if (g.genre === 'etoile') etoile(ctx, s.x, s.y, r * 1.5 * (0.4 + 0.6 * t), g.tour, 0.24);
      else { const c = Math.cos(g.tour) * r, d = Math.sin(g.tour) * r; ctx.beginPath(); ctx.moveTo(s.x + c, s.y + d); ctx.lineTo(s.x - d * 0.7, s.y + c * 0.7); ctx.lineTo(s.x - c, s.y - d); ctx.lineTo(s.x + d * 0.7, s.y - c * 0.7); ctx.closePath(); ctx.fill(); }
    }
  }

  /** Le premier coup d'un sabre : un trait de lumière en arc, qui file de l'épaule à la hanche et s'éteint. */
  dessinerTaillade(ctx, P, c) {
    const u = 1 - c.vie / c.max, fin = Math.min(1, u / 0.45), debut = clamp((u - 0.35) / 0.65, 0, 1), d = c.angle, pts = [];
    for (let i = 0; i <= 10; i++) {
      const s = lerp(debut, fin, i / 10), a = d + (s - 0.5) * 2.1, q = P(c.x + Math.cos(a) * 15 - Math.cos(d) * 11, c.y + Math.sin(a) * 15 - Math.sin(d) * 11, 34 - 27 * s);
      if (!q) return;
      pts.push(q);
    }
    ctx.globalCompositeOperation = 'source-over'; ctx.fillStyle = '#ffffff'; ctx.globalAlpha = 0.92 * (1 - u * u);
    const g = (sens) => pts.map((q, i) => { const a = pts[Math.max(0, i - 1)], b = pts[Math.min(10, i + 1)], l = Math.hypot(b.x - a.x, b.y - a.y) || 1, e = 1.5 * q.k * Math.sin((i / 10) * Math.PI) * sens; return [q.x - ((b.y - a.y) / l) * e, q.y + ((b.x - a.x) / l) * e]; });
    ctx.beginPath(); for (const [x, y] of [...g(1), ...g(-1).reverse()]) ctx.lineTo(x, y); ctx.closePath(); ctx.fill();
  }

  dessinerMatiere(ctx, P, p, v) {
    const n = v.nature, o = this.place(p, v), b = P(o.x, o.y, o.h);
    if (!b) return;
    if (n === 'trait') {
      const z = this.place(p, v, 12), a = P(z.x, z.y, z.h);
      if (!a) return;
      ctx.globalAlpha = 1; ctx.strokeStyle = '#f5e6c8'; ctx.lineWidth = mince(2, b.k, a, b); ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
      return;
    }
    if (n === 'balle') {   // un trait plus court et plus vif que la flèche
      const z = this.place(p, v, 9), a = P(z.x, z.y, z.h);
      if (!a) return;
      ctx.globalAlpha = 0.95; ctx.strokeStyle = '#fff0cf'; ctx.lineWidth = mince(1.7, b.k, a, b); ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
      return;
    }
    if (n === 'shuriken') {   // l'étoile de fer du ninja, qui tourne vite
      const tour = p.travel * 0.16 + v.graine;
      ctx.globalAlpha = 1; ctx.fillStyle = '#14181d'; etoile(ctx, b.x, b.y, 4 * b.k, tour, 0.38); ctx.fillStyle = '#c9d2da'; etoile(ctx, b.x, b.y, 2.9 * b.k, tour, 0.32);
      return;
    }
    if (n === 'javelot') {   // la hampe, puis le fer
      const z = this.place(p, v, 21), m = this.place(p, v, 5), a = P(z.x, z.y, z.h), c = P(m.x, m.y, m.h);
      if (!a || !c) return;
      ctx.globalAlpha = 1; ctx.lineCap = 'round';
      for (const [t, w, u] of [['#2b1c10', 3, c], ['#a87c4c', 1.7, c]]) { ctx.strokeStyle = t; ctx.lineWidth = mince(w, b.k, a, b); ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(u.x, u.y); ctx.stroke(); }
      ctx.lineCap = 'butt'; ctx.strokeStyle = '#e4e9ee'; ctx.lineWidth = mince(2.6, b.k, a, b); ctx.beginPath(); ctx.moveTo(c.x, c.y); ctx.lineTo(b.x, b.y); ctx.stroke();
      return;
    }
    if (n === 'hache') {   // elle tourne sur elle-même, le fer en avant
      const z = this.place(p, v, 6), a = P(z.x, z.y, z.h);
      if (!a) return;
      const sens = b.x < a.x ? -1 : 1;
      ctx.save(); ctx.translate(b.x, b.y); ctx.scale(sens * b.k * 0.92, b.k * 0.92); ctx.rotate(p.travel * 0.085 + v.graine);
      ctx.globalAlpha = 1; ctx.lineCap = 'round';
      for (const [t, w] of [['#2b1c10', 3.2], ['#9a6b3c', 1.8]]) { ctx.strokeStyle = t; ctx.lineWidth = w; ctx.beginPath(); ctx.moveTo(0, 8); ctx.lineTo(0, -8); ctx.stroke(); }
      const fer = (e) => { ctx.beginPath(); ctx.moveTo(-1 - e, -8 - e); ctx.lineTo(2, -8 - e); ctx.quadraticCurveTo(6, -8.4 - e, 8.6 + e, -10 - e); ctx.quadraticCurveTo(10 + e, -4, 7.4 + e, 2.4 + e); ctx.quadraticCurveTo(5, -2 + e, 1.6, -3 + e); ctx.lineTo(-1 - e, -3 + e); ctx.closePath(); ctx.fill(); };
      ctx.fillStyle = '#20262c'; fer(0.8); ctx.fillStyle = '#b9c2ca'; fer(0); ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(8.5, -9.4); ctx.quadraticCurveTo(9.7, -4, 7.2, 1.8); ctx.stroke();
      ctx.restore();
      return;
    }
    if (n === 'crane') {   // un crâne qui culbute dans son feu
      const r = 5.4 * b.k;
      ctx.globalCompositeOperation = 'lighter'; braise(ctx, b.x, b.y - r * 0.4, 15 * b.k, COULEURS.feuVert[1], 0.8); ctx.globalCompositeOperation = 'source-over';
      ctx.save(); ctx.translate(b.x, b.y); ctx.rotate(p.travel * 0.045 + v.graine); ctx.globalAlpha = 1;
      const os = (c, e) => { ctx.fillStyle = c; ctx.beginPath(); ctx.arc(0, -r * 0.18, r * (0.86 + e), 0, TOUR); ctx.fill(); ctx.fillRect(-r * (0.46 + e), r * 0.3, r * (0.92 + e * 2), r * (0.72 + e)); };
      os('#3a3226', 0.16); os('#d9cdae', 0); ctx.fillStyle = '#f8f1dc'; ctx.beginPath(); ctx.arc(-r * 0.2, -r * 0.44, r * 0.42, 0, TOUR); ctx.fill();
      ctx.fillStyle = '#1d2a20'; for (const d of [-1, 1]) { ctx.beginPath(); ctx.arc(d * r * 0.34, r * 0.02, r * 0.24, 0, TOUR); ctx.fill(); }
      ctx.restore();
      return;
    }
    const glace = n === 'glace', roc = n === 'roc' || glace, r = (glace ? 6 : roc ? 5 : 2.5) * b.k, tour = p.travel * 0.06 + v.graine;
    ctx.globalAlpha = 1;
    const caillou = (r_, dx, dy) => { ctx.beginPath(); for (let i = 0; i < 7; i++) { const a = tour + (i / 7) * TOUR, q = r_ * (0.82 + 0.3 * alea(v.graine + i)); ctx.lineTo(b.x + dx + Math.cos(a) * q, b.y + dy + Math.sin(a) * q); } ctx.closePath(); ctx.fill(); };
    const [bord, corps, jour] = glace ? ['#3f7fa6', '#9fd3ee', '#f2fbff'] : ['#2f2a24', '#6a6256', '#a2988a'];
    ctx.fillStyle = bord; caillou(r * 1.18, 0, 0); ctx.fillStyle = corps; caillou(r, 0, 0); ctx.fillStyle = jour; caillou(r * 0.55, -r * 0.24, -r * 0.3);
  }

  dessinerMagie(ctx, P, p, v) {
    const n = v.nature, [clair, vif] = COULEURS[n], o = this.place(p, v), b = P(o.x, o.y, o.h), h = this.horloge;
    if (!b) return;
    const k = b.k, trainee = (l) => { const z = this.place(p, v, Math.min(l, p.travel + 4)); return P(z.x, z.y, z.h); };
    const pinceau = (l, larg, c, force) => {   // une traînée qui s'effile
      const a = trainee(l);
      if (!a) return;
      const dx = b.x - a.x, dy = b.y - a.y, d = Math.hypot(dx, dy) || 1, w = larg * k;
      ctx.globalCompositeOperation = c === vif ? 'source-over' : 'lighter'; ctx.globalAlpha = force; ctx.fillStyle = c; ctx.beginPath(); ctx.moveTo(b.x - (dy / d) * w, b.y + (dx / d) * w); ctx.lineTo(a.x, a.y); ctx.lineTo(b.x + (dy / d) * w, b.y - (dx / d) * w); ctx.closePath(); ctx.fill(); ctx.globalCompositeOperation = 'lighter';
    };
    if (n === 'eclair') {
      const a = trainee(34);
      if (a) { ctx.globalAlpha = 1; dessinerEclair(ctx, a.x, a.y, b.x, b.y, 1, 0.75 * k, v.graine + Math.floor(h * 28)); }
      braise(ctx, b.x, b.y, 14 * k, vif, 0.95); lueur(ctx, b.x, b.y, 6 * k, clair, 1);
    } else if (n === 'rayon') {
      pinceau(74, 3.6, vif, 0.4); pinceau(62, 1.7, '#ffe9a8', 0.8); pinceau(48, 0.8, '#ffffff', 1);
      braise(ctx, b.x, b.y, 13 * k, vif, 0.9); ctx.globalAlpha = 1; ctx.fillStyle = '#ffffff'; etoile(ctx, b.x, b.y, 6.5 * k, h * 5, 0.16);
    } else if (n === 'etoile') {
      braise(ctx, b.x, b.y, 12 * k, vif, 0.95); ctx.globalAlpha = 1; ctx.fillStyle = clair; etoile(ctx, b.x, b.y, 6.4 * k, h * 9 + v.graine, 0.36);
    } else if (n === 'comete') {
      pinceau(40, 4, vif, 0.42); pinceau(28, 2, clair, 0.6); braise(ctx, b.x, b.y, 14 * k, vif, 1); lueur(ctx, b.x, b.y, 6 * k, clair, 1);
    } else if (n === 'follet') {   // une petite flamme qui danse, sa pointe derrière elle
      const a = trainee(15), bat = 1 + 0.14 * Math.sin(h * 27 + v.graine);
      pinceau(24, 2.6, vif, 0.4); braise(ctx, b.x, b.y, 11 * k * bat, vif, 0.95);
      if (a) lueur(ctx, lerp(b.x, a.x, 0.5) + Math.sin(h * 19 + v.graine) * 2 * k, lerp(b.y, a.y, 0.5) - 1.5 * k, 5 * k, vif, 0.7);
      lueur(ctx, b.x, b.y, 5.4 * k * bat, clair, 1);
    } else if (n in FEUX) {
      for (let i = 0; i < 4; i++) { const a = trainee(i * 9), j = Math.sin(h * 31 + i * 2 + v.graine) * 2.2 * k; if (a) braise(ctx, a.x + j, a.y - j * 0.6, (17 - i * 2.6) * k, i % 2 ? FEUX[n][1] : vif, 0.85 - i * 0.15); }
      lueur(ctx, b.x, b.y, 9 * k, clair, 1); ctx.globalAlpha = 0.9; ctx.fillStyle = FEUX[n][3]; etoile(ctx, b.x, b.y, 5 * k, h * 7, 0.3);
    } else {   // le globe du canon astral
      const bat = 1 + 0.08 * Math.sin(h * 22);
      pinceau(46, 7, vif, 0.3); braise(ctx, b.x, b.y, 30 * k * bat, vif, 0.95); lueur(ctx, b.x, b.y, 14 * k, clair, 1);
      ctx.globalAlpha = 0.85; ctx.strokeStyle = clair; ctx.lineWidth = 1.2 * k;
      // Un anneau, comme celui d'une planète, et trois étoiles qui le suivent.
      ctx.beginPath(); ctx.ellipse(b.x, b.y, 14 * k, 4.6 * k, -0.42, 0, TOUR); ctx.stroke();
      ctx.fillStyle = '#fff2c0';
      for (let i = 0; i < 3; i++) { const a = h * 9 + (i * TOUR) / 3, u = Math.cos(a) * 14 * k, w = Math.sin(a) * 4.6 * k; etoile(ctx, b.x + u * 0.913 + w * 0.408, b.y - u * 0.408 + w * 0.913, 3.6 * k, h * 5, 0.22); }
    }
  }

  dessinerCharge(ctx, P, c) {
    const s = P(c.x, c.y, c.h), [clair, vif] = COULEURS[c.sort], h = this.horloge;
    if (!s) return;
    if (c.sort in SOUFFLES) { const r = (3 + 8 * c.f) * s.k * (1 + 0.15 * Math.sin(h * 40)); braise(ctx, s.x, s.y, r, vif, 0.3 + 0.5 * c.f); lueur(ctx, s.x, s.y, r * 0.45, clair, c.f); return; }   // (le feu qui couve dans la gueule)
    const k = s.k * c.gros, f = c.f, bat = 1 + 0.12 * Math.sin(h * 40);
    braise(ctx, s.x, s.y, (6 + 14 * f) * k * bat, vif, 0.35 + 0.65 * f); lueur(ctx, s.x, s.y, (2 + 5.5 * f) * k, clair, 0.4 + 0.6 * f);
    ctx.globalAlpha = f; ctx.fillStyle = '#ffffff'; etoile(ctx, s.x, s.y, (3 + 8 * f) * k, 0.2 + h * 1.6, 0.12);
    if (c.sort === 'eclair' && f > 0.35) for (let i = 0; i < 2; i++) { const a = alea(Math.floor(h * 22) + i * 7 + c.sol.id) * TOUR, r = (8 + 6 * f) * k; dessinerEclair(ctx, s.x, s.y, s.x + Math.cos(a) * r, s.y + Math.sin(a) * r, 0.75 * f, 0.42 * k, Math.floor(h * 22) + i); }
  }

  /** Le lien de lumière entre la soigneuse et son blessé. */
  dessinerRuban(ctx, P, r) {
    const t = 1 - r.vie / r.max, pts = [];
    for (let i = 0; i <= 14; i++) { const q = i / 14, m = Math.sin(q * Math.PI), s = P(lerp(r.x, r.x2, q), lerp(r.y, r.y2, q), lerp(r.h, r.h2, q) + m * 13 + Math.sin(q * 9 + t * 11) * 2.2 * m); if (!s) return; pts.push(s); }
    ctx.lineCap = 'round';
    for (const [c, w, a] of [[r.couleur, 5, 0.3], [r.couleur, 2.4, 0.6], [r.clair, 0.9, 1]]) { ctx.globalCompositeOperation = c === r.couleur ? 'source-over' : 'lighter'; ctx.globalAlpha = a * (1 - t); ctx.strokeStyle = c; ctx.lineWidth = w * pts[0].k; ctx.beginPath(); pts.forEach((q, i) => (i ? ctx.lineTo(q.x, q.y) : ctx.moveTo(q.x, q.y))); ctx.stroke(); }
    ctx.globalCompositeOperation = 'lighter';
    const z = pts[Math.min(14, Math.floor(t * 1.5 * 14))]; lueur(ctx, z.x, z.y, 9 * z.k, r.clair, 1 - t);
  }
}

/** Le point (x, y, h) dans la vue classique, dont la toile est déjà réglée en pixels monde. */
export const versVueClassique = (x, y, h) => ({ x, y: y - h * DEBOUT, k: 1 });
