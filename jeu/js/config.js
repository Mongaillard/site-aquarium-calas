// ---------------------------------------------------------------------------
// Données de jeu : unités, bâtiments, technologies, âges, équilibrage.
// Tout est exprimé en unités « logiques » :
//   - distances et portées en cases (TILE pixels monde par case)
//   - vitesses en cases/seconde
//   - temps en secondes
// ---------------------------------------------------------------------------

import { LANGUE, txt, accord, SANS_TRADUCTION } from './langue.js';

export const TILE = 32;
export const TICKS_PER_SECOND = 20;
export const TICK_MS = 1000 / TICKS_PER_SECOND;
export const POP_MAX = 60;

export const RESOURCES = ['food', 'wood', 'gold'];

/**
 * Attitudes de combat, celles des jeux du genre : elles décident si une unité
 * engage d'elle-même, jusqu'où elle poursuit et si elle revient à son poste.
 *   chase : distance maximale de poursuite (en cases) depuis le point de garde
 */
export const STANCES = {
  aggressive: {
    id: 'aggressive', name: 'Agressif', short: 'Agressif', icon: 'aggressive', chase: 9,
    desc: 'Engage tout ennemi en vue et le poursuit loin.',
  },
  defensive: {
    id: 'defensive', name: 'Défensif', short: 'Défensif', icon: 'defensive', chase: 4,
    desc: 'Engage ce qui approche, puis revient à son poste.',
  },
  standGround: {
    id: 'standGround', name: 'Position tenue', short: 'Tenir', icon: 'standGround', chase: 0,
    desc: 'Ne bouge pas : ne frappe que ce qui entre à portée.',
  },
  passive: {
    id: 'passive', name: 'Sans attaque', short: 'Passif', icon: 'passive', chase: 0,
    desc: 'N’attaque jamais de sa propre initiative.',
  },
};

export const DEFAULT_STANCE = { villager: 'passive', military: 'aggressive' };

/** Rendement décroissant des bâtisseurs : n ouvriers valent n^0,75 ouvriers. */
export const BUILDER_EXPONENT = 0.75;

export const RESOURCE_LABELS = {
  food: 'Nourriture',
  wood: 'Bois',
  gold: 'Or',
};

/**
 * Illustrations de personnage, quand il en existe une : elles remplacent
 * l'icône dans le panneau de sélection. Tout type absent retombe sur son
 * icône — le jeu ne dépend d'aucune image pour fonctionner.
 */
export const PORTRAITS = {
  villager: 'assets/portrait-villageois.webp',
  archer: 'assets/portrait-archer.webp',
  militia: 'assets/portrait-milicien.webp',
  hydra: 'assets/portrait-hydre.webp',
  priest: 'assets/portrait-pretresse.webp',
  knight: 'assets/portrait-cavalier.webp',
  spearman: 'assets/portrait-lancier.webp',
  champion: 'assets/portrait-champion.webp',
  scout: 'assets/portrait-eclaireur.webp',
  catapult: 'assets/portrait-catapulte.webp',
  crossbowman: 'assets/portrait-arbaletrier.webp',
  horseArcher: 'assets/portrait-archer-monte.webp',
  ram: 'assets/portrait-belier.webp',
  pavoisier: 'assets/portrait-pavoisier.webp',
  frondeur: 'assets/portrait-frondeur.webp',
  sapeur: 'assets/portrait-sapeur.webp',
  triton: 'assets/portrait-triton.webp',
  bateauPeche: 'assets/portrait-bateau-peche.webp',
  trireme: 'assets/portrait-trireme.webp',
  grandNavire: 'assets/portrait-grand-navire.webp',
};

export const RESOURCE_ICONS = { food: 'food', wood: 'wood', gold: 'gold' };

// --- Âges -------------------------------------------------------------------

// Un âge se mérite : son prix, et `requis` — des bâtiments TERMINÉS de l'âge en
// cours : tous ceux de `types`, ou `nombre` d'entre eux, au choix, quand il est
// donné (voir World.conditionAge). Sans cela il n'y avait qu'une ouverture :
// tout le monde à la nourriture, et le stock de départ de l'Express payait
// l'Âge des Châteaux à la première seconde.
export const AGES = [
  { id: 0, name: 'Âge Sombre', short: 'I' },
  { id: 1, name: 'Âge Féodal', short: 'II', cost: { food: 400 }, time: 40,
    requis: { types: ['barracks', 'mill'] } },
  { id: 2, name: 'Âge des Châteaux', short: 'III', cost: { food: 600, gold: 200 }, time: 55,
    requis: { types: ['archery', 'stable', 'blacksmith', 'temple'], nombre: 2 } },
];

// --- Échelle -----------------------------------------------------------------
// Un personnage n'est pas à l'échelle des maisons, il l'est dans leur esprit : assez petit pour qu'elles paraissent
// grandes, assez grand pour se lire au doigt. Le rapport est celui d'Age of Empires II, mesuré sur ses images : une
// maison y a trois à quatre fois la hauteur d'un villageois. Les images et les modèles sortent tous de l'atelier à
// 25,65 pixels monde par mètre ; ces deux nombres les ramènent à l'échelle du jeu, dans les deux vues. Ils ne changent
// que ce qu'on voit : la place que chacun occupe (`radius`), sa portée et sa vitesse n'en dépendent pas.
export const TAILLE_TROUPES = 0.64;   // les gens, les bêtes, les montures, les engins
export const TAILLE_NAVIRES = 0.8;    // les navires, équipage compris
/** L'échelle à laquelle se montre une troupe (ou un navire) de cette fiche. */
export const tailleDe = (def) => (def && def.naval ? TAILLE_NAVIRES : TAILLE_TROUPES);

// --- Unités -----------------------------------------------------------------
//  class    : catégorie utilisée pour les bonus de dégâts
//  attackType: 'melee' ou 'pierce' (confronté à l'armure correspondante)
//  bonus    : dégâts supplémentaires contre une catégorie
//  bonusType: dégâts supplémentaires contre un TYPE précis, en plus de `bonus`
//             (voir computeDamage) — quand la catégorie ne dit pas la cible

export const UNIT_TYPES = {
  villager: {
    id: 'villager', name: 'Villageois', icon: 'villager', class: 'villager',
    cost: { food: 50 }, trainTime: 20, hp: 45, speed: 1.15,
    attack: 3, attackType: 'melee', range: 0.7, attackSpeed: 2.0,
    meleeArmor: 0, pierceArmor: 0, los: 5, radius: 9,
    carry: 10, gather: { wood: 0.55, gold: 0.50, food: 0.50 },
    from: 'towncenter', age: 0,
    desc: 'Récolte, construit et répare. La base de toute économie.',
  },
  militia: {
    id: 'militia', name: 'Milicien', icon: 'militia', class: 'infantry',
    cost: { food: 60, gold: 20 }, trainTime: 16, hp: 45, speed: 1.0,
    attack: 5, attackType: 'melee', range: 0.8, attackSpeed: 1.8,
    meleeArmor: 1, pierceArmor: 1, los: 5, radius: 9,
    from: 'barracks', age: 0,
    desc: 'Fantassin polyvalent et bon marché.',
  },
  spearman: {
    id: 'spearman', name: 'Lancier', icon: 'spearman', class: 'infantry',
    cost: { food: 35, wood: 25 }, trainTime: 14, hp: 45, speed: 1.0,
    attack: 4, attackType: 'melee', range: 1.0, attackSpeed: 2.0,
    bonus: { cavalry: 10, siege: 6 },
    meleeArmor: 0, pierceArmor: 0, los: 5, radius: 9,
    from: 'barracks', age: 1,
    desc: 'Redoutable contre la cavalerie et les engins de siège.',
  },
  // L'unité de l'Atelier 3D : un homme-poisson venu de l'Atlantide. Pas de
  // planche dessinée, seulement son modèle animé (js/modele3d.js).
  triton: {
    id: 'triton', name: 'Atlante', icon: 'triton', class: 'infantry',
    cost: { food: 55, gold: 35 }, trainTime: 18, hp: 60, speed: 1.05,
    attack: 6, attackType: 'melee', range: 1.1, attackSpeed: 2.0,
    bonus: { cavalry: 6 },
    meleeArmor: 1, pierceArmor: 1, los: 5, radius: 10,
    from: 'barracks', age: 1,
    desc: 'Homme-poisson au trident, venu de l’Atlantide : robuste, et sa longue arme tient la cavalerie à distance.',
  },
  archer: {
    id: 'archer', name: 'Archer', icon: 'archer', class: 'archer',
    cost: { wood: 25, gold: 45 }, trainTime: 18, hp: 30, speed: 1.0,
    attack: 4, attackType: 'pierce', range: 5, attackSpeed: 2.0,
    bonus: { infantry: 1 },
    meleeArmor: 0, pierceArmor: 0, los: 6, radius: 8,
    projectile: true,
    from: 'archery', age: 1,
    desc: 'Tire à distance. Fragile au corps à corps.',
  },
  // L'Arbalétrier : un carreau lourd, lent à recharger, qui perce les armures —
  // la réponse de l'Archerie à l'infanterie lourde.
  crossbowman: {
    id: 'crossbowman', name: 'Arbalétrier', icon: 'crossbowman', class: 'archer',
    cost: { wood: 40, gold: 60 }, trainTime: 22, hp: 40, speed: 0.95,
    attack: 9, attackType: 'pierce', range: 6, attackSpeed: 3.2,
    bonus: { infantry: 8 },
    meleeArmor: 0, pierceArmor: 1, los: 7, radius: 9,
    projectile: true,
    from: 'archery', age: 2,
    desc: 'Un carreau lourd, de plus loin que l’archer : il perce l’armure de l’infanterie. Lent à recharger.',
  },
  // L'Archer monté : la portée d'un archer, les jambes d'un cheval. Il harcèle
  // et s'esquive ; les lanciers le fauchent comme toute cavalerie.
  horseArcher: {
    id: 'horseArcher', name: 'Archer monté', pluriel: 'Archers montés', icon: 'horseArcher', class: 'cavalry',
    cost: { wood: 50, gold: 70 }, trainTime: 26, hp: 60, speed: 1.45,
    attack: 5, attackType: 'pierce', range: 5, attackSpeed: 2.0,
    meleeArmor: 0, pierceArmor: 1, los: 7, radius: 11,
    projectile: true,
    from: 'archery', age: 2,
    desc: 'Archer à cheval : rapide, il tire puis s’esquive — idéal pour harceler. Craint les lanciers.',
  },
  scout: {
    id: 'scout', name: 'Éclaireur', icon: 'scout', class: 'cavalry',
    cost: { food: 80 }, trainTime: 20, hp: 45, speed: 1.75,
    attack: 3, attackType: 'melee', range: 0.9, attackSpeed: 2.2,
    meleeArmor: 0, pierceArmor: 2, los: 9, radius: 10,
    from: 'stable', age: 1,
    desc: 'Très rapide et large champ de vision : idéal pour explorer.',
  },
  knight: {
    id: 'knight', name: 'Cavalier', icon: 'knight', class: 'cavalry',
    cost: { food: 60, gold: 75 }, trainTime: 22, hp: 100, speed: 1.5,
    attack: 10, attackType: 'melee', range: 0.9, attackSpeed: 1.8,
    bonus: { archer: 4, villager: 2, siege: 5 },
    meleeArmor: 2, pierceArmor: 2, los: 6, radius: 11,
    from: 'stable', age: 2,
    desc: 'Cavalerie lourde. Fonce sur les archers et les villageois.',
  },
  champion: {
    id: 'champion', name: 'Champion', icon: 'champion', class: 'infantry',
    cost: { food: 70, gold: 50 }, trainTime: 22, hp: 85, speed: 0.95,
    attack: 9, attackType: 'melee', range: 0.8, attackSpeed: 1.8,
    meleeArmor: 2, pierceArmor: 2, los: 5, radius: 10,
    from: 'barracks', age: 2,
    desc: 'Infanterie lourde en armure complète : tient la ligne là où le milicien plie.',
  },
  ram: {
    id: 'ram', name: 'Bélier', icon: 'ram', class: 'siege',
    cost: { wood: 160, gold: 75 }, trainTime: 26, hp: 200, speed: 0.6,
    attack: 4, attackType: 'melee', range: 1.2, attackSpeed: 4.0,
    bonus: { building: 35 },
    meleeArmor: 2, pierceArmor: 7, los: 4, radius: 13,
    from: 'siege', age: 2,
    desc: 'Démolit les bâtiments. Lent et vulnérable aux lanciers.',
  },
  // La créature de l'Atelier 3D : sept têtes sur trois cous, invoquée au
  // Temple. Lente à venir et chère, elle vaut une escouade — et en occupe la
  // place : trois de population (`pop`, 1 pour toute autre unité). Ses trois
  // cous mordent chacun leur ennemi : `morsures` troupes par coup, sa cible et
  // ses voisines devant elle (voir World.morsuresVoisines). Chaque morsure est
  // plus faible que son ancienne morsure unique (14), le bonus contre les
  // bâtiments compense : un mur, lui, n'est mordu qu'une fois.
  hydra: {
    id: 'hydra', name: 'Hydre', icon: 'hydra', class: 'monster',
    cost: { food: 200, gold: 200 }, trainTime: 45, hp: 280, speed: 0.9,
    attack: 11, attackType: 'melee', range: 1.3, attackSpeed: 2.0, morsures: 3,
    bonus: { building: 9 },
    meleeArmor: 2, pierceArmor: 2, los: 6, radius: 16, pop: 3,
    from: 'temple', age: 2,
    desc: 'Monstre à sept têtes invoqué au Temple : encaisse comme une escouade et mord jusqu’à trois ennemis à la fois. Occupe 3 places de population.',
  },
  // La Prêtresse ne se bat pas : elle soigne. Son « coup » est un soin — même
  // portée, même cadence que l'attaque d'une autre unité, mais sa cible est un
  // allié blessé, à qui chaque geste rend `heal` points de vie.
  priest: {
    id: 'priest', name: 'Prêtresse', icon: 'priest', class: 'support',
    cost: { food: 40, gold: 80 }, trainTime: 28, hp: 30, speed: 0.95,
    attack: 0, attackType: 'melee', range: 4, attackSpeed: 2.0, heal: 8,
    meleeArmor: 0, pierceArmor: 0, los: 6, radius: 8,
    from: 'temple', age: 1,
    desc: 'Soigne les unités blessées à portée : 8 points de vie toutes les 2 s. Sans défense : dans un groupe, elle reste derrière la troupe.',
  },
  // La Catapulte : un boulet lancé sur un POINT (là où se tenait la cible),
  // qui blesse tout ce qui s'y trouve à l'arrivée dans un rayon de `splash`
  // cases — ses propres troupes comprises (voir World.impactDeZone). Une
  // troupe qui bouge l'esquive ; un bâtiment, jamais.
  catapult: {
    id: 'catapult', name: 'Catapulte', icon: 'catapult', class: 'siege',
    cost: { wood: 180, gold: 110 }, trainTime: 30, hp: 70, speed: 0.55,
    attack: 26, attackType: 'melee', range: 7, attackSpeed: 5.0,
    bonus: { building: 34 },
    meleeArmor: 0, pierceArmor: 6, los: 8, radius: 13,
    projectile: true, splash: 0.8,
    from: 'siege', age: 2,
    desc: 'Lance des boulets de loin : dégâts de zone, redoutable contre les bâtiments et les troupes à l’arrêt. Un soldat ou un rang en marche l’esquive (pas une colonne profonde), et le boulet blesse aussi vos hommes. Lente, sans défense au corps à corps.',
  },
  // Les trois troupes des ligues 6 à 8 (voir js/progression-config.js). Leurs
  // valeurs sont des hypothèses de départ, à régler. L'ordinateur ne les forme
  // pas de lui-même : seulement quand la partie les lui donne (World, option
  // `troupesEnPlus`) — sans elle, une partie est celle d'avant.
  //
  // Le Pavoisier : un mur. Son grand bouclier arrête les flèches des archers et
  // des tours (armure perforante 6) ; il avance lentement et frappe peu.
  pavoisier: {
    id: 'pavoisier', name: 'Pavoisier', icon: 'pavoisier', class: 'infantry',
    cost: { food: 60, gold: 40 }, trainTime: 20, hp: 70, speed: 0.85,
    attack: 4, attackType: 'melee', range: 0.8, attackSpeed: 2.0,
    meleeArmor: 1, pierceArmor: 6, los: 5, radius: 10,
    from: 'barracks', age: 1,
    desc: 'Fantassin au grand bouclier : un mur contre les flèches des archers et des tours. Lent, il frappe peu — cavaliers, champions et catapultes l’enfoncent.',
  },
  // Le Frondeur : le tireur du pauvre, sans or. Ses pierres valent peu, sauf
  // contre les tireurs d'en face — les archers par leur classe, l'Archer monté
  // par son type : il est de la cavalerie, d'où `bonusType`.
  frondeur: {
    id: 'frondeur', name: 'Frondeur', icon: 'frondeur', class: 'archer',
    cost: { food: 30, wood: 30 }, trainTime: 16, hp: 30, speed: 1.05,
    attack: 3, attackType: 'pierce', range: 4, attackSpeed: 2.0,
    bonus: { archer: 6 }, bonusType: { horseArcher: 6 },
    meleeArmor: 0, pierceArmor: 1, los: 6, radius: 8,
    projectile: true,
    from: 'archery', age: 1,
    desc: 'Tireur bon marché : ses pierres abattent les archers et les archers montés. Portée courte, et rien pour se défendre au corps à corps.',
  },
  // Le Sapeur : il court aux murs et aux engins, et ne tient pas sous les
  // coups — 35 points de vie, aucune armure.
  sapeur: {
    id: 'sapeur', name: 'Sapeur', icon: 'sapeur', class: 'infantry',
    cost: { food: 50, gold: 40 }, trainTime: 18, hp: 35, speed: 1.3,
    attack: 3, attackType: 'melee', range: 0.8, attackSpeed: 2.0,
    // +10 contre les bâtiments : à prix égal, une fois et demie plus vite que
    // le bélier sur un bâtiment sans défense — et bien plus vite rendu sur
    // place —, mais une tour lui prend ses hommes là où le bélier ne craint
    // rien. À +25 (première valeur essayée), cinq sapeurs rasaient une caserne
    // trois fois plus vite que deux béliers, et huit le bâtiment principal
    // d'une partie Express en dix secondes.
    bonus: { building: 10, siege: 8 },
    meleeArmor: 0, pierceArmor: 0, los: 5, radius: 9,
    from: 'barracks', age: 2,
    desc: 'Rapide, il sape les bâtiments et brise les engins de siège. Très fragile : tout soldat l’abat en quelques coups.',
  },
  // Les animaux vivent sur la carte : ni produits, ni comptés dans la
  // population, sans camp (voir Animal, entities.js). `food` est ce que rend
  // leur carcasse ; un animal `sauvage` fuit quand on le frappe, un
  // `capturable` devient le bien du premier joueur qui l'approche.
  deer: {
    id: 'deer', name: 'Cerf', icon: 'food', class: 'animal',
    cost: {}, trainTime: 0, hp: 15, speed: 1.35,
    attack: 0, attackType: 'melee', range: 0, attackSpeed: 1,
    meleeArmor: 0, pierceArmor: 0, los: 1, radius: 8,
    food: 140, sauvage: true, patureCases: 2.5,
    desc: 'Gibier : sa carcasse vaut 140 de nourriture. Envoyez des villageois le chasser — il détale quand on le frappe, puis s’arrête.',
  },
  pig: {
    id: 'pig', name: 'Cochon', icon: 'food', class: 'animal',
    cost: {}, trainTime: 0, hp: 9, speed: 0.6,
    attack: 0, attackType: 'melee', range: 0, attackSpeed: 1,
    meleeArmor: 0, pierceArmor: 0, los: 2, radius: 8,
    food: 100, capturable: true, patureCases: 1.5,
    desc: 'Approchez un villageois pour le capturer, menez-le au village, puis faites-le abattre par un villageois : 100 de nourriture.',
  },
  // --- La flotte : formée au Port, elle ne quitte jamais l'eau (`naval` : la carte marine qu'elle suit, voir
  // js/mer.js — 'mer' : toute l'eau ; 'large' : à une case au moins de la terre ; 'haute' : à deux).
  // `longueur` : de l'étrave à la poupe, en pixels monde (à TAILLE_NAVIRES), pour le doigt et l'anneau de sélection ;
  // `transport` : les places à bord pour des troupes et des ouvriers, et la hauteur du pont, où va la passerelle (js/transport.js). ---
  bateauPeche: {
    id: 'bateauPeche', name: 'Bateau de pêche', pluriel: 'Bateaux de pêche', icon: 'bateauPeche', class: 'ship',
    cost: { wood: 60 }, trainTime: 20, hp: 60, speed: 1.5,
    attack: 0, attackType: 'melee', range: 0, attackSpeed: 2.0,
    meleeArmor: 0, pierceArmor: 2, los: 6, radius: 21, longueur: 74,
    naval: 'mer', peche: true, carry: 20, gather: { food: 0.7 },
    from: 'port', age: 0,
    desc: 'Pêche sur les bancs de poissons et rapporte la viande au port. Sans défense.',
  },
  trireme: {
    id: 'trireme', name: 'Trirème', icon: 'trireme', class: 'ship',
    cost: { wood: 90, gold: 40 }, trainTime: 26, hp: 150, speed: 1.75,
    attack: 7, attackType: 'pierce', range: 5, attackSpeed: 1.8,
    bonus: { ship: 3 },
    meleeArmor: 1, pierceArmor: 4, los: 8, radius: 30, longueur: 131, pop: 2,
    naval: 'large', projectile: true, transport: { places: 8, pont: 15 },
    from: 'port', age: 1,
    desc: 'Navire de guerre rapide : ses archers tirent sur les navires et sur les rives. Transporte 8 soldats ou ouvriers.',
  },
  grandNavire: {
    id: 'grandNavire', name: 'Grand navire de guerre', pluriel: 'Grands navires de guerre', icon: 'grandNavire', class: 'ship',
    cost: { wood: 220, gold: 160 }, trainTime: 48, hp: 420, speed: 1.15,
    attack: 24, attackType: 'melee', range: 7, attackSpeed: 4.5,
    bonus: { building: 30, ship: 14 }, splash: 0.8,
    meleeArmor: 3, pierceArmor: 8, los: 9, radius: 38, longueur: 157, pop: 3,
    naval: 'haute', projectile: true, transport: { places: 16, pont: 25 },
    from: 'port', age: 2,
    desc: 'Une forteresse flottante : sa catapulte coule les navires et rase les bâtiments proches du rivage. Transporte 16 soldats ou ouvriers.',
  },
};

// --- Bâtiments --------------------------------------------------------------

/** Un camp vaincu à terre ne tient pas par un quai oublié : le port forme des bateaux, mais n'est pas un bâtiment militaire. */
export const estMilitaire = (def) => !!def.trains && !def.rive;

export const BUILDING_TYPES = {
  towncenter: {
    id: 'towncenter', name: 'Centre-Ville', icon: 'towncenter',
    cost: { wood: 275 }, buildTime: 80, hp: 1400, size: 3,
    meleeArmor: 3, pierceArmor: 7, los: 8, popBonus: 8,
    dropoff: ['food', 'wood', 'gold'], trains: ['villager'], age: 0, limit: 2,
    garrison: { capacity: 15, classes: ['villager', 'infantry', 'archer'], heal: 12, arrows: true },
    // Le Centre-Ville ne tire que s'il abrite du monde (une flèche par occupant).
    attack: 5, attackType: 'pierce', range: 6, attackSpeed: 2.2, projectile: true, garrisonOnly: true,
    desc: 'Forme les villageois, stocke les ressources et permet de passer à l’âge suivant.',
  },
  house: {
    id: 'house', name: 'Maison', icon: 'house', fem: true,
    cost: { wood: 25 }, buildTime: 18, hp: 320, size: 2,
    meleeArmor: 1, pierceArmor: 6, los: 4, popBonus: 5, age: 0,
    desc: 'Augmente la population maximale de 5.',
  },
  mill: {
    id: 'mill', name: 'Moulin', icon: 'mill',
    cost: { wood: 100 }, buildTime: 30, hp: 400, size: 2,
    meleeArmor: 1, pierceArmor: 6, los: 5, dropoff: ['food'], age: 0,
    desc: 'Dépôt de nourriture. Débloque la construction de fermes.',
  },
  lumbercamp: {
    id: 'lumbercamp', name: 'Camp de bûcherons', icon: 'lumbercamp',
    cost: { wood: 100 }, buildTime: 28, hp: 380, size: 2,
    meleeArmor: 1, pierceArmor: 6, los: 5, dropoff: ['wood'], age: 0,
    desc: 'Dépôt de bois. À construire près des forêts.',
  },
  miningcamp: {
    id: 'miningcamp', name: 'Camp minier', icon: 'miningcamp',
    cost: { wood: 100 }, buildTime: 28, hp: 380, size: 2,
    meleeArmor: 1, pierceArmor: 6, los: 5, dropoff: ['gold'], age: 0,
    desc: 'Dépôt d’or. À construire près des filons.',
  },
  farm: {
    id: 'farm', name: 'Ferme', icon: 'farm', fem: true,
    cost: { wood: 60 }, buildTime: 16, hp: 180, size: 2,
    meleeArmor: 0, pierceArmor: 3, los: 2, age: 0,
    requires: 'mill', walkable: true, farmFood: 260,
    desc: 'Source de nourriture inépuisable tant qu’on la reconstruit.',
  },
  barracks: {
    id: 'barracks', name: 'Caserne', icon: 'barracks', fem: true,
    cost: { wood: 175 }, buildTime: 45, hp: 800, size: 3,
    meleeArmor: 2, pierceArmor: 7, los: 6, trains: ['militia', 'spearman', 'triton', 'champion', 'pavoisier', 'sapeur'], age: 0,
    desc: 'Forme l’infanterie.',
  },
  archery: {
    id: 'archery', name: 'Archerie', icon: 'archery', fem: true,
    cost: { wood: 175 }, buildTime: 45, hp: 800, size: 3,
    meleeArmor: 2, pierceArmor: 7, los: 6, trains: ['archer', 'crossbowman', 'horseArcher', 'frondeur'], age: 1,
    desc: 'Forme les tireurs : archers, puis arbalétriers et archers montés à l’Âge des Châteaux.',
  },
  stable: {
    id: 'stable', name: 'Écurie', icon: 'stable', fem: true,
    cost: { wood: 175 }, buildTime: 45, hp: 800, size: 3,
    meleeArmor: 2, pierceArmor: 7, los: 6, trains: ['scout', 'knight'], age: 1,
    desc: 'Forme la cavalerie.',
  },
  siege: {
    id: 'siege', name: 'Atelier de siège', icon: 'siege',
    cost: { wood: 200 }, buildTime: 50, hp: 800, size: 3,
    meleeArmor: 2, pierceArmor: 7, los: 6, trains: ['ram', 'catapult'], age: 2,
    desc: 'Construit les engins de siège.',
  },
  blacksmith: {
    id: 'blacksmith', name: 'Forge', icon: 'blacksmith', fem: true,
    cost: { wood: 150 }, buildTime: 40, hp: 800, size: 3,
    meleeArmor: 2, pierceArmor: 7, los: 6, age: 1,
    techs: ['forging', 'scaleArmor', 'fletching', 'ecailles', 'marche', 'rage', 'chaine', 'haches', 'rites', 'lames', 'venin'],
    desc: 'Améliore l’armement et l’armure de toutes vos troupes.',
  },
  temple: {
    id: 'temple', name: 'Temple de l’Hydre', icon: 'temple',
    cost: { wood: 200, gold: 100 }, buildTime: 55, hp: 900, size: 3,
    meleeArmor: 2, pierceArmor: 7, los: 6, trains: ['priest', 'hydra'], age: 1,
    desc: 'Forme les Prêtresses, qui soignent vos troupes ; à l’Âge des Châteaux, invoque l’Hydre.',
  },
  // `rive` : ne se pose qu'au bord de l'eau, le bâtiment à terre et ses pontons dans l'eau (js/mer.js, capDuPort).
  port: {
    id: 'port', name: 'Port', icon: 'port',
    cost: { wood: 150 }, buildTime: 35, hp: 900, size: 3,
    meleeArmor: 2, pierceArmor: 8, los: 7, age: 0, rive: true,
    dropoff: ['food'], trains: ['bateauPeche', 'trireme', 'grandNavire'],
    desc: 'À poser sur une rive. Construit les bateaux et reçoit leur pêche ; les navires s’y réparent.',
  },
  tower: {
    id: 'tower', name: 'Tour de guet', icon: 'tower', fem: true,
    cost: { wood: 100, gold: 25 }, buildTime: 35, hp: 700, size: 2,
    meleeArmor: 3, pierceArmor: 8, los: 8, age: 1,
    attack: 6, attackType: 'pierce', range: 7, attackSpeed: 1.6, projectile: true,
    bonus: { siege: 4 },
    garrison: { capacity: 5, classes: ['villager', 'infantry', 'archer'], heal: 8, arrows: true },
    surMur: true,
    desc: 'Défense fixe qui tire sur les ennemis à portée.',
  },
  // `rempart` : une case de mur, ou la porte qui s'y ouvre (js/remparts.js). Un mur se trace d'un trait, il ne se pose
  // pas une case à la fois ; il ne compte pas parmi les bâtiments qui évitent la défaite, et personne ne s'en prend à lui
  // de sa propre initiative. (`surMur`, sur la tour : elle peut prendre la place de deux cases de mur.)
  mur: {
    id: 'mur', name: 'Mur', icon: 'mur',
    cost: { wood: 6 }, buildTime: 5, hp: 500, size: 1,
    meleeArmor: 3, pierceArmor: 9, los: 2, age: 1, rempart: true,
    desc: 'Glissez le doigt pour tracer le rempart. L’ennemi doit le contourner ou l’abattre.',
  },
  portail: {
    id: 'portail', name: 'Portail', icon: 'portail',
    cost: { wood: 40, gold: 10 }, buildTime: 18, hp: 900, size: 1,
    meleeArmor: 3, pierceArmor: 9, los: 3, age: 1, rempart: true, portail: true,
    desc: 'S’ouvre pour les vôtres et reste fermé à l’ennemi. À poser sur un mur, ou seul avec ses deux montants.',
  },
};

// --- Technologies -----------------------------------------------------------

export const TECHS = {
  wheelbarrow: {
    id: 'wheelbarrow', name: 'Brouette', icon: 'wheelbarrow',
    cost: { food: 175, wood: 50 }, time: 35, age: 1, from: 'towncenter',
    desc: 'Villageois : +15 % de vitesse et +3 de capacité de charge.',
  },
  forging: {
    id: 'forging', name: 'Armes forgées', icon: 'forging',
    cost: { food: 150, gold: 40 }, time: 35, age: 1, from: 'blacksmith',
    desc: '+1 attaque pour les unités de mêlée.',
  },
  fletching: {
    id: 'fletching', name: 'Flèches barbelées', icon: 'fletching',
    cost: { food: 100, gold: 50 }, time: 30, age: 1, from: 'blacksmith',
    desc: '+1 attaque et +1 portée pour les unités à distance et les tours.',
  },
  scaleArmor: {
    id: 'scaleArmor', name: 'Armure d’écailles', icon: 'scaleArmor',
    cost: { food: 120, gold: 40 }, time: 35, age: 1, from: 'blacksmith',
    desc: '+1 armure de mêlée et +1 armure perforante.',
  },
  // Les technologies propres à un peuple (`civ`) : lui seul les voit et les recherche (voir CIVILISATIONS).
  ecailles: {
    id: 'ecailles', name: 'Écailles profondes', icon: 'ecailles', civ: 'atlante',
    cost: { food: 200, gold: 100 }, time: 40, age: 1, from: 'blacksmith',
    desc: 'Infanterie : +10 points de vie.',
  },
  marche: {
    id: 'marche', name: 'Marche du Soleil', icon: 'marche', civ: 'solarien',
    cost: { food: 200, gold: 100 }, time: 40, age: 1, from: 'blacksmith',
    desc: 'Toute l’armée : +10 % de vitesse.',
  },
  rage: {
    id: 'rage', name: 'Rage du clan', icon: 'rage', civ: 'orque',
    cost: { food: 200, gold: 100 }, time: 40, age: 1, from: 'blacksmith',
    desc: 'Au corps à corps, une troupe blessée (sous la moitié de sa vie) : +3 attaque.',
  },
  chaine: {
    id: 'chaine', name: 'Chaîne d’éclairs', icon: 'chaine', civ: 'mage',
    cost: { food: 200, gold: 100 }, time: 40, age: 1, from: 'blacksmith',
    desc: 'Le tir de vos troupes rebondit sur un deuxième ennemi, pour la moitié des dégâts.',
  },
  // (Son icône est celle des Lames forgées, en attendant la sienne.)
  haches: {
    id: 'haches', name: 'Haches de fer noir', icon: 'haches', civ: 'boreen',
    cost: { food: 200, gold: 100 }, time: 40, age: 1, from: 'blacksmith',
    desc: 'Vos troupes au corps à corps percent 2 points d’armure des troupes ennemies.',
  },
  rites: {
    id: 'rites', name: 'Rites interdits', icon: 'rites', civ: 'mort',
    cost: { food: 200, gold: 100 }, time: 40, age: 1, from: 'blacksmith',
    desc: 'Les ossements restent deux fois plus longtemps à terre, et les squelettes relevés retrouvent toute leur vie.',
  },
  lames: {
    id: 'lames', name: 'Lames pliées', icon: 'lames', civ: 'samourai',
    cost: { food: 200, gold: 100 }, time: 40, age: 1, from: 'blacksmith',
    desc: 'Le premier coup de sabre revient après 5 secondes au lieu de 8, et passe à travers l’armure.',
  },
  venin: {
    id: 'venin', name: 'Venin de grenouille', icon: 'venin', civ: 'ocelan',
    cost: { food: 200, gold: 100 }, time: 40, age: 1, from: 'blacksmith',
    desc: 'Le poison des fléchettes dure deux fois plus longtemps, et les javelots en portent aussi.',
  },
};

// --- Paramètres de partie ---------------------------------------------------

export const START_RESOURCES = { food: 200, wood: 200, gold: 100 };

/**
 * Vitesse de jeu, comme dans AoE : un simple multiplicateur sur la boucle de
 * simulation. Le pas de temps reste fixe, on en exécute juste plus (ou moins)
 * par seconde réelle — la simulation reste déterministe.
 */
// (`short` : la vitesse telle que le joueur la lit, en pour cent du rythme de référence — jamais de chiffre à virgule.)
export const GAME_SPEEDS = [
  { id: 'calme', name: 'Tranquille', short: '75 %', mult: 0.75, desc: 'Pour prendre le temps' },
  { id: 'normal', name: 'Normal', short: '100 %', mult: 1, desc: 'Le rythme de référence' },
  { id: 'rapide', name: 'Rapide', short: '150 %', mult: 1.5, desc: 'Une partie plus nerveuse' },
  { id: 'blitz', name: 'Blitz', short: '200 %', mult: 2, desc: 'Tout va deux fois plus vite' },
];

export const DEFAULT_SPEED = 'normal';

/**
 * Formats de partie. `victory` vaut 'conquest' (raser tout ce qui forme des
 * troupes chez l'adversaire : Centres-Villes et bâtiments militaires, voir
 * World.checkVictory) ou 'towncenter' (le dernier Centre-Ville tombé donne la
 * victoire — une partie courte et tranchée). `aiRush` accélère d'autant
 * l'horloge d'attaque de l'IA : sans ça, en Express, elle attaquerait après la
 * fin de la partie.
 */
export const GAME_MODES = {
  // Le format le plus court : pas d'installation, on se bat tout de suite.
  // Réserves pleines, caserne déjà bâtie, toute la population offerte (pas une
  // maison à poser), sur une carte deux fois plus petite que celle d'Express.
  escarmouche: {
    id: 'escarmouche', name: 'Escarmouche', icon: 'barracks',
    desc: '5 min chrono · toute petite carte · réserves pleines, caserne déjà bâtie · raser le bâtiment principal adverse, sinon le meilleur score',
    mapSize: 'tiny', startAge: 1, popMax: 30, villagers: 5, popStart: 22,
    resources: { food: 1000, wood: 1000, gold: 500 },
    batimentsDeDepart: ['barracks'],
    // L'ordinateur n'a pas le temps de bâtir une économie : peu d'ouvriers, le reste en soldats.
    // Une archerie pour seul chantier ; miliciens, lanciers et archers à tour de rôle.
    victory: 'towncenter', aiRush: 0.25, aiVillagers: 8,
    aiBatiments: ['archery'], aiTroupes: ['militia', 'spearman', 'archer'],
    townCenterHp: 0.5, timeLimit: 300,
    // (Presque personne n'y récolte : à plein, le Pillage des Gorvaks y vaudrait une armée — js/pouvoirs.js.)
    pillage: 30,
  },
  express: {
    id: 'express', name: 'Express', icon: 'modeExpress',
    desc: '10 min chrono · départ Féodal · raser le bâtiment principal adverse, sinon le meilleur score',
    mapSize: 'small', startAge: 1, popMax: 40, villagers: 7,
    // Sept villageois et un éclaireur saturent déjà le Centre-Ville : sans cette
    // marge, la partie démarre bloquée, à devoir bâtir une maison avant tout.
    popStart: 6,
    resources: { food: 500, wood: 500, gold: 250 },
    victory: 'towncenter', aiRush: 0.4,
    // Un Centre-Ville de 1400 points de vie tient tête à toute une armée : en
    // Express il est deux fois plus fragile, sinon l'objectif est hors d'atteinte
    // dans le temps imparti. Et la limite de temps garantit une partie courte :
    // à son terme, c'est le score qui tranche.
    townCenterHp: 0.5, timeLimit: 600,
  },
  // Trois positions sur la ligne du milieu, à égale distance des deux camps : on
  // les prend en y tenant des soldats, elles rapportent des points tant qu'on
  // les garde. Le départ et la carte sont ceux d'Express ; le bâtiment
  // principal y garde tous ses points de vie, pour que la partie se joue sur
  // les positions — le raser gagne quand même.
  //   positions.nombre : combien ;        rayon : le cercle de prise, en cases ;
  //   prise : secondes à tenir seul dans le cercle pour la prendre ;
  //   pas   : un point par position tenue toutes les `pas` secondes ;
  //   but   : le premier camp à ce total gagne.
  positions: {
    id: 'positions', name: 'Prise de positions', icon: 'ralliement',
    desc: '10 à 12 min · trois positions à prendre et à tenir · 1 point toutes les 5 s par position, le premier à 200 gagne · raser le bâtiment principal adverse gagne aussi',
    mapSize: 'small', startAge: 1, popMax: 40, villagers: 7, popStart: 6,
    resources: { food: 500, wood: 500, gold: 250 },
    victory: 'towncenter', aiRush: 0.4, townCenterHp: 1, timeLimit: 900,
    positions: { nombre: 3, rayon: 3, prise: 10, pas: 5, but: 200 },
  },
  // Deux équipes de deux. `equipes` donne l'équipe de chaque place, dans
  // l'ordre : les places 0 et 1 sont alliées, 2 et 3 leur font face. Qui tient
  // chaque place — le joueur, un ordinateur, plus tard un joueur à distance —
  // ne fait pas partie du format : c'est la partie qui le dit (World, option
  // `places`). Une équipe est battue quand les bâtiments principaux de ses deux
  // membres sont tombés ; à vingt minutes, la meilleure somme des scores gagne.
  deux: {
    id: 'deux', name: '2 contre 2', icon: 'ouvriers',
    desc: '15 à 20 min · vous et un allié contre deux adversaires · une équipe est battue quand ses deux bâtiments principaux sont tombés',
    mapSize: 'medium', startAge: 1, popMax: 30, villagers: 6, popStart: 6,
    resources: { food: 500, wood: 500, gold: 250 },
    victory: 'towncenter', aiRush: 0.5, townCenterHp: 1, timeLimit: 1200,
    equipes: [0, 0, 1, 1],
  },
  classique: {
    id: 'classique', name: 'Classique', icon: 'modeClassique',
    desc: '20 à 30 min · trois âges, victoire par conquête',
    mapSize: 'medium', startAge: 0, popMax: POP_MAX, villagers: 4, popStart: 0,
    resources: START_RESOURCES,
    victory: 'conquest', aiRush: 1, townCenterHp: 1, timeLimit: 0,
  },
};

export const DEFAULT_MODE = 'classique';

/**
 * Niveaux de l'adversaire. `armyTrigger` : la taille d'armée (éclaireur de
 * départ compris) qui déclenche la première vague, `armyStep` : ce que chaque
 * vague demande de plus que la précédente. Trois réglages propres au Facile,
 * pour laisser le temps d'apprendre :
 *   treve         : aucune vague avant cette heure de jeu (en secondes, par
 *                   format) ; le joueur est prévenu une minute avant ;
 *   petitesVagues : une vague n'emmène que le nombre de soldats qui la
 *                   déclenche (3, puis 5, 7…), le reste de l'armée garde la base ;
 *   formation     : la vitesse de ses casernes, en pour-cent. En Escarmouche, où
 *                   les réserves sont pleines, freiner sa récolte ne suffit pas.
 * Ce sont ses réglages à pleine force : après des défaites du joueur, il lève le
 * pied par crans (js/adversaire.js). Combien de parties y gagne un joueur
 * ordinaire : outils/debutant.mjs.
 * Les `desc`, affichées à l'accueil, disent ce qui a été mesuré en partie
 * (joueur passif, de six à trente-cinq graines par niveau et par format) : à
 * revoir avec les chiffres ci-dessus. En Classique, Difficile lance sa
 * première vague 44 secondes avant Normal en moyenne (33 graines sur 35) ; en
 * Express, à la même heure.
 */
export const DIFFICULTIES = {
  easy: {
    id: 'easy', name: 'Facile',
    gatherBonus: 0.8, maxVillagers: 14, armyTrigger: 3, armyStep: 2,
    attackDelay: 260, formation: 85,
    treve: { classique: 900, express: 270, deux: 270, positions: 180, escarmouche: 90 }, petitesVagues: true,
    desc: 'L’adversaire vous laisse 15 minutes pour vous installer (4 min 30 en Express, 3 min en Prise de positions, 1 min 30 en Escarmouche), vous prévient, puis attaque par petits groupes.',
  },
  normal: {
    id: 'normal', name: 'Normal',
    gatherBonus: 1.0, maxVillagers: 20, armyTrigger: 6, armyStep: 4,
    attackDelay: 150,
    desc: 'L’adversaire attaque sans prévenir au bout d’une dizaine de minutes (deux en Express, dès la première en Escarmouche), par vagues de plus en plus grosses.',
  },
  hard: {
    id: 'hard', name: 'Difficile',
    gatherBonus: 1.25, maxVillagers: 26, armyTrigger: 6, armyStep: 5,
    attackDelay: 100, rempart: true,
    desc: 'L’adversaire récolte plus vite et ses vagues grossissent plus vite ; en Classique, il attaque aussi un peu plus tôt qu’en Normal, et ferme son village d’un rempart.',
  },
};

/** Le relief de la carte (voir GameMap, js/map.js). `mer` : une vraie mer, où l'ordinateur bâtit un port, pêche et arme des navires ;
 *  `poissons` : cases d'eau par banc de poissons, et bancs au plus. */
export const RELIEFS = {
  terres: { id: 'terres', name: 'Terres', desc: 'Des lacs çà et là', poissons: [70, 16] },
  cote: { id: 'cote', name: 'Côte', desc: 'Une mer borde les deux camps', mer: true, poissons: [70, 16] },
  iles: { id: 'iles', name: 'Îles', desc: 'Un archipel et du poisson partout', mer: true, poissons: [58, 110] },
};
export const DEFAULT_RELIEF = 'terres';

/** Les cartes au choix de l'accueil : un climat — ce que la carte montre (sols, arbres, décor, eau), jamais ses règles (js/climats.js) —
 *  et, pour les îles, le relief et une carte plus grande (`vaste`, tailleDeCarte) ; rien n'empêche d'en changer dans les réglages. */
export const CLIMATS = {
  tropiques: { id: 'tropiques', name: 'Îles tropicales', desc: 'Des lagons pleins de poissons', relief: 'iles', vaste: true },
  prairie: { id: 'prairie', name: 'Prairie', desc: 'De l’herbe et des forêts' },
  desert: { id: 'desert', name: 'Désert', desc: 'Du sable ridé par le vent' },
  toundra: { id: 'toundra', name: 'Toundra', desc: 'Un automne tout en or' },
  neige: { id: 'neige', name: 'Neige', desc: 'Les pas s’y marquent' },
};
export const DEFAULT_CLIMAT = 'prairie';

export const MAP_SIZES = {
  tiny: { id: 'tiny', name: 'Minuscule', tiles: 48 },
  small: { id: 'small', name: 'Petite', tiles: 72 },
  medium: { id: 'medium', name: 'Moyenne', tiles: 96 },
  large: { id: 'large', name: 'Grande', tiles: 120 },
  huge: { id: 'huge', name: 'Immense', tiles: 160 },
};

/** La taille de carte qui va à ce format et à ce climat. Un archipel se partage avec la mer : Moyenne au moins, Grande pour les longs formats. */
export function tailleDeCarte(mode, climat) {
  const taille = GAME_MODES[mode].mapSize;
  if (!CLIMATS[climat]?.vaste) return taille;
  return MAP_SIZES[taille].tiles < MAP_SIZES.medium.tiles ? 'medium' : 'large';
}

// `main` est la couleur de l'anneau de camp sous chaque troupe (et du point de
// la mini-carte, du cadre des portraits) : un bleu et un rouge FRANCS, qui se
// lisent sur l'herbe à vingt-trois points de haut — le rouge de l'adversaire
// ne doit pas tirer sur le rose.
export const PLAYER_COLORS = [
  { main: '#2f6fe8', light: '#93c5fd', dark: '#1d4ed8', name: 'Bleu' },
  { main: '#e3261c', light: '#fca5a5', dark: '#b91c1c', name: 'Rouge' },
];
// Format par équipes : une couleur par place. Les deux alliés dans des tons
// froids (le joueur garde son bleu, son allié est turquoise), leurs adversaires
// dans des tons chauds (rouge et orangé) : le bord se lit à la température de
// la couleur, le camp à sa teinte.
export const COULEURS_EQUIPES = [
  PLAYER_COLORS[0],
  { main: '#12b5a6', light: '#8ff0e4', dark: '#0b7d73', name: 'Turquoise' },
  PLAYER_COLORS[1],
  { main: '#f08a1c', light: '#fdd09a', dark: '#b85f08', name: 'Orangé' },
];

// --- Civilisations ------------------------------------------------------------

export const DEFAULT_CIV = 'atlante';
/**
 * Les civilisations. Une civilisation change ce que l'on VOIT — bâtiments et
 * troupes (voir IMAGES_CIV dans sprites.js) — et ce que l'interface affiche :
 * `noms` surcharge le nom, le genre (`fem`) et la description d'un type ;
 * `portraits` surcharge PORTRAITS. Tout type absent garde le nom et le
 * portrait atlantes.
 *
 * Et elle se JOUE autrement (état des lieux du 12/10/2026) : les Atlantes
 * tiennent, les Solariens vont vite ; depuis le 27/12/2026, les Gorvaks (des
 * orques) cognent fort derrière des murs fragiles, et les Astréens (des mages)
 * frappent de loin mais plient au corps à corps. Les prix, les âges et les bâtiments
 * restent les mêmes pour tous ; un peuple ne change que ceci :
 *   devise, traits : ce que le joueur en lit (l'accueil, l'aide) ;
 *   mods    : ce que le camp reçoit dès le départ (voir makePlayer, js/game.js) —
 *             `porteeDesTours` (cases de portée en plus pour ses tours),
 *             `vieDesBatiments` (leurs points de vie, en pour cent),
 *             `construction` (vitesse de leurs chantiers, en pour cent),
 *             `formation` (vitesse à former leurs soldats, en pour cent),
 *             `perceArmure` (points d'armure que ses troupes au corps à corps ignorent) ;
 *   vitesse : ses troupes qui marchent plus vite, en pour cent de leur vitesse ;
 *   troupes : ce qui change dans la définition d'une troupe (voir troupeDe) —
 *             `regen` (points de vie rendus par seconde hors du combat),
 *             `balayage` (le coup touche tous les ennemis devant elle),
 *             `coupCassant` (secondes où sa cible reste cassante — js/pouvoirs.js),
 *             `premierCoup` (ce que vaut un coup donné après un moment sans frapper, en pour cent — World.premierCoup),
 *             `ligne` (son tir file droit sur tant de cases et touche tout en passant — World.brulerEnPassant),
 *             `poison` (secondes où la blessure de son tir continue ; `poisonAppris` : avec la technologie seulement — World.empoisonner),
 *             `vole` (rien ne l'arrête : ni mur, ni bois, ni eau — `carte.ciel`, js/mer.js) ;
 *   tech    : sa technologie propre (TECHS) ;
 *   armee, prefere : ce que son ordinateur forme, âge par âge, et le bâtiment
 *             militaire qu'il bâtirait d'abord (js/ai.js) — absents, il joue comme toujours ;
 *   enPreparation : ses règles sont écrites, pas ses images. Une partie peut le jouer par son identifiant (un essai, une
 *             sauvegarde), mais rien ne le propose : tout ce qui offre un peuple passe par `peuplesOfferts`, ci-dessous.
 *             D'ici là il emprunte les images des Atlantes. Ses images livrées, on retire le drapeau.
 * Chacun a aussi son pouvoir (js/pouvoirs.js) : la Marée, le Zénith, le Pillage et la Rage, la Poussière d'étoiles,
 * le Grand Gel. (Les Boréens, le cinquième, n'ont été mesurés que sur une dizaine de cartes : à reprendre avant de les proposer.)
 * Les peuples et leurs pouvoirs sont réglés les uns contre les autres de deux façons : des armées pareilles qui se
 * rencontrent, avec et sans pouvoir (`npm run duels`), et des parties entières entre ordinateurs (`npm run
 * peuples`), en Escarmouche ET en Express — un réglage bon dans l'une peut être mauvais dans l'autre. Aucun peuple
 * ne doit l'emporter nettement. Ce que ces mesures ont écarté : une portée en plus pour le bâtiment principal des
 * Atlantes (98 % de victoires) ou une tour offerte au départ (100 %) — l'ordinateur ne sait pas attaquer ce qui
 * tire. Ce qu'elles ont donné, le 29/12/2026 :
 *   – à armée égale les Astréens valent les autres, mais ils gagnaient neuf parties Express sur dix sans même leur
 *     pouvoir : ils bâtissent et forment donc leurs soldats plus lentement — peu nombreux, mais redoutables ;
 *   – le Zénith des Solariens reste modeste : à +26 % de force au lieu de 20, il gagne tous les combats où chacun a
 *     son pouvoir. Et ils ne forment leurs soldats qu'un peu plus vite : à +20 %, ils en envoyaient davantage se
 *     faire abattre de loin, et perdaient sept parties sur dix contre les Astréens ;
 *   – le Pillage des Gorvaks pèse surtout là où l'on récolte peu : voir `pillage` dans GAME_MODES.
 * Une mesure se confirme sur d'autres cartes que celles qui ont servi à régler, et sur une centaine de parties par
 * rencontre : un réglage tenu pour bon sur seize cartes donnait 70 % aux Gorvaks sur vingt-quatre autres.
 */
export const CIVILISATIONS = {
  atlante: {
    id: 'atlante', name: 'Atlantes', desc: 'Peuple de la mer', noms: {}, portraits: {},
    devise: 'Ils tiennent.',
    traits: [
      'Pouvoir, la Marée : l’eau monte 30 secondes là où vous touchez. L’ennemi y perd près de la moitié de son allure, ses tours y tirent deux fois moins vite, vos soldats s’y soignent.',
      'La marée se remplit seule, plus vite avec des bateaux de pêche.',
      'Leurs bâtiments ont 20 % de points de vie en plus.',
      'Leurs tours tirent 1 case plus loin.',
      'L’Hydre se soigne seule : 3 points de vie par seconde hors du combat.',
      'Technologie propre : Écailles profondes, +10 points de vie à l’infanterie.',
    ],
    mods: { porteeDesTours: 1, vieDesBatiments: 120 },
    troupes: { hydra: { regen: 3 } },
    tech: 'ecailles',
  },
  solarien: {
    id: 'solarien', name: 'Solariens', desc: 'Peuple du désert',
    devise: 'Ils vont vite.',
    traits: [
      'Pouvoir, le Zénith : toutes les 2 minutes, il est midi pendant 30 secondes. Toute l’armée court 20 % plus vite et frappe 20 % plus fort.',
      'Après midi, l’armée est fatiguée : 10 % plus lente pendant 20 secondes.',
      'Leurs chantiers avancent 30 % plus vite, et leurs soldats se forment 10 % plus vite.',
      'Les Fellahs marchent 15 % plus vite, Chacals dressés et Méharistes 10 %.',
      'Le Sphinx frappe tous les ennemis devant lui, mais ne se soigne pas.',
      'Technologie propre : Marche du Soleil, +10 % de vitesse à toute l’armée.',
    ],
    mods: { construction: 130, formation: 110 },
    vitesse: { villager: 115, scout: 110, knight: 110 },
    troupes: { hydra: { morsures: 1, balayage: true } },
    tech: 'marche',
    // (Aux deux premiers âges, son ordinateur forme ce que forment les autres : des éclaireurs en première ligne
    // lui faisaient perdre toutes ses parties Express. Ses montures viennent à l'Âge des Châteaux, en nombre.)
    armee: [
      ['militia'],
      ['archer', 'spearman', 'archer'],
      ['knight', 'horseArcher', 'knight', 'crossbowman', 'champion', 'knight', 'ram', 'catapult', 'priest', 'hydra'],
    ],
    noms: {
      villager: { name: 'Fellah' },
      militia: { name: 'Garde' },
      scout: { name: 'Chacal dressé', pluriel: 'Chacals dressés' },
      knight: { name: 'Méhariste' },
      champion: { name: 'Garde masqué', pluriel: 'Gardes masqués' },
      priest: { name: 'Prêtre du Soleil', pluriel: 'Prêtres du Soleil' },
      triton: { name: 'Mercenaire atlante', pluriel: 'Mercenaires atlantes' },
      hydra: { name: 'Sphinx', desc: 'Lion à tête de pharaon invoqué au Temple : encaisse comme une escouade et frappe tous les ennemis devant lui. Occupe 3 places de population.' },
      towncenter: { name: 'Palais du Soleil', desc: 'Forme les fellahs, stocke les ressources et permet de passer à l’âge suivant.' },
      mill: { name: 'Grenier' },
      barracks: { name: 'Cour des Gardes' },               // féminin, comme Caserne
      archery: { name: 'Champ de tir', fem: false },       // Archerie était féminin
      stable: { name: 'Enclos des montures', fem: false }, // Écurie était féminin
      siege: { name: 'Atelier des engins' },
      blacksmith: { name: 'Fonderie' },                    // féminin, comme Forge
      temple: { name: 'Temple du Soleil', desc: 'Forme les Prêtres du Soleil, qui soignent vos troupes ; à l’Âge des Châteaux, invoque le Sphinx.' },
    },
    // type → portrait, seulement une fois le fichier livré (et listé dans sw.js).
    portraits: {
      villager: 'assets/portrait-sol-fellah.webp',
      militia: 'assets/portrait-sol-garde.webp',
      spearman: 'assets/portrait-sol-lancier.webp',
      archer: 'assets/portrait-sol-archer.webp',
      scout: 'assets/portrait-sol-chacal.webp',
      knight: 'assets/portrait-sol-mehariste.webp',
      champion: 'assets/portrait-sol-elite.webp',
      priest: 'assets/portrait-sol-pretre.webp',
      ram: 'assets/portrait-sol-belier.webp',
      catapult: 'assets/portrait-sol-catapulte.webp',
      pavoisier: 'assets/portrait-sol-pavoisier.webp',
      frondeur: 'assets/portrait-sol-frondeur.webp',
      sapeur: 'assets/portrait-sol-sapeur.webp',
      crossbowman: 'assets/portrait-sol-arbaletrier.webp',
      horseArcher: 'assets/portrait-sol-archer-monte.webp',
      hydra: 'assets/portrait-sol-sphinx.webp',
    },
  },
  orque: {
    id: 'orque', name: 'Gorvaks', desc: 'Peuple des marais',
    devise: 'Ils cognent fort.',
    traits: [
      'Pouvoir, la Rage : les combats remplissent une jauge. Pleine, touchez le cor : pendant 20 secondes, tout le clan charge et frappe plus fort, gobelins compris.',
      'Pillage : chaque ennemi abattu rapporte des vivres et de l’or, chaque bâtiment détruit davantage. En échange, leurs fermes donnent 8 % de moins.',
      'Cogneurs, Embrocheurs et Briseurs frappent plus fort : +1 attaque.',
      'Leurs bâtiments ont 8 % de points de vie en moins.',
      'Le Troll des marais écrase un ennemi à la fois, d’un coup énorme, et démolit les murs.',
      'Technologie propre : Rage du clan, +3 attaque aux troupes blessées.',
    ],
    mods: { vieDesBatiments: 92 },
    troupes: {
      militia: { attack: 6, hp: 40 }, spearman: { attack: 5, hp: 40 }, champion: { attack: 10, hp: 76 },
      hydra: { morsures: 1, attack: 24, attackSpeed: 2.4, bonus: { building: 22 } },
    },
    tech: 'rage',
    noms: {
      villager: { name: 'Gobelin' },
      militia: { name: 'Cogneur' },
      spearman: { name: 'Embrocheur' },
      archer: { name: 'Chasseur', desc: 'Tire à l’arc de loin. Fragile au corps à corps.' },
      crossbowman: { name: 'Perforeur', desc: 'Un carreau énorme, de plus loin que le Chasseur : il perce l’armure de l’infanterie. Lent à recharger.' },
      horseArcher: { name: 'Pisteur sur loup', pluriel: 'Pisteurs sur loup', desc: 'Tireur sur un loup : rapide, il tire puis s’esquive — idéal pour harceler. Craint les lances.' },
      scout: { name: 'Chevaucheur de loup', pluriel: 'Chevaucheurs de loup' },
      knight: { name: 'Cavalier sanglier', pluriel: 'Cavaliers sangliers', desc: 'Un sanglier de guerre et son cavalier. Fonce sur les tireurs et les ouvriers.' },
      champion: { name: 'Briseur', desc: 'Le plus gros du clan, bardé de fer, une masse à deux mains : il tient la ligne là où les autres plient.' },
      priest: { name: 'Chamane', desc: 'Soigne les unités blessées à portée : 8 points de vie toutes les 2 s. Sans défense : dans un groupe, il reste derrière la troupe.' },
      ram: { name: 'Bélier à cornes', pluriel: 'Béliers à cornes' },
      catapult: { name: 'Lance-rocs', pluriel: 'Lance-rocs' },
      pavoisier: { name: 'Gros-bouclier', pluriel: 'Gros-boucliers' },
      frondeur: { name: 'Caillasseur' },
      sapeur: { name: 'Artificier' },
      triton: { name: 'Mercenaire atlante', pluriel: 'Mercenaires atlantes' },
      hydra: { name: 'Troll des marais', pluriel: 'Trolls des marais', desc: 'Un géant réveillé au Cercle des Crânes : il encaisse comme une escouade, écrase un ennemi d’un seul coup et démolit les murs. Occupe 3 places de population.' },
      towncenter: { name: 'Camp du Chef', desc: 'Forme les gobelins, stocke les ressources et permet de passer à l’âge suivant.' },
      house: { name: 'Hutte' },
      mill: { name: 'Broyeur' },
      barracks: { name: 'Fosse aux combats' },
      archery: { name: 'Camp de chasse', fem: false, desc: 'Entraîne Chasseurs, Caillasseurs, Perforeurs et Pisteurs sur loup.' },
      stable: { name: 'Tanière' },
      siege: { name: 'Atelier des machines' },
      temple: { name: 'Cercle des Crânes', desc: 'Forme les Chamanes, qui soignent vos troupes ; à l’Âge des Châteaux, réveille le Troll des marais.' },
    },
    portraits: {
      villager: 'assets/portrait-orc-gobelin.webp',
      militia: 'assets/portrait-orc-cogneur.webp',
      spearman: 'assets/portrait-orc-embrocheur.webp',
      archer: 'assets/portrait-orc-chasseur.webp',
      crossbowman: 'assets/portrait-orc-perforeur.webp',
      horseArcher: 'assets/portrait-orc-chevaucheur.webp',
      scout: 'assets/portrait-orc-pisteur.webp',
      knight: 'assets/portrait-orc-sanglier.webp',
      champion: 'assets/portrait-orc-briseur.webp',
      priest: 'assets/portrait-orc-chamane.webp',
      ram: 'assets/portrait-orc-belier.webp',
      catapult: 'assets/portrait-orc-lance-rocs.webp',
      pavoisier: 'assets/portrait-orc-gros-bouclier.webp',
      frondeur: 'assets/portrait-orc-caillasseur.webp',
      sapeur: 'assets/portrait-orc-artificier.webp',
      hydra: 'assets/portrait-orc-troll.webp',
    },
  },
  mage: {
    id: 'mage', name: 'Astréens', desc: 'Peuple des étoiles',
    devise: 'Ils frappent de loin.',
    traits: [
      'Pouvoir, la Poussière d’étoiles : vos ouvriers la puisent dans des puits qui brillent sur la carte. Elle paie trois sorts : la pluie d’étoiles, le dôme et le portail.',
      'Leurs chantiers avancent 20 % moins vite, et leurs soldats se forment 35 % moins vite.',
      'Mages et Arcanistes tirent 1 case plus loin.',
      'Mages, Arcanistes et troupes au corps à corps ont moins de points de vie.',
      'Le Dragon des étoiles crache son feu à 4 cases.',
      'Technologie propre : Chaîne d’éclairs, chaque tir rebondit sur un deuxième ennemi.',
    ],
    mods: { construction: 80, formation: 65 },
    troupes: {
      archer: { range: 6, hp: 23, attack: 5 }, crossbowman: { range: 7, hp: 40, attack: 10 },
      militia: { hp: 40 }, spearman: { hp: 40 }, knight: { hp: 92 }, champion: { hp: 78 },
      hydra: { morsures: 1, attack: 15, attackType: 'pierce', range: 4, projectile: true, hp: 240, bonus: { building: 6 } },
    },
    tech: 'chaine',
    noms: {
      villager: { name: 'Novice' },
      militia: { name: 'Garde runique', pluriel: 'Gardes runiques' },
      spearman: { name: 'Hallebardier' },
      archer: { name: 'Mage', desc: 'Lance des éclairs, de plus loin qu’un archer. Très fragile au corps à corps.' },
      crossbowman: { name: 'Arcaniste', desc: 'Concentre un trait de lumière qui perce l’armure de l’infanterie, de plus loin que le Mage. Lent à recharger.' },
      horseArcher: { name: 'Mage monté', pluriel: 'Mages montés', desc: 'Mage à cheval : rapide, il frappe puis s’esquive — idéal pour harceler. Craint les lances.' },
      scout: { name: 'Messagère' },
      knight: { name: 'Chevalier des étoiles', pluriel: 'Chevaliers des étoiles' },
      champion: { name: 'Golem', desc: 'Un colosse de pierre animé par un cristal : il tient la ligne devant les Mages.' },
      priest: { name: 'Guérisseuse' },
      ram: { name: 'Bélier runique', pluriel: 'Béliers runiques' },
      catapult: { name: 'Canon astral', pluriel: 'Canons astraux', desc: 'Lance des globes de lumière de loin : dégâts de zone, redoutable contre les bâtiments et les troupes à l’arrêt. Une troupe en marche l’esquive, et le globe blesse aussi vos hommes. Lent, sans défense au corps à corps.' },
      pavoisier: { name: 'Porte-égide', pluriel: 'Porte-égides' },
      frondeur: { name: 'Apprenti', desc: 'Tireur bon marché : ses étincelles abattent les archers et les archers montés. Portée courte, et rien pour se défendre au corps à corps.' },
      sapeur: { name: 'Alchimiste' },
      triton: { name: 'Mercenaire atlante', pluriel: 'Mercenaires atlantes' },
      hydra: { name: 'Dragon des étoiles', pluriel: 'Dragons des étoiles', desc: 'Un dragon appelé au Sanctuaire : il encaisse comme une escouade et crache son feu d’étoiles à 4 cases. Occupe 3 places de population.' },
      towncenter: { name: 'Château des Étoiles', desc: 'Forme les novices, stocke les ressources et permet de passer à l’âge suivant.' },
      farm: { name: 'Jardin de lune', fem: false },
      mill: { name: 'Moulin aux étoiles', desc: 'Dépôt de nourriture. Placez-le près des baies et de vos jardins.' },
      barracks: { name: 'Garnison' },
      archery: { name: 'École des Mages', desc: 'Forme Mages, Apprentis, Arcanistes et Mages montés.' },
      stable: { name: 'Haras', fem: false },
      siege: { name: 'Atelier des Astres' },
      blacksmith: { name: 'Forge des Runes' },
      temple: { name: 'Sanctuaire du Ciel', desc: 'Forme les Guérisseuses, qui soignent vos troupes ; à l’Âge des Châteaux, appelle le Dragon des étoiles.' },
      tower: { name: 'Tour de l’Œil' },
    },
    portraits: {
      villager: 'assets/portrait-mage-novice.webp',
      militia: 'assets/portrait-mage-garde.webp',
      spearman: 'assets/portrait-mage-hallebardier.webp',
      archer: 'assets/portrait-mage-mage.webp',
      crossbowman: 'assets/portrait-mage-arcaniste.webp',
      horseArcher: 'assets/portrait-mage-monte.webp',
      scout: 'assets/portrait-mage-messager.webp',
      knight: 'assets/portrait-mage-chevalier.webp',
      champion: 'assets/portrait-mage-golem.webp',
      priest: 'assets/portrait-mage-guerisseuse.webp',
      ram: 'assets/portrait-mage-belier.webp',
      catapult: 'assets/portrait-mage-canon.webp',
      pavoisier: 'assets/portrait-mage-egide.webp',
      frondeur: 'assets/portrait-mage-apprenti.webp',
      sapeur: 'assets/portrait-mage-alchimiste.webp',
      hydra: 'assets/portrait-mage-dragon.webp',
    },
  },
  // Les Nordiques. (Leur nom et leurs images : atelier-blender/boreens-consignes.md.)
  boreen: {
    id: 'boreen', name: 'Boréens', desc: 'Peuple du grand Nord',
    devise: 'Ils passent partout.',
    traits: [
      'Pouvoir, le Grand Gel : le givre couvre 30 secondes l’endroit que vous touchez. L’eau y devient glace : toutes les troupes y marchent, les navires y restent pris. Sur terre, l’ennemi y encaisse 27 % de dégâts en plus.',
      'La glace craque 6 secondes avant de fondre : les troupes qui restent dessus sont perdues, dans les deux camps.',
      'Leurs Guerriers ont un peu plus de points de vie.',
      'Leurs drakkars portent 10 soldats, leurs grands drakkars 20.',
      'Le Géant de givre est énorme et lent : son coup laisse l’ennemi cassant pendant 3 secondes.',
      'Technologie propre : Haches de fer noir, le corps à corps perce 2 points d’armure.',
    ],
    mods: {},
    troupes: {
      // (Un seul point de vie de plus se sent au corps à corps : à 50, avec des Cavaliers ours à 106 et des Berserkers à 92, ils gagnaient neuf duels sur dix sans leur pouvoir. Un Lancier à 46
      // encaisse un coup de plus qu'à 45, et suffisait à faire basculer le deuxième âge. Leurs tireurs restent ordinaires : à 26 et 36 points de vie,
      // les Boréens ne gagnaient plus que 29 parties sur cent contre les Atlantes ; ainsi, 49, et une sur deux à armées égales.)
      militia: { hp: 46 },
      trireme: { transport: { places: 10, pont: 15 } }, grandNavire: { transport: { places: 20, pont: 25 } },
      hydra: { morsures: 1, hp: 340, speed: 0.7, attack: 22, attackSpeed: 2.6, coupCassant: 3 },
    },
    tech: 'haches',
    noms: {
      villager: { name: 'Colon' },
      militia: { name: 'Guerrier' },
      spearman: { name: 'Lancier du fjord', pluriel: 'Lanciers du fjord' },
      archer: { name: 'Archère des neiges', pluriel: 'Archères des neiges' },
      crossbowman: { name: 'Lance-haches', pluriel: 'Lance-haches', desc: 'Jette de lourdes haches, de plus loin que l’Archère : elles percent l’armure de l’infanterie. Lent à reprendre son élan.' },
      horseArcher: { name: 'Archer sur élan', pluriel: 'Archers sur élan', desc: 'Tireur sur un élan : rapide, il tire puis s’esquive — idéal pour harceler. Craint les lances.' },
      scout: { name: 'Éclaireur sur renne', pluriel: 'Éclaireurs sur renne' },
      knight: { name: 'Cavalier ours', pluriel: 'Cavaliers ours', desc: 'Un ours polaire et son cavalier. Fonce sur les tireurs et les ouvriers.' },
      champion: { name: 'Berserker', desc: 'Vêtu de fourrures et de fer noir, une hache dans chaque main : il tient la ligne là où le Guerrier plie.' },
      priest: { name: 'Voyante' },
      ram: { name: 'Bélier à tête de loup', pluriel: 'Béliers à tête de loup' },
      catapult: { name: 'Catapulte de givre', pluriel: 'Catapultes de givre' },
      pavoisier: { name: 'Mur-de-bois', pluriel: 'Murs-de-bois' },
      frondeur: { name: 'Javelinier', desc: 'Tireur bon marché : ses javelots abattent les archers et les archers montés. Portée courte, et rien pour se défendre au corps à corps.' },
      sapeur: { name: 'Brise-murs', pluriel: 'Brise-murs' },
      triton: { name: 'Mercenaire atlante', pluriel: 'Mercenaires atlantes' },
      hydra: { name: 'Géant de givre', pluriel: 'Géants de givre', desc: 'Un géant éveillé au Cercle de Givre : il encaisse comme deux escouades, et son coup laisse l’ennemi cassant un moment. Très lent. Occupe 3 places de population.' },
      trireme: { name: 'Drakkar', desc: 'Navire de guerre rapide : ses archères tirent sur les navires et sur les rives. Transporte 10 soldats ou ouvriers.' },
      grandNavire: { name: 'Grand drakkar', pluriel: 'Grands drakkars', desc: 'Une forteresse flottante : sa catapulte coule les navires et rase les bâtiments proches du rivage. Transporte 20 soldats ou ouvriers.' },
      towncenter: { name: 'Grande Halle', fem: true, desc: 'Forme les colons, stocke les ressources et permet de passer à l’âge suivant.' },
      archery: { name: 'Archerie', desc: 'Entraîne Archères, Javeliniers, Lance-haches et tireurs sur élan.' },
      temple: { name: 'Cercle de Givre', desc: 'Forme les Voyantes, qui soignent vos troupes ; à l’Âge des Châteaux, éveille le Géant de givre.' },
    },
    portraits: {
      villager: 'assets/portrait-nor-colon.webp',
      militia: 'assets/portrait-nor-guerrier.webp',
      spearman: 'assets/portrait-nor-lancier.webp',
      archer: 'assets/portrait-nor-archere.webp',
      crossbowman: 'assets/portrait-nor-haches.webp',
      horseArcher: 'assets/portrait-nor-elan.webp',
      scout: 'assets/portrait-nor-renne.webp',
      knight: 'assets/portrait-nor-ours.webp',
      champion: 'assets/portrait-nor-berserker.webp',
      priest: 'assets/portrait-nor-voyante.webp',
      ram: 'assets/portrait-nor-belier.webp',
      catapult: 'assets/portrait-nor-catapulte.webp',
      pavoisier: 'assets/portrait-nor-mur.webp',
      frondeur: 'assets/portrait-nor-javelots.webp',
      sapeur: 'assets/portrait-nor-masse.webp',
      hydra: 'assets/portrait-nor-geant.webp',
      bateauPeche: 'assets/portrait-nor-barque.webp',
      trireme: 'assets/portrait-nor-drakkar.webp',
      grandNavire: 'assets/portrait-nor-grand-drakkar.webp',
    },
  },
  // Les morts-vivants. (Leur idée et leurs images : atelier-blender/morts-vivants-consignes.md ; leurs os : js/ossements.js.)
  mort: {
    id: 'mort', name: 'Sans-Repos', desc: 'Armée de morts-vivants',
    devise: 'Ils se relèvent.',
    traits: [
      'Pouvoir, la Levée : là où vous touchez, un squelette sort de terre pour trois de vos soldats alentour (douze au plus), pour 30 secondes ; les ossements qui s’y trouvent se relèvent.',
      'Squelettes, Lanciers d’os et Archers d’os se forment par deux pour le prix d’un : deux fois plus nombreux, deux fois moins forts. La Marée des Atlantes ne les ralentit pas.',
      'Un squelette tombé laisse des ossements pendant 20 secondes : un Nécromancien proche le relève, une fois, avec la moitié de sa vie. Sans ossements autour de lui et l’ennemi en vue, il fait sortir un squelette de terre toutes les 15 secondes, pour 30 secondes.',
      'Le Nécromancien soigne deux fois moins que les autres soigneurs : protégez-le, toute l’armée tient à lui.',
      'Le Dragon d’os crache son feu à 3 cases ; abattu, il laisse sortir quatre squelettes pour 30 secondes.',
      'Technologie propre : Rites interdits, les ossements restent 40 secondes et se relèvent avec toute leur vie.',
    ],
    mods: {},
    // (Deux squelettes frappent à peine plus qu'un soldat, et encaissent à peine plus. L'archer surtout : l'ordinateur en fait le gros de son armée,
    // et à 3 d'attaque la paire tirait une fois et demie trop fort — 85 parties gagnées sur cent. Ainsi, une sur deux ; outils/peuples.mjs, outils/duels.mjs.)
    // `paire` : tant à la fois pour un seul prix ; `os` : laisse des ossements ; `releve` : les relève, à tant de cases, un toutes les tant de secondes ;
    // `appelle` : rien à relever, et l'ennemi à tant de cases : il en fait sortir un de terre, toutes les tant de secondes.
    troupes: {
      militia: { paire: 2, pop: 0.5, os: true, hp: 25, attack: 3, meleeArmor: 0, pierceArmor: 0, trainTime: 18 },
      spearman: { paire: 2, pop: 0.5, os: true, hp: 21, attack: 3, bonus: { cavalry: 5, siege: 3 }, trainTime: 16 },
      archer: { paire: 2, pop: 0.5, os: true, hp: 17, attack: 2, bonus: {}, trainTime: 20 },
      crossbowman: { os: true }, pavoisier: { os: true }, champion: { hp: 91 },
      priest: { heal: 4, releve: { portee: 5, cadence: 3 }, appelle: { vue: 8, cadence: 15 } },
      hydra: { morsures: 1, attack: 14, attackType: 'pierce', range: 3, projectile: true, hp: 240, bonus: { building: 7 }, laisse: 4 },
    },
    tech: 'rites',
    noms: {
      villager: { name: 'Fossoyeur' },
      militia: { name: 'Squelette', desc: 'Fantassin de base : ils sortent à deux pour le prix d’un, et leurs ossements se relèvent.' },
      spearman: { name: 'Lancier d’os', pluriel: 'Lanciers d’os', desc: 'Contre la cavalerie et les engins de siège : ils sortent à deux pour le prix d’un, et leurs ossements se relèvent.' },
      archer: { name: 'Archer d’os', pluriel: 'Archers d’os', desc: 'Tire de loin, très fragile : ils sortent à deux pour le prix d’un, et leurs ossements se relèvent.' },
      crossbowman: { name: 'Arbalétrier d’os', pluriel: 'Arbalétriers d’os' },
      horseArcher: { name: 'Archer des tombes', pluriel: 'Archers des tombes', desc: 'Tireur sur un cheval d’os : rapide, il tire puis s’esquive — idéal pour harceler. Craint les lances.' },
      scout: { name: 'Éclaireur blême', pluriel: 'Éclaireurs blêmes' },
      knight: { name: 'Cavalier des tombes', pluriel: 'Cavaliers des tombes', desc: 'Un revenant sur son cheval d’os. Fonce sur les tireurs et les ouvriers.' },
      champion: { name: 'Chevalier revenant', pluriel: 'Chevaliers revenants', desc: 'Armure noire et longue épée rouillée : le seul de cette armée qui tienne la ligne à lui tout seul.' },
      priest: { name: 'Nécromancien', desc: 'Relève les squelettes tombés près de lui, un toutes les 3 s ; quand il n’y en a pas et que l’ennemi est en vue, il en fait sortir un de terre toutes les 15 s. Rend 4 points de vie toutes les 2 s aux autres. Sans défense : toute l’armée tient à lui.' },
      ram: { name: 'Bélier-crâne', pluriel: 'Béliers-crânes' },
      catapult: { name: 'Catapulte d’os', pluriel: 'Catapultes d’os' },
      pavoisier: { name: 'Porte-cercueil', pluriel: 'Porte-cercueils' },
      frondeur: { name: 'Sorcière', fem: true, desc: 'Tireuse bon marché : ses feux follets abattent les archers et les archers montés. Portée courte, et rien pour se défendre au corps à corps.' },
      sapeur: { name: 'Spectre' },
      triton: { name: 'Mercenaire atlante', pluriel: 'Mercenaires atlantes' },
      hydra: { name: 'Dragon d’os', pluriel: 'Dragons d’os', desc: 'Un dragon réveillé à l’Autel noir : il encaisse comme une escouade et crache son feu à 3 cases. Abattu, il laisse sortir quatre squelettes. Occupe 3 places de population.' },
      towncenter: { name: 'Nécropole', fem: true, desc: 'Forme les fossoyeurs, stocke les ressources et permet de passer à l’âge suivant.' },
      house: { name: 'Crypte' },
      archery: { name: 'Archerie', desc: 'Entraîne Archers d’os, Sorcières, Arbalétriers d’os et Archers des tombes.' },
      temple: { name: 'Autel noir', desc: 'Forme les Nécromanciens, qui relèvent vos squelettes ; à l’Âge des Châteaux, réveille le Dragon d’os.' },
      tower: { name: 'Tour d’os' },
    },
    portraits: {
      villager: 'assets/portrait-mor-fossoyeur.webp',
      militia: 'assets/portrait-mor-soldat.webp',
      spearman: 'assets/portrait-mor-lancier.webp',
      archer: 'assets/portrait-mor-archer.webp',
      crossbowman: 'assets/portrait-mor-arbaletrier.webp',
      horseArcher: 'assets/portrait-mor-archer-monte.webp',
      scout: 'assets/portrait-mor-eclaireur.webp',
      knight: 'assets/portrait-mor-cavalier.webp',
      champion: 'assets/portrait-mor-revenant.webp',
      priest: 'assets/portrait-mor-necromancien.webp',
      ram: 'assets/portrait-mor-belier.webp',
      catapult: 'assets/portrait-mor-catapulte.webp',
      pavoisier: 'assets/portrait-mor-cercueil.webp',
      frondeur: 'assets/portrait-mor-sorciere.webp',
      sapeur: 'assets/portrait-mor-spectre.webp',
      hydra: 'assets/portrait-mor-dragon.webp',
      bateauPeche: 'assets/portrait-mor-barque.webp',
      trireme: 'assets/portrait-mor-galere.webp',
      grandNavire: 'assets/portrait-mor-vaisseau.webp',
    },
  },
  // Les samouraïs. (Leur idée et leurs images : atelier-blender/samourais-consignes.md ; leur premier coup : World.premierCoup, js/game.js.)
  samourai: {
    id: 'samourai', name: 'Kazéens', desc: 'Armée de samouraïs',
    devise: 'Le premier coup décide.',
    traits: [
      'Pouvoir, le Vent des pétales : un tourbillon de pétales se lève 20 secondes là où vous touchez. Un trait ennemi sur quatre s’y perd, et vos troupes y vont 25 % plus vite.',
      'Le premier coup : un Samouraï, un Cavalier samouraï ou un Maître d’armes qui n’a pas frappé depuis 8 secondes tire son sabre et frappe deux fois plus fort.',
      'Dans les pétales, un coup de sabre sur deux vaut un premier coup.',
      'Leur armure de laque est légère : Samouraï, Cavalier samouraï et Maître d’armes ont 10 % de points de vie en moins.',
      'L’Esprit renard court plus vite et voit plus loin que les autres éclaireurs.',
      'Le Dragon à la perle souffle droit devant lui, à 4 cases : son feu touche tous les ennemis qui s’y trouvent.',
      'Technologie propre : Lames pliées, le premier coup revient après 5 secondes et passe à travers l’armure.',
    ],
    mods: {},
    troupes: {
      militia: { premierCoup: 200, hp: 40 }, knight: { premierCoup: 200, hp: 90 }, champion: { premierCoup: 200, hp: 76 },
      scout: { speed: 1.95, los: 11 },
      hydra: { morsures: 1, attack: 12, attackType: 'pierce', range: 3, projectile: true, ligne: 4.5, hp: 250, speed: 1.05, bonus: { building: 7 } },
    },
    tech: 'lames',
    noms: {
      villager: { name: 'Paysanne', fem: true },
      militia: { name: 'Samouraï', desc: 'Fantassin au sabre, et bon marché : son premier coup frappe deux fois plus fort.' },
      spearman: { name: 'Lancier au chapeau', pluriel: 'Lanciers au chapeau' },
      archer: { name: 'Archère au grand arc', pluriel: 'Archères au grand arc' },
      crossbowman: { name: 'Arquebusier', desc: 'Sa balle de plomb porte plus loin que la flèche et perce l’armure de l’infanterie. Très lent à recharger.' },
      horseArcher: { name: 'Archère montée', pluriel: 'Archères montées', desc: 'Tireuse sur un cheval noir : rapide, elle tire puis s’esquive — idéale pour harceler. Craint les lances.' },
      scout: { name: 'Esprit renard', pluriel: 'Esprits renards', desc: 'Un renard blanc à neuf queues : le plus rapide des éclaireurs, et celui qui voit le plus loin.' },
      knight: { name: 'Cavalier samouraï', pluriel: 'Cavaliers samouraïs', desc: 'Un cheval au masque de dragon et son cavalier. Fonce sur les tireurs et les ouvriers ; son premier coup frappe deux fois plus fort.' },
      champion: { name: 'Maître d’armes', pluriel: 'Maîtres d’armes', desc: 'Un vieux maître en grande armure à cornes dorées : il tient la ligne là où le Samouraï plie, et son premier coup frappe deux fois plus fort.' },
      priest: { name: 'Prêtresse des cerisiers', pluriel: 'Prêtresses des cerisiers' },
      ram: { name: 'Bélier-dragon', pluriel: 'Béliers-dragons' },
      catapult: { name: 'Catapulte de bambou', pluriel: 'Catapultes de bambou' },
      pavoisier: { name: 'Porte-pavois', pluriel: 'Porte-pavois' },
      frondeur: { name: 'Ninja', desc: 'Tireur bon marché : ses étoiles de métal abattent les archers et les archers montés. Portée courte, et rien pour se défendre au corps à corps.' },
      sapeur: { name: 'Colosse au masque', pluriel: 'Colosses au masque' },
      triton: { name: 'Mercenaire atlante', pluriel: 'Mercenaires atlantes' },
      hydra: { name: 'Dragon à la perle', pluriel: 'Dragons à la perle', desc: 'Un long dragon éveillé au Sanctuaire : il encaisse comme une escouade, et son feu touche tous les ennemis alignés devant lui, à 4 cases. Occupe 3 places de population.' },
      trireme: { name: 'Jonque de guerre', pluriel: 'Jonques de guerre' },
      grandNavire: { name: 'Château flottant', pluriel: 'Châteaux flottants' },
      towncenter: { name: 'Château', desc: 'Forme les paysannes, stocke les ressources et permet de passer à l’âge suivant.' },
      barracks: { name: 'Dojo', fem: false },
      archery: { name: 'Archerie', desc: 'Entraîne Archères au grand arc, Ninjas, Arquebusiers et Archères montées.' },
      temple: { name: 'Sanctuaire', desc: 'Forme les Prêtresses des cerisiers, qui soignent vos troupes ; à l’Âge des Châteaux, éveille le Dragon à la perle.' },
      tower: { name: 'Pagode de guet', pluriel: 'Pagodes de guet' },
    },
    portraits: {
      villager: 'assets/portrait-sam-paysanne.webp',
      militia: 'assets/portrait-sam-samourai.webp',
      spearman: 'assets/portrait-sam-lancier.webp',
      archer: 'assets/portrait-sam-archere.webp',
      crossbowman: 'assets/portrait-sam-arquebusier.webp',
      horseArcher: 'assets/portrait-sam-archere-montee.webp',
      scout: 'assets/portrait-sam-renard.webp',
      knight: 'assets/portrait-sam-cavalier.webp',
      champion: 'assets/portrait-sam-general.webp',
      priest: 'assets/portrait-sam-pretresse.webp',
      ram: 'assets/portrait-sam-belier.webp',
      catapult: 'assets/portrait-sam-catapulte.webp',
      pavoisier: 'assets/portrait-sam-pavois.webp',
      frondeur: 'assets/portrait-sam-ninja.webp',
      sapeur: 'assets/portrait-sam-colosse.webp',
      hydra: 'assets/portrait-sam-dragon.webp',
      bateauPeche: 'assets/portrait-sam-barque.webp',
      trireme: 'assets/portrait-sam-jonque.webp',
      grandNavire: 'assets/portrait-sam-chateau-flottant.webp',
    },
  },
  // Le peuple de la jungle. (Ses images : atelier-blender/scripts/jungle*.py ; se cacher : Pouvoirs.cachee, js/pouvoirs.js ; le poison : World.empoisonner, js/game.js ; le vol : `carte.ciel`, js/mer.js.)
  ocelan: {
    id: 'ocelan', name: 'Océlans', desc: 'Peuple de la jungle',
    devise: 'On ne les voit pas venir.',
    traits: [
      'Pouvoir, la Jungle avance : fougères et lianes poussent 25 secondes là où vous touchez. L’ennemi n’y voit plus vos troupes et ne peut plus les viser, sauf un court instant après chacun de leurs coups. La marée n’y ralentit plus personne.',
      'Les fléchettes de leurs tireuses sont empoisonnées : la blessure fait encore mal pendant 5 secondes, quelle que soit l’armure. Un soin l’arrête.',
      'Le Serpent à plumes vole : il passe par-dessus les murs, les arbres et les rivières.',
      'Leur armure est légère : Guerrier-jaguar, Cavalier-jaguar et Colosse ont 10 % de points de vie en moins, la Tireuse montée 15 % et la Chasseresse à la sarbacane 20 %.',
      'Technologie propre : Venin de grenouille, le poison dure deux fois plus longtemps, et les javelots en portent aussi.',
    ],
    mods: {},
    troupes: {
      militia: { hp: 40 }, knight: { hp: 90 }, champion: { hp: 76 },
      archer: { hp: 24, poison: 5 }, horseArcher: { hp: 51, poison: 5 }, crossbowman: { poisonAppris: 5 },
      hydra: { vole: true, morsures: 1, attack: 17, hp: 230, speed: 1.15, bonus: { building: 12 } },
    },
    tech: 'venin',
    noms: {
      villager: { name: 'Cueilleuse', fem: true },
      militia: { name: 'Guerrier-jaguar', pluriel: 'Guerriers-jaguars', desc: 'Fantassin bon marché, au sabre de bois garni d’éclats d’obsidienne. Léger : il gagne à frapper depuis la jungle.' },
      spearman: { name: 'Lancier aux plumes', pluriel: 'Lanciers aux plumes' },
      archer: { name: 'Chasseresse à la sarbacane', pluriel: 'Chasseresses à la sarbacane', fem: true, desc: 'Tire à distance des fléchettes empoisonnées : la blessure fait encore mal un moment. Fragile au corps à corps.' },
      crossbowman: { name: 'Lanceur de javelots', pluriel: 'Lanceurs de javelots', desc: 'Son javelot part de plus loin que la fléchette et perce l’armure de l’infanterie. Lent à relancer.' },
      horseArcher: { name: 'Tireuse montée', pluriel: 'Tireuses montées', desc: 'Tireuse sur un jaguar noir : rapide, elle souffle sa fléchette empoisonnée puis s’esquive — idéale pour harceler. Craint les lances.' },
      scout: { name: 'Jaguar éclaireur', pluriel: 'Jaguars éclaireurs' },
      knight: { name: 'Cavalier-jaguar', pluriel: 'Cavaliers-jaguars', desc: 'Un guerrier sur son grand jaguar. Fonce sur les tireurs et les ouvriers.' },
      champion: { name: 'Colosse', desc: 'Un géant tatoué à la massue d’obsidienne : il tient la ligne là où le Guerrier-jaguar plie.' },
      priest: { name: 'Prêtresse au serpent', pluriel: 'Prêtresses au serpent' },
      ram: { name: 'Bélier au jaguar', pluriel: 'Béliers au jaguar' },
      catapult: { name: 'Catapulte de bambou', pluriel: 'Catapultes de bambou' },
      pavoisier: { name: 'Porte-pavois', pluriel: 'Porte-pavois' },
      frondeur: { name: 'Vieux chaman', pluriel: 'Vieux chamans', desc: 'Tireur bon marché : ses esprits verts abattent les archers et les archers montés. Portée courte, et rien pour se défendre au corps à corps.' },
      sapeur: { name: 'Gardien de pierre', pluriel: 'Gardiens de pierre' },
      triton: { name: 'Mercenaire atlante', pluriel: 'Mercenaires atlantes' },
      hydra: { name: 'Serpent à plumes', pluriel: 'Serpents à plumes', desc: 'Un serpent géant appelé au Temple du serpent : il encaisse comme une escouade et vole par-dessus les murs et les rivières. Occupe 3 places de population.' },
      trireme: { name: 'Pirogue de guerre', pluriel: 'Pirogues de guerre' },
      grandNavire: { name: 'Temple flottant', pluriel: 'Temples flottants' },
      towncenter: { name: 'Grande pyramide', fem: true, desc: 'Forme les cueilleuses, stocke les ressources et permet de passer à l’âge suivant.' },
      stable: { name: 'Enclos aux jaguars', fem: false },
      archery: { name: 'Archerie', desc: 'Entraîne Chasseresses à la sarbacane, Vieux chamans, Lanceurs de javelots et Tireuses montées.' },
      temple: { name: 'Temple du serpent', desc: 'Forme les Prêtresses au serpent, qui soignent vos troupes ; à l’Âge des Châteaux, appelle le Serpent à plumes.' },
      tower: { name: 'Tour de guet' },
    },
    portraits: {
      villager: 'assets/portrait-jun-cueilleuse.webp',
      militia: 'assets/portrait-jun-jaguar.webp',
      spearman: 'assets/portrait-jun-lancier.webp',
      archer: 'assets/portrait-jun-chasseresse.webp',
      crossbowman: 'assets/portrait-jun-javelots.webp',
      horseArcher: 'assets/portrait-jun-tireuse.webp',
      scout: 'assets/portrait-jun-eclaireur.webp',
      knight: 'assets/portrait-jun-cavalier.webp',
      champion: 'assets/portrait-jun-colosse.webp',
      priest: 'assets/portrait-jun-pretresse.webp',
      ram: 'assets/portrait-jun-belier.webp',
      catapult: 'assets/portrait-jun-catapulte.webp',
      pavoisier: 'assets/portrait-jun-pavois.webp',
      frondeur: 'assets/portrait-jun-chaman.webp',
      sapeur: 'assets/portrait-jun-gardien.webp',
      hydra: 'assets/portrait-jun-serpent.webp',
      bateauPeche: 'assets/portrait-jun-barque.webp',
      trireme: 'assets/portrait-jun-pirogue.webp',
      grandNavire: 'assets/portrait-jun-temple.webp',
    },
  },
};

/** Les peuples que le jeu propose — l'accueil, un tirage d'adversaire, une mesure : tous, sauf ceux qui sont en préparation. */
export function peuplesOfferts() {
  return Object.values(CIVILISATIONS).filter((c) => !c.enPreparation);
}

/** L'identifiant d'une civilisation connue, sinon celle par défaut (réglage ou sauvegarde abîmés). */
export function civDe(id) {
  return typeof id === 'string' && Object.prototype.hasOwnProperty.call(CIVILISATIONS, id) ? id : DEFAULT_CIV;
}
/** Ce que l'interface affiche d'un type. Ne remplace JAMAIS entity.def : les règles s'y lisent. */
export function ficheDe(type, civ) {
  const def = entityDef(type);
  const propre = CIVILISATIONS[civDe(civ)].noms[type];
  // (Un nom surchargé n'hérite pas du pluriel du nom atlante.)
  return propre ? { ...def, pluriel: undefined, ...propre } : def;
}
/** Nom accordé au nombre : « Fellah », « 3 Fellahs », « 3 Villageois ». */
export function nomDe(type, civ, n = 1) {
  const { name, pluriel } = ficheDe(type, civ);
  if (n <= 1) return name;
  return pluriel || (/[sxz]$/.test(name) ? name : `${name}s`);   // nom composé : son pluriel est écrit (`pluriel`)
}
/**
 * La définition d'une troupe pour un peuple : celle de UNIT_TYPES — l'objet lui-même quand le peuple n'y change
 * rien —, sinon une copie où s'appliquent sa vitesse (`vitesse`, en pour cent) et ce que `troupes` y change.
 * Les RÈGLES s'y lisent (World.defTroupe la porte ensuite au niveau du joueur) ; l'affichage passe par ficheDe.
 */
const TROUPES_DES_PEUPLES = {};
export function troupeDe(type, civ) {
  const base = UNIT_TYPES[type];
  const peuple = CIVILISATIONS[civDe(civ)];
  const pourCent = peuple.vitesse && peuple.vitesse[type];
  const change = peuple.troupes && peuple.troupes[type];
  if (!base || (!pourCent && !change)) return base;
  const cle = `${peuple.id}:${type}`;
  if (!TROUPES_DES_PEUPLES[cle]) {
    TROUPES_DES_PEUPLES[cle] = Object.freeze({ ...base, ...(pourCent ? { speed: (base.speed * pourCent) / 100 } : {}), ...(change || {}) });
  }
  return TROUPES_DES_PEUPLES[cle];
}
/** La technologie propre à un peuple (son identifiant dans TECHS), ou null. */
export function techDe(civ) {
  return CIVILISATIONS[civDe(civ)].tech || null;
}
/** Le portrait d'un type dans cette civilisation, à défaut celui des Atlantes, ou null. */
export function portraitDe(type, civ) {
  return CIVILISATIONS[civDe(civ)].portraits[type] || PORTRAITS[type] || null;
}

// Quantité de ressource contenue par case de terrain.
export const RESOURCE_TILE_AMOUNT = {
  wood: 120,
  gold: 550,
  food: 160, // buissons de baies
};

export function unitDef(type) { return UNIT_TYPES[type]; }
export function buildingDef(type) { return BUILDING_TYPES[type]; }
export function entityDef(type) { return UNIT_TYPES[type] || BUILDING_TYPES[type]; }

// --- La langue -----------------------------------------------------------------
//
// Les noms et les descriptions des tables ci-dessus sont la source française.
// Dans une autre langue, ils sont remplacés ici, une fois, par leur traduction
// (js/langue.js) ; en français, rien ne bouge.

/** Les champs qui portent du texte pour le joueur. */
const CHAMPS_DE_TEXTE = ['name', 'desc', 'short', 'pluriel'];
/** Les tables qui portent du texte pour le joueur. */
const TABLES_DE_TEXTE = [STANCES, AGES, UNIT_TYPES, BUILDING_TYPES, TECHS, GAME_SPEEDS, GAME_MODES, DIFFICULTIES, MAP_SIZES, RELIEFS, CLIMATS, COULEURS_EQUIPES, CIVILISATIONS];

/**
 * Passe sur chaque texte des tables : `visite(objet, champ)`. Sert à traduire
 * (ci-dessous) et à recenser ce qui est à traduire (outils/langues.mjs). Un
 * chiffre romain n'est pas un texte.
 */
export function textesDesTables(visite) {
  const marcher = (objet, profondeur) => {
    if (!objet || typeof objet !== 'object' || profondeur > 6) return;
    for (const [champ, valeur] of Object.entries(objet)) {
      if (typeof valeur === 'string') {
        // (Un pourcentage se traduit aussi : l'anglais n'y met pas d'espace.)
        if (CHAMPS_DE_TEXTE.includes(champ) && (/[A-Za-zÀ-ÿ]{2,}/.test(valeur) || valeur.includes('%')) && !/^[IVX]+$/.test(valeur)) visite(objet, champ);
      } else marcher(valeur, profondeur + 1);
    }
  };
  for (const table of TABLES_DE_TEXTE) marcher(table, 0);
  for (const ressource of Object.keys(RESOURCE_LABELS)) visite(RESOURCE_LABELS, ressource);
  // (Ce qui fait jouer chaque peuple autrement : sa devise et ses traits.)
  for (const peuple of Object.values(CIVILISATIONS)) {
    visite(peuple, 'devise');
    peuple.traits.forEach((_, i) => visite(peuple.traits, i));
  }
}

/** Le pluriel français d'un nom : celui qui est écrit, sinon la règle (« s », sauf après s, x ou z). */
const plurielFrancais = (fiche) => fiche.pluriel || (/[sxz]$/.test(fiche.name) ? fiche.name : `${fiche.name}s`);
/** Les fiches dont le nom se compte (« 3 Miliciens ») : les unités, et leurs noms propres à un peuple. (Un bâtiment ne se compte nulle part.) */
const fichesQuiSeComptent = () => [
  ...Object.values(UNIT_TYPES),
  ...Object.values(CIVILISATIONS).flatMap((c) => Object.entries(c.noms).filter(([type]) => UNIT_TYPES[type]).map(([, fiche]) => fiche)),
].filter((fiche) => fiche && typeof fiche.name === 'string');

/**
 * Les noms qui se comptent, sous la forme « un|plusieurs » que lit `accord`
 * (js/langue.js) : « Milicien|Miliciens », « Villageois|Villageois ». Le
 * pluriel ne suit pas la même règle d'une langue à l'autre : chaque langue
 * écrit les siens (`{ one: 'Militiaman', other: 'Militiamen' }`).
 */
export function accordsDesTables() {
  return [...new Set(fichesQuiSeComptent().map((fiche) => `${fiche.name}|${plurielFrancais(fiche)}`))];
}

if (LANGUE !== 'fr') {
  // Les pluriels d'abord, tant que les noms sont encore français ; puis les textes ; puis chaque fiche reçoit
  // son pluriel écrit. Sans traduction, la règle française s'appliquera au nom traduit (voir nomDe).
  const pluriels = new Map();
  for (const fiche of fichesQuiSeComptent()) {
    const un = fiche.name, plusieurs = plurielFrancais(fiche);
    const traduit = accord(2, un, plusieurs);
    if (!SANS_TRADUCTION.has(`${un}|${plusieurs}`)) pluriels.set(fiche, traduit);
  }
  textesDesTables((objet, champ) => { objet[champ] = txt(objet[champ]); });
  for (const [fiche, pluriel] of pluriels) fiche.pluriel = pluriel;
}
