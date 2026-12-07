import { readFileSync } from 'node:fs';
import { construireCatalogue, formaterChf } from './src/assets/js/devis-calc.js';

const APERCU = !!process.env.APERCU; // build « aperçu » : liens relatifs, consultable sans serveur

export default function (config) {
  // Étiquettes « à fournir » : selon le réglage du site, sauf pour le rendu final (RENDU_FINAL=1)
  config.addGlobalData('chantier', () => !process.env.RENDU_FINAL && JSON.parse(readFileSync('src/_data/site.json', 'utf8')).modeChantier);
  config.addPassthroughCopy({ 'src/assets': 'assets' });
  config.addPassthroughCopy({ 'src/admin': 'admin' });
  config.addPassthroughCopy({ 'src/favicon.svg': 'favicon.svg' });
  config.ignores.add('src/admin/**');

  // Éléments actifs pour un univers (« particulier » ou « entreprise »)
  config.addFilter('pourUnivers', (liste, univers) =>
    (liste || []).filter((x) => x.actif !== false && (!univers || x[univers])));
  config.addFilter('chf', (n) => formaterChf(n));
  config.addFilter('catalogue', (formules, options, site) => construireCatalogue(formules, options, site));
  config.addFilter('jsonScript', (v) => JSON.stringify(v).replace(/</g, '\\u003c'));
  config.addFilter('trouver', (liste, id) => (liste || []).find((x) => x.id === id));
  config.addFilter('ambiances', (liste) => [...new Set(liste.map((d) => d.ambiance))]);

  if (APERCU) {
    // Transforme les liens absolus (/page/) en liens relatifs (../page/index.html)
    config.addTransform('liens-relatifs', function (contenu) {
      const sortie = this.page.outputPath || '';
      if (!sortie.endsWith('.html')) return contenu;
      const profondeur = sortie.replace(/^(\.\/)?_apercu\//, '').split('/').length - 1;
      const prefixe = profondeur ? '../'.repeat(profondeur) : './';
      return contenu.replace(/(href|src|action)="\/(?!\/)([^"#?]*)([^"]*)"/g, (m, attr, chemin, suite) => {
        let p = chemin;
        if (attr !== 'src' && (p === '' || p.endsWith('/'))) p += 'index.html';
        return `${attr}="${prefixe}${p}${suite}"`;
      });
    });
  }

  return {
    dir: { input: 'src', output: APERCU ? '_apercu' : '_site', includes: '_includes', data: '_data' },
    templateFormats: ['njk'],
    htmlTemplateEngine: 'njk',
  };
}
