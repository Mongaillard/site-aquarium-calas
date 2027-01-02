# visages_peau.py <orque|mage|soldat|magicienne|gobelin> <image de référence> : la peau d'un visage, tirée de l'image. (Python avec opencv, hors de Blender.)
# Écrit visages/<nom>-peau.png (la face à gauche, le profil à droite ; trois étages : telle quelle, sans la cicatrice, puis « nue » : ni peinture ni cicatrice) et <nom>-relief.png (les plis et le grain).
import sys,os,numpy as np,cv2; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from visages_mesures import redresse
D=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'visages')
P={'orque':dict(coupe=(1300,1983),efface=[((182,452),(203,438),(222,470),(240,494),(236,524),(190,526)),((443,452),(424,438),(405,470),(390,494),(394,524),(440,526)),((1412,446),(1428,462),(1456,524),(1440,534),(1398,530),(1398,480))],
            marque=[((412,362),(426,358),(494,462),(484,470),(430,410)),((1466,368),(1478,364),(1566,466),(1556,474),(1490,424))],peinture=True,lisse=.55,clair=((228,298,46,20,.95),(400,298,46,20,.95),(1482,304,44,20,.8),(314,505,95,13,.12))),
   'mage':dict(coupe=(1190,1837),efface=[],marque=[],peinture=False,lisse=.40,clair=((228,258,30,12,.22),(361,258,30,12,.22),(1376,258,28,12,.2))),
   'soldat':dict(coupe=(1370,2061),efface=[],marque=[((444,298),(454,276),(467,262),(473,238),(485,238),(483,264),(471,285),(453,301)),((1490,295),(1493,276),(1507,257),(1527,240),(1535,247),(1517,265),(1503,281),(1501,295))],peinture=False,lisse=.40,clair=((263,300,30,12,.12),(430,300,30,12,.12),(1508,304,26,12,.12))),
   'magicienne':dict(coupe=(1390,2061),efface=[],marque=[],peinture=False,lisse=.35,clair=((0,0,1,1,.0),)),
   'sol-soldat':dict(bord=13,ras=(.58,330),coupe=(1225,1961),efface=[],marque=[((409,226),(423,226),(424,262),(409,262)),((420,338),(436,338),(484,372),(484,388),(470,384)),((380,366),(396,364),(478,402),(478,420),(462,416)),((1350,226),(1366,226),(1366,262),(1350,262)),((1382,342),(1398,342),(1462,374),(1462,388),(1448,384)),((1358,362),(1374,362),(1468,408),(1468,422),(1450,418))],peinture=False,lisse=.40,clair=((0,0,1,1,.0),)),
   'sol-pretre':dict(bord=13,ras=(.80,250),gris=.70,coupe=(1225,1962),efface=[],marque=[],peinture=False,lisse=.40,clair=((0,0,1,1,.0),)),
   'sol-archere':dict(bord=27,sombre=.27,noir=.55,coupe=(1225,1962),efface=[],marque=[],peinture=False,lisse=.35,clair=((0,0,1,1,.0),)),
   'mor-necro':dict(coupe=(1470,2172),efface=[],marque=[],peinture=False,lisse=.40,clair=((0,0,1,1,.0),)),
   'nor-guerrier':dict(coupe=(1560,2172),efface=[],marque=[((284,264),(296,264),(268,300),(262,322),(254,352),(243,350),(250,318),(262,290)),((274,112),(286,112),(280,150),(268,184),(258,196),(256,184),(268,154)),((346,250),(392,268),(390,282),(346,266)),((1718,258),(1728,258),(1756,316),(1782,358),(1772,360),(1746,326),(1728,296)),((1732,116),(1746,116),(1740,164),(1726,186),(1722,176)),((1636,272),(1664,262),(1668,272),(1640,288))],peinture=False,lisse=.40,clair=((297,228,26,11,.25),(436,228,26,11,.25),(1722,234,24,11,.2))),
   'nor-archere':dict(coupe=(1560,2172),efface=[],marque=[((238,306),(300,310),(362,322),(362,336),(300,350),(238,346)),((568,306),(520,308),(446,322),(446,336),(512,352),(568,346)),((1684,318),(1740,314),(1812,302),(1812,340),(1740,352),(1684,346))],peinture=False,lisse=.35,clair=((0,0,1,1,.0),)),
   'nor-voyante':dict(coupe=(1470,2172),efface=[],marque=[((330,78),(410,78),(410,205),(392,212),(378,250),(362,250),(352,212),(330,205)),((278,130),(308,130),(308,190),(278,190)),((238,146),(262,146),(262,204),(238,204)),((216,180),(234,180),(230,222),(214,222)),((434,128),(464,128),(464,188),(434,188)),((478,146),(502,146),(502,200),(478,200)),((508,180),(522,180),(522,220),(510,220)),((206,254),(220,254),(216,350),(204,350)),((522,254),(530,254),(540,350),(528,350)),((1584,96),(1648,96),(1634,150),(1612,196),(1598,250),(1588,250)),((1632,130),(1662,130),(1644,192),(1630,192)),((1660,148),(1698,146),(1682,206),(1664,206)),((1690,178),(1726,178),(1714,234),(1690,226)),((1716,230),(1732,230),(1722,356),(1708,356))],peinture=False,lisse=.35,clair=((0,0,1,1,.0),)),
   'atl-jeune':dict(grain=(345,165,440,235),coupe=(1400,2172),efface=[((190,60),(196,236),(236,236),(262,230),(300,228),(345,226),(392,218),(394,152),(450,150),(452,202),(500,206),(530,216),(560,238),(600,240),(610,60)),((1395,60),(1395,232),(1470,226),(1500,214),(1530,216),(1575,212),(1590,150),(1560,60))],marque=[],peinture=False,lisse=.40,clair=((0,0,1,1,.0),)),
   'atl-soldat':dict(coupe=(1380,2172),efface=[],marque=[((222,346),(252,342),(244,396),(222,424),(212,418)),((1534,322),(1552,322),(1578,384),(1604,432),(1590,440),(1560,402),(1540,352))],peinture=False,lisse=.40,clair=((0,0,1,1,.0),)),
   'atl-veteran':dict(coupe=(1400,2172),efface=[],marque=[((203,328),(222,328),(240,352),(280,326),(294,332),(256,366),(226,424),(206,420),(226,372)),((326,304),(388,304),(388,332),(326,332)),((1534,282),(1552,282),(1574,338),(1602,324),(1614,334),(1592,364),(1628,414),(1612,424),(1578,388),(1548,330)),((1456,312),(1494,312),(1494,336),(1456,336))],peinture=False,lisse=.40,clair=((0,0,1,1,.0),)),
   'atl-pretresse':dict(col=520,coupe=(1360,2172),efface=[],marque=[((274,146),(376,146),(376,202),(274,202)),((386,112),(406,112),(406,220),(386,220)),((414,146),(512,146),(512,202),(414,202)),((1444,152),(1520,152),(1520,196),(1444,196))],peinture=False,lisse=.35,clair=((0,0,1,1,.0),)),
   'gobelin':dict(coupe=(1440,2172),efface=[((308,418),(332,420),(331,444),(311,445)),((424,444),(428,420),(450,418),(447,445)),((1622,419),(1646,419),(1646,446),(1622,446))],marque=[],peinture=False,lisse=.50,clair=((285,222,42,18,.45),(458,222,42,18,.45),(1665,222,36,18,.4),(372,400,60,30,.35)))}
import visages_neufs as _n; P.update(_n.PEAU)
def bouche_trou(I,m,r=7,graine=1):
    """remplace ce qui est masqué par la peau d'autour, grain compris"""
    J=cv2.inpaint(I,cv2.dilate(m,np.ones((5,5),np.uint8)),r,cv2.INPAINT_TELEA); g=I.astype(np.float32)-cv2.GaussianBlur(I,(0,0),4); y,x=np.nonzero(m)
    if len(x):
        if 'grain' in R: a,b,c,d=R['grain']; q=g[b:d,a:c]; q=np.concatenate([q,q[::-1]],0); q=np.concatenate([q,q[:,::-1]],1); s=np.tile(q,(I.shape[0]//q.shape[0]+1,I.shape[1]//q.shape[1]+1,1))[:I.shape[0],:I.shape[1]]   # un grand trou : le grain vient d'un carré de peau nue
        else: dy=int(np.ptp(y))+14; s=np.roll(g,-dy,0)
        f=cv2.GaussianBlur((m>0).astype(np.float32),(0,0),2)[...,None]; J=np.clip(J+s*f*.8,0,255).astype(np.uint8)
    return J
def poly(I,Q): m=np.zeros(I.shape[:2],np.uint8); [cv2.fillPoly(m,[np.array(q,np.int32)],255) for q in Q]; return m
def fond(I):
    """le gris du fond : loin des couleurs de peau ; il est remplacé par la peau du bord, pour que rien de gris ne se prenne au contour"""
    b=np.median(I[:40,:40].reshape(-1,3),0); d=np.abs(I.astype(int)-b).max(-1); s=I.max(-1).astype(int)-I.min(-1); m=((d<16)&(s<12)).astype(np.uint8); n,l,st,_=cv2.connectedComponentsWithStats(m,connectivity=4); k=np.zeros_like(m); [k.__setitem__(l==i,1) for i in range(1,n) if st[i,4]>3000]; return cv2.dilate(k,np.ones((R.get('bord',7),)*2,np.uint8))
def etend(I,k):
    from scipy.ndimage import distance_transform_edt; i=distance_transform_edt(k>0,return_distances=False,return_indices=True); J=I[tuple(i)]; return np.where((k>0)[...,None],cv2.GaussianBlur(J,(0,0),3),I)
nom,f=sys.argv[1:3]; R=P[nom]; I=redresse(nom,cv2.imread(f)); k=fond(I)
if 'col' in R: b=(I[...,0].astype(int)>I[...,2].astype(int)+14).astype(np.uint8); b[:R['col']]=0; k=np.maximum(k,cv2.dilate(b,np.ones((15,15),np.uint8)))   # un col d'étoffe bleue : la peau du cou le remplace
def meches(I):
    """les mèches fines qui passent devant la peau : des traits sombres et étroits ; la chevelure sculptée les remplace"""
    m=np.zeros(I.shape[:2],np.uint8)
    for x0,y0,x1,y1 in R['meches']:
        g=cv2.cvtColor(I[y0:y1,x0:x1],cv2.COLOR_BGR2GRAY); h=np.max([cv2.morphologyEx(g,cv2.MORPH_BLACKHAT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))) for n in(13,27)],0); l=((h>26)&(g<150)).astype(np.uint8); n,e,st,_=cv2.connectedComponentsWithStats(l,connectivity=8); q=np.isin(e,[i for i in range(1,n) if max(st[i,2],st[i,3])>26]); m[y0:y1,x0:x1]|=(q*255).astype(np.uint8)
    m=cv2.dilate(m,np.ones((3,3),np.uint8)); [m.__setitem__((slice(y0,y1),slice(x0,x1)),0) for x0,y0,x1,y1 in R.get('garde',())]; return m   # jamais dans l'œil ni le sourcil
I=etend(I,k); I=bouche_trou(I,poly(I,R['efface'])) if R['efface'] else I
if 'meches' in R: I=bouche_trou(I,meches(I),5)
nue=bouche_trou(I,poly(I,R['marque'])) if R['marque'] else I.copy()
sans=nue.copy()
if 'fard' in R: nue=bouche_trou(nue,poly(nue,R['fard']))
def devoile(I,Q,garde,lo,hi,c0,c1,ombre=1.):
    """une peinture sombre ou verte posée sur la peau : on la relève au ton de la peau d'autour, le grain et le modelé restent. Est peint ce dont l'écart entre deux canaux (c0 - c1) passe sous lo"""
    F=I.astype(np.float32); d=cv2.GaussianBlur(F,(0,0),1.2); w=1-np.clip((d[...,c0]-d[...,c1]-lo)/(hi-lo),0,1); m=poly(I,[Q])>0; g=cv2.GaussianBlur((poly(I,garde)>0).astype(np.float32),(0,0),2.5) if garde else 0; w=cv2.GaussianBlur((w*m).astype(np.float32),(0,0),1.)*(1-g)
    B=lambda X,sg:cv2.GaussianBlur(X.astype(np.float32),(0,0),sg); peau_=((w<.03)&(d[...,2]-d[...,0]>38)&(d.mean(-1)>52)&(k==0)&(B((w>.3),4)<.02)).astype(np.float32); moy=lambda p,sg:B(F*p[...,None],sg)/np.maximum(B(p,sg),1e-4)[...,None]   # dehors : la peau d'autour, étendue par-dessous ; dedans : la teinte moyenne de la peinture
    p=w*(w>.5); r=np.where((B(p,9)>1e-3)[...,None],moy(peau_,30)/np.maximum(moy(p,9),4),1); J=B(F,.6)*np.clip(r,.8,5)*ombre
    return np.clip(F*(1-w[...,None])+J*w[...,None],0,255).astype(np.uint8)
for Q in R.get('voile',()): nue=devoile(nue,*Q)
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
