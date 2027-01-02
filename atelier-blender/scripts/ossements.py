# ossements.py : le squelette des Morts-vivants, sculpté os par os dans un champ de distances (comme les bêtes de cheval_corps.py), d'après les
# images de référence de l'auteur. Le crâne est décrit en fractions de sa hauteur : x de côté, f vers l'avant, z du menton (0) au sommet (1).
#   ossements.py crane|tout [pas]      refait les os (perso/os-<nom>.npz) : sommets, facettes, et par sommet le creux (la crasse), la peau séchée, la dent
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from math import pi,cos,sin
FIN=1.                                   # la finesse : 1 pour un portrait, plus gros pour le jeu
SORTIE=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'perso')
st=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def lisse_min(a,b,k): h=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-h*h*k*.25
class Champ:
    """une grille de distances ; chaque forme ne touche que son voisinage"""
    def __init__(s,lo,hi,pas):
        pas=pas*FIN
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
def crane(pas=.0014,machoire=0.,sans=(('h',-1,1),('b',1,2)),peau=1.,use=1.):
    """le crâne et sa mâchoire (ouverte de tant de degrés) ; sans : les dents tombées (arcade, côté, rang) ; peau : les lambeaux de cuir séché"""
    v=Champ((-.105,-.135,-.022),(.105,.130,.248),pas); W=(1,-1); a=machoire*pi/180; ch=np.array((0,.02*H,.345*H))
    def J(x,f,z): p=X_(x,f,z)-ch; return ch+np.array((p[0],p[1]*cos(a)-p[2]*sin(a),p[2]*cos(a)+p[1]*sin(a)))      # la mâchoire tourne autour de sa charnière
    E=lambda c,r,k=.02,**o:v.oeuf(X_(*c),(r[0]*H,r[1]*H,r[2]*H),k*H,**o); K=lambda P,R,k=.02,**o:v.chaine([X_(*p) for p in P],[r*H for r in R] if not np.isscalar(R) else R*H,k*H,**o); KJ=lambda P,R,k=.02,**o:v.chaine([J(*p) for p in P],[r*H for r in R],k*H,**o)
    # la boîte : une coque ronde, les bosses des tempes, l'arrière qui déborde, le front haut
    E((0,-.030,.605),(.312,.452,.398)); [E((s*.155,-.110,.700),(.186,.270,.240),.12) for s in W]; E((0,.130,.690),(.258,.285,.285),.10); E((0,-.200,.500),(.265,.270,.235),.08); E((0,.05,.40),(.200,.260,.130),.08)
    for s in W:
        K([(s*.250,.02,.36),(s*.262,-.075,.335),(s*.252,-.060,.235)],[.050,.054,.022],.035)                                             # la mastoïde
        K([(s*.030,.405,.640),(s*.090,.412,.662),(s*.170,.380,.668),(s*.236,.325,.640),(s*.276,.262,.570)],[.028,.027,.024,.022,.022],.070)      # l'arcade
        K([(s*.270,.268,.565),(s*.276,.250,.500),(s*.256,.285,.440)],[.025,.022,.030],.025); K([(s*.262,.280,.440),(s*.215,.335,.415),(s*.150,.378,.412),(s*.088,.405,.445),(s*.062,.420,.520),(s*.045,.425,.600)],[.044,.040,.030,.024,.021,.026],.025)   # le tour de l'orbite
        E((s*.235,.300,.400),(.064,.072,.058),.05); K([(s*.225,.300,.375),(s*.175,.322,.330),(s*.150,.315,.290)],[.040,.042,.042],.05); E((s*.125,.348,.375),(.066,.050,.085),.05)
        K([(s*.052,.424,.545),(s*.080,.426,.455),(s*.098,.420,.385),(s*.078,.432,.325)],[.020,.026,.030,.036],.035)                      # le bord du nez
    E((0,.440,.620),(.050,.038,.045),.03); K([(0,.425,.610),(0,.452,.560),(0,.474,.520)],[.031,.029,.024],.030); E((0,.270,.520),(.048,.150,.120),.02)                       # le nez, et la cloison entre les yeux
    # la mâchoire du haut : un arc plein, des racines en côtes de colonne
    for i in range(-30,31): x,f,n=arcade(i*.0120); p=np.array((x,f))-n*.038; v.cone(X_(p[0],p[1],.300),X_(p[0]*.92,p[1]-.012,.360),.033*H,.040*H,.012*H)
    E((0,.290,.310),(.125,.120,.050),.03); T=[]
    for nom,L,z0,sens,bas in(('h',HAUT,.268,-1,0.),('b',BAS,.138,1,.014)):
        for s in W:
            t=0.
            for i,(l,h,e) in enumerate(L): x,f,n=arcade(s*(t+l/2),bas); t+=l; T.append((nom,s,i,x,f,n,l,h,e,z0-sens*0+(.0,.0,.002,.006,.010,.013,.014)[i]*sens,sens))
    pose=lambda nom,x,f,z:X_(x,f,z) if nom=='h' else J(x,f,z)
    for nom,s,i,x,f,n,l,h,e,z0,sens in T:      # les racines
        q=np.array((x,f))-n*.019; lo=[.060,.060,.095,.055,.050,.045,.04][i]; v.chaine([pose(nom,q[0],q[1],z0+sens*.004),pose(nom,q[0]*.985,q[1]-.010,z0-sens*lo)],[l*.42*H,l*.22*H],.010*H)
    # la mâchoire du bas : le corps haut, l'angle, la branche large et plate
    for i in range(-30,31): x,f,n=arcade(i*.0120,.014); p=np.array((x,f))-n*.036; v.cone(J(p[0],p[1],.060),J(p[0],p[1],.104),.034*H,.029*H,.014*H)
    for s in W:
        KJ([(0,.432,.048),(s*.070,.420,.050),(s*.138,.345,.068),(s*.196,.240,.096),(s*.240,.140,.132),(s*.262,.085,.170)],[.050,.048,.045,.046,.046,.040],.030); KJ([(s*.120,.335,.105),(s*.165,.245,.120),(s*.205,.160,.150)],[.036,.034,.030],.02)
        for f0,f1,g0,g1,z1,r in((.085,.140,.045,.050,.330,.036),(.130,.160,.095,.090,.300,.036),(.180,.200,.140,.120,.270,.032)): KJ([(s*.262,f0,.120),(s*.276,(f0+g0)/2,.215),(s*.288,g0,z1)],[r,r,r*.95],.040,plat=((1,.22*s,0),.50))
        KJ([(s*.280,.135,.270),(s*.278,.160,.330),(s*.274,.165,.385)],[.034,.026,.014],.03,plat=((1,0,0),.55)); KJ([(s*.288,.050,.320),(s*.292,.030,.362)],[.030,.030],.02,plat=((0,1,0),.8))
        v.oeuf(J(s*.052,.452,.030),(.042*H,.030*H,.030*H),.03*H)
    # ce qui se creuse : les orbites, le nez, les tempes, les joues
    for s in W:
        ax=np.array(((cos(.30),-sin(.30)*s,0),(sin(.30)*s,cos(.30),0),(0,0,1))); R=lambda t:np.array(((cos(t),0,sin(t)),(0,1,0),(-sin(t),0,cos(t))))
        E((s*.385,.170,.545),(.078,.120,.110),.07,signe=-1); E((s*.305,.225,.265),(.080,.095,.085),.05,signe=-1)
        for c,r in(((s*.162,.410,.532),(.102,.105,.088)),((s*.148,.300,.530),(.080,.120,.070)),((s*.118,.200,.522),(.045,.100,.042))): v.oeuf(X_(*c),np.array(r)*H,.012*H,-1,axes=R(-.16*s)@ax,p=2.6)
        v.cone(X_(s*.150,.450,.392),X_(s*.152,.340,.398),.010*H,.007*H,.008*H,-1); v.cone(J(s*.105,.480,.075),J(s*.105,.38,.075),.008*H,.007*H,.006*H,-1)
        v.chaine([X_(s*.036,.540,.374),X_(s*.036,.300,.374)],[.038*H,.034*H],.010*H,-1)
        K([(s*.256,.260,.405),(s*.318,.175,.398),(s*.340,.070,.400),(s*.322,-.035,.402),(s*.296,-.070,.400)],[.036,.026,.021,.026,.024],.018,plat=((1,0,0),.62))      # l'arc de la pommette
        v.cone(X_(s*.38,-.060,.352),X_(s*.24,-.050,.352),.017*H,.014*H,.010*H,-1)
    v.chaine([X_(0,.540,.405),X_(0,.300,.405)],[.052*H,.042*H],.012*H,-1); v.chaine([X_(0,.540,.460),X_(0,.320,.450)],[.034*H,.028*H],.010*H,-1); v.chaine([X_(0,.380,.480),X_(0,.400,.400),X_(0,.410,.345)],[.0065*H]*3,.006*H)      # la cloison
    K([(0,.482,.338),(0,.440,.330)],[.012,.018],.014); K([(0,.432,.600),(0,.460,.555),(0,.486,.512)],[.024,.021,.013],.014)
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
        v.oeuf(c,(l*.468*H,e*.66*H,h*.60*H),.0008*H,axes=np.array((tt,nn,zz)),marque='dent',p=3.2 if i!=2 else 2.4)
    return v
def FENTES(v):
    g=lambda P,l,n:v.fente([X_(*p) for p in P],l*H,n)
    g([(0,.450,.665),(.006,.440,.740),(-.012,.395,.820),(.010,.300,.905),(-.004,.150,.985),(.010,0.,1.0)],.0062,1)                                    # la suture du front
    g([(-.004,.405,.800),(.050,.392,.795),(.095,.368,.815),(.150,.330,.850),(.190,.300,.845),(.225,.235,.880),(.235,.130,.905),(.262,.02,.870),(.285,-.12,.830)],.0058,2); g([(-.02,.40,.80),(-.075,.385,.792),(-.120,.360,.775)],.0036,3)
    g([(-.262,.215,.770),(-.300,.060,.820),(-.312,-.090,.800),(-.300,-.250,.740),(-.262,-.360,.660)],.0050,4); g([(.290,.0,.830),(.312,-.140,.740),(.290,-.290,.640),(.235,-.390,.560)],.0050,5); g([(.302,-.140,.780),(.300,-.180,.870),(.232,-.220,.930)],.0038,6)
    g([(-.215,.325,.430),(-.255,.290,.385),(-.290,.215,.392)],.0044,7); g([(.205,.335,.430),(.235,.310,.370),(.200,.325,.330)],.0040,8); g([(-.09,.440,.100),(-.105,.425,.060),(-.085,.440,.020)],.0036,9); g([(-.150,.392,.690),(-.165,.375,.745),(-.150,.360,.800)],.0034,10); g([(.120,.400,.700),(.150,.385,.735),(.190,.345,.770)],.0030,12)
# ---- le corps : les os d'un homme, un peu forcis (à la taille du jeu, un os vrai disparaît), posés sur les articulations B du squelette d'animation
nz=lambda v:np.array(v,float)/max(np.linalg.norm(v),1e-9)
def _use(v,n=30,a=.0006): v.use(a,a*.6,graine=5); v.pique(n,.0006,.0016,graine=9)
def humerus(B,e=1.25,pas=.0022):
    a,b,c=(np.array(B[k][0]) for k in('upperarm_l','lowerarm_l','hand_l')); u=nz(b-a); h=nz(np.cross(u,nz(c-b))); h=h if h[0]>0 else -h; dv=nz(np.cross(h,u)); v=Champ(np.minimum(a,b)-.065,np.maximum(a,b)+.065,pas); l=np.linalg.norm(b-a); lat=nz(np.array((1.,0,.25))-u*(np.array((1.,0,.25))@u))
    v.oeuf(a-lat*.010,(.0215*e,)*3,.006); v.oeuf(a+lat*.013+u*.010,(.0165*e,.0175*e,.021*e),.012); v.chaine([a+u*.010,a+u*.050,a+u*l*.45+lat*.004,b-u*.055],[.0185*e,.0125*e,.0108*e,.0105*e],.012)
    v.chaine([b-u*.060,b-u*.026-h*.012,b-u*.006-h*.022],[.0095*e,.0090*e,.0115*e],.012); v.chaine([b-u*.060,b-u*.026+h*.012,b-u*.006+h*.022],[.0095*e,.0090*e,.0125*e],.012); v.cone(b-h*.018,b+h*.018,.0120*e,.0135*e,.006); v.cone(b-u*.020+dv*.020,b-u*.020+dv*.008,.010,.009,.006,-1); v.cone(b-u*.020-dv*.020,b-u*.020-dv*.008,.010,.009,.006,-1); _use(v); return v,'upperarm_l'
def avant_bras(B,e=1.25,pas=.0020):
    a,b,c=(np.array(B[k][0]) for k in('upperarm_l','lowerarm_l','hand_l')); u=nz(c-b); l=np.linalg.norm(c-b); h=nz(np.cross(nz(b-a),u)); t=np.array(B['thumb_01_l'][0])-c; t=nz(t-u*(t@u)); h=h if h@t>0 else -h; ar=nz(np.cross(h,u)); ar=ar if ar@nz(b-a)>0 else -ar; v=Champ(np.minimum(b,c)-.06,np.maximum(b,c)+.06,pas)
    v.chaine([b+ar*.020-u*.006,b+ar*.012+u*.022,b+ar*.008+u*l*.35-h*.010,b+u*l*.7-t*.011,c-t*.016-u*.006],[.0125*e,.0118*e,.0082*e,.0070*e,.0078*e],.008); v.oeuf(b+u*.018-h*.004,(.012*e,.013*e,.012*e),.010)      # le cubitus et son coude
    v.cone(b+h*.016+u*.010,b+h*.016+u*.018,.0125*e,.0120*e,.004); v.chaine([b+h*.016+u*.018,b+h*.014+u*.045,b+h*.012+u*l*.42+t*.006,c+t*.010-u*.040,c+t*.007-u*.008],[.0095*e,.0085*e,.0085*e,.0098*e,.0140*e],.008); v.oeuf(c+t*.020-u*.004,(.007*e,)*3,.006); _use(v); return v,'lowerarm_l'
DOIGTS_=('index','middle','ring','pinky'); EPD=dict(index=1.,middle=1.05,ring=.98,pinky=.86,thumb=1.14)
def main_(B,e=1.30,pas=.0014):
    """le poignet et les cinq os de la paume (suivent la main)"""
    c=np.array(B['hand_l'][0]); K={d:np.array(B[d+'_01_l'][0]) for d in DOIGTS_+('thumb',)}; m=(K['middle']+K['ring'])/2; u=nz(m-c); t=nz((K['index']-K['pinky'])-u*((K['index']-K['pinky'])@u)); n=np.cross(u,t); P=np.stack([c,*K.values()]); v=Champ(P.min(0)-.022,P.max(0)+.022,pas)
    for i,(a,b,r) in enumerate(((.000,.013,.0085),(.001,-.001,.0090),(.002,-.014,.0080),(.016,.017,.0078),(.017,.006,.0078),(.017,-.005,.0085),(.016,-.016,.0075))): v.oeuf(c+u*a*1.15+t*b*1.1+n*.0012*sin(i*2.1),(r*e*.80,r*e*.74,r*e*.80),.0014)
    for i,d in enumerate(DOIGTS_): q=c+u*.029+t*(.015-.0105*i); k=K[d]; w=EPD[d]*e; v.chaine([q,q+(k-q)*.18,q+(k-q)*.50-n*.0012,q+(k-q)*.86,k],[.0066*w,.0054*w,.0040*w,.0054*w,.0072*w],.003)
    k=K['thumb']; q=c+u*.012+t*.020; v.chaine([q,q+(k-q)*.5,k],[.0082*e,.0070*e,.0078*e],.004); _use(v,14,.0003); return v,'hand_l'
def phalange(B,d,i,e=1.30,pas=.0012):
    a,b=np.array(B[f'{d}_0{i}_l'][0]),np.array(B[f'{d}_0{i}_l'][1]); w=EPD[d]*e*(1.05,.96,.86)[i-1]; v=Champ(np.minimum(a,b)-.014,np.maximum(a,b)+.014,pas); u=nz(b-a)
    if i<3: v.chaine([a,a+(b-a)*.24,a+(b-a)*.55,a+(b-a)*.84,b-u*.001],[.0070*w,.0056*w,.0044*w,.0050*w,.0064*w],.003)
    else: v.chaine([a,a+(b-a)*.30,a+(b-a)*.70,b],[.0066*w,.0050*w,.0036*w,.0030*w],.003)
    return v,f'{d}_0{i}_l'
def femur(B,e=1.25,pas=.0026):
    h,k,a=(np.array(B[n][0]) for n in('thigh_l','calf_l','foot_l')); h=h+(-.010,0,.004); u=nz(k-h); x=nz(np.array((1.,0,0))-u*u[0]); f=nz(np.cross(u,x)); f=f if f[1]<0 else -f; l=np.linalg.norm(k-h); v=Champ(np.minimum(h,k)-.075,np.maximum(h,k)+.075,pas); o=h+x*.034
    v.oeuf(h-x*.016,(.0225*e,)*3,.004); v.cone(h-x*.012,o+u*.022,.0135*e,.0155*e,.010); v.chaine([o-u*.002+x*.006,o+u*.030+x*.004],[.0165*e,.0180*e],.012,plat=(f,1.1)); v.oeuf(o+u*.058-x*.020-f*.008,(.011*e,)*3,.014)
    v.chaine([o+u*.030,h+u*l*.35+x*.026+f*.010,h+u*l*.65+x*.012+f*.010,k-u*.070],[.0165*e,.0132*e,.0130*e,.0145*e],.014)
    for s in(1,-1): v.chaine([k-u*.070,k-u*.030+x*s*.015,k-u*.012+x*s*.021-f*.004],[.0135*e,.0155*e,.0185*e],.014); v.oeuf(k-u*.008+x*s*.021-f*.012,(.0150*e,.0200*e,.0180*e),.008)
    v.cone(k-f*.040-u*.004,k-f*.004-u*.002,.0085,.0080,.008,-1); v.oeuf(k+f*.034-u*.010,(.0180*e,.0105*e,.0200*e),.002); _use(v); return v,'thigh_l'
def jambe(B,e=1.25,pas=.0024):
    k,a,b=(np.array(B[n][0]) for n in('calf_l','foot_l','ball_l')); u=nz(a-k); x=nz(np.array((1.,0,0))-u*u[0]); f=nz(np.cross(u,x)); f=f if f[1]<0 else -f; l=np.linalg.norm(a-k); v=Champ(np.minimum(k,a)-.065,np.maximum(k,a)+.065,pas)
    for s in(1,-1): v.oeuf(k+u*.021+x*s*.017,(.0190*e,.0200*e,.0115*e),.010)
    v.chaine([k+u*.030,k+u*.065+f*.004,k+u*l*.40+f*.006,k+u*l*.75,a-u*.030-x*.004,a-u*.006-x*.004],[.0215*e,.0160*e,.0118*e,.0098*e,.0125*e,.0165*e],.012); v.cone(k+u*.050+f*.018,k+u*.075+f*.013,.0070*e,.0060*e,.012); v.chaine([k+u*.09+f*.013,k+u*l*.55+f*.012],[.0055*e,.0045*e],.012)
    v.chaine([a-u*.012-x*.016,a+u*.012-x*.020],[.0100*e,.0085*e],.008); v.chaine([k+u*.042+x*.034-f*.012,k+u*.070+x*.031-f*.012,k+u*l*.5+x*.026-f*.010,a-u*.040+x*.023-f*.002,a+u*.016+x*.024],[.0100*e,.0070*e,.0062*e,.0070*e,.0098*e],.004); _use(v); return v,'calf_l'
def pied(B,e=1.25,pas=.0020):
    a,b,t=np.array(B['foot_l'][0]),np.array(B['ball_l'][0]),np.array(B['ball_l'][1]); u=b-a; u[2]=0; u=nz(u); x=nz(np.array((1.,0,0))-u*u[0]); g=np.array((a[0],a[1],0.)); L=np.linalg.norm((b-a)[:2]); p=lambda f,s,z:g+u*f+x*s+np.array((0,0,z)); v=Champ((g-.095)*(1,1,0)-(0,0,.004),np.maximum(p(L,.075,.0),p(-.07,.05,0))+(.03,.03,.105),pas)
    v.oeuf(p(.004,0,.060),(.0200*e,.0270*e,.0160*e),.006); v.chaine([p(-.052,.004,.030),p(-.030,.004,.034),p(.012,.010,.036)],[.0225*e,.0185*e,.0150*e],.010); v.oeuf(p(-.058,.003,.022),(.0170*e,.0160*e,.0170*e),.010)
    for f,s,z,r in((.036,-.014,.047,.0135),(.034,.012,.036,.0135),(.056,-.018,.040,.0115),(.058,-.002,.041,.0105),(.057,.013,.035,.0110),(.052,.027,.026,.0110)): v.oeuf(p(f,s,z),(r*e*.86,r*e*.90,r*e*.80),.0022)
    for i,(s,w) in enumerate(ORTEILS): q0=p(.068-.004*i,-.018+.0125*i,.036-.0045*i); q1=p(L-(0,-.003,.002,.010,.020)[i],s,.0125 if i else .0145); v.chaine([q0,q0+(q1-q0)*.2,q0+(q1-q0)*.55+(0,0,.003),q0+(q1-q0)*.88,q1],[.0080*w*e,.0064*w*e,.0050*w*e,.0062*w*e,.0082*w*e],.004)
    _use(v,24,.0004); return v,'foot_l'
ORTEILS=((-.026,1.30),(-.006,1.),(.012,.98),(.030,.95),(.047,.92))
def orteils(B,e=1.25,pas=.0016):
    a,b,t=np.array(B['foot_l'][0]),np.array(B['ball_l'][0]),np.array(B['ball_l'][1]); u=b-a; u[2]=0; u=nz(u); x=nz(np.array((1.,0,0))-u*u[0]); g=np.array((a[0],a[1],0.)); L=np.linalg.norm((b-a)[:2]); p=lambda f,s,z:g+u*f+x*s+np.array((0,0,z)); v=Champ(np.minimum(p(L-.05,-.06,0),p(L+.10,.09,0))-(.02,.02,.004),np.maximum(p(L-.05,-.06,0),p(L+.10,.09,0))+(.02,.02,.045),pas)
    for i,(s,w) in enumerate(ORTEILS):
        f0=L-(0,-.003,.002,.010,.020)[i]; l=(.068,.068,.062,.055,.046)[i]; n=2 if i==0 else 3; q=[p(f0+l*k/n,s+(s-.008)*.18*k/n,(.0125 if i else .0145)+(.0065 if 0<k<n else 0)-(.003 if k==n else 0)) for k in range(n+1)]
        for k in range(n): A,C=q[k],q[k+1]; d=nz(C-A); r=w*e*(.0074-.0009*k); v.chaine([A+d*.0062,A+(C-A)*.5,C-d*.0050],[r,r*.68,r*(.88 if k<n-1 else .55)],.0025)
    return v,'ball_l'
def bassin(B,e=1.2,pas=.0026):
    h=np.array(B['thigh_l'][0]); zh=h[2]; v=Champ((-.170,-.115,zh-.110),(.170,.110,zh+.170),pas); W=(1,-1)
    for s in W:
        C=[(s*.112,-.074,zh+.066),(s*.134,-.050,zh+.096),(s*.143,-.012,zh+.118),(s*.126,.028,zh+.122),(s*.088,.056,zh+.106),(s*.052,.068,zh+.078)]; o=np.array((s*.090,-.010,zh+.018)); v.chaine(C,.0092*e,.008)
        for c in lisse_courbe(C,4): v.cone(o,np.array(c),.0135*e,.0058*e,.006)
        v.oeuf((s*.098,-.008,zh+.002),(.026*e,.027*e,.027*e),.012); v.chaine([(s*.090,-.030,zh+.006),(s*.050,-.068,zh+.000),(s*.012,-.078,zh-.018)],[.0125*e,.0090*e,.0115*e],.010); v.chaine([(s*.092,.014,zh-.012),(s*.074,.030,zh-.060)],[.0150*e,.0140*e],.012); v.chaine([(s*.074,.024,zh-.064),(s*.044,-.030,zh-.058),(s*.012,-.074,zh-.030)],[.0110*e,.0075*e,.0090*e],.010); v.oeuf((s*.126,-.010,zh+.002),(.018,.021,.021),.006,-1)
    v.chaine([(0,.060,zh+.098),(0,.074,zh+.050),(0,.082,zh+.010),(0,.070,zh-.030)],[.034*e,.028*e,.016*e,.007*e],.010,plat=((0,1,.2),.50)); [v.cone((0,.062,zh+.088),(s*.056,.062,zh+.080),.020*e,.017*e,.012,plat=((0,1,0),.6)) for s in W]
    for k in range(4): v.oeuf((0,.090+.004*k-.0035*k*k,zh+.082-.025*k),(.0065,.0085,.0080),.006); [v.cone((s*(.017-.003*k),.110,zh+.076-.025*k),(s*(.017-.003*k),.060,zh+.076-.025*k),.0042,.0036,.004,-1) for s in W]
    _use(v,50); return v,'pelvis'
DOS=((0,.052,1.045),(0,.036,1.090),(0,.036,1.140),(0,.052,1.200),(0,.066,1.280),(0,.067,1.360),(0,.048,1.440),(0,.014,1.510),(0,-.016,1.562),(0,-.030,1.606))      # le chemin de la colonne, du bassin au crâne
def vertebres():
    """le centre, la direction, la taille et le rang (0 lombaire, 1 dorsale, 2 cervicale) de chacune"""
    Q=lisse_courbe(DOS,20); l=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]); h=[.0325]*5+[.0232]*12+[.0168]*7; h=np.array(h)*l[-1]/sum(h); c=np.cumsum(h)-h/2; R=[]
    for i,(s,k) in enumerate(zip(c,h)): p=np.array([np.interp(s,l,Q[:,j]) for j in range(3)]); d=nz(np.array([np.interp(s+.01,l,Q[:,j])-np.interp(s-.01,l,Q[:,j]) for j in range(3)])); R.append((p,d,k,0 if i<5 else 1 if i<17 else 2,i))
    return R
def colonne(e=1.22,pas=.0022,de=0,a=24):
    R=vertebres()[de:a]; P=np.array([r[0] for r in R]); v=Champ(P.min(0)-(.062,.050,.030),P.max(0)+(.062,.085,.030),pas)
    for p,d,h,g,i in R:
        r=((.0215,.0170,.0135)[g]+(.0015*(4-i)/4 if g==0 else 0))*e; ar=nz(np.array((0,1.,0))-d*d[1]); x=np.array((1.,0,0)); pl=(ar,.80)
        for s in(-1,1): v.cone(p+d*s*h*.36,p+d*s*h*.30,r,r*.97,.0015,plat=pl)
        v.cone(p-d*h*.3,p+d*h*.3,r*.76,r*.76,.004,plat=pl); b=p+ar*(r*.95+.004); lp=(.030,.034,.026)[g]; ch=(.35,1.15,.62)[g]
        v.chaine([p+ar*r*.4,b+ar*.006,b+ar*lp*.75-d*lp*ch*.6,b+ar*lp-d*lp*ch],[.0080*e,.0062*e,.0052*e,.0058*e],.005,plat=(x,.75))      # l'épine
        for s in(-1,1): v.chaine([b+x*s*.004,b+x*s*(.030,.028,.021)[g]+ar*(.004,.012,.0)[g]-d*(.0,.002,.004)[g]],[.0058*e,.0062*e],.005); v.cone(b+x*s*.010+d*h*.42,b+x*s*.011-d*h*.42,.0048*e,.0048*e,.004)
    _use(v,40); return v,None
def tendons_cou(pas=.0014):
    """la peau séchée du cou : des cordes, de la nuque et de la mâchoire aux épaules"""
    v=Champ((-.105,-.135,1.420),(.105,.075,1.660),pas); r=np.random.default_rng(8)
    for s in(1,-1):
        for a,b,l in(((.058,-.028,1.622),(.030,-.066,1.452),.0062),((.062,-.018,1.618),(.062,-.040,1.462),.0050),((.050,-.004,1.612),(.080,.010,1.470),.0056),((.046,-.052,1.560),(.020,-.056,1.470),.0040),((.052,.012,1.600),(.060,.040,1.470),.0048)):
            a,b=np.array(a)*(s,1,1),np.array(b)*(s,1,1)
            for j in range(3): w=r.normal(0,.0045,(4,3)); P=lisse_courbe([a+w[0]*.6,a*.65+b*.35+(s*-.005,0,0)+w[1],a*.3+b*.7+(s*-.006,0,0)+w[2],b+w[3]*1.6],8); n=len(P); c=1. if r.random()>.25 else .72; v.chaine(P[:int(n*c)],[l*(.46-.20*sin(pi*i/(n-1)))*(1 if c==1 else 1-.8*(i/(n*c))**3) for i in range(int(n*c))],.0022,marque='peau')
    v.use(.0004,.0006,graine=2); return v,None
COTES=((.062,-.040,.004),(.092,-.066,.014),(.112,-.086,.026),(.126,-.101,.038),(.134,-.110,.050),(.138,-.113,.063),(.138,-.108,.078),(.132,-.092,.084),(.118,-.050,.068))      # demi-largeur, avancée, descente : neuf côtes, de haut en bas
def cage(e=1.25,pas=.0023):
    """neuf paires de côtes un peu forcies, leur cartilage, le sternum"""
    R=[r for r in vertebres() if r[3]==1]; v=Champ((-.170,-.150,1.090),(.170,.110,1.495),pas); W=(1,-1); hs=np.linspace(1.452,1.300,7)
    for i,(w,yf,dr) in enumerate(COTES):
        p=np.interp(i*1.20,range(12),[r[0][2] for r in R[::-1]]); yb=np.interp(p,[r[0][2] for r in R],[r[0][1] for r in R]); r_=.0098*e*(1,1,1,1,1,1,.96,.92,.82)[i]
        for s in W:
            fin=(.70,.72,.74,.75,.76,.76,.76,.70,.52)[i]; T=np.linspace(0,fin,15); X=w*np.sin(pi*np.clip(T,0,1))**.78; X[0]=.012; Y=yb+.022*np.sin(pi*np.clip(T/.42,0,1))+(yf-yb)*(1-np.cos(pi*T))/2; Z=p-dr*st(T,.05,.80)-.018*T; Q=np.stack([s*X,Y,Z],1)
            for j in range(len(Q)-1): m=(Q[j]+Q[j+1])/2; n=nz((m[0],m[1]+.02,0)); v.cone(Q[j],Q[j+1],r_*(1.0 if j else 1.15),r_,.004,plat=(n,.60))
            if i<7: a=Q[-1]; b=np.array((s*.017,-.112+.10*max(0,(hs[i]-1.36))*3.0*.45,hs[i])); q=lisse_courbe([a,(a*.55+b*.45)+(0,-.004,-.012 if i>3 else -.003),b],5); v.chaine(q,[r_*(.94-.14*k/(len(q)-1)) for k in range(len(q))],.004,plat=((0,1,0),.66))      # le cartilage
            elif i==7: a=Q[-1]; v.chaine(lisse_courbe([a,a+(-s*.030,-.012,.012),(s*.052,-.108,1.262)],5),r_*.72,.004,plat=((0,1,0),.66))
    z_=lambda z:-.112+.10*max(0,(z-1.36))*3.0*.45
    v.chaine([(0,z_(1.462)+.002,1.462),(0,z_(1.430),1.430),(0,z_(1.405),1.405)],[.0230*e,.0200*e,.0130*e],.006,plat=((0,1,.3),.42)); v.chaine([(0,z_(1.400),1.400),(0,-.114,1.350),(0,-.114,1.305),(0,-.110,1.283)],[.0135*e,.0165*e,.0190*e,.0120*e],.005,plat=((0,1,0),.42)); v.chaine([(0,-.110,1.285),(0,-.104,1.248)],[.0080*e,.0035*e],.006,plat=((0,1,0),.6)); _use(v,60); return v,'spine_03'
def epaule(B,e=1.2,pas=.0022):
    a=np.array(B['upperarm_l'][0]); v=Champ((.0,-.115,1.225),(a[0]+.050,.125,1.500),pas); g=a+(-.030,.006,.0); ac=a+(.004,.002,.036)
    v.chaine([(.022,-.072,1.446),(.062,-.076,1.452),(.112,-.050,1.456),(.158,-.018,1.454),ac+(-.018,.0,.0)],[.0115*e,.0080*e,.0074*e,.0082*e,.0085*e],.005)                           # la clavicule
    bo=[(.070,.094,1.430),(.064,.100,1.370),(.078,.096,1.300),(.092,.088,1.272)]; v.chaine(bo,.0062*e,.006); v.chaine([(.070,.092,1.436),(.110,.070,1.436),g],[.0055*e,.0060*e,.0110*e],.006); v.chaine([(.092,.088,1.272),(.120,.064,1.330),g+(0,.004,-.012)],[.0070*e,.0066*e,.0120*e],.008)      # l'omoplate
    [v.cone(np.array(c),g+(-.012,.010,-.004),.0036*e,.0058*e,.006) for c in lisse_courbe(bo,6)]; v.oeuf(g,(.012*e,.015*e,.019*e),.008); v.chaine([(.068,.104,1.412),(.110,.100,1.424),(.158,.066,1.436),ac+(-.006,.024,-.004),ac+(.006,.0,.0)],[.0055*e,.0066*e,.0080*e,.0105*e,.0105*e],.006,plat=((0,.3,1),.8)); v.chaine([g+(.0,-.010,.014),g+(.004,-.032,.012)],[.0080*e,.0070*e],.006); _use(v,24); return v,'clavicle_l'
def pose_crane(P,y=-.050,z=1.541): return P+np.array((0,y,z))
def tout(B,**k):
    """tous les os du corps, le côté gauche puis son miroir : {nom : (sommets, facettes, attributs, os porteur ou None)}"""
    R={}
    def met(nom,v,os_): P,F,A=v.maille(); R[nom]=(P,F,A,os_)
    for f in(humerus,avant_bras,main_,femur,jambe,pied,orteils,epaule): v,o=f(B); met(f.__name__,v,o)
    for d in DOIGTS_+('thumb',):
        for i in(1,2,3): v,o=phalange(B,d,i); met(f'{d}{i}',v,o)
    for n in list(R): P,F,A,o=R[n]; R[n+'_d']=(P*(-1,1,1),F[:,::-1],A,o[:-1]+'r')
    for f in(bassin,cage): v,o=f(B) if f is bassin else f(); met(f.__name__,v,o)
    v,o=colonne(); met('colonne',v,o); v,o=tendons_cou(); met('tendons',v,o); return R
def ecrit(nom,v):
    P,F,A=v.maille(); os.makedirs(SORTIE,exist_ok=True); np.savez_compressed(f'{SORTIE}/os-{nom}.npz',P=P.astype('f4'),F=F.astype('i4'),**{k:q.astype('f4') for k,q in A.items()}); print(nom,len(P),'sommets',len(F),'facettes',P.min(0).round(3),P.max(0).round(3),flush=True)
if __name__=='__main__':
    import time; t=time.time(); q=sys.argv[1] if len(sys.argv)>1 else 'tout'; pas=float(sys.argv[2]) if len(sys.argv)>2 else None
    if q in('crane','tout'): ecrit('crane',crane(pas or .0014)); print(round(time.time()-t,1),'s')
    if q in('corps','tout'): import morts; morts.sculpte_os()
