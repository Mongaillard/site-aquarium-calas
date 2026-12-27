// Le gibier et les cochons à l'écran (js/betes.js) : quel geste, quand ; les carcasses ; les poissons de la vue à 360°.
//     node test/betes.test.js
import fs from 'node:fs';
import path from 'node:path';
import zlib from 'node:zlib';
import { fileURLToPath } from 'node:url';
import { aspectDe, corpsDe, phaseDeRepos, poseBete, resteDe } from '../js/betes.js';
import { TILE } from '../js/config.js';
import { World } from '../js/game.js';
import { MODELES } from '../js/modele3d.js';
import { demeler, demelerGestes } from '../js/modele360.js';
import { formeDePoisson } from '../js/poissons360.js';
import { positionImage } from '../js/render.js';
import { restoreWorld, serializeWorld } from '../js/save.js';

let echecs = 0;
const check = (nom, ok, detail = '') => { console.log(`[${ok ? '  ok  ' : ' FAIL '}] ${nom}${detail ? ` — ${detail}` : ''}`); if (!ok) echecs++; };
const JEU = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');

console.log('--- Le bon geste au bon moment ---');
{
  const clips = Object.fromEntries([['marche', 1, true], ['course', 0.8, true], ['repos', 5.2, true], ['mort', 1.15, false]].map(([nom, duree, boucle]) => [nom, { nom, duree, boucle, images: 16, cycle: 40 }]));
  const bete = (plus) => ({ id: 4, type: 'deer', facing: 1, fleeTimer: 0, wanderTimer: 9, sauvage: true, ...plus });
  const geste = (u, anim, t = 10) => poseBete(u, clips, anim, t, positionImage).clip.nom;
  check('elle marche quand elle avance, galope quand elle fuit, broute sinon', geste(bete(), { avance: true, distance: 3 }) === 'marche' && geste(bete({ fleeTimer: 2 }), { avance: true, distance: 3 }) === 'course' && geste(bete(), { avance: false }) === 'repos');
  const { course, ...cochon } = clips;
  check('un cochon n’a pas de galop : il marche', poseBete(bete({ type: 'pig', fleeTimer: 2 }), cochon, { avance: true, distance: 3 }, 10, positionImage).clip.nom === 'marche' && !!course);
  check('ses pas suivent la distance parcourue : une foulée, un cycle', poseBete(bete(), clips, { avance: true, distance: 40 * 3 + 10 }, 0, positionImage).image === 4);
  // La tête : au sol de 0 à 0,52 du geste, haute autour de 0,75.
  const e = { arret: 0, leve: null }, broutant = phaseDeRepos(e, 3, 5.2, 9);
  check('une bête sauvage relève la tête avant de repartir', broutant < 0.52 && phaseDeRepos(e, 3.1, 5.2, 0.9) >= 0.52 && phaseDeRepos(e, 3.9, 5.2, 0.1) > 0.66, `${broutant.toFixed(2)}`);
  let sautes = 0; const f = { arret: 0, leve: null }; let avant = phaseDeRepos(f, 0, 5.2, 5.2);
  for (let t = 1 / 30; t < 5; t += 1 / 30) {
    const p = phaseDeRepos(f, t, 5.2, 5.2 - t), d = Math.abs(p - avant);
    // Permis : le tour de la boucle, et — tête au sol pour tête au sol — la fin du repas d'un coup.
    if (d > 0.03 && d < 0.95 && !(avant < 0.53 && p < 0.56)) sautes++;
    avant = p;
  }
  check('… sans jamais sauter d’une pose à une autre bien différente', sautes === 0, `${sautes} saut(s)`);
}

console.log('\n--- Cerfs, biches et carcasses ---');
{
  const w = new World({ seed: 7, mapSize: 'small', difficulty: 'easy' });
  w.ais = [];
  const betes = w.units.filter((u) => u.isAnimal && u.type === 'deer'), males = betes.filter((u) => u.aspect === 'deer').length;
  check('dans une harde, un cerf pour deux biches environ ; un cochon reste un cochon', males > 0 && males < betes.length / 2 + 1 && aspectDe({ type: 'pig', id: 4 }) === 'pig', `${males} cerfs sur ${betes.length}`);
  const biche = betes.find((u) => u.aspect === 'doe');
  biche.facing = 2.2;
  const { x, y } = biche;
  w.killEntity(biche, null);
  const res = [...w.map.resources.values()].find((r) => r.gibier === 'deer'), corps = corpsDe(res, w.time + 0.5);
  check('la carcasse reste où la bête est tombée, tournée comme elle ; sa chute se joue', corps.aspect === 'doe' && corps.x === x && corps.y === y && corps.cap === 2.2 && Math.abs(corps.depuis - 0.5) < 1e-9, JSON.stringify(corps));
  const repris = [...restoreWorld(JSON.parse(JSON.stringify(serializeWorld(w)))).map.resources.values()].find((r) => r.gibier === 'deer'), apres = corpsDe(repris, w.time);
  check('une partie reprise la retrouve à terre, sans rejouer sa chute', apres.aspect === 'doe' && apres.x === x && apres.cap === 2.2 && apres.depuis === Infinity, JSON.stringify(apres));
  const vieille = corpsDe({ gibier: 'pig', tx: 3, ty: 5, variant: 2 }, 0);
  check('une sauvegarde d’avant, sans le corps : au milieu de sa case', vieille.aspect === 'pig' && vieille.x === 3.5 * TILE && vieille.y === 5.5 * TILE && vieille.depuis === Infinity);
  check('dépecée, elle diminue sans disparaître', resteDe({ amount: 140, max: 140 }) === 1 && resteDe({ amount: 0, max: 140 }) > 0.7);
}

console.log('\n--- Les bêtes en volume (vue à 360°) ---');
{
  const registre = JSON.parse(fs.readFileSync(path.join(JEU, 'assets/vue360/modeles.json'), 'utf8')), lire = (f) => new Uint8Array(zlib.inflateSync(fs.readFileSync(path.join(JEU, 'assets/vue360', f))));
  for (const [nom, cle] of [['cerf', 'deer'], ['biche', 'doe'], ['cochon', 'pig']]) {
    const r = registre[nom];
    if (!r) { check(`${nom} : son modèle est livré`, false); continue; }
    const m = demeler(lire(`${nom}.bin`), r), os = demelerGestes(lire(`${nom}-gestes.bin`), r);
    let faux = 0;
    for (let i = 0; i < r.n; i++) { let s = 0; for (let k = 0; k < 4; k++) { s += m.parts[i * 4 + k]; if (m.attaches[i * 4 + k] >= r.os) faux++; } if (s !== 255) faux++; }
    check(`${nom} : chaque point tient à ses os, et leurs parts font un tout`, faux === 0, `${r.n} points, ${r.os} os`);
    // Une rotation garde les longueurs : chaque ligne d'une matrice est de longueur un.
    let ecart = 0;
    for (let i = 0; i < os.length; i += 4) ecart = Math.max(ecart, Math.abs(Math.hypot(os[i], os[i + 1], os[i + 2]) - 1));
    check(`${nom} : ses gestes se relisent, sans rien étirer`, ecart < 0.002, `écart ${ecart.toFixed(5)}`);
    const attendus = MODELES[cle].gestes.filter((g) => !g.endsWith('-virage')).sort().join();
    check(`${nom} : les mêmes gestes que ses planches`, Object.keys(r.gestes).sort().join() === attendus, Object.keys(r.gestes).join(', '));
    // Une boucle se referme : de la dernière image à la première, l'écart n'est pas plus grand qu'ailleurs.
    const par = r.os * 12, pas = (a, b) => { let d = 0; for (let k = 0; k < par; k++) d = Math.max(d, Math.abs(os[a * par + k] - os[b * par + k])); return d; };
    check(`${nom} : ses boucles se referment`, Object.values(r.gestes).every(([debut, n, , boucle]) => { if (!boucle) return true; let max = 0; for (let i = 0; i < n - 1; i++) max = Math.max(max, pas(debut + i, debut + i + 1)); return pas(debut + n - 1, debut) <= max * 1.25; }));
  }
  const p = formeDePoisson();
  check('le poisson : une forme fermée sur elle-même, une unité de long', p.facettes.every((i) => i < p.places.length / 3) && Math.min(...p.places) > -0.65 && Math.max(...p.places) <= 0.5 && p.parties.length === (p.places.length / 3) * 2, `${p.facettes.length / 3} facettes`);
}
console.log(echecs ? `\n❌ ${echecs} test(s) en échec` : '\n✅ Le troupeau se porte bien');
process.exit(echecs ? 1 : 0);
