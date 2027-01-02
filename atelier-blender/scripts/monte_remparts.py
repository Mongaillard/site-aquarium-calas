# monte_remparts.py [peuples] : range les pièces rendues par remparts.py sur la planche de chaque peuple (jeu/assets/<dossier>/remparts.webp), fait les
# vignettes du menu (mur, portail), et écrit où est chaque case dans jeu/js/remparts-planche.js (une ligne par peuple ; les autres restent en place).
import sys,os,json,re; sys.argv,NOMS=sys.argv[:1],sys.argv[1:]
from remparts import *; from monte_bat import camp,vif; from PIL import Image,ImageFilter; import numpy as np
J=f'{S}/../jeu/'; LARG=1024
def developpe(d,n):
    I=Image.open(f'{d}{n}.png').convert('RGBA'); E=np.asarray(Image.open(f'{d}{n}-equipe.png').convert('RGBA')).astype(float); eq=E[...,0]/255*(E[...,3]/255); a=np.asarray(I)[...,3]
    C=np.asarray(I.convert('RGB').filter(ImageFilter.UnsharpMask(.9,60,0))).astype(float); C=camp(vif(np.clip(C*1.04,0,255)/255,'bati')*255,eq,d.split('/remparts/')[1]); return Image.fromarray(np.dstack([np.clip(C,0,255),a]).round().astype(np.uint8),'RGBA')
def serre(I,ax,ay,h=True,v=True):
    """retaille l'image à ce qu'elle montre (h, v : dans quels sens on a le droit)"""
    b=Image.fromarray((np.asarray(I)[...,3]>6).astype(np.uint8)*255).getbbox() or (0,0,1,1); x0,y0,x1,y1=(b[0] if h else 0,b[1] if v else 0,b[2] if h else I.width,b[3] if v else I.height)
    return I.crop((x0,y0,x1,y1)),ax-x0,ay-y0
def pieces(p):
    d=f"{S}/sortie/remparts/{PEUPLES[p]['dossier']}"; Q={}
    for o in ORI:
        w,h,ax,ay=(v*K for v in C_BANDE[o])
        for e in range(4):
            B=developpe(d,f'{o}{e}'); n=VARIANTES[e]
            for v in range(n):
                x,y={'eo':(v*w,0),'ns':(0,v*CASE),'d1':(v*w,v*CASE),'d2':(v*w,(n-1-v)*CASE)}[o]; Q[f'{o}{e}{v}']=serre(B.crop((x,y,x+w,y+h)),ax,ay,o=='ns',o!='ns')+(o,)
    for n,(w,h,ax,ay) in autres(): Q[n]=serre(Image.open(f'{d}{n}.png').convert('RGBA') if n.startswith('cache') else developpe(d,n),ax*K,ay*K)+('',)
    return Q
def monte(p):
    Q=pieces(p); x=y=1; h=0; R={}
    for n in sorted(Q,key=lambda n:(-Q[n][0].height,-Q[n][0].width,n)):
        I,ax,ay,_=Q[n]
        if x+I.width>=LARG: x=1; y+=h+2; h=0
        R[n]=[x,y,I.width,I.height,ax,ay]; x+=I.width+2; h=max(h,I.height)
    W=Image.new('RGBA',(LARG,y+h+1))
    for n,(I,ax,ay,o) in Q.items():
        X_,Y_=R[n][:2]
        for dx,dy in(((0,-1),(0,1)) if o=='ns' else ((-1,0),(1,0)) if o else ()): W.paste(I,(X_+dx,Y_+dy))   # un pixel de plus aux bords coupés : le lissage du navigateur ne va pas y chercher le vide
        W.paste(I,(X_,Y_))
    f=f"{J}assets/{PEUPLES[p]['dossier']}remparts.webp"; W.save(f,quality=int(os.environ.get('QUALITE',88)),method=6,exact=False); print(f"remparts: {{ ...bati('assets/{PEUPLES[p]['dossier']}remparts.webp', {W.width}, {W.height}, {W.width/K:.1f}, 0, 0), surDemande: true, planche: '{p}' }}   // {os.path.getsize(f)//1024} Ko",flush=True)
    for nom in('mur','portail'):   # les vignettes : un bout de rempart entre deux tours, et son portail
        V_=Image.new('RGBA',(150*K,110*K)); X0,Y0=27*K,88*K
        def met(n,dx,dy): I,ax,ay,_=Q[n]; V_.alpha_composite(I,(X0+dx*K-ax,Y0+dy*K-ay))
        if nom=='mur': [met(f'eo0{k%4}',k*32,0) for k in range(4)]; met('tourelle0',-8,0); met('tourelle0',104,0)
        else: met('porte-eo0',48,0); met('tourPorte0',16,0); met('tourPorte0',80,0)
        b=V_.getbbox(); V_=V_.crop(b); f=f"{J}assets/{PEUPLES[p]['dossier']}{nom}.webp"; V_.save(f,quality=90,method=6); print(f"{nom}: bati('assets/{PEUPLES[p]['dossier']}{nom}.webp', {V_.width}, {V_.height}, {V_.width/K:.1f}, {V_.width//2}, {Y0-b[1]}),   // {os.path.getsize(f)//1024} Ko")
    return R
F=J+'js/remparts-planche.js'; T_=dict(re.findall(r"^  (\w+): (\{.*\}),$",open(F).read(),re.M)) if os.path.exists(F) else {}
for p in NOMS or list(PEUPLES): R=monte(p); T_[p]='{ '+', '.join(f"'{k}': [{', '.join(map(str,v))}]" for k,v in sorted(R.items()))+' }'
n=lambda q:'['+', '.join(map(str,q))+']'
open(F,'w').write("""// Écrit par atelier-blender/scripts/monte_remparts.py : où est chaque pièce sur la planche d'un rempart (assets/<peuple>/remparts.webp).
// Une ligne par peuple. nom : [x, y, largeur, hauteur, x et y du milieu de la case de jeu], en pixels d'image.
export const PIXELS = %d;                 // par pixel monde
export const LEVE = %s;     // de combien la crête d'un mur nord-sud paraît remontée, par état (pixels monde)
export const VARIANTES = %s;   // combien de dessins différents se suivent le long d'une bande, par état
export const PLANCHES = {
%s
};
"""%(K,n(LEVE),n(VARIANTES),'\n'.join(f"  {k}: {v}," for k,v in T_.items())))
