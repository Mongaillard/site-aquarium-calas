// ---------------------------------------------------------------------------
// Les collections : ce qui se collectionne et se porte. Des emblèmes (nos
// troupes, nos bêtes et nos cités, en image), des cadres, des bannières et des mots de titre — de l'apparence,
// jamais de puissance.
//
// Une collection est un thème. Elle a neuf emblèmes (dix-huit pour une
// collection de saison : deux planches) et, à ses couleurs, un grade, une
// épithète, une bannière et un cadre. Les deux mots font un titre, et ils se
// mélangent d'une collection à l'autre : « Dompteur » + « des Étoiles ».
//
// `source` dit d'où viennent ses pièces :
//   depart   : données à tous ;
//   coffres  : ses emblèmes sortent des coffres et s'achètent en Éclats ;
//              le grade, la bannière, le cadre et l'épithète se gagnent en
//              avançant dans la collection (PROGRESSION.collections.paliers) ;
//   boutique : vendue entière, en Couronnes, contenu affiché
//              (PROGRESSION.collections.lots) ;
//   saison   : la route d'une saison (PROGRESSION.saisons) ; elle a en plus un
//              étendard et un grade de champion, pour les plus hautes ligues ;
//   ligues   : les cadeaux des promotions (PROGRESSION.ligues[…].promotion) ;
//   atelier  : ses pièces s'achètent une à une, en Éclats, chacune à son prix
//              (PROGRESSION.collections.atelier) — les teintures des troupes ;
//   offre    : ses pièces viennent avec une offre de la boutique en argent réel,
//              et de nulle part ailleurs (PROGRESSION.boutique.offres) — de
//              l'apparence, que ni les Éclats ni les Couronnes n'achètent ;
//   campagne : ses pièces se gagnent en finissant les chapitres de la campagne
//              (PROGRESSION.campagne) — rien ne les achète.
//
// Une teinture (`genre: 'teinture'`) habille les troupes du joueur d'une autre
// matière : `matiere` est sa clé dans js/teintures.js, `pastille` sa couleur
// dans les menus. Elle se porte comme le reste du blason, et ne change rien
// au combat. Chaque saison a la sienne (`teinture`) : la vedette de son Passe.
//
// Les emblèmes sont montés par atelier-blender/scripts/vignettes.py — les
// troupes, les bâtiments et les terrains du jeu — et rangés par planches de
// neuf, 3 × 3 : `rang` est la case, de gauche à droite et de haut en bas. Leur
// identifiant est celui de la pièce dans les sauvegardes : il ne change plus,
// même quand l'image et le nom changent. Les cadres sont des anneaux modelés
// (`anneau` : leur case dans assets/interface/cadres.webp), les bannières un
// motif tracé par js/blason.js (motif, couleurs) sous les plis d'une étoffe.
//
// Ni prix, ni chances, ni seuils ici : ils sont avec les autres réglages, dans
// js/progression-config.js. Pour ajouter une collection : une planche dans
// assets/collections, une entrée ci-dessous, et son nom dans sw.js.
// ---------------------------------------------------------------------------

import { LANGUE, txt } from './langue.js';

/** Les sortes de pièces, dans l'ordre où le blason les montre. */
export const GENRES = ['embleme', 'cadre', 'banniere', 'grade', 'epithete', 'teinture'];
export const NOMS_DES_GENRES = { embleme: 'Emblème', cadre: 'Cadre', banniere: 'Bannière', grade: 'Titre', epithete: 'Titre', teinture: 'Teinture' };

const C = 'commune', R = 'rare', E = 'epique';
const planche = (nom) => `assets/collections/${nom}.webp`;

// Les couleurs des bannières : des teintures de héraldique, sourdes — la lumière vient des plis de l'étoffe.
const ENCRE = '#17120e', PAPIER = '#e6d6b2', BLANC = '#efe7d6', SABLE = '#cdb27a';
const OR = '#cf9c38', GUEULES = '#8f2419', AZUR = '#2c659c', MARINE = '#152c56';
const SINOPLE = '#41602a', BOIS = '#80522a', FER = '#747d88';
const POURPRE = '#46297a', CITROUILLE = '#c9641a', NUIT = '#221a3e', BRONZE = '#96632f';
const GLACE = '#9fc2d4';

const DEFINITIONS = [
  {
    id: 'depart', nom: 'Le Départ', source: 'depart',
    grade: 'Villageois',
    banniere: { nom: 'Bannière de toile', fond: SABLE, trait: '#bd9f63', motif: 'bandes' },
    cadre: { nom: 'Cadre de corde' },
  },
  {
    id: 'bassecour', nom: 'La Vie sauvage', source: 'coffres', planches: ['bassecour'],
    emblemes: [
      ['cochon-couronne', 'Cochon des bois', C],
      ['poule-guerriere', 'Biche aux aguets', C],
      ['mouton-volant', 'La Biche et son faon', C],
      ['cerf-a-lunettes', 'Cerf au galop', C],
      ['ane-charge', 'Compagnie de cochons', C],
      ['chevre-du-rempart', 'Cerf des neiges', R],
      ['canard-amiral', 'Harde au bord de l’eau', R],
      ['cochon-chevalier', 'Biche de l’oasis', R],
      ['roi-des-cochons', 'Le Grand Cerf', E],
    ],
    grade: 'Traqueur', epithete: 'des Grands Bois',
    banniere: { fond: SINOPLE, trait: '#2f4a1f', motif: 'losanges' },
    cadre: {},
  },
  {
    id: 'maree', nom: 'Les Atlantes', source: 'coffres', planches: ['maree'],
    emblemes: [
      ['crabe-garde', 'Milicien au bouclier rond', C],
      ['poisson-bouffon', 'Lancier au cimier', C],
      ['meduse-lanterne', 'Archer encapuchonné', C],
      ['bernard-proprietaire', 'Frondeur des collines', C],
      ['etoile-en-vacances', 'Pavoisier au trident', C],
      ['poulpe-forgeron', 'Cavalier caparaçonné', R],
      ['hippocampe-de-course', 'Triton des profondeurs', R],
      ['tortue-forteresse', 'Prêtresse des marées', R],
      ['requin-couronne', 'Le Champion d’Atlantide', E],
    ],
    grade: 'Amiral', epithete: 'des Sept Mers',
    banniere: { fond: AZUR, trait: MARINE, motif: 'vagues' },
    cadre: {},
  },
  {
    id: 'sables', nom: 'Les Solariens', source: 'coffres', planches: ['sables'],
    emblemes: [
      ['dromadaire-a-lunettes', 'Garde du palais', C],
      ['scarabee-du-soleil', 'Lancier du Soleil', C],
      ['cactus-boxeur', 'Frondeuse des dunes', C],
      ['momie-emmelee', 'Fellah au travail', C],
      ['fennec-curieux', 'Chacal dressé pour la guerre', C],
      ['chat-pharaon', 'Archère du désert', R],
      ['crocodile-a-bouee', 'Méhariste au galop', R],
      ['scorpion-barbier', 'Prêtre du Soleil levant', R],
      ['sphinx-qui-baille', 'Le Garde à tête de chacal', E],
    ],
    grade: 'Pharaon', epithete: 'des Sables',
    banniere: { fond: OR, trait: GUEULES, motif: 'rayons' },
    cadre: {},
  },
  {
    id: 'chantier', nom: 'Les Grandes Cités', source: 'coffres', planches: ['chantier'],
    emblemes: [
      ['villageois-endormi', 'Villageois au travail', C],
      ['brouette-de-course', 'Moulin atlante', C],
      ['seau-perce', 'Grenier du désert', C],
      ['navet-geant', 'Tour de guet des marais', C],
      ['casse-croute', 'Mine aux cristaux', C],
      ['arbre-tetu', 'La Forteresse d’os', R],
      ['pepite-geante', 'Le Palais du Soleil', R],
      ['maison-de-travers', 'L’Observatoire des étoiles', R],
      ['grand-architecte', 'La Cité d’Atlantide', E],
    ],
    grade: 'Bâtisseur', epithete: 'des Cités',
    banniere: { fond: BOIS, trait: '#553314', motif: 'chevrons' },
    cadre: {},
  },
  {
    id: 'gaffes', nom: 'Les Gorvaks', source: 'coffres', planches: ['gaffes'],
    emblemes: [
      ['fleche-ventouse', 'Gobelin aux aguets', C],
      ['carte-a-l-envers', 'Cogneur au hachoir', C],
      ['bouclier-marmite', 'Caillasseur teigneux', C],
      ['lance-tordue', 'Embrocheur au crâne', C],
      ['drapeau-blanc', 'Chasseur des marais', C],
      ['belier-coince', 'Chevaucheur de sanglier', R],
      ['chevalier-a-l-envers', 'Chamane aux bois de cerf', R],
      ['catapulte-a-cochon', 'Briseur à la grande hache', R],
      ['general-boulette', 'Le Gros Bouclier', E],
    ],
    grade: 'Chef de clan', epithete: 'des Marais',
    banniere: { fond: GUEULES, trait: '#2a1613', motif: 'damier' },
    cadre: {},
  },
  {
    id: 'monstres', nom: 'Les Créatures', source: 'coffres', planches: ['monstres'],
    emblemes: [
      ['dragon-enrhume', 'Loup des marais', C],
      ['cyclope-myope', 'Chacal noir', C],
      ['kraken-tricoteur', 'Destrier des étoiles', C],
      ['griffon-facteur', 'Sanglier de guerre', C],
      ['minotaure-perdu', 'Dromadaire des sables', C],
      ['sirene-rockeuse', 'Golem de pierre blanche', R],
      ['phenix-frileux', 'Troll à la massue', R],
      ['sphinx-aux-enigmes', 'Sphinx royal', R],
      ['hydre-aux-trois-glaces', 'L’Hydre et le Dragon', E],
    ],
    grade: 'Dompteur', epithete: 'des Monstres',
    banniere: { fond: '#255a4c', trait: '#5da58a', motif: 'ecailles' },
    cadre: {},
  },
  {
    id: 'banquet', nom: 'Les Astréens', source: 'coffres', planches: ['banquet'],
    emblemes: [
      ['jambon-royal', 'Novice en robe pourpre', C],
      ['fromage-fortifie', 'Apprenti à la fronde', C],
      ['tarte-aux-baies', 'Alchimiste de guerre', C],
      ['poisson-evade', 'Hallebardier astral', C],
      ['pain-bouclier', 'Messager à cheval', C],
      ['marmite-magique', 'Garde aux runes', R],
      ['gateau-chateau', 'Guérisseuse au bâton', R],
      ['chef-moustachu', 'Chevalier des étoiles', R],
      ['grand-festin', 'Le Grand Mage', E],
    ],
    grade: 'Astrologue', epithete: 'des Étoiles',
    banniere: { fond: POURPRE, trait: OR, motif: 'etoiles' },
    cadre: {},
  },
  {
    id: 'cour', nom: 'Le Trésor royal', source: 'boutique', planches: ['cour'],
    emblemes: [
      ['roi-grenouille', 'Couronne du roi', C],
      ['couronne-trop-grande', 'Épées croisées', C],
      ['bouffon-jongleur', 'Écu de la garde', C],
      ['trompette-nouee', 'Livre des comptes', C],
      ['trone-de-sable', 'Décret scellé', C],
      ['chat-du-trone', 'Sceptre au rubis', R],
      ['reine-des-abeilles', 'Coffret du trésorier', R],
      ['empereur-manchot', 'Lauriers du vainqueur', R],
      ['portrait-officiel', 'Le Trésor du roi', E],
    ],
    grade: 'Chambellan', epithete: 'de la Cour',
    banniere: { fond: '#5e1420', trait: OR, motif: 'losanges' },
    cadre: {},
  },
  {
    id: 'ligues', nom: 'Les Ligues', source: 'ligues',
    pieces: [
      { id: 'recrue', genre: 'grade', nom: 'Recrue' },
      { id: 'bronze', genre: 'banniere', nom: 'Bannière de Bronze', fond: BRONZE, trait: '#6b431b', motif: 'bandes' },
      { id: 'fer', genre: 'banniere', nom: 'Bannière de Fer', fond: FER, trait: '#4a525c', motif: 'chevrons' },
      { id: 'capitaine', genre: 'grade', nom: 'Capitaine' },
      { id: 'or', genre: 'cadre', nom: 'Cadre d’Or', anneau: 'or' },
      { id: 'stratege', genre: 'grade', nom: 'Stratège' },
      { id: 'orichalque', genre: 'cadre', nom: 'Cadre d’Orichalque', anneau: 'orichalque' },
      { id: 'empereur', genre: 'grade', nom: 'Empereur' },
      { id: 'legende', genre: 'grade', nom: 'Légende' },
      { id: 'legendes', genre: 'cadre', nom: 'Cadre des Légendes', anneau: 'legendes' },
    ],
  },
  {
    id: 'teintures', nom: 'Les Teintures', source: 'atelier',
    pieces: [
      { id: 'argent', genre: 'teinture', nom: 'Teinture d’argent', matiere: 'argent', pastille: '#d5dae2' },
      { id: 'jade', genre: 'teinture', nom: 'Teinture de jade', matiere: 'jade', pastille: '#3fbf7f' },
      { id: 'obsidienne', genre: 'teinture', nom: 'Teinture d’obsidienne', matiere: 'obsidienne', pastille: '#3a3340' },
      { id: 'amethyste', genre: 'teinture', nom: 'Teinture d’améthyste', matiere: 'amethyste', pastille: '#9a5fd6' },
    ],
  },
  {
    id: 'citrouilles', nom: 'La Nuit des Citrouilles', source: 'saison', planches: ['citrouilles', 'citrouilles2'],
    emblemes: [
      ['citrouille-casquee', 'Citrouille casquée', C],
      ['fantome-du-villageois', 'Fantôme du villageois', C],
      ['chauve-souris-messagere', 'Messagère de minuit', C],
      ['chat-de-minuit', 'Chacal de minuit', C],
      ['epouvantail-lancier', 'Embrocheur de la nuit', C],
      ['coffre-a-bonbons', 'Coffre maudit', C],
      ['araignee-au-hamac', 'Lanternes des bois', R],
      ['squelette-archer', 'Archer spectral', R],
      ['chaudron-gourmand', 'Chaudron du chamane', R],
      ['loup-garou-frileux', 'Loup au clair de lune', R],
      ['sorciere-au-belier', 'Sorcier à cheval', R],
      ['vampire-a-la-tomate', 'Chamane masqué', R],
      ['citrouille-catapultee', 'Citrouille catapultée', R],
      ['hibou-veilleur', 'Tour de la veille', R],
      ['lanterne-navet', 'Crâne et haches', R],
      ['hydre-fantome', 'L’Hydre fantôme', E],
      ['pharaon-citrouille', 'Le Sphinx de la nuit', E],
      ['reine-de-la-nuit', 'La Reine de la Nuit', E],
    ],
    grade: 'Veilleur', epithete: 'des Citrouilles',
    banniere: { fond: NUIT, trait: CITROUILLE, motif: 'etoiles' },
    cadre: {},
    etendard: { nom: 'Étendard de la Nuit', fond: CITROUILLE, trait: ENCRE, motif: 'damier' },
    champion: 'Seigneur de minuit',
    teinture: { nom: 'Teinture de feu follet', matiere: 'feuFollet', pastille: '#93d63c' },
  },
  {
    id: 'tournoi', nom: 'Le Grand Tournoi', source: 'saison', planches: ['tournoi', 'tournoi2'],
    emblemes: [
      ['chevalier-en-pantoufles', 'Jouteur atlante', C],
      ['lance-en-mousse', 'Flèches du concours', C],
      ['cheval-de-bois', 'Archer sur destrier blanc', C],
      ['ecuyer-deborde', 'Écuyer à l’épée', C],
      ['heaume-a-plume', 'Heaume à plume', C],
      ['bouclier-troue', 'Écu du tournoi', C],
      ['jouteur-desarconne', 'Jouteur astréen', R],
      ['mouchoir-geant', 'Jouteur gorvak', R],
      ['heraut-essouffle', 'Jouteur solarien', R],
      ['cochon-de-joute', 'Duel à l’épée', R],
      ['tribune-en-folie', 'Duel des lances', R],
      ['trophee-trop-lourd', 'Couronne de lauriers', R],
      ['arbitre-au-sablier', 'Sablier de l’arbitre', R],
      ['duel-de-dromadaires', 'Duel de dromadaires', R],
      ['triton-jouteur', 'Triton au trident', R],
      ['champion-masque', 'Le Champion masqué', E],
      ['coupe-d-orichalque', 'La Coupe d’Orichalque', E],
      ['roi-du-tournoi', 'Le Roi du Tournoi', E],
    ],
    grade: 'Jouteur', epithete: 'du Tournoi',
    banniere: { fond: GUEULES, trait: OR, motif: 'chevrons' },
    cadre: {},
    etendard: { nom: 'Étendard du Tournoi', fond: MARINE, trait: OR, motif: 'bandes' },
    champion: 'Roi de la joute',
    teinture: { nom: 'Teinture de pourpre', matiere: 'pourpre', pastille: '#8f2aa3' },
  },
  {
    id: 'froid', nom: 'Le Grand Froid', source: 'saison', planches: ['froid', 'froid2'],
    emblemes: [
      ['bonhomme-de-garde', 'Garde dans la neige', C],
      ['manchot-glisseur', 'Biche des neiges', C],
      ['villageois-emmitoufle', 'Bûcheron d’hiver', C],
      ['chocolat-chaud', 'Archer des neiges', C],
      ['luge-de-combat', 'Catapulte givrée', C],
      ['moufles-geantes', 'Frondeuse transie', C],
      ['sapin-de-caserne', 'Caserne sous la neige', R],
      ['dromadaire-frileux', 'Dromadaire dans la neige', R],
      ['triton-patineur', 'Triton des glaces', R],
      ['ours-calin', 'Troll des neiges', R],
      ['sphinx-en-glacon', 'Sphinx givré', R],
      ['yeti-timide', 'Golem de glace', R],
      ['renne-eclaireur', 'Le Cerf blanc', R],
      ['igloo-fortifie', 'Tour sous la neige', R],
      ['treve-du-feu', 'La Trêve d’hiver', R],
      ['hydre-enrhumee', 'L’Hydre des glaces', E],
      ['roi-des-neiges', 'Le Mage des neiges', E],
      ['grand-traineau', 'Le Dragon blanc', E],
    ],
    grade: 'Gardien du gel', epithete: 'du Grand Froid',
    banniere: { fond: GLACE, trait: BLANC, motif: 'losanges' },
    cadre: {},
    etendard: { nom: 'Étendard du Grand Froid', fond: MARINE, trait: BLANC, motif: 'etoiles' },
    champion: 'Maître des neiges',
    teinture: { nom: 'Teinture de neige', matiere: 'neige', pastille: '#f4f6f8' },
  },
  // Ce que seule l'offre de bienvenue donne (PROGRESSION.boutique.offres.bienvenue) : un cadre et un mot de
  // titre. De l'apparence, à contenu fixe et affiché — la seule chose du jeu qui ne se gagne pas en jouant.
  {
    id: 'pionnier', nom: 'Le Pionnier', source: 'offre',
    pieces: [
      { id: 'cadre', genre: 'cadre', nom: 'Cadre du Pionnier', anneau: 'pionnier' },
      { id: 'grade', genre: 'grade', nom: 'Pionnier' },
    ],
  },
  // Ce que la campagne donne (PROGRESSION.campagne.chapitres) : un mot de titre pour un chapitre fini, et sa
  // suite pour toutes ses étoiles — « Découvreur de la Rive », « Porteur du Dernier Feu ».
  {
    id: 'campagne', nom: 'La Campagne', source: 'campagne',
    pieces: [
      { id: 'grade', genre: 'grade', nom: 'Découvreur' },
      { id: 'epithete', genre: 'epithete', nom: 'de la Rive' },
      { id: 'atlante-grade', genre: 'grade', nom: 'Navigateur' }, { id: 'atlante-epithete', genre: 'epithete', nom: 'du Phare' },
      { id: 'solarien-grade', genre: 'grade', nom: 'Guetteur' }, { id: 'solarien-epithete', genre: 'epithete', nom: 'des Tombeaux' },
      { id: 'orque-grade', genre: 'grade', nom: 'Innocent' }, { id: 'orque-epithete', genre: 'epithete', nom: 'de la Casserole' },
      { id: 'boreen-grade', genre: 'grade', nom: 'Trappeur' }, { id: 'boreen-epithete', genre: 'epithete', nom: 'du Long Hiver' },
      { id: 'samourai-grade', genre: 'grade', nom: 'Duelliste' }, { id: 'samourai-epithete', genre: 'epithete', nom: 'du Premier Coup' },
      { id: 'ocelan-grade', genre: 'grade', nom: 'Porteur' }, { id: 'ocelan-epithete', genre: 'epithete', nom: 'du Dernier Feu' },
      { id: 'mort-grade', genre: 'grade', nom: 'Réveillé' }, { id: 'mort-epithete', genre: 'epithete', nom: 'en Sursaut' },
      { id: 'mage-grade', genre: 'grade', nom: 'Apprenti' }, { id: 'mage-epithete', genre: 'epithete', nom: 'de la Neuvième Étoile' },
    ],
  },
];

/** Les pièces d'une définition, dans l'ordre : emblèmes, grade, bannière, cadre, épithète, puis celles d'une saison. */
function piecesDe(d) {
  const pieces = [];
  const ajouter = (id, genre, nom, rarete, reste = {}) => pieces.push({ id: `${d.id}.${id}`, genre, nom, rarete, collection: d.id, ...reste });
  (d.emblemes || []).forEach(([id, nom, rarete], i) => ajouter(id, 'embleme', nom, rarete, { planche: planche(d.planches[Math.floor(i / 9)]), rang: i % 9 }));
  for (const p of d.pieces || []) { const { id, genre, nom, ...reste } = p; ajouter(id, genre, nom, R, reste); }
  // (« Bannière de la Basse-cour » : l'épithète sert de complément au nom.)
  const de = d.epithete ? ` ${d.epithete}` : '';
  if (d.grade) ajouter('grade', 'grade', d.grade, R);
  if (d.banniere) { const { nom, ...reste } = d.banniere; ajouter('banniere', 'banniere', nom || `Bannière${de}`, R, reste); }
  if (d.cadre) { const { nom, ...reste } = d.cadre; ajouter('cadre', 'cadre', nom || `Cadre${de}`, E, { anneau: d.id, ...reste }); }
  if (d.epithete) ajouter('epithete', 'epithete', d.epithete, E);
  if (d.etendard) { const { nom, ...reste } = d.etendard; ajouter('etendard', 'banniere', nom, E, reste); }
  if (d.champion) ajouter('champion', 'grade', d.champion, E);
  // (La teinture d'une saison : la vedette de son Passe.)
  if (d.teinture) { const { nom, ...reste } = d.teinture; ajouter('teinture', 'teinture', nom, E, reste); }
  return pieces;
}

function figer(objet) {
  for (const valeur of Object.values(objet)) {
    if (valeur && typeof valeur === 'object' && !Object.isFrozen(valeur)) figer(valeur);
  }
  return Object.freeze(objet);
}

const toutes = {};
const collections = DEFINITIONS.map((d) => {
  const pieces = piecesDe(d);
  for (const p of pieces) toutes[p.id] = p;
  return {
    id: d.id, nom: d.nom, source: d.source,
    planches: (d.planches || []).map(planche),
    pieces: pieces.map((p) => p.id),
    emblemes: pieces.filter((p) => p.genre === 'embleme').map((p) => p.id),
  };
});

// --- La langue -----------------------------------------------------------------
// Les noms ci-dessus sont écrits en français, la langue source. Dans une autre
// langue, ils sont remplacés ici, une fois, par leur traduction (js/langue.js)
// — avant que les tables soient figées ; en français, rien ne bouge. Les
// identifiants (des collections, des pièces, des genres) ne se traduisent pas :
// les sauvegardes les contiennent.

/**
 * Passe sur chaque texte de ces tables : `visite(objet, champ)`. Sert à
 * traduire (ci-dessous) et à recenser ce qui est à traduire
 * (outils/langues.mjs) : le nom des genres, des collections et des pièces —
 * « Bannière de la Basse-cour » est un nom entier, pas un mot suivi d'une
 * épithète.
 */
export function textesATraduire(visite) {
  for (const genre of Object.keys(NOMS_DES_GENRES)) visite(NOMS_DES_GENRES, genre);
  for (const c of collections) visite(c, 'nom');
  for (const p of Object.values(toutes)) visite(p, 'nom');
}

if (LANGUE !== 'fr') textesATraduire((objet, champ) => { objet[champ] = txt(objet[champ]); });

/** Toutes les pièces du jeu, par identifiant (« bassecour.cochon-couronne ») : `genre`, `nom`, `rarete`, `collection`, et de quoi les dessiner. */
export const PIECES = figer(toutes);
/** Les collections, dans l'ordre de l'album : `id`, `nom`, `source`, `planches`, `pieces` et `emblemes` (des identifiants). */
export const COLLECTIONS = figer(collections);

const parId = {};
for (const c of COLLECTIONS) parId[c.id] = c;
/** Une collection par son identifiant, ou null. */
export const collection = (id) => (typeof id === 'string' && Object.prototype.hasOwnProperty.call(parId, id) ? parId[id] : null);
/** Une pièce par son identifiant, ou null. */
export const piece = (id) => (typeof id === 'string' && Object.prototype.hasOwnProperty.call(PIECES, id) ? PIECES[id] : null);
/** L'identifiant de la pièce d'une collection qui porte ce nom court (« grade », « cadre », « etendard »…), ou null. */
export const pieceDe = (collectionId, court) => (piece(`${collectionId}.${court}`) ? `${collectionId}.${court}` : null);

/**
 * Le titre que font un grade et une épithète (leurs noms) : « Dompteur du Banquet ». Sans épithète : le grade seul.
 * L'ordre des deux mots est affaire de langue : le français met le grade d'abord ; une autre langue les range à sa
 * façon, par sa traduction de « {grade} {épithète} » (l'anglais dit « Banquet Tamer »).
 */
export function composerTitre(grade, epithete) {
  if (!epithete) return grade;
  return txt('{grade} {épithète}').replace('{grade}', () => grade).replace('{épithète}', () => epithete);
}

/** Ce que tout joueur porte au départ : son blason avant d'avoir rien gagné. */
export const BLASON_DE_DEPART = Object.freeze({ embleme: null, cadre: 'depart.cadre', banniere: 'depart.banniere', grade: 'depart.grade', epithete: null, teinture: null });

/**
 * La bannière que porte ce blason, telle que la partie la plante au sol près du bâtiment principal du joueur
 * (js/render.js, dessinerEtendard) : `{ fond, trait, motif }`. Celle du départ pour un blason sans bannière lisible.
 */
export function banniereDe(blason) {
  const p = (blason && piece(blason.banniere)) || PIECES[BLASON_DE_DEPART.banniere];
  return p && p.genre === 'banniere' ? { fond: p.fond, trait: p.trait, motif: p.motif } : null;
}

/** La matière (clé de js/teintures.js) de la teinture que porte ce blason, ou null : les troupes telles qu'elles sont peintes. */
export function matiereDe(blason) {
  const p = blason ? piece(blason.teinture) : null;
  return p && p.genre === 'teinture' ? p.matiere : null;
}
