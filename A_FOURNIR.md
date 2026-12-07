# À fournir ou à valider avant la mise en ligne

Tout ce qui manquait a été remplacé par un contenu provisoire, signalé sur le site par une **étiquette jaune en pointillés** (mode démonstration). Une fois tout fourni, désactiver le mode démonstration dans `/admin/contenu/` → Réglages.

## Identité et visuels
- [ ] **Photos haute définition** : les visuels actuels sont découpés et agrandis à partir des maquettes (`scripts/visuels/extraire.py`, liste dans `src/_data/visuels.json`) ; les remplacer par les vraies photos
- [ ] **Logo** en SVG ou PNG haute définition (le logo actuel est une composition typographique provisoire)
- [ ] **Photos du photobooth** en situation, univers clair (Particulier) et univers soirée (Entreprise) pour les bandeaux d’en-tête
- [ ] **Photo réelle de chaque décor** : ivoire, terracotta, olive, vieux rose, noir et or, marbre blanc, mur de roses, champagne pailleté, bleu nuit, bois naturel, béton (aperçus de couleur en attendant)
- [ ] Photos des options et de la personnalisation (accessoires, hôte, impressions, écran d’accueil, cadre photo, habillage…)
- [ ] Portraits de l’équipe et **prénom de la sœur**
- [ ] Photos d’événements réels pour la page L’Instant

## Contenus commerciaux
- [ ] **Prix définitifs** : trois versions existent — maquettes 649 / 849, cahier des charges 669 / 869 (utilisés), Excel 689 / 889
- [ ] Contenu exact de chaque formule : durée, politique d’impression, inclus / non inclus
- [ ] Tarif horaire de l’hôte (70 CHF/h, à confirmer)
- [ ] **Règle du supplément kilométrique** au-delà de 20 km (provisoire : 1.50 CHF/km, distance aller)
- [ ] Réponses de la FAQ (espace, électricité, délais, casse, annulation, photos)
- [ ] **Avis clients** réels, avec accord des clients (section masquée tant qu’il n’y en a pas : aucun avis n’a été inventé)
- [ ] Texte de présentation de L’Instant (relecture)

## Coordonnées et légal
- [ ] **Vrai numéro de téléphone** (actuellement +41 78 000 00 00)
- [ ] Liens Facebook et LinkedIn
- [ ] Forme juridique, responsable, adresse professionnelle, numéro IDE, statut AVS (mentions légales)
- [ ] **Conditions générales** (rubriques préparées sur la page)
- [ ] Relecture de la politique de confidentialité (durées de conservation)
- [ ] **Adresse et IBAN** pour les factures (IBAN de démonstration actuellement)

## Comptes techniques
- [ ] Compte Netlify (au nom de L’INSTANT) et variables d’environnement (voir README)
- [ ] Compte Resend + validation du domaine pour l’envoi des e-mails
- [ ] Optionnel : compte GoatCounter pour les statistiques sans cookie
- [ ] Fiche Google Business Profile et Google Search Console (sitemap : `/sitemap.xml`)
