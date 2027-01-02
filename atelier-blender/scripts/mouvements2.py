# mouvements2.py : les gestes du lancier et de l'archer (poses clés de gestes.py ; la chute vient de mouvements.py)
from mouvements import *; from mouvements import _chute
def dir_(el,az): e,a=radians(el),radians(az); return Vv(cos(e)*sin(a),-cos(e)*cos(a),sin(e))     # azimut 0 : devant, 90 : à sa gauche
def lisse_(x,a,b): t=np.clip((x-a)/(b-a),0,1); return float(t*t*(3-2*t))
# ---- le lancier : la main droite en un point, la hampe dans une direction ; 0 de la lance est son talon
def lance(C,p):
    p=dict(p); p=C.gabarit(p) if getattr(C,'gabarit',None) else p; d=dir_(*p.pop('hampe')); m=np.array(p.pop('main'),float); p['outil']=(tuple(m-d*p['prise_r']),tuple(d)); p['montre']=('lance',); p.setdefault('tranchant',(1,0,0)); p.setdefault('rayon',C.hampe(p['prise_r'])); return (p,*C.pose(p))
def garde_lance(C,t):
    """le talon planté dans l'herbe, la main à hauteur d'épaule, l'autre poing sur la hanche"""
    s=sin(2*pi*t); c=cos(2*pi*t); return lance(C,dict(bassin=(.012*sin(2*pi*t+.6),0,-.020-.004*s),bassin_r=(0,.8*s,-6),dos=(1+1.6*s,-.8*s,-3),regard=(3+1.2*c,0,6*sin(2*pi*t+1)),pied_l=(.03,-.08,0,12,0),pied_r=(-.03,.07,0,-24,0),main=(-.36,-.23,1.23+.004*s),hampe=(87.5,20),prise_r=1.23,main_l=('va',Vv(.265,-.035,1.045+.004*s),(-.62,-.72,-.30),(-.62,.62,-.2),(58,74,50)),coude_l=(1.,.35,-.25),epaule=.12))
def marche_lance(C,t):
    p=marche(C,t,1.28,.75); c=cos(2*pi*t); s2=sin(4*pi*t); z=p['bassin'][2]; p.update(main=(-.30,-.235+.055*c,1.14+z+.010*s2),hampe=(80-3*c,8),prise_r=.98,epaule=.12); p.pop('main_r'); return lance(C,p)
PIQUE=[(0,dict(bassin=(0,.02,-.08),bassin_r=(5,0,-34),dos=(8,0,-12),main=(-.24,.02,1.08),hampe=(6,4),prise_r=.62,prise_l=1.16)),
 (.24,dict(bassin=(0,.085,-.10),bassin_r=(3,0,-44),dos=(4,0,-20),main=(-.27,.24,1.17),hampe=(4,3),prise_r=.62,prise_l=1.20)),
 (.40,dict(bassin=(0,-.105,-.13),bassin_r=(12,0,-6),dos=(20,0,6),main=(-.13,-.44,1.17),hampe=(1,2),prise_r=.62,prise_l=.88)),
 (.52,dict(bassin=(0,-.120,-.14),bassin_r=(13,0,-4),dos=(22,0,8),main=(-.12,-.47,1.15),hampe=(0,2),prise_r=.62,prise_l=.86)),
 (.78,dict(bassin=(0,-.01,-.10),bassin_r=(7,0,-26),dos=(11,0,-6),main=(-.22,-.06,1.09),hampe=(5,4),prise_r=.62,prise_l=1.08))]
def piquer(C,t,f=courbe([(a,{**APLOMB,'regard':(8,0,0),'pied_l':(.02,-.30,0,4,0),'pied_r':(-.05,.25,0,-52,8),**p}) for a,p in PIQUE])): return lance(C,f(t))
def piquer_a(C,t,f=courbe([(a,{**APLOMB,'regard':(8,0,0),'pied_l':(.02,-.30,0,4,0),'pied_r':(-.05,.25,0,-52,8),**p,'main':(min(p['main'][0],-.225),)+tuple(p['main'][1:])}) for a,p in PIQUE])):
    """le même coup, la main plus loin du flanc : le talon de la lance passe à côté de la cape"""
    return lance(C,f(t))
_G=dict(main=(-.35,-.25,1.20),hampe=(86,10),prise_r=1.20)
def touche_lance(C,t,f=courbe([(0,{**APLOMB,**_G,'bassin':(0,0,-.03),'bassin_r':(0,0,-6),'pied_l':(.03,-.08,0,12,0),'pied_r':(-.03,.07,0,-24,0)}),(.28,dict(bassin=(.02,.09,-.09),bassin_r=(-9,3,2),dos=(-15,5,8),regard=(-9,6,20),main=(-.42,-.12,1.16),hampe=(74,-60))),(.6,dict(bassin=(.01,.05,-.08),bassin_r=(5,1,-4),dos=(12,2,0),regard=(14,2,8),main=(-.36,-.22,1.14),hampe=(82,-20))),(1,{**APLOMB,**_G,'bassin':(0,0,-.03),'bassin_r':(0,0,-6),'pied_l':(.03,-.08,0,12,0),'pied_r':(-.03,.07,0,-24,0)})],False)):
    k=float(np.exp(-((t-.32)/.2)**2)); return lance(C,{**f(t),'main_l':('pend',14+16*k,8+26*k,28+44*k),'epaule':.1})
def mourir_long(quoi,c,prise=0.,demi=1.1):
    """la chute avec une arme longue dans la main c : elle tombe à plat, sans traverser le sol"""
    M_={}
    def g(C,t):
        if id(C) not in M_: M_[id(C)]=_chute(C,13); [C.doigts(D,c,(58,78,52)) for D,_ in M_[id(C)]]
        D,ph=M_[id(C)][int(round(t*12))]; g_,h=en_main(C,D,ph,c); h=nz(np.array(h,float)); k=lisse_(t,.18,.62); hz=h*[1,1,1-k]; hz=nz(hz if np.linalg.norm(hz)>.25 else hz+[.6,0,0])
        s=max(0,.03-(g_[2]-abs(hz[2])*demi)) if k>.3 else 0; g_=g_+[0,0,s*0]; hz[2]=np.sign(hz[2])*min(abs(hz[2]),max(0,(g_[2]-.03)/demi)); hz=nz(hz); return quoi(C,t,D,ph,g_,hz,D['hand_'+c]@C.main[c]['n'],prise)
    return g
def _lance_tombee(C,t,D,ph,g,h,n,prise):
    """lâchée, la lance bascule sur sa droite autour de son talon, touche l'herbe, rebondit à peine et reste couchée"""
    a=min(1,t/.56); a=4+(90.6-4)*a**2.2; a-=7*sin(pi*np.clip((t-.56)/.16,0,1)) if t>.56 else 0; c=Vv(-.88,-.47,0); d=c*sin(radians(a))+Vv(0,0,1)*cos(radians(a)); o=Vv(-.36,-.20,.022)+c*(-.10*lisse_(t,.1,.6)); return dict(montre=('lance',),outil=(tuple(o),tuple(d)),tranchant=(0,0,1) if a>45 else (1,0,0)),D,ph
# ---- l'archer
from math import atan2
REPOS_ARC,BANDE_ARC=(-.150,.585),(-.310,.495); PLEIN=.62      # bouts de l'arc (tenues2.ARC), et la corde à pleine allonge
def bouts(v): return tuple(a*(1-v)+b*v for a,b in zip(REPOS_ARC,BANDE_ARC))
def tenir_arc(p,G,h,x,tire=.150,N=None,fleche=None):
    """place l'arc (poignée G, axe h, x vers la cible), ses deux brins jusqu'à l'encoche, et la flèche"""
    G=np.array(G,float); h=nz(np.array(h,float)); x=np.array(x,float); x=nz(x-h*(x@h)); y=np.cross(h,x); v=float(np.clip((tire-.150)/(PLEIN-.150),0,1)); bx,bz=bouts(v); N=G-x*max(tire,.150) if N is None else N; H=G+x*bx+h*bz; Ba=G+x*bx-h*bz; q={'arc':(G,x,y,h),'poignee':(G,x,y,h)}
    for n,a,b in(('brin1',Ba,N),('brin2',N,H)): u=b-a; w=nz(np.cross(u,x) if np.linalg.norm(np.cross(u,x))>1e-6 else y); q[n]=(a,w,nz(np.cross(u,w)),u)
    if fleche is not None: o,d=fleche; d=nz(d); w=nz(np.cross(d,h)); q['fleche']=(o,w,np.cross(d,w),d)
    p['pose_outils']=q; p['bande']=v; p['montre']=tuple(q); return p
def archer_(C,p,encoche=0.,fleche=0):
    """G : la poignée ; vise : (hauteur, azimut) ; tire : corde ; encoche 0..1 : la main droite va de sa place libre à la corde"""
    p=dict(p); d=dir_(*p.pop('vise')); z=Vv(0,0,1); h=nz(z-d*(z@d)); h=autour(d,p.pop('penche'))@h; G=np.array(p.pop('G'),float); tire=p.pop('tire'); N=G-d*tire; n=nz(np.cross(z,d)); L_=C.main['r']['L']; w1=N-d*L_*.86-n*.030; w0,f0,n0=(np.array(p.pop(k),float) for k in('wd','fd','nd')); k=encoche; w=w0*(1-k)+w1*k; f=nz(nz(f0)*(1-k)+d*k); nn=nz(nz(n0)*(1-k)+n*k); fer=p.pop('ferme',30.); ds=fer*(1-k)+62*k
    p['main_r']=('va',w,f,nn,(ds,ds*1.15,ds*.6)); p['main_l']=('tient',tuple(G),tuple(h)); p['rayon']=.022; p['biais']=10; tenir_arc(p,G,h,d,tire,fleche=(N,d) if fleche==1 else None); r=C.pose(p)
    if fleche==2: P=C.place(*r); H=r[0]['hand_r']; g=P['hand_r']+H@(C.main['r']['f']*L_*.95+C.main['r']['n']*.035); dd=nz(Vv(.15,-.55,.75)*(1-k)+d*k); o=g-dd*.06*(1-k); q=p['pose_outils']; w_=nz(np.cross(dd,Vv(1,0,.2))); q['fleche']=(o,w_,np.cross(dd,w_),dd); p['montre']=tuple(q)
    return (p,*r)
_A0=dict(bassin=(0,0,-.03),bassin_r=(2,0,-34),dos=(3,0,-10),regard=(4,0,2),pied_l=(-.02,-.14,0,-8,0),pied_r=(.0,.13,0,-52,0),G=(.10,-.40,1.12),vise=(-24,6),penche=-26.,tire=.150,wd=(-.27,-.06,.99),fd=(.18,-.42,-.95),nd=(1,.1,0),ferme=26.,coude_r=(-.6,.55,-.6),epaule=.18)
TIR=[(0,{}),
 (.13,dict(bassin_r=(1,0,-46),dos=(-1,2,-14),G=(.06,-.47,1.20),vise=(-14,4),penche=-20.,wd=(-.235,.115,1.60),fd=(.30,.55,-.55),nd=(.55,.10,.75),ferme=22.,coude_r=(-.85,-.10,.55))),
 (.20,dict(wd=(-.235,.10,1.66),ferme=58.)),
 (.34,dict(bassin_r=(2,0,-52),dos=(2,0,-16),G=(.04,-.52,1.28),vise=(-4,2),penche=-10.,wd=(-.05,-.30,1.30),fd=(.15,-1,.0),nd=(1,.15,0),ferme=60.,coude_r=(-.75,.55,.15))),
 (.42,dict(G=(.03,-.56,1.38),vise=(2,1),penche=-8.)),
 (.58,dict(bassin=(0,.02,-.045),bassin_r=(0,0,-58),dos=(-2,0,-22),regard=(1,0,0),G=(.02,-.60,1.445),vise=(5,0),penche=-6.,tire=PLEIN,coude_r=(-.70,.55,.45))),
 (.675,dict(tire=PLEIN+.005)),
 (.70,dict(tire=.150,wd=(-.185,.135,1.50),fd=(-.25,-.75,.35),nd=(1,-.2,0),ferme=20.)),
 (.78,dict(wd=(-.225,.175,1.49),dos=(-3,0,-24))),
 (.90,dict(bassin=(0,.01,-.035),bassin_r=(1,0,-44),dos=(1,0,-14),regard=(3,0,1),G=(.07,-.48,1.26),vise=(-12,3),penche=-18.,wd=(-.27,.05,1.16),fd=(.05,-.6,-.75)))]
_tir=courbe([(a,{**_A0,**p}) if a==0 else (a,p) for a,p in TIR])
def tirer(C,t): return archer_(C,_tir(t),0 if t<.24 or t>.676 else lisse_(t,.24,.345),0 if t<.17 or t>.676 else 2 if t<.335 else 1)
def garde_arc(C,t):
    s=sin(2*pi*t); c=cos(2*pi*t); q=dict(_A0); q.update(bassin=(.010*sin(2*pi*t+.6),0,-.03-.004*s),bassin_r=(2,.6*s,-34),dos=(3+1.6*s,0,-10),regard=(4+c,0,2+6*sin(2*pi*t+1)),G=(.10,-.40,1.12+.008*s),wd=(-.27,-.06,.99+.006*s)); return archer_(C,q)
def arc_bas(C,p,D,ph):
    """l'arc pend au bout du bras, à l'horizontale, la corde dessus"""
    g,h=en_main(C,D,ph,'l',12,.022); h=nz(np.array(h)); return tenir_arc(p,g,h,-Vv(0,0,1)+D['spine_03']@Vv(.25,0,0)),D,ph
def marche_arc(C,t):
    p=marche(C,t,1.28,1.); p['main_l']=('pend',15,2+13*cos(2*pi*(t-.03)),24); p['doigts_l']=(58,74,48); return arc_bas(C,p,*C.pose(p))
def touche_arc(C,t,f=courbe([(0,{**_A0}),(.28,dict(bassin=(.02,.09,-.09),bassin_r=(-8,4,-26),dos=(-15,6,-2),regard=(-9,8,20),G=(.20,-.34,1.18),vise=(-10,24),wd=(-.40,-.02,1.16),fd=(-.35,-.8,.2))),(.6,dict(bassin=(.01,.05,-.08),bassin_r=(5,1,-32),dos=(12,2,-8),regard=(14,2,8),G=(.13,-.38,1.10),vise=(-20,10),wd=(-.30,-.10,1.02),fd=(0,-.7,-.7))),(1,{**_A0})],False)): return archer_(C,f(t))
def _arc_tombe(C,t,D,ph,g,h,n,prise): p={}; k=lisse_(t,.18,.62); x=nz(Vv(0,0,-1)*(1-k)+nz(np.cross(h,Vv(0,0,1)))*k); return tenir_arc(p,g,h,x),D,ph
TROUPES.update({'lancier':dict(corps='lancier_a',gestes={'marche':dict(n=16,duree=1.0,f=marche_lance,foulee=1.28),'repos':dict(n=12,duree=2.6,f=garde_lance),'attaque':dict(n=12,duree=.95,f=piquer_a,lacher=.40,garde=True),'touche':dict(n=5,duree=.4,f=touche_lance,boucle=False),'mort':dict(n=13,duree=1.2,f=mourir_long(_lance_tombee,'r',1.02),boucle=False)}),
 'archer':dict(corps='archer_a',gestes={'marche':dict(n=16,duree=1.0,f=marche_arc,foulee=1.28),'repos':dict(n=12,duree=2.6,f=garde_arc),'attaque':dict(n=16,duree=1.40,f=tirer,lacher=.95),'touche':dict(n=5,duree=.4,f=touche_arc,boucle=False),'mort':dict(n=13,duree=1.2,f=mourir_long(_arc_tombe,'l',0,.62),boucle=False)})})
# le Champion a son propre modèle et ses propres gestes (champion.py) ; ici, seulement leur fiche
TROUPES['champion']=dict(corps=None,gestes={'marche':dict(n=16,duree=1.083,foulee=.9814*1.13),'repos':dict(n=12,duree=2.4),'attaque':dict(n=16,duree=1.21,lacher=.60),'touche':dict(n=5,duree=.38,boucle=False),'mort':dict(n=13,duree=1.2,boucle=False)})
