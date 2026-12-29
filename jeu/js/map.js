// ---------------------------------------------------------------------------
// Carte : génération procédurale du terrain, des ressources et du blocage.
// ---------------------------------------------------------------------------

import { TILE, RESOURCE_TILE_AMOUNT } from './config.js';
import { RNG, clamp } from './utils.js';
import { coteDeChute, estAbattu, etapeDe } from './abattage.js';
import { gisement, varianteDeCase, PLACE_DU_CAMP } from './carte-dessinee.js';

export const TERRAIN = { GRASS: 0, GRASS_DARK: 1, DIRT: 2, SAND: 3, WATER: 4 };

// Masques du tableau `blocked` : on garde la raison du blocage pour pouvoir
// retirer un bâtiment sans « déboucher » une forêt ou un lac.
// PORTAIL : la case d'un portail, un bit par équipe (« << équipe », de 0 à 3).
// Elle est fermée à tous, sauf à cette équipe, dont la carte ne regarde pas ce
// bit-là (voir `masque`, et Remparts.carteDe dans js/remparts.js).
// GLACE : sur les cartes marines seulement, l'eau prise par le Grand Gel — un
// navire n'y passe pas (js/glace.js). À terre, la glace ne bloque rien : elle
// retire au contraire le TERRAIN de ses cases, le temps qu'elle tient.
export const BLOCK = { TERRAIN: 1, RESOURCE: 2, BUILDING: 4, PORTAIL: 8, GLACE: 128 };

/** Bruit de valeur lissé, sommé sur plusieurs octaves. */
function valueNoise(rng, w, h, scale, octaves = 3) {
  const out = new Float32Array(w * h);
  let amp = 1, totalAmp = 0, freq = scale;
  for (let o = 0; o < octaves; o++) {
    const gw = Math.ceil(w / freq) + 2;
    const gh = Math.ceil(h / freq) + 2;
    const grid = new Float32Array(gw * gh);
    for (let i = 0; i < grid.length; i++) grid[i] = rng.next();
    for (let y = 0; y < h; y++) {
      const gy = y / freq, y0 = Math.floor(gy);
      let ty = gy - y0;
      ty = ty * ty * (3 - 2 * ty);
      for (let x = 0; x < w; x++) {
        const gx = x / freq, x0 = Math.floor(gx);
        let tx = gx - x0;
        tx = tx * tx * (3 - 2 * tx);
        const a = grid[y0 * gw + x0], b = grid[y0 * gw + x0 + 1];
        const c = grid[(y0 + 1) * gw + x0], d = grid[(y0 + 1) * gw + x0 + 1];
        const top = a + (b - a) * tx;
        const bottom = c + (d - c) * tx;
        out[y * w + x] += (top + (bottom - top) * ty) * amp;
      }
    }
    totalAmp += amp;
    amp *= 0.5;
    freq *= 0.5;
  }
  for (let i = 0; i < out.length; i++) out[i] /= totalAmp;
  return out;
}

/**
 * Le relief « Côte » : une mer que les deux camps bordent. À deux camps, elle
 * occupe le coin nord-ouest, à la même distance des deux bases ; à quatre, le
 * milieu de la carte. Le bruit du terrain garde la main sur le dessin de la
 * rive : criques, pointes et îlots changent d'une graine à l'autre.
 */
function creuserLaMer(elevation, w, h, bases) {
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      const u = (x + 0.5) / w, v = (y + 0.5) / h;
      const large = bases === 4 ? 0.3 - Math.hypot(u - 0.5, v - 0.5) : (0.8 - (u + v)) * 0.9;
      elevation[y * w + x] -= 0.6 * clamp(large * 4.4 + 0.1, 0, 1);
    }
  }
}

/**
 * Le relief « Îles » : une île par camp, une au milieu, d'autres autour, et des
 * bancs de sable d'une île à l'autre — on passe à pied, sur quelques cases de
 * front, ou par la mer. Tout part du milieu : aucun anneau de terre ne ferme un
 * lagon, et l'eau fait le tour de la carte ; un navire va donc partout.
 * Renvoie les îles et les bancs, en cases ; `elevation` est récrite : les seuils
 * de `generate` y taillent l'eau, une plage de deux cases, puis la terre.
 */
function dresserLesIles(elevation, w, h, bases, departs, seed) {
  const rng = new RNG((seed || 1) ^ 0x11e5), c = (w - 1) / 2, iles = [];
  const ile = (x, y, r, camp = false) => { const i = { x, y, r, camp }; iles.push(i); return i; };
  const milieu = ile(c, c, Math.max(6.5, w * 0.125));
  for (const p of departs) ile(p.tx, p.ty, Math.max(10.5, w * (bases === 4 ? 0.152 : 0.175)), true);
  // Les autres vont par paires, de part et d'autre du milieu : aucun camp n'est mieux loti.
  const paire = (u, v, r) => { const du = (rng.next() - 0.5) * 0.05, dv = (rng.next() - 0.5) * 0.05, k = r * (0.88 + 0.24 * rng.next()); ile((u + du) * w, (v + dv) * h, k); ile((1 - u - du) * w, (1 - v - dv) * h, k); };
  const petite = Math.max(5, w * (bases === 4 ? 0.075 : 0.092));
  if (bases === 4) { paire(0.5, 0.15, petite); paire(0.15, 0.5, petite); } else paire(0.2, 0.2, petite * 1.15);
  if (w >= 90 && bases !== 4) { paire(0.5, 0.13, petite * 0.8); paire(0.13, 0.47, petite * 0.72); }

  // Un banc relie chaque île au milieu, ou à une plus proche déjà reliée ; il serpente un peu.
  const bancs = [], reliees = [milieu];
  const loin = (a, b) => Math.hypot(a.x - b.x, a.y - b.y) - a.r - b.r;
  for (const i of [...iles.filter((j) => j.camp), ...iles.filter((j) => !j.camp && j !== milieu)]) {
    const but = i.camp ? milieu : reliees.reduce((m, j) => (loin(i, j) < loin(i, m) ? j : m));
    const l = Math.hypot(but.x - i.x, but.y - i.y) || 1, e = (rng.next() < 0.5 ? -1 : 1) * (0.12 + 0.22 * rng.next()) * l;
    bancs.push({ a: i, b: but, mx: (i.x + but.x) / 2 - (but.y - i.y) / l * e, my: (i.y + but.y) / 2 + (but.x - i.x) / l * e });
    reliees.push(i);
  }
  // Chaque banc en points serrés : la distance d'une case au plus proche.
  const points = bancs.flatMap((b) => Array.from({ length: 97 }, (_, k) => {
    const t = k / 96, s = 1 - t;
    return [s * s * b.a.x + 2 * s * t * b.mx + t * t * b.b.x, s * s * b.a.y + 2 * s * t * b.my + t * t * b.b.y];
  }));
  // Quelques îlots de sable au large, pour l'œil : on n'y met jamais le pied.
  const ilots = [];
  for (let k = 0; k < 60 && ilots.length < Math.round(w / 14); k++) {
    const x = 5 + rng.next() * (w - 10), y = 5 + rng.next() * (h - 10), r = 1.5 + rng.next() * 1.6;
    if ([...iles, ...ilots].every((i) => Math.hypot(x - i.x, y - i.y) > i.r * 1.35 + r + 4) && points.every((p) => Math.hypot(x - p[0], y - p[1]) > r + 6)) ilots.push({ x, y, r });
  }
  // Les côtes : le bruit du terrain les avance et les recule, et tord un peu les îles.
  const tours = [rng.next() * 6.3, rng.next() * 6.3, rng.next() * 6.3, rng.next() * 6.3], onde = 15 / w;
  const large = w < 60 ? 2.5 : 4.5;   // l'eau qui fait le tour de la carte
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      const i = y * w + x, bruit = (elevation[i] - 0.5) * 2;   // à peu près de -0,5 à 0,5
      let dedans = -Infinity, banc = Infinity;
      const X = x + 0.022 * w * Math.sin(y * onde + tours[0]) + 1.3 * Math.sin(y * 0.7 + tours[2]), Y = y + 0.022 * w * Math.sin(x * onde + tours[1]) + 1.3 * Math.sin(x * 0.7 + tours[3]);
      for (const p of iles) dedans = Math.max(dedans, p.r * (1 + 0.8 * bruit) - Math.hypot(X - p.x, Y - p.y));
      for (const p of ilots) dedans = Math.max(dedans, Math.min(1.4, p.r + 1.6 * bruit - Math.hypot(x - p.x, y - p.y)));
      const bord = Math.min(x, y, w - 1 - x, h - 1 - y);
      dedans = Math.min(dedans, bord - large + 5 * bruit, bord - large * 0.7);
      for (const p of points) banc = Math.min(banc, Math.hypot(x - p[0], y - p[1]));
      // (Un banc n'est jamais que du sable : il ne monte pas plus haut que la plage.)
      elevation[i] = Math.max(0.30 + clamp(dedans * 0.022, -0.3, 0.6), banc < Math.max(1.6, 2 + 1.8 * bruit) ? 0.32 : 0);
    }
  }
  return { iles, points };
}

export class GameMap {
  /**
   * `bases` : combien de camps la carte reçoit (2, ou 4 pour le format par
   * équipes) ; `relief` : 'terres' (des lacs çà et là), 'cote' (une mer)
   * ou 'iles' (un archipel) ; `dessin` : la carte que le joueur a dessinée
   * (carteLue, js/carte-dessinee.js) — alors rien ne se tire au sort.
   */
  constructor(size, seed = 1, bases = 2, relief = 'terres', dessin = null) {
    this.w = size;
    this.h = size;
    this.seed = seed;
    this.bases = bases === 4 ? 4 : 2;
    this.relief = relief === 'cote' || relief === 'iles' ? relief : 'terres';
    this.pixelWidth = size * TILE;
    this.pixelHeight = size * TILE;
    const n = size * size;
    this.terrain = new Uint8Array(n);
    this.variant = new Uint8Array(n);
    this.blocked = new Uint8Array(n);
    // Les raisons de blocage que cette carte regarde : toutes, sauf sur la vue
    // d'une équipe qui a des portails.
    this.masque = 255;
    // Compte les changements de `blocked` par un bâtiment ou un gisement :
    // ce qu'on a relevé de la carte (Remparts.zonesDe) sait ainsi s'il est périmé.
    this.releve = { version: 0 };
    // L'eau prise en glace par un Grand Gel (js/glace.js), une valeur par case : 0 rien, 1 glace, 2 glace qui craque
    // — ou null tant qu'il n'y en a pas. `terrain` ne change pas : dessous, c'est toujours de l'eau.
    /** @type {Uint8Array|null} */
    this.glace = null;
    /** @type {Map<number, {type:string, amount:number, max:number, variant:number, tx:number, ty:number}>} */
    this.resources = new Map();
    this.startPositions = [];
    // Cases ressource disparues depuis la génération : c'est tout ce qu'il faut
    // pour rejouer l'état d'une carte, celle-ci étant régénérable à l'identique
    // depuis sa graine (voir save.js).
    this.removed = new Set();
    // Les arbres (js/abattage.js) : les souches de ceux dont il ne reste rien, et ceux qui viennent de tomber ou de
    // changer d'allure — l'image les relève, puis vide la liste.
    this.souches = new Map();
    this.coupes = [];
    // Cases dont le terrain a changé en cours de partie (un gisement d'or
    // épuisé laisse de la terre) : le rendu refait les tronçons de sol qui les
    // couvrent, puis vide la liste.
    this.terrainModifie = new Set();
    this.dirty = true; // demande un nouveau rendu du calque terrain
    this.dessin = dessin;
    if (dessin) this.poserLeDessin(dessin); else this.generate();
  }

  idx(tx, ty) { return ty * this.w + tx; }
  inBounds(tx, ty) { return tx >= 0 && ty >= 0 && tx < this.w && ty < this.h; }
  isBlocked(tx, ty) {
    if (!this.inBounds(tx, ty)) return true;
    return (this.blocked[ty * this.w + tx] & this.masque) !== 0;
  }
  isWalkable(tx, ty) { return !this.isBlocked(tx, ty); }

  /**
   * Une unité peut-elle se tenir en (x, y) ? Elle occupe un carré de demi-côté
   * `r` dont les quatre coins doivent tomber sur des cases libres. Le suivi de
   * chemin et la marche passent tous deux par ici : ils voient le même monde.
   */
  canStand(x, y, r) {
    const l = Math.floor((x - r) / TILE), rt = Math.floor((x + r) / TILE);
    const t = Math.floor((y - r) / TILE), b = Math.floor((y + r) / TILE);
    return !(this.isBlocked(l, t) || this.isBlocked(rt, t) || this.isBlocked(l, b) || this.isBlocked(rt, b));
  }

  /**
   * Le segment (x0,y0)→(x1,y1) est-il franchissable par un corps de demi-côté
   * `r` ? Échantillonné tous les `r` pixels au plus : une case fait 32 px,
   * rien ne peut passer entre deux échantillons.
   */
  segmentClear(x0, y0, x1, y1, r) {
    const dx = x1 - x0, dy = y1 - y0;
    const n = Math.max(1, Math.ceil(Math.hypot(dx, dy) / Math.max(4, r)));
    for (let i = 1; i <= n; i++) {
      const t = i / n;
      if (!this.canStand(x0 + dx * t, y0 + dy * t, r)) return false;
    }
    return true;
  }

  block(tx, ty, mask) {
    if (!this.inBounds(tx, ty)) return;
    this.blocked[ty * this.w + tx] |= mask;
    this.releve.version++;
  }
  unblock(tx, ty, mask) {
    if (!this.inBounds(tx, ty)) return;
    this.blocked[ty * this.w + tx] &= ~mask;
    this.releve.version++;
  }

  /** Au moins une des 8 cases voisines est-elle libre ? (cible atteignable) */
  hasFreeNeighbour(tx, ty) {
    for (let dy = -1; dy <= 1; dy++) {
      for (let dx = -1; dx <= 1; dx++) {
        if (dx === 0 && dy === 0) continue;
        if (this.inBounds(tx + dx, ty + dy) && !this.isBlocked(tx + dx, ty + dy)) return true;
      }
    }
    return false;
  }

  /** Nombre de cases voisines libres (0 à 8). */
  freeNeighbours(tx, ty) {
    let n = 0;
    for (let dy = -1; dy <= 1; dy++) {
      for (let dx = -1; dx <= 1; dx++) {
        if (dx === 0 && dy === 0) continue;
        if (this.inBounds(tx + dx, ty + dy) && !this.isBlocked(tx + dx, ty + dy)) n++;
      }
    }
    return n;
  }

  /**
   * Case libre et « ouverte » : au moins trois voisines libres. Une poche de
   * une ou deux cases au cœur d'une forêt passe le test « voisin libre » mais
   * reste inaccessible — ce critère l'écarte.
   */
  isOpenTile(tx, ty) {
    if (!this.inBounds(tx, ty) || this.isBlocked(tx, ty)) return false;
    return this.freeNeighbours(tx, ty) >= 3;
  }

  /** Le gisement est-il bordé par une case ouverte, donc exploitable ? */
  hasOpenNeighbour(tx, ty) {
    for (let dy = -1; dy <= 1; dy++) {
      for (let dx = -1; dx <= 1; dx++) {
        if (dx === 0 && dy === 0) continue;
        if (this.isOpenTile(tx + dx, ty + dy)) return true;
      }
    }
    return false;
  }

  resourceAt(tx, ty) {
    return this.resources.get(ty * this.w + tx);
  }

  /** Retire `amount` d'une case ressource ; renvoie la quantité réellement prise. */
  harvest(tx, ty, amount, qui = null) {
    const i = ty * this.w + tx;
    const res = this.resources.get(i);
    if (!res) return 0;
    const taken = Math.min(res.amount, amount), avant = etapeDe(res);
    res.amount -= taken;
    // Les premières bûches abattent l'arbre ; `qui` (le bûcheron) n'est jamais du côté où il tombe (js/abattage.js).
    if (res.type === 'wood' && res.chute === undefined && estAbattu(res)) res.chute = coteDeChute(this, tx, ty, qui);
    if (etapeDe(res) !== avant) this.coupes.push(res);
    if (res.amount <= 0.001) this.clearResource(i);
    return taken;
  }

  /**
   * Fait disparaître une case ressource : gisement épuisé en jeu, ou remise en
   * état d'une carte rechargée depuis une sauvegarde.
   */
  clearResource(i) {
    const res = this.resources.get(i);
    if (!res) return;
    this.resources.delete(i);
    this.blocked[i] &= ~BLOCK.RESOURCE;
    if (res.type === 'wood') this.souches.set(i, res);   // (rien que pour l'œil : on y passe et on y bâtit)
    this.releve.version++;
    if (res.type === 'gold' && this.terrain[i] !== TERRAIN.DIRT) {
      this.terrain[i] = TERRAIN.DIRT;
      this.terrainModifie.add(i);
    }
    this.removed.add(i);
    this.dirty = true;
  }

  /**
   * @param {object} [options] `amount` (sinon la quantité du type), `gibier`
   *   (le type d'animal dont c'est la carcasse : elle ne bloque pas le passage).
   * @returns la case créée, ou null.
   */
  addResource(tx, ty, type, rng, options = {}) {
    if (!this.inBounds(tx, ty)) return null;
    const i = this.idx(tx, ty);
    if (this.blocked[i] || this.resources.has(i)) return null;
    const max = options.amount ?? RESOURCE_TILE_AMOUNT[type];
    const res = { type, amount: max, max, tx, ty, variant: rng ? rng.int(0, 255) : 0 };
    if (options.gibier) { res.gibier = options.gibier; res.passable = true; }
    this.resources.set(i, res);
    if (!res.passable) this.blocked[i] |= BLOCK.RESOURCE;
    return res;
  }

  // --- Génération -----------------------------------------------------------

  generate() {
    const rng = new RNG(this.seed);
    const { w, h } = this;
    const elevation = valueNoise(rng, w, h, 18, 3);
    const moisture = valueNoise(rng, w, h, 12, 2);
    if (this.relief === 'cote') creuserLaMer(elevation, w, h, this.bases);
    this.placerLesDeparts();
    const archipel = this.relief === 'iles' ? dresserLesIles(elevation, w, h, this.bases, this.startPositions, this.seed) : null;

    for (let y = 0; y < h; y++) {
      for (let x = 0; x < w; x++) {
        const i = y * w + x;
        const e = elevation[i];
        const m = moisture[i];
        let t;
        if (e < 0.30) t = TERRAIN.WATER;
        else if (e < 0.35) t = TERRAIN.SAND;
        else if (m > 0.62) t = TERRAIN.GRASS_DARK;
        else if (m < 0.34) t = TERRAIN.DIRT;
        else t = TERRAIN.GRASS;
        this.terrain[i] = t;
        this.variant[i] = rng.int(0, 255);
        if (t === TERRAIN.WATER) this.blocked[i] |= BLOCK.TERRAIN;
      }
    }

    for (const p of this.startPositions) this.clearArea(p.tx, p.ty, 8);

    this.scatterForests(rng, moisture);
    this.scatterGold(rng, elevation);
    this.scatterBushes(rng);
    if (archipel) this.garnirLesIles(rng, archipel);

    // Ressources garanties près de chaque base : personne ne démarre à sec.
    for (const p of this.startPositions) {
      this.plantCluster(rng, p.tx - 7, p.ty - 7, 'wood', 34, 5);
      this.plantCluster(rng, p.tx + 6, p.ty + 5, 'wood', 26, 4);
      this.plantCluster(rng, p.tx + 7, p.ty - 6, 'gold', 7, 2);
      this.plantCluster(rng, p.tx - 6, p.ty + 6, 'gold', 6, 2);
      this.plantCluster(rng, p.tx - 2, p.ty - 8, 'food', 6, 2);
      this.plantCluster(rng, p.tx + 8, p.ty + 1, 'food', 6, 2);
      this.clearArea(p.tx, p.ty, 4);
    }

    this.ensureConnectivity();
    this.dirty = true;
  }

  /**
   * Pose la carte que le joueur a dessinée. Le terrain et les gisements sont les siens ; le jeu n'y ajoute rien, ni
   * couloir ni ressource de secours : l'atelier a prévenu (js/cartes.js, conseilsDe). Seul le carré des camps est tenu
   * libre, comme dans l'atelier.
   */
  poserLeDessin({ terrain, listes, camps }) {
    const { w, seed } = this;
    this.terrain.set(terrain);
    for (let i = 0; i < terrain.length; i++) {
      this.variant[i] = varianteDeCase(i, seed, 0);
      if (terrain[i] === TERRAIN.WATER) this.blocked[i] |= BLOCK.TERRAIN;
    }
    this.startPositions = camps.map((c) => ({ ...c }));
    for (const [liste, type] of [['bois', 'wood'], ['or', 'gold'], ['baies', 'food']]) {
      for (const i of listes[liste]) { this.resources.set(i, gisement(type, i % w, (i / w) | 0, varianteDeCase(i, seed, 1))); this.blocked[i] |= BLOCK.RESOURCE; }
    }
    for (const c of camps) this.clearArea(c.tx, c.ty, PLACE_DU_CAMP);
    // (Une eau assez grande, à portée de l'adversaire : il y bâtira un port — RELIEFS, `mer`.)
    this.relief = this.eauPres(camps[1], 24, 160) ? 'cote' : 'terres';
    this.dirty = true;
  }

  /** Y a-t-il, à `portee` cases d'ici, un plan d'eau d'au moins `taille` cases ? */
  eauPres({ tx, ty }, portee, taille) {
    const { w, h, terrain } = this, vus = new Uint8Array(w * h);
    for (let d = 0; d < w * h; d++) {
      if (vus[d] || terrain[d] !== TERRAIN.WATER) continue;
      const file = [d];
      let pres = false;
      vus[d] = 1;
      for (let t = 0; t < file.length; t++) {
        const x = file[t] % w, y = (file[t] / w) | 0;
        if (Math.max(Math.abs(x - tx), Math.abs(y - ty)) <= portee) pres = true;
        for (const [nx, ny] of [[x + 1, y], [x - 1, y], [x, y + 1], [x, y - 1]]) {
          const n = ny * w + nx;
          if (nx >= 0 && ny >= 0 && nx < w && ny < h && !vus[n] && terrain[n] === TERRAIN.WATER) { vus[n] = 1; file.push(n); }
        }
      }
      if (pres && file.length >= taille) return true;
    }
    return false;
  }

  /** Positions de départ : deux coins opposés, ou un camp par coin. */
  placerLesDeparts() {
    const { w, h } = this;
    // (Dix cases au moins : sur la carte minuscule, une base collée au bord n'aurait plus la place de ses ressources.
    // Une île, elle, a de l'eau tout autour : un peu plus loin du bord.)
    const margin = this.relief === 'iles' ? Math.max(12, Math.round(w * 0.215)) : Math.max(10, Math.round(w * 0.16));
    this.startPositions = [
      { tx: margin, ty: h - margin },
      { tx: w - margin, ty: margin },
    ];
    // Quatre camps : un par coin. Les places 0 et 1 (alliées) tiennent le bord
    // ouest, bas puis haut ; les places 2 et 3 le bord est, haut puis bas —
    // chacun a son vis-à-vis de l'autre côté de la carte.
    if (this.bases === 4) {
      this.startPositions = [
        { tx: margin, ty: h - margin }, { tx: margin, ty: margin },
        { tx: w - margin, ty: margin }, { tx: w - margin, ty: h - margin },
      ];
    }
  }

  /** Les îles sans camp ont chacune de quoi y venir : de l'or, du bois, des baies. Et les bancs de sable restent libres. */
  garnirLesIles(rng, { iles, points }) {
    for (const i of iles) {
      for (let k = Math.round((i.r * i.r) / 55); k > 0; k--) {
        const a = rng.next() * Math.PI * 2, d = Math.sqrt(rng.next()) * i.r * 0.9, x = Math.round(i.x + Math.cos(a) * d), y = Math.round(i.y + Math.sin(a) * d);
        if (!this.nearStart(x, y, 9)) this.plantCluster(rng, x, y, 'wood', rng.int(8, 26), rng.int(2, 4));
      }
      if (i.camp) continue;
      const a = rng.next() * Math.PI * 2, k = i.r * 0.45, autour = (t) => [Math.round(i.x + Math.cos(a + t) * k), Math.round(i.y + Math.sin(a + t) * k)];
      this.plantCluster(rng, ...autour(0), 'gold', 7, 2);
      this.plantCluster(rng, ...autour(2.1), 'wood', 20, 3);
      this.plantCluster(rng, ...autour(4.2), 'food', 5, 2);
    }
    for (const [px, py] of points) {
      for (let y = Math.round(py) - 1; y <= Math.round(py) + 1; y++) {
        for (let x = Math.round(px) - 1; x <= Math.round(px) + 1; x++) {
          if (!this.inBounds(x, y) || this.terrain[this.idx(x, y)] === TERRAIN.WATER) continue;
          this.resources.delete(this.idx(x, y));
          this.blocked[this.idx(x, y)] &= ~BLOCK.RESOURCE;
        }
      }
    }
    // Rien à prendre là où l'on ne peut pas aller : les îlots restent nus.
    const vus = new Uint8Array(this.w * this.h), file = this.startPositions.map((p) => this.idx(p.tx, p.ty));
    for (const d of file) vus[d] = 1;
    for (let t = 0; t < file.length; t++) {
      const x = file[t] % this.w, y = (file[t] / this.w) | 0;
      for (const [nx, ny] of [[x + 1, y], [x - 1, y], [x, y + 1], [x, y - 1]]) {
        const n = this.idx(nx, ny);
        if (this.inBounds(nx, ny) && !vus[n] && this.terrain[n] !== TERRAIN.WATER) { vus[n] = 1; file.push(n); }
      }
    }
    for (const i of [...this.resources.keys()]) if (!vus[i]) { this.resources.delete(i); this.blocked[i] &= ~BLOCK.RESOURCE; }
  }

  clearArea(cx, cy, radius) {
    for (let y = cy - radius; y <= cy + radius; y++) {
      for (let x = cx - radius; x <= cx + radius; x++) {
        if (!this.inBounds(x, y)) continue;
        const i = this.idx(x, y);
        if (this.terrain[i] === TERRAIN.WATER) this.terrain[i] = TERRAIN.GRASS;
        this.resources.delete(i);
        this.blocked[i] = 0;
      }
    }
  }

  plantCluster(rng, cx, cy, type, count, radius) {
    let placed = 0, tries = 0;
    while (placed < count && tries < count * 12) {
      tries++;
      const angle = rng.next() * Math.PI * 2;
      const r = Math.sqrt(rng.next()) * radius;
      const x = Math.round(cx + Math.cos(angle) * r);
      const y = Math.round(cy + Math.sin(angle) * r);
      if (!this.inBounds(x, y)) continue;
      const i = this.idx(x, y);
      if (this.blocked[i] || this.terrain[i] === TERRAIN.WATER) continue;
      this.addResource(x, y, type, rng);
      placed++;
    }
  }

  scatterForests(rng, moisture) {
    const { w, h } = this;
    const count = Math.round((w * h) / 380);
    for (let c = 0; c < count; c++) {
      const cx = rng.int(2, w - 3);
      const cy = rng.int(2, h - 3);
      if (moisture[cy * w + cx] < 0.42) continue;
      if (this.nearStart(cx, cy, 9)) continue;
      this.plantCluster(rng, cx, cy, 'wood', rng.int(18, 46), rng.int(3, 6));
    }
  }

  scatterGold(rng, elevation) {
    const { w, h } = this;
    const count = Math.round((w * h) / 1400);
    for (let c = 0; c < count; c++) {
      const cx = rng.int(3, w - 4);
      const cy = rng.int(3, h - 4);
      if (elevation[cy * w + cx] < 0.40) continue;
      if (this.nearStart(cx, cy, 11)) continue;
      this.plantCluster(rng, cx, cy, 'gold', rng.int(4, 8), 2);
    }
  }

  scatterBushes(rng) {
    const { w, h } = this;
    const count = Math.round((w * h) / 1600);
    for (let c = 0; c < count; c++) {
      const cx = rng.int(2, w - 3);
      const cy = rng.int(2, h - 3);
      if (this.nearStart(cx, cy, 11)) continue;
      this.plantCluster(rng, cx, cy, 'food', rng.int(4, 7), 2);
    }
  }

  nearStart(tx, ty, radius) {
    return this.startPositions.some(
      (p) => Math.abs(p.tx - tx) < radius && Math.abs(p.ty - ty) < radius,
    );
  }

  /**
   * Vérifie qu'on peut aller d'une base à l'autre ; sinon creuse un couloir.
   * Sans ça, une carte peut être coupée en deux par un lac et la partie bloque.
   */
  ensureConnectivity() {
    const [a, ...autres] = this.startPositions;
    if (!a) return;
    // (Chaque base reliée à la première : à deux camps, c'est l'unique couloir d'avant.)
    for (const b of autres) if (!this.floodReaches(a, b)) this.creuserCouloir(a, b);
  }

  /** Un couloir de 3 cases de large d'une case à l'autre : l'eau devient du sable, ce qui gêne est ôté. */
  creuserCouloir(a, b) {
    let x = a.tx, y = a.ty;
    const steps = Math.abs(b.tx - a.tx) + Math.abs(b.ty - a.ty);
    const sx = Math.sign(b.tx - a.tx), sy = Math.sign(b.ty - a.ty);
    for (let s = 0; s <= steps; s++) {
      for (let oy = -1; oy <= 1; oy++) {
        for (let ox = -1; ox <= 1; ox++) {
          const px = x + ox, py = y + oy;
          if (!this.inBounds(px, py)) continue;
          const i = this.idx(px, py);
          if (this.terrain[i] === TERRAIN.WATER) this.terrain[i] = TERRAIN.SAND;
          this.resources.delete(i);
          this.blocked[i] = 0;
        }
      }
      if (x !== b.tx && (s % 2 === 0 || y === b.ty)) x += sx;
      else if (y !== b.ty) y += sy;
      else if (x !== b.tx) x += sx;
      else break;
    }
  }

  /**
   * Format « Prise de positions » : `nombre` positions sur la ligne médiane,
   * perpendiculaire à l'axe des deux bases et passant par le centre — chacune
   * à égale distance des deux camps. Le terrain est dégagé autour de chacune,
   * un couloir est creusé si l'une est coupée des bases, et sa case même est
   * prise (un monument s'y dresse). Ne dépend que de la carte : une partie
   * rechargée refait exactement le même aménagement.
   */
  amenagerPositions(nombre) {
    const { w, h } = this;
    const [a, b] = this.startPositions;
    const cx = (a.tx + b.tx) / 2, cy = (a.ty + b.ty) / 2;
    const axe = Math.hypot(b.tx - a.tx, b.ty - a.ty) || 1;
    const px = -(b.ty - a.ty) / axe, py = (b.tx - a.tx) / axe;   // la médiane, vecteur unité
    const ecart = w * 0.354;   // les positions des ailes au quart et aux trois quarts de la diagonale
    const borne = (v, max) => Math.max(6, Math.min(max - 7, v));
    this.positions = [];
    for (let k = 0; k < nombre; k++) {
      const t = (k - (nombre - 1) / 2) * ecart;
      const p = { tx: borne(Math.round(cx + px * t), w), ty: borne(Math.round(cy + py * t), h) };
      this.clearArea(p.tx, p.ty, 2);
      this.positions.push(p);
    }
    for (const p of this.positions) if (!this.floodReaches(a, p)) this.creuserCouloir(a, p);
    for (const p of this.positions) this.block(p.tx, p.ty, BLOCK.TERRAIN);
    this.dirty = true;
    return this.positions;
  }

  floodReaches(from, to) {
    const { w, h, masque } = this;
    const seen = new Uint8Array(w * h);
    const queue = [from.ty * w + from.tx];
    seen[queue[0]] = 1;
    const targetIdx = to.ty * w + to.tx;
    let head = 0;
    while (head < queue.length) {
      const cur = queue[head++];
      if (cur === targetIdx) return true;
      const cx = cur % w, cy = (cur / w) | 0;
      for (let dy = -1; dy <= 1; dy++) {
        for (let dx = -1; dx <= 1; dx++) {
          if (dx === 0 && dy === 0) continue;
          const nx = cx + dx, ny = cy + dy;
          if (nx < 0 || ny < 0 || nx >= w || ny >= h) continue;
          const ni = ny * w + nx;
          if (seen[ni] || (this.blocked[ni] & masque)) continue;
          // Même règle que l'A* : pas de passage en diagonale entre deux
          // obstacles, sinon la carte est jugée connexe là où les unités
          // ne passent pas.
          if (dx !== 0 && dy !== 0
            && ((this.blocked[cy * w + nx] | this.blocked[ny * w + cx]) & masque)) continue;
          seen[ni] = 1;
          queue.push(ni);
        }
      }
    }
    return false;
  }

  /**
   * Case libre la plus proche de (tx, ty) qui DÉBOUCHE : depuis laquelle un
   * remplissage atteint au moins `seuil` cases. Une poche d'une ou deux cases
   * au cœur d'une forêt est libre, parfois bordée de plusieurs cases libres,
   * mais sans issue ; ce critère-là ne s'y trompe pas. À défaut, la case libre
   * la plus proche.
   * @param {(i:number)=>boolean} [mur] des cases libres à tenir pour des murs
   *   (leur indice est donné) : ni choisies ni traversées. Alors, rien à défaut : null.
   */
  findOpenTile(tx, ty, maxRadius = 8, seuil = 40, mur = null) {
    tx = clamp(tx, 0, this.w - 1);
    ty = clamp(ty, 0, this.h - 1);
    for (let r = 0; r <= maxRadius; r++) {
      for (let dy = -r; dy <= r; dy++) {
        for (let dx = -r; dx <= r; dx++) {
          if (Math.max(Math.abs(dx), Math.abs(dy)) !== r) continue;
          const nx = tx + dx, ny = ty + dy;
          if (!this.inBounds(nx, ny) || this.isBlocked(nx, ny) || (mur && mur(this.idx(nx, ny)))) continue;
          if (this.floodSize(nx, ny, seuil, mur) >= seuil) return { tx: nx, ty: ny };
        }
      }
    }
    return mur ? null : this.findFreeTile(tx, ty, maxRadius);
  }

  /** Nombre de cases atteignables depuis (tx, ty), compté jusqu'à `limite` — sans passer par les cases `mur` (voir findOpenTile). */
  floodSize(tx, ty, limite, mur = null) {
    const { w, h, masque } = this;
    const vus = new Set([ty * w + tx]);
    const file = [ty * w + tx];
    for (let tete = 0; tete < file.length && vus.size < limite; tete++) {
      const cur = file[tete], cx = cur % w, cy = (cur / w) | 0;
      for (let dy = -1; dy <= 1; dy++) {
        for (let dx = -1; dx <= 1; dx++) {
          if (!dx && !dy) continue;
          const nx = cx + dx, ny = cy + dy;
          if (nx < 0 || ny < 0 || nx >= w || ny >= h) continue;
          const ni = ny * w + nx;
          if (vus.has(ni) || (this.blocked[ni] & masque) || (mur && mur(ni))) continue;
          if (dx && dy && ((this.blocked[cy * w + nx] | this.blocked[ny * w + cx]) & masque)) continue;
          vus.add(ni); file.push(ni);
          if (vus.size >= limite) return vus.size;
        }
      }
    }
    return vus.size;
  }

  /**
   * Les cases libres données sont-elles toutes reliées entre elles ? Celles
   * qui ne donnent que sur un cul-de-sac (moins de 40 cases) ne comptent pas.
   * Parcours depuis l'une d'elles, arrêté dès qu'il les a toutes vues, ou au
   * bout de `plafond` cases : un détour plus long vaut une coupure.
   */
  relies(cases, plafond = 4000) {
    const ouvertes = cases.filter(({ tx, ty }) => !this.isBlocked(tx, ty) && this.floodSize(tx, ty, 40) >= 40);
    if (ouvertes.length < 2) return true;
    const { w, h, masque } = this;
    const cibles = new Set(ouvertes.map(({ tx, ty }) => ty * w + tx));
    const depart = ouvertes[0].ty * w + ouvertes[0].tx;
    const vus = new Set([depart]);
    const file = [depart];
    cibles.delete(depart);
    for (let tete = 0; tete < file.length && vus.size < plafond; tete++) {
      const cur = file[tete], cx = cur % w, cy = (cur / w) | 0;
      for (let dy = -1; dy <= 1; dy++) {
        for (let dx = -1; dx <= 1; dx++) {
          if (!dx && !dy) continue;
          const nx = cx + dx, ny = cy + dy;
          if (nx < 0 || ny < 0 || nx >= w || ny >= h) continue;
          const ni = ny * w + nx;
          if (vus.has(ni) || (this.blocked[ni] & masque)) continue;
          if (dx && dy && ((this.blocked[cy * w + nx] | this.blocked[ny * w + cx]) & masque)) continue;
          vus.add(ni); file.push(ni);
          if (cibles.delete(ni) && cibles.size === 0) return true;
        }
      }
    }
    return cibles.size === 0;
  }

  /** Case libre la plus proche de (tx, ty), en spirale. */
  findFreeTile(tx, ty, maxRadius = 12) {
    tx = clamp(tx, 0, this.w - 1);
    ty = clamp(ty, 0, this.h - 1);
    if (!this.isBlocked(tx, ty)) return { tx, ty };
    for (let r = 1; r <= maxRadius; r++) {
      for (let dy = -r; dy <= r; dy++) {
        for (let dx = -r; dx <= r; dx++) {
          if (Math.max(Math.abs(dx), Math.abs(dy)) !== r) continue;
          const nx = tx + dx, ny = ty + dy;
          if (this.inBounds(nx, ny) && !this.isBlocked(nx, ny)) return { tx: nx, ty: ny };
        }
      }
    }
    return null;
  }
}
