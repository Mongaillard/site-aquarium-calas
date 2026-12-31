# coque360.py : d'une troupe faite de cent pièces (peau, laines, mailles, sangles, clous, poils), les quelques peaux d'un seul tenant qu'on en voit
# du dehors. Chaque pièce est semée de points ; la peau passe à R mètres d'eux, partout où le dehors arrive, puis se recolle à la matière : plus de trous,
# plus de dessous cachés, plus de sangles qui flottent. Les poils comptent par leur masse, pas brin à brin.
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
def semis(X,T,pas):
    """des points serrés (tous les `pas` mètres) sur des facettes : (sommets (n,3), parts (n,3)) à appliquer à n'importe quelle image"""
    a,b,c=(X[T[:,i]] for i in range(3)); l=np.maximum(np.maximum(np.linalg.norm(b-a,axis=1),np.linalg.norm(c-b,axis=1)),np.linalg.norm(a-c,axis=1)); s=np.clip(np.ceil(l/pas).astype(int),1,400); I=[];W=[]
    for k in np.unique(s):
        q=np.nonzero(s==k)[0]; i,j=np.meshgrid(np.arange(k+1),np.arange(k+1),indexing='ij'); m=i+j<=k; w=np.stack([i[m],j[m],k-i[m]-j[m]],1)/k
        if k==1: w=np.concatenate([w,[[1/3]*3]])
        I.append(np.repeat(T[q],len(w),0)); W.append(np.tile(w,(len(q),1)))
    return np.concatenate(I),np.concatenate(W).astype('f4')
def epure(P,pas,*autres):
    """un point par petite case suffit"""
    k=np.round(P/pas).astype(np.int64); k-=k.min(0); m=k.max(0)+1; _,i=np.unique(k[:,0]*m[1]*m[2]+k[:,1]*m[2]+k[:,2],return_index=True); return (P[i],)+tuple(a[i] for a in autres)
def bouge(q,I,W,t): Y=q.Y[t]; return (Y[I]*W[...,None]).sum(1)
def familles(R,serre=.022,glisse=.035,part=.22,bavard=None):
    """les pièces qui restent collées l'une à l'autre dans tous les gestes ne font qu'une peau ; une jupe qui glisse sur une cuisse garde la sienne. Rend, pour chaque pièce, le numéro de sa famille."""
    if getattr(R,'blocs',None): return dict(R.blocs)      # (un engin : ses blocs sont connus)
    M=[(i,q) for i,q in enumerate(R.pieces) if not q.outil]; rng=np.random.default_rng(1); P=[];K=[]; ts=np.unique(np.linspace(1,R.n-1,min(R.n-1,40)).astype(int))
    for i,q in M: n=q.Y.shape[1]; j=rng.permutation(n)[:min(n,2500 if q.genre=='maille' else 1200)]; P.append(q.Y[:,j]); K.append(np.full(len(j),i))
    K=np.concatenate(K); Y=np.concatenate([p[ts] for p in P],1); X=np.concatenate([p[0] for p in P]); D,J=cKDTree(X).query(X,24,distance_upper_bound=serre,workers=2); a=np.repeat(np.arange(len(X)),24); J=J.ravel(); ok=(J<len(X)); a,J=a[ok],J[ok]; ok=K[a]!=K[J]; a,J=a[ok],J[ok]; d=np.zeros(len(a),'f4')
    for k in range(len(ts)): d=np.maximum(d,np.linalg.norm(Y[k][a]-Y[k][J],axis=1))
    nk=int(K.max())+1; u,inv=np.unique(np.minimum(K[a],K[J])*nk+np.maximum(K[a],K[J]),return_inverse=True); L={(int(c//nk),int(c%nk)):[int(t),int(m)] for c,t,m in zip(u,np.bincount(inv),np.bincount(inv,d>glisse))}; G={i:i for i,_ in M}; pd={i:q.Y.shape[1] for i,q in M}; seul={i for i,q in M if q.nom.startswith('carquois')}      # (un carquois frôle la selle et la monture sans y tenir : il ne rejoint que ce qui bouge exactement comme lui)
    while True:      # on réunit d'abord ce qui se touche le plus ; le compte des glissements se refait pour la famille entière
        c=[(t,p) for p,(t,m) in L.items() if m<=(.02 if p[0] in seul or p[1] in seul else part)*t and t>=6]
        if not c: break
        _,(x,y)=max(c); x,y=(x,y) if pd[x]>=pd[y] else (y,x); pd[x]+=pd.pop(y); G={i:x if g==y else g for i,g in G.items()}; N={}
        for (p,q),(t,m) in L.items():
            p,q=(x if p==y else p),(x if q==y else q)
            if p!=q: k=(min(p,q),max(p,q)); v=N.setdefault(k,[0,0]); v[0]+=t; v[1]+=m
        L=N
    if bavard: [bavard(sorted({R.pieces[i].nom for i,g in G.items() if g==p})[:4],sorted({R.pieces[i].nom for i,g in G.items() if g==q})[:4],t,'contacts, glissent',round(m/t,2)) for (p,q),(t,m) in L.items()]
    # une famille minuscule (un clou, une boucle) suit sa voisine la plus proche
    for g in [g for g,n in pd.items() if n<700]:
        m=np.isin(K,[i for i in G if G[i]==g])
        if m.all(): break
        _,j=cKDTree(X[~m]).query(X[m]); k=K[~m][j]; v=np.bincount([G[int(x)] for x in k]); n=int(v.argmax()); G={i:n if h==g else h for i,h in G.items()}
    return G
def masse(Q,h,flou=1.3,seuil=.30):
    """la masse d'une fourrure : (champ signé en mètres, négatif dedans ; coin). Q : brins (n,m,3)"""
    a,b=Q[:,:-1].reshape(-1,3),Q[:,1:].reshape(-1,3); l=np.linalg.norm(b-a,axis=1); k=max(1,int(np.ceil(np.percentile(l,95)/(h*.8)))); u=(np.arange(k)+.5)/k; P=(a[:,None]*(1-u[None,:,None])+b[:,None]*u[None,:,None]).reshape(-1,3); w=np.repeat(l/k,k); o=P.min(0)-6*h; n=np.ceil((P.max(0)+6*h-o)/h).astype(int)+1; H=np.histogramdd(P,[np.arange(m+1)*h+c-h/2 for m,c in zip(n,o)],weights=w)[0].astype('f4'); H=nd.gaussian_filter(H,flou)
    v=nd.map_coordinates(H,((P-o)/h).T,order=1); s=seuil*np.percentile(v,60); m=H>s; g=(nd.distance_transform_edt(~m)-nd.distance_transform_edt(m))*h; f=np.clip((s-H)/max(s,1e-9),-1,1)*h; return np.where(np.abs(g)<=1.5*h,f,g).astype('f4'),o
def dehors(U,niveau=0.):
    """la surface où le champ passe `niveau`, vue du dehors seulement (les creux enfermés ne comptent pas), tournée vers le dehors ; en cases"""
    from skimage.measure import marching_cubes
    e,_=nd.label(U>niveau); e=e==e[0,0,0]; V,T,_,_=marching_cubes(U,niveau); a,b,c=(V[T[:,i]] for i in range(3)); nn=np.cross(b-a,c-a); nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9); ce=(a+b+c)/3; u=lambda s:nd.map_coordinates(U,(ce+nn*s).T,order=1); env=u(.4)<u(-.4); T=np.where(env[:,None],T[:,::-1],T); nn=np.where(env[:,None],-nn,nn)
    g=lambda q:tuple(np.clip(q.astype(int),0,np.array(U.shape)-1).T); T=T[e[g(np.round(ce+nn*.9))]|e[g(np.floor(ce+nn*.6))]|e[g(np.ceil(ce+nn*.6))]]; v,T=np.unique(T,return_inverse=True); return V[v],T.reshape(-1,3),e
def bande_(m,r):
    """les cases à moins de r cases d'une case pleine"""
    return nd.distance_transform_edt(~m)<=r
def enveloppe(pts,h,R,poils=(),reste=.0015):
    """la peau vue du dehors : on gonfle la matière de R mètres, on garde le contour, et on le dégonfle d'autant — les creux plus étroits que 2R (sous un lacet, entre deux doigts) restent comblés.
    pts : points semés ; poils : listes de brins. Rend sommets, facettes, le point semé le plus proche de chacun (ou -1 : du poil)"""
    champs=[masse(q,h) for q in poils]; m_=R+5*h; lo=np.min(([pts.min(0)] if len(pts) else [])+[o for _,o in champs],0)-m_; hi=np.max(([pts.max(0)] if len(pts) else [])+[o+np.array(c.shape)*h for c,o in champs],0)+m_; n=np.ceil((hi-lo)/h).astype(int)+1; loin=np.float32(R+2.5*h); U=np.full(n,loin,'f4'); ep=.85*h
    if len(pts):
        i=np.round((pts-lo)/h).astype(int); m=np.zeros(n,bool); m[tuple(i.T)]=True; m=bande_(m,R/h+2.4); c=np.argwhere(m); t=cKDTree(pts); d,_=t.query(c*h+lo,workers=2,distance_upper_bound=float(loin)); U[m]=np.minimum(d,loin).astype('f4')
    for g,o in champs:      # (chaque masse de poil a sa grille : on la replace sur la nôtre)
        q=np.round((o-lo)/h).astype(int); d=(o-lo)/h-q; g=nd.shift(g,d,order=1,mode='nearest') if np.abs(d).max()>.02 else g; s=tuple(slice(a,a+x) for a,x in zip(q,g.shape)); U[s]=np.minimum(U[s],g)
    V,_,e=dehors(U,R); t2=cKDTree(V); m=~e; m&=bande_(e,R/h+2.5); c=np.argwhere(m); d,_=t2.query(c,workers=2); r=R-ep; W=np.where(e,np.float32(r),np.float32(-2*h)); W[m]=np.maximum(r-d*h,-2*h); V,T,_=dehors(W); V=V*h+lo
    G=np.stack([nd.map_coordinates(x,((V-lo)/h).T,order=1) for x in np.gradient(nd.gaussian_filter(W,.7))],1); G/=np.maximum(np.linalg.norm(G,axis=1,keepdims=True),1e-9); V=lisse(V,T,2); V=V-G*(ep-reste); pr=np.full(len(V),-1)
    if len(pts):
        d,j=t.query(V,workers=2); m=np.ones(len(V),bool)
        for g,o in champs: q=((V-o)/h).T; m&=~(nd.map_coordinates(g,q,order=1,mode='constant',cval=9.)<np.minimum(d-.001,.004))
        pr[m]=j[m]
    return V,T,pr
def lisse(V,T,tours=2,fige=None):
    """les marches des petits cubes s'effacent (sans que rien ne rétrécisse : un pas dedans, un pas dehors)"""
    from scipy.sparse import coo_matrix
    n=len(V); e=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]); A=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(n,n)).tocsr(); A=((A+A.T)>0).astype(float); k=np.maximum(np.asarray(A.sum(1)).ravel(),1)
    for _ in range(tours):
        for s in(.5,-.52): V=V+s*(A@V/k[:,None]-V)
    return V
