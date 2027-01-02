// vue.mjs dossier port sortie [solarien] [vues] : photographie le jeu aux mêmes endroits d'une même carte (écran d'iPhone)
import { createRequire } from 'node:module'; import { spawn } from 'node:child_process'; import fs from 'node:fs';
const { chromium } = createRequire('/opt/node22/lib/node_modules/')('playwright');
const [dir, port, out, civ = '', filtre = ''] = process.argv.slice(2);
const srv = spawn('python3', ['-m', 'http.server', port, '-d', dir], { stdio: 'ignore' }); await new Promise((r) => setTimeout(r, 700));
const b = await chromium.launch({ args: ['--enable-unsafe-swiftshader'] });
try {
  const p = await b.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 3, serviceWorkers: 'block' }); const err = [];
  p.on('pageerror', (e) => err.push(e.message)); p.on('response', (r) => { if (r.status() >= 400) err.push(r.status() + ' ' + r.url()); });
  await p.addInitScript(() => { let s = 7; Math.random = () => { s = (s * 16807) % 2147483647; return s / 2147483647; }; });
  await p.route('**/js/main.js', async (r) => { const t = fs.readFileSync(dir + '/js/main.js', 'utf8').replaceAll('Math.floor(Math.random() * 1e9)', '(34)'); await r.fulfill({ body: t, contentType: 'text/javascript' }); });
  await p.goto(`http://127.0.0.1:${port}/index.html`);
  const clic = (t) => p.evaluate((t) => { const x = [...document.querySelectorAll('button')].filter((x) => new RegExp('^\\s*' + t).test(x.textContent)).pop(); x.click(); }, t);
  await p.waitForSelector('#btn-play'); await p.waitForTimeout(600); await clic('Small'); if (civ) await p.evaluate(() => [...document.querySelectorAll('button')].find((x) => /^\s*Solarians/.test(x.textContent)).click());
  await p.click('#btn-play'); await p.waitForFunction(() => window.__jeu);
  const vues = await p.evaluate(async () => {
    const g = window.__jeu, w = g.world, T = 32, m = w.map; w.updateFog = () => { w.fog.visible.fill(1); w.fog.explored.fill(1); w.fog.dirty = true; }; w.updateFog(); g.ui.toast = () => {};
    const { plansDEau } = await import('./js/decor.js'); const corps = plansDEau(m); const tc = w.buildings.find((x) => x.playerIndex === w.humanIndex && x.type === 'towncenter');
    const autour = (tx, ty, f, r) => { let n = 0; for (let y = -r; y <= r; y++) for (let x = -r; x <= r; x++) { const a = tx + x, b = ty + y; if (a >= 0 && b >= 0 && a < m.w && b < m.h && f(b * m.w + a)) n++; } return n; };
    const best = (score) => { let q = null; for (let ty = 11; ty < m.h - 11; ty++) for (let tx = 7; tx < m.w - 7; tx++) { const s = score(tx, ty); if (!q || s > q.s) q = { s, tx, ty }; } return { x: q.tx * T, y: q.ty * T, s: q.s }; };
    const eau = (i) => m.terrain[i] === 4 || corps[i] > 0; const bois = (i) => m.resources.get(i)?.type === 'wood', or = (i) => m.resources.get(i)?.type === 'gold' || m.resources.get(i)?.type === 'food';
    window.__vues = { base: { x: tc.x, y: tc.y + 60 }, lac: best((x, y) => { const n = autour(x, y, (i) => corps[i] > 40, 7); return -Math.abs(n - 110); }), mare: best((x, y) => (corps[y * m.w + x] > 0 && corps[y * m.w + x] <= 40 ? corps[y * m.w + x] + autour(x, y, bois, 6) * .3 : -99)), foret: best((x, y) => { const n = autour(x, y, bois, 6); return -Math.abs(n - 90); }), or: best((x, y) => autour(x, y, or, 4)) };
    return { ...window.__vues, zoom: g.camera.zoom, eau: corps.filter((c) => c > 0).length, carte: [m.w, m.h] };
  });
  console.log(JSON.stringify(vues)); fs.mkdirSync(out, { recursive: true }); await p.waitForTimeout(2500); await p.evaluate(() => { window.__jeu.paused = true; });
  const L = filtre ? filtre.split(',') : ['base', 'lac', 'mare', 'foret', 'or', 'loin'];
  // « bourg » : le même hameau dans les deux couleurs, pour juger les bâtiments (types : BATIS=towncenter,barracks…)
  if (L.includes('bourg')) await p.evaluate(([types, chantier]) => {
    const g = window.__jeu, w = g.world, m = w.map, W = types.length * 6 + 2; let q = null;
    for (let y = 3; y < m.h - 15; y++) for (let x = 2; x < m.w - W; x++) { let n = 0; for (let j = -2; j < 13; j++) for (let i = -1; i < W; i++) { const k = (y + j) * m.w + x + i; if (m.terrain[k] === 4 || m.resources.get(k)) n++; } if (!q || n < q.n) q = { n, x, y }; }
    for (let j = -2; j < 13; j++) for (let i = -1; i < W; i++) { const k = (q.y + j) * m.w + q.x + i; m.resources.delete(k); }
    types.forEach((t, i) => { for (const j of [0, 1]) { const b = w.spawnBuilding(j, t, q.x + 1 + i * 6, q.y + 1 + j * 6, true); if (b && chantier) { b.complete = false; b.buildProgress = b.def.buildTime * chantier; b.hp = b.maxHp * chantier; } } });
    window.__vues.bourg = { x: (q.x + W / 2 - 1) * 32, y: (q.y + 5) * 32 };
  }, [(process.env.BATIS || 'towncenter,barracks').split(','), +(process.env.CHANTIER || 0)]);
  // « cite » : tous les bâtiments d'un camp, en ville (CAMP=1 : l'adversaire ; CHANTIER : en travaux ; PEUPLE=solarien : son peuple)
  if (L.includes('cite')) await p.evaluate(async ([camp, chantier, peuple]) => {
    if (peuple) { window.__jeu.world.players[camp].civ = peuple; (await import('./js/sprites.js')).chargerCivilisation(peuple); }
    const g = window.__jeu, w = g.world, m = w.map, W = 18, H = 22; let q = null;
    const PLAN = [['temple', 1, 1], ['towncenter', 7, 1], ['barracks', 13, 1], ['archery', 1, 6], ['stable', 7, 6], ['siege', 13, 6], ['blacksmith', 1, 11], ['tower', 6, 11], ['house', 9, 11], ['house', 12, 11], ['house', 15, 11], ['lumbercamp', 1, 16], ['miningcamp', 5, 16], ['mill', 9, 15], ['farm', 12, 15], ['farm', 14, 15], ['farm', 12, 17], ['farm', 14, 17]];
    for (let y = 3; y < m.h - H - 2; y++) for (let x = 2; x < m.w - W - 1; x++) { let n = 0; for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const k = (y + j) * m.w + x + i; if (m.terrain[k] === 4) n += 9; else if (m.resources.get(k)) n++; } if (!q || n < q.n) q = { n, x, y }; }
    for (let j = -1; j < H; j++) for (let i = -1; i <= W; i++) m.resources.delete((q.y + j) * m.w + q.x + i);
    for (const [t, dx, dy] of PLAN) { const b = w.spawnBuilding(camp, t, q.x + dx, q.y + dy, true); if (b && chantier) { b.complete = false; b.buildProgress = b.def.buildTime * chantier; b.hp = b.maxHp * chantier; } }
    window.__vues.cite = { x: (q.x + 9) * 32, y: (q.y + 10) * 32 };
  }, [+(process.env.CAMP || 0), +(process.env.CHANTIER || 0), process.env.PEUPLE || '']);
  for (const n of L) {
    await p.evaluate(([n, Z]) => { const g = window.__jeu, v = window.__vues[n] || window.__vues.lac; g.__z ||= g.camera.zoom; g.camera.zoom = n === 'loin' ? g.__z * .55 : g.__z * (n === 'bourg' || n === 'cite' ? Z : 1); g.camera.centerOn(v.x, v.y); g.vueDessinee = ''; }, [n, +(process.env.ZOOM || 1)]);
    await p.waitForTimeout(900); await p.evaluate(() => { window.__jeu.vueDessinee = ''; }); await p.waitForTimeout(300);
    const u = await p.evaluate(() => window.__jeu.renderer.canvas.toDataURL('image/png')); fs.writeFileSync(`${out}/${n}.png`, Buffer.from(u.split(',')[1], 'base64'));
  }
  if (err.length) console.log('messages :', [...new Set(err)].slice(0, 6).join(' | ').slice(0, 700));
} finally { await b.close(); srv.kill(); }
