// ---------------------------------------------------------------------------
// Ce que l'on voit du Vent des pétales (js/pouvoirs.js), pour l'œil seulement : un tourbillon de pétales de cerisier,
// ceux qui jonchent le sol dessous, et le bord du cercle, plus dense, qui dit jusqu'où il protège.
//
// Mêmes règles que js/rendu-pouvoirs.js, qui l'appelle : `sous` pour la vue classique, `marques` pour celle à 360°, puis
// `dessus` dans les deux. Aucun pétale n'est gardé en mémoire : sa place se calcule à partir de l'heure et de son numéro.
// ---------------------------------------------------------------------------

import { POUVOIRS } from './pouvoirs.js';
import { lueur, alea, TOUR } from './rendu-pouvoirs.js';
import { clamp } from './utils.js';

const ROSE = '#ffb3cd', TEINTES = [['#fff3f7', '#f7a9c4'], ['#ffe3ec', '#ee8fb2'], ['#fffafc', '#fbc4d7']];
const EN_LAIR = 84, AU_BORD = 34;   // pétales qui tournent dans le cercle, et ceux qui courent le long de son bord

const cuits = [];
/** Un pétale de cerisier, la pointe échancrée en haut : trois teintes. */
function petale(i) {
  if (cuits[i]) return cuits[i];
  const c = cuits[i] = document.createElement('canvas'), g = c.getContext('2d'), [clair, vif] = TEINTES[i]; c.width = c.height = 32;
  const d = g.createLinearGradient(16, 2, 16, 30); d.addColorStop(0, clair); d.addColorStop(0.55, clair); d.addColorStop(1, vif);
  g.fillStyle = d; g.strokeStyle = 'rgba(176,72,112,.42)'; g.lineWidth = 1.3;
  g.beginPath(); g.moveTo(16, 30); g.bezierCurveTo(5, 24, 3, 9, 11.5, 3); g.lineTo(16, 8); g.lineTo(20.5, 3); g.bezierCurveTo(29, 9, 27, 24, 16, 30); g.closePath(); g.fill(); g.stroke();
  g.strokeStyle = 'rgba(214,96,140,.38)'; g.lineWidth = 0.9; g.beginPath(); g.moveTo(16, 28); g.lineTo(16, 12); g.stroke();
  return c;
}

let tapis = null;
/** Les pétales tombés, semés en rond, peints une fois pour toutes : plus serrés vers le bord, où le vent les pousse. */
function jonchee() {
  if (tapis) return tapis;
  const c = tapis = document.createElement('canvas'), g = c.getContext('2d'); c.width = c.height = 512;
  for (let i = 0; i < 330; i++) {
    const a = i * 2.39996, r = 244 * Math.sqrt((i + 0.5) / 330) * (0.94 + 0.1 * alea(i * 3.3)), k = 0.26 + 0.15 * alea(i * 5.1);
    if (r > 246) continue;
    g.save(); g.translate(256 + Math.cos(a) * r, 256 + Math.sin(a) * r); g.rotate(alea(i * 7.7) * TOUR); g.scale(k, k * (0.55 + 0.45 * alea(i * 9.1)));
    g.globalAlpha = 0.62 + 0.38 * alea(i * 2.9); g.shadowColor = 'rgba(40,20,20,.55)'; g.shadowBlur = 2; g.shadowOffsetY = 1; g.drawImage(petale(i % 3), -16, -16); g.restore();
  }
  return c;
}

export class RenduPetales {
  constructor(rendu) { this.rendu = rendu; }

  /** Les vents que l'on voit : [la zone, sa force]. Ils se lèvent, puis retombent. */
  *vents() {
    const w = this.rendu.world, l = POUVOIRS.petales;
    for (const z of w.pouvoirs.zones) {
      if (z.genre !== 'petales' || !(w.allies(z.camp, w.humanIndex) || w.isVisible(z.x, z.y))) continue;
      yield [z, clamp(z.age / l.montee, 0, 1) * clamp((z.vie - z.age) / 1.6, 0, 1)];
    }
  }

  sous(ctx) {
    ctx.save();
    for (const [z, f] of this.vents()) {
      const r = z.rayon * (0.4 + 0.6 * f);
      lueur(ctx, z.x, z.y, r * 1.12, ROSE, 0.30 * f);
      ctx.globalAlpha = 0.92 * f; ctx.drawImage(jonchee(), z.x - r, z.y - r, r * 2, r * 2);
    }
    ctx.restore();
  }

  marques(vue) {
    for (const [z, f] of this.vents()) {
      const r = z.rayon * (0.4 + 0.6 * f);
      vue.marquer(0, z.x, z.y, r * 1.12, r * 1.12, 0, [1, 0.70, 0.80], 0.30 * f);
      vue.poserAPlat(jonchee(), 1, z.x, z.y, r * 2, 0.92 * f);
    }
  }

  dessus(ctx, P) {
    const t = this.rendu.horloge || 0, peu = this.rendu.eauVive === false, w = this.rendu.world;
    ctx.save();
    for (const [z, f] of this.vents()) {
      const dedans = peu ? EN_LAIR >> 1 : EN_LAIR, n = dedans + (peu ? AU_BORD >> 1 : AU_BORD);
      for (let i = 0; i < n; i++) {
        const bord = i >= dedans, a0 = alea(i * 3.17 + z.id), q = bord ? 0.93 + 0.10 * alea(i * 5.9) : 0.12 + 0.82 * Math.sqrt(alea(i * 6.31 + z.id)), r = z.rayon * q * (0.35 + 0.65 * f);
        // Chacun monte en tournant, un peu plus vite près du milieu, et repart d'en bas.
        const vie = (t * (0.10 + 0.09 * alea(i * 2.7)) + alea(i * 8.3)) % 1, a = a0 * TOUR + t * (bord ? 0.75 : 1.15 - 0.45 * q) + vie * 0.8, houle = Math.sin(t * 1.9 + i * 1.7);
        const s = P(z.x + Math.cos(a) * (r + houle * 4), z.y + Math.sin(a) * (r + houle * 4), 3 + (bord ? 26 : 50) * vie + houle * 3);
        if (!s) continue;
        const k = s.k * (0.24 + 0.11 * alea(i * 4.4)), vire = t * (1.6 + 2.2 * alea(i * 9.7)) + i;
        ctx.save(); ctx.translate(s.x, s.y); ctx.rotate(vire * 0.7 + i); ctx.scale(k, k * (0.30 + 0.70 * Math.abs(Math.cos(vire))));
        ctx.globalAlpha = f * Math.min(1, vie / 0.12, (1 - vie) / 0.22); ctx.drawImage(petale(i % 3), -16, -16); ctx.restore();
      }
    }
    for (const fx of w.effects) {   // un trait que le vent emporte : quelques pétales giclent
      if (fx.kind !== 'petale' || !w.isVisible(fx.x, fx.y)) continue;
      const u = 1 - fx.life / fx.max;
      for (let i = 0; i < 6; i++) {
        const a = i * 1.05 + fx.x, d = 5 + 17 * (1 - (1 - u) ** 2), s = P(fx.x + Math.cos(a) * d, fx.y + Math.sin(a) * d * 0.7, 18 + 9 * Math.sin(u * 3 + i));
        if (!s) continue;
        ctx.save(); ctx.translate(s.x, s.y); ctx.rotate(a + u * 5); ctx.scale(s.k * 0.32, s.k * 0.32 * (0.4 + 0.6 * Math.abs(Math.cos(u * 6 + i)))); ctx.globalAlpha = 1 - u * u; ctx.drawImage(petale(i % 3), -16, -16); ctx.restore();
      }
    }
    ctx.restore();
  }
}
