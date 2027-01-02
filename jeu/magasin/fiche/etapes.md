# Mettre le jeu sur l'App Store, depuis l'iPhone

Tout ce qui peut se préparer l'est. Il reste ce qu'Apple n'accepte que du titulaire du compte.
Ni Mac ni PC : tout se fait dans Safari (si une page se lit mal, *aA* › *Version pour ordinateur*).

## 0. En attendant qu'Apple valide le compte

Quatre choses à réunir, sans lesquelles aucune vente n'est possible :

- **Le cadre légal.** Vendre régulièrement est une activité à déclarer (une micro-entreprise suffit d'ordinaire) : à voir
  avec l'URSSAF ou un comptable avant la première vente.
- **Une adresse, un téléphone et un courriel qui peuvent être publics** : l'Europe oblige Apple à les afficher sur la fiche
  de tout jeu qui vend. Une boîte postale ou une domiciliation conviennent.
- **Un IBAN**, au nom exact du titulaire du compte développeur.
- **Votre numéro fiscal** (sur l'avis d'impôt) : Apple le demande dans un formulaire américain, le W-8BEN.

## 1. Les accords, la banque, les impôts (une fois, en premier)

[appstoreconnect.apple.com](https://appstoreconnect.apple.com) › *Entreprise* :

- accepter l'accord **Apps payantes** (*Paid Apps*), même si le jeu est gratuit : c'est lui qui autorise les achats ;
- ajouter le compte bancaire, puis remplir les formulaires fiscaux ;
- déclarer le statut de **commerçant** (voir `reponses.md`).

Tant que l'accord n'est pas *Actif*, la boutique du jeu reste vide et Apple refuse l'app. Compter un ou plusieurs jours.

Puis, tout de suite après : [le programme petites entreprises](https://developer.apple.com/app-store/small-business-program/).
Apple garde alors **15 %** des ventes au lieu de 26 % en Europe et 30 % ailleurs. L'effet commence quinze jours après la fin
du mois où Apple dit oui : s'inscrire avant la sortie.

## 2. L'app (une fois)

- [developer.apple.com/account](https://developer.apple.com/account) › *Identifiers* › **+** › *App IDs* › *App* :
  identifiant explicite `fr.mongaillard.ruleofthumb`, rien d'autre à cocher.
- App Store Connect › *Apps* › **+** › *Nouvelle app* : iOS, langue **Anglais (États-Unis)**, nom `Rule of Thumb`
  (s'il est pris : `Rule of Thumb: Kingdoms`), cet identifiant, référence `ruleofthumb-ios`, accès complet.

## 3. La clé (une fois)

- App Store Connect › *Utilisateurs et accès* › *Intégrations* › *API App Store Connect* : créer une **clé d'équipe**, rôle
  **Admin**, et télécharger son fichier `.p8` (Apple ne le donne qu'une fois).
- Dans le dépôt GitHub, *Settings* › *Secrets and variables* › *Actions*, créer ces secrets :

| Secret | Ce qu'on y colle |
| --- | --- |
| `ASC_KEY_ID` | l'identifiant de la clé |
| `ASC_ISSUER_ID` | l'*Issuer ID*, affiché au-dessus des clés |
| `ASC_KEY_P8_BASE64` | tout le texte du fichier `.p8`, tel quel |
| `APPLE_TEAM_ID` | l'identifiant d'équipe (developer.apple.com › *Membership*) |
| `ASC_TELEPHONE` | votre numéro, pour l'examinateur d'Apple (`+33…`) ; il n'est pas publié |

Cette clé ne se donne à personne, pas même à Claude, et ne s'écrit nulle part ailleurs.

## 4. Le reste se remplit tout seul

Dire à Claude « la clé est en place ». Il pose alors deux étiquettes sur la branche du jeu :

- `fiche-v…` : les textes en six pages, les captures, l'âge, les prix, les pays et les **six achats** montent dans
  App Store Connect (d'abord `fiche-essai-…`, qui dit ce qui va changer sans rien toucher) ;
- `ios-v…` : le jeu est compilé, signé, et arrive dans *TestFlight* dans l'heure.

## 5. Essayer sur votre iPhone

- Installer l'app **TestFlight**, s'ajouter aux testeurs internes, jouer une vraie partie, dans les deux vues.
- **Acheter** un lot de Couronnes, puis *Restaurer mes achats* : dans TestFlight, un achat ne coûte rien.
- Après une première victoire classée, répondre **oui** aux rappels, quitter une partie en cours (avant 18 h) : un rappel
  doit arriver trois heures plus tard. La demande d'étoiles, elle, ne s'affiche jamais dans TestFlight : c'est Apple qui le veut.

## 6. L'envoi

- *Confidentialité de l'app* : « Non, nous ne collectons pas de données », puis *Publier*.
- Page de la version : choisir la compilation essayée, et cocher **les six achats** dans *Achats intégrés et abonnements* —
  les premiers achats d'une app ne s'examinent qu'avec elle.
- *Ajouter pour vérification*, puis *Soumettre*. Apple répond d'ordinaire en un à trois jours.
- Une fois l'app acceptée, *Mettre en vente* : c'est vous qui choisissez le jour.

## 7. Se faire connaître (gratuit)

App Store Connect › *Présentation* (*Featuring*) › *Nominations* : proposer le jeu aux éditeurs de l'App Store, au moins
deux semaines avant la sortie (Apple conseille jusqu'à trois mois). Un jeu indépendant, sans publicité, en trois langues,
avec deux vues dans la même partie : à dire en trois phrases.
