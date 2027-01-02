// Le service worker (sw.js) : pendant une partie, rien ne se télécharge d'avance ; une mise à jour ne reprend que ce qui a
// changé ; ce qui est gardé n'est pas redemandé. Ici un faux navigateur : des réserves, un réseau qui compte, un verrou.
// Lancement : node test/hors-ligne.test.js

import fs from 'node:fs';
import vm from 'node:vm';

let failures = 0;
function check(label, condition, detail = '') {
  if (!condition) failures++;
  console.log(`[${condition ? '  ok  ' : ' FAIL '}] ${label}${detail ? ' — ' + detail : ''}`);
}

const SOURCE = fs.readFileSync(new URL('../sw.js', import.meta.url), 'utf8'), RACINE = 'https://jeu.test/';
const nomDe = (f) => new URL(typeof f === 'string' ? f : f.url, RACINE).href;
const version = /const CACHE = '([^']+)'/.exec(SOURCE)[1], peuples = /const PEUPLES = '([^']+)'/.exec(SOURCE)[1];
const listeDe = (nom) => [...SOURCE.slice(SOURCE.indexOf(`const ${nom} = [`), SOURCE.indexOf('\n];', SOURCE.indexOf(`const ${nom} = [`))).matchAll(/'(\.\/[^']*)'/g)].map((m) => m[1]);
const ASSETS = listeDe('ASSETS'), PLUS_TARD = listeDe('PLUS_TARD');

/** Un téléphone : ses réserves, son réseau, et si l'on y joue. `marque(f)` : la version du fichier chez l'hébergeur. */
function telephone({ marque = () => 'a', reserves = new Map(), manque = null } = {}) {
  const t = { reserves, demandes: [], joue: false, ecoute: {}, marque, manque, surDemande: null, active: false };
  const reponse = (etag, status = 200) => ({ status, ok: status === 200, type: 'basic', etag, headers: { get: (n) => (n === 'etag' ? etag : null) }, clone() { return this; } });
  const reserve = (nom) => { if (!reserves.has(nom)) reserves.set(nom, new Map()); const m = reserves.get(nom); return {
    match: async (f) => m.get(nomDe(f)), put: async (f, r) => { m.set(nomDe(f), r); },
    add: async (f) => { const r = await chercher(f); if (!r.ok) throw new Error(f); m.set(nomDe(f), r); } }; };
  const chercher = async (f, options = {}) => {
    const nom = nomDe(f), marqueLa = t.marque(nom), m = options.headers?.['If-None-Match'];
    await new Promise((ok) => setImmediate(ok));
    if (t.manque === nom) { t.demandes.push([nom, 404]); return reponse(null, 404); }
    t.demandes.push([nom, m === marqueLa ? 304 : 200]); t.surDemande?.();
    return m === marqueLa ? reponse(marqueLa, 304) : reponse(marqueLa);
  };
  const self = { location: { href: `${RACINE}sw.js` }, clients: { claim: async () => {} }, skipWaiting: async () => { t.active = true; },
    navigator: { locks: { query: async () => ({ held: t.joue ? [{ name: 'aem-partie' }] : [{ name: 'autre' }], pending: [] }) } }, addEventListener: (n, f) => { t.ecoute[n] = f; } };
  const caches = { open: async (n) => reserve(n), keys: async () => [...reserves.keys()], delete: async (n) => reserves.delete(n),
    match: async (f) => { for (const m of reserves.values()) { const r = m.get(nomDe(f)); if (r) return r; } return undefined; } };
  vm.runInNewContext(SOURCE, { self, caches, fetch: chercher, URL, console, setTimeout: (f) => setTimeout(f, 2), Promise });
  t.evenement = (nom, plus = {}) => { let attente = Promise.resolve(); t.ecoute[nom]({ waitUntil: (p) => { attente = p; }, respondWith: (p) => { attente = p; }, ...plus }); return attente; };
  return t;
}

console.log('— Première visite —');
const t = telephone();
await t.evenement('install');
check('tout ce qu’il faut pour jouer est gardé', t.active && ASSETS.every((f) => t.reserves.get(version).has(nomDe(f))), `${t.demandes.length} fichiers`);
t.demandes.length = 0;
const lue = await t.evenement('fetch', { request: { method: 'GET', url: nomDe(ASSETS[10]) } });
check('un fichier gardé est servi sans rien demander au réseau', lue.ok && t.demandes.length === 0);

console.log('\n— Les troupes des autres peuples —');
t.joue = true;
await t.evenement('message', { data: 'plus-tard' });
check('pendant une partie, aucune n’est téléchargée', t.demandes.length === 0);
t.joue = false; t.surDemande = () => { if (t.demandes.length === 40) t.joue = true; };
await t.evenement('message', { data: 'plus-tard' });
check('une partie commence : on s’arrête là', t.demandes.length === 40, `${t.demandes.length} sur ${PLUS_TARD.length}`);
t.joue = false; t.surDemande = null;
await t.evenement('message', { data: 'plus-tard' });
check('au retour à l’accueil, on reprend où l’on en était', t.demandes.length === PLUS_TARD.length && PLUS_TARD.every((f) => t.reserves.get(peuples).has(nomDe(f))), `${t.demandes.length} demandes en tout`);

console.log('\n— Une nouvelle version —');
const ancienne = new Map([['aem-avant', new Map(t.reserves.get(version))], [peuples, t.reserves.get(peuples)]]), change = new Set(ASSETS.slice(20, 25).map(nomDe));
const n = telephone({ reserves: ancienne, marque: (f) => (change.has(f) ? 'b' : 'a') });
n.joue = true;
const pose = n.evenement('install');
await new Promise((ok) => setTimeout(ok, 60));
check('elle attend la fin de la partie', n.demandes.length === 0 && !n.active);
n.joue = false; await pose;
check('seul ce qui a changé est téléchargé', n.demandes.filter(([, s]) => s === 200).length === 5, `${n.demandes.length} questions, ${n.demandes.filter(([, s]) => s === 200).length} fichiers`);
check('… et la réserve est complète, à jour', n.active && ASSETS.every((f) => n.reserves.get(version).get(nomDe(f))?.etag === (change.has(nomDe(f)) ? 'b' : 'a')));
await n.evenement('activate');
check('l’ancienne réserve est rendue, celle des peuples reste', !n.reserves.has('aem-avant') && n.reserves.has(peuples));

console.log('\n— Un fichier manque —');
const m = telephone({ reserves: new Map([['aem-avant', new Map(t.reserves.get(version))]]), marque: () => 'c', manque: nomDe(ASSETS[30]) });
const echec = await m.evenement('install').then(() => false, () => true);
check('la version d’avant reste en place', echec && !m.active && m.reserves.get('aem-avant').size === t.reserves.get(version).size);

const main = fs.readFileSync(new URL('../js/main.js', import.meta.url), 'utf8');
check('la page tient le verrou le temps d’une partie, et le rend en la quittant', /locks\.request\('aem-partie'/.test(main) && /this\.running = false;\s*this\.rendreLeReseau\?\.\(\)/.test(main));

console.log(failures ? `\n${failures} échec(s).` : '\nTout est bon.');
process.exit(failures ? 1 : 0);
