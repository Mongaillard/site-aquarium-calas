// Les histoires des huit peuples : « La Nuit des huit feux ». Huit campagnes de trois
// missions (js/histoire.js), les petites scènes qui les racontent (js/histoire-scenes.js),
// ce qui les joue sans rien changer à la partie (js/scenes.js), ce que le profil en
// retient, et leurs écrans. Sans navigateur (l'écran d'une scène : test/histoire.test.mjs).
// Lancement : node test/histoire.test.js

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { TILE, CIVILISATIONS, BUILDING_TYPES, portraitDe, troupeDe } from '../js/config.js';
import { MISSIONS, CAMPAGNES, textesATraduire as textesDesMissions } from '../js/histoire.js';
import { PERSONNAGES, SCENES, sceneDe, heureDe, momentsDe, textesATraduire as textesDesScenes } from '../js/histoire-scenes.js';
import { SCENARIOS, CHAPITRES, missionsDe, optionsDeScenario, butsDe, consigneDe } from '../js/scenarios.js';
import { Scene } from '../js/scenes.js';
import { lieuDeLaScene } from '../js/recit.js';
import { World } from '../js/game.js';
import { serializeWorld, restoreWorld, PROGRESSION_KEY } from '../js/save.js';
import { PROGRESSION as R } from '../js/progression-config.js';
import { profilNeuf, appliquerScenario, etatDeLaCampagne, histoiresFinies, scenarioOuvert } from '../js/progression.js';
import { PIECES, composerTitre } from '../js/collections-config.js';
import { ouvrirProgression, installerProgression, reglerPeuple, htmlBandeau } from '../js/progression-ecrans.js';
import { htmlFinDeScenario } from '../js/defis-ecrans.js';
import { jouer as automate } from '../outils/histoire.mjs';

const RACINE = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const lire = (f) => fs.readFileSync(path.join(RACINE, f), 'utf8');

let failures = 0;
function check(label, condition, detail = '') {
  if (!condition) failures++;
  console.log(`[${condition ? '  ok  ' : ' FAIL '}] ${label}${!condition && detail ? ' — ' + detail : ''}`);
}
const egal = (a, b) => JSON.stringify(a) === JSON.stringify(b);
/** Tout ce qui cloche, d'un coup : chaque défaut se dit, et l'essai montre les trois premiers. */
const sansDefaut = (label, defauts) => check(label, defauts.length === 0, defauts.slice(0, 3).join(' | '));
const avancer = (monde, secondes) => { for (let i = 0; i < Math.round(secondes * 20) && !monde.gameOver; i++) monde.update(1 / 20); };
const partie = (id) => new World({ ...optionsDeScenario({ id }, ['atlante']), difficulty: 'normal' });
const ids = Object.keys(MISSIONS), peuples = Object.keys(CIVILISATIONS);
const toutesLesScenes = ids.flatMap((id) => Object.entries(SCENES[id] || {}).map(([moment, s]) => [`${id}/${moment}`, s, id, moment]));

// --- Les campagnes et les missions ----------------------------------------------------------------
console.log('--- Les campagnes ---');
{
  check('une campagne par peuple, et tous les peuples en ont une', egal(Object.keys(CAMPAGNES).sort(), [...peuples].sort()) && Object.values(CAMPAGNES).every((c) => c.id === c.civ && CHAPITRES[c.id] === c));
  check('trois missions chacune, jouées avec leur peuple, dans l’ordre du profil',
    R.campagne.chapitres.filter((c) => c.libre).length === 8 && R.campagne.chapitres.filter((c) => c.libre).every((c) => CAMPAGNES[c.id] && c.missions.length === 3 && egal(c.missions, missionsDe(c.id)) && c.missions.every((id) => MISSIONS[id].civ === c.id)));
  check('chaque mission est un scénario du jeu, avec un identifiant que le profil sait garder', ids.length === 24 && ids.every((id) => SCENARIOS[id] === MISSIONS[id] && MISSIONS[id].id === id && /^[A-Za-z]{1,24}$/.test(id)));
  sansDefaut('trois étoiles différentes, et la première est de réussir', ids.filter((id) => { const b = butsDe(MISSIONS[id], MISSIONS[id].civ); return b.length !== 3 || new Set(b).size !== 3 || b[0] !== 'Réussir la mission' || b.some((t) => /undefined|NaN|\{\d\}/.test(t)); }));
  sansDefaut('une à trois étapes, chacune avec sa consigne et son but', ids.filter((id) => { const e = MISSIONS[id].etapes; return e.length < 1 || e.length > 3 || e.some((x) => !x.but || !x.consigne || x.consigne.length > 90); }));
  const troupes = (o) => Object.keys(o || {});
  sansDefaut('les troupes et les bâtiments nommés existent', ids.flatMap((id) => {
    const m = MISSIONS[id], face = m.civAdverse, moi = m.civ;
    return [
      ...troupes(m.troupes).map((t) => [moi, t]), ...(m.heros ? [[moi, m.heros.type]] : []),
      ...(m.postes || []).flatMap((p) => troupes(p.troupes).map((t) => [face, t])),
      ...m.etapes.flatMap((e) => [...troupes(e.renforts && e.renforts.troupes).map((t) => [moi, t]), ...(e.vagues || []).flatMap((v) => troupes(v.troupes).map((t) => [face, t])), ...(e.chef ? [[face, e.chef.type]] : [])]),
    ].filter(([civ, t]) => !CIVILISATIONS[civ] || !troupeDe(t, civ)).map((x) => `${id} ${x}`)
      .concat([...((m.camp && m.camp.batiments) || []), ...(m.postes || []).flatMap((p) => p.batiments || []), ...(m.format.batimentsDeDepart || [])].filter((b) => !BUILDING_TYPES[b]).map((b) => `${id} ${b}`));
  }));
  // (Une caserne de départ posée entre deux forêts murait la base du Duel sous les cerisiers : le pont y était hors d'atteinte.)
  const relie = (w, d, l) => { const m = w.map, a = m.findFreeTile(d.tx, d.ty), b = m.findFreeTile(l.tx, l.ty); return m.floodReaches(a, b); };
  sansDefaut('de la base, ou de la troupe, on va à pied à chaque lieu nommé, et l’ennemi en vient', ids.flatMap((id) => {
    const w = partie(id), u = w.scenario.leHeros() || w.scenario.miennes()[0], d = { tx: Math.floor(u.x / TILE), ty: Math.floor(u.y / TILE) };
    return Object.entries(w.scenario.lieux).filter(([, l]) => !relie(w, d, l)).map(([nom]) => `${id} ${nom}`);
  }));
  {
    const w = new World({ seed: 228 * 7919 + 13, mode: 'escarmouche', mapSize: 'small' }), [x, y] = w.buildings.filter((b) => b.type === 'towncenter');
    check('… ni une partie ordinaire ne commence murée par sa propre caserne', w.buildings.filter((b) => b.type === 'barracks').length === 2 && relie(w, x, y));
  }
  check('deux mots de titre par campagne, gagnés et jamais vendus', R.campagne.chapitres.filter((c) => c.libre).every((c) => PIECES[c.pieces.fini].genre === 'grade' && PIECES[c.pieces.etoiles].genre === 'epithete')
    && composerTitre(PIECES['campagne.orque-grade'].nom, PIECES['campagne.orque-epithete'].nom) === 'Innocent de la Casserole');
}

// --- Le départ de chaque mission, et la sauvegarde ------------------------------------------------
console.log('\n--- Les missions dans la partie ---');
{
  const defauts = [], reprises = [], consignes = [];
  for (const id of ids) {
    const m = MISSIONS[id], w = partie(id), s = w.scenario;
    avancer(w, 4);
    if (w.players[w.humanIndex].civ !== m.civ) defauts.push(`${id} : pas le bon peuple`);
    if (w.gameOver) defauts.push(`${id} : finie avant d’avoir commencé (${w.gameOver.scenario.raison})`);
    if (m.heros && (!s.leHeros() || s.leHeros().maxHp < m.heros.vie)) defauts.push(`${id} : ${m.heros.nom} n’est pas là`);
    if (m.sansBase && w.buildings.some((b) => b.playerIndex === w.humanIndex && b.type === 'towncenter')) defauts.push(`${id} : une base de trop`);
    if (consigneDe(m, m.civ).length < 15) consignes.push(id);
    for (const [nom, l] of Object.entries(s.lieux)) if (!(l.tx >= 2 && l.ty >= 2 && l.tx < w.map.w - 2 && l.ty < w.map.h - 2)) defauts.push(`${id} : ${nom} hors de la carte`);
    // (On quitte au milieu de la deuxième étape, et l'on revient : même étape, même héros.)
    const r = restoreWorld(JSON.parse(JSON.stringify(serializeWorld(w))));
    avancer(w, 3); avancer(r, 3);
    const e = (x) => [x.scenario.etape, x.time, x.units.filter((u) => !u.dead).length, x.scenario.leHeros() && Math.round(x.scenario.leHeros().hp), x.scenario.leHeros() && x.scenario.leHeros().maxHp];
    if (!egal(e(w), e(r))) reprises.push(`${id} ${JSON.stringify([e(w), e(r)])}`);
  }
  sansDefaut('les vingt-quatre commencent : leur peuple, leur héros, leurs lieux sur la carte', defauts);
  sansDefaut('une mission quittée puis reprise se retrouve à la même étape, avec le même héros', reprises);
  sansDefaut('chacune dit d’entrée ce qu’il faut faire', consignes);

  const phare = partie('atlPhare'), s = phare.scenario, h = s.leHeros(), l = s.lieux.phare;
  h.x = l.x; h.y = l.y;
  for (const u of phare.units) if (u.playerIndex !== phare.humanIndex && !u.isAnimal) { u.hp = 0; u.dead = true; }
  phare.drainEvents(); avancer(phare, 1);
  const ev = phare.drainEvents();
  check('arrivé au phare, l’étape suivante commence, et l’écran en est averti', s.etape === 1 && ev.some((e) => e.type === 'etape'), JSON.stringify(ev.map((e) => e.type)));
  check('… avec ses renforts', s.miennes('spearman').length >= 2);
  const r = restoreWorld(JSON.parse(JSON.stringify(serializeWorld(phare))));
  check('… et la sauvegarde retient l’étape', r.scenario.etape === 1 && r.scenario.leHeros().maxHp === h.maxHp);

  // Un héros qui a une base se relève ; un héros sans base, non.
  const tue = (w) => { const x = w.scenario.leHeros(); x.takeDamage ? x.takeDamage(1e6, null, w) : (x.hp = 0); if (!x.dead) { x.hp = 0; x.dead = true; } avancer(w, 0.3); };
  tue(phare);
  check('Théron tombe : la partie continue', !phare.gameOver && !phare.scenario.leHeros());
  avancer(phare, 46);
  check('… et il revient à sa base, avec toute sa vie', !phare.gameOver ? !!phare.scenario.leHeros() && phare.scenario.leHeros().maxHp === h.maxHp : phare.gameOver.scenario.raison !== 'heros', JSON.stringify(phare.gameOver && phare.gameOver.scenario));
  const fuite = partie('astEleve'); avancer(fuite, 1); tue(fuite);
  check('sans base, le héros n’a qu’une vie : la mission est perdue', !!fuite.gameOver && !fuite.gameOver.victory && fuite.gameOver.scenario.raison === 'heros');

  const gagnees = ['astEleve', 'solCaravane', 'oceEtoiles', 'gorPillage'].map((id) => automate(id));
  sansDefaut('quatre missions jouées jusqu’au bout par le joueur automatique (npm run histoire), toutes gagnées', gagnees.filter((g) => !g.victoire || g.etape < 2).map((g) => `${g.id} ${g.raison} ${g.temps}`));
}

// --- Les petites scènes ---------------------------------------------------------------------------
console.log('\n--- Les petites scènes ---');
{
  sansDefaut('chaque mission en a une avant, une à chaque nouvelle étape, et une après la victoire', ids.filter((id) => !egal(momentsDe(id), ['debut', ...MISSIONS[id].etapes.slice(1).map((_, i) => String(i + 1)), 'fin'])));
  sansDefaut('chacun est présent quand il parle, marche, frappe ou tombe', toutesLesScenes.flatMap(([ou, s]) => s.plans.flatMap((p, i) => [
    ...(p.qui && !p.nom ? [p.qui] : []), ...Object.keys(p.va || {}), ...Object.keys(p.regarde || {}), ...Object.keys(p.frappe || {}), ...Object.values(p.frappe || {}), ...(p.tombe || []), ...(p.parait || []), ...(p.disparait || []),
  ].filter((c) => !s.acteurs[c]).map((c) => `${ou} plan ${i} : ${c}`))));
  sansDefaut('chaque réplique dit quelque chose, et a un nom à afficher', toutesLesScenes.flatMap(([ou, s]) => s.plans.filter((p) => p.qui && (!p.dit || !(p.nom || PERSONNAGES[p.qui]))).map((p) => `${ou} ${p.qui} : ${p.dit}`)));
  sansDefaut('ceux qui ont un nom ont aussi un visage', Object.entries(PERSONNAGES).filter(([, p]) => { const f = portraitDe(p.type, p.civ); return !f || !fs.existsSync(path.join(RACINE, f)); }).map(([c]) => c));
  sansDefaut('une scène se lit en moins d’une minute et demie, sans la toucher', toutesLesScenes.filter(([ou, s]) => !ou.endsWith('epilogue') && s.plans.reduce((t, p) => t + (p.dit ? p.dit.length / 48 + 2.4 + p.dit.length * 0.062 : p.pause || 2), 0) > 90).map(([ou]) => ou));
  sansDefaut('son lieu existe sur la carte de la mission', toutesLesScenes.filter(([, s, id]) => !['moi', 'face'].includes(s.ou) && !(MISSIONS[id].lieux || {})[s.ou] && !partie(id).scenario.lieux[s.ou]).map(([ou, s]) => `${ou} ${s.ou}`));
  check('l’heure d’une scène fait sa lumière : nuit, soir, aube ou plein jour, et la feuille de style les connaît',
    toutesLesScenes.every(([, , id, moment]) => ['nuit', 'soir', 'aube', 'jour'].includes(heureDe(id, moment))) && ['nuit', 'soir', 'aube'].every((h) => lire('css/scenes.css').includes(`#scene-lumiere.${h}`)));

  // La règle d'or : avec ou sans scènes, la même partie.
  const empreinte = (w) => JSON.stringify({ ...serializeWorld(w), savedAt: 0 });
  const touche = [], muettes = [], perdus = [];
  for (const [ou, script, id, moment] of toutesLesScenes) {
    const w = partie(id); avancer(w, 1);
    const avant = empreinte(w), { ou: place, foyer } = lieuDeLaScene(w, script);
    let fini = 0, dites = 0, rang = -1;
    const scene = new Scene(w, script, { ou: place, foyer: foyer && { ...foyer }, fini: () => fini++ });
    for (let i = 0; i < 4000 && !fini; i++) {
      scene.avancer(0.1);
      scene.montrer(() => { if (w.units.some((u) => u.acteur && !u.def)) perdus.push(ou); });
      if (scene.replique && scene.rang !== rang) { rang = scene.rang; dites++; }
      for (const a of scene.acteurs.values()) if (a.la && !(a.u.x > 0 && a.u.y > 0 && a.u.x < w.map.pixelWidth && a.u.y < w.map.pixelHeight)) perdus.push(ou);
    }
    scene.ranger();
    if (empreinte(w) !== avant) touche.push(ou);
    if (!fini || dites !== script.plans.filter((p) => p.dit).length) muettes.push(`${ou} ${fini} ${dites}`);
  }
  check(`les ${toutesLesScenes.length} scènes se jouent jusqu’au bout, et toutes les répliques sont dites`, muettes.length === 0 && toutesLesScenes.length >= 70, muettes.slice(0, 3).join(' | '));
  sansDefaut('aucune ne change la partie : ni une troupe, ni l’horloge, ni le hasard, ni le brouillard', touche);
  sansDefaut('aucun acteur ne sort de la carte', [...new Set(perdus)]);
  const w = partie('atlPhare'), script = sceneDe('atlPhare', 'debut');
  let fini = 0;
  const scene = new Scene(w, script, { ou: lieuDeLaScene(w, script).ou, fini: () => fini++ });
  scene.avancer(0.01);
  while (!scene.replique) scene.avancer(0.1);
  const r1 = scene.rang; scene.toucher();
  check('le doigt finit d’écrire la réplique, puis passe à la suivante', scene.rang === r1 && scene.replique.lettres >= scene.replique.texte.length && (scene.toucher(), scene.rang === r1 + 1));
  scene.passer(); scene.passer();
  check('« Passer » arrête la scène, une fois', fini === 1 && scene.finie);
  const main = lire('js/main.js'), recit = lire('js/recit.js');
  check('pendant une scène, le monde est arrêté ; à la fin, la vue revient où elle était', /recit/.test(main) && /camera\.centerOn\(v\.x, v\.y\)/.test(recit));
}

// --- Les phrases ------------------------------------------------------------------------------------
console.log('\n--- Les phrases ---');
{
  const repliques = [], missions = [];
  textesDesScenes((o, c) => repliques.push(o[c])); textesDesMissions((o, c) => missions.push(o[c]));
  sansDefaut('une réplique tient dans sa bulle : 190 signes au plus', repliques.filter((t) => typeof t !== 'string' || !t || t.length > 190));
  sansDefaut('ponctuation du jeu : apostrophe courbe, points de suspension d’un signe, pas de pictogramme', [...repliques, ...missions].filter((t) => /'|\.\.\.|\p{Extended_Pictographic}/u.test(t)));
  for (const langue of ['en', 'es']) {
    const { default: dico } = await import(`../js/langues/${langue}.js`);
    sansDefaut(`tout est dit aussi en « ${langue} », et tient dans la bulle`, [...repliques, ...missions].filter((t) => !dico[t] || dico[t].length > 215));
  }
}

// --- Le profil ----------------------------------------------------------------------------------------
console.log('\n--- Le profil ---');
const JOUR = '2026-10-13';
const gagner = (p, id, etoiles = [true, false, false]) => appliquerScenario(p, { scenario: id, jour: JOUR, jourDIci: JOUR, etoiles, record: 300, sens: 'bas' });
{
  const neuf = { ...profilNeuf(), premierJour: '2026-01-01' }, etats = etatDeLaCampagne(neuf).filter((c) => CAMPAGNES[c.id]);
  check('les huit histoires sont ouvertes dès le départ : on commence par qui l’on veut', etats.length === 8 && etats.every((c) => c.ouvert && egal(c.missions.map((m) => m.ouverte), [true, false, false])));
  check('… et dans chacune, les missions se suivent', !scenarioOuvert(neuf, 'morPont') && scenarioOuvert(gagner(neuf, 'morReveil').profil, 'morPont') && !scenarioOuvert(gagner(neuf, 'morReveil').profil, 'borGeant'));
  let p = neuf, titres = 0;
  const chemin = R.campagne.chapitres.filter((c) => c.libre).flatMap((c) => c.missions);
  chemin.forEach((id, i) => { const r = gagner(p, id); p = r.profil; titres += r.evenements.filter((e) => e.type === 'piece').length; if (i === 22 && histoiresFinies(p)) titres = -99; });
  check('les vingt-quatre gagnées : huit titres, et les huit histoires sont finies (pas avant) — le prologue n’y compte pas', titres === 8 && histoiresFinies(p) && !histoiresFinies(neuf));
  check('… aucune Couronne, aucun Éclat : des points de saison et de l’apparence', p.couronnes === neuf.couronnes && p.eclats === neuf.eclats);
}

// --- Les écrans -----------------------------------------------------------------------------------------
console.log('\n--- Les écrans ---');
{
  const memoire = new Map();
  Object.defineProperty(globalThis, 'localStorage', { value: { getItem: (k) => (memoire.has(k) ? memoire.get(k) : null), setItem: (k, v) => { memoire.set(k, String(v)); }, removeItem: (k) => { memoire.delete(k); } }, configurable: true, writable: true });
  const noeud = { innerHTML: '', classList: { add() {}, remove() {} }, querySelector: () => null };
  Object.defineProperty(globalThis, 'document', { value: { getElementById: (id) => (id === 'progression' ? noeud : null), addEventListener() {} }, configurable: true, writable: true });
  const texte = (html) => html.replace(/<[^>]*>/g, ' ').replace(/\s+/g, ' ');
  const propre = (html) => !/\p{Extended_Pictographic}/u.test(html) && !/undefined|NaN|\[object|\{\d\}/.test(html);
  installerProgression({});
  reglerPeuple('atlante');
  const neuf = { ...profilNeuf(), premierJour: '2026-01-01' };
  const poser = (p) => memoire.set(PROGRESSION_KEY, JSON.stringify(p));
  poser(neuf);
  ouvrirProgression('defis');
  let page = noeud.innerHTML;
  const affiches = [...page.matchAll(/<img src="(assets\/affiches\/[a-z]+\.webp)"/g)].map((m) => m[1]);
  check('« La Nuit des huit feux » : huit affiches, une par peuple, avant tout le reste', affiches.length === 8 && new Set(affiches).size === 8 && affiches.every((f) => fs.existsSync(path.join(RACINE, f)))
    && (page.match(/data-ecran="histoire"/g) || []).length === 8 && page.indexOf('La Nuit des huit feux') < page.indexOf('Prologue · La rive d’en face') && page.indexOf('Prologue') < page.indexOf('Défi du jour') && propre(page));
  ouvrirProgression('histoire', 'orque');
  page = noeud.innerHTML;
  check('l’histoire d’un peuple : son affiche, ce qui s’y passe, ses trois missions, son titre', /<h2>Pas nous !<\/h2>/.test(page) && page.includes('assets/affiches/orque.webp') && /Pour une fois, les Gorvaks n’ont rien fait/.test(page)
    && (page.match(/data-ecran="mission"/g) || []).length === 1 && (page.match(/class="mission fermee"/g) || []).length === 2 && /Chapitre fini : le titre « Innocent »/.test(texte(page)) && propre(page));
  ouvrirProgression('histoire', 'rien');
  check('une histoire qui n’existe pas ramène à la campagne', /<h2>Campagne et défis<\/h2>/.test(noeud.innerHTML));
  ouvrirProgression('mission', 'gorCasserole');
  page = noeud.innerHTML;
  check('une mission : son héros et son visage, ce qui s’y passe, les trois étoiles — et « Jouer »', /<h2>Une casserole sur la tête<\/h2>/.test(page) && /class="recit-portrait" src="assets\/portrait-orc-caillasseur\.webp"/.test(page) && /<b>Fifrelin<\/b>/.test(page)
    && /Réussir la mission \+20/.test(texte(page)) && /data-act="jouerScenario" data-arg="gorCasserole"/.test(page) && /data-ecran="histoire" data-arg="orque"/.test(page) && propre(page), (page.match(/class="recit-portrait"[^>]*/) || [''])[0]);
  ouvrirProgression('mission', 'gorTroll');
  check('une mission fermée ne s’ouvre pas', /<h2>Campagne et défis<\/h2>/.test(noeud.innerHTML));
  const tuile = (p, peuple) => { reglerPeuple(peuple); const t = (/<b>Campagne et défis<\/b><small>(.*?)<\/small>/.exec(htmlBandeau(p)) || [])[1]; reglerPeuple('atlante'); return t; };
  const habitue = { ...neuf, parties: 4, victoires: 4 };
  check('l’accueil annonce le prologue à qui débute, puis l’histoire du peuple choisi', egal([tuile(neuf, 'orque'), tuile(habitue, 'orque'), tuile(habitue, 'samourai'), tuile({ ...gagner(neuf, 'gorCasserole').profil, parties: 4, victoires: 4 }, 'orque')],
    ['Mission 1 : Pied à terre', 'Pas nous ! · Une casserole sur la tête', `Le premier coup · ${MISSIONS.kazVoiles.nom}`, `Pas nous ! · ${MISSIONS.gorPillage.nom}`]), tuile(habitue, 'orque'));
  const bilan = { victoire: true };
  const un = gagner(neuf, 'gorCasserole');
  check('gagnée : la suivante attend sous le doigt', /data-ecran="mission" data-arg="gorPillage"/.test(htmlFinDeScenario(MISSIONS.gorCasserole, bilan, un.evenements, un.profil, 'orque')));
  const deux = gagner(gagner(un.profil, 'gorPillage').profil, 'gorTroll');
  const fin = htmlFinDeScenario(MISSIONS.gorTroll, bilan, deux.evenements, deux.profil, 'orque');
  check('l’histoire finie : le titre gagné, et l’on passe à celle d’un autre peuple', /Tu gagnes le titre « Innocent »/.test(texte(fin)) && /data-ecran="defis">L’histoire d’un autre peuple</.test(fin) && propre(fin));
}

// --- Le branchement ---------------------------------------------------------------------------------------
console.log('\n--- Le branchement ---');
{
  const sw = lire('sw.js'), html = lire('index.html'), main = lire('js/main.js');
  check('le jeu hors ligne garde les histoires, leurs scènes, leur feuille de style et leurs traductions',
    ['js/histoire.js', 'js/histoire-scenes.js', 'js/scenes.js', 'js/scenes-ecran.js', 'js/recit.js', 'css/scenes.css', 'js/langues/en/histoire.js', 'js/langues/es/histoire.js'].every((f) => sw.includes(`'./${f}'`)) && html.includes('css/scenes.css'));
  check('la fin d’une mission se compte avant sa dernière scène : la couper ne fait rien perdre', main.indexOf('const bloc = this.compterScenario(event.result)') > 0 && main.indexOf('const bloc = this.compterScenario(event.result)') < main.indexOf("this.recit.jouer('fin', finir)"));
  check('les huit histoires finies, l’épilogue se joue : tout le monde autour du même feu', main.includes("this.recit.jouer('epilogue', dernier, 'astEtoile')") && Object.keys(sceneDe('astEtoile', 'epilogue').acteurs).length >= 8);
  check('le script des essais lance celui-ci, et le joueur automatique a sa commande', /node test\/histoire\.test\.js/.test(lire('package.json')) && /"histoire": "node outils\/histoire\.mjs"/.test(lire('package.json')));
}

console.log(failures ? `\n${failures} essai(s) en échec` : '\nTout est bon.');
process.exit(failures ? 1 : 0);
