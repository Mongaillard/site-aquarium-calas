# mouvements5.py : le pavoisier derrière son mur, le frondeur et sa fronde qui tournoie, le sapeur et sa pioche à deux mains, l'homme-poisson et son trident, le soin de la prêtresse.
from mouvements4 import *
from mouvements import _cles; from mouvements2 import _lance_tombee
_L=lambda t,a,b,x,y:tuple(np.array(x,float)*(1-lisse_(t,a,b))+np.array(y,float)*lisse_(t,a,b))
# ---- le pavoisier : ecu = (poignée, normale, haut) ; le bas du bouclier est à .86 m sous la poignée
def _pav(C,p): p=manche(p); p.setdefault('prise_r',0.); p.setdefault('tranchant',(0,-1,-.4)); p['montre']=('epee','pavois'); return (p,*C.pose(p))
_P0=dict(bassin=(0,.02,-.075),bassin_r=(5,0,-16),dos=(8,0,-2),regard=(5,0,6),pied_l=(.03,-.12,0,8,0),pied_r=(-.06,.18,0,-36,0),outil_p=(-.34,-.24,1.03),outil_a=(52,-14),ecu=((.15,-.40,.885),(.12,-1,.05),(0,.05,1)),epaule=.16,coude_l=(.75,.35,-.55))
def garde_pavois(C,t):
    """le bouclier planté dans l'herbe, lui derrière, le glaive prêt"""
    s=sin(2*pi*t); c=cos(2*pi*t); return _pav(C,{**_P0,'bassin':(.010*sin(2*pi*t+.6),.02,-.075-.005*s),'dos':(8+1.8*s,0,-2),'regard':(5+c,0,6+7*sin(2*pi*t+1)),'outil_p':(-.34,-.24,1.03+.010*s),'outil_a':(52+2.5*c,-14)})
def marche_pavois(C,t):
    p=marche(C,t,1.16,.45); c=cos(2*pi*t); s2=sin(4*pi*t); z=p['bassin'][2]; [p.pop(k) for k in('main_l','main_r')]; p.update(dos=(8,p['dos'][1],p['dos'][2]),outil_p=(-.31,-.18+.070*c,.95+z+.008*s2),outil_a=(34-7*c,4),ecu=((.17,-.36-.018*c,1.045+z+.012*s2),(.26,-1,.10),(0,.10,1)),epaule=.14,coude_l=(.75,.35,-.55)); return _pav(C,p)
_B1=[(0,{**_P0,'regard':(7,0,0)}),
 (.26,dict(bassin=(-.01,.06,-.10),bassin_r=(4,0,-30),dos=(6,0,-16),outil_p=(-.37,.10,1.06),outil_a=(10,-3),ecu=((.10,-.44,.96),(.02,-1,.05),(0,.05,1)))),
 (.38,dict(bassin=(.01,-.06,-.12),bassin_r=(10,0,-6),dos=(16,0,4),outil_p=(-.26,-.30,1.12),outil_a=(6,2),ecu=((.20,-.42,.96),(.36,-1,.05),(0,.05,1)))),
 (.46,dict(bassin=(.02,-.10,-.13),bassin_r=(12,0,4),dos=(20,0,16),outil_p=(-.13,-.60,1.14),outil_a=(3,3),ecu=((.27,-.34,.95),(.60,-1,.05),(0,.05,1)))),
 (.56,dict(bassin=(.02,-.105,-.13),dos=(21,0,17),outil_p=(-.12,-.62,1.12),outil_a=(1,4))),
 (.80,dict(bassin=(.01,-.02,-.10),bassin_r=(7,0,-10),dos=(11,0,2),outil_p=(-.29,-.34,1.04),outil_a=(34,-6),ecu=((.18,-.39,.91),(.24,-1,.05),(0,.05,1))))]
def _suite(L_):
    """chaque pose reprend la précédente ; puis le bouclier est mis à plat pour l'interpolation"""
    R=[];q={}
    for t,p in L_: q={**q,**p}; R.append((t,q))
    return _cles(R)
def coup_pavois(C,t,f=courbe(_suite([(a,{**p,'pied_l':(.03,-.26,0,8,0),'pied_r':(-.06,.22,0,-38,8),'tranchant':(.2,-.3,-1)}) for a,p in _B1]))): return _pav(C,deplie(f(t)))
# (un pantalon bouffant : à la fente, le genou passait au travers du bouclier. On le tient plus loin devant, et moins de biais)
_B2=[(a,{**p,**({'dos':(p['dos'][0]*.45,*p['dos'][1:])} if a>0 and 'dos' in p else {}),**({'ecu':((p['ecu'][0][0],y,p['ecu'][0][2]),(p['ecu'][1][0]*.72,-1,.05),(0,.05,1))} if (y:={.26:-.48,.38:-.51,.46:-.47,.80:-.465}.get(a)) else {})}) for a,p in _B1]
def coup_pavois_large(C,t,f=courbe(_suite([(a,{**p,'pied_l':(.03,-.26,0,8,0),'pied_r':(-.06,.22,0,-38,8),'tranchant':(.2,-.3,-1)}) for a,p in _B2]))): return _pav(C,deplie(f(t)))
def touche_pavois(C,t,f=courbe(_suite([(0,_P0),(.28,dict(bassin=(.01,.11,-.12),bassin_r=(-6,2,-14),dos=(-9,3,-4),regard=(-5,5,14),outil_p=(-.42,-.08,1.00),outil_a=(44,-36),ecu=((.14,-.30,.93),(.10,-1,.24),(0,.24,1)))),(.6,dict(bassin=(.0,.05,-.10),bassin_r=(8,1,-16),dos=(13,1,-2),regard=(13,2,8),outil_p=(-.35,-.22,.98),outil_a=(48,-12),ecu=((.15,-.41,.88),(.12,-1,.0),(0,.0,1)))),(1,_P0)]),False)): return _pav(C,deplie(f(t)))
_CP=[(x,y) for x in(-.86,.40) for y in(-.32,0,.32)]
def _pavois_tombe():
    """il bascule dans l'herbe, à sa gauche, la face vers le ciel"""
    M_={}
    def h(C,t):
        if id(C) not in M_: M_[id(C)]=mourir(('epee','bouclier'))
        p,D,ph=M_[id(C)](C,t); p=dict(p); k=lisse_(t,.05,.58); a=nz(Vv(0,.05,1)); n0=nz(Vv(.42,-1,.05)); R0=np.stack([nz(a-n0*(a@n0)),np.cross(n0,nz(a-n0*(a@n0))),n0],1); x1=nz(Vv(.80,-.60,0)); n1=Vv(0,0,1.); R1=np.stack([x1,np.cross(n1,x1),n1],1); R=slp(R0,R1,k**1.4); o=Vv(.40,-.42,.885)*(1-k)+Vv(.92,-.30,.2)*k
        bas=min((o+R@Vv(x,y,-.10 if y else -.012))[2] for x,y in _CP); o[2]+=(.012-bas)*(1 if k>.05 else 0)+.035*sin(pi*np.clip((t-.58)/.16,0,1))*(t>.58); C.doigts(D,'l',(26,32,20)); p['ecu']=(tuple(o),tuple(R[:,2]),tuple(R[:,0])); p['montre']=('epee','pavois')
        w=1-lisse_(t,.10,.36)   # la main garde la poignée au début de la chute, puis lâche
        if w>0:
            L_={n:D[n] for n in D if n.endswith('_l') and n.split('_')[0] in('clavicle','upperarm','lowerarm','hand')}; P=C.place(D,ph); D=dict(D); C.bras(D,P,'l',1,dict(ecu=p['ecu'],epaule=.30,coude_l=(.75,.35,-.75))); [D.__setitem__(n,slp(L_[n],D[n],w)) for n in L_]; w>.5 and C.doigts(D,'l',(58,78,52))
        return p,D,ph
    return h
# ---- le frondeur : G le poing, `s` la direction de la fronde (hauteur, tour), la poche au bout
LF=.60
def fronde(C,p,pierre=1,ouvre=0.):
    p=dict(p); G=np.array(p.pop('G'),float); s=p.pop('s'); s=nz(np.array(s,float)) if len(s)==3 else dir_(*s); L_=p.pop('long_',LF); ax=nz(np.array(p.pop('axe',(0,-.25,1)),float)); p['main_r']=('tient',tuple(G),tuple(ax)); p['rayon']=.012; b=G-ax*.045; e=b+s*L_; v=nz(np.cross(s,Vv(0,0,1)) if abs(s[2])<.97 else Vv(1,0,0)); w=np.cross(v,s)   # v : le travers de la poche
    q={}
    for n,c in(('brin1',1),('brin2',-1)): f=e+v*c*(.058+.05*ouvre)-s*(.004-.10*ouvre*(c<0)); u=f-b; x=nz(np.cross(u,Vv(.1,.2,1))); q[n]=(b,x,nz(np.cross(u,x)),u)
    q['poche']=(e,v,np.cross(-s,v),-s)
    if pierre: q['pierre']=(e-s*.022,v,np.cross(-s,v),-s)
    p['pose_outils']=q; p['montre']=tuple(q); return (p,*C.pose(p))
_F0=dict(bassin=(0,0,-.03),bassin_r=(1,0,-10),dos=(3,0,-4),regard=(4,0,4),pied_l=(.02,-.12,0,10,0),pied_r=(-.04,.10,0,-30,0),G=(-.300,-.14,.93),axe=(0,-.35,1),main_l=('va',Vv(.265,-.030,1.030),(-.55,-.75,-.35),(-.65,.55,-.2),(52,66,44)),coude_l=(1.,.35,-.25),coude_r=(-.55,.6,-.5),epaule=.12)
def garde_fronde(C,t):
    s=sin(2*pi*t); c=cos(2*pi*t); return fronde(C,{**_F0,'bassin':(.012*sin(2*pi*t+.6),0,-.03-.004*s),'bassin_r':(1,.8*s,-10),'dos':(3+1.6*s,-.8*s,-4),'regard':(4+c,0,4+8*sin(2*pi*t+1)),'G':(-.300,-.14,.93+.006*s),'s':(.05*s,-.10*c,-1),'long_':LF})
def marche_fronde(C,t):
    p=marche(C,t,1.30,.85); c=cos(2*pi*(t-.03)); z=p['bassin'][2]; p.pop('main_r'); p.update(G=(-.285,-.12+.13*c,.955+z+.02*abs(c)),axe=(0,-.45,1),s=(-.10,.02-.34*cos(2*pi*(t-.13)),-1),coude_r=(-.45,.7,-.5),epaule=.10); return fronde(C,p)
LACHE=.60; TOURS=1.75
_FT=courbe([(0,{**{k:v for k,v in _F0.items() if k!='main_l'},'lw':(.265,-.10,1.05),'lf':(-.40,-.85,-.30),'ln':(-.7,.3,-.3),'pied_l':(.02,-.27,0,6,0),'pied_r':(-.05,.24,0,-50,8),'bassin':(0,.02,-.07),'bassin_r':(2,0,-26)}),
 (.13,dict(bassin=(0,.05,-.07),bassin_r=(0,0,-40),dos=(-2,0,-10),regard=(2,0,2),G=(-.33,-.05,1.55),axe=(.1,-.1,1),lw=(.17,-.42,1.36),lf=(.0,-1,.10),ln=(-.3,.1,-1),coude_r=(-.9,.35,-.2))),
 (.26,dict(bassin=(0,.06,-.075),bassin_r=(-1,0,-46),dos=(-6,0,-14),regard=(0,0,2),G=(-.27,-.02,1.80),axe=(.05,0,1),lw=(.14,-.52,1.40))),
 (.50,dict(bassin=(0,.04,-.08),bassin_r=(1,0,-44),dos=(-4,0,-10),G=(-.27,-.04,1.81))),
 (.58,dict(bassin=(0,-.05,-.09),bassin_r=(8,0,-14),dos=(9,0,10),regard=(5,0,0),G=(-.22,-.26,1.77),axe=(.05,-.35,1),lw=(.20,-.36,1.28))),
 (.64,dict(bassin=(.01,-.10,-.11),bassin_r=(13,0,2),dos=(19,0,20),G=(-.11,-.52,1.52),axe=(0,-1,.6),lw=(.27,-.14,1.13),lf=(-.1,-.9,-.4))),
 (.74,dict(bassin=(.01,-.10,-.11),dos=(23,0,22),G=(.0,-.48,1.10),axe=(.2,-.9,.7),lw=(.28,-.04,1.05))),
 (.88,dict(bassin=(0,-.02,-.08),bassin_r=(6,0,-16),dos=(12,0,4),regard=(14,0,-4),G=(-.20,-.36,1.13),axe=(0,-.4,1),lw=(.10,-.42,.80),lf=(-.75,-.45,-.45),ln=(-.2,.3,.95)))])
def _fs(t):
    """la fronde : elle pend, s'élève, tourne au-dessus de la tête, se vide en claquant devant, retombe"""
    pend=Vv(0,-.05,-1)
    if t<LACHE: k=lisse_(t,0,.16); a=radians(180-360*TOURS*(1-(max(t,.08)-.08)/(LACHE-.08))**.92); r=Vv(cos(a),sin(a),-.10-.10*sin(a)); return nz(pend*(1-k)+r*k),1,0.
    k=(t-LACHE)/(1-LACHE); a=lisse_(k,0,.20); s=nz(Vv(-1,-.10,-.12)*(1-a)+Vv(.05,-1,.10)*a); b=lisse_(k,.18,.58); s=nz(s*(1-b)+pend*b+Vv(0,.25*sin(pi*b)*0,0)); return s,int(t>.875),float(np.exp(-((k-.22)/.18)**2))
def tirer_fronde(C,t):
    p=_FT(t); s,pi_,o=_fs(t); w,f,n=(p.pop(k) for k in('lw','lf','ln')); p['main_l']=('va',w,f,n,(26,34,22)); return fronde(C,{**p,'s':tuple(s)},pi_,o)
def touche_fronde(C,t,f=courbe([(0,{k:v for k,v in _F0.items() if k not in('main_l','coude_l')}),(.28,dict(bassin=(.02,.09,-.08),bassin_r=(-8,4,2),dos=(-14,6,10),regard=(-8,8,22),G=(-.40,-.04,1.02))),(.6,dict(bassin=(.01,.05,-.07),bassin_r=(5,1,-6),dos=(12,2,2),regard=(14,2,8),G=(-.32,-.16,.93))),(1,{k:v for k,v in _F0.items() if k not in('main_l','coude_l')})],False)):
    k=float(np.exp(-((t-.32)/.2)**2)); return fronde(C,{**f(t),'s':(-.45*k,.5*k,-1),'main_l':('pend',14+16*k,8+26*k,28+44*k)})
def _fronde_tombe(C,t,D,ph,g,h,n,prise):
    k=lisse_(t,.10,.55); b=np.array(g)*(1-k)+Vv(-.62,-.30,.022)*k; b[2]=max(b[2],.022); s=nz(Vv(0,-.1,-1)*(1-k)+Vv(-.35,-.92,0)*k); e=b+s*LF*(1-.12*k); e[2]=max(e[2],.030); v=nz(np.cross(s,Vv(0,0,1)) if abs(s[2])<.97 else Vv(1,0,0)); q={}
    for m,c in(('brin1',1),('brin2',-1)): u=e+v*c*(.058+.05*k)-b; x=nz(np.cross(u,Vv(.1,.2,1))); q[m]=(b,x,nz(np.cross(u,x)),u)
    z=nz(-s*(1-k)+Vv(0,0,1)*k); x=nz(v-z*(v@z)); q['poche']=(e,x,np.cross(z,x),z); r=lisse_(t,.25,.85); q['pierre']=(e*(1-r)+Vv(e[0]-.20,e[1]-.16,.034)*r+Vv(0,0,.022*(1-r)),x,np.cross(z,x),z); return dict(pose_outils=q,montre=tuple(q)),D,ph
# ---- le sapeur : la pioche sur l'épaule, puis à deux mains
_S0=dict(bassin=(0,.01,-.035),bassin_r=(2,0,-8),dos=(4,0,-2),regard=(5,0,4),pied_l=(.05,-.08,0,14,0),pied_r=(-.06,.08,0,-24,0),coude_r=(-.55,.35,-.75),epaule=.14)
def epaulee(C,D,ph):
    """l'arme posée sur l'épaule (epaule.py), dans la pose D : elle est tenue par le buste, elle ne le traverse donc à aucun instant"""
    e=C.epaulee; R=D['spine_03']; g=C.place(D,ph)['spine_03']+R@Vv(*e['g']); d=nz(R@Vv(*e['d'])); return g-d*e['prise'],d,R@Vv(*e['x'])
def _pic(C,p,main,a,prise=.20,**k):
    p=dict(p); e=getattr(C,'epaulee',None); d=dir_(*a); o,x=np.array(main,float)-d*prise,None
    if e: o,d,x=epaulee(C,*C.pose({**p,**k})); prise=e['prise']; p['coude_r']=e.get('coude',(-.62,-.10,-.75)); p['tranchant']=tuple(x)
    p.update(outil=(tuple(o),tuple(d)),prise_r=prise,rayon=.021,montre=('pic',),**k); p.setdefault('tranchant',(0,.7,.7)); return (p,*C.pose(p))
def garde_pic(C,t):
    s=sin(2*pi*t); c=cos(2*pi*t); return _pic(C,{**_S0,'bassin':(.012*sin(2*pi*t+.6),.01,-.035-.005*s),'dos':(4+1.8*s,-.8*s,-2),'regard':(5+c,0,4+8*sin(2*pi*t+1))},(-.245,-.255,1.185+.008*s),(41+.8*s,186),main_l=('va',Vv(.300,-.060,1.045+.004*s),(-.60,-.74,-.30),(-.62,.62,-.2),(60,76,52)),coude_l=(1.,.35,-.25))
def marche_pic(C,t):
    p=marche(C,t,1.34,.8); c=cos(2*pi*t); s2=sin(4*pi*t); z=p['bassin'][2]; p.pop('main_r'); p.update(epaule=.14,coude_r=(-.55,.35,-.75)); return _pic(C,p,(-.240,-.250+.012*c,1.200+z+.010*s2),(41+1.6*s2,187-3*c))
_SA=dict(regard=(12,0,2),pied_l=(.08,-.26,0,14,0),pied_r=(-.10,.20,0,-36,6),prise_l=.06)
COUP_PIC=[(0,dict(bassin=(0,.02,-.07),bassin_r=(3,0,-16),dos=(5,0,-12),outil_p=(-.02,-.40,1.16),outil_a=(34,-150),prise_r=.34,tranchant=(-.2,-.6,.7))),
 (.24,dict(bassin=(-.02,.06,-.05),bassin_r=(-4,0,-26),dos=(-10,0,-24),outil_p=(-.08,-.24,1.52),outil_a=(52,-164),prise_r=.40,tranchant=(-.1,-.8,.6))),
 (.33,dict(bassin=(0,-.02,-.07),bassin_r=(3,0,-8),dos=(6,0,-6),outil_p=(-.04,-.36,1.52),outil_a=(74,-24),prise_r=.32,tranchant=(.1,-1,-.2))),
 (.42,dict(bassin=(.02,-.10,-.14),bassin_r=(14,0,6),dos=(27,0,8),outil_p=(.02,-.50,.98),outil_a=(6,-4),prise_r=.22,tranchant=(.1,-.3,-1))),
 (.54,dict(bassin=(.02,-.105,-.15),bassin_r=(15,0,6),dos=(29,0,9),outil_p=(.02,-.50,.95),outil_a=(1,-4))),
 (.72,dict(bassin=(.01,-.03,-.10),bassin_r=(7,0,-4),dos=(14,0,-2),outil_p=(.02,-.44,1.04),outil_a=(40,-34),prise_r=.28,tranchant=(.3,-.8,-.5))),
 (.88,dict(bassin=(0,.01,-.075),bassin_r=(3,0,-13),dos=(5,0,-10),outil_p=(-.01,-.40,1.16),outil_a=(54,-118),prise_r=.33,tranchant=(.0,-.8,.4)))]
def coup_pic(C,t,f=courbe([(a,{**_SA,**p}) for a,p in COUP_PIC])):
    p=f(t); a,b=(np.array(q,float) for q in (getattr(C,'epaulee',None) or {}).get('leve',((0,0),(0,0)))); h,e=a*(1-lisse_(t,.06,.24))+b*lisse_(t,.72,.82)+(a-b)*lisse_(t,.93,1.)      # grosses épaulières, cornes : l'arme part et revient plus haut, plus loin du corps
    p['outil_p']=tuple(np.array(p['outil_p'],float)+h*Vv(-.35,-.30,.90)); p['outil_a']=(p['outil_a'][0]+e,p['outil_a'][1])
    p=manche(p); p.update(montre=('pic',),rayon=.021); return (p,*C.pose(p))
def touche_pic(C,t,f=courbe([(0,{**_S0,'main':(-.245,-.255,1.185),'a':(41.,186.)}),(.28,dict(bassin=(.02,.10,-.09),bassin_r=(-9,4,2),dos=(-15,6,8),regard=(-9,8,20),main=(-.30,-.20,1.20),a=(52.,206.))),(.6,dict(bassin=(.01,.05,-.08),bassin_r=(5,1,-6),dos=(12,2,0),regard=(14,2,8),main=(-.25,-.26,1.12),a=(43.,190.))),(1,{**_S0,'main':(-.245,-.255,1.185),'a':(41.,186.)})],False)):
    p=f(t); k=float(np.exp(-((t-.32)/.2)**2)); return _pic(C,p,p.pop('main'),p.pop('a'),main_l=('pend',18+16*k,8+26*k,28+44*k))
def _pic_tombe(C,t,D,ph,g,h,n,prise):
    """la pioche glisse de l'épaule, s'écarte du corps et tombe à sa droite, le fer à plat"""
    k=lisse_(t,.08,.56); d0=dir_(41,186); o0,x0=Vv(-.245,-.255,1.185)-d0*.2,Vv(0,.7,.7)
    if getattr(C,'epaulee',None): o0,d0,x0=epaulee(C,D,ph)
    d1=nz(Vv(-.62,-.78,0)); m=nz(np.cross(d0,Vv(1,0,.2))); R0=np.stack([nz(np.cross(d0,Vv(1,0,0))),d0],1); b=lisse_(t,.05,.35); d=nz(nz(d0*(1-b)+Vv(-.95,.05,.75)*b)*(1-k)+d1*k); o=o0*(1-k)+Vv(-.46,-.02,.035)*k+(Vv(-.34,-.12,0)*sin(pi*k**.6)+Vv(-.14,0,0)*k if getattr(C,'epaulee',None) else 0); o[2]=max(o[2],.035-min(0,d[2])*.9)+.05*sin(pi*np.clip((t-.56)/.16,0,1))*(t>.56); return dict(montre=('pic',),outil=(tuple(o),tuple(d)),tranchant=tuple(x0*(1-k)+Vv(-.78,.62,.0)*k)),D,ph
# ---- le trident : les gestes de la lance, plus ramassés
def _tri(r): r[0]['montre']=('trident',); return r
def garde_trident(C,t):
    s=sin(2*pi*t); c=cos(2*pi*t); return _tri(lance(C,dict(bassin=(.012*sin(2*pi*t+.6),.02,-.085-.007*s),bassin_r=(10,.8*s,-12),dos=(15+2.4*s,-.8*s,-4),regard=(1+1.6*c,0,6*sin(2*pi*t+1)),pied_l=(.07,-.15,0,20,0),pied_r=(-.07,.14,0,-34,0),main=(-.42,-.25,1.10+.004*s),hampe=(86,-30),prise_r=1.10,main_l=('va',Vv(.36,-.24,.90+.010*s),(.05,-.80,-.60),(-.9,.1,-.4),(20+6*s,32+8*s,24)),coude_l=(.95,.45,-.35),epaule=.16)))
def marche_trident(C,t):
    p=marche(C,t,1.32,.95); c=cos(2*pi*t); s2=sin(4*pi*t); z=p['bassin'][2]-.030; p['bassin']=(p['bassin'][0],0,z); p['dos']=(12,p['dos'][1],p['dos'][2]); p['bassin_r']=(7,p['bassin_r'][1],p['bassin_r'][2]); p['regard']=(4,0,p['regard'][2]); p.update(main=(-.33,-.27+.060*c,1.12+z+.012*s2),hampe=(70-4*c,2),prise_r=.96,epaule=.14); p.pop('main_r'); p['doigts_l']=(20,30,22); return _tri(lance(C,p))
ESTOC_T=[(0,dict(bassin=(0,.03,-.12),bassin_r=(8,0,-34),dos=(12,0,-10),main=(-.25,.02,1.02),hampe=(9,4),prise_r=.92,prise_l=1.42)),
 (.24,dict(bassin=(0,.11,-.14),bassin_r=(5,0,-46),dos=(6,0,-20),main=(-.29,.24,1.12),hampe=(6,3),prise_r=.92,prise_l=1.47)),
 (.40,dict(bassin=(0,-.13,-.19),bassin_r=(16,0,-4),dos=(24,0,8),main=(-.13,-.47,1.16),hampe=(4,2),prise_r=.92,prise_l=1.18)),
 (.52,dict(bassin=(0,-.145,-.20),bassin_r=(17,0,-2),dos=(26,0,10),main=(-.12,-.50,1.17),hampe=(7,2),prise_r=.92,prise_l=1.16)),
 (.78,dict(bassin=(0,.0,-.14),bassin_r=(10,0,-26),dos=(15,0,-6),main=(-.23,-.06,1.04),hampe=(8,4),prise_r=.92,prise_l=1.34))]
def estoc_trident(C,t,f=courbe([(a,{**APLOMB,'regard':(6,0,0),'pied_l':(.03,-.34,0,6,0),'pied_r':(-.06,.28,0,-52,10),'tranchant':(1,0,.15),**p}) for a,p in ESTOC_T])): return _tri(lance(C,f(t)))
_GT=dict(main=(-.41,-.25,1.10),hampe=(85,-20),prise_r=1.10)
def touche_trident(C,t,arme='trident',f=courbe([(0,{**APLOMB,**_GT,'bassin':(0,.02,-.08),'bassin_r':(8,0,-10),'dos':(12,0,-3),'pied_l':(.06,-.14,0,18,0),'pied_r':(-.06,.13,0,-32,0)}),(.28,dict(bassin=(.02,.11,-.13),bassin_r=(-7,3,0),dos=(-13,5,8),regard=(-9,6,20),main=(-.46,-.12,1.08),hampe=(72,-60))),(.6,dict(bassin=(.01,.06,-.11),bassin_r=(9,1,-8),dos=(16,2,0),regard=(14,2,8),main=(-.41,-.23,1.06),hampe=(82,-26))),(1,{**APLOMB,**_GT,'bassin':(0,.02,-.08),'bassin_r':(8,0,-10),'dos':(12,0,-3),'pied_l':(.06,-.14,0,18,0),'pied_r':(-.06,.13,0,-32,0)})],False)):
    k=float(np.exp(-((t-.32)/.2)**2)); return _tri(lance(C,{**f(t),'main_l':('pend',18+18*k,10+26*k,30+44*k),'epaule':.14}))
def _trident_tombe(C,t,D,ph,g,h,n,prise): p,D,ph=_lance_tombee(C,t,D,ph,g,h,n,prise); p['montre']=('trident',); a=lisse_(t,.1,.5); d=np.array(p['outil'][1]); lat=nz(np.cross(d,Vv(0,0,1))) if abs(d[2])<.995 else Vv(1,0,0); p['tranchant']=tuple(lat); return p,D,ph
# ---- la prêtresse : plus petite ; h : sa taille par rapport aux soldats
H_=.94
def baton(C,p): return _tri(lance(C,p))
_R0=dict(bassin=(0,0,-.010),bassin_r=(0,0,-6),dos=(1,0,-2),regard=(4,0,3),pied_l=(.045,-.05,0,8,0),pied_r=(-.030,.05,0,-14,0),main=(-.315,-.215,1.10),hampe=(87.5,20),prise_r=1.10,coude_r=(-.45,.35,-.8),epaule=.10)
def garde_baton(C,t):
    """le bâton planté, l'autre main posée sur le cœur"""
    s=sin(2*pi*t); c=cos(2*pi*t); return baton(C,{**_R0,'bassin':(.012*sin(2*pi*t+.6),0,-.010-.003*s),'bassin_r':(0,1.*s,-6),'dos':(1+1.4*s,-1.*s,-2),'regard':(4+1.2*c,2*s,3+5*sin(2*pi*t+1)),'main':(-.315,-.215,1.10+.003*s),'main_l':('va',Vv(.150,-.190,1.070+.005*s),(-.86,-.10,.42),(-.12,.98,-.12),(16,22,14)),'coude_l':(.85,.25,-.55)})
def marche_baton(C,t):
    p=marche(C,t,1.02,.60,ampl=.72); c=cos(2*pi*t); s2=sin(4*pi*t); z=p['bassin'][2]*.8+.004; p['bassin']=(p['bassin'][0]*1.1,0,z); p['dos']=(2,p['dos'][1],p['dos'][2]); p['bassin_r']=(1,p['bassin_r'][1]*1.2,p['bassin_r'][2]); p.update(main=(-.285,-.235+.040*c,1.045+z+.008*s2),hampe=(82-2.5*c,6),prise_r=.93,epaule=.10,coude_r=(-.45,.35,-.8)); p.pop('main_r'); return baton(C,p)
_SO=courbe([(0,{**_R0,'lw':(.150,-.190,1.070),'lf':(-.86,-.10,.42),'ln':(-.12,.98,-.12),'coude_l':(.85,.25,-.55)}),
 (.22,dict(bassin=(0,.02,-.030),bassin_r=(3,0,-8),dos=(8,0,-2),regard=(12,0,2),main=(-.255,-.270,1.07),hampe=(84,10),prise_r=1.02,lw=(.115,-.260,1.10),lf=(-.45,-.45,.75),ln=(-.3,.2,.9))),
 (.46,dict(bassin=(0,-.02,.0),bassin_r=(-3,0,0),dos=(-8,0,0),regard=(-13,0,0),main=(-.330,-.265,1.555),hampe=(88,-20),prise_r=.95,lw=(.335,-.270,1.545),lf=(.25,-.25,.95),ln=(-.45,-.75,.35),coude_r=(-.8,.2,-.5),coude_l=(.8,.2,-.5))),
 (.62,dict(bassin=(0,-.03,.0),dos=(-7,0,0),regard=(-9,0,0),main=(-.335,-.285,1.570),lw=(.330,-.330,1.530),lf=(.20,-.45,.85),ln=(-.35,-.85,.1))),
 (.78,dict(bassin=(0,-.03,-.020),bassin_r=(4,0,-4),dos=(6,0,-2),regard=(6,0,0),main=(-.315,-.260,1.24),hampe=(86,0),prise_r=1.02,lw=(.185,-.500,1.190),lf=(-.05,-1,.05),ln=(.05,.05,1),coude_l=(.7,.4,-.6)))])
def soigner(C,t):
    """elle lève son bâton et sa main vers le ciel, puis tend la paume"""
    p=_SO(t); w,f,n=(p.pop(k) for k in('lw','lf','ln')); p['main_l']=('va',w,f,n,(12,16,10)); p['tranchant']=(1,0,0); return baton(C,p)
def touche_baton(C,t,f=courbe([(0,_R0),(.28,dict(bassin=(.02,.08,-.05),bassin_r=(-8,3,2),dos=(-13,5,8),regard=(-9,7,20),main=(-.37,-.11,1.06),hampe=(74,-60))),(.6,dict(bassin=(.01,.04,-.04),bassin_r=(5,1,-4),dos=(11,2,0),regard=(13,2,8),main=(-.32,-.20,1.05),hampe=(82,-20))),(1,_R0)],False)):
    k=float(np.exp(-((t-.32)/.2)**2)); return baton(C,{**f(t),'main_l':('va',Vv(.24+.06*k,-.20-.12*k,1.02+.20*k),(-.3,-.55,.65),(-.6,.2,-.3),(26,34,22))})
_G=lambda ma,re,at,to,mo:{'marche':dict(n=16,duree=1.0,**ma),'repos':dict(n=12,duree=2.6,f=re),'attaque':at,'touche':dict(n=5,duree=.4,f=to,boucle=False),'mort':dict(n=13,duree=1.2,f=mo,boucle=False)}
gestes_pavois_large=lambda:_G(dict(f=marche_pavois,foulee=1.16),garde_pavois,dict(n=12,duree=.95,f=coup_pavois_large,lacher=.44,garde=True),touche_pavois,_pavois_tombe())
TROUPES.update({
 'pavoisier':dict(corps='pavoisier_a',echelle=1.02,gestes=_G(dict(f=marche_pavois,foulee=1.16),garde_pavois,dict(n=12,duree=.95,f=coup_pavois,lacher=.44,garde=True),touche_pavois,_pavois_tombe())),
 'frondeur':dict(corps='frondeur_a',gestes=_G(dict(f=marche_fronde,foulee=1.30),garde_fronde,dict(n=22,duree=1.45,f=tirer_fronde,lacher=round(1.45*LACHE,2)),touche_fronde,mourir_long(_fronde_tombe,'r',0.,.3))),
 'sapeur':dict(corps='sapeur_a',gestes=_G(dict(f=marche_pic,foulee=1.34),garde_pic,dict(n=14,duree=1.15,f=coup_pic,lacher=.48,garde=True),touche_pic,mourir_long(_pic_tombe,'r',.2,.8))),
 'triton':dict(corps='triton_a',echelle=1.05,gestes=_G(dict(f=marche_trident,foulee=1.32),garde_trident,dict(n=12,duree=1.0,f=estoc_trident,lacher=.42,garde=True),touche_trident,mourir_long(_trident_tombe,'r',1.0))),
 'pretresse':dict(corps='pretresse_a',gestes=_G(dict(f=marche_baton,foulee=1.02),garde_baton,dict(n=16,duree=1.5,f=soigner,lacher=.75),touche_baton,mourir_long(_trident_tombe,'r',1.0)))})
