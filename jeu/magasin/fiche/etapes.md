# Mettre le jeu sur l'App Store, depuis l'iPhone

Le jeu, la fiche et l'envoi automatique sont prêts. Il reste ce qu'Apple n'accepte que du titulaire du compte.
Ni Mac ni PC : tout se fait dans Safari (si une page se lit mal, *aA* › *Version pour ordinateur*).

## 1. Le compte (une fois, 99 € par an)

- Dans l'App Store, installer l'app **Apple Developer**, puis *Compte* › *S'inscrire*. En personne physique, c'est votre
  nom qui apparaît comme vendeur. Apple répond en un ou deux jours.
- Sur [appstoreconnect.apple.com](https://appstoreconnect.apple.com), *Entreprise* : accepter le dernier accord, et répondre
  à la question du statut de commerçant (voir `reponses.md`).

## 2. L'app (une fois)

- [developer.apple.com/account](https://developer.apple.com/account) › *Identifiers* › **+** › *App IDs* › *App* :
  identifiant explicite `fr.mongaillard.ruleofthumb`, rien d'autre à cocher.
- App Store Connect › *Apps* › **+** › *Nouvelle app* : iOS, français, cet identifiant, référence `ruleofthumb-ios`, et le nom
  de `fr.md` (s'il est déjà pris, un nom voisin convient : celui sous l'icône ne change pas).

## 3. La clé d'envoi (une fois)

- App Store Connect › *Utilisateurs et accès* › *Intégrations* › *API App Store Connect* : créer une **clé d'équipe**, rôle
  **Admin**, et télécharger son fichier `.p8` (Apple ne le donne qu'une fois).
- Dans le dépôt GitHub, *Settings* › *Secrets and variables* › *Actions*, créer quatre secrets :

| Secret | Ce qu'on y colle |
| --- | --- |
| `ASC_KEY_ID` | l'identifiant de la clé |
| `ASC_ISSUER_ID` | l'*Issuer ID*, affiché au-dessus des clés |
| `ASC_KEY_P8_BASE64` | tout le texte du fichier `.p8`, tel quel |
| `APPLE_TEAM_ID` | l'identifiant d'équipe (developer.apple.com › *Membership*) |

Cette clé ne se donne à personne et ne s'écrit nulle part ailleurs.

## 4. Essayer sur votre iPhone

- Envoyer une version : poser une étiquette `ios-v1.0.0-1` sur la branche du jeu (GitHub › *Releases* › *Draft a new release* ;
  Claude peut le faire). La version arrive dans App Store Connect › *TestFlight* dans l'heure.
- Installer l'app **TestFlight**, s'ajouter aux testeurs internes, jouer une vraie partie, dans les deux vues.

## 5. La fiche, puis l'envoi

- Coller les textes de `fr.md`, `en.md` et `es.md`, ajouter les captures du dossier `captures/`, répondre avec `reponses.md`.
- Choisir la version essayée, puis *Ajouter pour vérification* et *Soumettre*. Apple répond d'ordinaire en un à trois jours.
