# Atelier Blender

Les images du jeu refaites en 3D, avec une seule caméra et une seule lumière. Rien ici n'est chargé
par le jeu : on y fabrique les images, puis on les dépose dans `jeu/assets/`.

**Outils** : Blender sous forme de module Python, sans fenêtre.

    python3.13 -m venv venv && venv/bin/pip install bpy==5.3.1 numpy scipy pillow
    PY=venv/bin/python

| Dossier ou fichier | Contenu |
|---|---|
| `scene-de-style.webp` | l'image de référence du style, validée le 26 décembre 2026 |
| `scripts/pieces.py` | matières et éléments communs : pierre, tuiles, bois, arbres, rochers, murs, maisons, champs |
| `scripts/scene.py` | monte la scène de référence |
| `scripts/fige.py` | fige un personnage du jeu dans une pose, pour la scène |
| `scripts/studio.py` | la caméra et la lumière communes à toutes les images du jeu |
| `scripts/sols.py` | les cinq nappes de sol, raccordées bord à bord |
| `scripts/nature.py` | les arbres, le décor, les baies et l'or, une image par pièce avec son ombre |
| `scripts/monte.py` | range les images dans `jeu/assets/` et écrit la table du décor |
| `scripts/batis.py` | la boîte à outils des bâtiments : pierre de taille, arches, colonnes, tuiles, coupoles, étals, armes, jardins |
| `scripts/batiments.py <nom>` | un bâtiment, son ombre et le masque de ses couleurs d'équipe (le Centre-Ville et la caserne sont décrits là) |
| `scripts/atlantes.py` | les onze autres bâtiments des Atlantes, et le champ qui pousse |
| `scripts/solariens.py` | les treize bâtiments des Solariens et leur champ : `batiments.py solariens/<nom>` |
| `scripts/modeles.py`, `vivant.py` | les personnages et les bêtes du jeu (`jeu/assets/modeles`) figés dans une pose, pour en faire des chevaux, des dromadaires ou des statues ; l'eau, les fontaines, le feu |
| `scripts/chantier.py` | les trois étapes d'un bâtiment en travaux |
| `scripts/monte_bat.py` | range les bâtiments dans `jeu/assets/` et donne leurs mesures pour `js/sprites.js` |
| `scripts/tout_nature.sh` | refait toute la nature, en qualité finale (cinq minutes sur quatre cœurs) |
| `scripts/planche_pieces.py`, `planche_sols.py`, `vue.mjs` | planches de contrôle, et photos du jeu à six endroits fixes |
| `scripts/os2.py`, `perso2.py`, `mouv.py`, `fab_*.py` | nouveau squelette du Champion et ses mouvements |
| `mouvements/` | mouvements calculés du Champion (marche, garde, attaque, coup reçu) |
| `scripts/cartes2.py`, `forge.py`, `tex/` | matières de l'armure |
| `scripts/atlas2.py`, `atl_tout.sh`, `planches.py` | rendu des 245 images du Champion, puis planches |
| `champion/` | les planches obtenues, et la version d'essai de `modele3d.js` qui les affiche |

**À refaire sur le Champion** : la mort (encore l'ancienne animation) et l'angle de vue commun.

Les mouvements viennent de la bibliothèque de capture de l'université Carnegie Mellon
(mocap.cs.cmu.edu, prises 104_02 et 02_09 pour la marche et l'attaque) ; les fichiers d'origine ne sont pas recopiés ici,
seuls le sont les mouvements calculés pour notre squelette.
