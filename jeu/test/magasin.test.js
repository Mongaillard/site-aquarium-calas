// Ce que les magasins d'applications demandent, et que le jeu doit tenir :
// l'écran « Confidentialité » et l'effacement des données, l'édition
// « magasin » (sans bouton d'essai, sans article « bientôt », sans réglage de
// mise au point, sans prix en euros tant que rien ne s'achète), le nom et
// l'éditeur à renseigner, et la préparation du dossier de l'application.
// Lancement : node test/magasin.test.js

import { CIVILISATIONS } from '../js/config.js';
import fs from 'node:fs';
import os from 'node:os';
import zlib from 'node:zlib';
import { demeler } from '../js/modele360.js';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { EDITION, EN_MAGASIN, NOM_DU_JEU, NOMS_DU_JEU, EDITEUR, nomComplet, nomDuJeuEn, manquesAvantMagasin } from '../js/edition.js';
import { PROGRESSION as R } from '../js/progression-config.js';
import { profilNeuf, migrerProfil, appliquerResultat } from '../js/progression.js';
import { plusAvance } from '../js/rangement-durable.js';
import { PROGRESSION_KEY, SAVE_KEY, PALMARES_KEY, effacerLesDonnees, lireProgression, phraseIncident } from '../js/save.js';
import { ouvrirProgression, installerProgression } from '../js/progression-ecrans.js';
import { preparer, pageDeConfidentialite, configDeLApplication, PAQUETS } from '../outils/magasin.mjs';

const RACINE = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
let failures = 0;
function check(label, condition, detail = '') {
  if (!condition) failures++;
  console.log(`[${condition ? '  ok  ' : ' FAIL '}] ${label}${detail ? ' — ' + detail : ''}`);
}
const egal = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const lire = (f) => fs.readFileSync(path.join(RACINE, f), 'utf8');
const texte = (html) => html.replace(/<[^>]*>/g, ' ').replace(/[  ]/g, ' ').replace(/\s+/g, ' ');

// --- L'édition, le nom, l'éditeur ---------------------------------------------------------
console.log('--- L’édition, le nom, l’éditeur ---');
{
  check('sans enveloppe native ni marque, le jeu est en édition « web »', EDITION === 'web' && EN_MAGASIN === false && R.boutique.essai && R.boutique.essai.couronnes === 500);
  check('le nom du jeu est le même partout : js/edition.js, le titre de la page, le manifeste',
    lire('index.html').includes(`<title>${nomComplet()}</title>`) && JSON.parse(lire('manifest.webmanifest')).name === nomComplet()
    && lire('index.html').includes(NOM_DU_JEU.suite ? `<h1>${NOM_DU_JEU.titre} <em>${NOM_DU_JEU.suite}</em></h1>` : `<h1>${NOM_DU_JEU.titre}</h1>`));
  check('le jeu s’appelle « Au doigt et à l’œil » en français et « Rule of Thumb » ailleurs ; aucun des deux ne reprend la marque d’un autre',
    nomComplet() === 'Au doigt et à l’œil' && nomDuJeuEn('fr') === 'Au doigt et à l’œil' && ['en', 'es', 'de', 'xx'].every((l) => nomDuJeuEn(l) === 'Rule of Thumb')
    && [nomDuJeuEn('fr'), nomDuJeuEn('en')].every((titre) => manquesAvantMagasin({ titre, suite: '' }, { nom: 'Moi', courriel: 'moi@exemple.fr', mentions: '' }, 'fr.exemple.jeu').length === 0 && titre.length <= 30));
  check('un nom qui reprend « Age of Empires » est signalé, avec ou sans accent',
    ['Âge des Empires', 'Age des Empires', 'Age of Empires', 'L’Âge des empires'].every((titre) => manquesAvantMagasin({ titre, suite: 'Mobile' }, { nom: 'Moi', courriel: 'moi@exemple.fr', mentions: '' }, 'fr.exemple.jeu').length === 1)
    && manquesAvantMagasin({ titre: 'Sable et Marée', suite: '' }, { nom: 'Moi', courriel: 'moi@exemple.fr', mentions: '' }, 'fr.exemple.jeu').length === 0
    && manquesAvantMagasin({ titre: 'Petits Empires', suite: '' }, { nom: 'Moi', courriel: 'moi@exemple.fr', mentions: '' }, 'fr.exemple.jeu').length === 0);
  check('un éditeur sans nom ou sans adresse lisible est signalé',
    manquesAvantMagasin({ titre: 'Sable et Marée', suite: '' }, { nom: ' ', courriel: '', mentions: '' }, 'fr.exemple.jeu').length === 2
    && manquesAvantMagasin({ titre: 'Sable et Marée', suite: '' }, { nom: 'Moi', courriel: 'pas une adresse', mentions: '' }, 'fr.exemple.jeu').length === 1);
  {
    const bon = [{ titre: 'Sable et Marée', suite: '' }, { nom: 'Moi', courriel: 'moi@exemple.fr', mentions: '' }];
    check('un identifiant d’application vide ou mal formé est signalé ; « fr.exemple.nomdujeu » passe',
      ['', 'jeu', 'fr.jeu', 'Fr.Exemple.Jeu', 'fr.exemple.1jeu', 'fr.exemple.mon-jeu', 'fr..jeu'].every((id) => manquesAvantMagasin(...bon, id).length === 1)
      && ['fr.exemple.jeu', 'fr.mongaillard.empires2', 'com.exemple.studio.jeu'].every((id) => manquesAvantMagasin(...bon, id).length === 0));
    const essai = configDeLApplication('Âge des Empires Mobile', '', ['x']), vrai = configDeLApplication('Sable et Marée', 'fr.exemple.sableetmaree', []);
    check('les réglages de l’enveloppe : un essai tant qu’il manque quelque chose, le vrai nom et le vrai identifiant ensuite',
      essai.appId === 'fr.mongaillard.essai' && essai.appName === 'Essai du jeu' && vrai.appId === 'fr.exemple.sableetmaree' && vrai.appName === 'Sable et Marée' && vrai.webDir === 'www');
    check('… l’extension d’achats y est réglée pour ne rien clore d’elle-même, et ses versions sont fixées',
      vrai.plugins.NativePurchases.autoFinishTransactions === false && essai.plugins.NativePurchases.autoFinishTransactions === false
      && Object.values(PAQUETS).every((v) => /^\d+\.\d+\.\d+$/.test(v)) && ['@capacitor/core', '@capacitor/ios', '@capacitor/android', '@capacitor/preferences', '@capgo/native-purchases'].every((p) => PAQUETS[p]));
  }
  // (Ce contrôle dit l'état du dépôt : il changera de sens le jour où le nom et l'éditeur seront renseignés.)
  const manques = manquesAvantMagasin();
  check(`état du jeu aujourd’hui : ${manques.length ? `${manques.length} point(s) à régler avant de soumettre` : 'prêt à être soumis'}`, Array.isArray(manques), manques.join(' '));
  check('… et tant qu’il en reste, la préparation de l’application refuse de continuer',
    manques.length === 0 || (() => { try { preparer({ sortie: path.join(os.tmpdir(), 'aem-magasin-refus'), force: false }); return false; } catch (e) { return egal(e.manques, manques) && !fs.existsSync(path.join(os.tmpdir(), 'aem-magasin-refus', 'index.html')); } })());
}

// --- L'écran « Confidentialité » -------------------------------------------------------------
console.log('\n--- L’écran « Confidentialité » ---');
{
  const memoire = new Map();
  const store = {
    getItem: (k) => (memoire.has(k) ? memoire.get(k) : null), setItem: (k, v) => { memoire.set(k, String(v)); }, removeItem: (k) => { memoire.delete(k); },
    get length() { return memoire.size; }, key: (i) => [...memoire.keys()][i] ?? null,
  };
  Object.defineProperty(globalThis, 'localStorage', { value: store, configurable: true, writable: true });
  const noeud = { innerHTML: '', classList: { add() {}, remove() {} }, querySelector: () => null };
  let clic = null;
  Object.defineProperty(globalThis, 'document', { value: { getElementById: (id) => (id === 'progression' ? noeud : null), addEventListener: (t, f) => { if (t === 'click') clic = f; } }, configurable: true, writable: true });
  const toucher = (dataset) => clic({ target: { closest: () => ({ dataset }) } });
  let change = 0;
  installerProgression({ quandLeProfilChange: () => { change++; } });

  ouvrirProgression('confidentialite');
  const t = texte(noeud.innerHTML);
  check('il dit ce que le jeu garde (sur l’appareil) et ce qu’il ne fait pas : ni compte, ni publicité, ni traceur',
    /<h2>Confidentialité<\/h2>/.test(noeud.innerHTML) && /gardés sur cet appareil/.test(t) && /Aucun compte à créer/.test(t) && /Aucune publicité, aucun traceur, aucune mesure d’audience/.test(t));
  check('… il nomme les licences : pictogrammes et leurs auteurs, caractères, three.js, sons', /CC BY 3\.0/.test(t) && /Lorc/.test(t) && /SIL OFL/.test(t) && /three\.js, licence MIT/.test(t) && /CC0/.test(t));
  check('… sans emoji, et sans éditeur fantôme tant qu’il n’est pas renseigné', !/\p{Extended_Pictographic}/u.test(noeud.innerHTML) && (EDITEUR.nom ? /<h3>Éditeur<\/h3>/.test(noeud.innerHTML) : !/<h3>Éditeur<\/h3>/.test(noeud.innerHTML)));
  check('il s’ouvre depuis l’accueil et depuis le menu de pause',
    /id="btn-confidentialite"[^>]*data-ecran="confidentialite"/.test(lire('index.html')) && /data-ecran="confidentialite">\$\{txt\('Confidentialité'\)\}<\/button>/.test(lire('js/ui.js')));

  // Effacer : deux touchers, tout part.
  const joue = appliquerResultat({ ...profilNeuf(), couronnes: 300, eclats: 80 }, { issue: 'victoire', duree: 600, contreOrdinateur: 'echelle', jour: '2026-10-09', instant: 1e9, id: 'x' }).profil;
  memoire.set(PROGRESSION_KEY, JSON.stringify(joue));
  memoire.set(SAVE_KEY, '{"partie":1}'); memoire.set(PALMARES_KEY, '{"v":1}'); memoire.set('aem.reglages', '{}'); memoire.set('aem.nouveau', '1'); memoire.set('autre.application', 'à garder');
  toucher({ act: 'effacerDonnees' });
  check('« Effacer toutes mes données » : le premier toucher demande confirmation, rien ne bouge',
    /data-act="effacerDonnees" data-i="1">Toucher encore/.test(noeud.innerHTML) && lireProgression().elo === joue.elo && memoire.has(SAVE_KEY));
  toucher({ act: 'effacerDonnees', i: '1' });
  const apres = lireProgression();
  check('… le second efface tout : classement, coffres, monnaies, partie en cours, palmarès, réglages',
    apres.elo === 0 && apres.parties === 0 && apres.coffres.length === 0 && apres.couronnes === 0 && apres.eclats === 0 && egal(apres.pieces, profilNeuf().pieces)
    && !memoire.has(SAVE_KEY) && !memoire.has(PALMARES_KEY) && !memoire.has('aem.reglages') && !memoire.has('aem.nouveau') && /Tes données sont effacées/.test(texte(noeud.innerHTML)) && change > 0);
  check('… sans toucher à ce qui n’est pas au jeu', memoire.get('autre.application') === 'à garder');
  check('… et le second rangement, là où il existe, oubliera l’ancien profil : le profil effacé est le plus avancé des deux',
    apres.operations === joue.operations + 1 && plusAvance(joue, apres).elo === 0 && plusAvance(apres, joue).elo === 0);
  check('effacer un profil neuf ne casse rien, et un appareil sans stockage le dit', effacerLesDonnees() === true && (() => {
    Object.defineProperty(globalThis, 'localStorage', { value: undefined, configurable: true, writable: true });
    const r = effacerLesDonnees();
    Object.defineProperty(globalThis, 'localStorage', { value: store, configurable: true, writable: true });
    return r === false;
  })());

  // La boutique en édition web : les prix en euros à côté des Couronnes.
  memoire.set(PROGRESSION_KEY, JSON.stringify(profilNeuf()));
  ouvrirProgression('boutique');
  const b = texte(noeud.innerHTML);
  check('édition web : chaque prix en Couronnes a son équivalent en euros — troupes, lot de troupes, Passe, collection',
    /Sinon offerte en ligue de Pierre · environ 0,99 €/.test(b) && /au lieu de 1 700 · environ 11,88 €/.test(b) && /500 Couronnes, environ 4,95 €/.test(b) && /environ 2,97 €/.test(b), b.match(/au lieu de [^.]{0,40}/)?.[0]);
  check('édition web : le porte-monnaie d’essai et les lots « à venir » se montrent', /Porte-monnaie d’essai/.test(b) && /arrivera avec l’application/.test(b));
}

// --- L'édition « magasin », dans un processus à part ------------------------------------------------
console.log('\n--- L’édition « magasin » ---');
{
  // (L'édition se lit au chargement des modules : il faut un Node neuf, marqué avant tout import.)
  const script = `
    globalThis.__EDITION = 'magasin';
    const memoire = new Map();
    globalThis.localStorage = { getItem: (k) => (memoire.has(k) ? memoire.get(k) : null), setItem: (k, v) => { memoire.set(k, String(v)); }, removeItem: (k) => { memoire.delete(k); } };
    const noeud = { innerHTML: '', classList: { add() {}, remove() {} }, querySelector: () => null };
    globalThis.document = { getElementById: (id) => (id === 'progression' ? noeud : null), addEventListener() {} };
    const E = await import('./js/edition.js');
    const { PROGRESSION: R } = await import('./js/progression-config.js');
    const P = await import('./js/progression.js');
    const S = await import('./js/save.js');
    const X = await import('./js/progression-ecrans.js');
    X.installerProgression({});
    const maintenant = Date.now() / 1000;
    memoire.set(S.PROGRESSION_KEY, JSON.stringify({ ...P.profilNeuf(), couronnes: 120, boutique: { offreLigue: { troupe: 'triton', jusqua: maintenant + 3600 }, bienvenueJusqua: maintenant + 7200, bienvenuePrise: false } }));
    X.ouvrirProgression('boutique'); const boutique = noeud.innerHTML;
    X.ouvrirProgression('saison'); const saison = noeud.innerHTML;
    X.ouvrirProgression('collection', 'cour'); const cour = noeud.innerHTML;
    X.ouvrirProgression('confidentialite'); const conf = noeud.innerHTML;
    console.log(JSON.stringify({ edition: E.EDITION, essai: R.boutique.essai, refus: P.prendreCouronnesDEssai(P.profilNeuf()).erreur, boutique, saison, cour, conf,
      incident: S.phraseIncident({ genre: 'rechargee', min: 3, mo: 120, unites: 40 }, E.EN_MAGASIN) }));`;
  const m = JSON.parse(execFileSync(process.execPath, ['--input-type=module', '-e', script], { cwd: RACINE, encoding: 'utf8', maxBuffer: 1 << 24 }));
  const b = texte(m.boutique);
  check('marquée « magasin », l’application n’a plus de porte-monnaie d’essai — ni bouton, ni règle', m.edition === 'magasin' && m.essai === null && m.refus === 'ferme' && !/essai/i.test(b));
  check('… plus aucun article annoncé « bientôt » : ni lot de Couronnes, ni offre en argent réel', !/Bientôt|arrivera|€/.test(b) && !/Offre de bienvenue/.test(b) && !/disabled/.test(m.boutique));
  check('… l’offre de ligue, qui se paie en Couronnes, reste', /Offre de ligue : \S.* à moitié prix/.test(b) && /data-act="acheter" data-arg="triton"/.test(m.boutique));
  check('… les Couronnes y sont dites pour ce qu’elles sont : gagnées en jouant', /Les Couronnes se gagnent aux ligues et sur la route de la saison/.test(b) && /Elles se gagnent en jouant : 50 à chaque nouvelle ligue/.test(b));
  check('… aucun prix en euros nulle part quand le magasin n’a dit aucun prix : boutique, Passe, collection',
    !/€/.test(b) && !/€/.test(texte(m.saison)) && !/€/.test(texte(m.cour)) && /500 Couronnes\. Acheté en cours de saison/.test(texte(m.saison)) && /pour 300 Couronnes\./.test(texte(m.cour)));
  check('… la confidentialité y dit qu’aucune donnée ne quitte l’appareil, sans parler de page web ni de compte',
    /Aucune donnée ne quitte ton appareil/.test(texte(m.conf)) && !/page web|ton compte/.test(texte(m.conf)));
  check('… après un incident, l’accueil parle au joueur, pas au développeur', m.incident === 'Le jeu s’est relancé en pleine partie : elle t’attend.' && /Mo d’images/.test(phraseIncident({ genre: 'rechargee', min: 3, mo: 120, unites: 40 })));
  const pause = lire('js/ui.js');
  check('… le menu de pause n’y montre pas les mesures de mise au point ; le choix d’un style de personnages a disparu partout',
    !/Style des personnages/.test(pause) && /\$\{EN_MAGASIN \? '' : `<p class="hint" data-role="mesures">/.test(pause));
  check('… ni « onglet » (l’application n’en a pas), ni chemin de fichier ou code d’erreur quand les modèles 3D manquent',
    /EN_MAGASIN \? txt\('La partie est sauvegardée : vous pouvez quitter le jeu et la reprendre plus tard\.'\)/.test(pause)
    && /EN_MAGASIN\s+\? `<li>\$\{txt`<b>La partie se sauvegarde toute seule<\/b> toutes les 30 s et dès que vous quittez le jeu/.test(pause)
    && !/allégés/.test(pause)   // (la préparation sur l'appareil a disparu, et sa phrase avec elle)
    && /absent: EN_MAGASIN\s+\? txt\('Des personnages n’ont pas pu se charger sur cet appareil : ils restent en image fixe\.'\)/.test(pause)
    && /Des personnages n’ont pas pu se charger/.test(lire('js/main.js')));
}

// --- Le dossier de l'application -----------------------------------------------------------------------
console.log('\n--- Le dossier de l’application ---');
{
  const sortie = fs.mkdtempSync(path.join(os.tmpdir(), 'aem-magasin-'));
  const r = preparer({ sortie, force: true });
  const page = fs.readFileSync(path.join(sortie, 'index.html'), 'utf8');
  check('la page est marquée « magasin » avant le chargement du jeu, et n’a plus de manifeste web (donc pas de service worker)',
    page.indexOf('window.__EDITION = \'magasin\'') > 0 && page.indexOf('window.__EDITION') < page.indexOf('js/main.js') && !/rel="manifest"/.test(page) && !fs.existsSync(path.join(sortie, 'sw.js')));
  check('rien de ce qui ne sert qu’au développement n’y est : ni essais, ni notes, ni outils',
    !fs.existsSync(path.join(sortie, 'test')) && !fs.existsSync(path.join(sortie, 'README.md')) && !fs.existsSync(path.join(sortie, 'outils')) && !fs.existsSync(path.join(sortie, 'assets', 'SOURCES.md')));
  const feuilles = fs.readdirSync(path.join(sortie, 'css')).map((f) => fs.readFileSync(path.join(sortie, 'css', f), 'utf8')).join('\n');
  check('aucune feuille de style n’appelle une adresse extérieure : les caractères viennent de l’application',
    !/https?:\/\//.test(feuilles.replace(/\/\*[\s\S]*?\*\//g, '')) && /assets\/polices\/cinzel-700\.woff2/.test(feuilles));
  // Tout ce que la page et le jeu nomment est dans le dossier.
  const cites = [...page.matchAll(/(?:src|href)="((?:css|js|assets|icons)\/[^"]+)"/g)].map((x) => x[1]);
  const modules = fs.readdirSync(path.join(RACINE, 'js')).filter((f) => f.endsWith('.js'));
  check(`les fichiers que la page cite (${cites.length}) et les ${modules.length} modules du jeu y sont, avec les planches, les modèles et les sons`,
    cites.every((f) => fs.existsSync(path.join(sortie, f))) && modules.every((f) => fs.existsSync(path.join(sortie, 'js', f)))
    && ['assets/collections/bassecour.webp', 'assets/teintures/jade-atlante.webp', 'assets/troupes/milicien.json', 'assets/polices/alegreya-sans-500.woff2', 'assets/interface/cuir.webp', 'assets/musique/menu.mp4', 'icons/icone-512.png'].every((f) => fs.existsSync(path.join(sortie, f))));
  check('le compte est rendu : des fichiers, un poids', r.fichiers > 200 && r.octets > 50 * 1048576 && r.octets < 560 * 1048576, `${r.fichiers} fichiers, ${Math.round(r.octets / 1048576)} Mo`);
  {
    const P = [['samourai', 'samourais', 'sam-'], ['ocelan', 'ocelans', 'jun-']], dedans = fs.readdirSync(path.join(sortie, 'assets/vue360')).concat(fs.readdirSync(path.join(sortie, 'assets/troupes'))), registre = Object.keys(JSON.parse(fs.readFileSync(path.join(sortie, 'assets/vue360/modeles.json'), 'utf8')));
    const des = (L, dossier, noms) => L.filter((f) => f.startsWith(`${dossier}-`) || f.startsWith(noms)).length;
    check('un peuple en préparation n’y est pas, ni ses images ni ses modèles ; un peuple ouvert y est tout entier',
      P.every(([civ, dossier, noms]) => { const ferme = !!CIVILISATIONS[civ].enPreparation; return (des(dedans, dossier, noms) === 0) === ferme && (des(registre, dossier, noms) === 0) === ferme; }) && dedans.includes('nor-guerrier.bin') && registre.every((n) => dedans.includes(`${n}.bin`)));
  }
  {
    const D = path.join(sortie, 'assets/vue360'), registre = JSON.parse(fs.readFileSync(path.join(D, 'modeles.json'), 'utf8')), faux = [], ou = (n) => fs.statSync(path.join(RACINE, 'assets/vue360', `${n}.bin`)).size;
    let avant = 0, apres = 0;
    for (const [nom, r] of Object.entries(registre)) {
      const f = path.join(D, `${nom}.bin`);
      if (!fs.existsSync(f)) continue;
      try { if (!r.tendu || demeler(zlib.inflateSync(fs.readFileSync(f)), r).facettes.length !== r.i) faux.push(nom); } catch (e) { faux.push(`${nom} : ${e.message}`); }
      avant += ou(nom); apres += fs.statSync(f).size;
    }
    check('les modèles de la vue à 360° y sont récrits plus court, et le jeu les relit tous', !faux.length && apres < 0.8 * avant, faux.slice(0, 5).join(' ; ') || `${Math.round(avant / 1048576)} → ${Math.round(apres / 1048576)} Mo`);
  }
  const politique = fs.readFileSync(path.join(sortie, 'confidentialite.html'), 'utf8');
  check('la politique de confidentialité est écrite, en français et en anglais, au nom du jeu',
    politique.includes(`<title>${nomComplet()} — Politique de confidentialité</title>`) && /ne collecte aucune donnée personnelle/.test(politique) && /does not collect any personal data/.test(politique)
    && /Effacer toutes mes données/.test(politique));
  const exemple = pageDeConfidentialite('Sable et Marée', { nom: 'Jeux <Dupont>', courriel: 'contact@exemple.fr', mentions: 'SAS au capital de 1 000 €' }, '2026-10-09');
  check('… elle nomme l’éditeur et son adresse quand ils sont renseignés, sans laisser passer de balise',
    /Éditeur : Jeux &lt;Dupont&gt;\. Pour toute question : contact@exemple\.fr\./.test(exemple) && /SAS au capital/.test(exemple) && /Dernière mise à jour : 2026-10-09/.test(exemple) && !/à renseigner/.test(exemple));
  check('… et dit clairement ce qui manque quand ils ne le sont pas', EDITEUR.nom ? true : /\[éditeur à renseigner\]/.test(politique));
  check('… sans nommer d’autre plateforme (la même page est embarquée dans l’app iOS et dans celle d’Android)', !/Google|Apple|Android|iPhone/.test(politique), (politique.match(/[^.]*(Google|Apple|Android|iPhone)[^.]*/) || [''])[0]);
  fs.rmSync(sortie, { recursive: true, force: true });
  check('la commande existe : npm run magasin', JSON.parse(lire('package.json')).scripts.magasin === 'node outils/magasin.mjs' && JSON.parse(lire('package.json')).scripts.test.includes('test/magasin.test.js'));
}

// ---------------------------------------------------------------------------
console.log('\n--- La fiche de l’App Store ---');
{
  const longueurs = { Nom: 30, 'Sous-titre': 30, 'Texte promotionnel': 170, 'Mots-clés': 100, Description: 4000 };
  for (const [langue, nom] of [['fr', NOMS_DU_JEU.fr], ['en', NOMS_DU_JEU.ailleurs], ['es', NOMS_DU_JEU.ailleurs]]) {
    const texte = lire(`magasin/fiche/${langue}.md`), blocs = Object.fromEntries([...texte.matchAll(/## ([^\n]+?) \(\d+\)\n+```\n([\s\S]*?)\n```/g)].map((m) => [m[1], m[2]]));
    const longs = Object.entries(longueurs).filter(([cle, max]) => !blocs[cle] || [...blocs[cle]].length > max).map(([cle]) => cle);
    check(`${langue} : tous les textes, dans les longueurs d’Apple`, longs.length === 0, longs.join(', ') || Object.keys(longueurs).map((c) => [...blocs[c]].length).join(' / '));
    check(`${langue} : le nom est celui du jeu, et rien ne nomme une marque ni une autre plateforme`, blocs.Nom === nom && !/empires|microsoft|android|google|clash/i.test(Object.values(blocs).join(' ')));
    const mots = blocs['Mots-clés'].split(',');
    check(`${langue} : mots-clés sans espace perdu ni doublon`, mots.every((m) => m === m.trim() && m) && new Set(mots).size === mots.length, `${mots.length} mots`);
    const titres = [...texte.split('## Titres des captures')[1].matchAll(/^\d+\. (.+)$/gm)].map((m) => m[1]);
    const manquent = titres.map((_, i) => `magasin/fiche/captures/${langue}-${i + 1}.jpg`).filter((f) => !fs.existsSync(path.join(RACINE, f)));
    check(`${langue} : une capture de 1320 × 2868 par titre`, titres.length === 6 && manquent.length === 0 && titres.every((_, i) => { const o = fs.readFileSync(path.join(RACINE, `magasin/fiche/captures/${langue}-${i + 1}.jpg`)); for (let k = 2; k < o.length;) { const n = o.readUInt16BE(k); if (n === 0xffc0 || n === 0xffc2) return o.readUInt16BE(k + 5) === 2868 && o.readUInt16BE(k + 7) === 1320; k += 2 + o.readUInt16BE(k + 2); } return false; }), manquent.join(', '));
  }
}

console.log(`\n${failures === 0 ? 'Tous les tests passent' : failures + ' test(s) en échec'}`);
process.exit(failures === 0 ? 0 : 1);
