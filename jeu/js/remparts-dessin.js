// ---------------------------------------------------------------------------
// Le dessin des remparts, dans la vue classique.
//
// Un rempart se compose case par case, avec les pièces d'une planche par peuple
// (assets/…/remparts.webp ; où est chacune : remparts-planche.js, écrit par
// l'atelier — atelier-blender/scripts/remparts.py). Une case sur un tronçon
// droit montre sa tranche d'une BANDE continue, coupée au pixel près. Aux
// angles, aux bouts, aux croisements et de part et d'autre d'un portail, un
// NŒUD — une petite tour — reçoit des demi-tranches, ses bras : ceux qui
// partent vers le nord passent derrière lui, ceux qui viennent vers nous
// devant, troués par le nœud exactement comme dans l'atelier (cases « cache »).
//
// La forme (formeDe) ne dépend que des voisines : elle sert aussi à la vue à
// 360° et aux essais, sans navigateur.
// ---------------------------------------------------------------------------

import { TILE } from './config.js';
import { DIRS, portailOuvert } from './remparts.js';
import { PLANCHES, PIXELS, LEVE, VARIANTES } from './remparts-planche.js';
import { spriteDe, imagePourJoueur } from './sprites.js';

/** La bande de chacune des huit directions (voir DIRS), et le nom de celles qui viennent vers nous. */
const BANDES = ['ns', 'd2', 'eo', 'd1'];
const DEVANT = { 3: 'se', 4: 's', 5: 'so' };
/** L'ordre où l'on peint les bras derrière le nœud : du plus loin au plus près. */
const DERRIERE = [0, 1, 7, 2, 6];
const NOEUDS = ['joint', 'tourelle', 'tourPorte'];
/** De combien de pixels monde la face avant d'un mur est au sud du milieu de sa case. */
const RANG = 4;

// --- La forme d'un morceau --------------------------------------------------------

/**
 * Ce que montre ce morceau : { bits, noeud, bande }.
 *   bits  : ses bras, un par direction (DIRS) — sans celui qui touche un portail,
 *           que le portail tend lui-même ;
 *   noeud : null sur un tronçon droit ; 'joint' à un coude ouvert, 'tourPorte' au
 *           bord d'un portail, 'tourelle' ailleurs ;
 *   bande : sur un tronçon droit, laquelle ('eo', 'ns', 'd1', 'd2').
 * `voisin(tx, ty)` rend la pièce voisine de son camp ({ def, axe }), ou rien.
 */
export function formeDe(remparts, b, voisin) {
  let bits = remparts.raccords(b.tx, b.ty, 0, (x, y) => !!voisin(x, y));
  let porte = false;
  for (let d = 0; d < 8; d++) {
    const v = voisin(b.tx + DIRS[d][0], b.ty + DIRS[d][1]);
    if (!v || !v.def.portail) continue;
    if (v.axe === d % 4) porte = true;
    bits &= ~(1 << d);
  }
  const bras = [];
  for (let d = 0; d < 8; d++) if (bits & (1 << d)) bras.push(d);
  if (porte) return { bits, noeud: 'tourPorte', bande: null };
  if (bras.length === 2) {
    const ecart = bras[1] - bras[0];
    if (ecart === 4) return { bits, noeud: null, bande: BANDES[bras[0]] };
    if (ecart === 3 || ecart === 5) return { bits, noeud: 'joint', bande: null };
  }
  return { bits, noeud: 'tourelle', bande: null };
}

/** Où en est ce morceau : -1 tracé au sol, 0 achevé, 1 abîmé, 2 premières assises, 3 presque fini. */
export function etatDe(b) {
  if (b.complete) return b.hp < b.maxHp * 0.5 ? 1 : 0;
  return !b.fonde ? -1 : b.progressRatio < 0.5 ? 2 : 3;
}

/** La forme d'un morceau du monde, gardée tant que rien ne se pose ni ne tombe. */
export function forme(rendu, b) {
  if (b.forme_) return b.forme_;   // un morceau de l'aperçu : la sienne est faite
  const { remparts } = rendu.world;
  if (b.formeVersion !== remparts.version) {
    const equipe = remparts.equipeDe(b.playerIndex);
    b.formeVersion = remparts.version;
    b.forme = formeDe(remparts, b, (x, y) => remparts.tenant(x, y, equipe));
  }
  return b.forme;
}

/** Cette tour est-elle prise dans un rempart ? Elle montre alors son bastion, sans cour ni murets. */
export function tourEnLigne(world, b) {
  const { remparts } = world;
  if (!remparts.nombre) return (b.enLigne = false);
  if (b.formeVersion !== remparts.version) {
    b.formeVersion = remparts.version;
    b.enLigne = false;
    const equipe = remparts.equipeDe(b.playerIndex);
    for (let y = b.ty - 1; y <= b.ty + b.size && !b.enLigne; y++) {
      for (let x = b.tx - 1; x <= b.tx + b.size && !b.enLigne; x++) {
        const p = remparts.en(x, y);
        // (Un voisin en travers d'un angle déjà tenu ne s'y raccorde pas : raccords.)
        if (p && remparts.equipeDe(p.playerIndex) === equipe && remparts.raccords(x, y, equipe)) b.enLigne = true;
      }
    }
  }
  return b.enLigne;
}

/** À quelle hauteur de l'écran un morceau de rempart, ou une tour prise dedans, se range dans l'ordre du peintre. */
export function rangDuRempart(b) {
  return b.def.rempart ? b.ty * TILE + TILE / 2 + RANG + (b.forme?.noeud || b.forme_?.noeud ? 0.6 : 0.2) : b.ty * TILE + 44;
}

// --- La planche ---------------------------------------------------------------------

/** La planche de ce camp : l'image à ses couleurs, et où est chaque case — ou null tant qu'elle n'est pas là. */
const planche = (rendu, b) => {
  const sprite = spriteDe('remparts', b.player.civ);
  if (!sprite || !sprite.pret) return null;
  const cote = rendu.world.bordDe(b.playerIndex) === 0 ? 'bleue' : 'rouge';
  return sprite[cote] || (sprite[cote] = { image: imagePourJoueur(sprite, cote === 'bleue' ? 0 : 1), cases: PLANCHES[sprite.def.planche], bras: new Map() });
};

/** Les bras qui viennent vers nous, troués par leur nœud : composés une fois, gardés. */
function brasDevant(p, o, noeud, etat, v) {
  const cle = o + noeud + etat + v;
  let toile = p.bras.get(cle);
  if (toile) return toile;
  const { image } = p, cache = p.cases[`cache-${noeud}-${o}`], [sx, sy, w, h, ax, ay] = p.cases[(o === 's' ? 'ns' : o === 'se' ? 'd1' : 'd2') + etat + v];
  toile = document.createElement('canvas');
  toile.width = cache[2]; toile.height = cache[3];
  const g = toile.getContext('2d');
  const x = cache[4], y = cache[5];   // le milieu de la case, dans cette toile
  if (o === 's') g.drawImage(image, sx, sy + h / 2, w, h / 2, x - ax, y - LEVE[etat] * PIXELS, w, h / 2);
  else { const demi = o === 'se' ? w / 2 : 0; g.drawImage(image, sx + demi, sy, w / 2, h, x - (demi ? 0 : w / 2), y - ay, w / 2, h); }
  g.globalCompositeOperation = 'destination-in';
  g.drawImage(image, cache[0], cache[1], cache[2], cache[3], 0, 0, cache[2], cache[3]);
  p.bras.set(cle, toile);
  return toile;
}

/** Une tour de guet prise dans la ligne : son bastion, de plain-pied avec le mur. Rend son sommet, ou null si la planche n'est pas là. */
export function dessinerTourEnLigne(rendu, b) {
  const p = planche(rendu, b);
  if (!p) return null;
  piece(rendu, p, 'tour', b.x, b.y);
  return b.y - 104;
}

/** Pose une case de la planche, son ancre au milieu de la case de jeu. */
function piece(rendu, p, nom, cx, cy) {
  const [sx, sy, w, h, ax, ay] = p.cases[nom];
  rendu.ctx.drawImage(p.image, sx, sy, w, h, cx - ax / PIXELS, cy - ay / PIXELS, w / PIXELS, h / PIXELS);
}

const reste = (v, n) => ((v % n) + n) % n;

/**
 * Une tranche de bande : la case entière, ou de `de` à `a` (0 à 1) le long de sa
 * coupe — d'ouest en est, ou du nord au sud pour un mur nord-sud. Ses deux bords
 * coupés tombent sur un pixel entier de la toile : deux voisines se touchent sans
 * fente à tout zoom.
 */
function tranche(rendu, p, o, etat, b, de = 0, a = 1) {
  const nom = o + etat + reste(o === 'ns' ? b.ty : b.tx, VARIANTES[etat]);
  const [sx, sy, w, h, ax, ay] = p.cases[nom], { image } = p, ctx = rendu.ctx;
  if (o === 'ns') {
    const haut = b.ty * TILE - LEVE[etat], y0 = rendu.calerY(haut + de * TILE), y1 = rendu.calerY(haut + a * TILE);
    ctx.drawImage(image, sx, sy + de * h, w, (a - de) * h, b.x - ax / PIXELS, y0, w / PIXELS, y1 - y0);
  } else {
    const x0 = rendu.calerX((b.tx + de) * TILE), x1 = rendu.calerX((b.tx + a) * TILE);
    ctx.drawImage(image, sx + de * w, sy, (a - de) * w, h, x0, b.y - ay / PIXELS, x1 - x0, h / PIXELS);
  }
}

/** Le prolongement d'un bras jusque sous le bastion d'une tour, ou sous un talus : quelques pixels de la tranche voisine. */
const SOUS_LA_TOUR = 4 / TILE;
function rallonge(rendu, p, d, etat, b) {
  const o = BANDES[d % 4], voisine = { tx: b.tx + DIRS[d][0], ty: b.ty + DIRS[d][1], x: b.x + DIRS[d][0] * TILE, y: b.y + DIRS[d][1] * TILE };
  const debut = o === 'ns' ? d === 4 : DIRS[d][0] > 0;
  tranche(rendu, p, o, etat, voisine, debut ? 0 : 1 - SOUS_LA_TOUR, debut ? SOUS_LA_TOUR : 1);
}

// --- Dessiner -------------------------------------------------------------------------

/**
 * Un mur, avec ses bras et son nœud. Rend le haut de ce qui est dessiné, où se
 * pose la barre de vie. `voisin(tx, ty)` : la pièce voisine, pour savoir si le
 * mur du sud est plus bas que lui (on voit alors sa tranche).
 */
export function dessinerMur(rendu, b, voisin) {
  const p = planche(rendu, b), etat = etatDe(b);
  const f = forme(rendu, b);
  if (!p || etat < 0) return b.y - TILE / 2;
  const tour = (d) => voisin(b.tx + DIRS[d][0], b.ty + DIRS[d][1])?.type === 'tower';
  const bout = (d) => {   // vers nous, une voisine moins haute : la tranche du mur, au bord de la case
    if (etat > 1) return;
    const v = voisin(b.tx + DIRS[d][0], b.ty + DIRS[d][1]);
    if (v && v.def.rempart && (!v.complete)) piece(rendu, p, 'bout-' + DEVANT[d], b.x, b.y);
  };
  if (!f.noeud) {
    tranche(rendu, p, f.bande, etat, b);
    const d = BANDES.indexOf(f.bande);
    for (const c of [d, d + 4]) if (tour(c)) rallonge(rendu, p, c, etat, b);
    bout(f.bande === 'ns' ? 4 : f.bande === 'd1' ? 3 : 5);
    return b.y - 38;
  }
  for (const d of DERRIERE) {
    if (!(f.bits & (1 << d))) continue;
    const o = BANDES[d % 4];
    if (tour(d)) rallonge(rendu, p, d, etat, b);
    if (d === 0) tranche(rendu, p, o, etat, b, 0, 0.5);
    else tranche(rendu, p, o, etat, b, DIRS[d][0] > 0 ? 0.5 : 0, DIRS[d][0] > 0 ? 1 : 0.5);
  }
  piece(rendu, p, f.noeud + etat, b.x, b.y);
  for (const d of [3, 5, 4]) {
    if (!(f.bits & (1 << d))) continue;
    const o = BANDES[d % 4], v = reste(o === 'ns' ? b.ty : b.tx, VARIANTES[etat]), c = p.cases[`cache-${f.noeud}-${DEVANT[d]}`];
    rendu.ctx.drawImage(brasDevant(p, DEVANT[d], f.noeud, etat, v), b.x - c[4] / PIXELS, b.y - c[5] / PIXELS, c[2] / PIXELS, c[3] / PIXELS);
    if (tour(d)) rallonge(rendu, p, d, etat, b);
    bout(d);
  }
  return b.y - (f.noeud === 'tourPorte' ? 74 : f.noeud === 'tourelle' ? 54 : 46);
}

const BATTANTS = 4;   // par seconde : un quart de seconde pour ouvrir
/** De combien ce portail est ouvert à l'écran, de 0 à 1 : ses battants suivent la partie sans saut. `image` : le numéro de l'image en cours. */
export function battantDe(world, b, image, dt) {
  if (b.forme_ || etatDe(b) > 1) return 0;
  const but = portailOuvert(world, b) ? 1 : 0;
  if (b.battant === undefined) b.battant = but;
  if (b.battantVu !== image) {
    b.battantVu = image;
    b.battant += Math.sign(but - b.battant) * Math.min(Math.abs(but - b.battant), BATTANTS * (dt || 1 / 60));
  }
  return b.battant;
}

/** Laquelle des cinq images du portail : fermé, entrouvert, ouvert, et les deux chantiers. */
function imageDePorte(rendu, b) {
  const etat = etatDe(b);
  if (etat > 1) return etat + 1;
  const o = battantDe(rendu.world, b, rendu.frame, rendu.dt);
  return o < 0.25 ? 0 : o < 0.8 ? 1 : 2;
}

/**
 * Un portail, tendu entre ses deux tours. En biais, il court devant l'une et
 * derrière l'autre : `part` −1, 0 ou 1 n'en dessine que le tiers nord, le milieu
 * ou le tiers sud, que l'ordre du peintre range à leur place.
 */
export function dessinerPortail(rendu, b, part = null, ou = null) {
  const p = planche(rendu, b);
  if (!p || etatDe(b) < 0) return b.y - TILE / 2;
  if (part === 'tour') { piece(rendu, p, 'tourPorte' + etatDe(b), ou.x, ou.y - RANG - 0.9); return b.y - 74; }
  const o = BANDES[b.axe] || 'eo', nom = `porte-${o}${imageDePorte(rendu, b)}`;
  if (part === null) { piece(rendu, p, nom, b.x, b.y); return b.y - (o === 'eo' ? 60 : 78); }
  const [sx, sy, w, h, ax, ay] = p.cases[nom], { image } = p, ctx = rendu.ctx;
  const cote = o === 'd1' ? part : -part;   // le bout nord est à l'ouest pour « \ », à l'est pour « / »
  const demi = (TILE / 2) * PIXELS, u0 = cote < 0 ? 0 : cote > 0 ? ax + demi : ax - demi, u1 = cote < 0 ? ax - demi : cote > 0 ? w : ax + demi;
  const x0 = rendu.calerX(b.x + (u0 - ax) / PIXELS), x1 = rendu.calerX(b.x + (u1 - ax) / PIXELS);
  ctx.drawImage(image, sx + u0, sy, u1 - u0, h, x0, b.y - ay / PIXELS, x1 - x0, h / PIXELS);
  return b.y - 78;
}

/** Un portail qui s'appuie sur l'eau, un arbre ou un rocher : de ce côté-là, sa tour est à lui, serrée contre le passage. */
const TOUR_SEULE = 27;

/** Les pièces à ranger dans l'ordre du peintre pour ce portail : lui-même, ou ses trois tiers s'il est en biais. */
export function rangerPortail(liste, b, voisin) {
  const milieu = b.ty * TILE + TILE / 2;
  if (b.axe === 2) liste.push({ kind: 'porte', b, part: null, y: milieu + RANG + 0.2 });
  else if (b.axe === 0) liste.push({ kind: 'porte', b, part: null, y: milieu + TILE / 2 - 1 });
  else for (const part of [-1, 0, 1]) liste.push({ kind: 'porte', b, part, y: milieu + part * TILE + RANG + (part < 0 ? 0.8 : 0.3) });
  for (const d of [b.axe, b.axe + 4]) {
    const [dx, dy] = DIRS[d];
    if (!voisin(b.tx + dx, b.ty + dy)) liste.push({ kind: 'porte', b, part: 'tour', x: b.x + dx * TOUR_SEULE, y: b.y + dy * TOUR_SEULE + RANG + 0.9 });
  }
}

/** Le doigt posé là (pixels monde) touche-t-il ce que ce morceau, ou cette tour prise dans la ligne, montre au-dessus du sol ? */
export function rempartSousLeDoigt(b, x, y) {
  const dx = Math.abs(x - b.x), haut = b.y - y;
  if (b.type === 'tower') return haut > -34 && ((dx <= 30 && haut < 66) || (dx <= 17 && haut < 108));
  if (!b.complete && !b.fonde) return dx <= 16 && Math.abs(haut) <= 16;
  return haut > -14 && dx <= 17 && haut < (b.def.portail ? 60 : b.forme?.noeud ? 52 : 38);
}

// --- Au sol -----------------------------------------------------------------------------

/** Vers où tombe l'ombre d'un point haut d'un pixel monde (le soleil de l'atelier). */
const OMBRE = { x: 0.5, y: 0.045 };
/** La pénombre : la même ombre, de la plus courte à la plus longue. Nette au pied du mur, fondue au loin. */
const PENOMBRE = [0.82, 0.91, 1, 1.09, 1.18];
const DEMI = 7;       // demi-épaisseur d'un mur, au sol
const HAUTEURS = [42, 38, 13, 30];
const FLOU = 2.5;     // pixels monde par pixel de la petite toile des ombres

/** L'empreinte d'un bras balayée par le soleil : l'enveloppe de deux rectangles, le pied et la crête. */
function ombrer(chemin, x0, y0, x1, y1, demi, hauteur) {
  const l = Math.hypot(x1 - x0, y1 - y0) || 1, nx = (-(y1 - y0) / l) * demi, ny = ((x1 - x0) / l) * demi * 0.8;
  const pied = [[x0 + nx, y0 + ny], [x1 + nx, y1 + ny], [x1 - nx, y1 - ny], [x0 - nx, y0 - ny]];
  const dx = OMBRE.x * hauteur * chemin.etale, dy = OMBRE.y * hauteur * chemin.etale;
  // Un même sens de parcours pour tous : les morceaux qui se recouvrent se remplissent d'un seul tenant.
  const poly = (p) => { const s = p.reduce((t, q, i) => { const r = p[(i + 1) % p.length]; return t + q[0] * r[1] - r[0] * q[1]; }, 0); (s < 0 ? p.reverse() : p).forEach((q, i) => (i ? chemin.lineTo(q[0], q[1]) : chemin.moveTo(q[0], q[1]))); chemin.closePath(); };
  poly(pied.map((q) => [q[0] + dx, q[1] + dy]));
  for (let i = 0; i < 4; i++) { const p = pied[i], q = pied[(i + 1) % 4]; poly([p, q, [q[0] + dx, q[1] + dy], [p[0] + dx, p[1] + dy]]); }
}

/** Les pieds d'un morceau : du milieu de la case au bord, un par bras. */
function pieds(chemin, b, f, hauteur) {
  for (let d = 0; d < 8; d++) {
    if (f.bits & (1 << d)) ombrer(chemin, b.x, b.y, b.x + DIRS[d][0] * TILE / 2, b.y + DIRS[d][1] * TILE / 2, DEMI, hauteur);
  }
  if (f.noeud) ombrer(chemin, b.x - 13, b.y, b.x + 13, b.y, 10.5, hauteur * (f.noeud === 'tourPorte' ? 1.4 : f.noeud === 'tourelle' ? 1.2 : 1));
}

/**
 * Ce qui est au sol, avant les troupes : la terre battue au pied des murs, les
 * piquets d'un tracé, et l'ombre de tout le rempart, remplie d'un seul tenant —
 * deux morceaux voisins ne s'assombrissent pas l'un l'autre.
 */
export function dessinerSolDesRemparts(rendu, vue, { sansPiquets = false } = {}) {
  const { remparts } = rendu.world;
  if (!remparts.nombre) return;
  const vus = [];
  for (const b of new Set(remparts.pieces.values())) {
    if (b.dead || b.x < vue.left - 60 || b.x > vue.right + 60 || b.y < vue.top - 60 || b.y > vue.bottom + 110) continue;
    if (b.playerIndex !== rendu.world.humanIndex && !rendu.isEntityVisible(b)) continue;
    vus.push(b);
  }
  if (!vus.length) return;
  const ctx = rendu.ctx, tours = new Set();
  for (const b of rendu.world.remparts.tours.values()) if (b.enLigne && b.complete && !b.dead && (b.playerIndex === rendu.world.humanIndex || rendu.isEntityVisible(b))) tours.add(b);
  for (const b of vus) {
    const p = planche(rendu, b);
    if (!p) continue;
    ctx.globalAlpha = etatDe(b) < 0 ? 0.75 : 0.9;
    piece(rendu, p, 'terre' + reste(b.tx * 7 + b.ty * 5, 3), b.x, b.y + 1);
  }
  ctx.globalAlpha = 1;
  if (!sansPiquets) for (const b of vus) if (etatDe(b) < 0) piquets(ctx, b, b.def.portail ? { bits: 0 } : forme(rendu, b));
  const ombres = PENOMBRE.map((etale) => Object.assign(new Path2D(), { etale }));
  for (const b of vus) {
    const etat = etatDe(b);
    if (etat < 0) continue;
    const f = b.def.portail ? { bits: (1 << b.axe) | (1 << (b.axe + 4)), noeud: null } : forme(rendu, b);
    for (const o of ombres) pieds(o, b, f, HAUTEURS[etat] * (b.def.portail ? 1.25 : 1));
  }
  for (const b of tours) {   // le bastion, puis le fût qui le dépasse
    for (const o of ombres) { ombrer(o, b.x - 30, b.y, b.x + 30, b.y, 37, 46); ombrer(o, b.x - 14, b.y, b.x + 14, b.y, 14, 100); }
  }
  // Peinte en petit puis agrandie : ses bords sont doux, comme ceux des ombres de l'atelier.
  const t = rendu.versToile, k = 1 / (FLOU * t.echelle), toile = rendu.ombreDesRemparts || (rendu.ombreDesRemparts = document.createElement('canvas'));
  const l = Math.ceil(ctx.canvas.width * k) + 2, h = Math.ceil(ctx.canvas.height * k) + 2;
  if (toile.width !== l || toile.height !== h) { toile.width = l; toile.height = h; }
  const g = toile.getContext('2d');
  g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, l, h);
  // (Accrochée au monde, pas à l'écran : ses bords ne frémissent pas quand la vue glisse.)
  const x0 = Math.floor(-t.x / t.echelle / FLOU), y0 = Math.floor(-t.y / t.echelle / FLOU);
  g.setTransform(1 / FLOU, 0, 0, 1 / FLOU, -x0, -y0);
  g.fillStyle = 'rgb(22,25,40)'; g.globalAlpha = 1 / ombres.length; g.globalCompositeOperation = 'lighter';
  for (const o of ombres) g.fill(o);
  g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
  ctx.globalAlpha = 0.42;
  ctx.drawImage(toile, x0 * FLOU, y0 * FLOU, l * FLOU, h * FLOU);
  ctx.globalAlpha = 1;
}

/** Un morceau tracé mais pas commencé : quatre piquets et leur ficelle. */
function piquets(ctx, b, f) {
  const r = 9, coins = [[-r, -r * 0.8], [r, -r * 0.8], [r, r * 0.8], [-r, r * 0.8]];
  ctx.strokeStyle = 'rgba(20,16,10,0.35)'; ctx.lineWidth = 1.4;
  ctx.beginPath(); for (const [x, y] of coins) { ctx.moveTo(b.x + x, b.y + y); ctx.lineTo(b.x + x + 3.4, b.y + y + 0.4); } ctx.stroke();
  ctx.strokeStyle = 'rgba(238,226,196,0.9)'; ctx.lineWidth = 0.8;
  ctx.beginPath();
  coins.forEach(([x, y], i) => (i ? ctx.lineTo(b.x + x, b.y + y - 5) : ctx.moveTo(b.x + x, b.y + y - 5))); ctx.closePath();
  for (let d = 0; d < 8; d++) if (f.bits & (1 << d)) { ctx.moveTo(b.x + DIRS[d][0] * r, b.y + DIRS[d][1] * r * 0.8 - 5); ctx.lineTo(b.x + DIRS[d][0] * TILE / 2, b.y + DIRS[d][1] * TILE / 2 - 5); }
  ctx.stroke();
  ctx.strokeStyle = '#7a5836'; ctx.lineWidth = 1.9; ctx.lineCap = 'round';
  ctx.beginPath(); for (const [x, y] of coins) { ctx.moveTo(b.x + x, b.y + y); ctx.lineTo(b.x + x, b.y + y - 7); } ctx.stroke();
  ctx.lineCap = 'butt';
}

// --- L'aperçu ------------------------------------------------------------------------------

/**
 * L'aperçu d'un plan (js/remparts.js, plan) : les vraies pièces, voilées, à leur
 * place parmi celles qui sont debout ; en rouge les cases impossibles, en doré
 * ce que les ressources ne paient pas encore (`cheres`, les cases concernées).
 */
export function dessinerApercu(rendu, plan, cheres = null) {
  const { world, ctx } = rendu, { remparts } = world, moi = world.humanIndex, joueur = world.players[moi], equipe = remparts.equipeDe(moi);
  const prevus = plan.pieces_ || (plan.pieces_ = piecesDuPlan(remparts, plan, joueur, moi, equipe));
  ctx.lineWidth = 1.2;
  for (const c of plan.cases) {
    if (c.etat === 'deja') continue;
    const x = c.tx * TILE, y = c.ty * TILE, cher = cheres && cheres.has(c);
    ctx.fillStyle = c.etat === 'non' ? 'rgba(224,70,58,0.55)' : c.etat === 'appui' ? 'rgba(255,255,255,0.18)' : cher ? 'rgba(240,184,70,0.5)' : 'rgba(122,209,122,0.42)';
    ctx.fillRect(x, y, TILE, TILE);
    if (c.etat !== 'non') continue;
    ctx.strokeStyle = '#ffdad4'; ctx.lineWidth = 2.4;
    ctx.beginPath(); ctx.moveTo(x + 10, y + 10); ctx.lineTo(x + TILE - 10, y + TILE - 10); ctx.moveTo(x + TILE - 10, y + 10); ctx.lineTo(x + 10, y + TILE - 10); ctx.stroke();
  }
  const liste = [];
  for (const b of prevus) if (b.def.portail) rangerPortail(liste, b, b.voisin_); else liste.push({ b, y: rangDuRempart(b) });
  liste.sort((a, b) => a.y - b.y);
  ctx.globalAlpha = 0.8;
  for (const e of liste) if (e.kind === 'porte') dessinerPortail(rendu, e.b, e.part, e); else dessinerMur(rendu, e.b, e.b.voisin_);
  ctx.globalAlpha = 1;
}

/** Les morceaux d'un plan, en faux bâtiments achevés : de quoi les dessiner comme les vrais. */
export function piecesDuPlan(remparts, plan, player, playerIndex, equipe) {
  const prevus = new Map();
  for (const c of plan.cases) {
    if (c.etat !== 'mur' && c.etat !== 'portail') continue;
    prevus.set(c.tx + ',' + c.ty, {
      kind: 'building', type: c.etat, def: { rempart: true, portail: c.etat === 'portail' }, tx: c.tx, ty: c.ty, size: 1, x: (c.tx + 0.5) * TILE, y: (c.ty + 0.5) * TILE,
      player, playerIndex, axe: c.axe, complete: true, hp: 1, maxHp: 1, fantome: true,
    });
  }
  const voisin = (x, y) => prevus.get(x + ',' + y) || remparts.tenant(x, y, equipe);
  for (const b of prevus.values()) { b.voisin_ = voisin; b.forme_ = formeDe(remparts, b, voisin); }
  return [...prevus.values()];
}
