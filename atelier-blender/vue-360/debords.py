# debords.py : les cases voisines de son emprise où un bâtiment dresse un mur — celles qu'une troupe doit contourner.
# Un corps ne passe pas là où il y a de la matière entre le genou et la tête (une palme, un auvent, une dalle ne l'arrêtent pas),
# ni dans une cour où l'on n'entre pas : on remplit le plan depuis le dehors, avec la largeur d'un corps, et ce qui reste sec est « dans le mur ».
# -> jeu/js/debords-planche.js   [VOIR=<modèle> : son plan, case par case]
import os,re,numpy as np; from modele import J,R,BATI,lit
CASE=32; BAS,HAUT=.45,1.9; CORPS=.13; Q=16; MARGE=3
cfg=open(J+'/js/config.js',encoding='utf8').read(); spr=open(J+'/js/sprites.js',encoding='utf8').read()
TAILLES={m[1]:int(m[2]) for m in re.finditer(r"\n  (\w+): \{(?:(?!\n  \w+: \{).)*?\bsize: (\d)",cfg[cfg.index('export const BUILDING_TYPES'):],re.S)}
def plan(nom,n):
    T=lit(nom)*(BATI/CASE); c=MARGE+n/2; G=(n+2*MARGE)*Q; M=np.zeros((G,G),bool); b,h=BAS*BATI/CASE,HAUT*BATI/CASE
    T=T[(T[...,1].max(1)>b)&(T[...,1].min(1)<h)]; a=np.max([np.abs(T[:,i]-T[:,j]).max(1) for i,j in((0,1),(0,2),(1,2))],0); k=np.clip(np.ceil(a*Q*1.5),1,80).astype(int)
    for q in np.unique(k):
        t=T[k==q]; u,v=np.meshgrid(np.arange(q+1),np.arange(q+1)); g=(u+v)<=q; u=u[g]/q; v=v[g]/q; lot=max(1,300000//len(u))
        for z in range(0,len(t),lot):
            p=(t[z:z+lot,0,None]*(1-u-v)[None,:,None]+t[z:z+lot,1,None]*u[None,:,None]+t[z:z+lot,2,None]*v[None,:,None]).reshape(-1,3); p=p[(p[:,1]>b)&(p[:,1]<h)]
            x=np.floor((p[:,0]+c)*Q).astype(int); y=np.floor((p[:,2]+c)*Q).astype(int); d=(x>=0)&(y>=0)&(x<G)&(y<G); M[y[d],x[d]]=True
    r=CORPS*Q; e=int(np.ceil(r)); D=M.copy()          # la largeur d'un corps
    for y in range(-e,e+1):
        for x in range(-e,e+1):
            if x*x+y*y<=r*r: D|=np.roll(M,(y,x),(0,1))
    L=np.zeros_like(D); L[0]=L[-1]=True; L[:,0]=L[:,-1]=True; L&=~D
    while True:                                        # le dehors, de proche en proche
        N=L.copy()
        for a in(0,1):
            for s in(1,-1): N|=np.roll(L,s,a)
        N&=~D
        if (N==L).all(): break
        L=N
    return ~L
def cases(nom,n):
    P=plan(nom,n); K=n+2*MARGE; bord=Q//5; O=P.reshape(K,Q,K,Q)[:,bord:Q-bord,:,bord:Q-bord].mean((1,3)); dehors=np.ones((K,K),bool); dehors[MARGE:MARGE+n,MARGE:MARGE+n]=False
    if os.environ.get('VOIR')==nom:
        for y in range(K): print(' '.join(f"{int(100*O[y,x]):3d}{' ' if dehors[y,x] else '#'}" for x in range(K)))
    return [[int(x)-MARGE,int(y)-MARGE] for y,x in zip(*np.nonzero((O>=.5)&dehors))]
table={}
for m in re.finditer(r"(\w+): (?:\{ \.\.\.)?bati\('assets/(?:(solariens|orques|mages|boreens|morts|samourais|ocelans)/)?([\w-]+)\.webp'",spr):
    cle,peuple,nom=m.groups(); modele=(peuple+'-' if peuple else '')+nom
    if cle not in TAILLES or cle in('mur','portail','farm') or cle.startswith('port') or modele not in R: continue
    c=cases(modele,TAILLES[cle]); table.setdefault(peuple or 'atlantes',{})[cle]=c; print(f'{modele:28s}{TAILLES[cle]} cases : {len(c)}  {c}',flush=True)
open(J+'/js/debords-planche.js','w',encoding='utf8').write("// debords-planche.js — écrit par atelier-blender/vue-360/debords.py : les cases où chaque bâtiment dépasse de son emprise, depuis son coin.\nexport const DEBORDS = {\n"+''.join(f"  {p}: {{ "+', '.join(f"{k}: {str(v).replace(' ','')}" for k,v in t.items() if v)+" },\n" for p,t in table.items())+"};\n")
