// ---------------------------------------------------------------------------
// Le dessin de la mer : bancs de poissons, sillages, naufrages, et ce qu'un
// navire a de différent d'une troupe à pied. Rien ici ne touche à la partie :
// tout se déduit de l'horloge d'affichage et de la position des navires.
// ---------------------------------------------------------------------------

import { TAILLE_NAVIRES, TILE } from './config.js';
import { STATE } from './entities.js';
import { TERRAIN } from './map.js';
import { spriteDe } from './sprites.js';

/** Le plan de l'eau vu par la caméra (40° au-dessus de l'horizon). */
const COUCHE = 0.643;
/** La planche des poissons : 16 caps en colonnes, 4 battements de queue en rangées, deux espèces à la suite. */
export const CAPS_POISSON = 16, NAGES = 4;
export const SILLAGE_DUREE = 2.6;
const SILLAGE_PAS = 0.16;

/** Un nombre stable entre 0 et 1 pour ce banc, ce poisson, ce tirage. */
export const alea = (a, b, c) => { const s = Math.sin(a * 127.1 + b * 311.7 + c * 74.7) * 43758.5453; return s - Math.floor(s); };

/** Une tache d'écume à bord fondu, peinte une fois. */
let tacheEcume;
function ecume() {
  if (tacheEcume !== undefined) return tacheEcume;
  tacheEcume = null;
  const c = document.createElement('canvas');
  c.width = c.height = 64;
  const g = c.getContext('2d');
  if (!g) return null;
  const d = g.createRadialGradient(32, 32, 0, 32, 32, 32);
  d.addColorStop(0, 'rgba(236,248,250,0.85)'); d.addColorStop(0.45, 'rgba(226,243,247,0.42)'); d.addColorStop(1, 'rgba(220,240,245,0)');
  g.fillStyle = d; g.fillRect(0, 0, 64, 64);
  return (tacheEcume = c);
}

/**
 * Les bancs de poissons à l'écran : une quinzaine de poissons qui tournent
 * chacun sur son orbite, des ronds dans l'eau, et de temps en temps un saut.
 * Le banc s'éclaircit à mesure qu'on le pêche.
 */
export function dessinerBancs(rendu, view) {
  const { map } = rendu.world, ctx = rendu.ctx, t = rendu.horloge;
  const planche = spriteDe('poissons');
  for (const banc of map.mer.resources.values()) {
    if (banc.tx < view.x0 - 2 || banc.tx > view.x1 + 2 || banc.ty < view.y0 - 2 || banc.ty > view.y1 + 2) continue;
    if (!rendu.fogMasque.connu[banc.ty * map.w + banc.tx]) continue;
    const cx = banc.tx * TILE + TILE / 2, cy = banc.ty * TILE + TILE / 2, graine = banc.tx * 31 + banc.ty * 17;
    const nombre = Math.max(4, Math.round(15 * Math.min(1, 0.25 + 0.75 * banc.amount / banc.max)));
    // Deux ronds qui s'élargissent, décalés : l'eau frémit au-dessus d'un banc.
    ctx.lineWidth = 1;
    for (let k = 0; k < 2; k++) {
      const q = ((t * 0.42 + k * 0.5 + alea(graine, 1, 1)) % 1), n = Math.floor(t * 0.42 + k * 0.5 + alea(graine, 1, 1));
      const x = cx + (alea(graine, n, 2 + k) - 0.5) * 30, y = cy + (alea(graine, n, 4 + k) - 0.5) * 18, r = 3 + q * 13;
      ctx.strokeStyle = `rgba(232,248,250,${(0.42 * (1 - q)).toFixed(3)})`;
      ctx.beginPath(); ctx.ellipse(x, y, r, r * COUCHE, 0, 0, Math.PI * 2); ctx.stroke();
    }
    for (let i = 0; i < nombre; i++) {
      const sens = alea(graine, 0, 9) < 0.5 ? 1 : -1;   // un banc tourne d'un seul tenant
      const rayon = 9 + 19 * Math.sqrt(alea(graine, i, 0)), w = sens * (0.62 + 0.35 * alea(graine, i, 1)) * (17 / (rayon + 5));
      const a = t * w + alea(graine, i, 2) * Math.PI * 2, r = rayon + 2.6 * Math.sin(t * 1.3 + i * 2.1);
      const x = cx + Math.cos(a) * r, y = cy + Math.sin(a) * r * COUCHE;
      const cap = Math.atan2(Math.cos(a) * sens * COUCHE, -Math.sin(a) * sens), taille = 0.82 + 0.36 * alea(graine, i, 3);
      const saut = rendu.fogMasque.connu && i === 0 ? sautDe(graine, t) : -1;
      if (saut >= 0) { sauter(ctx, planche, x, y, sens, saut, taille * 1.12); continue; }
      poserPoisson(ctx, planche, x, y, cap, Math.floor(t * 9 * (0.8 + Math.abs(w) * 0.4) + i * 1.7) % NAGES, i % 5 === 4 ? 1 : 0, taille, 0.78);
    }
  }
  ctx.globalAlpha = 1;
}

/** Où en est le saut d'un banc (0 à 1), ou −1 : un saut d'une demi-seconde toutes les cinq à neuf secondes. */
function sautDe(graine, t) {
  const periode = 5 + 4 * alea(graine, 7, 7), q = (t + alea(graine, 8, 8) * periode) % periode;
  return q < 0.62 ? q / 0.62 : -1;
}

function poserPoisson(ctx, planche, x, y, cap, nage, espece, taille, opacite) {
  ctx.globalAlpha = opacite;
  if (planche && planche.pret) {
    const { cellW, cellH, largeurMonde } = planche.def;
    const k = ((Math.round((Math.PI / 2 - cap) / (Math.PI * 2 / CAPS_POISSON)) % CAPS_POISSON) + CAPS_POISSON) % CAPS_POISSON;
    const l = largeurMonde * taille, h = l * cellH / cellW;
    ctx.drawImage(planche.variantes.bleu, k * cellW, (nage + espece * NAGES) * cellH, cellW, cellH, x - l / 2, y - h / 2, l, h);
    return;
  }
  // Sans la planche : une amande sombre et sa queue.
  ctx.save(); ctx.translate(x, y); ctx.scale(1, COUCHE + 0.1); ctx.rotate(cap); ctx.scale(taille, taille);
  ctx.fillStyle = espece ? '#d98a3a' : '#c4d6dc';
  ctx.beginPath(); ctx.ellipse(0, 0, 6, 2.2, 0, 0, Math.PI * 2); ctx.fill();
  const q = (nage - 1.5) * 0.9; ctx.beginPath(); ctx.moveTo(-5, 0); ctx.lineTo(-9, q - 2.4); ctx.lineTo(-9, q + 2.4); ctx.closePath(); ctx.fill();
  ctx.restore();
}

/** Le poisson jaillit, retombe, et l'eau gicle aux deux bouts. */
function sauter(ctx, planche, x, y, sens, q, taille) {
  const px = x + sens * (q - 0.5) * 20, haut = Math.sin(q * Math.PI) * 13;
  const tache = ecume();
  if (tache) {
    const r = 5 + q * 7;
    ctx.globalAlpha = 0.8 * (1 - q); ctx.drawImage(tache, x - sens * 10 - r, y - r * COUCHE, r * 2, r * 2 * COUCHE);
    if (q > 0.8) { ctx.globalAlpha = (q - 0.8) * 4; ctx.drawImage(tache, x + sens * 10 - 6, y - 4, 12, 8); }
  }
  const pente = (0.5 - q) * 2.0;
  ctx.save(); ctx.translate(px, y - haut); ctx.rotate(-sens * pente * 0.85);
  poserPoisson(ctx, planche, 0, 0, sens > 0 ? 0 : Math.PI, 1, 0, taille, 1);
  ctx.restore();
}

/** Un point d'écume de plus derrière ce navire s'il a avancé (`x`, `y` : à l'image ; `z` : sa vraie place au sol, vers le sud). */
export function suivreSillage(u, t) {
  const demi = u.def.longueur / 2;
  let s = u._sillage;
  if (!s || t < s.t) s = u._sillage = { t, x: u.x, y: u.y, points: [] };
  if (t - s.t >= SILLAGE_PAS) {
    const avance = Math.hypot(u.x - s.x, u.y - s.y);
    if (avance > 1.5 && avance < TILE * 3) s.points.push({ x: u.x - Math.cos(u.facing) * demi * 0.86, y: u.y + u.radius * 0.45 - Math.sin(u.facing) * demi * 0.86 * COUCHE, z: u.y - Math.sin(u.facing) * demi * 0.86, t });
    s.t = t; s.x = u.x; s.y = u.y;
    while (s.points.length && t - s.points[0].t > SILLAGE_DUREE) s.points.shift();
  }
  return s;
}

/**
 * Les sillages : chaque navire en route laisse derrière lui une traînée
 * d'écume qui s'élargit et s'efface. Tenus par le rendu seul, navire par navire.
 */
export function dessinerSillages(rendu, view) {
  const ctx = rendu.ctx, t = rendu.horloge, tache = ecume();
  if (!tache) return;
  for (const u of rendu.world.units) {
    if (!u.def.naval) continue;
    const demi = u.def.longueur / 2;
    if (u.dead) continue;
    const s = suivreSillage(u, t);
    if (u.x < view.left - demi * 3 || u.x > view.right + demi * 3 || u.y < view.top - demi * 3 || u.y > view.bottom + demi * 3) continue;
    if (u.playerIndex !== rendu.world.humanIndex && !rendu.isEntityVisible(u)) continue;
    for (const p of s.points) {
      const q = (t - p.t) / SILLAGE_DUREE;
      if (q >= 1) continue;
      const r = u.radius * TAILLE_NAVIRES * (0.34 + 0.75 * q);
      ctx.globalAlpha = 0.55 * (1 - q) * (1 - q);
      ctx.drawImage(tache, p.x - r, p.y - r * COUCHE, r * 2, r * 2 * COUCHE);
    }
  }
  ctx.globalAlpha = 1;
}

/**
 * Le cap montré d'un navire au mouillage. À l'arrêt face à la côte, sa proue ou
 * sa poupe passerait par-dessus le sable : il se range alors le long de la rive,
 * au plus près de son cap. Affaire d'image seulement, la partie n'en sait rien.
 */
export function capMontre(u, enRoute = false) {
  if (enRoute || u.state !== STATE.IDLE || u.passerelle) return u.facing;   // (à quai, il est déjà rangé : js/transport.js)
  const m = u._mouillage;
  if (m && m.x === u.x && m.y === u.y && m.f === u.facing) return m.cap;
  const carte = u.world.map, demi = u.def.longueur / 2;
  const sec = (cap) => {
    let n = 0;
    for (const d of [-1.06, -0.7, 0.7, 1.06]) {
      const tx = Math.floor((u.x + Math.cos(cap) * d * demi) / TILE), ty = Math.floor((u.y + u.radius * 0.45 + Math.sin(cap) * d * demi * COUCHE) / TILE);
      if (carte.inBounds(tx, ty) && carte.terrain[ty * carte.w + tx] !== TERRAIN.WATER) n++;
    }
    return n;
  };
  let cap = u.facing, moins = sec(cap);
  for (let k = 1; k <= 8 && moins > 0; k++) {
    const c = u.facing + (k % 2 ? 1 : -1) * Math.ceil(k / 2) * (Math.PI / 4), n = sec(c);
    if (n < moins) { moins = n; cap = c; }
  }
  u._mouillage = { x: u.x, y: u.y, f: u.facing, cap };
  return cap;
}

/** La place d'un navire sur l'eau, pour l'anneau de sélection : une ellipse couchée dans son axe. */
export function tracerCarene(ctx, u, marge) {
  ctx.save();
  ctx.translate(u.x, u.y + u.radius * 0.45);
  ctx.scale(1, COUCHE);
  const cap = capMontre(u, u._avance);
  ctx.rotate(Math.atan2(Math.sin(cap) / COUCHE, Math.cos(cap)));
  ctx.beginPath();
  ctx.ellipse(0, 0, u.def.longueur * 0.53 + marge, u.radius * TAILLE_NAVIRES * 1.12 + marge, 0, 0, Math.PI * 2);
  ctx.restore();
}

/**
 * Le geste d'un navire à cet instant, comme poseModele3D pour une troupe : le
 * tir quand il tire, le filet qu'on hisse quand il pêche, les rames et la voile
 * en route, un doux roulis à l'arrêt.
 */
export function poseNavire(rendu, u, clips, anim, positionImage) {
  const horloge = (c) => positionImage(c, rendu.horloge + (u.id % 7) * 0.37 * c.duree);
  let clip = clips.repos, image = horloge(clips.repos);
  if (clips.attaque && anim.depuisCoup >= 0 && u.state === STATE.ATTACK) {
    const cadence = u.def.attackSpeed, { duree, lacher = 0 } = clips.attaque;
    let coup = -1;
    if (anim.depuisCoup < duree - lacher) coup = lacher + anim.depuisCoup;
    else if (cadence - anim.depuisCoup <= lacher) coup = lacher - (cadence - anim.depuisCoup);
    if (coup >= 0) { clip = clips.attaque; image = positionImage(clip, coup); }
  }
  if (clip === clips.repos) {
    if (anim.avance) { clip = clips.marche; image = (((anim.distance || 0) / clip.cycle) % 1) * clip.images; }
    else if (clips.recolte && u.state === STATE.GATHER && u.resourceTile) { clip = clips.recolte; image = horloge(clip); }
  }
  return { clip, image, angle: capMontre(u, anim.avance) };
}

/**
 * Un navire coule : il pique du nez, s'enfonce derrière la ligne d'eau, et la
 * mer bouillonne au-dessus de lui. `peindre(x, sol)` dessine sa dernière image.
 */
export function dessinerNaufrage(rendu, fx, def, peindre) {
  const ctx = rendu.ctx, t = fx.max - fx.life + (rendu.sousPas || 0), duree = def.longueur > 120 ? 4.2 : 3;
  const q = Math.min(1, t / duree), sol = fx.y + def.radius * 0.45, demi = def.longueur / 2, couche = Math.abs(Math.cos(fx.facing));
  const large = demi * (0.45 + 0.55 * couche) + 8, haut = demi * COUCHE * Math.abs(Math.sin(fx.facing)) + def.radius * TAILLE_NAVIRES * 0.5;
  if (q < 1) {
    const sens = Math.cos(fx.facing) >= 0 ? 1 : -1, enfonce = (q * q * 0.75 + q * 0.25) * (demi * 1.25 + 26);
    ctx.save();
    // Ce qui passe sous l'eau ne se voit plus : on ne peint qu'au-dessus de la flottaison.
    ctx.beginPath(); ctx.rect(fx.x - demi * 1.6, sol - demi * 3.4, demi * 3.2, demi * 3.4 + haut * (1 - q * 0.9)); ctx.clip();
    ctx.translate(fx.x, sol + enfonce); ctx.rotate(sens * 0.36 * q * q); ctx.translate(-fx.x, -sol);
    ctx.globalAlpha = 1 - Math.max(0, q - 0.75) * 3.6;
    peindre(fx.x, sol);
    ctx.restore();
  }
  const tache = ecume();
  if (!tache) return;
  const force = t < duree ? Math.min(1, t * 2.5) : Math.max(0, 1 - (t - duree) / 1.6);
  for (let i = 0; i < 16; i++) {
    const a = alea(fx.x, i, 1) * Math.PI * 2, d = Math.sqrt(alea(fx.y, i, 2)), v = (t * (0.7 + alea(i, 3, 3)) + alea(i, 4, 4)) % 1, r = (5 + 11 * alea(i, 5, 5)) * (0.5 + 0.8 * v) * (demi / 60);
    ctx.globalAlpha = 0.9 * force * (1 - v);
    ctx.drawImage(tache, fx.x + Math.cos(a) * d * large - r, sol + Math.sin(a) * d * haut - r * COUCHE, r * 2, r * 2 * COUCHE);
  }
  ctx.globalAlpha = 1;
}

/** Un navire sans son image (en route, ou téléphone sans mémoire) : une coque, un pont, une voile à la couleur du camp. */
export function dessinerCoque(ctx, u, x, y) {
  const l = u.def.longueur / 2, b = u.radius * TAILLE_NAVIRES * 0.72, c = Math.cos(u.facing), s = Math.sin(u.facing), P = (a, d, h = 0) => [x + c * a - s * d, y + (s * a + c * d) * COUCHE - h];
  const coque = (ka, kb, h) => { ctx.beginPath(); ctx.moveTo(...P(l * ka, 0, h)); ctx.quadraticCurveTo(...P(l * 0.35 * ka, b * 1.5 * kb, h), ...P(-l * 0.9 * ka, b * 0.7 * kb, h)); ctx.lineTo(...P(-l * 0.9 * ka, -b * 0.7 * kb, h)); ctx.quadraticCurveTo(...P(l * 0.35 * ka, -b * 1.5 * kb, h), ...P(l * ka, 0, h)); ctx.closePath(); };
  const bord = u.radius * TAILLE_NAVIRES * 0.55;
  ctx.fillStyle = '#3b2616'; for (let h = 0; h <= bord; h += 2) { coque(0.94 + 0.06 * h / bord, 0.86 + 0.14 * h / bord, h); ctx.fill(); }
  ctx.fillStyle = '#a07a4a'; coque(0.93, 0.84, bord); ctx.fill();
  const mat = u.def.longueur * 0.42, v = u.radius * TAILLE_NAVIRES * 1.15;
  ctx.strokeStyle = '#4a3220'; ctx.lineWidth = 2.4; ctx.beginPath(); ctx.moveTo(...P(0, 0, bord)); ctx.lineTo(...P(0, 0, bord + mat)); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(...P(2, -v, bord + mat * 0.94)); ctx.lineTo(...P(2, v, bord + mat * 0.94)); ctx.lineTo(...P(9, v, bord + mat * 0.3)); ctx.lineTo(...P(9, -v, bord + mat * 0.3)); ctx.closePath();
  ctx.fillStyle = '#efe6d2'; ctx.fill(); ctx.strokeStyle = u.player.color.main; ctx.lineWidth = 4; ctx.stroke();
}
