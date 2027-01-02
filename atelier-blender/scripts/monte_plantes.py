# monte_plantes.py : sortie/jungle/*.png -> jeu/assets/jungle.webp et jeu/js/plantes-planche.js (où est chaque plante, son pied, le tapis de lianes)
import os
from PIL import Image
ICI=os.path.dirname(os.path.abspath(__file__)); D=f'{ICI}/../sortie/jungle'; JEU=f'{ICI}/../../jeu'; PIED=(122,244)
NOMS=('fougere-0','fougere-1','bananier-0','bananier-1','monstera-0','monstera-1','oreilles','heliconia','bambou','basse-0','basse-1','basse-2')
I=[]
def net(f):   # (le sol qui reçoit l'ombre laisse un voile presque nul : ôté)
    im=Image.open(f'{D}/{f}.png').convert('RGBA'); im.putalpha(im.getchannel('A').point(lambda v:max(0,round((v-16)*255/239)))); return im
for n in NOMS:
    im=net(n); b=im.getchannel('A').point(lambda v:255 if v>14 else 0).getbbox(); b=(max(0,b[0]-2),max(0,b[1]-2),min(im.width,b[2]+2),min(im.height,b[3]+2)); I.append((n,im.crop(b),PIED[0]-b[0],PIED[1]-b[1]))
t=net('tapis'); T=512; t=t.resize((T,T),Image.LANCZOS)
# le tapis à gauche ; les plantes en rangées à sa droite, puis dessous
W=1024; P={}; feuille=Image.new('RGBA',(W,2048)); feuille.paste(t,(0,0)); x,y,h=T+2,0,0
for n,im,ax,ay in sorted(I,key=lambda q:-q[1].height):
    if x+im.width>W: x=T+2 if y+h+im.height<=T else 0; y=y+h+2 if x else max(T+2,y+h+2); h=0
    if y+im.height>T and x>0 and y<T: x,y,h=0,T+2,0
    feuille.paste(im,(x,y)); P[n]=(x,y,im.width,im.height,ax,ay); x+=im.width+2; h=max(h,im.height)
H=max(T,max(p[1]+p[3] for p in P.values())); H+=(-H)%4; feuille=feuille.crop((0,0,W,H)); feuille.save(f'{JEU}/assets/jungle.webp',quality=86,method=6)
L=['// Écrit par atelier-blender/scripts/monte_plantes.py : où est chaque plante du pouvoir des Océlans sur assets/jungle.webp — x, y, largeur, hauteur, et son pied','// dans ce cadre. Deux points de l’image valent un point du monde. `TAPIS` : les lianes au sol, vues de haut (son carré).','export const PLANTES = {']+[f"  '{n}': [{', '.join(map(str,P[n]))}]," for n in NOMS]+['};',f'export const TAPIS = [0, 0, {T}, {T}];','']
open(f'{JEU}/js/plantes-planche.js','w').write('\n'.join(L)); print(feuille.size,os.path.getsize(f'{JEU}/assets/jungle.webp')//1024,'Ko'); print('\n'.join(L))
