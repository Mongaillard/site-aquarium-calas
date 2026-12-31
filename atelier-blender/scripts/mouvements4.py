# mouvements4.py : l'arbalétrier. Il épaule, tire, encaisse le recul, met le pied à l'étrier, tend la corde à deux mains, pose un carreau.
from mouvements3 import *
ARMEE,DETENDUE,BOUT=.030,.215,.484
# La tenue d'un fusil, relevée sur des photos de tireurs debout : la crosse au creux de l'épaule haussée, la joue dessus, l'œil dans l'axe ; le coude droit sort sur le côté, à mi-hauteur ; la main gauche porte le fût par-dessous, son coude sous l'arme.
CROSSE,CHUTE=.330,.062      # de la main de tir au talon de la crosse, et de combien ce talon est plus bas que l'axe
PENTE,BIAIS=16.,46.         # la poignée plonge vers la crosse ; le fût passe en travers de la paume
def epaule_(C,p,d,h,y,lc,ch_,joue,mo,ou):
    """la place de l'arme quand elle est à l'épaule ; joue 1 : la tête descend sur la crosse, l'œil dans l'axe (rend aussi le cou)"""
    D,ph=C.pose({k:p[k] for k in('bassin','bassin_r','dos','regard','hausse_r') if k in p}); P=C.place(D,ph); o=P['upperarm_r']+D['spine_03']@Vv(*ou)+d*lc+h*ch_+Vv(0,0,mo); cou=None
    if joue>0:
        G=euler(p['regard']); k=np.linalg.norm(C.B['head'][1]-C.B['head'][0])/.172; oe=G@(Vv(-.032,-.085,.048)*k); N=P['neck_01']; v0=P['head']-N; L=np.linalg.norm(v0); u=Vv(0,0,1); av=nz(d*[1,1,0]); lat=nz(np.cross(av,u))      # vers sa droite
        x=float(np.clip((o-oe-N)@lat,-.2*L,.95*L)); f=min(.40*L,max(0,L*L-x*x)**.5*.8); v=lat*x+av*f+u*max(.05*L,max(0,L*L-x*x-f*f)**.5); cou=(*nz(v),joue); e=N+v+oe; o=o+u*float(np.clip((e-o)@h-.045*k,-.02,.055))*joue
    return o,cou
def arbalete(C,p,carreau=1):
    """crosse 1 : elle est calée dans le creux de l'épaule, la main de tir se place d'elle-même devant, sur la détente ; 0 : l'arme est tenue par G, la main de tir ; joue 1 : épaulé pour viser ; vise : (hauteur, azimut) ; penche ; bande 0..1 ; carreau : 0 aucun, 1 sur le fût, 2 dans la main droite.
    Chaque main : `tient_x` 1 sur l'arme, 0 à sa place libre (w, f, n) ; `corde` 1 : les deux mains sur la corde ; `etrier` 1 : le pied droit dans l'étrier"""
    p=dict(p); d=dir_(*p.pop('vise')); h=np.array(p.pop('haut'),float); h=nz(h-d*(h@d)); h=autour(d,p.pop('penche'))@h; y=np.cross(d,h); o=np.array(p.pop('G'),float); kc=p.pop('crosse',0.); mo=p.pop('haut_crosse',0.); kj=p.pop('joue',0.); lc=p.pop('long_crosse',CROSSE); cr=p.pop('chute',CHUTE); ou=p.pop('creux',(.068,-.092,-.005))
    if kc>0:
        o1,cou=epaule_(C,p,d,h,y,lc,cr,kj,mo,ou); o=o*(1-kc)+o1*kc
        if cou: p['cou']=cou
    b=p.pop('bande'); K=p.pop('corde'); L_=C.main['r']['L']; e=p.pop('etrier'); recs={'r':0.,'l':p.pop('avance')}
    prises={'r':(o-h*.004,nz(d*cos(radians(PENTE*kc))+h*sin(radians(PENTE*kc))),12+(BIAIS-12)*kc,(nz(-y*.62+h*.78),kc)),'l':(o+d*recs['l'],d,12+(BIAIS-12)*kc,(nz(h*.90-y*.40),kc))}      # où, l'axe, en travers de la paume, où elle regarde
    if e>0:
        s=o+d*(BOUT-.030); q=p['pied_r']; a=C.B['ball_r'][0]; but=(s[0]-a[0],s[1]-a[1]-.010,.014,-4,0); p['pied_r']=tuple(u*(1-e)+v*e+(.10*sin(pi*e) if i==2 else 0) for i,(u,v) in enumerate(zip(q,but)))
    for c,sg in(('r',-1),('l',1)):
        k=p.pop('tient_'+c); w,f,n=(np.array(p.pop(q+c),float) for q in('w','f','n')); fer=p.pop('ferme_'+c); f,n=nz(f),nz(n); g,ax,bi,pa=prises[c]; p['biais_'+c],p['paume_'+c]=bi,pa
        if k>.999 and K<.001: p['main_'+c]=('tient',g,ax); continue
        R,w1=C.saisie(c,g,ax,nz(g-w+Vv(0,-.05,0)),.024,bi,pa); m=C.main[c]; w=w*(1-k)+w1*k; f=nz(f*(1-k)+R@m['f']*k); n=nz(n*(1-k)+R@m['n']*k); fer=fer*(1-k)+56*k
        if K>0: s=o+d*(DETENDUE+(ARMEE-DETENDUE)*b)+h*.027+y*(-sg)*.070; fc=nz(d*.92+h*.25); nc=nz(-h*.9+d*.2); nc=nz(nc-fc*(nc@fc)); w=w*(1-K)+(s-fc*L_*1.02-nc*.022)*K; f=nz(f*(1-K)+fc*K); n=nz(n*(1-K)+nc*K); fer=fer*(1-K)+66*K
        p['main_'+c]=('va',w,f,n,(fer,fer*1.2,fer*.8))
    p['outil']=(tuple(o),tuple(d)); p['rayon']=.024; q={'arbalete':(o,h,y,d),'arc':(o,h,y,d)}; r=C.pose(p)
    if carreau==1: q['carreau']=(o+d*(ARMEE+.012)+h*.040,h,y,d)
    elif carreau==2: P=C.place(*r); H=r[0]['hand_r']; m=C.main['r']; g=P['hand_r']+H@(m['f']*L_*1.05+m['n']*.030); k=p.get('range',0); dd=nz(nz(H@m['f'])*-(1-k)+d*k); x=nz(np.cross(dd,Vv(1,.1,.2))); q['carreau']=(g-dd*(.20*(1-k)+.12*k),x,np.cross(dd,x),dd)
    p['pose_outils']=q; p['bande']=b; p['montre']=tuple(q); return (p,*r)
_B0=dict(wr=(-.34,-.02,1.02),fr=(.18,-.42,-.95),nr=(1,.1,0),wl=(.30,-.10,.99),fl=(-.18,-.42,-.95),nl=(-1,.1,0),haut=(0,0,1),corde=0.,etrier=0.,range=0.,bassin=(0,.01,-.035),bassin_r=(2,0,-22),dos=(5,0,-6),regard=(6,0,3),pied_l=(-.02,-.15,0,-6,0),pied_r=(.0,.14,0,-50,0),G=(-.130,-.230,1.115),crosse=1.,haut_crosse=0.,joue=0.,hausse_r=(4.,3.),vise=(-26,18),penche=0.,bande=1.,avance=.200,coude_r=(-.80,.10,-.60),coude_l=(.45,-.05,-.90),epaule=.10,tient_r=1.,tient_l=1.,ferme_r=30.,ferme_l=30.)
TIR_A=[(0,{}),
 (.06,dict(bassin=(0,.0,-.04),bassin_r=(1,0,-32),dos=(5,0,-10),vise=(-14,7),regard=(6,-5,2),joue=.35,hausse_r=(8.,3.),coude_r=(-.62,-.45,-.62),coude_l=(.20,.0,-1.))),
 (.12,dict(bassin=(0,-.012,-.055),bassin_r=(3,0,-40),dos=(9,0,-12),regard=(9,-17,-2),vise=(1.5,1.5),joue=1.,hausse_r=(16.,4.),coude_r=(-.49,-.63,-.60),coude_l=(.10,.05,-1.))),
 (.225,dict(vise=(1.5,1.))),
 (.240,dict(bande=0.,vise=(5,1.),dos=(3,0,-15),bassin=(0,.008,-.052))),
 (.285,dict(vise=(1.5,1.5),dos=(9,0,-12),bassin=(0,-.010,-.055))),
 (.36,dict(bassin=(0,.0,-.045),bassin_r=(6,0,-22),dos=(14,0,-4),regard=(22,0,0),crosse=0.,haut_crosse=0.,joue=0.,hausse_r=(0.,0.),haut=(0,-.3,1),G=(-.10,-.380,1.06),vise=(-40,6),coude_r=(-.75,.55,-.35),coude_l=(.60,.25,-.75))),
 (.45,dict(bassin=(.03,.06,-.16),bassin_r=(24,0,-6),dos=(34,0,0),regard=(46,0,0),pied_l=(.03,.06,0,10,0),haut=(0,-1,.1),G=(-.075,-.340,.500),vise=(-84,0),etrier=1.,tient_l=1.,avance=.12))]
TIR_A+=[(.51,dict(bassin=(.03,.09,-.27),bassin_r=(34,0,-4),dos=(46,0,0),regard=(56,0,0),G=(-.075,-.340,.486),corde=1.,coude_r=(-.8,.75,.15),coude_l=(.8,.75,.15))),
 (.55,dict(bassin=(.03,.09,-.26),bande=.06)),
 (.645,dict(bassin=(.03,.09,-.12),bassin_r=(24,0,-4),dos=(32,0,0),regard=(44,0,0),bande=1.,corde=1.)),
 (.68,dict(corde=0.,tient_r=1.,tient_l=1.,avance=.20,etrier=1.,bassin=(.02,.06,-.09),bassin_r=(16,0,-10),dos=(22,0,-2),regard=(36,0,0),coude_r=(-.75,.55,-.35),coude_l=(.65,.3,-.7))),
 (.76,dict(bassin=(0,.02,-.04),bassin_r=(6,0,-24),dos=(10,0,-6),regard=(22,0,-8),pied_l=(.0,-.10,0,-2,0),pied_r=(.0,.12,0,-40,0),haut=(0,-.2,1),G=(-.105,-.250,1.06),vise=(-22,22),etrier=0.,tient_r=.15,avance=.10,wr=(-.330,-.070,1.215),fr=(.12,.10,-1),nr=(.9,.2,0))),
 (.80,dict(tient_r=0.,wr=(-.325,-.045,1.175),ferme_r=52.,regard=(24,0,-20))),
 (.845,dict(wr=(-.330,-.16,1.33),fr=(.35,-.6,-.65),nr=(.6,.6,-.2),range=.35,regard=(22,0,0))),
 (.90,dict(wr=(-.155,-.285,1.245),fr=(.45,-.80,-.45),nr=(.35,-.1,-.95),range=1.,ferme_r=46.,regard=(26,0,6))),
 (.95,dict(crosse=.6,hausse_r=(1.,2.),tient_r=.85,avance=.20,range=1.,ferme_r=30.,bassin_r=(3,0,-27),dos=(6,0,-6),regard=(10,0,4)))]
_tira=courbe([(a,{**_B0,**p}) if a==0 else (a,p) for a,p in TIR_A])
def tirer_arbalete(C,t): return arbalete(C,_tira(t),1 if t<.232 or t>.905 else 2 if t>.795 else 0)
def garde_arbalete(C,t):
    s=sin(2*pi*t); c=cos(2*pi*t); q=dict(_B0); q.update(bassin=(.010*sin(2*pi*t+.6),.01,-.035-.004*s),bassin_r=(2,.6*s,-22),dos=(5+1.6*s,0,-6),regard=(6+c,0,3+9*sin(2*pi*t+1)),vise=(-26+.8*s,18)); return arbalete(C,q)
def marche_arbalete(C,t):
    """la crosse reste à l'épaule, l'arc baissé vers la gauche, les deux avant-bras devant soi"""
    p=marche(C,t,1.28,.55); c=cos(2*pi*t); s2=sin(4*pi*t); [p.pop(k) for k in('main_l','main_r')]; a,b_,e=p.get('bassin_r',(0,0,0)); q={**_B0,**p}; q.update(bassin_r=(a,b_,e-14),dos=tuple(np.array(p.get('dos',(0,0,0)),float)+(3,0,-8)),vise=(-28+1.5*s2,24-3*c)); return arbalete(C,q)
def touche_arbalete(C,t,f=courbe([(0,{**_B0}),(.28,dict(bassin=(.02,.09,-.09),bassin_r=(-8,4,-22),dos=(-15,6,2),regard=(-9,8,20),vise=(-8,24))),(.6,dict(bassin=(.01,.05,-.08),bassin_r=(5,1,-28),dos=(12,2,-4),regard=(14,2,8),vise=(-38,18))),(1,{**_B0})],False)): return arbalete(C,f(t))
def _arbalete_tombe(C,t,D,ph,g,h,n,prise):
    k=lisse_(t,.16,.58); d=nz(h*(1-k)+Vv(-.55,-.80,.015)*k); x=nz(Vv(0,-.3,1)*(1-k)+Vv(.12,0,1)*k); x=nz(x-d*(x@d)); o=np.array(g)*(1-k)+Vv(-.62,-.46,.036)*k+Vv(0,0,.05*sin(pi*np.clip((t-.58)/.14,0,1))*(t>.58)); o[2]=max(o[2],.036); y=np.cross(d,x); return dict(pose_outils={a:(o,x,y,d) for a in('arbalete','arc')},bande=1.,montre=('arbalete','arc')),D,ph
TROUPES['arbaletrier']=dict(corps='arbaletrier_a',gestes={'marche':dict(n=16,duree=1.0,f=marche_arbalete,foulee=1.28),'repos':dict(n=12,duree=2.6,f=garde_arbalete),'attaque':dict(n=28,duree=2.70,f=tirer_arbalete,lacher=.63),'touche':dict(n=5,duree=.4,f=touche_arbalete,boucle=False),'mort':dict(n=13,duree=1.2,f=mourir_long(_arbalete_tombe,'r',0.,.4),boucle=False)})
