# Les sept créatures : comment elles sont faites

Chaque peuple a la sienne, à la place du Mercenaire atlante (qui reste aux Atlantes) :
crocodile (Solariens), crapaud (Gorvaks), hibou (Astréens), morse (Nordiques), épouvantail (Sans-Repos),
kappa (Kazéens), chauve-souris (Océlans). Les règles du jeu ne changent pas : c'est toujours la troupe `triton`.

## Ce que l'on veut
- Le modèle doit ressembler à l'image de référence, **tête comprise** : on juge à la loupe, à la même échelle, l'un à côté de l'autre.
- Les défenses, cornes, aigrettes, oreilles sont droites, pleines et symétriques si l'image les montre ainsi.
- La main tient l'arme ; rien ne flotte ; l'étoffe pend, elle ne se tord pas ; la couleur du camp se voit.

## La chaîne
1. Les images (face, profil, dos, arme) sont détourées, sur fond blanc. Elles ne vont **jamais** dans le dépôt, qui est public ; les modèles peints non plus.
2. `creature_tete.py <nom>` découpe la tête seule. Une tête calculée avec le corps entier n'a que quelques pixels : elle sort molle et de travers. Calculée à part, elle est nette.
3. Les formes brutes sont calculées sur la machine Google Colab (corps entier, puis tête).
4. `creature_forme.py <nom>` pose ces formes au pixel près sur les vues, greffe la tête, et peint le tout avec les images.
5. `creature_loupe.py <nom> <image>` : la tête en grand, sous cinq angles, à côté de la planche. À regarder avant toute chose.
6. `creatures.py` lui donne un squelette, des mains qui serrent et son arme ; `peuples_gestes.py` ses gestes.
7. `troupe.py`, `portrait.py` et les outils de la vue à 360° en tirent les images et le modèle du jeu, comme pour les autres troupes.
8. `branche_creatures.py essai`, puis `branche_creatures.py`, les met dans le jeu.

## Ce qui a coûté du temps
- Un genou mesuré un peu plié vers l'arrière au repos retourne toute la jambe, et la robe avec : les genoux sont redressés vers l'avant.
- Un pan d'étoffe plat a trop peu de points pour garder son dessin : il en reçoit avant la peinture.
- Une queue ou un dos inventés par le calcul faussent le cadrage de côté : on les coupe d'abord (`seuil`), on recadre ensuite.
- Deux vues qui peignent le même endroit le dédoublent : sur la tête, c'est la vue la plus en face qui l'emporte.
