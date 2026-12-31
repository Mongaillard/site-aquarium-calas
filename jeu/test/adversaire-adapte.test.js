// L'adversaire qui s'adapte (js/adversaire.js) : la marche des crans d'une partie à l'autre, ce que le profil en
// garde (js/progression.js), ce que l'ordinateur en fait dans une partie (js/game.js), la sauvegarde, les phrases du
// jeu — et, en jouant pour de bon, qu'un joueur ordinaire simulé (outils/debutant.mjs) s'en sort mieux.
// La garantie qui compte : au cran zéro, la partie est celle d'avant, au pas près.
// Tout se joue sans navigateur. Lancement : node test/adversaire-adapte.test.js

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { World } from '../js/game.js';
import { serializeWorld, restoreWorld } from '../js/save.js';
import { DIFFICULTIES, GAME_MODES, TICKS_PER_SECOND } from '../js/config.js';
import { PROGRESSION as R } from '../js/progression-config.js';
import { ADVERSAIRE, adoucir, adversaireNeuf, cranDeLaPartie, cranLu, recolteDuCran, suivre } from '../js/adversaire.js';
import { appliquerResultat, compterPourLAdversaire, migrerProfil, profilNeuf, reglagesDePartie } from '../js/progression.js';
import { PROFILS, adversaireDit, partieSeule, outilsDuBanc } from '../outils/debutant.mjs';

const RACINE = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const lire = (f) => fs.readFileSync(path.join(RACINE, f), 'utf8');
const DT = 1 / TICKS_PER_SECOND;
let failures = 0;
function check(label, condition, detail = '') {
  if (!condition) failures++;
  console.log(`[${condition ? '  ok  ' : ' FAIL '}] ${label}${detail ? ' — ' + detail : ''}`);
}
const egal = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const DERNIER = ADVERSAIRE.crans.length - 1;

// ---------------------------------------------------------------------------
console.log('=== La marche des crans ===');
{
  const { crans } = ADVERSAIRE, neutre = crans[0];
  check('au cran zéro, rien ne change', neutre.recolte === 100 && neutre.formation === 100 && neutre.ouvriers === 0 && neutre.delai === 100 && neutre.pas === 100 && neutre.treve === 0);
  const suit = (cle, sens) => crans.every((c, i) => i === 0 || sens * (c[cle] - crans[i - 1][cle]) >= 0);
  check('chaque cran est plus doux que le précédent, sur tous les réglages',
    suit('recolte', -1) && suit('formation', -1) && suit('ouvriers', 1) && suit('delai', 1) && suit('pas', -1) && suit('treve', 1));

  const depuis = (etat, ...issues) => issues.reduce((e, issue) => suivre(e, { issue, duree: 400, menee: true }), etat);
  const zero = { cran: 0, serie: 0 };
  check('des défaites de suite montent les crans, de plus en plus vite', depuis(zero, 'defaite').cran >= 1
    && depuis(zero, 'defaite', 'defaite').cran - depuis(zero, 'defaite').cran >= depuis(zero, 'defaite').cran, ['defaite', 'defaite', 'defaite'].map((_, i, l) => depuis(zero, ...l.slice(0, i + 1)).cran).join(', '));
  check('… trois défaites de suite mènent au-delà de la mi-échelle, cinq au dernier cran', depuis(zero, 'defaite', 'defaite', 'defaite').cran > DERNIER / 2 && depuis(zero, ...Array(5).fill('defaite')).cran === DERNIER,
    [3, 5].map((n) => depuis(zero, ...Array(n).fill('defaite')).cran).join(', '));
  check('… jamais plus haut que le dernier', depuis(zero, ...Array(12).fill('defaite')).cran === DERNIER);
  check('des victoires les redescendent', depuis({ cran: 4, serie: -3 }, 'victoire').cran < 4 && depuis({ cran: 4, serie: -3 }, 'victoire', 'victoire', 'victoire', 'victoire').cran === 0);
  check('… jamais sous zéro : gagner ne rend pas l’ordinateur plus fort que ce qu’on a choisi', depuis(zero, ...Array(9).fill('victoire')).cran === 0);
  check('la série se retourne à chaque changement d’issue', depuis(zero, 'defaite', 'defaite').serie === -2 && depuis(zero, 'defaite', 'defaite', 'victoire').serie === 1 && depuis(zero, 'victoire', 'defaite').serie === -1);
  check('une égalité arrête la série sans changer le cran', egal(depuis({ cran: 3, serie: -2 }, 'egalite'), { cran: 3, serie: 0 }));
  check('un cran illisible vaut zéro, un cran trop haut le dernier', [undefined, null, 'x', NaN, -3].every((v) => cranLu(v) === 0) && cranLu(99) === DERNIER && cranLu(1.7) === 1);
}

console.log('--- On ne triche pas ---');
{
  const etat = { cran: 1, serie: -1 };
  const inchange = (partie) => egal(suivre(etat, partie), etat);
  check('une partie annulée ne compte pas, ni celle que l’autre a quittée', inchange({ issue: 'annulee', duree: 900, menee: true }) && inchange({ issue: 'abandonAdverse', duree: 20 }));
  check('abandonner tôt n’adoucit personne, même mené au score', inchange({ issue: 'abandon', duree: 5, menee: true }) && inchange({ issue: 'abandon', duree: ADVERSAIRE.abandon - 1, menee: true }));
  check('abandonner une partie qu’on était en train de gagner non plus', inchange({ issue: 'abandon', duree: 800, menee: false }) && inchange({ issue: 'abandon', duree: 800 }));
  check('abandonner une vraie partie, mené au score, compte comme une défaite', suivre(etat, { issue: 'abandon', duree: 800, menee: true }).cran > 1);
  check('une défaite d’avant deux minutes ne compte pas : raser son propre centre irait aussi vite', inchange({ issue: 'defaite', duree: ADVERSAIRE.precoce - 1 }) && inchange({ issue: 'defaite' }) && ADVERSAIRE.precoce === R.abandon.precoceAvant);
  check('une partie sans issue lisible ne compte pas', inchange(undefined) && inchange({}) && inchange({ issue: 'autre', duree: 900 }));
}

// ---------------------------------------------------------------------------
console.log('=== Le profil ===');
{
  const neuf = profilNeuf();
  check('un profil neuf a son adversaire, au cran de départ', egal(neuf.adversaire, adversaireNeuf()) && neuf.adversaire.cran === ADVERSAIRE.depart);
  check('un profil valide en ressort identique', egal(migrerProfil({ ...neuf, adversaire: { cran: 3, serie: -4 } }).adversaire, { cran: 3, serie: -4 }));
  const lu = (adversaire) => migrerProfil({ ...neuf, operations: 4, adversaire }).adversaire;
  check('un cran abîmé se remet d’aplomb', egal(lu({ cran: 99, serie: 'x' }), { cran: DERNIER, serie: 0 }) && egal(lu({ cran: -2, serie: 2.8 }), { cran: 0, serie: 2 }) && egal(lu({}), { cran: 0, serie: 0 }));

  const jouer = (p, issue, plus = {}) => appliquerResultat(p, { issue, duree: 400, jour: '2026-12-30', contreOrdinateur: 'echelle', ...plus });
  const perdue = jouer(neuf, 'defaite', { id: 'a' });
  check('une partie classée perdue compte', perdue.profil.adversaire.serie === -1 && perdue.profil.adversaire.cran > neuf.adversaire.cran);
  check('… et le dit : événement « adversaire », de l’ancien cran au nouveau', egal(perdue.evenements.filter((e) => e.type === 'adversaire'), [{ type: 'adversaire', de: neuf.adversaire.cran, a: perdue.profil.adversaire.cran }]));
  check('… une seule fois : la même partie reprise ailleurs ne recompte pas', egal(jouer(perdue.profil, 'defaite', { id: 'a' }).profil.adversaire, perdue.profil.adversaire));
  check('une partie classée laissée en plan ne l’adoucit pas', egal(jouer(neuf, 'abandon', { duree: 900 }).profil.adversaire, neuf.adversaire));
  check('… une partie annulée non plus', egal(jouer(neuf, 'annulee').profil.adversaire, neuf.adversaire));

  const libre = compterPourLAdversaire(neuf, { issue: 'defaite', duree: 400 });
  check('une partie libre perdue compte de même, sans toucher au classement', egal(libre.profil.adversaire, perdue.profil.adversaire) && libre.profil.parties === 0 && libre.profil.elo === neuf.elo && libre.profil.coffres.length === 0);
  check('… et fait avancer la fiche, pour que le second rangement la retienne', libre.profil.operations === neuf.operations + 1);
  const quittee = compterPourLAdversaire(neuf, { issue: 'abandon', duree: 10, menee: true });
  check('… mais pas quand elle ne compte pas', quittee.profil.operations === neuf.operations && quittee.evenements.length === 0);
  check('la fiche reçue n’est jamais modifiée', egal(neuf, profilNeuf()));
  check('une issue inconnue est refusée', compterPourLAdversaire(neuf, { issue: '?' }).erreur === 'issue' && compterPourLAdversaire(neuf, null).erreur === 'issue');

  // Une fiche d'avant ce compteur.
  const suite = (issues) => { let p = profilNeuf(); for (const issue of issues) p = jouer(p, issue).profil; delete p.adversaire; return migrerProfil(p).adversaire; };
  check('un joueur d’avant ce compteur qui sort de trois défaites trouve un adversaire adouci', suite(['victoire', 'defaite', 'defaite', 'defaite']).cran >= DERNIER - 1);
  const libres = profilNeuf(); libres.operations = 12; delete libres.adversaire;
  check('… celui dont les parties libres n’ont pas laissé de trace part du cran d’un nouveau joueur', egal(migrerProfil(libres).adversaire, adversaireNeuf()));
  check('… celui qui gagnait garde un adversaire à sa force', egal(suite(['defaite', ...Array(ADVERSAIRE.depart + 1).fill('victoire')]).cran, 0));

  const avec = (cran, ligue = 1) => ({ ...profilNeuf(), ligue, plusHauteLigue: ligue, elo: R.ligues[ligue - 1].seuil, adversaire: { cran, serie: 0 } });
  check('la partie reçoit le cran, libre comme classée', reglagesDePartie(avec(3), 'libre', 'normal').adouci === 3 && reglagesDePartie(avec(3), 'libre', 'easy').adouci === 3 && reglagesDePartie(avec(3), 'classe').adouci === 3);
  check('la phrase de fin et la partie lisent le même cran', [0, 1, 3, DERNIER].every((c) => ['easy', 'normal', 'hard'].every((d) => cranDeLaPartie(c, d) === reglagesDePartie(avec(c), 'libre', d).adouci)));
  check('« Difficile », choisi en partie libre, ne lève le pied que d’un cran, après une vraie série — pas l’ordinateur d’une haute ligue',
    reglagesDePartie(avec(DERNIER), 'libre', 'hard').adouci === 1 && reglagesDePartie(avec(2), 'libre', 'hard').adouci === 0 && reglagesDePartie(avec(4, 6), 'classe', 'hard').adouci === 4);
}

// ---------------------------------------------------------------------------
console.log('=== La partie ===');
const empreinte = (w) => w.entities.filter((e) => !e.dead).sort((a, b) => a.id - b.id).map((e) => `${e.id}:${e.type}:${Math.round(e.x)}:${Math.round(e.y)}:${Math.round(e.hp)}`).join('|')
  + w.players.map((p) => JSON.stringify(p.resources)).join();
const avancer = (w, secondes) => { for (let i = Math.round(secondes / DT); i > 0 && !w.gameOver; i--) w.update(DT); return w; };
{
  const avant = JSON.stringify(DIFFICULTIES);
  const a = avancer(new World({ seed: 808, mode: 'express' }), 200), b = avancer(new World({ seed: 808, mode: 'express', adouci: 0 }), 200);
  check('au cran zéro, la partie est celle d’avant, au pas près', empreinte(a) === empreinte(b) && a.difficulty === DIFFICULTIES.normal);
  const w = new World({ seed: 808, mode: 'express', adouci: 3 }), c = ADVERSAIRE.crans[3];
  check('adouci, il récolte moins vite, et ses casernes aussi', w.players[1].mods.gatherRate === (DIFFICULTIES.normal.gatherBonus * c.recolte) / 100
    && w.players[1].mods.formation === Math.round((a.players[1].mods.formation * c.formation) / 100) && w.players[1].mods.formation < a.players[1].mods.formation);
  check('… le joueur, lui, ne perd ni ne gagne rien', egal(w.players[0].mods, new World({ seed: 808, mode: 'express' }).players[0].mods));
  const d = w.ais[0].difficulty;
  check('… il a moins d’ouvriers, attend davantage, et ses vagues grossissent moins vite', d.maxVillagers < DIFFICULTIES.normal.maxVillagers && d.attackDelay > DIFFICULTIES.normal.attackDelay && d.armyStep < DIFFICULTIES.normal.armyStep && d.petitesVagues);
  check('… une trêve de départ, dans chaque format', Object.keys(GAME_MODES).every((m) => d.treve[m] > 0 && d.treve[m] <= DIFFICULTIES.easy.treve[m] * 1.5) && w.ais[0].treve === d.treve.express);
  check('en Facile, elle s’ajoute à celle du niveau', Object.keys(GAME_MODES).every((m) => adoucir(DIFFICULTIES.easy, 3).treve[m] > DIFFICULTIES.easy.treve[m]));
  check('le nom de la difficulté ne change pas : le palmarès compte au bon endroit', w.difficulty.name === DIFFICULTIES.normal.name && w.difficultyId === 'normal');
  check('les réglages du jeu ne sont pas touchés', JSON.stringify(DIFFICULTIES) === avant);
  const classee = new World({ seed: 808, mode: 'express', difficulty: 'normal', recolteAdverse: 1.1, rival: 'nefer', adouci: 2 });
  check('en partie classée, la récolte de la ligue baisse d’autant, et le rival garde son caractère', Math.abs(classee.players[1].mods.gatherRate - 1.1 * recolteDuCran(2) / 100) < 1e-9 && classee.ais[0].caractere && classee.ais[0].caractere.id === 'cavalier');
  const equipes = new World({ seed: 808, mode: 'deux', adouci: 4 });
  const ia = (i) => equipes.ais.find((x) => x.index === i);
  check('à deux contre deux, les deux adversaires s’adoucissent, pas l’allié', ia(1).difficulty === DIFFICULTIES.normal && [2, 3].every((i) => ia(i).difficulty.maxVillagers < DIFFICULTIES.normal.maxVillagers && equipes.players[i].mods.gatherRate < 1)
    && equipes.players[1].mods.gatherRate === 1 && equipes.players[1].mods.formation === new World({ seed: 808, mode: 'deux' }).players[1].mods.formation);
}

console.log('--- La sauvegarde ---');
{
  const w = avancer(new World({ seed: 4242, mode: 'escarmouche', adouci: 2 }), 70);
  const image = JSON.parse(JSON.stringify(serializeWorld(w))), r = restoreWorld(image);
  check('une partie reprise garde son adversaire adouci', !!r && r.adouci === 2 && egal(r.ais[0].difficulty, w.ais[0].difficulty) && egal(r.players[1].mods, w.players[1].mods));
  avancer(w, 60); avancer(r, 60);
  check('… et se poursuit à l’identique', empreinte(w) === empreinte(r));
  check('une partie sans adoucissement se sauvegarde comme avant', !('adouci' in serializeWorld(new World({ seed: 1, mode: 'express' }))));
  delete image.adouci;
  check('une sauvegarde d’avant se reprend à sa force entière', restoreWorld(image).difficulty === DIFFICULTIES.normal);
}

console.log('--- Contre un joueur qui ne fait rien ---');
{
  const suivie = (options) => {
    const w = new World(options);
    let vague = null;
    while (!w.gameOver && w.time < 290) { w.update(DT); if (vague === null && w.ais[0].waveCount > 0) vague = w.time; }
    return { vague: vague === null ? Infinity : vague, formees: w.players[1].stats.trained };
  };
  for (const [format, seed] of [['escarmouche', 42], ['express', 7]]) {
    const suites = [0, 2, DERNIER].map((adouci) => suivie({ seed, mode: format, adouci }));
    check(`${GAME_MODES[format].name} : plus il est adouci, plus sa première vague tarde et moins il forme de troupes`, suites.every((s, i) => i === 0 || (s.vague > suites[i - 1].vague && s.formees < suites[i - 1].formees)),
      suites.map((s) => `${s.vague === Infinity ? 'aucune vague' : `${Math.round(s.vague)} s`}, ${s.formees} unités`).join(' ; '));
  }
}

// ---------------------------------------------------------------------------
console.log('=== Un joueur ordinaire, simulé ===');
{
  check('le banc d’essai dit ses réglages, du débutant au bon joueur', ['debutant', 'ordinaire', 'bon'].every((p) => PROFILS[p]) && PROFILS.debutant.rythme > PROFILS.ordinaire.rythme && PROFILS.ordinaire.rythme > PROFILS.bon.rythme);
  check('… et reconnaît ses adversaires', adversaireDit('ligue3+1').ligue === 3 && adversaireDit('normal+2').cran === 2 && adversaireDit('classe').ligue === null && adversaireDit('autre') === null);
  const outils = await outilsDuBanc(), graines = [3000, 10919, 18838, 26757, 34676, 42595];
  const peuples = ['atlante', 'solarien', 'orque', 'mage', 'boreen', 'atlante'];
  const bilan = (adversaire) => graines.map((graine, i) => partieSeule({ format: 'escarmouche', profil: 'ordinaire', adversaire, graine, peuples: [peuples[i], peuples[(i + 1) % 5]] }, outils)[0]);
  const ecart = (parties) => parties.reduce((s, p) => s + p.scores[0] - p.scores[1], 0) / parties.length;
  const pleine = bilan('normal'), adoucie = bilan(`normal+${DERNIER}`);
  const gagnees = (l) => l.filter((p) => p.issue === 'victoire').length;
  check('contre l’adversaire le plus adouci, il gagne presque toujours', gagnees(adoucie) >= 5, `${gagnees(adoucie)} sur 6 — à pleine force, ${gagnees(pleine)}`);
  check('… et bien mieux qu’à pleine force', ecart(adoucie) > ecart(pleine) + 1000, `écart de score ${Math.round(ecart(pleine))} puis ${Math.round(ecart(adoucie))}`);
}

// ---------------------------------------------------------------------------
console.log('=== Ce que le jeu en dit ===');
{
  const main = lire('js/main.js'), page = lire('index.html');
  check('l’accueil le dit sous la difficulté, en une phrase', /id="adversaire-note"[^>]*data-txt>L'adversaire s'adapte : /.test(page));
  check('l’écran de fin dit quand il lève le pied, et quand il reprend des forces', /il lèvera un peu le pied/.test(main) && /l’adversaire reprendra des forces/.test(main) && /phraseDeLAdversaire\(r\.evenements\)/.test(main));
  check('les parties libres, par équipes, les cartes et les défis comptent ; la partie guidée, les essais et les vagues écrites non',
    (main.match(/this\.compterPourLAdversaire\(event\.result\)/g) || []).length === 2 && /adversaire === 'aucun' \? '' : this\.compterPourLAdversaire\(result\)/.test(main) && /adversaire === 'aucun' \? \{ adouci: 0 \}/.test(main)
    && !/this\.(tutoriel|essai)\) this\.ui\.showGameOver\([^\n]*compterPourLAdversaire/.test(main));
  check('un abandon dit si le joueur était mené', /menee: this\.mene\(\)/.test(main) && /scoreEquipe/.test(main));
  check('un nouveau joueur commence en Facile', /debutant\(lireProgression\(\)\) \? 'easy' : 'normal'/.test(main));
  check('la partie guidée garde son adversaire à elle', /partieGuidee\([^\n]*adouci: 0/.test(main));
  check('la difficulté choisie va jusqu’aux réglages de la partie', (main.match(/reglagesDePartie\(lireProgression\(\), [^)]*options\.difficulty\)/g) || []).length === 2);
  check('le jeu hors ligne garde le module, et le script des essais lance celui-ci', lire('sw.js').includes("'./js/adversaire.js'") && lire('package.json').includes('node test/adversaire-adapte.test.js'));
}

console.log(failures ? `\n${failures} essai(s) en échec` : '\nTout est bon.');
process.exit(failures ? 1 : 0);
