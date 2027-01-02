# Anciens dessins

Les premiers personnages du jeu : planches dessinées, pixel art, essais du chevalier
KayKit. **Le jeu ne s'en sert plus** depuis la fin décembre 2026 : tous ses personnages
sont modélisés et rendus dans Blender (`atelier-blender/`). Ils restent ici pour
mémoire, avec la façon dont ils avaient été découpés. (Les chemins et les noms de
fonctions cités datent de l'époque où ils servaient.)

| Fichier | Contenu | Origine |
| --- | --- | --- |
| `heros.webp` | Chevalier en pied, vue de face | Planche de personnage générée par l'auteur du dépôt, découpée et détourée pour le jeu |
| `defaite.webp` | Le chevalier à terre (dernière image de l'animation de mort) | idem |
| `chevalier.webp` | Atlas des **huit orientations** du chevalier, style « peint » du milicien | idem |
| `milicien-marche.webp` | Cycle de marche du chevalier, **huit orientations × huit images** (64 cases de 51×76), style « animé » du milicien | Planche de cycle de marche fournie par l'auteur du dépôt |
| `cerf.webp`, `cochon.webp` | Anciennes planches dessinées du cerf et du cochon : le jeu ne s'en sert plus (voir « Le troupeau ») | Planches générées par l'auteur du dépôt |
| `villageois.webp` | Le **villageois** : marche en quatre orientations dessinées (sud, nord, ouest, est ; en diagonale, la cardinale la plus proche), repos, cueillir, construire, porter, bûcheron, mineur, boucher ; 99×87 par case, pas intermédiaires interpolés | Marche et poses de la planche de l'auteur du dépôt (ChatGPT), outils d'une planche Gemini ; fond retiré par rembg (voir plus bas) |
| `eclaireur.webp` | L'**éclaireur** : cavalier à la lance, huit orientations × quatre foulées, 106×111 par case | Planche générée par l'auteur du dépôt, livrée avec sa transparence |
| `lancier.png` | Atlas des **huit orientations** d'un homme d'armes en pixel art, sprite du lancier | GIF animé fourni par l'auteur du dépôt (48×48, 8 images, fond déjà transparent) |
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
