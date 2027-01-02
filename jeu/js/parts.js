// ---------------------------------------------------------------------------
// Les parts : la moitié des ouvriers aux vivres, un tiers au bois, le reste à
// l'or — le joueur règle des pourcentages (js/barre-bas.js), le monde les tient.
//
// Au réglage, les ouvriers en trop à un poste changent de poste, le moins
// possible. Ensuite, plus personne n'est dérangé à son travail : seuls ceux
// qui n'ont rien à faire (sortis du Centre-Ville, chantier fini, filon vidé)
// rejoignent le poste le plus en retard. Un ordre donné au doigt n'est donc
// jamais défait. Les bâtisseurs et ceux qui sont à l'abri ne comptent pas.
//
// Tout se passe dans le pas de simulation, sans hasard : deux appareils qui
// appliquent le même ordre (js/ordres.js) gardent le même monde.
// ---------------------------------------------------------------------------

import { TILE } from './config.js';
import { dist2 } from './utils.js';
import { villagerTask } from './entities.js';
import { txt } from './langue.js';

export const POSTES = ['food', 'wood', 'gold'];
export const PARTS_DE_DEPART = { food: 50, wood: 30, gold: 20 };
const RYTHME = 0.5;        // secondes de jeu entre deux relevés
const PATIENCE = 4;        // … et après un relevé où personne n'a pu être placé
const RAPPEL = 60;         // un même manque ne se redit pas avant

/** Trois nombres entiers qui font cent. */
export function partsLisibles(p) {
  return !!p && typeof p === 'object' && POSTES.every((t) => Number.isInteger(p[t]) && p[t] >= 0 && p[t] <= 100)
    && POSTES.reduce((s, t) => s + p[t], 0) === 100;
}

/** Combien d'ouvriers par poste, pour `n` ouvriers : au plus fort reste, sans les postes `taris`. */
export function comptesVoulus(n, parts, taris = null) {
  const postes = POSTES.filter((t) => parts[t] > 0 && !(taris && taris.has(t)));
  const total = postes.reduce((s, t) => s + parts[t], 0), out = { food: 0, wood: 0, gold: 0 };
  if (!total || n <= 0) return out;
  const restes = postes.map((t) => { const juste = (n * parts[t]) / total; out[t] = Math.floor(juste + 1e-9); return { t, reste: juste - out[t], part: parts[t] }; });
  restes.sort((a, b) => b.reste - a.reste || b.part - a.part);
  let aPlacer = n - postes.reduce((s, t) => s + out[t], 0);
  for (let i = 0; aPlacer > 0; i++, aPlacer--) out[restes[i % restes.length].t]++;
  return out;
}

/** Les ouvriers que les parts concernent, par poste ; `idle` : ceux qui attendent. */
function releve(world, index) {
  const r = { food: [], wood: [], gold: [], idle: [] };
  for (const u of world.units) {
    if (u.dead || u.playerIndex !== index || !u.isVillager) continue;
    const tache = villagerTask(u);
    if (r[tache]) r[tache].push(u);
  }
  return r;
}

/** Le poste le plus en retard sur ce qu'il devrait avoir, ou null s'il n'y en a pas. */
function plusEnRetard(voulus, comptes) {
  let choix = null, retard = 0;
  for (const t of POSTES) { const d = voulus[t] - comptes[t]; if (d > retard) { retard = d; choix = t; } }
  return choix;
}

/**
 * Règle les parts d'un joueur, et envoie aussitôt ses ouvriers. `parts` à null : on arrête de les tenir, chacun
 * reste où il est. Rend { envoyes, manque } — ceux qui ont changé de poste, les ressources introuvables à portée.
 */
export function repartir(world, index, parts) {
  const player = world.players[index];
  if (!player) return null;
  if (!parts) { player.parts = null; return { envoyes: 0, manque: [] }; }
  if (!partsLisibles(parts)) return null;
  player.parts = { ...parts };
  player.partsApres = 0;
  const r = releve(world, index), taris = new Set(), chemins = new Map();
  const comptes = { food: r.food.length, wood: r.wood.length, gold: r.gold.length };
  const n = comptes.food + comptes.wood + comptes.gold + r.idle.length;
  let envoyes = 0;
  // (Au plus un tour par ouvrier, et un par ressource introuvable.)
  for (let tour = 0; tour < n + POSTES.length; tour++) {
    const voulus = comptesVoulus(n, parts, taris), vers = plusEnRetard(voulus, comptes);
    if (!vers) break;
    // D'où le prendre : ceux qui attendent, sinon le poste le plus en trop.
    let de = r.idle.length ? 'idle' : null, trop = 0;
    if (!de) for (const t of POSTES) { const d = comptes[t] - voulus[t]; if (d > trop) { trop = d; de = t; } }
    if (!de) break;
    const qui = lePlusProche(world, r[de], vers, index, chemins);
    if (!qui) { taris.add(vers); continue; }
    r[de].splice(r[de].indexOf(qui), 1);
    if (!world.assignVillager(qui, vers)) { taris.add(vers); r[de].push(qui); continue; }
    if (de !== 'idle') comptes[de]--;
    comptes[vers]++;
    r[vers].push(qui);
    envoyes++;
  }
  return { envoyes, manque: [...taris] };
}

/** Parmi ces ouvriers, celui qui a le moins de chemin à faire (les bras chargés livrent d'abord : ils passent après). */
function lePlusProche(world, ouvriers, type, index, chemins) {
  let mieux = null, court = Infinity;
  for (const v of ouvriers) {
    const cle = `${v.id}:${type}`;   // (personne ne bouge pendant le réglage : chaque chemin se mesure une fois)
    let d = chemins.get(cle);
    if (d === undefined) {
      const res = world.findNearestResource(v.x, v.y, type, 40 * TILE, index);
      d = Infinity;
      if (res) {
        const x = res.kind === 'building' ? res.x : (res.tx + 0.5) * TILE, y = res.kind === 'building' ? res.y : (res.ty + 0.5) * TILE;
        d = Math.sqrt(dist2(v.x, v.y, x, y)) + (v.carry.amount >= 1 ? 6 * TILE : 0);
      }
      chemins.set(cle, d);
    }
    if (d < court) { court = d; mieux = v; }
  }
  return mieux;
}

/** À chaque pas : ceux qui n'ont rien à faire rejoignent le poste le plus en retard. */
export function tenirLesParts(world, player, dt) {
  // (L'horloge du monde bat la mesure : une partie reprise retombe sur les mêmes pas.)
  if (Math.floor(world.time / RYTHME) === Math.floor((world.time - dt) / RYTHME) || world.time < (player.partsApres || 0)) return;
  const r = releve(world, player.index);
  if (!r.idle.length) return;
  const comptes = { food: r.food.length, wood: r.wood.length, gold: r.gold.length }, taris = new Set();
  const n = comptes.food + comptes.wood + comptes.gold + r.idle.length;
  for (const v of r.idle) {
    for (let essai = 0; essai < POSTES.length; essai++) {
      // (Un joueur qui a déplacé du monde à la main : tous les postes peuvent être servis ; on va alors au plus demandé.)
      const vers = plusEnRetard(comptesVoulus(n, player.parts, taris), comptes)
        || POSTES.filter((t) => player.parts[t] > 0 && !taris.has(t)).sort((a, b) => player.parts[b] - player.parts[a])[0];
      if (!vers) break;
      if (world.assignVillager(v, vers)) { comptes[vers]++; break; }
      taris.add(vers);
    }
    if (POSTES.every((t) => taris.has(t) || !player.parts[t])) { player.partsApres = world.time + PATIENCE; break; }
  }
  for (const t of taris) direLeManque(world, player, t);
}

/** « Plus de nourriture à portée » : dit au joueur de l'appareil, une fois par minute au plus. */
function direLeManque(world, player, type) {
  if (player.index !== world.humanIndex) return;
  player.manqueDit = player.manqueDit || {};
  if (world.time - (player.manqueDit[type] ?? -RAPPEL) < RAPPEL) return;
  player.manqueDit[type] = world.time;
  world.pushEvent({ type: 'notice', text: { food: txt('Plus de nourriture à portée — construisez une ferme'), wood: txt('Plus de bois à portée — explorez la carte'), gold: txt('Plus d’or à portée — explorez la carte') }[type] });
}
