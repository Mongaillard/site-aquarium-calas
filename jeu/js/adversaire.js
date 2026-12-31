// ---------------------------------------------------------------------------
// L'adversaire qui s'adapte : l'ordinateur lève le pied quand le joueur perd,
// et revient à sa force quand il gagne.
//
// Un seul nombre, le CRAN, de zéro (sa force entière : celle de la difficulté
// ou de la ligue) au dernier de la table. Il vit dans le profil du joueur
// (js/progression.js, `adversaire`) et vaut pour toutes ses parties contre
// l'ordinateur, classées ou non. Jamais sous zéro : gagner ne rend pas
// l'ordinateur plus fort que ce qu'on a choisi.
//
// Un cran ne rend pas l'ordinateur bête : il pense, bâtit et attaque de la
// même façon. Il va moins vite — sa récolte, ses casernes, ses ouvriers — et
// laisse plus de temps avant et entre ses attaques. Ses troupes, elles, se
// battent comme avant : l'équilibre entre les peuples n'y change rien.
//
// Rien ici ne lit ni n'écrit quoi que ce soit : des fonctions pures, que le
// profil, la partie (js/game.js) et le banc d'essai (outils/debutant.mjs)
// partagent. Les valeurs ont été réglées avec ce banc.
// ---------------------------------------------------------------------------

import { DIFFICULTIES } from './config.js';

/**
 * Les crans, du plus fort au plus doux. Chaque ligne se lit par rapport à la difficulté choisie (js/config.js, DIFFICULTIES) :
 *   recolte   : sa vitesse de récolte, en pour-cent de la sienne ;
 *   formation : la vitesse de ses casernes, de même ;
 *   ouvriers  : combien d'ouvriers il s'accorde en moins (jamais moins d'`ouvriersMin` en tout) ;
 *   delai     : l'attente entre deux vagues, en pour-cent ;
 *   pas       : ce que chaque vague demande de plus que la précédente, en pour-cent ;
 *   treve     : aucune vague avant cette part, en pour-cent, de la trêve du Facile ; en Facile, la moitié de cette part s'ajoute à la sienne.
 * Dès le premier cran, une vague n'emmène que le nombre de soldats qui la déclenche, comme en Facile (`petitesVagues`).
 *
 * La marche :
 *   defaites  : de combien de crans monte la première défaite de suite, la deuxième, la troisième et les suivantes ;
 *   victoires : de combien descend la première victoire de suite, la deuxième et les suivantes ;
 *   depart    : le cran d'un joueur qui n'a encore rien joué ;
 *   difficile : en Difficile choisi (partie libre), les seuls `crans` qu'il lève, à partir de ce cran-là (`depuis`) ;
 *   precoce   : une défaite d'avant cette durée (en secondes) ne dit rien du joueur : elle ne compte pas ;
 *   abandon   : un abandon ne compte comme une défaite qu'après cette durée, et si le joueur était mené au score.
 */
export const ADVERSAIRE = {
  crans: [
    { recolte: 100, formation: 100, ouvriers: 0, delai: 100, pas: 100, treve: 0 },
    { recolte: 90, formation: 85, ouvriers: 2, delai: 130, pas: 80, treve: 30 },
    { recolte: 80, formation: 72, ouvriers: 4, delai: 170, pas: 65, treve: 55 },
    { recolte: 70, formation: 60, ouvriers: 6, delai: 220, pas: 50, treve: 80 },
    { recolte: 60, formation: 50, ouvriers: 8, delai: 280, pas: 40, treve: 100 },
    { recolte: 50, formation: 42, ouvriers: 10, delai: 350, pas: 30, treve: 120 },
    { recolte: 42, formation: 35, ouvriers: 12, delai: 430, pas: 25, treve: 140 },
    // (Les deux derniers ne servent qu'à qui a perdu cinq ou six fois de suite : ils arrêtent les longues séries.)
    { recolte: 34, formation: 27, ouvriers: 14, delai: 520, pas: 20, treve: 160 },
    { recolte: 26, formation: 20, ouvriers: 16, delai: 620, pas: 20, treve: 180 },
  ],
  ouvriersMin: 8,
  defaites: [1, 2, 2],
  victoires: [1, 1],
  depart: 3,
  difficile: { depuis: 3, crans: 1 },
  precoce: 120,
  abandon: 180,
};

/** Un cran de la table : entier, entre zéro et le dernier ; zéro pour tout ce qui n'en est pas un. */
export function cranLu(cran) {
  return typeof cran === 'number' && Number.isFinite(cran) ? Math.max(0, Math.min(ADVERSAIRE.crans.length - 1, Math.floor(cran))) : 0;
}

/**
 * Les crans que reçoit une partie de cette difficulté. Qui choisit « Difficile » en partie libre l'a voulu : l'adversaire n'y
 * lève le pied que d'un cran, et seulement après une vraie série — Difficile reste difficile. En partie classée, c'est la ligue
 * qui choisit la difficulté : tous les crans jouent.
 */
export function cranDeLaPartie(cran, difficulte, classee = false) {
  const n = cranLu(cran), { depuis, crans } = ADVERSAIRE.difficile;
  return difficulte === 'hard' && !classee ? (n >= depuis ? crans : 0) : n;
}

/**
 * La difficulté adoucie de ce cran, pour l'ordinateur (js/ai.js). Au cran zéro, c'est l'objet reçu lui-même : la partie est
 * celle d'avant, au pas près. L'original n'est jamais modifié.
 */
export function adoucir(difficulte, cran) {
  const n = cranLu(cran);
  if (!n) return difficulte;
  const c = ADVERSAIRE.crans[n];
  const treve = {};
  for (const [format, entiere] of Object.entries(DIFFICULTIES.easy.treve)) {
    treve[format] = Math.round(difficulte.treve ? difficulte.treve[format] + (entiere * c.treve) / 200 : (entiere * c.treve) / 100);
  }
  return {
    ...difficulte,
    gatherBonus: (difficulte.gatherBonus * c.recolte) / 100,
    formation: Math.round(((difficulte.formation || 100) * c.formation) / 100),
    maxVillagers: Math.max(ADVERSAIRE.ouvriersMin, difficulte.maxVillagers - c.ouvriers),
    armyStep: Math.max(1, Math.round((difficulte.armyStep * c.pas) / 100)),
    attackDelay: Math.round((difficulte.attackDelay * c.delai) / 100),
    petitesVagues: true,
    treve,
  };
}

/** Sa récolte à ce cran, en pour-cent : en partie classée, elle vient de la ligue et non de la difficulté (js/game.js). */
export const recolteDuCran = (cran) => ADVERSAIRE.crans[cranLu(cran)].recolte;

/** Ce que retient le profil : le cran, et la suite en cours — des victoires de suite au-dessus de zéro, des défaites en dessous. */
export const adversaireNeuf = () => ({ cran: cranLu(ADVERSAIRE.depart), serie: 0 });

/**
 * L'état après une partie finie. `partie` : { issue, duree, menee } — l'issue dans les mots de js/progression.js, la durée en
 * secondes, et si le joueur était mené au score au moment d'abandonner. Rend l'état reçu quand la partie ne compte pas : elle est
 * annulée, l'autre est parti, la défaite est arrivée trop tôt, ou c'est un abandon qui ne dit rien — quitter une partie à peine
 * commencée, ou qu'on était en train de gagner, n'adoucit personne.
 */
export function suivre(etat, partie) {
  const { issue, duree, menee } = partie || {};
  const long = (seuil) => duree >= seuil;
  let gagnee;
  if (issue === 'victoire') gagnee = true;
  else if (issue === 'defaite' && long(ADVERSAIRE.precoce)) gagnee = false;
  else if (issue === 'abandon' && menee === true && long(ADVERSAIRE.abandon)) gagnee = false;
  else if (issue === 'egalite') return { cran: etat.cran, serie: 0 };
  else return etat;
  const serie = gagnee ? Math.max(0, etat.serie) + 1 : Math.min(0, etat.serie) - 1;
  const marche = gagnee ? ADVERSAIRE.victoires : ADVERSAIRE.defaites;
  const saut = marche[Math.min(Math.abs(serie), marche.length) - 1];
  return { cran: cranLu(etat.cran + (gagnee ? -saut : saut)), serie };
}
