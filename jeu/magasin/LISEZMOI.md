# L'application iOS

Le jeu devient une application iPhone grâce à **Capacitor 8** : une
coquille native qui embarque la page du jeu (édition « magasin ») et lui
prête quatre extensions natives : les préférences de l'appareil, les achats de
l'App Store, les rappels du téléphone et la demande de note. Tout ce qui fait le jeu reste dans `jeu/` ; ici, il n'y a que la
coquille.

| Chemin | Ce que c'est | Versionné |
| --- | --- | --- |
| `ios/` | le projet Xcode (cible `App`, paquets Swift) | oui |
| `capacitor.config.json` | nom, identifiant, réglages de la coquille — écrit par `npm run magasin` | oui |
| `fiche/` | la fiche de l'App Store : textes en trois langues, captures, réponses aux questionnaires, page de confidentialité | oui |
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

En parallèle, sur un autre Mac, **de vrais achats** contre le magasin d'essai
d'Apple (`outils/ios/achats/`, rien n'est payé) : acheter deux fois, attendre
l'accord d'un parent, s'arrêter entre le paiement et la livraison, réinstaller
puis restaurer. Il tourne sur iOS 26.2 : dans les simulateurs iOS 26.3 à 26.6,
le magasin d'essai ne répond plus (`SKInternalErrorDomain`, code 3). Un défaut
d'Apple, qui ne touche ni les vrais iPhone ni la vente.

Une exécution *annulée* au bout de quinze minutes sans avoir démarré (« not
acquired by Runner ») n'a rien trouvé de mal : GitHub manquait de Mac. La
relancer depuis sa page : *Re-run jobs* › *Re-run failed jobs*.

Tout se télécharge en bas de la page de l'exécution (onglet *Actions* du dépôt,
« Application iOS », l'exécution voulue, *Artifacts*).

L'`.ipa` non signée ne s'installe pas telle quelle. Des outils tiers
(Sideloadly, AltStore, sur un ordinateur Windows ou Mac) la signent d'un
identifiant Apple gratuit, pour 7 jours, le *Mode développeur* de l'iPhone
activé : ce n'est pas une voie d'Apple, elle peut casser à chaque version
d'iOS. La voie sûre, sans Mac, est TestFlight.

### TestFlight et l'App Store

Les mêmes étapes, pas à pas et depuis un iPhone : `fiche/etapes.md`.

Compte, accords, identifiant, app, clé d'équipe et secrets GitHub : ce guide les
donne dans l'ordre. Les secrets : `ASC_KEY_ID`, `ASC_ISSUER_ID`,
`ASC_KEY_P8_BASE64` (le texte du fichier `.p8`, collé tel quel, de
`-----BEGIN PRIVATE KEY-----` à `-----END PRIVATE KEY-----` ; en base64, cela
marche aussi), `APPLE_TEAM_ID`, et `ASC_TELEPHONE` pour la fiche.

**La fiche se remplit toute seule** : `outils/ios/fiche-appstore.mjs` écrit dans
App Store Connect les textes de `fiche/`, les captures, la catégorie, l'âge, la
version, le prix, les pays et les six achats intégrés. L'action **Fiche App
Store** (`.github/workflows/fiche-app-store.yml`) le lance avec les secrets, sur
une étiquette : `fiche-essai-…` dit ce qui changerait, `fiche-v…` l'écrit. Se
relance sans risque ; ne soumet jamais rien. Tests, devant un faux App Store
Connect : `node test/fiche-appstore.test.js`.

Ensuite, **pour chaque version à essayer** : sur la page GitHub du dépôt,
*Releases › Draft a new release* › *Choose a tag* : taper un nom qui commence
par **`ios-v`** (par exemple `ios-v1.0.0-1`, un nouveau à chaque envoi) ›
*Create new tag* › **Target : la branche qui porte la dernière version du jeu** —
aujourd'hui `claude/adoring-mccarthy-5d17i2`, tant qu'elle n'est pas
fusionnée : **pas `main`**, proposée d'office, qui n'a pas ce jeu-là (une
étiquette posée là enverrait une vieille version, ou rien) › cocher *Set as a pre-release* ›
*Publish release*. L'action compile, essaie dans le simulateur, puis signe
(signature gérée par Apple) et envoie. Une fois l'action sur la branche
principale, *Actions › Application iOS › Run workflow*, case **testflight**,
fait de même.

La version arrive dans App Store Connect › *TestFlight* après le traitement
d'Apple (10 à 30 minutes). La première fois : *TestFlight › Tests internes* ›
**+**, créer un groupe en cochant la distribution automatique, puis s'y
ajouter comme testeur (si la compilation n'apparaît pas dans l'onglet *Builds*
du groupe, l'y ajouter). Installer l'app **TestFlight** sur l'iPhone, puis
ouvrir **sur l'iPhone** le lien *View in TestFlight* du courriel (lu sur le
PC, il donne un code à saisir dans TestFlight › *Redeem*).

Le numéro de compilation est celui de l'exécution, il croît tout seul. Le
numéro de version (`1.0.0`) se change dans `jeu/package.json` **et**, à
l'identique, aux deux lignes `MARKETING_VERSION` de
`jeu/magasin/ios/App/App.xcodeproj/project.pbxproj` — à la main, ou avec
Node 22 : `cd jeu/magasin && npm ci && cd .. && node outils/ios/projet.mjs`.
Envoyer les deux fichiers ensemble, sinon l'action échoue (elle vérifie que
le projet est à jour). Une nouvelle version n'est utile qu'après la
publication de la précédente sur l'App Store.

Si l'envoi échoue, ses journaux sont dans les *Artifacts* de l'exécution
(`testflight-…`). Une équipe neuve n'a aucun iPhone enregistré : l'archive se
fait alors sans signature et c'est l'export qui signe (un avertissement le
dit). Si cela ne suffit pas, enregistrer son iPhone : sur le PC, app **Apple
Devices** (Microsoft Store) ou iTunes, iPhone branché par câble, cliquer sur
le numéro de série jusqu'à voir l'UDID et le copier ; puis *Certificates,
Identifiers & Profiles › Devices* › **+** › iOS, un nom, l'UDID. Relancer
ensuite l'exécution (*Re-run failed jobs*) ou publier une nouvelle étiquette.

Avec un Mac, *Product › Archive* puis *Distribute App* fait la même chose.

### Avant la publication sur l'App Store

- **iPhone seul** : la première version est déclarée pour l'iPhone
  (`TARGETED_DEVICE_FAMILY = 1`, posé par `outils/ios/projet.mjs`). Un iPad
  l'installe quand même, à la taille d'un iPhone. L'ouvrir à l'iPad plus tard
  est permis (`"1,2"`, et des captures d'iPad 13 pouces) ; l'inverse ne l'est
  pas, une fois publié.
- **La fiche** : tout est prêt dans `fiche/` — les textes (`fr.md`, `en.md`,
  `es.md`), les captures de 1320 × 2868 (`captures/`, refaites par
  `node outils/captures.mjs`) et les réponses aux questionnaires (`reponses.md`).
- **Statut de commerçant (Union européenne, DSA)** : App Store Connect ›
  *Entreprise* : **commerçant**, puisque le jeu vend. Apple affiche alors sur la
  fiche une adresse, un téléphone et un courriel vérifiés (`fiche/reponses.md`).
- **Confidentialité** : la page est `jeu/magasin/www/confidentialite.html`,
  fabriquée par `node outils/magasin.mjs`, qui en écrit aussi une copie à
  montrer : `fiche/confidentialite.md`. GitHub l'affiche à une adresse publique ;
  c'est elle à donner à App Store Connect ; à la question
  des données collectées, répondre « aucune » (tout reste sur l'appareil).
- **Achats** : les ventes sont ouvertes (`boutique.argentReel: true`). Six
  produits, décrits une seule fois (`js/progression-config.js` pour les prix,
  `outils/ios/achats/produits.mjs` pour les noms), créés dans App Store Connect
  par la fiche automatique. Rien ne se vend tant que l'accord « Apps payantes »,
  la banque et les impôts ne sont pas *Actifs*. Les premiers achats se cochent
  sur la page de la version : Apple ne les examine qu'avec elle.
- **Notes pour l'examen** (`fiche/reponses.md`) : elles disent où trouver chaque
  achat, et que c'est un jeu de stratégie complet,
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
rendu de l'atelier (`fiche/icone-1024.png`). `node test/application-ios.test.js` vérifie
que le projet versionné dit la même chose que le jeu.
