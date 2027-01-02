// La page hébergée d'un seul tenant (outils/artefact.mjs), telle qu'un visiteur la reçoit (Playwright + Chromium). Le
// 29/12/2026, les amis à qui le joueur avait envoyé le lien n'avaient ni vue à 360° ni troupes animées : la page publique ne
// transmet pas les `.bin` aux visiteurs. Ici le serveur ne rend que les genres de fichiers qu'ils reçoivent, et refuse le reste.
//
// Lancement : node jeu/test/artefact.test.mjs   (nécessite playwright et ffmpeg ; COPIE=<dossier déjà préparé> pour aller plus vite)

import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import http from 'node:http';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium, devices } from 'playwright';

const JEU = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), PORT = +(process.env.PORT || 8161), PHOTOS = process.env.SHOT_DIR || null;
const COPIE = process.env.COPIE || fs.mkdtempSync(path.join(os.tmpdir(), 'copie-hebergee-'));
if (!process.env.COPIE) execFileSync(process.execPath, [path.join(JEU, 'outils/artefact.mjs'), COPIE], { stdio: 'inherit' });
const GENRES = { html: 'text/html; charset=utf-8', js: 'text/javascript', css: 'text/css', json: 'application/json', webp: 'image/webp', png: 'image/png', woff2: 'font/woff2', mp4: 'video/mp4' };
let echecs = 0;
const check = (quoi, ok, detail = '') => { console.log(`[${ok ? '  ok  ' : ' FAIL '}] ${quoi}${detail ? ` — ${detail}` : ''}`); if (!ok) echecs++; };

const tous = fs.readdirSync(COPIE, { recursive: true }).filter((f) => fs.statSync(path.join(COPIE, f)).isFile() && f !== 'envois.json');
check('rien dans la page qu’un visiteur ne puisse recevoir', tous.every((f) => GENRES[f.split('.').pop()]), tous.filter((f) => !GENRES[f.split('.').pop()]).slice(0, 5).join(' '));
const illisibles = tous.filter((f) => f.endsWith('.json')).flatMap((f) => [...fs.readFileSync(path.join(COPIE, f), 'utf8').matchAll(/data:([^;"]+);/g)].filter((m) => !['image/webp', 'audio/wav', 'audio/mpeg'].includes(m[1])).map((m) => `${f} ${m[1]}`));
check('… ni rien que le contrôle d’une page ouverte à tous ne sache lire (pas d’AVIF : elle ne s’ouvrirait plus chez personne d’autre)', !illisibles.length, [...new Set(illisibles)].slice(0, 5).join(' ; '));
const pese = tous.reduce((s, f) => s + fs.statSync(path.join(COPIE, f)).size, 0) / 2 ** 20;
check('elle tient dans une version (512 fichiers, 256 Mio)', tous.length <= 512 && pese <= 256, `${tous.length} fichiers, ${pese.toFixed(1)} Mio`);
{ // Les planches des troupes : des images entières (en-tête compris), et l'étoffe du camp qui se rend de son gris.
  const { rendreEtoffe } = await import('../js/modele3d.js'), { vuesDe } = await import('../js/album.js'), ratees = [], albums = {};
  const lu = (f) => fs.readFileSync(path.join(COPIE, f)), fiches = JSON.parse(lu('assets/troupes/fiches.json')), OU = JSON.parse(/const OU = (\{.*?\}), ouverts/.exec(lu('js/paquets.js').toString())[1]);
  const vue = (f) => { const [album, i] = Array.isArray(OU[f]) ? OU[f] : []; return album && Buffer.from((albums[album] ||= vuesDe(new Uint8Array(lu(album))))[i]); };
  let teintes = 0;
  for (const [f, { etoffe, clips, ombre, ombreFois = 1 }] of Object.entries(fiches)) {
    const aPart = (g) => f.replace(/\.json$/, `-${g}.webp`);
    for (const g of Object.keys(clips)) {
      const o = vue(aPart(g));
      if (!o) { ratees.push(`${f} ${g} : absente`); continue; }
      if (o.toString('latin1', 0, 4) !== 'RIFF' || o.readUInt32LE(4) + 8 !== o.length || o.toString('latin1', 8, 12) !== 'WEBP') ratees.push(`${f} ${g}`);
    }
    if (ombre) {   // l'ombre, rendue à sa taille, couvre toutes ses places
      const o = vue(aPart('ombre')), n = o.readUInt32LE(21), taille = [1 + (n & 0x3fff), 1 + ((n >>> 14) & 0x3fff)].map((v) => v * ombreFois);
      const places = Object.values(clips).filter((c) => c.ombre).map((c) => [Math.max(...c.ombre.colonnes.map((k) => k.x + k.l)), c.ombre.y + c.ombre.h * c.images]), [l, h] = [0, 1].map((i) => Math.max(...places.map((q) => q[i])));
      if (o.toString('latin1', 12, 16) !== 'VP8L' || taille[0] < l || taille[1] < h || taille[0] > l + ombreFois || taille[1] > h + ombreFois) ratees.push(`${f} : ombre ${taille.join(' × ')} pour ${l} × ${h}`);
    }
    if (etoffe) { teintes++; if (etoffe.length !== 256 || etoffe.some((c) => !(c >= 0 && c <= 0xffffff))) ratees.push(`${f} : étoffe`); }
  }
  check('les planches de chaque troupe sont entières', Object.keys(fiches).length > 60 && teintes > 50 && !ratees.length, `${Object.keys(fiches).length} fiches, ${teintes} avec étoffe ${ratees.slice(0, 4).join(' ; ')}`);
  const { ou } = JSON.parse(lu('assets/vue360/modeles.json')).paquets, siens = {};
  for (const [f, q] of Object.entries(ou)) (siens[q] ||= []).push(f);
  const bancals = Object.entries(siens).filter(([q, l]) => (q.endsWith('.webp') ? vuesDe(new Uint8Array(lu(`assets/vue360/${q}`))).length !== l.length : l.some((f) => !JSON.parse(lu(`assets/vue360/${q}`))[f])));
  check('les paquets de la vue à 360° ont tous leurs fichiers', Object.keys(siens).length > 40 && !bancals.length, `${Object.keys(siens).length} paquets ${bancals.map(([q]) => q).join(' ')}`);
  const p = [90, 90, 90, 254, 90, 90, 90, 255, 7, 7, 7, 0], table = Array(256).fill(0); table[90] = 0x1e78e6; rendreEtoffe(p, table);
  check('l’étoffe du camp reprend sa couleur, et rien d’autre', p.join() === '30,120,230,254,90,90,90,255,7,7,7,0', p.join());
}

/** `humeur(chemin)` : un code à rendre à la place du fichier, ou un débit en octets par seconde. */
const servir = (port, humeur) => new Promise((ok) => {
  const demandes = [];
  const s = http.createServer((q, r) => {
    const chemin = decodeURIComponent(q.url.split('?')[0]).replace(/\/$/, '/index.html'), f = path.join(COPIE, chemin), genre = GENRES[f.split('.').pop()];
    demandes.push(chemin);
    if (!f.startsWith(COPIE) || !fs.existsSync(f)) { r.statusCode = 404; r.end(); return; }
    const { code, debit } = genre ? humeur(chemin) || {} : { code: 403 };
    if (code) { r.statusCode = code; r.end(); return; }
    r.setHeader('content-type', genre);
    if (!debit) { fs.createReadStream(f).pipe(r); return; }
    const octets = fs.readFileSync(f); let i = 0;
    const suite = () => { if (r.destroyed) return; r.write(octets.subarray(i, i += debit / 10)); if (i < octets.length) setTimeout(suite, 100); else r.end(); };
    suite();
  }).listen(port, () => ok({ demandes, fermer: () => { s.closeAllConnections?.(); s.close(); } }));
});

const navigateur = await chromium.launch({ args: ['--enable-unsafe-swiftshader'] });
const visiteur = async (rang, humeur, preparer = null) => {
  const serveur = await servir(PORT + rang, humeur), contexte = await navigateur.newContext({ ...devices['iPhone 13'], locale: 'fr-FR', defaultBrowserType: undefined }), erreurs = [];
  if (preparer) await contexte.addInitScript(preparer);
  const ouvrir = async () => {
    const page = await contexte.newPage();
    page.on('pageerror', (e) => erreurs.push(e.message.slice(0, 200)));
    await page.goto(`http://127.0.0.1:${PORT + rang}/index.html`, { waitUntil: 'domcontentloaded' });
    await page.waitForFunction(() => document.querySelector('#civ-options [data-civ]'));
    return page;
  };
  return { serveur, erreurs, ouvrir, fermer: async () => { await contexte.close(); serveur.fermer(); } };
};
const ecran = (page) => page.evaluate(() => { const e = document.querySelector('#telechargement'); return e && { texte: e.querySelector('p').textContent, jauge: parseFloat(e.querySelector('i').style.width) || 0 }; });
const attendreEcran = (page) => page.waitForSelector('#telechargement', { timeout: 15000 });
// (Une partie qui dort depuis la visite d'avant : le bouton veut deux touchers pour l'effacer.)
const jouer = async (page) => {
  const toucher = () => page.evaluate(() => { const b = document.querySelector('#btn-play'); b.click(); if (b.classList.contains('arme')) b.click(); });
  await toucher(); await page.waitForFunction(() => window.__jeu?.world, null, { timeout: 40000 });
};
const volumes = (page) => page.evaluate(() => {
  const g = window.__jeu, v = g.vue; if (!v || !g.camera.tour) return null;
  const noms = [...v.objets.values()].map((o) => o.nom), attendus = g.world.buildings.filter((b) => b.playerIndex === 0 && !b.dead).map((b) => v.modeleDe(b).nom);
  return { attendus, plats: attendus.filter((n) => !noms.includes(n)), arbres: [...v.bois.values()].filter((f) => f.a).length };
});
const bon = (r) => !!r && r.attendus.length > 0 && !r.plats.length && r.arbres > 0;
const enVolume = async (page, s) => { let r = null; for (let i = 0; i < s * 4 && !bon(r); i++) { r = await volumes(page); await page.waitForTimeout(250); } return r; };
const passer360 = (page) => page.evaluate(() => { window.__jeu.basculerVue(true); });
const photo = (page, nom) => (PHOTOS ? page.screenshot({ path: `${PHOTOS}/artefact-${nom}.png` }) : null);

const premiereVisite = async () => {
  const v = await visiteur(0, () => null), page = await v.ouvrir();
  await attendreEcran(page); await page.waitForTimeout(600);
  const avant = await ecran(page), rien = v.serveur.demandes.filter((d) => /vue360\/paquet/.test(d)).length;
  check('première ouverture : on propose de télécharger, sans rien prendre d’office', /\d+ Mo/.test(avant.texte) && !rien, `${avant.texte} (${rien} paquets demandés)`);
  await photo(page, '1-propose');
  await page.click('#telechargement [data-oui]');
  await page.waitForFunction(() => !document.querySelector('#telechargement'), null, { timeout: 60000 });
  await jouer(page); await passer360(page);
  const r = await enVolume(page, 40);
  check('téléchargés : la vue à 360° s’ouvre sur de vrais modèles', bon(r), JSON.stringify(r));
  await page.waitForFunction(async () => { const e = (await import('./js/sprites.js')).spriteDe('villager', 'atlante'); return e?.pret && !e.attente; }, null, { timeout: 20000 }).then(() => check('les troupes animées arrivent aussi', true), () => check('les troupes animées arrivent aussi', false));
  const sons = await page.evaluate(async () => { const c = new OfflineAudioContext(1, 8, 44100), lire = async (f) => (await c.decodeAudioData(await (await fetch(f)).arrayBuffer())).duration; const { cheminDuSon, fichiersDeLaBanque } = await import('./js/sons.js').catch(() => import('./js/audio.js')); return Promise.all([...fichiersDeLaBanque()].slice(0, 4).map((n) => lire(cheminDuSon(n)))); }).catch((e) => String(e));
  check('… et les sons', Array.isArray(sons) && sons.length === 4 && sons.every((d) => d > 0.02), String(sons));
  await photo(page, '2-360'); await page.close();
  v.serveur.demandes.length = 0;
  const encore = await v.ouvrir(); await encore.waitForTimeout(3000);
  check('deuxième ouverture : plus rien n’est demandé au joueur', !(await ecran(encore)));
  await jouer(encore); await passer360(encore);
  const r2 = await enVolume(encore, 40), repris = v.serveur.demandes.filter((d) => /vue360\/paquet/.test(d));
  check('… et les modèles viennent du téléphone, pas du réseau', bon(r2) && !repris.length, `${JSON.stringify(r2)} ${repris.join(' ')}`);
  check('aucune erreur', !v.erreurs.length, v.erreurs[0] || '');
  await v.fermer();
};

// La base du navigateur refusée (navigation privée), et le réseau qui flanche au début.
const reseauQuiFlanche = async () => {
  let ferme = true;
  const v = await visiteur(1, (c) => (ferme && /vue360\/paquet/.test(c) ? { code: 503 } : null), () => { Object.defineProperty(window, 'indexedDB', { get() { throw new Error('refusée'); } }); }), page = await v.ouvrir();
  await attendreEcran(page); await page.click('#telechargement [data-oui]'); await page.waitForTimeout(1500);
  const pendant = await ecran(page);
  check('réseau coupé : l’écran le dit, et reste ouvert', !!pendant && /503/.test(pendant.texte), JSON.stringify(pendant));
  await photo(page, '3-interrompu');
  ferme = false;
  await page.waitForFunction(() => !document.querySelector('#telechargement'), null, { timeout: 60000 });
  v.serveur.demandes.length = 0;
  await jouer(page); await passer360(page);
  const r = await enVolume(page, 40), repris = v.serveur.demandes.filter((d) => /vue360\/paquet/.test(d));
  check('revenu, il reprend seul ; sans rangement, les modèles servent quand même', bon(r) && !repris.length && !v.erreurs.length, `${JSON.stringify(r)} ${repris.join(' ')} ${v.erreurs[0] || ''}`);
  await v.fermer();
};

// « Plus tard », puis la vue à 360° sur un réseau lent : sous le bouton, la barre se voit aussitôt et avance.
const plusTard = async () => {
  const v = await visiteur(2, (c) => (/vue360\/paquet/.test(c) ? { debit: 450000 } : null)), page = await v.ouvrir();
  await attendreEcran(page); await page.click('#telechargement [data-non]');
  check('« Plus tard » : on joue tout de suite', !(await ecran(page)));
  await jouer(page); await passer360(page); await page.waitForTimeout(400);
  const part = () => page.evaluate(() => { const b = document.querySelector('#btn-360'); return b.classList.contains('attente') ? parseFloat(b.style.getPropertyValue('--part')) : -1; });
  const place = await page.evaluate(() => { const c = getComputedStyle(document.querySelector('#btn-360'), '::after'); return ['left', 'right', 'bottom', 'height'].map((x) => parseFloat(c[x])); });
  const debut = await part(); await photo(page, '4-barre'); await page.waitForTimeout(2000); const suite = await part(); await photo(page, '5-barre-avance');
  check('… à l’intérieur du cadre, pas dans son coin échancré', place[0] >= 6 && place[1] >= 6 && place[2] >= 5 && place[3] >= 5, place.join(' '));
  check('la barre sous « 360° » se voit dès l’appui, puis avance', debut >= 5 && suite > debut, `${debut} % puis ${suite} %`);
  const r = await enVolume(page, 60);
  check('… et la vue s’ouvre sur de vrais modèles', bon(r) && !v.erreurs.length, `${JSON.stringify(r)} ${v.erreurs[0] || ''}`);
  await v.fermer();
};

// Le menu « Construire » d'un peuple dont les images sont réunies en album : chacune se montre, sans passer par une adresse qui n'existe pas
// (l'iPhone y mettait un point d'interrogation) ni reprendre l'album entier autant de fois qu'il y a d'images.
const menuConstruire = async () => {
  const v = await visiteur(3, (c) => (/paquet-morts/.test(c) ? { debit: 1500000 } : null)), page = await v.ouvrir();
  await attendreEcran(page); await page.click('#telechargement [data-non]');
  await page.evaluate(() => { document.querySelector('#civ-options [data-civ="mort"]').click(); });
  await jouer(page); await page.waitForTimeout(4000); v.serveur.demandes.length = 0;
  await page.evaluate(() => { window.__jeu.openBuildMenu(); });
  const etat = () => page.evaluate(() => [...document.querySelectorAll('#build-list img, .bb-carte img')].map((i) => (i.complete && i.naturalWidth > 1 ? 1 : i.complete && !i.naturalWidth ? -1 : 0)));
  const aussitot = await etat(); await page.waitForTimeout(3000); const apres = await etat(); await photo(page, '6-construire');
  const albums = v.serveur.demandes.filter((d) => /paquet-morts/.test(d));
  check('« Construire » : toutes les images des bâtiments sont là, jamais de point d’interrogation', apres.length > 12 && apres.every((e) => e === 1) && !aussitot.includes(-1), `${aussitot.join('')} puis ${apres.join('')}`);
  check('… et l’album n’est pas repris pour chacune', albums.length <= 1 && !v.erreurs.length, `${albums.length} albums ${v.erreurs[0] || ''}`);   // (l'adresse qui n'existe pas peut partir, aussitôt annulée : cela ne se voit pas)
  await v.fermer();
};

// Le portrait de ce qu'on touche sort d'un album lui aussi : le nôtre, celui d'un ennemi repeint à sa couleur ; et le panneau redessiné ne le fait pas clignoter.
const portraits = async () => {
  const v = await visiteur(4, () => null), page = await v.ouvrir();
  await attendreEcran(page); await page.click('#telechargement [data-non]'); await jouer(page); await page.waitForTimeout(2500);
  const r = await page.evaluate(async () => {
    const g = window.__jeu, w = g.world, pause = (ms) => new Promise((ok) => setTimeout(ok, ms)), image = () => new Promise((ok) => requestAnimationFrame(() => ok()));
    const nous = w.units.find((u) => u.playerIndex === 0 && u.type === 'villager'), eux = w.units.find((u) => u.playerIndex === 1 && u.type === 'villager');
    const etat = () => { const e = document.querySelector('.portrait img, .portrait canvas'); return !e ? 'rien' : e.tagName === 'CANVAS' ? `toile ${e.width}` : e.complete && e.naturalWidth > 1 ? 'image' : 'vide'; };
    g.setSelection([nous]); await pause(1500); const premier = etat(), suite = [];
    for (let i = 0; i < 12; i++) { g.ui.refreshSelection(true); await image(); suite.push(etat()); }
    g.setSelection([eux]); await pause(1500); const ennemi = etat(); g.setSelection([]);
    return { premier, suite: [...new Set(suite)].join(), ennemi };
  });
  await photo(page, '7-portrait');
  check('le portrait de ce qu’on touche sort de son album', r.premier === 'image', r.premier);
  check('… il ne clignote pas quand le panneau se redessine', r.suite === 'image', r.suite);
  check('… celui d’un ennemi est repeint à sa couleur', /^toile \d{2,}$/.test(r.ennemi) && !v.erreurs.length, `${r.ennemi} ${v.erreurs[0] || ''}`);
  await v.fermer();
};

if (process.env.SEUL) { const essai = { premiereVisite, reseauQuiFlanche, plusTard, menuConstruire, portraits }[process.env.SEUL]; try { await essai(); } finally { await navigateur.close(); } process.exit(echecs ? 1 : 0); }
try { await Promise.all([premiereVisite(), reseauQuiFlanche()]); await Promise.all([plusTard(), menuConstruire()]); await portraits(); } finally { await navigateur.close(); if (!process.env.COPIE) fs.rmSync(COPIE, { recursive: true, force: true }); }
console.log(echecs ? `\n${echecs} échec(s).` : '\nTout est bon.');
process.exit(echecs ? 1 : 0);
