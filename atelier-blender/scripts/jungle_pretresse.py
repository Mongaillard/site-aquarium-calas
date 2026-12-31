# jungle_pretresse.py : la prêtresse au serpent des Océlans, mesurée sur son image : la longue robe de coton écru ouverte sur un jupon de plumes, le panneau aux temples d'or, le mantelet brodé bordé de plumes, le grand masque de jade,
# la couronne d'or à sept plaques et son éventail de longues plumes vertes ; en main, le bâton au serpent de jade et d'or. Son visage : peau_pretresse.py.
from jungle import *; from jungle import _joint,_poids,_axe
from jungle_colosse import matieres_colosse,tour_de,nappe_,dehors,medaille,carre_jade,masque_c
from jungle_guerrier import _bombe,OS_J
from jungle_lancier import lacets_j
from jungle_taille import sculpte_m,teinte_,bruit2,JADE,OR_,OR_S
from samourais import borde_attr
import visages; from poils_neufs import crane_,nue_,_lieu,_ech,_nrm,poil_
st=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1)); SOCLE_P=.1979; TETE_P=1.03
JV=np.array((.045,.128,.062)); JC=np.array((.115,.245,.120))
# ---- l'or gravé : une plaque, ses bords, ses signes
def _grave(U,V_,w,h,genre,bord=.0042):
    """le relief d'une plaque d'or de demi-côtés w et h : le jonc du bord, un signe taillé au milieu ; rend la hauteur (0 à 1)"""
    e=np.minimum(w-np.abs(U),h-np.abs(V_)); r=_bombe(e,bord*.8); x,y=U/w,V_/h; z=.55*r+.45*r*np.exp(-((e-bord*.55)/(bord*.42))**2); b=lambda x0,y0,x1,y1:st(np.minimum(np.minimum(x-x0,x1-x)*w,np.minimum(y-y0,y1-y)*h),-.0005,.0013); d=np.zeros(U.shape)
    for q in {0:[(-.62,-.62,.62,-.40),(.40,-.62,.62,.55),(-.62,.33,.62,.55),(-.62,-.20,-.40,.55),(-.62,-.20,.16,.02)],1:[(-.60,-.60,-.36,.60),(-.60,.36,.10,.60),(-.14,-.20,.10,.60),(-.14,-.20,.60,.02),(.36,-.60,.60,.02),(.36,.24,.60,.60)],2:[(-.62,.30,.62,.58),(-.62,-.58,.62,-.30),(-.62,-.58,-.36,.58),(.36,-.58,.62,.58)],3:[(-.66,-.60,-.42,.60),(-.18,-.60,.18,.60),(.42,-.60,.66,.60)],4:[]}[genre]: d=np.maximum(d,b(*q))
    return z+.55*d*(e>bord),e
def plaque_or(X,w,h,genre=0,ep=.0055,evase=0.,graine=1,bombe=0.):
    """une plaque d'or gravée, tournée vers -Y, posée en y=0 ; w et h : ses demi-côtés ; evase : plus large en haut"""
    n=44 if FIN else 16; u=np.sin(np.linspace(-1,1,n)*pi/2)*.4+np.linspace(-1,1,n)*.6; U,V_=np.meshgrid(u*w,u*h); H,e=_grave(U,V_,w,h,genre); b=bruit2(U,V_,.012,graine,3); g=bruit2(U,V_,.004,graine+5,3); K=np.clip(H,0,1.05); C=OR_S*.7*(1-K/1.05)[...,None]+OR_*(K/1.05)[...,None]*(1+.14*b+.10*g)[...,None]
    P=np.stack([U*(1+evase*V_/h)*(1+.004*b),-ep*(.35+.65*K)-.0004*b-bombe*(1-(U/w)**2),V_],-1); return dehors(nappe_('plaque-or',P,np.clip(C,.008,1),X.sculpte,np.ones((n+4,n+4)),jupe=np.stack([0*U,0*U+ep+.004,0*U],-1)),np.array([0,.03,0]))
def cabochon(X,r,ov=1.,e=.42,graine=2):
    """un cabochon de jade poli, tourné vers -Y"""
    na,nr=(40,14) if FIN else (18,6); a=np.linspace(0,2*pi,na+1)[:-1]; t=np.linspace(0,1,nr); T,Aa=np.meshgrid(t,a,indexing='ij'); x,z=T*r*np.cos(Aa),T*r*ov*np.sin(Aa); b=bruit2(x,z,.009,graine,4); y=-r*e*np.sqrt(np.clip(1-T**2.6,0,1)); C=(JV*(1+.40*b)[...,None]+JC*np.clip(b-.7,0,1)[...,None]*.7); return dehors(nappe_('jade',np.stack([x,y,z],-1),np.clip(C,.004,.7),X.jade_s,ferme=True),np.array([0,.03,0]))
def pose_o(o,p,lacet=0.,roulis=0.,tangage=0.):
    """tourné vers -Y au départ : roulis dans son plan, puis tangage, puis lacet, puis sa place"""
    o.data.transform(M.Translation(tuple(p))@M.Rotation(lacet,4,'Z')@M.Rotation(tangage,4,'X')@M.Rotation(roulis,4,'Y')); return o
# ---- la robe : elle tombe droit de la poitrine, s'ouvre en bas, plus courte devant
class Robe:
    """r(angle en degrés compté de face, hauteur) : le nu de la robe, sans ses plis ; bas(angle) : la hauteur de l'ourlet"""
    def __init__(s,A,tr,z1,rx=.345,ry=.290):
        from scipy.ndimage import gaussian_filter as gf; s.c=(0.,-.012); s.z1=z1; zc=A['mes']['zc']; T=Taille(tr,zc-.16,z1,c=s.c,flou=(1.,3.)); s.an=np.linspace(-180,180,145)[:-1]; s.zs=np.linspace(z1,.02,60); R=np.zeros((60,144)); a_=np.radians(s.an)-pi/2; el=1/np.sqrt((np.cos(a_)/rx)**2+(np.sin(a_)/ry)**2)
        for i,z in enumerate(s.zs): r=T.r(s.an,max(z,zc-.15)); R[i]=np.maximum(R[i-1]*.996,r) if i else r
        t=st(np.clip((zc+.12-s.zs)/(zc+.12-.10),0,1.15)**1.05,0,1.3); k=t[:,None]/st(1.,0,1.3); s.R=gf(R*(1-k)+np.maximum(el,R)*k,(1.5,2.5),mode=('nearest','wrap'))
        from scipy.interpolate import RectBivariateSpline as RB; q=s.R[::-1]; s.f=RB(s.zs[::-1],np.r_[s.an-360,s.an,s.an+360],np.c_[q,q,q],kx=1,ky=3,s=0)
    def r(s,a,z): return s.f.ev(np.clip(z,.02,s.z1),np.asarray(a,float))
    def p(s,a,z,d=0.): a=np.atleast_1d(np.asarray(a,float)); z=np.broadcast_to(np.asarray(z,float),a.shape); b=np.radians(a)-pi/2; r=s.r(a,z)+d; return np.stack([s.c[0]+r*np.cos(b),s.c[1]+r*np.sin(b),z],-1)
    def bas(s,a): a=np.abs((np.asarray(a,float)+180)%360-180); return .300-.055*st(a,14,24)-.125*st(a,22,80)-.010*st(a,80,180)
def poids_robe(A,x=1.,z0=None):
    zc=A['mes']['zc'] if z0 is None else z0; b_,h_=bas_(A),poids_buste(A)
    def f(q):
        k=float(st(q[2],zc-.07,zc+.09)); w={}
        if k<1:
            for b,v in b_(np.array([q[0]*x,q[1],q[2]])).items(): w[b]=w.get(b,0)+v*(1-k)
        if k>0:
            for b,v in h_(q).items(): w[b]=w.get(b,0)+v*k
        return w
    return f
def robe_pr(A,X,R):
    n,m=(40,216) if FIN else (22,120); np_=17; an=np.linspace(-180,180,m+1); G=[];E=[]; rg=np.random.default_rng(5); ph=rg.uniform(-.5,.5,np_+1); am=rg.uniform(.70,1.25,np_+1); zb=R.bas(an); k=(an+180)/360*np_; i_=np.floor(k).astype(int)%np_; v=np.abs(((k+.0)%1)-.5)*2; pli=(np.cos((k%1-.5)*2*pi)*.5+.5)**1.5*am[i_]-.42; pli*=1-.85*np.exp(-(an/15.)**4)
    for j in range(n):
        s=j/(n-1); z=R.z1+(zb-R.z1)*s; g=st(s,.18,1.)*.9+.10; d=.050*pli*g; q=np.stack([R.p(a,zz,dd)[0] for a,zz,dd in zip(an,z,d)]); q[:,2]+=.016*(1-np.clip(pli+.42,0,1))*st(s,.75,1.); q[-1]=q[0]; G.append(q)
    G=np.array(G); lg=np.concatenate([np.cumsum(np.linalg.norm(np.diff(G[::-1],axis=0),axis=2),axis=0)[::-1],np.zeros((1,m+1))]); u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(G[-1],axis=0),axis=1))]; u=u/u[-1]*round(u[-1]/.62)
    f=poids_robe(A); o=drape_ferme(A,'robe',G,X.coton_r,f,.0060); o.data.attributes.new('cuf','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array([(u[j],lg[i,j]/.100-.10,0) for i in range(n) for j in range(m+1)],'f4').ravel()); R.G=G; o['posee']=2; return o
def jupon(A,X,R):
    """sous l'ourlet : deux rangs de feuilles de plume vertes, les rouges par bouquets sur les côtés ; devant, elles s'arrêtent au-dessus des pieds"""
    f=poids_robe(A); rg=np.random.default_rng(12); V_,Ro=[],[]
    for n,e,l0 in((64,-.030,.205),(58,-.018,.170)):
        for i in range(n):
            a=(i+rg.uniform(-.25,.25)+(.5 if n==58 else 0))*360/n-180; b=abs(a); zb=float(R.bas(a)); bout=.150-.125*float(st(b,20,62)); h=zb+.050+rg.uniform(-.01,.014); l=(h-bout)*rg.uniform(.92,1.05)*(1. if n==64 else .84); p=R.p(a,h,e-.010*float(st(b,14,40)))[0]; q=R.p(a,max(.03,h-l),e+.012)[0]; no=nzv(nzv(P3_(p[0]-R.c[0],p[1]-R.c[1],0))+P3_(rg.uniform(-.35,.35),-.45 if b<120 else .3,0)); rouge=b>38 and math.sin(a*.115+1.1)>.15
            (Ro if rouge else V_).append((p,q-p,no,l,(.0215 if not rouge else .0150)*rg.uniform(.9,1.1),(rg.uniform(-.02,.08),rg.uniform(-.05,.05))))
            if rouge: a2=a+rg.uniform(1.6,2.8); p2=R.p(a2,h,e+.004)[0]; Ro.append((p2,R.p(a2,max(.03,h-l),e+.018)[0]-p2,no,l*.92,.0140,(.04,rg.uniform(-.06,.06))))
    return [plumes('plumes-jupon',V_[::2],X.pl_f_v,3,f,A,pointue='feuille'),plumes('plumes-jupon',V_[1::2],X.pl_f_c,23,f,A,pointue='feuille'),plumes('plumes-jupon',Ro,X.pl_f,4,f,A,pointue=True)]
def panneau(A,X,R,B,zh,zb,ec=.012):
    """le devant brodé, d'un seul tenant : étroit en haut, plus large au socle, sa frange au bas"""
    n,m=11,34; T=np.linspace(0,1,m); Z=zh+(zb-zh)*T; zs=zb+(zh-zb)*SOCLE_P; W=np.interp(Z,[zb,zs-.012,zs+.012,zh],[.126,.112,.106,.082]); XX=np.linspace(-1,1,n)[None]*W[:,None]; Y=np.array([[devant_(B,x,z) for x in l] for l,z in zip(XX,Z)])
    for i in range(m):
        if Z[i]<zc_(A)+.10: Y[i]=np.minimum(Y[i],[R.p(math.degrees(math.atan2(x,.25)),Z[i])[0][1]-.004 for x in XX[i]])
    Y=np.minimum.accumulate(Y,0); Y=np.minimum(Y,Y.min(1,keepdims=True)+.34*XX**2/.126); Y-=ec
    for _ in range(4): Y[1:-1]=np.minimum(Y[1:-1],(Y[:-2]+2*Y[1:-1]+Y[2:])/4)
    f=poids_robe(A,.30); o=drape(A,'etole',[[(XX[i,j],Y[i,j],Z[i]) for j in range(n)] for i in range(m)],X.b_robe,f,.0065); bro_(o,[((j/(n-1)),1-T[i]) for i in range(m) for j in range(n)]); o['posee']=1; F=frange_pan(A,o,.050,X.frange,n=n,pas=.0038); return [o,F]
def zc_(A): return A['mes']['zc']
# ---- le mantelet : l'étoffe brodée épouse les épaules, ses plaques d'or, ses deux rangs de plumes
def poids_mantelet(A):
    h_=poids_buste(A); kx=A['kx']
    def f(q):
        s='l' if q[0]>0 else 'r'; k=.80*float(st(abs(q[0]),.095*kx,.215*kx)); w={b:v*(1-k) for b,v in h_(q).items()}; w['clavicle_'+s]=k*.42; w['upperarm_'+s]=k*.58; return w
    return f
class Mantelet:
    """une nappe qui part du cou et descend de `larg` mètres (ou larg(angle en degrés)) sur la poitrine, les épaules et le dos ; p(angle, t) : le point, sa normale, le sens de la pente"""
    def __init__(s,A,BV,larg=.150,col=(.088,.096,.074),ec=.0110):
        dz,kx=A['dz'],A['kx']; na,nt_=(145,25); s.an=np.linspace(-pi,pi,na); tv=np.linspace(0,1,nt_); P=np.zeros((nt_,na,3)); N=np.zeros_like(P); Ta=np.zeros_like(P); s.L=np.zeros(na)
        for i,a in enumerate(s.an):
            c,sn=cos(a),math.sin(a); av,ar=max(c,0.),max(-c,0.); q=.44+.53*abs(c)**1.3; u=np.array([sn,-c,0.]); T=nzv(u*math.sqrt(1-q*q)+np.array([0,0,-q])); n=nzv(u*q+np.array([0,0,math.sqrt(1-q*q)])); p0=np.array([col[0]*kx*sn,-.004-(col[1]*av-col[2]*ar),1.474+dz-.030*av**1.5+.012*ar]); W=s.L[i]=float(larg(np.degrees(a))) if callable(larg) else larg+.010*av+.030*ar+.014*sn*sn
            for j,t in enumerate(tv): o=p0+T*t*W; h=[r for r in(b.ray_cast(V(tuple(o+n*.22)),V(tuple(-n)),.34) for b in BV) if r[0] is not None]; r=min(h,key=lambda r:r[3]) if h else None; P[j,i]=np.array(r[0]) if r else o; N[j,i]=n; Ta[j,i]=T
        for _ in range(20): P[:,1:-1]=(P[:,:-2]+2*P[:,1:-1]+P[:,2:])/4; m=(P[:,0]+P[:,-1]+P[:,1]+P[:,-2])/4; P[:,0]=P[:,-1]=m; P[1:-1]=(P[:-2]+2*P[1:-1]+P[2:])/4
        du=np.roll(P[:,:-1],-1,1)-np.roll(P[:,:-1],1,1); dv=np.gradient(P[:,:-1],axis=0); G=np.cross(dv,du); G/=np.maximum(np.linalg.norm(G,axis=2,keepdims=True),1e-9); G=np.where((G*N[:,:-1]).sum(2,keepdims=True)<0,-G,G); N=np.concatenate([G,G[:,:1]],1)
        for _ in range(6): N[:,1:-1]=(N[:,:-2]+2*N[:,1:-1]+N[:,2:])/4; m=(N[:,0]+N[:,-1])/2; N[:,0]=N[:,-1]=m; N[1:-1]=(N[:-2]+2*N[1:-1]+N[2:])/4
        s.N=N/np.linalg.norm(N,axis=2,keepdims=True); s.P=P+s.N*ec; s.D=np.gradient(s.P,axis=0); s.D/=np.maximum(np.linalg.norm(s.D,axis=2,keepdims=True),1e-9); s.nt,s.na=nt_,na
    def p(s,a,t,d=0.):
        from scipy.ndimage import map_coordinates as mc; a=np.atleast_1d(np.asarray(a,float)); t=np.broadcast_to(np.asarray(t,float),a.shape); c=[t*(s.nt-1),np.interp(a,s.an,range(s.na))]; f=lambda K:np.stack([mc(K[...,k],c,order=1,mode='nearest') for k in range(3)],-1); n=f(s.N); n/=np.linalg.norm(n,axis=1,keepdims=True); D=f(s.D); D-=n*(D*n).sum(1,keepdims=True); D/=np.linalg.norm(D,axis=1,keepdims=True); return f(s.P)+n*d,n,D
    def drap(s,A,X,poids):
        m,k=(217,19) if FIN else (97,11); an=np.linspace(-pi,pi,m); tv=np.linspace(0,1,k); rg=np.random.default_rng(4); ph=rg.uniform(0,6.3,4); on=.0020*(np.sin(an*11+ph[0]+1.4*np.sin(an*3+ph[1]))+.7*np.sin(an*17+ph[2]+np.sin(an*2+ph[3]))); G=[(lambda q:q[0]+q[1]*(.0030+on*(1-.55*t)+.0035*math.exp(-(t/.05)**2))[:,None])(s.p(an,t,0.)) for t in tv]; [g.__setitem__(-1,g[0]) for g in G]; G=np.array(G); u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(G[-1],axis=0),axis=1))]; u=u/u[-1]*round(u[-1]/.34); L_=np.interp(an,s.an,s.L)
        o=drape_ferme(A,'mantelet',G,X.coton_c,poids,.0062); o.data.attributes.new('cuf','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array([(u[j],(1-t)*L_[j]/.050-.08,0) for t in tv for j in range(m)],'f4').ravel()); o['posee']=2; return o
def _repere(o,p,n,D):
    """pose une pièce tournée vers -Y : son dehors suit n, son bas suit D"""
    n=nzv(n); z=nzv(-(D-n*(D@n))); x=np.cross(-n,z); T=np.eye(4); T[:3,0],T[:3,1],T[:3,2],T[:3,3]=x,-n,z,p; o.data.transform(M(T.tolist())); return o
def orne_mantelet(A,X,Mt,poids):
    """les plaques d'or gravées et les médaillons au bord brodé, puis les plumes : deux rangs rouges sur deux rangs verts"""
    O=[]; rg=np.random.default_rng(6); g=lambda o,p:coud(o,A,(lambda w:lambda q:w)(poids(p)))
    for sg in(1,-1):
        for i,(a,k) in enumerate(((.43,'p'),(.66,'p'),(.90,'m'),(1.14,'p'),(1.44,'M'),(1.74,'p'),(1.98,'m'),(2.24,'p'),(2.50,'p'),(2.78,'m'),(3.02,'p'))):
            p,n,D=(q[0] for q in Mt.p(sg*a,.80,.0065)); o=plaque_or(X,.0225,.0170,(i+(sg>0))%4,graine=i+3) if k=='p' else medaille(X,.0255 if k=='m' else .0320,graine=i+2); _repere(o,p,n,D); O.append(g(o,p))
            if k=='M': c=_repere(cabochon(X,.0125,1.15,.45,i),p+n*.0075,n,D); O.append(g(c,p))
    V_,Ro=[],[]
    for li,n_,l,w,t,e,q_ in((V_,56,.200,.0150,.88,.0060,.10),(V_,52,.172,.0145,.91,.0100,.05),(Ro,64,.128,.0118,.93,.0150,.0),(Ro,60,.100,.0112,.97,.0195,-.05)):
        for i in range(n_):
            a=(i+.5*(l in(.172,.100))+rg.uniform(-.22,.22))*2*pi/n_-pi; p,n,D=(q[0] for q in Mt.p(a,t,e))
            if abs(p[0])<.066 and p[1]<0: continue
            f_=abs(math.sin(a))**2; li.append((p,D*(1+.0*f_)+P3_(0,0,-1)*(.55-.35*f_)+n*(.06+.10*f_),n,l*rg.uniform(.88,1.08),w*rg.uniform(.9,1.1),(-.05-.04*f_+q_*.2,rg.uniform(-.06,.06))))
    return O+[plumes('plumes-mantelet',V_[:56],X.pl_f_s,5,poids,A,pointue='feuille'),plumes('plumes-mantelet',V_[56:],X.pl_f_v,25,poids,A,pointue='feuille'),plumes('plumes-mantelet',Ro,X.pl_f,6,poids,A,pointue=True)]
def idole(X):
    """la figurine d'or sous le masque : coiffe, visage, bras repliés, tablier ; tournée vers -Y, son haut en z=0"""
    O=[]; b=lambda x0,x1,z0,z1,g,e,q=0.:O.append(pose_o(plaque_or(X,(x1-x0)/2,(z1-z0)/2,g,ep=e,graine=len(O)+2),((x0+x1)/2,-q,(z0+z1)/2)))
    b(-.034,.034,-.022,.0,2,.009); b(-.020,.020,-.046,-.018,4,.012,.002); b(-.034,-.019,-.058,-.024,3,.008); b(.019,.034,-.058,-.024,3,.008); b(-.027,.027,-.062,-.046,2,.010); b(-.013,.013,-.098,-.058,1,.009)
    for s in(1,-1): O.append(boule_('oeil',(s*.0075,-.0145,-.030),.0032,X.jade,(1,.6,.7),2)); O.append(boule_('boucle',(s*.026,-.011,-.058),.0060,X.or_,(1,.7,1),2))
    O.append(boule_('nez',(0,-.0150,-.0355),.0036,X.or_,(.8,.8,1.2),2)); O.append(boule_('bouche',(0,-.0140,-.0420),.0050,X.cuirn,(1.3,.35,.45),2)); return _joint('idole',O)
def colliers(A,X,Bm):
    """quatre rangs de grosses perles de jade, de plus en plus larges"""
    O=[]
    for rx,av,ar,r0,r1,h in((.059,.080,.060,.0080,.0090,.040),(.070,.097,.070,.0090,.0104,.030),(.084,.115,.082,.0100,.0118,.020),(.099,.133,.095,.0108,.0130,.010)): O+=collier_j(A,X,Bm,rx,av,ar,r0,r1,(X.jade,),leve=.003,haut=h)
    return O
# ---- la couronne
def _front(x): return -.176+5.0*np.asarray(x,float)**2
def _lacet(x): return math.atan(10.*x)*.92
def couronne_p(A,X):
    """l'arc d'or à sept plaques, la grande pierre du front, les deux carrés des tempes, le jonc de jade, les pendants du front, l'éventail de plumes"""
    k=A['tete']/TETE_P; zo,yo=1.655+A['dz'],0.; O=[]; q_=_lieu(A); zy=float(q_(0,306,1283)[2]); zo=zy+.014; f=lambda x,z,av=0.:P3_(x,float(_front(x))-av,z)
    def plq(x,z,w,h,rot,genre,ev=0.,av=.006,pierre=None,graine=1,ep=.0075):
        o=plaque_or(X,w,h,genre,ep=ep,evase=ev,graine=graine); O.append(pose_o(o,f(x,z,av),_lacet(x),rot))
        if pierre: r,ov=pierre; O.append(pose_o(tube_o(X,r*1.22,ov),f(x,z,av+ep*.92),_lacet(x),rot)); O.append(pose_o(cabochon(X,r,ov,.46,graine),f(x,z,av+ep*.80),_lacet(x),rot))
    plq(0,zo+.128,.0265,.0275,0,4,.06,.010,(.0125,1.),1); plq(0,zo+.077,.0265,.0255,0,4,0,.016,(.0165,1.05),2,.0095)
    for s in(1,-1):
        plq(s*.057,zo+.119,.0250,.0225,s*.40,1 if s>0 else 0,.12,.007,None,3); plq(s*.103,zo+.080,.0245,.0225,s*.88,2,.12,.005,None,4)
        for i,(a) in enumerate((1.18,1.42)): plq(s*.1255*math.sin(a),zo+.1255*math.cos(a),.0130,.0215,s*a,3,.10,.003,None,5+i)
        plq(s*.119,zo-.026,.0285,.0345,0,2,0,.006,(.0140,1.25),7,.0095)
    ar=lambda r,av,a0=-1.72,a1=1.72,n=60:[tuple(f(r*math.sin(a),zo+r*math.cos(a),av)) for a in np.linspace(a0,a1,n)]
    for i,a in enumerate(np.linspace(-1.60,1.60,27)): a2=.052; g=[tuple(f(.0790*math.sin(b),zo+.0790*math.cos(b),.005)) for b in(a-a2,a,a+a2)]; O.append(tube('jonc-jade',g,lambda u:.0084*(1-.30*abs(2*u-1)**3),X.jade,res=3))
    O+=[tube('filet',ar(.0915,.006),.0024,X.or_,res=2),tube('filet',ar(.1030,.006),.0024,X.or_,res=2)]
    r=np.linspace(.082,.1500,9); a=np.linspace(-1.95,1.95,81 if FIN else 41); G=np.array([[f(x:=q*math.sin(b),zo+q*math.cos(b),-.004) for b in a] for q in r]); o=grille('dossier',[[tuple(p) for p in l] for l in G],X.rouge_j,False) if False else nappe_('dossier',G,np.tile(np.array((.185,.017,.016)),G.shape[:2]+(1,)),X.etoupe); m=o.modifiers.new('e','SOLIDIFY'); m.thickness=.006; O.append(o)
    for i,b in enumerate(np.linspace(-1.35,1.35,15)): O.append(boule_('point',tuple(f(.0972*math.sin(b),zo+.0972*math.cos(b),.005)),.0042,X.or_ if i%2 else X.jade,(1,.7,1),2))
    for i,(z,r) in enumerate(((.046,.0044),(.0385,.0036),(.031,.0052))): O.append(boule_('pendant',tuple(P3_(0,-.1735+.0,zo+z)),r,X.or_ if i!=1 else X.os_p,(1,.9,1.15 if i<2 else 1.4),2))
    O=[lie(maille(o) if o.type!='MESH' else o,A['arm'],'head') for o in O]
    # le bandeau qui la tient, derrière la tête
    bv=crane_(A)[0]; c=np.array([0,float(q_(0,300,1500)[1]),0]); G=[]
    for z,e in((-.012,.006),(-.012,.0105),(.0,.0115),(.012,.0105),(.012,.006)):
        l=[]
        for a in np.radians(np.linspace(62,298,64)):
            u=np.array([math.sin(a),-cos(a),0]); p0=c+[0,0,zo+.020+z-.018*max(0,-cos(a))]; h=bv.ray_cast(V(tuple(p0+u*.3)),V(tuple(-u)))[0]; l.append(tuple((np.array(h) if h else p0+u*.09)+u*(e+.007)))
        G.append(l)
    G=np.array(G); o=nappe_('bandeau',G,np.tile(np.array((.185,.017,.016)),G.shape[:2]+(1,)),X.etoupe); O.append(lie(o,A['arm'],'head')); [O.append(lie(maille(tube('filet',[tuple(p) for p in G[j]],.0026,X.or_,res=2)),A['arm'],'head')) for j in(1,3)]
    # les plumes
    rg=np.random.default_rng(21); V1,V2,V3,Ro,Pt=[],[],[],[],[]
    def rang(L_,A_,r0,y0,l0,w,lean,chute):
        for a in A_:
            s=1. if a>=0 else -1.; b=abs(a); aa=a+rg.uniform(-.018,.018); d=P3_(math.sin(aa),lean+rg.uniform(-.03,.03),cos(aa)); x=r0*math.sin(aa); p=P3_(x,float(_front(x))+y0,zo+r0*cos(aa)); l=l0(b)*rg.uniform(.95,1.05); L_.append((p,d,P3_(0,-1,.0)+d*0,l,w*rg.uniform(.92,1.08),(-.06,-s*(chute(b)+rg.uniform(-.03,.03)))))
    lg=lambda b:float(np.interp(b,[0,.5,1.2,1.7,2.1],[.270,.268,.262,.252,.232])); ch=lambda b:float(np.interp(b,[0,.15,.6,1.3,2.1],[.06,.30,.66,.78,.52]))
    rang(V2,np.linspace(-1.72,1.72,29),.100,.040,lambda b:lg(b)*1.06,.0215,.24,ch); rang(V1,np.linspace(-1.64,1.64,26),.106,.024,lambda b:lg(b)*.95,.0215,.14,ch); rang(V3,np.linspace(-1.52,1.52,20),.110,.016,lambda b:lg(b)*.74,.0200,.07,ch)
    for s in(1,-1): rang(Ro,s*np.linspace(.60,1.60,10),.130,.004,lambda b:.138,.0120,-.10,lambda b:.20); rang(Ro,s*np.linspace(.70,1.50,8),.130,-.001,lambda b:.104,.0112,-.16,lambda b:.16)
    rang(Pt,np.linspace(-.46,.46,9),.140,.006,lambda b:.052,.0065,.02,lambda b:.0)
    return O+[plumes('eventail',V2,X.pl_f_s,7,A=A,os_='head',pointue='feuille'),plumes('eventail',V1,X.pl_f_v,8,A=A,os_='head',pointue='feuille'),plumes('eventail',V3,X.pl_f_c,18,A=A,os_='head',pointue='feuille'),plumes('eventail',Ro,X.pl_f,9,A=A,os_='head',pointue=True),plumes('eventail',Pt,X.pl_o,10,A=A,os_='head',pointue=True)]
def tube_o(X,r,ov=1.):
    """un jonc d'or en anneau, dans le plan XZ"""
    return maille(tube('jonc',[(r*cos(a),0,r*ov*math.sin(a)) for a in np.linspace(0,2*pi,41)[:-1]],r*.16,X.or_,ferme=True,res=3))
def oreilles(A,X):
    """à chaque lobe : le disque de jade cerclé d'or, un petit cabochon au centre, les barrettes d'or et leurs perles rouges"""
    q_=_lieu(A); O=[]
    for s in(1,-1):
        c=np.array(q_(s*212,470,1400),float)+P3_(0,-.012,0); L_=[cabochon(X,.0205,1.08,.26,4),pose_o(tube_o(X,.0212,1.08),(0,0,0)),pose_o(tube_o(X,.0085,1.05),(0,-.0050,0)),pose_o(cabochon(X,.0072,1.,.6,9),(0,-.0040,0)),pose_o(plaque_or(X,.0135,.0085,3,ep=.0045),(0,.0005,-.0335))]
        for i in range(5): x=(i-2)*.0055; L_+=[tube('barrette',[(x,-.0015,-.040),(x,-.0015,-.058)],.0021,X.or_,res=2),boule_('perle-r',(x*1.03,-.0015,-.0625),.0031,X.perle_r,(1,1,1.5),2),boule_('perle-r',(x*1.06,-.0015,-.0705),.0027,X.perle_r,(1,1,1.4),2)]
        o=_joint('boucle',[maille(q) if q.type!='MESH' else q for q in L_]); pose_o(o,c,s*.42); O.append(lie(o,A['arm'],'head'))
    return O
def chevelure_p(A,X):
    """les cheveux noirs, la raie au milieu : tirés derrière l'oreille, ils tombent libres dans le dos et sur les épaules, sous le mantelet de plumes"""
    from poils_neufs import tire,_zone,den,_racines; from boreens2 import longs; mat=poil_('jais_p',(.013,.0105,.010)); bv,E=crane_(A); q_=_lieu(A); z0=_zone(A); O=[]
    for k in(1,-1): O+=tire(A,bv,mat,lambda f_,q,dx,p,k=k:z0(f_,q,dx,p)&(p[:,0]*k>.0006),q_(k*150,398,1600),q_(0,250,1500),den(9000,800),gonfle=1.7,oreille=E,graine=5+k,fin_=1.1)
    a=dict(long=.36,front=104,fin_=-26,dehors=.012,onde=.004,monte=.007); O.append(longs(A,X,mat,n=1300 if FIN else 240,**a)); O.append(longs(A,X,mat,nom='meches',zone=lambda a,e:(np.abs(a)>98)&(np.abs(a)<128)&(e>-30)&(e<12),n=360 if FIN else 80,graine=9,**{**a,'long':.185,'front':104,'dehors':.004})); return O
# ---- les poignets d'or et de jade
def poignets(A,X,BV):
    O=[]
    for c in 'lr':
        sg=1 if c=='l' else -1; a,d,hb,co,L_=axe_bras(A,c,'lowerarm_'); n=nzv(co*(1 if co[0]*sg>0 else -1)*.85+hb*.55); w={'lowerarm_'+c:1.}; t0,t1=.60*L_,1.0*L_; l=t1-t0
        def or_(U,V_,th,v):
            b=bruit2(U,V_,.016,5,4); g=bruit2(U,V_,.005,6,3); M_=V_.max(); ra=float(np.abs(U).max()/pi); H=.0032+0*U; C=np.tile(OR_S*.7,U.shape+(1,)); me=1.
            for v0,v1,h in((0,.13,.0075),(.16,.24,.0050),(.76,.84,.0050),(.87,1.,.0075)): e=np.minimum(V_-v0*M_,v1*M_-V_); q=e>0; r=_bombe(e,.0045); H=np.where(q,.0025+h*r,H); C=np.where(q[...,None],OR_*((.25+.75*r)*(1+.15*g))[...,None],C)
            x=(th+180)/360*8; fr=np.minimum(x-np.floor(x),1-(x-np.floor(x)))*2*pi*ra/8; e=np.minimum(fr,np.minimum(V_-.26*M_,.74*M_-V_)); q=e>.0008; r=_bombe(e,.0045); ja=np.floor(x).astype(int)%2==1; tr=np.abs(np.abs(v-.5)-.10)<.018; H=np.where(q,.0035+.0040*r-(.0012*tr*(e>.004)*(~ja)),H); C=np.where(q[...,None],np.where(ja[...,None],JV*((.4+.6*r)*(1+.35*b))[...,None],OR_*((.30+.70*r)*(1+.12*g)*(1-.55*tr*(e>.004)))[...,None]),C); return H,np.clip(C,.006,1)
        O.append(tour_de(A,BV,a,d,n,t0,t1,150 if FIN else 60,60 if FIN else 26,or_,X.sculpte_o,lambda q,w=w:w,'canon',ec=.004))
        for g_ in range(4): h=n*cos(rad(22.5+g_*90))+np.cross(d,n)*math.sin(rad(22.5+g_*90)); O.append(tour_de(A,BV,a,d,h,t0+.28*l,t0+.72*l,16 if FIN else 8,16 if FIN else 8,lambda U,V_,th,v:(.0070+.0030*_bombe(np.minimum(np.minimum(v,1-v)*V_.max(),(1-np.abs(th)/np.abs(th).max())*float(np.abs(U).max())),.005),JV*(1+.35*bruit2(U,V_,.012,g_,4))[...,None]),X.jade_s,lambda q,w=w:w,'jade',(-19,19),ec=.004))
    return O
# ---- le bâton au serpent
def serpent(X,z0,tourne=.95):
    """le serpent de jade et d'or enroulé en S autour du bout du bâton : un corps de plaques de jade serties de filets d'or, le ventre d'or, la gueule ouverte ; z0 : où il sort de la bague ; il regarde vers +X avant d'être tourné"""
    K=np.array([(.000,.010,-.020),(-.026,.004,.018),(-.030,-.012,.050),(-.004,-.026,.082),(.034,-.014,.112),(.047,.006,.150),(.030,.020,.190),(-.004,.018,.222),(-.034,.004,.254),(-.040,-.004,.292),(-.022,-.004,.328),(.010,-.002,.346),(.040,0,.350)]); from boreens_poils import lisse_
    n,m=(230,44) if FIN else (80,18); C=lisse_(K,n); T=_nrm(np.gradient(C,axis=0)); u=np.linspace(0,1,n); ref=np.array([0,1.,0]); B_=_nrm(np.cross(T,np.tile(ref,(n,1)))); B_=B_*np.sign((B_*[0,0,1]).sum(1,keepdims=True)+1e-6) if 0 else B_; Y_=np.cross(B_,T); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]
    r=np.interp(u,[0,.10,.35,.60,.85,1.],[.0170,.0225,.0270,.0280,.0255,.0240]); th=np.linspace(-pi,pi,m+1)[:-1]; TH,S_=np.meshgrid(th,s); pas=.0215; x=S_/pas; i=np.floor(x); nb=8; y=(TH/(2*pi)+.5)*nb+.5*(i%2); j=np.floor(y); fx,fy=np.minimum(x-i,i+1-x)*pas,np.minimum(y-j,j+1-y)*2*pi*.0225/nb; e=np.minimum(fx,fy); R0=np.random.default_rng(3); T2=R0.uniform(.75,1.35,(80,10)); te=T2[i.astype(int)%80,j.astype(int)%nb]; or2=R0.random((80,10))[i.astype(int)%80,j.astype(int)%nb]<.13
    ven=np.abs(TH)>2.35; bd=_bombe(e,.0042); b=bruit2(TH*.022,S_,.010,4,4); g=bruit2(TH*.022,S_,.0035,5,3); H=.0026*bd; cj=JV*1.12*(te*(1+.30*b+.12*g))[...,None]+JC*np.clip(b-.6,0,1)[...,None]*.6; fv=np.minimum(np.abs(S_/.0095-np.round(S_/.0095))*0+np.abs((S_/.0095)%1-.5)*2,1); co=np.where(or2[...,None],OR_,cj); me=np.where(or2,1.,0.); joint=e<.0008; co=np.where(joint[...,None],OR_*.62,co); me=np.where(joint,1.,me); co=co*(.45+.55*st(e,.0008,.0034))[...,None]*np.where(joint,1.9,1.)[...,None]
    H=np.where(ven,.0022*(1-(fv)**3),H); co=np.where(ven[...,None],OR_*(.35+.65*(1-fv**4))[...,None]*(1+.12*g)[...,None],co); me=np.where(ven,1.,me); P=C[:,None]+(B_[:,None]*np.cos(TH)[...,None]*-1+Y_[:,None]*np.sin(TH)[...,None])*(r[:,None]+H)[...,None]
    O=[nappe_('corps-serpent',P,np.clip(co,.005,1),X.sculpte_j,me,ferme=True)]; dehors(O[0],C.mean(0)*0+np.array([0,0,.16])) if 0 else None
    # la tête : deux mâchoires bâties en sections, du cou au museau
    c0=C[-1]+[-.006,0,.004]; nl,na=(64,40) if FIN else (26,18); L_=.130; u=np.linspace(0,1,nl); w=np.interp(u,[0,.12,.32,.55,.80,.95,1.],[.0240,.0310,.0400,.0355,.0260,.0190,.0105]); hh=np.interp(u,[0,.12,.32,.50,.62,.80,.95,1.],[.0260,.0340,.0425,.0400,.0290,.0235,.0190,.0105]); a=np.linspace(0,pi,na); U_,Aa=np.meshgrid(u,a,indexing='ij'); lv=lambda q:np.array([cos(q),0,math.sin(q)])
    def mach(sens,w,hh,L_,ouvre,plat):
        ca,sa=np.cos(Aa),np.sin(Aa); yy=ca*w[:,None]; zz=np.abs(sa)**plat*hh[:,None]*sens; sil=np.exp(-((np.abs(Aa-pi/2)-.98)/.16)**2)*np.exp(-((U_-.36)/.10)**2)*(sens>0); zz=zz+.0055*sil; ecl=np.minimum(np.abs((U_*9)%1-.5)*2,1); g=bruit2(U_*L_,Aa*.03,.0045,8,3); b=bruit2(U_*L_,Aa*.03,.013,9,4); lev=st(np.minimum(Aa,pi-Aa),.34,.20); yy=yy*(1+.10*lev); co=JV*1.15*(1+.34*b+.14*g)[...,None]+JC*np.clip(b-.6,0,1)[...,None]*.6; ec_=np.maximum(np.exp(-(((U_*11)%1-.5)/.07)**2),np.exp(-(((Aa/pi*9)%1-.5)/.07)**2))*(lev<.3); co=co*(1-.45*ec_)[...,None]; li=np.exp(-((np.abs(Aa-pi/2)-.58)/.055)**2)*st(U_,.05,.2); co=co*(1-li)[...,None]+OR_*li[...,None]; co=co*(1-lev)[...,None]+OR_*1.02*lev[...,None]; me=np.clip(np.maximum(lev,li),0,1)
        P=np.stack([U_*L_,yy,zz-.0012*ec_*sens],-1); q=ouvre; P=np.stack([P[...,0]*cos(q)-P[...,2]*math.sin(q),P[...,1],P[...,0]*math.sin(q)+P[...,2]*cos(q)],-1); o=nappe_('machoire',P,np.clip(co,.005,1),X.sculpte_j,me); m_=o.modifiers.new('e','SOLIDIFY'); m_.thickness=.0050; m_.offset=-1 if sens>0 else 1; return maille(o),q
    h,q1=mach(1,w,hh,L_,.20,.80); bj,q2=mach(-1,w*.92,hh*.52,L_*.90,-.46,.85); T_=[h,bj]; R1=lambda p,q:np.array([p[0]*cos(q)-p[2]*math.sin(q),p[1],p[0]*math.sin(q)+p[2]*cos(q)])
    pal=lambda q,l,s,wk:nappe_('palais',np.array([[R1((t*l,v*wk*np.interp(t,[0,.32,.8,1],[.030,.036,.022,.009]),s*(.0035+.006*(1-v*v))),q) for v in np.linspace(-1,1,9)] for t in np.linspace(.0,.97,16)]),np.tile(np.array((.23,.022,.020)),(16,9,1)),X.sculpte_j); T_+=[pal(q1,L_,1,.94),pal(q2,L_*.90,-1,.88)]
    croc=lambda p,q,l,r,s,inc=.0:tube('croc',[tuple(R1((p[0]+inc*l*t*t*-1,p[1],p[2]+s*l*t),q)) for t in np.linspace(0,1,8)],lambda u:r*(1-.92*u),X.os_p,res=3)
    for s in(1,-1):
        T_+=[croc((L_*.84,s*.0190,.004),q1,.034,.0046,-1,.30),croc((L_*.80,s*.0172,-.004),q2,.018,.0032,1,.20)]+[croc((L_*k,s*float(np.interp(k,[.2,.55,.95],[.0365,.0325,.0150])),.003),q1,.0085,.0024,-1) for k in(.36,.46,.56,.66,.74,.93)]+[croc((L_*k,s*float(np.interp(k,[.2,.55,.95],[.0330,.0290,.0125])),-.003),q2,.0075,.0022,1) for k in(.40,.50,.60,.70,.87)]
        e=R1((L_*.40,s*.0345,.0255),q1); T_+=[boule_('oeil-s',tuple(e),.0088,X.oeil_s,(1,.72,1),3),boule_('fente',tuple(e+[0,s*.0052,0]),.0046,X.cuirn,(.30,.6,1.25),2),tube('paupiere',[tuple(e+R1((.0115*cos(t),s*.0022,.0105*math.sin(t)),0)) for t in np.linspace(.2,pi-.1,12)],.0026,X.or_,res=2),boule_('narine',tuple(R1((L_*.955,s*.0086,.0138),q1)),.0026,X.cuirn,(1,.7,.8),2)]
    la=[R1((.030+x_,0,z_),q2) for x_,z_ in((0,.006),(.040,.010),(.075,.012),(.100,.006),(.118,-.006))]; T_.append(tube('langue',[tuple(p) for p in lisse_(np.array(la),20)],lambda u:.0040*(1-.45*u),X.langue,res=2)); [T_.append(tube('langue',[tuple(la[-1]),tuple(la[-1]+[.010,s*.005,-.006]),tuple(la[-1]+[.020,s*.009,-.004])],lambda u:.0022*(1-.7*u),X.langue,res=2)) for s in(1,-1)]
    T_=[maille(o) if o.type!='MESH' else o for o in T_]; [o.data.transform(M.Translation(tuple(c0))) for o in T_]; O+=T_; [o.data.transform(M.Translation((0,0,z0))@M.Rotation(-tourne,4,'Z')) for o in O]; return O
def baton_p(X,l=1.62):
    """0 au talon : le bois sombre, trois bagues d'or gravées, le talon d'or, la touffe de jade et de plumes, le serpent"""
    r=.0150; z0=l-.345; O=[tube('hampe',[(0,0,z) for z in np.linspace(.05,l-.020,20)],lambda u:r*(1+.03*math.sin(u*40)),X.bois_m,res=4)]
    def bague(za,zb,k=1.): h=zb-za; return revolution('bague',[(r*.9,za),(r*1.50*k,za+.004),(r*1.62*k,za+.010),(r*1.40*k,za+.017),(r*1.34*k,za+h*.35),(r*1.44*k,za+h*.42),(r*1.44*k,za+h*.58),(r*1.34*k,za+h*.65),(r*1.40*k,zb-.017),(r*1.62*k,zb-.010),(r*1.50*k,zb-.004),(r*.9,zb)],X.or_,28)
    O+=[bague(z0-.070,z0,1.05),bague(.985,1.080),bague(.0,.115,1.02),revolution('talon',[(.001,-.004),(.014,-.002),(.0205,.006),(.018,.014)],X.or_,20),bague(z0+.135,z0+.160,.95)]
    for za,zb in((z0-.070,z0),(.985,1.08),(.0,.115)):
        for i in range(8): a=2*pi*i/8; zm=(za+zb)/2; O.append(boite('signe',-.0036,.0036,-.0012,.0012,-(zb-za)*.10,(zb-za)*.10,X.or_,.0009)); O[-1].data.transform(M.Rotation(a,4,'Z')@M.Translation((0,-r*1.47,zm)))
    # la touffe, sous la bague de la main
    rg=np.random.default_rng(5); zt=.972; O+=[tours_(r*1.12,zt-.012,.022,X.cuirn,.0030)]; g=[]
    for i,(a,q) in enumerate(((0.,1.),(2.2,.8),(4.2,.9))):
        p=P3_(math.sin(a)*.021,-cos(a)*.021,zt-.026); O+=[tube('cordon',[(p[0]*.8,p[1]*.8,zt),tuple(p),tuple(p-[0,0,.012])],.0022,X.rouge_j,res=2),boule_('perle-t',tuple(p-[0,0,.020]),.0062,X.perle_r,(1,1,.9),2),boule_('perle-t',tuple(p-[0,0,.050]),.0125*q,X.jade,(.95,.95,2.),3),boule_('perle-t',tuple(p-[0,0,.080]),.0055,X.or_,(1,1,.9),2)]
        for j in range(5): b=a+(j-2)*.42; d=P3_(math.sin(b)*.16,-cos(b)*.16,-1); g.append((i,j,(p-[0,0,.082],d,P3_(math.sin(b),-cos(b),0),rg.uniform(.15,.215),.0105,(.05,rg.uniform(-.08,.08)))))
    O+=[plumes('plumes-b',[q for i,j,q in g if (i+j)%2],X.pl_f_v,11,pointue=True),plumes('plumes-b',[q for i,j,q in g if not (i+j)%2],X.pl_f,12,pointue=True)]
    return _joint('trident',[maille(o) if o.type!='MESH' else o for o in O]+serpent(X,z0))
def touffes_dos(A,X,R):
    """les longues plumes qui pendent derrière les manches et dans le dos : celles du camp, quelques vertes, les rouges dessus"""
    f=poids_robe(A); rg=np.random.default_rng(31); V_,Ro=[],[]; zc=A['mes']['zc']
    for s in(1,-1):
        for li,n,l,a0,a1,z,e,kr,kf in((V_,9,.56,76,112,zc+.02,.028,.55,1.),(V_,20,.60,80,166,zc+.02,.042,1.,.10),(V_,18,.48,82,168,zc-.01,.052,1.,.06),(Ro,9,.40,82,130,zc+.0,.062,1.,.45)):
            for i in range(n): t_=(i+rg.uniform(.2,.8))/n; a=s*(a0+(a1-a0)*t_); p=R.p(a,z,e)[0]; l_=l*rg.uniform(.84,1.08); q=R.p(a,z-l_*.95,e+.030+.012*(1-t_))[0]; no=nzv(nzv(P3_(p[0]-R.c[0],p[1]-R.c[1],0))*kr+P3_(rg.uniform(-.2,.2),-kf,0)); li.append((p,q-p,no,l_,.0215*rg.uniform(.9,1.1),(rg.uniform(-.02,.05),rg.uniform(-.05,.05))))
    return [plumes('plumes-dos',[q for i,q in enumerate(V_) if i%5],X.pl_b,13,f,A,pointue='feuille'),plumes('plumes-dos',V_[::5],X.pl_f_v,33,f,A,pointue='feuille'),plumes('plumes-dos',Ro,X.pl_f,14,f,A,pointue=True)]
def crepe(m,force=1.):
    """le coton tissé à la main : un gros grain qui accroche la lumière, des fils plus sombres, des nuances de lavage"""
    t=m.node_tree; p=principe(m); g=bruitr(t,150,3,(1,1,.55),.6); f=bruitr(t,46,3,(1,1,.35),.6); k=p.inputs['Base Color'].links[0].from_socket; k=mixc(t,plage(t,g,.34,.52,.34*force,0),k,mixc(t,1.,k,(.52,.45,.38),'MULTIPLY')); k=mixc(t,plage(t,bruitr(t,6,4,rug=.65),.46,.74,0,.15),k,mixc(t,1.,k,(.66,.58,.48),'MULTIPLY')); L(t,k,p.inputs['Base Color'])
    av=p.inputs['Normal'].links[0].from_socket if p.inputs['Normal'].links else None; b=t.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.60*force; b.inputs['Distance'].default_value=.0034; L(t,g,b.inputs['Height']); c=t.nodes.new('ShaderNodeBump'); c.inputs['Strength'].default_value=.45*force; c.inputs['Distance'].default_value=.0060; L(t,f,c.inputs['Height'])
    if av: L(t,av,b.inputs['Normal'])
    L(t,b.outputs[0],c.inputs['Normal']); L(t,c.outputs[0],p.inputs['Normal']); return m
def matieres_pr(X):
    matieres_jungle(X); matieres_colosse(X); X.chair=chair('chair_p',(.372,.192,.112)); X.sculpte=sculpte_m('sculpte'); X.sculpte_o=X.sculpte; X.sculpte_j=sculpte_m('jade_or',pierre=.30,grain=.0004,coat=.30); c=(.540,.462,.372)
    X.coton_b=coton_('coton_b',c); X.coton_r=borde_attr(coton_('coton_r',c),'jun-ourlet-p'); X.coton_c=borde_attr(coton_('coton_c',c),'jun-galon-p'); X.coton_m=borde_attr(coton_('coton_m',c),'jun-galon-p'); X.b_robe=tisse_('b_robe_p','jun-robe-p',rug=.92,prof=.0036,sale=.10)
    X.pl_f=plume_m('plume_f',(.270,.0125,.0155)); X.pl_f_v=plume_m('plume_fv',(.0095,.078,.030)); X.pl_f_s=plume_m('plume_fs',(.0055,.046,.022)); X.pl_f_c=plume_m('plume_fc',(.020,.118,.040)); X.pl_o=plume_m('plume_o',(.62,.16,.020)); X.bois_m=bois_('bois_m',(.050,.024,.014),.48,.55); X.perle_r=cuir_('perle_r',(.34,.018,.014),.30,.2); X.os_p=cuir_('os_p',(.74,.64,.46),.34,.2); X.langue=cuir_('langue',(.42,.016,.016),.30,.2); X.oeil_s=cuir_('oeil_s',(.86,.55,.05),.12,.1); X.doubl=coton_('doubl_p',(.300,.236,.160)); X.semelle=cuir_('semelle_g',(.120,.056,.028),.6,.5); [crepe(m) for m in(X.coton_b,X.coton_r,X.coton_c,X.coton_m,X.doubl)]; crepe(X.b_robe,.55); return X
def pretresse_j(X):
    """la prêtresse au serpent"""
    matieres_pr(X); im=visages._image; ga=visages.INFO['jun-chasseresse']['gain']; visages.INFO['jun-chasseresse']['gain']=(1.86,1.72,1.60); visages._image=lambda n,b=False:im(n.replace('jun-chasseresse','jun-pretresse'),b)
    try: A=corps_sam(X,.34,.26,'jun-chasseresse',sexe='female',tete=TETE_P,nue=True); A['eclat']=.04; O=visage(A,X)
    finally: visages._image=im; visages.INFO['jun-chasseresse']['gain']=ga
    zc,dz=A['mes']['zc'],A['dz']; X.equipe=[X.b_robe]; Pe=peau(A,'peau',lambda C,D:~((tors_(D)>.60)&(C[:,2]>.80)&(C[:,2]<1.36+dz)&(np.abs(C[:,0])<.15)),X.chair); H=haut_s(A,X,X.coton_b,-.40,.009,ouvre=False,col=(1.405,.10),bas=1.165+A['dz']-A['mes']['zc']); [h.__setitem__('posee',2) for h in H]
    tr=peau(A,'tronc',lambda C,D:(tors_(D)+D['thigh_l']+D['thigh_r']>.62)&(C[:,2]>zc-.20)&(C[:,2]<1.36+dz),X.coton_b,.020,0,0.,groupes=('helper-tights',)); R=Robe(A,[tr],1.262+dz); jette([tr]); Rb=robe_pr(A,X,R); A['tronc_bas']=Taille([Rb],.12,zc,c=R.c,flou=(1.,5.)); O+=[Pe]+H+[Rb]+jupon(A,X,R)+touffes_dos(A,X,R)
    Ma=manches_k(A,X,X.coton_m,fin=.50,r0=.072,evase=.058,tombe=.250,doublure=X.doubl,haut=.075,tours=2); O+=Ma; BM=appui([Pe]); O+=poignets(A,X,BM); pm=poids_mantelet(A); Mt=Mantelet(A,appui(H+[Pe]+Ma)); Dr=Mt.drap(A,X,pm); O+=[Dr]+orne_mantelet(A,X,Mt,pm); Bm=appui([Dr]); P_=panneau(A,X,R,appui([Rb]+H+[Dr]),1.300+dz,.335); O+=P_
    O+=colliers(A,X,Bm); B=Bm+appui(P_[:1]); mz=1.322+dz; O+=[pendentif(A,X,B,masque_c(X,.122,.136,.030),mz,.010),pendentif(A,X,B,idole(X),mz-.075,.008)]+[pendentif(A,X,B,boule_('perle-c',(0,0,0),r,X.jade,(1,.8,1.),3),mz+z,.009) for z,r in((.078,.0105),(.098,.0095))]
    O+=lacets_j(A,X,.185); A['bv_habit']=Bm[0]; O+=chevelure_p(A,X)+couronne_p(A,X)+oreilles(A,X); A['outils']={'trident':baton_p(X)}; A['O']=O; return A
