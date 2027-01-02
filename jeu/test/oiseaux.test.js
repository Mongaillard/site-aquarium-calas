// Les petits oiseaux du décor (js/oiseaux.js, js/oiseaux360.js) : ils vivent sans jamais toucher à la partie.
//     node test/oiseaux.test.js
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { TILE } from '../js/config.js';
import { World } from '../js/game.js';
import { BLOCK } from '../js/map.js';
import { CAPS_OISEAU, dessinerOiseaux, DEBOUT, ESPECES, Oiseaux, PEUR, PICORE, PLANE, RANGS_OISEAU } from '../js/oiseaux.js';
import { formeDOiseau, PARTIES } from '../js/oiseaux360.js';
import { serializeWorld } from '../js/save.js';

let echecs = 0;
const check = (nom, ok, detail = '') => { console.log(`[${ok ? '  ok  ' : ' FAIL '}] ${nom}${detail ? ` — ${detail}` : ''}`); if (!ok) echecs++; };
const JEU = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const partie = (seed = 11) => new World({ seed, difficulty: 'normal', humanCiv: 'atlante', aiCiv: 'solarien' });
const VUE = { left: 0, right: 700, top: 0, bottom: 500 };
const faire = (o, de, duree, pas = 1 / 30, chaque = () => {}, voit) => { for (let t = de; t < de + duree; t += pas) { o.avancer(t, VUE, voit); chaque(t); } return de + duree; };

console.log('--- Posés dans l’herbe ---');
{
  const w = partie();
  w.units = [];
  const o = new Oiseaux(w);
  check('des groupes de moineaux sur la carte, le premier près du village', o.groupes.length >= 3 && o.groupes[0].lieu.pres && o.groupes.every((g) => g.oiseaux.length >= 4), `${o.groupes.length} groupes, ${o.perchoirs.length} coins`);
  check('chacun dans son coin, sur de l’herbe libre', new Set(o.groupes.map((g) => g.lieu)).size === o.groupes.length && o.groupes.every((g) => w.map.isWalkable(g.lieu.tx, g.lieu.ty)));
  for (const g of o.groupes) g.envol = 1e9;
  const vus = new Set(); let haut = 0, loin = 0;
  faire(o, 0, 25, 1 / 30, () => { for (const g of o.groupes) for (const b of g.oiseaux) { vus.add(b.geste); haut = Math.max(haut, b.h); loin = Math.max(loin, Math.hypot(b.x - g.lieu.x, b.y - g.lieu.y)); } });
  check('ils picorent, relèvent la tête, sautillent sans s’éloigner', vus.has(PICORE) && vus.has(DEBOUT) && haut > 1.5 && haut < 4 && loin < 48, `bond ${haut.toFixed(1)}, écart ${loin.toFixed(0)} px`);
  // Une vraie partie, ses oiseaux compris : ce qu'on sauvegarde est le même avant et après eux, hasard compris.
  const vraie = partie(), etat = () => JSON.stringify(serializeWorld(vraie), (k, v) => (/date|savedAt|quand/i.test(k) ? 0 : v)), avant = etat(), hasard = JSON.stringify(vraie.rng);
  faire(new Oiseaux(vraie), 0, 20);
  check('la partie n’en sait rien : ni sauvegarde ni hasard touchés', etat() === avant && JSON.stringify(vraie.rng) === hasard && avant.length > 1000);
}

console.log('--- L’envol ---');
{
  const w = partie(); w.units = [];
  const o = new Oiseaux(w), g = o.groupes[0], ici = g.lieu;
  for (const q of o.groupes) q.envol = 1e9;
  let t = faire(o, 0, 1);
  const soldat = { x: ici.x + PEUR - 10, y: ici.y, dead: false, isAnimal: false };
  w.units = [{ ...soldat, isAnimal: true }]; t = faire(o, t, 1);
  check('une bête ne les dérange pas', g.lieu === ici);
  w.units = [soldat]; t = faire(o, t, 1, 1 / 30, () => {}, () => false);
  check('un ennemi que le joueur ne voit pas ne les fait pas partir', g.lieu === ici);
  let haut = 0, saut = 0; const avant = new Map();
  o.avancer(t, VUE); t = faire(o, t, 0.4); check('une troupe approche : ils s’envolent ailleurs', g.lieu !== ici && g.oiseaux.some((b) => b.vol));
  w.units = [];
  t = faire(o, t, 14, 1 / 30, () => { for (const b of g.oiseaux) { haut = Math.max(haut, b.h); const p = avant.get(b); if (p) saut = Math.max(saut, Math.hypot(b.x - p.x, b.y - p.y, b.h - p.h)); avant.set(b, { x: b.x, y: b.y, h: b.h }); } });
  check('ils volent d’un trait continu, puis se posent', g.oiseaux.every((b) => !b.vol && b.h < 4) && haut > 24 && saut < 9, `haut ${haut.toFixed(0)}, plus grand pas ${saut.toFixed(1)} px`);
  check('dans leur nouveau coin', g.oiseaux.every((b) => Math.hypot(b.x - g.lieu.x, b.y - g.lieu.y) < 48));
  w.map.blocked[g.lieu.ty * w.map.w + g.lieu.tx] |= BLOCK.BUILDING; const la = g.lieu; faire(o, t, 0.5);
  check('on bâtit là : ils s’en vont', g.lieu !== la);
}

console.log('--- Ceux qui passent ---');
{
  const w = partie(); w.units = []; const o = new Oiseaux(w); let passages = 0, dedans = false, max = 0;
  faire(o, 0, 60, 1 / 20, () => { passages = Math.max(passages, o.passages.length ? 1 : 0); const h = o.liste.filter((b) => b.espece === 1); max = Math.max(max, h.length); dedans ||= h.some((b) => b.x > VUE.left && b.x < VUE.right && b.y > VUE.top && b.y < VUE.bottom); });
  check('des hirondelles traversent ce que l’on regarde', passages === 1 && dedans && max >= 5, `${max} au plus`);
  check('elles ne s’accumulent pas', o.passages.length <= 2);
  const mer = [5, 11, 77, 3, 21].map((s) => partie(s)).find((q) => q.map.mer?.resources.size > 1);
  if (mer) { mer.units = []; const m = new Oiseaux(mer); let n = 0; faire(m, 0, 2, 1 / 30, () => { n = Math.max(n, m.liste.filter((b) => b.espece === 2).length); }); check('des mouettes au-dessus des bancs de poissons, pas trop', n >= 0 && n <= 12, `${n}`); }
  check('des nombres propres partout', o.liste.every((b) => [b.x, b.y, b.h, b.cap, b.taille, b.phase].every(Number.isFinite) && Number.isInteger(b.rang) && b.rang >= 0 && b.rang < RANGS_OISEAU));
  // Un long arrêt (écran éteint) ne les propulse pas.
  const x = o.groupes[0].oiseaux[0].x; o.avancer(9999, VUE); check('au réveil du téléphone, rien ne saute', Math.abs(o.groupes[0].oiseaux[0].x - x) < 12);
}

console.log('--- Le dessin ---');
{
  const lu = /oiseaux: \{ src: '([^']+)', cellW: (\d+), cellH: (\d+), cases: (\d+), images: (\d+)/.exec(fs.readFileSync(path.join(JEU, 'js/sprites.js'), 'utf8')), p = { src: lu[1], cellW: +lu[2], cellH: +lu[3], images: +lu[5] }, f = path.join(JEU, p.src), b = fs.readFileSync(f), sw = fs.readFileSync(path.join(JEU, 'sw.js'), 'utf8');
  const forme = b.toString('latin1', 12, 16), [l, h] = forme === 'VP8X' ? [1 + b.readUIntLE(24, 3), 1 + b.readUIntLE(27, 3)] : [0, 0];
  check('la planche : 16 caps, trois espèces de 11 images', l === p.cellW * CAPS_OISEAU && h === p.cellH * RANGS_OISEAU * ESPECES.length && p.images === RANGS_OISEAU * ESPECES.length, `${l} × ${h}, ${Math.round(b.length / 1024)} Ko`);
  check('gardés pour jouer hors ligne', ['js/oiseaux.js', 'js/oiseaux360.js', p.src].every((q) => sw.includes(`'./${q}'`)));
  const { places, parties, facettes } = formeDOiseau(), n = places.length / 3;
  check('la forme de la vue à 360° se tient', parties.length === n * 2 && facettes.every((i) => i < n) && n < 200 && [PARTIES.bras, PARTIES.main].every((q) => { let g = 0, d = 0; for (let i = 0; i < n; i++) if (parties[2 * i] === q) (parties[2 * i + 1] < 0 ? g++ : d++); return g === d && g > 3; }), `${n} sommets, ${facettes.length / 3} facettes`);
  const appels = [], ctx = new Proxy({}, { get: (_, k) => (...a) => appels.push([k, ...a]), set: () => true }), w = partie(); w.units = [];
  const rendu = { ctx, decorActif: true, horloge: 3, world: w, isEntityVisible: () => true }, vue = { left: 0, right: w.map.w * TILE, top: 0, bottom: w.map.h * TILE };
  dessinerOiseaux(rendu, vue, false); const sol = appels.filter((a) => a[0] === 'ellipse').length;
  check('la vue classique les pose, ombre comprise', sol === rendu.oiseaux.liste.filter((q) => q.h <= 5).length && sol > 10, `${sol}`);
  appels.length = 0; dessinerOiseaux({ ...rendu, decorActif: false, oiseaux: null }, vue, false); check('décor coupé : pas d’oiseaux', appels.length === 0);
  check('l’image du vol plané est à sa place', PLANE === 8 && DEBOUT === 9 && PICORE === 10);
}
console.log(echecs ? `\n${echecs} échec(s)` : '\nTout est bon.');
process.exit(echecs ? 1 : 0);
