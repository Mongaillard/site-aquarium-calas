# Illustrations

| Fichier | Contenu | Origine |
| --- | --- | --- |
| `portrait-milicien.webp`, `portrait-villageois.webp`, `portrait-lancier.webp`, `portrait-champion.webp`, `portrait-cavalier.webp`, `portrait-eclaireur.webp`, `portrait-archer-monte.webp`, `portrait-arbaletrier.webp`, `portrait-pavoisier.webp`, `portrait-frondeur.webp`, `portrait-sapeur.webp`, `portrait-triton.webp`, `portrait-pretresse.webp` | Bustes des troupes refaites dans Blender, 90×108 | Leurs modèles, rendus par `atelier-blender/scripts/portrait.py` |
| `decor.webp` | Le **décor de la carte** : 75 pièces — amas de rochers, rochers, roseaux, touffes sèches, pampas, touffes d'herbe, buissons, buissons fleuris, fougères, couvre-sol, agaves, nénuphars, fleurs en quatre couleurs, galets — de tailles diverses dans un atlas à 2×, ombre comprise, table dans `js/decor-pieces.js` | Modelé et rendu dans l’atelier Blender du dépôt (`atelier-blender/`) |
| `centre-ville.webp` | Le **Centre-Ville** : palais à grande coupole de tuiles bleues, portique, clocher, marché, fontaine et cascades, 659×457 avec son ombre, trois pixels par pixel monde | Modélisé et rendu dans Blender par `atelier-blender/scripts/batiments.py` ; statues et triton de la fontaine : les modèles du jeu, figés (`modeles.py`) |
| `caserne.webp` | La **caserne** : enceinte crénelée, châtelet gardé de deux hoplites de pierre, trois tours à coupole, cour d’entraînement, 644×528 avec son ombre | Modélisée et rendue dans Blender par `atelier-blender/scripts/batiments.py` |
| `chantier-grand.webp`, `chantier-petit.webp` | Le **chantier** des bâtiments 3×3 et 2×2 des Atlantes (celui des Solariens est dans `solariens/`) : fondations, murs et échafaudages, charpente (trois cases de 526×382 et de 374×270) | Modélisé et rendu dans Blender par `atelier-blender/scripts/chantier.py` |
| `sol-eau.webp` | La **nappe d'eau**, 1024×1024, raccordée bord à bord | Modelé et rendu dans l’atelier Blender du dépôt (`atelier-blender/`) |
| `sol-herbe.webp`, `sol-herbe-sombre.webp`, `sol-terre.webp`, `sol-sable.webp` | Les quatre **nappes de sol** : l'herbe en 1024×1024, les trois autres en 768×768, raccordées bord à bord | Modelé et rendu dans l’atelier Blender du dépôt (`atelier-blender/`) |
| `arbres.webp` | Six **arbres** (cyprès, sapin, olivier, pin parasol, saule, chêne) en deux silhouettes, 266×275 par case, ombre comprise | Modelé et rendu dans l’atelier Blender du dépôt (`atelier-blender/`) |
| `baies.webp` | Le **buisson à baies** rouges et bleues, quatre pieds différents, 94×75 par case | Modelé et rendu dans l’atelier Blender du dépôt (`atelier-blender/`) |
| `or.webp` | Le **gisement d'or** : roche brune veinée d'or et pépites, quatre amas, 106×62 par case | Modelé et rendu dans l’atelier Blender du dépôt (`atelier-blender/`) |
| `maison.webp` | La **maison** : murs de pierre, toit de tuiles bleues à lucarnes, étal sur le flanc, puits et jardinet (2×2) | Modélisé et rendu dans Blender par `atelier-blender/scripts/atlantes.py` ; chevaux, armures et statues : les modèles du jeu, figés (`modeles.py`) |
| `archerie.webp`, `ecurie.webp`, `atelier-siege.webp`, `forge.webp` | Les quatre autres bâtiments **3×3** : pas de tir et cibles, box et enclos aux chevaux, cheval cabré doré, onagre devant sa halle, foyer ouvert sous la haute cheminée | Modélisé et rendu dans Blender par `atelier-blender/scripts/atlantes.py` ; chevaux : `chevaux.py` ; armures et statues : les modèles du jeu, figés (`modeles.py`) |
| `moulin.webp`, `camp-bucherons.webp`, `camp-mineurs.webp`, `ferme.webp`, `tour-guet.webp` | Les cinq autres bâtiments **2×2** : ailes entoilées, halle et troncs, butte rocheuse et wagonnet d'or, champ clos de blé, de choux et de citrouilles, tour crénelée à belvédère | Modélisé et rendu dans Blender par `atelier-blender/scripts/atlantes.py` ; chevaux, armures et statues : les modèles du jeu, figés (`modeles.py`) |
| `champ.webp` | Le **champ** d'une ferme atlante qui se bâtit : labours, jeunes pousses, blé en herbe (trois cases côte à côte) | Modélisé et rendu dans Blender par `atelier-blender/scripts/atlantes.py` ; chevaux, armures et statues : les modèles du jeu, figés (`modeles.py`) |
| `temple.webp` | Le **Temple de l'Hydre** (3×3, Âge des Châteaux) : temple grec à colonnade et fronton au coquillage, hydre de bronze à sept têtes qui crache dans son bassin, vasques à flamme cyan | Modélisé et rendu dans Blender par `atelier-blender/scripts/atlantes.py` ; chevaux, armures et statues : les modèles du jeu, figés (`modeles.py`) |
| `troupes/milicien.json`, `troupes/milicien-*.webp` | Le **milicien** : casque d'acier à nasal cerclé d'or et cimier bleu, cotte de mailles, surcot bleu roi au trident d'or, bouclier rond ; cinq animations (marche, garde, attaque à l'épée, coup reçu, mort), cinq directions chacune, au même angle de vue que les bâtiments | Modélisé, animé et rendu dans Blender (`atelier-blender/scripts/troupe.py`) ; corps du projet MakeHuman (domaine public, CC0) ; marche et chute mesurées sur la bibliothèque de capture de l'université Carnegie Mellon (mocap.cs.cmu.edu). Le chevalier d'origine, fait par l'auteur du dépôt dans son Atelier 3D, est gardé dans `atelier-blender/anciens-modeles/` |
| `troupes/*-ombre.webp` | Les **ombres portées au sol** des troupes refaites dans l'atelier : une par image de chaque geste et par direction (huit : le soleil ne tourne pas), à la forme exacte du corps, des étoffes et de l'arme | Calculées par `atelier-blender/scripts/ombres.py` sous le soleil des bâtiments |
| `troupes/triton.json`, `troupes/triton-*.webp` | L'**homme-poisson atlante** (unité « Atlante ») : peau d'écailles vertes au ventre clair, tête sculptée par calcul (gueule à crocs, yeux d'ambre), crête, oreilles, dos, bras et mollets à nageoires bleues, gorgerin et épaulières-coquilles d'or, trident d'acier ; cinq animations | Comme le milicien. L'ancien (`atlante.json`), fait dans l'Atelier 3D de l'auteur, est gardé dans `atelier-blender/anciens-modeles/` |
| `troupes/orc-*.json`, `troupes/orc-*.webp` (seize troupes) | Les **troupes des Gorvaks** : gobelin, cogneur, embrocheur, chasseur, perforeur, artificier, caillasseur, chamane, gros bouclier, briseur, pisteur et chevaucheur sur loup géant, cavalier sur sanglier, Troll, char d'os et lance-rocs | Modélisées, animées et rendues dans Blender (`atelier-blender/scripts/orques.py`, `orques2.py`, `montures_orques.py`, `engins_peuples.py`) ; corps du projet MakeHuman (domaine public, CC0), montures et créatures modelées par le code de l'atelier. Têtes sculptées et peintes d'après des images de référence générées par l'auteur du dépôt (`visages.py`) |
| `troupes/mage-*.json`, `troupes/mage-*.webp` (seize troupes) | Les **troupes des Astréens** : novice, garde runique, hallebardier, mage, arcaniste, apprenti, alchimiste, guérisseuse, égide, golem, messagère, archer monté, chevalier à la licorne, Dragon, bélier et canon à cristal | Comme celles des Gorvaks (`mages.py`, `mages2.py`, `cavaliers_mages.py`, `dragon.py`, `engins_peuples.py`) |
| `portrait-orc-*.webp`, `portrait-mage-*.webp` (trente-deux) | Leurs portraits, 90×108 | Rendus de leurs modèles (`portraits_peuples.py`, `portraits_navires.py`) |
| `troupes/archer.json`, `troupes/archer-*.webp` | L'**archer** : capuche et tunique bleu roi galonnées d'or, col turquoise, pantalon blanc, bottes et brassards de cuir, carquois dans le dos ; cinq animations. Au tir, il prend une flèche dans le carquois, l'encoche et bande l'arc, dont les branches plient ; elle part à 0,95 s (`lacher`) | Comme le milicien. L'ancien, fait dans l'Atelier 3D de l'auteur, est gardé dans `atelier-blender/anciens-modeles/` |
| `troupes/lancier.json`, `troupes/lancier-*.webp` | Le **lancier** : hoplite à casque corinthien et haut cimier bleu, cuirasse d'écailles de bronze, lanières de cuir cloutées, jambières, courte cape ; cinq animations (marche et garde la lance droite, coup porté à deux mains, coup reçu, mort) | Comme le milicien. L'ancien, fait dans l'Atelier 3D de l'auteur, est gardé dans `atelier-blender/anciens-modeles/` |
| `troupes/cavalier.json`, `troupes/cavalier-*.webp` | Le **Cavalier lourd** : chevalier en armure de plates, armet à visière et panache bleu, cotte de mailles, sur un cheval noir au caparaçon bleu semé de losanges d'or et au chanfrein d'acier ; cinq animations (trot, repos, coup d'épée du haut de la selle, coup reçu, chute du cheval et de l'homme) | Comme le milicien ; cheval modelé, ferré, harnaché et animé dans l'atelier (`cheval_corps.py`, `cheval.py`, `allures.py`, `harnais.py`). L'ancien, fait dans l'Atelier 3D de l'auteur, est gardé dans `atelier-blender/anciens-modeles/` |
| `troupes/pretresse.json`, `troupes/pretresse-*.webp` | La **Prêtresse** (unité de soin du Temple) : robe blanche à fins plis, long châle bleu galonné d'or, ceinture, collier et bracelets d'or et de turquoise, diadème sur de longs cheveux noirs, bâton-trident à gemme ; cinq animations, dont le geste du soin (bâton et main levés, puis la paume tendue) | Comme le milicien. L'ancien, fait dans l'Atelier 3D de l'auteur, est gardé dans `atelier-blender/anciens-modeles/` |
| `troupes/eclaireur.json`, `troupes/eclaireur-*.webp` | L'**Éclaireur** : cavalier léger tête nue sous son bandeau, cuirasse de cuir, cape bleue au vent, lance à flamme, sur un cheval bai à liste blanche, couverture roulée derrière la selle ; cinq animations (galop, repos, coup de lance, coup reçu, mort) | Comme le milicien ; cheval modelé, ferré, harnaché et animé dans l'atelier (`cheval_corps.py`, `cheval.py`, `allures.py`, `harnais.py`). L'ancien, fait dans l'Atelier 3D de l'auteur, est gardé dans `atelier-blender/anciens-modeles/` |
| `troupes/champion.json`, `troupes/champion-*.webp` | Le **Champion** (infanterie lourde, caserne, Âge des Châteaux) : armure de plates patinée, cimier et cape bleus, tablier au trident ; cinq animations, dont la chute, cape étalée au sol. Son coup porte à 0,6 s du geste (`lacher`) | Son modèle d'origine (six vues ChatGPT, forme TripoSG), entièrement repris dans Blender : matières, panache, squelette, mains, mouvements. L'ancien, fait dans l'Atelier 3D de l'auteur, est gardé dans `atelier-blender/anciens-modeles/` |
| `troupes/belier.json`, `troupes/belier-*.webp` | Le **Bélier** : charpente ferrée sur quatre roues à rayons, toit de tuiles bleues, flancs de claies aux boucliers et bannières du camp, poutre pendue à ses cordes, tête de bélier en bronze ; cinq animations, il s'effondre pièce par pièce | Modélisé et animé par calcul dans Blender (`atelier-blender/scripts/engins.py`). L'ancien est gardé dans `atelier-blender/anciens-modeles/` |
| `troupes/catapulte.json`, `troupes/catapulte-*.webp` | La **Catapulte** : portique et butée rembourrée, écheveau de corde torsadée, bras à cuillère de bronze, treuil et ses cordes, boulets de réserve ; cinq animations, le boulet part avec le tir du jeu (`lacher`) | Comme le Bélier |
| `troupes/arbaletrier.json`, `troupes/arbaletrier-*.webp` | L'**Arbalétrier** : chapel de fer doré à plume, barbe, camail de mailles, gambison bleu roi matelassé, cape turquoise ; cinq animations. Il épaule, tire — le carreau part à 0,63 s (`lacher`) —, puis recharge, le pied dans l'étrier de l'arbalète, la corde tirée à deux mains | Comme le milicien. L'ancien, fait dans l'Atelier 3D de l'auteur, est gardé dans `atelier-blender/anciens-modeles/` |
| `troupes/archer-monte.json`, `troupes/archer-monte-*.webp` | L'**Archer monté** : casque de bronze à crête bleue, cuirasse d'écailles, carquois, sur un cheval gris pommelé ; cinq animations (trot, repos, tir à l'arc tourné sur la selle, coup reçu, mort) | Comme le milicien ; cheval modelé, ferré, harnaché et animé dans l'atelier (`cheval_corps.py`, `cheval.py`, `allures.py`, `harnais.py`). L'ancien, fait dans l'Atelier 3D de l'auteur, est gardé dans `atelier-blender/anciens-modeles/` |
| `troupes/hydre.json`, `troupes/hydre-*.webp` | L'**Hydre** (unité invoquée au Temple) : sept têtes cornues sur un seul corps d'écailles vertes, plastron rayé, crêtes et collerettes au bleu du camp, colliers d'or à saphir ; cinq animations, les têtes frappent l'une après l'autre | Sculptée, animée et rendue par calcul dans Blender (`atelier-blender/scripts/hydre.py`). L'ancienne est gardée dans `atelier-blender/anciens-modeles/` |
| `portrait-hydre.webp` | Les têtes de l'Hydre, 90×108 : son portrait dans le panneau de sélection | Rendu du même modèle |
| `portrait-catapulte.webp`, `portrait-belier.webp` | Les deux engins de siège, 90×108 : leur portrait dans le panneau de sélection. L'icône de la Catapulte est la silhouette de l'ancien modèle, tracée en chemin (`js/icones.js`) | Rendus de leurs modèles |
| `troupes/villageois.json`, `troupes/villageois-*.webp` | Le **villageois** : chemise de lin, écharpe et braies bleu roi, bottes de cuir ; onze animations (repos, marche, cueillir, construire, porter un fagot, couper du bois, miner, dépecer, se défendre à la hachette, coup reçu, mort) et leurs outils | Comme le milicien. L'ancien, fait dans l'Atelier 3D de l'auteur, est gardé dans `atelier-blender/anciens-modeles/` |
| `troupes/pavoisier.json`, `troupes/pavoisier-*.webp` | Le **Pavoisier** : cuirasse à lames de bronze, casque à joues et cimier bleu, grand bouclier bombé au trident d'or, planté dans l'herbe à l'arrêt, glaive ; cinq animations | Comme le milicien. L'ancien, fait dans l'Atelier 3D de l'auteur, est gardé dans `atelier-blender/anciens-modeles/` |
| `troupes/frondeur.json`, `troupes/frondeur-*.webp` | Le **Frondeur** : tunique bleue à une épaule, bandeau, besace à pierres, sandales lacées, une fronde à deux brins qui tourne au-dessus de sa tête avant de lâcher sa pierre ; cinq animations | Comme le milicien. L'ancien, fait dans l'Atelier 3D de l'auteur, est gardé dans `atelier-blender/anciens-modeles/` |
| `troupes/sapeur.json`, `troupes/sapeur-*.webp` | Le **Sapeur** : barbe noire, calotte de bronze à nasal, tablier et gants de cuir, corde et masse à la ceinture, pioche à deux mains ; cinq animations | Comme le milicien. L'ancien, fait dans l'Atelier 3D de l'auteur, est gardé dans `atelier-blender/anciens-modeles/` |
| `portrait-archer.webp` | Le portrait de l'archer, 90×108 | Rendu de son ancien modèle (`atelier-blender/anciens-modeles/archer.json`) |
| `solariens/*.webp` (treize bâtiments, un champ, deux chantiers) | Les **bâtiments des Solariens** : Palais du Soleil en terrasses, maison de terre crue, Cour des Gardes, Champ de tir, Enclos des montures, Atelier des engins, Fonderie à coupole, Temple du Soleil et ses colosses, Grenier et sa meule à dromadaire, camps de bûcherons et de mineurs, ferme au chadouf, tour de guet ; `champ.webp` : la ferme qui se bâtit, `chantier-grand.webp` et `chantier-petit.webp` : les travaux en grès (trois cases chacun). Trois pixels par pixel monde, ombre comprise ; voiles et bannières bleu roi = couleur d'équipe | Modélisés et rendus dans Blender par `atelier-blender/scripts/solariens.py` ; bêtes, engins et statues : les modèles du jeu, figés (`modeles.py`) |
| `orques/*.webp` (treize bâtiments, un champ, deux chantiers, un port sous ses huit orientations, le mur, le portail et les pièces du rempart) | Les **bâtiments des Gorvaks**, orques des marais : rondins appointés, peaux cousues, côtes et crânes de géants, fer noir et feux. Trois pixels par pixel monde, ombre comprise ; bannières bleu roi = couleur d'équipe | Modélisés et rendus dans Blender par `atelier-blender/scripts/orques_bat.py` et `orques_bat2.py` ; remparts : `remparts_peuples.py` |
| `mages/*.webp` (les mêmes pièces) | Les **bâtiments des Astréens**, mages des étoiles : pierre blanche, toits de tuiles violettes, or et cristaux | Modélisés et rendus dans Blender par `atelier-blender/scripts/mages_bat.py` et `mages_bat2.py` ; remparts : `remparts_peuples.py` |
| `troupes/sol-*.json`, `troupes/sol-*.webp` (seize troupes) | Les **troupes des Solariens** : Fellah (ouvrier, onze gestes), Garde à coiffe rayée, Lancier au bouclier en peau de vache, Archère, Arbalétrière, Archère montée, Chacal dressé, Méhariste, Garde à tête de chacal (élite), Prêtre du Soleil, Pavoisier, Frondeuse, Sapeur, Sphinx, Bélier d'Amon et Catapulte solaire. Neuf vues, ombre de chaque pose, tissu bleu roi = couleur d'équipe | Modélisés, animés et rendus dans Blender (`atelier-blender/scripts/soleil.py`, `soleil2.py`, `fauves.py`, `engins_soleil.py`), d'après quatre images de référence générées par l'auteur avec ChatGPT le 28 décembre 2026 (tenues des cinq soldats, têtes de l'archère, du prêtre et du garde) : des guides, rien d'elles n'est dans le jeu |
| `portrait-sol-*.webp` (seize) | Leurs portraits, 90×108 | Rendus des mêmes modèles (`portrait.py`) |
| `collections/*.webp` (quatorze planches) | Les **emblèmes des collections** : neuf par planche, en grille 3 × 3 de cases de 320 px, de gauche à droite et de haut en bas dans l'ordre de `js/collections-config.js` — La Vie sauvage, Les Atlantes, Les Solariens, Les Grandes Cités, Les Gorvaks, Les Créatures, Les Astréens, Le Trésor royal, La Nuit des Citrouilles, Le Grand Tournoi et Le Grand Froid (deux planches chacune) | Composés par `atelier-blender/scripts/vignettes.py` avec les troupes, les bêtes, les bâtiments et les terrains du jeu, et les objets d'`objets3d.py`, le 29 décembre 2026 (les autocollants d'octobre, générés avec ChatGPT, ne servent plus) |
| `interface/*.webp` | Les **matières de l'interface** : cadres, boutons, filet, moulure, cuir, parchemin, les pictogrammes d'objets, les seize cadres du blason, les plis des bannières | Modelés et rendus dans Blender : `interface.py`, `icones3d.py`, `objets3d.py` et leurs `…_vers_jeu.py` |
| `affiches/*.webp` (huit images) | Les **affiches des peuples** : trois héros devant leur capitale, et le visage du premier pour sa tuile | Montées par `atelier-blender/scripts/affiche.py` avec les modèles des troupes et des capitales |
| `coffres/*.webp` (douze images), `guide/doigt.webp` | Les **coffres** — bois et fer, laque d'azur et argent, laque cramoisie et or, orichalque et émeraudes — fermés, entrouverts, ouverts ; le **gantelet** qui montre où toucher | Modelés et rendus dans Blender par `accessoires3d.py` |
| `polices/*.woff2` | « **Cinzel** » (The Cinzel Project Authors) et « **Alegreya Sans** » (The Alegreya Sans Project Authors), réduits aux lettres du jeu par `outils/polices.py` | Google Fonts, licence SIL Open Font License 1.1, jointe à côté |
| `vue360/*` (modèles `.bin`, leurs images et leurs ombres) | Les **modèles de la vue à 360°** : bâtiments, chantiers et champs des quatre peuples, navires, douze arbres, or et baies | Les mêmes modèles Blender que les images de la vue classique, faits pour le jeu (`atelier-blender/`), allégés, leur lumière cuite dans l'image ; textures des mêmes sources |
| `teintures/*.webp` (trente-deux images) | Les **vignettes des teintures** : le Milicien atlante, le Garde solarien, le Cogneur gorvak et le Garde runique astréen au repos, tels qu'ils sont peints (`origine-…`) puis dans chaque matière — les quatre de l'atelier (`argent-…`, `jade-…`, `obsidienne-…`, `amethyste-…`) et les trois de saison (`feuFollet-…`, `pourpre-…`, `neige-…`, faites le 13/10/2026 à partir des vignettes d'origine) —, 112 × 112 | Tirées du jeu lui-même : l'atlas cuit de la troupe, passé par `teindrePixels` (`js/teintures.js`) — à refaire si une matière change de réglage : `python3 outils/vignettes-teintures.py <matière>…` refait les quatre vignettes d'une matière à partir de celles d'origine (`outils/origines-teintures.py` les prend dans les planches du jeu) (`--planche image.jpg` pour comparer avant de garder) |
| `troupes/attente-*.webp` (cinq planches) | Les **images d'attente** : chaque troupe au repos, sous ses cinq directions, en un petit fichier par peuple. Le jeu les montre pendant que les vraies planches arrivent (leurs places : `js/attente-planche.js`) | Prises dans les planches des troupes par `atelier-blender/scripts/attente.py` |

Aucun de ces personnages, bâtiments ou paysages ne vient d'un tiers : ils sont
modélisés, peints et rendus dans l'atelier du dépôt (`atelier-blender/`). Les
premiers dessins du jeu — planches générées, pixel art, chevalier d'essai KayKit —
ne servent plus : ils sont rangés avec leur histoire dans
`atelier-blender/anciens-dessins/`.

## Les unités en 3D

Toutes les troupes sont modélisées, animées et rendues dans Blender (`atelier-blender/`) ; le jeu reçoit leurs planches toutes
faites (`js/modele3d.js` les lit). Jusqu'en décembre 2026, certaines venaient de
l'Atelier 3D de l'auteur et le téléphone les préparait lui-même : cette étape
n'existe plus.

L'**Hydre** est chargée à la demande, à la première invoquée. Sa hauteur de repos fait 66 px monde (un homme : 42), sa
marche du jeu est le trot de l'Atelier — c'est lui qui couvre, par foulée, la
distance que l'unité parcourt à sa vitesse. Pour l'adversaire, tout le bleu et
le turquoise (teinte 176° à 255°) basculent au rouge ; l'or des colliers reste.
Son icône est la silhouette de profil du modèle, tracée en chemin ; celle du
Temple est dessinée à la main.

## Le troupeau

Le cerf, la biche et le cochon (`troupes/cerf…`, `troupes/biche…`, `troupes/cochon…`, et dans `vue360/` leurs modèles)
sont sculptés, peints, animés et rendus dans l'atelier Blender du dépôt (`atelier-blender/scripts/betes.py`), sans
image ni modèle de tiers. Les allures reprennent le moteur de pas du cheval (`allures.py`).

## Les bâtiments

Les treize bâtiments de chaque peuple et les chantiers sortent
de l'atelier Blender (`batiments.py`, `atlantes.py` et `solariens.py`),
avec la caméra et la lumière du sol et des arbres : 40° de hauteur, soleil à
gauche, ombre dans l'image. Une unité du modèle vaut 13 pixels monde, l'image
en compte trois par pixel monde, et son **ancre** tombe au centre de l'emprise
(`cadreBatiment`, sprites.js) — l'ombre peut donc déborder à droite sans décaler
les murs. Chaque rendu s'accompagne d'un masque des tuiles, étoffes et
mosaïques : `monte_bat.py` s'en sert pour qu'une pierre bleuie par le ciel ne
passe jamais au rouge chez l'adversaire. Le même script donne la taille de
chacun dans le jeu (`ECHELLE`) : le débord à gauche suit la marge que le décor
laisse autour d'un bâtiment (`debordImage`, decor.js).

La ferme est un vrai champ, comme dans le premier Age of Empires ; en travaux,
il pousse (`champ.webp`).

Ce qui suit décrit les **illustrations peintes** d'avant, remplacées le
26/12/2026 ; la règle de couleur d'équipe, elle, n'a pas changé.

L'illustration est en vue de trois quarts sur une carte vue de dessus — c'est
exactement le compromis d'Age of Empires, où bâtiments et unités sont dessinés
de trois quarts sur un sol plat. Le fond, un vert olive uni (écart-type 4 sur le
bord), part par un remplissage depuis les bords ; le sol peint autour du parvis
— rochers, buissons, dallage — est conservé : sur l'herbe du jeu, il fait un
parvis crédible.

Le bâtiment est dessiné **plus grand que son emprise** : 172 px de large pour
3 cases (96 px), posé par sa ligne de sol (93 % de la hauteur) sur le bord sud de
l'emprise. Le palais monte au-dessus des cases situées derrière lui, le parvis
déborde sur les cases praticables devant — les unités marchent dessus. Pour
qu'une unité qui longe le mur ne passe jamais *sous* le débord, le rendu classe
les bâtiments à leur **bord nord** dans l'ordre du peintre, pas à leur centre.

Les autres bâtiments suivent la même chaîne (`decoupe-batiment.py` :
fond, cadre, réduction, peps, aperçu) : les 3×3 sur 158 px pour rester un peu
moins larges que le palais, les 2×2 (maison, moulin, camps, ferme, tour de
guet) sur 108. Le script accepte les deux cas : un fond uni à retirer, ou une
transparence fournie (renormalisée, le détourage automatique laissant un voile
d'alpha).

Le **peps** (`peps.py`), appliqué à tous les atlas — bâtiments, arbres, baies,
or, puis villageois, éclaireur, animaux et décor — après leur réduction : la réduction de 1254 à 150 px moyenne les pixels et
lisse les contrastes, et la première chaîne quantifiait à 64 couleurs, ce qui
aplatissait les dégradés. Trois corrections légères, dans cet ordre : un
masque flou (rayon 1,4, 55 %), +16 % de saturation, +10 % de contraste ; puis
un WebP avec pertes (qualité 86) dont l'alpha reste sans pertes. Avant de
filtrer, la couleur des pixels opaques est étendue sous les pixels
transparents voisins, sinon le masque flou aspire le fond retiré dans les
bords. Le palais pèse 71 Ko, un 3×3 une cinquantaine, un 2×2 entre 23 et 33 :
**491 Ko** pour les douze bâtiments.

Le **Temple de l'Hydre** est venu après : les quatre bâtiments 3×3 les plus
typés (Centre-Ville, caserne, forge, écurie), agrandis deux fois et posés côte à
côte sur un fond olive, ont servi de modèle de style à une seule demande
(« un nouveau bâtiment exactement dans ce style, cette vue »). L'image, 1254 px
de côté, est livrée avec sa transparence ; `fabrique_batiment.py` refait la
chaîne des douze autres — alpha renormalisé, voile retiré sous 48, liseré
rouge et vert du pourtour effacé, recadrage, réduction à 316 px en alpha
prémultiplié, couleur étendue sous les bords, peps, WebP. Ses toits, son dôme
et ses bannières basculent (11 % des pixels) ; l'eau du bassin, les flammes et
la statue, cyan ou turquoise (teinte < 200°), restent.

La couleur d'équipe suit la règle du chevalier animé — seule la fenêtre du bleu
franc (200°–255°) bascule : dômes, toits, bannières et auvents passent au
rouge, la pierre blanche, l'eau cyan des fontaines et les cristaux ne bougent
pas. Un test le vérifie pixel à pixel pour chacun des douze.

## La nature : sols, eau, arbres et décor

Tout ce qui pousse, coule ou affleure sort de l'**atelier Blender** du dépôt
(`atelier-blender/`), avec une seule caméra (de face, 40° au-dessus de
l'horizon, sans perspective) et une seule lumière (soleil à gauche) : c'est
ce qui met l'herbe, les arbres et les rochers dans le même monde.
`scripts/tout_nature.sh` refait l'ensemble ; `scripts/monte.py` range les
images dans `assets/` et écrit `js/decor-pieces.js`.

### Les sols

Des **nappes continues**, pas des tuiles : une case d'herbe montre le morceau
de nappe qui correspond à sa position dans le monde. Chacune est une vraie
scène vue de dessus (`sols.py`) : un relief doux, des touffes ou des cailloux
semés dessus, et tout ce qui dépasse d'un bord rentre par l'autre — le raccord
est exact par construction, sans fondu. Mesuré à la fabrication : l'écart entre
le bord gauche et le bord droit ne dépasse pas celui de deux colonnes voisines.
À 0,5 px monde par texel, l'herbe et l'eau se répètent toutes les seize cases,
les autres toutes les douze ; une **teinte lente** posée par le jeu (`teinteDuSol`,
période de quarante-deux cases) finit de cacher la répétition. **348 Ko** les
cinq. Leurs couleurs moyennes servent à la mini-carte et à la tuile de secours.

### L'eau, et ses bords

Une **transformée de distance** (chanfrein 3-4) donne à chaque texel sa
distance signée au rivage, en cases, sur une fenêtre élargie pour voir les
rives voisines ; elle est lissée sur cinq texels, sans quoi l'écume a un bord
en escalier. En découlent (`render.js`, `RIVAGE`) : la **plage**, qui passe
sous l'eau — l'eau est claire au ras du bord et laisse voir le sable —, le
**sable mouillé** et la **ligne d'écume**. La **profondeur** (`profondeurs`, une
carte par partie) colore l'eau, du turquoise au bord au bleu soutenu à sept
cases (`fonds`, js/climats.js), en un seul calque par tronçon.

Le **ressac** : six petites images d'écume par tronçon riverain, qui se fondent
l'une dans l'autre sur cinq secondes ; dans chacune, les rouleaux sont à des
distances différentes le long du bord, et l'œil les voit courir vers la plage.
S'y ajoutent quelques éclats de soleil. Tout suit l'heure du jeu (rien ne bouge
en pause) et s'éteint avec la finesse « Légère ».

### Les arbres, les baies et l'or

`nature.py` les construit feuille à feuille et les rend avec leur **ombre
portée** (allégée à 60 % par `monte.py`). Le pied n'est donc pas au milieu de
l'image : `ancreX`, `ancreY` (sprites.js) disent où il est, et rien n'est
retourné en miroir, l'ombre changerait de côté. Six essences en deux
silhouettes ; le sapin et le cyprès font trois cases de haut. Une forêt a son
**essence dominante** et une compagne, des saules poussent au bord de l'eau
(`essencesArbres`) : une essence tirée au sort par case faisait un catalogue.

Arbres, buissons et gisements sont classés dans l'**ordre du peintre** avec les
unités et les bâtiments, au pied de leur case. Un gisement qui s'épuise
rapetisse (jusqu'à 80 %) : de loin, on voit ce qu'il reste à prendre. Les baies
et l'or sont un rien plus grands que nature : il faut les trouver au doigt.

### Les climats

Cinq paysages au choix de l'accueil (`CLIMATS`, js/config.js ; `js/climats.js`
dit de quoi chacun est fait). La simulation ne connaît que ses cinq terrains :
une même graine donne la même carte et la même partie partout.

- **Les sols** (`climats/sol-*.webp`, `scripts/climats.py` puis
  `monte_climats.py`) : le sable ridé, dont les crêtes suivent un vrai champ de
  vent, et le reg ; la neige, soufflée ou percée de terre ; la toundra
  d'automne et sa lande. Continus et sans raccord, comme les autres. Le sable de
  corail, la grève grise et l'herbe des tropiques sont tirés au chargement
  d'une nappe existante (`DERIVEES`, js/sprites.js) : rien de plus à télécharger.
- **Les arbres** (`climats/arbres-*.webp`, `scripts/climats_nature.py`) :
  cocotier, palmier royal, bananier et flamboyant ; dattier, acacia et arbre
  mort ; épicéa, mélèze et bouleau d'automne ; et trois arbres sous la neige,
  posée en bourrelet le long de chaque branche. Deux silhouettes par espèce, les
  mêmes cadre et lumière que les autres ; en vue à 360°, un modèle pour chacune.
- **Le décor** : le même, semé autrement (`flore`) ; sous la neige, ses rochers
  et ses touffes sont refaits enneigés, aux mêmes places
  (`climats/decor-neige.webp`, `scripts/decor_neige.py`).
- **Les traces** (`js/traces.js`) : sur le sable et dans la neige, chaque pas
  laisse son empreinte — pieds, sabots, pattes ou ornières —, qui s'efface en
  une demi-minute, et soulève un peu de poussière.
- **Les vignettes** de l'accueil (`climats/vignette-*.webp`) sont des vues du jeu.

### Le décor : rivages et campagne

Soixante-quinze pièces, posées par le jeu lui-même (`js/decor.js`). Le plantage
est déterministe : un hachage de la case et de la graine décide de tout, la
simulation n'en sait rien, et une partie reprise retrouve son décor. Chaque
case de terre qui touche l'eau reçoit, au plus, un rocher (ou un amas, rare)
vers l'eau, une touffe côté terre ou des roseaux les pieds dans l'eau, un à
trois galets et — autour des mares seulement — une fleur ; une fougère s'ajoute
parfois au bord d'une mare, une pampa sur une plage de lac ; les cases d'eau
bordières des mares portent des nénuphars. Un **plan d'eau de 40 cases ou
moins** est une mare ; au-delà, un lac. Partout ailleurs, la **campagne** suit
le sol : herbe, fleurs d'une couleur, buissons et couvre-sol sur les prés ;
cailloux, agaves, pampas et touffes sèches sur la terre et le sable ; fougères,
couvre-sol et un peu plus de tout au pied des forêts — une seule pièce de
volume par case.

Rochers, amas, roseaux, buissons, fougères, agaves et pampas entrent dans
l'ordre du peintre avec les unités, et ne sont pas dessinés sous un bâtiment ni
dans le brouillard. Le reste — galets, nénuphars, fleurs, touffes, couvre-sol —
est **cuit dans les tronçons de sol** mis en cache : sans cela, les quelque six
cents petites pièces visibles à zoom arrière coûtaient six millisecondes par
image. Une pièce à cheval sur deux tronçons est peinte dans les deux, aux mêmes
coordonnées, et les tronçons cuits avant l'arrivée de l'atlas sont refaits.

## Format

WebP partout où c'est possible — seul le lancier reste un PNG indexé de 4 Ko :
1,6 Mo pour les 31 images, sans différence visible à l'œil même agrandi trois
fois.
