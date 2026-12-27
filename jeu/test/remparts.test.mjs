// Les remparts dans un vrai navigateur (Playwright + Chromium), au doigt : tracer un mur, y mettre un portail,
// le voir s'ouvrir, y faire une brèche, passer à 360° et revenir, recharger la partie sauvegardée.
// (Leur volume dans la vue à 360° : vue360.test.mjs. Leurs règles : murs.test.js.)
//
// Lancement : node jeu/test/remparts.test.mjs   (nécessite playwright)

import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium, devices } from 'playwright';

const JEU = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const PORT = +(process.env.PORT || 8139), PHOTOS = process.env.SHOT_DIR || null;
const GENRES = { html: 'text/html; charset=utf-8', js: 'text/javascript', css: 'text/css', json: 'application/json', webp: 'image/webp', png: 'image/png', woff2: 'font/woff2' };
let echecs = 0;
const check = (quoi, ok, detail = '') => { console.log(`[${ok ? '  ok  ' : ' FAIL '}] ${quoi}${detail ? ` — ${detail}` : ''}`); if (!ok) echecs++; };
const serveur = http.createServer((q, r) => {
  const f = path.join(JEU, decodeURIComponent(q.url.split('?')[0]).replace(/\/$/, '/index.html'));
  if (!f.startsWith(JEU) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.statusCode = 404; r.end(); return; }
  r.setHeader('content-type', GENRES[f.split('.').pop()] || 'application/octet-stream');
  fs.createReadStream(f).pipe(r);
}).listen(PORT);
const navigateur = await chromium.launch({ args: ['--enable-unsafe-swiftshader', '--use-angle=swiftshader'] });
const erreurs = [];
try {
  const contexte = await navigateur.newContext({ ...devices['iPhone 13'], locale: 'fr-FR', defaultBrowserType: undefined });
  const page = await contexte.newPage();
  page.on('pageerror', (e) => erreurs.push(`pageerror : ${e.message}`));
  page.on('console', (m) => { if (m.type() === 'error' || /THREE|INVALID_/.test(m.text())) erreurs.push(m.text().slice(0, 300)); });
  const photo = (nom) => (PHOTOS ? page.screenshot({ path: `${PHOTOS}/remparts-${nom}.png` }) : null);
  await page.goto(`http://127.0.0.1:${PORT}/index.html`);
  await page.waitForSelector('#btn-play');
  await page.evaluate(() => document.querySelector('#btn-play').click());
  await page.waitForFunction(() => window.__jeu?.world, null, { timeout: 30000 });
  await page.waitForTimeout(1200);

  console.log('\n--- Tracer ---');
  // Un pré plat, l'ordinateur au repos, l'Âge Féodal et de quoi bâtir.
  const pre = await page.evaluate(() => {
    const g = window.__jeu, w = g.world, m = w.map, p = w.players[0], h = w.buildings.find((b) => b.playerIndex === 0 && b.type === 'towncenter');
    w.ais.length = 0; p.age = 1; p.resources = { food: 900, wood: 900, gold: 900 };
    w.fog.explored.fill(1); w.fog.visible.fill(1); w.fog.dirty = true; w.fog.update = () => {};
    let mieux = null;
    for (let y = 3; y < m.h - 11; y++) for (let x = 3; x < m.w - 11; x++) {
      let libre = true; for (let j = 0; j < 9 && libre; j++) for (let i = 0; i < 8; i++) if (m.isBlocked(x + i, y + j) || m.terrain[(y + j) * m.w + x + i] === 4) { libre = false; break; }
      const d = Math.hypot(x + 4 - h.x / 32, y + 4 - h.y / 32); if (libre && (!mieux || d < mieux.d)) mieux = { x, y, d };
    }
    g.camera.zoom = 1; g.camera.x = (mieux.x + 4) * 32; g.camera.y = (mieux.y + 4) * 32; g.setSelection([]); g.openBuildMenu();
    return mieux;
  });
  await page.waitForTimeout(500);
  const carte = page.locator('.build-card[data-type="mur"]').first();
  await carte.scrollIntoViewIfNeeded(); await carte.tap(); await page.waitForTimeout(300);
  check('la carte « Mur » du menu ouvre le tracé', await page.isVisible('#barre-rempart') && await page.evaluate(() => !!window.__jeu.buildMode?.trace));
  const cdp = await contexte.newCDPSession(page);
  const ecran = (cases) => page.evaluate(([p, cases]) => cases.map(([x, y]) => { const e = window.__jeu.camera.worldToScreen((p.x + x + 0.5) * 32, (p.y + y + 0.5) * 32); return [e.x, e.y]; }), [pre, cases]);
  const doigt = (type, p) => cdp.send('Input.dispatchTouchEvent', { type, touchPoints: p ? [{ x: p[0], y: p[1], id: 1 }] : [] });
  const pts = await ecran([[1, 6], [1, 4], [1, 2], [4, 2], [6, 2]]);
  await doigt('touchStart', pts[0]);
  for (let i = 1; i < pts.length; i++) for (let k = 1; k <= 8; k++) { await doigt('touchMove', [0, 1].map((c) => pts[i - 1][c] + (pts[i][c] - pts[i - 1][c]) * k / 8)); await page.waitForTimeout(10); }
  await doigt('touchEnd'); await page.waitForTimeout(250);
  const plan = () => page.evaluate((p) => { const t = window.__jeu.buildMode?.trace; return { cases: t.plan.cases.map((k) => `${k.tx - p.x},${k.ty - p.y},${k.etat}`), cout: t.plan.cout }; }, pre);
  let trace = await plan();
  check('le doigt trace la ligne, coude compris, case à case', ['1,6', '1,5', '1,4', '1,3', '2,2', '3,2', '4,2', '5,2', '6,2'].every((c) => trace.cases.includes(`${c},mur`)), trace.cases.join(' '));
  await page.touchscreen.tap(...(await ecran([[4, 2]]))[0]); await page.waitForTimeout(350); trace = await plan();
  check('un toucher sur la ligne y met un portail, et le prix suit', trace.cases.includes('4,2,portail') && trace.cout.gold === 10 && trace.cout.wood === 40 + 6 * (trace.cases.length - 1), JSON.stringify(trace.cout));
  await photo('trace');
  const bois = await page.evaluate(() => window.__jeu.world.players[0].resources.wood);
  await page.tap('#barre-rempart [data-r="batir"]'); await page.waitForTimeout(400);
  const apres = await page.evaluate(() => { const w = window.__jeu.world; return { bois: w.players[0].resources.wood, n: w.buildings.filter((b) => b.def.rempart).length, macons: w.units.filter((u) => u.playerIndex === 0 && u.target?.def?.rempart).length }; });
  check('« Bâtir » paie la ligne et envoie des villageois', apres.n === trace.cases.length && Math.abs(bois - apres.bois - trace.cout.wood) < 20 && apres.macons > 0, JSON.stringify(apres));
  const secondes = await page.evaluate(() => { const w = window.__jeu.world, fini = () => w.buildings.every((b) => !b.def.rempart || b.complete); let i = 0; for (; i < 6000 && !fini(); i++) w.update(0.05); return fini() ? i / 20 : null; });
  check('ils bâtissent tous les morceaux à la suite', secondes !== null, `${secondes} s de jeu`);

  console.log('\n--- Le portail ---');
  // On ferme le carré, puis un des nôtres et un ennemi se présentent.
  const porte = await page.evaluate((p) => {
    const g = window.__jeu, w = g.world, cases = []; for (let i = 1; i <= 6; i++) cases.push({ tx: p.x + 6, ty: p.y + i }, { tx: p.x + i, ty: p.y + 7 }); cases.push({ tx: p.x + 1, ty: p.y + 7 }, { tx: p.x + 6, ty: p.y + 7 });
    for (const u of w.units) if (u.x > (p.x) * 32 && u.x < (p.x + 8) * 32 && u.y > (p.y) * 32 && u.y < (p.y + 9) * 32) { u.x = (p.x + 3.5) * 32; u.y = (p.y - 2) * 32; u.stop?.(); }
    const { poses } = w.remparts.poser(0, cases, []); for (const b of poses) { w.remparts.fonder(b); b.complete = true; b.hp = b.maxHp; }
    const b = w.buildings.find((k) => k.type === 'portail'); window.__porte = b;
    window.__mien = w.spawnUnit(0, 'militia', b.x, b.y + 90); window.__lui = null;
    return { ouvert: b.ouverture, axe: b.axe };
  }, pre);
  await page.waitForTimeout(400); await photo('portail-ferme');
  const avance = (n, quoi) => page.evaluate(([n, quoi]) => { const w = window.__jeu.world, f = new Function('return ' + quoi); for (let i = 0; i < n * 20; i++) { if (f()) return i / 20; w.update(0.05); } return null; }, [n, quoi]);
  await page.evaluate(() => window.__mien.moveTo(window.__porte.x, window.__porte.y - 130));
  const dessous = await avance(20, 'Math.abs(__mien.y - __porte.y) < 12'); await page.waitForTimeout(500); await photo('portail-ouvert');
  const sorti = await avance(20, '__mien.y < __porte.y - 60');
  check('le portail s’ouvre devant un des nôtres, qui sort', dessous !== null && sorti !== null, `${dessous} s, puis ${sorti} s`);
  const barre = await page.evaluate(() => { const w = window.__jeu.world, b = window.__porte, tx = b.tx, ty = b.ty; return { nous: !w.remparts.carteDe(0).isBlocked(tx, ty), eux: w.remparts.carteDe(1).isBlocked(tx, ty) }; });
  check('… et reste fermé à l’ennemi', barre.nous && barre.eux, JSON.stringify(barre));

  console.log('\n--- La brèche ---');
  const breche = await page.evaluate((p) => {
    const w = window.__jeu.world; w.killEntity(window.__mien, null, true);
    window.__proie = w.spawnUnit(0, 'villager', (p.x + 3.5) * 32, (p.y + 5) * 32); window.__proie.hp = window.__proie.maxHp = 1e6;
    window.__beliers = [0, 1].map((i) => w.spawnUnit(1, 'ram', (p.x + 3 + i) * 32, (p.y + 8.7) * 32)); window.__n = w.remparts.nombre;
    window.__hommes = [0, 1, 2].map((i) => { const u = w.spawnUnit(1, 'militia', (p.x + 2 + i) * 32, (p.y + 9) * 32); u.attackEntity(window.__proie); return u; });
    window.__beliers.forEach((u) => u.attackEntity(w.remparts.en(p.x + 3, p.y + 7)));
    return window.__n;
  }, pre);
  const tombe = await avance(150, '__jeu.world.remparts.nombre < __n'), passe = await avance(60, '__hommes.some((u) => !u.dead && Math.hypot(u.x - __proie.x, u.y - __proie.y) < 40)');
  await page.waitForTimeout(500); await photo('breche');
  check('béliers et soldats ouvrent une brèche et passent', tombe !== null && passe !== null, `${breche} morceaux, premier tombé en ${tombe} s, dedans ${passe} s après`);

  console.log('\n--- 360°, et retour ---');
  await page.evaluate(() => { const w = window.__jeu.world; for (const u of [...window.__hommes, ...window.__beliers]) if (!u.dead) w.killEntity(u, null, true); window.__jeu.setSelection([]); });
  const restants = await page.evaluate(() => window.__jeu.world.remparts.nombre);
  await page.tap('#btn-360'); await page.waitForFunction(() => window.__jeu.camera.tour, null, { timeout: 60000 });
  const volume = await page.waitForFunction(() => { const r = window.__jeu.vue.remparts; return [...r.series].some(([k, s]) => k.includes('/0/bras') && (s.pres.m.count || s.loin?.m.count)); }, null, { timeout: 60000 }).then(() => true, () => false);
  await photo('360'); check('à 360°, le même rempart est là en volume', volume);
  await page.tap('#btn-360'); await page.waitForFunction(() => !window.__jeu.camera.tour, null, { timeout: 20000 }); await page.waitForTimeout(500);
  check('de retour dans la vue classique, le rempart est entier, sauf sa brèche', (await page.evaluate(() => window.__jeu.world.remparts.nombre)) === restants, `${restants} morceaux`);

  console.log('\n--- Recharger ---');
  const releve = () => page.evaluate(() => window.__jeu.world.buildings.filter((b) => b.def.rempart && !b.dead).map((b) => [b.type, b.tx, b.ty, Math.round(b.hp), b.axe, b.verrouille].join()).sort());
  const avant = await page.evaluate(() => { window.__porte.verrouille = true; return window.__jeu.saveNow(); }).then(releve);
  await page.reload(); await page.waitForSelector('#resume-box button'); await page.waitForTimeout(500);
  await page.evaluate(() => document.querySelector('#resume-box button').click());
  await page.waitForFunction(() => window.__jeu?.world, null, { timeout: 30000 }); await page.waitForTimeout(800);
  const reprise = await releve();
  check('la partie rechargée rend le rempart, sa brèche et son verrou', reprise.length === avant.length && reprise.length > 10 && reprise.every((k, i) => k === avant[i]), `${avant.length} → ${reprise.length} morceaux`);
  await photo('recharge');
  check('aucune erreur dans la console', erreurs.length === 0, erreurs.slice(0, 3).join(' | '));
} catch (e) {
  echecs++; console.log(` FAIL  ${e.stack}`);
} finally {
  await navigateur.close(); serveur.close();
}
console.log(echecs ? `\n❌ ${echecs} échec(s)` : '\n✅ Les remparts se bâtissent au doigt');
process.exit(echecs ? 1 : 0);
