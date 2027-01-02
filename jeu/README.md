# 🏰 Au doigt et à l’œil (« Rule of Thumb » hors de France)

Un jeu de stratégie en temps réel inspiré d'Age of Empires, **jouable au doigt**
dans n'importe quel navigateur moderne. Pas de moteur de jeu, pas de bibliothèque
(three.js ne sert qu'à la vue à 360° et à un style d'essai) :
~10 600 lignes de JavaScript, du Canvas 2D, des pictogrammes vectoriels et 1,6 Mo
d'illustrations et de textures — dont les cycles de marche du milicien, du
villageois, de l'éclaireur, du cerf et du cochon.

## Lancer le jeu

Le jeu utilise des modules ES : il lui faut un serveur HTTP (l'ouvrir en
`file://` ne marchera pas).

```bash
cd jeu
npm start                      # ouvre http://localhost:8080
# ou, sans npm :
python3 -m http.server 8080    # puis ouvrir http://localhost:8080/index.html
```

Sur un téléphone : ouvrez l'URL, puis « Ajouter à l'écran d'accueil ». Le
*service worker* met tout en cache, le jeu fonctionne ensuite **hors ligne**.
Les troupes des Gorvaks et des Astréens, trente-deux de plus, arrivent après coup, une fois le jeu ouvert
(`PLUS_TARD`, `sw.js`) : la première ouverture n'en est pas alourdie.

## Formats de partie, vitesse et sauvegarde

Six réglages se choisissent sur l'écran d'accueil, avant de lancer la partie :
votre civilisation, celle de l'adversaire, le format, la difficulté, la taille
de la carte et la vitesse de jeu.

**Huit civilisations.** Les **Atlantes** (peuple de la mer : marbre blanc, toits
bleus, tridents), les **Solariens** (peuple du désert : grès ocre, toits en
terrasse, disques solaires), les **Gorvaks** (des orques, peuple des marais : os, peaux de
bêtes et rondins), les **Astréens** (des mages, peuple des étoiles : tours blanches, toits
violets, cristaux) les **Boréens** (peuple du grand Nord : longues halles, dragons sculptés,
fourrures, drakkars), les **Sans-Repos** (une armée
de squelettes que son nécromancien relève : cryptes, pierres tombales, feux verts), les **Kazéens** (des samouraïs : châteaux aux toits relevés,
cerisiers, jonques, un long dragon à la perle) et les **Océlans** (un peuple de la jungle :
pyramides, guerriers-jaguars, sarbacanes, un serpent à plumes). Une civilisation change ce que l'on voit, ce que
l'interface nomme — et la façon de jouer (voir « Les peuples se jouent
autrement », plus bas) ; les prix, les âges et les bâtiments restent les mêmes
pour tous. Les Solariens ont leurs treize bâtiments (Palais du
Soleil, Cour des Gardes, Grenier à dômes, Temple du Soleil…) et toutes leurs
troupes à eux : le Fellah (l'ouvrier), le Garde à coiffe rayée, le Lancier,
l'Archer, l'Arbalétrier au crâne rasé sous son bandeau, l'Archer monté sur un
cheval clair au plumet, le Chacal dressé (leur éclaireur), le Méhariste sur
son dromadaire (leur cavalerie lourde), le Garde masqué à tête de chacal (leur
élite), le Prêtre du Soleil et son sceptre, le Pavoisier, le Frondeur, le
Sapeur, les deux engins en bois blond cerclé de bronze doré — et le **Sphinx**,
lion à tête de pharaon, qui tient chez eux le rôle de l'Hydre (mêmes chiffres,
autre nom, autre portrait, sa propre fiche : `FICHES_CIV`, `js/fiches-troupes.js`).
Seul le Mercenaire atlante garde, à dessein, l'allure atlante. Les Solariens, les
Gorvaks, les Astréens, les Boréens, les Sans-Repos, les Kazéens et les Océlans ont tout à eux — bâtiments, chantiers, port, seize troupes
chacun, montures, machines et créature (le **Sphinx**, le **Troll des marais**, le
**Dragon des étoiles**, le **Géant de givre**,
le **Dragon d’os**, le **Dragon à la perle**, le **Serpent à plumes**) —, nés dans l'atelier Blender : leurs planches sont livrées
toutes faites (`PLANCHES_DES_PEUPLES`, `js/modele3d.js`). Le style choisi au menu de
pause n'agit que sur les troupes atlantes, et son message le dit (`troupesSelonStyle`,
`js/sprites.js`). Seuls l'ouvrier et l'éclaireur se chargent au lancement ; les
planches d'une autre troupe se chargent quand on la commande (`prevoirTroupe`,
`js/sprites.js`). La civilisation
est un champ du joueur (`player.civ`, voir `CIVILISATIONS` dans `js/config.js`),
gardé par la sauvegarde ; l'image d'un type se cherche par `spriteDe(type, civ)`
(`IMAGES_CIV`, `js/sprites.js`) avec repli sur l'image atlante, son nom par
`nomDe(type, civ)`. Le tissu bleu roi de chaque peuple est la couleur d'équipe :
le joueur 1 le porte en rouge, quelle que soit sa civilisation.

| Format | Durée | Ce qui change |
| --- | --- | --- |
| ⚔ **Escarmouche** | **5 min chrono** | Pas d'installation : on se bat tout de suite. Départ à l'**Âge Féodal** avec 5 ouvriers, **1 000 vivres, 1 000 bois et 500 or** en réserve, **une caserne déjà bâtie** et toute la population offerte (30 places, pas une maison à poser), sur la carte **minuscule** (48 cases, deux fois plus petite que celle d'Express). L'ordinateur ne bâtit qu'une archerie et met tout le reste en soldats ; il attaque dès la première minute (1 min 30 de trêve en Facile). **Raser le Centre-Ville adverse** gagne ; sinon, à cinq minutes, **le meilleur score l'emporte**. En partie classée, son coffre est tiré dans une table **un cran en dessous** de celle des autres formats (`sources.parFormat` des réglages) : victoire 35/40/20/5, défaite 75/20/5/0 |
| ⚡ **Express** | **10 min chrono** | Départ à l'**Âge Féodal** avec 7 villageois, des ressources garnies et de la place pour produire tout de suite, petite carte, population plafonnée à 40, IA agressive dès la première minute. **Raser le Centre-Ville adverse met fin à la partie sur-le-champ** (il y est deux fois moins résistant) ; sinon, au temps écoulé, **le meilleur score l'emporte** |
| ⚑ **Prise de positions** | 10 à 12 min (15 au plus) | La carte et le départ d'Express, avec **trois positions** sur la ligne du milieu, à égale distance des deux camps : un monument à bannière dans un cercle de 3 cases. On **prend** une position en y tenant des soldats seuls pendant **10 secondes** (ni ouvriers ni soigneurs ; tant que les deux camps sont dans le cercle, rien ne bouge ; une prise abandonnée se défait au même rythme) ; elle reste à son camp, même vide, jusqu'à ce que l'autre la reprenne. Chaque position tenue rapporte **1 point toutes les 5 secondes** : **le premier à 200 gagne**. Raser le Centre-Ville adverse gagne aussi (il y garde tous ses points de vie) ; à quinze minutes, le meilleur total l'emporte. L'ordinateur envoie chaque vague tenir la position la plus proche qui n'est pas à lui, y laisse ses soldats de garde, et ne marche sur la base que s'il les tient toutes. Réglages : `positions` du format (`nombre`, `rayon`, `prise`, `pas`, `but`) |
| 👥 **2 contre 2** | 15 à 20 min | Quatre camps, **deux équipes de deux**, une base par coin (les alliés du même côté). Départ à l'Âge Féodal, 30 de population par camp. Les alliés ne se frappent pas, **partagent leur vue**, et l'on ne peut pas viser ce qui est à son allié. **Une équipe est battue quand les bâtiments principaux de ses deux membres sont tombés** (un camp à terre garde ses troupes, qui se battent encore) ; à vingt minutes, la meilleure **somme des deux scores** l'emporte. Aujourd'hui le joueur tient une place et l'ordinateur les trois autres ; il peut donner trois consignes à son allié : **Attaque ici**, **Défends-moi** (ses soldats au camp viennent tenir la base du joueur 3 minutes), **À toi de voir**. Une consigne attend 2 minutes que l'allié ait des soldats, et le jeu dit ce qu'il en fait (combien partent, ou pourquoi aucun). Jamais classé, pas de coffre : le résultat dépend de l'allié |
| 🏰 **Classique** | 20 à 30 min | La partie complète : trois âges, population 60, victoire par conquête (tous les bâtiments **et** villageois adverses) |

Le score d'une partie Express : *ressources récoltées + 10 par unité vivante +
25 par bâtiment debout*. Il s'affiche sur l'écran de fin, et le compte à rebours
remplace le chronomètre en haut de l'écran (il rougit dans la dernière minute).

Mesuré sur huit parties IA contre IA (difficulté Normal) : **toutes vont au
bout des dix minutes et se jouent aux points** — aucune IA ne rase le
Centre-Ville adverse, maintenant que plus aucun villageois ne reste figé
devant un dépôt (avant cette correction, deux parties sur huit finissaient
par la chute d'un Centre-Ville). Un joueur qui masse ses troupes peut, lui,
finir bien plus tôt.

La **vitesse de jeu** — Tranquille 75 %, Normal 100 %, Rapide 150 %, Blitz 200 % —
multiplie le nombre de pas de simulation par seconde réelle. Elle se change
aussi en cours de partie depuis le menu pause, et le réglage est conservé d'une
partie à l'autre. Le pas de temps, lui, ne bouge pas : la simulation reste
déterministe quelle que soit la vitesse.

**La partie se sauvegarde toute seule**, toutes les 30 secondes et dès que
l'onglet passe en arrière-plan (un appel qui arrive, un écran qui s'éteint). Au
retour, l'écran d'accueil propose **Reprendre la partie** avec son format, son
âge et son chrono. Une partie finie ou abandonnée efface sa sauvegarde.

### Les défis et les scénarios

Un **scénario** est une partie écrite d'avance (`js/scenarios.js`) : il emprunte un format, en change ce
qu'il veut, et peut avoir son but à lui. Ses briques : des **vagues** écrites (l'heure, les troupes, la
porte de la carte par où elles entrent), un **monstre-chef** (une troupe aux points de vie fixés, qui
change quand sa vie passe sous un seuil : il appelle des soldats, il frappe plus vite), un **camp** d'en
face (bâti et gardé, où personne ne forme rien), un **but** (tenir toutes les vagues, abattre le monstre,
récolter, raser le camp) et **trois buts à étoile**. La tuile « Campagne et défis » de l'accueil ouvre leur
écran (`js/defis-ecrans.js`).

| Défi | Ce que c'est |
| --- | --- |
| **Tenir le Fort** | Survie : douze vagues, une par minute, de plus en plus fortes ; la dernière amène une Hydre. Personne ne bâtit en face. Étoiles : voir arriver la vague 6, la vague 9, tenir les douze. Le record garde la plus haute vague |
| **Le réveil de l'Hydre** | Monstre-chef : une Hydre de 2 000 points de vie, dessinée une fois et demie plus grande, qui appelle quatre soldats sous les deux tiers de sa vie et enrage sous le tiers. À abattre en moins de 8 minutes. Le record garde le meilleur temps |
| **Le défi du jour** | Tiré de la date, le même pour tous, sans serveur : la carte change chaque jour, la règle suit le jour de la semaine — dimanche le monstre-chef, lundi « Tous à pied » (aucune cavalerie), mardi « Mur de lances », mercredi « Fourmilière » (15 ouvriers au départ), jeudi « Tir groupé », vendredi « Palais de papier » (bâtiments principaux au quart de leur vie), samedi la Survie en huit vagues |

Une **étoile** rapporte 20 points de saison (`defis.points` des réglages) : la première fois pour un
scénario qui porte un nom, une fois par jour pour le défi du jour — jamais d'Éclats ni de coffre. Une
partie de scénario ne compte ni au classement ni au palmarès ; elle se sauvegarde et se reprend comme
une autre (ses vagues lancées, la vie et l'humeur de son monstre). Contre des vagues, seules les troupes
du joueur jouent à leur niveau ; contre l'ordinateur (un défi fait d'une règle), il a la force de la ligue.
Les vagues, les points de vie du monstre et les seuils des étoiles sont des **valeurs de départ**, réglées
sur des parties où un ordinateur tenait la place du joueur : à revoir en jouant.

### La campagne

Un **chapitre** est une suite de scénarios qui se racontent. Le premier, **« La rive d'en face »**, a trois
missions gratuites, trois façons de jouer :

| Mission | Ce qu'on y fait | Réglages |
| --- | --- | --- |
| 1. **Pied à terre** | Récolter 800 de nourriture en moins de 7 minutes, pendant que des maraudeurs passent trois fois | Départ d'Express. Étoiles : y arriver, en moins de 6 minutes, en perdant moins de 2 unités |
| 2. **Le camp d'en face** | Aller raser un camp de l'autre côté de la carte : une caserne, une archerie, une tour, six gardes. Des maraudeurs en sortent toutes les 100 secondes | Départ d'Escarmouche, 10 minutes. Les bâtiments du camp tiennent la moitié de leurs points de vie (`camp.vie`). Étoiles : le raser, en moins de 8 minutes, en perdant moins de 12 unités |
| 3. **Ce que le camp gardait** | Abattre le monstre du peuple d'en face, 2 000 points de vie, qui arrive à 2 minutes avec des renforts | 9 minutes. Le monstre garde ce que son peuple lui donne (`chef.duPeuple`) : le Sphinx balaie, l'Hydre se soigne. Étoiles : l'abattre, en moins de 7 minutes, avec le bâtiment principal à moitié de sa vie |

Elle se joue **avec le peuple du joueur, contre l'autre** (`civAdverse: 'autre'`) : un Atlante affronte les
Solariens et leur Sphinx, un Solarien les Atlantes et leur Hydre. Le récit le dit — dans une phrase, `{0}`
est le peuple d'en face et `{1}` son monstre (`recitDe`) — et c'est le prêtre ou la prêtresse du peuple du
joueur qui raconte : trois phrases avant la partie (l'écran de la mission), deux après la victoire (l'écran
de fin, suivi du bouton de la mission suivante).

Une mission **s'ouvre quand la précédente est gagnée** (sa première étoile, toujours « gagner ») ; l'ordre et
ce que le chapitre donne sont des réglages (`campagne`, `js/progression-config.js`), ses noms et son récit
sont avec les scénarios (`CHAPITRES`, `SCENARIOS`, `js/scenarios.js`). Le profil ne garde rien de plus que
pour un autre scénario : étoiles, record, parties (`etatDeLaCampagne`, `scenarioOuvert`,
`js/progression.js`). Chaque étoile rapporte ses 20 points de saison, une fois. Le chapitre fini donne le
titre **« Découvreur »**, ses neuf étoiles sa suite, **« de la Rive »** (collection « La Campagne ») : de
l'apparence, jamais d'Éclats, et rien de la campagne ne se vend.

**Régler une mission** : `npm run missions` (`outils/missions.mjs`) la fait jouer par un ordinateur assis à
la place du joueur, et note ce qui arrive minute par minute. C'est un repère, pas une mesure de difficulté —
un ordinateur partage sa récolte entre les trois ressources et ne sait pas attaquer ce qui tire ; l'outil
sait donc lui imposer une répartition d'ouvriers (`--ouvriers 80,15,5`) et un assaut groupé (`--assaut 14`).
Ce qu'il a donné : la mission 1 se gagne en 5 min 06 à 5 min 28 avec des ouvriers mis sur la nourriture, et
se perd de peu (740 sur 800) en récoltant de tout ; la mission 2 se gagne vers 7 min 40 avec un assaut de
quatorze soldats, et pas avec dix ; la mission 3, l'ordinateur la gagne entre 7 min 43 et 8 min 34 selon le
peuple, son bâtiment principal entre 20 et 50 %. Ce sont des **valeurs de départ**, à revoir en jouant.

**Ajouter une mission ou un chapitre** : une entrée dans `SCENARIOS` avec son `chapitre` et son `recit` (un
identifiant en lettres seules : le profil n'en garde pas d'autre), le chapitre dans `CHAPITRES` et dans
`campagne.chapitres`, ses phrases dans les cahiers `partie` des langues. Tests :
`node test/campagne.test.js`.

### Les peuples se jouent autrement

Tout est dans `CIVILISATIONS` (`js/config.js`) : une devise, des traits que l'accueil montre sous le peuple
choisi (« Ses atouts ») et que l'aide de la partie rappelle, et ce que les règles en font.

| | Atlantes — « Ils tiennent. » | Solariens — « Ils vont vite. » |
| --- | --- | --- |
| Dès le départ | Bâtiments à **+20 %** de points de vie ; tours qui tirent **1 case** plus loin | Fellahs, Chacals dressés et Méharistes **10 %** plus rapides |
| Le monstre du Temple | L'**Hydre** mord trois ennemis et **se soigne seule** : 3 points de vie par seconde, cinq secondes après le dernier coup reçu | Le **Sphinx** frappe **tous** les ennemis devant lui (`World.balayer`), et ne se soigne pas |
| Technologie propre (Forge, Âge Féodal, 200 nourriture et 100 or) | **Écailles profondes** : +10 points de vie à l'infanterie | **Marche du Soleil** : +10 % de vitesse à toute l'armée |

| | Gorvaks — « Ils cognent fort. » | Astréens — « Ils frappent de loin. » |
| --- | --- | --- |
| Dès le départ | Cogneurs, Embrocheurs et Briseurs : **+1** attaque ; bâtiments à **−8 %** de points de vie | Mages et Arcanistes tirent **1 case** plus loin ; eux et les troupes au corps à corps ont moins de points de vie |
| Le monstre du Temple | Le **Troll des marais** écrase un ennemi à la fois, d'un coup énorme, et démolit les murs | Le **Dragon des étoiles** crache son feu à 4 cases |
| Technologie propre | **Rage du clan** : +3 attaque aux troupes blessées (sous la moitié de leurs points de vie) | **Chaîne d'éclairs** : chaque tir rebondit sur un deuxième ennemi |

L'ordinateur solarien forme davantage de montures à l'Âge des Châteaux ; aux deux premiers âges, il forme
ce que forment les autres. Le monstre-chef d'un scénario reste la troupe du jeu : ni soin ni balayage —
sauf celui de la campagne, qui est le monstre de son peuple (`chef.duPeuple`).

**L'équilibre se mesure**, il ne se devine pas : `npm run peuples` fait jouer les peuples deux à deux, entre
ordinateurs, chaque carte deux fois en échangeant les places. Sans aucun trait, le résultat est
exactement moitié-moitié. Les traits ci-dessus tiennent dans l'écart du bruit ; ceux qui en sortaient ont
été écartés — une portée en plus pour le bâtiment principal des Atlantes (98 % de victoires en Express) ou
une tour offerte au départ (100 %) : l'ordinateur ne sait pas attaquer ce qui tire ; des chantiers 20 % plus
rapides pour les Solariens (70 %). C'est une mesure entre ordinateurs : elle dit que les règles ne penchent
pas, pas que les peuples sont aussi agréables à jouer — cela se juge en jouant.

## Comment on joue

| Geste | Effet |
| --- | --- |
| Glisser un doigt | Déplacer la vue |
| Pincer à deux doigts | Zoomer / dézoomer |
| Toucher une unité | La sélectionner |
| Double tap sur une unité | Sélectionner toutes celles du même type à l'écran |
| Appui long puis glisser | Sélection rectangulaire |
| Toucher le sol / un arbre / un ennemi (avec une sélection) | Ordre contextuel : se déplacer, récolter, construire, attaquer |
| Bouton **Construire** (marteau et clous) puis toucher la carte | Poser un bâtiment |
| Barre des **ouvriers** en bas | Voir qui fait quoi · toucher un métier pour sélectionner le groupe |
| Pastilles **Agressif · Défensif · Tenir · Passif** | Attitude de combat de la sélection (voir plus bas) |
| Bouton **Abriter** (une porte) puis un abri | Mettre la sélection à l'abri · la **Cloche** met tous les villageois à couvert |
| Toucher un chantier (villageois sélectionné) | L'y affecter — même geste que pour le bois ou la nourriture |
| Bouton **Ouvriers** (trois silhouettes) | Panneau d'affectation : − / + pour déplacer un ouvrier d'un poste à l'autre, **chantiers compris** |
| Bouton **Détruire** puis **Confirmer** (dans les trois secondes) | Raser un de ses bâtiments — deux appuis, pour qu'un doigt qui visait « Ralliement » ne rase pas le Centre-Ville |

Le pointage est **tolérant** : inutile de viser au pixel près. Un appui à moins
d'une case d'un ennemi, d'un arbre ou d'un filon vise la bonne cible. Et quand
vos troupes sont sélectionnées, un ennemi sous le doigt l'emporte sur un allié —
dans une mêlée, l'intention est d'attaquer, pas de changer de sélection. Un
appui franc sur l'un de vos bâtiments le sélectionne quand même : en plein raid,
il faut pouvoir continuer à produire. Deux exceptions, où l'intention ne fait
aucun doute : un **chantier** ou une **ferme** touchés avec des villageois en
main les envoient travailler (double tap pour sélectionner le bâtiment).

### Comportement des unités : les principes d'Age of Empires

Les personnages se conduisent selon les mêmes règles que dans AoE II.

**Attitudes de combat.** Chaque unité en a une, réglable d'un doigt sur la
sélection :

| Attitude | Comportement |
| --- | --- |
| **Agressif** | Engage tout ennemi en vue et le poursuit jusqu'à 9 cases de son poste |
| **Défensif** | Engage ce qui approche, ne s'éloigne pas de plus de 4 cases, puis revient |
| **Position tenue** | Ne bouge jamais : ne frappe que ce qui entre à portée d'arme |
| **Sans attaque** | N'attaque jamais de sa propre initiative |

Les soldats démarrent en *agressif*, les villageois en *sans attaque* — mais un
villageois rend les coups à un autre villageois, comme dans AoE.

**Poursuite bornée.** Une unité qui choisit sa cible elle-même ne se laisse
jamais entraîner à l'autre bout de la carte : passé la limite de son attitude,
elle abandonne et regagne son poste. Un ordre d'attaque donné par le joueur,
lui, est suivi sans limite.

**Garnison.** Le Centre-Ville (15 places) et les tours de guet (5) abritent
villageois, fantassins et archers. À l'intérieur, les unités sont hors d'atteinte
et se soignent, et **chaque occupant ajoute une flèche** à la salve du bâtiment :
un Centre-Ville vide ne tire pas, un Centre-Ville plein est une forteresse. Si le
bâtiment tombe, la garnison périt avec lui. Le bouton **Cloche**
envoie tous les villageois s'abriter d'un coup ; un second coup renvoie chacun à
son poste — le gisement, la ferme ou le chantier qu'il avait quitté —, y compris
ceux qui couraient encore vers l'abri. Pour abriter une sélection précise, le
bouton **Abriter** puis un appui sur le refuge (des soldats se réfugient d'un
simple appui sur l'abri).

**Déplacement en groupe.** Une armée avance au rythme de son unité la plus
lente : un bélier ne se fait plus distancer par les éclaireurs. Un ordre donné à
une seule unité lui rend sa vitesse propre.

**Chantiers.** Plusieurs bâtisseurs accélèrent la construction, avec un
rendement décroissant : quatre villageois valent 2,8 villageois, pas 4.

### Le déplacement : le chemin se lisse en marchant

Le chercheur de chemin (A*, huit directions) raisonne sur des **centres de
cases**. Une unité, elle, occupe un carré de dix pixels et ne se trouve à peu
près jamais au centre de sa case. Toute la difficulté du déplacement tient dans
cet écart, et la première version s'y est prise les pieds : le chemin était
lissé une fois pour toutes en vérifiant la ligne droite *entre centres*, puis
chaque point de passage était validé à 17 px de son centre — sans y être entré.
L'unité visait alors le nœud suivant depuis une case d'où la ligne droite était
bouchée, glissait du mauvais côté le long du mur, ne progressait pas,
recalculait au bout de 0,8 s… et retombait sur le même chemin. **C'était le
« personnage coincé »** : jusqu'à cent recalculs pour un seul ordre.

Désormais l'unité garde la suite **complète** des cases, et lisse elle-même à
chaque pas, **depuis sa position réelle et avec son gabarit** : elle vise le
nœud le plus lointain qu'elle peut atteindre en ligne droite sans accrocher,
coupe les angles quand c'est ouvert, passe de centre en centre quand c'est
étroit. Entrer dans la case d'un nœud le valide — pas le frôler. Si rien n'est
visible devant (poussée hors du couloir par ses voisines), elle cherche
derrière ; si rien nulle part, elle avance en aveugle et recalcule vite, un
nombre borné de fois. Un dernier nœud se rejoint au centre, et à portée de
bras d'un gisement ou d'un dépôt on marche droit dessus plutôt que de
redemander un chemin qui reviendrait vide.

Deux protections de plus : poser un bâtiment sur des unités les **pousse
dehors** (avant, la grille se bloquait sous leurs pieds et plus aucun pas ne
leur était permis), et une unité qui se retrouve malgré tout dans une case
bloquée en ressort d'elle-même au premier pas.

Le banc de mesure — plusieurs centaines d'ordres tirés au hasard vers des cases
atteignables, sur trois tailles de carte, seul et en groupe — est passé de
**11 échecs sur 32** ordres en carte moyenne à **zéro**, avec au plus trois
recalculs par ordre. Et sur une même partie de 16 minutes entre deux IA, le
joueur récolte **50 % de plus** : les villageois coincés bridaient l'économie.

### Plus aucune unité figée

Une partie jouée de bout en bout, dans un vrai navigateur, a pourtant montré
des villageois plantés des minutes devant un dépôt, sac plein, et une cloche
qui laissait quatre villageois dehors pour de bon. Chaque cause a été
reproduite, corrigée, et garde son test :

- **La case d'accès.** Un bâtiment se rejoignait par la case libre de son
  pourtour la plus proche *à vol d'oiseau* — parfois une poche murée par des
  arbres ou une maison. Le chemin vise désormais tout le pourtour : la case
  la plus proche *par le chemin*.
- **L'approche finale** en ligne droite reprenait la main avant que l'unité
  ait pu demander son chemin de contournement : elle se cognait au même mur
  en boucle.
- **Le quota de recalculs** (dix par ordre) ne se rouvrait qu'aux ordres de
  marche : après dix détours dans sa vie, un villageois ne recalculait plus.
- **L'hésitation entre deux nœuds.** Poussée par un voisin contre un angle,
  une unité visait un nœud, puis le précédent, un tick sur deux : chaque pas
  la rapprochait de sa cible du moment, jamais du bout. Le progrès se juge
  maintenant sur le trajet entier, et les glissements le long d'un obstacle
  suivent le cap voulu, pas la poussée des voisins.
- **Un bâtiment posé** en travers d'un chemin (recalcul immédiat), tout
  contre une unité (corps à cheval sur le mur : on la décale d'un pixel ou
  deux), ou qui ferme une poche autour d'elle (elle en sort) ; et le point
  d'apparition d'une unité formée n'est plus jamais une poche.
- **L'IA murait ses propres dépôts**, jusqu'à son Centre-Ville, ou coupait
  un passage entre deux bosquets : elle vérifie désormais chaque emplacement.
- **La foule devant la porte** : bloqué à portée de bras par d'autres
  villageois, on livre, on bâtit ou on entre d'où l'on est — pas à travers un
  mur, cependant.

Sur sept parties IA contre IA, les épisodes « en marche sans bouger dix
secondes ou plus » sont passés de **82** (6 900 secondes cumulées) à
**zéro** ; sur douze autres parties de quatorze minutes, les unités figées
vingt-cinq secondes d'affilée, de **123** à **zéro**.

### Chantiers : file d'attente et renforts

Posez plusieurs bâtiments d'affilée : les ouvriers **terminent le chantier en
cours puis enchaînent** sur le suivant, dans l'ordre où vous les avez posés. Le
panneau de sélection d'un villageois indique combien de chantiers l'attendent.
Un appui direct sur un chantier, lui, remplace la file — vous avez changé
d'avis.

Tous les villageois sélectionnés au moment de la pose vont bâtir, et **plus ils
sont nombreux, plus c'est rapide**, avec le rendement décroissant d'AoE : un
ouvrier met 18 s pour une maison, trois en mettent 8. Le nombre d'ouvriers
affectés — ceux qui marchent encore vers le chantier compris — s'affiche sur le
chantier et dans le panneau de sélection.

**Affecter quelqu'un à un chantier**, c'est le geste de la récolte : on touche
le villageois, puis le chantier. Trois chemins mènent au même résultat :

- **au doigt** : sélection (un villageois ou dix), puis appui sur le chantier ;
- **par la barre des ouvriers** : la ligne *Chantiers* a ses **− / +** comme le
  bois ou la nourriture. Le **+** prend un inactif en priorité, sinon un
  villageois en chemin, sinon quelqu'un du métier le plus fourni, et l'envoie
  sur le chantier **qui manque le plus de bras** ;
- **par le chantier** : sélectionnez-le, puis **+1 ouvrier**.

Un double tap sur un chantier le sélectionne sans y envoyer personne (pour
suivre l'avancement ou annuler). Et le **−** de la ligne *Chantiers* retire un
bâtisseur, qui redevient disponible.

### Répartition d'un groupe sur une ressource

Sélectionnez dix villageois, touchez une forêt : chacun rejoint **l'arbre libre
le plus proche de lui**, pas le même. La zone s'élargit jusqu'à ce qu'il y ait
assez de cases pour tout le monde, les villageois déjà au travail sont comptés
(un renfort ne vient pas se coller sur un arbre occupé), et on ne double une
case que lorsqu'il n'y a plus de place ailleurs. Une notification confirme la
répartition.

Les fermes suivent la même règle, avec la contrainte d'AoE : **une ferme nourrit
un villageois**. Un groupe envoyé sur une ferme se distribue sur celles qui sont
libres.

### Ce sont vos ouvriers, c'est vous qui les affectez

Le jeu ne réaffecte **jamais** vos villageois à votre place. Quand un arbre, un
buisson ou un filon s'épuise, le villageois rapporte son chargement à l'entrepôt
puis attend vos ordres : le compteur des inactifs de la barre des ouvriers s'allume et une
notification vous prévient. De même, une ferme épuisée n'est pas replantée
d'office, et changer un ouvrier de métier ne jette jamais ce qu'il porte — il
passe d'abord livrer.

Si vous préférez le confort à la maîtrise, l'option **Réaffectation
automatique** (panneau des ouvriers) rend la main au jeu : le villageois repart seul sur
le gisement suivant. Le réglage est conservé d'une partie à l'autre. L'IA
adverse, elle, joue toujours avec l'automatisme.

Souris : clic gauche pour sélectionner ou tracer un rectangle, clic droit pour
donner un ordre, molette pour zoomer, `WASD`, `ZQSD` ou les flèches pour la vue,
`Échap` pour annuler, `Suppr` pour supprimer la sélection (un chantier est
annulé et remboursé), `Espace` pour la pause, `.` pour trouver un villageois
inactif, `H` pour revenir au Centre-Ville.

## Le jeu

- **3 ressources** : nourriture (buissons à baies, fermes, chasse au cerf, cochons), bois (forêts), or (filons).
- **3 âges** : Âge Sombre → Âge Féodal → Âge des Châteaux, chacun débloquant
  bâtiments, unités et technologies — et chacun demandant des bâtiments
  terminés en plus de son prix.
- **17 unités** : villageois, milicien, lancier, Atlante, Champion, archer,
  Arbalétrier, Archer monté, éclaireur, cavalier, bélier, Catapulte, Prêtresse,
  Hydre, Pavoisier, Frondeur et Sapeur. Chaque unité a des bonus contre
  une catégorie (le lancier mange la cavalerie, le cavalier fond sur les archers,
  le bélier démolit les bâtiments).
  - La **Prêtresse** (Temple, Âge Féodal) ne se bat pas : elle soigne d'elle-même
    l'allié blessé le plus mal en point à sa portée (8 points de vie toutes les
    2 s). Toucher une unité blessée avec une Prêtresse en main l'y envoie.
  - Le **Champion** (caserne, Âge des Châteaux) : infanterie lourde.
  - L'**Arbalétrier** (archerie, Âge des Châteaux) : un carreau lourd, de plus
    loin que l'archer, qui perce l'armure de l'infanterie ; lent à recharger.
  - L'**Archer monté** (archerie, Âge des Châteaux) : la portée d'un archer sur
    un cheval — il harcèle et s'esquive ; les lanciers le fauchent.
  - La **Catapulte** (atelier de siège, Âge des Châteaux) lance un boulet sur un
    point : dégâts de zone à l'arrivée, bonus contre les bâtiments. Un soldat
    ou un rang en marche l'esquive, et le boulet blesse aussi son propre camp.
  - L'**Hydre**, monstre à sept têtes, s'invoque au Temple à l'Âge des Châteaux
    (200 de nourriture, 200 d'or) : elle encaisse comme une escouade, mord
    jusqu'à trois ennemis par coup, et occupe trois places de population.
  - Le **Pavoisier** (caserne, Âge Féodal) : un fantassin derrière un grand
    bouclier — une flèche d'archer ou de tour ne lui ôte qu'un point de vie.
    Lent, il frappe peu.
  - Le **Frondeur** (archerie, Âge Féodal) : un tireur sans or, dont la pierre
    porte +6 contre les archers, les arbalétriers et les archers montés (un
    bonus par type de cible, `bonusType` : l'Archer monté est de la cavalerie).
  - Le **Sapeur** (caserne, Âge des Châteaux) : rapide, +10 contre les
    bâtiments et +8 contre les engins de siège ; 35 points de vie, sans armure.
    Ces trois-là se débloquent aux ligues 6 à 8 (voir le classement).
- **13 bâtiments** : Centre-Ville, maisons, moulin, camps de dépôt, fermes,
  caserne, archerie, écurie, atelier de siège, forge, Temple de l'Hydre (dès
  l'Âge Féodal), tour de guet.
- **4 technologies** : brouette, armes forgées, flèches barbelées, armure d'écailles.
- **Brouillard de guerre**, minimap, points de ralliement, files de production,
  réparation, annulation de chantier avec remboursement.
- **Attitudes de combat, poursuite bornée, garnison et cloche du village**,
  déplacement de groupe au rythme du plus lent (voir plus bas).
- **Affectation manuelle des ouvriers** : barre de répartition permanente et
  panneau d'affectation (voir plus haut).
- **Victoire** : en Classique, l'adversaire est vaincu quand il n'a plus ni
  Centre-Ville ni bâtiment militaire ; en Express, quand son dernier
  Centre-Ville tombe — sinon au score, qui compte le combat.
- **Sauvegarde automatique** et reprise, **vitesse de jeu** réglable, **formats
  de partie** (voir plus haut).

### Les cartes

L'accueil propose cinq paysages : **Îles tropicales**, **Prairie**, **Désert**,
**Toundra** et **Neige**. Ce sont des **climats** (`js/climats.js`) : ils changent
les sols, les arbres, le décor et la couleur de l'eau, dans les deux vues, jamais
les règles — une même graine donne la même partie partout. Les îles tropicales
prennent en plus le relief « Îles », et une carte plus grande que celle du format
(`tailleDeCarte`, `js/config.js`) ; la taille (de 48 à 160 cases de côté) et le
relief se changent dans les réglages, quel que soit le climat.

Dans le sable et dans la neige, les troupes laissent des traces (`js/traces.js`).

### La mer

Trois reliefs : « Terres » (les cartes de toujours, case pour case), « Côte »,
où la mer borde les deux camps, et « Îles », un archipel. Un lac assez grand
d'une carte « Terres » accepte aussi un port.

Dans l'**archipel** (`dresserLesIles`, `js/map.js`), chaque camp a son île ; une
autre, au milieu, et des îlots portent le bois et l'or ; des bancs de sable
courbes relient le tout : on va partout à pied, mais la mer raccourcit le
chemin. Et elle nourrit : trois fois plus de bancs de poissons qu'ailleurs, dont
cinq à portée de chaque port.

Le **port** ne se pose que sur une rive, et toujours de la même façon : le
bâtiment tout entier sur la terre ferme, ses pontons seuls dans l'eau. Il se
tourne de lui-même vers le large, dans l'un de ses huit sens (`capDuPort`,
`js/mer.js`) ; toucher à côté d'une rive l'y amène. Il construit trois bateaux :

- le **bateau de pêche** : on l'envoie sur un banc de poissons, il remplit son
  filet, rapporte sa pêche au port (de la nourriture) et repart tout seul ;
- la **trirème**, navire de guerre à rames et archers ;
- le **grand navire de guerre**, sa tour et sa catapulte, plus lent, pour l'eau
  profonde.

L'ordinateur arme une flotte sur « Côte » et sur « Îles ». Un port n'est pas un bâtiment
militaire : il ne fait pas tenir un camp vaincu à terre.

### Les remparts

Dès l'Âge Féodal, la carte « Mur » du menu de construction ouvre un tracé : on
fait glisser le doigt, coudes compris, et la ligne se dessine avec son prix. Elle
s'appuie d'elle-même sur l'eau, les arbres et les rochers ; les cases impossibles
sont en rouge et sautées. Un toucher sur la ligne y met un **portail** ; au doigt
levé près d'un mur ou d'un arbre voisin, la ligne le rejoint. « Bâtir » paie, et les
villageois montent les morceaux à la suite. Au bord de l'écran, la vue avance.

- le **mur** : 6 bois, 500 points de vie ;
- le **portail** : 40 bois et 10 or, 900 points de vie. Il se pose sur un mur bâti ou
  dans la ligne, s'oriente seul, s'ouvre devant les siens et leurs alliés, reste
  fermé à l'ennemi. Un bouton le verrouille : plus personne ne passe ;
- la **tour de guet** se pose dans la ligne, à la place de deux cases de mur, avec le
  même prix et la même force qu'ailleurs.

L'ennemi que le rempart arrête en fait le tour ou, s'il n'y a pas d'autre chemin,
le perce là où il passe au plus court ; béliers et sapeurs y vont bien plus vite. Un mur se répare et se
démolit comme un bâtiment, mais ne compte pas pour éviter la défaite. En Difficile,
l'ordinateur ferme lui-même son village à l'Âge des Châteaux
(`js/ai-rempart.js`) ; percé, il ne relève pas sa brèche.

### L'IA adverse

Trois difficultés, qui ne trichent pas sur les ressources : seuls changent la
vitesse de récolte de l'IA (×0,8, ×1, ×1,25), le nombre de ses villageois (14,
20 ou 26), son agressivité et, en Facile, la vitesse de ses casernes (85 %). L'IA suit un ordre de construction, répartit
ses villageois selon des quotas par ressource, met de côté le coût du prochain
âge, remplace ses fermes épuisées, défend sa base quand elle est attaquée et
lance des vagues d'assaut de plus en plus grosses. Première offensive typique :
vers la dixième minute en Normal, un peu plus tôt en Difficile, jamais avant
la quinzième en Facile ; en Express, dès la deuxième minute (4 min 30 s en
Facile) — et plus tard encore quand elle lève le pied (ci-dessous). L'IA ne pose
jamais un bâtiment qui murerait un des siens ni qui couperait un passage.

À l'Âge des Châteaux elle bâtit aussi un Temple et forme toutes les troupes du
jeu — sauf le Pavoisier, le Frondeur et le Sapeur, qu'elle ne forme que si la
partie les lui donne (voir le classement). Les unités chères ne sortiraient
jamais si les fantassins buvaient l'or au fur et à mesure : elle en « commande »
donc une à la fois et met son prix de côté — une Hydre tant qu'elle en a moins
de deux, puis un engin de siège (catapulte et bélier en alternance), et deux
Prêtresses au plus pour soigner l'armée. Attaquée chez elle, elle lâche
l'épargne et forme ce qu'elle peut.

### L'adversaire s'adapte

Un joueur a écrit : « quand je fais des parties contre l'ordi, je perds à chaque fois ». La mesure
lui a donné raison (tableau plus bas). L'ordinateur a donc un **cran**, de 0 — la force choisie, ou
celle de la ligue — à 8. Il monte de 1, puis 2, puis 2 à chaque défaite de suite, et redescend de 1 à
chaque victoire ; jamais sous zéro : gagner ne rend pas l'ordinateur plus fort que ce qu'on a choisi.
À chaque cran il récolte et forme ses soldats moins vite, s'accorde moins d'ouvriers, attend davantage
avant et entre ses vagues, qui grossissent moins. Il pense et se bat comme avant, et ses troupes ont
leurs points de vie et leurs coups habituels : l'équilibre entre les peuples n'en dépend pas.

- **Tout est dans `js/adversaire.js`** : la table des crans, la marche d'une partie à l'autre, des
  fonctions pures. Le cran vit dans le profil (`adversaire`, `js/progression.js`) ; `World` le reçoit
  dans `adouci`, et sans lui la partie est celle d'avant, au pas près.
- **Ce qui compte** : les parties classées, libres, à deux contre deux, sur une carte du joueur, et les
  défis contre l'ordinateur. Ni la partie guidée, ni les essais de troupe, ni le bac à sable, ni les
  missions aux vagues écrites d'avance (leurs étoiles ne vaudraient plus rien).
- **On ne triche pas avec** : une partie annulée, une défaite d'avant deux minutes, une partie laissée en
  plan ne comptent pas ; un abandon ne vaut une défaite qu'après trois minutes, et si l'on était mené.
- **« Difficile », choisi en partie libre, n'en reçoit qu'un, à partir du troisième.** À deux contre deux, l'allié garde
  sa force : seuls les deux d'en face s'adoucissent.
- **Un nouveau joueur** commence au cran 3, et en Facile s'il n'a rien choisi. Un joueur d'avant ce
  compteur part du cran d'un nouveau joueur, puis ses dernières parties classées (le journal du profil) sont reprises une à une.
- **Le jeu le dit** : une phrase sous le choix de la difficulté, une autre à l'écran de fin quand le cran
  change pour de bon.

**Se mesure** avec `npm run debutant` (`outils/debutant.mjs`) : un joueur simulé, qui n'a que ses doigts —
un geste toutes les quatre secondes pour « l'ordinaire », un départ en retard, des ouvriers oisifs, jamais
de retraite. C'est une hypothèse, pas un joueur : l'outil compare des réglages, il ne prédit pas le taux de
victoire d'une personne.

Victoires avant (60 parties par case, à la force d'alors) et après (des joueurs neufs qui enchaînent vingt
parties, l'adversaire s'adaptant ; 160 à 240 parties par case). « Classé » : la première ligue avant, la
montée depuis la première ligue après.

| | Escarmouche, avant → après | Express, avant → après |
| --- | --- | --- |
| Débutant, Facile | 0 % → 48 % | 27 % → 59 % |
| Débutant, Normal | 0 % → 40 % | 2 % → 50 % |
| Débutant, classé | 2 % → 54 % | 20 % → 53 % |
| Ordinaire, Facile | 55 % → 75 % | 68 % → 76 % |
| Ordinaire, Normal | 20 % → 61 % | 27 % → 58 % |
| Ordinaire, classé | 30 % → 76 % | 67 % → 66 % |
| Ordinaire, Difficile | 12 % → 30 % | 10 % → 29 % |

Ce tableau partait du cran 2. Le départ est passé au cran 3 ensuite : la toute première Escarmouche d'un
débutant, en Facile, se gagne 42 fois sur cent au lieu de 17 (24 parties par case), et celle d'un joueur
ordinaire presque toujours ; une victoire suffit à redescendre d'un cran.

Les crans 7 et 8 sont venus après : sur une échelle arrêtée à 6, un débutant sur six perdait encore neuf
Escarmouches d'affilée. Avec eux (douze débutants, vingt parties chacun), personne n'en perd plus de quatre
de suite, et ils en gagnent 54 % en Facile, 49 % en Normal.

Pourquoi il perdait : en Escarmouche, le débutant était **rasé** (neuf défaites sur dix en Normal) — la
première attaque arrive à 1 min 22, quand il a un seul soldat ; en Express, on est battu **au score**, au bout
du temps. Après, l'ordinaire ne perd presque jamais plus de trois fois de suite, sauf en Difficile. Restent
deux faiblesses connues : le débutant qui joue les Sans-Repos perd encore souvent en Escarmouche (ses vagues
de cinq squelettes ne valent que deux soldats et demi), et, à pleine force, les Astréens gagnent moins dans
les mains du joueur simulé que dans celles de l'ordinateur (`npm run peuples` les trouve à égalité).

## Les réglages d'octobre 2026

Dix relecteurs ont joué le jeu sans écran et l'ont noté (4 à 6,5 sur 10 selon
le thème). Leur avis commun : le prochain gain ne viendrait pas d'une troupe de
plus, mais d'une vingtaine de petits réglages. Les voici, par thème ; chacun a
son fichier de vérifications, et `npm test` les lance tous. Ce qui ne se voit
qu'une fois les thèmes réunis (la cloche et le Centre-Ville perdu, réparer sous
le siège de l'IA, une sauvegarde d'avant les nouveaux prix, les corps à terre et
la mémoire, le style et les civilisations, la consigne d'un ordre armé) a le
sien : `node test/reglages-integration.test.js`.

**Alerte d'attaque, armée et sélection au doigt.** Quand vous êtes attaqué, le
message « Vous êtes attaqué ! Touchez pour voir où » reste six secondes :
touchez-le, la vue va sur le lieu de l'attaque, et pendant ces six secondes un
repère rouge pulse au même endroit sur la mini-carte. Il y a une alerte par
foyer d'attaque : douze secondes de silence autour d'une alerte, mais une
attaque ailleurs sur la carte (à plus de seize cases) a la sienne, trois
secondes au moins après la précédente — un raid sur le village n'est plus masqué
par un combat au loin. Au bout de la barre des ouvriers, la pastille **Armée**
(une épée et le nombre de soldats, c'est-à-dire tout ce qui n'est ni ouvrier ni
animal) prend toute l'armée d'un toucher, où qu'elle soit, sans bouger la vue ;
un second toucher amène la vue sur le gros de la troupe. Elle est grisée sans
soldat, et montre l'abri si toute l'armée s'y trouve. Enfin, dès qu'une
sélection existe, une **croix** en haut à droite du panneau du bas la lâche —
avec la pose en cours et l'ordre armé : un appui raté ne devient plus un ordre
(au clavier, c'est toujours `Échap`). « Stop » fait aussi tomber l'ordre armé,
et la consigne d'un ordre (« Touchez la zone à attaquer ») part toujours avec
lui — elle ne reste ni après « Stop », ni dans la partie suivante. La logique de
ces trois réglages vit sans
DOM dans `js/ui.js` (`FoyersAttaque`, `armeeDe`, `toucherArmee`) et se vérifie
sous Node : `node test/reglages-alerte.test.js`, 46 vérifications.

**Des ordres qui obéissent.** Un appui au sol est un ordre de marche, suivi
jusqu'au bout quelle que soit l'attitude : c'est le geste pour sortir ses
troupes d'un combat, et l'attitude ne reprend ses droits qu'à l'arrivée. Seul
**Attaquer ici** engage ce que la troupe croise en chemin. Un soldat occupé sur
un bâtiment ne se laisse plus tuer dans le dos : frappé par une troupe ennemie,
il se retourne contre elle, et avec lui tous ceux qui attaquent le même bâtiment
— même postés sur la face opposée, hors de sa vue — ainsi que les camarades qui
le voient ; tous reprennent le bâtiment une fois la menace écartée. La riposte
n'a pas lieu en *Position tenue* ni en *Sans attaque*, ni pour les engins de
siège ; la poursuite reste bornée par l'attitude, comptée depuis l'endroit où
l'unité s'est retournée, et la règle vaut aussi pour l'adversaire. Enfin, on
**répare** et on **soigne** au doigt : des ouvriers en main, toucher un de ses
bâtiments achevés et abîmés lance la réparation ; des Prêtresses seules en main,
toucher un allié blessé lance le soin, y compris en pleine mêlée, où le blessé
passe avant l'ennemi collé à lui. Réparer sous le feu a son prix : les soldats
de l'IA qui frappent un bâtiment se retournent contre les ouvriers qui le
réparent, puis reprennent le bâtiment (`chasserLesReparateurs`, `js/ai.js`) —
sans cela un seul ouvrier, que personne ne visait, rendait le Centre-Ville
imprenable en Express. Le double tap sélectionne toujours. Mesuré
dans le moteur : six miliciens en mêlée reculent de 7,9 cases en huit secondes
sans perte (0,7 case et un mort auparavant) ; cinq miliciens sur une maison
attaqués par trois gagnent en perdant un homme (ils mouraient tous) ; six
miliciens répartis autour d'un Centre-Ville attaqués par quatre gagnent à quatre
survivants. Ces règles ont leurs vérifications dans
`test/reglages-ordres.test.js` (`node test/reglages-ordres.test.js`), qui joue
aussi le vrai toucher de `js/main.js` sur un faux écran.

**Les règles de bord, refermées (octobre).** La cloche ne regarde que les
villageois. Tant qu'un villageois dehors peut être abrité, elle abrite : elle
répartit sur tous les abris en comptant les places déjà promises (une tour
pleine, les autres vont au Centre-Ville), n'envoie que ceux qui auront une place
et dit combien restent dehors ; ceux formés pendant l'alerte sont appelés au
coup suivant sans faire sortir les autres. Quand plus personne dehors ne peut
l'être, le coup suivant lève l'alerte et ne renvoie au travail que ceux qu'elle
a appelés, chacun à son poste — ni les soldats abrités, ni un villageois mis à
l'abri à la main, qui sort par « Libérer ». Un villageois appelé dont l'abri
tombe ou se remplit court au suivant, ou reprend son poste s'il n'y a plus de
place ; « Libérer » lève l'alerte aussi bien que la cloche. Un autre ordre donné
pendant l'alerte fait oublier le poste noté. Une unité à l'abri ne prend aucun
ordre, ne compte ni dans une formation ni dans le pas d'un groupe, et les
villageois abrités ne sont ni comptés « sans affectation » ni choisis par les
boutons + (le panneau des ouvriers indique « n à l'abri »). Un chantier garde
les coups reçus : le marteau ajoute des points de vie, il ne les recalcule pas ;
achevé abîmé, il libère ses bâtisseurs — réparer est un autre ordre. Le pas du
groupe tombe à chaque nouvel ordre. Raser un de ses bâtiments
(`World.raserBatiment`) fait sortir les occupants vivants et rend la file, une
recherche et un passage d'âge en cours — au prix payé, noté avec le passage (une
sauvegarde d'avant les nouveaux prix rend l'ancien) ; détruit par l'ennemi, un
bâtiment
emporte toujours sa garnison, et un passage d'âge s'arrête si son Centre-Ville
tombe. Une file pleine refuse aussi une technologie, on ne bâtit pas sur une
carcasse, et une fondation n'éclaire que ses abords. Ces règles ont leur fichier
de tests, `node test/reglages-bugs.test.js` (60 vérifications, dont deux parties
bombardées d'ordres au hasard).

**Score, fin de partie et palmarès.** En Express, le score ne récompense plus la
seule récolte : il additionne *la moitié des ressources récoltées*, *le prix des
troupes en vie et des bâtiments achevés*, et *deux fois le prix de ce que l'on a
abattu chez l'adversaire* (troupes, bâtiments, garnison comprise). Un soldat
perdu coûte donc son prix à son camp et le rapporte deux fois à l'autre : sur
huit parties IA contre IA, la récolte pèse 15 à 33 % du score (contre 78 à 85 %
avant) et le camp qui perd le plus de soldats ne gagne plus. Le score des deux
camps s'affiche pendant la partie, à côté du compte à rebours, et l'écran de fin
en donne le détail (`World.detailScore`, `js/game.js`). En Classique, la
conquête n'exige plus de raser la dernière ferme : un camp est vaincu quand il
n'a plus **ni Centre-Ville ni bâtiment militaire** (caserne, archerie, écurie,
atelier de siège, temple — tout ce qui forme des troupes), achevé ou en chantier
; le joueur qui perd son dernier Centre-Ville en est averti (« Rebâtissez… » ou,
s'il ne lui reste aucun villageois pour le faire, qu'il ne tient plus que par
ses troupes et ses bâtiments militaires), et l'écran de fin
dit pourquoi la partie s'arrête. Le joueur ne peut plus se faire perdre par
mégarde : « Détruire » (et la touche `Suppr`, qui demande désormais deux appuis
pour un bâtiment) prévient en rouge quand le bâtiment visé est le dernier qui
tient le camp en jeu, et « Annuler » fait de même pour le dernier chantier
(`World.destructionFatale` dit la règle d'avance). Entre deux IA de niveaux
inégaux, 11 parties sur 12 se terminent avant 40 minutes ; entre deux IA de même
niveau, aucune ne perce l'autre, et la règle n'y change rien. Enfin un
**palmarès** garde la trace des parties finies, par format et par difficulté :
victoires, défaites, meilleur temps de victoire, meilleur score Express. Il vit
dans `localStorage` sous la clé `aem.palmares.v1`, à part de la partie en cours
(`js/save.js`) ; l'écran de fin annonce « Nouveau record ! » avec le précédent,
et l'accueil le rappelle d'une ligne sous le bouton Jouer. Un abandon dans la
première minute ne compte pas. Vérifications : `node
test/reglages-score.test.js` (106).

**Des âges qui se méritent, et plus d'armée qui gagne contre tout.** Passer
d'âge demande désormais des bâtiments terminés en plus de son prix : une Caserne
et un Moulin puis 400 de nourriture pour l'Âge Féodal ; deux bâtiments
différents parmi l'Archerie, l'Écurie, la Forge et le Temple, puis 600 de
nourriture et 200 d'or, pour l'Âge des Châteaux (`requis` dans `AGES`,
`World.conditionAge`). Le bouton grisé dit ce qui manque quand on le touche («
Il faut une Caserne et un Moulin »), et en Express le stock de départ ne paie
plus l'Âge des Châteaux à la première seconde. L'IA bâtit ce que l'âge exige
avant ses fermes. Côté combat, le Champion perd un point d'armure de mêlée et le
carreau de l'Arbalétrier perce l'infanterie (+8) : à coût égal l'Arbalétrier et
le Cavalier battent le Champion, qui bat toujours lanciers, miliciens et
Atlantes. Le boulet de la Catapulte vole à 4 cases par seconde sur une zone de
0,8 case — un soldat isolé ou un rang en marche, visé de cinq cases ou plus,
l'esquive ; une colonne profonde prend le boulet sur ses rangs arrière — et il
blesse aussi les troupes de son camp prises dans l'explosion
(`World.impactDeZone`). L'Hydre mord jusqu'à trois ennemis par coup, sa cible et
les deux plus proches devant elle (`morsures`, `World.morsuresVoisines`) : une
Hydre bat trois Champions, trois Hydres tiennent tête à dix Champions ou neuf
Cavaliers. Ces règles ont leurs vérifications, duels à coût égal compris : `node
test/reglages-equilibre.test.js` (65 vérifications).

**Mémoire, mesures et batterie.** Les troupes en 3D pèsent lourd (environ 160 Mo
d'atlas pour les quatorze troupes d'un camp, autant pour leurs copies rouges),
et un iPhone coupe une page trop lourde. Le jeu se mesure donc lui-même et borne
ce qu'il garde. Un **témoin de coupure** (`js/save.js`, clé `aem.temoin.v1`)
tient à jour toutes les cinq secondes une petite marque — heure, minutes de jeu,
unités, Mo d'images de troupes, pixels par point, page visible — et la ferme à
chaque sortie normale (partie finie, retour à l'accueil, page masquée ou
quittée). Au lancement suivant, une marque restée ouverte donne une ligne sous
la carte de reprise (« La dernière partie s'est interrompue après 12 min — 180
Mo d'images, 64 unités ») ; une page quittée en pleine partie et relancée
aussitôt est dite « rechargée ». La marque n'est relevée qu'une fois, mais la
ligne tient jusqu'à la prochaine partie lancée, même si la page est rechargée
entre-temps : l'incident reste « non lu » (`incidentNonLu`) tant que `startGame`
ne l'a pas marqué (`marquerIncidentsLus`). Les cinq derniers incidents sont
gardés, et le menu de pause rappelle le dernier, lu ou non, dans sa ligne
**Mesures** : images par seconde des dernières secondes de jeu, Mo d'images de
troupes, troupes en mémoire, pixels par point. Le **plafond de mémoire**
(`js/sprites.js`, `entretenirMemoire`, appelé une fois par seconde) rend la
copie rouge d'une troupe après trente secondes sans dessin (elle se refait au
dessin suivant, jamais la toile d'origine) ; au-delà de `BUDGET_TROUPES_MO`
(120), une troupe sans unité en vie ni en formation, ni corps encore à terre,
depuis deux minutes est déchargée et relue dès qu'on en reforme (partie
figée, un corps ne s'efface pas : sa troupe reste) — jamais l'ouvrier et le milicien
atlantes, qui servent de repli. Page masquée ou partie quittée, le sol en cache
et les copies rouges sont rendus tout de suite. **Batterie** : menu de pause
ouvert ou partie finie, la carte n'est redessinée que quatre fois par seconde
(`IMAGES_FIGEES`, `js/main.js`), et aussitôt si la vue, l'écran, la finesse ou
le style changent. Tests : `node
test/reglages-memoire.test.js` (94 vérifications).

**L'adversaire, niveau par niveau.** En Facile, l'adversaire laisse le temps
d'apprendre : aucune vague avant 15:00 de jeu en Classique (4:30 en Express), un
message une minute avant (« L’ennemi prépare une attaque : formez des soldats à
la Caserne », au nom de la caserne de votre peuple), puis de petites vagues
comptées — 3 soldats, puis 5, puis 7 — pendant que le reste de son armée garde
sa base. La trêve tient quoi que fasse le joueur : s'il envoie son éclaireur
voir la base adverse, l'adversaire le chasse de chez lui sans le suivre jusqu'à
la sienne. Un joueur qui ne fait rien perd quand même, vers 20:30 en Classique
et vers 9:45 en Express. Normal et Difficile gardent leurs heures, à la seconde
près : première vague de six soldats vers la dixième minute en Classique, de
trois soldats vers 1:20 en Express ; Difficile récolte davantage, ses vagues
grossissent plus vite et, en Classique, il attaque un peu plus tôt. L'adversaire
ne se laisse plus paralyser par une tour habitée posée près de chez lui : une
troupe abritée n'est plus une menace ; une alerte où personne ne porte ni ne
reçoit de coup est levée au bout de 45 secondes, pour deux minutes, et les
ouvriers abrités ressortent ; l'épargne pour l'âge suivant tient pendant
l'alerte, sauf tant que l'ennemi a plus de troupes dans sa base qu'il n'a de
soldats ; l'état d'alerte est gardé par la sauvegarde. Un bâtiment qui tire sur
sa base est rasé par l'armée restée au camp dès qu'elle en a les moyens (il faut
14 miliciens ou 6 champions contre une tour qui abrite un ouvrier) : un assaut
dure deux minutes au plus, trois assauts par bâtiment et par âge, et une vague
ne le prend pas pour cible tant qu'elle ne peut pas l'abattre ; ses troupes
contournent la zone battue par la tour quand un détour existe. Limites connues :
une tour habitée posée au cœur même de sa base (moins de dix cases de son
Centre-Ville) retarde encore de trois à six minutes son âge ou sa première vague
sur une partie des emplacements, et en Express une tour à deux ouvriers collée à
son Centre-Ville (quatre à sept cases) peut encore le lui raser, faute de
riposte ; une tour vide qui ne menace aucun de ses bâtiments peut rester debout.
Une armée tombée nettement sous son plancher est complétée avant d'épargner pour
l'âge suivant. Tests : `node test/reglages-ia.test.js`.

## La direction artistique d'octobre 2026

**Toute l'interface, depuis décembre 2026 : direction « Royaume ».** Le jeu est
devenu réaliste, son interface l'a suivi (la précédente, « Boîte de jeu » —
papier crème, contours d'encre, aplats —, est dans l'historique du dépôt). Ce
qu'on touche est de métal, ce qu'on lit est de parchemin, ce qui encadre est de
bronze ; pendant la partie, des plaques de cuir sombre et fines, pour que la
carte reste le sujet. L'accueil, les écrans de la progression (ligues, coffres,
troupes, boutique) et la partie — barre du haut, barre du bas, menus Construire
et Ouvriers, fenêtres de pause, d'aide, de consignes et de fin — sont habillés
par une même feuille, `css/royaume.css`. Chaque règle y passe par l'un de ces
écrans (`#start-screen`, `#progression`, `#hud`, `#build-menu`, `#worker-menu`,
`#modal`…). `css/jeu.css` et `css/progression.css` portent la mise en place —
tailles, positions, cibles de toucher — et les couleurs du parchemin (`:root` :
`--b-papier`, `--b-encre`, `--b-or`, `--b-rouge`… et les noms d'avant, `--text`,
`--border`, `--panel`, qui en sont tirés) ; sur le cuir (l'accueil, la partie,
l'atelier), la feuille « Royaume » les renverse : encre ivoire sur fond sombre.
Titres en « Cinzel » (sans ses chiffres : son 1 se lit « I »), texte en
« Alegreya Sans », livrés dans `assets/polices` avec leur licence SIL OFL
(`outils/polices.py` les réduit).

Tout ce qui se voit sort de l'atelier Blender (`atelier-blender/scripts`), des
mêmes modèles que la partie :

| Dans le jeu | Scripts |
| --- | --- |
| `assets/interface/*` : cadres et boutons étirés en neuf morceaux, cuir, parchemin | `interface.py`, `interface_vers_jeu.py` |
| `assets/interface/icones.webp`, `js/icones-objets.js` : les pictogrammes qui sont des objets (viande, bois, or, ordres, écus des ligues) | `icones3d.py`, `icones_vers_jeu.py` |
| `assets/affiches/<peuple>.webp` et `<peuple>-visage.webp` : l'affiche de l'accueil et la tuile de chaque peuple | `portrait.py` (`AFFICHE=1.35`), `affiche.py` |
| `assets/collections/*.webp` : les emblèmes | `vignettes_scenes.py`, `vignettes.py` |
| `assets/interface/cadres.webp`, `etoffe.webp` : les seize cadres du blason, les plis des bannières | `objets3d.py`, `cadres_vers_jeu.py` |
| `assets/coffres/*.webp`, `assets/guide/doigt.webp` : les coffres, le gantelet du guide | `accessoires3d.py` |

`js/icones.js` choisit : une clé présente dans `js/icones-objets.js` montre
l'objet rendu, les autres gardent leur tracé. Le peuple se lit à l'affiche de
l'accueil et au fond des portraits. Les couleurs de camp écrites en texte
prennent leur ton clair sur le cuir et un ton foncé sur le parchemin
(`encreDeCamp`, `js/ui.js`). (La suite de cette section décrit le travail d'origine sur
la carte, le brouillard et les troupes, qui n'a pas changé.)

Un principe : **les bâtiments et les arbres sont la référence** — un dessin à
l'encre, trait sombre, ombres peintes, lumière venue d'en haut à gauche — et
tout le reste s'en rapproche. On ne touche ni aux bâtiments, ni à la taille des
troupes, ni aux règles : chaque lot vérifie que la même partie donne le même
état avant et après.

**Le brouillard** est une brume bleu nuit au bord fondu, plus un noir en marches
d'escalier : un masque à trois points par case (`FOG_K`), lissé, repeint par
blocs de huit cases là où il a changé, et qui déborde de la carte pour que le
hors-carte ait la même teinte. Ce qui n'a jamais été vu reste opaque ; ce qui a
été vu garde un voile aussi sombre qu'avant (`BROUILLARD` dans `js/render.js`).
La mini-carte porte le même.

**Le sol et le décor de chaque peuple.** Un Solarien démarre dans son désert :
une quinzaine de cases de sable doré autour du palais, puis une bande de terre
avant l'herbe ; chacun de ses bâtiments posé plus loin a sa cour de sable. Près
de lui, cyprès, oliviers et pins parasols remplacent sapins et saules — ce sont
les mêmes arbres pour les règles, seule l'image change. Plus aucun rocher ni
buisson sur un bâtiment, son parvis ou un chantier ; les fleurs sont de petits
massifs dessinés ; l'or reste lisible sur la mini-carte du désert. Tout cela
est de l'affichage (`solDeBase`, `solApparent`, `filtrerDecor` dans
`js/decor.js`) : la carte que lisent les règles n'est pas modifiée, et le sol
ne change sous un bâtiment adverse qu'une fois ce bâtiment vu.

**Les troupes** ont la lumière des bâtiments : le soleil à gauche, des ombres
marquées (elles viennent du même atelier). Chacune a une ombre au
sol, en bas à droite, et un anneau de camp franc — bleu ou rouge — posé sous les
jambes de toutes les troupes, à la place de la pastille pâle. Le panache du
Milicien suit le camp comme les crêtes de l'Hydre, bélier et catapulte
sont en bois, le cochon est assombri. Les toits des bâtiments atlantes adverses
passent au rouge en entier.

**L'accueil et l'habillage.** On choisit son peuple sur l'image de sa capitale,
et toute l'interface prend ses couleurs (`body[data-civ]` dans `css/jeu.css`) :
bleu profond à liseré marbre pour les Atlantes, brun chaud à liseré or pour les
Solariens. Le bouton Jouer se voit sans défiler ; les autres réglages sont
repliés, résumés sur une ligne. Quand une partie dort, « Nouvelle partie »
demande deux touchers. En partie, la barre du bas est un panneau plein, le menu
Construire montre l'illustration de chaque bâtiment, les boutons de formation
le portrait de la troupe, et les écrans de fin la capitale du joueur.

Ce qui reste à dessiner : des palmiers et des végétaux du désert, les engins
(ils n'ont changé que de couleur), le portrait du Milicien, l'icône de
l'application. Rien n'a été mesuré sur un iPhone : tout a été jugé sur des
captures à la taille du téléphone. Tests : `node test/da-brouillard.test.js`,
`node test/da-desert.test.js`, `node test/da-troupes.test.js`,
`node test/da-accueil.test.js`.

## Classement, ligues, coffres et niveaux des troupes

Une partie se lance **classée** ou **libre** (réglages de l'accueil). Classée,
elle compte : une victoire rapporte 30 points d'« Elo », une défaite en coûte
15, jamais sous zéro. Le score fait monter de ligue — dix ligues, de Bois à
Légendes, à seuils de plus en plus écartés. Tant que le jeu entre joueurs
n'existe pas, l'adversaire d'une partie classée est l'ordinateur, et sa force
suit la ligue : sa difficulté, sa vitesse de récolte et le niveau de ses
troupes (table `echelle` des réglages) — moins ce qu'il lève le pied quand le
joueur perd (voir « L'adversaire s'adapte »).

**Les coffres** se gagnent en jouant : **chaque partie classée en donne un**,
gagnée ou perdue. Son rang — bois, argent, or, légendaire — se tire au sort, et
la victoire a de meilleures chances (table `sources.partie` des réglages,
affichée au joueur sur l'écran des coffres) :

| Issue | Bois | Argent | Or | Légendaire |
|---|---|---|---|---|
| Victoire | 20 % | 35 % | 35 % | 10 % |
| Égalité | 45 % | 30 % | 20 % | 5 % |
| Défaite | 65 % | 25 % | 10 % | jamais |

Une défaite de moins de deux minutes, abandon compris, n'en donne pas. S'y
ajoutent un coffre d'or pour trois jours joués dans la semaine, et celui de
chaque nouvelle ligue (or, légendaire aux ligues 5, 8 et 10). Un coffre
contient un nombre fixe de tirages : chacun choisit une catégorie selon une
table affichée au joueur, puis une troupe débloquée de cette catégorie, à
chances égales, et donne un nombre fixe de **fragments**. Un coffre par partie
au lieu d'un toutes les deux ou trois : leur contenu a été allégé d'autant, et
la simulation des tests (400 parties, soixante joueurs) retrouve le rythme
d'avant — communes au niveau 3 après 60 parties, 4 après 120, 5 vers 400.
Aucun coffre ne se vend. Chaque rang a son image (`assets/coffres/`, trois
états : fermé, entrouvert, ouvert — l'ouverture les enchaîne sans fondu).

**Des chiffres ronds partout.** Tout ce que le joueur lit est un entier, et
c'est l'entier qui joue : les dégâts d'un niveau sont arrondis (`entiers` dans
les réglages), la récolte de l'ouvrier se donne par minute (bois 33, 37, 41 ;
vivres et or 30, 34, 37), le soin de la prêtresse monte d'un point entier, les
chances des coffres sont des pour-cent ronds, la vitesse de jeu se lit en pour
cent. `test/progression.test.js` le vérifie pour chaque troupe à chaque niveau.

**Les fragments montent le niveau d'une troupe**, de 1 à 5 : +5 % de points de
vie et de dégâts par niveau pour la plupart (arrondis à l'entier), la récolte
pour l'ouvrier (aux niveaux 2 et 3, puis le chargement et la vitesse de
chantier), le soin pour la prêtresse, la vue pour l'éclaireur. Ni la portée, ni
la cadence, ni le coût ne changent. En partie classée, une troupe joue à son niveau **dans la
limite du plafond de la ligue**, et l'ouvrier monte d'office à ce plafond :
l'économie n'est jamais inégale. En partie libre, elle joue à son niveau réel.

**Chaque troupe a sa fiche** sur l'écran de la collection : quatre phrases
courtes — son rôle, ce qu'elle bat, ce qu'elle craint, un conseil — écrites
dans `js/fiches-troupes.js`. Les autres troupes y sont citées par un jeton
(`{knight:p}`), remplacé par le nom que le peuple du joueur leur donne : un
Solarien lit « Méharistes » là où un Atlante lit « Cavaliers ». Les chiffres
cités (bonus, portées) sont recoupés avec les règles par
`test/fiches-coffres.test.js`.

**Sept troupes se débloquent**, en atteignant une ligue ou après un nombre de
parties jouées. Tant qu'une troupe n'est pas débloquée, son bouton reste visible
sous cadenas, et l'ordinateur ne la forme pas non plus.

| Troupe | Ligue, ou parties | Ce qu'elle apporte | Sa faiblesse | Ce qui la bat |
|---|---|---|---|---|
| **Atlante** (caserne, Féodal) | 2, ou 10 | un fantassin robuste, +6 contre la cavalerie | il coûte de l'or, et n'a de bonus que contre la cavalerie | le Champion, à coût égal |
| **Archer monté** (archerie, Châteaux) | 3, ou 25 | la portée d'un archer, les jambes d'un cheval : il harcèle et s'esquive | cher, et c'est de la cavalerie | les lanciers, les frondeurs |
| **Catapulte** (atelier de siège, Châteaux) | 4, ou 50 | un boulet de zone, de loin : bâtiments et troupes à l'arrêt | lente, sans défense au contact ; une troupe en marche esquive, et le boulet blesse aussi son camp | Champions et Cavaliers au contact, les sapeurs |
| **Hydre** (Temple, Châteaux) | 5, ou 80 | elle encaisse comme une escouade et mord trois ennemis par coup | 400 de ressources, 45 s de formation, trois places de population | rien à coût égal : dix Champions ou neuf Cavaliers tiennent tête à trois Hydres |
| **Pavoisier** (caserne, Féodal) | 6, ou 130 | un mur contre les archers et les tours : armure de 6 contre les flèches | lent (0,85) et il frappe peu (4) | Cavaliers, Champions, et la Catapulte quand il tient la ligne |
| **Frondeur** (archerie, Féodal) | 7, ou 180 | un tireur sans or, +6 contre archers, arbalétriers et archers montés | portée de 4, 30 points de vie, et 3 de dégâts hors de son bonus | toute troupe de mêlée : miliciens, Cavaliers |
| **Sapeur** (caserne, Châteaux) | 8, ou 250 | rapide (1,3), +10 contre les bâtiments, +8 contre les engins de siège | 35 points de vie, aucune armure | tout soldat, et les tours : un archer seul l'abat, cinq miliciens en abattent quatre sans perte, une tour tue cinq sapeurs avant de tomber |

Les trois dernières sont des hypothèses de départ, mesurées en duels à prix
égal (`node test/troupes-nouvelles.test.js`, qui écrit les temps) : sept
frondeurs battent six archers en neuf secondes, mais quatre perdent contre
trois miliciens ; un Pavoisier tient 34 s sous le tir de quatre archers, un
milicien 4 s, et sept pavoisiers battent dix archers sans perdre un homme ;
cinq sapeurs rasent une caserne en 31 s, deux béliers en 48 s — une fois et
demie plus vite pour le même prix, et rendus sur place deux fois plus tôt —,
mais une tour leur prend leurs cinq hommes là où le bélier ne perd personne.
(La première valeur essayée, +25, rasait la caserne en 15 s : trois fois plus
vite que le bélier ; elle a été ramenée à +10.)

**L'ordinateur ne forme pas ces trois-là de lui-même** : sa composition d'armée
n'a pas changé. La partie les lui donne par l'option `troupesEnPlus` de `World`
(une liste par camp, gardée par la sauvegarde) : en partie classée, celles que
la ligue du joueur offre ; en partie libre, celles que le joueur a débloquées.
Il les mêle alors à sa rotation, dès que l'âge et le bâtiment le permettent.
Les quatre premières, qui sont dans son ordinaire, lui sont au contraire
interdites (`troupesInterdites`) tant que la ligue ne les offre pas.

Ce qui ne se contourne pas : une défaite d'avant deux minutes (abandon, ou
bâtiment principal rasé de sa propre main) coûte ses points mais ne compte ni
vers un coffre ni vers une troupe ; une partie classée quittée — nouvelle
partie, sauvegarde jetée — compte comme un abandon ; chaque partie classée
porte un identifiant et ne se compte qu'une fois.

Où c'est : **tous les réglages** dans `js/progression-config.js` (barème,
seuils, tables des coffres en pour-mille, coûts, améliorations, force de
l'ordinateur) ; **les règles** dans `js/progression.js`, des fonctions pures
sur un profil ordinaire, sans stockage, sans horloge et sans hasard caché — le
même code pourra tourner sur un serveur qui fait foi ; **dans la partie**,
`World` reçoit `niveaux`, `troupesInterdites`, `troupesEnPlus`,
`recolteAdverse` et `adouci`, et sans ces options elle est celle d'avant au caractère près ;
**les écrans** dans `js/progression-ecrans.js` et `css/progression.css`. Le
profil est rangé dans le navigateur (`aem.progression.v1`) et, quand la page est
servie par un hôte qui prête une base par personne, il y est gardé aussi
(`js/rangement-durable.js`) : le plus avancé des deux l'emporte au lancement.

Ce qui n'existe pas encore : le serveur (rien n'est vérifié ailleurs que sur
l'appareil, et rien ne s'achète), le jeu entre joueurs, les saisons (le moteur
sait finir une saison, rien ne décide quand). Le Pavoisier, le Frondeur et le
Sapeur ont leur modèle 3D et leur portrait dans les deux peuples (les gestes du
milicien ; le pavois, la fronde ou la pioche à la place de l'épée et du
bouclier — voir `MODELES` dans `js/modele3d.js`) ; la pierre du Frondeur est
un galet, pas une flèche (`drawProjectiles`).

**Essayer une troupe verrouillée.** La fiche d'une troupe pas encore débloquée
porte un bouton « Essayer en partie libre » : une partie libre, avec les
réglages de l'accueil, où trois exemplaires attendent le joueur près de son
centre et où il peut la former (option `essai` de `World` : leurs places de
population sont offertes ; `essayerTroupe` dans `js/main.js`). Elle ne compte
ni au classement ni au palmarès, l'ordinateur n'y gagne rien, et une partie
qui dort n'est effacée qu'au second toucher. Tests :
`node test/progression.test.js`, `node test/progression-partie.test.js`,
`node test/rangement-durable.test.js`, `node test/troupes-nouvelles.test.js`.

### La boutique

Une monnaie, les **Couronnes** : on les achètera en argent réel, on les dépense
à la boutique (repère : 100 Couronnes pour 1 €). Tout est dans les réglages
(`boutique`, `js/progression-config.js`) et les règles sont des fonctions pures
du profil (`js/progression.js`) : `catalogueBoutique`, `acheterTroupe`,
`acheterToutesLesTroupes`, `prendreCouronnesDEssai`, `crediterLot`,
`prendreOffreDeBienvenue`.

| Ce qui se vend | Prix |
|---|---|
| Une troupe avancée tout de suite (sinon gratuite par sa ligue : c'est la même troupe) | 100 à 300 Couronnes (`prix` de la troupe) |
| « Toutes les troupes » : ce qui reste à débloquer | 70 % de la somme, arrondi à 50 (1 200 au lieu de 1 700 pour les sept) |
| Lots de Couronnes | 0,99 € → 100 · 4,99 € → 550 · 9,99 € → 1 200 · 19,99 € → 2 600 · 49,99 € → 7 000 |

**Ce qui ne s'y vend pas, et ne s'y vendra pas** : ni coffre, ni fragment, ni
niveau. Rien d'aléatoire, et pas de puissance — la boutique vend du temps gagné
(une troupe plus tôt) et de l'apparence : le Passe de saison, une collection
entière, les emblèmes du jour (voir « Collections, blason et saisons »).

**Offres**, à contenu fixe et à vraie date de fin (pas de faux compte à
rebours) : l'**offre de ligue** — à chaque ligue atteinte pour la première
fois, la troupe de la ligue suivante à moitié prix pendant 48 h, en Couronnes —
et l'**offre de bienvenue** — une seule fois, 72 h après la première partie
comptée : le Cadre du Pionnier et le titre « Pionnier », le Mercenaire,
l'Archer monté et 300 Couronnes pour 2,99 €. Le cadre et le titre sont la seule
chose du jeu qui ne se gagne pas en jouant : de l'apparence, à contenu fixe et
affiché, qu'on ne retrouve dans aucun coffre ni à aucun autre rayon (un achat
restauré les rend ; une pièce déjà là n'est pas changée en Éclats). Chaque
nouvelle ligue offre aussi 50 Couronnes.

**L'argent réel** (lots, offre de bienvenue) se paie dans l'application, par
l'App Store (`js/achats.js` : prix du magasin dans la monnaie du joueur,
livraison une seule fois, reprise après un arrêt, restauration). La page web,
elle, n'encaisse rien : ses achats sont simulés, et un **porte-monnaie d'essai**
(`boutique.essai` : +500 Couronnes par toucher) permet d'essayer la boutique.
La compilation automatique joue de vrais achats dans l'iPhone simulé, devant le
magasin d'essai d'Apple (`outils/ios/achats/`).
Un achat en Couronnes demande deux touchers, comme « Détruire ».
Tests : `node test/boutique.test.js`.

### Collections, blason et saisons

**Deux monnaies.** Les **Couronnes** s'achètent (ci-dessus). Les **Éclats** se
gagnent en jouant, et seulement en jouant : chaque coffre en donne (5, 10, 20
ou 50 selon son rang), un emblème en double en devient (5, 15 ou 50 selon
sa rareté), la route de saison en donne. Les Éclats n'achètent que de
l'apparence.

**Les collections** (`js/collections-config.js`) sont des thèmes : La
Vie sauvage, Les Atlantes, Les Solariens, Les Grandes Cités, Les Gorvaks, Les
Créatures, Les Astréens, Le Trésor royal, et une par saison. Chacune a neuf
**emblèmes** — nos troupes, nos bêtes, nos bâtiments, sur nos terrains — (cinq communs, trois rares, un épique ; dix-huit pour
une saison), et à ses couleurs un **grade**, une **épithète**, une **bannière**
et un **cadre**. Avec les quatre teintures de l'atelier, celle de chaque
saison et les deux pièces de l'offre de bienvenue, 198 pièces en tout. Ce qu'on
porte fait le **blason** : le cadre, l'emblème posé dessus, la bannière en
fond, et un titre en deux mots qui se mélangent d'une collection à l'autre
(« Dompteur des Étoiles »). Le blason se voit à l'accueil, à la fin d'une partie
classée et à la fin d'un scénario ; il ne change rien au combat (aucune pièce
n'entre dans `js/game.js`).

**Ce qu'on porte se voit en partie.** La bannière du blason est plantée au sol,
à l'angle sud-est du bâtiment principal du joueur (`dessinerEtendard`,
`js/render.js` ; `banniereDe`, `js/collections-config.js`) : une hampe, une
toile à deux pointes aux couleurs et au motif de la bannière, cernée d'encre
comme les troupes. Elle suit le bâtiment principal — pas de bâtiment achevé,
pas d'étendard — et la teinture, elle, se voit sur les troupes. C'est le joueur
qui les voit, sur son écran : rien n'en passe par les règles. Tests :
`node test/etendard.test.js`.

| D'où vient une pièce | Règle |
|---|---|
| Les coffres | Chaque coffre contient un emblème (deux pour un légendaire), tiré dans les sept collections « coffres » : bois 90 % commun / 10 % rare ; argent 75 / 22 / 3 ; or 50 / 40 / 10 ; légendaire 60 % rare / 40 % épique. Affiché avec les chances du coffre. |
| Une collection qui avance | 3 emblèmes : son grade ; 6 : sa bannière ; 9 : son cadre et son épithète |
| Les Éclats | Un emblème choisi qui manque : 30, 100 ou 300 selon sa rareté ; les « emblèmes du jour » de la boutique sont à moitié prix — trois par jour, pas un de plus : un emblème acheté n'est pas remplacé avant le lendemain |
| Les ligues | Chaque promotion donne une pièce de la collection « Les Ligues » : titres Recrue, Capitaine, Stratège, Empereur, Légende ; bannières de Bronze et de Fer ; cadres d'Or, d'Orichalque et des Légendes |
| La boutique | La Cour, vendue entière : ses treize pièces pour 300 Couronnes, contenu affiché avant l'achat |
| La saison | Sa route, ci-dessous |
| L'atelier | Les quatre teintures des troupes, une à une : 300, 600, 600 ou 900 Éclats |
| L'offre de bienvenue | Le Cadre du Pionnier et le titre « Pionnier » (collection « Le Pionnier », `source: 'offre'`) : ils viennent avec l'offre, et de nulle part ailleurs — ni Éclats, ni Couronnes, ni coffre, ni palier. La collection ne se montre dans l'Album qu'à qui l'a |

**La lumière du jour** (`js/lumiere.js`) : le soleil vient de la gauche, bas et
doré, le même pour le sol, les arbres, les bâtiments et les troupes. De grandes
ombres de nuages, molles, glissent avec le vent ; entre elles l'herbe tire vers
l'or (`teinteDuSol`, `js/render.js`). C'est une toile de quarante points de large,
recalculée à chaque image et étirée sur l'écran en un seul dessin, attachée à la
carte et non à la caméra. L'ombre d'un nuage reste bien plus claire que le
brouillard d'une case explorée, elle s'arrête au bord de la carte, et la finesse
« Légère » s'en passe. Un appareil réglé sur « moins d'animations » la garde, sans
le vent. Les troupes refaites dans l'atelier ont en plus leur vraie ombre au sol,
pose par pose (`poserOmbre3D`).

**Les teintures** (`js/teintures.js`) habillent les troupes du joueur d'une
autre matière : argent, jade, obsidienne, améthyste à l'atelier, et une par
saison — feu follet (octobre), pourpre (novembre), neige (décembre) —, qui ne
vient que du dernier palier de la voie du Passe. L'or des armures change —
et l'acier, pour les troupes en armure de plates (Milicien, Champion,
Cavalier), et le lin blanc pour les Solariens en tunique, qui n'ont presque
pas d'or (Fellah, Archer, Frondeur, Sapeur, Prêtre) ; la peau, le pelage d'une
monture, le bois et le trait d'encre restent ce qu'ils sont, et **le tissu à la couleur du camp ne
change jamais** (ses pixels sont marqués par l'atelier : on reconnaît toujours
un camp à son bleu ou à son rouge). Le Sphinx change de robe tout entier,
pelage et parures, et garde son visage de chair ; béliers, catapultes et
Mercenaire atlante ne se teignent pas (la teinture n'y laissait que des taches). Une teinture se
porte depuis le blason et ne vaut que pour ses propres troupes : alliés et
adversaires gardent leur allure. Techniquement, c'est une copie de plus de
l'atlas d'une troupe, fabriquée au premier dessin et rendue quand on ne
la dessine plus, comme la copie de l'autre camp (`variantesEquipe`,
`js/sprites.js`) ; les règles du jeu n'en savent rien. Pour ajouter une
matière : une entrée dans `TEINTURES` (éviter les teintes de 170 à 260°, celles
des camps alliés, et les rouges et orangés des camps adverses), une pièce dans
la collection « Les Teintures », son prix dans `collections.atelier`, et ses
deux images dans `assets/teintures` (une teinture de saison : le champ
`teinture` de sa collection, sans prix). Les deux vignettes d'une matière se
refont à partir de celles d'origine :
`python3 outils/vignettes-teintures.py <matière>` (`--planche image.jpg` pour
comparer avant de garder).

**Une saison par mois de calendrier** (`saisons`, `js/progression-config.js` ;
la saison 1 est octobre 2026 : La Nuit des Citrouilles, puis Le Grand Tournoi
en novembre et Le Grand Froid en décembre). Une partie classée comptée rapporte 20 points,
une victoire 20 de plus, la première victoire du jour encore 40 ; tous les 100
points, un palier s'ouvre, trente en tout, sur deux voies. La **voie gratuite**
donne 8 coffres, 150 Couronnes, 6 emblèmes de la saison et des Éclats. La
**voie du Passe** (500 Couronnes, environ 5 €, pour la saison en cours) donne
les 12 autres emblèmes, la bannière, le cadre et les deux mots de titre de
la saison, 200 Couronnes, 440 Éclats — et, au trentième palier, **la teinture
de la saison**, sa vedette : la seule pièce de la route qu'on voit à chaque
partie, sur ses troupes, et qui ne se gagne nulle part ailleurs. L'écran de la
saison la montre en tête (`htmlVedette`, `js/collections-ecrans.js`). Jusqu'au
13 octobre 2026 le Passe rendait 400 Couronnes sur 500 : il se remboursait
presque seul, et rien de ce qu'il donnait n'était hors de portée d'un joueur
patient. Il en rend 200 et porte désormais quelque chose à lui. **Il ne
contient ni coffre, ni fragment, ni niveau** : un Passe payant qui contient des
coffres reviendrait à vendre des coffres — un test le vérifie sur chaque
palier. Acheté en cours de saison, le Passe donne aussi les paliers déjà
atteints.

Quand le mois tourne (`ouvrirLaSaison`, à l'ouverture de l'écran de la saison
ou à la partie classée suivante), la saison se clôt une seule fois, quel que
soit le nombre de mois passés : les paliers atteints et pas encore pris sont
donnés, puis la récompense de la ligue (coffre dès la ligue 5 ; l'étendard de
la saison en ligue 9, son grade de champion en ligue 10), puis ce qui dépasse
750 points de classement est réduit de moitié. À deux parties par jour et une
victoire sur deux, un joueur monte ainsi jusqu'aux ligues 6 ou 7 et y oscille.
Les thèmes se suivent dans l'ordre de `saisons.themes` puis recommencent ; une
pièce déjà gagnée devient alors des Éclats, et la route le dit d'avance, palier
par palier et sur la fiche du Passe. Un profil qui n'a encore rien joué
rejoint la saison du jour sans rien clore : qui arrive en décembre n'a pas
« fini » octobre.

Tout est fonction pure du profil dans `js/progression.js` (`ouvrirCoffre`,
`avancementDe`, `equiper`, `titreDe`, `prixDePiece`, `acheterPiece`,
`acheterCollection`, `saisonDuJour`, `etatDeLaSaison`, `prendrePalier`,
`prendreTout`, `acheterPasse`, `ouvrirLaSaison`). Le dessin des pièces est dans
`js/blason.js` (les emblèmes et les cadres sont des cases de leur planche, les
bannières sont tracées d'après leurs réglages, sous les plis d'une étoffe), les écrans dans
`js/collections-ecrans.js`, leur feuille dans `css/collections.css`. La date
vient de l'appareil tant qu'aucun serveur ne fait foi : avancer l'horloge
avance la saison. Tests : `node test/collections.test.js`.

**Ajouter une collection** : décrire ses neuf scènes dans
`atelier-blender/scripts/vignettes_scenes.py` (un terrain, une troupe et son
geste, ou un objet d'`objets3d.py`), les composer avec `vignettes.py` (elle
écrit la planche dans `assets/collections`), modeler son cadre dans
`objets3d.py` et refaire la planche des cadres (`cadres_vers_jeu.py`), puis
ajouter son entrée dans `js/collections-config.js`, son anneau dans `ANNEAUX`
(`js/blason.js`) et sa planche dans `sw.js`.

## Vers les magasins d'applications

Ce que l'App Store et Google Play demandent, et que le jeu tient déjà dans son
code (le reste — comptes, fiches, questionnaires — se fait dans leurs consoles).

**Deux éditions** (`js/edition.js`). « web » : la page et l'artefact, où tout
se montre. « magasin » : l'application, reconnue à son enveloppe native
(`window.Capacitor`) ou à la marque que pose `npm run magasin`
(`window.__EDITION`) ; pour la voir dans un navigateur, `?edition=magasin`.
Une version soumise doit être finie (Apple, articles 2.1, 2.2 et 2.3.1) :
l'édition magasin n'a donc ni porte-monnaie d'essai (`boutique.essai` y vaut
`null`), ni article annoncé « bientôt » (lots de Couronnes et offre de
bienvenue ne paraissent que le jour où ils s'achètent), ni réglage de mise au
point dans la pause (« Style des personnages », mesures), ni prix en euros
tant que rien ne s'achète en argent réel.

**Confidentialité** (Apple 5.1.1 ; Google, « User Data »). L'écran
« Confidentialité », ouvert depuis l'accueil et la pause, dit ce que le jeu
garde (tout sur l'appareil), ce qu'il ne fait pas (ni compte, ni publicité, ni
traceur), nomme les licences, et porte le bouton « Effacer toutes mes
données » (`effacerLesDonnees`, `js/save.js` : deux touchers, tout repart de
zéro, second rangement compris).

**Prix en euros** à côté de tout prix en Couronnes (`enEuros`), comme le
demandent les autorités européennes pour une monnaie de jeu qui s'achète.

**`npm run magasin`** (`outils/magasin.mjs`) prépare `magasin/www`, le contenu
web que l'enveloppe native embarque : sans service worker ni manifeste web,
page marquée « magasin », feuilles de style sans aucune adresse extérieure,
et `confidentialite.html` (la politique de confidentialité, en français et en
anglais — à publier aussi à une adresse publique pour les fiches). **La
commande refuse de continuer** tant que le nom du jeu reprend une marque
(« Âge des Empires » : Microsoft) ou que l'éditeur n'est pas renseigné
(`NOM_DU_JEU`, `EDITEUR` dans `js/edition.js`).

Tests : `node test/magasin.test.js`.

**L'application iOS** est faite (décembre 2026) : `magasin/ios`, un projet
Xcode créé par Capacitor 8 et versionné avec ses réglages — identifiant
`fr.mongaillard.ruleofthumb`, nom sous l'icône par langue, déclaration de
confidentialité (`PrivacyInfo.xcprivacy`), icône et écran de lancement venus
de l'atelier Blender (`atelier-blender/scripts/icone.py`). iPhone seul pour la première version. Sur un Mac : `npm run ios` ouvre Xcode. Sans Mac :
l'action GitHub **Application iOS** (`.github/workflows/application-ios.yml`)
la compile à chaque envoi, la lance dans le simulateur (captures, journal,
partie qui doit démarrer), fournit une `.ipa` non signée et l'envoie à
TestFlight sur demande. Le mode d'emploi complet est dans
`magasin/LISEZMOI.md`, la fiche de l'App Store — textes en trois langues, captures, réponses aux
questionnaires, page de confidentialité — dans `magasin/fiche/`. Quatre extensions natives :
préférences (le profil gardé deux fois), achats, rappels (`js/rappels.js`, programmés par l'appareil) et note de
l'App Store (`js/avis.js` : au retour de la troisième victoire, puis tous les quatre mois au plus).
La fiche et les six achats montent tout seuls dans App Store Connect (`outils/ios/fiche-appstore.mjs`,
action **Fiche App Store**). Tests : `node test/application-ios.test.js`, `node test/avis.test.js`,
`node test/fiche-appstore.test.js`.

## Les sons

Le jeu joue de vrais sons, des échantillons courts rangés dans `assets/sons/`
(quarante fichiers `.mp4` — de l'AAC, que l'iPhone lit ; l'extension `.m4a` n'est pas servie par l'hébergement du jeu —, 293 Ko en tout). Ils viennent des paquets de
**Kenney** (kenney.nl), sous licence **CC0** : usage commercial libre, sans
mention obligatoire — leur provenance, fichier par fichier, est dans
`assets/sons/SOURCES.md`. Les paquets d'origine (OGG, que l'iPhone ne lit pas)
et les outils qui les décodent, les mesurent et fabriquent les `.mp4` sont hors
du dépôt, dans `sons-sources/` à côté de `jeu/`.

La table `BANQUE` de `js/audio.js` dit qui joue quoi : les quatorze sons
d'origine (clic, sélection, ordre, pose, bâtiment fini, troupe formée, coup au
corps à corps, tir, effondrement, alerte, passage d'âge, victoire, défaite,
erreur), la chute d'une troupe, et les quatre gestes des ouvriers — hache,
pioche, cueillette, marteau —, déclenchés par le rendu au rythme où il sème
déjà copeaux et poussière (`Renderer.eclatsDeTravail`, un coup sur deux), donc
seulement pour ce qui est à l'écran. Un son répété tire l'un de ses
échantillons au hasard et varie un peu sa hauteur ; un écart minimal et un
plafond de quatorze voix évitent la bouillie.

Les échantillons se chargent au premier geste du joueur, sans rien bloquer.
Tant que l'un d'eux n'est pas arrivé — ou s'il manque —, l'ancien son de
synthèse le remplace : le jeu ne dépend d'aucun fichier pour se faire entendre.
Le hasard du son ne touche pas la simulation (`Math.random`, pas la graine).
Tests : `node test/sons.test.js`.

## La musique

Trois ambiances, un morceau chacune, rangés dans `assets/musique/` (AAC mono,
4,7 Mo en tout ; domaine public, CC0, publiés par leurs auteurs sur
OpenGameArt : voir `assets/musique/SOURCES.md`) :

| Scène | Morceau |
|---|---|
| L'accueil | « Minstrel Dance », RandomMind |
| La partie | « Harvest Season », RandomMind |
| La bataille | « Determined Pursuit », Emma_MA (boucle) |

`js/musique.js` les joue. La musique de bataille **prend le relais quand un
combat commence et s'efface quand il finit** : un combat, c'est six coups
échangés en moins de cinq secondes entre le joueur et l'adversaire (un duel
d'éclaireurs, une tour qui tire, la chasse et les bêtes ne comptent pas) ; il
est fini après huit secondes sans coup. Elle entre en une seconde et sort en
trois et demie ; la musique de la partie se tait pendant ce temps sans
s'arrêter, et reprend où elle en était. Ces réglages sont la table `BATAILLE`,
les volumes la table `MORCEAUX`.

Les morceaux passent par le même chemin que les bruitages (lus en entier,
décodés par Web Audio) : c'est le seul éprouvé sur iPhone, où le volume d'une
balise `<audio>` ne se règle pas. Un morceau décodé pèse une vingtaine de Mo
par minute : chaque scène ne garde que les siens (`SCENES`), les autres sont
rendus. Le bouton du son coupe tout ; le menu de pause coupe la musique seule,
et le choix est retenu. Hors ligne, les morceaux sont pris à la première
écoute et gardés dans un cache à part (`aem-musique` dans `sw.js`), qui survit
aux mises à jour. La page passée à l'arrière-plan se tait.

Tests : `node test/musique.test.js`.

Les formats ajoutés aux deux d'origine ont leurs tests : `node test/modes.test.js` (mise en place, règles de prise et de points, sauvegarde, parties jouées par l'ordinateur, coffres).

### Par équipes : les places, et ce qui est prêt pour le jeu à plusieurs

Le format `deux` (`GAME_MODES`, `js/config.js`) ne dit que les **équipes** : `equipes: [0, 0, 1, 1]`, une
par place. **Qui tient chaque place** est dit à la partie (`World`, option `places`) : `'local'` (le joueur de
l'appareil), `'ordinateur'` (animé par le monde) ou `'distant'` (un joueur d'un autre appareil : personne ne
joue pour lui ici). Les trois façons de jouer ne diffèrent que par là :

| Façon de jouer | `places` | Aujourd'hui |
|---|---|---|
| Le joueur et un allié ordinateur contre deux ordinateurs | `['local', 'ordinateur', 'ordinateur', 'ordinateur']` | jouable |
| Le joueur et un ami contre deux ordinateurs | `['local', 'distant', 'ordinateur', 'ordinateur']` | les règles tournent, il manque le réseau |
| Deux joueurs contre deux joueurs | `['local', 'distant', 'distant', 'distant']` | idem |

Rien dans les règles ne regarde qui tient une place : alliés (`World.allies`), vue partagée, victoire par
équipe, scores et consignes ne dépendent que des équipes. À deux camps, chacun est sa propre équipe : les
parties d'Express, de Classique, d'Escarmouche et de Prise de positions sont inchangées, à l'unité près (leurs
empreintes sont tenues par les tests).

Ce qui manque pour ouvrir les deux autres façons, c'est le transport. Sa couture est posée : `js/ordres.js`
fixe le **vocabulaire des ordres** d'un joueur (aller, former, bâtir, âge, recherche, attitude, ralliement,
consigne) sous une forme qui se transmet — du JSON qui ne cite que des identifiants et des nombres —,
`executer(world, ordre)` les applique après avoir vérifié que la place a le droit de les donner (on ne
commande que ce qui est à soi), et un `Journal` les range par pas de simulation. La simulation étant à pas
fixe et à graine, **le même journal rejoué donne la même partie** (`test/modes.test.js` le vérifie sur quatre
places « distantes ») : un serveur n'aura qu'à relayer les ordres, et à rejouer le journal pour faire foi.
Le jour venu, il restera à faire passer les ordres du joueur local par ce même chemin (l'interface appelle
encore directement les fonctions du monde) et à écrire l'échange lui-même.

Le monument des positions est une illustration (`assets/position.webp`) à la bannière bleu roi : elle sert telle quelle au joueur bleu, sa fenêtre de bleu bascule au rouge pour l'autre camp (comme pour les troupes) et devient une toile écrue quand personne ne tient la position (`banniereNeutre`, `js/render.js`).

## Les deux vues

La partie se joue dans **deux vues**, à passer d'une à l'autre à tout moment sans l'interrompre (`Game.basculerVue`,
`js/main.js`) : même endroit, même zoom, mêmes gestes.

- **La vue classique** (`js/render.js`) : plongeante, des images calculées d'avance posées sur une carte plate.
- **La vue à 360°** (`js/vue360.js`) : la même partie en vraie 3D (WebGL, three.js). On y entre par le bouton « 360° »
  sous la mini-carte, ou en tournant deux doigts. Deux doigts la font tourner, s'incliner et zoomer ; la boussole
  remet le nord en haut ; à la souris, molette enfoncée. Un doigt déplace, choisit, commande et bâtit comme d'habitude.

Ce que montre la vue à 360° :

| Quoi | Comment |
|---|---|
| Bâtiments, chantiers, navires, arbres, or, baies | les modèles de l'atelier Blender, lumière déjà cuite dans leur image (`assets/vue360/`) ; une version allégée de chacun sert au loin |
| Murs, portails, tours prises dans la ligne | un seul modèle par peuple, dont chaque pièce (demi-pan, nœud, battant) est répétée par la carte graphique le long du rempart (`js/remparts360.js`) |
| Troupes et engins, cerfs, biches, cochons | de vrais corps, que la carte graphique plie os par os (`js/troupes360.js`) : les gestes de l'atelier, fondus d'une image à l'autre et d'un geste au suivant ; tous ceux d'une sorte en un seul dessin ; l'ombre exacte de la planche, calée sur leur cap, est dépliée au sol |
| Poissons | un petit corps en volume qui ondule de la tête à la queue, vu à travers l'eau (`js/poissons360.js`) |
| Oiseaux | un petit corps et deux ailes à deux articulations, que la carte graphique fait battre (`js/oiseaux360.js`) |
| Troupes sans modèle, ou dont le modèle est en route | leur planche de la vue classique, dressée face à l'œil : la direction affichée est celle de la troupe *moins* celle de la caméra |
| Sol, routes, rivages | les tronçons peints par la vue classique, posés à plat ; l'eau y ondule et brille |
| Brouillard de guerre | le même masque ; ce qu'on n'a jamais vu est une mer de nuages |
| Barres de vie, ordres, cadre de sélection | les dessins de la vue classique, sur une toile transparente par-dessus |

`js/tour.js` tient la caméra (angle, inclinaison, passage écran ↔ carte) et dit **ce que le doigt désigne** : un corps
dressé cache le sol qui est derrière lui, on ne peut donc pas s'en tenir au point du sol sous le doigt
(`Tour.viser`, `Game.pointVise`). `js/vue360-matieres.js` porte les matières (sol, modèles, images dressées ou
couchées, marques), `js/modele360.js` relit un modèle comprimé.

**Une troupe en volume** a une ligne `"troupe": true` dans `assets/vue360/modeles.json`, au nom de sa planche
(`assets/troupes/<nom>.json`), et trois fichiers : `<nom>.bin` (sa forme, ses os), `<nom>-gestes.bin`, `<nom>.webp`. Ses
gestes portent les noms des clips de la planche ; c'est la planche qui dit où en est le geste (sa *part*, de 0 à 1), le
nombre d'images peut différer. L'opacité de son image dit l'étoffe du camp : 255, rien ; 128, toute — bleue telle quelle,
rouge en face ; une teinture achetée se cuit sur le reste à l'arrivée du modèle. Les modèles viennent trois par trois, ceux
qu'on regarde puis ceux du joueur ; ils s'en vont quand plus personne de cette sorte n'est en vie, ou au-delà de 96 Mo.

Rien de tout cela n'est chargé tant qu'on n'ouvre pas la vue : three.js et les modèles de ce qui est à l'écran viennent
alors (barre dans le bouton), les autres à mesure ; ils sont gardés dans un cache à part (`aem-vue-360-…` dans `sw.js`
— **changer son numéro quand un modèle change**). Si le téléphone peine, la vue réduit d'elle-même sa finesse ; s'il
ne sait pas faire de 3D ou que la mémoire graphique manque, la partie continue en vue classique. Une minute après le
retour en vue classique, elle rend sa mémoire.

Refaire les modèles : `atelier-blender/vue-360/LISEZMOI.md`.
Tests : `node test/tour.test.js`, `node test/troupes360.test.js` (ce que l'atelier a livré, contre les planches), et dans un navigateur
`node test/vue360.test.mjs`, `node test/troupes360.test.mjs` (`VRAIS=nor-guerrier` : la taille et la clarté
de ce modèle-là, contre son image ; `MODELES=<dossier>` : ceux que l'atelier vient d'écrire, avant de les poser dans le jeu).

## Architecture

```
jeu/
├── index.html            page unique
├── css/jeu.css           interface (DOM), pensée « pouce d'abord »
├── css/progression.css   classement, coffres, collection
├── css/royaume.css       la matière de tout ce qui n'est pas la carte : bronze, cuir, parchemin
├── js/
│   ├── config.js         données de jeu et équilibrage
│   ├── utils.js          maths, RNG déterministe, tas binaire, grille spatiale, bruit
│   ├── map.js            génération procédurale, terrain, ressources, blocage
│   ├── mer.js            la mer : plans d'eau, bancs de poissons, rives où poser un port, cartes marines
│   ├── rendu-mer.js      le dessin de la mer : bancs qui tournent, sillages, poses des navires, naufrages
│   ├── oiseaux.js        les petits oiseaux du décor : ils picorent, s'envolent à l'approche d'une troupe, passent au-dessus de la carte (rien à voir avec la partie)
│   ├── pathfinding.js    A* 8 directions, budget de nœuds (le lissage se fait en marchant)
│   ├── entities.js       unités (machine à états), animaux, bâtiments, projectiles
│   ├── game.js           le monde : ordres, économie, combat, troupeau, brouillard, victoire
│   ├── ai.js             l'adversaire
│   ├── adversaire.js     … de combien il lève le pied quand le joueur perd, et comment il revient
│   ├── ai-debarquement.js  ses débarquements : port, embarquement, traversée, tête de pont
│   ├── formation.js     l'ordre de bataille d'un groupe : solides devant, tireurs derrière, soigneuses au fond
│   ├── scenarios.js      les scénarios : vagues, monstre-chef, buts à étoile, défi du jour
│   ├── save.js           sauvegarde et reprise, palmarès, profil du joueur
│   ├── progression-config.js  classement, ligues, coffres, niveaux : tous les réglages
│   ├── progression.js    … et toutes les règles, en fonctions pures
│   ├── progression-ecrans.js  bandeau de ligue, coffres, probabilités, collection
│   ├── collections-config.js  le catalogue des pièces de collection : emblèmes, cadres, bannières, mots de titre
│   ├── collections-ecrans.js  l'Album, une collection, le blason, la route de la saison et le Passe
│   ├── blason.js           le dessin des pièces : un emblème ou un cadre est une case de sa planche, les bannières sont tracées
│   ├── lumiere.js          la lumière du jour : ombres de nuages qui glissent sur la carte, soleil doré entre elles
│   ├── teintures.js        les teintures des troupes : où est l'or sur un modèle, et ce que chaque matière en fait
│   ├── edition.js          l'édition (web ou magasin), le nom du jeu, l'éditeur
│   ├── rangement-durable.js   second rangement du profil, là où la page en offre un
│   ├── render.js         Canvas 2D : sol en tronçons, entités, brouillard, minimap
│   ├── sprites.js        atlas d'illustrations, couleur d'équipe, textures de sol
│   ├── decor.js          plantation du décor (rivages, campagne)
│   ├── decor-pieces.js   table des pièces de decor.webp (générée)
│   ├── icones.js         pictogrammes vectoriels (game-icons.net)
│   ├── vue360.js         la vue à 360° : la partie en cours en vraie 3D (chargée à la demande)
│   ├── troupes360.js     … ses troupes et ses bêtes en volume : poses, fondus, camps et teintures
│   ├── vue360-matieres.js  … ses matières (nuanceurs) : sol et eau, modèles, images dressées, marques au sol
│   ├── remparts.js       les règles des remparts : raccords, portail, verrou, brèche, tracé
│   ├── remparts-dessin.js   … leurs images dans la vue classique ; remparts-planche.js, la table de ces images (écrite par l'atelier)
│   ├── trace-rempart.js  … le tracé au doigt
│   ├── ai-rempart.js     … l'enceinte que l'ordinateur bâtit en Difficile
│   ├── remparts360.js    … les remparts de la vue à 360°
│   ├── modele360.js      … un modèle comprimé de l'atelier, relu
│   ├── tour.js           la caméra qui tourne et s'incline, et ce que le doigt désigne
│   ├── input.js          gestes tactiles et souris
│   ├── ui.js             HUD, sélection contextuelle, menus
│   ├── audio.js          sons : échantillons (assets/sons) joués par Web Audio, synthèse en repli
│   ├── musique.js        musique de fond : accueil, partie, bataille qui prend le relais
│   ├── ordres.js         les ordres des joueurs sous une forme qui se transmet (jeu à plusieurs : la couture du réseau)
│   ├── fiches-troupes.js les fiches écrites des troupes (rôle, bat, craint, conseil)
│   ├── modele3d.js       unités 3D (milicien, villageois, archer, Arbalétrier, Archer monté, lancier, Atlante, Champion, Éclaireur, Cavalier, Bélier, Catapulte, Prêtresse, Pavoisier, Frondeur, Sapeur, Hydre) et celles des trois autres peuples : planches toutes faites, sorties de l'atelier Blender
│   ├── attente-planche.js où trouver l'image d'attente de chaque troupe (générée : atelier-blender/scripts/attente.py)
│   ├── main.js           écrans et boucle de jeu
│   └── vendor/           three.js réduit au nécessaire (chargé à la demande)
├── assets/               illustrations et textures (voir assets/SOURCES.md)
├── outils/ios/           l'application iOS : réglages du projet Xcode, icône et écran de lancement, essai de fumée
├── magasin/              l'application des magasins (Capacitor 8) : projet Xcode versionné (ios/), contenu web refait (voir magasin/LISEZMOI.md)
├── icons/                icônes de l'application
├── test/                 tests (voir plus bas)
├── package.json          scripts, Playwright en dépendance de développement
├── manifest.webmanifest  installation sur l'écran d'accueil
└── sw.js                 cache hors ligne
```

Choix structurant : **la simulation ne dépend pas du navigateur**. `config`,
`utils`, `map`, `pathfinding`, `entities`, `game`, `ai`, `save` et
`progression` — ainsi que `decor` et `decor-pieces`, que le test headless
vérifie — tournent tels quels
sous Node, ce qui permet de tester des parties entières sans rendu.

La boucle est à **pas fixe** (20 ticks/s) avec rattrapage plafonné ; le rendu
tourne au rythme de l'écran (60 images/s mesurées sur mobile). Les recherches de
chemin sont mises en file avec un budget par tick pour éviter les à-coups.

## Tests

```bash
cd jeu
npm test                  # sans écran : 1 638 vérifications en dix-sept fichiers — deux IA jouent 16 minutes, sauvegarde comprise, puis les réglages d'octobre (test/reglages-*.test.js), la direction artistique (test/da-*.test.js), le classement (test/progression*.test.js, test/rangement-durable.test.js) et les trois troupes des ligues 6 à 8 (test/troupes-nouvelles.test.js)
npm run test:navigateur   # Chromium (Playwright) : 213 vérifications — chargement, gestes, rendu, images/s
```

Le test headless vérifie que l'économie tourne, que les âges sont atteints, que
des combats ont lieu et que l'état reste cohérent, puis chaque attitude, la
garnison et la cloche, la répartition des groupes, la file et l'affectation des
chantiers, la sauvegarde et la reprise à l'identique, le mode Express, le
déplacement, la récolte collée au gisement, le décor et le troupeau. Le test
navigateur vérifie qu'il n'y a aucune erreur console, que le rendu tient 30+
images/s, que les gestes (sélection, ordre, pose de bâtiment, zoom, appui long)
répondent, et contrôle les illustrations, la recoloration d'équipe, le sol, le
rivage et le décor.

Chaque bug corrigé garde son test : ceux de la relecture de septembre ont chacun
une vérification écrite à partir du script qui l'a reproduit, qui échoue sur le
code d'avant et passe après.

## Le troupeau

Des **hardes** vivent sur la carte : trois ou quatre **cochons** à six à neuf
cases de chaque Centre-Ville, et des hardes de **cerfs** loin des bases. Ils pâturent
autour de leur point d'attache, ne comptent pas dans la population et ne sont
la cible de personne d'eux-mêmes — les soldats les ignorent.

- **Le cerf se chasse** : touchez-le avec des villageois en main. Frappé, il
  détale quelques cases puis s'arrête, et le chasseur le rattrape à l'arrêt.
  Abattu, il laisse une **carcasse** de 140 de nourriture, qui ne bloque pas le
  passage ; le chasseur la dépèce sans nouvel ordre et rapporte la viande au
  dépôt le plus proche.
- **Le cochon se capture** : une unité — villageois ou soldat — qui passe à
  moins de 1,6 case le fait sien. Il cesse alors d'errer, se sélectionne et se mène au doigt comme
  une unité ; menez-le au village, puis touchez-le avec un villageois pour
  l'abattre — 100 de nourriture. Les unités adverses peuvent capturer les
  vôtres de la même façon, si aucune des vôtres ne se tient à moins de 1,6 case
  pour le garder.

Un ordre donné *à côté* d'un animal reste un ordre de déplacement : seul un
doigt posé sur la bête déclenche la chasse.

**À l'écran** (`js/betes.js`), un « cerf » de la partie est un cerf à bois une
fois sur trois, une biche sinon (`Animal.aspect`, tiré de son numéro : rien à
sauvegarder, rien de changé aux règles). Une bête marche, galope quand elle
fuit, et s'arrête la tête haute avant de brouter ; une bête sauvage relève la
tête juste avant de repartir. Abattue, elle tombe sur le flanc là où elle était,
et ce corps est la carcasse : il diminue à mesure qu'on le dépèce. La partie
sauvegardée retient où et comment il est tombé (`res.corps`). Les images et les
modèles viennent de l'atelier (`atelier-blender/scripts/betes.py`).
Tests : `node test/betes.test.js`.

## Les images et les icônes

Le jeu n'a longtemps affiché **aucune image** : tout était dessiné au code, et
les pictogrammes étaient des **emoji**. C'était le point faible visible — un
emoji se dessine différemment sur chaque téléphone, si bien qu'un Centre-Ville
n'avait pas la même tête sur un Samsung et sur un iPhone.

**Les 52 pictogrammes sont désormais des tracés vectoriels** (`js/icones.js`,
73 Ko) issus de [game-icons.net](https://game-icons.net), sous licence
**CC BY 3.0**. Ils sont rendus par le même jeu de données dans le DOM (balises
`<svg>`) et sur le canvas (`Path2D`), donc nets à tout zoom et teintables : la
couleur vient du texte qui les porte. Les auteurs sont cités dans l'écran
**Crédits**, accessible depuis le menu de pause — c'est ce que la licence exige.

Les **illustrations** (`assets/`, 26 fichiers, 1 445 Ko, plus 155 Ko de textures
de sol et d'eau) viennent de planches générées par l'auteur du dépôt —
personnages, bâtiments, arbres, eau, ornements, animaux —, détaillées dans
`assets/SOURCES.md`. L'interface en reprend trois : le chevalier de l'écran
d'accueil, le portrait du milicien dans le panneau de sélection, et le chevalier
à terre de l'écran de défaite. Le portrait de l'adversaire est le même fichier,
passé en rouge par rotation de teinte — plutôt qu'une seconde image à
télécharger.

Le choix des icônes a été fait sur mesure : une icône doit tenir **à 24 px en
une seule couleur**, et deux concepts voisins ne doivent pas se ressembler.
D'où, par exemple, le trio caserne / archerie / écurie rendu par trois formes
sans recouvrement possible — un X d'épées, un disque de cible, un fer à cheval.

### Les personnages sont des modèles, rendus d'avance

Chaque troupe de chaque peuple est modélisée, animée et rendue dans Blender
(`atelier-blender/`), sous l'angle et la lumière des bâtiments : cinq directions,
les trois autres en miroir, et pour chaque pose sa vraie ombre au sol
(`*-ombre.webp`). L'image affichée d'une marche est choisie sur la **distance
parcourue** et non sur l'horloge : les jambes suivent le sol, une unité lente
marche lentement, une unité arrêtée reprend sa pose de repos.

Il n'y a **qu'un style**. Tant que les planches d'une troupe ne sont pas arrivées,
le jeu montre son **image d'attente** (`troupes/attente-*.webp`) : elle-même, au
repos, prise dans sa vraie planche. Les anciens dessins (chevalier peint, lancier
en pixel art, essais KayKit) sont rangés dans `atelier-blender/anciens-dessins/`.

Le personnage est dessiné plus grand que l'emprise de l'unité — comme dans AoE,
sinon un chevalier de dix-huit pixels ne se lirait pas — et posé sur un **socle
aux couleurs du joueur** : de loin une armure reste une tache sombre, et
l'appartenance doit se lire d'un coup d'œil.

**Collé au gisement.** Un villageois ne récolte pas à une case de vide : il
choisit, avant de partir, le point où se tenir — le corps contre la case, sur
un de ses côtés. L'ouest ou l'est de préférence (les poses de travail sont de
profil : posté au nord, il regarderait à côté), puis le nord et le sud, puis
les angles ; à préférence égale, le plus proche, et un côté déjà pris par un
autre récolteur de la même case est laissé tant qu'il en reste — trois
bûcherons sur un arbre se répartissent ses flancs. Le chemin vise ce point ;
s'il est tenu ou impossible (un coin), il se contente d'où il est, et si le
point n'est pas joignable du tout, n'importe quel côté fait l'affaire avant de
condamner la case. Le point choisi est sauvegardé avec l'unité : une partie
reprise le garde.

**Le villageois travaille pour de vrai** : onze gestes — repos, marche, cueillir,
construire, porter, couper, piocher, dépecer… La pose suit l'état de la simulation
et l'outil suit le gisement : devant des baies ou une ferme il cueille, devant un
arbre il abat à la hache, devant l'or il pioche, sur une carcasse il travaille au
maillet, devant un chantier ou un ennemi il frappe au marteau, chargé de bois il
porte son fagot (vu de profil ; sinon la marche ordinaire, la pastille dit la
charge), à l'arrêt il souffle. Les poses se cadencent sur l'horloge, décalées par
unité pour que dix bûcherons ne frappent pas en chœur.

**Fluidité, netteté et couleurs des personnages.** Ce qui fait qu'un modèle rendu en
images ne paraît ni saccadé, ni flou, ni terne :

- *Positions lissées* — la simulation avance vingt fois par seconde, l'écran
  affiche soixante images : le temps d'un dessin, unités et projectiles sont
  placés entre leur position d'avant le dernier pas et l'actuelle
  (`World.lisser`, `js/game.js`). Ils glissent au lieu d'avancer par à-coups ;
  la simulation, elle, ne voit rien (les vraies positions sont remises
  aussitôt). Coups, impacts et chutes avancent eux aussi entre deux pas.
- *Une image à la fois, et assez d'images* — seize images pour un tour de
  marche, douze pour un coup ou un repos, treize pour une chute, et le rendu
  dessine la plus proche (`Renderer.poserImage3D`). Un temps, chaque image se
  fondait dans la suivante : le mouvement était continu, mais le personnage
  était en permanence la superposition de deux poses — membres dédoublés,
  contour voilé, même au repos. Sur un téléphone, ce voile se voyait plus que
  le pas d'une image à l'autre. Les gestes lents ont donc reçu plus d'images
  (cueillette quatorze, Sphinx au repos seize), les engins à l'arrêt
  une seule.
- *Une vue qui ne tremble pas* — le cap de la simulation est recalculé vingt
  fois par seconde, poussée des voisines comprise : près de la limite entre
  deux vues, une troupe en groupe sautait de l'une à l'autre à chaque pas, et
  l'œil fondait les deux silhouettes. Le cap affiché est lissé sur un dixième
  de seconde et ne change de vue qu'après avoir franchi la limite d'une
  dizaine de degrés (`Renderer.vueDe`) ; de même, une troupe arrêtée que ses
  voisines repoussent ne repasse plus à la marche (`unitAnim`). La barre de
  vie et la pastille de charge sont posées au-dessus de la tête, au pixel, et
  non plus en travers du torse.
- *Pixel pour pixel sur le téléphone* — la toile du jeu suit l'écran jusqu'à
  trois pixels par point (elle était plafonnée à deux, donc étirée une fois et
  demie sur un iPhone). Le zoom de départ est calé sur un zoom « net »
  (`zoomDeDepart`, `js/main.js`) — sur un iPhone, 2/3 : une case d'atlas couvre
  exactement ses pixels d'écran. La caméra se pose sur un pixel entier de la
  toile, et troupes et bâtiments avec elle (`calerX`, `calerY`) : sol,
  bâtiments et troupes, tous à deux pixels par pixel monde, sont recopiés sans
  rééchantillonnage. Un fantassin y fait 84 vrais pixels de haut, au lieu de
  43 étirés sur 64 ; on voit dix-huit cases en largeur au lieu de vingt-quatre.
  En fin de pincement, un zoom tout proche d'un zoom net s'y cale (`calerZoom`).
- *Garde-fou de cadence* — par fenêtres de cent vingt images
  (`Renderer.surveillerCadence`) : deux fenêtres de suite sous quarante-cinq
  images par seconde, et la toile passe à deux pixels par point pour une
  fenêtre témoin (quarante images : pendant qu'elle dure, toute l'image est
  plus douce). Nettement plus rapide : on y reste, le zoom de départ se
  recale à 0,5. Pas mieux (un téléphone en économie d'énergie tourne à trente
  images par seconde quoi qu'on dessine) : on remonte à trois, et on ne
  réessaiera que si le jeu ralentit nettement. Le menu de
  pause offre aussi le choix à la main, « Finesse de l'image : Fine /
  Légère », retenu d'une partie à l'autre, et dit la finesse réellement
  affichée ; `?dpr=2` dans l'adresse l'impose pour un essai.
- *Cinq directions, trois en miroir* — sud, sud-est, est, nord-est et nord
  sont livrées ; nord-ouest, ouest et sud-ouest sont leur miroir, comme dans
  Age of Empires (un soldat tourné vers l'ouest tient donc son arme de la
  main gauche).
- *Une colonne par direction* — dans l'atlas d'une animation, chaque
  direction a sa colonne, à sa largeur, avec sa propre ancre (`planches_troupes.py`,
  atelier Blender) : un corps étendu de profil ne réserve plus sa longueur
  aux vues de face et de dos, ni une place vide de l'autre côté de ses pieds.
  Les atlas des quatorze troupes d'un camp pèsent 159 Mo — ils en pesaient
  201 avec une case commune et moins d'images, 372 en huit directions. Si la
  mémoire graphique manque, l'illustration sert à la place ; le sol, lui,
  passe au niveau grossier puis à des tuiles de couleur — jamais un écran
  noir.
- *Couleur d'équipe* — reconnue par l'atelier, et marquée
  dans l'opacité du pixel (paire : le tissu du camp, `estDuCamp`) ; l'acier clair d'une lame n'en fait
  pas partie. L'atlas de l'autre camp ne se fabrique qu'à la première unité de
  ce camp à l'écran.

Les deux essais de 3D utilisent le même modèle, un chevalier libre de droits
(KayKit, CC0) en attendant celui de l'auteur, et la **même caméra** — la case
rendue en direct se pose exactement comme une case de l'atlas précalculé, et
leur éclairage est étalonné l'un sur l'autre (couleur moyenne d'une même pose à
un niveau près). En direct, chaque unité est rendue dans une case d'un canevas
WebGL hors écran au début de l'image, puis recopiée à sa place dans l'ordre du
peintre : un arbre ou un toit devant elle la cache toujours. three.js (614 Ko)
et le modèle (527 Ko, 220 compressés) ne se téléchargent que si l'on choisit ce style ; sans
WebGL, l'atlas précalculé le remplace. Le détail de la chaîne est dans
`assets/SOURCES.md`.

Le choix est retenu d'un lancement à l'autre. Sans service worker, l'atlas
peint n'est téléchargé que si on choisit ce style — l'animé, style par défaut,
l'est toujours ; une fois le jeu installé, le service worker garde les deux pour
le hors-ligne (107 Ko à eux deux), l'atlas de la 3D précalculée avec eux
(406 Ko), three.js et le modèle au premier usage. Le verdict à
l'écran est net : **la marche dessinée l'emporte**. À la taille d'une unité, ce
qui se lit n'est pas le détail d'un personnage mais son mouvement ; la peinture
réduite devient une tache sombre. Elle garde sa place là où elle est vue en
grand — accueil, portrait, écran de fin.

### Douze bâtiments illustrés, un palais en tête

Tous les bâtiments portent une illustration (`assets/*.webp`, 491 Ko pour les
douze) : un palais à dômes bleus pour le Centre-Ville, une forteresse pour la
caserne, puis archerie, écurie, atelier de siège, forge, maison, moulin, camp de
bûcherons, camp minier, ferme et tour de guet — même cité, même vue de trois
quarts, mêmes tridents. Ils sont dessinés **plus grands que leur emprise** —
172 px pour le palais, 158 pour les autres 3×3, 108 pour les 2×2 (64 px) — et
posés par leur ligne de sol sur le bord sud : le bâtiment monte au-dessus des
cases situées derrière, le parvis déborde devant, sur les cases praticables, où
les unités marchent. C'est le compromis d'Age of Empires : des bâtiments de
trois quarts sur un sol vu de dessus.

Deux détails de rendu qui comptent : les bâtiments sont classés à leur **bord
nord** dans l'ordre du peintre (pas à leur centre), pour qu'une unité qui longe
le mur passe toujours devant le débord ; et un chantier **sort de terre** — on
ne révèle l'illustration que jusqu'à la hauteur atteinte, parvis d'abord, murs
ensuite, dômes à la fin. Un bâtiment adverse est le même fichier passé au rouge
par la fenêtre de teinte du chevalier : dômes, toits et bannières changent de
camp, la pierre blanche et l'eau des fontaines restent.

Le doigt suit la peinture : sous un point, le bâtiment retenu est celui dont
l'image y est **opaque** et qui est peint en dernier — un chantier ne compte que
pour la part déjà sortie de terre. Sans cela, avec douze bâtiments qui se
chevauchent, toucher une maison en chantier au pied du palais sélectionnait le
palais ; le test navigateur l'a pris sur le fait.

Le « peps » : réduites de 1254 à 150 px, les illustrations sortaient ternes, et
la quantification à 64 couleurs de la première chaîne aplatissait les dégradés.
Chaque atlas reçoit désormais, après réduction, un masque flou léger, +16 % de
saturation et +10 % de contraste, puis un WebP avec pertes (qualité 86) à
l'alpha intact ; les arbres passent de 73 à 95 px de haut — trois cases, un
arbre dépasse une maison. La chaîne est décrite dans `assets/SOURCES.md`.

### Le sol est une nappe, pas un damier

Cinq textures de sol (`assets/sol-*.webp`, 348 Ko) — herbe, herbe sombre,
terre, sable et eau —, faites dans l'atelier Blender du dépôt. Elles sont traitées
comme des **nappes continues** : chaque case montre le morceau de nappe qui
correspond à sa position dans le monde, si bien que deux cases voisines se
prolongent sans couture et que rien ne trahit la grille.

Les **lisières** ne suivent pas la grille non plus. Une première version
repeignait chaque case de lisière élargie de 8 px à travers un masque qui
s'estompe : la frontière restait un escalier de cases, à peine adouci — « ça
fait bizarre ». Désormais chaque terrain a un **masque de couverture** : le
champ « ce terrain, ou un plus prioritaire » vaut 1 au centre de ses cases, 0
au centre des autres, et s'interpole entre les deux — sa ligne de niveau 0,5
passe par le milieu des bords de case et coupe les angles en diagonale. Un
bruit périodique l'ondule (jusqu'à 9 px), puis un seuil doux large de 10 px
donne l'opacité avec laquelle la nappe se pose. Les terrains se posent par
priorité croissante (terre, sable, herbe, herbe sombre, eau) ; les champs étant
emboîtés, chaque nappe ne garde sous les couches du dessus que sa part, et à
une lisière herbe/terre aucun sable ne transparaît. Les masques se calculent à
2 px monde par texel (moins d'une milliseconde par tronçon) et s'agrandissent
avec lissage ; chaque couche n'est composée que sur le rectangle où son masque
n'est pas nul.

L'herbe sombre, elle, se fond dans la claire sur une case entière, et une teinte
très lente passe sur les terres : la nappe ne se voit plus se répéter.

**L'eau a des bords, et une profondeur.** Une transformée de distance depuis la
ligne de rivage ondulée donne à chaque texel sa distance au bord. Le rendu en
tire une **plage** qui descend sous une eau d'abord transparente, un **sable
mouillé**, une **ligne d'écume** qui se rompt par endroits, et une couleur qui va
du turquoise au bleu soutenu à mesure qu'on s'éloigne de la terre. Un **ressac**
léger court vers la plage — six petites images par tronçon riverain, fondues
l'une dans l'autre — et quelques éclats de soleil s'allument sur l'eau. En pause,
rien ne bouge ; en finesse « Légère », l'eau est immobile.

**La carte est décorée.** Soixante-quinze pièces (`assets/decor.webp` : rochers,
galets, touffes, roseaux, buissons fleuris, fougères, couvre-sol, agaves,
pampas, nénuphars, fleurs en quatre couleurs), modelées et rendues dans
l'atelier Blender avec la même lumière que les arbres et le sol, ombre
comprise, et le jeu les pose lui-même (`js/decor.js`). Le long de l'eau, un plan d'eau de 40
cases ou moins est une **mare**, ceinte de rochers serrés, de roseaux et de
nénuphars ; au-delà, un **lac** prend une plage de rochers épars, de galets et
de touffes. Partout ailleurs, la **campagne** suit le sol : herbe, bouquets de
fleurs, buissons et couvre-sol sur les prés ; cailloux, agaves, pampas et touffes
sèches sur la terre et le sable ; fougères et un peu plus de tout au pied des
forêts. Tout se déduit de la carte par un
hachage de la case et de la graine — la simulation n'en sait rien, une unité
traverse un rocher, et une partie reprise retrouve son décor. Rochers, amas,
roseaux, buissons, fougères, agaves et pampas entrent dans l'ordre du peintre
avec les unités ; le reste — galets, nénuphars, fleurs, touffes, couvre-sol —
est cuit dans les tronçons de sol mis en cache, et ne coûte rien à chaque
image.

Le sol est **pré-rendu par tronçons** de 8×8 cases dans des canvas hors écran
mis en cache (le terrain ne change presque jamais — un gisement d'or épuisé
laisse de la terre, et les tronçons qui couvrent la case sont refaits —, le
brouillard se peint par-dessus) :
une image affiche une dizaine de tronçons au lieu de trois cents cases et
d'autant de compositions — c'était 48 images par seconde en direct, c'est 60 en
cache, et 57 pendant un défilement continu qui rend dix tronçons frais par
seconde. Les tronçons se recouvrent de 8 px sur les mêmes texels, sans quoi un
zoom fractionnaire laissait voir une couture anticrénelée entre deux images
posées bord à bord. Une version demi-taille sert au zoom arrière, où réduire
une nappe de trop scintille au défilement.

Le raccord bord à bord des textures, qui ne l'étaient pas, est décrit dans
`assets/SOURCES.md` — avec la ligne à mi-période qu'un premier fondu laissait
en jeu, mesurée puis éliminée.

### Les arbres, les baies et l'or sont dessinés

Six essences d'arbres en deux silhouettes, quatre buissons à baies et quatre
gisements d'or (`assets/arbres.webp`, `baies.webp`, `or.webp`), faits dans l'atelier
Blender du dépôt, à une seule échelle. Une forêt a son essence dominante, et
des saules poussent au bord de l'eau. Plus hauts que leur case, ils entrent dans
l'**ordre du peintre** avec les unités et les bâtiments : une unité passe derrière
un arbre quand elle est derrière, devant quand elle est devant. Un gisement qui
s'épuise rapetisse un peu — de loin, on voit ce qu'il reste. Taille et place
varient un peu d'une case à l'autre, pour qu'une forêt ne soit pas un verger.

### La couleur d'équipe se calcule au chargement

L'illustration d'origine sert un camp, l'autre est recalculée une fois pour
toutes dans un canvas hors écran — plutôt qu'un filtre appliqué à chaque image,
qui ne rend pas la même chose d'un navigateur à l'autre.

La règle ne peut pas être la même partout. Sur la cape peinte, un simple échange
des canaux rouge et bleu suffit. Sur le chevalier animé, l'armure est un **acier
bleuté** juste à côté du bleu franc du bouclier : l'échange faisait virer toute
l'armure au cuivre. On bascule donc une **fenêtre de teinte** (200°–255°,
saturation > 0,32), ce qui prend le bouclier et le tabard en épargnant l'acier.
Le lancier utilise la même mécanique dans l'autre sens, autour des rouges francs,
pour épargner la peau et le cuir.

Un test compare les deux variantes pixel à pixel : 20 % des pixels sont repeints,
**aucun pixel d'acier n'est touché**, et il ne reste aucun bleu franc côté adverse.

Toute unité sans illustration garde son rendu dessiné au code, et le jeu reste
jouable si une image ne charge pas. Avec 60 unités en marche à l'écran, les deux
styles tiennent **60 images par seconde** sur un Pixel 7 émulé.

### Animation des unités

À cette taille, ce qui se lit n'est pas le détail d'un personnage mais le
**mouvement**. Les unités ont donc une cadence de marche calée sur la distance
parcourue (une unité lente balance lentement, une unité bloquée ne pédale pas
sur place), un coup d'arme qui part en arrière puis balaie vers l'avant, et des
**éclats de matière** : copeaux bruns sous la hache, poussière grise sur un
chantier, étincelles au choc, projection à la mort. Tout cela vit dans le rendu,
jamais dans la simulation — une partie rejouée à la même graine reste identique.

## Réglages

Presque tout l'équilibrage est dans `js/config.js` : coûts, temps, points de vie,
armures, bonus de dégâts, taux de récolte, coûts des âges, paramètres de
difficulté, tailles de carte, animaux, **formats de partie** (`GAME_MODES`) et
**vitesses** (`GAME_SPEEDS`). Restent codés ailleurs : l'effet des technologies
(`game.js`, `applyTech`), la taille et la distance des hardes (`game.js`,
`spawnHerds`), le rayon de capture d'un cochon (`entities.js`), le barème du
score (`game.js`, `score`) et le rythme des vagues de l'IA (`ai.js`).

## La sauvegarde, en deux mots

`js/save.js` ne stocke **pas la carte** : il stocke sa *graine*. La génération
étant déterministe, il suffit de rejouer ce qui a changé depuis — les gisements
épuisés, ce qu'il reste dans les autres, ceux marqués injoignables et les
carcasses nées en cours de partie. Le reste (joueurs, unités et animaux avec
leur pâture, bâtiments et ralliements, flèches en vol, IA, brouillard exploré,
file des demandes de trajet, état des générateurs aléatoires, minuteries
internes) est repris champ par champ.

C'est exigeant, et c'est vérifié comme tel : le test compare une partie qui
continue avec la même partie sauvegardée puis rechargée, et exige que les deux
restent **rigoureusement identiques** 60 secondes plus tard — positions au
centième de pixel, points de vie, contenu des gisements, décisions de l'IA. Un
seul champ oublié fait diverger les deux parties et échouer le test.

Une sauvegarde fait quelques dizaines de kilo-octets en début de partie, de 120
à 160 Ko après un quart d'heure ou une demi-heure, et vit dans `localStorage`, sous la clé
`aem.partie`. Un numéro de version accompagne le format : une sauvegarde
plus ancienne est refusée plutôt que relue de travers.
