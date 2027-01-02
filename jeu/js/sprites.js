// ---------------------------------------------------------------------------
// Les images de la carte.
//
// Tout sort de l'atelier Blender du dépôt (../atelier-blender) : bâtiments, nature, décor (ATLAS), troupes, bêtes et
// navires (TROUPES, dont les planches sont lues par modele3d.js). Le temps que les planches d'une troupe arrivent, ou
// reviennent du cache, une image d'elle au repos, dans chaque direction, tient sa place (« Planches d'attente », plus bas).
// ---------------------------------------------------------------------------

/**
 * `natif` dit de quelle couleur d'équipe est l'image d'origine ; l'autre camp est recoloré au chargement.
 */
// Fenêtre ouverte à 190° : les tuiles atlantes sont bleu pétrole (195 à 205°),
// à cheval sur l'ancienne borne de 200° — chez l'adversaire, un toit sortait
// moitié rouge, moitié bleu. Les cristaux et l'eau (180 à 187°) restent
// turquoise ; les bleus solariens (226°) étaient déjà dedans.
const batiment = (src, cellW, cellH, largeurMonde) => ({
  src, cellW, cellH, cases: 1, images: 1, largeurMonde, sol: 0.93, natif: 'bleu',
  recolorage: { teinte: [190, 255], vers: 0, satMin: 0.32 },
});
// Un bâtiment sorti de l'atelier Blender (atelier-blender/scripts/batiments.py) :
// trois pixels d'image par pixel monde, son ombre avec lui. L'ancre est le point
// de l'image qui tombe au centre de l'emprise ; monte_bat.py donne ces nombres.
const bati = (src, cellW, cellH, largeurMonde, ancreX, ancreY) => ({ ...batiment(src, cellW, cellH, largeurMonde), ancreX, ancreY });

import { TILE, UNIT_TYPES, nomDe, tailleDe } from './config.js';
import { MODELES, lirePlanches, estDuCamp } from './modele3d.js';
import { ATTENTE } from './attente-planche.js';
import { reglesDeTeinture, acierDeTeinture, teindrePixels } from './teintures.js';
import { PIECES_DECOR } from './decor-pieces.js';
import { txt, LANGUE } from './langue.js';
import { chargerImage } from './chargement.js';

/**
 * Plafond de mémoire des troupes, en mégaoctets (voir « Mémoire des
 * troupes », plus bas). Les quatorze troupes d'un camp en pèsent 160,
 * leurs copies pour l'autre camp autant : au-delà du plafond, une troupe qui
 * n'a plus d'unité en jeu est déchargée, et relue du cache quand on en reforme.
 */
export const BUDGET_TROUPES_MO = 120;
const REPOS_VARIANTE = 30;   // secondes sans être dessinée : la copie de l'autre camp est rendue
const REPOS_TROUPE = 120;    // secondes sans unité en jeu : la troupe peut être déchargée

/**
 * Où l'image d'un bâtiment se pose, en pixels monde : { x, y, l, h }. Par son
 * ancre s'il en a une ; sinon centrée, la ligne de sol sur le bord sud. Le
 * dessin et le doigt (main.js) lisent le même cadre.
 */
export function cadreBatiment(def, b) {
  const l = def.largeurMonde, h = (def.cellH / def.cellW) * l;
  if (def.ancreY === undefined) return { x: b.x - l / 2, y: (b.ty + b.size) * TILE - h * (def.sol ?? 1), l, h };
  return { x: b.x - (def.ancreX / def.cellW) * l, y: b.y - (def.ancreY / def.cellH) * h, l, h };
}

/**
 * Ce que montre un bâtiment en ce moment : { sprite, u } — l'image et l'abscisse
 * de sa case. Achevé, la sienne ; en travaux, le chantier de sa taille, une case
 * par tiers de l'ouvrage : fondations, murs et échafaudages, charpente. La ferme
 * n'a pas de murs, son champ pousse : labours, jeunes pousses, blé en herbe — à
 * chaque peuple le sien. Si l'image manque, le bâtiment se révèle peu à peu.
 */
export const PORTS = ['portEst', 'portSudEst', 'port', 'portSudOuest', 'portOuest', 'portNordOuest', 'portNord', 'portNordEst'];   // dans l'ordre des CAPS
export function dessinBatiment(b) {
  const rive = !!b.def?.rive;
  if (!b.complete && !rive) {   // (un port n'a pas de chantier dessiné, ses pontons sont dans l'eau : il se révèle peu à peu)
    const cle = b.type === 'farm' ? 'champ' : b.size >= 3 ? 'chantierGrand' : 'chantierPetit';
    const propre = charges.get(CLES_CIV[b.player.civ]?.[cle]);
    const c = propre?.pret ? propre : charges.get(cle);   // en route ou manquante : les travaux communs
    if (c && c.pret) return { sprite: c, u: Math.min(2, Math.floor(b.progressRatio * 3)) * c.def.cellW, chantier: true };
  }
  // Un port a une image par façon d'être tourné vers l'eau (b.cap, js/mer.js).
  const sprite = spriteDe(rive ? PORTS[b.cap] : b.type, b.player.civ);
  return sprite ? { sprite, u: 0, chantier: false } : null;
}

const ATLAS = {
  // Bâtiments : une seule image, dessinée sur `largeurMonde` pixels et posée par
  // son ancre au centre de l'emprise. Ils débordent de leur emprise : un palais
  // qui se lit de loin, une cour qui empiète sur les cases voisines — les unités
  // marchent dessus. Le Centre-Ville reste le plus grand. Dômes, toits et
  // bannières sont bleu franc ; la pierre est claire, l'eau et les cristaux sont
  // cyan (teinte < 190°) : seule la fenêtre du bleu bascule.
  towncenter: bati('assets/centre-ville.webp', 658, 462, 231.8, 283, 280),
  barracks: bati('assets/caserne.webp', 644, 528, 197.5, 277, 353),
  archery: bati('assets/archerie.webp', 566, 459, 179.3, 263, 300),
  stable: bati('assets/ecurie.webp', 496, 424, 163.6, 242, 261),
  siege: bati('assets/atelier-siege.webp', 549, 467, 175.7, 252, 307),
  blacksmith: bati('assets/forge.webp', 519, 411, 164.3, 257, 253),
  temple: bati('assets/temple.webp', 577, 464, 188.5, 246, 305),
  house: bati('assets/maison.webp', 351, 272, 111.1, 177, 158),
  mill: bati('assets/moulin.webp', 365, 304, 115.6, 178, 196),
  lumbercamp: bati('assets/camp-bucherons.webp', 348, 275, 110.2, 176, 164),
  miningcamp: bati('assets/camp-mineurs.webp', 338, 283, 109.3, 170, 170),
  farm: bati('assets/ferme.webp', 388, 279, 117.7, 179, 164),
  tower: bati('assets/tour-guet.webp', 419, 366, 142.5, 171, 264),
  // Les remparts (js/remparts-dessin.js) : la planche des murs, les vignettes du menu, et la tour de guet prise dans la ligne.
  mur: bati('assets/mur.webp', 436, 210, 145.3, 218, 182),
  portail: bati('assets/portail.webp', 298, 263, 99.3, 149, 233),
  remparts: { ...bati('assets/remparts.webp', 1024, 2442, 341.3, 0, 0), surDemande: true, planche: 'atlante' },
  // Le port : une image par cap (PORTS), et les poissons des bancs (16 caps, 4 battements de queue, js/rendu-mer.js).
  port: bati('assets/port.webp', 425, 382, 147.4, 210, 252),
  portSudEst: { ...bati('assets/port-sud-est.webp', 524, 405, 181.7, 264, 291), surDemande: true },
  portEst: { ...bati('assets/port-est.webp', 494, 379, 171.3, 246, 253), surDemande: true },
  portNordEst: { ...bati('assets/port-nord-est.webp', 520, 351, 180.2, 255, 180), surDemande: true },
  portNord: { ...bati('assets/port-nord.webp', 430, 331, 149.0, 212, 197), surDemande: true },
  portNordOuest: { ...bati('assets/port-nord-ouest.webp', 480, 351, 166.4, 196, 180), surDemande: true },
  portOuest: { ...bati('assets/port-ouest.webp', 433, 305, 150.1, 181, 183), surDemande: true },
  portSudOuest: { ...bati('assets/port-sud-ouest.webp', 476, 346, 165.0, 194, 232), surDemande: true },
  poissons: { src: 'assets/poissons.webp', cellW: 64, cellH: 64, cases: 16, images: 8, largeurMonde: 22, surDemande: true },
  // Les petits oiseaux du décor (js/oiseaux.js) : 16 caps ; trois espèces de 11 images. `echelle` : la case, en envergures.
  oiseaux: { src: 'assets/oiseaux.webp', cellW: 48, cellH: 48, cases: 16, images: 33, largeurMonde: 20, echelle: 1.16, surDemande: true },
  // Les travaux : trois cases chacun (voir dessinBatiment) ; ceux des Solariens, en grès, sont dans IMAGES_CIV.
  chantierGrand: { ...bati('assets/chantier-grand.webp', 526, 382, 175.3, 265, 213), cases: 3 },
  chantierPetit: { ...bati('assets/chantier-petit.webp', 374, 270, 124.7, 177, 158), cases: 3 },
  // Le champ d'une ferme qui se bâtit, même place et même échelle que la ferme.
  champ: { ...bati('assets/champ.webp', 390, 280, 118.3, 180, 166), cases: 3 },
  // La nature sort de l'atelier Blender (atelier-blender/scripts/nature.py), à
  // 2 px par pixel monde, sans couleur d'équipe, l'ombre portée dans l'image.
  // `ancreX`, `ancreY` : le pied dans la case — pas au milieu, l'ombre tombe à
  // droite. Six essences d'arbres, puis les six mêmes en seconde silhouette
  // (voir essencesArbres) : le plus haut fait trois cases.
  arbres: {
    src: 'assets/arbres.webp',
    cellW: 266, cellH: 275, cases: 12, images: 1,
    ancreX: 92, ancreY: 206, hauteurMonde: 137.5,
    // Ce que chaque case porte vraiment, [x, y, largeur, hauteur] (donné par monte.py).
    cadres: [[54, 4, 175, 231], [18, 0, 212, 247], [7, 58, 224, 189], [11, 12, 255, 254], [20, 47, 209, 211], [4, 46, 228, 227], [51, 25, 162, 210], [17, 22, 199, 230], [17, 79, 194, 178], [3, 28, 258, 247], [11, 60, 216, 202], [0, 58, 241, 213]],
  },
  // Les arbres des autres climats (js/climats.js), chacun sa planche, chargée avec lui : mêmes règles que ci-dessus, mêmes
  // cadre et lumière (atelier-blender/scripts/climats_nature.py ; cadres donnés par monte_climats.py).
  arbresTropiques: {
    src: 'assets/climats/arbres-tropiques.webp', surDemande: true,
    cellW: 291, cellH: 291, cases: 10, images: 1, ancreX: 121, ancreY: 224, hauteurMonde: 145.5,
    cadres: [[1, 0, 266, 285], [61, 9, 230, 262], [43, 104, 193, 162], [30, 61, 246, 230], [33, 64, 228, 227], [29, 20, 231, 241], [55, 30, 218, 242], [43, 116, 177, 155], [5, 66, 277, 225], [29, 76, 241, 213]],
  },
  arbresDesert: {
    src: 'assets/climats/arbres-desert.webp', surDemande: true,
    cellW: 289, cellH: 261, cases: 6, images: 1, ancreX: 113, ancreY: 194, hauteurMonde: 130.5,
    cadres: [[37, 0, 248, 248], [28, 25, 261, 236], [58, 62, 182, 182], [28, 15, 258, 245], [0, 33, 287, 228], [63, 71, 189, 171]],
  },
  arbresToundra: {
    src: 'assets/climats/arbres-toundra.webp', surDemande: true,
    cellW: 204, cellH: 221, cases: 6, images: 1, ancreX: 64, ancreY: 181, hauteurMonde: 110.5,
    cadres: [[16, 0, 170, 210], [15, 9, 165, 205], [0, 3, 204, 218], [19, 7, 162, 208], [4, 19, 170, 201], [13, 20, 174, 195]],
  },
  arbresNeige: {
    src: 'assets/climats/arbres-neige.webp', surDemande: true,
    cellW: 216, cellH: 256, cases: 6, images: 1, ancreX: 76, ancreY: 204, hauteurMonde: 128.0,
    cadres: [[0, 1, 212, 244], [30, 28, 164, 208], [7, 69, 201, 187], [1, 21, 199, 235], [25, 43, 160, 195], [8, 66, 208, 188]],
  },
  // Les arbres abattus (js/arbres-dessin.js) : souches et troncs couchés, sept écorces, sept côtés — où est chacun : troncs-planche.js.
  troncs: { src: 'assets/troncs.webp', surDemande: true },
  // Les plantes et les lianes du pouvoir des Océlans (js/rendu-jungle.js) — où est chacune : plantes-planche.js.
  jungle: { src: 'assets/jungle.webp', surDemande: true },
  // Le buisson à baies : quatre pieds différents. C'est la nourriture, il
  // faut que les baies se voient : un rien plus grand que nature.
  baies: {
    src: 'assets/baies.webp',
    cellW: 94, cellH: 75, cases: 4, images: 1,
    ancreX: 43, ancreY: 48, hauteurMonde: 41,
  },
  // Le gisement d'or : quatre amas de roche veinée, un rien plus grands que nature eux aussi.
  or: {
    src: 'assets/or.webp',
    cellW: 106, cellH: 62, cases: 4, images: 1,
    ancreX: 53, ancreY: 38, hauteurMonde: 37.5,
  },
  // Le décor de la carte : rochers, galets, touffes, roseaux, buissons,
  // fougères, agaves, nénuphars et fleurs, pièces de tailles diverses rangées
  // dans un même atlas (voir decor-pieces.js et decor.js) ; pas de couleur
  // d'équipe.
  decor: {
    src: 'assets/decor.webp',
    pieces: PIECES_DECOR,
  },
  // Le même sous la neige : rochers, galets, touffes et roseaux, aux mêmes places.
  decorNeige: { src: 'assets/climats/decor-neige.webp', pieces: PIECES_DECOR, surDemande: true },
};

const charges = new Map();
let horloge = 0;   // secondes ; tenue par entretenirMemoire, elle date le dernier dessin de l'autre camp

/**
 * Les troupes, les bêtes et la flotte, par type ; `modele` : sa clé dans MODELES (js/modele3d.js). Sur les planches,
 * l'atelier a marqué le tissu du camp : lui seul bascule chez l'adversaire. La fenêtre de teinte (`recolorage`) sert aux
 * portraits, qui n'ont pas cette marque : l'homme-poisson garde sa peau turquoise, l'Archer et l'Arbalétrier changent
 * aussi leur cape turquoise, et l'Éclaireur, au bleu plus terne, est soutenu — sinon il virait au rose mauve.
 */
const troupe = (modele, teinte = [200, 255], satMin = 0.32) => ({ modele, unite: modele, natif: 'bleu', recolorage: { teinte, vers: 0, satMin } });
const EN_3D = {
  militia: troupe('militia'), villager: troupe('villager'), spearman: troupe('spearman'), archer: troupe('archer', [178, 255]),
  crossbowman: troupe('crossbowman', [178, 255]), pavoisier: troupe('pavoisier'), frondeur: troupe('frondeur'), sapeur: troupe('sapeur'),
  scout: { ...troupe('scout'), recolorage: { teinte: [200, 255], vers: 0, satMin: 0.2, saturer: 1.6 } },
  knight: troupe('knight'), horseArcher: troupe('horseArcher'), champion: troupe('champion'), priest: troupe('priest'),
  triton: troupe('triton', [205, 255], 0.45), hydra: troupe('hydra'), ram: troupe('ram'), catapult: troupe('catapult'),
  bateauPeche: troupe('bateauPeche'), trireme: troupe('trireme'), grandNavire: troupe('grandNavire'),
  // Les bêtes n'ont pas de couleur d'équipe : un cochon capturé se reconnaît à son anneau.
  deer: { modele: 'deer', unite: 'deer', natif: 'bleu' },
  doe: { modele: 'doe', unite: 'deer', natif: 'bleu' },
  pig: { modele: 'pig', unite: 'pig', natif: 'bleu' },
};

/**
 * Ce qu'une civilisation a en propre ; tout type absent garde l'image des
 * Atlantes. Bâtiments : même emprise, même ligne de sol et même règle de
 * couleur d'équipe que le bâtiment atlante du même rôle — seule l'image change
 * (chemins en toutes lettres : le test hors ligne les lit) ; `champ` et
 * `chantier…` : les travaux, trois cases chacun. `recolorage` : la règle de
 * couleur d'équipe de ses bâtiments, si les siens la demandent. Unités : type →
 * clé de MODELES (mêmes animations que le modèle atlante du même rôle).
 */
const IMAGES_CIV = {
  solarien: {
    batiments: {
      towncenter: bati('assets/solariens/centre-ville.webp', 644, 488, 227.6, 279, 312),
      barracks: bati('assets/solariens/caserne.webp', 581, 455, 193.7, 254, 291),
      archery: bati('assets/solariens/archerie.webp', 575, 432, 187.9, 262, 274),
      stable: bati('assets/solariens/ecurie.webp', 579, 445, 193.0, 252, 286),
      siege: bati('assets/solariens/atelier-siege.webp', 577, 434, 192.3, 248, 271),
      blacksmith: bati('assets/solariens/forge.webp', 617, 440, 197.5, 270, 280),
      temple: bati('assets/solariens/temple.webp', 571, 439, 190.3, 247, 288),
      house: bati('assets/solariens/maison.webp', 384, 327, 128.0, 176, 213),
      mill: bati('assets/solariens/moulin.webp', 390, 303, 130.0, 178, 194),
      lumbercamp: bati('assets/solariens/camp-bucherons.webp', 383, 313, 127.7, 179, 205),
      miningcamp: bati('assets/solariens/camp-mineurs.webp', 338, 324, 112.7, 170, 211),
      farm: bati('assets/solariens/ferme.webp', 368, 310, 122.7, 180, 197),
      tower: bati('assets/solariens/tour-guet.webp', 388, 388, 133.2, 162, 285),
      mur: bati('assets/solariens/mur.webp', 422, 202, 140.7, 211, 175),
      portail: bati('assets/solariens/portail.webp', 284, 230, 94.7, 142, 201),
      remparts: { ...bati('assets/solariens/remparts.webp', 1024, 2243, 341.3, 0, 0), surDemande: true, planche: 'solarien' },
      port: bati('assets/solariens/port.webp', 450, 382, 156.0, 235, 252),
      portSudEst: { ...bati('assets/solariens/port-sud-est.webp', 561, 405, 194.5, 301, 291), surDemande: true },
      portEst: { ...bati('assets/solariens/port-est.webp', 532, 374, 184.4, 284, 253), surDemande: true },
      portNordEst: { ...bati('assets/solariens/port-nord-est.webp', 554, 375, 192.1, 289, 180), surDemande: true },
      portNord: { ...bati('assets/solariens/port-nord.webp', 449, 352, 155.7, 231, 197), surDemande: true },
      portNordOuest: { ...bati('assets/solariens/port-nord-ouest.webp', 525, 373, 182.0, 196, 180), surDemande: true },
      portOuest: { ...bati('assets/solariens/port-ouest.webp', 474, 339, 164.3, 181, 213), surDemande: true },
      portSudOuest: { ...bati('assets/solariens/port-sud-ouest.webp', 515, 384, 178.6, 193, 270), surDemande: true },
      champ: { ...bati('assets/solariens/champ.webp', 370, 325, 123.3, 181, 211), cases: 3 },
      chantierGrand: { ...bati('assets/solariens/chantier-grand.webp', 526, 381, 175.3, 265, 213), cases: 3 },
      chantierPetit: { ...bati('assets/solariens/chantier-petit.webp', 372, 270, 124.0, 176, 158), cases: 3 },
    },
    unites: {
      villager: 'solVillager', militia: 'solMilitia', spearman: 'solSpearman', archer: 'solArcher',
      scout: 'solScout', knight: 'solKnight', champion: 'solChampion', priest: 'solPriest',
      ram: 'solRam', catapult: 'solCatapult',
      pavoisier: 'solPavoisier', frondeur: 'solFrondeur', sapeur: 'solSapeur',
      crossbowman: 'solCrossbowman', horseArcher: 'solHorseArcher', hydra: 'solHydra',
    },
  },
  orque: {
    // Leurs toiles sont usées : le bleu y tombe jusqu'à 12 % de saturation, et rien d'autre n'est bleu chez eux.
    recolorage: { teinte: [195, 262], vers: 0, satMin: 0.12 },
    batiments: {
      towncenter: bati('assets/orques/centre-ville.webp', 623, 435, 207.7, 284, 249),
      barracks: bati('assets/orques/caserne.webp', 576, 478, 192.0, 247, 313),
      archery: bati('assets/orques/archerie.webp', 557, 427, 185.7, 255, 269),
      stable: bati('assets/orques/ecurie.webp', 567, 405, 189.0, 256, 247),
      siege: bati('assets/orques/atelier-siege.webp', 577, 356, 192.3, 255, 196),
      blacksmith: bati('assets/orques/forge.webp', 546, 378, 182.0, 238, 224),
      temple: bati('assets/orques/temple.webp', 558, 370, 186.0, 253, 211),
      house: bati('assets/orques/maison.webp', 341, 261, 113.7, 161, 154),
      mill: bati('assets/orques/moulin.webp', 351, 285, 117.0, 178, 175),
      lumbercamp: bati('assets/orques/camp-bucherons.webp', 341, 256, 113.7, 168, 148),
      miningcamp: bati('assets/orques/camp-mineurs.webp', 356, 248, 118.7, 175, 140),
      farm: bati('assets/orques/ferme.webp', 346, 232, 115.3, 173, 118),
      tower: bati('assets/orques/tour-guet.webp', 358, 399, 119.3, 162, 286),
      mur: bati('assets/orques/mur.webp', 450, 212, 150.0, 225, 178),
      portail: bati('assets/orques/portail.webp', 312, 251, 104.0, 156, 215),
      remparts: { ...bati('assets/orques/remparts.webp', 1024, 2446, 341.3, 0, 0), surDemande: true, planche: 'orque' },
      port: bati('assets/orques/port.webp', 429, 387, 143.0, 207, 256),
      portSudEst: { ...bati('assets/orques/port-sud-est.webp', 523, 410, 174.3, 259, 296), surDemande: true },
      portEst: { ...bati('assets/orques/port-est.webp', 482, 382, 160.7, 235, 259), surDemande: true },
      portNordEst: { ...bati('assets/orques/port-nord-est.webp', 525, 355, 175.0, 261, 180), surDemande: true },
      portNord: { ...bati('assets/orques/port-nord.webp', 434, 333, 144.7, 216, 196), surDemande: true },
      portNordOuest: { ...bati('assets/orques/port-nord-ouest.webp', 490, 357, 163.3, 199, 180), surDemande: true },
      portOuest: { ...bati('assets/orques/port-ouest.webp', 443, 314, 147.7, 183, 193), surDemande: true },
      portSudOuest: { ...bati('assets/orques/port-sud-ouest.webp', 492, 352, 164.0, 194, 238), surDemande: true },
      champ: { ...bati('assets/orques/champ.webp', 348, 234, 116.0, 174, 120), cases: 3 },
      chantierGrand: { ...bati('assets/orques/chantier-grand.webp', 536, 358, 178.7, 269, 182), cases: 3 },
      chantierPetit: { ...bati('assets/orques/chantier-petit.webp', 326, 238, 108.7, 181, 125), cases: 3 },
    },
    unites: {
      villager: 'orcVillager', militia: 'orcMilitia', spearman: 'orcSpearman', archer: 'orcArcher',
      scout: 'orcScout', knight: 'orcKnight', champion: 'orcChampion', priest: 'orcPriest',
      ram: 'orcRam', catapult: 'orcCatapult', pavoisier: 'orcPavoisier', frondeur: 'orcFrondeur',
      sapeur: 'orcSapeur', crossbowman: 'orcCrossbowman', horseArcher: 'orcHorseArcher', hydra: 'orcHydra',
    },
  },
  mage: {
    // Entre les cristaux (moins de 208°) et les toits violets (plus de 250°) : seules les tentures changent de camp.
    recolorage: { teinte: [209, 247], vers: 0, satMin: 0.32 },
    batiments: {
      towncenter: bati('assets/mages/centre-ville.webp', 594, 640, 198.0, 275, 463),
      barracks: bati('assets/mages/caserne.webp', 599, 514, 199.7, 257, 351),
      archery: bati('assets/mages/archerie.webp', 547, 486, 182.3, 240, 322),
      stable: bati('assets/mages/ecurie.webp', 540, 436, 180.0, 255, 268),
      siege: bati('assets/mages/atelier-siege.webp', 562, 387, 187.3, 255, 228),
      blacksmith: bati('assets/mages/forge.webp', 526, 437, 175.3, 238, 268),
      temple: bati('assets/mages/temple.webp', 562, 478, 187.3, 248, 312),
      house: bati('assets/mages/maison.webp', 345, 293, 115.0, 165, 180),
      mill: bati('assets/mages/moulin.webp', 357, 350, 119.0, 162, 242),
      lumbercamp: bati('assets/mages/camp-bucherons.webp', 368, 283, 122.7, 161, 180),
      miningcamp: bati('assets/mages/camp-mineurs.webp', 328, 283, 109.3, 161, 174),
      farm: bati('assets/mages/ferme.webp', 341, 276, 113.7, 174, 162),
      tower: bati('assets/mages/tour-guet.webp', 356, 345, 118.7, 176, 232),
      mur: bati('assets/mages/mur.webp', 436, 238, 145.3, 218, 210),
      portail: bati('assets/mages/portail.webp', 303, 271, 101.0, 151, 242),
      remparts: { ...bati('assets/mages/remparts.webp', 1024, 2457, 341.3, 0, 0), surDemande: true, planche: 'mage' },
      port: bati('assets/mages/port.webp', 439, 386, 146.3, 217, 255),
      portSudEst: { ...bati('assets/mages/port-sud-est.webp', 542, 406, 180.7, 278, 292), surDemande: true },
      portEst: { ...bati('assets/mages/port-est.webp', 519, 371, 173.0, 272, 254), surDemande: true },
      portNordEst: { ...bati('assets/mages/port-nord-est.webp', 533, 357, 177.7, 269, 180), surDemande: true },
      portNord: { ...bati('assets/mages/port-nord.webp', 430, 344, 143.3, 207, 197), surDemande: true },
      portNordOuest: { ...bati('assets/mages/port-nord-ouest.webp', 504, 365, 168.0, 199, 180), surDemande: true },
      portOuest: { ...bati('assets/mages/port-ouest.webp', 465, 325, 155.0, 183, 205), surDemande: true },
      portSudOuest: { ...bati('assets/mages/port-sud-ouest.webp', 503, 368, 167.7, 194, 254), surDemande: true },
      champ: { ...bati('assets/mages/champ.webp', 350, 272, 116.7, 176, 162), cases: 3 },
      chantierGrand: { ...bati('assets/mages/chantier-grand.webp', 526, 382, 175.3, 265, 213), cases: 3 },
      chantierPetit: { ...bati('assets/mages/chantier-petit.webp', 373, 270, 124.3, 176, 158), cases: 3 },
    },
    unites: {
      villager: 'magVillager', militia: 'magMilitia', spearman: 'magSpearman', archer: 'magArcher',
      scout: 'magScout', knight: 'magKnight', champion: 'magChampion', priest: 'magPriest',
      ram: 'magRam', catapult: 'magCatapult', pavoisier: 'magPavoisier', frondeur: 'magFrondeur',
      sapeur: 'magSapeur', crossbowman: 'magCrossbowman', horseArcher: 'magHorseArcher', hydra: 'magHydra',
    },
  },
  boreen: {
    batiments: {
      towncenter: bati('assets/boreens/centre-ville.webp', 637, 565, 212.3, 278, 379),
      barracks: bati('assets/boreens/caserne.webp', 622, 489, 207.3, 239, 320),
      archery: bati('assets/boreens/archerie.webp', 562, 425, 187.3, 248, 260),
      stable: bati('assets/boreens/ecurie.webp', 595, 509, 198.3, 251, 349),
      siege: bati('assets/boreens/atelier-siege.webp', 570, 439, 190.0, 256, 280),
      blacksmith: bati('assets/boreens/forge.webp', 630, 458, 210.0, 248, 298),
      temple: bati('assets/boreens/temple.webp', 625, 503, 208.3, 242, 342),
      house: bati('assets/boreens/maison.webp', 440, 349, 146.7, 175, 234),
      mill: bati('assets/boreens/moulin.webp', 374, 335, 124.7, 174, 231),
      lumbercamp: bati('assets/boreens/camp-bucherons.webp', 438, 320, 146.0, 177, 207),
      miningcamp: bati('assets/boreens/camp-mineurs.webp', 394, 337, 131.3, 177, 223),
      farm: bati('assets/boreens/ferme.webp', 366, 344, 122.0, 163, 225),
      tower: bati('assets/boreens/tour-guet.webp', 446, 464, 148.7, 177, 354),
      mur: bati('assets/boreens/mur.webp', 450, 212, 150.0, 225, 174),
      portail: bati('assets/boreens/portail.webp', 318, 265, 106.0, 159, 232),
      remparts: { ...bati('assets/boreens/remparts.webp', 1024, 2704, 341.3, 0, 0), surDemande: true, planche: 'boreen' },
      port: bati('assets/boreens/port.webp', 464, 363, 154.7, 204, 232),
      portSudEst: { ...bati('assets/boreens/port-sud-est.webp', 561, 393, 187.0, 260, 279), surDemande: true },
      portEst: { ...bati('assets/boreens/port-est.webp', 539, 362, 179.7, 256, 236), surDemande: true },
      portNordEst: { ...bati('assets/boreens/port-nord-est.webp', 558, 379, 186.0, 256, 208), surDemande: true },
      portNord: { ...bati('assets/boreens/port-nord.webp', 467, 364, 155.7, 207, 224), surDemande: true },
      portNordOuest: { ...bati('assets/boreens/port-nord-ouest.webp', 465, 379, 155.0, 195, 208), surDemande: true },
      portOuest: { ...bati('assets/boreens/port-ouest.webp', 441, 315, 147.0, 179, 191), surDemande: true },
      portSudOuest: { ...bati('assets/boreens/port-sud-ouest.webp', 492, 346, 164.0, 195, 232), surDemande: true },
      champ: { ...bati('assets/boreens/champ.webp', 374, 256, 124.7, 169, 147), cases: 3 },
      chantierGrand: { ...bati('assets/boreens/chantier-grand.webp', 527, 372, 175.7, 240, 224), cases: 3 },
      chantierPetit: { ...bati('assets/boreens/chantier-petit.webp', 337, 268, 112.3, 160, 166), cases: 3 },
    },
    unites: {
      villager: 'norVillager', militia: 'norMilitia', spearman: 'norSpearman', archer: 'norArcher',
      crossbowman: 'norCrossbowman', horseArcher: 'norHorseArcher', scout: 'norScout', knight: 'norKnight',
      champion: 'norChampion', priest: 'norPriest', ram: 'norRam', catapult: 'norCatapult',
      pavoisier: 'norPavoisier', frondeur: 'norFrondeur', sapeur: 'norSapeur', hydra: 'norHydra',
      bateauPeche: 'norBateauPeche', trireme: 'norTrireme', grandNavire: 'norGrandNavire',
    },
  },
  mort: {
    batiments: {
      towncenter: bati('assets/morts/centre-ville.webp', 553, 465, 184.3, 246, 307),
      barracks: bati('assets/morts/caserne.webp', 523, 425, 174.3, 246, 258),
      archery: bati('assets/morts/archerie.webp', 563, 443, 187.7, 267, 283),
      stable: bati('assets/morts/ecurie.webp', 535, 417, 178.3, 263, 256),
      siege: bati('assets/morts/atelier-siege.webp', 517, 407, 172.3, 244, 243),
      blacksmith: bati('assets/morts/forge.webp', 458, 345, 152.7, 222, 213),
      temple: bati('assets/morts/temple.webp', 542, 463, 180.7, 248, 293),
      house: bati('assets/morts/maison.webp', 366, 297, 122.0, 164, 192),
      mill: bati('assets/morts/moulin.webp', 385, 335, 128.3, 178, 217),
      lumbercamp: bati('assets/morts/camp-bucherons.webp', 375, 302, 125.0, 178, 199),
      miningcamp: bati('assets/morts/camp-mineurs.webp', 398, 295, 132.7, 178, 181),
      farm: bati('assets/morts/ferme.webp', 373, 304, 124.3, 175, 182),
      tower: bati('assets/morts/tour-guet.webp', 359, 373, 119.7, 156, 278),
      mur: bati('assets/morts/mur.webp', 440, 244, 146.7, 220, 210),
      portail: bati('assets/morts/portail.webp', 308, 230, 102.7, 154, 197),
      remparts: { ...bati('assets/morts/remparts.webp', 1024, 2548, 341.3, 0, 0), surDemande: true, planche: 'mort' },
      port: bati('assets/morts/port.webp', 449, 361, 149.7, 232, 227),
      portSudEst: { ...bati('assets/morts/port-sud-est.webp', 521, 381, 173.7, 266, 258), surDemande: true },
      portEst: { ...bati('assets/morts/port-est.webp', 478, 351, 159.3, 243, 222), surDemande: true },
      portNordEst: { ...bati('assets/morts/port-nord-est.webp', 543, 393, 181.0, 287, 206), surDemande: true },
      portNord: { ...bati('assets/morts/port-nord.webp', 441, 365, 147.0, 221, 222), surDemande: true },
      portNordOuest: { ...bati('assets/morts/port-nord-ouest.webp', 496, 393, 165.3, 205, 205), surDemande: true },
      portOuest: { ...bati('assets/morts/port-ouest.webp', 497, 317, 165.7, 184, 193), surDemande: true },
      portSudOuest: { ...bati('assets/morts/port-sud-ouest.webp', 527, 364, 175.7, 206, 242), surDemande: true },
      champ: { ...bati('assets/morts/champ.webp', 380, 263, 126.7, 182, 139), cases: 3 },
      chantierGrand: { ...bati('assets/morts/chantier-grand.webp', 510, 372, 170.0, 252, 214), cases: 3 },
      chantierPetit: { ...bati('assets/morts/chantier-petit.webp', 349, 263, 116.3, 168, 151), cases: 3 },
    },
    unites: {
      villager: 'morVillager', militia: 'morMilitia', spearman: 'morSpearman', archer: 'morArcher',
      crossbowman: 'morCrossbowman', horseArcher: 'morHorseArcher', scout: 'morScout', knight: 'morKnight',
      champion: 'morChampion', priest: 'morPriest', ram: 'morRam', catapult: 'morCatapult',
      pavoisier: 'morPavoisier', frondeur: 'morFrondeur', sapeur: 'morSapeur', hydra: 'morHydra',
      bateauPeche: 'morBateauPeche', trireme: 'morTrireme', grandNavire: 'morGrandNavire',
    },
  },
  samourai: {
    // Leurs bannières ont le bleu profond de l’indigo : tourné tel quel, il donnait un bordeaux.
    recolorage: { teinte: [200, 255], vers: 0, satMin: 0.32, saturer: 1.5 },
    batiments: {
      towncenter: bati('assets/samourais/centre-ville.webp', 536, 529, 178.7, 239, 377),
      barracks: bati('assets/samourais/caserne.webp', 552, 420, 184.0, 227, 269),
      archery: bati('assets/samourais/archerie.webp', 570, 394, 190.0, 221, 252),
      stable: bati('assets/samourais/ecurie.webp', 557, 404, 185.7, 233, 265),
      siege: bati('assets/samourais/atelier-siege.webp', 530, 398, 176.7, 235, 257),
      blacksmith: bati('assets/samourais/forge.webp', 422, 340, 140.7, 202, 213),
      temple: bati('assets/samourais/temple.webp', 520, 415, 173.3, 224, 270),
      house: bati('assets/samourais/maison.webp', 348, 301, 116.0, 172, 202),
      mill: bati('assets/samourais/moulin.webp', 376, 310, 125.3, 169, 210),
      lumbercamp: bati('assets/samourais/camp-bucherons.webp', 379, 302, 126.3, 168, 196),
      miningcamp: bati('assets/samourais/camp-mineurs.webp', 377, 294, 125.7, 159, 192),
      farm: bati('assets/samourais/ferme.webp', 353, 281, 117.7, 162, 177),
      tower: bati('assets/samourais/tour-guet.webp', 366, 355, 122.0, 145, 270),
      mur: bati('assets/samourais/mur.webp', 450, 204, 150.0, 225, 174),
      portail: bati('assets/samourais/portail.webp', 321, 242, 107.0, 160, 210),
      remparts: { ...bati('assets/samourais/remparts.webp', 1024, 2598, 341.3, 0, 0), surDemande: true, planche: 'samourai' },
      port: bati('assets/samourais/port.webp', 453, 390, 151.0, 216, 258),
      portSudEst: { ...bati('assets/samourais/port-sud-est.webp', 530, 431, 176.7, 263, 305), surDemande: true },
      portEst: { ...bati('assets/samourais/port-est.webp', 469, 388, 156.3, 233, 260), surDemande: true },
      portNordEst: { ...bati('assets/samourais/port-nord-est.webp', 532, 396, 177.3, 265, 213), surDemande: true },
      portNord: { ...bati('assets/samourais/port-nord.webp', 452, 357, 150.7, 216, 222), surDemande: true },
      portNordOuest: { ...bati('assets/samourais/port-nord-ouest.webp', 513, 393, 171.0, 207, 213), surDemande: true },
      portOuest: { ...bati('assets/samourais/port-ouest.webp', 465, 345, 155.0, 181, 225), surDemande: true },
      portSudOuest: { ...bati('assets/samourais/port-sud-ouest.webp', 526, 398, 175.3, 207, 272), surDemande: true },
      champ: { ...bati('assets/samourais/champ.webp', 367, 250, 122.3, 174, 145), cases: 3 },
      chantierGrand: { ...bati('assets/samourais/chantier-grand.webp', 486, 366, 162.0, 242, 213), cases: 3 },
      chantierPetit: { ...bati('assets/samourais/chantier-petit.webp', 336, 254, 112.0, 163, 150), cases: 3 },
    },
    unites: {
      villager: 'samVillager', militia: 'samMilitia', spearman: 'samSpearman', archer: 'samArcher',
      crossbowman: 'samCrossbowman', horseArcher: 'samHorseArcher', scout: 'samScout', knight: 'samKnight',
      champion: 'samChampion', priest: 'samPriest', ram: 'samRam', catapult: 'samCatapult',
      pavoisier: 'samPavoisier', frondeur: 'samFrondeur', sapeur: 'samSapeur', hydra: 'samHydra',
      bateauPeche: 'samBateauPeche', trireme: 'samTrireme', grandNavire: 'samGrandNavire',
    },
  },
  ocelan: {
    // Leurs bannières ont un bleu profond : tourné tel quel, il donnait un bordeaux.
    recolorage: { teinte: [200, 255], vers: 0, satMin: 0.32, saturer: 1.5 },
    batiments: {
      towncenter: bati('assets/ocelans/centre-ville.webp', 512, 438, 170.7, 247, 284),
      barracks: bati('assets/ocelans/caserne.webp', 548, 381, 182.7, 233, 238),
      archery: bati('assets/ocelans/archerie.webp', 512, 385, 170.7, 223, 243),
      stable: bati('assets/ocelans/ecurie.webp', 535, 361, 178.3, 235, 221),
      siege: bati('assets/ocelans/atelier-siege.webp', 539, 387, 179.7, 230, 235),
      blacksmith: bati('assets/ocelans/forge.webp', 468, 362, 156.0, 204, 252),
      temple: bati('assets/ocelans/temple.webp', 559, 418, 186.3, 235, 271),
      house: bati('assets/ocelans/maison.webp', 377, 283, 125.7, 166, 182),
      mill: bati('assets/ocelans/moulin.webp', 368, 306, 122.7, 152, 198),
      lumbercamp: bati('assets/ocelans/camp-bucherons.webp', 369, 264, 123.0, 157, 165),
      miningcamp: bati('assets/ocelans/camp-mineurs.webp', 351, 277, 117.0, 152, 173),
      farm: bati('assets/ocelans/ferme.webp', 358, 291, 119.3, 173, 189),
      tower: bati('assets/ocelans/tour-guet.webp', 354, 338, 118.0, 135, 249),
      mur: bati('assets/ocelans/mur.webp', 450, 218, 150.0, 225, 184),
      portail: bati('assets/ocelans/portail.webp', 317, 242, 105.7, 158, 204),
      remparts: { ...bati('assets/ocelans/remparts.webp', 1024, 2309, 341.3, 0, 0), surDemande: true, planche: 'ocelan' },
      port: bati('assets/ocelans/port.webp', 466, 361, 155.3, 239, 229),
      portSudEst: { ...bati('assets/ocelans/port-sud-est.webp', 538, 362, 179.3, 274, 240), surDemande: true },
      portEst: { ...bati('assets/ocelans/port-est.webp', 482, 333, 160.7, 238, 198), surDemande: true },
      portNordEst: { ...bati('assets/ocelans/port-nord-est.webp', 553, 409, 184.3, 289, 219), surDemande: true },
      portNord: { ...bati('assets/ocelans/port-nord.webp', 450, 374, 150.0, 216, 234), surDemande: true },
      portNordOuest: { ...bati('assets/ocelans/port-nord-ouest.webp', 495, 415, 165.0, 202, 219), surDemande: true },
      portOuest: { ...bati('assets/ocelans/port-ouest.webp', 473, 322, 157.7, 180, 198), surDemande: true },
      portSudOuest: { ...bati('assets/ocelans/port-sud-ouest.webp', 518, 368, 172.7, 202, 246), surDemande: true },
      champ: { ...bati('assets/ocelans/champ.webp', 360, 295, 120.0, 174, 189), cases: 3 },
      chantierGrand: { ...bati('assets/ocelans/chantier-grand.webp', 458, 346, 152.7, 230, 192), cases: 3 },
      chantierPetit: { ...bati('assets/ocelans/chantier-petit.webp', 319, 250, 106.3, 160, 141), cases: 3 },
    },
    unites: {
      villager: 'junVillager', militia: 'junMilitia', spearman: 'junSpearman', archer: 'junArcher',
      crossbowman: 'junCrossbowman', horseArcher: 'junHorseArcher', scout: 'junScout', knight: 'junKnight',
      champion: 'junChampion', priest: 'junPriest', ram: 'junRam', catapult: 'junCatapult',
      pavoisier: 'junPavoisier', frondeur: 'junFrondeur', sapeur: 'junSapeur', hydra: 'junHydra',
      bateauPeche: 'junBateauPeche', trireme: 'junTrireme', grandNavire: 'junGrandNavire',
    },
  },
};
/** civ → type → clé d'atlas. Table fixe : aucune chaîne fabriquée à chaque image dessinée. */
const CLES_CIV = {};
for (const [civ, c] of Object.entries(IMAGES_CIV)) {
  const cles = CLES_CIV[civ] = {};
  for (const [type, def] of Object.entries(c.batiments)) {
    cles[type] = `${type}@${civ}`;
    ATLAS[cles[type]] = { ...def, ...(c.recolorage && { recolorage: c.recolorage }), civ };
  }
  for (const [type, modele] of Object.entries(c.unites)) {
    cles[type] = `${type}@${civ}`;
    EN_3D[cles[type]] = { ...EN_3D[type], modele, civ };
  }
}
/** La fiche propre à cette civilisation pour ce type, ou null (image atlante). Pure : sert aux tests sans navigateur. */
export function ficheCiv(type, civ) {
  const cle = CLES_CIV[civ]?.[type];
  return cle ? (ATLAS[cle] || EN_3D[cle]) : null;
}

function versHSL(r, g, b) {
  const max = Math.max(r, g, b) / 255, min = Math.min(r, g, b) / 255;
  const l = (max + min) / 2;
  if (max === min) return [0, 0, l];
  const d = max - min;
  const s = l > 0.5 ? d / (2 - max - min) : d / (max + min);
  const R = r / 255, G = g / 255, B = b / 255;
  let h;
  if (max === R) h = ((G - B) / d + (G < B ? 6 : 0)) / 6;
  else if (max === G) h = ((B - R) / d + 2) / 6;
  else h = ((R - G) / d + 4) / 6;
  return [h, s, l];
}

function versRGB(h, s, l) {
  if (s === 0) { const v = Math.round(l * 255); return [v, v, v]; }
  const q = l < 0.5 ? l * (1 + s) : l + s - l * s;
  const p = 2 * l - q;
  const canal = (t) => {
    if (t < 0) t += 1;
    if (t > 1) t -= 1;
    if (t < 1 / 6) return p + (q - p) * 6 * t;
    if (t < 1 / 2) return q;
    if (t < 2 / 3) return p + (q - p) * (2 / 3 - t) * 6;
    return p;
  };
  return [Math.round(canal(h + 1 / 3) * 255), Math.round(canal(h) * 255), Math.round(canal(h - 1 / 3) * 255)];
}

function copie(image, l, h) {
  const canvas = document.createElement('canvas');
  canvas.width = l; canvas.height = h;
  const ctx = canvas.getContext('2d');
  ctx.imageSmoothingEnabled = false;
  ctx.drawImage(image, 0, 0);
  return { canvas, ctx };
}

/**
 * Échange rouge et bleu sur les pixels à dominante bleue. C'est la règle la
 * moins chère, et elle convient à une illustration où le bleu couvre une
 * grande surface peinte sans acier bleuté alentour.
 */
function echangeCanaux(image, l, h) {
  const { canvas, ctx } = copie(image, l, h);
  try {
    const data = ctx.getImageData(0, 0, l, h);
    const p = data.data;
    for (let i = 0; i < p.length; i += 4) {
      if (p[i + 3] === 0) continue;
      if (p[i + 2] > p[i] + 18) {
        const bleu = p[i + 2];
        p[i] = Math.min(255, bleu + 30);
        p[i + 1] = Math.round(p[i + 1] * 0.55);
        p[i + 2] = Math.round(bleu * 0.28);
      }
    }
    ctx.putImageData(data, 0, 0);
  } catch { /* canvas verrouillé : le camp gardera sa couleur d'origine */ }
  return canvas;
}

/**
 * Bascule une FENÊTRE DE TEINTE vers une autre, en gardant saturation et
 * luminosité. C'est ce qu'il faut dès que la couleur d'équipe voisine une
 * matière de teinte proche : l'acier bleuté à côté d'un bouclier bleu, la peau
 * et le cuir à côté d'un tabard rouge. Un échange de canaux les emporterait
 * avec ; une fenêtre étroite les épargne.
 *
 * `teinte` est un intervalle en degrés, qui peut passer par 0 (338 → 14).
 */
function rotationTeinte(image, l, h, regle) {
  const { canvas, ctx } = copie(image, l, h);
  const [a, b] = regle.teinte;
  const cible = regle.vers / 360;
  const satMin = regle.satMin ?? 0.3;
  const lumMax = regle.lumMax ?? 1;
  const saturer = regle.saturer ?? 1;   // un bleu terne devient un rouge qui se lit
  const dedans = a <= b
    ? (d) => d >= a && d <= b
    : (d) => d >= a || d <= b;      // fenêtre à cheval sur 0°
  try {
    const data = ctx.getImageData(0, 0, l, h);
    const p = data.data;
    for (let i = 0; i < p.length; i += 4) {
      if (p[i + 3] === 0) continue;
      const [teinte, sat, lum] = versHSL(p[i], p[i + 1], p[i + 2]);
      if (sat <= satMin || lum >= lumMax || !dedans(teinte * 360)) continue;
      const [r, g, bl] = versRGB(cible, Math.min(1, sat * saturer), lum);
      p[i] = r; p[i + 1] = g; p[i + 2] = bl;
    }
    ctx.putImageData(data, 0, 0);
  } catch { /* idem */ }
  return canvas;
}

/**
 * Variante d'équipe : l'image d'origine sert un camp, l'autre est recalculée.
 * Sans règle (végétation), les deux camps partagent l'image. Sert aussi à la
 * texture d'un modèle 3D, recolorée selon la règle de son atlas.
 */
export function recolorer(def, image, l, h) {
  if (!def.recolorage) return image;
  return def.recolorage === 'echange'
    ? echangeCanaux(image, l, h)
    : rotationTeinte(image, l, h, def.recolorage);
}

/**
 * Le portrait d'une unité ADVERSE : la même image, la fenêtre de teinte de son
 * camp basculée — la règle de son modèle 3D, celle des troupes à l'écran. Un
 * filtre de teinte sur toute l'image, lui, verdissait la peau et le bois.
 * Rend une toile, gardée pour la fois suivante, ou null (pas de règle connue,
 * image illisible) : l'appelant garde alors le filtre.
 */
const portraitsAdverses = new Map();
export function portraitAdverse(type, image) {
  // Une toile par IMAGE : le portrait d'une autre civilisation a la sienne.
  const cle = image.getAttribute('src') || type;
  if (portraitsAdverses.has(cle)) return portraitsAdverses.get(cle);
  const d = EN_3D[type];
  let toile = null;
  if (d && d.recolorage && d.recolorage !== 'echange' && image.naturalWidth) {
    try {
      toile = rotationTeinte(image, image.naturalWidth, image.naturalHeight, d.recolorage);
      toile.getContext('2d').getImageData(0, 0, 1, 1);   // illisible : rotationTeinte l'a rendue sans la teinter
    } catch { toile = null; }
  }
  portraitsAdverses.set(cle, toile);
  return toile;
}

/**
 * La planche de l'autre camp : seuls les pixels que l'atelier a marqués
 * (estDuCamp) changent de teinte. Un acier bleuté voisin n'est pas marqué, il
 * ne bouge pas.
 */
function teinterEquipe(d, canvas) {
  const regle = d.recolorage;
  const l = canvas.width, h = canvas.height;
  let toile = null;
  try {
    // Safari peut refuser une toile de plus quand son budget est plein
    // (getContext rend alors null) : tout se passe dans le try.
    const c = copie(canvas, l, h);
    toile = c.canvas;
    const data = c.ctx.getImageData(0, 0, l, h);
    const p = data.data;
    for (let i = 0; i < p.length; i += 4) {
      if (!estDuCamp(p[i + 3])) continue;
      if (regle === 'echange') {
        const bleu = p[i + 2];
        p[i] = Math.min(255, bleu + 30);
        p[i + 1] = Math.round(p[i + 1] * 0.55);
        p[i + 2] = Math.round(bleu * 0.28);
      } else {
        const [, sat, lum] = versHSL(p[i], p[i + 1], p[i + 2]);
        const [r, g, b] = versRGB(regle.vers / 360, sat, lum);
        p[i] = r; p[i + 1] = g; p[i + 2] = b;
      }
    }
    c.ctx.putImageData(data, 0, 0);
    return toile;
  } catch {
    // Toile refusée ou illisible : ce camp garde l'atlas d'origine (le socle
    // de couleur, sous l'unité, dit toujours à qui elle est).
    if (toile) toile.width = toile.height = 0;
    return canvas;
  }
}

/**
 * La planche d'une troupe du joueur, dans la matière d'une teinture
 * (js/teintures.js) : une copie où l'or change de matière et où le tissu du
 * camp ne bouge pas. `null` quand ce modèle ne se teint pas ; l'atlas
 * d'origine quand la copie est refusée (mémoire) — la troupe reste alors
 * comme elle est, sans erreur.
 */
function teindre(d, canvas, teinture) {
  const regles = reglesDeTeinture(teinture, d.modele), acier = acierDeTeinture(teinture, d.modele);
  if (!regles.length && !acier) return null;
  const l = canvas.width, h = canvas.height;
  let toile = null;
  try {
    const c = copie(canvas, l, h);
    toile = c.canvas;
    const data = c.ctx.getImageData(0, 0, l, h);
    teindrePixels(data.data, regles, acier);
    c.ctx.putImageData(data, 0, 0);
    return toile;
  } catch {
    if (toile) toile.width = toile.height = 0;
    return canvas;
  }
}

/**
 * Les camps d'une planche. Celui d'origine est l'atlas lui-même ; l'autre ne
 * se fabrique qu'au premier dessin d'une unité de ce camp — une partie où seul
 * le joueur forme des Hydres ne garde pas en mémoire des Hydres rouges que
 * personne ne verra. `teinte(id)` : la copie teinte des troupes du joueur,
 * fabriquée et rendue de la même façon (une seule teinture à la fois).
 */
function variantesEquipe(d, canvas) {
  let autre = null, vu = 0;
  // La copie teinte : `teintAMoi` dit si c'est une toile à nous (à vider en la rendant) ou, faute de
  // teinture pour ce modèle ou de mémoire pour la copie, l'atlas du camp lui-même.
  let teint = null, teintAMoi = false, matiere = null, vuTeint = 0;
  // Fabriqué au premier dessin, donc PENDANT le rendu : rien ne doit en sortir
  // qui arrêterait la boucle du jeu. L'échec est retenu (pas de nouvel essai
  // à chaque image).
  const faire = () => {
    vu = horloge;
    if (!autre) {
      try { autre = teinterEquipe(d, canvas); } catch { autre = canvas; }
    }
    return autre;
  };
  // (Les troupes du joueur sont bleues : l'atlas d'origine, ou sa copie quand le modèle est peint en rouge.)
  const duJoueur = () => (!d.recolorage || d.natif === 'bleu' ? canvas : faire());
  const lacherTeint = () => {
    if (teint && teintAMoi) teint.width = teint.height = 0;
    teint = null; teintAMoi = false;
  };
  /** L'atlas des troupes du joueur dans cette teinture ; pour un modèle qui ne se teint pas, celui de son camp. */
  const teinte = (id) => {
    const base = duJoueur();
    if (matiere !== id) { lacherTeint(); matiere = id; }
    vuTeint = horloge;
    if (!teint) {
      let copieTeinte = null;
      try { copieTeinte = teindre(d, base, id); } catch { copieTeinte = null; }
      teintAMoi = !!copieTeinte && copieTeinte !== base;
      teint = copieTeinte || base;
    }
    return teintAMoi ? teint : base;
  };
  // Rend les copies qui n'ont pas été dessinées depuis `avant` : elles se
  // referont au dessin suivant. JAMAIS la toile d'origine — celle qu'une
  // copie refusée laisse à sa place : on l'oublie seulement, et le prochain
  // dessin retentera.
  const rendre = (avant = Infinity) => {
    if (teint && vuTeint <= avant) { lacherTeint(); matiere = null; }
    if (autre && vu <= avant) {
      if (autre !== canvas) autre.width = autre.height = 0;
      autre = null;
    }
  };
  const poids = () => (autre && autre !== canvas ? octetsDe(autre) : 0) + (teintAMoi ? octetsDe(teint) : 0);
  if (!d.recolorage) return { bleu: canvas, rouge: canvas, teinte, rendre, poids };
  return d.natif === 'bleu'
    ? { bleu: canvas, get rouge() { return faire(); }, teinte, rendre, poids }
    : { rouge: canvas, get bleu() { return faire(); }, teinte, rendre, poids };
}

/**
 * Une troupe, à l'échelle du jeu (TAILLE_TROUPES, TAILLE_NAVIRES) : sa hauteur, sa foulée et son ombre ensemble,
 * pour que ses pieds ne glissent pas.
 */
function aLEchelle(fiche, k) {
  const clips = {};
  for (const [nom, c] of Object.entries(fiche.clips)) clips[nom] = { ...c, hauteurMonde: c.hauteurMonde * k, ...(c.cycle ? { cycle: c.cycle * k } : {}) };
  return { cycle: fiche.cycle * k, clips, ombre: fiche.ombre ? { ...fiche.ombre, densite: fiche.ombre.densite / k } : null };
}

/**
 * Charge les planches d'une troupe, une seule fois. Chaque geste a la sienne
 * (ses colonnes par direction, son ancre : voir modele3d.js), recolorée pour
 * l'autre camp. La fiche de la marche reste au premier niveau pour ce qui ne
 * demande que la hauteur ; Renderer.poserImage3D lit ces planches.
 */
function chargerModele(cle) {
  const d = EN_3D[cle];
  // `vu` : la dernière fois qu'une unité de cette troupe était en jeu (voir entretenirMemoire).
  const entree = { def: null, pret: false, vu: horloge };
  const retour = decharges.has(cle);   // déchargée plus tôt : elle revient du cache
  charges.set(cle, entree);
  const unite = UNIT_TYPES[d.unite];
  const raisonDe = (erreur) => String((erreur && erreur.message) || erreur).slice(0, 140);
  // (Un fichier n'est pas arrivé : son image d'attente reste, le temps qu'on le redemande.)
  const enPanne = (erreur) => { entree.absent = true; entree.raison = raisonDe(erreur); };
  lirePlanches(d.modele, enPanne)
    .then((fiche) => {
      const { cycle, clips, ombre } = aLEchelle(fiche, tailleDe(unite));
      for (const c of Object.values(clips)) c.variantes = variantesEquipe(d, c.canvas);
      const { marche } = clips;
      // Les vues intermédiaires d'un geste, quand l'atelier les a calculées (Renderer.vueDe).
      for (const nom of ['marche', 'porter', 'course']) if (clips[`${nom}-virage`]) clips[nom].virage = clips[`${nom}-virage`];
      // `poses` : les gestes de travail sous les noms de Renderer.poseDe.
      const poses = {};
      for (const nom of ['repos', 'cueillir', 'construire', 'porter', 'bois', 'or', 'viande']) if (clips[nom]) poses[nom] = clips[nom];
      entree.def = {
        src: MODELES[d.modele].src, cellW: marche.cellW, cellH: marche.cellH, cases: 8, images: marche.images, cycle,
        ancreY: marche.ancreY, hauteurMonde: marche.hauteurMonde, natif: d.natif, clips,
        poses: Object.keys(poses).length > 1 ? poses : null,
        ombre,   // les ombres portées d'une troupe de l'atelier (voir Renderer.dessinerOmbre)
      };
      entree.variantes = marche.variantes;
      entree.absent = false;
      entree.pret = true;
      annoncerModeles3d(retour);
    })
    .catch((erreur) => {
      enPanne(erreur);
      entree.perdue = true;
      console.warn('Planches indisponibles, l’image d’attente les remplace :', erreur);
      annoncerModeles3d();
    });
}

/**
 * Prévient le jeu qu'une troupe vient d'arriver (ou de manquer) : voir
 * etatModeles3d. `retour` : ce n'est qu'une troupe déchargée qui revient du
 * cache — rien à annoncer au joueur.
 */
function annoncerModeles3d(retour = false) {
  if (typeof window !== 'undefined') window.dispatchEvent(new CustomEvent('modeles3d', { detail: { retour } }));
}

/**
 * Le nom courant de chaque modèle atlante, pour dire au joueur lequel a échoué
 * (voir etatModeles3d).
 */
const NOMS_DE_MODELES = { villager: 'ouvrier', militia: 'chevalier', triton: 'homme-poisson', archer: 'archer', hydra: 'hydre', spearman: 'lancier', priest: 'prêtresse', knight: 'cavalier', scout: 'éclaireur', champion: 'champion', ram: 'bélier', catapult: 'catapulte', crossbowman: 'arbalétrier', horseArcher: 'archer monté', pavoisier: 'pavoisier', frondeur: 'frondeur', sapeur: 'sapeur', bateauPeche: 'bateau de pêche', trireme: 'trirème', grandNavire: 'grand navire', deer: 'cerf', doe: 'biche', pig: 'cochon' };
/**
 * « fellah solarien » : une troupe dite avec son peuple. En français,
 * l'identifiant du peuple sert d'adjectif ; ailleurs l'adjectif change de
 * place, et c'est la phrase entière qui se traduit.
 */
const DU_PEUPLE = { solarien: (troupe) => txt`${troupe} solarien`, orque: (troupe) => txt`${troupe} gorvak`, mage: (troupe) => txt`${troupe} astréen`, boreen: (troupe) => txt`${troupe} boréen`, mort: (troupe) => txt`${troupe} des Sans-Repos`, samourai: (troupe) => txt`${troupe} kazéen`, ocelan: (troupe) => txt`${troupe} océlan` };
const duPeuple = (troupe, civ) => (DU_PEUPLE[civ] ? DU_PEUPLE[civ](troupe) : `${troupe} ${civ}`);

/**
 * Où en sont les troupes demandées : `chargement` (leurs images d'attente servent), `pret`, ou `absent` avec sa raison
 * (fichier introuvable…).
 */
export function etatModeles3d() {
  const cles = Object.keys(EN_3D).filter((c) => charges.has(c));
  // « ouvrier », « fellah solarien » : le modèle d'une autre civilisation porte le nom qu'elle lui donne.
  const nom = (c) => (EN_3D[c].civ
    ? duPeuple(nomDe(EN_3D[c].unite, EN_3D[c].civ).toLowerCase(), EN_3D[c].civ)
    : NOMS_DE_MODELES[EN_3D[c].modele] || EN_3D[c].unite);
  const entrees = cles.map((c) => charges.get(c));
  const echecs = cles.filter((c) => charges.get(c).absent);
  if (echecs.length) {
    // Qui a échoué, et pourquoi : « ouvrier : … », pour qu'on puisse le dire.
    return { etat: 'absent', perdus: echecs.some((c) => charges.get(c).perdue), raison: echecs.map((c) => txt`${nom(c)} : ${charges.get(c).raison}`).join(txt(' ; ')) };
  }
  if (entrees.every((e) => e.pret)) return { etat: 'pret' };
  return { etat: 'chargement', faits: entrees.filter((e) => e.pret).length, total: entrees.length };
}

// ---------------------------------------------------------------------------
// Mémoire des troupes.
//
// Les atlas d'une troupe pèsent une dizaine de mégaoctets (largeur × hauteur
// × 4 octets par toile), autant pour la copie de l'autre camp, et rien n'en
// était jamais rendu tant que la page restait ouverte. C'est le premier
// suspect quand un iPhone coupe la page : on le compte, pour le dire (témoin
// de coupure, menu de pause), et on le borne.
//
// - La copie de l'autre camp est rendue quand elle n'a pas été dessinée
//   depuis REPOS_VARIANTE secondes ; elle se refait au dessin suivant.
// - Au-delà de BUDGET_TROUPES_MO, une troupe sans unité en jeu depuis
//   REPOS_TROUPE secondes est déchargée ; elle revient du cache dès qu'une unité de ce type est en formation ou en jeu.
// ---------------------------------------------------------------------------

/** Troupes déchargées au moins une fois : elles reviendront du cache. */
const decharges = new Set();

function octetsDe(toile) { return toile ? toile.width * toile.height * 4 : 0; }

/** Une troupe en mémoire : ses atlas, et les copies de l'autre camp déjà fabriquées. */
function poidsTroupe(entree) {
  let octets = entree.def.ombre ? octetsDe(entree.def.ombre.canvas) : 0;
  for (const c of Object.values(entree.def.clips)) octets += octetsDe(c.canvas) + (c.variantes.poids ? c.variantes.poids() : 0);
  return octets;
}

/** Ce que pèsent les troupes : `{ octets, mo, troupes }` (leur nombre en mémoire). */
export function memoireTroupes() {
  let octets = 0, troupes = 0;
  for (const [cle, e] of charges) {
    if (!EN_3D[cle] || !e.pret) continue;
    octets += poidsTroupe(e);
    troupes++;
  }
  return { octets, mo: octets / 1048576, troupes };
}

/**
 * Les troupes à décharger pour repasser sous le budget (en octets), les plus
 * anciennement inutiles d'abord. `troupes` : `[{ cle, octets, vu }]`,
 * `vu` étant la dernière seconde où une de leurs unités était en jeu. On ne
 * touche pas à une troupe en jeu, ou qui l'était il y a moins de `repos`
 * secondes. Sous le budget, rien ne sort. Pure : sert aux tests sans navigateur.
 */
export function troupesADecharger(troupes, maintenant, budget, repos = REPOS_TROUPE) {
  let total = 0;
  for (const t of troupes) total += t.octets;
  const sorties = [];
  const candidates = troupes
    .filter((t) => maintenant - t.vu >= repos)
    .sort((a, b) => a.vu - b.vu || b.octets - a.octets || (a.cle < b.cle ? -1 : 1));
  for (const t of candidates) {
    if (total <= budget) break;
    sorties.push(t.cle);
    total -= t.octets;
  }
  return sorties;
}

/** La troupe qui habille ce type dans cette civilisation : la sienne, sinon celle des Atlantes. */
const cleDeTroupe = (type, civ) => CLES_CIV[civ]?.[type] || type;

/** Le nom que l'atelier donne à cette troupe-là (« nor-guerrier ») : celui de ses planches et de son modèle à 360° ; null pour un bâtiment. */
export function nomDeTroupe(type, civ) {
  const d = EN_3D[cleDeTroupe(type, civ)];
  return d ? MODELES[d.modele].src.slice('assets/troupes/'.length, -'.json'.length) : null;
}

/**
 * Rend les copies de l'autre camp qui n'ont pas été dessinées depuis `avant`
 * (seconde de l'horloge d'entretenirMemoire) — toutes, par défaut : page
 * masquée, partie quittée. Elles se refont au dessin suivant.
 */
export function rendreVariantes(avant = Infinity) {
  for (const [cle, e] of charges) {
    if (!EN_3D[cle] || !e.pret) continue;
    for (const c of Object.values(e.def.clips)) if (c.variantes.rendre) c.variantes.rendre(avant);
  }
}

/**
 * Décharge une troupe : ses toiles sont vidées (Safari compte leur
 * mémoire tant qu'elles ne le sont pas) et son entrée oubliée — spriteDe la
 * redemandera, et elle reviendra du cache.
 */
function decharger(cle) {
  const e = charges.get(cle);
  if (!e || !e.pret) return;
  charges.delete(cle);
  decharges.add(cle);
  for (const c of Object.values(e.def.clips)) {
    if (c.variantes.rendre) c.variantes.rendre();
    c.canvas.width = c.canvas.height = 0;
  }
  if (e.def.ombre) e.def.ombre.canvas.width = e.def.ombre.canvas.height = 0;
}

/**
 * Le ménage, à appeler une fois par seconde hors du dessin. `maintenant` : des
 * secondes d'horloge réelle. `enJeu` : les couples `[type, civilisation]` des
 * unités en vie ou en formation, ou dont le corps est encore à terre, quel que
 * soit le camp, vues ou non.
 * 1. Leurs troupes sont marquées « en jeu » ; une troupe déchargée est relue
 *    du cache sans attendre qu'on la dessine (le temps d'une formation suffit).
 * 2. Les copies de l'autre camp restées sans dessin sont rendues.
 * 3. Au-delà du budget, les troupes sans unité depuis deux minutes sortent.
 */
export function entretenirMemoire(maintenant, enJeu = [], budgetMo = BUDGET_TROUPES_MO) {
  horloge = maintenant;
  for (const [type, civ] of enJeu) {
    const cle = cleDeTroupe(type, civ), e = charges.get(cle);
    if (e) e.vu = maintenant;
    else if (decharges.has(cle)) chargerAtlas(cle);
  }
  rendreVariantes(maintenant - REPOS_VARIANTE);
  const troupes = [];
  for (const [cle, e] of charges) {
    if (!EN_3D[cle] || !e.pret) continue;
    troupes.push({ cle, octets: poidsTroupe(e), vu: e.vu });
  }
  for (const cle of troupesADecharger(troupes, maintenant, budgetMo * 1048576)) decharger(cle);
}

/** Charge un atlas donné, une seule fois. */
function chargerAtlas(cle) {
  if (EN_3D[cle]) {
    if (!charges.has(cle) && typeof document !== 'undefined') chargerModele(cle);
    return;
  }
  const def = ATLAS[cle];
  if (!def || charges.has(cle) || typeof document === 'undefined') return;
  const entree = { def, pret: false, variantes: null };
  charges.set(cle, entree);
  chargerImage(def.src, {
    prete: (image) => {
      const l = image.width, h = image.height;
      const autre = recolorer(def, image, l, h);
      entree.variantes = def.natif === 'bleu'
        ? { bleu: image, rouge: autre }
        : { rouge: image, bleu: autre };
      entree.absent = false;
      entree.pret = true;
    },
    // (`absent` : elle n'est pas arrivée, on la redemande. `perdue` : elle n'existe pas, on ne l'attend plus.)
    ratee: (erreur, perdue) => { entree.absent = true; entree.perdue = !!perdue; },
  });
}

/** Démarre le chargement des images communes à toutes les parties. */
export function chargerSprites() {
  if (typeof document === 'undefined') return;
  chargerAttente('commun');
  for (const cle of clesCommunes()) chargerAtlas(cle);
}

/** Les images communes : ni la mer et les autres climats (chargés s'ils servent), ni celles d'une civilisation. */
const clesCommunes = () => Object.keys(ATLAS).filter((cle) => !ATLAS[cle].surDemande && !ATLAS[cle].civ);

// ---------------------------------------------------------------------------
// Planches d'attente.
//
// Une troupe compte une dizaine de planches : elles arrivent après l'ouverture de la partie, à la commande de la troupe,
// ou reviennent du cache quand la mémoire a manqué. En attendant, on la voit déjà telle qu'elle est — la première image
// de son repos, dans chaque direction, prise dans sa vraie planche : une seule image par peuple
// (atelier-blender/scripts/attente.py). Elle ne marche pas encore, elle glisse un instant ; mais c'est elle.
// ---------------------------------------------------------------------------

const PLANCHES_ATTENTE = {
  commun: 'assets/troupes/attente-commun.webp',   // les bêtes et la flotte
  atlante: 'assets/troupes/attente-atlante.webp',
  solarien: 'assets/troupes/attente-solarien.webp',
  orque: 'assets/troupes/attente-orque.webp',
  mage: 'assets/troupes/attente-mage.webp',
  boreen: 'assets/troupes/attente-boreen.webp',
  mort: 'assets/troupes/attente-mort.webp',
  samourai: 'assets/troupes/attente-samourai.webp',
  ocelan: 'assets/troupes/attente-ocelan.webp',
};
const attentes = new Map();   // planche → { image, pret, perdue, troupes : clé de troupe → sprite }

function chargerAttente(planche) {
  if (!PLANCHES_ATTENTE[planche] || attentes.has(planche) || typeof document === 'undefined') return;
  const entree = { image: null, pret: false, troupes: new Map() };
  attentes.set(planche, entree);
  chargerImage(PLANCHES_ATTENTE[planche], {
    prioritaire: true,
    prete: (image) => { entree.image = image; entree.pret = true; if (typeof window !== 'undefined') annoncerModeles3d(true); },
    ratee: (erreur, perdue) => { entree.perdue = !!perdue; },
  });
}

/** Une troupe telle que la donnent ses planches, à ceci près que tous ses gestes sont la même image. */
function attenteDe(cle) {
  const d = EN_3D[cle];
  if (!d) return null;
  const nom = MODELES[d.modele].src.slice('assets/troupes/'.length, -'.json'.length), place = ATTENTE[nom];
  if (!place) return null;
  const [planche, x, y, l, cellW, cellH, ancreY, hauteur, colonnes] = place;
  chargerAttente(planche);
  const entree = attentes.get(planche);
  if (!entree?.pret) return null;
  let sprite = entree.troupes.get(cle);
  if (sprite) return sprite;
  const canvas = document.createElement('canvas');
  canvas.width = l; canvas.height = cellH;
  canvas.getContext('2d').drawImage(entree.image, x, y, l, cellH, 0, 0, l, cellH);
  const variantes = variantesEquipe(d, canvas), hauteurMonde = hauteur * tailleDe(UNIT_TYPES[d.unite]);
  const clip = {
    images: 1, duree: 1, boucle: true, cycle: 40, directions: 5, cellW, cellH, ancreY, hauteurMonde, canvas, variantes,
    colonnes: colonnes.map(([cx, cl, ancre]) => ({ x: cx, l: cl, ancre })),
  };
  sprite = {
    pret: true, attente: true, variantes,
    def: {
      src: PLANCHES_ATTENTE[planche], cellW, cellH, cases: 8, images: 1, cycle: 40, ancreY, hauteurMonde, natif: d.natif,
      clips: { marche: clip, repos: clip, attaque: clip, touche: clip, mort: clip }, poses: null, ombre: null,
    },
  };
  entree.troupes.set(cle, sprite);
  return sprite;
}

// ---------------------------------------------------------------------------
// Textures de sol.
//
// Une nappe CONTINUE par type de terrain, échantillonnée aux coordonnées monde :
// deux cases voisines d'herbe montrent deux morceaux contigus de la même
// nappe, pas deux copies d'une tuile — rien ne trahit la grille. La nappe se
// répète toutes les `n × TEXEL` unités monde ; elle est raccordée bord à bord
// à la fabrication (assets/SOURCES.md).
//
// Chaque nappe est recopiée dans un canvas avec une MARGE repliée tout autour,
// pour qu'un échantillon qui déborde de la période (les débordements de
// lisière) reste dans l'image. Une version demi-taille sert au zoom arrière :
// sans elle, réduire 384 texels sur 96 pixels scintille au défilement.
//
// Le « sable doré » du désert (sandOr) n'a pas d'image à lui : c'est la nappe
// de sable, reteintée une fois au chargement vers l'or des socles peints sous
// les bâtiments solariens (voir DERIVEES). Le sable des rivages reste brun.
// ---------------------------------------------------------------------------

export const TEXEL = 0.5;          // pixels monde par texel, à zoom 1
const MARGE = 128;                 // texels repliés autour de la nappe
const TEXTURES = {
  grass: 'assets/sol-herbe.webp',
  grassDark: 'assets/sol-herbe-sombre.webp',
  dirt: 'assets/sol-terre.webp',
  sand: 'assets/sol-sable.webp',
  water: 'assets/sol-eau.webp',
  desert: 'assets/climats/sol-desert.webp',
  reg: 'assets/climats/sol-reg.webp',
  toundra: 'assets/climats/sol-toundra.webp',
  lande: 'assets/climats/sol-lande.webp',
  neige: 'assets/climats/sol-neige.webp',
  neigeRase: 'assets/climats/sol-neige-rase.webp',
};
/** Les nappes de tous les climats : l'eau, et le sable des rivages et des cours. Les autres se chargent avec leur climat. */
const NAPPES_COMMUNES = ['sand', 'water'];
/**
 * Nappes tirées d'une autre. Le sable doré : la nappe de sable est brune
 * (161, 121, 83 en moyenne) ; le bord des socles solariens, mesuré sur les
 * treize images de assets/solariens, est à (225, 172, 78) en médiane, son
 * sable nu à (244, 191, 100). On vise un peu en dessous — le sol reste plus
 * calme que les bâtiments, et le socle s'y fond quand même (essayé de 200 à
 * 214 de rouge : plus sombre, le socle refait une tache claire) — et on
 * resserre le contraste : un grain de photo éclairci d'un tiers crierait.
 * Les troupes ocre s'y détachent moins que sur l'herbe sombre : c'est leur
 * anneau de camp et leur ombre qui les portent. Sept autres sables essayés
 * sous ces troupes (plus sombres, plus pâles, moins saturés, grain plus
 * calme) : aucun ne les détache mieux, à trois points d'écart de couleur près.
 */
const DERIVEES = {
  sandOr: { de: 'sand', vers: [210, 165, 87], contraste: 0.7 },
  plage: { de: 'sand', vers: [236, 214, 168], contraste: 0.62 },           // le sable de corail des tropiques
  greve: { de: 'sand', vers: [150, 138, 120], contraste: 0.9 },            // la grève grise des pays froids
  greveFroide: { de: 'sand', vers: [146, 141, 138], contraste: 0.9 },
  jungle: { de: 'grass', vers: [92, 138, 38], contraste: 0.95 },
  jungleSombre: { de: 'grassDark', vers: [70, 112, 26], contraste: 0.95 },
};
const nappes = new Map();

/**
 * Reteinte les pixels RGBA d'une nappe, sur place : la couleur moyenne devient
 * `vers`, et chaque pixel garde son écart à la moyenne, mis à l'échelle de la
 * nouvelle couleur puis resserré de `contraste`. Pure : se teste sans navigateur.
 */
export function reteinterNappe(data, vers, contraste = 1) {
  const n = data.length / 4, moyenne = [0, 0, 0];
  for (let i = 0; i < data.length; i += 4) { moyenne[0] += data[i]; moyenne[1] += data[i + 1]; moyenne[2] += data[i + 2]; }
  for (let c = 0; c < 3; c++) {
    const m = moyenne[c] / n || 1, gain = (vers[c] / m) * contraste;
    for (let i = c; i < data.length; i += 4) data[i] = Math.max(0, Math.min(255, Math.round(vers[c] + (data[i] - m) * gain)));
  }
  return data;
}

/** L'image d'une nappe dérivée : la nappe d'origine recopiée, puis reteintée. */
function nappeDerivee(image, { vers, contraste }) {
  const c = document.createElement('canvas');
  c.width = image.width; c.height = image.height;
  const g = c.getContext('2d', { willReadFrequently: true });
  g.drawImage(image, 0, 0);
  const pixels = g.getImageData(0, 0, c.width, c.height);
  reteinterNappe(pixels.data, vers, contraste);
  // Sur un canvas neuf, écrit une seule fois : c'est lui que les niveaux recopient.
  const sortie = document.createElement('canvas');
  sortie.width = c.width; sortie.height = c.height;
  sortie.getContext('2d').putImageData(pixels, 0, 0);
  c.width = c.height = 0;
  return sortie;
}

function niveauxNappe(image) {
  const n = image.width;
  return [
    { canvas: nappeRepliee(image, n, MARGE), n, marge: MARGE, texel: TEXEL },
    { canvas: nappeRepliee(image, n / 2, MARGE / 2), n: n / 2, marge: MARGE / 2, texel: TEXEL * 2 },
  ];
}

function nappeRepliee(image, n, marge) {
  const c = document.createElement('canvas');
  c.width = n + 2 * marge; c.height = n + 2 * marge;
  const g = c.getContext('2d');
  for (let oy = -1; oy <= 1; oy++) {
    for (let ox = -1; ox <= 1; ox++) g.drawImage(image, 0, 0, image.width, image.height, marge + ox * n, marge + oy * n, n, n);
  }
  return c;
}

function chargerTexture(cle) {
  if (nappes.has(cle) || typeof document === 'undefined') return;
  const entree = { pret: false, niveaux: null };
  nappes.set(cle, entree);
  chargerImage(TEXTURES[cle], {
    prioritaire: true,   // on ne voit que lui, à l'ouverture
    prete: (image) => {
      entree.niveaux = niveauxNappe(image);
      entree.absent = false;
      entree.pret = true;
      for (const [derivee, regle] of Object.entries(DERIVEES)) {
        if (regle.de !== cle) continue;
        // Lecture des pixels refusée (rare) : le désert garde le sable d'origine.
        let teinte = image;
        try { teinte = nappeDerivee(image, regle); } catch { /* nappe d'origine */ }
        nappes.set(derivee, { pret: true, niveaux: niveauxNappe(teinte) });
      }
    },
    ratee: (erreur, perdue) => { entree.absent = true; entree.perdue = !!perdue; },
  });
}

/** Les fichiers de ces nappes : celles qu'on tire d'une autre (DERIVEES) attendent la leur. */
const fichiersDesNappes = (cles) => [...new Set([...NAPPES_COMMUNES, ...cles].map((cle) => DERIVEES[cle]?.de ?? cle))];

/** Les images d'un climat (imagesDuClimat, js/climats.js) : ses nappes de sol, ses planches d'arbres et de décor. */
export function chargerClimat({ nappes: cles, planches }) {
  if (typeof document === 'undefined') return;
  for (const cle of fichiersDesNappes(cles)) chargerTexture(cle);
  for (const cle of planches) if (!charges.has(cle)) chargerAtlas(cle);
}

/**
 * Niveau de nappe à utiliser pour ce zoom (0 : pleine, 1 : demi-taille), ou
 * null si la texture n'est pas prête — le rendu garde alors sa tuile de
 * couleur.
 */
export function textureSol(cle, zoom = 1) {
  const e = nappes.get(cle);
  if (!e || !e.pret) return null;
  return e.niveaux[zoom < 0.7 ? 1 : 0];
}

/**
 * Les images propres à une civilisation en jeu : ses bâtiments, et les troupes
 * présentes dès la première image (l'ouvrier, l'éclaireur). Les autres se
 * chargent quand on les commande (prevoirTroupe) ou à leur première apparition :
 * dix troupes chargées d'avance pèseraient une centaine de mégaoctets pour des
 * troupes que la partie ne verra peut-être jamais. Leurs images d'attente, elles,
 * tiennent toutes dans une : elle vient d'abord.
 */
const DES_LE_DEPART = ['villager', 'scout'];
export function chargerCivilisation(civ) {
  if (typeof document === 'undefined') return;
  chargerAttente(civ);
  for (const cle of clesDuPeuple(civ)) chargerAtlas(cle);
  if (civ === 'ocelan') demanderAtlas('jungle');   // (son pouvoir : prête bien avant de servir)
}

function clesDuPeuple(civ) {
  const batis = Object.values(CLES_CIV[civ] || {}).filter((cle) => ATLAS[cle] && !ATLAS[cle].surDemande);
  return [...batis, ...DES_LE_DEPART.map((type) => cleDeTroupe(type, civ))];
}

/**
 * Où en sont les images de l'ouverture d'une partie entre ces peuples : `{ faites, total }`. Le sol, la nature, les
 * bâtiments, l'ouvrier et l'éclaireur.
 */
export function imagesDeDepart(civs, climat = { nappes: ['grass', 'grassDark', 'dirt'], planches: [] }) {
  const cles = new Set([...clesCommunes(), ...climat.planches, ...civs.flatMap(clesDuPeuple)]);
  const suivies = [...['commun', ...new Set(civs)].filter((p) => PLANCHES_ATTENTE[p]).map((p) => attentes.get(p)), ...fichiersDesNappes(climat.nappes).map((cle) => nappes.get(cle)), ...[...cles].map((cle) => charges.get(cle))];
  return { faites: suivies.filter((e) => e && (e.pret || e.perdue)).length, total: suivies.length };
}

/**
 * Une troupe vient d'être commandée : ses planches se chargent pendant sa formation,
 * et elle sort de son bâtiment sous sa vraie allure.
 */
export function prevoirTroupe(type, civ) {
  if (typeof document === 'undefined') return;
  const cle = cleDeTroupe(type, civ);
  if (EN_3D[cle]) chargerAtlas(cle);
}

/**
 * Ce qu'il faut dessiner pour ce type dans cette civilisation — à défaut, l'image commune ou celle des Atlantes —, ou
 * null si rien n'est arrivé. Une troupe dont les planches sont en chemin (ou manquent) : son image d'attente.
 */
export function spriteDe(type, civ) {
  const propre = CLES_CIV[civ]?.[type];
  if (propre) {
    const e = demanderAtlas(propre);
    if (e?.pret) return e;
    if (EN_3D[propre]) return attenteDe(propre);
    if (e && !e.absent) return charges.get(type)?.pret ? charges.get(type) : null;   // en route : l'image commune si elle est déjà là
  }
  const e = EN_3D[type] || ATLAS[type]?.surDemande ? demanderAtlas(type) : charges.get(type);
  return e?.pret ? e : attenteDe(type);
}

function demanderAtlas(cle) {
  if (!charges.has(cle)) chargerAtlas(cle);
  return charges.get(cle);
}

/** Le joueur 0 est bleu, le joueur 1 rouge (voir PLAYER_COLORS). */
export function imagePourJoueur(sprite, playerIndex) {
  return playerIndex === 0 ? sprite.variantes.bleu : sprite.variantes.rouge;
}

/**
 * Case de l'atlas correspondant à une orientation. `facing` vaut 0 vers l'est
 * et croît vers le sud (l'axe des y descend), d'où le sens de lecture.
 */
export function caseDirection(facing, cases = 8) {
  const pas = (2 * Math.PI) / cases;
  const k = Math.round((Math.PI / 2 - facing) / pas);
  return ((k % cases) + cases) % cases;
}

// --- La langue -----------------------------------------------------------------
//
// Les noms courants des modèles : le français est la source. Dans une autre langue, ils sont remplacés ici, une
// fois, par leur traduction (js/langue.js) ; en français, rien ne bouge.

/**
 * Passe sur chaque texte des tables de ce module : `visite(objet, champ)`.
 * Sert à traduire (ci-dessous) et à recenser ce qui est à traduire
 * (outils/langues.mjs).
 */
export function textesATraduire(visite) {
  for (const type of Object.keys(NOMS_DE_MODELES)) visite(NOMS_DE_MODELES, type);
}

if (LANGUE !== 'fr') textesATraduire((objet, champ) => { objet[champ] = txt(objet[champ]); });
