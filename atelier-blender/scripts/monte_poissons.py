# monte_poissons.py : range les poissons (poissons.py) dans jeu/assets/poissons.webp
import os; from PIL import Image; import numpy as np; from couleurs import vif; S=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D=f'{S}/sortie/poissons/'; C=88; Q=44; W=Image.new('RGBA',(16*Q,8*Q))
for e in(0,1):
    for f in range(4):
        for k in range(16):
            a=np.asarray(Image.open(f'{D}{e}_{f}_{k:02d}.png').convert('RGBA').resize((Q,Q),Image.LANCZOS),float)/255; m=a[...,3]>.02; a=a.copy(); a[m,:3]=vif(a[m,:3],'decor'); a[~m]=0; W.paste(Image.fromarray((a*255).round().astype(np.uint8),'RGBA'),(k*Q,(e*4+f)*Q))
s=f'{S}/../jeu/assets/poissons.webp'; W.save(s,quality=90,method=6); print(W.size,os.path.getsize(s)//1024,'ko')
