# planche_pieces.py <lot> <sortie> [zoom] : toutes les pièces d'un lot posées sur l'herbe, pour les juger d'un coup d'œil
from PIL import Image; import sys,os,glob; S=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); lot,o=sys.argv[1:3]; z=float(sys.argv[3]) if len(sys.argv)>3 else 1
F=sorted(glob.glob(f'{S}/sortie/{lot}/*.png')); I=[Image.open(f).convert('RGBA') for f in F]; L=1400; x=y=h=0; P=[]
for i in I:
    if x+i.width>L: x=0; y+=h; h=0
    P.append((x,y)); x+=i.width; h=max(h,i.height)
W=Image.new('RGB',(L,y+h)); g=Image.open(f'{S}/sortie/sol-herbe.png').convert('RGB'); [W.paste(g,(a,b)) for a in range(0,L,g.width) for b in range(0,y+h,g.height)]
for i,p in zip(I,P): W.paste(i,p,i)
W.resize((int(L*z),int((y+h)*z)),Image.LANCZOS).save(o); print(len(F),W.size)
