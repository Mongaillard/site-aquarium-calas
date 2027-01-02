// ---------------------------------------------------------------------------
// Le récit d'une mission d'histoire, le temps de la partie : il arrête le
// monde, lève le rideau sur une petite scène (js/scenes.js), la montre
// (js/scenes-ecran.js), puis rend la partie telle qu'elle était — au même
// endroit, au même zoom, à la même seconde.
// ---------------------------------------------------------------------------

import { TILE } from './config.js';
import { Scene, placeDeLaScene } from './scenes.js';
import { EcranDeScene } from './scenes-ecran.js';
import { heureDe, sceneDe } from './histoire-scenes.js';
import { nomDeTroupe, prevoirTroupe, spriteDe } from './sprites.js';

/** Combien de temps on attend les images des acteurs derrière le rideau, en secondes : au-delà, on joue sans. */
const ATTENTE = 5;
/** Le rideau : le carton du titre, puis le temps de se lever et de tomber. */
const CARTON = 2.1, LEVER = 0.7, TOMBER = 0.35;
/** Au-delà, une image de retard n'avance pas la scène d'autant : elle reprend où elle en était. */
const PAS_MAX = 0.08;

/** Où se joue une scène, sur la carte de cette partie : au pied de son feu s'il y en a un, sinon là où il y a de la place. */
export function lieuDeLaScene(monde, script) {
  const s = monde.scenario, l = (s && s.lieux[script.ou]) || (s && s.lieux.moi) || monde.map.startPositions[monde.humanIndex];
  const feu = s ? s.feux().find((f) => Math.hypot(f.x - l.x, f.y - l.y) < TILE * 2) : null;
  if (feu) return { ou: { tx: l.tx, ty: l.ty }, foyer: feu };
  // (Près d'une base, de la place, il n'y en a qu'à quelques pas ; ailleurs, le lieu est déjà une clairière.)
  const base = monde.buildings.some((b) => !b.dead && Math.hypot(b.x - l.x, b.y - l.y) < TILE * 6);
  const p = placeDeLaScene(monde.map, l.tx, l.ty + (base ? 3 : 0), base ? 9 : 3);
  return { ou: { tx: p.tx, ty: p.ty }, foyer: script.foyer ? { x: p.tx * TILE + TILE / 2, y: p.ty * TILE + TILE / 2, allume: false } : null };
}

export class Recit {
  /** `jeu` : la partie (js/main.js) — son monde, sa caméra, son rendu, ses sons. */
  constructor(jeu) {
    this.jeu = jeu;
    this.scene = null;
    this.ecran = null;
    this.phase = '';
    this.t = 0;
  }

  get enCours() { return !!this.scene; }

  /**
   * Joue la scène de ce moment de la mission (`debut`, le numéro d'une étape, `fin`), puis appelle `apres` ; `mission` : celle d'une autre, pour l'épilogue.
   * Rend faux — et n'appelle rien — quand la mission n'a rien à raconter à ce moment-là.
   */
  jouer(moment, apres = () => {}, mission = this.jeu.scenario.ref.id) {
    const { world, camera } = this.jeu, script = sceneDe(mission, String(moment));
    if (!script || this.scene) return false;
    this.heure = heureDe(mission, String(moment)); this.momentCourant = String(moment);
    return this.lancer(script, { apres, titre: moment === 'debut' ? this.jeu.titreDuRecit() : null, rester: moment === 'fin' || moment === 'epilogue', camera, world });
  }

  lancer(script, { apres, titre = null, rester = false, camera, world }) {
    const { ou, foyer } = lieuDeLaScene(world, script);
    const t = camera.tour;
    this.vue = { x: camera.x, y: camera.y, zoom: camera.zoom, az: t ? t.versAz : 0, el: t ? t.versEl : 0 };
    this.scene = new Scene(world, script, { ou, foyer, camera, fini: () => this.vers('tombe'), bruit: (nom) => this.jeu.audio.play(nom) });
    this.ecran = new EcranDeScene({ heure: this.heure, toucher: () => { if (this.phase === 'joue') this.scene.toucher(); else if (this.phase === 'carton') this.vers('leve'); }, passer: () => this.scene.passer(), bruit: () => this.jeu.audio.play('click') });
    this.place = { x: this.scene.x, y: this.scene.y };
    this.apres = apres; this.rester = rester; this.avecTitre = !!titre;
    if (titre) this.ecran.titre(titre.dessus, titre.nom);
    this.ecran.rideau(1);
    // (Vue à 360° : on la remet de face — la scène est écrite vue du sud, et la bulle tient le bas de l'écran.)
    if (t) t.aller(0);
    for (const [type, civ] of this.scene.troupes()) prevoirTroupe(type, civ);
    this.vers('attend');
    return true;
  }

  vers(phase) { this.phase = phase; this.t = 0; }

  /** Les images des acteurs sont-elles là ? En vue à 360°, leurs modèles aussi. */
  pret() {
    const v = this.jeu.vue;
    return this.scene.troupes().every(([type, civ]) => {
      const s = spriteDe(type, civ);
      if (this.jeu.camera.tour && v && v.demander) v.demander(nomDeTroupe(type, civ));
      return s && !s.attente;
    });
  }

  /** Une image de plus (js/main.js, à la place de la simulation). `dessiner` : peint la partie telle qu'elle est. */
  image(realDt, dessiner) {
    const dt = Math.min(PAS_MAX, realDt), { scene, ecran } = this;
    this.jeu.renderer.foyerDeScene = scene.foyer;
    this.jeu.renderer.enScene = true;
    this.jeu.renderer.placeDeScene = this.place;
    this.t += realDt;
    if (this.phase === 'attend') {
      // (Le carton du titre se lit pendant que les images arrivent.)
      if (this.t > 0.15 && (this.pret() || this.t > ATTENTE)) this.vers(this.avecTitre ? 'carton' : 'leve');
      scene.cadrer(1);
    } else if (this.phase === 'carton') {
      if (this.t > CARTON) this.vers('leve');
    } else if (this.phase === 'leve') {
      const f = Math.min(1, this.t / LEVER);
      ecran.rideau(1 - f);
      if (f >= 1) { ecran.titre('', ''); this.vers('joue'); }
    } else if (this.phase === 'joue') {
      scene.avancer(dt);
    } else if (this.phase === 'tombe') {
      ecran.dessiner(null);
      ecran.rideau(this.t / TOMBER);
      if (this.t >= TOMBER + 0.05) { this.finir(); if (!this.scene) { dessiner(); return; } }
    }
    if (this.phase === 'joue') ecran.dessiner(scene.replique);
    // La lumière : celle de l'heure, et autour du feu sacré, quand il brûle, celle du feu.
    const feu = scene.foyer, { camera } = this.jeu, p = feu && camera.worldToScreen(feu.x, feu.y);
    this.lueur = this.lueur || 0;
    if (feu) this.lueur += ((feu.allume ? 1 : 0) - this.lueur) * (1 - Math.exp(-dt / 0.5));
    ecran.eclairer(p, this.lueur, camera.zoom * TILE);
    this.scene.montrer(() => dessiner());
  }

  /** Le rideau est tombé : la partie se retrouve comme on l'avait laissée. */
  finir() {
    const { camera } = this.jeu, v = this.vue, { ecran, apres, rester } = this;
    this.scene.ranger();
    this.jeu.renderer.foyerDeScene = null;
    this.jeu.renderer.enScene = false;
    this.jeu.renderer.placeDeScene = null;
    this.scene = null; this.ecran = null; this.phase = ''; this.lueur = 0;
    // (La mission est finie : on reste là où l'histoire s'achève, l'écran de fin s'ouvre par-dessus.)
    if (!rester) {
      camera.zoom = v.zoom;
      if (camera.tour) camera.tour.aller(v.az, v.el);
      camera.centerOn(v.x, v.y);
    }
    ecran.fondre();
    apres();
  }

  /** La partie se ferme au milieu d'une scène. */
  fermer() { if (this.ecran) this.ecran.retirer(); this.scene = null; this.ecran = null; }
}
