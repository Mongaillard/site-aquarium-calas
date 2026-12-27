# visages_forme.py : la forme d'une tête, d'après une image de référence à trois vues (face, trois quarts, profil gauche).
#   visages_forme.py corres <image de face> <points.npy> <P.npz>    relie les 478 points de FaceMesh aux sommets du corps (une fois pour toutes)
#   visages_forme.py <orque|mage> [dossier des points]              calcule visages/<nom>.npz : déplacement de chaque sommet, place dans l'image de face et de profil
# Les points de face viennent de FaceMesh (hors de Blender) ; les profondeurs, d'une vingtaine de points relevés sur le profil.
import sys,os; os.environ['PORTRAIT']='1'; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from troupe import *; from orques import VISAGE_ORQUE,CARRURE_ORQUE; from scipy.interpolate import RBFInterpolator; from mathutils.bvhtree import BVHTree
D=f'{S}/visages/'
# profil : (x, z) du contour au milieu du visage, du front au menton ; crâne : son contour, sous les cheveux ; cote : profondeur (x du profil) de points FaceMesh du côté gauche ;
# oreille : (repère, face (x,z), profil (x,z)) ; larg : demi-largeur du crâne de face, par hauteur ; zz : hauteurs du profil -> hauteurs de face (les vues d'une image ne tombent jamais tout à fait d'accord)
REF={'orque':dict(ech=.000445,milieu=314,oeil=(317,1489),zz=((100,105),(227,235),(290,288),(328,317),(400,394),(500,492),(667,657),(700,690)),
  profil=((1443,225),(1425,250),(1408,270),(1400,300),(1405,322),(1402,334),(1388,355),(1378,375),(1368,398),(1372,418),(1392,437),(1385,450),(1375,470),(1371,485),(1378,497),(1360,503),(1354,518),(1358,540),(1357,558),(1342,580),(1333,605),(1334,630),(1350,655)),
  crane=((1443,222),(1462,196),(1486,174),(1522,138),(1560,110),(1600,88),(1660,72),(1720,72),(1782,90),(1836,130),(1884,184),(1914,250),(1925,320),(1920,400),(1908,480),(1897,540)),centre=(1650,330),
  larg=((105,113),(130,147),(160,167),(200,183),(240,190),(280,193)),
  cote={473:1463,263:1492,386:1464,374:1467,362:1468,446:1510,330:1474,280:1474,425:1468,411:1500,352:1600,358:1440,291:1420,334:1415,300:1470,276:1455,336:1403,454:1680,323:1676,361:1668,288:1658,397:1640,365:1590,379:1530,378:1470,400:1420,377:1385,356:1675,389:1640,251:1600,284:1560,332:1520,297:1482,338:1455},
  nez=(59,388,1416,1452),bouche=(78,499,1420),iris=86,cornee=1471,rayon=33,paupiere=(((53,322),(60,316),(72.5,308),(86,303.5),(99,305),(107.5,309),(115,318)),((53,322),(58.5,323.5),(69,326),(83,327),(95,326),(106,323),(115,318))),cou=((500,None,None,1893),(545,204,1760,1890),(590,210,1760,1892),(640,None,None,1903),(700,None,None,1925)),
  oreille=(('pointe',(557,235),(1818,227)),('dos1',(553,298),(1800,300)),('dos2',(537,362),(1775,365)),('lobe',(515,436),(1700,440)),('haut',(505,292),(1690,300)),('bord',(522,268),(1750,268)),('tragus',(503,355),(1690,360)))),
 'mage':dict(ech=.00052,milieu=295,nez=(38,345,1335,1357),iris=66.5,cornee=1366,rayon=27,paupiere=(((32,263),(42,255),(54,250),(67,248),(80,250),(90,256),(98,264)),((32,263),(44,268),(56,271),(68,272),(80,270),(90,267),(98,264))),oeil=(259,1391),zz=((40,40),(225,222),(260,259),(350,350),(428,424),(640,636)),
  profil=((1418,82),(1395,100),(1370,130),(1350,160),(1340,190),(1328,210),(1322,235),(1324,250),(1305,275),(1292,300),(1283,325),(1272,350),(1275,368),(1300,377),(1322,384),(1325,415),(1324,424),(1330,428),(1325,436),(1333,446),(1345,460),(1337,490),(1342,512)),
  crane=((1418,82),(1450,64),(1500,50),(1560,45),(1620,51),(1680,80),(1722,130),(1745,190),(1752,250),(1745,320),(1715,390),(1690,440)),centre=(1560,260),larg=((80,105),(120,132),(170,143),(220,146)),
  cote={473:1364,263:1413,386:1368,374:1370,362:1374,446:1425,330:1380,280:1385,425:1365,411:1400,352:1490,358:1350,291:1365,334:1345,300:1390,276:1375,336:1332,454:1535,323:1525,361:1510,288:1490,397:1465,365:1430,379:1400,378:1380,400:1365,377:1355,356:1525,389:1490,251:1455,284:1425,332:1395,297:1375,338:1358},
  cou=((480,None,None,1697),(520,104,1600,1702),(580,None,None,1712)),oreille=(('pointe',(478,268),(1600,254)),('dos1',(485,300),(1632,290)),('dos2',(476,350),(1612,345)),('lobe',(448,390),(1560,390)),('haut',(445,285),(1558,275)),('bord',(465,271),(1575,258)),('tragus',(440,325),(1545,330))))}
def source(nom,X):
    """la tête de départ : humaine, avec ses oreilles, son nez et son cou ; et le corps auquel la nouvelle tête est destinée"""
    if nom=='orque':
        garde=[(n,k) for n,k in VISAGE_ORQUE if n.startswith(('neck/','ears/','nose/'))]; A=anatomie(1.,.72,.30,details=garde+list(CARRURE_ORQUE)); grossir(A,'head',1.13); [grossir(A,'hand_'+c,1.36) for c in 'lr']; return A,corps_orque(X,ref=False)
    return corps_mage(X),corps_mage(X)
def corres(img,pts,npz):
    from PIL import Image; X=matieres_tenues(); w,h=Image.open(img).size; q=np.load(pts); d=np.load(npz); P,e=d['P'],d['e']; A=corps_mage(X); F=[f for g,f in A['F'] if g=='body']; bv=BVHTree.FromPolygons([V(p) for p in P],F); k=.46*1.2/h; Z=np.full(len(q),-1); i=A['N'].index('head')
    for j,(x,y,_) in enumerate(q):
        a=np.array([(x-w/2)*k,-1,e[2]-.03-(y-h/2)*k]); r=bv.ray_cast(V(a),V((0,1,0)))
        for _ in range(14):   # au bord du visage, un point tombe parfois à côté : on le ramène vers le milieu
            if r[0] is not None and r[0][1]<e[1]+.115: break
            a[0]*=.975; r=bv.ray_cast(V(a),V((0,1,0)))
        if r[0] is None: continue
        f=F[r[2]]; Z[j]=f[int(np.argmin([np.linalg.norm(P[v]-np.array(r[0])) for v in f]))]
    np.save(D+'corres.npy',Z); print('corres',(Z>=0).sum(),'points sur',len(Z))
PAUP={33,7,163,144,145,153,154,155,133,173,157,158,159,160,161,246,263,249,390,373,374,380,381,382,362,398,384,385,386,387,388,466,*range(468,478)}   # paupières et iris de FaceMesh
BORD={454,323,361,288,356,389,397,352,365}   # le contour du visage : sa place de profil est trop incertaine, on laisse la joue filer d'elle-même vers l'oreille
def forme(nom,ou):
    R=REF[nom]; X=matieres_tenues(); matieres_orques(X); A,C=source(nom,X); P=A['P']; I=A['I']; s=R['ech']; N=A['N']; tete=A['W'][:,N.index('head')]; cou=A['W'][:,N.index('neck_01')]; Q0=C['P']; e=Q0[I['helper-l-eye']].mean(0); e0=P[I['helper-l-eye']].mean(0); body=I['body']; P=P+(np.array([0,e[1],e[2]])-np.array([0,e0[1],e0[2]]))*np.clip(tete+cou*.5,0,1)[:,None]
    xz=lambda u,v:((u-R['milieu'])*s,e[2]-(v-R['oeil'][0])*s); y_=lambda u:e[1]+(u-R['oeil'][1])*s; zf=lambda v:(lambda q:np.interp(v,q[:,0],q[:,1]))(np.array([np.array(R['zz'][0])-400,*R['zz'],np.array(R['zz'][-1])+400],float)); K=np.load(D+'corres.npy'); q=np.load(f'{ou}/{nom}-f.npy')
    # x et z, de face : les points de FaceMesh, rendus symétriques à moitié (un visage peint ne l'est jamais tout à fait)
    F=[f for g_,f in A['F'] if g_=='body']; bv=BVHTree.FromPolygons([V(p) for p in P],F); src=[];but=[]; vus=set(); caches=[]
    def cache(v): h=bv.ray_cast(V((P[v,0],-1,P[v,2])),V((0,1,0))); return h[0] is not None and P[v,1]-h[0][1]>.007   # un sommet caché derrière la peau (dedans de la bouche, de l'orbite) ne vaut rien comme repère
    for j,v in enumerate(K):
        if v<0 or v in vus: continue
        if 'nez' in R and abs(q[j,0]-R['milieu'])>.55*R['nez'][0] and abs(q[j,0]-R['milieu'])<R['nez'][0]*1.45 and R['nez'][1]-34<q[j,1]<R['nez'][1]+40: continue
        if j in PAUP and 'paupiere' in R or j in(61,291,76,306,62,292,78,308,57,287,185,409,146,375,95,324,191,415,184,408,183,407,96,325,77,307,40,270) and 'bouche' in R and abs(q[j,0]-R['milieu'])>R['bouche'][0]*.80 or cache(v): caches.append(j); continue
        vus.add(v); src.append(P[v]); but.append(xz(*q[j,:2]))
    # posés à la main (de face, puis profondeur sur le profil) : le coin de la bouche, l'aile du nez et son pli, le bord des paupières
    dep=lambda n:(lambda t_:(cible(t_,n,1),t_)[1])(np.zeros((len(P),3))); my=[]
    def main_(v,u,h,p):
        for m in(1,-1): w_=P[v]*[m,1,1]; src.append(w_); but.append((m*u*s,xz(0,h)[1])); my.append((w_,y_(p)))
    if 'nez' in R:
        l_,h_,p_,cr_=R['nez']; t_=dep('nose/nose-flaring-incr')[:,0]; main_(int(np.argmax(np.where(P[:,0]>0,t_,0))),l_-4,h_,p_); t_=np.abs(dep('nose/nose-scale-horiz-incr')[:,0]); nz_=[v for v in body if t_[v]>.8*t_.max() and P[v,0]>0]; main_(nz_[np.argmax(P[nz_,0])],l_+5,h_+4,cr_)
    if 'bouche' in R:
        t_=np.abs(dep('mouth/mouth-scale-horiz-incr')[:,0]); t_[[v for v in range(len(P)) if v not in set(body)]]=0; cx_=np.array([v for v in body if t_[v]>.9*t_.max() and P[v,0]>0]); c_=P[cx_].mean(0); b_=np.array([v for v in body if P[v,0]>0 and t_[v]>.3*t_.max() and not cache(v)]); v=b_[np.argmin(np.abs(P[b_,0]-c_[0])+np.abs(P[b_,2]-c_[2]))]; print('coin de la bouche',((P[v]-e)*1000).round(),'->',np.round(np.array(R['bouche'][:2])*s*1000)); main_(v,*R['bouche'])
    if 'paupiere' in R:   # le bord de l'ouverture : on le cherche autour du globe, on le pose sur le contour peint
        G=P[I['helper-l-eye']]; E_=G.mean(0); re=(G.max(0)-G.min(0))[2]/2; haut_,bas_=np.array(R['paupiere'][0]),np.array(R['paupiere'][1]); bord=[]
        for t in np.linspace(0,2*pi,32,endpoint=False):
            for k in np.linspace(.15,1.9,60):
                c_=E_+np.array([cos(t)*k*re,0,math.sin(t)*k*re]); h=bv.ray_cast(V((c_[0],-1,c_[2])),V((0,1,0)))
                if h[0] is not None and (h[0][1]<E_[1]-math.sqrt(max(0,1-k*k))*re-.0002):
                    f_=F[h[2]]; bord.append(f_[int(np.argmin([np.linalg.norm(P[v]-np.array(h[0])) for v in f_]))]); break
        bord=np.unique(bord); x0,x1=P[bord,0].min(),P[bord,0].max(); vi,ve=bord[np.argmin(P[bord,0])],bord[np.argmax(P[bord,0])]; r_=R['rayon']; cz=R['oeil'][0]; print('paupière',len(bord),'sommets, ouverture (mm)',((x1-x0)*1000).round(1),((P[bord,2].max()-P[bord,2].min())*1000).round(1))
        for v in bord:
            t=(P[v,0]-x0)/(x1-x0); lig=P[vi,2]*(1-t)+P[ve,2]*t; arc=haut_ if P[v,2]>lig else bas_; u=arc[0,0]*(1-t)+arc[-1,0]*t; h_=np.interp(u,arc[:,0],arc[:,1]); ro=math.hypot(u-R['iris'],h_-cz); main_(v,u,h_,R['cornee']+r_-math.sqrt(max(0,(r_+2.5)**2-ro**2)))
    src,but=np.array(src),np.array(but); mil=np.abs(src[:,0])<.004; but[mil,0]*=.2
    g=np.concatenate([src,src*[-1,1,1]]); b=np.concatenate([but,but*[-1,1]]); 
    # les oreilles et le crâne
    F=[f for g_,f in A['F'] if g_=='body']; T_=np.array([v for v in body if tete[v]>.9]); L_=T_[P[T_,0]>.035]
    if nom=='orque': o=L_[P[L_,0]>P[L_,0].max()-.030]; np.save(D+'oreille.npy',o)   # chez l'orque l'oreille se détache bien : ses sommets servent à toutes les têtes
    else: o=np.load(D+'oreille.npy')
    cy=P[o,1]; zo=P[o,2]; O_={}
    bv=BVHTree.FromPolygons([V(p) for p in P],F); tip=o[np.argmax(zo)]; lob=o[np.argmin(zo)]; O_['pointe']=tip; O_['lobe']=lob; pt,pl=P[tip],P[lob]; dos=lambda t:(lambda z:o[np.argmax(np.where(np.abs(P[o,2]-z)<.006,P[o,1],-9.))])(pt[2]*(1-t)+pl[2]*t); av=lambda t:(lambda z:o[np.argmin(np.where(np.abs(P[o,2]-z)<.006,P[o,1],9.))])(pt[2]*(1-t)+pl[2]*t); O_['dos1']=dos(.30); O_['dos2']=dos(.62); O_['bord']=av(.16); O_['haut']=av(.34); O_['tragus']=av(.62)
    es,eb,ey=[],[],[]
    for n,f,p in R['oreille']: v=O_[n]; es.append(P[v]); eb.append(xz(*f)); ey.append(y_(p[0])); print(n,(P[v]-e).round(3),'->',(round(eb[-1][0],3),round(ey[-1]-e[1],3),round(eb[-1][1]-e[2],3)))
    M_=T_[(np.abs(P[T_,0])<.004)&(P[T_,2]>e[2]+.045)|(np.abs(P[T_,0])<.004)&(P[T_,1]>e[1]+.10)&(P[T_,2]>e[2]-.085)]; c0=np.array([e[1]+(R['centre'][0]-R['oeil'][1])*s*.98,e[2]+.0]); cr=np.array([(x,zf(z)) for x,z in R['crane']]); cw=np.stack([y_(cr[:,0]),xz(0,cr[:,1])[1]],1)-c0; ang=np.unwrap(np.arctan2(cw[:,1],-cw[:,0])); ray=np.linalg.norm(cw,axis=1)
    cs,cb=[],[]
    for v in M_:
        d=P[v,1:]-c0; a=np.arctan2(d[1],-d[0]); a=a if a>-1.2 else a+2*pi
        if ang.min()<=a<=ang.max(): r=np.interp(a,ang,ray); cs.append(P[v]); cb.append(c0+np.array([-cos(a),math.sin(a)])*r)
    cs,cb=np.array(cs),np.array(cb); ls,lb=[],[]
    for z,l in R['larg']:
        zw=xz(0,z)[1]; zs=e[2]+(zw-e[2])*(P[T_,2].max()-e[2])/max(cb[:,1].max()-e[2],1e-6); r=T_[(np.abs(P[T_,2]-zs)<.008)&(P[T_,0]>0)]; print('crâne',z,len(r)); v=r[np.argmax(P[r,0])]; ls.append(P[v]); lb.append((l*s,zw))
    ks,kb,ky=[],[],[]   # le cou : par hauteur, sa demi-largeur de face, son devant et sa nuque de profil
    B_=np.array([v for v in body if e[2]-.26<P[v,2]<e[2]-.04 and abs(P[v,0])<.13])
    for z,l,ce,nu in R.get('cou',()):   # hauteur (px de face), demi-largeur, profondeur du point le plus large, nuque
        zw=xz(0,z)[1]; r=B_[np.abs(P[B_,2]-zw)<.007]
        if nu: mi=r[np.abs(P[r,0])<.012]; v=mi[np.argmax(P[mi,1])]; ks.append(P[v]*[0,1,1]); kb.append((0,zw)); ky.append(y_(nu))
        r2=r[(P[r,1]>e[1]+.085)&(P[r,0]>0)&(P[r,0]<.10)&(cou[r]>.35)]
        if l and len(r2): 
            v=r2[np.argmax(P[r2,0])]; print('cou',z,(P[v]-e).round(3),'->',round(l*s,3),round(y_(ce)-e[1],3))
            for sg in(1,-1): ks.append(P[v]*[sg,1,1]); kb.append((sg*l*s,zw)); ky.append(y_(ce))
    ls,lb,es,eb=map(np.array,(ls,lb,es,eb)); ks,kb,ky=np.array(ks).reshape(-1,3),np.array(kb).reshape(-1,2),np.array(ky); sy=lambda a:a*[-1,1,1]; sb=lambda a:a*[-1,1]
    Sx=np.concatenate([g,es,sy(es),cs,ls,sy(ls),ks]); Bx=np.concatenate([b,eb,sb(eb),np.stack([0*cb[:,0],cb[:,1]],1),lb,sb(lb),kb]); Sx,u=np.unique(Sx.round(6),axis=0,return_index=True); Bx=Bx[u]; fx=RBFInterpolator(Sx,Bx-Sx[:,[0,2]],kernel='thin_plate_spline',smoothing=2e-6,neighbors=None)
    # y, de profil : le contour du milieu, les points du côté, les oreilles, le crâne
    pr=np.array([(x,zf(z)) for x,z in R['profil']]); ms=[];mb=[]
    for j in(10,151,9,8,168,6,197,195,5,4,1,19,94,2,164,0,11,12,13,14,15,16,17,18,200,199,175): v=K[j]; ms.append(P[v]); mb.append(y_(np.interp(q[j,1],pr[:,1],pr[:,0])))
    for j,x in R['cote'].items():
        v=K[j]
        if v<0 or j in caches or j in BORD: continue
        k=.0275/.0275; y=y_(x); ms+=[P[v],P[v]*[-1,1,1]]; mb+=[y,y]
    print('écartés',caches); ms+=[a for a,_ in my]; mb+=[b_ for _,b_ in my]
    Sy=np.concatenate([np.array(ms),es,sy(es),cs,ks]); By=np.concatenate([np.array(mb),ey,ey,cb[:,0],ky]); Sy,u=np.unique(Sy.round(6),axis=0,return_index=True); By=By[u]; fy=RBFInterpolator(Sy,(By-Sy[:,1])[:,None],kernel='thin_plate_spline',smoothing=1e-5)
    pres=1-st(np.abs(P[:,0]),.105,.150); w=pres*st(P[:,2],e[2]-.255,e[2]-.165)*(st(tete+cou,.05,.4) if nom!='orque' else 1); wi=pres*st(P[:,2],e[2]-(.205 if nom=='orque' else .235),e[2]-(.135 if nom=='orque' else .150)); H=np.nonzero(w>0)[0]; N_=P.copy(); d=np.zeros_like(P); d[H][:,:]=0; dx=fx(P[H]); d[H,0]=dx[:,0]; d[H,2]=dx[:,1]; d[H,1]=fy(P[H])[:,0]; Nv=P+d
    # l'oreille : une feuille. On garde le creux et l'épaisseur du modèle de part et d'autre de son plan, et l'on pose ce plan sur celui de l'image
    ro=np.array([(y_(p_[0]),xz(0,zf(p_[1]))[1],1,(f_[0]-R['milieu'])*s) for _,f_,p_ in R['oreille']]); pl_=np.linalg.lstsq(ro[:,:3],ro[:,3],rcond=None)[0]; miroir=np.array([int(np.argmin(np.linalg.norm(P-P[v]*[-1,1,1],axis=1))) for v in o])
    for co_,m in((o,1),(miroir,-1)): B1=np.c_[P[co_][:,1:],np.ones(len(co_))]; ps=np.linalg.lstsq(B1,P[co_,0]*m,rcond=None)[0]; dl_=P[co_,0]*m-B1@ps; k_=st(P[co_,0]*m,.052,.066) if nom=='orque' else st(P[co_,0]*m,.046,.056); av_=y_(dict((n_,p_[0]) for n_,_,p_ in R['oreille'])['haut']); k_=k_*st(Nv[co_,1],av_+.001,av_+.013); vx=np.c_[Nv[co_][:,1:],np.ones(len(co_))]@pl_+dl_*.85; Nv[co_,0]=m*(Nv[co_,0]*m*(1-k_)+vx*k_)
    # derrière la mâchoire et sous l'oreille, on lisse : le cou s'élargit sans pli
    m_=st(cou,.10,.40)*st(P[:,1],e[1]+.045,e[1]+.075)*st(P[:,2],e[2]-.25,e[2]-.20)*(1-st(P[:,2],e[2]-.085,e[2]-.060)); m_[o]=0; ar=np.array(sorted({tuple(sorted((f_[a],f_[(a+1)%len(f_)]))) for f_ in F for a in range(len(f_))})); dg=np.bincount(ar.ravel(),minlength=len(P)); m_[dg==0]=0; dg[dg==0]=1   # (un point sans voisin — ceux qui taillent les habits — ne bouge pas)
    for _ in range(14): mo=np.zeros_like(Nv); np.add.at(mo,ar[:,0],Nv[ar[:,1]]); np.add.at(mo,ar[:,1],Nv[ar[:,0]]); Nv+=.6*m_[:,None]*(mo/dg[:,None]-Nv)
    if nom=='orque':   # l'encolure de taureau : plus bas que l'oreille, la nuque est aussi large que la mâchoire
        zs_=np.array([xz(0,z)[1] for z in(720,650,600,550,505,465)]); oo=np.zeros(len(P),bool); oo[o]=oo[miroir]=True; kk=np.interp(Nv[:,2],zs_,[1,1.18,1.26,1.20,1.11,1.])
        ma=(1-st(np.abs(Nv[:,0]),.085,.135))*np.maximum(st(P[:,1],e[1]+.040,e[1]+.085),st(-Nv[:,2],-zs_[3],-zs_[2]))*st(cou+tete,.05,.5); ma[oo]=0; Nv[:,0]*=1+(kk-1)*ma
    delta=(Nv-Q0)*w[:,None]; F_=Q0+delta
    # la place de chaque sommet dans les deux images
    uf=np.stack([R['milieu']+F_[:,0]/s,R['oeil'][0]-(F_[:,2]-e[2])/s],1); zi=lambda v:(lambda q:np.interp(v,q[:,1],q[:,0]))(np.array([np.array(R['zz'][0])-400,*R['zz'],np.array(R['zz'][-1])+400],float)); up=np.stack([R['oeil'][1]+(F_[:,1]-e[1])/s,zi(uf[:,1])],1)
    print('écart de face (px)',np.abs(fx(Sx)+Sx[:,[0,2]]-Bx).mean()/s,'profil',np.abs(fy(Sy)[:,0]+Sy[:,1]-By).mean()/s,'déplacé (mm)',np.linalg.norm(delta[H],axis=1).mean()*1000); np.savez_compressed(D+nom+'.npz',delta=delta.astype('f4'),face=uf.astype('f4'),profil=up.astype('f4'),w=wi.astype('f4'),tete=1.13 if nom=='orque' else 1.12)
if __name__=='__main__':
    if sys.argv[1]=='corres': corres(*sys.argv[2:5])
    else: forme(sys.argv[1],sys.argv[2])
