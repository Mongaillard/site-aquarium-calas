// La vue à 360° dans un vrai navigateur (Playwright + Chromium) : on y entre en pleine partie, on y joue
// au doigt — choisir, commander, bâtir —, on tourne, et on revient à la vue classique au même endroit.
//
// Lancement : node jeu/test/vue360.test.mjs   (nécessite playwright)

import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium, devices } from 'playwright';

const JEU = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const PORT = +(process.env.PORT || 8137), PHOTOS = process.env.SHOT_DIR || null;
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
  const contexte = await navigateur.newContext({ ...devices['Pixel 7'], deviceScaleFactor: 1, locale: 'fr-FR' });
  const page = await contexte.newPage();
  page.on('pageerror', (e) => erreurs.push(`pageerror : ${e.message}`));
  page.on('console', (m) => { if (m.type() === 'error' || /THREE|INVALID_/.test(m.text())) erreurs.push(m.text().slice(0, 300)); });
  await page.goto(`http://127.0.0.1:${PORT}/index.html`);
  await page.waitForSelector('#btn-play');
  await page.evaluate(() => document.querySelector('#btn-play').click());
  await page.waitForFunction(() => window.__jeu, null, { timeout: 30000 });
  await page.waitForTimeout(1200);
  const photo = (nom) => (PHOTOS ? page.screenshot({ path: `${PHOTOS}/vue360-${nom}.png` }) : null);
  const vue = () => page.evaluate(() => { const g = window.__jeu, c = g.camera; return { trois: !!c.tour, az: c.tour && c.tour.az, el: c.tour && c.tour.el, x: c.x, y: c.y, zoom: c.zoom, temps: g.world.time ?? g.world.tick }; });

  // (Sans carte graphique, les images sont rares ici : on attend que la caméra ait fini son mouvement, pas une durée.)
  const posee = async () => { await page.waitForTimeout(150); await page.waitForFunction(() => { const t = window.__jeu.camera.tour; return t && !t.enMouvement; }, null, { timeout: 20000 }); };

  console.log('\n--- Entrer ---');
  check('la partie commence dans la vue classique, le bouton 360° est là', !(await vue()).trois && await page.isVisible('#btn-360') && !(await page.isVisible('#btn-nord')));
  check('three.js n’est pas chargé tant qu’on ne demande pas la vue', !(await page.evaluate(() => performance.getEntriesByType('resource').some((r) => /trois-vue|vue360/.test(r.name)))));
  const avant = await vue();
  await page.tap('#btn-360');
  await page.waitForFunction(() => window.__jeu.camera.tour, null, { timeout: 30000 });
  await page.waitForTimeout(1500);
  const entree = await vue();
  check('un appui ouvre la vue à 360°, au même endroit et au même zoom', entree.trois && Math.hypot(entree.x - avant.x, entree.y - avant.y) < 2 && Math.abs(entree.zoom - avant.zoom) < 1e-6, JSON.stringify(entree));
  check('la partie n’a pas cessé de tourner', entree.temps > avant.temps, `${avant.temps} → ${entree.temps}`);
  const rendu = await page.evaluate(() => { const v = window.__jeu.vue; return { triangles: v.gl.info.render.triangles, sols: v.sols.size, corps: [...v.objets.values()].map((o) => o.nom), bois: [...v.bois.values()].filter((f) => f.a).length }; });
  check('sol, bâtiments et arbres en volume sont dessinés', rendu.triangles > 20000 && rendu.sols > 3 && rendu.corps.includes('centre-ville') && rendu.bois > 2, JSON.stringify(rendu));
  await photo('entree');

  // Le gibier et les cochons : de vrais corps, à côté du Centre-Ville le temps d'un coup d'œil.
  const betes = await page.evaluate(async () => {
    const g = window.__jeu, w = g.world, v = g.vue, h = w.buildings.find((b) => b.playerIndex === 0 && b.type === 'towncenter');
    const posees = [['deer', -40, 95], ['deer', 0, 105], ['deer', 40, 95], ['pig', 70, 80]].map(([type, x, y]) => { const u = w.spawnAnimal(type, h.x + x, h.y + y); u.wanderTimer = 1e9; return u; });
    const compte = (n) => (v.troupeaux.get(n) ? v.troupeaux.get(n).objet.count : 0), total = () => compte('deer') + compte('doe') + compte('pig');
    const attendre = async (vrai) => { for (let i = 0; i < 120 && !vrai(); i++) await new Promise((ok) => setTimeout(ok, 100)); return vrai(); };
    const debout = await attendre(() => compte('pig') >= 1 && compte('deer') + compte('doe') >= 3), avant = total();
    for (const u of posees.slice(1)) w.killEntity(u, null);
    await new Promise((ok) => setTimeout(ok, 1200));
    const corps = [...w.map.resources.values()].filter((r) => r.corps).length;
    const r = { debout, avant, apres: total(), corps };
    // La place nette pour la suite.
    for (const [k, x] of [...w.map.resources]) if (x.corps) w.map.resources.delete(k);
    w.killEntity(posees[0], null); for (const [k, x] of [...w.map.resources]) if (x.corps) w.map.resources.delete(k);
    return r;
  });
  check('cerfs, biches et cochons sont là en volume ; abattus, leurs corps restent à terre', betes.debout && betes.corps === 3 && betes.apres >= 4, JSON.stringify(betes));

  console.log('\n--- Choisir et commander ---');
  // Chaque chose visible, touchée au milieu de son corps, est bien celle que le doigt désigne — sous plusieurs angles.
  for (const [az, el] of [[0, 0.74], [2.1, 0.55], [-1.2, 1.1]]) {
    const r = await page.evaluate(async ([a, e]) => {
      const g = window.__jeu, v = g.vue, t = v.tour;
      t.aller(a, e); await new Promise((ok) => setTimeout(ok, 1400));
      const dans = (p) => p.z > 0 && p.x > 5 && p.y > 110 && p.x < g.camera.viewWidth - 5 && p.y < g.camera.viewHeight - 170;
      let bien = 0, vus = 0; const rate = [];
      for (const b of g.world.buildings) if (v.seVoit(b)) { const p = t.versEcran(b.x, b.y, 10); if (dans(p)) { vus++; const q = v.viser(p.x, p.y); if (q.quoi === b || (q.quoi && q.quoi.kind === 'unit')) bien++; else rate.push(b.type); } }
      let sol = 0, ecart = 0;
      for (let i = 0; i < 60; i++) { const x = 30 + (i * 53) % 340, y = 260 + (i * 97) % 300, q = v.viser(x, y); if (q.quoi) continue; const p = t.versEcran(q.x, q.y); sol++; ecart = Math.max(ecart, Math.hypot(p.x - x, p.y - y)); }
      return { bien, vus, rate, sol, ecart };
    }, [az, el]);
    check(`caméra tournée de ${az} rad : le doigt touche ce qu’il montre, et le sol tombe juste`, r.vus > 0 && r.bien === r.vus && r.sol > 5 && r.ecart < 0.5, JSON.stringify(r));
  }
  const cible = await page.evaluate(() => {
    const g = window.__jeu, v = g.vue; g.setSelection([]);
    // La plus isolée d'abord : deux villageois côte à côte, qui bougent le temps de l'appui, se confondraient.
    const miens = g.world.units.filter((u) => u.playerIndex === 0 && !u.dead), voisin = (u) => Math.min(...miens.map((o) => (o === u ? 1e9 : Math.hypot(o.x - u.x, o.y - u.y))));
    for (const u of miens.sort((a, b) => voisin(b) - voisin(a))) { const p = v.tour.versEcran(u.x, u.y, 14); if (p.x > 20 && p.x < g.camera.viewWidth - 80 && p.y > 220 && p.y < g.camera.viewHeight - 190 && v.viser(p.x, p.y).quoi === u) return { x: p.x, y: p.y, id: u.id }; }
    return null;
  });
  if (cible) await page.touchscreen.tap(cible.x, cible.y);
  await page.waitForTimeout(300);
  check('un appui choisit la troupe touchée', !!cible && await page.evaluate((id) => window.__jeu.selection.length === 1 && window.__jeu.selection[0].id === id, cible.id));
  const ordre = await page.evaluate(() => {
    // Un vrai coin de sol : à moins d'une case d'un arbre ou d'un bâtiment, le jeu comprend « va récolter » ou « choisis-le ».
    const g = window.__jeu, v = g.vue, w = g.world, u = g.selection[0], pres = (x, y, q, d) => Math.hypot(x - q.x, y - q.y) < d;
    const libre = (q) => !(u && pres(u.x, u.y, q, 90)) && ![...w.map.resources.values()].some((r) => pres((r.tx + 0.5) * 32, (r.ty + 0.5) * 32, q, 80)) && ![...w.units, ...w.buildings].some((e) => e !== u && !e.dead && pres(e.x, e.y, q, 80 + (e.size || 0) * 20));
    for (let i = 0; i < 300; i++) { const x = 40 + (i * 71) % 300, y = 250 + (i * 43) % 260, q = v.viser(x, y, { gisements: true }); if (!q.quoi && libre(q) && g.world.map.isWalkable(Math.floor(q.x / 32), Math.floor(q.y / 32)) && document.elementFromPoint(x, y) === g.canvas) return { x, y, wx: q.x, wy: q.y }; }
    return null;
  });
  if (ordre) await page.touchscreen.tap(ordre.x, ordre.y);
  await page.waitForTimeout(250);
  const parti = await page.evaluate(() => { const u = window.__jeu.selection[0]; const p = u && u.destination; return p ? { x: p.x, y: p.y } : null; });
  check('un appui sur le sol l’y envoie', !!parti && Math.hypot(parti.x - ordre.wx, parti.y - ordre.wy) < 48, JSON.stringify({ parti, ordre }));
  const boite = await page.evaluate(() => {
    const g = window.__jeu, v = g.vue, moi = g.world.units.filter((u) => u.playerIndex === 0 && !u.dead).map((u) => v.tour.versEcran(u.x, u.y, 10)).filter((p) => p.x > 0 && p.x < g.camera.viewWidth && p.y > 0 && p.y < g.camera.viewHeight);
    const box = { x0: Math.min(...moi.map((p) => p.x)) - 6, y0: Math.min(...moi.map((p) => p.y)) - 6, x1: Math.max(...moi.map((p) => p.x)) + 6, y1: Math.max(...moi.map((p) => p.y)) + 6 };
    g.boxSelect(box); return { choisies: g.selection.length, vues: moi.length };
  });
  check('le rectangle de sélection prend tout ce qu’il entoure à l’écran', boite.vues > 1 && boite.choisies >= 1, JSON.stringify(boite));

  console.log('\n--- Bâtir ---');
  const pose = await page.evaluate(() => {
    const g = window.__jeu, v = g.vue, w = g.world; Object.assign(w.players[0].resources, { food: 5000, wood: 5000, gold: 5000 });
    g.setSelection(w.units.filter((u) => u.playerIndex === 0 && u.isVillager).slice(0, 2)); g.startBuildMode('house');
    for (let i = 0; i < 600; i++) { const x = 40 + (i * 71) % 300, y = 240 + (i * 43) % 280; g.updateGhost(x, y); if (g.renderer.ghost && g.renderer.ghost.valid && document.elementFromPoint(x, y) === g.canvas) return { x, y, tx: g.renderer.ghost.tx, ty: g.renderer.ghost.ty }; }
    return null;
  });
  const spectre = await page.waitForFunction(() => { const o = window.__jeu.vue.objets.get('fantome'); return !!o && o.nom === 'maison' && o.corps.material.uniforms.spectre.value === 1; }, null, { timeout: 15000 }).then(() => true, () => false);
  check('l’aperçu du bâtiment est son modèle, en transparence', spectre);
  await photo('batir');
  const nb = await page.evaluate(() => window.__jeu.world.buildings.length);
  if (pose) await page.touchscreen.tap(pose.x, pose.y);
  await page.waitForTimeout(700);
  check('le chantier s’ouvre là où le doigt l’a posé', !!pose && await page.evaluate(([n, p]) => { const b = window.__jeu.world.buildings; return b.length === n + 1 && b[n].tx === p.tx && b[n].ty === p.ty; }, [nb, pose]));

  console.log('\n--- Deux doigts ---');
  const cdp = await contexte.newCDPSession(page);
  const doigts = (type, liste) => cdp.send('Input.dispatchTouchEvent', { type, touchPoints: liste.map(([x, y], id) => ({ x, y, id })) });
  const geste = async (f, pas = 14) => { await doigts('touchStart', f(0)); for (let i = 1; i <= pas; i++) { await doigts('touchMove', f(i / pas)); await page.waitForTimeout(16); } await doigts('touchEnd', []); await page.waitForTimeout(500); };
  const autour = (a, r = 90, cx = 200, cy = 400) => [[cx + Math.cos(a) * r, cy + Math.sin(a) * r], [cx - Math.cos(a) * r, cy - Math.sin(a) * r]];
  await page.evaluate(() => { window.__jeu.cancelBuild(); window.__jeu.camera.tour.aller(0, 0.74); }); await posee();
  let a = await vue();
  await geste((t) => autour(t * 0.8));
  let b = await vue();
  check('deux doigts qui pivotent tournent la vue d’autant', Math.abs(Math.abs(b.az - a.az) - 0.8) < 0.12, `${a.az.toFixed(2)} → ${b.az.toFixed(2)}`);
  a = b;
  await geste((t) => autour(0, 60 + 60 * t)); b = await vue();
  check('deux doigts qui s’écartent approchent la vue', b.zoom > a.zoom * 1.5, `${a.zoom.toFixed(2)} → ${b.zoom.toFixed(2)}`);
  a = b;
  await geste((t) => autour(0, 80, 200, 340 + 120 * t)); b = await vue();
  check('deux doigts qui glissent vers le bas la redressent', b.el > a.el + 0.2, `${a.el.toFixed(2)} → ${b.el.toFixed(2)}`);
  await page.tap('#btn-nord'); await posee();
  check('la boussole remet le nord en haut', Math.abs(Math.sin((await vue()).az / 2)) < 0.01);

  console.log('\n--- Revenir ---');
  a = await vue();
  await page.tap('#btn-360'); await page.waitForTimeout(1200); b = await vue();
  check('un appui rend la vue classique, au même endroit', !b.trois && Math.hypot(b.x - a.x, b.y - a.y) < 60 && b.zoom <= 1.71 && !(await page.isVisible('#btn-nord')), JSON.stringify({ a, b }));
  await geste((t) => autour(t * 0.9)); await page.waitForTimeout(800);
  check('dans la vue classique, deux doigts qui pivotent ouvrent la vue à 360°', (await vue()).trois);
  await page.evaluate(() => window.__jeu.quitterVue360(true)); await page.waitForTimeout(400);
  const glisse = async () => { await geste((t) => autour(0, 60 + 50 * t)); return vue(); };
  check('un simple pincement, lui, n’y mène pas', !(await glisse()).trois);
  const fin = await page.evaluate(async () => { const g = window.__jeu; await g.basculerVue(true); g.destroy(); return { toiles: document.querySelectorAll('canvas.vue360').length, vue: g.vue }; });
  check('la partie quittée, ses toiles et sa mémoire sont rendues', fin.toiles === 0 && !fin.vue, JSON.stringify(fin));
  check('aucune erreur en route', erreurs.length === 0, [...new Set(erreurs)].slice(0, 4).join(' | '));
} catch (e) { check('le test va jusqu’au bout', false, e.message.slice(0, 400)); } finally { await navigateur.close(); serveur.close(); }
console.log(echecs ? `\n❌ ${echecs} échec(s)` : '\n✅ La vue à 360° se joue comme l’autre');
process.exit(echecs ? 1 : 0);
