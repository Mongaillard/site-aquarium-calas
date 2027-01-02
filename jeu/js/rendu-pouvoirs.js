// ---------------------------------------------------------------------------
// Ce que l'on voit des pouvoirs (js/pouvoirs.js), pour l'œil seulement : l'eau qui monte, la lumière de midi, la rage
// aux pieds des guerriers, les puits d'étoiles, la pluie, le dôme, le portail, le givre (js/rendu-gel.js), la terre qui s'ouvre (js/rendu-ossements.js), les pétales (js/rendu-petales.js), la jungle (js/rendu-jungle.js) — et le cercle de visée sous le doigt.
//
// Comme les sorts (js/sorts.js) : tout se place en coordonnées du monde (x, y au sol, h au-dessus) et la vue qui
// dessine fournit `P(x, y, h)`, le point à l'écran { x, y, k }. La vue classique appelle `sous` (avant les troupes)
// puis `dessus` ; la vue à 360° pose les mêmes choses au sol par `marques`, puis `dessus` sur son calque.
// ---------------------------------------------------------------------------

import { TILE } from './config.js';
import { OBJETS, PLANCHE_OBJETS } from './icones-objets.js';
import { POUVOIRS, POUSSIERE, soleilA } from './pouvoirs.js';
import { RenduGel, forceDuGel, preparerLeGel } from './rendu-gel.js';
import { RenduJungle } from './rendu-jungle.js';
import { RenduPetales } from './rendu-petales.js';
import { clamp } from './utils.js';

export const TOUR = Math.PI * 2;
const doux = (t) => { const u = clamp(t, 0, 1); return u * u * (3 - 2 * u); };
export const alea = (n) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const rvb = (c) => { const n = parseInt(c.slice(1), 16); return [n >> 16, (n >> 8) & 255, n & 255]; };
const ASTRE = '#7f7bff', ASTRE_VIF = '#bfe0ff', ROUGE = '#ff5a1f', OR = '#ffc24a';

// --- Les images toutes faites -------------------------------------------------------

const lueurs = new Map();
/** Une lueur ronde de cette couleur, qui s'efface vers le bord. */
function halo(couleur) {
  let c = lueurs.get(couleur);
  if (c) return c;
  c = document.createElement('canvas'); c.width = c.height = 64;
  const g = c.getContext('2d'), d = g.createRadialGradient(32, 32, 0, 32, 32, 32), [r, v, b] = rvb(couleur);
  for (const [s, a] of [[0, 1], [0.2, 0.62], [0.5, 0.2], [1, 0]]) d.addColorStop(s, `rgba(${r},${v},${b},${a})`);
  g.fillStyle = d; g.fillRect(0, 0, 64, 64);
  lueurs.set(couleur, c);
  return c;
}
export function lueur(ctx, x, y, r, couleur, force, plat = 1) {
  if (force <= 0.01 || r <= 0.3) return;
  ctx.globalAlpha = Math.min(1, force);
  ctx.drawImage(halo(couleur), x - r, y - r * plat, r * 2, r * 2 * plat);
}
/** Une étoile à quatre branches fines. */
function brillant(ctx, x, y, r, tourne = 0) {
  ctx.beginPath();
  for (let i = 0; i < 8; i++) { const a = tourne + (i * Math.PI) / 4, q = i % 2 ? r * 0.17 : r; ctx.lineTo(x + Math.cos(a) * q, y + Math.sin(a) * q); }
  ctx.closePath(); ctx.fill();
}

let planche = null;
const decoupes = new Map();
/** Un objet rendu dans Blender, pris sur la planche des icônes et mis sur sa toile ; null tant qu'elle n'est pas arrivée. */
export function objetRendu(nom) {
  const fait = decoupes.get(nom);
  if (fait || typeof Image === 'undefined') return fait || null;
  if (!planche) { planche = new Image(); planche.src = PLANCHE_OBJETS.image; }
  if (!planche.complete || !planche.naturalWidth) return null;
  const n = OBJETS.indexOf(nom), C = PLANCHE_OBJETS.case, [x, y, w, h] = PLANCHE_OBJETS.grands[nom] || [(n % PLANCHE_OBJETS.colonnes) * C, Math.floor(n / PLANCHE_OBJETS.colonnes) * C, C, C];
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  c.getContext('2d').drawImage(planche, x, y, w, h, 0, 0, w, h);
  decoupes.set(nom, c);
  return c;
}
export const imageDuPuits = () => objetRendu('puits');
/** Sa taille sur la carte (le côté de son image, en cases), et le milieu de sa margelle dans l'image. */
export const PUITS = { cote: 2.5, ax: 0.535, ay: 0.565 };

let rides = null;
/** Les filets de lumière au fond d'une eau peu profonde : un carreau sans couture, calculé une fois. */
function lumiereDeLEau() {
  if (rides) return rides;
  const n = 128, c = document.createElement('canvas'); c.width = c.height = n;
  const g = c.getContext('2d'), im = g.createImageData(n, n);
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    const px = ((x / n) * TOUR) % TOUR - 250, py = ((y / n) * TOUR) % TOUR - 250;
    let i = px, j = py, s = 1;
    for (let k = 0; k < 5; k++) {
      const t = 23.4 * (1 - 3.5 / (k + 1)), a = px + Math.cos(t - i) + Math.sin(t + j), b = py + Math.sin(t - j) + Math.cos(t + i);
      i = a; j = b;
      s += 1 / Math.hypot(px / (Math.sin(i + t) / 0.005), py / (Math.cos(j + t) / 0.005));
    }
    const v = clamp(Math.abs(1.17 - (s / 5) ** 1.4) ** 8, 0, 1), o = (y * n + x) * 4;
    im.data[o] = im.data[o + 1] = im.data[o + 2] = 255; im.data[o + 3] = v * 255;
  }
  g.putImageData(im, 0, 0);
  return (rides = c);
}

const COTE_EAU = 360;   // la toile d'une marée, en pixels : son diamètre et un peu de marge
/** Le bord de l'eau : jamais tout à fait rond, jamais immobile. */
const bordDeLEau = (a, t) => 1 + 0.030 * Math.sin(3 * a + t * 0.6) + 0.020 * Math.sin(5 * a - t * 0.9) + 0.013 * Math.sin(9 * a + t * 1.2) + 0.009 * Math.sin(16 * a - t * 1.7) + 0.006 * Math.sin(29 * a + t * 2.1);

/** Jusqu'où l'eau est montée : 0 à 1. Elle se retire comme elle est venue. */
const montee = (z) => Math.min(doux(z.age / POUVOIRS.maree.montee), doux((z.vie - z.age) / 1.8));

export class RenduPouvoirs {
  constructor(rendu) {
    this.rendu = rendu;
    this.visee = null;       // le cercle sous le doigt : { geste, x, y, bon, depart? } (js/main.js)
    this.midi = 0;           // la lumière de midi, qui vient et s'en va
    this.toiles = new Map(); // une toile par marée
    this.gels = new Map();   // une par Grand Gel (js/rendu-gel.js), gardée le temps que la glace s'enfonce
    this.petales = new RenduPetales(rendu);
    this.jungle = new RenduJungle(rendu);
  }

  get monde() { return this.rendu.world; }
  get temps() { return this.rendu.horloge || 0; }

  /** Ce pouvoir se voit-il d'ici ? Le sien toujours ; celui d'en face, là où l'on voit la carte. */
  seVoit(z) { const w = this.monde; return w.allies(z.camp, w.humanIndex) || w.isVisible(z.x, z.y); }

  /** Le soleil de la partie, s'il y a des Solariens. */
  soleil() { const p = this.monde.pouvoirs; return p.actifs && p.camps.some((c) => c && c.genre === 'zenith') ? soleilA(this.monde.time) : null; }

  /** Une fois par image : la lumière de midi monte et descend doucement. */
  suivre(dt) {
    const s = this.soleil(), but = s && s.midi ? 1 : 0;
    this.midi = clamp(this.midi + Math.sign(but - this.midi) * dt * 0.7, 0, 1);
    if (Math.abs(this.midi - but) < 0.02) this.midi = but;
    if (this.toiles.size) for (const id of this.toiles.keys()) if (!this.monde.pouvoirs.zones.some((z) => z.id === id)) this.toiles.delete(id);
    this.suivreLesGels(dt);
  }

  /** Le motif du givre se prépare en douce tant que personne n'a gelé ; ensuite chaque gel tient sa toile à l'heure. */
  suivreLesGels(dt) {
    const { pouvoirs, map } = this.monde;
    if (!pouvoirs.actifs || !pouvoirs.camps.some((c) => c && c.genre === 'gel')) return;
    preparerLeGel(2);
    for (const z of pouvoirs.zones) if (z.genre === 'gel' && !this.gels.has(z.id)) this.gels.set(z.id, new RenduGel(map, z));
    for (const [id, g] of this.gels) { g.suivre(pouvoirs.zones.find((z) => z.id === id) || null, this.rendu.frame, dt); if (g.reste <= 0) this.gels.delete(id); }
  }

  /** Les gels que l'on voit d'ici, celui qui finit de fondre compris : [la toile, sa force]. */
  gelsVus() { return [...this.gels.values()].filter((g) => g.version && (this.monde.isVisible(g.x, g.y) || this.monde.pouvoirs.zones.some((z) => z.genre === 'gel' && z.x === g.x && z.y === g.y && this.seVoit(z)))); }

  /** L'ardeur d'un camp : la rage des Gorvaks, le midi des Solariens. Rend sa couleur, ou null. */
  ardeur(camp) {
    const c = this.monde.pouvoirs.camp(camp);
    if (!c) return null;
    if (c.genre === 'rage') return this.monde.time < c.jusque ? ROUGE : null;
    return c.genre === 'zenith' && c.midi ? OR : null;
  }

  ardents() {
    const w = this.monde, r = [];
    if (!w.pouvoirs.actifs) return r;
    const couleurs = w.players.map((_, i) => this.ardeur(i));
    if (!couleurs.some(Boolean)) return r;
    for (const u of w.units) {
      const c = couleurs[u.playerIndex];
      if (!c || u.dead || u.garrisonedIn || u.isAnimal || u.def.naval || (u.isVillager && c === OR)) continue;
      if (u.playerIndex !== w.humanIndex && !w.isVisible(u.x, u.y)) continue;
      r.push([u, c]);
    }
    return r;
  }

  // --- La vue classique : au sol, sous les troupes -------------------------------------

  /** (La toile est réglée en pixels monde.) */
  sous(ctx) {
    const w = this.monde, t = this.temps;
    if (!w.pouvoirs.actifs) return;
    ctx.save();
    for (const g of this.gelsVus()) { ctx.globalAlpha = g.force; ctx.drawImage(g.toile, g.x - g.cote / 2, g.y - g.cote / 2, g.cote, g.cote); }
    this.petales.sous(ctx);
    this.jungle.sous(ctx);
    for (const z of w.pouvoirs.zones) {
      if (!this.seVoit(z)) continue;
      if (z.genre === 'maree') this.poserLEau(ctx, z);
      else if (z.genre === 'gel' || z.genre === 'levee' || z.genre === 'petales' || z.genre === 'jungle') continue;   // (posé plus haut, avec ceux qui fondent ; js/rendu-ossements.js, js/rendu-petales.js, js/rendu-jungle.js)
      else for (const [x, y, r, c, a] of this.cerclesDe(z)) this.cercleAuSol(ctx, x, y, r, c, a, t);
    }
    const remous = w.pouvoirs.zones.filter((z) => z.genre === 'maree' && this.seVoit(z));
    if (remous.length) {
      ctx.strokeStyle = '#eafcff'; ctx.lineWidth = 1;
      for (const u of w.units) {
        if (u.dead || u.garrisonedIn || !remous.some((z) => Math.hypot(u.x - z.x, u.y - z.y) < z.rayon * montee(z) * 0.96)) continue;
        for (let i = 0; i < 2; i++) {
          const p = (t * 0.8 + i * 0.5 + (u.id % 7) / 7) % 1, r = u.radius * (0.7 + p * 0.9);
          ctx.globalAlpha = 0.6 * (1 - p); ctx.beginPath(); ctx.ellipse(u.x, u.y + u.radius * 0.45, r, r * 0.5, 0, 0, TOUR); ctx.stroke();
        }
      }
    }
    for (const [u, c] of this.ardents()) lueur(ctx, u.x, u.y + u.radius * 0.45, u.radius * 2.3, c, 0.85 + 0.15 * Math.sin(t * 7 + u.id), 0.62);
    ctx.restore();
  }

  /** Les cercles d'un sort posé : [x, y, rayon, couleur, force]. */
  cerclesDe(z) {
    if (z.genre === 'pluie') return [[z.x, z.y, z.rayon, ASTRE, Math.min(1, z.age * 4, (z.vie - z.age) * 3)]];
    if (z.genre === 'dome') return [[z.x, z.y, z.rayon, ASTRE_VIF, Math.min(1, z.age * 3, (z.vie - z.age) * 2)]];
    if (z.genre === 'portail') { const a = Math.min(1, z.age * 2, (z.vie - z.age) * 2); return [[z.x, z.y, z.rayon, ASTRE, a], [z.x2, z.y2, z.rayon, ASTRE, a]]; }
    return [];
  }

  /** Un cercle de lumière gravé au sol : deux anneaux, des signes qui tournent. */
  cercleAuSol(ctx, x, y, r, couleur, a, t) {
    if (a <= 0) return;
    lueur(ctx, x, y, r * 1.15, couleur, 0.42 * a);
    ctx.strokeStyle = couleur; ctx.fillStyle = '#f2f6ff';
    ctx.globalAlpha = 0.95 * a; ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(x, y, r, 0, TOUR); ctx.stroke();
    ctx.globalAlpha = 0.6 * a; ctx.lineWidth = 1; ctx.beginPath(); ctx.arc(x, y, r * 0.86, 0, TOUR); ctx.stroke();
    const n = r > 60 ? 12 : 6;
    for (let i = 0; i < n; i++) { const b = (i / n) * TOUR + t * 0.35; ctx.globalAlpha = 0.9 * a; brillant(ctx, x + Math.cos(b) * r * 0.93, y + Math.sin(b) * r * 0.93, Math.min(6, r * 0.1), b); }
  }

  /** L'eau d'une marée, peinte sur sa toile (une image sur deux suffit à l'œil), puis posée au sol. */
  poserLEau(ctx, z) {
    const m = montee(z), t = this.temps, camp = this.monde.players[z.camp].color;
    if (m <= 0.02) return;
    let c = this.toiles.get(z.id);
    if (!c) { c = document.createElement('canvas'); c.width = c.height = COTE_EAU; c.peinte = -9; this.toiles.set(z.id, c); }
    if (this.rendu.frame - c.peinte > 1) {
      c.peinte = this.rendu.frame;
      const g = c.getContext('2d'), n = COTE_EAU, o = n / 2, R = o * 0.9 * m, eau = lumiereDeLEau();
      const bord = (k) => { g.beginPath(); for (let i = 0; i < 180; i++) { const a = (i / 180) * TOUR, r = R * k * bordDeLEau(a, t); g.lineTo(o + Math.cos(a) * r, o + Math.sin(a) * r); } g.closePath(); };
      g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1; g.clearRect(0, 0, n, n);
      g.save(); bord(1); g.clip();
      const f = g.createRadialGradient(o, o, 0, o, o, R * 1.05);
      f.addColorStop(0, 'rgba(12,84,132,.88)'); f.addColorStop(0.62, 'rgba(24,126,166,.80)'); f.addColorStop(0.9, 'rgba(82,186,198,.66)'); f.addColorStop(1, 'rgba(176,232,226,.60)');
      g.fillStyle = f; g.fillRect(0, 0, n, n);
      // Deux nappes de reflets qui glissent l'une sur l'autre.
      g.globalCompositeOperation = 'lighter';
      for (const [vx, vy, e, a] of [[9, 5, 1.0, 0.30], [-6, 8, 1.45, 0.24]]) {
        const p = 128 * e, dx = ((t * vx) % p) - p, dy = ((t * vy) % p) - p;
        g.globalAlpha = a;
        for (let y = dy; y < n; y += p) for (let x = dx; x < n; x += p) g.drawImage(eau, x, y, p, p);
      }
      // De petites lames courent vers le bord, rompues çà et là : de l'écume en grains, jamais un trait.
      g.globalCompositeOperation = 'source-over';
      const mousse = (k, n0, taille, a0, large) => {
        for (let i = 0; i < n0; i++) {
          const a = ((i + alea(i * 3.1)) / n0) * TOUR, trou = Math.sin(a * 4 + k * 9) + Math.sin(a * 7 - t * 0.5 + k * 5) * 0.8;
          if (large < 0 && trou < 0.1) continue;
          const r = R * k * bordDeLEau(a, t) + (alea(i * 7.7) - 0.6) * Math.abs(large), d = taille * (0.5 + alea(i * 1.3));
          g.globalAlpha = a0 * (0.45 + 0.55 * alea(i * 5.9)); g.beginPath(); g.ellipse(o + Math.cos(a) * r, o + Math.sin(a) * r, d * 1.5, d * 0.8, a + 1.57, 0, TOUR); g.fill();
        }
      };
      g.fillStyle = '#ffffff';
      for (let i = 0; i < 3; i++) { const u = (t * 0.2 + i / 3) % 1; mousse(0.5 + 0.44 * u, 150, 2.1, 0.62 * Math.sin(u * Math.PI), -5); }
      g.globalAlpha = 0.75; g.strokeStyle = camp.light; g.lineWidth = 1.5; bord(0.935); g.stroke();
      g.restore();
      g.fillStyle = '#d8f4f2'; mousse(1, 260, 3.6, 0.5, 13); g.fillStyle = '#ffffff'; mousse(1, 300, 2.4, 0.95, 7);
    }
    ctx.globalAlpha = Math.min(1, m * 1.6);
    const cote = (z.rayon * 2) / 0.9;
    ctx.drawImage(c, z.x - cote / 2, z.y - cote / 2, cote, cote);
  }

  /** Un puits, à sa place dans l'ordre du peintre (vue classique). */
  dessinerPuits(p) {
    const { ctx } = this.rendu, im = imageDuPuits(), c = PUITS.cote * TILE;
    ctx.save();
    ctx.globalAlpha = 0.30; ctx.fillStyle = '#0c1006'; ctx.beginPath(); ctx.ellipse(p.x + 4, p.y + 4, c * 0.43, c * 0.31, 0, 0, TOUR); ctx.fill();
    ctx.globalAlpha = 1;
    if (im) ctx.drawImage(im, p.x - c * PUITS.ax, p.y - c * PUITS.ay, c, c);
    else { ctx.fillStyle = '#8d8676'; ctx.beginPath(); ctx.ellipse(p.x, p.y, 24, 17, 0, 0, TOUR); ctx.fill(); ctx.fillStyle = '#5b62ff'; ctx.beginPath(); ctx.ellipse(p.x, p.y, 16, 11, 0, 0, TOUR); ctx.fill(); }
    ctx.restore();
  }

  // --- La vue à 360° : les mêmes choses, posées au sol par ses marques -------------------

  marques(vue) {
    const w = this.monde, t = this.temps;
    if (!w.pouvoirs.actifs) return;
    const cl = (c) => rvb(c).map((v) => v / 255);
    for (const g of this.gelsVus()) vue.poserAPlat(g.toile, g.version, g.x, g.y, g.cote, g.force);
    this.petales.marques(vue);
    this.jungle.marques(vue);
    for (const z of w.pouvoirs.zones) {
      if (!this.seVoit(z) || z.genre === 'gel' || z.genre === 'petales' || z.genre === 'jungle') continue;
      if (z.genre === 'maree') { const m = montee(z), r = z.rayon * m; if (m > 0.02) vue.marquer(9, z.x, z.y, r * 1.08, r * 1.08, 0, cl(w.players[z.camp].color.light), Math.min(1, m * 1.6)); continue; }
      for (const [x, y, r, c, a] of this.cerclesDe(z)) {
        if (a <= 0) continue;
        vue.marquer(0, x, y, r * 1.15, r * 1.15, 0, cl(c), 0.5 * a);
        vue.marquer(2, x, y, r, r, 0, cl(c), 0.95 * a, 2 / r);
        vue.marquer(2, x, y, r * 0.86, r * 0.86, t * 0.35, cl(ASTRE_VIF), 0.6 * a, 1.2 / r, 0.92);
      }
    }
    for (const [u, c] of this.ardents()) vue.marquer(0, u.x, u.y, u.radius * 1.9, u.radius * 1.9, 0, cl(c), 0.55 + 0.15 * Math.sin(t * 7 + u.id));
    const im = w.pouvoirs.puits.length ? imageDuPuits() : null, l = im ? vue.dresses(im) : null, c = PUITS.cote;
    for (const p of w.pouvoirs.puits) {
      if (!vue.connu(p.tx, p.ty) || this.rendu.surLesPlanches(p) || !vue.dansLeCadre(p.x / TILE, 0.3, p.y / TILE, 2)) continue;
      vue.marquer(0, p.x + 4, p.y + 3, c * TILE * 0.5, c * TILE * 0.5, 0, [0.04, 0.05, 0.02], 0.55);
      if (l) l.poser(p.x / TILE, 0, p.y / TILE, 1, 0, 0, 1, 1, -c * PUITS.ax, c * PUITS.ay, c, c);
    }
  }

  // --- Par-dessus les troupes, dans les deux vues ------------------------------------------

  dessus(ctx, P) {
    const w = this.monde, t = this.temps;
    if (!w.pouvoirs.actifs) return;
    ctx.save();
    for (const p of w.pouvoirs.puits) if (this.rendu.fogMasque.connu[p.ty * w.map.w + p.tx] && !this.rendu.surLesPlanches(p)) this.lumiereDuPuits(ctx, P, p, t);
    this.petales.dessus(ctx, P);
    this.jungle.dessus(ctx, P);
    ctx.globalCompositeOperation = 'lighter';
    for (const [u, c] of this.ardents()) this.braises(ctx, P, u, c, t);
    for (const z of w.pouvoirs.zones) {
      if (!this.seVoit(z) && z.genre !== 'portail') continue;
      if (z.genre === 'maree') this.gouttes(ctx, P, z, t);
      else if (z.genre === 'pluie') this.etoiles(ctx, P, z);
      else if (z.genre === 'dome') this.dome(ctx, P, z, t);
      else if (z.genre === 'portail') this.portail(ctx, P, z, t, (x, y) => w.isVisible(x, y));
      else if (z.genre === 'gel') this.flocons(ctx, P, z, t);
    }
    for (const fx of w.effects) {
      if (fx.kind === 'butin') this.butin(ctx, P, fx);
      else if (fx.kind === 'passage' || fx.kind === 'pare') {
        const s = P(fx.x, fx.y, fx.kind === 'pare' ? 16 : 12), v = fx.life / fx.max;
        if (!s || !w.isVisible(fx.x, fx.y)) continue;
        lueur(ctx, s.x, s.y, (fx.kind === 'pare' ? 13 : 30) * (1.3 - v * 0.5) * s.k, ASTRE_VIF, v);
        ctx.globalAlpha = v; ctx.fillStyle = '#ffffff'; brillant(ctx, s.x, s.y, (fx.kind === 'pare' ? 8 : 17) * v * s.k, v * 2);
      }
    }
    ctx.restore();
  }

  /** Au-dessus d'un puits : l'eau qui brille, trois étoiles qui s'en élèvent. */
  lumiereDuPuits(ctx, P, p, t) {
    const s = P(p.x, p.y, 6);
    if (!s) return;
    ctx.globalCompositeOperation = 'lighter';
    lueur(ctx, s.x, s.y, 25 * s.k, ASTRE, 0.38 + 0.10 * Math.sin(t * 1.7 + p.tx), 0.7);
    ctx.fillStyle = '#e9f2ff';
    for (let i = 0; i < 5; i++) {
      const u = (t * 0.21 + i / 5 + alea(p.tx + p.ty * 7)) % 1, a = i * 2.4 + p.ty, q = P(p.x + Math.cos(a + u) * 11 * (1 - u * 0.5), p.y + Math.sin(a + u) * 8 * (1 - u * 0.5), 5 + u * 46);
      if (!q) continue;
      ctx.globalAlpha = Math.sin(u * Math.PI) * 0.95; brillant(ctx, q.x, q.y, (2 + 3.4 * alea(i + p.tx)) * q.k, t + i);
    }
    ctx.globalCompositeOperation = 'source-over';
  }

  /** Des braises qui montent d'un guerrier. */
  braises(ctx, P, u, c, t) {
    const corps = P(u.x, u.y, 15);
    if (corps) lueur(ctx, corps.x, corps.y, 24 * corps.k, c, 0.42 + 0.10 * Math.sin(t * 9 + u.id));
    for (let i = 0; i < 4; i++) {
      const v = (t * 1.1 + i / 4 + alea(u.id + i)) % 1, a = alea(u.id * 3 + i) * TOUR, s = P(u.x + Math.cos(a) * u.radius * 0.7, u.y + Math.sin(a) * u.radius * 0.4, 4 + v * 30);
      if (s) { lueur(ctx, s.x, s.y, (5.4 - 2.6 * v) * s.k, c, (1 - v) * 0.95); lueur(ctx, s.x, s.y, (2.2 - v) * s.k, '#fff2c0', 1 - v); }
    }
  }

  /** La marée soigne les siens : des gouttes de lumière qui montent de ceux qui en ont besoin. */
  gouttes(ctx, P, z, t) {
    const w = this.monde, r2 = (z.rayon * montee(z)) ** 2;
    if (z.age < POUVOIRS.maree.montee) return;
    for (const u of w.units) {
      if (u.dead || u.garrisonedIn || u.isVillager || u.hp >= u.maxHp || !w.allies(u.playerIndex, z.camp) || (u.x - z.x) ** 2 + (u.y - z.y) ** 2 > r2) continue;
      for (let i = 0; i < 2; i++) { const v = (t * 0.8 + i / 2 + alea(u.id)) % 1, s = P(u.x + Math.cos(u.id + i * 3) * 7, u.y + 2, 4 + v * 30); if (s) lueur(ctx, s.x, s.y, 3.6 * s.k, '#7fffe0', Math.sin(v * Math.PI)); }
    }
  }

  /** L'air d'un Grand Gel : quelques flocons, des éclats sur la glace, et du givre aux pieds de l'ennemi qui y encaisse davantage. */
  flocons(ctx, P, z, t) {
    const w = this.monde, f = forceDuGel(z), r = z.rayon;
    for (let i = 0; i < 26; i++) {
      const v = (t * (0.10 + 0.07 * alea(i)) + alea(i * 3.3)) % 1, a = alea(i * 1.7 + z.id) * TOUR + v * 0.9, d = Math.sqrt(alea(i * 5.1 + z.id)) * r * 0.95, s = P(z.x + Math.cos(a) * d, z.y + Math.sin(a) * d, 58 * (1 - v));
      if (s) lueur(ctx, s.x, s.y, (1.3 + 1.2 * alea(i * 9)) * s.k, '#f4fbff', f * 0.85 * Math.sin(v * Math.PI));
    }
    ctx.fillStyle = '#ffffff';
    for (let i = 0; i < 6; i++) {
      const u = (t * 0.45 + alea(i * 2.3)) % 1, n = Math.floor(t * 0.45 + alea(i * 2.3)), a = alea(i * 4.1 + n) * TOUR, d = Math.sqrt(alea(i * 6.7 + n)) * r * 0.9, s = P(z.x + Math.cos(a) * d, z.y + Math.sin(a) * d, 1);
      if (s) { ctx.globalAlpha = f * Math.sin(u * Math.PI) * 0.9; brillant(ctx, s.x, s.y, 3.4 * s.k * Math.sin(u * Math.PI), 0.4); }
    }
    for (const u of w.units) {
      if (u.dead || u.garrisonedIn || !w.pouvoirs.cassante(u) || (u.x - z.x) ** 2 + (u.y - z.y) ** 2 > r * r || !w.isVisible(u.x, u.y)) continue;
      const s = P(u.x, u.y + u.radius * 0.3, 5);
      if (s) lueur(ctx, s.x, s.y, u.radius * 1.9 * s.k, '#a9dcff', 0.42 * f, 0.7);
    }
  }

  /** La pluie : à chaque vague, une volée d'étoiles tombe dans le cercle, et chacune éclate au sol. */
  etoiles(ctx, P, z) {
    const p = POUVOIRS.etoiles.pluie, N = 13, VOL = 0.42;
    for (let k = 0; k < p.vagues; k++) for (let i = 0; i < N; i++) {
      const g = z.id * 97 + k * 31 + i, quand = p.delai + k * p.ecart + (alea(g) - 0.5) * 0.36, d = z.age - quand;
      if (d < -VOL || d > 0.4) continue;
      const a = alea(g + 0.3) * TOUR, r = Math.sqrt(alea(g + 0.6)) * z.rayon * 0.96, x = z.x + Math.cos(a) * r, y = z.y + Math.sin(a) * r;
      if (d < 0) {
        const u = -d / VOL, tete = P(x + u * 110, y - u * 26, u * 250), v = Math.min(1, u + 0.32), queue = P(x + v * 110, y - v * 26, v * 250);
        if (!tete || !queue) continue;
        ctx.lineCap = 'round';
        for (const [c, l, f] of [[ASTRE, 7, 0.32], [ASTRE_VIF, 3, 0.65], ['#ffffff', 1.2, 1]]) { ctx.globalAlpha = f; ctx.strokeStyle = c; ctx.lineWidth = l * tete.k; ctx.beginPath(); ctx.moveTo(tete.x, tete.y); ctx.lineTo(queue.x, queue.y); ctx.stroke(); }
        ctx.lineCap = 'butt';
        lueur(ctx, tete.x, tete.y, 13 * tete.k, ASTRE_VIF, 0.95); ctx.globalAlpha = 1; ctx.fillStyle = '#ffffff'; brillant(ctx, tete.x, tete.y, 9 * tete.k, d * 9);
      } else {
        const s = P(x, y, 2), v = 1 - d / 0.4;
        if (!s) continue;
        lueur(ctx, s.x, s.y, (20 + 16 * (1 - v)) * s.k, ASTRE, v * 0.9, 0.7); lueur(ctx, s.x, s.y, 12 * s.k, '#ffffff', v * v);
        ctx.globalAlpha = v; ctx.fillStyle = '#ffffff'; brillant(ctx, s.x, s.y - 3 * s.k, 13 * v * s.k, 0.4);
      }
    }
  }

  /** Le dôme : une coque de verre et de lumière, son contour pris sur la demi-sphère elle-même (juste dans les deux vues). */
  dome(ctx, P, z, t) {
    const f = Math.min(doux(z.age / 0.5), doux((z.vie - z.age) / 0.6)), R = z.rayon * (0.6 + 0.4 * f);
    if (f <= 0.02) return;
    const pt = (a, e) => P(z.x + Math.cos(a) * Math.cos(e) * R, z.y + Math.sin(a) * Math.cos(e) * R, Math.sin(e) * R * 0.86);
    const nuage = [];
    for (let j = 0; j < 6; j++) for (let i = 0; i < 24; i++) { const q = pt((i / 24) * TOUR, (j / 6) * (Math.PI / 2)); if (!q) return; nuage.push(q); }
    const haut = pt(0, Math.PI / 2), sol = P(z.x, z.y, 0);
    if (!haut || !sol) return;
    nuage.push(haut);
    const coque = enveloppe(nuage), trace = () => { ctx.beginPath(); coque.forEach((q) => ctx.lineTo(q.x, q.y)); ctx.closePath(); };
    const x0 = Math.min(...coque.map((q) => q.x)), x1 = Math.max(...coque.map((q) => q.x)), y0 = Math.min(...coque.map((q) => q.y)), y1 = Math.max(...coque.map((q) => q.y)), mx = (x0 + x1) / 2, my = (y0 + y1) / 2, k = sol.k;
    ctx.globalCompositeOperation = 'source-over';
    const g = ctx.createRadialGradient(mx, my, 0, mx, my, Math.max(x1 - x0, y1 - y0) / 2);
    g.addColorStop(0, 'rgba(120,150,255,.05)'); g.addColorStop(0.68, 'rgba(110,120,255,.17)'); g.addColorStop(0.92, 'rgba(120,130,255,.42)'); g.addColorStop(1, 'rgba(190,215,255,.70)');
    ctx.globalAlpha = f; ctx.fillStyle = g; trace(); ctx.fill();
    ctx.globalCompositeOperation = 'lighter';
    ctx.save(); trace(); ctx.clip();
    // Les nervures qui tournent lentement, et le jour qui glisse sur le verre.
    ctx.strokeStyle = ASTRE_VIF; ctx.lineWidth = 0.9 * k;
    for (let i = 0; i < 9; i++) {
      const a = (i / 9) * TOUR + t * 0.16; ctx.globalAlpha = 0.20 * f; ctx.beginPath();
      for (let j = 0; j <= 9; j++) { const q = pt(a, (j / 9) * (Math.PI / 2)); if (q) ctx.lineTo(q.x, q.y); }
      ctx.stroke();
    }
    lueur(ctx, mx - (x1 - x0) * 0.20, y0 + (y1 - y0) * 0.22, (x1 - x0) * 0.24, '#ffffff', 0.62 * f, 0.62);
    ctx.restore();
    ctx.globalAlpha = 0.85 * f; ctx.strokeStyle = '#d6e6ff'; ctx.lineWidth = 1.4 * k; trace(); ctx.stroke();
    ctx.fillStyle = '#ffffff';
    for (let i = 0; i < 10; i++) { const a = i * 2.4 + t * 0.3, e = 0.2 + alea(i + z.id) * 1.2, q = pt(a, e); if (q) { ctx.globalAlpha = f * Math.max(0, Math.sin(t * 2.2 + i * 1.9)); brillant(ctx, q.x, q.y, 5 * k, a); } }
  }

  /** Le portail : d'abord une lumière qui monte aux deux endroits, puis deux arches où elle tourne. */
  portail(ctx, P, z, t, ici) {
    const p = POUVOIRS.etoiles.portail, ouvre = clamp(z.age / p.ouverture, 0, 1), fin = doux((z.vie - z.age) / 0.7), ouvert = doux((z.age - p.ouverture) / 0.45) * fin;
    for (const [x, y, sens] of [[z.x, z.y, 1], [z.x2, z.y2, -1]]) {
      if (!ici(x, y)) continue;
      const bas = P(x, y, 0);
      if (!bas) continue;
      const k = bas.k, h = (90 + 170 * ouvre) * k, l = (3 + 11 * ouvre) * k, a = (0.35 + 0.5 * ouvre) * (1 - 0.72 * ouvert) * fin;
      for (const [c, q, f, m] of [['#5a4bff', 2.2, 0.55, 'source-over'], ['#8f9bff', 1.1, 0.8, 'source-over'], ['#ffffff', 0.36, 0.8, 'lighter']]) {
        ctx.globalCompositeOperation = m;
        const g = ctx.createLinearGradient(0, bas.y, 0, bas.y - h), [r, v, b] = rvb(c);
        g.addColorStop(0, `rgba(${r},${v},${b},1)`); g.addColorStop(1, `rgba(${r},${v},${b},0)`);
        ctx.globalAlpha = a * f; ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(bas.x - l * q, bas.y); ctx.lineTo(bas.x - l * q * 0.35, bas.y - h); ctx.lineTo(bas.x + l * q * 0.35, bas.y - h); ctx.lineTo(bas.x + l * q, bas.y); ctx.closePath(); ctx.fill();
      }
      ctx.fillStyle = '#ffffff';
      for (let i = 0; i < 6; i++) { const u = (t * (0.4 + 0.5 * ouvre) + i / 6) % 1, b = i * 2.1 + t * 2 * sens; ctx.globalAlpha = Math.sin(u * Math.PI) * fin * (0.4 + 0.6 * ouvre); brillant(ctx, bas.x + Math.cos(b) * 15 * k * (1 - u * 0.6), bas.y - u * h * 0.6 + Math.sin(b) * 6 * k, 4.5 * k, t + i); }
      if (ouvert > 0.02) this.arche(ctx, bas.x, bas.y, k, ouvert, t * sens);
    }
  }

  /** Par-dessus le brouillard et la lumière : la visée, et la lumière d'un portail — elle se voit de partout, même là où l'on ne voit pas la carte. */
  auLoin(ctx, P) {
    const w = this.monde;
    for (const z of w.pouvoirs.zones) {
      if (z.genre !== 'portail') continue;
      ctx.save(); ctx.globalCompositeOperation = 'lighter';
      this.portail(ctx, P, z, this.temps, (x, y) => !w.isVisible(x, y));
      ctx.restore();
    }
    this.viser(ctx, P);
  }

  /** Sur la mini-carte : les puits connus, les cercles en cours, et les deux bouts d'un portail — ceux d'en face aussi. */
  surLaCarte(ctx, k) {
    const w = this.monde, connu = this.rendu.fogMasque.connu, un = k / TILE;
    if (!w.pouvoirs.actifs) return;
    ctx.save();
    for (const p of w.pouvoirs.puits) {
      if (!connu[p.ty * w.map.w + p.tx]) continue;
      ctx.fillStyle = '#1b1658'; brillant(ctx, p.x * un, p.y * un, Math.max(6, k * 2.7)); ctx.fillStyle = '#c9d8ff'; brillant(ctx, p.x * un, p.y * un, Math.max(4.4, k * 2));
    }
    for (const z of w.pouvoirs.zones) {
      const c = z.genre === 'maree' ? '#5fe0ff' : z.genre === 'gel' ? '#eef9ff' : z.genre === 'levee' ? '#5dff8e' : z.genre === 'petales' ? '#ffb3cd' : z.genre === 'jungle' ? '#8fe05a' : '#b9a9ff', pouls = 0.65 + 0.35 * Math.sin(this.temps * 6);
      ctx.strokeStyle = c; ctx.lineWidth = 1.6;
      if (z.genre === 'portail') for (const [x, y] of [[z.x, z.y], [z.x2, z.y2]]) { ctx.globalAlpha = pouls; ctx.beginPath(); ctx.arc(x * un, y * un, Math.max(5, k * 2.4), 0, TOUR); ctx.stroke(); }
      else if (this.seVoit(z)) { ctx.globalAlpha = 0.9; ctx.beginPath(); ctx.arc(z.x * un, z.y * un, Math.max(3, z.rayon * un), 0, TOUR); ctx.stroke(); }
    }
    ctx.restore();
  }

  /** L'arche (le même objet que l'icône), et la lumière qui y tourne. */
  arche(ctx, x, y, k, f, t) {
    const cote = 88 * k * f, im = objetRendu('portailAstral'), cx = x - cote * 0.01, cy = y - cote * 0.40, R = cote * 0.255;
    ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 0.35 * f; ctx.fillStyle = '#0a0a18';
    ctx.beginPath(); ctx.ellipse(x + 4 * k, y + 1.5 * k, cote * 0.40, cote * 0.12, 0, 0, TOUR); ctx.fill();
    ctx.globalAlpha = f;
    if (im) ctx.drawImage(im, x - cote / 2, y - cote * 0.86, cote, cote);
    ctx.save();
    ctx.translate(cx, cy); ctx.scale(R, R);
    const g = ctx.createRadialGradient(0, 0, 0, 0, 0, 1);
    g.addColorStop(0, 'rgba(226,238,255,1)'); g.addColorStop(0.28, 'rgba(120,140,255,1)'); g.addColorStop(0.72, 'rgba(58,44,196,1)'); g.addColorStop(1, 'rgba(22,14,92,1)');
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(0, 0, 1, 0, TOUR); ctx.fill();
    ctx.globalCompositeOperation = 'lighter'; ctx.lineCap = 'round';
    for (let i = 0; i < 5; i++) {
      const tour = (i / 5) * TOUR + t * 2.2;
      ctx.strokeStyle = i % 2 ? '#7f9dff' : '#cfe0ff';
      for (let j = 0; j < 14; j++) { const u = j / 14, v = (j + 1) / 14, a = tour + u * 3.8, b = tour + v * 3.8; ctx.lineWidth = 0.03 + 0.11 * Math.sin(u * Math.PI); ctx.globalAlpha = (0.75 - 0.6 * u) * f; ctx.beginPath(); ctx.moveTo(Math.cos(a) * u * 0.94, Math.sin(a) * u * 0.94); ctx.lineTo(Math.cos(b) * v * 0.94, Math.sin(b) * v * 0.94); ctx.stroke(); }
    }
    ctx.restore();
    ctx.globalCompositeOperation = 'lighter'; lueur(ctx, cx, cy, cote * 0.72, ASTRE, 0.45 * f);
  }

  /** Ce que rapporte un ennemi abattu, vivres et or ensemble, au-dessus de lui (le joueur seul le voit : c'est à lui). */
  butin(ctx, P, fx) {
    const v = 1 - fx.life / fx.max, s = P(fx.x, fx.y, 18 + v * 26);
    if (!s) return;
    ctx.save();
    ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = Math.min(1, (1 - v) * 2.4);
    ctx.font = `800 ${Math.max(9, 12 * s.k)}px Alegreya Sans, system-ui, sans-serif`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
    ctx.lineWidth = 3.2 * s.k; ctx.strokeStyle = 'rgba(30,16,4,.9)'; ctx.strokeText(`+${fx.montant}`, s.x, s.y); ctx.fillStyle = '#ffd257'; ctx.fillText(`+${fx.montant}`, s.x, s.y);
    ctx.restore();
  }

  // --- La visée ------------------------------------------------------------------------------

  /** Le cercle que le doigt promène : bleu là où le pouvoir peut partir, rouge ailleurs. */
  viser(ctx, P) {
    const v = this.visee;
    if (!v) return;
    ctx.save();
    if (v.depart) this.cercleVise(ctx, P, v.depart.x, v.depart.y, v.rayon, '#9fc4ff');
    if (v.x !== undefined) {
      const c = v.bon ? '#5cc0ff' : '#ff5a45';
      if (v.depart) { const a = P(v.depart.x, v.depart.y, 0), b = P(v.x, v.y, 0); if (a && b) { ctx.globalAlpha = 0.8; ctx.strokeStyle = c; ctx.lineWidth = 2 * a.k; ctx.setLineDash([7 * a.k, 6 * a.k]); ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke(); ctx.setLineDash([]); } }
      this.cercleVise(ctx, P, v.x, v.y, v.rayon, c);
    }
    ctx.restore();
  }

  cercleVise(ctx, P, x, y, r, c) {
    const pts = [];
    for (let i = 0; i < 44; i++) { const a = (i / 44) * TOUR, q = P(x + Math.cos(a) * r, y + Math.sin(a) * r, 0); if (!q) return; pts.push(q); }
    ctx.beginPath(); pts.forEach((q) => ctx.lineTo(q.x, q.y)); ctx.closePath();
    ctx.globalAlpha = 0.20; ctx.fillStyle = c; ctx.fill();
    ctx.globalAlpha = 0.55; ctx.strokeStyle = '#0a0f18'; ctx.lineWidth = 4.4 * pts[0].k; ctx.stroke();
    ctx.globalAlpha = 1; ctx.strokeStyle = c; ctx.lineWidth = 2.2 * pts[0].k; ctx.stroke();
  }

  // --- La lumière de midi (vue classique ; la vue à 360° dore son propre jour) ---------------------

  lumiere(ctx, w, h) {
    if (this.midi <= 0) return;
    ctx.save();
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.globalCompositeOperation = 'soft-light'; ctx.globalAlpha = this.midi; ctx.fillStyle = 'rgba(255,164,40,.62)'; ctx.fillRect(0, 0, w, h);
    ctx.globalCompositeOperation = 'lighter';
    const g = ctx.createLinearGradient(0, 0, w * 0.45, h * 0.8);
    g.addColorStop(0, 'rgba(255,190,96,.22)'); g.addColorStop(0.5, 'rgba(255,170,60,.09)'); g.addColorStop(1, 'rgba(255,150,40,0)');
    ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
    ctx.restore();
  }
}

/** Le contour convexe d'un nuage de points de l'écran. */
function enveloppe(pts) {
  const p = [...pts].sort((a, b) => a.x - b.x || a.y - b.y), croix = (o, a, b) => (a.x - o.x) * (b.y - o.y) - (a.y - o.y) * (b.x - o.x);
  const moitie = (l) => { const h = []; for (const q of l) { while (h.length > 1 && croix(h[h.length - 2], h[h.length - 1], q) <= 0) h.pop(); h.push(q); } h.pop(); return h; };
  return [...moitie(p), ...moitie(p.reverse())];
}

/** Cette ressource est-elle un puits d'étoiles ? (Les vues ne la peignent pas comme un arbre ou un filon.) */
export const estUnPuits = (res) => res.type === POUSSIERE;
