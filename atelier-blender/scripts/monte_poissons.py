# monte_poissons.py : range les poissons (poissons.py) et les oiseaux (oiseaux.py) dans jeu/assets/
import os; from PIL import Image; import numpy as np; S=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for nom,C,N in(('poissons',64,[f'{e}_{f}' for e in range(2) for f in range(4)]),('oiseaux',48,[f'{e}_{r:02d}' for e in range(3) for r in range(11)])):
    W=Image.new('RGBA',(16*C,len(N)*C))
    for j,n in enumerate(N):
        for k in range(16):
            a=np.asarray(Image.open(f'{S}/sortie/{nom}/{n}_{k:02d}.png').convert('RGBA'),float)/255; assert a.shape[0]==C; a=np.where(a[...,3:]>.02,a,0); W.paste(Image.fromarray((a*255).round().astype(np.uint8),'RGBA'),(k*C,j*C))
    s=f'{S}/../jeu/assets/{nom}.webp'; W.save(s,quality=80,method=6,alpha_quality=85); print(nom,W.size,os.path.getsize(s)//1024,'ko')
