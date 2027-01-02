// Les tirs et les sorts (js/sorts.js) : ils se voient dans les deux vues, et ne touchent jamais à la partie.
//     node test/sorts.test.js
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { TILE } from '../js/config.js';
import { STATE } from '../js/entities.js';
import { World } from '../js/game.js';
import { serializeWorld } from '../js/save.js';
import { dessinerEclair, natureDuTir, Sorts, versVueClassique } from '../js/sorts.js';

let echecs = 0;
const check = (nom, ok, detail = '') => { console.log(`[${ok ? '  ok  ' : ' FAIL '}] ${nom}${detail ? ` — ${detail}` : ''}`); if (!ok) echecs++; };
const JEU = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');

/** Une toile qui compte ce qu'on y pose, et refuse un nombre qui n'en est pas un. */
function toile() {
  const t = { traits: 0, images: 0, pile: 0, faux: 0, modes: new Set() };
  const lu = (...a) => { for (const v of a) if (typeof v === 'number' && !Number.isFinite(v)) t.faux++; };
  const ctx = new Proxy({ globalAlpha: 1, globalCompositeOperation: 'source-over' }, {
    get: (o, c) => {
      if (c in o) return o[c];
      if (c === 'createLinearGradient' || c === 'createRadialGradient') return (...a) => { lu(...a); return { addColorStop() {} }; };
      return (...a) => { lu(...a); if (c === 'fill' || c === 'stroke') t.traits++; if (c === 'drawImage') t.images++; if (c === 'save') t.pile++; if (c === 'restore') t.pile--; };
    },
    set: (o, c, v) => { lu(v); o[c] = v; if (c === 'globalCompositeOperation') t.modes.add(v); return true; },
  });
  return { ctx, t };
}
globalThis.document = { createElement: () => ({ width: 0, height: 0, getContext: () => toile().ctx }) };

function partie(civ, autre = 'atlante', seed = 11) {
  const w = new World({ seed, mode: 'express', difficulty: 'normal', civs: [civ, autre], places: ['distant', 'distant'] });
  w.ais.length = 0; w.isVisible = () => true; w.checkVictory = () => {};
  const rendu = { world: w, sousPas: 0, frame: 0, eauVive: true, camera: {}, cibleDe: (u) => u.target, feuxSacres: () => [] }, s = new Sorts(rendu);
  rendu.sorts = s;
  return { w, rendu, s };
}
/** Un tireur face à un soldat, à quatre cases ; on joue `duree` secondes en dessinant chaque image. */
function duel(civ, type, { duree = 6, autre = 'atlante', ecart = 4, cible = 'militia', vie = 5000, seed } = {}) {
  const p = partie(civ, autre, seed), { w, rendu, s } = p, h = w.buildings.find((b) => b.playerIndex === 0 && b.type === 'towncenter');
  let o = null;
  for (let r = 3; r < 14 && !o; r++) for (let a = 0; a < 24 && !o; a++) { const x = Math.round(h.x / TILE + Math.cos(a) * r), y = Math.round(h.y / TILE + Math.sin(a) * r); let libre = true; for (let i = 0; i < 7 && libre; i++) for (let j = -1; j < 2; j++) if (!w.map.isWalkable(x + i, y + j)) libre = false; if (libre) o = { x: (x + 0.5) * TILE, y: (y + 0.5) * TILE }; }
  const a = w.spawnUnit(0, type, o.x, o.y), b = w.spawnUnit(cible === 'allié' ? 0 : 1, cible === 'allié' ? 'militia' : cible, o.x + ecart * TILE, o.y);
  b.maxHp = vie; b.hp = vie / 2; a.maxHp = a.hp = 5000;
  if (cible !== 'allié') { b.def = { ...b.def, attack: 0, speed: 0 }; }
  a.target = b; a.state = STATE.ATTACK;
  const { ctx, t } = toile(), vu = { natures: new Set(), jets: 0, flammes: 0, etoiles: 0, charge: 0, flash: 0, grains: 0, ondes: 0, rubans: 0, arcs: 0, haut: 0, ecart: 0 };
  for (let i = 0; i < duree * 60; i++) {
    rendu.frame++;
    if (i % 3 === 0) w.update(1 / 20);
    rendu.sousPas = (i % 3) / 60;
    s.suivre(1 / 60);
    for (const fx of w.effects) if (!fx.lu) { fx.lu = true; if (fx.kind !== 'hit' || fx.par === type) s.effet(fx); }   // (pas les coups du soldat d'en face)
    for (const [pr, v] of s.vols) { vu.natures.add(v.nature); const q = s.place(pr, v); vu.haut = Math.max(vu.haut, q.h); if (pr.travel > v.total * 0.6 && !pr.sol) vu.ecart = Math.max(vu.ecart, Math.abs(q.y - pr.y)); }
    vu.jets = Math.max(vu.jets, s.jets.length); vu.flammes = Math.max(vu.flammes, s.grains.filter((g) => g.genre === 'flamme').length); vu.etoiles = Math.max(vu.etoiles, s.grains.filter((g) => g.genre === 'etoile').length);
    vu.charge = Math.max(vu.charge, s.charges.length); vu.flash = Math.max(vu.flash, s.flashs.length); vu.grains = Math.max(vu.grains, s.grains.length); vu.ondes = Math.max(vu.ondes, s.ondes.length); vu.rubans = Math.max(vu.rubans, s.rubans.length); vu.arcs = Math.max(vu.arcs, s.arcs.length);
    s.dessinerSous(ctx, versVueClassique); s.dessiner(ctx, versVueClassique);
  }
  return { ...p, a, b, t, vu };
}

console.log('--- Chaque troupe lance le sien ---');
{
  const attendu = [['mage', 'archer', 'eclair'], ['mage', 'crossbowman', 'rayon'], ['mage', 'frondeur', 'etoile'], ['mage', 'horseArcher', 'comete'], ['mage', 'hydra', 'feu'], ['mage', 'catapult', 'globe'],
    ['orque', 'archer', 'trait'], ['orque', 'crossbowman', 'trait'], ['orque', 'frondeur', 'pierre'], ['orque', 'catapult', 'roc'], ['atlante', 'archer', 'trait'], ['atlante', 'crossbowman', 'trait'], ['solarien', 'archer', 'trait'], ['atlante', 'frondeur', 'pierre']];
  const lus = attendu.map(([c, t]) => duel(c, t, { ecart: t === 'catapult' ? 5 : 3.5, duree: t === 'catapult' ? 8 : 5 }));
  check('un tir à lui pour chaque lanceur', lus.every((r, i) => r.vu.natures.size === 1 && r.vu.natures.has(attendu[i][2])), lus.map((r, i) => (r.vu.natures.has(attendu[i][2]) ? '' : `${attendu[i].join('/')} → ${[...r.vu.natures]}`)).filter(Boolean).join(' ; '));
  check('que des nombres propres sur la toile, et la toile rendue comme on l’a prise', lus.every((r) => r.t.faux === 0 && r.t.pile === 0), lus.map((r) => r.t.faux).join(','));
  const mages = lus.slice(0, 6), bois = lus.slice(6);
  check('le bâton s’allume avant le coup, et le sort éclate à l’arrivée', mages.every((r) => r.vu.charge >= 1 && r.vu.flash >= 2 && r.t.modes.has('lighter')), mages.map((r) => `${r.vu.charge}/${r.vu.flash}`).join(' '));
  check('une arme de bois ne s’allume pas', bois.every((r) => r.vu.charge === 0));
  check('l’éclair crépite sur sa cible', lus[0].vu.arcs >= 3);
  check('une flèche est un simple trait : ni lueur, ni éclats, et elle arrive sur sa cible', [6, 7, 10, 11, 12].every((i) => lus[i].vu.grains === 0 && lus[i].vu.flash === 0 && lus[i].t.traits > 0 && lus[i].vu.ecart < 6), `${lus[10].vu.ecart.toFixed(1)} px d’écart`);
  const morts = [['frondeur', 'follet'], ['hydra', 'feuVert'], ['catapult', 'crane'], ['archer', 'trait'], ['crossbowman', 'trait']].map(([t, n]) => ({ t, n, r: duel('mort', t, { ecart: t === 'catapult' ? 5 : 3, duree: t === 'catapult' ? 8 : 5 }) }));
  check('les Sans-Repos : feu follet, feu vert du dragon d’os, crâne de la catapulte, simples traits', morts.every(({ n, r }) => r.vu.natures.size === 1 && r.vu.natures.has(n) && r.t.faux === 0 && r.t.pile === 0), morts.map(({ t, n, r }) => (r.vu.natures.has(n) ? '' : `${t} → ${[...r.vu.natures]}`)).filter(Boolean).join(', '));
  check('… la sorcière et le dragon s’allument avant le coup, la catapulte et les tireurs non', morts.every(({ r }, i) => (i < 2 ? r.vu.charge >= 1 && r.vu.flash >= 2 - i : r.vu.charge === 0)) && morts[2].r.vu.ondes >= 1);
  check('le dragon d’os crache un jet de flammes, de sa gueule à la cible, et pas d’étoile', morts[1].r.vu.jets === 1 && morts[1].r.vu.flammes >= 40 && morts[1].r.vu.etoiles === 0, `${morts[1].r.vu.flammes} flammèches`);
  check('jamais plus de grains que le plafond', lus.every((r) => r.vu.grains <= 280), `${Math.max(...lus.map((r) => r.vu.grains))}`);
}

console.log('--- Le soin ---');
{
  for (const civ of ['mage', 'orque', 'boreen', 'mort', 'atlante']) { const r = duel(civ, 'priest', { cible: 'allié', ecart: 2, duree: 5 }); check(`${civ} : un ruban de lumière va de la soigneuse au blessé, un cercle s’ouvre à ses pieds`, r.vu.rubans > 0 && r.vu.ondes > 0 && r.b.hp > 2500 && r.t.faux === 0); }
}

console.log('--- Rien de tout cela n’entre dans la partie ---');
{
  // (La sauvegarde garde la date du jour : on la met à zéro.)
  const etat = (w) => JSON.stringify(serializeWorld(w), (k, v) => (/date|savedAt|quand/i.test(k) ? 0 : v));
  const jouer = (avec) => { const { w, rendu, s } = partie('mage', 'orque', 5), { ctx } = toile(), h = w.buildings.find((b) => b.playerIndex === 0 && b.type === 'towncenter'); for (let i = 0; i < 6; i++) { w.spawnUnit(0, i % 2 ? 'archer' : 'hydra', h.x + 90 + i * 14, h.y + 90); w.spawnUnit(1, i % 2 ? 'archer' : 'militia', h.x + 90 + i * 14, h.y + 180); } for (let i = 0; i < 300; i++) { w.update(1 / 20); if (avec) { rendu.frame++; s.suivre(1 / 20); for (const fx of w.effects) if (!s.deja?.has(fx)) { (s.deja ||= new WeakSet()).add(fx); s.effet(fx); } s.dessinerSous(ctx, versVueClassique); s.dessiner(ctx, versVueClassique); } } return etat(w); };
  const avec = jouer(true), sans = jouer(false);
  check('quinze secondes de bataille : la même partie, avec ou sans les sorts', avec === sans && avec.length > 2000, `${avec.length} signes`);
  const { w, rendu, s } = duel('mage', 'archer', { duree: 2.1 }), g = s.grains.length, x = s.grains.map((q) => q.x).join(); rendu.frame++; s.suivre(1 / 60); s.suivre(1 / 60);
  const fige = s.grains.map((q) => q.x).join(); check('en pause, un sort reste suspendu', s.grains.length <= g && (s.suivre(1 / 60), s.grains.map((q) => q.x).join()) === fige, `${x.length}`);
  rendu.world = partie('orque').w; s.suivre(1 / 60); check('une autre partie : plus rien de l’ancienne', s.vols.size === 0 && s.grains.length === 0 && s.monde === rendu.world && w !== rendu.world);
}

console.log('--- Les cas limites ---');
{
  check('un navire et une tour ont leur tir', natureDuTir({ source: { type: 'galere', playerIndex: 0, def: { naval: true } }, world: { players: [{ civ: 'mage' }] } }) === 'trait' && natureDuTir({ source: { type: 'tower', kind: 'building', playerIndex: 0, def: {} }, world: { players: [{ civ: 'mage' }] } }) === 'rayon');
  check('un tireur tombé pendant le vol, rechargé d’une sauvegarde', natureDuTir({ source: { type: 'archer', playerIndex: 1, dead: true }, world: { players: [{ civ: 'atlante' }, { civ: 'orque' }] } }) === 'trait');
  const { ctx, t } = toile(); dessinerEclair(ctx, 5, 5, 5, 5, 1, 1); dessinerEclair(ctx, 0, 0, 300, -40, 0.4, 2); check('un éclair, même sans longueur', t.faux === 0 && t.traits > 6 && ctx.globalCompositeOperation === 'source-over' && ctx.globalAlpha === 1);
  const { rendu, s } = duel('mage', 'archer', { duree: 2.1 }), v = toile(); s.grain('lueur', 0, 0, 5, { vie: 1 }); s.onde(0, 0, 10, '#ffffff', 1); s.flash(0, 0, 5, 20, '#ffffff', 1); s.dessinerSous(v.ctx, () => null); s.dessiner(v.ctx, () => null); check('derrière l’œil (vue à 360°), rien ne se dessine', v.t.images === 0 && v.t.traits === 0 && v.t.pile === 0 && !!rendu);
  check('gardé pour jouer hors ligne', fs.readFileSync(path.join(JEU, 'sw.js'), 'utf8').includes("'./js/sorts.js'"));
}
console.log(echecs ? `\n${echecs} ÉCHEC(S)` : '\nTout est bon.');
process.exit(echecs ? 1 : 0);
