# App Store Connect : les réponses à donner

Tout ce que l'App Store demande en plus des textes (`fr.md`, `en.md`, `es.md`) et des captures (`captures/`).

## Informations générales

| Question | Réponse |
| --- | --- |
| Langue principale | Français |
| Identifiant (Bundle ID) | `fr.mongaillard.ruleofthumb` |
| Référence (SKU) | `ruleofthumb-ios` |
| Catégorie principale | Jeux › Stratégie |
| Catégorie secondaire | Jeux › Simulation |
| Prix | Gratuit, tous les pays |
| Achats intégrés | Aucun (les ventes sont fermées dans cette version) |
| Droits sur le contenu | « Oui, l'app contient du contenu de tiers et j'en ai les droits » : quelques images, sons et outils sous licence libre (liste dans `assets/SOURCES.md`, crédits dans le jeu, écran Confidentialité) |
| Chiffrement | Déjà déclaré dans l'app : aucune question à l'envoi |
| Adresse de confidentialité | <https://github.com/Mongaillard/site-aquarium-calas/blob/claude/adoring-mccarthy-5d17i2/jeu/magasin/fiche/confidentialite.md> (la page `confidentialite.md`, publique ; une fois la branche fusionnée, la même adresse avec `main`) |
| Adresse d'assistance | la même page : elle donne l'adresse où écrire |

## Confidentialité

« Collectez-vous des données avec cette app ? » : **Non, nous ne collectons pas de données.**
Le jeu ne se connecte à rien : tout reste sur l'iPhone.

## Classification d'âge

| Question | Réponse |
| --- | --- |
| Violence de dessin animé ou fantastique | **Fréquente** — des petits soldats se battent, tombent et s'effacent ; ni sang ni blessure |
| Violence réaliste, graphique ou sadique | Aucune |
| Armes à feu ou autres armes | **Peu fréquentes** — épées, lances et arcs du Moyen Âge, aucune arme à feu |
| Grossièretés, horreur, alcool, tabac, drogue, contenu sexuel, nudité, thèmes médicaux | Aucun |
| Jeux d'argent, jeux d'argent simulés, concours | Non |
| Coffres à butin (« loot boxes ») | **Non** — Apple parle des coffres *qu'on achète* ; ici ils se gagnent seulement en jouant. À changer le jour où des Couronnes se vendent |
| Navigation web libre, messagerie, contenu des joueurs, publicité | Non |
| Contrôle parental, vérification d'âge | Non |

Apple calcule l'âge à partir de ces réponses (sans doute 13+, à cause des combats fréquents).

## Notes pour l'examen (à coller, en anglais)

```
Rule of Thumb is a complete single-player real-time strategy game. It is fully native-packaged: all code, art, sound and music ship inside the app, and it never contacts a server. You can review it in airplane mode.

No account or login is needed. No ads, no tracking, no data collection. There are no in-app purchases in this version: chests and in-game currency are only earned by playing.

How to test in two minutes:
1. On the home screen, tap "Play". A game starts right away.
2. Tap a villager, then tap a tree: it goes and gathers wood. Tap the Town Center to train more villagers.
3. Tap the "360°" button on the right: the same game is now shown in full 3D. Drag with one finger to move, two fingers to turn and tilt. Tap "360°" again to return to the classic view.
4. Leave the app and come back: the game is paused and saved.

A spoken guided game ("Guide me", offered on the home screen at first launch) teaches everything step by step. The game speaks English, French and Spanish.
```

## Statut de commerçant (Union européenne)

App Store Connect › *Entreprise* : sans réponse, l'app n'est pas distribuée en Europe.
Tant que rien ne se vend, un particulier peut se déclarer **non-commerçant** ; à revoir le jour où les achats s'ouvrent.
