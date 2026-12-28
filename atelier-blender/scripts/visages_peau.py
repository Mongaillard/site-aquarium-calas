# visages_peau.py <orque|mage|soldat|magicienne|gobelin> <image de référence> : la peau d'un visage, tirée de l'image. (Python avec opencv, hors de Blender.)
# Écrit visages/<nom>-peau.png (la face à gauche, le profil à droite ; trois étages : telle quelle, sans la cicatrice, puis « nue » : ni peinture ni cicatrice) et <nom>-relief.png (les plis et le grain).
import sys,os,numpy as np,cv2
D=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'visages')
P={'orque':dict(coupe=(1300,1983),efface=[((182,452),(203,438),(222,470),(240,494),(236,524),(190,526)),((443,452),(424,438),(405,470),(390,494),(394,524),(440,526)),((1412,446),(1428,462),(1456,524),(1440,534),(1398,530),(1398,480))],
            marque=[((412,362),(426,358),(494,462),(484,470),(430,410)),((1466,368),(1478,364),(1566,466),(1556,474),(1490,424))],peinture=True,lisse=.55,clair=((228,298,46,20,.95),(400,298,46,20,.95),(1482,304,44,20,.8),(314,505,95,13,.12))),
   'mage':dict(coupe=(1190,1837),efface=[],marque=[],peinture=False,lisse=.40,clair=((228,258,30,12,.22),(361,258,30,12,.22),(1376,258,28,12,.2))),
   'soldat':dict(coupe=(1370,2061),efface=[],marque=[((444,298),(454,276),(467,262),(473,238),(485,238),(483,264),(471,285),(453,301)),((1490,295),(1493,276),(1507,257),(1527,240),(1535,247),(1517,265),(1503,281),(1501,295))],peinture=False,lisse=.40,clair=((263,300,30,12,.12),(430,300,30,12,.12),(1508,304,26,12,.12))),
   'magicienne':dict(coupe=(1390,2061),efface=[],marque=[],peinture=False,lisse=.35,clair=((0,0,1,1,.0),)),
   'sol-soldat':dict(bord=13,ras=(.58,330),coupe=(1225,1961),efface=[],marque=[((409,226),(423,226),(424,262),(409,262)),((420,338),(436,338),(484,372),(484,388),(470,384)),((380,366),(396,364),(478,402),(478,420),(462,416)),((1350,226),(1366,226),(1366,262),(1350,262)),((1382,342),(1398,342),(1462,374),(1462,388),(1448,384)),((1358,362),(1374,362),(1468,408),(1468,422),(1450,418))],peinture=False,lisse=.40,clair=((0,0,1,1,.0),)),
   'sol-pretre':dict(bord=13,ras=(.80,250),gris=.70,coupe=(1225,1962),efface=[],marque=[],peinture=False,lisse=.40,clair=((0,0,1,1,.0),)),
   'sol-archere':dict(bord=27,sombre=.27,noir=.55,coupe=(1225,1962),efface=[],marque=[],peinture=False,lisse=.35,clair=((0,0,1,1,.0),)),
   'gobelin':dict(coupe=(1440,2172),efface=[((308,418),(332,420),(331,444),(311,445)),((424,444),(428,420),(450,418),(447,445)),((1622,419),(1646,419),(1646,446),(1622,446))],marque=[],peinture=False,lisse=.50,clair=((285,222,42,18,.45),(458,222,42,18,.45),(1665,222,36,18,.4),(372,400,60,30,.35)))}
def bouche_trou(I,m,r=7,graine=1):
    """remplace ce qui est masqué par la peau d'autour, grain compris"""
    J=cv2.inpaint(I,cv2.dilate(m,np.ones((5,5),np.uint8)),r,cv2.INPAINT_TELEA); g=I.astype(np.float32)-cv2.GaussianBlur(I,(0,0),4); y,x=np.nonzero(m)
    if len(x): dy=int(np.ptp(y))+14; s=np.roll(g,-dy,0); f=cv2.GaussianBlur((m>0).astype(np.float32),(0,0),2)[...,None]; J=np.clip(J+s*f*.8,0,255).astype(np.uint8)
    return J
def poly(I,Q): m=np.zeros(I.shape[:2],np.uint8); [cv2.fillPoly(m,[np.array(q,np.int32)],255) for q in Q]; return m
def fond(I):
    """le gris du fond : loin des couleurs de peau ; il est remplacé par la peau du bord, pour que rien de gris ne se prenne au contour"""
    b=np.median(I[:40,:40].reshape(-1,3),0); d=np.abs(I.astype(int)-b).max(-1); s=I.max(-1).astype(int)-I.min(-1); m=((d<16)&(s<12)).astype(np.uint8); n,l,st,_=cv2.connectedComponentsWithStats(m,connectivity=4); k=np.zeros_like(m); [k.__setitem__(l==i,1) for i in range(1,n) if st[i,4]>3000]; return cv2.dilate(k,np.ones((R.get('bord',7),)*2,np.uint8))
def etend(I,k):
    from scipy.ndimage import distance_transform_edt; i=distance_transform_edt(k>0,return_distances=False,return_indices=True); J=I[tuple(i)]; return np.where((k>0)[...,None],cv2.GaussianBlur(J,(0,0),3),I)
nom,f=sys.argv[1:3]; R=P[nom]; I=cv2.imread(f); k=fond(I); I=etend(I,k); I=bouche_trou(I,poly(I,R['efface'])) if R['efface'] else I
nue=bouche_trou(I,poly(I,R['marque'])) if R['marque'] else I.copy()
sans=nue.copy()
if R['peinture']:   # la peinture bleue redevient de la peau : même clair-obscur, couleur de la joue
    H=cv2.cvtColor(nue,cv2.COLOR_BGR2HSV); m=((H[...,0]>88)&(H[...,0]<135)&(H[...,1]>38)).astype(np.float32); m=np.clip(cv2.GaussianBlur(cv2.dilate(m,np.ones((5,5))),(0,0),1.5)*1.4,0,1)[...,None]; L=cv2.cvtColor(nue,cv2.COLOR_BGR2LAB).astype(np.float32); z=(m[...,0]<.02)&(k==0); z[:330]=0; z[480:]=0; z[:,:130]=0; z&=(np.arange(I.shape[1])[None]<490)|(np.arange(I.shape[1])[None]>1480)&(np.arange(I.shape[1])[None]<1650); c=np.median(L[z],0); b=m[...,0]>.6; l=L[...,0]; q=np.stack([np.clip((l-l[b].mean())*.95+c[0]*.93,0,255),np.full_like(l,c[1]),np.full_like(l,c[2])],-1); nue=(nue*(1-m)+cv2.cvtColor(q.astype(np.uint8),cv2.COLOR_LAB2BGR)*m).astype(np.uint8)
Y_,X_=np.mgrid[:I.shape[0],:I.shape[1]].astype(np.float32)
def ras_(I,F):
    """un crâne rasé de près : là où le poil repousse (peau grisée, au-dessus des oreilles), un ton plus sombre ; sinon le soleil le blanchit"""
    if 'ras' not in R: return 1
    f,bas=R['ras']; G=cv2.GaussianBlur(F,(0,0),9); sat=(G.max(-1)-G.min(-1))/np.maximum(G.max(-1),1e-3); y=np.arange(F.shape[0])[:,None]; k=np.clip((R.get('gris',.56)-sat)/.10,0,1)*np.clip((bas-y)/60,0,1); x=np.arange(F.shape[1])[None]; k=k*np.where(x<900,np.clip((R.get('front',100)-y)/40,0,1),np.clip((x-R.get('tempe',1465))/45,0,1)); return (1-(1-f)*cv2.GaussianBlur(k.astype(np.float32),(0,0),6))[...,None]
def egal(I):
    """l'image porte déjà des ombres larges : on en retire une partie, la lumière du jeu fera le reste"""
    F=I.astype(np.float32)/255; F=F*ras_(I,F); F=F*(1-R.get('noir',0)*(1-np.clip((cv2.GaussianBlur(F.mean(-1),(0,0),2)-.14)/.14,0,1)))[...,None]; l=cv2.GaussianBlur(F.mean(-1),(0,0),46); return np.clip(F*((l[k==0].mean()/np.maximum(l,R.get('sombre',.04)))**R['lisse'])[...,None]*(1+sum(g*np.exp(-.5*((X_-x)/a)**2-.5*((Y_-y)/b)**2) for x,y,a,b,g in R['clair']))[...,None],0,1)*255   # et l'on éclaircit l'orbite : l'arcade sculptée fait déjà la sienne
def relief(I):
    g=cv2.cvtColor(I,cv2.COLOR_BGR2GRAY).astype(np.float32); return np.clip(128+(cv2.GaussianBlur(g,(0,0),1.)-cv2.GaussianBlur(g,(0,0),12))*1.5,0,255)
c0,c1=R['coupe']; deux=lambda J:np.concatenate([J[:,:620],J[:,c0:c1]],1); H_=np.concatenate([deux(egal(I)),deux(egal(sans)),deux(egal(nue))],0); cv2.imwrite(f'{D}/{nom}-peau.png',H_.astype(np.uint8)); b=nue if R['peinture'] else I; cv2.imwrite(f'{D}/{nom}-relief.png',np.concatenate([deux(relief(I)),deux(relief(sans)),deux(relief(b))],0).astype(np.uint8)); print(H_.shape,'joue (BVR)',egal(nue)[380:470,150:200].mean((0,1)).round())
