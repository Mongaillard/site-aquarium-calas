#!/usr/bin/env node
// ---------------------------------------------------------------------------
// Les réglages du projet Xcode de l'application (magasin/ios), au-delà de ce
// que Capacitor y met en le créant (`npx cap add ios`) :
//
//     node outils/ios/projet.mjs
//
// Le script ne fait que poser des valeurs : le relancer ne change rien de
// plus. Il sert le jour où le projet est recréé (nouvelle version majeure de
// Capacitor, projet abîmé) : `npx cap add ios`, puis ce script, puis
// `node outils/ios/images.mjs`. test/application-ios.test.js vérifie que le
// projet versionné porte bien tout cela.
//
//   - Info.plist : nom affiché (repli anglais), aucun chiffrement propre
//     (pas de question d'export à chaque envoi), processeur arm64, barre
//     d'état masquée (un jeu plein écran), catégorie « jeux de stratégie »,
//     lots de Couronnes gardés dans l'historique d'achats (pour les restaurer) ;
//   - le nom sous l'icône, par langue (fr, en, es) : InfoPlist.strings ;
//   - PrivacyInfo.xcprivacy : la déclaration de confidentialité qu'Apple exige
//     (aucun suivi, aucune donnée collectée ; UserDefaults lu et écrit par
//     l'extension @capacitor/preferences pour l'app seule : raison CA92.1) ;
//   - project.pbxproj : ces fichiers dans le projet, les langues connues,
//     l'identifiant, et le numéro de version tiré de package.json.
// ---------------------------------------------------------------------------

import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';
import { NOMS_DU_JEU, IDENTIFIANT } from '../../js/edition.js';

const RACINE = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', '..');
export const PROJET = path.join(RACINE, 'magasin', 'ios', 'App');
const CIBLE = path.join(PROJET, 'App');
const PBXPROJ = path.join(PROJET, 'App.xcodeproj', 'project.pbxproj');

/** Le nom sous l'icône, par langue de l'appareil (le jeu parle français, anglais et espagnol). */
export const NOMS_PAR_LANGUE = Object.freeze({ fr: NOMS_DU_JEU.fr, en: NOMS_DU_JEU.ailleurs, es: NOMS_DU_JEU.ailleurs });
/** Le numéro de version des magasins : celui du jeu (package.json). */
export const VERSION = JSON.parse(fs.readFileSync(path.join(RACINE, 'package.json'), 'utf8')).version;

/** Ce qu'Info.plist doit porter en plus du modèle de Capacitor. */
export const CLES_INFO_PLIST = Object.freeze({
  CFBundleDisplayName: NOMS_DU_JEU.ailleurs,
  CFBundleDevelopmentRegion: 'en',
  // (Les langues que l'application parle : iOS choisit parmi elles celle de la vue web, donc du jeu.)
  CFBundleLocalizations: Object.keys(NOMS_PAR_LANGUE),
  ITSAppUsesNonExemptEncryption: false,
  // Les lots de Couronnes restent dans l'historique d'achats que StoreKit redit (iOS 18 et plus) : sans cette clé, une
  // fois clos, ils en disparaissent, et « Restaurer mes achats » ne peut plus rien rendre après une réinstallation.
  SKIncludeConsumableInAppPurchaseHistory: true,
  LSApplicationCategoryType: 'public.app-category.strategy-games',
  UIRequiredDeviceCapabilities: ['arm64'],
  UIStatusBarHidden: true,
});

export const DECLARATION_DE_CONFIDENTIALITE = `<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
	<key>NSPrivacyTracking</key>
	<false/>
	<key>NSPrivacyTrackingDomains</key>
	<array/>
	<key>NSPrivacyCollectedDataTypes</key>
	<array/>
	<key>NSPrivacyAccessedAPITypes</key>
	<array>
		<dict>
			<key>NSPrivacyAccessedAPIType</key>
			<string>NSPrivacyAccessedAPICategoryUserDefaults</string>
			<key>NSPrivacyAccessedAPITypeReasons</key>
			<array>
				<string>CA92.1</string>
			</array>
		</dict>
	</array>
</dict>
</plist>
`;

// Identifiants fixes des entrées ajoutées au projet : le script les retrouve
// d'une fois sur l'autre, et le fichier ne change pas quand on le relance.
const ID = Object.freeze({
  confidentialiteFichier: 'AD0E00000000000000000001',
  confidentialiteConstruction: 'AD0E00000000000000000002',
  nomsGroupe: 'AD0E00000000000000000003',
  nomsConstruction: 'AD0E00000000000000000004',
  langue: { fr: 'AD0E00000000000000000010', en: 'AD0E00000000000000000011', es: 'AD0E00000000000000000012' },
});

function chaine(texte) { return `"${String(texte).replace(/\\/g, '\\\\').replace(/"/g, '\\"')}"`; }

/** Insère `ligne` juste avant la fin de la section `nom` du pbxproj. */
function dansSection(pbx, nom, ligne) {
  const fin = `/* End ${nom} section */`;
  if (!pbx.includes(fin)) throw new Error(`project.pbxproj : section ${nom} introuvable`);
  return pbx.replace(fin, `${ligne}\n${fin}`);
}

/** Ajoute `entree` à la liste `cle = ( … );` de l'objet dont l'en-tête est `entete`. */
function dansListe(pbx, entete, cle, entree) {
  const debut = pbx.indexOf(entete);
  if (debut < 0) throw new Error(`project.pbxproj : ${entete} introuvable`);
  const liste = pbx.indexOf(`${cle} = (`, debut);
  const fin = pbx.indexOf(');', liste);
  if (liste < 0 || fin < 0) throw new Error(`project.pbxproj : liste ${cle} introuvable après ${entete}`);
  if (pbx.slice(liste, fin).includes(entree.trim().split(' ')[0])) return pbx;
  const retrait = pbx.slice(pbx.lastIndexOf('\n', fin) + 1, fin);
  return `${pbx.slice(0, fin)}\t${entree}\n${retrait}${pbx.slice(fin)}`;
}

/** Le pbxproj avec tout ce que ce script y ajoute. Sans effet sur un projet déjà réglé. */
export function reglerPbxproj(pbx) {
  if (!pbx.includes(ID.confidentialiteFichier)) {
    pbx = dansSection(pbx, 'PBXBuildFile', `\t\t${ID.confidentialiteConstruction} /* PrivacyInfo.xcprivacy in Resources */ = {isa = PBXBuildFile; fileRef = ${ID.confidentialiteFichier} /* PrivacyInfo.xcprivacy */; };`);
    pbx = dansSection(pbx, 'PBXFileReference', `\t\t${ID.confidentialiteFichier} /* PrivacyInfo.xcprivacy */ = {isa = PBXFileReference; lastKnownFileType = text.xml; path = PrivacyInfo.xcprivacy; sourceTree = "<group>"; };`);
    pbx = dansListe(pbx, '/* App */ = {\n\t\t\tisa = PBXGroup;', 'children', `${ID.confidentialiteFichier} /* PrivacyInfo.xcprivacy */,`);
    pbx = dansListe(pbx, '/* Resources */ = {\n\t\t\tisa = PBXResourcesBuildPhase;', 'files', `${ID.confidentialiteConstruction} /* PrivacyInfo.xcprivacy in Resources */,`);
  }
  if (!pbx.includes(ID.nomsGroupe)) {
    pbx = dansSection(pbx, 'PBXBuildFile', `\t\t${ID.nomsConstruction} /* InfoPlist.strings in Resources */ = {isa = PBXBuildFile; fileRef = ${ID.nomsGroupe} /* InfoPlist.strings */; };`);
    for (const [langue, id] of Object.entries(ID.langue)) {
      pbx = dansSection(pbx, 'PBXFileReference', `\t\t${id} /* ${langue} */ = {isa = PBXFileReference; lastKnownFileType = text.plist.strings; name = ${langue}; path = ${langue}.lproj/InfoPlist.strings; sourceTree = "<group>"; };`);
    }
    const enfants = Object.entries(ID.langue).map(([langue, id]) => `\t\t\t\t${id} /* ${langue} */,`).join('\n');
    pbx = dansSection(pbx, 'PBXVariantGroup', `\t\t${ID.nomsGroupe} /* InfoPlist.strings */ = {\n\t\t\tisa = PBXVariantGroup;\n\t\t\tchildren = (\n${enfants}\n\t\t\t);\n\t\t\tname = InfoPlist.strings;\n\t\t\tsourceTree = "<group>";\n\t\t};`);
    pbx = dansListe(pbx, '/* App */ = {\n\t\t\tisa = PBXGroup;', 'children', `${ID.nomsGroupe} /* InfoPlist.strings */,`);
    pbx = dansListe(pbx, '/* Resources */ = {\n\t\t\tisa = PBXResourcesBuildPhase;', 'files', `${ID.nomsConstruction} /* InfoPlist.strings in Resources */,`);
  }
  for (const langue of Object.keys(NOMS_PAR_LANGUE)) pbx = dansListe(pbx, 'isa = PBXProject;', 'knownRegions', `${langue},`);
  pbx = pbx.replace(/MARKETING_VERSION = [^;]+;/g, `MARKETING_VERSION = ${VERSION};`);
  // iPhone seul pour la première version : une fois l'iPad publié, Apple ne laisse plus le retirer. (Un iPad l'installe quand même, à la taille d'un iPhone.)
  pbx = pbx.replace(/TARGETED_DEVICE_FAMILY = [^;]+;/g, 'TARGETED_DEVICE_FAMILY = 1;');
  pbx = pbx.replace(/PRODUCT_BUNDLE_IDENTIFIER = [^;]+;/g, `PRODUCT_BUNDLE_IDENTIFIER = ${IDENTIFIANT};`);
  return pbx;
}

/** Info.plist réglé, par la bibliothèque `plist` que Capacitor installe avec lui. */
export function reglerInfoPlist(texte, plist) {
  const info = plist.parse(texte);
  Object.assign(info, CLES_INFO_PLIST);
  return plist.build(info, { indent: '\t' }) + '\n';
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  if (!IDENTIFIANT) { console.error('js/edition.js : IDENTIFIANT est vide.'); process.exit(1); }
  const exiger = createRequire(path.join(RACINE, 'magasin', 'package.json'));
  let plist;
  try { plist = exiger('plist'); } catch { console.error('Paquets absents : lancer d’abord `npm ci` dans magasin/.'); process.exit(1); }

  const cheminInfo = path.join(CIBLE, 'Info.plist');
  fs.writeFileSync(cheminInfo, reglerInfoPlist(fs.readFileSync(cheminInfo, 'utf8'), plist));
  for (const [langue, nom] of Object.entries(NOMS_PAR_LANGUE)) {
    fs.mkdirSync(path.join(CIBLE, `${langue}.lproj`), { recursive: true });
    fs.writeFileSync(path.join(CIBLE, `${langue}.lproj`, 'InfoPlist.strings'), `/* Le nom sous l'icône (outils/ios/projet.mjs). */\n"CFBundleDisplayName" = ${chaine(nom)};\n`);
  }
  fs.writeFileSync(path.join(CIBLE, 'PrivacyInfo.xcprivacy'), DECLARATION_DE_CONFIDENTIALITE);
  fs.writeFileSync(PBXPROJ, reglerPbxproj(fs.readFileSync(PBXPROJ, 'utf8')));
  console.log(`Projet Xcode réglé : ${IDENTIFIANT}, version ${VERSION}, noms ${Object.entries(NOMS_PAR_LANGUE).map(([l, n]) => `${l} « ${n} »`).join(', ')}`);
}
