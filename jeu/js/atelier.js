// ---------------------------------------------------------------------------
// L'atelier : dessiner sa carte au doigt. On y voit la carte telle qu'on la
// jouera — le même dessin (js/render.js), les mêmes arbres, les mêmes bêtes, les
// deux capitales à leur place —, sans qu'aucune partie ne tourne.
//
// Un doigt peint, deux doigts déplacent et zooment. Ce que chaque outil change
// est dans js/pinceau.js ; ici, l'écran : la palette, le geste, et le sol qui se
// refait derrière le doigt. La carte s'enregistre toute seule (js/cartes.js).
// ---------------------------------------------------------------------------

import { TILE } from './config.js';
import { TERRAIN } from './map.js';
import { World } from './game.js';
import { Camera, Renderer } from './render.js';
import { InputController } from './input.js';
import { Pinceau, LARGEURS } from './pinceau.js';
import { carteLue, dansUnCamp, NOM_MAX, PLACE_DU_CAMP } from './carte-dessinee.js';
import { betesDe, rangerCarte } from './cartes.js';
import { paysageDe } from './climats.js';
import { iconeSVG } from './icones.js';
import { clamp } from './utils.js';
import { txt } from './langue.js';

/** Le nom d'un sol, d'après la nappe qui le peint sous ce climat (js/climats.js). */
const nomDuSol = (nappe) => ({
  grass: txt('Herbe'), grassDark: txt('Maquis'), dirt: txt('Terre'), sand: txt('Sable'), water: txt('Eau'),
  jungle: txt('Jungle'), jungleSombre: txt('Sous-bois'), plage: txt('Plage'), desert: txt('Dunes'), reg: txt('Cailloux'),
  toundra: txt('Toundra'), lande: txt('Lande'), greve: txt('Grève'), neige: txt('Neige'), neigeRase: txt('Neige rase'), greveFroide: txt('Grève'),
}[nappe] || nappe);

const SOLS = [['herbe', TERRAIN.GRASS], ['broussaille', TERRAIN.GRASS_DARK], ['terre', TERRAIN.DIRT], ['sable', TERRAIN.SAND], ['eau', TERRAIN.WATER]];
/** Les sols qu'offre un climat : [{ outil, nom, case }]. Deux terrains sous la même nappe ne font qu'un outil : au doigt, rien ne les distinguerait. */
export function solsDuClimat(climat) {
  const { nappes } = paysageDe(climat), vues = new Set();
  return SOLS.filter(([, t]) => !vues.has(nappes[t]) && vues.add(nappes[t])).map(([outil, t]) => ({ outil, nom: nomDuSol(nappes[t]), case: SOLS.findIndex((s) => s[0] === outil) }));
}

/** La planche des outils (assets/atelier/outils.webp) : une rangée par climat, puis la rangée commune. */
const RANGEES = ['prairie', 'tropiques', 'desert', 'toundra', 'neige'];
const vignette = (colonne, rangee) => `<i class="at-image" style="background-position:${colonne * 20}% ${rangee * 20}%"></i>`;
/** Les pinceaux larges servent à tout, sauf à ce qui se pose un par un. */
const UN_PAR_UN = new Set(['main', 'poissons', 'camp0', 'camp1']);

const TRACES = {
  main: 'M12 2l3.5 4H13v5h5V8.500l4 3.500-4 3.500V13h-5v5h2.500L12 22l-3.500-4H11v-5H6v2.500L2 12l4-3.500V11h5V6H8.500z',
  gomme: 'M15.500 3.200a2 2 0 012.800 0l2.700 2.700a2 2 0 010 2.800L12.700 17H20v2.600H7.200l-4-4a2 2 0 010-2.800zM8.300 17h.9l3-3-4.200-4.200-3 3z',
};
const trace = (nom) => `<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="${TRACES[nom]}"/></svg>`;

/** Combien de cases tient l'écran en largeur, au plus loin : au-delà, le sol à garder en mémoire pèserait trop pour un téléphone. */
const LARGEUR_MAX = 52;
const DELAI_DU_TRAIT = 90, REFAIRE_LE_SOL = 150, ENREGISTRER = 700;

export class Atelier {
  /**
   * `carte` : le document à ouvrir ; `civs` : les deux peuples, pour leurs capitales. `quandOnSort(carte)`,
   * `quandOnJoue(carte)` : rien d'autre ne sort d'ici. Lève une erreur si la carte ne se lit pas.
   */
  constructor({ carte, civs, audio = null, finesse = 3, quandOnSort = () => {}, quandOnJoue = () => {} }) {
    const lue = carteLue(carte);
    if (!lue) throw new Error('carte illisible');
    Object.assign(this, { audio, quandOnSort, quandOnJoue, vivant: true });
    this.champs = { id: lue.id, nom: lue.nom, taille: lue.taille, climat: lue.climat };
    this.ecouteurs = new AbortController();
    this.world = new World({ atelier: true, carte, mode: 'classique', civs, seed: lue.graine });
    this.pinceau = new Pinceau(this.world.map, betesDe(lue));
    this.monter();
    this.camera = new Camera(this.world);
    this.renderer = new Renderer(this.toile, this.world, this.camera);
    this.renderer.reglerFinesse(finesse);
    this.renderer.recuissons = 2;
    this.renderer.initMinimap(this.mini);
    this.input = new InputController(this.toile, this);
    this.capitales = [];
    this.animaux = new Map();
    this.poserLesCapitales();
    this.suivreLesBetes();
    this.solVu = this.world.map.terrain.slice();   // le sol tel qu'il est dessiné : ce qui s'en écarte se voile en attendant
    this.fraiches = new Map();
    this.aRefaire = null;
    this.dernierSol = 0;
    this.doigt = null;
    this.choisir('sol', 'eau');   // (l'herbe, sur une page blanche, ne montrerait rien)
    this.tailler();
    const c = this.pinceau.camps[0], m = this.world.map.pixelWidth / 2;
    // (On ouvre entre son camp et le milieu : là où il y a à faire, sa capitale en vue.)
    this.camera.zoom = clamp(this.renderer.width / (24 * TILE), this.camera.minZoom, this.camera.maxZoom);
    this.camera.centerOn((c.tx + 0.5) * TILE * 0.75 + m * 0.25, (c.ty + 0.5) * TILE * 0.75 + m * 0.25);
    this.dire(txt('Un doigt peint. Deux doigts déplacent la carte et zooment.'), 6000);
    this.avant = performance.now();
    this.boucle = this.boucle.bind(this);
    requestAnimationFrame(this.boucle);
  }

  // --- L'écran ---------------------------------------------------------------

  monter() {
    const n = document.createElement('div'), { signal } = this.ecouteurs;
    n.id = 'atelier';
    n.innerHTML = `
      <canvas class="at-toile"></canvas>
      <header class="at-tete">
        <button class="icon-btn" data-at="sortir" aria-label="${txt('Retour')}">${iconeSVG('retour', 20)}</button>
        <input class="at-nom" type="text" maxlength="${NOM_MAX}" enterkeyhint="done" autocomplete="off" spellcheck="false" aria-label="${txt('Nom de la carte')}">
        <button class="icon-btn" data-at="annuler" aria-label="${txt('Défaire')}">${iconeSVG('defaire', 20)}</button>
        <button class="icon-btn at-refaire" data-at="retablir" aria-label="${txt('Refaire')}">${iconeSVG('defaire', 20)}</button>
        <button class="btn primary at-jouer" data-at="jouer">${txt('Jouer')}</button>
      </header>
      <canvas class="at-mini" width="160" height="160" aria-label="${txt('La carte entière')}"></canvas>
      <p class="at-mot hidden" role="status"></p>
      <footer class="at-palette">
        <div class="at-onglets" role="tablist"></div>
        <div class="at-outils"></div>
        <div class="at-largeurs"></div>
      </footer>`;
    document.body.append(n);
    this.noeud = n;
    const de = (s) => n.querySelector(s);
    this.toile = de('.at-toile'); this.mini = de('.at-mini'); this.mot = de('.at-mot'); this.nom = de('.at-nom'); this.palette = de('.at-palette');
    this.nom.value = this.champs.nom;
    this.nom.addEventListener('change', () => this.nommer(this.nom.value), { signal });
    this.nom.addEventListener('keydown', (e) => { if (e.key === 'Enter') this.nom.blur(); }, { signal });
    n.addEventListener('click', (e) => { const b = e.target.closest('[data-at]'); if (b) this.agir(b.dataset.at, b.dataset.arg); }, { signal });
    // (Toucher la carte referme le clavier : sinon il resterait sur la palette.)
    this.toile.addEventListener('pointerdown', () => this.nom.blur(), { signal });
    const sauter = (e) => {
      if (e.type === 'pointermove' && !e.buttons) return;
      const r = this.mini.getBoundingClientRect(), { map } = this.world;
      this.camera.centerOn(clamp((e.clientX - r.left) / r.width, 0, 1) * map.pixelWidth, clamp((e.clientY - r.top) / r.height, 0, 1) * map.pixelHeight);
    };
    for (const geste of ['pointerdown', 'pointermove']) this.mini.addEventListener(geste, sauter, { signal });
    window.addEventListener('resize', () => this.tailler(), { signal });
    const partir = () => { if (document.visibilityState === 'hidden') this.garder(true); };
    document.addEventListener('visibilitychange', partir, { signal });
    window.addEventListener('pagehide', () => this.garder(true), { signal });
  }

  tailler() {
    const { camera, renderer } = this;
    renderer.resize();
    // Plus loin que dans une partie : on dessine mieux ce qu'on voit d'ensemble.
    const { w } = this.world.map, large = renderer.width / (Math.min(w + 4, LARGEUR_MAX) * TILE);
    camera.minZoom = Math.min(camera.minZoom, large);
    camera.maxZoom = 1.6;
    // La carte doit pouvoir sortir de sous la barre du haut et de sous la palette.
    camera.hautOccupe = Math.max(0, this.noeud.querySelector('.at-tete').getBoundingClientRect().bottom - 40);
    camera.basOccupe = Math.max(0, renderer.height - this.palette.getBoundingClientRect().top - 40);
    camera.clampPosition();
  }

  dire(message, duree = 3200) {
    clearTimeout(this.minuterieDuMot);
    this.mot.textContent = message.replace(/ (?=[:;!?])/g, '\u00a0');   // (un « : » ne commence jamais une ligne)
    this.mot.classList.remove('hidden');
    this.minuterieDuMot = setTimeout(() => this.mot.classList.add('hidden'), duree);
  }

  // --- La palette --------------------------------------------------------------

  onglets() {
    const rangee = Math.max(0, RANGEES.indexOf(this.champs.climat));
    return [
      { id: 'main', nom: txt('Déplacer'), signe: trace('main'), outils: [{ outil: 'main' }] },
      { id: 'sol', nom: txt('Sol'), signe: vignette(0, rangee), outils: solsDuClimat(this.champs.climat).map((s) => ({ ...s, image: vignette(s.case, rangee), plein: true })) },
      { id: 'nature', nom: txt('Nature'), signe: vignette(5, rangee), outils: [
        { outil: 'bois', nom: txt('Arbres'), image: vignette(5, rangee) }, { outil: 'or', nom: txt('Or'), image: vignette(0, 5) }, { outil: 'baies', nom: txt('Baies'), image: vignette(1, 5) }] },
      { id: 'betes', nom: txt('Bêtes'), signe: vignette(3, 5), outils: [
        { outil: 'cerfs', nom: txt('Cerfs'), image: vignette(3, 5) }, { outil: 'cochons', nom: txt('Cochons'), image: vignette(4, 5) }, { outil: 'poissons', nom: txt('Poissons'), image: vignette(2, 5) }] },
      { id: 'camps', nom: txt('Camps'), signe: iconeSVG('towncenter', 22), outils: [
        { outil: 'camp0', nom: txt('Votre camp'), image: `<i class="at-camp bleu">${iconeSVG('towncenter', 30)}</i>` }, { outil: 'camp1', nom: txt('Adversaire'), image: `<i class="at-camp rouge">${iconeSVG('towncenter', 30)}</i>` }] },
      { id: 'gomme', nom: txt('Gomme'), signe: trace('gomme'), outils: [{ outil: 'gomme' }] },
    ];
  }

  /** Un onglet, et l'outil qu'on y avait laissé (le premier sinon). */
  choisir(onglet, outil) {
    const onglets = this.onglets(), o = onglets.find((x) => x.id === onglet) || onglets[1];
    this.onglet = o.id;
    this.gardes = this.gardes || {};
    this.outil = (o.outils.find((x) => x.outil === (outil || this.gardes[o.id])) || o.outils[0]).outil;
    this.gardes[o.id] = this.outil;
    if (this.largeur === undefined) this.largeur = 1;
    const de = (s) => this.noeud.querySelector(s);
    de('.at-onglets').innerHTML = onglets.map((x) => `<button role="tab" class="at-onglet ${x.id === o.id ? 'active' : ''}" aria-selected="${x.id === o.id}" data-at="onglet" data-arg="${x.id}">${x.signe}<b>${x.nom}</b></button>`).join('');
    const consigne = {
      main: txt('Un doigt déplace la carte. Deux doigts zooment.'),
      gomme: txt('Efface les arbres, l’or, les baies, les poissons et les bêtes. Le sol reste.'),
    }[o.id];
    de('.at-outils').innerHTML = consigne ? `<p class="at-consigne">${consigne}</p>`
      : o.outils.map((x) => `<button class="at-outil ${x.plein ? 'plein' : ''} ${x.outil === this.outil ? 'active' : ''}" aria-pressed="${x.outil === this.outil}" data-at="outil" data-arg="${x.outil}">${x.image}<b>${x.nom}</b></button>`).join('');
    const tailles = [txt('Petit pinceau'), txt('Pinceau moyen'), txt('Grand pinceau')];
    de('.at-largeurs').innerHTML = UN_PAR_UN.has(this.outil) ? '' : `<button class="at-largeur" aria-label="${tailles[this.largeur]}" data-at="largeur" data-arg="${(this.largeur + 1) % LARGEURS.length}"><i style="width:${9 + this.largeur * 11}px;height:${9 + this.largeur * 11}px"></i><b>${txt('Taille')}</b></button>`;
    this.suivreLesRetours();
  }

  suivreLesRetours() {
    this.noeud.querySelector('[data-at="annuler"]').disabled = !this.pinceau.passe.length;
    this.noeud.querySelector('[data-at="retablir"]').disabled = !this.pinceau.avenir.length;
  }

  agir(quoi, arg) {
    this.audio?.resume?.(); this.audio?.play?.('click');
    if (quoi === 'onglet') this.choisir(arg);
    else if (quoi === 'outil') { this.choisir(this.onglet, arg); if (arg === 'poissons') this.dire(txt('Touchez l’eau, au large : un banc par toucher.')); if (arg.startsWith('camp')) this.dire(txt('Touchez là où le camp doit être.')); }
    else if (quoi === 'largeur') { this.largeur = Number(arg); this.choisir(this.onglet, this.outil); }
    else if (quoi === 'annuler' || quoi === 'retablir') { if (this.pinceau[quoi]()) this.change(); }
    else if (quoi === 'sortir') { const carte = this.garder(true); this.fermer(); this.quandOnSort(carte); }
    else if (quoi === 'jouer') this.quandOnJoue(this.garder(true));
  }

  nommer(nom) {
    this.champs.nom = nom.replace(/\s+/g, ' ').trim().slice(0, NOM_MAX) || this.champs.nom;
    this.nom.value = this.champs.nom;
    this.garder(true);
  }

  // --- Le doigt (js/input.js) ----------------------------------------------------

  /** Un doigt, ici, est toujours un outil : la main aussi en est un. */
  get buildMode() { return this.outil; }
  setSelectionBox() {}
  tapAt() {}
  boxSelect() {}
  commandAt() {}
  vibrate() {}
  onEscape() {}
  deleteSelected() {}
  focusIdleVillager() {}
  focusTownCenter() {}
  togglePause() {}

  caseSous(x, y) {
    const p = this.camera.screenToWorld(x, y);
    return { tx: Math.floor(p.x / TILE), ty: Math.floor(p.y / TILE), x: p.x, y: p.y };
  }

  poserLeDoigt(x, y) { this.doigt = { x, y, depuis: performance.now(), peint: false, cases: 0 }; }

  menerLeDoigt(x, y, glisse) {
    const d = this.doigt;
    if (!d) return;   // (le doigt resté posé après un zoom à deux doigts : ce n'est plus un pinceau)
    if (this.outil === 'main') { this.camera.panByScreen(x - d.x, y - d.y); d.x = x; d.y = y; return; }
    d.x = x; d.y = y;
    if (glisse || d.peint) this.peindre();
  }

  leverLeDoigt(x, y) {
    const d = this.doigt;
    this.doigt = null;
    if (!d || this.outil === 'main') return;
    if (this.outil.startsWith('camp')) { this.lacherLeCamp(x, y); return; }
    if (!d.peint) { this.doigt = d; d.x = x; d.y = y; this.peindre(); this.doigt = null; }
    if (this.pinceau.finir()) this.change(); else { if (!d.cases) this.expliquer(x, y); if (this.aGarder) this.change(); }
  }

  confirmBuild(x, y) { this.leverLeDoigt(x, y); }

  /** Un second doigt : c'était un zoom, le trait à peine commencé s'efface. */
  lacherLeTrace() {
    if (!this.doigt) return;
    this.doigt = null;
    this.pinceau.lacher();
    if (this.aGarder) this.change();
    if (this.outil.startsWith('camp')) this.poserLesCapitales();
  }

  peindre() {
    const d = this.doigt;
    if (this.outil.startsWith('camp')) { this.menerLeCamp(d.x, d.y); d.peint = true; return; }
    if (!d.peint) { this.pinceau.commencer(); d.peint = true; }
    const c = this.caseSous(d.x, d.y);
    d.cases += this.pinceau.passer(this.outil, c.tx, c.ty, UN_PAR_UN.has(this.outil) ? 0 : this.largeur);
  }

  /** Rien n'a changé sous le doigt : dire pourquoi, si ce n'est pas que c'était déjà fait. */
  expliquer(x, y) {
    const { tx, ty } = this.caseSous(x, y), { map } = this.world, eau = map.inBounds(tx, ty) && map.terrain[map.idx(tx, ty)] === TERRAIN.WATER;
    if (!map.inBounds(tx, ty) || this.outil === 'gomme') return;
    const sol = SOLS.some(([o]) => o === this.outil);
    if (this.outil === 'poissons') this.dire(eau ? txt('Trop près de la rive ou d’un autre banc.') : txt('Les poissons se posent dans l’eau.'));
    else if (dansUnCamp(this.pinceau.camps, tx, ty) && (!sol || this.outil === 'eau')) this.dire(txt('Autour d’un camp, la place reste libre.'));
    else if (!sol && eau) this.dire(txt('Ici, c’est de l’eau : posez d’abord de la terre.'));
  }

  menerLeCamp(x, y) {
    const b = this.capitales[Number(this.outil.at(-1))], { tx, ty } = this.caseSous(x, y);
    Object.assign(b, { tx: tx - 1, ty: ty - 1, x: (tx + 0.5) * TILE, y: (ty + 0.5) * TILE });
  }

  lacherLeCamp(x, y) {
    const { tx, ty } = this.caseSous(x, y), k = Number(this.outil.at(-1)), pose = this.pinceau.poserLeCamp(k, tx, ty);
    if (this.pinceau.finir()) this.change(); else this.poserLesCapitales();
    if (pose && Math.hypot(pose.tx - tx, pose.ty - ty) > 2) this.dire(txt('Au plus près : un camp ne tient ni au bord de la carte, ni contre l’autre.'));
  }

  // --- Ce qui suit un trait --------------------------------------------------------

  /** La carte a changé pour de bon : les retours possibles, et l'enregistrement. */
  change() {
    this.suivreLesRetours();
    clearTimeout(this.minuterie);
    // (Pas au milieu d'un trait : il se couperait en deux. Le suivant s'en chargera en finissant.)
    this.minuterie = setTimeout(() => { if (!this.pinceau.trait) this.garder(true); }, ENREGISTRER);
    this.aGarder = true;
  }

  /** La carte telle qu'elle est, rangée. Rend le document. */
  garder(tout = false) {
    clearTimeout(this.minuterie);
    if (this.pinceau.trait) this.pinceau.finir();
    const carte = this.pinceau.ecrire({ ...this.champs, modifiee: Date.now() });
    if (tout && !rangerCarte(carte) && !this.refusDit) { this.refusDit = true; this.dire(txt('Cet appareil refuse d’enregistrer la carte.'), 6000); }
    this.aGarder = false;
    return carte;
  }

  /** La carte ouverte a été complétée ailleurs : on la reprend telle quelle, au même endroit et au même zoom. */
  rouvrir(carte) {
    const lue = carteLue(carte);
    if (!lue || lue.id !== this.champs.id) return;
    this.pinceau.reprendre(lue, betesDe(lue));
    this.change();
  }

  poserLesCapitales() {
    const { world } = this, partir = new Set(this.capitales);
    for (const b of partir) { b.dead = true; world.byId.delete(b.id); }
    world.entities = world.entities.filter((e) => !partir.has(e));
    world.buildings = world.buildings.filter((e) => !partir.has(e));
    this.capitales = this.pinceau.camps.map((c, k) => world.spawnBuilding(k, 'towncenter', c.tx - 1, c.ty - 1, true));
  }

  suivreLesBetes() {
    const { world, animaux } = this, { betes } = this.pinceau, w = world.map.w, partis = new Set();
    for (const [i, a] of animaux) if (betes.get(i) !== a.type) { partis.add(a); animaux.delete(i); world.byId.delete(a.id); }
    if (partis.size) {
      world.entities = world.entities.filter((e) => !partis.has(e));
      world.units = world.units.filter((e) => !partis.has(e));
    }
    for (const [i, type] of betes) if (!animaux.has(i)) animaux.set(i, world.spawnAnimal(type, (i % w + 0.5) * TILE, (Math.floor(i / w) + 0.5) * TILE));
  }

  /** Ce que le pinceau a changé depuis l'image d'avant : les bêtes et les camps aussitôt, le sol quelques fois par seconde. */
  suivreLePinceau(maintenant) {
    const c = this.pinceau.relever(), { terrain } = this.world.map;
    if (c) {
      if (c.betes) this.suivreLesBetes();
      if (c.camps) this.poserLesCapitales();
      for (const i of c.cases) if (terrain[i] !== this.solVu[i]) this.fraiches.set(i, terrain[i]); else this.fraiches.delete(i);
      const r = this.aRefaire;
      if (!r) this.aRefaire = c;
      else {
        r.x0 = Math.min(r.x0, c.x0); r.y0 = Math.min(r.y0, c.y0); r.x1 = Math.max(r.x1, c.x1); r.y1 = Math.max(r.y1, c.y1);
        r.sol = r.sol || c.sol; r.eau = r.eau || c.eau;
      }
      this.renderer.minimapDirty = true;
    }
    const r = this.aRefaire;
    if (r && (!this.pinceau.trait || (r.sol && maintenant - this.dernierSol > REFAIRE_LE_SOL))) {
      this.aRefaire = null;
      this.dernierSol = maintenant;
      if (Number.isFinite(r.x0)) this.renderer.solRepeint(r);
    } else if (!r && this.fraiches.size && !this.renderer.solEnRetard()) {
      this.solVu.set(terrain);
      this.fraiches.clear();
    }
  }

  // --- L'image -----------------------------------------------------------------------

  boucle(maintenant) {
    if (!this.vivant) return;
    const dt = Math.min(0.25, (maintenant - this.avant) / 1000), d = this.doigt;
    this.avant = maintenant;
    this.input.updateKeyboardPan(dt);
    // (Un doigt qui se pose attend un instant avant de peindre : le second doigt d'un zoom arrive juste après lui.)
    if (d && !d.peint && this.outil !== 'main' && maintenant - d.depuis > DELAI_DU_TRAIT) this.peindre();
    this.suivreLePinceau(maintenant);
    try {
      this.renderer.render(dt);
      this.surcouche();
      this.renderer.drawMinimap();
    } catch (erreur) { if (!this.erreurDite) { this.erreurDite = true; console.error('Atelier :', erreur); } }
    requestAnimationFrame(this.boucle);
  }

  /** Par-dessus la carte : le sol tout juste peint, la place des camps, l'anneau du pinceau. */
  surcouche() {
    const { renderer, camera } = this, { ctx, versToile: v } = renderer, { map } = this.world, d = this.doigt;
    ctx.save();
    ctx.setTransform(v.echelle, 0, 0, v.echelle, v.x, v.y);
    ctx.beginPath(); ctx.rect(0, 0, map.pixelWidth, map.pixelHeight); ctx.clip();
    if (this.fraiches.size) {
      const { carte } = renderer.paysage;
      ctx.globalAlpha = 0.6;
      for (const [i, t] of this.fraiches) { ctx.fillStyle = `rgb(${carte[t]})`; ctx.fillRect((i % map.w) * TILE, Math.floor(i / map.w) * TILE, TILE, TILE); }
      ctx.globalAlpha = 1;
    }
    if (this.onglet === 'camps') {
      this.capitales.forEach((b, k) => {
        const n = PLACE_DU_CAMP * 2 + 1, x = b.x - (n * TILE) / 2, y = b.y - (n * TILE) / 2, vif = this.outil === `camp${k}`;
        ctx.fillStyle = k ? 'rgba(226, 71, 43, .16)' : 'rgba(58, 160, 232, .16)';
        ctx.strokeStyle = k ? '#e2472b' : '#3aa0e8';
        ctx.lineWidth = (vif ? 4 : 2) / camera.zoom;
        ctx.setLineDash(vif ? [] : [10 / camera.zoom, 7 / camera.zoom]);
        ctx.fillRect(x, y, n * TILE, n * TILE); ctx.strokeRect(x, y, n * TILE, n * TILE);
      });
      ctx.setLineDash([]);
    } else if (d && this.outil !== 'main') {
      const p = camera.screenToWorld(d.x, d.y), r = ((UN_PAR_UN.has(this.outil) ? 0 : LARGEURS[this.largeur]) + 0.5) * TILE;
      for (const [couleur, trait] of [['rgba(23, 18, 14, .75)', 5], ['#fffaf0', 2.5]]) {
        ctx.strokeStyle = couleur; ctx.lineWidth = trait / camera.zoom;
        ctx.beginPath(); ctx.arc(p.x, p.y, r, 0, Math.PI * 2); ctx.stroke();
      }
    }
    ctx.restore();
  }

  fermer() {
    if (!this.vivant) return;
    if (this.aGarder) this.garder(true);
    this.vivant = false;
    clearTimeout(this.minuterie); clearTimeout(this.minuterieDuMot);
    this.ecouteurs.abort();
    this.renderer.viderTroncons();   // le sol de l'atelier rend sa mémoire tout de suite : une partie va peut-être s'ouvrir
    this.toile.width = this.toile.height = 0;
    this.noeud.remove();
  }
}
