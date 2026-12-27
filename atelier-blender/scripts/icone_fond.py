# icone_fond.py <champion.png> : pose le champion (icone.py) sur un ciel de fin de jour, la cité au loin, et range l'icône (jeu/magasin/fiche, et jeu/icons pour la page) ;
# node outils/ios/images.mjs en tire ensuite celle de l'application et son écran de lancement.      ESSAI=<sortie.png> : l'icône seule, à cet endroit.
import os,sys; import numpy as np; from PIL import Image,ImageFilter; from scipy.ndimage import gaussian_filter as flou
ICI=os.path.dirname(os.path.abspath(__file__)); JEU=f'{ICI}/../../jeu'; N=1024
def lisse(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def fond(n):
    y,x=np.mgrid[0:n,0:n]/n; c=np.array; sx,sy=.44,.40; d=np.hypot(x-sx,(y-sy)*1.05); a=np.arctan2(y-sy,x-sx)
    t=lisse(0,.95,d)[...,None]; p=(1-lisse(0,.40,t))*c([1.,.86,.46])+lisse(0,.40,t)*((1-lisse(.35,1,t))*c([.97,.56,.16])+lisse(.35,1,t)*c([.62,.17,.10]))
    r=.5+.5*np.sin(a*17+.6); r=lisse(.35,.75,r)*lisse(.10,.45,d)*(1-lisse(.75,1.05,d)); p=p+(r*.10)[...,None]*c([1.,.80,.40]); return np.clip(p,0,1)
def cite(n):
    """le Centre-Ville du jeu, en ombre dorée derrière l'épaule"""
    b=Image.open(f'{JEU}/assets/centre-ville.webp').convert('RGBA'); k=n*.98/b.width; b=b.resize((int(b.width*k),int(b.height*k)),Image.LANCZOS); f=Image.new('RGBA',(n,n)); f.paste(b,(int(-n*.30),int(n*.36)),b); a=np.asarray(f,float)/255; g=a[...,:3].mean(2,keepdims=True); q=np.concatenate([(.35+.65*g)*np.array([.86,.42,.13]),a[...,3:]*.62],2)
    return np.dstack([flou(q[...,i],n*.0035) for i in range(4)])
def pose(p,q): a=q[...,3:]; return p*(1-a)+q[...,:3]*a
def icone(src,n=N):
    h=np.asarray(Image.open(src).convert('RGBA').resize((n,n),Image.LANCZOS),float)/255; p=pose(fond(n),cite(n)); y=np.mgrid[0:n,0:n][0]/n
    al=h[...,3]; p=p*(1-.42*np.clip(flou(al,n*.03)*1.1,0,1)*(1-al))[...,None]                                          # l'ombre du casque sur le ciel : il se détache
    c=h[...,:3]; g=c.mean(2,keepdims=True); c=np.clip(g+(c-g)*1.22,0,1); c=np.clip((c-.5)*1.10+.5,0,1); p=p*(1-al[...,None])+c*al[...,None]
    p=p*(1-.30*lisse(.72,1.,y))[...,None]; return Image.fromarray((np.clip(p,0,1)*255).round().astype(np.uint8))
if __name__=='__main__':
    i=icone(sys.argv[1])
    if os.environ.get('ESSAI'): i.save(os.environ['ESSAI']); sys.exit()
    i.save(f'{JEU}/magasin/fiche/icone-1024.png',optimize=True)
    for n in(192,512): i.resize((n,n),Image.LANCZOS).save(f'{JEU}/icons/icone-{n}.png',optimize=True)
    print('FINI les icônes ; ensuite : cd jeu && node outils/ios/images.mjs')
