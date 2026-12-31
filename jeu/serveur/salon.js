// ---------------------------------------------------------------------------
// Un salon : deux à quatre joueurs, un code, et les parties qu'ils jouent.
//
// Toute la logique du relais est ici, sans rien savoir de ce qui la porte : ni
// réseau, ni horloge, ni stockage. Qui l'habille (serveur/local.mjs sur un
// ordinateur, serveur/worker.js chez Cloudflare) lui apporte les messages, lui
// donne l'heure, et le réveille quand il le demande (`prochain`).
//
// Le relais ne joue pas : il ne sait pas ce qu'est une caserne. Il fait trois
// choses, et lui seul les fait :
//   l'horloge   il ferme un tour toutes les DUREE_DU_TOUR millisecondes ;
//   l'ordre     il range dans ce tour les ordres reçus depuis le précédent, et
//               l'envoie à tous : chacun exécute les mêmes, au même pas ;
//   la mémoire  il garde ce journal, pour qui revient après une coupure, et
//               pour rejouer la partie plus tard (serveur/rejouer.mjs).
//
// Quand quelqu'un manque — son téléphone a coupé, l'application est passée à
// l'arrière-plan, ou il a trop de retard —, l'horloge s'arrête pour tous, le
// temps d'un délai de grâce. Passé ce délai, il est parti : le relais inscrit
// au journal un ordre « quitter » à sa place, et la partie reprend.
//
// Rien de ce qui arrive n'est cru sur parole : chaque message est refait champ
// par champ, chaque ordre passe par js/ordres-forme.js, et celui qui en envoie
// trop n'est plus écouté.
// ---------------------------------------------------------------------------

import { lireOrdre } from '../js/ordres-forme.js';
import { PROTOCOLE, DUREE_DU_TOUR, PAS_PAR_TOUR, TOURS_PAR_EMPREINTE, JEUX, nomLisible, nomDeReglage } from '../js/salon-forme.js';

export const REGLES = {
  tailleMax: 8192,            // octets d'un message reçu : le plus long ordre (un rempart de bout en bout) y tient
  ordresParMessage: 40,
  parSeconde: 12, rafale: 60, // messages par connexion : le rythme soutenu, et ce qu'on laisse passer d'un coup
  debordements: 300,          // au-delà de tant de messages en trop, la connexion est fermée
  ordresParTour: 120,         // par joueur, dans un même tour : le reste attend le suivant
  liens: 12,                  // connexions à un même salon, entrées ou non
  sePresenter: 10000,         // une connexion qui ne dit pas qui elle est
  chargement: 60000,          // le plus que l'on attend les images de quelqu'un avant de commencer
  retard: 50,                 // tours de retard au-delà desquels on attend un joueur
  rattrape: 12,               // … et en deçà desquels on repart
  grace: 60000,               // une absence
  graceTotale: 150000,        // toutes ses absences réunies, dans une même partie
  surPlace: 30000,            // il est là, il a du retard, et il ne le rattrape plus
  placeGardee: 900000,        // avant la partie, une place est gardée le temps d'aller envoyer le code à un ami
  salonVide: 1800000,         // un salon où il n'y a plus personne
  dureeMax: 3 * 3600000,      // une partie
  desaccord: 20000,           // un joueur dit la partie finie, les autres non
  enregistrer: 10000,         // l'état du salon s'écrit au moins tous les… pendant une partie (ses tours, eux, à mesure)
};

const ici = (j) => j.lien !== null && !j.ailleurs;

export class Salon {
  /**
   * `envoyer(lien, message)` : porte un objet à une connexion ; `couper(lien, code, raison)` : la ferme.
   * `alea()` : un nombre entre 0 et 1, qu'on ne puisse pas deviner. `etat` : un salon enregistré (voir `etat()`).
   */
  constructor(code, { envoyer, couper, alea, etat = null, maintenant = 0 }) {
    this.code = code;
    this.envoyer = envoyer; this.couper = couper; this.alea = alea;
    this.liens = new Map();       // connexion -> { depuis, credit, vu, trop, joueur }
    this.joueurs = [];
    this.etape = 'attente';       // 'attente' (le salon), 'chargement', 'partie', 'fin'
    this.version = null; this.regles = null;
    this.reglages = { jeu: 'duel', format: 'express', relief: 'terres', climat: 'prairie', difficulte: 'normal' };
    this.numero = 0;              // la partie en cours, ou la dernière
    this.partie = null;
    this.videDepuis = maintenant;
    this.clos = false;
    this.neufs = [];              // les tours à enregistrer (voir `aEnregistrer`)
    this.aEcrire = false;         // l'état a changé pour de bon : à enregistrer sans attendre
    if (etat) this.reprendre(etat, maintenant);
  }

  // --- Les connexions ---------------------------------------------------------

  /** Une connexion s'ouvre : elle a dix secondes pour dire qui elle est. */
  connecter(lien, maintenant) {
    if (this.clos || this.liens.size >= REGLES.liens) { this.couper(lien, 4003, 'complet'); return false; }
    this.liens.set(lien, { depuis: maintenant, credit: REGLES.rafale, vu: maintenant, trop: 0, joueur: null });
    return true;
  }

  /** (Une connexion qui a survécu au sommeil du salon : on sait encore à qui elle est.) */
  rattacher(lien, jeton, maintenant) {
    if (!this.connecter(lien, maintenant)) return;
    const j = this.joueurs.find((x) => x.jeton === jeton);
    if (j) this.asseoir(lien, j);
  }

  fermer(lien, maintenant) {
    const l = this.liens.get(lien);
    if (!l) return;
    this.liens.delete(lien);
    const j = l.joueur;
    if (j && j.lien === lien) { j.lien = null; j.absentDepuis ??= maintenant; j.pret = false; this.aEcrire = true; this.presence(maintenant); }
    if (!this.liens.size) this.videDepuis = maintenant;
  }

  recevoir(lien, texte, maintenant) {
    const l = this.liens.get(lien);
    if (!l || this.clos) return;
    l.credit = Math.min(REGLES.rafale, l.credit + ((maintenant - l.vu) / 1000) * REGLES.parSeconde);
    l.vu = maintenant;
    if (l.credit < 1) {
      if (++l.trop > REGLES.debordements) { this.couper(lien, 4008, 'debit'); this.fermer(lien, maintenant); }
      return;
    }
    l.credit -= 1;
    if (typeof texte !== 'string' || texte.length > REGLES.tailleMax) { this.erreur(lien, 'taille'); return; }
    let m = null;
    try { m = JSON.parse(texte); } catch { /* illisible */ }
    if (!m || typeof m !== 'object' || Array.isArray(m) || typeof m.m !== 'string') { this.erreur(lien, 'illisible'); return; }
    if (!l.joueur) { if (m.m === 'entrer') this.entrer(lien, m, maintenant); else this.erreur(lien, 'inconnu'); return; }
    const suite = Object.hasOwn(MESSAGES, m.m) ? MESSAGES[m.m] : null;
    if (suite) suite.call(this, l.joueur, m, maintenant); else this.erreur(lien, 'inconnu');
  }

  erreur(lien, quoi, plus = {}) { this.envoyer(lien, { m: 'erreur', quoi, ...plus }); }
  atous(message) { for (const j of this.joueurs) if (j.lien !== null) this.envoyer(j.lien, message); }

  // --- Entrer, choisir, être prêt -----------------------------------------------

  entrer(lien, m, maintenant) {
    const version = String(m.version ?? '').slice(0, 24), regles = Number.isInteger(m.regles) ? m.regles : -1;
    if (m.protocole !== PROTOCOLE || (this.version !== null && (version !== this.version || regles !== this.regles))) {
      this.renvoi(lien, 4001, 'version', { attendue: this.version }); return;
    }
    // Quelqu'un qui revient : son jeton dit qui il est.
    const connu = typeof m.jeton === 'string' && m.jeton ? this.joueurs.find((j) => j.jeton === m.jeton) : null;
    if (connu) {
      if (connu.parti && this.enPartie) { this.renvoi(lien, 4004, 'remplace'); return; }
      if (connu.lien !== null && connu.lien !== lien) { const vieux = connu.lien; this.liens.delete(vieux); this.couper(vieux, 4002, 'ailleurs'); }
      this.asseoir(lien, connu);
      connu.ailleurs = false;
      connu.progres = maintenant;
      this.bienvenue(connu, m);
      this.presence(maintenant);
      return;
    }
    if (this.enPartie) { this.renvoi(lien, 4005, 'commencee'); return; }
    const place = this.placeLibre();
    if (place < 0) { this.renvoi(lien, 4003, 'complet'); return; }
    this.version = version; this.regles = regles;
    const j = {
      jeton: this.jetonNeuf(), nom: nomLisible(m.nom), civ: nomDeReglage(m.civ) ? m.civ : 'hasard', place, pret: false,
      lien: null, ailleurs: false, absentDepuis: null, absences: 0, progres: maintenant, parti: false, dernierN: 0, tour: -1, charge: false, fini: null, attente: [],
    };
    this.joueurs.push(j);
    this.asseoir(lien, j);
    this.bienvenue(j, m);
    this.direLeSalon();
  }

  /** On ne le laisse pas entrer, et on lui dit pourquoi. */
  renvoi(lien, code, quoi, plus) { this.erreur(lien, quoi, plus); this.liens.delete(lien); this.couper(lien, code, quoi); }

  /** Une partie est-elle en cours, ou sur le point de commencer ? */
  get enPartie() { return this.etape === 'chargement' || this.etape === 'partie'; }

  asseoir(lien, j) { j.lien = lien; this.liens.get(lien).joueur = j; }
  jetonNeuf() { let s = ''; while (s.length < 24) s += Math.floor(this.alea() * 36 ** 6).toString(36).padStart(6, '0'); return s; }

  /** À qui entre ou revient : qui il est — et la partie en cours, depuis le tour qui lui manque. */
  bienvenue(j, m) {
    this.envoyer(j.lien, { m: 'bienvenue', jeton: j.jeton, code: this.code });
    const p = this.partie;
    if (!p) return;
    // (`partie` : le numéro de celle qu'il a encore en mémoire. Une autre, ou aucune : il reprend la carte depuis le début.)
    const laMeme = m.partie === this.numero, depuis = laMeme && Number.isInteger(m.depuis) ? Math.max(0, Math.min(m.depuis, p.tour)) : 0;
    if (this.enPartie) {
      if (!laMeme) this.envoyer(j.lien, this.depart(j));
      j.tour = depuis - 1;
      this.renvoyer(j, depuis);
    } else if (laMeme) {   // (elle s'est finie sans lui : il en voit la fin)
      this.renvoyer(j, depuis);
      this.envoyer(j.lien, { m: 'fin', ...p.resultat });
    }
  }

  /** Les tours déjà joués, par tranches : seulement ceux qui portent des ordres, et jusqu'où l'on en est. */
  renvoyer(j, depuis) {
    const { tours, tour } = this.partie;
    let tranche = [], poids = 0, de = depuis;
    // (`n`, dans la dernière : le numéro du dernier de ses ordres que l'on a reçu. Les suivants, il les renverra.)
    const partir = (jusqua, plus) => { this.envoyer(j.lien, { m: 'journal', de, a: jusqua, t: tranche, ...plus }); de = jusqua; tranche = []; poids = 0; };
    for (const [t, ordres] of tours) {
      if (t < depuis) continue;
      tranche.push([t, ordres]);
      poids += 30 + ordres.length * 60;
      if (poids > 48000) partir(t + 1);
    }
    partir(tour, { n: j.dernierN });
  }

  placeLibre() {
    const { ordre } = JEUX[this.reglages.jeu], prises = new Set(this.joueurs.map((j) => j.place));
    return ordre.find((p) => !prises.has(p)) ?? -1;
  }

  get hote() { return this.joueurs[0] || null; }

  /** Le salon, tel que ce joueur le voit. Le jeton de chacun ne va qu'à lui. */
  vue(j) {
    return {
      m: 'salon', code: this.code, etape: this.etape, reglages: this.reglages, toi: j.place, hote: this.hote ? this.hote.place : -1,
      joueurs: this.joueurs.map((x) => ({ place: x.place, nom: x.nom, civ: x.civ, pret: x.pret, present: ici(x) })),
    };
  }
  direLeSalon() { this.aEcrire = true; for (const j of this.joueurs) if (j.lien !== null) this.envoyer(j.lien, this.vue(j)); }

  retirer(j) {
    this.joueurs = this.joueurs.filter((x) => x !== j);
    if (j.lien !== null) { const lien = j.lien; j.lien = null; this.liens.delete(lien); this.couper(lien, 1000, 'parti'); }
    if (!this.joueurs.length) this.version = this.regles = null;   // (le prochain qui entre dira la sienne)
    if (!this.enPartie) this.direLeSalon();
  }

  // --- La partie ------------------------------------------------------------------

  /** Ce qu'il faut pour faire la même partie que les autres. */
  depart(j) {
    const p = this.partie;
    return { m: 'depart', numero: this.numero, graine: p.graine, reglages: p.reglages, places: p.places, toi: j.place, tour: DUREE_DU_TOUR, pas: PAS_PAR_TOUR, n: j.dernierN };
  }

  commencer(maintenant) {
    this.numero++;
    this.etape = 'chargement';
    const { equipes } = JEUX[this.reglages.jeu];
    this.partie = {
      graine: 1 + Math.floor(this.alea() * 999999999), reglages: { ...this.reglages },
      places: equipes.map((_, i) => { const j = this.joueurs.find((x) => x.place === i); return j ? { nom: j.nom, civ: j.civ, humain: true } : { nom: '', civ: 'hasard', humain: false }; }),
      tour: 0,                  // le prochain à fermer
      tours: [],                // [tour, [[place, n, ordre], …]] : ceux qui portent des ordres
      systeme: [],              // les ordres du relais lui-même, pour le prochain tour
      prochainTour: 0, attente: null, debut: maintenant, chargeAvant: maintenant + REGLES.chargement,
      empreintes: [], accord: null, divergence: null, resultat: null, finDepuis: null,
    };
    this.neufs = [];
    this.aEcrire = true;
    for (const j of this.joueurs) Object.assign(j, { parti: false, absences: 0, progres: maintenant, dernierN: 0, tour: -1, charge: false, fini: null, attente: [], pret: false, absentDepuis: ici(j) ? null : maintenant });
    for (const j of this.joueurs) if (j.lien !== null) this.envoyer(j.lien, this.depart(j));
  }

  /** Ferme un tour : les ordres reçus depuis le précédent, dans l'ordre où ils sont arrivés, puis envoyés à tous. */
  fermerLeTour(maintenant) {
    const p = this.partie, ordres = p.systeme.splice(0);
    // (Un ordre à la fois et par joueur, à tour de rôle : dans un même tour, le plus bavard ne passe pas avant l'autre.)
    const files = this.joueurs.map((j) => j.attente.splice(0, REGLES.ordresParTour)), n = files.length;
    for (let k = 0; files.some((f) => f.length > k); k++) for (let i = 0; i < n; i++) { const f = files[(i + p.tour) % n]; if (f.length > k) ordres.push(f[k]); }
    if (ordres.length) { p.tours.push([p.tour, ordres]); this.neufs.push([p.tour, ordres]); }
    this.atous(ordres.length ? { m: 't', t: p.tour, o: ordres } : { m: 't', t: p.tour });
    p.tour++;
    if (maintenant - p.debut > REGLES.dureeMax) this.finir({ raison: 'duree' });
  }

  /** Ce joueur ne reviendra plus : l'ordinateur prend sa place, ou son camp a perdu (World.quitter décide, au même pas chez tous). */
  donnerPourParti(j) {
    if (j.parti) return;
    this.aEcrire = true;
    j.parti = true; j.attente = [];
    this.partie.systeme.push([j.place, 0, { type: 'quitter' }]);
    if (j.lien !== null) { const { lien } = j; j.lien = null; this.renvoi(lien, 4004, 'remplace'); }
  }

  /** Qui l'on attend : les absents, et ceux qui ont trop de retard. */
  quiManque() {
    const p = this.partie, seuil = p.attente ? REGLES.rattrape : REGLES.retard;
    return this.joueurs.filter((j) => !j.parti && (!ici(j) || (!j.fini && p.tour - 1 - j.tour > seuil)));
  }

  /** L'heure où l'on cesse de l'attendre. Tant qu'il rattrape son retard, il a le temps. */
  echeance(j) {
    return ici(j) ? Math.min(j.progres + REGLES.surPlace, j.absentDepuis + 2 * REGLES.graceTotale - j.absences) : j.absentDepuis + Math.min(REGLES.grace, REGLES.graceTotale - j.absences);
  }

  /** Quelqu'un vient de partir, de revenir, ou de rattraper son retard. */
  presence(maintenant) {
    const manquent = this.etape === 'partie' ? this.quiManque() : this.joueurs.filter((j) => !ici(j));
    for (const j of this.joueurs) {
      if (manquent.includes(j)) { if (j.absentDepuis === null) { j.absentDepuis = maintenant; this.aEcrire = true; } }
      else if (j.absentDepuis !== null) { this.aEcrire = true; j.absences += Math.max(0, maintenant - j.absentDepuis); j.absentDepuis = null; }
    }
    if (!this.enPartie) { this.direLeSalon(); return; }
    if (this.etape !== 'partie') return;
    const p = this.partie;
    if (!manquent.length) {
      if (p.attente) { p.attente = null; p.prochainTour = maintenant + DUREE_DU_TOUR; this.atous({ m: 'reprise' }); }
      return;
    }
    const qui = manquent.map((j) => j.place + (ici(j) ? '+' : '-')).join();
    if (p.attente === qui) return;
    p.attente = qui;
    this.aEcrire = true;
    this.atous({ m: 'attente', qui: manquent.map((j) => ({ place: j.place, present: ici(j), reste: Math.max(0, this.echeance(j) - maintenant) })) });
  }

  /** Les empreintes de ce tour sont-elles les mêmes chez tous ? Une fois qu'elles le sont, on ne garde que la leur : elle attend ceux qui reviennent, et les arbitres. */
  comparer(j, t, e) {
    const p = this.partie, k = t / TOURS_PAR_EMPREINTE, deja = p.empreintes[k];
    const dites = typeof deja === 'number' ? { tous: deja } : deja || {};
    if (Object.values(dites).some((v) => v !== e)) {
      if (p.divergence) return;
      p.divergence = { tour: t, empreintes: { ...dites, [j.place]: e } };
      this.atous({ m: 'divergence', ...p.divergence });
      this.finir({ raison: 'divergence' });
      return;
    }
    if (typeof deja === 'number') return;
    dites[j.place] = e;
    while (p.empreintes.length <= k) p.empreintes.push(null);
    const complet = this.joueurs.every((x) => x.parti || dites[x.place] !== undefined);
    p.empreintes[k] = complet ? e : dites;
    if (complet && (!p.accord || t > p.accord[0])) p.accord = [t, e];
  }

  /** La partie est finie si tous ceux qui restent le disent, et disent la même chose. */
  verifierLaFin(maintenant) {
    const p = this.partie, restent = this.joueurs.filter((j) => !j.parti), ont = this.joueurs.filter((j) => j.fini);
    // (Un absent : on l'attend d'abord, comme en pleine partie. Il voudra voir la fin, et la confirmer.)
    if (!ont.length || p.attente) { p.finDepuis = null; return; }
    if (p.finDepuis === null) p.finDepuis = maintenant;
    if (restent.every((j) => j.fini)) {
      const memes = ont.every((j) => j.fini.tour === ont[0].fini.tour && j.fini.gagnant === ont[0].fini.gagnant && j.fini.e === ont[0].fini.e);
      // (`temoins` : combien le disent. À un seul, c'est à vérifier par le rejeu, si l'enjeu le demande.)
      this.finir({ raison: memes ? 'jouee' : 'litige', temoins: ont.length, ...(memes ? { tour: ont[0].fini.tour, gagnant: ont[0].fini.gagnant, empreinte: ont[0].fini.e } : {}) });
      return;
    }
    // Lui dit que c'est fini, les autres jouent encore : c'est lui qui s'en va.
    if (maintenant - p.finDepuis > REGLES.desaccord) { for (const j of ont) { j.fini = null; this.donnerPourParti(j); } p.finDepuis = null; }
  }

  finir(resultat) {
    if (!this.enPartie) return;
    this.etape = 'fin';
    this.partie.resultat = resultat;
    this.aEcrire = true;
    for (const j of this.joueurs) j.pret = false;
    this.joueurs = this.joueurs.filter((j) => j.lien !== null || !j.parti);   // (qui est parti pour de bon ne garde pas sa place au salon)
    if (!this.joueurs.length) this.version = this.regles = null;
    this.atous({ m: 'fin', ...resultat });
    this.direLeSalon();
  }

  // --- L'heure qu'il est ------------------------------------------------------------

  /** À appeler quand le temps passe (voir `prochain`) : ferme les tours dus, et fait valoir les délais. */
  battre(maintenant) {
    if (this.clos) return;
    for (const [lien, l] of [...this.liens]) if (!l.joueur && maintenant - l.depuis >= REGLES.sePresenter) { this.liens.delete(lien); this.couper(lien, 4006, 'silence'); }
    if (!this.enPartie) {
      for (const j of [...this.joueurs]) if (!ici(j) && j.absentDepuis !== null && maintenant - j.absentDepuis >= REGLES.placeGardee) this.retirer(j);
    }
    if (this.etape === 'chargement') {
      const p = this.partie, manquent = this.joueurs.filter((j) => !j.parti && (!j.charge || !ici(j)));
      if (!manquent.length || maintenant >= p.chargeAvant) {
        this.etape = 'partie';
        p.prochainTour = maintenant;
        this.atous({ m: 'partez' });
        this.presence(maintenant);
      }
    }
    if (this.etape === 'partie') {
      const p = this.partie, perdus = this.quiManque().filter((j) => j.absentDepuis !== null && maintenant >= this.echeance(j));
      // Plus personne : la partie s'arrête là. Sinon, ceux que l'on n'attend plus laissent leur place.
      if (this.joueurs.every((j) => j.parti || (!ici(j) && perdus.includes(j)))) this.finir({ raison: 'abandonnee' });
      else {
        if (this.joueurs.some((j) => !j.parti && ici(j) && !perdus.includes(j))) for (const j of perdus) this.donnerPourParti(j);
        this.presence(maintenant);
        if (!p.attente) {
          // (Réveillé trop tard, le relais ne ferme pas dix tours d'un coup : il reprend son rythme.)
          if (maintenant - p.prochainTour > 6 * DUREE_DU_TOUR) p.prochainTour = maintenant;
          while (this.etape === 'partie' && maintenant >= p.prochainTour) { this.fermerLeTour(maintenant); p.prochainTour += DUREE_DU_TOUR; }
          if (this.etape === 'partie') this.presence(maintenant);
        }
        if (this.etape === 'partie') this.verifierLaFin(maintenant);
      }
    }
    if (!this.liens.size && maintenant - this.videDepuis >= REGLES.salonVide) this.clos = true;
  }

  /** L'heure du prochain réveil utile, ou null : rien ne presse, le salon peut dormir. */
  prochain() {
    if (this.clos) return null;
    const heures = [];
    for (const l of this.liens.values()) if (!l.joueur) heures.push(l.depuis + REGLES.sePresenter);
    const p = this.partie;
    if (this.etape === 'partie' && !p.attente) heures.push(p.prochainTour);
    if (this.etape === 'partie' && p.attente) for (const j of this.joueurs) if (!j.parti && j.absentDepuis !== null) heures.push(this.echeance(j));
    if (this.etape === 'partie' && p.finDepuis !== null) heures.push(p.finDepuis + REGLES.desaccord + 1);
    if (this.etape === 'chargement') heures.push(p.chargeAvant);
    if (!this.enPartie) for (const j of this.joueurs) if (!ici(j) && j.absentDepuis !== null) heures.push(j.absentDepuis + REGLES.placeGardee);
    if (!this.liens.size) heures.push(this.videDepuis + REGLES.salonVide);
    return heures.length ? Math.min(...heures) : null;
  }

  /** La partie en cours a-t-elle besoin que le salon reste éveillé entre deux tours ? */
  get bat() { return this.etape === 'partie' && !this.partie.attente; }

  // --- Ce qui se garde -------------------------------------------------------------------

  /** Tout sauf les tours, qui s'enregistrent à mesure (`aEnregistrer`). */
  etat() {
    const { tours, empreintes, ...partie } = this.partie || {};
    return {
      code: this.code, etape: this.etape, version: this.version, regles: this.regles, reglages: this.reglages, numero: this.numero, videDepuis: this.videDepuis,
      // (`attente` : ses ordres reçus, et pas encore dans un tour. On les garde aussi, avec le numéro du dernier.)
      joueurs: this.joueurs.map(({ lien, ...j }) => j), partie: this.partie ? partie : null,
    };
  }

  /** Les tours fermés depuis la dernière fois, qui portent des ordres : à écrire avant de les oublier. */
  aEnregistrer() { return this.neufs.splice(0); }

  /** Reprend un salon enregistré. `etat.tours` : ses tours, remis bout à bout. */
  reprendre(etat, maintenant) {
    for (const cle of ['etape', 'version', 'regles', 'reglages', 'numero', 'videDepuis']) this[cle] = etat[cle];
    this.aEcrire = true;   // (qui n'est plus là l'est depuis maintenant : cela aussi s'écrit, ou son délai recommencerait à chaque réveil)
    this.joueurs = etat.joueurs.map((j) => ({ ...j, lien: null, attente: j.attente || [], progres: maintenant, absentDepuis: j.absentDepuis ?? maintenant }));
    if (!etat.partie) return;
    this.partie = { ...etat.partie, tours: etat.tours || [], empreintes: [], attente: null };
    if (this.etape !== 'partie') return;
    const joues = new Map();   // place -> le numéro de son dernier ordre joué
    for (const [, ordres] of this.partie.tours) for (const [place, n] of ordres) if (n > (joues.get(place) || 0)) joues.set(place, n);
    for (const j of this.joueurs) { const n = joues.get(j.place) || 0; j.attente = j.attente.filter((o) => o[1] > n); j.dernierN = Math.max(j.dernierN, n); }
    // En pleine attente, aucun tour ne se ferme : le compte est juste (il s'écrit quand elle commence, et quand elle finit).
    if (etat.partie.attente) return;
    // Sinon, les tours qui portent des ordres sont tous là, mais des tours vides ont pu être fermés depuis le dernier
    // enregistrement. On repart donc assez loin pour n'en refermer aucun : ceux qui manquent sont vides, chez tous.
    const dernier = this.partie.tours.length ? this.partie.tours[this.partie.tours.length - 1][0] + 1 : 0;
    this.partie.tour = Math.max(this.partie.tour, dernier) + Math.ceil((REGLES.enregistrer * 1.5) / DUREE_DU_TOUR);
  }

  /**
   * Le dossier d'une partie finie : de quoi la rejouer à l'identique et en recalculer le résultat, sans croire personne
   * (serveur/rejouer.mjs). Aucun jeton n'y figure.
   */
  dossier() {
    const p = this.partie;
    if (!p) return null;
    return {
      protocole: PROTOCOLE, version: this.version, regles: this.regles, salon: this.code, numero: this.numero, debut: p.debut, graine: p.graine, reglages: p.reglages, places: p.places,
      pas: PAS_PAR_TOUR, tours: p.tour, journal: p.tours, empreintes: p.empreintes.map((e) => (typeof e === 'number' ? e : null)), accord: p.accord, resultat: p.resultat, ...(p.divergence ? { divergence: p.divergence } : {}),
    };
  }
}

/** Ce qu'un joueur peut dire, une fois entré. */
const MESSAGES = {
  /** L'hôte change les règles de la partie à venir : chacun redit s'il est prêt. */
  reglages(j, m) {
    if (j !== this.hote || this.enPartie) return;
    const neufs = { ...this.reglages };
    for (const cle of ['format', 'relief', 'climat', 'difficulte']) if (nomDeReglage(m[cle])) neufs[cle] = m[cle];
    if (typeof m.jeu === 'string' && Object.hasOwn(JEUX, m.jeu) && m.jeu !== neufs.jeu) {
      const { ordre } = JEUX[m.jeu];
      if (this.joueurs.length > ordre.length) { this.erreur(j.lien, 'tropDeMonde'); return; }
      neufs.jeu = m.jeu;
      this.joueurs.forEach((x, i) => { x.place = ordre[i]; });
    }
    this.reglages = neufs;
    for (const x of this.joueurs) x.pret = false;
    this.etape = 'attente';
    this.direLeSalon();
  },

  /** Son peuple, son nom, la place qu'il veut. */
  moi(j, m) {
    if (this.enPartie) return;
    if (nomDeReglage(m.civ)) j.civ = m.civ;
    if (nomLisible(m.nom)) j.nom = nomLisible(m.nom);
    if (Number.isInteger(m.place) && JEUX[this.reglages.jeu].humains.includes(m.place) && !this.joueurs.some((x) => x.place === m.place)) j.place = m.place;
    this.direLeSalon();
  },

  /** Prêt, ou plus. Après une partie, c'est aussi demander la revanche. */
  pret(j, m) {
    if (this.enPartie) return;
    j.pret = m.oui === true;
    this.direLeSalon();
  },

  commencer(j, m, maintenant) {
    if (j !== this.hote || this.enPartie) return;
    if (this.joueurs.length < 2 || this.joueurs.some((x) => !ici(x) || (x !== j && !x.pret))) { this.erreur(j.lien, 'pasPrets'); return; }
    this.commencer(maintenant);
  },

  /** Sa carte est faite, ses images sont là. */
  charge(j, m, maintenant) {
    j.charge = true;
    this.aEcrire = true;
    if (this.etape === 'chargement') this.battre(maintenant);
  },

  /** Des ordres. `n` : le numéro du premier — ce qu'il renvoie après une coupure ne compte pas deux fois. */
  o(j, m) {
    if (!this.enPartie || j.parti || j.fini || !Array.isArray(m.o) || m.o.length > REGLES.ordresParMessage || !Number.isInteger(m.n)) return;
    m.o.forEach((brut, i) => {
      const n = m.n + i;
      if (n !== j.dernierN + 1) return;
      j.dernierN = n;
      const ordre = lireOrdre(brut);
      // (Un ordre mal fait garde son numéro, sans rien demander : la suite de ses ordres reste en règle.)
      if (!ordre || j.attente.length >= REGLES.ordresParTour * 4) { this.erreur(j.lien, 'ordre', { n }); return; }
      j.attente.push([j.place, n, ordre]);
      if (ordre.type === 'quitter') j.partira = true;
    });
    if (!this.bat) this.aEcrire = true;   // (l'horloge est arrêtée : le salon peut s'endormir avant de les avoir joués)
    // (Il se rend : ses derniers ordres passent, puis on ne l'attend plus.)
    if (j.partira) { j.partira = false; j.parti = true; }
  },

  /** Où il en est, et l'empreinte de son monde à ce tour-là. */
  e(j, m, maintenant) {
    if (this.etape !== 'partie' || !Number.isInteger(m.t) || m.t < 0 || m.t >= this.partie.tour || m.t < j.tour) return;
    if (m.t > j.tour) { j.tour = m.t; j.progres = maintenant; }
    if (!j.parti && Number.isInteger(m.e) && m.t % TOURS_PAR_EMPREINTE === 0 && !j.fini) this.comparer(j, m.t, m.e);
    if (this.etape === 'partie') this.presence(maintenant);
  },

  /** La partie est finie chez lui : à quel tour, et qui gagne (le numéro d'une équipe, −1 : personne). */
  fini(j, m, maintenant) {
    if (this.etape !== 'partie' || j.fini || !Number.isInteger(m.t) || m.t < 0 || m.t >= this.partie.tour || !Number.isInteger(m.gagnant) || !Number.isInteger(m.e)) return;
    j.fini = { tour: m.t, gagnant: m.gagnant, e: m.e };
    j.tour = Math.max(j.tour, m.t);
    this.aEcrire = true;
    this.verifierLaFin(maintenant);
  },

  /** L'application passe à l'arrière-plan, ou en revient. */
  ailleurs(j, m, maintenant) {
    const oui = m.oui === true;
    if (j.ailleurs === oui) return;
    j.ailleurs = oui;
    this.aEcrire = true;
    if (oui) { if (!this.enPartie) j.pret = false; } else j.progres = maintenant;
    this.presence(maintenant);
  },

  /** Il s'en va du salon. En pleine partie, c'est se rendre. */
  partir(j) {
    if (!this.enPartie) { this.retirer(j); return; }
    const { lien } = j;
    j.lien = null; this.liens.delete(lien); this.couper(lien, 1000, 'parti');
    this.donnerPourParti(j);
  },
};
