// troupes.mjs dossier port sortie [images] [secondes entre deux images] : une scène de vie filmée dans le jeu —
// tous les métiers du villageois à gauche, une mêlée de miliciens à droite (écran d'iPhone). LARGE=1 : vue de plus loin.
import { createRequire } from 'node:module'; import { spawn } from 'node:child_process'; import fs from 'node:fs';
const { chromium } = createRequire('/opt/node22/lib/node_modules/')('playwright');
const [dir, port, out, nb = '1', pas = '0.1'] = process.argv.slice(2);
const srv = spawn('python3', ['-m', 'http.server', port, '-d', dir], { stdio: 'ignore' }); await new Promise((r) => setTimeout(r, 700));
const b = await chromium.launch({ args: ['--enable-unsafe-swiftshader'] });
try {
  const p = await b.newPage({ viewport: { width: 390, height: 560 }, deviceScaleFactor: 3, serviceWorkers: 'block' }); const err = [];
  p.on('pageerror', (e) => err.push(e.message)); p.on('response', (r) => { if (r.status() >= 400) err.push(r.status() + ' ' + r.url()); });
  await p.addInitScript(() => { let s = 7; Math.random = () => { s = (s * 16807) % 2147483647; return s / 2147483647; }; });
  // Le film se tourne à l'horloge du jeu, image par image : la capture peut être lente, le mouvement reste juste.
  await p.addInitScript(() => { const raf = window.requestAnimationFrame.bind(window), now = performance.now.bind(performance); window.__t = null; performance.now = () => window.__t ?? now(); window.requestAnimationFrame = (f) => raf(() => f(performance.now())); });
  await p.route('**/js/main.js', async (r) => { const t = fs.readFileSync(dir + '/js/main.js', 'utf8').replaceAll('Math.floor(Math.random() * 1e9)', '(34)'); await r.fulfill({ body: t, contentType: 'text/javascript' }); });
  await p.goto(`http://127.0.0.1:${port}/index.html`);
  const clic = (t) => p.evaluate((t) => { const x = [...document.querySelectorAll('button')].filter((x) => new RegExp('^\\s*' + t).test(x.textContent)).pop(); x.click(); }, t);
  await p.waitForSelector('#btn-play'); await p.waitForTimeout(600); await clic('Small'); await p.click('#btn-play'); await p.waitForFunction(() => window.__jeu);
  const prets = await p.evaluate(async () => {
    const mod = await import('./js/sprites.js'); const t0 = performance.now(); while (performance.now() - t0 < 60000) { const a = mod.spriteDe('militia'), c = mod.spriteDe('villager'); if (a?.def.cuit3d && c?.def.cuit3d) return Math.round(performance.now() - t0); await new Promise((r) => setTimeout(r, 100)); } return null;
  });
  await p.evaluate((large) => {
    const g = window.__jeu, w = g.world, m = w.map, T = 32; g.paused = true; w.updateFog = () => { w.fog.visible.fill(1); w.fog.explored.fill(1); w.fog.dirty = true; }; w.updateFog(); g.ui.toast = () => {}; let q = null; const W = 12, H = 15;
    for (let y = 3; y < m.h - H - 2; y++) for (let x = 2; x < m.w - W - 1; x++) { let n = 0; for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const k = (y + j) * m.w + x + i; if (m.terrain[k] === 4) n += 9; else if (m.resources.get(k)) n++; } if (!q || n < q.n) q = { n, x, y }; }
    for (let j = -1; j < H; j++) for (let i = -1; i <= W; i++) m.resources.delete((q.y + j) * m.w + q.x + i);
    const X = (i) => (q.x + i + .5) * T, Y = (j) => (q.y + j + .5) * T, V = (i, j, c = 0) => w.spawnUnit(c, 'villager', X(i), Y(j)), S = (i, j, c) => w.spawnUnit(c, 'militia', X(i), Y(j)); const R = (i, j, t, n = 900) => m.addResource(q.x + i, q.y + j, t, w.rng, { amount: n });
    for (const [i, j] of [[0, 1], [1, 0], [2, 0], [0, 2], [3, 0]]) R(i, j, 'wood'); for (const [i, j] of [[5, 0], [6, 0]]) R(i, j, 'gold'); for (const [i, j] of [[9, 0], [10, 0], [10, 1]]) R(i, j, 'food');
    const L = [[V(1.4, 1.6), 1, 0], [V(3, 1.4), 2, 0], [V(5, 1.4), 5, 0], [V(6.6, 1.4), 6, 0], [V(9, 1.5), 9, 0]]; for (const [v, i, j] of L) v.gatherAt(q.x + i, q.y + j);
    const c = w.spawnBuilding(0, 'house', q.x + 1, q.y + 4, true); if (c) { c.complete = false; c.buildProgress = c.def.buildTime * .3; c.hp = c.maxHp * .3; c.addBuildProgress = () => {}; for (const v of [V(3.6, 5), V(1.6, 6.8)]) v.buildAt(c); }
    const va = V(9.6, 3.6); va.carry = { type: 'wood', amount: 10 }; va.moveTo(X(1), Y(8)); V(6, 4.6); V(10.5, 5.2).moveTo(X(5), Y(3));
    const A = [S(3, 10, 0), S(5, 10.4, 0), S(7, 10, 0), S(9, 10.5, 0)], B = [S(3.3, 12.2, 1), S(5.2, 12.6, 1), S(7.2, 12.2, 1), S(9, 12.6, 1)]; A.forEach((s, i) => { s.attackEntity(B[i]); B[i].attackEntity(s); }); B[1].hp = 9; A[3].hp = 14; window.__q = { A, B };
    g.camera.zoom *= large ? .8 : 1; g.camera.centerOn((q.x + W / 2) * T, (q.y + 6.6) * T);
  }, !!process.env.LARGE);
  await p.evaluate(() => { window.__jeu.paused = false; }); await p.waitForTimeout(1500); fs.mkdirSync(out, { recursive: true });
  for (let i = 0; i < +nb; i++) {
    if (+nb > 1) await p.evaluate(async (pas) => { window.__t ??= performance.now(); for (let k = 0; k < 2; k++) { window.__t += pas * 500; await new Promise((r) => requestAnimationFrame(r)); await new Promise((r) => requestAnimationFrame(r)); } }, +pas);
    const u = await p.evaluate(() => window.__jeu.renderer.canvas.toDataURL('image/png')); fs.writeFileSync(`${out}/t${String(i).padStart(3, '0')}.png`, Buffer.from(u.split(',')[1], 'base64'));
  }
  console.log('prêts en', prets, 'ms'); if (err.length) console.log('messages :', [...new Set(err)].slice(0, 6).join(' | ').slice(0, 900));
} finally { await b.close(); srv.kill(); }
