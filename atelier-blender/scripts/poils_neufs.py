# poils_neufs.py : cheveux, barbes, moustaches et sourcils des sept têtes du 31 décembre (visages_neufs.py), d'après leurs images.
#   chevelure(A,X)          toute la coiffure et la barbe de la tête portée par ce corps
#   chevelure(A,X,casque=z) sous un casque, un chapeau ou une calotte : aucun cheveu ne monte plus haut que z (en mètres)
# Les lisières sont lues sur le profil (x, z en pixels, tourné vers la gauche) et de face (écart au milieu -> hauteur).
from visages import *; from visages import _semis,_facettes,_dedans; import boreens_poils as BN,visages_neufs as NV; from boreens_poils import _lieu,_ech,_nrm,lisse_,ligne,natte,rang,queue,cordon; from atlantes_poils import boucle,_racines,LISIERE
from mathutils.bvhtree import BVHTree
BN.ZZ.update({n:NV.REF[n]['zz'] for n in NV.TETES}); P_=NV.p_
LISIERE.update({
 'mag-garde':(P_('1296,140 1340,130 1366,128 1386,165 1400,210 1412,260 1424,310 1436,362 1466,362 1478,305 1498,276 1545,262 1584,284 1594,340 1590,392 1604,440 1640,482 1690,505 1900,505 1900,-90 1240,-90'),([0,30,60,100,130,145,155,165,185],[138,131,120,128,150,180,230,300,520]),1450),
 'mag-arcaniste':(P_('1268,184 1306,158 1344,166 1370,215 1386,265 1402,312 1426,370 1452,412 1476,396 1488,345 1508,316 1545,304 1584,328 1594,382 1580,440 1588,505 1640,565 1720,585 1900,585 1900,-90 1220,-90'),([0,30,60,90,115,133,147,156,180],[176,164,150,150,163,190,235,300,540]),1465),
 'mag-messagere':(P_('1258,188 1300,158 1342,166 1366,215 1392,265 1430,300 1455,345 1474,398 1500,402 1522,350 1558,324 1600,320 1642,350 1652,420 1652,475 1682,540 1740,585 1950,585 1950,-90 1220,-90'),([0,40,75,105,130,150,170,186,205],[172,172,182,205,232,262,310,380,580]),1530),
 'mag-alchimiste':(P_('1590,112 1562,150 1532,230 1504,300 1470,370 1440,430 1446,500 1510,522 1572,506 1604,440 1580,380 1592,300 1602,255 1640,238 1688,275 1702,340 1716,410 1750,452 1900,452 1900,140 1742,140 1690,104'),([0,60,110,150,172,186,200],[20,24,50,95,130,600,600]),1500),
 'sam-samourai':(P_('1450,118 1402,164 1370,196 1412,216 1392,250 1386,282 1420,310 1440,352 1456,404 1474,482 1490,420 1504,366 1528,338 1564,326 1602,348 1610,420 1618,500 1642,565 1900,565 1900,-90 1450,-90'),([0,60,76,82,100,122,134,144,150,172],[106,108,122,196,200,206,240,300,370,560]),1470),
 'sam-archere':(P_('1246,212 1262,196 1282,214 1296,262 1312,310 1340,350 1380,392 1410,440 1428,430 1440,385 1468,356 1515,346 1562,370 1574,420 1572,480 1600,540 1640,560 1900,560 1900,-90 1210,-90'),([0,20,50,80,105,125,145,160,190],[196,204,212,236,275,320,380,440,620]),1450),
 'sam-maitre':(P_('1282,170 1310,152 1350,150 1386,172 1402,212 1384,240 1398,282 1412,340 1424,410 1440,440 1452,400 1462,352 1490,334 1520,326 1564,350 1576,410 1572,470 1600,540 1640,575 1900,575 1900,-90 1230,-90'),([0,40,80,115,140,155,165,172,195],[152,152,154,162,186,220,270,340,560]),1450)})
COULEUR={'mag-garde':('blond_n',(.275,.185,.098)),'mag-arcaniste':('roux_n',(.190,.060,.019)),'mag-messagere':('brun_n',(.040,.024,.016)),'mag-alchimiste':('gris_n',(.255,.232,.200)),'sam-samourai':('jais_n',(.014,.012,.013)),'sam-archere':('jais_f',(.012,.011,.013)),'sam-maitre':('blanc_n',(.520,.510,.490))}
den=lambda a,b:int(a*DENSE) if FIN else b
RAY=lambda:.00038 if FIN else .0015
ECA=lambda a=.0017:a if FIN else max(a*1.35,.0022)
def nue_(A):
    """la peau sans les oreilles : les cheveux passent derrière elles, jamais dessus"""
    n=A['vis']['nom']; o={k:(a,b) for k,a,b in NV.REF[n]['oreille']}; P,v,F,C,Q,*_=_facettes(A); G=np.array([o[k][1] for k in('pointe','dos1','dos2','lobe','tragus','haut')]); c=G.mean(0); G=c+(G-c)*1.18; lim=abs(o['tragus'][0][0]-INFO[n]['milieu'])+5; k=_dedans(Q,G)&(np.abs(C[:,0]-INFO[n]['milieu'])>lim); return BVHTree.FromPolygons([V(p) for p in A['P']],[f for f,q in zip(F,k) if not q])
def crane_(A):
    """le crâne bouché à la place des oreilles (aplaties sur la tempe) : les cheveux tirés glissent dessus sans trou ; rend aussi le contour de l'oreille (y, z en mètres)"""
    n=A['vis']['nom']; o={k:(a,b) for k,a,b in NV.REF[n]['oreille']}; P,v,F,C,Q,*_=_facettes(A); G0=np.array([o[k][1] for k in('pointe','dos1','dos2','lobe','tragus','haut')],float); c=G0.mean(0); mi=INFO[n]['milieu']; s=_ech(A); lim=abs(o['tragus'][0][0]-mi)+5
    k=_dedans(Q,c+(G0-c)*1.18)&(np.abs(C[:,0]-mi)>lim); B=np.array(A['P'],float).copy()
    for i in {i for f,q in zip(F,k) if q for i in f}: B[i,0]=np.sign(B[i,0])*min(abs(B[i,0]),lim*s)
    q_=_lieu(A); c=c+(G0-c)*1.06; return BVHTree.FromPolygons([V(p) for p in B],F),np.array([q_(0,z,x)[1:] for x,z in c])
def contourne(G,E,s):
    """un cheveu tiré vers l'arrière passe au-dessus de l'oreille : ce qui entre dans son contour E est repoussé vers le haut"""
    d=G[:,1:]
    if not _dedans(d,E).any(): return G
    c=np.array([E[:,0].mean()*.45+E[:,0].max()*.55,E[:,1].min()+(E[:,1].max()-E[:,1].min())*.10]); D=d.copy()
    for i in np.where(_dedans(d,E))[0]:
        u=d[i]-c; u/=max(np.linalg.norm(u),1e-9); t=[]
        for a,b in zip(E,np.roll(E,-1,0)):
            m=np.array([u,a-b]).T
            if abs(np.linalg.det(m))>1e-12:
                x=np.linalg.solve(m,a-c)
                if x[0]>0 and -1e-6<=x[1]<=1+1e-6: t.append(x[0])
        if t: D[i]=c+u*(max(t)+.0012)
    e=D-d
    for _ in range(3): e[1:-1]=np.maximum(np.abs(e[1:-1]),np.abs(e[:-2]+e[2:])/2)*np.sign(e[1:-1]+e[:-2]+e[2:]+1e-12)*.5+e[1:-1]*.5
    G=G.copy(); G[1:,1:]+=e[1:]; return G
def haut_(G,casque):
    """cette mèche dépasserait du casque : une hauteur en mètres, ou (repère de la coiffe penchée, hauteur du bord)"""
    if casque is None: return False
    if isinstance(casque,tuple): I,z=casque; return (G@I[:3,:3].T+I[:3,3])[:,2].max()>z
    return G[:,2].max()>casque
def sous(A,penche,z):
    """le bord d'un chapeau ou d'une calotte (coiffes.py), penché comme elle"""
    from coiffes import Tour; return np.array(Tour(A,penche).I),z
def _zone(A):
    L_,(fx,fz),px=LISIERE[A['vis']['nom']]; return lambda f_,q_,dx,p:_dedans(q_,L_)&((f_[:,1]<np.interp(dx,fx,fz))|(q_[:,0]>px))
def peignes(A,bv,mats,zone,ng,m,champ,nom='cheveux',casque=None,graine=4,ray=None,ecart=.0017,serre=.35,parts=(1.,),fous=.06):
    """des mèches guides, une par racine : champ(p, no, face, profil, R) -> (sens, longueur, hauteur, rayon, tours, poids)"""
    R=np.random.default_rng(graine); S_=[[] for _ in mats]; n=26 if FIN else 14
    for p,no,f_,q_ in _racines(A,zone,ng,R):
        d,l,h,r,to,po=champ(p,no,f_,q_,R); G=boucle(bv,p,d,l,h,r,to,n,R,po)
        if haut_(G,casque): continue
        i=int(R.choice(len(mats),p=np.array(parts)/sum(parts))); S_[i]+=touffe(G,R,m,ECA(ecart),ray or RAY(),serre=serre,folie=.0006,fous=fous,long_=(.75,1.05))
    return [brins(A,nom,L_,mt) for L_,mt in zip(S_,mats) if L_]
def ras(A,bv,mat,zone,n,champ,nom='barbe',graine=3,ray=.00034):
    """un poil court : champ(f, q, dx, cote, R) -> (sens, longueur, levée)"""
    R=np.random.default_rng(graine); L_=[]; r=ray if FIN else .0013
    for p,no,f_,q_ in _racines(A,zone,n,R):
        d,l,leve=champ(f_,q_,abs(f_[0]-INFO[A['vis']['nom']]['milieu']),np.sign(p[0]) or 1,R); G=couche_(bv,p,d,l,lambda t:leve*t**.7,7,R,.16); L_.append((G,r*R.uniform(.7,1.2),float(np.clip(.35+R.normal(0,.28),0,1))))
    return [brins(A,nom,L_,mat)] if L_ else []
def bouffe(A,mats,zone,ng,m,champ,nom='favoris',graine=3,parts=(1.,),n=None,ecart=.0013,serre=.30):
    """des mèches qui quittent la peau et frisent : champ -> (sens, longueur, rayon, pas, chute)"""
    R=np.random.default_rng(graine); S_=[[] for _ in mats]; n=n or (20 if FIN else 11); ra=.00038 if FIN else .0014
    for p,no,f_,q_ in _racines(A,zone,ng,R):
        av,ll,rr,pas,tomb=champ(p,no,f_,q_,R); av=_nrm(np.array(av,float)); f0=R.uniform(0,6.3); sens=R.choice([-1,1]); to=ll/pas*R.uniform(.8,1.3); a1=_nrm(np.cross(av,P3(1,.2,.1))); a2=np.cross(av,a1)
        G=np.array([p+no*(-.0008 if k==0 else 0)+av*ll*t+np.array([0,0,-tomb*ll*t*t])+(a1*cos(f0+sens*2*pi*to*t)+a2*math.sin(f0+sens*2*pi*to*t))*rr*float(st(t,.05,.5)) for k,t in enumerate(np.linspace(0,1,n))]); i=int(R.choice(len(mats),p=np.array(parts)/sum(parts))); S_[i]+=touffe(G,R,m,ecart,ra,serre=serre,folie=.0008,fous=.12,long_=(.7,1.05))
    return [brins(A,nom,L_,mt) for L_,mt in zip(S_,mats) if L_]
def faisceau(A,mats,C,r,n,graine=1,depart=(0,.6),long_=(.45,1.),nom='moustache',parts=(1.,),ray=None,vague=0.,os_='head',plat=1.,fous=.12,suit=False):
    """des poils rangés le long d'une ligne C (points du corps), dans un tube de rayon r(u) ; chacun part entre depart[0] et depart[1]"""
    R=np.random.default_rng(graine); C=lisse_(C,80); u=np.linspace(0,1,80); T=_nrm(np.gradient(C,axis=0)); e=A['vis']['e']; N0=np.tile(P3(0,-1,.2),(80,1)); N=_nrm(N0-T*(N0*T).sum(1)[:,None])
    if suit:   # une boucle qui se replie : le repère tourne avec elle, sans pli
        for i in range(1,80): N[i]=_nrm(N[i-1]-T[i]*(N[i-1]@T[i]))
    B=np.cross(T,N); K=26 if FIN else 14; S_=[[] for _ in mats]; ray=ray or (.00036 if FIN else .0014)
    for _ in range(n):
        a=R.uniform(0,2*pi); b=math.sqrt(R.random())*(R.uniform(1.05,1.40) if R.random()<fous else 1); u0=R.uniform(*depart); u1=min(1.,u0+R.uniform(*long_)); w=np.linspace(u0,u1,K); f=R.uniform(0,6.3); ph=np.sin(w*R.uniform(9,16)+f)*vague; q=np.stack([np.interp(w,u,C[:,i]) for i in range(3)],1); nn=np.stack([np.interp(w,u,N[:,i]) for i in range(3)],1); bb=np.stack([np.interp(w,u,B[:,i]) for i in range(3)],1); rr=np.array([r(x) for x in w])*(1-.55*(1-np.minimum(1,(w-u0)/max(u1-u0,1e-6)*5))*0); k=math.sin(a*2+b*5)*.10
        G=q+nn*((b*cos(a)*rr*plat+ph)[:,None])+bb*((b*math.sin(a)*rr*(1+k)+ph*.7)[:,None]); i=int(R.choice(len(mats),p=np.array(parts)/sum(parts))); S_[i].append((G,ray*R.uniform(.7,1.15),float(np.clip(.3+.3*math.sin(a*3)+R.normal(0,.18),0,1))))
    return [brins(A,nom,L_,mt,os_) for L_,mt in zip(S_,mats) if L_]
def sourcils(A,mat,L,ep,n,l,pente=(.55,.9),graine=8,ray=.00036):
    """des sourcils en relief sur ceux de l'image. L : (écart au milieu, hauteur) ; ep : demi-épaisseur en pixels"""
    x,y=np.array(L,float).T; I_=INFO[A['vis']['nom']]; R=np.random.default_rng(graine); z=lambda f_,q_,dx,p:(dx>x[0])&(dx<x[-1])&(np.abs(f_[:,1]-np.interp(dx,x,y))<ep*np.interp(dx,[x[0],x[0]+12,x[-1]-30,x[-1]],[.6,1,1,.45])); O=[]
    for p,no,f_,q_ in _racines(A,z,n,R):
        sg=np.sign(p[0]) or 1; u=(abs(f_[0]-I_['milieu'])-x[0])/(x[-1]-x[0]); d=_nrm(no*.30+np.array([sg*(pente[0]+pente[1]*u),0,.62-.80*u])+R.normal(0,.17,3)); ll=R.uniform(*l); q=p-no*.0008; G=[]
        for k in range(9): G.append(q.copy()); d=_nrm(d+np.array([sg*.08,0,-.07])); q=q+d*ll/8
        O.append((np.array(G),(ray if FIN else .0012)*R.uniform(.7,1.2),R.uniform(.2,1)))
    return [brins(A,'sourcils',O,mat)] if O else []
def tire(A,bv,mat,zone,noeud,C0,n,gonfle=1.,casque=None,graine=5,nom='cheveux',fin_=.55,oreille=None):
    """des cheveux tirés vers un nœud : chacun part de sa racine et suit le crâne par le plus court chemin"""
    R=np.random.default_rng(graine); un=_nrm(noeud-C0); N_=24 if FIN else 13; r=.00037/DENSE**.6 if FIN else .0016; L_=[]; LI=np.array(LISIERE[A['vis']['nom']][0][:-3],float)
    zb=LI[:,1].max()
    for p,no,f_,q0 in _racines(A,zone,n,R):
        if q0[1]>zb-110 and R.random()>(zb-q0[1])/110: continue   # la nuque s'éclaircit vers le bas, sans bord droit
        u=_nrm(p-C0); a=math.acos(max(-1,min(1,u@un))); cp=R.uniform(.05,1.)**1.3; ph=R.uniform(0,6.3); meche=.5+.5*math.sin(math.atan2(p[0],p[2]-C0[2])*21+1.7*math.sin(p[1]*55)); vag=R.normal(0,.0006)+.0009*(meche-.5); ax=np.cross(u,un); ax/=max(np.linalg.norm(ax),1e-9); G=[]; bord=min(1.,float(np.min(np.hypot(*(LI-q0).T)))/60)
        for k in range(N_):
            t=k/(N_-1); w=(math.sin((1-t)*a)*u+math.sin(t*a)*un)/max(math.sin(a),1e-6); h=bv.ray_cast(V(C0+w*.040),V(w)); base=np.array(h[0]) if h[0] is not None and np.linalg.norm(np.array(h[0])-C0)<.180 else C0+w*.100
            ep=-.0008 if k==0 else (.0008+gonfle*cp*(.0022+.0030*meche)*(.35+.65*max(bord,float(st(t,0,.4)))))*float(st(t,0,.12)); q=base+w*ep+ax*(vag*math.sin(t*6+ph)*2.2*float(st(t,.05,.3))); f=float(st(t,.93,1.)); G.append(q*(1-f)+(noeud+(q-noeud)*fin_)*f)
        G=np.array(G)
        if oreille is not None: G=contourne(G,oreille,1)
        if haut_(G,casque): continue
        L_.append((G,r*R.uniform(.7,1.15),float(np.clip(.18+.50*meche+R.normal(0,.16),0,1))))
    return [brins(A,nom,L_,mat)] if L_ else []
def horsdos(bv,C,marge):
    """une queue qui tombe ne rentre ni dans le cou ni dans le dos"""
    P=lisse_(C,60)
    for i,p in enumerate(P):
        h=bv.ray_cast(V((p[0],p[1]+.5,p[2])),V((0,-1,0)))
        if h[0] is not None: P[i,1]=max(p[1],h[0][1]+marge(i/59))
    for _ in range(4): P[1:-1]=(P[:-2]+2*P[1:-1]+P[2:])/4
    return P
def tempes(A,bv,mat,fav,casque):
    """les pattes devant l'oreille : un poil court, couché vers le bas"""
    return [] if casque is not None and not isinstance(casque,tuple) else ras(A,bv,mat,lambda f_,q,dx,p:_zone(A)(f_,q,dx,p)&fav(q),den(1500,110),lambda f_,q,dx,c,R:(np.array([0,.30+R.normal(0,.12),-1.]),R.uniform(.007,.015),R.uniform(.0010,.0030)),'pattes')
# ---- les Astréens
def blond(A,X,mat,casque,barbe_=True):
    bv=nue_(A); I_=INFO['mag-garde']; m0=I_['milieu']
    def ch(p,no,f_,q_,R):
        c=np.sign(p[0]) or 1; haut=float(st(-f_[1],-250,-110)); av=1-float(st(q_[0],1310,1420)); nu=float(st(q_[0],1560,1680))*(1-haut)
        d=np.array([c*(.30*av+.10*(1-haut)),1.-.55*nu,.75*av*haut-.30*(1-haut)-.6*nu])+R.normal(0,.12,3); return d,(.045+.050*haut)*R.uniform(.75,1.15)*(1-.35*nu),(.0070+.0075*haut+.0060*av*haut)*R.uniform(.35,1.1),.0011*R.uniform(.4,1.4),R.uniform(.5,1.0),.30+.35*nu
    fav=lambda q:(q[:,0]<1475)&(q[:,1]>262); O=peignes(A,bv,[mat],lambda f_,q,dx,p:_zone(A)(f_,q,dx,p)&~fav(q),den(1150,260),20 if FIN else 6,ch,casque=casque,ecart=.0034,serre=.12,fous=.10)+tempes(A,bv,mat,fav,casque)
    if not barbe_: return O
    haut=lambda dx:np.interp(dx,[0,30,55,70,85,110,130,150,166],[469,469,465,446,429,401,376,336,300]); mous=lambda f_,dx:(f_[...,1]>np.interp(dx,[0,12,40,78],[401,398,404,426]))&(f_[...,1]<np.interp(dx,[0,15,45,80],[427,426,432,449]))&(dx<80)
    bas=lambda dx:np.interp(dx,[0,60,100,130,155,175],[566,562,540,512,470,400]); R0=np.random.default_rng(1); z=lambda f_,q_,dx,p:((f_[:,1]>haut(dx))&(f_[:,1]<bas(dx))&(q_[:,0]<np.interp(q_[:,1],[300,400,480,540,575],[1462,1478,1474,1430,1360]))&(R0.random(len(dx))<np.clip((f_[:,1]-haut(dx))/45,.15,1)))|mous(f_,dx)
    def poil(f_,q_,dx,c,R): g=float(st(f_[1],470,540)); mo=bool(mous(f_,dx)); return np.array([c*((.35+dx/90) if mo else .10),-.35*g-.1,-1.]),R.uniform(.0042,.0070)*(1+.9*g+.25*mo),R.uniform(.0010,.0030)*(1+.9*g)
    return O+ras(A,bv,poil_('blond_b',(.235,.142,.070)),z,den(8500,620),poil)
def roux(A,X,mat,casque,barbe_=True):
    bv=nue_(A); q_=_lieu(A)
    def ch(p,no,f_,q,R):
        c=np.sign(p[0]) or 1; haut=float(st(-f_[1],-300,-140)); av=1-float(st(q[0],1290,1400)); nu=float(st(q[0],1540,1660))*(1-haut)
        d=np.array([c*(.55*av+.15*(1-haut)),1.-.60*nu,.70*av*haut-.35*(1-haut)-.7*nu])+R.normal(0,.12,3); return d,(.095+.065*haut)*R.uniform(.75,1.12)*(1-.30*nu),(.0085+.0075*haut+.0060*av*haut)*R.uniform(.35,1.1),.0042*R.uniform(.5,1.3)*(1-.5*nu),R.uniform(1.2,2.)*(1-.45*nu),.42+.10*nu
    fav=lambda q:(q[:,0]<1490)&(q[:,1]>312); O=peignes(A,bv,[mat],lambda f_,q,dx,p:_zone(A)(f_,q,dx,p)&~fav(q),den(1100,260),22 if FIN else 6,ch,casque=casque,ecart=.0034,serre=.16,fous=.10)+tempes(A,bv,mat,fav,casque)
    if not barbe_: return O
    mb=poil_('roux_b',(.180,.054,.018)); mous=lambda f_,q,dx,p:(f_[:,1]>np.interp(dx,[0,10,50,95],[488,484,488,499]))&(f_[:,1]<np.interp(dx,[0,20,60,95],[505,503,510,513]))&(dx<94)&(dx>1.5); O+=ras(A,bv,mb,mous,den(1500,150),lambda f_,q,dx,c,R:(np.array([c*(.9+dx/60),-.10,-.42+.004*dx]),R.uniform(.007,.013),R.uniform(.0012,.0034)),'moustache')
    # la barbiche : des mèches du menton réunies en pointe
    R=np.random.default_rng(7); S_=[]; n=24 if FIN else 13; z=lambda f_,q,dx,p:((dx<np.interp(f_[:,1],[545,556,575,600,622,650],[15,13,24,52,56,40]))&(f_[:,1]>547)&(f_[:,1]<650)&(q[:,0]<1375))
    for p,no,f_,q in _racines(A,z,den(360,80),R):
        dx=(f_[0]-INFO['mag-arcaniste']['milieu']); w=float(np.clip((q[0]-1282)/90,0,1)); hb=R.uniform(660,716) if f_[1]>575 else R.uniform(600,640); fin_=q_(dx*np.interp(hb,[600,660,716],[.8,.34,.06]),hb,np.interp(hb,[600,660,716],[1268,1274,1286])+w*np.interp(hb,[600,660,716],[60,34,6])); a=p+no*.0045+P3(0,-.001,-.008); f0=R.uniform(0,6.3); G=[]
        for k in range(n): t=k/(n-1); G.append((1-t)**2*(p-no*.0008)+2*t*(1-t)*a+t*t*fin_+P3(.0010*math.sin(t*9+f0),.0010*cos(t*8+f0),0)*float(st(t,.1,.4)))
        S_+=touffe(np.array(G),R,20 if FIN else 6,.0021,RAY()*.85,serre=.25,folie=.0008,fous=.12)
    return O+[brins(A,'barbiche',S_,mb)]
def tressee(A,X,mat,casque,barbe_=True):
    bv=nue_(A); s=_ech(A); c=(255,1520); K=[]; O=[]
    for k in(1,-1):
        for j,(pts,l0,l1) in enumerate(((((1282,140,54),(1325,104,52),(1385,82,50),(1450,68,48),(1530,62,48),(1610,70,48),(1680,98,48),(1730,145,46),(1756,205,42),(1760,275,36),(1748,345,28)),13,20),(((1345,176,118),(1395,140),(1460,122),(1530,118),(1600,126),(1655,152),(1700,198),(1728,258),(1740,325,64),(1738,385,40)),12,19),(((1420,285),(1475,246),(1540,236),(1600,244),(1650,268),(1690,312),(1712,362),(1722,412,50)),11,17))):
            q=ligne(A,bv,pts,k,.0048,centre=c); K.append(q[0]); O+=natte(A,'natte',*q,lambda u,l0=l0,l1=l1:s*np.interp(u,[0,.15,.6,1],[l0*.6,l0,l1,l1*.9]),mat,pas=4.4,dens=.8,graine=1+j+3*(k>0),phase=k*.8+j,fous=.09)
    O+=rang(A,bv,mat,K,_zone(A),den(16000,1400),haut=.0040,avance=1.1,portee=.080)
    # le chignon bas : une grosse natte enroulée sur elle-même contre la nuque
    q_=_lieu(A); ce=q_(0,452,1742); h=bv.ray_cast(V((0,ce[1]+.3,ce[2])),V((0,-1,0))); ce[1]=max(ce[1],(h[0][1] if h[0] is not None else ce[1])+.006); ax=_nrm(P3(0,1,-.18)); e1=P3(1,0,0); e2=np.cross(ax,e1); C=[]; N=[]
    for t in np.linspace(0,1,70): a=2*pi*1.72*t+.5; r=s*np.interp(t,[0,.12,.5,1],[74,72,54,8]); d=e1*cos(a)+e2*math.sin(a); C.append(ce+d*r+ax*s*np.interp(t,[0,.55,1],[2,26,44])); N.append(ax*.85+d*.5)
    O+=natte(A,'chignon',np.array(C),np.array(N),lambda u:s*np.interp(u,[0,.1,.6,1],[20,29,29,20]),mat,pas=4.4,dens=1.1,graine=21,fous=.10); co=boule_('chignon-coeur',(0,0,0),1.,mat_noir(),(1,1,1),3); r=s*62; T_=np.eye(4); T_[:3,0],T_[:3,1],T_[:3,2],T_[:3,3]=e1*r,e2*r,ax*s*26,ce; co.data.transform(M(T_.tolist())); O.append(lie(co,A['arm'],'head'))
    R=np.random.default_rng(6); L_=[]
    for p,no,f_,q in _racines(A,lambda f_,q,dx,p:_dedans(q,P_('1400,300 1440,300 1500,390 1480,420 1450,400')),den(80,12),R): L_.append((couche_(bv,p,np.array([0,.30+R.normal(0,.2),-1.]),R.uniform(.012,.040),lambda t:.0012+.0035*t*R.random(),10,R,.12),(.00034 if FIN else .0012)*.8,R.uniform(.2,.8)))
    return O+[brins(A,'folles',L_,mat)]
def moustachu(A,X,mat,casque,barbe_=True):
    bv=nue_(A); q_=_lieu(A); s=_ech(A); T_=[mat,poil_('argent_n',(.400,.372,.330)),poil_('charbon_n',(.075,.068,.062))]; pa=(.46,.34,.20); z0=_zone(A); fav=lambda f_,q,dx,p:_dedans(q,P_('1500,300 1470,370 1440,430 1446,500 1510,522 1572,506 1600,440 1578,380 1588,300 1560,255 1530,262')); cot=lambda f_,q,dx,p:z0(f_,q,dx,p)&~fav(f_,q,dx,p)
    O=peignes(A,bv,T_,cot,den(1300,190),8 if FIN else 4,lambda p,no,f_,q,R:(np.array([0,.60+R.normal(0,.12),-.8+R.normal(0,.10)]),R.uniform(.012,.024),R.uniform(.0010,.0034),.0003,.4,.2),casque=casque,parts=pa,ecart=.0034,serre=.05,fous=.10)
    if not barbe_: return O
    def fr(p,no,f_,q,R): g=float(st(q[1],300,430)); c=np.sign(p[0]) or 1; return no*(.55+.20*g)+np.array([c*.05,-.05+R.normal(0,.25),-.55]),R.uniform(.60,1.10)*(.011+.015*g),R.uniform(.0014,.0028),.014,.35
    O+=bouffe(A,T_,fav,den(950,150),11 if FIN else 4,fr,parts=(.44,.40,.16),ecart=.0026,serre=.08)
    for k in(1,-1):   # la moustache en guidon : elle part sous le nez, descend le long de la joue et remonte en boucle
        C=[q_(k*a,b,c) for a,b,c in((3,404,1266),(26,412,1257),(55,424,1258),(88,438,1272),(120,448,1296),(148,449,1326),(168,438,1352),(178,420,1370),(176,404,1380),(164,395,1384),(152,398,1384))]; r=lambda u:s*float(np.interp(u,[0,.08,.25,.45,.62,.75,.88,1],[11,18,21,19,13,9,6,2.5])); O+=faisceau(A,T_,np.array(C),r,den(1500,190),graine=11+k,depart=(0,.42),long_=(.45,1.),parts=(.40,.34,.26),vague=.0007,plat=.85,fous=.20)
    return O+sourcils(A,poil_('sourcil_n',(.060,.050,.044)),((20,246),(45,232),(75,216),(105,211),(135,216),(152,232)),12,den(900,110),(.008,.014))
# ---- les Samouraïs
def chignon_haut(A,X,mat):
    """le samouraï : cheveux noirs tirés vers un chignon lié haut derrière le crâne"""
    bv,E=crane_(A); q_=_lieu(A); s=_ech(A); no_=q_(0,118,1648); O=tire(A,bv,mat,_zone(A),no_,q_(0,330,1445),den(17000,1500),gonfle=1.35,oreille=E); ax=_nrm(q_(0,78,1700)-no_)
    O+=cordon(A,X,no_+ax*.006,ax,s*36,5,.0030)
    C=[no_-ax*.006,no_+ax*.012,q_(0,60,1712),q_(0,48,1752),q_(0,78,1786),q_(0,122,1780),q_(0,146,1742),q_(0,138,1706)]; r=lambda u:s*float(np.interp(u,[0,.12,.35,.6,.85,1],[33,34,52,54,38,14])); O+=faisceau(A,[mat],np.array(C),r,den(5200,420),graine=5,depart=(0,.05),long_=(.70,1.),nom='chignon',vague=.0012,suit=True,fous=.05); R=np.random.default_rng(8); L_=[]
    for p,no,f_,q in _racines(A,lambda f_,q,dx,p:_dedans(q,P_('1440,350 1456,404 1474,482 1490,420 1504,366 1470,330')),den(700,60),R): L_.append((couche_(bv,p,np.array([0,.10+R.normal(0,.12),-1.]),R.uniform(.010,.026),lambda t:.0010+.0022*t*R.random(),9,R,.10),(.00036 if FIN else .0013),R.uniform(.1,.7)))
    return O+[brins(A,'tempes',L_,mat)]
def queue_haute(A,X,mat):
    """l'archère : cheveux noirs tirés en queue de cheval haute, qui retombe jusqu'au milieu du dos ; deux mèches libres au front"""
    bv,E=crane_(A); q_=_lieu(A); s=_ech(A); no_=q_(0,84,1560); O=tire(A,bv,mat,_zone(A),no_,q_(0,330,1450),den(17000,1500),gonfle=1.7,oreille=E); ax=_nrm(q_(0,44,1625)-no_); O+=cordon(A,X,no_+ax*.006,ax,s*34,4,.0034,mat=mat_noir())
    C=horsdos(bv,[no_-ax*.006,no_+ax*.014,q_(0,34,1650),q_(0,50,1710),q_(0,130,1755),q_(0,280,1775),q_(0,480,1780),q_(0,700,1780),q_(0,900,1770)],lambda u:.020); r=lambda u:s*float(np.interp(u,[0,.06,.2,.5,.8,1],[30,32,52,58,44,8])); O+=faisceau(A,[mat],C,r,den(5600,460),graine=5,depart=(0,.05),long_=(.72,1.),nom='queue',vague=.0014); R=np.random.default_rng(8); S_=[]; n=24 if FIN else 13
    for k in(1,-1):
        for j in range(7):
            a=q_(k*R.uniform(88,112),R.uniform(236,262),R.uniform(1290,1306)); h=bv.find_nearest(V(a)); p=np.array(h[0]); no=np.array(h[1]); fz=R.uniform(470,760); fx=k*np.interp(fz,[470,760],[150,176])+R.normal(0,8); G=[]
            for i in range(n):
                t=i/(n-1); v=250+(fz-250)*t; q=q_(k*np.interp(v,[250,330,420,520,640,800],[104,140,160,164,160,168])*1.0+k*6*math.sin(t*7+j)+R.normal(0,.4),v,np.interp(v,[250,330,420,520,640,800],[1300,1306,1322,1340,1352,1356])+6*cos(t*6+j)); g,no2,_,_=bv.find_nearest(V(q)); d=(q-np.array(g))@np.array(no2); q=q+np.array(no2)*max(0,.0030-d); G.append(q*(1-(1-t)**8)+p*(1-t)**8)
            S_+=touffe(np.array(G),R,16 if FIN else 5,.0010,RAY()*.9,serre=.3,folie=.0009,fous=.12)
    return O+[brins(A,'devant',S_,mat)]
def vieux_maitre(A,X,mat,barbe_=True):
    """le vieux maître : cheveux blancs en chignon, longue moustache tombante, barbiche en pointe, sourcils broussailleux"""
    bv,E=crane_(A); q_=_lieu(A); s=_ech(A); no_=q_(0,112,1560+0); O=tire(A,bv,mat,_zone(A),no_,q_(0,310,1440),den(17000,1500),gonfle=1.5,oreille=E); ax=_nrm(q_(0,80,1600)-no_); ce=q_(0,86,1602); R=np.random.default_rng(5); e1=P3(1,0,0); e2=np.cross(ax,e1); ra=np.array([.034,.034,.026]); L_=[]; N_=24 if FIN else 13
    for _ in range(den(5200,460)):
        c0=R.uniform(-.75,.97); th=math.acos(c0); f0=R.uniform(0,2*pi); et=R.uniform(.88,1.); to=R.uniform(1.6,3.4); dr=R.normal(.30,.10); gr=.5+.5*math.sin(th*13+f0); G=[]
        for k in range(N_): t=k/(N_-1); a=f0+to*t; h=th-dr*t; k_=et*(1+.035*(gr-.5)+.02*math.sin(a*2+th*3)); G.append(ce+e1*(math.sin(h)*cos(a)*ra[0]*k_)+e2*(math.sin(h)*math.sin(a)*ra[1]*k_)+ax*(cos(h)*ra[2]*k_))
        L_.append((np.array(G),(.00037 if FIN else .0016)*R.uniform(.7,1.15),float(np.clip(.12+.55*gr+R.normal(0,.16),0,1))))
    O.append(brins(A,'chignon',L_,mat)); b=boule_('chignon-coeur',(0,0,0),1.,mat.copy() if 0 else mat_noir(),(1,1,1),4); T_=np.eye(4); T_[:3,0],T_[:3,1],T_[:3,2],T_[:3,3]=e1*ra[0]*.90,e2*ra[1]*.90,ax*ra[2]*.90,ce; b.data.transform(M(T_.tolist())); O.append(lie(b,A['arm'],'head'))
    if not barbe_: return O
    for k in(1,-1):
        C=[q_(k*a,b,c) for a,b,c in((4,488,1214),(30,494,1206),(62,510,1208),(92,540,1222),(108,580,1238),(114,630,1250),(112,690,1258),(106,750,1262))]; r=lambda u:s*float(np.interp(u,[0,.06,.2,.4,.7,1],[8,14,15,12,8,1.5])); O+=faisceau(A,[mat],np.array(C),r,den(950,130),graine=11+k,depart=(0,.34),long_=(.45,1.),vague=.0008,plat=.7)
    C=[q_(0,b,c) for b,c in((556,1222),(580,1222),(620,1216),(670,1212),(730,1216),(800,1226))]; r=lambda u:s*float(np.interp(u,[0,.10,.3,.55,.85,1],[9,20,36,30,14,2])); O+=faisceau(A,[mat],np.array(C),r,den(1700,190),graine=3,depart=(0,.30),long_=(.40,1.),nom='barbiche',vague=.0010,plat=.8)
    return O+sourcils(A,mat,((34,306),(60,300),(100,293),(140,287),(172,292)),11,den(800,100),(.012,.024),(.75,.9))
def chevelure(A,X,casque=None,barbe_=True):
    nom=A['vis']['nom']
    if nom[:4]=='jun-': import poils_jungle; return poils_jungle.chevelure(A,X,casque,barbe_)
    mat=poil_(*COULEUR[nom])
    if nom[:4]=='mag-': return {'mag-garde':blond,'mag-arcaniste':roux,'mag-messagere':tressee,'mag-alchimiste':moustachu}[nom](A,X,mat,casque,barbe_)
    return vieux_maitre(A,X,mat,barbe_) if nom=='sam-maitre' else (chignon_haut if nom=='sam-samourai' else queue_haute)(A,X,mat)
