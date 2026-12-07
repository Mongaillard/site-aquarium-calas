// Serveur de développement : sert le site construit (_site) et exécute les fonctions /api/* en local.
// Usage : npm run dev  (puis http://localhost:8888, administration : /admin/ mot de passe « demo »)
import http from 'node:http';
import { readFile, stat } from 'node:fs/promises';
import { join, extname } from 'node:path';
import { readdirSync } from 'node:fs';

process.env.LINSTANT_STOCKAGE ||= 'fichiers';
const racine = join(process.cwd(), '_site');
const port = Number(process.env.PORT || 8888);
const types = { '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.json': 'application/json', '.xml': 'application/xml', '.txt': 'text/plain', '.yml': 'text/yaml', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp' };

const fonctions = [];
for (const f of readdirSync(join(process.cwd(), 'netlify/functions')).filter((n) => n.endsWith('.mjs'))) {
  const mod = await import(join(process.cwd(), 'netlify/functions', f));
  for (const p of [].concat(mod.config.path)) fonctions.push({ motif: new RegExp('^' + p.replace(/\*/g, '.*') + '$'), gestion: mod.default });
}

http.createServer(async (req, res) => {
  const url = new URL(req.url, `http://${req.headers.host}`);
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
  let chemin = join(racine, decodeURIComponent(url.pathname));
  try { if ((await stat(chemin)).isDirectory()) chemin = join(chemin, 'index.html'); } catch (e) { /* 404 plus bas */ }
  try {
    const contenu = await readFile(chemin);
    res.writeHead(200, { 'Content-Type': types[extname(chemin)] || 'application/octet-stream' }).end(contenu);
  } catch (e) {
    res.writeHead(404, { 'Content-Type': 'text/html; charset=utf-8' }).end(await readFile(join(racine, '404.html')).catch(() => 'Introuvable'));
  }
}).listen(port, () => console.log(`L’INSTANT en local : http://localhost:${port}  (administration : /admin/, mot de passe « demo »)`));
