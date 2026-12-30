# mouvements.py : les gestes de chaque troupe, dits en poses clés (gestes.py) ou tirés d'une capture
from gestes import *
def cle(cles,montre=(),boucle=True,**fixe):
    """un geste en poses clés"""
    f=courbe([(t,{**fixe,**p}) for t,p in cles],boucle)
    def g(C,t): p=manche(f(t)); p['montre']=montre; D,ph=C.pose(p); return p,D,ph
    return g
APLOMB=dict(bassin=(0,0,-.02),bassin_r=(0,0,0),dos=(4,0,0),regard=(4,0,0),pied_l=(.02,0,0,8,0),pied_r=(-.02,.0,0,-8,0))
# bûcheron : la hache part de derrière l'épaule droite, la main droite glisse le long du manche, et frappe à hauteur de taille
BOIS=[(0,dict(bassin=(.03,-.05,-.10),bassin_r=(6,0,14),dos=(24,0,16),outil_p=(.10,-.42,.86),outil_a=(2,-6),prise_r=.20,tranchant=(.75,-.2,-.62))),
 (.10,dict(bassin=(.03,-.05,-.10),bassin_r=(6,0,13),dos=(23,0,14),outil_p=(.10,-.42,.87),outil_a=(3,-8),prise_r=.20,tranchant=(.75,-.2,-.62))),
 (.34,dict(bassin=(-.02,.0,-.05),bassin_r=(2,0,-12),dos=(8,0,-16),outil_p=(-.02,-.36,1.06),outil_a=(38,-62),prise_r=.36,tranchant=(.6,-.6,.1))),
 (.58,dict(bassin=(-.06,.03,-.04),bassin_r=(-2,0,-26),dos=(-4,0,-30),outil_p=(-.12,-.24,1.30),outil_a=(44,-138),prise_r=.36,tranchant=(-.2,-.9,.5))),
 (.72,dict(bassin=(-.06,.03,-.04),bassin_r=(-2,0,-28),dos=(-5,0,-33),outil_p=(-.11,-.23,1.33),outil_a=(40,-146),prise_r=.33,tranchant=(-.2,-.9,.5))),
 (.86,dict(bassin=(0,-.02,-.07),bassin_r=(3,0,-4),dos=(10,0,-6),outil_p=(.02,-.40,1.14),outil_a=(24,-74),prise_r=.24,tranchant=(.8,-.6,-.1)))]
# mineur : la pioche monte au-dessus de la tête et s'abat devant les pieds
OR=[(0,dict(bassin=(0,-.02,-.16),bassin_r=(16,0,4),dos=(34,0,4),regard=(38,0,0),outil_p=(.02,-.42,.72),outil_a=(-16,-2),prise_r=.24)),
 (.10,dict(bassin=(0,-.02,-.155),bassin_r=(16,0,4),dos=(33,0,4),regard=(38,0,0),outil_p=(.02,-.42,.735),outil_a=(-14,-2),prise_r=.24)),
 (.36,dict(bassin=(0,.02,-.07),bassin_r=(6,0,-6),dos=(12,0,-8),regard=(20,0,0),outil_p=(.0,-.38,1.12),outil_a=(40,-14),prise_r=.40)),
 (.60,dict(bassin=(-.01,.04,-.02),bassin_r=(-4,0,-10),dos=(-10,0,-10),regard=(8,0,0),outil_p=(-.02,-.26,1.58),outil_a=(118,-6),prise_r=.36)),
 (.72,dict(bassin=(-.01,.04,-.01),bassin_r=(-5,0,-10),dos=(-12,0,-10),regard=(8,0,0),outil_p=(-.02,-.24,1.61),outil_a=(126,-6),prise_r=.34)),
 (.88,dict(bassin=(0,.0,-.09),bassin_r=(6,0,-2),dos=(14,0,-2),regard=(24,0,0),outil_p=(.0,-.44,1.26),outil_a=(52,-4),prise_r=.28))]
# bâtisseur : le marteau dans la main droite, la gauche tient la pièce
BATIR=[(0,dict(dos=(26,0,10),outil_p=(-.10,-.47,.86),outil_a=(12,8))),(.12,dict(dos=(25,0,9),outil_p=(-.10,-.465,.89),outil_a=(18,6))),
 (.55,dict(dos=(14,0,-10),outil_p=(-.26,-.26,1.40),outil_a=(78,-20))),(.66,dict(dos=(13,0,-11),outil_p=(-.27,-.24,1.43),outil_a=(92,-20))),(.86,dict(dos=(20,0,0),outil_p=(-.18,-.42,1.20),outil_a=(52,-6)))]
def va(p,f,n,d=(22,28,18)): return ('va',p,f,n,d)
def main_(cles,c):
    """la main c passe par des points : interpolée à part (elle porte des directions)"""
    f=courbe([(t,dict(w=w,f=f,n=n)) for t,w,f,n in cles]); return lambda t:(lambda q:va(q['w'],q['f'],q['n']))(f(t))
def batir(C,t,f=courbe([(a,{**APLOMB,'bassin':(0,.02,-.09),'bassin_r':(9,0,-4),'regard':(30,0,0),'pied_l':(.05,-.16,0,10,0),'pied_r':(-.06,.16,0,-22,0),'prise_r':0.,**p}) for a,p in BATIR])):
    p=manche(f(t)); p.update(montre=('marteau',),tranchant=(0,-.6,-.8),main_l=va((.13,-.44,.83),(-.25,-.9,-.3),(-.2,.1,-1),(30,40,25))); return (p,*C.pose(p))
_cg=main_([(0,(-.10,-.60,.72),(.1,-.8,-.55),(.55,.1,-.6)),(.18,(-.06,-.63,.70),(.1,-.8,-.6),(.6,.1,-.6)),(.30,(-.08,-.56,.76),(.15,-.9,-.35),(.6,.1,-.6)),(.55,(.13,-.33,.84),(.75,-.45,-.45),(.2,.2,-.9)),(.66,(.14,-.33,.80),(.75,-.4,-.55),(.2,.2,-.9)),(.84,(-.06,-.50,.86),(.2,-.9,-.3),(.5,.1,-.7))],'r')
def cueillir(C,t,f=courbe([(0,{**APLOMB,'bassin':(-.01,.05,-.13),'bassin_r':(18,0,2),'dos':(30,0,12),'regard':(42,0,-6),'pied_l':(.05,-.14,0,10,0),'pied_r':(-.05,.14,0,-16,8)}),(.18,{'dos':(33,0,14),'regard':(44,0,-6)}),(.55,{'bassin':(0,.04,-.10),'dos':(22,0,-6),'regard':(38,0,14)}),(.70,{'dos':(23,0,-5),'regard':(38,0,12)})])):
    p=f(t); w=_cg(t); s=radians(360*t); q=0.5-.5*cos(s-2.4); d=(26+34*q,34+34*q,22+22*q); p.update(montre=('panier',),main_r=(*w[:4],d),main_l=('tient',Vv(.27,-.36,.98),Vv(-.35,-1,.05)),biais=8); return (p,*C.pose(p))
_cd=main_([(0,(-.13,-.50,.36),(.2,-.75,-.6),(.75,.1,-.5)),(.25,(-.05,-.62,.33),(.2,-.8,-.5),(.75,.1,-.5)),(.5,(-.13,-.50,.35),(.2,-.75,-.6),(.75,.1,-.5)),(.75,(-.19,-.38,.40),(.15,-.7,-.65),(.75,.1,-.5))],'r')
def depecer(C,t,f=courbe([(0,dict(bassin=(0,.06,-.50),bassin_r=(22,0,0),dos=(32,0,4),regard=(48,0,0),pied_l=(.07,-.30,0,10,0),pied_r=(-.05,.16,0,-10,62),outil_p=(-.08,-.50,.30),outil_a=(-22,20))),(.25,dict(dos=(36,0,10),outil_p=(-.02,-.60,.27),outil_a=(-26,24))),(.5,dict(dos=(33,0,2),outil_p=(-.09,-.48,.29),outil_a=(-20,18))),(.75,dict(dos=(29,0,-6),outil_p=(-.16,-.38,.35),outil_a=(-12,8)))])):
    p=manche(f(t)); p.update(montre=('couteau',),prise_r=0.,tranchant=(.2,-.2,-1),genou_r=(-.25,-.55,-1.),main_l=va((.16,-.50,.30),(-.35,-.8,-.45),(-.3,.0,-1),(34,40,30))); return (p,*C.pose(p))
def repos(C,t):
    s=sin(2*pi*t); c=cos(2*pi*t); p=dict(bassin=(.012*sin(2*pi*t+.6),0,-.022-.004*s),bassin_r=(0,.8*s,3),dos=(3+1.6*s,-.8*s,-2),regard=(2+1.2*c,0,5*sin(2*pi*t+1)),pied_l=(.015,-.05,0,14,0),pied_r=(-.02,.05,0,-12,0),main_l=('pend',11+1.2*s,6,22+2*s),main_r=('pend',12+1.2*s,2,20+2*s),epaule=0); p['montre']=(); return (p,*C.pose(p))
def marche_(foulee=1.30,vif=1.):
    def g(C,t): p=marche(C,t,foulee,vif); p['montre']=(); return (p,*C.pose(p))
    return g
def porter(C,t):
    """le fagot sur l'épaule droite, la main par-dessus, l'autre bras balance"""
    p=marche(C,t,1.18,.45); p['bassin']=(p['bassin'][0],0,p['bassin'][2]-.008); p['dos']=(9,p['dos'][1]+5,p['dos'][2]*.5); p['montre']=('fagot',); D,ph=C.pose(p); P=C.place(D,ph); R=D['spine_03']; o=P['upperarm_r']+R@Vv(.035,.02,.058); o[2]=P['upperarm_r'][2]+.062; u=nz(Vv(.10,-1,.10)+.35*(R@Vv(0,-1,0)-Vv(0,-1,0)))
    x=nz(np.cross(u,(0,0,1))); up=np.cross(x,u); p['charge_p'],p['charge_a']=o,u; g=o+u*.30+up*.055-x*.165*1; p['main_r']=('va',g+Vv(-.03,.10,-.075),(.12,-.72,.55),x*1.0+up*-.1,(30,42,30)); p['coude_r']=(-.5,-.55,-.8); return (p,*C.pose(p))
FRAPPE=[(0,dict(bassin=(0,.02,-.07),bassin_r=(4,0,-10),dos=(8,0,-10),outil_p=(-.22,-.33,1.10),outil_a=(62,-20))),(.26,dict(bassin=(-.02,.05,-.08),bassin_r=(0,0,-24),dos=(-2,0,-26),outil_p=(-.30,-.10,1.50),outil_a=(98,-170))),
 (.44,dict(bassin=(.01,-.06,-.12),bassin_r=(10,0,8),dos=(20,0,16),outil_p=(-.08,-.56,1.12),outil_a=(22,-4))),(.54,dict(bassin=(.02,-.08,-.13),bassin_r=(12,0,14),dos=(26,0,22),outil_p=(.04,-.55,.86),outil_a=(-18,24))),(.76,dict(bassin=(.01,-.03,-.10),bassin_r=(8,0,2),dos=(16,0,4),outil_p=(-.08,-.44,.92),outil_a=(20,6)))]
def frapper(C,t,f=courbe([(a,{**APLOMB,'regard':(10,0,0),'pied_l':(.03,-.20,0,8,0),'pied_r':(-.05,.17,0,-26,6),'prise_r':0.,**p}) for a,p in FRAPPE])):
    p=manche(f(t)); p.update(montre=('hachette',),tranchant=(0,-1,-.3),main_l=va((.24,-.30,1.12),(-.35,-.75,.55),(-.5,.3,-.4),(52,70,46))); return (p,*C.pose(p))
def touche(C,t,f=courbe([(0,{**APLOMB,'bassin':(0,.01,-.03)}),(.28,{'bassin':(.03,.09,-.08),'bassin_r':(-8,4,10),'dos':(-14,6,18),'regard':(-8,8,24),'pied_r':(-.03,.02,0,-10,0)}),(.6,{'bassin':(.02,.06,-.07),'bassin_r':(4,2,5),'dos':(12,3,8),'regard':(14,3,10)}),(1,{**APLOMB,'bassin':(0,.01,-.03)})],False)):
    p=f(t); k=float(np.exp(-((t-.32)/.2)**2)); p.update(montre=(),main_l=('pend',14+16*k,8+26*k,28+44*k),main_r=('pend',14+22*k,4+10*k,26+50*k),epaule=0); return (p,*C.pose(p))
_ici=__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
def _chute(C,n):
    """la chute sur le dos : rangée dans mouvements/chute.npz (tirée de la capture CMU 90_18)"""
    import os; f=f'{_ici}/mouvements/chute.npz'; b=sorted(C.B)
    if not os.path.exists(f): L_=capture(C,f'{_ici}/mocap/90_18.bvh',66,196,27); np.savez_compressed(f,R=np.array([[D.get(k,np.eye(3)) for k in b] for D,_ in L_],dtype='f4'),H=np.array([h for _,h in L_],dtype='f4'),b=b)
    z=np.load(f); R,H=z['R'],z['H'].astype(float); N=[str(x) for x in z['b']]; L_=[]
    for x in np.linspace(0,len(R)-1,n): i=min(int(x),len(R)-2); u=x-i; L_.append(({k:slp(R[i,j].astype(float),R[i+1,j].astype(float),u) for j,k in enumerate(N)},H[i]*(1-u)+H[i+1]*u))
    o=L_[0][1]*[1,1,0]; L_=[(D,h-o+[0,-.30*float(np.linalg.norm((h-o)[:2])>0)*min(1,k/(n*.45)),0]) for k,(D,h) in enumerate(L_)]; L_=au_sol(C,L_); P=C.place(*L_[-1])
    for c in 'lr':   # à la fin, un bras resté en l'air retombe sur l'herbe
        if P['hand_'+c][2]<.16: continue
        R=L_[-1][0]['spine_03']; ep=P['upperarm_'+c]; b=ep+nz((R@Vv(1 if c=='l' else -1,0,-.75))*[1,1,0])*.46; b[2]=.065
        for i,(D,h) in enumerate(L_):
            k=np.clip((i/(n-1)-.62)/.30,0,1)**1.6
            if k>0: Q=C.place(D,h); m=Q['hand_'+c]*(1-k)+b*k; C.deux_os(D,Q,'upperarm_'+c,'lowerarm_'+c,m,Vv(0,0,.6)+R@Vv(0,0,-1)); H=D['lowerarm_'+c]; D['hand_'+c]=H; C.doigts(D,c,(26,32,20))
    return L_
def mourir(montre=()):
    M_={}
    def g(C,t):
        if id(C) not in M_:
            M_[id(C)]=_chute(C,13)
            if montre: [C.doigts(D,c,(58,78,52)) for D,_ in M_[id(C)] for c in 'lr']
        D,ph=M_[id(C)][int(round(t*12))]; p=dict(montre=montre)
        if montre: g_,h=en_main(C,D,ph,'r'); p['outil']=(g_,h); p['tranchant']=D['hand_r']@C.main['r']['f']; g_,h=en_main(C,D,ph,'l'); n_=-D['hand_l']@C.main['l']['n']; p['ecu']=(g_+n_*.060,n_,h)
        return p,D,ph
    return g
# ---- soldat à l'épée et au bouclier
ARMES=('epee','bouclier')
def arme(C,p): p=manche(p); p.setdefault('prise_r',0.); p['montre']=ARMES; p.setdefault('tranchant',(0,-1,-.4)); return (p,*C.pose(p))
def garde(C,t):
    s=sin(2*pi*t); c=cos(2*pi*t); return arme(C,dict(bassin=(.010*sin(2*pi*t+.6),.01,-.045-.006*s),bassin_r=(3,.6*s,-14),dos=(6+1.8*s,0,-4),regard=(5+c,0,4+4*sin(2*pi*t+1)),pied_l=(.03,-.13,0,8,0),pied_r=(-.05,.13,0,-34,0),outil_p=(-.33,-.28,1.02+.010*s),outil_a=(64+2*c,-16),ecu=((.20,-.36,1.13+.010*s),(.20,-1,.10),(0,.12,1)),epaule=.15))
def marche_armee(C,t):
    p=marche(C,t,1.28,.55); c=cos(2*pi*t); s2=sin(4*pi*t); z=p['bassin'][2]; p.update(outil_p=(-.29,-.20+.075*c,.95+z+.008*s2),outil_a=(40-7*c,6),ecu=((.23,-.33-.030*c,1.13+z+.008*s2),(.42,-1,.08),(0,.10,1)),epaule=.12); return arme(C,p)
ESTOC=[(0,dict(bassin=(0,.01,-.06),bassin_r=(4,0,-14),dos=(6,0,-6),outil_p=(-.33,-.28,1.04),outil_a=(64,-14),ecu=((.20,-.36,1.13),(.20,-1,.10),(0,.12,1)))),
 (.30,dict(bassin=(-.03,.07,-.08),bassin_r=(-3,0,-30),dos=(-6,0,-28),outil_p=(-.34,.02,1.60),outil_a=(74,-168),ecu=((.12,-.46,1.20),(.05,-1,.15),(0,.12,1)))),
 (.46,dict(bassin=(.02,-.10,-.12),bassin_r=(10,0,10),dos=(18,0,18),outil_p=(-.10,-.62,1.22),outil_a=(28,10),ecu=((.27,-.24,1.08),(.55,-1,.1),(0,.12,1)))),
 (.56,dict(bassin=(.03,-.13,-.14),bassin_r=(13,0,18),dos=(26,0,28),outil_p=(.10,-.60,.86),outil_a=(-22,42),ecu=((.32,-.12,1.04),(.8,-1,.1),(0,.12,1)))),
 (.78,dict(bassin=(.01,-.05,-.10),bassin_r=(8,0,2),dos=(14,0,8),outil_p=(-.10,-.50,.92),outil_a=(18,22),ecu=((.26,-.28,1.09),(.4,-1,.1),(0,.12,1))))]
def _cles(L_):   # le bouclier (trois vecteurs) mis à plat, pour l'interpolation
    R=[]
    for t,p in L_: p=dict(p); (p['ecu_c'],p['ecu_n'],p['ecu_h'])=p.pop('ecu'); R.append((t,p))
    return R
def deplie(p): p=dict(p); p['ecu']=(p.pop('ecu_c'),p.pop('ecu_n'),p.pop('ecu_h')); return p
def coup_epee(C,t,f=courbe(_cles([(a,{**APLOMB,'regard':(8,0,0),'pied_l':(.03,-.24,0,8,0),'pied_r':(-.06,.20,0,-34,10),'tranchant':(.25,-1,-.5),**p}) for a,p in ESTOC]))): return arme(C,deplie(f(t)))
def touche_arme(C,t,f=courbe(_cles([(0,{**APLOMB,**ESTOC[0][1],'pied_l':(.03,-.13,0,8,0),'pied_r':(-.05,.13,0,-34,0),'regard':(5,0,4)}),(.28,dict(bassin=(.02,.10,-.10),bassin_r=(-9,3,-6),dos=(-16,5,-2),regard=(-10,6,18),outil_p=(-.40,-.06,1.02),outil_a=(50,-40),ecu=((.25,-.20,1.26),(.25,-1,.35),(0,.3,1)))),(.6,dict(bassin=(.01,.06,-.09),bassin_r=(5,1,-12),dos=(12,2,-4),regard=(14,2,8),outil_p=(-.32,-.22,.98),outil_a=(52,-10),ecu=((.20,-.33,1.10),(.15,-1,.05),(0,.12,1)))),(1,{**APLOMB,**ESTOC[0][1],'pied_l':(.03,-.13,0,8,0),'pied_r':(-.05,.13,0,-34,0),'regard':(5,0,4)})]),False)): return arme(C,deplie(f(t)))
TROUPES={'villageois':dict(corps='villageois_a',taille=37,gestes={
 'marche':dict(n=16,duree=1.0,f=marche_(1.30),foulee=1.30),'repos':dict(n=12,duree=2.6,f=repos),'attaque':dict(n=10,duree=.8,f=frapper),'touche':dict(n=5,duree=.4,f=touche,boucle=False),'mort':dict(n=13,duree=1.2,f=mourir(),boucle=False),
 'porter':dict(n=12,duree=1.1,f=porter,foulee=1.18),
 'bois':dict(n=12,duree=1.25,f=cle(BOIS,('hache',),prise_l=0.,regard=(16,0,4),pied_l=(.08,-.17,0,20,0),pied_r=(-.10,.13,0,-32,0))),
 'or':dict(n=12,duree=1.35,f=cle(OR,('pioche',),prise_l=0.,tranchant=(0,-.5,-1),pied_l=(.07,-.12,0,12,0),pied_r=(-.08,.13,0,-22,0))),
 'construire':dict(n=10,duree=.95,f=batir),'cueillir':dict(n=14,duree=1.8,f=cueillir),'viande':dict(n=10,duree=1.1,f=depecer)}),
 'milicien':dict(corps='milicien_a',taille=39,gestes={
 'marche':dict(n=16,duree=1.0,f=marche_armee,foulee=1.28),'repos':dict(n=12,duree=2.4,f=garde),'attaque':dict(n=12,duree=.9,f=coup_epee),'touche':dict(n=5,duree=.4,f=touche_arme,boucle=False),'mort':dict(n=13,duree=1.2,f=mourir(ARMES),boucle=False)})}
