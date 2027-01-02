# icone_fond.py <champion.png> (SANS=e_ CADRE=20,5,.70,.11,0 FACE=1.4 icone.py champion.png 1100 48) : pose le champion (icone.py) devant sa capitale au couchant, et range l'icône (jeu/magasin/fiche, et jeu/icons pour la page) ;
# node outils/ios/images.mjs en tire ensuite celle de l'application et son écran de lancement.      ESSAI=<sortie.png> : l'icône seule, à cet endroit.
import os,sys; import numpy as np; from PIL import Image,ImageFilter; from scipy.ndimage import gaussian_filter as flou
ICI=os.path.dirname(os.path.abspath(__file__)); JEU=f'{ICI}/../../jeu'; N=1024
def lisse(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def scene():   # le ciel du soir et la capitale des Atlantes au loin : le même fond que les affiches et les emblèmes (vignettes.py), en grand
    q=open(f'{ICI}/vignettes.py',encoding='utf8').read().split("if __name__")[0]; assert 'N=480' in q; m={'__file__':f'{ICI}/vignettes.py','__name__':'vignettes_en_grand'}; exec(q.replace('N=480',f'N={N}'),m); return m['capitale']('atlante','soir',.5,1.30,7.,.30)
def icone(src,n=N):
    z=int(n*1.16); x0,y0=int(z*.525-n/2),int(z*.014); h=np.asarray(Image.open(src).convert('RGBA').resize((z,z),Image.LANCZOS).crop((x0,y0,x0+n,y0+n)),float)/255; p=scene().astype(float); y,x=np.mgrid[0:n,0:n]/n
    g=p.mean(2,keepdims=True); p=np.clip(g+(p-g)*1.35,0,1); t=lisse(0,.85,y)[...,None]; p=p*(1-.50*(1-t)*np.array([.10,.45,1.]))*(1+.16*np.array([1.,.30,-.6])*t)                # le bleu fané du haut vire au cuivre
    p=p+(np.array([1.,.74,.30])-p)*(.74*np.exp(-((x-.45)**2+(y-.40)**2)/.085))[...,None]                                # la lueur du couchant derrière le casque
    p=p*(1-.34*lisse(.42,.80,np.hypot(x-.5,y-.46)))[...,None]                                                             # les bords s'éteignent
    al=h[...,3]; p=p*(1-.42*np.clip(flou(al,n*.03)*1.1,0,1)*(1-al))[...,None]                                          # l'ombre du casque sur le ciel : il se détache
    c=h[...,:3]; g=c.mean(2,keepdims=True); c=np.clip(g+(c-g)*1.18,0,1); c=np.clip((c-.5)*1.10+.5,0,1); c=np.clip(c+(c-np.dstack([flou(c[...,i],2) for i in range(3)]))*.5,0,1); p=p*(1-al[...,None])+c*al[...,None]
    p=p*(1-.34*lisse(.74,1.,y))[...,None]; return Image.fromarray((np.clip(p,0,1)*255).round().astype(np.uint8))
if __name__=='__main__':
    i=icone(sys.argv[1])
    if os.environ.get('ESSAI'): i.save(os.environ['ESSAI']); sys.exit()
    i.save(f'{JEU}/magasin/fiche/icone-1024.png',optimize=True)
    for n in(192,512): i.resize((n,n),Image.LANCZOS).save(f'{JEU}/icons/icone-{n}.png',optimize=True)
    print('FINI les icônes ; ensuite : cd jeu && node outils/ios/images.mjs')
