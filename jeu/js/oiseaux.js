// ---------------------------------------------------------------------------
// Les petits oiseaux du décor : des moineaux qui picorent en sautillant et s'envolent quand on approche, des hirondelles qui
// passent au-dessus de la carte, des mouettes au-dessus des bancs de poissons. Rien ici ne touche à la partie : ni sauvegarde,
// ni tirage de la carte. Les deux vues lisent la même liste ; la classique la peint ici, l'autre dans js/oiseaux360.js.
// ---------------------------------------------------------------------------

import { TILE } from './config.js';
import { TERRAIN } from './map.js';
import { alea } from './rendu-mer.js';
import { spriteDe } from './sprites.js';

const TOUR = Math.PI * 2;
/** Ce qu'un mètre de hauteur monte à l'écran, vu de 40° ; et où tombe l'ombre d'un oiseau à cette hauteur (soleil de js/vue360-matieres.js). */
const MONTE = 0.766;
export const OMBRE_X = 0.5, OMBRE_Y = 0.06;
/** La planche (atelier-blender/scripts/oiseaux.py) : 16 caps en colonnes ; par espèce, 8 battements, le vol plané, debout, le bec au sol. */
export const CAPS_OISEAU = 16, RANGS_OISEAU = 11, PLANE = 8, DEBOUT = 9, PICORE = 10;
/** Moineau, hirondelle, mouette : envergure en pixels monde, battements par seconde, part du temps passée à planer. */
export const ESPECES = [
  { nom: 'moineau', envergure: 15, cadence: 6.5, plane: 0.18 },
  { nom: 'hirondelle', envergure: 18, cadence: 5, plane: 0.5 },
  { nom: 'mouette', envergure: 30, cadence: 2.3, plane: 0.66 },
];
/** À cette distance (pixels monde), une troupe fait s'envoler un groupe posé. */
export const PEUR = 58;
const VITESSE = 92, borne = (v, a, b) => Math.max(a, Math.min(b, v));

export class Oiseaux {
  constructor(monde) {
    this.monde = monde; this.t = null; this.tirage = 0; this.guet = 0;
    this.graine = ((monde.seed || 1) % 9973) + 1;
    this.passages = []; this.prochain = 5; this.liste = [];
    this.perchoirs = this.chercherPerchoirs();
    this.groupes = [];
    const n = this.perchoirs.length ? borne(Math.round(monde.map.w * monde.map.h / 700), 3, 8) : 0;
    // Un groupe sur deux près du village du joueur, les autres au hasard de la carte.
    const pres = this.perchoirs.filter((p) => p.pres), loin = this.perchoirs.filter((p) => !p.pres);
    for (let i = 0; i < n; i++) { const l = (i % 2 ? loin : pres).splice(0, 1)[0] || loin.shift() || pres.shift(); if (l) this.groupes.push(this.poserGroupe(i, l)); }
  }

  hasard() { return alea(this.graine, ++this.tirage, 3); }

  /** Cette case est-elle de l'herbe où rien ne pousse ni ne se bâtit ? */
  libre(x, y) { const { map } = this.monde; return map.isWalkable(x, y) && !map.resources.has(y * map.w + x) && map.terrain[y * map.w + x] <= TERRAIN.GRASS_DARK; }

  /** De l'herbe libre, d'abord autour du village du joueur : c'est là qu'on regarde. */
  chercherPerchoirs() {
    const { map, buildings, humanIndex } = this.monde, chez = buildings.find((b) => b.playerIndex === humanIndex && b.type === 'towncenter'), l = [];
    for (let i = 0; i < 900 && l.length < 48; i++) {
      const pres = chez && i % 2 === 0, a = this.hasard() * TOUR, r = 5 + 8 * this.hasard();
      const x = Math.floor(pres ? chez.tx + Math.cos(a) * r : 2 + this.hasard() * (map.w - 4)), y = Math.floor(pres ? chez.ty + Math.sin(a) * r : 2 + this.hasard() * (map.h - 4));
      if (x < 2 || y < 2 || x > map.w - 3 || y > map.h - 3 || !this.libre(x, y) || !this.libre(x + 1, y) || !this.libre(x, y + 1)) continue;
      if (l.some((p) => Math.hypot(p.x / TILE - x, p.y / TILE - y) < 3)) continue;
      l.push({ x: (x + 0.5) * TILE, y: (y + 0.5) * TILE, tx: x, ty: y, pres: chez ? Math.hypot(x - chez.tx, y - chez.ty) < 14 : false });
    }
    return l;
  }

  poserGroupe(i, lieu) {
    const n = 4 + Math.floor(alea(this.graine, i, 11) * 4);
    return {
      lieu, envol: 14 + 30 * alea(this.graine, i, 12), oiseaux: Array.from({ length: n }, (_, k) => {
        const a = (k / n) * TOUR + alea(i, k, 1), r = 7 + 15 * alea(i, k, 2);
        return { x: lieu.x + Math.cos(a) * r, y: lieu.y + Math.sin(a) * r, h: 0, cap: a * 3, geste: DEBOUT, suite: alea(i, k, 3) * 2, saut: null, vol: null, phase: k, taille: 0.88 + 0.24 * alea(i, k, 4) };
      }),
    };
  }

  /** `vue` : ce qui se voit, en pixels monde ; `voit(u)` : le joueur voit-il cette unité ? (un envol ne trahit pas un ennemi caché) */
  avancer(t, vue, voit = () => true) {
    const dt = this.t === null ? 0 : borne(t - this.t, 0, 0.1);
    this.t = t;
    if (dt > 0) {
      this.guet -= dt;
      const troupes = this.guet <= 0 ? this.monde.units.filter((u) => !u.dead && !u.isAnimal && voit(u)) : null;
      if (troupes) this.guet = 0.2;
      for (const g of this.groupes) this.vivre(g, dt, troupes);
      this.passer(dt, vue);
    }
    this.recenser(t);
    return this.liste;
  }

  vivre(g, dt, troupes) {
    const enVol = g.oiseaux.some((o) => o.vol);
    if (!enVol) {
      g.envol -= dt;
      const peur = troupes && troupes.find((u) => Math.abs(u.x - g.lieu.x) < PEUR && Math.abs(u.y - g.lieu.y) < PEUR);
      if (peur || g.envol <= 0 || (troupes && !this.libre(g.lieu.tx, g.lieu.ty))) this.envoler(g, peur);   // (ou l'on bâtit là)
    }
    for (const o of g.oiseaux) if (o.vol) this.voler(o, dt); else this.sautiller(o, g, dt);
  }

  envoler(g, peur) {
    // Un autre coin, ni trop près ni au bout du monde, et pas du côté de ce qui les a fait fuir.
    let mieux = null, note = -Infinity;
    for (const p of this.perchoirs) {
      if (p === g.lieu || this.groupes.some((q) => q.lieu === p) || !this.libre(p.tx, p.ty)) continue;
      const d = Math.hypot(p.x - g.lieu.x, p.y - g.lieu.y) / TILE, fuite = peur ? ((p.x - g.lieu.x) * (g.lieu.x - peur.x) + (p.y - g.lieu.y) * (g.lieu.y - peur.y)) / (d * TILE * PEUR + 1) : 0;
      const v = -Math.abs(d - 9) + 4 * fuite + 5 * this.hasard();
      if (v > note) { note = v; mieux = p; }
    }
    g.envol = 16 + 30 * this.hasard();
    if (!mieux) return;
    g.lieu = mieux;
    g.oiseaux.forEach((o, k) => {
      const a = (k / g.oiseaux.length) * TOUR + this.hasard(), r = 7 + 15 * this.hasard(), x = mieux.x + Math.cos(a) * r, y = mieux.y + Math.sin(a) * r, d = Math.hypot(x - o.x, y - o.y);
      o.saut = null;
      o.vol = { x0: o.x, y0: o.y, x, y, q: 0, attend: 0.35 * this.hasard() * (peur ? 0.6 : 1.6), duree: d / (VITESSE * (0.92 + 0.16 * this.hasard())), haut: borne(d * 0.22, 26, 66) * (0.8 + 0.4 * this.hasard()), ecart: (this.hasard() - 0.5) * Math.min(90, d * 0.4) };
    });
  }

  voler(o, dt) {
    const v = o.vol;
    if ((v.attend -= dt) > 0) return;
    v.q = Math.min(1, v.q + dt / Math.max(0.6, v.duree));
    // Il s'arrache du sol vite, plane en courbe, et freine pour se poser.
    const q = v.q, s = q < 0.85 ? q * 1.06 : 0.901 + 0.099 * (1 - (1 - (q - 0.85) / 0.15) ** 2), px = o.x, py = o.y;
    const nx = -(v.y - v.y0), ny = v.x - v.x0, n = Math.hypot(nx, ny) || 1, e = Math.sin(Math.PI * s) * v.ecart + Math.sin(q * 19 + o.phase) * 3;
    o.x = v.x0 + (v.x - v.x0) * s + (nx / n) * e; o.y = v.y0 + (v.y - v.y0) * s + (ny / n) * e;
    o.h = v.haut * Math.min(1, 1 - (1 - Math.min(1, q / 0.28)) ** 2) * (1 - Math.max(0, (q - 0.55) / 0.45) ** 1.7) + 1.5 * Math.sin(q * 26 + o.phase) * Math.sin(Math.PI * q);
    if (o.x !== px || o.y !== py) o.cap = Math.atan2(o.y - py, o.x - px);
    if (q >= 1) { o.vol = null; o.h = 0; o.geste = DEBOUT; o.suite = 0.6 + this.hasard(); }
  }

  sautiller(o, g, dt) {
    if (o.saut) {
      const s = o.saut, q = (s.q = Math.min(1, s.q + dt / 0.2));
      o.x = s.x0 + (s.x - s.x0) * q; o.y = s.y0 + (s.y - s.y0) * q; o.h = 2.6 * Math.sin(Math.PI * q);
      if (q >= 1) { o.saut = null; o.h = 0; o.suite = 0.12 + 0.5 * this.hasard(); }
      return;
    }
    if (o.coups) { o.battue -= dt; if (o.battue <= 0) { o.coups--; o.battue = 0.13; o.geste = o.geste === PICORE ? DEBOUT : PICORE; } if (!o.coups) o.geste = DEBOUT; return; }
    if ((o.suite -= dt) > 0) return;
    const r = this.hasard();
    if (r < 0.42) { o.coups = 2 * (1 + Math.floor(this.hasard() * 3)); o.battue = 0; o.suite = 0.2 + 0.7 * this.hasard(); } else if (r < 0.62) { o.cap += (this.hasard() - 0.5) * 2.4; o.suite = 0.3 + 1.1 * this.hasard(); } else {
      const loin = Math.hypot(o.x - g.lieu.x, o.y - g.lieu.y) > 26, a = loin ? Math.atan2(g.lieu.y - o.y, g.lieu.x - o.x) + (this.hasard() - 0.5) : o.cap + (this.hasard() - 0.5) * 1.6, l = 3.5 + 3.5 * this.hasard();
      o.cap = a; o.saut = { x0: o.x, y0: o.y, x: o.x + Math.cos(a) * l, y: o.y + Math.sin(a) * l, q: 0 };
    }
  }

  /** De temps en temps, quelques hirondelles traversent ce que le joueur regarde. */
  passer(dt, vue) {
    this.prochain -= dt;
    if (this.prochain <= 0 && vue) {
      this.prochain = 15 + 20 * this.hasard();
      const cx = (vue.left + vue.right) / 2, cy = (vue.top + vue.bottom) / 2, r = borne(Math.hypot(vue.right - vue.left, vue.bottom - vue.top) / 2, 160, 560) + 70, a = (this.hasard() < 0.5 ? 0 : Math.PI) + (this.hasard() - 0.5) * 1.5, n = 5 + Math.floor(this.hasard() * 5);
      this.passages.push({ x: cx - Math.cos(a) * r + (this.hasard() - 0.5) * 80, y: cy - Math.sin(a) * r + (this.hasard() - 0.5) * 80, a, fait: 0, loin: 2 * r + 120, graine: this.tirage, n, haut: 62 + 40 * this.hasard() });
    }
    for (const p of this.passages) p.fait += dt * 118;
    this.passages = this.passages.filter((p) => p.fait < p.loin);
  }

  /** Bat-il des ailes ou plane-t-il ? Par bouffées, chacun à son rythme. */
  aile(espece, graine, t) {
    const e = ESPECES[espece], q = (t * 0.55 + alea(graine, espece, 21)) % 1;
    return { phase: ((t * e.cadence * (0.92 + 0.16 * alea(graine, espece, 22)) + graine * 0.37) % 1) * TOUR, plane: q < e.plane };
  }

  recenser(t) {
    const l = this.liste; l.length = 0;
    const ajouter = (x, y, h, cap, espece, taille, graine) => { const { phase, plane } = this.aile(espece, graine, t); l.push({ x, y, h, cap, espece, taille, phase, rang: plane ? PLANE : Math.floor((phase / TOUR) * 8) % 8 }); };
    this.groupes.forEach((g, i) => g.oiseaux.forEach((o, k) => {
      if (o.vol && o.vol.q > 0) {   // au départ et à l'arrivée, il bat des ailes sans planer
        const a = this.aile(0, i * 9 + k, t), presse = o.vol.q < 0.3 || o.vol.q > 0.75;
        l.push({ x: o.x, y: o.y, h: o.h, cap: o.cap, espece: 0, taille: o.taille, phase: a.phase, rang: a.plane && !presse ? PLANE : Math.floor((a.phase / TOUR) * 8) % 8 });
      } else l.push({ x: o.x, y: o.y, h: o.h, cap: o.cap, espece: 0, taille: o.taille, phase: 0, rang: o.geste });
    }));
    for (const p of this.passages) for (let k = 0; k < p.n; k++) {
      // En ordre lâche : chacun ondule autour de sa place.
      const u = p.fait - 34 * alea(p.graine, k, 1) * p.n * 0.5, w = (alea(p.graine, k, 2) - 0.5) * 110, s = 0.7 + 0.5 * alea(p.graine, k, 3), o = Math.sin(t * s * 1.7 + k * 2) * 16, c = Math.cos(p.a), d = Math.sin(p.a);
      ajouter(p.x + c * u - d * (w + o), p.y + d * u + c * (w + o), p.haut + 14 * Math.sin(t * s * 1.3 + k), p.a + Math.cos(t * s * 1.7 + k * 2) * 0.24 * s, 1, 0.9 + 0.2 * alea(p.graine, k, 4), p.graine + k);
    }
    // Les mouettes : deux ou trois en rond au-dessus d'un banc sur deux, tant qu'il y a du poisson.
    const bancs = this.monde.map.mer ? this.monde.map.mer.resources.values() : [];
    let n = 0;
    for (const b of bancs) {
      const g = b.tx * 31 + b.ty * 17;
      if (alea(g, 5, 5) < 0.45 || n > 9) continue;
      for (let k = 0; k < 2 + (alea(g, 5, 6) < 0.4 ? 1 : 0); k++, n++) {
        const sens = alea(g, 5, 7) < 0.5 ? 1 : -1, r = 34 + 42 * alea(g, k, 8) + 9 * Math.sin(t * 0.4 + k), w = sens * 36 / r, a = t * w + alea(g, k, 9) * TOUR;
        ajouter((b.tx + 0.5) * TILE + Math.cos(a) * r, (b.ty + 0.5) * TILE + Math.sin(a) * r, 46 + 26 * alea(g, k, 10) + 8 * Math.sin(t * 0.6 + k * 2), a + (sens * Math.PI) / 2, 2, 0.92 + 0.16 * alea(g, k, 11), g % 97 + k);
      }
    }
  }
}

/** La vue classique : d'abord ceux qui sont au sol, sous les troupes (`enVol` faux), puis ceux qui volent, par-dessus tout. */
export function dessinerOiseaux(rendu, vue, enVol) {
  if (!rendu.decorActif) return;
  const { ctx } = rendu;
  if (!enVol) (rendu.oiseaux ||= new Oiseaux(rendu.world)).avancer(rendu.horloge || 0, vue, (u) => rendu.isEntityVisible(u));
  if (!rendu.oiseaux) return;
  const dedans = rendu.oiseaux.liste.filter((o) => (o.h > 5) === enVol && o.x > vue.left - 60 && o.x < vue.right + 60 && o.y > vue.top - 30 && o.y < vue.bottom + 130);
  if (!dedans.length) return;
  ctx.save();
  ctx.fillStyle = '#0c1218';
  for (const o of dedans) {
    const l = ESPECES[o.espece].envergure * o.taille;
    ctx.globalAlpha = o.h > 5 ? 0.24 - 0.0012 * o.h : 0.3;
    ctx.beginPath(); ctx.ellipse(o.x + o.h * OMBRE_X + (o.h > 5 ? 0 : 1), o.y + o.h * OMBRE_Y, l * (o.rang < DEBOUT ? 0.34 : 0.24), l * (o.rang < DEBOUT ? 0.15 : 0.1), 0, 0, TOUR); ctx.fill();
  }
  const planche = spriteDe('oiseaux');
  ctx.globalAlpha = 1;
  if (planche && planche.pret) {
    const { cellW, cellH, echelle } = planche.def;
    for (const o of dedans) {
      const k = ((Math.round((Math.PI / 2 - o.cap) / (TOUR / CAPS_OISEAU)) % CAPS_OISEAU) + CAPS_OISEAU) % CAPS_OISEAU, l = ESPECES[o.espece].envergure * o.taille * echelle;
      ctx.drawImage(planche.variantes.bleu, k * cellW, (o.espece * RANGS_OISEAU + o.rang) * cellH, cellW, cellH, o.x - l / 2, o.y - o.h * MONTE - l / 2 - (o.rang >= DEBOUT ? l * 0.02 : 0), l, l);
    }
  }
  ctx.restore();
}
