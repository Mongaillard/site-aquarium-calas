# engins_gestes.py : les gestes du bélier, de la catapulte et de l'hydre (images, durée, instant du coup), pour engins.py, hydre.py et planches_troupes.py
from math import tau
GESTES={'belier':{'marche':dict(n=8,duree=.9,foulee=tau*.42*.90/8),'repos':dict(n=1,duree=1),'attaque':dict(n=12,duree=1.9,lacher=1.14,boucle=False),'touche':dict(n=4,duree=.35,boucle=False),'mort':dict(n=10,duree=1.1,boucle=False)},
 'catapulte':{'marche':dict(n=8,duree=.9,foulee=tau*.45/8),'repos':dict(n=1,duree=1),'attaque':dict(n=14,duree=2.6,lacher=.33,boucle=False),'touche':dict(n=4,duree=.35,boucle=False),'mort':dict(n=10,duree=1.1,boucle=False)},
 'hydre':{'marche':dict(n=16,duree=1.3,foulee=2*.52/.62*.86),'repos':dict(n=10,duree=2.8),'attaque':dict(n=14,duree=1.5,lacher=.62,boucle=False),'touche':dict(n=4,duree=.4,boucle=False),'mort':dict(n=13,duree=1.5,boucle=False)}}
# les engins des orques et des mages (engins_peuples.py) : les gestes, les durées et l'instant du coup des engins atlantes
GESTES.update({'orc-belier':GESTES['belier'],'mage-belier':GESTES['belier'],'orc-lance-rocs':GESTES['catapulte'],'mage-canon':GESTES['catapulte'],'sol-belier':GESTES['belier'],'sol-catapulte':GESTES['catapulte'],'nor-belier':GESTES['belier'],'nor-catapulte':GESTES['catapulte'],'mor-belier':GESTES['belier'],'mor-catapulte':GESTES['catapulte'],'sam-belier':GESTES['belier'],'sam-catapulte':GESTES['catapulte']})
GESTES['mage-dragon']=GESTES['mor-dragon']={**GESTES['hydre'],'marche':dict(n=16,duree=1.55,foulee=2*.55/.62)}   # dragon.py : le Dragon des étoiles tient la place de l'Hydre, comme le dragon d'os (dragon_os.py)
GESTES['sam-dragon']={**GESTES['hydre'],'marche':dict(n=16,duree=1.45,foulee=2*.46/.62*.93)}      # samourais_dragon.py : le dragon à la perle, même place
GESTES['jun-serpent']={**GESTES['hydre'],'marche':dict(n=16,duree=1.30,foulee=2*.62/.62)}      # jungle_serpent.py : le Serpent à plumes vole ; une ondulation, un battement d'ailes par cycle
