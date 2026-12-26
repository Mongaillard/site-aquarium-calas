# monte.py : range les pièces rendues dans les images du jeu (jeu/assets) et écrit la table du décor (jeu/js/decor-pieces.js)
from PIL import Image,ImageFilter; import numpy as np,os,json,sys; S=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); J=f'{S}/../jeu'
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
E_=('cypres','sapin','olivier','parasol','saule','chene')
rangee([f'arbres/{e}-{g}' for g in(0,1) for e in E_],f'{J}/assets/arbres.webp')
rangee([f'filons/or-{g}' for g in range(4)],f'{J}/assets/or.webp'); rangee([f'filons/baies-{g}' for g in range(4)],f'{J}/assets/baies.webp')
P=[]
for f in liste('decor'):
    n=f[:-4]; i=ouvre(f'{S}/sortie/decor/{f}'); ax,ay=ANC['decor/'+n]; b=i.getbbox(); i=i.crop(b); c=n.rsplit('-',1)[0]; P.append(dict(nom=n,classe={'massif':'buisson'}.get(c,c),im=i,ax=ax-b[0],ay=ay-b[1]))
P.sort(key=lambda p:-p['im'].height); L=1024; x=y=h=0
for p in P:
    w,H=p['im'].size
    if x+w>L: x=0; y+=h+2; h=0
    p['x'],p['y']=x,y; x+=w+2; h=max(h,H)
W=Image.new('RGBA',(L,y+h)); [W.paste(p['im'],(p['x'],p['y'])) for p in P]; W.save(f'{J}/assets/decor.webp',quality=88,alpha_quality=90,method=6); print('decor',len(P),W.size,os.path.getsize(f'{J}/assets/decor.webp')//1024,'Ko')
with open(f'{J}/js/decor-pieces.js','w') as o:
    o.write("// Généré par atelier-blender/scripts/monte.py (voir assets/SOURCES.md) — ne pas éditer à la\n// main. Chaque pièce est un rectangle de assets/decor.webp, atlas à 2× : sa taille monde vaut la\n// moitié de (w, h). (ax, ay) est son pied, en pixels depuis le coin haut gauche : l'ombre portée,\n// à droite, fait que le pied n'est pas au milieu.\nexport const PIECES_DECOR = [\n")
    for p in sorted(P,key=lambda p:(p['classe'],p['nom'])): o.write(f"  {{ nom: '{p['nom']}', classe: '{p['classe']}', x: {p['x']}, y: {p['y']}, w: {p['im'].width}, h: {p['im'].height}, ax: {p['ax']}, ay: {p['ay']} }},\n")
    o.write('];\n')
for n,q in(('herbe',74),('herbe-sombre',74),('terre',76),('sable',76),('eau',80)):
    f=f'{S}/sortie/sol-{n}.png'; I=Image.open(f).convert('RGB')
    if n=='eau':   # les crêtes blanches, adoucies : à l'échelle du jeu, elles font des cheveux
        a=np.asarray(I).astype(float); m=a.mean((0,1)); e=a.mean(-1,keepdims=True)-m.mean(); a=m+(a-m)*np.where(e>0,.50+.34*np.exp(-e/26),.92); I=Image.fromarray(np.clip(a,0,255).round().astype(np.uint8))
    I=Image.fromarray((vif(np.asarray(I)/255,{'herbe-sombre':'herbe'}.get(n,n))*255).round().astype(np.uint8)); g=f'{J}/assets/sol-{n}.webp'; I.save(g,quality=q,method=6); m=np.asarray(I).mean((0,1)).round().astype(int); print('sol',n,I.size,os.path.getsize(g)//1024,'Ko','#%02x%02x%02x'%tuple(m))
