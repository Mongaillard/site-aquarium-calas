// ---------------------------------------------------------------------------
// Réglages de la progression : classement, ligues, saisons, coffres, fragments
// et niveaux des troupes. TOUTES les valeurs d'équilibrage sont ici, dans un
// seul objet, et nulle part ailleurs : js/progression.js n'a que des règles.
//
// Source : « Classement, ligues, coffres et niveaux des troupes » (7 octobre
// 2026). Les valeurs notées (H) y sont des hypothèses de départ, à régler ;
// celles notées (choix) ne figurent pas dans ce document : c'est la valeur la
// plus simple, à confirmer.
//
// Conventions :
//   - les probabilités sont en POUR-MILLE ENTIERS : chaque table somme à 1000
//     exactement, sans erreur d'arrondi (voir verifierProbabilites) ;
//   - les multiplicateurs de statistiques aussi (1125 = ×1,125) ;
//   - les durées en secondes, les prix en centimes d'euro ;
//   - les identifiants de troupes sont ceux de UNIT_TYPES (js/config.js) ;
//   - un tableau « par niveau » a une case par niveau, la première pour le
//     niveau 1 : elle est toujours neutre (×1000, +0, rien à poser).
// ---------------------------------------------------------------------------

import { EN_MAGASIN } from './edition.js';
import { LANGUE, txt } from './langue.js';

// Règle générale (H) : +5 % par niveau, soit +20 % au niveau 5 — arrondi à
// l'entier pour les points de vie et les dégâts (`entiers`) : le joueur ne lit
// que des chiffres ronds, et c'est le chiffre rond qui joue.
const PLUS_5_POUR_CENT = [1000, 1050, 1100, 1150, 1200];
// L'ouvrier : sa récolte monte aux niveaux 2 et 3, puis s'arrête — au-delà,
// l'économie emballe toute la partie.
/** Une récolte donnée par minute, telle que le joueur la lit, en unités par seconde (celles de js/config.js). */
const PAR_MINUTE = (parMinute) => parMinute.map((v) => v / 60);
/** Points de vie et dégâts : ce qui monte pour la plupart des troupes. */
const PV_ET_DEGATS = { fois: { hp: PLUS_5_POUR_CENT, attack: PLUS_5_POUR_CENT } };

/** Gèle l'objet et tout ce qu'il contient : un réglage ne change pas en cours de route. */
function figer(objet) {
  for (const valeur of Object.values(objet)) {
    if (valeur && typeof valeur === 'object' && !Object.isFrozen(valeur)) figer(valeur);
  }
  return Object.freeze(objet);
}

/**
 * Les textes de la table que le joueur lit : les noms des ligues, des
 * catégories et des raretés, des coffres et de leurs tirages, des lots de
 * Couronnes. Appelle `visite(objet, champ)` pour chacun. Les identifiants
 * (`id`, `produit`, les clés des coffres et des catégories) n'en sont pas :
 * les règles en dépendent, ils ne se traduisent jamais.
 */
export function textesATraduire(visite, table = PROGRESSION) {
  for (const ligue of table.ligues) visite(ligue, 'nom');
  for (const categorie of Object.keys(table.nomsDesCategories)) visite(table.nomsDesCategories, categorie);
  for (const coffre of Object.values(table.coffres)) {
    visite(coffre, 'nom');
    for (const groupe of coffre.tirages) visite(groupe, 'nom');
  }
  for (const lot of table.boutique.lots) visite(lot, 'nom');
  for (const rarete of Object.keys(table.collections.raretes)) visite(table.collections.raretes, rarete);
  for (const liste of [table.objectifs.faciles, table.objectifs.moyens, table.objectifs.semaine]) for (const objectif of liste) visite(objectif, 'nom');
}

/** La table dans la langue du joueur. En français, telle qu'elle est écrite ; ailleurs, ses textes traduits — AVANT d'être figée. */
function traduire(table) {
  if (LANGUE !== 'fr') textesATraduire((objet, champ) => { objet[champ] = txt(objet[champ]); }, table);
  return table;
}

export const PROGRESSION = figer(traduire({
  // --- Le profil -------------------------------------------------------------
  //  version  : format du profil, voir migrerProfil
  //  journal  : nombre d'opérations gardées (parties, coffres ouverts, améliorations…) (choix)
  //  saisons  : nombre de saisons passées gardées, pour l'écran du profil (choix)
  //  comptees : nombre d'identifiants de parties gardés, pour ne pas en compter une deux fois (choix)
  profil: { version: 1, journal: 30, saisons: 24, comptees: 40 },

  // --- Classement --------------------------------------------------------------
  // Le gain ne dépend pas de l'écart avec l'adversaire. Une victoire sur trois
  // suffit à ne pas descendre : 30 × 1/3 = 15 × 2/3.
  //  depart   : on commence au seuil de la première ligue
  //  plancher : une défaite ne fait jamais passer sous ce score
  elo: { depart: 0, victoire: 30, defaite: -15, egalite: 0, plancher: 0 },

  // --- Les débuts ----------------------------------------------------------------
  //  La première heure doit être courte (état des lieux du 12/10/2026) : tant que le
  //  joueur n'a pas choisi lui-même un format, l'accueil lui propose `format` pour ses
  //  `parties` premières parties classées, puis `ensuite`. Rien n'est verrouillé : c'est
  //  le réglage de départ, pas une règle. Trois victoires en Escarmouche font 90 Elo :
  //  la ligue Pierre en un quart d'heure de jeu.
  //  recrue : ce que donne la fin de la partie guidée, une seule fois par joueur (un
  //  coffre et des Éclats, pour voir un coffre s'ouvrir avant la première vraie partie).
  debut: { parties: 3, format: 'escarmouche', ensuite: 'express', recrue: { coffre: 'argent', eclats: 20 } },

  // --- Les objectifs -------------------------------------------------------------
  //  Une raison de revenir demain (état des lieux du 12/10/2026) : deux objectifs par jour — un
  //  facile, un moins — et un par semaine, tous faisables dans une partie classée ordinaire, même
  //  en Escarmouche. Ceux du jour sont tirés de la date : les mêmes pour tous, sans serveur.
  //  Ils se paient en POINTS DE SAISON, jamais en Éclats : il faut `boutique.change` Éclats pour
  //  une Couronne, chaque Éclat donné en plus rapproche le Passe gratuit. Rien ne se perd : un
  //  jour manqué ne coûte rien, et aucune série ne se casse.
  //   points  : ce que rapporte un objectif du jour, et celui de la semaine
  //   genre   : ce qu'il faut (js/progression.js, objectifAtteint) — `seuil` et `civ` le précisent
  objectifs: {
    points: { jour: 40, semaine: 100 },
    faciles: [
      { id: 'jouer', genre: 'jouer', nom: 'Jouer une partie classée' },
      { id: 'former12', genre: 'former', seuil: 12, nom: 'Former 12 unités dans une partie' },
      { id: 'abattre8', genre: 'abattre', seuil: 8, nom: 'Abattre 8 ennemis dans une partie' },
      { id: 'batir2', genre: 'batir', seuil: 2, nom: 'Bâtir 2 bâtiments dans une partie' },
    ],
    moyens: [
      { id: 'gagner', genre: 'gagner', nom: 'Gagner une partie classée' },
      { id: 'gagnerAtlante', genre: 'gagner', civ: 'atlante', nom: 'Gagner avec les Atlantes' },
      { id: 'abattre15', genre: 'abattre', seuil: 15, nom: 'Abattre 15 ennemis dans une partie' },
      { id: 'pertes6', genre: 'pertes', seuil: 6, nom: 'Gagner en perdant moins de 6 unités' },
      { id: 'gagnerSolarien', genre: 'gagner', civ: 'solarien', nom: 'Gagner avec les Solariens' },
      { id: 'gagnerOrque', genre: 'gagner', civ: 'orque', nom: 'Gagner avec les Gorvaks' },
      { id: 'gagnerMage', genre: 'gagner', civ: 'mage', nom: 'Gagner avec les Astréens' },
      { id: 'gagnerBoreen', genre: 'gagner', civ: 'boreen', nom: 'Gagner avec les Boréens' },
      { id: 'gagnerMort', genre: 'gagner', civ: 'mort', nom: 'Gagner avec les Sans-Repos' },
      { id: 'gagnerSamourai', genre: 'gagner', civ: 'samourai', nom: 'Gagner avec les Kazéens' },
      { id: 'gagnerOcelan', genre: 'gagner', civ: 'ocelan', nom: 'Gagner avec les Océlans' },
      { id: 'former20', genre: 'former', seuil: 20, nom: 'Former 20 unités dans une partie' },
      { id: 'batir4', genre: 'batir', seuil: 4, nom: 'Bâtir 4 bâtiments dans une partie' },
    ],
    semaine: [
      { id: 'victoires5', genre: 'victoires', seuil: 5, nom: 'Gagner 5 parties classées' },
      { id: 'jours4', genre: 'jours', seuil: 4, nom: 'Jouer 4 jours différents' },
      { id: 'peuples2', genre: 'peuples', seuil: 2, nom: 'Gagner avec 2 peuples différents' },
    ],
  },

  // --- Le bon retour ---------------------------------------------------------------
  //  Après `apres` jours sans jouer, la première partie classée donne un coffre de plus : on
  //  revient sans rien avoir perdu, et avec un cadeau. Un seul par retour, jamais récurrent.
  retour: { apres: 4, coffre: 'argent' },

  // --- Les défis et les scénarios (js/scenarios.js) -------------------------------
  //  Un scénario a trois buts à étoile. Chaque étoile se paie une fois, en points de
  //  saison : la première fois qu'on la gagne pour un scénario qui porte un nom, une
  //  fois par jour pour le défi du jour. Jamais d'Éclats : les coffres en donnent déjà
  //  assez, et dix Éclats font une Couronne (état des lieux du 12/10/2026).
  //   points.etoile : ce que rapporte une étoile
  defis: { points: { etoile: 20 } },

  // --- La campagne (js/scenarios.js, CHAPITRES) ------------------------------------
  //  Ses chapitres, dans l'ordre, et les missions de chacun, dans l'ordre : une mission
  //  s'ouvre quand la précédente est gagnée (sa première étoile) ; la première d'un
  //  chapitre, quand le chapitre d'avant est fini — ou tout de suite s'il est `libre` :
  //  les huit campagnes d'histoire (js/histoire.js), une par peuple. Ses étoiles se paient comme celles
  //  des autres scénarios (defis.points). `pieces` : ce que le chapitre donne en plus,
  //  une fois, de l'apparence — `fini` : ses missions toutes gagnées ; `etoiles` : toutes
  //  leurs étoiles. Rien de la campagne ne se vend.
  campagne: {
    chapitres: [
      { id: 'rive', missions: ['riveGreniers', 'riveCamp', 'riveGardien'], pieces: { fini: 'campagne.grade', etoiles: 'campagne.epithete' } },
      { id: 'atlante', libre: true, missions: ['atlPhare', 'atlMarais', 'atlHydre'], pieces: { fini: 'campagne.atlante-grade', etoiles: 'campagne.atlante-epithete' } },
      { id: 'solarien', libre: true, missions: ['solTombeaux', 'solCaravane', 'solSphinx'], pieces: { fini: 'campagne.solarien-grade', etoiles: 'campagne.solarien-epithete' } },
      { id: 'orque', libre: true, missions: ['gorCasserole', 'gorPillage', 'gorTroll'], pieces: { fini: 'campagne.orque-grade', etoiles: 'campagne.orque-epithete' } },
      { id: 'boreen', libre: true, missions: ['borBois', 'borGeant', 'borTraversee'], pieces: { fini: 'campagne.boreen-grade', etoiles: 'campagne.boreen-epithete' } },
      { id: 'samourai', libre: true, missions: ['kazVoiles', 'kazNinja', 'kazDuel'], pieces: { fini: 'campagne.samourai-grade', etoiles: 'campagne.samourai-epithete' } },
      { id: 'ocelan', libre: true, missions: ['oceEtoiles', 'oceJungle', 'oceSerpent'], pieces: { fini: 'campagne.ocelan-grade', etoiles: 'campagne.ocelan-epithete' } },
      { id: 'mort', libre: true, missions: ['morReveil', 'morPont', 'morTour'], pieces: { fini: 'campagne.mort-grade', etoiles: 'campagne.mort-epithete' } },
      { id: 'mage', libre: true, missions: ['astEleve', 'astTour', 'astEtoile'], pieces: { fini: 'campagne.mage-grade', etoiles: 'campagne.mage-epithete' } },
    ],
  },

  // --- Recherche d'adversaire --------------------------------------------------
  //  fenetre  : écart d'Elo accepté au départ (H)
  //  pas      : ce dont elle s'élargit toutes les `periode` secondes
  //  fenetreMax : écart qu'elle ne dépasse jamais (H)
  //  ordinateurApres : sans adversaire au bout de ce délai, on propose l'ordinateur (H)
  //  ordinateurClasseJusqua : contre l'ordinateur, la partie compte pour l'Elo
  //    jusqu'à cette ligue ; au-delà, elle ne rapporte que des coffres. Tant
  //    que le jeu entre joueurs n'existe pas, mettre 10 pour que le classement
  //    se joue en entier contre l'ordinateur.
  recherche: { fenetre: 60, pas: 30, periode: 5, fenetreMax: 400, ordinateurApres: 60, ordinateurClasseJusqua: 4 },

  // --- Abandons et déconnexions ------------------------------------------------
  //  precoceAvant : avant cette durée, l'abandon ne rapporte rien à celui qui
  //    reste — sinon deux complices qui s'abandonnent à tour de rôle
  //    fabriqueraient des points (H)
  //  pauseDeconnexion  : pause accordée à chaque coupure
  //  pauseMaxParJoueur : au plus, par joueur et par partie ; au-delà, c'est un abandon
  //  precocesParJour   : à ce nombre d'abandons précoces dans la journée…
  //  fermetureRecherche: … la recherche d'adversaire se ferme pour cette durée
  abandon: { precoceAvant: 120, pauseDeconnexion: 30, pauseMaxParJoueur: 60, precocesParJour: 3, fermetureRecherche: 600 },

  // --- Saisons -----------------------------------------------------------------
  // Une saison dure un mois de calendrier (voir `saisons`, plus bas : la route
  // et le Passe). À sa fin, on ne garde que la part `garde` de ce qui dépasse
  // `pivot` (2 350 repart à 1 550) ; le reste est arrondi à l'entier inférieur
  // (choix). Sous le pivot, rien ne bouge. La fin de saison peut faire
  // redescendre de ligue, jamais sous `jamaisSousLaLigue`.
  saison: { pivot: 750, garde: 0.5, jamaisSousLaLigue: 5 },

  // --- Ligues ------------------------------------------------------------------
  //  seuil    : Elo d'entrée — la promotion est immédiate dès qu'il est atteint
  //  plafond  : niveau maximal des troupes en partie classée
  //  troupe   : troupe offerte à l'entrée (voir aussi troupes[…].gratuite)
  //  promotion: récompense donnée une seule fois, à la première entrée — un
  //             coffre et des `cadeaux`, chacun une pièce de la collection
  //             « Les Ligues » (`piece`, voir js/collections-config.js)
  //  finDeSaison : récompense de celui qui finit la saison dans cette ligue —
  //             ses cadeaux sont des pièces de la collection de la saison
  //             (`saison` : « etendard », « champion »)
  // Les seuils sont tous des hypothèses : rapprochés au début (ligue 2 en trois
  // victoires), écartés ensuite.
  ligues: [
    { numero: 1, nom: 'Bois', seuil: 0, plafond: 1, troupe: null, promotion: null, finDeSaison: null },
    { numero: 2, nom: 'Pierre', seuil: 90, plafond: 1, troupe: 'triton',
      promotion: { coffre: 'or', cadeaux: [{ piece: 'ligues.recrue' }] }, finDeSaison: null },
    { numero: 3, nom: 'Bronze', seuil: 240, plafond: 2, troupe: 'horseArcher',
      promotion: { coffre: 'or', cadeaux: [{ piece: 'ligues.bronze' }] }, finDeSaison: null },
    { numero: 4, nom: 'Fer', seuil: 450, plafond: 2, troupe: 'catapult',
      promotion: { coffre: 'or', cadeaux: [{ piece: 'ligues.fer' }] }, finDeSaison: null },
    { numero: 5, nom: 'Argent', seuil: 750, plafond: 3, troupe: 'hydra',
      promotion: { coffre: 'legendaire', cadeaux: [{ piece: 'ligues.capitaine' }] },
      finDeSaison: { coffre: 'or', cadeaux: [] } },
    { numero: 6, nom: 'Or', seuil: 1150, plafond: 3, troupe: 'pavoisier',
      promotion: { coffre: 'or', cadeaux: [{ piece: 'ligues.or' }] },
      finDeSaison: { coffre: 'or', cadeaux: [] } },
    { numero: 7, nom: 'Cristal', seuil: 1650, plafond: 4, troupe: 'frondeur',
      promotion: { coffre: 'or', cadeaux: [{ piece: 'ligues.stratege' }] },
      finDeSaison: { coffre: 'legendaire', cadeaux: [] } },
    { numero: 8, nom: 'Orichalque', seuil: 2300, plafond: 4, troupe: 'sapeur',
      promotion: { coffre: 'legendaire', cadeaux: [{ piece: 'ligues.orichalque' }] },
      finDeSaison: { coffre: 'legendaire', cadeaux: [] } },
    { numero: 9, nom: 'Soleil', seuil: 3100, plafond: 5, troupe: null,
      promotion: { coffre: 'or', cadeaux: [{ piece: 'ligues.empereur' }] },
      finDeSaison: { coffre: 'legendaire', cadeaux: [{ saison: 'etendard' }] } },
    // « Le tout et un titre de saison » : lu comme la récompense de la ligue 9
    // plus le titre, sans coffre d'or en supplément (choix).
    { numero: 10, nom: 'Légendes', seuil: 4000, plafond: 5, troupe: null,
      promotion: { coffre: 'legendaire', cadeaux: [{ piece: 'ligues.legende' }, { piece: 'ligues.legendes' }] },
      finDeSaison: { coffre: 'legendaire', cadeaux: [{ saison: 'etendard' }, { saison: 'champion' }] } },
  ],

  // Les ligues 1 à 4 sont des planchers. À partir de `aPartirDe`, on redescend
  // seulement quand l'Elo passe SOUS seuil − marge : quatre défaites de marge (H).
  retrogradation: { aPartirDe: 5, marge: 60 },

  // --- Coffres -----------------------------------------------------------------
  // Un coffre contient un nombre fixe de tirages. Chaque tirage choisit une
  // catégorie selon sa `table` (pour-mille), puis une troupe de cette catégorie,
  // et donne le nombre FIXE de fragments de `fragments`. Les tirages
  // « garantis » s'ajoutent aux ordinaires. Trois coffres
  // s'ouvrent aussi avec des Couronnes : leurs prix sont dans boutique.coffres.
  //
  // `categories` va de la plus basse à la plus haute : un tirage sans troupe
  // disponible passe à la catégorie du dessous, quantité comprise ; sous la
  // plus basse, ses fragments deviennent des éclats (choix : un pour un).
  categories: ['commune', 'rare', 'epique'],
  nomsDesCategories: { commune: 'Commune', rare: 'Rare', epique: 'Épique' },
  eclatsParFragment: 1,
  coffres: {
    bois: {
      nom: 'Coffre de bois',
      fragments: { commune: 4, rare: 1, epique: 1 },
      tirages: [
        { genre: 'ordinaire', nom: 'Tirages ordinaires', nombre: 2, table: { commune: 850, rare: 140, epique: 10 } },
      ],
    },
    argent: {
      nom: 'Coffre d’argent',
      fragments: { commune: 5, rare: 2, epique: 1 },
      tirages: [
        { genre: 'ordinaire', nom: 'Tirages ordinaires', nombre: 3, table: { commune: 750, rare: 200, epique: 50 } },
      ],
    },
    or: {
      nom: 'Coffre d’or',
      fragments: { commune: 7, rare: 3, epique: 1 },
      tirages: [
        { genre: 'ordinaire', nom: 'Tirages ordinaires', nombre: 4, table: { commune: 600, rare: 300, epique: 100 } },
        { genre: 'garanti', nom: 'Tirage « rare ou mieux »', nombre: 1, table: { rare: 700, epique: 300 } },
      ],
    },
    legendaire: {
      nom: 'Coffre légendaire',
      fragments: { commune: 10, rare: 5, epique: 2 },
      tirages: [
        { genre: 'ordinaire', nom: 'Tirages ordinaires', nombre: 6, table: { commune: 400, rare: 400, epique: 200 } },
        { genre: 'garanti', nom: 'Tirages épiques', nombre: 2, table: { epique: 1000 } },
      ],
    },
  },

  // --- D'où viennent les coffres -----------------------------------------------
  // Les coffres de promotion et de fin de saison sont dans la table des ligues.
  //  partie : CHAQUE partie classée donne un coffre, gagnée ou perdue. Son rang
  //    se tire au sort dans la table de l'issue, en pour-cent (total 100) : la
  //    victoire a de meilleures chances d'un rang élevé. Une défaite d'avant
  //    abandon.precoceAvant — abandon ou non — n'en donne pas : sinon il
  //    suffirait d'abandonner à la chaîne pour remplir sa réserve.
  //    Les taux de la victoire et de la défaite sont ceux que l'auteur a
  //    donnés ; l'égalité est entre les deux. Ce qui règle la vitesse de la
  //    progression, c'est le CONTENU des coffres ci-dessus, allégé d'autant
  //    (un coffre par partie au lieu d'un toutes les deux ou trois) : à six
  //    victoires sur dix, une partie rapporte en moyenne 11,7 fragments
  //    communs, 2,6 rares et 0,6 épique (contre 11,5 – 2,0 – 0,3 avec
  //    l'ancienne règle : un coffre de bois par victoire, d'argent aux dix
  //    points de bataille) — soit, par ces seuls coffres, environ 270 parties
  //    pour monter toutes les communes, 390 pour les rares, 900 pour les
  //    épiques ; les coffres de la semaine et des ligues raccourcissent cela.
  //  or     : en plus, un par semaine où l'on a joué `joursJoues` jours (H). La
  //    semaine court du lundi au dimanche (choix) : `decalage` est ce qu'il faut
  //    ajouter au nombre de jours depuis le 1er janvier 1970, un jeudi, pour
  //    qu'elle commence un lundi.
  sources: {
    partie: {
      victoire: { bois: 20, argent: 35, or: 35, legendaire: 10 },
      egalite: { bois: 45, argent: 30, or: 20, legendaire: 5 },
      defaite: { bois: 65, argent: 25, or: 10, legendaire: 0 },
    },
    // Un format plus court a sa table, un cran en dessous : une Escarmouche dure
    // deux fois moins qu'une partie Express, et un coffre aussi bon pour deux
    // fois moins de temps en ferait le seul format joué. (Proposé à l'auteur et
    // accepté le 08/10/2026.)
    parFormat: {
      escarmouche: {
        victoire: { bois: 35, argent: 40, or: 20, legendaire: 5 },
        egalite: { bois: 55, argent: 30, or: 15, legendaire: 0 },
        defaite: { bois: 75, argent: 20, or: 5, legendaire: 0 },
      },
    },
    or: { joursJoues: 3, joursParSemaine: 7, decalage: 3 },
  },

  // --- L'ordinateur de chaque ligue ----------------------------------------------
  // Tant que le jeu entre joueurs n'existe pas, la partie classée se joue
  // contre l'ordinateur, et sa force suit la ligue du joueur (H) — une ligne
  // par ligue, dans l'ordre :
  //  difficulte : celle de DIFFICULTIES (js/config.js) — sa façon d'attaquer
  //  recolte    : sa vitesse de récolte, à la place de celle de la difficulté
  //  niveau     : le niveau de toutes ses troupes — le plafond de la ligue
  // Il ne forme que les troupes avancées que la ligue du joueur offre.
  echelle: [
    { difficulte: 'easy', recolte: 0.8, niveau: 1 },
    { difficulte: 'easy', recolte: 0.9, niveau: 1 },
    { difficulte: 'normal', recolte: 1, niveau: 2 },
    { difficulte: 'normal', recolte: 1.1, niveau: 2 },
    { difficulte: 'hard', recolte: 1.25, niveau: 3 },
    { difficulte: 'hard', recolte: 1.35, niveau: 3 },
    { difficulte: 'hard', recolte: 1.45, niveau: 4 },
    { difficulte: 'hard', recolte: 1.55, niveau: 4 },
    { difficulte: 'hard', recolte: 1.7, niveau: 5 },
    { difficulte: 'hard', recolte: 1.85, niveau: 5 },
  ],

  // --- Fragments et niveaux ----------------------------------------------------
  // Débloquer n'est pas améliorer : les fragments ne servent qu'à monter le
  // niveau d'une troupe déjà débloquée. `couts[catégorie][n − 1]` est le prix
  // du passage du niveau n au niveau n + 1 (totaux : 630, 206, 81).
  niveauMax: 5,
  couts: {
    commune: [20, 60, 150, 400],
    rare: [6, 20, 50, 130],
    epique: [3, 8, 20, 50],
  },

  // En partie classée, l'ouvrier joue toujours au plafond de la ligue, et il y
  // monte d'office à chaque promotion qui le relève : l'économie n'est jamais
  // inégale.
  ouvrier: 'villager',
  // Statistiques arrondies à l'entier le plus proche une fois améliorées
  // (choix) : les points de vie restent des entiers, comme partout dans le jeu.
  entiers: ['hp', 'attack'],
  // Partie amicale : le niveau de tous quand les deux joueurs choisissent
  // « niveaux égaux », et ce qui vaut quand rien n'est choisi (choix).
  amical: { niveauEgal: 1, egauxParDefaut: true },

  // --- Troupes -----------------------------------------------------------------
  //  categorie : rareté, pour les coffres et le coût en fragments
  //  gratuite  : une troupe avancée s'obtient en atteignant `ligue` OU après
  //              `parties` parties jouées ; sans ce champ, c'est une troupe de
  //              base, débloquée d'office
  //  prix      : ou tout de suite, à la boutique, en Couronnes (voir boutique).
  //              Achetée ou gagnée, c'est la même troupe : mêmes statistiques,
  //              mêmes plafonds.
  //  ameliorations : ce qui monte avec le niveau, par statistique de la
  //              définition (js/config.js) et par niveau —
  //                fois : multiplie, en pour-mille de la valeur d'origine ;
  //                plus : ajoute ;
  //                vaut : remplace la valeur (null : celle d'origine) — pour une
  //                       statistique qui doit rester un chiffre rond à chaque niveau ;
  //                pose : écrit un champ qui n'existe pas au niveau 1.
  //              Ni la portée, ni la cadence, ni le coût, ni le temps de
  //              formation ne changent jamais.
  //  enPlus    : l'ordinateur ne forme pas cette troupe de lui-même ; la
  //              partie la lui donne, quand la ligue du joueur l'offre ou que
  //              le joueur l'a débloquée (World, option `troupesEnPlus`, voir
  //              reglagesDePartie). Les quatre premières troupes avancées,
  //              elles, sont dans son ordinaire : on les lui interdit.
  //  aVenir    : la troupe n'existe pas encore dans le jeu — jamais tirée,
  //              jamais débloquée, jamais vendue tant que ce drapeau est là.
  //              Aucune ne le porte aujourd'hui.
  troupes: {
    // Communes (base)
    villager: {
      categorie: 'commune',
      ameliorations: {
        // Ce que le joueur lit est un chiffre rond : la récolte se compte par minute, en
        // entiers (bois 33, 37, 41 ; vivres et or 30, 34, 37), et c'est cette valeur-là
        // qui joue. Le plafond reste sous les +25 % validés (+24 % et +23 %).
        vaut: { 'gather.wood': PAR_MINUTE([33, 37, 41, 41, 41]), 'gather.food': PAR_MINUTE([30, 34, 37, 37, 37]), 'gather.gold': PAR_MINUTE([30, 34, 37, 37, 37]) },
        // Les niveaux 4 et 5 donnent autre chose que de la récolte (H).
        plus: { carry: [0, 0, 0, 2, 2] },
        pose: { construction: [null, null, null, null, 1.1] },
      },
    },
    militia: { categorie: 'commune', ameliorations: PV_ET_DEGATS },
    spearman: {
      categorie: 'commune',
      ameliorations: { fois: { hp: PLUS_5_POUR_CENT }, plus: { 'bonus.cavalry': [0, 1, 2, 3, 4] } },
    },
    // La portée de l'archer ne bouge jamais.
    archer: { categorie: 'commune', ameliorations: PV_ET_DEGATS },
    // (Sa vitesse ne monte plus : +2 % par niveau ne donnait que des chiffres à virgule. Il voit plus loin.)
    scout: { categorie: 'commune', ameliorations: { fois: { hp: PLUS_5_POUR_CENT }, plus: { los: [0, 1, 1, 2, 2] } } },

    // Rares (base)
    knight: { categorie: 'rare', ameliorations: PV_ET_DEGATS },
    champion: { categorie: 'rare', ameliorations: PV_ET_DEGATS },
    crossbowman: { categorie: 'rare', ameliorations: PV_ET_DEGATS },
    priest: {
      categorie: 'rare',
      ameliorations: { fois: { hp: PLUS_5_POUR_CENT }, plus: { heal: [0, 1, 1, 2, 2] } },
    },
    ram: {
      categorie: 'rare',
      ameliorations: { fois: { hp: PLUS_5_POUR_CENT }, plus: { 'bonus.building': [0, 2, 4, 6, 8] } },
    },

    // Épiques (avancées)
    triton: { categorie: 'epique', gratuite: { ligue: 2, parties: 10 }, prix: 100, ameliorations: PV_ET_DEGATS },
    horseArcher: { categorie: 'epique', gratuite: { ligue: 3, parties: 25 }, prix: 200, ameliorations: PV_ET_DEGATS },
    catapult: { categorie: 'epique', gratuite: { ligue: 4, parties: 50 }, prix: 200, ameliorations: PV_ET_DEGATS },
    hydra: { categorie: 'epique', gratuite: { ligue: 5, parties: 80 }, prix: 300, ameliorations: PV_ET_DEGATS },

    // Les trois des ligues 6 à 8. Leurs statistiques sont dans js/config.js,
    // comme celles des autres (Pavoisier : le mur contre les flèches ;
    // Frondeur : le tireur qui chasse les tireurs ; Sapeur : bâtiments et
    // engins). Sans indication, elles suivent la règle générale : points de
    // vie et dégâts (choix).
    pavoisier: { categorie: 'epique', gratuite: { ligue: 6, parties: 130 }, prix: 300, ameliorations: PV_ET_DEGATS, enPlus: true },
    frondeur: { categorie: 'epique', gratuite: { ligue: 7, parties: 180 }, prix: 300, ameliorations: PV_ET_DEGATS, enPlus: true },
    sapeur: { categorie: 'epique', gratuite: { ligue: 8, parties: 250 }, prix: 300, ameliorations: PV_ET_DEGATS, enPlus: true },
  },

  // --- Boutique ----------------------------------------------------------------
  // La monnaie payante : les Couronnes. On les achète en argent réel (les
  // lots), on les dépense à la boutique. Repère : 100 Couronnes pour 1 €.
  // (La monnaie gratuite, les Éclats, est avec les collections, plus bas.)
  // Tout ce qui se vend ici a deux prix, un dans chaque monnaie : voir `change`.
  //
  // Ce qui s'y vend a toujours un contenu connu d'avance : une troupe avancée
  // tout de suite (sinon gratuite par la ligue — c'est du temps gagné) et, plus
  // tard, de l'apparence. Jamais un coffre, jamais un fragment, jamais un
  // niveau : rien d'aléatoire, et pas de puissance — le classement doit garder
  // son sens.
  //
  //  argentReel : les achats en argent réel, ouverts depuis le 28/12/2026 :
  //               dans l'application, par l'App Store ; dans la page web, une
  //               simulation qui n'encaisse rien. À false, les lots et l'offre
  //               de bienvenue ne se vendent plus nulle part.
  //  essai      : d'ici là, un porte-monnaie d'essai — un bouton ajoute ces
  //               Couronnes, pour essayer la boutique. À retirer (null) le jour
  //               où l'argent réel arrive.
  //  parLigue   : Couronnes offertes à chaque ligue atteinte pour la première fois.
  //  lots       : prix en centimes d'euro → Couronnes ; `bonus` est ce que le lot
  //               donne de plus que le premier, en pour-cent, dit à l'écran.
  //  toutesLesTroupes : le lot de ce qui reste à débloquer, à `part` pour-cent
  //               de la somme, arrondi à `arrondi` ; proposé s'il en reste au
  //               moins `minimum`.
  //  offres     : à contenu fixe, et leur fin est une vraie date —
  //    bienvenue : une seule fois, `heures` après la première partie comptée ;
  //    ligue     : à chaque ligue atteinte pour la première fois, la troupe de
  //                la ligue suivante à `part` pour-cent de son prix.
  boutique: {
    // L'INTERRUPTEUR DES VENTES : à true, l'application des magasins vend les lots et l'offre de bienvenue
    // en argent réel (js/achats.js). Les produits doivent alors exister, sous les mêmes identifiants
    // (`produit`, ci-dessous), dans App Store Connect (outils/ios/fiche-appstore.mjs les crée) et dans la
    // Play Console. Leurs prix d'ici sont ceux de la zone euro ; Apple fixe les autres pays d'après eux.
    argentReel: true,
    // LE CHANGE : tout ce qui se vend à la boutique a deux prix — le sien, dans sa monnaie, et l'autre au
    // change. Il faut `change` Éclats pour faire 1 Couronne ; un prix en Éclats ramené en Couronnes
    // s'arrondit à la Couronne du dessus. Les Couronnes s'achètent, les Éclats se gagnent en jouant :
    // payer en Éclats demande donc plus de pièces. (Les lots de Couronnes et l'offre de bienvenue, eux,
    // ne se paient qu'en argent réel.)
    change: 10,
    // (Combien de transactions déjà livrées le profil retient, pour ne jamais en livrer une deux fois.)
    // Bien plus qu'un joueur n'en fera : « Restaurer mes achats » relit tout l'historique du compte.
    transactions: 2000,
    // (Jamais dans l'application des magasins : une version soumise n'a pas de bouton d'essai. Voir js/edition.js.)
    essai: EN_MAGASIN ? null : { couronnes: 500 },
    parLigue: 50,
    // LES COFFRES SURPRISE : ouverts avec des Couronnes, au prix d'ici, autant qu'on veut. Mêmes tables que les coffres
    // gagnés, mais tirés parmi TOUTES les troupes du jeu : une troupe pas encore à soi qui en sort est débloquée
    // (js/progression.js, acheterCoffre). Demandé ainsi par l'auteur le 30/12/2026. Les prix suivent ce qu'ils valent :
    // sans aucune troupe avancée, un coffre d'or en donne 0,7 et un légendaire 3,2 en moyenne, à 243 Couronnes l'une.
    // Un contenu payé et tiré au sort est un « coffre à butin » pour les magasins : ses chances s'affichent AVANT
    // l'achat (règle 3.1.1 d'Apple), et l'âge déclaré en tient compte (magasin/fiche/reponses.md).
    coffres: { argent: 40, or: 150, legendaire: 500 },
    // Les pays où ils ne se vendent pas, d'après le compte du magasin d'applications (son code en trois lettres sur
    // iPhone, en deux sur Android). Belgique : la Commission des jeux de hasard tient depuis 2018 un coffre payant
    // tiré au sort pour un jeu de hasard. Les coffres gagnés en jouant y restent (js/achats.js, coffresSurprisePermis).
    coffresInterdits: ['BEL', 'BE'],
    lots: [
      { id: 'poignee', produit: 'couronnes.poignee', nom: 'Poignée', prixCentimes: 99, couronnes: 100, bonus: 0 },
      { id: 'bourse', produit: 'couronnes.bourse', nom: 'Bourse', prixCentimes: 499, couronnes: 550, bonus: 10 },
      { id: 'coffret', produit: 'couronnes.coffret', nom: 'Coffret', prixCentimes: 999, couronnes: 1200, bonus: 20 },
      { id: 'tresor', produit: 'couronnes.tresor', nom: 'Trésor', prixCentimes: 1999, couronnes: 2600, bonus: 30 },
      { id: 'butin', produit: 'couronnes.butin', nom: 'Butin royal', prixCentimes: 4999, couronnes: 7000, bonus: 40 },
    ],
    toutesLesTroupes: { part: 70, arrondi: 50, minimum: 2 },
    offres: {
      // (`pieces` : ce que seule cette offre donne — js/collections-config.js, collection « pionnier ».
      // Ses 300 Couronnes restent sous le prix du Passe : l'offre ne l'offre pas.)
      bienvenue: { produit: 'offre.bienvenue', prixCentimes: 299, troupes: ['triton', 'horseArcher'], couronnes: 300, pieces: ['pionnier.cadre', 'pionnier.grade'], heures: 72 },
      ligue: { part: 50, heures: 48 },
    },
  },

  // --- Collections -------------------------------------------------------------
  // Le jeu a deux monnaies. Les COURONNES s'achètent (boutique, ci-dessus) ;
  // les ÉCLATS se gagnent en jouant, et seulement en jouant : chaque coffre en
  // donne, un emblème en double en devient. Leurs prix d'origine sont ceux
  // de l'apparence (emblèmes, teintures) ; au change (boutique.change), ils
  // paient aussi tout ce qui se dit en Couronnes — il en faut simplement plus.
  //
  // Les pièces elles-mêmes (noms, dessins, couleurs) sont dans
  // js/collections-config.js. Leurs raretés sont les `categories` des troupes.
  //
  //  eclats.parCoffre : ce que chaque coffre donne d'office, selon son rang
  //  eclats.doublon   : ce que devient un emblème déjà possédé
  //  eclats.prix      : un emblème choisi, dans une collection des coffres
  //  eclats.selection : chaque jour, `nombre` emblèmes qui manquent au
  //                     joueur sont proposés à `part` pour-cent de leur prix ;
  //                     un emblème acheté n'est pas remplacé avant le lendemain
  //  tirages   : les emblèmes d'un coffre — `nombre` tirages dans la
  //              `table` (pour-mille, total 1000), puis un emblème de
  //              cette rareté à chances égales parmi ceux des collections
  //              « coffres »
  //  paliers   : dans une collection des coffres, le nombre d'emblèmes qui
  //              donne chacune de ses autres pièces (elle en a neuf)
  //  lots      : les collections vendues entières à la boutique, en Couronnes.
  //              Leur contenu est affiché pièce par pièce avant l'achat.
  //  raretes   : le nom d'une rareté pour un emblème (« commun », là où une
  //              troupe est « commune »)
  //  atelier   : les pièces qui s'achètent une à une, en Éclats, chacune à son
  //              prix — les teintures des troupes (js/teintures.js). De
  //              l'apparence : elles ne changent rien au combat.
  collections: {
    raretes: { commune: 'Commun', rare: 'Rare', epique: 'Épique' },
    atelier: { 'teintures.argent': 300, 'teintures.jade': 600, 'teintures.obsidienne': 600, 'teintures.amethyste': 900 },
    eclats: {
      parCoffre: { bois: 5, argent: 10, or: 20, legendaire: 50 },
      doublon: { commune: 5, rare: 15, epique: 50 },
      prix: { commune: 30, rare: 100, epique: 300 },
      selection: { nombre: 3, part: 50 },
    },
    tirages: {
      bois: { nombre: 1, table: { commune: 900, rare: 100 } },
      argent: { nombre: 1, table: { commune: 750, rare: 220, epique: 30 } },
      or: { nombre: 1, table: { commune: 500, rare: 400, epique: 100 } },
      legendaire: { nombre: 2, table: { rare: 600, epique: 400 } },
    },
    paliers: { grade: 3, banniere: 6, cadre: 9, epithete: 9 },
    lots: { cour: { prix: 300 } },
  },

  // --- Saisons : la route et le Passe ---------------------------------------------
  // Une saison par mois de calendrier, du premier au dernier jour. Chacune a
  // sa collection (`themes`, dans l'ordre ; arrivé au bout, on recommence) et
  // une route de `paliers` paliers à deux voies.
  //
  //  premiere : le mois de la saison 1, « AAAA-MM »
  //  points   : ce que rapporte une partie classée comptée — toute partie,
  //             plus un supplément pour une victoire, plus un autre pour la
  //             première victoire du jour. Trois parties par jour dont deux
  //             gagnées : 140 points ; la route se finit en trois semaines.
  //  passe.prix : en Couronnes. Il ouvre la seconde voie de la saison en cours.
  //  route    : une ligne par palier, `gratuit` et `passe`. Une récompense est
  //             un coffre (son rang), des `couronnes`, des `eclats`, un
  //             emblème de la collection de la saison (`embleme` : son rang
  //             dans la collection, de 0 à 17) ou une autre de ses pièces
  //             (`piece` : « grade », « banniere », « cadre », « epithete »).
  //
  // LA RÈGLE : la voie du Passe ne contient que de l'apparence, des Couronnes
  // et des Éclats (qui n'achètent que de l'apparence). Jamais un coffre,
  // jamais un fragment, jamais un niveau : un Passe payant qui contient des
  // coffres revient à vendre des coffres. Les essais le vérifient.
  //
  // CE QUE LE PASSE A DE PROPRE (état des lieux du 12/10/2026) : sa voie se
  // termine par la TEINTURE de la saison (`piece: 'teinture'`), qui se voit à
  // chaque partie et ne vient de nulle part ailleurs. Elle rend 200 Couronnes
  // (aux paliers 11 et 26), plus 400 : à 400 pour 500 payées, le Passe ne se
  // payait qu'une fois par joueur. Et ses trois emblèmes épiques (15, 16,
  // 17) sont aux paliers 15, 22 et 28 : qui joue une partie par jour en touche
  // un, au lieu de s'arrêter avant le premier.
  saisons: {
    premiere: '2026-10',
    // Douze thèmes, d'octobre à septembre : chaque saison retombe au bon moment de l'année, année après année.
    // Octobre à décembre 2026 n'ont été joués que par la page d'essai ; pour les joueurs de l'App Store, le jeu
    // commence en janvier : le Grand Froid et le Tournoi y repassent donc aussitôt, en janvier et février. De mars
    // à septembre, les trois thèmes tournent en attendant ceux du printemps et de l'été (consignes prêtes dans
    // saisons-2027-themes-et-consignes.md) : un thème neuf prend la place de celui de son mois.
    themes: [
      'citrouilles', 'tournoi', 'froid',   // octobre, novembre, décembre
      'froid', 'tournoi', 'citrouilles',   // janvier, février, mars
      'tournoi', 'froid', 'citrouilles',   // avril, mai, juin
      'tournoi', 'froid', 'tournoi',       // juillet, août, septembre
    ],
    paliers: 30,
    // (200 points par palier depuis le 12/10/2026 : avec les objectifs du jour, un palier par jour de jeu
    // régulier, et la route finie vers la fin du mois à trois parties par jour — au lieu du jour 23, puis
    // plus rien. À revoir avec de vraies mesures.)
    pointsParPalier: 200,
    points: { partie: 20, victoire: 20, premiereVictoireDuJour: 40 },
    // Les premiers jours d'un nouveau joueur, tous ses points de saison comptent `facteur` fois : arrivé
    // en cours de mois, il voit quand même le haut de la route.
    premiersJours: { jours: 7, facteur: 2 },
    passe: { prix: 500 },
    route: [
      { gratuit: { eclats: 20 }, passe: { embleme: 6 } },
      { gratuit: { coffre: 'bois' }, passe: { eclats: 40 } },
      { gratuit: { embleme: 0 }, passe: { eclats: 40 } },
      { gratuit: { eclats: 20 }, passe: { embleme: 7 } },
      { gratuit: { coffre: 'argent' }, passe: { piece: 'banniere' } },
      { gratuit: { couronnes: 50 }, passe: { eclats: 40 } },
      { gratuit: { embleme: 1 }, passe: { embleme: 8 } },
      { gratuit: { eclats: 20 }, passe: { eclats: 40 } },
      { gratuit: { coffre: 'argent' }, passe: { embleme: 9 } },
      { gratuit: { eclats: 20 }, passe: { piece: 'grade' } },
      { gratuit: { eclats: 20 }, passe: { couronnes: 100 } },
      { gratuit: { embleme: 2 }, passe: { embleme: 10 } },
      { gratuit: { eclats: 20 }, passe: { eclats: 40 } },
      { gratuit: { coffre: 'or' }, passe: { embleme: 11 } },
      { gratuit: { couronnes: 50 }, passe: { embleme: 15 } },
      { gratuit: { embleme: 3 }, passe: { piece: 'epithete' } },
      { gratuit: { eclats: 20 }, passe: { embleme: 12 } },
      { gratuit: { coffre: 'argent' }, passe: { eclats: 40 } },
      { gratuit: { eclats: 20 }, passe: { embleme: 13 } },
      { gratuit: { eclats: 20 }, passe: { piece: 'cadre' } },
      { gratuit: { embleme: 4 }, passe: { eclats: 40 } },
      { gratuit: { eclats: 20 }, passe: { embleme: 16 } },
      { gratuit: { coffre: 'or' }, passe: { embleme: 14 } },
      { gratuit: { couronnes: 50 }, passe: { eclats: 40 } },
      { gratuit: { embleme: 5 }, passe: { eclats: 40 } },
      { gratuit: { eclats: 20 }, passe: { couronnes: 100 } },
      { gratuit: { coffre: 'or' }, passe: { eclats: 40 } },
      { gratuit: { eclats: 20 }, passe: { embleme: 17 } },
      { gratuit: { eclats: 20 }, passe: { eclats: 40 } },
      { gratuit: { coffre: 'legendaire' }, passe: { piece: 'teinture' } },
    ],
  },
}));
