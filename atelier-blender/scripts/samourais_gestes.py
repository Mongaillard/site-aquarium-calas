# samourais_gestes.py : les gestes propres aux Samouraïs : le sabre à deux mains, tenu droit devant soi, armé au-dessus de la tête puis abattu en biais.
from mouvements5 import *; from mouvements import *; from gestes import manche as _manche
_G0=dict(regard=(4,0,2),pied_l=(.05,-.17,0,10,0),pied_r=(-.06,.15,0,-34,0),epaule=.12)
def _s(C,p):
    p=_manche(p); p.setdefault('prise_r',-.012); p.setdefault('prise_l',-.132); p.setdefault('tranchant',(0,-.8,-.7)); p['montre']=('epee',); return (p,*C.pose(p))
_G=dict(outil_p=(-.035,-.395,1.020),outil_a=(46,6))
def garde_sabre(C,t):
    s=sin(2*pi*t); c=cos(2*pi*t); return _s(C,dict(_G0,bassin=(.010*sin(2*pi*t+.6),.01,-.055-.006*s),bassin_r=(4,.5*s,-10),dos=(5+1.6*s,0,-3),regard=(4+c,0,3+4*sin(2*pi*t+1)),outil_p=(-.035,-.395,1.020+.009*s),outil_a=(46+1.6*c,6+1.5*s)))
def marche_sabre(C,t):
    """il court le sabre dressé contre l'épaule droite, les deux mains à hauteur de poitrine"""
    p=marche(C,t,1.32,.70); c=cos(2*pi*t); s2=sin(4*pi*t); z=p['bassin'][2]; [p.pop(k,None) for k in('main_l','main_r')]; p.update(outil_p=(-.190,-.285+.016*c,1.185+z+.008*s2),outil_a=(68+1.5*s2,196-3*c),tranchant=(0,-1,.3),epaule=.12); return _s(C,p)
_J=dict(regard=(7,0,0),pied_l=(.05,-.27,0,10,0),pied_r=(-.07,.22,0,-34,8))
COUPE=[(0,dict(bassin=(0,.01,-.055),bassin_r=(4,0,-10),dos=(5,0,-3),tranchant=(0,-.8,-.7),**_G)),
 (.20,dict(bassin=(-.02,.06,-.05),bassin_r=(-3,0,-18),dos=(-9,0,-14),outil_p=(-.085,-.225,1.640),outil_a=(58,176),tranchant=(0,-.85,.5))),
 (.31,dict(bassin=(0,-.02,-.08),bassin_r=(4,0,-6),dos=(4,0,-4),outil_p=(-.055,-.400,1.600),outil_a=(74,-20),tranchant=(.1,-1,-.3))),
 (.39,dict(bassin=(.02,-.10,-.13),bassin_r=(12,0,8),dos=(21,0,9),outil_p=(.015,-.560,1.140),outil_a=(8,6),tranchant=(.15,-.3,-1))),
 (.48,dict(bassin=(.03,-.12,-.15),bassin_r=(14,0,14),dos=(27,0,18),outil_p=(.110,-.470,.900),outil_a=(-26,34),tranchant=(.4,-.3,-1))),
 (.62,dict(bassin=(.03,-.11,-.15),bassin_r=(13,0,14),dos=(25,0,17),outil_p=(.115,-.460,.905),outil_a=(-24,36),tranchant=(.4,-.3,-1))),
 (.84,dict(bassin=(.01,-.02,-.08),bassin_r=(6,0,-4),dos=(9,0,2),outil_p=(.000,-.420,1.000),outil_a=(34,12),tranchant=(.1,-.7,-.8)))]
def couper(C,t,f=courbe([(a,{**_J,**p}) for a,p in COUPE])): return _s(C,f(t))
_T=[(0,{**_G0,**COUPE[0][1]}),(.28,dict(bassin=(.02,.10,-.10),bassin_r=(-9,3,-4),dos=(-15,5,0),regard=(-10,6,16),outil_p=(-.10,-.30,1.10),outil_a=(66,20))),(.6,dict(bassin=(.01,.06,-.09),bassin_r=(5,1,-10),dos=(12,2,-3),regard=(14,2,8),outil_p=(-.04,-.36,.97),outil_a=(40,4))),(1,{**_G0,**COUPE[0][1]})]
def touche_sabre(C,t,f=courbe(_T,False)): return _s(C,f(t))
GESTES_SABRE={'marche':dict(n=16,duree=1.0,f=marche_sabre,foulee=1.32),'repos':dict(n=12,duree=2.4,f=garde_sabre),'attaque':dict(n=14,duree=1.0,f=couper),'touche':dict(n=5,duree=.4,f=touche_sabre,boucle=False),'mort':dict(n=13,duree=1.2,f=mourir(('epee',)),boucle=False)}
# ---- l'arquebuse : il épaule, tire, encaisse ; la crosse au sol, il verse la charge et la bourre à la baguette
import mouvements4 as M4
_ARB=M4.arbalete
BOUCHE=.800
def arquebuse(C,p,bag=0):
    """comme l'arbalète (M4.arbalete), la main droite peut glisser le long du canon : recul_r, sa place ; bag 0 : la baguette sous le canon, 1 : dans la main droite, bourre = ce qui en est entré"""
    p=dict(p); rr=p.pop('recul_r',0.); bo=p.pop('bourre',0.); av=p['avance']; G=np.array(p['G'],float); r=_ARB(C,p,1); q=r[0]
    if rr>0:
        p2=dict(p); k=p2.pop('tient_r'); w,f,n=(np.array(p2.pop(x),float) for x in('wr','fr','nr')); fer=p2.pop('ferme_r')
        kg=min(1.,rr/.15); n1,kp=q['paume_r']; bi=12*kg+q['biais_r']*(1-kg); pa=(n1,kp*(1-kg)); q['biais_r'],q['paume_r']=bi,pa      # loin de la crosse, la main tient le canon ou la baguette, plus la poignée
        if k>.999: q['prise_r']=rr; q.pop('main_r',None)
        else:
            o,h,y,d=(np.array(v,float) for v in q['pose_outils']['arbalete']); g=o+d*rr; R,w1=C.saisie('r',g,d,nz(g-w+Vv(0,-.05,0)),.024,bi,pa); m=C.main['r']; w=w*(1-k)+w1*k; f=nz(nz(f)*(1-k)+R@m['f']*k); n=nz(nz(n)*(1-k)+R@m['n']*k); fer=fer*(1-k)+56*k; q['main_r']=('va',w,f,n,(fer,fer*1.2,fer*.8))
        X_={a:q.pop(a) for a in('pose_outils','montre','bande')}; r=(q,*C.pose(q)); q.update(X_)
    o,h,y,d=(np.array(v,float) for v in q['pose_outils']['arbalete']); q['pose_outils']['carreau']=(o+d*(.150 if not bag else BOUCHE-bo)-h*(.0215 if not bag else -.0265),h,y,d); q['montre']=tuple(q['pose_outils']); return (q,*r[1:])
_A0={**{k:v for k,v in M4._B0.items()},'avance':.270,'long_crosse':.262,'chute':.061,'recul_r':0.,'bourre':0.}
_DEB=dict(crosse=0.,haut_crosse=0.,joue=0.,hausse_r=(0.,0.),bassin=(.01,.02,-.03),bassin_r=(3,0,-16),dos=(6,0,-2),regard=(14,-2,-2),pied_l=(.03,-.13,0,6,0),pied_r=(-.03,.13,0,-36,0),haut=(0,.3,1),G=(-.030,-.330,.300),vise=(86,20),avance=.540,coude_r=(-.85,.25,-.35),coude_l=(.80,.20,-.60))
TIR_Q=[(0,{}),(.06,dict(bassin=(0,.0,-.04),bassin_r=(1,0,-32),dos=(5,0,-10),vise=(-14,7),regard=(6,-5,2),joue=.35,hausse_r=(8.,3.),coude_r=(-.62,-.45,-.62),coude_l=(.20,.0,-1.))),
 (.12,dict(bassin=(0,-.012,-.055),bassin_r=(3,0,-40),dos=(9,0,-12),regard=(9,-17,-2),vise=(1.5,1.5),joue=1.,hausse_r=(16.,4.),coude_r=(-.49,-.63,-.60),coude_l=(.10,.05,-1.))),(.225,dict(vise=(1.5,1.))),
 (.240,dict(bande=0.,vise=(8,1.),dos=(1,0,-16),bassin=(0,.014,-.050))),(.300,dict(vise=(1.5,1.5),dos=(9,0,-12),bassin=(0,-.008,-.055))),
 (.40,dict(tient_r=.6,wr=(-.33,-.18,1.06),**{k:v for k,v in _DEB.items()})),(.46,dict(tient_r=0.,wr=(-.235,-.255,1.045),fr=(.55,-.35,-.75),nr=(.8,.2,.5),ferme_r=50.)),
 (.53,dict(tient_r=0.,wr=(-.090,-.350,1.215),fr=(.60,-.62,-.30),nr=(.2,-.1,-1),ferme_r=50.,recul_r=1.12)),(.585,dict(recul_r=1.18,tient_r=1.,regard=(6,-2,-2),ferme_r=30.)),(.640,dict(recul_r=.90,bourre=.30,regard=(14,-2,-2),dos=(8,0,-2))),(.690,dict(recul_r=1.16,bourre=.02,dos=(5,0,-2))),(.745,dict(recul_r=.88,bourre=.32,dos=(8,0,-2))),
 (.80,dict(recul_r=1.10,bourre=.02,tient_r=1.)),(.855,dict(recul_r=.30,bourre=0.,tient_r=.1,wr=(-.30,-.20,1.13),fr=(.3,-.5,-.8),nr=(1,.1,0),bande=.4,avance=.42,G=(-.075,-.290,.700),vise=(62,24),haut=(0,.1,1),bassin_r=(3,0,-24))),
 (.92,dict(crosse=.55,hausse_r=(1.,2.),recul_r=0.,tient_r=.9,bande=1.,avance=.31,G=(-.120,-.250,1.05),vise=(6,24),haut=(0,0,1),bassin_r=(2,0,-29),dos=(5,0,-6),regard=(8,0,3)))]
_tirq=courbe([(a,{**_A0,**p}) if a==0 else (a,p) for a,p in TIR_Q])
def tirer_arquebuse(C,t):
    p=_tirq(t); p['bourre']=float(np.clip(p['bourre'],0,.34)); p['recul_r']=max(0.,p['recul_r']); p['tient_r']=float(np.clip(p['tient_r'],0,1)); return arquebuse(C,p,int(.545<t<.83))
def _sur(f):
    def g(C,t):
        s=M4._B0['avance']; a=f.__globals__['arbalete']; f.__globals__['arbalete']=lambda C_,p_,c=1:arquebuse(C_,{**p_,'avance':.270,'long_crosse':.262,'chute':.061},0)
        try: return f(C,t)
        finally: f.__globals__['arbalete']=a
    return g
def _arq_tombe(C,t,D,ph,g,h,n,prise): p,D,ph=M4._arbalete_tombe(C,t,D,ph,g,h,n,prise); o,x,y,d=(np.array(v,float) for v in p['pose_outils']['arbalete']); p['pose_outils']['carreau']=(o+d*.150-x*.0215,x,y,d); p['montre']=('arbalete','arc','carreau'); return p,D,ph
GESTES_ARQ={'marche':dict(n=16,duree=1.0,f=_sur(M4.marche_arbalete),foulee=1.28),'repos':dict(n=12,duree=2.6,f=_sur(M4.garde_arbalete)),'attaque':dict(n=28,duree=2.70,f=tirer_arquebuse,lacher=.63),'touche':dict(n=5,duree=.4,f=_sur(M4.touche_arbalete),boucle=False),'mort':dict(n=13,duree=1.2,f=mourir_long(_arq_tombe,'r',0.,.4),boucle=False)}
