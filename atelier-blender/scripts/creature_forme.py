# creature_forme.py <nom> [face=1] [profil=1] : d'une forme brute calculée d'après l'image de face, un modèle à sa taille, recalé sur les trois vues de la planche et peint avec elles.
#   entrées : <FORMES>/<nom>-face-<n>.npz (V, F), <IMAGES>/<nom>-{face,profil,dos}.webp, sur fond blanc ;  sortie : <SORTIE>/<nom>.npz (P, F, C, camp) et <SORTIE>/<nom>.jpg, ses quatre côtés à côté de la planche
# Repère de l'atelier : face -Y, gauche +X, Z haut, mètres, pieds au sol.
import sys,os; import numpy as np
from PIL import Image
from scipy import ndimage as nd, sparse as sp
FORMES,IMAGES,SORTIE=(os.environ.get(k,v) for k,v in(('FORMES','/content/formes'),('IMAGES','/content/images'),('SORTIE','/content/modeles')))
# taille : du sol au sommet, coiffe comprise ; vers : où regarde la vue de côté (g : la gauche de l'image, on y voit son flanc gauche) ; seuil : ce qui dépasse de la vue de côté de plus de tant est retiré (une queue inventée)
FICHES={'croco':dict(taille=1.90,vers='g'),'crapaud':dict(taille=1.74,vers='d',seuil=.05),'hibou':dict(taille=1.96,vers='d'),'morse':dict(taille=1.92,vers='d'),'epouvantail':dict(taille=2.00,vers='d'),'kappa':dict(taille=1.84,vers='g'),'chauve':dict(taille=1.98,vers='d')}
nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def vue(nom,v):
    """l'image (0..1), son détourage, et le cadre de la silhouette"""
    a=np.asarray(Image.open(f'{IMAGES}/{nom}-{v}.webp').convert('RGB')).astype(float)/255; blanc=a.min(2)>.965; l,_=nd.label(blanc); bord=set(np.unique(np.r_[l[0],l[-1],l[:,0],l[:,-1]]))-{0}; m=~np.isin(l,list(bord)); m=nd.binary_opening(m,iterations=1); l,n=nd.label(m); t=nd.sum(m,l,range(1,n+1)); m=np.isin(l,[i+1 for i in range(n) if t[i]>.01*t.max()]); y=np.flatnonzero(m.any(1)); x=np.flatnonzero(m.any(0)); return a,m,(x[0],x[-1]+1,y[0],y[-1]+1)
def normales(P,F):
    a=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); n=np.zeros_like(P); [np.add.at(n,F[:,k],a) for k in range(3)]; return nz(n)
def voisins(P,F):
    i=np.r_[F[:,0],F[:,1],F[:,2],F[:,1],F[:,2],F[:,0]]; j=np.r_[F[:,1],F[:,2],F[:,0],F[:,0],F[:,1],F[:,2]]; A=sp.csr_matrix((np.ones(len(i),'f4'),(i,j)),shape=(len(P),)*2); A.data[:]=1; return A
def ombre(u,v,n):
    """la silhouette d'un nuage de points (u, v en pixels)"""
    m=np.zeros((n,n),bool); i,j=v.astype(int),u.astype(int); k=(i>=0)&(j>=0)&(i<n)&(j<n); m[i[k],j[k]]=1; return nd.binary_closing(m,iterations=2)
def recale(u,v,m,cadre,libre=True):
    """l'échelle et le décalage qui posent les points (u à droite, v en haut, en unités de la forme) sur la silhouette m ; rend (su, tu, sv, tv) : pixel = s*x+t"""
    from scipy.optimize import minimize
    x0,x1,y0,y1=cadre; s=(y1-y0)/(v.max()-v.min()); p0=np.array([s,(x0+x1)/2-s*(u.max()+u.min())/2,-s,y1+s*v.min()]); k=4; n=m.shape[0]//k; mk=m[:n*k,:n*k].reshape(n,k,n,k).mean((1,3))>.5; r=np.random.default_rng(1).permutation(len(u))[:160000]; uu,vv=u[r],v[r]; D=nd.distance_transform_edt(~mk)
    def cout(q):
        p=p0*[1+q[0],1,1+q[2],1]+[0,q[1]*20-p0[0]*q[0]*(u.max()+u.min())/2,0,q[3]*20-p0[2]*q[2]*(v.max()+v.min())/2]; o=ombre((p[0]*uu+p[1])/k,(p[2]*vv+p[3])/k,n); return 1-(o&mk).sum()/max((o|mk).sum(),1)
    b=minimize(cout,np.zeros(4),method='Nelder-Mead',options=dict(initial_simplex=np.vstack([np.zeros(4),np.eye(4)*[.04,.3,.02,.2]]),maxiter=160)); q=b.x; p=p0*[1+q[0],1,1+q[2],1]+[0,q[1]*20-p0[0]*q[0]*(u.max()+u.min())/2,0,q[3]*20-p0[2]*q[2]*(v.max()+v.min())/2]; return p,1-b.fun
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
def range_(f,P,F,C,camp): np.savez_compressed(f,P=P.astype('f4'),F=F.astype('i4'),C=(np.clip(C,0,1)*255).round().astype('u1'),camp=camp)
def leger(nom,P,F,C,camp,n=80000):
    """le même, pour les images du jeu et les poids : moins de facettes, les couleurs des points voisins ; et l'arme, détourée"""
    import pymeshlab; from scipy.spatial import cKDTree
    s=pymeshlab.MeshSet(); s.add_mesh(pymeshlab.Mesh(P,F)); s.meshing_decimation_quadric_edge_collapse(targetfacenum=n,preservenormal=True,planarquadric=True); s.meshing_remove_duplicate_vertices(); s.meshing_remove_unreferenced_vertices(); m=s.current_mesh(); p,f=m.vertex_matrix(),m.face_matrix(); i=cKDTree(P).query(p,k=6)[1]; range_(f'{SORTIE}/{nom}-jeu.npz',p,f,C[i].mean(1),camp[i].mean(1)>.5)
    a,m,_=vue(nom,'arme'); Image.fromarray((np.dstack([a,nd.gaussian_filter(m.astype(float),.6)])*255).astype('uint8')).save(f'{SORTIE}/{nom}-arme.png')
def fait(nom,face=1,profil=1):
    fi=FICHES[nom]; q=np.load(f'{FORMES}/{nom}-face-{face}.npz'); P=q['V'].astype(float)[:,[0,2,1]]*[1,-1,1]; F=q['F'].astype(int); H=fi['taille']; R={v:vue(nom,v) for v in('face','profil','dos')}
    a=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]])
    if (a*P[F].mean(1)).sum()<0: F=F[:,::-1]      # les facettes regardent dehors
    (su,tu,sv,tv),iou=recale(P[:,0],P[:,2],*R['face'][1:]); cad=R['face'][2]; e=H/(cad[3]-cad[2]); P=np.stack([(su*P[:,0]+tu-(cad[0]+cad[1])/2)*e,P[:,1]*su*e,(cad[3]-(sv*P[:,2]+tv))*e],1); print(nom,'face',round(iou,3),'étirement',round(-su/sv,3),flush=True)
    mid=(P[:,1].max()+P[:,1].min())/2; P[:,1]-=mid; sg=1 if fi['vers']=='g' else -1      # u de la vue de côté : sg*y
    (su,tu,sv,tv),iou=recale(sg*P[:,1],P[:,2],*R['profil'][1:]); cp=R['profil'][2]; ep=H/(cp[3]-cp[2]); print(nom,'côté',round(iou,3),'profondeur x',round(su*ep,3),'hauteur x',round(-sv*ep,3),flush=True); A=voisins(P,F)
    if 'seuil' in fi:
        D=nd.distance_transform_edt(~R['profil'][1])*ep; k=prend(D,su*sg*P[:,1]+tu,sv*P[:,2]+tv)<fi['seuil']; print('retirés',int((~k).sum())); P,F=garde(P,F,k); A=voisins(P,F)
    l=sp.csgraph.connected_components(A,directed=False)[1]; n=np.bincount(l); k=n[l]>300; P,F=garde(P,F,k); print('morceaux',len(n),'gardés',int((n>300).sum()),'sommets',len(P),flush=True); A=voisins(P,F)
    N=normales(P,F); N=nz(N+.5*(A@N)/np.maximum(np.asarray(A.sum(1)),1)); coord={'face':(P[:,0]/e+(cad[0]+cad[1])/2,cad[3]-P[:,2]/e,np.array([0,-1.,0]))}; cd=R['dos'][2]; ed=H/(cd[3]-cd[2]); coord['dos']=(-P[:,0]/ed+(cd[0]+cd[1])/2,cd[3]-P[:,2]/ed,np.array([0,1.,0])); up=(su*sg*P[:,1]+tu,sv*P[:,2]+tv); coord['cote']=(*up,np.array([sg*1.,0,0])); coord['autre']=(*up,np.array([-sg*1.,0,0]))
    S=np.zeros((len(P),3)); T=np.zeros(len(P))
    for v,(u,w,d) in coord.items():
        a,m,_=R[{'cote':'profil','autre':'profil'}.get(v,v)]; dedans=nd.distance_transform_edt(m); k=np.clip(prend(dedans,u,w)/4-.5,0,1); k=k*devant(u,w,P@d,F,a.shape[0]); g=k*np.clip(N@d-.12,0,1)**3*(.45 if v=='autre' else 1); S+=prend(a,u,w)*g[:,None]; T+=g
    ok=T>.003; C=np.zeros((len(P),3)); C[ok]=S[ok]/T[ok,None]; C=np.clip(etend(C,ok,A),0,1); print('vus',round(ok.mean(),3),flush=True); h,s,l=tsl(C); camp=(h>205)&(h<262)&(s>.30)&(l>.06)&(l<.62); os.makedirs(SORTIE,exist_ok=True)
    range_(f'{SORTIE}/{nom}.npz',P,F,C,camp); leger(nom,P,F,C,camp); apercu(P,F,C,N,f'{SORTIE}/{nom}.jpg',[R[v] for v in('face','profil','dos')],taille=H)
if __name__=='__main__':
    k=dict(a.split('=') for a in sys.argv[2:]); fait(sys.argv[1],**{a:int(b) for a,b in k.items()})
