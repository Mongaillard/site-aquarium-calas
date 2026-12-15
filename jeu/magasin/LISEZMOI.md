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
2. pour le simulateur (un iPhone 17 Pro), où elle lance le jeu, touche
   « Jouer », vérifie que la partie démarre et que les sons se décodent, met
   l'application à l'arrière-plan puis la rouvre, et la relance en français.
   Elle en garde les **captures** (`1-accueil.png`, `2-partie.png`,
   `3-retour.png`, `4-accueil-francais.png`) et les **journaux**.

Tout se télécharge en bas de la page de l'exécution (onglet *Actions* du dépôt,
« Application iOS », l'exécution voulue, *Artifacts*).

L'`.ipa` non signée ne s'installe pas telle quelle. Des outils tiers
(Sideloadly, AltStore, sur un ordinateur Windows ou Mac) la signent d'un
identifiant Apple gratuit, pour 7 jours, le *Mode développeur* de l'iPhone
activé : ce n'est pas une voie d'Apple, elle peut casser à chaque version
d'iOS. La voie sûre, sans Mac, est TestFlight.

### TestFlight et l'App Store

Il faut le **programme développeur d'Apple** (99 € par an ; en personne
physique, ton nom apparaît comme vendeur ; en société, il faut un numéro
D-U-N-S). Puis, une seule fois :

1. [App Store Connect](https://appstoreconnect.apple.com) › *Accords, taxes et
   opérations bancaires* : accepter le dernier accord (sans lui, impossible
   d'ajouter une app) ;
2. [developer.apple.com](https://developer.apple.com/account) › *Certificates,
   Identifiers & Profiles* › *Identifiers* › **+** › *App IDs* › *App* :
   identifiant explicite **`fr.mongaillard.ruleofthumb`** (rien d'autre à cocher) ;
3. App Store Connect › *Apps* › **+** › *Nouvelle app* : iOS, le nom sur
   l'App Store (unique sur tout le Store : si « Rule of Thumb » est pris, en
   choisir un autre — le nom sous l'icône ne change pas), langue principale,
   l'identifiant ci-dessus, une référence (SKU) au choix ;
4. App Store Connect › *Utilisateurs et accès* › *Intégrations* › *API App
   Store Connect* › **clé d'équipe**, rôle **Admin** (il faut pouvoir créer
   certificats et profils) ; noter son identifiant (*Key ID*) et l'*Issuer ID*,
   télécharger le fichier `AuthKey_XXXX.p8` — une seule fois possible : le
   garder précieusement ;
5. dans le dépôt GitHub, *Settings › Secrets and variables › Actions*, créer
   quatre secrets :
   - `ASC_KEY_ID` : l'identifiant de la clé ;
   - `ASC_ISSUER_ID` : l'*Issuer ID* ;
   - `ASC_KEY_P8_BASE64` : le fichier `.p8` en base64, sur une ligne —
     Windows (PowerShell) : `[Convert]::ToBase64String([IO.File]::ReadAllBytes("AuthKey_XXXX.p8"))`,
     Linux : `base64 -w0 AuthKey_XXXX.p8`, Mac : `base64 -i AuthKey_XXXX.p8` ;
   - `APPLE_TEAM_ID` : l'identifiant d'équipe (developer.apple.com › *Membership*).

Ensuite, **pour chaque version à essayer** : sur la page GitHub du dépôt,
*Releases › Draft a new release* › *Choose a tag* : taper un nom qui commence
par **`ios-v`** (par exemple `ios-v1.0.0-1`, un nouveau à chaque envoi) ›
*Create new tag* › *Target* : la branche voulue › *Publish release*. L'action
compile, essaie dans le simulateur, puis signe (signature gérée par Apple) et
envoie. Une fois l'action sur la branche principale, *Actions › Application
iOS › Run workflow*, case **testflight**, fait de même.

La version arrive dans App Store Connect › *TestFlight* après le traitement
d'Apple (10 à 30 minutes). S'y ajouter comme testeur interne, puis installer
l'app **TestFlight** sur l'iPhone : l'invitation reçue par courriel installe
le jeu. Le numéro de compilation est celui de l'exécution, il croît tout seul ;
le numéro de version (`1.0.0`) se change dans `jeu/package.json`, puis
`node outils/ios/projet.mjs`.

Si l'envoi échoue, ses journaux sont dans les *Artifacts* de l'exécution
(`testflight-…`). Une équipe neuve n'a aucun iPhone enregistré : l'archive se
fait alors sans signature et c'est l'export qui signe (un avertissement le
dit). Si cela ne suffit pas, enregistrer son iPhone (*Certificates,
Identifiers & Profiles › Devices*, avec son UDID) et relancer.

Avec un Mac, *Product › Archive* puis *Distribute App* fait la même chose.

### Avant la publication sur l'App Store

- **iPhone et iPad** : l'app est déclarée pour les deux (`TARGETED_DEVICE_FAMILY
  = 1,2`). Il faudra alors des captures d'iPad aussi. Pour l'iPhone seul,
  le changer avant le premier envoi : Apple ne laisse pas retirer l'iPad
  ensuite.
- **Confidentialité** : publier `confidentialite.html` à une adresse stable et
  la donner à App Store Connect ; à la question des données collectées,
  répondre « aucune » (tout reste sur l'appareil).
- **Achats** : les ventes sont fermées dans cette version (`argentReel: false`).
  Ne créer aucun achat intégré dans App Store Connect pour elle.
- **Notes pour l'examen** : dire que c'est un jeu de stratégie complet,
  embarqué, qui fonctionne sans connexion (Apple refuse les « sites web
  emballés »).

## Recréer le projet

Pour une nouvelle version majeure de Capacitor, ou un projet abîmé :

```bash
cd jeu && node outils/magasin.mjs
cd magasin && npm ci && rm -rf ios && npx cap add ios
cd .. && node outils/ios/projet.mjs && node outils/ios/images.mjs
```

`outils/ios/projet.mjs` repose ce que Capacitor ne met pas : nom par langue,
déclaration de confidentialité (`PrivacyInfo.xcprivacy`), pas de chiffrement
propre, arm64, langues déclarées, barre d'état masquée, version (la barre
d'état l'est aussi par `SystemBars` dans `capacitor.config.json`, que Capacitor 8
ferait sinon réapparaître). `outils/ios/images.mjs` refait
l'icône (1024 px, sans transparence) et l'écran de lancement à partir du
château de l'icône de la page. `node test/application-ios.test.js` vérifie
que le projet versionné dit la même chose que le jeu.
