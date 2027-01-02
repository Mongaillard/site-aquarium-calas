// Le salon d'une partie en ligne (serveur/salon.js) : les codes, qui entre et qui n'entre pas, le départ, les tours, ce que
// l'on fait d'un joueur qui manque, qui triche ou qui bavarde. Sans réseau ni attente : l'heure est donnée à la main.
// Lancement : node test/salon.test.js

import { Salon, REGLES } from '../serveur/salon.js';
import { sceller, ouvrir } from '../serveur/dossier.js';
import { PROTOCOLE, DUREE_DU_TOUR, TOURS_PAR_EMPREINTE, codeNeuf, lireCode, nomLisible } from '../js/salon-forme.js';

let failures = 0;
function check(label, condition, detail = '') {
  if (!condition) failures++;
  console.log(`[${condition ? '  ok  ' : ' FAIL '}] ${label}${detail ? ' — ' + detail : ''}`);
}
const JOUEUR = { m: 'entrer', protocole: PROTOCOLE, version: '1.0', regles: 7 };

/** Un salon, une horloge, et des joueurs qui retiennent ce qu'on leur dit. */
function banc(etat = null) {
  let graine = 12345, t = 1000;
  const alea = () => { graine = (Math.imul(graine, 1103515245) + 12345) & 0x7fffffff; return graine / 0x80000000; };
  const b = {
    get t() { return t; }, boites: new Map(), fermetures: new Map(),
    ouvrir(nom) { b.boites.set(nom, []); return b.salon.connecter(nom, t); },
    dire(nom, m) { b.salon.recevoir(nom, typeof m === 'string' ? m : JSON.stringify(m), t); },
    entrer(nom, plus = {}) { b.ouvrir(nom); b.dire(nom, { ...JOUEUR, nom, ...plus }); return b; },
    recu(nom, m) { return b.boites.get(nom).filter((x) => x.m === m); },
    dernier(nom, m) { return b.recu(nom, m).pop(); },
    vider() { for (const x of b.boites.values()) x.length = 0; },
    /** Le temps passe : le salon est réveillé quand il l'a demandé, ni plus ni moins. */
    passer(ms) { const fin = t + ms; for (let k = 0; k < 1e5; k++) { const p = b.salon.prochain(); if (p === null || p > fin) break; t = Math.max(t, p); b.salon.battre(t); } t = fin; },
    jeton: (nom) => b.dernier(nom, 'bienvenue').jeton,
  };
  b.salon = new Salon('BCDFG', { alea, etat, maintenant: t, envoyer: (nom, m) => { if (!b.fermetures.has(nom)) b.boites.get(nom).push(JSON.parse(JSON.stringify(m))); }, couper: (nom, code) => { b.fermetures.set(nom, code); b.salon?.fermer(nom, t); } });
  return b;
}
/** Deux joueurs, la partie lancée. */
function enPartie(plus = {}) {
  const b = banc().entrer('ana').entrer('bo');
  if (plus.jeu) b.dire('ana', { m: 'reglages', jeu: plus.jeu });
  for (const n of plus.autres || []) b.entrer(n);
  const tous = ['ana', 'bo', ...(plus.autres || [])];
  for (const n of tous.slice(1)) b.dire(n, { m: 'pret', oui: true });
  b.dire('ana', { m: 'commencer' });
  for (const n of tous) b.dire(n, { m: 'charge' });
  return b;
}
/** Chacun suit : il accuse réception de tout, avec la même empreinte. */
const suivre = (b, qui, ms) => { for (let k = 0; k < ms / 3000; k++) { b.passer(3000); const t = Math.floor((b.salon.partie.tour - 1) / TOURS_PAR_EMPREINTE) * TOURS_PAR_EMPREINTE; for (const n of qui) b.dire(n, { m: 'e', t, e: 1000 + t }); } };

console.log('=== Le salon ===\n--- Les codes et les noms ---');
{
  const codes = new Set();
  let k = 0;
  for (let i = 0; i < 5000; i++) codes.add(codeNeuf(() => ((k = (k * 16807 + 11) % 2147483647) / 2147483647)));
  check('un code : cinq signes, sans voyelle ni signe qui se confond', codes.size > 4900 && [...codes].every((c) => /^[BCDFGHJKMNPQRTVWXY234679]{5}$/.test(c)));
  check('… relu quelle que soit la façon de le taper', lireCode(' bcd-fg ') === 'BCDFG' && lireCode('B C D F G') === 'BCDFG' && lireCode('8CZFG') === 'BC2FG' && [...codes].every((c) => lireCode(c.toLowerCase()) === c));
  check('… et refusé s’il ne peut pas en être un', [null, '', 'BCDF', 'BCDFGH', 'BCDF0', '<img>', 'AEIOU'].every((c) => lireCode(c) === null));
  check('un nom ne porte que des lettres, des chiffres et de la ponctuation simple', nomLisible('<img src=x onerror=alert(1)>') === 'img srcx onerror' && nomLisible('  Zoé   d’Arc ') === 'Zoé d’Arc' && nomLisible('a'.repeat(99)).length === 16 && nomLisible('\u202Eabc\n') === 'abc' && nomLisible({}) === 'object Object');
}

console.log('--- Entrer ---');
{
  const b = banc().entrer('ana', { civ: 'mage' });
  check('le premier entre : il reçoit un jeton, et il est l’hôte', b.jeton('ana').length >= 24 && b.dernier('ana', 'salon').toi === 0 && b.dernier('ana', 'salon').hote === 0);
  b.entrer('bo');
  const vue = b.dernier('bo', 'salon');
  check('le second prend la place d’en face ; chacun voit l’autre', vue.toi === 1 && vue.joueurs.map((j) => `${j.place}${j.nom}${j.civ}`).join() === '0anamage,1bohasard' && b.dernier('ana', 'salon').joueurs.length === 2);
  check('le jeton d’un joueur ne va qu’à lui', !JSON.stringify(b.boites.get('bo')).includes(b.jeton('ana')) && !JSON.stringify(b.boites.get('ana')).includes(b.jeton('bo')));
  b.entrer('cy');
  check('à deux, c’est complet', b.dernier('cy', 'erreur').quoi === 'complet' && b.fermetures.get('cy') === 4003 && b.salon.joueurs.length === 2);
  const c = banc().entrer('ana').entrer('vieux', { regles: 8 }).entrer('autre', { protocole: 99 });
  check('d’autres règles, ou un autre protocole : on n’entre pas, et on sait quelle version il faut', c.fermetures.get('vieux') === 4001 && c.dernier('vieux', 'erreur').attendue === '1.0' && c.fermetures.get('autre') === 4001);
  c.ouvrir('muet'); c.passer(REGLES.sePresenter + 1);
  check('une connexion qui ne se présente pas est fermée', c.fermetures.get('muet') === 4006 && c.salon.liens.size === 1);
  const d = banc();
  d.entrer('x', { nom: '<b>x</b>', civ: '"><script>' });
  check('un nom ou un peuple douteux est nettoyé', d.dernier('x', 'salon').joueurs[0].nom === 'bxb' && d.dernier('x', 'salon').joueurs[0].civ === 'hasard');
  for (let i = 0; i < 40; i++) d.ouvrir(`f${i}`);
  check('les connexions à un même salon sont comptées', d.salon.liens.size === REGLES.liens);
}

console.log('--- Les réglages ---');
{
  const b = banc().entrer('ana').entrer('bo');
  b.dire('bo', { m: 'reglages', format: 'classique' });
  check('seul l’hôte règle la partie', b.dernier('ana', 'salon').reglages.format === 'express');
  b.dire('bo', { m: 'pret', oui: true });
  b.dire('ana', { m: 'reglages', format: 'classique', relief: 'cote', climat: '<b>', difficulte: 3 });
  const v = b.dernier('bo', 'salon');
  check('… et chacun redit alors s’il est prêt', v.reglages.format === 'classique' && v.reglages.relief === 'cote' && v.reglages.climat === 'prairie' && v.joueurs.every((j) => !j.pret));
  b.dire('ana', { m: 'commencer' });
  check('on ne commence pas tant que l’autre n’est pas prêt', b.dernier('ana', 'erreur').quoi === 'pasPrets' && b.salon.etape === 'attente');
  b.dire('ana', { m: 'reglages', jeu: 'ensemble' });
  check('ensemble contre l’ordinateur : les deux amis sont alliés', b.dernier('bo', 'salon').joueurs.map((j) => j.place).join() === '0,1' && b.salon.reglages.jeu === 'ensemble');
  b.dire('ana', { m: 'reglages', jeu: 'equipes' });
  check('par équipes : ils se font face, et peuvent changer de place', b.dernier('bo', 'salon').joueurs.map((j) => j.place).join() === '0,2');
  b.dire('bo', { m: 'moi', place: 1, civ: 'orque', nom: 'Bob' });
  check('… changer de peuple et de nom aussi', b.dernier('ana', 'salon').joueurs[1].place === 1 && b.dernier('ana', 'salon').joueurs[1].civ === 'orque' && b.dernier('ana', 'salon').joueurs[1].nom === 'Bob');
  b.dire('bo', { m: 'moi', place: 0 }); b.dire('bo', { m: 'moi', place: 9 });
  check('… pas de prendre une place tenue, ou qui n’existe pas', b.salon.joueurs[1].place === 1);
  b.entrer('cy').entrer('di');
  b.dire('ana', { m: 'reglages', jeu: 'duel' });
  check('à quatre, on ne repasse pas à un contre un', b.dernier('ana', 'erreur').quoi === 'tropDeMonde' && b.salon.reglages.jeu === 'equipes');
  b.dire('ana', { m: 'partir' });
  check('l’hôte s’en va : le suivant le devient', b.fermetures.get('ana') === 1000 && b.dernier('bo', 'salon').hote === b.dernier('bo', 'salon').toi && b.salon.joueurs.length === 3);
}

console.log('--- Les tours ---');
{
  const b = enPartie();
  const [da, db] = [b.dernier('ana', 'depart'), b.dernier('bo', 'depart')];
  check('tous reçoivent le même départ, chacun avec sa place', da.graine === db.graine && da.graine > 0 && JSON.stringify(da.places) === JSON.stringify(db.places) && da.toi === 0 && db.toi === 1 && b.recu('ana', 'partez').length === 1);
  b.vider();
  b.passer(DUREE_DU_TOUR * 10);
  const tours = b.recu('ana', 't').map((m) => m.t);
  check('un tour toutes les 150 ms, numérotés sans trou, les mêmes pour tous', tours.length >= 10 && tours.every((t, i) => t === tours[0] + i) && b.recu('bo', 't').length === tours.length, `${tours[0]} à ${tours[tours.length - 1]}`);
  b.vider();
  b.dire('bo', { m: 'o', n: 1, o: [{ type: 'cloche' }, { type: 'age', batiment: 4, place: 0, tricheur: 1 }] });
  b.dire('ana', { m: 'o', n: 1, o: [{ type: 'arreter', unites: [3] }] });
  b.passer(DUREE_DU_TOUR);
  const o = b.dernier('ana', 't').o;
  check('les ordres reçus partent à tous dans le tour suivant, avec la place de qui a parlé — pas celle qu’il prétend', JSON.stringify(b.dernier('ana', 't')) === JSON.stringify(b.dernier('bo', 't')) && o.length === 3 && o.find((x) => x[2].type === 'age')[0] === 1 && !('place' in o.find((x) => x[2].type === 'age')[2]) && !JSON.stringify(o).includes('tricheur'));
  check('à tour de rôle dans le tour : le plus bavard ne passe pas devant', o.findIndex((x) => x[0] === 0) < 2);
  b.vider();
  b.dire('bo', { m: 'o', n: 2, o: [{ type: 'age', batiment: 4 }, { type: 'cloche' }] });
  b.passer(DUREE_DU_TOUR);
  check('un ordre renvoyé après une coupure ne compte qu’une fois', b.dernier('ana', 't').o.map((x) => x[1]).join() === '3');
  b.vider();
  b.dire('bo', { m: 'o', n: 9, o: [{ type: 'cloche' }] });
  b.dire('bo', { m: 'o', n: 4, o: [{ type: 'detruire' }, { type: 'arreter', unites: 'tout' }, { type: 'cloche' }] });
  b.passer(DUREE_DU_TOUR);
  check('un ordre hors de son rang attend son rang ; un ordre mal fait est refusé, et le suivant passe', b.dernier('ana', 't').o.length === 1 && b.dernier('ana', 't').o[0][1] === 6 && b.recu('bo', 'erreur').map((m) => m.n).join() === '4,5');
  b.vider();
  for (const m of ['{', '[]', '3', '"x"', '{"m":"__proto__"}', '{"m":"constructor"}', '{"m":"depart"}', JSON.stringify({ m: 'o', n: 7, o: 'x' }), 'x'.repeat(9000)]) b.dire('bo', m);
  check('un message illisible ou inconnu n’a aucun effet', b.recu('bo', 'erreur').length === 8 && b.salon.etape === 'partie');
}

console.log('--- Bavard ou tricheur ---');
{
  const b = enPartie();
  b.vider();
  for (let i = 0; i < 200; i++) b.dire('bo', { m: 'o', n: i + 1, o: [{ type: 'cloche' }] });
  b.passer(DUREE_DU_TOUR);
  const passes = b.dernier('ana', 't').o.length;
  check('qui envoie trop de messages n’est plus écouté', passes <= REGLES.rafale && b.salon.etape === 'partie', `${passes} sur 200`);
  for (let i = 0; i < 400; i++) b.dire('bo', { m: 'e', t: 0 });
  check('… et s’il insiste, sa connexion est fermée', b.fermetures.get('bo') === 4008);
  const c = enPartie();
  suivre(c, ['ana', 'bo'], 6000);
  c.vider();
  c.dire('ana', { m: 'e', t: 60, e: 1 }); c.passer(6000);
  c.dire('ana', { m: 'e', t: 80, e: 5 }); c.dire('bo', { m: 'e', t: 80, e: 6 });
  check('deux empreintes différentes au même tour : la partie s’arrête, tous l’apprennent, personne ne gagne', c.salon.etape === 'fin' && c.dernier('ana', 'divergence').tour === 80 && c.dernier('bo', 'fin').raison === 'divergence' && c.salon.dossier().divergence.tour === 80);
  const d = enPartie();
  suivre(d, ['ana', 'bo'], 3000);
  d.dire('ana', { m: 'fini', t: 5, gagnant: 0, e: 9 });
  suivre(d, ['bo'], REGLES.desaccord + 6000);
  check('un joueur dit avoir gagné, l’autre joue encore : c’est lui qui s’en va', d.fermetures.get('ana') === 4004 && d.salon.etape === 'partie' && d.salon.partie.tours.some(([, o]) => o.some((x) => x[0] === 0 && x[2].type === 'quitter')));
  d.dire('bo', { m: 'fini', t: d.salon.partie.tour - 1, gagnant: 1, e: 3 });
  check('… et l’autre gagne', d.salon.etape === 'fin' && d.salon.partie.resultat.gagnant === 1);
}

console.log('--- Quelqu’un manque ---');
{
  const b = enPartie();
  suivre(b, ['ana', 'bo'], 9000);
  const jeton = b.jeton('bo');
  b.dire('ana', { m: 'o', n: 1, o: [{ type: 'cloche' }] });
  b.passer(DUREE_DU_TOUR);
  const { tour } = b.salon.partie;
  b.vider();
  b.salon.fermer('bo', b.t);
  b.passer(20000);
  check('une coupure arrête l’horloge pour tous, et dit qui l’on attend, et combien de temps', b.salon.partie.tour === tour && b.recu('ana', 't').length === 0 && b.dernier('ana', 'attente').qui[0].place === 1 && b.dernier('ana', 'attente').qui[0].reste === REGLES.grace);
  b.entrer('bo2', { jeton, partie: 1, depuis: 10 });
  const j = b.dernier('bo2', 'journal');
  check('il revient avec son jeton : les tours qui lui manquent, et eux seuls', j.de === 10 && j.a === tour && j.t.length === 1 && b.recu('bo2', 'depart').length === 0);
  b.dire('bo2', { m: 'e', t: tour - 1 });
  check('… et dès qu’il a tout joué, la partie reprend', b.recu('ana', 'reprise').length === 1);
  b.passer(1000);
  check('… au tour suivant, sans saut', b.recu('ana', 't')[0].t === tour);
  // L'application rouverte : plus rien en mémoire.
  b.salon.fermer('bo2', b.t); b.entrer('bo3', { jeton });
  check('application rouverte : il reçoit le départ et tout le journal', b.recu('bo3', 'depart').length === 1 && b.dernier('bo3', 'journal').de === 0 && b.dernier('bo3', 'depart').toi === 1);
  b.entrer('cy');
  check('personne d’autre n’entre en cours de partie', b.fermetures.get('cy') === 4005);
  b.dire('bo3', { m: 'e', t: b.salon.partie.tour - 1 });
  b.vider();
  b.dire('bo3', { m: 'ailleurs', oui: true }); b.passer(5000);
  check('l’application passe à l’arrière-plan : on l’attend aussi', b.recu('ana', 'attente').length === 1 && b.recu('ana', 't').length === 0);
  b.dire('bo3', { m: 'ailleurs', oui: false });
  check('… jusqu’à son retour', b.recu('ana', 'reprise').length === 1);
  // Des absences à répétition finissent par lasser.
  let absences = 0;
  while (b.salon.etape === 'partie' && !b.salon.joueurs.find((x) => x.place === 1)?.parti && absences < 20) { b.dire('bo3', { m: 'ailleurs', oui: true }); b.passer(30000); b.dire('bo3', { m: 'ailleurs', oui: false }); b.passer(150); absences++; }
  check('… mais pas indéfiniment : ses absences s’additionnent', absences >= 2 && absences <= 5, `${absences} absences de 30 s`);
}
{
  const b = enPartie();
  suivre(b, ['ana', 'bo'], 6000);
  const jeton = b.jeton('bo');
  b.vider(); b.salon.fermer('bo', b.t);
  b.passer(REGLES.grace + 200);
  const quitte = b.recu('ana', 't').flatMap((m) => m.o || []);
  check('passé le délai, il est parti : le relais l’inscrit au journal, et l’horloge repart', quitte.length === 1 && quitte[0][0] === 1 && quitte[0][2].type === 'quitter' && b.recu('ana', 'reprise').length === 1);
  b.entrer('bo2', { jeton });
  check('… et il ne peut plus revenir dans cette partie', b.fermetures.get('bo2') === 4004);
  b.dire('ana', { m: 'fini', t: b.salon.partie.tour - 1, gagnant: 0, e: 4 });
  check('celui qui reste gagne', b.salon.etape === 'fin' && b.dernier('ana', 'fin').gagnant === 0 && b.dernier('ana', 'fin').temoins === 1);
  const c = enPartie();
  suivre(c, ['ana'], 12000);
  check('un joueur qui ne suit plus (il est là, mais trop en retard) : on l’attend', c.recu('ana', 'attente').length === 1 && c.dernier('ana', 'attente').qui[0].present === true);
  c.passer(REGLES.surPlace + 500);
  check('… tant qu’il avance ; sinon, il laisse sa place', c.fermetures.get('bo') === 4004);
  const d = enPartie();
  d.salon.fermer('ana', d.t); d.salon.fermer('bo', d.t);
  d.passer(REGLES.grace + 1000);
  check('tout le monde est parti : la partie s’arrête', d.salon.etape === 'fin' && d.salon.partie.resultat.raison === 'abandonnee');
  d.passer(REGLES.salonVide + REGLES.placeGardee);
  check('… et le salon se ferme', d.salon.clos && d.salon.prochain() === null);
  const e = enPartie({ jeu: 'equipes', autres: ['cy', 'di'] });
  e.dire('cy', { m: 'partir' }); e.passer(DUREE_DU_TOUR);
  check('à quatre, l’un s’en va de lui-même : la partie continue sans l’attendre', e.salon.etape === 'partie' && e.fermetures.get('cy') === 1000 && !e.salon.partie.attente && e.dernier('ana', 't').o[0][2].type === 'quitter');
}

console.log('--- La fin, la revanche, la mémoire ---');
{
  const b = enPartie();
  suivre(b, ['ana', 'bo'], 9000);
  b.dire('bo', { m: 'o', n: 1, o: [{ type: 'quitter' }] }); b.passer(DUREE_DU_TOUR);
  const t = b.salon.partie.tour - 1;
  b.dire('bo', { m: 'fini', t, gagnant: 0, e: 77 });
  b.dire('ana', { m: 'fini', t, gagnant: 0, e: 77 });
  const fin = b.dernier('ana', 'fin');
  check('les deux disent la même fin : elle fait foi', fin.raison === 'jouee' && fin.gagnant === 0 && fin.temoins === 2 && b.dernier('bo', 'salon').etape === 'fin');
  const d = b.salon.dossier();
  check('le dossier porte de quoi rejouer la partie, et aucun jeton', d.graine > 0 && d.journal.length === 1 && d.accord[0] >= 40 && d.resultat.gagnant === 0 && !JSON.stringify(d).includes(b.jeton('ana')));
  const scelle = await sceller(d, 'secret d’essai'), relu = await ouvrir(scelle, 'secret d’essai'), touche = await ouvrir(scelle.replace('\\"gagnant\\":0', '\\"gagnant\\":1'), 'secret d’essai');
  check('… signé : on voit si quelqu’un y a touché', relu.sur === true && relu.dossier.graine === d.graine && touche.sur === false && (await ouvrir(await sceller(d), 'secret d’essai')).sur === false && (await ouvrir(await sceller(d))).sur === null);
  b.dire('bo', { m: 'pret', oui: true }); b.dire('ana', { m: 'commencer' });
  check('la revanche : même salon, nouvelle graine', b.recu('ana', 'depart').length === 2 && b.dernier('ana', 'depart').numero === 2 && b.dernier('ana', 'depart').graine !== d.graine);

  // Le relais est relancé en pleine partie : il reprend de ce qu'il avait écrit.
  const c = enPartie();
  const ecrits = [];
  suivre(c, ['ana', 'bo'], 6000);
  c.dire('ana', { m: 'o', n: 1, o: [{ type: 'cloche' }, { type: 'cloche' }] }); c.passer(DUREE_DU_TOUR); ecrits.push(...c.salon.aEnregistrer());
  const etat = JSON.parse(JSON.stringify(c.salon.etat()));
  c.dire('ana', { m: 'o', n: 3, o: [{ type: 'cloche' }] }); c.passer(DUREE_DU_TOUR); ecrits.push(...c.salon.aEnregistrer());
  c.passer(6000);
  const vus = c.dernier('ana', 't').t;
  const r = banc({ ...etat, tours: JSON.parse(JSON.stringify(ecrits)) });
  check('relancé, le relais retrouve ses joueurs, leurs ordres et leurs numéros', r.salon.etape === 'partie' && r.salon.joueurs.length === 2 && r.salon.joueurs[0].dernierN === 3 && r.salon.partie.tours.length === 2);
  check('… et ne redonne pas un numéro de tour déjà joué', r.salon.partie.tour > vus, `reprend à ${r.salon.partie.tour}, le dernier envoyé était ${vus}`);
  r.entrer('ana', { jeton: c.jeton('ana'), partie: 1, depuis: vus + 1 }).entrer('bo', { jeton: c.jeton('bo'), partie: 1, depuis: vus });
  r.dire('ana', { m: 'e', t: r.salon.partie.tour - 1 }); r.dire('bo', { m: 'e', t: r.salon.partie.tour - 1 });
  r.vider(); r.passer(1000);
  check('… et la partie repart', r.recu('ana', 't').length >= 5 && r.recu('bo', 't').length >= 5);
}
console.log('--- Ce que cela demande au relais ---');
{
  const b = banc().entrer('ana').entrer('bo');
  check('dans le salon, il peut dormir : aucun réveil avant longtemps', b.salon.prochain() === null || b.salon.prochain() - b.t > 60000);
  b.dire('bo', { m: 'pret', oui: true }); b.dire('ana', { m: 'commencer' }); b.dire('ana', { m: 'charge' }); b.dire('bo', { m: 'charge' });
  suivre(b, ['ana', 'bo'], 3000);
  check('en partie, il se réveille à chaque tour', b.salon.prochain() - b.t <= DUREE_DU_TOUR && b.salon.bat);
  b.salon.fermer('bo', b.t);
  check('quand on attend quelqu’un, il ne se réveille qu’à l’échéance', b.salon.prochain() - b.t > 30000 && !b.salon.bat);
}

console.log(failures ? `\n${failures} test(s) en échec` : '\nTout est bon');
process.exit(failures ? 1 : 0);
