# rangees.py : ouvrir une pièce de nature.py (ombre allégée, couleurs développées), ranger des pièces en une ligne de cases égales
from PIL import Image,ImageFilter; import numpy as np,os,json; S=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from couleurs import vif
OMBRE=.60
def ouvre(f):
    """allège l'ombre portée, pique la matière et développe ses couleurs (couleurs.py)"""
    I=Image.open(f).convert('RGBA'); A=np.asarray(I).astype(float); m=A[...,:3].max(-1); w=1-np.clip((m-3)/16,0,1); a=A[...,3]*(1-w*(1-OMBRE)); a=np.where(w>.5,np.clip((a-13)*1.09,0,255),a);   # (le voile d'ombre diffuse, presque nul, remplirait toute la case)
    R=np.asarray(I.convert('RGB').filter(ImageFilter.UnsharpMask(.8,55,0))).astype(float); R=np.clip(R*1.06,0,255); R=vif(R/255,{'arbres':'arbre','filons':'filon'}.get(os.path.basename(os.path.dirname(f)),'decor'))*255; a[a<5]=0; return Image.fromarray(np.dstack([R,a]).round().astype(np.uint8),'RGBA')
def cadre(I): return I.getbbox()
def liste(lot): return sorted(os.listdir(f'{S}/sortie/{lot}'))
ANC=json.load(open(f'{S}/sortie/ancres.json'))
def rangee(noms,sortie,q=88):
    """une ligne de cases égales, pied commun : renvoie (cellW, cellH, ancreX, ancreY)"""
    P=[(ouvre(f'{S}/sortie/{n}.png'),*ANC[n]) for n in noms]; g=max(ax-i.getbbox()[0] for i,ax,ay in P); d=max(i.getbbox()[2]-ax for i,ax,ay in P); h=max(ay-i.getbbox()[1] for i,ax,ay in P); b=max(i.getbbox()[3]-ay for i,ax,ay in P); w,H=g+d+2,h+b+2
    W=Image.new('RGBA',(w*len(P),H)); 
    for k,(i,ax,ay) in enumerate(P): t=Image.new('RGBA',(w,H)); t.paste(i,(g+1-ax,h+1-ay)); W.paste(t,(k*w,0))
    B=[W.crop((k*w,0,k*w+w,H)).split()[3].point(lambda a:255 if a>6 else 0).getbbox() for k in range(len(P))]
    W.save(sortie,quality=q,alpha_quality=90,method=6); print('cadres',[[max(0,b[0]-1),max(0,b[1]-1),min(w,b[2]+1)-max(0,b[0]-1),min(H,b[3]+1)-max(0,b[1]-1)] for b in B]); print(os.path.basename(sortie),W.size,'case',w,H,'ancre',g+1,h+1,os.path.getsize(sortie)//1024,'Ko'); return w,H,g+1,h+1
