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
    for r in [i for i,q in M if q.nom=='robe']:      # (la toison d'une bête et sa peau : au cou d'un ours elles glissent assez pour faire deux coques, qui se percent l'une l'autre)
        for i,q in M:
            if q.nom=='soies': L[min(r,i),max(r,i)]=[10**8,0]
    while True:      # on réunit d'abord ce qui se touche le plus ; le compte des glissements se refait pour la famille entière
        c=[(t,p) for p,(t,m) in L.items() if m<=(.02 if p[0] in seul or p[1] in seul else part)*t and t>=6]
        if not c: break
        _,(x,y)=max(c); x,y=(x,y) if pd[x]>=pd[y] else (y,x); pd[x]+=pd.pop(y); G={i:x if g==y else g for i,g in G.items()}; N={}
        for (p,q),(t,m) in L.items():
            p,q=(x if p==y else p),(x if q==y else q)
            if p!=q: k=(min(p,q),max(p,q)); v=N.setdefault(k,[0,0]); v[0]+=t; v[1]+=m
        L=N
    if bavard: [bavard(sorted({R.pieces[i].nom for i,g in G.items() if g==p})[:4],sorted({R.pieces[i].nom for i,g in G.items() if g==q})[:4],t,'contacts, glissent',round(m/t,2)) for (p,q),(t,m) in L.items()]
    # une famille minuscule (un clou, une boucle, un étrier) suit sa voisine la plus proche
    for g in [g for g,n in pd.items() if n<700]:
        m=np.isin(K,[i for i in G if G[i]==g])
        if m.all(): break
        gk=np.array([G.get(int(x),-1) for x in range(nk)])[K]; c=[]      # (la plus proche dans tous les gestes : un étrier frôle la botte, mais reste à la selle quand l'homme tombe)
        for h in pd:
            o=np.nonzero(gk==h)[0] if h!=g else ()
            if len(o): _,j=cKDTree(X[o]).query(X[m],workers=2); e=np.zeros(len(j),'f4'); j=o[j]; [np.maximum(e,np.linalg.norm(y[m]-y[j],axis=1),out=e) for y in Y]; c.append((float(np.median(e)),h))
        n=min(c)[1]; G={i:n if h==g else h for i,h in G.items()}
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
def jambes(R,TOUT):
    """pour chaque point relevé : 1 s'il suit la jambe gauche, -1 la droite, 0 ni l'une ni l'autre (une jupe, une culotte). None sans jambes"""
    os_={k[1]:v for k,v in R.os.items() if k[0]=='squelette'}; J={c:[b+c for b in('thigh_','calf_','foot_') if b+c in os_] for c in 'lr'}
    if len(J['l'])<3 or len(J['r'])<3 or 'pelvis' not in os_: return None
    ts=np.unique(np.linspace(1,R.n-1,min(R.n-1,10)).astype(int)); X=TOUT[0].astype('f4')
    def ecart(b):
        e=np.zeros(len(X),'f4')
        for t in ts: M=os_[b][t]@np.linalg.inv(os_[b][0]); e+=np.linalg.norm(X@M[:3,:3].T.astype('f4')+M[:3,3].astype('f4')-TOUT[t],axis=1)
        return e/len(ts)
    g,d=(np.minimum.reduce([ecart(b) for b in J[c]]) for c in 'lr'); m=ecart('pelvis'); p=.06*float(np.ptp(X[:,2]))/1.8      # (deux genoux de fourrure se touchent et passent un peu la ligne du milieu : ils restent chacun à leur jambe)
    return ((g<.35*np.minimum(d,m))&(X[:,0]>-p)).astype('i1')-((d<.35*np.minimum(g,m))&(X[:,0]<p)).astype('i1')
def enveloppe(pts,h,R,poils=(),reste=.0015,cp=None,cq=None):
    """la peau vue du dehors : on gonfle la matière de R mètres, on garde le contour, et on le dégonfle d'autant — les creux plus étroits que 2R (sous un lacet, entre deux doigts) restent comblés.
    pts : points semés ; poils : listes de brins ; cp, cq : de quelle jambe sont chaque point, chaque brin — deux grosses bottes qui se frôlent ne se soudent pas. Rend sommets, facettes, le point semé le plus proche de chacun (ou -1 : du poil)"""
    cp=np.zeros(len(pts),int) if cp is None else np.asarray(cp); cq=[np.zeros(len(q),int) for q in poils] if cq is None else cq; bouts=[c for c in(1,-1) if (cp==c).sum()+sum((x==c).sum() for x in cq)>300]; bouts=bouts if len(bouts)==2 else []; cp,cq=(cp,cq) if bouts else (cp*0,[x*0 for x in cq])
    champs=[(*masse(q[x==c],h),c) for q,x in zip(poils,cq) for c in(0,*bouts) if (x==c).sum()>(30 if c else 0)]; m_=R+5*h; lo=np.min(([pts.min(0)] if len(pts) else [])+[o for _,o,_ in champs],0)-m_; hi=np.max(([pts.max(0)] if len(pts) else [])+[o+np.array(c.shape)*h for c,o,_ in champs],0)+m_; n=np.ceil((hi-lo)/h).astype(int)+1; loin=np.float32(R+2.5*h); ep=.85*h; U_={}; r=R-ep
    for k in(0,*bouts):
        U=np.full(n,loin,'f4'); P=pts[cp==k] if len(pts) else pts
        if len(P):
            i=np.round((P-lo)/h).astype(int); m=np.zeros(n,bool); m[tuple(i.T)]=True; m=bande_(m,R/h+2.4); c=np.argwhere(m); d,_=cKDTree(P).query(c*h+lo,workers=2,distance_upper_bound=float(loin)); U[m]=np.minimum(d,loin).astype('f4')
        for g,o,x in champs:      # (chaque masse de poil a sa grille : on la replace sur la nôtre)
            if x!=k: continue
            q=np.round((o-lo)/h).astype(int); d=(o-lo)/h-q; g=nd.shift(g,d,order=1,mode='nearest') if np.abs(d).max()>.02 else g; s=tuple(slice(a,a+y) for a,y in zip(q,g.shape)); U[s]=np.minimum(U[s],g)
        U_[k]=U
    def ferme(U):      # gonflée, puis dégonflée ; négatif dedans
        if not (U<R).any(): return np.full(n,np.float32(r))
        V,_,e=dehors(U,R); t2=cKDTree(V); m=~e; m&=bande_(e,R/h+2.5); c=np.argwhere(m); d,_=t2.query(c,workers=2); W=np.where(e,np.float32(r),np.float32(-2*h)); W[m]=np.maximum(r-d*h,-2*h); return W
    W=ferme(U_[0]); xs=(lo[0]+np.arange(n[0])*h)[:,None,None]
    for k in bouts: W=np.minimum(W,np.maximum(ferme(np.minimum(U_[0],U_[k])),(.6*h-k*xs).astype('f4')))
    V,T,_=dehors(W); V=V*h+lo
    G=np.stack([nd.map_coordinates(x,((V-lo)/h).T,order=1) for x in np.gradient(nd.gaussian_filter(W,.7))],1); G/=np.maximum(np.linalg.norm(G,axis=1,keepdims=True),1e-9); V=lisse(V,T,2); V=V-G*(ep-reste); pr=np.full(len(V),-1); cv=np.where(V[:,0]>0,1,-1) if bouts else np.zeros(len(V),int)
    if len(pts):
        for k in bouts or [0]:
            v=np.flatnonzero(cv==k); i=np.flatnonzero(cp!=-k) if bouts else np.arange(len(pts))
            if not len(v) or not len(i): continue
            d,j=cKDTree(pts[i]).query(V[v],workers=2); m=np.ones(len(v),bool)
            for g,o,x in champs:
                if x in(0,k): q=((V[v]-o)/h).T; m&=~(nd.map_coordinates(g,q,order=1,mode='constant',cval=9.)<np.minimum(d-.001,.004))
            pr[v[m]]=i[j[m]]
    return V,T,pr
def lisse(V,T,tours=2,fige=None):
    """les marches des petits cubes s'effacent (sans que rien ne rétrécisse : un pas dedans, un pas dehors)"""
    from scipy.sparse import coo_matrix
    n=len(V); e=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]); A=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(n,n)).tocsr(); A=((A+A.T)>0).astype(float); k=np.maximum(np.asarray(A.sum(1)).ravel(),1)
    for _ in range(tours):
        for s in(.5,-.52): V=V+s*(A@V/k[:,None]-V)
    return V
