// La vue à 360°, sans navigateur : la caméra (js/tour.js), les modèles livrés (assets/vue360) et ce qui les relit.
// Lancement : node jeu/test/tour.test.js
import fs from 'node:fs';
import path from 'node:path';
import zlib from 'node:zlib';
import { fileURLToPath } from 'node:url';
import { BUILDING_TYPES, UNIT_TYPES } from '../js/config.js';
import { degonfler, demeler, PAS_TOIT, toitsDe } from '../js/modele360.js';
import { tendre } from '../outils/tendre.mjs';
import { INCLINAISON, Tour } from '../js/tour.js';

const JEU = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const lire = (f) => fs.readFileSync(path.join(JEU, f), 'utf8');
let echecs = 0;
const check = (quoi, ok, detail = '') => { console.log(`[${ok ? '  OK  ' : ' FAIL '}] ${quoi}${detail ? ` — ${detail}` : ''}`); if (!ok) echecs++; };

console.log('\n--- La caméra ---');
const camera = () => ({ x: 1000, y: 900, zoom: 0.8, viewWidth: 390, viewHeight: 760 });
{
  let pire = 0;
  for (const az of [0, 1.1, -2.7]) for (const el of [0.45, INCLINAISON, 1.2]) {
    const t = new Tour(camera()); t.az = az; t.el = el;
    for (let i = 0; i < 40; i++) { const sx = 10 + (i * 97) % 370, sy = 320 + (i * 61) % 420, m = t.versMonde(sx, sy), e = t.versEcran(m.x, m.y); pire = Math.max(pire, Math.hypot(e.x - sx, e.y - sy)); }
  }
  check('un point de l’écran, passé au sol puis ramené à l’écran, retombe sur lui-même', pire < 1e-6, `${pire.toExponential(1)} px`);
  const t = new Tour(camera()); t.az = 0; t.el = INCLINAISON;
  const c = t.versEcran(1000, 900), est = t.versEcran(1100, 900), nord = t.versEcran(1000, 800);
  check('la caméra regarde le même point que la vue classique, l’est à droite, le nord en haut', Math.abs(c.x - 195) < 1e-6 && est.x > c.x && nord.y < c.y, JSON.stringify(c));
  check('au même zoom, les choses y ont la même taille', Math.abs((est.x - c.x) - 80) < 1, `${(est.x - c.x).toFixed(2)} px pour 100 px de carte à 0,8`);
  t.aller(Math.PI * 1.9); for (let i = 0; i < 400; i++) t.avancer(1 / 60);
  check('pour aller à un angle, elle prend le plus court chemin', Math.abs(t.az + Math.PI * 0.1) < 1e-3, t.az.toFixed(3));
}

console.log('\n--- Sous le doigt ---');
{
  const t = new Tour(camera()); t.az = 0.6; t.el = 0.6;
  const mur = { x0: 960, y0: 860, x1: 1056, y1: 956, haut: 70, quoi: 'mur' }, devant = { x: 1000, y: 1010, haut: 30, large: 10, quoi: 'devant' };
  const haut = t.versEcran(1008, 908, 60), q = t.viser(haut.x, haut.y, { murs: [mur] });
  check('le toit d’un bâtiment désigne le bâtiment, pas le sol derrière lui', q.quoi === 'mur' && q.x === 1008 && q.y === 908, JSON.stringify(q));
  const p = t.versEcran(1000, 1010, 15);
  check('une troupe se touche sur tout son corps', t.viser(p.x, p.y, { troupes: [devant], murs: [mur] }).quoi === 'devant');
  const az = t.az, loin = 200, cache = { x: 1008 - Math.sin(az) * loin, y: 908 - Math.cos(az) * loin, haut: 5, large: 8, quoi: 'cachée' }, k = t.versEcran(cache.x, cache.y, 2), v = t.viser(k.x, k.y, { troupes: [cache], murs: [{ ...mur, haut: 260 }] });
  check('une troupe cachée derrière un mur ne se touche pas à travers lui', v.quoi === 'mur', String(v.quoi));
}

console.log('\n--- Les toits vus du ciel ---');
{
  // Un auvent de 4 m sur 3, à 2 m du sol, qui descend jusqu'à 1 m devant ; et un muret, debout.
  const min = [-4, 0, -4], max = [4, 2, 4], P = [[-2, 2, -1], [2, 2, -1], [2, 1, 2], [-2, 1, 2], [3, 0, -3], [3, 2, -3], [3, 2, 3]], places = Uint16Array.from(P.flatMap((p) => [...p.map((v, i) => Math.round((v - min[i]) / (max[i] - min[i]) * 65535)), 0]));
  const t = toitsDe(places, [0, 1, 2, 0, 2, 3, 4, 5, 6], min, max), a = (x, z) => t.hauts[Math.floor((z - t.z) / PAS_TOIT) * t.w + Math.floor((x - t.x) / PAS_TOIT)];
  check('sous l’auvent, on lit la hauteur de sa toile, et elle suit sa pente', Math.abs(a(0, -0.8) - 1.93) < 0.08 && Math.abs(a(1, 1.5) - 1.17) < 0.08, `${a(0, -0.8).toFixed(2)} m, ${a(1, 1.5).toFixed(2)} m`);
  check('… rien autour, ni sur un mur vu par la tranche', a(-3, 0) === 0 && a(3, 0) === 0 && a(0, 3) === 0);
  check('la vue s’en sert pour toute troupe (sauf celle qui vole au-dessus), et n’en calcule qu’un par image', lire('js/vue360.js').split('this.toitDe(u, x, z, haut)').length === 3 && /toitDe\(u, x, z, haut\) \{ return this\.toits\.length && !\(u\.def\.vole && haut > 0\) \? this\.plafond\(x, z\) : Infinity; \}/.test(lire('js/vue360.js')) && /this\.toitFait === this\.image/.test(lire('js/vue360.js')));
}

console.log('\n--- La décompression de secours ---');
{
  // Un téléphone sans DecompressionStream (iOS 16.3 et avant) lit les mêmes modèles par la nôtre ; ici, contre celle de Node.
  const dossier = path.join(JEU, 'assets/vue360'), faux = fs.readdirSync(dossier).filter((f) => f.endsWith('.bin')).filter((f) => { const o = fs.readFileSync(path.join(dossier, f)); return Buffer.compare(zlib.inflateSync(o), Buffer.from(degonfler(new Uint8Array(o)))); });
  check('elle rend chaque modèle à l’octet près', !faux.length, faux.join(', '));
  const court = zlib.deflateSync(Buffer.from('au doigt et à l’œil '.repeat(400))), brut = Buffer.alloc(70000, 7), refuse = (o) => { try { degonfler(new Uint8Array(o)); return false; } catch { return true; } };
  check('… les blocs non comprimés aussi', !Buffer.compare(brut, Buffer.from(degonfler(new Uint8Array(zlib.deflateSync(brut, { level: 0 }))))));
  check('… et un fichier coupé court, ou qui n’en est pas un, est refusé', refuse(court.subarray(0, court.length >> 1)) && refuse(Buffer.from('<!doctype html>')));
}

console.log('\n--- Les modèles livrés ---');
const registre = JSON.parse(lire('assets/vue360/modeles.json')), source = lire('js/vue360.js');
{
  const table = (nom) => Object.fromEntries([...source.match(new RegExp(`const ${nom} = \\{([^}]*)\\}`))[1].matchAll(/(\w+): '([^']+)'/g)].map((m) => [m[1], m[2]]));
  const bati = table('MODELES'), navires = table('NAVIRES');
  check('chaque bâtiment du jeu a son modèle', Object.keys(BUILDING_TYPES).every((t) => bati[t] && registre[bati[t]]), Object.keys(BUILDING_TYPES).filter((t) => !registre[bati[t]]).join(', '));
  check('… et chez les Solariens le leur', Object.keys(BUILDING_TYPES).every((t) => registre[`solariens-${bati[t]}`]), Object.keys(BUILDING_TYPES).filter((t) => !registre[`solariens-${bati[t]}`]).join(', '));
  check('chaque navire a son modèle', Object.keys(UNIT_TYPES).filter((t) => UNIT_TYPES[t].naval).every((t) => registre[navires[t]]));
  const autres = ['cypres', 'sapin', 'olivier', 'parasol', 'saule', 'chene'].flatMap((e) => [`${e}-0`, `${e}-1`, `${e}-0-loin`, `${e}-1-loin`]).concat(['or-0', 'or-1', 'baies-0', 'baies-1'], ['champ', 'chantier-petit', 'chantier-grand'].flatMap((n) => [0, 1, 2].map((i) => `${n}-${i}`)));
  check('arbres, or, baies et chantiers ont les leurs', autres.every((n) => registre[n]), autres.filter((n) => !registre[n]).join(', '));
  let faux = [], poids = 0, lourd = 0, kit = 0;
  for (const [nom, r] of Object.entries(registre)) {
    const f = path.join(JEU, 'assets/vue360', `${nom}.bin`);
    try {
      const m = demeler(new Uint8Array(zlib.inflateSync(fs.readFileSync(f))), r), max = m.facettes.reduce((a, b) => Math.max(a, b), 0);
      if (max !== r.n - 1 || m.facettes.length !== r.i || (r.loin && (!m.legeres || m.legeres.some((v) => v >= r.n)))) faux.push(nom);
      if (!fs.existsSync(path.join(JEU, 'assets/vue360', `${r.image}.webp`)) || (r.ombre && !fs.existsSync(path.join(JEU, 'assets/vue360', `${nom}-ombre.webp`)))) faux.push(`${nom} (image)`);
      const p = ['.bin', '.webp', '-ombre.webp', '-loin.bin'].map((q) => path.join(JEU, 'assets/vue360', nom + q)).filter((g) => fs.existsSync(g)).reduce((t, g) => t + fs.statSync(g).size, 0);   // les vrais fichiers
      poids += nom.endsWith('-loin') ? 0 : p; if (r.pieces) kit = Math.max(kit, p); else lourd = Math.max(lourd, p);
    } catch (e) { faux.push(`${nom} : ${e.message}`); }
  }
  check(`les ${Object.keys(registre).length} modèles se relisent, image et ombre comprises`, faux.length === 0, faux.slice(0, 5).join(' | '));
  // Un rempart sort d'un seul modèle : toutes les pièces que js/remparts360.js peut demander y sont, de près comme de loin.
  const pieces = [0, 1, 2, 3].flatMap((e) => [0, ...(e ? [] : [1, 2])].flatMap((v) => [0, 1, 2, 3, 4, 5, 6, 7].map((d) => `bras${e}${v}-${d}`))).concat([0, 1, 2, 3, 4, 5, 6, 7].map((d) => `bout-${d}`),
    ['eo', 'ns', 'd1', 'd2'].flatMap((o) => [`porte0-${o}`, `porte2-${o}`, `porte3-${o}`, `vantail-${o}-g`, `vantail-${o}-d`]), ['joint', 'tourelle', 'tourPorte'].flatMap((n) => [0, 1, 2, 3].map((e) => n + e)), ['tour', 'piquets']);
  for (const kit of ['remparts', 'solariens-remparts', 'orques-remparts', 'mages-remparts', 'boreens-remparts', 'morts-remparts', 'samourais-remparts', 'ocelans-remparts']) {
    const r = registre[kit] || {}, dans = (t, n, max) => t && t[n] && t[n][1] > 0 && t[n][1] % 3 === 0 && t[n][0] + t[n][1] <= max;
    const manque = pieces.filter((n) => !dans(r.pieces, n, r.i) || !dans(r.loins, n, r.loin));
    check(`${kit} : les ${pieces.length} pièces y sont, de près et de loin`, manque.length === 0, manque.slice(0, 6).join(', '));
    const gonds = Object.values(r.gonds || {});
    check(`${kit} : les huit battants ont leurs gonds et s'ouvrent`, gonds.length === 8 && gonds.every(([x, z, , , a]) => Math.hypot(x, z) > 0.8 && Math.abs(a) > 1.5), JSON.stringify(r.gonds));
  }
  // (Huit peuples : une trentaine de mégaoctets chacun, bâtiments et troupes.)
  check('leur poids reste raisonnable', lourd < 1.7e6 && kit < 4.3e6 && poids < 235e6, `${(poids / 1e6).toFixed(1)} Mo en tout, ${(lourd / 1e6).toFixed(2)} Mo le plus lourd, ${(kit / 1e6).toFixed(2)} Mo tout un rempart`);
}

console.log('\n--- La même forme, plus courte (la page partagée) ---');
{
  // Un bâtiment, un rempart (ses pièces se prennent au numéro), une bête (ses os), un arbre (son feuillage) : relus de l'écriture tendue, ils sont les mêmes.
  const memes = (a, b, marge = 0) => !a === !b && (!a || (a.length === b.length && a.every((v, i) => Math.abs(v - b[i]) <= marge)));
  const facettes = (l) => { const s = []; for (let i = 0; l && i < l.length; i += 3) { const [a, b, c] = [l[i], l[i + 1], l[i + 2]]; s.push((a < b && a < c ? [a, b, c] : b < c ? [b, c, a] : [c, a, b]).join()); } return s.sort().join(' '); };
  const faux = []; let avant = 0, apres = 0;
  for (const nom of ['maison', 'remparts', 'cerf', 'chene-0', 'mor-barque']) {
    const r = registre[nom], o = fs.readFileSync(path.join(JEU, 'assets/vue360', `${nom}.bin`)), { octets, tendu } = tendre(o, r), a = demeler(zlib.inflateSync(o), r), b = demeler(zlib.inflateSync(octets), { ...r, tendu });
    avant += o.length; apres += octets.length;
    if (!memes(a.facettes, b.facettes) || !memes(a.points, b.points) || !memes(a.places, b.places, r.os ? 0 : 33) || !(r.loins ? memes(a.legeres, b.legeres) : facettes(a.legeres) === facettes(b.legeres)) || !['attaches', 'parts', 'cotes'].every((c) => memes(a[c], b[c]))) faux.push(nom);
    try { demeler(zlib.inflateSync(octets).subarray(0, -1), { ...r, tendu }); faux.push(`${nom} : coupé, il passe`); } catch { /* refusé : bien */ }
  }
  check('mêmes facettes, mêmes points, mêmes os ; les places à un centième d’homme près', faux.length === 0, faux.join(', '));
  check('… pour un quart de poids en moins, au moins', apres < 0.75 * avant, `${(100 * (1 - apres / avant)).toFixed(0)} %`);
}

console.log('\n--- Le chargement ---');
{
  const sw = lire('sw.js'), main = lire('js/main.js');
  check('le code est gardé hors ligne ; la vue et three.js ne se chargent qu’à la demande', ["'./js/tour.js'", "'./js/vue360.js'", "'./js/vue360-matieres.js'", "'./js/modele360.js'"].every((f) => sw.includes(f)) && !/'\.\/js\/vendor\/trois-vue/.test(sw) && /await import\('\.\/vue360\.js'\)/.test(main) && !/^import .*vue360/m.test(main));
  check('les modèles ont leur cache à part, que les mises à jour du jeu ne vident pas', /const VUE_360 = 'aem-vue-360-\d+'/.test(sw) && /k !== VUE_360/.test(sw) && sw.includes('/assets/vue360/'));
}
console.log(echecs ? `\n❌ ${echecs} test(s) en échec` : '\n✅ La vue à 360° tient debout');
process.exit(echecs ? 1 : 0);
