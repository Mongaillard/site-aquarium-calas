// vue_mer.mjs dossier port sortie [images pas] : une rive de la carte « Côte » (écran d'iPhone) — un port, des bancs, la flotte des deux camps.
//   SCENE=peche|bataille|ports|naufrage   ZOOM=1   GRAINE=11   avec images et pas (s) : un film, une image par pas
import { createRequire } from 'node:module'; import { spawn } from 'node:child_process'; import fs from 'node:fs';
const { chromium } = createRequire('/opt/node22/lib/node_modules/')('playwright');
const [dir, port, out, N = '1', PAS = '.1'] = process.argv.slice(2); const scene = process.env.SCENE || 'peche', Z = +(process.env.ZOOM || 1);
const srv = spawn('python3', ['-m', 'http.server', port, '-d', dir], { stdio: 'ignore' }); await new Promise((r) => setTimeout(r, 700));
const b = await chromium.launch({ args: ['--enable-unsafe-swiftshader'] });
try {
  const p = await b.newPage({ viewport: { width: +(process.env.L || 390), height: +(process.env.H || 844) }, deviceScaleFactor: +(process.env.D || 3), serviceWorkers: 'block' }); const err = [];
  p.on('pageerror', (e) => err.push(e.stack || e.message)); p.on('console', (m) => m.type() === 'error' && err.push(m.text())); p.on('response', (r) => { if (r.status() >= 400) err.push(r.status() + ' ' + r.url()); });
  await p.addInitScript(() => { let s = 7; Math.random = () => { s = (s * 16807) % 2147483647; return s / 2147483647; }; });
  await p.route('**/js/main.js', async (r) => { const t = fs.readFileSync(dir + '/js/main.js', 'utf8').replaceAll('Math.floor(Math.random() * 1e9)', `(${process.env.GRAINE || 11})`); await r.fulfill({ body: t, contentType: 'text/javascript' }); });
  await p.goto(`http://127.0.0.1:${port}/index.html`); await p.waitForSelector('#btn-play'); await p.waitForTimeout(500);
  await p.evaluate(() => [...document.querySelectorAll('#relief-options button')][1].click()); await p.click('#btn-play'); await p.waitForFunction(() => window.__jeu);
  const info = await p.evaluate(async ([scene, Z]) => {
    const g = window.__jeu, w = g.world, m = w.map, T = 32; w.updateFog = () => { w.fog.visible.fill(1); w.fog.explored.fill(1); w.fog.dirty = true; }; w.updateFog(); g.ui.toast = () => {};
    const { portLePlusProche, capDuPort } = await import('./js/mer.js'); const moi = w.humanIndex, lui = moi ? 0 : 1; const bancs = [...m.mer.resources.values()];
    const libre = (tx, ty) => { let n = 0; for (let j = -7; j <= 7; j++) for (let i = -5; i <= 5; i++) { const x = tx + i, y = ty + j; if (x > 0 && y > 0 && x < m.w && y < m.h && !m.haute.blocked[y * m.w + x]) n++; } return n; };
    // La plus belle rive : un banc tout près, la haute mer derrière, et la mer en bas de l'image si possible.
    let q = null; for (const c of bancs) { const r = portLePlusProche(m, c.tx, c.ty, 9, (x, y) => w.canPlace(moi, 'port', x, y).ok ?? w.canPlace(moi, 'port', x, y)); if (!r) continue; r.cap = capDuPort(m, r.tx, r.ty); const s = libre(c.tx, c.ty) - 3 * Math.hypot(r.tx - c.tx, r.ty - c.ty) + (r.cap === (window.__cap ?? 1) ? 30 : 0); if (!q || s > q.s) q = { s, c, r }; }
    const joueur = w.players[moi]; Object.assign(joueur.resources, { wood: 5000, food: 5000, gold: 5000 });
    const P = w.spawnBuilding(moi, 'port', q.r.tx, q.r.ty, true); const c = { x: q.c.tx * T + 16, y: q.c.ty * T + 16 }; const cx = (P.x + c.x) / 2, cy = (P.y + c.y) / 2;
    const pose = (j, t, x, y, a) => { const tr = w.spawnUnit(j, t, x, y); if (tr) { tr.facing = a; tr.targetFacing = a; } return tr; };
    window.__s = { P, c, pose };
    if (scene === 'peche') { for (let i = 0; i < 3; i++) { const u = pose(moi, 'bateauPeche', P.x + [0, 60, -60][i], P.y + 120, 1); u.pecher(q.c.tx, q.c.ty); } pose(moi, 'trireme', c.x + 40, c.y + 190, .4); pose(moi, 'grandNavire', c.x - 60, c.y + 330, 0); }
    if (scene === 'sortie') {   // toute la flotte en route, figée jusqu'au film
      const B = bancs.map((b) => ({ b, d: Math.hypot(b.tx * T - P.x, b.ty * T - P.y) })).sort((a, b) => a.d - b.d).map((o) => o.b);
      for (let i = 0; i < 3; i++) { const u = pose(moi, 'bateauPeche', P.x - 40 - 60 * i, P.y - 70 - 26 * i, -1.6), b = B[Math.min(i + 1, B.length - 1)]; u.pecher(b.tx, b.ty); }
      pose(moi, 'trireme', c.x - 210, c.y + 150, -.4).moveTo(c.x + 230, c.y - 170); pose(moi, 'grandNavire', c.x - 290, c.y + 20, -.3).moveTo(c.x + 150, c.y - 260); g.paused = true;
    }
    if (scene === 'bataille' || scene === 'naufrage') { const y0 = c.y + 230; const A = [pose(moi, 'grandNavire', c.x - 110, y0 + 60, 0), pose(moi, 'trireme', c.x - 70, y0 - 60, 0), pose(moi, 'trireme', c.x - 60, y0 + 190, 0)], B = [pose(lui, 'grandNavire', c.x + 150, y0 + 40, 3.1), pose(lui, 'trireme', c.x + 130, y0 - 80, 3.1), pose(lui, 'trireme', c.x + 130, y0 + 170, 3.1)]; if (scene === 'naufrage') B.forEach((u) => { u.hp = 20; }); A.forEach((u, i) => u.attackEntity(B[i])); B.forEach((u, i) => u.attackEntity(A[i])); }
    g.camera.zoom *= Z; const v = scene === 'sortie' ? { x: c.x - 10, y: c.y + 10 } : scene === 'peche' ? { x: cx, y: cy + 70 } : { x: c.x + 10, y: c.y + 200 }; g.camera.centerOn(v.x, v.y); window.__v = v; g.vueDessinee = '';
    return { port: [P.tx, P.ty, P.cap], banc: [q.c.tx, q.c.ty], navires: w.units.filter((u) => u.def.naval).map((u) => `${u.type}@${Math.round(u.x / T)},${Math.round(u.y / T)}:${u.state}`) };
  }, [scene, Z]);
  console.log(JSON.stringify(info)); fs.mkdirSync(out, { recursive: true }); await p.waitForTimeout(+(process.env.ATTENTE || 3500));
  const prise = async (nom) => { const u = await p.evaluate(() => window.__jeu.renderer.canvas.toDataURL('image/png')); fs.writeFileSync(`${out}/${nom}.png`, Buffer.from(u.split(',')[1], 'base64')); };
  if (+N <= 1) await prise(scene);
  else { await p.evaluate(() => { window.__jeu.paused = true; }); for (let i = 0; i < +N; i++) { await p.evaluate((pas) => { const g = window.__jeu; for (let k = 0; k < Math.round(pas * 30); k++) g.world.update(1 / 30); g.renderer.render(pas); }, +PAS); await prise(`${scene}-${String(i).padStart(3, '0')}`); } }
  console.log(JSON.stringify(await p.evaluate(() => window.__jeu.world.units.filter((u) => u.def.naval).map((u) => `${u.type}:${u.state}:${Math.round(u.hp)}:${Math.round(u.carry?.amount || 0)}`))));
  if (err.length) console.log('messages :', [...new Set(err)].slice(0, 6).join(' | ').slice(0, 1500));
} finally { await b.close(); srv.kill(); }
