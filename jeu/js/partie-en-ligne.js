// ---------------------------------------------------------------------------
// Une partie en ligne, vue d'un appareil : des tours qui arrivent, un monde
// qui les joue.
//
// Le relais (serveur/salon.js) ferme un tour toutes les 150 millisecondes,
// avec ou sans ordres dedans, et l'envoie à tous. Chaque appareil fait les
// mêmes trois pas de simulation par tour, avec les mêmes ordres avant le
// premier : il obtient le même monde. Personne n'avance plus vite que les
// tours, et le relais ne sait rien du jeu.
//
// Un téléphone reçoit les tours par à-coups : le Wi-Fi s'endort, la 4G hoquette.
// On joue donc un peu après l'heure du relais — le `decalage` —, juste assez
// pour que le tour le plus en retard soit déjà là quand on en a besoin. Ce
// retard-là se mesure à chaque tour, et l'on s'en souvient : un hoquet d'il y a
// une minute reviendra (`crete` ne s'oublie que doucement). On s'y tient en
// jouant un rien plus vite ou plus lentement. Un tour manque quand même ? On
// ralentit avec ce qui reste au lieu de s'arrêter net : l'œil ne pardonne pas
// une image figée, il ne voit pas une foulée un peu longue.
//
// Très en retard (retour après une coupure, application rouverte), on joue
// autant de pas que l'image le permet, sans la figer : c'est le rattrapage.
//
// Rien ici ne touche au réseau ni à la page : tout passe par `envoyer`, et
// l'heure est donnée. Les essais et le rejeu (serveur/rejouer.mjs) s'en servent
// tels quels.
// ---------------------------------------------------------------------------

import { GAME_MODES, RELIEFS, CLIMATS, DIFFICULTIES, DEFAULT_RELIEF, DEFAULT_CLIMAT, TICKS_PER_SECOND, tailleDeCarte, peuplesOfferts } from './config.js';
import { executer } from './ordres.js';
import { empreinte, empreinteDetaillee } from './empreinte.js';
import { PAS_PAR_TOUR, TOURS_PAR_EMPREINTE, JEUX, nomLisible } from './salon-forme.js';
import { txt } from './langue.js';

const DT = 1 / TICKS_PER_SECOND;
const DECALAGE_MIN = 25, DECALAGE_MAX = 450;   // millisecondes : au moins une image et demie ; au-delà, l'on préfère une pause rare à des ordres qui traînent
const CRETE_AU_DEPART = 130;             // le retard que l'on prête au réseau avant de le connaître
const OUBLI = 150000;                    // … et en combien de temps un hoquet compte pour deux fois moins
const ETIRER = 1;                        // moins de pas que cela devant soi, un tour en retard : on ralentit
const TOURS_PAR_RELEVE = 66;             // l'heure du relais se lit sur les tours les plus rapides des trois derniers relevés (dix secondes chacun)
const EN_RETARD = 40;                    // plus de pas en attente que cela : on rattrape
const GRAND_RETARD = 200;                // … et de là, l'écran le dit, et le calcul passe avant l'image
const ENTRE_DEUX_ENVOIS = 100;           // millisecondes : les ordres donnés d'un même geste partent ensemble
const SANS_NOUVELLES = 3000;              // … et un ordre qui n'est pas revenu après cela repart (le relais n'en compte jamais un deux fois)
const POIDS_D_UN_ENVOI = 6000;           // signes : le relais refuse au-delà de huit mille

/** Les formats d'une partie à un contre un, et ceux par équipes. */
export const FORMATS_EN_DUEL = Object.keys(GAME_MODES).filter((id) => !GAME_MODES[id].equipes);

/**
 * Les options du monde (js/game.js) pour cette partie, les mêmes sur tous les appareils — à la place `toi` près. `depart` vient du
 * réseau : tout ce qui n'est pas connu du jeu y prend sa valeur ordinaire.
 */
export function optionsDuMonde(depart) {
  const { graine, reglages: r, places, toi } = depart, connu = (table, id, sinon) => (typeof id === 'string' && Object.hasOwn(table, id) ? id : sinon);
  const jeu = connu(JEUX, r.jeu, 'duel'), mode = jeu === 'duel' ? (FORMATS_EN_DUEL.includes(r.format) ? r.format : 'express') : 'deux';
  const climat = connu(CLIMATS, r.climat, DEFAULT_CLIMAT), peuples = peuplesOfferts().map((c) => c.id);
  // (« Au hasard » : tiré de la graine, donc le même chez tous. Un tirage à part, pour ne rien changer à celui de la carte.)
  let s = graine >>> 0;
  const tirer = () => { s = (Math.imul(s ^ (s >>> 15), 0x2c1b3c6d) + 0x297a2d39) >>> 0; return s; };
  const civs = places.map((p) => { const n = tirer() % peuples.length; return peuples.includes(p.civ) ? p.civ : peuples[n]; });
  let ordinateurs = 0;
  return {
    enLigne: true, seed: graine, mode, climat, civs,
    mapSize: tailleDeCarte(mode, climat), relief: connu(RELIEFS, r.relief, DEFAULT_RELIEF), difficulty: connu(DIFFICULTIES, r.difficulte, 'normal'),
    places: places.map((p, i) => (!p.humain ? 'ordinateur' : i === toi ? 'local' : 'distant')),
    noms: places.map((p, i) => (p.humain ? nomLisible(p.nom) || txt`Joueur ${i + 1}` : (++ordinateurs > 1 ? txt`Ordinateur ${ordinateurs}` : txt('Ordinateur')))),
  };
}

export class PartieEnLigne {
  /**
   * `depart` : le message du relais qui ouvre la partie. `envoyer(message)` : le porte au relais (ou le laisse tomber, si la
   * connexion est coupée). `maintenant()` : des millisecondes. `calculer` : les mêmes, mais qui avancent pendant un calcul.
   */
  constructor(depart, { envoyer, maintenant, calculer = maintenant }) {
    this.depart = depart; this.numero = depart.numero;
    this.envoyer = envoyer; this.maintenant = maintenant; this.calculer = calculer;
    this.world = null;
    this.journal = [];            // [tour, ordres] : tout ce que la partie a reçu, pour la refaire
    this.ordresDe = new Map();    // tour -> ses ordres, tant qu'il n'est pas joué
    this.recus = 0;               // les tours reçus : 0 … recus − 1
    this.tour = 0;                // celui que l'on joue
    this.pas = 0;                 // … et combien de ses pas sont faits
    this.reste = 0;               // secondes de jeu en attente : moins d'un pas
    this.releves = [];            // pour chaque relevé, l'heure la plus tôt où un tour est venu (ramenée au tour 0)
    this.crete = CRETE_AU_DEPART; this.vieilleCrete = maintenant();   // le pire retard d'un tour, et depuis quand on l'oublie
    this.affame = false;
    this.amorce = true;           // au départ et après un arrêt : on laisse d'abord le décalage se faire
    this.rattrape = null;         // { fait, total } pendant un rattrapage
    this.n = depart.n || 0;       // le numéro de mon dernier ordre
    this.donnes = new Map();      // mes ordres pas encore revenus : numéro -> { ordre, suite, quand }
    this.aEnvoyer = [];
    this.dernierEnvoi = -Infinity; this.dernierAccuse = -1; this.heureAccuse = -Infinity;
    this.enAttente = null;        // qui l'on attend : { qui: [{ place, present, reste }], depuis }
    this.partie = false;          // le relais a-t-il donné le départ ?
    this.divergence = null;
    this.rompue = null;           // le relais nous a sortis du salon en pleine partie : pourquoi (js/en-ligne.js, finir)
    this.finie = null;            // ce que nous avons dit au relais de la fin
    this.verdict = null;          // … et ce qu'il en dit, lui
    this.empreintes = [];         // les nôtres : [tour, empreinte]
    this.mesures = { recus: 0, ordres: 0, delais: [], famines: 0, fige: 0, joue: 0, crete: 0, rattrapages: [], images: 0, lentes: 0, pireImage: 0, pireCalcul: 0 };   // (fige, joue : des secondes ; les images et le calcul : des millisecondes)
  }

  /** Le monde de cette partie, fait avec `optionsDuMonde(depart)`. */
  brancher(world) { this.world = world; return this; }

  get place() { return this.depart.toi; }
  /** Pas reçus et pas encore joués. */
  get avance() { return (this.recus - this.tour) * PAS_PAR_TOUR - this.pas; }
  /** Où en est le jeu, en millisecondes depuis le tour 0 ; et quelle heure il était, ici, quand le relais a fermé ce tour-là (au trajet près). */
  get position() { return (this.tour * PAS_PAR_TOUR + this.pas + this.reste / DT) * DT * 1000; }
  get origine() { return this.releves.length ? Math.min(...this.releves) : null; }
  /** De combien l'on joue après le tour le plus rapide, en millisecondes ; et de combien l'on voudrait. (Un pas se joue à sa fin : on a cinquante millisecondes de grâce.) */
  get decalage() { const o = this.origine; return o === null ? 0 : this.maintenant() - o - this.position; }
  get voulu() { return Math.max(DECALAGE_MIN, Math.min(DECALAGE_MAX, this.crete - DT * 1000 + 25)); }
  /** Le même, en pas entiers : où s'arrête un rattrapage. */
  get voulue() { return Math.ceil(this.voulu / (DT * 1000)) + 1; }
  /** La partie est-elle arrêtée pour de bon, ici ? */
  get arretee() { return !!this.divergence || !!this.rompue || !!(this.world && this.world.gameOver); }

  // --- Ce qui arrive du relais ------------------------------------------------

  recevoir(m) {
    switch (m.m) {
      case 'partez': this.partie = true; break;
      case 't': this.partie = true; if (m.t === this.recus) { this.chronometrer(m.t); this.ranger(m.t, m.o); } break;
      case 'journal':
        // Ce qui a manqué pendant une coupure. Entre `de` et `a`, un tour qui n'y figure pas est un tour sans ordre.
        if (m.a > 0) this.partie = true;
        if (m.de > this.recus) break;
        for (const [t, ordres] of m.t) if (t >= this.recus) this.ranger(t, ordres);
        this.recus = Math.max(this.recus, m.a);
        break;
      case 'attente': this.enAttente = { qui: m.qui, depuis: this.maintenant() }; break;
      case 'reprise': this.enAttente = null; this.reamorcer(); break;   // (le relais a remis son horloge à l'heure)
      case 'divergence': this.divergence = { tour: m.tour, empreintes: m.empreintes, detail: this.world ? empreinteDetaillee(this.world) : null, ici: this.tour }; this.enAttente = null; break;
      case 'fin': this.verdict = m; this.enAttente = null; break;
      case 'erreur': if (m.quoi === 'ordre') this.revenu(m.n, null); break;
    }
  }

  /** Un tour vient d'arriver à son heure, ou en retard : de combien ? */
  chronometrer(t) {
    const h = this.maintenant(), depart = h - t * PAS_PAR_TOUR * DT * 1000, vide = !this.releves.length;
    if (vide || t % TOURS_PAR_RELEVE === 0) { this.releves.push(depart); if (this.releves.length > 3) this.releves.shift(); }
    else this.releves[this.releves.length - 1] = Math.min(this.releves[this.releves.length - 1], depart);
    this.crete *= 0.5 ** ((h - this.vieilleCrete) / OUBLI); this.vieilleCrete = h;
    this.crete = Math.max(this.crete, Math.min(DECALAGE_MAX, depart - this.origine));
    this.mesures.crete = Math.max(this.mesures.crete, Math.round(depart - this.origine));
  }
  reamorcer() { this.amorce = true; this.releves = []; }

  ranger(t, ordres) {
    this.recus = t + 1;
    this.mesures.recus++;
    if (!ordres || !ordres.length) return;
    this.journal.push([t, ordres]);
    this.ordresDe.set(t, ordres);
    for (const [place, n] of ordres) if (place === this.place && n) { const mien = this.donnes.get(n); if (mien) { mien.recu = true; this.mesures.delais.push(this.maintenant() - mien.quand); } }
  }

  /**
   * La connexion est rétablie. `n` : le dernier de mes ordres que le relais a reçu. Les suivants se sont perdus en route : ils
   * repartent, dans l'ordre.
   */
  renouer(n) {
    const perdus = [...this.donnes].filter(([k, d]) => k > n && !d.recu).map(([, d]) => d);
    for (const k of [...this.donnes.keys()]) if (k > n) this.donnes.delete(k);
    this.n = n; this.aEnvoyer = [];
    for (const d of perdus) { this.donnes.set(++this.n, d); this.aEnvoyer.push([this.n, d.ordre]); }
    this.dernierAccuse = -1;
    if (this.finie && !this.verdict) this.envoyer(this.finie);
    this.vider();
  }

  // --- Ce qui part --------------------------------------------------------------

  /** Un ordre du joueur d'ici (js/guichet.js) : il part au relais, et s'exécutera quand il en reviendra. */
  donner(ordre, suite = null) {
    if (this.arretee || !this.world) return false;
    const { place, tolerance, ...propre } = ordre;
    for (const c of ['x', 'y', 'x2', 'y2']) if (typeof propre[c] === 'number') propre[c] = Math.round(propre[c]);   // (au point près : autant de signes en moins)
    this.donnes.set(++this.n, { ordre: propre, suite, quand: this.maintenant(), recu: false });
    this.aEnvoyer.push([this.n, propre]);
    this.mesures.ordres++;
    this.vider();
    return true;
  }

  /** Envoie ce qui attend, sans dépasser le rythme ni la taille que le relais accepte. */
  vider() {
    if (!this.partie) return;   // (avant le départ, les ordres attendent ici)
    const t = this.maintenant();
    if (!this.aEnvoyer.length && !this.enAttente && t - this.dernierEnvoi > SANS_NOUVELLES) {
      const perdus = [...this.donnes].filter(([, d]) => !d.recu && t - d.quand > SANS_NOUVELLES);
      if (perdus.length) this.aEnvoyer = [...this.donnes].filter(([, d]) => !d.recu).map(([n, d]) => [n, d.ordre]);
    }
    if (!this.aEnvoyer.length || t - this.dernierEnvoi < ENTRE_DEUX_ENVOIS) return;
    const [[n]] = this.aEnvoyer, lot = [];
    for (let poids = 0; this.aEnvoyer.length && lot.length < 40 && this.aEnvoyer[0][0] === n + lot.length; ) {
      poids += JSON.stringify(this.aEnvoyer[0][1]).length;
      if (lot.length && poids > POIDS_D_UN_ENVOI) break;
      lot.push(this.aEnvoyer.shift()[1]);
    }
    this.dernierEnvoi = t;
    this.envoyer({ m: 'o', n, o: lot });
  }

  /** Un de mes ordres est revenu et s'est exécuté — ou le relais n'en a pas voulu. */
  revenu(n, effet) {
    const mien = this.donnes.get(n);
    if (!mien) return;
    this.donnes.delete(n);
    if (mien.suite) try { mien.suite(effet); } catch (e) { console.error('Suite d’un ordre :', e); }   // (une erreur d'affichage ne doit pas arrêter le monde)
  }

  // --- Le temps qui passe ---------------------------------------------------------

  /**
   * Joue ce qui doit l'être pour cette image. `dt` : le temps écoulé, en secondes. `budget` : les millisecondes que le
   * rattrapage peut prendre. Rend le nombre de pas joués. (`reste / DT` : où l'on en est entre deux pas, pour l'affichage.)
   */
  avancer(dt, budget = 12) {
    this.vider();
    if (!this.world || this.arretee) return 0;
    let faits = 0;
    if (this.avance > EN_RETARD || this.rattrape) faits = this.rattraper(budget);
    else if (this.amorce && !this.enAttente && !this.verdict && this.decalage < this.voulu) { /* encore un instant */ }
    else {
      this.amorce = false;
      const ecart = this.decalage - this.voulu, enReserve = this.avance - this.reste / DT, origine = this.origine;
      let vitesse = 1 + Math.max(-0.12, Math.min(0.3, ecart / 1500));
      // Le tour suivant tarde plus que d'habitude, et l'on touche au fond : on étire ce qui reste à jouer.
      if (origine !== null && this.maintenant() - origine - this.recus * PAS_PAR_TOUR * DT * 1000 > 30) vitesse = Math.min(vitesse, Math.max(0.3, enReserve / ETIRER));
      this.reste += dt * vitesse;
      while (this.reste >= DT && this.avance > 0 && !this.arretee) { this.jouerUnPas(); this.reste -= DT; faits++; }
      if (this.reste >= DT) {
        // Famine : tout ce qui est arrivé est joué. L'image tient la pose.
        this.reste = DT * 0.999;
        if (this.enAttente) this.amorce = true;
        else { this.mesures.fige += dt; if (!this.affame) { this.affame = true; this.mesures.famines++; } }
      } else if (this.avance > 0) this.affame = false;
      if (!this.enAttente) this.mesures.joue += dt;
    }
    this.accuser();
    return faits;
  }

  /** Très en retard : autant de pas que le temps donné le permet, jusqu'à retrouver l'avance ordinaire. */
  rattraper(budget) {
    this.rattrape ||= { fait: 0, total: this.avance, depuis: this.maintenant() };
    const debut = this.calculer(), long = this.rattrape.total > GRAND_RETARD;
    let faits = 0;
    while (this.avance > this.voulue && !this.arretee) {
      this.jouerUnPas(); faits++;
      if (this.calculer() - debut >= (long ? budget * 2.5 : budget)) break;
    }
    this.rattrape.fait += faits;
    this.rattrape.total = Math.max(this.rattrape.total, this.rattrape.fait + this.avance);
    if (this.avance <= this.voulue || this.arretee) {
      this.mesures.rattrapages.push({ pas: this.rattrape.fait, ms: this.maintenant() - this.rattrape.depuis });
      this.rattrape = null; this.amorce = false; this.reste = 0;
    }
    return faits;
  }

  /** Le rattrapage est-il assez long pour que l'écran le dise ? Rend la part faite (de 0 à 1), ou null. */
  get retour() { return this.rattrape && this.rattrape.total > GRAND_RETARD ? Math.min(1, this.rattrape.fait / this.rattrape.total) : null; }

  /** Un pas de simulation ; avant le premier d'un tour, ses ordres. */
  jouerUnPas() {
    const w = this.world;
    if (this.pas === 0) {
      const ordres = this.ordresDe.get(this.tour);
      if (ordres) {
        this.ordresDe.delete(this.tour);
        for (const [place, n, ordre] of ordres) {
          const r = executer(w, { ...ordre, place });
          if (place === this.place && n) this.revenu(n, r.ok ? r.effet : null);
        }
      }
    }
    w.update(DT);
    if (w.gameOver) { this.finir(); return; }
    if (++this.pas < PAS_PAR_TOUR) return;
    this.pas = 0;
    const t = this.tour++;
    if (t % TOURS_PAR_EMPREINTE === 0) this.empreintes.push([t, empreinte(w)]);
  }

  /** Dit au relais où l'on en est : une empreinte toutes les trois secondes — et, quand on nous attend, dès que l'on a tout joué. */
  accuser() {
    const derniere = this.empreintes[this.empreintes.length - 1], t = this.maintenant();
    if (derniere && derniere[0] > this.dernierAccuse && t - this.heureAccuse > 600) {
      this.dernierAccuse = derniere[0]; this.heureAccuse = t;
      this.envoyer({ m: 'e', t: derniere[0], e: derniere[1] });
    } else if (this.enAttente && this.avance === 0 && this.tour - 1 > this.dernierAccuse && t - this.heureAccuse > 200) {
      this.dernierAccuse = this.tour - 1; this.heureAccuse = t;
      this.envoyer({ m: 'e', t: this.tour - 1 });
    }
  }

  /** La partie est finie ici : on dit à quel tour, et quelle équipe gagne. */
  finir() {
    const { winner } = this.world.gameOver, gagnant = winner >= 0 ? this.world.players[winner].equipe : -1;
    this.finie = { m: 'fini', t: this.tour, gagnant, e: empreinte(this.world) };
    for (const n of [...this.donnes.keys()]) this.donnes.delete(n);
    this.aEnvoyer = [];
    this.envoyer(this.finie);
  }

  /** L'écran a montré une image `ecoule` millisecondes après la précédente, dont `calcul` pour la simulation : l'à-coup vient-il du réseau, ou du téléphone ? */
  noterImage(ecoule, calcul) {
    const m = this.mesures;
    if (!this.partie || this.enAttente || this.rattrape || this.arretee || ecoule > 2000 || m.joue < 3) return;   // (l'application revient, on attend quelqu'un, ou la partie s'ouvre à peine)
    m.images++;
    if (ecoule > 70) m.lentes++;
    m.pireImage = Math.max(m.pireImage, ecoule); m.pireCalcul = Math.max(m.pireCalcul, calcul);
  }

  /** Comment la liaison s'est tenue, en quelques nombres : des millisecondes, et des arrêts sur image par minute. */
  bilan() {
    const { delais, famines, fige, joue, crete, rattrapages, images, lentes, pireImage, pireCalcul } = this.mesures, tries = [...delais].sort((a, b) => a - b), q = (p) => Math.round(tries[Math.floor(tries.length * p)] ?? 0);
    return { ordre: q(0.5), ordreLent: q(0.95), arrets: famines, arretsParMinute: joue ? Math.round((famines / joue) * 600) / 10 : 0, fige: Math.round(fige * 1000), pireRetard: crete, decalage: Math.round(this.voulu), rattrapages: rattrapages.length,
      images: joue ? Math.round(images / joue) : 0, lentes, pireImage: Math.round(pireImage), pireCalcul: Math.round(pireCalcul) };
  }

  /** De quoi refaire cette partie ailleurs, et comprendre ce qui s'y est passé (serveur/rejouer.mjs le lit). */
  dossier(version = '') {
    const { graine, reglages, places } = this.depart;
    return {
      version, numero: this.numero, graine, reglages, places, pas: PAS_PAR_TOUR, tours: this.recus, journal: this.journal, vuDe: this.place, empreintesDIci: this.empreintes,
      mesures: this.bilan(),
      ...(this.divergence ? { divergence: this.divergence } : {}), ...(this.verdict ? { resultat: { ...this.verdict, m: undefined } } : {}),
    };
  }
}
