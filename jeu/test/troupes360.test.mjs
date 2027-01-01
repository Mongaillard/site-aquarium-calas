// Les troupes animées de la vue à 360° (js/troupes360.js) dans un vrai navigateur (Playwright + Chromium). Le guerrier et le bélier
// des Boréens y sont des mannequins (test/mannequin.mjs), faits ici : l'essai sait exactement ce qu'il doit voir, quels que soient les
// modèles déjà livrés. Puis chaque vrai modèle du registre est comparé, en taille, à l'image dressée qu'il remplace.
//
// Lancement : node jeu/test/troupes360.test.mjs   (nécessite playwright)
//   VRAIS=0 : sans les vrais modèles ; VRAIS=nor-guerrier,belier : ceux-là seulement ; SHOT_DIR=… : des photos ;
//   MODELES=<dossier> : les troupes que l'atelier vient d'y écrire, avant de les poser dans assets/vue360.

import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium, devices } from 'playwright';
import { mannequinDe } from './mannequin.mjs';
import { CIVILISATIONS } from '../js/config.js';

const JEU = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), PORT = +(process.env.PORT || 8143), PHOTOS = process.env.SHOT_DIR || null;
const GENRES = { html: 'text/html; charset=utf-8', js: 'text/javascript', css: 'text/css', json: 'application/json', webp: 'image/webp', png: 'image/png', woff2: 'font/woff2' };
let echecs = 0;
const check = (quoi, ok, detail = '') => { console.log(`[${ok ? '  ok  ' : ' FAIL '}] ${quoi}${detail ? ` — ${detail}` : ''}`); if (!ok) echecs++; };

// Le registre servi : les mannequins à la place du guerrier et du bélier ; les autres troupes n'ont encore aucun modèle.
const lire = (f) => JSON.parse(fs.readFileSync(path.join(JEU, f))), DEPOT = process.env.MODELES ? path.resolve(process.env.MODELES) : path.join(JEU, 'assets/vue360');
const vrai = lire('assets/vue360/modeles.json'); for (const [n, r] of Object.entries(JSON.parse(fs.readFileSync(path.join(DEPOT, 'modeles.json'))))) if (r.troupe) vrai[n] = r;
const registre = { ...vrai }, livrees = Object.keys(vrai).filter((n) => vrai[n].troupe);
const demandes = [], faux = new Map(), hauteurs = {}, clips = {};
let mannequins = true;
for (const n of livrees) delete registre[n];
// Un peuple en préparation n'a pas encore donné ses troupes au jeu : ses modèles attendent, comparés à leurs planches par troupes360.test.js.
const enAtelier = (n) => [['samourai', 'sam-'], ['ocelan', 'jun-']].some(([civ, debut]) => CIVILISATIONS[civ].enPreparation && n.startsWith(debut));
for (const nom of ['nor-guerrier', 'nor-belier']) {
  const fiche = lire(`assets/troupes/${nom}.json`), m = mannequinDe(fiche, { loin: true });
  registre[nom] = { ...m.ligne, image: nom }; hauteurs[nom] = m.ligne.max[1]; clips[nom] = fiche.clips;
  for (const [s, f] of [['.bin', m.forme], ['-gestes.bin', m.gestes], ['.webp', m.image]]) faux.set(nom + s, f);
}
let barriere = null, leve = null;   // tant qu'elle est là, aucun modèle de troupe n'arrive
const fermer = () => { barriere = new Promise((ok) => { leve = ok; }); };
const serveur = http.createServer(async (q, r) => {
  const chemin = decodeURIComponent(q.url.split('?')[0]), f = path.join(JEU, chemin.replace(/\/$/, '/index.html')), modele = chemin.match(/^\/assets\/vue360\/(.+)$/)?.[1];
  r.setHeader('content-type', GENRES[f.split('.').pop()] || 'application/octet-stream');
  if (modele === 'modeles.json') return r.end(JSON.stringify(mannequins ? registre : vrai));
  if (mannequins && faux.has(modele)) { demandes.push(modele); await barriere; return r.end(faux.get(modele)); }
  const depose = modele && path.join(DEPOT, modele);
  if (!mannequins && depose && depose.startsWith(DEPOT) && fs.existsSync(depose)) return fs.createReadStream(depose).pipe(r);
  if (!f.startsWith(JEU) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.statusCode = 404; return r.end(); }
  fs.createReadStream(f).pipe(r);
}).listen(PORT);
const navigateur = await chromium.launch({ args: ['--enable-unsafe-swiftshader', '--use-angle=swiftshader', '--ignore-gpu-blocklist'] });
const erreurs = [];

/** Une partie des Boréens, carte découverte, sur un pré dégagé, sans autre troupe que celles de l'essai. */
async function partie(finesse = 1) {
  const contexte = await navigateur.newContext({ ...devices['Pixel 7'], deviceScaleFactor: finesse, locale: 'fr-FR', serviceWorkers: 'block' }), page = await contexte.newPage();
  page.on('pageerror', (e) => erreurs.push(`pageerror : ${e.message}`));
  page.on('console', (m) => { if ((m.type() === 'error' || /THREE|INVALID_/.test(m.text())) && !(page.panne && /Context Lost|WEBGL_lose_context/.test(m.text()))) erreurs.push(m.text().slice(0, 300)); });
  await page.goto(`http://127.0.0.1:${PORT}/index.html`); await page.waitForSelector('#btn-play');
  await page.evaluate(() => { document.querySelector('#civ-options [data-civ="boreen"]').click(); document.querySelector('#btn-play').click(); });
  await page.waitForFunction(() => window.__jeu, null, { timeout: 60000 });
  await page.waitForTimeout(500);
  await page.evaluate(async () => {
    const g = window.__jeu, w = g.world, m = w.map, h = w.buildings.find((b) => b.playerIndex === 0 && b.type === 'towncenter'), { spriteDe } = await import('./js/sprites.js');
    w.updateFog = () => {}; w.fog.explored.fill(1); w.fog.visible.fill(1); w.fog.dirty = true; w.ais = [];
    let mieux = null;
    for (let y = 3; y < m.h - 10; y++) for (let x = 3; x < m.w - 12; x++) {
      let libre = true; for (let j = 0; j < 8 && libre; j++) for (let i = 0; i < 9; i++) if (m.isBlocked(x + i, y + j) || m.terrain[(y + j) * m.w + x + i] === 4) { libre = false; break; }
      const d = Math.hypot(x + 4.5 - h.x / 32, y + 4 - h.y / 32); if (libre && (!mieux || d < mieux.d)) mieux = { x: (x + 4.5) * 32, y: (y + 4) * 32, d };
    }
    w.units = []; w.players[1].civ = 'boreen'; w.unitsById?.clear?.();
    g.camera.centerOn(mieux.x, mieux.y); g.camera.zoom = 1.6;
    const dors = (ms) => new Promise((ok) => setTimeout(ok, ms)), E = window.E = { x: mieux.x, y: mieux.y, dors, spriteDe };
    /** Attend que ce soit vrai, l'image continuant d'avancer. */
    E.attendre = async (vrai, ms = 40000) => { const t = performance.now(); while (!vrai() && performance.now() - t < ms) await dors(40); return !!vrai(); };
    E.planches = (type, camp = 0) => E.attendre(() => { const s = spriteDe(type, w.players[camp].civ); return s && !s.attente && s.def.clips.repos; });
    /** Un soldat de plus, qui respire au même instant que tous ceux qu'on a fait venir ainsi (render.js décale chacun d'après son numéro) : on compare deux corps, pas deux poses. */
    E.soldat = (camp, x, y) => { for (;;) { const u = w.spawnUnit(camp, 'militia', x, y); if (u.id % 7 === 0) return u; w.units = w.units.filter((v) => v !== u); } };
    /** Fige la partie : l'essai compose lui-même chaque image, d'un pas de temps choisi, et n'en peint que ce qu'il regarde (`seuls`). */
    E.figer = async () => {
      const { vue: v } = g, { vignette } = v; g.running = false; E.images = new Set(); E.peindre = v.gl.render;
      v.vignette = function (source, clip, k, ...suite) { const r = vignette.call(this, source, clip, k, ...suite); E.images.add(source(Number.isInteger(k) ? clip : clip.virage)); return r; };
      await dors(250);
    };
    E.image = (dt = 0, tout = false) => { const { vue: v } = g; w.time += dt; v.gl.render = tout ? E.peindre : () => {}; try { g.renderer.render(dt); } finally { v.gl.render = E.peindre; } };
    /** Laisse passer `t` secondes, en images d'un soixantième. */
    E.passer = (t) => { for (let i = Math.round(t * 60); i > 0; i--) E.image(1 / 60); };
    /** Ces choses-là seules, sur fond noir, telles que l'œil les verrait : `{ d, W, H }`, une ligne de points après l'autre, de bas en haut. */
    E.seuls = (garder) => {
      const { vue: v } = g, gl = v.gl.getContext(), { width: W, height: H } = v.gl.domElement, vus = v.scene.children.map((o) => o.visible), d = new Uint8Array(W * H * 4), fond = v.scene.background;
      v.scene.children.forEach((o, i) => { o.visible = vus[i] && garder(o); }); v.scene.background = null;
      v.gl.setClearColor(0, 0); v.gl.render(v.scene, v.oeil); gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, d);
      v.scene.children.forEach((o, i) => { o.visible = vus[i]; }); v.scene.background = fond;
      return { d, W, H };
    };
    E.corps = (nom) => { const t = g.vue.troupeaux.get(nom); return E.seuls((o) => !!t && (o === t.pres.objet || o === t.loin?.objet)); };
    /** Les images dressées des troupes (les plantes et les herbes le sont aussi : on ne prend que les leurs). */
    E.dressees = () => { const { lots } = g.vue, L = new Set([...E.images].flatMap((s) => { const l = lots.get(s); return l ? [l.objet, lots.get(l.cleDuDessus)?.objet] : []; })); return E.seuls((o) => L.has(o)); };
    /** La boîte de ce qui est peint, et combien de points. */
    E.boite = ({ d, W, H }) => { let x0 = W, x1 = -1, y0 = H, y1 = -1, n = 0; for (let i = 0; i < W * H; i++) if (d[4 * i] + d[4 * i + 1] + d[4 * i + 2] > 12) { const x = i % W, y = (i / W) | 0; n++; if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; } return { x0, x1, y0, y1, l: x1 - x0 + 1, h: y1 - y0 + 1, n }; };
    /** Sa clarté moyenne, de 0 à 255. */
    E.clarte = ({ d }) => { let s = 0, n = 0; for (let i = 0; i < d.length; i += 4) { const c = d[i] + d[i + 1] + d[i + 2]; if (c > 12) { s += c; n++; } } return n ? s / n / 3 : 0; };
    /** De combien la troupe a changé d'une image à l'autre : 0, pas du tout ; 1, tout son corps, du noir au blanc. */
    E.ecart = (a, b) => { let n = 0, c = 0; for (let i = 0; i < a.d.length; i += 4) { const p = a.d[i] + a.d[i + 1] + a.d[i + 2], q = b.d[i] + b.d[i + 1] + b.d[i + 2]; if (p < 13 && q < 13) continue; c++; n += Math.abs(a.d[i] - b.d[i]) + Math.abs(a.d[i + 1] - b.d[i + 1]) + Math.abs(a.d[i + 2] - b.d[i + 2]); } return c ? n / c / 765 : 0; };
    /** Combien de points de chaque couleur : bleu franc, rouge franc, vert (de jade), clair (le devant du mannequin), sombre (son dos). */
    E.couleurs = ({ d, W }, de = 0, a_ = W) => { const r = { bleu: 0, rouge: 0, vert: 0, clair: 0, sombre: 0, n: 0 }; for (let i = 0; i < d.length; i += 4) { const [a, b, c] = [d[i], d[i + 1], d[i + 2]], x = (i >> 2) % W; if (a + b + c < 13 || x < de || x >= a_) continue; r.n++; if (c > 1.8 * a && c > 1.6 * b) r.bleu++; else if (a > 2.2 * b && a > 2.2 * c) r.rouge++; else if (b > 1.35 * a && b > 1.1 * c) r.vert++; else if (b > 1.45 * c && a > 1.45 * c && a + b > 190) r.clair++; else if (a > 1.25 * b && b > 1.2 * c && a < 110) r.sombre++; } return r; };
  });
  return { contexte, page };
}
const ouvrir = (page) => page.evaluate(() => { const t = performance.now(); return window.__jeu.basculerVue(true).then(() => window.E.attendre(() => window.__jeu.camera.tour, 90000)).then(() => performance.now() - t); });

try {
  const { page, contexte } = await partie();
  const photo = (nom) => (PHOTOS ? page.screenshot({ path: `${PHOTOS}/troupes360-${nom}.png` }) : null);

  console.log('\n--- Le modèle arrive après la vue ---');
  fermer();
  await page.evaluate(() => { const { x, y } = window.E, w = window.__jeu.world; window.U = window.E.soldat(0, x, y); window.U.facing = Math.PI / 2; });
  await page.evaluate(() => window.E.planches('militia'));
  await ouvrir(page);
  const avant = await page.evaluate(async () => { const { E } = window, v = window.__jeu.vue; await E.dors(400); await E.figer(); E.image(); return { corps: v.troupeaux.has('nor-guerrier'), image: E.boite(E.dressees()) }; });
  check('la vue s’ouvre sans attendre les troupes : celle dont le modèle est en route garde son image', !avant.corps && avant.image.n > 150, JSON.stringify(avant));
  leve(); barriere = null;
  const passage = await page.evaluate(async () => {
    const { E } = window, g = window.__jeu, v = g.vue, f = v.formes.get('nor-guerrier'), L = [];
    await E.attendre(() => f.pret);
    for (let i = 0; i < 30; i++) { E.image(1 / 60); const c = E.boite(E.corps('nor-guerrier')).n, d = E.boite(E.dressees()).n; L.push([c, d]); }
    return L;
  });
  const vus = passage.map(([c, d]) => Math.max(c, d));
  check('arrivé, il remplace l’image sans que la troupe disparaisse un instant', Math.min(...vus) > 0.75 * avant.image.n * 0.6 && passage.at(-1)[0] > 150 && passage.at(-1)[1] === 0 && passage.some(([c, d]) => c > 0 && d > 0), passage.map((p) => p.join('/')).join(' '));

  console.log('\n--- Tourner autour ---');
  const tour = await page.evaluate(async () => {
    const { E } = window, g = window.__jeu, v = g.vue, t = v.tour, R = { volume: [], image: [], face: [], dos: [], hauts: [] }, { troupe } = v;
    window.U.facing = Math.PI / 2; g.camera.zoom = 2.1; g.camera.centerOn(window.U.x, window.U.y);
    // (Toujours le même instant de sa respiration : la hache qu'il balance change la silhouette d'un ou deux points.)
    g.renderer.horloge = 100; E.passer(0.5);
    for (const genre of ['volume', 'image']) {
      v.troupe = genre === 'image' ? () => null : troupe;
      let avant = null;
      for (let i = 0; i <= 180; i++) {
        t.az = i * Math.PI / 90; t.el = 0.74; t.versAz = t.az; t.versEl = t.el;
        E.image(); const im = genre === 'volume' ? E.corps('nor-guerrier') : E.dressees();
        if (genre === 'image') { window.U._vue360.avant = null; }
        if (avant) R[genre].push(+E.ecart(avant, im).toFixed(4)); avant = im;
        if (genre === 'volume') { const c = E.couleurs(im); R.face.push(c.clair); R.dos.push(c.sombre); R.hauts.push(E.boite(im).h);  }
      }
      window.U._vue360 = null; if (window.U._os) window.U._os.quittee = null;
    }
    v.troupe = troupe; t.az = t.versAz = 0; g.camera.zoom = 1.6; return R;
  });
  const pire = Math.max(...tour.volume), pireImage = Math.max(...tour.image), moyen = tour.volume.reduce((a, b) => a + b) / tour.volume.length, coins = (l) => [0, 45, 90, 135, 180].map((i) => l[i]);
  check('la caméra fait le tour, de 2° en 2° : la troupe tourne continûment, sans aucun saut', pire < 2.2 * moyen && pire < 0.3 * pireImage, `elle change de ${(100 * moyen).toFixed(1)} % à chaque pas, de ${(100 * pire).toFixed(1)} % au pire ; son image dressée sautait de ${(100 * pireImage).toFixed(0)} %`);
  check('on la voit de face, de dos, puis de nouveau de face', tour.face[0] > 60 && tour.face[90] < 0.35 * tour.face[0] && tour.dos[90] > 60 && tour.dos[0] < 0.2 * tour.dos[90] && Math.abs(tour.face[180] - tour.face[0]) < 4, JSON.stringify({ face: coins(tour.face), dos: coins(tour.dos) }));
  check('… toujours de la même hauteur', Math.max(...tour.hauts) - Math.min(...tour.hauts) <= 0.07 * tour.hauts[0], `${JSON.stringify(coins(tour.hauts))}, de ${Math.min(...tour.hauts)} à ${Math.max(...tour.hauts)}`);
  await photo('tour');

  const pivot = await page.evaluate(() => {
    const { E, U } = window, L = [], caps = [];
    U.facing = Math.PI / 2; E.passer(0.5); let avant = E.corps('nor-guerrier');
    U.facing = -Math.PI / 4; for (let i = 0; i < 50; i++) { const c = U._vue3d.cap; E.image(1 / 60); const im = E.corps('nor-guerrier'); L.push(E.ecart(avant, im)); caps.push(Math.abs(Math.atan2(Math.sin(U._vue3d.cap - c), Math.cos(U._vue3d.cap - c)))); avant = im; }
    return { pire: Math.max(...L), fin: L.at(-1), cap: U._vue3d.cap, vite: Math.max(...caps) * 60 };
  });
  check('elle change de cap : elle pivote, vite mais d’un seul mouvement, jusqu’au bon', pivot.pire < 0.16 && pivot.fin < 0.02 && Math.abs(pivot.cap + Math.PI / 4) < 0.02 && pivot.vite < 11.5, JSON.stringify(pivot));

  console.log('\n--- La taille ---');
  // Un corps de tant de mètres, à l'échelle des planches (25,65 points du monde par mètre de l'atelier, troupes réduites à 0,64) : où
  // sont son sommet et ses pieds à l'écran, d'après la seule caméra ?
  const taille = await page.evaluate((haut) => {
    const { E, U } = window, g = window.__jeu, v = g.vue, R = [], M = 25.65 * 0.64; U.facing = Math.PI / 2; E.passer(0.4);
    for (const el of [0.5, 0.698, 1]) {
      v.tour.el = v.tour.versEl = el; E.image(); const b = E.boite(E.corps('nor-guerrier')), H = v.gl.domElement.height;
      const y = (z, h) => v.tour.versEcran(U.x, U.y + z * haut * M, h * haut * M).y;
      R.push({ el, tete: H - 1 - b.y1, voulue: Math.min(y(-0.065, 1), y(0.065, 1)), pied: H - b.y0, voulu: Math.max(y(0.05, 0), y(-0.05, 0)) });
    }
    v.tour.el = v.tour.versEl = 0.74; return R;
  }, hauteurs['nor-guerrier']);
  check('la troupe a la taille que lui donne l’atelier, les pieds au sol, sous tous les angles', taille.every((t) => Math.abs(t.tete - t.voulue) < 2 && Math.abs(t.pied - t.voulu) < 2), taille.map((t) => `${t.el} : ${t.tete}/${t.voulue.toFixed(1)} → ${t.pied}/${t.voulu.toFixed(1)}`).join(' ; '));

  console.log('\n--- Les deux camps ---');
  const camps = await page.evaluate(async () => {
    const { E, U } = window, g = window.__jeu, v = g.vue, w = g.world, B = window.B = E.soldat(1, U.x + 60, U.y); U.facing = B.facing = Math.PI / 2;
    E.passer(0.3); const calls = v.troupeaux.size, im = E.corps('nor-guerrier'), x = Math.round((v.tour.versEcran(U.x, U.y).x + v.tour.versEcran(B.x, B.y).x) / 2);
    const moi = E.couleurs(im, 0, x), autre = E.couleurs(im, x);
    await E.planches('militia', 1); v.troupe = () => null; U._vue360 = B._vue360 = null; E.image(); const plat = E.dressees(), a = E.couleurs(plat, 0, x), b = E.couleurs(plat, x); delete v.troupe; U._vue360 = B._vue360 = null;
    return { moi, autre, plats: [a, b], calls };
  });
  check('la tunique du joueur est bleue, celle d’en face rouge — le reste du corps, pareil', camps.moi.bleu > 100 && !camps.moi.rouge && camps.autre.rouge > 100 && !camps.autre.bleu && Math.abs(camps.moi.bleu - camps.autre.rouge) < 0.12 * camps.moi.bleu && Math.abs(camps.moi.clair - camps.autre.clair) < 0.12 * camps.moi.clair, JSON.stringify(camps));
  check('… comme sur leurs images dressées', camps.plats[0].bleu > 3 * camps.plats[0].rouge && camps.plats[1].rouge > 3 * camps.plats[1].bleu);
  await page.evaluate(() => window.E.image(0, true)); await photo('camps');

  console.log('\n--- Les gestes ---');
  const gestes = await page.evaluate(async (C) => {
    const { E, U, B } = window, g = window.__jeu, v = g.vue, w = g.world, R = {}, t = v.troupeaux.get('nor-guerrier'), dit = () => [U._os.clip.nom, U._os.part], suite = (n, faire, dt = 1 / 60) => {
      const L = []; let avant = E.corps('nor-guerrier'); for (let i = 0; i < n; i++) { faire?.(i); E.image(dt); const im = E.corps('nor-guerrier'); L.push([...dit(), E.ecart(avant, im)]); avant = im; } return L;
    };
    B.x += 9000;   // (hors du cadre)
    U.state = 'idle'; U.facing = 0; E.passer(1);
    R.repos = suite(20);
    // En marche : la distance parcourue fait avancer le pas, une foulée par cycle.
    const x0 = U.x; suite(40, () => { U.x += 0.6; }); const d0 = U._distance, p0 = U._os.part; let tours = 0, avant = p0;
    R.marche = suite(60, () => { U.x += 0.6; }); for (const [, p] of R.marche) { if (p < avant - 0.5) tours++; avant = p; }
    R.foulee = (U._distance - d0) / (tours + U._os.part - p0); U.x = x0;
    E.passer(0.6); R.retour = dit()[0];
    // Un coup : U frappe B, revenu à sa portée.
    B.x = U.x + 26; B.y = U.y; U.state = 'attack'; U.target = B; E.passer(0.4); const dps = U.def.attackSpeed || 2; U.attackCooldown = dps;
    R.attaque = suite(Math.round(dps * 0.5 * 60), () => { U.attackCooldown = Math.max(0, U.attackCooldown - 1 / 60); });
    U.state = 'idle'; U.target = null; U.attackCooldown = 0; B.x += 9000; E.passer(0.6);
    U.lastHitAt = w.time; R.touche = suite(18); E.passer(0.5);
    // Et la mort : le corps tombe de là où il était, tourné comme il l'était.
    U.facing = 0.35; E.passer(0.6); const cap = U._vue3d.cap; let im = E.corps('nor-guerrier'); w.killEntity(U, null); E.image(1 / 60); const premier = E.corps('nor-guerrier'), fx = w.effects.find((e) => e.kind === 'cadavre') || w.ossements.tas[0], c = v.tombes.get(fx);
    R.mort = { saut: E.ecart(im, premier), cap: Math.abs(c.cap - cap), clip: c.e.clip.nom, debout: E.boite(premier) }; E.image(0, true);
    const vieillir = (s) => { for (let i = 0; i < s * 60; i++) { fx.life -= 1 / 60; E.image(1 / 60); } };
    vieillir(0.5); R.mort.part1 = c.e.part; vieillir(1); R.mort.part2 = c.e.part; R.mort.aTerre = E.boite(E.corps('nor-guerrier'));
    fx.life = 0.5; E.image(1 / 60); R.mort.efface = E.boite(E.corps('nor-guerrier')).n; w.effects = w.effects.filter((e) => e !== fx); E.image(1 / 60); R.mort.parti = E.boite(E.corps('nor-guerrier')).n;
    return R;
  });
  const noms = (l) => [...new Set(l.map(([n]) => n))].join(), pas = (l) => Math.max(...l.map(([, , e]) => e)), croit = (l) => l.every(([, p], i) => !i || p >= l[i - 1][1]);
  check('au repos, elle respire', noms(gestes.repos) === 'repos' && gestes.repos[0][1] !== gestes.repos.at(-1)[1] && pas(gestes.repos) < 0.03, `${pas(gestes.repos).toFixed(3)}`);
  const cycle = clips['nor-guerrier'].marche.cycle * 0.64;
  check('elle marche au rythme de la distance : une foulée de la planche par cycle, ses pieds ne glissent pas', noms(gestes.marche) === 'marche' && Math.abs(gestes.foulee / cycle - 1) < 0.02, `${gestes.foulee.toFixed(2)} pour ${cycle.toFixed(2)}`);
  check('arrêtée, elle revient au repos', gestes.retour === 'repos');
  check('elle frappe : le geste entier, d’un trait', noms(gestes.attaque).startsWith('attaque') && croit(gestes.attaque.filter(([n]) => n === 'attaque')) && pas(gestes.attaque) < 0.2, `${noms(gestes.attaque)}, au plus ${pas(gestes.attaque).toFixed(3)} d’une image à l’autre`);
  check('touchée, elle accuse le coup', gestes.touche[2][0] === 'touche' && pas(gestes.touche) < 0.2, `${pas(gestes.touche).toFixed(3)}`);
  const m = gestes.mort;
  check('elle tombe d’où elle était, tournée comme elle l’était, et reste à terre', m.clip === 'mort' && m.saut < 0.15 && m.cap < 0.01 && m.part1 > 0.2 && m.part1 < 0.7 && m.part2 === 1 && m.aTerre.h < 0.75 * m.debout.h, JSON.stringify(m));
  check('… puis s’efface', m.efface > 0 && m.efface < 0.6 * m.aTerre.n && m.parti === 0, `${m.aTerre.n} → ${m.efface} → ${m.parti} points`);

  console.log('\n--- Le reste de la partie ---');
  const reste = await page.evaluate(async () => {
    const { E, B } = window, g = window.__jeu, v = g.vue, w = g.world, R = {}, gl = v.gl; const { x, y } = window.E; w.units = []; g.camera.centerOn(x, y);
    // Un engin de siège, et une troupe sans modèle.
    const ram = w.spawnUnit(0, 'ram', x - 50, y), arc = w.spawnUnit(0, 'archer', x + 50, y); ram.facing = arc.facing = 0.4;
    await E.planches('ram'); await E.planches('archer'); E.image(); await E.attendre(() => { E.image(1 / 60); return v.troupeaux.has('nor-belier'); });
    E.passer(0.6); R.belier = { n: E.boite(E.corps('nor-belier')).n, cap: ram._vue3d.cap }; R.archer = E.boite(E.dressees()).n; R.demande = v.formes.has('nor-archere');
    R.belierMarche = (() => { for (let i = 0; i < 30; i++) { ram.x += 0.5; E.image(1 / 60); } return ram._os.clip.nom; })();
    // Le doigt, au milieu de son corps, sous plusieurs angles.
    const A = w.spawnUnit(0, 'militia', x, y + 30); E.passer(0.3); R.doigt = [];
    for (const [az, el] of [[0, 0.74], [2.1, 0.5], [-1.2, 1.1]]) { v.tour.az = v.tour.versAz = az; v.tour.el = v.tour.versEl = el; E.image(); const p = v.tour.versEcran(A.x, A.y, 14); R.doigt.push(v.viser(p.x, p.y).quoi === A); }
    // Sa barre de vie : juste au-dessus de sa tête, que l'on regarde de haut ou au ras du sol. (Sans les arbres de la carte, tirée au sort : au
    // ras du sol, l'un d'eux, quatre cases devant, la cache — à raison, et l'essai tombait de temps en temps. Derrière un arbre, elle se tait.)
    A.hp = A.maxHp * 0.6; w.units = [A]; R.barre = []; const arbre = { type: 'wood' }; w.map.resourceAt = () => arbre; R.derriere = v.enVue(A.x / 32, A.y / 32, 0.9); w.map.resourceAt = () => null; R.decouvert = v.enVue(A.x / 32, A.y / 32, 0.9);
    for (const el of [0.45, 0.74, 1.15]) {
      v.tour.az = v.tour.versAz = 0; v.tour.el = v.tour.versEl = el; E.image(1 / 60); const b = E.boite(E.corps('nor-guerrier')), H = gl.domElement.height, p = v.tour.versEcran(A.x, A.y);
      const cx = Math.round(p.x) - 30, d = v.ctx.getImageData(cx, 0, 60, H).data; let haut = H, bas = -1; for (let i = 0; i < 60 * H; i++) if (Math.abs(d[4 * i] - 99) + Math.abs(d[4 * i + 1] - 195) + Math.abs(d[4 * i + 2] - 99) < 12) { const yy = (i / 60) | 0; haut = Math.min(haut, yy); bas = Math.max(bas, yy); }
      R.barre.push({ el, haut, bas, tete: H - 1 - b.y1 });
    }
    A.hp = A.maxHp; delete w.map.resourceAt;
    // Cachée par le brouillard ; sortant de terre.
    v.tour.el = v.tour.versEl = 0.74; const M = w.spawnUnit(1, 'militia', x + 60, y + 30); E.passer(0.3); R.vus = v.troupeaux.get('nor-guerrier').nombre;
    const { visible } = w.fog, plein = visible.slice(); visible.fill(0); E.image(1 / 60); R.caches = v.troupeaux.get('nor-guerrier').nombre; visible.set(plein);
    M.dead = true; const { sousTerre } = g.renderer; g.renderer.sousTerre = () => 16; w.units = [A]; E.image(1 / 60); const r = v.troupeaux.get('nor-guerrier'); R.enfouie = (r.loin && r.loin.objet.visible ? r.loin : r.pres).lieu.array[1]; delete g.renderer.sousTerre; if (g.renderer.sousTerre !== sousTerre) R.enfouie = NaN;
    // De loin, sa version légère — la même silhouette.
    const zoom = g.camera.zoom, au = (z, leger) => { g.camera.zoom = z; v.deLoin = () => leger; w.units = [A]; E.image(1 / 60); const b = E.boite(E.corps('nor-guerrier')); return [r.loin.objet.visible, b.h, b.l]; }; R.loin = [au(1, false), au(1, true)]; delete v.deLoin; E.image(1 / 60); R.seuil = r.loin.objet.visible; g.camera.zoom = zoom;
    // Une armée : toujours un seul dessin par sorte.
    const compter = () => { E.image(1 / 60, true); return gl.info.render.calls; }; const seul = compter();
    for (let i = 0; i < 120; i++) w.spawnUnit(0, 'militia', x - 90 + (i % 15) * 12, y - 40 + Math.floor(i / 15) * 12); compter(); R.dessins = [seul, compter()]; R.armee = r.nombre;
    return R;
  });
  check('un engin de siège passe par le même chemin', reste.belier.n > 200 && reste.belierMarche === 'marche', JSON.stringify(reste.belier));
  check('une troupe sans modèle garde son image, sans rien demander au réseau', reste.archer > 100 && !reste.demande && !demandes.some((d) => /archere/.test(d)), `${reste.archer} points`);
  check('le doigt posé sur elle la désigne, sous tous les angles', reste.doigt.every(Boolean), JSON.stringify(reste.doigt));
  check('sa barre de vie est juste au-dessus de sa tête, vue de haut ou du ras du sol', reste.barre.every((b) => b.bas < b.tete + 3 && b.bas > b.tete - 14), JSON.stringify(reste.barre));
  check('… et elle se tait derrière un arbre', reste.decouvert && !reste.derriere);
  check('cachée par le brouillard, on ne la voit pas ; les nôtres, toujours', reste.vus === 2 && reste.caches === 1, `${reste.vus} → ${reste.caches}`);
  check('celle qui sort de terre y est enfoncée d’autant', Math.abs(reste.enfouie + 0.5) < 1e-6, `${reste.enfouie}`);
  check('de loin, sa version légère prend le relais, sans changer sa silhouette', !reste.loin[0][0] && reste.loin[1][0] && reste.seuil && Math.abs(reste.loin[0][1] - reste.loin[1][1]) <= 1 && Math.abs(reste.loin[0][2] - reste.loin[1][2]) <= 1, JSON.stringify(reste.loin));
  check('cent vingt de plus : pas un dessin de plus', reste.armee >= 121 && reste.dessins[1] <= reste.dessins[0] + 1, `${reste.armee} troupes, ${reste.dessins.join(' → ')} dessins`);
  await page.evaluate(() => window.E.image(0, true)); await photo('armee');

  const memoire = await page.evaluate(async () => {
    const { E } = window, g = window.__jeu, v = g.vue, w = g.world, info = v.gl.info.memory, avant = { ...info };
    w.units = []; w.effects = []; for (const b of w.buildings) b.queue.length = 0; E.image(1 / 60, true); g.renderer.horloge += 20; E.image(0); v.rangerTroupes(); const tot = v.troupeaux.size;
    g.renderer.horloge += 40; E.image(0); v.rangerTroupes(); const apres = { ...info }, restent = [...v.troupeaux.keys()].filter((n) => /^nor-/.test(n));
    const u = w.spawnUnit(0, 'militia', E.x, E.y); E.image(1 / 60); const image = E.boite(E.dressees()).n; await E.attendre(() => { E.image(1 / 60); return v.troupeaux.has('nor-guerrier'); }); E.passer(0.5);
    return { avant, tot, apres, restent, image, corps: E.boite(E.corps('nor-guerrier')).n, u: !!u };
  });
  check('plus personne de cette sorte en vie : au bout d’un moment son modèle rend sa mémoire', memoire.tot >= 2 && !memoire.restent.length && memoire.apres.textures <= memoire.avant.textures - 6, JSON.stringify(memoire));
  check('… et revient avec la suivante, l’image faisant le lien', memoire.image > 100 && memoire.corps > 150);
  await contexte.close();

  console.log('\n--- Une teinture, une panne de la carte graphique ---');
  const deux = await partie(), p2 = deux.page;
  await p2.evaluate(async () => { const { E } = window, g = window.__jeu, w = g.world; g.renderer.teinture = 'jade'; const u = window.U = w.spawnUnit(0, 'militia', E.x - 30, E.y), b = window.B = w.spawnUnit(1, 'militia', E.x + 30, E.y); u.facing = b.facing = -Math.PI / 2; u.hp = u.maxHp = b.hp = b.maxHp = 1e6; w.update = () => {}; await E.planches('militia'); });
  await ouvrir(p2);
  const teint = await p2.evaluate(async () => {
    const { E } = window, v = window.__jeu.vue; await E.attendre(() => v.troupeaux.has('nor-guerrier') && !v.tour.enMouvement); await E.figer(); E.passer(0.4);
    const im = E.corps('nor-guerrier'), x = Math.round(im.W / 2);
    return { moi: E.couleurs(im, 0, x), autre: E.couleurs(im, x) };
  });
  check('teint de jade, l’acier du joueur verdit ; son étoffe reste bleue, et l’adversaire n’en a rien', teint.moi.bleu > 100 && teint.moi.vert > 60 && teint.autre.rouge > 100 && !teint.autre.vert, JSON.stringify(teint));
  await p2.evaluate(() => { window.__jeu.vue.dessiner(0); }); if (PHOTOS) await p2.screenshot({ path: `${PHOTOS}/troupes360-jade.png` });
  p2.panne = true;   // (three.js dit que sa carte est perdue : c'est voulu)
  const panne = await p2.evaluate(async () => {
    const { E } = window, g = window.__jeu, vieille = g.vue; g.running = true; vieille.gl.getContext().getExtension('WEBGL_lose_context').loseContext(); await E.attendre(() => !g.vue, 8000); const quittee = !g.vue && !g.camera.tour;
    await E.dors(300); if (!g.camera.tour && !g.vueEnRoute) await g.basculerVue(true); await E.attendre(() => g.vue && g.camera.tour, 60000);
    g.renderer.render(1 / 60); await E.attendre(() => { g.renderer.render(1 / 60); return g.vue.troupeaux.has('nor-guerrier'); }); g.renderer.render(1 / 60);
    return { quittee, neuve: g.vue !== vieille, corps: g.vue.troupeaux.get('nor-guerrier')?.nombre };
  });
  check('la carte graphique perdue, puis retrouvée : les troupes reviennent en volume', panne.quittee && panne.neuve && panne.corps === 2, JSON.stringify(panne));
  await deux.contexte.close();

  const voulues = process.env.VRAIS === '0' ? [] : livrees.filter((n) => !enAtelier(n)).filter((n) => !process.env.VRAIS || process.env.VRAIS.split(',').includes(n));
  const attente = livrees.filter(enAtelier);
  console.log(`\n--- Les vrais modèles, à côté de leurs images (${voulues.length}${attente.length ? ` ; ${attente.length} d’un peuple en préparation, que le jeu ne sait pas encore appeler` : ''}) ---`);
  // (Une page neuve tous les seize modèles : à cinquante d'affilée, elle finissait par manquer de mémoire.)
  for (let lot = 0; lot < voulues.length; lot += 16) {
    mannequins = false;
    const trois = await partie(2), p3 = trois.page;
    await ouvrir(p3);
    await p3.evaluate(async (noms) => {
      const { E } = window, g = window.__jeu, { nomDeTroupe } = await import('./js/sprites.js'), { CIVILISATIONS, TAILLE_TROUPES, UNIT_TYPES } = await import('./js/config.js');
      await E.attendre(() => !g.vue.tour.enMouvement); await E.figer(); E.qui = {}; E.metre = TAILLE_TROUPES * 25.65 / 32;
      for (const civ of Object.keys(CIVILISATIONS)) for (const type of Object.keys(UNIT_TYPES)) if (!UNIT_TYPES[type].naval && noms.includes(nomDeTroupe(type, civ))) E.qui[nomDeTroupe(type, civ)] ||= [type, civ];
    }, voulues);
    for (const nom of voulues.slice(lot, lot + 16)) {
      const vu = await p3.evaluate(async (nom) => {
        const { E } = window, g = window.__jeu, v = g.vue, w = g.world, [type, civ] = E.qui[nom] || []; if (!type) return null;
        w.players[0].civ = civ; w.units = []; const u = w.spawnUnit(0, type, E.x, E.y); g.camera.centerOn(u.x, u.y); g.camera.zoom = 2.1; v.tour.az = v.tour.versAz = 0; v.tour.el = v.tour.versEl = 40 * Math.PI / 180;   // (l'atelier rend ses planches de 40° de haut)
        await E.planches(type); E.image(); if (!await E.attendre(() => { E.image(1 / 60); return v.troupeaux.has(nom); })) return null;
        const R = []; v.deLoin = () => false;
        for (const k of [0, 1, 2, 3, 4]) {   // (celles que l'atelier a dessinées ; les trois autres n'en sont que le reflet)
          u.facing = Math.PI / 2 - k * Math.PI / 4; u._vue3d = null; u._os = null; u._vue360 = null; E.image(0); const vrai = E.corps(nom), c = E.boite(vrai);
          v.deLoin = () => true; E.image(0); const e = E.boite(E.corps(nom)); v.deLoin = () => false;   // (sa version légère, s'il en a une)
          v.troupe = () => null; u._vue360 = null; E.image(0); const plat = E.dressees(), d = E.boite(plat); delete v.troupe;
          // Une image dressée est plate ; un corps a sa tête plus près de l'œil que ses pieds, et la perspective l'y grandit, comme elle grandit un toit : cette part-là n'est pas un écart de taille.
          const { r: q } = v, x = u.x / 32, z = u.y / 32, D = Math.hypot(x - q.px, q.py, z - q.pz), m = v.registre[nom], h = m.max[1] * m.echelle * E.metre, F = D / (D - h * q.py / D);
          R.push({ k, F, clarte: E.clarte(vrai) / E.clarte(plat), corps: [c.l, c.h], image: [d.l, d.h], leger: [e.l, e.h] });
        }
        return R;
      }, nom);
      const parts = (vu || []).map(({ corps: c, image: i, F }) => [c[1] / i[1], c[0] / i[0], F]), pareil = (vu || []).every(({ corps: c, leger: l }) => Math.abs(l[1] / c[1] - 1) < 0.03 && Math.abs(l[0] / c[0] - 1) < 0.04), moyenne = (n) => parts.reduce((t, q) => t + q[n], 0) / parts.length;
      check(`${nom} : la taille de son image dressée, de près comme de loin`, parts.length === 5 && moyenne(0) > 0.96 && moyenne(0) < moyenne(2) + 0.03 && Math.abs(moyenne(1) - 1) < 0.06 && parts.every(([h, , F]) => h > 0.93 && h < F + 0.06) && pareil, vu ? `hauteur ×${moyenne(0).toFixed(3)}, largeur ×${moyenne(1).toFixed(3)} (${parts.map(([h, l]) => `${h.toFixed(3)}/${l.toFixed(3)}`).join(' ')}), dont la perspective ×${moyenne(2).toFixed(3)}${pareil ? '' : ` ; sa version légère n’a pas la même silhouette : ${vu.map(({ corps: c, leger: l }) => `${(l[1] / c[1]).toFixed(2)}/${(l[0] / c[0]).toFixed(2)}`).join(' ')}`}` : 'son modèle n’arrive pas');
      const clarte = (vu || []).reduce((t, q) => t + q.clarte, 0) / parts.length;
      check(`${nom} : … et sa clarté`, Math.abs(clarte - 1) < 0.15, `×${clarte.toFixed(2)}${Math.abs(clarte - 1) < 0.15 ? '' : ` : la lumière de son image est à multiplier par ${(1 / clarte).toFixed(2)} à l’atelier`}`);
      // Qui vole passe au-dessus des toits : le plafond qui cache la tête d'une troupe sous un auvent ne le concerne pas.
      const survol = await p3.evaluate(async (nom) => {
        const { E } = window, g = window.__jeu, v = g.vue, w = g.world, [type, civ] = E.qui[nom] || []; if (!type || !w.players[0].civ) return null;
        const h = w.buildings.find((b) => b.playerIndex === 0 && b.type === 'towncenter'), R = {}; w.players[0].civ = civ; w.units = [];
        const u = w.spawnUnit(0, type, h.x, h.y); if (!u.def.vole) return null; u.x = h.x; u.y = h.y;   // (le jeu l'avait fait naître à côté, sur l'herbe)
        v.deLoin = () => false; u.facing = 0; g.camera.centerOn(h.x, h.y - 60); g.camera.zoom = 1.2; E.passer(3); R.haut = u._vol.h;
        R.toit = v.plafond(u.x / 32, u.y / 32); R.corps = E.boite(E.corps(nom)).n; v.plafond = () => Infinity; E.image(0); R.libre = E.boite(E.corps(nom)).n; delete v.plafond;
        v.troupe = () => null; u._vue360 = null; E.image(0); R.image = E.boite(E.dressees()).n; v.plafond = () => Infinity; E.image(0); R.imageLibre = E.boite(E.dressees()).n; delete v.plafond; delete v.troupe; delete v.deLoin;
        return R;
      }, nom);
      if (survol) check(`${nom} : il vole au-dessus d’un toit sans y disparaître`, survol.toit < survol.haut + 1 && survol.libre > 400 && survol.corps === survol.libre && survol.imageLibre > 400 && survol.image === survol.imageLibre, JSON.stringify(survol));
    }
    await trois.contexte.close();
  }
  check('aucune erreur en route', erreurs.length === 0, [...new Set(erreurs)].slice(0, 4).join(' | '));
} catch (e) { check('le test va jusqu’au bout', false, e.message.slice(0, 600)); } finally { leve?.(); await navigateur.close(); serveur.close(); }
console.log(echecs ? `\n❌ ${echecs} échec(s)` : '\n✅ Les troupes sont en volume, à leur taille, à leurs couleurs');
process.exit(echecs ? 1 : 0);
