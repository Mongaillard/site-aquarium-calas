// Le personnage qu'on fait tourner du doigt, sur la fiche d'une troupe (js/tournette.js, js/troupe3d.js) — Playwright + Chromium.
// Le modèle est ici une simple boîte, rouge devant, verte à sa gauche, bleue derrière, jaune à sa droite, coiffée de quelques poils :
// la couleur montrée dit de quel côté elle regarde, et l'emballage est celui de l'atelier (modele3d_monte.py).
//
// Lancement : node jeu/test/tournette.test.mjs   (nécessite playwright)

import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import zlib from 'node:zlib';
import { fileURLToPath } from 'node:url';
import { chromium, devices } from 'playwright';

const JEU = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), PORT = +(process.env.PORT || 8141);
const GENRES = { html: 'text/html; charset=utf-8', js: 'text/javascript', css: 'text/css', json: 'application/json', webp: 'image/webp', png: 'image/png', woff2: 'font/woff2' };
let echecs = 0;
const check = (quoi, ok, detail = '') => { console.log(`[${ok ? '  ok  ' : ' FAIL '}] ${quoi}${detail ? ` — ${detail}` : ''}`); if (!ok) echecs++; };

const serveur = http.createServer((q, r) => {
  const f = path.join(JEU, decodeURIComponent(q.url.split('?')[0]).replace(/\/$/, '/index.html'));
  if (!f.startsWith(JEU) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.statusCode = 404; r.end(); return; }
  r.setHeader('content-type', GENRES[f.split('.').pop()] || 'application/octet-stream');
  fs.createReadStream(f).pipe(r);
}).listen(PORT);
const navigateur = await chromium.launch({ args: ['--enable-unsafe-swiftshader', '--use-angle=swiftshader', '--ignore-gpu-blocklist'] });

/** Une boîte d'un mètre quatre-vingts, serrée comme les vrais modèles. */
function boite() {
  const bas = [-0.4, -0.4, 0], cote = 1.8, v = [], ix = [], q = (x) => Math.round((x / cote) * 65535);
  const face = (a, b, c, d, u) => { const n = v.length; for (const p of [a, b, c, d]) v.push([q(p[0] + 0.4), q(p[1] + 0.4), q(p[2]), Math.round(u * 65535), 32768]); ix.push(n, n + 1, n + 2, n, n + 2, n + 3); };
  const g = -0.4, h = 0.4, H = 1.7;
  face([g, g, 0], [h, g, 0], [h, g, H], [g, g, H], 0.125); face([h, g, 0], [h, h, 0], [h, h, H], [h, g, H], 0.375);     // devant (−y), puis à sa gauche (+x)
  face([h, h, 0], [g, h, 0], [g, h, H], [h, h, H], 0.625); face([g, h, 0], [g, g, 0], [g, g, H], [g, h, H], 0.875);
  const paquet = (lignes, octets) => { const m = Math.pow(256, octets), sortie = []; for (let j = 0; j < lignes[0].length; j++) { let avant = 0; const z = lignes.map((l) => { let e = l[j] - avant; avant = l[j]; if (e >= m / 2) e -= m; if (e < -m / 2) e += m; return e >= 0 ? e * 2 : -e * 2 - 1; }); for (let o = 0; o < octets; o++) for (const e of z) sortie.push(Math.floor(e / Math.pow(256, o)) & 255); } return sortie; };
  let haut = 0; const rangs = ix.map((i) => { const r = haut - i; if (!r) haut++; return r; }), poils = Array.from({ length: 40 }, (_, i) => [q(0.1 + (i % 8) * 0.08), q(0.1 + (i >> 3) * 0.12), q(H)]);
  const brut = [...paquet(v, 2), ...rangs.map((r) => r & 255), ...rangs.map((r) => (r >> 8) & 255), ...rangs.map(() => 0), ...paquet(poils, 2)];
  for (let k = 0; k < 9; k++) for (let i = 0; i < 40; i++) brut.push(k % 3 === 2 ? 40 : 0);   // tout droits, vers le haut
  brut.push(...paquet(poils.map(() => [0, 0, 127]), 1), ...paquet(poils.map(() => [90, 60, 40, 120, 90, 70]), 1), ...poils.map(() => 100));
  return { nom: 'essai', bas, cote, sommets: v.length, triangles: ix.length / 3, brins: 40, pas: 20, f: zlib.deflateSync(Buffer.from(brut)).toString('base64') };
}

/** L'accueil, la fiche du guerrier des Boréens ouverte. `modele` : ce que rend le réseau (`null` : il est coupé). */
async function fiche(modele, options = {}) {
  const contexte = await navigateur.newContext({ ...devices['iPhone 13'], defaultBrowserType: undefined, deviceScaleFactor: 1, locale: 'fr-FR', serviceWorkers: 'block', ...options }), page = await contexte.newPage();
  page.erreurs = []; page.on('pageerror', (e) => page.erreurs.push(e.message)); page.on('console', (m) => { if (m.type() === 'error' && /THREE|WebGL/.test(m.text())) page.erreurs.push(m.text().slice(0, 300)); });
  await page.route('**/assets/tours/*', (route) => { const f = route.request().url(); if (!modele) return route.abort(); return f.endsWith('.json') ? route.fulfill({ contentType: 'application/json', body: JSON.stringify(modele.formes) }) : route.fulfill({ contentType: 'image/webp', body: modele[/-(\w+)\.webp/.exec(f)[1]] }); });
  await page.goto(`http://127.0.0.1:${PORT}/index.html`); await page.waitForSelector('#btn-play');
  await page.evaluate(async () => { const X = await import(new URL('./js/progression-ecrans.js', location.href)); X.reglerPeuple('boreen'); X.ouvrirProgression('fiche', 'militia'); });
  return page;
}
const ICI = '.tournette:not(.tournette-grande)', GRANDE = '.tournette-grande';
/** L'angle où elle s'est arrêtée (en degrés ; `null` : on ne voit pas de modèle), et l'état de la scène. */
const voir = (page, ou = ICI) => page.evaluate((o) => {
  const s = document.querySelector(o); if (!s) return null; const a = s.querySelector('.tournette-attente');
  return { angle: s.classList.contains('prete') ? +s.dataset.angle : null, attente: !!a && getComputedStyle(a).display !== 'none', haut: Math.round(s.getBoundingClientRect().height), toile: !!s.querySelector('canvas') };
}, ou);
const calme = async (page, ou = ICI) => { let avant, pareil = 0; for (let i = 0; i < 80; i++) { await page.waitForTimeout(120); const v = (await voir(page, ou))?.angle ?? null; pareil = v !== null && v === avant ? pareil + 1 : 0; if (pareil === 5) return v; avant = v; } return avant ?? null; };
const glisser = async (page, de, a, { bouts = 12, attendre = 0, y = 0, ou = ICI } = {}) => {
  const b = await page.locator(ou).boundingBox(), x = (u) => b.x + b.width * u, h = b.y + b.height / 2;
  await page.mouse.move(x(de), h); await page.mouse.down(); for (let i = 1; i <= bouts; i++) await page.mouse.move(x(de + (a - de) * (i / bouts)), h + (y * i) / bouts);
  if (attendre) await page.waitForTimeout(attendre); await page.mouse.up();
};
/** La couleur montrée au milieu de la scène : « rouge », « vert », « bleu », « jaune », ou rien. */
const teinte = async (page, atelier, ou = ICI, v = 0.5) => {
  const b = await page.locator(ou).boundingBox(), image = (await page.screenshot({ clip: { x: b.x + b.width / 2 - 2, y: b.y + b.height * v - 2, width: 4, height: 4 } })).toString('base64');
  const [r, g, bl] = await atelier.evaluate(async (i) => { const o = new Image(); o.src = `data:image/png;base64,${i}`; await o.decode(); const c = document.createElement('canvas').getContext('2d'); c.drawImage(o, 0, 0); return [...c.getImageData(1, 1, 1, 1).data]; }, image);
  const m = Math.max(r, g, bl), n = Math.min(r, g, bl); if (m - n < 25) return `gris ${r},${g},${bl}`;
  return bl === m ? 'bleu' : g > 0.75 * r && r > 0.75 * g ? 'jaune' : r === m ? 'rouge' : 'vert';
};

try {
  const atelier = await (await navigateur.newContext()).newPage();
  const [couleur, relief, matiere] = (await atelier.evaluate(() => {
    const toile = (peindre) => { const t = document.createElement('canvas'); t.width = t.height = 64; const c = t.getContext('2d'); peindre(c); return t.toDataURL('image/webp', 1).split(',')[1]; }, bandes = (l) => (c) => l.forEach((f, i) => { c.fillStyle = f; c.fillRect(i * 16, 0, 16, 64); });
    return [toile(bandes(['#d01810', '#10b020', '#1830d8', '#d8c010'])), toile(bandes(['rgb(128,0,128)', 'rgb(255,128,128)', 'rgb(128,255,128)', 'rgb(0,128,128)'])), toile(bandes(['#ffb300', '#ffb300', '#ffb300', '#ffb300']))];
  })).map((i) => Buffer.from(i, 'base64'));
  const modele = { formes: boite(), couleur, relief, matiere };
  const [page, coupee, sobre, aveugle] = await Promise.all([fiche(modele), fiche(null), fiche(modele, { reducedMotion: 'reduce' }), (async () => { const p = await fiche(null); await p.evaluate(() => { HTMLCanvasElement.prototype.getContext = () => null; }); return p; })()]);

  const repos = await calme(page), depart = await voir(page);
  check('la fiche montre la troupe en grand, et le portrait lui laisse la place', depart.angle !== null && !depart.attente && depart.haut > 250, JSON.stringify(depart));
  check('… elle se présente de face', (await teinte(page, atelier)) === 'rouge' && Math.abs(repos) < 30, `${await teinte(page, atelier)}, ${repos}°`);
  await glisser(page, 0.3, 0.55, { attendre: 160 }); const droite = await calme(page), cote = await teinte(page, atelier);
  check('un doigt vers la droite la fait tourner d’un bon quart de tour, et l’on voit son autre côté', droite - repos > 70 && droite - repos < 95 && cote === 'jaune', `${repos}° → ${droite}°, ${cote}`);
  await glisser(page, 0.55, 0.3, { attendre: 160 }); const retour = await calme(page);
  check('… et le même geste à l’envers la ramène', Math.abs(retour - repos) <= 2 && (await teinte(page, atelier)) === 'rouge', `${droite}° → ${retour}°`);
  await page.evaluate((o) => {   // (le geste entier d'une traite, sans attendre le dessin : lent ici, sans carte graphique)
    const e = document.querySelector(o), b = e.getBoundingClientRect(), y = b.y + b.height / 2, faire = (type, u) => { for (const t = performance.now(); performance.now() - t < 8;); e.dispatchEvent(new PointerEvent(type, { bubbles: true, pointerId: 5, clientX: b.x + b.width * u, clientY: y })); };
    faire('pointerdown', 0.3); for (let i = 1; i <= 5; i++) faire('pointermove', 0.3 + 0.05 * i); faire('pointerup', 0.55);
  }, ICI); const elan = await calme(page);
  check('lâchée en pleine course, elle continue un peu sur son élan, puis s’arrête', elan - retour > 85 && (await calme(page)) === elan, `${retour}° → ${elan}°`);
  await page.locator(ICI).press('ArrowRight'); const touche = await calme(page);
  check('les flèches du clavier la tournent d’un cran', Math.abs(touche - elan - 15) <= 1, `${elan}° → ${touche}°`);
  check('de haut en bas, le doigt fait défiler la fiche', await page.evaluate((o) => getComputedStyle(document.querySelector(o)).touchAction, ICI) === 'pan-y');
  if (process.env.SHOT_DIR) await page.screenshot({ path: path.join(process.env.SHOT_DIR, 'tournette.png') });

  // Elle passe en grand, d'un toucher.
  await sobre.waitForSelector(`${ICI}.prete`); await sobre.locator(ICI).click(); await sobre.waitForSelector(`${GRANDE}.prete`); const large = await voir(sobre, GRANDE), ecran = sobre.viewportSize();
  check('d’un toucher, elle passe en grand, sur tout l’écran', large.haut === ecran.height && large.toile && !(await voir(sobre)).toile, JSON.stringify(large));
  const avant = await sobre.screenshot(); await glisser(sobre, 0.5, 0.5, { y: 220, attendre: 160, ou: GRANDE }); await calme(sobre, GRANDE); const dessus = await sobre.screenshot();
  check('… un doigt de haut en bas la fait voir d’au-dessus, sans la tourner', !avant.equals(dessus) && Math.abs((await voir(sobre, GRANDE)).angle - large.angle) <= 1);
  await glisser(sobre, 0.5, 0.5, { y: -220, attendre: 160, ou: GRANDE }); await calme(sobre, GRANDE);
  const bord = () => teinte(sobre, atelier, GRANDE, 0.12), loin = await bord();
  await sobre.evaluate((o) => { const s = document.querySelector(o), b = s.getBoundingClientRect(); for (const _ of [1, 2]) for (const type of ['pointerdown', 'pointerup']) s.dispatchEvent(new PointerEvent(type, { bubbles: true, pointerId: 7, clientX: b.x + b.width / 2, clientY: b.y + b.height / 2 })); }, GRANDE); await sobre.waitForTimeout(500); const pres = await bord();
  check('… de deux touchers, on l’approche', loin.startsWith('gris') && pres === 'rouge', `en haut de l’écran : ${loin} → ${pres}`);
  if (process.env.SHOT_DIR) await sobre.screenshot({ path: path.join(process.env.SHOT_DIR, 'tournette-grande.png') });
  await sobre.keyboard.press('Escape'); await sobre.waitForTimeout(500); const revenue = await voir(sobre);
  check('… et la touche Échap (ou la croix) la rend à sa fiche, toujours ouverte', !(await voir(sobre, GRANDE)) && revenue.toile && revenue.angle !== null && (await sobre.locator('.prog-carte').isVisible()), JSON.stringify(revenue));
  await sobre.locator(ICI).click(); await sobre.waitForSelector(`${GRANDE}.prete`); await sobre.locator(`${GRANDE} button`).click(); await sobre.waitForTimeout(300); check('… la croix aussi', !(await voir(sobre, GRANDE)) && (await voir(sobre)).toile);
  check('« réduire les animations » : elle se présente sans tourner', Math.abs(revenue.angle - repos) <= 1, `${revenue.angle}°, ${repos}°`);

  await coupee.waitForTimeout(600); const sans = await voir(coupee);
  check('sans réseau, le portrait reste et rien ne casse', sans.angle === null && sans.attente && !coupee.erreurs.length, JSON.stringify([sans, coupee.erreurs]));
  await aveugle.unroute('**/assets/tours/*'); await aveugle.waitForTimeout(2500); const plate = await voir(aveugle);
  check('sur un téléphone qui ne dessine pas en 3D, le portrait reste et rien ne casse', plate.angle === null && plate.attente && !aveugle.erreurs.filter((e) => !/WebGL/.test(e)).length, JSON.stringify([plate, aveugle.erreurs]));

  const suite = await page.evaluate(async () => {
    const X = await import(new URL('./js/progression-ecrans.js', location.href)), toile = document.querySelector('.tournette canvas'); X.reglerPeuple('atlante'); X.ouvrirProgression('fiche', 'militia');
    const r = { scene: !!document.querySelector('.tournette'), portrait: !!document.querySelector('.prog-fiche-tete img') };
    await new Promise((ok) => setTimeout(ok, 5600)); return { ...r, rendue: toile.getContext('webgl2').isContextLost() };
  });
  check('une troupe sans modèle garde sa fiche d’avant', !suite.scene && suite.portrait, JSON.stringify(suite));
  check('… et celle qu’on a quittée rend sa mémoire', suite.rendue);
  await page.evaluate(async () => { const X = await import(new URL('./js/progression-ecrans.js', location.href)); X.reglerPeuple('boreen'); X.ouvrirProgression('fiche', 'militia'); }); await page.waitForSelector(`${ICI}.prete`, { timeout: 20000 });
  check('… quand on revient, elle est de nouveau là', (await calme(page)) === repos);
  check('aucune erreur dans la page', !page.erreurs.length && !sobre.erreurs.length, [...page.erreurs, ...sobre.erreurs].join(' ; '));
} catch (e) { check('le test va jusqu’au bout', false, e.message.slice(0, 400)); } finally { await navigateur.close(); serveur.close(); }
console.log(echecs ? `\n${echecs} échec(s).` : '\nTout est bon.');
process.exit(echecs ? 1 : 0);
