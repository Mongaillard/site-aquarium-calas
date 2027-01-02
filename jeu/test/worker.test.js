// Le relais chez Cloudflare (serveur/worker.js), sans Cloudflare : une fausse plate-forme, juste assez vraie pour l'endormir, le
// relancer, et regarder dans quel ordre il écrit et il envoie. (Pour le vrai moteur : test/relais.test.mjs.)
// Lancement : node test/worker.test.js

import { register } from 'node:module';
import { mock } from 'node:test';
import { PROTOCOLE, DUREE_DU_TOUR, lireCode } from '../js/salon-forme.js';
import { REGLES } from '../serveur/salon.js';
import { ouvrir } from '../serveur/dossier.js';

let failures = 0;
function check(label, condition, detail = '') {
  if (!condition) failures++;
  console.log(`[${condition ? '  ok  ' : ' FAIL '}] ${label}${detail ? ' — ' + detail : ''}`);
}

// --- La fausse plate-forme -----------------------------------------------------
register(`data:text/javascript,${encodeURIComponent(`export async function resolve(quoi, ou, suite) {
  if (quoi !== 'cloudflare:workers') return suite(quoi, ou);
  return { shortCircuit: true, url: 'data:text/javascript,' + encodeURIComponent('export class DurableObject { constructor(ctx, env) { this.ctx = ctx; this.env = env; } }') };
}`)}`);
mock.timers.enable({ apis: ['setTimeout', 'Date'], now: 1.8e12 });

class Prise {   // (un bout de WebSocket : ce qu'il envoie arrive à l'autre)
  constructor() { this.recus = []; this.ferme = null; this.jointe = null; }
  accept() {} send(texte) { if (this.ferme) throw new Error('fermée'); this.trace?.push(`envoi ${JSON.parse(texte).m} ${JSON.parse(texte).t ?? ''}`.trim()); this.autre.recus.push(JSON.parse(texte)); }
  close(code) { if (!this.ferme) this.ferme = this.autre.ferme = code; }
  serializeAttachment(a) { this.jointe = JSON.stringify(a); } deserializeAttachment() { return JSON.parse(this.jointe); }
}
globalThis.WebSocketPair = class { constructor() { this[0] = new Prise(); this[1] = new Prise(); this[0].autre = this[1]; this[1].autre = this[0]; } };
globalThis.WebSocketRequestResponsePair = class {};
globalThis.Response = class { constructor(texte, { status = 200, webSocket = null } = {}) { Object.assign(this, { texte, status, webSocket }); } };
const { default: entree, Salon } = await import('../serveur/worker.js');

const patience = async () => { for (let i = 0; i < 40; i++) await null; };
/** Un objet de Cloudflare : ce qu'il garde (`cles`, l'alarme) survit au sommeil ; le reste, non. */
class Objet {
  constructor(env) { this.env = env; this.cles = new Map(); this.alarme = null; this.trace = []; this.prises = []; this.naitre(); }
  naitre() {
    const o = this, noter = (quoi) => o.trace.push(quoi);
    this.ctx = {
      storage: {
        get: async (c) => structuredClone(o.cles.get(c)), put: async (c, v) => { o.cles.set(c, structuredClone(v)); noter(`écrit ${c}`); },
        delete: async (cs) => { for (const c of [cs].flat()) o.cles.delete(c); }, deleteAll: async () => { o.cles.clear(); o.alarme = null; },
        list: async ({ prefix }) => new Map([...o.cles].filter(([c]) => c.startsWith(prefix)).sort(([a], [b]) => (a < b ? -1 : 1)).map(([c, v]) => [c, structuredClone(v)])),
        deleteAlarm: async () => { o.alarme = null; }, getAlarm: async () => o.alarme, setAlarm: async (t) => { o.alarme = t; noter('réveil'); },
      },
      acceptWebSocket: (ws) => { ws.trace = o.trace; o.prises.push(ws); }, getWebSockets: () => o.prises.filter((p) => !p.ferme),
      setWebSocketAutoResponse() {}, waitUntil() {}, blockConcurrencyWhile: (f) => { this.pret = f(); },
    };
    this.vivant = new Salon(this.ctx, this.env);
  }
  async fetch(requete) { await this.eveil(); const r = await this.vivant.fetch(requete); await patience(); return r; }
  /** Rien ne se passe depuis dix secondes : l'objet quitte la mémoire, les connexions tiennent. */
  async dormir() { clearTimeout(this.vivant?.minuterie); this.vivant = null; }
  /** Il ne se réveille que pour quelque chose. */
  async eveil() { if (!this.vivant) this.naitre(); await this.pret; await patience(); return this.vivant; }
  /** Une panne, une mise à jour : les connexions tombent aussi. */
  async relancer() { for (const p of this.prises) p.close(1012); this.prises = []; await this.dormir(); }
  /** L'alarme. (La vraie plate-forme l'annule si, en se réveillant, l'objet en demande déjà une autre.) */
  async sonner() {
    const t = this.alarme;
    if (t === null || t > Date.now()) return;
    await this.eveil();
    if (this.alarme !== t) return;
    this.alarme = null; await this.vivant.alarm(); await patience();
  }
}
function plateforme(plus = {}) {
  const objets = new Map(), env = { SALON: { getByName: (nom) => { if (!objets.has(nom)) objets.set(nom, new Objet(env)); return objets.get(nom); } }, ...plus };
  const p = { objets, env };
  p.demander = (chemin, tetes = {}) => entree.fetch(new Request(`https://relais.exemple${chemin}`, { headers: { 'x-upgrade': 'websocket', ...tetes } }), env);
  p.entrer = async (chemin, nom, suite = {}) => {
    const { webSocket: ws } = await p.demander(chemin), c = { ws, nom };
    c.objet = [...objets.values()].find((o) => o.prises.includes(ws.autre));
    c.dire = async (m) => { await (await c.objet.eveil()).webSocketMessage(ws.autre, JSON.stringify(m)); await patience(); };
    c.recu = (m) => ws.recus.filter((x) => x.m === m); c.dernier = (m) => c.recu(m).pop();
    c.tomber = async () => { ws.autre.ferme = 1006; await (await c.objet.eveil()).webSocketClose(ws.autre, 1006); await patience(); };
    if (c.objet) await c.dire({ m: 'entrer', protocole: PROTOCOLE, version: '1.0', regles: 7, nom, ...suite });
    return c;
  };
  /** Le temps passe, tour par tour ; ceux qui jouent disent où ils en sont. */
  p.passer = async (ms, joueurs = []) => {
    for (let t = 0; t < ms; t += DUREE_DU_TOUR) {
      mock.timers.tick(DUREE_DU_TOUR); await patience();
      for (const o of objets.values()) await o.sonner();
      if (t % 1500 === 0) for (const j of joueurs) { const tour = j.dernier('t'); if (tour) await j.dire({ m: 'e', t: tour.t }); }
    }
  };
  return p;
}
// (Request refuse l'en-tête « Upgrade » à qui n'est pas un navigateur : on la lui souffle.)
{ const lire = Headers.prototype.get; Headers.prototype.get = function get(nom) { return lire.call(this, nom.toLowerCase() === 'upgrade' ? 'x-upgrade' : nom); }; }

console.log('=== Le relais chez Cloudflare ===\n--- À l’entrée ---');
{
  const p = plateforme({ ORIGINES: 'capacitor://localhost, https://jeu.exemple', DEBIT: { limit: async ({ key }) => ({ success: key !== '6.6.6.6' }) } });
  check('ce qui n’est pas une connexion au jeu est renvoyé', (await p.demander('/')).status === 200 && (await p.demander('/autre')).status === 404 && (await p.demander('/nouveau', { 'x-upgrade': 'non' })).status === 426 && (await p.demander('/salon/OOO')).status === 404 && (await p.demander('/salon/%')).status === 404);
  check('une autre page ne peut pas s’en servir ; l’application, si', (await p.demander('/nouveau', { origin: 'https://ailleurs.exemple' })).status === 403 && (await p.demander('/nouveau', { origin: 'capacitor://localhost' })).status === 101);
  check('trop de connexions de la même adresse : non', (await p.demander('/nouveau', { 'cf-connecting-ip': '6.6.6.6' })).status === 429);
  const c = await p.entrer('/salon/BCDFG', 'ana');
  check('un code où il n’y a personne : on le dit, et rien ne s’écrit', c.ws.recus[0]?.quoi === 'introuvable' && c.ws.ferme === 4007 && [...p.objets.values()].every((o) => o.cles.size === 0));
}

console.log('--- Une partie, ses sommeils, une panne ---');
{
  const p = plateforme({ DOSSIERS: { ranges: new Map(), async put(nom, texte) { this.ranges.set(nom, texte); } }, SECRET_DOSSIERS: 'secret d’essai' });
  const ana = await p.entrer('/nouveau', 'Ana'), code = ana.dernier('bienvenue').code, o = ana.objet;
  check('un salon s’ouvre, à son code', lireCode(code) === code && p.objets.get(code) === o);
  await o.dormir();
  let bo = await p.entrer(`/salon/${code.toLowerCase()}`, 'Bo');
  check('il s’endort, un ami arrive : il se réveille, et tout le monde y est', ana.dernier('salon').joueurs.map((j) => j.nom).join() === 'Ana,Bo' && bo.dernier('salon').toi === 1);
  await bo.dire({ m: 'pret', oui: true }); await o.dormir(); await ana.dire({ m: 'commencer' });
  await ana.dire({ m: 'charge' }); await o.dormir(); await bo.dire({ m: 'charge' });
  check('il s’endort pendant que l’un charge : il se souvient que l’autre est prêt', ana.recu('partez').length === 1 && bo.recu('partez').length === 1);
  await p.passer(3000, [ana, bo]);
  o.trace.length = 0;
  await ana.dire({ m: 'o', n: 1, o: [{ type: 'cloche' }] });
  await p.passer(DUREE_DU_TOUR * 2);
  const avec = bo.recu('t').find((x) => x.o), ecrit = o.trace.findIndex((x) => x.startsWith('écrit tour:1:')), envoi = o.trace.indexOf(`envoi t ${avec?.t}`);
  check('un tour qui porte des ordres s’écrit avant de partir', !!avec && ecrit >= 0 && ecrit < envoi, `${o.trace[ecrit]}, puis ${o.trace[envoi]}`);
  o.trace.length = 0;
  await p.passer(60000, [ana, bo]);
  const ecritures = o.trace.filter((x) => !x.startsWith('envoi')).length;
  check('une minute sans ordre : quelques écritures, pas une par tour', ecritures <= 8 && bo.recu('t').length > 400, `${ecritures} écritures, ${o.trace.length - ecritures} envois`);

  await bo.tomber();
  check('l’un tombe : la partie attend, et plus rien ne tient l’objet éveillé', ana.recu('attente').length === 1 && !o.vivant.logique.bat && o.alarme > Date.now() + 30000);
  const avant = ana.dernier('t').t;
  await p.passer(9000); await ana.dire({ m: 'o', n: 2, o: [{ type: 'cloche' }] }); await o.dormir();
  await ana.dire({ m: 'o', n: 3, o: [{ type: 'cloche' }] }); await o.dormir();
  bo = await p.entrer(`/salon/${code}`, 'Bo', { jeton: bo.dernier('bienvenue').jeton, partie: 1, depuis: avant + 1 });
  await p.passer(450);
  const suite = ana.recu('t').filter((x) => x.t > avant);
  check('il a dormi deux fois en attendant : la partie reprend au tour suivant, avec les ordres donnés entre-temps', suite[0]?.t === avant + 1 && JSON.stringify(suite[0].o?.map((x) => x[1])) === '[2,3]' && ana.ws.ferme === null, JSON.stringify(suite[0]));

  await p.passer(6000, [ana, bo]);
  await ana.dire({ m: 'o', n: 4, o: [{ type: 'cloche' }] }); await p.passer(300); 
  const dernier = Math.max(ana.dernier('t').t, bo.dernier('t').t), jetons = [ana, bo].map((c) => c.dernier('bienvenue').jeton);
  await o.relancer();
  const [ana2, bo2] = [await p.entrer(`/salon/${code}`, 'Ana', { jeton: jetons[0], partie: 1, depuis: dernier + 1 }), await p.entrer(`/salon/${code}`, 'Bo', { jeton: jetons[1], partie: 1, depuis: 0 })];
  const journal = bo2.recu('journal'), ordres = journal.flatMap((m) => m.t.flatMap(([, l]) => l.map((x) => x[1])));
  check('une panne en pleine partie : les ordres sont tous là, dans l’ordre', ordres.join() === '1,2,3,4' && journal.at(-1).a > dernier && ana2.dernier('journal').n === 4);
  for (const c of [ana2, bo2]) await c.dire({ m: 'e', t: c.dernier('journal').a - 1 });
  await p.passer(1500, [ana2, bo2]);
  check('… et la partie repart', ana2.recu('t').length > 5 && ana2.dernier('t').t === bo2.dernier('t').t);

  await bo2.dire({ m: 'o', n: 1, o: [{ type: 'quitter' }] }); await p.passer(300);
  const t = ana2.dernier('t').t;
  await ana2.dire({ m: 'fini', t, gagnant: 0, e: 5 }); await bo2.dire({ m: 'fini', t, gagnant: 0, e: 5 });
  const [[nom, texte]] = [...p.env.DOSSIERS.ranges], { dossier, sur } = await ouvrir(texte, 'secret d’essai');
  check('finie : le dossier signé est rangé, une seule fois', ana2.dernier('fin').raison === 'jouee' && p.env.DOSSIERS.ranges.size === 1 && sur === true && dossier.journal.length === 4, nom.replace(code, 'CODE'));
  await o.dormir(); await o.eveil(); await o.vivant.suivre();
  check('… et un réveil ne le range pas deux fois', p.env.DOSSIERS.ranges.size === 1);
  await bo2.dire({ m: 'pret', oui: true }); await ana2.dire({ m: 'commencer' });
  check('la revanche se lance', bo2.dernier('depart').numero === 2);
  await ana2.dire({ m: 'partir' }); await bo2.dire({ m: 'partir' }); await p.passer(REGLES.chargement + 1000);
  check('tout le monde part : la partie s’arrête, ses vieux tours s’effacent', ![...o.cles.keys()].some((c) => c.startsWith('tour:1:')), [...o.cles.keys()].join());
  mock.timers.tick(REGLES.salonVide + 1000); await o.sonner();
  check('… et une demi-heure plus tard, il ne reste rien du salon', o.cles.size === 0 && o.alarme === null && !o.vivant.logique);
  check('son code redevient libre', (await p.demander(`/salon/${code}`)).webSocket.recus[0].quoi === 'introuvable');
}
{
  const p = plateforme(), { webSocket: ws } = await p.demander('/nouveau'), [o] = p.objets.values();
  await o.dormir(); mock.timers.tick(REGLES.sePresenter + 10); await o.sonner();
  check('quelqu’un ouvre un salon sans jamais dire qui il est : la connexion se ferme', ws.ferme === 4006);
}

{
  const p = plateforme(), ana = await p.entrer('/nouveau', 'Ana'), o = ana.objet, bo = await p.entrer(`/salon/${ana.dernier('bienvenue').code}`, 'Bo');
  await bo.dire({ m: 'pret', oui: true }); await ana.dire({ m: 'commencer' }); for (const c of [ana, bo]) await c.dire({ m: 'charge' });
  await p.passer(3000, [ana, bo]); await ana.tomber(); await bo.tomber();
  let etape = '';
  for (let k = 0; k < 4 && etape !== 'fin'; k++) { await o.dormir(); mock.timers.tick(Math.max(0, o.alarme - Date.now())); await o.sonner(); etape = o.cles.get('etat')?.etape; }
  check('tout le monde disparaît, il s’endort : au réveil, la partie s’arrête (le délai ne recommence pas)', etape === 'fin' && o.cles.get('etat').partie.resultat.raison === 'abandonnee');
  for (let k = 0; k < 4 && o.alarme !== null; k++) { await o.dormir(); mock.timers.tick(Math.max(0, o.alarme - Date.now())); await o.sonner(); }
  check('… et le salon s’efface', o.cles.size === 0 && o.alarme === null);
}

console.log(failures ? `\n${failures} test(s) en échec` : '\nTout est bon');
process.exit(failures ? 1 : 0);
