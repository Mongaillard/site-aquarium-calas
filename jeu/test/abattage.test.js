// abattage.test.js — l'arbre qu'on abat : il tombe aux premières bûches, du bon côté, et rien ne change à la récolte.
import { World } from '../js/game.js';
import { serializeWorld, restoreWorld } from '../js/save.js';
import { TILE } from '../js/config.js';
import { BLOCK } from '../js/map.js';
import { ESPECES } from '../js/climats.js';
import { TRONCS } from '../js/troncs-planche.js';
import { futDe } from '../js/arbres-dessin.js';
import { COTES, DUREE_CHUTE, SEUIL, angleDeChute, coteDeChute, estAbattu, etapeDe, frisson, pointDeCoupe, versDe } from '../js/abattage.js';

let echecs = 0;
const check = (quoi, ok, detail = '') => { console.log(`[${ok ? '  ok  ' : 'ÉCHEC '}] ${quoi}${detail ? ` — ${detail}` : ''}`); if (!ok) echecs++; };
console.log('=== L’arbre qu’on abat ===\n');

const partie = () => { const w = new World({ seed: 4242, mapSize: 'small', opponents: 1 }); w.ais.length = 0; return w; };
const w = partie(), m = w.map;
const arbre = [...m.resources.values()].filter((r) => r.type === 'wood' && m.hasOpenNeighbour(r.tx, r.ty)).sort((a, b) => (a.tx - w.buildings[0].tx) ** 2 + (a.ty - w.buildings[0].ty) ** 2 - (b.tx - w.buildings[0].tx) ** 2 - (b.ty - w.buildings[0].ty) ** 2)[0];
const i = m.idx(arbre.tx, arbre.ty);

console.log('--- En jouant ---');
const v = w.units.find((u) => u.type === 'villager' && u.playerIndex === 0);
let ouvert = null; for (let y = -1; y <= 1; y++) for (let x = -1; x <= 1; x++) if ((x || y) && m.isOpenTile(arbre.tx + x, arbre.ty + y)) ouvert = ouvert || [arbre.tx + x, arbre.ty + y];
v.x = (ouvert[0] + 0.5) * TILE; v.y = (ouvert[1] + 0.5) * TILE; v.gatherAt(arbre.tx, arbre.ty);
let coups = 0, pris = 0;
for (let k = 0; k < 900 && arbre.chute === undefined; k++) { const avant = arbre.amount; w.update(0.05); if (arbre.amount < avant) coups += 0.05; pris = arbre.max - arbre.amount; }
check('les premières bûches abattent l’arbre', arbre.chute !== undefined && pris >= SEUIL && pris < SEUIL + 0.2, `${pris.toFixed(2)} bois, ${coups.toFixed(1)} s de hache`);
check('… debout jusque-là : quelques coups de hache, pas une éternité', coups > 3 && coups < 8);
check('l’image en est prévenue une fois', m.coupes.length === 1 && m.coupes[0] === arbre && etapeDe(arbre) === 1);
const dx = v.x / TILE - arbre.tx - 0.5, dy = v.y / TILE - arbre.ty - 0.5, vers = versDe(arbre.chute), long = dx * vers.x + dy * vers.y, ecart = Math.abs(dx * vers.y - dy * vers.x);
check('le bûcheron n’est pas dessous', long <= 0 || ecart > 0.4, `à ${ecart.toFixed(2)} case du tronc`);
check('la case reste au gisement : on n’y passe pas, on y récolte', (m.blocked[i] & BLOCK.RESOURCE) !== 0 && m.resourceAt(arbre.tx, arbre.ty) === arbre);
const p = pointDeCoupe(arbre, v.x, v.y); w.update(0.05);
check('le bûcheron se tourne vers le tronc', Math.hypot(p.x - (arbre.tx + 0.5) * TILE, p.y - (arbre.ty + 0.5) * TILE) >= 0.44 * TILE);

console.log('\n--- Jusqu’à la souche ---');
const etapes = [etapeDe(arbre)]; let total = arbre.max - arbre.amount;
while (m.resources.has(i)) { total += m.harvest(arbre.tx, arbre.ty, 2, v); if (m.resources.has(i) && etapeDe(arbre) !== etapes.at(-1)) etapes.push(etapeDe(arbre)); }
check('avec sa ramure, puis le tronc nu, puis la moitié du tronc', etapes.join() === '1,2,3', etapes.join(' → '));
check('on en a tiré tout son bois, ni plus ni moins', Math.abs(total - arbre.max) < 1e-6, `${total.toFixed(2)} sur ${arbre.max}`);
check('la souche reste, la case est libre', m.souches.has(i) && (m.blocked[i] & BLOCK.RESOURCE) === 0 && m.isOpenTile(arbre.tx, arbre.ty));

console.log('\n--- De quel côté ---');
const bois = [...m.resources.values()].filter((r) => r.type === 'wood'), par = new Array(COTES.length).fill(0); let dessous = 0, change = 0, eau = 0, evitable = 0;
for (const r of bois) {
  for (const [x, y] of [[0, 1], [0, -1], [1, 0], [-1, 0], [1, 1], [-1, 1], [1, -1], [-1, -1]]) {
    if (!m.isOpenTile(r.tx + x, r.ty + y)) continue;
    const qui = { x: (r.tx + 0.5 + x * 0.95) * TILE, y: (r.ty + 0.5 + y * 0.95) * TILE }, c = coteDeChute(m, r.tx, r.ty, qui), d = versDe(c), l = x * 0.95 * d.x + y * 0.95 * d.y, e = Math.abs(x * 0.95 * d.y - y * 0.95 * d.x);
    par[c]++; if (l > 0 && e < 0.4) dessous++; if (coteDeChute(m, r.tx, r.ty, qui) !== c) change++;
    const mouille = (k) => { const q = versDe(k); return [0.95, 1.7].some((s) => { const X = Math.floor(r.tx + 0.5 + q.x * s), Y = Math.floor(r.ty + 0.5 + q.y * s); return !m.inBounds(X, Y) || (m.blocked[m.idx(X, Y)] & BLOCK.TERRAIN); }); };
    if (mouille(c)) { eau++; if (COTES.some((_, k) => { const q = versDe(k), a = x * 0.95 * q.x + y * 0.95 * q.y, b = Math.abs(x * 0.95 * q.y - y * 0.95 * q.x); return !mouille(k) && !(a > 0 && b < 0.42); })) evitable++; }
  }
}
check('jamais sur le bûcheron, d’où qu’il cogne', dessous === 0, `${par.reduce((a, b) => a + b, 0)} chutes essayées`);
check('toujours le même côté pour la même chute', change === 0);
check('tous les côtés servent', par.every((n) => n > 0), par.join(', '));
check('presque jamais dans l’eau quand il y a mieux', evitable <= eau * 0.35 + 2, `${eau} dans l’eau, ${evitable} évitables`);

console.log('\n--- L’image de la chute ---');
const T = Array.from({ length: 60 }, (_, k) => angleDeChute(k * DUREE_CHUTE / 59));
check('il part debout, ne remonte pas, et finit couché', T[0] === 0 && T.every((a, k) => !k || a >= T[k - 1] - 1e-9) && angleDeChute(DUREE_CHUTE) > 1.3 && angleDeChute(Infinity) === angleDeChute(99) && angleDeChute(NaN) > 1.3);
check('il accélère : à mi-temps, il penche à peine', angleDeChute(DUREE_CHUTE / 2) < angleDeChute(9) * 0.2);
check('le rebond est léger', angleDeChute(9) - Math.min(...Array.from({ length: 40 }, (_, k) => angleDeChute(DUREE_CHUTE + k * 0.012))) < 0.06);
check('le frisson d’un coup s’éteint', frisson(0.05) !== 0 && Math.abs(frisson(0.05)) < 0.02 && frisson(0.4) === 0 && frisson(NaN) === 0 && frisson(-1) === 0);
const manque = []; for (const e of ESPECES) { const f = futDe(`${e}-1`); if (!TRONCS[`${f}-souche`]) manque.push(`${f}-souche`); for (const q of ['long', 'court']) for (const c of COTES) if (!TRONCS[`${f}-${q}-${c}`]) manque.push(`${f}-${q}-${c}`); }
check('chaque espèce des cinq cartes a sa souche et ses troncs, de tous les côtés', manque.length === 0, manque.slice(0, 6).join(', '));

console.log('\n--- Sauvegarde ---');
const w2 = partie(), b2 = [...w2.map.resources.values()].filter((r) => r.type === 'wood');
w2.map.harvest(b2[0].tx, b2[0].ty, 10, { x: (b2[0].tx + 0.5) * TILE, y: (b2[0].ty + 1.4) * TILE }); w2.map.harvest(b2[1].tx, b2[1].ty, 1); w2.map.harvest(b2[2].tx, b2[2].ty, 999);
const s = JSON.parse(JSON.stringify(serializeWorld(w2))), r2 = restoreWorld(s).map, lu = (r) => r2.resourceAt(r.tx, r.ty);
check('un arbre à terre l’est encore, du même côté ; un arbre à peine entamé est debout', lu(b2[0]).chute === b2[0].chute && lu(b2[0]).amount === b2[0].amount && lu(b2[1]).chute === undefined);
check('la souche aussi se retrouve', r2.souches.has(w2.map.idx(b2[2].tx, b2[2].ty)));
check('rien à rejouer : la chute est passée', r2.coupes.length === 0);
for (const q of s.map.restant) q.length = 2;
const vieux = restoreWorld(s).map, a = vieux.resourceAt(b2[0].tx, b2[0].ty);
check('une partie d’avant : l’arbre entamé est à terre, toujours du même côté', estAbattu(a) && COTES[a.chute] !== undefined && a.chute === restoreWorld(s).map.resourceAt(b2[0].tx, b2[0].ty).chute);
for (const q of s.map.restant) q[2] = 'x';
check('un côté illisible n’abîme rien', COTES[restoreWorld(s).map.resourceAt(b2[0].tx, b2[0].ty).chute] !== undefined);

console.log(echecs ? `\n❌ ${echecs} test(s) en échec` : '\n✅ Tous les tests passent');
process.exit(echecs ? 1 : 0);
