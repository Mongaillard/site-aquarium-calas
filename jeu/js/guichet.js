// ---------------------------------------------------------------------------
// Le guichet : par où passe tout ce que le joueur demande au monde.
//
// L'interface ne touche jamais au monde. Elle remplit un ordre (js/ordres.js)
// et le donne ici :
//   seul       il s'exécute aussitôt, comme si l'interface l'avait fait
//              elle-même, et `suite` reçoit tout de suite ce qu'il a donné ;
//   en ligne   il part au relais (js/en-ligne.js), et s'exécutera chez tous au
//              même pas, une fraction de seconde plus tard. `suite` n'est
//              appelée qu'à ce moment-là, avec ce qu'il a vraiment donné. En
//              attendant, à l'interface de répondre au doigt : une marque au
//              sol, un son.
// La règle est tenue par test/guichet.test.js, qui cherche dans l'interface
// tout appel direct à une fonction du monde qui le modifie.
// ---------------------------------------------------------------------------

import { executer } from './ordres.js';

export class Guichet {
  /** `ligne` : la partie en ligne qui relaie les ordres (js/en-ligne.js), ou null. */
  constructor(world, ligne = null) { this.world = world; this.ligne = ligne; }

  /** Un ordre donné ici s'exécute-t-il plus tard ? */
  get differe() { return !!this.ligne; }

  /**
   * Donne un ordre au nom du joueur de cet appareil. `suite(effet)` : ce que le monde a rendu, ou null s'il l'a refusé.
   * Rend faux si l'ordre n'a pas pu partir.
   */
  donner(ordre, suite = null) {
    const complet = { ...ordre, place: this.world.humanIndex };
    if (this.ligne) return this.ligne.donner(complet, suite);
    const r = executer(this.world, complet);
    if (suite) suite(r.ok ? r.effet : null);
    return r.ok;
  }
}
