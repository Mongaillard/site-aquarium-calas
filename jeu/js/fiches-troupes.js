// ---------------------------------------------------------------------------
// La fiche de chaque troupe : quatre phrases courtes, lues sur l'écran de la
// collection (js/progression-ecrans.js) — son rôle, ce qu'elle bat, ce qu'elle
// craint, comment bien s'en servir.
//
// Les autres troupes y sont citées par un jeton, `{militia}` ou `{militia:p}`
// (pluriel), remplacé par le nom que le peuple du joueur leur donne : un
// Solarien lit « Méharistes » là où un Atlante lit « Cavaliers ». On écrit donc
// les jetons au pluriel derrière « les », « des », « aux », « tes » — jamais
// derrière un article qui s'accorde ou s'élide. Les chiffres cités sont ceux de
// js/config.js (bonus, portée) : test/fiches-coffres.test.js les recoupe.
//
// Le français est la source : dans une autre langue, les titres et les phrases
// sont remplacés une fois, à la fin de ce module, par leur traduction
// (js/langue.js ; cahier js/langues/<langue>/fiches.js). La traduction garde les
// jetons, au singulier ou au pluriel selon ce que sa grammaire demande.
// ---------------------------------------------------------------------------

import { nomDe } from './config.js';
import { LANGUE, txt } from './langue.js';

export const RUBRIQUES = [['role', 'Rôle'], ['bat', 'Bat'], ['craint', 'Craint'], ['conseil', 'Conseil']];

export const FICHES = {
  villager: {
    role: 'Récolte le bois, les vivres et l’or, construit et répare : sans ouvriers, ni cité ni armée.',
    bat: 'Personne : au combat, un ouvrier ne vaut que contre un autre ouvrier.',
    craint: 'Tout soldat, et d’abord la cavalerie, qui le rattrape.',
    conseil: 'Formes-en sans arrêt au début, garde-les près d’une tour, et sonne la cloche quand l’ennemi approche.',
  },
  militia: {
    role: 'Le fantassin de base : bon marché, disponible dès le premier âge, il tient la ligne.',
    bat: 'Les {spearman:p}, et les tireurs dès qu’il arrive au contact.',
    craint: 'Les {knight:p}, les {champion:p} et les {crossbowman:p}, qui percent son armure.',
    conseil: 'En nombre et tôt : c’est ta première armée. À l’Âge des Châteaux, passe aux {champion:p}.',
  },
  spearman: {
    role: 'Le tueur de cavalerie : bon marché, et sans or.',
    bat: 'Toute la cavalerie (+10) et les engins de siège (+6).',
    craint: 'Les {militia:p}, les {champion:p} et les tireurs : il n’a aucune armure.',
    conseil: 'Place-le devant tes tireurs et tes engins, là où la cavalerie viendra charger.',
  },
  archer: {
    role: 'Le tireur de base : il frappe à 5 cases, avant que l’ennemi ne le touche.',
    bat: 'L’infanterie sans armure tenue à distance : {spearman:p}, {sapeur:p}, {militia:p}.',
    craint: 'La cavalerie qui lui tombe dessus, les {frondeur:p}, et les {pavoisier:p}, que ses flèches n’entament pas.',
    conseil: 'Toujours derrière une ligne de fantassins ; recule dès qu’on arrive au contact.',
  },
  scout: {
    role: 'Le plus rapide, et celui qui voit le plus loin : il explore et repère l’ennemi.',
    bat: 'Les ouvriers isolés et les tireurs sans escorte.',
    craint: 'Les {spearman:p} et tout vrai soldat : il frappe peu.',
    conseil: 'Fais-lui faire le tour de la carte dès le début ; ensuite, poste-le sur les routes d’attaque.',
  },
  knight: {
    role: 'La cavalerie lourde : rapide, solide, elle frappe fort.',
    bat: 'Les tireurs (+4), les ouvriers, les engins de siège (+5) et les {pavoisier:p}.',
    craint: 'Les {spearman:p} avant tout (+10 contre la cavalerie), et les {triton:p} (+6).',
    conseil: 'Contourne la ligne adverse et fonce sur ses tireurs et ses engins ; évite les lances.',
  },
  champion: {
    role: 'L’infanterie lourde : beaucoup de points de vie, une bonne armure, de gros dégâts.',
    bat: 'Les {militia:p}, les {spearman:p}, les {pavoisier:p}, et les tireurs une fois au contact.',
    craint: 'Les {crossbowman:p} (+8 contre l’infanterie), les {catapult:p} s’il reste groupé, les {hydra:p}.',
    conseil: 'Le cœur de ton armée à l’Âge des Châteaux : fais-le avancer en premier, les tireurs derrière.',
  },
  crossbowman: {
    role: 'Le tireur lourd : 6 cases de portée, et un carreau qui perce l’armure.',
    bat: 'Toute l’infanterie (+8), jusqu’aux {champion:p} et aux {pavoisier:p}.',
    craint: 'La cavalerie, les {frondeur:p} (+6 contre les tireurs), et tout ce qui arrive pendant qu’il recharge.',
    conseil: 'Peu nombreux mais bien protégés : il recharge lentement, chaque carreau doit porter.',
  },
  priest: {
    role: 'Soigne tes troupes blessées, à 4 cases : 8 points de vie par geste.',
    bat: 'Personne : pas d’arme, pas d’attaque.',
    craint: 'Tout ce qui l’atteint : cavalerie, tireurs, engins.',
    conseil: 'Deux ou trois derrière ta ligne font durer ton armée bien plus longtemps ; jamais devant.',
  },
  ram: {
    role: 'L’engin qui abat les bâtiments (+35) et encaisse les flèches.',
    bat: 'Les bâtiments et les tours, dont les flèches ne lui font presque rien.',
    craint: 'Les {spearman:p} (+6), les {knight:p} (+5) et les {sapeur:p} (+8) : au contact, il est sans défense.',
    conseil: 'Escorte-le jusqu’aux murs, puis vise les tours et les bâtiments qui forment des troupes.',
  },
  triton: {
    role: 'Un fantassin robuste au trident, entre les {militia:p} et les {champion:p}.',
    bat: 'La cavalerie (+6), les {militia:p}, les {spearman:p}.',
    craint: 'Les {champion:p}, les {crossbowman:p}, les tireurs en nombre.',
    conseil: 'Mêle-le à ta première ligne dès l’Âge Féodal : il arrête les charges que les {militia:p} ne tiennent pas.',
  },
  horseArcher: {
    role: 'Un tireur à cheval : la portée des {archer:p}, la vitesse de la cavalerie.',
    bat: 'Les fantassins lents, qu’il harcèle sans se laisser rattraper, et les ouvriers.',
    craint: 'Les {frondeur:p} (+6), les {spearman:p} s’ils l’accrochent, les tireurs en nombre : il a peu d’armure.',
    conseil: 'Tire, recule, recommence : ne le laisse jamais immobile au contact.',
  },
  catapult: {
    role: 'L’artillerie : un boulet qui frappe toute une zone, à 7 cases.',
    bat: 'Les bâtiments (+34) et les troupes groupées à l’arrêt.',
    craint: 'Tout ce qui arrive au contact : {knight:p}, {champion:p}, {sapeur:p}. Une troupe en marche esquive le boulet.',
    conseil: 'Loin derrière, bien gardée. Ne tire jamais dans une mêlée où tu as des hommes : le boulet les blesse aussi.',
  },
  hydra: {
    role: 'Un monstre qui encaisse comme une escouade et mord 3 ennemis à la fois.',
    bat: 'Les mêlées serrées, l’infanterie légère, les bâtiments (+9).',
    craint: 'Les tireurs en nombre qui la visent ensemble, et le harcèlement : elle est lente.',
    conseil: 'Lance-la au cœur de la mêlée, puis retire-la blessée : hors du combat, elle se soigne seule. Elle occupe 3 places.',
  },
  pavoisier: {
    role: 'Un mur : son grand bouclier arrête presque toutes les flèches.',
    bat: 'Les {archer:p}, les {frondeur:p} et les tours.',
    craint: 'Les {knight:p}, les {champion:p}, les {catapult:p} — et les {crossbowman:p}, qui percent son bouclier.',
    conseil: 'Devant, face aux tireurs et aux tours : il encaisse pendant que le reste de l’armée frappe. Seul, il ne tue rien.',
  },
  frondeur: {
    role: 'Le tireur sans or : une portée courte, mais il chasse les autres tireurs.',
    bat: 'Les {archer:p}, les {crossbowman:p} et les {horseArcher:p} (+6).',
    craint: 'Tout ce qui arrive au contact, et les {pavoisier:p}.',
    conseil: 'Poste-le face aux tireurs adverses, derrière tes fantassins. Il coûte peu : formes-en beaucoup.',
  },
  sapeur: {
    role: 'Un coureur qui s’en prend aux murs et aux engins.',
    bat: 'Les bâtiments (+10) et les engins de siège (+8).',
    craint: 'Tout soldat, et les tours : ni armure, ni points de vie.',
    conseil: 'Fais-le passer pendant que ton armée occupe l’ennemi, droit sur ses engins ou sur un bâtiment isolé.',
  },
};

/**
 * Les fiches qu'un peuple réécrit : ce n'est pas la même créature — le Sphinx
 * des Solariens n'est pas « elle », il ne mord pas : sa patte balaie tout ce
 * qui se tient devant lui (World.balayer), et il ne se soigne pas seul. Le
 * Troll des Gorvaks n'assomme qu'un ennemi à la fois ; le Dragon des Astréens
 * tire de loin ; le Géant des Boréens rend cassant ce qu'il frappe ; le Dragon d'os laisse sortir des squelettes ; le Dragon à la perle brûle toute une ligne ; le Serpent à plumes vole par-dessus les murs.
 */
export const FICHES_CIV = {
  solarien: {
    hydra: {
      role: 'Un monstre qui encaisse comme une escouade et frappe tous les ennemis devant lui.',
      bat: 'Les mêlées serrées, l’infanterie légère, les bâtiments (+9).',
      craint: 'Les tireurs en nombre qui le visent ensemble, et le harcèlement : il est lent, et ne se soigne pas seul.',
      conseil: 'Lance-le là où l’ennemi se serre, des {priest:p} derrière : sa patte les touche tous. Il occupe 3 places.',
    },
  },
  orque: {
    hydra: {
      role: 'Un géant qui encaisse comme une escouade et assomme un ennemi à chaque coup.',
      bat: 'Les bâtiments (+22), les {knight:p} et les {champion:p} : un seul coup leur fait très mal.',
      craint: 'Les troupes nombreuses et bon marché : il n’en frappe qu’une à la fois, lentement. Et les tireurs, qui le visent de loin.',
      conseil: 'Envoie-le sur les murs et les tours, des {militia:p} autour de lui contre la foule. Il occupe 3 places.',
    },
  },
  mage: {
    hydra: {
      role: 'Un dragon qui encaisse comme une escouade et crache son feu à 4 cases.',
      bat: 'L’infanterie et les engins, qu’il brûle avant qu’ils n’arrivent au contact.',
      craint: 'Les {knight:p} qui lui foncent dessus, et les tireurs qui portent plus loin que lui.',
      conseil: 'Garde-le derrière tes {champion:p} : il frappe par-dessus leurs têtes. Il occupe 3 places.',
    },
  },
  boreen: {
    hydra: {
      role: 'Un géant de glace qui encaisse comme deux escouades : son coup laisse l’ennemi cassant pendant 3 secondes.',
      bat: 'Les {champion:p}, les {knight:p} et les bâtiments (+9), quand le reste de l’armée achève ce qu’il a rendu cassant.',
      craint: 'Les tireurs en nombre et tout ce qui court : il est le plus lent de tous, et ne se soigne pas seul.',
      conseil: 'Fais-le marcher en tête, tes {champion:p} sur ses talons : ce qu’il frappe se brise sous leurs coups. Il occupe 3 places.',
    },
  },
  mort: {
    hydra: {
      role: 'Un dragon mort qui se bat encore : il encaisse comme une escouade et crache son feu à 3 cases.',
      bat: 'L’infanterie serrée et les engins, qu’il brûle avant qu’ils n’arrivent au contact.',
      craint: 'Les {knight:p} qui lui foncent dessus, et les tireurs en nombre.',
      conseil: 'Envoie-le au plus fort de la mêlée : même abattu, il laisse sortir quatre {militia:p}. Il occupe 3 places.',
    },
  },
  samourai: {
    hydra: {
      role: 'Un long dragon qui encaisse comme une escouade ; son feu brûle tous les ennemis alignés devant lui, jusqu’à 4 cases.',
      bat: 'Les colonnes qui arrivent de face, et les engins derrière leur escorte.',
      craint: 'Les {knight:p} qui le prennent de côté, et les tireurs bien écartés les uns des autres.',
      conseil: 'Garde-le un pas derrière tes {militia:p} : ils retiennent l’ennemi, il brûle toute sa ligne. Il occupe 3 places.',
    },
  },
  ocelan: {
    hydra: {
      role: 'Un serpent géant qui vole par-dessus les murs, les bois et les rivières, et encaisse comme une escouade.',
      bat: 'Les tireurs et les engins mal gardés, et les bâtiments (+12) que l’ennemi croit à l’abri derrière ses murs.',
      craint: 'Les tireurs en nombre qui le visent ensemble, et la foule : il ne mord qu’un ennemi à la fois.',
      conseil: 'Passe là où il n’y a pas de chemin et frappe l’arrière de la cité, tes {militia:p} à la porte. Il occupe 3 places.',
    },
  },
};

/** Remplace les jetons `{type}` et `{type:p}` par le nom que ce peuple donne à la troupe. */
export function nommer(texte, civ) {
  return texte.replace(/\{([A-Za-z]+)(:p)?\}/g, (_, type, pluriel) => nomDe(type, civ, pluriel ? 2 : 1));
}

/**
 * La fiche d'une troupe pour ce peuple : `[{ cle, titre, texte }, …]` dans
 * l'ordre des rubriques, ou null si la troupe n'en a pas.
 */
export function ficheDeTroupe(type, civ) {
  const commune = Object.prototype.hasOwnProperty.call(FICHES, type) ? FICHES[type] : null;
  if (!commune) return null;
  const propres = Object.prototype.hasOwnProperty.call(FICHES_CIV, civ) ? FICHES_CIV[civ] : null;
  const fiche = propres && Object.prototype.hasOwnProperty.call(propres, type) ? propres[type] : commune;
  // (Une espace insécable devant « : » et « ; » : la ponctuation ne passe jamais seule à la ligne.)
  return RUBRIQUES.map(([cle, titre]) => ({ cle, titre, texte: nommer(fiche[cle], civ).replace(/ ([:;])/g, '\u00a0$1') }));
}

// --- La langue -----------------------------------------------------------------

/**
 * Passe sur chaque texte des fiches : `visite(objet, champ)` — le titre de
 * chaque rubrique, puis chaque phrase des fiches communes et de celles qu'un
 * peuple réécrit. Sert à traduire (ci-dessous) et à recenser ce qui est à
 * traduire (outils/langues.mjs).
 */
export function textesATraduire(visite) {
  for (const rubrique of RUBRIQUES) visite(rubrique, 1);
  const fiches = [...Object.values(FICHES), ...Object.values(FICHES_CIV).flatMap((propres) => Object.values(propres))];
  for (const fiche of fiches) for (const [cle] of RUBRIQUES) visite(fiche, cle);
}

if (LANGUE !== 'fr') textesATraduire((objet, champ) => { objet[champ] = txt(objet[champ]); });
