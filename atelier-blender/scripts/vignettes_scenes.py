# vignettes_scenes.py : la liste des 126 scènes de l'album (vignettes.py les monte). L'ordre est celui de jeu/js/collections-config.js ;
# la clé de chaque ligne est l'identifiant de la pièce (les sauvegardes le contiennent : il ne change pas), le nom est celui du jeu.
from vignettes import *
D=decor; C=capitale; GLACE=(.62,.86,1.12); BLANC=(1.10,1.12,1.18); FANTOME=(.36,.86,.80); LUNE=(.45,.66,1.)
def s(*a,**k): return (a,k)
NOMS={}   # clé -> nom français
def planche(L): NOMS.update({c:n for c,n,_ in L}); return [(c,x) for c,_,x in L]
def bassecour(): return planche([
 ('cochon-couronne','Cochon des bois',s(D('prairie-foret0',.45,.55,1.9),T('cochon','repos_1',.3,l=.86,y=.88))),
 ('poule-guerriere','Biche aux aguets',s(D('prairie-rive0',.45,.62,1.5),T('biche','marche_1',.1,h=.82,y=.91))),
 ('mouton-volant','La Biche et son faon',s(D('prairie-foret2',.35,.45,1.7),T('biche','marche_2',.3,h=.72,x=.54,y=.84),T('biche','repos_1',.2,h=.42,x=.26,y=.94))),
 ('cerf-a-lunettes','Cerf au galop',s(D('toundra-foret1',.38,.55,1.6),T('cerf','course_2',.35,l=.92,y=.88))),
 ('ane-charge','Compagnie de cochons',s(D('toundra-rive2',.60,.62,1.6),T('cochon','marche_2',.2,l=.52,x=.66,y=.62),T('cochon','marche_1',.6,l=.60,x=.34,y=.78),T('cochon','repos_1',.5,l=.56,x=.70,y=.95))),
 ('chevre-du-rempart','Cerf des neiges',s(D('neige-foret1',.45,.62,1.7),T('cerf','marche_1',.3,h=.90,y=.93),heure='froid',neige_=60)),
 ('canard-amiral','Harde au bord de l’eau',s(D('prairie-rive1',.42,.52,1.4),T('biche','repos_2',.2,h=.40,x=.70,y=.56),T('cerf','marche_1',.6,h=.70,x=.36,y=.84),T('biche','marche_1',.5,h=.46,x=.76,y=.93),heure='soir')),
 ('cochon-chevalier','Biche de l’oasis',s(D('desert-foret0',.5,.55,1.5),T('biche','marche_2',.5,l=.82,y=.88,miroir=True),heure='soir')),
 ('roi-des-cochons','Le Grand Cerf',s(D('toundra-rive1',.55,.45,1.5),T('cerf','marche_2',.2,rogne=(.30,0,1,.72),h=1.04,x=.44,y=1.06,ombre=False),heure='soir',braises_=10))])
def maree(): return planche([
 ('crabe-garde','Milicien au bouclier rond',s(D('prairie-foret2',.42,.52,1.6),T('milicien','attaque_1',.35,h=.84))),
 ('poisson-bouffon','Lancier au cimier',s(D('prairie-rive1',.5,.5,1.6),T('lancier','attaque_1',.45,h=.78,x=.46))),
 ('meduse-lanterne','Archer encapuchonné',s(D('prairie-foret0',.5,.6,1.7),T('archer','attaque_1',.5,h=.86,x=.46))),
 ('bernard-proprietaire','Frondeur des collines',s(D('prairie-rive2',.62,.6,1.6),T('frondeur','attaque_1',.5,h=.86))),
 ('etoile-en-vacances','Pavoisier au trident',s(D('tropiques-rive1',.5,.45,1.5),T('pavoisier','repos_1',.3,h=.84))),
 ('poulpe-forgeron','Cavalier caparaçonné',s(D('prairie-rive0',.55,.55,1.4),T('cavalier','attaque_1',.4,h=.90))),
 ('hippocampe-de-course','Triton des profondeurs',s(D('tropiques-mer0',.4,.5,1.3,3),P('triton'))),
 ('tortue-forteresse','Prêtresse des marées',s(C('atlante','jour',.62),P('pretresse',x=.46))),
 ('requin-couronne','Le Champion d’Atlantide',s(C('atlante','soir',.40),P('champion',h=1.05,y=1.08),heure='soir',braises_=12))])
def sables(): return planche([
 ('dromadaire-a-lunettes','Garde du palais',s(D('desert-foret1',.62,.55,1.6),T('sol-garde','attaque_1',.35,h=.84))),
 ('scarabee-du-soleil','Lancier du Soleil',s(D('desert-rive2',.5,.6,1.6),T('sol-lancier','attaque_1',.45,h=.78,x=.46))),
 ('cactus-boxeur','Frondeuse des dunes',s(D('desert-plaine1',.5,.55,1.6),T('sol-frondeur','attaque_1',.5,h=.86))),
 ('momie-emmelee','Fellah au travail',s(D('desert-or0',.35,.35,1.7),T('sol-fellah','attaque_1',.45,h=.82))),
 ('fennec-curieux','Chacal dressé pour la guerre',s(D('desert-foret0',.55,.62,1.6),T('sol-chacal','repos_1',.3,h=.72,y=.90))),
 ('chat-pharaon','Archère du désert',s(C('solarien','jour',.60),P('sol-archer',x=.46))),
 ('crocodile-a-bouee','Méhariste au galop',s(D('desert-rive0',.5,.6,1.4),T('sol-mehariste','attaque_1',.4,h=.90))),
 ('scorpion-barbier','Prêtre du Soleil levant',s(C('solarien','soir',.35),P('sol-pretre',h=1.06,y=1.05),heure='soir')),
 ('sphinx-qui-baille','Le Garde à tête de chacal',s(C('solarien','soir',.58),P('sol-elite',h=1.02,x=.58,y=1.05),heure='soir',braises_=14))])
def chantier(): return planche([
 ('villageois-endormi','Villageois au travail',s(D('prairie-foret1',.55,.5,1.7),T('villageois','attaque_1',.45,h=.80))),
 ('brouette-de-course','Moulin atlante',s(D('prairie-plaine2',.5,.4,1.3),B('moulin',h=.88,y=.94))),
 ('seau-perce','Grenier du désert',s(D('desert-plaine2',.5,.5,1.3),B('solariens/moulin',l=.94,y=.92))),
 ('navet-geant','Tour de guet des marais',s(D('toundra-foret2',.45,.6,1.4),B('orques/tour-guet',h=.92,y=.96))),
 ('casse-croute','Mine aux cristaux',s(D('prairie-or0',.4,.3,1.4),B('mages/camp-mineurs',l=.94,y=.92))),
 ('arbre-tetu','La Forteresse d’os',s(C('orque','marais',.5,1.12,.3,.05),brume_=((.70,.72,.55),.22))),
 ('pepite-geante','Le Palais du Soleil',s(C('solarien','jour',.5,1.10,.3,.05))),
 ('maison-de-travers','L’Observatoire des étoiles',s(C('mage','etoiles',.5,1.0,.3,.05),braises_=0)),
 ('grand-architecte','La Cité d’Atlantide',s(C('atlante','jour',.5,1.14,.3,.05),heure='soir',braises_=10))])
def gaffes(): return planche([
 ('fleche-ventouse','Gobelin aux aguets',s(C('orque','marais',.62),P('orc-gobelin'),brume_=((.70,.72,.55),.25))),
 ('carte-a-l-envers','Cogneur au hachoir',s(D('toundra-foret0',.5,.55,1.6),T('orc-cogneur','attaque_1',.35,h=.86))),
 ('bouclier-marmite','Caillasseur teigneux',s(D('toundra-rive0',.55,.6,1.6),T('orc-caillasseur','attaque_1',.5,h=.86))),
 ('lance-tordue','Embrocheur au crâne',s(D('toundra-foret1',.42,.6,1.6),T('orc-embrocheur','attaque_1',.45,h=.76,x=.46))),
 ('drapeau-blanc','Chasseur des marais',s(D('prairie-foret0',.4,.6,1.6),T('orc-chasseur','attaque_1',.5,h=.86,x=.46),heure='soir')),
 ('belier-coince','Chevaucheur de sanglier',s(D('toundra-foret2',.5,.6,1.4),T('orc-sanglier','attaque_1',.4,h=.92))),
 ('chevalier-a-l-envers','Chamane aux bois de cerf',s(C('orque','marais',.36),P('orc-chamane'),brume_=((.70,.72,.55),.3))),
 ('catapulte-a-cochon','Briseur à la grande hache',s(D('toundra-rive1',.55,.62,1.6),T('orc-briseur','attaque_1',.4,h=.90,x=.47),heure='soir')),
 ('general-boulette','Le Gros Bouclier',s(C('orque','soir',.52),P('orc-gros-bouclier',h=1.06,x=.55,y=1.09),heure='soir',braises_=22))])
def monstres(): return planche([
 ('dragon-enrhume','Loup des marais',s(D('toundra-foret2',.4,.62,1.4),T('orc-pisteur','marche_1',.3,h=.92),brume_=((.70,.72,.60),.3))),
 ('cyclope-myope','Chacal noir',s(D('desert-plaine2',.4,.5,1.5),T('sol-chacal','attaque_1',.5,l=.88,y=.86),heure='soir')),
 ('kraken-tricoteur','Destrier des étoiles',s(D('prairie-foret0',.6,.6,1.4),T('mage-chevalier','marche_1',.3,h=.92))),
 ('griffon-facteur','Sanglier de guerre',s(D('toundra-foret0',.5,.62,1.4),T('orc-sanglier','marche_2',.4,l=.98,y=.93))),
 ('minotaure-perdu','Dromadaire des sables',s(D('desert-foret1',.6,.5,1.4),T('sol-mehariste','marche_2',.3,h=.92))),
 ('sirene-rockeuse','Golem de pierre blanche',s(D('neige-foret0',.6,.6,1.4),T('mage-golem','attaque_1',.35,h=.90,x=.47),heure='froid')),
 ('phenix-frileux','Troll à la massue',s(D('toundra-foret2',.4,.5,1.4),T('orc-troll','attaque_1',.35,h=.94,x=.47),brume_=((.70,.72,.55),.25))),
 ('sphinx-aux-enigmes','Sphinx royal',s(D('desert-foret0',.55,.6,1.4),T('sol-sphinx','repos_1',.3,l=.96,y=.93),heure='soir')),
 ('hydre-aux-trois-glaces','L’Hydre et le Dragon',s(D('prairie-rive0',.5,.5,1.2),T('mage-dragon','attaque_1',.5,l=.80,x=.38,y=.60),T('hydre','attaque_1',.4,l=.80,x=.60,y=.97,miroir=True),heure='soir',braises_=20))])
def banquet(): return planche([
 ('jambon-royal','Novice en robe pourpre',s(D('prairie-foret1',.6,.6,1.6),T('mage-novice','attaque_1',.4,h=.82))),
 ('fromage-fortifie','Apprenti à la fronde',s(D('prairie-foret2',.35,.5,1.6),T('mage-apprenti','attaque_1',.5,h=.86))),
 ('tarte-aux-baies','Alchimiste de guerre',s(D('toundra-foret1',.4,.6,1.6),T('mage-alchimiste','attaque_1',.4,h=.80,x=.45))),
 ('poisson-evade','Hallebardier astral',s(D('prairie-rive2',.6,.62,1.6),T('mage-hallebardier','attaque_1',.4,h=.80,x=.45))),
 ('pain-bouclier','Messager à cheval',s(D('prairie-rive1',.5,.6,1.4),T('mage-messager','marche_1',.3,h=.92))),
 ('marmite-magique','Garde aux runes',s(C('mage','etoiles',.62,1.05),P('mage-garde',x=.47))),
 ('gateau-chateau','Guérisseuse au bâton',s(C('mage','jour',.36,1.05),P('mage-guerisseuse'))),
 ('chef-moustachu','Chevalier des étoiles',s(D('neige-foret1',.5,.6,1.4),T('mage-chevalier','attaque_1',.4,h=.92),heure='froid')),
 ('grand-festin','Le Grand Mage',s(C('mage','etoiles',.60,1.05),P('mage-mage',h=1.0,y=1.04),braises_=0))])
V=((.20,.020,.016),(.52,.10,.06)); M_=((.030,.045,.12),(.16,.24,.46)); K=((.13,.070,.035),(.50,.31,.15)); G_=((.020,.09,.05),(.14,.36,.20))
def cour(): return planche([
 ('roi-grenouille','Couronne du roi',s(etabli(*V),O('couronne',h=.62,y=.82))),
 ('couronne-trop-grande','Épées croisées',s(etabli(*K),O('aggressive',h=.80,y=.92))),
 ('bouffon-jongleur','Écu de la garde',s(etabli(*M_),O('defensive',h=.76,y=.89))),
 ('trompette-nouee','Livre des comptes',s(etabli(*K),O('album',h=.74,y=.88))),
 ('trone-de-sable','Décret scellé',s(etabli(*G_),O('saison',h=.72,y=.86))),
 ('chat-du-trone','Sceptre au rubis',s(etabli(*V),O('sceptre',h=.84,y=.94))),
 ('reine-des-abeilles','Coffret du trésorier',s(etabli(*M_),O('coffre',h=.70,y=.88))),
 ('empereur-manchot','Lauriers du vainqueur',s(etabli(*G_),O('score',h=.72,y=.88))),
 ('portrait-officiel','Le Trésor du roi',s(etabli(*V),O('tresor',h=.86,y=.94),braises_=14))])
def citrouilles(): return planche([
 ('citrouille-casquee','Citrouille casquée',s(D('prairie-foret1',.5,.5,1.6),O('citrouille-casquee',h=.80,y=.92),heure='nuit',braises_=14)),
 ('fantome-du-villageois','Fantôme du villageois',s(D('prairie-foret2',.35,.4,1.6),T('villageois','repos_1',.4,h=.84,spectre=FANTOME,ombre=False),heure='nuit')),
 ('chauve-souris-messagere','Messagère de minuit',s(D('prairie-rive0',.55,.6,1.4),T('eclaireur','marche_1',.4,h=.88),heure='nuit')),
 ('chat-de-minuit','Chacal de minuit',s(D('desert-foret1',.6,.55,1.5),T('sol-chacal','marche_1',.4,h=.76,y=.90),heure='nuit',braises_=10)),
 ('epouvantail-lancier','Embrocheur de la nuit',s(D('toundra-foret0',.5,.55,1.6),T('orc-embrocheur','attaque_2',.4,l=.96),heure='nuit',braises_=16)),
 ('coffre-a-bonbons','Coffre maudit',s(D('prairie-foret0',.45,.6,1.6),O('coffre',h=.62,x=.42,y=.80),O('citrouille',h=.42,x=.74,y=.93),heure='nuit',braises_=18)),
 ('araignee-au-hamac','Lanternes des bois',s(D('toundra-foret2',.45,.5,1.5),O('lanternes',l=.92,y=.90),heure='nuit',braises_=20)),
 ('squelette-archer','Archer spectral',s(D('toundra-foret1',.45,.6,1.6),T('archer','attaque_1',.5,h=.86,x=.46,spectre=LUNE,ombre=False),heure='nuit')),
 ('chaudron-gourmand','Chaudron du chamane',s(D('prairie-foret1',.55,.5,1.6),T('orc-chamane','repos_1',.4,h=.74,x=.66,y=.72),O('chaudron',h=.60,x=.38,y=.95),heure='nuit',brume_=((.30,.85,.35),.35)))])
def citrouilles2(): return planche([
 ('loup-garou-frileux','Loup au clair de lune',s(D('neige-foret1',.5,.6,1.4),T('orc-chevaucheur','marche_1',.3,h=.92),heure='nuit')),
 ('sorciere-au-belier','Sorcier à cheval',s(D('prairie-foret2',.4,.5,1.4),T('mage-monte','attaque_1',.5,h=.92),heure='nuit',braises_=12)),
 ('vampire-a-la-tomate','Chamane masqué',s(C('orque','nuit',.60),P('orc-chamane',miroir=True),heure='nuit',braises_=24)),
 ('citrouille-catapultee','Citrouille catapultée',s(D('toundra-foret2',.4,.55,1.3),T('orc-lance-rocs','repos_1',.4,l=.84,x=.44,y=.97),O('citrouille',h=.30,x=.78,y=.34,ombre=False),heure='nuit',braises_=22)),
 ('hibou-veilleur','Tour de la veille',s(D('prairie-foret1',.4,.5,1.3),B('mages/tour-guet',h=.94,y=.97),heure='nuit',braises_=12)),
 ('lanterne-navet','Crâne et haches',s(etabli((.07,.02,.10),(.34,.12,.30)),O('rage',h=.80,y=.92),braises_=20)),
 ('hydre-fantome','L’Hydre fantôme',s(D('prairie-rive0',.5,.55,1.2),T('hydre','attaque_1',.4,l=.98,y=.92,spectre=FANTOME,ombre=False),heure='nuit',brume_=((.30,.75,.65),.35))),
 ('pharaon-citrouille','Le Sphinx de la nuit',s(D('desert-foret0',.5,.55,1.3),T('sol-sphinx','attaque_1',.4,l=.92,x=.48,y=.92),O('citrouille',h=.30,x=.18,y=.97),heure='nuit',braises_=20)),
 ('reine-de-la-nuit','La Reine de la Nuit',s(C('mage','nuit',.60,1.05),P('mage-guerisseuse',h=1.0,y=1.04,miroir=True),heure='nuit',braises_=26))])
def tournoi(): return planche([
 ('chevalier-en-pantoufles','Jouteur atlante',s(D('prairie-plaine2',.5,.5,1.4),T('cavalier','marche_1',.4,h=.92))),
 ('lance-en-mousse','Flèches du concours',s(etabli(*G_),O('fletching',h=.82,y=.92))),
 ('cheval-de-bois','Archer sur destrier blanc',s(D('prairie-rive2',.62,.62,1.4),T('archer-monte','attaque_1',.5,h=.92))),
 ('ecuyer-deborde','Écuyer à l’épée',s(D('prairie-or2',.55,.45,1.5),T('milicien','attaque_2',.35,h=.84))),
 ('heaume-a-plume','Heaume à plume',s(etabli(*V),O('population',h=.82,y=.94))),
 ('bouclier-troue','Écu du tournoi',s(etabli(*M_),O('ligue6',h=.82,y=.92))),
 ('jouteur-desarconne','Jouteur astréen',s(D('prairie-foret0',.5,.62,1.4),T('mage-chevalier','attaque_2',.4,l=.98,y=.93))),
 ('mouchoir-geant','Jouteur gorvak',s(D('toundra-plaine2',.5,.5,1.4),T('orc-chevaucheur','attaque_1',.5,h=.92))),
 ('heraut-essouffle','Jouteur solarien',s(D('desert-plaine0',.5,.5,1.4),T('sol-mehariste','attaque_2',.4,l=.96,y=.93)))])
def tournoi2(): return planche([
 ('cochon-de-joute','Duel à l’épée',s(D('prairie-plaine0',.5,.55,1.4),T('champion','attaque_2',.4,h=.74,x=.30,y=.88),T('orc-cogneur','attaque_2',.35,h=.74,x=.72,y=.92,miroir=True))),
 ('tribune-en-folie','Duel des lances',s(D('desert-plaine0',.5,.5,1.4),T('lancier','attaque_2',.45,l=.80,x=.40,y=.56),T('sol-lancier','attaque_2',.45,l=.80,x=.60,y=.95,miroir=True))),
 ('trophee-trop-lourd','Couronne de lauriers',s(etabli(*V),O('score',h=.76,y=.89))),
 ('arbitre-au-sablier','Sablier de l’arbitre',s(etabli(*K),O('chrono',h=.82,y=.92))),
 ('duel-de-dromadaires','Duel de dromadaires',s(D('desert-rive2',.5,.62,1.2),T('sol-mehariste','attaque_2',.4,l=.66,x=.33,y=.72),T('sol-mehariste','attaque_2',.6,l=.70,x=.66,y=.97,miroir=True))),
 ('triton-jouteur','Triton au trident',s(D('tropiques-rive2',.4,.5,1.4),T('triton','attaque_1',.4,h=.84,x=.46))),
 ('champion-masque','Le Champion masqué',s(C('atlante','jour',.62),P('champion',h=1.0,y=1.04,miroir=True))),
 ('coupe-d-orichalque','La Coupe d’Orichalque',s(etabli(*V),O('coupe',h=.84,y=.94),braises_=16)),
 ('roi-du-tournoi','Le Roi du Tournoi',s(C('mage','soir',.40,1.05),P('mage-chevalier',h=1.08,x=.58,y=1.08),heure='soir',braises_=12))])
F_=dict(heure='froid')
def froid(): return planche([
 ('bonhomme-de-garde','Garde dans la neige',s(D('neige-foret0',.62,.6,1.6),T('milicien','repos_1',.4,h=.86),neige_=70,**F_)),
 ('manchot-glisseur','Biche des neiges',s(D('neige-foret1',.42,.6,1.6),T('biche','marche_1',.4,h=.84,y=.91),neige_=70,**F_)),
 ('villageois-emmitoufle','Bûcheron d’hiver',s(D('neige-foret2',.3,.45,1.7),T('villageois','attaque_1',.35,h=.82),neige_=60,**F_)),
 ('chocolat-chaud','Archer des neiges',s(D('neige-or2',.72,.6,1.6),T('archer','attaque_2',.5,h=.84,x=.46),neige_=60,**F_)),
 ('luge-de-combat','Catapulte givrée',s(D('neige-rive0',.55,.6,1.3),T('catapulte','repos_1',.4,l=.94,y=.93),neige_=70,**F_)),
 ('moufles-geantes','Frondeuse transie',s(D('neige-plaine2',.45,.45,1.6),T('sol-frondeur','attaque_1',.4,h=.86),neige_=80,**F_)),
 ('sapin-de-caserne','Caserne sous la neige',s(D('neige-foret1',.5,.5,1.2),B('caserne',l=.96,y=.93),neige_=80,**F_)),
 ('dromadaire-frileux','Dromadaire dans la neige',s(D('neige-foret2',.35,.4,1.3),T('sol-mehariste','marche_1',.4,h=.92),neige_=80,**F_)),
 ('triton-patineur','Triton des glaces',s(D('neige-rive1',.35,.35,1.4),T('triton','attaque_2',.4,h=.80,x=.46,teinte=(.80,.95,1.10)),neige_=60,**F_))])
def froid2(): return planche([
 ('ours-calin','Troll des neiges',s(D('neige-foret0',.6,.55,1.4),T('orc-troll','repos_1',.4,h=.94,teinte=(.90,.98,1.10)),neige_=80,**F_)),
 ('sphinx-en-glacon','Sphinx givré',s(D('neige-plaine1',.5,.5,1.4),T('sol-sphinx','marche_1',.4,l=.96,y=.93,teinte=GLACE),neige_=70,**F_)),
 ('yeti-timide','Golem de glace',s(D('neige-foret1',.45,.6,1.4),T('mage-golem','repos_1',.4,h=.92,teinte=GLACE),neige_=70,**F_)),
 ('renne-eclaireur','Le Cerf blanc',s(D('neige-foret2',.3,.4,1.4),T('cerf','marche_1',.4,h=.92,teinte=(1.25,1.30,1.42)),neige_=70,**F_)),
 ('igloo-fortifie','Tour sous la neige',s(D('neige-foret0',.45,.5,1.3),B('tour-guet',h=.94,y=.97),neige_=80,**F_)),
 ('treve-du-feu','La Trêve d’hiver',s(D('neige-plaine0',.5,.5,1.4),T('champion','repos_1',.4,h=.80,x=.30,y=.90),T('orc-cogneur','repos_1',.4,h=.80,x=.70,y=.93,miroir=True),neige_=70,**F_)),
 ('hydre-enrhumee','L’Hydre des glaces',s(D('neige-rive0',.5,.55,1.2),T('hydre','attaque_1',.35,l=.98,y=.93,teinte=GLACE),neige_=70,**F_)),
 ('roi-des-neiges','Le Mage des neiges',s(C('mage','froid',.60,1.05),P('mage-mage',h=1.0,y=1.04,miroir=True,teinte=(.92,.99,1.06)),neige_=80,**F_)),
 ('grand-traineau','Le Dragon blanc',s(D('neige-foret1',.5,.5,1.2),T('mage-dragon','attaque_1',.4,l=.98,y=.88,teinte=(1.30,1.36,1.45)),neige_=70,**F_))])
PLANCHES={f.__name__:f for f in(bassecour,maree,sables,chantier,gaffes,monstres,banquet,cour,citrouilles,citrouilles2,tournoi,tournoi2,froid,froid2)}
