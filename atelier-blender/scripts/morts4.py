# morts4.py : ceux qui commandent aux morts — le nécromancien au bâton de crâne, le spectre à la faux.
from morts3 import *; from boreens import corps_nor,_joint,_devant,_tour; from boreens2 import houppelande; from mages2 import robe_longue; from mages import manches_larges; import boreens_poils as BP,visages; from morts import MEMBRES
NOIR=(.0085,.0075,.0080)
def flamme_(X,p,h,n=7,graine=1,mat=None,r0=.5):
    """un feu follet : des langues molles qui montent en se tordant, sans bord"""
    R=np.random.default_rng(graine); O=[]; p=np.array(p,float)
    for i in range(n):
        a=2*pi*i/n+R.uniform(-.4,.4); k=R.uniform(.55,1.) if i else 1.15; d=h*.20*r0*(i>0); q=[tuple(p+P3(cos(a)*d*(1+.5*t)+sin(t*5+a*2)*h*.055*t,sin(a)*d*(1+.5*t)+cos(t*4+a)*h*.045*t,-h*.10+h*k*t)) for t in np.linspace(0,1,12)]; O.append(tube('flamme',q,lambda u,k=k:h*.150*k*(max(0,sin(pi*min(1,u*1.15+.10)))**.9)*(1-u)**.55+.0004,mat or X.feu_v,res=4))
    return O
def baton_crane(X,l=1.98):
    """le bâton : deux racines tordues l'une sur l'autre, qui s'ouvrent en griffes sous un crâne où brûle le feu des morts ; 0 au talon"""
    O=[]; z1=l-.30
    for k in range(2): O.append(tube('racine',[(cos(z*7.5+k*pi)*(.0150+.0040*sin(z*6+k)),sin(z*7.5+k*pi)*(.0150+.0040*sin(z*6+k)),z) for z in np.linspace(.02,z1,90)],lambda u,k=k:.0145+.0022*sin(u*37+k*2)+.0014*sin(u*83)+.004*max(0,u-.85)/.15,X.racine,res=3))
    O.append(tube('ame',[(0,0,.0),(0,0,z1)],.0125,X.racine,res=2))
    for a,h,r in((.5,.17,.050),(2.2,.20,.056),(3.7,.18,.052),(5.3,.21,.058)): O.append(tube('griffe',[(cos(a+t*.8)*(.012+r*sin(pi*min(1,t*.62))**.9),sin(a+t*.8)*(.012+r*sin(pi*min(1,t*.62))**.9),z1-.035+h*t) for t in np.linspace(0,1,16)],lambda u:.0135*(1-u)**.6+.0015+.0012*sin(u*30),X.racine,res=3))
    for z0,n in((z1-.055,5),(z1*.42,4)): O.append(tube('lien',[(cos(a)*.0310,sin(a)*.0310,z0+a*.0020) for a in np.linspace(0,2*pi*n,20*n)],.0042,X.cuirn,res=1))
    O.append(tube('poignee',[(0,0,z) for z in np.linspace(z1*.55,z1*.70,30)],lambda u:.0275+.0014*sin(u*100),X.cuirn,res=2)); O+=crane_objet(X,(0,-.004,z1+.105),.185,(0,-1,-.10),yeux=1.5); O+=flamme_(X,(0,.045,z1+.120),.30,n=9,r0=1.15)+flamme_(X,(0,-.010,z1+.150),.20,n=5,graine=4,r0=.9)+[boule_('halo',(0,.02,z1+.13),.150,X.halo_b,(1,1,1.1),4)]
    O=[o if o.type=='MESH' else maille(o) for o in O]; return _joint('trident',O)
def matieres_necro(X):
    matieres_morts3(X); X.racine=bois_('racine_m',(.090,.050,.030),.75,.8); X.feu_v=feu_('feu_v'); X.halo_b=halo_('halo_b',f=.05 if FIN else .12,dur=2.4); X.chair=chair('chair_m',(.300,.222,.200))
    X.robe_b=drap_mort('robe_b',l=.070,cote=.066,marge=.050,prof=.070,bande_=.060,trous=.45,graine=21.,effile=.9); X.manche_b=drap_mort('manche_b',l=.052,cote=.0,marge=.036,prof=.075,bande_=.050,trous=.5,graine=23.); X.pan_n=drap_mort('pan_n',galon=False,pan=True,prof=.060,bande_=.050,trous=.2,cote=.010,graine=25.); X.corsb=sale_(feutre_(etoffe('corsb',BLEU_M,1.25,ombre=(.26,.28,.40),ech=10,rug=.96),.7),.5,(.034,.026,.024)); X.equipe+=[X.robe_b,X.manche_b,X.pan_n,X.corsb]
    g=lambda n,c,**k:dechire_(sale_(feutre_(etoffe(n,c,1.3,ombre=(.34,.32,.32),ech=11,rug=.97),.6),.55),**k); X.gris_r=g('gris_r',(.105,.092,.078),prof=.120,bande_=.060,trous=.8,graine=27.,effile=1.1,large=.05); X.gris_m=g('gris_m',(.125,.110,.094),prof=.150,bande_=.045,trous=1.1,graine=29.,effile=1.2,large=.08); X.noirs=poil_('noir_n',NOIR); X.verre=lueur_('verre_v',(.10,.85,.30),.55); X.or_m=metal_('or_m',(.46,.30,.115),.36,.45,patine=(.070,.045,.022),martele=.25,vieux=1.2); return X
def bord_bas(o,m=28):
    """mesure sur une manche ou une robe tournante (m points par tour) la distance au bord du bas"""
    Q=np.array([v.co for v in o.data.vertices]).reshape(-1,m,3); l=np.linalg.norm(np.diff(Q,axis=0),axis=2); lb=np.concatenate([np.cumsum(l[::-1],0)[::-1],np.zeros((1,m))]); c=np.linalg.norm(np.diff(np.concatenate([Q,Q[:,:1]],1),axis=1),axis=2)[-1]; tr=np.r_[0,np.cumsum(c)[:-1]]; lez_(o,np.stack([np.tile(tr,(len(Q),1))+5,lb,np.full(lb.shape,9.)],-1).reshape(-1,3)); return use_lez(o)
def col_dresse(A,X,h=.105):
    """le col raide, dressé derrière la nuque et ouvert devant"""
    p=np.array(A['B']['neck_01'][0],float); G=[]
    for t in np.linspace(0,1,9): G.append([(sin(a)*(.082+.052*t**1.3+.010*t*abs(sin(a*4.5))),p[1]+.004-cos(a)*(.078+.050*t**1.3),p[2]+.020+h*t*(.42+.58*st(abs(a),.75,2.2))-.016*t*abs(sin(a*4.5))**2) for a in [np.sign(b)*(pi-abs(b)) if 0 else b for b in np.linspace(.75,2*pi-.75,49)]])
    o=grille('col_d',G,X.corsb,False); m=o.modifiers.new('e','SOLIDIFY'); m.thickness=.006; O=[maille(o),maille(tube('col_or',[G[i][0] for i in range(9)]+list(G[-1])+[G[i][-1] for i in range(8,-1,-1)],.0042,X.or_m,res=2))]; return [lie(_joint('col_d',O),A['arm'],'spine_03')]
def pendentif(A,X,B):
    dz=A['dz']; w,h=.072,.150; Z=lambda x:1.452+dz-h*(1-(abs(x)/w)**1.6); P_=[(x,devant_(B,x,Z(x),-.12)-.009,Z(x)) for x in np.linspace(-w,w,33)]; c=np.array(P_[16]); O=chaine(P_,X.or_m,.016,.0021)+[poser(revolution('monture',[(.001,-.004),(.026,-.004),(.028,.002),(.022,.007),(.018,.008)],X.or_m,24),M.Translation(V(tuple(c+P3(0,-.006,-.026))))@M.Rotation(pi/2,4,'X')),boule_('pierre',tuple(c+P3(0,-.014,-.026)),.0185,X.verre,(1,.62,1.25),3)]+[tube('ergot',[tuple(c+P3(cos(a)*.024,-.008,-.026+sin(a)*.026)),tuple(c+P3(cos(a)*.040,-.007,-.026+sin(a)*.044))],lambda u:.0040*(1-u)+.0006,X.or_m,res=1) for a in np.radians((-90,-45,225,0,180))]; return [lie(_joint('collier',O),A['arm'],'spine_03')]
def fiole(X):
    return _joint('fiole',[revolution('verre',[(.001,-.105),(.030,-.102),(.036,-.085),(.036,-.050),(.026,-.034),(.013,-.026),(.013,-.012)],X.verre,18),revolution('bouchon',[(.012,-.014),(.015,-.010),(.014,.004),(.001,.006)],X.boisu,12)]+[revolution('cercle',[(r-.001,z-.004),(r+.003,z-.003),(r+.003,z+.003),(r-.001,z+.004)],X.or_m,18) for r,z in((.036,-.088),(.036,-.050),(.013,-.020))]+[tube('lien',[(0,0,.004),(0,.004,.050)],.0040,X.cuirn,res=1)])
def necromancien(X):
    matieres_necro(X); A=corps_nor(X,.62,.30,'mor-necro',tete=1.12); zc,ep=A['mes']['zc'],A['mes']['ep']; O=[peau(A,'peau',lambda C,D:(D['head']+D['neck_01']>.3)|(mains_(D)>.3)|((D['spine_03']>.4)&(C[:,2]>ep-.02)),X.chair)]+bottes_(A,X,.22,X.cuirn)
    zv=ep-.030; co=peau(A,'corsage',lambda C,D:(tors_(D)+D['upperarm_l']+D['upperarm_r']>.40)&(C[:,2]>zc-.10),X.corsb,lambda Q:.016+plis(Q,18,.010,(1,1,.3)),1,.007,[((0,0,ep+.040),(0,-.35,-1))]+[((k*.33,0,1.2),(-k,0,.0)) for k in(1,-1)]+[((0,0,zv),tuple(nzv(P3(k*.13,0,-.075))),(lambda k:lambda q:(q.y<.0)and(q.x*k>=-.001))(k)) for k in(1,-1)],groupes=('helper-tights',)); O.append(co)
    r,G,bas=robe_longue(A,X,X.gris_r,X.or_,zc,.030,18,.048,.20,.014,filet=False); jette(r[1:]); O.append(bord_bas(r[0],108))
    s=X.or_; mg=[o for o in manches_larges(A,X,X.gris_m,X.gris_m,k0=0,evase=.205,n=16) if not o.name.startswith('galon')]; mb=[o for o in manches_larges(A,X,X.manche_b,X.manche_b,k0=0,evase=.150,n=16) if not o.name.startswith('galon')]; O+=[bord_bas(o) for o in mg+mb]; jette([o for o in bpy.data.objects if o.name.startswith('galon-manche')])
    B=appui([co,r[0]]); p=pan_mort(A,X,B,.150,X.pan_n,.086,ec=.022); O.append(p); Bp=B+appui([p]); ho=houppelande(A,X,Bp,X.robe_b,bas=.040,evase=.150,frange=False); O+=[use_lez(o) for o in ho]
    Bh=Bp+appui(ho); O+=ceinture_m(A,X,Bh,d=.052,langues=((-52,.24),(48,.20)))+boucle_crane(A,X,Bh,.062)+[besace_n(A,X,x=-.150,y=-.095,z=-.085,k=.80)[0],au_flanc(A,fiole(X),Bh,-.090,zc-.030,ec=.030),au_flanc(A,fiole(X),Bh,.115,zc-.034,ec=.026)]
    O+=manteau_mort(A,X,cape=False,bas=1.255,pentes=((-.62,-.78),(.62,-.78)),noeud=(.0,1.350))[:1]; Bm=appui([O[-1],co]); O+=[rosace_m(A,X,(k*.088,devant_(Bm,k*.088,1.418+A['dz'],-.12)-.020,1.418+A['dz']),(k*.35,-1,.35),.030,X.or_m) for k in(1,-1)]+pendentif(A,X,Bm)+col_dresse(A,X)
    O+=visage(A,X)+[longs(A,X,X.noirs,long=.255,n=1500 if FIN else 260,front=86,fin_=-26,dehors=.012,onde=.010,ecart=.010,monte=.0075)]; A['outils']={'trident':baton_crane(X)}; A['O']=O; return A
def sorciere(X):
    """la sorcière : pâle, de longs cheveux noirs, la robe bleue brodée d'or qui finit en lambeaux sur un jupon gris, une mantelette nouée de deux rosaces, le crâne à la ceinture"""
    matieres_necro(X); X.chair=chair('chair_s',(.60,.43,.385)); X.noirs=poil_('noir_s',(.0060,.0052,.0062)); I=visages.INFO['magicienne']; g0=I['gain']; I['gain']=(1.36,1.34,1.36)
    try: A=corps_nor(X,.42,.34,'magicienne','female',1.10)
    finally: I['gain']=g0
    zc,ep=A['mes']['zc'],A['mes']['ep']; O=[peau(A,'peau',lambda C,D:C[:,2]>zc-.05,X.chair)]+bottes_(A,X,.22,X.cuirn)
    zv=ep-.088; co=peau(A,'corsage',lambda C,D:(tors_(D)+D['upperarm_l']+D['upperarm_r']>.40)&(C[:,2]>zc-.10),X.corsb,lambda Q:.013+plis(Q,18,.007,(1,1,.3)),1,.007,[((0,0,ep+.030),(0,-.35,-1))]+[((k*.33,0,1.2),(-k,0,.0)) for k in(1,-1)]+[((0,0,zv),tuple(nzv(P3(k*.13,0,-.070))),(lambda k:lambda q:(q.y<.0)and(q.x*k>=-.001))(k)) for k in(1,-1)],groupes=('helper-tights',)); O.append(co)
    r,G,bas=robe_longue(A,X,X.gris_r,X.or_,zc,.026,18,.046,.21,.014,filet=False); jette(r[1:]); O.append(bord_bas(r[0],108))
    mg=[o for o in manches_larges(A,X,X.gris_m,X.gris_m,k0=0,evase=.215,n=16) if not o.name.startswith('galon')]; mb=[o for o in manches_larges(A,X,X.manche_b,X.manche_b,k0=0,evase=.160,n=16) if not o.name.startswith('galon')]; O+=[bord_bas(o) for o in mg+mb]; jette([o for o in bpy.data.objects if o.name.startswith('galon-manche')])
    B=appui([co,r[0]]); p=pan_mort(A,X,B,.170,X.pan_n,.078,ec=.022); O.append(p); Bp=B+appui([p]); ho=houppelande(A,X,Bp,X.robe_b,bas=.030,evase=.175,frange=False); O+=[use_lez(o) for o in ho]
    Bh=Bp+appui(ho); O+=ceinture_m(A,X,Bh,d=.046,larg=.046,langues=((-50,.26),(46,.22)))+boucle_crane(A,X,Bh,.058)+[besace_n(A,X,x=-.140,y=-.090,z=-.085,k=.74)[0],au_flanc(A,fiole(X),Bh,-.082,zc-.030,ec=.028)]
    O+=manteau_mort(A,X,cape=False,bas=1.235,pentes=((-.62,-.78),(.62,-.78)),noeud=(.0,1.350))[:1]; Bm=appui([O[-1],co,O[0]]); O+=[rosace_m(A,X,(k*.090,devant_(Bm,k*.090,1.412+A['dz'],-.12)-.020,1.412+A['dz']),(k*.35,-1,.35),.026,X.or_m) for k in(1,-1)]+pendentif(A,X,Bm)
    O+=visage(A,X)+[longs(A,X,X.noirs,long=.400,n=2000 if FIN else 360,front=74,fin_=-26,dehors=.020,onde=.016,ecart=.012,monte=.0085)]; A['outils']={'trident':baton_crane(X)}; A['O']=O; return A
# ---- le spectre : une robe vide qui flotte, une tête de mort au fond du capuchon, des chaînes, la grande faux ; il se défait en fumée
def faux(X,l=1.98):
    """la faux : un manche tordu, une douille ferrée, la longue lame ébréchée vers +X, deux bouts de chaîne ; 0 au talon"""
    f=lambda z:(.012*sin(z*3.1)+.006*sin(z*7.7+1),.009*sin(z*4.3+.6),z); O=[tube('manche',[f(z) for z in np.linspace(0,l-.03,60)],lambda u:.0170+.0018*sin(u*41)+.0012*sin(u*97)+.003*u,X.racine,res=3)]; z1=l-.10; n=44; g=[]; R=np.random.default_rng(6); w0=np.interp(np.arange(n),np.arange(0,n+3,3),R.uniform(0,1,len(np.arange(0,n+3,3))))
    for i,t in enumerate(np.linspace(0,1,n)):     # la lame : un long croissant, le dos épais, le fil mangé
        a=t*1.28; c=P3(.04+.82*sin(a)*.92,0,z1+.055+.10*sin(min(1,t*1.9)*pi/2)-.34*(1-cos(a))**1.25); d=nzv(P3(cos(a),0,-.62*sin(a)+.18*(1-t))); m=np.cross(d,P3(0,1,0)); m=m if m[2]<0 else -m; w=.118*(1-t)**.62*(1+.10*sin(t*9))-.012*w0[i]*(1-t); g.append([tuple(c+P3(0,.0075*(1-.6*t),0)-m*.004),tuple(c+P3(0,.0085*(1-.6*t),0)+m*w*.22),tuple(c+m*w),tuple(c-P3(0,.0085*(1-.6*t),0)+m*w*.22),tuple(c-P3(0,.0075*(1-.6*t),0)-m*.004)])
    O.append(grille('lame',g,X.lame_f)); O+=[boite('douille',-.045,.075,-.026,.026,z1+.005,z1+.105,X.rouille2,.010),tube('ergot',[(-.035,0,z1+.07),(-.095,0,z1+.105),(-.140,0,z1+.165)],lambda u:.024*(1-u)**.8+.001,X.rouille2,res=3),tube('ergot',[(.02,0,z1+.10),(.012,0,z1+.155),(-.018,0,z1+.205)],lambda u:.019*(1-u)**.8+.001,X.rouille2,res=3)]
    O+=[tube('lien',[(cos(a)*.0250+f(z0)[0],sin(a)*.0250+f(z0)[1],z0+a*.0022) for a in np.linspace(0,2*pi*n_,20*n_)],.0050,X.rouille2 if k else X.cuirn,res=1) for k,(z0,n_) in enumerate(((z1-.085,5),(z1*.70,4),(z1*.30,3)))]
    for x,y,h in((-.110,.012,.34),(-.060,-.020,.24)): O+=chaine([(x,y,z1+.125-(.02 if x<-.1 else .06)),(x-.004,y,z1+.125-h*.5),(x+.004,y,z1+.125-h)],X.rouille2,.034,.0046); O.append(tube('anneau',[(x+.004+cos(a)*.021,y,z1+.105-h+sin(a)*.021) for a in np.linspace(0,2*pi,15)[:-1]],.0048,X.rouille2,ferme=True,res=1))
    return _joint('pic',[o if o.type=='MESH' else maille(o) for o in O])
def lambeau_(o,p,d,l,w,graine,mat,derive=(0,.5,0),onde=.05,n=5,m=26):
    """un long pan arraché qui flotte : il part de p dans la direction d, l'air le couche vers « derive », il se tord et finit en pointe"""
    R=np.random.default_rng(graine); p=np.array(p,float); d=nzv(d); dv=np.array(derive,float); f1,f2=R.uniform(3.5,6.),R.uniform(0,6.28); G=[]; c=p.copy(); C_=[]
    for i in range(m):
        t=i/(m-1); C_.append(c.copy()); q=nzv(d+dv*t**.8*1.6+P3(sin(t*f1+f2),cos(t*f1*.8+f2),sin(t*f1*1.3)*.4)*onde*9*t); c=c+q*l/(m-1)
    for i in range(m):
        t=i/(m-1); a=nzv(C_[min(i+1,m-1)]-C_[max(i-1,0)]); r=nzv(P3(p[0],p[1]*.6,0)); lat=nzv(np.cross(a,r)); tw=.9*sin(t*f1*.7+f2)*t; nr=np.cross(lat,a); lat=lat*cos(tw)+nr*sin(tw); wd=w*(1-t)**.65*(1+.25*sin(t*7+f2)); G.append([tuple(C_[i]+lat*wd*e+nr*wd*.55*(e*e-.4)) for e in np.linspace(-1,1,n)])
    g=grille(o,G,mat,False); return dech_(g,[(j/(n-1)*w*2+graine*.37,l*(1-i/(m-1)),(n-1)/2*w/((n-1)/2)*(1-abs(j/(n-1)*2-1))*(1-i/(m-1))**.65) for i in range(m) for j in range(n)])
def lambeaux_spectre(A,X,B):
    """les pans arrachés du spectre : des hanches, des épaules, du dos et des coudes ; tous partent vers l'arrière"""
    zc,ep,dz=A['mes']['zc'],A['mes']['ep'],A['dz']; R=np.random.default_rng(5); O=[]; H=[]; E_=[]
    for i in range(15): a=2*pi*(i+R.uniform(-.3,.3))/15; r=autour_(B,a,zc-.06)+.012; H.append(lambeau_('pan-h',(cos(a)*r,sin(a)*r,zc-.02+R.uniform(-.03,.06)),(cos(a)*.24,sin(a)*.20,-1),R.uniform(.62,1.02),R.uniform(.045,.075),40+i,X.spec_l,(.10*cos(a),.34+.10*R.uniform(-1,1),-.1),.045))
    for i in range(9): a=pi/2+(i-4)*.36+R.uniform(-.1,.1); r=autour_(B,a,1.36+dz)+.014; E_.append(lambeau_('pan-e',(cos(a)*r,sin(a)*r,1.40+dz+R.uniform(-.05,.02)),(cos(a)*.35,.35,-1),R.uniform(.60,1.05),R.uniform(.040,.070),70+i,X.spec_l,(.30*cos(a),.62,-.05),.055))
    O+=[lie(_joint('pans-h',[maille(o) for o in H]),A['arm'],'pelvis'),lie(_joint('pans-e',[maille(o) for o in E_]),A['arm'],'spine_03')]
    for c,s in(('l',1),('r',-1)):
        a,b,h=(np.array(A['B'][k+c][0]) for k in('upperarm_','lowerarm_','hand_')); O.append(lie(_joint('pans-b',[maille(lambeau_('pan-b',b+(h-b)*u+P3(0,.03,-.05),(s*.15,.35,-1),R.uniform(.30,.55),R.uniform(.024,.042),90+int(u*10)+5*s,X.spec_l,(s*.10,.55,-.05),.05)) for u in(.05,.30,.55,.80)]),A['arm'],'lowerarm_'+c))
    return O
def visiere_(A,X,mat):
    """le bord du capuchon, avancé loin devant le visage et pincé en haut : la tête de mort reste dans l'ombre"""
    q=mesures_tete(A); zt,cy,yeux,x_,ry=q['zt'],q['cy'],q['yeux'],q['x'],q['ry']; G=[]; P0=[]
    for i,t in enumerate(np.r_[np.linspace(-.8,-.1,6),np.linspace(0,1,11)]):
        l=[]; ar=max(0.,-t); t=max(0.,t)
        for a in np.radians(np.linspace(-142,142,57)): k=max(0,cos(a)); w=(x_+.030)*(1-.10*t)*(1-.22*ar)*(1+.05*sin(a*9+2*t)*t); y=cy+.030+ar*.085-t*(ry+.075)-.030*t*k**2+.045*t*st(-cos(a),.2,.9); z=yeux-.012+cos(a)*((zt-yeux+.050)*(1-.02*t) if k>0 else .150)+.030*k**5*(1-t*.3)-.018*t*k-.055*ar*k; l.append((sin(a)*w,y,z))
        G.append(l)
    o=grille('visiere',G,mat,False); dech_(o,np.tile([5.,9.,9.],(len(o.data.vertices),1))); m=o.modifiers.new('e','SOLIDIFY'); m.thickness=.007; return lie(maille(o),A['arm'],'head')
def spectre(X):
    matieres_necro(X); sp=lambda n,**k:dechire_(sale_(feutre_(etoffe(n,tuple(x*1.12 for x in BLEU_M),1.35,ombre=(.22,.25,.38),ech=11,rug=.97),.8),.34,(.016,.018,.030)),**k); X.spec=sp('spec',prof=.10,bande_=.055,trous=.7,graine=31.,effile=1.3,large=.05); X.spec_m=sp('spec_m',prof=.210,bande_=.042,trous=1.,graine=33.,effile=1.6,large=.10); X.spec_r=fumee_(sp('spec_r',prof=.300,bande_=.060,trous=.9,graine=35.,effile=1.6,large=.10),.05,.55,lueur=.55); X.spec_c=sp('spec_c',prof=.0,bande_=.05,trous=.25,graine=37.,effile=.0); X.lame_f=rouille_('lame_f',(.215,.205,.195),.66,rug=.42,martele=.14,use=.30); X.brume=feu_('brume',(.055,.130,.420),(.20,.36,.86),f=.95,dur=1.7,plein=.50); X.spec_l=fumee_(sp('spec_l',prof=.200,bande_=.070,trous=.7,graine=39.,effile=1.2,cote=.013),.0,.20,lueur=.30); X.equipe+=[X.spec,X.spec_m,X.spec_r,X.spec_c,X.spec_l,X.brume]
    A=corps_os(X,membres=[n for n in MEMBRES if n not in('femur','jambe','pied','orteils')]); zc,ep=A['mes']['zc'],A['mes']['ep']; O=A['squel']; co=peau(A,'corsage',lambda C,D:(tors_(D)+D['upperarm_l']+D['upperarm_r']>.40)&(C[:,2]>zc-.10),X.spec_c,lambda Q:.044+plis(Q,18,.016,(1,1,.3)),1,.007,[((0,0,ep+.075),(0,-.35,-1))]+[((k*.33,0,1.2),(-k,0,.0)) for k in(1,-1)],lisse=4,groupes=('helper-tights',)); dech_(co,np.tile([5.,9.,9.],(len(co.data.vertices),1))); O.append(co)
    r,G,bas=robe_longue(A,X,X.spec_r,X.or_,zc,.120,13,.075,.05,.050,filet=False); jette(r[1:]); O.append(bord_bas(r[0],108)); r2,G2,_=robe_longue(A,X,X.spec_m,X.or_,zc+.015,.430,11,.070,.10,.062,filet=False); jette(r2[1:]); O.append(bord_bas(r2[0],108))
    for ev,k in((.215,1.),(.150,.94)): O+=[bord_bas(o) for o in manches_larges(A,X,X.spec_m,X.spec_m,k0=0,evase=ev,n=16) if not o.name.startswith('galon')]
    jette([o for o in bpy.data.objects if o.name.startswith('galon-manche')]); X_c=X.capm; ca=capuche_(A,X,X.spec_c,X.spec_c,camail=False); [dech_(o,np.tile([5.,9.,9.],(len(o.data.vertices),1))) for o in ca]; jette([o for o in ca if o.name.startswith('ourlet')]); O+=[ca[0]]+manteau_mort(A,X,cape=False,bas=1.235,pentes=((-.30,-.95),(.30,-.95)),noeud=(.0,1.300))[:1]; O[-1].data.materials[0]=X.spec; O.append(visiere_(A,X,X.spec_c)); B=appui([co,O[-2]]); O+=lambeaux_spectre(A,X,appui([co]))
    # les chaînes, en croix sur la poitrine, un anneau au milieu
    dz=A['dz']; an=(.010,zc+.150); su=lambda x,z,e=.012:(x,devant_(B,x,z,-.13)-e,z); C_=[]
    for a,b in(((.150,1.440+dz),an),((-.150,1.440+dz),an),((.165,zc+.02),an),((-.165,zc+.0),an)): C_+=chaine([su(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t-.020*sin(pi*t)) for t in np.linspace(0,1,15)],X.rouille2,.036,.0050)
    p=np.array(su(*an,.020)); C_+=[maille(tube('anneau',[tuple(p+P3(cos(a)*.031,-.002,sin(a)*.031)) for a in np.linspace(0,2*pi,21)[:-1]],.0062,X.rouille2,ferme=True,res=2))]+chaine([tuple(p+P3(0,-.004,-.031)),tuple(p+P3(.004,-.016,-.14)),tuple(p+P3(-.004,-.030,-.25))],X.rouille2,.034,.0046); O.append(lie(_joint('chaines',C_),A['arm'],'spine_02'))
    R=np.random.default_rng(9); W=[]     # la fumée qui traîne sous la robe
    for i in range(16): a=R.uniform(0,2*pi); r_=R.uniform(.02,.17); h=R.uniform(.20,.42); z=R.uniform(.26,.48); q=[(cos(a)*r_*(1-.35*t)+.050*sin(t*5+i)*t,sin(a)*r_*(1-.35*t)+.040+.10*t*t+.04*cos(t*4+i)*t,z-h*t) for t in np.linspace(0,1,12)]; W.append(tube('brume',q,lambda u:.052*sin(pi*min(1,u*.9+.10))**.8*(1-u)**.6+.0006,X.brume,res=4))
    O.append(lie(_joint('brume',[maille(o) for o in W]),A['arm'],'pelvis')); f=faux(X); g=f.copy(); g.data=f.data.copy(); bpy.context.scene.collection.objects.link(g); g.name='trident'; A['outils']={'pic':f,'trident':g}; A['O']=O; return A
