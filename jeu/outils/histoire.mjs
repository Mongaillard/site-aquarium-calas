#!/usr/bin/env node
// ---------------------------------------------------------------------------
// Les missions d'histoire (js/histoire.js), jouées par un joueur automatique
// qui suit leurs consignes : il mène le héros où il faut, chasse ceux qui
// gardent un lieu, escorte le convoi, bâtit, récolte, défend, rase.
//
//     npm run histoire                         → les vingt-quatre missions
//     npm run histoire -- atlPhare borGeant    → celles-là
//     npm run histoire -- --long atlPhare      → avec ce qui arrive, à quelle seconde
//     npm run histoire -- --mou                → un joueur qui traîne : il forme tard, il attaque tard
//
// Un repère pour régler, pas une mesure de la difficulté : il dit qu'une
// mission se gagne sans rien d'exceptionnel, en combien de temps, et ce
// qu'elle coûte. Aucune dépendance : Node seul. Compter deux minutes en tout.
// ---------------------------------------------------------------------------

import { fileURLToPath } from 'node:url';
import { World } from '../js/game.js';
import { optionsDeScenario, etoilesDe } from '../js/scenarios.js';
import { MISSIONS } from '../js/histoire.js';
import { TILE } from '../js/config.js';
import { STATE } from '../js/entities.js';

const d = (a, b) => Math.hypot(a.x - b.x, a.y - b.y) / TILE;
/** Joue une mission jusqu'au bout (ou `max` secondes) ; rend ce qu'il en est. */
export function jouer(id, { max = 1100, mou = false } = {}) {
  const w = new World({ ...optionsDeScenario({ id }, []), difficulty: 'normal' }), s = w.scenario, moi = w.humanIndex, j = w.players[moi];
  const journal = []; let dernier = -99, tour = 0;
  const envoyer = (us, l) => { if (us.length) w.formationMove(us, l.x, l.y, true); };
  while (!w.gameOver && w.time < max) {
    for (let i = 0; i < 20 && !w.gameOver; i++) w.update(1 / 20);
    for (const e of w.drainEvents()) if (['etape', 'chef', 'vague'].includes(e.type)) journal.push(`${Math.round(w.time)}s ${e.type}${e.numero ?? e.etape ?? ''}`);
    if (w.gameOver || ++tour % 3) continue;
    const heros = s.leHeros(), tous = s.miennes().filter((u) => !u.garrisonedIn), but = s.but;
    const armee = tous.filter((u) => !u.isVillager && u !== heros && u.type !== but.qui);
    const ennemis = s.troupes(), centre = s.centre();
    // L'économie, toute simple.
    if (centre) {
      const ouvriers = tous.filter((u) => u.isVillager);
      const voulu = but.genre === 'recolter' ? [but.quoi, but.quoi, 'gold', but.quoi, but.quoi, 'food'] : ['food', 'food', 'wood', 'gold', 'food', 'wood', 'gold'];
      ouvriers.forEach((v, i) => { if (v.state === STATE.IDLE || (but.genre === 'recolter' && !v._but)) { v._but = true; w.assignVillager(v, voulu[i % voulu.length]); } });
      if (ouvriers.length < (but.genre === 'recolter' ? 12 : 9) && centre.queue.length === 0) w.trainUnit(centre, 'villager');
      if (w.time > (mou ? 60 : 20)) for (const b of w.buildings.filter((b) => b.playerIndex === moi && b.complete && !b.dead && b.queue.length === 0 && b.type !== 'towncenter')) for (const t of ['archer', 'militia', 'scout', 'spearman']) if (w.canTrain(b, t).ok) { w.trainUnit(b, t); break; }
      if (but.genre === 'batir' && !w.buildings.some((b) => b.playerIndex === moi && !b.complete)) {
        for (let r = 4; r < 9; r++) { const a = w.time * 7 + r; const tx = Math.round(centre.tx + Math.cos(a) * r), ty = Math.round(centre.ty + Math.sin(a) * r); if (w.canPlace(moi, but.quoi, tx, ty)) { const q = w.placeBuilding(moi, but.quoi, tx, ty, ouvriers.slice(0, 3)); if (q) break; } }
      }
    }
    const abri = s.garde ? w.byId.get(s.garde) : centre;
    const proche = (o, r) => ennemis.filter((e) => d(e, o) < r).sort((a, b) => d(a, o) - d(b, o))[0];
    const libres = armee.filter((u) => u.state === STATE.IDLE || u.state === STATE.MOVE);
    const lieu = but.lieu && s.lieux[but.lieu];
    const groupe = [...armee, ...(heros ? [heros] : [])];
    const regroupe = heros && armee.length ? armee.filter((u) => d(u, heros) < 6).length / armee.length : 1;
    if (w.time - dernier < 5) continue;
    dernier = w.time;
    const menace = abri && proche(abri, 12);
    if (menace) { envoyer([...libres, ...(heros && heros.type !== 'priest' ? [heros] : [])], menace); continue; }
    if (but.genre === 'rejoindre') {
      const garde = proche(heros, 7);
      if (garde && armee.length) envoyer(groupe, garde); else if (regroupe > 0.5 || !armee.length || id === 'kazNinja') { envoyer(armee, lieu); w.commandUnits([heros], lieu.x, lieu.y); } else w.formationMove(armee, heros.x, heros.y, false);
    } else if (but.genre === 'prendre') {
      const pr = proche(heros || armee[0], 8);
      if (!centre || armee.length >= 6 || !pr) envoyer(groupe.filter((u) => u.type !== 'priest' || armee.length < 3), pr && d(pr, heros) < 8 ? pr : lieu);
    } else if (but.genre === 'escorter') {
      const convoi = s.miennes(but.qui), pr = proche(heros, 9);
      if (pr) { envoyer(groupe, pr); w.commandUnits(convoi, convoi[0].x, convoi[0].y); } else { envoyer(groupe, lieu); const arr = groupe.filter((u) => u.type !== 'priest').every((u) => d(u, lieu) < 6) || regroupe > 0.6; if (arr) for (const c of convoi) if (d(c, heros) > 3) w.commandUnits([c], heros.x, heros.y); if (d(heros, lieu) < 3) w.commandUnits(convoi, lieu.x, lieu.y); }
    } else if (but.genre === 'raser' || but.genre === 'vaincre') {
      const bat = s.batimentsDuCamp().filter((b) => but.genre === 'raser' || b.type === 'towncenter').sort((a, b) => d(a, heros) - d(b, heros))[0];
      if (armee.length >= (centre ? (mou ? 16 : 12) : 1) || (armee.some((u) => d(u, bat) < 12) && armee.length > 4)) { const pr = proche(armee[0], 7); if (pr) envoyer(groupe, pr); else for (const u of groupe) if (u.type !== 'priest') u.attackEntity(bat); else w.commandUnits([u], bat.x, bat.y + 6 * TILE); }
      else if (centre) envoyer(armee, { x: centre.x, y: centre.y + 3 * TILE });
    } else if (but.genre === 'abattre') {
      const m = s.monstre(); if (m && centre && d(m, centre) < 14) envoyer(groupe.filter((u) => u.type !== 'priest'), m);
    }
  }
  const g = w.gameOver, b = s.bilan(g || {});
  const r = { id, victoire: !!(g && g.victory), raison: g ? g.scenario.raison : 'trop long', temps: Math.round(w.time), pertes: b.pertes, heros: b.heros, centre: b.centre, etoiles: etoilesDe(s.def, b).map((x) => (x ? '★' : '·')).join(''), etape: s.etape + 1, journal };
  return r;
}
if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const args = process.argv.slice(2), mou = args.includes('--mou'), long = args.includes('--long'), voulues = args.filter((a) => MISSIONS[a]);
  for (const id of voulues.length ? voulues : Object.keys(MISSIONS)) {
    const r = jouer(id, { mou });
    console.log(id.padEnd(13), r.victoire ? 'gagnée' : 'PERDUE', r.etoiles, `étape ${r.etape}`, String(r.raison).padEnd(8), `${r.temps} s`.padStart(7), ` pertes ${r.pertes}`, ` héros ${r.heros} %`, ` centre ${r.centre} %`, long ? `\n    ${r.journal.join(' · ')}` : '');
  }
}
