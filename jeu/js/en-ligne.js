// ---------------------------------------------------------------------------
// Le salon, vu d'un appareil : la connexion au relais, et ce qu'on y fait.
//
//   creer()            ouvre un salon neuf : le relais en donne le code ;
//   rejoindre(code)    entre dans celui d'un ami ;
//   reprendre()        revient dans celui que l'on a quitté malgré soi — une
//                      coupure, l'application fermée par le téléphone.
//
// La connexion se rétablit toute seule tant que l'on n'a pas quitté : le relais
// reconnaît chacun à un jeton, gardé sur l'appareil, et lui renvoie les tours
// qui lui manquent (js/partie-en-ligne.js les joue).
//
// Rien ici ne touche à la page : les écrans (js/en-ligne-ecrans.js) s'abonnent.
// ---------------------------------------------------------------------------

import { PROTOCOLE, lireCode } from './salon-forme.js';
import { PartieEnLigne } from './partie-en-ligne.js';
import { empreinteDuJeu } from './empreinte.js';

/** La version du jeu que l'on annonce : elle ne sert qu'à dire lequel des deux appareils doit se mettre à jour — l'empreinte des règles décide. */
export const VERSION_DU_JEU = '1.0';

const CLE = 'enligne';              // ce que l'appareil retient du salon en cours : { code, jeton, relais, quand }
const VALABLE = 3 * 3600000;        // … et combien de temps
const SILENCE = 12000;              // sans rien recevoir pendant ce temps, la connexion est tenue pour morte
const PING = 5000;
const REPRISES = [300, 1000, 2000, 4000, 5000];   // entre deux essais, de plus en plus long

/** Le relais a fermé, et dit pourquoi : inutile de revenir. */
const SANS_RETOUR = { 1000: 'parti', 4001: 'version', 4002: 'ailleurs', 4003: 'complet', 4004: 'remplace', 4005: 'commencee', 4007: 'introuvable', 4008: 'debit' };

const stockageDIci = () => { try { return globalThis.localStorage || null; } catch { return null; } };

export class Salon {
  /**
   * `relais` : son adresse (wss://…). `nom`, `civ` : comment on se présente. `ouvrir(adresse)` : une WebSocket ; `stockage` : ce qui
   * tient lieu de localStorage ; `maintenant()` : des millisecondes. Les essais donnent les leurs.
   */
  constructor({ relais, nom = '', civ = 'hasard', ouvrir = (a) => new WebSocket(a), stockage = stockageDIci(), maintenant = () => performance.now(), regles = empreinteDuJeu }) {
    Object.assign(this, { relais: relais.replace(/\/+$/, ''), nom, civ, ouvrir, stockage, maintenant, regles });
    this.code = null; this.jeton = null;
    this.vue = null;            // le dernier état du salon (message « salon »)
    this.partie = null;         // PartieEnLigne, dès que le relais en ouvre une
    this.prise = null;          // la connexion
    this.coupee = false;        // on l'avait, on l'a perdue, on la cherche
    this.fini = null;           // pourquoi l'on n'y est plus
    this.essais = 0; this.octets = { recus: 0, envoyes: 0, messagesRecus: 0, messagesEnvoyes: 0 };
    this.abonnes = new Map();
  }

  /** `quoi` : 'salon' (il a changé), 'depart' (une partie s'ouvre), 'partie' (un message la concerne), 'coupure', 'erreur', 'fini'. */
  sur(quoi, f) { if (!this.abonnes.has(quoi)) this.abonnes.set(quoi, new Set()); this.abonnes.get(quoi).add(f); return () => this.abonnes.get(quoi).delete(f); }
  dire(quoi, ...x) { for (const f of [...(this.abonnes.get(quoi) || [])]) f(...x); }

  // --- Ouvrir, rejoindre, revenir -----------------------------------------------

  creer() { this.code = null; this.jeton = null; this.connecter(); return this; }

  rejoindre(code) {
    const lu = lireCode(code);
    if (!lu) return false;
    const garde = Salon.garde(this.relais, this.stockage);
    this.code = lu;
    this.jeton = garde && garde.code === lu ? garde.jeton : null;   // (le lien d'un salon où l'on était déjà : on y reprend sa place)
    this.connecter();
    return true;
  }

  reprendre() {
    const garde = Salon.garde(this.relais, this.stockage);
    if (!garde) return false;
    this.code = garde.code; this.jeton = garde.jeton;
    this.connecter();
    return true;
  }

  /** Le salon que cet appareil a quitté sans le vouloir, s'il y en a un : { code, jeton }. */
  static garde(relais, stockage = stockageDIci()) {
    try {
      const g = JSON.parse(stockage.getItem(CLE));
      return g && lireCode(g.code) === g.code && typeof g.jeton === 'string' && g.relais === relais.replace(/\/+$/, '') && Date.now() - g.quand < VALABLE ? g : null;
    } catch { return null; }
  }
  garder() { try { this.stockage.setItem(CLE, JSON.stringify({ code: this.code, jeton: this.jeton, relais: this.relais, quand: Date.now() })); } catch { /* rien à garder, ou pas où */ } }
  oublier() { try { this.stockage.removeItem(CLE); } catch { /* … */ } }

  // --- La connexion -----------------------------------------------------------------

  connecter() {
    clearTimeout(this.minuterie);
    if (this.fini) return;
    let prise;
    try { prise = this.ouvrir(`${this.relais}/${this.code ? `salon/${this.code}` : 'nouveau'}`); } catch { this.perdre(null); return; }
    this.prise = prise;
    this.entendu = this.maintenant();
    prise.onopen = () => {
      if (this.prise !== prise) return;
      this.entendu = this.maintenant();
      const p = this.partie;
      this.envoyer({ m: 'entrer', protocole: PROTOCOLE, version: VERSION_DU_JEU, regles: this.regles(), nom: this.nom, civ: this.civ, ...(this.jeton ? { jeton: this.jeton } : {}), ...(p ? { partie: p.numero, depuis: p.recus } : {}) });
    };
    prise.onmessage = (e) => {
      if (this.prise !== prise) return;
      this.entendu = this.maintenant();
      if (e.data === 'pong') return;
      this.octets.recus += e.data.length; this.octets.messagesRecus++;
      let m = null;
      try { m = JSON.parse(e.data); } catch { return; }
      this.recevoir(m);
    };
    prise.onclose = (e) => { if (this.prise === prise) this.perdre(e.code); };
    prise.onerror = () => { /* suivi d'un « close » */ };
    clearInterval(this.veille);
    this.veille = setInterval(() => this.veiller(), 1000);
  }

  /** La connexion est tombée. Sauf si le relais a dit pourquoi, on y revient. */
  perdre(code) {
    if (this.prise) { const { prise } = this; this.prise = null; prise.onclose = prise.onmessage = prise.onopen = null; try { prise.close(); } catch { /* déjà */ } }
    if (this.fini) return;
    if (SANS_RETOUR[code]) { this.finir(SANS_RETOUR[code]); return; }
    // (Jamais entré : ni code ni place à retrouver. On essaie quelques fois, puis on dit que le relais ne répond pas.)
    if (!this.jeton && this.essais >= 3) { this.finir('injoignable'); return; }
    if (!this.coupee) { this.coupee = true; this.dire('coupure', true); }
    this.minuterie = setTimeout(() => this.connecter(), REPRISES[Math.min(this.essais++, REPRISES.length - 1)]);
  }

  veiller() {
    const t = this.maintenant();
    if (!this.prise) return;
    if (t - this.entendu > SILENCE) { this.perdre(null); return; }
    if (t - this.entendu > PING && this.prise.readyState === 1) this.prise.send('ping');
  }

  /** De retour à l'écran, ou le réseau revient : on n'attend pas la fin du délai. */
  reveiller() {
    if (this.fini) return;
    this.essais = 0;
    if (!this.prise) this.connecter();
    else if (this.prise.readyState === 1) { this.entendu = Math.max(this.entendu, this.maintenant() - SILENCE + 3000); this.prise.send('ping'); }   // (si elle est morte, on le saura dans trois secondes)
  }

  envoyer(message) {
    if (!this.prise || this.prise.readyState !== 1) return false;
    const texte = JSON.stringify(message);
    this.octets.envoyes += texte.length; this.octets.messagesEnvoyes++;
    this.prise.send(texte);
    return true;
  }

  recevoir(m) {
    switch (m.m) {
      case 'bienvenue':
        this.code = m.code; this.jeton = m.jeton; this.essais = 0;
        this.garder();
        this.entre = true;
        if (this.coupee) { this.coupee = false; this.dire('coupure', false); }
        if (this.absent) this.envoyer({ m: 'ailleurs', oui: true });
        if (this.partie && this.partie.world && !this.partie.partie) this.envoyer({ m: 'charge' });
        break;
      case 'salon': this.vue = m; this.dire('salon', m); break;
      case 'depart':
        this.partie = new PartieEnLigne(m, { envoyer: (x) => this.envoyer(x), maintenant: this.maintenant });
        this.dire('depart', this.partie);
        break;
      case 'erreur':
        if (m.quoi === 'ordre' && this.partie) this.partie.recevoir(m); else { this.derniereErreur = m; this.dire('erreur', m.quoi, m); }
        break;
      default:
        if (!this.partie) return;
        if (m.m === 't' && m.t > this.partie.recus) { this.perdre(null); return; }   // (un trou dans les tours : on rouvre la connexion, le relais renverra ce qui manque)
        this.partie.recevoir(m);
        if (m.m === 'journal' && Number.isInteger(m.n)) this.partie.renouer(m.n);
        if (m.m !== 't') this.dire('partie', m);
    }
  }

  // --- Ce que l'on fait au salon --------------------------------------------------------

  regler(r) { this.envoyer({ m: 'reglages', ...r }); }
  sePresenter({ nom, civ, place }) {
    if (nom !== undefined) this.nom = nom;
    if (civ !== undefined) this.civ = civ;
    this.envoyer({ m: 'moi', ...(nom !== undefined ? { nom } : {}), ...(civ !== undefined ? { civ } : {}), ...(place !== undefined ? { place } : {}) });
  }
  pret(oui) { this.envoyer({ m: 'pret', oui }); }
  commencer() { this.envoyer({ m: 'commencer' }); }
  /** Le monde est fait, ses images sont là. */
  charge() { this.envoyer({ m: 'charge' }); }
  /** L'application passe à l'arrière-plan, ou en revient. */
  ailleurs(oui) { if (this.absent === oui) return; this.absent = oui; this.envoyer({ m: 'ailleurs', oui }); if (!oui) this.reveiller(); }

  /** On s'en va, pour de bon. En pleine partie, c'est se rendre. */
  quitter() { this.envoyer({ m: 'partir' }); this.finir('parti'); }

  finir(pourquoi) {
    if (this.fini) return;
    this.fini = pourquoi;
    clearInterval(this.veille); clearTimeout(this.minuterie);
    // (Remplacé, parti, refusé : il n'y a plus rien à reprendre. Ouvert sur un autre appareil : c'est l'autre qui garde la place.)
    if (pourquoi !== 'injoignable') this.oublier();
    if (this.prise) { const { prise } = this; this.prise = null; prise.onclose = prise.onmessage = null; try { prise.close(1000); } catch { /* déjà */ } }
    if (this.partie && !this.partie.verdict) this.partie.rompue = pourquoi;   // (elle continue sans nous : le monde d'ici s'arrête là)
    this.dire('fini', pourquoi);
  }
}
