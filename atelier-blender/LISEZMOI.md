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
| `scripts/climats.py <nom>`, puis `monte_climats.py` | les sols des cartes : sable ridé par le vent, toundra, neige, sable de plage… raccordés bord à bord, rangés dans `jeu/assets/climats/` |
| `scripts/climats_nature.py <k/n> [ech] [espèces]`, `decor_neige.py` | les arbres des cartes (cocotier, palmier, bananier, flamboyant, dattier, acacia, mélèze, bouleau, épicéa, sapins enneigés…) et les rochers sous la neige ; `rangees.py` range les pièces en ligne |
| `scripts/maquette.py arbre/<nom>-0\|1 512 18 1` | le même arbre pour la vue à 360°, à convertir ensuite (`vue-360/convertit.py`, qui en tire aussi la version vue de loin) |
| `scripts/monte.py` | range les images dans `jeu/assets/` et écrit la table du décor |
| `scripts/couleurs.py` | l'étalonnage commun : sols, arbres, bâtiments et troupes passent par lui au montage. Changer une couleur, c'est changer un réglage ici et remonter les images, sans refaire de rendu |
| `scripts/batis.py` | la boîte à outils des bâtiments : pierre de taille, arches, colonnes, tuiles, coupoles, étals, armes, jardins |
| `scripts/batiments.py <nom> [échantillons]` | un bâtiment, son ombre et le masque de ses couleurs d'équipe (le Centre-Ville et la caserne sont décrits là) ; `NET=1` débruite : 44 échantillons valent alors 192 |
| `scripts/atlantes.py` | les onze autres bâtiments des Atlantes, et le champ qui pousse |
| `scripts/port.py` | le port, dans ses huit sens : `batiments.py port` (pontons vers nous), `port-sud-est`, `port-est`… `port-sud-ouest` (et `solariens/port…`, en grès) ; le bord du quai tombe sur le rivage : le bâtiment à terre, les pontons dans l'eau |
| `scripts/solariens.py` | les treize bâtiments des Solariens et leur champ : `batiments.py solariens/<nom>` |
| `scripts/boreens_outils.py`, `boreens_bat.py`, `boreens_bat2.py`, `boreens_remparts.py` | les bâtiments des Boréens : `batiments.py boreens/<nom>` ; `boreens_bat.py` : centre-ville, maison, tour de guet, forge ; `boreens_bat2.py` : les dix autres, les champs, les chantiers (`chantier_b`), le décor commun (`finit` : sol gelé, neige et herbes, à la fin de chaque plan ; `salle_b` : une salle de bois entière ; armes, bêtes de l'enclos, traîneaux) ; `boreens_remparts.py` : les pièces du rempart, que `remparts.py boreen` appelle. `boreens_port.py` : le port, que `batiments.py boreens/port…` appelle dans ses huit sens (hangar ouvert sur l'eau et son drakkar, tour à feu, séchoirs à morue). Les outils : vieux bois au fil de la pièce (`madriers`, `troncs_`), moellons (`mur_pierre`, `pile_pierre`), bardeaux et tourbe (`toit_b`), entrelacs (`tresse`, `noeud`, `planche_sculptee`), tête de proue (`dragon`), bannières, bandes tissées (`bande_b`), fanion (`mat_b`) et boucliers du camp, neige posée (`neige_pan` sur un toit, `neige_fil` sur une poutre, `neige_ciel` sur tout le reste, à appeler en dernier) |
| `scripts/samourais_bat_outils.py`, `samourais_bat.py`, `samourais_bat2.py`, `samourais_port.py`, `samourais_remparts.py` | les bâtiments des Samouraïs : `batiments.py samourais/<nom>` ; `samourais_bat_outils.py` : toits de tuiles à bords relevés (`toit_s`, rangs en vrai relief, faîtage, poissons et griffes d’or), chaume (`chaume`), bardeaux, mur blanc, socle de pierre en pente, cloisons de papier, balcon, lanternes, cerisier, pont rouge, étoffes à la fleur d'or ; `samourais_bat.py` : château, chaumière, pagode à la cloche, forge ; `samourais_bat2.py` : les dix autres, la rizière en trois états, les chantiers ; `samourais_port.py` : le port dans ses huit sens ; `samourais_remparts.py` : le rempart, branché dans `remparts.py` |
| `scripts/ocelans_etoffes.py`, `ocelans_jaguars.py`, `ocelans_bat_outils.py`, `ocelans_bat.py`, `ocelans_bat2.py`, `ocelans_port.py`, `ocelans_remparts.py` | les bâtiments des Océlans : `batiments.py ocelans/<nom>` ; `ocelans_etoffes.py` peint les tentures (`broderies/oce-*.png`) ; `ocelans_jaguars.py <pose>` fige les jaguars de l'enclos ; `ocelans_bat_outils.py` : pierres taillées usées et moussues (`blocs_o`, `assises_o`, en un seul maillage), rouge qui s'écaille, palmes en rangs (`versant`, `aretier`, `faitage`), bambous et cordes, tentures à franges, braseros, plantes de la jungle ; `ocelans_bat.py` : temple sur sa pyramide (centre-ville), maison, tour à la conque, forge d'obsidienne ; `ocelans_bat2.py` : les dix autres, la milpa en trois états, les chantiers ; `ocelans_port.py` : le port dans ses huit sens ; `ocelans_remparts.py` : le rempart, branché dans `remparts.py` ; pour la vue à 360° (`maquette.py`), la boîte à outils passe d'elle-même en mode léger (`LEGER`) : pierres à six faces dont les joints et les arêtes usées sont peints, moins de lames mais plus larges (`GARDE`), rochers et cordes simplifiés |
| `branche_boreens.py`, puis `branche_morts.py` | un peuple nouveau entre dans le jeu une fois toutes ses images livrées : images, noms, couleurs, accueil, objectifs, hors-ligne, fiche App Store, essais. `essai` dit ce qui manque sans rien écrire ; `JEU=<copie>/ … quand-meme` l’essaie sur une copie du jeu |
| `scripts/remparts.py <peuple>`, puis `monte_remparts.py <peuple>` | murs, coudes, portail, tour de guet dans la ligne, chantiers et dégâts : toutes les pièces d'un peuple sur une seule planche (`assets/<peuple>/remparts.webp`) |
| … un nouveau peuple | il ajoute une entrée à `PEUPLES` (`remparts.py`) : `dossier`, `matieres` et sept pièces (`module`, `joint`, `tourelle`, `tour_porte`, `porte`, `vantail`, `tour`, décrites en tête du fichier) ; rien d'autre à toucher pour les images, `js/remparts-planche.js` s'écrit seul et les lignes de `js/sprites.js` s'affichent, à coller |
| `scripts/remparts360.py` | les mêmes pièces pour la vue à 360° : `maquette.py <dossier>/remparts 2048 24`, puis `convertit.py` et `allege.mjs` (voir `vue-360/`) |
| `scripts/modeles.py`, `vivant.py` | les personnages et les bêtes du jeu (`jeu/assets/modeles`) figés dans une pose, pour en faire des dromadaires ou des statues ; l'eau, les fontaines, le feu |
| `scripts/chevaux.py` | le cheval des cavaliers, sans son cavalier, figé pour les écuries : debout, qui boit, qui broute, cabré |
| `scripts/humain.py` | le corps des personnages (projet MakeHuman, domaine public) : proportions, squelette, peau, vêtements posés dessus |
| `scripts/tenues.py` | les tenues et les outils : villageois, milicien |
| `scripts/gestes.py`, `mouvements.py` | la pose d'un corps (pieds tenus au sol, mains fermées sur le manche) et tous les gestes, image par image |
| `scripts/troupe.py <nom> essai\|rendu` | une planche de contrôle, ou les images finales d'une troupe (reprend où il s'est arrêté) |
| `scripts/cheval_corps.py` | la forme du cheval : os, muscles et peau d'une seule pièce, sculptés par calcul à partir des mesures d'un vrai cheval |
| `scripts/allures.py` | son squelette et ses allures : pas, trot, galop ; chaque sabot reste posé le temps de son appui |
| `scripts/cheval.py` | le cheval fini : robes (bai, noir, gris pommelé), crinière, queue, yeux, sabots ferrés |
| `scripts/harnais.py` | selle, étriers, tapis, caparaçon, sangles, bride, rênes, chanfrein d'acier |
| `scripts/cavaliers.py`, `mouvements3.py` | l'éclaireur, le cavalier lourd, l'archer monté et leurs gestes en selle |
| `scripts/arbaletrier.py`, `mouvements4.py` | l'arbalétrier, son arbalète et ses gestes, rechargement compris |
| `scripts/troupes_ligues.py` | les tenues et les armes du pavoisier, du frondeur et du sapeur |
| `scripts/triton.py` | l'homme-poisson : tête sculptée par calcul, écailles, nageoires, trident |
| `scripts/pretresse.py` | la prêtresse : robe plissée qui suit les jambes, châle, cheveux longs, diadème |
| `scripts/mouvements5.py` | les gestes de ces cinq-là : mur de bouclier, fronde qui tourne, pioche à deux mains, trident, soin |
| `scripts/champion.py essai\|rendu` | la même chose pour le Champion, qui a son propre modèle (`perso2.py`) |
| `scripts/tenues.py`, `tenues2.py` | les matières (étoffe, cuir, bronze, acier, bois, peau) et les tenues des troupes |
| `scripts/mouvements.py`, `mouvements2.py` | leurs gestes, pose par pose ; `fab_mort.py` : la chute du Champion |
| `scripts/rendu_troupes.sh [noms]` | toutes les images définitives, quatre calculs à la fois |
| `scripts/ombres.py <nom>` | l'ombre au sol de chaque pose, dans les huit directions, calculée sur la vraie forme |
| `scripts/planches_troupes.py <nom>` puis `planches_ombres.py <nom>` | assemblent images et ombres dans `jeu/assets/troupes/`, sans perte ; bords fondus, étoffe du camp marquée par une opacité paire |
| `scripts/navires.py <nom> rendu\|reflet\|ombre` | la flotte : coque bordée virure par virure, voiles, rames, équipage (`equipage.py` le fige d'avance) ; `<nom>` : bateau-peche, trireme, grand-navire |
| `scripts/navires_boreens.py`, `coques_nor.py`, `equipage_nor.py` | la flotte des Boréens, mêmes commandes et mêmes gestes : `navires.py nor-barque`, `nor-drakkar`, `nor-grand-drakkar` (`navires_boreens.py` : le modèle, voile, avirons, tente, tour ; `coques_nor.py` : coque à clins, étraves sculptées, pavois). L'équipage est figé d'avance, un fichier par figure : `equipage_nor.py nor-guerrier rameur0=ramer@0,…` → `sortie/equipage/` (gestes en plus de ceux de la troupe : `ramer`, `barrer`, `haler` ; `equipage_nor.py voir <image> <noms…>` les montre). `leger` : les mêmes figures en peu de facettes pour la vue à 360°, fourrure en une enveloppe, chaque facette tournée vers le jour ; dégraisser avec `ECART` .003 pour les trois : au-delà, gilets et cheveux se percent |
| `colab/atelier.ipynb`, `colab/calcule.py`, `colab/travaux.txt` | les longs calculs sur une machine de Google Colab (carte graphique), un paquet par travail fini, reprise possible ; `scripts/carte.py` : `CARTE=1` fait calculer Cycles sur la carte |
| `scripts/planches_navires.py <nom>` puis `planches_ombres.py <nom>` | assemblent un navire : son reflet qui ondule, l'écume à la flottaison, à l'étrave, à la poupe et sous les rames ; `portraits_navires.py` en tire les portraits. `JEU=<dossier>` écrit ailleurs que dans le jeu. Pour aller plus vite : `ECH=10 NETTETE=BALANCED`, et `PAS=2` pour les vues à mi-chemin des deux grands (la planche n'en prend qu'une image sur deux) |
| `scripts/engins.py <belier\|catapulte> rendu\|ombre` | les engins de siège, pièce par pièce ; détruits, ils s'effondrent (`effondre`). Gestes dans `engins_gestes.py`, puis `planches_troupes.py` et `planches_ombres.py` comme une troupe |
| `scripts/hydre.py rendu\|ombre` | l'Hydre : un volume fondu remis en facettes à chaque pose, écailles et plastron par calcul, sept têtes sculptées une fois |
| `vue-360/` | les modèles de la vue à 360° du jeu (voir son LISEZMOI) ; `scripts/maquette.py` les cuit |
| `scripts/betes_corps.py <cerf\|biche\|cochon>`, `rendu_betes.sh` | le gibier et les cochons : le corps sculpté, puis toutes les images et leurs ombres ; ensuite `planches_troupes.py <nom>` et `planches_ombres.py <nom>` |
| `scripts/betes360.py <nom>` | la même bête en peu de facettes, avec son squelette et ses gestes, pour la vue à 360° |
| `scripts/icone.py <sortie.png> 1400` puis `icone_fond.py <sortie.png>` | l'icône de l'application, celles de la page et l'écran de lancement |
| `scripts/poissons.py`, `scripts/oiseaux.py`, puis `monte_poissons.py` | les poissons des bancs (maquereau, rouget) et les petits oiseaux du décor (moineau, hirondelle, mouette) : seize caps, battements de queue ou d'ailes |
| `scripts/porc.py`, `scripts/cervides.py` | la peau, la robe, les oreilles et le pelage brin à brin du cochon, du cerf et de la biche |
| `scripts/vue_mer.mjs` | photos et films d'une rive : pêche, bataille, naufrage |
| `scripts/portrait.py <nom>` | son buste pour le panneau de sélection |
| `scripts/troupes.mjs` | filme dans le jeu une scène de vie : tous les métiers et une mêlée |
| `anciens-modeles/` | les troupes d'origine refaites depuis, faites par l'auteur dans son Atelier 3D |
| `scripts/orques.py`, `orques2.py`, `montures_orques.py` ; `mages.py`, `mages2.py`, `cavaliers_mages.py`, `dragon.py` ; `soleil.py`, `soleil2.py`, `soleil_broderies.py`, `fauves*.py`, `engins_soleil.py` | les troupes des Gorvaks, des Astréens et des Solariens : corps, tenues, montures, créatures et engins ; leurs gestes sont dans `peuples_gestes.py`, `fauves_gestes.py` et `engins_peuples.py` |
| `scripts/rendu_peuples.sh <noms>`, puis `monte_peuples.sh <noms>` | toutes les images d'une troupe de ces trois peuples, puis ses ombres et ses planches rangées dans le jeu (reprennent là où elles s'étaient arrêtées) |
| `scripts/chantier.py` | les trois étapes d'un bâtiment en travaux |
| `scripts/monte_bat.py` | range les bâtiments dans `jeu/assets/` et donne leurs mesures pour `js/sprites.js` |
| `scripts/tout_nature.sh` | refait toute la nature, en qualité finale (cinq minutes sur quatre cœurs) |
| `scripts/planche_pieces.py`, `planche_sols.py`, `vue.mjs` | planches de contrôle, et photos du jeu à six endroits fixes |
| `scripts/os2.py`, `perso2.py`, `mouv.py`, `fab_*.py` | nouveau squelette du Champion et ses mouvements |
| `mouvements/` | mouvements calculés du Champion (marche, garde, attaque, coup reçu), et la chute des troupes |
| `scripts/cartes2.py`, `forge.py`, `tex/` | matières de l'armure |
| `scripts/atlas2.py`, `atl_tout.sh`, `planches.py` | rendu des 245 images du Champion, puis planches |
| `champion/` | les planches obtenues, et la version d'essai de `modele3d.js` qui les affiche |

**Le corps** : maillage de base de MakeHuman (CC0), lu dans `src/mpfb2` (paquet Python `anny`), à télécharger pour refaire une troupe.

Les mouvements viennent de la bibliothèque de capture de l'université Carnegie Mellon
(mocap.cs.cmu.edu, prises 104_02 et 02_09 pour la marche et l'attaque, 90_18 pour la chute) ; les fichiers d'origine ne sont pas recopiés ici,
seuls le sont les mouvements calculés pour notre squelette.

## Une troupe en vrai modèle 3D (la fiche qu'on fait tourner)

- `scripts/modele3d.py <nom> <dossier>` monte et pose la troupe, l'allège (ce que personne ne verra s'en va, les étoffes serrées sont réduites), déplie son patron et y cuit trois images : couleur, relief (dans le repère du modèle), matières (creux, rugosité, métal). La barbe et les fourrures restent des brins : quatre points, une teinte à la racine, une à la pointe. Réglages : `TEX=3072 ECH=2 POILS=50000 FILS=3`. La pose est gardée dans `<dossier>/pose.blend` : l'effacer si la troupe a changé. Trois à quatre minutes par troupe.
- `scripts/modele3d_monte.py <nom> <dossier> ../jeu/assets/tours 2048` serre le tout pour le téléphone ; le nom s'ajoute à `TOURS` (`jeu/js/tournette.js`). Le jeu le dessine par `jeu/js/troupe3d.js`.
- `scripts/tournette.py` en fait de vraies photos tout autour, au studio (une à deux minutes chacune), et `scripts/tournette_monte.py` les réunit : plus fines encore, elles ont servi de modèle à la lumière ; le jeu ne les prend pas.
- **Toutes les troupes en vraie 3D animée, pour la vue à 360° du jeu** : `scripts/serie360.py [nom…]` les fait l'une après l'autre (sans nom, toutes ; ce qui est fait n'est pas refait ; journal et image de contrôle dans `serie360/`). Pour chacune, `anime360.py` écrit `jeu/assets/vue360/<nom>.bin`, `<nom>-gestes.bin` et `<nom>.webp` : relevé de la troupe image par image (`releve360.py`, `creatures360.py` pour l'hydre et les dragons), peau du dehors (`coque360.py`), réduction (`reduit360.py`), accroche aux os (`attache360.py`), photo des couleurs (`cuisson360.py`). `compare360.py` la met à côté des planches du jeu, `regarde360.py` la relit comme le jeu.
- **Garder un personnage pour un autre jeu** : `scripts/conserve360.py <nom>` écrit `modeles/<nom>.glb` (forme, couleurs, relief, squelette, tous les gestes), qui s'ouvre dans Blender, Unity, Unreal ou Godot ; `verifie_glb.py` l'ouvre dans un Blender vide et le photographie. Ces fichiers ne sont pas versionnés ici (8 Mo pièce).
- **Tous les modèles du jeu en fichiers standard, d'un coup** : `scripts/glb_du_jeu.py troupes` (ou `decor`, ou des noms) relit `jeu/assets/vue360` et écrit `modeles/legers/<nom>.glb`, avec couleurs et gestes, une seconde pièce. Ce sont les versions légères du jeu ; `conserve360.py` fait la version fine, au vrai squelette.
- `scripts/mains_fines.py` creuse les mains (jointures, plis, ongles, tendons) des portraits, des affiches et de ces modèles.
