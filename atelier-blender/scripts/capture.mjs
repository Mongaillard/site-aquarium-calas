// capture.mjs dossier port sortie images zoom : joue la même scène et enregistre la toile du jeu, à pas de temps fixe
import { createRequire } from 'node:module'; import { spawn } from 'node:child_process'; import fs from 'node:fs';
const { chromium } = createRequire('/opt/node22/lib/node_modules/')('playwright'); const [dir, port, out, N, zoom, scene] = process.argv.slice(2);
const srv = spawn('python3', ['-m', 'http.server', port, '-d', dir], { stdio: 'ignore' }); await new Promise((r) => setTimeout(r, 900));
const b = await chromium.launch({ args: ['--enable-unsafe-swiftshader'] });
try {
  const p = await b.newPage({ viewport: { width: 400, height: 400 }, deviceScaleFactor: 2, serviceWorkers: 'block' }); const err = [];
  p.on('pageerror', (e) => err.push(e.message)); p.on('console', (m) => { if (m.type() !== 'log' && m.type() !== 'info') err.push(m.text()); });
  await p.addInitScript(() => { let s = 7; Math.random = () => { s = (s * 16807) % 2147483647; return s / 2147483647; }; window.__pret = 0; window.addEventListener('modeles3d', () => window.__pret++); });
  await p.goto(`http://127.0.0.1:${port}/index.html`); await p.click('#btn-play'); await p.waitForFunction(() => window.__jeu);
  const info = await p.evaluate(async ({ scene }) => {
    const g = window.__jeu, w = g.world, T = 32, m = w.map; w.ais.length = 0; w.updateFog = () => { w.fog.visible.fill(1); w.fog.explored.fill(1); w.fog.dirty = true; }; w.updateFog(); g.ui.toast = () => {};
    const h = w.buildings.find((x) => x.playerIndex === w.humanIndex && x.type === 'towncenter'); let best = null;
    const libre = (x, y) => { try { return w.map.isWalkable ? m.isWalkable(x, y) : !m.isBlocked(x, y); } catch { return false; } };
    for (let ty = 6; ty < m.h - 8; ty++) for (let tx = 8; tx < m.w - 10; tx++) { let ok = true; for (let y = -4; y <= 4 && ok; y++) for (let x = -7; x <= 7 && ok; x++) if (!libre(tx + x, ty + y)) ok = false; if (ok) { const d = Math.hypot(tx * T - h.x, ty * T - h.y); let v = 0; for (let y = -7; y <= 7; y++) for (let x = -7; x <= 7; x++) { const q = m.terrain[m.idx(tx + x, ty + y)]; if (q === 0 || q === 1) v++; } if (d > 260 && (!best || v > best.v)) best = { v, d, x: tx * T, y: ty * T }; } }
    if (!best) return { erreur: 'pas de place' };
    for (const u of [...w.units]) if (Math.hypot(u.x - best.x, u.y - best.y) < 400) u.dead = true;
    const A = [], E = []; for (const [dx, dy] of [[-120, -34], [-138, 2], [-122, 38]]) A.push(w.spawnUnit(w.humanIndex, 'champion', best.x + dx, best.y + dy));
    for (const [dx, dy] of [[58, -34], [66, 2], [58, 38]]) { const e = w.spawnUnit(1 - w.humanIndex, 'militia', best.x + dx, best.y + dy); e.hp = e.maxHp = 60; e.stance = 'standGround'; E.push(e); }
    window.__s = { A, E, best }; g.camera.centerOn(best.x, best.y); g.setSelection([]); return best;
  }, { scene });
  console.log(JSON.stringify(info)); if (info.erreur) throw new Error(info.erreur);
  await p.evaluate(() => { const { A, E } = window.__s; for (const u of [...A, ...E]) { u._hp = u.hp; } });
  await new Promise((r) => setTimeout(r, 1200)); await p.evaluate(() => { window.__jeu.paused = true; });
  let etat; for (let i = 0; i < 70; i++) { etat = await p.evaluate(async () => (await import('./js/sprites.js')).etatModeles3d()); if (etat.etat === 'pret' || etat.etat === 'absent') break; await new Promise((r) => setTimeout(r, 1000)); }
  console.log('modeles', JSON.stringify(etat));
  await p.evaluate(({ zoom }) => {
    const g = window.__jeu, { A, E, best } = window.__s, q = window.__q = []; window.requestAnimationFrame = (f) => { q.push(f); return 0; };
    window.__t = performance.now() + 500; g.paused = false; g.camera.zoom = zoom; g.camera.centerOn(best.x, best.y); g.lastFrame = window.__t;
    for (const [i, u] of A.entries()) u.attackEntity(E[i]);
  }, { zoom: +zoom });
  await new Promise((r) => setTimeout(r, 200)); fs.mkdirSync(out, { recursive: true });
  for (let i = 0; i < +N; i++) {
    const url = await p.evaluate(() => { const q = window.__q.splice(0); window.__t += 50; for (const f of q) f(window.__t); return window.__jeu.renderer.canvas.toDataURL('image/png'); });
    fs.writeFileSync(`${out}/${String(i).padStart(3, '0')}.png`, Buffer.from(url.split(',')[1], 'base64'));
  }
  if (err.length) console.log('messages :', [...new Set(err)].slice(0, 5).join(' | ').slice(0, 600));
} finally { await b.close(); srv.kill(); }
