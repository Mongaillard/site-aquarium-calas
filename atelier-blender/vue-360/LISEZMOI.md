# Vue à 360° : les modèles du jeu

Prépare ce que montre la vue à 360° du jeu (`jeu/js/vue360.js`, voir « Les deux vues » dans `jeu/README.md`) :
bâtiments, chantiers, navires, arbres, or et baies de l'atelier, allégés, leur lumière cuite dans une image.

```bash
cd atelier-blender
# 1. cuire (bpy) : sortie/maquettes/<nom>.npz, .png et -ombre.png. La liste : « nom texture échantillons » par ligne.
PY=python3 FILS=2 scripts/maquettes_tout.sh liste.txt          # REFAIRE=1 : refait celles qui existent
# 2. convertir : jeu/assets/vue360/<nom>.bin, .webp, -ombre.webp et le registre modeles.json
cd vue-360
DOSSIER=../../jeu/assets/vue360 MAXI=1536 python3 convertit.py centre-ville caserne …   # petits bâtiments, navires : 1024 ; arbres, or, baies : 512
# 3. alléger : une seconde liste de facettes par modèle, deux à trois fois plus courte, pour le lointain
npm i meshoptimizer && node allege.mjs ../../jeu/assets/vue360
```

Puis changer le numéro de `VUE_360` dans `jeu/sw.js` (les téléphones gardent les modèles déjà reçus), et lancer
`node jeu/test/tour.test.js`.

- **Noms** : ceux des images du jeu ; `solariens/…`, `arbre/<essence>-0|1`, `navire/…`, `filon/or-0|1`, `filon/baies-0|1`.
- **Remparts** (`remparts`, `solariens/remparts`, `<dossier>/remparts` pour un nouveau peuple ; `MAXI=2048`) : un seul modèle porte toutes les pièces,
  chacune une plage de facettes (`pieces`, `loins` dans `modeles.json`) que le jeu répète le long de la ligne ; `gonds` dit où tournent les battants.
- **Navires** (`navire/<nom>`, image de 2048 réduite à 1024) : l'équipage passe par `navires_boreens.leger`, qui ôte cordons, clous et doublures, et remplace chapeaux et paniers tressés par une enveloppe ;
  puis `degraisse.mjs`, sinon une jonque pèse cent mille facettes. Chaque palme d'un abri, chaque plume d'une proue se retourne vers le ciel avant la cuisson.
  Les planches de la coque (`navires.virures`, `navires.dedans`) sortent déjà du bon côté et portent la marque `endroit` : sans elle, le tri selon la lumière en retourne une, qui se cuit noire. À regarder sous tous les angles, les deux flancs et l'arrière.
- **Toiles** (stores, bannières) : une seule face, cuite du côté le mieux éclairé.
- **Images** : le vide entre les morceaux est rempli des couleurs voisines ; noir, il baverait sur les murs vus de loin.
- **Allègement** : `ECART` borne la perte à moins d'un point d'écran ; plus grand, les dalles, les cyprès puis les coupoles
  s'en vont. Les pièces minces qui disparaîtraient quand même (palmes, feuilles) sont rendues entières

| Fichier | Rôle |
|---|---|
| `convertit.py <noms…>` | une maquette → `<nom>.bin` (sommets et facettes par écarts, relus par `jeu/js/modele360.js`), son image, son ombre rognée, sa ligne dans `modeles.json` ; `QUALITE`, `POIDS` (Ko de l’image, au plus), `PALETTE=1` (les couleurs des feuilles à part : un buisson reste vert dans une image serrée), `PAILLE=.5` (la moitié des brins d’un chaume) |
| `degraisse.mjs <dossier> <noms…>` | un modèle trop lourd perd les facettes qu’on ne voit pas : `ECART` (mètres), `MENU` (les objets plus petits s’en vont), `ROC` (l’écart permis aux seules pierres ; remparts des Samouraïs : `SEUIL=60 PART=.1 MENU=.10 ECART=.010 ROC=.040`, puis `ECART=.0042 allege.mjs` ; les huit plus gros bâtiments des Océlans : `ECART=.009`, un quart de facettes en moins sans rien qui se voie) |
| `allege.mjs <dossier> [noms…]` | la version de loin, ajoutée au même fichier ; une bête ou une troupe garde ses os, et une troupe ses pointes (lance, crosse) : elle ne pèse plus que 1000 à 1700 facettes |
| `trois.js` | ce que le jeu prend de three.js 0.188 : `esbuild trois.js --bundle --minify --format=esm --outfile=../../jeu/js/vendor/trois-vue.min.js` |
| `trois-fiche.js` | ce que la troupe en vrai modèle 3D (`jeu/js/troupe3d.js`) prend de three.js 0.180 : `esbuild trois-fiche.js --bundle --minify --format=esm --outfile=../../jeu/js/vendor/trois-fiche.min.js` |

## La scène d'essai

`index.html`, `scene.js`, `carte.json`, `sol.mjs`, `planches360.py`, `voir.mjs` : le village au bord de la mer qui a
servi à juger de la caméra avant de la mettre dans le jeu. Elle lit l'ancien format des modèles : pour la refaire,
reprendre ce dossier tel qu'il était au commit `20ffee8`.
