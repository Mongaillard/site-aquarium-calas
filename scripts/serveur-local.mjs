// Serveur Node : sert le site construit (_site) et exécute les fonctions /api/*, dossiers stockés en fichiers JSON.
// Développement : npm run dev  (http://localhost:8888, administration : /admin/, mot de passe « demo »)
// Production hors Netlify : npm start  (LINSTANT_PRODUCTION=1, voir HEBERGEMENT.md)
import http from 'node:http';
import { readFile, stat } from 'node:fs/promises';
import { join, extname, resolve, sep } from 'node:path';
import { readdirSync } from 'node:fs';

process.env.LINSTANT_STOCKAGE ||= 'fichiers';
const production = !!process.env.LINSTANT_PRODUCTION;
if (production) {
  const manquantes = ['ADMIN_MOT_DE_PASSE', 'SECRET_SESSION'].filter((v) => !process.env[v]);
  if (manquantes.length) { console.error('Variables obligatoires en production : ' + manquantes.join(', ')); process.exit(1); }
  if (!process.env.RESEND_API_KEY || !process.env.EMAIL_EXPEDITEUR) console.warn('Attention : RESEND_API_KEY ou EMAIL_EXPEDITEUR absent, aucun e-mail ne partira.');
}
const racine = resolve(process.cwd(), '_site');
const port = Number(process.env.PORT || 8888);
const types = { '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.json': 'application/json', '.xml': 'application/xml', '.txt': 'text/plain', '.yml': 'text/yaml', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp' };

const fonctions = [];
for (const f of readdirSync(join(process.cwd(), 'netlify/functions')).filter((n) => n.endsWith('.mjs'))) {
  const mod = await import(join(process.cwd(), 'netlify/functions', f));
  for (const p of [].concat(mod.config.path)) fonctions.push({ motif: new RegExp('^' + p.replace(/\*/g, '.*') + '$'), gestion: mod.default });
}

http.createServer(async (req, res) => {
  const proto = String(req.headers['x-forwarded-proto'] || 'http').split(',')[0].trim();
  const url = new URL(req.url, `${proto}://${req.headers['x-forwarded-host'] || req.headers.host}`);
  const fn = fonctions.find((f) => f.motif.test(url.pathname));
  if (fn) {
    const morceaux = [];
    for await (const c of req) morceaux.push(c);
    const requete = new Request(url, { method: req.method, headers: req.headers, body: ['GET', 'HEAD'].includes(req.method) ? undefined : Buffer.concat(morceaux) });
    try {
      const reponse = await fn.gestion(requete, {});
      const entetes = Object.fromEntries(reponse.headers);
      const cookies = reponse.headers.getSetCookie();
      if (cookies.length) entetes['set-cookie'] = cookies;
      res.writeHead(reponse.status, entetes);
      res.end(Buffer.from(await reponse.arrayBuffer()));
    } catch (e) {
      console.error(e);
      res.writeHead(500, { 'Content-Type': 'application/json' }).end(JSON.stringify({ ok: false, erreur: e.message }));
    }
    return;
  }
  let chemin;
  try { chemin = resolve(racine, '.' + decodeURIComponent(url.pathname)); } catch (e) { chemin = racine + sep + '404'; }
  if (chemin !== racine && !chemin.startsWith(racine + sep)) { res.writeHead(400).end(); return; }
  try { if ((await stat(chemin)).isDirectory()) chemin = join(chemin, 'index.html'); } catch (e) { /* 404 plus bas */ }
  try {
    const contenu = await readFile(chemin);
    res.writeHead(200, { 'Content-Type': types[extname(chemin)] || 'application/octet-stream' }).end(contenu);
  } catch (e) {
    res.writeHead(404, { 'Content-Type': 'text/html; charset=utf-8' }).end(await readFile(join(racine, '404.html')).catch(() => 'Introuvable'));
  }
}).listen(port, () => console.log(production ? `L’INSTANT en production sur le port ${port}` : `L’INSTANT en local : http://localhost:${port}  (administration : /admin/, mot de passe « demo »)`));
