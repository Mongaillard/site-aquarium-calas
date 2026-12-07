// Construit une démonstration autonome du site dans _demo/ (sans serveur) :
// liens relatifs, API simulée dans le navigateur, données d’exemple, espace de gestion inclus.
// Usage : npm run demo
import { execSync } from 'node:child_process';
import { cp, rm, readFile, writeFile, readdir, mkdir } from 'node:fs/promises';
import { join, relative, dirname } from 'node:path';
import { build } from 'esbuild';

const RACINE = process.cwd();
const SORTIE = join(RACINE, '_demo');
const REMPL = join(RACINE, 'scripts/demo/remplacements.mjs');

execSync('npx eleventy', { stdio: 'inherit', env: { ...process.env, APERCU: '1' } });
await rm(SORTIE, { recursive: true, force: true });
await cp(join(RACINE, '_apercu'), SORTIE, { recursive: true });
await rm(join(SORTIE, 'admin/contenu'), { recursive: true, force: true });

// API dans le navigateur
await build({
  entryPoints: [join(RACINE, 'scripts/demo/navigateur.mjs')],
  bundle: true, format: 'iife', platform: 'browser', target: 'es2020', minify: true,
  outfile: join(SORTIE, 'assets/js/demo-api.js'),
  define: { 'process.env': '{"RESEND_API_KEY":"demo"}' },
  plugins: [{
    name: 'remplacements',
    setup(b) {
      b.onResolve({ filter: /^node:crypto$|\/(stockage|auth|notifications|pdf)\.mjs$/ }, (args) =>
        args.importer.endsWith('remplacements.mjs') ? undefined : { path: REMPL });
    },
  }],
});

// Exemples de PDF (rendus en images) pour la démonstration
const exemples = process.env.DEMO_EXEMPLES_PDF;
if (exemples) {
  await mkdir(join(SORTIE, 'assets/img/demo'), { recursive: true });
  for (const f of ['devis-1.png', 'facture-1.png', 'facture-2.png']) await cp(join(exemples, f), join(SORTIE, 'assets/img/demo', f));
}

// Pages : script de démonstration en tête, liens relatifs pour l’espace de gestion
const relatif = (fichier, html) => {
  const prof = relative(SORTIE, fichier).split('/').length - 1;
  const pre = prof ? '../'.repeat(prof) : './';
  html = html.replace(/(href|src|action)="\/(?!\/)([^"#?]*)([^"]*)"/g, (m, attr, chemin, suite) => {
    let c = chemin;
    if (attr !== 'src' && (c === '' || c.endsWith('/'))) c += 'index.html';
    return `${attr}="${pre}${c}${suite}"`;
  });
  return html.replace(/(<meta charset="utf-8">)/i, `$1\n  <script src="${pre}assets/js/demo-api.js"></script>`);
};
async function* pages(d) {
  for (const e of await readdir(d, { withFileTypes: true })) {
    const p = join(d, e.name);
    if (e.isDirectory()) yield* pages(p); else if (e.name.endsWith('.html')) yield p;
  }
}
for await (const f of pages(SORTIE)) {
  let html = relatif(f, await readFile(f, 'utf8'));
  if (f === join(SORTIE, 'index.html') && !html.includes('claude:search')) {
    html = html.replace(/(<\/title>)/, '$1\n  <meta name="claude:search" content="Démonstration du site d’un service de photobooth à Genève et dans le canton de Vaud : deux univers, particuliers et entreprises, formules, décors, simulateur de devis en ligne et espace de gestion avec calendrier, devis et factures. Ressemble à un site vitrine d’événementiel avec un back-office.">');
  }
  await writeFile(f, html);
}
console.log('Démonstration prête dans _demo/ (ouvrir _demo/index.html via un serveur statique)');
