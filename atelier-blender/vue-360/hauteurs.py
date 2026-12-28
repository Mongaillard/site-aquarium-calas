# hauteurs.py [APERCU=dossier] : la carte des hauteurs de chaque bâtiment, vue par la caméra du jeu, tirée de son modèle de la vue à 360°.
# Pour chaque pixel de son image : à quelle hauteur (en pixels d'écran) est ce qu'on y voit. Son pied au sol est donc à y + hauteur ;
# une troupe dont les pieds sont plus haut que ce pied-là est derrière, et ce pixel la cache (jeu/js/devant.js).
# Une planche par peuple -> jeu/assets/hauteurs-<peuple>.webp, et jeu/js/hauteurs-planche.js. Un point par pixel monde, des hauteurs au pas de 2.
import json,re,os,zlib,math,numpy as np; from PIL import Image
J=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),'jeu'); V=J+'/assets/vue360/'; R=json.load(open(V+'modeles.json'))
BATI=13; EL=math.radians(40); PAS=2; PORTS=['portEst','portSudEst','port','portSudOuest','portOuest','portNordOuest','portNord','portNordEst']
def lit(nom):
    r=R[nom]; b=np.frombuffer(zlib.decompress(open(f'{V}{nom}.bin','rb').read()),np.uint8); n,i=r['n'],r['i']; e=np.zeros((n,5),np.int64)
    for c in range(5): e[:,c]=b[2*c*n:2*c*n+n].astype(np.int64)+(b[2*c*n+n:2*c*n+2*n].astype(np.int64)<<8)
    k=np.cumsum(np.where(e&1,-(e+1)//2,e//2),axis=0)%65536; t=b[10*n:].astype(np.int64); d=t[:i]+(t[i:2*i]<<8)+(t[2*i:3*i]<<16)
    x=np.empty(i,np.int64); haut=0
    for q,v in enumerate(d.tolist()): x[q]=haut-v; haut=max(haut,x[q]+1)
    lo,hi=np.array(r['min']),np.array(r['max']); return (k[:,:3]/8191*(hi-lo)+lo)[x].reshape(-1,3,3)
def carte(P,tour,L,W,H,ax,ay):
    """P en mètres (x : l'est, y : le haut, z : le sud) ; L : largeur monde d'une case de W pixels"""
    e=L/W; s=BATI*3*e; c_,s_=math.cos(tour),math.sin(tour); P=np.stack([P[...,0]*c_+P[...,2]*s_,P[...,1],-P[...,0]*s_+P[...,2]*c_],-1)*s
    w,h=math.ceil(L),math.ceil(H*e); X=P[...,0]+ax*e; F=P[...,2]*math.sin(EL)+ay*e; Q=P[...,1]*math.cos(EL); Y=F-Q; T=np.stack([X,Y,Q],-1)
    a=np.maximum(np.linalg.norm(T[:,1,:2]-T[:,0,:2],axis=1),np.linalg.norm(T[:,2,:2]-T[:,0,:2],axis=1)); a=np.maximum(a,np.linalg.norm(T[:,2,:2]-T[:,1,:2],axis=1)); n=np.clip(np.ceil(a/.45),1,60).astype(int); O=np.full(w*h,-1.,np.float32)
    for m in np.unique(n):
        t=T[n==m]; u,v=np.meshgrid(np.arange(m+1),np.arange(m+1)); g=(u+v)<=m; u=u[g]/m; v=v[g]/m
        for q in range(0,len(t),max(1,400000//len(u))):
            t_=t[q:q+max(1,400000//len(u))]; p=t_[:,0,None]*(1-u-v)[None,:,None]+t_[:,1,None]*u[None,:,None]+t_[:,2,None]*v[None,:,None]; p=p.reshape(-1,3); x=np.floor(p[:,0]).astype(int); y=np.floor(p[:,1]).astype(int); b=(x>=0)&(y>=0)&(x<w)&(y<h); np.maximum.at(O,y[b]*w+x[b],p[b,2])
    return O.reshape(h,w)
s=open(J+'/js/sprites.js',encoding='utf8').read(); PEUPLES={}
for m in re.finditer(r"(\w+): (?:\{ \.\.\.)?bati\('assets/(?:(solariens|orques|mages)/)?([\w-]+)\.webp', (\d+), (\d+), ([\d.]+), (\d+), (\d+)\)",s):
    cle,peuple,nom,*r=m.groups()
    if cle in('mur','portail','remparts'): continue
    PEUPLES.setdefault(peuple or 'atlantes',{})[cle]=(nom,*map(float,r))
table={}; A=os.environ.get('APERCU')
for peuple,B in PEUPLES.items():
    C=[]
    for cle,(nom,W,H,L,ax,ay) in B.items():
        noms=[f'{nom}-{k}' for k in range(3)] if nom.startswith(('champ','chantier')) else ['port-nord-ouest' if cle.startswith('port') else nom]
        for k,n in enumerate(noms):
            m=n if peuple=='atlantes' else f'{peuple}-{n}'; tour=(PORTS.index('portNordOuest')-PORTS.index(cle))*math.pi/4 if cle.startswith('port') else 0; O=carte(lit(m),tour,L,W,H,ax,ay)
            src=f"{J}/assets/{'' if peuple=='atlantes' else peuple+'/'}{nom}.webp"; im=np.asarray(Image.open(src).convert('RGBA')); a=im[:int(H),int(k*W):int((k+1)*W),3]; pl=np.asarray(Image.fromarray(a).resize(O.shape[::-1],Image.BOX))>200; v=O>=0
            if cle.startswith('port') and tour:   # ces images-là ont leur propre recul sur la rive : on cale la carte sur l'image
                d=lambda M,x,y: np.roll(M,(y,x),(0,1)); x_,y_=max(((x,y) for x in range(-16,17) for y in range(-16,17)),key=lambda q:(pl&d(v,*q)).sum()/(pl|d(v,*q)).sum()); O=d(O,x_,y_); v=O>=0; print('  calé de',x_,y_,end=' ')
            print(f'{peuple:10s}{cle:14s}{k}  commun {100*(pl&v).sum()/max(1,(pl|v).sum()):5.1f} %  couvert {100*(pl&v).sum()/max(1,pl.sum()):5.1f} %  haut {O.max():.0f}',flush=True)
            C.append((cle+(f'-{k}' if len(noms)>1 else ''),O))
            if A: g=np.clip(O,0,255).astype(np.uint8); Image.fromarray(np.stack([np.where(pl,120,0).astype(np.uint8),g,np.where(v,90,0).astype(np.uint8)],-1)).save(f'{A}/{peuple}-{cle}-{k}.png')
    # des rangées de la plus haute à la plus basse
    C.sort(key=lambda c:-c[1].shape[0]); x=y=hr=0; T={}; LARG=1024
    for n,O in C:
        h,w=O.shape
        if x+w>LARG: x=0; y+=hr; hr=0
        T[n]=[x,y,w,h]; hr=max(hr,h); x+=w
    I=np.zeros((y+hr,LARG),np.uint8)
    for n,O in C: x_,y_,w,h=T[n]; I[y_:y_+h,x_:x_+w]=np.clip(np.round(np.maximum(O,0)/PAS),0,255)
    f=f'{J}/assets/hauteurs-{peuple}.webp'; Image.fromarray(I).convert('RGB').save(f,lossless=True,quality=100,method=6); print(peuple,I.shape,os.path.getsize(f)//1024,'ko'); table[peuple]=T
open(J+'/js/hauteurs-planche.js','w',encoding='utf8').write("// hauteurs-planche.js — écrit par atelier-blender/vue-360/hauteurs.py : la place de chaque bâtiment dans la carte des hauteurs de son peuple.\nexport const PAS_HAUTEUR = %d;\nexport const HAUTEURS = {\n%s};\n"%(PAS,''.join(f"  {p}: {{ {', '.join(chr(39)+n+chr(39)+': ['+', '.join(map(str,r))+']' for n,r in T.items())} }},\n" for p,T in table.items())))
