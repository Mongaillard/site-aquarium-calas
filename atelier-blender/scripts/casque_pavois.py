# casque_pavois.py : le casque du porte-pavois, une tête de jaguar sculptée dans le bois doré : arcades, orbites creuses, mufle ouvert sur ses crocs, clefs gravées aux joues, bord épais qui descend jusqu'aux oreilles.
#   casque_pavois.py <aperçu.png>            l'aperçu en trois vues, sans Blender
# repère de l'homme : x à sa gauche, f = -y vers l'avant, z en hauteur (yeux 1,6415 ; sommet du crâne 1,734)
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
CF,CZ=.066,1.652; RX,RF,RZ=.1035,.1190,.1200
st=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
OR,CREUX,OS,NOIR,JADE_C,IVOIRE,ROUGE=(np.array(c) for c in((.250,.122,.032),(.070,.034,.014),(.430,.270,.105),(.012,.009,.007),(.050,.150,.088),(.560,.460,.300),(.120,.022,.014)))
def ell(p,c,r):
    q=[(a-b) for a,b in zip(p,c)]; k0=np.sqrt(sum((a/b)**2 for a,b in zip(q,r)))+1e-9; k1=np.sqrt(sum((a/b**2)**2 for a,b in zip(q,r)))+1e-9; return k0*(k0-1)/k1
def cap(p,a,b,ra,rb=None):
    a,b=np.array(a,float),np.array(b,float); d=b-a; t=np.clip(sum((q-u)*v for q,u,v in zip(p,a,d))/(d@d),0,1); rb=ra if rb is None else rb; return np.sqrt(sum((q-u-v*t)**2 for q,u,v in zip(p,a,d)))-(ra+(rb-ra)*t)
def plus(a,b,k): h=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-h*h*k*.25
def moins(a,b,k): g=-b; h=np.maximum(k-np.abs(a-g),0)/k; return np.maximum(a,g)+h*h*k*.25
def tour(x,f): return np.degrees(np.arctan2(np.abs(x),f-CF))
EC=np.array([.0480,1.7420]); IN=np.radians(20.)
def oeil(x,z): c,s=np.cos(IN),np.sin(IN); u,w=np.abs(x)-EC[0],z-EC[1]; return u*c+w*s,-u*s+w*c      # le repère de l'œil : le coin du nez en bas, celui de l'oreille en haut
def bord(t): return np.interp(t,[0,14,28,45,62,80,100,135,180],[1.6795,1.6765,1.6670,1.6480,1.6240,1.6020,1.5920,1.5880,1.5850])      # la ligne du bord, de face vers la nuque
CLE=['########','.......#','.#####.#','.#...#.#','.#.###.#','.#.....#','.#######']; G_=np.array([[c=='#' for c in l] for l in CLE])
J0,J1,T0,T1=.0180,.0600,24.,96.      # les joues : du bord vers le haut, de l'avant vers l'oreille
def clef(t,v):
    """les clefs gravées : 1 sur le trait en relief, 0 dans le creux ; -1 hors du panneau"""
    x=(t-T0)/(T1-T0)*25.; i=np.floor((J1-v)/(J1-J0)*8-.5).astype(int); j=np.floor(x-.5).astype(int); on=(i>=0)&(i<7)&(j>=0)&(j<24)&G_[np.clip(i,0,6),np.clip(j,0,23)%8]; return np.where((t>T0)&(t<T1)&(v>J0)&(v<J1),on.astype(float),-1.)
def sculpte(pas=.0021):
    X=np.arange(-3*pas,.137,pas); Fv=np.arange(-.070,.262,pas); Z=np.arange(1.572,1.812,pas); x,f,z=np.meshgrid(X,Fv,Z,indexing='ij'); x=np.abs(x); p=(x,f,z); t=tour(x,f); zb=bord(t); v=z-zb
    q=np.sqrt(np.abs(x/RX)**2.1+np.abs((f-CF)/RF)**2.1+(np.maximum(z-CZ,0)/RZ)**2.1); d=(q-1)*.108
    d=plus(d,ell(p,(0,.126,1.7480),(.070,.056,.0320)),.020)                              # le front de la bête
    d=plus(d,ell(p,(0,.172,1.7400),(.0270,.040,.0200)),.012)                          # le chanfrein
    d=plus(d,ell(p,(.0175,.190,1.7300),(.0205,.0240,.0125)),.006)                     # les babines
    d=plus(d,ell(p,(.050,.152,1.7170),(.026,.020,.0110)),.010)                         # les pommettes
    d=moins(d,ell(p,(0,.200,1.7055),(.0240,.034,.0125)),.003)                         # la gueule
    a,b=oeil(x,z); po=(a,f,b); d=moins(d,ell(po,(0,.170,0),(.0205,.0260,.0148)),.002); yeux=ell(po,(.0014,.1440,-.0016),(.0112,.0120,.0074)); d=np.minimum(d,yeux)      # l'orbite creuse et son œil
    arc=lambda d,P_,ra,k:np.minimum.reduce([d]) if 0 else __import__('functools').reduce(lambda q,i:plus(q,cap(p,P_[i],P_[i+1],ra[i],ra[i+1]),k),range(len(P_)-1),d)
    d=arc(d,[(.0185,.1830,1.7440),(.0300,.1740,1.7585),(.0490,.1580,1.7655),(.0690,.1330,1.7590),(.0760,.1170,1.7450)],(.0050,.0056,.0054,.0044,.0030),.0035)      # l'arcade, froncée vers le mufle
    d=arc(d,[(.0215,.1800,1.7350),(.0360,.1690,1.7260),(.0560,.1490,1.7270),(.0740,.1220,1.7400)],(.0036,.0042,.0042,.0030),.0035)
    nez=np.minimum(ell(p,(0,.2085,1.7440),(.0215,.0095,.0085)),ell(p,(0,.2110,1.7370),(.0120,.0085,.0070))); d=plus(d,nez,.003); d=moins(d,ell(p,(.0110,.2185,1.7420),(.0050,.0070,.0030)),.002); d=moins(d,ell(p,(0,.219,1.7310),(.0015,.014,.0090)),.002)
    for zc,xc in((1.7300,.030),(1.7252,.0325),(1.7204,.031)): d=d+.0022*np.exp(-((z-zc-(x-.02)*.10)/.0011)**2)*st(x,.0125,.0170)*st(x,xc+.006,xc+.001)*(f>.172)      # les moustaches, trois traits gravés
    for xc in(0.,.0085): d=d+.0022*np.exp(-((x-xc-.10*(np.maximum(z-1.757,0)))/.0013)**2)*st(z,1.7570,1.7620)*st(f,.105,.120)      # les plis du front
    ore=ell(p,(.0620,.1020,1.7640),(.0175,.0120,.0190)); d=plus(d,ore,.007); d=moins(d,ell(p,(.0635,.1135,1.7670),(.0105,.0100,.0120)),.0025)
    e=np.abs(v-.0068)-.0068; r=np.sqrt(np.maximum(1-(np.clip((v-.0068)/.0078,-1,1))**2,0)); d=np.minimum(d,np.maximum(d-.0052*r,e*.9))      # le bourrelet du bord
    k=clef(t,v); jo=(d>-.012)&(k>=0)&(f<.182); from scipy.ndimage import gaussian_filter as gf; d=d+gf(np.where((k>=0)&(f<.182),np.where(k>.5,-.0014,.0032),0.),.75); fi=np.minimum(np.abs(v-J1-.0014),np.abs(v-.0158)); d=d+.0026*np.exp(-(fi/.0016)**2)*(t>10)*(t<118)*(f<.182)
    plein=d.copy(); qi=np.sqrt(np.abs(x/(RX-.0085))**2.1+np.abs((f-CF+.001)/(RF-.0100))**2.1+(np.maximum(z-CZ,0)/(RZ-.0110))**2.1); d=moins(d,(qi-1)*.098,.002)      # creusé pour la tête
    croc=np.minimum.reduce([cap(p,(.0185,.1930,1.7180),(.0176,.1965,1.6925),.0056,.0016),cap(p,(.0045,.2030,1.7190),(.0045,.2040,1.7125),.0028,.0020),cap(p,(.0105,.2005,1.7190),(.0105,.2020,1.7120),.0027,.0018)]); lan=ell(p,(0,.1840,1.7000),(.0125,.0220,.0070))
    d=np.maximum(d,-v*.92); d=np.minimum(np.minimum(d,croc),lan)
    from scipy.ndimage import gaussian_filter; return dict(X=X,F=Fv,Z=Z,d=d.astype(np.float32),flou=gaussian_filter(d,(2.6,)*3).astype(np.float32),croc=croc.astype(np.float32),lan=lan.astype(np.float32),yeux=yeux.astype(np.float32),pas=pas)
def couleurs(s,P):
    """la teinte de chaque point (x, f, z)"""
    from scipy.ndimage import map_coordinates as mc
    x,f,z=P[:,0],P[:,1],P[:,2]; co=np.stack([(np.abs(x)-s['X'][0])/s['pas'],(f-s['F'][0])/s['pas'],(z-s['Z'][0])/s['pas']]); g=lambda k:mc(s[k],co,order=1,mode='nearest'); cr=g('flou'); t=tour(x,f); v=z-bord(t); ax=np.abs(x)
    C=np.tile(OR,(len(P),1)); m=lambda C,k,c:C*(1-np.clip(k,0,1))[:,None]+np.asarray(c)*np.clip(k,0,1)[:,None]
    ta=0.      # les taches du pelage, gravées en brun sur le front et la calotte
    rg=np.random.default_rng(4); S_=[((b+rg.uniform(-.25,.25))*.0215,a,b) for a in np.linspace(-.05,.140,10) for b in range(-4,5)]
    for i,(sx,sf,_) in enumerate(S_): w=np.hypot((x-sx)/1.1,f-sf-.006*(i%3)); r=.0060+.0030*((i*7)%5)/5; ta=np.maximum(ta,np.exp(-((w-r*.62)/(r*.42))**2))
    C=m(C,ta*st(z,1.700,1.735)*.85*(f<.165)*((z>1.757)|(f<.10)),(.080,.040,.016)); C=m(C,st(z,1.752,1.700)*.25,OS*.9)
    k=clef(t,v); ou=(f<.182); C=m(C,((k>=0)&(k<.5)&ou)*.85,(.060,.060,.034)); C=m(C,((k>.5)&ou)*.40,OS)
    b=st(v,.0155,.0125); C=m(C,b,OR*1.12)
    a,b=oeil(x,z); orb=np.sqrt((a/.0215)**2+(b/.0158)**2+((f-.168)/.0330)**2); C=m(C,st(orb,1.12,.90)*st(cr,.0030,.0005)*.96,NOIR*1.6); C=m(C,(g('yeux')<.0011)*1.,(.430,.440,.235)); C=m(C,(g('yeux')<.0011)*st(np.hypot((a+.001)/.0042,(b+.001)/.0050),1.15,.75)*.75,(.075,.085,.035))
    ge=np.sqrt((x/.0255)**2+((z-1.7050)/.0140)**2); C=m(C,st(ge,1.10,.80)*(f>.150)*(v>.014)*.94,NOIR*2.2); C=m(C,(g('croc')<.0012),IVOIRE); C=m(C,(g('lan')<.0010)*(g('croc')>.0012),OS*.80); C=m(C,(f>.2065)*(z>1.7335)*.40,(.160,.075,.034))
    ob=np.sqrt(((ax-.0635)/.0115)**2+((z-1.7670)/.0132)**2); C=m(C,st(ob,1.,.6)*(f>.104)*(f<.120)*(ax>.03)*.80,(.105,.040,.022))
    C=m(C,st(-cr,-.0002,.0024)*.90,(.030,.013,.006)); C=C*(1+.65*st(cr,.0008,.0038))[:,None]; return np.clip(C,.004,.92)
def forme(pas=.0021):
    from skimage.measure import marching_cubes
    s=sculpte(pas); d=np.pad(s['d'],1,constant_values=.02); P,F,_,_=marching_cubes(d,0.,spacing=(pas,)*3); P=P-pas+np.array([s['X'][0],s['F'][0],s['Z'][0]])
    # une moitié, coupée sur le milieu, puis son reflet
    k=P[:,0]<0; keep=~(k[F].all(1)); F=F[keep]; P[k,0]=0.; mid=np.abs(P[:,0])<1e-7; u=np.unique(F); r=-np.ones(len(P),int); r[u]=np.arange(len(u)); P=P[u]; F=r[F]; mid=mid[u]; n=len(P); ir=np.where(mid,np.arange(n),n+np.arange(n)); Q=np.concatenate([P,P*[-1,1,1]]); F2=ir[F][:,::-1]; F=np.concatenate([F,F2]); ok=(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2]); F=F[ok]
    u=np.unique(F); r=-np.ones(len(Q),int); r[u]=np.arange(len(u)); Q=Q[u]; F=r[F]
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; n=len(Q); a=np.concatenate([F[:,[0,1]],F[:,[1,2]]]); _,l=connected_components(coo_matrix((np.ones(len(a)),(a[:,0],a[:,1])),shape=(n,n)),directed=False); big=np.bincount(l)>60; F=F[big[l[F[:,0]]]]; u=np.unique(F); r=-np.ones(n,int); r[u]=np.arange(len(u)); Q=Q[u]; F=r[F]
    C=couleurs(s,Q); a,b,c=Q[F[:,0]],Q[F[:,1]],Q[F[:,2]]; vol=np.einsum('ij,ij->i',a,np.cross(b,c)).sum(); F=F if vol>0 else F[:,::-1]; return Q,F,C
def apercu(Q,F,C,out):
    """trois vues ombrées, peintes facette par facette"""
    from PIL import Image; W=[]
    for az,el in((0,-4),(38,2),(88,2)):
        a,e=np.radians(az),np.radians(el); D=np.array([np.sin(a)*np.cos(e),np.cos(a)*np.cos(e),np.sin(e)]); R_=np.array([np.cos(a),-np.sin(a),0]); U=np.cross(R_,D); U=U if U[2]>0 else -U; k=2600; n=720; c=np.array([0,.09,1.69]); q=Q-c; sx=(q@R_)*k+n/2; sy=n/2-(q@U)*k; pr=q@D; N=np.cross(Q[F[:,1]]-Q[F[:,0]],Q[F[:,2]]-Q[F[:,0]]); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12; L_=np.array([-.45,.62,.64]); L_/=np.linalg.norm(L_); im=np.full((n,n,3),.18); zb=np.full((n,n),-9.); vis=(N@D)>0
        for i in np.flatnonzero(vis)[np.argsort((pr[F[vis]]).mean(1))]:
            f=F[i]; x0,x1=int(sx[f].min()),int(sx[f].max())+1; y0,y1=int(sy[f].min()),int(sy[f].max())+1
            if x0<0 or y0<0 or x1>=n or y1>=n: continue
            im[y0:y1+1,x0:x1+1]=C[f].mean(0)*(.16+1.5*max(N[i]@L_,0)+.35*max(N[i]@D,0))
        W.append(np.clip(im,0,1)**(1/2.2))
    Image.fromarray((np.concatenate(W,1)*255).astype('uint8')).save(out)
if __name__=='__main__':
    import time; t=time.time(); Q,F,C=forme(float(os.environ.get('PAS','.0021'))); print(len(Q),'sommets',len(F),'facettes',Q.min(0).round(3),Q.max(0).round(3),round(time.time()-t,1),'s'); apercu(Q,F,C,sys.argv[1]); print(round(time.time()-t,1),'s')
