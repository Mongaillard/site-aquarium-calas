# App Store Connect : les réponses à donner

Tout ce que l'App Store demande en plus des textes (`fr.md`, `en.md`, `es.md`) et des captures (`captures/`).
`outils/ios/fiche-appstore.mjs` remplit ce qui porte ✓ ; le reste ne se donne qu'à la main.

## Informations générales

| Question | Réponse |
| --- | --- |
| Langue principale ✓ | Anglais (États-Unis) : c'est la page que voit tout pays sans page à lui (Allemagne, Italie, Brésil, Japon…). La France voit la page française |
| Identifiant (Bundle ID) | `fr.mongaillard.ruleofthumb` |
| Référence (SKU) | `ruleofthumb-ios` |
| Catégorie ✓ | Jeux › Stratégie, Simulation |
| Prix ✓ | Gratuit |
| Pays ✓ | Tous, sauf la **Chine continentale** (numéro d'approbation exigé pour un jeu à achats intégrés) et le **Vietnam** (licence exigée pour tout jeu) |
| Achats intégrés ✓ | Six : cinq lots de Couronnes (0,99 € à 49,99 €) et l'offre de bienvenue (2,99 €) — `outils/ios/achats/produits.mjs` |
| Mise en vente ✓ | À la main : une fois l'app acceptée, c'est vous qui touchez « Mettre en vente » |
| Droits sur le contenu ✓ | « Oui, l'app contient du contenu de tiers et j'en ai les droits » : quelques images, sons et outils sous licence libre (liste dans `assets/SOURCES.md`, crédits dans le jeu, écran Confidentialité) |
| Chiffrement | Déjà déclaré dans l'app : aucune question à l'envoi |
| Adresse de confidentialité | <https://github.com/Mongaillard/site-aquarium-calas/blob/claude/adoring-mccarthy-5d17i2/jeu/magasin/fiche/confidentialite.md> (la page `confidentialite.md`, publique ; une fois la branche fusionnée, la même adresse avec `main`) |
| Adresse d'assistance | la même page : elle donne l'adresse où écrire |

## Confidentialité

« Collectez-vous des données avec cette app ? » : **Non, nous ne collectons pas de données.**
Le jeu ne se connecte à rien : tout reste sur l'iPhone. Les achats n'y changent rien : ils passent par l'App Store, et le jeu
n'en envoie rien nulle part.

## Classification d'âge ✓

| Question | Réponse |
| --- | --- |
| Violence de dessin animé ou fantastique | **Fréquente** — des petits soldats se battent, tombent et s'effacent ; ni sang ni blessure |
| Violence réaliste, graphique ou sadique | Aucune |
| Armes à feu ou autres armes | **Peu fréquentes** — épées, lances et arcs du Moyen Âge, aucune arme à feu |
| Horreur ou épouvante | **Peu fréquente** — un des six peuples est une armée de squelettes et de spectres, sans sang ni blessure |
| Grossièretés, alcool, tabac, drogue, contenu sexuel, nudité, thèmes médicaux | Aucun |
| Jeux d'argent, jeux d'argent simulés, concours | Non |
| Coffres à butin (« loot boxes ») | **Non** — Apple parle de contenants qu'on achète et dont le contenu est **tiré au hasard**. Ici, les coffres au hasard se gagnent seulement en jouant. Les « coffres du jour », qui s'ouvrent avec des Couronnes, montrent **tout leur contenu avant l'achat** et donnent exactement cela ; un de chaque par jour, sans nouveau tirage (`test/coffres-du-jour.test.js` le vérifie). Le Passe de saison n'en contient aucun. **Si un jour un coffre se vend sans montrer son contenu, cette réponse devient « Oui »** : 18+ au Brésil, un âge plus haut en Australie, et les chances à afficher avant l'achat (règle 3.1.1) |
| Navigation web libre, messagerie, contenu des joueurs, publicité | Non |
| Contrôle parental, vérification d'âge | Non |

Apple calcule l'âge à partir de ces réponses (sans doute 13+, à cause des combats fréquents).

## Notes pour l'examen, en anglais ✓

```
Rule of Thumb is a complete single-player real-time strategy game. It is fully native-packaged: all code, art, sound and music ship inside the app, and it never contacts a server. You can review it in airplane mode.

No account or login is needed. No ads, no tracking, no data collection.

How to test in two minutes:
1. On the home screen, tap "Play". A game starts right away.
2. Tap a villager, then tap a tree: it goes and gathers wood. Tap the Town Center to train more villagers.
3. Tap the "360°" button on the right: the same game is now shown in full 3D. Drag with one finger to move, two fingers to turn and tilt. Tap "360°" again to return to the classic view.
4. Leave the app and come back: the game is paused and saved.

In-app purchases (six products, StoreKit 2):
- Home screen > "Shop" > "Crowns": five packs of Crowns, the game's currency (consumable). Crowns never expire. They unlock a troop sooner, cosmetics and the Season Pass, whose full content is listed before purchase.
- Home screen > "Shop" > "Current offers": the Welcome Offer (non-consumable, one time). It appears after a first ranked game - a 5-minute Skirmish is enough, won or lost - and stays for 3 days.
- "Restore my purchases" is at the end of the "Crowns" section.
Nothing random is ever sold. Chests with random contents are only earned by playing. "Today's chests" (Home screen > "Chests" or "Shop") are opened with Crowns and show you exactly what they contain before purchase: the player receives precisely the items displayed, one chest of each kind per day, with no re-roll. The Season Pass contains no chest.

A spoken guided game ("Guide me", offered on the home screen at first launch) teaches everything step by step. The game speaks English, French and Spanish.
```

## Statut de commerçant (Union européenne)

App Store Connect › *Entreprise* : **commerçant** (« trader »), puisque le jeu vend. Sans réponse, pas de vente en Europe.
Apple vérifie puis **affiche sur la fiche** une adresse, un téléphone et un courriel : prendre une adresse que vous acceptez
de rendre publique (une boîte postale ou une domiciliation conviennent) et, si possible, un numéro et un courriel réservés au jeu.
