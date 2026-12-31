# portraits_navires.py : le portrait des navires, des engins et de l'Hydre (jeu/assets/portrait-….webp), pris de trois quarts dans leurs propres images.
import os,sys; import numpy as np; from PIL import Image,ImageFilter; from couleurs import vif; S=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W,H=240,288
P={'bateau-peche':('repos_1_00',.50,.47,1.0),'trireme':('repos_1_00',.52,.46,.90),'grand-navire':('repos_1_00',.52,.46,.88),
 'belier':('repos_1_00',.54,.50,.84),'catapulte':('repos_1_00',.50,.47,.98),'hydre':('repos_1_00',.66,.34,.60),
 'orc-belier':('repos_1_00',.56,.52,.86),'orc-lance-rocs':('repos_1_00',.50,.47,.96),'mage-belier':('repos_1_00',.54,.50,.86),'mage-canon':('repos_1_00',.52,.48,.96),'mage-dragon':('repos_1_00',.70,.42,.62),
 'nor-barque':('repos_1_00',.50,.47,1.0),'nor-drakkar':('repos_1_00',.68,.56,.70),'nor-grand-drakkar':('repos_1_00',.66,.56,.72),
 'mor-barque':('repos_1_00',.50,.47,1.0),'mor-galere':('repos_1_00',.52,.46,.90),'mor-vaisseau':('repos_1_00',.52,.46,.88),
 'nor-belier':('repos_1_00',.56,.51,.98),'nor-catapulte':('repos_1_00',.52,.48,.96),'mor-belier':('repos_1_00',.56,.52,.86),'mor-catapulte':('repos_1_00',.52,.48,.96),'mor-dragon':('repos_1_00',.70,.42,.62),
 'jun-barque':('repos_1_00',.50,.47,1.0),'jun-pirogue':('repos_1_00',.52,.46,.90),'jun-temple':('repos_1_00',.52,.46,.88),'jun-belier':('repos_1_00',.56,.52,.86),'jun-catapulte':('repos_1_00',.52,.48,.96),
 'sam-barque':('repos_1_00',.50,.47,1.0),'sam-jonque':('repos_1_00',.52,.46,.90),'sam-chateau-flottant':('repos_1_00',.52,.46,.88),'sam-belier':('repos_1_00',.56,.52,.86),'sam-catapulte':('repos_1_00',.52,.48,.96),'sam-dragon':('repos_1_00',.70,.42,.62),
 'jun-serpent':('repos_1_00',.52,.30,.80),
 'sol-belier':('repos_1_00',.56,.52,.86),'sol-catapulte':('repos_1_00',.52,.48,.96)}
if len(sys.argv)>1: P={n:P[n] for n in sys.argv[1:]}   # image, centre x et y dans le cadre du navire, part de sa largeur montrée
for n,(f,cx,cy,k) in P.items():
    q=f'{S}/sortie/troupes/{n}/{f}.png'
    if not os.path.exists(q): print(n,'pas encore'); continue
    I=Image.open(q).convert('RGBA'); b=I.getbbox(); w=(b[2]-b[0])*k; h=max(w*H/W,(b[3]-b[1])*k*1.02); w=h*W/H; x=b[0]+(b[2]-b[0])*cx; y=b[1]+(b[3]-b[1])*(cy+.03); c=I.crop(tuple(round(v) for v in(x-w/2,y-h/2,x+w/2,y+h/2)))
    a=np.asarray(c,float)/255; p=np.dstack([a[...,:3]*a[...,3:],a[...,3]]); p=np.stack([np.asarray(Image.fromarray(p[...,i].astype(np.float32)).resize((W,H),Image.LANCZOS)) for i in range(4)],-1).clip(0,1); al=p[...,3:]; r=np.where(al>.01,p[...,:3]/np.maximum(al,.01),0).clip(0,1); r=vif(r,'navire'); o=Image.fromarray((np.dstack([r,al])*255).round().astype(np.uint8),'RGBA'); g=o.convert('RGB').filter(ImageFilter.UnsharpMask(.7,60,0)); g.putalpha(o.getchannel('A')); s=f"{os.environ.get('JEU') or S+'/../jeu'}/assets/portrait-{n}.webp"; g.save(s,quality=92,method=6); print(n,g.size,os.path.getsize(s),'octets')
