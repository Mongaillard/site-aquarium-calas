// ---------------------------------------------------------------------------
// Interface de jeu (DOM) : barre de ressources, panneau de sélection
// contextuel, menu de construction, files de production, notifications.
// Le DOM est privilégié au canvas pour l'UI : cibles tactiles larges,
// accessibilité et zoom navigateur gratuits.
// ---------------------------------------------------------------------------

import { txt, accord, nombreLocal, LOCALE } from './langue.js';
import {
  AGES, UNIT_TYPES, BUILDING_TYPES, TECHS, RESOURCE_ICONS, STANCES, GAME_SPEEDS,
  ficheDe, nomDe, estMilitaire, portraitDe,
} from './config.js';
import { TILE, CIVILISATIONS, GAME_MODES, DIFFICULTIES, MAP_SIZES, RELIEFS, DEFAULT_RELIEF, civDe } from './config.js';
import { formatNumber, formatTime, costLabel, canAfford } from './utils.js';
import { iconeSVG, ICONES_LICENCE } from './icones.js';
import { etatModeles3d, portraitAdverse } from './sprites.js';
import { ficheCiv, spriteDe, imagePourJoueur } from './sprites.js';
import { resumeIncident } from './save.js';
import { EN_MAGASIN } from './edition.js';
import { butsDe } from './scenarios.js';
import { BarreBas, BarreGroupes, BarrePouvoir } from './barre-bas.js';

const el = (id) => document.getElementById(id);

/** Icône en ligne dans une phrase, calée sur la taille du texte. */
const ic = (cle) => iconeSVG(cle, 13, 'inline');

/** Un nombre à deux décimales au plus, écrit à la manière de la langue : « 2,63 ». */
const decimal = (v) => nombreLocal(Math.round(v * 100) / 100);
/** La finesse d'une image, en toutes lettres : « 2 pixels par point » (en français, le pluriel commence à deux). */
const pixelsParPoint = (v) => txt`${decimal(v)} pixel${v >= 2 ? 's' : ''} par point`;

/** Remplace les marqueurs de coût (`<i data-cout="wood">`) par leur pictogramme. */
export function poserIconesDeCout(racine) {
  for (const marqueur of racine.querySelectorAll('[data-cout]')) {
    marqueur.innerHTML = iconeSVG(marqueur.dataset.cout, 12, 'inline');
  }
}

/**
 * Portrait d'une unité adverse : seules les couleurs de son camp passent au
 * rouge (la règle de son modèle), sur une toile qui remplace l'image. Sans
 * règle connue, on retombe sur l'ancien filtre de teinte.
 */
function teinterPortrait(img, type) {
  const poser = () => {
    if (!img.isConnected) return;
    const toile = portraitAdverse(type, img);
    if (toile) img.replaceWith(toile); else img.classList.add('adverse');
  };
  if (img.complete && img.naturalWidth > 1) { poser(); return; }
  // (Un seul point : l'image vide qui attend la vraie sur une page hébergée, js/chargement.js.)
  const arrivee = () => { if (img.naturalWidth > 1) { img.removeEventListener('load', arrivee); poser(); } };
  img.addEventListener('load', arrivee);
}

// --- Les images du jeu dans l'interface ---------------------------------------

/** La couleur d'un camp quand elle s'écrit sur le parchemin : son ton sombre, encore foncé d’un tiers. (Sur le cuir de la partie, c'est son ton clair.) */
export const encreDeCamp = (color) => `#${[1, 3, 5].map((i) => Math.round(parseInt(color.dark.slice(i, i + 2), 16) * 0.66).toString(16).padStart(2, '0')).join('')}`;

/**
 * L'illustration d'un bâtiment dans cette civilisation : le fichier même que
 * la carte dessine. Null pour tout le reste (une troupe, un type inconnu) et
 * tant que l'image atlante n'est pas arrivée : l'appelant garde le pictogramme.
 */
export function imageBatiment(type, civ) {
  if (!BUILDING_TYPES[type]) return null;
  const propre = ficheCiv(type, civ);
  if (propre) return propre.src;
  const sprite = spriteDe(type);   // atlante : chargé dès l'accueil, avec le reste de la carte
  return sprite ? sprite.def.src : null;
}

/**
 * La même illustration aux couleurs d'un camp, en petit, pour le cadre du
 * portrait — ou null quand l'image d'origine fait déjà l'affaire (le camp
 * bleu) ou n'est pas prête. Une toile par bâtiment et par camp, gardée : le
 * panneau se reconstruit à chaque coup reçu.
 */
const vignettesDeCamp = new Map();
function vignetteDeCamp(type, civ, joueur) {
  const cle = `${type}|${civ}|${joueur}`;
  if (vignettesDeCamp.has(cle)) return vignettesDeCamp.get(cle);
  const sprite = spriteDe(type, civ);
  const propre = ficheCiv(type, civ);
  if (!sprite || (propre && sprite.def !== propre)) return null;   // l'image de ce peuple est encore en route
  const source = imagePourJoueur(sprite, joueur);
  if (!source || !source.getContext) return null;
  const cote = 138;   // le cadre fait 46 points : trois pixels par point
  const toile = document.createElement('canvas');
  toile.width = toile.height = cote;
  const echelle = Math.min(cote / source.width, cote / source.height);
  const l = source.width * echelle, h = source.height * echelle;
  toile.getContext('2d').drawImage(source, (cote - l) / 2, (cote - h) / 2, l, h);
  vignettesDeCamp.set(cle, toile);
  return toile;
}

/**
 * L'image de l'écran de fin : la capitale du joueur — debout pour une
 * victoire, éteinte pour une défaite. Rien pour une égalité.
 */
export function illustrationDeFin(result, civ) {
  if (!result || result.winner === -1) return null;
  const src = imageBatiment('towncenter', civ);
  return src ? { src, classe: result.victory ? 'debout' : 'tombe' } : null;
}

/**
 * Par équipes : ce que l'allié fait d'une consigne, dit au joueur — combien de
 * soldats partent, ou pourquoi aucun ne part tout de suite. `ia` : l'ordinateur
 * qui tient la place de l'allié (AIPlayer) ; la consigne l'attend 2 minutes.
 */
export function texteDeConsigne(ia, type) {
  if (!ia) return txt('Votre allié est hors de combat');
  if (ia.attaqueChezLui) return txt('Votre allié est attaqué chez lui : il repousse d’abord l’ennemi');
  const n = ia.disponibles().length;
  if (n === 0) return txt('Votre allié n’a aucun soldat au camp : il attend d’en avoir, 2 minutes au plus');
  const soldats = accord(n, 'soldat');
  return type === 'defendre' ? txt`Votre allié envoie ${n} ${soldats} vous défendre` : txt`Votre allié envoie ${n} ${soldats} à l’attaque`;
}

/**
 * Les réglages repliés de l'accueil, en une ligne : « Solariens en face ·
 * Classique · Normal · carte moyenne · ×1 ». Un réglage inconnu est passé.
 * Les espaces sont insécables à l'intérieur d'une mention et devant le point
 * qui la suit : si la ligne se replie, c'est entre deux mentions, et jamais
 * un point ne commence une ligne.
 */
export function resumeReglages(reglages) {
  const vitesse = GAME_SPEEDS.find((v) => v.id === reglages.speed);
  const carte = MAP_SIZES[reglages.mapSize];
  return [
    txt`${CIVILISATIONS[civDe(reglages.civAdverse)].name} en face`,
    GAME_MODES[reglages.mode]?.name,
    DIFFICULTIES[reglages.difficulty]?.name,
    carte && txt`carte ${carte.name.toLowerCase()}`,
    reglages.relief && reglages.relief !== DEFAULT_RELIEF && RELIEFS[reglages.relief]?.name,
    vitesse && txt`vitesse ${vitesse.short}`,
  ].filter(Boolean).map((mention) => mention.replace(/ /g, '\u00a0')).join('\u00a0· ');
}

/** « Nouvelle partie » touché alors qu'une partie dort : le temps laissé au second toucher, comme pour « Détruire ». */
export const DELAI_EFFACER = 3000;

/**
 * Un toucher sur « Jouer » : lancer, ou demander confirmation ? Sans partie à
 * reprendre, on lance. Quand une partie dort, la lancer l'efface : le premier
 * toucher arme le bouton (il demande « Effacer la partie en cours ? ») et seul
 * un second, avant `armeJusqua`, lance pour de bon. Passé ce délai, tout est
 * à refaire. Rend ce qu'il faut faire et la nouvelle échéance (0 : désarmé).
 */
export function toucherNouvellePartie(partieEnCours, armeJusqua, maintenant) {
  if (!partieEnCours || maintenant < armeJusqua) return { lancer: true, armeJusqua: 0 };
  return { lancer: false, armeJusqua: maintenant + DELAI_EFFACER };
}

// --- Alerte d'attaque et armée : la logique, sans DOM (vérifiée sous node) ---

/** Au-delà de cette distance d'une alerte encore chaude, c'est une autre attaque : à peu près un écran. */
const RAYON_FOYER = 16 * TILE;
/** Secondes pendant lesquelles un foyer annoncé ne redit rien (le délai d'avant, mais par foyer). */
const SILENCE_FOYER = 12;
/** Secondes pendant lesquelles son repère pulse sur la mini-carte — et son message reste à toucher. */
export const DUREE_REPERE = 6;
/** Secondes entre deux alertes, tous foyers confondus : deux attaques à la fois ne sonnent pas en chœur. */
const ECART_ALERTES = 3;

/**
 * Alertes d'attaque : une par FOYER. Un seul délai pour toute la carte faisait
 * taire douze secondes le raid sur le village pendant que l'armée se battait
 * au loin. Chaque alerte garde donc son lieu : les coups reçus autour d'elle
 * ne redisent rien tant qu'elle est chaude, une attaque ailleurs a droit à la
 * sienne. `liste` sert aussi à la mini-carte (Renderer.drawMinimap).
 */
export class FoyersAttaque {
  constructor() {
    this.liste = [];     // { x, y, repere, silence } : secondes qu'il reste à chacun
    this.attente = 0;    // secondes avant qu'une autre alerte puisse sonner
  }

  /** Un coup reçu en (x, y) : vrai s'il ouvre un foyer, donc s'il faut l'annoncer. */
  signaler(x, y) {
    if (this.attente > 0) return false;
    if (this.liste.some((f) => Math.hypot(f.x - x, f.y - y) < RAYON_FOYER)) return false;
    this.liste.push({ x, y, repere: DUREE_REPERE, silence: SILENCE_FOYER });
    this.attente = ECART_ALERTES;
    return true;
  }

  /** Le temps passe, en secondes réelles : un foyer refroidi pourra de nouveau alerter. */
  vieillir(dt) {
    if (this.attente > 0) this.attente -= dt;
    for (let i = this.liste.length - 1; i >= 0; i--) {
      const f = this.liste[i];
      f.repere -= dt;
      f.silence -= dt;
      if (f.silence <= 0) this.liste.splice(i, 1);   // sur place : le rendu tient la même liste
    }
  }
}

/** L'armée d'un joueur : toutes ses unités qui ne sont ni des ouvriers, ni des animaux, ni des navires ; abritées comprises. */
export function armeeDe(world, joueur) {
  return world.units.filter((u) => !u.dead && u.playerIndex === joueur && !u.isVillager && !u.isAnimal && !u.def.naval);
}

/**
 * Où poser la vue pour voir une armée : sur le soldat le plus proche de son
 * centre. Le centre lui-même tombe en rase campagne dès que l'armée est en
 * deux groupes ; le soldat qui en est le plus près est dans le plus gros.
 */
export function coeurDe(unites) {
  if (unites.length === 0) return null;
  let cx = 0, cy = 0;
  for (const u of unites) { cx += u.x; cy += u.y; }
  cx /= unites.length; cy /= unites.length;
  let coeur = unites[0];
  for (const u of unites) {
    if (Math.hypot(u.x - cx, u.y - cy) < Math.hypot(coeur.x - cx, coeur.y - cy)) coeur = u;
  }
  return coeur;
}

/**
 * Un toucher sur la pastille « Armée » : que faire ? Prendre toute l'armée en
 * main, où qu'elle soit (`prendre`) ; si elle y est déjà, y amener la vue
 * (`voir`) ; si elle est tout entière à l'abri, montrer l'abri (`abri`) : on
 * ne commande pas une troupe abritée. Null sans un seul soldat.
 */
export function toucherArmee(world, joueur, selection) {
  const armee = armeeDe(world, joueur);
  if (armee.length === 0) return null;
  const dehors = armee.filter((u) => !u.garrisonedIn);
  if (dehors.length === 0) return { abri: armee[0].garrisonedIn };
  const enMain = selection.length === dehors.length && dehors.every((u) => selection.includes(u));
  return enMain ? { voir: coeurDe(dehors) } : { prendre: dehors };
}

export class UI {
  constructor(game) {
    this.game = game;
    this.world = game.world;
    this.nodes = {
      food: el('res-food'), wood: el('res-wood'), gold: el('res-gold'),
      pop: el('res-pop'), age: el('age-label'), ageBar: el('age-bar'),
      timer: el('game-timer'),
      scoreBox: el('score-box'), scoreMoi: el('score-moi'), scoreAdverse: el('score-adverse'),
      positionsBox: el('positions-box'),
      scenarioBox: el('scenario-box'),
      objectif: el('objectif'),
      chefBox: el('chef-box'), chefNom: el('chef-nom'), chefVie: el('chef-vie'), chefPoints: el('chef-points'),
      selection: el('selection-panel'), commands: el('command-panel'),
      alerts: el('alerts'), buildMenu: el('build-menu'), modal: el('modal'),
      workerBar: el('worker-bar'), workerMenu: el('worker-menu'),
      workerList: el('worker-list'), autoWorkers: el('auto-workers'),
      workerCounts: {
        food: el('wk-food'), wood: el('wk-wood'), gold: el('wk-gold'),
        build: el('wk-build'), idle: el('wk-idle'),
      },
      bottombar: el('bottombar'),
      armee: el('wk-armee'), btnArmee: el('btn-armee'), lacher: el('btn-lacher'),
      minimap: el('minimap'), hud: el('hud'),
    };
    this.lastValues = {};
    this.selectionSignature = '';
    this.commandsSignature = '';   // les boutons ne se reconstruisent que si leur liste change
    this.workerRows = null;        // lignes du panneau d'affectation, construites une fois
    this.hudTimer = 0;
    this.bind();
  }

  bind() {
    // Pictogrammes fixes du HUD (ressources, boutons) : posés une fois ici,
    // plutôt qu'écrits en dur dans le HTML — une seule source pour les icônes.
    for (const node of document.querySelectorAll('[data-icone]')) {
      node.innerHTML = iconeSVG(node.dataset.icone, node.classList.contains('icon-btn') ? 19 : 17);
    }
    // Le moteur audio sert toute la session : coupé dans la partie précédente,
    // il l'est encore — le bouton doit le dire.
    if (!this.game.audio.enabled) el('btn-sound').innerHTML = iconeSVG('sonCoupe', 19);
    // Le score des deux camps ne s'affiche que sur un format qui se joue aussi
    // aux points, chacun à la couleur de son camp. (Le HUD survit à la partie :
    // on le remet dans l'état de celle qui commence.)
    // Prise de positions : un losange par position, dans l'ordre de la carte.
    if (this.nodes.positionsBox) {
      this.nodes.positionsBox.classList.toggle('hidden', !this.world.positions.length);
      this.nodes.positionsBox.innerHTML = this.world.positions.map(() => '<i></i>').join('');
      this.etatDesPositions = '';
    }
    // Scénario : le compteur de vagues — ou ce qui est récolté, ce qu'il reste du camp à raser — et la vie du
    // monstre-chef (voir majScenario). Cachés hors scénario.
    const scenario = this.world.scenario;
    if (this.nodes.scenarioBox) {
      // (Des maraudeurs ne se comptent pas : la case montre alors le but de la partie, s'il se compte.)
      const vagues = !!(scenario && scenario.def.vagues && !scenario.def.maraudeurs);
      const compte = !!(scenario && scenario.def.but && ['recolter', 'raser'].includes(scenario.def.but.genre));
      this.nodes.scenarioBox.classList.toggle('hidden', !vagues && !compte);
      this.nodes.scenarioBox.textContent = '';
      // (Des vagues sans limite de temps : le compte à rebours de la prochaine vague tient lieu de chronomètre.)
      this.nodes.timer.classList.toggle('hidden', vagues && !this.world.mode.timeLimit);
    }
    if (this.nodes.chefBox) this.nodes.chefBox.classList.toggle('hidden', !(scenario && scenario.def.chef));
    // Mission d'histoire : ce qu'elle attend, sous la barre du haut ; le toucher montre où c'est.
    if (this.nodes.objectif) {
      const histoire = !!(scenario && scenario.def.etapes);
      this.nodes.objectif.classList.toggle('hidden', !histoire);
      this.nodes.objectif.innerHTML = histoire ? `${iconeSVG('etoile', 20)}<span></span><b></b>` : '';
      this.hauteurObjectif = -1;
      if (histoire) this.nodes.objectif.addEventListener('click', () => { const ou = scenario.reperes()[0]; if (ou) this.game.camera.centerOn(ou.x, ou.y); }, { signal: this.game.ecouteurs?.signal });
      else document.getElementById('hud').style.removeProperty('--objectif');
    }
    if (this.nodes.scoreBox) {
      // (Un scénario qui a son but à lui ne se joue pas au score, même chronométré.)
      this.nodes.scoreBox.classList.toggle('hidden', !this.world.mode.timeLimit || !!(scenario && scenario.juge));
      // (Le ton sombre de chaque camp : c'est lui qui se lit sur le papier de la barre.)
      this.nodes.scoreMoi.style.color = this.world.players[this.world.humanIndex].color.light;
      this.nodes.scoreAdverse.style.color = this.world.adversaire(this.world.humanIndex).color.light;
    }

    // Ces éléments survivent à la partie : leurs écouteurs partent avec elle
    // (voir Game.destroy), sinon la partie suivante hériterait des deux.
    const opts = { signal: this.game.ecouteurs?.signal };
    el('btn-menu').addEventListener('click', () => this.game.togglePause(), opts);
    el('btn-sound').addEventListener('click', () => this.game.toggleSound(), opts);
    // Les deux vues : le bouton passe de l'une à l'autre, la boussole remet le nord en haut.
    el('btn-360').addEventListener('click', () => this.game.basculerVue(), opts);
    el('btn-nord').addEventListener('click', () => { const { tour } = this.game.camera; if (tour) tour.aller(0); }, opts);
    this.etatVue360('classique');
    // Par équipes, avec un allié tenu par l'ordinateur : le bouton des consignes. (Le HUD survit à la partie : on le remet dans l'état de celle qui commence.)
    const allie = el('btn-allie');
    if (allie) {
      allie.dataset.libelle = txt('Allié');   // (le mot du bouton est écrit par la feuille de style : voir css/royaume.css)
      allie.classList.toggle('hidden', !this.game.allieOrdinateur());
      allie.addEventListener('click', () => this.showConsignes(), opts);
    }
    el('btn-close-build').addEventListener('click', () => this.game.cancelBuild(), opts);

    // Barre des ouvriers : un appui sélectionne le groupe, le bouton ouvre le panneau.
    el('btn-workers').addEventListener('click', () => this.openWorkerMenu(), opts);
    el('btn-close-workers').addEventListener('click', () => this.closeWorkerMenu(), opts);
    this.nodes.workerBar.querySelectorAll('[data-task]').forEach((chip) => {
      chip.addEventListener('click', () => {
        const task = chip.dataset.task;
        if (task === 'idle') this.game.focusIdleVillager();
        else this.game.selectWorkerGroup(task);
      }, opts);
    });
    // Pastille « Armée » : toute l'armée d'un toucher ; déjà en main, la vue va sur elle.
    this.nodes.btnArmee.addEventListener('click', () => this.game.selectArmy(), opts);
    // La croix du panneau : lâcher la sélection au doigt (au clavier, c'est Échap).
    this.nodes.lacher.addEventListener('click', () => {
      this.game.audio.play('click');
      this.game.lacherSelection();
    }, opts);
    // Rien en main : la barre pour bâtir et répartir les ouvriers. À droite de l'écran, les groupes d'armée.
    this.barre = new BarreBas(this.game, this);
    this.groupes = new BarreGroupes(this.game, this);
    this.pouvoir = new BarrePouvoir(this.game, this);
    this.nodes.autoWorkers.addEventListener('change', (e) => {
      this.game.setAutoWorkers(e.target.checked);
      this.renderWorkerRows();
    }, opts);

    // La barre du bas change de hauteur sans que la sélection change : l'écran
    // qui tourne, la fenêtre redimensionnée (iPad), une police qui arrive. La
    // barre des ouvriers suit.
    if (typeof ResizeObserver === 'function') {
      const veille = new ResizeObserver(() => this.measureBottomBar());
      veille.observe(this.nodes.bottombar);
      if (opts.signal) opts.signal.addEventListener('abort', () => veille.disconnect());
    }

    const minimap = this.nodes.minimap;
    const handleMinimap = (e) => {
      const rect = minimap.getBoundingClientRect();
      const nx = (e.clientX - rect.left) / rect.width;
      const ny = (e.clientY - rect.top) / rect.height;
      this.game.minimapJump(nx, ny);
    };
    minimap.addEventListener('pointerdown', (e) => {
      minimap.setPointerCapture?.(e.pointerId);
      this.minimapDragging = true;
      handleMinimap(e);
    }, opts);
    minimap.addEventListener('pointermove', (e) => { if (this.minimapDragging) handleMinimap(e); }, opts);
    minimap.addEventListener('pointerup', () => { this.minimapDragging = false; }, opts);
    minimap.addEventListener('pointercancel', () => { this.minimapDragging = false; }, opts);
  }

  // --- Rafraîchissement périodique -----------------------------------------

  /** Le bouton des deux vues : « classique », « 360 », ou « attente » tandis que les modèles se chargent (`part` : 0 à 1). */
  etatVue360(etat, part = 0) {
    const b = el('btn-360'), trois = etat === '360';
    b.classList.toggle('active', trois);
    b.classList.toggle('attente', etat === 'attente');
    b.style.setProperty('--part', `${Math.round(part * 100)}%`);
    b.setAttribute('aria-pressed', String(trois));
    b.setAttribute('aria-label', trois ? txt('Revenir à la vue classique') : txt('Vue à 360°'));
    el('btn-nord').classList.toggle('hidden', !trois);
  }

  update(dt) {
    const tour = this.game?.camera?.tour;   // la boussole suit la vue à chaque image
    if (tour) el('btn-nord').firstElementChild.style.transform = `rotate(${(tour.az * 180 / Math.PI).toFixed(1)}deg)`;
    this.hudTimer -= dt;
    if (this.hudTimer > 0) return;
    this.hudTimer = 0.1;           // 10 Hz : largement assez pour du texte
    const player = this.world.players[this.world.humanIndex];
    this.setText('food', this.nodes.food, formatNumber(player.resources.food));
    this.setText('wood', this.nodes.wood, formatNumber(player.resources.wood));
    this.setText('gold', this.nodes.gold, formatNumber(player.resources.gold));
    this.setText('pop', this.nodes.pop, `${Math.ceil(player.pop)}/${player.popCap}`);
    this.nodes.pop.classList.toggle('warn', player.pop >= player.popCap);

    const ageName = AGES[player.age].name;
    if (player.ageProgress) {
      const ratio = 1 - player.ageProgress.timeLeft / player.ageProgress.total;
      this.setText('age', this.nodes.age, `${AGES[player.age + 1].name}…`);
      this.nodes.ageBar.style.width = `${Math.round(ratio * 100)}%`;
      this.nodes.ageBar.parentElement.classList.remove('hidden');
    } else {
      this.setText('age', this.nodes.age, ageName);
      this.nodes.ageBar.parentElement.classList.add('hidden');
    }
    // Partie limitée dans le temps : c'est le temps qui reste qui compte.
    const limite = this.world.mode.timeLimit || 0;
    this.setText('timer', this.nodes.timer, limite
      ? formatTime(Math.max(0, limite - this.world.time))
      : formatTime(this.world.time));
    this.nodes.timer.classList.toggle('urgent', limite > 0 && limite - this.world.time < 60);
    // … et le score des deux camps : c'est lui qui tranchera au bout du temps.
    const scenario = this.world.scenario;
    if (scenario) this.majScenario(scenario.affichage());
    if (limite && !(scenario && scenario.juge)) {
      const adverse = this.world.adversaire(this.world.humanIndex);
      // (Par équipes : la somme de chaque bord — c'est elle qui tranchera.)
      const mien = this.world.parEquipes ? this.world.scoreEquipe(player.equipe) : this.world.score(player);
      const leur = this.world.parEquipes ? this.world.scoreEquipe(adverse.equipe) : this.world.score(adverse);
      this.setText('scoreMoi', this.nodes.scoreMoi, String(mien));
      this.setText('scoreAdverse', this.nodes.scoreAdverse, String(leur));
    }
    // Prise de positions : qui tient quoi, et ce qui est en train d'être pris (retouché seulement quand cela change).
    if (this.world.positions.length && this.nodes.positionsBox) {
      const etat = this.world.positions.map((p) => `${p.camp}${p.preneur >= 0 ? 'p' : ''}`).join();
      if (etat !== this.etatDesPositions) {
        this.etatDesPositions = etat;
        this.world.positions.forEach((p, i) => {
          const pastille = this.nodes.positionsBox.children[i];
          if (!pastille) return;
          pastille.style.background = p.camp >= 0 ? this.world.players[p.camp].color.main : '';
          pastille.classList.toggle('prise', p.preneur >= 0);
        });
      }
    }

    this.refreshWorkerBar();
    this.refreshSelection();
    this.barre.rafraichir();
    this.groupes.rafraichir();
    this.pouvoir.rafraichir();
    this.refreshDisabledStates();
    if (!this.nodes.workerMenu.classList.contains('hidden')) this.renderWorkerRows();
    if (!this.nodes.buildMenu.classList.contains('hidden')) this.refreshBuildMenu();
  }

  /**
   * Scénario : où en sont les vagues (« Vague 3/12 · suivante 0:42 ») et le monstre-chef (son nom, sa barre de
   * vie, ses points — ou le temps avant son entrée). `a` : Scenario.affichage (js/scenarios.js).
   */
  majScenario(a) {
    if (a.objectif && this.nodes.objectif) this.majObjectif(a);
    // (Le but qui se compte : la nourriture récoltée sur ce qu'il en faut, les bâtiments du camp encore debout.)
    if (a.recolte && this.nodes.scenarioBox) this.setText('scenario', this.nodes.scenarioBox, txt`Nourriture ${formatNumber(a.recolte.fait)}/${formatNumber(a.recolte.but)}`);
    if (a.camp && this.nodes.scenarioBox) this.setText('scenario', this.nodes.scenarioBox, txt`Camp : ${a.camp.reste} sur ${a.camp.total}`);
    if (a.vagues && this.nodes.scenarioBox) {
      // (Le chiffre qui suit est le temps avant la vague suivante : il remplace le chronomètre de la partie.)
      const texte = a.dans === null ? txt`Vague ${a.vague}/${a.vagues}` : txt`Vague ${a.vague}/${a.vagues} · ${formatTime(a.dans)}`;
      this.setText('scenario', this.nodes.scenarioBox, texte);
      this.nodes.scenarioBox.classList.toggle('urgent', a.dans !== null && a.dans <= 10);
    }
    if (a.chef && this.nodes.chefBox) {
      this.setText('chefNom', this.nodes.chefNom, a.chef.nom);
      this.setText('chefPoints', this.nodes.chefPoints, a.chef.dans !== null ? txt`dans ${formatTime(a.chef.dans)}` : `${formatNumber(a.chef.vie)} / ${formatNumber(a.chef.max)}`);
      const part = `${Math.max(0, Math.min(100, Math.round((100 * a.chef.vie) / a.chef.max)))}%`;
      if (this.lastValues.chefVie !== part) { this.lastValues.chefVie = part; this.nodes.chefVie.style.width = part; }
    }
  }

  // --- Ouvriers -------------------------------------------------------------

  refreshWorkerBar() {
    const stats = this.game.workerStats();
    for (const task of ['food', 'wood', 'gold', 'build', 'idle']) {
      this.setText('wk' + task, this.nodes.workerCounts[task], String(stats[task] || 0));
    }
    this.nodes.workerBar.querySelector('[data-task="idle"]')
      .classList.toggle('has-idle', (stats.idle || 0) > 0);
    // L'armée, au bout de la barre : grisée tant qu'il n'y a pas un soldat.
    const soldats = armeeDe(this.world, this.world.humanIndex).length;
    this.setText('wkarmee', this.nodes.armee, String(soldats));
    this.nodes.btnArmee.classList.toggle('vide', soldats === 0);
  }

  openWorkerMenu() {
    this.nodes.autoWorkers.checked = this.game.autoWorkers();
    this.renderWorkerRows(true);
    this.nodes.workerMenu.classList.remove('hidden');
  }

  closeWorkerMenu() { this.nodes.workerMenu.classList.add('hidden'); }

  /**
   * Le panneau se rafraîchit dix fois par seconde : on ne reconstruit le DOM
   * qu'à l'ouverture, et on ne remplace ensuite que les chiffres. Sinon les
   * boutons étaient détruits sous le doigt et un appui sur deux se perdait.
   */
  renderWorkerRows(rebuild = false) {
    const stats = this.game.workerStats();
    const sites = this.game.constructionSites().length;
    const rows = [
      { task: 'food', icon: 'food', name: txt('Nourriture'), hint: txt('buissons et fermes'), assignable: true },
      { task: 'wood', icon: 'wood', name: txt('Bois'), hint: txt('forêts'), assignable: true },
      { task: 'gold', icon: 'gold', name: txt('Or'), hint: txt('filons'), assignable: true },
      ...(this.world.pouvoirs.puise(this.world.humanIndex) ? [{ task: 'poussiere', icon: 'poussiere', name: txt('Poussière d’étoiles'), hint: txt('puits d’étoiles, trois ouvriers au plus par puits'), assignable: true }] : []),
      {
        task: 'build', icon: 'chantier', name: txt('Chantiers'), assignable: true, noSource: sites === 0,
        hint: sites > 0
          ? `${sites} ${accord(sites, 'chantier ouvert', 'chantiers ouverts')}`
          : txt('aucun chantier ouvert'),
      },
      { task: 'idle', icon: 'idle', name: txt('Sans affectation'), hint: txt('en attente d’ordres'), assignable: false },
    ];

    if (rebuild || !this.workerRows) {
      this.nodes.workerList.innerHTML = rows.map((row) => `
        <div class="worker-row" data-row="${row.task}">
          <button class="wr-label" data-select="${row.task}">
            <span class="wr-icon">${iconeSVG(row.icon, 22)}</span>
            <span>
              <span class="wr-name">${row.name}</span>
              <span class="wr-hint">${row.hint}</span>
            </span>
          </button>
          <div class="wr-controls">${row.assignable
            ? `<button class="wr-btn" data-take="${row.task}">−</button>
               <span class="wr-count">0</span>
               <button class="wr-btn" data-give="${row.task}">+</button>`
            : '<span class="wr-count">0</span>'}</div>
        </div>`).join('') + '<div class="wr-hint" data-moving style="padding-left:4px"></div>';

      this.workerRows = {};
      for (const row of rows) {
        const node = this.nodes.workerList.querySelector(`[data-row="${row.task}"]`);
        this.workerRows[row.task] = {
          count: node.querySelector('.wr-count'),
          hint: node.querySelector('.wr-hint'),
          give: node.querySelector('[data-give]'),
          take: node.querySelector('[data-take]'),
        };
      }
      this.workerMoving = this.nodes.workerList.querySelector('[data-moving]');

      // Les écouteurs ne sont posés qu'une fois, sur des boutons qui ne
      // sont plus jamais remplacés. Ces boutons survivent à la partie : sans
      // le signal, ils retiendraient toute l'ancienne partie en mémoire.
      const opts = this.ecoute();
      this.nodes.workerList.querySelectorAll('[data-give]').forEach((btn) => {
        btn.addEventListener('click', () => { this.game.assignWorker(btn.dataset.give); this.renderWorkerRows(); }, opts);
      });
      this.nodes.workerList.querySelectorAll('[data-take]').forEach((btn) => {
        btn.addEventListener('click', () => { this.game.unassignWorker(btn.dataset.take); this.renderWorkerRows(); }, opts);
      });
      this.nodes.workerList.querySelectorAll('[data-select]').forEach((btn) => {
        btn.addEventListener('click', () => {
          this.game.selectWorkerGroup(btn.dataset.select);
          this.closeWorkerMenu();
        }, opts);
      });
    }

    for (const row of rows) {
      const node = this.workerRows[row.task];
      const count = stats[row.task] || 0;
      node.count.textContent = String(count);
      node.hint.textContent = row.hint;
      if (node.take) node.take.disabled = count === 0;
      if (node.give) node.give.disabled = !!row.noSource;
    }
    // Ceux qui sont à l'abri (ou y courent) ne sont à aucun poste : on les
    // nomme ici, au lieu de les compter « sans affectation ».
    const moving = stats.move || 0, abrites = stats.abri || 0;
    this.workerMoving.textContent = [
      moving > 0 ? txt`${moving} en déplacement` : '',
      abrites > 0 ? txt`${abrites} à l’abri` : '',
    ].filter(Boolean).join(' · ');
  }

  /** La barre des ouvriers se cale au-dessus du panneau du bas, dont la hauteur varie. */
  measureBottomBar() {
    const height = this.nodes.bottombar.offsetHeight;
    if (height && height !== this.lastBottomHeight) {
      this.lastBottomHeight = height;
      document.documentElement.style.setProperty('--bottom-height', height + 6 + 'px');
    }
  }

  setText(key, node, value) {
    if (!node || this.lastValues[key] === value) return;
    this.lastValues[key] = value;
    node.textContent = value;
  }

  // --- Sélection ------------------------------------------------------------

  /** Signature légère : évite de reconstruire le DOM à chaque image. */
  signature(selection) {
    if (selection.length === 0) return 'none';
    const counts = {};
    for (const e of selection) counts[e.type] = (counts[e.type] || 0) + 1;
    const first = selection[0];
    const queue = first.kind === 'building'
      ? first.queue.map((q) => q.id + Math.ceil(q.timeLeft)).join(',') : '';
    return Object.entries(counts).map(([k, v]) => k + v).join('|')
      + '#' + selection.length + '#' + Math.round(first.hp) + '#' + queue
      + '#' + (first.stance || '') + '#' + (first.garrison ? first.garrison.length : '')
      + '#' + (first.buildQueue ? first.buildQueue.length : '')
      + '#' + (first.kind === 'building' && !first.complete ? this.world.buildersOn(first) : '')
      + '#' + (first.complete === false ? Math.round(first.progressRatio * 20) : '')
      + '#' + this.world.players[this.world.humanIndex].age
      // Ce que le panneau affiche et qui bouge sans toucher aux PV : la charge
      // d'un villageois, la réserve d'une ferme.
      + '#' + (selection.length === 1 && first.carry ? Math.floor(first.carry.amount) : '')
      + '#' + (first.type === 'farm' ? Math.round(first.foodLeft) : '');
  }

  /**
   * Signature des BOUTONS : uniquement ce qui change leur liste. Les PV, un
   * avancement de chantier ou une file de production évoluent en permanence —
   * s'ils entraînaient un nouveau rendu, le bouton disparaissait sous le doigt
   * et l'appui se perdait.
   */
  commandSignature(selection) {
    const player = this.world.players[this.world.humanIndex];
    const first = selection[0];
    return selection.map((e) => e.id + (e.stance || '')).join(',')
      + '#' + (first.kind === 'building' ? (first.complete ? 'fini' : 'chantier') : '')
      + '#' + selection.map((e) => (e.garrison ? e.garrison.length : '')).join('')
      + '#' + (first.verrouille ? 'verrou' : '')
      + '#' + player.age + '#' + player.techs.size
      + '#' + [this.game.attackMoveArmed, this.game.garrisonArmed, this.game.rallyArmed].join('')
      // Le bouton « Détruire » armé se désarme seul au bout de trois secondes.
      + '#' + (first.kind === 'building' && this.game.demolitionEnAttente(first) ? 'armee' : '');
  }

  /** Les quatre attitudes sont-elles dépliées ? (Une autre sélection les replie.) */
  attitudesOuvertes(selection) { return !!this.attitudesDe && this.attitudesDe === selection.map((e) => e.id).join(); }

  refreshSelection(force = false) {
    const selection = this.game.selection.filter((e) => !e.dead);
    const signature = this.signature(selection);
    const commands = selection.length > 0 ? this.commandSignature(selection) : 'none';
    if (!force && signature === this.selectionSignature && commands === this.commandsSignature) return;
    // La croix « lâcher » n'a de sens qu'avec quelque chose en main. Elle vit
    // hors du panneau, qui est reconstruit sans cesse : sous le doigt, un
    // bouton recréé perd l'appui.
    this.nodes.lacher.classList.toggle('hidden', selection.length === 0);

    this.nodes.bottombar.classList.toggle('repos', selection.length === 0);   // (la feuille de style montre alors la barre de js/barre-bas.js)

    if (selection.length === 0) {
      if (this.selectionSignature !== 'none' || force) {
        this.nodes.selection.innerHTML = '';
        this.nodes.commands.innerHTML = '';
        this.commandNodes = [];
        this.commandButtons = [];
        this.measureBottomBar();
      }
      this.selectionSignature = signature;
      this.commandsSignature = commands;
      return;
    }
    if (force || signature !== this.selectionSignature) this.renderSelectionPanel(selection);
    if (force || commands !== this.commandsSignature) this.renderCommands(selection);
    this.selectionSignature = signature;
    this.commandsSignature = commands;
    this.measureBottomBar();
  }

  renderSelectionPanel(selection) {
    const node = this.nodes.selection;
    const first = selection[0];
    const mine = first.playerIndex === this.world.humanIndex;
    // (Par équipes : ce qui est à un allié n'est ni à soi, ni à l'ennemi.)
    const allie = !mine && first.playerIndex >= 0 && this.world.allies(first.playerIndex, this.world.humanIndex);

    if (selection.length === 1) {
      const def = first.def;
      // L'affichage suit la civilisation du PROPRIÉTAIRE (ennemi compris) ; les règles restent lues sur def.
      const fiche = ficheDe(first.type, first.player.civ);
      const portrait = portraitDe(first.type, first.player.civ);
      // Un bâtiment a pour portrait sa propre illustration, celle de la carte.
      const vignette = first.kind === 'building' ? imageBatiment(first.type, first.player.civ) : null;
      const rows = [];
      if (first.kind === 'unit' && first.isAnimal) {
        rows.push(`${ic('food')} ${txt`${def.food} de nourriture`}`);
        rows.push(first.playerIndex < 0
          ? (def.capturable ? txt`sauvage — approchez un ${this.game.ouvrier()}` : txt`gibier — envoyez des ${this.game.ouvrier(2)}`)
          : txt`capturé — un ${this.game.ouvrier()} l’abat`);
      } else if (first.kind === 'unit') {
        rows.push(def.heal
          ? `${ic('pointsDeVie')} +${def.heal} · ${ic('defensive')} ${first.meleeArmor()}/${first.pierceArmor()}`
          : `${ic('aggressive')} ${def.attack} · ${ic('defensive')} ${first.meleeArmor()}/${first.pierceArmor()}`);
        rows.push(`${ic(first.stanceDef.icon)} ${first.stanceDef.name}`);
        if (first.buildQueue && first.buildQueue.length > 0) {
          rows.push(`${ic('chantier')} ${txt`${first.buildQueue.length} chantier(s) en file`}`);
        }
        if (def.transport) rows.push(`${ic('garrison')} ${txt`à bord ${this.world.transport.placesPrises(first)}/${def.transport.places}`}`);
        if (def.range > 1.5) rows.push(`${ic('attaquer')} ${txt`portée ${def.range}`}`);
        if ((first.isVillager || def.peche) && first.carry.amount > 0.5) {
          rows.push(`${ic(RESOURCE_ICONS[first.carry.type])} ${Math.floor(first.carry.amount)}/${first.carryCapacity()}`);
        }
      } else {
        if (def.attack) rows.push(`${ic('aggressive')} ${def.attack} · ${ic('attaquer')} ${def.range}`);
        if (def.popBonus) rows.push(`${ic('population')} +${def.popBonus}`);
        if (def.garrison) rows.push(`${ic('garrison')} ${first.garrison.length}/${def.garrison.capacity}`);
        if (first.type === 'farm') rows.push(`${ic('food')} ${Math.max(0, Math.round(first.foodLeft))}`);
        if (!first.complete) {
          rows.push(`${ic('chantier')} ${txt`${Math.round(first.progressRatio * 100)} %`}`);
          // On compte aussi ceux qui marchent vers le chantier : sinon le
          // renfort qu'on vient d'envoyer semble n'avoir servi à rien.
          const ouvriers = this.world.buildersOn(first);
          rows.push(ouvriers > 0
            ? `${ic('ouvriers')} ${ouvriers} ${accord(ouvriers, 'ouvrier')}`
            : `${ic('ouvriers')} ${txt`aucun ouvrier — touchez le chantier avec des ${this.game.ouvrier(2)}`}`);
        }
      }
      node.innerHTML = `
        <div class="portrait${portrait ? ' illustre' : vignette ? ' batiment' : ''}" data-civ="${first.player.civ}" style="--team:${first.player.color.main}">${
          portrait
            // Un portrait peint est bleu : l'adversaire le porte en rouge —
            // voir teinterPortrait, plutôt qu'une seconde image à télécharger.
            ? `<img src="${portrait}" alt="" class="${mine || allie ? '' : 'ennemi'}">`
            : vignette ? `<img src="${vignette}" alt="" decoding="sync">`
            : iconeSVG(def.icon, 30)}</div>
        <div class="info">
          <div class="name">${fiche.name}${mine ? '' : first.isAnimal && first.playerIndex < 0 ? ` <span class="enemy">${txt('(sauvage)')}</span>` : allie ? ` <span class="allie">${txt('(allié)')}</span>` : ` <span class="enemy">${txt('(ennemi)')}</span>`}</div>
          <div class="hp"><span style="width:${Math.round((first.hp / first.maxHp) * 100)}%"></span></div>
          <div class="stats">${ic('pointsDeVie')} ${[`${Math.ceil(first.hp)}/${first.maxHp}`, ...rows].join(' · ')}</div>
        </div>`;
      const portraitEnnemi = node.querySelector('.portrait img.ennemi');
      if (portraitEnnemi) teinterPortrait(portraitEnnemi, first.type);
      // Le bâtiment d'un autre camp que le bleu : sa toile recolorée, comme sur la carte.
      const duCamp = vignette && vignetteDeCamp(first.type, first.player.civ, this.world.bordDe(first.playerIndex));
      if (duCamp) node.querySelector('.portrait img').replaceWith(duCamp);
      if (first.kind === 'building' && first.queue.length > 0) {
        node.insertAdjacentHTML('beforeend', this.renderQueue(first));
        // Les boutons de la file sont recréés à chaque rendu du panneau (le
        // temps restant y figure) : leurs écouteurs se posent ici, avec eux.
        node.querySelectorAll('[data-cancel]').forEach((btn) => {
          btn.addEventListener('click', () => {
            this.game.annulerFile(first, Number(btn.dataset.cancel));
          }, this.ecoute());
        });
      }
      return;
    }

    const counts = {};
    for (const e of selection) counts[e.type] = (counts[e.type] || 0) + 1;
    const chips = Object.entries(counts).map(([type, count]) => {
      const def = UNIT_TYPES[type] || BUILDING_TYPES[type];
      return `<button class="chip" data-filter="${type}">${this.visage(type, first.player.civ, def.icon, 17)}<span>${count}</span></button>`;
    }).join('');
    node.innerHTML = `<div class="multi"><div class="multi-title">${txt`${selection.length} unités sélectionnées`}</div>
      <div class="chips">${chips}</div></div>`;
    node.querySelectorAll('[data-filter]').forEach((btn) => {
      btn.addEventListener('click', () => this.game.filterSelection(btn.dataset.filter), this.ecoute());
    });
  }

  /**
   * Ce qui représente une troupe sur un petit bouton (formation, file, pastille
   * de sélection) : son portrait dans ce peuple — le même que dans le cadre du
   * panneau. À défaut (technologie, troupe sans portrait), son pictogramme.
   */
  visage(type, civ, icone, taille) {
    const portrait = UNIT_TYPES[type] ? portraitDe(type, civ) : null;
    return portrait ? `<img class="visage" src="${portrait}" alt="" decoding="sync">` : iconeSVG(icone, taille);
  }

  renderQueue(building) {
    const items = building.queue.map((item, index) => {
      const def = UNIT_TYPES[item.id] || TECHS[item.id];
      const ratio = 1 - item.timeLeft / item.total;
      return `<button class="queue-item" data-cancel="${index}" title="${txt('Annuler')}">
        <span class="qicon">${this.visage(item.id, building.player.civ, def.icon, 17)}</span>
        <span class="qbar"><span style="width:${Math.round(ratio * 100)}%"></span></span>
      </button>`;
    }).join('');
    return `<div class="queue">${items}</div>`;
  }

  renderCommands(selection) {
    const node = this.nodes.commands;
    const first = selection[0];
    this.commandNodes = [];
    this.commandButtons = [];
    if (first.playerIndex !== this.world.humanIndex) { node.innerHTML = ''; return; }

    const buttons = [];
    // Un cochon capturé se mène au doigt ; il n'a ni attitude ni abri.
    const betes = selection.filter((e) => e.kind === 'unit' && e.isAnimal);
    const units = selection.filter((e) => e.kind === 'unit' && !e.isAnimal);
    if (betes.length > 0 && units.length === 0) {
      buttons.push({ icon: 'stop', label: txt('Stop'), action: () => this.game.stopSelection() });
    }
    const villagers = units.filter((u) => u.isVillager);
    const military = units.filter((u) => !u.isVillager && !u.def.peche);

    if (villagers.length > 0) {
      buttons.push({ icon: 'chantier', label: txt('Construire'), action: () => this.game.openBuildMenu() });
    }
    if (units.length > 0) {
      buttons.push({ icon: 'stop', label: txt('Stop'), action: () => this.game.stopSelection() });
    }
    if (military.length > 0) {
      buttons.push({
        icon: 'attaquer', label: txt('Attaquer ici'), toggled: this.game.attackMoveArmed,
        action: () => this.game.toggleAttackMove(),
      });
    }
    // Des navires en main : faire monter les soldats d'à côté, ou débarquer (js/transport.js).
    const navires = units.filter((u) => u.def.transport), charges = navires.filter((u) => u.garrison.length > 0);
    if (charges.length > 0) {
      buttons.push({ icon: 'sortir', label: txt`Débarquer (${charges.reduce((n, u) => n + u.garrison.length, 0)})`, action: () => this.game.debarquer(charges) });
    }
    if (navires.length > 0 && navires.length === units.length) {
      buttons.push({
        icon: 'garrison', label: txt('Embarquer'),
        check: () => (navires.some((u) => this.world.transport.placesLibres(u) > 0) ? { ok: true } : { ok: false, reason: txt('Navire plein') }),
        action: () => this.game.appelerABord(navires.filter((u) => this.world.transport.placesLibres(u) > 0)),
      });
    }
    if (units.length > 0 && this.world.buildings.some(
      (b) => !b.dead && b.complete && b.playerIndex === this.world.humanIndex
        && b.def.garrison && units.some((u) => b.canGarrison(u)))) {
      buttons.push({
        icon: 'garrison', label: txt('Abriter'), toggled: this.game.garrisonArmed,
        action: () => this.game.toggleGarrison(),
      });
    }
    if (units.length > 0) {
      // Attitudes, comme dans AoE : c'est elles qui décident si l'unité engage
      // d'elle-même et jusqu'où elle poursuit. Un seul bouton, qui dit celle du
      // moment ; touché, il laisse la place aux quatre : côte à côte avec les
      // ordres, elles poussaient la moitié des boutons hors de l'écran.
      const current = units.every((u) => u.stance === units[0].stance) ? units[0].stance : null;
      const quatre = Object.values(STANCES).map((stance) => ({
        icon: stance.icon, label: stance.short, title: stance.name + ' — ' + stance.desc,
        toggled: current === stance.id,
        action: () => { this.attitudesDe = null; this.game.setStance(stance.id); },
      }));
      if (this.attitudesOuvertes(selection)) buttons.splice(0, buttons.length, ...quatre);
      else {
        buttons.push({
          icon: current ? STANCES[current].icon : 'aggressive', label: txt('Attitude'), cost: current ? STANCES[current].short : '',
          action: () => { this.attitudesDe = selection.map((e) => e.id).join(); },
        });
      }
    }

    if (first.kind === 'building' && selection.length === 1) {
      const b = first;
      if (!b.complete) {
        buttons.push({
          icon: 'ouvriers', label: txt('+1 ouvrier'),
          check: () => (this.game.hasSpareWorker()
            ? { ok: true } : { ok: false, reason: txt`Aucun ${this.game.ouvrier()} disponible` }),
          action: () => this.game.reinforceSite(b),
        });
        // Le chantier qui tient seul le camp en jeu s'annule en deux appuis (voir Game.cancelConstruction).
        const armee = this.game.demolitionEnAttente(b);
        buttons.push({ icon: 'annuler', label: armee ? txt('Confirmer') : txt('Annuler'), danger: armee, action: () => this.game.cancelConstruction(b) });
      } else {
        const def = b.def;
        for (const unitType of def.trains || []) {
          const u = UNIT_TYPES[unitType];
          buttons.push({
            icon: u.icon, troupe: unitType, label: nomDe(unitType, this.game.civ), cost: costLabel(u.cost), time: u.trainTime,
            // Une troupe pas encore débloquée : montrée, sous cadenas (voir js/progression.js).
            verrou: this.world.players[this.world.humanIndex].interdites.has(unitType),
            // (Interdite par la règle d'un défi : ce n'est pas une troupe à débloquer, et le message le dit.)
            check: () => (this.world.interditesParLaRegle.has(unitType)
              ? { ok: false, reason: txt`${nomDe(unitType, this.game.civ)} : la règle du défi l’interdit` }
              : this.world.players[this.world.humanIndex].interdites.has(unitType)
              ? { ok: false, reason: txt`${nomDe(unitType, this.game.civ)} : troupe à débloquer — vois « Troupes » à l’accueil` }
              : this.world.canTrain(b, unitType)),
            action: () => this.game.trainUnit(b, unitType),
          });
        }
        for (const techId of def.techs || []) {
          const tech = TECHS[techId];
          if (this.world.players[this.world.humanIndex].techs.has(techId)) continue;
          if (tech.civ && tech.civ !== this.game.civ) continue;   // la technologie propre à un autre peuple
          buttons.push({
            icon: tech.icon, label: tech.name, cost: costLabel(tech.cost),
            check: () => this.world.canResearch(b, techId),
            action: () => this.game.researchTech(b, techId),
          });
        }
        if (b.type === 'towncenter') {
          const player = this.world.players[this.world.humanIndex];
          for (const techId of ['wheelbarrow']) {
            if (player.techs.has(techId) || TECHS[techId].age > player.age) continue;
            const tech = TECHS[techId];
            buttons.push({
              icon: tech.icon, label: tech.name, cost: costLabel(tech.cost),
              check: () => this.world.canResearch(b, techId),
              action: () => this.game.researchTech(b, techId),
            });
          }
          const next = AGES[player.age + 1];
          if (next) {
            buttons.push({
              icon: 'ageUp', label: next.name, cost: costLabel(next.cost), highlight: true,
              check: () => this.world.canAdvanceAge(b),
              action: () => this.game.advanceAge(b),
            });
          }
        }
        if (def.garrison) {
          if (b.type === 'towncenter') {
            buttons.push({
              icon: 'cloche', label: txt('Cloche'), action: () => this.game.ringTownBell(),
            });
          }
          buttons.push({
            icon: 'sortir', label: txt`Libérer (${b.garrison.length})`,
            check: () => (b.garrison.length > 0 ? { ok: true } : { ok: false, reason: txt('Personne à l’intérieur') }),
            action: () => this.game.releaseGarrison(b),
          });
        }
        if (def.trains) {
          buttons.push({
            icon: 'ralliement', label: txt('Ralliement'), toggled: this.game.rallyArmed,
            action: () => this.game.toggleRally(),
          });
        }
        if (def.portail) {
          buttons.push({ icon: b.verrouille ? 'cadenas' : 'cadenasOuvert', label: b.verrouille ? txt('Déverrouiller') : txt('Verrouiller'), toggled: b.verrouille, action: () => this.game.verrouiller(b, !b.verrouille) });
        } else if (def.rempart) {
          const porte = BUILDING_TYPES.portail;
          buttons.push({
            icon: porte.icon, label: txt('Portail ici'), cost: costLabel(porte.cost),
            check: () => (!canAfford(this.world.players[this.world.humanIndex].resources, porte.cost) ? { ok: false, reason: txt('Ressources insuffisantes') }
              : this.world.canPlace(this.world.humanIndex, 'portail', b.tx, b.ty) ? { ok: true } : { ok: false, reason: txt('Un portail demande un mur de chaque côté, sur une ligne droite') }),
            action: () => this.game.ouvrirUnPortail(b),
          });
        }
        // Deux appuis pour détruire : le premier arme le bouton (voir Game.demolish).
        const armee = this.game.demolitionEnAttente(b);
        buttons.push({ icon: 'detruire', label: armee ? txt('Confirmer') : txt('Détruire'), danger: armee, action: () => this.game.demolish(b) });
      }
    }

    node.innerHTML = buttons.map((b, i) => {
      const state = b.check ? b.check() : { ok: true };
      const classes = ['cmd'];
      if (!state.ok) classes.push('disabled');
      if (b.toggled) classes.push('toggled');
      if (b.highlight) classes.push('highlight');
      if (b.compact) classes.push('compact');
      if (b.danger) classes.push('danger');
      if (b.verrou) classes.push('verrou');
      const title = b.title ? ` title="${b.title}"` : '';
      return `<button class="${classes.join(' ')}" data-cmd="${i}"${title} ${state.ok ? '' : `data-reason="${state.reason}"`}>
        <span class="cmd-icon">${b.troupe ? this.visage(b.troupe, this.game.civ, b.icon, 22) : iconeSVG(b.icon, 22)}</span>
        <span class="cmd-label">${b.label}</span>
        ${b.cost ? `<span class="cmd-cost">${b.cost}</span>` : ''}
        ${b.verrou ? `<span class="cmd-verrou">${iconeSVG('cadenas', 13)}</span>` : ''}
      </button>`;
    }).join('');

    poserIconesDeCout(node);
    this.commandButtons = buttons;
    this.commandNodes = [...node.querySelectorAll('[data-cmd]')];
    this.commandNodes.forEach((btn) => {
      const command = buttons[Number(btn.dataset.cmd)];
      btn.addEventListener('click', () => {
        if (btn.classList.contains('disabled')) {
          this.toast(btn.dataset.reason || txt('Indisponible'), 'error');
          this.game.audio.play('error');
          return;
        }
        this.game.audio.play('click');
        command.action();
        this.refreshSelection(true);
      }, this.ecoute());
    });
  }

/** Grise en direct ce qui n'est plus payable — sans reconstruire le panneau,
   *  pour ne pas recréer les boutons sous le doigt du joueur. */
  refreshDisabledStates() {
    if (!this.commandNodes || this.commandNodes.length === 0) return;
    for (const btn of this.commandNodes) {
      const command = this.commandButtons[Number(btn.dataset.cmd)];
      if (!command || !command.check) continue;
      const state = command.check();
      btn.classList.toggle('disabled', !state.ok);
      if (state.reason) btn.dataset.reason = state.reason;
    }
  }

  // --- Menu de construction -------------------------------------------------

  /** Ne manque-t-il que des ressources pour le poser ? (Sinon il est à débloquer : un cadenas le dit.) */
  manqueDeRessources(def) { return this.raisonConstruction(def) === txt('Ressources insuffisantes'); }

  /** Pourquoi ce bâtiment ne peut pas être posé maintenant ('' s'il le peut). */
  raisonConstruction(def) {
    const player = this.world.players[this.world.humanIndex];
    if (def.requires && !this.world.buildings.some(
      (b) => b.playerIndex === player.index && b.type === def.requires && b.complete && !b.dead)) {
      return txt`Nécessite : ${nomDe(def.requires, this.game.civ)}`;
    }
    if (def.limit && this.world.buildings.filter(
      (b) => b.playerIndex === player.index && b.type === def.id && !b.dead).length >= def.limit) {
      return txt('Nombre maximum atteint');
    }
    return canAfford(player.resources, def.cost) ? '' : txt('Ressources insuffisantes');
  }

  /** La partie continue menu ouvert : les cartes suivent les ressources, sans être recréées. */
  refreshBuildMenu() {
    for (const btn of el('build-list').querySelectorAll('[data-type]')) {
      const reason = this.raisonConstruction(BUILDING_TYPES[btn.dataset.type]);
      btn.classList.toggle('disabled', reason !== '');
      btn.dataset.reason = reason;
    }
  }

  openBuildMenu() {
    const player = this.world.players[this.world.humanIndex];
    const list = el('build-list');
    const available = Object.values(BUILDING_TYPES).filter((def) => (def.age || 0) <= player.age);
    // La vignette, c'est l'illustration du bâtiment dans le peuple du joueur ; à défaut, son pictogramme.
    list.innerHTML = available.map((def) => { const f = ficheDe(def.id, this.game.civ), image = imageBatiment(def.id, this.game.civ); return `<button class="build-card" data-type="${def.id}">
        <span class="bc-icon${image ? ' vignette' : ''}">${image ? `<img src="${image}" alt="" decoding="async">` : iconeSVG(def.icon, 26)}</span>
        <span class="bc-body">
          <span class="bc-name">${f.name}</span>
          <span class="bc-desc">${f.desc}</span>
        </span>
        <span class="bc-cost">${costLabel(def.cost)}</span>
      </button>`; }).join('');
    poserIconesDeCout(list);
    this.refreshBuildMenu();
    // Les cartes restent dans le DOM après la partie : l'écouteur part avec elle.
    list.querySelectorAll('[data-type]').forEach((btn) => {
      btn.addEventListener('click', () => {
        if (btn.classList.contains('disabled')) {
          this.toast(btn.dataset.reason || txt('Indisponible'), 'error');
          this.game.audio.play('error');
          return;
        }
        this.game.startBuildMode(btn.dataset.type);
      }, this.ecoute());
    });
    this.nodes.buildMenu.classList.remove('hidden');
  }

  closeBuildMenu() { this.nodes.buildMenu.classList.add('hidden'); }

  /** La consigne en cours, et la barre du rempart si elle va avec le tracé d'un mur (js/trace-rempart.js). */
  setBuildHint(text, trace = null) {
    this.montrerBarreRempart(trace);
    const hint = el('build-hint');
    hint.textContent = text || '';
    hint.classList.toggle('hidden', !text);
  }

  /**
   * La barre du rempart qu'on trace (js/trace-rempart.js) : défaire, renoncer,
   * et « Bâtir » avec le prix de la ligne. `null` la range.
   */
  montrerBarreRempart(trace) {
    const barre = el('barre-rempart');
    if (!barre) return;
    barre.classList.toggle('hidden', !trace);
    if (!trace) { this.prixDuRempart = null; return; }
    if (!barre.dataset.pret) {
      // (Les boutons restent les mêmes tant que la page vit : c'est la partie en cours qu'ils commandent.)
      barre.dataset.pret = 'oui';
      barre.innerHTML = `<button data-r="defaire" aria-label="${txt('Défaire')}">${iconeSVG('defaire', 22)}</button>
        <button data-r="annuler" aria-label="${txt('Annuler')}">${iconeSVG('annuler', 22)}</button>
        <button data-r="batir" class="principal">${iconeSVG('mur', 20)}<b></b><span class="cmd-cost"></span></button>`;
    }
    const agir = { defaire: () => this.game.buildMode?.trace?.defaire(), annuler: () => this.game.cancelBuild(), batir: () => this.game.batirRempart() };
    for (const b of barre.querySelectorAll('button')) b.onclick = () => { this.game.audio.play('click'); agir[b.dataset.r](); };
    const { total, payes, cout } = trace.bilan(), prix = `${total}|${payes}|${trace.vide}|${costLabel(cout)}`;
    if (prix === this.prixDuRempart) return;
    this.prixDuRempart = prix;
    const [defaire, , batir] = barre.querySelectorAll('button');
    defaire.disabled = trace.vide;
    batir.classList.toggle('disabled', payes === 0);
    batir.querySelector('b').textContent = total > 0 && payes < total ? txt`Bâtir ${payes} sur ${total}` : txt('Bâtir');
    batir.querySelector('.cmd-cost').innerHTML = costLabel(cout);
    poserIconesDeCout(batir);
  }

  /** Ce que le bas de l'écran couvre de la carte, en pixels. */
  hauteurDuBas() { return this.lastBottomHeight || 0; }

  // --- Notifications --------------------------------------------------------

  /** Où en sont les personnages (menu de pause) : rien à dire quand tout est là. */
  texteModeles3d() {
    const e = etatModeles3d();
    const texte = {
      chargement: txt('Des personnages finissent de se charger : ils restent un instant immobiles.'),
      // (Dans l'application, pas de chemin de fichier ni de code d'erreur sous les yeux du joueur : la console les garde.)
      absent: EN_MAGASIN
        ? txt('Des personnages n’ont pas pu se charger sur cet appareil : ils restent en image fixe.')
        : txt`Des personnages n’ont pas pu se charger sur cet appareil (${e.raison}) : ils restent en image fixe.`,
    }[e.etat];
    return texte ? `<p class="hint">${texte}</p>` : '';
  }

  /** La finesse réellement affichée : celle de l'écran, ou réduite (réglage, garde-fou de cadence). */
  texteFinesse() {
    const r = this.game.renderer;
    const ecran = Math.min(window.devicePixelRatio || 1, 3);
    const affichee = pixelsParPoint(r.dpr), pleine = decimal(ecran);
    if (r.dpr >= ecran) return txt`Affichée : ${affichee}, toute la finesse de cet écran.`;
    // `fige` dit seulement « on ne surveille plus » : il est vrai aussi pour le
    // réglage « Légère » et pour « ?dpr= ». La cause se lit donc d'abord ailleurs.
    // (Une phrase entière par cause : chacune se traduit d'un bloc.)
    if (r.dprForce) return txt`Affichée : ${affichee} au lieu de ${pleine} — imposée par « ?dpr= » dans l’adresse.`;
    if (this.game.finesse === 'legere') return txt`Affichée : ${affichee} au lieu de ${pleine} — c’est ton réglage « Légère ».`;
    if (r.cadence && r.cadence.fige) return txt`Affichée : ${affichee} au lieu de ${pleine} — réduite automatiquement, le jeu ralentissait.`;
    return txt`Affichée : ${affichee} au lieu de ${pleine}.`;
  }

  /**
   * Ce que le jeu mesure de lui-même, à lire sur le téléphone : la cadence des
   * dernières secondes de jeu, ce que pèsent en mémoire les images des troupes,
   * la finesse — et la dernière coupure relevée par le témoin (js/save.js).
   * Une mesure qui échoue ne doit pas empêcher le menu de s'ouvrir.
   */
  texteMesures() {
    try {
      const m = this.game.mesures();
      const cadence = m.ips ? txt`${Math.round(m.ips)} images par seconde` : txt('cadence pas encore mesurée');
      const mesures = txt`Mesures : ${cadence} · ${Math.round(m.mo)} Mo d’images de troupes (${m.troupes} ${accord(m.troupes, 'troupe')} en mémoire) · ${pixelsParPoint(m.dpr)}.`;
      const dernier = m.incidents[m.incidents.length - 1];
      if (!dernier) return mesures;
      const quand = new Date(dernier.h).toLocaleString(LOCALE, { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' });
      const titre = dernier.genre === 'rechargee' ? txt('Dernier rechargement en pleine partie') : txt('Dernière coupure relevée');
      const total = m.incidents.length > 1 ? txt` (${m.incidents.length} incidents en tout)` : '';
      return txt`${mesures} ${titre} : le ${quand}, ${resumeIncident(dernier)}${total}.`;
    } catch {
      return '';
    }
  }

  toast(message, kind = 'info', action = null) {
    // Message identique déjà affiché : on incrémente plutôt que d'empiler.
    const last = this.nodes.alerts.lastElementChild;
    if (last && last.dataset.message === message && !last.classList.contains('leaving')) {
      const count = Number(last.dataset.count || 1) + 1;
      last.dataset.count = count;
      last.innerHTML = `${message} <span class="toast-count">×${count}</span>`;
      return;
    }
    const node = document.createElement('div');
    node.className = `toast ${kind}`;
    node.dataset.message = message;
    node.textContent = message;
    // Un message qui mène quelque part (l'alerte d'attaque) : il se touche, et
    // reste affiché le temps qu'on y porte le doigt.
    if (action) {
      node.classList.add('touchable');
      node.setAttribute('role', 'button');
      node.addEventListener('click', () => { node.remove(); action(); }, this.ecoute());
    }
    this.nodes.alerts.appendChild(node);
    setTimeout(() => {
      node.classList.add('leaving');
      setTimeout(() => node.remove(), 400);
    }, action ? DUREE_REPERE * 1000 : 2600);
    while (this.nodes.alerts.children.length > 4) this.nodes.alerts.firstChild.remove();
  }

  // --- Fenêtres modales -----------------------------------------------------

  /**
   * Options d'un écouteur posé par l'interface : il part avec la partie (voir
   * Game.destroy). Un bouton détaché reste parfois tenu par le navigateur — le
   * dernier élément touché, par exemple « Rejouer » —, et son écouteur, avec
   * lui toute l'ancienne partie.
   */
  ecoute() { return { signal: this.game.ecouteurs?.signal }; }

  showModal(html, options = {}) {
    this.nodes.modal.innerHTML = `<div class="modal-card ${options.wide ? 'wide' : ''}${options.fin ? ' fin' : ''}">${html}</div>`;
    this.nodes.modal.classList.remove('hidden');
    return this.nodes.modal;
  }

  hideModal() { this.nodes.modal.classList.add('hidden'); this.nodes.modal.innerHTML = ''; }

  /** Par équipes : les trois consignes qu'on peut donner à son allié, d'un toucher. */
  showConsignes() {
    const allie = this.game.allieOrdinateur();
    if (!allie) return;
    const modal = this.showModal(`
      <h2>${txt('Votre allié')}</h2>
      <p class="hint">${txt('Il joue seul. Une consigne lui dit quoi faire de ses soldats, une fois ; ensuite il reprend sa conduite.')}</p>
      <div class="options">
        <button class="option" data-consigne="attaquer"><span class="option-name">${ic('attaquer')} ${txt('Attaque ici')}</span>
          <span class="option-desc">${txt`Touchez ensuite l'endroit sur la carte : ses soldats y marchent.`}</span></button>
        <button class="option" data-consigne="defendre"><span class="option-name">${ic('defensive')} ${txt('Défends-moi')}</span>
          <span class="option-desc">${txt`Ses soldats viennent tenir votre ${nomDe('towncenter', this.game.civ)} 3 minutes.`}</span></button>
        <button class="option" data-consigne="libre"><span class="option-name">${ic('ouvriers')} ${txt('À toi de voir')}</span>
          <span class="option-desc">${txt`Il rappelle ses soldats et fait comme il l'entend.`}</span></button>
      </div>
      <div class="modal-actions"><button class="btn" data-act="close">${txt('Fermer')}</button></div>`);
    modal.querySelectorAll('[data-consigne]').forEach((btn) => {
      btn.addEventListener('click', () => { this.hideModal(); this.game.consigner(btn.dataset.consigne); }, this.ecoute());
    });
    modal.querySelector('[data-act="close"]').addEventListener('click', () => this.hideModal(), this.ecoute());
  }

  /** Le menu de pause. `mot` : ce que le jeu a à dire de cette pause-là, en tête (js/main.js, reprendreApresCoupure). */
  showPause(mot = null) {
    const vitesses = GAME_SPEEDS.map((sp) => `
      <button class="option compact ${sp.id === this.game.speedId ? 'active' : ''}" data-speed="${sp.id}">
        <span class="option-name">${sp.name}</span>
        <span class="option-desc">${sp.short}</span>
      </button>`).join('');
    const finesses = [
      { id: 'fine', nom: txt('Fine'), desc: txt('Tous les pixels de l’écran') },
      { id: 'legere', nom: txt('Légère'), desc: txt('Si le jeu rame ou chauffe') },
    ].map((f) => `
      <button class="option compact ${f.id === this.game.finesse ? 'active' : ''}" data-finesse="${f.id}">
        <span class="option-name">${f.nom}</span>
        <span class="option-desc">${f.desc}</span>
      </button>`).join('');
    const musiques = [
      { id: 'oui', nom: txt('Oui'), desc: txt('Elle change quand un combat commence') },
      { id: 'non', nom: txt('Non'), desc: txt('Les bruitages seuls') },
    ].map((m) => `
      <button class="option compact ${(m.id === 'oui') === this.game.musique.voulue ? 'active' : ''}" data-musique="${m.id}">
        <span class="option-name">${m.nom}</span>
        <span class="option-desc">${m.desc}</span>
      </button>`).join('');
    const modal = this.showModal(`
      <h2>${this.game.enLigne ? txt('Menu') : txt('Partie en pause')}</h2>
      ${mot ? `<p class="hint mot-de-pause"><b>${mot}</b></p>` : ''}
      ${this.world.scenario ? `<p class="hint pause-buts"><b>${this.world.mode.name}</b> ${butsDe(this.world.scenario.def, this.world.players[this.world.humanIndex].civ).map((but) => `<span>${iconeSVG('etoile', 13, 'inline')} ${but}</span>`).join('')}</p>` : ''}
      ${this.game.enLigne ? `<p class="hint">${txt('Entre joueurs, la partie continue pendant ce temps.')}</p>` : `<p class="hint">${EN_MAGASIN ? txt('La partie est sauvegardée : vous pouvez quitter le jeu et la reprendre plus tard.') : txt`La partie est sauvegardée : vous pouvez fermer l'onglet et la reprendre plus tard.`}</p>
      <h3 class="modal-sub">${txt('Vitesse de jeu')}</h3>
      <div class="options row">${vitesses}</div>`}
      ${this.texteModeles3d()}
      <h3 class="modal-sub">${txt('Finesse de l’image')}</h3>
      <div class="options row">${finesses}</div>
      <p class="hint" data-role="finesse-reelle">${this.texteFinesse()}</p>
      ${EN_MAGASIN ? '' : `<p class="hint" data-role="mesures">${this.texteMesures()}</p>`}
      <h3 class="modal-sub">${txt('Musique')}</h3>
      <div class="options row">${musiques}</div>
      <div class="modal-actions">
        <button class="btn primary" data-act="resume">${txt('Reprendre')}</button>
        <button class="btn" data-act="help">${txt('Comment jouer')}</button>
        <button class="btn" data-act="credits">${txt('Crédits')}</button>
        <button class="btn" data-ecran="confidentialite">${txt('Confidentialité')}</button>
        ${this.world.bacASable ? `<button class="btn" data-act="quitter">${txt('Quitter le bac à sable')}</button>`
    : `<button class="btn danger" data-act="resign">${txt('Abandonner')}</button>`}
      </div>`);
    modal.querySelectorAll('[data-speed]').forEach((btn) => {
      btn.addEventListener('click', () => {
        this.game.setSpeed(btn.dataset.speed);
        modal.querySelectorAll('[data-speed]').forEach((b) => b.classList.toggle('active', b === btn));
      }, this.ecoute());
    });
    modal.querySelectorAll('[data-finesse]').forEach((btn) => {
      btn.addEventListener('click', () => {
        this.game.setFinesse(btn.dataset.finesse);
        modal.querySelectorAll('[data-finesse]').forEach((b) => b.classList.toggle('active', b === btn));
        modal.querySelector('[data-role="finesse-reelle"]').textContent = this.texteFinesse();
        const mesures = modal.querySelector('[data-role="mesures"]');
        if (mesures) mesures.textContent = this.texteMesures();
      }, this.ecoute());
    });
    modal.querySelectorAll('[data-musique]').forEach((btn) => {
      btn.addEventListener('click', () => {
        this.game.musique.vouloir(btn.dataset.musique === 'oui');
        modal.querySelectorAll('[data-musique]').forEach((b) => b.classList.toggle('active', b === btn));
      }, this.ecoute());
    });
    modal.querySelector('[data-act="resume"]').addEventListener('click', () => this.game.togglePause(), this.ecoute());
    modal.querySelector('[data-act="help"]').addEventListener('click', () => this.showHelp(), this.ecoute());
    modal.querySelector('[data-act="credits"]').addEventListener('click', () => this.showCredits(), this.ecoute());
    modal.querySelector('[data-act="resign"]')?.addEventListener('click', (e) => {
      // (Entre joueurs, abandonner ne se rattrape pas : deux touchers.)
      const b = e.currentTarget;
      if (this.game.enLigne && !b.dataset.arme) { b.dataset.arme = '1'; b.textContent = txt('Toucher encore : abandonner'); return; }
      this.game.resign();
    }, this.ecoute());
    // (Rien ne s'y perd : le bac à sable dort à l'accueil, comme toute partie que l'on quitte.)
    modal.querySelector('[data-act="quitter"]')?.addEventListener('click', () => this.game.quitToMenu(), this.ecoute());
  }

  showHelp() {
    const civAdverse = this.world.adversaire(this.world.humanIndex).civ;
    // (Ce qui fait jouer son peuple autrement : sa devise et ses traits.)
    const peuple = CIVILISATIONS[civDe(this.game.civ)];
    // Les bâtiments militaires : tout ce qui forme des troupes, hors Centre-Ville (voir World.checkVictory).
    const militaires = Object.values(BUILDING_TYPES)
      .filter((b) => estMilitaire(b) && b.id !== 'towncenter').map((b) => nomDe(b.id, civAdverse)).join(', ');
    const modal = this.showModal(`
      <h2>${txt('Comment jouer')}</h2>
      <ul class="help">
        <li>${txt`<b>Glisser</b> : déplacer la vue · <b>pincer</b> : zoomer`}</li>
        <li>${txt`<b>Toucher</b> une unité : la sélectionner · <b>double tap</b> : toutes les unités du même type visibles`}</li>
        <li>${txt`<b>Appui long puis glisser</b> : sélection rectangulaire`}</li>
        <li>${txt`<b>${ic('aggressive')} Armée</b>, au bout de la barre des ouvriers : un toucher prend tous vos soldats, où qu'ils soient ; un second amène la vue sur eux. La <b>${ic('fermer')} croix</b> du panneau lâche la sélection`}</li>
        <li>${txt`<b>« Vous êtes attaqué ! »</b> : touchez le message pour aller voir ; l'endroit pulse en rouge sur la mini-carte`}</li>
        <li>${txt`Avec une sélection, <b>toucher</b> le sol, un arbre, une mine ou un ennemi donne l'ordre correspondant. Un appui au sol se suit jusqu'au bout, même en plein combat : c'est le geste pour replier vos troupes. Attaqués en chemin, vos soldats se défendent, puis repartent`}</li>
        <li>${txt`<b>${ic('chantier')} Bâtir</b>, dans la barre du bas : tirez un bâtiment sur le terrain et levez le doigt là où le poser ; les ${this.game.ouvrier(2)} les plus proches y vont. Un appui long sur une vignette dit à quoi elle sert`}</li>
        <li>${txt`<b>${ic('ouvriers')} Ouvriers</b>, dans la barre du bas : partagez-les en pourcentage entre nourriture, bois et or. Les nouveaux prennent leur poste d'eux-mêmes ; vos ordres au doigt passent avant`}</li>
        <li>${txt`<b>Groupes</b> : avec des soldats en main, touchez le <b>+</b> à droite de l'écran pour les garder ensemble. Un toucher les reprend, un second va les voir ; un appui long remplace le groupe, ou le défait`}</li>
        <li>${txt`<b>Réparer</b> : des ${this.game.ouvrier(2)} sélectionnés, touchez un de vos bâtiments abîmés. <b>Soigner</b> : sélectionnez votre ${nomDe('priest', this.game.civ)}, puis touchez un allié blessé. (Double tap pour sélectionner à la place.)`}</li>
        <li>${txt`<b>${ic('chantier')} Construire</b> : choisissez un bâtiment, puis touchez l'emplacement. Les ${this.game.ouvrier(2)} sélectionnés s'y mettent <b>tous</b> — à plusieurs, ça va bien plus vite. Enchaînez les poses : elles se mettent <b>en file</b> et l'ouvrier passe à la suivante en terminant`}</li>
        <li>${txt`<b>Affecter quelqu'un à un chantier</b> : touchez un ${this.game.ouvrier()}, puis touchez le chantier — le même geste que pour l'envoyer au bois ou à la nourriture. La ligne <b>${ic('chantier')} Chantiers</b> de la barre <b>${ic('ouvriers')} Ouvriers</b> fait pareil avec ses <b>+ / −</b>, et un chantier sélectionné a son bouton <b>${ic('ouvriers')} +1 ouvrier</b>. (Double tap sur un chantier pour le sélectionner sans y envoyer personne.)`}</li>
        <li>${txt`Les ${this.game.ouvrier(2)} récoltent ${ic('food')} nourriture, ${ic('wood')} bois et ${ic('gold')} or ; il faut des <b>maisons</b> pour agrandir la population`}</li>
        <li>${txt`<b>${ic('port')} La mer</b> : un port se pose sur une rive, au bord d’une grande eau. Il construit les bateaux : envoyez un bateau de pêche sur un banc de poissons, il rapporte sa pêche au port tout seul. Les navires de guerre tirent aussi sur ce qui est près du rivage, et se réparent à côté du port`}</li>
        <li>${txt`<b>${ic('garrison')} Débarquer</b> : la trirème et le grand navire portent vos troupes. Sélectionnez-les, touchez le navire : il vient les prendre à la rive. Tous montés, touchez la terre où les poser (un double tap reprend le navire en main). Coulé, il emporte tout son monde`}</li>
        <li>${txt`<b>Attitudes</b> (unité sélectionnée) : ${ic('aggressive')} agressif poursuit loin, ${ic('defensive')} défensif revient à son poste, ${ic('standGround')} position tenue ne bouge pas, ${ic('passive')} sans attaque ignore l'ennemi`}</li>
        <li>${txt`<b>Garnison</b> : des soldats sélectionnés s'abritent d'un appui sur une tour ; dans votre ${nomDe('towncenter', this.game.civ)}, et pour vos ${this.game.ouvrier(2)}, c'est le bouton <b>${ic('garrison')} Abriter</b> puis l'abri. Les occupants s'y soignent et chacun ajoute une flèche. La <b>${ic('cloche')} cloche</b> n'appelle que vos ${this.game.ouvrier(2)}, tous d'un coup, jamais l'armée ; un second coup renvoie chacun à son poste`}</li>
        <li>${txt`<b>C'est vous qui affectez vos ouvriers</b> : quand un gisement s'épuise, le ${this.game.ouvrier()} rapporte son chargement puis attend vos ordres. La barre <b>${ic('ouvriers')} Ouvriers</b> montre qui fait quoi et permet de réaffecter d'un doigt`}</li>
        <li>${txt`Passez les <b>âges</b> depuis le ${nomDe('towncenter', this.game.civ)} pour débloquer de nouvelles unités`}</li>
        <li>${txt`<b>${peuple.name}</b> : ${peuple.devise} ${peuple.traits.join(' ')}`}</li>
        <li>${txt`<b>Vitesse de jeu</b> : réglable ici même (Tranquille à Blitz ×2) — et depuis l'écran d'accueil`}</li>
        ${EN_MAGASIN
          ? `<li>${txt`<b>La partie se sauvegarde toute seule</b> toutes les 30 s et dès que vous quittez le jeu : vous la retrouverez sur l'écran d'accueil, bouton <b>Reprendre</b>`}</li>`
          : `<li>${txt`<b>La partie se sauvegarde toute seule</b> toutes les 30 s et dès que vous quittez l'onglet : vous la retrouverez sur l'écran d'accueil, bouton <b>Reprendre</b>`}</li>`}
        <li>${txt`<b>Objectif</b> : ne laisser à l'adversaire ni ${nomDe('towncenter', civAdverse)} ni bâtiment militaire (${militaires}), achevé ou en chantier — inutile de raser la dernière ferme. En ${ic('barracks')} Escarmouche, en ${ic('modeExpress')} Express et en ${ic('ralliement')} Prise de positions, son dernier ${nomDe('towncenter', civAdverse)} suffit ; sinon, au bout du temps, le meilleur score l'emporte`}</li>
        ${this.world.positions.length ? `<li>${txt`<b>${ic('ralliement')} Positions</b> : ${this.world.positions.length} monuments sur la ligne du milieu, chacun dans son cercle. Tenez des <b>soldats</b> dans le cercle pendant ${this.world.mode.positions.prise} secondes, sans soldat adverse dedans, et la position est à vous — elle le reste même si vous partez, jusqu'à ce que l'adversaire la reprenne. Chaque position tenue rapporte <b>1 point toutes les ${this.world.mode.positions.pas} secondes</b> ; le premier à <b>${this.world.mode.positions.but} points</b> gagne. Les losanges en haut de l'écran et sur la mini-carte disent à qui elles sont`}</li>` : ''}
        ${this.world.mode.timeLimit && !this.world.positions.length ? `<li>${txt`<b>Score</b> ${ic('score')} : la moitié de ce que vous récoltez, le prix de vos troupes et bâtiments encore debout, et deux fois le prix de ce que vous abattez. Il s'affiche en haut, à côté du chrono : le vôtre, puis celui de l'adversaire`}</li>` : ''}
      </ul>
      <div class="modal-actions"><button class="btn primary" data-act="close">${txt`J'ai compris`}</button></div>`, { wide: true });
    modal.querySelector('[data-act="close"]').addEventListener('click', () => {
      if (this.game.paused) this.showPause(); else this.hideModal();
    }, this.ecoute());
  }

  /**
   * Crédits. La licence des icônes (CC BY 3.0) exige que leurs auteurs soient
   * cités et que la mention soit accessible depuis un menu : c'est ici.
   */
  showCredits() {
    const l = ICONES_LICENCE;
    // Un lien est du balisage : la phrase à traduire n'en garde que la place. (Les
    // retours à la ligne des phrases longues font partie de leur clé de traduction.)
    const lien = (adresse, texte) => `<a href="${adresse}" target="_blank" rel="noopener">${texte}</a>`;
    const modal = this.showModal(`
      <h2>${txt('Crédits')}</h2>
      <ul class="help">
        <li>${txt`<b>Icônes</b> — ${lien(l.url, l.source)},
          sous licence ${lien(l.licenceUrl, l.licence)}.`}
          <small class="credits-auteurs">${l.auteurs.join(' · ')}</small></li>
        <li>${txt`<b>Images</b> (bâtiments, arbres, paysages, affiches, cadres, coffres, icônes d'objets, emblèmes) — modelées et rendues pour le jeu par son auteur, avec les mêmes modèles que la partie.`}</li>
        <li>${txt`<b>Personnages, montures, engins, bêtes et navires</b> de tous les peuples — modelés, habillés et animés pour le jeu par son auteur, avec ${lien('https://www.blender.org', 'Blender')} ; icônes du trident, de l'Hydre et du Temple dessinées pour le jeu.`}</li>
        <li>${txt`<b>Vue à 360°</b> — dessinée avec ${lien('https://threejs.org', 'three.js')}, sous licence MIT.`}</li>
        <li>${txt`<b>Bruitages</b> — paquets audio de ${lien('https://kenney.nl', 'Kenney')}, domaine public (CC0).`}</li>
        <li>${txt`<b>Musique</b> — « Minstrel Dance » et « Harvest Season » de RandomMind, « Determined Pursuit » d'Emma_MA,
          publiés sur ${lien('https://opengameart.org', 'OpenGameArt')}, domaine public (CC0).`}</li>
        <li>${txt`<b>Caractères</b> — « Cinzel » de The Cinzel Project Authors et « Alegreya Sans » de The Alegreya Sans Project Authors,
          sous licence ${lien('https://openfontlicense.org', 'SIL Open Font License 1.1')}.`}</li>
        <li>${txt`<b>Jeu</b> — inspiré des classiques de la stratégie en temps réel, sans en
          reprendre aucun contenu.`}</li>
      </ul>
      <div class="modal-actions"><button class="btn primary" data-act="close">${txt('Fermer')}</button></div>`,
      { wide: true });
    modal.querySelector('[data-act="close"]').addEventListener('click', () => {
      if (this.game.paused) this.showPause(); else this.hideModal();
    }, this.ecoute());
  }

  /**
   * Mission d'histoire : la consigne de l'étape, et où l'on en est quand cela se compte. Le but change d'une étape à
   * l'autre : le compteur du cartouche et la vie du monstre suivent. Ce qui est dessous descend de sa hauteur.
   */
  majObjectif(a) {
    const n = this.nodes.objectif, c = a.objectif.compte;
    this.setText('objectif', n.children[1], a.objectif.texte);
    const compte = !c ? '' : c.sur ? `${c.fait}/${c.sur}` : c.dans !== undefined ? formatTime(c.dans) : `${c.reste}`;
    this.setText('objectifCompte', n.children[2], compte);
    if (this.nodes.scenarioBox) this.nodes.scenarioBox.classList.toggle('hidden', !(a.vagues || a.recolte || a.camp));
    if (this.nodes.chefBox) this.nodes.chefBox.classList.toggle('hidden', !a.chef);
    const h = n.offsetHeight;
    if (h !== this.hauteurObjectif && h) { this.hauteurObjectif = h; document.getElementById('hud').style.setProperty('--objectif', `${h + 6}px`); }
  }

  /** L'étape suivante commence : la consigne neuve attire l'œil. */
  neufObjectif() {
    const n = this.nodes.objectif;
    if (!n) return;
    n.classList.remove('neuf');
    void n.offsetWidth;   // (sans cela, l'animation ne repart pas)
    n.classList.add('neuf');
  }

  /** Une mission d'histoire : réussie, ou ce qui l'a fait échouer. */
  finDeMission(scenario, raison, duree, result) {
    if (result.victory) return txt`Mission accomplie, en ${duree}`;
    if (result.resigned) return txt`Vous avez abandonné après ${duree}`;
    const heros = scenario.def.heros ? txt(scenario.def.heros.nom) : '';
    return raison === 'heros' ? txt`${heros} est à terre, après ${duree}`
      : raison === 'garde' ? txt`Ce qu’il fallait protéger est tombé, après ${duree}`
        : raison === 'convoi' ? txt`Le convoi est perdu, après ${duree}`
          : raison === 'temps' ? txt`Temps écoulé, après ${duree}`
            : txt`Ton bâtiment principal est tombé après ${duree}`;
  }

  /** Pourquoi la partie s'arrête, en une phrase : la conquête n'attend plus la dernière ferme, autant dire ce qui a tranché. */
  raisonDeFin(result) {
    const duree = formatTime(result.time);
    // Scénario qui a son but à lui : ce qui a tranché — les vagues tenues, le monstre abattu, le bâtiment principal tombé.
    const scenario = this.world.scenario;
    if (scenario && scenario.juge) {
      const a = scenario.affichage(), raison = result.scenario ? result.scenario.raison : '';
      if (scenario.def.etapes) return this.finDeMission(scenario, raison, duree, result);
      if (raison === 'tenu') return txt`Les ${a.vagues} vagues sont repoussées, en ${duree}`;
      if (raison === 'abattu') return txt`Monstre abattu en ${duree} : ${a.chef.nom}`;
      if (raison === 'recolte') return txt`Greniers pleins en ${duree} : ${formatNumber(a.recolte.but)} de nourriture`;
      if (raison === 'rase') return txt`Le camp est rasé, en ${duree}`;
      if (raison === 'temps' && a.recolte) return txt`Temps écoulé : ${formatNumber(a.recolte.fait)} de nourriture sur ${formatNumber(a.recolte.but)}`;
      if (raison === 'temps' && a.camp) return txt`Temps écoulé : le camp tient encore, avec ${a.camp.reste} de ses ${a.camp.total} bâtiments`;
      if (raison === 'temps') return txt`Temps écoulé : ${a.chef.nom} tient encore, avec ${formatNumber(a.chef.vie)} points de vie`;
      if (a.vagues) return result.resigned ? txt`Abandon à la vague ${a.vague} sur ${a.vagues}, après ${duree}` : txt`Ton bâtiment principal est tombé à la vague ${a.vague} sur ${a.vagues}`;
      return result.resigned ? txt`Vous avez abandonné après ${duree}` : txt`Ton bâtiment principal est tombé après ${duree}`;
    }
    // (Prise de positions : le but atteint, ou les points au bout du temps.)
    if (result.positions) {
      const but = this.world.mode.positions.but;
      return result.winner === -1 ? txt`Les deux camps atteignent ${but} points ensemble, en ${duree}`
        : result.victory ? txt`Vous tenez les positions : ${but} points atteints en ${duree}`
          : txt`L’adversaire a tenu les positions : ${but} points atteints en ${duree}`;
    }
    if (result.timeUp && this.world.positions.length) return txt`Temps écoulé après ${duree} — les points des positions départagent`;
    if (result.timeUp && this.world.parEquipes) return txt`Temps écoulé après ${duree} — la somme des scores de chaque équipe départage`;
    if (result.timeUp) return txt`Temps écoulé après ${duree} — le score départage`;
    if (result.resigned && result.victory) return txt`L’adversaire a abandonné après ${duree}`;
    if (result.resigned) return txt`Vous avez abandonné après ${duree}`;
    if (result.winner === -1) return txt`Durée de la partie : ${duree}`;
    const moi = this.world.humanIndex;
    // (Par équipes : une équipe est battue quand ses deux bâtiments principaux sont tombés.)
    if (this.world.parEquipes) {
      return result.victory ? txt`Les deux bâtiments principaux adverses sont tombés en ${duree}`
        : txt`Votre équipe n’a plus de bâtiment principal — durée de la partie : ${duree}`;
    }
    const centre = ficheDe('towncenter', this.world.players[result.victory ? this.world.adversaire(moi).index : moi].civ);
    if (this.world.mode.victory === 'towncenter') {
      // (Une phrase entière par issue ; l'article et l'accord français restent des trous, qu'une autre langue laisse de côté.)
      const accorde = centre.fem ? 'e' : '';
      return result.victory
        ? txt`${centre.fem ? 'La' : 'Le'} ${centre.name} adverse est tombé${accorde} en ${duree}`
        : txt`Votre ${centre.name} est tombé${accorde} — durée de la partie : ${duree}`;
    }
    return result.victory
      ? txt`L’adversaire n’a plus ni ${centre.name} ni bâtiment militaire — durée de la partie : ${duree}`
      : txt`Vous n’avez plus ni ${centre.name} ni bâtiment militaire — durée de la partie : ${duree}`;
  }

  /**
   * Ce que la partie change au palmarès (voir inscrireAuPalmares, save.js) :
   * un record battu s'annonce, avec le précédent ; sinon on rappelle celui qui
   * tient, puis le compte des victoires et des défaites dans ce format.
   */
  textePalmares(palmares, exact) {
    if (!palmares) return '';
    const { ligne, temps, score } = palmares;
    const lignes = [];
    if (temps && temps.record) {
      lignes.push(`<p class="record">${temps.ancien
        ? txt`<b>Nouveau record !</b> Victoire en ${formatTime(temps.valeur)} — le précédent était de ${formatTime(temps.ancien)}`
        : txt`<b>Premier temps au palmarès :</b> victoire en ${formatTime(temps.valeur)}`}</p>`);
    } else if (temps) lignes.push(`<p>${txt`Meilleur temps à battre : ${formatTime(temps.ancien)}`}</p>`);
    if (score && score.record) {
      lignes.push(`<p class="record">${score.ancien
        ? txt`<b>Nouveau record !</b> ${exact(score.valeur)} points — le précédent était de ${exact(score.ancien)}`
        : txt`<b>Premier score au palmarès :</b> ${exact(score.valeur)} points`}</p>`);
    } else if (score && score.ancien) lignes.push(`<p>${txt`Meilleur score à battre : ${exact(score.ancien)} points`}</p>`);
    lignes.push(`<p>${txt`${this.world.mode.name} · ${this.world.difficulty.name} : ${ligne.victoires} ${accord(ligne.victoires, 'victoire')}, ${ligne.defaites} ${accord(ligne.defaites, 'défaite')}`}</p>`);
    return `<div class="fin-palmares">${lignes.join('')}</div>`;
  }

  showGameOver(result, palmares = null, progression = '') {
    const player = this.world.players[this.world.humanIndex];
    const enemy = this.world.adversaire(this.world.humanIndex);
    const egalite = result.winner === -1;
    const title = egalite ? txt('Égalité') : (result.victory ? txt('Victoire !') : txt('Défaite'));
    // Chiffres exacts : arrondis (« 4,0k » contre « 4,0k »), un score serré
    // départagé au temps écoulé ne se lisait plus.
    const exact = (n) => Math.floor(n).toLocaleString(LOCALE);
    // D'où vient le score, part par part (formats chronométrés : voir World.detailScore).
    // (Une part que ce format ne compte pas ne s'affiche pas.)
    const part = (cle, libelle) => (result.detail && result.detail[player.index][cle] !== undefined ? `<tr><td>${libelle}</td>
          <td>${exact(result.detail[player.index][cle])}</td><td>${exact(result.detail[enemy.index][cle])}</td></tr>` : '');
    // Par équipes : une colonne par place, à sa couleur, et la somme de chaque bord.
    const tableDesEquipes = () => {
      const js = this.world.players, sommes = result.scoresEquipes;
      const tete = js.map((p) => `<th style="color:${encreDeCamp(p.color)}">${p.index === player.index ? txt('Vous') : p.name.replace(txt('Adversaire'), txt('Adv.'))}</th>`).join('');
      const ligne = (libelle, f) => `<tr><td>${libelle}</td>${js.map((p) => `<td>${f(p)}</td>`).join('')}</tr>`;
      return `
      <table class="scores equipes">
        <tr><th></th>${tete}</tr>
        ${ligne(txt('Bâtiment principal'), (p) => (p.defeated ? txt('tombé') : txt('debout')))}
        ${ligne(txt('Unités formées'), (p) => p.stats.trained)}
        ${ligne(txt('Unités perdues'), (p) => p.stats.lost)}
        ${result.scores ? ligne(txt('Score'), (p) => exact(result.scores[p.index])) : ''}
        ${sommes ? `<tr class="total"><td><b>${txt('Par équipe')}</b></td><td colspan="2"><b>${exact(sommes[js[0].equipe])}</b></td><td colspan="2"><b>${exact(sommes[js[js.length - 1].equipe])}</b></td></tr>` : ''}
      </table>
      ${result.scores ? `<p class="fin-note">${txt('Au bout du temps, la somme des scores de chaque équipe départage.')}</p>` : ''}`;
    };
    // Scénario contre des vagues : personne ne bâtit en face, le tableau ne compte que le joueur.
    const seul = this.world.scenario && this.world.scenario.def.adversaire === 'aucun';
    const tableDuScenario = () => `
      <table class="scores">
        <tr><td>${txt('Durée')}</td><td>${formatTime(result.time)}</td></tr>
        <tr><td>${txt('Unités formées')}</td><td>${player.stats.trained}</td></tr>
        <tr><td>${txt('Unités perdues')}</td><td>${player.stats.lost}</td></tr>
        <tr><td>${txt('Ennemis abattus')}</td><td>${player.stats.killed}</td></tr>
        <tr><td>${txt('Bâtiments construits')}</td><td>${player.stats.built}</td></tr>
      </table>`;
    const summary = seul ? tableDuScenario() : this.world.parEquipes ? tableDesEquipes() : `
      <table class="scores">
        <tr><th></th><th>${txt('Vous')}</th><th>${this.game.enLigne ? enemy.name : txt('Adversaire')}</th></tr>
        <tr><td>${txt('Ressources récoltées')}</td>
            <td>${exact(this.total(player))}</td><td>${exact(this.total(enemy))}</td></tr>
        <tr><td>${txt('Unités formées')}</td><td>${player.stats.trained}</td><td>${enemy.stats.trained}</td></tr>
        <tr><td>${txt('Unités perdues')}</td><td>${player.stats.lost}</td><td>${enemy.stats.lost}</td></tr>
        <tr><td>${txt('Bâtiments construits')}</td><td>${player.stats.built}</td><td>${enemy.stats.built}</td></tr>
        <tr><td>${txt('Âge atteint')}</td><td>${AGES[player.age].name}</td><td>${AGES[enemy.age].name}</td></tr>
        ${part('recolte', txt('Points de récolte'))}
        ${part('debout', txt('Troupes et bâtiments debout'))}
        ${part('abattu', txt('Ennemis abattus'))}
        ${part('positions', txt('Points des positions'))}
        ${result.scores ? `<tr class="total"><td><b>${txt('Score final')}</b></td>
          <td><b>${exact(result.scores[player.index])}</b></td>
          <td><b>${exact(result.scores[enemy.index])}</b></td></tr>` : ''}
      </table>
      ${result.detail && this.world.positions.length ? `<p class="fin-note">${txt`Score : un point toutes les ${this.world.mode.positions.pas} secondes par position tenue.`}</p>`
    : result.detail ? `<p class="fin-note">${txt('Score : la moitié des ressources récoltées, le prix de ce qui est encore debout, et deux fois le prix de ce qui a été abattu chez l’autre.')}</p>` : ''}`;
    // La capitale du joueur, telle que la carte la dessine : debout ou éteinte, pour les deux peuples.
    const image = illustrationDeFin(result, player.civ);
    const illustration = image
      ? `<img class="fin-illustration ${image.classe}" src="${image.src}" alt="" decoding="async">` : '';
    const modal = this.showModal(`
      ${illustration}
      <h2>${title}</h2>
      <p class="subtitle">${this.raisonDeFin(result)}</p>
      ${progression || ''}
      ${this.textePalmares(palmares, exact)}
      ${summary}
      <div class="modal-actions">
        <button class="btn primary" data-act="again">${this.game.enLigne ? txt('Revanche') : this.world.mode.timeLimit ? txt`Rejouer · ${Math.round(this.world.mode.timeLimit / 60)} min` : txt('Rejouer')}</button>
        <button class="btn" data-act="menu">${txt('Menu principal')}</button>
      </div>`, { wide: true, fin: true });   // « fin » : ces deux boutons restent à l'écran (voir la feuille de style)
    modal.querySelector('[data-act="again"]').addEventListener('click', () => this.game.restart(), this.ecoute());
    modal.querySelector('[data-act="menu"]').addEventListener('click', () => this.game.quitToMenu(), this.ecoute());
  }

  total(player) {
    const g = player.stats.gathered;
    return g.food + g.wood + g.gold;
  }
}
