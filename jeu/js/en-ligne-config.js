// ---------------------------------------------------------------------------
// Où se trouve le relais des parties en ligne : la seule ligne à changer pour
// ouvrir le jeu entre amis.
//
// Vide, le jeu n'en montre rien : ni bouton à l'accueil, ni connexion. Une fois
// le relais en ligne (serveur/LISEZMOI.md), mettre ici son adresse, en wss://.
// ---------------------------------------------------------------------------

export const RELAIS = '';

/** L'adresse où ouvrir le jeu depuis un lien d'invitation (`?salon=CODE`), quand l'application n'est pas installée. Vide : l'adresse de la page. */
export const PAGE_DU_JEU = '';

/**
 * L'adresse du relais pour cette page, ou '' s'il n'y en a pas. Sur un ordinateur de développement seulement, `?relais=ws://…`
 * en désigne un autre : un lien reçu ne peut pas détourner un joueur vers un relais inconnu.
 */
export function adresseDuRelais(page = typeof location === 'undefined' ? null : location) {
  if (page && ['localhost', '127.0.0.1'].includes(page.hostname) && page.protocol === 'http:') {
    const demandee = new URLSearchParams(page.search).get('relais');
    if (demandee && /^ws:\/\/(localhost|127\.0\.0\.1):\d+$/.test(demandee)) return demandee;
  }
  return RELAIS;
}
