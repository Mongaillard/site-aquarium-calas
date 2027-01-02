// Des parties en ligne entières, à travers le vrai relais (serveur/local.mjs) : deux puis quatre joueurs simulés, des ordres au
// hasard, de la latence, des à-coups, des coupures, une application tuée et rouverte, un départ. À la fin, tous doivent avoir vu
// la même partie — et son dossier, rejoué, doit donner le même résultat. Le temps y passe huit fois plus vite.
// Lancement : node test/en-ligne.test.js

import { ouvrirLeRelais } from '../serveur/local.mjs';
import { rejouer } from '../serveur/rejouer.mjs';
import { empreinte } from '../js/empreinte.js';
import { ClientSimule, attendre } from './aide/client-simule.mjs';

let failures = 0;
function check(label, condition, detail = '') {
  if (!condition) failures++;
  console.log(`[${condition ? '  ok  ' : ' FAIL '}] ${label}${detail ? ' — ' + detail : ''}`);
}
const ALLURE = Number(process.env.ALLURE || 8), dossiers = [];
const relais = await ouvrirLeRelais({ allure: ALLURE, surDossier: (d) => dossiers.push(JSON.parse(JSON.stringify(d))) });
const adresse = `ws://localhost:${relais.port}`;
const client = (nom, plus) => new ClientSimule(nom, { relais: adresse, allure: ALLURE, ...plus });
const mediane = (l) => [...l].sort((a, b) => a - b)[Math.floor(l.length / 2)] ?? 0, centile = (l, p) => [...l].sort((a, b) => a - b)[Math.floor(l.length * p)] ?? 0;
const attendreLeJeu = (cs, secondes, max = 60000) => attendre(() => cs.every((c) => c.w && (c.w.time >= secondes || c.partie.arretee)), max);

console.log('=== En ligne ===\n--- Un contre un, jusqu’au bout ---');
{
  const ana = client('Ana', { graine: 3, latence: 30, gigue: 30, civ: 'atlante' }), bo = client('Bo', { graine: 4, latence: 60, gigue: 180, civ: 'mage' });
  ana.salon.creer();
  await attendre(() => ana.salon.vue);
  bo.salon.rejoindre(ana.salon.code.toLowerCase());
  check('un code, et l’ami entre', await attendre(() => ana.salon.vue.joueurs.length === 2), ana.salon.code);
  ana.salon.regler({ format: 'escarmouche', climat: 'desert' });
  await attendre(() => bo.salon.vue?.reglages.format === 'escarmouche');
  bo.salon.pret(true);
  await attendre(() => ana.salon.vue.joueurs[1]?.pret);
  ana.salon.commencer();
  check('la partie part chez les deux, sur la même carte', await attendre(() => ana.w && bo.w && ana.partie.partie && bo.partie.partie) && ana.w.seed === bo.w.seed && ana.w.modeId === 'escarmouche' && ana.w.humanIndex === 0 && bo.w.humanIndex === 1 && ana.w.players[1].name === 'Bo');
  const debut = performance.now();
  await attendre(() => ana.partie.finie && bo.partie.finie && ana.partie.verdict && bo.partie.verdict, 120000);
  const minutes = ((performance.now() - debut) * ALLURE) / 60000, [a, b] = [ana.partie, bo.partie];
  check('elle va à son terme, et les deux ont vu la même fin', !!a.finie && !!b.finie && a.finie.e === b.finie.e && a.finie.t === b.finie.t && a.finie.gagnant === b.finie.gagnant && ana.w.gameOver.victory !== bo.w.gameOver.victory, a.finie ? `au tour ${a.finie.t}, équipe ${a.finie.gagnant}, ${Math.round(ana.w.time)} s de jeu` : `${ana.w.time} s ; ${JSON.stringify(a.divergence || b.divergence)}`);
  check('le relais la tient pour jouée', a.verdict?.raison === 'jouee' && a.verdict.temoins === 2);
  check('chacun a donné des ordres, et ils se sont tous exécutés', ana.effets > 40 && bo.effets > 40 && a.donnes.size === 0, `${ana.effets} et ${bo.effets}`);
  for (const [c, p] of [[ana, a], [bo, b]]) {
    const o = c.salon.octets;
    console.log(`        ${c.nom} : par minute ${(o.recus / minutes / 1024).toFixed(1)} Ko et ${Math.round(o.messagesRecus / minutes)} messages reçus, ${(o.envoyes / minutes / 1024).toFixed(1)} Ko et ${Math.round(o.messagesEnvoyes / minutes)} envoyés ; un ordre revient en ${Math.round(mediane(p.mesures.delais))} ms (95 % sous ${Math.round(centile(p.mesures.delais, 0.95))}) ; avance gardée ${p.voulue} pas, ${p.mesures.famines} famines ; ${(c.calcul / Math.max(1, c.pas)).toFixed(2)} ms par pas`);
  }
  const d = dossiers[dossiers.length - 1];
  // La revanche, dans le même salon ; puis l'un des deux se rend.
  bo.salon.pret(true); await attendre(() => ana.salon.vue.joueurs[1]?.pret); ana.salon.commencer();
  check('la revanche : même salon, nouvelle carte', await attendre(() => ana.partie !== a && bo.partie !== b && ana.partie.partie && ana.w.time > 3) && ana.w.seed !== d.graine && ana.salon.code === d.salon);
  bo.partie.donner({ type: 'quitter', place: 1 });
  check('l’un se rend : l’autre gagne, chez les deux', await attendre(() => ana.partie.verdict && bo.partie.verdict && ana.w.gameOver && bo.w.gameOver) && ana.w.gameOver.victory === true && bo.w.gameOver.victory === false && ana.partie.verdict.gagnant === 0);
  ana.arreter(); bo.arreter();
  // (Le rejeu tient la machine quelques secondes, relais compris : il attend que tout le monde soit parti.)
  const t = performance.now(), r = rejouer(d);
  check('son dossier, rejoué, donne le même gagnant et les mêmes empreintes', r.conforme && r.comparees > 50, `${(JSON.stringify(d).length / 1024).toFixed(1)} Ko, ${r.comparees} empreintes, rejouée en ${((performance.now() - t) / 1000).toFixed(1)} s`);
  const triche = JSON.parse(JSON.stringify(d)); triche.resultat.gagnant = 1 - d.resultat.gagnant;
  check('… et un résultat maquillé ne passe pas', !rejouer(triche).conforme);
}

console.log('--- À quatre, avec tout ce qui peut arriver ---');
{
  const noms = ['Ana', 'Bo', 'Cy', 'Di'], cs = noms.map((nom, i) => client(nom, { graine: 20 + i, latence: 20 + i * 25, gigue: 40 + i * 40, cadence: 0.5 }));
  const [ana, bo, cy, di] = cs;
  ana.salon.creer(); await attendre(() => ana.salon.vue);
  ana.salon.regler({ jeu: 'equipes' });
  for (const c of cs.slice(1)) { c.salon.rejoindre(ana.salon.code); await attendre(() => c.salon.vue); }
  for (const c of cs.slice(1)) c.salon.pret(true);
  await attendre(() => ana.salon.vue.joueurs.filter((j) => j.pret).length === 3);
  ana.salon.commencer();
  check('quatre joueurs, deux équipes', await attendre(() => cs.every((c) => c.w && c.partie.partie)) && ana.w.ais.length === 0 && ana.w.players.map((p) => p.name).join() === 'Ana,Cy,Bo,Di');
  await attendreLeJeu(cs, 40);
  // Une coupure de réseau.
  bo.prise.casser();
  check('la connexion de l’un tombe : les autres l’attendent', await attendre(() => ana.quoi.includes('attente')) && ana.attentes[0][0] === 2);
  check('… il revient tout seul, et la partie reprend', await attendre(() => ana.quoi.includes('reprise') && !bo.salon.coupee), `rattrapage : ${JSON.stringify(bo.partie.mesures.rattrapages.at(-1) || 'inutile')}`);
  await attendreLeJeu(cs, 75);
  // Une application tuée par le téléphone, puis rouverte.
  cy.tuer();
  const cy2 = client('Cy', { graine: 52, latence: 70, gigue: 100, cadence: 0.5, stockage: cy.memoire });
  check('application tuée, puis rouverte : l’appareil sait qu’une partie l’attend', cy2.salon.reprendre());
  const vite = await attendre(() => cy2.w && cy2.w.time > 70 && cy2.partie.mesures.rattrapages.length > 0 && !cy2.partie.enAttente, 30000);
  const rat = cy2.partie?.mesures.rattrapages[0];
  check('… il rejoue la partie en accéléré et reprend sa place', vite && cy2.w.humanIndex === 1, rat ? `${rat.pas} pas (${Math.round(rat.pas / 20)} s de jeu) rejoués en ${(rat.ms / ALLURE / 1000).toFixed(2)} s, sans dépasser le temps d’une image` : '');
  const tous = [ana, bo, cy2, di];
  await attendreLeJeu(tous, 95);
  // Un départ : l'ordinateur prend la place.
  di.salon.quitter(); di.arreter();
  check('un joueur s’en va pour de bon : l’ordinateur prend sa place, au même pas chez tous', await attendre(() => [ana, bo, cy2].every((c) => c.w.ais.length === 1 && c.w.ais[0].index === 3)));
  const restent = [ana, bo, cy2];
  await attendreLeJeu(restent, 125);
  // Le dernier de l'équipe d'en face s'absente, et ne revient pas.
  bo.tuer();
  check('le dernier de l’équipe disparaît : passé le délai, les autres ont gagné', await attendre(() => ana.partie.verdict && cy2.partie.verdict && ana.w.gameOver && cy2.w.gameOver, 30000) && ana.w.gameOver.victory && cy2.w.gameOver.victory && ana.partie.verdict.raison === 'jouee', ana.partie.divergence ? JSON.stringify(ana.partie.divergence) : `${Math.round(ana.w.time)} s de jeu`);
  check('tous ont vu la même partie, jusqu’au dernier chiffre', empreinte(ana.w) === empreinte(cy2.w) && ana.partie.empreintes.length > 30 && ana.partie.empreintes.every(([t, e], i) => cy2.partie.empreintes[i][0] === t && cy2.partie.empreintes[i][1] === e), `${ana.partie.empreintes.length} empreintes`);
  const r = rejouer(dossiers[dossiers.length - 1]);
  check('… et le rejeu du dossier aussi', r.conforme, `écart ${r.ecart}`);
  for (const c of restent) c.arreter();
}

console.log('--- Quand deux appareils ne voient plus la même chose ---');
{
  const ana = client('Ana', { graine: 7 }), bo = client('Bo', { graine: 8 });
  ana.salon.creer(); await attendre(() => ana.salon.vue);
  bo.salon.rejoindre(ana.salon.code); await attendre(() => bo.salon.vue);
  bo.salon.pret(true); await attendre(() => ana.salon.vue.joueurs[1]?.pret); ana.salon.commencer();
  await attendre(() => ana.w && bo.w); await attendreLeJeu([ana, bo], 12);
  bo.w.players[1].resources.gold += 500;   // (un joueur qui triche, ou une erreur du jeu : cela se voit de la même façon)
  const t = bo.w.time;
  const vu = await attendre(() => ana.partie.divergence && bo.partie.divergence, 20000);
  check('la partie s’arrête, et le dit aux deux', vu && ana.partie.arretee && bo.partie.arretee, vu ? `${(bo.w.time - t).toFixed(1)} s après` : '');
  const [x, y] = [ana.partie.divergence.detail, bo.partie.divergence.detail];
  check('… et chacun peut garder la partie, pour comprendre', JSON.stringify(ana.partie.dossier()).length > 500 && !!x && !!y && rejouer(bo.partie.dossier()).ecart !== null && rejouer(ana.partie.dossier()).ecart === null);
  ana.arreter(); bo.arreter();
}

relais.fermer();
console.log(failures ? `\n${failures} test(s) en échec` : '\nTout est bon');
process.exit(failures ? 1 : 0);
