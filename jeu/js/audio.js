// ---------------------------------------------------------------------------
// Sons du jeu. Des échantillons (assets/sons/*.mp4, de l'AAC ; tirés des paquets de
// Kenney, licence CC0 : voir assets/sons/SOURCES.md) joués par Web Audio. Tant
// qu'un échantillon n'est pas arrivé — première visite hors ligne, navigateur
// qui ne sait pas le décoder —, le son de synthèse d'origine sert de repli :
// le jeu ne dépend d'aucun fichier pour se faire entendre.
// ---------------------------------------------------------------------------

/**
 * Chaque son du jeu. `fichiers` : ses échantillons, l'un est tiré au hasard à
 * chaque fois ; `avec` : ceux qui le doublent, un instant après (un mur qui
 * tombe : le bois, puis la masse) ; `gain` : son volume ; `ecart` : le temps
 * minimal entre deux, en millisecondes (trente archers ne doivent pas
 * saturer) ; `hauteur` : de combien sa hauteur varie d'un coup à l'autre (dix
 * coups de hache identiques sonnent comme une machine).
 */
export const BANQUE = {
  click: { fichiers: ['clic-1', 'clic-2'], gain: 0.5 },
  select: { fichiers: ['selection-1', 'selection-2'], gain: 0.5 },
  order: { fichiers: ['ordre-1', 'ordre-2'], gain: 0.55 },
  place: { fichiers: ['pose-1', 'pose-2'], gain: 0.6 },
  built: { fichiers: ['construit-1'], gain: 0.6 },
  trained: { fichiers: ['formee-1'], gain: 0.4, ecart: 220 },
  melee: { fichiers: ['epee-1', 'epee-2', 'epee-3', 'epee-4', 'epee-5'], gain: 0.42, ecart: 110, hauteur: 0.08 },
  shoot: { fichiers: ['tir-1', 'tir-2'], gain: 0.5, ecart: 130, hauteur: 0.1 },
  destroyed: { fichiers: ['effondrement-1'], avec: ['effondrement-2'], gain: 0.8, ecart: 200 },
  death: { fichiers: ['chute-1', 'chute-2', 'chute-3'], gain: 0.45, ecart: 160, hauteur: 0.08 },
  alert: { fichiers: ['cloche-1', 'cloche-2'], gain: 0.7, ecart: 900 },
  age: { fichiers: ['age-1'], gain: 0.7 },
  victory: { fichiers: ['victoire-1'], gain: 0.8 },
  defeat: { fichiers: ['defaite-1'], gain: 0.8 },
  error: { fichiers: ['erreur-1'], gain: 0.45 },
  // Les gestes des ouvriers (voir Renderer.eclatsDeTravail) : discrets, ils font le fond sonore d'une cité.
  chop: { fichiers: ['hache-1', 'hache-2', 'hache-3'], gain: 0.3, ecart: 240, hauteur: 0.1 },
  mine: { fichiers: ['pioche-1', 'pioche-2', 'pioche-3', 'pioche-4'], gain: 0.28, ecart: 300, hauteur: 0.08 },
  pick: { fichiers: ['cueillette-1', 'cueillette-2'], gain: 0.3, ecart: 420, hauteur: 0.1 },
  hammer: { fichiers: ['marteau-1', 'marteau-2', 'marteau-3'], gain: 0.3, ecart: 230, hauteur: 0.1 },
};

/** Les sons de la magie, et l'arbre qu'on abat, n'ont pas d'échantillon : toujours de synthèse, et pas plus d'un par intervalle (ms). */
export const ECART_DES_SORTS = { sort: 140, soin: 420, craque: 500, tombe: 350, maree: 400, cor: 400, midi: 400, etoiles: 120, portail: 400, gel: 400, levee: 400, petales: 400, jungle: 400, releve: 260 };

/** Le chemin d'un échantillon. */
export const cheminDuSon = (nom) => `assets/sons/${nom}.mp4`;

/**
 * Une réponse dont on peut lire les octets. Dans l'application iOS, Capacitor
 * sert les fichiers .mp4 (sons, musique, voix) par une réponse qui n'est pas
 * HTTP : WebKit la rend avec le statut 0, `ok` faux, alors qu'elle porte bien
 * le fichier. Une réponse opaque (statut 0 aussi) reste refusée.
 */
export const reponseLisible = (r) => !!r && (r.ok || (r.status === 0 && r.type !== 'opaque' && r.type !== 'opaqueredirect' && r.type !== 'error'));

/** `resume()` et `suspend()` rendent une promesse : son refus ne doit pas remonter en erreur. */
const sansRefus = (p) => { if (p && typeof p.catch === 'function') p.catch(() => { /* le prochain geste réessaiera */ }); };

/** Tous les échantillons que la banque demande, une fois chacun. */
export function fichiersDeLaBanque() {
  return [...new Set(Object.values(BANQUE).flatMap((s) => [...s.fichiers, ...(s.avec || [])]))];
}

const VOLUME_SYNTHESE = 0.35;   // les ondes de synthèse sont pleines : elles passent par un volume à part
const VOIX_MAX = 14;            // au-delà, un son de plus n'ajoute que de la bouillie
const FOND_SOUS_LA_VOIX = 0.3;  // le volume de la musique pendant qu'une phrase est dite

export class AudioEngine {
  constructor() {
    this.ctx = null;
    this.enabled = true;
    this.lastPlayed = new Map();
    this.tampons = new Map();   // nom d'échantillon → AudioBuffer décodé
    this.voix = 0;              // échantillons en train de jouer
    this.demandes = false;      // le chargement des échantillons a été lancé
    this.apresReprise = null;   // rappelé à chaque reprise du contexte
    this.phrases = new Map();   // chemin d'une phrase dite → la promesse de son AudioBuffer
    this.parole = null;         // la phrase en train d'être dite
    this.tourDeParole = 0;      // change à chaque phrase demandée : une phrase en retard ne coupe pas la suivante
  }

  /** À appeler depuis un geste utilisateur (politique autoplay des navigateurs). */
  resume() {
    if (!this.ctx) {
      const Ctx = window.AudioContext || window.webkitAudioContext;
      if (!Ctx) { this.enabled = false; return; }
      this.ctx = new Ctx();
      this.sortie = this.ctx.createGain();          // l'interrupteur du son
      this.sortie.gain.value = this.enabled ? 1 : 0;
      this.sortie.connect(this.ctx.destination);
      this.fond = this.ctx.createGain();            // la musique passe par ici : elle s'efface sous une voix (voir dire)
      this.fond.connect(this.sortie);
      this.master = this.ctx.createGain();          // la synthèse
      this.master.gain.value = VOLUME_SYNTHESE;
      this.master.connect(this.sortie);
    }
    // (« interrupted » : l'iPhone, au retour d'un appel ou d'une autre application.)
    if (this.ctx.state !== 'running') { try { sansRefus(this.ctx.resume()); } catch { /* le prochain geste réessaiera */ } }
    this.charger();
    if (this.apresReprise) this.apresReprise();   // la musique s'accorde (js/musique.js)
  }

  /** La page passe à l'arrière-plan : plus un son, musique comprise, jusqu'au retour. */
  suspendre() {
    if (this.ctx && this.ctx.state === 'running') { try { sansRefus(this.ctx.suspend()); } catch { /* sans gravité */ } }
  }

  setEnabled(on) {
    this.enabled = on;
    if (this.sortie) this.sortie.gain.value = on ? 1 : 0;
  }

  /**
   * Va chercher et décode les échantillons, une fois, sans rien bloquer : un
   * fichier qui manque ou ne se décode pas laisse simplement sa place au son
   * de synthèse.
   */
  charger() {
    if (this.demandes || !this.ctx || typeof fetch !== 'function') return;
    this.demandes = true;
    for (const nom of fichiersDeLaBanque()) {
      fetch(cheminDuSon(nom))
        .then((r) => (reponseLisible(r) ? r.arrayBuffer() : Promise.reject(new Error(String(r.status)))))
        // (Forme à rappels : les Safari d'avant 14.5 ne rendent pas de promesse.)
        .then((octets) => new Promise((oui, non) => { this.ctx.decodeAudioData(octets, oui, non); }))
        .then((tampon) => { this.tampons.set(nom, tampon); })
        .catch(() => { /* repli sur la synthèse */ });
    }
  }

  /** Limite les répétitions : 30 archers qui tirent ne doivent pas saturer. */
  throttle(name, ms) {
    const now = performance.now();
    const last = this.lastPlayed.get(name) || 0;
    if (now - last < ms) return false;
    this.lastPlayed.set(name, now);
    return true;
  }

  /** Joue un échantillon décodé. */
  lancer(nom, gain, hauteur = 0, retard = 0) {
    if (this.voix >= VOIX_MAX) return;
    const source = this.ctx.createBufferSource();
    source.buffer = this.tampons.get(nom);
    if (hauteur) source.playbackRate.value = 1 + (Math.random() * 2 - 1) * hauteur;
    const volume = this.ctx.createGain();
    volume.gain.value = gain;
    source.connect(volume).connect(this.sortie);
    this.voix++;
    source.onended = () => { this.voix--; };
    source.start(this.ctx.currentTime + retard);
  }

  /** Joue l'un des échantillons de ce son ; false si aucun n'est encore là. */
  echantillon(son) {
    const prets = son.fichiers.filter((f) => this.tampons.has(f));
    if (!prets.length) return false;
    this.lancer(prets[Math.floor(Math.random() * prets.length)], son.gain, son.hauteur);
    for (const f of son.avec || []) if (this.tampons.has(f)) this.lancer(f, son.gain, 0, 0.05);
    return true;
  }

  tone({ freq = 440, type = 'sine', duration = 0.15, gain = 0.3, slide = 0, delay = 0 }) {
    if (!this.enabled || !this.ctx) return;
    const t0 = this.ctx.currentTime + delay;
    const osc = this.ctx.createOscillator();
    const env = this.ctx.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(freq, t0);
    if (slide) osc.frequency.exponentialRampToValueAtTime(Math.max(40, freq + slide), t0 + duration);
    env.gain.setValueAtTime(0.0001, t0);
    env.gain.exponentialRampToValueAtTime(gain, t0 + 0.012);
    env.gain.exponentialRampToValueAtTime(0.0001, t0 + duration);
    osc.connect(env).connect(this.master);
    osc.start(t0);
    osc.stop(t0 + duration + 0.05);
  }

  noise({ duration = 0.18, gain = 0.25, filter = 1200, delay = 0 }) {
    if (!this.enabled || !this.ctx) return;
    const t0 = this.ctx.currentTime + delay;
    const frames = Math.floor(this.ctx.sampleRate * duration);
    const buffer = this.ctx.createBuffer(1, frames, this.ctx.sampleRate);
    const data = buffer.getChannelData(0);
    for (let i = 0; i < frames; i++) data[i] = (Math.random() * 2 - 1) * (1 - i / frames);
    const src = this.ctx.createBufferSource();
    src.buffer = buffer;
    const bp = this.ctx.createBiquadFilter();
    bp.type = 'lowpass';
    bp.frequency.value = filter;
    const env = this.ctx.createGain();
    env.gain.value = gain;
    src.connect(bp).connect(env).connect(this.master);
    src.start(t0);
  }

  /**
   * Une phrase dite — la voix du guide (js/guide.js). Chargée à la demande, une
   * seule à la fois, la musique baissée dessous. Un fichier absent (la voix
   * n'existe pas dans cette langue) ne dit rien, sans erreur.
   */
  dire(chemin, gain = 1) {
    this.taire();
    if (!this.ctx || typeof fetch !== 'function') return;
    const tour = this.tourDeParole;
    const prete = this.phrases.get(chemin) || fetch(chemin)
      .then((r) => (reponseLisible(r) ? r.arrayBuffer() : Promise.reject(new Error(String(r.status)))))
      .then((octets) => new Promise((oui, non) => { this.ctx.decodeAudioData(octets, oui, non); }));
    this.phrases.set(chemin, prete);
    prete.then((tampon) => {
      if (tour !== this.tourDeParole || !this.ctx) return;   // une autre phrase a pris la parole entre-temps
      const source = this.ctx.createBufferSource();
      source.buffer = tampon;
      const volume = this.ctx.createGain();
      volume.gain.value = gain;
      source.connect(volume).connect(this.sortie);
      this.reglerLeFond(FOND_SOUS_LA_VOIX);
      source.onended = () => { if (this.parole === source) { this.parole = null; this.reglerLeFond(1); } };
      this.parole = source;
      source.start();
    }).catch(() => { this.phrases.delete(chemin); });
  }

  /** Coupe la phrase en cours, et rend son volume à la musique. */
  taire() {
    this.tourDeParole++;
    if (this.parole) { try { this.parole.stop(); } catch { /* déjà finie */ } this.parole = null; }
    this.reglerLeFond(1);
  }

  /** Amène la musique à ce volume, en un quart de seconde. */
  reglerLeFond(niveau) {
    if (!this.fond) return;
    const t = this.ctx.currentTime, g = this.fond.gain;
    g.cancelScheduledValues(t);
    g.setValueAtTime(g.value, t);
    g.linearRampToValueAtTime(niveau, t + 0.25);
  }

  play(name) {
    if (!this.enabled || !this.ctx) return;
    const son = BANQUE[name];
    const ecart = son ? son.ecart : ECART_DES_SORTS[name];
    if (ecart && !this.throttle(name, ecart)) return;
    if (son && this.echantillon(son)) return;
    this.synthese(name);
  }

  /** Les sons d'origine, fabriqués à la volée : le repli de chaque échantillon. Les gestes des ouvriers n'en ont pas. */
  synthese(name) {
    switch (name) {
      case 'click': this.tone({ freq: 620, type: 'triangle', duration: 0.06, gain: 0.16 }); break;
      case 'select': this.tone({ freq: 760, type: 'triangle', duration: 0.07, gain: 0.14, slide: 180 }); break;
      case 'order':
        this.tone({ freq: 480, type: 'square', duration: 0.05, gain: 0.1 });
        this.tone({ freq: 720, type: 'square', duration: 0.06, gain: 0.08, delay: 0.05 });
        break;
      case 'place': this.noise({ duration: 0.22, gain: 0.2, filter: 800 }); break;
      case 'built':
        this.tone({ freq: 520, type: 'sine', duration: 0.14, gain: 0.2 });
        this.tone({ freq: 780, type: 'sine', duration: 0.18, gain: 0.18, delay: 0.1 });
        break;
      case 'trained': this.tone({ freq: 660, type: 'sine', duration: 0.1, gain: 0.14 }); break;
      case 'melee': this.noise({ duration: 0.1, gain: 0.16, filter: 2600 }); break;
      case 'shoot': this.tone({ freq: 320, type: 'sawtooth', duration: 0.07, gain: 0.08, slide: 420 }); break;
      case 'sort':
        this.tone({ freq: 1500, type: 'sine', duration: 0.2, gain: 0.13, slide: -980 });
        this.tone({ freq: 2250, type: 'triangle', duration: 0.12, gain: 0.05, slide: -1200, delay: 0.02 });
        this.noise({ duration: 0.09, gain: 0.06, filter: 5200 });
        break;
      case 'soin': [784, 988, 1319].forEach((f, i) => this.tone({ freq: f, type: 'sine', duration: 0.28, gain: 0.07, delay: i * 0.07 })); break;
      // Un arbre qu'on abat : ses fibres lâchent, de plus en plus vite ; puis le choc, sourd, et la ramure qui se froisse.
      case 'craque': [0, 0.16, 0.29, 0.39, 0.47, 0.53].forEach((d, i) => this.noise({ duration: 0.035 + i * 0.006, gain: 0.10 + i * 0.022, filter: 2300 - i * 160, delay: d })); break;
      case 'tombe':
        this.tone({ freq: 88, type: 'sine', duration: 0.24, gain: 0.34, slide: -44 });
        this.noise({ duration: 0.16, gain: 0.30, filter: 420 });
        this.noise({ duration: 0.42, gain: 0.12, filter: 2600, delay: 0.03 });
        break;
      // Les pouvoirs : l'eau qui monte, le froid qui prend, le cor du clan, le gong de midi, les étoiles qui tombent, le portail qui s'ouvre.
      case 'maree': [0, 0.35, 0.8].forEach((d, i) => this.noise({ duration: 0.9, gain: 0.16 + 0.05 * i, filter: 520 + 260 * i, delay: d })); break;
      case 'gel':   // le froid qui court : un souffle, puis l'eau qui prend, en petits craquements clairs
        this.noise({ duration: 1.1, gain: 0.10, filter: 3600 });
        [0.05, 0.16, 0.24, 0.38, 0.47, 0.63, 0.74].forEach((d, i) => this.noise({ duration: 0.03, gain: 0.13 - i * 0.008, filter: 4200 + (i % 3) * 900, delay: d }));
        [2637, 3136, 3951].forEach((f, i) => this.tone({ freq: f, type: 'sine', duration: 0.5, gain: 0.035, slide: 220, delay: 0.1 + i * 0.13 }));
        break;
      case 'levee':   // la terre qui s'ouvre : un grondement, puis des os qui s'entrechoquent
        this.tone({ freq: 62, type: 'sawtooth', duration: 1.3, gain: 0.10, slide: 24 });
        this.noise({ duration: 1.2, gain: 0.20, filter: 260 });
        [0.5, 0.62, 0.71, 0.86, 0.94, 1.07, 1.15, 1.3].forEach((d, i) => this.tone({ freq: 640 + ((i * 37) % 5) * 130, type: 'triangle', duration: 0.05, gain: 0.10, slide: -180, delay: d }));
        break;
      case 'petales':   // le vent qui se lève, puis quatre notes pincées, comme sur une cithare
        [0, 0.28, 0.6].forEach((d, i) => this.noise({ duration: 0.9, gain: 0.07 + 0.02 * i, filter: 1500 + 500 * i, delay: d }));
        [587, 622, 880, 784].forEach((f, i) => this.tone({ freq: f, type: 'triangle', duration: 0.55 - i * 0.05, gain: 0.11, slide: -9, delay: 0.12 + i * 0.17 }));
        break;
      case 'jungle':   // des feuilles qui se froissent, un bois qui craque, puis deux notes de flûte
        [0, 0.16, 0.37, 0.52, 0.8].forEach((d, i) => this.noise({ duration: 0.34, gain: 0.10 - 0.012 * i, filter: 2600 - 340 * i, delay: d }));
        [0.1, 0.44].forEach((d) => this.tone({ freq: 210, type: 'triangle', duration: 0.06, gain: 0.10, slide: -120, delay: d }));
        [[440, 0.5, 0.42], [392, 0.86, 0.7]].forEach(([f, d, l]) => this.tone({ freq: f, type: 'sine', duration: l, gain: 0.10, slide: -14, delay: d }));
        break;
      case 'releve':   // un squelette se remet debout : quatre petits chocs d'os
        [0, 0.07, 0.15, 0.26].forEach((d, i) => this.tone({ freq: 560 + i * 120, type: 'triangle', duration: 0.045, gain: 0.07, slide: -150, delay: d }));
        break;
      case 'cor': [[147, 0, 0.5], [147, 0.52, 0.16], [220, 0.7, 0.9]].forEach(([f, d, l]) => { this.tone({ freq: f, type: 'sawtooth', duration: l, gain: 0.13, delay: d }); this.tone({ freq: f * 1.5, type: 'triangle', duration: l, gain: 0.06, delay: d }); }); break;
      case 'midi': [262, 392, 523, 660].forEach((f, i) => this.tone({ freq: f, type: 'sine', duration: 1.5 - i * 0.25, gain: 0.13 - i * 0.02 })); break;
      case 'etoiles': [2093, 1760, 1397].forEach((f, i) => this.tone({ freq: f, type: 'sine', duration: 0.26, gain: 0.07, slide: -700, delay: i * 0.05 })); this.noise({ duration: 0.3, gain: 0.16, filter: 900, delay: 0.12 }); break;
      case 'portail': [196, 294, 440].forEach((f, i) => this.tone({ freq: f, type: 'sine', duration: 0.8, gain: 0.09, slide: 160, delay: i * 0.12 })); break;
      case 'destroyed': this.noise({ duration: 0.4, gain: 0.3, filter: 500 }); break;
      case 'alert':
        this.tone({ freq: 380, type: 'square', duration: 0.16, gain: 0.2 });
        this.tone({ freq: 300, type: 'square', duration: 0.22, gain: 0.2, delay: 0.16 });
        break;
      case 'age':
        [523, 659, 784, 1047].forEach((f, i) => this.tone({ freq: f, type: 'triangle', duration: 0.3, gain: 0.18, delay: i * 0.13 }));
        break;
      case 'victory':
        [523, 659, 784, 1047, 1319].forEach((f, i) => this.tone({ freq: f, type: 'triangle', duration: 0.45, gain: 0.2, delay: i * 0.16 }));
        break;
      case 'defeat':
        [440, 370, 294, 220].forEach((f, i) => this.tone({ freq: f, type: 'sine', duration: 0.5, gain: 0.2, delay: i * 0.2 }));
        break;
      case 'error': this.tone({ freq: 200, type: 'square', duration: 0.12, gain: 0.14 }); break;
      default: break;
    }
  }
}
