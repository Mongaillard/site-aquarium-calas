# Les calculs sur Kaggle (deux cartes T4, environ 30 heures gratuites par semaine)

Kaggle ne se pilote pas à la main comme Colab : on envoie un programme, il tourne tout seul jusqu'au bout, puis on rapporte ses fichiers.

- `calcul.py` : ce que fait la machine (dépôt, images chiffrées, TripoSG sur les deux cartes, recalage, peinture, loupe)
- deux étapes : `formes` (TripoSG), puis `atelier` (reprend ces formes et lance les travaux Blender de `../calcule.py`, un par carte)
- `lance.py` : l'envoie, le suit et rapporte les fichiers, directement depuis la session (bibliothèque `kaggle`, adresses `api.kaggle.com` et `www.kaggleusercontent.com`)
- la clé du compte est un secret réseau de l'environnement (Claude, « Network secrets », `api.kaggle.com`) : jamais dans le dépôt ni dans une commande ; `lance.py` envoie une fausse clé, remplacée en route
- le programme envoyé est privé ; la clé du paquet d'images y est mise au moment de l'envoi
