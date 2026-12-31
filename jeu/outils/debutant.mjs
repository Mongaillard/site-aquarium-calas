#!/usr/bin/env node
// ---------------------------------------------------------------------------
// Un joueur ordinaire contre l'ordinateur : gagne-t-il assez souvent ?
//
//     npm run debutant                                  → Express, 40 cartes, le joueur ordinaire, les trois difficultés
//     npm run debutant -- escarmouche,express 60        → d'autres formats, un autre nombre de cartes
//     npm run debutant -- express 60 debutant,bon       → d'autres joueurs (PROFILS, ci-dessous)
//     npm run debutant -- express 60 ordinaire facile,normal,ligue1,ligue3
//                                                       → d'autres adversaires : une difficulté, ou l'ordinateur d'une ligue
//     npm run debutant -- express 60 ordinaire normal+2 → l'adversaire adouci de deux crans (js/adversaire.js)
//     npm run debutant -- --serie 20 express 40 ordinaire normal
//                                                       → 40 joueurs qui enchaînent 20 parties, l'adversaire s'adaptant
//                                                         de l'une à l'autre comme dans le jeu
//     npm run debutant -- --serie 20 express 40 ordinaire classe
//                                                       → de même en partie classée, depuis la première ligue
//     npm run debutant -- --retouche "D.easy.gatherBonus = 0.6" express 40 ordinaire facile
//                                                       → un réglage retouché : `D` est DIFFICULTIES (js/config.js), `A`
//                                                         ADVERSAIRE et `E` l'échelle des ligues (js/progression-config.js)
//     GRAINES=880011 npm run debutant                   → d'autres cartes : un réglage se confirme là où il n'a pas été cherché
//     COEURS=1, JSON=1                                  → un seul processeur ; le bilan en JSON
//
// Le joueur est simulé : il voit la partie comme le jeu la connaît, mais il n'a que ses doigts. Un seul geste à la
// fois, à un rythme d'homme ; il démarre en retard, regarde ailleurs, laisse des ouvriers les bras ballants, met du
// temps à voir qu'on l'attaque, ne bat jamais en retraite et attaque avec peu de monde. Ce qu'il fait de chaque geste —
// quel bâtiment, quel emplacement, quel métier — vient de l'ordinateur du jeu (js/ai.js), qui sert ici de bon sens.
//
// Ce n'est donc PAS un vrai joueur : les profils sont des hypothèses, écrites en tête de fichier pour qu'on puisse les
// discuter. L'outil dit bien ce qui change d'un réglage à l'autre, à joueur égal, et pourquoi l'on perd (rasé, ou battu
// au temps) ; le chiffre absolu, seules de vraies parties le diront. Un biais connu : il compte les squelettes des
// Sans-Repos comme des soldats entiers, et envoie donc avec eux des vagues deux fois trop faibles.
//
// À 60 parties, un taux se lit à douze points près ; à 200, à sept. Aucune dépendance : Node seul.
// ---------------------------------------------------------------------------

import path from 'node:path';
import os from 'node:os';
import { fileURLToPath } from 'node:url';
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads';

const ICI = fileURLToPath(import.meta.url);
const RACINE = path.join(path.dirname(ICI), '..');

/**
 * Les joueurs. Les durées sont en secondes de jeu.
 *   depart     : le temps de regarder l'écran avant le premier geste
 *   rythme     : le temps entre deux gestes, en moyenne (un geste : toucher, choisir, toucher)
 *   distrait   : la part des gestes qui ne servent à rien — bouger la vue, relire, se tromper
 *   discerne   : la part des gestes où il choisit le plus urgent ; les autres se prennent au hasard parmi ce qui est faisable
 *   reflexe    : le temps de voir que sa base est attaquée, et d'y envoyer ses soldats
 *   lot        : combien d'ouvriers oisifs il remet au travail d'un geste
 *   parGeste   : combien d'unités il lance d'affilée dans un bâtiment
 *   ouvriers   : le nombre d'ouvriers qui lui paraît suffisant
 *   vague      : le nombre de soldats qui lui paraît suffisant pour attaquer
 *   pouvoir    : le temps entre deux coups d'œil au pouvoir de son peuple (0 : il n'y pense pas)
 *   recherche  : va-t-il à la Forge ?
 */
export const PROFILS = {
  debutant: { nom: 'Débutant', depart: 14, rythme: 6, distrait: 0.35, discerne: 0.4, reflexe: 10, lot: 2, parGeste: 1, ouvriers: 9, vague: 5, pouvoir: 0, recherche: false },
  ordinaire: { nom: 'Ordinaire', depart: 7, rythme: 4, distrait: 0.22, discerne: 0.65, reflexe: 6, lot: 3, parGeste: 2, ouvriers: 13, vague: 7, pouvoir: 60, recherche: false },
  bon: { nom: 'Bon joueur', depart: 3, rythme: 2.2, distrait: 0.1, discerne: 0.85, reflexe: 3, lot: 5, parGeste: 3, ouvriers: 18, vague: 10, pouvoir: 20, recherche: true },
};

// --- Le joueur simulé ----------------------------------------------------------

/** Fabrique la classe du joueur : elle hérite de l'ordinateur du jeu, chargé seulement là où l'on joue. */
async function joueurSimule() {
  const [{ AIPlayer }, { TILE, UNIT_TYPES, BUILDING_TYPES, DIFFICULTIES, TECHS }, { STATE }, { canAfford, dist2 }, { userDuPouvoir }] = await Promise.all(
    ['js/ai.js', 'js/config.js', 'js/entities.js', 'js/utils.js', 'js/ai-pouvoirs.js'].map((f) => import(path.join(RACINE, f))));

  return class Joueur extends AIPlayer {
    constructor(world, index, profil) {
      super(world, index, { ...DIFFICULTIES.normal, maxVillagers: profil.ouvriers });
      this.profil = profil;
      this.prochainGeste = profil.depart * (0.7 + 0.6 * this.rng.next());
      this.vuLe = 0;            // depuis quand des ennemis sont dans sa base, sans qu'il ait réagi
      this.pouvoirVu = 0;
    }

    /** (Ses unités vont où il les envoie : le jeu ne lui signale pas les zones battues.) */
    releverZones() { this.zones = []; }

    update(dt) {
      if (this.world.gameOver || this.player.defeated) return;
      this.timer -= dt;
      if (this.timer > 0) return;
      this.timer = 0.5;
      const t = this.world.time, p = this.profil;
      this.survey();
      const menace = this.findThreat();
      if (!menace) this.vuLe = 0; else if (!this.vuLe) this.vuLe = t;
      if (t < this.prochainGeste) return;
      this.prochainGeste = t + p.rythme * (0.6 + 0.8 * this.rng.next());
      // Sa base est attaquée, et il l'a vu : ses soldats y vont, avant tout le reste.
      if (menace && t - this.vuLe >= p.reflexe && this.defendre(menace)) return;
      if (this.rng.next() < p.distrait) return;
      const gestes = this.gestes().filter(Boolean);
      if (!gestes.length) return;
      const geste = this.rng.next() < p.discerne ? gestes[0] : gestes[Math.floor(this.rng.next() * gestes.length)];
      geste();
    }

    get soldats() { return this.army.filter((u) => !u.def.heal && u.type !== 'scout' && !u.garrisonedIn); }

    /** Tous ses soldats qui ne se battent pas déjà marchent sur l'intrus. */
    defendre(menace) {
      const troupe = this.soldats.filter((u) => u.state === STATE.IDLE || u.state === STATE.MOVE);
      if (!troupe.length) return false;
      this.world.formationMove(troupe, menace.x, menace.y, true);
      return true;
    }

    /** Ce qu'il pourrait faire à cet instant, du plus urgent au moins urgent. */
    gestes() {
      const { world, player, townCenter: tc, profil: p } = this;
      const libre = player.popCap - player.pop;
      const oisifs = this.villagers.filter((v) => v.state === STATE.IDLE && !v.garrisonedIn);
      const plan = this.nextBuilding();
      const batir = plan && canAfford(player.resources, BUILDING_TYPES[plan].cost)
        && this.buildings.filter((b) => !b.complete).length < 2 ? () => this.batir(plan) : null;
      const seuls = this.buildings.filter((b) => !b.complete && !this.villagers.some((v) => v.state === STATE.BUILD && v.target === b));
      const casernes = this.completed.filter((b) => b.def.trains && b.type !== 'towncenter' && b.type !== 'port' && b.queue.length < 2 && this.aFormer(b));
      return [
        libre <= 1 && plan === 'house' ? batir : null,
        oisifs.length ? () => this.occuper(oisifs.slice(0, world.time < 40 ? 99 : p.lot)) : null,   // (au départ : tous d'un coup)
        tc && tc.complete && tc.queue.length < 1 && this.villagers.length < p.ouvriers && libre > 0 && canAfford(player.resources, UNIT_TYPES.villager.cost)
          ? () => { for (let i = 0; i < p.parGeste; i++) world.trainUnit(tc, 'villager'); } : null,
        this.assaut_(),
        casernes.length && libre > 0 ? () => {
          const b = casernes[Math.floor(this.rng.next() * casernes.length)], type = this.aFormer(b);
          for (let i = 0; i < p.parGeste; i++) world.trainUnit(b, type);
        } : null,
        plan === 'house' && libre <= 1 ? null : batir,
        seuls.length ? () => { for (const v of this.pickBuilders(seuls[0], 2)) v.buildAt(seuls[0]); } : null,
        tc && this.villagers.length >= Math.min(p.ouvriers, 12) && world.canAdvanceAge(tc).ok ? () => world.advanceAge(tc) : null,
        p.pouvoir && world.time - this.pouvoirVu > p.pouvoir ? () => { this.pouvoirVu = world.time; userDuPouvoir(world, this.index); } : null,
        p.recherche ? this.recherche() : null,
      ];
    }

    /** Une troupe que ce bâtiment peut former et qu'il peut payer, au hasard. */
    aFormer(b) {
      const types = b.def.trains.filter((t) => !['priest', 'ram', 'scout'].includes(t) && this.world.canTrain(b, t).ok);
      return types.length ? types[Math.floor(this.rng.next() * types.length)] : null;
    }

    occuper(oisifs) {
      const parts = { food: 0.42, wood: 0.35, gold: 0.23 };
      const metiers = { food: 0, wood: 0, gold: 0 };
      for (const v of this.villagers) { const m = this.jobOf(v); if (metiers[m] !== undefined) metiers[m]++; }
      const total = Math.max(1, metiers.food + metiers.wood + metiers.gold + oisifs.length);
      // (D'un geste, tout le lot va au même endroit — sauf au départ, où il partage.)
      let voulu = this.mostNeeded(metiers, parts, total);
      for (const v of oisifs) {
        if (this.world.time < 40) voulu = this.mostNeeded(metiers, parts, total);
        if (this.assignJob(v, voulu)) metiers[voulu]++;
      }
    }

    batir(type) {
      const place = this.findSpot(type);
      if (!place) return;
      const chantier = this.world.placeBuilding(this.index, type, place.tx, place.ty, []);
      if (chantier) for (const v of this.pickBuilders(chantier, 2)) v.buildAt(chantier);
      this.prochainGeste += this.profil.rythme;   // (choisir, placer, confirmer : deux gestes)
    }

    /** L'attaque : assez de soldats au camp pour partir, ou une troupe oisive au loin à relancer. */
    assaut_() {
      const { world, townCenter: tc, profil: p } = this;
      const oisifs = this.soldats.filter((u) => u.state === STATE.IDLE && !this.gardes.has(u.id));
      const chez = (u) => tc && dist2(u.x, u.y, tc.x, tc.y) < (TILE * 16) ** 2;
      const auCamp = oisifs.filter(chez), auLoin = oisifs.filter((u) => !chez(u));
      // (Prise de positions : quatre soldats y vont, et y restent.)
      const position = world.positions.length ? this.objectifPosition() : null;
      if (position) {
        const troupe = [...auCamp, ...auLoin];
        if (troupe.length < Math.min(4, p.vague)) return null;
        return () => { for (const u of troupe) this.gardes.set(u.id, position.id); world.formationMove(troupe, position.x, position.y + TILE * 1.5, true); };
      }
      const troupe = auCamp.length >= p.vague ? [...auCamp, ...auLoin] : auLoin.length >= 3 ? auLoin : null;
      if (!troupe) return null;
      return () => {
        const cible = this.pickAttackTarget(troupe);
        if (cible) world.commandUnits(troupe, cible.x, cible.y, { cible, garde: true });
      };
    }

    recherche() {
      const forge = this.completed.find((b) => b.type === 'blacksmith' && b.queue.length === 0);
      const tech = forge && Object.keys(TECHS).find((t) => !this.player.techs.has(t) && this.world.canResearch(forge, t).ok);
      return tech ? () => this.world.researchTech(forge, tech) : null;
    }
  };
}

// --- Une partie -----------------------------------------------------------------

/**
 * « normal », « normal+2 », « ligue3 », « ligue3+1 », « classe » : l'adversaire dit en un mot. Rend { difficulte, ligue, cran } — la
 * ligue vaut zéro en partie libre, null pour « classe » : celle du joueur, qui monte de partie en partie (`--serie`).
 */
export function adversaireDit(nom) {
  const m = /^(facile|normal|difficile|classe|ligue(\d+))(?:\+(\d+))?$/.exec(nom);
  if (!m) return null;
  return {
    difficulte: { facile: 'easy', normal: 'normal', difficile: 'hard' }[m[1]] || null,
    ligue: m[1] === 'classe' ? null : m[2] ? Math.max(1, Number(m[2])) : 0, cran: Number(m[3] || 0),
  };
}

/** Les réglages de la partie contre lui, pour ce joueur : ceux que donne le jeu (js/progression.js, reglagesDePartie). */
function reglagesContre({ difficulte, ligue }, p, { reglagesDePartie, PROGRESSION, ECHELLE, rivalDeLaLigue }) {
  if (ligue === 0) return { difficulty: difficulte, ...reglagesDePartie(p, 'libre', difficulte) };
  const n = p.ligue;
  // (Un joueur arrivé là a monté ses troupes communes au plafond, pas les autres.)
  for (const [type, t] of Object.entries(PROGRESSION.troupes)) if (p.troupes[type] && t.categorie === 'commune') p.troupes[type].niveau = PROGRESSION.ligues[n - 1].plafond;
  return { ...reglagesDePartie(p, 'classe'), difficulty: ECHELLE[n - 1].difficulte, recolteAdverse: ECHELLE[n - 1].recolte, rival: rivalDeLaLigue(n).id };
}

function jouer({ format, profil, graine, peuples }, r, { World, Joueur, GAME_MODES }) {
  const equipes = GAME_MODES[format].equipes;
  const parPlace = (paire) => (equipes && Array.isArray(paire) ? equipes.map((e) => paire[e === equipes[0] ? 0 : 1]) : paire);
  const monde = new World({
    ...r, mode: format, seed: graine, civs: parPlace(peuples),
    niveaux: parPlace(r.niveaux), troupesInterdites: parPlace(r.troupesInterdites), troupesEnPlus: parPlace(r.troupesEnPlus),
  });
  monde.ais.push(new Joueur(monde, 0, PROFILS[profil]));
  let premiereVague = null, premierIntrus = null, soldatsAlors = 0, premierSoldat = null;
  const plafond = GAME_MODES[format].timeLimit ? 25 * 60 : 40 * 60;
  const tc = monde.buildings.find((b) => b.playerIndex === 0 && b.type === 'towncenter');
  const soldats = () => monde.units.filter((u) => !u.dead && u.playerIndex === 0 && !u.isVillager && !u.isAnimal && u.type !== 'scout' && !u.def.naval).length;
  for (let pas = 1; !monde.gameOver && monde.time < plafond; pas++) {
    monde.update(1 / 20);
    if (pas % 20) continue;
    monde.events.length = 0;
    if (premiereVague === null && monde.ais.some((a) => a.index !== 0 && !monde.allies(a.index, 0) && a.waveCount > 0)) premiereVague = monde.time;
    if (premierSoldat === null && soldats() > 0) premierSoldat = monde.time;
    // (L'attaque arrive : au moins trois soldats ennemis à moins de seize cases du bâtiment principal.)
    if (premierIntrus === null && monde.units.filter((u) => !u.dead && !u.isAnimal && !u.isVillager && u.type !== 'scout' && !monde.allies(u.playerIndex, 0)
      && Math.hypot(u.x - tc.x, u.y - tc.y) < 16 * 32).length >= 3) { premierIntrus = monde.time; soldatsAlors = soldats(); }
  }
  const fin = monde.gameOver;
  const issue = !fin ? 'inacheve' : fin.victory ? 'victoire' : fin.winner === -1 ? 'egalite' : 'defaite';
  const face = equipes ? equipes.findIndex((e) => e !== equipes[0]) : 1;
  return {
    issue, auTemps: !!(fin && fin.timeUp), auxPoints: !!(fin && fin.positions), duree: monde.time, premiereVague, premierIntrus, soldatsAlors, premierSoldat,
    scores: fin && fin.scores ? [fin.scores[0], fin.scores[face]] : null,
    detail: fin && fin.detail ? [fin.detail[0], fin.detail[face]] : null,
    pertes: [monde.players[0].stats.lost, monde.players[face].stats.lost], formees: [monde.players[0].stats.trained, monde.players[face].stats.trained],
    perdante: fin && !fin.victory && fin.scores ? fin.scores[0] < fin.scores[face] : null,
  };
}

/** Une partie seule, contre cet adversaire à ce cran. */
export function partieSeule(tache, outils) {
  const dit = adversaireDit(tache.adversaire), p = outils.profilNeuf();
  if (dit.ligue) { p.ligue = p.plusHauteLigue = dit.ligue; p.elo = outils.PROGRESSION.ligues[dit.ligue - 1].seuil; }
  p.adversaire = { cran: dit.cran, serie: 0 };
  return [jouer(tache, reglagesContre(dit, p, outils), outils)];
}

/** Un joueur qui enchaîne : sa fiche suit de partie en partie, avec les règles du jeu — sa ligue aussi, contre « classe ». */
function enchainer(tache, outils) {
  const dit = adversaireDit(tache.adversaire), suite = [];
  let p = outils.profilNeuf();
  for (let n = 0; n < tache.serie; n++) {
    const { cran } = p.adversaire, { ligue } = p;
    const r = jouer({ ...tache, graine: tache.graine + n * 104729 }, reglagesContre(dit, p, outils), outils);
    const partie = { issue: r.issue === 'inacheve' ? 'egalite' : r.issue, duree: r.duree, format: tache.format, jour: '2026-12-30', contreOrdinateur: 'echelle' };
    p = (dit.ligue === null ? outils.appliquerResultat(p, partie) : outils.compterPourLAdversaire(p, partie)).profil;
    suite.push({ ...r, cran, ligue });
  }
  return suite;
}

/** Le jeu, chargé une fois : ce qu'il faut à une partie. `retouche` : un réglage changé avant la première (voir en tête). */
export async function outilsDuBanc(retouche = '') {
  const [{ World }, { GAME_MODES, DIFFICULTIES }, { PROGRESSION }, progression, { ADVERSAIRE }, { rivalDeLaLigue }, Joueur] = await Promise.all([
    ...['js/game.js', 'js/config.js', 'js/progression-config.js', 'js/progression.js', 'js/adversaire.js', 'js/rivaux.js'].map((f) => import(path.join(RACINE, f))), joueurSimule()]);
  // (L'échelle du jeu est figée : une retouche porte sur cette copie.)
  const ECHELLE = PROGRESSION.echelle.map((e) => ({ ...e }));
  if (retouche) new Function('D', 'A', 'E', `'use strict';${retouche}`)(DIFFICULTIES, ADVERSAIRE, ECHELLE);
  return { World, GAME_MODES, PROGRESSION, ECHELLE, rivalDeLaLigue, ...progression, Joueur };
}

async function lot(taches) {
  const outils = await outilsDuBanc(taches[0].retouche);
  return taches.map((tache) => (tache.serie ? enchainer(tache, outils) : partieSeule(tache, outils)));
}

// --- Le banc --------------------------------------------------------------------

const moyenne = (liste) => (liste.length ? liste.reduce((a, b) => a + b, 0) / liste.length : 0);
const horloge = (s) => (s ? `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}` : '—');

/** Ce que disent ces parties, en une ligne. */
export function resume(parties) {
  const n = parties.length, de = (f) => parties.filter(f).length, part = (k, total = n) => (total ? Math.round((100 * k) / total) : 0);
  const defaites = parties.filter((r) => r.issue === 'defaite');
  const vues = parties.filter((r) => r.premierIntrus !== null);
  return {
    parties: n, victoires: part(de((r) => r.issue === 'victoire')), egalites: part(de((r) => r.issue === 'egalite' || r.issue === 'inacheve')),
    rase: part(defaites.filter((r) => !r.auTemps && !r.auxPoints).length, defaites.length), auTemps: part(defaites.filter((r) => r.auTemps || r.auxPoints).length, defaites.length),
    defaites: defaites.length, duree: moyenne(parties.map((r) => r.duree)),
    vague: moyenne(vues.map((r) => r.premierIntrus)), soldats: moyenne(vues.map((r) => r.soldatsAlors)), attaque: part(vues.length),
    scores: [0, 1].map((k) => Math.round(moyenne(parties.filter((r) => r.scores).map((r) => r.scores[k])))),
    pertes: [0, 1].map((k) => Math.round(moyenne(parties.map((r) => r.pertes[k])))),
    formees: [0, 1].map((k) => Math.round(moyenne(parties.map((r) => r.formees[k])))),
  };
}

if (!isMainThread && workerData && workerData.debutant) {
  parentPort.postMessage(await lot(workerData.debutant));
} else if (isMainThread && process.argv[1] && path.resolve(process.argv[1]) === ICI) {
  const { peuplesOfferts, GAME_MODES } = await import(path.join(RACINE, 'js/config.js'));
  const args = process.argv.slice(2);
  const option = (nom, defaut) => { const i = args.indexOf(`--${nom}`); if (i < 0) return defaut; return args.splice(i, 2)[1]; };
  const serie = Number(option('serie', 0)), retouche = option('retouche', '');
  const [formats = 'express', nombre = '40', joueurs = 'ordinaire', adversaires = 'facile,normal,difficile'] = args;
  for (const f of formats.split(',')) if (!GAME_MODES[f]) { console.error(`Format inconnu : ${f}`); process.exit(1); }
  for (const j of joueurs.split(',')) if (!PROFILS[j]) { console.error(`Joueur inconnu : ${j} (${Object.keys(PROFILS).join(', ')})`); process.exit(1); }
  for (const a of adversaires.split(',')) if (!adversaireDit(a)) { console.error(`Adversaire inconnu : ${a}`); process.exit(1); }
  const depart = Number(process.env.GRAINES) || 3000, peuples = peuplesOfferts().map((c) => c.id), debut = Date.now();
  const cases = [], taches = [], LOT = serie ? 1 : 4;
  for (const format of formats.split(',')) for (const profil of joueurs.split(',')) for (const adversaire of adversaires.split(',')) {
    const c = cases.push({ format, profil, adversaire, suites: [] }) - 1;
    // (Les peuples tournent, le sien et celui d'en face : aucun ne pèse sur le résultat.)
    const cartes = Array.from({ length: Number(nombre) }, (_, i) => ({
      format, profil, adversaire, serie, retouche, graine: depart + i * 7919,
      peuples: [peuples[i % peuples.length], peuples[(i + 1 + Math.floor(i / peuples.length)) % peuples.length]],
    }));
    for (let i = 0; i < cartes.length; i += LOT) taches.push({ c, lot: cartes.slice(i, i + LOT) });
  }
  const ouvrier = async () => {
    for (let t = taches.shift(); t; t = taches.shift()) {
      const r = await new Promise((ok, non) => { const w = new Worker(ICI, { workerData: { debutant: t.lot } }); w.once('message', ok); w.once('error', non); });
      cases[t.c].suites.push(...r);
    }
  };
  await Promise.all(Array.from({ length: Number(process.env.COEURS) || Math.min(2, os.cpus().length) }, ouvrier));
  if (process.env.JSON) console.log(JSON.stringify(cases.map((c) => ({ ...c, suites: undefined, ...resume(c.suites.flat()) }))));
  else {
    if (retouche) console.log(`(réglage retouché : ${retouche})`);
    for (const c of cases) {
      const r = resume(c.suites.flat());
      console.log(`${GAME_MODES[c.format].name.padEnd(18)} ${PROFILS[c.profil].nom.padEnd(10)} ${c.adversaire.padEnd(11)} ${String(r.victoires).padStart(3)} % de victoires sur ${r.parties}`
        + `${r.egalites ? `, ${r.egalites} % d’égalités ou sans fin` : ''} · défaites : ${r.rase} % rasé, ${r.auTemps} % au temps · ${horloge(r.duree)} de jeu`
        + ` · première attaque à ${horloge(r.vague)} (${r.attaque} % des parties), ${r.soldats.toFixed(1)} soldats pour la recevoir`
        + ` · scores ${r.scores.join('/')} · pertes ${r.pertes.join('/')} · formées ${r.formees.join('/')}`);
      if (!serie) continue;
      // Les défaites de suite, et où en est l'adoucissement, partie après partie.
      const plusLongue = c.suites.map((s) => { let m = 0, k = 0; for (const x of s) { k = x.issue === 'defaite' ? k + 1 : 0; m = Math.max(m, k); } return m; });
      const compte = (n) => plusLongue.filter((x) => x === n).length;
      console.log(`    plus longue suite de défaites, sur ${c.suites.length} joueurs : ${[...new Set(plusLongue)].sort((a, b) => a - b).map((n) => `${n} → ${compte(n)}`).join(' · ')}`);
      console.log(`    victoires partie après partie : ${Array.from({ length: serie }, (_, n) => Math.round((100 * c.suites.filter((s) => s[n].issue === 'victoire').length) / c.suites.length)).join(' ')}`);
      if (c.adversaire === 'classe') console.log(`    ligue moyenne partie après partie : ${Array.from({ length: serie }, (_, n) => moyenne(c.suites.map((s) => s[n].ligue)).toFixed(1)).join(' ')}`);
      console.log(`    cran moyen partie après partie : ${Array.from({ length: serie }, (_, n) => moyenne(c.suites.map((s) => s[n].cran)).toFixed(1)).join(' ')}`);
    }
    console.log(`  ${Math.round((Date.now() - debut) / 1000)} s de calcul`);
  }
}
