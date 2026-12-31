# peau_jaguar.py : la peau du guerrier-jaguar : le visage nu du colosse (jun-colosse-peau.png), trois griffures noires peintes sous chaque œil. De face et de profil, elles tombent au même endroit de la joue.
#   Avec un nom, les traits rouges de deux autres soldats du même visage : lanceur (une barre et sa coulure), pavois (deux fines barres).
#   peau_jaguar.py <tete.npz> [aperçu.png] [jaguar|lanceur|pavois]     (la tête en mètres : P sommets, F facettes, prise sur une troupe montée au visage jun-guerrier)
import sys,os,numpy as np; from PIL import Image; import bpy; from mathutils.bvhtree import BVHTree; from mathutils import Vector as V; from scipy.ndimage import gaussian_filter
D=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'visages')
MI,S=356.5,.0003788928571428571; Y=lambda d:-.1054+(d-1700)*S; Z=lambda y:1.7252-(y-40)*S      # l'image, en mètres
NOM=next((a for a in sys.argv[1:] if a in('lanceur','pavois')),'jaguar')
TRAITS={'lanceur':(([(66,350),(120,356),(168,350)],[15,16,13]),([(112,352),(114,410),(113,488)],[15,10,5])),'pavois':(([(64,332),(116,338),(164,332)],[6.5,7,5]),([(74,362),(120,367),(160,362)],[5.5,6,4.5]))}
GRIFFES=(([(112,294),(130,318),(139,356),(141,402),(134,456)],8.5),([(88,302),(108,326),(118,358),(120,396),(114,434)],8.0),([(64,306),(82,328),(92,354),(93,382)],6.5))      # (écart au milieu, hauteur)
def trace(dx,y):
    """à quel point ce point de la joue est peint"""
    from scipy.interpolate import CubicSpline as CS
    m=np.zeros(dx.shape)
    if NOM in TRAITS:
        for P,l in TRAITS[NOM]:
            P=np.array(P,float); f=CS(np.linspace(0,1,len(P)),P); t=np.linspace(0,1,90)
            for (a,b),r in zip(f(t),np.interp(t,np.linspace(0,1,len(l)),l)): m=np.maximum(m,np.clip((r-np.hypot((dx-a)*(1.6 if abs(P[-1,0]-P[0,0])>40 else 1.),y-b))/3+.5,0,1))
        return m
    for P,l in GRIFFES:
        P=np.array(P,float); f=CS(np.linspace(0,1,len(P)),P); t=np.linspace(0,1,120); C=f(t); w=l*np.interp(t,[0,.10,.35,.75,1],[.35,.85,1.,.62,.10])
        for (a,b),r in zip(C,w): m=np.maximum(m,np.clip((r-np.hypot(dx-a,y-b))/2.2+.5,0,1))
    s=np.exp(-(((y-(289+.0010*(dx-95)**2))/9.)**2))*np.clip((dx-34)/16,0,1)*np.clip((158-dx)/22,0,1); return np.maximum(m,.80*s)      # l'ombre charbonneuse sous l'œil
def efface_bande(T,h0=238,h1=316):
    """le reste gris du bandeau noir peint : chaque point reprend la clarté et la teinte de la peau juste au-dessus et juste au-dessous (les yeux et les sourcils gardent leur dessin)"""
    from scipy.ndimage import percentile_filter
    H,W=T.shape[:2]; y=np.arange(H)[:,None]; x=np.arange(W)[None]; a=T/255.; lo=np.stack([gaussian_filter(percentile_filter(a[...,k],72,size=(29,45)),(5,9)) for k in range(3)],-1); ha=lo[h0-24]; ba=lo[h1+26]; t=np.clip((y-h0+24)/(h1-h0+50.),0,1)[...,None]; vi=ha[None]*(1-t)+ba[None]*t; vi=np.stack([gaussian_filter(vi[...,k],(0,22)) for k in range(3)],-1)
    g=np.clip(vi/np.maximum(lo,.04),1.,2.6); m=np.clip((y-h0+10)/14.,0,1)*np.clip((h1+10-y)/14.,0,1); ok=(np.abs(x-MI)<182)|((x>690)&(x<902)); m=m*gaussian_filter(np.broadcast_to(ok,(H,W)).astype(float),6); ye=np.zeros((H,W))
    for cx,rx in((MI-84,44),(MI+84,44),(775,30)): ye=np.maximum(ye,np.clip(1.5-np.hypot((x-cx)/rx,(y-261)/17.),0,1))
    m=m*(1-.62*ye); return np.clip(T*(1+(g-1)*m[...,None]),0,255)
if __name__=='__main__':
    d=np.load(sys.argv[1]); bv=BVHTree.FromPolygons([V(p) for p in d["P"]],[list(dict.fromkeys(map(int,f))) for f in d["F"]]); I=np.asarray(Image.open(f'{D}/jun-colosse-peau.png').convert('RGB')).astype(float); T=I[1448:].copy(); T=efface_bande(T) if NOM!='jaguar' else T; H=724; R=np.random.default_rng(3)
    y,x=np.mgrid[0:H,0:620].astype(float); A=trace(np.abs(x-MI),y); e=np.full((H//4+1,720//4+1),9999.)
    for i in range(e.shape[0]):
        for j in range(e.shape[1]):
            h=bv.ray_cast(V((.5,Y(1452+4*j),Z(4*i))),V((-1,0,0)))[0]; e[i,j]=h.x/S if h is not None else 9999.
    from scipy.ndimage import map_coordinates; yy,xx=np.mgrid[0:H,0:720].astype(float); e=np.minimum(e,400); dx=map_coordinates(e,[yy/4,xx/4],order=1); B=trace(dx,yy)*np.clip((1452+xx<1640)*(1640-1452-xx)/14.,0,1)
    M=np.c_[A,B]; g=gaussian_filter(R.normal(size=M.shape),1.4); g=np.clip(.5+g/g.std()*.22,0,1); a=(M*(.90+.10*g)*np.where(M>.02,1,0))[...,None]*.93; L=T.mean(2,keepdims=True); noir=np.array((20.,16,15) if NOM=='jaguar' else (124.,17,13))*(.7+.6*L/110.); T=T*(1-a)+noir*a; O=I.copy(); O[1448:]=T
    Image.fromarray(O.clip(0,255).astype('u1')).save(f'{D}/jun-{NOM}-peau.png'); Image.fromarray(T.clip(0,255).astype('u1')).save(sys.argv[2] if len(sys.argv)>2 else '/dev/null',format='PNG'); print('peau écrite',M.max()); sys.stdout.flush(); os._exit(0)
