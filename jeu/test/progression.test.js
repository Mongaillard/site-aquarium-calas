// Moteur de progression : classement, ligues, saisons, coffres, fragments et
// niveaux des troupes (js/progression.js, réglé par js/progression-config.js).
// Les valeurs attendues sont celles du document « Classement, ligues, coffres
// et niveaux des troupes » du 7 octobre 2026, recopiées ici : un réglage qui
// s'en écarte fait échouer le test qui le concerne. Tout se joue sous Node,
// sans navigateur ni stockage ; le hasard vient d'un générateur à graine.
// Lancement : node test/progression.test.js

import { PROGRESSION } from '../js/progression-config.js';
import {
  VERSION_PROFIL, profilNeuf, migrerProfil, regulariser, ligueDe, plafondDe,
  appliquerResultat, rechercheFermee, pauseAccordee, finDeSaison,
  aleaDeGraine, ouvrirCoffre, probabilitesDe, verifierProbabilites,
  coutAmelioration, ameliorer, niveauEffectif, definitionAuNiveau,
  debloquerParAchat, fenetreDeRecherche, apparier, semaineDuJour,
} from '../js/progression.js';
import { UNIT_TYPES } from '../js/config.js';
import { RNG } from '../js/utils.js';
import { PIECES } from '../js/collections-config.js';

let failures = 0;

function check(label, condition, detail = '') {
  const status = condition ? '  ok  ' : ' FAIL ';
  if (!condition) failures++;
  console.log(`[${status}] ${label}${detail ? ' — ' + detail : ''}`);
}

// --- Outils ------------------------------------------------------------------

/** Égalité en profondeur de deux données ordinaires, sans regard pour l'ordre des champs. */
function egal(a, b) {
  if (a === b) return true;
  if (typeof a !== 'object' || typeof b !== 'object' || a === null || b === null) return false;
  if (Array.isArray(a) !== Array.isArray(b)) return false;
  const cles = Object.keys(a);
  if (cles.length !== Object.keys(b).length) return false;
  return cles.every((cle) => Object.prototype.hasOwnProperty.call(b, cle) && egal(a[cle], b[cle]));
}
/** Gèle tout : un moteur qui toucherait à ce qu'on lui donne lèverait une erreur. */
function geler(objet) {
  for (const valeur of Object.values(objet)) if (valeur && typeof valeur === 'object') geler(valeur);
  return Object.freeze(objet);
}
const proche = (a, b, marge = 1e-9) => Math.abs(a - b) <= marge;
const arrondi = (v, decimales) => Math.round(v * 10 ** decimales) / 10 ** decimales;
const somme = (liste) => liste.reduce((s, v) => s + v, 0);
const parType = (evenements, type) => evenements.filter((e) => e.type === type);
const coffresDe = (profil, type) => profil.coffres.filter((c) => c.type === type).length;

const LUNDI = Date.UTC(2026, 9, 5);   // le lundi 5 octobre 2026
/** Le jour « AAAA-MM-JJ » qui tombe `n` jours après ce lundi. */
const jourDe = (n) => new Date(LUNDI + n * 86400000).toISOString().slice(0, 10);
// (`alea` : le tirage du coffre de la partie. À 0, c'est toujours le premier rang de la table : un coffre de bois.)
const partie = (issue, plus = {}) => ({ issue, duree: 600, contreOrdinateur: false, jour: jourDe(2), alea: () => 0, ...plus });

/** Joue une suite de parties (V victoire, D défaite, E égalité) ; rend le profil et tous les événements. */
function jouer(profil, suite, plus = {}) {
  const issues = { V: 'victoire', D: 'defaite', E: 'egalite' };
  let p = profil;
  const evenements = [];
  for (const lettre of suite) {
    const r = appliquerResultat(p, partie(issues[lettre], plus));
    p = r.profil;
    evenements.push(...r.evenements);
  }
  return { profil: p, evenements };
}
/** Un profil monté à ce score par les règles (promotions, troupes, ouvrier), ses coffres déjà vidés. */
function profilA(elo) {
  const p = regulariser({ ...profilNeuf(), elo }).profil;
  p.coffres = [];
  return p;
}
/** Un profil neuf où les sept troupes avancées sont débloquées. */
function toutDebloque() {
  const p = profilNeuf();
  for (const type of ['triton', 'horseArcher', 'catapult', 'hydra', 'pavoisier', 'frondeur', 'sapeur']) p.debloquees[type] = 'ligue';
  return p;
}
const avecCoffre = (profil, ...types) => ({ ...profil, coffres: types.map((type) => ({ type, origine: 'victoire' })) });
/** Un hasard écrit d'avance : rend les nombres donnés, puis des zéros ; compte ses appels. */
function aleaEcrit(...nombres) {
  let rang = 0;
  const alea = () => (rang < nombres.length ? nombres[rang++] : (rang++, 0));
  alea.appels = () => rang;
  return alea;
}

const R = PROGRESSION;
// Ce qu'un coffre donne d'Éclats en dehors de ses fragments : sa part fixe, et ses emblèmes en double.
const FIXES = R.collections.eclats.parCoffre;
const eclatsDesFragments = (o) => o.tirages.reduce((s, t) => s + t.eclats, 0);
const eclatsDesDoublons = (o) => o.pieces.reduce((s, x) => s + x.eclats, 0);
const QUATORZE = ['villager', 'militia', 'spearman', 'archer', 'scout', 'knight', 'champion', 'crossbowman',
  'priest', 'ram', 'triton', 'horseArcher', 'catapult', 'hydra'];
const NOUVELLES = ['pavoisier', 'frondeur', 'sapeur'];   // celles des ligues 6 à 8, arrivées après les quatorze
const DIX_SEPT = [...QUATORZE, ...NOUVELLES];
const COMMUNES = ['villager', 'militia', 'spearman', 'archer', 'scout'];
const RARES = ['knight', 'champion', 'crossbowman', 'priest', 'ram'];
const EPIQUES = ['triton', 'horseArcher', 'catapult', 'hydra', ...NOUVELLES];

console.log('=== Moteur de progression ===\n');

// ---------------------------------------------------------------------------
// 1. Les réglages sont ceux du document
// ---------------------------------------------------------------------------
console.log('--- Les réglages ---');
{
  check('barème : +30, −15, 0 pour une égalité, jamais sous 0',
    R.elo.victoire === 30 && R.elo.defaite === -15 && R.elo.egalite === 0 && R.elo.plancher === 0 && R.elo.depart === 0);
  check('une victoire sur trois suffit à ne pas descendre', R.elo.victoire + 2 * R.elo.defaite === 0);
  check('recherche : ±60, +30 toutes les 5 s, ±400 au plus, ordinateur après 60 s, classé jusqu’à la ligue 4',
    egal(R.recherche, { fenetre: 60, pas: 30, periode: 5, fenetreMax: 400, ordinateurApres: 60, ordinateurClasseJusqua: 4 }));
  check('abandons : précoce avant 120 s, pause de 30 s, 60 s au plus par joueur, trois par jour ferment la recherche 10 min',
    egal(R.abandon, { precoceAvant: 120, pauseDeconnexion: 30, pauseMaxParJoueur: 60, precocesParJour: 3, fermetureRecherche: 600 }));
  check('saison : un mois de calendrier (voir test/collections.test.js), pivot 750, on garde la moitié de l’excédent',
    !('jours' in R.saison) && R.saison.pivot === 750 && R.saison.garde === 0.5 && R.saison.jamaisSousLaLigue === 5);

  const l = R.ligues;
  check('dix ligues, numérotées de 1 à 10', l.length === 10 && l.every((ligue, i) => ligue.numero === i + 1));
  check('… leurs noms', egal(l.map((x) => x.nom), ['Bois', 'Pierre', 'Bronze', 'Fer', 'Argent', 'Or', 'Cristal', 'Orichalque', 'Soleil', 'Légendes']));
  check('… leurs seuils', egal(l.map((x) => x.seuil), [0, 90, 240, 450, 750, 1150, 1650, 2300, 3100, 4000]));
  check('… leurs plafonds de niveau', egal(l.map((x) => x.plafond), [1, 1, 2, 2, 3, 3, 4, 4, 5, 5]));
  check('… la troupe offerte à l’entrée',
    egal(l.map((x) => x.troupe), [null, 'triton', 'horseArcher', 'catapult', 'hydra', 'pavoisier', 'frondeur', 'sapeur', null, null]));
  check('… le coffre de promotion : légendaire en ligues 5, 8 et 10, d’or ailleurs',
    egal(l.map((x) => x.promotion && x.promotion.coffre), [null, 'or', 'or', 'or', 'legendaire', 'or', 'or', 'legendaire', 'or', 'legendaire']));
  check('… les titres de promotion',
    egal(l.map((x) => (x.promotion ? x.promotion.cadeaux.map((c) => PIECES[c.piece]).filter((p) => p.genre === 'grade').map((p) => p.nom).join() : '')),
      ['', 'Recrue', '', '', 'Capitaine', '', 'Stratège', '', 'Empereur', 'Légende']));
  check('… le coffre de fin de saison : rien avant la ligue 5, or en 5 et 6, légendaire ensuite',
    egal(l.map((x) => x.finDeSaison && x.finDeSaison.coffre), [null, null, null, null, 'or', 'or', 'legendaire', 'legendaire', 'legendaire', 'legendaire']));
  check('rétrogradation : à partir de la ligue 5, avec 60 points de marge', egal(R.retrogradation, { aPartirDe: 5, marge: 60 }));

  check('coffre d’une victoire : bois 20 %, argent 35 %, or 35 %, légendaire 10 %', egal(R.sources.partie.victoire, { bois: 20, argent: 35, or: 35, legendaire: 10 }));
  check('coffre d’une défaite : bois 65 %, argent 25 %, or 10 %, jamais de légendaire', egal(R.sources.partie.defaite, { bois: 65, argent: 25, or: 10, legendaire: 0 }));
  check('coffre d’une égalité : entre les deux', egal(R.sources.partie.egalite, { bois: 45, argent: 30, or: 20, legendaire: 5 }));
  check('… chaque table somme à 100, et la victoire a de meilleures chances à chaque rang élevé',
    ['victoire', 'egalite', 'defaite'].every((i) => somme(Object.values(R.sources.partie[i])) === 100)
    && ['argent', 'or', 'legendaire'].every((rang) => R.sources.partie.victoire[rang] >= R.sources.partie.egalite[rang] && R.sources.partie.egalite[rang] >= R.sources.partie.defaite[rang])
    && R.sources.partie.victoire.bois < R.sources.partie.egalite.bois && R.sources.partie.egalite.bois < R.sources.partie.defaite.bois);
  check('coffre d’or : trois jours joués dans la semaine', R.sources.or.joursJoues === 3 && R.sources.or.joursParSemaine === 7);

  const categorie = (nom) => Object.keys(R.troupes).filter((t) => R.troupes[t].categorie === nom);
  check('catégories : cinq communes', egal(categorie('commune'), COMMUNES));
  check('… cinq rares', egal(categorie('rare'), RARES));
  check('… les épiques : quatre troupes avancées, puis les trois nouvelles', egal(categorie('epique'), EPIQUES) && EPIQUES.length === 7);
  const formables = Object.keys(UNIT_TYPES).filter((t) => !['animal', 'ship'].includes(UNIT_TYPES[t].class)).sort();   // (les navires n'ont pas de carte : le port suffit)
  check('les troupes du jeu sont les dix-sept de js/config.js',
    egal(Object.keys(R.troupes).sort(), formables) && egal([...DIX_SEPT].sort(), formables) && formables.length === 17,
    formables.join(', '));
  check('les trois nouvelles existent dans le jeu : plus aucune troupe n’est « à venir »',
    NOUVELLES.every((t) => R.troupes[t].aVenir === undefined && !!UNIT_TYPES[t]) && Object.keys(R.troupes).every((t) => !R.troupes[t].aVenir));
  // Ce que le document leur donnait au départ, lu désormais là où vivent les
  // statistiques de toutes les troupes : js/config.js.
  const depart = (t, champs) => Object.fromEntries(champs.map((c) => [c, UNIT_TYPES[t][c]]));
  check('… avec leurs statistiques de départ, rangées dans js/config.js et plus dans les réglages',
    egal(depart('pavoisier', ['cost', 'hp', 'attack', 'speed', 'pierceArmor']), { cost: { food: 60, gold: 40 }, hp: 70, attack: 4, speed: 0.85, pierceArmor: 6 })
    && egal(depart('frondeur', ['cost', 'hp', 'attack', 'range', 'speed', 'bonus', 'bonusType']),
      { cost: { food: 30, wood: 30 }, hp: 30, attack: 3, range: 4, speed: 1.05, bonus: { archer: 6 }, bonusType: { horseArcher: 6 } })
    && egal(depart('sapeur', ['cost', 'hp', 'attack', 'speed', 'bonus']), { cost: { food: 50, gold: 40 }, hp: 35, attack: 3, speed: 1.3, bonus: { building: 10, siege: 8 } })
    && NOUVELLES.every((t) => R.troupes[t].depart === undefined && R.troupes[t].nom === undefined));
  check('… elles seules sont « en plus » : l’ordinateur ne les forme que si la partie les lui donne',
    egal(Object.keys(R.troupes).filter((t) => R.troupes[t].enPlus), NOUVELLES) && NOUVELLES.every((t) => R.troupes[t].enPlus === true));

  check('coûts en fragments : 20, 60, 150, 400 — 6, 20, 50, 130 — 3, 8, 20, 50',
    egal(R.couts, { commune: [20, 60, 150, 400], rare: [6, 20, 50, 130], epique: [3, 8, 20, 50] }));
  check('… soit 630, 206 et 81 en tout, pour un niveau maximum de 5',
    somme(R.couts.commune) === 630 && somme(R.couts.rare) === 206 && somme(R.couts.epique) === 81 && R.niveauMax === 5);

  const conditions = { triton: [2, 10, 100], horseArcher: [3, 25, 200], catapult: [4, 50, 200], hydra: [5, 80, 300],
    pavoisier: [6, 130, 300], frondeur: [7, 180, 300], sapeur: [8, 250, 300] };
  check('troupes avancées : la ligue OU le nombre de parties, et le prix en Couronnes',
    Object.keys(conditions).every((t) => egal([R.troupes[t].gratuite.ligue, R.troupes[t].gratuite.parties, R.troupes[t].prix], conditions[t])));
  check('… et pas d’autre troupe à débloquer', Object.keys(R.troupes).filter((t) => R.troupes[t].gratuite).length === 7
    && [...COMMUNES, ...RARES].every((t) => !R.troupes[t].gratuite && R.troupes[t].prix === undefined && R.troupes[t].prixCentimes === undefined));
  check('la troupe offerte par une ligue est celle que cette ligue débloque',
    l.every((ligue) => !ligue.troupe || R.troupes[ligue.troupe].gratuite.ligue === ligue.numero)
    && Object.keys(conditions).every((t) => l[R.troupes[t].gratuite.ligue - 1].troupe === t));

  const tables = [];
  for (const t of Object.keys(R.troupes)) {
    const a = R.troupes[t].ameliorations;
    for (const [genre, neutre] of [['fois', 1000], ['plus', 0], ['pose', null]]) {
      for (const chemin of Object.keys(a[genre] || {})) tables.push({ ou: `${t}.${chemin}`, table: a[genre][chemin], neutre });
    }
  }
  check('chaque amélioration a une valeur par niveau, neutre au niveau 1',
    tables.length > 0 && tables.every((x) => x.table.length === R.niveauMax && x.table[0] === x.neutre), `${tables.length} tables`);

  let ecrit = false;
  try { R.elo.victoire = 99; ecrit = true; } catch { /* gelé : l'écriture est refusée */ }
  try { R.ligues[0].seuil = 5; R.coffres.bois.tirages[0].table.commune = 1; } catch { /* idem */ }
  check('les réglages sont gelés : rien ne les change en cours de route',
    !ecrit && R.elo.victoire === 30 && R.ligues[0].seuil === 0 && R.coffres.bois.tirages[0].table.commune === 850);
}

// ---------------------------------------------------------------------------
// 2. Les tables de probabilités
// ---------------------------------------------------------------------------
console.log('\n--- Les tables de probabilités ---');
{
  const verdict = verifierProbabilites();
  check('la vérification des tables ne trouve rien à redire', verdict.valide === true && verdict.erreurs.length === 0, verdict.erreurs.join(' ; '));
  let groupes = 0;
  let toutes = true;
  for (const type of Object.keys(R.coffres)) {
    for (const groupe of R.coffres[type].tirages) {
      groupes++;
      const parts = Object.values(groupe.table);
      if (somme(parts) !== 1000 || !parts.every((v) => Number.isInteger(v) && v >= 0)) toutes = false;
    }
  }
  check('chaque table somme à 1000 pour-mille exactement, en entiers', toutes && groupes === 6, `${groupes} tables`);
  check('… et chaque part est un pour-cent rond : le joueur ne lit jamais de chiffre à virgule',
    Object.keys(R.coffres).every((type) => R.coffres[type].tirages.every((g) => Object.values(g.table).every((v) => v % 10 === 0))));
  check('les quatre coffres du document', egal(Object.keys(R.coffres), ['bois', 'argent', 'or', 'legendaire']));

  const lignes = (type, rang) => probabilitesDe(type).groupes[rang].lignes.map((x) => [x.categorie, x.pourMille, x.fragments]);
  check('bois : 2 tirages — 85 % → 4, 14 % → 1, 1 % → 1',
    probabilitesDe('bois').tirages === 2 && egal(lignes('bois', 0), [['commune', 850, 4], ['rare', 140, 1], ['epique', 10, 1]]));
  check('argent : 3 tirages — 75 % → 5, 20 % → 2, 5 % → 1',
    probabilitesDe('argent').tirages === 3 && egal(lignes('argent', 0), [['commune', 750, 5], ['rare', 200, 2], ['epique', 50, 1]]));
  check('or : 4 tirages — 60 % → 7, 30 % → 3, 10 % → 1 ; plus un « rare ou mieux » à 70 % / 30 %',
    probabilitesDe('or').tirages === 5 && egal(lignes('or', 0), [['commune', 600, 7], ['rare', 300, 3], ['epique', 100, 1]])
    && egal(lignes('or', 1), [['rare', 700, 3], ['epique', 300, 1]]));
  check('légendaire : 6 tirages — 40 % → 10, 40 % → 5, 20 % → 2 ; deux épiques',
    probabilitesDe('legendaire').tirages === 8 && egal(lignes('legendaire', 0), [['commune', 400, 10], ['rare', 400, 5], ['epique', 200, 2]])
    && egal(lignes('legendaire', 1), [['epique', 1000, 2]]) && probabilitesDe('legendaire').groupes[1].nombre === 2);
  check('un rang plus élevé donne plus, dans chaque catégorie',
    ['commune', 'rare', 'epique'].every((c) => { const m = ['bois', 'argent', 'or', 'legendaire'].map((t) => probabilitesDe(t).moyenne[c]); return m[0] < m[1] && m[1] < m[2] && m[2] < m[3]; }));
  check('« sur 100 coffres » : des nombres entiers, pour chaque coffre et chaque catégorie',
    egal(probabilitesDe('bois').surCent, { commune: 680, rare: 28, epique: 2 }) && egal(probabilitesDe('legendaire').surCent, { commune: 2400, rare: 1200, epique: 640 })
    && ['bois', 'argent', 'or', 'legendaire'].every((t) => Object.values(probabilitesDe(t).surCent).every(Number.isInteger)));

  const t = probabilitesDe('or');
  check('le tableau affiché dit tout : nom, genre des tirages, pour-cent, total de chaque groupe',
    t.coffre === 'or' && t.nom === 'Coffre d’or' && egal(t.groupes.map((g) => [g.genre, g.nombre, g.total]), [['ordinaire', 4, 1000], ['garanti', 1, 1000]])
    && t.groupes[0].lignes[1].pourCent === 30 && t.groupes[0].lignes[1].nom === 'Rare');
  t.groupes[0].lignes[0].pourMille = 1;
  check('… et c’est une copie : l’abîmer ne change rien au suivant', probabilitesDe('or').groupes[0].lignes[0].pourMille === 600);
  check('un coffre qui n’existe pas n’a pas de tableau',
    probabilitesDe('diamant') === null && probabilitesDe(undefined) === null && probabilitesDe('constructor') === null);
}

// ---------------------------------------------------------------------------
// 3. Le profil
// ---------------------------------------------------------------------------
console.log('\n--- Le profil ---');
{
  const p = profilNeuf();
  check('un profil neuf : version, Elo 0, ligue 1, compteurs à zéro',
    p.version === VERSION_PROFIL && p.version === 1 && p.elo === 0 && p.ligue === 1 && p.plusHauteLigue === 1
    && p.parties === 0 && p.victoires === 0 && p.defaites === 0 && p.egalites === 0 && !('pointsDeBataille' in p)
    && p.eclats === 0 && p.saison === 1 && egal(p.promotions, []) && egal(p.coffres, []) && egal(p.journal, []));
  check('… les dix-sept troupes au niveau 1, sans fragment',
    egal(Object.keys(p.troupes), DIX_SEPT) && DIX_SEPT.every((t) => egal(p.troupes[t], { niveau: 1, fragments: 0 })));
  check('… les dix troupes de base débloquées d’office, les avancées verrouillées',
    egal(p.debloquees, Object.fromEntries([...COMMUNES, ...RARES].map((t) => [t, 'base']))));
  check('… ses compteurs du jour : parties et abandons précoces (plus de plafond de coffres : chaque partie en donne un)',
    egal(p.jour, { date: '', parties: 0, abandonsPrecoces: 0, victoires: 0 }) && p.rechercheFermeeJusqua === 0);
  check('… les trois nouvelles y sont, verrouillées comme les autres avancées',
    NOUVELLES.every((t) => egal(p.troupes[t], { niveau: 1, fragments: 0 }) && !(t in p.debloquees)));
  const autre = profilNeuf();
  autre.troupes.archer.niveau = 3; autre.coffres.push({ type: 'or', origine: 'promotion' });
  check('deux profils neufs ne partagent rien', p.troupes.archer.niveau === 1 && p.coffres.length === 0 && egal(profilNeuf(), p));

  // Une histoire complète : achat, parties, coffres, améliorations, fin de saison.
  const alea = aleaDeGraine(11);
  let riche = debloquerParAchat(profilNeuf(), 'hydra', { valide: true }).profil;
  for (let n = 0; n < 45; n++) {
    riche = appliquerResultat(riche, partie(alea() < 0.7 ? 'victoire' : 'defaite', { jour: jourDe(Math.floor(n / 3)), instant: 1000 + n })).profil;
    while (riche.coffres.length > 2) riche = ouvrirCoffre(riche, 0, alea).profil;
    for (const type of DIX_SEPT) { const r = ameliorer(riche, type); if (!r.erreur) riche = r.profil; }
  }
  riche = finDeSaison(riche).profil;
  const texte = JSON.stringify(riche);
  const relu = JSON.parse(texte);
  check('le profil survit à un aller-retour JSON, champ pour champ', egal(relu, riche) && JSON.stringify(relu) === texte, `${texte.length} caractères`);
  check('… relu, il est toujours valide : la migration le rend tel quel', egal(migrerProfil(relu), riche));
  const suite = (depart) => {
    const a = aleaDeGraine(5);
    let q = depart;
    for (let n = 0; n < 12; n++) {
      q = appliquerResultat(q, partie(a() < 0.5 ? 'victoire' : 'defaite', { jour: jourDe(60 + n) })).profil;
      while (q.coffres.length) q = ouvrirCoffre(q, 0, a).profil;
    }
    return q;
  };
  check('… et la partie continue de la même façon sur l’original et sur la copie relue', egal(suite(riche), suite(relu)));
  check('un profil qui a vécu reste un profil valide', egal(migrerProfil(riche), riche) && riche.parties === 45 && riche.saison === 2
    && riche.debloquees.hydra === 'achat' && riche.ligue > 1 && riche.journal.length === R.profil.journal
    && DIX_SEPT.some((t) => riche.troupes[t].niveau > 1) && riche.coffres.length > 0,
    `ligue ${riche.ligue}, ${riche.elo} points, ${riche.operations} opérations`);

  // N'importe quoi en entrée.
  const boucle = { elo: 300 }; boucle.moi = boucle; boucle.journal = [boucle];
  const piege = {}; Object.defineProperty(piege, 'elo', { enumerable: true, get() { throw new Error('lecture impossible'); } });
  const abimes = [undefined, null, 42, 'profil', true, [], [1, 2], () => 1, {}, { version: 99 }, { elo: NaN }, { elo: Infinity },
    { elo: -50 }, { troupes: 7, debloquees: 'tout', coffres: {}, journal: 'x', jour: 3, semaine: [], saisons: 1, promotions: 'oui' },
    { troupes: { archer: null, militia: 5 }, coffres: [null, 3, {}, { type: 'x' }] }, boucle, piege,
    new Proxy({}, { get() { throw new Error('piège'); } })];
  let leve = null;
  const rendus = [];
  for (const abime of abimes) {
    try { rendus.push(migrerProfil(abime)); } catch (e) { leve = e; }
  }
  check('migrerProfil ne lève jamais d’erreur, quoi qu’on lui donne', leve === null && rendus.length === abimes.length, `${abimes.length} entrées abîmées`);
  check('… et rend toujours un profil valide, qui tient en JSON',
    rendus.every((r) => egal(migrerProfil(r), r) && egal(JSON.parse(JSON.stringify(r)), r) && r.version === 1 && egal(Object.keys(r.troupes), DIX_SEPT)));
  check('… ce qui n’est pas un profil donne un profil neuf', [undefined, null, 42, 'profil', [], {}].every((x) => egal(migrerProfil(x), profilNeuf())));
  check('… un objet illisible aussi', egal(migrerProfil(piege), profilNeuf()));

  const repare = migrerProfil({
    version: 99, elo: 312.7, ligue: 99, plusHauteLigue: 2, parties: 3, victoires: 10, defaites: -4, egalites: '2',
    pointsDeBataille: 57, eclats: 12.9, saison: 0, promotions: [3, 3, 'x', 1, 77, 2],
    coffres: [{ type: 'or', origine: 'promotion' }, { type: 'diamant' }, { type: 'bois', origine: 'ailleurs' }, 'bois'],
    troupes: { archer: { niveau: 12, fragments: -3 }, knight: { niveau: 2.9, fragments: 7.5 }, pavoisier: { niveau: 4, fragments: 9 }, dragon: { niveau: 2 } },
    debloquees: { villager: null, triton: 'vol', hydra: 'achat', catapult: 'base', pavoisier: 'achat', dragon: 'achat' },
    jour: { date: '7 octobre', coffresBois: 2, abandonsPrecoces: -1 }, semaine: { numero: 'x', jours: 99, coffre: 1 },
    rechercheFermeeJusqua: -5, journal: Array.from({ length: 80 }, (_, i) => ({ numero: i, op: 'partie', f: () => 1, n: NaN, t: 'x'.repeat(500) })),
  });
  check('un profil abîmé est remis d’aplomb : nombres bornés et entiers',
    repare.version === 1 && repare.elo === 312 && repare.ligue === 10 && repare.plusHauteLigue === 10 && repare.victoires === 10
    && repare.defaites === 0 && repare.egalites === 0 && repare.parties === 10 && repare.eclats === 12 && repare.saison === 1,
    JSON.stringify({ elo: repare.elo, ligue: repare.ligue, parties: repare.parties }));
  check('… les compteurs de l’ancienne règle des coffres (points de bataille, coffres de bois du jour) ne sont pas gardés',
    !('pointsDeBataille' in repare) && !('coffresBois' in repare.jour));
  check('… promotions sans doublon ni intrus, coffres inconnus écartés',
    egal(repare.promotions, [2, 3]) && egal(repare.coffres, [{ type: 'or', origine: 'promotion' }, { type: 'bois', origine: 'autre' }]));
  check('… niveaux et fragments ramenés dans leurs bornes, troupes inconnues écartées',
    egal(repare.troupes.archer, { niveau: 5, fragments: 0 }) && egal(repare.troupes.knight, { niveau: 2, fragments: 7 })
    && egal(Object.keys(repare.troupes), DIX_SEPT) && !('dragon' in repare.troupes));
  check('… une troupe de base reste débloquée, une origine invalide ne débloque rien',
    repare.debloquees.villager === 'base' && repare.debloquees.hydra === 'achat' && !('triton' in repare.debloquees)
    && !('catapult' in repare.debloquees) && !('dragon' in repare.debloquees));
  check('… le Pavoisier, qui existe désormais, se relit comme toute troupe avancée : son niveau, ses fragments, son achat',
    egal(repare.troupes.pavoisier, { niveau: 4, fragments: 9 }) && repare.debloquees.pavoisier === 'achat'
    && !('frondeur' in repare.debloquees) && !('sapeur' in repare.debloquees));
  check('… date illisible effacée, compteurs du jour bornés', repare.jour.date === '' && repare.jour.abandonsPrecoces === 0
    && egal(repare.semaine, { numero: 0, jours: 7, coffre: false }) && repare.rechercheFermeeJusqua === 0);
  check('… journal ramené à sa taille, sans rien qui ne tienne pas en JSON',
    repare.journal.length === R.profil.journal && repare.journal[0].numero === 50 && !('f' in repare.journal[0])
    && repare.journal[0].n === null && repare.journal[0].t.length === 64);
  check('une version inconnue garde ce qui se comprend', migrerProfil({ version: 99, elo: 300, ligue: 3, victoires: 12 }).elo === 300
    && migrerProfil({ version: 99, elo: 300, ligue: 3, victoires: 12 }).victoires === 12 && migrerProfil({ elo: 90 }).version === 1);
  const donne = geler({ elo: 120, ligue: 2, troupes: { archer: { niveau: 2, fragments: 4 } }, coffres: [{ type: 'bois', origine: 'victoire' }] });
  const avant = JSON.stringify(donne);
  const sorti = migrerProfil(donne);
  sorti.troupes.archer.niveau = 5; sorti.coffres.length = 0;
  check('migrerProfil ne touche pas à ce qu’on lui donne, et ne partage rien avec lui', JSON.stringify(donne) === avant);
}

// ---------------------------------------------------------------------------
// 4. Les ligues
// ---------------------------------------------------------------------------
console.log('\n--- Les ligues ---');
{
  const seuils = [0, 90, 240, 450, 750, 1150, 1650, 2300, 3100, 4000];
  check('ligueDe : chaque seuil ouvre sa ligue', seuils.every((s, i) => ligueDe(s) === i + 1), seuils.map((s) => `${s} → ${ligueDe(s)}`).join(', '));
  check('… un point sous le seuil, on est encore dans la précédente', seuils.slice(1).every((s, i) => ligueDe(s - 1) === i + 1));
  check('… un score absurde ne fait pas sortir du tableau', ligueDe(-50) === 1 && ligueDe(1e9) === 10 && ligueDe(NaN) === 1 && ligueDe(undefined) === 1);
  check('plafondDe : 1, 1, 2, 2, 3, 3, 4, 4, 5, 5', egal([1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map(plafondDe), [1, 1, 2, 2, 3, 3, 4, 4, 5, 5]));
  check('… une ligue hors du tableau est ramenée à la plus proche', plafondDe(0) === 1 && plafondDe(99) === 5 && plafondDe('x') === 1);
}

// ---------------------------------------------------------------------------
// 5. Le barème
// ---------------------------------------------------------------------------
console.log('\n--- Le barème ---');
{
  const neuf = geler(profilNeuf());
  const v = appliquerResultat(neuf, partie('victoire'));
  check('une victoire : +30', v.profil.elo === 30 && v.profil.parties === 1 && v.profil.victoires === 1
    && egal(parType(v.evenements, 'elo'), [{ type: 'elo', avant: 0, apres: 30, variation: 30, classee: true }]));
  check('… l’ancien profil n’est pas modifié, le nouveau est un autre objet',
    egal(neuf, profilNeuf()) && v.profil !== neuf && v.profil.troupes !== neuf.troupes && v.profil.coffres !== neuf.coffres);

  const base = geler(profilA(300));
  const d = appliquerResultat(base, partie('defaite'));
  check('une défaite : −15', d.profil.elo === 285 && d.profil.defaites === 1 && parType(d.evenements, 'elo')[0].variation === -15);
  const e = appliquerResultat(base, partie('egalite'));
  check('une égalité : 0', e.profil.elo === 300 && e.profil.egalites === 1 && e.profil.parties === 1 && parType(e.evenements, 'elo')[0].variation === 0);
  const bas = jouer({ ...profilNeuf(), elo: 10 }, 'DD');
  check('jamais sous 0 : de 10 on tombe à 0, et on y reste',
    bas.profil.elo === 0 && egal(parType(bas.evenements, 'elo').map((x) => x.variation), [-10, 0]) && bas.profil.defaites === 2);
  check('une victoire et deux défaites se compensent', jouer(base, 'VDD').profil.elo === 300 && jouer(base, 'DVD').profil.elo === 300);

  // Abandons.
  // (L'adversaire qui s'adapte, lui, ne lève pas le pied devant un abandon : test/adversaire-adapte.test.js.)
  const sansJournal = (p) => ({ ...p, journal: [], adversaire: null });
  const a = appliquerResultat(base, partie('abandon'));
  check('un abandon est une défaite : mêmes points, mêmes compteurs, même avancée vers le coffre',
    a.profil.elo === 285 && egal(sansJournal(a.profil), sansJournal(d.profil)));
  const aTot = appliquerResultat(base, partie('abandon', { duree: 45 }));
  check('… même avant deux minutes', aTot.profil.elo === 285 && aTot.profil.defaites === 1 && aTot.profil.jour.abandonsPrecoces === 1);
  const reste = appliquerResultat(base, partie('abandonAdverse', { duree: 120 }));
  check('l’adversaire abandonne après deux minutes : victoire, +30, coffre',
    reste.profil.elo === 330 && reste.profil.victoires === 1 && coffresDe(reste.profil, 'bois') === 1 && reste.profil.coffres[0].origine === 'victoire');
  const annulee = appliquerResultat(base, partie('abandonAdverse', { duree: 119 }));
  check('l’adversaire abandonne avant deux minutes : partie annulée, ni points ni coffre',
    annulee.profil.elo === 300 && annulee.profil.parties === 0 && annulee.profil.victoires === 0 && annulee.profil.coffres.length === 0
    && annulee.profil.coffres.length === 0 && egal(annulee.evenements, [{ type: 'partieAnnulee', raison: 'abandonAdversePrecoce' }]));
  check('… une durée illisible ne donne rien non plus', appliquerResultat(base, partie('abandonAdverse', { duree: undefined })).profil.elo === 300);
  const coupee = appliquerResultat(base, partie('annulee'));
  check('une partie annulée (les deux coupés, panne du serveur) ne change ni le score ni les compteurs',
    egal({ ...coupee.profil, journal: [], operations: 0, jour: base.jour }, { ...base, journal: [], operations: 0 })
    && egal(coupee.evenements, [{ type: 'partieAnnulee', raison: 'annulee' }]));
  const inconnue = appliquerResultat(base, { issue: 'triomphe' });
  check('une issue inconnue est refusée sans rien changer', inconnue.erreur === 'issue' && egal(inconnue.profil, base) && inconnue.evenements.length === 0
    && appliquerResultat(base, null).erreur === 'issue' && appliquerResultat(base).erreur === 'issue');
  check('appliquerResultat remet d’aplomb un profil abîmé avant de compter', appliquerResultat('n’importe quoi', partie('victoire')).profil.elo === 30);
}

// ---------------------------------------------------------------------------
// 6. Promotion
// ---------------------------------------------------------------------------
console.log('\n--- Promotion ---');
{
  const deux = jouer(profilNeuf(), 'VV');
  check('deux victoires : 60 points, toujours en ligue 1', deux.profil.elo === 60 && deux.profil.ligue === 1 && parType(deux.evenements, 'promotion').length === 0);
  const trois = appliquerResultat(geler(deux.profil), partie('victoire'));
  const p = trois.profil;
  check('la troisième atteint le seuil : promotion immédiate en ligue 2',
    p.elo === 90 && p.ligue === 2 && p.plusHauteLigue === 2
    && egal(parType(trois.evenements, 'promotion'), [{ type: 'promotion', de: 1, a: 2, nom: 'Pierre', plafond: 1 }]));
  check('… avec sa récompense : coffre d’or et titre « Recrue »',
    egal(parType(trois.evenements, 'recompensePromotion'), [{ type: 'recompensePromotion', ligue: 2, coffre: 'or', cadeaux: ['ligues.recrue'] }])
    && p.pieces.includes('ligues.recrue') && egal(parType(trois.evenements, 'piece'), [{ type: 'piece', piece: 'ligues.recrue', origine: 'ligue', doublon: false, eclats: 0 }])
    && coffresDe(p, 'or') === 1 && p.coffres.find((c) => c.type === 'or').origine === 'promotion' && egal(p.promotions, [2]));
  check('… et la troupe de la ligue : l’Atlante, débloqué par la ligue',
    p.debloquees.triton === 'ligue' && egal(parType(trois.evenements, 'troupeDebloquee'), [{ type: 'troupeDebloquee', troupe: 'triton', origine: 'ligue' }]));
  // (L'adversaire d'abord : cette troisième victoire lui rend toute sa force — js/adversaire.js, il part de trois crans plus bas.)
  check('… les événements disent tout, dans l’ordre',
    egal(trois.evenements.map((x) => x.type), ['adversaire', 'elo', 'promotion', 'recompensePromotion', 'coffre', 'piece', 'couronnes', 'troupeDebloquee', 'coffre', 'pointsDeSaison']),
    trois.evenements.map((x) => x.type).join(', '));
  check('… dont les 50 Couronnes de la nouvelle ligue (voir test/boutique.test.js)',
    p.couronnes === R.boutique.parLigue && egal(parType(trois.evenements, 'couronnes'), [{ type: 'couronnes', variation: 50, origine: 'ligue', total: 50 }]));
  check('… le plafond de la ligue 2 est encore 1 : l’ouvrier ne bouge pas', p.troupes.villager.niveau === 1 && parType(trois.evenements, 'ouvrierAuPlafond').length === 0);

  // L'ouvrier monte d'office quand le plafond se relève.
  const avant3 = { ...jouer(p, 'VVVV', { jour: jourDe(3) }).profil };
  avant3.troupes = { ...avant3.troupes, villager: { niveau: 1, fragments: 17 } };
  const huit = appliquerResultat(avant3, partie('victoire', { jour: jourDe(3) }));
  check('ligue 3 à 240 points : le plafond passe à 2 et l’ouvrier y monte d’office, sans dépenser ses fragments',
    huit.profil.elo === 240 && huit.profil.ligue === 3 && egal(huit.profil.troupes.villager, { niveau: 2, fragments: 17 })
    && egal(parType(huit.evenements, 'ouvrierAuPlafond'), [{ type: 'ouvrierAuPlafond', troupe: 'villager', de: 1, a: 2 }])
    && huit.profil.debloquees.horseArcher === 'ligue');
  const dejaHaut = { ...avant3, troupes: { ...avant3.troupes, villager: { niveau: 4, fragments: 0 } } };
  check('… un ouvrier déjà au-dessus du plafond n’est pas rabaissé',
    appliquerResultat(dejaHaut, partie('victoire', { jour: jourDe(3) })).profil.troupes.villager.niveau === 4);
  const montee = jouer(profilA(720), 'V');
  check('ligue 5 à 750 points : coffre légendaire, Hydre, ouvrier au niveau 3',
    montee.profil.ligue === 5 && coffresDe(montee.profil, 'legendaire') === 1 && montee.profil.debloquees.hydra === 'ligue'
    && montee.profil.troupes.villager.niveau === 3 && parType(montee.evenements, 'recompensePromotion')[0].cadeaux[0] === 'ligues.capitaine');

  // La récompense ne se donne qu'une fois.
  const chute = jouer(profilA(750), 'DDDDD');
  const retour = jouer(chute.profil, 'VVV', { jour: jourDe(9) });
  check('redescendu puis remonté : la promotion est annoncée, sa récompense n’est pas redonnée',
    chute.profil.ligue === 4 && retour.profil.ligue === 5 && retour.profil.elo === 765
    && parType(retour.evenements, 'promotion').length === 1 && parType(retour.evenements, 'recompensePromotion').length === 0
    && coffresDe(retour.profil, 'legendaire') === 0 && egal(retour.profil.promotions, [2, 3, 4, 5])
    && parType(retour.evenements, 'troupeDebloquee').length === 0);

  // Un profil en retard sur les règles.
  const rattrape = regulariser(geler({ ...profilNeuf(), elo: 500 }));
  check('regulariser donne d’un coup tout ce qui est dû : trois promotions, trois coffres d’or, trois troupes, l’ouvrier',
    rattrape.profil.ligue === 4 && egal(parType(rattrape.evenements, 'promotion').map((x) => x.a), [2, 3, 4])
    && coffresDe(rattrape.profil, 'or') === 3 && egal(rattrape.profil.promotions, [2, 3, 4])
    && egal(parType(rattrape.evenements, 'troupeDebloquee').map((x) => x.troupe), ['triton', 'horseArcher', 'catapult'])
    && rattrape.profil.troupes.villager.niveau === 2);
  const encore = regulariser(rattrape.profil);
  check('… et rien de plus la fois suivante', encore.evenements.length === 0 && egal(encore.profil, rattrape.profil));
  check('… un profil neuf n’a rien à rattraper', regulariser(profilNeuf()).evenements.length === 0);
}

// ---------------------------------------------------------------------------
// 7. Rétrogradation
// ---------------------------------------------------------------------------
console.log('\n--- Rétrogradation ---');
{
  const fer = jouer(profilA(450), 'D'.repeat(40));
  check('ligues 1 à 4 : des planchers — 40 défaites en ligue 4 ramènent à 0 point sans changer de ligue',
    fer.profil.elo === 0 && fer.profil.ligue === 4 && parType(fer.evenements, 'retrogradation').length === 0 && fer.profil.plusHauteLigue === 4);
  const bronze = jouer(profilA(240), 'D'.repeat(20));
  check('… de même en ligue 3', bronze.profil.ligue === 3 && bronze.profil.elo === 0);

  const quatre = jouer(profilA(750), 'DDDD');
  check('ligue 5 : quatre défaites de marge — à 690, on y est encore',
    quatre.profil.elo === 690 && quatre.profil.ligue === 5 && parType(quatre.evenements, 'retrogradation').length === 0);
  const cinq = appliquerResultat(quatre.profil, partie('defaite'));
  check('… la cinquième passe sous seuil − 60 : rétrogradation en ligue 4',
    cinq.profil.elo === 675 && cinq.profil.ligue === 4
    && egal(parType(cinq.evenements, 'retrogradation'), [{ type: 'retrogradation', de: 5, a: 4, nom: 'Fer', plafond: 2 }]));
  check('… la plus haute ligue atteinte reste au profil, la troupe et le niveau de l’ouvrier aussi',
    cinq.profil.plusHauteLigue === 5 && cinq.profil.debloquees.hydra === 'ligue' && cinq.profil.troupes.villager.niveau === 3);
  check('… en classé, l’ouvrier joue alors au plafond de la ligue 4', niveauEffectif(cinq.profil, 'villager', { mode: 'classe' }) === 2);
  const suiteEnFer = jouer(cinq.profil, 'D'.repeat(50));
  check('… et une fois en ligue 4, on ne descend plus', suiteEnFer.profil.ligue === 4 && suiteEnFer.profil.elo === 0);

  const or = jouer(profilA(1150), 'DDDD');
  check('ligue 6 : à 1 090 on y reste, à 1 075 on redescend en ligue 5',
    or.profil.elo === 1090 && or.profil.ligue === 6 && jouer(or.profil, 'D').profil.ligue === 5 && jouer(or.profil, 'D').profil.elo === 1075);
  const yoyo = jouer(jouer(or.profil, 'D').profil, 'VV');
  check('… pour remonter, il faut repasser le seuil, pas seulement la marge',
    yoyo.profil.elo === 1135 && yoyo.profil.ligue === 5 && jouer(yoyo.profil, 'V').profil.ligue === 6);
}

// ---------------------------------------------------------------------------
// 8. Troupes avancées : la ligue OU le nombre de parties
// ---------------------------------------------------------------------------
console.log('\n--- Troupes avancées gratuites ---');
{
  const neuf = jouer(profilNeuf(), 'D'.repeat(9));
  const dix = appliquerResultat(neuf.profil, partie('defaite'));
  check('dix parties sans une victoire : l’Atlante se débloque par le nombre de parties',
    !neuf.profil.debloquees.triton && dix.profil.ligue === 1 && dix.profil.debloquees.triton === 'parties'
    && egal(parType(dix.evenements, 'troupeDebloquee'), [{ type: 'troupeDebloquee', troupe: 'triton', origine: 'parties' }]));
  const longue = jouer(dix.profil, 'D'.repeat(70), { jour: jourDe(4) });
  const jalons = parType(longue.evenements, 'troupeDebloquee').map((x) => x.troupe);
  check('… puis l’Archer monté à 25, la Catapulte à 50, l’Hydre à 80',
    egal(jalons, ['horseArcher', 'catapult', 'hydra']) && longue.profil.parties === 80 && longue.profil.ligue === 1
    && ['horseArcher', 'catapult', 'hydra'].every((t) => longue.profil.debloquees[t] === 'parties'));
  const a24 = jouer(dix.profil, 'D'.repeat(14)).profil;
  check('… pas une partie plus tôt', a24.parties === 24 && !a24.debloquees.horseArcher && jouer(a24, 'D').profil.debloquees.horseArcher === 'parties');
  check('quand la ligue arrive d’abord, c’est elle qui débloque', jouer(profilNeuf(), 'VVV').profil.debloquees.triton === 'ligue');
  const gagnee = jouer(dix.profil, 'VVV');
  check('une troupe déjà débloquée ne l’est pas une seconde fois',
    gagnee.profil.ligue === 2 && gagnee.profil.debloquees.triton === 'parties' && parType(gagnee.evenements, 'troupeDebloquee').length === 0);


  // Les trois nouvelles : comme les quatre autres, la ligue OU les parties.
  const suite = jouer(longue.profil, 'D'.repeat(170), { jour: jourDe(5) });
  check('les trois nouvelles par le nombre de parties : le Pavoisier à 130, le Frondeur à 180, le Sapeur à 250',
    egal(parType(suite.evenements, 'troupeDebloquee').map((x) => [x.troupe, x.origine]), NOUVELLES.map((t) => [t, 'parties']))
    && suite.profil.parties === 250 && suite.profil.ligue === 1 && NOUVELLES.every((t) => suite.profil.debloquees[t] === 'parties'));
  const a129 = jouer(longue.profil, 'D'.repeat(49)).profil, a179 = jouer(a129, 'D'.repeat(50)).profil, a249 = jouer(a179, 'D'.repeat(70)).profil;
  check('… pas une partie plus tôt',
    a129.parties === 129 && !a129.debloquees.pavoisier && jouer(a129, 'D').profil.debloquees.pavoisier === 'parties'
    && a179.parties === 179 && !a179.debloquees.frondeur && jouer(a179, 'D').profil.debloquees.frondeur === 'parties'
    && a249.parties === 249 && !a249.debloquees.sapeur && jouer(a249, 'D').profil.debloquees.sapeur === 'parties');
  const enLigue = (elo) => regulariser({ ...profilNeuf(), elo }).profil;
  check('… par la ligue : rien en ligue 5, le Pavoisier en 6, le Frondeur en 7, le Sapeur en 8',
    egal([750, 1150, 1650, 2300].map((elo) => NOUVELLES.filter((t) => enLigue(elo).debloquees[t] === 'ligue')),
      [[], ['pavoisier'], ['pavoisier', 'frondeur'], NOUVELLES])
    && egal([1149, 1649, 2299].map((elo) => NOUVELLES.filter((t) => enLigue(elo).debloquees[t])), [[], ['pavoisier'], ['pavoisier', 'frondeur']]));
  const promue = appliquerResultat(profilA(1120), partie('victoire'));
  check('… la victoire qui fait entrer en ligue 6 annonce le Pavoisier',
    promue.profil.ligue === 6 && egal(parType(promue.evenements, 'troupeDebloquee'), [{ type: 'troupeDebloquee', troupe: 'pavoisier', origine: 'ligue' }]));

  const sommet = regulariser({ ...profilNeuf(), elo: 4200, parties: 600, victoires: 400, defaites: 200 });
  check('en ligue 10, les sept troupes avancées sont débloquées, par la ligue : plus rien à débloquer',
    sommet.profil.ligue === 10 && egal(Object.keys(sommet.profil.debloquees).sort(), [...DIX_SEPT].sort())
    && EPIQUES.every((t) => sommet.profil.debloquees[t] === 'ligue')
    && egal(parType(sommet.evenements, 'troupeDebloquee').map((x) => x.troupe), EPIQUES));
  check('… les ligues 6, 7 et 8 donnent aussi leur coffre', coffresDe(sommet.profil, 'or') === 6 && coffresDe(sommet.profil, 'legendaire') === 3);

  // Un profil rangé avant l'arrivée des trois troupes : ni leur niveau, ni leur
  // déblocage n'y figurent.
  const ancien = (elo, parties = 0) => {
    const q = regulariser({ ...profilNeuf(), elo, parties, defaites: parties }).profil;
    for (const t of NOUVELLES) { delete q.troupes[t]; delete q.debloquees[t]; }
    return JSON.parse(JSON.stringify(q));
  };
  const relu = migrerProfil(ancien(800));
  check('un profil d’avant les trois troupes se relit sans erreur : elles y entrent au niveau 1, verrouillées',
    relu.ligue === 5 && egal(Object.keys(relu.troupes), DIX_SEPT) && NOUVELLES.every((t) => egal(relu.troupes[t], { niveau: 1, fragments: 0 }) && !(t in relu.debloquees))
    && relu.debloquees.hydra === 'ligue' && egal(regulariser(ancien(800)).evenements, []));
  const reluHaut = regulariser(ancien(1700)), reluVieux = regulariser(ancien(0, 200));
  check('… et reçoit celles dont il remplit déjà la condition : la ligue 7, ou 200 parties jouées',
    egal(parType(reluHaut.evenements, 'troupeDebloquee').map((x) => [x.troupe, x.origine]), [['pavoisier', 'ligue'], ['frondeur', 'ligue']])
    && !reluHaut.profil.debloquees.sapeur
    && egal(parType(reluVieux.evenements, 'troupeDebloquee').map((x) => [x.troupe, x.origine]), [['pavoisier', 'parties'], ['frondeur', 'parties']])
    && !reluVieux.profil.debloquees.sapeur);
}

// ---------------------------------------------------------------------------
// 9. Les coffres gagnés en jouant
// ---------------------------------------------------------------------------
console.log('\n--- Coffres : un par partie, et celui de la semaine ---');
{
  // Chaque partie donne un coffre, gagnée ou perdue ; son rang se tire dans la table de l'issue.
  const coffreTire = (issue, tirage) => appliquerResultat(profilNeuf(), partie(issue, { alea: () => tirage })).profil.coffres[0];
  check('une victoire, une défaite, une égalité : un coffre chacune, qui porte l’issue de la partie',
    ['victoire', 'defaite', 'egalite'].every((issue) => {
      const r = appliquerResultat(profilNeuf(), partie(issue));
      return r.profil.coffres.length === 1 && r.profil.coffres[0].origine === issue
        && egal(parType(r.evenements, 'coffre'), [{ type: 'coffre', coffre: r.profil.coffres[0].type, origine: issue }]);
    }));
  check('victoire : bois sous 20 %, argent jusqu’à 55 %, or jusqu’à 90 %, légendaire au-delà',
    egal([0, 0.199, 0.2, 0.549, 0.55, 0.899, 0.9, 0.999].map((t) => coffreTire('victoire', t).type), ['bois', 'bois', 'argent', 'argent', 'or', 'or', 'legendaire', 'legendaire']));
  check('défaite : bois sous 65 %, argent jusqu’à 90 %, or au-delà — jamais de légendaire',
    egal([0, 0.649, 0.65, 0.899, 0.9, 0.999].map((t) => coffreTire('defaite', t).type), ['bois', 'bois', 'argent', 'argent', 'or', 'or']));
  check('égalité : bois sous 45 %, argent jusqu’à 75 %, or jusqu’à 95 %, légendaire au-delà',
    egal([0.449, 0.45, 0.749, 0.75, 0.949, 0.95].map((t) => coffreTire('egalite', t).type), ['bois', 'argent', 'argent', 'or', 'or', 'legendaire']));
  check('un abandon après deux minutes est une défaite : son coffre se tire dans la table de la défaite',
    coffreTire('abandon', 0.95).type === 'or' && coffreTire('abandon', 0.95).origine === 'defaite');
  check('un tirage qui n’est pas un nombre de [0, 1) vaut le premier rang : rien ne casse',
    [NaN, -1, 1, 7, 'x', undefined, null].every((t) => coffreTire('victoire', t).type === 'bois'));
  const hasard = aleaDeGraine(2026);
  const vus = { victoire: {}, defaite: {}, egalite: {} };
  for (const issue of Object.keys(vus)) {
    for (let i = 0; i < 20000; i++) {
      const rang = appliquerResultat(profilNeuf(), partie(issue, { alea: hasard })).profil.coffres[0].type;
      vus[issue][rang] = (vus[issue][rang] || 0) + 1;
    }
  }
  const RANGS = ['bois', 'argent', 'or', 'legendaire'];
  check('sur 20 000 parties de chaque issue, les fréquences sont celles des tables, à un point près',
    Object.keys(vus).every((issue) => RANGS.every((rang) => proche((vus[issue][rang] || 0) / 200, R.sources.partie[issue][rang], 1))),
    Object.keys(vus).map((issue) => `${issue} ${RANGS.map((rang) => ((vus[issue][rang] || 0) / 200).toFixed(1)).join(' / ')}`).join(' · '));
  check('… et une défaite n’a jamais donné de coffre légendaire', !vus.defaite.legendaire);
  const sansTirage = (id) => appliquerResultat(profilNeuf(), { issue: 'victoire', duree: 600, contreOrdinateur: false, jour: jourDe(2), id }).profil.coffres[0].type;
  check('sans tirage fourni, le coffre ne dépend que de la partie : la même, recomptée ailleurs, donne le même',
    sansTirage('partie-a') === sansTirage('partie-a') && new Set(Array.from({ length: 60 }, (_, i) => sansTirage(`partie-${i}`))).size >= 3);
  const dix = jouer(profilNeuf(), 'DDDDDDDDDD');
  check('dix parties dans la journée : dix coffres — plus de plafond par jour',
    dix.profil.coffres.length === 10 && dix.profil.coffres.every((c) => c.origine === 'defaite') && dix.profil.jour.parties === 10);
  const cinq = jouer(profilNeuf(), 'VVVVV');
  check('cinq victoires : cinq coffres de partie, plus ceux de la promotion',
    cinq.profil.coffres.filter((c) => c.origine === 'victoire').length === 5 && cinq.profil.coffres.filter((c) => c.origine === 'promotion').length === 1);
  const recule = appliquerResultat(cinq.profil, partie('victoire', { jour: jourDe(1) }));
  check('reculer l’horloge ne ramène pas au jour d’avant', recule.profil.jour.date === jourDe(2) && recule.profil.jour.parties === 6);

  // Or : trois jours joués dans la semaine (du lundi au dimanche).
  check('le 5 octobre 2026 est bien un lundi', new Date(LUNDI).getUTCDay() === 1 && jourDe(0) === '2026-10-05' && jourDe(7) === '2026-10-12');
  let p = profilNeuf();
  const semaine = [];
  for (const n of [0, 0, 0, 1, 2, 2, 3, 6]) {
    const r = appliquerResultat(p, partie('defaite', { jour: jourDe(n) }));
    p = r.profil;
    semaine.push(r.evenements.filter((x) => x.type === 'coffre' && x.origine === 'semaine').length);
  }
  check('trois parties le même jour ne font pas trois jours ; le coffre d’or arrive au troisième jour joué',
    egal(semaine, [0, 0, 0, 0, 1, 0, 0, 0]) && coffresDe(p, 'or') === 1 && p.coffres.find((c) => c.type === 'or').origine === 'semaine',
    semaine.join(' '));
  check('… un seul par semaine, même en jouant cinq jours', p.semaine.jours === 5 && p.semaine.coffre === true);
  for (const n of [7, 8]) p = appliquerResultat(p, partie('defaite', { jour: jourDe(n) })).profil;
  const troisieme = appliquerResultat(p, partie('defaite', { jour: jourDe(13) }));
  check('la semaine suivante repart de zéro : lundi, mardi, puis dimanche — un second coffre',
    coffresDe(p, 'or') === 1 && coffresDe(troisieme.profil, 'or') === 2 && troisieme.profil.semaine.jours === 3);
  const cheval = jouer(jouer(jouer(profilNeuf(), 'D', { jour: jourDe(5) }).profil, 'D', { jour: jourDe(6) }).profil, 'D', { jour: jourDe(7) });
  check('samedi, dimanche, lundi : trois jours de suite mais deux semaines, pas de coffre', coffresDe(cheval.profil, 'or') === 0 && cheval.profil.semaine.jours === 1);
  let annulees = profilNeuf();
  for (const n of [0, 1, 2, 3]) annulees = appliquerResultat(annulees, partie('annulee', { jour: jourDe(n) })).profil;
  check('une partie annulée ne compte pas comme un jour joué', coffresDe(annulees, 'or') === 0 && annulees.semaine.jours === 0);
  const bissextile = jouer(jouer(jouer(profilNeuf(), 'D', { jour: '2028-02-28' }).profil, 'D', { jour: '2028-02-29' }).profil, 'D', { jour: '2028-03-01' });
  check('le calendrier tient les années bissextiles : lundi 28 février, mardi 29, mercredi 1er mars 2028',
    new Date(Date.UTC(2028, 1, 28)).getUTCDay() === 1 && coffresDe(bissextile.profil, 'or') === 1);
}

// ---------------------------------------------------------------------------
// 10. Contre l'ordinateur
// ---------------------------------------------------------------------------
console.log('\n--- Contre l’ordinateur ---');
{
  const fer = appliquerResultat(profilA(720), partie('victoire', { contreOrdinateur: true }));
  check('jusqu’à la ligue 4, la partie contre l’ordinateur compte normalement — promotion comprise',
    fer.profil.elo === 750 && fer.profil.ligue === 5 && parType(fer.evenements, 'elo')[0].classee === true);
  const perdue = appliquerResultat(profilA(300), partie('defaite', { contreOrdinateur: true }));
  check('… une défaite y coûte ses 15 points', perdue.profil.elo === 285);
  const argent = appliquerResultat(profilA(780), partie('victoire', { contreOrdinateur: true }));
  check('à partir de la ligue 5, elle ne rapporte que des coffres : l’Elo ne bouge pas',
    argent.profil.elo === 780 && egal(parType(argent.evenements, 'elo'), [{ type: 'elo', avant: 780, apres: 780, variation: 0, classee: false }])
    && coffresDe(argent.profil, 'bois') === 1 && argent.profil.coffres[0].origine === 'victoire' && argent.profil.parties === 1 && argent.profil.victoires === 1);
  const revers = appliquerResultat(profilA(780), partie('defaite', { contreOrdinateur: true }));
  check('… une défaite n’y coûte rien et donne quand même son coffre', revers.profil.elo === 780 && revers.profil.coffres.length === 1 && revers.profil.coffres[0].origine === 'defaite');
  check('… contre un joueur, la même partie compte', appliquerResultat(profilA(780), partie('victoire')).profil.elo === 810);
}

// ---------------------------------------------------------------------------
// 11. Abandons précoces et déconnexions
// ---------------------------------------------------------------------------
console.log('\n--- Abandons précoces, déconnexions ---');
{
  const tot = (instant) => partie('abandon', { duree: 30, instant });
  let p = profilA(300);
  const fermetures = [];
  for (const instant of [1000, 1100, 1200]) {
    const r = appliquerResultat(p, tot(instant));
    p = r.profil;
    fermetures.push(parType(r.evenements, 'rechercheFermee'));
  }
  check('deux abandons avant deux minutes ne ferment rien', fermetures[0].length === 0 && fermetures[1].length === 0);
  check('le troisième de la journée ferme la recherche dix minutes',
    egal(fermetures[2], [{ type: 'rechercheFermee', secondes: 600, jusqua: 1800 }]) && p.rechercheFermeeJusqua === 1800 && p.jour.abandonsPrecoces === 3);
  check('… chacun a coûté ses 15 points', p.elo === 255 && p.defaites === 3);
  check('rechercheFermee dit le temps qui reste, puis 0',
    rechercheFermee(p, 1200) === 600 && rechercheFermee(p, 1500) === 300 && rechercheFermee(p, 1800) === 0 && rechercheFermee(p, 5000) === 0
    && rechercheFermee(profilNeuf(), 1200) === 0);
  const sansHeure = appliquerResultat(appliquerResultat(appliquerResultat(profilA(300), tot()).profil, tot()).profil, tot());
  check('sans heure, l’événement suffit : dix minutes, à dater par celui qui a l’horloge',
    egal(parType(sansHeure.evenements, 'rechercheFermee'), [{ type: 'rechercheFermee', secondes: 600, jusqua: null }]) && sansHeure.profil.rechercheFermeeJusqua === 0);
  let tardifs = profilA(300);
  for (let i = 0; i < 4; i++) tardifs = appliquerResultat(tardifs, partie('abandon', { duree: 120, instant: 50 })).profil;
  check('un abandon après deux minutes n’est pas précoce', tardifs.jour.abandonsPrecoces === 0 && tardifs.rechercheFermeeJusqua === 0 && tardifs.elo === 240);
  const demain = appliquerResultat(p, partie('abandon', { duree: 30, instant: 90000, jour: jourDe(3) }));
  check('le lendemain, le compteur d’abandons repart', demain.profil.jour.abandonsPrecoces === 1 && parType(demain.evenements, 'rechercheFermee').length === 0);

  check('déconnexion : 30 secondes de pause, 60 au plus par joueur ; au-delà, c’est un abandon',
    pauseAccordee(0) === 30 && pauseAccordee(30) === 30 && pauseAccordee(45) === 15 && pauseAccordee(60) === 0 && pauseAccordee(90) === 0
    && pauseAccordee(undefined) === 30);
}

// ---------------------------------------------------------------------------
// 12. Ouvrir un coffre : la procédure
// ---------------------------------------------------------------------------
console.log('\n--- Ouvrir un coffre ---');
{
  // Argent : commune sous 750, rare sous 950, épique au-delà.
  const depart = geler(avecCoffre(profilNeuf(), 'argent'));
  const alea = aleaEcrit(0.1, 0, 0.9, 0.99, 0.99, 0.5);
  const o = ouvrirCoffre(depart, 0, alea);
  // (Après ses trois tirages de fragments, le coffre tire son emblème : deux nombres de plus. Voir test/collections.test.js.)
  check('un coffre d’argent : trois tirages, deux nombres de hasard chacun — puis deux pour son emblème',
    o.coffre === 'argent' && o.tirages.length === 3 && o.pieces.length === 1 && alea.appels() === 8);
  check('un coffre de bois : deux tirages', ouvrirCoffre(avecCoffre(profilNeuf(), 'bois'), 0, aleaEcrit()).tirages.length === 2);
  check('… la catégorie vient de la table, la troupe du second nombre, la quantité est fixe',
    egal(o.tirages[0], { genre: 'ordinaire', tiree: 'commune', categorie: 'commune', troupe: 'villager', fragments: 5, eclats: 0 })
    && egal(o.tirages[1], { genre: 'ordinaire', tiree: 'rare', categorie: 'rare', troupe: 'ram', fragments: 2, eclats: 0 }),
    JSON.stringify(o.tirages.map((t) => [t.tiree, t.troupe, t.fragments])));
  check('… épique sans troupe épique débloquée : le tirage passe à la catégorie du dessous, quantité comprise',
    egal(o.tirages[2], { genre: 'ordinaire', tiree: 'epique', categorie: 'rare', troupe: 'crossbowman', fragments: 2, eclats: 0 }));
  check('… les fragments sont au profil, le coffre n’y est plus, l’ancien profil n’a pas bougé',
    o.profil.troupes.villager.fragments === 5 && o.profil.troupes.ram.fragments === 2 && o.profil.troupes.crossbowman.fragments === 2
    && o.profil.coffres.length === 0 && depart.coffres.length === 1 && depart.troupes.villager.fragments === 0);
  check('… l’événement résume ce que le coffre a donné',
    egal(o.evenements[0], { type: 'coffreOuvert', coffre: 'argent', origine: 'victoire', fragments: { villager: 5, ram: 2, crossbowman: 2 },
      eclats: FIXES.argent, pieces: [o.pieces[0].piece] }));
  const limites = ouvrirCoffre(avecCoffre(toutDebloque(), 'argent', 'argent'), 0, aleaEcrit(0.7495, 0, 0.7505, 0, 0.9495, 0));
  const hautes = ouvrirCoffre(avecCoffre(toutDebloque(), 'argent'), 0, aleaEcrit(0.9505, 0, 0.9999, 0.9999, 0, 0));
  check('les bornes de la table : 749 commune, 750 et 949 rare, 950 et 999 épique, 0 commune',
    egal(limites.tirages.map((t) => t.tiree), ['commune', 'rare', 'rare']) && egal(hautes.tirages.map((t) => t.tiree), ['epique', 'epique', 'commune']));
  check('… avec les épiques débloquées, l’épique donne 1 fragment d’épique : de la première, l’Atlante, à la dernière, le Sapeur',
    hautes.tirages[0].troupe === 'triton' && hautes.tirages[0].fragments === 1 && hautes.tirages[1].troupe === 'sapeur' && hautes.tirages[1].fragments === 1);
  const epique = (profil, nombre) => ouvrirCoffre(avecCoffre(profil, 'bois'), 0, aleaEcrit(0.99, nombre)).tirages[0].troupe;
  check('… les sept épiques se partagent le tirage à parts égales, les trois nouvelles comprises',
    egal([0, 1, 2, 3, 4, 5, 6].map((i) => epique(toutDebloque(), (i + 0.5) / 7)), EPIQUES));
  const sansLesNouvelles = toutDebloque();
  for (const t of NOUVELLES) delete sansLesNouvelles.debloquees[t];
  check('… verrouillées, les trois nouvelles ne sortent pas : le tirage épique reste entre les quatre autres',
    egal([0, 1, 2, 3].map((i) => epique(sansLesNouvelles, (i + 0.5) / 4)), ['triton', 'horseArcher', 'catapult', 'hydra'])
    && epique(sansLesNouvelles, 0.9999) === 'hydra');
  check('… on ouvre le coffre désigné, les autres attendent', limites.profil.coffres.length === 1
    && ouvrirCoffre(avecCoffre(profilNeuf(), 'bois', 'or', 'argent'), 1, aleaEcrit()).coffre === 'or'
    && egal(ouvrirCoffre(avecCoffre(profilNeuf(), 'bois', 'or', 'argent'), 1, aleaEcrit()).profil.coffres.map((c) => c.type), ['bois', 'argent']));

  // À chances égales, parmi les troupes débloquées qui ne sont pas au maximum.
  const choix = (profil, nombre) => ouvrirCoffre(avecCoffre(profil, 'bois'), 0, aleaEcrit(0.1, nombre)).tirages[0].troupe;
  check('à chances égales : le second nombre partage la catégorie en parts égales',
    egal([0, 0.19, 0.2, 0.45, 0.6, 0.85, 0.999].map((n) => choix(profilNeuf(), n)), ['villager', 'villager', 'militia', 'spearman', 'archer', 'scout', 'scout']));
  const milicienMax = profilNeuf();
  milicienMax.troupes.militia.niveau = 5;
  check('une troupe au niveau maximum n’est plus tirée',
    egal([0, 0.25, 0.5, 0.75].map((n) => choix(milicienMax, n)), ['villager', 'spearman', 'archer', 'scout']));
  const uneEpique = profilNeuf();
  uneEpique.debloquees.hydra = 'achat';
  check('une troupe verrouillée non plus : seule l’Hydre débloquée, tout tirage épique est pour elle',
    [0, 0.5, 0.99].every((n) => ouvrirCoffre(avecCoffre(uneEpique, 'bois'), 0, aleaEcrit(0.99, n)).tirages[0].troupe === 'hydra'));

  // Repli, puis éclats.
  const raresMax = profilNeuf();
  for (const t of RARES) raresMax.troupes[t].niveau = 5;
  const repli = ouvrirCoffre(avecCoffre(raresMax, 'legendaire'), 0, aleaEcrit(0.5, 0)).tirages[0];
  check('toutes les rares au maximum : le tirage rare passe aux communes, avec la quantité des communes',
    egal(repli, { genre: 'ordinaire', tiree: 'rare', categorie: 'commune', troupe: 'villager', fragments: 10, eclats: 0 }));
  const communesMax = toutDebloque();
  for (const t of COMMUNES) communesMax.troupes[t].niveau = 5;
  const perdu = ouvrirCoffre(avecCoffre(communesMax, 'argent'), 0, aleaEcrit(0.1, 0, 0.9, 0, 0.99, 0));
  check('toutes les communes au maximum : rien en dessous, le tirage monte aux rares, avec la quantité des rares — aucun éclat',
    egal(perdu.tirages[0], { genre: 'ordinaire', tiree: 'commune', categorie: 'rare', troupe: 'knight', fragments: 2, eclats: 0 })
    && perdu.tirages[1].troupe === 'knight' && perdu.tirages[2].troupe === 'triton' && eclatsDesFragments(perdu) === 0
    && perdu.profil.eclats === FIXES.argent && perdu.evenements[0].eclats === FIXES.argent);
  const resteLHydre = toutDebloque();
  for (const t of DIX_SEPT) if (t !== 'hydra') resteLHydre.troupes[t].niveau = 5;
  const versLHydre = ouvrirCoffre(avecCoffre(resteLHydre, 'argent'), 0, aleaEcrit(0.1, 0, 0.9, 0, 0.99, 0));
  check('tout au maximum sauf l’Hydre : chaque tirage finit sur elle, avec la quantité des épiques',
    versLHydre.tirages.every((t) => t.troupe === 'hydra' && t.categorie === 'epique' && t.fragments === 1 && t.eclats === 0)
    && versLHydre.profil.troupes.hydra.fragments === 3 && versLHydre.profil.eclats === FIXES.argent);
  const toutMax = toutDebloque();
  for (const t of DIX_SEPT) toutMax.troupes[t].niveau = 5;
  const eclats = ouvrirCoffre(avecCoffre(toutMax, 'legendaire'), 0, aleaDeGraine(4));
  check('tout au maximum : le coffre entier devient des éclats, aucun fragment',
    eclats.tirages.length === 8 && eclats.tirages.every((t) => t.troupe === null && t.fragments === 0 && t.eclats === 10)
    && eclatsDesFragments(eclats) === 80 && eclats.profil.eclats === 80 + FIXES.legendaire + eclatsDesDoublons(eclats)
    && DIX_SEPT.every((t) => eclats.profil.troupes[t].fragments === 0));
  const resteUneNouvelle = toutDebloque();
  for (const t of DIX_SEPT) if (t !== 'frondeur') resteUneNouvelle.troupes[t].niveau = 5;
  const versLeFrondeur = ouvrirCoffre(avecCoffre(resteUneNouvelle, 'legendaire'), 0, aleaDeGraine(4));
  check('tout au maximum sauf le Frondeur : pas un éclat tant qu’une nouvelle peut encore monter',
    versLeFrondeur.tirages.every((t) => t.troupe === 'frondeur' && t.fragments === 2 && t.eclats === 0)
    && eclatsDesFragments(versLeFrondeur) === 0 && versLeFrondeur.profil.eclats === FIXES.legendaire + eclatsDesDoublons(versLeFrondeur)
    && versLeFrondeur.profil.troupes.frondeur.fragments === 16);

  // Tirages garantis.
  const or = ouvrirCoffre(avecCoffre(toutDebloque(), 'or'), 0, aleaEcrit(0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0));
  check('coffre d’or : quatre tirages ordinaires, puis le garanti',
    egal(or.tirages.map((t) => t.genre), ['ordinaire', 'ordinaire', 'ordinaire', 'ordinaire', 'garanti']));
  check('… avec le pire hasard, le « rare ou mieux » donne une rare',
    egal(or.tirages.map((t) => t.tiree), ['commune', 'commune', 'commune', 'commune', 'rare'])
    && or.tirages[4].fragments === 3 && or.profil.troupes.villager.fragments === 28);
  check('… l’ouvrier a ses 20 fragments : l’écran est prévenu qu’il peut monter — pas le cavalier, à 3 sur 6',
    egal(parType(or.evenements, 'ameliorationPossible'), [{ type: 'ameliorationPossible', troupe: 'villager', niveau: 2 }]) && or.profil.troupes.knight.fragments === 3);
  const legende = ouvrirCoffre(avecCoffre(toutDebloque(), 'legendaire'), 0, aleaEcrit(0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0));
  check('coffre légendaire : six tirages ordinaires, puis deux épiques garantis — l’Atlante a ses 4 fragments et peut monter',
    egal(legende.tirages.map((t) => t.tiree), ['commune', 'commune', 'commune', 'commune', 'commune', 'commune', 'epique', 'epique'])
    && legende.profil.troupes.triton.fragments === 4 && parType(legende.evenements, 'ameliorationPossible').some((x) => x.troupe === 'triton'));
  let garantis = 0, fautes = 0;
  const graine = aleaDeGraine(77);
  const riche = avecCoffre(toutDebloque(), 'argent', 'or', 'legendaire');
  for (let i = 0; i < 1500; i++) {
    for (const rang of [0, 1, 2]) {
      const r = ouvrirCoffre(riche, rang, graine);
      for (const t of r.tirages.filter((x) => x.genre === 'garanti')) {
        garantis++;
        if (t.tiree === 'commune' || t.categorie === 'commune') fautes++;
        if (r.coffre === 'legendaire' && t.tiree !== 'epique') fautes++;
      }
    }
  }
  check('sur 1 500 coffres de chaque sorte, aucun tirage garanti ne donne de commune', fautes === 0 && garantis === 1500 * 3, `${garantis} tirages garantis`);

  // Refus.
  const p = avecCoffre(profilNeuf(), 'bois');
  check('sans générateur de hasard, rien ne s’ouvre : le moteur ne tire jamais au sort de lui-même',
    ouvrirCoffre(p, 0).erreur === 'alea' && ouvrirCoffre(p, 0, 0.5).erreur === 'alea');
  check('un coffre qui n’existe pas ne s’ouvre pas',
    [-1, 1, 0.5, '0', undefined, NaN].every((i) => ouvrirCoffre(p, i, aleaEcrit()).erreur === 'coffre') && ouvrirCoffre(profilNeuf(), 0, aleaEcrit()).erreur === 'coffre');
  const fautif = ouvrirCoffre(p, 0, () => 1.5);
  const absurde = ouvrirCoffre(p, 0, () => NaN);
  check('un générateur fautif (1,5, NaN) ne fait sortir ni de la table ni de la liste des troupes',
    fautif.tirages.every((t) => t.tiree === 'epique' && t.troupe === 'ram') && absurde.tirages.every((t) => t.troupe === 'villager'));

  // Même graine, mêmes tirages.
  const serie = (g) => {
    const a = aleaDeGraine(g);
    let q = avecCoffre(toutDebloque(), 'bois', 'argent', 'or', 'legendaire', 'bois', 'or');
    const sortis = [];
    while (q.coffres.length) { const r = ouvrirCoffre(q, 0, a); q = r.profil; sortis.push(r.tirages); }
    return { sortis, profil: q };
  };
  check('même graine, mêmes tirages', egal(serie(2026), serie(2026)) && egal(serie('coffre-42'), serie('coffre-42')));
  check('… une autre graine, d’autres tirages', !egal(serie(2026).sortis, serie(2027).sortis) && !egal(serie('coffre-42').sortis, serie('coffre-43').sortis));
  const a = aleaDeGraine(42), reference = new RNG(42);
  const nombres = Array.from({ length: 2000 }, () => a());
  check('le générateur à graine rend des nombres dans [0, 1), les mêmes que celui du jeu',
    nombres.every((n) => n >= 0 && n < 1) && nombres.every((n) => n === reference.next())
    && proche(somme(nombres) / nombres.length, 0.5, 0.03));
  const journal = serie(9).profil.journal;
  check('le journal garde les dernières ouvertures', journal.length === 6 && journal.every((x) => x.op === 'coffre')
    && journal[2].coffre === 'or' && somme(Object.values(journal[2].fragments)) > 0);
}

// ---------------------------------------------------------------------------
// 13. 20 000 coffres de chaque sorte
// ---------------------------------------------------------------------------
console.log('\n--- 20 000 coffres par type ---');
{
  // Le tableau « Ce qu'un coffre donne en moyenne », avec le nombre de
  // décimales auquel le document l'arrondit.
  const MOYENNES = {
    bois: { tirages: 2, commune: [6.8, 1], rare: [0.28, 2], epique: [0.02, 2] },
    argent: { tirages: 3, commune: [11.25, 2], rare: [1.2, 1], epique: [0.15, 2] },
    or: { tirages: 5, commune: [16.8, 1], rare: [5.7, 1], epique: [0.7, 1] },
    legendaire: { tirages: 8, commune: [24, 0], rare: [12, 0], epique: [6.4, 1] },
  };
  const N = 20000;
  const base = toutDebloque();
  const sortis = new Set();
  const partsDesTroupes = { commune: {}, rare: {}, epique: {} };
  for (const type of Object.keys(MOYENNES)) {
    const alea = aleaDeGraine(`vingt-mille-${type}`);
    const profil = avecCoffre(base, type);
    const tirees = { commune: 0, rare: 0, epique: 0 };
    const garanties = { commune: 0, rare: 0, epique: 0 };
    const fragments = { commune: 0, rare: 0, epique: 0 };
    let ordinaires = 0, garantis = 0, tirages = 0;
    for (let i = 0; i < N; i++) {
      const r = ouvrirCoffre(profil, 0, alea);
      tirages += r.tirages.length;
      for (const t of r.tirages) {
        if (t.genre === 'ordinaire') { ordinaires++; tirees[t.tiree]++; } else { garantis++; garanties[t.tiree]++; }
        fragments[t.categorie] += t.fragments;
        sortis.add(t.troupe);
        partsDesTroupes[t.categorie][t.troupe] = (partsDesTroupes[t.categorie][t.troupe] || 0) + 1;
      }
    }
    const attendu = MOYENNES[type];
    const table = R.coffres[type].tirages[0].table;
    const frequences = ['commune', 'rare', 'epique'].map((c) => tirees[c] / ordinaires);
    check(`${type} : ${attendu.tirages} tirages par coffre, et les fréquences de la table à un point près`,
      tirages === N * attendu.tirages && ['commune', 'rare', 'epique'].every((c, i) => proche(frequences[i], table[c] / 1000, 0.01)),
      frequences.map((f) => `${(f * 100).toFixed(1)} %`).join(' / '));
    const exacte = probabilitesDe(type).moyenne;
    const mesuree = { commune: fragments.commune / N, rare: fragments.rare / N, epique: fragments.epique / N };
    check(`${type} : les moyennes du tableau — ${attendu.commune[0]} communs, ${attendu.rare[0]} rares, ${attendu.epique[0]} épiques`,
      ['commune', 'rare', 'epique'].every((c) => arrondi(exacte[c], attendu[c][1]) === attendu[c][0]
        && proche(mesuree[c], exacte[c], Math.max(0.03 * exacte[c], 0.01))),
      `mesuré ${mesuree.commune.toFixed(2)} / ${mesuree.rare.toFixed(2)} / ${mesuree.epique.toFixed(2)}, calculé ${exacte.commune} / ${exacte.rare} / ${exacte.epique}`);
    const garanti = R.coffres[type].tirages[1];
    if (garanti && garanti.table.rare) {
      check(`${type} : le « rare ou mieux » donne une rare ${garanti.table.rare / 10} fois sur cent`,
        garanties.commune === 0 && proche(garanties.rare / N, garanti.table.rare / 1000, 0.015) && garantis === N * (attendu.tirages - R.coffres[type].tirages[0].nombre),
        `${(garanties.rare / N * 100).toFixed(1)} %`);
    }
  }
  check('les dix-sept troupes du jeu sortent des coffres, les trois nouvelles comprises — et rien d’autre',
    sortis.size === 17 && DIX_SEPT.every((t) => sortis.has(t)));
  const ecartMax = (categorie) => {
    const parts = Object.values(partsDesTroupes[categorie]);
    const total = somme(parts);
    return Math.max(...parts.map((n) => Math.abs(n / total - 1 / parts.length)));
  };
  check('dans une catégorie, chaque troupe a la même chance (à un point près)',
    Object.keys(partsDesTroupes.commune).length === 5 && Object.keys(partsDesTroupes.rare).length === 5 && Object.keys(partsDesTroupes.epique).length === 7
    && ecartMax('commune') < 0.01 && ecartMax('rare') < 0.01 && ecartMax('epique') < 0.01,
    `écarts ${(ecartMax('commune') * 100).toFixed(2)} / ${(ecartMax('rare') * 100).toFixed(2)} / ${(ecartMax('epique') * 100).toFixed(2)} points`);
}

// ---------------------------------------------------------------------------
// 14. Améliorer une troupe
// ---------------------------------------------------------------------------
console.log('\n--- Améliorer ---');
{
  const avec = (type, fragments, niveau = 1, base = profilNeuf()) => {
    const p = migrerProfil(base);
    p.troupes[type] = { niveau, fragments };
    return p;
  };
  check('une troupe non débloquée ne s’améliore pas, même avec ses fragments',
    ameliorer(avec('triton', 50), 'triton').erreur === 'verrouillee' && ameliorer(avec('hydra', 50), 'hydra').erreur === 'verrouillee'
    && NOUVELLES.every((t) => ameliorer(avec(t, 50), t).erreur === 'verrouillee'));
  check('une troupe inconnue non plus',
    ['dragon', 'constructor', '__proto__', undefined, 3].every((t) => ameliorer(profilNeuf(), t).erreur === 'inconnue'));
  const court = ameliorer(avec('archer', 19), 'archer');
  check('il manque un fragment : refus, avec ce qu’il manque', egal(court, { erreur: 'fragments', cout: 20, fragments: 19, manque: 1 }));
  const depart = geler(avec('archer', 25));
  const monte = ameliorer(depart, 'archer');
  check('assez de fragments : niveau 2, le coût est dépensé, le reste est gardé',
    egal(monte.profil.troupes.archer, { niveau: 2, fragments: 5 })
    && egal(monte.evenements, [{ type: 'amelioration', troupe: 'archer', niveau: 2, cout: 20, fragments: 5, plafond: 1 }]));
  check('… l’ancien profil n’est pas modifié', egal(depart.troupes.archer, { niveau: 1, fragments: 25 }) && monte.profil.journal[0].op === 'amelioration');
  check('… le plafond de la ligue n’empêche pas d’améliorer : il borne le niveau joué en classé',
    niveauEffectif(monte.profil, 'archer', { mode: 'classe' }) === 1 && niveauEffectif(monte.profil, 'archer', { mode: 'ordinateur' }) === 2);

  const escalier = (type, total, base) => {
    let p = avec(type, total, 1, base);
    const couts = [];
    for (;;) { const r = ameliorer(p, type); if (r.erreur) return { p, couts, erreur: r.erreur }; p = r.profil; couts.push(r.evenements[0].cout); }
  };
  const commune = escalier('militia', 630);
  check('commune : 20, 60, 150, 400 — 630 fragments mènent au niveau 5, pas un de moins',
    egal(commune.couts, [20, 60, 150, 400]) && egal(commune.p.troupes.militia, { niveau: 5, fragments: 0 }) && commune.erreur === 'niveauMax'
    && escalier('militia', 629).p.troupes.militia.niveau === 4);
  const rare = escalier('knight', 206);
  check('rare : 6, 20, 50, 130 — 206 en tout', egal(rare.couts, [6, 20, 50, 130]) && egal(rare.p.troupes.knight, { niveau: 5, fragments: 0 }));
  const epique = escalier('catapult', 81, toutDebloque());
  check('épique : 3, 8, 20, 50 — 81 en tout', egal(epique.couts, [3, 8, 20, 50]) && egal(epique.p.troupes.catapult, { niveau: 5, fragments: 0 }));
  check('… les trois nouvelles au même prix : 81 fragments mènent chacune au niveau 5, pas un de moins',
    NOUVELLES.every((t) => egal(escalier(t, 81, toutDebloque()).couts, [3, 8, 20, 50]) && egal(escalier(t, 81, toutDebloque()).p.troupes[t], { niveau: 5, fragments: 0 })
      && escalier(t, 80, toutDebloque()).p.troupes[t].niveau === 4));
  check('au niveau maximum, on ne monte plus', ameliorer(avec('archer', 9999, 5), 'archer').erreur === 'niveauMax');
  check('coutAmelioration : le prix du niveau suivant, rien au niveau maximum',
    coutAmelioration('archer', 1) === 20 && coutAmelioration('ram', 3) === 50 && coutAmelioration('hydra', 4) === 50
    && coutAmelioration('archer', 5) === null && coutAmelioration('dragon', 1) === null
    && egal(NOUVELLES.map((t) => [1, 2, 3, 4, 5].map((n) => coutAmelioration(t, n))), [[3, 8, 20, 50, null], [3, 8, 20, 50, null], [3, 8, 20, 50, null]]));
}

// ---------------------------------------------------------------------------
// 15. Le niveau joué
// ---------------------------------------------------------------------------
console.log('\n--- Niveau effectif ---');
{
  const p = profilA(800);   // ligue 5, plafond 3
  p.troupes.archer.niveau = 4;
  p.troupes.knight.niveau = 2;
  p.troupes.villager.niveau = 5;
  check('classé : le niveau du joueur, dans la limite du plafond de sa ligue',
    p.ligue === 5 && niveauEffectif(p, 'archer', { mode: 'classe' }) === 3 && niveauEffectif(p, 'knight', { mode: 'classe' }) === 2
    && niveauEffectif(p, 'militia', { mode: 'classe' }) === 1);
  check('… ou de la ligue qu’on lui dit', niveauEffectif(p, 'archer', { mode: 'classe', ligue: 9 }) === 4
    && niveauEffectif(p, 'archer', { mode: 'classe', ligue: 7 }) === 4 && niveauEffectif(p, 'archer', { mode: 'classe', ligue: 3 }) === 2
    && niveauEffectif(p, 'archer', { mode: 'classe', ligue: 1 }) === 1);
  check('… l’ouvrier y joue toujours au plafond : l’économie n’est jamais inégale',
    niveauEffectif(p, 'villager', { mode: 'classe' }) === 3 && niveauEffectif(profilNeuf(), 'villager', { mode: 'classe', ligue: 9 }) === 5
    && [1, 2, 3, 4, 5, 6, 7, 8, 9, 10].every((l) => niveauEffectif(p, 'villager', { mode: 'classe', ligue: l }) === plafondDe(l)));
  check('contre l’ordinateur : le niveau réel, sans plafond',
    niveauEffectif(p, 'archer', { mode: 'ordinateur' }) === 4 && niveauEffectif(p, 'villager', { mode: 'ordinateur' }) === 5
    && niveauEffectif(p, 'archer') === 4);
  check('amical « niveaux égaux » : tout le monde au niveau 1',
    niveauEffectif(p, 'archer', { mode: 'amical', egaux: true }) === 1 && niveauEffectif(p, 'villager', { mode: 'amical', egaux: true }) === 1
    && niveauEffectif(p, 'archer', { mode: 'amical' }) === 1);
  check('amical « niveaux réels » : le niveau réel', niveauEffectif(p, 'archer', { mode: 'amical', egaux: false }) === 4
    && niveauEffectif(p, 'villager', { mode: 'amical', egaux: false }) === 5);
  check('une troupe que le profil ne connaît pas joue au niveau 1',
    niveauEffectif(p, 'deer') === 1 && niveauEffectif(p, 'dragon', { mode: 'classe' }) === 1 && niveauEffectif(p, 'constructor') === 1);
  p.troupes.pavoisier.niveau = 4;
  check('une nouvelle troupe suit la règle des autres : son niveau, plafonné par la ligue en classé',
    niveauEffectif(p, 'pavoisier', { mode: 'classe' }) === 3 && niveauEffectif(p, 'pavoisier', { mode: 'classe', ligue: 7 }) === 4
    && niveauEffectif(p, 'pavoisier') === 4 && niveauEffectif(p, 'frondeur', { mode: 'classe' }) === 1);
}

// ---------------------------------------------------------------------------
// 16. La définition d'une troupe à son niveau
// ---------------------------------------------------------------------------
console.log('\n--- Définition au niveau ---');
{
  const origine = JSON.stringify(UNIT_TYPES);
  const au = (type, niveau) => definitionAuNiveau(UNIT_TYPES[type], type, niveau);
  const identiques = DIX_SEPT.filter((t) => egal(au(t, 1), UNIT_TYPES[t]) && JSON.stringify(au(t, 1)) === JSON.stringify(UNIT_TYPES[t]));
  check('au niveau 1, les dix-sept troupes sont identiques à UNIT_TYPES, champ par champ', identiques.length === 17,
    `${identiques.length} sur 17`);
  check('… sans champ ajouté ni retiré', DIX_SEPT.every((t) => egal(Object.keys(au(t, 1)), Object.keys(UNIT_TYPES[t]))));
  check('… et c’est une NOUVELLE définition, qui ne partage rien avec l’originale',
    DIX_SEPT.every((t) => au(t, 1) !== UNIT_TYPES[t] && au(t, 1).cost !== UNIT_TYPES[t].cost)
    && au('villager', 1).gather !== UNIT_TYPES.villager.gather && au('spearman', 3).bonus !== UNIT_TYPES.spearman.bonus
    && au('frondeur', 3).bonusType !== UNIT_TYPES.frondeur.bonusType);
  check('… les animaux, qui n’ont pas de niveau, ressortent tels quels', egal(au('deer', 1), UNIT_TYPES.deer) && egal(au('pig', 4), UNIT_TYPES.pig));

  // L'ouvrier.
  const o = [1, 2, 3, 4, 5].map((n) => au('villager', n));
  const parMinute = (d, ressource) => d.gather[ressource] * 60;
  check('ouvrier : par minute, 33 – 37 – 41 de bois et 30 – 34 – 37 de vivres ou d’or, puis inchangé — des chiffres ronds à chaque niveau',
    egal(o[0].gather, { wood: 0.55, gold: 0.5, food: 0.5 })
    && [33, 37, 41, 41, 41].every((v, i) => proche(parMinute(o[i], 'wood'), v, 1e-9))
    && [30, 34, 37, 37, 37].every((v, i) => proche(parMinute(o[i], 'food'), v, 1e-9) && proche(parMinute(o[i], 'gold'), v, 1e-9))
    && egal(o[3].gather, o[2].gather) && egal(o[4].gather, o[2].gather),
    o.map((d) => `${parMinute(d, 'food')}/${parMinute(d, 'wood')}`).join('  '));
  check('… le plafond reste sous les +25 % validés : +24 % de bois, +23 % de vivres et d’or',
    o[4].gather.wood / o[0].gather.wood <= 1.25 && o[4].gather.wood / o[0].gather.wood > 1.2
    && o[4].gather.food / o[0].gather.food <= 1.25 && o[4].gather.food / o[0].gather.food > 1.2);
  check('… chargement de 10, puis 12 aux niveaux 4 et 5', egal(o.map((d) => d.carry), [10, 10, 10, 12, 12]));
  check('… `construction: 1.1` au niveau 5, et à ce niveau seulement',
    o[4].construction === 1.1 && o.slice(0, 4).every((d) => !('construction' in d)));
  check('… ni ses points de vie ni son attaque ne montent', o.every((d) => d.hp === 45 && d.attack === 3 && d.speed === 1.15));

  // Le tableau « Les autres troupes » : niveau 1 et niveau 5.
  const cinq = (type) => au(type, 5);
  check('milicien : 45 PV et 5 dégâts → 54 et 6', au('militia', 1).hp === 45 && au('militia', 1).attack === 5 && cinq('militia').hp === 54 && cinq('militia').attack === 6);
  check('lancier : 45 PV, +10 contre la cavalerie → 54 et +14 ; son attaque et son bonus contre les engins ne bougent pas',
    cinq('spearman').hp === 54 && cinq('spearman').bonus.cavalry === 14 && cinq('spearman').attack === 4 && cinq('spearman').bonus.siege === 6
    && egal([1, 2, 3, 4, 5].map((n) => au('spearman', n).bonus.cavalry), [10, 11, 12, 13, 14]));
  check('archer : 30 PV et 4 dégâts → 36 et 5 ; la portée ne bouge jamais',
    cinq('archer').hp === 36 && cinq('archer').attack === 5 && [1, 2, 3, 4, 5].every((n) => au('archer', n).range === 5));
  check('éclaireur : 45 PV, vue de 9 cases → 54 et 11 (+1 aux niveaux 2 et 4) ; sa vitesse ne bouge plus',
    cinq('scout').hp === 54 && cinq('scout').attack === 3 && egal([1, 2, 3, 4, 5].map((n) => au('scout', n).los), [9, 10, 10, 11, 11])
    && [1, 2, 3, 4, 5].every((n) => au('scout', n).speed === 1.75));
  check('cavalier : 100 PV et 10 dégâts → 120 et 12', cinq('knight').hp === 120 && cinq('knight').attack === 12);
  check('champion : 85 PV et 9 dégâts → 102 et 11', cinq('champion').hp === 102 && cinq('champion').attack === 11);
  check('arbalétrier : 40 PV et 9 dégâts → 48 et 11', cinq('crossbowman').hp === 48 && cinq('crossbowman').attack === 11);
  check('prêtresse : 30 PV, soigne 8 → 36 et 10 (+1 aux niveaux 2 et 4) ; sa portée de soin, 4 cases, ne bouge pas',
    cinq('priest').hp === 36 && cinq('priest').heal === 10 && cinq('priest').attack === 0 && egal([1, 2, 3, 4, 5].map((n) => au('priest', n).heal), [8, 9, 9, 10, 10])
    && [1, 2, 3, 4, 5].every((n) => au('priest', n).range === 4));
  check('bélier : 200 PV, +35 contre les bâtiments → 240 et +43 (+2 par niveau)',
    cinq('ram').hp === 240 && cinq('ram').bonus.building === 43 && cinq('ram').attack === 4 && egal([1, 2, 3, 4, 5].map((n) => au('ram', n).bonus.building), [35, 37, 39, 41, 43]));
  check('Atlante : 60 PV et 6 dégâts → 72 et 7', cinq('triton').hp === 72 && cinq('triton').attack === 7 && cinq('triton').bonus.cavalry === 6);
  check('archer monté : 60 PV et 5 dégâts → 72 et 6 ; sa portée, 5 cases comme l’archer', cinq('horseArcher').hp === 72 && cinq('horseArcher').attack === 6 && [1, 5].every((n) => au('horseArcher', n).range === 5));
  check('catapulte : 70 PV et 26 dégâts → 84 et 31', cinq('catapult').hp === 84 && cinq('catapult').attack === 31 && cinq('catapult').bonus.building === 34);
  check('Hydre : 280 PV et 11 dégâts → 336 et 13', cinq('hydra').hp === 336 && cinq('hydra').attack === 13 && cinq('hydra').morsures === 3);
  check('Pavoisier : 70 PV et 4 dégâts → 84 et 5 ; son armure contre les flèches reste à 6',
    cinq('pavoisier').hp === 84 && cinq('pavoisier').attack === 5 && [1, 2, 3, 4, 5].every((n) => au('pavoisier', n).pierceArmor === 6 && au('pavoisier', n).meleeArmor === 1));
  check('Frondeur : 30 PV et 3 dégâts → 36 et 4 ; ni sa portée ni ses bonus contre les tireurs ne bougent',
    cinq('frondeur').hp === 36 && cinq('frondeur').attack === 4
    && [1, 2, 3, 4, 5].every((n) => au('frondeur', n).range === 4 && egal(au('frondeur', n).bonus, { archer: 6 }) && egal(au('frondeur', n).bonusType, { horseArcher: 6 })));
  check('Sapeur : 35 PV et 3 dégâts → 42 et 4 ; ses bonus contre les bâtiments et les engins ne bougent pas',
    cinq('sapeur').hp === 42 && cinq('sapeur').attack === 4 && [1, 2, 3, 4, 5].every((n) => egal(au('sapeur', n).bonus, { building: 10, siege: 8 })));

  check('règle générale : +5 % de dégâts par niveau, arrondis à l’entier — c’est le chiffre rond qui joue',
    egal([1, 2, 3, 4, 5].map((n) => au('militia', n).attack), [5, 5, 6, 6, 6])
    && egal([1, 2, 3, 4, 5].map((n) => au('knight', n).attack), [10, 11, 11, 12, 12])
    && ['knight', 'champion', 'crossbowman', 'triton', 'horseArcher', 'catapult', 'hydra', 'archer', ...NOUVELLES].every((t) =>
      [1, 2, 3, 4, 5].every((n) => Number.isInteger(au(t, n).attack) && Math.abs(au(t, n).attack - UNIT_TYPES[t].attack * (1 + 0.05 * (n - 1))) <= 0.5 + 1e-9)));
  // Ce que le joueur lit sur une fiche, à chaque niveau : jamais un chiffre à virgule.
  const lus = (d) => [d.hp, d.attack, d.heal || 0, d.los, d.carry || 0, d.range > 1.5 ? d.range : 0, d.meleeArmor, d.pierceArmor,
    ...(d.gather ? [d.gather.wood * 60, d.gather.food * 60, d.gather.gold * 60, (d.construction || 1) * 100] : []), ...Object.values(d.bonus || {}), ...Object.values(d.bonusType || {})];
  check('à chaque niveau de chaque troupe, tout ce que le joueur lit est un entier',
    DIX_SEPT.every((t) => [1, 2, 3, 4, 5].every((n) => lus(au(t, n)).every((v) => proche(v, Math.round(v), 1e-9)))),
    DIX_SEPT.filter((t) => ![1, 2, 3, 4, 5].every((n) => lus(au(t, n)).every((v) => proche(v, Math.round(v), 1e-9)))).join(', '));
  const militaires = DIX_SEPT.filter((t) => t !== 'villager');
  check('… +5 % de points de vie par niveau, arrondis à l’entier : ils restent des entiers',
    egal([1, 2, 3, 4, 5].map((n) => au('militia', n).hp), [45, 47, 50, 52, 54])
    && militaires.every((t) => [1, 2, 3, 4, 5].every((n) => Number.isInteger(au(t, n).hp) && Math.abs(au(t, n).hp - UNIT_TYPES[t].hp * (1 + 0.05 * (n - 1))) <= 0.5)));
  const fixes = ['range', 'attackSpeed', 'cost', 'trainTime', 'meleeArmor', 'pierceArmor', 'los', 'radius', 'class', 'attackType', 'from', 'age', 'pop', 'splash', 'morsures', 'bonusType', 'name', 'id'];
  check('ni la portée, ni la cadence, ni le coût, ni le temps de formation ne changent, pour aucune troupe à aucun niveau (seul l’éclaireur voit plus loin)',
    DIX_SEPT.every((t) => [1, 2, 3, 4, 5].every((n) => fixes.every((champ) => (t === 'scout' && champ === 'los') || egal(au(t, n)[champ], UNIT_TYPES[t][champ])))));
  const monte = (type, lire) => [2, 3, 4, 5].every((n) => lire(au(type, n)) >= lire(au(type, n - 1)));
  check('une troupe ne perd jamais rien en montant de niveau',
    DIX_SEPT.every((t) => monte(t, (d) => d.hp) && monte(t, (d) => d.attack) && monte(t, (d) => d.speed)));
  check('un niveau hors bornes est ramené dans les bornes',
    egal(au('militia', 99), au('militia', 5)) && egal(au('militia', 0), au('militia', 1)) && egal(au('militia', -3), au('militia', 1))
    && egal(au('militia', 2.9), au('militia', 2)) && egal(au('militia', undefined), au('militia', 1)) && egal(au('militia', '4'), au('militia', 1)));
  check('une troupe inconnue des réglages ressort telle quelle, à tout niveau',
    egal(definitionAuNiveau(UNIT_TYPES.militia, 'dragon', 5), UNIT_TYPES.militia) && egal(definitionAuNiveau(UNIT_TYPES.deer, 'deer', 5), UNIT_TYPES.deer));
  check('le même calcul donne deux fois le même résultat, au bit près',
    DIX_SEPT.every((t) => [1, 2, 3, 4, 5].every((n) => JSON.stringify(au(t, n)) === JSON.stringify(au(t, n)))));
  check('UNIT_TYPES n’a pas été modifié', JSON.stringify(UNIT_TYPES) === origine);
}

// ---------------------------------------------------------------------------
// 17. Fin de saison
// ---------------------------------------------------------------------------
console.log('\n--- Fin de saison ---');
{
  const haut = geler(profilA(2350));
  const f = finDeSaison(haut);
  check('ce qui dépasse 750 est réduit de moitié : 2 350 repart à 1 550',
    f.profil.elo === 1550 && egal(parType(f.evenements, 'remiseDeSaison'), [{ type: 'remiseDeSaison', avant: 2350, apres: 1550, variation: -800 }]));
  check('… la saison suivante commence', haut.saison === 1 && f.profil.saison === 2 && egal(parType(f.evenements, 'saison'), [{ type: 'saison', numero: 2 }])
    && egal(f.profil.saisons, [{ numero: 1, ligue: 8, elo: 2350 }]));
  check('… la récompense est celle de la ligue où l’on finit : en ligue 8, un coffre légendaire',
    haut.ligue === 8 && coffresDe(f.profil, 'legendaire') === 1 && f.profil.coffres[0].origine === 'saison'
    && egal(parType(f.evenements, 'recompenseSaison'), [{ type: 'recompenseSaison', saison: 1, ligue: 8, coffre: 'legendaire', cadeaux: [] }]));
  check('… on redescend à la ligue de son nouveau score, la plus haute atteinte reste au profil',
    f.profil.ligue === 6 && f.profil.plusHauteLigue === 8 && egal(parType(f.evenements, 'retrogradation').map((x) => x.a), [7, 6]));
  check('… les récompenses déjà gagnées restent : remonter ne les redonne pas',
    egal(f.profil.promotions, haut.promotions) && f.profil.debloquees.hydra === 'ligue'
    && parType(jouer({ ...f.profil, elo: 1640 }, 'V').evenements, 'recompensePromotion').length === 0);
  check('… l’ancien profil n’est pas modifié', haut.elo === 2350 && haut.saison === 1 && haut.coffres.length === 0);

  const bas = finDeSaison(profilA(600));
  check('sous 750, rien ne bouge — et pas de récompense avant la ligue 5',
    bas.profil.elo === 600 && bas.profil.ligue === 4 && bas.profil.coffres.length === 0 && bas.profil.saison === 2
    && parType(bas.evenements, 'recompenseSaison').length === 0);
  const pile = finDeSaison(profilA(750));
  check('à 750 tout juste : rien ne bouge, ligue 5, coffre d’or', pile.profil.elo === 750 && pile.profil.ligue === 5 && coffresDe(pile.profil, 'or') === 1);
  check('un excédent impair est arrondi à l’entier inférieur : 765 repart à 757', finDeSaison(profilA(765)).profil.elo === 757);
  const marge = finDeSaison(jouer(profilA(750), 'DDD').profil);
  check('en ligue 5 sous le seuil mais dans la marge : on y reste, avec son coffre', marge.profil.elo === 705 && marge.profil.ligue === 5 && coffresDe(marge.profil, 'or') === 1);

  const recompense = (elo) => {
    const r = finDeSaison(profilA(elo));
    const e = parType(r.evenements, 'recompenseSaison')[0];
    return e ? [e.coffre, ...e.cadeaux].join('+') : '';
  };
  check('récompenses : rien en ligues 1 à 4, or en 5 et 6, légendaire en 7 et 8, l’étendard de la saison en plus en 9, son titre de champion en plus en 10',
    egal([0, 90, 240, 450, 750, 1150, 1650, 2300, 3100, 4000].map(recompense),
      ['', '', '', '', 'or', 'or', 'legendaire', 'legendaire', 'legendaire+citrouilles.etendard', 'legendaire+citrouilles.etendard+citrouilles.champion']),
    [3100, 4000].map(recompense).join(' | '));
  const legende = finDeSaison(profilA(4100));
  check('une Légende à 4 100 repart à 2 425, en ligue 8', legende.profil.elo === 2425 && legende.profil.ligue === 8 && legende.profil.plusHauteLigue === 10);
  const tous = [750, 800, 1150, 1200, 1650, 2300, 3100, 4000, 9000].map((elo) => finDeSaison(profilA(elo)).profil);
  check('la fin de saison ne fait jamais redescendre sous la ligue 5', tous.every((p) => p.ligue >= 5 && p.elo >= 750), tous.map((p) => `${p.elo} → ligue ${p.ligue}`).join(', '));
  let ancien = profilA(900);
  for (let i = 0; i < 30; i++) ancien = finDeSaison(ancien).profil;
  check('trente saisons plus tard : saison 31, l’historique ne garde que les dernières',
    ancien.saison === 31 && ancien.saisons.length === R.profil.saisons && ancien.saisons[ancien.saisons.length - 1].numero === 30 && ancien.elo === 750);
}

// ---------------------------------------------------------------------------
// 18. Recherche d'adversaire
// ---------------------------------------------------------------------------
console.log('\n--- Recherche d’adversaire ---');
{
  check('la fenêtre : ±60 au départ, +30 toutes les 5 secondes',
    egal([0, 4.9, 5, 9.9, 10, 30, 55].map(fenetreDeRecherche), [60, 60, 90, 90, 120, 240, 390]));
  check('… ±400 au plus', egal([60, 61, 600, 1e9, Infinity].map(fenetreDeRecherche), [400, 400, 400, 400, 400]));
  check('… une attente absurde vaut zéro', egal([-3, NaN, undefined, 'x'].map(fenetreDeRecherche), [60, 60, 60, 60]));

  const ids = (resultat) => resultat.paires.map((x) => [x.a, x.b].sort().join('-'));
  const j = (id, elo, depuis = 100, dernierAdversaire = null) => ({ id, elo, depuis, dernierAdversaire });
  const proches = apparier([j('a', 1000), j('b', 1010), j('c', 1050), j('d', 1055)], 100);
  check('le score le plus proche d’abord', egal(ids(proches), ['c-d', 'a-b']) && egal(proches.paires.map((x) => x.ecart), [5, 10]),
    JSON.stringify(proches.paires));
  const trio = apparier([j('a', 1000), j('b', 1040), j('c', 1050)], 100);
  check('… le troisième attend', egal(ids(trio), ['b-c']) && egal(trio.enAttente, ['a']) && trio.ordinateur.length === 0);

  // La fenêtre de CHACUN.
  const patient = [j('vieux', 1000, 60), j('neuf', 1100, 100)];
  check('la fenêtre de chacun est respectée : 100 points d’écart, l’un attend depuis 40 s, l’autre arrive — pas de partie',
    apparier(patient, 100).paires.length === 0 && egal(apparier(patient, 100).enAttente, ['vieux', 'neuf']));
  check('… dix secondes plus tard, la fenêtre du second (±120) l’admet', egal(ids(apparier(patient, 110)), ['neuf-vieux']));
  check('… à 60 points d’écart, la partie se fait tout de suite ; à 61, non',
    apparier([j('a', 1000), j('b', 1060)], 100).paires.length === 1 && apparier([j('a', 1000), j('b', 1061)], 100).paires.length === 0);
  check('… jamais au-delà de ±400, même après une heure',
    apparier([j('a', 1000, 0), j('b', 1401, 0)], 3600).paires.length === 0 && apparier([j('a', 1000, 0), j('b', 1400, 0)], 3600).paires.length === 1);

  // Jamais deux fois de suite le même adversaire.
  check('jamais deux fois de suite le même adversaire',
    apparier([j('a', 1000, 100, 'b'), j('b', 1000, 100, 'a')], 100).paires.length === 0
    && apparier([j('a', 1000, 100, 'b'), j('b', 1000)], 100).paires.length === 0 && apparier([j('a', 1000), j('b', 1000, 100, 'a')], 100).paires.length === 0);
  check('… chacun trouve alors quelqu’un d’autre', egal(ids(apparier([j('a', 1000, 100, 'b'), j('b', 1000, 100, 'a'), j('c', 1020), j('d', 980)], 100)).sort(), ['a-c', 'b-d']));
  check('… un adversaire plus ancien que le dernier est de nouveau permis', apparier([j('a', 1000, 100, 'z'), j('b', 1000, 100, 'y')], 100).paires.length === 1);

  const egaux = apparier([j('p', 1000, 80), j('q', 1020, 80), j('s', 1040, 50)], 100);
  check('à écart égal, celui qui attend depuis le plus longtemps passe d’abord', egal(ids(egaux), ['q-s']) && egaux.paires[0].a === 's' && egal(egaux.enAttente, ['p']));

  // L'ordinateur.
  // (Quatre joueurs trop éloignés les uns des autres pour s'affronter.)
  const longue = apparier([j('pierre', 200, 0), j('or', 1200, 39), j('recent', 2000, 50), { ...j('retro', 700, 0), ligue: 5 }], 100);
  check('au bout de 60 secondes sans adversaire, on propose l’ordinateur',
    longue.paires.length === 0 && egal(longue.ordinateur.map((x) => x.id), ['pierre', 'or', 'retro']) && egal(longue.enAttente, ['recent']));
  check('… la partie compte jusqu’à la ligue 4, pas au-delà (la ligue du joueur prime sur son score)',
    egal(longue.ordinateur.map((x) => x.classee), [true, false, false]));
  check('… à 59 secondes, on attend encore', apparier([j('a', 300, 41)], 100).ordinateur.length === 0 && apparier([j('a', 300, 40)], 100).ordinateur.length === 1);

  // Tenue générale.
  const alea = aleaDeGraine(31);
  const foule = Array.from({ length: 200 }, (_, i) => j(`j${i}`, Math.floor(alea() * 4500), Math.floor(alea() * 90), alea() < 0.2 ? `j${Math.floor(alea() * 200)}` : null));
  const fige = JSON.stringify(foule);
  const r = apparier(foule, 100);
  const parId = Object.fromEntries(foule.map((x) => [x.id, x]));
  const places = [...r.paires.flatMap((x) => [x.a, x.b]), ...r.ordinateur.map((x) => x.id), ...r.enAttente];
  check('200 joueurs : chacun est placé une fois et une seule', places.length === 200 && new Set(places).size === 200, `${r.paires.length} parties, ${r.ordinateur.length} contre l’ordinateur, ${r.enAttente.length} en attente`);
  check('… toutes les paires respectent les deux fenêtres et l’interdit du dernier adversaire',
    r.paires.length > 20 && r.paires.every((x) => {
      const a = parId[x.a], b = parId[x.b];
      const ecart = Math.abs(a.elo - b.elo);
      return ecart === x.ecart && ecart <= fenetreDeRecherche(100 - a.depuis) && ecart <= fenetreDeRecherche(100 - b.depuis)
        && a.dernierAdversaire !== b.id && b.dernierAdversaire !== a.id;
    }));
  check('… les écarts vont croissant', r.paires.every((x, i) => i === 0 || x.ecart >= r.paires[i - 1].ecart));
  const restants = [...r.ordinateur.map((x) => x.id), ...r.enAttente].map((id) => parId[id]);
  const oubli = restants.some((a) => restants.some((b) => a !== b && Math.abs(a.elo - b.elo) <= fenetreDeRecherche(100 - a.depuis)
    && Math.abs(a.elo - b.elo) <= fenetreDeRecherche(100 - b.depuis) && a.dernierAdversaire !== b.id && b.dernierAdversaire !== a.id));
  check('… il ne reste aucune paire possible parmi ceux qui attendent', !oubli);
  check('… la file n’est pas modifiée, et le résultat ne dépend que d’elle', JSON.stringify(foule) === fige && egal(apparier(foule, 100), r));
  check('une file vide ou illisible ne forme rien',
    egal(apparier([], 0), { paires: [], ordinateur: [], enAttente: [] }) && egal(apparier(null, 0), { paires: [], ordinateur: [], enAttente: [] })
    && egal(apparier([null, 3, {}, { id: 'a' }, { id: 'b', elo: NaN }, j('c', 500), j('c', 500), j('d', 510)], 100).paires.map((x) => x.ecart), [10]));
}

// ---------------------------------------------------------------------------
// 19. Débloquer par achat
// ---------------------------------------------------------------------------
console.log('\n--- Achat ---');
{
  const neuf = geler(profilNeuf());
  check('sans preuve valide, rien n’est accordé',
    [undefined, null, {}, { valide: false }, { valide: 'true' }, { valide: 1 }, true, 'valide', []].every((preuve) => debloquerParAchat(neuf, 'hydra', preuve).erreur === 'preuve'));
  check('… ni avec la preuve d’une autre troupe', debloquerParAchat(neuf, 'hydra', { valide: true, type: 'triton' }).erreur === 'preuve'
    && !debloquerParAchat(neuf, 'hydra', { valide: true, type: 'hydra' }).erreur);
  const a = debloquerParAchat(neuf, 'hydra', { valide: true });
  check('avec `valide: true`, la troupe est débloquée, d’origine « achat »',
    a.profil.debloquees.hydra === 'achat' && egal(a.evenements, [{ type: 'troupeDebloquee', troupe: 'hydra', origine: 'achat' }])
    && !('hydra' in neuf.debloquees) && a.profil.journal[0].op === 'achat');
  check('une troupe déjà débloquée ne s’achète pas', debloquerParAchat(a.profil, 'hydra', { valide: true }).erreur === 'dejaDebloquee'
    && debloquerParAchat(profilA(800), 'hydra', { valide: true }).erreur === 'dejaDebloquee');
  check('une troupe de base n’est pas en vente, une inconnue jamais',
    debloquerParAchat(neuf, 'archer', { valide: true }).erreur === 'pasEnVente'
    && debloquerParAchat(neuf, 'dragon', { valide: true }).erreur === 'inconnue' && debloquerParAchat(neuf, 'constructor', { valide: true }).erreur === 'inconnue');
  check('les trois nouvelles s’achètent comme les autres avancées : sur preuve, une seule fois',
    NOUVELLES.every((t) => {
      const achat = debloquerParAchat(neuf, t, { valide: true });
      return debloquerParAchat(neuf, t, {}).erreur === 'preuve' && !achat.erreur && achat.profil.debloquees[t] === 'achat'
        && egal(achat.evenements, [{ type: 'troupeDebloquee', troupe: t, origine: 'achat' }])
        && debloquerParAchat(achat.profil, t, { valide: true }).erreur === 'dejaDebloquee';
    }) && debloquerParAchat(profilA(1200), 'pavoisier', { valide: true }).erreur === 'dejaDebloquee');

  // Achetée ou gagnée : la même troupe.
  const achetee = migrerProfil(a.profil);
  const gagnee = profilNeuf();
  gagnee.debloquees.hydra = 'ligue';
  for (const p of [achetee, gagnee]) p.troupes.hydra = { niveau: 3, fragments: 20 };
  const modes = [{ mode: 'classe' }, { mode: 'classe', ligue: 5 }, { mode: 'classe', ligue: 9 }, { mode: 'ordinateur' }, { mode: 'amical', egaux: true }, { mode: 'amical', egaux: false }];
  check('achetée ou gagnée, c’est la même troupe : même niveau joué dans chaque mode, mêmes plafonds',
    modes.every((m) => niveauEffectif(achetee, 'hydra', m) === niveauEffectif(gagnee, 'hydra', m))
    && egal(modes.map((m) => niveauEffectif(achetee, 'hydra', m)), [1, 3, 3, 3, 1, 3]));
  check('… mêmes statistiques au même niveau',
    egal(definitionAuNiveau(UNIT_TYPES.hydra, 'hydra', niveauEffectif(achetee, 'hydra')), definitionAuNiveau(UNIT_TYPES.hydra, 'hydra', niveauEffectif(gagnee, 'hydra'))));
  const tirage = (p) => ouvrirCoffre(avecCoffre(p, 'legendaire'), 0, aleaDeGraine(8));
  check('… mêmes fragments dans les coffres, même prix pour l’améliorer',
    egal(tirage(achetee).tirages, tirage(gagnee).tirages) && tirage(achetee).profil.troupes.hydra.fragments > 20
    && egal(ameliorer(achetee, 'hydra').profil.troupes.hydra, ameliorer(gagnee, 'hydra').profil.troupes.hydra)
    && egal(ameliorer(achetee, 'hydra').profil.troupes.hydra, { niveau: 4, fragments: 0 }));
  const plusTard = jouer({ ...a.profil, elo: 720, ligue: 4, plusHauteLigue: 4 }, 'V');
  check('… atteindre ensuite sa ligue ne la débloque pas une seconde fois',
    plusTard.profil.ligue === 5 && plusTard.profil.debloquees.hydra === 'achat' && !parType(plusTard.evenements, 'troupeDebloquee').some((x) => x.troupe === 'hydra'));
  const cumul = Object.keys(R.troupes).filter((t) => R.troupes[t].prix).map((t) => R.troupes[t].prix);
  check('les prix, en Couronnes : 100, 200, 200, puis 300 — plus aucun prix en euros sur une troupe',
    egal(cumul, [100, 200, 200, 300, 300, 300, 300]) && Object.keys(R.troupes).every((t) => R.troupes[t].prixCentimes === undefined));
}

// ---------------------------------------------------------------------------
// 20. Le journal
// ---------------------------------------------------------------------------
console.log('\n--- Le journal ---');
{
  const alea = aleaDeGraine(3);
  let p = profilNeuf();
  for (let n = 0; n < 40; n++) {
    p = appliquerResultat(p, partie(n % 2 ? 'victoire' : 'defaite', { jour: jourDe(n) })).profil;
    while (p.coffres.length) p = ouvrirCoffre(p, 0, alea).profil;
  }
  check('le journal est borné : il ne garde que les dernières opérations',
    p.journal.length === R.profil.journal && p.operations > 60 && p.journal[p.journal.length - 1].numero === p.operations,
    `${p.operations} opérations, ${p.journal.length} gardées`);
  check('… numérotées à la suite', p.journal.every((x, i) => i === 0 || x.numero === p.journal[i - 1].numero + 1));
  check('… parties et coffres ouverts', p.journal.some((x) => x.op === 'partie' && x.variation === 30) && p.journal.some((x) => x.op === 'coffre' && x.coffre === 'bois'));
}

// ---------------------------------------------------------------------------
// 21. Une petite simulation : 400 parties
// ---------------------------------------------------------------------------
// Le tableau de la section 6 du document (« Ce que donne la simulation ») :
// 65 % de victoires sur les 30 premières parties, puis 50 % ; deux parties par
// jour (60 parties le premier mois) ; le joueur ouvre ses coffres et améliore
// dès qu'il le peut ; pas de fin de saison, comme dans le tableau.
console.log('\n--- Simulation : 400 parties ---');
{
  // Deux parties par jour : la simulation dure deux cents jours, donc six
  // fins de saison. Chacune réduit de moitié ce qui dépasse 750 : le joueur
  // moyen (une victoire sur deux) monte jusqu'à la ligue 6 ou 7 puis y oscille,
  // là où le document, écrit sans compter les saisons, annonçait 7 puis 9. Les
  // niveaux des troupes ne dépendent pas du classement — mais chaque fin de
  // saison donne les coffres de sa route (huit sur la voie gratuite) et celui
  // de la ligue : passé le premier mois, les troupes montent un peu plus vite
  // que le document ne le prévoyait (4,6 – 4,0 – 3,1 à 240 parties).
  const TABLEAU = {   // parties → ligue, niveau moyen des communes, des rares, des épiques
    60: [4, 3.1, 2.9, 2.5],
    120: [5, 4.0, 3.5, 2.8],
    240: [6, 5.0, 4.4, 3.3],
    400: [6, 5.0, 5.0, 3.6],
  };
  const JOUEURS = 60;
  const alea = aleaDeGraine(600);
  const releves = {};
  for (const jalon of Object.keys(TABLEAU)) releves[jalon] = { ligue: 0, commune: 0, rare: 0, epique: 0 };
  const niveauMoyen = (p, types) => {
    const debloquees = types.filter((t) => p.debloquees[t]);
    return somme(debloquees.map((t) => p.troupes[t].niveau)) / debloquees.length;
  };
  let valides = 0, coffresDePartie = 0, ouvriersSousPlafond = 0;
  const finaux = [];
  for (let joueur = 0; joueur < JOUEURS; joueur++) {
    let p = profilNeuf();
    for (let n = 1; n <= 400; n++) {
      const issue = alea() < (n <= 30 ? 0.65 : 0.5) ? 'victoire' : 'defaite';
      const r = appliquerResultat(p, partie(issue, { jour: jourDe(Math.floor((n - 1) / 2)), alea }));
      p = r.profil;
      coffresDePartie += parType(r.evenements, 'coffre').filter((x) => x.origine === issue).length;
      while (p.coffres.length) {
        const o = ouvrirCoffre(p, 0, alea);
        p = o.profil;
        for (const possible of parType(o.evenements, 'ameliorationPossible')) {
          for (let a = ameliorer(p, possible.troupe); !a.erreur; a = ameliorer(p, possible.troupe)) p = a.profil;
        }
      }
      if (p.troupes.villager.niveau < plafondDe(p.ligue)) ouvriersSousPlafond++;
      if (releves[n]) {
        releves[n].ligue += p.ligue / JOUEURS;
        releves[n].commune += niveauMoyen(p, COMMUNES) / JOUEURS;
        releves[n].rare += niveauMoyen(p, RARES) / JOUEURS;
        releves[n].epique += niveauMoyen(p, EPIQUES) / JOUEURS;
      }
    }
    if (egal(migrerProfil(p), p) && p.parties === 400 && p.victoires + p.defaites === 400) valides++;
    finaux.push(p);
  }
  for (const jalon of Object.keys(TABLEAU)) {
    const [ligue, commune, rare] = TABLEAU[jalon];
    const m = releves[jalon];
    check(`${jalon} parties : ligue ${ligue}, communes au niveau ${commune}, rares au niveau ${rare}`,
      proche(m.ligue, ligue, 0.8) && proche(m.commune, commune, 0.35) && proche(m.rare, rare, 0.35),
      `ligue ${m.ligue.toFixed(2)}, communes ${m.commune.toFixed(2)}, rares ${m.rare.toFixed(2)}`);
  }
  // Le tableau compte sept épiques, les trois nouvelles comprises : le jeu les
  // a désormais toutes, et la marge est celle des communes et des rares. Une
  // fois communes et rares au maximum, leurs tirages montent aux épiques : à
  // 400 parties elles y sont, au-dessus des 3,6 du tableau.
  check('… les épiques, sept troupes comprises : 2,5 – 2,8 – 3,1, puis au maximum (un peu plus lentes au début qu’avec l’ancienne règle, plus vite au maximum)',
    ['60', '120', '240'].every((jalon) => proche(releves[jalon].epique, TABLEAU[jalon][3], 0.35)) && releves['400'].epique >= TABLEAU['400'][3],
    Object.keys(TABLEAU).map((jalon) => releves[jalon].epique.toFixed(2)).join(' – '));
  check('… la progression ne recule jamais d’un jalon au suivant',
    ['ligue', 'commune', 'rare', 'epique'].every((c) => releves[60][c] <= releves[120][c] && releves[120][c] <= releves[240][c] && releves[240][c] <= releves[400][c]));
  check('… chaque partie a donné son coffre : 400 par joueur', coffresDePartie === 400 * JOUEURS);
  check('… l’ouvrier n’est jamais sous le plafond de sa ligue', ouvriersSousPlafond === 0);
  const auBout = finaux.filter((p) => [...COMMUNES, ...RARES].every((t) => p.troupes[t].niveau === 5) && p.eclats > 0).length;
  check('… les communes finissent au niveau maximum pour tous, les rares pour quatre joueurs sur cinq au moins ; les sept avancées sont débloquées ; ce qui déborde devient des éclats',
    finaux.every((p) => COMMUNES.every((t) => p.troupes[t].niveau === 5) && RARES.every((t) => p.troupes[t].niveau >= 4) && EPIQUES.every((t) => p.debloquees[t]))
    && auBout >= JOUEURS * 0.8,
    `${auBout} joueurs sur ${JOUEURS} ont tout au maximum ; éclats en fin de parcours : ${Math.round(somme(finaux.map((p) => p.eclats)) / JOUEURS)} en moyenne`);
  // Le Sapeur n'arrive qu'en ligue 8, ou à la 250e partie : à 240 parties,
  // seuls ceux qui ont atteint la ligue 8 l'ont déjà.
  check('… les trois nouvelles arrivent en cours de route, et montent comme les autres',
    finaux.every((p) => NOUVELLES.every((t) => p.troupes[t].niveau > 1)),
    NOUVELLES.map((t) => `${t} ${(somme(finaux.map((p) => p.troupes[t].niveau)) / JOUEURS).toFixed(2)}`).join(', '));
  check(`… les ${JOUEURS} profils sont encore valides au bout de 400 parties`, valides === JOUEURS);
}

// ---------------------------------------------------------------------------
// 22. Le barème sur la durée
// ---------------------------------------------------------------------------
console.log('\n--- Le barème sur la durée ---');
{
  /** Variation moyenne d'Elo par partie, loin du plancher, pour un taux de victoires donné. */
  function pente(taux, joueurs, parties, graine) {
    const alea = aleaDeGraine(graine);
    let total = 0;
    for (let j = 0; j < joueurs; j++) {
      let p = { ...profilNeuf(), elo: 6000, ligue: 10, plusHauteLigue: 10 };
      for (let n = 0; n < parties; n++) {
        p = appliquerResultat(p, { issue: alea() < taux ? 'victoire' : 'defaite', duree: 600, contreOrdinateur: false, jour: '' }).profil;
        p.coffres = [];   // jamais ouverts ici : inutile de les porter
      }
      total += p.elo - 6000;
    }
    return total / (joueurs * parties);
  }
  const tiers = pente(1 / 3, 400, 200, 2026);
  check('à une victoire sur trois, l’Elo moyen ne monte ni ne descend', Math.abs(tiers) < 0.3, `${tiers >= 0 ? '+' : ''}${tiers.toFixed(3)} point par partie`);
  const moitie = pente(1 / 2, 200, 200, 2027);
  check('à une victoire sur deux, il monte de 7,5 points par partie', proche(moitie, 7.5, 0.4), `+${moitie.toFixed(3)}`);
}

// ---------------------------------------------------------------------------
// Abandons à la chaîne, et classement joué contre l'ordinateur
// ---------------------------------------------------------------------------
console.log('\n--- Abandons à la chaîne, classement contre l’ordinateur ---');
{
  // Douze abandons dès la première seconde, sur quatre jours : ils coûtent
  // leurs points et rien d'autre.
  let p = profilA(60);   // ligue 1 : l'Atlante n'est pas encore offert par la ligue
  const evenements = [];
  for (let i = 0; i < 12; i++) {
    const r = appliquerResultat(p, partie('abandon', { duree: 1, jour: jourDe(Math.floor(i / 3)) }));
    p = r.profil;
    evenements.push(...r.evenements);
  }
  check('douze abandons précoces coûtent leurs points, jusqu’au plancher', p.elo === 0 && p.defaites === 12 && p.abandonsPrecoces === 12);
  check('… sans donner un seul coffre', p.coffres.length === 0 && parType(evenements, 'coffre').length === 0);
  check('… sans débloquer la troupe promise après dix parties', !p.debloquees.triton && parType(evenements, 'troupeDebloquee').length === 0);
  check('… et sans compter pour le coffre de la semaine', p.semaine.jours === 0 && coffresDe(p, 'or') === 0);
  const jouees = jouer(profilNeuf(), 'DDDDDDDDDD');
  check('dix défaites jouées jusqu’au bout, elles, débloquent la troupe', jouees.profil.debloquees.triton === 'parties' && jouees.profil.abandonsPrecoces === 0);
  const relu = migrerProfil(JSON.parse(JSON.stringify(p)));
  check('le compteur des abandons précoces survit à un aller-retour', relu.abandonsPrecoces === 12);
  check('… et ne dépasse jamais le nombre de défaites', migrerProfil({ ...profilNeuf(), defaites: 3, abandonsPrecoces: 50 }).abandonsPrecoces === 3);

  // Tant que le jeu entre joueurs n'existe pas, le classement se joue contre
  // l'ordinateur : la partie compte à toutes les ligues.
  const haut = appliquerResultat(profilA(780), partie('victoire', { contreOrdinateur: 'echelle' }));
  check('classement joué contre l’ordinateur : la victoire compte au-delà de la ligue 4',
    haut.profil.elo === 810 && parType(haut.evenements, 'elo')[0].classee === true);
  const bas = appliquerResultat(profilA(780), partie('defaite', { contreOrdinateur: 'echelle' }));
  check('… et la défaite aussi', bas.profil.elo === 765);
}

// ---------------------------------------------------------------------------
// Failles fermées après relecture
// ---------------------------------------------------------------------------
console.log('\n--- Failles fermées après relecture ---');
{
  // Raser son propre bâtiment principal finit la partie en une seconde, sans
  // le drapeau d'abandon : cette défaite-là ne vaut rien non plus.
  let p = profilNeuf();
  const evenements = [];
  for (let i = 0; i < 100; i++) {
    const r = appliquerResultat(p, partie('defaite', { duree: 0.1, jour: jourDe(i % 7), contreOrdinateur: 'echelle' }));
    p = r.profil;
    evenements.push(...r.evenements);
  }
  check('cent défaites d’une seconde : ni coffre, ni troupe, ni jour compté',
    p.coffres.length === 0 && parType(evenements, 'coffre').length === 0 && parType(evenements, 'troupeDebloquee').length === 0
    && p.semaine.jours === 0 && p.abandonsPrecoces === 100 && p.defaites === 100 && p.elo === 0);
  const vraie = appliquerResultat(profilNeuf(), partie('defaite', { duree: 120 }));
  check('une défaite de deux minutes, elle, compte : elle donne son coffre', vraie.profil.coffres.length === 1 && vraie.profil.coffres[0].origine === 'defaite' && vraie.profil.abandonsPrecoces === 0);
  const eclair = appliquerResultat(profilNeuf(), partie('victoire', { duree: 30 }));
  check('une victoire rapide reste une victoire', eclair.profil.elo === 30 && coffresDe(eclair.profil, 'bois') === 1);

  // La même partie ne se compte qu'une fois.
  const une = appliquerResultat(profilNeuf(), partie('victoire', { id: 'partie-a' }));
  const deux = appliquerResultat(une.profil, partie('victoire', { id: 'partie-a' }));
  check('la même partie comptée deux fois : la seconde est ignorée',
    une.profil.elo === 30 && deux.profil.elo === 30 && deux.profil.victoires === 1 && coffresDe(deux.profil, 'bois') === 1
    && egal(deux.evenements, [{ type: 'partieAnnulee', raison: 'dejaComptee' }]));
  const autre = appliquerResultat(deux.profil, partie('victoire', { id: 'partie-b' }));
  check('… une autre partie compte', autre.profil.elo === 60 && egal(autre.profil.comptees, ['partie-a', 'partie-b']));
  const sansId = appliquerResultat(appliquerResultat(profilNeuf(), partie('victoire')).profil, partie('victoire'));
  check('… sans identifiant, chaque résultat compte (essais, anciennes sauvegardes)', sansId.profil.elo === 60 && sansId.profil.comptees.length === 0);
  const abandonnee = appliquerResultat(profilNeuf(), partie('abandon', { id: 'partie-c', duree: 300 }));
  check('… une partie abandonnée puis reprise ailleurs et gagnée ne rapporte rien',
    appliquerResultat(abandonnee.profil, partie('victoire', { id: 'partie-c' })).profil.elo === abandonnee.profil.elo);
  let plein = profilNeuf();
  for (let i = 0; i < R.profil.comptees + 15; i++) plein = appliquerResultat(plein, partie('egalite', { id: `p${i}` })).profil;
  check('… la liste des parties comptées reste bornée, et survit à un aller-retour',
    plein.comptees.length === R.profil.comptees && plein.comptees[plein.comptees.length - 1] === `p${R.profil.comptees + 14}`
    && egal(migrerProfil(JSON.parse(JSON.stringify(plein))).comptees, plein.comptees));
  check('… un identifiant trafiqué n’entre pas au profil',
    migrerProfil({ ...profilNeuf(), comptees: ['bon', 12, '', 'x'.repeat(65), null] }).comptees.join() === 'bon');

  // L'horloge.
  let h = appliquerResultat(profilNeuf(), partie('victoire', { jour: '2031-01-01' })).profil;   // horloge en avance
  h = appliquerResultat(h, partie('victoire', { jour: jourDe(2) })).profil;                       // horloge corrigée
  check('une horloge en avance puis corrigée ne bloque rien : la partie compte au bon jour et donne son coffre', h.jour.date === jourDe(2) && h.jour.parties === 1 && coffresDe(h, 'bois') === 2);
  let v = profilNeuf();
  for (let i = 0; i < 5; i++) v = appliquerResultat(v, partie('victoire', { jour: jourDe(3) })).profil;
  v = appliquerResultat(v, partie('victoire', { jour: jourDe(2) })).profil;                       // la veille : un fuseau
  check('un recul d’un seul jour ne ramène pas à la veille : la partie compte au jour en cours', v.jour.date === jourDe(3) && v.jour.parties === 6 && coffresDe(v, 'bois') === 6);
  check('la semaine d’un jour : lundi et dimanche ensemble, le lundi suivant à part',
    semaineDuJour(jourDe(0)) === semaineDuJour(jourDe(6)) && semaineDuJour(jourDe(7)) === semaineDuJour(jourDe(0)) + 1 && semaineDuJour('hier') === null);
}

console.log(`\n${failures === 0 ? 'Tous les tests passent' : failures + ' test(s) en échec'}`);
process.exit(failures === 0 ? 0 : 1);
