// Deux téléphones, un salon : une partie entre amis de bout en bout, dans de vraies pages (Playwright + Chromium), par le relais
// local. On ouvre un salon, l'ami arrive par le lien, on joue, l'un recharge sa page et revient, l'un abandonne, on se retrouve.
// Léger : vue classique, petite carte, écrans d'un pixel par point.
//
// Lancement : node jeu/test/en-ligne.test.mjs   (nécessite playwright ; SHOT_DIR=… garde des photos)
//             PAGE=https://… : la même partie sur la page mise en ligne (serveur/page) et son relais, au lieu de ceux d'ici.

import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright';
import { ouvrirLeRelais } from '../serveur/local.mjs';
import { RELAIS } from '../js/en-ligne-config.js';

const JEU = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), PHOTOS = process.env.SHOT_DIR || null, LANGUE = process.env.LANGUE || 'fr';
const GENRES = { html: 'text/html; charset=utf-8', js: 'text/javascript', css: 'text/css', json: 'application/json', webp: 'image/webp', png: 'image/png', woff2: 'font/woff2' };
let echecs = 0;
const check = (quoi, ok, detail = '') => { console.log(`[${ok ? '  ok  ' : ' FAIL '}] ${quoi}${detail ? ` — ${detail}` : ''}`); if (!ok) echecs++; };

const serveur = http.createServer((q, r) => {
  const f = path.join(JEU, decodeURIComponent(q.url.split('?')[0]).replace(/\/$/, '/index.html'));
  if (!f.startsWith(JEU) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.statusCode = 404; r.end(); return; }
  r.setHeader('content-type', GENRES[f.split('.').pop()] || 'application/octet-stream');
  fs.createReadStream(f).pipe(r);
});
await new Promise((ok) => serveur.listen(0, ok));
const DEHORS = process.env.PAGE || '', relais = DEHORS ? null : await ouvrirLeRelais();
const page = (plus = '') => (DEHORS ? `${DEHORS}/${plus.replace('&', '?')}` : `http://localhost:${serveur.address().port}/index.html?relais=ws://localhost:${relais.port}${plus}`);

const navigateur = await chromium.launch({ args: ['--enable-unsafe-swiftshader', '--disable-dev-shm-usage'], ...(DEHORS && process.env.HTTPS_PROXY ? { proxy: { server: process.env.HTTPS_PROXY } } : {}) });
const erreurs = [];
const telephone = async (nom, civ) => {
  const contexte = await navigateur.newContext({ viewport: { width: 375, height: 667 }, deviceScaleFactor: PHOTOS ? 2 : 1, isMobile: true, hasTouch: true, locale: { fr: 'fr-FR', en: 'en-US', es: 'es-ES' }[LANGUE], serviceWorkers: 'block' });
  const p = await contexte.newPage();
  p.on('pageerror', (e) => erreurs.push(`${nom} : ${e.message.slice(0, 300)}`));
  await p.addInitScript(([c]) => { try { localStorage.setItem('aem.reglages', JSON.stringify({ civ: c, civAdverse: 'orque', mode: 'express' })); localStorage.setItem('aem.guide', 'vu'); } catch { /* tant pis */ } }, [civ]);
  p.nom = nom;
  return p;
};
const photo = async (p, quoi) => { if (PHOTOS) await p.screenshot({ path: path.join(PHOTOS, `${quoi}.png`) }); };
const toucher = (p, quoi) => p.locator(`[data-act="${quoi}"]`).first().click();
const attendre = (p, f, limite = 60000, arg = null) => p.waitForFunction(f, arg, { timeout: limite, polling: 200 }).then(() => true, () => false);

const ana = await telephone('Ana', 'atlante'), bo = await telephone('Bo', 'orque');
if (!RELAIS && !DEHORS) {
  let prises = 0; ana.on('websocket', () => { prises++; });
  await ana.goto(page().split('?')[0], { waitUntil: 'domcontentloaded' });
  await ana.waitForSelector('#btn-play:visible'); await ana.waitForTimeout(2000);
  check('sans adresse de relais, l’accueil n’en montre rien, et rien ne se connecte', !(await ana.isVisible('#btn-ami')) && prises === 0);
}
console.log('--- Le salon ---');
await ana.goto(page(), { waitUntil: 'domcontentloaded' });
await ana.waitForSelector('#btn-ami:not(.hidden)');
await ana.waitForTimeout(1500);
await photo(ana, '1-accueil');
await ana.click('#btn-ami');
await photo(ana, '2-jouer-avec-un-ami');
await toucher(ana, 'ligneCreer');
check('sans nom, le jeu le demande d’abord', await ana.locator('.prog-annonce').count() === 1);
await ana.fill('.ligne-nom', 'Ana'); await toucher(ana, 'ligneCreer');
await ana.waitForSelector('.ligne-code-montre');
const code = await ana.textContent('.ligne-code-montre');
await photo(ana, '3-salon-seul');
check('un salon s’ouvre, avec son code', /^[A-Z2-9]{5}$/.test(code), code);

await bo.goto(page(`&salon=${code}`), { waitUntil: 'domcontentloaded' });
await bo.waitForSelector('.ligne-code');
await photo(bo, '4-par-le-lien');
check('le lien ouvre le jeu sur le code de l’ami, et ne reste pas dans l’adresse', await bo.inputValue('.ligne-code') === code && !bo.url().includes('salon='));
await bo.fill('.ligne-nom', 'Bo<b>'); await toucher(bo, 'ligneRejoindre');
await bo.waitForSelector('[data-act="lignePret"]');
await ana.waitForFunction(() => document.querySelectorAll('.ligne-place:not(.vide)').length === 2);
await ana.click('[data-act="ligneDeplier"][data-arg="carte"]');
await ana.click('[data-arg="format:escarmouche"]');
await photo(ana, '5-salon-hote');
await bo.click('[data-act="ligneDeplier"][data-arg="peuple"]');
await photo(bo, '6-salon-invite');
await toucher(bo, 'lignePret');
await ana.waitForSelector('[data-act="ligneCommencer"]:not([disabled])');

console.log('--- La partie ---');
await toucher(ana, 'ligneCommencer');
const joue = () => window.__jeu?.enLigne?.partie && window.__jeu.world.time > 4;
check('la partie s’ouvre chez les deux, et le temps y passe', (await Promise.all([ana, bo].map((p) => attendre(p, joue, 120000)))).every(Boolean));
await photo(ana, '7-partie-ana'); await photo(bo, '8-partie-bo');
// Un ordre donné par le jeu lui-même : un villageois part, chez les deux.
const donne = await bo.evaluate(() => {
  const j = window.__jeu, u = j.world.units.find((x) => x.playerIndex === j.world.humanIndex && x.type === 'villager'), y0 = u.y;
  j.setSelection([u]); j.donner({ type: 'aller', unites: [u.id], cible: null, x: Math.round(u.x), y: Math.round(u.y + 90) });
  return { id: u.id, y0, avant: u.y === y0 };
});
const parti = ({ id, y0 }) => window.__jeu.world.units.find((u) => u.id === id).y > y0 + 40;
check('un ordre de Bo s’exécute chez Ana aussi', (await Promise.all([ana, bo].map((p) => attendre(p, parti, 60000, donne)))).every(Boolean));
await ana.evaluate(() => window.__jeu.togglePause());
await photo(ana, '9-menu');
const t0 = await ana.evaluate(() => window.__jeu.world.time);
check('le menu n’arrête pas la partie, et ne propose pas la vitesse', await attendre(ana, (t) => window.__jeu.world.time > t + 1, 30000, t0) && await ana.locator('#modal [data-speed]').count() === 0);
await ana.evaluate(() => window.__jeu.togglePause());

console.log('--- Le retour ---');
await bo.reload({ waitUntil: 'domcontentloaded' });
const vuAttendre = await attendre(ana, () => /Bo/.test(document.querySelector('#ligne-etat')?.textContent || ''), 30000);
await photo(ana, '10-en-attente');
check('Bo recharge sa page : Ana l’attend, et le jeu le dit', vuAttendre);
check('… Bo retrouve la partie tout seul', await attendre(bo, joue, 90000));
check('… et elle reprend', await attendre(ana, () => !document.querySelector('#ligne-etat'), 60000));
const memes = async () => {
  const [a, b] = await Promise.all([ana, bo].map((p) => p.evaluate(() => window.__jeu.enLigne.empreintes)));
  const m = new Map(a), communes = b.filter(([t]) => m.has(t));
  return { n: communes.length, egales: communes.every(([t, e]) => m.get(t) === e) };
};
await attendre(bo, (n) => window.__jeu.enLigne.empreintes.length > n, 30000, await bo.evaluate(() => window.__jeu.enLigne.empreintes.length + 1));
const e = await memes();
check('les deux téléphones ont le même monde', e.n >= 2 && e.egales, `${e.n} empreintes`);
check('la partie en ligne n’a rien enregistré sur l’appareil', await ana.evaluate(async () => (await import('./js/save.js')).loadSave() === null));

console.log('--- La fin ---');
await bo.evaluate(() => window.__jeu.togglePause());
await bo.click('#modal [data-act="resign"]');
await photo(bo, '11-abandonner');
check('abandonner demande un second toucher', await bo.evaluate(() => !window.__jeu.world.gameOver));
await bo.click('#modal [data-act="resign"]');
check('Bo abandonne : Ana a gagné', await attendre(ana, () => window.__jeu.world.gameOver?.victory === true, 30000) && await attendre(bo, () => window.__jeu.world.gameOver?.victory === false, 30000));
await ana.waitForSelector('#modal [data-act="again"]'); await ana.waitForTimeout(600);
await photo(ana, '12-victoire'); await photo(bo, '13-defaite');
await bo.click('#modal [data-act="again"]'); await ana.click('#modal [data-act="again"]');
await ana.waitForSelector('[data-act="ligneCommencer"]:not([disabled])', { timeout: 20000 }).catch(() => {});
check('la revanche : tous deux au salon, et Bo déjà prêt', await ana.locator('[data-act="ligneCommencer"]:not([disabled])').count() === 1);
await photo(ana, '14-revanche');
await toucher(bo, 'ligneQuitter');
check('Bo s’en va : Ana le voit', await attendre(ana, () => document.querySelectorAll('.ligne-place:not(.vide)').length === 1, 20000));
check('aucune erreur dans les pages', erreurs.length === 0, erreurs.slice(0, 3).join(' | '));

await navigateur.close(); serveur.close(); relais?.fermer();
console.log(echecs ? `\n${echecs} test(s) en échec` : '\nTout est bon');
process.exit(echecs ? 1 : 0);
