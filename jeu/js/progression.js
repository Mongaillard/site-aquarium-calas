// ---------------------------------------------------------------------------
// Moteur de progression : classement, ligues, coffres, fragments et niveaux
// des troupes ; boutique ; collections, blason et saisons.
//
// Rien que des fonctions PURES sur un objet « profil » ordinaire (du JSON) :
// aucun accès au stockage, à l'horloge ni à Math.random. Le hasard (`alea`),
// la date (`jour`, « AAAA-MM-JJ ») et l'heure (`maintenant`, en secondes) sont
// passés en argument. Le même fichier peut donc tourner tel quel sur un
// serveur qui fait foi, et un tirage se rejoue à l'identique avec sa graine.
//
// Aucune fonction ne modifie le profil qu'on lui donne : elle en rend un
// nouveau, avec ses « événements » — tout ce que l'écran devra montrer, dans
// l'ordre où cela s'est produit. Une demande refusée rend `{ erreur }`.
//
// Les valeurs d'équilibrage sont toutes dans js/progression-config.js.
// ---------------------------------------------------------------------------

import { PROGRESSION as R } from './progression-config.js';
import { adversaireNeuf, cranDeLaPartie, cranLu, suivre } from './adversaire.js';
import { COLLECTIONS, PIECES, GENRES, BLASON_DE_DEPART, collection as collectionDuJeu, pieceDe, composerTitre } from './collections-config.js';

export const VERSION_PROFIL = R.profil.version;

// --- Petits outils -------------------------------------------------------------

const GRAND = Number.MAX_SAFE_INTEGER;
const estObjet = (v) => v !== null && typeof v === 'object' && !Array.isArray(v);
const possede = (objet, cle) => Object.prototype.hasOwnProperty.call(objet, cle);
const estNombre = (v) => typeof v === 'number' && Number.isFinite(v);

/** Un entier entre deux bornes ; `defaut` pour tout ce qui n'est pas un nombre fini. */
function entier(v, min, max, defaut) {
  if (!estNombre(v)) return defaut;
  const n = Math.floor(v);
  return n < min ? min : n > max ? max : n;
}

/** Copie d'une donnée ordinaire (nombres, textes, tableaux, objets), sans rien partager avec l'originale. */
function copier(v) {
  if (Array.isArray(v)) return v.map(copier);
  if (!estObjet(v)) return v;
  const copie = {};
  for (const cle of Object.keys(v)) copie[cle] = copier(v[cle]);
  return copie;
}

/**
 * Copie de ce qui survit à un aller-retour JSON, et rien d'autre : pas de
 * fonction, pas de nombre infini, pas d'objet sans fond. Sert à reprendre le
 * journal d'un profil dont on ne sait rien.
 */
function copieSure(v, profondeur = 4) {
  if (v === null || typeof v === 'boolean') return v;
  if (typeof v === 'string') return v.length > 64 ? v.slice(0, 64) : v;
  if (typeof v === 'number') return Number.isFinite(v) ? v : null;
  if (typeof v !== 'object' || profondeur <= 0) return null;
  if (Array.isArray(v)) return v.slice(0, 64).map((x) => copieSure(x, profondeur - 1));
  const copie = {};
  for (const cle of Object.keys(v)) {
    if (v[cle] !== undefined && typeof v[cle] !== 'function') copie[cle] = copieSure(v[cle], profondeur - 1);
  }
  return copie;
}

// --- Ce que les réglages disent, relevé une fois --------------------------------

const NB_LIGUES = R.ligues.length;
/** Les troupes qui existent dans le jeu : celles d'un profil. Une troupe « à venir » n'y figure pas. */
const EXISTANTES = Object.keys(R.troupes).filter((type) => !R.troupes[type].aVenir);
const DE_BASE = EXISTANTES.filter((type) => !R.troupes[type].gratuite);
const AVANCEES = EXISTANTES.filter((type) => R.troupes[type].gratuite);
/** Parmi elles, celles que l'ordinateur ne forme que si la partie les lui donne (voir reglagesDePartie). */
const EN_PLUS = AVANCEES.filter((type) => R.troupes[type].enPlus);
const ORIGINES = ['ligue', 'parties', 'achat', 'coffre'];   // d'une troupe avancée ; une troupe de base est « base »
const ORIGINES_DE_COFFRE = ['victoire', 'defaite', 'egalite', 'promotion', 'semaine', 'saison', 'route', 'bataille', 'recrue', 'retour', 'autre'];
const ISSUES = ['victoire', 'defaite', 'egalite', 'abandon', 'abandonAdverse', 'annulee'];
const COMPTEURS = { victoire: 'victoires', defaite: 'defaites', egalite: 'egalites' };

const existe = (type) => typeof type === 'string' && possede(R.troupes, type) && !R.troupes[type].aVenir;
/** Les identifiants des objectifs du jour (ceux qu'une fiche peut dire « faits »). */
const OBJECTIFS_DU_JOUR = [...R.objectifs.faciles, ...R.objectifs.moyens].map((o) => o.id);
/** Un nom de peuple ou de format, tel que la partie le dit : court, en lettres. */
const nomCourt = (v) => typeof v === 'string' && /^[A-Za-z]{1,24}$/.test(v);
/** Les étoiles d'un scénario se gardent en un nombre, une par bit : trois buts, donc de 0 à 7. */
const TOUTES_LES_ETOILES = 7;
const ligueValide = (ligue) => entier(ligue, 1, NB_LIGUES, 1);

// Les collections (js/collections-config.js), relevées une fois.
const existePiece = (id) => typeof id === 'string' && possede(PIECES, id);
/** Ce que tout profil possède d'office. */
const PIECES_DE_DEPART = COLLECTIONS.filter((c) => c.source === 'depart').flatMap((c) => c.pieces);
/** Les emblèmes que les coffres donnent, par rareté : ceux des collections « coffres ». */
const RESERVE = {};
for (const rarete of R.categories) RESERVE[rarete] = [];
for (const c of COLLECTIONS) {
  if (c.source === 'coffres') for (const id of c.emblemes) RESERVE[PIECES[id].rarete].push(id);
}
const DANS_LES_COFFRES = R.categories.flatMap((rarete) => RESERVE[rarete]);
/** Les deux voies de la route d'une saison. */
const VOIES = ['gratuit', 'passe'];
/** Les pièces du blason dont on peut se passer. */
const FACULTATIVES = ['embleme', 'epithete', 'teinture'];
/** Les pièces vendues une à une, en Éclats, à prix fixe : celles des collections « atelier ». */
const DE_L_ATELIER = COLLECTIONS.filter((c) => c.source === 'atelier').flatMap((c) => c.pieces);

// --- Dates ---------------------------------------------------------------------

const FORME_DU_JOUR = /^(\d{4})-(\d{2})-(\d{2})$/;

/**
 * Le rang d'un jour « AAAA-MM-JJ » : nombre de jours depuis le 1er janvier
 * 1970 (calendrier grégorien, calcul en entiers), ou null si ce n'en est pas un.
 */
function rangDuJour(jour) {
  const m = typeof jour === 'string' ? FORME_DU_JOUR.exec(jour) : null;
  if (!m) return null;
  const mois = Number(m[2]), quantieme = Number(m[3]);
  if (mois < 1 || mois > 12 || quantieme < 1 || quantieme > 31) return null;
  // L'année commence en mars : le jour bissextile tombe à la fin.
  const annee = Number(m[1]) - (mois <= 2 ? 1 : 0);
  const ere = Math.floor(annee / 400);
  const anDeLEre = annee - ere * 400;
  const jourDeLAn = Math.floor((153 * (mois + (mois > 2 ? -3 : 9)) + 2) / 5) + quantieme - 1;
  const jourDeLEre = anDeLEre * 365 + Math.floor(anDeLEre / 4) - Math.floor(anDeLEre / 100) + jourDeLAn;
  return ere * 146097 + jourDeLEre - 719468;
}

/** Le numéro de la semaine d'un jour « AAAA-MM-JJ », ou null s'il n'est pas lisible : celui que porte `profil.semaine.numero`. */
export function semaineDuJour(jour) { return rangDuJour(jour) === null ? null : semaineDe(jour); }

/** Le numéro de la semaine d'un jour valide. */
function semaineDe(jour) {
  const s = R.sources.or;
  return Math.floor((rangDuJour(jour) + s.decalage) / s.joursParSemaine);
}

// --- Profil --------------------------------------------------------------------

/**
 * Le profil d'un joueur qui n'a encore rien fait. Ce n'est que des nombres,
 * des textes, des tableaux et des objets : il se range en JSON tel quel.
 *
 *   elo, ligue      : le score, et la ligue où l'on se trouve — elle ne se
 *                     déduit pas du score seul, puisqu'on ne redescend qu'avec
 *                     une marge (voir appliquerResultat)
 *   plusHauteLigue  : la plus haute atteinte, gardée au profil
 *   promotions      : les ligues dont la récompense a déjà été donnée
 *   parties…        : compteurs bruts ; un abandon compte comme une défaite,
 *                     une partie annulée ne compte pas
 *   abandonsPrecoces: parmi les défaites, celles d'avant abandon.precoceAvant
 *                     (abandon, ou bâtiment principal rasé de sa propre main) :
 *                     elles coûtent leurs points mais ne font avancer ni vers
 *                     une troupe, ni vers un coffre
 *   comptees        : identifiants des dernières parties comptées — la même
 *                     partie, reprise ailleurs, ne se compte pas deux fois
 *   coffres         : ceux qui attendent d'être ouverts, `{ type, origine }`
 *   recrue          : le coffre de recrue (la fin de la partie guidée) a été donné
 *   troupes         : niveau et fragments de chaque troupe du jeu
 *   debloquees      : type → d'où vient la troupe (base, ligue, parties, achat)
 *   eclats          : la monnaie gratuite — donnée par les coffres et par les
 *                     emblèmes en double ; elle n'achète que de l'apparence
 *   couronnes       : la monnaie payante (voir « Boutique », plus bas)
 *   pieces          : les pièces de collection possédées (leurs identifiants)
 *   blason          : celles que l'on porte — `embleme`, `epithete` et
 *                     `teinture` (la matière de ses troupes) peuvent manquer
 *                     (null), `cadre`, `banniere` et `grade` jamais
 *   route           : la route de la saison en cours — ses `points`, le Passe
 *                     (`passe`), les paliers déjà pris sur chaque voie (`pris`)
 *   selection       : les emblèmes du jour déjà achetés à prix réduit — le
 *                     `jour` où on les a pris, et combien (`achats`)
 *   boutique        : ses offres en cours — `offreLigue` (une troupe à prix
 *                     réduit jusqu'à une heure, en secondes), `bienvenueJusqua`
 *                     (fin de l'offre de bienvenue ; 0 tant qu'elle n'est pas
 *                     ouverte), `bienvenuePrise`, et les `transactions` du
 *                     magasin d'applications déjà livrées (leurs numéros)
 *   saison, saisons : le numéro de la saison en cours, ce que furent les précédentes
 *   jour, semaine   : compteurs remis à zéro quand la date change
 *   objectifs       : ceux du `jour` déjà atteints (`faits`, leurs identifiants), et celui de la
 *                     `semaine` — son `avance`, ce qu'il a déjà `vus` (peuples), `fait`
 *   joursJoues      : le nombre de jours où l'on a joué une partie classée : il ne retombe jamais ;
 *                     `premierJour` et `dernierJour` en sont les bornes (le bon retour s'y lit)
 *   victoiresPar    : les victoires classées comptées par peuple (`civ`) et par `format`
 *   defi            : le défi du jour (js/scenarios.js) — le `jour` où on l'a joué, ses étoiles déjà
 *                     payées ce jour-là (`acquis` : une étoile par bit, de 0 à 7), et le nombre de jours
 *                     où il en a donné au moins une (`reussis`, qui ne retombe jamais)
 *   scenarios       : par scénario qui porte un nom, ses étoiles déjà gagnées (`acquis`, comme ci-dessus),
 *                     son `record` (0 : aucun) et le nombre de `parties` qu'on y a jouées
 *   adversaire      : l'ordinateur qui s'adapte (js/adversaire.js) — de combien de crans il lève le pied
 *                     (`cran`), et la `serie` en cours : victoires de suite, ou défaites sous zéro. Toutes
 *                     les parties contre lui y comptent, classées ou non
 *   rechercheFermeeJusqua : heure (en secondes) jusqu'à laquelle la recherche
 *                     d'adversaire est fermée ; 0 si elle est ouverte
 *   operations, journal : nombre d'opérations faites, et les dernières
 */
/** La route d'une saison qui commence. */
function routeNeuve() {
  return { points: 0, passe: false, pris: { gratuit: [], passe: [] } };
}

export function profilNeuf() {
  const troupes = {};
  const debloquees = {};
  for (const type of EXISTANTES) troupes[type] = { niveau: 1, fragments: 0 };
  for (const type of DE_BASE) debloquees[type] = 'base';
  return {
    version: VERSION_PROFIL,
    elo: R.elo.depart,
    ligue: 1,
    plusHauteLigue: 1,
    promotions: [],
    parties: 0, victoires: 0, defaites: 0, egalites: 0, abandonsPrecoces: 0,
    comptees: [],
    coffres: [],
    recrue: false,
    troupes,
    debloquees,
    eclats: 0,
    couronnes: 0,
    boutique: { offreLigue: null, bienvenueJusqua: 0, bienvenuePrise: false, transactions: [] },
    pieces: [...PIECES_DE_DEPART],
    blason: { ...BLASON_DE_DEPART },
    route: routeNeuve(),
    selection: { jour: '', achats: 0 },
    saison: 1,
    saisons: [],
    jour: { date: '', parties: 0, abandonsPrecoces: 0, victoires: 0 },
    semaine: { numero: 0, jours: 0, coffre: false },
    objectifs: { jour: '', faits: [], semaine: { numero: 0, avance: 0, vus: [], fait: false } },
    joursJoues: 0, premierJour: '', dernierJour: '',
    victoiresPar: { civ: {}, format: {} },
    defi: { jour: '', acquis: 0, reussis: 0 },
    scenarios: {},
    adversaire: adversaireNeuf(),
    rechercheFermeeJusqua: 0,
    operations: 0,
    journal: [],
  };
}

/** Reprend un à un les champs connus ; tout ce qui manque ou ne tient pas debout garde sa valeur de départ. */
function lireProfil(o) {
  const p = profilNeuf();
  if (!estObjet(o)) return p;
  // (Une version inconnue — plus récente, ou absente — se lit du mieux possible :
  // mieux vaut reprendre ce que l'on comprend que tout effacer. Le jour où le
  // format change, les conversions d'une version à la suivante viennent ici.)
  p.elo = entier(o.elo, R.elo.plancher, GRAND, p.elo);
  p.ligue = ligueValide(o.ligue);
  p.plusHauteLigue = Math.max(p.ligue, ligueValide(o.plusHauteLigue));
  if (Array.isArray(o.promotions)) {
    for (const ligue of R.ligues) {
      if (ligue.promotion && o.promotions.includes(ligue.numero)) p.promotions.push(ligue.numero);
    }
  }
  p.victoires = entier(o.victoires, 0, GRAND, 0);
  p.defaites = entier(o.defaites, 0, GRAND, 0);
  p.egalites = entier(o.egalites, 0, GRAND, 0);
  p.parties = Math.max(entier(o.parties, 0, GRAND, 0), p.victoires + p.defaites + p.egalites);
  p.abandonsPrecoces = entier(o.abandonsPrecoces, 0, p.defaites, 0);
  if (Array.isArray(o.comptees)) {
    p.comptees = o.comptees.filter((id) => typeof id === 'string' && id.length > 0 && id.length <= 64).slice(-R.profil.comptees);
  }
  if (Array.isArray(o.coffres)) {
    for (const coffre of o.coffres) {
      if (!estObjet(coffre) || typeof coffre.type !== 'string' || !possede(R.coffres, coffre.type)) continue;
      p.coffres.push({ type: coffre.type, origine: ORIGINES_DE_COFFRE.includes(coffre.origine) ? coffre.origine : 'autre' });
    }
  }
  p.recrue = o.recrue === true;
  if (estObjet(o.troupes)) {
    for (const type of EXISTANTES) {
      const lue = possede(o.troupes, type) ? o.troupes[type] : null;
      if (!estObjet(lue)) continue;
      p.troupes[type].niveau = entier(lue.niveau, 1, R.niveauMax, 1);
      p.troupes[type].fragments = entier(lue.fragments, 0, GRAND, 0);
    }
  }
  if (estObjet(o.debloquees)) {
    for (const type of AVANCEES) {
      const origine = possede(o.debloquees, type) ? o.debloquees[type] : null;
      if (ORIGINES.includes(origine)) p.debloquees[type] = origine;
    }
  }
  p.eclats = entier(o.eclats, 0, GRAND, 0);
  p.couronnes = entier(o.couronnes, 0, GRAND, 0);
  if (estObjet(o.boutique)) {
    const offre = o.boutique.offreLigue;
    // (Une offre sur une troupe déjà débloquée, ou sans fin lisible, n'en est plus une.)
    if (estObjet(offre) && AVANCEES.includes(offre.troupe) && !p.debloquees[offre.troupe] && estNombre(offre.jusqua) && offre.jusqua > 0) {
      p.boutique.offreLigue = { troupe: offre.troupe, jusqua: offre.jusqua };
    }
    p.boutique.bienvenueJusqua = estNombre(o.boutique.bienvenueJusqua) && o.boutique.bienvenueJusqua > 0 ? o.boutique.bienvenueJusqua : 0;
    p.boutique.bienvenuePrise = o.boutique.bienvenuePrise === true;
    if (Array.isArray(o.boutique.transactions)) p.boutique.transactions = [...new Set(o.boutique.transactions.filter(transactionLisible))].slice(-R.boutique.transactions);
  }
  if (Array.isArray(o.pieces)) {
    for (const id of o.pieces) {
      if (existePiece(id) && !p.pieces.includes(id)) p.pieces.push(id);
    }
  }
  if (estObjet(o.blason)) {
    for (const genre of GENRES) {
      const id = o.blason[genre];
      if (id === null && FACULTATIVES.includes(genre)) p.blason[genre] = null;
      else if (existePiece(id) && PIECES[id].genre === genre && p.pieces.includes(id)) p.blason[genre] = id;
    }
  }
  if (estObjet(o.route)) {
    p.route.points = entier(o.route.points, 0, R.saisons.paliers * R.saisons.pointsParPalier, 0);
    p.route.passe = o.route.passe === true;
    for (const voie of VOIES) {
      const pris = estObjet(o.route.pris) ? o.route.pris[voie] : null;
      if (!Array.isArray(pris)) continue;
      for (let palier = 1; palier <= R.saisons.paliers; palier++) {
        if (pris.includes(palier)) p.route.pris[voie].push(palier);
      }
    }
  }
  if (estObjet(o.selection) && rangDuJour(o.selection.jour) !== null) {
    p.selection = { jour: o.selection.jour, achats: entier(o.selection.achats, 0, R.collections.eclats.selection.nombre, 0) };
  }
  p.saison = entier(o.saison, 1, GRAND, 1);
  if (Array.isArray(o.saisons)) {
    for (const s of o.saisons.slice(-R.profil.saisons)) {
      if (!estObjet(s)) continue;
      p.saisons.push({ numero: entier(s.numero, 1, GRAND, 1), ligue: ligueValide(s.ligue), elo: entier(s.elo, 0, GRAND, 0) });
    }
  }
  if (estObjet(o.jour)) {
    p.jour.date = rangDuJour(o.jour.date) === null ? '' : o.jour.date;
    p.jour.parties = entier(o.jour.parties, 0, GRAND, 0);
    p.jour.abandonsPrecoces = entier(o.jour.abandonsPrecoces, 0, GRAND, 0);
    p.jour.victoires = entier(o.jour.victoires, 0, GRAND, 0);
  }
  if (estObjet(o.semaine)) {
    p.semaine.numero = entier(o.semaine.numero, -GRAND, GRAND, 0);
    p.semaine.jours = entier(o.semaine.jours, 0, R.sources.or.joursParSemaine, 0);
    p.semaine.coffre = o.semaine.coffre === true;
  }
  if (estObjet(o.objectifs)) {
    if (rangDuJour(o.objectifs.jour) !== null) {
      p.objectifs.jour = o.objectifs.jour;
      if (Array.isArray(o.objectifs.faits)) p.objectifs.faits = [...new Set(o.objectifs.faits.filter((id) => OBJECTIFS_DU_JOUR.includes(id)))];
    }
    const s = o.objectifs.semaine;
    if (estObjet(s)) {
      p.objectifs.semaine.numero = entier(s.numero, -GRAND, GRAND, 0);
      p.objectifs.semaine.avance = entier(s.avance, 0, GRAND, 0);
      if (Array.isArray(s.vus)) p.objectifs.semaine.vus = [...new Set(s.vus.filter(nomCourt))].slice(0, 8);
      p.objectifs.semaine.fait = s.fait === true;
    }
  }
  p.joursJoues = entier(o.joursJoues, 0, GRAND, 0);
  // (Une fiche d'avant ces compteurs a déjà joué : son premier jour connu est celui de ses compteurs du jour,
  // pour qu'elle ne passe pas pour un nouveau joueur — voir facteurDesPoints.)
  p.premierJour = rangDuJour(o.premierJour) === null ? (p.parties > 0 ? p.jour.date : '') : o.premierJour;
  // (Une fiche d'avant ces compteurs : son dernier jour de jeu est celui de ses compteurs du jour.)
  p.dernierJour = rangDuJour(o.dernierJour) === null ? p.jour.date : o.dernierJour;
  if (estObjet(o.victoiresPar)) {
    for (const genre of ['civ', 'format']) {
      const lues = o.victoiresPar[genre];
      if (!estObjet(lues)) continue;
      for (const cle of Object.keys(lues).filter(nomCourt).slice(0, 16)) {
        const n = entier(lues[cle], 0, GRAND, 0);
        if (n > 0) p.victoiresPar[genre][cle] = n;
      }
    }
  }
  if (estObjet(o.defi)) {
    if (rangDuJour(o.defi.jour) !== null) { p.defi.jour = o.defi.jour; p.defi.acquis = entier(o.defi.acquis, 0, TOUTES_LES_ETOILES, 0); }
    p.defi.reussis = entier(o.defi.reussis, 0, GRAND, 0);
  }
  if (estObjet(o.scenarios)) {
    for (const id of Object.keys(o.scenarios).filter(nomCourt).slice(0, 64)) {
      const lu = o.scenarios[id];
      if (!estObjet(lu)) continue;
      p.scenarios[id] = { acquis: entier(lu.acquis, 0, TOUTES_LES_ETOILES, 0), record: entier(lu.record, 0, GRAND, 0), parties: entier(lu.parties, 0, GRAND, 0) };
    }
  }
  p.rechercheFermeeJusqua = estNombre(o.rechercheFermeeJusqua) && o.rechercheFermeeJusqua > 0 ? o.rechercheFermeeJusqua : 0;
  p.operations = entier(o.operations, 0, GRAND, 0);
  if (Array.isArray(o.journal)) {
    for (const entree of o.journal.slice(-R.profil.journal)) {
      if (estObjet(entree)) p.journal.push(copieSure(entree));
    }
  }
  if (estObjet(o.adversaire)) {
    p.adversaire = { cran: cranLu(o.adversaire.cran), serie: entier(o.adversaire.serie, -GRAND, GRAND, 0) };
  } else if (p.operations > 0) {
    // (Une fiche d'avant ce compteur : elle part du cran d'un nouveau joueur — ses parties libres n'ont laissé aucune trace,
    // et ce sont souvent celles qu'il perdait —, puis ses dernières parties classées, au journal, sont reprises une à une.)
    p.adversaire = adversaireNeuf();
    for (const e of p.journal) if (e.op === 'partie') p.adversaire = suivre(p.adversaire, { issue: e.issue, duree: Infinity });
  }
  return p;
}

/**
 * Rend un profil valide à partir de n'importe quoi : sauvegarde abîmée,
 * version inconnue, champs manquants, valeur qui n'est même pas un objet. Ne
 * lève jamais d'erreur et ne touche pas à ce qu'on lui donne. Un profil déjà
 * valide en ressort identique : c'est aussi la copie de travail du moteur.
 *
 * Ne fait que remettre d'aplomb : aucune promotion, aucun déblocage ici, car
 * ils ont des événements à montrer (voir regulariser).
 */
export function migrerProfil(objet) {
  try {
    return lireProfil(objet);
  } catch {
    return profilNeuf();   // un objet dont la lecture même échoue
  }
}

/** Ajoute une opération au journal, qui ne garde que les dernières. */
function noter(p, entree) {
  p.operations++;
  p.journal.push({ numero: p.operations, ...entree });
  if (p.journal.length > R.profil.journal) p.journal.splice(0, p.journal.length - R.profil.journal);
}

// --- Ligues --------------------------------------------------------------------

/** La ligue qu'ouvre un score : la plus haute dont le seuil est atteint. */
export function ligueDe(elo) {
  let numero = 1;
  for (const ligue of R.ligues) {
    if (elo >= ligue.seuil) numero = ligue.numero;
  }
  return numero;
}

/** Le niveau maximal des troupes en partie classée dans cette ligue. */
export function plafondDe(ligue) {
  return R.ligues[ligueValide(ligue) - 1].plafond;
}

function donnerCoffre(p, type, origine, evenements) {
  p.coffres.push({ type, origine });
  evenements.push({ type: 'coffre', coffre: type, origine });
}

/** Ce qui manque pour le palier suivant de la route de saison : `{ palier, manque }` — rien (null) au bout de la route. */
export function prochainPalierDeSaison(profil) {
  const p = migrerProfil(profil);
  const atteint = palierAtteint(p.route.points);
  if (atteint >= R.saisons.paliers) return null;
  return { palier: atteint + 1, manque: (atteint + 1) * R.saisons.pointsParPalier - p.route.points };
}

/**
 * Le format que l'accueil propose à qui n'en a pas choisi : court pour les premières parties classées,
 * puis celui de tous les jours (R.debut).
 */
export function formatConseille(profil) {
  return debutant(profil) ? R.debut.format : R.debut.ensuite;
}

/** Le joueur en est-il à ses premières parties classées ? (R.debut.parties) */
export function debutant(profil) {
  return migrerProfil(profil).parties < R.debut.parties;
}

/**
 * Ce qui sépare le joueur de la ligue suivante : `{ ligue, manque, victoires }` — la fiche de cette ligue, les
 * points d'Elo qui manquent, et le nombre de victoires que cela fait. Rien (null) dans la plus haute ligue.
 */
export function prochainPalier(profil) {
  const p = migrerProfil(profil);
  const suivante = R.ligues[p.ligue];
  if (!suivante) return null;
  const manque = Math.max(1, suivante.seuil - p.elo);
  return { ligue: suivante, manque, victoires: Math.ceil(manque / R.elo.victoire) };
}

/**
 * Le coffre de recrue : ce que donne la fin de la partie guidée, une seule fois par joueur (R.debut.recrue).
 * `{ erreur: 'dejaPris' }` s'il l'a déjà été — le guide se rejoue, le cadeau non.
 */
export function prendreCoffreDeRecrue(profil) {
  const p = migrerProfil(profil);
  if (p.recrue) return { erreur: 'dejaPris' };
  const evenements = [];
  const { coffre, eclats } = R.debut.recrue;
  p.recrue = true;
  donnerCoffre(p, coffre, 'recrue', evenements);
  donnerEclats(p, eclats, 'recrue', evenements);
  noter(p, { op: 'recrue', coffre, eclats });
  return { profil: p, evenements };
}

/**
 * Le rang d'un coffre, tiré dans une table en pour-cent (R.sources.partie) :
 * les rangs dans l'ordre de R.coffres, chacun pour sa part des cent cases.
 */
/** La table des coffres d'une partie de ce format : la sienne s'il en a une, sinon celle de tous. */
export function tableDesCoffres(format) {
  const parFormat = R.sources.parFormat || {};
  return typeof format === 'string' && possede(parFormat, format) ? parFormat[format] : R.sources.partie;
}

function tirerRang(table, alea) {
  let tirage = alea();
  let caze = estNombre(tirage) && tirage >= 0 && tirage < 1 ? Math.floor(tirage * 100) : 0;
  const rangs = Object.keys(R.coffres);
  for (const rang of rangs) {
    caze -= table[rang] || 0;
    if (caze < 0) return rang;
  }
  return rangs[0];
}

/**
 * Le hasard qui tire le coffre d'une partie : celui qu'on fournit
 * (`partie.alea`, une fonction qui rend un nombre de [0, 1) — ce sera le
 * tirage du serveur), sinon un tirage qui ne dépend que de la partie et du
 * profil : la même partie, recomptée, donnerait le même coffre.
 */
function aleaDeLaPartie(partie, p, id) {
  if (typeof partie.alea === 'function') return partie.alea;
  return aleaDeGraine(`${id || ''}|${p.parties}|${p.elo}|${p.operations || 0}`);
}

/** L'ouvrier monte d'office au plafond de la plus haute ligue atteinte. */
function monterOuvrier(p, evenements) {
  const ouvrier = p.troupes[R.ouvrier];
  const plafond = plafondDe(p.plusHauteLigue);
  if (!ouvrier || ouvrier.niveau >= plafond) return;
  evenements.push({ type: 'ouvrierAuPlafond', troupe: R.ouvrier, de: ouvrier.niveau, a: plafond });
  ouvrier.niveau = plafond;
}

/**
 * Débloque les troupes avancées dont la condition gratuite est remplie : la
 * ligue, sinon le nombre de parties — les parties vraiment jouées : sans cela,
 * abandonner à la chaîne dès la première seconde débloquerait tout.
 */
function debloquerGratuites(p, evenements) {
  for (const type of AVANCEES) {
    if (p.debloquees[type]) continue;
    const { ligue, parties } = R.troupes[type].gratuite;
    const origine = p.plusHauteLigue >= ligue ? 'ligue' : p.parties - p.abandonsPrecoces >= parties ? 'parties' : null;
    if (!origine) continue;
    p.debloquees[type] = origine;
    if (p.boutique.offreLigue && p.boutique.offreLigue.troupe === type) p.boutique.offreLigue = null;
    evenements.push({ type: 'troupeDebloquee', troupe: type, origine });
  }
}

/**
 * Promotion immédiate tant que le seuil suivant est atteint ; la récompense ne
 * se donne qu'une fois. `instant` (secondes) : l'heure, quand on la connaît —
 * elle date la fin de l'offre de ligue ; sans elle, pas d'offre.
 */
function promouvoir(p, evenements, instant = null) {
  while (p.ligue < NB_LIGUES && p.elo >= R.ligues[p.ligue].seuil) {
    const de = p.ligue;
    p.ligue++;
    const ligue = R.ligues[p.ligue - 1];
    if (p.ligue > p.plusHauteLigue) p.plusHauteLigue = p.ligue;
    evenements.push({ type: 'promotion', de, a: p.ligue, nom: ligue.nom, plafond: ligue.plafond });
    if (ligue.promotion && !p.promotions.includes(p.ligue)) {
      p.promotions.push(p.ligue);
      const cadeaux = cadeauxDeLigue(ligue.promotion);
      evenements.push({ type: 'recompensePromotion', ligue: p.ligue, coffre: ligue.promotion.coffre, cadeaux });
      donnerCoffre(p, ligue.promotion.coffre, 'promotion', evenements);
      for (const id of cadeaux) donnerPiece(p, id, 'ligue', evenements);
      crediter(p, R.boutique.parLigue, 'ligue', evenements);
      ouvrirOffreDeLigue(p, instant, evenements);
    }
    monterOuvrier(p, evenements);
  }
}

/**
 * Rétrogradation : jamais sous `plancher`, et seulement quand le score passe
 * SOUS le seuil de la ligue moins la marge.
 */
function retrograder(p, evenements, plancher) {
  const { aPartirDe, marge } = R.retrogradation;
  while (p.ligue > plancher && p.ligue >= aPartirDe && p.elo < R.ligues[p.ligue - 1].seuil - marge) {
    const de = p.ligue;
    p.ligue--;
    const ligue = R.ligues[p.ligue - 1];
    evenements.push({ type: 'retrogradation', de, a: p.ligue, nom: ligue.nom, plafond: ligue.plafond });
  }
}

/** Met la ligue, l'ouvrier, les troupes gratuites et les pièces dues d'accord avec le score et les compteurs. */
function mettreAJour(p, evenements) {
  promouvoir(p, evenements);
  retrograder(p, evenements, 1);
  monterOuvrier(p, evenements);
  debloquerGratuites(p, evenements);
  rattraperLesPieces(p, evenements);
}

/**
 * Donne à un profil ce que les règles lui doivent et qu'il n'a pas encore :
 * une promotion due, une troupe dont la condition gratuite est remplie,
 * l'ouvrier au plafond, les pièces de collection des ligues déjà passées. Sans effet sur un profil à jour. À appeler après un
 * changement de réglages ou l'arrivée d'une nouvelle troupe : appliquerResultat
 * le fait de lui-même à chaque partie.
 */
export function regulariser(profil) {
  const p = migrerProfil(profil);
  const evenements = [];
  mettreAJour(p, evenements);
  return { profil: p, evenements };
}

// --- Fin de partie ---------------------------------------------------------------

/** Les compteurs du jour repartent de zéro quand la date avance — pas quand l'horloge recule. */
function changerDeJour(p, jour) {
  const rang = rangDuJour(jour);
  if (rang === null || jour === p.jour.date) return;
  // La date recule d'un jour : un voyage, un fuseau — on garde les compteurs.
  // Elle recule de davantage : l'horloge était en avance et vient d'être
  // corrigée ; sans cela plus aucun coffre jusqu'à la fausse date.
  const avant = rangDuJour(p.jour.date);
  if (avant !== null && rang < avant && avant - rang <= 1) return;
  p.jour = { date: jour, parties: 0, abandonsPrecoces: 0, victoires: 0 };
}

/** Une partie de plus aujourd'hui ; la première de la journée compte pour le coffre d'or de la semaine. */
function compterLeJour(p, evenements) {
  p.jour.parties++;
  if (p.jour.parties !== 1 || !p.jour.date) return;
  // Un jour joué de plus : ce compteur-là ne retombe jamais. Et le bon retour, après une absence —
  // un coffre de plus, une seule fois par retour (R.retour).
  const dernier = rangDuJour(p.dernierJour), aujourdhui = rangDuJour(p.jour.date);
  if (dernier !== null && aujourdhui - dernier > R.retour.apres) {
    donnerCoffre(p, R.retour.coffre, 'retour', evenements);
    evenements.push({ type: 'bonRetour', jours: aujourdhui - dernier - 1 });
  }
  if (dernier === null || aujourdhui > dernier) p.joursJoues++;
  if (!p.premierJour) p.premierJour = p.jour.date;
  p.dernierJour = p.jour.date;
  const numero = semaineDe(p.jour.date);
  if (numero !== p.semaine.numero) p.semaine = { numero, jours: 0, coffre: false };
  p.semaine.jours++;
  if (!p.semaine.coffre && p.semaine.jours >= R.sources.or.joursJoues) {
    p.semaine.coffre = true;
    donnerCoffre(p, 'or', 'semaine', evenements);
  }
}

/**
 * Applique le résultat d'une partie classée.
 *
 * `partie` = {
 *   issue : 'victoire' | 'defaite' | 'egalite' | 'abandon' (le joueur est
 *           parti) | 'abandonAdverse' (l'autre est parti) | 'annulee',
 *   duree : en secondes,
 *   contreOrdinateur : l'adversaire était l'ordinateur,
 *   jour  : « AAAA-MM-JJ »,
 *   instant : facultatif, l'heure de fin en secondes — sert à dater la
 *           fermeture de la recherche après trop d'abandons précoces,
 *   menee : facultatif, le joueur était mené au score — ce qui dit si un
 *           abandon vaut une défaite pour l'adversaire qui s'adapte,
 * }
 *
 * Renvoie `{ profil, evenements }`. Les événements, par leur `type` :
 *   partieAnnulee, elo, promotion, recompensePromotion, coffre, piece,
 *   ouvrierAuPlafond, retrogradation, troupeDebloquee, rechercheFermee,
 *   pointsDeSaison, adversaire — et ceux d'un changement de saison, si le mois a tourné
 *   depuis la dernière partie (voir ouvrirLaSaison).
 *
 * Les règles :
 *   - un abandon est une défaite ; avant abandon.precoceAvant, une défaite —
 *     abandon ou non — coûte ses points mais ne compte ni comme une partie
 *     jouée (troupes gratuites, jour joué de la semaine) et ne donne pas de
 *     coffre ;
 *   - toute autre partie donne UN coffre, gagnée ou perdue : son rang se tire
 *     au sort (R.sources.partie — ou la table de `partie.format`, s'il en a
 *     une dans R.sources.parFormat), avec `partie.alea` s'il est fourni ;
 *   - `partie.id`, s'il est donné, empêche de compter deux fois la même partie ;
 *   - l'abandon de l'adversaire est une victoire, sauf avant
 *     abandon.precoceAvant : la partie est alors annulée pour celui qui
 *     reste, ni points ni coffre ;
 *   - contre l'ordinateur venu remplacer un adversaire introuvable
 *     (`contreOrdinateur: true`), la partie ne compte pour l'Elo que jusqu'à la
 *     ligue recherche.ordinateurClasseJusqua ; au-delà, elle ne rapporte que
 *     des coffres. Tant que le jeu entre joueurs n'existe pas, le classement se
 *     joue contre l'ordinateur : c'est alors `contreOrdinateur: 'echelle'`, et
 *     la partie compte à toutes les ligues ;
 *   - la promotion est immédiate au seuil, sa récompense ne se donne qu'une fois ;
 *   - pas de rétrogradation dans les premières ligues, puis seulement sous
 *     seuil − marge ;
 *   - une troupe avancée se débloque par la ligue OU par le nombre de parties.
 */
export function appliquerResultat(profil, partie) {
  const p = migrerProfil(profil);
  const evenements = [];
  const issueDite = estObjet(partie) ? partie.issue : undefined;
  if (!ISSUES.includes(issueDite)) return { profil: p, evenements, erreur: 'issue' };

  // La même partie, reprise dans un autre onglet ou d'une sauvegarde gardée
  // en mémoire, ne se compte qu'une fois.
  const id = typeof partie.id === 'string' && partie.id.length > 0 && partie.id.length <= 64 ? partie.id : null;
  if (id && p.comptees.includes(id)) {
    evenements.push({ type: 'partieAnnulee', raison: 'dejaComptee' });
    return { profil: p, evenements };
  }
  if (id) { p.comptees.push(id); p.comptees = p.comptees.slice(-R.profil.comptees); }

  const precoce = !(partie.duree >= R.abandon.precoceAvant);   // une durée illisible vaut « précoce »
  const jour = rangDuJour(partie.jour) === null ? '' : partie.jour;
  changerDeJour(p, jour);
  changerDeSaison(p, jour, evenements);

  let issue = issueDite;
  if (issue === 'abandonAdverse') issue = precoce ? 'annulee' : 'victoire';
  if (issue === 'annulee') {
    evenements.push({ type: 'partieAnnulee', raison: issueDite === 'annulee' ? 'annulee' : 'abandonAdversePrecoce' });
    noter(p, { op: 'partie', issue: 'annulee', jour, elo: p.elo, variation: 0 });
    return { profil: p, evenements };
  }
  suivreLAdversaire(p, partie, issue, evenements);
  const abandon = issue === 'abandon';
  if (abandon) issue = 'defaite';
  // Une défaite d'avant precoceAvant ne vaut rien d'autre que ses points
  // perdus, abandon ou non : raser son propre bâtiment principal finit la
  // partie aussi vite qu'abandonner.
  const sansValeur = issue === 'defaite' && precoce;

  p.parties++;
  p[COMPTEURS[issue]]++;
  if (sansValeur) p.abandonsPrecoces++;
  ouvrirOffreDeBienvenue(p, partie.instant, evenements);

  // Le score, puis la ligue qui en découle.
  const classee = partie.contreOrdinateur !== true || p.ligue <= R.recherche.ordinateurClasseJusqua;
  const avant = p.elo;
  if (classee) p.elo = Math.max(R.elo.plancher, p.elo + R.elo[issue]);
  evenements.push({ type: 'elo', avant, apres: p.elo, variation: p.elo - avant, classee });
  promouvoir(p, evenements, estNombre(partie.instant) ? partie.instant : null);
  retrograder(p, evenements, R.retrogradation.aPartirDe - 1);
  debloquerGratuites(p, evenements);

  // Le coffre de la partie : un par partie, gagnée ou perdue. Son rang se tire
  // au sort, et la victoire a de meilleures chances d'un rang élevé. Puis le
  // coffre d'or de la semaine.
  if (!sansValeur) {
    donnerCoffre(p, tirerRang(tableDesCoffres(partie.format)[issue], aleaDeLaPartie(partie, p, id)), issue, evenements);
    compterLeJour(p, evenements);
    compterLaSaison(p, issue, evenements);
    compterLesObjectifs(p, issue, partie, evenements);
    // (Pour plus tard — la maîtrise d'un peuple, les trophées : les victoires par peuple et par format.)
    if (issue === 'victoire') {
      const civ = estObjet(partie.faits) ? partie.faits.civ : null;
      if (nomCourt(civ)) p.victoiresPar.civ[civ] = (p.victoiresPar.civ[civ] || 0) + 1;
      if (nomCourt(partie.format)) p.victoiresPar.format[partie.format] = (p.victoiresPar.format[partie.format] || 0) + 1;
    }
  }

  // Trop de défaites précoces dans la journée : la recherche se ferme.
  if (sansValeur) {
    p.jour.abandonsPrecoces++;
    if (p.jour.abandonsPrecoces >= R.abandon.precocesParJour) {
      const secondes = R.abandon.fermetureRecherche;
      if (estNombre(partie.instant)) p.rechercheFermeeJusqua = Math.max(p.rechercheFermeeJusqua, partie.instant + secondes);
      evenements.push({ type: 'rechercheFermee', secondes, jusqua: estNombre(partie.instant) ? p.rechercheFermeeJusqua : null });
    }
  }

  noter(p, { op: 'partie', issue: issueDite, jour, elo: p.elo, variation: p.elo - avant });
  return { profil: p, evenements };
}

/**
 * L'ordinateur s'adapte au joueur (js/adversaire.js) : cette partie finie contre lui fait monter ou descendre son cran.
 * L'événement « adversaire » `{ de, a }` dit qu'il a changé, pour que l'écran de fin le dise au joueur.
 */
function suivreLAdversaire(p, partie, issue, evenements) {
  const de = p.adversaire.cran;
  p.adversaire = suivre(p.adversaire, { issue, duree: partie.duree, menee: partie.menee });
  if (p.adversaire.cran !== de) evenements.push({ type: 'adversaire', de, a: p.adversaire.cran });
}

/**
 * Une partie NON classée finie contre l'ordinateur — libre, par équipes, sur une carte du joueur, un défi : elle ne donne ni
 * points ni coffre, mais l'adversaire s'y adapte comme aux autres (une partie classée le fait dans appliquerResultat).
 * `partie` = { issue, duree, menee } : l'issue comme pour appliquerResultat, la durée en secondes, et si le joueur était mené
 * au score — ce qui fait d'un abandon une défaite, ou rien du tout. Renvoie `{ profil, evenements }`.
 */
export function compterPourLAdversaire(profil, partie) {
  const p = migrerProfil(profil);
  const evenements = [];
  if (!estObjet(partie) || !ISSUES.includes(partie.issue)) return { profil: p, evenements, erreur: 'issue' };
  const avant = p.adversaire;
  suivreLAdversaire(p, partie, partie.issue, evenements);
  // (Une opération de plus, sans quoi le second rangement garderait l'ancienne fiche — js/rangement-durable.js.)
  if (p.adversaire !== avant) p.operations++;
  return { profil: p, evenements };
}

/** Le temps (en secondes) pendant lequel la recherche d'adversaire reste fermée à ce joueur ; 0 si elle est ouverte. */
export function rechercheFermee(profil, maintenant) {
  const jusqua = migrerProfil(profil).rechercheFermeeJusqua;
  return estNombre(maintenant) && jusqua > maintenant ? jusqua - maintenant : 0;
}

/**
 * La pause accordée à un joueur qui se déconnecte, selon ce qu'il a déjà pris
 * dans cette partie (en secondes). 0 : il n'a plus droit à rien, c'est un abandon.
 */
export function pauseAccordee(dejaPrise) {
  const reste = R.abandon.pauseMaxParJoueur - (estNombre(dejaPrise) && dejaPrise > 0 ? dejaPrise : 0);
  return reste <= 0 ? 0 : Math.min(R.abandon.pauseDeconnexion, reste);
}

// --- Fin de saison ---------------------------------------------------------------

/**
 * Clôt la saison du profil : ce que sa route lui devait encore, la récompense
 * de la ligue où il finit, le classement resserré au-dessus du pivot, puis la
 * saison `suivante` commence avec une route neuve.
 */
function clore(p, evenements, suivante = p.saison + 1) {
  prendreCeQuiEstDu(p, evenements);
  const finie = { numero: p.saison, ligue: p.ligue, elo: p.elo };
  const recompense = R.ligues[p.ligue - 1].finDeSaison;
  if (recompense) {
    const cadeaux = cadeauxDeLigue(recompense, p.saison);
    evenements.push({ type: 'recompenseSaison', saison: p.saison, ligue: p.ligue, coffre: recompense.coffre, cadeaux });
    donnerCoffre(p, recompense.coffre, 'saison', evenements);
    for (const id of cadeaux) donnerPiece(p, id, 'saison', evenements);
  }
  const { pivot, garde, jamaisSousLaLigue } = R.saison;
  if (p.elo > pivot) p.elo = pivot + Math.floor((p.elo - pivot) * garde);
  evenements.push({ type: 'remiseDeSaison', avant: finie.elo, apres: p.elo, variation: p.elo - finie.elo });
  retrograder(p, evenements, jamaisSousLaLigue);
  p.saisons.push(finie);
  if (p.saisons.length > R.profil.saisons) p.saisons.splice(0, p.saisons.length - R.profil.saisons);
  p.saison = suivante;
  p.route = routeNeuve();
  evenements.push({ type: 'saison', numero: p.saison });
  noter(p, { op: 'saison', saison: finie.numero, ligue: finie.ligue, elo: p.elo, variation: p.elo - finie.elo });
}

/**
 * Clôt la saison : les paliers de la route atteints et pas encore pris sont
 * donnés, puis la récompense selon la ligue où l'on finit ; ce qui dépasse
 * saison.pivot est réduit (2 350 repart à 1 550) et la saison suivante
 * commence. Sous le pivot, rien ne bouge. Les récompenses déjà gagnées et la
 * plus haute ligue atteinte restent. Renvoie `{ profil, evenements }`
 * (palierPris, recompenseSaison, coffre, piece, remiseDeSaison,
 * retrogradation, saison).
 *
 * C'est le calendrier qui décide du moment : voir ouvrirLaSaison.
 */
export function finDeSaison(profil) {
  const p = migrerProfil(profil);
  const evenements = [];
  clore(p, evenements);
  return { profil: p, evenements };
}

// --- Coffres ---------------------------------------------------------------------

/**
 * Un générateur de nombres dans [0, 1) qui ne dépend que de sa graine (un
 * entier ou un texte) : même graine, mêmes tirages, sur tout appareil. C'est
 * mulberry32, comme RNG dans js/utils.js.
 */
export function aleaDeGraine(graine) {
  let etat = 0;
  if (typeof graine === 'string') {
    etat = 2166136261;
    for (let i = 0; i < graine.length; i++) etat = Math.imul(etat ^ graine.charCodeAt(i), 16777619);
  } else if (estNombre(graine)) {
    etat = Math.floor(graine);
  }
  etat = etat >>> 0 || 1;
  return function alea() {
    etat = (etat + 0x6d2b79f5) >>> 0;
    let t = etat;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/** Un rang dans [0, n) tiré d'un nombre de [0, 1) ; un générateur fautif ne fait pas sortir du tableau. */
function rangAuHasard(nombre, n) {
  const rang = Math.floor(nombre * n);
  return rang >= 0 && rang < n ? rang : rang >= n ? n - 1 : 0;
}

/** La catégorie que désigne un nombre de [0, 1) dans une table en pour-mille. */
function categorieTiree(table, nombre) {
  const point = rangAuHasard(nombre, 1000);
  let cumul = 0;
  let derniere = null;
  for (const categorie of R.categories) {
    if (!possede(table, categorie)) continue;
    derniere = categorie;
    cumul += table[categorie];
    if (point < cumul) return categorie;
  }
  return derniere;
}

/** Les troupes d'une catégorie que le joueur a débloquées et qui ne sont pas au niveau maximum. */
function disponibles(p, categorie) {
  return EXISTANTES.filter((type) => R.troupes[type].categorie === categorie
    && p.debloquees[type] && p.troupes[type].niveau < R.niveauMax);
}

/**
 * Un tirage : la catégorie selon la table, puis une troupe à chances égales
 * parmi les disponibles, et le nombre fixe de fragments. Sans troupe
 * disponible, le tirage passe à une autre catégorie, quantité comprise : celle
 * du dessous d'abord, de proche en proche, puis celles du dessus. Ses
 * fragments ne deviennent des éclats que si TOUT est au niveau maximum. Il
 * consomme toujours deux nombres, même quand il n'y a pas le choix : la suite
 * des tirages ne dépend ainsi que de la graine.
 */
function tirer(p, regles, groupe, alea) {
  const tiree = categorieTiree(groupe.table, alea());
  const hasard = alea();
  const depart = R.categories.indexOf(tiree);
  // L'ordre d'essai : la catégorie tirée, celles du dessous, puis celles du dessus.
  const ordre = [];
  for (let r = depart; r >= 0; r--) ordre.push(r);
  for (let r = depart + 1; r < R.categories.length; r++) ordre.push(r);
  let rang = -1;
  let choix = [];
  for (const r of ordre) {
    choix = disponibles(p, R.categories[r]);
    if (choix.length > 0) { rang = r; break; }
  }
  const tirage = { genre: groupe.genre, tiree, categorie: null, troupe: null, fragments: 0, eclats: 0 };
  if (rang < 0) {
    tirage.eclats = regles.fragments[R.categories[0]] * R.eclatsParFragment;
    p.eclats += tirage.eclats;
    return tirage;
  }
  tirage.categorie = R.categories[rang];
  tirage.troupe = choix[rangAuHasard(hasard, choix.length)];
  tirage.fragments = regles.fragments[tirage.categorie];
  p.troupes[tirage.troupe].fragments += tirage.fragments;
  return tirage;
}

/**
 * Un tirage de coffre surprise : la catégorie selon la table, puis une troupe à chances égales parmi TOUTES celles de
 * la catégorie — débloquée ou non, au niveau maximum ou non. Ses chances sont donc les mêmes pour tout le monde, telles
 * qu'on les affiche. Une troupe que le joueur n'avait pas est débloquée (`nouvelle`) ; au niveau maximum, ses fragments
 * deviennent des Éclats. Consomme deux nombres, comme `tirer`.
 */
function tirerParmiToutes(p, regles, groupe, alea) {
  const categorie = categorieTiree(groupe.table, alea());
  const choix = EXISTANTES.filter((type) => R.troupes[type].categorie === categorie);
  const troupe = choix[rangAuHasard(alea(), choix.length)];
  const tirage = { genre: groupe.genre, tiree: categorie, categorie, troupe, fragments: regles.fragments[categorie], eclats: 0 };
  if (!p.debloquees[troupe]) {
    p.debloquees[troupe] = 'coffre';
    if (p.boutique.offreLigue && p.boutique.offreLigue.troupe === troupe) p.boutique.offreLigue = null;
    tirage.nouvelle = true;
  }
  if (p.troupes[troupe].niveau >= R.niveauMax) {
    tirage.eclats = tirage.fragments * R.eclatsParFragment;
    tirage.fragments = 0;
    p.eclats += tirage.eclats;
  } else p.troupes[troupe].fragments += tirage.fragments;
  return tirage;
}

/**
 * Ouvre le coffre en attente de rang `indice`. `alea()` rend un nombre dans
 * [0, 1) : c'est tout le hasard de l'ouverture.
 *
 * Renvoie `{ profil, coffre, tirages, pieces, eclats, evenements }`, ou
 * `{ erreur }` ('alea', 'coffre'). Chaque tirage dit son `genre` (ordinaire,
 * garanti), la catégorie `tiree`, la `categorie` où il a fini (null s'il n'a
 * rien trouvé), la `troupe`, ses `fragments`, ou les `eclats` qu'il est
 * devenu. `pieces` : les emblèmes du coffre, chacun avec sa `rarete`, et
 * `doublon` et ses `eclats` quand on l'avait déjà. `eclats` : ce que le coffre
 * a donné d'Éclats en tout — sa part fixe, les doublons, les fragments en trop.
 *
 * Les emblèmes se tirent APRÈS les fragments : la suite des fragments ne
 * dépend pas d'eux. Les événements : coffreOuvert (le total par troupe, les
 * Éclats, les pièces nouvelles), piece (une par pièce reçue, celles qu'une
 * collection avancée donne comprises), ameliorationPossible.
 */
export function ouvrirCoffre(profil, indice, alea) {
  if (typeof alea !== 'function') return { erreur: 'alea' };
  const p = migrerProfil(profil);
  if (!Number.isInteger(indice) || indice < 0 || indice >= p.coffres.length) return { erreur: 'coffre' };
  const [coffre] = p.coffres.splice(indice, 1);
  const { tirages, pieces, eclats, fragments, nouvelles, evenements } = vider(p, coffre.type, coffre.origine, alea);
  // Le journal garde ce que le coffre a donné, pas le détail de chaque tirage :
  // il est recopié à chaque opération, autant qu'il reste léger.
  noter(p, { op: 'coffre', coffre: coffre.type, origine: coffre.origine, fragments: { ...fragments }, eclats, pieces: nouvelles });
  return { profil: p, coffre: coffre.type, tirages, pieces, eclats, evenements };
}

/**
 * Vide un coffre de ce type dans le profil `p` : ses fragments, puis ses emblèmes, puis sa part fixe d'Éclats.
 * `tirage` : comment se tire une troupe — `tirer` pour un coffre gagné, `tirerParmiToutes` pour un coffre surprise.
 */
function vider(p, type, origine, alea, tirage = tirer) {
  const regles = R.coffres[type];
  const tirages = [];
  for (const groupe of regles.tirages) {
    for (let i = 0; i < groupe.nombre; i++) tirages.push(tirage(p, regles, groupe, alea));
  }

  const fragments = {};
  let eclats = 0;
  for (const t of tirages) {
    if (t.fragments) fragments[t.troupe] = (fragments[t.troupe] || 0) + t.fragments;
    eclats += t.eclats;
  }

  // Les emblèmes, puis la part fixe d'Éclats.
  const recues = [];
  const pieces = [];
  const regle = R.collections.tirages[type];
  for (let i = 0; regle && i < regle.nombre; i++) {
    const id = emblèmeTire(regle.table, alea);
    if (!id) continue;
    const nouvelle = donnerPiece(p, id, 'coffre', recues);
    const rendu = nouvelle ? 0 : R.collections.eclats.doublon[PIECES[id].rarete] || 0;
    pieces.push({ piece: id, rarete: PIECES[id].rarete, doublon: !nouvelle, eclats: rendu });
    eclats += rendu;
  }
  const fixes = R.collections.eclats.parCoffre[type] || 0;
  p.eclats += fixes;
  eclats += fixes;

  const nouvelles = recues.filter((e) => !e.doublon).map((e) => e.piece);
  const evenements = [{ type: 'coffreOuvert', coffre: type, origine, fragments, eclats, pieces: nouvelles },
    ...tirages.filter((t) => t.nouvelle).map((t) => ({ type: 'troupeDebloquee', troupe: t.troupe, origine: 'coffre' })), ...recues];
  for (const t of Object.keys(fragments)) {
    const troupe = p.troupes[t];
    if (troupe.fragments >= coutAmelioration(t, troupe.niveau)) {
      evenements.push({ type: 'ameliorationPossible', troupe: t, niveau: troupe.niveau + 1 });
    }
  }
  return { tirages, pieces, eclats, fragments, nouvelles, evenements };
}

// --- Les coffres surprise : ceux qui s'ouvrent avec des Couronnes --------------------
//
// On ne sait pas ce qu'il y a dedans : le tirage se fait à l'ouverture, parmi toutes les troupes du jeu. Ses chances,
// elles, se lisent avant de payer (probabilitesDe, à l'écran des chances).

/** Les coffres surprise, du moins cher au plus cher : `{ type, prix, prixEclats, chances }` (`chances` : voir probabilitesDe). */
export function coffresSurprise() {
  return Object.entries(R.boutique.coffres).map(([type, prix]) => ({ type, prix, prixEclats: enEclats(prix), chances: probabilitesDe(type) }));
}

/**
 * Paie un coffre surprise en Couronnes (ou en Éclats, au change) et l'ouvre. `alea()` : comme pour ouvrirCoffre.
 * Renvoie la même chose qu'elle, ou `{ erreur }` : 'alea', 'pasEnVente', 'fonds' (avec `manque`).
 */
export function acheterCoffre(profil, type, alea, monnaie) {
  if (typeof alea !== 'function') return { erreur: 'alea' };
  if (typeof type !== 'string' || !possede(R.boutique.coffres, type)) return { erreur: 'pasEnVente' };
  const p = migrerProfil(profil);
  const prix = R.boutique.coffres[type];
  const paiement = payer(p, prix, 'couronnes', monnaie, 'coffre');
  if (paiement.erreur) return paiement;
  const { tirages, pieces, eclats, fragments, nouvelles, evenements } = vider(p, type, 'couronnes', alea, tirerParmiToutes);
  noter(p, { op: 'boutique', article: 'coffre', coffre: type, couronnes: prix, fragments: { ...fragments }, eclats, pieces: nouvelles, ...payeAutrement(paiement) });
  return { profil: p, coffre: type, surprise: true, tirages, pieces, eclats, evenements: [paiement.evenement, ...evenements] };
}

/**
 * Un emblème de coffre : sa rareté selon la table, puis un emblème de
 * cette rareté à chances égales parmi ceux des collections « coffres » — qu'on
 * l'ait déjà ou non : un doublon devient des Éclats (voir donnerPiece). Une
 * rareté sans emblème passe à celle du dessous, puis à celles du dessus.
 * Consomme toujours deux nombres. null si aucune collection n'est dans les coffres.
 */
function emblèmeTire(table, alea) {
  const tiree = categorieTiree(table, alea());
  const hasard = alea();
  const depart = R.categories.indexOf(tiree);
  const ordre = [];
  for (let r = depart; r >= 0; r--) ordre.push(r);
  for (let r = depart + 1; r < R.categories.length; r++) ordre.push(r);
  for (const r of ordre) {
    const reserve = RESERVE[R.categories[r]];
    if (reserve.length > 0) return reserve[rangAuHasard(hasard, reserve.length)];
  }
  return null;
}

/**
 * Le tableau d'un coffre, tel qu'on l'affiche au joueur avant l'ouverture :
 * par groupe de tirages, la part de chaque catégorie (en pour-mille et en
 * pour-cent) et les fragments qu'elle donne ; puis ce que le coffre donne en
 * moyenne. `null` pour un coffre qui n'existe pas.
 */
export function probabilitesDe(typeDeCoffre) {
  if (typeof typeDeCoffre !== 'string' || !possede(R.coffres, typeDeCoffre)) return null;
  const regles = R.coffres[typeDeCoffre];
  const parts = {};   // fragments × pour-mille, en entiers : la division vient à la fin
  for (const categorie of R.categories) parts[categorie] = 0;
  let tirages = 0;
  const groupes = regles.tirages.map((groupe) => {
    tirages += groupe.nombre;
    const lignes = [];
    let total = 0;
    for (const categorie of R.categories) {
      if (!possede(groupe.table, categorie)) continue;
      const pourMille = groupe.table[categorie];
      total += pourMille;
      parts[categorie] += groupe.nombre * pourMille * regles.fragments[categorie];
      lignes.push({
        categorie, nom: R.nomsDesCategories[categorie],
        pourMille, pourCent: pourMille / 10, fragments: regles.fragments[categorie],
      });
    }
    return { genre: groupe.genre, nom: groupe.nom, nombre: groupe.nombre, lignes, total };
  });
  const moyenne = {};
  // `surCent` : ce que cent coffres donnent en moyenne — un nombre entier dès
  // que les tables sont en pour-cent ronds, là où la moyenne d'un seul coffre
  // est presque toujours un chiffre à virgule.
  const surCent = {};
  for (const categorie of R.categories) {
    moyenne[categorie] = parts[categorie] / 1000;
    surCent[categorie] = parts[categorie] / 10;
  }
  // Les emblèmes : leurs chances par rareté, et ce que rend un doublon.
  const regle = R.collections.tirages[typeDeCoffre];
  const pieces = { nombre: regle ? regle.nombre : 0, lignes: [], total: 0 };
  for (const categorie of R.categories) {
    if (!regle || !possede(regle.table, categorie)) continue;
    const pourMille = regle.table[categorie];
    pieces.total += pourMille;
    pieces.lignes.push({
      categorie, nom: R.collections.raretes[categorie], pourMille, pourCent: pourMille / 10,
      emblèmes: RESERVE[categorie].length, doublon: R.collections.eclats.doublon[categorie],
    });
  }
  return { coffre: typeDeCoffre, nom: regles.nom, tirages, groupes, moyenne, surCent, pieces, eclats: R.collections.eclats.parCoffre[typeDeCoffre] || 0 };
}

/**
 * Vérifie les tables de tous les coffres : des parts entières, positives, en
 * pour-cent ronds, qui somment à 1000 ; des catégories connues ; un nombre de
 * fragments pour chacune. Et les tables du coffre d'une partie, par issue :
 * des pour-cent entiers qui somment à 100. Et les tables des emblèmes,
 * aux mêmes conditions. Renvoie `{ valide, erreurs }`.
 */
export function verifierProbabilites() {
  const erreurs = [];
  for (const type of Object.keys(R.coffres)) {
    const regles = R.coffres[type];
    for (const categorie of R.categories) {
      if (!Number.isInteger(regles.fragments[categorie]) || regles.fragments[categorie] <= 0) {
        erreurs.push(`${type} : pas de nombre de fragments pour « ${categorie} »`);
      }
    }
    regles.tirages.forEach((groupe, rang) => {
      const ou = `${type}, groupe ${rang + 1}`;
      if (!Number.isInteger(groupe.nombre) || groupe.nombre <= 0) erreurs.push(`${ou} : nombre de tirages invalide`);
      let total = 0;
      for (const categorie of Object.keys(groupe.table)) {
        const part = groupe.table[categorie];
        if (!R.categories.includes(categorie)) erreurs.push(`${ou} : catégorie inconnue « ${categorie} »`);
        if (!Number.isInteger(part) || part < 0) erreurs.push(`${ou} : part invalide pour « ${categorie} »`);
        total += part;
      }
      if (total !== 1000) erreurs.push(`${ou} : la table somme à ${total}, pas à 1000`);
      // Le joueur lit ces chances en pour-cent : jamais de chiffre à virgule.
      for (const categorie of Object.keys(groupe.table)) {
        if (groupe.table[categorie] % 10 !== 0) erreurs.push(`${ou} : la part de « ${categorie} » n'est pas un pour-cent rond`);
      }
    });
  }
  // Le coffre d'une partie : une table par issue, en pour-cent, sur les rangs connus.
  // (Celle de tous les formats, puis celle de chaque format qui a la sienne.)
  const tables = [['', R.sources.partie], ...Object.entries(R.sources.parFormat || {}).map(([format, t]) => [` (${format})`, t])];
  for (const [format, parIssue] of tables) {
    for (const issue of ['victoire', 'egalite', 'defaite']) {
      const table = estObjet(parIssue) ? parIssue[issue] : null;
      const ou = `coffre d'une ${issue}${format}`;
      if (!estObjet(table)) { erreurs.push(`${ou} : pas de table`); continue; }
      let total = 0;
      for (const rang of Object.keys(table)) {
        if (!possede(R.coffres, rang)) erreurs.push(`${ou} : rang inconnu « ${rang} »`);
        if (!Number.isInteger(table[rang]) || table[rang] < 0) erreurs.push(`${ou} : part invalide pour « ${rang} »`);
        total += table[rang];
      }
      if (total !== 100) erreurs.push(`${ou} : la table somme à ${total}, pas à 100`);
    }
  }
  // Les emblèmes : une table par rang de coffre, des pour-cent ronds, des raretés qui ont de quoi donner.
  for (const type of Object.keys(R.coffres)) {
    const regle = R.collections.tirages[type];
    const ou = `emblèmes du coffre « ${type} »`;
    if (!estObjet(regle)) { erreurs.push(`${ou} : pas de table`); continue; }
    if (!Number.isInteger(regle.nombre) || regle.nombre <= 0) erreurs.push(`${ou} : nombre de tirages invalide`);
    let total = 0;
    for (const rarete of Object.keys(regle.table)) {
      const part = regle.table[rarete];
      if (!R.categories.includes(rarete)) erreurs.push(`${ou} : rareté inconnue « ${rarete} »`);
      else if (part > 0 && RESERVE[rarete].length === 0) erreurs.push(`${ou} : aucun emblème « ${rarete} » à donner`);
      if (!Number.isInteger(part) || part < 0) erreurs.push(`${ou} : part invalide pour « ${rarete} »`);
      if (part % 10 !== 0) erreurs.push(`${ou} : la part de « ${rarete} » n'est pas un pour-cent rond`);
      total += part;
    }
    if (total !== 1000) erreurs.push(`${ou} : la table somme à ${total}, pas à 1000`);
  }
  return { valide: erreurs.length === 0, erreurs };
}

// --- Niveaux des troupes ---------------------------------------------------------

/** Le prix en fragments du passage de `niveau` à `niveau + 1` ; null au niveau maximum ou pour une troupe inconnue. */
export function coutAmelioration(type, niveau) {
  if (!existe(type) || !Number.isInteger(niveau) || niveau < 1 || niveau >= R.niveauMax) return null;
  return R.couts[R.troupes[type].categorie][niveau - 1];
}

/**
 * Monte une troupe d'un niveau contre ses fragments. Le plafond de la ligue
 * n'empêche pas d'améliorer : il borne seulement le niveau joué en classé.
 * Renvoie `{ profil, evenements }` (amelioration), ou `{ erreur }` :
 * 'inconnue', 'verrouillee', 'niveauMax', 'fragments' (avec `cout` et `manque`).
 */
export function ameliorer(profil, type) {
  if (!existe(type)) return { erreur: 'inconnue' };
  const p = migrerProfil(profil);
  if (!p.debloquees[type]) return { erreur: 'verrouillee' };
  const troupe = p.troupes[type];
  if (troupe.niveau >= R.niveauMax) return { erreur: 'niveauMax' };
  const cout = coutAmelioration(type, troupe.niveau);
  if (troupe.fragments < cout) return { erreur: 'fragments', cout, fragments: troupe.fragments, manque: cout - troupe.fragments };
  troupe.fragments -= cout;
  troupe.niveau++;
  noter(p, { op: 'amelioration', troupe: type, niveau: troupe.niveau, cout });
  return {
    profil: p,
    evenements: [{ type: 'amelioration', troupe: type, niveau: troupe.niveau, cout, fragments: troupe.fragments, plafond: plafondDe(p.ligue) }],
  };
}

/**
 * Le niveau auquel une troupe joue vraiment :
 *   mode 'classe'     : son niveau, dans la limite du plafond de la ligue
 *                       (`ligue`, par défaut celle du profil) ; l'ouvrier y
 *                       joue toujours au plafond ;
 *   mode 'ordinateur' : son niveau réel, sans plafond (c'est le mode par défaut) ;
 *   mode 'amical'     : 1 si les joueurs ont choisi « niveaux égaux » (`egaux`),
 *                       son niveau réel sinon.
 * Une troupe inconnue du profil joue au niveau 1.
 */
export function niveauEffectif(profil, type, { mode = 'ordinateur', ligue, egaux } = {}) {
  const p = migrerProfil(profil);
  const reel = existe(type) ? p.troupes[type].niveau : 1;
  if (mode === 'amical') {
    return (egaux === undefined ? R.amical.egauxParDefaut : egaux === true) ? R.amical.niveauEgal : reel;
  }
  if (mode === 'classe') {
    const plafond = plafondDe(ligue === undefined ? p.ligue : ligue);
    return type === R.ouvrier ? plafond : Math.min(reel, plafond);
  }
  return reel;
}

/** Applique `calcul` au nombre que désigne `chemin` (« hp », « bonus.cavalry ») ; sans lui, ne fait rien. */
function modifier(def, chemin, calcul) {
  const cles = chemin.split('.');
  const derniere = cles.pop();
  let objet = def;
  for (const cle of cles) {
    if (!estObjet(objet) || !possede(objet, cle)) return;
    objet = objet[cle];
  }
  if (estObjet(objet) && estNombre(objet[derniere])) objet[derniere] = calcul(objet[derniere]);
}

/**
 * La définition d'une troupe à un niveau donné. Part d'une définition de
 * js/config.js (UNIT_TYPES[type]) et rend une NOUVELLE définition, qui ne
 * partage rien avec l'originale. Au niveau 1, elle lui est égale champ par
 * champ : rien n'est calculé.
 *
 * Seules des additions, des multiplications, des divisions et des arrondis :
 * le résultat est le même sur tous les appareils, la simulation reste
 * reproductible.
 */
export function definitionAuNiveau(def, type, niveau) {
  const copie = copier(def);
  const rang = entier(niveau, 1, R.niveauMax, 1) - 1;
  if (rang === 0 || !estObjet(copie) || typeof type !== 'string' || !possede(R.troupes, type)) return copie;
  const { fois = {}, plus = {}, pose = {}, vaut = {} } = R.troupes[type].ameliorations || {};
  for (const chemin of Object.keys(vaut)) {
    if (vaut[chemin][rang] !== null) modifier(copie, chemin, () => vaut[chemin][rang]);
  }
  for (const chemin of Object.keys(fois)) {
    const pourMille = fois[chemin][rang];
    if (pourMille === 1000) continue;
    const arrondir = R.entiers.includes(chemin);
    modifier(copie, chemin, (valeur) => (arrondir ? Math.round(valeur * pourMille / 1000) : valeur * pourMille / 1000));
  }
  for (const chemin of Object.keys(plus)) {
    const ajout = plus[chemin][rang];
    if (ajout !== 0) modifier(copie, chemin, (valeur) => valeur + ajout);
  }
  for (const champ of Object.keys(pose)) {
    if (pose[champ][rang] !== null) copie[champ] = pose[champ][rang];
  }
  return copie;
}

// --- Achat -----------------------------------------------------------------------

/**
 * Débloque une troupe avancée achetée. N'accorde rien sans une preuve dont
 * `valide` vaut exactement true : ce sera la réponse du serveur, qui aura
 * vérifié l'achat. Achetée ou gagnée, c'est la même troupe — seule son origine
 * diffère. Renvoie `{ profil, evenements }` (troupeDebloquee), ou `{ erreur }` :
 * 'inconnue', 'aVenir', 'pasEnVente', 'dejaDebloquee', 'preuve'.
 */
export function debloquerParAchat(profil, type, preuve) {
  if (typeof type !== 'string' || !possede(R.troupes, type)) return { erreur: 'inconnue' };
  if (R.troupes[type].aVenir) return { erreur: 'aVenir' };
  if (!R.troupes[type].gratuite) return { erreur: 'pasEnVente' };
  const p = migrerProfil(profil);
  if (p.debloquees[type]) return { erreur: 'dejaDebloquee' };
  // (Une preuve qui nomme une autre troupe ne vaut pas pour celle-ci.)
  if (!estObjet(preuve) || preuve.valide !== true || (preuve.type !== undefined && preuve.type !== type)) return { erreur: 'preuve' };
  p.debloquees[type] = 'achat';
  noter(p, { op: 'achat', troupe: type });
  return { profil: p, evenements: [{ type: 'troupeDebloquee', troupe: type, origine: 'achat' }] };
}

// --- Boutique ------------------------------------------------------------------
//
// Les Couronnes s'achètent en argent réel et se dépensent ici. Tout ce qui
// touche à l'argent réel demande une preuve dont `valide` vaut exactement
// true — ce sera la réponse du serveur, qui aura vérifié l'achat auprès du
// magasin d'applications. Dépenser des Couronnes n'en demande pas : le profil
// les a, ou ne les a pas. Les heures sont en secondes, données par l'appelant.

const HEURE = 3600;

/** Le numéro d'une transaction du magasin d'applications, tel qu'il se retient. */
function transactionLisible(t) { return typeof t === 'string' && t.length > 0 && t.length <= 128; }
/**
 * Une preuve d'achat en argent réel recevable : `valide` vaut exactement true,
 * et elle porte le numéro de sa `transaction`. Sans numéro, rien : c'est lui
 * qui empêche de livrer deux fois le même achat quand le magasin le représente.
 */
const preuveRecevable = (preuve) => estObjet(preuve) && preuve.valide === true && transactionLisible(preuve.transaction);
/** Retient qu'une transaction est livrée (les dernières seulement : voir boutique.transactions). */
function retenirTransaction(p, transaction) {
  p.boutique.transactions = [...p.boutique.transactions, transaction].slice(-R.boutique.transactions);
}

/** Ajoute des Couronnes au profil et le dit. */
function crediter(p, couronnes, origine, evenements) {
  if (!(couronnes > 0)) return;
  p.couronnes += couronnes;
  evenements.push({ type: 'couronnes', variation: couronnes, origine, total: p.couronnes });
}

/** Une ligue atteinte pour la première fois ouvre l'offre sur la troupe de la suivante, si elle reste à débloquer. */
function ouvrirOffreDeLigue(p, instant, evenements) {
  if (!estNombre(instant)) return;
  const troupe = AVANCEES.find((type) => R.troupes[type].gratuite.ligue === p.ligue + 1 && R.troupes[type].prix);
  if (!troupe || p.debloquees[troupe]) return;
  p.boutique.offreLigue = { troupe, jusqua: instant + R.boutique.offres.ligue.heures * HEURE };
  evenements.push({ type: 'offreOuverte', offre: 'ligue', troupe, jusqua: p.boutique.offreLigue.jusqua });
}

/** La première partie comptée ouvre l'offre de bienvenue, une fois pour toutes. */
function ouvrirOffreDeBienvenue(p, instant, evenements) {
  if (!estNombre(instant) || p.boutique.bienvenueJusqua > 0 || p.boutique.bienvenuePrise) return;
  p.boutique.bienvenueJusqua = instant + R.boutique.offres.bienvenue.heures * HEURE;
  evenements.push({ type: 'offreOuverte', offre: 'bienvenue', jusqua: p.boutique.bienvenueJusqua });
}

/** L'offre de ligue de ce profil si elle court encore à cette heure, sinon null. */
function offreDeLigue(p, maintenant) {
  const offre = p.boutique.offreLigue;
  if (!offre || p.debloquees[offre.troupe] || !estNombre(maintenant) || maintenant >= offre.jusqua) return null;
  return offre;
}

/** Les troupes avancées qui restent à débloquer et que la boutique vend. */
const aVendre = (p) => AVANCEES.filter((type) => !p.debloquees[type] && R.troupes[type].prix > 0);

// Le change : deux monnaies, deux prix (voir boutique.change). Les Couronnes s'achètent, les Éclats se
// gagnent en jouant ; tout article se paie dans l'une ou dans l'autre.

/** Un prix en Couronnes, dit en Éclats. */
export function enEclats(couronnes) { return couronnes * R.boutique.change; }

/** Un prix en Éclats, dit en Couronnes : arrondi à la Couronne du dessus, jamais moins d'une. */
export function enCouronnes(eclats) { return Math.max(1, Math.ceil(eclats / R.boutique.change)); }

/** Les deux prix d'un article, à partir du sien (`prix`, dans sa monnaie `origine`). */
function deuxPrix(prix, origine) {
  return origine === 'couronnes' ? { couronnes: prix, eclats: enEclats(prix) } : { couronnes: enCouronnes(prix), eclats: prix };
}

/**
 * Fait payer un article. `prix` est le sien, dans sa monnaie `origine` ; `monnaie` est celle que le joueur
 * choisit ('couronnes' ou 'eclats' — à défaut, celle de l'article). Rien n'est retiré s'il manque de quoi :
 * `{ erreur: 'fonds', manque }` (et `monnaie`, si ce n'est pas celle de l'article). Sinon la somme part, et l'on reçoit `{ monnaie, paye, evenement }`.
 */
function payer(p, prix, origine, monnaie, motif) {
  const choisie = monnaie === 'couronnes' || monnaie === 'eclats' ? monnaie : origine;
  const du = deuxPrix(prix, origine)[choisie];
  // (Dans la monnaie de l'article, le refus se dit comme avant ; dans l'autre, il la nomme.)
  if (p[choisie] < du) return { erreur: 'fonds', manque: du - p[choisie], ...(choisie !== origine ? { monnaie: choisie } : {}) };
  p[choisie] -= du;
  return { monnaie: choisie, paye: du, autre: choisie !== origine, evenement: { type: choisie, variation: -du, origine: motif, total: p[choisie] } };
}

/** Ce que le journal retient d'un paiement fait dans l'autre monnaie que celle de l'article (rien sinon). */
const payeAutrement = (paiement) => (paiement.autre ? { payeEn: paiement.monnaie, paye: paiement.paye } : {});

/**
 * Le prix d'une troupe en Couronnes, à cette heure : son prix, ou le prix de
 * l'offre de ligue si elle porte sur elle. null si elle ne se vend pas.
 */
export function prixDeTroupe(profil, type, maintenant) {
  if (typeof type !== 'string' || !AVANCEES.includes(type) || !(R.troupes[type].prix > 0)) return null;
  const p = migrerProfil(profil);
  const plein = R.troupes[type].prix;
  const offre = offreDeLigue(p, maintenant);
  return offre && offre.troupe === type ? Math.round(plein * R.boutique.offres.ligue.part / 100) : plein;
}

/** Le lot « Toutes les troupes » : ce qui reste, son prix et la somme qu'il remplace ; null s'il en reste trop peu. */
function lotDeTroupes(p) {
  const { part, arrondi, minimum } = R.boutique.toutesLesTroupes;
  const troupes = aVendre(p);
  if (troupes.length < minimum) return null;
  const prixPlein = troupes.reduce((somme, type) => somme + R.troupes[type].prix, 0);
  return { troupes, prixPlein, prix: Math.round(prixPlein * part / 100 / arrondi) * arrondi };
}

/**
 * Ce que la boutique montre à ce profil, à cette heure (secondes) :
 *   couronnes : son porte-monnaie ;
 *   troupes   : chaque troupe avancée — `debloquee` (son origine), sinon son
 *               `prix`, son `prixPlein`, et `offre: true` quand l'offre de
 *               ligue porte sur elle ;
 *   lotTroupes: tout ce qui reste, moins cher que pièce par pièce — ou null ;
 *   offres    : celles qui courent, avec leur fin (`jusqua`) et ce qu'il en
 *               `reste` — « ligue » se paie en Couronnes, « bienvenue » en
 *               argent réel (`disponible` dit si on peut l'acheter ici) ;
 *   lots      : les lots de Couronnes, et s'ils sont `disponible`s ;
 *   essai     : le porte-monnaie d'essai, ou null ;
 *   eclats    : sa monnaie gratuite ;
 *   atelier   : les pièces vendues une à une, en Éclats (les teintures) —
 *               leur `prix`, et `possedee` ;
 *   coffres   : les coffres surprise, leur prix et leurs chances (voir coffresSurprise) ;
 *   selection : les emblèmes du jour (`jour`, « AAAA-MM-JJ »), en Éclats —
 *               chacun son `prix` et son `prixPlein` ; `selectionPrise` : ceux
 *               déjà achetés à prix réduit ce jour-là ;
 *   collections : celles qui se vendent entières, en Couronnes — leur `prix`,
 *               leurs `pieces`, celles qui lui manquent (`manquantes`) ;
 *   passe     : celui de la saison en cours — son `prix`, et s'il est `pris`.
 */
export function catalogueBoutique(profil, maintenant, jour) {
  const p = migrerProfil(profil);
  const t = estNombre(maintenant) ? maintenant : null;
  const offre = offreDeLigue(p, t);
  const reel = R.boutique.argentReel === true;
  const offres = [];
  if (offre) {
    offres.push({ id: 'ligue', troupe: offre.troupe, prix: prixDeTroupe(p, offre.troupe, t), prixPlein: R.troupes[offre.troupe].prix, jusqua: offre.jusqua, reste: offre.jusqua - t });
  }
  const b = R.boutique.offres.bienvenue;
  if (t !== null && !p.boutique.bienvenuePrise && p.boutique.bienvenueJusqua > t) {
    offres.push({ id: 'bienvenue', prixCentimes: b.prixCentimes, troupes: b.troupes.filter((type) => !p.debloquees[type]), couronnes: b.couronnes,
      pieces: (b.pieces || []).filter((id) => existePiece(id) && !p.pieces.includes(id)),
      jusqua: p.boutique.bienvenueJusqua, reste: p.boutique.bienvenueJusqua - t, disponible: reel });
  }
  return {
    couronnes: p.couronnes,
    troupes: AVANCEES.filter((type) => R.troupes[type].prix > 0).map((type) => (p.debloquees[type]
      ? { type, debloquee: p.debloquees[type] }
      : { type, debloquee: null, prix: prixDeTroupe(p, type, t), prixEclats: enEclats(prixDeTroupe(p, type, t)), prixPlein: R.troupes[type].prix, offre: !!offre && offre.troupe === type })),
    lotTroupes: ((lot) => (lot ? { ...lot, prixEclats: enEclats(lot.prix) } : null))(lotDeTroupes(p)),
    offres,
    lots: R.boutique.lots.map((lot) => ({ ...lot, disponible: reel })),
    essai: R.boutique.essai ? { couronnes: R.boutique.essai.couronnes } : null,
    eclats: p.eclats,
    coffres: coffresSurprise(),
    selection: selectionDuJour(p, jour).map((id) => ({ piece: id, prix: prixDePiece(p, id, jour), prixCouronnes: enCouronnes(prixDePiece(p, id, jour)), prixPlein: R.collections.eclats.prix[PIECES[id].rarete] })),
    selectionPrise: p.selection.jour === jour ? p.selection.achats : 0,
    atelier: DE_L_ATELIER.filter((id) => possede(R.collections.atelier, id)).map((id) => ({ piece: id, prix: R.collections.atelier[id], prixCouronnes: enCouronnes(R.collections.atelier[id]), possedee: p.pieces.includes(id) })),
    collections: COLLECTIONS.map((c) => lotDeCollection(p, c.id)).filter(Boolean),
    passe: { saison: p.saison, prix: R.saisons.passe.prix, prixEclats: enEclats(R.saisons.passe.prix), pris: p.route.passe },
    change: R.boutique.change,
  };
}

/**
 * Achète une troupe avancée avec des Couronnes, au prix de cette heure.
 * Renvoie `{ profil, evenements }` (couronnes, troupeDebloquee), ou `{ erreur }` :
 * 'inconnue', 'pasEnVente', 'dejaDebloquee', 'fonds' (avec `manque`).
 */
export function acheterTroupe(profil, type, maintenant, monnaie) {
  if (typeof type !== 'string' || !possede(R.troupes, type) || R.troupes[type].aVenir) return { erreur: 'inconnue' };
  if (!AVANCEES.includes(type) || !(R.troupes[type].prix > 0)) return { erreur: 'pasEnVente' };
  const p = migrerProfil(profil);
  if (p.debloquees[type]) return { erreur: 'dejaDebloquee' };
  const prix = prixDeTroupe(p, type, maintenant);
  const paiement = payer(p, prix, 'couronnes', monnaie, 'troupe');
  if (paiement.erreur) return paiement;
  p.debloquees[type] = 'achat';
  if (p.boutique.offreLigue && p.boutique.offreLigue.troupe === type) p.boutique.offreLigue = null;
  noter(p, { op: 'boutique', article: 'troupe', troupe: type, prix, ...payeAutrement(paiement) });
  return { profil: p, evenements: [
    paiement.evenement,
    { type: 'troupeDebloquee', troupe: type, origine: 'achat' },
  ] };
}

/**
 * Achète d'un coup toutes les troupes qui restent, au prix du lot.
 * Renvoie `{ profil, evenements }`, ou `{ erreur }` : 'pasEnVente' (il en reste trop peu), 'fonds' (avec `manque`).
 */
export function acheterToutesLesTroupes(profil, monnaie) {
  const p = migrerProfil(profil);
  const lot = lotDeTroupes(p);
  if (!lot) return { erreur: 'pasEnVente' };
  const paiement = payer(p, lot.prix, 'couronnes', monnaie, 'lotTroupes');
  if (paiement.erreur) return paiement;
  const evenements = [paiement.evenement];
  for (const type of lot.troupes) {
    p.debloquees[type] = 'achat';
    evenements.push({ type: 'troupeDebloquee', troupe: type, origine: 'achat' });
  }
  p.boutique.offreLigue = null;
  noter(p, { op: 'boutique', article: 'lotTroupes', troupes: lot.troupes.length, prix: lot.prix, ...payeAutrement(paiement) });
  return { profil: p, evenements };
}

/**
 * Le porte-monnaie d'essai : ajoute les Couronnes d'essai, tant que les
 * réglages le permettent (voir boutique.essai). `{ erreur: 'ferme' }` sinon.
 */
export function prendreCouronnesDEssai(profil) {
  if (!R.boutique.essai || !(R.boutique.essai.couronnes > 0)) return { erreur: 'ferme' };
  const p = migrerProfil(profil);
  const evenements = [];
  crediter(p, R.boutique.essai.couronnes, 'essai', evenements);
  noter(p, { op: 'boutique', article: 'essai', couronnes: R.boutique.essai.couronnes });
  return { profil: p, evenements };
}

/**
 * Crédite un lot de Couronnes acheté en argent réel. N'accorde rien sans une
 * preuve recevable qui nomme ce lot, et jamais deux fois pour la même
 * transaction. `{ erreur }` : 'inconnu', 'preuve', 'dejaCredite'.
 */
export function crediterLot(profil, lotId, preuve) {
  const lot = R.boutique.lots.find((l) => l.id === lotId);
  if (!lot) return { erreur: 'inconnu' };
  if (!preuveRecevable(preuve) || preuve.lot !== lotId) return { erreur: 'preuve' };
  const p = migrerProfil(profil);
  if (p.boutique.transactions.includes(preuve.transaction)) return { erreur: 'dejaCredite' };
  const evenements = [];
  crediter(p, lot.couronnes, 'lot', evenements);
  retenirTransaction(p, preuve.transaction);
  noter(p, { op: 'boutique', article: 'lot', lot: lotId, couronnes: lot.couronnes });
  return { profil: p, evenements };
}

/**
 * Donne l'offre de bienvenue achetée en argent réel : ses troupes (celles qui
 * restent à débloquer) et ses Couronnes. Une seule fois, sur preuve recevable.
 *
 * Ce qui est payé est dû : la fin de l'offre ferme sa vitrine (voir
 * catalogueBoutique), pas sa livraison. Un achat que le magasin ne confirme
 * qu'après coup (accord parental, paiement différé) est livré quand même.
 *
 * Une preuve de `restauration` (l'achat retrouvé après une réinstallation, ou
 * sur un autre appareil) rend la même chose, Couronnes comprises : le profil
 * qui les avait reçues, et ce qu'elles avaient payé, n'existe plus ici.
 *
 * `{ erreur }` : 'preuve', 'dejaCredite' (cette transaction est déjà livrée),
 * 'fermee' (l'offre a déjà été prise).
 */
export function prendreOffreDeBienvenue(profil, preuve) {
  if (!preuveRecevable(preuve) || preuve.offre !== 'bienvenue') return { erreur: 'preuve' };
  const p = migrerProfil(profil);
  if (p.boutique.transactions.includes(preuve.transaction)) return { erreur: 'dejaCredite' };
  if (p.boutique.bienvenuePrise) return { erreur: 'fermee' };
  const b = R.boutique.offres.bienvenue;
  const evenements = [];
  p.boutique.bienvenuePrise = true;
  for (const type of b.troupes) {
    if (!AVANCEES.includes(type) || p.debloquees[type]) continue;
    p.debloquees[type] = 'achat';
    evenements.push({ type: 'troupeDebloquee', troupe: type, origine: 'achat' });
  }
  crediter(p, b.couronnes, 'bienvenue', evenements);
  // Ses pièces à elle : de l'apparence qui ne vient de nulle part ailleurs. (Déjà là — un achat restauré — : rien à
  // redonner, et surtout pas d'Éclats à la place.)
  for (const id of b.pieces || []) if (!p.pieces.includes(id)) donnerPiece(p, id, 'bienvenue', evenements);
  retenirTransaction(p, preuve.transaction);
  noter(p, { op: 'boutique', article: 'bienvenue', ...(preuve.restauration === true ? { restauration: true } : {}) });
  return { profil: p, evenements };
}

// --- Collections et blason -------------------------------------------------------
//
// Deux monnaies. Les Couronnes s'achètent ; les Éclats se gagnent en jouant
// (les coffres, les emblèmes en double, la route de saison) et n'achètent
// que de l'apparence. Une pièce de collection ne change rien à une partie.

/** Ajoute des Éclats au profil et le dit. */
function donnerEclats(p, eclats, origine, evenements) {
  if (!(eclats > 0)) return;
  p.eclats += eclats;
  evenements.push({ type: 'eclats', variation: eclats, origine, total: p.eclats });
}

/**
 * Donne une pièce de collection. Déjà possédée, elle devient des Éclats (selon
 * sa rareté) : renvoie alors false. Le tout premier emblème reçu se porte
 * d'office. Une pièce de plus peut en amener d'autres : celles que sa
 * collection donne à qui avance (voir completer).
 */
function donnerPiece(p, id, origine, evenements) {
  const piece = PIECES[id];
  if (!piece) return false;
  if (p.pieces.includes(id)) {
    const eclats = R.collections.eclats.doublon[piece.rarete] || 0;
    p.eclats += eclats;
    evenements.push({ type: 'piece', piece: id, origine, doublon: true, eclats });
    return false;
  }
  // (Le tout premier emblème se porte d'office ; ensuite, « aucun » est un choix qu'on respecte.)
  const premier = piece.genre === 'embleme' && !p.blason.embleme && !p.pieces.some((x) => PIECES[x].genre === 'embleme');
  p.pieces.push(id);
  if (premier) p.blason.embleme = id;
  evenements.push({ type: 'piece', piece: id, origine, doublon: false, eclats: 0 });
  completer(p, piece.collection, evenements);
  return true;
}

/** Les pièces qu'une collection des coffres doit à qui a réuni assez de ses emblèmes : grade, bannière, cadre, épithète. */
function completer(p, collectionId, evenements) {
  const c = collectionDuJeu(collectionId);
  if (!c || c.source !== 'coffres') return;
  const reunis = c.emblemes.filter((id) => p.pieces.includes(id)).length;
  for (const court of Object.keys(R.collections.paliers)) {
    const id = pieceDe(c.id, court);
    if (!id || reunis < R.collections.paliers[court] || p.pieces.includes(id)) continue;
    p.pieces.push(id);
    evenements.push({ type: 'piece', piece: id, origine: 'collection', doublon: false, eclats: 0 });
  }
}

/**
 * Les cadeaux d'une récompense de ligue, en identifiants de pièces : ceux
 * qu'elle nomme (`piece`), et ceux de la collection de la saison `numero`
 * (`saison` : « etendard », « champion »).
 */
function cadeauxDeLigue(recompense, numero) {
  const ids = [];
  for (const cadeau of (recompense && recompense.cadeaux) || []) {
    const id = cadeau.piece || (cadeau.saison && Number.isInteger(numero) ? pieceDe(themeDeSaison(numero), cadeau.saison) : null);
    if (existePiece(id)) ids.push(id);
  }
  return ids;
}

/** Ce qu'un profil aurait dû recevoir et n'a pas : les cadeaux des promotions déjà passées, les pièces d'une collection déjà avancée. */
function rattraperLesPieces(p, evenements) {
  for (const numero of p.promotions) {
    for (const id of cadeauxDeLigue(R.ligues[numero - 1].promotion)) {
      if (!p.pieces.includes(id)) donnerPiece(p, id, 'ligue', evenements);
    }
  }
  for (const c of COLLECTIONS) completer(p, c.id, evenements);
}

/** Où en est une collection pour ce profil : `reunis` emblèmes sur `total`, et `complete`. null si elle n'existe pas. */
export function avancementDe(profil, collectionId) {
  const c = collectionDuJeu(collectionId);
  if (!c) return null;
  const p = migrerProfil(profil);
  const reunis = c.emblemes.filter((id) => p.pieces.includes(id)).length;
  const pieces = c.pieces.filter((id) => p.pieces.includes(id)).length;
  return { reunis, total: c.emblemes.length, pieces, toutes: c.pieces.length, complete: pieces === c.pieces.length };
}

/** Le titre que porte ce profil : son grade, puis son épithète s'il en a une — « Dompteur du Banquet ». */
export function titreDe(profil) {
  const b = migrerProfil(profil).blason;
  // (L'ordre des deux mots est affaire de langue : voir composerTitre.)
  return composerTitre(PIECES[b.grade].nom, b.epithete ? PIECES[b.epithete].nom : null);
}

/**
 * Porte une pièce possédée à la place de celle du même genre (`embleme`,
 * `cadre`, `banniere`, `grade`, `epithete`, `teinture`) ; `null` retire
 * l'emblème, l'épithète ou la teinture. Renvoie `{ profil, evenements }` (blason), ou `{ erreur }` :
 * 'genre', 'obligatoire', 'pasPossedee'.
 */
export function equiper(profil, genre, id) {
  if (!GENRES.includes(genre)) return { erreur: 'genre' };
  const p = migrerProfil(profil);
  if (id === null) {
    if (!FACULTATIVES.includes(genre)) return { erreur: 'obligatoire' };
  } else {
    if (!existePiece(id) || PIECES[id].genre !== genre) return { erreur: 'genre' };
    if (!p.pieces.includes(id)) return { erreur: 'pasPossedee' };
  }
  p.blason[genre] = id;
  // (Une opération comme les autres : c'est ce compteur qui dit au second rangement qu'il y a du neuf.)
  noter(p, { op: 'blason', genre, piece: id });
  return { profil: p, evenements: [{ type: 'blason', genre, piece: id }] };
}

/** Le rang que le jour donne à une pièce dans la sélection : un nombre de [0, 1) qui ne dépend que du jour et d'elle. */
const rangDuJourPour = (jour, id) => aleaDeGraine(`selection|${jour}|${id}`)();

/** Ce que ce profil peut encore acheter à prix réduit ce jour-là : `selection.nombre`, moins ce qu'il y a déjà pris. */
function resteDeLaSelection(p, jour) {
  return R.collections.eclats.selection.nombre - (p.selection.jour === jour ? p.selection.achats : 0);
}

/**
 * La sélection du jour : parmi les emblèmes des coffres qui manquent à ce
 * profil, ceux que ce jour met en avant, à prix réduit. La même pour tous ceux
 * à qui il manque les mêmes ; vide sans jour lisible, ou quand il ne manque
 * rien. Un emblème acheté n'est pas remplacé : `selection.nombre` par jour,
 * pas un de plus — sans quoi tout s'achèterait à prix réduit le même jour.
 */
function selectionDuJour(p, jour) {
  if (rangDuJour(jour) === null) return [];
  return DANS_LES_COFFRES.filter((id) => !p.pieces.includes(id))
    .map((id) => [rangDuJourPour(jour, id), id])
    .sort((a, b) => a[0] - b[0] || (a[1] < b[1] ? -1 : 1))
    .slice(0, Math.max(0, resteDeLaSelection(p, jour)))
    .map(([, id]) => id);
}

/**
 * Le prix d'une pièce en Éclats, ce jour-là. Un emblème des coffres : son
 * prix selon sa rareté, réduit s'il est dans la sélection du jour. Une pièce
 * de l'atelier (une teinture) : son prix fixe. null si elle ne se vend pas, ou
 * qu'on l'a déjà.
 */
export function prixDePiece(profil, id, jour) {
  const fixe = DE_L_ATELIER.includes(id) && possede(R.collections.atelier, id) ? R.collections.atelier[id] : null;
  if (fixe === null && !DANS_LES_COFFRES.includes(id)) return null;
  const p = migrerProfil(profil);
  if (p.pieces.includes(id)) return null;
  if (fixe !== null) return fixe;
  const plein = R.collections.eclats.prix[PIECES[id].rarete];
  return selectionDuJour(p, jour).includes(id) ? Math.round(plein * R.collections.eclats.selection.part / 100) : plein;
}

/**
 * Achète une pièce choisie (un emblème des coffres, une teinture de
 * l'atelier) avec des Éclats, au prix de ce jour. Renvoie
 * `{ profil, evenements }` (eclats, piece — et les pièces que sa collection
 * donne alors), ou `{ erreur }` : 'pasEnVente', 'fonds' (avec `manque`).
 */
export function acheterPiece(profil, id, jour, monnaie) {
  const p = migrerProfil(profil);
  const prix = prixDePiece(p, id, jour);
  if (prix === null) return { erreur: 'pasEnVente' };
  // (On regarde d'abord si la somme y est : rien ne bouge, pas même la sélection du jour, tant qu'elle manque.)
  const dans = monnaie === 'couronnes' ? 'couronnes' : 'eclats';
  const du = deuxPrix(prix, 'eclats')[dans];
  if (p[dans] < du) return { erreur: 'fonds', manque: du - p[dans], ...(dans !== 'eclats' ? { monnaie: dans } : {}) };
  // (Pris dans la sélection du jour : un de moins à prix réduit aujourd'hui.)
  if (selectionDuJour(p, jour).includes(id)) p.selection = { jour, achats: (p.selection.jour === jour ? p.selection.achats : 0) + 1 };
  const paiement = payer(p, prix, 'eclats', monnaie, 'piece');
  const evenements = [paiement.evenement];
  donnerPiece(p, id, 'achat', evenements);
  noter(p, { op: 'boutique', article: 'piece', piece: id, eclats: prix, ...payeAutrement(paiement) });
  return { profil: p, evenements };
}

/** Une collection vendue entière : son prix, ses pièces, et celles que ce profil n'a pas encore. null si elle ne se vend pas. */
function lotDeCollection(p, collectionId) {
  const c = collectionDuJeu(collectionId);
  const lot = c && c.source === 'boutique' && possede(R.collections.lots, c.id) ? R.collections.lots[c.id] : null;
  if (!lot) return null;
  return { collection: c.id, prix: lot.prix, prixEclats: enEclats(lot.prix), pieces: [...c.pieces], manquantes: c.pieces.filter((id) => !p.pieces.includes(id)) };
}

/**
 * Achète une collection de la boutique avec des Couronnes : toutes ses pièces,
 * d'un coup. Renvoie `{ profil, evenements }`, ou `{ erreur }` : 'pasEnVente',
 * 'dejaPossedee', 'fonds' (avec `manque`).
 */
export function acheterCollection(profil, collectionId, monnaie) {
  const p = migrerProfil(profil);
  const lot = lotDeCollection(p, collectionId);
  if (!lot) return { erreur: 'pasEnVente' };
  if (lot.manquantes.length === 0) return { erreur: 'dejaPossedee' };
  const paiement = payer(p, lot.prix, 'couronnes', monnaie, 'collection');
  if (paiement.erreur) return paiement;
  const evenements = [paiement.evenement];
  for (const id of lot.manquantes) donnerPiece(p, id, 'achat', evenements);
  noter(p, { op: 'boutique', article: 'collection', collection: lot.collection, prix: lot.prix, ...payeAutrement(paiement) });
  return { profil: p, evenements };
}

// --- Saisons : le calendrier, la route, le Passe ----------------------------------
//
// Une saison par mois de calendrier. Chaque partie classée comptée rapporte
// des points ; tous les `pointsParPalier`, un palier de la route s'ouvre sur
// les deux voies. La voie gratuite se prend toujours, celle du Passe quand on
// l'a acheté — à n'importe quel moment de la saison : les paliers déjà
// atteints se prennent alors d'un coup.

const FORME_DU_MOIS = /^(\d{4})-(\d{2})$/;
const moisDe = (annee, mois) => annee * 12 + mois - 1;

/** Le numéro de la saison d'un jour « AAAA-MM-JJ » : 1 pour le mois `saisons.premiere` (et avant), un de plus chaque mois. null si le jour est illisible. */
export function saisonDuJour(jour) {
  if (rangDuJour(jour) === null) return null;
  const premiere = FORME_DU_MOIS.exec(R.saisons.premiere);
  const ecart = moisDe(Number(jour.slice(0, 4)), Number(jour.slice(5, 7))) - moisDe(Number(premiere[1]), Number(premiere[2]));
  return Math.max(1, ecart + 1);
}

/** La collection d'une saison : les thèmes dans l'ordre, puis on recommence. */
export function themeDeSaison(numero) {
  const themes = R.saisons.themes;
  return themes[(entier(numero, 1, GRAND, 1) - 1) % themes.length];
}

/** Les jours qu'il reste à la saison, celui-ci compris ; null si le jour est illisible. */
export function joursRestants(jour) {
  const rang = rangDuJour(jour);
  if (rang === null) return null;
  const annee = Number(jour.slice(0, 4)), mois = Number(jour.slice(5, 7));
  const deux = (n) => String(n).padStart(2, '0');
  const suivant = mois === 12 ? `${annee + 1}-01-01` : `${annee}-${deux(mois + 1)}-01`;
  return rangDuJour(suivant) - rang;
}

/** Le dernier palier que ces points ouvrent. */
const palierAtteint = (points) => Math.min(R.saisons.paliers, Math.floor(points / R.saisons.pointsParPalier));

/**
 * La récompense d'un palier, sur une voie, pour la saison `numero` :
 *   { genre: 'coffre', coffre } · { genre: 'couronnes', couronnes } ·
 *   { genre: 'eclats', eclats } · { genre: 'piece', piece }
 * null si le palier n'existe pas.
 */
export function recompenseDePalier(numero, voie, palier) {
  const ligne = Number.isInteger(palier) ? R.saisons.route[palier - 1] : null;
  const brute = ligne && VOIES.includes(voie) ? ligne[voie] : null;
  if (!brute) return null;
  if (brute.coffre) return { genre: 'coffre', coffre: brute.coffre };
  if (brute.couronnes) return { genre: 'couronnes', couronnes: brute.couronnes };
  if (brute.eclats) return { genre: 'eclats', eclats: brute.eclats };
  const theme = collectionDuJeu(themeDeSaison(numero));
  const id = Number.isInteger(brute.embleme) ? theme.emblemes[brute.embleme] : pieceDe(theme.id, brute.piece);
  return existePiece(id) ? { genre: 'piece', piece: id } : null;
}

/** Prend un palier : le marque, et donne sa récompense. */
function prendre(p, voie, palier, evenements) {
  p.route.pris[voie].push(palier);
  p.route.pris[voie].sort((a, b) => a - b);
  const r = recompenseDePalier(p.saison, voie, palier);
  evenements.push({ type: 'palierPris', saison: p.saison, voie, palier, recompense: r });
  if (!r) return;
  if (r.genre === 'coffre') donnerCoffre(p, r.coffre, 'route', evenements);
  else if (r.genre === 'couronnes') crediter(p, r.couronnes, 'route', evenements);
  else if (r.genre === 'eclats') donnerEclats(p, r.eclats, 'route', evenements);
  else donnerPiece(p, r.piece, 'route', evenements);
}

/** Les paliers atteints et pas encore pris, voie par voie (celle du Passe seulement si on l'a). */
function dus(p) {
  const atteint = palierAtteint(p.route.points);
  const liste = [];
  for (let palier = 1; palier <= atteint; palier++) {
    for (const voie of VOIES) {
      if (voie === 'passe' && !p.route.passe) continue;
      if (!p.route.pris[voie].includes(palier)) liste.push({ voie, palier });
    }
  }
  return liste;
}

function prendreCeQuiEstDu(p, evenements) {
  const liste = dus(p);
  for (const { voie, palier } of liste) prendre(p, voie, palier, evenements);
  return liste.length;
}

/** Les points de saison d'une partie classée comptée. */
function compterLaSaison(p, issue, evenements) {
  const s = R.saisons.points;
  let points = s.partie;
  let premiere = false;
  if (issue === 'victoire') {
    points += s.victoire;
    premiere = p.jour.victoires === 0;
    if (premiere) points += s.premiereVictoireDuJour;
    p.jour.victoires++;
  }
  const facteur = facteurDesPoints(p);
  const r = avancerSurLaRoute(p, points * facteur);
  evenements.push({ type: 'pointsDeSaison', variation: r.gagnes, total: p.route.points, palier: r.palier, paliersGagnes: r.paliersGagnes, premiereVictoireDuJour: premiere, ...(facteur > 1 ? { facteur } : {}) });
}

/**
 * Par combien comptent les points de saison aujourd'hui : pendant ses premiers jours (R.saisons.premiersJours),
 * un nouveau joueur les gagne en double.
 */
function facteurDesPoints(p) {
  const premier = rangDuJour(p.premierJour), aujourdhui = rangDuJour(p.jour.date);
  const { jours, facteur } = R.saisons.premiersJours;
  return premier !== null && aujourdhui !== null && aujourdhui >= premier && aujourdhui - premier < jours ? facteur : 1;
}

/** Ajoute des points à la route de la saison, sans dépasser son bout : ce qui a été ajouté, le palier atteint, les paliers franchis. */
function avancerSurLaRoute(p, points) {
  const avant = palierAtteint(p.route.points);
  const plein = R.saisons.paliers * R.saisons.pointsParPalier;
  const gagnes = Math.max(0, Math.min(points, plein - p.route.points));
  p.route.points += gagnes;
  const palier = palierAtteint(p.route.points);
  return { gagnes, palier, paliersGagnes: palier - avant };
}

// --- Les objectifs ------------------------------------------------------------------

/** Les deux objectifs d'un jour — un facile, un moins — tirés de sa date : les mêmes pour tous, sans serveur. */
export function objectifsDuJour(jour) {
  const rang = rangDuJour(jour);
  if (rang === null) return [];
  const { faciles, moyens } = R.objectifs, pgcd = (a, b) => (b ? pgcd(b, a % b) : a);
  // Les deux listes tournent ensemble : le même facile reviendrait toujours avec le même moyen si leurs longueurs ont un diviseur commun (4 et 12).
  // On décale donc d'un cran à chaque tour complet : toutes les paires passent.
  const tour = Math.floor(rang / (faciles.length * moyens.length / pgcd(faciles.length, moyens.length)));
  return [faciles[(((rang + tour) % faciles.length) + faciles.length) % faciles.length], moyens[((rang % moyens.length) + moyens.length) % moyens.length]];
}

/** L'objectif de la semaine où tombe ce jour (elle court du lundi au dimanche, comme le coffre d'or). */
export function objectifDeLaSemaine(jour) {
  if (rangDuJour(jour) === null) return null;
  const liste = R.objectifs.semaine, numero = semaineDe(jour);
  return liste[((numero % liste.length) + liste.length) % liste.length];
}

/** Cette partie atteint-elle l'objectif ? `faits` : ce que le joueur y a fait (voir appliquerResultat). */
function objectifAtteint(objectif, issue, faits) {
  const n = (cle) => (estNombre(faits[cle]) && faits[cle] > 0 ? faits[cle] : 0);
  const gagnee = issue === 'victoire';
  switch (objectif.genre) {
    case 'jouer': return true;
    case 'gagner': return gagnee && (!objectif.civ || faits.civ === objectif.civ);
    case 'former': return n('formees') >= objectif.seuil;
    case 'abattre': return n('abattus') >= objectif.seuil;
    case 'batir': return n('baties') >= objectif.seuil;
    case 'pertes': return gagnee && estNombre(faits.perdues) && faits.perdues < objectif.seuil;
    default: return false;
  }
}

/**
 * Ce que cette partie change aux objectifs : ceux du jour qu'elle atteint, l'avance de celui de la semaine.
 * Chacun paie en points de saison, une fois, et le dit par un événement « objectif ».
 */
function compterLesObjectifs(p, issue, partie, evenements) {
  const jour = p.jour.date;
  if (!jour) return;
  const faits = estObjet(partie.faits) ? partie.faits : {};
  const facteur = facteurDesPoints(p);
  const payer = (portee, objectif, points) => {
    const r = avancerSurLaRoute(p, points * facteur);
    evenements.push({ type: 'objectif', portee, objectif: objectif.id, points: r.gagnes, total: p.route.points, palier: r.palier, paliersGagnes: r.paliersGagnes });
  };
  if (p.objectifs.jour !== jour) { p.objectifs.jour = jour; p.objectifs.faits = []; }
  for (const objectif of objectifsDuJour(jour)) {
    if (p.objectifs.faits.includes(objectif.id) || !objectifAtteint(objectif, issue, faits)) continue;
    p.objectifs.faits.push(objectif.id);
    payer('jour', objectif, R.objectifs.points.jour);
  }
  const numero = semaineDe(jour);
  if (p.objectifs.semaine.numero !== numero) p.objectifs.semaine = { numero, avance: 0, vus: [], fait: false };
  const hebdo = objectifDeLaSemaine(jour), s = p.objectifs.semaine;
  if (!hebdo || s.fait) return;
  if (hebdo.genre === 'victoires' && issue === 'victoire') s.avance++;
  else if (hebdo.genre === 'jours') s.avance = p.semaine.numero === numero ? p.semaine.jours : 0;
  else if (hebdo.genre === 'peuples' && issue === 'victoire' && nomCourt(faits.civ) && !s.vus.includes(faits.civ)) { s.vus.push(faits.civ); s.avance = s.vus.length; }
  if (s.avance >= hebdo.seuil) { s.fait = true; payer('semaine', hebdo, R.objectifs.points.semaine); }
}

/**
 * Où en sont les objectifs à cette date : ceux du jour (`fait` ou non, et ce qu'ils rapportent), celui de la
 * semaine avec son `avance`, et le compteur de jours joués.
 */
export function etatDesObjectifs(profil, jour) {
  const p = migrerProfil(profil);
  const duJour = objectifsDuJour(jour).map((o) => ({ ...o, points: R.objectifs.points.jour, fait: p.objectifs.jour === jour && p.objectifs.faits.includes(o.id) }));
  const hebdo = objectifDeLaSemaine(jour);
  const cetteSemaine = !!hebdo && p.objectifs.semaine.numero === semaineDe(jour);
  const semaine = hebdo ? {
    ...hebdo, points: R.objectifs.points.semaine, fait: cetteSemaine && p.objectifs.semaine.fait,
    avance: cetteSemaine ? Math.min(hebdo.seuil, p.objectifs.semaine.avance) : 0,
  } : null;
  return { duJour, semaine, joursJoues: p.joursJoues };
}

// --- Les défis et les scénarios ------------------------------------------------------

/** Combien d'étoiles dans ce nombre (une par bit). */
export function nombreDEtoiles(acquis) {
  let n = 0;
  for (let bit = 1; bit <= TOUTES_LES_ETOILES; bit <<= 1) if (acquis & bit) n++;
  return n;
}

/** Les étoiles d'un nombre, but par but : [vrai, faux, vrai]. */
export function etoilesAcquises(acquis) {
  return [1, 2, 4].map((bit) => (acquis & bit) !== 0);
}

/**
 * Où en est un scénario pour ce joueur : `acquis` (ses étoiles, but par but), `etoiles` (leur nombre),
 * `record` (0 : aucun) et `parties`. Pour le défi du jour (`id` « defi »), les étoiles sont celles de `jour`.
 */
export function etatDeScenario(profil, id, jour) {
  const p = migrerProfil(profil);
  if (id === 'defi') {
    const acquis = p.defi.jour === jour ? p.defi.acquis : 0;
    return { acquis: etoilesAcquises(acquis), etoiles: nombreDEtoiles(acquis), record: 0, parties: 0, reussis: p.defi.reussis };
  }
  const s = possede(p.scenarios, id) ? p.scenarios[id] : { acquis: 0, record: 0, parties: 0 };
  return { acquis: etoilesAcquises(s.acquis), etoiles: nombreDEtoiles(s.acquis), record: s.record, parties: s.parties };
}

// --- La campagne ---------------------------------------------------------------------
// Ses chapitres et leurs missions sont des scénarios qui portent un nom (R.campagne) : leurs étoiles et leurs
// records se rangent avec ceux des autres, dans `scenarios`. Rien de plus dans le profil : ce qui est ouvert se
// déduit de ce qui est gagné.

/**
 * Où en est la campagne pour ce joueur, chapitre par chapitre : `ouvert` (le précédent est fini, ou il est `libre`), `fini` (ses
 * missions toutes gagnées), ses `etoiles` sur `total`, ses `missions` — chacune `ouverte` (jouable), `gagnee`,
 * avec ses étoiles et son record — et ce qu'il donne : `pieces.fini`, `pieces.etoiles` (`{ id, acquise }`).
 * Une mission est gagnée quand sa première étoile l'est : c'est toujours « gagner la partie ».
 */
export function etatDeLaCampagne(profil) {
  const p = migrerProfil(profil);
  let precedentFini = true;
  return R.campagne.chapitres.map((c) => {
    const ouvert = precedentFini || !!c.libre;
    let ouverte = ouvert;
    const missions = c.missions.map((id, rang) => {
      const e = etatDeScenario(p, id);
      const m = { id, rang: rang + 1, ouverte, gagnee: e.acquis[0], acquis: e.acquis, etoiles: e.etoiles, record: e.record, parties: e.parties };
      ouverte = ouverte && m.gagnee;
      return m;
    });
    const etoiles = missions.reduce((somme, m) => somme + m.etoiles, 0), total = 3 * missions.length;
    const etat = {
      id: c.id, ouvert, fini: missions.every((m) => m.gagnee), etoiles, total, missions,
      pieces: {
        fini: c.pieces && c.pieces.fini ? { id: c.pieces.fini, acquise: p.pieces.includes(c.pieces.fini) } : null,
        etoiles: c.pieces && c.pieces.etoiles ? { id: c.pieces.etoiles, acquise: p.pieces.includes(c.pieces.etoiles) } : null,
      },
    };
    precedentFini = etat.fini;
    return etat;
  });
}

/** Les huit histoires sont-elles allées jusqu'au bout ? C'est l'heure de l'épilogue (js/main.js). */
export function histoiresFinies(profil) {
  const etats = etatDeLaCampagne(profil);
  return R.campagne.chapitres.every((c, i) => !c.libre || etats[i].fini);
}

/** Vrai si ce scénario peut se jouer : toujours, sauf une mission de la campagne dont la précédente n'est pas gagnée. */
export function scenarioOuvert(profil, id) {
  for (const chapitre of etatDeLaCampagne(profil)) {
    const mission = chapitre.missions.find((m) => m.id === id);
    if (mission) return mission.ouverte;
  }
  return true;
}

/** Ce qu'un chapitre doit à qui l'a fini, ou en a toutes les étoiles : donné une fois, jamais changé en Éclats. */
function donnerLesPiecesDeLaCampagne(p, evenements) {
  for (const chapitre of etatDeLaCampagne(p)) {
    const { fini, etoiles } = chapitre.pieces;
    if (fini && chapitre.fini && !fini.acquise) donnerPiece(p, fini.id, 'campagne', evenements);
    if (etoiles && chapitre.etoiles === chapitre.total && !etoiles.acquise) donnerPiece(p, etoiles.id, 'campagne', evenements);
  }
}

/**
 * Une partie de scénario est finie (js/scenarios.js). `partie` = {
 *   scenario : son identifiant — « defi » pour le défi du jour ;
 *   jour     : « AAAA-MM-JJ », le jour d'ici (pour le défi : celui du défi joué) ;
 *   etoiles  : les buts atteints dans cette partie, [vrai, faux, vrai] ;
 *   record   : la valeur à garder au palmarès, ou rien ; `sens` : 'haut' (la plus haute tient) ou 'bas'.
 * }
 * Une étoile se paie une fois, en points de saison (R.defis) : la première fois pour un scénario qui porte un
 * nom, une fois par jour pour le défi du jour — le défi d'un autre jour que `jourDIci` ne paie rien.
 * Renvoie `{ profil, evenements }` : « etoiles » `{ scenario, gagnees, nouvelles, acquis, points, total,
 * palier, paliersGagnes }` — toujours —, « record » `{ scenario, valeur, ancien }` quand il est battu, « piece »
 * pour ce qu'un chapitre de la campagne donne à qui vient de le finir, et ceux d'un changement de saison si le
 * mois a tourné. Une mission de la campagne qui n'est pas encore ouverte ne compte pas (`erreur: 'fermee'`).
 */
export function appliquerScenario(profil, partie) {
  const p = migrerProfil(profil);
  const evenements = [];
  if (!estObjet(partie) || !nomCourt(partie.scenario)) return { profil: p, evenements, erreur: 'scenario' };
  if (!scenarioOuvert(p, partie.scenario)) return { profil: p, evenements, erreur: 'fermee' };
  const jour = rangDuJour(partie.jour) === null ? '' : partie.jour;
  const jourDIci = rangDuJour(partie.jourDIci) === null ? jour : partie.jourDIci;
  changerDeJour(p, jourDIci);
  changerDeSaison(p, jourDIci, evenements);
  const gagnees = [0, 1, 2].map((i) => Array.isArray(partie.etoiles) && partie.etoiles[i] === true);
  const masque = gagnees.reduce((m, oui, i) => (oui ? m | (1 << i) : m), 0);
  const duJour = partie.scenario === 'defi';
  let avant = 0, apres = 0, payees = true;
  if (duJour) {
    // (Le défi d'hier, fini aujourd'hui — une partie reprise après minuit : ses étoiles ne se paient plus.)
    payees = !!jour && jour === p.jour.date;
    if (payees) {
      if (p.defi.jour !== jour) { p.defi.jour = jour; p.defi.acquis = 0; }
      avant = p.defi.acquis;
      apres = p.defi.acquis = avant | masque;
      if (avant === 0 && apres !== 0) p.defi.reussis++;
    }
  } else {
    const s = possede(p.scenarios, partie.scenario) ? p.scenarios[partie.scenario] : (p.scenarios[partie.scenario] = { acquis: 0, record: 0, parties: 0 });
    s.parties++;
    avant = s.acquis;
    apres = s.acquis = avant | masque;
    const valeur = entier(partie.record, 0, GRAND, 0);
    if (valeur > 0 && (s.record === 0 || (partie.sens === 'bas' ? valeur < s.record : valeur > s.record))) {
      evenements.push({ type: 'record', scenario: partie.scenario, valeur, ancien: s.record });
      s.record = valeur;
    }
  }
  const nouvelles = nombreDEtoiles(apres) - nombreDEtoiles(avant);
  const r = avancerSurLaRoute(p, nouvelles * R.defis.points.etoile * facteurDesPoints(p));
  evenements.unshift({
    type: 'etoiles', scenario: partie.scenario, gagnees, nouvelles, acquis: etoilesAcquises(payees ? apres : masque), payees,
    points: r.gagnes, total: p.route.points, palier: r.palier, paliersGagnes: r.paliersGagnes,
  });
  if (!duJour) donnerLesPiecesDeLaCampagne(p, evenements);
  noter(p, { op: 'scenario', scenario: partie.scenario, jour, etoiles: nombreDEtoiles(masque) });
  return { profil: p, evenements };
}

/**
 * Fait passer le profil à la saison de ce jour s'il en est resté à une
 * précédente : la saison qu'il jouait est close (voir clore), une seule fois
 * quel que soit le nombre de mois passés, et la route repart de zéro. Sans
 * effet quand le profil est à jour, que le jour est illisible ou que
 * l'horloge a reculé. Renvoie true quand une saison a été close.
 */
function changerDeSaison(p, jour, evenements) {
  const numero = saisonDuJour(jour);
  if (numero === null || numero <= p.saison) return false;
  // Qui n'a encore rien joué n'a pas de saison à finir : il rejoint celle du
  // jour, sans annonce. (Un joueur arrivé en décembre n'a pas « fini » octobre.)
  if (p.parties === 0 && p.route.points === 0 && !p.route.passe) {
    p.saison = numero;
    return false;
  }
  clore(p, evenements, numero);
  return true;
}

/**
 * À appeler à l'ouverture du jeu et de l'écran de la saison : met le profil à
 * la saison de ce jour. Renvoie `{ profil, evenements }` — sans événement
 * quand rien n'a changé, ni quand un profil qui n'a jamais joué rejoint la
 * saison du jour (son `saison` change alors : à ranger quand même) ; sinon
 * ceux de la fin de la saison passée
 * (palierPris, recompenseSaison, coffre, piece, remiseDeSaison,
 * retrogradation, saison).
 */
export function ouvrirLaSaison(profil, jour) {
  const p = migrerProfil(profil);
  const evenements = [];
  changerDeSaison(p, jour, evenements);
  return { profil: p, evenements };
}

/**
 * Ce que l'écran de la saison montre : son `numero`, sa collection (`theme`),
 * les `points`, le `palier` atteint et les points `versLeSuivant`, le Passe
 * (`passe`, `prixDuPasse`), les `joursRestants`, le nombre de paliers
 * `aPrendre`, et la `route` — par palier, chaque voie avec sa `recompense`,
 * son `etat` ('pris', 'aPrendre', 'aVenir', ou 'ferme' : voie du Passe sans
 * le Passe), et `dejaLa` quand sa pièce est déjà possédée : elle rendra alors
 * `eclats` Éclats.
 */
export function etatDeLaSaison(profil, jour) {
  const p = migrerProfil(profil);
  const atteint = palierAtteint(p.route.points);
  const route = R.saisons.route.map((ligne, i) => {
    const palier = i + 1;
    const voies = {};
    for (const voie of VOIES) {
      const pris = p.route.pris[voie].includes(palier);
      const etat = pris ? 'pris' : voie === 'passe' && !p.route.passe ? 'ferme' : palier <= atteint ? 'aPrendre' : 'aVenir';
      const recompense = recompenseDePalier(p.saison, voie, palier);
      // (Une saison dont le thème revient : la pièce qu'on a déjà rendra des Éclats, et la route le dit d'avance.)
      const dejaLa = !pris && !!recompense && recompense.genre === 'piece' && p.pieces.includes(recompense.piece);
      voies[voie] = { recompense, etat, dejaLa, eclats: dejaLa ? R.collections.eclats.doublon[PIECES[recompense.piece].rarete] : 0 };
    }
    return { palier, atteint: palier <= atteint, ...voies };
  });
  return {
    numero: p.saison,
    theme: themeDeSaison(p.saison),
    points: p.route.points,
    palier: atteint,
    paliers: R.saisons.paliers,
    parPalier: R.saisons.pointsParPalier,
    versLeSuivant: atteint >= R.saisons.paliers ? 0 : p.route.points - atteint * R.saisons.pointsParPalier,
    passe: p.route.passe,
    prixDuPasse: R.saisons.passe.prix,
    prixDuPasseEnEclats: enEclats(R.saisons.passe.prix),
    joursRestants: joursRestants(jour),
    aPrendre: dus(p).length,
    route,
  };
}

/**
 * Prend la récompense d'un palier atteint. Renvoie `{ profil, evenements }`
 * (palierPris, puis coffre, couronnes, eclats ou piece), ou `{ erreur }` :
 * 'palier', 'pasAtteint', 'passe' (voie du Passe sans le Passe), 'dejaPris'.
 */
export function prendrePalier(profil, voie, palier) {
  if (!VOIES.includes(voie) || !Number.isInteger(palier) || palier < 1 || palier > R.saisons.paliers) return { erreur: 'palier' };
  const p = migrerProfil(profil);
  if (palier > palierAtteint(p.route.points)) return { erreur: 'pasAtteint' };
  if (voie === 'passe' && !p.route.passe) return { erreur: 'passe' };
  if (p.route.pris[voie].includes(palier)) return { erreur: 'dejaPris' };
  const evenements = [];
  prendre(p, voie, palier, evenements);
  noter(p, { op: 'route', saison: p.saison, voie, palier });
  return { profil: p, evenements };
}

/** Prend d'un coup tout ce que la route doit. `{ erreur: 'rien' }` s'il n'y a rien à prendre. */
export function prendreTout(profil) {
  const p = migrerProfil(profil);
  const evenements = [];
  const nombre = prendreCeQuiEstDu(p, evenements);
  if (!nombre) return { erreur: 'rien' };
  noter(p, { op: 'route', saison: p.saison, paliers: nombre });
  return { profil: p, evenements };
}

/**
 * Achète le Passe de la saison en cours, en Couronnes : il ouvre la seconde
 * voie, paliers déjà atteints compris. Renvoie `{ profil, evenements }`
 * (couronnes, passe), ou `{ erreur }` : 'dejaPris', 'fonds' (avec `manque`).
 */
export function acheterPasse(profil, monnaie) {
  const p = migrerProfil(profil);
  if (p.route.passe) return { erreur: 'dejaPris' };
  const prix = R.saisons.passe.prix;
  const paiement = payer(p, prix, 'couronnes', monnaie, 'passe');
  if (paiement.erreur) return paiement;
  p.route.passe = true;
  noter(p, { op: 'boutique', article: 'passe', saison: p.saison, prix, ...payeAutrement(paiement) });
  return { profil: p, evenements: [
    paiement.evenement,
    { type: 'passe', saison: p.saison },
  ] };
}

// --- La partie ---------------------------------------------------------------

/**
 * Ce qu'une partie doit savoir de la progression du joueur, à passer tel quel
 * à World (js/game.js) :
 *   - `classe` : la partie classée. Ses troupes jouent à leur niveau, plafonné
 *     par la ligue ; l'ordinateur, tant qu'il tient lieu d'adversaire, a la
 *     force de la ligue (PROGRESSION.echelle) et ne forme que les troupes
 *     avancées que cette ligue offre ;
 *   - `libre` : la partie libre contre l'ordinateur. Ses troupes jouent à leur
 *     niveau réel, l'adversaire reste celui que le joueur a réglé.
 * Dans les deux cas, le joueur ne forme pas les troupes qu'il n'a pas
 * débloquées, et l'ordinateur ne lui oppose pas une troupe hors de sa portée.
 *
 * Deux listes le disent, une par camp chacune. `troupesInterdites` : ce qu'un
 * camp ne peut pas former. `troupesEnPlus` : les troupes `enPlus` des réglages
 * (celles des ligues 6 à 8), que l'ordinateur ne forme jamais de lui-même —
 * il les reçoit ici, celles de la ligue en partie classée, celles que le
 * joueur a débloquées en partie libre. Rien pour le joueur : il forme ce qu'il
 * veut de ce qui ne lui est pas interdit.
 *
 * `adouci` : de combien de crans l'ordinateur lève le pied (js/adversaire.js).
 * Qui choisit « Difficile » en partie libre (`difficulte`) n'en reçoit qu'un,
 * au plus : Difficile reste difficile.
 */
export function reglagesDePartie(profil, mode = 'classe', difficulte = 'normal') {
  const p = migrerProfil(profil);
  const classe = mode === 'classe';
  const niveauxDuJoueur = {};
  for (const type of EXISTANTES) {
    const niveau = niveauEffectif(p, type, { mode: classe ? 'classe' : 'ordinateur', ligue: p.ligue });
    if (niveau > 1) niveauxDuJoueur[type] = niveau;
  }
  const aDebloquer = AVANCEES.filter((type) => !p.debloquees[type]);
  // (En partie libre, ce que le joueur n'a pas débloqué, l'ordinateur ne le forme pas non plus.)
  if (!classe) {
    return {
      adouci: cranDeLaPartie(p.adversaire.cran, difficulte),
      niveaux: [niveauxDuJoueur, {}],
      troupesInterdites: [aDebloquer, aDebloquer],
      troupesEnPlus: [[], EN_PLUS.filter((type) => p.debloquees[type])],
    };
  }
  const adversaire = R.echelle[p.ligue - 1];
  const niveauxAdverses = {};
  if (adversaire.niveau > 1) for (const type of EXISTANTES) niveauxAdverses[type] = adversaire.niveau;
  const offerte = (type) => R.troupes[type].gratuite.ligue <= p.ligue;
  return {
    difficulty: adversaire.difficulte,
    recolteAdverse: adversaire.recolte,
    adouci: cranDeLaPartie(p.adversaire.cran, difficulte, true),
    niveaux: [niveauxDuJoueur, niveauxAdverses],
    troupesInterdites: [aDebloquer, AVANCEES.filter((type) => !offerte(type))],
    troupesEnPlus: [[], EN_PLUS.filter(offerte)],
  };
}

/**
 * L'issue d'une partie finie, dans les mots d'appliquerResultat, à partir du
 * résultat que rend World (`gameOver`) : une victoire, une égalité (personne
 * ne l'emporte au temps), un abandon, sinon une défaite.
 */
export function issueDePartie(resultat) {
  if (!estObjet(resultat)) return 'annulee';
  if (resultat.victory === true) return 'victoire';
  if (resultat.winner === -1) return 'egalite';
  return resultat.resigned ? 'abandon' : 'defaite';
}

// --- Recherche d'adversaire ------------------------------------------------------

/** L'écart d'Elo accepté après `secondes` d'attente : il s'élargit par paliers, jusqu'à un maximum. */
export function fenetreDeRecherche(secondes) {
  const r = R.recherche;
  const attente = typeof secondes === 'number' && secondes > 0 ? secondes : 0;
  const fenetre = r.fenetre + r.pas * Math.floor(attente / r.periode);
  return fenetre < r.fenetreMax ? fenetre : r.fenetreMax;
}

/**
 * Forme les parties à partir de la file d'attente.
 *
 * `file` = [{ id, elo, depuis, dernierAdversaire }] : `depuis` est l'heure
 * d'entrée dans la file, `maintenant` l'heure qu'il est, en secondes toutes les
 * deux ; `dernierAdversaire` l'identifiant du dernier joueur affronté (`ligue`,
 * facultatif, dit la ligue du joueur quand elle ne se déduit pas de son score).
 *
 * Deux joueurs peuvent s'affronter si leur écart tient dans la fenêtre de
 * CHACUN et s'ils ne viennent pas de jouer ensemble. Les paires se forment de
 * l'écart le plus petit au plus grand ; à écart égal, celui qui attend depuis
 * le plus longtemps passe d'abord. Le résultat ne dépend que de la file.
 *
 * Renvoie {
 *   paires     : [{ a, b, ecart }] — deux identifiants et leur écart d'Elo,
 *   ordinateur : [{ id, classee }] — ceux qui ont attendu assez pour qu'on
 *                leur propose l'ordinateur ; `classee` dit si cette partie
 *                comptera pour l'Elo (voir recherche.ordinateurClasseJusqua),
 *   enAttente  : [id] — ceux qui cherchent encore,
 * }
 */
export function apparier(file, maintenant) {
  const r = R.recherche;
  const joueurs = [];
  const vus = new Set();
  const liste = Array.isArray(file) ? file : [];
  for (let rang = 0; rang < liste.length; rang++) {
    const j = liste[rang];
    if (!estObjet(j) || !estNombre(j.elo) || vus.has(j.id)) continue;
    if (typeof j.id !== 'string' && typeof j.id !== 'number') continue;
    vus.add(j.id);
    const attente = estNombre(j.depuis) && maintenant > j.depuis ? maintenant - j.depuis : 0;
    joueurs.push({
      id: j.id, elo: j.elo, rang, attente, fenetre: fenetreDeRecherche(attente),
      dernier: j.dernierAdversaire, ligue: j.ligue === undefined ? ligueDe(j.elo) : ligueValide(j.ligue), pris: false,
    });
  }

  // Les paires possibles : rangés par score, on ne compare que des voisins.
  const parScore = [...joueurs].sort((x, y) => x.elo - y.elo || x.rang - y.rang);
  const possibles = [];
  for (let i = 0; i < parScore.length; i++) {
    for (let k = i + 1; k < parScore.length; k++) {
      const x = parScore[i], y = parScore[k];
      const ecart = y.elo - x.elo;
      if (ecart > r.fenetreMax) break;
      if (ecart > x.fenetre || ecart > y.fenetre) continue;
      if (x.dernier === y.id || y.dernier === x.id) continue;
      const [a, b] = x.attente > y.attente || (x.attente === y.attente && x.rang < y.rang) ? [x, y] : [y, x];
      possibles.push({ a, b, ecart });
    }
  }
  possibles.sort((x, y) => x.ecart - y.ecart || y.a.attente - x.a.attente || x.a.rang - y.a.rang || x.b.rang - y.b.rang);

  const paires = [];
  for (const { a, b, ecart } of possibles) {
    if (a.pris || b.pris) continue;
    a.pris = b.pris = true;
    paires.push({ a: a.id, b: b.id, ecart });
  }
  const ordinateur = [];
  const enAttente = [];
  for (const j of joueurs) {
    if (j.pris) continue;
    if (j.attente >= r.ordinateurApres) ordinateur.push({ id: j.id, classee: j.ligue <= r.ordinateurClasseJusqua });
    else enAttente.push(j.id);
  }
  return { paires, ordinateur, enAttente };
}
