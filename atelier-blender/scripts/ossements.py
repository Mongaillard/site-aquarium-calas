# ossements.py : le squelette des Morts-vivants, sculpté os par os dans un champ de distances (comme les bêtes de cheval_corps.py), d'après les
# images de référence de l'auteur. Le crâne est décrit en fractions de sa hauteur : x de côté, f vers l'avant, z du menton (0) au sommet (1).
#   ossements.py crane|tout [pas]      refait les os (perso/os-<nom>.npz) : sommets, facettes, et par sommet le creux (la crasse), la peau séchée, la dent
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from math import pi,cos,sin
SORTIE=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'perso')
st=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def lisse_min(a,b,k): h=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-h*h*k*.25
class Champ:
    """une grille de distances ; chaque forme ne touche que son voisinage"""
    def __init__(s,lo,hi,pas):
        s.pas=pas; s.lo=np.array(lo,float); s.a=[np.arange(l,h+pas,pas,dtype=np.float32) for l,h in zip(lo,hi)]; s.f=np.full([len(a) for a in s.a],.05,np.float32); s.m={}
    def bloc(s,lo,hi,marge):
        I=[]
        for i in range(3):
            a=int(np.floor((lo[i]-marge-s.lo[i])/s.pas)); b=int(np.ceil((hi[i]+marge-s.lo[i])/s.pas))+1; a=max(0,a); b=min(len(s.a[i]),b)
            if b<=a: return None,None
            I.append(slice(a,b))
        return tuple(I),np.stack(np.meshgrid(*[s.a[i][I[i]] for i in range(3)],indexing='ij'),-1)
    def _mets(s,I,d,k,signe,marque=None):
        f=s.f[I]
        if signe>0:
            if marque:
                if marque not in s.m: s.m[marque]=np.zeros(s.f.shape,np.float32)
                s.m[marque][I]=np.where(d<f,1.,s.m[marque][I])
            s.f[I]=lisse_min(f,d,k)
        else: s.f[I]=-lisse_min(-f,d,k)
    def cone(s,a,b,ra,rb,k=.004,signe=1,marque=None,plat=None):
        """un os rond de a à b ; plat=(axe, facteur) : aminci dans cette direction"""
        a,b=np.array(a,float),np.array(b,float); r=max(ra,rb); e=r*(1 if plat is None else max(1,1/plat[1]) if plat[1]>1 else 1)
        I,P=s.bloc(np.minimum(a,b)-e,np.maximum(a,b)+e,k+.006)
        if I is None: return
        d=b-a; l=d@d; Q=P-a; t=np.clip(Q@d/l,0,1) if l>1e-12 else np.zeros(P.shape[:3]); q=Q-t[...,None]*d
        if plat is not None: n=np.array(plat[0],float); n/=np.linalg.norm(n); c=q@n; q=q+(c*(1/plat[1]-1))[...,None]*n
        s._mets(I,(np.sqrt((q*q).sum(-1))-(ra+(rb-ra)*t)).astype(np.float32),k,signe,marque)
    def chaine(s,P,R,k=.004,signe=1,marque=None,plat=None):
        R=[R]*len(P) if np.isscalar(R) else R
        for i in range(len(P)-1): s.cone(P[i],P[i+1],R[i],R[i+1],k,signe,marque,plat)
    def oeuf(s,c,r,k=.004,signe=1,axes=None,marque=None,p=2.):
        """un ellipsoïde (p>2 : plus carré)"""
        c=np.array(c,float); r=np.array(r,float); m=max(r); I,P=s.bloc(c-m,c+m,k+.006)
        if I is None: return
        q=P-c
        if axes is not None: q=q@np.array(axes,float).T
        u=np.abs(q/r); n=(u**p).sum(-1)**(1/p); g=np.sqrt(((q/r**2)**2).sum(-1))+1e-9; n2=np.sqrt((u*u).sum(-1)); s._mets(I,((n-1)*np.minimum(np.maximum(n2,1e-3)/g,m)).astype(np.float32),k,signe,marque)
    def bruit(s,ech,graine=0):
        """un champ de hasard lisse, dont les bosses font `ech` mètres"""
        from scipy.ndimage import map_coordinates; r=np.random.default_rng(graine); n=[int((a[-1]-a[0])/ech)+5 for a in s.a]; g=r.normal(0,1,n).astype(np.float32); X=[(a-a[0])/ech+1.5 for a in s.a]
        for ax in range(3):      # une interpolation par axe : la grille entière tient en mémoire
            c=X[ax]; i=np.floor(c).astype(int); t=(c-i).astype(np.float32); t=t*t*(3-2*t); sh=[1,1,1]; sh[ax]=-1; t=t.reshape(sh); g=np.take(g,i,axis=ax)*(1-t)+np.take(g,i+1,axis=ax)*t
        return g
    def lit(s,P,f=None):
        from scipy.ndimage import map_coordinates; return map_coordinates(s.f if f is None else f,((np.atleast_2d(P)-s.lo)/s.pas).T,order=1,mode='nearest')
    def pose(s,P,n=8):
        """ramène des points sur la surface"""
        P=np.array(P,float); e=s.pas*1.5
        for _ in range(n): G=np.stack([s.lit(P+d)-s.lit(P-d) for d in np.eye(3)*e],1)/(2*e); G/=np.maximum(np.linalg.norm(G,axis=1,keepdims=True),.35); P=P-G*s.lit(P)[:,None]*.8
        return P,G/np.maximum(np.linalg.norm(G,axis=1,keepdims=True),1e-6)
    def fente(s,P,l,graine=0,tremble=.0016):
        """une fêlure qui suit la surface : un sillon fin, tremblé, plus large au milieu"""
        r=np.random.default_rng(graine); Q=lisse_courbe(P,16); T=np.cumsum(r.normal(0,1,Q.shape),0); T-=np.linspace(0,1,len(Q))[:,None]*T[-1]; Q=Q+T*tremble*.35+r.normal(0,tremble*.30,Q.shape); Q,_=s.pose(Q)
        for i in range(len(Q)-1): t=(i+.5)/(len(Q)-1); w=l*(.35+.65*sin(pi*t)**.6)*r.uniform(.7,1.25); s.cone(Q[i],Q[i+1],w,w,.0006,-1); s.tache('fente',Q[i],Q[i+1],w+s.pas*.35)
    def tache(s,nom,a,b,r):
        """une marque sur la surface, sans rien sculpter"""
        a,b=np.array(a,float),np.array(b,float); I,P=s.bloc(np.minimum(a,b)-r,np.maximum(a,b)+r,.003)
        if I is None: return
        d=b-a; t=np.clip((P-a)@d/max(d@d,1e-12),0,1); q=np.linalg.norm(P-a-t[...,None]*d,axis=-1); s.m.setdefault(nom,np.zeros(s.f.shape,np.float32)); s.m[nom][I]=np.maximum(s.m[nom][I],np.clip((r-q)/s.pas+.5,0,1))
    def lambeau(s,P,l,e=.0022,graine=0,k=.0012,fibres=1.,plan=None):
        """de la peau séchée plaquée sur l'os : une bande de largeur l, aux bords rongés, striée dans sa longueur"""
        Q=lisse_courbe(P,8); m=max(l)*1.7 if not np.isscalar(l) else l*1.7; L_=np.interp(np.linspace(0,1,len(Q)),np.linspace(0,1,len(P)),[l]*len(P) if np.isscalar(l) else l); I,X=s.bloc(Q.min(0)-m,Q.max(0)+m,.002)
        if I is None: return
        D=np.full(X.shape[:3],9.,np.float32); U=np.zeros_like(D); Vl=np.zeros_like(D); ce=(s.lo+np.array([a[-1] for a in s.a]))/2; lu=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))])
        for i in range(len(Q)-1): d=Q[i+1]-Q[i]; t=np.clip((X-Q[i])@d/(d@d),0,1); q=np.linalg.norm(X-Q[i]-t[...,None]*d,axis=-1)-(L_[i]+(L_[i+1]-L_[i])*t); c=q<D; D=np.where(c,q,D); U=np.where(c,lu[i]+t*np.linalg.norm(d),U); co=np.cross(d,Q[i]-ce); co/=np.linalg.norm(co)+1e-9; Vl=np.where(c,(X-Q[i])@co,Vl)
        from scipy.ndimage import map_coordinates; r=np.random.default_rng(graine); g=r.normal(0,1,(160,60)).astype(np.float32); n1,n2=(s.bruit(q,graine+j)[I] for j,q in enumerate((.011,.0045))); Vt=Vl+.0022*n1
        fi=map_coordinates(g,[(Vt/.0021+80).ravel(),(U/.026+4).ravel()],order=1,mode='wrap').reshape(D.shape); f2=map_coordinates(g,[(Vt/.0044+31).ravel(),(U/.034+20).ravel()],order=1,mode='wrap').reshape(D.shape)      # les fibres, dans la longueur
        bout=np.clip(1-np.minimum(U,lu[-1]-U)/.022,0,1); bord=D+l_max(L_)*(.36*n1+.20*n2+bout*.55*f2); ep=e*(1+.16*n2+fibres*(.62*fi+.40*f2))
        base=s.f[I] if plan is None else np.abs((X-Q[len(Q)//2])@np.array(plan,float)-.0030*n1)      # plan : une feuille tendue dans le vide, de cette normale
        s._mets(I,np.maximum(base-ep,bord*.6).astype(np.float32),k,1,'peau')
    def use(s,a=.0010,b=.0005,graine=3): s.f+=a*s.bruit(.013,graine)+b*s.bruit(.0050,graine+1)
    def pique(s,n,r0,r1,graine=7,ou=None):
        """n petits trous d'usure, semés au hasard sur la surface"""
        r=np.random.default_rng(graine); lo=s.lo; hi=np.array([a[-1] for a in s.a]); P=r.uniform(lo,hi,(n*40,3)); d=np.abs(s.lit(P)); P=P[d<.012]; P=P if ou is None else P[ou(P)]; P,_=s.pose(P[:n])
        for p in P: q=r.uniform(r0,r1)*r.uniform(.6,1); v=r.normal(0,1,3); v/=np.linalg.norm(v); s.cone(p,p+v*q*r.uniform(0,2.2),q,q*.7,.0006,-1); s.tache('fente',p,p,q*1.05)
    def maille(s,lissage=.45,rayon=.0042):
        from skimage.measure import marching_cubes; from scipy.ndimage import gaussian_filter,map_coordinates
        f=gaussian_filter(s.f,lissage) if lissage else s.f; P,F,_,_=marching_cubes(f,0.); o=(s.f<0).astype(np.float32); C=(map_coordinates(gaussian_filter(o,rayon/s.pas),P.T,order=1)-.5)*2; C2=(map_coordinates(gaussian_filter(o,3*rayon/s.pas),P.T,order=1)-.5)*2
        M={k:map_coordinates(gaussian_filter(v,.8),P.T,order=1) for k,v in s.m.items()}; return P*s.pas+s.lo,F[:,::-1],dict(creux=C,creux2=C2,**M)
l_max=lambda L:float(np.max(L))
def lisse_courbe(P,n=6):
    """une ligne brisée passée au tour (Catmull-Rom)"""
    P=np.array(P,float); Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); R=[]
    for i in range(1,len(Q)-2):
        for t in np.linspace(0,1,n,endpoint=False): a,b,c,d=Q[i-1:i+3]; R.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return np.array(R+[P[-1]])
# ---- le crâne
H=.232                                   # sa hauteur, en mètres
def X_(x,f,z): return np.array((x*H,-f*H,z*H))
def arcade(t,bas=0.):
    """l'arcade des dents, en longueur d'arc t (0 au milieu, de part et d'autre) : le point, et la direction du dehors"""
    s=np.sign(t) or 1.; q=np.linspace(0,.172,160); f=(.468-bas)-.315*(q/.172)**2.5; l=np.concatenate([[0],np.cumsum(np.hypot(np.diff(q),np.diff(f)))]); x=np.interp(abs(t),l,q); y=np.interp(abs(t),l,f); d=np.array((-(np.interp(abs(t)+.004,l,f)-np.interp(max(abs(t)-.004,0),l,f)),np.interp(abs(t)+.004,l,q)-np.interp(max(abs(t)-.004,0),l,q))); d/=np.linalg.norm(d); return s*x,y,np.array((s*d[0],d[1]))
HAUT=((.050,.074,.026),(.041,.064,.024),(.043,.070,.027),(.041,.056,.030),(.041,.054,.031),(.050,.050,.034),(.046,.044,.032))      # largeur, hauteur, épaisseur : de l'incisive aux molaires
BAS=((.034,.058,.022),(.037,.058,.022),(.040,.064,.026),(.040,.056,.028),(.042,.054,.030),(.052,.050,.034),(.050,.046,.032))
def crane(pas=.0014,machoire=0.,sans=(('h',-1,2),('b',1,3)),peau=1.,use=1.):
    """le crâne et sa mâchoire (ouverte de tant de degrés) ; sans : les dents tombées (arcade, côté, rang) ; peau : les lambeaux de cuir séché"""
    v=Champ((-.105,-.135,-.022),(.105,.130,.248),pas); W=(1,-1); a=machoire*pi/180; ch=np.array((0,.02*H,.345*H))
    def J(x,f,z): p=X_(x,f,z)-ch; return ch+np.array((p[0],p[1]*cos(a)-p[2]*sin(a),p[2]*cos(a)+p[1]*sin(a)))      # la mâchoire tourne autour de sa charnière
    E=lambda c,r,k=.02,**o:v.oeuf(X_(*c),(r[0]*H,r[1]*H,r[2]*H),k*H,**o); K=lambda P,R,k=.02,**o:v.chaine([X_(*p) for p in P],[r*H for r in R] if not np.isscalar(R) else R*H,k*H,**o); KJ=lambda P,R,k=.02,**o:v.chaine([J(*p) for p in P],[r*H for r in R],k*H,**o)
    # la boîte : une coque ronde, les bosses des tempes, l'arrière qui déborde, le front haut
    E((0,-.030,.605),(.312,.452,.398)); [E((s*.155,-.110,.700),(.186,.270,.240),.12) for s in W]; E((0,.130,.690),(.258,.285,.285),.10); E((0,-.200,.500),(.265,.270,.235),.08); E((0,.05,.40),(.200,.260,.130),.08)
    for s in W:
        K([(s*.250,.02,.36),(s*.262,-.075,.335),(s*.252,-.060,.235)],[.050,.054,.022],.035)                                             # la mastoïde
        K([(s*.030,.405,.640),(s*.090,.412,.662),(s*.170,.380,.665),(s*.232,.325,.632),(s*.270,.262,.565)],[.032,.032,.029,.026,.024],.085)      # l'arcade
        K([(s*.270,.268,.565),(s*.276,.250,.500),(s*.256,.285,.440)],[.025,.022,.030],.025); K([(s*.262,.280,.440),(s*.215,.335,.415),(s*.150,.378,.412),(s*.088,.405,.445),(s*.062,.420,.520),(s*.045,.425,.600)],[.044,.040,.030,.024,.021,.026],.025)   # le tour de l'orbite
        E((s*.235,.300,.400),(.064,.072,.058),.05); K([(s*.225,.300,.375),(s*.170,.325,.330),(s*.150,.320,.290)],[.052,.054,.050],.07); E((s*.130,.352,.375),(.078,.056,.085),.06)
        K([(s*.052,.424,.545),(s*.080,.426,.455),(s*.098,.420,.385),(s*.078,.432,.325)],[.020,.026,.030,.036],.035)                      # le bord du nez
    E((0,.440,.620),(.050,.038,.045),.03); K([(0,.425,.610),(0,.452,.560),(0,.474,.520)],[.031,.029,.024],.030); E((0,.270,.520),(.048,.150,.120),.02)                       # le nez, et la cloison entre les yeux
    # la mâchoire du haut : un arc plein, des racines en côtes de colonne
    for i in range(-30,31): x,f,n=arcade(i*.0120); p=np.array((x,f))-n*.038; v.cone(X_(p[0],p[1],.300),X_(p[0]*.92,p[1]-.012,.360),.033*H,.040*H,.012*H)
    E((0,.290,.310),(.125,.120,.050),.03); T=[]
    for nom,L,z0,sens,bas in(('h',HAUT,.268,-1,0.),('b',BAS,.138,1,.014)):
        for s in W:
            t=0.
            for i,(l,h,e) in enumerate(L): x,f,n=arcade(s*(t+l/2),bas); t+=l; T.append((nom,s,i,x,f,n,l,h,e,z0,sens))
    pose=lambda nom,x,f,z:X_(x,f,z) if nom=='h' else J(x,f,z)
    for nom,s,i,x,f,n,l,h,e,z0,sens in T:      # les racines
        q=np.array((x,f))-n*.019; lo=[.060,.060,.095,.055,.050,.045,.04][i]; v.chaine([pose(nom,q[0],q[1],z0+sens*.004),pose(nom,q[0]*.985,q[1]-.010,z0-sens*lo)],[l*.42*H,l*.22*H],.010*H)
    # la mâchoire du bas : le corps haut, l'angle, la branche large et plate
    for i in range(-30,31): x,f,n=arcade(i*.0120,.014); p=np.array((x,f))-n*.036; v.cone(J(p[0],p[1],.060),J(p[0],p[1],.104),.034*H,.029*H,.014*H)
    for s in W:
        KJ([(0,.432,.048),(s*.075,.420,.046),(s*.150,.345,.056),(s*.210,.240,.074),(s*.250,.140,.104),(s*.266,.085,.140)],[.050,.048,.045,.045,.046,.042],.030)
        for f0,f1,g0,g1,z1,r in((.085,.140,.045,.050,.330,.036),(.130,.160,.095,.090,.300,.036),(.180,.200,.140,.120,.270,.032)): KJ([(s*.262,f0,.120),(s*.276,(f0+g0)/2,.215),(s*.288,g0,z1)],[r,r,r*.95],.040,plat=((1,.22*s,0),.50))
        KJ([(s*.280,.135,.270),(s*.278,.160,.330),(s*.274,.165,.385)],[.034,.026,.014],.03,plat=((1,0,0),.55)); KJ([(s*.288,.050,.320),(s*.292,.030,.362)],[.030,.030],.02,plat=((0,1,0),.8))
        v.oeuf(J(s*.052,.452,.030),(.042*H,.030*H,.030*H),.03*H)
    # ce qui se creuse : les orbites, le nez, les tempes, les joues
    for s in W:
        ax=np.array(((cos(.30),-sin(.30)*s,0),(sin(.30)*s,cos(.30),0),(0,0,1))); R=lambda t:np.array(((cos(t),0,sin(t)),(0,1,0),(-sin(t),0,cos(t))))
        E((s*.385,.170,.545),(.078,.120,.110),.07,signe=-1); E((s*.305,.205,.270),(.080,.090,.080),.05,signe=-1)
        for c,r in(((s*.160,.400,.530),(.090,.100,.075)),((s*.146,.300,.530),(.074,.110,.062)),((s*.118,.200,.522),(.045,.100,.042))): v.oeuf(X_(*c),np.array(r)*H,.012*H,-1,axes=R(-.16*s)@ax,p=2.6)
        v.cone(X_(s*.150,.450,.392),X_(s*.152,.340,.398),.010*H,.007*H,.008*H,-1); v.cone(J(s*.105,.480,.075),J(s*.105,.38,.075),.008*H,.007*H,.006*H,-1)
        v.chaine([X_(s*.036,.540,.374),X_(s*.036,.300,.374)],[.038*H,.034*H],.010*H,-1)
        K([(s*.256,.260,.405),(s*.318,.175,.398),(s*.340,.070,.400),(s*.322,-.035,.402),(s*.296,-.070,.400)],[.036,.026,.021,.026,.024],.018,plat=((1,0,0),.62))      # l'arc de la pommette
        v.cone(X_(s*.38,-.060,.352),X_(s*.24,-.050,.352),.017*H,.014*H,.010*H,-1)
    v.chaine([X_(0,.540,.405),X_(0,.300,.405)],[.052*H,.042*H],.012*H,-1); v.chaine([X_(0,.540,.460),X_(0,.320,.450)],[.034*H,.028*H],.010*H,-1); v.chaine([X_(0,.380,.480),X_(0,.400,.400),X_(0,.410,.345)],[.0065*H]*3,.006*H)      # la cloison
    K([(0,.482,.338),(0,.440,.330)],[.012,.018],.014)
    if use: v.use(.00045*use,.00030*use); v.pique(int(150*use),.0006,.0017)
    if peau:
        g=lambda P:[X_(*p) for p in P]
        v.lambeau(g([(-.200,.180,.900),(-.290,.130,.800),(-.325,.080,.680),(-.325,.050,.540),(-.335,.000,.420),(-.300,-.040,.300)]),[.012,.017,.016,.015,.013,.006],graine=11); v.lambeau(g([(-.325,.080,.660),(-.330,-.040,.560),(-.325,-.130,.440),(-.290,-.180,.330)]),[.013,.012,.009,.003],graine=17)
        v.lambeau(g([(.250,.120,.790),(.305,.125,.700),(.325,.080,.600),(.332,.040,.500),(.338,.000,.410),(.300,-.030,.290)]),[.006,.013,.017,.014,.012,.005],graine=23); v.lambeau(g([(.315,.100,.660),(.330,-.040,.610),(.325,-.160,.530),(.290,-.270,.430)]),[.013,.011,.008,.002],graine=29); v.lambeau(g([(.330,.040,.520),(.330,-.080,.430),(.300,-.150,.330)]),[.010,.008,.002],graine=31)
        for s in W: v.lambeau([X_(s*x,f,z) for x,f,z in((.282,.170,.400),(.262,.170,.300),(.236,.175,.190),(.215,.180,.100))],[.016,.017,.016,.010],.0030,graine=41+s,k=.002,plan=(.96,.0,-.28*s) if s>0 else (.96,0,.28))      # le masséter, une feuille de cuir entre la pommette et la mâchoire
        for s in W:      # des tendons, de la tempe à la mâchoire
            for x,f0,z0,f1,z1,l in((.330,.060,.440,.110,.150,.0042),(.322,.110,.460,.150,.200,.0030),(.330,.010,.400,.060,.130,.0034)): P=lisse_courbe([X_(s*x,f0,z0),X_(s*.318,(f0+f1)/2,(z0+z1)/2),X_(s*.285,f1,z1)],9); v.chaine(P,[l*(1.25-.7*sin(pi*i/(len(P)-1))) for i in range(len(P))],.002,marque='peau')
    FENTES(v)
    for nom,s,i,x,f,n,l,h,e,z0,sens in T:      # les dents
        if (nom,s,i) in sans: v.cone(pose(nom,x-n[0]*.016,f-n[1]*.016,z0+sens*.030),pose(nom,x-n[0]*.018,f-n[1]*.018,z0-sens*.026),l*.38*H,l*.26*H,.004*H,-1); v.tache('fente',pose(nom,x-n[0]*.018,f-n[1]*.018,z0+sens*.01),pose(nom,x-n[0]*.018,f-n[1]*.018,z0-sens*.020),l*.40*H); continue
        g=sin(i*7.3+s*2+(nom=='b')*3); nn=np.array((n[0],-n[1],0.)); tt=np.array((-nn[1],nn[0],0.))
        if nom=='b': nn=np.array((nn[0],nn[1]*cos(a),nn[1]*sin(a)))
        zz=np.cross(nn,tt); zz=zz+tt*.07*g; zz/=np.linalg.norm(zz); tt=np.cross(zz,nn); c=pose(nom,x-n[0]*(e*.40+.004*g),f-n[1]*(e*.40+.004*g),z0+sens*h*(.46+.03*g))
        v.oeuf(c,(l*.472*H,e*.70*H,h*.60*H),.0008*H,axes=np.array((tt,nn,zz)),marque='dent',p=3.2 if i!=2 else 2.4)
    return v
def FENTES(v):
    g=lambda P,l,n:v.fente([X_(*p) for p in P],l*H,n)
    g([(0,.450,.665),(.006,.440,.740),(-.012,.395,.820),(.010,.300,.905),(-.004,.150,.985),(.010,0.,1.0)],.0062,1)                                    # la suture du front
    g([(-.004,.405,.800),(.050,.392,.795),(.095,.368,.815),(.150,.330,.850),(.190,.300,.845),(.225,.235,.880),(.235,.130,.905),(.262,.02,.870),(.285,-.12,.830)],.0058,2); g([(-.02,.40,.80),(-.075,.385,.792),(-.120,.360,.775)],.0036,3)
    g([(-.262,.215,.770),(-.300,.060,.820),(-.312,-.090,.800),(-.300,-.250,.740),(-.262,-.360,.660)],.0050,4); g([(.290,.0,.830),(.312,-.140,.740),(.290,-.290,.640),(.235,-.390,.560)],.0050,5); g([(.302,-.140,.780),(.300,-.180,.870),(.232,-.220,.930)],.0038,6)
    g([(-.215,.325,.430),(-.255,.290,.385),(-.290,.215,.392)],.0044,7); g([(.205,.335,.430),(.235,.310,.370),(.200,.325,.330)],.0040,8); g([(-.09,.440,.100),(-.105,.425,.060),(-.085,.440,.020)],.0036,9); g([(-.150,.392,.690),(-.165,.375,.745),(-.150,.360,.800)],.0034,10); g([(.120,.400,.700),(.150,.385,.735),(.190,.345,.770)],.0030,12)
def ecrit(nom,v):
    P,F,A=v.maille(); os.makedirs(SORTIE,exist_ok=True); np.savez_compressed(f'{SORTIE}/os-{nom}.npz',P=P.astype('f4'),F=F.astype('i4'),**{k:q.astype('f4') for k,q in A.items()}); print(nom,len(P),'sommets',len(F),'facettes',P.min(0).round(3),P.max(0).round(3),flush=True)
if __name__=='__main__':
    import time; t=time.time(); q=sys.argv[1] if len(sys.argv)>1 else 'tout'; pas=float(sys.argv[2]) if len(sys.argv)>2 else None
    if q in('crane','tout'): ecrit('crane',crane(pas or .0014)); print(round(time.time()-t,1),'s')
