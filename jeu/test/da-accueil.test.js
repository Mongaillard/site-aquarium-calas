// Direction artistique, lot « accueil et habillage » : l'accueil se choisit sur
// les visages des peuples et tient sur un écran, l'interface est de bronze, de
// cuir et de parchemin (direction « Royaume »), et l'interface montre les images du jeu — bâtiments au menu Construire
// et dans le panneau, troupes sur leurs boutons, capitale à l'écran de fin.
// Sans navigateur : les fonctions pures se jouent sous Node, le HTML produit
// par l'interface se lit sur de faux nœuds, la page et la feuille de style se
// relisent dans leurs fichiers. Et rien de tout cela ne touche aux règles :
// deux parties témoins se rejouent à l'identique, une sauvegarde se reprend.
// Lancement : node test/da-accueil.test.js

import { World } from '../js/game.js';
import { AIPlayer } from '../js/ai.js';
import { serializeWorld, restoreWorld, SAVE_VERSION } from '../js/save.js';
import {
  AGES, BUILDING_TYPES, UNIT_TYPES, CIVILISATIONS, peuplesOfferts, DIFFICULTIES, GAME_MODES, GAME_SPEEDS, MAP_SIZES,
  TICKS_PER_SECOND, civDe, nomDe, portraitDe, PLAYER_COLORS, COULEURS_EQUIPES,
} from '../js/config.js';
import { UI, encreDeCamp, imageBatiment, illustrationDeFin, resumeReglages, toucherNouvellePartie, DELAI_EFFACER } from '../js/ui.js';
import { ficheCiv } from '../js/sprites.js';
import { readFileSync, existsSync } from 'node:fs';

const DT = 1 / TICKS_PER_SECOND;
let failures = 0;

function check(label, condition, detail = '') {
  const status = condition ? '  ok  ' : ' FAIL ';
  if (!condition) failures++;
  console.log(`[${status}] ${label}${detail ? ' — ' + detail : ''}`);
}

/** Un scénario : une exception y compte pour un échec, sans taire les suivants. */
function essai(nom, scenario) {
  try { scenario(); } catch (e) { check(`${nom} (exception)`, false, e.message); }
}

const lire = (chemin) => readFileSync(new URL(chemin, import.meta.url), 'utf8');
const existe = (chemin) => existsSync(new URL(`../${chemin}`, import.meta.url));
const html = lire('../index.html'), css = lire('../css/jeu.css');
const main = lire('../js/main.js'), ui = lire('../js/ui.js');
// (L'accueil, ses tuiles et ses affiches : les peuples que l'on propose. Un peuple en préparation n'y est pas — voir boreens.test.js.)
const civs = peuplesOfferts().map((c) => c.id), tous = Object.keys(CIVILISATIONS);

/** Le contenu de la première règle de la feuille de style qui porte exactement ce sélecteur. */
const regle = (selecteur) => (css.match(new RegExp('(?:^|\\n)' + selecteur.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '\\s*\\{([^}]*)\\}')) || ['', ''])[1];
/** La valeur d'une variable dans une règle (« --lisere » → « #d9c9a3 »). */
const variable = (bloc, nom) => (bloc.match(new RegExp(nom + ':\\s*([^;]+);')) || ['', ''])[1].trim();

/** Un monde sans adversaire qui joue : seules les règles s'y expriment. */
function monde(options) {
  const w = new World({ difficulty: 'normal', seed: 91, mapSize: 'small', ...options });
  w.ais = [];
  w.drainEvents();
  return w;
}
const centre = (w, i = 0) => w.buildings.find((b) => !b.dead && b.playerIndex === i && b.type === 'towncenter');
/** Un bâtiment achevé, posé d'office à côté du Centre-Ville. */
function batir(w, joueur, type, rang = 0) {
  const depart = w.map.startPositions[joueur];
  return w.spawnBuilding(joueur, type, depart.tx + 4 + rang * 4, depart.ty + 5, true);
}

/** Un faux nœud : il retient le HTML qu'on lui écrit, et ne trouve jamais rien. */
const noeud = () => ({
  innerHTML: '',
  querySelector: () => null,
  querySelectorAll: () => [],
  insertAdjacentHTML(_ou, texte) { this.innerHTML += texte; },
});
/** La vraie interface sur de faux nœuds : ce que ses méthodes de rendu écrivent, sans page. */
function fausseInterface(w) {
  const faux = Object.create(UI.prototype);
  faux.world = w;
  // (Ce que les rendus demandent à la partie ; toute autre méthode répond sans rien faire.)
  faux.game = new Proxy({
    world: w, civ: w.players[w.humanIndex].civ, selection: [], audio: { play() {} },
    attackMoveArmed: false, garrisonArmed: false, rallyArmed: false,
    ouvrier: () => 'ouvrier', demolitionEnAttente: () => false, hasSpareWorker: () => true,
  }, { get: (o, k) => (k in o ? o[k] : (typeof k === 'symbol' ? undefined : () => {})) });
  faux.nodes = { selection: noeud(), commands: noeud(), buildMenu: { classList: { add() {}, remove() {} } } };
  faux.fenetre = '';
  faux.showModal = (texte, options) => { faux.fenetre = texte; faux.options = options; return { querySelector: () => ({ addEventListener() {} }), querySelectorAll: () => [] }; };
  return faux;
}
/** Le menu Construire écrit par la vraie interface, sur une fausse liste. */
function menuConstruire(civ) {
  const w = monde({ civs: [civ, 'atlante'] });
  w.players[0].age = AGES.length - 1;
  const liste = noeud();
  const faux = fausseInterface(w);
  const page = globalThis.document;
  globalThis.document = { getElementById: () => liste };
  try { faux.openBuildMenu(); } finally {
    if (page === undefined) delete globalThis.document; else globalThis.document = page;
  }
  const cartes = {};
  for (const m of liste.innerHTML.matchAll(/data-type="(\w+)">\s*<span class="bc-icon( vignette)?">([\s\S]*?)<\/span>\s*<span class="bc-body">\s*<span class="bc-name">([^<]*)</g)) {
    cartes[m[1]] = { vignette: !!m[2], image: (m[3].match(/<img[^>]*src="([^"]+)"/) || [])[1] || null, picto: m[3].includes('<svg'), nom: m[4] };
  }
  return cartes;
}

// ---------------------------------------------------------------------------
// 1. L'accueil : la page
// ---------------------------------------------------------------------------
console.log('\n--- L’accueil ---');
{
  check('le chevalier a quitté l’accueil', !html.includes('heros.webp') && !/class="hero"/.test(html) && !css.includes('.hero'));
  const ids = ['start-screen', 'resume-box', 'civ-options', 'civ-adverse-options', 'mode-options', 'difficulty-options',
    'map-options', 'speed-options', 'btn-play', 'btn-howto', 'palmares', 'howto'];
  const absents = ids.filter((id) => (html.match(new RegExp(`id="${id}"`, 'g')) || []).length !== 1);
  check('tous les identifiants dont le code se sert sont là, une fois chacun', absents.length === 0, absents.join(', '));

  const replie = (html.match(/<details id="reglages"[^>]*>([\s\S]*?)<\/details>/) || ['', ''])[1];
  const dedans = ['civ-adverse-options', 'mode-options', 'difficulty-options', 'map-options', 'speed-options'];
  check('les réglages secondaires sont repliés sous « Réglages de la partie », avec leur ligne de résumé',
    dedans.every((id) => replie.includes(`id="${id}"`)) && /<summary>[\s\S]*Réglages de la partie[\s\S]*id="reglages-resume"[\s\S]*<\/summary>/.test(replie)
    && !/<details id="reglages"[^>]* open/.test(html), dedans.filter((id) => !replie.includes(`id="${id}"`)).join(', '));
  check('… mais ni le choix du peuple, ni la reprise, ni « Jouer »',
    !['id="civ-options"', 'id="resume-box"', 'id="btn-play"', 'id="palmares"'].some((t) => replie.includes(t)));
  const rang = (id) => html.indexOf(`id="${id}"`);
  check('l’ordre de l’écran : reprise, peuple, réglages, Jouer, palmarès',
    rang('resume-box') < rang('civ-options') && rang('civ-options') < rang('reglages') && rang('reglages') < rang('btn-play') && rang('btn-play') < rang('palmares'));

  // Les tuiles de peuple, écrites par js/main.js : un visage du peuple, et toujours la classe « option ».
  const tuile = (main.match(/<button class="option compact \$\{illustre \? 'peuple ' : ''\}[^>]*data-civ="\$\{c\.id\}">[\s\S]*?<\/button>/) || [''])[0];
  check('main.js : la tuile de son peuple porte un visage de ce peuple (et reste une « .option » à data-civ)',
    tuile.includes('<img src="${visageDe(c.id)}"') && /choixCiv\('civ-options', 'civ', true\)/.test(main)
    && /choixCiv\('civ-adverse-options', 'civAdverse', false\)/.test(main), tuile.slice(0, 80));
  const visage = (main.match(/visageDe = \(civ\) => `([^`]*)`/) || [])[1] || '';
  const visages = civs.map((c) => visage.replace('${civ}', c));
  check('main.js : le visage d’un peuple est taillé dans son affiche — un fichier livré par peuple, gardé hors ligne',
    visages.every((x) => /^assets\/affiches\/\w+-visage\.webp$/.test(x) && existe(x) && lire('../sw.js').includes(`'./${x}'`)), visages.filter((x) => !existe(x)).join(', '));
  check('main.js : le résumé suit chaque réglage (peuple adverse, format, difficulté, carte, vitesse) et le retour à l’accueil',
    (main.match(/refreshReglages\(\);/g) || []).length >= 6, `${(main.match(/refreshReglages\(\);/g) || []).length} appels`);

  // « Jouer » sous le pouce, quelle que soit la hauteur de la carte.
  check('main.js : une partie dort — « Nouvelle partie », resté sous le pouce, laisse l’or à « Reprendre »',
    /play\.textContent = arme \? txt\('Effacer la partie en cours \?'\) : partieEnAttente \? txt\('Nouvelle partie'\) : txt\('Jouer'\);/.test(main)
    && /play\.classList\.toggle\('primary', !partieEnAttente\);/.test(main) && /play\.classList\.toggle\('arme', arme\);/.test(main));
  // … et il n'efface plus la partie en cours d'un seul toucher.
  const jouer = (main.match(/getElementById\('btn-play'\)\.addEventListener\('click', \(\) => \{([\s\S]*?)\n  \}\);/) || ['', ''])[1];
  check('main.js : « Jouer » passe par toucherNouvellePartie, et n’efface la sauvegarde qu’une fois le lancement décidé',
    /const toucher = toucherNouvellePartie\(partieEnAttente, effacerJusqua, performance\.now\(\)\);/.test(jouer)
    // (Entre la décision et l'effacement, seulement le décompte d'une partie classée abandonnée.)
    && /if \(!toucher\.lancer\) \{[^}]*return; \}\s*(?:\/\/[^\n]*\n\s*)?abandonnerPartieClasseeEnCours\(\);\s*clearSave\(\);\s*startGame\(/.test(jouer)
    && (jouer.match(/clearSave\(\)/g) || []).length === 1 && !/confirm\(/.test(main), jouer.replace(/\s+/g, ' ').slice(0, 90));
  const carteReprise = (main.match(/function refreshResumeCard\(\) \{[\s\S]*?\n\}/) || [''])[0];
  check('main.js : la carte de reprise dit au bouton si une partie dort, et le désarme quand elle change',
    /partieEnAttente = !!save;\s*armerNouvellePartie\(0\);/.test(carteReprise)
    && /function showStartScreen\(\) \{[\s\S]*?refreshResumeCard\(\);/.test(main));
  const T0 = 50000;
  const premier = toucherNouvellePartie(true, 0, T0);
  check('aucune partie ne dort : un toucher lance', toucherNouvellePartie(false, 0, T0).lancer === true && toucherNouvellePartie(false, T0 + 1000, T0).lancer === true);
  check('une partie dort : le premier toucher arme le bouton pour trois secondes, sans rien lancer',
    premier.lancer === false && premier.armeJusqua === T0 + DELAI_EFFACER && DELAI_EFFACER === 3000);
  const second = toucherNouvellePartie(true, premier.armeJusqua, T0 + 800);
  check('… le second, dans le délai, lance et désarme', second.lancer === true && second.armeJusqua === 0);
  const tardif = toucherNouvellePartie(true, premier.armeJusqua, T0 + DELAI_EFFACER);
  check('… passé le délai, il faut recommencer : le toucher réarme', tardif.lancer === false && tardif.armeJusqua === T0 + 2 * DELAI_EFFACER
    && toucherNouvellePartie(true, premier.armeJusqua, T0 + DELAI_EFFACER + 5000).lancer === false);
  // (La matière est dans la feuille « Royaume » ; la mise en place, ici.)
  const royaumeAccueil = lire('../css/royaume.css');
  const matiere = (selecteur) => (royaumeAccueil.match(new RegExp('(?:^|\\n)' + selecteur.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '\\s*\\{([^}]*)\\}')) || ['', ''])[1];
  const arme = matiere('#start-screen #btn-play.arme'), taille = (x) => Number((x.match(/font-size:\s*(\d+)px/) || [])[1]);
  check('css : armé, le bouton est de métal rouge et sa question, plus petite, tient sur une ligne',
    /bouton-rouge\.webp/.test(arme) && taille(arme) <= 18 && taille(matiere('#start-screen #btn-play.primary')) >= 30
    && !css.includes('.start-actions .btn.arme'));
  const actions = regle('.start-actions');
  check('css : la barre « Jouer » colle au bas de l’écran, sur un fond plein',
    /position:\s*sticky/.test(actions) && /bottom:\s*0/.test(actions) && actions.includes('var(--panel-solid)') && actions.includes('var(--safe-bottom)'));
  check('css : la marge du bas de l’accueil n’est pas un retrait du conteneur (la barre collante s’y arrêterait)',
    /padding:\s*calc\(12px \+ var\(--safe-top\)\) 12px 0;/.test(regle('.screen')) && /\.screen::after\s*\{[^}]*var\(--safe-bottom\)/.test(css));
  const tuilesDesPeuples = civs.map((c) => variable(matiere(`#start-screen .option.peuple[data-civ="${c}"]`), '--b-tuile'));
  check('css : chaque peuple a sa tuile à sa couleur',
    tuilesDesPeuples.every((t) => /^#[0-9a-f]{6}$/i.test(t)) && new Set(tuilesDesPeuples).size === civs.length, tuilesDesPeuples.join(', '));
}

// ---------------------------------------------------------------------------
// 2. La ligne de résumé des réglages
// ---------------------------------------------------------------------------
console.log('\n--- Le résumé des réglages ---');
{
  // Ce que le joueur lit : les espaces insécables rendues à des espaces ordinaires.
  const lu = (reglages) => resumeReglages(reglages).replace(/\u00a0/g, ' ');
  const defaut = { civ: 'atlante', civAdverse: 'atlante', mode: 'classique', difficulty: 'normal', mapSize: 'medium', speed: 'normal' };
  check('les réglages par défaut', lu(defaut) === 'Atlantes en face · Classique · Normal · carte moyenne · vitesse 100 %', lu(defaut));
  const autre = lu({ civAdverse: 'solarien', mode: 'express', difficulty: 'hard', mapSize: 'small', speed: 'blitz' });
  check('un autre jeu de réglages', autre === `Solariens en face · Express · ${DIFFICULTIES.hard.name} · carte petite · vitesse 200 %`, autre);
  check('un réglage inconnu est passé, un peuple inconnu retombe sur les Atlantes',
    lu({ civAdverse: 'martien', mode: 'tournoi', difficulty: '', mapSize: 'geante', speed: 'lumiere' }) === 'Atlantes en face'
    && lu({}) === 'Atlantes en face');
  let incomplets = 0, malCoupes = 0, total = 0;
  for (const civAdverse of tous) for (const mode of Object.keys(GAME_MODES)) for (const difficulty of Object.keys(DIFFICULTIES)) {
    for (const mapSize of Object.keys(MAP_SIZES)) for (const v of GAME_SPEEDS) {
      total++;
      const brut = resumeReglages({ civAdverse, mode, difficulty, mapSize, speed: v.id });
      const parts = brut.replace(/\u00a0/g, ' ').split(' · ');
      if (parts.length !== 5 || parts.some((p) => !p || /undefined|null/.test(p))) incomplets++;
      // Les seuls endroits où la ligne peut se replier : les espaces ordinaires. Il y en a une
      // après chaque point, aucune devant, aucune à l'intérieur d'une mention.
      const morceaux = brut.split(' ');
      if (morceaux.length !== 5 || morceaux.some((m) => m.startsWith('·')) || !morceaux.slice(0, -1).every((m) => m.endsWith('\u00a0·'))) malCoupes++;
    }
  }
  check('toutes les combinaisons donnent cinq mentions', incomplets === 0, `${total} combinaisons`);
  check('la ligne ne se replie qu’entre deux mentions, et jamais un point ne commence une ligne', malCoupes === 0, `${malCoupes} sur ${total}`);
  check('css : repliée, la ligne se partage en lignes de même longueur', /text-wrap:\s*balance/.test(regle('.reglages-resume')));
}

// ---------------------------------------------------------------------------
// 2 bis. La matière de l'interface, direction « Royaume » (css/royaume.css) : l'accueil
// ---------------------------------------------------------------------------
console.log('\n--- L’accueil, direction « Royaume » ---');
{
  const royaume = lire('../css/royaume.css'), sw = lire('../sw.js');
  const sansCommentaires = royaume.replace(/\/\*[\s\S]*?\*\//g, '');
  // (Une feuille en couches : toutes les règles d'un sélecteur, à la suite.)
  const regleB = (selecteur) => [...sansCommentaires.matchAll(/([^{}@]+)\{([^{}]*)\}/g)]
    .filter((m) => m[1].split(',').some((x) => x.trim() === selecteur)).map((m) => m[2]).join(';');
  const hex = (c) => { const m = /^#([0-9a-f]{6})$/i.exec(c); return m ? [0, 2, 4].map((i) => parseInt(m[1].slice(i, i + 2), 16)) : null; };
  const lum = (c) => { const [r, g, b] = hex(c).map((v) => { const x = v / 255; return x <= 0.03928 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4; }); return 0.2126 * r + 0.7152 * g + 0.0722 * b; };
  const contraste = (a, b) => { const [h, l] = [lum(a), lum(b)].sort((x, y) => y - x); return (h + 0.05) / (l + 0.05); };
  // Deux fonds, deux jeux de couleurs : le parchemin des fenêtres (:root), et le cuir de l'accueil, de la partie et de l'atelier.
  const parchemin = (nom) => variable(regle(':root'), nom);
  const cuir = (nom) => variable((sansCommentaires.match(/#start-screen, #hud, #atelier, \.attente-carte\s*\{([^}]*)\}/) || ['', ''])[1], nom);

  const feuilles = [...html.matchAll(/<link rel="stylesheet" href="(css\/[\w-]+\.css)"/g)].map((m) => m[1]);
  check('la feuille des matières vient après celles de la mise en place, et toutes sont gardées hors ligne',
    feuilles.indexOf('css/royaume.css') > feuilles.indexOf('css/progression.css') && feuilles.indexOf('css/progression.css') > feuilles.indexOf('css/jeu.css')
    && feuilles.every((x) => existe(x) && sw.includes(`'./${x}'`)) && !existe('css/boite.css'), feuilles.join(', '));
  // Chaque sélecteur passe par l'un des écrans habillés : rien ne s'applique « partout » par accident, et la carte du jeu n'est pas touchée.
  const selecteurs = [...sansCommentaires.matchAll(/(?:^|\})\s*([^{}@]+?)\s*\{/g)].flatMap((m) => m[1].split(',').map((x) => x.trim())).filter(Boolean);
  const ECRANS = ['#start-screen', '#progression', '#hud', '#build-menu', '#worker-menu', '#modal', '#attente-partie', '#telechargement', '#atelier', '.attente-carte', '.guide-boutons', '.defi-', '.campagne-', '.pause-buts', '.prog-ecu', 'svg.ic.objet'];
  const hors = selecteurs.filter((x) => !ECRANS.some((e) => x.includes(e)));
  check('chaque règle passe par un écran habillé : accueil, progression, barres de la partie, menus, fenêtres, téléchargement, atelier', selecteurs.length > 250 && hors.length === 0, hors.slice(0, 5).join(' | '));
  const NOMS = ['--b-papier', '--b-encre', '--b-gris', '--b-trait', '--b-or', '--b-rouge', '--b-eclat'];
  check('ses couleurs sont dites deux fois : sur le parchemin, et renversées sur le cuir',
    NOMS.every((n) => hex(parchemin(n)) && hex(cuir(n))) && lum(parchemin('--b-papier')) > 0.4 && lum(cuir('--b-papier')) < 0.02, NOMS.filter((n) => !hex(parchemin(n)) || !hex(cuir(n))).join(', '));
  const lisible = [parchemin, cuir].flatMap((v) => [['--b-encre', '--b-papier', 7], ['--b-gris', '--b-papier', 5]].map(([a, b, mini]) => [mini, contraste(v(a), v(b))]))
    .concat([[7, contraste(parchemin('--b-encre'), parchemin('--b-sable'))], [7, contraste(parchemin('--b-encre'), parchemin('--b-blanc'))]]);
  check('l’encre et le texte secondaire se lisent sur le parchemin comme sur le cuir (contraste d’au moins 7, et 5)',
    lisible.every(([mini, c]) => c >= mini), lisible.map(([mini, c]) => `${c.toFixed(1)}/${mini}`).join(', '));
  const tuiles = civs.map((c) => variable(regleB(`#start-screen .option.peuple[data-civ="${c}"]`), '--b-tuile'));
  check('le texte se lit sur la tuile de chaque peuple : elle fond vers le brun du cuir derrière le nom (4,5 au moins)',
    tuiles.every((t) => hex(t)) && /linear-gradient\(90deg, var\(--b-tuile\), rgba\(24, 16, 9/.test(regleB('#start-screen .option.peuple')) && contraste(cuir('--b-encre'), '#3a2a20') >= 4.5
    && /color:\s*#ffe9b0/.test(regleB('#start-screen .option.peuple.active .option-name')) && tuiles.every((t) => contraste('#ffe9b0', t) >= 3), tuiles.map((t) => contraste('#ffe9b0', t).toFixed(1)).join(', '));
  check('les titres : Cinzel, dont les chiffres viennent du caractère du texte, Alegreya Sans',
    /^"Cinzel", "Alegreya Sans",.* serif$/.test(parchemin('--b-titres')) && /^"Alegreya Sans",.* sans-serif$/.test(parchemin('--b-texte')));
  const faces = [...royaume.matchAll(/@font-face\s*\{([^}]*)\}/g)].map((m) => m[1]);
  const fichiers = faces.map((b) => (b.match(/src:\s*url\("\.\.\/(assets\/polices\/[^"]+\.woff2)"\)/) || [])[1]);
  const plage = (faces[0].match(/unicode-range:\s*([^;]+);/) || ['', ''])[1];
  check('les caractères sont dans le jeu : quatre fichiers livrés, gardés hors ligne, leur licence à côté',
    faces.length === 4 && fichiers.every((x) => x && existe(x) && sw.includes(`'./${x}'`)) && faces.every((b) => /font-display:\s*swap/.test(b))
    && existe('assets/polices/OFL-Cinzel.txt') && existe('assets/polices/OFL-AlegreyaSans.txt'), fichiers.join(', '));
  check('… Cinzel laisse les chiffres (son 1 se lirait « I »)', /U\+0020-002F, U\+003A/.test(plage));
  check('… et ni la page ni le jeu ne demandent de feuille de style au réseau', !/fonts\.googleapis|fonts\.gstatic/.test(html + royaume + css) && !/fonts\.googleapis/.test(main) && !/chargerCaracteres/.test(main));
  const pieces = [...new Set([...['jeu', 'progression', 'collections', 'defis', 'guide', 'atelier'].map((n) => lire(`../css/${n}.css`)), royaume].join('').match(/assets\/interface\/[\w-]+\.webp/g))];
  check('le bronze, le cuir et le parchemin sont des images du jeu : livrées, gardées hors ligne', pieces.length >= 9 && pieces.every((x) => existe(x) && sw.includes(`'./${x}'`)), pieces.filter((x) => !existe(x) || !sw.includes(`'./${x}'`)).join(', ') || `${pieces.length} pièces`);
  check('l’affiche montre le peuple choisi — une image livrée par peuple',
    civs.every((c) => new RegExp(`<img class="couvercle-capitale" data-civ="${c}" src="([^"]+)" alt=""`).test(html)
      && existe(html.match(new RegExp(`<img class="couvercle-capitale" data-civ="${c}" src="([^"]+)"`))[1])
      && sansCommentaires.includes(`body[data-civ="${c}"] #start-screen .couvercle-capitale[data-civ="${c}"]`))
    && /display:\s*none/.test(regleB('#start-screen .couvercle-capitale')));
  check('la ligue est une plaque sur l’affiche ; les six portes du jeu sont des tuiles en bas',
    /position:\s*absolute/.test(regleB('#start-screen .prog-bandeau-ligue')) && /display:\s*contents/.test(regleB('#start-screen .prog-bandeau'))
    && /grid-column:\s*span 4/.test(lire('../css/collections.css').match(/#start-screen \.prog-bandeau-actions \.btn,[^}]*\}/)[0]) && /grid-template-columns:\s*repeat\(12,/.test(regleB('#start-screen .start-card')));
  const actions = html.slice(html.indexOf('<div class="start-actions">'), html.indexOf('<p id="palmares"'));
  check('« Jouer » est seul dans sa barre ; « Aide » est une tuile, qui dit si la liste est ouverte',
    actions.includes('id="btn-play"') && !actions.includes('btn-howto') && /<button id="btn-howto" class="btn" aria-expanded="false" aria-controls="howto" data-txt>Aide<\/button>/.test(html)
    && html.indexOf('id="btn-howto"') > html.indexOf('id="palmares"') && html.indexOf('id="btn-howto"') < html.indexOf('id="howto"')
    && /iconeSVG\('info', 16, 'inline'\)/.test(main) && /setAttribute\('aria-expanded'/.test(main));
  const hauteur = (x) => Number((regleB(x).match(/min-height:\s*(\d+)px/) || [0, 0])[1]);
  check('ce qui se touche garde 44 points au moins : plaque de ligue, tuiles, « Jouer », réglages, peuples',
    ['.prog-bandeau-ligue', '.prog-bandeau-actions .btn', '#btn-play', '.reglages summary', '.option.peuple', '.option.carte'].every((x) => hauteur(`#start-screen ${x}`) >= 44));
  check('rien que la page embarquée refuserait, et pas d’emoji', !/data:|blob:/.test(royaume) && !/\p{Extended_Pictographic}/u.test(royaume));

  // La partie : barres, menus, fenêtres.
  // Les noms de couleurs que lisent les règles de mise en place : ceux du parchemin pour toute la page, ceux du cuir là où il est le fond.
  const progressionCss = lire('../css/progression.css');
  const baseProgression = (progressionCss.match(/(?:^|\n):root\s*\{([^}]*)\}/) || ['', ''])[1];
  check('toute la page lit ces couleurs : texte à l’encre, fonds de parchemin ou de cuir, caractères des menus',
    [parchemin, cuir].every((v) => v('--text') === 'var(--b-encre)' && v('--border') === 'var(--b-trait)' && v('--muted') === 'var(--b-gris)' && v('--panel') === 'var(--b-papier)')
    && parchemin('--titre') === 'var(--b-titres)' && /background:\s*var\(--b-nuit\)/.test(regle('html, body')) && /font-family:\s*var\(--b-texte\)/.test(regle('html, body')));
  const NOMS_ACCENTS = ['--gold', '--good', '--warn', '--error'];
  const accents = [...NOMS_ACCENTS.map((n) => [n, parchemin(n), parchemin('--b-papier')]), ...NOMS_ACCENTS.map((n) => [n, cuir(n), cuir('--b-papier')])];
  check('… et leurs accents s’y lisent (contraste d’au moins 4,5)', accents.every(([, c, sur]) => hex(c) && contraste(c, sur) >= 4.5),
    accents.map(([n, c, sur]) => `${n.slice(2)} ${hex(c) ? contraste(c, sur).toFixed(1) : c}`).join(', '));
  const rangs = ['--commune', '--rare', '--epique', '--coffre-bois', '--coffre-argent', '--coffre-or', '--coffre-legendaire'].map((n) => [n, variable(baseProgression, n)]);
  check('… comme les rangs des troupes et des coffres', rangs.every(([, c]) => hex(c) && contraste(c, parchemin('--b-papier')) >= 4.5),
    rangs.map(([n, c]) => `${n.slice(2)} ${hex(c) ? contraste(c, parchemin('--b-papier')).toFixed(1) : c}`).join(', '));
  check('la barre du haut n’a pas de bandeau : des plaques posées sur la carte ; celle du bas est de cuir, sous sa baguette de bronze',
    /background:\s*none/.test(regleB('#hud #topbar')) && /barre\.webp/.test(regleB('#hud #bottombar')) && /cuir\.webp/.test(regleB('#hud #bottombar')));
  check('par équipes, le bouton de l’allié se range sous la mini-carte : les quatre pastilles gardent leur place sur un téléphone',
    /position:\s*absolute/.test(regleB('#hud #btn-allie')) && /width:\s*114px/.test(regleB('#hud #btn-allie')) && /content:\s*"Allié"/.test(regleB('#hud #btn-allie::after'))
    && /padding:\s*2px 5px/.test(regleB('#hud .res')));
  check('une barre qui défile garde la place de l’ombre de ses boutons', /padding-bottom:\s*6px/.test(regleB('#hud #worker-bar')) && /padding-bottom:\s*6px/.test(regleB('#hud #command-panel')));
  check('les boutons de la partie prennent les caractères des menus', /font-family:\s*var\(--b-texte\)/.test(regleB('#hud button')));
  // Les couleurs de camp écrites en texte : claires sur le cuir (score du haut), foncées sur le parchemin (tableau de fin).
  const camps = [...PLAYER_COLORS, ...COULEURS_EQUIPES], clairs = camps.map((c) => contraste(c.light, cuir('--b-papier'))), fonces = camps.map((c) => contraste(encreDeCamp(c), parchemin('--b-papier')));
  check('le score et le tableau de fin écrivent chaque camp dans un ton qui se lit : clair sur le cuir, foncé sur le parchemin (4,5 au moins)',
    /scoreMoi\.style\.color = [^;]*color\.light;/.test(ui) && /scoreAdverse\.style\.color = [^;]*color\.light;/.test(ui) && /color:\$\{encreDeCamp\(p\.color\)\}/.test(ui) && [...clairs, ...fonces].every((c) => c >= 4.5),
    `${clairs.map((c) => c.toFixed(1)).join(', ')} · ${fonces.map((c) => c.toFixed(1)).join(', ')}`);
}

// ---------------------------------------------------------------------------
// 3. L'habillage par peuple
// ---------------------------------------------------------------------------
console.log('\n--- L’habillage ---');
{
  const royaume = lire('../css/royaume.css');
  check('un seul habillage pour les quatre peuples : aucun ne redéfinit les fonds, les bords ni le texte',
    civs.every((c) => !new RegExp(`body\\[data-civ="${c}"\\]\\s*\\{`).test(css + royaume)) && !/--lueur|--creme/.test(css));
  const portraits = civs.map((c) => (css.match(new RegExp(`body\\[data-civ="${c}"\\], \\.portrait\\[data-civ="${c}"\\]\\s*\\{([^}]*)\\}`)) || ['', ''])[1]);
  for (const [i, c] of civs.entries()) {
    check(`${CIVILISATIONS[c].name} : le fond des portraits est la lumière du pays de ce qu’ils montrent`,
      ['--fond-portrait', '--fond-vignette'].every((n) => /^radial-gradient\(.*#[0-9a-f]{6}, #[0-9a-f]{6}\)$/i.test(variable(portraits[i], n) || '')));
  }
  check('quatre peuples : quatre affiches à l’accueil, quatre fonds de portrait en partie',
    new Set(civs.map((c) => (html.match(new RegExp(`couvercle-capitale" data-civ="${c}" src="([^"]+)"`)) || [])[1])).size === civs.length && new Set(portraits.map((p) => variable(p, '--fond-portrait'))).size === civs.length);
  // (Cachée en attendant ses couleurs, la carte laissait un écran vide au lancement. Elle se montre tout de
  // suite, sur le cuir, tant que le jeu n'a pas dit le peuple : aucune affiche avant lui.)
  check('au lancement, la carte d’accueil se montre tout de suite, sur le cuir : jamais cachée, jamais à l’affiche d’un autre peuple',
    /cuir\.webp/.test((royaume.match(/(?:^|\n)#start-screen\s*\{([^}]*)\}/) || ['', ''])[1]) && !/body:not\(\[data-civ\]\)[^{]*couvercle-capitale[^{]*\{[^}]*display:\s*block/.test(royaume)
    && !/attente-habillage/.test(css) && !/\.start-card[^{]*\{[^}]*visibility:\s*hidden/.test(css + royaume));
  check('la page attend le jeu pour s’habiller (pas de couleurs d’un peuple à la place d’un autre), puis porte celui que l’on joue',
    /<body>/.test(html)
    && /document\.body\.dataset\.civ = civDe\(civ\);/.test(main)
    && /function showStartScreen\(\) \{[\s\S]*?habiller\(settings\.civ\);/.test(main)
    && /currentGame = new Game\(options\);\s*habiller\(currentGame\.civ\);/.test(main)
    && /if \(illustre\) habiller\(settings\[cle\]\);/.test(main));
  check('une sauvegarde d’avant les civilisations s’habille en Atlantes', civDe(undefined) === 'atlante' && civDe('martien') === 'atlante' && civDe('solarien') === 'solarien');

  check('la mini-carte a son cadre de bronze', /border-image:\s*url\("\.\.\/assets\/interface\/filet\.webp"\)/.test(royaume.slice(royaume.lastIndexOf('#hud #minimap-wrap {')).split('}')[0]));
  check('les titres sont en « Cinzel », le reste en « Alegreya Sans » : les caractères livrés avec le jeu',
    /--titre:\s*var\(--b-titres\);/.test(css) && /font-family:\s*var\(--b-texte\)/.test(regle('html, body'))
    && ['.start-card h1', '#selection-panel .name', '.sheet-head h2', '.bc-name', '.modal-card h2'].every((s) => regle(s).includes('var(--titre)'))
    && !regle('.cmd-label').includes('--titre') && !regle('.bc-desc').includes('--titre') && !/Lilita|Nunito/.test(css + royaume + main + ui + html));
  // Les cibles de toucher ne bougent pas.
  const cibles = [['.btn', /min-height:\s*48px/], ['.option', /min-height:\s*52px/], ['.cmd', /min-height:\s*62px/],
    ['#btn-lacher', /width:\s*44px;\s*height:\s*44px/], ['.reglages summary', /min-height:\s*52px/], ['.bc-icon', /min-height:\s*46px/]];
  const petites = cibles.filter(([s, r]) => !r.test(regle(s))).map(([s]) => s);
  check('les cibles de toucher gardent leur taille (44 points au moins)', petites.length === 0 && /#btn-armee\s*\{\s*min-height:\s*44px/.test(css), petites.join(', '));
  // Menu Construire : la liste est une grille qui défile ; une hauteur minimale posée sur ses cartes
  // tassait les rangées, et le texte en sortait dès l'Âge Féodal. La hauteur vient de la case de l'icône.
  const carte = regle('.build-card').replace(/\/\*[\s\S]*?\*\//g, '');
  check('menu Construire : la hauteur d’une carte suit son texte (aucune hauteur imposée à la carte ni aux rangées)',
    !/(?:^|[\s;])(?:min-|max-)?height\s*:/.test(carte) && !/grid-(?:auto|template)-rows/.test(regle('.build-list'))
    && /overflow-y:\s*auto/.test(regle('.build-list')) && /padding:\s*8px 12px 8px 8px/.test(carte), carte.replace(/\s+/g, ' ').slice(0, 80));
  // Barre du bas : les portraits ne la font pas grandir plus que nécessaire.
  const pastille = regle('.chip img.visage');
  const cote = Number((pastille.match(/height:\s*(\d+)px/) || [])[1]);
  const marges = (pastille.match(/margin:\s*(-?\d+)px 0 (-?\d+)px/) || []).slice(1).map(Number);
  check('sélection multiple : une pastille à portrait n’est pas plus haute qu’une pastille à pictogramme (17 points d’icône)',
    cote >= 20 && marges.length === 2 && cote + marges[0] + marges[1] <= 17 && /padding:\s*5px 9px/.test(regle('.chip')), `${cote} px, marges ${marges.join(' et ')}`);
  check('la barre du bas garde sa marge d’origine sous sa baguette', /padding:\s*8px calc\(8px \+ var\(--safe-right\)\)/.test(regle('#bottombar')) && /top:\s*8px/.test(regle('#btn-lacher')));
  check('rien dans la feuille de style que la page embarquée refuserait (ni « data: » ni « blob: »)', !/data:|blob:/.test(css));
  check('aucun emoji dans la page', !/\p{Extended_Pictographic}/u.test(html));
}

// ---------------------------------------------------------------------------
// 4. Les images du jeu dans l'interface
// ---------------------------------------------------------------------------
console.log('\n--- Les images du jeu dans l’interface ---');
essai('images des bâtiments', () => {
  const cache = new Set([...lire('../sw.js').matchAll(/'\.\/([^']*)'/g)].map((m) => m[1]));
  const types = Object.keys(BUILDING_TYPES);
  const sol = types.map((t) => imageBatiment(t, 'solarien'));
  check('chaque bâtiment solarien a son illustration : celle de la carte, livrée et gardée hors ligne',
    sol.every((src, i) => src && src === ficheCiv(types[i], 'solarien').src && existe(src) && cache.has(src)) && new Set(sol).size === types.length,
    sol.filter((s) => !s || !existe(s)).join(', ') || `${sol.length} images`);
  check('une troupe, un type inconnu : pas d’illustration de bâtiment',
    imageBatiment('villager', 'solarien') === null && imageBatiment('militia', 'atlante') === null && imageBatiment('donjon', 'solarien') === null);
  check('tant que l’image atlante n’est pas chargée (ici, sans navigateur) : rien, l’appelant garde le pictogramme',
    types.every((t) => imageBatiment(t, 'atlante') === null));

  const menuSol = menuConstruire('solarien'), menuAtl = menuConstruire('atlante');
  check('menu Construire des Solariens : une carte par bâtiment, chacune avec son illustration',
    Object.keys(menuSol).length === types.length
    && types.every((t) => menuSol[t] && menuSol[t].vignette && menuSol[t].image === imageBatiment(t, 'solarien') && !menuSol[t].picto),
    types.filter((t) => !menuSol[t] || !menuSol[t].vignette).join(', '));
  check('… et toujours leurs noms solariens', menuSol.towncenter.nom === 'Palais du Soleil' && menuSol.mill.nom === 'Grenier' && menuSol.house.nom === 'Maison');
  check('menu Construire sans image chargée : le pictogramme, comme avant',
    Object.keys(menuAtl).length === types.length && types.every((t) => menuAtl[t] && !menuAtl[t].vignette && menuAtl[t].picto && !menuAtl[t].image));
});

essai('panneau de sélection', () => {
  const w = monde({ civs: ['solarien', 'atlante'] });
  w.players[0].age = AGES.length - 1;
  const faux = fausseInterface(w);
  const ecrit = (entite) => { faux.nodes.selection.innerHTML = ''; faux.renderSelectionPanel([entite]); return faux.nodes.selection.innerHTML; };

  const palais = ecrit(centre(w, 0));
  check('un bâtiment sélectionné a son illustration pour portrait, sur le sol de son peuple',
    /<div class="portrait batiment" data-civ="solarien"[^>]*><img src="assets\/solariens\/centre-ville\.webp"/.test(palais) && palais.includes('Palais du Soleil'),
    (palais.match(/<div class="portrait[^>]*>[^<]*<[^>]*>/) || [''])[0]);
  const adverse = ecrit(centre(w, 1));
  check('un bâtiment sans image chargée garde son pictogramme, sans cadre de bâtiment',
    /<div class="portrait" data-civ="atlante"[^>]*><svg/.test(adverse) && adverse.includes('(ennemi)'));
  const fellah = ecrit(w.units.find((u) => u.playerIndex === 0 && u.isVillager));
  check('une troupe garde son portrait, sur la couleur de son peuple',
    /<div class="portrait illustre" data-civ="solarien"[^>]*><img src="assets\/portrait-sol-fellah\.webp"/.test(fellah));

  // Les boutons de formation : le portrait de la troupe dans le peuple du joueur, à défaut son pictogramme.
  const caserne = batir(w, 0, 'barracks');
  faux.renderCommands([caserne]);
  const boutons = [...faux.nodes.commands.innerHTML.matchAll(/<span class="cmd-icon">([\s\S]*?)<\/span>\s*<span class="cmd-label">([^<]*)</g)]
    .map((m) => ({ nom: m[2], image: (m[1].match(/<img class="visage" src="([^"]+)"/) || [])[1] || null, picto: m[1].includes('<svg') }));
  const former = BUILDING_TYPES.barracks.trains.map((t) => ({ t, b: boutons.find((b) => b.nom === nomDe(t, 'solarien')) }));
  check('boutons de formation : chaque troupe y montre son portrait solarien — ou son pictogramme, faute de portrait',
    former.every(({ t, b }) => b && (portraitDe(t, 'solarien') ? b.image === portraitDe(t, 'solarien') && !b.picto : b.picto && !b.image))
    // (Depuis le portrait du Mercenaire atlante, toutes les troupes de la caserne ont le leur : plus aucun pictogramme.)
    && former.every(({ b }) => b.image) && portraitDe('triton', 'solarien') === 'assets/portrait-triton.webp',
    former.map(({ t, b }) => `${t} : ${b ? b.image || 'pictogramme' : 'absent'}`).join(' · '));
  check('… les autres boutons gardent leur pictogramme', boutons.filter((b) => !former.some((f) => f.b === b)).every((b) => b.picto && !b.image)
    && boutons.some((b) => b.nom === 'Ralliement'));

  // La file de production et la sélection multiple.
  caserne.queue.push({ id: 'militia', timeLeft: 5, total: 10 }, { id: 'forging', timeLeft: 5, total: 10 });
  const file = faux.renderQueue(caserne);
  check('file de production : le portrait pour une troupe, le pictogramme pour une technologie',
    file.includes(`<img class="visage" src="${portraitDe('militia', 'solarien')}"`) && (file.match(/<svg/g) || []).length === 1
    && (file.match(/data-cancel=/g) || []).length === 2);
  caserne.queue.length = 0;
  faux.nodes.selection.innerHTML = '';
  faux.renderSelectionPanel(w.units.filter((u) => u.playerIndex === 0 && !u.isAnimal));
  check('sélection multiple : une pastille par type, à son portrait',
    faux.nodes.selection.innerHTML.includes(`data-filter="villager"><img class="visage" src="${portraitDe('villager', 'solarien')}"`)
    && /unités sélectionnées/.test(faux.nodes.selection.innerHTML));

  // Les mêmes boutons côté Atlantes : leurs portraits à eux.
  const wa = monde({ civs: ['atlante', 'solarien'] });
  wa.players[0].age = AGES.length - 1;
  const fauxA = fausseInterface(wa);
  fauxA.renderCommands([batir(wa, 0, 'stable')]);
  check('chez les Atlantes, les portraits atlantes',
    BUILDING_TYPES.stable.trains.every((t) => !portraitDe(t, 'atlante') || fauxA.nodes.commands.innerHTML.includes(`src="${portraitDe(t, 'atlante')}"`))
    && !fauxA.nodes.commands.innerHTML.includes('portrait-sol-'));
  check('chaque portrait cité par le jeu est livré',
    Object.keys(UNIT_TYPES).every((t) => tous.every((c) => !portraitDe(t, c) || existe(portraitDe(t, c)))));
});

essai('écran de fin', () => {
  const victoire = { winner: 0, victory: true, time: 754 }, defaite = { winner: 1, victory: false, time: 754 };
  const palais = ficheCiv('towncenter', 'solarien').src;
  check('victoire : la capitale du joueur, debout', JSON.stringify(illustrationDeFin(victoire, 'solarien')) === JSON.stringify({ src: palais, classe: 'debout' }));
  check('défaite : la même, éteinte', JSON.stringify(illustrationDeFin(defaite, 'solarien')) === JSON.stringify({ src: palais, classe: 'tombe' }));
  check('égalité, ou image pas encore chargée : pas d’illustration',
    illustrationDeFin({ winner: -1, victory: false, time: 600 }, 'solarien') === null && illustrationDeFin(victoire, 'atlante') === null && illustrationDeFin(null, 'solarien') === null);
  const w = monde({ civs: ['solarien', 'atlante'] });
  const faux = fausseInterface(w);
  faux.showGameOver(victoire, null);
  const gagne = faux.fenetre;
  faux.showGameOver(defaite, null);
  check('l’écran de fin des Solariens a enfin son image, celle de leur Palais',
    gagne.includes(`<img class="fin-illustration debout" src="${palais}"`) && gagne.includes('Victoire !')
    && faux.fenetre.includes(`<img class="fin-illustration tombe" src="${palais}"`) && faux.fenetre.includes('Défaite'));
  check('le chevalier a quitté les écrans de fin, pour les deux peuples',
    !/heros\.webp|defaite\.webp|'heros'|'defaite'/.test(ui.replace("raison === 'heros'", '')) && !/heros|defaite\.webp/.test(gagne + faux.fenetre));
  check('l’écran de fin se déclare tel à sa fenêtre', !!faux.options && faux.options.fin === true && faux.options.wide === true);
  const vraie = Object.create(UI.prototype);
  vraie.nodes = { modal: { innerHTML: '', classList: { add() {}, remove() {} } } };
  vraie.showModal('<p>fin</p>', { wide: true, fin: true });
  const carteFin = vraie.nodes.modal.innerHTML;
  vraie.showModal('<p>pause</p>');
  check('… qui porte alors la classe « fin » — et elle seule : pause, aide et crédits gardent leur défilement',
    /^<div class="modal-card wide fin">/.test(carteFin) && /^<div class="modal-card ">/.test(vraie.nodes.modal.innerHTML)
    && (ui.match(/fin: true/g) || []).length === 1);
  const collants = regle('.modal-card.fin .modal-actions');
  check('css : « Nouvelle partie » et « Menu principal » collent au bas de la carte de fin, sur son fond',
    /position:\s*sticky/.test(collants) && /bottom:\s*0/.test(collants) && collants.includes('var(--panel-solid)')
    && /padding-bottom:\s*0/.test(regle('.modal-card.fin')));
  const court = (css.match(/@media \(max-height: (\d+)px\) \{ \.fin-illustration \{ height: (\d+)px; \} \}/) || []).slice(1).map(Number);
  check('css : sur un écran court, la capitale laisse la place au tableau des scores', court.length === 2 && court[0] >= 667 && court[1] < 132 && court[1] >= 60, court.join(' / '));
  check('css : debout elle est posée sur son ombre, sans halo ; tombée elle est éteinte',
    /filter:\s*drop-shadow\(0 2px 4px rgba\(20, 10, 2/.test(regle('.fin-illustration.debout')) && !/232, 182, 76/.test(css) && /grayscale/.test(regle('.fin-illustration.tombe')));
});

// ---------------------------------------------------------------------------
// 5. Rien n'a changé aux règles : deux parties témoins, et une sauvegarde
// ---------------------------------------------------------------------------
console.log('\n--- Les règles n’ont pas bougé ---');

/** L'état visible d'une partie (la même empreinte que test/simulation.test.js), condensé en huit chiffres. */
function empreinte(world) {
  const n = (v) => Math.round(v * 100) / 100;
  const texte = [
    't' + n(world.time),
    'r' + world.players.map((p) => [p.age, n(p.resources.food), n(p.resources.wood), n(p.resources.gold),
      p.pop, p.popCap, [...p.techs].sort().join('+')].join('/')).join('|'),
    'g' + world.map.resources.size,
    'u' + world.units.filter((u) => !u.dead)
      .map((u) => [u.id, u.type, n(u.x), n(u.y), n(u.hp), u.state, n(u.carry.amount)].join(','))
      .sort().join(';'),
    'b' + world.buildings.filter((b) => !b.dead)
      .map((b) => [b.id, b.type, n(b.hp), b.complete ? 1 : 0, n(b.buildProgress), b.queue.length].join(','))
      .sort().join(';'),
  ].join('#');
  let h = 0x811c9dc5;
  for (let i = 0; i < texte.length; i++) { h ^= texte.charCodeAt(i); h = Math.imul(h, 0x01000193) >>> 0; }
  return h.toString(16).padStart(8, '0');
}
/** Deux IA s'affrontent sur une graine, le temps donné. */
function partie(options, secondes) {
  const w = new World({ difficulty: 'normal', ...options });
  w.players[0].autoWorkers = true;
  w.ais.push(new AIPlayer(w, 0, DIFFICULTIES.normal));
  for (let i = 0; i < secondes * TICKS_PER_SECOND; i++) w.update(DT);
  return w;
}
essai('parties témoins', () => {
  // Empreintes relevées par ce même calcul — de nouveau le 13/10/2026 : les deux peuples se jouent autrement ; le 29/12/2026 : les troupes contournent les murs qui dépassent (js/debords.js), et marchent en ordre de bataille (js/formation.js ; l'Express seule en change), et l'ordinateur commence toujours par les tireurs en Express.
  // (— puis pour le pouvoir de chaque peuple, js/pouvoirs.js : sans lui et avec les anciens traits, ces parties se rejouaient encore à l'identique.)
  const classique = partie({ seed: 808, mapSize: 'small', mode: 'classique', civs: ['atlante', 'solarien'] }, 240);
  check('la partie Classique témoin (graine 808, quatre minutes) se rejoue à l’identique', empreinte(classique) === 'a6dde10c', empreinte(classique));
  const express = partie({ seed: 4242, mapSize: 'small', mode: 'express', civs: ['solarien', 'atlante'] }, 180);
  check('la partie Express témoin (graine 4242, trois minutes) aussi', empreinte(express) === '052479a2', empreinte(express));

  const instantane = JSON.parse(JSON.stringify(serializeWorld(classique)));
  const repris = restoreWorld(instantane);
  check('la sauvegarde garde sa version et se reprend dans le même état', SAVE_VERSION === 1 && instantane.version === 1 && !!repris && empreinte(repris) === empreinte(classique));
  for (let i = 0; i < 30 * TICKS_PER_SECOND; i++) { classique.update(DT); repris.update(DT); }
  check('… et la partie reprise continue comme l’autre', empreinte(repris) === empreinte(classique));
  for (const p of instantane.players) delete p.civ;
  const vieille = restoreWorld(instantane);
  check('une sauvegarde d’avant les civilisations se reprend, habillée en Atlantes', !!vieille && vieille.players.every((p) => civDe(p.civ) === 'atlante'));
});

console.log(`\n${failures === 0 ? '✅ Tous les tests passent' : '❌ ' + failures + ' test(s) en échec'}`);
process.exit(failures === 0 ? 0 : 1);
