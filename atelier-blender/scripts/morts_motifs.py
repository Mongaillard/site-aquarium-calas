# morts_motifs.py : la broderie des Morts-vivants — des ronces d'or fané, à moitié arrachées. Écrit broderies/mor-*.png (la couleur) et mor-*-rel.png (rouge : la hauteur ; vert : où passe le fil).
#   $PY morts_motifs.py        (Python avec Pillow, scipy et numpy ; hors de Blender)
import sys,os,numpy as np
from math import sin,cos,pi
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter as flou,distance_transform_edt as edt
import boreens_motifs as BM; BLEU=BM.BLEU
OR=np.array([.66,.50,.24]); SUR=3
def ecrit(n,*a,**k):
    BM.ecrit('mor',*a,**k); [os.replace(f'{BM.D}/nor-mor{x}.png',f'{BM.D}/mor-{n}{x}.png') for x in('','-rel')]
def trait(d,P,l0,l1=None,n=None):
    """un trait qui s'amincit de l0 à l1 (diamètres)"""
    P=np.asarray(P,float); l1=l0 if l1 is None else l1
    for i,(x,y) in enumerate(P): r=(l0+(l1-l0)*i/max(len(P)-1,1))/2*SUR; d.ellipse([x*SUR-r,y*SUR-r,x*SUR+r,y*SUR+r],fill=255)
def feuille(d,p,a,l,w):
    """une feuille pointue, un peu courbe"""
    a=np.radians(a); t=np.linspace(0,1,9); c=np.stack([p[0]+l*t*np.cos(a+.45*t),p[1]+l*t*np.sin(a+.45*t)],1); n=np.stack([-np.sin(a+.45*t),np.cos(a+.45*t)],1); e=w*np.sin(pi*t**.75)[:,None]; d.polygon([tuple(q*SUR) for q in np.concatenate([c+n*e,(c-n*e)[::-1]])],fill=255)
def volute(d,p,a,l,sens,ep=5.,tours=1.35,epines=True):
    """une vrille : elle part de p dans la direction a et s'enroule ; des épines dehors, une feuille au départ"""
    n=150; k=np.linspace(0,1,n); a0=np.radians(a); ang=a0+sens*2*pi*tours*k**1.5; pas=l*(1-.86*k)/n*2.3; X=p[0]+np.cumsum(np.cos(ang)*pas); Y=p[1]+np.cumsum(np.sin(ang)*pas); trait(d,np.stack([X,Y],1),ep,ep*.40); trait(d,[(X[-1],Y[-1])],ep*1.5)
    for q in((.16,.34,.52) if epines else()): i=int(q*n); feuille(d,(X[i],Y[i]),np.degrees(ang[i])-sens*62,l*.30*(1.1-q),l*.050)
    feuille(d,(X[8],Y[8]),np.degrees(ang[8])+sens*50,l*.36,l*.070)
def relief(I,r=5.):
    a=np.asarray(I.resize((I.width//SUR,I.height//SUR),Image.LANCZOS),float)/255; h=np.clip(edt(a>.4)/r,0,1)**.6; return flou(h,.8),np.clip(flou(a,.5)*1.15-.05,0,1)
def use(m,f,graine):
    """la broderie s'est défaite par places"""
    R=np.random.default_rng(graine); g=flou(R.normal(0,1,m.shape),7,mode='wrap'); g/=g.std(); g2=flou(R.normal(0,1,m.shape),1.4,mode='wrap'); g2/=g2.std(); return m*np.clip((f+.25*g2-g)*3,0,1)
def galon(W=1024,H=192):
    I=Image.new('L',(W*SUR,H*SUR),0); d=ImageDraw.Draw(I)
    for y,l in((12,7),(27,3),(H-12,7),(H-27,3)): d.rectangle([0,(y-l/2)*SUR,W*SUR,(y+l/2)*SUR],fill=255)
    n=8; p=W/n; X=np.linspace(-40,W+40,1500); trait(d,np.stack([X,H/2+20*np.sin(2*pi*X/(2*p))],1),6.5)
    for i in range(-1,n+1):
        s=1 if i%2 else -1; x=(i+.5)*p; y=H/2+20*sin(2*pi*x/(2*p)); volute(d,(x-30,H/2+20*sin(2*pi*(x-30)/(2*p))),-s*18,118,s*1,5.); feuille(d,(x+30,H/2+20*sin(2*pi*(x+30)/(2*p))),s*70,34,6)
    h,m=relief(I); m=use(m,1.25,4); ecrit('galon',h*m,m,BLEU*.86,OR,graine=3)
def pan(W=256,H=1024):
    """le pan de devant : une tige de ronce, ses vrilles des deux côtés, un crâne au cœur"""
    I=Image.new('L',(W*SUR,H*SUR),0); d=ImageDraw.Draw(I); c=W/2
    for x,l in((13,7),(27,3),(W-13,7),(W-27,3)): d.rectangle([(x-l/2)*SUR,0,(x+l/2)*SUR,H*SUR],fill=255)
    yc=H*.40; trait(d,[(c,y) for y in np.r_[np.linspace(0,yc-66,500),np.linspace(yc+60,H,700)]],7)
    for y in(60,176,yc+130,yc+262,yc+394,yc+526):
        for s in(1,-1): volute(d,(c,y),90-s*62,150,-s,6.); feuille(d,(c+s*3,y+34),90-s*38,46,7)
    e=lambda x,y,rx,ry,f:d.ellipse([(x-rx)*SUR,(y-ry)*SUR,(x+rx)*SUR,(y+ry)*SUR],fill=f)
    e(c,yc-14,43,42,255); d.rounded_rectangle([(c-24)*SUR,(yc+10)*SUR,(c+24)*SUR,(yc+52)*SUR],9*SUR,fill=255); [e(c+s*17,yc-8,12,13,0) for s in(1,-1)]; d.polygon([(c*SUR,(yc+6)*SUR),((c-7)*SUR,(yc+21)*SUR),((c+7)*SUR,(yc+21)*SUR)],fill=0); [d.line([((c+x)*SUR,(yc+32)*SUR),((c+x)*SUR,(yc+52)*SUR)],fill=0,width=3*SUR) for x in(-14,-5,5,14)]
    for s in(1,-1): volute(d,(c+s*40,yc-30),-90+s*35,105,s,5.); volute(d,(c+s*30,yc+44),90-s*40,90,-s,5.)
    h,m=relief(I); m=use(m,1.20,9); ecrit('pan',h*m,m,BLEU*.86,OR,graine=5)
def ronces(N=1024):
    """les ronces gravées dans l'acier noir : un carreau qui se répète sans couture (rouge et vert : le creux du burin)"""
    R=np.random.default_rng(12); I=Image.new('L',(N*SUR,N*SUR),0); d=ImageDraw.Draw(I); P=[]
    for _ in range(4000):
        p=R.uniform(0,N,2)
        if all(np.hypot(*((p-q+N/2)%N-N/2))>165 for q in P): P.append(p)
        if len(P)>26: break
    for i,p in enumerate(P):
        a,l,s=R.uniform(0,360),R.uniform(190,270),R.choice((-1,1))
        for dx in(-N,0,N):
            for dy in(-N,0,N): volute(d,(p[0]+dx,p[1]+dy),a,l,s,11.,1.2); volute(d,(p[0]+dx,p[1]+dy),a+172,l*.7,s,9.,1.0)
    h,m=relief(I,7.); m=np.asarray(m); Image.fromarray((np.stack([h*m,m,m*0],-1)*255).astype('u1')).save(f'{BM.D}/mor-ronces-rel.png'); print('ronces',round(float(m.mean()),2))
if __name__=='__main__': [dict(galon=galon,pan=pan,ronces=ronces)[k]() for k in(sys.argv[1:] or('galon','pan','ronces'))]
