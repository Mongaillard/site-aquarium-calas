// ---------------------------------------------------------------------------
// Rendu Canvas 2D : terrain, ressources, entités, brouillard, minimap.
// Le sol, les bâtiments, les unités, la végétation et le décor viennent des
// atlas d'illustrations (voir sprites.js) ; une unité sans illustration, ou
// dont l'atlas n'est pas encore là, garde un dessin au code. Les pictogrammes
// sont des tracés vectoriels (voir icones.js).
// ---------------------------------------------------------------------------

import { corpsDe, poseBete, resteDe } from './betes.js';
import { TILE, TICKS_PER_SECOND, BUILDING_TYPES, UNIT_TYPES, tailleDe } from './config.js';
import { chargerImage } from './chargement.js';
import { iconePath, ICON_BOX } from './icones.js';
import {
  chargerClimat, chargerSprites, textureSol, spriteDe, cadreBatiment, dessinBatiment, PORTS, imagePourJoueur, caseDirection, cadreSource, imageDeMarche, poseSource,
  rendu3dDirect, etatModeles3d, recolorer,
} from './sprites.js';
import { Rendu3D } from './rendu3d.js';
import { Devant, carteDe } from './devant.js';
import { BLOCK, TERRAIN } from './map.js';
import { dessinerArbre, dessinerSouche, rangDeLArbre, suivreLesArbres } from './arbres-dessin.js';
import { arbreDuClimat, imagesDuClimat, paysageDe } from './climats.js';
import { Traces } from './traces.js';
import { planterDecor, ECHELLE_DECOR, SOL_SABLE_OR, solEn, solPlein, solDeBase, solApparent, releverBatiments, filtrerDecor, caseArbre, essencesArbres, hacher } from './decor.js';
import { STATE, villagerTask } from './entities.js';
import { clamp, bruitPeriodique } from './utils.js';
import { dessinerOiseaux } from './oiseaux.js';
import { dessinerEclair, Sorts, versVueClassique } from './sorts.js';
import { dessinerPasserelle, hautDuMat, porteeParLaPlanche, rangDeLaPasserelle, rangSurLaPlanche } from './passerelle.js';
import { dessinerBancs, dessinerSillages, dessinerNaufrage, dessinerCoque, poseNavire, tracerCarene } from './rendu-mer.js';
import { Lumiere } from './lumiere.js';
import { dessinerMur, dessinerPortail, rangerPortail, rangDuRempart, dessinerSolDesRemparts, dessinerApercu, tourEnLigne, dessinerTourEnLigne } from './remparts-dessin.js';

/** Prise de positions : la couleur d'une position que personne ne tient. */
/** Un monstre-chef est dessiné une fois et demie plus grand que sa troupe (voir Renderer.enGrand). */
export const TAILLE_DU_CHEF = 1.5;
const POSITION_NEUTRE = { main: '#b9b3a6', light: '#e8e3d8', dark: '#6f6a60' };
/**
 * L'illustration du monument d'une position, en trois bannières : bleue
 * (l'image telle quelle), rouge et grise (la fenêtre du bleu roi basculée ou
 * éteinte, comme pour les troupes). Chargée à la première demande ; null tant
 * qu'elle n'est pas là, ou si elle manque.
 */
let positionImages = null, positionDemandee = false;
/**
 * La bannière d'une position que personne ne tient : son bleu devient une
 * toile écrue, claire — ni bleue ni rouge, elle se lit comme « à prendre ».
 * Seuls les pixels franchement bleus changent ; leurs plis gardent leur relief.
 */
function banniereNeutre(image, l, h) {
  const toile = document.createElement('canvas');
  toile.width = l; toile.height = h;
  const ctx = toile.getContext('2d');
  ctx.drawImage(image, 0, 0);
  const data = ctx.getImageData(0, 0, l, h), p = data.data;
  for (let i = 0; i < p.length; i += 4) {
    if (p[i + 3] === 0) continue;
    const r = p[i], g = p[i + 1], b = p[i + 2];
    const max = Math.max(r, g, b), min = Math.min(r, g, b);
    if (b !== max || max - min < 60 || b - r < 50) continue;   // pas un bleu franc
    const clair = 0.42 + 0.58 * ((max + min) / 510);            // la luminosité du pli, remontée
    p[i] = Math.round(236 * clair); p[i + 1] = Math.round(226 * clair); p[i + 2] = Math.round(204 * clair);
  }
  ctx.putImageData(data, 0, 0);
  return toile;
}
export function imagesDePosition() {
  if (positionImages || positionDemandee || typeof Image === 'undefined') return positionImages;
  positionDemandee = true;
  chargerImage('assets/position.webp', { prete: (image) => {
    const l = image.naturalWidth, h = image.naturalHeight;
    const bleu = { recolorage: { teinte: [200, 255], vers: 0, satMin: 0.3 } };
    try {
      positionImages = { bleu: image, rouge: recolorer(bleu, image, l, h), neutre: banniereNeutre(image, l, h) };
    } catch { positionImages = { bleu: image, rouge: image, neutre: image }; }
  } });
  return null;
}

// Les troupes posées dans le monde. Bâtiments et arbres ont leur ombre peinte
// au pied, du côté opposé à la lumière (elle vient d'en haut à gauche) : chaque
// troupe et chaque animal en reçoit une du même côté — une ellipse sombre à
// bord fondu, décalée en bas à droite, à la taille de son empreinte au sol.
// La marque de camp est un anneau de couleur franche posé sur cette empreinte,
// cerné d'un filet d'encre et à peine rempli : l'ombre se voit dedans, et le
// camp se lit d'un coup d'œil sur l'herbe claire comme sur l'herbe sombre.
const OMBRE_FORCE = 0.42;          // opacité au cœur de l'ombre
const OMBRE_DECALAGE = 0.3;        // vers la droite et vers le bas, en demi-axes de l'empreinte
const APLAT = 0.46;                // hauteur d'une empreinte pour sa largeur (le sol est vu de biais)
const ANNEAU_TRAIT = 1.5;          // épaisseur de l'anneau de camp, en pixels monde
const ANNEAU_VOILE = 0.18;         // opacité de son remplissage
const ANNEAU_ENCRE = 'rgba(8, 14, 6, 0.42)';   // le filet sombre qui le cerne (0,6 px de chaque côté)
// Demi-largeur de l'empreinte, en rayons de l'unité : de face, puis ce que le
// profil y ajoute (un cheval, un engin ou l'Hydre sont longs ; un homme, non).
export const EMPREINTE_A_PIED = [1.05, 0];
export const EMPREINTES = { cavalry: [1.05, 0.5], siege: [1.4, 0.35], monster: [1.5, 0.45], animal: [1, 0.45] };
// Ce qu'une vue (0 à 7, demies comprises, voir vueDe) montre du profil : rien de face ou de dos, tout de côté.
const profilVue = (k) => Math.abs(Math.sin(k * Math.PI / 4));
// Une troupe pivote en passant par toutes ses vues : retard sur son cap (s), vitesse la plus grande (rad/s), et durée du
// fondu d'une vue à la suivante (s). Un engin ou l'Hydre tourne pesamment ; un navire vire de bord bien plus lentement.
const PIVOT = { retard: 0.09, vitesse: 11, fondu: 0.07 }, PIVOT_LOURD = { retard: 0.16, vitesse: 4.5, fondu: 0.12 }, PIVOT_NAVAL = { retard: 0.32, vitesse: 1.9, fondu: 0.26 };
export const pivotDe = (d) => (d.naval ? PIVOT_NAVAL : d.class === 'siege' || d.class === 'monster' ? PIVOT_LOURD : PIVOT);
const tourCourt = (a) => Math.atan2(Math.sin(a), Math.cos(a));
const EMPREINTE_VITESSE = 30;      // px monde par seconde : l'empreinte rejoint sa largeur sans sauter

// Variantes volontairement proches : un écart trop marqué transforme la
// prairie en damier et fatigue l'œil sur un petit écran.
// Couleurs moyennes des nappes de sol (assets/sol-*.webp) : la tuile de
// secours, affichée le temps du chargement, et la minimap leur ressemblent.
const TERRAIN_COLORS = {
  [TERRAIN.GRASS]: ['#778a26', '#798c28', '#758824'],
  [TERRAIN.GRASS_DARK]: ['#5b7618', '#5d781a', '#597416'],
  [TERRAIN.DIRT]: ['#bd8857', '#bf8a59', '#bb8655'],
  [TERRAIN.SAND]: ['#d2ab7a', '#d4ad7c', '#d0a978'],
  [TERRAIN.WATER]: ['#0475b9', '#0677bb', '#0273b7'],
  [SOL_SABLE_OR]: ['#d2a557', '#d4a759', '#d0a355'],
};

// Nappe de sol par terrain (selon le climat : js/climats.js), et priorité : là où deux terrains se rencontrent,
// le plus prioritaire se pose par-dessus (l'herbe sur la terre, l'eau sur tout).
// Le sol peint est le sol APPARENT (decor.js) : celui de la carte, plus le
// sable doré des peuples du désert, un sol que la carte ne connaît pas. Il
// passe SOUS tous les autres (priorité -1) : les cinq sols de la carte gardent
// leur rang, et l'herbe revient sur le bord d'une cour comme sur la terre.
const PRIORITE = {
  [SOL_SABLE_OR]: -1, [TERRAIN.DIRT]: 0, [TERRAIN.SAND]: 1, [TERRAIN.GRASS]: 2, [TERRAIN.GRASS_DARK]: 3, [TERRAIN.WATER]: 4,
};
const PRIORITE_MIN = -1, PRIORITE_MAX = 4;
const TERRAIN_PAR_PRIORITE = {
  [-1]: SOL_SABLE_OR, 0: TERRAIN.DIRT, 1: TERRAIN.SAND, 2: TERRAIN.GRASS, 3: TERRAIN.GRASS_DARK, 4: TERRAIN.WATER,
};
// Les lisières entre terrains : la frontière n'est pas le bord des cases mais
// une courbe qui passe entre leurs centres, ondulée par un bruit et fondue sur
// FONDU pixels monde (voir couverturesTroncon).
const FONDU = 11;                  // largeur du fondu, en pixels monde
const ONDULATION = 0.26;           // amplitude de l'ondulation, en cases
const ANSES = 0.22;                // une ondulation plus ample (une à deux cases) : des anses et des caps, pas des pans coupés
const FRANGE = 0.17;               // un second bruit, plus fin : la lisière s'effiloche en touffes
// Au-delà, le bruit ferait naître des îlots loin de toute lisière.
const ECART_MAX = 0.5 - FONDU / TILE / 2;
const RES_MASQUE = 2;              // pixels monde par texel de masque
const BRUIT_N = 80;                // côté du bruit d'ondulation, en texels (160 px monde)
// Les bords de l'eau, en cases depuis la ligne de rivage (négatif : côté terre),
// modelés par la même ondulation que la lisière. La plage monte entre ses deux
// premières bornes, passe SOUS l'eau et s'y efface entre les deux dernières :
// près du bord, l'eau est claire et laisse voir le sable (voir EAU_CLAIRE).
const RIVAGE = {
  plage: [-1.15, -0.55, 0.85, 1.2],
  mouille: [-0.42, -0.06],         // le sable mouillé, de plus en plus sombre vers l'eau
  ecume: [-0.03, 0.05, 0.07, 0.2],
};
const EAU_CLAIRE = 0.42;           // opacité de l'eau au ras du bord ; pleine à PROFOND cases
const PROFOND = 0.9;
const MARGE_RIVAGE = 28;           // texels lus autour du tronçon pour voir les rivages voisins (1,75 case)
// (La couleur de l'eau suit sa profondeur, en cases du bord : `fonds`, js/climats.js.)
const FONDS_MAX = 7.5;
const FOND_PAS = 2;                // points par case de la carte des profondeurs
const COULEUR_ECUME = [244, 253, 252, 0.88];
// Le ressac : VAGUES images par tronçon riverain, qui se fondent l'une dans
// l'autre au fil de VAGUES_PERIODE secondes de jeu. Dans chacune, des rouleaux
// d'écume à des distances qui varient le long du bord : ils semblent courir
// vers la plage, sans que toute la rive respire d'un bloc.
const VAGUES = 6;
const VAGUES_PERIODE = 5.2;
const RESSAC_PAS = 16;             // côté des carreaux d'écume, en texels (une case)
const VAGUES_LARGE = 0.95;         // d'où part un rouleau, en cases du bord
// Une teinte très lente, à l'échelle de l'écran, qui jaunit ou assombrit
// l'herbe et la terre par grandes plages : sans elle, on voit la nappe se répéter.
const TEINTE_N = 96, TEINTE_TEXEL = 14;
export const TRONCON = 8;                 // cases de côté d'un tronçon de sol pré-rendu
const TRONCONS_MAX = 28;           // tronçons gardés en cache (≈ 1,1 Mo chacun en fin)
const MARGE_SOL = 40;              // ce que le sol gardé tout prêt déborde de l'écran, en points (voir solPret)
// Tronçons PÉRIMÉS (le sol a changé dessous) refaits dans une même image :
// les autres restent affichés tels quels et attendent leur tour.
const RECUISSONS_PAR_IMAGE = 1;
// Recouvrement entre tronçons voisins, en pixels monde : à zoom fractionnaire,
// deux images posées bord à bord laissent une couture anticrénelée ; en les
// faisant se chevaucher sur les MÊMES texels, il n'y a plus de bord à voir.
export const RECOUVREMENT = 8;
// Le brouillard de guerre : une brume bleu nuit, de la famille de l'interface,
// au bord fondu. Le masque compte FOG_K points par case, et chaque point pèse
// les cases voisines comme le feraient deux moyennes glissantes de rayon
// FOG_RAYON (en points) : le bord s'étale sur une case et demie environ, et
// l'escalier des cases disparaît. (Quatre points par case et un rayon de 3
// donnent la même image à trois niveaux sur 255 près, pour presque le double
// de calcul et de mémoire. S'il fallait alléger pour un téléphone : 2 points
// ET un rayon de 1, masque 2,25 fois plus petit pour un bord à peine plus
// étroit ; le rayon se compte en points : 2 points en gardant le rayon de 2
// étaleraient le bord sur près de trois cases.)
// Ce qui n'a jamais été vu est opaque : à 94 %, les lacs de toute la carte se
// devinaient, mini-carte comprise. Ce qui a été vu, hors de vue, garde un voile
// qui assombrit autant que l'ancien voile noir (une herbe y garde 58 % de sa
// clarté) : à 42 %, la limite de ce qui est en vue, déjà fondue, se lisait
// moins bien qu'avant. Hors des bords de la carte, la même teinte : un seul
// vide, pas deux.
export const FOG_K = 3;
const FOG_RAYON = 2;
// Le masque déborde de la carte de FOG_MARGE cases, où se prolonge la case du
// bord : un arbre du premier rang, haut de trois cases, reste voilé jusqu'à la
// cime, et le bord de la carte ne laisse pas filtrer un liseré de sol.
export const FOG_MARGE = 3;
const FOG_BLOC = 8;                // cases de côté d'un bloc de masque repeint d'un coup
const FOG_BLOCS_PAR_IMAGE = 64;    // blocs repeints au plus dans une image ; le reste à la suivante
export const BROUILLARD = {
  teinte: [12, 24, 34],
  inexplore: 255,                  // opacité, sur 255
  explore: 140,                    // 55 %
};
const FOND_HORS_CARTE = `rgb(${BROUILLARD.teinte.join(',')})`;
const NIVEAU_INCONNU = 1;          // case pas encore lue : aucune opacité ne vaut 1

const BUILDING_SKINS = {
  towncenter: { wall: '#d9c9a3', roof: '#a8452f', accent: '#8b6f47' },
  house: { wall: '#e0d2b0', roof: '#b4573a', accent: '#8b6f47' },
  mill: { wall: '#ddcda6', roof: '#9c7b3f', accent: '#7a6236' },
  lumbercamp: { wall: '#b08a5c', roof: '#7d5a33', accent: '#6b4c2b' },
  miningcamp: { wall: '#b3a894', roof: '#6f6a60', accent: '#5b564d' },
  farm: { wall: '#c9a44c', roof: '#a5842f', accent: '#7f6624' },
  barracks: { wall: '#cbbfa5', roof: '#8c4a3c', accent: '#6f5a3e' },
  archery: { wall: '#c7bda8', roof: '#6f7f52', accent: '#5d6b45' },
  stable: { wall: '#cdbb9a', roof: '#7a5a3a', accent: '#63482e' },
  siege: { wall: '#b9ad95', roof: '#5f5c50', accent: '#4d4a41' },
  blacksmith: { wall: '#bfb5a4', roof: '#4f4b45', accent: '#3d3a35' },
  tower: { wall: '#cfc6b2', roof: '#7c5a45', accent: '#5f4634' },
};

export class Camera {
  constructor(world) {
    this.world = world;
    this.x = 0;
    this.y = 0;
    this.zoom = 0.7;
    this.minZoom = 0.35;
    this.maxZoom = 2.1;
    this.viewWidth = 1;
    this.viewHeight = 1;
    // La vue à 360° ouverte (js/tour.js) : la même place et le même zoom, vus par une caméra qui tourne et s'incline.
    // Toutes les conversions passent alors par elle ; null en vue classique.
    this.tour = null;
  }

  setViewport(width, height) {
    this.viewWidth = width;
    this.viewHeight = height;
    const fitZoom = width / (34 * TILE);
    this.minZoom = clamp(Math.min(fitZoom, 0.55), 0.18, 0.55);
    this.clampPosition();
  }

  centerOn(x, y) { this.x = x; this.y = y; this.clampPosition(); }

  zoomBy(factor, anchorScreenX, anchorScreenY) {
    const before = this.screenToWorld(anchorScreenX, anchorScreenY);
    this.zoom = clamp(this.zoom * factor, this.minZoom, this.maxZoom);
    const after = this.screenToWorld(anchorScreenX, anchorScreenY);
    this.x += before.x - after.x;
    this.y += before.y - after.y;
    this.clampPosition();
  }

  panByScreen(dx, dy) {
    if (this.tour) this.tour.pousser(dx, dy);
    else { this.x -= dx / this.zoom; this.y -= dy / this.zoom; }
    this.clampPosition();
  }

  clampPosition() {
    const map = this.world.map;
    if (this.tour) { this.x = clamp(this.x, 0, map.pixelWidth); this.y = clamp(this.y, 0, map.pixelHeight); return; }
    const halfW = this.viewWidth / (2 * this.zoom);
    const halfH = this.viewHeight / (2 * this.zoom);
    const margin = TILE * 4;
    const minX = Math.min(halfW - margin, map.pixelWidth / 2);
    const maxX = Math.max(map.pixelWidth - halfW + margin, map.pixelWidth / 2);
    // (`hautOccupe`, `basOccupe` : les pixels d'écran pris par une bulle ou un panneau — la partie guidée
    // les donne, pour que le bord de la carte puisse en sortir. Zéro partout ailleurs : rien ne change.)
    const minY = Math.min(halfH - margin, map.pixelHeight / 2) - (this.hautOccupe || 0) / this.zoom;
    const maxY = Math.max(map.pixelHeight - halfH + margin, map.pixelHeight / 2) + (this.basOccupe || 0) / this.zoom;
    this.x = clamp(this.x, minX, maxX);
    this.y = clamp(this.y, minY, maxY);
  }

  worldToScreen(x, y) {
    if (this.tour) return this.tour.versEcran(x, y);
    return {
      x: (x - this.x) * this.zoom + this.viewWidth / 2,
      y: (y - this.y) * this.zoom + this.viewHeight / 2,
    };
  }

  screenToWorld(sx, sy) {
    if (this.tour) return this.tour.versMonde(sx, sy);
    return {
      x: (sx - this.viewWidth / 2) / this.zoom + this.x,
      y: (sy - this.viewHeight / 2) / this.zoom + this.y,
    };
  }
}

/** L'image entière à montrer pour une position dans un geste : la plus proche ; une boucle se referme, un geste s'arrête sur la dernière. */
export function rangImage(clip, image) {
  const i = Math.round(image), n = clip.images;
  return clip.boucle ? ((i % n) + n) % n : clamp(i, 0, n - 1);
}

/**
 * Position dans une animation au temps `t` (secondes), en images et
 * fraction d'image. Une boucle répartit ses images sur un tour et recommence ;
 * un geste va de la première à la dernière, puis y reste.
 */
export function positionImage(clip, t) {
  if (clip.boucle) return ((((t / clip.duree) % 1) + 1) % 1) * clip.images;
  return clamp(t / clip.duree, 0, 1) * (clip.images - 1);
}

/** Rampe douce de 0 (x ≤ a) à 1 (x ≥ b). */
function lisse(a, b, x) {
  const t = clamp((x - a) / (b - a), 0, 1);
  return t * t * (3 - 2 * t);
}

/**
 * Distance de chaque texel au plus proche texel marqué (chanfrein 3-4, en
 * texels) : deux balayages, l'un vers le bas et la droite, l'autre en retour.
 */
function distances(marque, w, h, out) {
  for (let i = 0; i < w * h; i++) out[i] = marque[i] ? 0 : 1e9;
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      const i = y * w + x;
      let v = out[i];
      if (x > 0 && out[i - 1] + 3 < v) v = out[i - 1] + 3;
      if (y > 0) {
        if (out[i - w] + 3 < v) v = out[i - w] + 3;
        if (x > 0 && out[i - w - 1] + 4 < v) v = out[i - w - 1] + 4;
        if (x < w - 1 && out[i - w + 1] + 4 < v) v = out[i - w + 1] + 4;
      }
      out[i] = v;
    }
  }
  for (let y = h - 1; y >= 0; y--) {
    for (let x = w - 1; x >= 0; x--) {
      const i = y * w + x;
      let v = out[i];
      if (x < w - 1 && out[i + 1] + 3 < v) v = out[i + 1] + 3;
      if (y < h - 1) {
        if (out[i + w] + 3 < v) v = out[i + w] + 3;
        if (x < w - 1 && out[i + w + 1] + 4 < v) v = out[i + w + 1] + 4;
        if (x > 0 && out[i + w - 1] + 4 < v) v = out[i + w - 1] + 4;
      }
      out[i] = v;
    }
  }
  for (let i = 0; i < w * h; i++) out[i] /= 3;
  return out;
}

/** Élargit le rectangle e au texel (u, v). */
/** Rend la mémoire d'un tronçon de sol et des images de son ressac (Safari compte les toiles tant qu'elles ne sont pas vidées). */
function libererTroncon(toile) {
  if (!toile) return;
  toile.width = toile.height = 0;
  if (toile.vagues) for (const c of toile.vagues.toiles) c.width = c.height = 0;
  toile.vagues = null;
}

/** La teinte lente du sol : une petite nappe translucide, herbe dorée par le soleil ou vert sombre, raccordée bord à bord. */
function teinteDuSol({ clair, sombre }) {
  const n = TEINTE_N, m = 1;
  const bruit = bruitPeriodique(n, [{ cellules: 6, poids: 0.55 }, { cellules: 12, poids: 0.3 }, { cellules: 24, poids: 0.15 }], 23);
  const c = document.createElement('canvas');
  c.width = c.height = n + 2 * m;
  const g = c.getContext('2d'), img = g.createImageData(n + 2 * m, n + 2 * m);
  for (let y = 0; y < n + 2 * m; y++) {
    for (let x = 0; x < n + 2 * m; x++) {
      const v = bruit[((y - m + n) % n) * n + ((x - m + n) % n)] * 1.7 + 0.22, o = (y * (n + 2 * m) + x) * 4;
      const [r, vert, b, a] = v > 0 ? clair : sombre;
      img.data[o] = r; img.data[o + 1] = vert; img.data[o + 2] = b;
      img.data[o + 3] = Math.min(1, Math.abs(v)) * a * 255;
    }
  }
  g.putImageData(img, 0, 0);
  return { canvas: c, n, marge: m, texel: TEINTE_TEXEL };
}

function etendre(e, u, v) {
  if (u < e.u0) e.u0 = u;
  if (u > e.u1) e.u1 = u;
  if (v < e.v0) e.v0 = v;
  if (v > e.v1) e.v1 = v;
}

/**
 * Deux moyennes glissantes de rayon `rayon` sur un masque à `k` points par case
 * reviennent à peser, pour chaque point d'une case, les cases voisines par un
 * triangle : `poids[p * n + j]` est le poids de la case j − m pour le point p
 * (0 à k − 1). La somme d'une ligne vaut `somme`.
 */
export function poidsBrouillard(k = FOG_K, rayon = FOG_RAYON) {
  const portee = 2 * rayon;               // demi-largeur du triangle, en points
  const m = Math.ceil(portee / k);        // cases voisines pesées, de chaque côté
  const n = 2 * m + 1;
  const poids = new Uint16Array(k * n);
  for (let p = 0; p < k; p++) {
    for (let d = -portee; d <= portee; d++) poids[p * n + Math.floor((p + d) / k) + m] += portee + 1 - Math.abs(d);
  }
  return { poids, m, n, somme: (portee + 1) * (portee + 1) };
}

/**
 * Le masque doux du brouillard d'une carte de w × h cases, débordant de
 * `marge` cases de chaque côté : l'opacité retenue pour chaque case de la
 * carte (`niveaux`), les cases à montrer (`connu` : explorées, ou voisines
 * d'une case explorée — le bord fondu laisse deviner une case de plus que
 * l'exploré, et un arbre qui n'y serait pas dessiné y ferait un trou net), les
 * blocs à repeindre et de quoi les repeindre sans rien allouer.
 * L'image du masque fait W × H points ; la carte y commence au point `bord`.
 */
export function creerMasqueBrouillard(w, h, k = FOG_K, rayon = FOG_RAYON, marge = FOG_MARGE) {
  const lw = w + 2 * marge, lh = h + 2 * marge;     // cases du masque, marge comprise
  const bw = Math.ceil(lw / FOG_BLOC), bh = Math.ceil(lh / FOG_BLOC);
  const { poids, m, n, somme } = poidsBrouillard(k, rayon);
  return {
    w, h, k, marge, lw, lh, W: lw * k, H: lh * k, bord: marge * k,
    poids, m, n, norme: 1 / (somme * somme),
    niveaux: new Uint8Array(w * h).fill(NIVEAU_INCONNU),
    connu: new Uint8Array(w * h),
    bw, bh, sales: new Uint8Array(bw * bh), aRepeindre: 0,
    voisines: new Uint8Array(n),
    lignes: new Uint16Array((FOG_BLOC + 2 * m) * FOG_BLOC * k),
    cumul: new Int32Array(FOG_BLOC * k),
  };
}

/** Marque comme à montrer la case (tx, ty) et ses huit voisines. */
function montrerAutour(masque, tx, ty) {
  const { w, h, connu } = masque;
  for (let y = Math.max(0, ty - 1); y <= Math.min(h - 1, ty + 1); y++) {
    for (let x = Math.max(0, tx - 1); x <= Math.min(w - 1, tx + 1); x++) connu[y * w + x] = 1;
  }
}

/**
 * Relève le brouillard du monde : l'opacité de chaque case, les cases à
 * montrer, et les blocs à repeindre — ceux que touche une case qui a changé,
 * à m cases près (et jusqu'au bout de la marge pour une case du bord). Le
 * monde relève son brouillard quatre fois par seconde, qu'il ait bougé ou
 * non : ici, une case inchangée ne coûte qu'une comparaison. Renvoie vrai si
 * quelque chose a changé.
 */
export function releverBrouillard(masque, fog) {
  const { w, h, m, marge, lw, lh, niveaux, sales, bw } = masque;
  const visible = fog.visible, explored = fog.explored;
  let change = false, oubli = false;
  for (let ty = 0, i = 0; ty < h; ty++) {
    for (let tx = 0; tx < w; tx++, i++) {
      const v = visible[i] ? 0 : explored[i] ? BROUILLARD.explore : BROUILLARD.inexplore;
      const avant = niveaux[i];
      if (v === avant) continue;
      niveaux[i] = v;
      change = true;
      if (v === BROUILLARD.inexplore) oubli = oubli || avant !== NIVEAU_INCONNU;
      else if (avant === BROUILLARD.inexplore || avant === NIVEAU_INCONNU) montrerAutour(masque, tx, ty);
      // En cases du masque : la case, m voisines de chaque côté, la marge au bord.
      const x0 = tx === 0 ? 0 : tx + marge - m, x1 = tx === w - 1 ? lw - 1 : tx + marge + m;
      const y0 = ty === 0 ? 0 : ty + marge - m, y1 = ty === h - 1 ? lh - 1 : ty + marge + m;
      const bx0 = Math.floor(Math.max(0, x0) / FOG_BLOC), bx1 = Math.floor(Math.min(lw - 1, x1) / FOG_BLOC);
      const by1 = Math.floor(Math.min(lh - 1, y1) / FOG_BLOC);
      for (let by = Math.floor(Math.max(0, y0) / FOG_BLOC); by <= by1; by++) {
        for (let b = by * bw + bx0; b <= by * bw + bx1; b++) {
          if (!sales[b]) { sales[b] = 1; masque.aRepeindre++; }
        }
      }
    }
  }
  // Une case explorée qui ne l'est plus (une partie relue, un essai) : les
  // cases à montrer se recomptent d'un bout à l'autre.
  if (oubli) {
    masque.connu.fill(0);
    for (let ty = 0, i = 0; ty < h; ty++) {
      for (let tx = 0; tx < w; tx++, i++) if (niveaux[i] !== BROUILLARD.inexplore) montrerAutour(masque, tx, ty);
    }
  }
  return change;
}

/**
 * Repeint l'opacité du bloc (bx, by) dans `data` (l'image RGBA du masque, dont
 * seul le quatrième octet est écrit) : une passe en largeur par rangée de
 * cases, puis une passe en hauteur. Hors de la carte, la case du bord se
 * prolonge : le monde ne s'assombrit pas en approchant de sa limite.
 */
function repeindreBloc(masque, data, bx, by) {
  const { w, h, k, marge, lw, lh, W, poids, m, n, niveaux, voisines, lignes, cumul, norme } = masque;
  const x0 = bx * FOG_BLOC, y0 = by * FOG_BLOC;         // en cases du masque
  const x1 = Math.min(lw, x0 + FOG_BLOC), y1 = Math.min(lh, y0 + FOG_BLOC);
  const large = (x1 - x0) * k;            // points par ligne du bloc
  const enX = (x) => { const tx = x - marge; return tx < 0 ? 0 : tx >= w ? w - 1 : tx; };
  const enY = (y) => { const ty = y - marge; return ty < 0 ? 0 : ty >= h ? h - 1 : ty; };
  // Loin de toute lisière (le plus souvent), le bloc est d'une seule opacité.
  const uni = niveaux[enY(y0) * w + enX(x0)];
  let uniforme = true;
  for (let ty = enY(y0 - m); ty <= enY(y1 - 1 + m) && uniforme; ty++) {
    for (let i = ty * w + enX(x0 - m), fin = ty * w + enX(x1 - 1 + m); i <= fin; i++) {
      if (niveaux[i] !== uni) { uniforme = false; break; }
    }
  }
  if (uniforme) {
    for (let y = y0 * k; y < y1 * k; y++) {
      for (let x = 0, o = (y * W + x0 * k) * 4 + 3; x < large; x++, o += 4) data[o] = uni;
    }
    return;
  }
  for (let y = y0 - m, o = 0; y < y1 + m; y++) {
    const rangee = enY(y) * w;
    for (let x = x0; x < x1; x++) {
      for (let j = 0; j < n; j++) voisines[j] = niveaux[rangee + enX(x + j - m)];
      for (let p = 0, q = 0; p < k; p++) {
        let s = 0;
        for (let j = 0; j < n; j++, q++) s += poids[q] * voisines[j];
        lignes[o++] = s;
      }
    }
  }
  for (let y = y0; y < y1; y++) {
    for (let p = 0; p < k; p++) {
      cumul.fill(0);
      for (let j = 0, l = (y - y0) * large; j < n; j++, l += large) {   // la ligne de la rangée y − m + j
        const poidsJ = poids[p * n + j];
        if (poidsJ) for (let x = 0; x < large; x++) cumul[x] += poidsJ * lignes[l + x];
      }
      for (let x = 0, o = ((y * k + p) * W + x0 * k) * 4 + 3; x < large; x++, o += 4) data[o] = (cumul[x] * norme + 0.5) | 0;
    }
  }
}

/**
 * Repeint dans `data` les blocs que le dernier relevé a touchés. Ceux qui
 * couvrent les cases `vue` ({ x0, y0, x1, y1 }, bornes comprises) passent
 * d'abord, tous : rien de périmé sous les yeux. Les autres ensuite, tant que
 * l'appel n'a pas repeint `max` blocs : s'il en reste (`masque.aRepeindre`),
 * ils attendent l'appel suivant — jamais un à-coup. Renvoie le rectangle de
 * points réécrit ({ x, y, w, h }), ou null s'il n'y avait rien à faire.
 */
export function repeindreBrouillard(masque, data, max = Infinity, vue = null) {
  if (masque.aRepeindre <= 0) return null;
  const { w, h, marge, lw, lh, sales, bw, bh } = masque;
  let x0 = bw, x1 = -1, y0 = bh, y1 = -1, faits = 0;
  const repeindre = (bx, by) => {
    sales[by * bw + bx] = 0;
    faits++;
    repeindreBloc(masque, data, bx, by);
    if (bx < x0) x0 = bx;
    if (bx > x1) x1 = bx;
    if (by < y0) y0 = by;
    if (by > y1) y1 = by;
  };
  if (vue) {
    // En cases du masque ; une vue qui touche le bord de la carte voit aussi la marge.
    const vx1 = Math.floor((vue.x1 >= w - 1 ? lw - 1 : vue.x1 + marge) / FOG_BLOC);
    const vy1 = Math.floor((vue.y1 >= h - 1 ? lh - 1 : vue.y1 + marge) / FOG_BLOC);
    for (let by = Math.floor((vue.y0 <= 0 ? 0 : vue.y0 + marge) / FOG_BLOC); by <= vy1; by++) {
      for (let bx = Math.floor((vue.x0 <= 0 ? 0 : vue.x0 + marge) / FOG_BLOC); bx <= vx1; bx++) {
        if (sales[by * bw + bx]) repeindre(bx, by);
      }
    }
  }
  for (let by = 0, b = 0; by < bh && faits < max; by++) {
    for (let bx = 0; bx < bw && faits < max; bx++, b++) if (sales[b]) repeindre(bx, by);
  }
  masque.aRepeindre -= faits;
  if (!faits) return null;
  const pas = FOG_BLOC * masque.k;
  const x = x0 * pas, y = y0 * pas;
  return { x, y, w: Math.min(masque.W, (x1 + 1) * pas) - x, h: Math.min(masque.H, (y1 + 1) * pas) - y };
}

export class Renderer {
  constructor(canvas, world, camera) {
    this.decorActif = true;      // le décor de la carte (decor.js) ; débrayable pour les mesures
    this.canvas = canvas;
    this.troncons = new Map();
    this.ctx = canvas.getContext('2d', { alpha: false });
    this.world = world;
    this.camera = camera;
    // Trois pixels de toile par point sur un téléphone qui en a trois : à deux,
    // toute l'image était étirée une fois et demie par le navigateur, donc
    // floue. Si la cadence ne suit pas, on redescend à deux (surveillerCadence).
    // « ?dpr=2 » ou « ?dpr=3 » dans l'adresse impose la valeur, pour un essai.
    this.dprForce = 0;
    try { this.dprForce = Math.min(3, Number(new URLSearchParams(location.search).get('dpr')) || 0); } catch { /* pas d'adresse */ }
    this.dpr = this.dprForce || Math.min(window.devicePixelRatio || 1, 3);
    this.cadence = { n: 0, duree: 0, suite: 0, temoin: 0, haut: 0, attente: 0, echecs: 0, souillee: false, fige: this.dprForce > 0 };
    this.ghost = null;
    this.selectionBox = null;
    this.alertes = [];           // foyers d'attaque à signaler sur la mini-carte (posés par Game)
    this.showGrid = false;
    this.frame = 0;
    // Particules décoratives : elles vivent dans le rendu, jamais dans la
    // simulation. Une partie rejouée à la même graine reste donc identique.
    this.particles = [];
    this.arbresEnChute = new Map(); this.arbresVersion = 0;   // js/arbres-dessin.js
    this.effetsVus = new WeakSet();
    this.sorts = new Sorts(this);   // flèches, sorts, impacts (js/sorts.js)
    chargerSprites();
    this.paysage = paysageDe(world.climatId);   // les sols, leurs couleurs et ce qu'une troupe y laisse (js/climats.js)
    this.traces = new Traces();
    chargerClimat(imagesDuClimat(world.climatId));
    this.buildTileAtlas();
    this.bruitLisiere = bruitPeriodique(BRUIT_N, [{ cellules: 8, poids: 0.65 }, { cellules: 16, poids: 0.35 }], 3);
    this.bruitEcume = bruitPeriodique(BRUIT_N, [{ cellules: 20, poids: 0.6 }, { cellules: 40, poids: 0.4 }], 5);   // strie l'écume
    this.bruitFrange = bruitPeriodique(BRUIT_N, [{ cellules: 27, poids: 0.55 }, { cellules: 40, poids: 0.45 }], 11);
    this.bruitVague = bruitPeriodique(BRUIT_N * 4, [{ cellules: 10, poids: 0.7 }, { cellules: 20, poids: 0.3 }], 7);
    this.nappeTeinte = teinteDuSol(this.paysage.teinte);
    this.eauVive = true;               // le ressac et les reflets (reglerFinesse les coupe en « Légère »)
    /** Ce que le sol garde des pas en ce point du monde (js/traces.js), ou rien. */
    this.solDesTraces = (x, y) => {
      const { map } = this.world, tx = Math.floor(x / TILE), ty = Math.floor(y / TILE);
      return map.inBounds(tx, ty) ? this.paysage.traces[solEn(this.sol, map, ty * map.w + tx)] || null : null;
    };
    this.initFogCanvas();
    this.resize();
  }

  // --- Atlas de tuiles ------------------------------------------------------

  buildTileAtlas() {
    this.atlas = {};
    for (const terrain of Object.keys(TERRAIN_COLORS)) {
      const variants = [];
      for (let v = 0; v < 3; v++) {
        const c = document.createElement('canvas');
        c.width = TILE; c.height = TILE;
        const g = c.getContext('2d');
        const colors = TERRAIN_COLORS[terrain];
        g.fillStyle = colors[v % colors.length];
        g.fillRect(0, 0, TILE, TILE);
        // Grain : quelques touches plus claires/sombres, figées une fois pour toutes.
        const seedBase = Number(terrain) * 97 + v * 31;
        for (let i = 0; i < 9; i++) {
          const r = ((seedBase + i * 53) % 97) / 97;
          const r2 = ((seedBase + i * 29) % 89) / 89;
          const r3 = ((seedBase + i * 17) % 71) / 71;
          g.fillStyle = r3 > 0.5 ? 'rgba(255,255,255,0.035)' : 'rgba(0,0,0,0.045)';
          const size = 2 + r3 * 4;
          g.fillRect(r * TILE, r2 * TILE, size, size);
        }
        if (Number(terrain) === TERRAIN.WATER) {
          g.strokeStyle = 'rgba(255,255,255,0.13)';
          g.lineWidth = 1.5;
          g.beginPath();
          g.moveTo(2, 10 + v * 3); g.lineTo(TILE - 2, 8 + v * 4);
          g.moveTo(2, 22 + v * 2); g.lineTo(TILE - 2, 24 - v * 2);
          g.stroke();
        }
        variants.push(c);
      }
      this.atlas[terrain] = variants;
    }
  }

  initFogCanvas() {
    const map = this.world.map;
    const masque = creerMasqueBrouillard(map.w, map.h);
    this.fogMasque = masque;
    this.fogCanvas = document.createElement('canvas');
    this.fogCanvas.width = masque.W;
    this.fogCanvas.height = masque.H;
    this.fogCtx = this.fogCanvas.getContext('2d');
    this.fogImage = this.fogCtx.createImageData(masque.W, masque.H);
    this.fogPeint = false;
    // La teinte est posée une fois pour toutes : seule l'opacité change ensuite.
    const data = this.fogImage.data, [r, v, b] = BROUILLARD.teinte;
    for (let o = 0; o < data.length; o += 4) { data[o] = r; data[o + 1] = v; data[o + 2] = b; }
  }

  resize() {
    const rect = this.canvas.getBoundingClientRect();
    const w = Math.max(1, Math.round(rect.width));
    const h = Math.max(1, Math.round(rect.height));
    this.canvas.width = Math.round(w * this.dpr);
    this.canvas.height = Math.round(h * this.dpr);
    this.width = w;
    this.height = h;
    this.camera.setViewport(w, h);
    if (this.vue360) this.vue360.tailler();
  }

  /**
   * Plafond de pixels de toile par point : 3 (« Fine ») ou 2 (« Légère »,
   * choisie au menu de pause). Remet le garde-fou à zéro ; à 2, il n'a plus
   * rien à surveiller.
   */
  reglerFinesse(plafond) {
    const vive = plafond >= 3;
    if (vive !== this.eauVive) { this.eauVive = vive; this.viderTroncons('0:'); }   // les tronçons portent les images du ressac
    this.ctx.canvas.classList?.toggle('dore', vive);   // la lumière dorée (css/jeu.css), la même qu'à 360° (js/vue360-matieres.js)
    const voulu = this.dprForce || Math.min(window.devicePixelRatio || 1, plafond);
    this.cadence = { n: 0, duree: 0, suite: 0, temoin: 0, haut: 0, attente: 0, echecs: 0, souillee: false, fige: this.dprForce > 0 || plafond < 3 };
    if (voulu !== this.dpr) { this.dpr = voulu; this.resize(); }
  }

  /** Une troupe vient d'arriver : la fenêtre de mesure en cours ne vaut rien. */
  troupeArrivee() { this.cadence.souillee = true; }

  /**
   * Garde-fou de la toile à trois pixels par point, par fenêtres de cent vingt
   * images. Deux fenêtres de suite sous quarante-cinq images par seconde : on
   * passe à deux pixels par point pour UNE fenêtre témoin. Si elle est
   * nettement plus rapide (un cinquième de mieux), c'est bien la toile qui
   * pesait : on y reste pour la partie, et le zoom de départ se recale
   * (surToileReduite). Sinon — un téléphone en économie d'énergie tourne à
   * trente images par seconde quoi qu'on dessine — on remonte à trois et on
   * ne réessaiera que si le jeu ralentit encore d'un cinquième par rapport à
   * cette mesure. Une fenêtre où une troupe arrivait, ou
   * qui contient un retour d'arrière-plan, est écartée. Rien n'est retenu
   * d'une partie à l'autre.
   */
  surveillerCadence(dt) {
    const c = this.cadence;
    if (this.camera.tour) { c.souillee = true; return; }   // la vue à 360° a son propre garde-fou
    if (c.fige || (this.dpr <= 2 && !c.temoin)) return;
    // L'attente d'abord : l'à-coup du sol qui se recuit après un changement de
    // toile ne doit pas souiller la fenêtre qui suit.
    if (c.attente > 0) { if (--c.attente === 0) c.souillee = false; return; }
    if (dt >= 0.2) { c.souillee = true; return; }
    c.n++; c.duree += dt;
    // (La fenêtre témoin est courte : pendant qu'elle dure, toute l'image est plus douce.)
    if (c.n < (c.temoin ? 40 : 120)) return;
    const moyenne = c.duree / c.n;
    const ecartee = c.souillee || etatModeles3d().etat === 'chargement';
    c.n = 0; c.duree = 0; c.souillee = false;
    if (ecartee) {
      // Un témoin écarté (une troupe arrivait) ne laisse pas la toile réduite.
      if (c.temoin) { this.dpr = c.haut; this.resize(); c.temoin = 0; c.attente = 12; }
      c.suite = 0; return;
    }
    if (c.temoin) {
      if (moyenne < c.temoin * 0.8) {
        c.fige = true;
        if (this.surToileReduite) this.surToileReduite();
      } else {
        this.dpr = c.haut; this.resize();
        // La toile réduite n'a rien gagné : ce n'est pas elle qui borne la
        // cadence (économie d'énergie, écran à trente images par seconde).
        // On retient la cadence mesurée à trois pixels par point, et on ne
        // réessaiera que si le jeu devient nettement plus lent qu'elle — le
        // garde-fou reste armé, sans retomber dans le flou à intervalles.
        c.seuil = c.temoin * 1.2;
        c.attente = 1800 * 2 ** c.echecs; c.echecs++;
      }
      c.temoin = 0; c.suite = 0;
      return;
    }
    c.suite = moyenne > Math.max(1 / 45, c.seuil || 0) ? c.suite + 1 : 0;
    if (c.suite >= 2) {
      c.temoin = moyenne; c.haut = this.dpr;
      this.dpr = 2; this.resize();
      c.attente = 12;   // le temps que le sol se recuise à l'autre niveau
    }
  }

  // --- Boucle de rendu ------------------------------------------------------

  render(dt = 1 / 60) {
    this.horloge = (this.horloge || 0) + dt;   // cadence des poses de travail
    const ctx = this.ctx;
    this.frame++;
    this.surveillerCadence(dt);
    this.dt = Math.min(0.05, dt);
    this.sorts.suivre(this.dt);
    this.suivreEffets();
    this.majParticules(this.dt);
    suivreLesArbres(this);
    if (this.camera.tour && this.vue360) { this.libererSol(); this.vue360.dessiner(this.dt); return; }   // la vue à 360° (js/vue360.js) a ses propres toiles
    ctx.setTransform(this.dpr, 0, 0, this.dpr, 0, 0);
    ctx.globalAlpha = 1;   // un dessin interrompu à l'image d'avant ne voile pas celle-ci
    ctx.fillStyle = FOND_HORS_CARTE;   // hors de la carte : la teinte du brouillard
    ctx.fillRect(0, 0, this.width, this.height);

    const cam = this.camera;
    // Du monde à la toile : pixel de toile = monde × echelle + origine, et
    // l'origine est un pixel ENTIER. Au zoom de départ (echelle 2), tronçons
    // de sol, bâtiments et troupes — tous à deux pixels par pixel monde —
    // sont alors recopiés pixel pour pixel ; la caméra glisse par pas d'un
    // pixel d'écran. calerX / calerY posent une image sur un pixel entier.
    this.versToile = {
      echelle: cam.zoom * this.dpr,
      x: Math.round((this.width / 2 - cam.x * cam.zoom) * this.dpr),
      y: Math.round((this.height / 2 - cam.y * cam.zoom) * this.dpr),
    };
    ctx.save();
    ctx.setTransform(this.versToile.echelle, 0, 0, this.versToile.echelle, this.versToile.x, this.versToile.y);

    const view = this.visibleTileRange();
    this.majBrouillard(view);   // avant de dessiner : arbres et décor suivent les cases à montrer
    this.drawTerrain(view);
    this.drawResources(view);
    dessinerBancs(this, view);
    dessinerSillages(this, view);
    dessinerOiseaux(this, view, false);
    this.drawRubble();
    dessinerSolDesRemparts(this, view);
    this.traces.dessiner(ctx, view, this.horloge);
    this.dessinerCadavres();
    this.dessinerCerclesDesPositions();
    this.sorts.dessinerSous(ctx, versVueClassique);
    this.drawEntities();
    this.sorts.dessiner(ctx, versVueClassique);
    this.drawEffects();
    this.drawParticules();
    dessinerOiseaux(this, view, true);
    if (!this.ghost?.trace) this.drawGhost();
    ctx.restore();

    this.eclairer(view);   // sous le brouillard : une case oubliée n'a pas de soleil
    this.drawFog();
    if (this.ghost?.trace) {   // le tracé d'un rempart passe par-dessus le brouillard : on voit où il s'arrête
      ctx.save();
      ctx.setTransform(this.versToile.echelle, 0, 0, this.versToile.echelle, this.versToile.x, this.versToile.y);
      this.drawGhost();
      ctx.restore();
    }
    this.drawSelectionBox();
  }

  visibleTileRange() {
    const cam = this.camera;
    const halfW = this.width / (2 * cam.zoom);
    const halfH = this.height / (2 * cam.zoom);
    const map = this.world.map;
    if (cam.tour) {   // ce que l'écran couvre au sol n'est plus un rectangle : celui qui l'entoure
      const c = cam.tour.coins(), xs = c.map((p) => p.x), ys = c.map((p) => p.y);
      const left = Math.min(...xs), right = Math.max(...xs), top = Math.min(...ys), bottom = Math.max(...ys);
      const case_ = (v, max) => clamp(Math.floor(v / TILE), 0, max - 1);
      return { x0: case_(left, map.w), x1: case_(right, map.w), y0: case_(top, map.h), y1: case_(bottom, map.h), left, right, top, bottom };
    }
    return {
      x0: clamp(Math.floor((cam.x - halfW) / TILE) - 1, 0, map.w - 1),
      x1: clamp(Math.ceil((cam.x + halfW) / TILE) + 1, 0, map.w - 1),
      y0: clamp(Math.floor((cam.y - halfH) / TILE) - 1, 0, map.h - 1),
      y1: clamp(Math.ceil((cam.y + halfH) / TILE) + 1, 0, map.h - 1),
      left: cam.x - halfW, right: cam.x + halfW,
      top: cam.y - halfH, bottom: cam.y + halfH,
    };
  }

  /** Les nappes de sol au niveau de ce zoom, ou null tant qu'une manque. */
  nappesPour(zoom) {
    const nappes = {};
    for (const [t, cle] of Object.entries(this.paysage.nappes)) {
      nappes[t] = textureSol(cle, zoom);
      if (!nappes[t]) return null;
    }
    return nappes;
  }

  drawTerrain(view) {
    // Les tronçons cuits avant l'arrivée de l'atlas du décor n'en ont pas :
    // dès qu'il est là (ou que le décor bascule), on repart de zéro.
    const atlas = spriteDe(this.paysage.decor);
    const decorPret = !!(atlas && atlas.pret && this.decorActif);
    if (decorPret !== this.decorCuit) { this.decorCuit = decorPret; this.troncons.clear(); }
    this.suivreSol();
    this.oublierTronconsModifies();
    this.cuissons = 0;   // tronçons cuits dans cette image (voir troncon)
    const zoom = this.camera.zoom;
    // Le niveau fin (2 px par pixel monde) sert dès le zoom 0,75, comme
    // toujours — et dès 0,5 sur une toile à trois pixels par point, sinon le
    // sol y serait étiré deux fois. Et la nappe est celle DU NIVEAU, pas celle
    // du zoom : un tronçon fin peint avec la nappe demi-taille coûterait quatre
    // fois la mémoire pour une herbe aussi floue.
    const niveau = (this.solFinRefuse || zoom < Math.min(0.75, 1.5 / this.dpr)) ? 1 : 0;
    const nappes = this.nappesPour(niveau === 0 ? 1 : 0.5);
    if (!nappes) { this.drawTerrainTuiles(view); return; }

    // Le sol est pré-rendu par TRONÇONS de TRONCON × TRONCON cases, mis en
    // cache : le terrain ne change presque jamais (voir oublierTronconsModifies),
    // et le brouillard se peint par-dessus.
    // Une image affiche une dizaine de tronçons, là où le rendu case par case
    // coûtait des centaines d'opérations. Deux résolutions : fine (2 px par
    // pixel monde) pour le jeu, grossière au zoom arrière — réduire une nappe
    // de trop scintille au défilement.
    const taille = TRONCON * TILE;
    const cx0 = Math.floor(Math.max(0, view.left) / taille), cx1 = Math.floor(Math.min(this.world.map.pixelWidth - 1, view.right) / taille);
    const cy0 = Math.floor(Math.max(0, view.top) / taille), cy1 = Math.floor(Math.min(this.world.map.pixelHeight - 1, view.bottom) / taille);
    const r = RECOUVREMENT;
    // Le cache doit tenir au moins la vue entière : au zoom minimal d'un
    // téléphone en portrait, elle dépasse 40 tronçons, et un LRU parcouru en
    // boucle sur plus qu'il n'en tient rate chaque accès — tout était recuit
    // à chaque image.
    this.tronconsMax = Math.max(TRONCONS_MAX, (cx1 - cx0 + 1) * (cy1 - cy0 + 1) + 4);
    const pret = this.solPret(niveau, nappes);
    if (pret) {
      this.ctx.save();
      this.ctx.setTransform(1, 0, 0, 1, 0, 0);
      this.ctx.drawImage(pret.toile, this.versToile.x - pret.x, this.versToile.y - pret.y);
      this.ctx.restore();
    }
    // Le recouvrement s'arrête au bord de la carte : au-delà, aucun brouillard
    // ne le couvre, et une bande du terrain inexploré restait visible.
    this.ctx.save();
    this.ctx.beginPath();
    this.ctx.rect(0, 0, this.world.map.pixelWidth, this.world.map.pixelHeight);
    this.ctx.clip();
    let manque = false;
    const vus = [];
    for (let cy = cy0; cy <= cy1 && !manque; cy++) {
      for (let cx = cx0; cx <= cx1; cx++) {
        const t = this.troncon(cx, cy, niveau, nappes);
        if (!t) { manque = true; break; }
        if (!pret) this.ctx.drawImage(t, cx * taille - r, cy * taille - r, taille + 2 * r, taille + 2 * r);
        vus.push({ t, x: cx * taille - r, y: cy * taille - r });
      }
    }
    if (!manque && niveau === 0 && this.eauVive) this.animerEau(view, vus);
    this.ctx.restore();
    // Une toile refusée (mémoire graphique pleine) : le niveau fin est
    // abandonné pour la partie ; si même le grossier manque, des tuiles de
    // couleur, sans aucune toile — jamais un écran noir.
    if (manque) {
      // Les tronçons fins déjà cuits ne serviront plus : leur mémoire est
      // rendue tout de suite, c'est elle qui permet au niveau grossier de passer.
      if (niveau === 0) { this.solFinRefuse = true; this.viderTroncons('0:'); }
      this.drawTerrainTuiles(view);
    }
  }

  /**
   * Le sol de l'écran, gardé tout prêt : les tronçons en vue, déjà à l'échelle
   * de la toile, avec MARGE_SOL points de plus tout autour. Tant que la vue
   * reste dans cette marge, le sol est une seule image recopiée pixel pour
   * pixel, au lieu d'une quinzaine agrandies à chaque image. Il est repeint
   * quand la vue en sort, ou qu'un de ses tronçons a été refait. Rend
   * { toile, x, y } (l'origine du monde dans cette toile), ou null pendant un
   * zoom (tout y change à chaque image) et si la mémoire manque : le sol se
   * peint alors directement.
   */
  solPret(niveau, nappes) {
    const { echelle, x, y } = this.versToile, fixe = this.echelleDuSol === echelle;
    this.echelleDuSol = echelle;
    if (!fixe || this.solPretRefuse) return null;
    const marge = Math.round(MARGE_SOL * this.dpr), W = this.canvas.width + 2 * marge, H = this.canvas.height + 2 * marge;
    let s = this.solGarde;
    if (!s || s.toile.width !== W || s.toile.height !== H) {
      this.libererSol();
      const toile = document.createElement('canvas');
      toile.width = W; toile.height = H;
      const g = toile.getContext('2d', { alpha: false });
      if (!g) { this.solPretRefuse = true; return null; }
      s = this.solGarde = { toile, g, x: 0, y: 0, echelle: 0, niveau, troncons: [] };
    }
    let bon = s.echelle === echelle && s.niveau === niveau && x <= s.x && x >= s.x - 2 * marge && y <= s.y && y >= s.y - 2 * marge;
    // (Demander chaque tronçon le garde en cache, et fait refaire ceux qui sont périmés.)
    if (bon) for (const v of s.troncons) if (this.troncon(v.cx, v.cy, niveau, nappes) !== v.t) bon = false;
    if (bon) return s;
    const taille = TRONCON * TILE, r = RECOUVREMENT, { pixelWidth, pixelHeight } = this.world.map, g = s.g;
    Object.assign(s, { x: x + marge, y: y + marge, echelle, niveau, troncons: [] });
    const premier = (o) => Math.floor(Math.max(0, -o / echelle) / taille), dernier = (o, cote, carte) => Math.floor(Math.min(carte - 1, (cote - o) / echelle) / taille);
    const cx0 = premier(s.x), cx1 = dernier(s.x, W, pixelWidth), cy0 = premier(s.y), cy1 = dernier(s.y, H, pixelHeight);
    this.tronconsMax = Math.max(TRONCONS_MAX, (cx1 - cx0 + 1) * (cy1 - cy0 + 1) + 4);
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.fillStyle = FOND_HORS_CARTE;
    g.fillRect(0, 0, W, H);
    g.setTransform(echelle, 0, 0, echelle, s.x, s.y);
    g.save();
    g.beginPath(); g.rect(0, 0, pixelWidth, pixelHeight); g.clip();
    for (let cy = cy0; cy <= cy1; cy++) {
      for (let cx = cx0; cx <= cx1; cx++) {
        const t = this.troncon(cx, cy, niveau, nappes);
        if (!t) { g.restore(); this.solPretRefuse = true; this.libererSol(); return null; }
        g.drawImage(t, cx * taille - r, cy * taille - r, taille + 2 * r, taille + 2 * r);
        s.troncons.push({ cx, cy, t });
      }
    }
    g.restore();
    return s;
  }

  libererSol() {
    if (this.solGarde) this.solGarde.toile.width = this.solGarde.toile.height = 0;
    this.solGarde = null;
  }

  /**
   * Le terrain change rarement — un gisement d'or épuisé laisse de la terre —,
   * mais un tronçon en cache garderait l'ancien sol. Les tronçons qui couvrent
   * la case, à deux cases près (fondu et ondulation des lisières, décor voisin),
   * sont périmés aux deux niveaux : ils seront refaits, un par image.
   */
  oublierTronconsModifies() {
    const map = this.world.map;
    const modifies = map.terrainModifie;
    if (!modifies || modifies.size === 0) return;
    for (const i of modifies) {
      const tx = i % map.w, ty = Math.floor(i / map.w);
      this.perimerTroncons((tx - 2) * TILE, (ty - 2) * TILE, (tx + 3) * TILE, (ty + 3) * TILE);
    }
    modifies.clear();
  }

  /**
   * L'atelier de cartes vient de repeindre des cases (js/pinceau.js, `relever`) : tout ce qui se déduit du terrain se
   * refait — le sol des bases, le décor, les essences des arbres, la profondeur de l'eau —, et les tronçons touchés
   * avec. L'eau se colore selon sa distance à la rive : une rive qui bouge se voit huit cases plus loin.
   */
  solRepeint({ x0, y0, x1, y1, eau }) {
    const bord = eau ? Math.ceil(FONDS_MAX) + 2 : 2;
    this.solCarte = null;
    this.essences = null;
    if (eau) this.fondsCarte = null;
    this.suivreSol();
    this.perimerTroncons((x0 - bord) * TILE, (y0 - bord) * TILE, (x1 + 1 + bord) * TILE, (y1 + 1 + bord) * TILE);
    this.minimapDirty = true;
  }

  /** Reste-t-il à refaire des tronçons de sol que l'on voit ? */
  solEnRetard() {
    const v = this.visibleTileRange(), dedans = (cle, k, a, b) => { const c = Number(cle.split(':')[k]) * TRONCON; return c <= b && c + TRONCON > a; };
    for (const [cle, t] of this.troncons) if (t.perime && dedans(cle, 1, v.x0, v.x1) && dedans(cle, 2, v.y0, v.y1)) return true;
    return false;
  }

  /**
   * Périme, aux deux niveaux, les tronçons de sol qui touchent ce rectangle
   * monde. Un tronçon périmé n'est pas oublié : il reste affiché tel quel
   * jusqu'à ce que son tour vienne d'être refait (voir troncon) — un bâtiment
   * posé à cheval sur quatre tronçons les faisait tous recuire dans la même
   * image, et cela se sentait. Sa cour arrive une à trois images plus tard.
   */
  perimerTroncons(x0, y0, x1, y1) {
    const taille = TRONCON * TILE, r = RECOUVREMENT;
    for (let cy = Math.floor((y0 - r) / taille); cy <= Math.floor((y1 + r) / taille); cy++) {
      for (let cx = Math.floor((x0 - r) / taille); cx <= Math.floor((x1 + r) / taille); cx++) {
        for (let niveau = 0; niveau < 2; niveau++) {
          const toile = this.troncons.get(`${niveau}:${cx}:${cy}`);
          if (toile) toile.perime = true;
        }
        if (this.vue360) this.vue360.perimerSol(cx, cy);
      }
    }
  }

  /**
   * Le sol apparent et le filtre du décor (decor.js) suivent les bâtiments que
   * le joueur CONNAÎT : les siens, et ceux de l'adversaire qu'il voit ou qu'il
   * a vus — un sol qui changerait sous le brouillard trahirait un chantier.
   * À chaque image, deux signatures (quelques opérations par bâtiment) : les
   * bâtiments du monde, et ceux de l'adversaire que l'on voit à l'instant. Le
   * reste n'est refait que lorsqu'un bâtiment est posé, tombe, entre dans la
   * vue ou en sort, et seuls les tronçons de sol touchés sont périmés. (La
   * seconde signature suffit à suivre le brouillard ; le relevé de toutes les
   * vingt images, plus bas, retire la cour d'un bâtiment adverse sorti de la
   * vue une fois son délai passé — DELAI_COUR, decor.js.)
   * La carte n'est pas modifiée.
   */
  suivreSol() {
    const world = this.world, map = world.map;
    const neuve = this.solCarte !== map;
    const vues = this.signatureVues();
    if (vues !== this.vuesRelevees) { this.vuesRelevees = vues; this.signatureBatiments = null; }   // comme un bâtiment posé ou tombé
    let signature = world.buildings.length;
    for (const b of world.buildings) signature = (Math.imul(signature, 31) + b.id) | 0;
    // (Le brouillard vient de bouger — majBrouillard l'a noté en le relevant —
    // ou un tiers de seconde a passé : un bâtiment adverse a pu entrer dans la vue.)
    const brouillardBouge = world.fog.dirty || this.brouillardBouge;
    this.brouillardBouge = false;
    if (!neuve && signature === this.signatureBatiments && !brouillardBouge && this.frame % 20) return;
    this.signatureBatiments = signature;
    if (neuve) { this.solCarte = map; this.connus = new Map(); this.sol = null; this.decor = null; this.solBase = solDeBase(map, this.paysage.sableDuPeuple ? world.players : []); }
    const debout = (id) => { const b = world.byId.get(id); return !!b && !b.dead; };
    const change = releverBatiments(this.connus, world.buildings, world.humanIndex, (b) => this.isEntityVisible(b), debout, this.horloge || 0);
    if (!change && !neuve) return;
    const batiments = [...this.connus.values()];
    // Connus mais tombés hors de vue : oubliés quand on reverra l'endroit (voir signatureVues).
    this.tombes = batiments.filter((c) => !debout(c.id));
    const avant = this.sol;
    this.sol = solApparent(this.solBase, map, batiments, world.players);
    if (avant) {
      for (let i = 0; i < avant.length; i++) {
        if (avant[i] === this.sol[i]) continue;
        const tx = i % map.w, ty = (i - tx) / map.w;
        this.perimerTroncons((tx - 2) * TILE, (ty - 2) * TILE, (tx + 3) * TILE, (ty + 3) * TILE);
        this.minimapDirty = true;
      }
    } else this.minimapDirty = true;
    // Une pièce cuite que le filtre vient de cacher ou de rendre : son tronçon est à refaire.
    for (const d of filtrerDecor(this.decorCarte(), batiments, map.startPositions, this.sol)) {
      if (!neuve) this.perimerTroncons(d.x - 2 * TILE, d.y - 3 * TILE, d.x + 2 * TILE, d.y + TILE);
    }
  }

  /**
   * Ce que l'on voit, à l'instant, des bâtiments adverses — et de la place de
   * ceux qui sont tombés hors de vue : un nombre, qui change dès que l'un
   * d'eux entre dans la vue ou en sort.
   */
  signatureVues() {
    const humain = this.world.humanIndex;
    let s = 0;
    for (const b of this.world.buildings) {
      if (b.playerIndex !== humain && this.isEntityVisible(b)) s = (Math.imul(s, 31) + b.id + 1) | 0;
    }
    if (this.tombes) for (const c of this.tombes) if (this.isEntityVisible(c)) s = (Math.imul(s, 31) - c.id) | 0;
    return s;
  }

  /** Rend la mémoire des tronçons de sol en cache (tous, ou ceux d'un niveau : « 0: », « 1: »). */
  viderTroncons(prefixe = '') {
    // Le tampon de travail aussi (tamponTroncon le recrée à la demande).
    if (this.tampon) { this.tampon.width = this.tampon.height = 0; this.tampon = null; }
    this.libererSol();
    if (!this.troncons) return;
    for (const [cle, toile] of [...this.troncons]) {
      if (!cle.startsWith(prefixe)) continue;
      libererTroncon(toile);
      this.troncons.delete(cle);
    }
  }

  /** Le tronçon (cx, cy) au niveau demandé, rendu à la première demande. */
  troncon(cx, cy, niveau, nappes) {
    const cle = `${niveau}:${cx}:${cy}`;
    if (!this.troncons) this.troncons = new Map();
    const cache = this.troncons;
    let c = cache.get(cle);
    // Périmé : refait sur une toile neuve si l'image n'a encore rien cuit,
    // sinon affiché tel quel — son tour viendra à l'image suivante.
    if (c && c.perime && this.cuissons < (this.recuissons || RECUISSONS_PAR_IMAGE)) {
      const vieux = c;
      this.cuissons++;
      try { c = this.rendreTroncon(cx, cy, niveau === 0 ? 2 : 1, nappes); } catch { return null; }
      cache.delete(cle); cache.set(cle, c);
      libererTroncon(vieux);
      return c;
    }
    if (c) { cache.delete(cle); cache.set(cle, c); return c; }   // le plus récent en dernier
    if (cache.size >= (this.tronconsMax || TRONCONS_MAX)) {
      // Le plus ancien sort, et sa toile est rendue tout de suite (Safari
      // compte la mémoire des toiles tant qu'elles ne sont pas vidées).
      const cleVieux = cache.keys().next().value;
      const vieux = cache.get(cleVieux);
      cache.delete(cleVieux);
      libererTroncon(vieux);
    }
    try { c = this.rendreTroncon(cx, cy, niveau === 0 ? 2 : 1, nappes); } catch { return null; }
    this.cuissons++;
    cache.set(cle, c);
    return c;
  }

  /**
   * Un tronçon : le terrain de base sur toute la surface, puis chaque terrain
   * plus prioritaire à travers son masque de couverture. Le tronçon déborde
   * d'un recouvrement tout autour ; les masques, calculés en coordonnées
   * monde, y sont les mêmes que chez le voisin.
   */
  rendreTroncon(cx, cy, echelle, nappes) {
    const toile = { c: null };
    try {
      return this.peindreTroncon(cx, cy, echelle, nappes, toile);
    } catch (erreur) {
      libererTroncon(toile.c);   // à moitié peinte : sa mémoire tout de suite
      throw erreur;
    }
  }

  peindreTroncon(cx, cy, echelle, nappes, toile) {
    const taille = TRONCON * TILE, r = RECOUVREMENT;
    const X0 = cx * taille - r, Y0 = cy * taille - r, cote = taille + 2 * r;
    const canvas = document.createElement('canvas');
    toile.c = canvas;
    canvas.width = cote * echelle; canvas.height = cote * echelle;
    const ctx = canvas.getContext('2d');
    if (!ctx) throw new Error('mémoire graphique saturée (tronçon de sol refusé)');
    ctx.setTransform(echelle, 0, 0, echelle, -X0 * echelle, -Y0 * echelle);

    const { presents, masques, etendues, rivage, fonds } = this.couverturesTroncon(X0, Y0, cote, echelle > 1 && this.eauVive);
    this.dessinerNappe(ctx, nappes[TERRAIN_PAR_PRIORITE[presents[0]]], X0, Y0, cote, cote);
    const teinter = () => this.dessinerNappe(ctx, this.nappeTeinte, X0, Y0, cote, cote);
    if (presents.length === 1) {
      if (fonds) this.poserCalque(ctx, fonds, X0, Y0); else teinter();
      this.cuireDecor(ctx, X0, Y0, cote);
      return canvas;
    }

    // Chaque couche, sur le rectangle où son masque n'est pas nul : son contenu
    // sur un tampon, passé par le masque (agrandi avec lissage : 2 px monde par
    // texel suffisent à un fondu de 10), puis posé sur le tronçon.
    const tampon = this.tamponTroncon(canvas.width);
    const g = tampon.getContext('2d');
    const n = cote / RES_MASQUE;
    const composer = (img, e, peindre) => {
      if (e.u1 < e.u0) return;   // présent dans la couronne, mais n'entre pas
      const x = X0 + e.u0 * RES_MASQUE, y = Y0 + e.v0 * RES_MASQUE;
      const w = (e.u1 - e.u0 + 1) * RES_MASQUE, h = (e.v1 - e.v0 + 1) * RES_MASQUE;
      g.setTransform(echelle, 0, 0, echelle, -X0 * echelle, -Y0 * echelle);
      g.clearRect(x, y, w, h);
      peindre(x, y, w, h);
      // Le masque passe par un canvas neuf à chaque fois : petit (136 px de
      // côté), et jamais réutilisé — un canvas réécrit par putImageData puis
      // redessiné aussitôt a déjà valu des instantanés périmés sur WebKit.
      const masque = document.createElement('canvas');
      masque.width = n; masque.height = n;
      masque.getContext('2d').putImageData(img, 0, 0);
      g.globalCompositeOperation = 'destination-in';
      g.drawImage(masque, e.u0, e.v0, w / RES_MASQUE, h / RES_MASQUE, x, y, w, h);
      g.globalCompositeOperation = 'source-over';
      const sx = (x - X0) * echelle, sy = (y - Y0) * echelle, sw = w * echelle, sh = h * echelle;
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.drawImage(tampon, sx, sy, sw, sh, sx, sy, sw, sh);
      ctx.setTransform(echelle, 0, 0, echelle, -X0 * echelle, -Y0 * echelle);
    };
    const nappe = (cle) => (x, y, w, h) => this.dessinerNappe(g, nappes[cle], x, y, w, h);
    let teinte = false;
    for (let l = 1; l < presents.length; l++) {
      const terrain = TERRAIN_PAR_PRIORITE[presents[l]];
      if (terrain === TERRAIN.WATER) {
        teinter(); teinte = true;                                              // la terre est finie
        composer(rivage.plage.img, rivage.plage.e, nappe(TERRAIN.SAND));      // sa plage, qui descend sous l'eau
      }
      composer(masques[l], etendues[l], nappe(terrain));
      if (terrain === TERRAIN.WATER) {
        this.poserCalque(ctx, fonds, X0, Y0);
        this.poserCalque(ctx, rivage.ecume, X0, Y0);
        canvas.vagues = rivage.vagues;
      }
    }
    if (!teinte) teinter();
    this.cuireDecor(ctx, X0, Y0, cote);
    return canvas;
  }

  /** Un calque en couleur (une ImageData de RES_MASQUE pixels monde par texel), posé sur un tronçon. */
  poserCalque(ctx, calque, X0, Y0) {
    const { u0, v0, u1, v1 } = calque.e;
    if (u1 < u0) return;
    const c = document.createElement('canvas'), R = RES_MASQUE;   // (neuf à chaque fois : voir composer)
    c.width = calque.img.width; c.height = calque.img.height;
    c.getContext('2d').putImageData(calque.img, 0, 0);
    ctx.drawImage(c, u0, v0, u1 - u0 + 1, v1 - v0 + 1, X0 + u0 * R, Y0 + v0 * R, (u1 - u0 + 1) * R, (v1 - v0 + 1) * R);
  }

  /**
   * La profondeur de l'eau en tout point de la carte : la distance à la terre
   * la plus proche, en cases, sur FOND_PAS points par case. L'eau ne bouge pas
   * d'une partie : calculée une fois par carte.
   */
  profondeurs() {
    const map = this.world.map;
    if (this.fondsCarte && this.fondsCarte.carte === map) return this.fondsCarte;
    const w = map.w * FOND_PAS, h = map.h * FOND_PAS;
    const terre = new Uint8Array(w * h);
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) terre[y * w + x] = map.terrain[((y / FOND_PAS) | 0) * map.w + ((x / FOND_PAS) | 0)] === TERRAIN.WATER ? 0 : 1;
    let d = distances(terre, w, h, new Float32Array(w * h));
    for (let i = 0; i < d.length; i++) d[i] = Math.min(FONDS_MAX + 1, Math.max(0, d[i] - 0.5) / FOND_PAS);
    // Trois passes de lissage : la distance fait des arêtes au milieu d'un lac.
    for (let k = 0; k < 3; k++) {
      const e = new Float32Array(w * h);
      for (let y = 0; y < h; y++) {
        const a = Math.max(0, y - 1) * w, b = y * w, c = Math.min(h - 1, y + 1) * w;
        for (let x = 0; x < w; x++) {
          const g = Math.max(0, x - 1), r = Math.min(w - 1, x + 1);
          e[b + x] = (d[a + g] + d[a + r] + d[c + g] + d[c + r] + 2 * (d[a + x] + d[c + x] + d[b + g] + d[b + r]) + 4 * d[b + x]) / 16;
        }
      }
      d = e;
    }
    this.fondsCarte = { carte: map, d, w, h };
    return this.fondsCarte;
  }

  /**
   * La couleur de l'eau selon sa profondeur, en un seul calque : du turquoise
   * au bord, un bleu soutenu au large. `eau` : la part d'eau de chaque texel
   * (rien ne déteint sur la terre) ; absente, le tronçon n'est que de l'eau.
   */
  calqueFonds(X0, Y0, n, eau) {
    const { d, w, h } = this.profondeurs(), FONDS = this.paysage.fonds;
    const img = new ImageData(n, n), e = { u0: n, v0: n, u1: -1, v1: -1 }, px = img.data;
    const pas = TILE / FOND_PAS, bruit = this.bruitVague, nb = BRUIT_N * 4;
    const uu = X0 / RES_MASQUE, vv = Y0 / RES_MASQUE;
    for (let v = 0; v < n; v++) {
      const fy = clamp((Y0 + (v + 0.5) * RES_MASQUE) / pas - 0.5, 0, h - 1.001), y = fy | 0, sy = fy - y;
      const by = ((((vv + v) % nb) + nb) % nb) * nb;
      for (let u = 0; u < n; u++) {
        const part = eau ? eau[v * n + u] : 1;
        if (part <= 0) continue;
        const fx = clamp((X0 + (u + 0.5) * RES_MASQUE) / pas - 0.5, 0, w - 1.001), x = fx | 0, sx = fx - x;
        const i = y * w + x;
        let p = (d[i] * (1 - sx) + d[i + 1] * sx) * (1 - sy) + (d[i + w] * (1 - sx) + d[i + w + 1] * sx) * sy;
        p = clamp(p + bruit[by + (((uu + u) % nb) + nb) % nb] * Math.min(0.75, p * 0.5), 0, FONDS_MAX);   // des bancs, pas des courbes de niveau
        let k = 1;
        while (k < FONDS.length - 1 && FONDS[k][0] < p) k++;
        const a = FONDS[k - 1], b = FONDS[k], t = clamp((p - a[0]) / (b[0] - a[0]), 0, 1);
        const o = (v * n + u) * 4;
        px[o] = a[1] + (b[1] - a[1]) * t; px[o + 1] = a[2] + (b[2] - a[2]) * t; px[o + 2] = a[3] + (b[3] - a[3]) * t;
        px[o + 3] = (a[4] + (b[4] - a[4]) * t) * part * 255;
        etendre(e, u, v);
      }
    }
    return { img, e };
  }

  /**
   * Masques de couverture du carré monde (X0, Y0, cote) : les priorités
   * présentes, croissantes, et pour chacune sauf la première l'opacité de sa
   * nappe texel par texel (une ImageData de RES_MASQUE pixels monde par texel).
   *
   * Le champ « ce terrain, ou un plus prioritaire » vaut 1 au centre de ses
   * cases, 0 au centre des autres, et s'interpole entre : sa ligne de niveau
   * 0,5 passe par le milieu des bords de case et coupe les angles en
   * diagonale — plus d'escalier. Un bruit périodique l'ondule, puis un seuil
   * doux large de FONDU pixels donne l'opacité. Les champs sont emboîtés
   * (l'herbe sombre est aussi « herbe ou plus ») : posée sous les couches du
   * dessus, chaque nappe ne garde que sa part, et à une lisière herbe/terre
   * aucun sable ne transparaît.
   */
  couverturesTroncon(X0, Y0, cote, ressac = false) {
    const map = this.world.map, sol = this.sol;
    const n = cote / RES_MASQUE;
    // Les cases dont les centres encadrent le carré, une couronne de plus ; le
    // bord de la carte se prolonge.
    const tx0 = Math.floor(X0 / TILE) - 3, ty0 = Math.floor(Y0 / TILE) - 3;
    const cols = Math.ceil(cote / TILE) + 7;   // trois couronnes : le rivage regarde MARGE_RIVAGE texels au-delà
    const prio = new Int8Array(cols * cols);
    let vus = 0;
    for (let j = 0; j < cols; j++) {
      const ty = clamp(ty0 + j, 0, map.h - 1);
      for (let i = 0; i < cols; i++) {
        const tx = clamp(tx0 + i, 0, map.w - 1);
        const p = PRIORITE[solEn(sol, map, ty * map.w + tx)];
        prio[j * cols + i] = p;
        vus |= 1 << (p - PRIORITE_MIN);
      }
    }
    const pEau = PRIORITE[TERRAIN.WATER], pHerbe = PRIORITE[TERRAIN.GRASS], pSombre = PRIORITE[TERRAIN.GRASS_DARK];
    // L'herbe sombre se pose sur la claire : au bord d'un autre terrain, la
    // claire est peinte dessous même si ce tronçon n'en a pas (son voisin peut en avoir).
    const bit = (p) => 1 << (p - PRIORITE_MIN);
    if (vus & bit(pSombre) && vus !== bit(pSombre)) vus |= bit(pHerbe);
    const presents = [];
    for (let p = PRIORITE_MIN; p <= PRIORITE_MAX; p++) if (vus & (1 << (p - PRIORITE_MIN))) presents.push(p);
    const masques = [null], etendues = [null];
    if (presents.length === 1) return { presents, masques, etendues, rivage: null, fonds: presents[0] === pEau ? this.calqueFonds(X0, Y0, cote / RES_MASQUE, null) : null };
    // Un ImageData neuf par masque : WebKit a déjà servi des pixels périmés
    // quand le même objet était réécrit puis redessiné d'un tronçon à l'autre.
    const image = () => new ImageData(n, n);
    for (let l = 1; l < presents.length; l++) {
      masques.push(image(l));
      etendues.push({ u0: n, v0: n, u1: -1, v1: -1 });   // rectangle des texels non nuls
    }
    const eau = presents.indexOf(PRIORITE[TERRAIN.WATER]);

    const k = presents.length;
    const M = new Float32Array(k);
    const bruit = this.bruitLisiere, frange = this.bruitFrange, vague = this.bruitVague, nb = BRUIT_N, nv = BRUIT_N * 4;
    const fondu = FONDU / TILE, sombre = presents.indexOf(pSombre), partEau = eau > 0 ? new Float32Array(n * n) : null;
    const adouci = (x) => { const t = clamp(x, 0, 1); return t * t * (3 - 2 * t); };
    const u0 = X0 / RES_MASQUE, v0 = Y0 / RES_MASQUE;   // texels monde, entiers
    for (let v = 0; v < n; v++) {
      const wy = Y0 + (v + 0.5) * RES_MASQUE;
      const fy = wy / TILE - 0.5, jy = Math.floor(fy), sy = fy - jy;
      const r0 = (jy - ty0) * cols, r1 = r0 + cols;
      const by = ((((v0 + v) % nb) + nb) % nb) * nb, vy = ((((v0 + v) % nv) + nv) % nv) * nv;
      for (let u = 0; u < n; u++) {
        const wx = X0 + (u + 0.5) * RES_MASQUE;
        const fx = wx / TILE - 0.5, ix = Math.floor(fx), sx = fx - ix;
        const i0 = ix - tx0;
        const p00 = prio[r0 + i0], p10 = prio[r0 + i0 + 1], p01 = prio[r1 + i0], p11 = prio[r1 + i0 + 1];
        const ib = by + (((u0 + u) % nb) + nb) % nb;
        const large = bruit[ib] * ONDULATION + vague[vy + (((u0 + u) % nv) + nv) % nv] * ANSES;
        const ond = clamp(large, -ECART_MAX, ECART_MAX), effil = clamp(large + frange[ib] * FRANGE, -ECART_MAX, ECART_MAX);
        const champ = (p) => ((p00 >= p) * (1 - sx) + (p10 >= p) * sx) * (1 - sy) + ((p01 >= p) * (1 - sx) + (p11 >= p) * sx) * sy;
        // (Le rivage garde l'ondulation seule : c'est elle que suit masquesRivage.)
        for (let l = 1; l < k; l++) M[l] = l === sombre ? 0 : adouci((champ(presents[l]) + (l === eau ? ond : effil) - 0.5) / fondu + 0.5);
        // De haut en bas : sous les couches du dessus, une nappe ne garde que sa part.
        let dessus = 0;
        const i = v * n + u, o = i * 4 + 3;
        for (let l = k - 1; l >= 1; l--) {
          let a;
          if (l === sombre) {
            // L'herbe sombre est de l'herbe : elle se fond dans la claire sur une
            // case entière, et ne compte que sa part des cases d'herbe.
            const c4 = champ(pEau), herbe = champ(pHerbe) - c4;
            const part = herbe > 0.001 ? (champ(pSombre) - c4) / herbe : 0;
            const bord = adouci((herbe + c4 + effil - 0.5) / fondu + 0.5);
            a = adouci(part + effil * 6 * part * (1 - part)) * bord;   // (zéro là où il n'y en a pas : le tronçon voisin, qui n'en voit pas, doit peindre pareil)
          } else {
            a = dessus >= 1 ? 0 : (M[l] - dessus) / (1 - dessus);
            dessus = M[l];
          }
          if (l === eau) partEau[i] = a;
          a = Math.max(0, a) * 255;
          masques[l].data[o] = a;
          if (a > 0) etendre(etendues[l], u, v);
        }
      }
    }
    if (eau <= 0) return { presents, masques, etendues, rivage: null, fonds: null };
    const rivage = this.masquesRivage(X0, Y0, n, prio, cols, tx0, ty0, image, ressac);
    // Au ras du bord, l'eau est claire : le sable de la plage se voit dessous.
    const nappeEau = masques[eau].data;
    for (let i = 0; i < n * n; i++) if (partEau[i] > 0) nappeEau[i * 4 + 3] = partEau[i] * (EAU_CLAIRE + (1 - EAU_CLAIRE) * lisse(0, PROFOND, rivage.d[i])) * 255;
    return { presents, masques, etendues, rivage, fonds: this.calqueFonds(X0, Y0, n, partEau) };
  }

  /**
   * Les bords de l'eau : trois masques sur la DISTANCE au rivage. Le champ
   * interpolé ne convient pas — il sature à une demi-case du bord, si bien
   * qu'au large l'ondulation seule ferait des taches. On classe donc les
   * texels (eau si le champ ondulé passe 0,5, la même ligne que la couche
   * d'eau), sur une fenêtre élargie de MARGE texels pour voir les rivages
   * voisins, puis une transformée de distance donne, en cases, la distance
   * signée au rivage : négative sur la terre. Les bandes en découlent.
   */
  masquesRivage(X0, Y0, n, prio, cols, tx0, ty0, image, ressac = false) {
    const SABLE_MOUILLE = this.paysage.sableMouille;
    const MARGE = MARGE_RIVAGE, ne = n + 2 * MARGE;
    const bruit = this.bruitLisiere, vague = this.bruitVague, nb = BRUIT_N, nv = BRUIT_N * 4;
    const u0 = X0 / RES_MASQUE - MARGE, v0 = Y0 / RES_MASQUE - MARGE;
    const pEau = PRIORITE[TERRAIN.WATER];
    const dansEau = new Uint8Array(ne * ne), horsEau = new Uint8Array(ne * ne);
    for (let v = 0; v < ne; v++) {
      const wy = (v0 + v + 0.5) * RES_MASQUE;
      const fy = wy / TILE - 0.5, jy = Math.floor(fy), sy = fy - jy;
      const r0 = (jy - ty0) * cols, r1 = r0 + cols;
      const by = ((((v0 + v) % nb) + nb) % nb) * nb, vy = ((((v0 + v) % nv) + nv) % nv) * nv;
      for (let u = 0; u < ne; u++) {
        const wx = (u0 + u + 0.5) * RES_MASQUE;
        const fx = wx / TILE - 0.5, ix = Math.floor(fx), sx = fx - ix;
        const i0 = ix - tx0;
        const c = ((prio[r0 + i0] >= pEau) * (1 - sx) + (prio[r0 + i0 + 1] >= pEau) * sx) * (1 - sy)
          + ((prio[r1 + i0] >= pEau) * (1 - sx) + (prio[r1 + i0 + 1] >= pEau) * sx) * sy;
        const eau = c + clamp(bruit[by + (((u0 + u) % nb) + nb) % nb] * ONDULATION + vague[vy + (((u0 + u) % nv) + nv) % nv] * ANSES, -ECART_MAX, ECART_MAX) >= 0.5;
        dansEau[v * ne + u] = eau ? 1 : 0;
        horsEau[v * ne + u] = eau ? 0 : 1;
      }
    }
    if (!this.distancesRivage || this.distancesRivage[0].length !== ne * ne) this.distancesRivage = [new Float32Array(ne * ne), new Float32Array(ne * ne)];
    const versEau = distances(dansEau, ne, ne, this.distancesRivage[0]);
    const versTerre = distances(horsEau, ne, ne, this.distancesRivage[1]);
    const vide = () => ({ img: image(), e: { u0: n, v0: n, u1: -1, v1: -1 } });
    const rivage = { plage: vide(), ecume: vide(), d: new Float32Array(n * n), vagues: null };
    const rouleaux = ressac ? Array.from({ length: VAGUES }, vide) : null;
    const bande = ([a, b, c, d], x) => lisse(a, b, x) * (1 - lisse(c, d, x));
    const enCases = RES_MASQUE / TILE;
    const frange = this.bruitFrange;
    // La distance signée, lissée sur cinq texels : classés un par un, ils
    // donnaient à l'écume un bord en escalier.
    const signee = (i) => (dansEau[i] ? versTerre[i] - 0.5 : 0.5 - versEau[i]);
    const POIDS = [0.12, 0.24, 0.28, 0.24, 0.12], passe = new Float32Array(ne * ne);
    for (let v = MARGE - 2; v < n + MARGE + 2; v++) for (let u = MARGE; u < n + MARGE; u++) {
      const i = v * ne + u;
      let x = 0;
      for (let k = -2; k <= 2; k++) x += POIDS[k + 2] * signee(i + k);
      passe[i] = x;
    }
    const pose = (calque, o, u, v, [r, g, b], alpha) => {
      if (alpha <= 0.004) return;
      const px = calque.img.data;
      px[o] = r; px[o + 1] = g; px[o + 2] = b; px[o + 3] = alpha * 255;
      etendre(calque.e, u, v);
    };
    for (let v = 0; v < n; v++) {
      const by = ((((v0 + MARGE + v) % nb) + nb) % nb) * nb, vy = ((((v0 + MARGE + v) % nv) + nv) % nv) * nv;
      for (let u = 0; u < n; u++) {
        const i = (v + MARGE) * ne + u + MARGE, o = (v * n + u) * 4;
        const d = (POIDS[0] * (passe[i - 2 * ne] + passe[i + 2 * ne]) + POIDS[1] * (passe[i - ne] + passe[i + ne]) + POIDS[2] * passe[i]) * enCases;
        rivage.d[v * n + u] = d;
        if (d < -1.5 || d > 1.5) continue;
        const ib = by + (((u0 + MARGE + u) % nb) + nb) % nb, lent = vague[vy + (((u0 + MARGE + u) % nv) + nv) % nv];
        // La plage s'élargit et se resserre, et son bord s'effiloche dans l'herbe.
        const a = bande(RIVAGE.plage, d + (d < 0 ? lent * 0.38 + frange[ib] * 0.2 : 0)) * 255;
        if (a > 0) { rivage.plage.img.data[o + 3] = a; etendre(rivage.plage.e, u, v); }
        const strie = clamp((this.bruitEcume[ib] + 0.25) * 1.6, 0, 1);
        // Le sable mouillé jusqu'à l'eau, puis l'écume par-dessus, qui se rompt par endroits.
        const brun = d < 0.12 ? lisse(RIVAGE.mouille[0], RIVAGE.mouille[1], d + lent * 0.1) * (1 - lisse(0, 0.12, d)) * SABLE_MOUILLE[3] : 0;
        const blanc = bande(RIVAGE.ecume, d) * (0.22 + 0.78 * strie) * COULEUR_ECUME[3], somme = blanc + brun * (1 - blanc);
        if (somme > 0.004) pose(rivage.ecume, o, u, v, SABLE_MOUILLE.map((c, j) => c + (COULEUR_ECUME[j] - c) * (blanc / somme)), somme);
        if (!rouleaux || d < 0.02 || d > VAGUES_LARGE + 0.3) continue;
        for (let k = 0; k < VAGUES; k++) {
          const t = (((k / VAGUES + lent * 0.8) % 1) + 1) % 1;            // où en est le rouleau, ici, sur cette image
          const x = (d + frange[ib] * 0.07 - 0.06 - (1 - t) * VAGUES_LARGE) / (0.035 + 0.05 * t);
          const crete = x < 0 ? Math.exp(-x * x * 2.2) : Math.exp(-x * x * 0.45);   // raide devant, une traîne derrière
          pose(rouleaux[k], o, u, v, COULEUR_ECUME, crete * Math.sin(Math.PI * t) ** 0.8 * (0.25 + 0.75 * strie) * 0.72);
        }
      }
    }
    if (rouleaux) rivage.vagues = this.toilesVagues(rouleaux);
    return rivage;
  }

  /**
   * Les images du ressac d'un tronçon, et où en poser les morceaux : des
   * bandes de carreaux de RESSAC_PAS texels qui portent de l'écume. Le reste,
   * presque tout le tronçon, n'est pas dessiné. Le recouvrement non plus :
   * translucide, l'écume y compterait double. null s'il n'y a pas de bord ici.
   */
  toilesVagues(rouleaux) {
    const n = rouleaux[0].img.width, r = RECOUVREMENT / RES_MASQUE, cote = (n - 2 * r) / RESSAC_PAS, bandes = [];
    for (let j = 0; j < cote; j++) {
      let bande = null;
      for (let i = 0; i < cote; i++) {
        const u0 = r + i * RESSAC_PAS, v0 = r + j * RESSAC_PAS;
        let plein = false;
        for (const { img } of rouleaux) {
          for (let v = v0; v < v0 + RESSAC_PAS && !plein; v++) for (let u = u0; u < u0 + RESSAC_PAS; u++) if (img.data[(v * n + u) * 4 + 3] > 3) { plein = true; break; }
          if (plein) break;
        }
        if (!plein) { bande = null; continue; }
        if (bande) bande.w += RESSAC_PAS; else bandes.push(bande = { u: u0, v: v0, w: RESSAC_PAS, h: RESSAC_PAS });
      }
    }
    if (!bandes.length) return null;
    const toiles = rouleaux.map(({ img }) => {
      const c = document.createElement('canvas');
      c.width = c.height = n;
      c.getContext('2d').putImageData(img, 0, 0);
      return c;
    });
    return { toiles, bandes };
  }

  /**
   * L'eau vit : sur chaque tronçon riverain en vue, deux images du ressac se
   * fondent l'une dans l'autre ; et sur l'eau, quelques éclats de soleil
   * s'allument et s'éteignent. Tout suit l'heure du JEU : en pause, rien ne bouge.
   */
  animerEau(view, vus) {
    const ctx = this.ctx, temps = this.world.time;
    const phase = ((temps / VAGUES_PERIODE) % 1) * VAGUES, k = Math.floor(phase), f = phase - k;
    for (const { t, x, y } of vus) {
      if (!t.vagues) continue;
      const { toiles, bandes } = t.vagues, R = RES_MASQUE;
      for (const [image, alpha] of [[toiles[k % VAGUES], 1 - f], [toiles[(k + 1) % VAGUES], f]]) {
        ctx.globalAlpha = alpha;
        for (const { u, v, w, h } of bandes) ctx.drawImage(image, u, v, w, h, x + u * R, y + v * R, w * R, h * R);
      }
    }
    const map = this.world.map, connu = this.fogMasque.connu;
    ctx.fillStyle = '#f2ffff';
    for (let ty = view.y0; ty <= view.y1; ty++) {
      for (let tx = view.x0; tx <= view.x1; tx++) {
        const i = ty * map.w + tx;
        if (map.terrain[i] !== TERRAIN.WATER || !connu[i]) continue;
        const a = hacher(tx, ty, 17, 1), cycle = temps / (2.6 + 2.2 * hacher(tx, ty, 17, 2)) + a, tour = Math.floor(cycle);
        const eclat = Math.sin(Math.PI * (cycle - tour)) ** 6;
        if (eclat < 0.05 || hacher(tx, ty, tour, 3) > 0.42) continue;
        const X = (tx + 0.15 + 0.7 * hacher(tx, ty, tour, 4)) * TILE, Y = (ty + 0.15 + 0.7 * hacher(tx, ty, tour, 5)) * TILE;
        ctx.globalAlpha = eclat * 0.75;
        ctx.beginPath();
        ctx.ellipse(X, Y, 1.4 + 2.2 * eclat, 0.55, 0, 0, Math.PI * 2);
        ctx.ellipse(X + 3.4, Y + 2.1, 0.8 + 1.3 * eclat, 0.45, 0, 0, Math.PI * 2);
        ctx.fill();
      }
    }
    ctx.globalAlpha = 1;
  }

  tamponTroncon(px) {
    if (!this.tampon || this.tampon.width !== px) {
      this.tampon = document.createElement('canvas');
      this.tampon.width = px; this.tampon.height = px;
    }
    return this.tampon;
  }

  /** Le rectangle monde (x, y, w, h) couvert par la nappe, période par période. */
  dessinerNappe(ctx, nappe, x, y, w, h) {
    const periode = nappe.n * nappe.texel;
    for (let py = y; py < y + h;) {
      const hy = Math.min(y + h, (Math.floor(py / periode) + 1) * periode) - py;
      for (let px = x; px < x + w;) {
        const wx = Math.min(x + w, (Math.floor(px / periode) + 1) * periode) - px;
        this.dessinerPlage(ctx, nappe, px, py, wx, hy);
        px += wx;
      }
      py += hy;
    }
  }

  /** Morceau de nappe couvrant le rectangle monde (x, y, w, h), dans une période. */
  dessinerPlage(ctx, nappe, x, y, w, h) {
    const { canvas, n, marge, texel } = nappe;
    const sx = marge + (((x / texel) % n) + n) % n;
    const sy = marge + (((y / texel) % n) + n) % n;
    ctx.drawImage(canvas, sx, sy, w / texel, h / texel, x, y, w, h);
  }

  /** Le sol en tuiles de couleur : le temps que les nappes arrivent. */
  drawTerrainTuiles(view) {
    const ctx = this.ctx;
    const map = this.world.map;
    for (let ty = view.y0; ty <= view.y1; ty++) {
      const row = ty * map.w;
      for (let tx = view.x0; tx <= view.x1; tx++) {
        const i = row + tx;
        if (!this.fogMasque.connu[i]) continue;
        const variants = this.atlas[solEn(this.sol, map, i)];
        const img = variants[map.variant[i] % variants.length];
        ctx.drawImage(img, tx * TILE, ty * TILE);
      }
    }
  }

  /**
   * Les ressources posées à plat : les carcasses, et le dessin au code des
   * arbres, buissons et gisements dont l'atlas manque. Illustrés, ils sont plus
   * hauts que leur case et entrent dans l'ordre du peintre avec les unités et
   * les bâtiments (voir drawEntities).
   */
  drawResources(view) {
    const map = this.world.map;
    const arbres = spriteDe(this.paysage.arbres.atlas), buissons = spriteDe('baies'), or = spriteDe('or');
    for (const res of map.resources.values()) {
      if (res.tx < view.x0 || res.tx > view.x1 || res.ty < view.y0 || res.ty > view.y1) continue;
      if (!this.fogMasque.connu[res.ty * map.w + res.tx]) continue;
      const x = res.tx * TILE, y = res.ty * TILE;
      if (res.gibier) { this.dessinerCarcasse(res); continue; }
      if (res.type === 'gold' && !or) this.drawGold(x, y, res);
      else if (res.type === 'wood' && !arbres) this.drawTree(x, y, res);
      else if (res.type === 'food' && !buissons) this.drawBush(x, y, res);
    }
  }

  /**
   * Le décor cuit dans un tronçon de sol : galets, fleurs, nénuphars, herbe —
   * tout ce qui est assez bas pour vivre sous les unités. Peint une fois par
   * tronçon, puis gardé avec lui : rien à payer à chaque image. Une pièce à
   * cheval sur deux tronçons est peinte dans les deux, aux mêmes coordonnées
   * monde — les recouvrements restent identiques.
   */
  cuireDecor(ctx, X0, Y0, cote) {
    const atlas = this.decorActif ? spriteDe(this.paysage.decor) : null;
    if (!atlas || !atlas.pret) return;
    const map = this.world.map, decor = this.decorCarte();
    const y0 = Math.max(0, Math.floor(Y0 / TILE) - 2), y1 = Math.min(map.h - 1, Math.floor((Y0 + cote) / TILE) + 1);
    for (let ty = y0; ty <= y1; ty++) {
      for (const d of decor.cuits[ty]) {
        if (d.cache) continue;   // sous un bâtiment, ou de l'herbe dans une cour de sable (filtrerDecor)
        if (this.decorAPlat && !this.decorAPlat(d.piece)) continue;   // la vue à 360° ne cuit que ce qui est couché (js/vue360.js)
        const p = d.piece, e = ECHELLE_DECOR * d.echelle;
        if (d.x + (p.w - p.ax) * e < X0 || d.x - p.ax * e > X0 + cote || d.y + (p.h - p.ay) * e < Y0 || d.y - p.ay * e > Y0 + cote) continue;
        this.dessinerPiece(d, atlas, ctx);
      }
    }
  }

  /**
   * Le décor de la carte — rivages et campagne — se déduit de la carte et du
   * sol de base de la partie (decor.js) : dans le désert d'un départ solarien,
   * galets, agaves et touffes sèches au lieu des fleurs des prés. Il est planté
   * une fois par carte et gardé ; ce que les bâtiments en cachent est tenu à
   * jour par suivreSol.
   */
  decorCarte() {
    const map = this.world.map;
    if (this.solCarte !== map) this.suivreSol();   // (qui plante le décor)
    if (!this.decor || this.decor.carte !== map) {
      this.decor = planterDecor(map, solPlein(this.solBase.sol, map), this.paysage.flore);
      this.decor.carte = map;
    }
    return this.decor;
  }

  /**
   * Une pièce du décor, posée par son pied (`ax`, `ay` dans l'atlas). Jamais
   * retournée : son ombre est dans l'image, et tombe toujours à droite.
   */
  dessinerPiece(d, sprite, ctx = this.ctx) {
    const p = d.piece, e = ECHELLE_DECOR * d.echelle;
    ctx.drawImage(sprite.variantes.bleu, p.x, p.y, p.w, p.h, d.x - p.ax * e, d.y - p.ay * e, p.w * e, p.h * e);
  }

  /**
   * Une carcasse : la bête tombe là où elle a été abattue, puis reste couchée sur le flanc. Elle diminue à mesure
   * qu'on la dépèce.
   */
  dessinerCarcasse(res) {
    const { ctx } = this, corps = corpsDe(res, this.world.time + (this.sousPas || 0)), k = resteDe(res), sprite = spriteDe(corps.aspect);
    if (!sprite || !sprite.def.cuit3d) {
      ctx.fillStyle = '#7a4a3a';
      ctx.beginPath();
      ctx.ellipse(corps.x, corps.y, 12 * k, 6.5 * k, 0, 0, Math.PI * 2);
      ctx.fill();
      return;
    }
    const clip = sprite.def.clips.mort, vue = caseDirection(corps.cap, 8), image = positionImage(clip, Math.min(corps.depuis, 60)), { x } = corps, sol = corps.y + 3.6;
    ctx.save();
    if (k < 0.995) { ctx.translate(x, sol); ctx.scale(k, k); ctx.translate(-x, -sol); }
    if (sprite.def.ombre) this.poserOmbre3D(sprite.def.ombre, clip, vue, image, x, sol);
    this.poserImage3D(clip, -1, vue, image, x, sol);
    ctx.restore();
  }

  /**
   * Un arbre, un buisson ou un gisement, posé par son pied (`ancreX`, `ancreY`)
   * dans sa case. Celui qui s'épuise rapetisse un peu : de loin, on voit ce
   * qu'il reste à prendre.
   */
  dessinerVegetation(res, sprite) {
    const { cellW, cellH, ancreX, ancreY, hauteurMonde, cases, cadres } = sprite.def;
    if (res.type === 'wood') { dessinerArbre(this, res, sprite, this.arbreDe(res.ty * this.world.map.w + res.tx)); return; }   // debout ou à terre (js/arbres-dessin.js)
    const ratio = res.max ? res.amount / res.max : 1;
    // Une pointe de variation de taille par case, figée par la variante, et un
    // petit écart au milieu de la case : une forêt n'est pas un verger.
    const jitter = 0.92 + 0.16 * ((res.variant * 37) % 8) / 7;
    const e = (hauteurMonde / cellH) * (0.8 + 0.2 * Math.min(1, ratio)) * jitter;
    const x = (res.tx + 0.5) * TILE + (((res.variant * 53) % 16) / 7.5 - 1) * 2;
    const y = (res.ty + 0.78) * TILE + (((res.variant * 29) % 16) / 7.5 - 1) * 1.2;
    const colonne = res.variant % cases;
    const [cx, cy, cw, ch] = cadres ? cadres[colonne] : [0, 0, cellW, cellH];
    this.ctx.drawImage(sprite.variantes.bleu, colonne * cellW + cx, cy, cw, ch, x + (cx - ancreX) * e, y + (cy - ancreY) * e, cw * e, ch * e);
  }

  /** L'arbre de cette case, dans l'ordre de la planche du climat (js/climats.js). Rien qu'une image : la ressource est la même. */
  arbreDe(i) {
    const { map } = this.world;
    if (!this.essences || this.essences.carte !== map) this.essences = Object.assign(essencesArbres(map, 12), { carte: map });
    // (Un arbre du désert solarien : ni sapin ni saule — caseArbre.)
    return arbreDuClimat(this.paysage.arbres, caseArbre(this.essences[i], this.solBase ? this.solBase.zone[i] : 0, 12));
  }

  drawTree(x, y, res) {
    const ctx = this.ctx;
    const cx = x + TILE / 2, cy = y + TILE / 2;
    const v = res.variant;
    const scale = 0.72 + (v % 5) * 0.06;
    ctx.fillStyle = 'rgba(0,0,0,0.22)';
    ctx.beginPath();
    ctx.ellipse(cx + 2, cy + 9, 10 * scale, 4.5 * scale, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = '#6b4a2a';
    ctx.fillRect(cx - 2, cy - 1, 4, 11);
    const green = ['#2f6b34', '#35773a', '#2a5e2f', '#3c8040'][v % 4];
    ctx.fillStyle = green;
    ctx.beginPath();
    ctx.arc(cx, cy - 6, 10 * scale, 0, Math.PI * 2);
    ctx.arc(cx - 6 * scale, cy - 1, 7 * scale, 0, Math.PI * 2);
    ctx.arc(cx + 6 * scale, cy - 2, 7.5 * scale, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = 'rgba(255,255,255,0.12)';
    ctx.beginPath();
    ctx.arc(cx - 3, cy - 9, 4 * scale, 0, Math.PI * 2);
    ctx.fill();
  }

  drawGold(x, y, res) {
    const ctx = this.ctx;
    const cx = x + TILE / 2, cy = y + TILE / 2;
    ctx.fillStyle = 'rgba(0,0,0,0.22)';
    ctx.beginPath();
    ctx.ellipse(cx + 1, cy + 8, 11, 4.5, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = '#8d8574';
    ctx.beginPath();
    ctx.moveTo(cx - 11, cy + 8);
    ctx.lineTo(cx - 6, cy - 7);
    ctx.lineTo(cx + 3, cy - 9);
    ctx.lineTo(cx + 11, cy + 2);
    ctx.lineTo(cx + 7, cy + 8);
    ctx.closePath();
    ctx.fill();
    ctx.fillStyle = '#a49b88';
    ctx.beginPath();
    ctx.moveTo(cx - 6, cy - 7);
    ctx.lineTo(cx + 3, cy - 9);
    ctx.lineTo(cx + 2, cy - 1);
    ctx.closePath();
    ctx.fill();
    ctx.fillStyle = '#f2c14e';
    const v = res.variant;
    for (let i = 0; i < 4; i++) {
      const ox = ((v + i * 37) % 13) - 6;
      const oy = ((v + i * 53) % 11) - 5;
      ctx.beginPath();
      ctx.arc(cx + ox, cy + oy, 1.9, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  drawBush(x, y, res) {
    const ctx = this.ctx;
    const cx = x + TILE / 2, cy = y + TILE / 2;
    ctx.fillStyle = 'rgba(0,0,0,0.18)';
    ctx.beginPath();
    ctx.ellipse(cx, cy + 7, 9, 4, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = '#3f7a3a';
    ctx.beginPath();
    ctx.arc(cx - 4, cy + 1, 7, 0, Math.PI * 2);
    ctx.arc(cx + 4, cy + 1, 7, 0, Math.PI * 2);
    ctx.arc(cx, cy - 4, 7.5, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = '#d1434a';
    const v = res.variant;
    for (let i = 0; i < 5; i++) {
      const ox = ((v + i * 41) % 15) - 7;
      const oy = ((v + i * 23) % 13) - 7;
      ctx.beginPath();
      ctx.arc(cx + ox, cy + oy, 1.7, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  drawRubble() {
    const ctx = this.ctx;
    for (const fx of this.world.effects) {
      if (fx.kind !== 'rubble') continue;
      const alpha = clamp(fx.life / fx.max, 0, 1);
      ctx.globalAlpha = 0.35 + alpha * 0.4;
      ctx.fillStyle = '#4a423a';
      const s = fx.size * TILE * 0.5;
      for (let i = 0; i < 5; i++) {
        const ox = Math.cos(i * 2.1) * s * 0.55;
        const oy = Math.sin(i * 1.7) * s * 0.4;
        ctx.beginPath();
        ctx.ellipse(fx.x + ox, fx.y + oy, s * 0.28, s * 0.18, i, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.globalAlpha = 1;
    }
  }

  /** La couleur d'une position : celle du camp qui la tient, un gris clair si personne. */
  couleurDePosition(camp) {
    return camp >= 0 ? this.world.players[camp].color : POSITION_NEUTRE;
  }

  /**
   * Prise de positions : au sol, le cercle de prise de chaque position. Sa
   * couleur dit qui la tient ; un arc plus épais, à la couleur du camp qui la
   * prend, se referme à mesure que la prise avance ; le trait est en
   * pointillés tant qu'elle est disputée.
   */
  dessinerCerclesDesPositions() {
    const w = this.world;
    if (!w.positions.length) return;
    const ctx = this.ctx, r = w.mode.positions.rayon * TILE, duree = w.mode.positions.prise * TICKS_PER_SECOND;
    for (const pos of w.positions) {
      const couleur = this.couleurDePosition(pos.camp);
      const disputee = pos.presents[0] > 0 && pos.presents[1] > 0;
      ctx.save();
      ctx.globalAlpha = 0.13;
      ctx.fillStyle = couleur.main;
      ctx.beginPath(); ctx.arc(pos.x, pos.y, r, 0, Math.PI * 2); ctx.fill();
      ctx.globalAlpha = 0.85;
      ctx.strokeStyle = couleur.light;
      ctx.lineWidth = 2;
      if (disputee) ctx.setLineDash([7, 6]);
      ctx.beginPath(); ctx.arc(pos.x, pos.y, r, 0, Math.PI * 2); ctx.stroke();
      ctx.setLineDash([]);
      if (pos.preneur >= 0 && pos.prise > 0) {
        ctx.globalAlpha = 1;
        ctx.strokeStyle = w.players[pos.preneur].color.main;
        ctx.lineWidth = 5;
        ctx.lineCap = 'round';
        ctx.beginPath(); ctx.arc(pos.x, pos.y, r, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * Math.min(1, pos.prise / duree)); ctx.stroke();
      }
      ctx.restore();
    }
  }

  /**
   * Le monument d'une position : son illustration (assets/position.webp, la
   * bannière à la couleur du camp qui la tient, grise si personne) ; tant
   * qu'elle n'est pas chargée, un mât et sa bannière dessinés au code.
   */
  dessinerMonument(pos) {
    const ctx = this.ctx;
    const pied = pos.y + TILE / 2 - 4;
    const images = imagesDePosition();
    const image = images && (pos.camp === 0 ? images.bleu : pos.camp === 1 ? images.rouge : images.neutre);
    if (image) {
      // Le socle de pierre au centre de la case : il est à 43 % de la largeur et 84 % de la hauteur de l'image (la bannière déborde à droite).
      const l = TILE * 2.3, h = l * image.height / image.width;
      ctx.drawImage(image, pos.x - l * 0.43, pos.y - h * 0.84, l, h);
      return;
    }
    ctx.fillStyle = 'rgba(0,0,0,0.28)';
    ctx.beginPath(); ctx.ellipse(pos.x + 2, pied - 1, TILE * 0.62, TILE * 0.2, 0, 0, Math.PI * 2); ctx.fill();
    const couleur = this.couleurDePosition(pos.camp);
    ctx.fillStyle = '#8d8676';
    ctx.fillRect(pos.x - 9, pied - 8, 18, 8);
    ctx.fillStyle = '#5b4a36';
    ctx.fillRect(pos.x - 1.5, pied - 50, 3, 44);
    ctx.fillStyle = couleur.main;
    ctx.beginPath(); ctx.moveTo(pos.x + 1.5, pied - 50); ctx.lineTo(pos.x + 24, pied - 43); ctx.lineTo(pos.x + 1.5, pied - 34); ctx.closePath(); ctx.fill();
    ctx.strokeStyle = 'rgba(0,0,0,0.45)'; ctx.lineWidth = 1; ctx.stroke();
  }

  /** Entités triées par ordonnée : illusion de profondeur. */
  drawEntities() {
    const view = this.visibleTileRange();
    const list = [];
    for (const e of this.world.entities) {
      if (e.dead || e.garrisonedIn) continue;   // à l'abri : invisible sur la carte
      const pad = e.kind === 'building' ? e.size * TILE : TILE * (e.def.naval ? 5 : 2);
      if (e.x < view.left - pad || e.x > view.right + pad
          || e.y < view.top - pad || e.y > view.bottom + pad) continue;
      if (e.playerIndex !== this.world.humanIndex && !this.isEntityVisible(e)) continue;
      if (e.type === 'tower') tourEnLigne(this.world, e);
      if (e.passerelle) list.push({ kind: 'passerelle', navire: e, y: rangDeLaPasserelle(e) });
      if (e.def.portail) { rangerPortail(list, e, this.voisinDuRempart(e)); continue; }   // en biais, il se range en trois fois (js/remparts-dessin.js)
      list.push(e);
    }
    // Arbres et buissons illustrés : plus hauts que leur case, ils se classent
    // avec le reste — une unité qui passe derrière un arbre passe derrière.
    const arbres = spriteDe(this.paysage.arbres.atlas), buissons = spriteDe('baies'), or = spriteDe('or');
    if (arbres || buissons || or) {
      // (Les cases « connues » : une de plus que l'exploré, sous le bord fondu
      // du brouillard — voir creerMasqueBrouillard.)
      const map = this.world.map;
      const connu = this.fogMasque.connu;
      for (const res of map.resources.values()) {
        if (res.tx < view.x0 - 1 || res.tx > view.x1 + 1 || res.ty < view.y0 - 2 || res.ty > view.y1 + 1) continue;
        if (!connu[res.ty * map.w + res.tx] || res.gibier) continue;
        const sprite = res.type === 'wood' ? arbres : res.type === 'food' ? buissons : res.type === 'gold' ? or : null;
        if (sprite) list.push({ kind: 'vegetation', res, sprite, ty: res.ty });
      }
      // Les souches : au ras du sol, sous tout le monde — et sous ce qu'on a bâti dessus.
      for (const [i, res] of map.souches) {
        if (res.tx < view.x0 - 1 || res.tx > view.x1 + 1 || res.ty < view.y0 - 1 || res.ty > view.y1 + 1) continue;
        if (connu[i] && !(map.blocked[i] & BLOCK.BUILDING)) list.push({ kind: 'souche', res });
      }
    }
    // Le décor debout (rochers, touffes, roseaux, buissons) : classé au pied
    // de chaque pièce, comme un arbre — une unité qui passe derrière un rocher
    // passe derrière. Un roseau de deux cases de haut oblige à regarder
    // quelques lignes sous le bord bas de l'écran.
    const atlas = this.decorActif ? spriteDe(this.paysage.decor) : null;
    if (atlas && atlas.pret) {
      const map = this.world.map, connu = this.fogMasque.connu;
      const decor = this.decorCarte();
      // Rien sur un bâtiment, une ferme, un chantier ni leur parvis, et la
      // place du départ reste nette : le drapeau `cache` de chaque pièce est
      // tenu par suivreSol (filtrerDecor), pas recalculé ici.
      for (let ty = Math.max(0, view.y0 - 1); ty <= Math.min(map.h - 1, view.y1 + 3); ty++) {
        for (const d of decor.debout[ty]) {
          if (d.cache || d.tx < view.x0 - 3 || d.tx > view.x1 + 3) continue;
          if (!connu[d.ty * map.w + d.tx]) continue;
          list.push({ kind: 'decor', d, sprite: atlas });
        }
      }
    }
    // Ordre du peintre. Un bâtiment dont les hauteurs ne sont pas (encore) connues est classé à son bord NORD, pas à son
    // centre : son illustration déborde de l'emprise, et une unité qui longe
    // le mur doit passer devant, jamais dessous. Ce qui est derrière (plus au
    // nord) reste caché par les toits — c'est l'effet voulu.
    // Un arbre se classe au pied de sa case, un peu avant une unité qui s'y
    // tiendrait devant : celle-ci est dessinée par-dessus le tronc.
    // Prise de positions : le monument de chaque position, classé au pied de sa case comme un arbre.
    for (const pos of this.world.positions) {
      if (pos.x < view.left - TILE * 3 || pos.x > view.right + TILE * 3 || pos.y < view.top - TILE * 2 || pos.y > view.bottom + TILE * 5) continue;
      list.push({ kind: 'position', pos, y: pos.y + 12 });
    }
    // L'étendard du joueur : planté au sol à l'angle de chacun de ses bâtiments principaux, classé à son pied.
    if (this.etendard) {
      for (const b of this.world.buildings) {
        if (b.dead || !b.complete || b.type !== 'towncenter' || b.playerIndex !== this.world.humanIndex) continue;
        const p = this.piedDeLEtendard(b);
        if (p.x < view.left - TILE * 2 || p.x > view.right + TILE * 2 || p.y < view.top - TILE || p.y > view.bottom + TILE * 3) continue;
        list.push({ kind: 'etendard', x: p.x, y: p.y });
      }
    }
    this.preparer3d(list);
    this.auDessus = []; this.marquesDesBatis = [];
    const rang = (e) => (e.kind === 'building' ? (e.def.rempart || e.enLigne ? rangDuRempart(e) : e.ty * TILE + 8) : e.kind === 'vegetation' ? (e.ty + 1) * TILE - 6 + rangDeLArbre(e.res) : e.kind === 'souche' ? e.res.ty * TILE : e.kind === 'decor' ? e.d.y - 1 : e.passage && e.passage.k > 0 ? rangSurLaPlanche(e) : e.y);
    list.sort((a, b) => rang(a) - rang(b));
    // Les bâtiments dont on connaît les hauteurs, d'abord ; tout le reste vient ensuite, et chacun repasse
    // derrière ce qui est plus près de nous que lui, au pixel près (js/devant.js).
    const devant = this.devant || (this.devant = new Devant());
    devant.vider();
    let reste = 0;
    for (const e of list) if (!(e.kind === 'building' && this.peindreEnPremier(e))) list[reste++] = e;
    list.length = reste;
    for (let i = 0; i < list.length; i++) {
      const e = list[i];
      if (e.kind === 'building') this.drawBuilding(e);
      else if (e.kind === 'porte') { const haut = dessinerPortail(this, e.b, e.part, e); if (!e.part) this.decorerRempart(e.b, haut); }
      else if (e.kind === 'vegetation') this.dessinerVegetation(e.res, e.sprite);
      else if (e.kind === 'souche') dessinerSouche(this, e.res);
      else if (e.kind === 'decor') this.dessinerPiece(e.d, e.sprite);
      else if (e.kind === 'position') this.dessinerMonument(e.pos);
      else if (e.kind === 'etendard') this.dessinerEtendard(e.x, e.y);
      else if (e.kind === 'passerelle') dessinerPasserelle(this.ctx, e.navire);
      else {
        // Ce qui est au sol d'abord, pour toute une suite de troupes : leurs
        // ombres, puis leurs anneaux de camp. Dans une mêlée, ni ombre ni
        // anneau ne passe sur les jambes de la voisine. Ils restent à leur
        // place dans l'ordre du peintre : posés sur le parvis d'un bâtiment
        // déjà dessiné, cachés par l'arbre qui vient après.
        if (i === 0 || list[i - 1].kind !== 'unit') {
          let fin = i;
          while (fin < list.length && list[fin].kind === 'unit') this.dessinerOmbre(list[fin++]);
          // (Une troupe dessinée au code n'a pas d'anneau : son corps est de la couleur du camp.)
          for (let j = i; j < fin; j++) if (spriteDe(list[j].type, list[j].player.civ)) this.dessinerSocle(list[j]);
        }
        this.drawUnit(e);
      }
      this.passerDerriere(e, rang(e));
    }
    this.finirRemparts();
    for (const m of this.marquesDesBatis) this.marquerBatiment(...m);
    this.marquesDesBatis = null;
  }

  /** Où l'étendard du joueur se plante : au sol, à l'angle sud-est de son bâtiment principal — jamais sur un toit. */
  piedDeLEtendard(b) {
    const demi = (b.size * TILE) / 2;
    return { x: b.x + demi + 8, y: b.y + demi - 4 };
  }

  /**
   * L'étendard du joueur (la bannière de son blason : `this.etendard`, `{ fond, trait, motif }`), planté au sol :
   * une hampe de bois, et une toile à deux pointes qui ondule, avec ses plis et son galon doré. `phase` (0 à 1) :
   * où en est le vent. Le motif est celui des menus (js/blason.js), simplifié : il se lit à vingt pixels.
   */
  dessinerEtendard(x, pied, phase = ((this.horloge || 0) * 0.42) % 1, ombre = true) {
    const e = this.etendard;
    if (!e) return;
    const ctx = this.ctx, L = 25, H = 16, LES = 10, haut = pied - 46, gauche = x + 1, vent = phase * 2 * Math.PI;
    // Le vent court le long de la toile, de plus en plus ample : `onde` la soulève, `pli` dit si ce lé fait face au soleil.
    const onde = (t) => Math.sin(vent - t * 5.4) * 1.9 * t + t * t * 1.6, pli = (t) => Math.cos(vent - t * 5.4 + 0.5) * (0.35 + 0.65 * t);
    if (ombre) {   // couchée vers la droite, comme toutes celles du jeu : la hampe, puis la toile
      ctx.fillStyle = 'rgba(28,16,8,0.3)'; ctx.beginPath();
      for (const [i, [dx, dy]] of [[-1, 0], [1, -1.2], [27, 5.6], [44, 5 + onde(1)], [39, 8.6], [47, 10.4 + onde(1)], [32, 9.6], [28, 7.4]].entries()) (i ? ctx.lineTo(x + dx, pied - 1 + dy * 0.8) : ctx.moveTo(x + dx, pied - 1 + dy));
      ctx.closePath(); ctx.fill();
    }
    // La hampe : ronde, éclairée de gauche.
    for (const [dx, l, bois] of [[-1.5, 3, '#4b3019'], [-1.2, 1.7, '#8d6437'], [-0.9, 0.7, '#c99c62']]) { ctx.fillStyle = bois; ctx.fillRect(x + dx, haut - 1, l, 47); }
    const toile = () => {
      ctx.beginPath(); ctx.moveTo(gauche, haut);
      for (let i = 1; i <= LES; i++) ctx.lineTo(gauche + (L * i) / LES, haut + onde(i / LES));
      ctx.lineTo(gauche + L - 6, haut + H / 2 + onde(0.76));
      for (let i = LES; i >= 0; i--) ctx.lineTo(gauche + (L * i) / LES, haut + H + onde(i / LES) * 0.9);
      ctx.closePath();
    };
    ctx.save();
    toile(); ctx.clip();
    ctx.fillStyle = e.fond; ctx.fillRect(gauche, haut - 4, L, H + 9);
    ctx.fillStyle = e.trait; ctx.strokeStyle = e.trait; ctx.lineWidth = 2;
    const point = (dx, dy, r) => { ctx.beginPath(); ctx.arc(gauche + dx, haut + dy, r, 0, Math.PI * 2); ctx.fill(); };
    ctx.save(); ctx.translate(0, onde(0.55));
    if (e.motif === 'bandes') {
      for (let k = -2; k < 4; k++) { ctx.beginPath(); ctx.moveTo(gauche + k * 9, haut + H); ctx.lineTo(gauche + k * 9 + 4.5, haut + H); ctx.lineTo(gauche + k * 9 + 4.5 + H, haut); ctx.lineTo(gauche + k * 9 + H, haut); ctx.closePath(); ctx.fill(); }
    } else if (e.motif === 'pois') {
      for (let l = 0; l < 3; l++) for (let dx = l % 2 ? 7 : 3; dx < L; dx += 8) point(dx, 3 + l * 5.5, 1.7);
    } else if (e.motif === 'vagues') {
      for (let l = 0; l < 2; l++) { ctx.beginPath(); ctx.moveTo(gauche - 2, haut + 5 + l * 7); for (let dx = -2; dx < L; dx += 8) ctx.quadraticCurveTo(gauche + dx + 2, haut + 1 + l * 7, gauche + dx + 4, haut + 5 + l * 7), ctx.quadraticCurveTo(gauche + dx + 6, haut + 9 + l * 7, gauche + dx + 8, haut + 5 + l * 7); ctx.stroke(); }
    } else if (e.motif === 'rayons') {
      for (let i = 0; i < 8; i++) { const a = (i / 8) * 2 * Math.PI, b = ((i + 0.5) / 8) * 2 * Math.PI; ctx.beginPath(); ctx.moveTo(gauche + L / 2, haut + H / 2); ctx.lineTo(gauche + L / 2 + 40 * Math.cos(a), haut + H / 2 + 40 * Math.sin(a)); ctx.lineTo(gauche + L / 2 + 40 * Math.cos(b), haut + H / 2 + 40 * Math.sin(b)); ctx.closePath(); ctx.fill(); }
    } else if (e.motif === 'chevrons') {
      ctx.lineWidth = 2.6;
      for (let dx = -2; dx < L + 6; dx += 9) { ctx.beginPath(); ctx.moveTo(gauche + dx, haut - 1); ctx.lineTo(gauche + dx + 6, haut + H / 2); ctx.lineTo(gauche + dx, haut + H + 1); ctx.stroke(); }
    } else if (e.motif === 'damier') {
      for (let l = 0; l < 4; l++) for (let c = l % 2; c < 7; c += 2) ctx.fillRect(gauche + c * 4.25, haut + l * 4.25, 4.25, 4.25);
    } else if (e.motif === 'ecailles') {
      ctx.lineWidth = 1.6;
      for (let l = 0; l < 4; l++) for (let dx = l % 2 ? -4 : 0; dx < L; dx += 8) { ctx.beginPath(); ctx.arc(gauche + dx + 4, haut + l * 5 - 1, 4, 0, Math.PI); ctx.stroke(); }
    } else if (e.motif === 'etoiles') {
      for (const [dx, dy, r] of [[5, 5, 2.6], [14, 11, 3.2], [20, 4, 2.2]]) { ctx.beginPath(); for (let i = 0; i < 8; i++) { const a = (i / 8) * 2 * Math.PI - Math.PI / 2, rayon = i % 2 ? r * 0.42 : r; ctx.lineTo(gauche + dx + rayon * Math.cos(a), haut + dy + rayon * Math.sin(a)); } ctx.closePath(); ctx.fill(); }
    }
    ctx.restore();
    // Les plis : la lumière du soir d'un côté, l'ombre de l'autre ; et la toile s'assombrit contre la hampe.
    for (let i = 0; i < 2 * LES; i++) {
      const t = (i + 0.5) / (2 * LES), a = pli(t);
      ctx.fillStyle = a > 0 ? `rgba(255,238,196,${(a * 0.34).toFixed(3)})` : `rgba(24,10,4,${(-a * 0.46).toFixed(3)})`;
      ctx.fillRect(gauche + (L * i) / (2 * LES), haut - 4, L / (2 * LES) + 0.05, H + 9);
    }
    ctx.fillStyle = 'rgba(24,10,4,0.22)'; ctx.fillRect(gauche, haut - 4, 1.6, H + 9);
    ctx.lineJoin = 'round';
    toile(); ctx.strokeStyle = '#c9983a'; ctx.lineWidth = 2.6; ctx.stroke();   // le galon : la moitié du trait tombe hors de la découpe
    ctx.restore();
    toile(); ctx.strokeStyle = 'rgba(40,22,8,0.62)'; ctx.lineWidth = 0.6; ctx.lineJoin = 'round'; ctx.stroke(); ctx.lineJoin = 'miter';
    // Le pommeau de la hampe : une boule d'or.
    for (const [dx, dy, r, or] of [[0, 0, 2.5, '#7a5216'], [-0.2, -0.2, 2, '#d9a441'], [-0.7, -0.8, 0.8, '#fff0c0']]) { ctx.fillStyle = or; ctx.beginPath(); ctx.arc(x + dx, haut - 2.6 + dy, r, 0, Math.PI * 2); ctx.fill(); }
  }

  /**
   * Un monstre-chef (js/scenarios.js) se dessine plus grand que la troupe dont il a le corps : la même image,
   * agrandie depuis ses pieds — ombre, anneau de camp et barre de vie compris. Son ombre, son anneau et son corps
   * passent par ici — `dessin` est le nom du dessin à refaire en grand : 'dessinerOmbre', 'dessinerSocle',
   * 'drawUnit'. Rend vrai quand le dessin est fait.
   */
  enGrand(u, dessin) {
    if (u.passage && u.passage.k > 0 && !this.enHauteur) {
      // Sur une passerelle : la troupe, son ombre et son anneau montent avec la planche (js/passerelle.js).
      const ecart = porteeParLaPlanche(u), { ctx } = this;
      if (!ecart) return false;
      this.enHauteur = true;
      ctx.save();
      ctx.translate(ecart.dx, ecart.dy);
      try { this[dessin](u); } finally { ctx.restore(); this.enHauteur = false; }
      return true;
    }
    if (!u.chef || this.dessineEnGrand) return false;
    const ctx = this.ctx, pied = u.y + u.radius * 0.45;
    this.dessineEnGrand = true;
    ctx.save();
    ctx.translate(u.x, pied);
    ctx.scale(TAILLE_DU_CHEF, TAILLE_DU_CHEF);
    ctx.translate(-u.x, -pied);
    try { this[dessin](u); } finally { ctx.restore(); this.dessineEnGrand = false; }
    return true;
  }

  /**
   * Style « 3D en direct » : les unités au modèle 3D sont toutes rendues d'un
   * coup, avant l'ordre du peintre — chacune dans sa case d'un canevas WebGL
   * hors écran —, puis chacune y reprend sa case au moment d'être dessinée.
   * Leur état d'animation est calculé ici une fois pour l'image (il avance
   * la foulée) et gardé pour drawUnit.
   */
  preparer3d(list) {
    if (!rendu3dDirect()) {
      if (this.rendu3d) { this.rendu3d.liberer(); this.rendu3d = null; }
      return;
    }
    const unites = [];
    let def = null;
    for (const e of list) {
      if (e.kind !== 'unit') continue;
      const sprite = spriteDe(e.aspect || e.type, e.player.civ);
      if (!sprite || !sprite.def.modele3d) continue;
      def = sprite.def;
      unites.push(e);
    }
    if (!def) return;
    if (!this.rendu3d) this.rendu3d = new Rendu3D(def);
    if (!this.rendu3d.pret) return;   // en attendant : l'atlas précalculé du même modèle
    const anims = unites.map((u) => {
      const anim = this.unitAnim(u);
      u._anim3d = { image: this.frame, anim };
      return anim;
    });
    const taille = Math.max(32, Math.min(256, Math.round((def.hauteurMonde * this.camera.zoom * this.dpr) / 8) * 8));
    this.rendu3d.preparer(unites, anims, taille, this.horloge);
  }

  isEntityVisible(e) {
    const map = this.world.map;
    if (e.kind === 'building') {
      for (let y = e.ty; y < e.ty + e.size; y++) {
        for (let x = e.tx; x < e.tx + e.size; x++) {
          if (map.inBounds(x, y) && this.world.fog.visible[y * map.w + x]) return true;
        }
      }
      return false;
    }
    return this.world.isVisible(e.x, e.y);
  }

  /** Qui prolonge ce morceau de rempart : la pièce de son camp sur une case voisine, ou rien. */
  voisinDuRempart(b) {
    const { remparts } = this.world, equipe = remparts.equipeDe(b.playerIndex);
    return (x, y) => remparts.tenant(x, y, equipe);
  }

  /** Ce que porte un morceau de rempart : sa vie s'il est entamé, l'avancement s'il se bâtit, le cadenas d'un portail fermé à clé, sa sélection. */
  decorerRempart(b, haut) { this.auDessus.push([b, haut]); }   // (posé tout à la fin : un mur nord-sud cacherait la barre de son voisin)

  finirRemparts() { for (const [b, haut] of this.auDessus) this.marquerRempart(b, haut); this.auDessus.length = 0; }

  pastilleCadenas(x, y) {
    this.ctx.fillStyle = 'rgba(12,18,26,0.8)';
    this.ctx.beginPath(); this.ctx.arc(x, y, 9, 0, Math.PI * 2); this.ctx.fill();
    this.dessinerIcone('cadenas', x, y, 12, '#ffd166');
  }

  marquerRempart(b, haut) {
    const x = b.tx * TILE, y = b.ty * TILE;
    if (!b.complete) { if (b.fonde) this.jaugeDeChantier(b, x + 4, y + TILE + 2, TILE - 8, b.player.color); }
    else if (b.hp < b.maxHp) this.drawHealthBar(b.x, haut - 6, TILE * 0.8, b.hp / b.maxHp);
    if (b.verrouille && this.camera.zoom > 0.4 && b.playerIndex === this.world.humanIndex) {
      this.pastilleCadenas(b.x, haut - 4);
    }
    if (b.selected) this.drawBuildingSelection(b, TILE, x, y);
  }

  /** Un bâtiment dont on a la carte des hauteurs se peint avant tout le monde. Rend faux s'il doit garder son rang. */
  peindreEnPremier(b) {
    if (b.def.rempart || (b.enLigne && b.complete)) return false;
    const dessin = dessinBatiment(b);
    if (!dessin || (!b.complete && !dessin.chantier)) return false;   // (il sort de terre peu à peu : pas de carte pour ça)
    const carte = carteDe(b, dessin);
    if (!carte) return false;
    this.drawBuilding(b);
    const { def } = dessin.sprite, cadre = cadreBatiment(def, b);
    this.devant.ajouter(carte, imagePourJoueur(dessin.sprite, this.world.bordDe(b.playerIndex)), dessin.u, def, this.calerX(cadre.x), this.calerY(cadre.y), cadre.l);
    return true;
  }

  /** À la dernière image, cette troupe était-elle derrière un bâtiment, sous le point p comme en son milieu ? */
  estCachee(u, p) {
    const { devant } = this, pied = u.y + u.radius * 0.45;
    return !!devant && devant.cache(p.x, p.y, pied) && devant.cache(u.x, pied - u.radius * 1.4, pied);
  }

  /** Ce qui vient d'être peint passe derrière les morceaux de bâtiment plus proches de nous que son pied. */
  passerDerriere(e, rang) {
    const { devant } = this;
    if (!devant.batis.length) return;
    if (e.kind === 'unit') {
      const k = e.chef ? TAILLE_DU_CHEF : 1, r = e.radius, gros = e.def.class === 'monster' || e.def.class === 'siege';
      const l = e.def.naval ? e.def.longueur * 0.75 : (r * (gros ? 4.6 : 3.4) + 12) * k, h = e.def.naval ? e.def.longueur : (r * (gros ? 6.5 : 5.5) + 16) * k, pied = e.y + r * 0.45;
      devant.repasser(this.ctx, e.x - l, pied - h, e.x + l, pied + r * k + 6, pied);
    } else if (e.kind === 'vegetation' || e.kind === 'souche') {
      const x = (e.res.tx + 0.5) * TILE, y = (e.res.ty + 0.8) * TILE, bois = e.res.type === 'wood', aTerre = bois && (e.kind === 'souche' || e.res.chute !== undefined);
      if (aTerre) devant.repasser(this.ctx, x - 100, y - 74, x + 100, y + 80, Math.max(y, rang + 6));
      else devant.repasser(this.ctx, x - (bois ? 66 : 30), y - (bois ? 128 : 40), x + (bois ? 96 : 34), y + (bois ? 22 : 14), y);
    } else if (e.kind === 'decor') {
      const p = e.d.piece, k = ECHELLE_DECOR * e.d.echelle, x = e.d.x - p.ax * k, y = e.d.y - p.ay * k;
      devant.repasser(this.ctx, x, y, x + p.w * k, y + p.h * k, e.d.y);
    } else if (e.kind === 'position') devant.repasser(this.ctx, e.pos.x - TILE * 1.2, e.pos.y - TILE * 4, e.pos.x + TILE * 1.6, e.pos.y + TILE, e.pos.y + 8);
    else if (e.kind === 'etendard') devant.repasser(this.ctx, e.x - TILE * 1.6, e.y - TILE * 4, e.x + TILE * 1.6, e.y + 8, e.y);
    else if (e.kind === 'passerelle') {
      const { hx, hy, px, py } = e.navire.passerelle;
      devant.repasser(this.ctx, Math.min(hx, px) - 12, Math.min(hy, py) - 34, Math.max(hx, px) + 16, Math.max(hy, py) + 26, Math.max(hy, py));
    } else {   // un mur, une tour de la ligne, un morceau de portail
      const b = e.b || e, x = e.x ?? b.x;
      if (b.def.rempart || b.enLigne) devant.repasser(this.ctx, x - TILE * 1.6, rang - (b.type === 'tower' ? 116 : 84), x + TILE * 1.8, rang + TILE * 0.7, rang);
    }
  }

  drawBuilding(b) {
    if (b.def.rempart) { this.decorerRempart(b, dessinerMur(this, b, this.voisinDuRempart(b))); return; }
    const ctx = this.ctx;
    const skin = BUILDING_SKINS[b.type] || BUILDING_SKINS.house;
    const color = b.player.color;
    const w = b.size * TILE;
    const x = b.tx * TILE, y = b.ty * TILE;
    const height = b.size === 3 ? 26 : 18;

    const dessin = dessinBatiment(b);
    if (dessin) {
      const haut = (b.enLigne && b.complete && dessinerTourEnLigne(this, b)) || this.dessinerBatimentSprite(b, dessin);
      this.decorerBatiment(b, w, x, y, color, haut);
      return;
    }

    ctx.fillStyle = 'rgba(0,0,0,0.25)';
    ctx.beginPath();
    ctx.ellipse(b.x + 3, y + w - 4, w * 0.48, w * 0.2, 0, 0, Math.PI * 2);
    ctx.fill();

    const alpha = b.complete ? 1 : 0.55;
    ctx.globalAlpha = alpha;

    if (b.type === 'farm') {
      // Champ labouré : sillons + clôture.
      ctx.fillStyle = '#8a6a3c';
      ctx.fillRect(x + 1, y + 1, w - 2, w - 2);
      ctx.strokeStyle = '#a5854a';
      ctx.lineWidth = 2;
      const ratio = b.foodLeft / (b.def.farmFood || 1);
      ctx.beginPath();
      for (let i = 1; i < 5; i++) {
        ctx.moveTo(x + 3, y + (w / 5) * i);
        ctx.lineTo(x + w - 3, y + (w / 5) * i);
      }
      ctx.stroke();
      ctx.fillStyle = '#c9a441';
      ctx.fillRect(x + 2, y + w - 3 - (w - 6) * ratio, 3, (w - 6) * ratio);
      ctx.strokeStyle = color.dark;
      ctx.lineWidth = 1.5;
      ctx.strokeRect(x + 1, y + 1, w - 2, w - 2);
      ctx.globalAlpha = 1;
      if (b.selected) this.drawBuildingSelection(b, w, x, y);
      return;
    }

    // Corps
    ctx.fillStyle = skin.wall;
    this.roundRect(x + 3, y + height * 0.35, w - 6, w - height * 0.35 - 3, 4);
    ctx.fill();
    ctx.fillStyle = 'rgba(0,0,0,0.12)';
    ctx.fillRect(x + 3, y + w - 8, w - 6, 5);

    // Toit
    ctx.fillStyle = skin.roof;
    ctx.beginPath();
    ctx.moveTo(x + 1, y + height * 0.55);
    ctx.lineTo(b.x, y - 2);
    ctx.lineTo(x + w - 1, y + height * 0.55);
    ctx.closePath();
    ctx.fill();
    ctx.fillStyle = 'rgba(255,255,255,0.12)';
    ctx.beginPath();
    ctx.moveTo(x + 1, y + height * 0.55);
    ctx.lineTo(b.x, y - 2);
    ctx.lineTo(b.x, y + height * 0.55);
    ctx.closePath();
    ctx.fill();

    // Bandeau aux couleurs du joueur
    ctx.fillStyle = color.main;
    ctx.fillRect(x + 3, y + height * 0.55, w - 6, 4);

    if (b.type === 'tower') {
      ctx.fillStyle = skin.wall;
      ctx.fillRect(b.x - 7, y - 12, 14, 20);
      ctx.fillStyle = color.main;
      ctx.fillRect(b.x - 7, y - 14, 14, 4);
    }

    // Pictogramme
    if (this.camera.zoom > 0.45) {
      ctx.globalAlpha = alpha * 0.92;
      this.dessinerIcone(b.def.icon, b.x, b.y + 2, w * 0.46, 'rgba(28,36,48,0.85)');
    }
    ctx.globalAlpha = 1;
    this.decorerBatiment(b, w, x, y, color);
  }

  /**
   * Bâtiment illustré : l'image, dessinée sur `largeurMonde` pixels, est posée
   * sur l'emprise (cadreBatiment) et monte au-dessus ; le tri du peintre fait le
   * reste. En travaux, c'est le chantier de sa taille qu'on voit, ou le champ
   * qui pousse ; sans cette image, le bâtiment se révèle de bas en haut.
   */
  dessinerBatimentSprite(b, { sprite, u, chantier }) {
    const ctx = this.ctx;
    const { cellW, cellH } = sprite.def;
    const source = imagePourJoueur(sprite, this.world.bordDe(b.playerIndex));
    const cadre = cadreBatiment(sprite.def, b);
    const dw = cadre.l, dh = cadre.h;
    const dx = this.calerX(cadre.x), dy = this.calerY(cadre.y);
    if (!b.complete && !chantier) {
      const part = Math.max(0.12, b.progressRatio);
      ctx.save();
      ctx.beginPath();
      ctx.rect(dx, dy + dh * (1 - part), dw, dh * part);
      ctx.clip();
      ctx.globalAlpha = 0.85;
      ctx.drawImage(source, 0, 0, cellW, cellH, dx, dy, dw, dh);
      ctx.restore();
      ctx.globalAlpha = 1;
      return dy + dh * (1 - part);
    }
    ctx.drawImage(source, u, 0, cellW, cellH, dx, dy, dw, dh);
    return dy;   // le haut de l'image : la barre de vie se pose au-dessus des toits
  }

  /**
   * Ce que tout bâtiment porte, illustré ou non : chantier, vie, garnison,
   * sélection. `haut` est le sommet dessiné — celui de l'emprise pour un
   * bâtiment tracé au code, celui des toits pour une illustration.
   */
  decorerBatiment(b, w, x, y, color, haut = y) {
    const ctx = this.ctx;
    if (!b.complete) {
      // Échafaudage + barre de progression
      ctx.strokeStyle = 'rgba(255,255,255,0.45)';
      ctx.lineWidth = 1.5;
      ctx.setLineDash([4, 3]);
      ctx.strokeRect(x + 2, y + 2, w - 4, w - 4);
      ctx.setLineDash([]);
    }
    if (b.selected) this.drawBuildingSelection(b, w, x, y);
    // (Sa jauge, sa barre de vie et son fanion se posent à la fin : ce qui repasse devant une troupe les couperait.)
    if (this.marquesDesBatis) this.marquesDesBatis.push([b, w, x, y, color, haut]); else this.marquerBatiment(b, w, x, y, color, haut);
  }

  marquerBatiment(b, w, x, y, color, haut) {
    const ctx = this.ctx;
    if (!b.complete) {
      this.jaugeDeChantier(b, x + 4, y + w + 2, w - 8, color);
    } else if (b.hp < b.maxHp) {
      this.drawHealthBar(b.x, haut - 6, w * 0.8, b.hp / b.maxHp);
      if (b.hp / b.maxHp < 0.4) {
        ctx.fillStyle = 'rgba(30,30,30,0.35)';
        ctx.beginPath();
        ctx.arc(b.x + Math.sin(this.frame / 22) * 4, haut - 12, 6, 0, Math.PI * 2);
        ctx.fill();
      }
    }

    // Garnison : un fanion indique combien d'unités sont à l'abri.
    if (b.garrison && b.garrison.length > 0 && this.camera.zoom > 0.4) this.pastilleNombre(b.garrison.length, x + w - 9, y + 8, color, 0.85);
  }

  /** L'avancement d'un chantier : la barre et, au bout, le nombre d'ouvriers — sans lui, on ne voit pas qu'on peut en mettre plusieurs. */
  jaugeDeChantier(b, x, y, large, color) {
    const ctx = this.ctx;
    ctx.fillStyle = 'rgba(0,0,0,0.55)';
    ctx.fillRect(x, y, large, 4);
    ctx.fillStyle = '#7ad17a';
    ctx.fillRect(x, y, large * b.progressRatio, 4);
    const ouvriers = b.assignedBuilders || b.builderCount;
    if (ouvriers > 0 && this.camera.zoom > 0.45) this.pastilleNombre(ouvriers, x + large - 2, y + 2, color, 0.8);
  }

  /** Un nombre dans une pastille sombre cerclée à la couleur du camp. */
  pastilleNombre(n, x, y, color, opacite) {
    const ctx = this.ctx;
    ctx.fillStyle = `rgba(12,18,26,${opacite})`;
    ctx.beginPath();
    ctx.arc(x, y, 8, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = color.light;
    ctx.lineWidth = 1.5;
    ctx.stroke();
    ctx.fillStyle = '#ffffff';
    ctx.font = 'bold 9px system-ui, sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(String(n), x, y);
  }

  drawBuildingSelection(b, w, x, y) {
    const ctx = this.ctx;
    ctx.strokeStyle = b.playerIndex === this.world.humanIndex ? '#ffffff' : this.world.allies(b.playerIndex, this.world.humanIndex) ? '#9fe8dd' : '#ff8080';
    ctx.lineWidth = 2;
    ctx.setLineDash([6, 4]);
    ctx.strokeRect(x, y, w, w);
    ctx.setLineDash([]);
    if (b.rally && b.playerIndex === this.world.humanIndex) {
      ctx.strokeStyle = 'rgba(255,255,255,0.6)';
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(b.x, b.y);
      ctx.lineTo(b.rally.x, b.rally.y);
      ctx.stroke();
      this.drapeauDeRalliement(b.rally.x, b.rally.y);
    }
  }

  drapeauDeRalliement(x, y) {
    const ctx = this.ctx;
    ctx.lineWidth = 1.5;
    ctx.fillStyle = '#ffd166';
    ctx.beginPath();
    ctx.moveTo(x, y - 14);
    ctx.lineTo(x + 10, y - 10);
    ctx.lineTo(x, y - 6);
    ctx.closePath();
    ctx.fill();
    ctx.strokeStyle = '#ffffff';
    ctx.beginPath();
    ctx.moveTo(x, y - 14);
    ctx.lineTo(x, y);
    ctx.stroke();
  }

  /**
   * L'état d'animation d'une unité pour l'image en cours. unitAnim fait avancer
   * la foulée : il ne doit être appelé qu'une fois par image, que ce soit pour
   * l'ombre, pour le corps ou pour le rendu 3D en direct (preparer3d).
   */
  animDe(u) {
    if (!u._anim3d || u._anim3d.image !== this.frame) u._anim3d = { image: this.frame, anim: this.unitAnim(u) };
    return u._anim3d.anim;
  }

  drawUnit(u) {
    if (this.enGrand(u, 'drawUnit')) return;   // un monstre-chef : la même image, plus grande
    const ctx = this.ctx;
    const color = u.player.color;
    const r = u.radius;
    // Le corps monte à chaque appui et se balance ; l'ombre, elle, reste au sol (voir dessinerOmbre).
    // (Son état pour cette image est déjà connu si son ombre l'a demandé : voir animDe.)
    const anim = this.animDe(u);
    const x = u.x + anim.marche * r * 0.09;
    const y = u.y - Math.abs(anim.marche) * r * 0.18;

    if (u.selected) {
      // Autour de l'anneau de camp, à la taille de l'empreinte (voir dessinerSocle).
      const rx = u.def.naval ? 0 : this.empreinte(u) + 2.5;
      ctx.strokeStyle = u.playerIndex === this.world.humanIndex ? '#ffffff' : this.world.allies(u.playerIndex, this.world.humanIndex) ? '#9fe8dd' : '#ff8080';
      ctx.lineWidth = 2;
      if (u.def.naval) tracerCarene(ctx, u, 3);
      else { ctx.beginPath(); ctx.ellipse(u.x, u.y + r * 0.45 - 1, rx, rx * APLAT, 0, 0, Math.PI * 2); }
      ctx.stroke();
    }

    // Le bélier dessiné au code ne sert plus qu'en attendant ses planches.
    if (u.type === 'ram' && !spriteDe('ram', u.player.civ)) {
      ctx.fillStyle = '#6b4a2a';
      ctx.save();
      ctx.translate(x, y - 2);
      ctx.rotate(u.facing);
      ctx.fillRect(-r, -r * 0.55, r * 2, r * 1.1);
      ctx.fillStyle = '#8c6239';
      ctx.fillRect(-r * 0.9, -r * 0.3, r * 1.9, r * 0.6);
      ctx.fillStyle = color.main;
      ctx.fillRect(-r * 0.2, -r * 0.75, r * 0.4, r * 1.5);
      ctx.restore();
      if (u.hp < u.maxHp) this.drawHealthBar(x, y - r - 6, r * 1.8, u.hp / u.maxHp);
      return;
    }

    // Illustration de personnage, si cette unité en a une. Elle remplace le
    // corps dessiné au code, mais pas le reste : ombre, cercle de sélection,
    // barre de vie et particules valent pour tout le monde.
    const sprite = spriteDe(u.aspect || u.type, u.player.civ);
    if (sprite) {
      // Une marche dessinée a son propre balancement : y ajouter le nôtre
      // donnerait deux rythmes superposés.
      const anime = (sprite.def.images || 1) > 1;
      this.dessinerSprite(u, sprite, anime ? u.x : x, anime ? u.y : y, anim);
      this.dessinerMarques(u, sprite, x, y);
      return;
    }
    if (u.def.naval) {
      dessinerCoque(ctx, u, u.x, u.y + r * 0.45);
      if (u.hp < u.maxHp) this.drawHealthBar(u.x, u.y - u.def.longueur * 0.6, r * 1.7, u.hp / u.maxHp);
      return;
    }

    if (u.isAnimal) {   // ses planches arrivent : une robe brune en attendant, pas un jeton de soldat
      ctx.fillStyle = u.type === 'pig' ? '#7d5548' : '#8a5a35';
      ctx.beginPath();
      ctx.ellipse(u.x, u.y - r * 0.4, r * 1.1, r * 0.6, 0, 0, Math.PI * 2);
      ctx.fill();
      this.dessinerMarques(u, null, x, y);
      return;
    }

    const isCavalry = u.def.class === 'cavalry';
    if (isCavalry) {
      ctx.fillStyle = '#6a5240';
      ctx.save();
      ctx.translate(x, y);
      ctx.rotate(u.facing);
      ctx.beginPath();
      ctx.ellipse(0, 1, r * 1.05, r * 0.55, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    }

    // Corps — cerclé de noir pour ressortir sur l'herbe comme sur le sable.
    const bodyR = r * (isCavalry ? 0.68 : 0.86);
    const bodyY = y - (isCavalry ? r * 0.55 : 0);
    ctx.fillStyle = 'rgba(0,0,0,0.55)';
    ctx.beginPath();
    ctx.arc(x, bodyY, bodyR + 1.6, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = color.main;
    ctx.beginPath();
    ctx.arc(x, bodyY, bodyR, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = color.light;
    ctx.beginPath();
    ctx.arc(x - bodyR * 0.3, bodyY - bodyR * 0.35, bodyR * 0.42, 0, Math.PI * 2);
    ctx.fill();

    // Tête
    const headY = y - r * (isCavalry ? 1.2 : 0.78);
    ctx.fillStyle = 'rgba(0,0,0,0.5)';
    ctx.beginPath();
    ctx.arc(x, headY, r * 0.42 + 1.2, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = '#f2d3ad';
    ctx.beginPath();
    ctx.arc(x, headY, r * 0.42, 0, Math.PI * 2);
    ctx.fill();

    // Arme : elle indique la direction au repos, et s'abat pendant le coup.
    // Le geste part en arrière puis balaie vers l'avant — à vingt pixels, c'est
    // ce mouvement-là qu'on lit, pas le détail de la lame.
    const frappe = anim.coup >= 0;
    const elan = frappe ? -0.95 + 1.75 * (1 - (1 - anim.coup) ** 2) : 0;
    const armeAngle = u.facing + elan;
    const fx = Math.cos(u.facing), fy = Math.sin(u.facing);
    const ax = Math.cos(armeAngle), ay = Math.sin(armeAngle);
    const portee = r * (frappe ? 1.45 : 1.25);
    ctx.strokeStyle = u.isVillager ? '#c9a441' : '#e8e8e8';
    ctx.lineWidth = frappe ? 2.6 : 2;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(x + ax * r * 0.5, y + ay * r * 0.5 - r * 0.2);
    ctx.lineTo(x + ax * portee, y + ay * portee - r * 0.2);
    ctx.stroke();
    ctx.lineCap = 'butt';

    // Traînée du coup, sur la première moitié du geste seulement.
    if (frappe && anim.coup < 0.55) {
      ctx.strokeStyle = `rgba(255,255,255,${0.5 * (1 - anim.coup / 0.55)})`;
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.arc(x, y - r * 0.2, portee, armeAngle - 0.9, armeAngle + 0.15);
      ctx.stroke();
    }

    if (u.def.projectile && !u.def.splash) {   // tout tireur à flèches, à pied ou monté
      ctx.strokeStyle = '#d9c9a3';
      ctx.lineWidth = 1.6;
      ctx.beginPath();
      ctx.arc(x + fx * r * 0.9, y + fy * r * 0.9 - r * 0.2, r * 0.5, u.facing - 1.1, u.facing + 1.1);
      ctx.stroke();
    }

    if (u.isVillager && u.carry.amount > 0.5) this.dessinerCharge(u, x, y, r);
    this.eclatsDeTravail(u, x, y, r);
    if (u.hp < u.maxHp) this.drawHealthBar(x, y - r * 1.9, r * 1.7, u.hp / u.maxHp);
  }

  /** Ce qu'une troupe illustrée porte au-dessus d'elle : la pastille de sa charge, sa barre de vie, les éclats de son travail. */
  dessinerMarques(u, sprite, x, y) {
    const r = u.radius;
    // Une troupe de l'atelier est deux fois plus haute que les anciennes : la
    // pastille de charge et la barre de vie lui barraient le torse. Elles
    // passent au-dessus de sa tête, sans le balancement de la marche codée.
    let sommet = null;
    if (sprite && sprite.def.cuit3d) {
      const c = sprite.def.clips.repos;
      sommet = u.y + r * 0.45 - c.hauteurMonde * (c.ancreY / c.cellH);
    }
    if ((u.isVillager || u.def.peche) && u.carry.amount > 0.5) {
      if (sommet === null) this.dessinerCharge(u, x, y, r);
      else this.dessinerCharge(u, this.calerX(u.x), this.calerY(sommet) + 2 + r * 1.1, r);
    }
    if (u.hp < u.maxHp) this.drawHealthBar(u.x, sommet === null ? u.y - r * 2.6 : sommet - 5, r * 1.7, u.hp / u.maxHp);
    if (u.garrison && u.garrison.length > 0 && this.camera.zoom > 0.4) this.pastilleNombre(u.garrison.length, u.x, u.y - hautDuMat(u) - 9, u.player.color, 0.85);
    this.eclatsDeTravail(u, x, y, r);
  }

  /**
   * Personnage illustré : une case de l'atlas selon l'orientation, posée sur
   * ses pieds. Le sprite est dessiné plus grand que l'emprise de l'unité,
   * comme dans AoE — sinon un chevalier de dix-huit pixels ne se lirait pas.
   */
  dessinerSprite(u, sprite, x, y, anim) {
    if (sprite.def.cuit3d) { this.dessinerModele3D(u, sprite, x, y, anim); return; }
    const ctx = this.ctx;
    const { cellW, cellH, cases, hauteurMonde, ancreY, pixel } = sprite.def;
    let source = imagePourJoueur(sprite, this.world.bordDe(u.playerIndex));
    let sx, sy, miroir = false;
    let largeurSource = cellW, hauteurSource = cellH;
    const case3d = sprite.def.modele3d && this.rendu3d ? this.rendu3d.cellule(u) : null;
    const choix = case3d ? null
      : sprite.def.poses && u.isVillager ? this.poseDe(u, sprite.def, anim)
        : sprite.def.poses8 ? this.pose8De(u, sprite.def, anim) : null;
    if (case3d) {
      // Rendue en 3D pour cette image : même cadrage qu'une case de l'atlas.
      source = this.rendu3d.canvas;
      sx = case3d.sx; sy = case3d.sy;
      largeurSource = hauteurSource = case3d.taille;
    } else if (choix && choix.pose.lignes) {
      // Pose dessinée dans les huit directions (un modèle 3D rendu à l'avance) :
      // la rangée suit la direction, pas de miroir ; le coup suit la frappe.
      const { pose } = choix;
      const k = choix.parCoup
        ? Math.min(pose.images - 1, Math.floor(anim.coup * pose.images))
        : Math.floor(this.horloge * pose.cadence + (u.id % 7) * 0.53) % pose.images;
      sx = k * cellW;
      sy = pose.lignes[caseDirection(u.facing, cases)] * cellH;
    } else if (choix) {
      const { pose } = choix;
      // Une pose de travail se cadence sur l'horloge, décalée par unité pour
      // que dix bûcherons ne frappent pas en chœur ; le port suit la distance.
      // `suite` : les images jouées, quand certaines de la rangée sont à écarter.
      const n = pose.suite ? pose.suite.length : pose.images;
      const k = choix.parDistance
        ? Math.floor(((anim.distance || 0) / (sprite.def.cycle || 40)) * n) % n
        : Math.floor(this.horloge * pose.cadence + (u.id % 7) * 0.53) % n;
      const image = pose.suite ? pose.suite[k] : k;
      ({ sx, sy } = poseSource(sprite.def, pose, image));
      miroir = choix.miroir;
    } else {
      const k = caseDirection(u.facing, cases);
      const ligne = sprite.def.lignes ? sprite.def.lignes[k] : k;
      const image = imageDeMarche(sprite.def, anim.distance || 0, anim.avance, ligne);
      ({ sx, sy } = cadreSource(sprite.def, k, image));
      miroir = !!(sprite.def.miroirs && sprite.def.miroirs[k]);   // l'ouest est l'est retourné
    }

    const h = hauteurMonde;
    const w = (cellW / cellH) * h;
    // Le coup se lit par une fente en avant : l'épée est peinte dans l'image,
    // on ne peut pas la faire tourner, mais le corps, lui, peut avancer. Un
    // modèle 3D a son propre coup d'épée : ni fente ni traînée en plus.
    const coupDessine = !!(sprite.def.poses8 && sprite.def.poses8.attaque);
    const fente = anim.coup >= 0 && !coupDessine ? Math.sin(anim.coup * Math.PI) * h * 0.14 : 0;
    const px = x + Math.cos(u.facing) * fente;
    const py = y + Math.sin(u.facing) * fente;
    // L'ancre est la ligne des pieds dans la case, pas son bas : certaines
    // illustrations laissent du vide dessous.
    const pieds = (ancreY || cellH) / cellH;
    if (pixel) ctx.imageSmoothingEnabled = false;   // du pixel art ne s'interpole pas
    if (miroir) { ctx.save(); ctx.translate(px * 2, 0); ctx.scale(-1, 1); }   // x devient 2·px − x : même place, retourné
    ctx.drawImage(source, sx, sy, largeurSource, hauteurSource,
      px - w / 2, py + u.radius * 0.45 - h * pieds, w, h);
    if (miroir) ctx.restore();
    if (pixel) ctx.imageSmoothingEnabled = true;

    if (anim.coup >= 0 && anim.coup < 0.55 && !coupDessine) {
      const p = anim.coup / 0.55;
      ctx.strokeStyle = `rgba(255,255,255,${0.45 * (1 - p)})`;
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.arc(px, py - u.radius * 0.4, u.radius * 1.6, u.facing - 0.9, u.facing + 0.3);
      ctx.stroke();
    }
  }

  /**
   * Pose d'un soldat dont l'atlas porte ses poses dans les huit directions (un
   * modèle 3D rendu à l'avance) : le coup d'épée pendant la frappe, le repos à
   * l'arrêt, la marche sinon (null).
   */
  pose8De(u, def, anim) {
    const P = def.poses8;
    if (anim.coup >= 0 && P.attaque) return { pose: P.attaque, parCoup: true };
    if (anim.avance || !P.repos) return null;
    return { pose: P.repos };
  }

  /**
   * Demi-largeur de l'empreinte au sol d'une unité, en pixels monde : son
   * rayon, élargi pour ce qui est long (cavalerie, engins, Hydre, animaux)
   * d'autant plus qu'on le voit de profil. Le profil est celui de la VUE
   * affichée quand la troupe en a une (voir vueDe : huit crans, quittés
   * seulement une fois la limite franchie), pas celui du cap lissé — il passe
   * par zéro pendant un demi-tour, et l'anneau d'un cavalier se pinçait puis
   * se rouvrait de cinq pixels. L'empreinte rejoint ensuite sa largeur à
   * vitesse bornée : un changement de vue ne la fait pas sauter. (Ombre,
   * anneau et cercle de sélection la demandent dans la même image : elle
   * n'avance qu'avec l'horloge.)
   */
  empreinte(u) {
    const e = EMPREINTES[u.def.class] || EMPREINTE_A_PIED, rayon = u.radius * tailleDe(u.def);
    if (!e[1]) return rayon * e[0];
    const v = u._vue3d;
    const cible = rayon * (e[0] + e[1] * (v ? profilVue(v.k) : Math.abs(Math.cos(u.facing))));
    const s = u._empreinte, t = this.horloge;
    // Première image, ou troupe restée hors champ : sa largeur du moment.
    if (!s || !(t - s.t >= 0 && t - s.t < 0.25)) { u._empreinte = { r: cible, t }; return cible; }
    const pas = (t - s.t) * EMPREINTE_VITESSE;
    s.r += clamp(cible - s.r, -pas, pas);
    s.t = t;
    return s.r;
  }

  /**
   * L'image de l'ombre portée : une ellipse sombre à bord fondu, peinte une
   * fois, que chaque troupe étire à la taille de son empreinte (un dégradé
   * fabriqué à chaque troupe et à chaque image coûterait bien plus).
   */
  imageOmbre() {
    if (this.ombreTroupe !== undefined) return this.ombreTroupe;
    this.ombreTroupe = null;   // toile refusée : pas d'ombre, et l'on ne réessaie pas à chaque image
    const c = document.createElement('canvas');
    c.width = 96; c.height = 48;
    const g = c.getContext('2d');
    if (!g) return null;
    const d = g.createRadialGradient(48, 48, 0, 48, 48, 48);
    d.addColorStop(0, `rgba(8, 14, 6, ${OMBRE_FORCE})`);
    d.addColorStop(0.55, `rgba(8, 14, 6, ${OMBRE_FORCE * 0.86})`);
    d.addColorStop(1, 'rgba(8, 14, 6, 0)');
    g.scale(1, 0.5);
    g.fillStyle = d;
    g.fillRect(0, 0, 96, 96);
    this.ombreTroupe = c;
    return c;
  }

  /**
   * L'ombre portée d'une troupe ou d'un animal, du même côté que celle des
   * bâtiments dessinés : en bas à droite. Elle reste au sol, sous l'unité, et
   * déborde un peu de l'empreinte — son bord fondu compris. Une troupe de
   * l'atelier a la sienne, à la forme exacte de sa pose, arme comprise.
   */
  dessinerOmbre(u) {
    if (this.enGrand(u, 'dessinerOmbre')) return;
    const sprite = spriteDe(u.aspect || u.type, u.player.civ);
    if (sprite && sprite.def.ombre) {
      const { clip, image, angle } = this.poseModele3D(u, sprite, this.animDe(u));
      this.poserOmbre3D(sprite.def.ombre, clip, this.vueDe(u, angle, !!clip.virage), image, u.x, u.y + u.radius * 0.45);
      return;
    }
    const image = this.imageOmbre();
    if (!image) return;
    const rx = this.empreinte(u), ry = rx * APLAT;
    const cx = u.x + rx * OMBRE_DECALAGE, cy = u.y + u.radius * 0.45 + ry * OMBRE_DECALAGE;
    this.ctx.drawImage(image, cx - rx * 1.3, cy - ry * 1.3, rx * 2.6, ry * 2.6);
  }

  /**
   * La marque de camp : un anneau de couleur franche sur l'empreinte de
   * l'unité, à peine rempli pour que l'ombre se voie dedans. De loin, une
   * armure reste une tache sombre, et l'appartenance doit se lire d'un coup
   * d'œil : c'est la solution d'AoE, et elle vaut mieux qu'un personnage
   * repeint en entier. L'anneau est posé au sol, aux pieds — il ne suit pas
   * le balancement du corps — et passe avant tous les corps de la suite (voir
   * drawEntities). Un animal sauvage n'a pas de camp : pas d'anneau.
   */
  dessinerSocle(u) {
    if (this.enGrand(u, 'dessinerSocle')) return;
    if (u.def.naval) return;   // un navire porte sa couleur sur ses voiles et son bordé
    if (u.isAnimal && u.playerIndex < 0) return;
    const ctx = this.ctx;
    const rx = this.empreinte(u), sol = u.y + u.radius * 0.45;
    ctx.beginPath();
    ctx.ellipse(u.x, sol - 1, rx, rx * APLAT, 0, 0, Math.PI * 2);
    ctx.fillStyle = u.player.color.main;
    ctx.globalAlpha = ANNEAU_VOILE;
    ctx.fill();
    ctx.globalAlpha = 1;
    ctx.strokeStyle = ANNEAU_ENCRE;
    ctx.lineWidth = ANNEAU_TRAIT + 1.2;
    ctx.stroke();
    ctx.strokeStyle = u.player.color.main;
    ctx.lineWidth = ANNEAU_TRAIT;
    ctx.stroke();
  }

  /**
   * Personnage de l'atelier (voir modele3d.js) : une animation
   * par état, chacune dans son atlas, en huit directions — un geste de travail
   * se tourne vers sa cible au lieu d'être retourné en miroir. L'attaque passe
   * avant tout ; en chemin, la marche (le fagot sur l'épaule si l'on rapporte
   * du bois) ; au travail, le geste de la tâche ; à l'arrêt, un coup encaissé
   * fait broncher, sinon la garde ou le repos. L'arme bouge vraiment : ni
   * fente simulée ni traînée.
   */
  dessinerModele3D(u, sprite, x, y, anim) {
    const { clip, image, angle } = this.poseModele3D(u, sprite, anim), sol = y + u.radius * 0.45;
    const k = this.vueDe(u, angle, !!clip.virage), v = u._vue3d, dernier = v.dernier;
    if (dernier && dernier.k !== k) { v.avant = dernier; v.debut = this.horloge; }
    v.dernier = { clip, image, k };
    // D'une vue à la suivante, un fondu très court. La nouvelle se pose d'abord sur l'ancienne, puis l'ancienne s'en va
    // dessous : à aucun moment on ne voit au travers de la troupe.
    const q = v.avant ? (this.horloge - v.debut) / pivotDe(u.def).fondu : 1;
    if (!(q >= 0 && q < 1)) { v.avant = null; this.poserImage3D(clip, u.playerIndex, k, image, x, sol); return; }
    const { ctx } = this, force = ctx.globalAlpha, a = v.avant;
    ctx.globalAlpha = force * Math.min(1, 2 - 2 * q);
    this.poserImage3D(a.clip, u.playerIndex, a.k, a.clip === clip ? image : a.image, x, sol);
    ctx.globalAlpha = force * Math.min(1, 2 * q);
    if (q > 0) this.poserImage3D(clip, u.playerIndex, k, image, x, sol);
    ctx.globalAlpha = force;
  }

  /** Le geste d'une troupe à cet instant : `{ clip, image, angle }` (son ombre et son corps montrent le même). */
  poseModele3D(u, sprite, anim) {
    const { clips } = sprite.def;
    if (u.def.naval) return poseNavire(this, u, clips, anim, positionImage);
    if (u.isAnimal) return poseBete(u, clips, anim, this.horloge, positionImage);
    // `image` est une position dans l'animation, fraction d'image comprise :
    // poserImage3D en dessine l'image la plus proche.
    let clip = null, image = 0, angle = u.facing;
    const cible = this.cibleDe(u);
    const versCible = () => (cible ? Math.atan2(cible.y - u.y, cible.x - u.x) : u.facing);
    const parHorloge = (c) => positionImage(c, this.horloge + (u.id % 7) * 0.37 * c.duree);
    const parDistance = (c) => (((anim.distance || 0) / (c.cycle || sprite.def.cycle || 40)) % 1) * c.images;
    // L'attaque tient dans l'intervalle entre deux coups, jamais au-delà.
    const dureeCoup = Math.min(clips.attaque.duree, (u.def.attackSpeed || 2) * 0.9);
    // Un tir à l'arc a son instant de lâcher (`lacher`, en secondes) : c'est
    // là que le jeu lance la flèche. L'archer bande donc pendant la fin de sa
    // recharge, lâche avec le jeu, puis finit son geste.
    let tCoup = -1;
    const { lacher } = clips.attaque;
    if (lacher != null) {
      const cadence = u.def.attackSpeed || 2;
      if (anim.depuisCoup >= 0 && anim.depuisCoup < clips.attaque.duree - lacher) tCoup = lacher + anim.depuisCoup;
      else if (u.state === STATE.ATTACK && cible && anim.depuisCoup >= 0 && cadence - anim.depuisCoup <= lacher) {
        tCoup = lacher - (cadence - anim.depuisCoup);
      }
    } else if (anim.depuisCoup >= 0 && anim.depuisCoup < dureeCoup) {
      tCoup = (anim.depuisCoup / dureeCoup) * clips.attaque.duree;
    }
    if (tCoup >= 0) {
      clip = clips.attaque;
      image = positionImage(clip, tCoup);
      angle = versCible();
    } else if (anim.avance) {
      clip = clips.porter && u.isVillager && u.carry.amount > 0.5 && u.carry.type === 'wood' ? clips.porter : clips.marche;
      image = parDistance(clip);
    } else if (sprite.def.poses && u.isVillager && u.state !== STATE.ATTACK) {
      // Entre deux coups de poing, pas de marteau : la garde, tournée vers l'adversaire.
      const choix = this.poseDe(u, sprite.def, anim);
      if (choix && choix.pose !== clips.repos) {
        clip = choix.pose;
        image = choix.parDistance ? parDistance(clip) : parHorloge(clip);
        if (clip !== clips.porter) angle = versCible();
      }
    }
    if (!clip) {
      if (u.state === STATE.ATTACK && cible) angle = versCible();
      const recu = this.world.time + (this.sousPas || 0) - u.lastHitAt;
      if (recu >= 0 && recu < clips.touche.duree) {
        clip = clips.touche;
        image = positionImage(clip, recu);
      } else if (clips.attaque.garde && u.state === STATE.ATTACK && cible && anim.depuisCoup >= 0 && anim.depuisCoup < (u.def.attackSpeed || 2) * 1.2) {
        // Entre deux coups, la lance reste pointée : la première image du geste.
        clip = clips.attaque;
        image = 0;
      } else {
        // Décalé par unité : dix soldats au repos ne respirent pas en chœur.
        clip = clips.repos;
        image = parHorloge(clip);
      }
    }
    return { clip, image, angle };
  }

  /**
   * La vue sous laquelle montrer une troupe dont le cap est `angle` : 0 à 7, et
   * les demies (2,5 : à mi-chemin entre 2 et 3) si son geste en a (`fin`, les
   * planches « virage »). Le cap de la simulation change d'un coup, vingt fois
   * par seconde, poussée des voisines comprise. Montré tel quel, il faisait
   * sauter la troupe d'une silhouette à l'autre. Le cap AFFICHÉ le rejoint donc
   * en pivotant, à vitesse bornée : un demi-tour passe par toutes les vues du
   * chemin. Et l'on ne quitte une vue que sa limite franchie de quelques
   * degrés, sans quoi une troupe en groupe battait de l'une à l'autre à chaque
   * pas. Une troupe restée hors champ repart de son cap du moment.
   */
  vueDe(u, angle, fin = false) {
    const pas = fin ? 0.5 : 1, proche = (a) => caseDirection(a, 8 / pas) * pas, t = this.horloge;
    const v = u._vue3d;
    if (!v || !(t - v.t <= 0.25)) { u._vue3d = { cap: angle, k: proche(angle), t, sens: 1, avant: null, dernier: null }; return u._vue3d.k; }
    const dt = Math.max(0, t - v.t), P = pivotDe(u.def);
    v.t = t;
    let ecart = tourCourt(angle - v.cap);
    // Plein demi-tour : gauche et droite se valent. On garde le côté où l'on tournait déjà.
    if (Math.abs(ecart) > 2.9) ecart = v.sens * Math.abs(ecart);
    else if (Math.abs(ecart) > 0.2) v.sens = Math.sign(ecart);
    v.cap = tourCourt(v.cap + clamp(ecart * (1 - Math.exp(-dt / P.retard)), -P.vitesse * dt, P.vitesse * dt));
    const k = proche(v.cap);
    if (k === v.k) return k;
    // (Une demi-vue ne tient que si le geste en a : à l'arrêt, la troupe se pose sur l'une des huit.)
    const tient = Math.abs(tourCourt(v.cap - (Math.PI / 2 - v.k * (Math.PI / 4)))) < pas * (Math.PI / 8) + (fin ? 0.09 : 0.16);
    if (!(tient && Number.isInteger(v.k / pas))) v.k = k;
    return v.k;
  }

  /** L'abscisse (l'ordonnée) monde la plus proche qui tombe sur un pixel entier de la toile. */
  calerX(x) { const t = this.versToile; return (Math.round(x * t.echelle + t.x) - t.x) / t.echelle; }
  calerY(y) { const t = this.versToile; return (Math.round(y * t.echelle + t.y) - t.y) / t.echelle; }

  /** Ce vers quoi l'unité travaille ou frappe : le gisement, sinon sa cible. */
  cibleDe(u) {
    if (u.resourceTile) return { x: u.resourceTile.tx * TILE + TILE / 2, y: u.resourceTile.ty * TILE + TILE / 2 };
    return u.target && !u.target.dead ? u.target : null;
  }

  /**
   * Une image d'une planche, posée par sa ligne des pieds en (x, sol).
   * `image` porte une fraction ; on dessine UNE image, la plus proche. (Un
   * temps, la suivante était fondue par-dessus : le personnage était alors
   * en permanence la superposition de deux poses — bras et jambes dédoublés
   * en marche, contour adouci même au repos. Sur un téléphone, ce voile se
   * voyait plus que le pas d'une image à l'autre.) Une boucle enchaîne sa
   * dernière image sur la première ; un geste (coup, chute) s'arrête sur la
   * dernière.
   */
  poserImage3D(clip, joueur, k, image, x, sol) {
    // Une demi-vue a sa planche à part, de quatre directions (22, 67, 112 et 157 degrés).
    const demi = !Number.isInteger(k);
    if (demi) { image *= clip.virage.images / clip.images; clip = clip.virage; k = Math.floor(k); }
    const { cellH, ancreY, hauteurMonde, images, colonnes } = clip;
    // (e vaut un demi : deux pixels de planche par pixel monde.)
    const h = hauteurMonde, e = h / cellH;
    // Les troupes du joueur portent sa teinture (`this.teinture`, posée au lancement de la partie) ;
    // les autres, la couleur de leur bord : bleu pour le sien et ses alliés, rouge en face.
    const source = this.teinture && joueur === this.world.humanIndex ? clip.variantes.teinte(this.teinture)
      : this.world.bordDe(joueur) === 0 ? clip.variantes.bleu : clip.variantes.rouge;
    const ctx = this.ctx;
    // Cinq directions dessinées : nord-ouest, ouest et sud-ouest sont le miroir
    // du nord-est, de l'est et du sud-est, retournées autour de l'ancre.
    const miroir = k >= (clip.directions || 8);
    if (miroir) k = (demi ? 7 : 8) - k;
    // L'atlas a une colonne par direction, chacune à sa largeur (voir
    // modele3d.js). C'est l'ANCRE qu'on pose sur un pixel entier de la toile :
    // au zoom de départ une case d'atlas couvre exactement ses pixels d'écran,
    // rien n'est rééchantillonné, et les pieds ne bougent pas quand la troupe
    // change de direction.
    const col = colonnes[k];
    const axe = this.calerX(x);
    const dx = axe - col.ancre * e, dy = this.calerY(sol - h * (ancreY / cellH));
    const i = rangImage(clip, image);
    if (miroir) {
      ctx.save();
      ctx.translate(axe, 0); ctx.scale(-1, 1); ctx.translate(-axe, 0);
    }
    ctx.drawImage(source, col.x, i * cellH, col.l, cellH, dx, dy, col.l * e, h);
    if (miroir) ctx.restore();
  }

  /**
   * L'ombre portée d'une image d'un geste, calculée dans l'atelier sur la vraie
   * forme du corps et de l'arme (atelier-blender/scripts/ombres.py). Le soleil
   * ne tourne pas avec la troupe : il y a donc huit vues, jamais retournées.
   * Posée par la même ancre que le corps, au même pixel : elle part des pieds.
   */
  poserOmbre3D(ombre, clip, k, image, x, sol) {
    if (!Number.isInteger(k)) { image *= clip.virage.images / clip.images; clip = clip.virage; k = Math.floor(k); }
    const o = clip.ombre;
    if (!o) return;
    const e = 1 / ombre.densite, col = o.colonnes[k], h = clip.hauteurMonde * (clip.ancreY / clip.cellH);
    this.ctx.drawImage(ombre.canvas, col.x, o.y + rangImage(clip, image) * o.h, col.l, o.h,
      this.calerX(x) - col.ancre * e, this.calerY(sol - h) + h - o.ancreY * e, col.l * e, o.h * e);
  }

  /**
   * Les morts des unités en 3D : la chute, puis le corps à terre qui
   * s'efface. Sous les vivants — on marche à côté, pas dessous.
   */
  dessinerCadavres() {
    const ctx = this.ctx;
    for (const fx of this.world.effects) {
      if (fx.kind !== 'cadavre' || !this.world.isVisible(fx.x, fx.y)) continue;
      const sprite = spriteDe(fx.type, this.world.players[fx.joueur]?.civ);
      if (!sprite || !sprite.def.cuit3d) continue;
      if (UNIT_TYPES[fx.type]?.naval) {
        const { repos } = sprite.def.clips, vue = fx.vue >= 0 ? Math.round(fx.vue) % 8 : caseDirection(fx.facing, 8);
        dessinerNaufrage(this, fx, UNIT_TYPES[fx.type], (x, sol) => this.poserImage3D(repos, fx.joueur, vue, 0, x, sol));
        continue;
      }
      const clip = sprite.def.clips.mort;
      const ecoule = fx.max - fx.life + (this.sousPas || 0);
      const image = positionImage(clip, ecoule);
      ctx.globalAlpha = Math.min(1, fx.life / 1.5);
      // Le corps tombe dans la vue où la troupe était montrée (voir vueDe), pas un quart de tour à côté.
      const vue = fx.vue >= 0 ? Math.round(fx.vue) % 8 : caseDirection(fx.facing, 8), sol = fx.y + (UNIT_TYPES[fx.type]?.radius || 9) * 0.45;
      if (sprite.def.ombre) this.poserOmbre3D(sprite.def.ombre, clip, vue, image, fx.x, sol);
      this.poserImage3D(clip, fx.joueur, vue, image, fx.x, sol);
      ctx.globalAlpha = 1;
    }
  }

  /**
   * La pose d'un villageois illustré, ou null pour la marche ordinaire. Au
   * travail il cueille (nourriture) ou frappe (bois, or, chantier, combat),
   * tourné vers sa cible ; en chemin avec sa charge il la porte ; à l'arrêt il
   * se repose. Les poses sont dessinées d'un seul côté (`sens`) : `miroir`
   * les retourne quand la cible est de l'autre.
   */
  poseDe(u, def, anim) {
    const P = def.poses;
    const charge = u.carry.amount > 0.5;
    const cote = (dx) => (dx >= 0 ? 1 : -1);
    // Le port montre un rondin, de profil : seulement pour du bois, et en
    // allant vers l'est ou l'ouest (le même secteur que la marche à quatre
    // orientations). De l'or ou des vivres, ou une marche vers le nord ou le
    // sud : la marche ordinaire, et la pastille de la charge.
    const porter = () => (u.carry.type === 'wood' && Math.abs(Math.cos(u.facing)) >= Math.SQRT1_2
      ? { pose: P.porter, parDistance: true, miroir: cote(Math.cos(u.facing)) !== P.porter.sens }
      : null);
    if (anim.avance) return charge ? porter() : null;
    let cible = u.target;
    if (u.resourceTile) cible = { x: u.resourceTile.tx * TILE + TILE / 2, y: u.resourceTile.ty * TILE + TILE / 2 };
    const dx = cible ? cible.x - u.x : Math.cos(u.facing);
    if (u.state === STATE.GATHER && cible) {
      // L'outil suit le gisement : hache au bois, pioche à l'or, maillet sur
      // une carcasse, et la cueillette pour les baies et les fermes.
      const tache = villagerTask(u);
      const res = u.resourceTile ? this.world.map.resourceAt(u.resourceTile.tx, u.resourceTile.ty) : null;
      const pose = tache === 'wood' ? (P.bois || P.construire)
        : tache === 'gold' ? (P.or || P.construire)
        : tache === 'food' ? (res && res.gibier && P.viande ? P.viande : P.cueillir)
        : P.construire;
      return { pose, miroir: cote(dx) !== pose.sens };
    }
    if ((u.state === STATE.BUILD || u.state === STATE.ATTACK) && cible) return { pose: P.construire, miroir: cote(dx) !== P.construire.sens };
    return (charge && porter()) || { pose: P.repos, miroir: false };
  }

  /** Pastille de la ressource portée par un villageois. */
  dessinerCharge(u, x, y, r) {
    const ctx = this.ctx;
    const teintes = { food: '#e06a5b', wood: '#a0703f', gold: '#f2c14e' };
    ctx.fillStyle = teintes[u.carry.type] || '#fff';
    ctx.beginPath();
    ctx.arc(x + r * 0.7, y - r * 1.1, 3.2, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = 'rgba(0,0,0,0.4)';
    ctx.lineWidth = 1;
    ctx.stroke();
  }

  /**
   * Éclats de travail : copeaux bruns sous la hache, poussière grise sur un
   * chantier, paillettes sur un filon. C'est ce qui donne le sentiment que
   * quelque chose se passe, bien plus qu'un personnage détaillé.
   *
   * `gatherAnim` est remis à 0,4 à CHAQUE tick de récolte : il ne redescend
   * jamais, et guetter son front montant ne produisait qu'une seule volée de
   * copeaux, au tout premier coup de hache. On bat donc la mesure nous-mêmes.
   */
  eclatsDeTravail(u, x, y, r) {
    if (u.gatherAnim <= 0.05) { u._fxTimer = 0; return; }
    u._fxTimer = (u._fxTimer || 0) - (this.dt || 1 / 60);
    if (u._fxTimer > 0) return;
    u._fxTimer = 0.32;
    // Un coup sur deux s'entend (hache, pioche, cueillette, marteau) : `surGeste`
    // est posé par la partie (main.js), le rendu ne connaît pas le son.
    u._coups = (u._coups || 0) + 1;
    if (this.surGeste && u._coups % 2 === 1) this.surGeste(u.state === 'build' ? 'build' : u.carry.type);
    if (u.state !== 'build' && u.carry.type === 'wood' && u.resourceTile) { const arbre = this.world.map.resourceAt(u.resourceTile.tx, u.resourceTile.ty); if (arbre) arbre.coup = this.horloge; }   // il en tremble
    const teintes = { wood: '#b07a42', gold: '#f2c14e', food: '#d8695c' };
    const couleur = u.state === 'build' ? '#cbbfae' : (teintes[u.carry.type] || '#d8d2c4');
    const fx = Math.cos(u.facing), fy = Math.sin(u.facing);
    this.semerParticules(x + fx * r * 1.25, y + fy * r * 1.25 - r * 0.3, 3, {
      color: couleur, angle: u.facing + Math.PI, spread: 1.5, speed: 30, life: 0.42, size: 1.7,
    });
  }

  drawHealthBar(cx, y, width, ratio) {
    const ctx = this.ctx;
    // Calée sur les pixels de la toile, comme les troupes : des bords francs,
    // qui ne glissent pas au sous-pixel sur un personnage posé au pixel.
    const e = this.versToile.echelle;
    const entier = (v) => Math.max(1, Math.round(v * e)) / e;
    const l = entier(width), h = entier(3.5);
    const x0 = this.calerX(cx - l / 2), y0 = this.calerY(y);
    ctx.fillStyle = 'rgba(0,0,0,0.6)';
    ctx.fillRect(x0, y0, l, h);
    ctx.fillStyle = ratio > 0.55 ? '#63c363' : ratio > 0.28 ? '#e0b93c' : '#d9534f';
    ctx.fillRect(x0, y0, Math.round(l * clamp(ratio, 0, 1) * e) / e, h);
  }

  /**
   * Pictogramme vectoriel centré sur (cx, cy). Les icônes sont dessinées dans
   * un carré de 512 unités : on ramène ce carré à la taille demandée.
   */
  dessinerIcone(cle, cx, cy, taille, couleur) {
    const path = iconePath(cle);
    if (!path) return;
    const ctx = this.ctx;
    const k = taille / ICON_BOX;
    ctx.save();
    ctx.translate(cx - taille / 2, cy - taille / 2);
    ctx.scale(k, k);
    ctx.fillStyle = couleur;
    ctx.fill(path);
    ctx.restore();
  }

  // --- Animation et particules ----------------------------------------------

  /**
   * Cadence d'une unité.
   * - La marche suit la DISTANCE parcourue, pas l'horloge : une unité lente
   *   balance lentement, et une unité bloquée contre un obstacle ne pédale pas
   *   sur place.
   * - Le coup suit le rechargement de l'arme : il part à la frappe et occupe
   *   le premier tiers du cycle, ce qui le rend lisible même à vingt pixels.
   */
  unitAnim(u) {
    const dt = this.dt || 1 / 60;
    // Une troupe qui n'a pas été dessinée depuis un moment (hors champ, sous le
    // brouillard, à l'abri) repart de sa position du moment : sinon tout le
    // trajet fait sans nous compte pour une seule image, et elle pédale sur place.
    if (u._animT === undefined || this.horloge - u._animT > 0.3) { u._ax = u.x; u._ay = u.y; u._vitesse = 0; u._avance = false; }
    u._animT = this.horloge;
    const px = u._ax === undefined ? u.x : u._ax;
    const py = u._ay === undefined ? u.y : u._ay;
    const pas = Math.hypot(u.x - px, u.y - py);
    u._ax = u.x; u._ay = u.y;

    // Vitesse LISSÉE, et non distance brute d'une image à l'autre : la
    // simulation avance vingt fois par seconde quand l'écran en affiche
    // soixante, si bien que deux images sur trois voient un déplacement nul,
    // suivi d'un bond. Cadencer la marche là-dessus faisait trembler les
    // personnages. La moyenne glissante rend le pas régulier, et l'amplitude
    // s'éteint d'elle-même quand l'unité ralentit.
    const instantanee = pas / dt;
    // (Lissage en temps, non en images : le même à trente images par seconde.)
    u._vitesse = (u._vitesse || 0) + (instantanee - (u._vitesse || 0)) * (1 - Math.exp(-dt / 0.11));
    // En marche au-delà de 13 px/s, à l'arrêt en deçà de 4 : une troupe arrêtée
    // que ses voisines repoussent (jusqu'à 12 px/s) ne passe plus du repos à
    // la marche et retour plusieurs fois par seconde — deux poses, parfois
    // deux directions, qui se mélangeaient à l'œil. L'engin le plus lent
    // avance à 17 px/s. (Vitesses de jeu ; à l'écran, elles suivent la vitesse
    // de la partie — Tranquille ×0,75, Blitz ×2.)
    const allure = this.vitesseJeu || 1;
    u._avance = u._vitesse > (u._avance ? 4 : 13) * allure;
    const force = clamp(u._vitesse / (u.def.speed * TILE * 0.5), 0, 1);
    const foulee = Math.max(2.5, u.radius * 0.5);
    u._walk = ((u._walk || 0) + (u._vitesse * dt) / foulee) % (Math.PI * 2);
    // Distance cumulée : c'est elle qui choisit l'image d'une marche animée.
    const avant = u._distance || 0;
    u._distance = avant + u._vitesse * dt;
    this.traces.suivre(u, avant, u._distance, this.cycleDe(u), u._avance, this.solDesTraces, this.horloge);

    const cadence = u.def.attackSpeed || 2;
    // Le rechargement n'avance qu'à chaque pas de simulation : on y ajoute le
    // temps écoulé depuis (`sousPas`), sinon le coup se joue à vingt images par seconde.
    const ecoule = cadence - u.attackCooldown + (u.attackCooldown > 0 ? this.sousPas || 0 : 0);
    const enCoup = u.attackCooldown > 0 && ecoule >= 0 && ecoule < cadence * 0.34;
    return {
      marche: Math.sin(u._walk) * force,
      coup: enCoup ? ecoule / (cadence * 0.34) : -1,
      // Secondes depuis le dernier coup porté (-1 : aucun en cours) — le
      // modèle 3D joue son attaque entière, plus longue que la fente.
      depuisCoup: u.attackCooldown > 0 && ecoule >= 0 ? ecoule : -1,
      distance: u._distance,
      avance: u._avance,
    };
  }

  /** La distance d'une foulée complète, en pixels monde : celle de son modèle. */
  cycleDe(u) {
    const sprite = spriteDe(u.aspect || u.type, u.player.civ);
    return (sprite && sprite.def.cuit3d && sprite.def.clips.marche && sprite.def.clips.marche.cycle) || (sprite && sprite.def.cycle) || 34;
  }

  /** Quelques éclats qui retombent : copeaux, poussière, étincelles. */
  semerParticules(x, y, n, opts = {}) {
    const { color = '#ddd', speed = 32, life = 0.5, gravity = 90, size = 1.5,
      spread = Math.PI * 2, angle = 0 } = opts;
    for (let i = 0; i < n; i++) {
      // `Math.random` est ici sans conséquence : rien de tout cela n'entre dans
      // la simulation, qui possède son propre générateur graine par graine.
      const a = angle + (Math.random() - 0.5) * spread;
      const v = speed * (0.45 + Math.random() * 0.9);
      this.particles.push({
        x, y, x0: x, y0: y, vx: Math.cos(a) * v, vy: Math.sin(a) * v - speed * 0.35,   // (x0, y0 : d'où elle part, pour la vue à 360°)
        life, max: life, color, gravity, size,
      });
    }
    // Plafond : sur une grande bataille, mieux vaut perdre les plus anciennes
    // que de faire tomber la fréquence d'images.
    if (this.particles.length > 320) this.particles.splice(0, this.particles.length - 320);
  }

  majParticules(dt) {
    for (let i = this.particles.length - 1; i >= 0; i--) {
      const p = this.particles[i];
      p.life -= dt;
      if (p.life <= 0) { this.particles.splice(i, 1); continue; }
      p.x += p.vx * dt;
      p.y += p.vy * dt;
      p.vy += p.gravity * dt;
    }
  }

  drawParticules() {
    const ctx = this.ctx;
    for (const p of this.particles) if (!this.devant?.cache(p.x, p.y, p.y0 + 6)) this.dessinerParticule(p);   // (un éclat derrière un mur ne se voit pas non plus)
    ctx.globalAlpha = 1;
  }

  dessinerParticule(p) {
    const ctx = this.ctx, t = p.life / p.max, s = p.size * (0.6 + t * 0.6);
    ctx.globalAlpha = Math.min(1, t * 1.6);
    ctx.fillStyle = p.color;
    ctx.fillRect(p.x - s / 2, p.y - s / 2, s, s);
  }

  /** Un mort ou un coup encaissé projette de la matière : on le voit de loin. */
  suivreEffets() {
    for (const fx of this.world.effects) {
      if (this.effetsVus.has(fx)) continue;
      this.effetsVus.add(fx);
      // Hors de vue, pas d'éclats : sous le brouillard ils trahiraient un combat.
      if (fx.kind !== 'ping' && !this.world.isVisible(fx.x, fx.y)) continue;
      if (fx.kind === 'death') {
        this.semerParticules(fx.x, fx.y - 4, 7, { color: fx.color || '#777', speed: 46, life: 0.75, size: 2 });
      } else this.sorts.effet(fx);
    }
  }

  drawEffects() {
    for (const fx of this.world.effects) this.dessinerEffet(fx);
  }

  dessinerEffet(fx) {
    const ctx = this.ctx;
    // Comme les projectiles et les sons : un combat hors de vue ne se montre pas.
    if ((fx.kind === 'death' || fx.kind === 'balayage' || fx.kind === 'eclair') && !this.world.isVisible(fx.x, fx.y)) return;
    const t = 1 - fx.life / fx.max;
    if (fx.kind === 'balayage') {
      // Le coup de patte du Sphinx : un arc clair devant lui, qui s'ouvre et s'efface.
      ctx.strokeStyle = `rgba(255,236,170,${(1 - t) * 0.9})`;
      ctx.lineWidth = 5 * (1 - t) + 1.5;
      ctx.lineCap = 'round';
      ctx.beginPath();
      ctx.ellipse(fx.x, fx.y, fx.rayon * (0.55 + t * 0.45), fx.rayon * (0.55 + t * 0.45) * 0.72, 0, fx.angle - 1.25, fx.angle + 1.25);
      ctx.stroke();
      ctx.lineCap = 'butt';
    } else if (fx.kind === 'eclair') {
      dessinerEclair(ctx, fx.x, fx.y, fx.x2, fx.y2, 1 - t, 1);
    } else if (fx.kind === 'ping') {
      // Retour visuel d'un ordre donné au doigt.
      ctx.strokeStyle = fx.color || '#9bf6a0';
      ctx.lineWidth = 2.5;
      ctx.globalAlpha = 1 - t;
      ctx.beginPath();
      ctx.arc(fx.x, fx.y, 6 + t * 22, 0, Math.PI * 2);
      ctx.stroke();
      ctx.beginPath();
      ctx.arc(fx.x, fx.y, 3, 0, Math.PI * 2);
      ctx.fill();
      ctx.globalAlpha = 1;
    } else if (fx.kind === 'death') {
      ctx.globalAlpha = (1 - t) * 0.7;
      ctx.fillStyle = fx.color || '#555';
      ctx.beginPath();
      ctx.ellipse(fx.x, fx.y + t * 4, 9 * (1 - t * 0.4), 5 * (1 - t * 0.4), 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.globalAlpha = 1;
    }
  }

  drawGhost() {
    if (!this.ghost) return;
    if (this.ghost.trace) { dessinerApercu(this, this.ghost.trace.plan, this.ghost.trace.cheres()); return; }
    if (this.ghost.plan) { dessinerApercu(this, this.ghost.plan); return; }
    const ctx = this.ctx;
    const def = BUILDING_TYPES[this.ghost.type];
    const w = def.size * TILE;
    const x = this.ghost.tx * TILE, y = this.ghost.ty * TILE;
    // Un port se tourne vers l'eau : c'est son image qu'on promène, pour voir où tombent ses pontons.
    const port = def.rive && this.ghost.valid ? spriteDe(PORTS[this.ghost.cap || 0], this.world.players[this.world.humanIndex]?.civ) : null;
    if (port && port.pret) {
      const p = cadreBatiment(port.def, { x: x + w / 2, y: y + w / 2, ty: this.ghost.ty, size: def.size });
      ctx.strokeStyle = 'rgba(122,209,122,0.95)'; ctx.lineWidth = 2.5; ctx.strokeRect(x, y, w, w);
      ctx.globalAlpha = 0.8; ctx.drawImage(port.variantes.bleu, p.x, p.y, p.l, p.h); ctx.globalAlpha = 1;
      return;
    }
    const sprite = spriteDe(this.ghost.type, this.world.players[this.world.humanIndex]?.civ);
    const illustre = !!(sprite && sprite.pret && !def.rive);
    ctx.globalAlpha = illustre ? 0.42 : 0.55;
    ctx.fillStyle = this.ghost.valid ? '#7ad17a' : '#e06a5b';
    ctx.fillRect(x, y, w, w);
    ctx.globalAlpha = 1;
    ctx.strokeStyle = this.ghost.valid ? '#ffffff' : '#ff4d4d';
    ctx.lineWidth = 2;
    ctx.strokeRect(x, y, w, w);
    if (illustre) {   // le vrai bâtiment, tel qu'il sera : on voit ce qu'il cachera et contre quoi il se tiendra
      const p = cadreBatiment(sprite.def, { x: x + w / 2, y: y + w / 2, ty: this.ghost.ty, size: def.size });
      ctx.globalAlpha = this.ghost.valid ? 0.86 : 0.45;
      ctx.drawImage(imagePourJoueur(sprite, this.world.bordDe(this.world.humanIndex)), 0, 0, sprite.def.cellW, sprite.def.cellH, p.x, p.y, p.l, p.h);
      ctx.globalAlpha = 1;
      return;
    }
    this.dessinerIcone(def.icon, x + w / 2, y + w / 2, w * 0.5, 'rgba(20,28,38,0.85)');
  }

  // --- Brouillard -----------------------------------------------------------

  /**
   * Le masque suit le brouillard du monde : relu seulement quand le monde l'a
   * relevé, repeint seulement là où il a changé — d'abord les cases `vue` (ce
   * qui est à l'écran), puis le reste, sans dépasser FOG_BLOCS_PAR_IMAGE blocs
   * dans la même image (le premier masque excepté).
   */
  majBrouillard(vue = null) {
    const fog = this.world.fog, masque = this.fogMasque;
    if (fog.dirty) { fog.dirty = false; this.brouillardBouge = true; releverBrouillard(masque, fog); }
    if (!masque.aRepeindre) return;
    const refait = repeindreBrouillard(masque, this.fogImage.data, this.fogPeint ? FOG_BLOCS_PAR_IMAGE : Infinity, vue);
    this.fogPeint = true;
    if (refait) this.fogCtx.putImageData(this.fogImage, 0, 0, refait.x, refait.y, refait.w, refait.h);
  }

  /** Le soleil et l'ombre des nuages (js/lumiere.js), sur tout ce qui vient d'être dessiné ; pas en finesse « Légère ». */
  eclairer(view) {
    if (!this.eauVive) return;
    if (!this.lumiere) this.lumiere = new Lumiere();
    this.lumiere.poser(this.ctx, this.ctx.canvas.width, this.ctx.canvas.height, view, this.horloge || 0,
      { w: this.world.map.pixelWidth, h: this.world.map.pixelHeight });
  }

  drawFog() {
    const map = this.world.map;
    const ctx = this.ctx;
    const t = this.versToile;   // la même transformation que le monde : le brouillard reste aligné
    ctx.save();
    ctx.setTransform(t.echelle, 0, 0, t.echelle, t.x, t.y);
    ctx.imageSmoothingEnabled = true;
    const marge = FOG_MARGE * TILE;       // le masque déborde de la carte (voir FOG_MARGE)
    ctx.drawImage(this.fogCanvas, -marge, -marge, map.pixelWidth + 2 * marge, map.pixelHeight + 2 * marge);
    ctx.restore();
  }

  drawSelectionBox() {
    if (!this.selectionBox) return;
    const ctx = this.ctx;
    const b = this.selectionBox;
    const x = Math.min(b.x0, b.x1), y = Math.min(b.y0, b.y1);
    const w = Math.abs(b.x1 - b.x0), h = Math.abs(b.y1 - b.y0);
    ctx.fillStyle = 'rgba(120,200,255,0.16)';
    ctx.fillRect(x, y, w, h);
    ctx.strokeStyle = 'rgba(190,230,255,0.9)';
    ctx.lineWidth = 1.5;
    ctx.strokeRect(x, y, w, h);
  }

  // --- Minimap --------------------------------------------------------------

  initMinimap(canvas) {
    this.minimapCanvas = canvas;
    this.minimapCtx = canvas.getContext('2d');
    const map = this.world.map;
    this.minimapTerrain = document.createElement('canvas');
    this.minimapTerrain.width = map.w;
    this.minimapTerrain.height = map.h;
    this.minimapTerrainCtx = this.minimapTerrain.getContext('2d');
    this.minimapDirty = true;
  }

  renderMinimapTerrain() {
    const map = this.world.map;
    const ctx = this.minimapTerrainCtx;
    const img = ctx.createImageData(map.w, map.h);
    const data = img.data;
    // Le désert y est plus sourd que dans le monde, et le point d'or plus vif
    // qu'il ne l'était : sur un sable de la couleur du monde, l'or d'un
    // Solarien ne se voyait presque plus (écart de couleur 19 ; ici 45, comme
    // sur le sable des rivages).
    const palette = this.paysage.carte;
    for (let i = 0; i < map.w * map.h; i++) {
      const c = palette[solEn(this.sol, map, i)] || [90, 130, 70];   // le sol apparent : le désert d'un départ solarien s'y lit
      const o = i * 4;
      data[o] = c[0]; data[o + 1] = c[1]; data[o + 2] = c[2]; data[o + 3] = 255;
    }
    for (const res of map.resources.values()) {
      const o = (res.ty * map.w + res.tx) * 4;
      const c = res.type === 'wood' ? [42, 94, 47] : res.type === 'gold' ? [255, 214, 64] : [209, 67, 74];
      data[o] = c[0]; data[o + 1] = c[1]; data[o + 2] = c[2];
    }
    // Les bancs de poissons : un point clair sur l'eau.
    for (const banc of map.mer.resources.values()) {
      const o = (banc.ty * map.w + banc.tx) * 4;
      data[o] = 214; data[o + 1] = 244; data[o + 2] = 250;
    }
    ctx.putImageData(img, 0, 0);
    this.minimapDirty = false;
  }

  drawMinimap() {
    if (!this.minimapCtx) return;
    const map = this.world.map;
    const canvas = this.minimapCanvas;
    const ctx = this.minimapCtx;
    if (this.minimapDirty || map.dirty) { this.renderMinimapTerrain(); map.dirty = false; }
    const size = canvas.width;
    const scale = size / map.w;
    ctx.imageSmoothingEnabled = false;
    ctx.clearRect(0, 0, size, size);
    ctx.drawImage(this.minimapTerrain, 0, 0, size, size);

    // Le brouillard : le même masque doux que sur la carte (sans sa marge),
    // réduit sans crénelage.
    ctx.imageSmoothingEnabled = true;
    ctx.drawImage(this.fogCanvas, FOG_MARGE * FOG_K, FOG_MARGE * FOG_K, map.w * FOG_K, map.h * FOG_K, 0, 0, size, size);
    ctx.imageSmoothingEnabled = false;

    for (const e of this.world.entities) {
      if (e.dead || e.garrisonedIn || (e.isAnimal && e.playerIndex < 0)) continue;
      if (e.playerIndex !== this.world.humanIndex && !this.isEntityVisible(e)) continue;
      ctx.fillStyle = e.player.color.main;
      const s = e.kind === 'building' ? (e.def.rempart ? Math.max(1.5, scale) : Math.max(3, e.size * scale)) : Math.max(2, scale * 1.2);
      ctx.fillRect(e.x / TILE * scale - s / 2, e.y / TILE * scale - s / 2, s, s);
    }

    // Prise de positions : un losange par position, à la couleur de qui la tient —
    // toujours visible, brouillard ou non : ce sont les objectifs de la partie.
    for (const pos of this.world.positions) {
      const x = pos.x / TILE * scale, y = pos.y / TILE * scale, d = Math.max(4.5, scale * 2.2);
      ctx.beginPath(); ctx.moveTo(x, y - d); ctx.lineTo(x + d, y); ctx.lineTo(x, y + d); ctx.lineTo(x - d, y); ctx.closePath();
      ctx.fillStyle = this.couleurDePosition(pos.camp).main;
      ctx.fill();
      ctx.strokeStyle = '#fff'; ctx.lineWidth = 1.2; ctx.stroke();
    }

    // Cadre de la vue courante
    const cam = this.camera;
    const halfW = this.width / (2 * cam.zoom) / TILE * scale;
    const halfH = this.height / (2 * cam.zoom) / TILE * scale;
    ctx.strokeStyle = 'rgba(255,255,255,0.9)';
    ctx.lineWidth = 1.5;
    if (cam.tour) {   // ce que l'écran couvre au sol : un trapèze, tourné comme la vue
      ctx.beginPath();
      for (const p of cam.tour.coins()) ctx.lineTo(p.x / TILE * scale, p.y / TILE * scale);
      ctx.closePath(); ctx.stroke();
    } else ctx.strokeRect(cam.x / TILE * scale - halfW, cam.y / TILE * scale - halfH, halfW * 2, halfH * 2);
    this.reperesAlerte(ctx, scale);
  }

  /**
   * Alerte d'attaque : un repère rouge qui pulse sur la mini-carte là où l'on
   * est frappé, le temps de le trouver des yeux (`repere`, en secondes ; voir
   * FoyersAttaque, js/ui.js). Par-dessus tout le reste, cadre de la vue compris.
   */
  reperesAlerte(ctx, scale) {
    for (const a of this.alertes) {
      if (a.repere <= 0) continue;
      const x = a.x / TILE * scale, y = a.y / TILE * scale;
      const t = 1 - (a.repere % 1);          // une onde par seconde, qui s'élargit en s'effaçant
      ctx.strokeStyle = `rgba(255,59,48,${1 - t})`;
      ctx.lineWidth = 3;
      ctx.beginPath();
      ctx.arc(x, y, 5 + t * 13, 0, Math.PI * 2);
      ctx.stroke();
      // Le point lui-même, cerclé de blanc : ceux de l'adversaire sont rouges aussi.
      ctx.fillStyle = '#ff3b30';
      ctx.strokeStyle = '#fff';
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.arc(x, y, 4.5, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
    }
  }

  roundRect(x, y, w, h, r) {
    const ctx = this.ctx;
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.arcTo(x + w, y, x + w, y + h, r);
    ctx.arcTo(x + w, y + h, x, y + h, r);
    ctx.arcTo(x, y + h, x, y, r);
    ctx.arcTo(x, y, x + w, y, r);
    ctx.closePath();
  }
}
