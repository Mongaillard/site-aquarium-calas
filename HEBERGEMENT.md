# Héberger le site hors Netlify (serveur Node ou Docker)

Le site et son API tournent sur n’importe quel hébergeur qui exécute **Node 22** ou une **image Docker**.
Les dossiers (demandes, devis, factures) sont enregistrés en fichiers JSON : il faut un **disque persistant**.

## Lancer

- Node : `npm ci && npm start` (construit le site puis démarre le serveur sur `PORT`, 8888 par défaut).
- Docker : `docker build -t linstant .` puis `docker run -p 8080:8080 -v linstant-donnees:/data --env-file .env linstant`.

## Variables d’environnement

| Variable | Rôle |
|---|---|
| `ADMIN_MOT_DE_PASSE` | mot de passe de l’espace de gestion (obligatoire) |
| `SECRET_SESSION` | longue chaîne aléatoire qui signe la session (obligatoire) |
| `RESEND_API_KEY` | clé Resend : sans elle, aucun e-mail ne part |
| `EMAIL_EXPEDITEUR` | expéditeur sur un domaine validé dans Resend, par exemple `L’INSTANT <devis@domaine.ch>` |
| `LINSTANT_DOSSIER_DONNEES` | dossier des données (`/data` dans l’image Docker) |
| `PORT` | port d’écoute |

Les notifications d’équipe partent aux adresses de `gestion.emailsEquipe` dans `src/_data/site.json`.

## Limites hors Netlify

- `/admin/contenu/` (modification du contenu sans code) repose sur l’identification GitHub de Netlify : il ne fonctionne pas ailleurs. Le contenu se modifie alors dans `src/_data/*.json`, puis on redéploie.
- Le site doit être servi en HTTPS : le cookie de session est marqué `Secure`.
