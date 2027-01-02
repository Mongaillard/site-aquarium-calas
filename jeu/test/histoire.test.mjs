// Une mission d'histoire dans le vrai jeu (js/recit.js, js/scenes-ecran.js) — Playwright + Chromium.
// De l'accueil à la fin : l'affiche d'un peuple, sa première mission, la petite scène qui l'ouvre, la partie,
// la scène de l'étape suivante (et la même en vue à 360°), la victoire, la dernière scène, les étoiles.
//
// Lancement : node jeu/test/histoire.test.mjs   (nécessite playwright)

import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium, devices } from 'playwright';

const JEU = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), PORT = +(process.env.PORT || 8147);
const GENRES = { html: 'text/html; charset=utf-8', js: 'text/javascript', css: 'text/css', json: 'application/json', webp: 'image/webp', png: 'image/png', woff2: 'font/woff2', svg: 'image/svg+xml' };
let echecs = 0;
const check = (quoi, ok, detail = '') => { console.log(`[${ok ? '  ok  ' : ' FAIL '}] ${quoi}${!ok && detail ? ` — ${detail}` : ''}`); if (!ok) echecs++; };

const serveur = http.createServer((q, r) => {
  const f = path.join(JEU, decodeURIComponent(q.url.split('?')[0]).replace(/\/$/, '/index.html'));
  if (!f.startsWith(JEU) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.statusCode = 404; r.end(); return; }
  r.setHeader('content-type', GENRES[f.split('.').pop()] || 'application/octet-stream');
  fs.createReadStream(f).pipe(r);
}).listen(PORT);
const navigateur = await chromium.launch({ args: ['--enable-unsafe-swiftshader', '--use-angle=swiftshader', '--ignore-gpu-blocklist'] });

try {
  const contexte = await navigateur.newContext({ ...devices['iPhone 13'], defaultBrowserType: undefined, deviceScaleFactor: 1, locale: 'fr-FR', serviceWorkers: 'block' }), page = await contexte.newPage();
  const erreurs = []; page.on('pageerror', (e) => erreurs.push(e.message));
  const attendre = (f, arg = null, timeout = 45000) => page.waitForFunction(f, arg, { timeout });
  const etat = () => page.evaluate(() => {
    const g = window.__jeu, r = g.recit, b = document.querySelector('.scene-bulle');
    return { phase: r.phase, temps: g.world.time, troupes: g.world.units.length, x: Math.round(g.camera.x), y: Math.round(g.camera.y), zoom: +g.camera.zoom.toFixed(3), scene: !!document.querySelector('#scene:not(.finie)'), lumiere: (document.querySelector('#scene-lumiere') || {}).className || '',
      nom: b && !b.classList.contains('hidden') ? b.querySelector('.scene-nom').textContent : '', texte: b ? b.querySelector('.scene-texte').textContent : '', portrait: b ? (b.querySelector('img').getAttribute('src') || '') : '', rang: r.scene ? r.scene.rang : -1 };
  });

  // --- De l'accueil à la mission ---
  await page.goto(`http://127.0.0.1:${PORT}/index.html`); await page.waitForSelector('#btn-play');
  await page.evaluate(async () => { const X = await import(new URL('./js/progression-ecrans.js', location.href)); X.ouvrirProgression('defis'); });
  await page.waitForSelector('.histoire');
  check('la page des histoires : huit affiches, toutes à l’image', await page.evaluate(async () => { const im = [...document.querySelectorAll('.histoire img')]; im.forEach((i) => { i.loading = 'eager'; }); await Promise.all(im.map((i) => i.decode().catch(() => {}))); return im.length === 8 && im.every((i) => i.naturalWidth > 100); }));
  check('… et rien ne dépasse de l’écran', await page.evaluate(() => [...document.querySelectorAll('.histoire, .histoire-texte')].every((n) => { const b = n.getBoundingClientRect(); return b.left >= 0 && b.right <= innerWidth + 1; })));
  await page.click('.histoire[data-arg="atlante"]');
  await page.click('.mission-bouton[data-arg="atlPhare"]');
  await page.click('[data-act="jouerScenario"]');

  // --- La scène qui ouvre la mission ---
  await attendre(() => window.__jeu && window.__jeu.recit && window.__jeu.recit.enCours);
  check('la mission s’ouvre sur un carton : l’histoire, puis son titre', await page.evaluate(() => { const t = document.querySelector('.scene-titre'); return !!t && /La mer sans phare/.test(t.textContent) && /Le phare éteint/.test(t.textContent); }));
  const depart = await page.evaluate(() => window.__jeu.world.time);
  await attendre(() => window.__jeu.recit.phase === 'joue' && window.__jeu.recit.scene.replique);
  let e = await etat();
  check('les personnages parlent : un nom, un visage, une phrase, la lumière de la nuit', !!e.nom && e.portrait.includes('assets/portrait') && e.texte.length > 10 && /nuit/.test(e.lumiere), JSON.stringify(e));
  check('le monde attend : pas une seconde de partie, et l’interface s’efface', e.temps === depart && await page.evaluate(() => getComputedStyle(document.getElementById('hud')).visibility === 'hidden' || getComputedStyle(document.getElementById('hud')).opacity === '0' || getComputedStyle(document.getElementById('hud')).display === 'none'));
  const r0 = e.rang;
  await page.touchscreen.tap(190, 400); await page.waitForTimeout(150); await page.touchscreen.tap(190, 400); await page.waitForTimeout(250);
  e = await etat();
  check('le doigt fait avancer la conversation, et ne commande rien', e.rang > r0 && await page.evaluate(() => !window.__jeu.selection || window.__jeu.selection.size === 0 || window.__jeu.selection.length === 0), `${r0} → ${e.rang}`);
  await page.click('.scene-passer');
  await attendre(() => !window.__jeu.recit.enCours);
  await page.waitForTimeout(700);
  e = await etat();
  check('« Passer » : le rideau tombe, la partie commence, plus rien ne reste de la scène', !e.scene && !e.lumiere && e.temps > depart && await page.evaluate(() => !document.getElementById('scene') && !document.body.classList.contains('en-scene')), JSON.stringify(e));
  check('la consigne de l’étape est à l’écran', await page.evaluate(() => { const o = document.getElementById('objectif'); return !o.classList.contains('hidden') && /Conduis Théron jusqu’au phare/.test(o.textContent); }));

  // --- L'étape suivante ---
  const avant = await etat();
  await page.evaluate(() => { const w = window.__jeu.world, h = w.scenario.leHeros(), l = w.scenario.lieux.phare; h.x = l.x; h.y = l.y; for (const u of w.units) if (u.playerIndex !== w.humanIndex && !u.isAnimal) { u.hp = 0; u.dead = true; } });
  await attendre(() => window.__jeu.recit.enCours && window.__jeu.recit.phase === 'joue');
  const foyer = await page.evaluate(() => { const f = window.__jeu.recit.scene.foyer; return !!f && !f.allume; });
  check('Théron au phare : la scène se joue au pied du foyer éteint', foyer);
  await page.click('.scene-passer');
  await attendre(() => !window.__jeu.recit.enCours);
  await page.waitForTimeout(200);
  e = await etat();
  check('… puis la vue revient où elle était, et la consigne change', Math.abs(e.x - avant.x) < 3 && Math.abs(e.y - avant.y) < 3 && e.zoom === avant.zoom && await page.evaluate(() => /quatre vagues/.test(document.getElementById('objectif').textContent)), JSON.stringify([avant, e]));

  // --- La même, en vue à 360° ---
  await page.evaluate(() => { window.__jeu.basculerVue(true); });
  await attendre(() => window.__jeu.camera.tour, null, 60000);
  const tourne = await page.evaluate(() => { const t = window.__jeu.camera.tour; t.aller(0.8); return new Promise((ok) => setTimeout(() => ok(+t.versAz.toFixed(2)), 900)); });
  await page.evaluate(() => window.__jeu.recit.jouer(1));
  await attendre(() => window.__jeu.recit.phase === 'joue' && window.__jeu.recit.scene.replique, null, 60000);
  e = await etat();
  check('en vue à 360° aussi : la scène se joue de face', !!e.nom && await page.evaluate(() => Math.abs(window.__jeu.camera.tour.versAz) < 0.01));
  await page.click('.scene-passer');
  await attendre(() => !window.__jeu.recit.enCours);
  check('… et la vue se retourne comme on l’avait laissée', await page.evaluate((a) => Math.abs(window.__jeu.camera.tour.versAz - a) < 0.02, tourne));
  await page.evaluate(() => window.__jeu.basculerVue(false));

  // --- La victoire ---
  await page.evaluate(() => { const w = window.__jeu.world, s = w.scenario; s.vague = s.vagues.length; for (const u of s.troupes()) { u.hp = 0; u.dead = true; } });
  await attendre(() => window.__jeu.recit.enCours && window.__jeu.recit.momentCourant === 'fin' && window.__jeu.recit.phase === 'joue');
  check('la victoire est déjà comptée quand la dernière scène commence', await page.evaluate(() => JSON.stringify(localStorage).includes('atlPhare')));
  // (Celle-ci, on la laisse aller au bout, sans la toucher — en accéléré.)
  const dites = await page.evaluate(async () => { const r = window.__jeu.recit, s = r.scene, vu = new Set(); while (!s.finie) { s.avancer(0.08); if (s.replique) vu.add(s.rang); await new Promise((ok) => setTimeout(ok, 0)); } return [vu.size, s.script.plans.filter((p) => p.dit).length]; });
  check('elle se joue toute seule jusqu’à la dernière réplique', dites[0] === dites[1] && dites[0] > 2, dites.join('/'));
  await page.waitForSelector('.campagne-suite', { timeout: 20000 });
  check('puis l’écran de fin : les étoiles, et la mission suivante', await page.evaluate(() => /Mission accomplie/.test(document.body.textContent) && /Ceux du marais/.test(document.querySelector('.campagne-suite').textContent)));
  check('aucune erreur de toute la mission', erreurs.length === 0, erreurs.slice(0, 2).join(' | '));
} catch (e) { check('l’essai va jusqu’au bout', false, e.message.split('\n').slice(0, 2).join(' ')); }

await navigateur.close(); serveur.close();
console.log(echecs ? `\n${echecs} essai(s) en échec` : '\nTout est bon.');
process.exit(echecs ? 1 : 0);
