# creature_forme.py <nom>… : d'une forme brute calculée d'après l'image de face, un modèle à sa taille, recalé sur les trois vues de la planche et peint avec elles.
#   entrées : <FORMES>/<nom>-{face,profil}-<n>.npz (V, F), <IMAGES>/<nom>-{face,profil,dos}.webp, sur fond blanc ;  sortie : <SORTIE>/<nom>.npz (P, F, C, camp) et <SORTIE>/<nom>.jpg, ses quatre côtés à côté de la planche
# Repère de l'atelier : face -Y, gauche +X, Z haut, mètres, pieds au sol.
import sys,os,time; import numpy as np
from PIL import Image
from scipy import ndimage as nd, sparse as sp
FORMES,IMAGES,SORTIE=(os.environ.get(k,v) for k,v in(('FORMES','/content/formes'),('IMAGES','/content/images'),('SORTIE','/content/modeles')))
# taille : du sol au sommet, coiffe comprise ; vers : où regarde la vue de côté (g : la gauche de l'image, on y voit son flanc gauche) ; seuil : ce qui dépasse de la vue de côté de plus de tant est retiré (une queue inventée)
# pieces : [(forme, ce qu'on en garde)] : x, y, z en centièmes de la taille (y vers l'arrière, 0 au milieu du buste) ; on prend à chaque forme ce qu'elle réussit le mieux, les bords se perdent l'un dans l'autre
tout=lambda x,y,z:np.ones(len(x),bool)
FICHES={'croco':dict(taille=1.90,vers='g',tete='profil-1',haut=89,oeil_face=((24.5,3.3,1.7),(31.1,3.3,1.7)),pieces=[('face-1',tout),('profil-1',lambda x,y,z:(z<62)&(z>33)&(np.abs(x)<7.5)&(y>7.5))]),
 'crapaud':dict(taille=1.74,vers='d',tete='face-1',seuil=.045,pieces=[('face-2',tout)]),'hibou':dict(taille=1.96,vers='d',tete='face-1',droit=True,haut=86.5,oeil=(18.8,8.9,2.6),plie=[[(8,12.5),(30,10),(62,4),(80,4)]],pieces=[('face-1',tout)]),'morse':dict(taille=1.92,vers='d',tete='face-1',efface_corps=lambda x,y,z,h,s,l:(z>79)&(l<.60)&(s>.10),gorge=[(70,15.6),(75.9,13.5),(80,12.6),(83.4,12.2)],sur=.02,poil=40,touffe=('profil',5,18.5,16,29.5),efface=lambda x,y,z,h,s,l:((l<.42)&(z<84.5)&(np.abs(x)>2)&(np.abs(x)<8.5)&(-y>np.interp(z,[71,75.9,83.4],[16.6,14.9,13.6])))|((l<.36)&(z<90)&(z>82)&(np.abs(x)>1.4)&(-y>14)),pieces=[('face-2',tout)]),
 'epouvantail':dict(taille=2.00,vers='d',tete='face-1',droit=True,haut=83.5,efface=lambda x,y,z,h,s,l:(l>.66)&(z<62),pieces=[('face-1',tout)]),'kappa':dict(taille=1.84,vers='g',tete='profil-1',haut=88,pieces=[('face-1',tout),('profil-1',lambda x,y,z:(y>4.2)&(z>45)&(z<86.5)&(np.abs(x)<17.5)&(y>4.2+np.clip(52-z,0,9)*.3),.80)]),'chauve':dict(sans_cote=lambda x,y,z:(z>83.5)&(np.abs(x)>6.2),taille=1.98,vers='d',tete='face-1',droit=True,haut=81,pieces=[('face-1',tout)],penche=lambda x,y,z:np.clip(z-91.5,0,9)*.85*np.clip((8.5-np.abs(x))/4,0,1)*(z>91.5),efface=lambda x,y,z,h,s,l:(z<72)&(z>12)&((y>5)|((np.abs(x)>12.5)&(z<42)))&(s>.10)&(h>34)&(h<205))}
nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def vue(nom,v):
    """l'image (0..1), son détourage, et le cadre de la silhouette"""
    a=np.asarray(Image.open(f'{IMAGES}/{nom}-{v}.webp').convert('RGB')).astype(float)/255; blanc=a.min(2)>.965; l,_=nd.label(blanc); bord=set(np.unique(np.r_[l[0],l[-1],l[:,0],l[:,-1]]))-{0}; q=nd.sum(blanc,l,range(1,_+1)); w=nd.mean(a.min(2),l,range(1,_+1)); bord|={i+1 for i in range(_) if q[i]>220 and w[i]>.985}; m=~np.isin(l,list(bord)); m=nd.binary_opening(m,iterations=1); l,n=nd.label(m); t=nd.sum(m,l,range(1,n+1)); m=np.isin(l,[i+1 for i in range(n) if t[i]>.01*t.max()]); y=np.flatnonzero(m.any(1)); b=y[-1]+1-int(.03*(y[-1]-y[0])); m[b:]=nd.binary_opening(m[b-12:],np.ones((11,1)))[12:]; y=np.flatnonzero(m.any(1)); x=np.flatnonzero(m.any(0)); i=nd.distance_transform_edt(~nd.binary_erosion(m,iterations=3),return_distances=False,return_indices=True); a=np.where(m[...,None],a[i[0],i[1]],a); return a,m,(x[0],x[-1]+1,y[0],y[-1]+1)
def normales(P,F):
    a=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); n=np.zeros_like(P); [np.add.at(n,F[:,k],a) for k in range(3)]; return nz(n)
def voisins(P,F):
    i=np.r_[F[:,0],F[:,1],F[:,2],F[:,1],F[:,2],F[:,0]]; j=np.r_[F[:,1],F[:,2],F[:,0],F[:,0],F[:,1],F[:,2]]; A=sp.csr_matrix((np.ones(len(i),'f4'),(i,j)),shape=(len(P),)*2); A.data[:]=1; return A
def ombre(u,v,n):
    """la silhouette d'un nuage de points (u, v en pixels)"""
    m=np.zeros((n,n),bool); i,j=v.astype(int),u.astype(int); k=(i>=0)&(j>=0)&(i<n)&(j<n); m[i[k],j[k]]=1; return nd.binary_closing(m,iterations=2)
def recale(u,v,m,cadre,libre=True):
    """l'échelle et le décalage qui posent les points (u à droite, v en haut, en unités de la forme) sur la silhouette m ; rend (su, tu, sv, tv) : pixel = s*x+t"""
    from scipy.optimize import minimize; import hashlib; cle=hashlib.md5(b''.join(np.ascontiguousarray(q).tobytes() for q in(u[::7].round(6),v[::7].round(6),m))+repr(tuple(map(int,cadre))).encode()).hexdigest(); f_=f'{SORTIE}/cales/{cle}.npy'
    if os.path.exists(f_): q=np.load(f_); return q[:4],q[4]
    x0,x1,y0,y1=cadre; s=(y1-y0)/(v.max()-v.min()); p0=np.array([s,(x0+x1)/2-s*(u.max()+u.min())/2,-s,y1+s*v.min()]); k=4; n=m.shape[0]//k; mk=m[:n*k,:n*k].reshape(n,k,n,k).mean((1,3))>.5; r=np.random.default_rng(1).permutation(len(u))[:160000]; uu,vv=u[r],v[r]; o=ombre((p0[0]*uu+p0[1])/k,(p0[2]*vv+p0[3])/k,n); dx=np.arange(-n//4,n//4+1); p0[1]+=k*dx[int(np.argmax([(np.roll(o,d,1)&mk).sum() for d in dx]))]      # d'abord le meilleur décalage (une queue fausse le milieu), puis tout ensemble
    def cout(q):
        p=p0*[1+q[0],1,1+q[2],1]+[0,q[1]*20-p0[0]*q[0]*(u.max()+u.min())/2,0,q[3]*20-p0[2]*q[2]*(v.max()+v.min())/2]; o=ombre((p[0]*uu+p[1])/k,(p[2]*vv+p[3])/k,n); return 1-(o&mk).sum()/max((o|mk).sum(),1)
    b=minimize(cout,np.zeros(4),method='Nelder-Mead',options=dict(initial_simplex=np.vstack([np.zeros(4),np.eye(4)*[.04,.3,.02,.2]]),maxiter=160)); q=b.x; p=p0*[1+q[0],1,1+q[2],1]+[0,q[1]*20-p0[0]*q[0]*(u.max()+u.min())/2,0,q[3]*20-p0[2]*q[2]*(v.max()+v.min())/2]; os.makedirs(f'{SORTIE}/cales',exist_ok=True); np.save(f_,np.r_[p,1-b.fun]); return p,1-b.fun
def prend(a,u,v): return np.stack([nd.map_coordinates(a[...,k],[v-.5,u-.5],order=1,mode='nearest') for k in range(a.shape[2])],1) if a.ndim==3 else nd.map_coordinates(a.astype(float),[v-.5,u-.5],order=1,mode='constant')
def devant(u,v,d,F,n=1024,tol=.012):
    """ce que la caméra voit : les points qu'aucun autre ne cache (d : vers elle)"""
    c=lambda q:np.r_[q,q[F].mean(1)]; U,W,Z=c(u),c(v),c(d); i,j=np.clip(W.astype(int),0,n-1),np.clip(U.astype(int),0,n-1); z=np.full((n,n),-9.); np.maximum.at(z,(i,j),Z); z=nd.maximum_filter(nd.grey_closing(z,3),3); return d>z[np.clip(v.astype(int),0,n-1),np.clip(u.astype(int),0,n-1)]-tol
def etend(C,ok,A):
    """la couleur des endroits qu'aucune vue ne montre : celle des voisins, de proche en proche"""
    from scipy.sparse.linalg import cg
    x=np.flatnonzero(~ok)
    if not len(x): return C
    C=C.copy(); d=np.asarray(A.sum(1)).ravel(); Lx=sp.diags(d[x]+1e-4)-A[x][:,x]; B=A[x][:,np.flatnonzero(ok)]@C[ok]; m=C[ok].mean(0); M_=sp.diags(1/Lx.diagonal())
    for k in range(C.shape[1]): C[x,k]=cg(Lx,B[:,k]+1e-4*m[k],x0=np.full(len(x),m[k]),maxiter=900,rtol=1e-4,M=M_)[0]
    return C
def garde(P,F,k):
    """ne garde que les sommets k"""
    ix=np.cumsum(k)-1; f=k[F].all(1); return P[k],ix[F[f]]
def bouche(P,F,n=4000):
    """referme les trous d'une coupe"""
    import pymeshlab; s=pymeshlab.MeshSet(); s.add_mesh(pymeshlab.Mesh(P,F)); s.meshing_repair_non_manifold_edges(); s.meshing_repair_non_manifold_vertices()
    try: s.meshing_close_holes(maxholesize=n)
    except Exception as e: print('trou laissé',repr(e)[:120])
    try: s.meshing_surface_subdivision_midpoint(iterations=7,threshold=pymeshlab.PercentageValue(.6))
    except Exception as e: print('pas de points ajoutés',repr(e)[:120])
    m=s.current_mesh(); return m.vertex_matrix(),m.face_matrix()
def affine(P,F,piece,l=.25):
    """des points partout où la peinture en a besoin : un pan plat n'en a que quelques-uns, et son dessin s'y perdrait"""
    import pymeshlab; from scipy.spatial import cKDTree; s=pymeshlab.MeshSet(); s.add_mesh(pymeshlab.Mesh(P,F)); s.meshing_repair_non_manifold_edges(); s.meshing_surface_subdivision_midpoint(iterations=8,threshold=pymeshlab.PercentageValue(l)); m=s.current_mesh(); q,f=m.vertex_matrix(),m.face_matrix(); return q,f,piece[cKDTree(P).query(q)[1]]
def signee(X,P,F,T=None,k=6):
    """à quelle distance de la surface sont les points X : négatif dedans"""
    from scipy.spatial import cKDTree
    N=normales(P,F); d,i=(T or cKDTree(P)).query(X,k=k,workers=-1); w=1/(d+.0008)**2; q=((X[:,None]-P[i])*N[i]).sum(2); s=(q*w).sum(1)/w.sum(1); return np.where(d[:,0]<.0035,s,np.sign(s)*np.maximum(d[:,0],np.abs(s)*0))
def fond(corps,tete_,prof,H,d0=.3,d1=1.9,pas=.0021):
    """la tête et le corps en une seule surface : en deçà de d0 le corps tel quel, au-delà de d1 la tête telle quelle, et entre les deux (le tour du cou) une surface qui glisse de l'une à l'autre, sans bord ni trou"""
    from skimage.measure import marching_cubes; from scipy.spatial import cKDTree
    Q,G=tete_; L=corps; TQ=cKDTree(Q); TB=[cKDTree(p) for p,_ in L]; pt=np.concatenate([Q]+[p for p,_ in L]); u=prof(pt); k=(u>d0-.6)&(u<d1+.6); lo,hi=pt[k].min(0)-.02,pt[k].max(0)+.02; g=.012; n=np.ceil((hi-lo)/g).astype(int)+1
    def champ(X,pente=False): u=prof(X); t=np.clip((u-d0)/(d1-d0),0,1); w=t*t*(3-2*t); a,b=signee(X,Q,G,TQ),np.min([signee(X,p,q,T) for (p,q),T in zip(L,TB)],0); f=w*a+(1-w)*b; return np.abs(f)/(1+np.abs(a-b)*150/((d1-d0)*H)) if pente else f
    X=(np.stack(np.meshgrid(*[np.arange(m) for m in n],indexing='ij'),-1).reshape(-1,3)+.5)*g+lo; u=prof(X); k=(u>d0-1.2)&(u<d1+1.2); k[k]=cKDTree(pt).query(X[k],distance_upper_bound=.13,workers=-1)[0]<.13; k[k]=champ(X[k],True)<.018; gros=k.reshape(n)      # d'abord à gros pas : où passe la surface
    m=int(round(g/pas)); pas=g/m; ix=np.argwhere(gros); r=np.stack(np.meshgrid(*[np.arange(m)]*3,indexing='ij'),-1).reshape(-1,3); N_=n*m; vol=np.full(N_,9.,'f4'); fait_=np.zeros(N_,bool); I=(ix[:,None]*m+r[None]).reshape(-1,3); print('cou à fondre : boîte',(hi-lo).round(2).tolist(),'points',len(I),flush=True)
    for a in range(0,len(I),1500000): j=I[a:a+1500000]; vol[tuple(j.T)]=champ(j*pas+lo); fait_[tuple(j.T)]=True
    f=nd.gaussian_filter(np.where(fait_,vol,0),.7)/np.maximum(nd.gaussian_filter(fait_.astype('f4'),.7),1e-3); ok=nd.binary_erosion(fait_,iterations=2); vol=np.where(fait_,f,9.); V,T,_,_=marching_cubes(vol,0.,mask=ok); V=V*pas+lo; T=T.astype(int)
    if ((np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]))*(normales(Q,G)[TQ.query(V[T[:,0]])[1]])).sum()<0: T=T[:,::-1]
    u=prof(V); V,T=garde(V,T,(u>d0-.15)&(u<d1+.15)); l=sp.csgraph.connected_components(voisins(V,T),directed=False)[1]; c=np.bincount(l); V,T=garde(V,T,c[l]>400); u=prof(V); return V,T,u>(d0+d1)/2
def tsl(c):
    mx,mn=c.max(-1),c.min(-1); d=np.maximum(mx-mn,1e-9); r,g,b=c[...,0],c[...,1],c[...,2]; h=np.where(mx==r,((g-b)/d)%6,np.where(mx==g,(b-r)/d+2,(r-g)/d+4))*60; l=(mx+mn)/2; return h,np.where(mx-mn<1e-6,0,d/np.maximum(1-np.abs(2*l-1),1e-6)),l
def apercu(P,F,C,N,f,ref=(),h=900,taille=None):
    """les quatre côtés du modèle, à la même échelle que les vues de la planche"""
    H=taille or P[:,2].max(); s=(h-20)/H; L_=[]
    for d,r in(((0,-1,0),(1,0,0)),((1,0,0),(0,1,0)),((0,1,0),(-1,0,0)),((-1,0,0),(0,-1,0))):
        d,r=np.array(d,float),np.array(r,float); w=int((np.abs(P@r).max()*2)*s)+16; c=P[F].mean(1); z=c@d; x=np.clip((c@r*s+w/2).astype(int),0,w-2); y=np.clip((h-10-c[:,2]*s).astype(int),0,h-2); n=nz(np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]])); k=n@d>-.1; lum=(.72+.34*np.clip(n@nz(d*.6+np.array([0,0,.6])-r*.4),0,1))[:,None]; col=np.clip(C[F].mean(1)*lum,0,1); im=np.full((h,w,3),.60); o=np.argsort(z[k])
        for a in(0,1):
            for b in(0,1): im[y[k][o]+a,x[k][o]+b]=col[k][o]
        L_.append(im)
    for a,m,c in ref: q=a[c[2]:c[3],c[0]:c[1]].copy(); q[~m[c[2]:c[3],c[0]:c[1]]]=.60; k=(h-20)/q.shape[0]; q=np.asarray(Image.fromarray((q*255).astype('uint8')).resize((int(q.shape[1]*k),h-20),Image.LANCZOS))/255; w=np.full((h,q.shape[1]+16,3),.60); w[10:h-10,8:-8]=q; L_.append(w)
    Image.fromarray((np.concatenate(L_,1)*255).astype('uint8')).save(f,quality=90)
def range_(f,P,F,C,camp,piece): np.savez_compressed(f,piece=piece.astype('u1'),P=P.astype('f4'),F=F.astype('i4'),C=(np.clip(C,0,1)*255).round().astype('u1'),camp=camp)
def leger(nom,P,F,C,camp,piece,n=130000):
    """le même, pour les images du jeu et les poids : moins de facettes, les couleurs des points voisins ; et l'arme, détourée"""
    import pymeshlab; from scipy.spatial import cKDTree; A=voisins(P,F); d=np.maximum(np.asarray(A.sum(1)),1); l=C@np.array([.3,.59,.11])[:,None]+(C[:,2:]-C[:,:1])*.5; q=np.abs(l-(A@l)/d); q=(A@q)/d; q=np.clip(q[:,0]/max(np.quantile(q,.9),1e-4),0,1)*.9+.1      # plus de points là où la peinture a du dessin
    s=pymeshlab.MeshSet(); s.add_mesh(pymeshlab.Mesh(P,F,v_scalar_array=q)); s.meshing_decimation_quadric_edge_collapse(targetfacenum=n,preservenormal=True,preserveboundary=True,boundaryweight=2.,planarquadric=True,planarweight=.03,qualityweight=True); s.meshing_remove_duplicate_vertices(); s.meshing_remove_unreferenced_vertices(); m=s.current_mesh(); p,f=m.vertex_matrix(),m.face_matrix(); i=cKDTree(P).query(p,k=6)[1]; range_(f'{SORTIE}/{nom}-jeu.npz',p,f,C[i].mean(1),camp[i].mean(1)>.5,piece[i[:,0]])
    a,m,_=vue(nom,'arme'); Image.fromarray((np.dstack([a,nd.gaussian_filter(m.astype(float),.6)])*255).astype('uint8')).save(f'{SORTIE}/{nom}-arme.png')
def forme(nom,f,R,fi,cadres):
    """une forme brute, posée sur les vues de la planche : mètres, face -Y, pieds au sol, le milieu du buste en y=0"""
    q=np.load(f'{FORMES}/{nom}-{f}.npz'); P=q['V'].astype(float)[:,[0,2,1]]*[1,-1,1]; F=q['F'].astype(int); H=fi['taille']; (e,xc,b),(ep,yc,bp)=cadres; sg=1 if fi['vers']=='g' else -1
    if ((np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]))*P[F].mean(1)).sum()<0: F=F[:,::-1]      # les facettes regardent dehors
    if f.startswith('profil'): P=np.stack([-P[:,1],P[:,0],P[:,2]],1)*[1,1,1] if sg>0 else np.stack([P[:,1],-P[:,0],P[:,2]],1)
    pl=P[:,2]<P[:,2].min()+.012*np.ptp(P[:,2]); l=sp.csgraph.connected_components(voisins(P,F),directed=False)[1]; n=np.bincount(l); h=np.full(len(n),-9.); np.maximum.at(h,l,P[:,2]); P,F=garde(P,F,(n[l]>300)&(h[l]>P[:,2].min()+.03*np.ptp(P[:,2])))      # ni miettes ni plaque de sol
    (su,tu,sv,tv),i1=recale(P[:,0],P[:,2],*R['face'][1:]); (sy,ty,sw,tw),i2=recale(sg*P[:,1],P[:,2],*R['profil'][1:])
    if 'seuil' in fi and f.startswith('face'):      # une queue inventée tire le calage : la même échelle qu'en hauteur, le meilleur décalage, on coupe ce qui dépasse, puis on recale sur le reste
        D=nd.distance_transform_edt(~R['profil'][1])*ep; cp=R['profil'][2]; z=P[:,2]; s_=(cp[3]-cp[2])/np.ptp(z); v_=cp[3]-s_*(z-z.min()); T=np.arange(cp[0]-300,cp[1]+300,4.); r=np.random.default_rng(2).permutation(len(P))[:20000]; t_=T[int(np.argmin([(prend(D,s_*sg*P[r,1]+t,v_[r])>.02).mean() for t in T]))]; h_=np.ptp(z); yy=P[:,1]-np.median(P[:,1]); k=~((prend(D,s_*sg*P[:,1]+t_,v_)>fi['seuil'])&(yy>0)&(np.abs(P[:,0])<.10*h_)&(z<z.min()+.60*h_)&(z>z.min()+.02*h_)); print('queue retirée',int((~k).sum())); P,F=garde(P,F,k); l=sp.csgraph.connected_components(voisins(P,F),directed=False)[1]; n=np.bincount(l); P,F=bouche(*garde(P,F,n[l]>.03*len(P))); (sy,ty,sw,tw),i2=recale(sg*P[:,1],P[:,2],*R['profil'][1:]); (su,tu,sv,tv),i1=recale(P[:,0],P[:,2],*R['face'][1:])
    print(nom,f,'face',round(i1,3),'côté',round(i2,3),'largeur x',round(-su/sv,3),'profondeur x',round(-sy/sw,3),flush=True)
    z=(b-(sv*P[:,2]+tv))*e if f.startswith('face') else (bp-(sw*P[:,2]+tw))*ep; return np.stack([(su*P[:,0]+tu-xc)*e,sg*(sy*sg*P[:,1]+ty-yc)*ep,z],1),F
def tete(nom,f,R,fi,cadres):
    """la tête calculée à part (creature_tete.py), posée au pixel près sur la face, puis avancée comme sur le profil ; rend aussi, pour un nuage de points, de combien il est dans la tête, en centièmes de la taille"""
    from creature_tete import polygone
    q=np.load(f'{FORMES}/{nom}T-{f}.npz'); P=q['V'].astype(float)[:,[0,2,1]]*[1,-1,1]; F=q['F'].astype(int); H=fi['taille']; (e,xc,b),(ep,yc,bp)=cadres; sg=1 if fi['vers']=='g' else -1; cote=f.startswith('profil')
    if ((np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]))*P[F].mean(1)).sum()<0: F=F[:,::-1]
    if cote: P=np.stack([-P[:,1],P[:,0],P[:,2]],1) if sg>0 else np.stack([P[:,1],-P[:,0],P[:,2]],1)
    l=sp.csgraph.connected_components(voisins(P,F),directed=False)[1]; n=np.bincount(l); P,F=garde(P,F,n[l]>40); M={v:polygone(nom,v,R[v][2],R[v][1].shape) for v in('face','profil')}
    def pose(u,v,vue_):      # le cadrage, sur l'image agrandie de la seule tête
        m=R[vue_][1]&M[vue_]; y,x=np.flatnonzero(m.any(1)),np.flatnonzero(m.any(0)); k=800/max(len(y),len(x)); c=np.asarray(Image.fromarray((m[y[0]:y[-1]+1,x[0]:x[-1]+1]*255).astype('uint8')).resize((int(len(x)*k),int(len(y)*k)),Image.BILINEAR))>127; g=np.zeros((1024,1024),bool); g[112:112+c.shape[0],112:112+c.shape[1]]=c; (su,tu,sv,tv),i=recale(u,v,g,(112,112+c.shape[1],112,112+c.shape[0])); return su/k,(tu-112)/k+x[0],sv/k,(tv-112)/k+y[0],i
    if cote:
        sy,ty,sw,tw,i=pose(sg*P[:,1],P[:,2],'profil'); z=(bp-(sw*P[:,2]+tw))*ep; y=sg*(sy*sg*P[:,1]+ty-yc)*ep; su,tu,sv,tv,i2=pose(P[:,0],P[:,2],'face'); s=-sw*ep; x=P[:,0]*s; x+=(su*P[:,0].mean()+tu-xc)*e-x.mean(); print('tête',nom,f,'profil',round(i,3),'face',round(i2,3),'largeur',round(su*e/s,3),flush=True)
        x*=np.clip(su*e/s,.85,1.18)
    else:
        su,tu,sv,tv,i=pose(P[:,0],P[:,2],'face'); x=(su*P[:,0]+tu-xc)*e; z=(b-(sv*P[:,2]+tv))*e; y=P[:,1]*(-sv*e); m=R['profil'][1]&M['profil']; zs=np.arange(z.min(),z.max(),.004*H); A_,B_=np.full(len(zs),np.nan),np.full(len(zs),np.nan)
        for j,h in enumerate(zs):      # le bord avant, hauteur par hauteur : celui de la planche, celui de la forme
            r=np.flatnonzero(m[int(np.clip(bp-h/ep,0,m.shape[0]-1))]); g=np.abs(z-h)<.003*H; A_[j]=sg*((r[0] if sg>0 else r[-1]+1)-yc)*ep if len(r) else np.nan; B_[j]=np.quantile(y[g],.003) if g.sum()>60 else np.nan
        k=np.isfinite(A_)&np.isfinite(B_); d=A_[k]-B_[k]; t=np.median(d); y+=t; d=d-t; g=np.abs(d)<.06*H; r=np.zeros(len(d))
        for _ in range(4): r=np.polyval(np.polyfit(zs[k][g],d[g],2),zs[k]); g=np.abs(d-r)<max(.012*H,1.5*np.median(np.abs(d-r)[g]))      # une courbe douce : le bord saute d'une défense à la gorge
        r=np.clip(r,-.05*H,.05*H); print('tête',nom,f,'face',round(i,3),'largeur',round(-su/sv,3),'avancée à reprendre (% de la taille)',(r[::8]/H*100).round(1).tolist(),flush=True)
        av=np.interp(z,zs[k],nd.minimum_filter1d(B_[k]+t,9)); y+=np.interp(z,zs[k],r)*np.clip(1-(y-av-.05*H)/(.10*H),0,1)
        if 'gorge' in fi:      # la gorge, derrière les défenses : (hauteur, avancée) relevées sur le profil
            gz,ga=np.array(fi['gorge']).T*H/100; hz=np.linspace(gz[0]-.02*H,gz[-1]+.03*H,40); yt=[]
            for h in hz: g=(np.abs(z-h)<.004*H)&(np.abs(x)<.022*H); yt.append(np.quantile(y[g],.01) if g.sum()>20 else np.nan)
            yt=np.array(yt); k_=np.isfinite(yt); yt=nd.gaussian_filter1d(nd.median_filter(np.interp(hz,hz[k_],yt[k_]),5),1.5); d=(-np.interp(hz,gz,ga)-yt)*np.clip((hz[-1]-hz)/(.05*H),0,1); print('gorge avancée de',(d[::6]/H*100).round(1).tolist()); w=np.clip((y-(np.interp(z,hz,yt)-.022*H))/(.010*H),0,1); y+=np.where(z<hz[-1],np.interp(z,hz,d)*w,0)
        # le dessus de la tête, puis la nuque ; (droit : des aigrettes, un chapeau, des oreilles, le dessus ne dit rien de la nuque)
        mp=R['profil'][1]; hy=np.arange(y.min(),y.max(),.006*H); ht=np.full(len(hy),np.nan); hr=np.full(len(hy),np.nan)      # le dessus du crâne et la nuque : la ligne de la planche
        for j,v in enumerate(hy):
            c=int(round(sg*v/ep+yc)); g=np.abs(y-v)<.005*H; ht[j]=np.quantile(z[g],.997) if g.sum()>60 else np.nan; hr[j]=(bp-np.flatnonzero(mp[:,c])[0])*ep if 0<=c<mp.shape[1] and mp[:,c].any() else np.nan
        k=np.isfinite(ht); ht=np.interp(hy,hy[k],ht[k]); k=np.isfinite(hr); hr=np.interp(hy,hy[k],hr[k]); dz=nd.gaussian_filter1d(nd.median_filter(hr-ht,5),2); w=np.clip((z-(np.interp(y,hy,ht)-.24*H))/(.20*H),0,1)*np.clip((y-(y.min()+.10*H))/(.05*H),0,1)*(0 if 'droit' in fi else 1); z=z+np.clip(np.interp(y,hy,dz),-.14*H,.05*H)*w; print('nuque',(dz[::8]/H*100).round(1).tolist(),flush=True)
    if 'droit' in fi and not cote:      # le bord arrière, quand c'est un vrai bord (des aigrettes, un chapeau, un plumet) : ramené sur celui de la planche
        m0=R['profil'][1]; zs=np.arange(z.min(),z.max(),.004*H); K=np.ones(len(zs)); Y0=np.full(len(zs),np.nan); m=m0&M['profil']
        for j,h in enumerate(zs):
            i=int(np.clip(bp-h/ep,0,m.shape[0]-1)); r=np.flatnonzero(m[i]); g=np.abs(z-h)<.003*H
            if len(r) and g.sum()>60:
                b_=r[-1] if sg>0 else r[0]; fond=sg*(b_-yc)*ep; av=sg*((r[0] if sg>0 else r[-1])-yc)*ep; vrai=not m0[i,int(np.clip(b_+sg*3,0,m0.shape[1]-1))]; ar=np.quantile(y[g],.997); Y0[j]=av; K[j]=np.clip((fond-av)/max(ar-av,.01),.25,1) if vrai and h>(fi['haut']+2)*H/100 else 1
        k=np.isfinite(Y0); Y0=np.interp(zs,zs[k],Y0[k]); K=nd.gaussian_filter1d(nd.median_filter(K,5),2.5); q=np.interp(z,zs,Y0); u=np.clip(y-q,0,None); y=np.where(y>q,q+u*np.interp(z,zs,K),y); print('arrière ramené',K[::8].round(2).tolist(),flush=True)
    S={}
    for v,(c,ech) in(('face',((xc,b),e)),('profil',((yc,bp),ep))):
        m=M[v]; loin=nd.distance_transform_edt(~m)*ech/H*100; r_=int(round(.011*H/ech)); reste=nd.distance_transform_edt(R[v][1]&~m)>r_; reste=(nd.distance_transform_edt(~reste)<r_+1)&R[v][1]&~m; g=m|((loin<6)&~reste)      # le vide autour, et le liseré oublié entre le contour et le vide, sont à la tête
        S[v]=[(nd.distance_transform_edt(w)-nd.distance_transform_edt(~w))*ech/H*100 for w in(m,g)]
    def dans(Q,large): j=int(large); return prend(S['face'][j],Q[:,0]/e+xc,b-Q[:,2]/e),prend(S['profil'][j],sg*Q[:,1]/ep+yc,bp-Q[:,2]/ep)
    return np.stack([x,y,z],1),F,dans
def fait(nom):
    t0=time.time(); fi=FICHES[nom]; H=fi['taille']; R={v:vue(nom,v) for v in('face','profil','dos')}; sg=1 if fi['vers']=='g' else -1; cad,cp,cd=(R[v][2] for v in('face','profil','dos')); e,ep,ed=(H/(c[3]-c[2]) for c in(cad,cp,cd)); m=R['profil'][1]; rg=m[int(cp[3]-.76*(cp[3]-cp[2])):int(cp[3]-.62*(cp[3]-cp[2]))]; yc=float(np.median([np.flatnonzero(r).mean() for r in rg])); cadres=((e,(cad[0]+cad[1])/2,cad[3]),(ep,yc,cp[3])); V_={}; L_=[]; n0=0
    for k,(f,g,*ex) in enumerate(fi['pieces']):      # une pièce : la forme, ce qu'on en garde, et s'il le faut sa largeur
        if f not in V_: V_[f]=forme(nom,f,R,fi,cadres)
        P,F=V_[f]; q=P/H*100; P,F=garde(P,F,g(*q.T)); l=sp.csgraph.connected_components(voisins(P,F),directed=False)[1]; n=np.bincount(l); P,F=garde(P,F,n[l]>300); P=P*[ex[0],1,1] if ex else P; L_.append((P,F+n0,np.full(len(P),k))); n0+=len(P)
    P,F,piece=(np.concatenate([q[j] for q in L_]) for j in range(3)); vp=lambda P:(sg*P[:,1]/ep+yc,cp[3]-P[:,2]/ep)
    for L_ in fi.get('plie',()):      # [(hauteur, recul)…] : derrière cette ligne (les ailes, une cape), la forme est ramenée, hauteur par hauteur, sur le dos de la planche
        zs=np.linspace(L_[0][0],L_[-1][0],60)*H/100; yr=np.interp(zs,*(np.array(L_).T*H/100)); I,M=[],[]
        for z in zs: r=np.flatnonzero(m[int(np.clip(cp[3]-z/ep,0,m.shape[0]-1))]); I.append(max(sg*(r[0]-yc)*ep,sg*(r[-1]-yc)*ep) if len(r) else np.nan); g=np.abs(P[:,2]-z)<zs[1]-zs[0]; M.append(np.sort(P[g,1])[-8] if g.sum()>40 else np.nan)
        I,M=np.array(I),np.array(M); K=np.clip((I-yr)/np.maximum(M-yr,.004),.06,1.5); K=np.where(np.isfinite(K),K,1); K=nd.gaussian_filter1d(nd.median_filter(K,7),3); y0=np.interp(P[:,2],zs,yr); f_=np.interp(P[:,2],zs,K); w=np.clip(np.minimum(P[:,2]-zs[0],zs[-1]-P[:,2])/(.04*H),0,1); q=P[:,1]-y0; P[:,1]=np.where(q>0,y0+q*(1+(f_-1)*w),P[:,1]); print('dos de la planche',(I[::8]/H*100).round(1).tolist(),'de la forme',(M[::8]/H*100).round(1).tolist())
    if 'penche' in fi: P[:,1]+=fi['penche'](*(P/H*100).T)*H/100
    if 'tete' in fi:      # la tête du corps entier s'en va, l'autre la remplace ; leurs bords se recouvrent un peu
        Q,G,dans=tete(nom,fi['tete'],R,fi,cadres); nt=len(fi['pieces'])
        def prof(X):      # de combien un point est dans la tête, en centièmes de la taille
            u=np.minimum(*dans(X,True)); q=X/H*100
            if 'haut' in fi: u=np.maximum(u,(q[:,2]-fi['haut'])*1.5)      # au-dessus, rien du corps ne reste
            if 'gorge' in fi: gz,ga=np.array(fi['gorge']).T; u=np.maximum(u,np.minimum((-q[:,1]-np.interp(q[:,2],gz,ga)-.8)*2,(q[:,2]-gz[0])*3))      # ce qui pend devant la gorge est à la tête
            return u
        ou=lambda X:dans(X,True)[0],lambda X:dans(X,True)[1]; corps=[garde(P,F,piece==k) for k in range(nt)]; ids=[np.full(len(p),k) for k,(p,_) in enumerate(corps)]; V,T,dt=fond(corps,(Q,G),prof,H,*fi.get('fondu',(.3,1.9)))
        L_=[]; d0,d1=fi.get('fondu',(.3,1.9)); seul=lambda p,f,n:(lambda l:garde(p,f,np.bincount(l)[l]>n))(sp.csgraph.connected_components(voisins(p,f),directed=False)[1])
        for k,(p,f) in enumerate(corps): p,f=seul(*garde(p,f,prof(p)<d0+.15),600); L_.append((p,f,np.full(len(p),k)))
        q,g=garde(Q,G,prof(Q)>d1-.15); q,g=seul(q,g,400); L_+=[(V,T,np.where(dt,nt,0)),(q,g,np.full(len(q),nt))]; print('tête fondue : corps',sum(len(a[0]) for a in L_[:nt]),'cou',len(V),'tête',len(q),flush=True); n0=np.cumsum([0]+[len(a[0]) for a in L_]); F=np.concatenate([a[1]+n for a,n in zip(L_,n0)]); P,piece=np.concatenate([a[0] for a in L_]),np.concatenate([a[2] for a in L_])
    P,F,piece=affine(P,F,piece); c=.004*H; g=((P[:,:2]-P[:,:2].min(0))/c).astype(int)+1; M=np.zeros(g.max(0)+2); np.maximum.at(M,(g[:,0],g[:,1]),np.where(P[:,2]-P[:,2].min()<.10*H,P[:,2]-P[:,2].min(),0)); loin=nd.distance_transform_edt(M<.020*H)*c; k=~((P[:,2]-P[:,2].min()<.022*H)&(loin[g[:,0],g[:,1]]>.020*H)); print('sol retiré',int((~k).sum())); ix=np.flatnonzero(k); P,F=garde(P,F,k); piece=piece[ix]      # le sol que la forme a inventé autour des pieds : ce qui est plat et loin d'un vrai pied
    hors=np.maximum(prend(nd.distance_transform_edt(~R['face'][1])*e,P[:,0]/e+cadres[0][1],cad[3]-P[:,2]/e)/.035,prend(nd.distance_transform_edt(~m)*ep,*vp(P))/fi.get('seuil',.09)); ras=prend(nd.distance_transform_edt(~R['face'][1])*e,P[:,0]/e+cadres[0][1],cad[3]-P[:,2]/e)>.007; ras|=prend(nd.distance_transform_edt(~m)*ep,*vp(P))>.009; k=(hors<1)&~(ras&(P[:,2]<.008*H))|(P[:,2]>.8*H)|((P[:,2]>.012*H)&('seuil' in fi)); print('retirés',int((~k).sum())); ix=np.flatnonzero(k); P,F=garde(P,F,k); piece=piece[ix]
    P[:,2]-=np.quantile(P[:,2],.0005); A=voisins(P,F); N=normales(P,F); N=nz(N+.5*(A@N)/np.maximum(np.asarray(A.sum(1)),1)); N=nz(N+(A@N)/np.maximum(np.asarray(A.sum(1)),1)); print(nom,'sommets',len(P),'encombrement',P.min(0).round(3),P.max(0).round(3),flush=True)
    dt=prof(P) if 'tete' in fi else np.full(len(P),-99.); greffe=dt>1.
    vues={'face':ou[0](P),'cote':ou[1](P)} if 'tete' in fi else {}; vues['autre']=vues.get('cote')
    def projette(P,N):
        """ce que les vues de la planche disent de chaque point : la somme des couleurs, et leur poids"""
        coord={'face':(P[:,0]/e+cadres[0][1],cad[3]-P[:,2]/e,np.array([0,-1.,0])),'dos':(-P[:,0]/ed+(cd[0]+cd[1])/2,cd[3]-P[:,2]/ed,np.array([0,1.,0])),'cote':(*vp(P),np.array([sg*1.,0,0])),'autre':(*vp(P),np.array([-sg*1.,0,0]))}; S=np.zeros((len(P),3)); T=np.zeros(len(P))
        for v,(u,w,d) in coord.items():
            a,m,_=R[{'cote':'profil','autre':'profil'}.get(v,v)]; dedans=nd.distance_transform_edt(m); k=np.clip(prend(dedans,u,w)/4-.5,0,1); k=k*devant(u,w,P@d,F,a.shape[0]); c=np.clip(N@d-.12,0,1); g=k*np.where(greffe,c**4*(1.5 if v=='face' else 1),c**3)*(.45 if v=='autre' else 1)
            if vues.get(v) is not None: g=g*np.where(dt<.3,np.clip(1-vues[v]/.6,0,1),1)      # le corps ne prend pas sa couleur là où l'image montre la tête
            if 'oeil' in fi and v in('cote','autre'): o=fi['oeil']; h_=(cp[3]-cp[2])/100; g=g*~(greffe&(np.hypot(u-cp[0]-o[0]*h_,w-cp[2]-o[1]*h_)<o[2]*h_))      # l'œil ne vient que de la face
            if 'sans_cote' in fi and v in('cote','autre'): g=g*~(greffe&fi['sans_cote'](*(P/H*100).T))      # de profil, les plumes sont derrière l'oreille : elles ne se peignent pas dessus
            if v=='face':
                for o in fi.get('oeil_face',()): h_=(cad[3]-cad[2])/100; g=g*~(greffe&(np.hypot(u-cad[0]-o[0]*h_,w-cad[2]-o[1]*h_)<o[2]*h_))      # ou que du profil
            S+=prend(a,u,w)*g[:,None]; T+=g
        return S,T
    if 'poil' in fi:      # la fourrure : chaque touffe du calcul ferait une petite ombre noire ; on les couche, le dessin des poils suffit
        S,T=projette(P,N); h,s,l=tsl(S/np.maximum(T,1e-6)[:,None]); k=(~greffe&(T>.003)&(l>.45)&(s<.34)).astype(float); d_=np.maximum(np.asarray(A.sum(1)).ravel(),1); q=np.asarray(A@(T>.003).astype(float)); f=lambda v,n:[v:=.5*v+.5*(A@v)/(d_ if v.ndim==1 else d_[:,None]) for _ in range(n)][-1]; k=np.clip(f(k,14)*2.2-.6,0,1)*~greffe; P=P+(f(P,fi['poil'])-P)*k[:,None]; N=normales(P,F); N=nz(f(N,2)); print('fourrure couchée',round(k.mean(),3),flush=True)
    S,T=projette(P,N)
    ok=T>np.where(dt>0,.0006,fi.get('sur',.003)); C=np.zeros((len(P),3)); C[ok]=S[ok]/T[ok,None]; ok&=~fi['efface'](*(P/H*100).T,*tsl(C)) if 'efface' in fi else True; ok&=~((dt<.3)&fi['efface_corps'](*(P/H*100).T,*tsl(C))) if 'efface_corps' in fi else True; C=etend(C,ok,A); r=np.random.default_rng(3).normal(size=len(P)); d_=np.maximum(np.asarray(A.sum(1)).ravel(),1); f=lambda v,n:[v:=.4*v+.6*(A@v)/d_ for _ in range(n)][-1]; r=f(r,3); r-=f(r,14); r/=r.std(); k=T<=0; C[k]*=(1+.13*np.clip(r[k],-2,2))[:,None]; C=np.clip(C,0,1);      # un peu de grain là où aucune vue ne montre la peau
    if 'touffe' in fi:      # un col de fourrure vu de dessus : aucune vue ne le montre, les mèches viennent d'un carré de fourrure de la planche, couchées vers le dehors
        v,x0,x1,y0,y1=fi['touffe']; a,m_,c=R[v]; h_=(c[3]-c[2])/100; t=a[int(c[2]+y0*h_):int(c[2]+y1*h_),int(c[0]+x0*h_):int(c[0]+x1*h_)]@np.array([.3,.59,.11]); t=t/nd.gaussian_filter(t,4*h_/8); t=np.clip(t,.55,1.4); ech=H/100/h_; h,s,l=tsl(C); w=(~ok&(dt<.3)&(P[:,2]>.70*H)&(l>.45)).astype(float); w=np.clip(f(w,4)*1.5-.25,0,1); q=P-[0,.02*H,0]; r_=np.hypot(q[:,0],q[:,1]); u=np.arctan2(q[:,0],q[:,1])*.17*H/ech; v_=(r_-q[:,2]+H)/ech; mir=lambda x,n:(n-1)-np.abs(x%(2*(n-1))-(n-1)); d=nd.map_coordinates(t,[mir(v_,t.shape[0]),mir(u,t.shape[1])],order=1,mode='nearest'); C=np.clip(C*(1+(d-1)*w)[:,None],0,1); print('mèches posées',round(w.mean(),3))
    print('vus',round(ok.mean(),3),'en',round(time.time()-t0),'s',flush=True); h,s,l=tsl(C); camp=(h>205)&(h<262)&(s>.30)&(l>.06)&(l<.62); os.makedirs(SORTIE,exist_ok=True)
    range_(f'{SORTIE}/{nom}.npz',P,F,C,camp,piece); leger(nom,P,F,C,camp,piece); apercu(P,F,C,N,f'{SORTIE}/{nom}.jpg',[R[v] for v in('face','profil','dos')],taille=H)
if __name__=='__main__': [fait(n) for n in sys.argv[1:]]
