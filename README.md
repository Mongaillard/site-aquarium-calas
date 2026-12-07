# L’INSTANT — site et espace de gestion

Site vitrine et commercial de **L’INSTANT Photobooth** (Genève et canton de Vaud), avec simulateur de devis, envoi automatique des devis, calendrier, facturation avec QR-facture suisse, et administration du contenu sans code.

## Ce que contient le projet

| Partie | Adresse | Rôle |
|---|---|---|
| Site public | `/` | Accueil à deux univers (Particulier / Entreprise), formules, décors, options, personnalisation, L’Instant, contact, FAQ, pages Genève et Vaud, mentions légales |
| Simulateur de devis | `/particuliers/devis/`, `/entreprises/devis/` | 4 étapes, estimation en direct, brouillon conservé, vérification de la date, envoi |
| Espace de gestion | `/admin/` | Tableau de bord, calendrier, demandes, fiche dossier, devis, factures, export CSV |
| Contenu du site | `/admin/contenu/` | Prix, formules, options, décors, textes, FAQ, équipe, avis, coordonnées, IBAN, activation des pages |

### Parcours d’une demande
1. Le client remplit le simulateur. Le prix est **recalculé côté serveur** avec les tarifs en vigueur.
2. Un dossier est créé avec un **devis numéroté** (`D-2026-0001`). Le PDF part **automatiquement** par e-mail au client (réglable), et l’équipe reçoit une notification.
3. Dans `/admin/`, l’équipe complète les montants « à confirmer » si besoin, renvoie le devis, puis passe le dossier en **Accepté** : la date est réservée dans le calendrier et sur le site.
4. Un clic sur **Transformer en facture** crée la facture (`F-2026-0001`) avec la section de paiement **QR-facture suisse**. Elle s’envoie au client en un clic, puis se marque **payée**.

## Technologie (et pourquoi)

- **Eleventy** génère des pages HTML statiques : rapides, bien référencées, sans base de données à maintenir pour le site.
- **Netlify** héberge le site, exécute les fonctions serveur (`netlify/functions`) et stocke les dossiers dans **Netlify Blobs**. Plan gratuit suffisant pour cette activité.
- **Decap CMS** (`/admin/contenu/`) modifie les fichiers `src/_data/*.json` : chaque enregistrement republie le site en 1 à 2 minutes.
- **Resend** envoie les e-mails (gratuit jusqu’à 3 000 e-mails par mois).
- **PDFKit + swissqrbill** génèrent devis et factures.
- Aucune police ni statistique chargée depuis Google : polices hébergées sur le site, mesure d’audience GoatCounter sans cookie (optionnelle), donc pas de bandeau cookies.

**Coûts récurrents estimés** : nom de domaine (déjà acquis) + 0 CHF d’hébergement et d’e-mails aux volumes actuels.

## Travailler en local

```bash
npm install
npm test        # 19 tests : calcul des prix, dossiers, numérotation, calendrier, facture, connexion
npm run dev     # http://localhost:8888 — administration : /admin/ (mot de passe « demo »)
```

En local, les dossiers sont stockés dans `.donnees/stockage/` et les e-mails (avec leurs PDF) sont écrits dans `.donnees/emails/` au lieu d’être envoyés.

## Mise en ligne sur Netlify

1. Sur netlify.com : **Add new site → Import from Git**, choisir ce dépôt. Les réglages de build sont lus dans `netlify.toml`.
2. **Site configuration → Environment variables** :

| Variable | Valeur |
|---|---|
| `ADMIN_MOT_DE_PASSE` | mot de passe de l’espace de gestion (long et unique) |
| `SECRET_SESSION` | une longue chaîne aléatoire |
| `RESEND_API_KEY` | clé API Resend (après validation du domaine dans Resend) |
| `EMAIL_EXPEDITEUR` | par exemple `L’INSTANT <devis@linstant-events.ch>` |

3. **Domain management** : brancher le domaine de L’INSTANT (HTTPS automatique).
4. Pour `/admin/contenu/` : **Site configuration → Access & security → OAuth → Install provider → GitHub**, puis donner accès au dépôt aux personnes qui modifient le contenu.
5. Dans `/admin/contenu/` → Réglages : passer **Mode démonstration** à non quand tout est fourni (les étiquettes jaunes disparaissent).

## Activer ou désactiver une prestation

Dans `/admin/contenu/` → Offres → Options : décocher **Disponible** retire l’option du site **et** du simulateur, et le serveur la refuse même si on tente de l’envoyer. Le vidéophone, les livres d’or et le mur floral sont prêts mais masqués, comme prévu au cahier des charges.

## Structure

```
src/_data/          contenus modifiables (prix, options, décors, FAQ, réglages)
src/_includes/      gabarits partagés (en-tête, héros, pages devis/contact/décors…)
src/particuliers/   pages de l’univers Particulier
src/entreprises/    pages de l’univers Entreprise
src/assets/js/      devis-calc.js (calcul des prix, partagé navigateur/serveur), devis.js, main.js
src/admin/          espace de gestion + Decap CMS (contenu/)
netlify/functions/  API : demande, contact, disponibilite, admin
netlify/lib/        stockage, dossiers, PDF, e-mails, authentification
tests/              tests automatisés
A_FOURNIR.md        liste de tout ce qui reste à fournir ou valider
```
