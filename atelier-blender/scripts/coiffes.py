# coiffes.py : ce qui se porte sur la tête suit la tête : on mesure le tour du crâne (sans les oreilles) à chaque hauteur, dans un repère penché comme la coiffe
from tenues2 import *
from math import sin,cos,pi
from mathutils import Matrix as M, Vector as V
from mathutils.bvhtree import BVHTree
def points_(o,met=None):
    """les points d'un objet, maillage ou mèches ; met : les nouveaux"""
    a=o.data.attributes['position']; q=np.empty(len(a.data)*3,'f4')
    if met is not None: a.data.foreach_set('vector',np.asarray(met,'f4').ravel()); o.data.update_tag(); return
    a.data.foreach_get('vector',q); return q.reshape(-1,3).astype(float)
def aplatit(A,O):
    """les cheveux pris sous une coiffe se tassent dessous au lieu de la traverser"""
    if 'coiffe' not in A: return
    t,zf=A['coiffe']; R=np.array(t.I.to_3x3()); b=np.array(t.I.translation); an=np.linspace(-pi,pi,49); zs=np.linspace(zf-.02,t.zt,14); G=np.array([[t.peau(a,min(z,t.zt-.003)) for a in an] for z in zs])
    from scipy.interpolate import RegularGridInterpolator as RG; g=RG((zs,an),G,bounds_error=False,fill_value=None)
    for o in O:
        if not o.name.startswith(('cheveux','chute')): continue
        p=points_(o); q=p@R.T+b; k=q[:,2]>zf-.012
        if not k.any(): continue
        u=q[k]; r=np.hypot(u[:,0],u[:,1]); m=g(np.stack([np.clip(u[:,2],zs[0],zs[-1]),np.arctan2(u[:,1],u[:,0])],1))+.0035; f=np.minimum(1,m/np.maximum(r,1e-6)); w=np.clip((u[:,2]-zf+.012)/.012,0,1); f=1-w*(1-f); u[:,0]*=f; u[:,1]*=f; u[:,2]=np.minimum(u[:,2],t.zt+.002); q[k]=u; points_(o,(q-b)@R)
class Tour:
    """le tour de tête ; penche : degrés, négatif = l'arrière plus bas ; hauteurs comptées depuis les yeux, au milieu de la tête"""
    def __init__(s,A,penche=0,cheveux=None):
        P,W=A['P'],A['W']; ih=A['N'].index('head'); q=mesures_tete(A); s.q=q; s.c=V((0,q['cy'],q['yeux'])); s.T=M.Translation(s.c)@M.Rotation(math.radians(penche),4,'X')
        I=s.T.inverted(); F=[f for g,f in A['F'] if g=='body' and W[list(f),ih].mean()>.5]; u=sorted({i for f in F for i in f}); ix={i:j for j,i in enumerate(u)}; s.K=np.array([I@V(P[i]) for i in u]); s.bv=BVHTree.FromPolygons([V(p) for p in s.K],[tuple(ix[i] for i in f) for f in F]); s.zt=float(s.K[:,2].max())
        s.I=I; s.H=np.concatenate([points_(o) for o in cheveux])@np.array(I.to_3x3()).T+np.array(I.translation) if cheveux else None
        t=s.K[(s.K[:,2]>.045)&(s.K[:,2]<.060)]; s.lx=float(np.abs(t[:,0]).max()); s._m={}   # au-dessus des oreilles
    def peau(s,a,z):
        a=a%(2*pi); d=V((cos(a),sin(a),0)); h=s.bv.ray_cast(d*.6+V((0,0,z)),-d)
        if h[0] is None: return .012
        r=h[0].to_2d().length; lim=(s.lx+.004)/max(abs(cos(a)),1e-3); return min(r,lim)   # l'oreille ne compte pas
    def rayon(s,a,z,d=.004,poil=.88):
        """distance à l'axe, au ras de la peau ou des cheveux"""
        r=s.peau(a,z)+d
        if s.H is not None:
            k=round(z,3)
            if k not in s._m:
                Q=s.H[np.abs(s.H[:,2]-z)<.010]; an=np.arctan2(Q[:,1],Q[:,0]); ra=np.hypot(Q[:,0],Q[:,1]); v=[]
                for b in np.linspace(0,2*pi,37)[:-1]: e=np.abs((an-b+pi)%(2*pi)-pi)<.12; v.append(np.quantile(ra[e],poil) if e.sum()>12 else 0)
                s._m[k]=np.array(v)
            v=s._m[k]; x=(a%(2*pi))/(2*pi)*36; i=int(x)%36; f=x-int(x); r=max(r,(v[i]*(1-f)+v[(i+1)%36]*f)+.0015)
        return r
    def cercle(s,z,d=.004,n=48,lisse=3):
        """un tour fermé, à la hauteur z du repère penché : [(angle, x, y, z)]"""
        an=np.linspace(0,2*pi,n+1)[:-1]; zz=[z(a) if callable(z) else z for a in an]; r=np.array([s.rayon(a,h,d) for a,h in zip(an,zz)])
        for _ in range(lisse): r=np.maximum(r,.25*np.roll(r,1)+.5*r+.25*np.roll(r,-1)) if _==0 else .25*np.roll(r,1)+.5*r+.25*np.roll(r,-1)
        return an,r,np.array(zz)
    def pose(s,O):
        for o in O: o.data.transform(s.T)
        return O
def bandeau_(A,X,mat,cheveux=None,z=.058,larg=.026,ep=.0045,penche=-9,noeud=True):
    """un bandeau d'étoffe serré sur les cheveux, noué derrière"""
    t=Tour(A,penche,cheveux); n=56; an,r,_=t.cercle(z,.003,n); G=[]
    for h,e in((-.5,.0),(-.46,.8),(-.25,1.05),(0,1.15),(.25,1.0),(.46,.75),(.5,0)):
        G.append([(cos(a)*(k+ep*e+.0012*sin(a*9+h*5)),sin(a)*(k+ep*e+.0012*sin(a*9+h*5)),z+h*larg*(1-.25*max(0,sin(a))**6)+.0015*sin(a*7+h*3)) for a,k in zip(an,r)])
    O=[grille('bandeau',G,mat)]
    if noeud:
        y=r[n//4]; O.append(boule_('noeud',(0,y+.007,z),.0105,mat,(1.15,.8,1.),3))
        for s,l in((1,.115),(-1,.090)):
            g=[]
            for i in range(9): u=i/8; w=.010+.007*u; c=P3(s*(.006+.030*u+.006*sin(u*5)),y+.009+.022*sin(u*2.4)-.010*u,z-.004-l*u); g.append([tuple(c+P3(-w*s,0,-.003)),tuple(c+P3(0,.003*sin(u*9),0)),tuple(c+P3(w*s,.002,.003))])
            p=grille('pan',g,mat,False); m=p.modifiers.new('e','SOLIDIFY'); m.thickness=.002; O.append(maille(p))
    return [lie(o,A['arm'],'head') for o in t.pose(O)]
def cercle_or(A,X,mat,cheveux=None,z=.066,r_=.0046,penche=-7,gemme=None,pointe=.010):
    """un cercle de métal posé sur les cheveux, qui descend en pointe au front"""
    t=Tour(A,penche,cheveux); f=lambda a:z-pointe*max(0,-sin(a))**14; an,r,zz=t.cercle(f,.004,64); P=[(cos(a)*(k+r_*.6),sin(a)*(k+r_*.6),h) for a,k,h in zip(an,r,zz)]
    O=[tube('cercle',P,r_,mat,ferme=True,res=2)]+[tube('filet',[(x*1.0+cos(a)*r_*.4,y+sin(a)*r_*.4,h+s*r_*1.5) for (x,y,h),a in zip(P,an)],r_*.42,mat,ferme=True,res=1) for s in(1,-1)]
    if gemme: i=48; x,y,h=P[i]; O+=[boule_('gemme',(0,y-.004,h+.002),.0100,gemme,(1,.6,1.35),3),tube('chaton',[(.0112*cos(a),y-.0035,h+.002+.0150*sin(a)) for a in np.linspace(0,2*pi,21)[:-1]],.0022,mat,ferme=True,res=1)]
    return t,O
def chapeau_(A,X,mat,bord,h=.36,larg=.205,plie=.55,penche=-13,zf=.040):
    """le chapeau de mage, enfoncé jusqu'au-dessus des sourcils et des oreilles : larges bords tombants, calotte qui épouse le crâne, cône froissé dont la pointe casse vers l'arrière"""
    from mages import etoile_; t=Tour(A,penche); m=64; n=26; an,r0,_=t.cercle(zf,.0075,m); R=random.Random(4); ph=[R.uniform(0,6.3) for _ in range(6)]; G=[]
    onde=lambda a,k:.012*k*sin(2*a+ph[0])+.010*k*sin(3*a+ph[1])+.004*k*k*sin(7*a+ph[2])
    for i in range(9):   # le bord, de l'extérieur vers la tête
        k=1-i/8; G.append([(cos(a)*(b+(larg-b)*k*(1+.03*sin(5*a+ph[3])*k)),sin(a)*(b+(larg*1.05-b)*k),zf-.052*k**1.7+.006*sin(pi*k)+onde(a,k)-.014*k*abs(cos(a))**3+.040*k*max(0,-sin(a))**2) for a,b in zip(an,r0)])
    G.append([(cos(a)*b,sin(a)*b,zf+.006) for a,b in zip(an,r0)]); zs=t.zt+.006
    for i in range(1,n+1):
        u=i/n; ax=plie*pi*max(0,u-.40)**1.35*1.5; yy=zz=0
        for j in range(24): v=u*(j+.5)/24; b=plie*pi*max(0,v-.40)**1.35*1.5; zz+=h*u/24*cos(b); yy+=h*u/24*sin(b)
        froisse=.055*sin(u*26+ph[4])*st(u,.28,.42)*(1-u)**.3; l=[]
        for a,b in zip(an,r0):
            c=max((1-u)**.95,.012)*b; hz=zf+zz-c*sin(a)*sin(ax)
            if hz<zs+.02: c=max(c,min(b,t.peau(a,min(hz,t.zt-.002))+.008) if hz<t.zt else 0)   # la calotte ne traverse jamais le crâne
            f=1+(.030*sin(3*a+u*8+ph[5])+.018*sin(5*a-u*13))*sin(pi*min(1,u*1.05))+froisse*(1+.8*sin(a+.5))*(.5+.5*sin(2*a+ph[0])); c*=f; l.append((cos(a)*c,yy+sin(a)*c*cos(ax),zf+zz-sin(a)*c*sin(ax)))
        G.append(l)
    A['coiffe']=(t,zf); o=grille('chapeau',G,mat); md=o.modifiers.new('e','SOLIDIFY'); md.thickness=.0065; md.offset=1; sb=o.modifiers.new('s','SUBSURF'); sb.levels=sb.render_levels=1; O=[maille(o)]
    def ruban(z,d): a_,r,_=t.cercle(z,.0075+d,64); w=max(0,(z-zf)/h); return [(cos(a)*max(k,b*(1-w)**.95+.0065+d),sin(a)*max(k,b*(1-w)**.95+.0065+d),z) for a,k,b in zip(a_,r,r0)]
    O.append(grille('ruban',[ruban(zf+.007,.001),ruban(zf+.009,.0045),ruban(zf+.022,.0045),ruban(zf+.034,.0045),ruban(zf+.036,.001)],bord)); O.append(maille(tube('ourlet',G[0],.0050,bord,ferme=True,res=2)))
    y=ruban(zf+.022,.0045)[48][1]; O.append(etoile_((0,y-.004,zf+.022),(0,-1,.18),.026,X.or_,ep=.006)); return [lie(o,A['arm'],'head') for o in t.pose(O)]
