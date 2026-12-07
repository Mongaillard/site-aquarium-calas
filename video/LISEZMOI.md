# Film de présentation L’INSTANT

Film en motion design d’environ 1 min 26 s (1920 × 1080, 30 images/s) avec bande-son originale,
rendu image par image à partir de `scene.html`.

1. `npm run demo`, puis servir `_demo/` sur le port 8099 et la racine du dépôt sur le port 8100
   (par exemple `python3 -m http.server`).
2. `node video/captures.cjs` : captures du site et de l’administration dans `video/captures/`.
   Les images `pdf-*.png` et `qr.png` viennent d’un devis et d’une facture d’exemple rendus avec `pdftoppm`.
3. `python3 video/musique.py video/sortie/musique.wav` : bande-son (numpy et scipy).
4. `node video/rendu.cjs film 4` : rendu des images (4 navigateurs en parallèle).
5. `video/assembler.sh` : `video/sortie/linstant-film.mp4`.

Pour vérifier un moment précis : `node video/rendu.cjs apercu 12.5,40` ou ouvrir `scene.html?t=12.5`.
