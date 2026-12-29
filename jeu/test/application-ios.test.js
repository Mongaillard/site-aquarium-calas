// ---------------------------------------------------------------------------
// L'application iOS : le projet Xcode versionné (magasin/ios) dit-il la même
// chose que le jeu ? Identifiant, noms, version, paquets, icône, déclaration
// de confidentialité, et la compilation automatique qui s'en sert.
// Sans réseau ni Mac : on lit les fichiers.   node test/application-ios.test.js
// ---------------------------------------------------------------------------

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { IDENTIFIANT, NOMS_DU_JEU } from '../js/edition.js';
import { LANGUES } from '../js/langue.js';
import { configDeLApplication, PAQUETS } from '../outils/magasin.mjs';
import { NOMS_PAR_LANGUE, VERSION, CLES_INFO_PLIST, DECLARATION_DE_CONFIDENTIALITE, reglerPbxproj } from '../outils/ios/projet.mjs';
import { ICONE } from '../outils/ios/images.mjs';

const RACINE = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const MAGASIN = path.join(RACINE, 'magasin');
const APP = path.join(MAGASIN, 'ios', 'App', 'App');
const lire = (...p) => fs.readFileSync(path.join(...p), 'utf8');

let echecs = 0;
const check = (libelle, ok, detail = '') => {
  console.log(`[${ok ? '  ok  ' : ' FAIL '}] ${libelle}${detail ? ` — ${detail}` : ''}`);
  if (!ok) echecs++;
};

/** Largeur, hauteur et type de couleur d'un PNG (2 : RVB sans alpha, 6 : RVBA). */
function enTetePng(fichier) {
  const o = fs.readFileSync(fichier);
  return { png: o.slice(1, 4).toString() === 'PNG', largeur: o.readUInt32BE(16), hauteur: o.readUInt32BE(20), couleur: o[25] };
}
/** La valeur d'une clé d'Info.plist, telle qu'écrite (chaîne, booléen ou tableau de chaînes). */
function cle(plist, nom) {
  const m = plist.match(new RegExp(`<key>${nom}</key>\\s*(<string>([^<]*)</string>|<(true|false)/>|<array>([\\s\\S]*?)</array>)`));
  if (!m) return undefined;
  if (m[2] !== undefined) return m[2];
  if (m[3]) return m[3] === 'true';
  return [...m[4].matchAll(/<string>([^<]*)<\/string>/g)].map((x) => x[1]);
}

console.log('\n--- Le projet Xcode et le jeu ---');
const pbx = lire(MAGASIN, 'ios', 'App', 'App.xcodeproj', 'project.pbxproj');
const ids = [...pbx.matchAll(/PRODUCT_BUNDLE_IDENTIFIER = ([^;]+);/g)].map((m) => m[1]);
check('l’identifiant du projet est celui de js/edition.js, en Debug comme en Release', ids.length === 2 && ids.every((i) => i === IDENTIFIANT), ids.join(', '));
const versions = [...pbx.matchAll(/MARKETING_VERSION = ([^;]+);/g)].map((m) => m[1]);
check('le numéro de version des magasins est celui du jeu (package.json)', versions.length === 2 && versions.every((v) => v === VERSION), `${versions.join(', ')} / ${VERSION}`);
check('le projet est à jour de outils/ios/projet.mjs : le relancer ne changerait rien', reglerPbxproj(pbx) === pbx);
check('la déclaration de confidentialité et les noms par langue sont des ressources de l’application',
  /PrivacyInfo\.xcprivacy in Resources \*\/,/.test(pbx) && /InfoPlist\.strings in Resources \*\/,/.test(pbx)
  && ['fr', 'en', 'es'].every((l) => pbx.includes(`path = ${l}.lproj/InfoPlist.strings;`)));
const regions = (pbx.match(/knownRegions = \(([^)]*)\)/) || [])[1] || '';
check('les langues connues du projet couvrent celles du jeu', ['en', 'fr', 'es', 'Base'].every((l) => new RegExp(`\\b${l},`).test(regions)), regions.replace(/\s+/g, ' ').trim());

console.log('\n--- Info.plist et noms ---');
const info = lire(APP, 'Info.plist');
check('le nom par défaut (repli hors du français et de l’espagnol) est le nom international', cle(info, 'CFBundleDisplayName') === NOMS_DU_JEU.ailleurs && cle(info, 'CFBundleDevelopmentRegion') === 'en');
for (const [langue, nom] of Object.entries(NOMS_PAR_LANGUE)) {
  const chaines = lire(APP, `${langue}.lproj`, 'InfoPlist.strings');
  check(`le nom sous l’icône en ${langue} : « ${nom} »`, chaines.includes(`"CFBundleDisplayName" = "${nom}";`));
}
check('les langues déclarées à iOS sont celles que le jeu parle en entier (js/langue.js)',
  JSON.stringify(cle(info, 'CFBundleLocalizations')) === JSON.stringify(LANGUES.filter((l) => l.prete).map((l) => l.id))
  && JSON.stringify(Object.keys(NOMS_PAR_LANGUE)) === JSON.stringify(LANGUES.filter((l) => l.prete).map((l) => l.id)), JSON.stringify(cle(info, 'CFBundleLocalizations')));
check('écran de lancement et cycle de vie par scènes gardés (exigés avec le SDK iOS 27)',
  cle(info, 'UILaunchStoryboardName') === 'LaunchScreen' && /<key>UIApplicationSceneManifest<\/key>/.test(info) && fs.existsSync(path.join(APP, 'SceneDelegate.swift')));
check('aucun chiffrement propre déclaré : pas de question d’export à chaque envoi', cle(info, 'ITSAppUsesNonExemptEncryption') === false);
check('processeur arm64 seulement (plus d’armv7)', JSON.stringify(cle(info, 'UIRequiredDeviceCapabilities')) === '["arm64"]', JSON.stringify(cle(info, 'UIRequiredDeviceCapabilities')));
check('barre d’état masquée, catégorie « jeux de stratégie »', cle(info, 'UIStatusBarHidden') === true && cle(info, 'LSApplicationCategoryType') === CLES_INFO_PLIST.LSApplicationCategoryType);
check('iPhone seul pour la première version', [...pbx.matchAll(/TARGETED_DEVICE_FAMILY = ([^;]+);/g)].map((m) => m[1]).join() === '1,1');
check('portrait et paysage sur iPhone, les quatre sens sur iPad', JSON.stringify(cle(info, 'UISupportedInterfaceOrientations')) === JSON.stringify(['UIInterfaceOrientationPortrait', 'UIInterfaceOrientationLandscapeLeft', 'UIInterfaceOrientationLandscapeRight'])
  && cle(info, 'UISupportedInterfaceOrientations~ipad').length === 4);
check('la déclaration de confidentialité : aucun suivi, aucune donnée collectée, UserDefaults pour l’app seule (CA92.1)',
  lire(APP, 'PrivacyInfo.xcprivacy') === DECLARATION_DE_CONFIDENTIALITE && /<key>NSPrivacyTracking<\/key>\s*<false\/>/.test(DECLARATION_DE_CONFIDENTIALITE)
  && DECLARATION_DE_CONFIDENTIALITE.includes('NSPrivacyAccessedAPICategoryUserDefaults') && DECLARATION_DE_CONFIDENTIALITE.includes('<string>CA92.1</string>'));

console.log('\n--- Réglages et paquets de Capacitor ---');
const config = JSON.parse(lire(MAGASIN, 'capacitor.config.json'));
check('capacitor.config.json versionné = ce que npm run magasin écrit', JSON.stringify(config) === JSON.stringify({ ...configDeLApplication(), webDir: 'www' }), config.appId);
check('plein écran : SystemBars de Capacitor masque la barre d’état (sinon il la réaffiche malgré Info.plist)', config.plugins && config.plugins.SystemBars && config.plugins.SystemBars.hidden === true);
check('la nuit du jeu sous la vue web (pas d’éclair au lancement), et pas d’aperçu de site sous le doigt', config.backgroundColor === '#17100a' && config.ios && config.ios.allowsLinkPreview === false);
const paquet = JSON.parse(lire(MAGASIN, 'package.json'));
check('magasin/package.json fixe les versions de outils/magasin.mjs', JSON.stringify(paquet.dependencies) === JSON.stringify(PAQUETS));
const verrou = JSON.parse(lire(MAGASIN, 'package-lock.json'));
check('… et le verrou installe exactement celles-là', Object.entries(PAQUETS).every(([nom, v]) => verrou.packages[`node_modules/${nom}`] && verrou.packages[`node_modules/${nom}`].version === v));
const swift = lire(MAGASIN, 'ios', 'App', 'CapApp-SPM', 'Package.swift');
check('le paquet Swift de Capacitor est de la même version que @capacitor/ios', swift.includes(`capacitor-swift-pm.git", exact: "${PAQUETS['@capacitor/ios']}"`));
check('… avec les quatre extensions natives du jeu (préférences, achats, rappels, note)', ['CapacitorPreferences', 'CapgoNativePurchases', 'CapacitorLocalNotifications', 'CapacitorCommunityInAppReview'].every((x) => swift.includes(x)));
const extensions = Object.entries(PAQUETS).map(([nom]) => nom).filter((nom) => swift.includes(`node_modules/${nom}"`));
check('… rangées comme dans magasin/package.json, l’ordre où Capacitor les réécrit (la compilation refuse un projet Xcode différent)',
  extensions.length === 4 && [...swift.matchAll(/node_modules\/([^"]+)"/g)].map((m) => m[1]).join() === extensions.join(), extensions.join(', '));
check('le contenu web et les paquets ne sont pas versionnés, le projet Xcode si',
  /^jeu\/magasin\/www\/$/m.test(lire(RACINE, '..', '.gitignore')) && /^jeu\/magasin\/node_modules\/$/m.test(lire(RACINE, '..', '.gitignore')) && !/^jeu\/magasin\/$/m.test(lire(RACINE, '..', '.gitignore')));

console.log('\n--- Icône et écran de lancement ---');
const icone = enTetePng(path.join(APP, 'Assets.xcassets', 'AppIcon.appiconset', 'AppIcon-512@2x.png'));
check('icône de l’App Store : 1024 × 1024, sans transparence', icone.png && icone.largeur === 1024 && icone.hauteur === 1024 && icone.couleur === 2, JSON.stringify(icone));
const contenus = JSON.parse(lire(APP, 'Assets.xcassets', 'AppIcon.appiconset', 'Contents.json'));
check('… déclarée en taille unique dans le catalogue', contenus.images.length === 1 && contenus.images[0].size === '1024x1024' && contenus.images[0].filename === 'AppIcon-512@2x.png');
check('écrans de lancement : 2732 × 2732, opaques', ['', '-1', '-2'].every((s) => {
  const e = enTetePng(path.join(APP, 'Assets.xcassets', 'Splash.imageset', `splash-2732x2732${s}.png`));
  return e.png && e.largeur === 2732 && e.hauteur === 2732 && e.couleur === 2;
}));
const page1024 = enTetePng(ICONE);
check('la grande icône de la fiche, dont elle vient, est dans la même taille', page1024.png && page1024.largeur === 1024 && page1024.hauteur === 1024 && page1024.couleur === 2);

console.log('\n--- La compilation automatique ---');
const flux = lire(RACINE, '..', '.github', 'workflows', 'application-ios.yml');
check('elle s’appuie sur des fichiers qui existent', ['outils/magasin.mjs', 'outils/ios/projet.mjs', 'outils/ios/essai-ci.js'].every((f) => fs.existsSync(path.join(RACINE, f))));
check('l’essai de fumée sait où se glisser dans la page', lire(RACINE, 'index.html').includes('<script type="module" src="js/main.js"></script>') && flux.includes('<script type="module" src="js/main.js"></script>'));
check('… et seulement dans la copie du simulateur : l’application livrée est compilée avant, sans lui',
  flux.indexOf('Compiler pour iPhone') < flux.indexOf('essai-ci.js App/public') && !/outils/.test(lire(RACINE, 'outils', 'magasin.mjs').match(/for \(const dossier of \[([^\]]*)\]/)[1]));
check('elle échoue si la partie ne se lance pas dans le simulateur', flux.includes('"lancee":true'));
check('… ou si aucun son n’est décodé (les .mp4 servis en statut 0)', flux.includes('"echantillons":[1-9]'));
check('… ou si, passée à l’arrière-plan, la partie ne s’enregistre ni ne se met en pause', flux.includes('ESSAI-CI resume {"etat":"visible","enPause":true,"sauvee":[0-9]*,"ecriteALaPause":true}'));
check('… ou si le sol ou la mini-carte s’effacent, ou si le jeu ne se rouvre pas une fois le processus d’image coupé', /\[\[ "\$IMAGE" == \*'"saine":true'\* \]\] && ! grep -a 'ESSAI-CI reprise ' "\$J" \| grep -v '"saine":true'/.test(flux) && /couper STOP .*\n\s*couper KILL /.test(flux) && flux.includes("pkill \"-$1\" -f 'com\\.apple\\.WebKit\\.GPU'") && flux.includes('[ -z "$NON_REPRISES" ]'));
check('TestFlight se demande d’une étiquette « ios-v… » (posée sur un commit qui contient ce flux) ou à la main',
  /tags: \['ios-v\*'\]/.test(flux) && /branches: \['\*\*'\]/.test(flux) && /github\.ref_type == 'tag'/.test(flux) && /inputs\.testflight/.test(flux));
check('… et un nouvel envoi sur la branche ne remplace jamais un envoi à TestFlight, en cours ou en attente (groupe propre à chaque exécution hors branche)',
  flux.includes("group: ${{ (github.event_name == 'push' && github.ref_type == 'branch') && format('application-ios-{0}', github.ref) || format('application-ios-{0}', github.run_id) }}"));
{
  // Le dossier de travail par défaut (jeu/) n'existe qu'après la copie du dépôt : un pas `run` placé avant échoue toujours.
  const envoi = flux.slice(flux.indexOf('\n  testflight:'));
  const pas = envoi.slice(envoi.indexOf('    steps:'));
  check('l’envoi à TestFlight copie le dépôt avant tout pas qui s’exécute dans jeu/', pas.indexOf('actions/checkout') > 0 && pas.indexOf('actions/checkout') < pas.indexOf('run: |'));
}
check('un grep qui ne trouve rien n’arrête pas le pas de l’envoi avant la reprise sans signature (bash -eo pipefail)', /erreurs\(\) \{ grep [^}]*\| head -40 \|\| true;/.test(flux));
check('sans iPhone enregistré, l’archive se fait sans signature et l’export signe ; les journaux sont gardés',
  /CODE_SIGN_STYLE=Automatic "\$\{AUTH\[@\]\}" archive/.test(flux) && /CODE_SIGNING_ALLOWED=NO CODE_SIGNING_REQUIRED=NO CODE_SIGN_IDENTITY="" archive/.test(flux)
  && /name: testflight-\$\{\{ github\.run_number \}\}/.test(flux) && /trap 'rm -f "\$CLE"' EXIT/.test(flux));

console.log('\n--- L’essai des achats ---');
{
  const { magasinDEssai, MAGASIN_ESSAI, PRODUITS_APPLE } = await import('../outils/ios/achats/produits.mjs');
  const ACHATS = ['outils', 'ios', 'achats'];
  check('Achats.storekit versionné = ce que produits.mjs écrit (six achats, leurs prix du jeu)', fs.readFileSync(MAGASIN_ESSAI, 'utf8') === magasinDEssai() && JSON.parse(magasinDEssai()).products.length === 6);
  check('les lots de Couronnes restent dans l’historique d’achats : « Restaurer mes achats » peut les rendre', cle(info, 'SKIncludeConsumableInAppPurchaseHistory') === true);
  const essai = lire(RACINE, ...ACHATS, 'EssaiDesAchats.swift'), moitie = lire(RACINE, ...ACHATS, 'page.js');
  check('l’essai attend les prix du jeu, produit par produit', PRODUITS_APPLE.every((p) => essai.includes(`"${p.produit}": "${(p.prixCentimes / 100).toFixed(2).replace('.', ',')}"`)));
  check('ce que l’essai appelle dans la page y existe', [...new Set([...essai.matchAll(/__essaiAchats\.(\w+)\(/g)].map((m) => m[1]))].every((f) => new RegExp(`^  ${f}\\(`, 'm').test(moitie)));
  check('la compilation automatique le joue sur son propre Mac, et TestFlight attend qu’il passe', /\n  achats:\n/.test(flux) && /needs: \[compiler, achats\]/.test(flux) && flux.includes('Executed 4 tests, with 0 failures') && (essai.match(/func test\d/g) || []).length === 4);
  check('… sans jamais toucher au projet livré : ni la cible, ni la moitié « page » n’y sont versionnées', !/EssaiDesAchats|Achats\.storekit/.test(pbx) && !/essai-achats/.test(lire(RACINE, 'index.html')) && !/essai-achats/.test(lire(RACINE, 'outils', 'magasin.mjs')));
}

console.log(echecs ? `\n❌ ${echecs} échec(s)` : '\n✅ Application iOS : tous les tests passent');
process.exit(echecs ? 1 : 0);
