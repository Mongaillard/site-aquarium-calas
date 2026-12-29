// ---------------------------------------------------------------------------
// L'ordinateur débarque ses troupes : coupé de l'adversaire par la mer, il
// bâtit un port, embarque sa vague, traverse et attaque depuis la rive ; là où
// l'on passe aussi à pied, il le fait de temps en temps ; sur des terres, rien
// ne change.
//
//     node test/debarquement-ia.test.js
// ---------------------------------------------------------------------------

import { World } from '../js/game.js';
import { TILE } from '../js/config.js';
import { carteNeuve, conseilsDe, ouvrirCarte } from '../js/cartes.js';
import { Pinceau } from '../js/pinceau.js';
import { serializeWorld, restoreWorld } from '../js/save.js';
import { terreDe } from '../js/ai-debarquement.js';

let echecs = 0;
const check = (nom, ok, detail = '') => { if (!ok) echecs++; console.log(`[${ok ? '  ok  ' : ' FAIL '}] ${nom}${detail ? ` — ${detail}` : ''}`); };
const heure = (t) => `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, '0')}`;

/** Une carte dessinée : deux îles, un bras de mer en travers, aucun passage. */
function deuxIles(taille = 'tiny', demiLargeur = 7) {
  const { lue, carte, betes } = ouvrirCarte(carteNeuve({ taille, climat: 'prairie', depart: 'vierge', graine: 5, nom: 'x' })), p = new Pinceau(carte, betes, lue);
  for (let y = 0; y < carte.h; y++) for (let x = 0; x < carte.w; x++) if (Math.abs(x - y) < demiLargeur) p.appuyer('eau', x, y, 0);
  return p.ecrire({ id: 'a', nom: 'a', taille, climat: 'prairie' });
}
const ILES = deuxIles();

/** Une partie où le joueur ne fait rien ; son bâtiment principal tient bon, sauf `mortel`. */
function partie(options, { mortel = false } = {}) {
  const w = new World({ mode: 'classique', difficulty: 'normal', seed: 3, ...options }), ia = w.ais[0], tc = w.buildings.find((b) => b.playerIndex === 0 && b.type === 'towncenter');
  const notes = [];
  const pas = () => { w.update(0.05); for (const v of w.drainEvents()) if (v.type === 'notice') notes.push({ t: w.time, texte: v.text }); if (!mortel && !tc.dead) tc.hp = tc.maxHp; };
  const jusqua = (fin, limite) => { while (w.time < limite && !w.gameOver && !fin()) pas(); return fin(); };
  return { w, ia, tc, notes, pas, jusqua };
}
const phase = (ia) => (ia.debarquement ? ia.debarquement.phase : '');
const soldats = (w) => w.units.filter((u) => u.playerIndex === 1 && !u.isVillager && !u.def.naval && !u.isAnimal);
const surLEau = (w, u) => w.map.terrain[Math.floor(u.y / TILE) * w.map.w + Math.floor(u.x / TILE)] === 4;

console.log('=== L’ordinateur débarque ses troupes ===\n\n--- Deux îles, aucun passage ---');
{
  const o = ouvrirCarte(ILES);
  check('la carte d’essai coupe bien les deux camps', conseilsDe(o.carte, o.betes).some((c) => c.quoi === 'separes'));
  const { w, ia, tc, jusqua, pas } = partie({ carte: ILES });
  check('il voit qu’aucun chemin ne mène au joueur', jusqua(() => ia.mer.isole, 5));
  check('il charge sa première vague', jusqua(() => phase(ia) === 'charge', 800), `à ${heure(w.time)}`);
  const vague = ia.debarquement.navires.flatMap((n) => n.troupes);
  check('… une vraie vague, au camp au départ', vague.length >= 4 && vague.every((id) => { const u = w.byId.get(id); return Math.hypot(u.x - ia.townCenter.x, u.y - ia.townCenter.y) < 25 * TILE; }), `${vague.length} soldats`);
  check('puis il prend la mer, tout le monde à bord', jusqua(() => phase(ia) === 'mer', w.time + 90) && vague.every((id) => w.byId.get(id).garrisonedIn));
  let mouille = 0, sec = 0;
  const debut = w.time;
  while (ia.debarquement && w.time < debut + 200) {
    pas();
    for (const u of soldats(w)) if (!u.garrisonedIn && !u.passage && surLEau(w, u)) mouille++;
    for (const n of ia.flotte) if (!n.dead && !surLEau(w, n)) sec++;
  }
  const chezMoi = terreDe(w.map, [(tc.ty + tc.size) * w.map.w + tc.tx]), aTerre = vague.map((id) => w.byId.get(id)).filter((u) => u && !u.garrisonedIn && chezMoi[Math.floor(u.y / TILE) * w.map.w + Math.floor(u.x / TILE)] >= 0);
  check('il les pose sur mon île', aTerre.length === vague.length, `${aTerre.length} à terre en ${Math.round(w.time - debut)} s`);
  check('… sans que personne marche sur l’eau, ni qu’un navire monte à terre', mouille === 0 && sec === 0, `${mouille} / ${sec}`);
  const loin = Math.min(...aTerre.map((u) => Math.hypot(u.x - tc.x, u.y - tc.y) / TILE));
  check('… hors de portée des flèches de mon bâtiment principal', loin > 8, `à ${loin.toFixed(0)} cases au plus près`);
  const coup = tc.lastHitAt;
  check('… et ils attaquent', jusqua(() => tc.lastHitAt > coup || w.players[0].stats.lost > 0, w.time + 90), heure(w.time));
  check('le navire rentre chercher la suite', ia.flotte.every((n) => n.garrison.length === 0) && jusqua(() => phase(ia) === 'mer', w.time + 500), `deuxième traversée à ${heure(w.time)}`);
  jusqua(() => !ia.debarquement, w.time + 250);
  check('… et personne ne reste enfermé à bord', w.units.every((u) => !u.garrisonedIn));
}
{
  const { w } = (() => { const p = partie({ carte: ILES }, { mortel: true }); p.jusqua(() => false, 1300); return p; })();
  check('un joueur qui ne fait rien finit par perdre, île ou pas', !!w.gameOver && w.gameOver.winner === 1, w.gameOver ? heure(w.time) : 'toujours debout');
}

console.log('\n--- Les formats courts, et le niveau Facile ---');
{
  const e = partie({ carte: ILES, mode: 'escarmouche', seed: 4 });
  check('Escarmouche : un port d’abord, et il débarque dans les cinq minutes', e.jusqua(() => phase(e.ia) === 'mer', 290), heure(e.w.time));
  const x = partie({ carte: deuxIles('small'), mode: 'express', seed: 4 });
  check('Express : il débarque dans les dix minutes', x.jusqua(() => phase(x.ia) === 'mer', 590), heure(x.w.time));
  const f = partie({ carte: ILES, mode: 'express', difficulty: 'easy', seed: 4 });
  f.jusqua(() => !!f.ia.debarquement, 590);
  check('Facile : rien avant la fin de la trêve, puis un petit groupe', f.w.time >= f.ia.treve && !!f.ia.debarquement && f.ia.debarquement.navires.flatMap((n) => n.troupes).length <= 5, `trêve ${heure(f.ia.treve)}, embarquement ${heure(f.w.time)}`);
}

console.log('\n--- Ce qui peut mal tourner ---');
{
  // Le navire coulé en route.
  const a = partie({ carte: ILES });
  a.jusqua(() => phase(a.ia) === 'mer' && a.ia.debarquement.navires.every((n) => n.pret), 800);
  const n = a.ia.debarquement.navires.length, avant = soldats(a.w).length;
  for (const { id } of [...a.ia.debarquement.navires]) a.w.killEntity(a.w.byId.get(id), null, true);
  a.jusqua(() => !a.ia.debarquement, a.w.time + 3);
  check('ses navires coulés, leur monde est perdu, et l’opération s’arrête là', n > 0 && !a.ia.debarquement && soldats(a.w).length < avant, `${avant} soldats, puis ${soldats(a.w).length}`);
  check('… il en refait et revient', a.jusqua(() => phase(a.ia) === 'mer', a.w.time + 700), heure(a.w.time));

  // Sa base attaquée pendant qu'il charge.
  const b = partie({ carte: ILES });
  b.jusqua(() => phase(b.ia) === 'charge' && b.ia.debarquement.navires.every((q) => q.pret), 800);
  const { townCenter } = b.ia, troupes = b.ia.debarquement.navires.flatMap((q) => q.troupes);
  for (let i = 0; i < 2; i++) b.w.spawnUnit(0, 'militia', townCenter.x + 40 * i, townCenter.y + TILE * 4);
  b.jusqua(() => phase(b.ia) === 'mer', b.w.time + 90);
  check('une alerte à sa base ne défait pas l’embarquement', phase(b.ia) === 'mer' && b.ia.debarquement.navires.flatMap((q) => q.troupes).length === troupes.length, `${troupes.length} attendus`);

  // Son Centre-Ville tombé pendant la traversée.
  const c = partie({ carte: ILES });
  c.jusqua(() => phase(c.ia) === 'mer' && c.ia.debarquement.navires.every((q) => q.pret), 800);
  c.w.players[1].resources = { food: 0, wood: 0, gold: 0 };
  c.w.killEntity(c.ia.townCenter, null, true);
  const partis = c.ia.debarquement.navires.flatMap((q) => q.troupes);
  c.jusqua(() => partis.every((id) => !c.w.byId.get(id)?.garrisonedIn), c.w.time + 200);
  check('son bâtiment principal tombé, ceux qui sont en mer débarquent quand même', partis.every((id) => !c.w.byId.get(id)?.garrisonedIn));

  // … ou juste avant : ses derniers soldats traversent.
  const d = partie({ carte: ILES });
  d.jusqua(() => d.ia.flotte?.length > 0 && d.ia.flotte[0].state === 'idle' && soldats(d.w).length >= 4, 800);
  d.w.players[1].resources = { food: 0, wood: 0, gold: 0 };
  for (const u of d.w.units.filter((q) => q.playerIndex === 1 && q.isVillager)) d.w.killEntity(u, null, true);
  d.w.killEntity(d.ia.townCenter, null, true);
  check('sans base ni ouvrier, ses derniers soldats prennent la mer', d.jusqua(() => phase(d.ia) === 'mer', d.w.time + 120), heure(d.w.time));

  // Une eau trop étroite pour un navire : il reste chez lui, et bâtit le reste de son village.
  const f = partie({ carte: deuxIles('tiny', 1) });
  f.jusqua(() => false, 900);
  check('un ruisseau où aucun navire ne passe : il ne s’épuise pas à chercher un port', !f.ia.debarquement && f.w.players[1].age >= 1 && f.ia.army.length >= 6 && f.ia.buildings.length >= 10, `${f.ia.army.length} soldats, ${f.ia.buildings.length} bâtiments, isolé ${f.ia.mer.isole}`);
}

console.log('\n--- Le joueur les voit venir ---');
{
  const { w, ia, notes, jusqua } = partie({ carte: ILES });
  const voiles = () => notes.filter((n) => /Voiles ennemies/.test(n.texte));
  jusqua(() => phase(ia) === 'mer' && ia.debarquement.navires.every((n) => n.pret), 800);
  check('rien n’annonce une flotte qu’il ne voit pas', voiles().length === 0);
  const e = w.byId.get(ia.debarquement.navires[0].id).escale, vigie = w.spawnUnit(0, 'scout', e.lx, e.ly);
  vigie.setStance('passive');
  let vue = null;
  jusqua(() => { if (vue === null && ia.debarquement?.navires.some((n) => { const q = w.byId.get(n.id); return q && q.garrison.length && w.isVisible(q.x, q.y); })) vue = w.time; return !ia.debarquement; }, w.time + 250);
  check('une vigie sur la côte : il est prévenu, une fois, quand les voiles entrent dans sa vue', voiles().length === 1 && vue !== null && Math.abs(voiles()[0].t - vue) < 1.5, voiles().map((n) => heure(n.t)).join(' '));
}

console.log('\n--- La sauvegarde ---');
for (const [nom, la] of [['en plein embarquement', (ia) => phase(ia) === 'charge' && ia.debarquement.navires.every((n) => n.pret)], ['en pleine traversée', (ia) => phase(ia) === 'mer' && ia.debarquement.navires.every((n) => n.pret)], ['sur la plage', (ia) => phase(ia) === 'mer' && ia.flotte.some((n) => n.escale?.aQuai)]]) {
  const { w, ia, pas, jusqua } = partie({ carte: ILES });
  jusqua(() => la(ia), 800);
  for (let i = 0; i < 40; i++) pas();
  const copie = restoreWorld(JSON.parse(JSON.stringify(serializeWorld(w)))), monTc = (q) => q.buildings.find((b) => b.playerIndex === 0 && b.type === 'towncenter');
  const enCours = !!copie.ais[0].debarquement;
  let ecart = null;
  for (let i = 0; i < 20 * 160 && ecart === null; i++) {
    for (const q of [w, copie]) { q.update(0.05); q.drainEvents(); const tc = monTc(q); if (tc) tc.hp = tc.maxHp; }
    if (i % 100 === 0 && w.units.map((u) => `${u.id} ${u.x.toFixed(3)} ${u.y.toFixed(3)} ${u.hp}`).join() !== copie.units.map((u) => `${u.id} ${u.x.toFixed(3)} ${u.y.toFixed(3)} ${u.hp}`).join()) ecart = i * 0.05;
  }
  check(`reprise ${nom} : la suite est identique`, enCours && ecart === null, ecart === null ? '' : `écart après ${ecart.toFixed(0)} s`);
}

console.log('\n--- Là où l’on passe aussi à pied ---');
{
  let faits = 0, parties = 0, perdus = 0;
  for (const [relief, seed] of [['iles', 11], ['iles', 12], ['cote', 11]]) {
    const { w, ia, jusqua } = partie({ relief, seed });
    parties++;
    if (jusqua(() => phase(ia) === 'mer', 1250)) faits++;
    jusqua(() => !ia.debarquement, w.time + 250);
    perdus += w.units.filter((u) => u.garrisonedIn).length;
    if (relief === 'iles' && seed === 11) check('Îles : sa première vague vient à pied, la mer n’est pas le seul chemin', !ia.mer.isole && ia.waveCount > 1);
  }
  check('sur « Îles » et « Côte », il débarque aussi, en cours de partie', faits === parties, `${faits} parties sur ${parties}`);
  check('… et personne ne reste à bord', perdus === 0);
}

console.log('\n--- Sur des terres ---');
{
  const { w, ia, jusqua } = partie({ relief: 'terres', seed: 11 });
  jusqua(() => false, 700);
  const garde = serializeWorld(w).ais[0];
  check('rien ne change : ni port, ni navire, ni un mot de plus dans la sauvegarde', !ia.has('port') && ia.flotte.length === 0 && ia.auLoin.size === 0 && ia.terre === null && !('mer' in garde) && !('debarquement' in garde));
}

console.log(`\n${echecs === 0 ? 'Tout est bon.' : `${echecs} échec(s).`}`);
process.exit(echecs === 0 ? 0 : 1);
