// Direction artistique, lot « des troupes posées dans le monde » (octobre 2026) :
// les planches de chaque troupe, le tissu du camp, les retouches de couleur, le
// cochon, l'ombre portée et l'anneau de camp. Rien de tout cela ne se voit sous Node ;
// on en vérifie les fonctions pures, le dessin sur une fausse toile, et que la
// simulation n'a pas bougé d'un pas (mêmes parties sur les mêmes graines).
// Lancement : node test/da-troupes.test.js

import { existsSync, readFileSync } from 'node:fs';
import { World } from '../js/game.js';
import { serializeWorld, restoreWorld } from '../js/save.js';
import { PLAYER_COLORS, TICKS_PER_SECOND, UNIT_TYPES, tailleDe } from '../js/config.js';
import { MODELES, estDuCamp, retoucher } from '../js/modele3d.js';
import { ficheCiv } from '../js/sprites.js';
import { Renderer } from '../js/render.js';

const DT = 1 / TICKS_PER_SECOND;
let failures = 0;

function check(label, condition, detail = '') {
  const status = condition ? '  ok  ' : ' FAIL ';
  if (!condition) failures++;
  console.log(`[${status}] ${label}${detail ? ' — ' + detail : ''}`);
}

const lire = (chemin) => readFileSync(new URL(`../${chemin}`, import.meta.url), 'utf8');

/** Teinte (degrés), saturation et luminosité d'une couleur — le calcul de sprites.js. */
function tsl(r, g, b) {
  const max = Math.max(r, g, b) / 255, min = Math.min(r, g, b) / 255;
  const l = (max + min) / 2;
  if (max === min) return { t: 0, s: 0, l };
  const d = max - min;
  const s = l > 0.5 ? d / (2 - max - min) : d / (max + min);
  const R = r / 255, G = g / 255, B = b / 255;
  let h;
  if (max === R) h = ((G - B) / d + (G < B ? 6 : 0)) / 6;
  else if (max === G) h = ((B - R) / d + 2) / 6;
  else h = ((R - G) / d + 4) / 6;
  return { t: h * 360, s, l };
}
/** Une couleur passée par les retouches d'un modèle. */
function retouchee(couleur, regles) {
  const p = new Uint8ClampedArray([...couleur, 255]);
  retoucher(p, regles);
  return [p[0], p[1], p[2]];
}
const dit = (c) => `(${c.join(', ')})`;

console.log('=== Direction artistique : les troupes posées dans le monde ===\n');

// ---------------------------------------------------------------------------
// Toutes les troupes des huit peuples sortent du même atelier.
// ---------------------------------------------------------------------------
console.log('--- Chaque troupe a ses planches ---');
{
  const sans = Object.entries(MODELES).filter(([, m]) => !m.planches || !existsSync(new URL(`../${m.src}`, import.meta.url))).map(([k]) => k);
  check('aucune troupe n’est plus préparée par le téléphone : une fiche et des planches pour chacune', sans.length === 0, sans.join(', ') || `${Object.keys(MODELES).length} modèles`);
  const roles = ['villager', 'militia', 'spearman', 'archer', 'scout', 'knight', 'champion', 'priest', 'ram', 'catapult', 'pavoisier', 'frondeur', 'sapeur', 'crossbowman', 'horseArcher', 'hydra'];
  check('Solariens, Gorvaks, Astréens, Boréens, Sans-Repos, Kazéens et Océlans : seize troupes à eux, aucune en commun', ['solarien', 'orque', 'mage', 'boreen', 'mort', 'samourai', 'ocelan'].every((civ) => roles.every((r) => ficheCiv(r, civ)))
    && new Set(['solarien', 'orque', 'mage', 'boreen', 'mort', 'samourai', 'ocelan'].flatMap((civ) => roles.map((r) => ficheCiv(r, civ).modele))).size === 112);
}

// ---------------------------------------------------------------------------
// La couleur du camp, marquée par l'atelier dans l'opacité des pixels.
// ---------------------------------------------------------------------------
console.log('\n--- Le tissu du camp ---');
{
  check('opacité paire : le tissu du camp, même sur un bord fondu ; opacité impaire, ou pixel vide : le reste',
    [254, 200, 2].every((a) => estDuCamp(a)) && [255, 201, 1, 0].every((a) => !estDuCamp(a)));
}

// ---------------------------------------------------------------------------
// Les retouches de couleur, dont se servent les teintures (js/teintures.js).
// ---------------------------------------------------------------------------
console.log('\n--- Retoucher une fenêtre de teinte ---');
{
  const regles = [{ teinte: [14, 30], sat: 0.85, lum: 0.9 }];
  const peau = [202, 122, 67], or = [245, 193, 86], orSombre = [199, 136, 50], lin = [240, 236, 228], bleu = [38, 73, 167];
  const a = tsl(...peau), b = tsl(...retouchee(peau, regles));
  check('dans la fenêtre : la saturation et la clarté changent, pas la teinte',
    b.s < a.s * 0.9 && b.s > a.s * 0.75 && b.l < a.l * 0.93 && b.l > a.l * 0.85 && Math.abs(b.t - a.t) < 1.5, `${dit(peau)} → ${dit(retouchee(peau, regles))}`);
  check('hors de la fenêtre, rien ne bouge : ni l’or (40°), ni le lin, ni le bleu', [or, lin, bleu].every((k) => dit(retouchee(k, regles)) === dit(k)));
  const c = tsl(...orSombre), d = tsl(...retouchee(orSombre, regles));
  check('au bord de la fenêtre (35°), l’effet s’éteint sans couture : à peine touché', d.l <= c.l && d.l > c.l * 0.97 && d.s > c.s * 0.95, dit(retouchee(orSombre, regles)));
  check('un gris n’a pas de teinte : jamais retouché', dit(retouchee([120, 120, 120], regles)) === dit([120, 120, 120]));
  const p = new Uint8ClampedArray([202, 122, 67, 37]);
  retoucher(p, regles);
  check('l’opacité d’un pixel n’est jamais touchée', p[3] === 37 && p[0] < 202);
  const cedre = [{ teinte: [18, 60], satMin: 0.12, sat: 1.2, satPlafond: 0.55, lum: 0.66, tourne: -6 }];
  check('un plafond de saturation tient, même sur un or vif', tsl(...retouchee([252, 197, 81], cedre)).s <= 0.56);
}

// ---------------------------------------------------------------------------
// Le cochon.
// ---------------------------------------------------------------------------
console.log('\n--- Le cochon : de l’atelier, ses règles inchangées ---');
{
  const fiche = JSON.parse(lire('assets/troupes/cochon.json')), { repos } = fiche.clips;
  const haut = repos.hauteurMonde * (repos.ancreY / repos.cellH);
  check('dessiné à sa taille : il tient sous l’épaule d’un ouvrier', haut > 18 && haut < 46, `${haut.toFixed(1)} px monde au-dessus du sol`);
  check('ses règles n’ont pas bougé : ni son rayon, ni sa vitesse, ni sa viande',
    UNIT_TYPES.pig.radius === 8 && UNIT_TYPES.pig.speed === 0.6 && UNIT_TYPES.pig.hp === 9 && UNIT_TYPES.pig.food === 100 && UNIT_TYPES.pig.capturable === true);
}

// ---------------------------------------------------------------------------
// L'ombre portée et l'anneau de camp, dessinés sur une fausse toile.
// ---------------------------------------------------------------------------
console.log('\n--- Ombre portée et anneau de camp ---');
{
  const w = new World({ seed: 9, mapSize: 'small', difficulty: 'normal' });
  w.ais = [];
  const traces = [], arrets = [];
  const toile = new Proxy({ globalAlpha: 1 }, {
    get: (etat, nom) => (nom in etat ? etat[nom]
      : (...args) => { traces.push({ nom, args, trait: etat.strokeStyle, fond: etat.fillStyle, opacite: etat.globalAlpha, epaisseur: etat.lineWidth }); }),
    set: (etat, nom, valeur) => { etat[nom] = valeur; return true; },
  });
  let toiles = 0;
  globalThis.document = {
    createElement: () => {
      toiles++;
      return {
        getContext: () => new Proxy({}, {
          get: (etat, nom) => (nom === 'createRadialGradient' ? () => ({ addColorStop: (ou, couleur) => arrets.push([ou, couleur]) })
            : nom in etat ? etat[nom] : () => {}),
          set: (etat, nom, valeur) => { etat[nom] = valeur; return true; },
        }),
      };
    },
  };
  const rendu = Object.create(Renderer.prototype);
  Object.assign(rendu, { world: w, ctx: toile });
  const EST = 0, SUD = Math.PI / 2;
  const poser = (joueur, type, cap) => {
    const u = type === 'pig' || type === 'deer' ? w.spawnAnimal(type, 600, 600, joueur) : w.spawnUnit(joueur, type, 600, 600);
    u.x = 600; u.y = 600; u.facing = cap;
    return u;
  };
  const soldat = poser(0, 'militia', SUD), adverse = poser(1, 'spearman', SUD);
  const cavalierProfil = poser(0, 'knight', EST), cavalierFace = poser(0, 'knight', SUD);
  const belier = poser(0, 'ram', EST), hydre = poser(0, 'hydra', EST);
  const cerf = poser(-1, 'deer', EST), cochonSauvage = poser(-1, 'pig', EST), cochonPris = poser(0, 'pig', EST);

  // L'empreinte au sol.
  const e = (u) => rendu.empreinte(u);
  const vu = (u) => u.radius * tailleDe(u.def);   // son rayon tel qu'on le montre (js/config.js, TAILLE_TROUPES)
  check('l’empreinte d’un fantassin : son rayon à l’échelle, à peu près', e(soldat) >= vu(soldat) && e(soldat) <= vu(soldat) * 1.15, `${e(soldat).toFixed(1)} px`);
  check('un cheval de profil a une empreinte plus large que de face, et qu’un homme', e(cavalierProfil) > e(cavalierFace) * 1.3 && e(cavalierFace) > e(soldat));
  check('engins et Hydre : plus larges encore (cavalerie < bélier < Hydre)', e(belier) > e(cavalierProfil) && e(hydre) > e(belier) && e(hydre) >= vu(hydre) * 1.8,
    `${e(cavalierProfil).toFixed(1)} < ${e(belier).toFixed(1)} < ${e(hydre).toFixed(1)} px`);
  // Une troupe cuite est montrée sous une de huit vues (voir vueDe) : c'est
  // elle qui donne le profil, pas le cap de la simulation ni son lissage.
  const vue = (u, k) => { u._vue3d = { x: 0, y: 0, k, t: 0 }; u._empreinte = undefined; return e(u); };
  const face = vue(cavalierFace, 0), profil = vue(cavalierFace, 2);
  check('l’empreinte suit la VUE affichée quand la troupe en a une, pas le cap de la simulation',
    Math.abs(profil - e(cavalierProfil)) < 1e-9 && vue(cavalierFace, 1) > face && vue(cavalierFace, 1) < profil && Math.abs(vue(cavalierFace, 4) - face) < 1e-9);
  check('un demi-tour (de l’est à l’ouest) ne la change pas : l’anneau ne se pince plus', Math.abs(vue(cavalierFace, 6) - profil) < 1e-9 && Math.abs(vue(cavalierFace, 5) - vue(cavalierFace, 3)) < 1e-9);
  // Elle rejoint sa largeur à vitesse bornée, au fil de l'horloge du rendu.
  rendu.horloge = 10;
  vue(cavalierFace, 2);
  cavalierFace._vue3d.k = 0;                       // la vue passe du profil à la face
  const meme = e(cavalierFace);
  rendu.horloge += 1 / 60;
  const suivante = e(cavalierFace), encore = e(cavalierFace);
  check('un changement de vue ne la fait pas sauter : un demi-pixel monde par image au plus',
    meme === profil && suivante < profil && profil - suivante <= 0.5 + 1e-9 && profil - suivante > 0.2, `${profil.toFixed(2)} puis ${suivante.toFixed(2)} px`);
  check('ombre, anneau et cercle de sélection d’une même image ont la même largeur', encore === suivante);
  for (let i = 0; i < 30; i++) { rendu.horloge += 1 / 60; e(cavalierFace); }
  check('… et elle arrive à sa largeur, sans la dépasser (une demi-seconde plus tard)', Math.abs(e(cavalierFace) - face) < 1e-9);
  cavalierFace._vue3d.k = 2;
  rendu.horloge += 3;
  check('une troupe restée hors champ reprend sa largeur du moment, sans glisser', Math.abs(e(cavalierFace) - profil) < 1e-9);
  cavalierFace._vue3d.k = 0;
  rendu.horloge += 1 / 60;
  const fantassin = e(soldat);
  soldat._vue3d = { x: 0, y: 0, k: 2, t: 0 };
  check('un fantassin a la même empreinte sous toutes les vues', e(soldat) === fantassin);
  soldat._vue3d = undefined; cavalierFace._vue3d = undefined; cavalierFace._empreinte = undefined;
  delete rendu.horloge;

  // Une troupe pivote : elle passe par toutes les vues du chemin, sans en sauter ni revenir en arrière.
  const tours = (de, vers, fin, naval = false, bruit = () => 0) => {
    const u = { def: { naval } }, r = Object.create(Renderer.prototype), vues = []; r.horloge = 10;
    r.vueDe(u, de, fin);
    for (let i = 0; i < 180; i++) { r.horloge += 1 / 60; const k = r.vueDe(u, vers + bruit(i), fin); if (k !== vues[vues.length - 1]) vues.push(k); }
    return vues;
  };
  const suite = (v, pas) => v.every((k, i) => !i || Math.abs(((k - v[i - 1]) % 8 + 12) % 8 - 4) <= pas);
  const demiTour = tours(0, Math.PI, true), entier = tours(0, Math.PI, false), navire = tours(0, Math.PI, false, true);
  check('un demi-tour passe par les neuf vues, demies comprises, une à une', demiTour.length === 9 && suite(demiTour, 0.5), demiTour.join(' '));
  check('sans demi-vues (à l’arrêt, au combat), par les cinq, une à une', entier.length === 5 && suite(entier, 1), entier.join(' '));
  check('un navire vire de même', navire.length === 5 && suite(navire, 1), navire.join(' '));
  const cahots = tours(0.2, 0.2, true, false, (i) => (i % 6 < 3 ? 0.22 : -0.22));
  check('poussée par ses voisines près d’une limite, elle ne bat pas d’une vue à l’autre', cahots.length === 1, cahots.join(' '));
  {
    const u = { def: {} }, r = Object.create(Renderer.prototype); r.horloge = 5; r.vueDe(u, 0.4, true); const marche = u._vue3d.k;
    for (let i = 0; i < 30; i++) { r.horloge += 1 / 60; r.vueDe(u, 0.4, false); }
    check('à l’arrêt, elle se pose sur l’une des huit vues', !Number.isInteger(marche) && Number.isInteger(u._vue3d.k), `${marche} puis ${u._vue3d.k}`);
  }

  // L'ombre.
  const ombre = (u) => { traces.length = 0; rendu.dessinerOmbre(u); return traces.filter((t) => t.nom === 'drawImage'); };
  const o = ombre(soldat);
  const sol = soldat.y + soldat.radius * 0.45;
  check('chaque troupe a son ombre : une image, étirée', o.length === 1 && o[0].args.length === 5);
  const [, ox, oy, ol, oh] = o[0] ? o[0].args : [0, 0, 0, 0, 0];
  check('décalée en bas à droite, du côté de l’ombre des bâtiments', ox + ol / 2 > soldat.x + 1 && oy + oh / 2 > sol + 0.5,
    `centre (${(ox + ol / 2 - soldat.x).toFixed(1)}, ${(oy + oh / 2 - sol).toFixed(1)}) px du pied`);
  check('à la taille de l’empreinte, et aplatie comme le sol', ol > e(soldat) * 2 && ol < e(soldat) * 3 && oh < ol * 0.55 && oh > ol * 0.35);
  check('elle reste au sol : sous les pieds, pas sous le corps', oy < sol && oy + oh > sol);
  const largeur = (u) => { const t = ombre(u)[0]; return t ? t.args[3] : 0; };
  check('plus large pour la cavalerie, les engins et l’Hydre', largeur(cavalierProfil) > ol * 1.5 && largeur(belier) > largeur(cavalierProfil) && largeur(hydre) > largeur(belier));
  check('les animaux sauvages ont la leur aussi', ombre(cerf).length === 1 && ombre(cochonSauvage).length === 1);
  check('l’image de l’ombre n’est fabriquée qu’une fois, pas à chaque troupe', toiles === 1, `${toiles} toile(s)`);
  const alpha = (c) => Number((String(c).match(/,\s*([\d.]+)\)$/) || [0, NaN])[1]);
  check('bien visible au cœur (0,38 au moins), fondue au bord (0)', arrets.length >= 2 && alpha(arrets[0][1]) >= 0.38 && alpha(arrets[0][1]) <= 0.5
    && arrets[arrets.length - 1][0] === 1 && alpha(arrets[arrets.length - 1][1]) === 0, arrets.map((a) => a.join(' : ')).join(' ; '));

  // L'anneau.
  const anneau = (u) => { traces.length = 0; rendu.dessinerSocle(u); return traces.slice(); };
  const t = anneau(soldat);
  const ellipse = t.find((c) => c.nom === 'ellipse'), fond = t.filter((c) => c.nom === 'fill'), traits = t.filter((c) => c.nom === 'stroke');
  check('la marque de camp est une ellipse posée sur l’empreinte, aux pieds',
    !!ellipse && Math.abs(ellipse.args[0] - soldat.x) < 1e-9 && Math.abs(ellipse.args[1] - (sol - 1)) < 1e-9 && Math.abs(ellipse.args[2] - e(soldat)) < 1e-9 && ellipse.args[3] < ellipse.args[2] * 0.55);
  check('à peine remplie (15 à 20 %) : l’ombre se voit dedans', fond.length === 1 && fond[0].fond === PLAYER_COLORS[0].main && fond[0].opacite >= 0.15 && fond[0].opacite <= 0.2,
    fond[0] ? `opacité ${fond[0].opacite}` : '');
  const dernier = traits[traits.length - 1];
  check('son trait est de la couleur franche du camp, d’environ 1,5 px monde, à pleine opacité',
    !!dernier && dernier.trait === PLAYER_COLORS[0].main && dernier.epaisseur >= 1.3 && dernier.epaisseur <= 1.8 && dernier.opacite === 1);
  check('la toile retrouve sa pleine opacité après l’anneau', toile.globalAlpha === 1);
  check('plus de pastille pâle : la couleur claire du camp ne sert plus au sol', !t.some((c) => c.trait === PLAYER_COLORS[0].light || c.fond === PLAYER_COLORS[0].light));
  const rougeTrace = anneau(adverse).filter((c) => c.nom === 'stroke').pop();
  check('l’adversaire a son anneau rouge', !!rougeTrace && rougeTrace.trait === PLAYER_COLORS[1].main);
  check('un animal sauvage n’a pas de camp : pas d’anneau ; un cochon capturé en a un', anneau(cerf).length === 0 && anneau(cochonSauvage).length === 0
    && anneau(cochonPris).some((c) => c.nom === 'stroke' && c.trait === PLAYER_COLORS[0].main));
  const grand = anneau(hydre).find((c) => c.nom === 'ellipse');
  check('l’anneau de l’Hydre est à la taille de son empreinte, pas de son rayon', !!grand && grand.args[2] >= vu(hydre) * 1.8);
  delete globalThis.document;

  // Les couleurs de camp.
  const rvb = (hex) => [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16));
  const [br, bv, bb] = rvb(PLAYER_COLORS[0].main), [rr, rv, rb] = rvb(PLAYER_COLORS[1].main);
  check('le rouge de l’adversaire est franc, pas rose', rr >= 210 && rv <= 60 && rb <= 60 && tsl(rr, rv, rb).s > 0.75, PLAYER_COLORS[1].main);
  check('le bleu du joueur est franc', bb >= 210 && br <= 70 && tsl(br, bv, bb).s > 0.75, PLAYER_COLORS[0].main);

  // Le dessin : ce qui est au sol passe avant les corps, pour toute une suite de troupes.
  const source = lire('js/render.js');
  const boucle = source.slice(source.indexOf('  drawEntities() {'), source.indexOf('  piedDeLEtendard(b) {'));
  const ombres = boucle.indexOf('this.dessinerOmbre(list['), anneaux = boucle.indexOf('this.dessinerSocle(list['), corps = boucle.indexOf('this.drawUnit(e);');
  check('dans l’ordre du peintre, les ombres d’une suite de troupes, puis leurs anneaux, puis leurs corps',
    ombres > 0 && anneaux > ombres && corps > anneaux
    && /if \(i === 0 \|\| list\[i - 1\]\.kind !== 'unit'\) \{\s*let fin = i;\s*while \(fin < list\.length && list\[fin\]\.kind === 'unit'\) this\.dessinerOmbre\(list\[fin\+\+\]\);/.test(boucle)
    && /for \(let j = i; j < fin; j\+\+\) this\.dessinerSocle\(list\[j\]\);\s*\}\s*this\.drawUnit\(e\);/.test(boucle));
  check('l’anneau n’est plus dessiné avec le corps : il ne passe sur les jambes d’aucune voisine', source.split('this.dessinerSocle(').length === 2);
  check('rien ne fabrique de dégradé à chaque troupe dessinée', !/createRadialGradient/.test(source.slice(source.indexOf('  dessinerOmbre(u) {'), source.indexOf('  dessinerModele3D(u, sprite, x, y, anim) {'))));
  // L'anneau reste au sol : il ne suit pas le balancement du corps.
  const pose = anneau(soldat).find((c) => c.nom === 'ellipse');
  check('l’anneau est posé aux pieds de l’unité, où qu’en soit son pas', !!pose && pose.args[0] === soldat.x && pose.args[1] === soldat.y + soldat.radius * 0.45 - 1);
}

// ---------------------------------------------------------------------------
// Aucune règle n'a changé : mêmes parties sur les mêmes graines.
// ---------------------------------------------------------------------------
console.log('\n--- La simulation se déroule à l’identique ---');
{
  // L'empreinte de simulation.test.js : tout ce qu'un joueur peut distinguer.
  const empreinte = (world) => {
    const n = (v) => Math.round(v * 100) / 100;
    return [
      't' + n(world.time),
      'r' + world.players.map((p) => [p.age, n(p.resources.food), n(p.resources.wood), n(p.resources.gold), p.pop, p.popCap, [...p.techs].sort().join('+')].join('/')).join('|'),
      'g' + world.map.resources.size,
      'u' + world.units.filter((u) => !u.dead).map((u) => [u.id, u.type, n(u.x), n(u.y), n(u.hp), u.state, n(u.carry.amount)].join(',')).sort().join(';'),
      'b' + world.buildings.filter((b) => !b.dead).map((b) => [b.id, b.type, n(b.hp), b.complete ? 1 : 0, n(b.buildProgress), b.queue.length].join(',')).sort().join(';'),
    ].join('#');
  };
  const condense = (texte) => {
    let h = 0x811c9dc5;
    for (let i = 0; i < texte.length; i++) h = Math.imul(h ^ texte.charCodeAt(i), 0x01000193) >>> 0;
    return `${h.toString(16)}-${texte.length}`;
  };
  // Empreintes relevées sur le jeu d'AVANT ce lot (commit 08481a4), mêmes
  // graines, mêmes durées. Ce lot ne touche à aucune règle : elles ne doivent
  // pas bouger. (Si une règle change un jour à dessein, les relever de nouveau.)
  const parties = [
    // (Relevées de nouveau le 13/10/2026 : une règle a changé à dessein — les deux peuples se jouent autrement ;
    // et le 29/12/2026 : les troupes contournent les murs qui dépassent des bâtiments, js/debords.js,
    // puis marchent en ordre de bataille, js/formation.js, et chaque peuple a son pouvoir, js/pouvoirs.js.)
    [{ seed: 2026, mapSize: 'small', difficulty: 'normal', civs: ['atlante', 'solarien'] }, 11, 'b998fbe3-2756'],
    [{ seed: 77, mapSize: 'medium', difficulty: 'hard', civs: ['solarien', 'atlante'] }, 9, '7168a39f-3038'],
  ];
  for (const [options, minutes, attendue] of parties) {
    const w = new World(options);
    for (let i = 0; i < minutes * 60 * TICKS_PER_SECOND; i++) w.update(DT);
    const obtenue = condense(empreinte(w));
    check(`graine ${options.seed} (${options.civs.join(' contre ')}), ${minutes} minutes : la partie est celle du dernier relevé`, obtenue === attendue,
      `${w.units.filter((u) => !u.dead).length} unités, ${w.buildings.filter((b) => !b.dead).length} bâtiments — ${obtenue}`);
    if (options.seed === 2026) {
      // Une sauvegarde se reprend : même état, et les couleurs de camp du jour.
      const repris = restoreWorld(JSON.parse(JSON.stringify(serializeWorld(w))));
      check('une partie sauvegardée se reprend à l’identique, avec les couleurs de camp d’aujourd’hui',
        !!repris && empreinte(repris) === empreinte(w) && repris.players[0].color.main === PLAYER_COLORS[0].main && repris.players[1].color.main === PLAYER_COLORS[1].main);
    }
  }
}

console.log(`\n${failures === 0 ? '✅ Tous les tests passent' : '❌ ' + failures + ' test(s) en échec'}`);
process.exit(failures === 0 ? 0 : 1);
