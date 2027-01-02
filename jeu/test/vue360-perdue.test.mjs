// La vue à 360° quand le téléphone lâche en route (Playwright + Chromium) : la carte graphique refuse la première toile, ou
// l'efface pendant la préparation (iPhone débordé). Le jeu s'y reprend une fois de lui-même ; s'il n'y a vraiment rien à
// faire, il le dit, et la partie continue dans la vue classique.
//
// Lancement : node jeu/test/vue360-perdue.test.mjs   (nécessite playwright)

import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium, devices } from 'playwright';

const JEU = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const PORT = +(process.env.PORT || 8139);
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

/** Une partie où les toiles 3D de la vue, dans l'ordre où elles sont demandées, tournent mal : « refus », « perte » ou rien. */
async function jouer(pannes) {
  const contexte = await navigateur.newContext({ ...devices['Pixel 7'], deviceScaleFactor: 1, locale: 'fr-FR' }), page = await contexte.newPage();
  const erreurs = []; page.on('pageerror', (e) => erreurs.push(e.message));
  await page.addInitScript((liste) => {
    const vrai = HTMLCanvasElement.prototype.getContext; window.__toiles = 0;
    HTMLCanvasElement.prototype.getContext = function getContext(genre, ...reste) {
      if (!/webgl/.test(genre) || !this.classList.contains('vue360')) return vrai.call(this, genre, ...reste);
      if (this.__vue === undefined) this.__vue = window.__toiles++;
      const panne = liste[Math.min(this.__vue, liste.length - 1)];
      if (panne === 'refus') return null;
      const gl = vrai.call(this, genre, ...reste);
      if (panne === 'perte' && !this.__perdue) { this.__perdue = true; setTimeout(() => gl.getExtension('WEBGL_lose_context').loseContext(), 60); }
      return gl;
    };
  }, pannes);
  await page.goto(`http://127.0.0.1:${PORT}/index.html`);
  await page.waitForSelector('#btn-play'); await page.evaluate(() => document.querySelector('#btn-play').click());
  await page.waitForFunction(() => window.__jeu, null, { timeout: 30000 }); await page.waitForTimeout(800);
  const vu = await page.evaluate(async () => {
    const g = window.__jeu, mots = [], dire = g.ui.toast.bind(g.ui); g.ui.toast = (m, ...r) => { mots.push(m); return dire(m, ...r); };
    const t = g.world.tick ?? g.world.time; await g.basculerVue(true); await new Promise((r) => setTimeout(r, 1500));
    return { ouverte: !!g.camera.tour, perdue: !!(g.vue && g.vue.gl.getContext().isContextLost()), toiles: window.__toiles, restees: document.querySelectorAll('canvas.vue360').length, enRoute: !!g.vueEnRoute, avance: (g.world.tick ?? g.world.time) > t, mots };
  });
  await contexte.close(); return { ...vu, erreurs };
}
try {
  const [refusee, effacee, jamais] = await Promise.all([jouer(['refus', '']), jouer(['perte', '']), jouer(['refus'])]);
  check('la première toile 3D refusée, la vue s’ouvre au second essai', refusee.ouverte && !refusee.perdue && refusee.toiles === 2 && !refusee.erreurs.length, JSON.stringify(refusee));
  check('la toile effacée pendant la préparation, la vue s’ouvre au second essai, pas sur une image noire', effacee.ouverte && !effacee.perdue && effacee.toiles === 2 && !effacee.erreurs.length, JSON.stringify(effacee));
  check('rien des essais manqués ne reste dans la page', refusee.restees === 2 && effacee.restees === 2, `${refusee.restees}, ${effacee.restees}`);
  check('sans 3D du tout : le jeu le dit une fois, et la partie continue en vue classique', !jamais.ouverte && !jamais.enRoute && !jamais.restees && jamais.avance && jamais.toiles === 2 && jamais.mots.filter((m) => /n’a pas pu s’ouvrir/.test(m)).length === 1, JSON.stringify(jamais));
} catch (e) { check('le test va jusqu’au bout', false, e.message.slice(0, 400)); } finally { await navigateur.close(); serveur.close(); }
console.log(echecs ? `\n❌ ${echecs} échec(s)` : '\n✅ La vue à 360° s’y reprend d’elle-même');
process.exit(echecs ? 1 : 0);
