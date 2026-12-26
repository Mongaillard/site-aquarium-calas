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
  await p.waitForSelector('#btn-play'); await p.waitForTimeout(600); await clic('Small'); if (civ) await clic('Solarians');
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
  for (const n of L) {
    await p.evaluate((n) => { const g = window.__jeu, v = window.__vues[n] || window.__vues.lac; g.__z ||= g.camera.zoom; g.camera.zoom = n === 'loin' ? g.__z * .55 : g.__z; g.camera.centerOn(v.x, v.y); g.vueDessinee = ''; }, n);
    await p.waitForTimeout(900); await p.evaluate(() => { window.__jeu.vueDessinee = ''; }); await p.waitForTimeout(300);
    const u = await p.evaluate(() => window.__jeu.renderer.canvas.toDataURL('image/png')); fs.writeFileSync(`${out}/${n}.png`, Buffer.from(u.split(',')[1], 'base64'));
  }
  if (err.length) console.log('messages :', [...new Set(err)].slice(0, 6).join(' | ').slice(0, 700));
} finally { await b.close(); srv.kill(); }
