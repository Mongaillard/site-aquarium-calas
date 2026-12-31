# gardien_forme.py : le gardien de pierre des Océlans, taillé en volume (numpy seul) d'après son image. Repère : x à sa gauche, f = -y vers l'avant, z en hauteur, en mètres ; les bras pendent.
# Chaque morceau est un volume (union de formes simples), changé en peau, puis fendu en blocs, ébréché, verdi de mousse. Couleur, part de jade et part de mousse sont portées par les points.
import numpy as np
from scipy.ndimage import map_coordinates
K=.00203      # un point de l'image, en mètres (l'image fait 887 points de haut, les pieds à 865)
def px(x,y=None): return abs(365-x)*K if y is None else (abs(365-x)*K,(865-y)*K)
st=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
nz=lambda v:np.asarray(v,float)/np.linalg.norm(v)
# ---- les formes
def ell(p,c,r):
    q=[(a-b) for a,b in zip(p,c)]; k0=np.sqrt(sum((a/b)**2 for a,b in zip(q,r)))+1e-9; k1=np.sqrt(sum((a/b**2)**2 for a,b in zip(q,r)))+1e-9; return k0*(k0-1)/k1
def cap(p,a,b,ra,rb=None):
    a,b=np.array(a,float),np.array(b,float); d=b-a; t=np.clip(sum((q-u)*v for q,u,v in zip(p,a,d))/(d@d),0,1); rb=ra if rb is None else rb; return np.sqrt(sum((q-u-v*t)**2 for q,u,v in zip(p,a,d)))-(ra+(rb-ra)*t)
def loc(p,c,R): q=[a-b for a,b in zip(p,c)]; return [sum(q[i]*R[i][j] for i in range(3)) for j in range(3)]      # les colonnes de R sont les axes de la forme
def bloc(q,h,r=.01):
    a=[np.abs(u)-(v-r) for u,v in zip(q,h)]; m=np.maximum(np.maximum(a[0],a[1]),a[2]); return np.sqrt(sum(np.maximum(u,0)**2 for u in a))+np.minimum(m,0)-r
def poly(u,v,S):
    """la distance au contour d'un polygone, négative dedans"""
    S=np.array(S,float); n=len(S); d=np.full(np.broadcast(u,v).shape,1e9); s=np.ones(d.shape)
    for i in range(n):
        a,b=S[i],S[i-1]; e=b-a; wu,wv=u-a[0],v-a[1]; t=np.clip((wu*e[0]+wv*e[1])/(e@e),0,1); d=np.minimum(d,(wu-e[0]*t)**2+(wv-e[1]*t)**2); c1=v>=a[1]; c2=v<b[1]; c3=e[0]*wv>e[1]*wu; s=np.where((c1&c2&c3)|(~c1&~c2&~c3),-s,s)
    return s*np.sqrt(d)
def joint2(a,b,r): a=a+r; b=b+r; return np.minimum(np.maximum(a,b),0)+np.hypot(np.maximum(a,0),np.maximum(b,0))-r      # l'intersection de deux formes, l'arête abattue
def dalle(u,v,w,S,e,r=.008): return joint2(poly(u,v,S),np.abs(w)-e,r)
class Vol:
    def __init__(s,lo,hi,pas,sym=False):
        s.pas=pas; s.sym=sym; s.ax=[np.arange(0. if sym and i==0 else a,b+pas,pas) for i,(a,b) in enumerate(zip(lo,hi))]; n=tuple(len(a) for a in s.ax); s.d=np.full(n,1.,'f4'); s.j=np.zeros(n,'f4'); s.g=np.zeros(n,'i2')
    def sous(s,lo,hi):
        L=[]
        for a,b,c in zip(s.ax,lo,hi): i=np.searchsorted(a,b); j=np.searchsorted(a,c); L.append(slice(max(0,i-1),max(1,j+1)))
        X=[s.ax[i][L[i]] for i in range(3)]; return tuple(L),(X[0][:,None,None],X[1][None,:,None],X[2][None,None,:])
    def plus(s,e,lo,hi,k=.010,j=0.,g=0):
        """ajoute la forme e(p), fondue sur k ; j : la part de jade, g : le numéro de la pierre (deux pierres voisines ne se fendent pas ensemble)"""
        L,p=s.sous(lo,hi); e=np.broadcast_to(e(p),s.d[L].shape); a=s.d[L]; h=np.maximum(k-np.abs(a-e),0)/k; m=e<a; s.j[L]=np.where(m,j,s.j[L]); s.g[L]=np.where(m,g,s.g[L]); s.d[L]=np.minimum(a,e)-h*h*k*.25; return s
    def moins(s,e,lo,hi,k=.006):
        L,p=s.sous(lo,hi); e=-np.broadcast_to(e(p),s.d[L].shape); a=s.d[L]; h=np.maximum(k-np.abs(a-e),0)/k; s.d[L]=np.maximum(a,e)+h*h*k*.25; return s
    def boule(s,c,r,**o): m=max(r)+.02; r=np.array(r,float); return s.plus(lambda p:ell(p,c,r),np.array(c)-r-.03,np.array(c)+r+.03,**o)
    def fuseau(s,a,b,ra,rb=None,**o): m=max(ra,rb or 0)+.02; return s.plus(lambda p:cap(p,a,b,ra,rb),np.minimum(a,b)-m,np.maximum(a,b)+m,**o)
    def boite(s,c,h,r=.012,R=np.eye(3),creux=False,**o): R=np.array(R,float); m=np.abs(R)@np.array(h,float)+.02; f=lambda p:bloc(loc(p,c,R),h,r); return (s.moins if creux else s.plus)(f,np.array(c)-m,np.array(c)+m,**o)
    def plaque(s,c,R,S,e,r=.008,creux=False,**o):
        """une dalle au contour S (dans le plan des deux premiers axes de R), d'épaisseur 2e"""
        R=np.array(R,float); Q=np.array([np.array(c)+R[:,0]*u+R[:,1]*v+R[:,2]*w for u,v in S for w in(-e,e)]); f=lambda p:dalle(*loc(p,c,R),S,e,r); return (s.moins if creux else s.plus)(f,Q.min(0)-.02,Q.max(0)+.02,**o)
    def peau(s,garde=60):
        from skimage.measure import marching_cubes
        d,j,g=s.d,s.j,s.g; o=np.array([a[0] for a in s.ax])
        if s.sym: d,j,g=(np.concatenate([a[:0:-1],a],0) for a in(d,j,g)); o[0]=-s.ax[0][-1]
        P,F,_,_=marching_cubes(np.pad(d,1,constant_values=.03),0.,spacing=(s.pas,)*3); P=P-s.pas; c=(P/s.pas).T; j=map_coordinates(j,c,order=1,mode='nearest'); g=map_coordinates(g,c,order=0,mode='nearest'); P=P+o
        from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; n=len(P); a=np.concatenate([F[:,[0,1]],F[:,[1,2]]]); _,l=connected_components(coo_matrix((np.ones(len(a)),(a[:,0],a[:,1])),shape=(n,n)),directed=False); F=F[(np.bincount(l)>garde)[l[F[:,0]]]]
        u=np.unique(F); r=-np.ones(n,int); r[u]=np.arange(len(u)); P,F,j,g=P[u],r[F],j[u],g[u]; A,B,C=(P[F[:,i]] for i in range(3)); F=F if np.einsum('ij,ij->',A,np.cross(B,C))>0 else F[:,::-1]; return P,F,j,g
# ---- le bruit, et les pierres
_R={}
def bruit(P,l,g=0,o=3):
    """un bruit lisse de pas l, environ -1..1"""
    v=0.; a=1.
    for i in range(o): T=_R.setdefault((g+i*17)%97,np.random.default_rng(1000+(g+i*17)%97).normal(0,1,(24,)*3).astype('f4')); v=v+a*map_coordinates(T,(np.asarray(P).T/l*2**i+7.3*i)%24,order=2 if i==0 else 1,mode='grid-wrap'); a*=.5
    return v/1.25
def normales(P,F):
    n=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); N=np.zeros(P.shape); [np.add.at(N,F[:,i],n) for i in range(3)]; return N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-12)
def pierres(P,g,s,tordu=.09):
    """les blocs : pour chaque point, sa pierre et sa distance au joint (en mètres)"""
    from scipy.spatial import cKDTree
    s=np.array(s,float); R=np.random.default_rng(g*131+7); lo=P.min(0)-2*s; n=np.ceil((P.max(0)+2*s-lo)/s).astype(int); G=np.stack(np.meshgrid(*[np.arange(k) for k in n],indexing='ij'),-1).reshape(-1,3).astype(float); G[:,0]+=.5*(G[:,2]%2); G[:,1]+=.3*(G[:,2]%2); T=G+R.uniform(-.30,.30,G.shape)
    Q=(P-lo)/s+tordu*np.stack([bruit(P,.16,g+i,2) for i in range(3)],1); d,i=cKDTree(T).query(Q,k=2,p=5); a=T[i[:,0]]; e=(d[:,1]-d[:,0])*.56; return i[:,0],e*s.mean(),Q-a      # la norme 5 : des faces presque droites, comme des moellons
PIERRE,PALE,SOMBRE,JADE,JADE_P,OR_V,MOUSSE,MOUSSE_S=(np.array(c) for c in((.205,.165,.115),(.430,.300,.170),(.036,.029,.020),(.024,.088,.053),(.095,.205,.140),(.360,.260,.060),(.105,.118,.012),(.036,.044,.004)))
mel=lambda A,B,k:A*(1-np.clip(k,0,1))[:,None]+np.asarray(B)*np.clip(k,0,1)[:,None]
def taille(P,F,j,g,graine,s=(.112,.112,.094),f=1.,vert=1.,lisse=None):
    """fend la peau en blocs, l'ébrèche, la teinte. f : la force ; vert : la mousse ; lisse(P) : 1 là où rien ne se fend"""
    N=normales(P,F); i,e,q=pierres(P+np.c_[(g*.37)%1.1,(g*.53)%1.3,(g*.29)%.9],graine,s); n=i.max()+1; R=np.random.default_rng(graine+5); li=np.zeros(len(P)) if lisse is None else np.clip(lisse(P),0,1); ja=np.clip(j,0,1); fo=f*(1-li)*(1-.85*ja)
    i2,e2,_=pierres(P,graine+50,np.array(s)*.52,.30); fin_=st(bruit(P,.11,graine+9,2),-.35,.35)*(1-ja)*(1-li)
    l=.0036*(.6+.4*min(1.,f*1.2)); a=np.clip(e/l,0,4); jo=np.exp(-a**2*1.1); bi=np.exp(-np.clip(e,0,1)/(.0050*min(1.,f*1.2))); b1=bruit(P,.050,graine+1,4); b2=bruit(P,.013,graine+2,2)
    ecl=st(bruit(P,.040,graine+3,2),.75,1.25)*st(e,.045,.010)      # un éclat parti d'une arête
    h=fo*(-.0085*jo-.0022*bi+.0024*(R.uniform(-1,1,n)[i])*(1-jo)+.050*np.einsum('ij,ij->i',q,R.normal(0,1,(n,3))[i])*np.mean(s)*.55*(1-jo)-.007*ecl)+(1-.85*ja)*(.0016*b1+.0012*b2)*min(1.,f+.25)-.0045*f*fin_*np.exp(-(np.clip(e2,0,1)/.0045)**2)
    bj=bruit(P,.085,graine+31,3); vj=ja*np.exp(-(np.abs(bj)/.045)**2); h=h-.0008*vj      # le jade : ses veines d'or
    P2=P+N*h[:,None]; N2=normales(P2,F)
    C=np.tile(PIERRE,(len(P),1))*(R.uniform(.74,1.30,n)[i]*(1+.30*np.clip(b1,-1.4,1.4)))[:,None]; C=C*(1+np.outer(R.normal(0,.10,n)[i],(.6,0,-.7))); C=mel(C,PALE,.55*np.exp(-((e-.014*min(1.,f*1.2))/(.0085*min(1.,f*1.2)))**2)*fo*st(b1,-.9,.8)); C=mel(C,SOMBRE,.45*st(bruit(P*[1,1,.45],.075,graine+4,3),.35,1.3)); C=mel(C,SOMBRE*.45,.92*jo*np.clip(fo*1.4,0,1)*(1-li)); C=mel(C,SOMBRE*.7,.75*fin_*np.exp(-(np.clip(e2,0,1)/.0050)**2))
    J=np.tile(JADE,(len(P),1))*(1+.42*np.clip(bruit(P,.034,graine+6,3),-1.6,1.6))[:,None]; J=mel(J,JADE_P,.55*st(bruit(P,.060,graine+7,4),.55,1.5)); J=mel(J,OR_V,.80*vj); C=mel(C,J,ja)
    m=st(.62*N2[:,2]+.42*bruit(P,.085,graine+8,4)+.30*jo*fo+(vert-1.),.62,.92)*(1-.75*ja); P2=P2+N2*(m*(.0045+.0045*np.abs(bruit(P,.016,graine+12,2))))[:,None]; C=mel(C,MOUSSE*(1+.35*np.clip(bruit(P,.022,graine+13,2),-1.6,1.6))[:,None],.93*m); C=mel(C,MOUSSE_S,.60*st(m,.05,.35)*st(m,.75,.40)+.60*np.exp(-(np.clip(e,0,1)/.0055)**2)*fo*st(bruit(P,.13,graine+14,2),-.2,.6)*min(1.,vert)*(1-ja))
    return dict(P=P2,F=F,C=np.clip(C,.003,.9),jade=ja*(1-m),mousse=m)
# ---- les clefs gravées : des lignes de signes ; # la pierre en relief, . le creux où est le jade
def motif(L_,u,v):
    """L_ : les lignes du dessin, u et v de 0 à 1 (v = 1 en haut) ; rend 1 sur le trait, flou d'un quart de case"""
    from scipy.ndimage import gaussian_filter
    G=np.repeat(np.repeat(np.array([[c=='#' for c in l] for l in L_],float),6,0),6,1); G=gaussian_filter(G,1.1,mode='nearest'); return map_coordinates(G,[(1-v)*(G.shape[0]-1),u*(G.shape[1]-1)],order=1,mode='nearest')
CLEFS=['########','.......#','.#####.#','.#...#.#','.#.###.#','.#.....#','.#######']
CLEFS_P=['####..####','...#..#...','.#.####.#.','.#......#.','.########.']
def anneau(v,c,R,L0,L1,r0,r1,tours,bords=(.20,.22),ep=(1.,1.),relief=.011,jade=1.,ax=None,g=1,dessin=CLEFS):
    """une manchette : un fût (axe R[:,2], de L0 à L1, rayons r0 à r1), ses deux boudins, et au milieu la frise de clefs, pierre en relief sur jade"""
    R=np.array(R,float); H=L1-L0; m=max(r0,r1)*max(ep)+.05; Q=np.array([np.array(c)+R[:,2]*t+R[:,0]*a*m+R[:,1]*b*m for t in(L0,L1) for a in(-1,1) for b in(-1,1)]); lo,hi=Q.min(0)-.02,Q.max(0)+.02; L,p=v.sous(lo,hi); x,y,z=loc(p,c,R); x,y,z=np.broadcast_arrays(x/ep[0],y/ep[1],z); r=np.hypot(x,y); t=(z-L0)/H; rr=r0+(r1-r0)*np.clip(t,0,1); an=(np.arctan2(x,y)/(2*np.pi)+.5)
    b0,b1=bords; w=(t-b0)/(1-b0-b1); fr=(w>0)&(w<1); k=motif(dessin,(an*tours)%1.,np.clip(w,0,1)); s_=np.where(t<b0,t/b0,np.where(t>1-b1,(1-t)/b1,0.)); hb=np.where(t<b0,b0,b1)*H; bord=np.minimum(s_,1-s_)*hb; m_=np.where(t<b0,9,11); fe=np.abs(((an*m_+np.where(t<b0,.3,0.))%1.)-.5); fe=(.5-fe)*2*np.pi*rr/m_; bo=np.where(fr,0.,st(bord,-.001,.006)*(1-.42*np.exp(-(fe/.0042)**2)))
    ha=np.where(fr,relief*(1.5*k-.6),.019*bo); e=joint2(r-(rr+ha),np.abs(z-(L0+L1)/2)-H/2,.010)*.85; a=v.d[L]; q=e<a; v.d[L]=np.where(q,e,a); v.j[L]=np.where(q,np.where(fr&(k<.5),jade,0.),v.j[L]); v.g[L]=np.where(q,g,v.g[L]); return v
rx=lambda a:np.array([[1,0,0],[0,np.cos(np.radians(a)),-np.sin(np.radians(a))],[0,np.sin(np.radians(a)),np.cos(np.radians(a))]])
ry=lambda a:np.array([[np.cos(np.radians(a)),0,np.sin(np.radians(a))],[0,1,0],[-np.sin(np.radians(a)),0,np.cos(np.radians(a))]])
rz=lambda a:np.array([[np.cos(np.radians(a)),-np.sin(np.radians(a)),0],[np.sin(np.radians(a)),np.cos(np.radians(a)),0],[0,0,1]])
FACE=np.array([[1,0,0],[0,0,1],[0,1,0]],float)      # une dalle de face : u = x, v = z, l'épaisseur vers l'avant
# ---- le tronc
def tronc(pas):
    v=Vol((0,-.36,.74),(.50,.36,1.56),pas,True); B=v.boule
    B((0,.0,1.13),(.285,.200,.235),k=.05); B((.225,.010,1.165),(.115,.165,.180),k=.045)      # la cage, les grands dorsaux
    v.fuseau((0,-.075,1.360),(.330,-.045,1.330),.105,.085,k=.05); v.fuseau((0,-.02,1.28),(0,.035,1.45),.120,.108,k=.04); B((.150,-.150,1.23),(.170,.115,.170),k=.05)      # la nuque, le cou, le dos
    B((0,.015,.955),(.212,.160,.165),k=.05); B((0,.015,.850),(.245,.180,.105),k=.05)                       # la taille, le bassin
    v.plus(lambda p:ell(p,(.143,.122,1.226),(.158,.118,.098)),(-.03,-.02,1.10),(.33,.27,1.36),k=.008,g=2)      # les pectoraux
    for z,h,w,y in((1.094,.0365,.060,.162),(1.024,.0365,.059,.154),(.956,.034,.056,.148)): v.boite((.060,y,z),(w-.001,.050,h-.001),.017,rz(-6),k=.008,g=3)      # les tablettes du ventre
    return v
def dalles_(f):
    """la poitrine en plans francs : de chaque côté une dalle plate, une autre au milieu ; la plus haute l'emporte"""
    L_=[]
    for x0,x1,z0,z1,c in((.055,.185,1.21,1.34,.12),(.185,.285,1.22,1.36,.05),(0.,.035,1.12,1.34,.25)):
        x,z=np.meshgrid(np.linspace(x0,x1,16),np.linspace(z0,z1,16)); y=f(x,z); M=np.stack([x.ravel()*(x0>0),z.ravel(),np.ones(256)],1); a=np.linalg.lstsq(M,y.ravel(),rcond=None)[0]; e=(y.ravel()-M@a).max(); L_.append((a[0],a[1],a[2]+e*c))
    g=lambda x,z:np.minimum(*[a*x+b*z+c for a,b,c in L_[:2]]); g.milieu=lambda x,z:L_[2][1]*z+L_[2][2]; return g
def torse(pas,devant):
    """la cuirasse de jade : deux dalles à clefs, la barre du milieu, les brides des épaules ; elle épouse la poitrine"""
    v=Vol((0,-.20,1.08),(.34,.38,1.46),pas,True); S=[(.037,1.206),(.150,1.200),(.250,1.196),(.302,1.226),(.282,1.364),(.205,1.350),(.120,1.330),(.037,1.330)]
    def pl(S,e,av,r=.010,f=devant): return lambda p:joint2(poly(p[0],p[2],S),np.abs(p[1]-f(p[0],p[2])-av)-e,r)*.85
    lo,hi=(0,-.2,1.1),(.34,.38,1.46); v.plus(pl(S,.024,.014),lo,hi,k=.002,j=1.)
    # la clef creusée dans chaque dalle
    for T in([(.112,1.296),(.212,1.308),(.212,1.290),(.130,1.280),(.130,1.232),(.112,1.226)],[(.130,1.226),(.206,1.234),(.206,1.274),(.186,1.272),(.186,1.250),(.130,1.244)]): v.moins(lambda p,T=T:joint2(poly(p[0],p[2],T),-(p[1]-devant(p[0],p[2])-.018),.004),lo,hi,k=.004)
    v.plus(pl([(0,1.112),(.036,1.112),(.047,1.150),(.047,1.350),(0,1.350)],.024,.030,f=devant.milieu),(0,-.2,1.08),(.08,.38,1.40),k=.002,j=1.,g=2)
    return v
def brides(pas):
    """de part et d'autre du cou, la bride de jade qui passe sur l'épaule, son carré gravé"""
    v=Vol((.05,-.22,1.28),(.30,.24,1.54),pas); C=((.186,.118,1.345),(.196,.018,1.388),(.182,-.095,1.372))
    for i,(c,a) in enumerate(zip(C,(38,2,-36))): R=ry(24)@rx(a); v.boite(c,(.058,.056,.022),.010,R,k=.002,j=1. if i!=1 else 0.,g=i+1); v.boite(np.array(c)+R[:,2]*.022,(.036,.032,.012),.004,R,creux=True,k=.003); v.boite(np.array(c)+R[:,2]*.012,(.017,.014,.012),.004,R,k=.002,j=0. if i!=1 else 1.,g=i+4)
    return v
# ---- la tête
def tete(pas,o=(0,0,0)):
    """d'après la face et le profil : bandeau, sourcils de jade, nez, bouche close, menton carré"""
    v=Vol((0,-.17,1.33),(.17,.23,1.72),pas,True); L=lambda *a:[px(x,y) for x,y in a]
    v.boite((0,.010,1.525),(.098,.118,.098),.045,k=.01); v.boite((0,.075,1.480),(.093,.062,.080),.030,k=.02); v.boite((0,.070,1.435),(.092,.060,.040),.022,k=.012,g=1)
    v.plus(lambda p:joint2(np.sqrt((p[0]/.118)**4+((p[1]-.012)/.146)**4)**.5*.13-.13,np.abs(p[2]-1.600)-.026,.008),(0,-.17,1.55),(.16,.2,1.65),k=.002,g=2)      # le bandeau du front
    v.boite((.111,-.012,1.592),(.022,.050,.050),.008,k=.002,g=3)
    v.plaque((0,.118,0),FACE@np.eye(3),[(.006,1.5365),(.006,1.570),(.082,1.586),(.110,1.572),(.114,1.548),(.058,1.5445)],.047,.008,k=.002,j=1.,g=4)      # les sourcils
    v.boite((0,.122,1.553),(.008,.042,.020),.004,k=.002,j=1.,g=5)
    v.plaque((0,.105,0),FACE,[(.030,1.518),(.098,1.522),(.104,1.500),(.086,1.476),(.050,1.468),(.030,1.492)],.040,.012,k=.006,j=.42,g=6)      # les pommettes
    v.boite((.050,.160,1.5300),(.030,.034,.0095),.005,ry(-7),creux=True,k=.004)
    v.plaque((0,.110,0),FACE,[(0,1.500),(.026,1.500),(.050,1.462),(.066,1.436),(.060,1.424),(0,1.430)],.046,.010,k=.006,g=7)      # le mufle
    v.plaque((0,.140,0),FACE,[(0,1.554),(.012,1.554),(.017,1.518),(.034,1.506),(.035,1.494),(.022,1.489),(0,1.487)],.036,.009,k=.004,j=.45,g=8); v.boite((0,.172,1.500),(.017,.014,.012),.008,k=.006,j=.45,g=8)      # le nez
    v.boite((.019,.182,1.4895),(.0075,.010,.0045),.003,creux=True,k=.003)
    v.fuseau((0,.151,1.4655),(.034,.147,1.4615),.0080,k=.010,g=7); v.fuseau((.034,.147,1.4615),(.060,.131,1.4430),.0080,.0065,k=.010,g=7); v.fuseau((0,.152,1.4440),(.030,.149,1.4410),.0085,k=.008,g=10); v.fuseau((.030,.149,1.4410),(.054,.134,1.4280),.0080,.0065,k=.008,g=10)      # les lèvres
    v.moins(lambda p:np.maximum(np.abs(p[2]-(1.4545-.010*np.clip(p[0]/.03,0,9)**2*.6))-.0022,p[0]-.058),(0,.13,1.42),(.07,.2,1.47),k=.004)
    v.plaque((0,.070,0),FACE,[(.060,1.468),(.104,1.480),(.104,1.418),(.088,1.402),(.052,1.408)],.060,.010,k=.004,j=.22,g=11)      # les joues basses
    v.plaque((0,.125,0),FACE@rx(0),[(0,1.426),(.030,1.426),(.052,1.418),(.055,1.402),(.043,1.386),(0,1.383)],.050,.013,k=.003,j=.36,g=12); v.moins(lambda p:np.maximum(p[0]-.0022,np.abs(p[2]-1.405)-.018),(0,.15,1.38),(.02,.2,1.43),k=.003)
    return v
def oreilles(pas):
    v=Vol((.095,-.07,1.41),(.21,.10,1.55),pas); c=np.array((.152,.018,1.478)); R=rz(-38)@np.array([[0,0,1],[1,0,0],[0,1,0]],float)      # le disque regarde vers l'avant et le côté
    R=np.stack([np.cross((0,0,1.),nz((.62,.78,0))),(0,0,1.),nz((.62,.78,0))],1)
    def f(p): x,y,w=loc(p,c,R); r=np.hypot(x,y); d=joint2(r-.058,np.abs(w)-.032,.009); d=np.maximum(d,-joint2(np.abs(r-.0425)-.0022,-(w-.026),.002)); return np.maximum(d,-(joint2(r-.0205,-(w+.010),.004)))
    return v.plus(f,c-.09,c+.09,k=.002)
FAN=((0.,.090,.232,.046,.052,0),(25.,.100,.204,.031,.040,1),(50.,.098,.248,.032,.043,0),(74.,.100,.258,.033,.046,1),(97.,.100,.272,.036,.050,0))      # l'angle, du pied à la pointe, demi-largeurs, jade ou pierre
def coiffe(pas):
    """les neuf rayons de pierre et de jade, évidés, et le médaillon du front"""
    v=Vol((0,-.24,1.40),(.31,.19,1.80),pas,True); c0=np.array((0,0,1.532))
    for i,(a,r0,r1,w0,w1,ja) in enumerate(FAN):
        s,c=np.sin(np.radians(a)),np.cos(np.radians(a)); u=np.array((c,0,-s)); d=np.array((s,-.30-.12*s,c)); d=nz(d); u=nz(u-d*(u@d)); n=np.cross(u,d); n=n if n[1]>0 else -n; R=np.stack([u,d,n],1); o=c0+np.array((0,.062-.105*s,0)); S=[(-w0,r0),(-w1,r1),(w1,r1),(w0,r0)]; e=.034+.016*s
        v.plaque(o,R,S,e,.008,k=.001,j=float(ja),g=i+1); m=(r0+r1)/2; k=lambda q:(w0+(w1-w0)*(q-r0)/(r1-r0))-.0150; T=[(-k(r0+.02),r0+.012),(-k(r1-.02),r1-.021),(k(r1-.02),r1-.021),(k(r0+.02),r0+.012)]; v.plaque(o+n*(e+.004),R,T,.018,.004,creux=True,k=.003); q=.52; T2=[(x*q,y0) for x,y0 in((T[0][0],r0+.012),(T[1][0],r1-.032),(T[2][0],r1-.032),(T[3][0],r0+.012))]; v.plaque(o+n*(e-.010),R,T2,.010,.004,k=.001,j=1.,g=i+8)
        v.plaque(o-n*(e*.4),R,[(-w0*.9,r0-.02),(-w1*.8,r1-.03),(w1*.8,r1-.03),(w0*.9,r0-.02)],e*1.25,.010,k=.001,g=i+1)
    v.boite((0,-.045,1.590),(.090,.090,.060),.04,k=.01,g=20)
    R=rx(-14); c=np.array((0,.150,1.628)); v.boite(c,(.045,.024,.047),.007,R,k=.001,g=21); v.boite(c+R[:,1]*.026,(.0225,.014,.0235),.003,R,creux=True,k=.002); v.boite(c+R[:,1]*.014,(.0225,.006,.0235),.002,R,k=.001,j=1.,g=22); v.boite(c+R[:,1]*.022+R[:,2]*.004,(.012,.006,.010),.003,R,k=.001,g=23); return v
# ---- le bras gauche : a l'épaule, b le coude, c le poignet
def bras(pas,a,b):
    a,b=np.array(a),np.array(b); v=Vol(np.minimum(a,b)-.21,np.maximum(a,b)+.21,pas); d=nz(b-a); L=np.linalg.norm(b-a); R=np.stack([nz(np.cross(np.array((0,1.,0)),d)),np.array((0,1.,0)),d],1); R[:,1]=np.cross(R[:,2],R[:,0]); R[:,0]*=np.sign(R[0,0]); O=lambda x,y,z:a+R@np.array((x,y,z))
    f=lambda c,r,**o:v.plus(lambda p:ell(loc(p,c,R),(0,0,0),r),c-max(r)-.02,c+max(r)+.02,**o)
    f(O(.012,.0,.035),(.140,.160,.150),k=.03); f(O(.022,.052,L*.60),(.100,.088,.135),k=.012,g=2); f(O(.014,-.050,L*.60),(.104,.090,.145),k=.012,g=3); f(O(.030,.0,L*.70),(.104,.090,.120),k=.02); f(O(.0,.0,L),(.100,.104,.095),k=.03)
    return v
def epauliere(pas,a,b):
    a,b=np.array(a),np.array(b); v=Vol(np.minimum(a,b)-.23,np.maximum(a,b)+.23,pas); d=nz(b-a); R=np.stack([nz(np.cross(np.array((0,1.,0)),d)),np.array((0,1.,0)),d],1); R[:,1]=np.cross(R[:,2],R[:,0]); R[:,0]*=np.sign(R[0,0]); O=lambda x,y,z:a+R@np.array((x,y,z))
    for z0,z1,ex,g in((-.165,-.070,.020,1),(-.078,.004,.032,2),(-.004,.082,.044,3)):      # les deux rangs d'épaulière
        def h(p,z0=z0,z1=z1,ex=ex):
            x,y,z=loc(p,O(.012,0,.035),R); q=np.maximum(ell((x,y,z),(0,0,0),(.140+ex,.160+ex,.150+ex)),-ell((x,y,z),(0,0,0),(.112+ex,.132+ex,.122+ex))); w=z+.035; return joint2(joint2(q,np.maximum(w-z1-.05*np.clip(x,-.1,.2),z0-w),.007),-x-.095,.008)
        v.plus(h,a-.24,a+.24,k=.002,g=g)
    return v
def avantbras(pas,b,c):
    b,c=np.array(b),np.array(c); v=Vol(np.minimum(b,c)-.23,np.maximum(b,c)+.23,pas); d=nz(c-b); L=np.linalg.norm(c-b); x=nz(np.cross((0,1.,0),d)); R=np.stack([x,np.cross(d,x),d],1); O=lambda x,y,z:b+R@np.array((x,y,z)); f=lambda c,r,**o:v.plus(lambda p:ell(loc(p,c,R),(0,0,0),r),c-max(r)-.02,c+max(r)+.02,**o)
    f(O(0,0,.0),(.104,.108,.100),k=.03); f(O(.005,.010,.070),(.122,.128,.110),k=.03); f(O(.012,.030,L*.98),(.104,.080,.085),k=.03); f(O(0,0,L*1.02),(.106,.098,.075),k=.03); return v
def manchette(pas,b,c):
    b,c=np.array(b),np.array(c); v=Vol(np.minimum(b,c)-.23,np.maximum(b,c)+.23,pas); d=nz(c-b); L=np.linalg.norm(c-b); x=nz(np.cross((0,1.,0),d)); return creuse_(anneau(v,b,np.stack([x,np.cross(d,x),d],1),L*.20,L*.985,.130,.154,6,ep=(1.,.98)),b,d,.100)
def creuse_(v,o,d,r):
    """ôte le cœur d'une manchette : le membre le remplit"""
    p=(v.ax[0][:,None,None]-o[0],v.ax[1][None,:,None]-o[1],v.ax[2][None,None,:]-o[2]); t=sum(a*b for a,b in zip(p,d)); v.d=np.maximum(v.d,r-np.sqrt(np.maximum(sum(a*a for a in p)-t*t,0))).astype('f4'); return v
def main(pas,c,f,ac,n,doigts,L):
    """la paume (f vers les doigts, ac vers le pouce, n vers le dedans) et ses quinze phalanges ; doigts : {os: (tête, bout)}"""
    R=np.stack([ac,n,f],1); V_=[]; v=Vol(c-.22,c+.24,pas); v.boite(c+f*L*.52-n*.010,(.112,.064,L*.62),.034,R,k=.02); v.boite(c+f*L*.12,(.108,.092,.090),.046,R,k=.03); v.fuseau(c+f*L*.25+ac*.050,c+f*L*.55+ac*.090+n*.020,.050,.044,k=.02); V_.append((None,v))
    for os_,(p,q) in doigts.items():
        i=int(os_.split('_')[1]); th=os_.startswith('thumb'); r=(.0415,.0395,.0360)[i-1]*(1.14 if th else 1.)*(.90 if os_.startswith('pinky') else 1.); d=nz(q-p); l=np.linalg.norm(q-p); x=nz(ac-d*(ac@d)) if not th else nz(n-d*(n@d)); T=np.stack([x,np.cross(d,x),d],1); w=Vol(np.minimum(p,q)-.07,np.maximum(p,q)+.07,pas)
        w.boite((p+q)/2,(r*.93,r,l/2+r*.42),r*.55,T,k=.001); V_.append((os_,w))
    return V_
# ---- la jambe gauche : h la hanche, g le genou, a la cheville, o le bout du pied
def cuisse(pas,h,g):
    h,g=np.array(h),np.array(g); v=Vol(np.minimum(h,g)-.20,np.maximum(h,g)+.20,pas); m=lambda t:h+(g-h)*t; e=np.array
    v.boule(m(.12)+e((.020,.0,0)),(.150,.165,.145),k=.04); v.boule(m(.48)+e((.018,.015,0)),(.146,.162,.190),k=.04); v.boule(m(1.)+e((0,.0,.02)),(.104,.112,.110),k=.04); v.boite(m(.90)+e((.0,.105,0)),(.074,.040,.046),.020,rx(-12),k=.004,g=1); return v
def jambe(pas,g,a):
    g,a=np.array(g),np.array(a); v=Vol(np.minimum(g,a)-(.21,.21,.12),np.maximum(g,a)+(.21,.21,.10),pas); d=nz(g-a); x=nz(np.cross((0,1.,0),d)); R=np.stack([x,np.cross(d,x),d],1); L=np.linalg.norm(g-a); f=lambda c,r,**o:v.plus(lambda p:ell(p,c,r),c-max(r)-.02,c+max(r)+.02,**o)
    f(g,(.108,.114,.095),k=.03); f(a+d*L*.62+np.array((0,-.030,0)),(.112,.122,.120),k=.03); f(a+d*.01,(.098,.102,.080),k=.03)
    def genou(p): x_,y_,z=loc(p,g,R); r=np.sqrt((x_/1.)**2+((y_+.004)/1.03)**2); w=z+.045; return joint2(r-(.156-.10*np.abs(w)**1.3),np.abs(w)-.056,.014)
    v.plus(genou,g-.21,g+.21,k=.002,g=2); return v
def jambiere(pas,g,a):
    g,a=np.array(g),np.array(a); v=Vol(np.minimum(g,a)-(.21,.21,.12),np.maximum(g,a)+(.21,.21,.10),pas); d=nz(g-a); x=nz(np.cross((0,1.,0),d)); L=np.linalg.norm(g-a); return creuse_(anneau(v,a,np.stack([x,np.cross(d,x),d],1),L*.09,L*.70,.132,.140,6,bords=(.22,.03),ep=(1.,1.04),relief=.012,jade=.30),a,d,.100)
def pied(pas,a,o):
    """a la cheville, o la pointe : le cou-de-pied en dos d'âne, cinq gros orteils carrés"""
    a,o=np.array(a),np.array(o); v=Vol((a[0]-.24,a[1]-.20,-.03),(a[0]+.24,o[1]+.12,a[2]+.14),pas); y0,y1=a[1],o[1]; X=lambda t:a[0]+(o[0]-a[0])*t
    v.boule((a[0],y0-.010,a[2]),(.112,.116,.092),k=.03); v.boule((X(.0),y0-.045,.066),(.112,.096,.090),k=.03); v.fuseau((a[0],y0+.020,.110),(X(.6),y0+(y1-y0)*.55,.066),.112,.086,k=.04); v.boite((X(.55)+.006,y0+(y1-y0)*.52,.050),(.138,.115,.062),.040,k=.04)
    for i,(x,l,r) in enumerate(((-.110,.022,.058),(-.032,.036,.047),(.036,.020,.043),(.096,.000,.039),(.146,-.030,.035))): v.boite((X(1.)+x,y1-.040+l,r*.92),(r*.88,.058,r*.96),r*.55,rz(-x*60)@rx(-10),k=.003,g=i+1); v.boite((X(1.)+x*1.05,y1+.012+l,r*1.62),(r*.60,.022,.007),.004,rz(-x*60)@rx(-24),k=.001,g=i+7)
    v.moins(lambda p:p[2]-.0+0*p[0]+0*p[1],(a[0]-.25,a[1]-.25,-.05),(a[0]+.25,o[1]+.13,.03),k=.004); return v
# ---- la ceinture : l'anneau, le masque, le tablier de pierre, les dalles qui pendent
ZC,CA,CB=.922,.272,.222      # sa hauteur, ses demi-axes
def ceinture(pas):
    v=Vol((-.35,-.30,.84),(.35,.32,1.0),pas); anneau(v,(0,.020,0),np.eye(3),ZC-.043,ZC+.043,CA,CA,14,bords=(.16,.16),ep=(1.,CB/CA),relief=.010,dessin=CLEFS_P); q=v.d; x,y=v.ax[0][:,None,None],v.ax[1][None,:,None]; r=np.sqrt((x/CA)**2+((y-.020)/CB)**2); v.d=np.maximum(v.d,(.86-r)*CB).astype('f4'); return v
def masque(pas):
    """le visage de pierre dans son soleil carré"""
    v=Vol((0,.16,.76),(.17,.40,1.02),pas,True); L=lambda *a:[px(x,y) for x,y in a]; zy=lambda y:(865-(y/3.333+370))*K; xx=lambda x:abs(x-540)/3.333*K*1.; Q=lambda *a:[(xx(x),zy(y)) for x,y in a]; o=lambda f:(0,f,0)
    v.plaque(o(.262),FACE,Q((540,40),(470,40),(330,46),(335,215),(370,235),(370,300),(470,310),(540,312)),.030,.010,k=.001); v.plaque(o(.292),FACE,Q((540,75),(375,75),(375,190),(400,205),(400,270),(540,272)),.010,.004,creux=True,k=.002)
    for a in(30,62,92,125,150): s,c=np.sin(np.radians(a)),np.cos(np.radians(a)); R=np.stack([(c,0,-s),(s,0,c),(0,1,0)],1); v.plaque((0,.282,zy(170)),R,[(-.011,.03),(-.020,.100),(.020,.100),(.011,.03)],.010,.004,k=.001,j=1.,g=int(a))
    v.plaque(o(.290),FACE,Q((540,5),(478,5),(472,90),(540,92)),.022,.007,k=.001,j=1.,g=2); v.plaque(o(.312),FACE,Q((540,40),(505,40),(505,92),(540,92)),.010,.003,creux=True,k=.002)
    v.plaque(o(.292),FACE,Q((540,95),(430,98),(422,180),(445,215),(480,245),(540,250)),.030,.010,k=.002,g=3)      # la face
    v.plaque(o(.322),FACE,Q((528,132),(430,108),(424,132),(500,158),(528,158)),.018,.005,k=.002,g=4); v.boite((xx(486),.330,zy(168)),(xx(486-24)-xx(486),.014,.0045),.003,creux=True,k=.002)
    v.plaque(o(.326),FACE,Q((540,120),(526,120),(520,175),(498,196),(500,214),(540,216)),.024,.006,k=.002,g=5); v.boite((xx(462),.318,zy(252)),(.0115,.024,.021),.007,k=.002,g=6)
    v.plaque(o(.306),FACE,Q((540,218),(492,222),(476,262),(482,330),(540,334)),.028,.007,k=.002,g=7); v.boite((0,.340,zy(248)),(.034,.012,.0060),.003,creux=True,k=.002); [v.boite((xx(x),.336,zy(302)),(.0016,.010,.020),.001,creux=True,k=.002) for x in(540-14,540-36)]
    return v
def tablier(pas):
    """le cadre de pierre et sa pointe ; dedans, les dalles de jade"""
    v=Vol((0,.17,.36),(.15,.36,.86),pas,True); zy=lambda y:(865-(y/3.333+370))*K; xx=lambda x:abs(x-540)/3.333*K; Q=lambda *a:[(xx(x),zy(y)) for x,y in a]; R=FACE.copy(); c=(0,.262,0)
    v.plaque(c,R,Q((540,290),(376,290),(360,722),(440,742),(440,830),(500,872),(540,874)),.021,.008,k=.001); v.plaque((0,.286,0),R,Q((540,250),(425,250),(418,646),(480,652),(492,742),(492,792),(540,794)),.014,.004,creux=True,k=.003)
    for i in range(6): v.plaque((0,.274,0),R,Q((540,318+i*56),(434,318+i*56),(431,370+i*56),(540,370+i*56)),.012,.004,k=.001,j=1.,g=i+1)
    v.plaque((0,.270,0),R,Q((540,730),(498,730),(498,788),(540,788)),.010,.004,k=.001,j=1.,g=9); return v
TASSES=((33.,.250,.036,.043,13.,1),(62.,.265,.040,.062,25.,0),(95.,.250,.044,.058,20.,1),(126.,.260,.044,.066,20.,0),(155.,.255,.044,.052,13.,1))      # l'angle depuis l'avant, la longueur, demi-largeurs haut et bas, l'écart du bas, gravée ou non
def tasses(pas,sens):
    L_=[]
    for i,(a,l,w0,w1,ev,gr) in enumerate(TASSES):
        s,c=np.sin(np.radians(a))*sens,np.cos(np.radians(a)); o=np.array((CA*.985*s,.020+CB*.985*c,ZC-.020)); n=nz((s/CA,c/CB,0)); u=np.cross(n,(0,0,1.)); d=nz(-np.cos(np.radians(ev))*np.array((0,0,1.))+np.sin(np.radians(ev))*n); m=nz(np.cross(d,u)); m=m if m@n>0 else -m; R=np.stack([u,-d,m],1); v=Vol(np.minimum(o,o+d*l)-.13,np.maximum(o,o+d*l)+.13,pas)
        v.plaque(o,R,[(-w0,0),(-w1,-l+.012),(-w1*.7,-l),(w1*.7,-l),(w1,-l+.012),(w0,0)],.0165,.007,k=.001)
        if gr:
            t=.012; v.plaque(o+m*.018,R,[(-w0+t,-.03),(-w1+t+.004,-l+.030),(w1-t-.004,-l+.030),(w0-t,-.03)],.0100,.003,creux=True,k=.002); v.plaque(o+m*.006,R,[(-w0+t,-.03),(-w1+t+.004,-l+.030),(w1-t-.004,-l+.030),(w0-t,-.03)],.0055,.002,k=.001,j=1.,g=2)
            for S in([(-.012,-.03),(-.012,-l*.52),(.022,-l*.52),(.022,-l*.42),(.003,-l*.42),(.003,-.03)],[(-w1*.62,-l*.66),(w1*.30,-l*.66),(w1*.30,-l+.028),(w1*.08,-l+.028),(w1*.08,-l*.74),(-w1*.62,-l*.74)]): v.plaque(o+m*.012,R,S,.0085,.003,k=.001,g=3)
        else: [v.moins(lambda p,z=z:np.maximum(np.abs(loc(p,o,R)[1]+z)-.0022,-(loc(p,o,R)[2]-.010)),o-.4,o+.4,k=.004) for z in(l*.36,l*.70)]
        L_.append((a*sens,o,n,l,v))
    return L_
def forme(J,pas=.007,dit=lambda *a:None):
    """tout le gardien. J : les articulations bras pendants (épaule, coude, poignet, main (f, a, n, L), doigts, hanche, genou, cheville, pointe), côté gauche puis droit. Rend [(nom, os ou poids, peau)]"""
    O=[]; pose=lambda nom,os_,v,g,**o:(O.append((nom,os_,taille(*v.peau(),g,**o))),dit(nom,len(O[-1][2]['P'])))
    t=tronc(pas); x=t.ax[0]; z=t.ax[2]; d=t.d; f=np.array([[t.ax[1][np.flatnonzero(d[i,:,k]<0)[-1]] if (d[i,:,k]<0).any() else -.2 for k in range(len(z))] for i in range(len(x))]); from scipy.ndimage import gaussian_filter,maximum_filter; f=gaussian_filter(maximum_filter(f,int(.070/pas)|1,mode='nearest'),.026/pas,mode='nearest'); devant=lambda a,b:map_coordinates(f,[c/pas for c in np.broadcast_arrays(a,b-z[0])],order=1,mode='nearest'); devant=dalles_(devant)
    pose('tronc','tronc',t,1,f=.85,vert=1.05,lisse=lambda P:np.where(P[:,1]>.06,.62*st(P[:,2],1.10,1.16)*st(P[:,2],1.40,1.34)+.55*(np.abs(P[:,0])<.125)*(P[:,2]>.92)*(P[:,2]<=1.13),0)); pose('cuirasse','spine_03',torse(pas*.60,devant),2,f=.5,vert=.72)
    q=pas*.72; pose('tete','head',tete(q*.8),3,s=(.09,.09,.08),f=.34,vert=.70); pose('coiffe','head',coiffe(q),4,s=(.10,.10,.10),f=.34,vert=.86); pose('ceinture','pelvis',ceinture(q),5,f=.35,vert=.85); pose('masque','pelvis',masque(q*.8),6,s=(.09,.09,.08),f=.22,vert=.72); pose('tablier','tablier',tablier(q),7,f=.35,vert=.72)
    for i,c in enumerate('lr'):
        s=1-2*i; j=J[c]; m=np.array((s,1,1)); g=lambda k:np.array(j[k])*m; mi=lambda P:P*m
        def pm(nom,os_,v,gr,**o): P,F,ja,ge=v.peau(); P=mi(P); F=F if s>0 else F[:,::-1]; O.append((nom,os_,taille(P,F,ja,ge,gr,**o))); dit(nom,len(P))
        pm('oreille','head',oreilles(q),10+i,f=.2,vert=.6,s=(.07,.07,.07)); pm('bride','spine_03',brides(q),12+i,f=.4,vert=.9); pm('bras','upperarm_'+c,bras(pas,g('epaule'),g('coude')),14+i,vert=1.12); pm('epauliere','upperarm_'+c,epauliere(q,g('epaule'),g('coude')),18+i,s=(.12,.12,.13),f=.6,vert=1.08); pm('avantbras','lowerarm_'+c,avantbras(pas,g('coude'),g('poignet')),16+i,vert=.93); pm('manchette','lowerarm_'+c,manchette(q,g('coude'),g('poignet')),66+i,s=(.12,.12,.12),f=.30,vert=.86)
        ma=j['main']; D={k:(np.array(a)*m,np.array(b)*m) for k,(a,b) in j['doigts'].items()}
        for k,(os_,v) in enumerate(main(q*.9,g('poignet'),ma[0]*m,ma[1]*m,ma[2]*m,D,ma[3])): pm('main' if os_ is None else 'doigt',(os_ or 'hand')+'_'+c,v,20+20*i+k,s=(.105,.105,.095),f=.55 if os_ is None else .22,vert=.86)
        pm('cuisse','thigh_'+c,cuisse(pas,g('hanche'),g('genou')),60+i,vert=1.16); pm('jambe','calf_'+c,jambe(pas*.9,g('genou'),g('cheville')),62+i,f=.8,vert=1.0); pm('jambiere','calf_'+c,jambiere(q,g('genou'),g('cheville')),68+i,s=(.12,.12,.12),f=.30,vert=.86); pm('pied','pied_'+c,pied(q,g('cheville'),g('pointe')),64+i,s=(.15,.15,.13),f=.42,vert=.90)
        for k,(a,o,n,l,v) in enumerate(tasses(q,s)): O.append((f'tasse{k}',('tasse',c,a,o,l),taille(*v.peau(),70+10*i+k,f=.35,vert=.88)))
    return O
def apercu(O,out,vues=((0,0),(38,4),(90,2),(180,4)),n=1100,cadre=None,pas=.007):
    """des vues ombrées, point par point (sans Blender)"""
    from PIL import Image; W=[]; P=np.concatenate([o['P'] for _,_,o in O]); N=np.concatenate([normales(o['P'],o['F']) for _,_,o in O]); C=np.concatenate([o['C'] for _,_,o in O]); cz,h=cadre or (.89,1.86); k=n/h
    for az,el in vues:
        a,e=np.radians(az),np.radians(el); D=np.array([np.sin(a)*np.cos(e),np.cos(a)*np.cos(e),np.sin(e)]); U=np.array([-np.sin(a)*np.sin(e),-np.cos(a)*np.sin(e),np.cos(e)]); R_=np.cross(D,U)*-1.; w=int(n*.80); x=((P@R_)*k+w/2).astype(int); y=(n/2-((P-[0,0,cz])@U)*k).astype(int); z=P@D; L_=nz(D*.8+U*.75-R_*.6); ta=max(2,int(np.ceil(k*pas*.80))); ok=(N@D>-.05)&(x>0)&(x<w-ta)&(y>0)&(y<n-ta); c=C*(.10+.95*np.clip(N@L_,0,1))[:,None]*1.35; B=np.full((n,w),-9.); I=np.full((n,w,3),.12)
        ta=max(2,int(np.ceil(k*pas*.80)))
        for dx in range(ta):
            for dy in range(ta): i=np.flatnonzero(ok); i=i[np.argsort(z[i])]; yy,xx=y[i]+dy,x[i]+dx; m=z[i]>B[yy,xx]; i,yy,xx=i[m],yy[m],xx[m]; B[yy,xx]=z[i]; I[yy,xx]=c[i]
        W.append(I)
    I=np.concatenate(W,1); Image.fromarray((np.clip(I,0,1)**(1/2.2)*255).astype('u1')).save(out)
