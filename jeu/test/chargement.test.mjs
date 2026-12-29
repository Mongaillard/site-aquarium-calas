// Ce qu'on voit à l'ouverture d'une partie quand les fichiers arrivent mal (Playwright + Chromium) : refusés au
// démarrage, lents, ou jamais là. Une image refusée une fois n'était plus jamais redemandée, et la partie s'ouvrait
// sans attendre : des tentes à pictogramme et des pions ronds à la place des bâtiments et des personnages.
//
// Lancement : node jeu/test/chargement.test.mjs   (nécessite playwright)

import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium, devices } from 'playwright';

const JEU = process.env.JEU_DIR || path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const PORT = +(process.env.PORT || 8149), PHOTOS = process.env.SHOT_DIR || null;
const GENRES = { html: 'text/html; charset=utf-8', js: 'text/javascript', css: 'text/css', json: 'application/json', webp: 'image/webp', png: 'image/png', woff2: 'font/woff2' };
let echecs = 0;
const check = (quoi, ok, detail = '') => { console.log(`[${ok ? '  ok  ' : ' FAIL '}] ${quoi}${detail ? ` — ${detail}` : ''}`); if (!ok) echecs++; };

// Un serveur par situation : `humeur(chemin, ms depuis la première image demandée)` rend un code à servir à la place, ou un retard en ms.
const servir = (port, humeur) => new Promise((ok) => {
  let debut = 0;
  const s = http.createServer(async (q, r) => {
    const chemin = decodeURIComponent(q.url.split('?')[0]).replace(/\/$/, '/index.html'), f = path.join(JEU, chemin);
    if (/\/assets\//.test(chemin) && !/polices/.test(chemin)) {
      debut ||= Date.now();
      const { code, retard } = humeur(chemin, Date.now() - debut) || {};
      if (retard) await new Promise((fin) => setTimeout(fin, retard));
      if (code) { r.statusCode = code; r.end(); return; }
    }
    if (!f.startsWith(JEU) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.statusCode = 404; r.end(); return; }
    r.setHeader('content-type', GENRES[f.split('.').pop()] || 'application/octet-stream');
    fs.createReadStream(f).pipe(r);
  }).listen(port, () => ok(s));
});

const navigateur = await chromium.launch({ args: ['--enable-unsafe-swiftshader'] });
const partie = async (rang, nom, humeur, { civ = 'atlante', adverse = 'orque', avant = 600, limite = 30000, ensuite = null } = {}) => {
  const serveur = await servir(PORT + rang, humeur);
  const contexte = await navigateur.newContext({ ...devices['iPhone 13'], locale: 'fr-FR', defaultBrowserType: undefined, serviceWorkers: 'block' });
  const page = await contexte.newPage(), erreurs = [];
  page.on('pageerror', (e) => erreurs.push(e.message.slice(0, 200)));
  await page.addInitScript(([civ, civAdverse]) => { try { localStorage.setItem('aem.reglages', JSON.stringify({ civ, civAdverse })); } catch { /* tant pis */ } }, [civ, adverse]);
  await page.goto(`http://127.0.0.1:${PORT + rang}/index.html`, { waitUntil: 'domcontentloaded' });
  await page.waitForSelector('#btn-play'); await page.waitForFunction(() => document.querySelector('#civ-options [data-civ]')); await page.waitForTimeout(avant);
  const t0 = Date.now();
  await page.evaluate(() => document.querySelector('#btn-play').click());
  await page.waitForTimeout(250);
  const voile = await page.evaluate(() => { const v = document.querySelector('#attente-partie'); return v ? { texte: v.textContent.trim(), jeu: !!window.__jeu } : null; });
  await page.waitForFunction(() => window.__jeu?.world, null, { timeout: limite });
  const secondes = (Date.now() - t0) / 1000;
  const vues = () => page.evaluate(async () => {
    const S = await import('./js/sprites.js'), w = window.__jeu.world, manque = [];
    for (const [i, p] of w.players.entries()) for (const type of ['towncenter', 'house', 'barracks', 'villager']) {
      const e = S.spriteDe(type, p.civ);
      if (!e?.pret || (type !== 'villager' && S.ficheCiv(type, p.civ) && e.def.src !== S.ficheCiv(type, p.civ).src)) manque.push(`${type} ${p.civ} (${i})`);
    }
    for (const c of ['grass', 'grassDark', 'dirt', 'sand', 'water']) if (!S.textureSol(c, 1)) manque.push(`sol ${c}`);
    for (const c of ['tree', 'gold', 'bush']) if (S.spriteDe(c) && !S.spriteDe(c).pret) manque.push(c);
    return manque;
  });
  const manque = await vues();
  if (ensuite) await ensuite(page, vues);
  await page.waitForTimeout(700);
  const cartes = await page.evaluate(() => [...document.querySelectorAll('.bb-carte')].map((c) => { const i = c.querySelector('img'); return i ? i.naturalWidth > 0 : false; }));
  if (PHOTOS) await page.screenshot({ path: `${PHOTOS}/chargement-${nom}.png` });
  const restant = await page.evaluate(() => !!document.querySelector('#attente-partie'));
  await contexte.close(); serveur.closeAllConnections?.(); serveur.close();
  return { voile, secondes, manque, cartes, erreurs, restant };
};
const dire = (r) => `ouverte en ${r.secondes.toFixed(1)} s ; il manque : ${r.manque.slice(0, 6).join(', ') || 'rien'}${r.erreurs.length ? ` ; ${r.erreurs[0]}` : ''}`;

try {
  await Promise.all([
    partie(0, 'normal', () => null, { avant: 2500 }).then((r) => {
      check('tout arrive : la partie s’ouvre avec ses images', !r.manque.length && !r.erreurs.length && !r.restant, dire(r));
      check('les cartes à bâtir montrent les bâtiments', r.cartes.length > 3 && r.cartes.every(Boolean), r.cartes.join(' '));
    }),
    partie(1, 'refuse', (_, ms) => (ms < 2500 ? { code: 503 } : null), { civ: 'mage' }).then((r) => {
      check('images refusées pendant 2,5 s : le jeu les redemande, et s’ouvre avec elles', !r.manque.length && !r.erreurs.length, dire(r));
      check('… et les cartes à bâtir aussi', r.cartes.length > 3 && r.cartes.every(Boolean), r.cartes.join(' '));
    }),
    partie(2, 'lent', () => ({ retard: 400 })).then((r) => {
      check('réseau lent : on patiente devant une jauge, pas devant des dessins de secours', !!r.voile && !r.voile.jeu && /\S/.test(r.voile.texte), JSON.stringify(r.voile));
      check('… et la partie s’ouvre avec ses images', !r.manque.length && !r.restant, dire(r));
    }),
  ]);
  // Une partie suivante ne compte pas sur ce que la première avait : des troupes sont sorties de la mémoire.
  await partie(4, 'rejouer', () => null, {
    avant: 2500,
    ensuite: async (page, vues) => {
      const t0 = Date.now();
      await page.evaluate(async () => {
        const S = await import('./js/sprites.js'), g = window.__jeu;
        S.entretenirMemoire(1e6, [], 0);   // (plafond nul : tout ce qui peut sortir sort)
        window.__jeu = null; g.restart();
      });
      await page.waitForFunction(() => window.__jeu?.world, null, { timeout: 25000 }); await page.waitForTimeout(300);
      const s = (Date.now() - t0) / 1000, reste = await vues();
      check('rejouer, des troupes sorties de la mémoire : la partie suivante s’ouvre sans attendre pour rien', s < 6 && !reste.length, `${s.toFixed(1)} s ; il manque : ${reste.join(', ') || 'rien'}`);
    },
  });
  // La vue à 360° : ses modèles refusés un moment, elle montrait pour toute la partie les images plates de la vue classique,
  // la même façade sous tous les angles. (Vu le 29/12/2026 sur l'iPhone d'un ami du joueur.)
  const ouvrir360 = (page) => page.evaluate(() => { window.__jeu.basculerVue(true); });
  const volumes = (page) => page.evaluate(() => {
    const g = window.__jeu, v = g.vue; if (!v || !g.camera.tour) return null;
    const noms = [...v.objets.values()].map((o) => o.nom), attendus = g.world.buildings.filter((b) => b.playerIndex === 0 && !b.dead).map((b) => v.modeleDe(b).nom);
    return { attendus, plats: attendus.filter((n) => !noms.includes(n)), arbres: [...v.bois.values()].filter((f) => f.a).length };
  });
  const enVolume = async (page, s) => { let r = null; for (let i = 0; i < s * 4; i++) { r = await volumes(page); if (r && !r.plats.length && r.arbres) break; await page.waitForTimeout(250); } return r; };
  const bon = (r) => !!r && r.attendus.length > 0 && !r.plats.length && r.arbres > 0;
  let ferme = false;
  await Promise.all([
    partie(5, 'vue360-refusee', (chemin) => (ferme && /vue360\/.*\.(bin|webp)$/.test(chemin) ? { code: 503 } : null), {
      avant: 2500,
      ensuite: async (page) => {
        ferme = true; await ouvrir360(page); await page.waitForTimeout(8000);
        const pendant = await volumes(page), attente = await page.evaluate(() => document.querySelector('#btn-360').classList.contains('attente')), t = await page.evaluate(() => window.__jeu.world.time);
        check('modèles refusés : on reste en vue classique, le bouton dit qu’elle se prépare', pendant === null && attente && t > 1, JSON.stringify({ pendant, attente, t }));
        ferme = false;
        const apres = await enVolume(page, 40);
        check('… et la vue à 360° s’ouvre d’elle-même, bâtiments et arbres en volume, dès qu’ils arrivent', bon(apres), JSON.stringify(apres));
      },
    }),
    partie(6, 'vue360-ancien', () => null, {
      avant: 2500,
      ensuite: async (page) => {
        await page.evaluate(() => { delete window.DecompressionStream; window.createImageBitmap = () => Promise.reject(new TypeError('non pris en charge')); });
        await ouvrir360(page);
        const r = await enVolume(page, 40);
        check('un téléphone plus ancien (ni décompression ni images à la volée) a les mêmes modèles', bon(r), JSON.stringify(r));
      },
    }),
  ]);
  let coupe = true;
  await partie(3, 'perdu', (chemin) => (coupe && /centre-ville|maison|sol-/.test(chemin) ? { code: 503 } : null), {
    ensuite: async (page, vues) => {
      const avant = await vues(); coupe = false;
      await page.evaluate(() => window.dispatchEvent(new Event('online')));   // le réseau revient
      let reste = avant; for (let i = 0; i < 20 && reste.length; i++) { await page.waitForTimeout(250); reste = await vues(); }
      check('des images n’arrivent pas du tout : la partie s’ouvre quand même', avant.length > 0, avant.slice(0, 5).join(', '));
      check('… et elles viennent en pleine partie dès que le réseau revient', !reste.length, reste.slice(0, 5).join(', ') || 'toutes là');
    },
  }).then((r) => {
    check('… sans attendre plus de 20 s', r.secondes < 20 && !r.restant, `${r.secondes.toFixed(1)} s`);
    check('… et les cartes à bâtir retrouvent leurs images', r.cartes.length > 3 && r.cartes.every(Boolean), r.cartes.join(' '));
  });
} catch (e) { check('l’essai va au bout', false, e.message.slice(0, 300)); }
await navigateur.close();
console.log(echecs ? `\n${echecs} échec(s)` : '\nTout va bien.');
process.exit(echecs ? 1 : 0);
