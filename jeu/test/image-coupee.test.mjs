// Le téléphone vide les toiles du jeu en pleine partie (Playwright + Chromium) : la partie doit revenir d'elle-même, intacte.
// Chromium ne peut pas perdre ses images comme Safari : on refait ce que Safari en laisse — toutes les toiles 2D
// vides, les contextes WebGL perdus — et l'on regarde le sol. Le vrai processus est coupé dans l'essai de l'iPhone simulé.
//
// Lancement : node jeu/test/image-coupee.test.mjs   (nécessite playwright)

import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium, devices } from 'playwright';

const JEU = process.env.JEU_DIR || path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), PORT = +(process.env.PORT || 8171), PHOTOS = process.env.SHOT_DIR || null;
const GENRES = { html: 'text/html; charset=utf-8', js: 'text/javascript', css: 'text/css', json: 'application/json', webp: 'image/webp', png: 'image/png', woff2: 'font/woff2', mp4: 'audio/mp4' };
let echecs = 0;
const check = (quoi, ok, detail = '') => { console.log(`[${ok ? '  ok  ' : ' FAIL '}] ${quoi}${detail ? ` — ${detail}` : ''}`); if (!ok) echecs++; };
const serveur = await new Promise((ok) => { const s = http.createServer((q, r) => {
  const f = path.join(JEU, decodeURIComponent(q.url.split('?')[0]).replace(/\/$/, '/index.html'));
  if (!f.startsWith(JEU) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.statusCode = 404; r.end(); return; }
  r.setHeader('content-type', GENRES[f.split('.').pop()] || 'application/octet-stream'); fs.createReadStream(f).pipe(r);
}).listen(PORT, () => ok(s)); });
const navigateur = await chromium.launch({ args: ['--enable-unsafe-swiftshader'] });

const ouvrir = async () => {
  const contexte = await navigateur.newContext({ ...devices['iPhone 13'], locale: 'fr-FR', defaultBrowserType: undefined, serviceWorkers: 'block' });
  const page = await contexte.newPage(); page.erreurs = []; page.chargements = 0;
  page.on('pageerror', (e) => page.erreurs.push(e.message.slice(0, 200)));
  page.on('load', () => page.chargements++);
  await page.addInitScript(() => {
    const toiles = [], creer = Document.prototype.createElement;
    Document.prototype.createElement = function (nom, ...a) { const e = creer.call(this, nom, ...a); if (String(nom).toLowerCase() === 'canvas') toiles.push(new WeakRef(e)); return e; };
    // Ce que Safari laisse quand son processus graphique meurt.
    window.__couper = (seulement3d = false) => {
      for (const c of [...toiles.map((r) => r.deref()), ...document.querySelectorAll('canvas')]) {
        if (!c || !c.width) continue;
        const gl = c.getContext('webgl2') || c.getContext('webgl');
        if (gl) { gl.getExtension('WEBGL_lose_context')?.loseContext(); continue; }
        const g = seulement3d ? null : c.getContext('2d');
        if (g) { g.save(); g.resetTransform(); g.globalCompositeOperation = 'copy'; g.fillStyle = 'rgba(0,0,0,0)'; g.fillRect(0, 0, c.width, c.height); g.restore(); }
      }
    };
    // La page entière tuée : elle se recharge sans qu'aucun adieu ne s'exécute.
    let morte = false;
    for (const [cible, nom] of [[window, 'pagehide'], [document, 'visibilitychange']]) cible.addEventListener(nom, (e) => { if (morte) e.stopImmediatePropagation(); }, true);
    window.__tuer = () => { morte = true; Storage.prototype.setItem = () => {}; location.reload(); };
    // Le sol se voit-il ? La part de points clairs sur la mini-carte et au sol de l'écran.
    window.__sol = () => {
      const part = (c) => { const k = document.createElement('canvas'); k.width = k.height = 40; const g = k.getContext('2d', { willReadFrequently: true }); g.drawImage(c, 0, c.height * 0.35, c.width, c.height * 0.3, 0, 0, 40, 40); const d = g.getImageData(0, 0, 40, 40).data; let n = 0; for (let i = 0; i < d.length; i += 4) if (d[i + 3] > 200 && d[i] + d[i + 1] + d[i + 2] > 120) n++; return n / 1600; };
      const j = window.__jeu; j.vueDessinee = ''; j.renderer.render(0); j.renderer.drawMinimap(); return part(j.renderer.canvas);
    };
  });
  await page.goto(`http://127.0.0.1:${PORT}/index.html`, { waitUntil: 'domcontentloaded' });
  await page.waitForFunction(() => document.querySelector('#civ-options [data-civ]'));
  return page;
};
const jouer = async (page) => { await page.evaluate(() => document.querySelector('#btn-play').click()); await page.waitForFunction(() => window.__jeu?.world, null, { timeout: 40000 }); await page.waitForTimeout(2500); };
const photo = async (page, nom) => { if (PHOTOS) await page.screenshot({ path: path.join(PHOTOS, `coupee-${nom}.png`) }); };
const revenue = (page) => page.waitForFunction(() => window.__jeu?.world && window.__jeu.paused && !document.querySelector('#attente-partie'), null, { timeout: 40000 }).then(() => true, () => false);

try {
  {
    const page = await ouvrir(); await jouer(page);
    const avant = await page.evaluate(() => { const j = window.__jeu, c = j.world.units.find((u) => u.playerIndex === j.world.humanIndex); j.camera.centerOn(c.x + 60, c.y + 40); return { sol: window.__sol(), t: j.world.time, x: j.camera.x, y: j.camera.y, unites: j.world.units.length, n: performance.timeOrigin }; });
    const pendant = await page.evaluate(() => { window.__couper(); return window.__sol(); });
    check('la coupure simulée abîme bien l’image', avant.sol > 0.8 && pendant < avant.sol - 0.3, `sol visible ${avant.sol.toFixed(2)} → ${pendant.toFixed(2)}`);
    await page.waitForFunction((n) => performance.timeOrigin !== n, avant.n, { timeout: 15000 }).catch(() => {});
    const la = await revenue(page); await page.waitForTimeout(1500);
    const apres = la ? await page.evaluate(() => { const j = window.__jeu; return { t: j.world.time, x: j.camera.x, y: j.camera.y, unites: j.world.units.length, mot: document.querySelector('.mot-de-pause')?.textContent || '', sol: window.__sol() }; }) : null;
    await photo(page, 'reprise');
    check('la partie se rouvre d’elle-même, en pause', la && page.chargements === 2, `${page.chargements} chargement(s)`);
    check('… intacte : même heure de jeu, mêmes unités', !!apres && apres.unites === avant.unites && apres.t >= avant.t && apres.t - avant.t < 3, JSON.stringify([avant.t, apres?.t, avant.unites, apres?.unites]));
    check('… au même endroit', !!apres && Math.hypot(apres.x - avant.x, apres.y - avant.y) < 40, JSON.stringify([avant.x, avant.y, apres?.x, apres?.y].map(Math.round)));
    check('… avec son sol', !!apres && apres.sol > 0.8, `${apres?.sol.toFixed(2)}`);
    check('… sans rien par-dessus (sur la page hébergée : la demande de téléchargement)', !await page.evaluate(() => !!document.querySelector('#telechargement')));
    check('… et le joueur sait pourquoi', /intacte/.test(apres?.mot || ''), apres?.mot);
    await page.evaluate(() => { window.__jeu.togglePause(); window.__couper(); }); await page.waitForTimeout(2500);
    const mot = await page.evaluate(() => [...document.querySelectorAll('.toast')].map((t) => t.textContent).join(' | '));
    check('une deuxième coupure aussitôt après : pas de rechargement en boucle, le joueur décide', page.chargements === 2 && /touchez ici/.test(mot), mot);
    await photo(page, 'deuxieme');
    await page.evaluate(() => [...document.querySelectorAll('.toast.touchable')].pop().click());
    await page.waitForFunction(() => !!window.__jeu?.paused, null, { timeout: 40000 }).catch(() => {});
    check('… et son geste la répare', page.chargements === 3 && await revenue(page) && await page.evaluate(() => window.__sol()) > 0.8);
    check('aucune erreur', !page.erreurs.length, page.erreurs.join(' | '));
    await page.context().close();
  }
  {
    const page = await ouvrir(); await jouer(page);
    await page.evaluate(() => window.__couper(true)); await page.waitForTimeout(5000);
    check('la carte 3D seule perdue : rien ne bouge', page.chargements === 1 && await page.evaluate(() => !window.__jeu.paused));
    await page.evaluate(() => window.__jeu.basculerVue(true)); await page.waitForFunction(() => window.__jeu.camera.tour, null, { timeout: 60000 }).catch(() => {}); await page.waitForTimeout(1500);
    const n = await page.evaluate(() => { const n = performance.timeOrigin; window.__couper(); return n; });
    await page.waitForFunction((n) => performance.timeOrigin !== n && window.__jeu?.camera.tour, n, { timeout: 90000 }).catch(() => {}); await page.waitForTimeout(3000);
    check('coupée pendant la vue à 360° : on y revient', page.chargements === 2 && await page.evaluate(() => !!window.__jeu?.camera.tour && window.__jeu.paused));
    await page.evaluate(() => window.__jeu.togglePause()); await page.waitForTimeout(1500); await photo(page, '360');
    check('aucune erreur', !page.erreurs.length, page.erreurs.join(' | '));
    await page.context().close();
  }
  {
    const page = await ouvrir(); await jouer(page);
    await page.evaluate(() => window.__jeu.basculerVue(true)); await page.waitForFunction(() => window.__jeu.camera.tour, null, { timeout: 60000 }).catch(() => {});
    const avant = await page.evaluate(() => { const j = window.__jeu; j.saveNow(); j.marquer(); return { t: j.world.time, n: j.world.units.length }; });
    await page.evaluate(() => window.__tuer()); await page.waitForFunction(() => window.__jeu?.camera.tour && window.__jeu.paused, null, { timeout: 60000 }).catch(() => {});
    const apres = await page.evaluate(() => { const j = window.__jeu; return j && { t: j.world.time, n: j.world.units.length, tour: !!j.camera.tour, pause: j.paused, mot: document.querySelector('.mot-de-pause')?.textContent }; });
    check('la page entière tuée : la partie se rouvre seule, dans la même vue', page.chargements === 2 && !!apres && apres.pause && apres.tour && apres.n === avant.n && Math.abs(apres.t - avant.t) < 0.1 && /coupé le jeu/.test(apres.mot || ''), JSON.stringify([avant, apres]));
    await photo(page, 'tuee');
    const m = await page.evaluate(() => { const m = performance.timeOrigin; window.__jeu.saveNow(); window.__jeu.marquer(); window.__tuer(); return m; });
    await page.waitForFunction((m) => performance.timeOrigin !== m && document.querySelector('#btn-resume'), m, { timeout: 60000 }).catch(() => {}); await page.waitForTimeout(6000);
    check('… tuée encore aussitôt après : pas de boucle, l’accueil propose de reprendre', page.chargements === 3 && await page.evaluate(() => !window.__jeu && !!document.querySelector('#btn-resume')));
    check('aucune erreur', !page.erreurs.length, page.erreurs.join(' | '));
    await page.context().close();
  }
  {
    const page = await ouvrir(); await page.waitForTimeout(1000);
    const n = await page.evaluate(() => { const n = performance.timeOrigin; window.__couper(); return n; });
    await page.waitForFunction((n) => performance.timeOrigin !== n && document.querySelector('#civ-options [data-civ]'), n, { timeout: 60000 }).catch(() => {}); await page.waitForTimeout(3000);
    check('à l’accueil : la page se refait, sans lancer de partie', page.chargements === 2 && await page.evaluate(() => !window.__jeu));
    await page.context().close();
  }
} catch (e) { check('l’essai va au bout', false, e.message.slice(0, 300)); }
await navigateur.close(); serveur.close();
console.log(echecs ? `\n${echecs} échec(s)` : '\nTout va bien.');
process.exit(echecs ? 1 : 0);
