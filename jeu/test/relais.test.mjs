// Un relais pour de vrai, à son adresse : deux joueurs simulés y jouent une minute et demie, au rythme normal — une coupure, une
// application tuée et rouverte, un abandon, la revanche. Pour essayer celui que l'on vient de mettre en ligne, ou celui de
// Cloudflare sur cet ordinateur (serveur/LISEZMOI.md).
// Lancement : node test/relais.test.mjs wss://relais.exemple.workers.dev

import { ClientSimule, attendre } from './aide/client-simule.mjs';
import { empreinte } from '../js/empreinte.js';

const relais = process.argv[2];
if (!/^wss?:\/\//.test(relais || '')) { console.log('Il manque l’adresse du relais : node test/relais.test.mjs wss://…'); process.exit(1); }
let failures = 0;
function check(label, condition, detail = '') {
  if (!condition) failures++;
  console.log(`[${condition ? '  ok  ' : ' FAIL '}] ${label}${detail ? ' — ' + detail : ''}`);
}
const client = (nom, plus) => new ClientSimule(nom, { relais, allure: 1, latence: 0, gigue: 0, ...plus });
const centile = (l, p) => Math.round([...l].sort((a, b) => a - b)[Math.floor(l.length * p)] ?? 0);

console.log(`=== Le relais de ${relais} ===`);
const ana = client('Ana', { graine: 3, civ: 'atlante' }); let bo = client('Bo', { graine: 4, civ: 'mage' });
ana.salon.creer();
if (!await attendre(() => ana.salon.vue, 15000)) { check('le relais répond', false, ana.salon.fini || 'aucune réponse'); process.exit(1); }
bo.salon.rejoindre(ana.salon.code);
check('un code, et l’ami entre', await attendre(() => ana.salon.vue.joueurs.length === 2), ana.salon.code);
if (process.env.PATIENCE) await new Promise((ok) => setTimeout(ok, Number(process.env.PATIENCE) * 1000));   // (le temps qu'il s'endorme)
ana.salon.regler({ format: 'escarmouche' }); await attendre(() => bo.salon.vue?.reglages.format === 'escarmouche');
bo.salon.pret(true); await attendre(() => ana.salon.vue.joueurs[1]?.pret); ana.salon.commencer();
check('la partie part chez les deux', await attendre(() => ana.partie?.partie && bo.partie?.partie) && ana.w.seed === bo.w.seed);
await attendre(() => ana.w.time > 30 && bo.w.time > 30, 45000);
bo.prise.casser();
check('la connexion de l’un tombe : la partie l’attend, puis reprend', await attendre(() => ana.quoi.includes('attente')) && await attendre(() => ana.quoi.includes('reprise') && !bo.salon.coupee));
await attendre(() => ana.w.time > 50, 40000);
bo.tuer();
const pause = Number(process.env.PATIENCE || 3) * 1000; await new Promise((ok) => setTimeout(ok, pause));
bo = client('Bo', { graine: 9, stockage: bo.memoire }); bo.salon.reprendre();
check('application tuée, puis rouverte : elle rejoue la partie et y revient', await attendre(() => bo.w?.time > 50 && !bo.partie.enAttente && !bo.partie.rattrape, 30000), JSON.stringify(bo.partie?.mesures.rattrapages[0] || {}));
await attendre(() => ana.w.time > 75 && bo.w.time > 75, 40000);
const [a, b] = [ana.partie, bo.partie];
b.donner({ type: 'quitter', place: 1 });
check('l’un se rend : la fin est la même pour les deux', await attendre(() => a.verdict && b.verdict) && a.verdict.raison === 'jouee' && a.verdict.gagnant === 0 && !a.divergence, JSON.stringify(a.verdict));
check('ils ont vu la même partie, jusqu’au dernier chiffre', empreinte(ana.w) === empreinte(bo.w));
bo.salon.pret(true); await attendre(() => ana.salon.vue.joueurs[1]?.pret); ana.salon.commencer();
check('la revanche se lance', await attendre(() => ana.partie !== a && bo.partie !== b && ana.partie.partie && ana.w.time > 2));
for (const c of [ana, bo]) { const o = c.salon.octets, d = c === ana ? a.mesures.delais : b.mesures.delais; console.log(`        ${c.nom} : un ordre revient en ${centile(d, 0.5)} ms (95 % sous ${centile(d, 0.95)}) ; ${o.messagesRecus} messages reçus (${Math.round(o.recus / 1024)} Ko), ${o.messagesEnvoyes} envoyés (${Math.round(o.envoyes / 1024)} Ko)`); }
ana.salon.quitter(); bo.salon.quitter(); await new Promise((ok) => setTimeout(ok, 500));
console.log(failures ? `\n${failures} test(s) en échec` : '\nTout est bon');
process.exit(failures ? 1 : 0);
