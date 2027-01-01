// ---------------------------------------------------------------------------
// Les teintures : la même troupe dans une autre matière. L'or des armures, des
// casques et des bijoux devient argent, jade, obsidienne ou améthyste.
//
// Une teinture ne change rien au combat, et elle ne touche JAMAIS au tissu à
// la couleur du camp : l'atelier a marqué ces pixels-là (estDuCamp,
// js/modele3d.js), ils sont repris tels quels. On reconnaît donc toujours un camp à
// son bleu ou à son rouge, quelle que soit la matière de son armure.
//
// Elle s'applique aux planches d'une troupe — une copie de plus, fabriquée
// au premier dessin et rendue quand on ne la dessine plus (voir
// variantesEquipe, js/sprites.js) —, et seulement aux troupes du joueur.
//
// Une règle est celle de `retoucher` (js/modele3d.js) : une fenêtre de teinte
// en degrés, bornée en saturation et en clarté, et ce qu'elle y change. Les
// fenêtres disent où est l'or (OR) ; quelques modèles ont les leurs
// (FENETRES). La peau, le pelage d'une monture, le bois d'un engin et le lin
// blanc restent ce qu'ils sont : seules leurs pièces d'or changent.
//
// À éviter pour une nouvelle teinture : les teintes de 170 à 260° (le bleu et
// le turquoise des camps alliés) et les rouges et orangés (les camps adverses).
// ---------------------------------------------------------------------------

import { retoucher, estDuCamp } from './modele3d.js';

/**
 * Où est l'or sur une troupe — mesuré sur les trente-quatre modèles :
 *   - l'or franc tient entre 36 et 64° ;
 *   - l'or dans l'ombre descend jusqu'à 30°, où il croise la peau en pleine
 *     lumière : il s'en distingue par sa couleur plus dense (saturation au-delà
 *     de 0,74 quand la peau, le pelage fauve et le bois blond restent en dessous) ;
 *   - au-delà de 0,8 de clarté, ce n'est plus de l'or mais du lin blanc ou un
 *     reflet : on n'y touche pas ; en dessous de 0,22, c'est le trait d'encre.
 */
const OR = [
  { teinte: [36, 64], satMin: 0.4, lumMin: 0.22, lumMax: 0.8, fondu: 0 },
  { teinte: [30, 36], satMin: 0.74, lumMin: 0.22, lumMax: 0.8, fondu: 0 },
];

/**
 * Les modèles dont la matière n'est pas là où elle est chez les autres, par
 * clé de MODELES : leurs fenêtres remplacent celles de l'or. Une liste vide :
 * ce modèle ne se teint pas.
 */
const CUIR = [{ teinte: [14, 40], satMin: 0.3, lumMin: 0.12, lumMax: 0.8, fondu: 0 }];
const ETOFFE = [...OR, { teinte: [250, 304], satMin: 0.08, lumMin: 0.08, lumMax: 0.86, fondu: 0 }];
// La laque rouge des Kazéens — leurs lames, leurs plaques —, avec l'or de ses bords. Leur peau commence à 15°.
const LAQUE = { teinte: [344, 12], satMin: 0.38, lumMin: 0.08, lumMax: 0.62, fondu: 0 };
// Les plumes rouges et le jade des Océlans, avec leur or ; leur peau va de 18 à 27°.
const PLUMES = { teinte: [340, 11], satMin: 0.5, lumMin: 0.08, lumMax: 0.62, fondu: 0 };
const JADE = { teinte: [95, 182], satMin: 0.16, lumMin: 0.08, lumMax: 0.8, fondu: 0 };
// Le jaguar change de robe : tout son fauve, entre les taches, qui restent noires. Ses plumes et son jade tranchent dessus.
const FAUVE = [{ teinte: [27, 50], satMin: 0.2, lumMin: 0.06, lumMax: 0.95, fondu: 0 }, { teinte: [12, 27], satMin: 0.54, lumMin: 0.05, lumMax: 0.95, fondu: 0 }];
// La fourrure grise, la maille et les casques des Boréens : tout ce qui est gris, comme l'acier des autres, d'une couleur un peu moins vive.
const FOURRURE = { satMax: 0.12, fondu: 0.05, lumMin: 0.26, lumMax: 0.92, doux: 0.85 };
const EN_FOURRURE = ['norVillager', 'norMilitia', 'norSpearman', 'norArcher', 'norCrossbowman', 'norChampion', 'norPriest', 'norPavoisier', 'norFrondeur', 'norSapeur'];
// Le fer du cavalier et le masque de l'ours : le gris tout à fait neutre, sans quoi l'ombre de la fourrure blanche prendrait la couleur.
const FER_DE_L_OURS = { satMax: 0.035, fondu: 0.02, lumMin: 0.22, lumMax: 0.86 };
const FENETRES = {
  // Le Sphinx, lui, change de robe : tout son pelage, son or et ses galons. Son visage d'homme (moins de 22°) reste de chair.
  solHydra: [{ teinte: [24, 64], satMin: 0.14, lumMin: 0.1, lumMax: 0.94, fondu: 0 }],
  // Béliers et catapultes : leurs ferrures sont trop menues, la teinture n'y laissait que des taches.
  ram: [], catapult: [], solRam: [], solCatapult: [],
  // Le Mercenaire atlante : des écailles turquoise, pas d'or à changer.
  triton: [],
  // Les Gorvaks ne portent pas d'or : leurs os et leurs peaux n'ont pas à changer, seul leur fer change (EN_ACIER).
  // Gorvaks : le cuir et le bois peints ; leur peau verte (teinte 45 à 140) n'est jamais touchée, ni leur fourrure terne.
  ...Object.fromEntries(['orcVillager', 'orcMilitia', 'orcSpearman', 'orcArcher', 'orcCrossbowman', 'orcHorseArcher', 'orcScout', 'orcKnight',
    'orcChampion', 'orcPriest', 'orcPavoisier', 'orcFrondeur', 'orcSapeur', 'orcHydra'].map((m) => [m, CUIR])),
  orcRam: [], orcCatapult: [], magRam: [], magCatapult: [],
  // Boréens : ni leur peau, ni leur barbe, ni leur cuir. L'élan a ses bois ; l'ours, le fer de son harnais (FER_DE_L_OURS) ; à pied, la fourrure
  // grise et le fer (EN_FOURRURE). Le renne garde sa robe : rien n'y distingue la fourrure du cavalier du poitrail de la bête.
  norHorseArcher: [{ teinte: [24, 38], satMin: 0.3, lumMin: 0.6, lumMax: 0.97, fondu: 0 }],
  norScout: [], norRam: [], norCatapult: [], norHydra: [], norKnight: [],
  ...Object.fromEntries(EN_FOURRURE.map((m) => [m, []])),
  // Sans-Repos : pas d'or ; leurs os changent (OS).
  ...Object.fromEntries(['morVillager', 'morMilitia', 'morSpearman', 'morArcher', 'morCrossbowman', 'morHorseArcher', 'morScout', 'morKnight', 'morChampion', 'morPriest', 'morRam', 'morCatapult', 'morPavoisier', 'morFrondeur', 'morSapeur', 'morHydra'].map((m) => [m, []])),
  // Kazéens : la laque et l'or ; leurs engins restent comme ils sont (la teinture n'y laissait que des taches).
  ...Object.fromEntries(['samVillager', 'samMilitia', 'samSpearman', 'samArcher', 'samCrossbowman', 'samHorseArcher', 'samScout', 'samKnight',
    'samChampion', 'samPriest', 'samPavoisier', 'samFrondeur', 'samSapeur', 'samHydra'].map((m) => [m, [LAQUE, ...OR]])),
  samRam: [], samCatapult: [],
  ...Object.fromEntries(['junVillager', 'junMilitia', 'junSpearman', 'junArcher', 'junCrossbowman', 'junHorseArcher', 'junScout', 'junKnight',
    'junChampion', 'junPriest', 'junPavoisier', 'junFrondeur', 'junSapeur', 'junHydra'].map((m) => [m, [PLUMES, JADE, { ...OR[0], satMin: 0.6 }, OR[1]]])),
  junMilitia: FAUVE, junKnight: FAUVE, junScout: FAUVE, junHorseArcher: FAUVE,
  junHydra: [{ ...PLUMES, lumMax: 0.84 }, JADE, { ...OR[0], satMin: 0.6 }, OR[1]],   // (pas de peau à épargner : les reflets roses de sa crête sont aussi des plumes)
  junPavoisier: [PLUMES, JADE],   // (son casque est de bois blond, son bouclier de roseau : pas d'or à changer)
  junRam: [], junCatapult: [],
  // Astréens : l'étoffe violette, avec l'or de leurs galons.
  ...Object.fromEntries(['magVillager', 'magMilitia', 'magSpearman', 'magArcher', 'magCrossbowman', 'magHorseArcher', 'magScout', 'magKnight',
    'magChampion', 'magPriest', 'magPavoisier', 'magFrondeur', 'magSapeur', 'magHydra'].map((m) => [m, ETOFFE])),
};

/**
 * Les troupes en armure de plates n'ont presque pas d'or : chez elles, c'est
 * l'ACIER qui change de matière — tout ce qui est gris (saturation sous
 * `satMax`, l'effet s'éteignant sur `fondu` au-delà), entre deux clartés. Par
 * clé de MODELES.
 */
const ACIER = { satMax: 0.2, fondu: 0.1, lumMin: 0.26, lumMax: 0.9 };
const EN_ACIER = ['militia', 'champion', 'knight', 'magMilitia', 'magSpearman', 'magChampion', 'magPavoisier'];   // pas magKnight : sa licorne est blanche, elle prendrait la couleur
// Le fer des Gorvaks est bien plus gris que leurs peaux et leurs fourrures, qui commencent juste au-dessus.
const FER = { satMax: 0.07, fondu: 0.05, lumMin: 0.22, lumMax: 0.86 };
const EN_FER = ['orcMilitia', 'orcSpearman', 'orcCrossbowman', 'orcKnight', 'orcChampion', 'orcPavoisier'];
// Les Sans-Repos : leurs os, et le bois et le cuir qu'ils portent, tout ce qui tire sur le brun (`chaud`). Ni leurs feux verts, ni le fer, ni les linceuls.
const OS = { chaud: true, satMax: 0.62, fondu: 0.1, lumMin: 0.2, lumMax: 0.98, doux: 0.95 };
const OS_D_ARGENT = { vers: 220, sat: 0.1, lum: 1.04 };   // (l'argent laisse l'acier tel quel ; des os, il en fait du métal)
// Ces Solariens vont en tunique de lin et n'ont presque pas d'or : c'est leur lin blanc qui prend la couleur (pas l'archère montée : son cheval est blanc aussi).
const LIN = { satMax: 0.24, fondu: 0.08, lumMin: 0.42, lumMax: 1, doux: 0.72 };   // `doux` : une étoffe prend une couleur moins vive qu'un métal ; sous 0,42 de clarté, ce sont les reflets des cheveux
const EN_LIN = ['solVillager', 'solArcher', 'solFrondeur', 'solSapeur', 'solPriest'];
// La peau du Troll est presque aussi grise que ses bracelets : chez lui, seul le métal bien éclairé change.
const FER_CLAIR = { satMax: 0.05, fondu: 0.03, lumMin: 0.52, lumMax: 0.9 };

/**
 * Les teintures, par matière (leur nom et leur couleur dans les menus sont
 * avec les pièces, js/collections-config.js) : ce que chacune fait de l'or —
 * `vers` la teinte qui le remplace, `sat` et `lum` ce qui multiplie sa
 * saturation et sa clarté (voir retoucher, js/modele3d.js).
 */
export const TEINTURES = Object.freeze({
  argent: { sat: 0.08, lum: 1.1 },
  jade: { vers: 150, sat: 0.72, lum: 0.9 },
  obsidienne: { vers: 278, sat: 0.22, lum: 0.44 },
  amethyste: { vers: 280, sat: 0.8, lum: 0.92 },
  // Les teintures de saison : une par thème, au bout de la voie du Passe (js/progression-config.js,
  // saisons.route) — la pièce de la saison qui se voit à chaque partie. Choisies loin du bleu et du rouge
  // des camps, et loin des quatre de l'atelier : un vert de feu follet, un pourpre sombre, un blanc de neige.
  feuFollet: { vers: 96, sat: 0.9, lum: 1 },
  pourpre: { vers: 298, sat: 1, lum: 0.52 },
  neige: { vers: 60, sat: 0.04, lum: 1.6 },
});

/** Ce que chaque teinture fait de l'acier : sa teinte, sa saturation (posée, l'acier n'en a pas), sa clarté. L'argent le laisse tel quel. */
const SUR_L_ACIER = Object.freeze({
  jade: { vers: 150, sat: 0.4, lum: 0.9 },
  obsidienne: { vers: 278, sat: 0.2, lum: 0.46 },
  amethyste: { vers: 280, sat: 0.46, lum: 0.9 },
  feuFollet: { vers: 96, sat: 0.5, lum: 0.95 },
  pourpre: { vers: 298, sat: 0.65, lum: 0.56 },
  neige: { vers: 60, sat: 0.02, lum: 1.32 },
});

/** Ce qu'une teinture fait de l'acier (ou du lin blanc) de ce modèle : `{ vers, sat, lum, satMax, fondu, lumMin, lumMax }`, ou null. */
export function acierDeTeinture(id, modele) {
  const os = /^mor[A-Z]/.test(modele || '');
  const t = Object.prototype.hasOwnProperty.call(SUR_L_ACIER, id) ? SUR_L_ACIER[id] : os && id === 'argent' ? OS_D_ARGENT : null;
  const metal = EN_ACIER.includes(modele) ? ACIER : EN_FER.includes(modele) ? FER : os ? OS : EN_LIN.includes(modele) ? LIN : EN_FOURRURE.includes(modele) ? FOURRURE : modele === 'norKnight' ? FER_DE_L_OURS : modele === 'orcHydra' ? FER_CLAIR : null;
  return t && metal ? { ...metal, ...t, sat: t.sat * (metal.doux || 1) } : null;
}

/** Les règles d'une teinture pour un modèle (clé de MODELES) : ses fenêtres, ou celles de l'or, et ce que la teinture y change. [] : rien à teindre. */
export function reglesDeTeinture(id, modele) {
  const t = Object.prototype.hasOwnProperty.call(TEINTURES, id) ? TEINTURES[id] : null;
  if (!t) return [];
  const fenetres = Object.prototype.hasOwnProperty.call(FENETRES, modele) ? FENETRES[modele] : OR;
  return fenetres.map((f) => ({ ...f, ...t }));
}

/** Une couleur TSL (teinte en degrés, saturation et clarté de 0 à 1) en trois octets. */
function versRVB(teinte, sat, lum) {
  const q = lum < 0.5 ? lum * (1 + sat) : lum + sat - lum * sat, m = 2 * lum - q;
  const canal = (t) => {
    t = ((t % 6) + 6) % 6;
    return t < 1 ? m + (q - m) * t : t < 3 ? q : t < 4 ? m + (q - m) * (4 - t) : m;
  };
  const t = teinte / 60;
  return [Math.round(canal(t + 2) * 255), Math.round(canal(t) * 255), Math.round(canal(t - 2) * 255)];
}

/**
 * Teint les pixels d'une planche, en place (`p` : quatre octets par pixel) :
 * l'or selon `regles` (celles de reglesDeTeinture), puis l'acier selon `acier`
 * (acierDeTeinture) s'il y en a. Le tissu du camp (voir estDuCamp) et les pixels vides ne bougent pas. Rend le nombre de pixels changés. Pure : sert
 * aux tests.
 */
export function teindrePixels(p, regles, acier = null) {
  if ((!regles || !regles.length) && !acier) return 0;
  const avant = p.slice();
  if (regles && regles.length) retoucher(p, regles);
  let changes = 0;
  for (let i = 0; i < p.length; i += 4) {
    const a = avant[i + 3];
    const r = avant[i], g = avant[i + 1], b = avant[i + 2];
    if (a === 0 || estDuCamp(a)) {
      p[i] = r; p[i + 1] = g; p[i + 2] = b;
      continue;
    }
    if (acier && !(acier.chaud && !(r >= g && g >= b))) {
      // Un gris : sa clarté seule compte. Il prend la teinte et la saturation de la matière.
      const max = r > g ? (r > b ? r : b) : (g > b ? g : b), min = r < g ? (r < b ? r : b) : (g < b ? g : b);
      const somme = max + min, l = somme / 510;
      const sat = max === min ? 0 : somme > 255 ? (max - min) / (510 - somme) : (max - min) / somme;
      if (sat < acier.satMax + acier.fondu && l >= acier.lumMin && l <= acier.lumMax) {
        const poids = sat <= acier.satMax ? 1 : 1 - (sat - acier.satMax) / acier.fondu;
        const [r2, g2, b2] = versRVB(acier.vers, acier.sat, Math.min(1, l * acier.lum));
        p[i] = Math.round(r + (r2 - r) * poids); p[i + 1] = Math.round(g + (g2 - g) * poids); p[i + 2] = Math.round(b + (b2 - b) * poids);
      }
    }
    if (p[i] !== r || p[i + 1] !== g || p[i + 2] !== b) changes++;
  }
  return changes;
}
