# Le multijoueur en temps réel

Deux à quatre joueurs, un code de cinq signes, la même partie au même instant. Rien n'est en ligne tant qu'aucune adresse
n'est réglée dans `js/en-ligne-config.js` : l'entrée « Jouer avec un ami » reste cachée, et le jeu est exactement comme avant.

## Comment ça marche

Les téléphones n'échangent pas l'état du monde, seulement les ordres (« ces trois-là, ici »). Chacun fait tourner la partie
entière de son côté ; mêmes règles, même graine, mêmes ordres au même pas : même partie, au dernier chiffre près.

1. Un toucher devient un ordre (`js/ordres.js`), remis au guichet (`js/guichet.js`). En solo il s'exécute aussitôt ; en ligne il
   part au relais, et la marque au sol s'affiche sans attendre.
2. Le relais ferme un tour toutes les 150 ms (trois pas de jeu), y range les ordres reçus, et l'envoie à tous.
3. Chaque appareil joue les tours dans l'ordre (`js/partie-en-ligne.js`), avec juste assez d'avance pour lisser son réseau.
4. Toutes les trois secondes, chacun donne l'empreinte de son monde (`js/empreinte.js`). Si deux diffèrent, la partie s'arrête,
   le dit, et peut être exportée.

Il faut donc que le calcul soit identique partout : la simulation n'utilise ni `Math.sin` et ses semblables (ils diffèrent d'un
appareil à l'autre), ni `Math.random`, ni la date, ni la langue, mais `js/calcul.js`. `test/determinisme.test.js` y veille, et
`npm run test:moteurs` fait jouer les mêmes parties au moteur de Chrome et à celui de l'iPhone (à relancer quand les règles
changent).

Quand quelqu'un manque, tout le monde attend : une minute par absence, deux minutes et demie en tout. Il revient, et rejoue ce
qu'il a manqué en accéléré. Sinon l'ordinateur prend sa place, ou l'adversaire gagne.

En ligne, toutes les troupes sont au même niveau et aucun bonus de progression ne compte ; seules les apparences restent.

| Fichier | |
|---|---|
| `serveur/salon.js` | toute la logique d'un salon, sans réseau ni horloge |
| `serveur/worker.js`, `wrangler.toml` | son habit chez Cloudflare : un « Durable Object » par salon |
| `serveur/page/` | la page du jeu chez Cloudflare, à côté du relais |
| `serveur/local.mjs`, `prises.mjs` | son habit sur un ordinateur, pour essayer |
| `serveur/dossier.js`, `rejouer.mjs` | le dossier signé d'une partie, et son rejeu |
| `js/salon-forme.js`, `js/ordres-forme.js` | le protocole, et ce qu'un ordre a le droit de contenir |
| `js/en-ligne.js`, `js/en-ligne-ecrans.js` | la connexion, les écrans |

## L'essayer sur un ordinateur

    cd jeu
    node serveur/local.mjs            # le relais : ws://localhost:8787
    npm start                         # le jeu    : http://localhost:8080

Puis ouvrir deux fenêtres sur `http://localhost:8080/?relais=ws://localhost:8787`. (`?relais=` n'est accepté que sur `localhost`.)

Les essais : `node test/salon.test.js`, `worker.test.js`, `en-ligne.test.js` (des parties entières, latence et coupures
comprises), `en-ligne.test.mjs` (deux pages dans un navigateur).

Dans le vrai moteur de Cloudflare, toujours sur cet ordinateur et sans compte :

    cd jeu/serveur && npx wrangler dev --port 8799 --var ORIGINES:
    cd jeu && node test/relais.test.mjs ws://127.0.0.1:8799

## Le mettre en ligne

1. Un compte Cloudflare (le gratuit suffit pour commencer).
2. `cd jeu/serveur && npx wrangler login && npx wrangler deploy`. La commande donne l'adresse :
   `https://au-doigt-relais.<compte>.workers.dev`, donc `wss://au-doigt-relais.<compte>.workers.dev` pour le jeu. Un nom de domaine à soi est
   préférable : l'adresse est inscrite dans chaque application installée.
3. L'essayer : `node test/relais.test.mjs wss://…`
4. La mettre dans `js/en-ligne-config.js` (`RELAIS`), avec l'adresse publique du jeu (`PAGE_DU_JEU`) pour les liens
   d'invitation, puis publier le jeu. Si le jeu se joue aussi sur le web, ajouter son adresse à `ORIGINES` (`wrangler.toml`).

Le compte porte un nom et ce dépôt est public : l'adresse du relais en ligne n'y est pas écrite. Elle se pose dans la copie que
l'on met en ligne, juste avant.

### La page du jeu

`serveur/page` met le jeu entier sur le même compte, à côté du relais : de quoi essayer à deux téléphones sans passer par un
magasin d'applications. Les fichiers livrés ne coûtent rien. `jeu/.assetsignore` dit ce qui part (le jeu, sans ses essais ni ses
outils), `jeu/_headers` demande aux moteurs de recherche de l'ignorer.

    cd jeu/serveur/page && npx wrangler dev          # l'essaie ici

Pour la mettre en ligne, dans une copie du dépôt :

1. `js/en-ligne-config.js` : `RELAIS`, l'adresse du relais ;
2. `serveur/wrangler.toml` : l'adresse de la page dans `ORIGINES`, puis `npx wrangler deploy` depuis `serveur` ;
3. `npx wrangler deploy` depuis `serveur/page`.

À chaque mise à jour du jeu, hausser d'abord `CACHE` (`sw.js`), et `VUE_360` si des modèles ont changé : sans cela, les téléphones
gardent les anciens fichiers.

À savoir :

- **Les versions.** Deux joueurs doivent avoir exactement la même version des règles ; sinon le salon refuse, et le dit. À chaque
  mise à jour qui touche à l'équilibre, des amis ne peuvent pas jouer ensemble tant que l'un n'a pas mis à jour.
- **Redéployer coupe les connexions.** Les parties en cours reprennent seules, mais sautent une quinzaine de secondes de jeu.
  À faire à une heure creuse.
- **Le lien d'invitation** ouvre la page du jeu. Pour qu'il ouvre l'application, il faut un lien universel iOS (le domaine, un
  fichier `apple-app-site-association`, et l'extension `@capacitor/app`) : pas encore fait. Le code, lui, marche partout.
- **La confidentialité.** Le relais voit le nom choisi et l'adresse IP. Le jeu l'annonce dans « Confidentialité » dès qu'un
  relais est réglé ; la fiche de l'App Store est à mettre à jour en même temps.

## Ce que ça coûte

Mesuré : par joueur et par minute, 12 Ko reçus, 4 Ko envoyés en 56 messages. Un salon ne coûte que pendant qu'on y joue ; il
dort le reste du temps. Une partie de vingt minutes à deux : 150 Go-secondes, 1 400 écritures au plus, une centaine de requêtes.

| | Gratuit | Payant (5 $ par mois) |
|---|---|---|
| Parties de vingt minutes | environ 70 par jour | environ 2 600 par mois comprises |
| Au-delà | le relais refuse jusqu'au lendemain | environ 0,002 $ la partie |

(Tarifs de Cloudflare lus fin décembre 2026 ; les estimations sont des calculs, pas une facture.)

## Le jeu compétitif : le plan

Rien de ceci n'est construit. La première phase le prépare : le relais numérote tout, garde le journal de chaque partie, peut
le signer, et `serveur/rejouer.mjs` en recalcule le résultat sans croire personne.

1. **Savoir qui joue.** Game Center donne une identité signée par Apple, que le serveur vérifie (clé publique d'Apple,
   identifiant de l'application, date). Pas de compte à créer. Android aura besoin d'un équivalent.
2. **Trouver un adversaire.** Une file d'attente dans un objet à part, par format. On cherche au plus proche en niveau, en
   élargissant avec l'attente ; faute de monde, on propose de continuer à attendre ou de jouer contre l'ordinateur. À ouvrir
   quand il y aura assez de joueurs : une file vide fait plus de mal que pas de file.
3. **Classer.** Glicko-2 plutôt qu'Elo : il sait à quel point il est sûr d'un niveau, donc place vite un nouveau joueur. Une cote
   par format, des saisons, dix parties de placement. Seules les parties 1 contre 1 comptent d'abord.
4. **Arbitrer.** Le résultat annoncé compte tout de suite si les deux disent la même chose. Sinon — litige, divergence, un seul
   témoin, plainte, tirage au sort —, le serveur rejoue le dossier. Le rejeu de cinq minutes de jeu prend environ deux secondes :
   trop pour un Worker gratuit, à faire dans un petit serveur Node, à la demande.
5. **Punir les départs.** Une absence prolongée est déjà une défaite ; des absences répétées éloignent de la file.

**La limite connue de ce modèle.** Chaque appareil calcule toute la partie : il sait donc tout ce qui s'y passe. Un client modifié
ne peut ni se donner de l'or ni maquiller un résultat (l'empreinte et le rejeu le trahissent), mais il peut dévoiler la carte.
Tous les jeux de stratégie de ce type en sont là. Contre cela : ne classer que l'application des magasins, et chercher dans les
journaux les joueurs qui réagissent à ce qu'ils ne peuvent pas voir.

**Garder les dossiers.** Décommenter le rangement R2 dans `wrangler.toml` et régler `SECRET_DOSSIERS`. Ils portent les noms des
joueurs : changer alors la phrase de « Confidentialité » (elle dit que la partie s'efface) et leur donner une durée de vie.
