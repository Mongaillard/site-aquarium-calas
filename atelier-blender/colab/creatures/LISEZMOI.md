# Les sept créatures, sur une machine de Google Colab

`monte.sh` remonte toute la machine en une fois (dépôt, images chiffrées, TripoSG, Blender, file d'attente), puis les formes se calculent seules.
Les images de référence ne sont pas dans le dépôt : le paquet est chiffré, sa clé se donne dans `/content/cle` avant de lancer `monte.sh`.

- `formes.py` : calcule les formes de `/content/liste.txt`, l'une après l'autre ; chaque forme finie est aussi rangée dans `/content/garde/` sous un numéro (à rapatrier aussitôt : la machine peut être reprise à tout moment)
- `file.sh` et `trav.py` : la file d'attente des travaux (`/content/travaux`, journaux dans `/content/faits`)
- `f.sh <nom>` : recale et peint ; `l.sh <nom> <image>` : la tête à la loupe ; `v.sh <troupe> <gestes:vues> <nom> [zoom]` : un essai en pose
- `att.py` : attend des images et les empile dans `/content/gros.jpg` ; `apercu.py` : les formes brutes en gris
