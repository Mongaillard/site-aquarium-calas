# Les vignettes « origine » de l’écran des teintures, prises dans les planches du jeu. À lancer depuis jeu/, avant outils/vignettes-teintures.py.
# origine-<peuple>.webp : le Chevalier, le Garde, le Cogneur et le Garde runique au repos, de trois quarts, à la taille des autres vignettes ; 254 : le tissu du camp
from PIL import Image; import json,sys; import numpy as np
for p,n in(('atlante','milicien'),('solarien','sol-garde'),('orque','orc-cogneur'),('mage','mage-garde'),('boreen','nor-guerrier'),('mort','mor-soldat'),('samourai','sam-samourai')):
    J=json.load(open(f'assets/troupes/{n}.json'))['clips']['repos']; I=Image.open(f'assets/troupes/{n}-repos.webp').convert('RGBA'); c=J['colonnes'][1]; q=I.crop((c['x'],0,c['x']+c['l'],J['cellH'])); q=q.crop(q.getbbox()); k=93/q.height; A=np.asarray(q)[...,3]
    camp=Image.fromarray(((A>0)&(A%2==0)).astype(np.uint8)*255); t=(round(q.width*k),93); camp=np.asarray(camp.resize(t,Image.LANCZOS)).astype(int); r=np.array(q.resize(t,Image.LANCZOS)); a=r[...,3].astype(int); a=np.where(a<8,0,np.where(camp>127,np.where(a>150,254,a//2*2+1),np.where(a>250,255,a))); a=np.where((a==254)&(camp<=127),255,a); r[...,3]=a
    q=Image.fromarray(r,'RGBA'); O=Image.new('RGBA',(112,112),(0,0,0,0)); O.paste(q,((112-q.width)//2,10)); O.save(f'assets/teintures/origine-{p}.webp',quality=94,method=6,exact=True); print(p,q.size,(a==254).mean())
