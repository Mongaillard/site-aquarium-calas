# Illustrations

| Fichier | Contenu | Origine |
| --- | --- | --- |
| `heros.webp` | Chevalier en pied, vue de face | Planche de personnage générée par l'auteur du dépôt, découpée et détourée pour le jeu |
| `portrait-milicien.webp`, `portrait-villageois.webp`, `portrait-lancier.webp`, `portrait-champion.webp`, `portrait-cavalier.webp`, `portrait-eclaireur.webp`, `portrait-archer-monte.webp`, `portrait-arbaletrier.webp`, `portrait-pavoisier.webp`, `portrait-frondeur.webp`, `portrait-sapeur.webp`, `portrait-triton.webp`, `portrait-pretresse.webp` | Bustes des troupes refaites dans Blender, 90×108 | Leurs modèles, rendus par `atelier-blender/scripts/portrait.py` |
| `defaite.webp` | Le chevalier à terre (dernière image de l'animation de mort) | idem |
| `chevalier.webp` | Atlas des **huit orientations** du chevalier, style « peint » du milicien | idem |
| `milicien-marche.webp` | Cycle de marche du chevalier, **huit orientations × huit images** (64 cases de 51×76), style « animé » du milicien | Planche de cycle de marche fournie par l'auteur du dépôt |
| `cerf.webp`, `cochon.webp` | Anciennes planches dessinées du cerf et du cochon : le jeu ne s'en sert plus (voir « Le troupeau ») | Planches générées par l'auteur du dépôt |
| `decor.webp` | Le **décor de la carte** : 75 pièces — amas de rochers, rochers, roseaux, touffes sèches, pampas, touffes d'herbe, buissons, buissons fleuris, fougères, couvre-sol, agaves, nénuphars, fleurs en quatre couleurs, galets — de tailles diverses dans un atlas à 2×, ombre comprise, table dans `js/decor-pieces.js` | Modelé et rendu dans l’atelier Blender du dépôt (`atelier-blender/`) |
| `villageois.webp` | Le **villageois** : marche en quatre orientations dessinées (sud, nord, ouest, est ; en diagonale, la cardinale la plus proche), repos, cueillir, construire, porter, bûcheron, mineur, boucher ; 99×87 par case, pas intermédiaires interpolés | Marche et poses de la planche de l'auteur du dépôt (ChatGPT), outils d'une planche Gemini ; fond retiré par rembg (voir plus bas) |
| `eclaireur.webp` | L'**éclaireur** : cavalier à la lance, huit orientations × quatre foulées, 106×111 par case | Planche générée par l'auteur du dépôt, livrée avec sa transparence |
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
| `lancier.png` | Atlas des **huit orientations** d'un homme d'armes en pixel art, sprite du lancier | GIF animé fourni par l'auteur du dépôt (48×48, 8 images, fond déjà transparent) |
| `troupes/milicien.json`, `troupes/milicien-*.webp` | Le **milicien** (style « 3D ») : casque d'acier à nasal cerclé d'or et cimier bleu, cotte de mailles, surcot bleu roi au trident d'or, bouclier rond ; cinq animations (marche, garde, attaque à l'épée, coup reçu, mort), cinq directions chacune, au même angle de vue que les bâtiments | Modélisé, animé et rendu dans Blender (`atelier-blender/scripts/troupe.py`) ; corps du projet MakeHuman (domaine public, CC0) ; marche et chute mesurées sur la bibliothèque de capture de l'université Carnegie Mellon (mocap.cs.cmu.edu). Le chevalier d'origine, fait par l'auteur du dépôt dans son Atelier 3D, est gardé dans `atelier-blender/anciens-modeles/` |
| `troupes/*-ombre.webp` | Les **ombres portées au sol** des troupes refaites dans l'atelier : une par image de chaque geste et par direction (huit : le soleil ne tourne pas), à la forme exacte du corps, des étoffes et de l'arme | Calculées par `atelier-blender/scripts/ombres.py` sous le soleil des bâtiments |
| `troupes/triton.json`, `troupes/triton-*.webp` | L'**homme-poisson atlante** (unité « Atlante », style « 3D ») : peau d'écailles vertes au ventre clair, tête sculptée par calcul (gueule à crocs, yeux d'ambre), crête, oreilles, dos, bras et mollets à nageoires bleues, gorgerin et épaulières-coquilles d'or, trident d'acier ; cinq animations | Comme le milicien. L'ancien (`atlante.json`), fait dans l'Atelier 3D de l'auteur, est gardé dans `atelier-blender/anciens-modeles/` |
| `troupes/orc-*.json`, `troupes/orc-*.webp` (seize troupes) | Les **troupes des Gorvaks** : gobelin, cogneur, embrocheur, chasseur, perforeur, artificier, caillasseur, chamane, gros bouclier, briseur, pisteur et chevaucheur sur loup géant, cavalier sur sanglier, Troll, char d'os et lance-rocs | Modélisées, animées et rendues dans Blender (`atelier-blender/scripts/orques.py`, `orques2.py`, `montures_orques.py`, `engins_peuples.py`) ; corps du projet MakeHuman (domaine public, CC0), montures et créatures modelées par le code de l'atelier. Têtes sculptées et peintes d'après des images de référence générées par l'auteur du dépôt (`visages.py`) |
| `troupes/mage-*.json`, `troupes/mage-*.webp` (seize troupes) | Les **troupes des Astréens** : novice, garde runique, hallebardier, mage, arcaniste, apprenti, alchimiste, guérisseuse, égide, golem, messagère, archer monté, chevalier à la licorne, Dragon, bélier et canon à cristal | Comme celles des Gorvaks (`mages.py`, `mages2.py`, `cavaliers_mages.py`, `dragon.py`, `engins_peuples.py`) |
| `portrait-orc-*.webp`, `portrait-mage-*.webp` (trente-deux) | Leurs portraits, 90×108 | Rendus de leurs modèles (`portraits_peuples.py`, `portraits_navires.py`) |
| `troupes/archer.json`, `troupes/archer-*.webp` | L'**archer** (style « 3D ») : capuche et tunique bleu roi galonnées d'or, col turquoise, pantalon blanc, bottes et brassards de cuir, carquois dans le dos ; cinq animations. Au tir, il prend une flèche dans le carquois, l'encoche et bande l'arc, dont les branches plient ; elle part à 0,95 s (`lacher`) | Comme le milicien. L'ancien, fait dans l'Atelier 3D de l'auteur, est gardé dans `atelier-blender/anciens-modeles/` |
| `troupes/lancier.json`, `troupes/lancier-*.webp` | Le **lancier** (style « 3D ») : hoplite à casque corinthien et haut cimier bleu, cuirasse d'écailles de bronze, lanières de cuir cloutées, jambières, courte cape ; cinq animations (marche et garde la lance droite, coup porté à deux mains, coup reçu, mort) | Comme le milicien. L'ancien, fait dans l'Atelier 3D de l'auteur, est gardé dans `atelier-blender/anciens-modeles/` |
| `troupes/cavalier.json`, `troupes/cavalier-*.webp` | Le **Cavalier lourd** (style « 3D ») : chevalier en armure de plates, armet à visière et panache bleu, cotte de mailles, sur un cheval noir au caparaçon bleu semé de losanges d'or et au chanfrein d'acier ; cinq animations (trot, repos, coup d'épée du haut de la selle, coup reçu, chute du cheval et de l'homme) | Comme le milicien ; cheval modelé, ferré, harnaché et animé dans l'atelier (`cheval_corps.py`, `cheval.py`, `allures.py`, `harnais.py`). L'ancien, fait dans l'Atelier 3D de l'auteur, est gardé dans `atelier-blender/anciens-modeles/` |
| `troupes/pretresse.json`, `troupes/pretresse-*.webp` | La **Prêtresse** (unité de soin du Temple, style « 3D ») : robe blanche à fins plis, long châle bleu galonné d'or, ceinture, collier et bracelets d'or et de turquoise, diadème sur de longs cheveux noirs, bâton-trident à gemme ; cinq animations, dont le geste du soin (bâton et main levés, puis la paume tendue) | Comme le milicien. L'ancien, fait dans l'Atelier 3D de l'auteur, est gardé dans `atelier-blender/anciens-modeles/` |
| `troupes/eclaireur.json`, `troupes/eclaireur-*.webp` | L'**Éclaireur** (style « 3D ») : cavalier léger tête nue sous son bandeau, cuirasse de cuir, cape bleue au vent, lance à flamme, sur un cheval bai à liste blanche, couverture roulée derrière la selle ; cinq animations (galop, repos, coup de lance, coup reçu, mort) | Comme le milicien ; cheval modelé, ferré, harnaché et animé dans l'atelier (`cheval_corps.py`, `cheval.py`, `allures.py`, `harnais.py`). L'ancien, fait dans l'Atelier 3D de l'auteur, est gardé dans `atelier-blender/anciens-modeles/` |
| `troupes/champion.json`, `troupes/champion-*.webp` | Le **Champion** (infanterie lourde, caserne, Âge des Châteaux) : armure de plates patinée, cimier et cape bleus, tablier au trident ; cinq animations, dont la chute, cape étalée au sol. Son coup porte à 0,6 s du geste (`lacher`) | Son modèle d'origine (six vues ChatGPT, forme TripoSG), entièrement repris dans Blender : matières, panache, squelette, mains, mouvements. L'ancien, fait dans l'Atelier 3D de l'auteur, est gardé dans `atelier-blender/anciens-modeles/` |
| `troupes/belier.json`, `troupes/belier-*.webp` | Le **Bélier** (style « 3D ») : charpente ferrée sur quatre roues à rayons, toit de tuiles bleues, flancs de claies aux boucliers et bannières du camp, poutre pendue à ses cordes, tête de bélier en bronze ; cinq animations, il s'effondre pièce par pièce | Modélisé et animé par calcul dans Blender (`atelier-blender/scripts/engins.py`). L'ancien est gardé dans `atelier-blender/anciens-modeles/` |
| `troupes/catapulte.json`, `troupes/catapulte-*.webp` | La **Catapulte** (style « 3D ») : portique et butée rembourrée, écheveau de corde torsadée, bras à cuillère de bronze, treuil et ses cordes, boulets de réserve ; cinq animations, le boulet part avec le tir du jeu (`lacher`) | Comme le Bélier |
| `troupes/arbaletrier.json`, `troupes/arbaletrier-*.webp` | L'**Arbalétrier** (style « 3D ») : chapel de fer doré à plume, barbe, camail de mailles, gambison bleu roi matelassé, cape turquoise ; cinq animations. Il épaule, tire — le carreau part à 0,63 s (`lacher`) —, puis recharge, le pied dans l'étrier de l'arbalète, la corde tirée à deux mains | Comme le milicien. L'ancien, fait dans l'Atelier 3D de l'auteur, est gardé dans `atelier-blender/anciens-modeles/` |
| `troupes/archer-monte.json`, `troupes/archer-monte-*.webp` | L'**Archer monté** (style « 3D ») : casque de bronze à crête bleue, cuirasse d'écailles, carquois, sur un cheval gris pommelé ; cinq animations (trot, repos, tir à l'arc tourné sur la selle, coup reçu, mort) | Comme le milicien ; cheval modelé, ferré, harnaché et animé dans l'atelier (`cheval_corps.py`, `cheval.py`, `allures.py`, `harnais.py`). L'ancien, fait dans l'Atelier 3D de l'auteur, est gardé dans `atelier-blender/anciens-modeles/` |
| `troupes/hydre.json`, `troupes/hydre-*.webp` | L'**Hydre** (unité invoquée au Temple, style « 3D ») : sept têtes cornues sur un seul corps d'écailles vertes, plastron rayé, crêtes et collerettes au bleu du camp, colliers d'or à saphir ; cinq animations, les têtes frappent l'une après l'autre | Sculptée, animée et rendue par calcul dans Blender (`atelier-blender/scripts/hydre.py`). L'ancienne est gardée dans `atelier-blender/anciens-modeles/` |
| `portrait-hydre.webp` | Les têtes de l'Hydre, 90×108 : son portrait dans le panneau de sélection | Rendu du même modèle |
| `portrait-catapulte.webp`, `portrait-belier.webp` | Les deux engins de siège, 90×108 : leur portrait dans le panneau de sélection. L'icône de la Catapulte est la silhouette de l'ancien modèle, tracée en chemin (`js/icones.js`) | Rendus de leurs modèles |
| `troupes/villageois.json`, `troupes/villageois-*.webp` | Le **villageois** (style « 3D ») : chemise de lin, écharpe et braies bleu roi, bottes de cuir ; onze animations (repos, marche, cueillir, construire, porter un fagot, couper du bois, miner, dépecer, se défendre à la hachette, coup reçu, mort) et leurs outils | Comme le milicien. L'ancien, fait dans l'Atelier 3D de l'auteur, est gardé dans `atelier-blender/anciens-modeles/` |
| `troupes/pavoisier.json`, `troupes/pavoisier-*.webp` | Le **Pavoisier** (style « 3D ») : cuirasse à lames de bronze, casque à joues et cimier bleu, grand bouclier bombé au trident d'or, planté dans l'herbe à l'arrêt, glaive ; cinq animations | Comme le milicien. L'ancien, fait dans l'Atelier 3D de l'auteur, est gardé dans `atelier-blender/anciens-modeles/` |
| `troupes/frondeur.json`, `troupes/frondeur-*.webp` | Le **Frondeur** (style « 3D ») : tunique bleue à une épaule, bandeau, besace à pierres, sandales lacées, une fronde à deux brins qui tourne au-dessus de sa tête avant de lâcher sa pierre ; cinq animations | Comme le milicien. L'ancien, fait dans l'Atelier 3D de l'auteur, est gardé dans `atelier-blender/anciens-modeles/` |
| `troupes/sapeur.json`, `troupes/sapeur-*.webp` | Le **Sapeur** (style « 3D ») : barbe noire, calotte de bronze à nasal, tablier et gants de cuir, corde et masse à la ceinture, pioche à deux mains ; cinq animations | Comme le milicien. L'ancien, fait dans l'Atelier 3D de l'auteur, est gardé dans `atelier-blender/anciens-modeles/` |
| `portrait-archer.webp` | Le portrait de l'archer, 90×108 | Rendu de son ancien modèle (`atelier-blender/anciens-modeles/archer.json`) |
| `solariens/*.webp` (treize bâtiments, un champ, deux chantiers) | Les **bâtiments des Solariens** : Palais du Soleil en terrasses, maison de terre crue, Cour des Gardes, Champ de tir, Enclos des montures, Atelier des engins, Fonderie à coupole, Temple du Soleil et ses colosses, Grenier et sa meule à dromadaire, camps de bûcherons et de mineurs, ferme au chadouf, tour de guet ; `champ.webp` : la ferme qui se bâtit, `chantier-grand.webp` et `chantier-petit.webp` : les travaux en grès (trois cases chacun). Trois pixels par pixel monde, ombre comprise ; voiles et bannières bleu roi = couleur d'équipe | Modélisés et rendus dans Blender par `atelier-blender/scripts/solariens.py` ; bêtes, engins et statues : les modèles du jeu, figés (`modeles.py`) |
| `orques/*.webp` (treize bâtiments, un champ, deux chantiers, un port sous ses huit orientations, le mur, le portail et les pièces du rempart) | Les **bâtiments des Gorvaks**, orques des marais : rondins appointés, peaux cousues, côtes et crânes de géants, fer noir et feux. Trois pixels par pixel monde, ombre comprise ; bannières bleu roi = couleur d'équipe | Modélisés et rendus dans Blender par `atelier-blender/scripts/orques_bat.py` et `orques_bat2.py` ; remparts : `remparts_peuples.py` |
| `mages/*.webp` (les mêmes pièces) | Les **bâtiments des Astréens**, mages des étoiles : pierre blanche, toits de tuiles violettes, or et cristaux | Modélisés et rendus dans Blender par `atelier-blender/scripts/mages_bat.py` et `mages_bat2.py` ; remparts : `remparts_peuples.py` |
| `modeles/sol-fellah.json`, `sol-garde.json`, `sol-lancier.json`, `sol-archer.json` | Les quatre premières **troupes des Solariens** en 3D : le Fellah (ouvrier, onze animations et six outils), le Garde à coiffe rayée (épée et bouclier), le Lancier, l'Archer | Six vues dessinées par ChatGPT (palette vive, tissu bleu roi), forme et texture TripoSG ; animations des packs Villageois, Milicien, Lancier et Archer de l'Atelier 3D |
| `portrait-sol-fellah.webp`, `portrait-sol-garde.webp`, `portrait-sol-lancier.webp`, `portrait-sol-archer.webp` | Leurs portraits, 90×108 | Rendus de leurs modèles |
| `modeles/sol-chacal.json`, `sol-mehariste.json`, `sol-elite.json`, `sol-pretre.json` | La suite des **troupes des Solariens** en 3D : le Chacal dressé (éclaireur, à quatre pattes), le Méhariste sur son dromadaire (cavalerie lourde), le Garde masqué à tête de chacal (élite), le Prêtre du Soleil et son sceptre | Six vues dessinées par ChatGPT (même palette), forme et texture TripoSG ; animations des packs Loup, Cavalier, Milicien et Prêtre de l'Atelier 3D (le sceptre solaire est un accessoire ajouté à l'Atelier pour l'occasion) |
| `modeles/sol-belier.json`, `sol-catapulte.json` | Les **engins des Solariens** : les anciens bélier et catapulte atlantes, bois reteinté en blond, ferrures en bronze doré | Modèles atlantes repris tels quels (mêmes animations), couleurs changées par programme |
| `portrait-sol-chacal.webp`, `portrait-sol-mehariste.webp`, `portrait-sol-elite.webp`, `portrait-sol-pretre.webp`, `portrait-sol-belier.webp`, `portrait-sol-catapulte.webp` | Leurs portraits, 90×108 | Rendus de leurs modèles |
| `collections/*.webp` (quatorze planches) | Les **autocollants des collections** : neuf par planche, en grille 3 × 3 de cases de 320 px (planche de 960 × 960), de gauche à droite et de haut en bas dans l'ordre de `js/collections-config.js` — La Basse-cour, La Grande Marée, Les Sables, Le Chantier, Les Gaffes de guerre, Les Monstres, Le Banquet, La Cour, La Nuit des Citrouilles, Le Grand Tournoi et Le Grand Froid (deux planches chacune). Style « boîte de jeu » : aplats vifs, contour d'encre épais, fond transparent | Une planche par demande à ChatGPT (la liste des neuf sujets, le style, l'icône du jeu jointe comme modèle), le 9 octobre 2026 ; chaque dessin isolé par ses pixels opaques, recadré et centré dans sa case par `decouper_planche.py` (hors dépôt). Le « Mouton volant » de la Basse-cour a été redessiné seul le même jour (bonnet d'aviateur, museau rose) : le premier rappelait trop un mouton de dessin animé connu |
| `vue360/*` (modèles `.bin`, leurs images et leurs ombres) | Les **modèles de la vue à 360°** : bâtiments, chantiers et champs des quatre peuples, navires, douze arbres, or et baies | Les mêmes modèles Blender que les images de la vue classique, faits pour le jeu (`atelier-blender/`), allégés, leur lumière cuite dans l'image ; textures des mêmes sources |
| `teintures/*.webp` (trente-deux images) | Les **vignettes des teintures** : le Milicien atlante, le Garde solarien, le Cogneur gorvak et le Garde runique astréen au repos, tels qu'ils sont peints (`origine-…`) puis dans chaque matière — les quatre de l'atelier (`argent-…`, `jade-…`, `obsidienne-…`, `amethyste-…`) et les trois de saison (`feuFollet-…`, `pourpre-…`, `neige-…`, faites le 13/10/2026 à partir des vignettes d'origine) —, 112 × 112 | Tirées du jeu lui-même : l'atlas cuit de la troupe, passé par `teindrePixels` (`js/teintures.js`) — à refaire si une matière change de réglage : `python3 outils/vignettes-teintures.py <matière>…` refait les quatre vignettes d'une matière à partir de celles d'origine (`outils/origines-teintures.py` les prend dans les planches du jeu) (`--planche image.jpg` pour comparer avant de garder) |
| `chevalier-3d.webp` | Essai « 3D précalculée » du milicien : un **chevalier 3D** rendu par Blender sous l'angle du jeu, huit directions × (course de 16 images, repos de 8, coup d'épée de 12), 128×128 par case | Modèle **KayKit Adventurers** de Kay Lousberg, domaine public (CC0) — voir « Deux essais de 3D » |
| `chevalier-3d.json` | Essai « 3D en direct » : le même modèle, allégé — ses dix pièces utiles, trois animations sur 76 — et mis en glTF texte, données embarquées (527 Ko, 220 compressés, au lieu de 3,6 Mo) : tout hébergeur sert du JSON, pas toujours le .glb binaire | idem |

Ces images viennent de planches générées par l'auteur du dépôt (dont ChatGPT et
Gemini pour le villageois), qui en est l'auteur ; chacune est détaillée
ci-dessous. Seul le chevalier des essais de 3D vient d'ailleurs : un modèle
KayKit du domaine public, en attendant celui de l'auteur.

Les scripts de fabrication cités plus bas (`peps.py`, `decoupe-batiment.py`,
`textures-sol.py`, `fabrique-villageois-rife.py`, `decoupe-planche.py`…) ne sont
pas versionnés dans ce dépôt : seuls leurs produits le sont — `assets/*.webp`
et `js/decor-pieces.js`, générée par `fabrique-rivage.py`. Leurs noms restent
cités pour suivre la chaîne de fabrication.

Le fond en dégradé de la planche du chevalier (`heros`, `defaite`,
`chevalier`) a été retiré en ajustant un plan sur l'anneau de
bord de chaque découpe, puis en n'effaçant que les pixels *reliés au bord* : le
contour sombre des personnages arrête la propagation, ce qui préserve l'armure
grise — un simple seuil de couleur la mangeait.

L'atlas des orientations a été découpé automatiquement : on repère les colonnes
occupées de la rangée « vues principales », on détoure chaque personnage, puis on
aligne les huit cases sur le **centre des pieds** — pas sur le rectangle englobant,
que l'épée tendue décalerait. Les cases tournent en partant du sud (le personnage
fait face au joueur) puis par l'est ; le sens se lit à la cape, toujours dans le dos.

La version adverse est calculée au chargement : seuls les pixels à dominante bleue
passent au rouge, l'acier et l'or ne bougent pas. C'est plus sûr qu'une rotation de
teinte globale, et identique sur tous les navigateurs — le filtre d'un contexte 2D,
lui, ne l'est pas.

Le lancier, lui, est du pixel art natif : ses huit images étaient déjà calées sur
une grille de 48 pixels, pieds à la même hauteur, fond transparent — il a suffi de
les mettre bout à bout. Il est dessiné **sans lissage** (`imageSmoothingEnabled`),
faute de quoi l'interpolation le réduirait en bouillie. Son atlas pèse 4 Ko en PNG
indexé, contre 11 en PNG brut.

Sa recoloration d'équipe ne peut pas suivre la même règle que l'illustration peinte :
le rouge du tabard y voisine avec la peau du visage et le cuir. Une bascule large
repeignait le visage en bleu ; on ne prend donc que les rouges francs (teinte
338°–14°), ce qui épargne la peau et le cuir, dont la teinte est orangée.

## Les unités en 3D

Le milicien et le villageois du style « 3D » (le style par défaut) ne sont pas
des planches : ce sont les modèles animés de l'Atelier 3D (exportés en `.glb`,
passés en glTF texte, données en base64 : tout hébergeur sert du JSON), que le
jeu cuit lui-même au premier lancement (`js/modele3d.js`, avec le paquet
three.js réduit de l'essai « 3D en direct », `js/vendor/three-jeu.min.js`). Caméra commune des sprites — orthographique, au sud, 30°
au-dessus de l'horizon —, huit directions par animation, 2 px d'atlas par px
monde, bords francs et liseré sombre comme les exports de l'Atelier. Le
résultat est gardé dans le Cache Storage (`aem-modeles-3d`) : les lancements
suivants le relisent en une seconde, sans three.js. Pour changer de modèle,
remplacer le fichier : l'empreinte change, la cuisson se refait
une fois. Les styles « Animé » et « Peint » gardent les planches dessinées, et
servent aussi le temps de la première cuisson, ou si l'appareil n'a pas de
WebGL.

L'**Hydre** n'existe qu'en 3D, comme l'Atlante et l'archer : cuite à la demande,
à la première invoquée. Sa hauteur de repos fait 66 px monde (un homme : 42), sa
marche du jeu est le trot de l'Atelier — c'est lui qui couvre, par foulée, la
distance que l'unité parcourt à sa vitesse. Pour l'adversaire, tout le bleu et
le turquoise (teinte 176° à 255°) basculent au rouge ; l'or des colliers reste.
Son icône est la silhouette de profil du modèle, tracée en chemin ; celle du
Temple est dessinée à la main.

## Le cycle de marche

La planche fournie est une **maquette aplatie** : malgré son en-tête, elle n'a
pas de canal alpha, et ses huit panneaux partagent le même fond navy que la page
(9, 17, 22). Le détourage est donc plus simple que sur la planche peinte — le
contour des personnages est plus **sombre** que le fond, pas plus clair, donc un
seuil de distance suffit, complété par la connexité au bord pour ne pas percer
l'intérieur des sprites.

Les quatre bandes ont été repérées par projection des pixels **colorés**
(luminance > 40 et saturation > 25) : le texte des étiquettes, gris ou blanc, ne
passe pas ce filtre, les armures oui. Dans chaque bande, les huit images se
détachent de la même façon — à un cas près, où le bouclier détaché du corps
formait un neuvième groupe, recollé au plus proche voisin.

L'ordre des directions de la planche — bas, bas-droite, droite, haut-droite,
haut, haut-gauche, gauche, bas-gauche — correspondait exactement à
`caseDirection()`. Vérifié à l'écran plutôt que déduit : une unité envoyée vers
l'est affiche bien la case 2.

Chaque case est **alignée sur le centre des pieds**, pas sur sa boîte englobante :
l'épée tendue de la vue de profil décalerait tout le cycle d'une image à l'autre.

Malgré son allure de pixel art, la planche n'est **pas** un agrandissement entier
d'une petite image : 92 % des plages horizontales de couleur constante font un
seul pixel. Elle est donc réduite au filtre de Lanczos et dessinée **avec**
lissage, contrairement au lancier.

L'image affichée vient de la **distance parcourue**, pas de l'horloge. Une unité
lente marche lentement, une unité bloquée ne pédale pas sur place, et une unité
arrêtée revient à l'image 0, sa pose de repos.

### Le poids, et le détour par la palette

Cette planche est ombrée en dégradé : après réduction, l'atlas comptait **90 000
couleurs distinctes**. En WebP sans pertes, il pesait 326 Ko ; en WebP avec pertes
à qualité 82, encore 136 Ko.

Le détour qui débloque tout : **réduire d'abord à 48 couleurs**, puis encoder sans
pertes. L'encodeur emprunte alors son chemin palettisé et tombe à **67 Ko** — le
quart de son poids, sans différence visible à l'œil même agrandi quatre fois (en
dessous de 32 couleurs, en revanche, le bouclier se désature et le plumet perd
son dégradé).

### La recoloration d'équipe

Ici l'armure est un **acier bleuté** qui voisine avec le bleu franc du bouclier et
du tabard. L'échange de canaux utilisé pour l'illustration peinte faisait virer
toute l'armure au cuivre. La règle retenue bascule une **fenêtre de teinte**
(200°–255°, saturation > 0,32) vers le rouge, en gardant saturation et luminosité :
le bouclier et le tabard changent de camp, le casque et les épaulières restent de
l'acier.

C'est la même mécanique que pour le lancier, dans l'autre sens : une fenêtre
étroite autour des rouges francs (338°–14°), pour épargner la peau et le cuir.
`js/sprites.js` n'a donc plus qu'une fonction de rotation de teinte, paramétrée
par l'atlas, et l'échange de canaux ne sert plus qu'à la cape peinte.

Un test le vérifie à chaque exécution : 20 % des pixels sont repeints, **aucun
pixel d'acier n'est touché** (40 434 sur 40 434 intacts), et il ne reste aucun
bleu franc côté adverse.

## Le villageois

La planche tient quatre orientations de marche (sud, nord, ouest, est — huit
pas chacune) et quatre poses de travail de quatre images : au repos, cueillir,
construire, porter une ressource. Les poses sont dessinées **d'un seul côté**
(la cueillette et le marteau tournés vers l'ouest, le rondin vers l'est) : le
jeu les retourne en miroir quand la cible est de l'autre côté. Une marche à
quatre orientations seulement : en diagonale, l'unité prend la cardinale la
plus proche.

Le fond n'était ni uni ni transparent : un dégradé sombre, un halo clair
derrière chaque personnage, des légendes. Une première chaîne maison
(`analyse-villageois.py`, `matte-villageois.py`) le retirait en deux passes :

1. **Croissance de région** depuis les bords, avec un seuil (7 niveaux) sur la
   différence entre pixels *voisins* : le dégradé et le halo sont doux, le
   contour des personnages est net. Quarante-huit composantes, une par image ;
   les légendes et les numéros, plus petits, sont écartés.
2. Les vues de côté y avaient perdu leurs jambes — pantalon brun sur halo brun,
   la croissance passait au travers. Dans chaque boîte, une **surface du second
   degré** par canal est ajustée sur les pixels tenus pour fond, et tout pixel
   qui s'en écarte de plus de 12 niveaux redevient personnage — dans la moitié
   basse seulement : derrière le torse, le halo culmine et la surface ne le suit
   pas, on y ramassait une ombre derrière les épaules. Fermeture de 2 px, trous
   bouchés. Cinquante-six mille pixels regagnés.

Il en restait des **trous et des zones mal reprises** : pantalons rongés,
jambes coupées, une pose de profil réduite à sa chemise, des bouts de fond
gardés. Le détourage est refait par **rembg** (modèle IS-Net, réseau de
segmentation d'objet saillant, licence MIT, sur processeur) : une passe par
personnage sur un recadrage centré sur son ancienne boîte, agrandi ×2, dont on
ne garde que les composantes du matte qui recouvrent la boîte — les voisins
qui dépassent dans le recadrage sont écartés (`rematte-villageois.py`). Le
matte est doux (anticrénelage conservé) et sans trou ; l'ombre portée peinte
sous les pieds, qui appartenait au halo, n'est plus reprise — le socle aux
couleurs du joueur tient ce rôle.

Chaque image est posée au bas de sa case, centrée ; chaque case est dessinée
sur **40,5 px monde** de haut (le chevalier : 44) — un villageois debout y
mesure 35 à 38 px —, atlas à un peu plus de 2× avec le même peps que les
bâtiments : 440×688 avant interpolation (cases de 55×86), **99 Ko** ; 1320×688 et
**226 Ko** avec les pas intermédiaires ; 2376×1044 et **324 Ko** avec le nord-est et les outils ; 2376×957 et **291 Ko** aujourd'hui, le nord-est retiré et les outils corrigés (voir plus bas). La couleur d'équipe est celle du chevalier —
l'écharpe bleue bascule, la peau, le cuir et la chemise restent ; le test le
vérifie sur 27 849 pixels de peau (14 440 sur le premier atlas).

### La cadence des pas

Les huit foulées de la planche n'alternent pas les pieds. Mesuré image par
image (`analyse-pas.py` : silhouette, bas des jambes, pied le plus bas à
gauche et à droite), le villageois vu de face pose deux fois le pied droit
puis **quatre fois le gauche** ; de dos, c'est à peine mieux. Plutôt que de
redessiner, `cadence-pas.py` retient six des huit images et les remet dans
l'ordre d'une vraie marche — neutre, droit, droit, neutre, gauche, gauche —
en écartant les doublons. Cet ordre est désormais inscrit dans l'atlas avant
l'interpolation : les `sequences` du villageois (`sprites.js`,
`imageDeMarche`) jouent chaque rangée dans l'ordre — 18 images de face et de
dos, 24 de profil —, toujours cadencées sur la distance parcourue. De profil,
la mesure ne distingue pas les pieds : les huit images sont remises dans
l'ordre le plus lisse (voir « Des pas intermédiaires »). Le chevalier n'a pas d'image nette de chaque côté : rien
à remonter, il faudra une nouvelle planche.

### Les outils (planche Gemini n° 1), et le nord-est retiré

Une seconde planche, obtenue avec Gemini à partir de la première, ajoute des
diagonales et des poses de travail. Les poses **bûcheron** (hache), **mineur**
(pioche) et **boucher** (maillet sur une carcasse) sont retenues — quatre
dessins chacune. Mais Gemini a dessiné **une image sur quatre retournée** : la
pioche frappait derrière le mineur, la hache et le maillet changeaient de côté
d'une image à l'autre. Vérifié image par image, l'image fautive est retournée
en miroir avant montage pour que l'outil travaille toujours du même côté (la
pioche vers l'ouest, la hache et le maillet vers l'est) ; la pioche est jouée en
aller-retour — lever derrière, passer au-dessus, frapper, relever — sur six
dessins, le maillet sur trois. RIFE intercale une image entre chaque paire (deux
pour le maillet), l'échelle est calée sur la stature de la marche (128 → 80 px),
l'écharpe bleu-gris est ravivée pour que la couleur d'équipe la reconnaisse, et
chaque case reçoit le « peps » des autres illustrations (voir plus bas).
L'écharpe des rangées d'origine ne valait guère mieux — saturation médiane
0,21 à 0,26, sous la fenêtre de recoloration (0,32) : le villageois adverse
gardait une écharpe presque bleue, et le test de repeinte l'a attrapé quand les
rangées Gemini très saturées ont cessé de masquer la mesure. Toutes les rangées
sont ravivées de la même façon (teinte 216°, saturation portée à 0,72, clarté
conservée) : l'écharpe est franchement bleue chez nous, franchement rouge en
face. La hache
levée déborde de l'ancienne case : la cellule passe à **99×87**, toutes les
rangées reposées sur la même ligne des pieds (`fabrique-outils-v6.py`,
`fabrique-villageois-v6.py`).

La marche **nord-est** de cette planche a été jouée quelque temps pour les deux
diagonales nord (le nord-ouest en miroir), puis retirée : ses huit dessins
mêlent vue de face et vue de dos, et la tête se retournait à chaque cycle. En
diagonale, l'unité reprend la cardinale la plus proche, comme avant (quatre
secteurs).

### Une troisième planche essayée, puis retirée (Gemini n° 2)

Une troisième planche, demandée à Gemini pour les seules directions sud, nord,
ouest et est, a remplacé quelque temps les marches de la première : quatre
foulées retenues par direction, un pied devant puis l'autre, RIFE entre
chaque paire, la rangée de face et de dos couvrant deux cycles (l'atlas peut
annoncer une distance par rangée, `cycles`, lue par `imageDeMarche`). Comparées
image par image, ces marches sont **moins vivantes** que celles de la première
planche : jambes droites sur presque toutes les images, genoux jamais levés,
bras immobiles — l'interpolation en fait un glissement plutôt qu'une marche,
là où la première planche lève le pied et balance les bras. Les marches de la
première planche sont donc de retour ; l'essai est documenté ici pour ne pas le
refaire, et la mécanique de distance par rangée reste dans le moteur.

Le découpage des planches ne dépend plus de leur mise en page
(`decoupe-planche.py`) : les cartouches de légende se reconnaissent à leurs
longues lignes de pixels sombres d'un seul tenant, les traits de séparation à
leur longueur, et les numéros sous les pieds sont écartés parce qu'ils sont
entièrement sous la boîte du personnage ; les blocs de colonnes et les rangées
se déduisent des trous entre les boîtes. Vérifié sur la planche des outils : ses
48 sprites ressortent tels quels.

Les images Gemini sont **moins nettes** que celles de la première planche :
mesurée par la variance du laplacien sur les images clés, leur netteté valait la
moitié de celle des rangées d'origine (2 300 à 3 000 contre 4 700 à 6 800), qui
avaient reçu le « peps » des autres illustrations (masque flou, saturation,
contraste — voir plus bas) alors que les rangées Gemini ne l'avaient pas eu. Le
même traitement, case par case, les ramène au niveau des autres (5 700 à
7 400).

### Des pas intermédiaires (RIFE)

Six à huit poses par foulée, cadencées sur la distance, font trois à six
images par seconde en jeu : l'œil voit les sauts. Plutôt que de redessiner,
`fabrique-villageois-rife.py` intercale **deux images entre chaque paire de
poses successives** avec RIFE (*Real-Time Intermediate Flow Estimation*,
Huang et coll. 2020, licence MIT — le binaire `rife-ncnn-vulkan`, modèle
v4.6, tourne sur processeur via lavapipe). Couleur et transparence sont
interpolées séparément : la couleur composée sur gris moyen, l'alpha en
niveaux de gris, puis les deux sont recombinés ; les images sont rembourrées
à un multiple de 32 px, sans quoi le binaire écrit de travers. Avant cela,
les miettes détachées sont effacées et les rangées de profil sont remises
dans l'ordre le plus lisse (cycle de moindre écart entre images successives,
départ pieds joints). Résultat : S et N 18 images, O et E 24, et la marche
chargée (« porter ») 12 — dont trois intercalaires ratés, à demi transparents
(images 2 à 4), que le jeu ne joue pas ; repos, cueillir et construire restent
à quatre.
Atlas, à cette étape, de 24 colonnes × 8 rangées de 55×86 ; avec les trois
outils, 24 colonnes × 11 rangées de 99×87 (2376×957).

## L'éclaireur

La planche tient huit orientations × quatre foulées d'un cavalier à la lance,
lues du nord au nord-ouest dans le sens horaire ; l'atlas garde cet ordre et
le jeu remet chaque secteur sur sa ligne (`lignes` de la déclaration). La
transparence est fournie, renormalisée (99e centile → 255), et le voile
d'alpha autour des figures retiré sous 48. Chaque image est posée au bas de
sa case, centrée : le sabot le plus bas fait la ligne des pieds. Un cavalier
vu de face fait **54 px monde** — plus grand qu'un homme à pied (44), comme il
se doit — atlas à 2× avec le peps : 424×888, **145 Ko**. La cape et le tapis de
selle sont bleu franc et basculent ; la robe du cheval, brune, ne bouge pas —
le test le vérifie sur ses pixels.

## Le troupeau

Le cerf, la biche et le cochon (`troupes/cerf…`, `troupes/biche…`, `troupes/cochon…`, et dans `vue360/` leurs modèles)
sont sculptés, peints, animés et rendus dans l'atelier Blender du dépôt (`atelier-blender/scripts/betes.py`), sans
image ni modèle de tiers. Les allures reprennent le moteur de pas du cheval (`allures.py`). Les anciennes planches
dessinées, `cerf.webp` et `cochon.webp`, restent dans le dossier sans plus servir au jeu.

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

## Deux essais de 3D : le chevalier KayKit

Question de l'auteur : un modèle 3D peut-il entrer dans le jeu en restant 3D ?
Deux réponses, jouables côte à côte dans le menu de pause, sur le milicien. En
attendant le modèle de l'auteur, elles utilisent le **chevalier KayKit
Adventurers** de Kay Lousberg (domaine public, CC0) : 6 952 triangles, une
texture en dégradés, un squelette et 76 animations.

**Le modèle.** Des quinze pièces du fichier, dix servent : corps, tête, bras,
jambes, casque, cape, l'épée à une main et le bouclier rond — les autres armes
et boucliers, et une sphère d'aide, sont écartés. Trois animations : la course
`Running_B`, le repos `Idle` et le coup `1H_Melee_Attack_Chop`. Pourquoi la
course plutôt que la marche : ce chevalier a les jambes très courtes (bassin à
0,35 unité), et mesurée sur l'animation — excursion avant-arrière d'un pied par
rapport au bassin —, sa marche parcourt 0,7 unité par cycle : à la vitesse du
milicien (une case par seconde), elle devrait jouer 1,7 fois trop vite ou
patiner ; la course, 1,1 unité par cycle, tient la vitesse du jeu à son tempo
d'origine. Le cycle est calé sur la distance, comme toutes les marches du jeu :
20 px monde par foulée.

**3D précalculée.** Blender tourne sans écran, en module Python (`bpy` 4.2) :
import du glTF, caméra orthographique à 35° au-dessus de l'horizon regardant le
nord (le personnage tourné vers le sud fait face au joueur, comme la case 0 de
tous les atlas), soleil au nord-ouest et ciel pour les ombres, rendu Cycles
(24 échantillons, débruité) sur fond transparent, espace colorimétrique
« Standard » pour garder les couleurs de la texture. Huit directions, le
squelette tourné de 45° à chaque fois — le glTF s'importe en quaternions, il
faut repasser en angles d'Euler pour que la rotation compte. 288 images de
128×128 en 70 s, montées en un atlas de 2 048×3 072 (415 Ko en WebP) : rangées
0-7 la course, 8-15 le repos, 16-23 le coup ; l'ancre des pieds est la
projection de l'origine du modèle (64 ; 91,6). Pas de « peps » : le rendu est
net d'origine, et doit se superposer au rendu en direct. La couleur d'équipe
est la règle du lancier : cape et bouclier rouges d'origine, basculés en bleu
pour le joueur (fenêtre 338°–14°), la peau orangée épargnée.

**3D en direct.** three.js 0.186, réduit par esbuild à ce que le jeu utilise —
rendu WebGL, lumières, mixeur d'animations, chargeur glTF, clonage de squelette
— en un module de 614 Ko (159 Ko compressé), sa licence MIT conservée en fin de
fichier. Chaque unité a son clone du modèle, son mixeur et sa scène ; son
animation n'a pas d'horloge propre : le jeu lui dicte la course selon la
distance parcourue, le repos selon l'horloge, le coup selon le rechargement de
l'arme — les mêmes règles que l'atlas. La caméra et le cadrage sont ceux de
l'atlas, et l'éclairage est étalonné sur le rendu Blender : même pose, même
case, couleur moyenne (124, 129, 136) contre (125, 130, 137). La texture de
l'autre camp est recolorée au chargement par la même fonction que les atlas.

**Vue à 360°.** three.js 0.188 réduit par esbuild à ce qu'elle utilise (`js/vendor/trois-vue.min.js`, 535 Ko), licence
MIT conservée en fin de fichier (trois constantes, `FloatType`, `NearestFilter` et `RGBAFormat`, ont été ajoutées à la main à sa liste
d'exports). Les modèles sont allégés avec meshoptimizer (MIT), qui n'est pas livré.
