// ---------------------------------------------------------------------------
// Ce que l'on voit de « la Jungle avance » (js/pouvoirs.js), pour l'œil seulement : des lianes qui courent au sol depuis le
// milieu, puis des plantes qui sortent de terre derrière elles, les grandes au bord, les basses au milieu ; à la fin, tout rentre.
// Et les gouttes vertes d'une blessure empoisonnée.
//
// Comme js/rendu-petales.js, appelé par js/rendu-pouvoirs.js. Les plantes sont de vraies images (assets/jungle.webp), chacune à
// son rang parmi les troupes : on passe devant ou derrière elles, dans les deux vues. Rien n'est gardé d'une image à l'autre que
// leur place, tirée du numéro de la zone. Celles que frôle une troupe s'agitent.
// ---------------------------------------------------------------------------

import { TILE } from './config.js';
import { BLOCK, TERRAIN } from './map.js';
import { POUVOIRS } from './pouvoirs.js';
import { PLANTES, TAPIS } from './plantes-planche.js';
import { alea, TOUR } from './rendu-pouvoirs.js';
import { spriteDe } from './sprites.js';
import { clamp } from './utils.js';

const GRANDES = ['bambou', 'fougere-0', 'bananier-1', 'heliconia', 'monstera-0', 'fougere-0', 'bananier-0', 'oreilles'];
const MOYENNES = ['fougere-1', 'monstera-1', 'oreilles', 'heliconia'], BASSES = ['basse-0', 'basse-1', 'basse-2', 'basse-0'];
const RENTRE = 1.6;   // ce que la jungle met à se retirer, en secondes
const COTE = TAPIS[2];

/** La planche des plantes, ou null tant qu'elle n'est pas arrivée. */
const planche = () => { const s = spriteDe('jungle'); return s && s.variantes ? s.variantes.bleu : null; };
/** Une pousse : elle dépasse un peu sa taille, puis s'y tient. */
const pousse = (t) => (t <= 0 ? 0 : t >= 1 ? 1 : 1 + 1.9 * (t - 1) ** 3 + 0.9 * (t - 1) ** 2);

export class RenduJungle {
  constructor(rendu) { this.rendu = rendu; this.lieux = new Map(); }

  /** Les jungles que l'on voit : la nôtre toujours, celle d'en face là où l'on voit la carte. */
  *zones() {
    const w = this.rendu.world;
    if (this.lieux.size) for (const id of this.lieux.keys()) if (!w.pouvoirs.zones.some((z) => z.id === id)) this.lieux.delete(id);
    for (const z of w.pouvoirs.zones) if (z.genre === 'jungle' && (w.allies(z.camp, w.humanIndex) || w.isVisible(z.x, z.y))) yield z;
  }

  /** Où pousse chaque plante d'une zone, une fois pour toutes. */
  lieu(z) {
    let l = this.lieux.get(z.id);
    if (l && l.x === z.x && l.y === z.y) return l;
    const { map } = this.rendu.world, R = z.rayon, plantes = [], g = z.id * 17.3 + z.x * 0.37;
    const poser = (nom, a, q, e) => {
      const x = z.x + Math.cos(a) * q * R, y = z.y + Math.sin(a) * q * R, tx = Math.floor(x / TILE), ty = Math.floor(y / TILE);
      if (!map.inBounds(tx, ty) || map.terrain[map.idx(tx, ty)] === TERRAIN.WATER || (map.blocked[map.idx(tx, ty)] & BLOCK.BUILDING) || plantes.some((p) => Math.hypot(p.x - x, (p.y - y) * 1.3) < 15)) return;
      plantes.push({ x, y, q, e, nom, phase: alea(g + plantes.length * 3.1) * TOUR, vif: 0 });
    };
    // Au sud, devant les troupes, rien de haut : on y verrait mal les siennes.
    for (let i = 0; i < 24; i++) { const a = ((i + alea(g + i)) / 24) * TOUR, devant = Math.sin(a) > 0.35; poser((devant ? MOYENNES : GRANDES)[Math.floor(alea(g + i * 2.3) * (devant ? 4 : 8))], a, 0.86 + 0.12 * alea(g + i * 7.1), 0.86 + 0.26 * alea(g + i * 9.7)); }
    for (let i = 0; i < 64; i++) { const a = i * 2.39996 + g, q = 0.84 * Math.sqrt((i + 0.6) / 64), nord = Math.sin(a) * q < -0.30; poser(nord && i % 3 === 0 ? MOYENNES[i % 4] : BASSES[Math.floor(alea(g + i * 4.9) * 4)], a, q + 0.04 * (alea(g + i * 1.7) - 0.5), 0.80 + 0.30 * alea(g + i * 6.3)); }
    this.lieux.set(z.id, l = { x: z.x, y: z.y, plantes, toile: null, version: 0, peinte: -1, tourne: alea(g) * TOUR });
    return l;
  }

  /** Jusqu'où est sortie cette plante, de 0 à 1 : les lianes arrivent d'abord, du milieu vers le bord. */
  taille(z, p) {
    const m = POUVOIRS.jungle.montee;
    return pousse((z.age - m * (0.12 + 0.62 * p.q)) / 0.7) * clamp((z.vie - z.age - RENTRE * 0.45 * p.q) / (RENTRE * 0.55), 0, 1);
  }

  /** Le tapis de lianes de cette zone, repeint tant qu'il avance ou se retire. */
  tapis(z, l, im) {
    const m = POUVOIRS.jungle.montee, f = Math.min(clamp(z.age / (m * 0.8), 0, 1), clamp((z.vie - z.age) / RENTRE, 0, 1));
    if (!l.toile) { l.toile = document.createElement('canvas'); l.toile.width = l.toile.height = COTE; }
    if (l.peinte !== f && (f === 1 || this.rendu.frame % 2 === 0 || l.peinte < 0)) {
      const g = l.toile.getContext('2d'), o = COTE / 2, r = Math.max(1, o * 1.12 * f);
      l.peinte = f; l.version++;
      g.globalCompositeOperation = 'source-over'; g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, COTE, COTE);
      const terre = g.createRadialGradient(o, o, 0, o, o, o * 0.98); terre.addColorStop(0, 'rgba(20,34,10,.50)'); terre.addColorStop(0.72, 'rgba(22,38,12,.42)'); terre.addColorStop(1, 'rgba(26,44,14,0)');
      g.fillStyle = terre; g.fillRect(0, 0, COTE, COTE);
      g.translate(o, o); g.rotate(l.tourne); g.drawImage(im, TAPIS[0], TAPIS[1], TAPIS[2], TAPIS[3], -o, -o, COTE, COTE); g.setTransform(1, 0, 0, 1, 0, 0);
      if (f < 1) {
        const voile = g.createRadialGradient(o, o, r * 0.72, o, o, r); voile.addColorStop(0, '#000'); voile.addColorStop(1, 'rgba(0,0,0,0)');
        g.globalCompositeOperation = 'destination-in'; g.fillStyle = voile; g.fillRect(0, 0, COTE, COTE);
      }
    }
    return l.toile;
  }

  /** Ce qui bouge là-dedans agite les feuilles. (`dt` : le temps d'une image.) */
  agiter(z, l, dt) {
    const troupes = this.rendu.world.units.filter((u) => !u.dead && !u.garrisonedIn && u.path && Math.abs(u.x - z.x) < z.rayon && Math.abs(u.y - z.y) < z.rayon && this.rendu.world.allies(u.playerIndex, this.rendu.world.humanIndex));
    for (const p of l.plantes) p.vif = troupes.some((u) => Math.abs(u.x - p.x) < 15 && Math.abs(u.y - p.y) < 13) ? Math.min(1, p.vif + dt * 6) : Math.max(0, p.vif - dt * 1.6);
  }

  penche(p, t) { return (this.rendu.eauVive === false ? 0 : 0.025) * Math.sin(t * 1.3 + p.phase) + 0.13 * p.vif * Math.sin(t * 13 + p.phase); }

  // --- La vue classique ---------------------------------------------------------

  sous(ctx) {
    const im = planche();
    for (const z of this.zones()) {
      if (!im) continue;
      const l = this.lieu(z), c = z.rayon * 2.14;
      ctx.drawImage(this.tapis(z, l, im), z.x - c / 2, z.y - c / 2, c, c);
    }
  }

  /** Les plantes prennent leur place dans l'ordre du peintre (Renderer.drawEntities). */
  ranger(liste, vue) {
    const im = planche(), t = this.rendu.horloge || 0, dt = clamp(t - (this.avant ?? t), 0, 0.1);
    this.avant = t;
    if (!im) return;
    for (const z of this.zones()) {
      if (z.x + z.rayon < vue.left - 60 || z.x - z.rayon > vue.right + 60 || z.y + z.rayon < vue.top - 20 || z.y - z.rayon > vue.bottom + 110) continue;
      const l = this.lieu(z);
      this.agiter(z, l, dt);
      for (const p of l.plantes) { const f = this.taille(z, p); if (f > 0.02) liste.push({ kind: 'plante', x: p.x, y: p.y, p, f }); }
    }
  }

  dessiner(ctx, { p, f }) {
    const im = planche(), [x, y, w, h, ax, ay] = PLANTES[p.nom], k = 0.5 * p.e * f;
    if (!im) return;
    ctx.save();
    ctx.translate(p.x, p.y); ctx.transform(k, 0, this.penche(p, this.rendu.horloge || 0) * k, k * (0.75 + 0.25 * f), 0, 0);
    ctx.drawImage(im, x, y, w, h, -ax, -ay, w, h);
    ctx.restore();
  }

  // --- La vue à 360° --------------------------------------------------------------

  marques(vue) {
    const im = planche(), t = this.rendu.horloge || 0, dt = clamp(t - (this.avant ?? t), 0, 0.1);
    this.avant = t;
    if (!im) return;
    for (const z of this.zones()) {
      const l = this.lieu(z), debout = vue.dresses(im);
      this.agiter(z, l, dt);
      vue.poserAPlat(this.tapis(z, l, im), l.version, z.x, z.y, z.rayon * 2.14, 1);
      if (!debout) continue;
      for (const p of l.plantes) {
        const f = this.taille(z, p), [x, y, w, h, ax, ay] = PLANTES[p.nom], k = (0.5 * p.e * f) / TILE, glisse = this.penche(p, t) * h * k * 0.5;
        if (f <= 0.02 || !vue.dansLeCadre(p.x / TILE, 0.5, p.y / TILE, 1.6)) continue;
        debout.poser(p.x / TILE, 0, p.y / TILE, 1, x / im.width, y / im.height, w / im.width, h / im.height, -ax * k + glisse, ay * k, w * k, h * k);
      }
    }
  }

  // --- Dans les deux ----------------------------------------------------------------

  /** Une blessure empoisonnée : des gouttes vertes qui montent et s'effacent. */
  dessus(ctx, P) {
    const w = this.rendu.world, t = this.rendu.horloge || 0;
    ctx.save();
    for (const u of w.units) {
      if (!u.venin || u.dead || u.garrisonedIn || !this.rendu.isEntityVisible(u)) continue;
      for (let i = 0; i < 3; i++) {
        const v = (t * 0.75 + i / 3 + (u.id % 5) / 5) % 1, a = u.id + i * 2.1, s = P(u.x + Math.cos(a) * u.radius * 0.8, u.y + 2, 12 + 24 * v);
        if (!s) continue;
        const r = s.k * (2.1 - 1.1 * v) * (0.8 + 0.4 * alea(u.id + i));
        ctx.globalAlpha = 0.9 * Math.sin(Math.PI * Math.min(1, v * 1.15 + 0.08));
        ctx.fillStyle = '#2f7d1c'; ctx.beginPath(); ctx.arc(s.x, s.y, r * 1.25, 0, TOUR); ctx.fill();
        ctx.fillStyle = '#9be84a'; ctx.beginPath(); ctx.arc(s.x - r * 0.12, s.y - r * 0.12, r * 0.9, 0, TOUR); ctx.fill();
        ctx.fillStyle = '#f0ffd2'; ctx.beginPath(); ctx.arc(s.x - r * 0.35, s.y - r * 0.4, r * 0.3, 0, TOUR); ctx.fill();
      }
    }
    ctx.restore();
  }
}
