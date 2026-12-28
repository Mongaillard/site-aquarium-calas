// ---------------------------------------------------------------------------
// Les climats : ce que la carte montre, jamais ce qu'elle vaut. La simulation
// ne connaît que ses cinq terrains (TERRAIN, js/map.js) ; un climat dit
// quelles nappes de sol les peignent, quels arbres y poussent, ce que le
// décor y sème, la couleur de l'eau et de la carte réduite, et sur quels sols
// une troupe laisse ses traces (js/traces.js). Une même graine donne donc la
// même carte sous tous les climats.
//
// Les images d'un climat ne se chargent qu'avec lui (chargerClimat, js/sprites.js).
// ---------------------------------------------------------------------------
import { CLIMATS, DEFAULT_CLIMAT } from './config.js';
import { TERRAIN } from './map.js';

const { GRASS, GRASS_DARK, DIRT, SAND, WATER } = TERRAIN;
const SABLE_OR = 5;   // SOL_SABLE_OR (js/decor.js) : le sable des cours solariennes

/** Ce qu'une empreinte montre : son creux à l'ombre, son bord au soleil, combien de secondes elle tient, ce que le pas soulève.
 *  Dans la neige, on enfonce : l'empreinte y est plus large (`ampleur`) et plus profonde (`creux`). */
const SUR_LE_SABLE = { ombre: [112, 66, 20], lumiere: [255, 226, 168], force: 1, duree: 26, poussiere: [226, 184, 126] };
const SUR_LA_PLAGE = { ombre: [136, 104, 62], lumiere: [255, 244, 214], force: 0.95, duree: 24, poussiere: [238, 220, 180] };
/** Ce que soulève un arbre qui touche terre (js/arbres-dessin.js), là où les pas ne soulèvent rien. */
export const POUSSIERE_DE_TERRE = { ...SUR_LE_SABLE, poussiere: [206, 190, 154] };
export const POUDRE_DE_NEIGE = { ...SUR_LE_SABLE, poussiere: [250, 252, 255] };
const DANS_LA_NEIGE = { ombre: [76, 100, 144], lumiere: [255, 255, 255], force: 1, duree: 45, poussiere: [246, 250, 255], ampleur: 1.42, creux: 1.5 };

const SIX = ['cypres', 'sapin', 'olivier', 'parasol', 'saule', 'chene'];

const PRAIRIE = {
  nappes: { [GRASS]: 'grass', [GRASS_DARK]: 'grassDark', [DIRT]: 'dirt', [SAND]: 'sand', [WATER]: 'water', [SABLE_OR]: 'sandOr' },
  carte: { [GRASS]: [74, 98, 23], [GRASS_DARK]: [92, 97, 35], [DIRT]: [128, 90, 58], [SAND]: [161, 121, 84], [WATER]: [15, 101, 132], [SABLE_OR]: [176, 138, 74] },
  // La lumière et l'ombre des nuages, en grandes taches douces sur la terre : [rouge, vert, bleu, opacité].
  teinte: { clair: [224, 166, 80, 0.38], sombre: [34, 42, 18, 0.26] },
  // La couleur de l'eau suit la profondeur, c'est-à-dire la distance à la terre
  // en cases : turquoise au bord, la nappe telle quelle, puis un bleu soutenu.
  // (Paliers : [profondeur, rouge, vert, bleu, opacité] ; on interpole entre.)
  fonds: [
    [0, 104, 232, 210, 0.50], [0.7, 64, 216, 212, 0.52], [1.7, 24, 178, 208, 0.34],
    [3.0, 6, 122, 192, 0.08], [4.2, 4, 80, 164, 0.18], [7.5, 2, 54, 140, 0.46],
  ],
  sableMouille: [104, 74, 44, 0.42],
  // `atlas` : leur planche (js/sprites.js), deux silhouettes par espèce ; `par` : l'espèce qui tient la place de chacune des
  // six essences que sème essencesArbres (js/decor.js) : cyprès, sapin, olivier, pin parasol, bord de l'eau, chêne.
  arbres: { atlas: 'arbres', especes: SIX, par: [0, 1, 2, 3, 4, 5] },
  decor: 'decor', flore: null,
  sableDuPeuple: true,   // les peuples du désert étendent le leur autour de leur capitale (solDeBase, js/decor.js)
  traces: { [SAND]: SUR_LE_SABLE, [SABLE_OR]: SUR_LE_SABLE },
};

const PAYSAGES = {
  prairie: PRAIRIE,

  // Le sable de corail, le lagon qui s'étend loin du bord, les cocotiers.
  tropiques: {
    ...PRAIRIE,
    nappes: { ...PRAIRIE.nappes, [GRASS]: 'jungle', [GRASS_DARK]: 'jungleSombre', [SAND]: 'plage', [SABLE_OR]: 'plage' },
    carte: { ...PRAIRIE.carte, [GRASS]: [78, 118, 34], [GRASS_DARK]: [66, 112, 36], [DIRT]: [134, 100, 62], [SAND]: [222, 200, 150], [WATER]: [18, 140, 168] },
    teinte: { clair: [214, 206, 84, 0.24], sombre: [22, 50, 8, 0.24] },
    fonds: [
      [0, 176, 246, 226, 0.66], [1.0, 112, 238, 222, 0.66], [2.8, 52, 214, 214, 0.58],
      [4.8, 18, 178, 208, 0.42], [6.4, 6, 126, 190, 0.24], [7.5, 2, 86, 166, 0.34],
    ],
    sableMouille: [150, 118, 74, 0.40],
    arbres: { atlas: 'arbresTropiques', especes: ['cocotier', 'palmier', 'bananier', 'flamboyant', 'chene'], par: [1, 0, 2, 3, 0, 4] },
    flore: {
      [GRASS]: { herbe: 0.07, fleurs: 0.05, buisson: 0.05, fougere: 0.05, roc: 0.006, galets: 0.01, couvre: 0.02 },
      [GRASS_DARK]: { herbe: 0.08, fleurs: 0.035, buisson: 0.07, fougere: 0.11, roc: 0.006, galets: 0.008, couvre: 0.035 },
      [DIRT]: { herbe: 0.07, fougere: 0.04, buisson: 0.03, roc: 0.03, galets: 0.06 },
      autre: { herbe: 0.02, agave: 0.02, pampa: 0.015, roc: 0.015, galets: 0.05 },
      foret: { herbe: 0.08, buisson: 0.06, fougere: 0.16, couvre: 0.06, fleurs: 0.03 },
    },
    traces: { [SAND]: SUR_LA_PLAGE, [SABLE_OR]: SUR_LE_SABLE },
  },

  desert: {
    ...PRAIRIE,
    nappes: { ...PRAIRIE.nappes, [GRASS]: 'desert', [GRASS_DARK]: 'reg', [DIRT]: 'reg', [SAND]: 'desert', [SABLE_OR]: 'desert' },
    carte: { ...PRAIRIE.carte, [GRASS]: [186, 143, 88], [GRASS_DARK]: [160, 118, 76], [DIRT]: [160, 118, 76], [SAND]: [196, 154, 98], [SABLE_OR]: [196, 154, 98] },
    teinte: { clair: [255, 214, 140, 0.20], sombre: [120, 66, 22, 0.20] },
    arbres: { atlas: 'arbresDesert', especes: ['dattier', 'acacia', 'mort'], par: [0, 2, 1, 1, 0, 0] },
    // Les dunes : presque rien n'y tient, et le vent recouvre les pierres. Le reste : des touffes sèches, des agaves, des rochers.
    flore: {
      [GRASS]: { touffe: 0.022, pampa: 0.004, agave: 0.008, roc: 0.008, galets: 0.02, amas: 0.001 },
      [DIRT]: { touffe: 0.06, pampa: 0.012, agave: 0.02, roc: 0.06, galets: 0.12, amas: 0.006 },
      autre: { touffe: 0.06, pampa: 0.012, agave: 0.03, roc: 0.03, galets: 0.10, amas: 0.003 },
      foret: { touffe: 0.08, agave: 0.04, roc: 0.02 },
      sans: ['buisson', 'fougere', 'couvre', 'fleurRose', 'fleurJaune', 'fleurBleu', 'fleurBlanc'],   // (au bord de l'eau restent les roseaux et les nénuphars : une oasis)
    },
    sableDuPeuple: false,   // il est déjà partout
    traces: { [GRASS]: SUR_LE_SABLE, [SAND]: SUR_LE_SABLE, [SABLE_OR]: SUR_LE_SABLE, [DIRT]: { ...SUR_LE_SABLE, force: 0.4, duree: 14 }, [GRASS_DARK]: { ...SUR_LE_SABLE, force: 0.4, duree: 14 } },
  },

  // L'automne arctique : mousse et lichen, feuilles rousses, bouleaux d'or.
  toundra: {
    ...PRAIRIE,
    nappes: { ...PRAIRIE.nappes, [GRASS]: 'toundra', [GRASS_DARK]: 'lande', [DIRT]: 'dirt', [SAND]: 'greve', [SABLE_OR]: 'dirt' },
    carte: { ...PRAIRIE.carte, [GRASS]: [132, 110, 62], [GRASS_DARK]: [100, 82, 46], [DIRT]: [118, 88, 60], [SAND]: [142, 130, 112], [WATER]: [22, 88, 116] },
    teinte: { clair: [226, 176, 96, 0.26], sombre: [40, 34, 24, 0.26] },
    fonds: [
      [0, 128, 196, 186, 0.46], [0.7, 72, 168, 176, 0.48], [1.7, 34, 132, 162, 0.38],
      [3.0, 14, 92, 142, 0.20], [4.2, 8, 64, 118, 0.28], [7.5, 6, 44, 98, 0.52],
    ],
    sableMouille: [70, 62, 52, 0.42],
    arbres: { atlas: 'arbresToundra', especes: ['epicea', 'meleze', 'bouleau'], par: [0, 1, 2, 1, 2, 0] },
    flore: {
      [GRASS]: { touffe: 0.06, roc: 0.022, galets: 0.04, amas: 0.003, couvre: 0.008 },
      [GRASS_DARK]: { touffe: 0.07, buisson: 0.010, roc: 0.026, galets: 0.03, amas: 0.003, couvre: 0.012 },
      [DIRT]: { touffe: 0.05, roc: 0.07, galets: 0.14, amas: 0.008 },
      autre: { touffe: 0.03, roc: 0.05, galets: 0.16, amas: 0.005 },
      foret: { touffe: 0.10, roc: 0.02, couvre: 0.03 },
      sans: ['nenuphar', 'agave', 'pampa', 'fougere', 'fleurRose', 'fleurJaune', 'fleurBleu'],
    },
    sableDuPeuple: false,
  },

  neige: {
    ...PRAIRIE,
    nappes: { ...PRAIRIE.nappes, [GRASS]: 'neige', [GRASS_DARK]: 'neigeRase', [DIRT]: 'neigeRase', [SAND]: 'greveFroide', [SABLE_OR]: 'neigeRase' },
    carte: { ...PRAIRIE.carte, [GRASS]: [206, 212, 220], [GRASS_DARK]: [176, 174, 172], [DIRT]: [176, 174, 172], [SAND]: [142, 134, 122], [WATER]: [20, 84, 118] },
    // (Pas de lumière dorée : sur la neige, elle jaunit. Un soleil pâle, et l'ombre bleue des nuages.)
    teinte: { clair: [255, 250, 238, 0.30], sombre: [96, 122, 168, 0.22] },
    fonds: [
      [0, 196, 232, 238, 0.62], [0.6, 132, 206, 222, 0.56], [1.6, 52, 146, 182, 0.42],
      [3.0, 14, 92, 146, 0.22], [4.2, 8, 62, 120, 0.30], [7.5, 6, 42, 98, 0.54],
    ],
    sableMouille: [66, 66, 68, 0.40],
    arbres: { atlas: 'arbresNeige', especes: ['sapin-neige', 'epicea-neige', 'mort-neige'], par: [1, 0, 2, 0, 1, 0] },
    decor: 'decorNeige',
    flore: {
      [GRASS]: { touffe: 0.012, roc: 0.012, galets: 0.006, amas: 0.002 },
      [GRASS_DARK]: { touffe: 0.05, roc: 0.026, galets: 0.03, amas: 0.004 },
      [DIRT]: { touffe: 0.04, roc: 0.04, galets: 0.05, amas: 0.005 },
      autre: { touffe: 0.02, roc: 0.05, galets: 0.10, amas: 0.005 },
      foret: { touffe: 0.03, roc: 0.02 },
      sans: ['nenuphar', 'agave', 'pampa', 'fougere', 'buisson', 'herbe', 'couvre', 'fleurRose', 'fleurJaune', 'fleurBleu', 'fleurBlanc'],
    },
    sableDuPeuple: false,
    traces: { [GRASS]: DANS_LA_NEIGE, [GRASS_DARK]: { ...DANS_LA_NEIGE, force: 0.6, duree: 22 }, [DIRT]: { ...DANS_LA_NEIGE, force: 0.6, duree: 22 }, [SABLE_OR]: SUR_LE_SABLE },
  },
};

export const paysageDe = (climat) => (Object.hasOwn(PAYSAGES, climat || '') ? PAYSAGES[climat] : PRAIRIE);
export const climatConnu = (id) => (Object.hasOwn(CLIMATS, id || '') ? id : DEFAULT_CLIMAT);

/** Ce qu'il faut charger pour montrer ce climat : ses nappes de sol, et ses planches d'arbres et de décor. */
export function imagesDuClimat(climat) {
  const p = paysageDe(climat);
  return { nappes: [...new Set(Object.values(p.nappes))], planches: [p.arbres.atlas, p.decor, 'troncs'] };
}

/** L'espèce de l'arbre que `essencesArbres` a semé là (0 à 11 : six essences, deux silhouettes), dans l'ordre de sa planche. */
export function arbreDuClimat({ especes, par }, essence) {
  return par[essence % 6] + especes.length * Math.floor(essence / 6);
}
/** Le même, par son nom : celui de son modèle en vue à 360°. */
export function nomDeLArbre({ especes }, arbre) {
  return `${especes[arbre % especes.length]}-${Math.floor(arbre / especes.length)}`;
}
/** Tous les arbres de tous les climats (js/vue360.js : ce qui plie sous le vent). */
export const ESPECES = new Set(Object.values(PAYSAGES).flatMap((p) => p.arbres.especes));
