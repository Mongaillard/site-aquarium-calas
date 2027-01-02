#!/usr/bin/env node
// ---------------------------------------------------------------------------
// Les captures de la fiche App Store : le vrai jeu, mis en scène, photographié
// puis posé sous son titre, aux dimensions qu'Apple demande pour l'iPhone de
// 6,9 pouces (1320 × 2868 ; les autres tailles s'en déduisent toutes seules).
//
//     node outils/captures.mjs [fr,en,es] [1,2,3…]     → magasin/fiche/captures/<langue>-<n>.jpg
//     FINESSE=1 SORTIE=/tmp/x node outils/captures.mjs fr 2        (un essai rapide)
//
// Les titres viennent de magasin/fiche/<langue>.md (« Titres des captures »).
// Une partie se lance comme le joueur la lance, sur une carte toujours la même
// (`graine`) ; la scène ajoute bâtiments et troupes, découvre la carte, et
// laisse la partie tourner quelques secondes.
// ---------------------------------------------------------------------------

import fs from 'node:fs';
import http from 'node:http';
import { createRequire } from 'node:module';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const RACINE = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const FICHE = path.join(RACINE, 'magasin', 'fiche'), SORTIE = process.env.SORTIE || path.join(FICHE, 'captures'), FINESSE = Number(process.env.FINESSE || 3);
const [langues = 'fr,en,es', numeros = '1,2,3,4,5,6'] = process.argv.slice(2);
const TYPES = { html: 'text/html; charset=utf-8', js: 'text/javascript', css: 'text/css', json: 'application/json', webp: 'image/webp', png: 'image/png', woff2: 'font/woff2', mp4: 'video/mp4' };

// L'écran d'un iPhone de 6,9 pouces, en points ; le jeu y occupe tout ce qui reste sous le titre.
const L = 440, H = 956, JEU = { l: 392, h: 792 };

/** Les scènes : le peuple, le climat, le relief, la carte ; ce qu'on y pose ; d'où on la regarde. */
const SCENES = {
  1: { graine: 11, cite: true, vise: ['place', 0, 20], zoom: 1 },
  2: { graine: 11, cite: true, vise: ['place', 0, -10], zoom: 1.1, tour: [-0.9, 0.46] },
  3: { graine: 11, climat: 'tropiques', relief: 'iles', cite: true, flotte: true, avance: 5, vise: ['port', 10, 158], zoom: 1.12, tour: [-0.55, 0.62] },
  4: { graine: 11, civ: 'mage', adverse: 'orque', bataille: true, avance: 3, vise: ['bataille', 3, 8], zoom: 2.05 },
  5: { graine: 11, civ: 'mort', adverse: 'mage', cite: true, armee: [['archer', 5, 0.7], ['militia', 6, 0.6], ['champion', 4, 0.8], ['priest', 3, 1], ['hydra', 1, 1]], vise: ['place', 8, 6], zoom: 1.45 },
  6: { graine: 11, climat: 'neige', relief: 'terres', civ: 'boreen', adverse: 'orque', cite: true, vise: ['place', 0, 20], zoom: 1 },
};

/** Dans la page : pose la scène, renvoie où regarder. (Aucune variable du dehors : tout passe par `s`.) */
async function mettreEnScene(s) {
  const g = window.__jeu, w = g.world, m = w.map, T = 32, C = await import('./js/config.js');
  g.ui.toast = () => {}; g.setSelection([]);
  w.updateFog = () => { w.fog.visible.fill(1); w.fog.explored.fill(1); w.fog.dirty = true; };
  w.updateFog();
  w.mode = { ...w.mode, timeLimit: 0 };
  for (const p of w.players) { p.resources = { food: 1840, wood: 1260, gold: 730 }; p.age = 2; p.popCap = 60; }
  const recompter = w.recomputePopulation.bind(w);
  w.recomputePopulation = (...a) => { recompter(...a); for (const p of w.players) p.popCap = 60; };
  const h = w.buildings.find((b) => b.playerIndex === 0 && b.type === 'towncenter'), lieux = { base: h };
  let place = null;   // la place d'armes : des cases qu'aucun bâtiment ne prend
  const libre = (tx, ty, s1, marge = 1) => { for (let y = -marge; y < s1 + marge; y++) for (let x = -marge; x < s1 + marge; x++) if ((place && tx + x >= place[0] && tx + x < place[0] + 4 && ty + y >= place[1] && ty + y < place[1] + 3) || !m.isWalkable(tx + x, ty + y) || m.resources.has((ty + y) * m.w + tx + x)) return false; return true; };
  const proche = (px, py, s1, loin, marge) => { let c = null; for (let ty = 3; ty < m.h - 5; ty++) for (let tx = 3; tx < m.w - 5; tx++) { const d = Math.hypot(tx + s1 / 2 - px, ty + s1 / 2 - py); if (d < loin && (!c || d < c[2]) && libre(tx, ty, s1, marge)) c = [tx, ty, d]; } return c; };
  const poser = (t, px, py) => { const s1 = C.BUILDING_TYPES[t].size, c = proche(px, py, s1, 13, 1); if (!c) return null; const b = w.spawnBuilding(0, t, c[0], c[1], true); b.hp = b.maxHp; return b; };
  let port = null;
  for (let ty = 2; ty < m.h - 5; ty++) for (let tx = 2; tx < m.w - 5; tx++) if (w.canPlace(0, 'port', tx, ty, true)) { const d = Math.hypot(tx - h.tx, ty - h.ty); if (!port || d < port[2]) port = [tx, ty, d]; }
  const mx = h.x / T, my = h.y / T;
  if (s.cite) {
    if (port && port[2] < 20) { const b = w.placeBuilding(0, 'port', port[0], port[1]); if (b) { b.complete = true; b.progress = 1; b.hp = b.maxHp; lieux.port = b; } }
    const cx = mx + (lieux.port ? (lieux.port.x / T - mx) * 0.3 : 0), cy = my + (lieux.port ? (lieux.port.y / T - my) * 0.3 : 0);
    place = proche(mx + (cx - mx) * 0.6, my + (cy - my) * 0.6, 4, 14, 0);
    ['temple', 'barracks', 'stable', 'archery', 'blacksmith', 'mill', 'house', 'tower', 'house', 'farm', 'house', 'farm', 'house', 'tower'].forEach((t) => poser(t, ...(place ? [place[0] + 2, place[1] + 1.5] : [cx, cy])));
    lieux.cite = { x: cx * T, y: cy * T };
    // L'armée en rangs sur la place, tournée vers nous ; quelques ouvriers partent au bois.
    const px = place ? (place[0] + 2) * T : h.x, py = place ? place[1] * T : h.y + T * 3;
    lieux.place = { x: px, y: py + T };
    (s.armee || [['archer', 7, 0.5], ['spearman', 7, 0.5], ['militia', 6, 0.58], ['champion', 5, 0.7], ['knight', 4, 0.94]]).forEach(([t, n, pas], j) => { for (let k = 0; k < n; k++) { const u = w.spawnUnit(0, t, px + T * (k - (n - 1) / 2) * pas, py + T * (j * 0.68 - 1.1)); if (u) u.facing = Math.PI / 2; } });
    for (let k = 0; k < 5; k++) w.spawnUnit(0, 'villager', h.x + T * (k - 2), h.y + T * 2.6);
    const arbres = [...m.resources.values()].filter((r) => r.type === 'wood').sort((a, b) => Math.hypot(a.tx - mx, a.ty - my) - Math.hypot(b.tx - mx, b.ty - my));
    w.units.filter((u) => u.playerIndex === 0 && u.isVillager).forEach((u, k) => u.gather && arbres[k * 3] && u.gather(arbres[k * 3]));
  }
  if (s.flotte && lieux.port) {
    const bancs = [...m.mer.resources.values()].sort((a, b) => Math.hypot(a.tx * T - lieux.port.x, a.ty * T - lieux.port.y) - Math.hypot(b.tx * T - lieux.port.x, b.ty * T - lieux.port.y));
    ['bateauPeche', 'bateauPeche', 'trireme', 'grandNavire', 'trireme'].forEach((t, k) => { const u = w.spawnUnit(0, t, lieux.port.x, lieux.port.y), b = bancs[k % Math.max(1, bancs.length)]; if (!u || !b) return; if (u.def.peche && u.pecher) u.pecher(b.tx, b.ty); else u.moveTo(b.tx * T + 16 + (k - 2) * 60, b.ty * T + 16 + (k - 2) * 24); });
  }
  if (s.bataille) {
    const c = proche(mx + 9, my, 9, 26, 0) || proche(m.w / 2, m.h / 2, 8, 60, 0), X = (c[0] + 4.5) * T, Y = (c[1] + 4.5) * T;
    lieux.bataille = { x: X, y: Y };
    const rang = (j, sens, liste) => liste.forEach(([t, dx, dy]) => { const u = w.spawnUnit(j, t, X + sens * dx * T * 0.66, Y + dy * T * 0.66); if (u) { u.facing = sens < 0 ? 0 : Math.PI; u.hp = Math.round(u.maxHp * (0.55 + 0.45 * Math.abs(Math.sin(dx * 9 + dy * 5)))); } });
    rang(0, -1, [['champion', 1.2, -1.7], ['militia', 1.3, -0.7], ['champion', 1.1, 0.3], ['militia', 1.3, 1.3], ['spearman', 1.5, 2.2], ['knight', 1.6, -2.8], ['knight', 2.4, 3.1], ['archer', 3.2, -1.2], ['archer', 3.3, 0], ['archer', 3.2, 1.2], ['hydra', 2.8, -4.4], ['militia', 1.4, 4.2], ['spearman', 1.7, -4.9], ['priest', 4.2, 0.4], ['archer', 3.3, 2.4], ['catapult', 5, -2.2]]);
    rang(1, 1, [['champion', 1.1, -1.4], ['militia', 1.2, -0.4], ['spearman', 1.2, 0.7], ['champion', 1.1, 1.7], ['knight', 1.5, 2.8], ['knight', 1.7, -2.5], ['militia', 1.6, 3.6], ['archer', 3.2, -0.8], ['archer', 3.2, 0.6], ['archer', 3.3, 1.8], ['militia', 1.6, -3.8], ['spearman', 1.5, 4.6], ['champion', 1.3, -4.9], ['archer', 3.2, -2.2], ['archer', 3.4, 3.1], ['hydra', 2.6, -4.2]]);
  }
  if (s.harde) {
    const c = proche(mx, my, 6, 24, 0), X = (c[0] + 3) * T, Y = (c[1] + 3) * T;
    lieux.harde = { x: X, y: Y };
    for (const u of w.units) if (u.isAnimal && Math.hypot(u.x - X, u.y - Y) < 300) { u.x = 50; u.y = 50; }
    [['deer', -2.2, -2.4], ['deer', 0.4, -3.1], ['deer', 1.9, -1.6], ['deer', -0.6, -1.0], ['deer', 2.6, 0.6], ['pig', -2.2, 1.2], ['pig', -0.7, 2.2], ['pig', -2.9, 2.6]].forEach(([t, x, y], k) => { const u = w.spawnAnimal(t, X + x * T, Y + y * T); u.facing = k * 1.9; u.wanderTimer = 1e9; });
    [['villager', 1.4, 2.4], ['scout', 0.8, 4], ['archer', 2.6, 3.2]].forEach(([t, x, y]) => { const u = w.spawnUnit(0, t, X + x * T, Y + y * T); u.facing = -Math.PI / 2; });
  }
  w.recomputePopulation();
  const v = lieux[s.vise[0]] || h;
  g.camera.zoom = s.zoom; g.camera.x = v.x + s.vise[1]; g.camera.y = v.y + s.vise[2]; g.camera.clampPosition();
  return { port: port && Math.round(port[2]), vise: s.vise[0], trouve: !!lieux[s.vise[0]] };
}

/** La planche finie : le titre d'or en haut, le jeu dessous dans son cadre de bronze, sur le cuir du jeu — teinté à la couleur de la scène. */
const planche = (titre, image, fond) => `<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width, initial-scale=1"><style>
@font-face { font-family: Cinzel; src: url(/assets/polices/cinzel-700.woff2); }
* { box-sizing: border-box; margin: 0; }
body { width: ${L}px; height: ${H}px; overflow: hidden; position: relative; background: radial-gradient(120% 60% at 50% 0, ${fond}, transparent 78%), linear-gradient(rgba(16, 9, 4, .30), rgba(16, 9, 4, .62)), url(/assets/interface/cuir.webp) 0 0 / 128px, #1c130b; }
h1 { position: absolute; left: 22px; right: 22px; top: 0; height: 132px; display: grid; place-items: center; text-align: center; font: 700 ${titre.length > 26 ? 31 : 36}px/1.1 Cinzel, serif; text-wrap: balance; filter: drop-shadow(0 1px 0 #40230a) drop-shadow(0 2px 0 #241205) drop-shadow(0 4px 10px rgba(0, 0, 0, .8)); }
h1 span { color: transparent; background: linear-gradient(180deg, #fff6d2 8%, #f4d07c 40%, #d89a3c 62%, #f1cb7c 90%); -webkit-background-clip: text; background-clip: text; padding: 4px 0; }
.jeu { position: absolute; left: ${(L - JEU.l) / 2}px; top: 138px; width: ${JEU.l}px; height: ${JEU.h}px; background: url("${image}") center / calc(100% - 10px) calc(100% - 10px) no-repeat, #140c06; box-shadow: 0 10px 30px rgba(0, 0, 0, .7); }
.jeu::after { content: ""; position: absolute; inset: -7px; border: 13px solid transparent; border-image: url(/assets/interface/cadre.webp) 87 / 24px; }
</style></head><body><h1><span>${titre}</span></h1><div class="jeu"></div></body></html>`;
const FONDS = ['rgba(47, 111, 180, .62)', 'rgba(170, 52, 30, .60)', 'rgba(14, 120, 150, .60)', 'rgba(110, 66, 170, .60)', 'rgba(200, 122, 30, .58)', 'rgba(74, 120, 50, .60)'];

const lireTitres = (langue) => [...fs.readFileSync(path.join(FICHE, `${langue}.md`), 'utf8').split('## Titres des captures')[1].matchAll(/^\d+\. (.+)$/gm)].map((m) => m[1].trim());

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const provisoire = new Map();
  const serveur = http.createServer((q, r) => {
    const nom = decodeURIComponent(q.url.split('?')[0]).replace(/\/$/, '/index.html');
    if (provisoire.has(nom)) { r.setHeader('content-type', nom.endsWith('.html') ? TYPES.html : TYPES.png); return r.end(provisoire.get(nom)); }
    const f = path.join(RACINE, nom);
    if (!f.startsWith(RACINE) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.statusCode = 404; return r.end(); }
    r.setHeader('content-type', TYPES[f.split('.').pop()] || 'application/octet-stream');
    fs.createReadStream(f).pipe(r);
    return undefined;
  });
  await new Promise((ok) => serveur.listen(0, ok));
  const base = `http://127.0.0.1:${serveur.address().port}`;
  // (Installé dans le projet ou pour toute la machine : les deux se trouvent.)
  const { chromium } = createRequire(import.meta.url)('playwright');
  const nav = await chromium.launch({ args: ['--enable-unsafe-swiftshader', '--use-angle=swiftshader'], ...(process.env.CHROMIUM ? { executablePath: process.env.CHROMIUM } : {}) });
  fs.mkdirSync(SORTIE, { recursive: true });
  try {
    for (const langue of langues.split(',')) for (const n of numeros.split(',').map(Number)) {
      const s = { ...SCENES[n], ...(process.env.SCENE ? JSON.parse(process.env.SCENE) : {}) }, ctx = await nav.newContext({ viewport: { width: JEU.l - 10, height: JEU.h - 10 }, deviceScaleFactor: FINESSE, hasTouch: true, isMobile: true, serviceWorkers: 'block', locale: { fr: 'fr-FR', en: 'en-US', es: 'es-ES' }[langue] }), p = await ctx.newPage(); p.setDefaultTimeout(240000);
      p.on('pageerror', (e) => console.log('ERREUR', e.message));
      // Ce qui est en route : on ne photographie que quand plus rien n'arrive.
      const enRoute = new Set(); let dernier = Date.now(); const fini = (r) => { if (enRoute.delete(r)) dernier = Date.now(); };
      p.on('request', (r) => { if (r.resourceType() !== 'media') { enRoute.add(r); dernier = Date.now(); } }); p.on('requestfinished', fini); p.on('requestfailed', fini);
      const calme = async () => { const debut = Date.now(); while (Date.now() - debut < 90000 && (enRoute.size || Date.now() - dernier < 3000)) await p.waitForTimeout(200); };
      // La même carte à chaque fois : le hasard de la page est tiré d'une graine.
      await p.addInitScript((graine) => { let a = graine * 7919; Math.random = () => { a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }, s.graine);
      await p.goto(`${base}/index.html?edition=magasin&langue=${langue}`);
      await p.evaluate(([civ, civAdverse, relief, climat]) => localStorage.setItem('aem.reglages', JSON.stringify({ civ, civAdverse, relief, climat, mode: 'classique' })), [s.civ || 'atlante', s.adverse || 'solarien', s.relief || 'cote', s.climat || 'prairie']);
      enRoute.clear();   // (ce que le rechargement abandonne ne finit jamais)
      await p.reload(); await p.waitForSelector('#btn-play'); await p.waitForTimeout(400);
      await p.evaluate(() => document.querySelector('#btn-play').click());
      await p.waitForFunction(() => window.__jeu); await p.waitForTimeout(900);
      // La scène posée reste figée (le jeu la dessine, sans l'avancer) le temps que ses images arrivent.
      const dit = await p.evaluate(mettreEnScene, s);
      await p.evaluate(() => { const w = window.__jeu.world; w.avancer = w.update; w.update = () => {}; });
      if (s.tour) { await p.evaluate(() => window.__jeu.basculerVue(true)); await p.evaluate(([az, el]) => { const t = window.__jeu.vue.tour; t.az = t.versAz = az; t.el = t.versEl = el; }, s.tour); }
      const t0 = Date.now(); await p.waitForTimeout(1500); await calme();
      // Les planches des troupes à l'image : on attend qu'elles soient toutes là.
      const etat = () => p.evaluate(async () => (await import('./js/sprites.js')).etatModeles3d());
      for (let e = await etat(), i = 0; ['chargement', 'attente'].includes(e.etat) && i < 300; i++) { await p.waitForTimeout(1000); e = await etat(); if (process.env.BAVARD && i % 10 === 0) console.log(JSON.stringify(e)); }
      if (process.env.BAVARD) console.log(JSON.stringify(await etat()));
      await calme();
      if (process.env.BAVARD) console.log(langue, n, 'images là en', Math.round((Date.now() - t0) / 1000), 's ; encore en route :', enRoute.size);
      // Puis la partie avance à la main de quelques secondes : les gestes sont en cours, et chaque image est entière.
      await p.evaluate((duree) => { const g = window.__jeu, w = g.world; w.update = w.avancer; g.running = false; g.accumulator = 0; for (let i = 0; i < duree * 30; i++) { g.accumulator += 1 / 30; while (g.accumulator >= 0.05) { w.update(0.05); g.accumulator -= 0.05; } if (i < duree * 30 - 40 || (i % 3 && i < duree * 30 - 4)) continue; w.lisser(g.accumulator / 0.05); g.renderer.sousPas = g.accumulator; g.renderer.render(i % 3 ? 1 / 30 : 0.1); w.delisser(); } g.ui.update(0.1); g.renderer.drawMinimap(); }, s.avance || 3);
      provisoire.set('/_jeu.png', await p.screenshot());
      provisoire.set('/_planche.html', planche(lireTitres(langue)[n - 1], '/_jeu.png', FONDS[n - 1]));
      await p.setViewportSize({ width: L, height: H }); await p.goto(`${base}/_planche.html`); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(150);
      const f = path.join(SORTIE, `${langue}-${n}.jpg`);
      await p.screenshot({ path: f, type: 'jpeg', quality: 92 });
      console.log(path.basename(f), JSON.stringify(dit));
      await ctx.close();
    }
  } finally { await nav.close(); serveur.close(); }
}
