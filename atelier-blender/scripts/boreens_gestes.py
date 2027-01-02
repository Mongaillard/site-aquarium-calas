# boreens_gestes.py : les gestes propres aux Nordiques : la hache qu'on lance, le javelot qu'on jette par-dessus l'épaule.
from mouvements5 import *; from mouvements import *; from mouvements import _cles; from gestes import manche as _manche
_G0=dict(regard=(5,0,4),pied_l=(.03,-.13,0,8,0),pied_r=(-.05,.13,0,-34,0),epaule=.15)
# ---- la hache de jet : le bras gauche vise, le droit passe derrière la tête et claque ; la main vide va prendre une autre hache dans le dos
def _h(C,p,vu=True):
    p=_manche(p); p.setdefault('prise_r',0.); p.setdefault('tranchant',(0,-1,-.4)); p['montre']=('epee',) if vu else (); g=p.pop('mg',(.22,-.30,1.08)); p['main_l']=va(tuple(g),(-.35,-.75,.55),(-.5,.3,-.4),(40,52,34)); return (p,*C.pose(p))
def garde_hache(C,t):
    s=sin(2*pi*t); c=cos(2*pi*t); return _h(C,dict(_G0,bassin=(.010*sin(2*pi*t+.6),.01,-.045-.006*s),bassin_r=(3,.6*s,-14),dos=(6+1.8*s,0,-4),regard=(5+c,0,4+4*sin(2*pi*t+1)),outil_p=(-.33,-.27,1.02+.010*s),outil_a=(66+2*c,-16),mg=(.235,-.300,1.02+.010*s)))
def marche_hache(C,t):
    p=marche(C,t,1.28,.75); c=cos(2*pi*t); s2=sin(4*pi*t); z=p['bassin'][2]; g=p.get('main_l'); p.update(outil_p=(-.29,-.20+.085*c,.95+z+.008*s2),outil_a=(42-8*c,6),epaule=.12); p=_manche(p); p.setdefault('prise_r',0.); p.setdefault('tranchant',(0,-1,-.4)); p['montre']=('epee',); p['main_l']=g; return (p,*C.pose(p))
_J=dict(regard=(6,0,0),pied_l=(.04,-.24,0,8,0),pied_r=(-.06,.20,0,-32,10))
JET=[(0,dict(bassin=(0,.01,-.05),bassin_r=(3,0,-14),dos=(6,0,-4),outil_p=(-.33,-.27,1.02),outil_a=(66,-14),mg=(.235,-.300,1.02))),
 (.24,dict(bassin=(-.03,.09,-.07),bassin_r=(-5,0,-32),dos=(-10,0,-30),outil_p=(-.33,.12,1.62),outil_a=(132,-8),mg=(.10,-.56,1.40))),
 (.36,dict(bassin=(.0,-.04,-.09),bassin_r=(6,0,-6),dos=(6,0,-2),outil_p=(-.27,-.30,1.74),outil_a=(104,-6),mg=(.24,-.40,1.20))),
 (.43,dict(bassin=(.02,-.10,-.11),bassin_r=(11,0,10),dos=(18,0,16),outil_p=(-.13,-.60,1.44),outil_a=(42,-2),mg=(.32,-.16,1.02))),
 (.55,dict(bassin=(.03,-.13,-.13),bassin_r=(14,0,16),dos=(27,0,26),outil_p=(.06,-.54,.90),outil_a=(-20,16),mg=(.34,.02,.96))),
 (.76,dict(bassin=(.01,-.03,-.09),bassin_r=(6,0,-4),dos=(8,0,-10),outil_p=(-.29,.10,1.06),outil_a=(98,-20),mg=(.27,-.22,1.02))),
 (.86,dict(bassin=(0,.0,-.07),bassin_r=(4,0,-12),dos=(5,0,-10),outil_p=(-.36,-.06,1.10),outil_a=(82,-20),mg=(.24,-.28,1.02)))]
def jeter_hache(C,t,f=courbe([(a,{**_J,**p}) for a,p in JET])): return _h(C,f(t),t<.43 or t>.76)
_T=[(0,{**_G0,**JET[0][1]}),(.28,dict(bassin=(.02,.10,-.10),bassin_r=(-9,3,-6),dos=(-16,5,-2),regard=(-10,6,18),outil_p=(-.40,-.06,1.02),outil_a=(50,-40),mg=(.30,-.10,1.12))),(.6,dict(bassin=(.01,.06,-.09),bassin_r=(5,1,-12),dos=(12,2,-4),regard=(14,2,8),outil_p=(-.32,-.22,.98),outil_a=(52,-10),mg=(.24,-.26,1.00))),(1,{**_G0,**JET[0][1]})]
def touche_hache(C,t,f=courbe(_T,False)): return _h(C,f(t))
GESTES_HACHE={'marche':dict(n=16,duree=1.0,f=marche_hache,foulee=1.28),'repos':dict(n=12,duree=2.4,f=garde_hache),'attaque':dict(n=16,duree=1.25,f=jeter_hache,lacher=.54),'touche':dict(n=5,duree=.4,f=touche_hache,boucle=False),'mort':dict(n=13,duree=1.2,f=mourir(('epee',)),boucle=False)}
# ---- le javelot : le petit bouclier devant, la hampe à l'horizontale au-dessus de l'épaule
def _j(C,p,vu=True):
    p=_manche(p); p.setdefault('prise_r',0.); p.setdefault('tranchant',(-.4,-.3,.9)); p['montre']=('epee','bouclier') if vu else ('bouclier',); return (p,*C.pose(p))
def garde_jav(C,t):
    s=sin(2*pi*t); c=cos(2*pi*t); return _j(C,dict(_G0,bassin=(.010*sin(2*pi*t+.6),.01,-.04-.006*s),bassin_r=(3,.6*s,-14),dos=(5+1.8*s,0,-4),regard=(5+c,0,4+6*sin(2*pi*t+1)),outil_p=(-.34,-.27,1.10+.010*s),outil_a=(83+1.2*c,-20),tranchant=(0,-1,.0),ecu=((.22,-.34,1.10+.010*s),(.30,-1,.10),(0,.12,1))))
def marche_jav(C,t):
    p=marche(C,t,1.28,.55); c=cos(2*pi*t); s2=sin(4*pi*t); z=p['bassin'][2]; p.update(outil_p=(-.30,-.18+.070*c,1.02+z+.008*s2),outil_a=(62-6*c,4),tranchant=(0,-1,.0),ecu=((.24,-.32-.030*c,1.10+z+.008*s2),(.45,-1,.08),(0,.10,1)),epaule=.12); return _j(C,p)
JAV=[(0,dict(bassin=(0,.01,-.05),bassin_r=(3,0,-14),dos=(5,0,-4),outil_p=(-.34,-.27,1.10),outil_a=(83,-14),tranchant=(0,-1,.0),ecu=((.22,-.34,1.10),(.30,-1,.10),(0,.12,1)))),
 (.14,dict(outil_p=(-.38,-.12,1.42),outil_a=(50,-6),tranchant=(0,-.4,-1))),
 (.28,dict(bassin=(-.03,.10,-.07),bassin_r=(-6,0,-34),dos=(-11,0,-30),outil_p=(-.37,.24,1.60),outil_a=(14,0),tranchant=(0,0,-1),ecu=((.12,-.48,1.24),(.05,-1,.18),(0,.12,1)))),
 (.38,dict(bassin=(.0,-.04,-.09),bassin_r=(6,0,-6),dos=(5,0,-2),outil_p=(-.27,-.24,1.70),outil_a=(9,0),tranchant=(0,0,-1),ecu=((.24,-.32,1.12),(.40,-1,.12),(0,.12,1)))),
 (.45,dict(bassin=(.02,-.10,-.11),bassin_r=(11,0,12),dos=(18,0,16),outil_p=(-.13,-.60,1.54),outil_a=(2,0),tranchant=(0,0,-1),ecu=((.30,-.16,1.06),(.75,-1,.1),(0,.12,1)))),
 (.57,dict(bassin=(.03,-.13,-.13),bassin_r=(14,0,16),dos=(26,0,24),outil_p=(.04,-.56,.98),outil_a=(-22,12),tranchant=(0,-.3,-1),ecu=((.33,-.10,1.02),(.8,-1,.1),(0,.12,1)))),
 (.76,dict(bassin=(.01,-.02,-.08),bassin_r=(4,0,-10),dos=(5,0,-12),outil_p=(-.31,.02,1.44),outil_a=(82,-10),tranchant=(0,-1,.0),ecu=((.26,-.28,1.07),(.4,-1,.1),(0,.12,1))))]
def _plein(L_):   # une clé peut ne dire que ce qui change : le reste est pris entre ses voisines
    D=dict(L_[0][1]); R=[]
    for i,(t,p) in enumerate(L_):
        q=dict(p)
        for k in D:
            if k in q: continue
            a=max((j for j in range(i) if k in L_[j][1])); b=min((j for j in range(i,len(L_)) if k in L_[j][1])); u=(t-L_[a][0])/(L_[b][0]-L_[a][0]); m=lambda x,y:tuple(m(c,d) for c,d in zip(x,y)) if isinstance(x,tuple) else x+(y-x)*u; q[k]=m(L_[a][1][k],L_[b][1][k])
        R.append((t,q))
    return R
def jeter_jav(C,t,f=courbe(_cles([(a,{**_J,**p}) for a,p in _plein(JAV)]))): return _j(C,deplie(f(t)),t<.45 or t>.76)
_V=[(0,{**_G0,**JAV[0][1]}),(.28,dict(bassin=(.02,.10,-.10),bassin_r=(-9,3,-6),dos=(-16,5,-2),regard=(-10,6,18),outil_p=(-.41,-.08,1.06),outil_a=(76,-60),tranchant=(0,-1,.0),ecu=((.25,-.20,1.24),(.25,-1,.35),(0,.3,1)))),(.6,dict(bassin=(.01,.06,-.09),bassin_r=(5,1,-12),dos=(12,2,-4),regard=(14,2,8),outil_p=(-.33,-.22,1.02),outil_a=(74,-10),tranchant=(0,-1,.0),ecu=((.20,-.33,1.08),(.15,-1,.05),(0,.12,1)))),(1,{**_G0,**JAV[0][1]})]
def touche_jav(C,t,f=courbe(_cles(_V),False)): return _j(C,deplie(f(t)))
GESTES_JAV={'marche':dict(n=16,duree=1.0,f=marche_jav,foulee=1.28),'repos':dict(n=12,duree=2.4,f=garde_jav),'attaque':dict(n=16,duree=1.30,f=jeter_jav,lacher=.58),'touche':dict(n=5,duree=.4,f=touche_jav,boucle=False),'mort':dict(n=13,duree=1.2,f=mourir(('epee','bouclier')),boucle=False)}
