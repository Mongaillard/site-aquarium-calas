# Vue à 360° : la scène d'essai

Un village au bord de la mer en vraie 3D, pour juger d'une caméra qui tourne, s'incline et zoome librement. Le jeu
n'en dépend pas : c'est une page à part, rien n'est livré avec `jeu/`.

- Bâtiments, arbres et navires sont les modèles de l'atelier, allégés, leur lumière cuite dans une image
  (`scripts/maquette.py <nom> <taille> <échantillons> <cœurs>` → `sortie/maquettes/`).
- Les troupes restent des images plates tournées vers la caméra : les planches du jeu, seize directions, chaque vue se fondant dans la suivante quand on tourne.
- Rames immobiles ; ombres du sol cuites ; l'eau est calculée par la carte graphique.

| Fichier | Rôle |
|---|---|
| `index.html`, `scene.js`, `carte.json` | la page ; `carte.json` : la forme du rivage |
| `trois.js` | ce que la page prend de three.js 0.188 : `esbuild trois.js --bundle --minify --format=esm --outfile=trois.min.js` |
| `sol.mjs` | photographie le sol du jeu (il devient `sol.webp`) |
| `convertit.py <noms…>` | une maquette → `sortie/vue-360/m/<nom>.bin`, `.webp` et le registre `modeles.json` (`poids` : le total à charger, pour la barre d'attente) |
| `planches360.py <t/>` | la marche des quatre troupes, en neuf vues (de face à de dos), tirée des planches du jeu |
| `voir.mjs <sortie> <port> <L> <H> x,z,azimut,élévation,distance…` | photographie la page sous plusieurs angles |

Pour la refaire : copier `index.html`, `scene.js`, `carte.json`, `trois.min.js`, `sol.webp`, les planches de marche
(`t/`) et les maquettes converties (`m/`) dans `sortie/vue-360/`.
