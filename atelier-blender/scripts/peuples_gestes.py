# peuples_gestes.py : les gestes des orques et des mages. Une troupe reprend les gestes de l'Atlante du même rôle, avec son corps, sa taille et son allure.
import mouvements5 as MV
from mouvements5 import *; from mouvements import *; from gestes import manche as _manche
T_=MV.TROUPES
# ---- le troll : lourd, voûté, la massue tenue d'une main, loin du corps ; il l'abat par-dessus la tête
def _tr(C,p): p=_manche(p); p.setdefault('prise_r',0.); p.setdefault('tranchant',(0,-1,-.4)); p.setdefault('rayon',.026); p['montre']=('epee',); return (p,*C.pose(p))
def garde_troll(C,t):
    s=sin(2*pi*t); c=cos(2*pi*t); return _tr(C,dict(bassin=(.016*sin(2*pi*t+.6),.02,-.085-.010*s),bassin_r=(8,.9*s,-6),dos=(16+3*s,-.8*s,-4),regard=(-4+1.5*c,0,8*sin(2*pi*t+1)),pied_l=(.09,-.13,0,16,0),pied_r=(-.10,.12,0,-26,0),outil_p=(-.44,-.32,1.04+.014*s),outil_a=(50+2*c,170),main_l=('pend',16+2*s,16,30+3*s),epaule=.16))
def marche_troll(C,t):
    p=marche(C,t,1.16,.75); c=cos(2*pi*t); s=sin(2*pi*t); s2=sin(4*pi*t); z=p['bassin'][2]-.045; p['bassin']=(p['bassin'][0]*1.5,0,z); p['bassin_r']=(7,p['bassin_r'][1]*1.6,p['bassin_r'][2]); p['dos']=(17+1.5*s2,p['dos'][1]+3.5*s,p['dos'][2]*1.2); p['regard']=(-6,0,p['regard'][2]); p.update(outil_p=(-.44,-.30-.035*c,1.08+z+.012*s2),outil_a=(48-4*c,170),epaule=.16); p.pop('main_r',None); return _tr(C,p)
_TB=dict(regard=(0,0,0),pied_l=(.08,-.26,0,10,0),pied_r=(-.10,.20,0,-32,8),main_l_a=16.)
ABAT=[(0,dict(bassin=(0,.02,-.09),bassin_r=(8,0,-8),dos=(16,0,-6),outil_p=(-.44,-.32,1.04),outil_a=(50,170))),
 (.30,dict(bassin=(-.03,.09,-.06),bassin_r=(-6,0,-22),dos=(-12,-4,-20),outil_p=(-.42,-.02,1.76),outil_a=(40,176),regard=(8,0,8))),
 (.40,dict(bassin=(0,-.02,-.07),bassin_r=(2,0,-8),dos=(4,-2,-4),outil_p=(-.38,-.36,1.84),outil_a=(96,176),regard=(8,0,4))),
 (.50,dict(bassin=(.02,-.13,-.17),bassin_r=(18,0,8),dos=(34,0,12),outil_p=(-.22,-.68,.98),outil_a=(194,176),regard=(-6,0,0))),
 (.62,dict(bassin=(.02,-.14,-.18),bassin_r=(19,0,9),dos=(36,0,13),outil_p=(-.22,-.68,.93),outil_a=(198,176),regard=(-6,0,0))),
 (.82,dict(bassin=(.01,-.04,-.13),bassin_r=(12,0,-2),dos=(22,0,0),outil_p=(-.40,-.52,1.02),outil_a=(118,174)))]
def abattre(C,t,f=courbe([(a,{**_TB,**p}) for a,p in ABAT])): p=f(t); k=p.pop('main_l_a'); w=float(np.exp(-((t-.36)/.16)**2)); p['main_l']=('pend',k+26*w,16+34*w,30+30*w); return _tr(C,p)
def touche_troll(C,t,f=courbe([(0,{**_TB,**ABAT[0][1]}),(.28,dict(bassin=(.02,.10,-.10),bassin_r=(-6,3,-4),dos=(-6,5,-2),regard=(-10,6,16),outil_p=(-.50,-.16,1.10),outil_a=(40,160))),(.6,dict(bassin=(.01,.06,-.11),bassin_r=(10,1,-10),dos=(22,2,-4),regard=(4,2,6),outil_p=(-.46,-.28,1.02),outil_a=(48,168))),(1,{**_TB,**ABAT[0][1]})],False)):
    p=f(t); p.pop('main_l_a'); w=float(np.exp(-((t-.32)/.2)**2)); p['main_l']=('pend',16+16*w,16+20*w,30+34*w); return _tr(C,p)
GESTES_TROLL={'marche':dict(n=16,duree=1.25,f=marche_troll,foulee=1.16),'repos':dict(n=12,duree=3.0,f=garde_troll),'attaque':dict(n=16,duree=1.35,f=abattre,lacher=.66),'touche':dict(n=5,duree=.4,f=touche_troll,boucle=False)}
def comme(base,corps,**k): return {**T_[base],'corps':corps,'base':T_[base].get('base',base),**k}
T_.update({'orc-pisteur':comme('eclaireur','pisteur'),'orc-chevaucheur':comme('archer-monte','chevaucheur'),'orc-sanglier':comme('cavalier','cavalier_sanglier'),
 'mage-messager':comme('eclaireur','messager'),'mage-monte':comme('archer-monte','mage_monte'),'mage-chevalier':comme('cavalier','chevalier_etoiles')})
T_.update({'orc-cogneur':comme('milicien','cogneur',echelle=1.10),
 'orc-gobelin':comme('villageois','gobelin',echelle=.88),'orc-embrocheur':comme('lancier','embrocheur',echelle=1.06),'orc-chasseur':comme('archer','chasseur',echelle=1.04),'orc-perforeur':comme('arbaletrier','perforeur',echelle=1.05),
 'orc-gros-bouclier':comme('pavoisier','grosbouclier',echelle=1.12),'orc-caillasseur':comme('frondeur','caillasseur',echelle=.88),'orc-artificier':comme('sapeur','artificier',echelle=.92),'orc-briseur':comme('sapeur','briseur',echelle=1.20,cadre=(520,580,250,370)),
 'orc-chamane':comme('pretresse','chamane',echelle=1.02),'orc-troll':comme('milicien','troll',echelle=1.95,gestes={**T_['milicien']['gestes'],**GESTES_TROLL},cadre=(780,860,390,580)),
 'mage-novice':comme('villageois','novice'),'mage-garde':comme('milicien','garde_runique',echelle=1.02),'mage-hallebardier':comme('lancier','hallebardier',echelle=1.02),'mage-arcaniste':comme('arbaletrier','arcaniste'),
 'mage-guerisseuse':comme('pretresse','guerisseuse',portrait=(dict(MV._R0,dos=(-1,0,-2),regard=(-4,2,-8),main=(-.455,-.270,1.105),prise_r=1.105,coude_r=(-.60,.45,-.70),main_l=('pend',14,4,16)),(1.42,.66,16,8))),'mage-egide':comme('pavoisier','porte_egide',echelle=1.05),'mage-apprenti':comme('frondeur','apprenti',echelle=.92),'mage-alchimiste':comme('sapeur','alchimiste',cadre=(400,440,200,290)),
 'mage-golem':comme('milicien','golem',echelle=1.30,gestes={**T_['milicien']['gestes'],**GESTES_TROLL},cadre=(520,580,250,370)),
 'mage-mage':comme('pretresse','mage',portrait=(MV._R0,(1.50,.80,16,6)))})
# ---- les Solariens (soleil.py)
T_.update({'sol-garde':comme('milicien','garde_soleil'),'sol-lancier':comme('lancier','lancier_soleil'),'sol-archer':comme('archer','archere_soleil'),'sol-elite':comme('milicien','elite_soleil',echelle=1.08),'sol-pretre':comme('pretresse','pretre_soleil'),
 'sol-fellah':comme('villageois','fellah'),'sol-pavoisier':comme('pavoisier','porte_pavois',echelle=1.03),'sol-frondeur':comme('frondeur','frondeuse',echelle=.95),'sol-sapeur':comme('sapeur','sapeur_soleil',cadre=(400,440,200,290)),'sol-arbaletrier':comme('arbaletrier','arbaletrier_soleil'),
 'sol-mehariste':comme('cavalier','mehariste'),'sol-archer-monte':comme('archer-monte','archer_blanc')})
# ---- les Nordiques (boreens.py)
T_.update({'nor-guerrier':comme('milicien','guerrier_nor',echelle=1.03,portrait=(dict(bassin_r=(0,0,-10),dos=(2,0,0),regard=(-2,0,-8),outil_p=(-.37,-.27,1.10),outil_a=(76,-70),prise_r=0.,tranchant=(-1,-.42,0),ecu=((.33,-.24,1.00),(.55,-1,.05),(0,.05,1)),montre=('epee','bouclier')),(1.47,.92,14,7)))})
T_.update({'nor-lancier':comme('lancier','lancier_nor',echelle=1.02),'nor-archere':comme('archer','archere_nor'),'nor-voyante':comme('pretresse','voyante_nor')})
T_.update({'nor-ours':comme('cavalier','cavalier_ours',echelle=1.0)})
T_.update({'nor-geant':comme('milicien','geant_givre',echelle=1.95,gestes={**T_['milicien']['gestes'],**GESTES_TROLL},cadre=(780,860,390,580))})
T_.update({'nor-elan':comme('archer-monte','archer_elan',echelle=1.0,cadre=(720,640,360,430)),'nor-renne':comme('eclaireur','eclaireuse_renne',echelle=.93,cadre=(800,640,400,430))})
T_.update({'nor-berserker':comme('sapeur','berserker_nor',echelle=1.08,cadre=(520,580,250,370))})
from boreens_gestes import GESTES_HACHE,GESTES_JAV
_RH=(dict(bassin_r=(0,0,-12),dos=(2,0,2),regard=(-2,0,-6),outil_p=(-.36,-.29,1.20),outil_a=(74,-60),prise_r=0.,tranchant=(-1,-.42,0),montre=('epee',)),(1.45,.90,16,7))
T_.update({'nor-colon':comme('villageois','colon_nor'),'nor-haches':comme('milicien','lance_haches',echelle=1.02,gestes=GESTES_HACHE),'nor-javelots':comme('milicien','javelinier',echelle=.98,gestes=GESTES_JAV),'nor-mur':comme('pavoisier','mur_de_bois',echelle=1.06),'nor-masse':comme('sapeur','brise_murs',echelle=1.05,cadre=(520,580,250,370))})
# ---- les Morts-vivants (morts.py)
# le spectre ne marche pas : il plane, penché en avant, la faux droite, une main tendue ; il frappe à deux mains comme un faucheur
def _plane(C,t,av,lib): s=MV.sin(2*MV.pi*t); c=MV.cos(2*MV.pi*t); return MV.baton(C,{**MV._R0,'bassin':(.018*MV.sin(2*MV.pi*t+.6),-.02*av,.045+.026*s),'bassin_r':(2+7*av,1.5*s,-8),'dos':(3+7*av+1.6*s,-1.2*s,-3),'regard':(6-7*av+1.4*c,2*s,5+4*MV.sin(2*MV.pi*t+1)),'pied_l':(.03,-.02,0,30,0),'pied_r':(-.03,.05,0,34,0),'main':(-.335,-.245-.05*av,1.150+.020*s),'hampe':(84-7*av,14),'prise_r':1.14,'main_l':('va',MV.Vv(.300+.03*lib,-.260-.10*lib+.012*c,1.060+.05*lib+.020*s),(.10,-.92,.10),(-.20,.05,.95),(26,30,34)),'coude_l':(.9,.35,-.4)})
GESTES_SPECTRE={**T_['sapeur']['gestes'],'marche':dict(n=16,duree=1.6,foulee=1.30,f=lambda C,t:_plane(C,t,1.,1.)),'repos':dict(n=12,duree=2.6,f=lambda C,t:_plane(C,t,0.,.3))}
T_.update({'mor-nu':comme('milicien','squelette_nu'),'mor-soldat':comme('milicien','soldat_mort'),'mor-lancier':comme('lancier','lancier_mort'),'mor-archer':comme('archer','archer_mort'),'mor-fossoyeur':comme('villageois','fossoyeur'),'mor-arbaletrier':comme('arbaletrier','arbaletrier_mort'),'mor-revenant':comme('sapeur','revenant',echelle=1.12,cadre=(520,580,250,370)),'mor-cavalier':comme('cavalier','cavalier_mort',echelle=1.0),'mor-archer-monte':comme('archer-monte','archer_mort_monte',echelle=1.0),'mor-eclaireur':comme('eclaireur','eclaireur_mort',echelle=1.0),'mor-spectre':comme('sapeur','spectre',echelle=1.06,gestes=GESTES_SPECTRE,cadre=(640,600,320,380)),'mor-necromancien':comme('pretresse','necromancien',echelle=1.02),'mor-sorciere':comme('pretresse','sorciere',echelle=.97),'mor-cercueil':comme('pavoisier','porte_cercueil',echelle=1.04,cadre=(560,540,280,340))})
# ---- les Samouraïs (samourais.py)
from samourais_gestes import GESTES_SABRE,GESTES_ARQ
T_.update({'sam-general':comme('sapeur','general',echelle=1.06,cadre=(560,600,280,380)),'sam-samourai':comme('milicien','samourai',echelle=1.02,gestes=GESTES_SABRE),'sam-lancier':comme('lancier','lancier_sam'),'sam-archere':comme('archer','archere_sam'),'sam-paysanne':comme('villageois','paysanne'),'sam-arquebusier':comme('arbaletrier','arquebusier',gestes=GESTES_ARQ),'sam-pavois':comme('pavoisier','pavesier',echelle=1.05),'sam-pretresse':comme('pretresse','pretresse_s'),'sam-colosse':comme('sapeur','colosse',echelle=1.22,cadre=(620,680,310,470)),'sam-ninja':comme('milicien','ninja',gestes=GESTES_HACHE),'sam-cavalier':comme('cavalier','cavalier_s'),'sam-archere-montee':comme('archer-monte','archere_montee')})
# ---- les Océlans (jungle.py)
from jungle_gestes import GESTES_SARB,GESTES_SARB_C,GESTES_LAN,GESTES_PVJ
T_.update({'jun-jaguar':comme('milicien','guerrier_j',gestes=GESTES_SABRE,portrait=(dict(bassin_r=(0,0,-4),dos=(-1,0,0),regard=(-9,0,-2),pied_l=(.045,-.03,0,12,0),pied_r=(-.045,.03,0,-22,0),outil_p=(-.390,-.055,.800),outil_a=(-72,-8),prise_r=0.,tranchant=(-1,.1,0),main_l=('pend',17,-3,16),doigts_l=(58,72,48),montre=('epee',)),(1.50,.92,10,3))),'jun-lancier':comme('lancier','lancier_j'),'jun-chasseresse':comme('archer','chasseresse_j',gestes=GESTES_SARB,portrait=(('repos',0.),(1.58,.62,-18,4))),'jun-javelots':comme('milicien','javelots_j',gestes=GESTES_LAN,portrait=(dict(bassin_r=(0,0,-4),dos=(-1,0,0),regard=(-8,0,-2),pied_l=(.045,-.03,0,12,0),pied_r=(-.045,.03,0,-20,0),outil_p=(-.372,-.255,1.085),outil_a=(88,-90),prise_r=0.,coude_r=(-.42,.62,-.70),coude_l=(.42,.62,-.70),tranchant=(1,0,0),rayon=.0185,ecu=((.262,-.300,1.115),(0,-1,0),(.040,0,1)),montre=('epee','bouclier')),(1.50,.92,14,3))),'jun-cavalier':comme('cavalier','cavalier_j'),'jun-tireuse':comme('archer-monte','tireuse_j',gestes=GESTES_SARB_C),'jun-chaman':comme('frondeur','chaman_j',portrait=(dict(bassin_r=(0,0,-6),dos=(0,0,0),regard=(-2,0,-4),s=(0,0,-1)),(1.42,.86,14,4))),
 'jun-pavois':comme('pavoisier','pavois_j',gestes=GESTES_PVJ,portrait=(dict(bassin_r=(0,0,-4),dos=(-1,0,0),regard=(-8,0,-2),pied_l=(.075,-.03,0,12,0),pied_r=(-.075,.03,0,-14,0),main_r=('pend',15,3,16),doigts_r=(14,20,16),ecu=((.092,-.395,1.070),(.02,-1,.02),(0,.02,1)),epaule=.10,coude_l=(.75,.35,-.55),montre=('pavois',)),(1.50,.92,10,3))),'jun-cueilleuse':comme('villageois','cueilleuse_j',portrait=(dict(bassin_r=(0,0,-4),dos=(0,0,0),regard=(-3,0,-6),pied_l=(.045,-.03,0,12,0),pied_r=(-.045,.03,0,-20,0),outil_p=(-.350,-.070,.815),outil_a=(-86,-90),prise_r=.02,tranchant=(1,0,0),main_l=('pend',15,0,14),doigts_l=(14,18,14),montre=('hache',)),(1.46,.80,16,6))),'jun-pretresse':comme('pretresse','pretresse_j',portrait=(dict(MV._R0,dos=(-1,0,-2),regard=(-2,0,-4),main_l=('pend',35,12,44),doigts_l=(12,16,12)),(1.42,.66,16,8))),'jun-colosse':comme('sapeur','colosse_j',echelle=1.24,cadre=(620,680,310,470))})
from fauves_gestes import FAUVES
T_.update(FAUVES)
T_['jun-eclaireur']=dict(fauve='jaguar',echelle=.66,cadre=(520,500,260,350),gestes=dict(FAUVES['sol-chacal']['gestes']))
# le renard à neuf queues : les gestes du chacal, l'éventail en plus (repli, montée, ampleur, phase : samourais_renard.py)
import fauves_gestes as FG_; from math import sin as _s,pi as _pi
def _ev(f,e): return lambda C,t:({},*C.pose({**f(C,t),'eventail':e(t)}))
_b=lambda t,a,b:min(1.,max(0.,(t-a)/(b-a)))**2*(3-2*min(1.,max(0.,(t-a)/(b-a))))
T_['sam-renard']=dict(fauve='renard',echelle=.60,cadre=(640,560,320,400),grande=False,gestes={'marche':dict(n=16,duree=.62,f=_ev(FG_.court,lambda t:(.60,.42,1.2,2*_pi*t)),foulee=FG_.AL.ALLURES['galop']['foulee']),'repos':dict(n=12,duree=2.6,f=_ev(FG_.guette,lambda t:(.03+.03*_s(2*_pi*t),0.,1.,2*_pi*t))),'attaque':dict(n=12,duree=.95,f=_ev(FG_.mord,lambda t:(.42*_b(t,.26,.44)*(1-_b(t,.60,.92)),.55,1.,2*_pi*t)),lacher=.46),'touche':dict(n=5,duree=.4,f=_ev(FG_.touche_f,lambda t:(.22*_s(_pi*t),.3,1.,_pi*t)),boucle=False),'mort':dict(n=13,duree=1.2,f=_ev(FG_.tombe_f,lambda t:(.80*_b(t,.10,.80),.05,1.-_b(t,.3,1.),2*_pi*t)),boucle=False)})
T_['champion']=comme('sapeur','champion_a',echelle=1.08,cadre=(520,580,250,370))      # la grande épée des Atlantes, sur l'épaule puis à deux mains
