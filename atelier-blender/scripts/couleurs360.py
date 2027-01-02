# couleurs360.py <nom> [nom…] : le modèle léger reprend, morceau par morceau, les couleurs de ses planches (jeu/assets/troupes), celles que le joueur connaît.
#   Cuits de face sous un ciel large, un bronze, un acier poli ou un cuir ciré ne montrent que le reflet du ciel : rosés, blancs, délavés. Vus de la caméra du jeu, ils ne l'ont jamais.
#   On dessine le modèle dans la pose et sous l'angle de chaque image des planches ; chaque point de sa peinture sait ainsi la couleur qu'il devrait avoir. Le rapport, moyenné sur ce qui est
#   proche et de même couleur (GRAIN centimètres), corrige la peinture ; le détail reste celui de la cuisson. Une étoffe du camp n'y prend que la clarté : sa teinte est celle du joueur.
#   DOSSIER ; GRAIN=3.2 RELIEF=2.8 ; QUALITE=88 ; TEINTE=1 : ne rend que leur teinte aux clairs d'un modèle déjà corrigé ; ESSAI=<dossier> : y écrit l'image au lieu de remplacer celle du modèle
import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import numpy as np; from PIL import Image; from scipy import ndimage as nd; from scipy.spatial import cKDTree
from regarde360 import lit,pose; from dessin360 import regard,trame,SOLEIL; from compare360 import ELEV_
BASE=f'{os.path.dirname(os.path.dirname(os.path.abspath(__file__)))}/../jeu/assets'
ENGIN=lambda nom:any(x in nom for x in('belier','catapulte','lance-rocs','canon'))
GRANDES=('hydre','mor-dragon','mage-dragon','sam-dragon','jun-serpent','sol-chacal','sol-sphinx'); GESTES=('marche','repos','attaque','touche','construire','porter','bois')
def releve_(m,nom,K=4,cote=256,gestes=GESTES,note=None,camp=None):
    """(voulu, peint, combien, clartés voulues : leur carré) par case de la peinture (cote × cote) : ce que montrent les planches là où le modèle montre cette case, la lumière du jeu retirée ; note(cases, couleurs) : à qui veut les voir une à une ; camp : un tableau où compter les fois où la planche y marque l'étoffe du camp (opacité paire)"""
    t=json.load(open(f'{BASE}/troupes/{nom}.json'))['clips']; img=m['image'].astype(float); h_,l_=img.shape[:2]; V=np.zeros((cote*cote,3)); H=V.copy(); C=np.zeros(cote*cote); Q=C.copy(); s=2
    for g in gestes:
        if g not in m['r']['gestes'] or g not in t: continue
        n=m['r']['gestes'][g][1]; bo=m['r']['gestes'][g][3]; c=t[g]; N,w,h=c['images'],c['cellW'],c['cellH']; P_=np.asarray(Image.open(f'{BASE}/troupes/{nom}-{g}.webp').convert('RGBA')).astype(float); col=c.get('colonnes',[dict(x=j*w,l=w,ancre=w//2) for j in range(5)])
        for k in range(5):
            x0,l,an=col[k]['x'],col[k]['l'],col[k]['ancre']; d,u,f=regard(-45*k,ELEV_)
            for i in sorted({int(x) for x in np.linspace(0,N-(N/K if bo else 1),K)}):
                P,no=pose(m,g,i*n/N if bo else i*(n-1)/max(1,N-1)); px=51.3*m['r']['echelle']*s; X=P@d*px+an*s; Y=c['ancreY']*s-P@u*px; F,W=trame(np.stack([X,Y],1),P@f,m['T'],l*s,h*s); q=P_[i*h:i*h+h,x0:x0+l]; plein=nd.binary_erosion(q[...,3]>200,iterations=1).repeat(s,0).repeat(s,1); vu=(F>=0).reshape(h*s,l*s); vu=nd.binary_erosion(vu,iterations=2)&plein
                v=np.nonzero(vu.ravel())[0]
                if not len(v): continue
                T=m['T'][F[v]]; b=W[v]; a=(no[T]*b[...,None]).sum(1); a/=np.maximum(np.linalg.norm(a,axis=1,keepdims=True),1e-9); jour=.66+.54*np.maximum(a@SOLEIL,0)+.06*a[:,1]; uv=(m['uv'][T]*b[...,None]).sum(1); x=np.clip((uv[:,0]*l_).astype(int),0,l_-1); y=np.clip((uv[:,1]*h_).astype(int),0,h_-1)
                voulu=np.stack([nd.zoom(q[...,e],s,order=1,mode='nearest',grid_mode=True) for e in range(3)],2).reshape(-1,3)[v]/jour[:,None]; r=(y*cote//h_)*cote+x*cote//l_
                if note: note(r,voulu)
                if camp is not None: camp+=np.bincount(r,(q[...,3]%2==0).repeat(s,0).repeat(s,1).ravel()[v],cote*cote)
                for e in range(3): V[:,e]+=np.bincount(r,voulu[:,e],cote*cote); H[:,e]+=np.bincount(r,img[y,x,e],cote*cote)
                C+=np.bincount(r,minlength=cote*cote); Q+=np.bincount(r,np.minimum(voulu.mean(1),255)**2,cote*cote)
    return V,H,C,Q
RELIEF=float(os.environ.get('RELIEF','2.8'))
def places_(m,cote):
    """où est, sur le modèle, chaque case de la peinture : (la case est peinte, sa place en mètres)"""
    X=m['uv']*cote; F,W=trame(X,np.zeros(len(X)),m['T'],cote,cote); G,U=trame(X*[1,-1]+[0,cote],np.zeros(len(X)),m['T'],cote,cote); G=G.reshape(cote,cote)[::-1].ravel(); U=U.reshape(cote,cote,3)[::-1].reshape(-1,3); F,W=np.where(F>=0,F,G),np.where((F>=0)[:,None],W,U)      # (une facette, à l'endroit ou à l'envers dans la peinture)
    return F>=0,(m['P'][m['T'][np.maximum(F,0)]]*W[...,None]).sum(1)
def lab(c):
    c=np.clip(c/255,0,1); c=np.where(c>.04045,((c+.055)/1.055)**2.4,c/12.92); x=c@np.array([[.4124,.3576,.1805],[.2126,.7152,.0722],[.0193,.1192,.9505]]).T/[.9505,1,1.089]; f=np.where(x>.008856,np.cbrt(x),7.787*x+16/116); return np.stack([116*f[...,1]-16,500*(f[...,0]-f[...,1]),200*(f[...,1]-f[...,2])],-1)
def borne(x):
    """une couleur plus claire que le papier baisse d'un seul tenant : rabotée canal par canal, elle perd sa teinte (un cristal bleu glacé devient blanc, puis gris à l'ombre)"""
    return np.maximum(x*(255/np.maximum(x.max(-1,keepdims=True),255)),0)
def leve_lueurs(nom,D,vers,m,petit,cote):
    """une pierre qui luit garde son éclat de quelque côté qu'on tourne l'homme : le jeu ombre d'après l'orientation des surfaces, la sienne regarde donc le ciel. On la reconnaît à ce que les planches la montrent, teintée, bien plus claire que le papier. Rend sa place dans la peinture, ou None"""
    V,H,C,_=releve_(m,nom,cote=cote); T=V/np.maximum(C,1)[:,None]; x=T.max(1); but=borne(T); ecart=(but.max(1)-but.min(1))/np.maximum(but.max(1),1); luit=((C>=2)&(petit[:,3]>=215)&(x>290)&(ecart>.10)&(petit[:,:3].min(1)>225)).reshape(cote,cote)
    G,n=nd.label(nd.binary_opening(luit,iterations=2)); luit=np.isin(G,1+np.nonzero(np.bincount(G.ravel(),minlength=n+1)[1:]>=60)[0]) if n else G>0; luit=nd.binary_dilation(luit,iterations=2); c=np.clip((m['uv']*cote).astype(int),0,cote-1); s=np.nonzero(luit[c[:,1],c[:,0]])[0]      # (les coins de la pierre tiennent aussi à sa monture : elle en prend un peu d'éclat)
    if not len(s): return None
    import zlib; r=m['r']; o=np.frombuffer(zlib.decompress(open(f'{D}/{nom}.bin','rb').read()),np.uint8).copy(); d=10*r['n']+3*r['i']+8*r['n']; o[d:d+3*r['n']].reshape(3,-1)[:,s]=np.array([[0],[127],[0]],np.uint8); open(f'{vers}/{nom}.bin','wb').write(zlib.compress(o.tobytes(),9)); print(nom,'sommets qui luisent :',len(s)); return luit.ravel()
def rend_teinte(nom,D,sortie=None,qualite=88):
    """un modèle dont la peinture a déjà été rabotée : là où les planches demandent plus clair que le papier, il reprend leur teinte. Rend la part de la peinture reprise"""
    m=lit(nom,D); cote=256; img=m['image'].astype(float); p=img.shape[0]//cote; petit=img.reshape(cote,p,cote,p,4).mean((1,3)).reshape(-1,4)
    luit=leve_lueurs(nom,D,sortie or D,m,petit,cote)
    if luit is not None:
        m=lit(nom,sortie or D); m['image']=img
    V,H,C,_=releve_(m,nom,cote=cote); T=V/np.maximum(C,1)[:,None]; k=np.clip((T.max(1)-225)/30,0,1)*np.clip((petit[:,:3].max(1)-215)/25,0,1)*(C>=2)*(petit[:,3]>=215); but=borne(T)
    if luit is not None: k=np.where(luit&(C>=2)&(petit[:,3]>=215),1.,k)
    ecart=np.abs(but/np.maximum(but.max(1,keepdims=True),1)-petit[:,:3]/np.maximum(petit[:,:3].max(1,keepdims=True),1)).max(1); k*=np.clip((ecart-.03)/.05,0,1); q=k.reshape(cote,cote); q=nd.gaussian_filter(nd.grey_opening(q,3),.7); R=np.clip(but/np.maximum(petit[:,:3],1),.45,1.25).reshape(cote,cote,3); n=nd.gaussian_filter(k.reshape(cote,cote),1.2)
    R=np.stack([nd.gaussian_filter(R[...,e]*k.reshape(cote,cote),1.2)/np.maximum(n,1e-6) for e in range(3)],2); R=1+(np.where(n[...,None]>1e-3,R,1)-1)*q[...,None]; G=np.stack([nd.zoom(R[...,e],p,order=1,mode='nearest',grid_mode=True) for e in range(3)],2); B=img.copy(); B[...,:3]=borne(B[...,:3]*G)
    Image.fromarray(B.round().astype(np.uint8),'RGBA').save(f'{sortie or D}/{nom}.webp',quality=qualite,method=6,exact=True); return round(float((q>.5).mean()),4)
def rend_lueurs(nom,D,sortie=None,qualite=88):
    """la lumière verte des Sans-Repos qui passe entre deux planches (le cercueil) : trop fine et trop vive pour la correction d'ensemble, elle se reprend point par point sur les planches"""
    m=lit(nom,D); cote=256; img=m['image'].astype(float); p=img.shape[0]//cote; V,H,C=releve_(m,nom,cote=cote)[:3]; T=borne(V/np.maximum(C,1)[:,None]); petit=img.reshape(cote,p,cote,p,4).mean((1,3)).reshape(-1,4)
    k=(C>=2)*(petit[:,3]>=215)*np.clip((T[:,1]/np.maximum(T[:,0],1)-1.08)/.12,0,1)*np.clip((T[:,1]/np.maximum(T[:,2],1)-1.03)/.10,0,1)*np.clip((T[:,1]-85)/45,0,1)*np.clip((T[:,1]/np.maximum(petit[:,1],1)-1.15)/.35,0,1)
    z=lambda x:nd.zoom(x.reshape(cote,cote),p,order=1,mode='nearest',grid_mode=True); K=z(k)[...,None]; n=np.maximum(z(k),1e-3); but=np.stack([z(T[:,e]*k)/n for e in range(3)],2); B=img.copy(); B[...,:3]=B[...,:3]*(1-K)+borne(but*1.12)*K
    Image.fromarray(np.clip(B,0,255).round().astype(np.uint8),'RGBA').save(f'{sortie or D}/{nom}.webp',quality=qualite,method=6,exact=True); return round(float((k>.5).mean()),4)
def repeint(nom,D,tete=None,sortie=None,qualite=88,part=.85,cote=512):
    """un géant se voit de si près que sa peinture, cuite sur des poils et des mèches simplifiés, grouille : là où les planches sont sûres d'elles, ce sont elles qui le peignent ; sa tête (l'os `tete`) en entier, ce qu'elles n'ont pas vu prenant la couleur de ce qu'elles ont vu à côté. (Pour un homme, plus petit, on n'y gagne rien.)"""
    from scipy.spatial import cKDTree
    m=lit(nom,D); V,_,C,Q=releve_(m,nom,K=5,cote=cote); n=np.maximum(C,1); T=V/n[:,None]; B=borne(T); sd=np.sqrt(np.maximum(Q/n-np.minimum(T.mean(1),255)**2,0)); img=m['image'].astype(float); p=img.shape[0]//cote; z=lambda x:nd.zoom(x,p,order=1,mode='nearest',grid_mode=True)
    def pose_(but,k,flou,detail):
        g=img[...,:3].mean(2); fin=np.clip(g-nd.gaussian_filter(g,flou),-45,45)[...,None]*detail; K=z(k)[...,None]; img[...,:3]=img[...,:3]*(1-K)+(np.stack([z(but[...,e]) for e in range(3)],2)+fin)*K
    k=(np.clip((C-1.5)/2,0,1)*np.clip(1.4-sd/38,0,1)).reshape(cote,cote)*(nd.uniform_filter((C>=2).reshape(cote,cote).astype(float),3)>.5); w=nd.gaussian_filter(k,.7); pose_(np.stack([nd.gaussian_filter(B[:,e].reshape(cote,cote)*k,.7)/np.maximum(w,1e-4) for e in range(3)],2),np.minimum(w,k)*part,2.,.45)
    if tete is not None:
        X=m['uv']*cote; F,W=trame(X,np.zeros(len(X)),m['T'],cote,cote); G,U=trame(X*[1,-1]+[0,cote],np.zeros(len(X)),m['T'],cote,cote); G=G.reshape(cote,cote)[::-1].ravel(); U=U.reshape(cote,cote,3)[::-1].reshape(-1,3); F,W=np.where(F>=0,F,G),np.where((F>=0)[:,None],W,U); f=m['T'][np.maximum(F,0)]
        h=(F>=0)*((((m['at']==tete)*m['pa']).sum(1))[f]*W).sum(1); P=(m['P'][f]*W[...,None]).sum(1); vu=(C>=3)&(h>.3); a=np.nonzero(h>.05)[0]; d,i=cKDTree(P[vu]).query(P[a],k=12,distance_upper_bound=.2); ok=np.isfinite(d); g=np.exp(-(np.where(ok,d,9)/np.where(vu[a],.006,.02)[:,None])**2)+1e-9*ok
        but=np.zeros((cote*cote,3)); but[a]=(B[vu][np.minimum(i,vu.sum()-1)]*g[...,None]).sum(1)/np.maximum(g.sum(1),1e-12)[:,None]; k=np.zeros(cote*cote); k[a]=ok.any(1)*np.clip((h[a]-.05)/.4,0,1); k=k.reshape(cote,cote); l,e=nd.distance_transform_edt(k<=0,return_indices=True); k=np.where(k>0,k,k[e[0],e[1]]*(l<=3)*(F.reshape(cote,cote)<0)); pose_(but.reshape(cote,cote,3)[e[0],e[1]],k,3.,.30)
    Image.fromarray(np.clip(img,0,255).round().astype(np.uint8),'RGBA').save(f'{sortie or D}/{nom}.webp',quality=qualite,method=6,exact=True)
def retouche(nom,D,sortie=None,qualite=88,cote=256,seuil=13.,pic=24.,aire=14):
    """une plaque de la peinture, d'un seul tenant, loin de ce que montrent les planches (le bord d'un tapis de selle que la cuisson a pris dans les poils de la bête) : elle reprend leur couleur, et redevient du camp si elles la montrent bleue. Rend le nombre de plaques reprises"""
    m=lit(nom,D); V,_,C,Q=releve_(m,nom,K=6,cote=cote); n=np.maximum(C,1); T=borne(V/n[:,None]).reshape(cote,cote,3); img=m['image'].astype(float); p=img.shape[0]//cote; pt=img.reshape(cote,p,cote,p,4).mean((1,3)); C=C.reshape(cote,cote); vu=C>=2; sd=np.sqrt(np.maximum(Q/n-np.minimum((V/n[:,None]).mean(1),255)**2,0)).reshape(cote,cote)
    f=lambda x,s=1.5:np.stack([nd.gaussian_filter(x[...,e]*vu,s)/np.maximum(nd.gaussian_filter(vu*1.,s),1e-3) for e in range(x.shape[-1])],2); d=np.linalg.norm((lab(f(pt[...,:3]))-lab(f(T)))*[.6,1,1],axis=-1)*vu*(sd<60); la,nb=nd.label(d>seuil); i=np.arange(1,nb+1)
    if not nb: return 0
    bon=i[(nd.maximum(d,la,i)>pic)&(nd.sum(vu,la,i)>=aire)&(nd.maximum(nd.distance_transform_edt(la>0),la,i)>=2)]      # (un filet d'un point de large est un bord mal visé, pas une tache)
    if not len(bon): return 0
    dit_=os.environ.get('BAVARD') and print('plaques (cases) :',sorted((int(x) for x in nd.sum(vu,la,bon)),reverse=True),flush=True)
    k=nd.binary_dilation(np.isin(la,bon),iterations=2)&vu; q=lambda x:x[tuple(nd.distance_transform_edt(~vu,return_distances=False,return_indices=True))]; z=lambda x:nd.zoom(x,p,order=1,mode='nearest',grid_mode=True); K=z(np.clip(nd.gaussian_filter(q(k*1.),1.)*1.6,0,1))[...,None]; but=np.stack([z(q(f(T,.6))[...,e]) for e in range(3)],2)
    g=img[...,:3].mean(2); grain=np.clip(g-nd.gaussian_filter(g,2.),-16,16)[...,None]*.5; B=(but[...,2]-np.maximum(but[...,0],but[...,1]))/np.maximum(but.max(-1),40.); camp=pt[...,3][vu&(pt[...,3]<200)]; a=np.where(B>.17,np.median(camp) if len(camp)>20 else 255.,255.)[...,None]
    img[...,:3]=img[...,:3]*(1-K)+(but+grain)*K; img[...,3:]=np.where(K>.5,a,img[...,3:]); Image.fromarray(np.clip(img,0,255).round().astype(np.uint8),'RGBA').save(f'{sortie or D}/{nom}.webp',quality=qualite,method=6,exact=True); return len(bon)
def peigne(nom,D,sortie=None,qualite=88,garde=.4,seuil=9.):
    """un pelage gris cuit poil à poil (le loup des orques) : sur un modèle léger il ne reste qu'un semis de points noirs et blancs, que les planches ne montrent pas. Là où la peinture grouille, le grain est adouci ; les contours restent (médiane). Rend la part de la peinture adoucie"""
    I=Image.open(f'{D}/{nom}.webp').convert('RGBA'); img=np.asarray(I).astype(float); g=img[...,:3].mean(2); m=np.stack([nd.median_filter(img[...,e],5) for e in range(3)],2); vif_=(m.max(2)-m.min(2))/np.maximum(m.max(2),1); r=g-nd.median_filter(g,5); grain=np.sqrt(nd.gaussian_filter(np.clip(r,-60,60)**2,3.))
    k=np.clip((grain-seuil)/6,0,1)*np.clip((.30-vif_)/.08,0,1)*(img[...,3]>=215); k=nd.gaussian_filter(k,1.)[...,None]*(1-garde); img[...,:3]=img[...,:3]*(1-k)+m*k
    Image.fromarray(img.round().astype(np.uint8),'RGBA').save(f'{sortie or D}/{nom}.webp',quality=qualite,method=6,exact=True); return round(float((k>.3).mean()),3)
def vus_propres(V,H,C,camp,peint,ecart=.05):
    """les points de peinture bien vus sur les planches. Au bord d'une étoffe du camp, un point de peau tombe une fois sur deux sur le bleu du pagne (le modèle léger n'a pas tout à fait le contour de l'image) : la correction teignait la cuisse du troll en bleu. Un point qui n'est pas de l'étoffe du camp et que les planches voient nettement plus bleu que sa propre peinture ne témoigne donc pas ; sauf s'il est déjà bleu, mais terne (le drap sombre de jun-gardien)"""
    part=lambda z:z[:,2]/np.maximum(z.sum(1),1e-6); return np.nonzero(peint&(C>=2)&(camp|(part(V)-part(H)<ecart)|(H[:,2]>=H[:,:2].max(1))))[0]
def reprend_couleurs(nom,D,sortie=None,qualite=88,grain=None,voisins=160):
    m=lit(nom,D); cote=256; img=m['image'].astype(float); g=(grain or float(os.environ.get('GRAIN','3.2')))/100; V,H,C,Q=releve_(m,nom,cote=cote,gestes=GESTES+('mort',)*(ENGIN(nom) or nom in GRANDES)); peint,ou=places_(m,cote); p=img.shape[0]//cote; petit=img.reshape(cote,p,cote,p,4).mean((1,3)).reshape(-1,4); camp=petit[:,3]<215
    L=lab(petit[:,:3]); E=np.concatenate([ou/m['r']['echelle']/g,L*[.35,1,1]/14,camp[:,None]*20.],1); E=np.concatenate([E,places_({**m,'P':m['no']},cote)[1]*1.2],1) if ENGIN(nom) or nom in GRANDES else E; vus=vus_propres(V,H,C,camp,peint); tous=np.nonzero(peint)[0]; d,j=cKDTree(E[vus]).query(E[tous],min(voisins,len(vus)),workers=2); w=np.exp(-.5*d*d)*np.minimum(C[vus][j],12); f=1/C[vus,None]; v=(w[...,None]*(V[vus]*f)[j]).sum(1); h=(w[...,None]*(H[vus]*f)[j]).sum(1); s=w.sum(1)
    # (une grande bête ne montre son ventre qu'à terre. Un engin tombe en pièces sans se tordre : ses débris montrent, aux mêmes places que sur les planches, le creux d'un cuilleron, l'envers d'un bouclier. Et ses planches, ses toiles, ses ailes de dragon sont minces : la face et le dos, à deux centimètres, n'ont pas la même lumière, le sens de la peau les sépare)
    c0=petit[vus,:3].mean(1); mv=(w*(V[vus]*f).mean(1)[j]).sum(1)/s; vv=np.maximum((w*(Q[vus]*f[:,0])[j]).sum(1)/s-mv**2,0)**.5/np.maximum(mv,8); mh=(w*c0[j]).sum(1)/s; vh=np.maximum((w*(c0**2)[j]).sum(1)/s-mh**2,0)**.5/np.maximum(mh,8); relief=np.clip(vv/np.maximum(vh,.03),1,RELIEF)      # (un métal vit de ses éclats et de ses creux : l'écart qu'on lui voit sur les planches, autour de sa clarté moyenne)
    v0,h0=V[vus].sum(0),H[vus].sum(0); a=25.; moy=(petit[tous,:3]*a); v,h=v+moy*(v0.sum()/h0.sum()),h+moy      # (peu vu : la correction d'ensemble, sans la teinte)
    if nom in GRANDES and camp[vus].sum()>400:      # (le flanc que les planches ne montrent jamais : deviné d'après la place, il prend des plaques au blanc de la crinière ; les écailles y suivent donc celles de même couleur, où qu'elles soient)
        o=np.nonzero(camp[tous]&(C[tous]<2)&(d[:,0]>.5))[0]; cv=vus[camp[vus]]; bl=V[cv]/C[cv,None]; cv=cv[bl.max(1)-bl.min(1)>.35*bl.max(1)]; U=L*[.35,1,1]/6; dd,jj=cKDTree(U[cv]).query(U[tous[o]],min(600,len(cv)),workers=2); ww=np.exp(-.5*dd*dd)*np.minimum(C[cv][jj],12)+1e-9; ff=1/C[cv,None]; v[o]=(ww[...,None]*(V[cv]*ff)[jj]).sum(1); h[o]=(ww[...,None]*(H[cv]*ff)[jj]).sum(1); s[o]=ww.sum(1); v[o]+=moy[o]*(v[o].sum()/h[o].sum()); h[o]+=moy[o]
    r=v/np.maximum(h,1e-6); c=camp[tous]; r[c]=(v[c].max(1)/np.maximum(h[c].max(1),1e-6))[:,None]; r=np.clip(r,.3,3. if nom in GRANDES else 1.7); pale=np.zeros((cote*cote,3)); pale[tous[c]]=((v[c]-h[c]*r[c])/(s[c]+a)[:,None])*(ENGIN(nom) or nom in GRANDES); fer=np.clip((r.max(1)/np.maximum(r.min(1),1e-3)-1.12)/.25,0,1)+np.clip((.90-r.max(1))/.12,0,1); relief=1+(relief-1)*np.clip(fer,0,1)*~c; l=petit[tous,:3].mean(1)/np.maximum(mh,1); r=r*np.clip((1+(l-1)*relief)/np.maximum(l,.05),.45,1.6)[:,None]; R=np.ones((cote*cote,3)); R[tous]=r; R=R.reshape(cote,cote,3); q=peint.reshape(cote,cote); x=nd.distance_transform_edt(~q,return_distances=False,return_indices=True); R=R[tuple(x)]; lis=nd.gaussian_filter(q.astype(float),.7)      # (hors des morceaux : comme leur bord)
    # (le toit de toile d'un bélier est en plein soleil : sur les planches, ses rayures bleues sont presque blanches. Une étoffe d'engin prend donc aussi leur pâleur, que le jeu garde quand il passe du bleu au rouge ; et le corps bleu du dragon des Samouraïs, leur vivacité)
    G_=lambda z:np.stack([nd.zoom(z[...,e],p,order=1,mode='nearest',grid_mode=True) for e in range(3)],2); grand=G_(R); B=img.copy(); x_=B[...,:3]*grand+(G_(pale.reshape(cote,cote,3)[tuple(x)]) if ENGIN(nom) or nom in GRANDES else 0); B[...,:3]=np.clip(x_,0,255) if ENGIN(nom) or nom in GRANDES else borne(x_); I=Image.fromarray(B.round().astype(np.uint8),'RGBA'); I.save(f'{sortie or D}/{nom}.webp',quality=qualite,method=6,exact=True); return I,round(float(r.min()),2),round(float(np.median(r)),2),round(float(r.max()),2),round(float((C[tous]>=2).mean()),2)
def etoffe(nom,D,sortie=None,qualite=90,seuil=None,ecrit=True):
    """l'étoffe du camp, d'après les planches. À la cuisson, seules les matières que l'atelier déclare prennent la marque ; un tapis de selle, des plumes bleues oubliées restaient bleus chez l'adversaire, quand ses images, elles, les passent au rouge. Un point bleu que les planches marquent le plus souvent devient donc de l'étoffe, entièrement (à demi marqué, il virait au mauve) (ou, mal vu, comme ses voisins de même couleur). Rend la part de la peau gagnée"""
    seuil=seuil or(.42 if nom.startswith('jun-') else .55); m=lit(nom,D); cote=256; E_=np.zeros(cote*cote); img=m['image'].astype(float); _,_,C,_=releve_(m,nom,cote=cote,gestes=GESTES+('mort',),camp=E_); peint,ou=places_(m,cote); p=img.shape[0]//cote; petit=img.reshape(cote,p,cote,p,4).mean((1,3)).reshape(-1,4)
    L=lab(petit[:,:3]); X=np.concatenate([ou/m['r']['echelle']/.05,L*[.35,1,1]/10],1); vus=np.nonzero(peint&(C>=3))[0]; tous=np.nonzero(peint)[0]; d,j=cKDTree(X[vus]).query(X[tous],min(24,len(vus)),workers=2); w=np.exp(-.5*d*d)*np.minimum(C[vus][j],10)+1e-9; part=np.zeros(cote*cote); part[tous]=(w*(E_[vus]/C[vus])[j]).sum(1)/w.sum(1)
    x=nd.distance_transform_edt(~peint.reshape(cote,cote),return_distances=False,return_indices=True); part=part.reshape(cote,cote)[tuple(x)].repeat(p,0).repeat(p,1); c=img[...,:3]/255; mx,mn=c.max(-1),c.min(-1); t=(mx-mn)/np.maximum(mx,1e-6); bleu=(c[...,2]>=mx-1e-6)&(c[...,1]>=c[...,0]-.02)&(t>.24)&(mx>.10)
    k=bleu&(part>seuil)&(img[...,3]>136); q,n=nd.label(k|(img[...,3]<215)); k&=nd.binary_dilation(nd.binary_opening(k|(img[...,3]<215)),iterations=2); uv=(m['uv'][m['T']].mean(1)*img.shape[0]).astype(int).clip(0,img.shape[0]-1); P=m['P'][m['T']]; a=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1); gagne=float((a*k[uv[:,1],uv[:,0]]).sum()/a.sum()); avant=float((a*(img[uv[:,1],uv[:,0],3]<215)).sum()/a.sum())
    if ecrit: img[...,3]=np.where(k,128,img[...,3]); Image.fromarray(img.round().astype(np.uint8),'RGBA').save(f'{sortie or D}/{nom}.webp',quality=qualite,method=6,exact=True)
    return round(gagne,4),round(avant,4)
def pelage(nom,D,brute,sortie=None,qualite=88,garde=.45):
    """une grande bête claire (l'ours blanc) : d'un point à l'autre, la correction laisse une plaque lisse sur une cuisse et du sombre sur l'autre, là où les planches la voient mal. Son pelage — les grands morceaux pâles et clairs de la peinture brute — reprend cette peinture, à la clarté d'ensemble qu'il avait, le grain adouci ; étoffes, cuirs et métaux gardent la leur. Rend la part du pelage et les gains"""
    I=Image.open(f'{D}/{nom}.webp').convert('RGBA'); img=np.asarray(I).astype(float); b=np.asarray(Image.open(brute).convert('RGBA')).astype(float); m=np.stack([nd.median_filter(b[...,e],7) for e in range(3)],2)
    k=(m.mean(2)>118)&((m.max(2)-m.min(2))/np.maximum(m.max(2),1)<.27)&(m[...,0]>=m[...,2])&(b[...,3]>=215)&(img[...,3]>=215); k=nd.binary_opening(k,iterations=3); q,n=nd.label(k); a=nd.sum(k,q,range(1,n+1)) if n else []; k=np.isin(q,1+np.nonzero(np.array(a)>k.size*.0035)[0]); k=nd.binary_dilation(k,iterations=2)&(img[...,3]>=215)&(b[...,3]>=215)
    G=np.clip(np.median(img[k][:,:3],0)/np.maximum(np.median(b[k][:,:3],0),1),.7,1.4); d=np.stack([nd.median_filter(b[...,e],5) for e in range(3)],2); neuf=(b[...,:3]*garde+d*(1-garde))*G; f=nd.gaussian_filter(k.astype(float),.8)[...,None]*(b[...,3:]>=215); img[...,:3]=img[...,:3]*(1-f)+neuf*f
    # (le ventre, cuit dans sa propre ombre, sort olive et moucheté : il prend le ton du pelage, et n'en garde qu'un peu d'ombre)
    from PIL import ImageDraw
    M=lit(nom,D); C_=M['image'].shape[0]; T=M['T']; uv=M['uv']*([C_,C_] if M['uv'].max()<=1.01 else [1,1]); mt=M['at'][np.arange(len(M['at'])),M['pa'].argmax(1)][T[:,0]]; ce=np.clip(uv[T].mean(1).astype(int),0,C_-1); ou=np.zeros(k.shape,bool)
    for (x,y) in [(ce[:,0],ce[:,1]),(ce[:,0],C_-1-ce[:,1])]:      # (le sens du dessin : celui où le pelage tombe sur des facettes entières)
        ou_=k[y,x]; ou=max(ou,ou_,key=lambda z:z.sum()) if ou.ndim==1 else ou_
    haut=(ou==k[ce[:,1],ce[:,0]]).all(); os_=[j for j in np.unique(mt) if (mt==j).sum()>8 and ou[mt==j].mean()>.3]; I_=Image.new('1',(C_,C_)); d_=ImageDraw.Draw(I_)      # (les os de la bête : ceux dont la peau est surtout du pelage ; le cavalier garde sa pelisse et son pantalon)
    for t in T[np.isin(mt,os_)]: d_.polygon([(float(a),float(c if haut else C_-1-c)) for a,c in uv[t]],fill=1)
    bete=nd.binary_dilation(np.asarray(I_),iterations=2)
    o=np.stack([nd.median_filter(b[...,e],9) for e in range(3)],2); v=((o.max(2)-o.min(2))/np.maximum(o.max(2),1)>.2)&(np.abs(o[...,0]-o[...,1])<.17*o[...,0])&(o[...,2]<o[...,1])&(o.mean(2)>45)&bete&(b[...,3]>=215)&(img[...,3]>=215)&~k; v=nd.binary_opening(v,iterations=2); v=nd.binary_dilation(v,iterations=3)&(img[...,3]>=215)&~k&bete
    ton=np.median(img[k][:,:3],0); cl=nd.gaussian_filter(o.mean(2),2.)/ton.mean(); f=nd.gaussian_filter(v.astype(float),.8)[...,None]; img[...,:3]=img[...,:3]*(1-f)+ton*(np.clip(cl,.2,1)**.35)[...,None]*f
    Image.fromarray(np.clip(img,0,255).round().astype(np.uint8),'RGBA').save(f'{sortie or D}/{nom}.webp',quality=qualite,method=6,exact=True); return round(float(k.mean()),3),G.round(2).tolist()
def accorde(nom,D,sortie=None,qualite=90):
    """la peinture brute d'une bête aux motifs fins (sam-dragon : ses volutes d'or), dont la correction point par point brouille le dessin : seulement la teinte d'ensemble des planches, une par famille — l'étoffe ou les écailles du camp, les couleurs vives, les pâles. Rend les trois gains"""
    m=lit(nom,D); cote=256; img=m['image'].astype(float); V,H,C,_=releve_(m,nom,cote=cote,gestes=GESTES); peint,_=places_(m,cote); p=img.shape[0]//cote; petit=img.reshape(cote,p,cote,p,4).mean((1,3)).reshape(-1,4)
    vif=lambda c:(c.max(-1)-c.min(-1))/np.maximum(c.max(-1),1); k=np.nonzero(peint&(C>=4))[0]; v,h=V[k]/C[k,None],H[k]/C[k,None]; camp=petit[k,3]<215; so=vif(petit[k,:3]); G=[]
    for q in (camp&(vif(v)>.35),~camp&(so>.4)&(vif(v)>.3),~camp&(so<.25)&(vif(v)<.3)): G.append(np.median(v[q],0)/np.maximum(np.median(h[q],0),1) if q.sum()>40 else np.ones(3))
    G=np.clip(G,.6,1.6); G[1]=G[1].max() if G[1].max()<1 else min(G[1].mean(),1.1); c=(img[...,3]<215)[...,None];      # (un or garde sa chaleur)
    t=np.clip((vif(img[...,:3])-.25)/.15,0,1)[...,None]; B=img.copy(); B[...,:3]=np.clip(img[...,:3]*np.where(c,G[0],G[1]*t+G[2]*(1-t)),0,255)
    # (la racine de la crinière, cuite à l'ombre des mèches, fait une raie noire le long du dos quand la bête est à terre : rien n'y descend sous le tiers de la clarté de sa famille)
    for q in (c[...,0],~c[...,0]&(t[...,0]<.5)):
        k=q&(img[...,:3].sum(2)>0); cl=B[...,:3].max(2); med=np.median(cl[k]); ton=np.median(B[k][:,:3],0); x=cl/med; y=np.where(x<.6,.6-(.6-x)*.35,x); g_=np.clip((.45-x)/.3,0,1)[...,None]; B[...,:3]=np.where(q[...,None],B[...,:3]*(y/np.maximum(x,.05))[...,None]*(1-g_)+ton*y[...,None]*g_,B[...,:3])
    Image.fromarray(np.clip(B,0,255).round().astype(np.uint8),'RGBA').save(f'{sortie or D}/{nom}.webp',quality=qualite,method=6,exact=True,use_sharp_yuv=True); return G.round(2).tolist()
def demasque(nom,D,sortie=None,qualite=88):
    """les dessous (semelles, intérieur des mains, revers) : contre le sol à la cuisson, ils sortent noirs. Les planches ne les montrent que lorsque l'homme est à terre : ils y prennent leur couleur"""
    m=lit(nom,D); cote=256; en=ENGIN(nom)      # (un engin a aussi des dessous qui tournent : le tambour d'un treuil, là où le cuilleron s'y couche, est noir sur toutes les photographies ; tous ses gestes les montrent)
    if 'mort' not in m['r']['gestes']: return 0
    img=m['image'].astype(float); V,H,C,_=releve_(m,nom,K=5 if not en else 6,cote=cote,gestes=GESTES*en+('mort',)); debout=np.zeros(cote*cote) if en else releve_(m,nom,cote=cote)[2]; peint,ou=places_(m,cote); p=img.shape[0]//cote; vus=np.nonzero(peint&(C>=2))[0]; tous=np.nonzero(peint)[0]; f=1/C[vus,None]; W,E=V[vus]*f,H[vus]*f; g=.012*m['r']['echelle']
    petit=img.reshape(cote,p,cote,p,4).mean((1,3)).reshape(-1,4); camp=petit[:,3]<215; noir=(E.mean(1)<np.maximum(W.mean(1),1)*(.6-.2*en))&(debout[vus]<4)      # (ce qui se voit debout a déjà sa couleur, et ses creux d'ombre)
    if not noir.any(): return 0
    n=vus[noir]; d,j=cKDTree(ou[n]).query(ou[tous],min(24,len(n)),distance_upper_bound=3*g,workers=2); w=np.exp(-.5*np.minimum(d/g,9)**2)*np.isfinite(d); j=np.minimum(j,len(n)-1); s=w.sum(1); voulu=(w[...,None]*W[noir][j]).sum(1)/np.maximum(s,1e-9)[:,None]      # (la couleur des voisins noirs eux aussi : une semelle est d'un seul ton)
    k=np.clip((.65-.15*en-petit[tous,:3].mean(1)/np.maximum(voulu.mean(1),1))/.2,0,1)*np.clip(s/.3,0,1)*np.clip((8-debout[tous])/6,0,1); c=camp[tous]; t=petit[tous,:3]; voulu[c]=t[c]*np.clip(np.minimum(voulu[c].max(1),225)/np.maximum(t[c].max(1),1),1,5)[:,None]      # (l'étoffe du camp ne prend que la clarté)
    K=np.zeros(cote*cote); K[tous]=k; G=np.zeros((cote*cote,3)); G[tous]=voulu; q=peint.reshape(cote,cote); x=tuple(nd.distance_transform_edt(~q,return_distances=False,return_indices=True)); K=K.reshape(cote,cote)[x]; G=G.reshape(cote,cote,3)[x]; sur=K>0; y=tuple(nd.distance_transform_edt(~sur,return_distances=False,return_indices=True)); G=G[y]
    a=lambda z:nd.zoom(z,p,order=1,mode='nearest',grid_mode=True); K=a(K)[...,None]; G=np.stack([a(G[...,e]) for e in range(3)],2); fond=np.stack([nd.uniform_filter(img[...,e],2*p) for e in range(3)],2).mean(2,keepdims=True); grain=np.clip((img[...,:3].mean(2,keepdims=True)+12)/(fond+12),.7,1.35); B=img.copy(); B[...,:3]=np.clip(img[...,:3]*(1-K)+G*grain*K,0,255)
    Image.fromarray(B.round().astype(np.uint8),'RGBA').save(f'{sortie or D}/{nom}.webp',quality=qualite,method=6,exact=True); return round(float((k>.5).sum()/len(tous)),3)
def acier(nom,D,ilot,de,a_,clair=1.,sortie=None,qualite=90,teinte=(.985,.990,1.030)):
    """une lame mince : deux ou trois points de peinture entre des pièces dorées, dont la couleur bave sur elle quand l'image se comprime. De `de` à `a_` (mètres, le long de la pièce, depuis son milieu), elle garde sa clarté (ou `clair` fois) et reprend la teinte de l'acier, débordée de deux points sur le vide autour. ilot=None : dit les pièces longues et minces, et où elles vont. Rend le nombre de points repris"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    m=lit(nom,D); P,T=m['P'],m['T']; n,c=connected_components(coo_matrix((np.ones(len(T)*2),(np.r_[T[:,0],T[:,1]],np.r_[T[:,1],T[:,2]])),shape=(len(P),)*2),directed=False)
    def axe(k): q=P[c==k]; s=np.linalg.svd(q-q.mean(0),full_matrices=False)[2]; t=(q-q.mean(0))@s.T; return q.mean(0),s[0],t
    if ilot is None:
        for k in range(n):
            if (c==k).sum()<8: continue
            o,s,t=axe(k); L=np.ptp(t,axis=0)
            if L[0]>.25 and L[1]<.14: print('  pièce',k,'facettes',int((c[T[:,0]]==k).sum()),'de %.2f à %.2f, large %.3f'%(t[:,0].min(),t[:,0].max(),L[1]))
        return 0
    img=m['image'].astype(float); cote=img.shape[0]; o,s,_=axe(ilot); z=np.zeros(len(P)); F,W=trame(m['uv']*cote,z,T,cote,cote); G,U=trame(m['uv']*cote*[1,-1]+[0,cote],z,T,cote,cote); G=G.reshape(cote,cote)[::-1].ravel(); U=U.reshape(cote,cote,3)[::-1].reshape(-1,3); F,W=np.where(F>=0,F,G),np.where((F>=0)[:,None],W,U)
    u=((P[T[np.maximum(F,0)]]*W[...,None]).sum(1)-o)@s; mien=(F>=0)&(c[T[np.maximum(F,0),0]]==ilot)&(u>=min(de,a_))&(u<=max(de,a_)); mien=mien.reshape(cote,cote); vide=(F<0).reshape(cote,cote); large=mien|(nd.binary_dilation(mien,iterations=2)&vide); x=nd.distance_transform_edt(~mien,return_distances=False,return_indices=True); g=img[...,:3].mean(2)[tuple(x)]
    img[...,:3]=np.where(large[...,None],np.clip(g[...,None]*np.array(teinte)*clair,0,255),img[...,:3]); Image.fromarray(img.round().astype(np.uint8),'RGBA').save(f'{sortie or D}/{nom}.webp',quality=qualite,method=6,exact=True,use_sharp_yuv=True); return int(mien.sum())
def recopie(nom,D,mauvais,bon,sortie=None,qualite=92):
    """une pièce répétée (un fanion, une roue) que la cuisson a mal peinte reprend la peinture de sa jumelle : mauvais et bon sont les os de ces deux pièces ; chaque point prend celui qui est à la même place, du même côté, dans la boîte de l'autre. Rend le nombre de points repris"""
    from scipy.spatial import cKDTree
    m=lit(nom,D); P,T,uv=m['P'],m['T'],m['uv']; img=m['image'].astype(float); H,L=img.shape[:2]; at=m['at'][T[:,0],0]; no=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); no/=np.linalg.norm(no,axis=1,keepdims=True)+1e-12
    def points(k):      # (les points de peinture de la pièce : où dans l'image, où dans la boîte, de quel côté)
        I=[];X=[];N=[];B=[]
        for f in np.nonzero(at==k)[0]:
            q=uv[T[f]]*[L,H]-.5; lo=np.floor(q.min(0)).astype(int)-1; hi=np.ceil(q.max(0)).astype(int)+1; x,y=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(lo[1],hi[1]+1)); x,y=x.ravel(),y.ravel(); M=np.c_[q,np.ones(3)].T
            if abs(np.linalg.det(M))<1e-9: continue
            w=np.linalg.solve(M,np.array([x,y,np.ones(len(x))])).T; b=(w.min(1)>-.35)&(x>=0)&(y>=0)&(x<L)&(y<H); w=w[b]; B.append(w.min(1)); w=np.clip(w,0,1); w/=w.sum(1,keepdims=True); I.append(y[b]*L+x[b]); X.append(w@P[T[f]]); N.append(np.repeat(no[f:f+1],b.sum(),0))
        I,X,N,B=map(np.concatenate,(I,X,N,B)); o=np.argsort(B,kind='stable'); I,X,N,B=I[o],X[o],N[o],B[o]; q=P[np.unique(T[at==k])]; e=np.ptp(q,axis=0); return I,(X-q.min(0))/np.maximum(e,1e-3)*np.where(e<.25*e.max(),.04,1.),np.sign(N[:,[int(e.argmin())]]) if e.min()<.25*e.max() else N,B      # (une pièce mince : l'épaisseur ne compte presque pas, et seul le côté, devant ou derrière, est regardé ; les plis d'un fanion ne sont pas ceux de l'autre)
    Im,Xm,Nm,_=points(mauvais); Ib,Xb,Nb,d=points(bon); Ib,Xb,Nb=(z[d>-.01] for z in(Ib,Xb,Nb));      # (le plus au cœur de sa facette écrit en dernier : le débord d'une voisine ne le recouvre pas)
    _,j=cKDTree(np.c_[Xb,.5*Nb]).query(np.c_[Xm,.5*Nm]); plat=img.reshape(-1,img.shape[2]).copy(); plat[Im]=img.reshape(-1,img.shape[2])[Ib[j]]
    Image.fromarray(plat.reshape(img.shape).round().astype(np.uint8),'RGBA').save(f'{sortie or D}/{nom}.webp',quality=qualite,method=6,exact=True,use_sharp_yuv=True); return len(np.unique(Im))
def tient(nom,D,maxi=286000):
    """un engin, une grande créature : trois cents Ko en tout, sa version du lointain comprise (dix de plus, allege.mjs). Au-delà, l'image se serre un peu"""
    p=lambda:sum(os.path.getsize(f'{D}/{nom}{x}') for x in('.bin','-gestes.bin','.webp')); I=Image.open(f'{D}/{nom}.webp').convert('RGBA'); I.load(); q=88
    while p()>maxi and q>64: q-=6; I.save(f'{D}/{nom}.webp',quality=q,method=6,exact=True)
    return q,p()
if __name__=='__main__':
    D=os.environ.get('DOSSIER') or f'{BASE}/vue360'
    if os.environ.get('REPEINT'):     # REPEINT=<os de la tête> : un géant repeint d'après ses planches (nor-geant : 18)
        for nom in sys.argv[1:]: repeint(nom,D,int(os.environ['REPEINT']),os.environ.get('ESSAI')); print(nom,'repeint',flush=True)
        sys.exit()
    if os.environ.get('PLAQUES'):     # PLAQUES=1 (AIRE=14 : la plus petite, en cases ; BAVARD=1 les compte) : les taches compactes que les planches ne montrent pas (un tapis de selle pris dans les poils)
        for nom in sys.argv[1:]: print(nom,'plaques reprises :',retouche(nom,D,os.environ.get('ESSAI'),aire=int(os.environ.get('AIRE','14'))),flush=True)
        sys.exit()
    if os.environ.get('ACIER'):       # ACIER=? : les pièces longues et minces ; ACIER=<pièce>:<de>:<à>[:<clarté>] : la lame d'un sabre, dorée par ses voisines
        for nom in sys.argv[1:]:
            q=os.environ['ACIER']; print(nom,flush=True); print(nom,'points de lame repris :',acier(nom,D,*((None,0,0) if q=='?' else (int(q.split(':')[0]),*map(float,q.split(':')[1:]))),sortie=os.environ.get('ESSAI')),flush=True)
        sys.exit()
    if os.environ.get('RECOPIE'):     # RECOPIE=<os>:<os de sa jumelle>[,…] : une pièce répétée, mal peinte, prend la peinture de sa voisine (le fanion noir de sam-belier : 95:94)
        for nom in sys.argv[1:]:
            for q in os.environ['RECOPIE'].split(','): print(nom,q,'points repris :',recopie(nom,D,*map(int,q.split(':')),os.environ.get('ESSAI')),flush=True)
        sys.exit()
    if os.environ.get('ACCORDE'):     # ACCORDE=1, sur la peinture brute ($J/brut/<nom>.webp) : la teinte d'ensemble seulement (sam-dragon)
        for nom in sys.argv[1:]: print(nom,'teintes accordées, gains du camp, des vives, des pâles :',accorde(nom,D,os.environ.get('ESSAI')),flush=True); print(nom,'dessous éclaircis, part de la peinture :',demasque(nom,os.environ.get('ESSAI') or D,None,90),flush=True)
        sys.exit()
    if os.environ.get('PEIGNE'):      # PEIGNE=1 : un pelage gris qui grouille (orc-chevaucheur, orc-sanglier, orc-pisteur)
        for nom in sys.argv[1:]: print(nom,'pelage adouci, part de la peinture :',peigne(nom,D,os.environ.get('ESSAI')),flush=True)
        sys.exit()
    if os.environ.get('ETOFFE'):      # ETOFFE=mesure|1 : l'étoffe du camp d'après les planches (sol-archer-monte : son tapis de selle)
        for nom in sys.argv[1:]: print(nom,'étoffe du camp, part de la peau gagnée, déjà marquée :',*etoffe(nom,D,os.environ.get('ESSAI'),ecrit=os.environ['ETOFFE']!='mesure'),flush=True)
        sys.exit()
    if os.environ.get('PELAGE'):      # PELAGE=<dossier des peintures brutes> : le pelage clair d'une grande bête (nor-ours)
        for nom in sys.argv[1:]: print(nom,'pelage repris, part de la peinture, gains :',*pelage(nom,D,f"{os.environ['PELAGE']}/{nom}.webp",os.environ.get('ESSAI')),flush=True)
        sys.exit()
    if os.environ.get('LUEURS'):      # LUEURS=1 : la lumière verte entre les planches d'un cercueil
        for nom in sys.argv[1:]: print(nom,'lueurs rendues, part de la peinture :',rend_lueurs(nom,D,os.environ.get('ESSAI')),flush=True)
        sys.exit()
    if os.environ.get('TEINTE'):      # TEINTE=1 : la teinte des clairs, sur un modèle déjà corrigé
        for nom in sys.argv[1:]: print(nom,'teinte rendue, part de la peinture :',rend_teinte(nom,D,os.environ.get('ESSAI')),flush=True)
        sys.exit()
    import hashlib; faits=f'{D}/.couleurs.json'; marque=lambda n:hashlib.sha1(open(f'{D}/{n}.webp','rb').read()).hexdigest(); L_=lambda:json.load(open(faits)) if os.path.exists(faits) else {}
    for nom in sys.argv[1:]:
        essai=os.environ.get('ESSAI'); q=int(os.environ.get('QUALITE','88')); deja=L_().get(nom)==marque(nom) and not essai; faits2=f'{D}/.dessous.json'; M_=lambda:json.load(open(faits2)) if os.path.exists(faits2) else {}
        if deja and M_().get(nom)==marque(nom): print(nom,'a déjà ses couleurs'); continue      # (repasser deux fois forcerait le trait)
        if not deja: print(nom,'correction (moindre, moyenne, plus forte), part vue :',*reprend_couleurs(nom,D,essai,q)[1:],flush=True)
        if not essai: print(nom,'dessous éclaircis, part de la peinture :',demasque(nom,D,None,q),flush=True)
        if not essai and os.path.exists(f'{BASE}/troupes/{nom}.json'): print(nom,'étoffe du camp d’après les planches, part gagnée, déjà marquée :',*etoffe(nom,D,None,q),flush=True)
        if not essai and (ENGIN(nom) or nom in GRANDES): print(nom,'image à la qualité, poids :',*tient(nom,D),flush=True)
        if not essai:
            import fcntl; verrou=open(f'{D}/.verrou','w'); fcntl.flock(verrou,fcntl.LOCK_EX); json.dump({**L_(),nom:marque(nom)},open(faits,'w')); json.dump({**M_(),nom:marque(nom)},open(faits2,'w')); r=json.load(open(f'{D}/modeles.json')); r[nom]['poids']=sum(os.path.getsize(f'{D}/{nom}{x}') for x in('.bin','-gestes.bin','.webp')); json.dump(r,open(f'{D}/modeles.json.c','w')); os.replace(f'{D}/modeles.json.c',f'{D}/modeles.json'); verrou.close()      # (deux séries peuvent écrire à la fois)
