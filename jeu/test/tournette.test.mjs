// Le personnage qu'on fait tourner du doigt, sur la fiche d'une troupe (js/tournette.js) — Playwright + Chromium.
// Les photos sont ici de simples aplats, un gris par angle : la couleur montrée dit de quel côté il regarde.
//
// Lancement : node jeu/test/tournette.test.mjs   (nécessite playwright)

import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium, devices } from 'playwright';

const JEU = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), PORT = +(process.env.PORT || 8141), N = 24;
const GENRES = { html: 'text/html; charset=utf-8', js: 'text/javascript', css: 'text/css', json: 'application/json', webp: 'image/webp', png: 'image/png', woff2: 'font/woff2' };
let echecs = 0;
const check = (quoi, ok, detail = '') => { console.log(`[${ok ? '  ok  ' : ' FAIL '}] ${quoi}${detail ? ` — ${detail}` : ''}`); if (!ok) echecs++; };

const serveur = http.createServer((q, r) => {
  const f = path.join(JEU, decodeURIComponent(q.url.split('?')[0]).replace(/\/$/, '/index.html'));
  if (!f.startsWith(JEU) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.statusCode = 404; r.end(); return; }
  r.setHeader('content-type', GENRES[f.split('.').pop()] || 'application/octet-stream');
  fs.createReadStream(f).pipe(r);
}).listen(PORT);
const navigateur = await chromium.launch();

/** L'accueil, la fiche du guerrier des Boréens ouverte. `photos` : ce que rend le réseau (`null` : il est coupé). */
async function fiche(photos, options = {}) {
  const contexte = await navigateur.newContext({ ...devices['iPhone 13'], defaultBrowserType: undefined, deviceScaleFactor: 1, locale: 'fr-FR', serviceWorkers: 'block', ...options }), page = await contexte.newPage();
  page.erreurs = []; page.on('pageerror', (e) => page.erreurs.push(e.message));
  await page.route('**/assets/tours/*.json', (route) => (photos ? route.fulfill({ contentType: 'application/json', body: JSON.stringify(photos) }) : route.abort()));
  await page.goto(`http://127.0.0.1:${PORT}/index.html`); await page.waitForSelector('#btn-play');
  await page.evaluate(async () => { const X = await import(new URL('./js/progression-ecrans.js', location.href)); X.reglerPeuple('boreen'); X.ouvrirProgression('fiche', 'militia'); });
  return page;
}
/** La photo montrée (son numéro), et l'état de la scène. */
const voir = (page) => page.evaluate((n) => {
  const s = document.querySelector('.tournette'), t = s && s.querySelector('canvas'); if (!t) return null;
  const gris = t.getContext('2d').getImageData(t.width >> 1, t.height >> 1, 1, 1).data[0];
  return { photo: s.classList.contains('prete') ? Math.round((gris - 10) / 10) % n : -1, attente: getComputedStyle(s.querySelector('.tournette-attente')).display !== 'none', haut: Math.round(s.getBoundingClientRect().height) };
}, N);
const calme = async (page) => { let avant = -2, pareil = 0; for (let i = 0; i < 60; i++) { await page.waitForTimeout(120); const v = (await voir(page)).photo; pareil = v >= 0 && v === avant ? pareil + 1 : 0; if (pareil === 5) return v; avant = v; } return avant; };
const glisser = async (page, de, a, { bouts = 12, attendre = 0, y = 0 } = {}) => {
  const b = await page.locator('.tournette').boundingBox(), x = (u) => b.x + b.width * u, h = b.y + b.height / 2;
  await page.mouse.move(x(de), h); await page.mouse.down(); for (let i = 1; i <= bouts; i++) await page.mouse.move(x(de + (a - de) * (i / bouts)), h + (y * i) / bouts);
  if (attendre) await page.waitForTimeout(attendre); await page.mouse.up();
};
const ecart = (a, b) => { const d = Math.abs(a - b) % N; return Math.min(d, N - d); };

try {
  const atelier = await (await navigateur.newContext()).newPage();
  const images = await atelier.evaluate((n) => Array.from({ length: n }, (_, k) => { const t = document.createElement('canvas'); t.width = 40; t.height = 50; const c = t.getContext('2d'), g = 10 + k * 10; c.fillStyle = `rgb(${g},${g},${g})`; c.fillRect(0, 0, 40, 50); return t.toDataURL('image/webp', 1).split(',')[1]; }), N);
  const photos = { largeur: 40, hauteur: 50, images };
  const [page, coupee, sobre] = await Promise.all([fiche(photos), fiche(null), fiche(photos, { reducedMotion: 'reduce' })]);

  const repos = await calme(page), depart = await voir(page);
  check('la fiche montre la troupe en grand, et le portrait lui laisse la place', depart.photo >= 0 && !depart.attente && depart.haut > 250, JSON.stringify(depart));
  await glisser(page, 0.3, 0.55, { attendre: 160 }); const droite = await calme(page);
  check('un doigt vers la droite la fait tourner d’un bon quart de tour', ecart(droite, repos) >= 4 && ecart(droite, repos) <= 7, `${repos} → ${droite} sur ${N}`);
  await glisser(page, 0.55, 0.3, { attendre: 160 }); const retour = await calme(page);
  check('… et le même geste à l’envers la ramène', ecart(retour, repos) <= 1, `${droite} → ${retour}`);
  await glisser(page, 0.3, 0.55, { bouts: 5 }); const elan = await calme(page);
  check('lâchée en pleine course, elle continue un peu sur son élan, puis s’arrête', elan !== retour && (await calme(page)) === elan, `${retour} → ${elan}`);
  await page.locator('.tournette').press('ArrowRight'); const touche = await calme(page);
  check('les flèches du clavier la tournent d’un cran', ecart(touche, elan) === 1, `${elan} → ${touche}`);
  check('de haut en bas, le doigt fait défiler la fiche', await page.evaluate(() => getComputedStyle(document.querySelector('.tournette')).touchAction) === 'pan-y');
  if (process.env.SHOT_DIR) await page.screenshot({ path: path.join(process.env.SHOT_DIR, 'tournette.png') });

  await coupee.waitForTimeout(600); const sans = await voir(coupee);
  check('sans réseau, le portrait reste et rien ne casse', sans.photo === -1 && sans.attente && !coupee.erreurs.length, JSON.stringify([sans, coupee.erreurs]));
  const pose = await calme(sobre); check('« réduire les animations » : elle se présente sans tourner', pose === repos, `${pose}, ${repos}`);

  const suite = await page.evaluate(async () => {
    const X = await import(new URL('./js/progression-ecrans.js', location.href)); X.reglerPeuple('atlante'); X.ouvrirProgression('fiche', 'militia');
    return { scene: !!document.querySelector('.tournette'), portrait: !!document.querySelector('.prog-fiche-tete img') };
  });
  check('une troupe sans photos garde sa fiche d’avant', !suite.scene && suite.portrait, JSON.stringify(suite));
  check('aucune erreur dans la page', !page.erreurs.length && !sobre.erreurs.length, page.erreurs.join(' ; '));
} catch (e) { check('le test va jusqu’au bout', false, e.message.slice(0, 400)); } finally { await navigateur.close(); serveur.close(); }
console.log(echecs ? `\n${echecs} échec(s).` : '\nTout est bon.');
process.exit(echecs ? 1 : 0);
