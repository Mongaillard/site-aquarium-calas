# attache360.py : trouve comment des os rigides, quatre au plus par point, refont au mieux des trajectoires relevées — quel que soit ce qui les a
# produites (armature, étoffe calculée, arme tenue). On part des vrais os ; là où ils ne suffisent pas (une cape, un pan de robe), on en ajoute.
#   X (n,3) la pose de base ; Y (F,n,3) les places ; B (K,F,3,4) les os : pose de base -> image
import numpy as np
from scipy.spatial import cKDTree
def rigides(X,Y,W=None):
    """le meilleur déplacement rigide de chaque paquet : X (m,k,3), Y (m,k,3), W (m,k) -> (m,3,4)"""
    W=np.ones(X.shape[:2]) if W is None else W; s=np.maximum(W.sum(1,keepdims=True),1e-12); x0=(X*W[...,None]).sum(1)/s; y0=(Y*W[...,None]).sum(1)/s; H=np.einsum('mk,mki,mkj->mij',W,X-x0[:,None],Y-y0[:,None]); H=H+np.eye(3)*1e-10; U,_,Vt=np.linalg.svd(H); d=np.sign(np.linalg.det(np.einsum('mij,mjk->mik',U,Vt))); Vt=Vt.copy(); Vt[:,2]*=d[:,None]; R=np.einsum('mji,mkj->mik',Vt,U); return np.concatenate([R,(y0-np.einsum('mij,mj->mi',R,x0))[...,None]],2)
def applique_(B,X): return np.einsum('...ij,nj->...ni',B[...,:3],X)+B[...,None,:,3]      # (K,F,n,3)
def simplexe(G,h,tours=150,w=None):
    """min w'Gw - 2h'w avec w >= 0 et somme 1, pour beaucoup de points à la fois. G (n,k,k), h (n,k)"""
    n,k=h.shape; w=np.full((n,k),1/k) if w is None else w; L=np.maximum(np.abs(G).sum(2).max(1),1e-12)[:,None]; z=w; t=1.
    for _ in range(tours):      # (gradient projeté, accéléré)
        g=np.einsum('nij,nj->ni',G,z)-h; v=z-g/L; u=np.sort(v,1)[:,::-1]; c=np.cumsum(u,1)-1; r=np.arange(1,k+1); m=(u-c/r>0).sum(1)-1; q=np.maximum(v-(c[np.arange(n),m]/(m+1))[:,None],0); t2=(1+np.sqrt(1+4*t*t))/2; z=q+(t-1)/t2*(q-w); w=q; t=t2
    return w
def raides(X,Y,B):
    """l'écart (au carré, moyen) de chaque point s'il suivait un seul os. (K,n)"""
    return np.stack([((applique_(b,X)-Y)**2).sum(2).mean(0) for b in B]).astype('f4')
def parts(X,Y,B,nb=4,essai=24,Z=None):
    """pour chaque point, ses `nb` os et leurs parts. Rend W (n,K)"""
    n=len(X); K,F=B.shape[:2]; Z=raides(X,Y,B) if Z is None else Z; ch=(np.argpartition(Z,min(essai,K)-1,0)[:essai] if K>essai else np.tile(np.arange(K)[:,None],(1,n))).T; k=ch.shape[1]; W=np.zeros((n,K))
    for s in range(0,n,1200):
        i=np.arange(s,min(s+1200,n)); c=ch[i]; b=B[c].reshape(-1,F,3,4); x=np.repeat(X[i],k,0); M=(b[...,:3]@x[:,None,:,None])[...,0]+b[...,3]; M=M.reshape(len(i),k,F,3)-Y[:,i].transpose(1,0,2)[:,None]; M=M.reshape(len(i),k,-1).astype('f4')      # (relatif au but : la somme des parts vaut 1)
        G=(M@M.transpose(0,2,1)).astype(float)/F; G=G+np.eye(k)*1e-9; w=simplexe(G,np.zeros((len(i),k)),90)
        if k>nb:
            o=np.argsort(-w,1)[:,:nb]; G4=np.take_along_axis(np.take_along_axis(G,o[:,:,None],1),o[:,None,:],2); w4=simplexe(G4,np.zeros((len(i),nb)),120); W[i[:,None],np.take_along_axis(c,o,1)]=w4
        else: W[i[:,None],c]=w
    return W
def refait(X,B,W):
    R_=np.zeros((B.shape[1],len(X),3))
    for k in range(len(B)):
        m=W[:,k]>0
        if m.any(): R_[:,m]+=W[m,k][None,:,None]*applique_(B[k],X[m])
    return R_
def ecarts(X,Y,B,W): return np.linalg.norm(refait(X,B,W)-Y,axis=2)      # (F,n), en mètres
def affine(X,Y,B,W,libres,poids=None,tenue=.02):
    """les parts étant fixées, le meilleur mouvement de chaque os libre (l'un après l'autre) ; tenue : ce qui le retient à sa place d'avant"""
    B=B.copy(); S=refait(X,B,W); om=np.ones(len(X)) if poids is None else poids
    for k in libres:
        w=W[:,k]; m=np.nonzero(w>1e-3)[0]
        if len(m)<4: continue
        w=w[m]; x=X[m]; a=applique_(B[k],x); Q=(Y[:,m]-S[:,m]+w[None,:,None]*a)/w[None,:,None]; c=om[m]*w**2; F=len(Q)      # Q, le but de cet os : ce que les autres laissent
        s=c.sum()*tenue/len(x); X2=np.broadcast_to(np.concatenate([x,x]),(F,2*len(x),3)); Y2=np.concatenate([Q,a],1); W2=np.broadcast_to(np.concatenate([c,np.full(len(x),s)]),(F,2*len(x))); B[k]=rigides(X2,Y2,W2); S[:,m]+=w[None,:,None]*(applique_(B[k],x)-a)
    return B
def choisies(Y,k,gestes=None):
    """k images aussi différentes que possible : assez pour juger des os"""
    F=len(Y)
    if F<=k: return np.arange(F)
    if gestes:      # chaque geste a sa part : une chute au sol, toute différente du reste, prendrait sinon toutes les places
        k1=max(4,k//len(gestes)); return np.unique(np.concatenate([[0]]+[d+choisies(Y[d:d+n],k1) for d,n in gestes]))
    j=np.random.default_rng(0).permutation(Y.shape[1])[:300]; Q=Y[:,j]; pris=[0]; d=((Q-Q[0])**2).sum((1,2))
    while len(pris)<k: i=int(d.argmax()); pris.append(i); d=np.minimum(d,((Q-Q[i])**2).sum((1,2)))
    return np.sort(pris)
def attache(X,Y,B,noms,plafond,seuil=.006,libre=True,poids=None,dit=None,tours=4,fixes=(),images=34,perte=.00018,gestes=None):
    """B : les vrais os. Rend B, noms, W. Ajoute des os (« etoffe1 »…) tant qu'il reste mieux à faire, puis en retire s'il y en a trop. libre : les vrais os peuvent s'ajuster un peu ; fixes : ceux qu'on n'enlève jamais"""
    n=len(X); om=np.ones(n) if poids is None else poids; noms=list(noms); f=choisies(Y,images,gestes); y=Y[f]; Z=raides(X,y,B[:,f]); W=parts(X,y,B[:,f],Z=Z); err=lambda i=slice(None),w=None,b=None:((refait(X[i],(B if b is None else b)[:,f],W[i] if w is None else w)-y[:,i])**2).sum(2).mean(0)
    e2=err()
    def bilan(t):
        if dit: e=np.linalg.norm(refait(X,B,W)-Y,axis=2)[1:]; dit(t,len(noms),'os, écart moyen',round(1e3*float((e*om).mean()/om.mean()),1),'mm, 99e centile',round(1e3*float(np.percentile(e,99)),1),'mm')
    def ote(k,m=None,w=None):
        nonlocal B,W,noms,Z,e2
        g=[j for j in range(len(noms)) if j!=k]; W=W[:,g]; B=B[g]; Z=Z[g]; noms=[noms[j] for j in g]
        if m is not None: W[m]=w; e2[m]=err(m)
    def retire(jusqua,perte):
        """un os dont les voisins feraient aussi bien le travail s'en va"""
        for k in [k for k in range(len(noms))[::-1] if W[:,k].sum()<1e-6 and noms[k] not in fixes]: ote(k)
        def prix(k):
            m=np.nonzero(W[:,k]>0)[0]; g=[j for j in range(len(noms)) if j!=k]
            w=parts(X[m],y[:,m],B[g][:,f],Z=Z[g][:,m]); d=err(m,w,B[g])-e2[m]; return float((om[m]*d).sum()/om.sum())+(.004*max(0.,float(d.max())) if len(m) else 0.),m,w      # (le pire point compte aussi : les orteils pèsent peu, mais un pied qui ne plie pas se voit)
        if len(noms)<2: return
        C={noms[k]:prix(k) for k in range(len(noms)) if noms[k] not in fixes}
        while C and len(noms)>1:
            nom=min(C,key=lambda a:C[a][0]); k=noms.index(nom); c,m,w=prix(k)
            if len(noms)<=jusqua and c>perte: break
            v=set(np.nonzero(W[m].sum(0)>0)[0].tolist())|set(np.nonzero(w.sum(0)>0)[0].tolist()); touches={noms[j] for j in range(len(noms)) if W[m][:,j].any()}; ote(k,m,w); C.pop(nom)
            if len(noms)<2: break      # (le dernier os n'a plus de voisin à qui se comparer)
            for t in touches|{noms[j] for j in range(len(noms)) if w[:,j].any()}:
                if t in C: C[t]=prix(noms.index(t))
    bilan('vrais os'); retire(plafond,.0005**2); bilan('utiles'); t=cKDTree(X); _,v12=t.query(X,min(12,n)); num=0
    while len(noms)<plafond+3 and num<80:
        e=np.sqrt(e2)
        if np.percentile(e,99)<seuil and e.max()<2.5*seuil: break
        # les régions les plus mal rendues : le point le pire (adouci par ses voisins) et ceux qui bougent comme lui
        ad=(e*np.sqrt(om))[v12].mean(1); prises=[]; neufs=[]
        for c in np.argsort(-ad)[:max(1,n//6)]:
            if len(prises)>=min(3,plafond+3-len(noms)) or (prises and ad[c]<.45*ad[prises[0]]): break
            if any(np.linalg.norm(X[c]-X[p])<.20 for p in prises): continue
            d,j=t.query(X[c],min(n,90)); j=j[(d<.22)&(e[j]>.35*e[c])]; j=j if len(j)>=6 else v12[c]; prises.append(int(c)); b=rigides(np.broadcast_to(X[j],(len(Y),len(j),3)),Y[:,j]); num+=1; neufs.append(b); noms.append(f'etoffe{num}')
        a=len(B); B=np.concatenate([B,np.stack(neufs)]); W=np.concatenate([W,np.zeros((n,len(neufs)))],1); Z=np.concatenate([Z,raides(X,y,B[a:,f])])
        for passe in(0,1):
            m=np.nonzero((np.argpartition(Z,8,0)[:9]>=a).any(0))[0] if len(Z)>9 else np.arange(n); w=parts(X[m],y[:,m],B[:,f],Z=Z[:,m]); q=err(m,w); mieux=(q<e2[m])|(W[m][:,a:]>0).any(1); W[m[mieux]]=w[mieux]; e2[m[mieux]]=q[mieux]
            if passe==0: B=affine(X,Y,B,W,range(a,len(B)),om); Z[a:]=raides(X,y,B[a:,f]); e2=err()
    bilan('avec étoffes'); retire(plafond,perte**2)
    L=[k for k in range(len(noms)) if libre or noms[k].startswith('etoffe')]
    for _ in range(tours): B=affine(X,Y,B,W,L,om); Z=raides(X,y,B[:,f]); w=parts(X,y,B[:,f],Z=Z); a=err(); q=err(slice(None),w); W=np.where((q<a)[:,None],w,W); e2=np.minimum(a,q)
    bilan('ajustés'); return B,noms,W
