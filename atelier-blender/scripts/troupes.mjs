// troupes.mjs dossier port sortie [images] [secondes entre deux images] : une scène de vie filmée dans le jeu —
// tous les métiers du villageois, une mêlée de miliciens (écran d'iPhone). LARGE=1 : vue de plus loin.
// MELEE=spearman,archer : ces troupes-là à la place, au repos, en marche et au combat. MELEE=village : toutes, entre des bâtiments.
// MELEE=defile : la cavalerie et l'arbalétrier, à l'aise, pour juger chaque geste ; MELEE=cortege : les cinq troupes des ligues et du temple.
// MELEE=siege : bélier, catapulte et Hydre devant une ville ennemie.
// HEURE=60 : la minute du ciel, pour voir passer les nuages (js/lumiere.js).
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
  const prets = await p.evaluate(async (types) => {
    const mod = await import('./js/sprites.js'); const t0 = performance.now(); while (performance.now() - t0 < 60000) { if (types.every((t) => mod.spriteDe(t)?.def.cuit3d)) return Math.round(performance.now() - t0); await new Promise((r) => setTimeout(r, 100)); } return null;
  }, (process.env.MELEE === 'village' ? 'villager,spearman,archer,champion' : process.env.MELEE === 'defile' ? 'scout,knight,horseArcher,crossbowman' : process.env.MELEE === 'siege' ? 'hydra,ram,catapult,spearman' : process.env.MELEE === 'cortege' ? 'pavoisier,frondeur,sapeur,triton,priest' : process.env.MELEE || 'villager').split(',').concat('militia'));
  await p.evaluate(([large, types]) => {
    const g = window.__jeu, w = g.world, m = w.map, T = 32; g.paused = true; w.updateFog = () => { w.fog.visible.fill(1); w.fog.explored.fill(1); w.fog.dirty = true; }; w.updateFog(); g.ui.toast = () => {}; let q = null; const W = 12, H = 15;
    for (let y = 3; y < m.h - H - 2; y++) for (let x = 2; x < m.w - W - 1; x++) { let n = 0; for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const k = (y + j) * m.w + x + i; if (m.terrain[k] === 4) n += 9; else if (m.resources.get(k)) n++; } if (!q || n < q.n) q = { n, x, y }; }
    for (let j = -1; j < H; j++) for (let i = -1; i <= W; i++) m.resources.delete((q.y + j) * m.w + q.x + i);
    const X = (i) => (q.x + i + .5) * T, Y = (j) => (q.y + j + .5) * T, V = (i, j, c = 0) => w.spawnUnit(c, 'villager', X(i), Y(j)), S = (i, j, c) => w.spawnUnit(c, 'militia', X(i), Y(j)); const R = (i, j, t, n = 900) => m.addResource(q.x + i, q.y + j, t, w.rng, { amount: n });
    if (types && types[0] === 'village') { // MELEE=village : un coin de ville, pour juger la lumière des troupes contre celle des bâtiments
      const Bt = (t, i, j) => w.spawnBuilding(0, t, q.x + i, q.y + j, true), U = (t, i, j, c, i2, j2) => { const u = w.spawnUnit(c, t, X(i), Y(j)); if (i2 !== undefined) u.moveTo(X(i2), Y(j2)); return u; };
      Bt('barracks', 1, 0); Bt('archery', 7, 0); Bt('house', 0, 5); Bt('house', 10, 5); for (const [i, j] of [[4, 0], [5, 0], [5, 1], [11, 8], [0, 9], [0, 10], [1, 10]]) R(i, j, 'wood'); for (const [i, j] of [[10, 10], [11, 10]]) R(i, j, 'gold');
      const T5 = ['villager', 'militia', 'spearman', 'archer', 'champion']; T5.forEach((t, k) => { U(t, 2.6 + k * 1.6, 5, 0); U(t, 2.2 + k * 1.6, 7, 0, 4 + k * 1.6, 7.2); const a = U(t, 2.4 + k * 1.7, 9.6, 0), b = U('militia', 2.9 + k * 1.7, 10.9, 1); if (t !== 'villager') a.attackEntity(b); b.speed = 0; b.hp = b.maxHp = 600; b.attackEntity(a); a.hp = a.maxHp = 600; });
      g.camera.zoom *= large ? .8 : 1; g.camera.centerOn((q.x + W / 2) * T, (q.y + 6) * T); return;
    }
    if (types && types[0] === 'defile') { // MELEE=defile : la cavalerie passe, puis chacun montre son attaque, bien à l'écart des autres
      const U = (t, i, j, c, i2) => { const u = w.spawnUnit(c, t, X(i), Y(j)); if (i2 !== undefined) u.moveTo(X(i2), Y(j)); return u; }, contre = (t, i, j, i2, j2) => { const a = U(t, i, j, 0), b = U('militia', i2, j2, 1); b.speed = 0; for (const u of [a, b]) u.hp = u.maxHp = 900; a.attackEntity(b); };
      U('scout', .2, 1.6, 0, 11.6); U('knight', 11, 3.6, 0, 1); U('horseArcher', .4, 5.6, 0, 11);
      contre('crossbowman', 1.6, 8, 5.2, 8.2); contre('horseArcher', 10.4, 8.2, 7.2, 8.4); contre('knight', 2.2, 11.4, 3.6, 11.6); contre('scout', 9.6, 11.4, 8.1, 11.7);
      g.camera.zoom *= large ? .8 : 1; g.camera.centerOn((q.x + W / 2) * T, (q.y + 6.6) * T); return;
    }
    if (types && types[0] === 'siege') { // MELEE=siege : le bélier cogne, la catapulte tire, l'Hydre mord ; une autre Hydre, en face, attend
      const U = (t, i, j, c, i2, j2) => { const u = w.spawnUnit(c, t, X(i), Y(j)); if (i2 !== undefined) u.moveTo(X(i2), Y(j2)); return u; }, Bt = (t, i, j, c) => { const b = w.spawnBuilding(c, t, q.x + i, q.y + j, true); if (b) b.hp = b.maxHp = 4000; return b; };
      const caserne = Bt('barracks', 1, 0, 1), maison = Bt('house', 8, 1, 1); U('ram', 2.6, 4.2, 0).attackEntity(caserne); U('catapult', 8.8, 7.2, 0).attackEntity(maison);
      const h = U('hydra', 3.4, 8, 0); h.hp = h.maxHp = 3000; const B = [[5.6, 7.4], [5.9, 8.4], [5.2, 9.2]].map(([i, j]) => { const b = U('militia', i, j, 1); b.speed = 0; b.hp = b.maxHp = 900; b.attackEntity(h); return b; }); h.attackEntity(B[1]);
      U('hydra', 10.4, 3.8, 1); U('ram', .4, 11.4, 0, 9, 11.4); U('hydra', 10.6, 13.2, 0, 2, 13.2); U('catapult', 1.4, 13.6, 0); U('spearman', 6.8, 9.8, 0); U('spearman', 7.6, 10, 0);
      g.camera.zoom *= large ? .8 : 1; g.camera.centerOn((q.x + W / 2) * T, (q.y + 6.8) * T); return;
    }
    if (types && types[0] === 'cortege') { // MELEE=cortege : pavoisier, frondeur, sapeur, homme-poisson, prêtresse ; ils passent, puis chacun fait son geste
      const U = (t, i, j, c, i2) => { const u = w.spawnUnit(c, t, X(i), Y(j)); if (i2 !== undefined) u.moveTo(X(i2), Y(j)); return u; }, contre = (t, i, j, i2, j2) => { const a = U(t, i, j, 0), b = U('militia', i2, j2, 1); b.speed = 0; for (const u of [a, b]) u.hp = u.maxHp = 900; a.attackEntity(b); };
      ['pavoisier', 'triton', 'priest', 'sapeur', 'frondeur'].forEach((t, k) => U(t, 1.4 + 1.7 * k, 2.2, 0, 4.6 + 1.7 * k));
      contre('pavoisier', 1.8, 5, 2.8, 5.2); contre('triton', 6, 5, 7.3, 5.2); contre('sapeur', 9.8, 5.2, 8.9, 5.5); contre('frondeur', 1.6, 7.6, 5, 7.8);
      const m = U('priest', 7.2, 7.8, 0), b = U('villager', 8.6, 8, 0); b.maxHp = 900; b.hp = 90; b.speed = 0; if (m.healEntity) m.healEntity(b);
      g.camera.zoom *= large ? .8 : 1; g.camera.centerOn((q.x + W / 2) * T, (q.y + 5.4) * T); return;
    }
    if (types) { // MELEE=spearman,archer : au repos, en marche, puis au combat, chaque type dans les deux camps
      const U = (t, i, j, c) => w.spawnUnit(c, t, X(i), Y(j)), n = types.length;
      types.forEach((t, k) => {
        const x = 1 + (k + .5) * 10 / n; U(t, x - .7, 1, 0); U(t, x + .7, 1, 1); U(t, x - .8, 3.2, 0).moveTo(X(x + 1.2), Y(3.2)); U(t, x + .9, 5, 0).moveTo(X(x - 1.2), Y(6.5));
        const loin = { archer: 3, crossbowman: 3, horseArcher: 3 }[t] || 1.3, a = U(t, x - .5, 8.4, 0), b = U('militia', x + .2, 8.4 + loin, 1); a.attackEntity(b); b.attackEntity(a); b.hp = 400; b.maxHp = 400; b.speed = 0; const v = U(t, x + 1, 12.5, 0); v.hp = 3; U('militia', x + 1.6, 12.2, 1).attackEntity(v);
      });
      g.camera.zoom *= large ? .8 : 1; g.camera.centerOn((q.x + W / 2) * T, (q.y + 6.6) * T); return;
    }
    for (const [i, j] of [[0, 1], [1, 0], [2, 0], [0, 2], [3, 0]]) R(i, j, 'wood'); for (const [i, j] of [[5, 0], [6, 0]]) R(i, j, 'gold'); for (const [i, j] of [[9, 0], [10, 0], [10, 1]]) R(i, j, 'food');
    const L = [[V(1.4, 1.6), 1, 0], [V(3, 1.4), 2, 0], [V(5, 1.4), 5, 0], [V(6.6, 1.4), 6, 0], [V(9, 1.5), 9, 0]]; for (const [v, i, j] of L) v.gatherAt(q.x + i, q.y + j);
    const c = w.spawnBuilding(0, 'house', q.x + 1, q.y + 4, true); if (c) { c.complete = false; c.buildProgress = c.def.buildTime * .3; c.hp = c.maxHp * .3; c.addBuildProgress = () => {}; for (const v of [V(3.6, 5), V(1.6, 6.8)]) v.buildAt(c); }
    const va = V(9.6, 3.6); va.carry = { type: 'wood', amount: 10 }; va.moveTo(X(1), Y(8)); V(6, 4.6); V(10.5, 5.2).moveTo(X(5), Y(3));
    const A = [S(3, 10, 0), S(5, 10.4, 0), S(7, 10, 0), S(9, 10.5, 0)], B = [S(3.3, 12.2, 1), S(5.2, 12.6, 1), S(7.2, 12.2, 1), S(9, 12.6, 1)]; A.forEach((s, i) => { s.attackEntity(B[i]); B[i].attackEntity(s); }); B[1].hp = 9; A[3].hp = 14; window.__q = { A, B };
    g.camera.zoom *= large ? .8 : 1; g.camera.centerOn((q.x + W / 2) * T, (q.y + 6.6) * T);
  }, [!!process.env.LARGE, process.env.MELEE ? process.env.MELEE.split(',') : null]);
  if (process.env.HEURE) await p.evaluate((h) => { window.__jeu.renderer.horloge = h; }, +process.env.HEURE);
  await p.evaluate(() => { window.__jeu.paused = false; }); await p.waitForTimeout(1500); fs.mkdirSync(out, { recursive: true });
  for (let i = 0; i < +nb; i++) {
    if (+nb > 1) await p.evaluate(async (pas) => { window.__t ??= performance.now(); for (let k = 0; k < 2; k++) { window.__t += pas * 500; await new Promise((r) => requestAnimationFrame(r)); await new Promise((r) => requestAnimationFrame(r)); } }, +pas);
    const u = await p.evaluate(() => window.__jeu.renderer.canvas.toDataURL('image/png')); fs.writeFileSync(`${out}/t${String(i).padStart(3, '0')}.png`, Buffer.from(u.split(',')[1], 'base64'));
  }
  console.log('prêts en', prets, 'ms'); if (err.length) console.log('messages :', [...new Set(err)].slice(0, 6).join(' | ').slice(0, 900));
} finally { await b.close(); srv.kill(); }
