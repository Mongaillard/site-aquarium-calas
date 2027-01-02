# jaguar_harnais.py : le harnais du jaguar des Océlans, mesuré sur l'image de référence : grand collier de jade taillé, soleil d'or, selle capitonnée, tapis brodé, cordes et plumes.
from boreens_betes import *; from boreens_betes import _joint
from jungle import plumes,franges,bro_uv,plume_m,tisse_
from fauves import dos_,au_flanc
from samourais import corde,gland
from harnais import borde as lisere_,bande
from jungle_taille import *
U_=lambda v:np.array(v,float)/np.linalg.norm(v)
def matieres_harnais(X):
    X.sculpte=sculpte_m('sculpte-j'); X.sellerie=sculpte_m('sellerie-j',pierre=.62,grain=.0016); X.b_tapis=tisse_('b_tapis_j','jun-tapis'); X.pl_bt=plume_m('plume_bt',tuple(x*1.25 for x in BLEU_S),(.33,.21,.12)); X.pl_ib=plume_m('plume_ib',(.60,.56,.49),tuple(x*1.2 for x in BLEU_S)); X.pl_t=plume_m('plume_t',(.42,.30,.19),(.10,.055,.030)); X.turq=etoffe('turquoise_j',(.010,.120,.235),1.,ombre=(.35,.4,.45),ech=9,rug=.8); X.bleu_h=etoffe('bleu_h',tuple(x*.62 for x in BLEU_S),1.05,ombre=(.42,.34,.30),ech=7,rug=.9)
# ---- le grand collier
C0,NN,DD=np.array((.760,1.387)),U_((.615,.788)),U_((.788,-.615))      # le plan du bord haut, sa normale (vers la tête), sa pente (vers le poitrail)
LARG=lambda a:.060+.210*((1+np.cos(a))/2)**1.2
def collier_jade(H,X):
    """le jade en petites pierres taillées dans sa bordure d'or, les clefs carrées, le soleil, les pendeloques"""
    na,nt_=145,19; an=np.linspace(-pi,pi,na); tv=np.linspace(0,1,nt_); P=np.zeros((nt_,na,3)); N=np.zeros_like(P)
    for j,t in enumerate(tv):
        for i,a in enumerate(an):
            c=C0-NN*t*LARG(a); d=np.array([sin(a),-DD[0]*cos(a),DD[1]*cos(a)]); o=P3(0,-c[0],c[1])+d*1.2; h=H['bv'].ray_cast(V(o),V(-d)); q=np.array(h[0]) if h[0] is not None else o-d*.95; nv=np.array(h[1]) if h[0] is not None else d; P[j,i]=q; N[j,i]=nv if nv@d>0 else -nv
    for _ in range(9):
        for A in(P,N): A[:,1:-1]=(A[:,:-2]+2*A[:,1:-1]+A[:,2:])/4; A[1:-1]=(A[:-2]+2*A[1:-1]+A[2:])/4; m=(A[:,1]+A[:,-2])/2*.5+A[:,0]*.5; A[:,0]=A[:,-1]=m
    N=unit(N.reshape(-1,3)).reshape(P.shape); P=P+N*.020
    pas=.0024 if FIN else .0062; ma=int(1.95/pas); mv=int(.27/pas*.8); from scipy.ndimage import map_coordinates; ia,iv=np.meshgrid(np.linspace(0,na-1,ma),np.linspace(0,nt_-1,mv)); f=lambda A:np.stack([map_coordinates(A[...,k],[iv,ia],order=1) for k in range(3)],-1); Q,M_=f(P),f(N); M_=unit(M_.reshape(-1,3)).reshape(Q.shape); aa=np.interp(ia,range(na),an); W_=LARG(aa); Vv=iv/(nt_-1)*W_
    du=np.linalg.norm(np.diff(Q,axis=1),axis=2); Uu=np.c_[np.zeros(mv),np.cumsum(du,1)]; Uu=Uu-Uu[:,[ma//2]]; hj,Cj=appareil(Uu,Vv+.004,.036,(.038,.090),11); Hh=hj+.0015; Cc=Cj; Me=np.zeros(Uu.shape); Lb=W_-Vv      # Lb : la distance au bord bas
    def pose(d,l,h,gorge=True):
        nonlocal Hh,Cc,Me
        z=ciselee(d,l,h,gorge); q=d<0; Hh=np.where(q,np.maximum(z+.003,Hh*.2),Hh); Cc=np.where(q[...,None],or_teinte(z,h,Uu,Vv),Cc*(.45+.55*st_(d,0,.007))[...,None]); Me=np.where(q,1.,Me)
    maillon=lambda p:np.where(np.abs(np.mod(Uu/p,1)-.5)>.488,1.,0.)      # le bord d'or est fait de plaques : un trait à chaque raccord
    for d,l,p in((np.abs(Vv-.0085)-.0095,.019,.118),(np.abs(Lb-.0095)-.0105,.021,.135)): pose(np.maximum(d,-1),l,.0105); Hh=np.where((d<0)&(maillon(p)>0),Hh*.35,Hh); Cc=np.where(((d<0)&(maillon(p)>0))[...,None],OR_S*.4,Cc)
    lc=.0185; g=np.sign(Uu)+(Uu==0); x=np.abs(Uu); w=W_
    pose(barre_(x,Vv,[(.086,.010),(.086,.068),(.026,.068),(.026,.038),(.055,.038)],lc),lc,.0135); pose(barre_(x,Vv,[(.0,.010),(.0,.030)],lc*.8),lc*.8,.0125)
    c1=.200; pose(barre_(x-c1,Lb,[(-.052,.010),(-.052,.076),(.046,.076),(.046,.034),(-.012,.034),(-.012,.050)],lc),lc,.0135)
    j0=mv//2; c2=abs(np.interp(62*pi/180,aa[j0],Uu[j0])); pose(barre_(x-c2,Vv,[(-.066,.012),(-.066,.062),(.0,.062),(.0,.104),(-.052,.104),(-.052,.140),(.050,.140),(.050,.086)],lc),lc,.0140)
    c3=abs(np.interp(118*pi/180,aa[j0],Uu[j0])); pose(np.maximum(np.abs(x-c3)-.030,np.abs(Vv-w/2)-w*.52),.05,.0120)
    pose(barre_(x,Lb,[(0,-.02),(0,.052)],.040),.040,.0150)      # la patte d'or sous le soleil
    G=Q+M_*Hh[...,None]; bas=Q-M_*.006; vs=np.concatenate([bas[:1],G,bas[-1:]]); o=grille('collier-jade',[[tuple(p) for p in l] for l in vs],X.sculpte); C_=np.concatenate([Cc[:1]*.4,Cc,Cc[-1:]*.4]); Mm=np.concatenate([Me[:1],Me,Me[-1:]]); teinte_(o,C_,Mm); O=[coud(H,o)]
    def pt(a,t,d=0.): i=np.interp(a,an,range(na)); j=t*(nt_-1); f=lambda A:np.array([map_coordinates(A[...,k],[[j],[i]],order=1)[0] for k in range(3)]); n_=U_(f(N)); return f(P)+n_*d,n_
    p,n=pt(0.,.555,.006); so=soleil_calme(X,.108); y=-V(n); z=V((0,0,1)); z=(z-y*z.dot(y)).normalized(); x_=y.cross(z); so.data.transform(M(((x_[0],y[0],z[0],p[0]),(x_[1],y[1],z[1],p[1]),(x_[2],y[2],z[2],p[2]),(0,0,0,1)))); O.append(coud(H,so))
    # les pendeloques : l'anneau, la cloche d'or, puis le gland ou les plumes
    D=dos_(H); fv=voisins(D); L_={}; Q_=[]; Gl=[]
    def pend(p,quoi,l=.27,n_=(0,-1,.05),gl=.105):
        h=H['bv'].ray_cast(V((p[0],-1.9,p[2]-.17)),V((0,1,0)))[0]; d=U_([p[0]*.15,min(.05,(h.y-.030-p[1])) if h else 0,-.17]); Q_.append(tube('anneau',[tuple(p+d*.012+P3(.0125*cos(a),0,.0125*sin(a))) for a in np.linspace(0,2*pi,15)[:-1]],.0030,X.or_,ferme=True,res=2)); b=revolution('cloche',[(.004,0),(.0095,-.004),(.0065,-.009),(.0150,-.022),(.0155,-.032),(.0105,-.040),(.0125,-.045),(.0125,-.051),(.0088,-.054)],X.or_,18); b.data.transform(M.Translation(V(p+d*.022))@V((0,0,-1)).rotation_difference(V(d)).to_matrix().to_4x4()); Q_.append(b); e=p+d*.070
        if quoi=='gland': Gl.append(gland(X,tuple(e),tuple(d),l=gl,r=.0175,mat=X.bleu_j,bague=False))
        else:
            for mt,dx,ll,dec in quoi: L_.setdefault(mt,[]).append((e+P3(dx*.18,-dec,.004),U_(d+P3(dx,0,0)),n_,ll,.033,.05))
    for a,q in((-.40,'gland'),(-.19,(('pl_bt',-.02,.250,.004),('pl_t',-.12,.205,-.004))),(0.,(('pl_ib',.0,.235,.008),('pl_b',.05,.315,-.004))),(.19,(('pl_bt',.03,.255,.004),('pl_t',.11,.215,-.004))),(.40,'gland')): p,_=pt(a,1.,.004); pend(p+P3(0,0,-.006),q)
    for g_ in(1,-1): p,_=pt(g_*70*pi/180,1.,.010); Gl.append(gland(X,tuple(p+P3(0,0,-.010)),(0,0,-1),l=.085,r=.014,mat=X.bleu_j)); 
    O.append(coud(D,_joint('perles',Q_),fv)); O.append(coud(D,_joint('glands',Gl),fv)); O+=[plumes('plumes-'+k,l,getattr(X,k),3+i,poids=fv,A=D,pointue=True) for i,(k,l) in enumerate(L_.items())]; return O
# ---- la selle, ses étoffes, ses cordes
def flanc(H,k,s,z,dec):
    h=H['bv'].ray_cast(V((k*1.2,-s,z)),V((-k,0,0))); n=np.array(h[1]) if h[0] is not None else P3(k,0,0); n=n if n[0]*k>0 else -n; n=U_(n*np.array([1,1,.4])); return (np.array(h[0]) if h[0] is not None else P3(k*.1,-s,z))+n*dec
def etoffes_j(H,X,seul=False):
    """la housse usée sous la selle, puis le tapis brodé du camp et sa frange ; seul : le tapis sans la housse, plus court, pour la bête qui court sans cavalier"""
    bas=.56 if seul else .735
    D=dos_(H); c=D['coupe']; f=voisins(D); O=[]; n,m=(34,61) if FIN else(18,37); g=[]
    for i in range(n):
        s=-.060+.520*i/(n-1); l=.60+.022*sin(i*1.3)+.016*sin(i*2.9+1); g.append([c.point(s,v*l,.017+.004*sin(i*.9+v*9)*abs(v)) for v in np.linspace(-1,1,m)])
    if not seul: o=drape(H,'housse',g,X.bleu_h,f,.009); lisere_(o,n,m,[X.or_],lambda i,j:int(i>=n-1 or j<1 or j>=m-1)); O.append(o)
    for k in(1,-1):
        n,m=(30,44) if FIN else(16,22); G=[]
        for j in range(m):
            b=j/(m-1); G.append([c.point(.062-.420*i/(n-1)-.018*b,k*((bas-.075*i/(n-1))*b),(.012 if seul else .028)+.010*b*b*(1+sin(i*30/n*.8+k))) for i in range(n)])
        o=drape(H,'tapis',G,X.b_tapis,f,.010); bro_(o,[((1-i/(n-1)) if k<0 else i/(n-1),1-j/(m-1)) for j in range(m) for i in range(n)]); O.append(o); B=np.array(G[-1]); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(B,axis=0),axis=1))]; e=np.linspace(0,s[-1],int(s[-1]/.0052)); E=np.stack([np.interp(e,s,B[:,q]) for q in range(3)],1)
        O.append(franges(D,E+[0,0,.014],.125,X.frange,poids=f,graine=4+k)); O.append(franges(D,E[::2]+[k*.004,0,.012],.115,X.frange,poids=f,graine=14+k)); O.append(coud(D,tube('galon',[tuple(p+P3(k*.004,0,.008)) for p in B],.0052,X.frange,res=2),f))
    return O
CUIR_S,CUIR_C=np.array((.034,.017,.011)),np.array((.082,.038,.022))
def selle_j(H,X):
    """la selle : un large cadre de cuir ciselé, relevé devant et derrière, le siège capitonné du camp"""
    c=H.setdefault('coupe',Coupe(H)); tr=lambda p:{'pelvis':1.}; n,m=(74,111) if FIN else(30,45); us,vs_=np.linspace(0,1,n),np.linspace(-1,1,m); G=np.zeros((n,m,3)); L_=np.zeros((n,m)); K=np.zeros((n,m))
    for i,u in enumerate(us):
        s=.455-.660*u; le=.375-.235*abs(2*u-1.0)**2.6; av,ar=float(st(u,.62,1.)),float(st(1-u,.60,1.))
        for j,v in enumerate(vs_):
            k=max(0.,1-abs(v)**2.1); p=c.point(s,v*le,.030); p[2]+=k*(.006+.070*ar**1.25+.080*av**1.25); p[1]+=-(.050*ar-.055*av)*k; G[i,j]=p; L_[i,j]=v*le
    A=np.zeros((n,m)); dv=np.linalg.norm(np.diff(G,axis=1),axis=2); q=np.c_[np.zeros(n),np.cumsum(dv,1)]; lat=np.minimum(q,q[:,-1:]-q); du=np.linalg.norm(np.diff(G,axis=0),axis=2); r=np.r_[np.zeros((1,m)),np.cumsum(du,0)]; lon=np.minimum(r,r[-1:]-r); d=np.minimum(lat*.98,lon*1.25); x=q-q[:,[m//2]]; y=r-.35      # d : la distance au bord
    T=np.gradient(G,axis=0); B=np.gradient(G,axis=1); N=np.cross(T,B); N=unit(N.reshape(-1,3)).reshape(G.shape); N=np.where((N[...,2:]+.6*np.abs(N[...,:1])*0)<0,-N,N); lb=.098
    bo=st_(lb+.008-d,0,.016); rouleau=.021*np.sin(np.clip(d/lb,0,1)*pi)**.55; fil=.0035*np.exp(-((d-.016)/.0035)**2)+.0035*np.exp(-((d-lb+.018)/.0035)**2); mo=.0030*np.sin((x+y)*150+2.2*np.sin(y*46))*np.sin((x-y)*150+2.2*np.sin(x*46))*st_(d,.022,.030)*(1-st_(d,lb-.032,lb-.024)); los=np.abs(np.sin((x+y)*pi/.094))**.5*np.abs(np.sin((x-y)*pi/.094))**.5; si=.004+.021*los*st_(d,lb,lb+.03)
    h=bo*(rouleau+fil+mo+.006)+(1-bo)*si; P=G+N*h[...,None]; b=bruit2(x,y,.03,5,4)[...,None]; cu=CUIR_S*(1-st_(mo,-.001,.0022)[...,None])+CUIR_C*st_(mo,-.001,.0022)[...,None]; cu=cu*(1+.30*b)*(1+.9*np.exp(-((d-.004)/.006)**2))[...,None]; bl=np.array(BLEU_S)*.92*(.34+.76*los)[...,None]*(1+.18*b); C=cu*bo[...,None]+bl*(1-bo)[...,None]; li=np.exp(-((d-lb-.002)/.0042)**2)>.45; C=np.where(li[...,None],OR_*.75,C); P=np.where(li[...,None],P+N*.004,P)
    o=grille('selle',[[tuple(p) for p in l] for l in P],X.sellerie); teinte_(o,np.clip(C,.002,1),li.astype(float)); e=o.modifiers.new('e','SOLIDIFY'); e.thickness=.018; e.offset=-1; O=[coud(H,maille(o),tr)]
    # le quartier de cuir qui dépasse derrière, l'étrivière, sa boucle d'or et l'étrier carré
    for k in(1,-1):
        O.append(coud(H,tube('jonc-selle',[tuple(P[i,0 if k<0 else -1]) for i in range(n)],.0085,X.cuirn,res=2),tr))
        s0=.150; zs=np.linspace(1.330,.865,26); pr=[flanc(H,k,s0,max(z,1.02),.052 if z>1.0 else .052)*np.array([1,1,0])+P3(0,0,z) for z in zs]; pr=np.array(pr); pr[:,0]=k*np.maximum.accumulate(np.abs(pr[:,0]))
        for _ in range(3): pr[1:-1]=(pr[:-2]+2*pr[1:-1]+pr[2:])/4
        la=.029; g=[[tuple(p+P3(k*(.004-.003*(abs(w)>.75)),w*la,0)) for w in np.linspace(-1,1,9)] for p in pr]; o=grille('etriviere',g,X.cuirn); e=o.modifiers.new('e','SOLIDIFY'); e.thickness=.009; e.offset=0; Z=[maille(o)]; Z+=[boule_('oeillet',tuple(pr[i]+P3(k*.007,0,0)),.0055,X.or_,(.5,1,1),1) for i in(9,12,15,18,21)]
        p=pr[1]+P3(k*.012,0,.004); pl=soleil_calme(X,.030,14,40); pl.data.transform(M.Rotation(k*pi/2,4,'Z')); pl.data.transform(M.Translation(V(p))); Z.append(pl); Z.append(tube('boucle',[tuple(pr[4]+P3(k*.010,a*.036,b*.028)) for a,b in((-1,-.7),(-1,.7),(-.7,1),(.7,1),(1,.7),(1,-.7),(.7,-1),(-.7,-1))],.0060,X.or_,ferme=True,res=3)); Z.append(boite('ardillon',*sorted((p[0]-k*.004,p[0]+k*.006)),p[1]-.030,p[1]+.030,p[2]-.032,p[2]+.032,X.or_,.004))
        e=pr[-1]+P3(k*.004,0,0); ha,la_=.185,.094; a_=[(-.022,.0),(-.030,-.020),(-.052,-.050),(-.078,-.100),(-.090,-.150),(-.092,-ha),(.092,-ha),(.090,-.150),(.078,-.100),(.052,-.050),(.030,-.020),(.022,.0)]; Z.append(tube('etrier',[tuple(e+P3(0,y_,z_)) for y_,z_ in a_],.0098,X.or_,ferme=True,res=3)); Z.append(boite('semelle',*sorted((e[0]-.034,e[0]+.034)),e[1]-.088,e[1]+.088,e[2]-ha-.010,e[2]-ha+.012,X.or_,.005)); O.append(coud(H,_joint('etrier',Z),tr))
        # la bricole : du collier à la selle, la plaque d'or gravée, la plume à l'anneau
        a,b=np.array((.725,1.395)),np.array((.330,1.165)); R_=[(P3(k*1.2,-(a[0]+(b[0]-a[0])*t),a[1]+(b[1]-a[1])*t),P3(-k,0,0)) for t in np.linspace(0,1,24)]; O+=courroie(H,X,R_,.046,X.cuirn,.026,.009); q=[r_ for r_,t in zip(R_,np.linspace(0,1,24)) if .02<t<.60]; O+=courroie(H,X,q,.040,X.or_,.036,.008)
        for t in(.05,.57): w=a+(b-a)*t; pl=soleil_calme(X,.030,14,40); O.append(au_flanc(H,X,pl,k,w[0],w[1],.040))
    O.append(bande(H,'sangle',(0,-.150,1.),(0,1,.02),.062,X.cuirn,.016,lambda C_,D_:(np.abs(-C_[:,1]-.150)<.12)&(C_[:,2]<1.05),groupes=('body',),epais=.008)); return O
def cordes_j(H,X):
    """la corde de chanvre à deux tours, ses nœuds, les glands turquoise et les bouquets de plumes de la croupe"""
    D=dos_(H); f=voisins(D); O=[]
    for k in(1,-1):
        G=lambda L__,dec=.058:[flanc(H,k,s,z,dec) for s,z in L__]; kn=np.array((.345,1.225)); ar=np.array((-.400,1.385))
        O.append(coud(D,corde('corde',G([(.452,1.500),(.440,1.420),(.415,1.340),(.380,1.270),(.345,1.225)]),.0125,X.chanvre),f)); O.append(coud(D,corde('corde',G([(.425,1.500),(.412,1.420),(.388,1.340),(.362,1.280),(.345,1.225)]),.0110,X.chanvre),f))
        for e_ in(0,.026): O.append(coud(D,corde('corde',G([(.345,1.225),(.250,1.205-e_),(.150,1.190-e_),(.020,1.185-e_),(-.110,1.205-e_),(-.220,1.250-e_),(-.320,1.318-e_*.8),(-.400,1.385)],.062+e_*.1),.0125,X.chanvre),f))
        def noeud(c_,r): q=flanc(H,k,c_[0],c_[1],.070); return _joint('noeud',[corde('n',[tuple(q+P3(k*r*.45*sin(2*a+w),r*(1.+.18*cos(3*a))*cos(a+w),r*.92*sin(a-.4*w))) for a in np.linspace(0,2*pi,21)[:-1]],.0125,X.chanvre,ferme=True) for w in(0,1.05,2.1)]+[boule_('coeur',tuple(q),r*.72,X.chanvre,(.75,1,1),2)]),q
        n1,q1=noeud(kn,.040); n2,q2=noeud(ar,.034); O+=[coud(D,n1,f),coud(D,n2,f)]
        pend=lambda q,dz,ds=0.:flanc(H,k,-q[1]+ds,q[2]-dz,.060)
        O.append(coud(D,corde('bout',[tuple(q1),tuple(pend(q1,.10,-.05)),tuple(pend(q1,.20,-.085)),tuple(pend(q1,.30,-.095))],.0105,X.chanvre),f)); Z=[]
        for ds,dz,l,mt in((.030,.060,.190,X.turq),(-.004,.070,.215,X.bleu_j),(-.030,.062,.175,X.turq)): a_=pend(q1,dz,ds); b_=pend(q1,dz+.15,ds*1.5); Z+=[corde('b',[tuple(q1),tuple(a_)],.0060,X.chanvre),gland(X,tuple(a_),tuple(b_-a_),l=l,r=.0165,mat=mt)]
        O.append(coud(D,_joint('glands-n',Z),f)); L_={}; Z=[]
        for ds,mt,l in((.055,'pl_b',.270),(.028,'pl_ib',.290),(-.010,'pl_bt',.330),(-.050,'pl_b',.285),(-.078,'pl_bt',.250)):
            a_=pend(q2,.075,ds); b_=pend(q2,.26,ds*1.7); d=U_(b_-a_); Z+=[corde('b',[tuple(q2),tuple(a_)],.0052,X.chanvre),revolution('douille',[(.0060,0),(.0110,-.003),(.0110,-.012),(.0085,-.015),(.0115,-.019),(.0115,-.030),(.0070,-.034)],X.or_,14)]; Z[-1].data.transform(M.Translation(V(a_))@V((0,0,-1)).rotation_difference(V(d)).to_matrix().to_4x4()); L_.setdefault(mt,[]).append((a_+d*.026,d,(k,0,.1),l,.037,.05))
        a_=flanc(H,k,.480,1.205,.050); d=U_(flanc(H,k,.480,1.02,.050)-a_); Z.append(tube('anneau',[tuple(a_+P3(0,.015*cos(t),.015*sin(t))) for t in np.linspace(0,2*pi,15)[:-1]],.0034,X.or_,ferme=True,res=2)); L_.setdefault('pl_ib',[]).append((a_+d*.022,d,(k,0,.1),.255,.034,.04)); Z.append(boule_('perle',tuple(a_+d*.022),.0110,X.or_,n=2))
        O.append(coud(D,_joint('attaches',Z),f)); O+=[plumes(f'plumes-{n_}',l,getattr(X,n_),21+i,poids=f,A=D,pointue=True) for i,(n_,l) in enumerate(L_.items())]
    return O
