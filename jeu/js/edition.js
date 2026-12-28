// ---------------------------------------------------------------------------
// L'édition du jeu, son nom et son éditeur : ce que les magasins d'applications
// regardent en premier.
//
// Deux éditions :
//   « web »     — la page (et l'artefact) : tout s'y montre, y compris ce qui
//                 sert à essayer (porte-monnaie d'essai, articles « bientôt »,
//                 réglages de mise au point de la pause) ;
//   « magasin » — l'application de l'App Store et de Google Play. Une version
//                 soumise doit être finie : pas de bouton d'essai, pas
//                 d'article annoncé « bientôt », pas d'option de mise au point
//                 (Apple, articles 2.1, 2.2 et 2.3.1). Elle vend les Couronnes
//                 en argent réel par le magasin (js/achats.js), et ne montre
//                 aucun prix tant que celui-ci n'a pas dit les siens.
//
// L'édition « magasin » se reconnaît à l'enveloppe native (Capacitor pose
// `window.Capacitor`) ou à la marque que pose `npm run magasin` dans la page
// (`window.__EDITION`). Pour la voir dans un navigateur : `?edition=magasin`.
//
// LE NOM. Le jeu s'appelle « Au doigt et à l'œil » en français et « Rule of
// Thumb » partout ailleurs (choisi le 9 octobre 2026) : les deux magasins
// acceptent un nom par langue, et c'est la même idée dans les deux — on y
// commande du bout du doigt, on y règne avec le pouce. Son premier nom de
// travail reprenait une marque de Microsoft (« Age of Empires », dont un jeu
// officiel existe sur les deux magasins : Apple 4.1(c) et 5.2.1 ; Google,
// « Impersonation ») : `manquesAvantMagasin` refuse toujours un tel nom.
//
// L'IDENTIFIANT est rempli depuis le 15 décembre 2026 (projet iOS, voir
// magasin/LISEZMOI.md) ; vide, `npm run magasin` refuserait de préparer
// l'application.
// ---------------------------------------------------------------------------

import { LANGUE } from './langue.js';

function lireEdition() {
  try {
    if (typeof globalThis === 'undefined') return 'web';
    if (globalThis.__EDITION === 'magasin' || globalThis.Capacitor) return 'magasin';
    if (globalThis.location && new URLSearchParams(globalThis.location.search).get('edition') === 'magasin') return 'magasin';
  } catch { /* pas de page : les essais sous Node */ }
  return 'web';
}

/** L'édition en cours : « web » ou « magasin ». */
export const EDITION = lireEdition();
/** Vrai dans l'application des magasins. */
export const EN_MAGASIN = EDITION === 'magasin';

/** Le nom du jeu, par langue : en français, et partout ailleurs. À changer ici, dans index.html et dans manifest.webmanifest. */
export const NOMS_DU_JEU = Object.freeze({ fr: 'Au doigt et à l’œil', ailleurs: 'Rule of Thumb' });
/** Le nom du jeu dans une langue donnée (« fr », « en »…). */
export const nomDuJeuEn = (langue) => (langue === 'fr' ? NOMS_DU_JEU.fr : NOMS_DU_JEU.ailleurs);
/** Le nom du jeu dans la langue en cours : son titre, et le mot posé dessous sur le couvercle (aucun aujourd'hui). */
export const NOM_DU_JEU = Object.freeze({ titre: nomDuJeuEn(LANGUE), suite: '' });
/** Le nom en une ligne. */
export const nomComplet = () => `${NOM_DU_JEU.titre}${NOM_DU_JEU.suite ? ` ${NOM_DU_JEU.suite}` : ''}`;

/**
 * L'éditeur du jeu, tel qu'il doit paraître dans l'écran « Confidentialité »
 * et sur la page de la politique de confidentialité : son nom (ou sa raison
 * sociale), une adresse de courriel où lui écrire, et — pour une société —
 * ses mentions légales (forme, siège, numéro d'immatriculation).
 * Pour l'instant un particulier ; le jour où le jeu passe sur un compte de
 * société, c'est ici que cela se change (et dans les deux magasins).
 */
export const EDITEUR = Object.freeze({ nom: 'Vincent Mongaillard', courriel: 'v.mongaillard@gmail.com', mentions: '' });

/**
 * L'identifiant de l'application dans les deux magasins, du type
 * « fr.exemple.nomdujeu » : des mots en minuscules séparés par des points.
 * Définitif une fois le jeu publié, et visible dans l'adresse de sa fiche
 * Google Play. Tiré du nom international (« Rule of Thumb ») ; il peut encore
 * changer tant qu'aucune version n'a été envoyée à App Store Connect — il faut
 * alors le changer aussi dans le projet Xcode (magasin/ios, PRODUCT_BUNDLE_IDENTIFIER),
 * ce que test/application-ios.test.js vérifie.
 */
export const IDENTIFIANT = 'fr.mongaillard.ruleofthumb';

/** Ce qui manque encore pour soumettre aux magasins : une liste de phrases, vide quand tout y est. */
export function manquesAvantMagasin(nom = NOM_DU_JEU, editeur = EDITEUR, identifiant = IDENTIFIANT) {
  const manques = [];
  if (/empires?/i.test(`${nom.titre} ${nom.suite}`) && /[âa]ge/i.test(nom.titre)) manques.push('Le nom du jeu reprend une marque de Microsoft (« Age of Empires ») : il faut en changer.');
  if (!editeur.nom.trim()) manques.push('Le nom de l’éditeur est vide.');
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(editeur.courriel.trim())) manques.push('L’adresse de courriel de l’éditeur est vide ou illisible.');
  // (Chaque mot commence par une lettre : c'est la règle d'Android, la plus stricte des deux.)
  if (!/^[a-z][a-z0-9]*(\.[a-z][a-z0-9]*){2,}$/.test(identifiant)) manques.push('L’identifiant de l’application est vide ou mal formé (attendu : « fr.exemple.nomdujeu »).');
  return manques;
}
