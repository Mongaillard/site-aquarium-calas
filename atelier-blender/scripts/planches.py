# assemble les images rendues en planches pour le jeu d'essai
import os,json; from PIL import Image; import numpy as np
S=__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))); PPM,W,H,LX,HY=map(float,open(f'{S}/atl/infos.txt').read().split()); W,H=int(W),int(H); d=f'{S}/essai/assets/champion-blender'; os.makedirs(d,exist_ok=True)
IM={'marche':('marche',16),'repos':('garde',12),'attaque':('attaque',16),'touche':('touche',5)}
import math
CY=float(np.load(f'{S}/mouvements/mouv_marche.npz')['ph'][:,1].mean())+.03     # recul moyen du corps dans le cycle de marche : ramené sur l'ancre
def dec(k):
    a=k*math.pi/4; x,y=CY*math.sin(a),-CY*math.cos(a); return round(x*PPM*2),round(-y*math.sin(math.radians(22))*PPM*2)
def red(p,d=(0,0)):
    im=Image.open(p).convert('RGBA'); q=Image.new('RGBA',im.size); q.paste(im,d); a=np.asarray(q).astype(float)/255; a[...,:3]*=a[...,3:]; a=a[:H*2,:W*2].reshape(H,2,W,2,4).mean((1,3)); a[...,:3]/=np.maximum(a[...,3:],1e-6); return Image.fromarray((a.clip(0,1)*255+.5).astype('uint8'))
for e,(c,n) in IM.items():
    P=Image.new('RGBA',(W*n,H*5))
    for k in range(5):
        for i in range(n): P.paste(red(f'{S}/atl/{c}_{k}_{i:02d}.png',dec(k) if c=='marche' else (0,0)),(i*W,k*H))
    P.save(f'{d}/{e}.png')
f=.9814; json.dump({'l':W,'h':H,'ancreX':LX*PPM,'ancreY':HY*PPM,'reglage':{'gamma':.76,'contraste':1.16,'saturation':1.2,'nettete':1.2},'clips':{'marche':{'duree':1.083,'cycle':f*PPM/2},'repos':{'duree':2.4},'attaque':{'duree':29/24,'lacher':.64},'touche':{'duree':.38}}},open(f'{d}/fiche.json','w')); print('cycle px monde',f*PPM/2)
