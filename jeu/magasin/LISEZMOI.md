# L'application iOS

Le jeu devient une application iPhone et iPad grâce à **Capacitor 8** : une
coquille native qui embarque la page du jeu (édition « magasin ») et lui
prête deux extensions natives, les préférences de l'appareil et les achats de
l'App Store. Tout ce qui fait le jeu reste dans `jeu/` ; ici, il n'y a que la
coquille.

| Chemin | Ce que c'est | Versionné |
| --- | --- | --- |
| `ios/` | le projet Xcode (cible `App`, paquets Swift) | oui |
| `capacitor.config.json` | nom, identifiant, réglages de la coquille — écrit par `npm run magasin` | oui |
| `package.json`, `package-lock.json` | les paquets de Capacitor, versions fixées | oui |
| `www/` | le contenu web, refait par `npm run magasin` | non |
| `node_modules/` | les paquets, refaits par `npm ci` | non |

Identifiant de l'application : **`fr.mongaillard.ruleofthumb`** (`js/edition.js`).
Nom sous l'icône : « Au doigt et à l'œil » sur un appareil en français,
« Rule of Thumb » ailleurs. Version : celle de `jeu/package.json`.

## Compiler

### Avec un Mac (Xcode 26 ou plus récent, Node 22)

```bash
cd jeu
npm install          # une fois
npm run ios          # contenu web + paquets + synchronisation, puis ouvre Xcode
```

Dans Xcode : cible **App** › *Signing & Capabilities* › choisir son équipe
(un identifiant Apple suffit pour l'essayer sur son propre iPhone : sans le
programme développeur, l'installation dure 7 jours). Brancher l'iPhone,
le choisir en haut, ▶.

Après chaque changement du jeu : `npm run ios` à nouveau (ou, Xcode ouvert,
`node outils/magasin.mjs && cd magasin && npx cap sync ios`).

### Sans Mac : la compilation de GitHub

À chaque envoi sur GitHub qui touche `jeu/`, l'action **Application iOS**
(`.github/workflows/application-ios.yml`) compile l'application sur un Mac de
GitHub (gratuit pour un dépôt public) :

1. pour iPhone, sans signature : **`App-non-signee.ipa`** ;
2. pour le simulateur, où elle lance le jeu, touche « Jouer » et vérifie que la
   partie démarre — les deux **captures** (`1-accueil.png`, `2-partie.png`) et le
   **journal** de l'application sont gardés.

Tout se télécharge en bas de la page de l'exécution (onglet *Actions* du dépôt,
« Application iOS », l'exécution voulue, *Artifacts*). L'`.ipa` non signée
s'installe sur un iPhone avec un outil qui la signe de son propre identifiant
Apple (Sideloadly, AltStore).

### TestFlight et l'App Store

Il faut le **programme développeur d'Apple** (99 € par an), puis, une fois :

1. dans [App Store Connect](https://appstoreconnect.apple.com), créer l'app
   avec l'identifiant `fr.mongaillard.ruleofthumb` ;
2. *Utilisateurs et accès › Intégrations › API App Store Connect* : créer une
   **clé d'équipe** (rôle *Admin* ou *App Manager*) ; noter son identifiant et
   l'*Issuer ID*, télécharger le fichier `AuthKey_XXXX.p8` (une seule fois
   possible : le garder précieusement) ;
3. dans le dépôt GitHub, *Settings › Secrets and variables › Actions*, créer
   quatre secrets :
   - `ASC_KEY_ID` : l'identifiant de la clé ;
   - `ASC_ISSUER_ID` : l'*Issuer ID* ;
   - `ASC_KEY_P8_BASE64` : le contenu du `.p8` en base64 (`base64 -i AuthKey_XXXX.p8`) ;
   - `APPLE_TEAM_ID` : l'identifiant d'équipe (developer.apple.com › *Membership*).

Ensuite, pour chaque version : onglet *Actions* › **Application iOS** ›
*Run workflow*, cocher **testflight**. L'action compile, signe (signature gérée
par Apple) et envoie ; la version arrive dans TestFlight après le traitement
d'Apple. Le numéro de compilation est celui de l'exécution, il croît tout seul ;
le numéro de version (`1.0.0`) se change dans `jeu/package.json`, puis
`node outils/ios/projet.mjs`.

Avec un Mac, *Product › Archive* puis *Distribute App* fait la même chose.

## Recréer le projet

Pour une nouvelle version majeure de Capacitor, ou un projet abîmé :

```bash
cd jeu && node outils/magasin.mjs
cd magasin && npm ci && rm -rf ios && npx cap add ios
cd .. && node outils/ios/projet.mjs && node outils/ios/images.mjs
```

`outils/ios/projet.mjs` repose ce que Capacitor ne met pas : nom par langue,
déclaration de confidentialité (`PrivacyInfo.xcprivacy`), pas de chiffrement
propre, arm64, barre d'état masquée, version. `outils/ios/images.mjs` refait
l'icône (1024 px, sans transparence) et l'écran de lancement à partir du
château de l'icône de la page. `node test/application-ios.test.js` vérifie
que le projet versionné dit la même chose que le jeu.
