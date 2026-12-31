// Un joueur en ligne sans écran : le vrai salon (js/en-ligne.js), le vrai monde, une connexion capricieuse, et des ordres
// donnés au hasard. Le temps passe `allure` fois plus vite, pour lui comme pour le relais.
import { Salon } from '../../js/en-ligne.js';
import { optionsDuMonde } from '../../js/partie-en-ligne.js';
import { World } from '../../js/game.js';
import { empreinteDuJeu } from '../../js/empreinte.js';
import { Hasard, ordreAuHasard } from './au-hasard.mjs';

/** Une WebSocket qui traîne : chaque message met `latence` ± `gigue` millisecondes (de jeu) à passer, sans jamais en doubler un autre. */
export function priseLente(adresse, { latence, gigue, allure, hasard }) {
  const ws = new WebSocket(adresse), prise = { get readyState() { return ws.readyState; }, onopen: null, onmessage: null, onclose: null };
  // (Une file : à chaque échéance, le plus ancien passe — deux minuteries de même heure peuvent sonner dans le désordre.)
  const file = () => { let libre = 0; const en = []; return (f) => { const t = performance.now(), quand = Math.max(libre, t + (latence + (hasard.suivant() ** 3) * gigue) / allure); libre = quand; en.push(f); setTimeout(() => en.shift()(), quand - t); }; };
  const aller = file(), retour = file();
  ws.onopen = () => prise.onopen?.();
  ws.onmessage = (e) => retour(() => prise.onmessage?.({ data: e.data }));
  ws.onclose = (e) => retour(() => prise.onclose?.({ code: e.code, reason: e.reason }));
  ws.onerror = () => {};
  prise.send = (texte) => aller(() => { if (ws.readyState === 1) ws.send(texte); });
  prise.close = () => aller(() => ws.close());   // (après ce qu'il vient de dire)
  prise.casser = () => { ws.onmessage = null; ws.close(); prise.onclose?.({ code: 1006 }); };
  return prise;
}

export class ClientSimule {
  constructor(nom, { relais, allure, latence = 40, gigue = 40, graine = 1, cadence = 0.8, civ = 'hasard', stockage = null, imagesParSeconde = 60, regles = empreinteDuJeu }) {
    Object.assign(this, { nom, allure, cadence, imagesParSeconde });
    this.hasard = new Hasard(graine); this.choix = new Hasard(graine * 31);
    this.memoire = stockage || (() => { const m = new Map(); return { getItem: (k) => m.get(k) ?? null, setItem: (k, v) => m.set(k, v), removeItem: (k) => m.delete(k) }; })();
    this.salon = new Salon({ relais, nom, civ, stockage: this.memoire, regles, maintenant: () => performance.now() * allure, ouvrir: (a) => (this.prise = priseLente(a, { latence, gigue, allure, hasard: this.hasard })) });
    this.attentes = []; this.effets = 0; this.arrets = 0; this.calcul = 0; this.pas = 0; this.quoi = [];
    this.salon.sur('depart', (partie) => { this.partie = partie; this.w = partie.brancher(new World(optionsDuMonde(partie.depart))).world; this.salon.charge(); });
    // (Qui l'on attend se note quand le relais le dit : sur une machine chargée, l'attente est finie avant qu'on la regarde.)
    this.salon.sur('partie', (m) => { this.quoi.push(m.m); if (m.m === 'attente') this.attentes.push(m.qui.map((q) => q.place)); });
    this.dernier = performance.now(); this.prochain = 0;
    this.battement = setInterval(() => this.image(), 1000 / imagesParSeconde);
  }
  image() {
    const t = performance.now(), dt = Math.min(0.25, ((t - this.dernier) / 1000) * this.allure);
    this.dernier = t;
    const p = this.partie;
    if (!p || !p.world) return;
    const n = p.avancer(dt);
    this.calcul += performance.now() - t; this.pas += n;
    p.world.events.length = 0;
    if (this.muet || !p.partie || p.arretee || p.rattrape || t * this.allure < this.prochain) return;
    this.prochain = t * this.allure + (this.choix.suivant() * 2000) / this.cadence;
    const o = ordreAuHasard(p.world, p.place, this.choix);
    if (o && !['raser', 'renvoyer', 'cloche'].includes(o.type)) p.donner({ ...o, place: p.place }, () => { this.effets++; });
  }
  arreter() { clearInterval(this.battement); this.salon.finir('parti'); }
  /** Le téléphone tue l'application : plus rien en mémoire, sauf ce qui est sur le disque. */
  tuer() { clearInterval(this.battement); clearInterval(this.salon.veille); clearTimeout(this.salon.minuterie); this.salon.fini = 'tue'; this.prise.casser(); }
}

export const attendre = async (quoi, max = 20000) => { const t = Date.now(); while (!quoi()) { if (Date.now() - t > max) return false; await new Promise((ok) => setTimeout(ok, 5)); } return true; };
