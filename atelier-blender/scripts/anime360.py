# anime360.py <nom> : une troupe en vraie 3D animée, légère, pour la vue à 360° du jeu. Mêmes fichiers que les bêtes (betes360.py) :
#   jeu/assets/vue360/<nom>.bin (la forme), <nom>-gestes.bin (les os, image par image), <nom>.webp (couleurs et lumière d'ensemble ; l'opacité dit
#   l'étoffe du camp : 255 rien, 128 étoffe entière), et sa ligne dans modeles.json.
#   Réglages : DOSSIER (où écrire) TEX=512 GR=4 ECH=2 (finesse de la cuisson) FILS=2 FACETTES=4000 OS=45 ; RELEVE=<fichier> : garde le relevé pour les essais
# La marche à suivre : releve360 (où va chaque point), coque360 (la peau vue du dehors), reduit360 (peu de facettes), attache360 (des os), cuisson360 (l'image).
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from releve360 import *; from coque360 import *; from reduit360 import *; from attache360 import *
import json,zlib
ICI360=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); JEU_=np.array([[1,0,0],[0,0,1],[0,-1,0]],float)
PXM_=25.65; COMBLE=.013      # les creux plus étroits que deux fois ceci se bouchent : de loin, un lacet est une couleur, pas un relief
class Peau:
    """une peau d'un seul tenant et de quoi la suivre : V (n,3), T, I (n,3) et W (n,3) : sur quels points relevés, dans quelles parts"""
    def __init__(s,V,T,I,W,TOUT): s.V,s.T,s.I,s.W,s.TOUT=V,T,I,W,TOUT; s.ec=V-(TOUT[0][I]*W[...,None]).sum(1)
    def a(s,t,j=None): j=slice(None) if j is None else j; return (s.TOUT[t][s.I[j]]*s.W[j][...,None]).sum(1)+s.ec[j]
    def garde(s,k):      # k : les facettes gardées
        v,t=compacte(s.T[k]); return Peau(s.V[v],t,s.I[v],s.W[v],s.TOUT)
def peau_de(L,TOUT,h,R,reste=.0015,poil_h=None,cote=None):
    """L : [(pièce, place de son premier point dans TOUT)]"""
    P=[];I=[];W=[];poils=[];bI=[]
    for q,d in L:
        if q.genre=='poil': poils.append(q.tous); bI.append(d+np.arange(q.Y.shape[1])); continue
        i,w=semis(q.Y[0],q.T,h*.7); P.append((q.Y[0][i]*w[...,None]).sum(1)); I.append(i+d); W.append(w)
    if P: P,I,W=epure(np.concatenate(P),h*.45,np.concatenate(I),np.concatenate(W))
    else: P,I,W=np.zeros((0,3)),np.zeros((0,3),int),np.zeros((0,3))
    cp=cote[I[np.arange(len(I)),W.argmax(1)]] if cote is not None and len(I) else None; cq=[cote[b][cKDTree(TOUT[0][b]).query(p[:,p.shape[1]//2],workers=2)[1]] for p,b in zip(poils,bI)] if cote is not None else None; V,T,pr=enveloppe(P,h,R,poils,reste,cp,cq); V=lisse(V,T,2); vi=np.zeros((len(V),3),int); vw=np.zeros((len(V),3)); m=pr>=0; vi[m]=I[pr[m]]; vw[m]=W[pr[m]]
    if (~m).any():
        bI=np.concatenate(bI); cb=cote[bI] if cote is not None else np.zeros(len(bI),int); v=np.flatnonzero(~m)
        for c in(1,-1):      # (le poil d'une jambe ne suit jamais l'autre)
            a=v[(V[v,0]>0)==(c>0)]; b=bI[cb!=-c]
            if len(a) and len(b)>=3: _,j=cKDTree(TOUT[0][b]).query(V[a],3,workers=2); vi[a]=b[j]; vw[a]=1/3
    p=Peau(V,T,vi,vw,TOUT); p.poil=~m; return p
def visibles(peaux,ts,hauts=(17,38,60,82),tours=12,case=.009):
    """pour chaque point de chaque peau : dans quelle part des images et des côtés le voit-on ? (chaque image, vue tout autour, à plusieurs hauteurs)"""
    P0=np.concatenate([p.V for p in peaux]); k=np.concatenate([np.full(len(p.V),i) for i,p in enumerate(peaux)]); s,j=epure(P0+k[:,None]*50.,.0075,np.arange(len(P0))); ou=np.concatenate([[0],np.cumsum([len(p.V) for p in peaux])]); jp=[j[(j>=ou[i])&(j<ou[i+1])]-ou[i] for i in range(len(peaux))]; n=[len(x) for x in jp]; vu=np.zeros(sum(n)); tot=0
    for t in ts:
        Q=[p.a(t) for p in peaux]; X=np.concatenate([q[x] for q,x in zip(Q,jp)]); Nn=np.concatenate([cotes_(q,p.T)[x] for p,q,x in zip(peaux,Q,jp)])
        for e in hauts:
            for a in range(tours):
                az,el=2*np.pi*(a+.5*(e>20))/tours,np.radians(e); f=np.array([np.sin(az)*np.cos(el),-np.cos(az)*np.cos(el),np.sin(el)]); d=np.array([np.cos(az),np.sin(az),0]); u=np.cross(f,d); x=np.floor(X@d/case).astype(np.int64); y=np.floor(X@u/case).astype(np.int64); x-=x.min(); y-=y.min(); c=x*(y.max()+1)+y; z=X@f; o=np.argsort(z); B=np.full(c.max()+1,-9.); B[c[o]]=z[o]; n_=Nn@f; vu+=(n_>.08)&(z>=B[c]-.003-case*np.minimum(np.sqrt(np.maximum(1-n_*n_,0))/np.maximum(n_,.08),2.5)); tot+=1
                if e>70 and a>=2: break
    vu/=tot; R_=[]; d=0
    for p,x,m in zip(peaux,jp,n): _,q=cKDTree(p.V[x]).query(p.V,4,workers=2); R_.append(vu[d:d+m][q].mean(1)); d+=m
    return R_
def suivi(p,X,N=None,ts=None):
    """où vont des points X (un peu à côté de la peau p, dans la pose de base) : chacun suit, tout d'une pièce, le petit morceau de peau qui l'entoure. (F,n,3)"""
    ts=range(len(p.TOUT)) if ts is None else ts; Np=cotes_(p.V,p.T); d,j=cKDTree(p.V).query(X,60,workers=2); w=np.exp(-(d/np.maximum(d[:,[12]],.008))**2)
    if N is not None: w=w*np.clip((Np[j]*N[:,None]).sum(2)+.35,.0,1)+1e-9*w
    u,inv=np.unique(j,return_inverse=True); inv=inv.reshape(j.shape); X0=p.V[u][inv]; Y=np.empty((len(ts),len(X),3))
    for k,t in enumerate(ts): B=rigides(X0,p.a(t,u)[inv],w); Y[k]=np.einsum('nij,nj->ni',B[...,:3],X)+B[...,3]
    return Y
def cotes_(P,T):
    n=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); N=np.stack([sum(np.bincount(T[:,i],n[:,c],len(P)) for i in range(3)) for c in range(3)],1); return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
def poses_types(p,ts,k):
    """k images aussi différentes que possible (toujours la plus éloignée de celles déjà prises)"""
    j=np.random.default_rng(0).permutation(len(p.V))[:400]; Y=np.stack([p.a(t,j) for t in ts]); Y=Y-Y.mean(1,keepdims=True); pris=[0]; d=((Y-Y[0])**2).sum((1,2))
    while len(pris)<min(k,len(ts)): i=int(d.argmax()); pris.append(i); d=np.minimum(d,((Y-Y[i])**2).sum((1,2)))
    return [ts[i] for i in pris]
def reperes(R):
    """les endroits qui comptent : (centre, rayon, importance) — le visage, les mains"""
    L=[]; y=[q for q in R.pieces if q.nom.startswith('oeil')]; os0={k[1]:v[0] for k,v in R.os.items()}
    if y: c=np.concatenate([q.Y[0] for q in y]).mean(0); L.append((c+np.array([0,.02,-.035]),.105,7.))
    if 'head' in os0: c=os0['head'][:3,3]+np.array([0,-.02,.09]); L.append((c,.17,3.))
    for c in 'lr':
        if f'hand_{c}' in os0 and f'middle_01_{c}' in os0: L.append(((os0[f'hand_{c}'][:3,3]*.3+os0[f'middle_01_{c}'][:3,3]*.7),.085,2.5))
    return L
def importance(V,vis,rep):
    w=.12+.88*np.clip(vis/.22,0,1)**.8
    for c,r,k in rep: w=w*(1+(k-1)*np.clip(1.5-np.linalg.norm(V-c,axis=1)/r,0,1))
    return w
def leger(R,facettes=4000,plafond=45,h=None,bavard=dit):
    """la forme légère, ses points suivis et ses os. Rend un objet M : V,T,N (pose de base), W,B,noms, piece (à quelle peau est chaque facette)…"""
    grand=float(max(np.ptp(np.concatenate([q.Y[0] for q in R.pieces if not q.outil]),0))); h=h or max(.0048,grand/520); comble=max(COMBLE,1.9*h)      # (un navire n'a pas besoin du grain d'un visage)
    TOUT=np.concatenate([q.Y for q in R.pieces],1); d=0
    for q in R.pieces: q.debut=d; d+=q.Y.shape[1]; q.Y=TOUT[:,q.debut:d]
    G=familles(R); F=[[i for i in G if G[i]==g] for g in dict.fromkeys(G.values())]; outils=sorted({q.outil for q in R.pieces if q.outil}); ts=list(range(1,R.n)); peaux=[]; cote=jambes(R,TOUT)
    for l in F: p=peau_de([(R.pieces[i],R.pieces[i].debut) for i in l],TOUT,h,comble,cote=cote); p.pieces=l; p.outil=None; peaux.append(p); bavard('peau',len(p.T),'facettes :',','.join(sorted({R.pieces[i].nom for i in l}))[:150])
    # ce qu'on ne voit jamais, sous aucun angle, dans aucun geste, s'en va
    tv=[ts[i] for i in np.unique(np.linspace(0,len(ts)-1,14).astype(int))]; VI=visibles(peaux,tv); rep=reperes(R); corps=[]; poids=[]
    for p,v in zip(peaux,VI):
        k=(v[p.T]>.004).any(1); k&=grands(p.T,k,p.V,.0006); m=np.zeros(len(p.V),bool)
        for _ in range(5): m[:]=False; m[p.T[k]]=True; k=m[p.T].any(1)      # (une marge : la peau rentre sous sa voisine)
        k|=~k&~grands(p.T,~k,p.V,.006); k=grands(p.T,k,p.V,.0012)      # (un creux caché, pas plus grand qu'une main, reste bouché)
        q=p.garde(k); q.pieces,q.outil=p.pieces,None; u=np.unique(p.T[k]); q.vis=v[u]; q.poil=p.poil[u]
        if len(q.T): corps.append(q)
    bavard('vu du dehors :',[len(q.T) for q in corps])
    nf=facettes; prets=[]
    # les armes, chacune à part, tout d'une pièce
    part=min(.30,.055*len(outils)+.04); aires={}
    for n in outils:
        l=[i for i,q in enumerate(R.pieces) if q.outil==n]; X=np.concatenate([R.pieces[i].Y[0] for i in l]); etendue=float(np.ptp(X,0).max()); ho=float(np.clip(etendue/320,.0022,max(.0045,h))); p=peau_de([(R.pieces[i],R.pieces[i].debut) for i in l],TOUT,ho,max(ho*3,.008),reste=.0012 if etendue>.2 else .0008); p.pieces=l; p.outil=n; k=grands(p.T,np.ones(len(p.T),bool),p.V,.0004); q=p.garde(k); q.pieces,q.outil=l,n; q.vis=np.ones(len(q.V))*.3; q.poil=p.poil[np.unique(p.T[k])]; prets.append(q); aires[n]=surface(q.V,q.T)**.5
    def reduire(q,but,poses):
        v,t=gros(q.V,q.T,max(but*5,3000)); d_,j=cKDTree(q.V).query(v,3,workers=2); X=[v]+[y for y in suivi(q,v,cotes_(v,t),poses)] if poses else [v]; w=importance(v,q.vis[j].mean(1),rep) if not q.outil else None; X,t=reduit(np.stack(X),t,but,w); return X[0],t
    L=[]; po=poses_types(corps[0],ts,6)
    for q in prets: b=int(np.clip(nf*part*aires[q.outil]/sum(aires.values()),60,420)); b=min(b,28) if surface(q.V,q.T)<.022*float(np.ptp(q.V,0).max()) else b; L.append((q,*reduire(q,b,None)))
    pris=sum(len(t) for _,_,t in L); reste=max(nf-pris,min(int(nf*.82),int(nf*1.125)-pris));      # (un ouvrier a sept outils, mais n'en montre qu'un à la fois : son corps garde sa part)
    c=[(importance(q.V[q.T].mean(1),q.vis[q.T].mean(1),rep)*np.linalg.norm(np.cross(q.V[q.T[:,1]]-q.V[q.T[:,0]],q.V[q.T[:,2]]-q.V[q.T[:,0]]),axis=1)).sum() for q in corps]
    # (toutes les peaux du corps se réduisent ensemble : les facettes vont où elles servent)
    gV=[];gT=[];gX=[];gw=[];gp=[];n0=0
    for i,q in enumerate(corps): v,t=gros(q.V,q.T,int(max(400,26000*c[i]/sum(c)))); d_,j=cKDTree(q.V).query(v,3,workers=2); gV.append(v); gT.append(t+n0); n0+=len(v); gX.append(np.concatenate([v[None],suivi(q,v,cotes_(v,t),po)])); gw.append(importance(v,q.vis[j].mean(1),rep)); gp.append(np.full(len(v),i))
    X=np.concatenate(gX,1); t=np.concatenate(gT); w=np.concatenate(gw); bavard('dégrossi',len(t)); gp=np.concatenate(gp); X2,t2=reduit(X,t,reste,w); bavard('réduit',len(t2),'facettes'); _,j=cKDTree(X[0]).query(X2[0]); fam=famille_de(t2,X2[0],X[0],t,gp)
    for i,q in enumerate(corps):
        k=fam[t2[:,0]]==i
        if k.any(): v_,t_=compacte(t2[k]); L.append((q,X2[0][v_],t_))
    # chaque point retrouve sa trajectoire entière ; puis les os
    M=Piece(R=R,parts=L,V=np.concatenate([v for _,v,_ in L]),TOUT=TOUT); d=0; T_=[];pp=[]
    for i,(q,v,t) in enumerate(L): T_.append(t+d); d+=len(v); pp.append(np.full(len(t),i))
    M.T=np.concatenate(T_); M.piece=np.concatenate(pp); M.deb=np.cumsum([0]+[len(v) for _,v,_ in L]); M.N=cotes_(M.V,M.T); M.peaux=[q for q,_,_ in L]
    M.Y=np.concatenate([suivi(q,v,cotes_(v,t)) for q,v,t in L],1); return M
def fine(R,facettes=45000,h=.0032,comble=.0062,bavard=dit):
    """la même chose pour la version à conserver : la peau serrée de près, dix fois plus de facettes, sans rien sacrifier au loin"""
    TOUT=np.concatenate([q.Y for q in R.pieces],1); d=0
    for q in R.pieces: q.debut=d; d+=q.Y.shape[1]; q.Y=TOUT[:,q.debut:d]
    G=familles(R); F=[[i for i in G if G[i]==g] for g in dict.fromkeys(G.values())]; outils=sorted({q.outil for q in R.pieces if q.outil}); ts=list(range(1,R.n)); peaux=[]; cote=jambes(R,TOUT); rep=reperes(R); L=[]
    for l in F: p=peau_de([(R.pieces[i],R.pieces[i].debut) for i in l],TOUT,h,comble,cote=cote); p.pieces=l; p.outil=None; peaux.append(p); bavard('peau',len(p.T),'facettes')
    VI=visibles(peaux,[ts[i] for i in np.unique(np.linspace(0,len(ts)-1,14).astype(int))]); corps=[]
    for p,v in zip(peaux,VI):
        k=(v[p.T]>.002).any(1); k&=grands(p.T,k,p.V,.0003); m=np.zeros(len(p.V),bool)
        for _ in range(9): m[:]=False; m[p.T[k]]=True; k=m[p.T].any(1)
        k|=~k&~grands(p.T,~k,p.V,.010); k=grands(p.T,k,p.V,.0006); q=p.garde(k); q.pieces,q.outil=p.pieces,None; u=np.unique(p.T[k]); q.vis=v[u]; q.poil=p.poil[u]
        if len(q.T): corps.append(q)
    for n in outils:
        l=[i for i,q in enumerate(R.pieces) if q.outil==n]; X=np.concatenate([R.pieces[i].Y[0] for i in l]); etendue=float(np.ptp(X,0).max()); ho=float(np.clip(etendue/520,.0015,.0035)); p=peau_de([(R.pieces[i],R.pieces[i].debut) for i in l],TOUT,ho,max(ho*2.2,.0045),reste=.0008); p.pieces=l; p.outil=n; k=grands(p.T,np.ones(len(p.T),bool),p.V,.0002); q=p.garde(k); q.pieces,q.outil=l,n; q.vis=np.ones(len(q.V))*.3; q.poil=p.poil[np.unique(p.T[k])]; v,t=gros(q.V,q.T,int(facettes*min(.09,.30/len(outils)))); L.append((q,v,t))
    reste=facettes-sum(len(t) for _,_,t in L); c=[(importance(q.V[q.T].mean(1),q.vis[q.T].mean(1),rep)*np.linalg.norm(np.cross(q.V[q.T[:,1]]-q.V[q.T[:,0]],q.V[q.T[:,2]]-q.V[q.T[:,0]]),axis=1)).sum() for q in corps]
    for i,q in enumerate(corps): v,t=gros(q.V,q.T,int(max(600,reste*c[i]/sum(c)))); L.append((q,v,t))
    M=Piece(R=R,parts=L,V=np.concatenate([v for _,v,_ in L]),TOUT=TOUT); M.deb=np.cumsum([0]+[len(v) for _,v,_ in L]); M.T=np.concatenate([t+d for (_,_,t),d in zip(L,M.deb)]); M.piece=np.concatenate([np.full(len(t),i) for i,(_,_,t) in enumerate(L)]); M.N=cotes_(M.V,M.T); M.peaux=[q for q,_,_ in L]; M.Y=np.concatenate([suivi(q,v,cotes_(v,t)) for q,v,t in L],1); bavard('fine :',len(M.T),'facettes'); return M
def allege(M,tout=False):
    """rend la mémoire du relevé avant la cuisson, qui en demande beaucoup (tout : même les peaux d'origine)"""
    import gc
    for q in M.peaux:
        q.TOUT=q.I=q.W=q.ec=None
        if tout: q.V=q.T=q.vis=q.poil=None
    for q in M.R.pieces: q.Y=np.array(q.Y[:1]); q.tous=None
    M.TOUT=None; M.parts=[(q,v,t) for q,v,t in M.parts]; gc.collect()
def surface(V,T): return float(np.linalg.norm(np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]),axis=1).sum()/2)
def _ilots(T,n):
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    e=np.concatenate([T[:,[0,1]],T[:,[1,2]]]); return connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(n,n)),directed=False)[1]
def grands(T,k,V,aire):
    """les miettes (moins de `aire` mètres carrés d'un seul tenant) ne comptent pas"""
    if not k.any(): return k
    c=_ilots(T[k],len(V))[T[k][:,0]]; a=np.linalg.norm(np.cross(V[T[k][:,1]]-V[T[k][:,0]],V[T[k][:,2]]-V[T[k][:,0]]),axis=1)/2; s=np.bincount(c,a); r=k.copy(); r[np.nonzero(k)[0]]=s[c]>aire; return r
def famille_de(t2,v2,v,t,gp):
    """la réduction renumérote : à quelle peau est chaque point ? (les peaux ne se touchent pas : un morceau, une famille)"""
    c=_ilots(t2,len(v2)); d,j=cKDTree(v).query(v2); f=np.zeros(len(v2),int)
    for x in np.unique(c): m=c==x; w=np.exp(-(d[m]/.003)**2)+1e-6; f[m]=np.bincount(gp[j[m]],w).argmax()
    return f
def squelette_(M,plafond,seuil=.006,libre=True,bavard=dit,doigts=False,sur=None):
    """les os : ceux de l'atelier qui servent, ceux qu'il faut ajouter aux étoffes, un (ou plus) par arme. Une arme que le geste ne montre pas se réduit à un point, dans la main."""
    R=M.R; F=R.n; oc=[i for i,q in enumerate(M.peaux) if not q.outil]; oo=[i for i,q in enumerate(M.peaux) if q.outil]; doigt=lambda n:n.split('_')[0] in('index','middle','ring','pinky','thumb')
    noms=[];B=[]
    for (a,n),P in R.os.items():
        if (doigt(n) and not doigts) or n=='Root': continue
        noms.append(n if n not in noms else f'{a}.{n}'); B.append((P@np.linalg.inv(P[0]))[:,:3])
    B=np.array(B); W=np.zeros((len(M.V),0)); Bs=[]; Ns=[]; seg=lambda i:slice(M.deb[i],M.deb[i+1]); main=R.os.get(next((k for k in R.os if k[1]=='hand_r'),None))
    def ajoute(sl,b,n,w): 
        nonlocal W
        w0=np.zeros((len(M.V),len(n))); w0[sl]=w; W=np.concatenate([W,w0],1); Bs.append(b); Ns.extend(n)
    for i in oo:
        q=M.peaux[i]; sl=seg(i); X=M.V[sl]; vu=np.array(R.pieces[q.pieces[0]].vu); vu[0]=True; tv=np.nonzero(vu)[0]; Y=M.Y[:,sl][tv]; b=rigides(np.broadcast_to(X,Y.shape),Y)[None]; n=[q.outil]; w=np.ones((len(X),1)); e=np.linalg.norm(refait(X,b,w)-Y,axis=2)
        if np.percentile(e,99)>.006: b,n,w=attache(X,Y,b,n,min(4,max(2,len(X)//12)),.004,True); n=[f'{q.outil}{j or ""}' for j in range(len(n))]
        e=np.linalg.norm(refait(X,b,w)-Y,axis=2); bavard('arme',q.outil,len(M.T[M.piece==i]),'facettes',len(n),'os, écart',round(1e3*float(e.mean()),1),'/',round(1e3*float(np.percentile(e,99)),1),'mm, montrée',round(float(vu.mean()),2)); g=np.zeros((len(n),F,3,4)); g[:,tv]=b
        for t in np.nonzero(~vu)[0]: g[:,t,:,3]=main[t][:3,3] if main is not None else M.Y[t].mean(0)
        ajoute(sl,g,n,w)
    if getattr(R,'blocs',None):      # (un engin : chaque bloc de pièces a sa peau et son os ; ce qui est souple en reçoit quelques-uns)
        mou=[i for i in oc if R.blocs[M.peaux[i].pieces[0]]>=1000]; libres=max(1,(plafond-len(Ns)-(len(oc)-len(mou)))//max(1,len(mou)))
        for i in oc:
            sl=seg(i); X,Y=M.V[sl],M.Y[:,sl]; n=[f'bloc{i}']; b=rigides(np.broadcast_to(X,Y.shape),Y)[None]; w=np.ones((len(X),1))
            if i in mou and libres>1: b,n,w=attache(X,Y,b,n,min(4,libres,max(1,len(X)//8)),.006,True); n=[f'souple{i}-{j}' for j in range(len(n))]
            ajoute(sl,b,n,w)
        M.W=W; M.B=np.concatenate(Bs); M.noms=Ns; M.e=np.linalg.norm(refait(M.V,M.B,M.W)-M.Y,axis=2); bavard('blocs',len(oc)-len(mou),'souples',len(mou),':',len(Ns),'os, écart moyen',round(1e3*float(M.e.mean()),1),'mm, 99e centile',round(1e3*float(np.percentile(M.e,99)),1)); return M
    s=np.concatenate([np.arange(M.deb[i],M.deb[i+1]) for i in oc]); X,Y=M.V[s],M.Y[:,s]; ar=np.zeros(len(M.V)); a=np.linalg.norm(np.cross(M.V[M.T[:,1]]-M.V[M.T[:,0]],M.V[M.T[:,2]]-M.V[M.T[:,0]]),axis=1)/6; [np.add.at(ar,M.T[:,i],a) for i in range(3)]; om=ar[s]/ar[s].mean(); om=np.clip(om,.15,4)
    gg=[(d,n_) for d,n_,_,_ in R.gestes.values()]
    if sur and len(X)>sur:      # (la forme fine : les os se cherchent sur une partie des points, puis chacun reçoit ses parts)
        j=np.random.default_rng(0).permutation(len(X))[:sur]; b,n,_=attache(X[j],Y[:,j],B,noms,plafond-len(Ns),seuil,libre,om[j],bavard,gestes=gg,fixes=tuple(noms)); f=choisies(Y,34,gg); w=parts(X,Y[f],b[:,f])
    else: b,n,w=attache(X,Y,B,noms,plafond-len(Ns),seuil,libre,om,bavard,gestes=gg)
    w0=np.zeros((len(M.V),len(n))); w0[s]=w; M.W=np.concatenate([w0,W],1); M.B=np.concatenate([b]+Bs); M.noms=n+Ns; M.e=np.linalg.norm(refait(M.V,M.B,M.W)-M.Y,axis=2); return M
def ecart(M):
    """de combien chaque point léger s'écarte de la vraie troupe, image par image ; un outil que le geste ne montre pas, replié dans la main, ne compte pas"""
    k=np.ones(M.e.shape,bool); k[0]=False
    for i,q in enumerate(M.peaux):
        if q.outil: k[:,M.deb[i]:M.deb[i+1]]&=np.array(M.R.pieces[q.pieces[0]].vu,bool)[:,None]
    return M.e[k]
def rentre(M,creux=.012,portee=.06):
    """ce qu'un vêtement couvre se rentre un peu : une cuisse ne perce plus la jupe quand l'étoffe, portée par si peu d'os, passe à un doigt de sa vraie place. À faire après la cuisson."""
    from mathutils.bvhtree import BVHTree; from mathutils import Vector
    oc=[i for i,q in enumerate(M.peaux) if not q.outil]; n=len(M.V); c=np.zeros(n); ts=[0]+[int(t) for t in np.linspace(1,len(M.Y)-1,9)]
    if len(oc)<2: return 0.
    for t in ts:
        Y=M.Y[t]; N=np.zeros((n,3)); a=np.cross(Y[M.T[:,1]]-Y[M.T[:,0]],Y[M.T[:,2]]-Y[M.T[:,0]]); [np.add.at(N,M.T[:,i],a) for i in range(3)]; N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
        for i in oc:
            m=np.isin(M.piece,[j for j in oc if j!=i]); b=BVHTree.FromPolygons(Y.tolist(),M.T[m].tolist())
            for v in range(M.deb[i],M.deb[i+1]):      # (le dernier passage avant 6 cm doit être une sortie : on est bien dedans, et non devant la jambe d'à côté)
                d=Vector(N[v]); p=Vector(Y[v])+d*.0005; reste=portee; sort=False
                for _ in range(5):
                    q,k,_,e=b.ray_cast(p,d,reste)
                    if q is None: break
                    sort=k.dot(d)>0; p=q+d*.0004; reste-=e+.0004
                    if reste<=0: break
                c[v]+=sort
        if t==0: N0=N
    c=np.clip((c/len(ts)-.35)/.35,0,1); A=np.concatenate([M.T[:,[0,1]],M.T[:,[1,2]],M.T[:,[2,0]]])
    for _ in range(2): v=np.bincount(A.ravel(),c[A[:,::-1].ravel()],n)/np.maximum(np.bincount(A.ravel(),minlength=n),1); c=np.minimum(c,.4*c+.6*v)
    M.V=M.V-N0*(c*creux)[:,None]; dit('rentré sous les vêtements :',round(float((c>.2).mean()),2),'des sommets'); return c
def moins_d_images(M,seuil=.007):
    """un geste lent se passe d'une image sur deux si le téléphone, en glissant de l'une à l'autre, retombe à peu près sur ses pieds. Rend {geste:[images du relevé]}"""
    G={}; R=M.R
    for g,(d,n,du,bo) in R.gestes.items():
        L=list(range(d,d+n)); pas=2 if (n%2==0 if bo else n%2==1) and n>=6 else 1
        if pas==2:
            s=refait(M.V,M.B[:,L],M.W); i=np.arange(1,n,2); a=s[i-1]; b=s[(i+1)%n]; e=np.linalg.norm((a+b)/2-s[i],axis=2); e=e[:,~hors(M,L,i)] if False else e
            if np.percentile(e,99)<seuil and e.max()<4*seuil: L=L[::2]
        G[g]=L
    return G
def ecrit(M,uv,G,D,image,troue=False,cle=None):
    """les fichiers, codés comme ceux des bêtes. uv : (nT,3,2), l'origine en haut à gauche"""
    R=M.R; nom=cle or R.nom; J0=json.load(open(f'{ICI360}/../jeu/assets/troupes/{R.nom}.json'))['clips']; n=len(M.V); W=M.W; sert=[k for k in range(W.shape[1]) if W[:,k].max()>.01]; W=W[:,sert]; noms=[M.noms[k] for k in sert]; B=M.B[sert]
    ix=np.argsort(-W,axis=1,kind='stable')[:,:4]; w=np.take_along_axis(W,ix,1); ix=np.where(w>.002,ix,0); w=np.where(w>.002,w,0); assert w[:,0].min()>.05,'un sommet sans os'; w=np.round(w/w.sum(1,keepdims=True)*255).astype(int); w[:,0]+=255-w.sum(1); octets=lambda s_,n_:b''.join(((s_>>(8*x))&255).astype(np.uint8).tobytes() for x in range(n_))
    v=M.V@JEU_.T; no=np.round(M.N@JEU_.T*127).astype(int); l=M.T.reshape(-1); lo,hi=v.min(0),v.max(0); q=np.round((v-lo)/(hi-lo)*8191).astype(int); u=np.round(np.clip(uv.reshape(-1,2),0,1)*4095).astype(int); cle_=np.concatenate([q[l],u,ix[l],w[l],no[l]],1); k,inv=np.unique(cle_,axis=0,return_inverse=True); inv=inv.reshape(-1,3); inv=inv[(inv[:,0]!=inv[:,1])&(inv[:,1]!=inv[:,2])&(inv[:,0]!=inv[:,2])]; inv=en_file(inv)
    vus,prem=np.unique(inv.reshape(-1),return_index=True); vus=vus[np.argsort(prem)]; rang=np.empty(len(k),np.int64); rang[vus]=np.arange(len(vus)); k=k[vus]; inv=rang[inv]
    e=np.diff(k[:,:5],axis=0,prepend=0); e=np.where(e<0,-2*e-1,2*e).astype(np.uint32); t=inv.reshape(-1); haut=np.maximum.accumulate(np.concatenate([[0],t[:-1]+1])); r=(haut-t).astype(np.uint32); os.makedirs(D,exist_ok=True)
    brut=b''.join(octets(e[:,c],2) for c in range(5))+octets(r,3)+b''.join((k[:,c]&255).astype(np.uint8).tobytes() for c in range(5,16)); open(f'{D}/{nom}.bin','wb').write(zlib.compress(brut,9))
    cv=np.eye(4); cv[:3,:3]=JEU_; clips={}; L_=[]; dep=0
    for g,L in G.items(): j=J0[g]; assert abs(j['duree']-R.gestes[g][2])<1e-6,(g,'durée',j['duree'],R.gestes[g]); clips[g]=[dep,len(L),j['duree'],int(j.get('boucle',True)),j.get('cycle',0)]; dep+=len(L); L_+=L
    P=np.zeros((len(L_),len(noms),4,4)); P[...,3,3]=1; P[:,:,:3]=B[:,L_].transpose(1,0,2,3); Z0=np.einsum('ij,fbjk,lk->fbil',cv,P,cv)[:,:,:3]; tr=np.abs(Z0[...,3]).max()*1.001; Z=Z0.copy(); Z[...,3]/=tr; assert np.abs(Z).max()<=1.0001; Z=np.round(np.clip(Z,-1,1)*32767).astype(np.int16); Z=np.diff(Z.reshape(len(Z),-1).astype(np.int32),axis=0,prepend=0); Z=((Z+32768)%65536-32768); Z=np.where(Z<0,-2*Z-1,2*Z).astype(np.uint32).reshape(-1); open(f'{D}/{nom}-gestes.bin','wb').write(zlib.compress(octets(Z,2),9))
    image.save(f'{D}/{nom}.webp',quality=int(os.environ.get('QUALITE','88')),method=6,exact=True); f=f'{D}/modeles.json'; import fcntl; verrou=open(f'{D}/.verrou','w'); fcntl.flock(verrou,fcntl.LOCK_EX); J=json.load(open(f)) if os.path.exists(f) else {}      # (deux séries peuvent écrire à la fois)
    J[nom]=dict(n=len(k),i=int(inv.size),min=[round(float(x),4) for x in lo],max=[round(float(x),4) for x in hi],image=nom,troue=troue,echelle=R.echelle,os=len(noms),portee=round(float(tr),4),gestes=clips,troupe=True); J[nom]['poids']=sum(os.path.getsize(f'{D}/{nom}{s}') for s in('.bin','-gestes.bin','.webp')); json.dump(J,open(f+'.neuf','w')); os.replace(f+'.neuf',f); verrou.close()
    ko={s:round(os.path.getsize(f'{D}/{nom}{s}')/1024) for s in('.bin','-gestes.bin','.webp')}; dit('ÉCRIT',nom,len(k),'sommets',inv.size//3,'facettes',len(noms),'os',dep,'images',ko,'=',sum(ko.values()),'ko'); return J[nom]
def en_file(T):
    """les facettes à la file, voisine après voisine : le fichier se comprime mieux, la carte graphique relit moins"""
    n=len(T); de={}
    for f,t in enumerate(T.tolist()):
        for x in t: de.setdefault(x,[]).append(f)
    vu=np.zeros(n,bool); S=[]; file=[]
    for d in range(n):
        if vu[d]: continue
        file=[d]; vu[d]=True
        while file:
            f=file.pop(); S.append(f)
            for x in T[f]:
                for g in de[x]:
                    if not vu[g]: vu[g]=True; file.append(g)
    return T[S]
if __name__=='__main__':
    nom=sys.argv[1]; D=os.environ.get('DOSSIER') or f'{ICI360}/../jeu/assets/vue360'; f=os.environ.get('RELEVE')
    if f and os.path.exists(f+'.pkl'): R=reprend(f); dit('relevé repris')
    else:
        R=releve(nom)
        if f: garde(R,f); R=reprend(f)
    import cuisson360 as K360
    import creatures360; mont=any(k[0]!='squelette' for k in R.os); M=leger(R,int(os.environ.get('FACETTES','9000' if nom in creatures360.NOMS else '6400' if mont else '4000'))); squelette_(M,int(os.environ.get('OS','45'))); G=moins_d_images(M); dit('images par geste',{g:len(l) for g,l in G.items()}); allege(M); uv,im=K360.cuit(M,int(os.environ.get('TEX','512'))); rentre(M); J=ecrit(M,uv,G,D,im); from compare360 import accorde; dit('clarté contre les planches : ×%.2f, accordée à ×%.2f'%accorde(nom,D,im,int(os.environ.get('QUALITE','88')))); e=ecart(M); dit('FINI',nom,'écart moyen',round(1e3*float(e.mean()),1),'mm, 99e centile',round(1e3*float(np.percentile(e,99)),1),'mm,',K360.memoire())
