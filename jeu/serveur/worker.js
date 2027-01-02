// ---------------------------------------------------------------------------
// Le relais chez Cloudflare : un Worker à l'entrée, un « Durable Object » par
// salon. Toute la logique est dans serveur/salon.js ; ici, il n'y a que ce qui
// touche à la plate-forme : les connexions, le sommeil, ce qui s'écrit.
//
//   wss://…/nouveau        ouvre un salon : le code arrive dans « bienvenue »
//   wss://…/salon/CODE     y entre, ou y revient
//
// Ce qui coûte, c'est le temps où un salon est éveillé. Il dort donc dès qu'il
// peut — au salon, et quand la partie attend quelqu'un : les connexions restent
// ouvertes (WebSockets « en hibernation »), une alarme le réveille s'il le
// faut. En partie, l'horloge des tours le tient éveillé.
//
// Rien ne se perd s'il est relancé (une mise à jour, une panne) : les tours qui
// portent des ordres s'écrivent AVANT de partir chez les joueurs. Les messages
// passent donc par une file, et ne partent qu'une fois les écritures demandées :
// la plate-forme les retient alors tant qu'elles ne sont pas sûres.
// ---------------------------------------------------------------------------

import { DurableObject } from 'cloudflare:workers';
import { Salon as Logique, REGLES } from './salon.js';
import { sceller } from './dossier.js';
import { codeNeuf, lireCode } from '../js/salon-forme.js';

/** Un nombre entre 0 et 1 que personne ne peut deviner : les codes et les jetons en viennent. */
const alea = () => { const [a, b] = crypto.getRandomValues(new Uint32Array(2)); return ((a >>> 5) * 67108864 + (b >>> 6)) / 9007199254740992; };

const cleDuTour = (numero, tour) => `tour:${numero}:${String(tour).padStart(6, '0')}`;

export class Salon extends DurableObject {
  constructor(ctx, env) {
    super(ctx, env);
    this.logique = null;        // le salon, ou null : il n'y en a pas à ce code
    this.sortie = [];           // ce qui partira quand tout sera écrit
    this.minuterie = null;      // l'horloge des tours, en partie
    this.alarme = null;         // l'heure du réveil demandé
    this.garde = 0;             // le numéro de la dernière partie dont le dossier est rangé
    this.ecritA = 0;            // quand l'état a été écrit pour la dernière fois
    // (« ping » reçoit « pong » sans réveiller le salon.)
    ctx.setWebSocketAutoResponse(new WebSocketRequestResponsePair('ping', 'pong'));
    ctx.blockConcurrencyWhile(() => this.reveiller());
  }

  outils() {
    return {
      alea, maintenant: Date.now(),
      envoyer: (ws, message) => { this.sortie.push([ws, message]); },
      couper: (ws, code, raison) => { this.sortie.push([ws, null, code, raison]); },
    };
  }

  /**
   * Relit ce qui est écrit : après un sommeil, ou une relance. Les connexions qui ont tenu retrouvent leur joueur. Ce qui l'a
   * réveillé suit aussitôt, et fera le reste (`suivre`) : demander un autre réveil d'ici annulerait celui qui sonne.
   */
  async reveiller() {
    const etat = await this.ctx.storage.get('etat');
    if (!etat) return;
    const tours = etat.partie ? [...(await this.ctx.storage.list({ prefix: `tour:${etat.numero}:` }))].map(([cle, ordres]) => [Number(cle.split(':')[2]), ordres]) : [];
    this.garde = etat.garde || 0;
    this.alarme = await this.ctx.storage.getAlarm();
    this.logique = new Logique(etat.code, { ...this.outils(), etat: { ...etat, tours } });
    const maintenant = Date.now();
    for (const ws of this.ctx.getWebSockets()) { const a = ws.deserializeAttachment(); if (a) this.logique.rattacher(ws, a.jeton, maintenant); }
    this.logique.presence(maintenant);
  }

  async fetch(requete) {
    const { pathname } = new URL(requete.url), [, ou, code] = pathname.split('/');
    if (ou === 'nouveau' && this.logique) { await this.suivre(); return new Response('pris', { status: 409 }); }   // (ce code sert déjà : le Worker en tire un autre)
    const [client, serveur] = Object.values(new WebSocketPair());
    if (ou !== 'nouveau' && !this.logique) {
      // Pas de salon à ce code. On l'ouvre quand même, pour le dire : un refus net se lirait comme une panne.
      serveur.accept();
      serveur.send(JSON.stringify({ m: 'erreur', quoi: 'introuvable' }));
      serveur.close(4007, 'introuvable');
      return new Response(null, { status: 101, webSocket: client });
    }
    this.logique ||= new Logique(code, this.outils());
    this.ctx.acceptWebSocket(serveur);
    serveur.serializeAttachment({ jeton: null });
    this.logique.connecter(serveur, Date.now());
    await this.suivre();
    return new Response(null, { status: 101, webSocket: client });
  }

  async webSocketMessage(ws, texte) {
    const l = this.logique;
    if (!l) { ws.close(4007, 'introuvable'); return; }
    const avant = l.liens.get(ws)?.joueur;
    if (texte === 'ping') ws.send('pong'); else l.recevoir(ws, texte, Date.now());   // (d'ordinaire la plate-forme a déjà répondu au « ping »)
    // (Qui il est se garde avec sa connexion : le salon peut s'endormir.)
    const joueur = l.liens.get(ws)?.joueur;
    if (joueur && joueur !== avant) ws.serializeAttachment({ jeton: joueur.jeton });
    await this.suivre();
  }

  async webSocketClose(ws, code) {
    try { ws.close([1004, 1005, 1006, 1015].includes(code) ? 1000 : code); } catch { /* déjà fermée */ }
    if (!this.logique) return;
    this.logique.fermer(ws, Date.now());
    await this.suivre();
  }
  webSocketError(ws) { return this.webSocketClose(ws, 1006); }

  async alarm() {
    this.alarme = null;
    if (!this.logique) { for (const ws of this.ctx.getWebSockets()) ws.close(4006, 'silence'); return; }   // (quelqu'un a ouvert un salon sans jamais y entrer)
    this.logique.battre(Date.now());
    await this.suivre();
  }

  /** Après chaque événement : écrire, puis envoyer, puis se faire réveiller à l'heure dite. */
  async suivre() {
    const l = this.logique, maintenant = Date.now(), { storage } = this.ctx;
    for (const [tour, ordres] of l.aEnregistrer()) storage.put(cleDuTour(l.numero, tour), ordres);
    if (l.aEcrire || (l.bat && maintenant - this.ecritA >= REGLES.enregistrer)) { l.aEcrire = false; this.ecrire(maintenant); }
    this.partir();
    if (l.clos) { this.logique = null; clearTimeout(this.minuterie); this.alarme = null; await storage.deleteAll(); return; }

    clearTimeout(this.minuterie);
    const t = l.prochain();
    if (l.bat && t !== null) {
      this.minuterie = setTimeout(() => { l.battre(Date.now()); this.ctx.waitUntil(this.suivre()); }, Math.max(0, t - maintenant));
      // (Et si l'objet disparaissait en pleine partie, tout le monde parti ? Une alarme lointaine viendrait fermer le salon.)
      if (this.alarme === null || this.alarme < maintenant) this.reveilA(maintenant + REGLES.salonVide);
    } else if (this.alarme !== t) this.reveilA(t);

    if (l.etape === 'fin' && this.garde !== l.numero) { this.garde = l.numero; this.ecrire(maintenant); await this.ranger(l.dossier()); }
  }

  reveilA(t) { this.alarme = t; if (t === null) this.ctx.storage.deleteAlarm(); else this.ctx.storage.setAlarm(t); }
  ecrire(maintenant) { this.ecritA = maintenant; this.ctx.storage.put('etat', { ...this.logique.etat(), garde: this.garde }); }

  /** Vide la file. Le même message va à tous : il ne se met en texte qu'une fois. */
  partir() {
    let dernier = null, texte = '';
    for (const [ws, message, code, raison] of this.sortie.splice(0)) {
      try {
        if (message === null) { ws.close(code, raison); continue; }
        if (message !== dernier) { dernier = message; texte = JSON.stringify(message); }
        ws.send(texte);
      } catch { /* la connexion vient de tomber : sa fermeture arrive */ }
    }
  }

  /** Une partie finie. Avec un rangement (DOSSIERS, voir wrangler.toml), son dossier signé y va ; et les tours de la précédente s'effacent. */
  async ranger(dossier) {
    if (this.env.DOSSIERS) {
      const scelle = await sceller(dossier, this.env.SECRET_DOSSIERS || '');
      await this.env.DOSSIERS.put(`${new Date(dossier.debut).toISOString().slice(0, 10)}/${dossier.salon}-${dossier.debut}-${dossier.numero}.json`, scelle);
    }
    const vieux = [...(await this.ctx.storage.list({ prefix: `tour:${dossier.numero - 1}:` })).keys()];
    for (let i = 0; i < vieux.length; i += 128) this.ctx.storage.delete(vieux.slice(i, i + 128));
  }
}

const refus = (code, texte) => new Response(`${texte}\n`, { status: code, headers: { 'content-type': 'text/plain; charset=utf-8' } });

export default {
  async fetch(requete, env) {
    const url = new URL(requete.url), demande = /^\/salon\/([^/]{1,12})$/.exec(url.pathname);
    if (url.pathname !== '/nouveau' && !demande) return url.pathname === '/' ? refus(200, 'Relais des parties en ligne') : refus(404, 'Rien ici');
    if ((requete.headers.get('Upgrade') || '').toLowerCase() !== 'websocket') return refus(426, 'Une WebSocket est attendue');
    // D'où l'on joue (ORIGINES : l'application et la page du jeu). Un navigateur dit toujours vrai là-dessus : une autre page ne peut pas se servir du relais.
    const origine = requete.headers.get('Origin');
    if (env.ORIGINES && origine && !env.ORIGINES.split(',').map((o) => o.trim()).includes(origine)) return refus(403, 'Origine refusée');
    // Trop de connexions depuis la même adresse : personne n'essaie tous les codes un par un.
    if (env.DEBIT && !(await env.DEBIT.limit({ key: requete.headers.get('CF-Connecting-IP') || 'inconnue' })).success) return refus(429, 'Trop de connexions, réessayez dans une minute');

    if (demande) {
      let code = null;
      try { code = lireCode(decodeURIComponent(demande[1])); } catch { /* une adresse mal écrite */ }
      if (!code) return refus(404, 'Ce n’est pas un code');
      return env.SALON.getByName(code).fetch(new Request(new URL(`/salon/${code}`, url), requete));
    }
    for (let essai = 0; essai < 8; essai++) {
      const code = codeNeuf(alea), reponse = await env.SALON.getByName(code).fetch(new Request(new URL(`/nouveau/${code}`, url), requete));
      if (reponse.status !== 409) return reponse;
    }
    return refus(503, 'Plus de code libre');
  },
};
