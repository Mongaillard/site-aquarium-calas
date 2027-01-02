// ---------------------------------------------------------------------------
// Point d'entrée : écrans, boucle de jeu à pas fixe, sélection et ordres.
// ---------------------------------------------------------------------------

import {
  TILE, TICKS_PER_SECOND, AGES, DIFFICULTIES, MAP_SIZES, RELIEFS, DEFAULT_RELIEF, CLIMATS, tailleDeCarte, BUILDING_TYPES,
  GAME_MODES, DEFAULT_MODE, GAME_SPEEDS, DEFAULT_SPEED,
  CIVILISATIONS, peuplesOfferts, civDe, ficheDe, nomDe, TAILLE_TROUPES, UNIT_TYPES,
} from './config.js';
import { World, ESSAI_NOMBRE } from './game.js';
import {
  saveGame, loadSave, clearSave, restoreWorld,
  lirePalmares, lignePalmares, inscrireAuPalmares, resumePalmares,
  lireProgression, ecrireProgression, quandLaProgressionSEcrit,
} from './save.js';
import { brancher as brancherRangementDurable, hoteDeLApplication } from './rangement-durable.js';
import { appliquerResultat, reglagesDePartie, issueDePartie, formatConseille, debutant, prochainPalier, prendreCoffreDeRecrue, prochainPalierDeSaison, joursRestants, appliquerScenario, histoiresFinies, scenarioOuvert, compterPourLAdversaire } from './progression.js';
import { scenarioDe, optionsDeScenario, etoilesDe, consigneDe, CHAPITRES } from './scenarios.js';
import { Recit } from './recit.js';
import { htmlFinDeScenario, titreDeScenario } from './defis-ecrans.js';
import { hoteDesRappels, lireReglages as lireRappels, ecrireReglages as ecrireRappels, fautIlDemander, quitterLeJeu, revenirAuJeu, SORTES as SORTES_DE_RAPPELS } from './rappels.js';
import { hoteDesAvis, demanderUnAvis } from './avis.js';
import { matiereDe, banniereDe } from './collections-config.js';
import { EN_MAGASIN, NOM_DU_JEU, nomComplet } from './edition.js';
import { guichetParDefaut, achatEnCours } from './achats.js';
import { txt, accord, traduireLaPage } from './langue.js';
import { installerProgression, reglerPeuple, htmlBandeau, htmlFinDePartie, htmlAujourdhui, jourLocal, versLaLigueSuivante, phraseDuCoffreDeRecrue } from './progression-ecrans.js';
import { etatTemoin, lireTemoin, ecrireTemoin, fermerTemoin, releverTemoin, incidentNonLu, marquerIncidentsLus, phraseIncident } from './save.js';
import { Camera, Renderer } from './render.js';
import { INCLINAISON } from './tour.js';
import { InputController } from './input.js';
import { Guide, partieGuidee } from './guide.js';
import { rivalDeLaLigue, ficheDuRival } from './rivaux.js';
import { cranDeLaPartie } from './adversaire.js';
import { EcranDuGuide } from './guide-ecran.js';
import { UI, FoyersAttaque, toucherArmee, resumeReglages, toucherNouvellePartie, texteDeConsigne } from './ui.js';
import { AudioEngine } from './audio.js';
import { Musique } from './musique.js';
import { villagerTask } from './entities.js';
import { portLePlusProche, capDuPort } from './mer.js';
import { TraceRempart } from './trace-rempart.js';
import { FICHES_DES_GESTES } from './barre-bas.js';
import { POUVOIRS, POUSSIERE } from './pouvoirs.js';
import { rempartSousLeDoigt } from './remparts-dessin.js';
import { dist2, clamp } from './utils.js';
import { iconeSVG } from './icones.js';
import { spriteDe, cadreBatiment, dessinBatiment, chargerSprites, chargerClimat, chargerCivilisation, prevoirTroupe, etatModeles3d } from './sprites.js';
import { climatConnu, imagesDuClimat } from './climats.js';
import { memoireTroupes, entretenirMemoire, rendreVariantes, ficheCiv, imagesDeDepart } from './sprites.js';
import { surveillerLesImages, fichiersRecus } from './chargement.js';
import { proposerLesModeles, raisonDePanne } from './reserve.js';
import { surveillerLImage, reparationPermise, noterLaReparation, repriseApresReparation, garderLeRepere, repereApresCoupure } from './image-coupee.js';
import { carteLue } from './carte-dessinee.js';
import { brancherLesCartes } from './cartes.js';
import { brancherEnLigne, installerEnLigne } from './en-ligne-ecrans.js';
import { brancherCartes, ecranCartes, ecranJouer, echapper } from './cartes-ecrans.js';
import { Atelier } from './atelier.js';
import { DENSITE } from './modele3d.js';
import { Guichet } from './guichet.js';

// La langue d'abord : les textes que la page porte en dur sont traduits avant
// que le code n'y pose quoi que ce soit (js/langue.js). En français, rien ne bouge.
traduireLaPage();

const DT = 1 / TICKS_PER_SECOND;
/** Les identifiants de ces entités : ce qu'un ordre en dit (js/ordres.js). */
const ids = (entites) => entites.map((e) => e.id);
const MAX_CATCHUP = 5;
/** Images par seconde quand rien ne bouge : menu de pause ouvert, partie finie (voir Game.imageDue). */
const IMAGES_FIGEES = 4;

const audio = new AudioEngine();
// La musique de fond passe par le même contexte audio : elle s'accorde à chaque reprise (premier geste, retour sur la page).
const musique = new Musique(audio);
audio.apresReprise = () => musique.accorder();

// Préférence « réaffectation automatique » : conservée d'une partie à l'autre.
const AUTO_WORKERS_KEY = 'aem.autoWorkers';
const SPEED_KEY = 'aem.vitesse';
const SETUP_KEY = 'aem.reglages';
const FINESSE_KEY = 'aem.finesse.v1';
// La partie guidée a été jouée, passée ou remise à plus tard : l'accueil ne la propose plus d'office.
const GUIDE_KEY = 'aem.guide';
/** Intervalle de sauvegarde automatique, en secondes réelles. */
const ZOOM_MAX_360 = 2.4;     // la vue à 360° laisse approcher davantage : ses bâtiments ont le détail pour
const AUTOSAVE_INTERVAL = 30;
/** Intervalle du témoin de coupure (js/save.js), en secondes réelles. */
const TEMOIN_INTERVAL = 5;

function loadAutoWorkers() {
  try { return localStorage.getItem(AUTO_WORKERS_KEY) === '1'; } catch { return false; }
}

function saveAutoWorkers(on) {
  try { localStorage.setItem(AUTO_WORKERS_KEY, on ? '1' : '0'); } catch { /* stockage indisponible */ }
}

function loadSpeed() {
  try {
    const id = localStorage.getItem(SPEED_KEY);
    return GAME_SPEEDS.some((s) => s.id === id) ? id : DEFAULT_SPEED;
  } catch { return DEFAULT_SPEED; }
}

function storeSpeed(id) {
  try { localStorage.setItem(SPEED_KEY, id); } catch { /* stockage indisponible */ }
}

/** Réglages de l'écran d'accueil, retenus d'une partie à l'autre. */
function loadSetup() {
  try { return JSON.parse(localStorage.getItem(SETUP_KEY) || '{}') || {}; } catch { return {}; }
}

function storeSetup(setup) {
  try { localStorage.setItem(SETUP_KEY, JSON.stringify(setup)); } catch { /* stockage indisponible */ }
}

/**
 * Finesse de l'image : « fine » (tous les pixels de l'écran, jusqu'à trois par
 * point) ou « legere » (deux au plus, si le jeu rame ou chauffe). Le choix du
 * joueur est conservé ; le garde-fou automatique, lui, ne retient rien.
 */
function guideVu() {
  try { return localStorage.getItem(GUIDE_KEY) === 'vu'; } catch { return true; }
}

function noterGuideVu() {
  try { localStorage.setItem(GUIDE_KEY, 'vu'); } catch { /* stockage indisponible */ }
}

function loadFinesse() {
  try { return localStorage.getItem(FINESSE_KEY) === 'legere' ? 'legere' : 'fine'; } catch { return 'fine'; }
}

/** Style des personnages (animé, peint, ou l'un des deux essais de 3D) : conservé d'une partie à l'autre. */
export function speedDef(id) {
  return GAME_SPEEDS.find((s) => s.id === id) || GAME_SPEEDS.find((s) => s.id === DEFAULT_SPEED);
}

/**
 * Le pixel (u, v) de l'atlas est-il opaque ? L'illustration d'origine est une
 * <img>, illisible pixel à pixel ; sa variante recolorée est un canvas au même
 * alpha : c'est elle qu'on interroge. Sans canvas du tout, on dit oui.
 * L'ombre portée est à demi transparente : la toucher n'est pas toucher les murs.
 */
function pixelOpaque(sprite, u, v) {
  // (Sans déstructurer : la planche de l'autre camp se fabrique à la lecture.)
  const { bleu } = sprite.variantes;
  const image = bleu && bleu.getContext ? bleu : sprite.variantes.rouge;
  if (!image || !image.getContext) return true;
  // Un canvas verrouillé (image d'une autre origine) refuse la lecture : on
  // retombe alors sur le rectangle entier, comme avant.
  try {
    return image.getContext('2d').getImageData(u | 0, v | 0, 1, 1).data[3] > 128;
  } catch {
    return true;
  }
}

/** Le doigt est-il plus près du milieu de la case touchée (un arbre, un filon) que de cette troupe, debout de ses pieds à sa tête ? */
function plusPresDeLaCase(p, troupe) {
  const case_ = Math.hypot(p.x - (Math.floor(p.x / TILE) + 0.5) * TILE, p.y - (Math.floor(p.y / TILE) + 0.5) * TILE);
  return case_ < Math.hypot(p.x - troupe.x, p.y - clamp(p.y, troupe.y - 20, troupe.y));
}

class Game {
  constructor(options) {
    this.options = options;
    // Reprise d'une partie interrompue : le monde vient de la sauvegarde.
    const repris = options.restore ? restoreWorld(options.restore) : null;
    this.world = repris || new World(options);
    // La partie en ligne qui relaie les ordres (js/partie-en-ligne.js), ou null : seul, ils s'exécutent sur-le-champ. `salle` :
    // les écrans qui l'entourent (js/en-ligne-ecrans.js). En ligne, ni pause, ni vitesse, ni sauvegarde : le relais tient l'heure.
    this.enLigne = options.ligne || null;
    this.salle = options.salle || null;
    if (this.enLigne) this.enLigne.brancher(this.world);
    this.guichet = new Guichet(this.world, this.enLigne);
    // Partie classée (elle compte pour l'Elo, la ligue et les coffres) : dit au
    // lancement, et gardé par la sauvegarde pour une partie reprise.
    this.classee = !!(options.classee || (options.restore && options.restore.classee));
    // Son identifiant : la même partie, reprise dans un autre onglet, ne se compte qu'une fois.
    this.partieId = options.partieId || (options.restore && options.restore.partieId) || null;
    // Partie d'essai d'une troupe à débloquer : elle ne compte nulle part.
    this.essai = this.world.essai;
    // Partie guidée (js/guide.js) : elle ne compte nulle part non plus, et ne s'enregistre pas.
    this.tutoriel = !!this.world.tutoriel;
    // Partie de scénario (js/scenarios.js) : elle ne compte ni au classement ni au palmarès — elle a ses étoiles.
    this.scenario = this.world.scenario;
    // Les images propres à chaque camp (partie neuve ou reprise) ; sans effet pour les Atlantes.
    for (const p of this.world.players) chargerCivilisation(p.civ);
    for (const [type, civ] of this.troupesEnJeu()) if (type === 'deer' || type === 'doe' || type === 'pig') prevoirTroupe(type, civ);   // les hardes, sur la carte dès la première image
    this.canvas = document.getElementById('game');
    // Tous les écouteurs posés sur le DOM partagé (canvas, boutons du HUD,
    // clavier, fenêtre) : une partie terminée les retire d'un coup, sinon elle
    // continue de réagir aux gestes de la suivante.
    this.ecouteurs = new AbortController();
    this.camera = new Camera(this.world);
    this.renderer = new Renderer(this.canvas, this.world, this.camera);
    // La teinture que le joueur a choisie pour ses troupes (js/teintures.js) : de l'apparence, lue au lancement.
    this.renderer.teinture = matiereDe(lireProgression().blason);
    // … et sa bannière, plantée au sol près de son bâtiment principal : ce qu'il porte se voit en partie.
    this.renderer.etendard = banniereDe(lireProgression().blason);
    // Les gestes des ouvriers à l'écran s'entendent : la hache au bois, la pioche à l'or, la cueillette, le marteau au chantier.
    const GESTES = { wood: 'chop', gold: 'mine', food: 'pick', build: 'hammer', craque: 'craque', tombe: 'tombe' };
    this.renderer.surGeste = (quoi) => { if (GESTES[quoi]) audio.play(GESTES[quoi]); };
    this.finesse = loadFinesse();
    this.renderer.reglerFinesse(this.finesse === 'legere' ? 2 : 3);
    // Le garde-fou de cadence a réduit la toile : le zoom de départ, s'il n'a
    // pas été touché, se recale sur le zoom net de cette toile-là.
    this.renderer.surToileReduite = () => this.recalerZoom();
    this.renderer.initMinimap(document.getElementById('minimap'));
    this.audio = audio;
    this.musique = musique;
    this.ui = new UI(this);
    this.input = new InputController(this.canvas, this);
    this.selection = [];
    this.buildMode = null;
    this.attackMoveArmed = false;
    this.rallyArmed = false;
    this.demolitionArmee = null;   // « Détruire » touché une fois : { id, jusqua } (voir demolish)
    this.garrisonArmed = false;
    this.gestesDits = new Set();   // gestes déjà expliqués d'un message dans cette partie (voir tapAt)
    this.paused = false;
    this.speedId = this.enLigne ? DEFAULT_SPEED : options.speed || (options.restore && options.restore.speed) || loadSpeed();
    this.speed = speedDef(this.speedId).mult;
    // Le rendu juge « en marche » sur la vitesse à l'écran : elle suit la vitesse de jeu.
    this.renderer.vitesseJeu = this.speed;
    this.accumulator = 0;
    this.saveTimer = AUTOSAVE_INTERVAL;
    this.prochaineVeille = 0;   // voir veiller
    this.prochainTemoin = 0;
    this.instants = [];         // heures des dernières images dessinées en jeu (voir noterImage)
    this.sansImage = 0;         // secondes depuis la dernière image dessinée (voir imageDue)
    this.vueDessinee = '';      // ce que montrait la dernière image d'une partie figée
    this.masquee = false;
    this.lastFrame = performance.now();
    // Alertes d'attaque, une par foyer ; la mini-carte lit la même liste pour ses repères.
    this.foyers = new FoyersAttaque();
    this.renderer.alertes = this.foyers.liste;
    this.idleNoticeCooldown = 0;
    this.running = true;
    this.tenirLeReseau();
    this.donner({ type: 'ouvriersAuto', oui: loadAutoWorkers() });

    const home = this.world.buildings.find(
      (b) => b.playerIndex === this.world.humanIndex && b.type === 'towncenter');
    if (home) this.camera.centerOn(home.x, home.y);
    this.zoomInitial = this.camera.zoom = this.zoomDeDepart();

    // (Redimensionner vide la toile : une partie figée la redessine aussitôt.)
    window.addEventListener('resize', () => { this.renderer.resize(); this.vueDessinee = ''; }, { signal: this.ecouteurs.signal });
    // Le téléphone peut couper l'onglet sans prévenir : on écrit avant de partir,
    // et on met la partie en pause plutôt que de la laisser tourner sans être vue.
    this.onHide = () => {
      // (De retour : la marque du témoin se rouvre et l'image se redessine, sans attendre leur tour.)
      if (document.visibilityState !== 'hidden') { this.masquee = false; this.vueDessinee = ''; this.marquer(); return; }
      this.saveNow();
      this.fermerMarque('masquee');
      this.masquee = true;
      // Masquée, la page ne dessine plus : le sol en cache et les copies de
      // l'autre camp sont rendus (ils se refont au retour, derrière le menu de
      // pause). Une page légère en arrière-plan risque moins d'être coupée.
      try { this.renderer.viderTroncons(); rendreVariantes(); } catch { /* jamais au prix de la partie */ }
      if (!this.paused && !this.world.gameOver && !this.enLigne) this.togglePause();
    };
    this.onLeave = () => { this.saveNow(); this.fermerMarque('quittee'); };
    document.addEventListener('visibilitychange', this.onHide);
    window.addEventListener('pagehide', this.onLeave);
    // L'application iOS (Capacitor) dit aussi « pause » en passant à l'arrière-plan,
    // parfois avant que la page ne se sache cachée : on écrit et on met en pause
    // sans attendre (sans toucher au reste d'onHide, qui suit la visibilité).
    document.addEventListener('pause', () => {
      this.saveNow();
      this.fermerMarque('masquee');
      if (!this.paused && !this.world.gameOver && !this.enLigne) this.togglePause();
    }, { signal: this.ecouteurs.signal });
    // Le conseil de départ, pour une partie neuve seulement : à la reprise,
    // les villageois travaillent déjà.
    if (!repris && !this.tutoriel && !this.scenario) this.ui.toast(txt`Affectez vos ${this.ouvrier(2)} : touchez-les, puis touchez un arbre, un buisson ou un filon.`);
    if (!repris && this.world.bacASable) this.ui.toast(txt('Bac à sable : personne en face, tous les âges ouverts, des réserves pleines. Bâtissez !'), 'good');
    // (Un scénario dit d'abord ce qu'il attend du joueur.)
    if (!repris && this.scenario && !this.scenario.def.etapes) this.ui.toast(consigneDe(this.scenario.def, this.world.players[this.world.humanIndex].civ), 'warn');
    if (!repris && this.world.rival) {
      const r = ficheDuRival(this.world.rival);
      this.ui.toast(txt`En face : ${nomDuRival(this.world.rival)} (ordinateur). « ${r.phrase} »`, 'warn');
    }
    if (!repris && this.world.essai) this.ui.toast(txt`Partie d’essai : ${ESSAI_NOMBRE} ${nomDe(this.world.essai, this.civ, ESSAI_NOMBRE)} t’attendent près de ton centre.`, 'good');
    if (this.tutoriel) this.installerLeGuide();
    // Mission d'histoire (js/recit.js) : ses petites scènes, la première dès l'ouverture.
    this.recit = this.scenario && this.scenario.def.etapes ? new Recit(this) : null;
    if (this.recit && !repris) this.recit.jouer('debut');
    this.loop = this.loop.bind(this);
    requestAnimationFrame(this.loop);
  }

  /** Le zoom NET : une case d'atlas d'une troupe (DENSITE pixels par pixel monde, à TAILLE_TROUPES) y couvre exactement ses pixels d'écran. */
  zoomNet() { return DENSITE / TAILLE_TROUPES / this.renderer.dpr; }

  /**
   * Le zoom de départ : treize à quatorze cases en largeur (un villageois y est aussi haut qu’avant la mise à l’échelle), ou le zoom
   * net, son double ou sa moitié s'il en est à 12 % près.
   */
  zoomDeDepart() {
    const cam = this.camera, voulu = clamp(cam.viewWidth / (13.5 * TILE), cam.minZoom, 1.25), net = this.zoomNet();
    const cale = [net, net * 2, net / 2].find((z) => Math.abs(z / voulu - 1) < 0.12);
    return clamp(cale || voulu, cam.minZoom, 1.25);
  }

  /**
   * En fin de pincement, si le zoom est à 7 % près d'un zoom NET (une case
   * d'atlas = ses pixels d'écran, leur double ou leur moitié), il s'y cale :
   * la scène retombe exactement pixel pour pixel au lieu de rester un peu
   * molle à 0,95 ou 1,05 fois ce zoom.
   */
  calerZoom(x, y) {
    const cam = this.camera, net = this.zoomNet();
    for (const z of [net, net * 2, net / 2]) {
      if (z < cam.minZoom || z > cam.maxZoom) continue;
      const r = cam.zoom / z;
      if (r > 0.93 && r < 1.07 && r !== 1) { cam.zoomBy(1 / r, x, y); cam.zoom = z; cam.clampPosition(); return; }
    }
  }

  // --- Les deux vues --------------------------------------------------------

  /**
   * Passe de la vue classique à la vue à 360° (js/vue360.js), ou l'inverse, sans interrompre la partie : même endroit,
   * même zoom, mêmes gestes. La première fois, ses modèles se chargent d'abord ; on continue de jouer en attendant.
   * `elan` : le tour déjà donné par les doigts quand c'est le geste qui la demande.
   */
  async basculerVue(vers = !this.camera.tour, elan = 0) {
    if (this.tutoriel || vers === !!this.camera.tour || this.vueEnRoute) return;
    if (!vers) { this.quitterVue360(); return; }
    clearTimeout(this.rangementVue);
    if (!this.vue) {
      this.vueEnRoute = true;
      this.ui.etatVue360('attente', 0.05);   // (la barre se voit dès l'appui, avant le premier octet)
      this.ui.toast(txt('La vue à 360° se prépare…'));
      // (Plus longtemps que d'ordinaire : le réseau traîne. On le dit, et la partie continue en vue classique.)
      const lenteur = setTimeout(() => { if (this.running) this.ui.toast(txt('Les modèles 3D tardent à arriver : la vue à 360° s’ouvrira dès qu’ils seront là') + (raisonDePanne() ? ` (${raisonDePanne()})` : '')); }, 12000);
      try {
        // Un téléphone débordé peut refuser la toile 3D, ou l'effacer pendant qu'on la prépare : on s'y reprend une fois avant de renoncer.
        for (let essai = 1; !this.vue; essai++) {
          let vue = null;
          try {
            const { Vue360 } = await import('./vue360.js');
            if (!this.running) return;
            vue = new Vue360(this.renderer);
            await vue.preparer((part) => { if (this.running) this.ui.etatVue360('attente', Math.max(0.05, part)); }, () => this.running);
            if (!this.running) { vue.jeter(); return; }
            if (vue.perdue) throw new Error('3D-2');
            vue.surPerte = () => { if (this.camera.tour) this.tourPerdu = performance.now(); this.quitterVue360(true); this.jeterVue360(); };   // la mémoire graphique a manqué
            this.vue = this.renderer.vue360 = vue;
          } catch (erreur) {
            console.warn('Vue à 360° :', erreur);
            if (vue) vue.jeter();
            if (!this.running) return;
            if (essai < 2) { await new Promise((ok) => setTimeout(ok, 1500)); if (this.running) continue; return; }
            this.ui.etatVue360('classique'); this.ui.toast(txt`La vue à 360° n’a pas pu s’ouvrir sur ce téléphone (${erreur.message})`, 'error');
            return;
          }
        }
      } finally { clearTimeout(lenteur); this.vueEnRoute = false; }
    }
    const cam = this.camera, { tour } = this.vue;
    // On arrive par le dessus, là où la vue classique et celle-ci se ressemblent le plus, puis la caméra s'incline.
    tour.az = 0; tour.el = 1.05;
    tour.aller(elan, INCLINAISON);
    cam.tour = tour;
    this.zoomMax = cam.maxZoom;
    cam.maxZoom = ZOOM_MAX_360;
    cam.clampPosition();
    this.vue.montrer(true);
    this.vueDessinee = '';
    this.ui.etatVue360('360');
    if (!this.gestesDits.has('vue360')) {
      this.gestesDits.add('vue360');
      this.ui.toast(txt('Deux doigts : tourner, incliner, zoomer'));
    }
  }

  /** Retour à la vue classique : la caméra se remet face au nord, puis l'image se fond dans l'autre. `net` : tout de suite. */
  quitterVue360(net = false) {
    const cam = this.camera, vue = this.vue;
    if (!cam.tour || !vue) return;
    const finir = () => {
      if (!cam.tour || !this.running) return;
      cam.tour = null;
      cam.maxZoom = this.zoomMax;
      cam.zoom = clamp(cam.zoom, cam.minZoom, cam.maxZoom);
      cam.clampPosition();
      vue.montrer(false);
      this.vueDessinee = '';
      this.ui.etatVue360('classique');
      // Un aller-retour est immédiat ; restée une minute de côté, la vue rend sa mémoire.
      clearTimeout(this.rangementVue);
      this.rangementVue = setTimeout(() => { if (!cam.tour) this.jeterVue360(); }, 60000);
    };
    if (net) { finir(); return; }
    cam.tour.aller(0, 1.0);
    setTimeout(finir, 420);
  }

  jeterVue360() {
    clearTimeout(this.rangementVue);
    if (!this.vue) return;
    this.renderer.vue360 = null;
    this.vue.jeter();
    this.vue = null;
  }

  /** Après un changement de finesse : le zoom de départ suit, sauf si le joueur l'a déjà réglé. */
  recalerZoom() {
    if (this.camera.zoom !== this.zoomInitial) return;
    this.zoomInitial = this.camera.zoom = this.zoomDeDepart();
    this.camera.clampPosition();
  }

  /** Finesse de l'image, choisie au menu de pause (voir loadFinesse). */
  setFinesse(id) {
    this.finesse = id === 'legere' ? 'legere' : 'fine';
    try { localStorage.setItem(FINESSE_KEY, this.finesse); } catch { /* stockage indisponible */ }
    this.renderer.reglerFinesse(this.finesse === 'legere' ? 2 : 3);
    this.recalerZoom();
    this.ui.toast(this.finesse === 'legere' ? txt('Image légère : deux pixels par point') : txt('Image fine : tous les pixels de l’écran'));
  }

  // --- Mesures, mémoire et témoin de coupure ---------------------------------

  /**
   * Hors de la simulation, une fois par seconde à l'horloge réelle : le
   * plafond de mémoire des troupes (voir entretenirMemoire, js/sprites.js),
   * et le témoin de coupure, tenu à jour tant que la partie dure.
   */
  veiller(now) {
    // (Scénario : ses troupes entrent toutes faites, sans passer par une formation — leurs images se préparent
    // donc ici, un peu avant qu'elles paraissent. Demander deux fois la même ne coûte rien.)
    if (this.scenario) {
      const civ = this.world.players[this.scenario.ennemi].civ;
      for (const type of this.scenario.aVenir()) prevoirTroupe(type, civ);
    }
    try { entretenirMemoire(now / 1000, this.troupesEnJeu()); } catch { /* le ménage ne doit jamais arrêter la boucle */ }
    if (now >= this.prochainTemoin) { this.prochainTemoin = now + TEMOIN_INTERVAL * 1000; this.marquer(); }
  }

  /**
   * Les couples [type, civilisation] qui ont une unité en vie ou en formation,
   * dans les deux camps, vue ou non : leurs images restent en mémoire. (Une
   * file de production porte aussi des technologies : sprites.js les ignore.)
   * Un corps à terre compte aussi : il est encore dessiné, et partie figée
   * (pause, écran de fin) il ne vieillit plus — sa troupe déchargée était
   * relue du cache à l'image suivante, toutes les deux minutes, sans fin.
   */
  troupesEnJeu() {
    const couples = new Map();
    for (const u of this.world.units) {
      const type = u.aspect || u.type;
      if (!u.dead) couples.set(`${type}|${u.player.civ}`, [type, u.player.civ]);
    }
    // Une carcasse se dessine avec la planche de la bête.
    for (const res of this.world.map.resources.values()) if (res.gibier) { const type = res.corps?.aspect || res.gibier; couples.set(`${type}|`, [type]); }
    for (const b of this.world.buildings) {
      if (b.dead) continue;
      for (const q of b.queue) couples.set(`${q.id}|${b.player.civ}`, [q.id, b.player.civ]);
    }
    for (const fx of this.world.effects) {
      if (fx.kind !== 'cadavre') continue;
      const civ = fx.civ || this.world.players[fx.joueur]?.civ;
      couples.set(`${fx.type}|${civ}`, [fx.type, civ]);
    }
    for (const { type, camp } of this.world.ossements.tas) couples.set(`${type}|${this.world.players[camp]?.civ}`, [type, this.world.players[camp]?.civ]);
    // (Scénario : ce qui va entrer sous peu est déjà en préparation — voir veiller. Le ménage n'y touche pas.)
    if (this.scenario) {
      const civ = this.world.players[this.scenario.ennemi].civ;
      for (const type of this.scenario.aVenir()) couples.set(`${type}|${civ}`, [type, civ]);
    }
    // (Une petite scène se joue : ses acteurs, de quelque peuple qu'ils soient.)
    if (this.recit && this.recit.enCours) for (const [type, civ] of this.recit.scene.troupes()) couples.set(`${type}|${civ}`, [type, civ]);
    return [...couples.values()];
  }

  /** Ce que le témoin retient de cet instant (js/save.js). */
  etatDuTemoin() {
    const m = memoireTroupes();
    return etatTemoin(this.world, {
      mo: m.mo, troupes: m.troupes, dpr: this.renderer.dpr, visible: document.visibilityState !== 'hidden',
    });
  }

  /** Tient la marque du témoin à jour. Rien de tout cela ne doit jamais gêner la partie. */
  marquer() {
    if (!this.running || this.world.gameOver || this.enLigne) return;   // (en ligne, la partie se reprend au relais)
    try { ecrireTemoin(this.etatDuTemoin()); } catch { /* stockage ou mesure indisponible */ }
    garderLeRepere(this.tutoriel ? null : this.repere());
  }

  /** Sortie normale (« fin », « accueil », « masquee », « quittee ») : la marque se ferme. */
  fermerMarque(raison) {
    if (this.enLigne) return;
    try { fermerTemoin(raison, this.world.gameOver ? null : this.etatDuTemoin()); } catch { /* idem */ }
  }

  /**
   * Faut-il dessiner cette image ? En jeu, toujours. Menu de pause ouvert ou
   * partie finie, plus rien ne bouge, et redessiner tout l'écran soixante fois
   * par seconde vide la batterie pour rien : IMAGES_FIGEES images par seconde
   * suffisent — et une tout de suite si ce qu'on voit change (la vue qui
   * défile, l'écran qui tourne, la finesse, le style des troupes). Page
   * masquée, rien : ce qu’on vient de rendre à la mémoire y reviendrait.
   * `dtImage` : le temps que couvre l'image à dessiner.
   */
  imageDue(now, realDt) {
    this.sansImage += realDt;
    if (this.masquee && document.visibilityState === 'hidden') return false;
    const figee = this.enLigne ? this.enLigne.arretee : this.paused || !!this.world.gameOver;
    if (figee) {
      const cam = this.camera;
      if (cam.tour && cam.tour.enMouvement) this.vueDessinee = '';   // la vue à 360° tourne encore
      const vue = `${cam.x}|${cam.y}|${cam.zoom}|${cam.tour ? `${cam.tour.az}|${cam.tour.el}` : ''}|${this.canvas.width}|${this.canvas.height}|${this.selection.length}`;
      if (vue === this.vueDessinee && this.sansImage < 1 / IMAGES_FIGEES) return false;
      this.vueDessinee = vue;
    } else {
      this.noterImage(now);
    }
    // (Figée : 0,2 s au plus, pour que le rendu ne prenne pas ses troupes pour des revenantes.)
    this.dtImage = figee ? Math.min(0.2, this.sansImage) : realDt;
    this.sansImage = 0;
    return true;
  }

  /** Une image vient d'être dessinée en jeu : on garde les heures des cinq dernières secondes. */
  noterImage(now) {
    const t = this.instants;
    // Un trou (pause, retour d'arrière-plan) : la mesure repart de zéro.
    if (t.length && now - t[t.length - 1] > 1000) t.length = 0;
    t.push(now);
    while (t[0] < now - 5000) t.shift();
  }

  /**
   * Ce que le jeu mesure de lui-même, pour la ligne « Mesures » du menu de
   * pause : images par seconde sur les dernières secondes de jeu (0 : pas
   * encore mesuré), mémoire et nombre des troupes, pixels par point,
   * incidents relevés par le témoin.
   */
  mesures() {
    const t = this.instants, m = memoireTroupes();
    const duree = t.length > 1 ? t[t.length - 1] - t[0] : 0;
    const ips = duree > 0 ? ((t.length - 1) * 1000) / duree : 0;   // pas de cadence sans durée
    return { ips, mo: m.mo, troupes: m.troupes, dpr: this.renderer.dpr, incidents: lireTemoin().incidents };
  }

  // --- Boucle ---------------------------------------------------------------

  loop(now) {
    if (!this.running) return;
    const realDt = Math.min(0.25, (now - this.lastFrame) / 1000), ecoule = now - this.lastFrame;
    this.lastFrame = now;
    if (this.recit && this.recit.enCours) { this.imageDuRecit(now, realDt); requestAnimationFrame(this.loop); return; }

    if (this.enLigne) {
      const debut = performance.now();
      this.enLigne.avancer(realDt);
      this.enLigne.noterImage(ecoule, performance.now() - debut);
      this.accumulator = this.enLigne.reste;
    } else if (!this.paused && !this.world.gameOver) {
      this.accumulator += realDt * this.speed;
      let steps = 0;
      while (this.accumulator >= DT && steps < MAX_CATCHUP) {
        this.world.update(DT);
        this.accumulator -= DT;
        steps++;
      }
      if (steps === MAX_CATCHUP) this.accumulator = 0;   // on ne rattrape pas l'irrattrapable
    }

    // Sauvegarde automatique : un appel qui arrive, l'onglet qui passe en
    // arrière-plan, et une partie de vingt minutes serait perdue.
    if (!this.world.gameOver) {
      this.saveTimer -= realDt;
      if (this.saveTimer <= 0) { this.saveTimer = AUTOSAVE_INTERVAL; this.saveNow(); }
    }
    if (now >= this.prochaineVeille) { this.prochaineVeille = now + 1000; this.veiller(now); }

    this.input.updateKeyboardPan(realDt);
    this.buildMode?.trace?.animer(realDt);
    this.avancerAuBord(realDt);
    if (this.idleNoticeCooldown > 0) this.idleNoticeCooldown -= realDt;
    this.processEvents();
    this.pruneSelection();
    const image = this.imageDue(now, realDt);   // partie figée : quelques images par seconde seulement
    // Le dessin se fait entre deux pas de simulation (voir World.lisser).
    if (image) this.world.lisser(this.accumulator / DT);
    this.renderer.sousPas = this.accumulator;   // secondes de jeu écoulées depuis le dernier pas
    try {
      if (image) this.renderer.render(this.dtImage);
      if (image) this.renderer.drawMinimap();
    } catch (erreur) {
      // Une image ratée ne doit ni laisser les positions lissées en place, ni
      // arrêter la boucle : on le dit une fois, et la partie continue.
      if (!this.erreurDessin) { this.erreurDessin = true; console.error('Dessin interrompu :', erreur); }
    } finally {
      if (image) this.world.delisser();
    }
    this.ui.update(realDt);
    if (this.guide) { this.guide.suivre(); this.ecranDuGuide.dessiner(); }
    this.foyers.vieillir(realDt);
    this.musique.suivre();
    gardienDeLImage.image(now);
    requestAnimationFrame(this.loop);
  }

  /** Une petite scène se joue (js/recit.js) : la partie attend, arrêtée, et rien ne s'y commande. */
  imageDuRecit(now, realDt) {
    if (now >= this.prochaineVeille) { this.prochaineVeille = now + 1000; this.veiller(now); }
    if (!this.masquee) {
      this.sansImage = 0; this.vueDessinee = '';
      this.recit.image(realDt, () => {
        try { this.renderer.render(realDt); } catch (erreur) { if (!this.erreurDessin) { this.erreurDessin = true; console.error('Dessin interrompu :', erreur); } }
      });
    }
    this.musique.suivre();
    gardienDeLImage.image(now);
  }

  /** Le carton d'ouverture : la campagne, puis la mission. */
  titreDuRecit() {
    const { def } = this.scenario, chapitre = CHAPITRES[def.chapitre];
    return { dessus: chapitre ? txt(chapitre.nom) : '', nom: txt(def.nom) };
  }

  processEvents() {
    // (De retour dans une partie en ligne : ce qui s'est passé entre-temps défile sans un mot.)
    const muet = !!this.enLigne && this.enLigne.retour !== null;
    for (const event of this.world.drainEvents()) {
      if (muet && event.type !== 'gameOver') continue;
      const mine = event.player === this.world.humanIndex;
      switch (event.type) {
        case 'built':
          if (event.building.playerIndex === this.world.humanIndex) {
            this.audio.play('built');
            const f = ficheDe(event.building.type, event.building.player.civ);
            this.ui.toast(txt`${f.name} terminé${f.fem ? 'e' : ''}`);
          }
          break;
        case 'trained': if (mine) this.audio.play('trained'); break;
        // (Un coup échangé entre deux camps, porté par le joueur : la musique de bataille le compte — voir js/musique.js.)
        case 'melee': if (mine && event.combat) this.musique.coup(); if (this.world.isVisible(event.x, event.y)) this.audio.play('melee'); break;
        case 'shoot': if (mine && event.combat) this.musique.coup(); if (this.world.isVisible(event.x, event.y)) this.audio.play(event.magie ? 'sort' : 'shoot'); break;
        case 'heal': if (this.world.isVisible(event.x, event.y)) this.audio.play('soin'); break;
        case 'releve': if (this.world.isVisible(event.x, event.y)) this.audio.play('releve'); break;
        // (Un bâtiment s'effondre ; une troupe ou une bête tombe.)
        case 'destroyed': if (this.world.isVisible(event.x, event.y)) this.audio.play(event.entity && event.entity.kind === 'building' ? 'destroyed' : 'death'); break;
        case 'notice': this.ui.toast(event.text, 'warn'); break;
        case 'pouvoir': case 'pouvoirPret': case 'midi': case 'midiPasse': case 'etoiles': case 'portail':
        case 'gelPris': case 'glaceCraque': case 'glaceFond': this.direLePouvoir(event); break;
        case 'idleWorker':
          // On prévient sans harceler : le compteur des inactifs reste la source de vérité.
          if (this.idleNoticeCooldown <= 0) {
            this.idleNoticeCooldown = 15;
            const count = this.idleVillagers().length;
            this.ui.toast(count > 1
              ? txt`${count} ${this.ouvrier(count)} attendent vos ordres`
              : txt`Un ${this.ouvrier()} attend vos ordres`, 'warn');
          }
          break;
        case 'tech':
          if (mine) this.ui.toast(txt('Technologie terminée'), 'good');
          break;
        case 'age':
          if (mine) {
            this.audio.play('age');
            this.ui.toast(txt`Bienvenue dans l'${AGES[event.age].name} !`, 'good');
          } else if (this.enLigne) {
            const p = this.world.players[event.player];   // (entre joueurs, on dit qui)
            this.ui.toast(txt`${p.name} atteint l'${AGES[event.age].name}`, this.world.allies(p.index, this.world.humanIndex) ? 'good' : 'warn');
          } else {
            this.ui.toast(txt`L'adversaire atteint l'${AGES[event.age].name}`, 'warn');
          }
          break;
        case 'underAttack':
          if (event.combat) this.musique.coup();   // un coup reçu compte aussi
          // L'alerte dit où : son message se touche (voirAttaque) et l'endroit
          // pulse sur la mini-carte. Une par foyer, pour ne pas inonder.
          if (this.foyers.signaler(event.x, event.y)) {
            this.audio.play('alert');
            this.ui.toast(txt('Vous êtes attaqué ! Touchez pour voir où'), 'error', () => this.voirAttaque());
            this.lastAttackPoint = { x: event.x, y: event.y };
            this.vibrate([18, 60, 18]);
          }
          break;
        case 'campTombe': {
          // Par équipes : un camp vient de perdre son bâtiment principal. La partie continue tant que son équipe tient.
          const moi = this.world.humanIndex;
          if (event.player === moi) {
            this.audio.play('alert');
            this.ui.toast(txt('Votre bâtiment principal est tombé : vos troupes se battent encore, votre allié tient'), 'error');
          } else if (this.world.allies(event.player, moi)) {
            this.audio.play('alert');
            this.ui.toast(txt('Votre allié a perdu son bâtiment principal'), 'warn');
          } else this.ui.toast(txt('Un adversaire est hors de combat'), 'good');
          break;
        }
        case 'position': {
          // Prise de positions : une position change de mains. On dit laquelle des trois issues, et où.
          const moi = this.world.humanIndex;
          if (event.camp === moi) { this.audio.play('built'); this.ui.toast(txt('Position prise !'), 'good'); }
          else if (event.ancien === moi) {
            this.audio.play('alert');
            this.lastAttackPoint = { x: event.x, y: event.y };
            this.ui.toast(txt('Position perdue ! Touchez pour voir où'), 'error', () => this.voirAttaque());
            this.vibrate([18, 60, 18]);
          } else this.ui.toast(txt('L’adversaire prend une position'), 'warn');
          break;
        }
        // Scénario : une vague entre sur la carte. Le repère de la mini-carte et le message disent par où.
        case 'vague':
          this.audio.play('alert');
          this.foyers.signaler(event.x, event.y);
          this.lastAttackPoint = { x: event.x, y: event.y };
          // (Des maraudeurs : ils gênent, ils ne se comptent pas.)
          this.ui.toast(event.maraudeurs ? txt('Des maraudeurs approchent ! Touchez pour voir où') : txt`Vague ${event.numero} sur ${event.total} en approche`, 'error', () => this.voirAttaque());
          this.vibrate([18, 60, 18]);
          break;
        // Scénario : le monstre-chef entre, appelle des renforts, enrage.
        case 'chef':
          this.audio.play('alert');
          this.foyers.signaler(event.x, event.y);
          this.lastAttackPoint = { x: event.x, y: event.y };
          this.ui.toast(event.etape === 'entre' ? (event.nomme ? txt`${event.nom} entre dans la bataille` : txt`Monstre en vue : ${event.nom}`)
            : event.etape === 'renforts' ? txt`${event.nom} : des renforts lui arrivent`
              : txt`${event.nom} : la rage ! Ses coups pleuvent plus vite`, 'error', () => this.voirAttaque());
          this.vibrate([18, 60, 18]);
          break;
        // Mission d'histoire : une étape de plus — la scène qui l'ouvre, puis la nouvelle consigne.
        case 'etape':
          this.ui.neufObjectif();
          if (this.recit) this.recit.jouer(event.numero);
          break;
        // … et le sort de son héros.
        case 'heros':
          if (event.etape === 'tombe') {
            this.audio.play('alert');
            this.ui.toast(txt`${txt(event.nom)} est à terre : retour à la base dans ${event.dans} secondes`, 'error');
          } else this.ui.toast(txt`${txt(event.nom)} reprend la tête des troupes`, 'good', () => this.camera.centerOn(event.x, event.y));
          break;
        case 'gameOver':
          this.musique.mettre('silence');   // la place au jingle de fin
          this.audio.play(event.result.victory ? 'victory' : 'defeat');
          if (!this.tutoriel && !this.enLigne) clearSave();
          this.fermerMarque('fin');
          this.victoireClassee = !!(this.classee && event.result.victory);
          // La partie entre au palmarès (victoires, défaites, records) : l'écran
          // de fin dit ce qu'elle y change.
          // Une partie classée compte au classement, pas au palmarès : sa
          // difficulté est celle de la ligue, elle fausserait les records.
          // Une partie de scénario a ses étoiles et son record à elle (js/progression.js, appliquerScenario).
          if (this.enLigne) this.ui.showGameOver(event.result, null, this.salle ? this.salle.htmlDeFin(this) : '');   // (entre joueurs : ni palmarès, ni classement, ni adversaire qui s'adapte)
          else if (this.scenario) {
            // (La mission est comptée d'abord : la petite scène de la fin peut se couper sans rien perdre.)
            const bloc = this.compterScenario(event.result), dernier = () => this.ui.showGameOver(event.result, null, bloc);
            // (Les huit histoires finies, les huit peuples se retrouvent autour du feu.)
            const finir = () => { if (!(this.epilogue && this.recit.jouer('epilogue', dernier, 'astEtoile'))) dernier(); };
            if (!(event.result.victory && this.recit && this.recit.jouer('fin', finir))) finir();
          }
          else if (this.classee) this.ui.showGameOver(event.result, null, this.compterPartieClassee(event.result));
          // Une partie d'essai (trois soldats offerts au départ) ne compte pas non plus au palmarès.
          else if (this.tutoriel) this.ui.showGameOver(event.result, null, `<p class="fin-note">${txt('Partie guidée : elle ne compte ni au classement ni au palmarès.')}</p>`);
          else if (this.essai) this.ui.showGameOver(event.result, null, `<p class="fin-note">${txt('Partie d’essai : elle ne compte ni au classement ni au palmarès.')}</p>`);
          // Ni une partie sur une carte du joueur : il a pu s'y mettre tout l'or du monde.
          else if (this.world.carte) this.ui.showGameOver(event.result, null, `<p class="fin-note">${txt('Partie sur votre carte : elle ne compte ni au classement ni au palmarès.')}</p>${this.compterPourLAdversaire(event.result)}`);
          else {
            this.ui.showGameOver(event.result, inscrireAuPalmares({
              mode: this.world.modeId, difficulty: this.world.difficultyId,
              humanIndex: this.world.humanIndex, result: event.result,
            }), this.compterPourLAdversaire(event.result));
          }
          break;
      }
    }
  }

  /**
   * Une partie classée finie entre au classement : le score, la ligue, les
   * coffres, les troupes (js/progression.js). Rend le bloc de l'écran de fin.
   */
  compterPartieClassee(result) {
    // (Ce que le joueur a fait dans la partie : les objectifs du jour s'y lisent — js/progression.js, objectifAtteint.)
    const moi = this.world.players[this.world.humanIndex];
    const r = appliquerResultat(lireProgression(), {
      issue: issueDePartie(result), duree: this.world.time, contreOrdinateur: 'echelle',
      jour: jourLocal(), instant: Date.now() / 1000, id: this.partieId || undefined, format: this.world.modeId, menee: this.mene(),
      faits: {
        civ: moi.civ, formees: moi.stats.trained, perdues: moi.stats.lost, baties: moi.stats.built, abattus: moi.stats.killed,
      },
    });
    ecrireProgression(r.profil);
    const rival = this.world.rival ? nomDuRival(this.world.rival) : '';
    const issue = issueDePartie(result);
    const phrase = !rival ? '' : issue === 'victoire' ? txt`Tu as battu ${rival}.` : issue === 'egalite' ? txt`Égalité contre ${rival}.` : txt`${rival} l’emporte cette fois.`;
    return `${phrase ? `<p class="fin-rival">${phrase}</p>` : ''}${this.phraseDeLAdversaire(r.evenements)}${htmlFinDePartie(r.evenements, r.profil)}`;
  }

  /** Le joueur (ou son équipe) est-il mené au score ? Un abandon ne vaut une défaite que dans ce cas (js/adversaire.js). */
  mene() {
    const w = this.world, mienne = w.players[w.humanIndex].equipe;
    return w.players.some((p) => p.equipe !== mienne && w.scoreEquipe(p.equipe) > w.scoreEquipe(mienne));
  }

  /**
   * Une partie non classée finie contre l'ordinateur : il s'y adapte comme aux autres (js/progression.js,
   * compterPourLAdversaire). Rend la phrase de l'écran de fin quand quelque chose change, sinon rien.
   */
  compterPourLAdversaire(result) {
    const r = compterPourLAdversaire(lireProgression(), { issue: issueDePartie(result), duree: this.world.time, menee: this.mene() });
    ecrireProgression(r.profil);
    return this.phraseDeLAdversaire(r.evenements);
  }

  /** Ce que l'écran de fin dit de l'adversaire qui s'adapte : il lève le pied, ou il reprend des forces. */
  phraseDeLAdversaire(evenements) {
    const e = evenements.find((x) => x.type === 'adversaire');
    if (!e) return '';
    // (« Difficile » n'en reçoit qu'un, au plus : on ne promet pas un changement que la prochaine partie n'aurait pas.)
    const [de, a] = [e.de, e.a].map((cran) => cranDeLaPartie(cran, this.world.difficultyId, this.classee || !!this.scenario));
    if (de === a) return '';
    return `<p class="fin-note">${a > de ? txt('L’adversaire s’adapte : à la prochaine partie, il lèvera un peu le pied.')
      : txt('Bien joué : à la prochaine partie, l’adversaire reprendra des forces.')}</p>`;
  }

  /**
   * Une partie de scénario finie : ses buts atteints deviennent des étoiles, payées en points de saison la
   * première fois (une fois par jour pour le défi du jour), et son record entre au profil. Rend le bloc de
   * l'écran de fin.
   */
  compterScenario(result) {
    const s = this.scenario, def = s.def;
    const bilan = s.bilan(result);
    const record = def.record === 'vague' ? bilan.vague : def.record === 'temps' && bilan.victoire ? bilan.temps : 0;
    const avant = lireProgression(), r = appliquerScenario(avant, {
      scenario: s.ref.id, jour: s.ref.jour || jourLocal(), jourDIci: jourLocal(),
      etoiles: etoilesDe(def, bilan), record, sens: def.record === 'temps' ? 'bas' : 'haut',
    });
    ecrireProgression(r.profil);
    this.epilogue = bilan.victoire && histoiresFinies(r.profil) && (s.ref.id === 'astEtoile' || !histoiresFinies(avant));
    // (Un défi contre l'ordinateur : il s'y adapte, comme ailleurs. Des vagues écrites d'avance, non.)
    const adaptation = def.adversaire === 'aucun' ? '' : this.compterPourLAdversaire(result);
    return htmlFinDeScenario(def, bilan, r.evenements, r.profil, this.world.players[this.world.humanIndex].civ) + adaptation;
  }

  pruneSelection() {
    // Toutes les troupes en main sont montées à bord : c'est leur navire qu'on a en main, il n'y a plus qu'à toucher la terre.
    const nef = this.selection.length > 0 && this.selection[0].garrisonedIn;
    if (nef && nef.kind === 'unit' && this.selection.every((e) => e.garrisonedIn && e.garrisonedIn.kind === 'unit')) {
      this.setSelection([...new Set(this.selection.map((e) => e.garrisonedIn))]);
    }
    // (Un ennemi que la jungle des siens nous cache, js/pouvoirs.js : sa fiche ne dit plus où il en est.)
    const perdu = (e) => e.dead || this.world.pouvoirs.cachee(e, this.world.humanIndex);
    if (this.selection.some(perdu)) {
      this.selection = this.selection.filter((e) => !perdu(e));
      this.ui.refreshSelection(true);
    }
  }

  // --- Partie guidée ---------------------------------------------------------

  /** Le guide de la partie (js/guide.js) et son écran : la consigne, le doigt, la voix. */
  installerLeGuide() {
    this.guide = new Guide(this);
    this.ecranDuGuide = new EcranDuGuide(this, this.guide, {
      passer: () => quitterLeGuide(this, 'accueil'),
      jouer: () => quitterLeGuide(this, 'partie'),
      accueil: () => quitterLeGuide(this, 'accueil'),
      // (La première partie qui suit : sa durée, pour le dire sur le bouton — 0 si le format n'a pas de chronomètre.)
      duree: () => Math.round((GAME_MODES[settings.mode].timeLimit || 0) / 60),
    });
    this.guide.surEtape = (etape) => this.ecranDuGuide.etape(etape, etape.fin ? this.cadeauDeRecrue() : null);
    this.guide.demarrer();
  }

  /**
   * La fin de la partie guidée donne le coffre de recrue, une seule fois par joueur (js/progression.js) :
   * rend la phrase qui l'annonce, ou rien s'il a déjà été donné.
   */
  cadeauDeRecrue() {
    const r = prendreCoffreDeRecrue(lireProgression());
    if (r.erreur) return null;
    ecrireProgression(r.profil);
    return phraseDuCoffreDeRecrue(r.evenements);
  }

  /** Un panneau de la partie est-il ouvert ? ('ouvriers' ou 'construire') */
  menuOuvert(nom) {
    const noeud = document.getElementById(nom === 'ouvriers' ? 'worker-menu' : 'build-menu');
    return !!noeud && !noeud.classList.contains('hidden');
  }

  /** Amène la vue sur un point de la carte — au milieu de ce que le guide laisse voir, s'il est là. */
  montrer(x, y) {
    if (this.ecranDuGuide) this.ecranDuGuide.amener({ x, y }); else this.camera.centerOn(x, y);
  }

  // --- Sélection ------------------------------------------------------------

  setSelection(entities) {
    for (const e of this.selection) e.selected = false;
    this.selection = entities.filter((e) => e && !e.dead);
    for (const e of this.selection) e.selected = true;
    this.ui.refreshSelection(true);
  }

  setSelectionBox(box) { this.renderer.selectionBox = box; }

  /**
   * Ce que le doigt désigne dans la vue à 360° : un corps dressé y cache le sol qui est derrière lui. Rend un point de la
   * carte que les règles d'un appui comprennent — le pied de la troupe touchée, le milieu du bâtiment ou de la case du
   * gisement —, sinon le sol sous le doigt.
   */
  pointVise(screenX, screenY) {
    const enMain = this.selection.some((e) => e.kind === 'unit' && e.playerIndex === this.world.humanIndex);
    return this.vue.viser(screenX, screenY, { gisements: enMain });
  }

  /** Tout ce que le joueur demande au monde passe par là (js/guichet.js). `suite` : appelée quand c'est fait, avec ce que cela a donné. */
  donner(ordre, suite = null) { return this.guichet.donner(ordre, suite); }

  tapAt(screenX, screenY, isDouble) {
    const p = this.camera.tour ? this.pointVise(screenX, screenY) : this.camera.screenToWorld(screenX, screenY);
    this.audio.resume();

    // Un pouvoir attend ce toucher (js/barre-bas.js, BarrePouvoir).
    if (this.pouvoirArme) { this.poserLePouvoir(p.x, p.y); return; }

    // Par équipes : « Attaque ici » attend ce toucher — c'est le point donné à l'allié.
    if (this.consigneArmee) {
      this.consigneArmee = false;
      this.ui.setBuildHint('');
      const allie = this.allieOrdinateur();
      if (!allie) { this.audio.play('error'); return; }
      this.donner({ type: 'consigne', allie: allie.index, consigne: 'attaquer', x: p.x, y: p.y }, (fait) => {
        if (fait) { this.audio.play('order'); this.annoncerConsigne(allie, 'attaquer'); } else this.audio.play('error');
      });
      return;
    }
    if (this.rallyArmed && this.selection.length === 1 && this.selection[0].kind === 'building') {
      const [b] = this.selection, vise = this.world.entityAt(p.x, p.y, b.playerIndex);
      this.donner({ type: 'ralliement', batiment: b.id, x: p.x, y: p.y, cible: vise ? vise.id : null });
      this.rallyArmed = false;
      this.ui.setBuildHint('');   // la consigne restait affichée, par-dessus les notifications
      this.audio.play('order');
      this.ui.toast(txt('Point de ralliement défini'));
      this.ui.refreshSelection(true);
      return;
    }

    const ownUnits = this.selection.filter(
      (e) => e.kind === 'unit' && e.playerIndex === this.world.humanIndex);

    if (this.attackMoveArmed && ownUnits.length > 0) {
      this.attackMoveArmed = false;
      this.ui.setBuildHint('');
      this.donner({ type: 'marche', unites: ids(ownUnits), x: p.x, y: p.y });
      this.pingOrder(p.x, p.y, '#ff9b6b');
      this.audio.play('order');
      this.ui.refreshSelection(true);
      return;
    }

    // Mode « abriter » armé : le prochain appui désigne le refuge.
    if (this.garrisonArmed) {
      this.garrisonArmed = false;
      this.ui.setBuildHint('');
      const shelter = this.devantSousLeDoigt(p, this.world.entityAt(p.x, p.y, this.world.humanIndex, this.tapTolerance()), this.world.humanIndex);
      if (shelter && shelter.kind === 'unit' && shelter.def.transport && ownUnits.length) {
        this.embarquer(ownUnits, shelter);
      } else if (shelter && shelter.kind === 'building' && shelter.def.garrison && ownUnits.length) {
        this.donner({ type: 'abriter', unites: ids(ownUnits), batiment: shelter.id }, (sent) => {
          if (!(sent > 0)) return;
          this.ui.toast(txt`${sent} unité(s) se mettent à l'abri`);
          this.audio.play('order');
          this.vibrate(10);
        });
      } else {
        this.ui.toast(txt`Touchez un ${nomDe('towncenter', this.civ)} ou une tour`, 'error');
        this.audio.play('error');
      }
      this.ui.refreshSelection(true);
      return;
    }

    // Avec ses troupes en main, un ennemi sous le doigt passe avant un allié :
    // sinon, dans une mêlée, chaque appui change la sélection au lieu de donner
    // l'ordre d'attaquer.
    const tolerance = this.tapTolerance();
    // Exception : le doigt posé franchement sur un de ses bâtiments le
    // sélectionne quand même — en plein raid, il faut pouvoir produire.
    const ownBuilding = this.devantSousLeDoigt(p, this.world.entityAt(p.x, p.y, this.world.humanIndex, 0), this.world.humanIndex);
    // Autre exception : des soigneuses seules en main n'attaquent pas. Un allié
    // blessé sous le doigt passe alors avant l'ennemi : en mêlée — là où le
    // soin sert le plus — cet ennemi est à deux pas, il captait l'appui et la
    // soigneuse marchait dans le combat au lieu de soigner.
    const allie = this.world.entityAt(p.x, p.y, this.world.humanIndex, tolerance);
    const aSoigner = this.world.ordreSurAllie(ownUnits, allie) === 'heal' ? allie : null;
    let enemy = ownUnits.length > 0 && !aSoigner && !(ownBuilding && ownBuilding.kind === 'building')
      ? this.world.enemyAt(p.x, p.y, this.world.humanIndex, tolerance) : null;
    // Le doigt sur les toits d'un palais ennemi : c'est lui qu'on attaque, et
    // l'ordre vise son centre — le point touché, lui, est hors de l'emprise.
    let cible = p;
    if (!enemy && !aSoigner && ownUnits.length > 0 && !ownBuilding) {
      const illustre = this.batimentIllustreSous(p.x, p.y);
      if (illustre && illustre.playerIndex !== this.world.humanIndex) { enemy = illustre; cible = { x: illustre.x, y: illustre.y }; }
    }
    if (enemy && this.renderer.isEntityVisible(enemy)) {
      this.issueOrder(cible.x, cible.y);
      return;
    }

    const entity = aSoigner || this.devantSousLeDoigt(p, this.world.entityAt(p.x, p.y, null, tolerance));
    const isMine = entity && entity.playerIndex === this.world.humanIndex;
    const visible = entity && (isMine || this.renderer.isEntityVisible(entity));

    // Un cochon capturé sous le doigt, des villageois en main : on l'abat.
    if (entity && isMine && entity.isAnimal && !isDouble && ownUnits.some((u) => u.isVillager)) {
      this.issueOrder(entity.x, entity.y);
      return;
    }
    // L'arbre, le buisson ou le filon touché alors qu'un des ouvriers en main est
    // tout contre : l'appui le re-choisissait, et l'ordre se perdait. De même quand c'est l'éclaireur, ou un autre
    // ouvrier, qui se tient là : si le doigt est plus près de l'arbre que de lui, c'est l'arbre qu'il montre.
    if (entity && isMine && entity.kind === 'unit' && !isDouble && ownUnits.some((u) => u.isVillager)
        && this.world.map.resourceAt(Math.floor(p.x / TILE), Math.floor(p.y / TILE))
        && ((entity.isVillager && ownUnits.includes(entity)) || plusPresDeLaCase(p, entity))) {
      this.issueOrder(p.x, p.y);
      return;
    }
    if (entity && isMine) {
      // Des soldats qui touchent une tour n'ont qu'une intention possible :
      // s'y réfugier. Le Centre-Ville, lui, se sélectionne : on le touche pour
      // la cloche, produire ou passer un âge, et l'armée en main quittait le
      // combat pour s'y enfermer (s'y abriter a son bouton dédié, comme pour
      // les villageois).
      if (entity.kind === 'building' && entity.def.garrison && !entity.def.trains && ownUnits.length > 0
          && ownUnits.every((u) => !u.isVillager && entity.canGarrison(u))) {
        // (Plein, il n'abrite plus personne : l'appui le sélectionne, comme un autre.)
        let partis = true;
        this.donner({ type: 'abriter', unites: ids(ownUnits), batiment: entity.id }, (sent) => {
          partis = sent > 0;
          if (!partis) return;
          this.ui.toast(txt`${sent} unité(s) se mettent à l'abri`);
          this.audio.play('order');
          this.pingOrder(entity.x, entity.y, '#c39bf6');
          this.ui.refreshSelection(true);
        });
        if (partis) return;
      }
      // Des troupes en main, un de ses navires sous le doigt, de la place à bord : elles embarquent.
      // (Le double appui, lui, sélectionne le navire.)
      if (!isDouble && entity.kind === 'unit' && ownUnits.some((u) => this.world.transport.peutMonter(entity, u))
          && this.embarquer(ownUnits, entity)) return;
      // Des villageois en main + un chantier (ou une ferme) sous le doigt :
      // on les envoie travailler, exactement comme sur un arbre ou un buisson.
      // Sans cette règle, l'appui sélectionnait le bâtiment et l'ordre se
      // perdait — impossible d'affecter quelqu'un à une construction.
      // Le double appui reste la porte de sortie : il sélectionne le bâtiment
      // (pour suivre l'avancement ou annuler le chantier).
      if (entity.kind === 'building' && !isDouble && ownUnits.some((u) => u.isVillager)
          && (!entity.complete || entity.type === 'farm')) {
        this.issueOrder(p.x, p.y);
        return;
      }
      // Réparer et soigner au doigt : des ouvriers en main et un bâtiment
      // abîmé, des soigneuses et un allié blessé (voir World.ordreSurAllie).
      // Ces ordres n'existaient qu'au clic droit : l'appui sélectionnait, et un
      // bâtiment entamé ne remontait jamais. Le double appui sélectionne
      // toujours, comme pour un chantier — on le dit la première fois.
      const ordre = isDouble ? null : this.world.ordreSurAllie(ownUnits, entity);
      if (ordre) {
        this.issueOrder(entity.x, entity.y, entity);
        if (!this.gestesDits.has(ordre)) {
          this.gestesDits.add(ordre);
          this.ui.toast(ordre === 'repair'
            ? txt('Double tap sur le bâtiment pour le sélectionner')
            : txt('Soin lancé — double tap sur l’unité pour la sélectionner'));
        }
        return;
      }
      // Des troupes en main et un mur (ou un portail) sous le doigt : c'est là qu'on les veut, pas le mur.
      if (!isDouble && ownUnits.length > 0 && entity.kind === 'building' && entity.def.rempart && entity.complete) {
        this.issueOrder(p.x, p.y);
        return;
      }
      if (isDouble && entity.kind === 'unit') {
        this.selectSameTypeOnScreen(entity);
      } else {
        this.setSelection([entity]);
      }
      this.audio.play('select');
      this.vibrate(8);
      return;
    }

    if (ownUnits.length > 0) { this.issueOrder(p.x, p.y); return; }

    if (entity && visible) { this.setSelection([entity]); this.audio.play('select'); return; }
    this.setSelection([]);
  }

  commandAt(screenX, screenY) {
    const ownUnits = this.selection.filter(
      (e) => e.kind === 'unit' && e.playerIndex === this.world.humanIndex);
    if (ownUnits.length === 0) return;
    const p = this.camera.tour ? this.pointVise(screenX, screenY) : this.camera.screenToWorld(screenX, screenY);
    this.issueOrder(p.x, p.y);
  }

  /**
   * Rayon de pointage en unités monde : on vise une cible d'environ 22 pixels
   * à l'écran quel que soit le zoom — la taille d'un bout de doigt.
   */
  /**
   * Le bâtiment illustré visible sous le point monde (x, y), ou null : parmi
   * ceux dont l'image contient le point — un pixel opaque, et pour un chantier
   * dans la partie déjà sortie de terre —, le dernier peint dans l'ordre du
   * peintre : bord nord le plus au sud, puis ordre de création.
   */
  batimentIllustreSous(x, y, playerIndex = null) {
    if (this.camera.tour) {   // le point désigné est déjà le milieu du bâtiment touché (pointVise)
      return this.world.buildings.find((b) => !b.dead && (playerIndex === null || b.playerIndex === playerIndex)
        && x >= b.tx * TILE && x < (b.tx + b.size) * TILE && y >= b.ty * TILE && y < (b.ty + b.size) * TILE) || null;
    }
    let meilleur = null;
    for (const b of this.world.buildings) {
      if (b.dead || (playerIndex !== null && b.playerIndex !== playerIndex)) continue;
      if (meilleur && b.ty < meilleur.ty) continue;   // peint avant : recouvert
      if (b.def.rempart || (b.enLigne && b.complete)) { if (rempartSousLeDoigt(b, x, y)) meilleur = b; continue; }
      const dessin = dessinBatiment(b);
      if (!dessin) continue;
      const s = dessin.sprite;
      const { cellW, cellH } = s.def;
      const { x: dx, y: dy, l: dw, h: dh } = cadreBatiment(s.def, b), sud = (b.ty + b.size) * TILE;
      if (x < dx || x >= dx + dw || y < dy || y >= sud) continue;
      if (!b.complete && !dessin.chantier && y < dy + dh * (1 - Math.max(0.12, b.progressRatio))) continue;
      if (!pixelOpaque(s, dessin.u + ((x - dx) / dw) * cellW, ((y - dy) / dh) * cellH)) continue;
      meilleur = b;   // à bord nord égal, le plus récent est peint en dernier
    }
    return meilleur;
  }

  /**
   * Ce qui est réellement sous le doigt, compte tenu des illustrations. Une
   * unité garde la priorité. Entre bâtiments, celui qu'on voit est celui peint
   * en dernier : une ferme plate au nord du palais est peinte AVANT ses dômes,
   * le joueur voit les dômes, il veut le palais. `playerIndex` restreint à un
   * camp, comme pour entityAt.
   */
  devantSousLeDoigt(p, trouve, playerIndex = null) {
    // Une troupe passe avant le bâtiment — sauf si, là, c'est lui qu'on voit : elle est derrière.
    const cachee = trouve && trouve.kind === 'unit' && !this.camera.tour && this.renderer.estCachee(trouve, p);
    if (trouve && trouve.kind === 'unit' && !cachee) return trouve;
    const illustre = this.batimentIllustreSous(p.x, p.y, playerIndex);
    if (!illustre) return trouve;
    if (cachee) return illustre;
    if (!trouve || trouve.kind !== 'building' || spriteDe(trouve.type, trouve.player.civ)) return illustre;
    // Un bâtiment plat sous le doigt : il gagne s'il est peint après l'illustré.
    const apres = trouve.ty > illustre.ty
      || (trouve.ty === illustre.ty && this.world.buildings.indexOf(trouve) > this.world.buildings.indexOf(illustre));
    return apres ? trouve : illustre;
  }

  tapTolerance() {
    return clamp(16 / this.camera.zoom, 10, 40);
  }

  /** @param cible l'entité déjà reconnue sous le doigt, quand l'ordre la vise elle (réparer, soigner). */
  issueOrder(worldX, worldY, cible = null) {
    const units = this.selection.filter(
      (e) => e.kind === 'unit' && e.playerIndex === this.world.humanIndex);
    if (units.length === 0) return;
    if (this.guide) this.guide.noter('ordre');
    // Hors combat, les soldats rendront les coups en chemin ; en plein combat, le même geste reste un repli.
    // Ce qui est visé se lit ici, sur l'écran du joueur : l'ordre le porte, et le monde n'a plus rien à deviner.
    let vise = cible || this.world.cibleDe(this.world.humanIndex, worldX, worldY, this.tapTolerance());
    if (vise && this.world.enLigne && !this.renderer.isEntityVisible(vise)) vise = null;   // (en ligne, le doigt ne trouve pas ce que le brouillard cache)
    const ordre = { type: 'aller', unites: ids(units), x: worldX, y: worldY, cible: vise ? vise.id : null, garde: !this.world.auCombat(units) };
    // En ligne, l'ordre s'exécute un peu plus tard : la marque et le son, eux, n'attendent pas.
    if (this.guichet.differe) {
      if (this.donner(ordre, (result) => { if (result) this.direOrdre(result); })) this.montrerOrdre(worldX, worldY, this.natureProbable(units, vise, worldX, worldY));
      return;
    }
    this.donner(ordre, (result) => { this.direOrdre(result); this.montrerOrdre(worldX, worldY, result ? result.kind : 'move'); });
  }

  /** En ligne, avant que l'ordre s'exécute : ce qu'il sera, à la couleur près de sa marque au sol. */
  natureProbable(units, vise, x, y) {
    const moi = this.world.humanIndex;
    if (vise && !this.world.allies(vise.playerIndex, moi)) return vise.isAnimal ? 'hunt' : 'attack';
    if (vise && vise.playerIndex === moi && vise.kind === 'building' && !vise.complete && units.some((u) => u.isVillager)) return 'build';
    return units.some((u) => u.isVillager) && this.world.resourceNear(x, y) ? 'gather' : 'move';
  }

  /** Dit au joueur ce que son ordre a donné. */
  direOrdre(result) {
    // Retour explicite : sur un petit écran, on ne voit pas d'un coup d'œil
    // que le groupe s'est étalé sur plusieurs arbres.
    if (result && result.kind === 'gather' && result.res && result.res.banc) {
      this.ui.toast(result.workers > 1 ? txt`${result.workers} bateaux partent pêcher` : txt('Le bateau part pêcher'));
    } else if (result && result.kind === 'livrer') {
      this.ui.toast(txt('La pêche rentre au port'));
    } else if (result && result.kind === 'gather' && result.workers > 1) {
      const lieux = { wood: txt('arbres'), gold: txt('filons'), food: txt('sources de nourriture') };
      const type = result.res ? result.res.type : 'food';
      this.ui.toast(result.spread > 1
        ? txt`${result.workers} ${this.ouvrier(result.workers)} répartis sur ${result.spread} ${lieux[type]}`
        : txt`${result.workers} ${this.ouvrier(result.workers)} envoyé${result.workers > 1 ? 's' : ''} récolter`);
    }
    // Un chantier ne montre pas tout de suite qu'il a reçu du renfort : on le dit.
    if (result && (result.kind === 'build' || result.kind === 'repair') && result.workers > 0) {
      // (Une phrase entière par cas : l'ordre des mots change d'une langue à l'autre.)
      const reparation = result.kind === 'repair';
      this.ui.toast(result.workers > 1
        ? (reparation ? txt`${result.workers} ouvriers envoyés à la réparation` : txt`${result.workers} ouvriers envoyés sur le chantier`)
        : (reparation ? txt('Ouvrier envoyé à la réparation') : txt('Ouvrier envoyé sur le chantier')));
    }
    if (result && result.kind === 'embarquer') this.direEmbarquement(result.workers);
    if (result && result.kind === 'debarquer') this.ui.toast(txt`Débarquement : ${result.workers} à terre`);
    if (result && result.kind === 'hunt') {
      const bete = result.target;
      this.ui.toast(bete.playerIndex === this.world.humanIndex
        ? txt`${bete.def.name} : abattage, ${bete.def.food} de nourriture`
        : txt`Chasse au ${bete.def.name.toLowerCase()} : ${bete.def.food} de nourriture`);
    }
  }

  /** La réponse au doigt : une marque au sol, de la couleur de l'ordre, et un son. */
  montrerOrdre(worldX, worldY, nature) {
    const colors = {
      attack: '#ff6b6b', hunt: '#ff9b6b', gather: '#ffd166', build: '#8ecae6',
      livrer: '#ffd166', repair: '#8ecae6', garrison: '#c39bf6', embarquer: '#c39bf6', debarquer: '#9bf6a0', move: '#9bf6a0', heal: '#8ff0c0',
    };
    this.pingOrder(worldX, worldY, colors[nature] || '#9bf6a0');
    this.audio.play('order');
    this.vibrate(8);
  }

  pingOrder(x, y, color) {
    this.world.effects.push({ kind: 'ping', x, y, life: 0.6, max: 0.6, color });
  }

  boxSelect(box) {
    // (Vue à 360° : un rectangle d'écran n'en est plus un au sol. On compare à l'écran.)
    const auSol = !this.camera.tour, coin = (x, y) => (auSol ? this.camera.screenToWorld(x, y) : { x, y });
    const a = coin(box.x0, box.y0), b = coin(box.x1, box.y1);
    const minX = Math.min(a.x, b.x), maxX = Math.max(a.x, b.x);
    const minY = Math.min(a.y, b.y), maxY = Math.max(a.y, b.y);
    const inBox = (e) => { const p = auSol ? e : this.camera.tour.versEcran(e.x, e.y, 10); return p.x >= minX && p.x <= maxX && p.y >= minY && p.y <= maxY; };
    const mine = this.world.humanIndex;
    // Un rectangle sélectionne ce qu'il contient, sans filtrage malin : le
    // contraire surprend (un seul éclaireur retenu sur une dizaine de
    // villageois). Pour ne prendre qu'un type, le double tap est là.
    let picked = this.world.units.filter(
      (u) => !u.dead && !u.garrisonedIn && u.playerIndex === mine && inBox(u));
    if (picked.length === 0) {
      picked = this.world.buildings.filter((b) => !b.dead && b.playerIndex === mine && inBox(b)).slice(0, 1);
    }
    this.setSelection(picked);
    if (picked.length > 0) { this.audio.play('select'); this.vibrate(10); if (this.guide) this.guide.noter('rectangle'); }
  }

  selectSameTypeOnScreen(entity) {
    const view = this.renderer.visibleTileRange(), cam = this.camera;
    const aLEcran = cam.tour
      ? (u) => { const p = cam.tour.versEcran(u.x, u.y); return p.z > 0 && p.x >= 0 && p.x <= cam.viewWidth && p.y >= 0 && p.y <= cam.viewHeight; }
      : (u) => u.x >= view.left && u.x <= view.right && u.y >= view.top && u.y <= view.bottom;
    const same = this.world.units.filter((u) => !u.dead
      && u.playerIndex === entity.playerIndex && u.type === entity.type && aLEcran(u));
    this.setSelection(same.length ? same : [entity]);
    if (this.guide) this.guide.noter('double');
    this.ui.toast(`${same.length} ${nomDe(entity.type, entity.player.civ, same.length)}`);
  }

  filterSelection(type) {
    const filtered = this.selection.filter((e) => e.type === type);
    if (filtered.length) this.setSelection(filtered);
  }

  /**
   * Plus aucun ordre en attente d'un appui (attaque, abri, ralliement) : sa
   * consigne s'efface avec lui — sauf pendant une pose, dont la consigne a
   * pris sa place et doit rester tant que le fantôme est là.
   */
  desarmer() {
    if (!this.attackMoveArmed && !this.rallyArmed && !this.garrisonArmed && !this.consigneArmee && !this.pouvoirArme) return;
    if (this.pouvoirArme) { this.pouvoirArme = null; this.tirage = null; this.renderer.pouvoirs.visee = null; }
    this.attackMoveArmed = false; this.rallyArmed = false; this.garrisonArmed = false; this.consigneArmee = false;
    if (!this.buildMode) this.ui.setBuildHint('');
  }

  /**
   * La croix du panneau : tout lâcher d'un doigt. Sans elle, une sélection ne
   * se quittait qu'au clavier, et le moindre appui raté partait en ordre. La
   * pose en cours et l'ordre armé partent avec : après la croix, plus rien en main.
   */
  lacherSelection() {
    if (this.buildMode) this.cancelBuild();
    this.desarmer();
    this.ui.setBuildHint('');   // plus rien en main : aucune consigne ne reste
    this.setSelection([]);
  }

  /**
   * Pastille « Armée » : un toucher prend TOUTE l'armée, où qu'elle soit sur
   * la carte — la vue ne bouge pas, pour donner l'ordre là où l'on regarde ;
   * un second toucher (elle est déjà en main) amène la vue sur elle.
   */
  selectArmy() {
    const geste = toucherArmee(this.world, this.world.humanIndex, this.selection);
    if (!geste) { this.ui.toast(txt('Aucun soldat pour l’instant')); this.audio.play('error'); return; }
    if (geste.voir) {
      this.camera.centerOn(geste.voir.x, geste.voir.y);
    } else {
      this.desarmer();
      this.setSelection(geste.prendre || [geste.abri]);
      if (geste.abri) {
        // Toute l'armée est à l'abri : on montre l'abri, son bouton « Libérer » est là.
        this.camera.centerOn(geste.abri.x, geste.abri.y);
        this.ui.toast(geste.abri.kind === 'unit' ? txt('Vos soldats sont à bord : « Débarquer » les pose à terre') : txt('Vos soldats sont à l’abri : « Libérer » les fait sortir'));
      }
    }
    this.audio.play('select');
  }

  /** Applique une attitude à toute la sélection. */
  setStance(stanceId) {
    const units = this.selection.filter(
      (e) => e.kind === 'unit' && e.playerIndex === this.world.humanIndex);
    if (units.length === 0) return;
    this.donner({ type: 'attitude', unites: ids(units), attitude: stanceId }, () => this.ui.refreshSelection(true));
    this.audio.play('click');
  }

  /** Cloche du village : tout le monde à l'abri, ou tout le monde dehors. */
  ringTownBell() { this.donner({ type: 'cloche' }, (result) => { if (result) this.direCloche(result); }); }

  direCloche(result) {
    if (result.sheltered > 0) {
      // Abris pleins : on dit combien restent dehors, au lieu de les compter à l'abri.
      this.ui.toast(result.sansPlace > 0
        ? txt`${result.sheltered} ${this.ouvrier(result.sheltered)} à l'abri — ${result.sansPlace} sans place`
        : txt`${result.sheltered} ${this.ouvrier(result.sheltered)} à l'abri`, 'warn');
      this.audio.play('alert');
      this.vibrate([12, 40, 12]);
    } else if (result.released > 0) {
      this.ui.toast(txt`${result.released} ${this.ouvrier(result.released)} ${accord(result.released, 'retourne', 'retournent')} au travail`);
      this.audio.play('order');
    } else {
      this.ui.toast(result.sansPlace > 0 ? txt('Abris pleins')
        : result.abris > 0 ? txt`Aucun ${this.ouvrier()} à abriter` : txt('Aucun abri disponible'), 'error');
      this.audio.play('error');
    }
    this.ui.refreshSelection(true);
  }

  releaseGarrison(building) {
    this.donner({ type: 'liberer', batiment: building.id }, (released) => {
      this.audio.play(released && released.length ? 'order' : 'error');
      this.ui.refreshSelection(true);
    });
  }

  // --- Les troupes à bord des navires (js/transport.js) ---------------------

  /** Ces troupes montent à bord de ce navire. Rend faux si aucune n'est partie (en ligne, on ne le sait pas encore). */
  embarquer(units, navire) {
    let parties = true;
    this.donner({ type: 'embarquer', unites: ids(units), navire: navire.id }, (partis) => {
      parties = partis > 0;
      if (!parties) { this.audio.play('error'); return; }
      this.direEmbarquement(partis);
      this.audio.play('order');
      this.vibrate(10);
      this.pingOrder(navire.x, navire.y, '#c39bf6');
      this.ui.refreshSelection(true);
    });
    return parties;
  }

  direEmbarquement(partis) {
    // (La première fois, on dit la suite.)
    const neuf = !this.gestesDits.has('embarquer');
    this.gestesDits.add('embarquer');
    this.ui.toast(neuf ? txt`${partis} montent à bord. Ensuite, touchez la terre où débarquer` : txt`${partis} montent à bord`);
  }

  /** Le bouton « Embarquer » d'un navire : il appelle les soldats au repos tout près. */
  appelerABord(navires) {
    this.donner({ type: 'appeler', navires: ids(navires) }, (partis) => {
      if (partis > 0) { this.audio.play('order'); this.ui.toast(txt`${partis} montent à bord`); }
      else { this.audio.play('error'); this.ui.toast(txt('Aucun soldat au repos tout près : sélectionnez vos troupes, puis touchez le navire'), 'error'); }
      this.ui.refreshSelection(true);
    });
  }

  /** Le bouton « Débarquer » : à la rive la plus proche. */
  debarquer(navires) {
    this.donner({ type: 'debarquer', navires: ids(navires) }, (a) => {
      if (a > 0) { this.audio.play('order'); this.ui.toast(txt('Cap sur la rive la plus proche')); } else this.audio.play('error');
      this.ui.refreshSelection(true);
    });
  }

  stopSelection() {
    const unites = this.selection.filter((e) => e.kind === 'unit' && e.playerIndex === this.world.humanIndex);
    if (unites.length) this.donner({ type: 'arreter', unites: ids(unites) }, () => this.ui.refreshSelection(true));
    this.desarmer();   // l'ordre armé tombe avec sa consigne (« Touchez la zone à attaquer » restait)
    this.ui.refreshSelection(true);
  }

  toggleAttackMove() {
    this.attackMoveArmed = !this.attackMoveArmed;
    this.rallyArmed = false;
    this.garrisonArmed = false;
    this.ui.setBuildHint(this.attackMoveArmed ? txt('Touchez la zone à attaquer') : '');
    this.ui.refreshSelection(true);
  }

  toggleRally() {
    this.rallyArmed = !this.rallyArmed;
    this.attackMoveArmed = false;
    this.garrisonArmed = false;
    this.ui.setBuildHint(this.rallyArmed ? txt('Touchez le point de ralliement') : '');
    this.ui.refreshSelection(true);
  }

  toggleGarrison() {
    this.garrisonArmed = !this.garrisonArmed;
    this.attackMoveArmed = false;
    this.rallyArmed = false;
    this.ui.setBuildHint(this.garrisonArmed ? txt`Touchez le ${nomDe('towncenter', this.civ)} ou la tour où s’abriter` : '');
    this.ui.refreshSelection(true);
  }

  // --- Construction ---------------------------------------------------------

  openBuildMenu() { this.ui.openBuildMenu(); }

  startBuildMode(type) {
    this.buildMode = { type, tx: 0, ty: 0, valid: false };
    this.ui.closeBuildMenu();
    if (type === 'mur') {   // le rempart se trace au doigt (js/trace-rempart.js)
      this.renderer.ghost = this.buildMode;
      this.buildMode.trace = new TraceRempart(this);
      this.traceChange();
      return;
    }
    this.ui.setBuildHint(BUILDING_TYPES[type].portail
      ? txt`${ficheDe(type, this.civ).name} : touchez un de vos murs, ou l’endroit où ouvrir (2 doigts pour déplacer la vue)`
      : BUILDING_TYPES[type].rive
      ? txt`${ficheDe(type, this.civ).name} : touchez une rive, au bord d’une grande eau (2 doigts pour déplacer la vue)`
      : txt`${ficheDe(type, this.civ).name} : touchez l'emplacement (2 doigts pour déplacer la vue)`);
    const center = this.camera.screenToWorld(this.camera.viewWidth / 2, this.camera.viewHeight / 2);
    this.updateGhostWorld(center.x, center.y);
  }

  // --- Le doigt pendant une pose (js/input.js) : il promène le fantôme, ou trace le rempart.

  poserLeDoigt(x, y) {
    const { trace } = this.buildMode;
    if (trace) trace.commencer(x, y); else this.updateGhost(x, y);
  }

  menerLeDoigt(x, y, glisse) {
    const { trace } = this.buildMode;
    if (trace) { if (glisse) trace.suivre(x, y); return; }
    this.updateGhost(x, y);
    if (glisse) this.ui.setBuildHint('');   // le doigt a compris : la consigne laisse voir le terrain
  }

  /** Le doigt se lève après avoir glissé : le rempart garde sa ligne, un bâtiment se pose là où on l'a mené. */
  leverLeDoigt(x, y) {
    if (!this.buildMode) return;
    if (this.buildMode.trace) this.buildMode.trace.finir(); else if (x !== undefined) this.confirmBuild(x, y);
  }

  // --- Un bâtiment tiré de la barre du bas (js/barre-bas.js) : il suit le doigt, en points d'écran.

  /** `barre` : le doigt est encore sur la barre — lâché là, rien ne se bâtit. */
  tirerLeBatiment(clientX, clientY, barre = false) {
    if (!this.buildMode) return;
    const r = this.canvas.getBoundingClientRect(), x = clientX - r.left, y = clientY - r.top;
    if (!this.tirage && !barre && !this.buildMode.trace) this.ui.setBuildHint(txt`${ficheDe(this.buildMode.type, this.civ).name} : levez le doigt là où bâtir`);
    this.tirage = barre ? null : { x, y };
    if (!this.buildMode.trace) this.updateGhost(x, y);
  }

  lacherLeBatiment(clientX, clientY) {
    this.tirage = null;
    if (!this.buildMode || this.buildMode.trace) return;   // (un rempart se trace ensuite, au doigt)
    const r = this.canvas.getBoundingClientRect();
    this.confirmBuild(clientX - r.left, clientY - r.top);
  }

  /** Le bâtiment tiré approche d'un bord : la carte avance d'elle-même. */
  avancerAuBord(dt) {
    if (!this.tirage || !(this.buildMode || this.pouvoirArme)) return;
    const { x, y } = this.tirage, l = this.camera.viewWidth, bord = 38, haut = 96, pas = 460 * dt;
    const dx = x < bord ? 1 : x > l - bord ? -1 : 0, dy = y < haut ? 1 : 0;
    if (!dx && !dy) return;
    this.camera.panByScreen(dx * pas, dy * pas);
    if (this.pouvoirArme) this.viserLePouvoir(x, y);
    else if (!this.buildMode.trace) this.updateGhost(x, y);
  }

  // --- Le pouvoir de son peuple (js/pouvoirs.js) : un bouton touché ou tiré, puis le terrain (js/barre-bas.js).

  /** Le bouton est touché : le prochain toucher sur le terrain lance ce geste. */
  armerPouvoir(geste) {
    this.desarmer();
    if (this.buildMode) this.cancelBuild();
    this.pouvoirArme = { geste, depart: null };
    this.ui.setBuildHint(FICHES_DES_GESTES[geste].consigne);
    this.ui.pouvoir.rafraichir();
  }

  /** Le cercle sous le doigt : bleu là où le geste peut partir, rouge ailleurs. (x, y : points de l'écran de jeu.) */
  viserLePouvoir(x, y) {
    const { geste, depart } = this.pouvoirArme, p = this.camera.tour ? this.pointVise(x, y) : this.camera.screenToWorld(x, y);
    const raison = depart ? this.world.pouvoirs.obstacle(this.world.humanIndex, geste, depart.x, depart.y, p.x, p.y) : this.world.pouvoirs.obstacle(this.world.humanIndex, geste, p.x, p.y);
    const rayon = TILE * ((POUVOIRS[geste] || POUVOIRS.etoiles[geste]).rayon || 1.3);
    this.renderer.pouvoirs.visee = { geste, x: p.x, y: p.y, bon: !raison, depart, rayon };
    return p;
  }

  /** `chezLui` : le doigt est revenu sur le bouton — lâché là, rien ne part. */
  tirerLePouvoir(clientX, clientY, chezLui = false) {
    if (!this.pouvoirArme) return;
    const r = this.canvas.getBoundingClientRect(), x = clientX - r.left, y = clientY - r.top;
    this.tirage = chezLui ? null : { x, y };
    if (chezLui) this.renderer.pouvoirs.visee = this.pouvoirArme.depart ? { depart: this.pouvoirArme.depart, rayon: TILE * 1.3 } : null;
    else this.viserLePouvoir(x, y);
  }

  lacherLePouvoir(clientX, clientY) {
    this.tirage = null;
    if (!this.pouvoirArme) return;
    const r = this.canvas.getBoundingClientRect(), p = this.viserLePouvoir(clientX - r.left, clientY - r.top);
    this.poserLePouvoir(p.x, p.y);
  }

  /** Le point est donné. Le portail en demande deux : ceux qui partent, puis l'arrivée. */
  poserLePouvoir(x, y) {
    const { geste, depart } = this.pouvoirArme, moi = this.world.humanIndex, p = this.world.pouvoirs;
    if (geste === 'portail' && !depart) {
      const raison = p.obstacle(moi, geste, x, y);
      if (raison) { this.refuserLePouvoir(geste, raison); return; }
      this.pouvoirArme.depart = { x, y };
      this.renderer.pouvoirs.visee = { depart: { x, y }, rayon: TILE * 1.3 };
      this.ui.setBuildHint(txt('Touchez maintenant l’endroit où le portail doit mener'));
      this.audio.play('order');
      this.vibrate(8);
      return;
    }
    if (depart) this.lancerLePouvoir(geste, depart.x, depart.y, x, y); else this.lancerLePouvoir(geste, x, y);
  }

  lancerLePouvoir(geste, x = 0, y = 0, x2 = null, y2 = null) {
    const p = this.world.pouvoirs, moi = this.world.humanIndex, raison = p.obstacle(moi, geste, x, y, x2, y2);
    if (raison) { this.refuserLePouvoir(geste, raison); return false; }
    this.donner({ type: 'pouvoir', geste, x, y, x2, y2 }, () => this.ui.pouvoir.rafraichir());
    this.desarmer();
    this.vibrate([14, 40, 24]);
    return true;
  }

  /** Le geste ne part pas : on dit pourquoi, et il reste armé — sauf si la jauge s'est vidée entre-temps. */
  refuserLePouvoir(geste, raison) {
    this.audio.play('error');
    const v = this.renderer.pouvoirs.visee;
    this.renderer.pouvoirs.visee = v && v.depart ? { depart: v.depart, rayon: v.rayon } : null;
    if (raison === 'attente') { this.desarmer(); this.ui.pouvoir.attendre(geste); return; }
    this.ui.toast({
      appui: txt('Trop loin : il faut un de vos soldats ou de vos bâtiments tout près'),
      ennemi: txt('Trop près d’un bâtiment ennemi : un portail ne s’y ouvre pas'),
      sol: txt('Un portail ne peut pas s’ouvrir ici'),
      proche: txt('Trop près du départ : touchez plus loin'),
      troupe: txt('Aucun de vos soldats par ici : touchez ceux qui doivent partir'),
      lieu: txt('Vous n’avez pas encore exploré cet endroit'),
    }[raison], 'warn');
  }

  /** Ce que font les pouvoirs s'entend et se dit : le sien en bref, celui d'en face avec sa parade. */
  direLePouvoir(e) {
    const w = this.world, mien = e.player === w.humanIndex, ami = w.allies(e.player, w.humanIndex), vu = e.x === undefined || w.isVisible(e.x, e.y);
    const voir = () => { this.lastAttackPoint = { x: e.x, y: e.y }; this.voirAttaque(); };
    if (e.type === 'pouvoirPret') {
      if (!mien) return;
      this.audio.play('trained');
      if (this.gestesDits.has(e.geste)) return;   // (la première fois avec des mots ; ensuite le bouton s'allume)
      this.gestesDits.add(e.geste);
      this.ui.toast(e.geste === 'maree' ? txt('La marée est haute : touchez son bouton, puis l’endroit où l’eau doit monter')
        : e.geste === 'rage' ? txt('Le clan est en rage : touchez le cor pour sonner la charge !')
          : e.geste === 'gel' ? txt('Le Grand Gel est prêt : touchez son bouton, puis l’endroit à geler')
          : e.geste === 'levee' ? txt('La Levée est prête : touchez son bouton, puis l’endroit d’où vos morts doivent sortir')
          : e.geste === 'petales' ? txt('Le Vent des pétales est prêt : touchez son bouton, puis les soldats à protéger')
          : e.geste === 'jungle' ? txt('La Jungle est prête : touchez son bouton, puis les soldats à cacher')
            : txt('Assez de poussière pour un sort : touchez un bouton, puis le terrain'), 'good');
    } else if (e.type === 'midi') {
      this.audio.play('midi');
      if (mien) this.ui.toast(txt('Midi ! Votre armée court et frappe plus fort'), 'good');
      else if (!ami) this.ui.toast(txt('Midi ! L’armée des Solariens court et frappe plus fort : tenez bon'), 'warn');
    } else if (e.type === 'midiPasse') {
      if (mien) this.ui.toast(txt('Le soleil redescend : votre armée est fatiguée un moment'));
      else if (!ami) this.ui.toast(txt('Les Solariens sont fatigués : c’est le moment de frapper'), 'good');
    } else if (e.type === 'etoiles') {
      if (vu) this.audio.play('etoiles');
    } else if (e.type === 'portail') {
      if (vu || mien) this.audio.play('portail');
    } else if (e.type === 'gelPris') {
      if (vu || mien) this.audio.play('craque');
    } else if (e.type === 'glaceCraque') {
      // (On le dit à qui a des troupes dessus ; les autres l'entendent.)
      const dessus = w.units.some((u) => u.playerIndex === w.humanIndex && !u.def.naval && w.glace.craqueSous(u));
      if (vu || dessus) this.audio.play('craque');
      if (dessus) this.ui.toast(txt('La glace craque ! Ramenez vos troupes à terre'), 'error', voir);
    } else if (e.type === 'glaceFond') {
      const perdus = e.noyes[w.humanIndex];
      if (perdus > 0) this.ui.toast(txt`La glace a cédé sous ${perdus} des vôtres`, 'error', voir);
    } else if (e.geste === 'rage') {
      this.audio.play('cor');
      if (!ami) this.ui.toast(txt('Les Gorvaks sonnent la charge ! 20 secondes à tenir : rentrez derrière vos murs'), 'error');
    } else if (e.geste === 'portail') {
      this.audio.play('portail');
      if (!ami) { this.foyers.signaler(e.x2, e.y2); this.ui.toast(txt('Un portail ennemi s’ouvre ! Touchez pour voir où'), 'error', () => { this.lastAttackPoint = { x: e.x2, y: e.y2 }; this.voirAttaque(); }); }
    } else if (vu || ami) {
      this.audio.play(e.geste === 'maree' || e.geste === 'gel' || e.geste === 'levee' || e.geste === 'petales' || e.geste === 'jungle' ? e.geste : 'sort');
      if (!ami) this.ui.toast(e.geste === 'maree' ? txt('Marée ennemie : sortez vos soldats de l’eau') : e.geste === 'pluie' ? txt('Pluie d’étoiles : écartez vos soldats du cercle !')
        : e.geste === 'levee' ? txt('La terre s’ouvre : des squelettes ennemis en sortent. Ils ne tiennent que 30 secondes')
        : e.geste === 'petales' ? txt('Des pétales protègent l’ennemi : un de vos tirs sur quatre s’y perd. Attirez-le dehors')
        : e.geste === 'jungle' ? txt('La jungle pousse : vos soldats n’y voient plus l’ennemi. Reculez, il se montre dès qu’il frappe')
        : e.geste === 'gel' ? txt('Grand Gel ennemi : sortez vos soldats du givre, ils y encaissent plus de dégâts') : txt('Un dôme protège l’ennemi : vos flèches n’y entrent pas'), 'warn', voir);
    }
  }

  /** Qui récolte quoi, en pourcentage ; null : on ne tient plus de parts (js/parts.js). */
  repartirOuvriers(parts) {
    this.donner({ type: 'repartition', parts }, (r) => {
      if (!r) return;
      if (!parts) { this.ui.toast(txt`Répartition arrêtée : vos ${this.ouvrier(2)} restent à leur poste`); return; }
      this.audio.play('order');
      this.vibrate(10);
      const labels = { food: txt('nourriture'), wood: txt('bois'), gold: txt('or') };
      for (const t of r.manque) this.ui.toast(txt`Plus de ${labels[t]} à portée — construisez une ferme ou explorez`, 'warn');
    });
  }

  /** Un second doigt se pose, ou le système reprend la main : le geste en cours ne trace rien. */
  lacherLeTrace() { this.buildMode?.trace?.lacher(); }

  /** Le tracé vient de changer : la barre du rempart dit son prix, la consigne dit la suite. */
  traceChange() {
    const trace = this.buildMode?.trace;
    if (!trace) return;
    const { trous } = trace.bilan(), vide = trace.vide && !trace.doigt;
    this.ui.setBuildHint(vide ? txt('Glissez le doigt pour tracer le rempart (2 doigts pour déplacer la vue)')
      : trous > 0 ? txt('Les cases en rouge sont impossibles : le mur les saute')
        : trace.plan.portails > 0 ? txt('Continuez la ligne, ou touchez « Bâtir »') : txt('Touchez le mur pour y ouvrir un portail'), trace);
  }

  /** « Bâtir » : la ligne tracée devient des chantiers, jusqu'où vont les ressources. */
  batirRempart() {
    const trace = this.buildMode?.trace;
    if (!trace) return;
    const { payes, total } = trace.bilan();
    if (payes === 0) {
      this.ui.toast(total ? txt('Ressources insuffisantes') : txt('Glissez le doigt pour tracer le rempart (2 doigts pour déplacer la vue)'), 'error');
      this.audio.play('error');
      return;
    }
    const debut = trace.plan.cases.find((c) => BUILDING_TYPES[c.etat]);
    const choisis = this.selection.filter((e) => e.kind === 'unit' && e.isVillager);
    const crew = choisis.length ? choisis : this.pickNearestVillagers(debut.tx, debut.ty, payes > 12 ? 3 : 2);
    const paires = (cases) => cases.map((c) => [c.tx, c.ty]);
    this.donner({ type: 'rempart', cases: paires(trace.cases()), portails: paires(trace.portails()), unites: ids(crew) }, (effet) => {
      if (!effet || !effet.poses.length) return;
      const { poses, manque } = effet;
      this.audio.play('place');
      this.vibrate(14);
      const ouvriers = accord(crew.length, 'ouvrier', 'ouvriers');
      this.ui.toast(manque > 0
        ? txt`Rempart lancé en partie (${poses.length} sur ${poses.length + manque}) : ressources insuffisantes pour la suite`
        : txt`Rempart lancé — ${crew.length} ${ouvriers}`, manque > 0 ? 'warn' : 'info');
      if (!this.guichet.differe) this.cancelBuild();
    });
    if (this.guichet.differe) this.cancelBuild();   // (le tracé est parti : l'écran se libère sans attendre)
  }

  updateGhost(screenX, screenY) {
    const p = this.camera.screenToWorld(screenX, screenY);
    this.updateGhostWorld(p.x, p.y);
  }

  updateGhostWorld(worldX, worldY) {
    if (!this.buildMode) return;
    const def = BUILDING_TYPES[this.buildMode.type];
    const tx = Math.round(worldX / TILE - def.size / 2);
    const ty = Math.round(worldY / TILE - def.size / 2);
    this.buildMode.tx = clamp(tx, 0, this.world.map.w - def.size);
    this.buildMode.ty = clamp(ty, 0, this.world.map.h - def.size);
    this.buildMode.valid = this.world.canPlace(
      this.world.humanIndex, this.buildMode.type, this.buildMode.tx, this.buildMode.ty);
    // Un arbre, un mur sous un coin du bâtiment : sous un pouce, une case se rate d'un rien. Il se cale à côté, à deux cases au plus.
    if (!this.buildMode.valid && !def.rive && !def.rempart) {
      let mieux = null, pres = Infinity;
      for (let dy = -2; dy <= 2; dy++) for (let dx = -2; dx <= 2; dx++) {
        const x = this.buildMode.tx + dx, y = this.buildMode.ty + dy, d = Math.hypot(x + def.size / 2 - worldX / TILE, y + def.size / 2 - worldY / TILE);
        if (d < pres && this.world.canPlace(this.world.humanIndex, this.buildMode.type, x, y)) { pres = d; mieux = { x, y }; }
      }
      if (mieux) { this.buildMode.tx = mieux.x; this.buildMode.ty = mieux.y; this.buildMode.valid = true; }
    }
    // Un port ne tient que sur une rive : un doigt posé à côté l'y amène, sur la place libre la plus proche.
    if (def.rive && !this.buildMode.valid) {
      const place = portLePlusProche(this.world.map, this.buildMode.tx, this.buildMode.ty, 7,
        (x, y) => this.world.canPlace(this.world.humanIndex, this.buildMode.type, x, y));
      if (place) { this.buildMode.tx = place.tx; this.buildMode.ty = place.ty; this.buildMode.valid = true; }
    }
    // Un portail : le mur à soi qu'on a presque touché le reçoit — sous un pouce, une case se rate d'un rien.
    if (def.portail) {
      const { remparts } = this.world, moi = this.world.humanIndex, ici = remparts.en(tx, ty);
      if (!ici || ici.type !== 'mur') {
        let mieux = null, pres = 1.8 * TILE;
        for (const b of this.world.buildings) {
          if (b.dead || b.playerIndex !== moi || b.type !== 'mur') continue;
          const d = Math.hypot(b.x - worldX, b.y - worldY);
          if (d < pres && this.world.canPlace(moi, 'portail', b.tx, b.ty)) { pres = d; mieux = b; }
        }
        if (mieux) { this.buildMode.tx = mieux.tx; this.buildMode.ty = mieux.ty; this.buildMode.valid = true; }
      }
      this.buildMode.plan = this.buildMode.valid ? remparts.planPortail(moi, this.buildMode.tx, this.buildMode.ty) : null;
    }
    if (def.rive) this.buildMode.cap = Math.max(0, capDuPort(this.world.map, this.buildMode.tx, this.buildMode.ty));
    this.renderer.ghost = this.buildMode;
  }

  confirmBuild(screenX, screenY) {
    if (!this.buildMode) return;
    if (this.buildMode.trace) {
      const fait = this.buildMode.trace.toucher(screenX, screenY);
      if (fait === 'impossible') { this.ui.toast(txt('Un portail demande un mur de chaque côté, sur une ligne droite'), 'error'); this.audio.play('error'); } else { this.audio.play('click'); this.vibrate(8); }
      return;
    }
    if (screenX !== undefined) this.updateGhost(screenX, screenY);
    const { type, tx, ty, valid } = this.buildMode;
    if (!valid) {
      this.ui.toast(BUILDING_TYPES[type].rive ? txt('Un port se pose sur une rive, au bord d’une grande eau') : txt('Emplacement impossible ici'), 'error');
      this.audio.play('error');
      return;
    }
    const builders = this.selection.filter((e) => e.kind === 'unit' && e.isVillager);
    const crew = builders.length ? builders : this.pickNearestVillagers(tx, ty, 2);
    // Qui était déjà sur un chantier ? Pour eux, la pose s'ajoute à la file.
    const dejaOccupes = crew.filter((v) => v.state === 'build').length;
    this.donner({ type: 'batir', batiment: type, tx, ty, unites: ids(crew) }, (site) => {
      if (!site) return;
      this.audio.play('place');
      this.vibrate(14);
      const fiche = ficheDe(type, this.civ);
      const nom = fiche.name;
      const ouvriers = accord(crew.length, 'ouvrier', 'ouvriers');
      this.ui.toast(dejaOccupes === crew.length && crew.length > 0
        ? txt`${nom} ajouté${fiche.fem ? 'e' : ''} à la file — ${crew.length} ${ouvriers}`
        : txt`${nom} lancé${fiche.fem ? 'e' : ''} — ${crew.length} ${ouvriers}`);
      if (!this.guichet.differe) this.cancelBuild();
    });
    if (this.guichet.differe) this.cancelBuild();   // (un second toucher poserait le même une seconde fois)
  }

  pickNearestVillagers(tx, ty, count) {
    const x = tx * TILE, y = ty * TILE;
    return this.world.units
      .filter((u) => !u.dead && u.playerIndex === this.world.humanIndex && u.isVillager
        && villagerTask(u) !== 'abri')   // à l'abri, il ne viendrait pas bâtir
      .sort((a, b) => dist2(a.x, a.y, x, y) - dist2(b.x, b.y, x, y))
      .slice(0, count);
  }

  cancelBuild() {
    this.buildMode = null;
    this.tirage = null;
    this.renderer.ghost = null;
    this.ui.closeBuildMenu();
    this.ui.setBuildHint('');
  }

  cancelConstruction(building) {
    // Le chantier qui tient seul le camp en jeu (Classique : plus rien d'autre
    // qui forme des troupes) : deux appuis, comme pour « Détruire ».
    if (this.world.destructionFatale(building) && !this.demolitionEnAttente(building)) {
      this.demolitionArmee = { id: building.id, jusqua: performance.now() + 3000 };
      this.ui.toast(txt('Ce chantier seul vous tient en jeu : l’annuler, c’est perdre la partie. Touchez « Confirmer » pour l’annuler.'), 'error');
      this.ui.refreshSelection(true);
      return;
    }
    // Un morceau de rempart : toute la suite pas encore commencée s'annule avec lui.
    this.donner({ type: 'annulerChantier', batiment: building.id }, (annule) => {
      if (!annule) return;
      this.ui.toast(txt('Chantier annulé, ressources rendues'));
      if (this.selection.includes(building)) this.setSelection([]);
    });
  }

  /** Destruction demandée une première fois, en attente de confirmation (sinon null). */
  demolitionEnAttente(building) {
    const d = this.demolitionArmee;
    return !!d && d.id === building.id && performance.now() < d.jusqua;
  }

  /**
   * Détruire un de ses bâtiments : deux appuis, trois secondes au plus
   * d'écart. Un seul appui rasait le Centre-Ville — en Express, la défaite
   * sur-le-champ, pour un doigt qui visait « Ralliement » juste à côté.
   */
  demolish(building) {
    if (!this.demolitionEnAttente(building)) {
      this.demolitionArmee = { id: building.id, jusqua: performance.now() + 3000 };
      // Celui qui tient seul le camp en jeu : le dernier Centre-Ville en
      // Express ; en Classique, le dernier Centre-Ville ou bâtiment militaire.
      const dernier = this.world.destructionFatale(building);
      this.ui.toast(dernier
        ? txt`Votre dernier ${building.type === 'towncenter' ? nomDe('towncenter', this.civ) : txt('bâtiment militaire')} : le détruire, c’est perdre la partie. Touchez « Confirmer » pour le raser.`
        : txt`Touchez « Confirmer » pour raser : ${ficheDe(building.type, building.player.civ).name}.`, dernier ? 'error' : 'info');
      this.ui.refreshSelection(true);
      return;
    }
    this.demolitionArmee = null;
    // Les occupants sortent, la file payée est rendue (voir World.raserBatiment).
    this.donner({ type: 'raser', batiment: building.id }, (effet) => {
      if (!effet) return;
      const { sortis, rembourse } = effet, fiche = ficheDe(building.type, building.player.civ);
      const suites = [];
      if (sortis > 0) suites.push(txt`${sortis} unité(s) sortie(s)`);
      if (rembourse) suites.push(txt('file remboursée'));
      this.ui.toast(txt`${fiche.name} détruit${fiche.fem ? 'e' : ''}${suites.length ? ' — ' + suites.join(', ') : ''}`);
      if (this.selection.includes(building)) this.setSelection([]);
    });
  }

  /** Le portail : verrouillé, il reste fermé même pour les siens. */
  verrouiller(building, oui) {
    this.donner({ type: 'verrou', batiment: building.id, ferme: !!oui }, (fait) => {
      if (!fait) return;
      this.vibrate(10);
      this.ui.toast(oui ? txt('Portail verrouillé : personne ne passe') : txt('Portail déverrouillé'));
      this.ui.refreshSelection(true);
    });
  }

  /** Un portail à la place de ce morceau de mur. */
  ouvrirUnPortail(mur) {
    const crew = this.pickNearestVillagers(mur.tx, mur.ty, 2);
    this.donner({ type: 'batir', batiment: 'portail', tx: mur.tx, ty: mur.ty, unites: ids(crew) }, (site) => {
      if (!site) { this.audio.play('error'); return; }
      this.audio.play('place');
      if (!this.selection.length || this.selection.includes(mur) || !this.guichet.differe) this.setSelection([site]);
    });
  }

  trainUnit(building, unitType) {
    this.donner({ type: 'former', batiment: building.id, troupe: unitType }, () => this.ui.refreshSelection(true));
    if (this.guide) this.guide.noter('formation');
    prevoirTroupe(unitType, building.player.civ);   // ses planches se chargent pendant la formation
  }
  /** Retirer de la file ce qui s'y trouve à ce rang : payé, il est rendu. */
  annulerFile(building, rang) {
    const quoi = building.queue[rang];
    if (quoi) this.donner({ type: 'annulerFile', batiment: building.id, rang, quoi: quoi.id }, () => this.ui.refreshSelection(true));
  }
  researchTech(building, techId) { this.donner({ type: 'recherche', batiment: building.id, tech: techId }, () => this.ui.refreshSelection(true)); }
  advanceAge(building) {
    this.donner({ type: 'age', batiment: building.id }, (parti) => {
      if (parti) this.ui.toast(txt('Passage à l’âge suivant lancé…'), 'good');
      this.ui.refreshSelection(true);
    });
  }

  // --- Ouvriers : c'est le joueur qui affecte -------------------------------

  humanVillagers() {
    return this.world.units.filter(
      (u) => !u.dead && u.playerIndex === this.world.humanIndex && u.isVillager);
  }

  /** Répartition des villageois par métier, pour la barre et le panneau. */
  workerStats() {
    const stats = { food: 0, wood: 0, gold: 0, build: 0, move: 0, idle: 0, total: 0 };
    for (const v of this.humanVillagers()) {
      const task = villagerTask(v);
      if (stats[task] === undefined) stats[task] = 0;
      stats[task]++;
      stats.total++;
    }
    // (Un bateau de pêche à l'arrêt attend lui aussi des ordres.)
    stats.idle += this.idleVillagers().filter((u) => u.def.peche).length;
    return stats;
  }

  villagersWithTask(task) {
    return this.humanVillagers().filter((v) => villagerTask(v) === task);
  }

  selectWorkerGroup(task) {
    const group = this.villagersWithTask(task);
    if (group.length === 0) { this.ui.toast(txt`Aucun ${this.ouvrier()} à ce poste`); return; }
    this.setSelection(group);
    this.camera.centerOn(group[0].x, group[0].y);
    this.audio.play('select');
  }

  /**
   * Villageois qu'on peut détourner : les inactifs d'abord, puis ceux en
   * déplacement, enfin le métier le plus fourni — jamais les bâtisseurs, pour
   * ne pas abandonner un chantier en cours (la ligne « Chantiers » a son −).
   */
  availableWorkers(exclude) {
    let pool = this.villagersWithTask('idle');
    if (pool.length === 0) pool = this.villagersWithTask('move');
    if (pool.length === 0) {
      const stats = this.workerStats();
      const from = ['food', 'wood', 'gold']
        .filter((t) => t !== exclude && stats[t] > 0)
        .sort((a, b) => stats[b] - stats[a])[0];
      if (from) pool = this.villagersWithTask(from);
    }
    if (pool.length === 0) { this.ui.toast(txt`Aucun ${this.ouvrier()} disponible`); this.audio.play('error'); return null; }
    return pool;
  }

  /** Y a-t-il quelqu'un à détourner ? (pour griser un bouton, sans message) */
  hasSpareWorker() {
    const s = this.workerStats();
    return (s.idle + s.move + s.food + s.wood + s.gold) > 0;
  }

  constructionSites() { return this.world.constructionSites(this.world.humanIndex); }

  /**
   * Envoie un villageois de plus sur une ressource — ou sur un chantier, qui
   * est un poste comme un autre : même bouton, même geste.
   */
  assignWorker(type) {
    const pool = this.availableWorkers(type);
    if (!pool) return false;
    if (type === 'build') return this.assignWorkerToSite(pool);

    // On prend celui qui a le moins de chemin à faire.
    let best = null, bestD = Infinity;
    for (const v of pool) {
      const res = this.world.findNearestResource(v.x, v.y, type, 40 * TILE, this.world.humanIndex);
      if (!res) continue;
      const rx = res.kind === 'building' ? res.x : res.tx * TILE + TILE / 2;
      const ry = res.kind === 'building' ? res.y : res.ty * TILE + TILE / 2;
      const d = dist2(v.x, v.y, rx, ry);
      if (d < bestD) { bestD = d; best = v; }
    }
    let parti = !!best;
    const rien = () => {
      parti = false;
      const labels = { food: txt('nourriture'), wood: txt('bois'), gold: txt('or') };
      this.ui.toast(type === POUSSIERE ? txt('Aucun puits d’étoiles à portée : explorez') : txt`Plus de ${labels[type]} à portée — construisez une ferme ou explorez`, 'warn');
      this.audio.play('error');
    };
    if (!best) rien(); else this.donner({ type: 'affecter', unite: best.id, ressource: type }, (fait) => { if (!fait) rien(); });
    if (!parti) return false;
    this.audio.play('order');
    this.vibrate(8);
    return true;
  }

  /**
   * Renfort sur un chantier : exactement le même geste que « +1 sur le bois ».
   * `site` fixe la destination (bouton du panneau) ; sinon on laisse le monde
   * choisir le chantier qui manque le plus de bras.
   */
  assignWorkerToSite(pool, site = null, suite = null) {
    const sites = site ? [site] : this.constructionSites();
    if (sites.length === 0) {
      this.ui.toast(txt('Aucun chantier en cours — posez un bâtiment d’abord'), 'warn');
      this.audio.play('error');
      return false;
    }
    // Celui qui a le moins de chemin à faire jusqu'à un chantier.
    let best = null, bestD = Infinity;
    for (const v of pool) {
      for (const s of sites) {
        const d = dist2(v.x, v.y, s.x, s.y);
        if (d < bestD) { bestD = d; best = v; }
      }
    }
    let parti = !!best;
    const rien = () => {
      parti = false;
      this.ui.toast(txt`Aucun ${this.ouvrier()} ne peut rejoindre le chantier`, 'warn');
      this.audio.play('error');
    };
    if (!best) rien(); else this.donner({ type: 'renfort', unite: best.id, chantiers: ids(sites) }, (fait) => { if (fait) suite?.(); else rien(); });
    if (!parti) return false;
    this.audio.play('order');
    this.vibrate(8);
    return true;
  }

  /** Bouton « +1 ouvrier » d'un chantier sélectionné. */
  reinforceSite(site) {
    const pool = this.availableWorkers('build');
    if (!pool) return false;
    return this.assignWorkerToSite(pool, site, () => {
      const n = this.world.buildersOn(site);
      this.ui.toast(txt`Ouvrier envoyé — ${n} ${accord(n, 'ouvrier', 'ouvriers')} sur ce chantier`, 'good');
    });
  }

  /** Retire un villageois d'un poste : il redevient disponible. */
  unassignWorker(type) {
    const group = this.villagersWithTask(type);
    if (group.length === 0) return false;
    // On libère en priorité quelqu'un qui n'a rien dans les bras.
    const target = group.find((v) => v.carry.amount < 1) || group[0];
    this.donner({ type: 'arreter', unites: [target.id] });
    // (Des parts tenues le renverraient aussitôt au travail : la main du joueur passe avant.)
    if (this.world.players[this.world.humanIndex].parts) this.repartirOuvriers(null);
    this.audio.play('click');
    return true;
  }

  autoWorkers() { return this.world.players[this.world.humanIndex].autoWorkers; }

  /** La civilisation du joueur : celle des menus et des messages qui lui parlent. */
  get civ() { return this.world.players[this.world.humanIndex].civ; }

  /** « villageois » ou « fellah(s) », pour les messages. */
  ouvrier(n = 1) { return nomDe('villager', this.civ, n).toLowerCase(); }

  setAutoWorkers(on) {
    this.donner({ type: 'ouvriersAuto', oui: !!on });
    saveAutoWorkers(!!on);
    this.ui.toast(on
      ? txt('Réaffectation automatique activée')
      : txt`Réaffectation manuelle : vos ${this.ouvrier(2)} attendront vos ordres`);
  }

  // --- Confort --------------------------------------------------------------

  idleVillagers() {
    return this.world.units.filter(
      (u) => !u.dead && u.playerIndex === this.world.humanIndex && (u.isVillager || u.def.peche) && u.state === 'idle'
        && !u.garrisonedIn);   // à l'abri, il n'attend pas d'ordres
  }

  focusIdleVillager() {
    const idle = this.idleVillagers();
    if (idle.length === 0) { this.ui.toast(txt`Aucun ${this.ouvrier()} inactif`); return; }
    this.idleIndex = ((this.idleIndex || 0) + 1) % idle.length;
    const villager = idle[this.idleIndex];
    this.setSelection([villager]);
    this.camera.centerOn(villager.x, villager.y);
    this.audio.play('select');
  }

  focusTownCenter() {
    const tc = this.world.buildings.find(
      (b) => !b.dead && b.playerIndex === this.world.humanIndex && b.type === 'towncenter');
    if (tc) { this.camera.centerOn(tc.x, tc.y); this.setSelection([tc]); }
  }

  /** L'alerte d'attaque touchée : la vue va au dernier endroit où l'on a été frappé. */
  voirAttaque() {
    const lieu = this.lastAttackPoint;
    if (lieu) this.camera.centerOn(lieu.x, lieu.y);
  }

  minimapJump(nx, ny) {
    const map = this.world.map;
    this.camera.centerOn(clamp(nx, 0, 1) * map.pixelWidth, clamp(ny, 0, 1) * map.pixelHeight);
  }

  deleteSelected() {
    const mine = this.selection.filter((e) => e.playerIndex === this.world.humanIndex);
    // Un bâtiment passe par son bouton, garde-fous compris (« Détruire » en
    // deux appuis) : la touche rasait d'un coup jusqu'au dernier Centre-Ville.
    const batiment = mine.find((e) => e.kind === 'building');
    if (batiment) {
      if (batiment.complete) this.demolish(batiment); else this.cancelConstruction(batiment);
      return;
    }
    if (mine.length) this.donner({ type: 'renvoyer', unites: ids(mine) });
    this.setSelection([]);
  }

  onEscape() {
    if (!document.getElementById('worker-menu').classList.contains('hidden')) {
      this.ui.closeWorkerMenu();
      return;
    }
    if (this.buildMode) { this.cancelBuild(); return; }
    if (this.pouvoirArme) { this.desarmer(); return; }
    if (this.attackMoveArmed || this.rallyArmed || this.garrisonArmed || this.consigneArmee) {
      this.attackMoveArmed = false; this.rallyArmed = false; this.garrisonArmed = false; this.consigneArmee = false;
      this.ui.setBuildHint('');
      this.ui.refreshSelection(true);
      return;
    }
    if (this.selection.length) { this.setSelection([]); return; }
    this.togglePause();
  }

  /** Où en est le regard : ce que la partie rouverte après une coupure de l'image doit retrouver. */
  repere() {
    const { x, y, zoom, tour } = this.camera;
    // (La vue à 360° se ferme d'elle-même quand la mémoire graphique manque : juste avant, on y était.)
    return { x, y, zoom, tour: !!tour || performance.now() - (this.tourPerdu ?? -Infinity) < 15000 };
  }

  /** Rouverte après une coupure de l'image : en pause, là où le joueur regardait, et on lui dit pourquoi. */
  reprendreApresCoupure({ x, y, zoom, tour, coupee }) {
    if ([x, y, zoom].every(Number.isFinite)) {
      if (!tour) this.camera.zoom = clamp(zoom, this.camera.minZoom, this.camera.maxZoom);
      this.camera.centerOn(x, y);
    }
    this.motDePause = coupee ? txt('Le téléphone avait coupé le jeu : la partie reprend à sa dernière sauvegarde') : txt('Le téléphone avait effacé l’image du jeu : votre partie est intacte');   // (dit dans le menu de pause, qui couvre tout)
    if (!this.paused) this.togglePause();
    if (tour) this.basculerVue(true);
  }

  togglePause() {
    if (this.world.gameOver || (this.recit && this.recit.enCours)) return;
    this.paused = !this.paused;
    if (this.paused) this.ui.showPause(this.motDePause); else { this.motDePause = null; this.ui.hideModal(); }
  }

  /** Par équipes : l'allié du joueur que tient l'ordinateur — celui à qui l'on peut donner une consigne —, ou null. */
  allieOrdinateur() {
    const w = this.world;
    if (!w.parEquipes) return null;
    return w.coequipiersDe(w.humanIndex).find((p) => !p.defeated && w.ais.some((ia) => ia.index === p.index)) || null;
  }

  /** Donne une consigne à l'allié : 'attaquer' (le prochain toucher sur la carte dit où), 'defendre', 'libre'. */
  consigner(type) {
    const allie = this.allieOrdinateur();
    if (!allie) { this.ui.toast(txt('Votre allié est hors de combat')); return; }
    if (type === 'attaquer') {
      this.consigneArmee = true;
      this.ui.setBuildHint(txt('Touchez l’endroit que votre allié doit attaquer'));
      return;
    }
    this.donner({ type: 'consigne', allie: allie.index, consigne: type }, (fait) => {
      if (!fait) { this.audio.play('error'); return; }
      this.audio.play('order');
      if (type === 'defendre') this.annoncerConsigne(allie, type);
      else this.ui.toast(txt('Votre allié reprend sa conduite'), 'good');
    });
  }

  /**
   * Dit ce que l'allié fait vraiment de la consigne : combien de soldats
   * partent — ou pourquoi aucun ne part tout de suite (il n'en a pas au camp,
   * ou il repousse lui-même une attaque). La consigne reste alors en attente.
   */
  annoncerConsigne(allie, type) {
    this.ui.toast(texteDeConsigne(this.world.ais.find((ia) => ia.index === allie.index), type), 'good');
  }

  toggleSound() {
    const on = !this.audio.enabled;
    this.audio.setEnabled(on);
    document.getElementById('btn-sound').innerHTML = iconeSVG(on ? 'son' : 'sonCoupe', 19);
    if (on) { this.audio.resume(); this.audio.play('click'); }
  }

  /** Écrit l'instantané de la partie en cours. */
  saveNow() {
    // La partie guidée ne s'enregistre pas : celle qui dort à l'accueil reste intacte.
    if (this.tutoriel || this.enLigne) return false;   // (en ligne non plus)
    if (this.world.gameOver) { clearSave(); return false; }
    const ok = saveGame(this.world, { speed: this.speedId, ...(this.classee ? { classee: true, partieId: this.partieId } : {}) });
    // Navigation privée, quota plein : mieux vaut le dire une fois que laisser
    // croire que la partie sera retrouvée.
    if (!ok && !this.saveWarned) {
      this.saveWarned = true;
      this.ui.toast(txt('Sauvegarde impossible sur cet appareil : la partie ne pourra pas être reprise'), 'warn');
    }
    return ok;
  }

  /** Vitesse de jeu : un multiplicateur sur la boucle, la simulation ne change pas. */
  setSpeed(id) {
    if (this.enLigne) return;
    const def = speedDef(id);
    this.speedId = def.id;
    this.speed = def.mult;
    this.renderer.vitesseJeu = this.speed;
    this.accumulator = 0;
    storeSpeed(def.id);
    this.ui.toast(txt`Vitesse : ${def.name} (${def.short})`);
    this.ui.refreshSelection(true);
  }

  vibrate(pattern) {
    if (navigator.vibrate && this.options.haptics !== false) navigator.vibrate(pattern);
  }

  resign() {
    this.paused = false;
    this.ui.hideModal();
    if (this.salle) { this.salle.abandonner(this); return; }
    this.donner({ type: 'quitter' });
    if (!this.tutoriel && !this.enLigne) clearSave();
  }

  restart() {
    this.destroy();
    if (this.salle) { currentGame = null; this.salle.revanche(); return; }
    // (Rejouer la partie guidée : la même, depuis le début.)
    if (this.tutoriel) { startGame(partieDuGuide()); return; }
    clearSave();
    // (Rejouer un scénario : le même, sur la même carte.)
    if (this.scenario) { startGame(partieDeScenario(this.scenario.ref)); return; }
    // Après une reprise, `options` ne porte que la sauvegarde : on relit le
    // format, la carte et les civilisations sur la partie qui s'achève.
    const w = this.world;
    const suivante = avecProgression({
      ...this.options, restore: null,
      mode: w.modeId, difficulty: w.difficultyId, mapSize: w.mapSizeId, relief: w.reliefId, climat: w.climatId,
      civs: w.players.map((p) => p.civ), speed: this.speedId,
      seed: Math.floor(Math.random() * 1e9),
      carte: w.carte, bacASable: w.bacASable,
    }, this.classee);
    // (Rejouer une partie d'essai : la même troupe attend de nouveau.)
    startGame(this.essai ? pourEssai(suivante, this.essai) : { ...suivante, essai: null, ...(w.bacASable ? { troupesInterdites: null } : {}) });
  }

  quitToMenu() {
    const gagnee = this.victoireClassee;
    this.destroy();
    if (this.salle) this.salle.sortir();
    showStartScreen();
    if (gagnee) demanderLaNote();
  }

  /** Le temps de la partie, rien ne se télécharge d'avance (sw.js, enPartie) : le réseau est à elle. */
  tenirLeReseau() {
    if (!navigator.locks) return;
    navigator.locks.request('aem-partie', { mode: 'shared' }, () => new Promise((ok) => { if (this.running) this.rendreLeReseau = ok; else ok(); })).catch(() => { /* sans gravité */ });
  }

  destroy() {
    this.saveNow();
    this.fermerMarque('accueil');
    document.removeEventListener('visibilitychange', this.onHide);
    window.removeEventListener('pagehide', this.onLeave);
    this.ecouteurs.abort();
    this.running = false;
    this.rendreLeReseau?.();
    if (this.recit) this.recit.fermer();
    this.camera.tour = null;
    this.jeterVue360();
    this.renderer.viderTroncons();   // le sol de cette partie ne servira plus : sa mémoire tout de suite
    try { rendreVariantes(); } catch { /* idem */ }   // ni les copies de l'autre camp (refaites au premier dessin)
    this.ui.hideModal();
    this.ui.closeBuildMenu();
    this.ui.closeWorkerMenu();
    this.ui.setBuildHint('');   // une consigne en cours (ordre armé, pose) ne suit pas dans la partie suivante
    if (this.ecranDuGuide) { this.ecranDuGuide.retirer(); this.ecranDuGuide = null; this.guide = null; }
    document.getElementById('hud').classList.add('hidden');
  }
}

// ---------------------------------------------------------------------------
// Écrans
// ---------------------------------------------------------------------------

let currentGame = null;
let versionNeuve = false;        // une nouvelle version s'est installée pendant que l'ancienne était ouverte (en bas de ce fichier)
let accueilVu = false;
let suiteHorsLigne = () => {};   // ce qui se garde pour jouer sans réseau, à reprendre une fois la partie finie (en bas de ce fichier)
const stored = loadSetup();
// Le format : celui que le joueur a choisi, sinon celui que l'accueil conseille — court pour ses premières
// parties (js/progression.js, formatConseille). Un réglage enregistré avant cette question vaut choix, sauf
// pour qui débute : lui passe au format court.
const formatChoisi = !!GAME_MODES[stored.mode]
  && (typeof stored.formatChoisi === 'boolean' ? stored.formatChoisi : !debutant(lireProgression()));
const formatDeDepart = formatChoisi ? stored.mode : formatConseille(lireProgression());
const settings = {
  mode: formatDeDepart,
  formatChoisi,
  // (Qui débute commence en Facile ; l'adversaire s'adapte ensuite, js/adversaire.js.)
  difficulty: DIFFICULTIES[stored.difficulty] ? stored.difficulty : debutant(lireProgression()) ? 'easy' : 'normal',
  relief: Object.hasOwn(RELIEFS, stored.relief || '') ? stored.relief : DEFAULT_RELIEF,
  climat: climatConnu(stored.climat),
  mapSize: formatChoisi && MAP_SIZES[stored.mapSize] ? stored.mapSize : tailleDeCarte(formatDeDepart, climatConnu(stored.climat)),
  speed: loadSpeed(),
  civ: civDe(stored.civ),
  civAdverse: civDe(stored.civAdverse),
  // « classe » : la partie compte pour l'Elo, la ligue et les coffres, et
  // l'adversaire a la force de la ligue ; « libre » : le joueur le règle.
  type: stored.type === 'libre' ? 'libre' : 'classe',
};

/**
 * Ce que la progression du joueur ajoute aux réglages d'une partie neuve :
 * les niveaux de ses troupes, celles qu'il n'a pas débloquées et, en partie
 * classée, la force de l'adversaire (js/progression.js, reglagesDePartie).
 */
function avecProgression(options, classee) {
  // Par équipes : jamais classée (tant que l'allié est l'ordinateur, le
  // résultat ne dit rien du joueur). Ce que la progression donne « au joueur »
  // vaut pour son équipe, ce qu'elle donne « à l'adversaire » pour celle d'en
  // face ; de même les peuples choisis à l'accueil.
  const equipes = (GAME_MODES[options.mode] || {}).equipes;
  if (equipes) {
    const r = reglagesDePartie(lireProgression(), 'libre', options.difficulty);
    const parPlace = (paire) => (Array.isArray(paire) ? equipes.map((e) => paire[e === equipes[0] ? 0 : 1]) : paire);
    return {
      ...options, ...r, classee: false, partieId: null,
      civs: parPlace(options.civs), niveaux: parPlace(r.niveaux),
      troupesInterdites: parPlace(r.troupesInterdites), troupesEnPlus: parPlace(r.troupesEnPlus),
    };
  }
  return {
    ...options, ...reglagesDePartie(lireProgression(), classee ? 'classe' : 'libre', options.difficulty), classee: !!classee,
    partieId: classee ? `${Date.now().toString(36)}-${Math.floor(Math.random() * 1e9).toString(36)}` : null,
    // (En face, en partie classée : le rival de la ligue — un ordinateur, avec un nom et un caractère. js/rivaux.js)
    ...(classee ? { rival: rivalDeLaLigue(lireProgression().ligue).id } : {}),
  };
}

/** « Barbe-Salée, le Pillard » : un rival tel qu'on le nomme dans une phrase. */
function nomDuRival(id) {
  const r = ficheDuRival(id);
  return r ? `${r.nom}, ${r.caractere}` : '';
}

/** Les réglages de la partie guidée (js/guide.js), avec les peuples choisis à l'accueil. */
function partieDuGuide() {
  // (Le guide a son adversaire à lui, toujours le même : il ne s'adapte pas.)
  return { ...avecProgression(partieGuidee([settings.civ, settings.civAdverse]), false), adouci: 0 };
}

/** Lance la partie guidée. Une partie qui dort n'est pas effacée : le guide ne s'enregistre pas. */
function lancerLeGuide() {
  if (currentGame && currentGame.running) currentGame.destroy();
  startGame(partieDuGuide());
}

/**
 * Le joueur quitte la partie guidée — finie ou passée : l'accueil ne la
 * proposera plus d'office. Puis l'accueil, ou une première vraie partie (sauf
 * si une partie dort : on ne l'écrase pas sans qu'il l'ait demandé).
 */
function quitterLeGuide(jeu, vers) {
  noterGuideVu();
  jeu.destroy();
  if (vers !== 'partie' || loadSave()) { showStartScreen(); return; }
  startGame(avecProgression({
    mode: settings.mode, difficulty: settings.difficulty, mapSize: settings.mapSize, relief: settings.relief, climat: settings.climat,
    civs: [settings.civ, settings.civAdverse],
    speed: settings.speed, seed: Math.floor(Math.random() * 1e9),
  }, partieClassee()));
}

/** À l'accueil : l'invitation à la partie guidée, tant qu'elle n'a été ni jouée ni écartée. */
function refreshInvitation() {
  document.getElementById('invite-guide').classList.toggle('hidden', guideVu());
  refreshAujourdhui();
}

/** La partie que l'accueil s'apprête à lancer est-elle classée ? (Jamais par équipes.) */
function partieClassee() {
  return settings.type === 'classe' && !GAME_MODES[settings.mode].equipes;
}

/**
 * La même partie libre, où `type` — une troupe pas encore débloquée — peut être
 * formée par le joueur, et où trois exemplaires l'attendent (World, `essai`).
 */
function pourEssai(options, type) {
  const [siennes = [], autres = []] = options.troupesInterdites || [];
  return { ...options, essai: type, troupesInterdites: [siennes.filter((t) => t !== type), autres] };
}

/**
 * Le bouton « Essayer » d'une fiche de troupe : lance une partie libre d'essai
 * avec les réglages de l'accueil. Une partie qui dort serait effacée : la
 * première fois on répond « confirmer », et la fiche demande un second toucher.
 */
function essayerTroupe(type, sur) {
  if (!UNIT_TYPES[type]) return 'refus';
  if (currentGame && !currentGame.world.gameOver) return 'refus';   // une partie se joue : pas d'essai par-dessus
  if (loadSave() && !sur) return 'confirmer';
  if (currentGame) currentGame.destroy();
  abandonnerPartieClasseeEnCours();
  clearSave();
  startGame(pourEssai(avecProgression({
    mode: settings.mode, difficulty: settings.difficulty, mapSize: settings.mapSize, relief: settings.relief, climat: settings.climat,
    civs: [settings.civ, settings.civAdverse],
    speed: settings.speed, seed: Math.floor(Math.random() * 1e9),
  }, false), type));
  return 'lancee';
}

/**
 * Une partie sur une carte du joueur (js/cartes-ecrans.js) : libre, toujours — on n'y gagne ni points ni coffres, la carte
 * est la sienne. `solo` : le bac à sable, où toutes les troupes se forment, débloquées ou non. Une partie qui dort serait
 * effacée : « confirmer » la première fois, comme pour un essai.
 */
function lancerSurCarte(carte, { solo, mode, difficulte }, sur) {
  if (!carteLue(carte)) return 'refus';
  if (currentGame && currentGame.running && !currentGame.world.gameOver) return 'refus';
  if (loadSave() && !sur) return 'confirmer';
  if (currentGame) currentGame.destroy();
  fermerLAtelier();
  abandonnerPartieClasseeEnCours();
  clearSave();
  const options = avecProgression({
    mode: solo ? 'classique' : mode, difficulty: difficulte, mapSize: carte.taille, climat: carte.climat, carte, bacASable: solo,
    civs: [settings.civ, settings.civAdverse], speed: settings.speed, seed: Math.floor(Math.random() * 1e9),
  }, false);
  startGame(solo ? { ...options, troupesInterdites: null } : options);
  return 'lancee';
}

// --- L'atelier de cartes (js/atelier.js) ---------------------------------------

let atelier = null;

function fermerLAtelier() { if (atelier) { atelier.fermer(); atelier = null; } }

/** Ouvre une carte dans l'atelier, quand les images de son climat sont là. */
function dessinerUneCarte(carte) {
  fermerLAtelier();
  const civs = [settings.civ, settings.civAdverse];
  quandLesImagesSontLa(civs, carte.climat, () => {
    document.getElementById('start-screen').classList.add('hidden');
    try {
      atelier = new Atelier({
        carte, civs, audio, finesse: loadFinesse() === 'legere' ? 2 : 3,
        quandOnSort: () => { atelier = null; showStartScreen(); ecranCartes(); },
        quandOnJoue: (carte) => ecranJouer(carte.id),
      });
      window.__atelier = atelier;   // (pour déboguer, comme __jeu)
    } catch (erreur) { console.error('Atelier :', erreur); fermerLAtelier(); document.getElementById('atelier')?.remove(); showStartScreen(); }
  });
}

/** Pour les essais (test/histoire.test.mjs) : une mission d'histoire, ouverte sur la petite scène de ce moment-là. */
window.__essaiScenario = (ref, moment = 'debut') => {
  if (currentGame) currentGame.destroy();
  startGame(partieDeScenario(ref));
  const suite = () => {
    if (!currentGame) { setTimeout(suite, 50); return; }
    if (moment !== 'debut') { currentGame.recit.fermer(); currentGame.recit.jouer(moment); }
  };
  suite();
};

/** Le jeu vient de compléter la carte ouverte (« Ajouter de quoi commencer ») : l'atelier la rouvre telle qu'elle est devenue. */
function carteCompletee(carte) { if (atelier) atelier.rouvrir(carte); }

/**
 * Les réglages d'une partie de scénario (js/scenarios.js) : ceux du scénario, les peuples de l'accueil, et ce
 * que la progression donne. Contre l'ordinateur (un défi fait d'une règle), il a la force de la ligue, comme
 * en partie classée — sans rien de classé. Contre des vagues, elles sont écrites : seules les troupes du joueur
 * jouent à leur niveau.
 */
function partieDeScenario(ref) {
  const options = optionsDeScenario(ref, [settings.civ, settings.civAdverse]);
  const def = scenarioDe(ref);
  if (!options || !def) return null;
  const r = reglagesDePartie(lireProgression(), def.adversaire === 'aucun' ? 'libre' : 'classe');
  // (Des vagues écrites d'avance ne s'adaptent pas : leurs étoiles et leurs records ne vaudraient plus rien.)
  return { difficulty: 'normal', ...options, ...r, ...(def.adversaire === 'aucun' ? { adouci: 0 } : {}), classee: false, partieId: null, speed: settings.speed };
}

/**
 * Le bouton « Jouer » d'un défi (js/defis-ecrans.js). Une partie qui dort serait effacée : la première fois on
 * répond « confirmer », et l'écran demande un second toucher — comme pour une partie d'essai.
 */
function lancerScenario(ref, sur) {
  const options = partieDeScenario(ref);
  if (!options) return 'refus';
  // (Une mission de la campagne ne se joue qu'une fois la précédente gagnée.)
  if (!scenarioOuvert(lireProgression(), ref.id)) return 'refus';
  if (currentGame && !currentGame.world.gameOver) return 'refus';   // une partie se joue : pas de défi par-dessus
  if (loadSave() && !sur) return 'confirmer';
  if (currentGame) currentGame.destroy();
  abandonnerPartieClasseeEnCours();
  clearSave();
  startGame(options);
  return 'lancee';
}

/**
 * Une partie classée laissée en plan — une autre est lancée, ou la sauvegarde
 * est jetée — compte comme un abandon : sans cela il suffirait de quitter une
 * partie mal engagée pour ne jamais perdre de points.
 */
function abandonnerPartieClasseeEnCours() {
  const save = loadSave();
  if (!save || !save.classee) return;
  const r = appliquerResultat(lireProgression(), {
    issue: 'abandon', duree: save.time || 0, contreOrdinateur: 'echelle', jour: jourLocal(), instant: Date.now() / 1000,
    id: save.partieId || undefined, format: save.mode,
  });
  ecrireProgression(r.profil);
}

/** Le bandeau de ligue de l'accueil : la ligue, le score, les coffres à ouvrir, les troupes à améliorer. */
function refreshLigue() {
  const box = document.getElementById('ligue-box');
  if (box) box.innerHTML = htmlBandeau(lireProgression());
  refreshAujourdhui();
}

/**
 * La carte « Aujourd'hui » : les objectifs du jour et de la semaine. Une seule carte à la fois sur l'accueil :
 * tant que l'invitation à la partie guidée est là, celle-ci attend.
 */
function refreshAujourdhui() {
  const box = document.getElementById('aujourdhui-box');
  if (!box) return;
  // (Dans l'application, après une première victoire : la question des rappels prend la place de la carte, une fois.)
  if (guideVu() && rappels && fautIlDemander(lireRappels(), lireProgression())) box.innerHTML = htmlQuestionDesRappels();
  else box.innerHTML = guideVu() ? htmlAujourdhui(lireProgression(), jourLocal()) : '';
}

// --- Les rappels du téléphone (js/rappels.js) : dans l'application seulement --------------------------------

/** L'extension de rappels de l'application ; null dans un navigateur — alors rien ne se demande ni ne se montre. */
const rappels = hoteDesRappels();

/** La question du jeu, posée une fois avant celle du système. */
function htmlQuestionDesRappels() {
  return `
    <div class="prog-aujourdhui rappels-question">
      <p class="prog-auj-tete"><b>${txt('Veux-tu qu’on te prévienne ?')}</b></p>
      <p>${txt('Quand ta partie t’attend, ou que la saison touche à sa fin. Un rappel par jour au plus, jamais la nuit, jamais pour vendre.')}</p>
      <div class="rappels-boutons">
        <button class="btn primary" data-rappels="oui">${txt('Oui, préviens-moi')}</button>
        <button class="btn" data-rappels="non">${txt('Non merci')}</button>
      </div>
    </div>`;
}

/** Ce que le joueur laisse en quittant le jeu : de quoi choisir ses rappels (js/rappels.js, rappelsAProgrammer). */
function etatPourLesRappels() {
  const profil = lireProgression(), save = loadSave(), palier = prochainPalierDeSaison(profil);
  return {
    maintenant: Date.now(), reglages: lireRappels(),
    partie: save ? { minutes: Math.floor((save.time || 0) / 60) } : null,
    saison: palier ? { joursRestants: joursRestants(jourLocal()), manque: palier.manque, palier: palier.palier } : null,
  };
}

/** Les trois interrupteurs des rappels, sous leur bouton de l'accueil. */
function refreshReglagesDesRappels() {
  const bouton = document.getElementById('btn-rappels'), boite = document.getElementById('rappels-reglages');
  if (!bouton || !boite) return;
  bouton.classList.toggle('hidden', !rappels);
  if (!rappels) { boite.classList.add('hidden'); return; }
  const r = lireRappels();
  const noms = { partie: txt('La partie qui t’attend'), saison: txt('La saison qui se termine'), retour: txt('Le retour après une absence') };
  boite.innerHTML = `
    <p>${txt('Un rappel par jour au plus, jamais entre 21 h et 9 h, jamais pour vendre. Rien ne sort de ton téléphone.')}</p>
    ${SORTES_DE_RAPPELS.map((sorte) => `<label class="rappels-choix"><input type="checkbox" data-rappel="${sorte}" ${r.demande && r.actifs[sorte] ? 'checked' : ''}> ${noms[sorte]}</label>`).join('')}`;
}

function installerLesRappels() {
  const carte = document.getElementById('aujourdhui-box'), bouton = document.getElementById('btn-rappels'), boite = document.getElementById('rappels-reglages');
  refreshReglagesDesRappels();
  if (!rappels) return;
  if (carte) carte.addEventListener('click', async (ev) => {
    const cible = ev.target.closest ? ev.target.closest('[data-rappels]') : null;
    if (!cible) return;
    audio.resume(); audio.play('click');
    const oui = cible.dataset.rappels === 'oui';
    // (La réponse est gardée avant la fenêtre du système : la question du jeu ne revient jamais.)
    ecrireRappels({ demande: true, actifs: { partie: oui, saison: oui, retour: oui } });
    refreshAujourdhui();
    if (oui && !(await rappels.demander())) ecrireRappels({ demande: true, actifs: { partie: false, saison: false, retour: false } });
    refreshReglagesDesRappels();
  });
  if (bouton && boite) {
    bouton.addEventListener('click', () => {
      audio.resume(); audio.play('click');
      const ouvert = boite.classList.toggle('hidden') === false;
      bouton.setAttribute('aria-expanded', String(ouvert));
    });
    boite.addEventListener('change', async (ev) => {
      const sorte = ev.target && ev.target.dataset ? ev.target.dataset.rappel : null;
      if (!SORTES_DE_RAPPELS.includes(sorte)) return;
      const r = lireRappels();
      // (Cocher une sorte, c'est aussi répondre à la question : le système demande alors sa permission, s'il ne l'a pas.)
      const actifs = r.demande ? { ...r.actifs } : { partie: false, saison: false, retour: false };
      actifs[sorte] = ev.target.checked;
      ecrireRappels({ demande: true, actifs });
      if (ev.target.checked && (await rappels.permission()) !== 'accordee' && !(await rappels.demander())) {
        ecrireRappels({ demande: true, actifs: { ...actifs, [sorte]: false } });
      }
      refreshReglagesDesRappels();
      refreshAujourdhui();
    });
  }
  // Quand le joueur quitte le jeu, ses rappels se programment ; quand il revient, ils s'effacent.
  document.addEventListener('visibilitychange', () => {
    if (document.visibilityState === 'hidden') quitterLeJeu(rappels, etatPourLesRappels()); else revenirAuJeu(rappels);
  });
  // (Sur iPhone, WebKit ne dit parfois « caché » qu'au retour : c'est la « pause » de Capacitor qui compte. Deux
  // fois de suite ne double rien : chaque rappel a son numéro, et le nouveau remplace l'ancien.)
  document.addEventListener('pause', () => quitterLeJeu(rappels, etatPourLesRappels()));
  document.addEventListener('resume', () => revenirAuJeu(rappels));
}

/** La note de l'App Store, au retour d'une victoire (js/avis.js) : l'accueil s'installe d'abord. */
function demanderLaNote() {
  const hote = hoteDesAvis();
  if (hote) setTimeout(() => { if (!currentGame) demanderUnAvis(hote, lireProgression().victoires); }, 1200);
}

/** En partie classée, la difficulté ne se choisit pas : l'adversaire suit la ligue. */
function refreshType() {
  const classee = partieClassee();
  refreshJouer();   // (la promesse du bouton ne vaut qu'en partie classée)
  // (Par équipes : la partie n'est jamais classée, et l'accueil le dit.)
  const equipes = document.getElementById('equipes-note');
  if (equipes) equipes.classList.toggle('hidden', !GAME_MODES[settings.mode].equipes);
  const note = document.getElementById('difficulte-classee');
  if (note) note.classList.toggle('hidden', !classee);
  const boite = document.getElementById('difficulty-options');
  if (boite) boite.classList.toggle('inactives', classee);
}

/**
 * La dernière partie a-t-elle été coupée ? (Le témoin de coupure, js/save.js.)
 * L'accueil le dit en une ligne discrète sous la carte de reprise, jusqu'à la
 * prochaine partie lancée — même si la page est relancée entre-temps, d'où
 * l'incident « non lu » ; le menu de pause garde la trace des suivantes.
 */
const coupureAuDepart = releverTemoin();   // (ce qui est arrivé à la page d'avant celle-ci)
let incidentAccueil = coupureAuDepart || incidentNonLu();

function afficherIncident() {
  const box = document.getElementById('resume-box');
  let ligne = document.getElementById('ligne-temoin');
  if (!incidentAccueil || !box) { if (ligne) ligne.remove(); return; }
  if (!ligne) {
    ligne = document.createElement('p');
    ligne.id = 'ligne-temoin';
    ligne.className = 'resume-info';
    box.insertAdjacentElement('afterend', ligne);
  }
  ligne.textContent = phraseIncident(incidentAccueil, EN_MAGASIN);
}

/**
 * L'habillage prend les couleurs d'un peuple : celui qu'on choisit à l'accueil,
 * puis celui qu'on joue (une partie reprise garde le sien). Tout le reste se
 * passe dans la feuille de style, sous body[data-civ] — qui attend ce premier
 * appel pour montrer la carte d'accueil.
 */
function habiller(civ) {
  document.body.dataset.civ = civDe(civ);
  // (Un peuple en préparation n'a pas ses couleurs : il porte celles des Atlantes, comme leurs images.)
  if (CIVILISATIONS[civDe(civ)].enPreparation) document.body.dataset.civ = 'atlante';
  // La barre du navigateur suit, là où il en dessine une.
  const meta = document.querySelector('meta[name="theme-color"]');
  const fond = getComputedStyle(document.body).getPropertyValue('--bg').trim();
  if (meta && fond) meta.content = fond;
}

/** Le héros d'un peuple, pour sa tuile de l'accueil : celui du milieu de son affiche (atelier-blender/scripts/affiche.py). */
const visageDe = (civ) => `assets/affiches/${civ}-visage.webp`;

/**
 * Sous les peuples : ce qui fait jouer autrement celui qu'on a choisi — sa devise, puis ses traits
 * (js/config.js, CIVILISATIONS). Le choix d'un peuple n'est plus seulement une affaire d'images.
 */
function refreshTraits() {
  const box = document.getElementById('civ-traits');
  if (!box) return;
  const peuple = CIVILISATIONS[settings.civ];
  box.innerHTML = `<summary><b>${peuple.devise}</b> <span>${txt('Ses atouts')}</span></summary><ul>${peuple.traits.map((trait) => `<li>${trait}</li>`).join('')}</ul>`;
}

/** Les réglages repliés, résumés sur leur ligne. */
function refreshReglages() {
  const node = document.getElementById('reglages-resume');
  if (!node) return;
  const resume = resumeReglages(settings);
  // En partie classée, la difficulté choisie ne joue pas : elle sort du résumé.
  node.textContent = partieClassee()
    ? txt`Classée · ${resume.replace(` · ${DIFFICULTIES[settings.difficulty].name}`, '')}`
    : txt`Libre · ${resume}`;
}

/**
 * Tant que le joueur n'a pas choisi son format, l'accueil suit celui qu'on lui conseille : court pour ses
 * premières parties classées, puis celui de tous les jours. Le format conseillé porte sa mention.
 */
function suivreLeFormatConseille() {
  const conseille = formatConseille(lireProgression());
  if (!settings.formatChoisi && settings.mode !== conseille) {
    settings.mode = conseille;
    settings.mapSize = tailleDeCarte(conseille, settings.climat);
    storeSetup(settings);
  }
  document.querySelectorAll('#mode-options [data-mode]').forEach((b) => {
    b.classList.toggle('active', b.dataset.mode === settings.mode);
    b.classList.toggle('conseille', b.dataset.mode === conseille);
  });
  document.querySelectorAll('#map-options [data-map]').forEach((b) => b.classList.toggle('active', b.dataset.map === settings.mapSize));
}

function showStartScreen() {
  currentGame = null;
  musique.mettre('menu');
  suivreLeFormatConseille();
  if (aReparer) { aReparer = false; if (reparationPermise()) { recharger(); return; } }
  if (versionNeuve && !achatEnCours()) { location.reload(); return; }
  if (accueilVu) setTimeout(() => suiteHorsLigne(), 3000);   // (pas à l'ouverture de la page)
  accueilVu = true;
  habiller(settings.civ);
  document.getElementById('start-screen').classList.remove('hidden');
  document.getElementById('hud').classList.add('hidden');
  refreshResumeCard();
  afficherIncident();
  refreshPalmares();
  refreshReglages();
  refreshTraits();
  reglerPeuple(settings.civ);
  refreshLigue();
  refreshType();
  refreshInvitation();
}

/**
 * Le palmarès du format et de la difficulté choisis, en une ligne sous le
 * bouton Jouer. Rien tant qu'il n'y a ni victoire ni score à montrer.
 */
function refreshPalmares() {
  const node = document.getElementById('palmares');
  if (!node) return;
  // (En partie classée, c'est le bandeau de ligue qui dit où l'on en est.)
  const resume = partieClassee() ? '' : resumePalmares(lignePalmares(lirePalmares(), settings.mode, settings.difficulty));
  // (En partie classée : qui attend en face — le rival de la ligue, et sa façon de jouer.)
  const rival = partieClassee() ? ficheDuRival(rivalDeLaLigue(lireProgression().ligue).id) : null;
  node.textContent = rival ? txt`En face : ${rival.nom}, ${rival.caractere} (ordinateur). ${rival.trait}`
    : resume ? txt`${GAME_MODES[settings.mode].name}, ${DIFFICULTIES[settings.difficulty].name} : ${resume}`
    : '';
  node.classList.toggle('hidden', !resume && !rival);
}

/**
 * « Jouer » quand une partie dort : la lancer efface l'autre, et le bouton est
 * resté sous le pouce. Il s'arme au premier toucher et n'efface qu'au second
 * (voir toucherNouvellePartie) ; passé le délai, il se désarme tout seul.
 */
let partieEnAttente = false;   // la carte « Reprendre » est affichée
/** En dessous de ce nombre de victoires, le bouton « Jouer » dit ce qui sépare de la ligue suivante. */
const VICTOIRES_A_PORTEE = 5;
let effacerJusqua = 0;         // « Nouvelle partie » armé jusqu'à cet instant (0 : au repos)
let minuterieEffacer = 0;

/** Le bouton dit ce qu'il fait : « Jouer », « Nouvelle partie » quand une partie dort — sans l'or, laissé à « Reprendre » —, et sa question quand il est armé. */
function refreshJouer() {
  const play = document.getElementById('btn-play');
  if (!play) return;
  const arme = partieEnAttente && performance.now() < effacerJusqua;
  play.textContent = arme ? txt('Effacer la partie en cours ?') : partieEnAttente ? txt('Nouvelle partie') : txt('Jouer');
  // La promesse : quand la ligue suivante est à portée, le bouton dit en combien de victoires.
  const profil = !arme && !partieEnAttente && partieClassee() ? lireProgression() : null;
  const palier = profil ? prochainPalier(profil) : null;
  if (palier && palier.victoires <= VICTOIRES_A_PORTEE) {
    const promesse = document.createElement('small');
    promesse.textContent = versLaLigueSuivante(profil);
    play.appendChild(promesse);
  }
  play.classList.toggle('primary', !partieEnAttente);
  play.classList.toggle('arme', arme);
}

/** Arme « Nouvelle partie » jusqu'à l'instant donné, ou le désarme (0). */
function armerNouvellePartie(jusqua) {
  clearTimeout(minuterieEffacer);
  effacerJusqua = jusqua;
  if (jusqua) minuterieEffacer = setTimeout(() => armerNouvellePartie(0), Math.max(0, jusqua - performance.now()));
  refreshJouer();
}

/** Carte « reprendre » : n'apparaît que s'il y a vraiment une partie en cours. */
function refreshResumeCard() {
  const box = document.getElementById('resume-box');
  if (!box) return;
  const save = loadSave();
  // La carte change : le bouton du bas redit ce qu'il fait (« Jouer », ou
  // « Nouvelle partie » quand une partie dort), et s'il était armé, il ne le reste pas.
  partieEnAttente = !!save;
  armerNouvellePartie(0);
  if (!save) {
    box.classList.add('hidden');
    box.innerHTML = '';
    return;
  }
  const mode = GAME_MODES[save.mode] || GAME_MODES[DEFAULT_MODE];
  // (Une partie de scénario qui dort porte le nom du scénario, pas celui du format qu'il emprunte.)
  const scenario = save.scenario ? scenarioDe(save.scenario) : null;
  const player = save.players[save.humanIndex || 0];
  const age = AGES[player ? player.age : 0];
  const civs = save.players.map((p) => CIVILISATIONS[civDe(p && p.civ)].name);
  const moi = save.humanIndex || 0;
  // (Par équipes, le peuple d'en face est celui de la dernière place ; à deux camps, l'autre.)
  const face = save.players.length > 2 ? save.players.length - 1 : 1 - moi;
  box.classList.remove('hidden');
  // Sur un format chronométré, ce qui compte c'est le temps qu'il reste.
  const chrono = mode.timeLimit
    ? txt`reste ${formatClock(Math.max(0, mode.timeLimit - save.time))}`
    : formatClock(save.time);
  box.innerHTML = `
    <button id="btn-resume" class="btn primary large">${txt('Reprendre la partie')}</button>
    ${scenario ? `<p class="resume-info">${titreDeScenario(scenario)} · ${formatClock(save.time)}</p>`
    : save.bacASable ? `<p class="resume-info">${txt('Bac à sable')}${save.carte ? ` · ${echapper(save.carte.nom)}` : ''} · ${formatClock(save.time)}</p>`
    : `<p class="resume-info">${txt`${civs[moi]} contre ${civs[face]}`} · ${iconeSVG(mode.icon, 13, 'inline')} ${mode.name} · ${age.name} · ${chrono}
      · ${DIFFICULTIES[save.difficulty] ? DIFFICULTIES[save.difficulty].name : ''}</p>`}
    ${save.classee ? `<p class="resume-info">${txt('Partie classée : la quitter compte comme une défaite.')}</p>` : ''}
    <button id="btn-drop-save" class="btn ghost small">${txt('Abandonner cette partie')}</button>`;
  document.getElementById('btn-resume').addEventListener('click', () => {
    audio.resume(); audio.play('click');
    startGame({ restore: save, speed: settings.speed });
  });
  document.getElementById('btn-drop-save').addEventListener('click', () => {
    abandonnerPartieClasseeEnCours();
    clearSave();
    audio.play('click');
    refreshResumeCard();
    refreshLigue();
  });
}

function formatClock(seconds) {
  const m = Math.floor((seconds || 0) / 60), sec = Math.floor((seconds || 0) % 60);
  return `${m}:${String(sec).padStart(2, '0')}`;
}

/** Sans un fichier de plus pendant ce temps, ou au bout de ce temps en tout (ms), la partie s'ouvre avec ce qu'elle a. */
const ATTENTE_SANS_RIEN = 15000, ATTENTE_EN_TOUT = 60000;
let ouverture = 0;   // la dernière ouverture demandée : une plus ancienne qui attend encore s'efface

/**
 * Ouvre une partie — quand ses images sont là. Au premier lancement, ou après une mise à jour, elles arrivent encore : une
 * jauge le dit, plutôt que de montrer des dessins de secours. D'ordinaire elles sont prêtes et la partie s'ouvre aussitôt.
 */
function startGame(options) {
  quandLesImagesSontLa(options.restore?.players.map((p) => p?.civ) ?? options.civs ?? [settings.civ, settings.civAdverse], options.restore?.climat ?? options.climat, () => ouvrirPartie(options));
}

/** Appelle `suite` quand les images de ces peuples et de ce climat sont là : aussitôt, d'ordinaire ; sinon derrière une jauge. */
function quandLesImagesSontLa(peuples, climatVoulu, suite) {
  const moi = ++ouverture, civs = [...new Set(peuples.map(civDe))];
  document.getElementById('attente-partie')?.remove();
  // (Tout ce qu'on va attendre, on le demande : le style a pu changer, des troupes sortir de la mémoire. Le reste est déjà là.)
  const climat = imagesDuClimat(climatVoulu);
  chargerClimat(climat);
  chargerSprites();
  for (const civ of civs) chargerCivilisation(civ);
  let { faites, total } = imagesDeDepart(civs, climat);
  if (faites >= total) { suite(); return; }
  audio.resume();   // (Tant qu'on est dans le toucher du joueur : le son n'a pas le droit de s'ouvrir plus tard.)
  const voile = document.createElement('div');
  voile.id = 'attente-partie';
  voile.setAttribute('role', 'status');
  voile.innerHTML = `<div class="attente-carte"><p>${txt('Préparation de la partie…')}</p><div class="attente-jauge"><i></i></div></div>`;
  document.body.append(voile);
  const jauge = voile.querySelector('i'), debut = performance.now(), depart = faites;
  let avance = debut, recus = fichiersRecus();
  const regarder = () => {
    if (moi !== ouverture) return;
    const etat = imagesDeDepart(civs, climat), maintenant = performance.now();
    if (etat.faites > faites || fichiersRecus() > recus) { avance = maintenant; recus = fichiersRecus(); }
    ({ faites, total } = etat);
    jauge.style.width = `${Math.round(100 * (faites - depart) / Math.max(1, total - depart))}%`;
    if (faites < total && maintenant - avance < ATTENTE_SANS_RIEN && maintenant - debut < ATTENTE_EN_TOUT) { setTimeout(regarder, 100); return; }
    voile.remove();
    suite();
  };
  regarder();
}

function ouvrirPartie(options) {
  document.getElementById('start-screen').classList.add('hidden');
  document.getElementById('hud').classList.remove('hidden');
  audio.resume();
  musique.mettre('partie');
  incidentAccueil = null;
  try { marquerIncidentsLus(); } catch { /* stockage indisponible */ }
  currentGame = new Game(options);
  habiller(currentGame.civ);
  reglerPeuple(currentGame.civ);
  window.__jeu = currentGame;   // pratique pour déboguer depuis la console
  if (options.reprise) currentGame.reprendreApresCoupure(options.reprise);
  if (options.salle) options.salle.ouverte();
}

// --- L'image coupée (js/image-coupee.js) ----------------------------------------
//
// Le téléphone a vidé tout ce que le jeu avait peint d'avance : on enregistre la partie, on recharge la page, et elle se
// rouvre en pause, au même endroit et dans la même vue.

let aReparer = false;   // l'image est abîmée, mais ce n'est pas le moment de recharger : ce sera au retour à l'accueil

function recharger(reprise = null) {
  noterLaReparation(reprise);
  location.reload();
}

function reparerLImage() {
  const g = currentGame;
  // (Un achat est en route, ou l'écran de fin se lit : on attend.)
  if (achatEnCours()) { setTimeout(reparerLImage, 2000); return; }
  if (g && g.world.gameOver) { aReparer = true; return; }
  // (Entre joueurs : la partie continue au relais, on y revient en rejouant ce qui manque.)
  if (g && g.running && g.enLigne) { if (reparationPermise()) recharger(); else setTimeout(reparerLImage, 5000); return; }
  const permise = reparationPermise();
  if (!g || !g.running) { if (permise) recharger(); return; }
  // (La partie guidée ne s'enregistre pas, et l'appareil peut refuser d'écrire : le joueur décide.)
  if (!permise || !g.saveNow()) {
    g.ui.toast(txt('L’image du jeu s’est abîmée : touchez ici pour la refaire'), 'error', () => recharger(g.saveNow() ? g.repere() : null));
    setTimeout(reparerLImage, 30000);   // (le message ne reste pas : on le redit, ou l'on répare dès que c'est permis)
    return;
  }
  const reprise = g.repere();
  g.fermerMarque('reparation');
  recharger(reprise);
}

const gardienDeLImage = surveillerLImage({ surCoupure: reparerLImage });

function setupStartScreen() {
  const modeBox = document.getElementById('mode-options');
  modeBox.innerHTML = Object.values(GAME_MODES).map((m) => `
    <button class="option ${m.id === settings.mode ? 'active' : ''}" data-mode="${m.id}">
      <span class="option-name">${iconeSVG(m.icon, 17, 'inline')} ${m.name} <span class="option-conseil">${txt('Conseillé')}</span></span>
      <span class="option-desc">${m.desc}</span>
    </button>`).join('');

  const speedBox = document.getElementById('speed-options');
  speedBox.innerHTML = GAME_SPEEDS.map((sp) => `
    <button class="option compact ${sp.id === settings.speed ? 'active' : ''}" data-speed="${sp.id}">
      <span class="option-name">${sp.name}</span>
      <span class="option-desc">${sp.short}</span>
    </button>`).join('');

  const difficultyBox = document.getElementById('difficulty-options');
  difficultyBox.innerHTML = Object.values(DIFFICULTIES).map((d) => `
    <button class="option ${d.id === settings.difficulty ? 'active' : ''}" data-difficulty="${d.id}">
      <span class="option-name">${d.name}</span>
      <span class="option-desc">${d.desc}</span>
    </button>`).join('');

  const mapBox = document.getElementById('map-options');
  mapBox.innerHTML = Object.values(MAP_SIZES).map((m) => `
    <button class="option compact ${m.id === settings.mapSize ? 'active' : ''}" data-map="${m.id}">
      <span class="option-name">${m.name}</span>
      <span class="option-desc">${m.tiles}×${m.tiles}</span>
    </button>`).join('');

  const reliefBox = document.getElementById('relief-options');
  reliefBox.innerHTML = Object.values(RELIEFS).map((r) => `
    <button class="option compact ${r.id === settings.relief ? 'active' : ''}" data-relief="${r.id}">
      <span class="option-name">${r.name}</span>
      <span class="option-desc">${r.desc}</span>
    </button>`).join('');

  const activate = (box, btn) => box.querySelectorAll('.option').forEach(
    (b) => b.classList.toggle('active', b === btn));

  // La carte : un climat, et ce qui va avec (les îles tropicales sont un archipel, en grand).
  const climatBox = document.getElementById('climat-options');
  climatBox.innerHTML = Object.values(CLIMATS).map((c) => `
    <button class="option carte ${c.id === settings.climat ? 'active' : ''}" data-climat="${c.id}">
      <img src="assets/climats/vignette-${c.id}.webp" alt="" decoding="async">
      <span class="option-name">${c.name}</span>
      <span class="option-desc">${c.desc}</span>
    </button>`).join('');
  // … ou la sienne, dessinée au doigt (js/atelier.js). Une sixième tuile, sous les cinq paysages.
  climatBox.insertAdjacentHTML('beforeend', `
    <button class="option carte creer" data-ecran="cartes">
      <img src="assets/atelier/tuile.webp" alt="" decoding="async">
      <span class="option-name">${txt('Créer votre carte')}</span>
      <span class="option-desc">${txt('Dessinez-la au doigt, puis jouez dessus')}</span>
    </button>`);
  climatBox.querySelectorAll('[data-climat]').forEach((btn) => {
    btn.addEventListener('click', () => {
      settings.climat = btn.dataset.climat;
      settings.relief = CLIMATS[settings.climat].relief || DEFAULT_RELIEF;
      settings.mapSize = tailleDeCarte(settings.mode, settings.climat);
      storeSetup(settings);
      activate(climatBox, btn);
      reliefBox.querySelectorAll('[data-relief]').forEach((b) => b.classList.toggle('active', b.dataset.relief === settings.relief));
      mapBox.querySelectorAll('[data-map]').forEach((b) => b.classList.toggle('active', b.dataset.map === settings.mapSize));
      refreshReglages();
      chargerClimat(imagesDuClimat(settings.climat));   // ses images arrivent pendant que le joueur finit de choisir
      audio.resume(); audio.play('click');
    });
  });

  // Classée ou libre.
  const typeBox = document.getElementById('type-options');
  typeBox.innerHTML = [
    { id: 'classe', name: txt('Classée'), desc: txt('Elo, ligues et coffres') },
    { id: 'libre', name: txt('Libre'), desc: txt('Tu règles l’adversaire') },
  ].map((t) => `
    <button class="option compact ${t.id === settings.type ? 'active' : ''}" data-type="${t.id}">
      <span class="option-name">${t.name}</span>
      <span class="option-desc">${t.desc}</span>
    </button>`).join('');
  typeBox.querySelectorAll('[data-type]').forEach((btn) => {
    btn.addEventListener('click', () => {
      settings.type = btn.dataset.type;
      storeSetup(settings);
      activate(typeBox, btn);
      refreshType();
      refreshPalmares();
      refreshReglages();
      audio.resume(); audio.play('click');
    });
  });

  // Civilisations : la sienne, puis celle de l'adversaire (mêmes règles, autres images, autres noms).
  // La sienne se choisit sur l'image de sa capitale, et l'accueil en prend aussitôt les couleurs.
  const choixCiv = (idBoite, cle, illustre) => {
    const box = document.getElementById(idBoite);
    box.innerHTML = peuplesOfferts().map((c) => `
    <button class="option compact ${illustre ? 'peuple ' : ''}${c.id === settings[cle] ? 'active' : ''}" data-civ="${c.id}">
      ${illustre ? `<img src="${visageDe(c.id)}" alt="" decoding="async">` : ''}
      <span class="option-name">${c.name}</span>
      <span class="option-desc">${c.desc}</span>
    </button>`).join('');
    box.querySelectorAll('[data-civ]').forEach((btn) => {
      btn.addEventListener('click', () => {
        settings[cle] = btn.dataset.civ;
        storeSetup(settings);
        activate(box, btn);
        if (illustre) habiller(settings[cle]);
        if (illustre) reglerPeuple(settings[cle]);   // les écrans des troupes en prennent les noms et les portraits
        if (illustre) refreshTraits();
        refreshReglages();
        chargerCivilisation(settings[cle]);   // ses images arrivent pendant que le joueur finit de choisir
        audio.resume(); audio.play('click');
      });
    });
  };
  choixCiv('civ-options', 'civ', true);
  choixCiv('civ-adverse-options', 'civAdverse', false);

  modeBox.querySelectorAll('[data-mode]').forEach((btn) => {
    btn.addEventListener('click', () => {
      settings.mode = btn.dataset.mode;
      settings.formatChoisi = true;   // dès lors, l'accueil ne propose plus le sien (suivreLeFormatConseille)
      // Chaque format a sa carte de prédilection ; rien n'empêche d'en changer.
      settings.mapSize = tailleDeCarte(settings.mode, settings.climat);
      storeSetup(settings);
      activate(modeBox, btn);
      mapBox.querySelectorAll('[data-map]').forEach(
        (b) => b.classList.toggle('active', b.dataset.map === settings.mapSize));
      refreshType();   // par équipes, la partie n'est pas classée : la note et la difficulté suivent
      refreshPalmares();
      refreshReglages();
      audio.resume(); audio.play('click');
    });
  });
  speedBox.querySelectorAll('[data-speed]').forEach((btn) => {
    btn.addEventListener('click', () => {
      settings.speed = btn.dataset.speed;
      storeSpeed(settings.speed);
      storeSetup(settings);
      activate(speedBox, btn);
      refreshReglages();
      audio.resume(); audio.play('click');
    });
  });

  difficultyBox.querySelectorAll('[data-difficulty]').forEach((btn) => {
    btn.addEventListener('click', () => {
      settings.difficulty = btn.dataset.difficulty;
      storeSetup(settings);
      difficultyBox.querySelectorAll('.option').forEach((b) => b.classList.toggle('active', b === btn));
      refreshPalmares();
      refreshReglages();
      audio.resume(); audio.play('click');
    });
  });
  mapBox.querySelectorAll('[data-map]').forEach((btn) => {
    btn.addEventListener('click', () => {
      settings.mapSize = btn.dataset.map;
      storeSetup(settings);
      mapBox.querySelectorAll('.option').forEach((b) => b.classList.toggle('active', b === btn));
      refreshReglages();
      audio.resume(); audio.play('click');
    });
  });

  reliefBox.querySelectorAll('[data-relief]').forEach((btn) => {
    btn.addEventListener('click', () => {
      settings.relief = btn.dataset.relief;
      storeSetup(settings);
      activate(reliefBox, btn);
      refreshReglages();
      audio.resume(); audio.play('click');
    });
  });

  document.getElementById('btn-play').addEventListener('click', () => {
    // Une partie dort : deux touchers pour l'effacer, comme « Détruire » en
    // partie. Pas de boîte de confirmation : une fenêtre modale native peut
    // être bloquée selon l'hébergement.
    const toucher = toucherNouvellePartie(partieEnAttente, effacerJusqua, performance.now());
    armerNouvellePartie(toucher.armeJusqua);
    if (!toucher.lancer) { audio.resume(); audio.play('click'); return; }
    // (Si c'était une partie classée, l'effacer compte comme un abandon.)
    abandonnerPartieClasseeEnCours();
    clearSave();
    startGame(avecProgression({
      mode: settings.mode, difficulty: settings.difficulty, mapSize: settings.mapSize, relief: settings.relief, climat: settings.climat,
      civs: [settings.civ, settings.civAdverse],   // indice = numéro du joueur
      speed: settings.speed, seed: Math.floor(Math.random() * 1e9),
    }, partieClassee()));
  });
  // (Son pictogramme vient de la même source que les autres : js/icones.js.)
  const boutonAide = document.getElementById('btn-howto');
  boutonAide.insertAdjacentHTML('afterbegin', iconeSVG('info', 16, 'inline'));
  boutonAide.addEventListener('click', () => {
    const aide = document.getElementById('howto');
    aide.classList.toggle('hidden');
    boutonAide.setAttribute('aria-expanded', String(!aide.classList.contains('hidden')));
    // La liste s'ouvre sous les boutons, souvent hors de l'écran : on l'y amène.
    if (!aide.classList.contains('hidden')) aide.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  });
  // La partie guidée : rangée dans l'aide, et proposée d'office à la première visite (voir refreshInvitation).
  for (const id of ['btn-guide', 'btn-invite-guide']) {
    document.getElementById(id).addEventListener('click', () => { audio.resume(); audio.play('click'); lancerLeGuide(); });
  }
  document.getElementById('btn-invite-plus-tard').addEventListener('click', () => {
    audio.resume(); audio.play('click');
    noterGuideVu();
    refreshInvitation();
  });
}

// Là où la page offre un rangement par personne, le profil y est gardé aussi :
// s'il y est plus avancé qu'ici (autre appareil, stockage effacé), il revient.
const profilEnPlace = brancherRangementDurable({ hote: window.claude || hoteDeLApplication(), lire: lireProgression, ecrire: ecrireProgression }).then((rangement) => {
  if (!rangement) return;
  quandLaProgressionSEcrit(rangement.recopier);
  if (rangement.adopte && !currentGame) refreshLigue();
}).catch(() => { /* sans rangement durable, le navigateur suffit */ });
brancherCartes({
  reglages: () => ({ climat: settings.climat, mode: settings.mode, difficulte: settings.difficulty }),
  dessiner: dessinerUneCarte, lancer: lancerSurCarte, atelierOuvert: () => !!atelier, changee: carteCompletee,
});
brancherLesCartes();
// Les ventes n'ouvrent qu'ensuite : un achat resté en souffrance se livre au profil revenu, pas à celui qu'il va remplacer.
installerProgression({ quandLeProfilChange: refreshLigue, quandOnEssaie: essayerTroupe, quandOnJoueUnScenario: lancerScenario, guichet: guichetParDefaut(), apres: profilEnPlace });
brancherEnLigne({
  reglages: () => ({ civ: settings.civ }), accueil: showStartScreen, jeu: () => currentGame,
  lancer: (options) => { if (currentGame) currentGame.destroy(); currentGame = null; startGame(options); },
});
setupStartScreen();
showStartScreen();
installerEnLigne();
// Le son ne peut naître que d'un geste : le premier, où qu'il tombe, lance la musique de l'accueil.
for (const geste of ['pointerup', 'touchend', 'click', 'keydown']) {
  document.addEventListener(geste, function premierGeste() {
    audio.resume();
    if (audio.ctx && audio.ctx.state === 'running') document.removeEventListener(geste, premierGeste, true);
  }, true);
}
installerLesRappels();
// Page à l'arrière-plan : plus un son, musique comprise ; au retour, tout reprend.
document.addEventListener('visibilitychange', () => {
  if (document.visibilityState === 'hidden') audio.suspendre(); else if (audio.ctx) audio.resume();
});
// (Les mêmes, dits par l'application iOS : « pause » et « resume » de Capacitor.)
document.addEventListener('pause', () => audio.suspendre());
// (Chrome dit aussi « resume » en dégelant un onglet resté caché : pas de son pour une page qu'on ne voit pas.)
document.addEventListener('resume', () => { if (audio.ctx && document.visibilityState !== 'hidden') audio.resume(); });
// Le nom du jeu vient d'un seul endroit (js/edition.js) : le titre de la page et celui du couvercle le suivent.
{
  const titre = document.querySelector('#start-screen h1');
  if (titre) {
    titre.textContent = NOM_DU_JEU.suite ? `${NOM_DU_JEU.titre} ` : NOM_DU_JEU.titre;
    if (NOM_DU_JEU.suite) { const suite = document.createElement('em'); suite.textContent = NOM_DU_JEU.suite; titre.append(suite); }
  }
  document.title = nomComplet();
  // (L'application n'est pas une page web, et n'a pas de compte où ranger la progression.)
  const note = document.getElementById('note-autonome');
  if (note && EN_MAGASIN) note.textContent = txt('Le jeu fonctionne sans connexion. Ta progression est gardée sur cet appareil.');
}
// Les illustrations se chargent pendant
// que le joueur choisit sa partie : elles sont prêtes quand elle commence.
// Le sol d'abord : 0,4 Mo, mais demandé après tout le reste il arrivait en
// dernier, et la partie s'ouvrait sur un damier de couleurs.
surveillerLesImages();
chargerClimat(imagesDuClimat(settings.climat));
chargerSprites();
chargerCivilisation(settings.civ);
chargerCivilisation(settings.civAdverse);
// Les planches d'une troupe manquent : elle reste en image fixe, et on le dit au joueur.
window.addEventListener('modeles3d', (ev) => {
  if (currentGame && currentGame.renderer) currentGame.renderer.troupeArrivee();
  if (ev.detail && ev.detail.retour) return;   // une troupe déchargée revient du cache : rien à annoncer
  if (!currentGame || !currentGame.running) return;
  const e = etatModeles3d();
  if (e.perdus) currentGame.ui.toast(EN_MAGASIN ? txt('Des personnages n’ont pas pu se charger : ils restent en image fixe') : txt`Des personnages n’ont pas pu se charger (${e.raison}) : ils restent en image fixe`, 'warn');
});

// Après une coupure de l'image (reparerLImage), ou de la page entière, la partie se rouvre d'elle-même — une fois : si cela
// recommence aussitôt, l'accueil propose de la reprendre.
const reprise = repriseApresReparation() || (coupureAuDepart?.genre === 'coupure' && reparationPermise() ? repereApresCoupure() : null);
const partieCoupee = reprise && loadSave();
if (partieCoupee) {
  if (reprise.coupee) noterLaReparation(null);
  startGame({ restore: partieCoupee, speed: settings.speed, reprise });
}

// Une page hébergée d'un seul tenant : à la première ouverture, on propose de télécharger les modèles 3D une fois pour toutes.
// (Pas par-dessus une partie qui vient de se rouvrir : ce sera à l'ouverture suivante.)
if (window.MODELES_EN_PAQUETS && !partieCoupee) proposerLesModeles().catch((e) => console.warn('Modèles 3D :', e));

// Mode hors ligne : uniquement là où le jeu est déployé en entier (le
// manifeste accompagne alors le service worker). Ailleurs — page embarquée,
// aperçu — on n'essaie même pas, pour ne pas laisser un 404 dans la console.
const deploiementComplet = document.querySelector('link[rel="manifest"]') !== null;
if (deploiementComplet && 'serviceWorker' in navigator && location.protocol.startsWith('http')) {
  const garder = () => navigator.serviceWorker.register('./sw.js');
  const prendre = (attente) => navigator.serviceWorker.ready.then((sw) => {
    // Les troupes des Solariens, des Gorvaks et des Astréens arrivent après coup (sw.js, PLUS_TARD), sauf chez qui ménage ses données.
    if (!navigator.connection?.saveData) setTimeout(() => sw.active?.postMessage('plus-tard'), attente);
  });
  window.addEventListener('load', () => { garder().then(() => prendre(20000)).catch(() => { /* hors-ligne indisponible, sans gravité */ }); });
  // Une nouvelle version vient de s'installer : la page ouverte est encore l'ancienne. Elle se rouvre d'elle-même si personne
  // n'y a touché, sinon au prochain retour d'une partie (showStartScreen).
  if (navigator.serviceWorker.controller) {
    let touchee = false;
    window.addEventListener('pointerdown', () => { touchee = true; }, { once: true, capture: true });
    navigator.serviceWorker.addEventListener('controllerchange', () => { if (touchee || currentGame) versionNeuve = true; else location.reload(); }, { once: true });
  }
  // Retour à l'accueil : ce que la partie a fait attendre reprend, mise à jour comprise.
  suiteHorsLigne = () => {
    if (currentGame?.running) return;
    garder().then((sw) => { sw.update().catch(() => { /* idem */ }); return prendre(0); }).catch(() => { /* idem */ });
  };
}
