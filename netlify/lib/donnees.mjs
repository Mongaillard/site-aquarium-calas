// Contenus du site (modifiés depuis l’administration du contenu) partagés avec les fonctions serveur.
import site from '../../src/_data/site.json' with { type: 'json' };
import formules from '../../src/_data/formules.json' with { type: 'json' };
import options from '../../src/_data/options.json' with { type: 'json' };
import decors from '../../src/_data/decors.json' with { type: 'json' };
import { construireCatalogue } from '../../src/assets/js/devis-calc.js';

export { site, formules, options, decors };
export const catalogue = construireCatalogue(formules.liste, options.liste, site);
