// ---------------------------------------------------------------------------
// Le relais sur un ordinateur : pour essayer, et pour les essais automatiques.
// La même logique que celle de Cloudflare (serveur/salon.js), dans un autre
// habit.   node serveur/local.mjs [--port 8787] [--dossiers dossier/]
//
// Puis, dans le navigateur, deux fenêtres (npm start sert le jeu) :
//   http://localhost:8080/?relais=ws://localhost:8787
// ---------------------------------------------------------------------------

import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { randomInt } from 'node:crypto';
import { pathToFileURL } from 'node:url';
import { Salon } from './salon.js';
import { sceller } from './dossier.js';
import { accepter } from './prises.mjs';
import { codeNeuf, lireCode } from '../js/salon-forme.js';

const alea = () => randomInt(2 ** 47) / 2 ** 47;

/** Ouvre le relais. `port` 0 : le premier libre. `allure` : combien de fois plus vite passe le temps (les essais). Rend { port, salons, fermer }. */
export function ouvrirLeRelais({ port = 0, dossiers = '', secret = process.env.SECRET_DOSSIERS || '', surDossier = null, allure = 1 } = {}) {
  const maintenant = () => Date.now() * allure;
  const salons = new Map();   // code -> { salon, minuterie, numeroGarde }

  /** Après chaque événement : garder ce qui doit l'être, et se faire réveiller à l'heure dite. */
  const suivre = (s) => {
    const { salon } = s;
    salon.aEnregistrer(); salon.aEcrire = false;   // (ici, rien ne survit au programme : la mémoire suffit)
    if (salon.etape === 'fin' && s.garde !== salon.numero) { s.garde = salon.numero; conserver(salon); }
    clearTimeout(s.minuterie);
    if (salon.clos) { salons.delete(salon.code); return; }
    const t = salon.prochain();
    if (t !== null) s.minuterie = setTimeout(() => { salon.battre(maintenant()); suivre(s); }, Math.max(0, (t - maintenant()) / allure));
  };
  const conserver = async (salon) => {
    const dossier = salon.dossier();
    if (surDossier) surDossier(dossier);
    if (dossiers) { const scelle = await sceller(dossier, secret); fs.mkdirSync(dossiers, { recursive: true }); fs.writeFileSync(path.join(dossiers, `${salon.code}-${dossier.numero}.json`), scelle); }
  };
  const neuf = () => {
    let code;
    do code = codeNeuf(alea); while (salons.has(code));
    const s = { minuterie: null, garde: 0 };
    s.salon = new Salon(code, { alea, maintenant: maintenant(), envoyer: (prise, m) => prise.envoyer(JSON.stringify(m)), couper: (prise, c, raison) => prise.fermer(c, raison) });
    salons.set(code, s);
    return s;
  };

  const serveur = http.createServer((req, res) => { res.writeHead(200, { 'content-type': 'text/plain; charset=utf-8' }); res.end('Relais des parties en ligne\n'); });
  serveur.on('upgrade', (req, socket, tete) => {
    const chemin = new URL(req.url, 'http://x').pathname, demande = /^\/salon\/([^/]+)$/.exec(chemin);
    if (chemin !== '/nouveau' && !demande) { socket.end('HTTP/1.1 404 Not Found\r\n\r\n'); return; }
    const prise = accepter(req, socket, tete, { tailleMax: 16384 });
    if (!prise) return;
    const s = demande ? salons.get(lireCode(demande[1])) : neuf();
    if (!s) { prise.envoyer(JSON.stringify({ m: 'erreur', quoi: 'introuvable' })); prise.fermer(4007, 'introuvable'); return; }
    prise.surMessage = (texte) => { if (texte === 'ping') { prise.envoyer('pong'); return; } s.salon.recevoir(prise, texte, maintenant()); suivre(s); };
    prise.surFermeture = () => { s.salon.fermer(prise, maintenant()); suivre(s); };
    s.salon.connecter(prise, maintenant());
    suivre(s);
    if (tete.length) prise.lire();
  });
  return new Promise((ok) => serveur.listen(port, () => ok({
    port: serveur.address().port, salons,
    fermer: () => { for (const s of salons.values()) { clearTimeout(s.minuterie); for (const prise of s.salon.liens.keys()) prise.socket.destroy(); } salons.clear(); serveur.closeAllConnections(); serveur.close(); },
  })));
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const lire = (nom, sinon) => { const i = process.argv.indexOf(`--${nom}`); return i > 0 ? process.argv[i + 1] : sinon; };
  const { port } = await ouvrirLeRelais({ port: Number(lire('port', 8787)), dossiers: lire('dossiers', '') });
  console.log(`Relais ouvert : ws://localhost:${port}`);
}
