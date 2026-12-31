// ---------------------------------------------------------------------------
// La forme des ordres : quels types existent, et ce que chacun porte.
//
// Ce module n'importe rien. Le jeu s'en sert (js/ordres.js), et le relais des
// parties en ligne aussi (serveur/salon.js) : tout ce qui arrive du réseau
// passe par `lireOrdre`, qui refait l'ordre champ par champ à partir de cette
// table, ou le refuse. Rien d'autre ne va plus loin — ni un champ inconnu, ni
// une liste sans fin, ni un nombre qui n'en est pas un.
// ---------------------------------------------------------------------------

/** Les types d'ordre, et ce que chacun doit porter. */
export const ORDRES = {
  aller: 'unites, x, y [, cible] [, agressif] [, garde]',   // se déplacer — ou récolter, attaquer, bâtir : selon ce qui est visé (`cible` : son identifiant, ou null pour le sol)
  marche: 'unites, x, y',                     // marche offensive : tout ce qu'on croise se combat
  arreter: 'unites',
  attitude: 'unites, attitude',
  abriter: 'unites, batiment',                // dans un bâtiment qui abrite
  liberer: 'batiment',                        // faire sortir ceux qu'il abrite
  cloche: '',                                 // la cloche du village
  embarquer: 'unites, navire',
  appeler: 'navires',                         // les soldats au repos tout près montent à bord
  debarquer: 'navires',                       // à la rive la plus proche
  renvoyer: 'unites',                         // se défaire de ces troupes
  affecter: 'unite, ressource',               // un ouvrier au gisement le plus proche
  renfort: 'unite, chantiers',                // un ouvrier au chantier qui en a le plus besoin, parmi ceux-là
  repartition: 'parts ({food, wood, gold}, en %, ou null)',   // qui récolte quoi (js/parts.js)
  ouvriersAuto: 'oui',                        // les ouvriers sans travail en reprennent un d'eux-mêmes
  former: 'batiment, troupe',                 // mettre une troupe en file
  annulerFile: 'batiment, rang, quoi',        // retirer de la file ce qui s'y trouve à ce rang
  age: 'batiment',                            // passer à l'âge suivant
  recherche: 'batiment, tech',
  ralliement: 'batiment, x, y [, cible]',
  batir: 'batiment (le type), tx, ty [, unites]',
  rempart: 'cases, portails ([[tx, ty], …]) [, unites]',   // une ligne de mur et ses portails (js/remparts.js)
  verrou: 'batiment, ferme',                  // verrouiller un portail, ou le rouvrir
  annulerChantier: 'batiment',                // (un morceau de mur : toute la suite pas encore commencée avec lui)
  raser: 'batiment',
  consigne: 'allie, consigne [, x, y]',       // par équipes : à un allié tenu par l'ordinateur
  pouvoir: 'geste [, x, y [, x2, y2]]',       // le pouvoir de son peuple (js/pouvoirs.js)
  quitter: '',                                // se rendre — ou, s'il reste quelqu'un dans l'équipe, laisser sa place à l'ordinateur
};

/** Le plus d'unités, et le plus de cases, qu'un ordre puisse porter. */
export const UNITES_MAX = 300, CASES_MAX = 400;

const entier = (v) => Number.isInteger(v) && v >= 0 && v < 1e9;
const nombre = (v) => typeof v === 'number' && Number.isFinite(v) && Math.abs(v) < 1e6;
const liste = (v, max, bon) => Array.isArray(v) && v.length <= max && v.every(bon);

/** Ce que chaque sorte de champ accepte. */
const SORTES = {
  id: entier,
  idOuNon: (v) => v === null || entier(v),
  ids: (v) => liste(v, UNITES_MAX, entier) && v.length > 0,
  idsOuVide: (v) => liste(v, UNITES_MAX, entier),
  entier, nombre,
  oui: (v) => typeof v === 'boolean',
  nom: (v) => typeof v === 'string' && /^[A-Za-z][A-Za-z0-9-]{0,31}$/.test(v),
  cases: (v) => liste(v, CASES_MAX, (c) => Array.isArray(c) && c.length === 2 && c.every((n) => Number.isInteger(n) && n >= 0 && n < 1000)),
  parts: (v) => v === null || (!!v && typeof v === 'object' && ['food', 'wood', 'gold'].every((t) => Number.isInteger(v[t]) && v[t] >= 0 && v[t] <= 100)),
};

/** (Un « ? » : le champ peut manquer.) */
const FORMES = {
  aller: { unites: 'ids', x: 'nombre', y: 'nombre', cible: 'idOuNon', agressif: 'oui?', garde: 'oui?' },
  marche: { unites: 'ids', x: 'nombre', y: 'nombre' },
  arreter: { unites: 'ids' },
  attitude: { unites: 'ids', attitude: 'nom' },
  abriter: { unites: 'ids', batiment: 'id' },
  liberer: { batiment: 'id' },
  cloche: {},
  embarquer: { unites: 'ids', navire: 'id' },
  appeler: { navires: 'ids' },
  debarquer: { navires: 'ids' },
  renvoyer: { unites: 'ids' },
  affecter: { unite: 'id', ressource: 'nom' },
  renfort: { unite: 'id', chantiers: 'ids' },
  repartition: { parts: 'parts' },
  ouvriersAuto: { oui: 'oui' },
  former: { batiment: 'id', troupe: 'nom' },
  annulerFile: { batiment: 'id', rang: 'entier', quoi: 'nom' },
  age: { batiment: 'id' },
  recherche: { batiment: 'id', tech: 'nom' },
  ralliement: { batiment: 'id', x: 'nombre', y: 'nombre', cible: 'idOuNon' },
  batir: { batiment: 'nom', tx: 'entier', ty: 'entier', unites: 'idsOuVide?' },
  rempart: { cases: 'cases', portails: 'cases', unites: 'idsOuVide?' },
  verrou: { batiment: 'id', ferme: 'oui' },
  annulerChantier: { batiment: 'id' },
  raser: { batiment: 'id' },
  consigne: { allie: 'entier', consigne: 'nom', x: 'nombre?', y: 'nombre?' },
  pouvoir: { geste: 'nom', x: 'nombre?', y: 'nombre?', x2: 'nombre?', y2: 'nombre?' },
  quitter: {},
};

/**
 * Refait un ordre venu du réseau : un objet neuf, qui ne porte que les champs de son type, chacun de la bonne sorte — ou null.
 * La `place` n'en fait pas partie : c'est le relais qui dit qui a parlé.
 */
export function lireOrdre(brut) {
  if (!brut || typeof brut !== 'object' || Array.isArray(brut) || typeof brut.type !== 'string' || !Object.prototype.hasOwnProperty.call(FORMES, brut.type)) return null;
  const forme = FORMES[brut.type], ordre = { type: brut.type };
  for (const champ in forme) {
    const libre = forme[champ].endsWith('?'), sorte = libre ? forme[champ].slice(0, -1) : forme[champ];
    const v = Object.prototype.hasOwnProperty.call(brut, champ) ? brut[champ] : undefined;
    if (v === undefined || (libre && v === null)) { if (libre) continue; return null; }
    if (!SORTES[sorte](v)) return null;
    ordre[champ] = sorte === 'parts' && v ? { food: v.food, wood: v.wood, gold: v.gold } : v;
  }
  return ordre;
}
