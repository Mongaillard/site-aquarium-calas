// ---------------------------------------------------------------------------
// Les climats : ce que la carte montre, jamais ce qu'elle vaut. La simulation
// ne connaît que ses cinq terrains (TERRAIN, js/map.js) ; un climat dit
// quelles nappes de sol les peignent, de quelle couleur la carte réduite les
// rappelle, et sur lesquels une troupe laisse ses traces (js/traces.js).
// Une même graine donne donc la même carte sous tous les climats.
// ---------------------------------------------------------------------------
import { CLIMATS, DEFAULT_CLIMAT } from './config.js';
import { TERRAIN } from './map.js';

const { GRASS, GRASS_DARK, DIRT, SAND, WATER } = TERRAIN;
const SABLE_OR = 5;   // SOL_SABLE_OR (js/decor.js) : le sable des cours solariennes

/** Ce qu'une empreinte montre : son creux à l'ombre, son bord au soleil, combien de secondes elle tient, ce que le pas soulève. */
const SUR_LE_SABLE = { ombre: [112, 66, 20], lumiere: [255, 226, 168], force: 1, duree: 26, poussiere: [226, 184, 126] };

const PRAIRIE = {
  nappes: { [GRASS]: 'grass', [GRASS_DARK]: 'grassDark', [DIRT]: 'dirt', [SAND]: 'sand', [WATER]: 'water', [SABLE_OR]: 'sandOr' },
  carte: { [GRASS]: [74, 98, 23], [GRASS_DARK]: [92, 97, 35], [DIRT]: [128, 90, 58], [SAND]: [161, 121, 84], [WATER]: [15, 101, 132], [SABLE_OR]: [176, 138, 74] },
  // La lumière et l'ombre des nuages, en grandes taches douces sur la terre : [rouge, vert, bleu, opacité].
  teinte: { clair: [224, 166, 80, 0.38], sombre: [34, 42, 18, 0.26] },
  traces: { [SAND]: SUR_LE_SABLE, [SABLE_OR]: SUR_LE_SABLE },
};

const PAYSAGES = {
  prairie: PRAIRIE,
  desert: {
    ...PRAIRIE,
    aride: true,   // rien n'y verdit (js/decor.js)
    nappes: { ...PRAIRIE.nappes, [GRASS]: 'desert', [GRASS_DARK]: 'reg', [DIRT]: 'reg', [SAND]: 'desert' },
    carte: { ...PRAIRIE.carte, [GRASS]: [186, 143, 88], [GRASS_DARK]: [160, 118, 76], [DIRT]: [160, 118, 76], [SAND]: [196, 154, 98] },
    teinte: { clair: [255, 214, 140, 0.20], sombre: [120, 66, 22, 0.20] },
    traces: { [GRASS]: SUR_LE_SABLE, [SAND]: SUR_LE_SABLE, [SABLE_OR]: SUR_LE_SABLE, [DIRT]: { ...SUR_LE_SABLE, force: 0.4, duree: 14 }, [GRASS_DARK]: { ...SUR_LE_SABLE, force: 0.4, duree: 14 } },
  },
};

export const paysageDe = (climat) => PAYSAGES[climat] || PRAIRIE;
export const climatConnu = (id) => (Object.hasOwn(CLIMATS, id || '') ? id : DEFAULT_CLIMAT);
/** Les nappes de sol d'un climat, sans doublon. */
export const nappesDuClimat = (climat) => [...new Set(Object.values(paysageDe(climat).nappes))];
