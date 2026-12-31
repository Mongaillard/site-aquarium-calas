# convertit.py <noms…> : sortie/maquettes/<nom>.npz + .png -> <DOSSIER>/<nom>.bin, .webp et le registre modeles.json
# (demande numpy, Pillow et scipy ; sans scipy il s'arrête net, et l'ancien modèle reste)
# DOSSIER : sortie/vue-360/m (la scène d'essai), ou ../jeu/assets/vue360 (le jeu) ; MAXI : côté des images, au plus ; POIDS : Ko par image, au plus ; PALETTE=1 : les couleurs des feuilles à part ; PAILLE=.5 : la moitié des brins d'un chaume et des feuilles, deux fois plus larges
import sys,json,os,zlib,numpy as np; from PIL import Image,ImageDraw
A=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,A+'/scripts'); from couleurs import vif
R=A+'/sortie/maquettes'; D=os.environ.get('DOSSIER',A+'/sortie/vue-360/m'); MAXI=int(os.environ.get('MAXI',4096)); os.makedirs(D,exist_ok=True); F=D+'/modeles.json'; J=json.load(open(F)) if os.path.exists(F) else {}
def ecrit(cle,P,U,img,lots=None):
    """P (n,3,3) triangles, U (n,3,2) ; lots : (pièce de chaque triangle, noms), les triangles d'une pièce à la suite"""
    p=P.reshape(-1,3); lo,hi=p.min(0),p.max(0); q=np.round((p-lo)/np.maximum(hi-lo,1e-6)*8191).astype(np.uint16); u=np.round(np.clip(U.reshape(-1,2),0,1)*4095).astype(np.uint16)   # 13 bits pour une place, 12 pour un point de l'image : plus fin que l'écran
    k,inv=np.unique(np.concatenate([q,u],1),axis=0,return_inverse=True); inv=inv.reshape(-1,3); bon=(inv[:,0]!=inv[:,1])&(inv[:,1]!=inv[:,2])&(inv[:,0]!=inv[:,2]); inv=inv[bon]
    # sommets rangés dans l'ordre où les triangles s'en servent
    _,first=np.unique(inv.reshape(-1),return_index=True); ordre=np.argsort(first); rang=np.empty(len(k),np.int64); vus=np.unique(inv); rang[vus[ordre]]=np.arange(len(vus)); k=k[vus[ordre]]; inv=rang[inv]
    # chaque suite de nombres devient une suite d'écarts, octets forts et faibles rangés à part : deux fois moins lourd une fois comprimé
    e=np.diff(k.astype(np.int64),axis=0,prepend=0); e=((e+32768)%65536-32768); e=np.where(e<0,-2*e-1,2*e).astype(np.uint32); t=inv.reshape(-1); haut=np.maximum.accumulate(np.concatenate([[0],t[:-1]+1])); r=(haut-t).astype(np.uint32)
    octets=lambda s_,n_: b''.join(((s_>>(8*q))&255).astype(np.uint8).tobytes() for q in range(n_)); brut=b''.join(octets(e[:,c],2) for c in range(5))+octets(r,3); open(f'{D}/{cle}.bin','wb').write(zlib.compress(brut,9)); J[cle]=dict(n=len(k),i=int(inv.size),min=[round(float(x),4) for x in lo],max=[round(float(x),4) for x in hi],image=img)
    if lots is not None: g=lots[0][bon]; J[cle]['pieces']={str(n):[int(np.searchsorted(g,i))*3,int((g==i).sum())*3] for i,n in enumerate(lots[1])}   # nom -> [première facette, combien], en points
    return len(inv),os.path.getsize(f'{D}/{cle}.bin')//1024
def ravive(P,U,im):
    """Le dessus d'un socle, le bord d'une marche, l'envers d'une toile : ce que rien n'éclaire est cuit noir, et le noir déborde là où l'œil passe.
    Chaque point noir de l'image prend la couleur des points clairs les plus proches de lui dans l'espace (60 cm au plus), sur une face de même sens ; à défaut, l'autre côté
    d'une toile, dans l'ombre (le dedans d'une tente).
    Rend l'image et les points noirs qui ne servent pas (hors de toute facette, ou jamais vus du dehors : le dedans d'un mur), à remplir comme du vide, ce qui ne pèse rien."""
    from scipy.spatial import cKDTree; from scipy.ndimage import median_filter
    h,l=im.shape[:2]; I=Image.new('I',(l,h),0); d=ImageDraw.Draw(I); T=U*[l,h]; [d.polygon([tuple(x) for x in t.tolist()],fill=i+1) for i,t in enumerate(T)]; I=np.array(I); fort=im[...,:3].max(2); plein=im[...,3]>=8; noir=(fort<4)|(fort<15)&(median_filter(fort,5)<10)   # (le grain du noir va de 0 à 12 : on juge sur le voisinage)
    n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); n/=np.maximum(np.linalg.norm(n,axis=1),1e-9)[:,None]
    def places(m):
        y,x=np.nonzero(m); f=I[y,x]-1; a,b,c=T[f,0],T[f,1],T[f,2]; q=np.c_[x+.5,y+.5]; e,g,r=b-a,c-a,q-a; D=e[:,0]*g[:,1]-e[:,1]*g[:,0]; D=np.where(np.abs(D)<1e-9,1e-9,D); v=np.clip((r[:,0]*g[:,1]-r[:,1]*g[:,0])/D,0,1); w=np.clip((e[:,0]*r[:,1]-e[:,1]*r[:,0])/D,0,1); t=np.maximum(v+w,1); v,w=v/t,w/t
        return y,x,f,P[f,0]*(1-v-w)[:,None]+P[f,1]*v[:,None]+P[f,2]*w[:,None]
    y,x,f,X=places((I>0)&plein&noir); cy,cx,cf,C=places((I>0)&plein&(fort>=22)); s_=np.random.default_rng(1).permutation(len(cy))[:600000]; coul=im[cy[s_],cx[s_],:3].astype(np.float32); nc=n[cf[s_]]; arbre=cKDTree(np.c_[C[s_],nc]); im=im.copy(); faits=0
    G=np.concatenate([X,C]).astype(np.float32); vu=np.zeros(len(G),bool)   # vu, sous l'un des angles de la vue (y en haut) : à moins de 25 cm du plus proche, plus la pente de la face dans sa case (le modèle allégé peut ramener au jour ce qui n'est qu'à quelques centimètres)
    N_=np.concatenate([n[f],n[cf]]).astype(np.float32)
    for hau in(.35,.6,.9,1.25):
        for az in np.arange(24)*np.pi/12+hau:
            D=np.array([np.cos(az)*np.cos(hau),np.sin(hau),np.sin(az)*np.cos(hau)],np.float32); A=np.array([-np.sin(az),0,np.cos(az)],np.float32); B=np.cross(D,A); i=np.floor(G@A/.04).astype(np.int64); j=np.floor(G@B/.04).astype(np.int64); i-=i.min(); j-=j.min(); c=i*(j.max()+1)+j; c=np.unique(c,return_inverse=True)[1] if c.max()>3e8 else c; z=G@D; m=np.full(c.max()+1,-1e9,np.float32); np.maximum.at(m,c,z); cos=np.abs(N_@D); vu|=(cos>.25)&(z>m[c]-.25-.055*np.sqrt(1-np.minimum(cos*cos,1))/np.maximum(cos,.25))
    cache=np.zeros((h,l),bool); cache[cy[~vu[len(X):]],cx[~vu[len(X):]]]=True; print('clairs cachés',int(cache.sum()),'sur',len(cy),end=' '); vu=vu[:len(X)]; cache[y[~vu],x[~vu]]=True; y,x,f,X=y[vu],x[vu],f[vu],X[vu]
    for z in range(0,len(y),100000):   # le sens de la face compte comme une distance : un voisin tourné autrement est loin
        e=slice(z,z+100000); N=n[f[e]]; c=np.zeros((len(N),3)); b=np.zeros(len(N),bool)
        for signe,force in((1,1.),(-1,.4)):
            r=np.nonzero(~b)[0]; dist,v=arbre.query(np.c_[X[e][r],N[r]*signe],k=12,distance_upper_bound=.87,workers=-1); ok=np.isfinite(dist); v=np.where(ok,v,0); o=C[s_[v]]-X[e][r][:,None]; d=np.linalg.norm(o,axis=2); ok&=(d<.6)&(np.einsum('nkc,nc->nk',nc[v],N[r])*signe>.8)
            w=ok/(d+.01)**2; g=ok.any(1); c[r[g]]=np.einsum('nk,nkc->nc',w[g],coul[v[g]])/w[g].sum(1)[:,None]*np.where(N[r[g],1]<-.6,1,force)[:,None]; b[r[g]]=True   # (le dessous d'un toit ne se voit que là où il perce : sa pleine couleur)
        im[y[e][b],x[e][b],:3]=np.round(c[b]); faits+=int(b.sum())
    print('ravivés',faits,'points sur',len(y),'vus, cachés',int(cache.sum()),end=' '); return im,plein&((I==0)&noir|cache)
def remplit(c,plein):
    """Le vide de l'image, rempli de proche en proche : on réduit en ne comptant que le plein, puis on redescend."""
    c=c.astype(np.float32)*plein[...,None]; w=plein.astype(np.float32); etages=[]
    while min(w.shape)>1: etages.append((c,w)); h,l=(w.shape[0]+1)//2,(w.shape[1]+1)//2; C=np.zeros((h*2,l*2,3),np.float32); W=np.zeros((h*2,l*2),np.float32); C[:c.shape[0],:c.shape[1]]=c; W[:w.shape[0],:w.shape[1]]=w; w=W.reshape(h,2,l,2).sum((1,3)); c=C.reshape(h,2,l,2,3).sum((1,3))/np.maximum(w,1e-6)[...,None]; w=np.minimum(w,1); c=c*w[...,None]
    r=c/np.maximum(w,1e-6)[...,None]
    for c,w in reversed(etages): g=np.repeat(np.repeat(r,2,0),2,1)[:w.shape[0],:w.shape[1]]; r=c+g*(1-w)[...,None]
    return np.clip(np.round(r),0,255).astype(np.uint8)
def paille(tri,P,part):
    """Un toit de chaume, un arbre en fleur, en moins de brins et de pétales : on n'en garde qu'une part, chacun élargi d'autant. Un brin, une feuille : une ou deux facettes à elles seules.
    Rend les facettes gardées et leurs points."""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    n=tri.max()+1; _,lab=connected_components(coo_matrix((np.ones(len(tri)*2),(tri[:,[0,1]].ravel(),tri[:,[1,2]].ravel())),shape=(n,n)),directed=False); lab=lab[tri[:,0]]; nb=np.bincount(lab); o_=np.argsort(lab,kind='stable'); garde=np.ones(len(tri),bool); P=P.copy(); r=np.random.default_rng(3); s=[]
    for k in(1,2):
        o=o_[nb[lab[o_]]==k].reshape(-1,k); Q=P[o].reshape(-1,3*k,3); m=(Q.min(1)+Q.max(1))[:,None]/2; e,A=np.linalg.eigh(np.einsum('nki,nkj->nij',Q-m,Q-m)); d=np.repeat(A[:,None,:,2],3*k,1); L=np.ptp(np.einsum('nki,nki->nk',Q-m,d),axis=1); fin=np.sqrt(np.maximum(e[:,1],0)/np.maximum(e[:,2],1e-12))<1/4; b=np.where(fin,(L>.10)&(L<.8),L<.34)
        t=r.random(len(o))<part; garde[o[b&~t].ravel()]=False; g=b&t; q=Q[g]-m[g]; l_=np.einsum('nki,nki->nk',q,d[g])[...,None]*d[g]; f_=fin[g][:,None,None]; P[o[g]]=(m[g]+np.where(f_,l_+(q-l_)*min(1/part,2.2),q*part**-.5)).reshape(-1,k,3,3); s+=[int((b&fin).sum()),int((b&~fin).sum())]
    print('brins',s[0]+s[2],'feuilles',s[1]+s[3],'gardés',part,end=' '); return garde,P
def palette(tri,U,a,cote,rangs=3,c=8):
    """Feuilles et pétales : chacun n'a qu'un point ou deux de l'image, et prend la couleur de ses voisins dès qu'on la comprime ou qu'on s'éloigne (un buisson vert vire au brun).
    Leurs couleurs vont dans une bande de carreaux au bas de l'image, rangés par teinte ; le reste de l'image se serre un peu au-dessus. Rend les points et l'image, à sa taille."""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; from scipy.cluster.vq import kmeans2
    h,l=a.shape[:2]; n=tri.max()+1; _,lab=connected_components(coo_matrix((np.ones(len(tri)*2),(tri[:,[0,1]].ravel(),tri[:,[1,2]].ravel())),shape=(n,n)),directed=False); lab=lab[tri[:,0]]; nb=np.bincount(lab)
    grand=np.zeros(len(nb)); np.maximum.at(grand,lab,(np.ptp(U,axis=1)*[l,h]).max(1)); m=U.mean(1); x=np.clip((m[:,0]*l).astype(int),0,l-1); y=np.clip((m[:,1]*h).astype(int),0,h-1); o_=a[y,x].astype(int); p=(nb[lab]<=4)&((nb[lab]<=2)&(grand[lab]<=3)|(grand[lab]<=9)&(o_[:,1]>o_[:,0]*1.06)&(o_[:,1]>o_[:,2]*1.25))&(o_[:,3]>=8)   # (et les brins d'herbe, un peu plus longs)
    K=cote//c*rangs; s=c*rangs+4; im=Image.fromarray(a).resize((cote,cote-s),Image.LANCZOS); U=U*[1,(cote-s)/cote]; b=np.zeros((cote,cote,4),np.uint8); b[:cote-s]=im; b[cote-s:]=b[cote-s-1]
    if p.sum()<K*2: return None
    k,i=np.unique(lab[p],return_inverse=True); C=np.stack([np.bincount(i,a[y[p],x[p],q].astype(float))/np.bincount(i) for q in range(3)],1); g,q=kmeans2(C,K,minit='++',seed=1,iter=12)
    d=g-g.mean(1,keepdims=True); o=np.argsort(np.arctan2(np.sqrt(3)*(g[:,1]-g[:,2]),2*g[:,0]-g[:,1]-g[:,2])); o=np.concatenate([z_[np.argsort(g[z_].sum(1))] for z_ in o.reshape(-1,rangs)]); place=np.argsort(o)
    for r_ in range(K): j,e=divmod(int(place[r_]),rangs); b[cote-s+4+e*c:cote-s+4+e*c+c,j*c:j*c+c]=[*np.clip(np.round(g[r_]),0,255),255]
    t=place[q[i]]; U[p]=np.stack([(t//rangs*c+c/2)/cote,(cote-s+4+t%rangs*c+c/2)/cote],1)[:,None]; print('palette',int(p.sum()),'facettes',end=' '); return U,b
def de_loin(P,U,tr,lab,nb,neige,feuilles,clair):
    """le bois d'un arbre vu de loin : les grosses pièces ; la neige des branches et les rameaux d'un arbre nu, chacun deux rubans croisés qui suivent sa courbe"""
    G=tr[nb[lab[tr]]>60]
    if not neige and feuilles>=200:   # (un tronc bref n'a que trente facettes : on garde aussi ce qui est long)
        long_=[k for k in np.unique(lab[tr]) if nb.max()<90 and 24<=nb[k]<=60 and np.ptp(P[tr[lab[tr]==k]].reshape(-1,3),axis=0).max()>.6]; G=np.concatenate([G,tr[np.isin(lab[tr],long_)]]); return P[G],U[G]
    p_=[];u_=[]; reste=tr[(nb[lab[tr]]<=60)&(nb[lab[tr]]>2)]
    for k in np.unique(lab[reste]):
        t=reste[lab[reste]==k]; Q=P[t]; x=Q.reshape(-1,3); m=x.mean(0); _,_,A=np.linalg.svd(x-m,full_matrices=False); c=(x-m)@A.T; lo,hi=c[:,0].min(),c[:,0].max(); n=3 if hi-lo>.45 else 2; b=np.linspace(lo,hi,n); milieu=(Q.mean(1)-m)@A[0]
        S_=[]   # à chaque étape : le milieu et la demi-largeur de la pièce, dans ses deux travers
        for q in b: d=np.abs(c[:,0]-q)<=(hi-lo)/n*.62+1e-6; z=c[d] if d.any() else c; S_.append((z[:,1:].max(0)+z[:,1:].min(0),z[:,1:].max(0)-z[:,1:].min(0)))
        for e in range(n-1):
            i_=np.argsort(np.abs(milieu-(b[e]+b[e+1])/2))[:max(4,len(t)//(n-1))]; i_=i_[np.argsort(clair[t[i_]])[int(len(i_)*.7)]]; uv=U[t[i_]].mean(0)
            for w in(0,1):
                pt=lambda e_,s_: m+A[0]*b[e_]+A[1]*(S_[e_][0][0]/2+(s_*S_[e_][1][0]/2 if w==0 else 0))+A[2]*(S_[e_][0][1]/2+(s_*S_[e_][1][1]/2 if w==1 else 0))
                f=[pt(e,-1),pt(e,1),pt(e+1,1),pt(e+1,-1)]; p_+=[[f[0],f[1],f[2]],[f[0],f[2],f[3]]]; u_+=[[uv]*3]*2
    return np.concatenate([P[G],np.array(p_).reshape(-1,3,3)]),np.concatenate([U[G],np.array(u_).reshape(-1,3,2)])
for nom in sys.argv[1:]:
    z=np.load(f'{R}/{nom}.npz'); v=z['v'].astype(np.float64); P=v[z['tri']]; U=z['uv'].astype(np.float64).copy(); U[...,1]=1-U[...,1]; cle=nom.replace('/','-').replace('arbre-','').replace('navire-','').replace('filon-','').replace('troncs-','')
    if 'piece' in z: k_l=np.argsort(z['piece'],kind='stable'); lots=(z['piece'][k_l],z['noms']); P=P[k_l]; U=U[k_l]; P[...,:2]-=z['origines'][lots[0]][:,None]   # un rempart : chaque pièce autour du milieu de sa case
    else: lots=None
    P=np.stack([P[...,0],P[...,2],-P[...,1]],-1)   # Blender (z en haut) -> la scène (y en haut)
    tri_=z['tri'] if lots is None else z['tri'][k_l]; pa=float(os.environ.get('PAILLE',1))
    if pa<1 and lots is None: g_,P=paille(tri_,P,pa); P,U,tri_=P[g_],U[g_],tri_[g_]
    im=Image.open(f'{R}/{nom}.png').convert('RGBA'); a=np.array(im)
    loin_=np.array([1.,0,0])*(0 if lots is None else lots[0][:,None,None]*100.); hors=np.zeros(a.shape[:2],bool)   # un rempart : chaque pièce à l'écart des autres
    if nom.split('/')[0] not in('arbre','filon','troncs','navire') and not nom.startswith('bete'): a,hors=ravive(P+loin_,U,a)
    k_=Image.new('L',im.size,0); d_=ImageDraw.Draw(k_); [d_.polygon([(float(x)*im.width,float(y)*im.height) for x,y in t],fill=255) for t in U]; vide=a[...,3]<8; perce=(np.array(k_)>0)&vide   # dans une facette et pourtant vide : le bord effrangé de la terre battue
    m=a[...,3]>8; a[m,:3]=(vif(np.clip(a[m,:3]*1.05/255,0,1),'arbre' if nom.startswith('arbre') else 'filon' if nom.startswith('filon') else 'navire' if nom.startswith('navire') else 'bati')*255).round()
    # tout le vide prend la couleur de ce qui est autour (de plus en plus floue en s'éloignant) : noir, il baverait sur les murs vus de loin
    a[...,:3]=remplit(a[...,:3],(a[...,3]>=8)&~hors)
    bord=perce.copy(); [np.logical_or(bord,np.roll(perce,(i,j),(0,1)),out=bord) for i in range(-4,5) for j in range(-4,5)]; a[...,3]=np.where(bord&vide,0,255).astype(np.uint8); troue=perce.mean()>.002; pal=palette(tri_,U,a,min(MAXI,a.shape[1])) if os.environ.get('PALETTE') else None
    if pal: U,a=pal
    I_=Image.fromarray(a) if troue else Image.fromarray(a[...,:3]); I_=I_.resize((MAXI,)*2,Image.LANCZOS) if I_.width>MAXI else I_; ql,po=int(os.environ.get('QUALITE',83)),float(os.environ.get('POIDS',0)); I_.save(f'{D}/{cle}.webp',quality=ql,method=6); r=[]
    while po and ql>60 and os.path.getsize(f'{D}/{cle}.webp')>po*1024: ql-=2; I_.save(f'{D}/{cle}.webp',quality=ql,method=6)   # POIDS (en Ko) : la qualité baisse jusque-là
    if po: print('qualité',ql,end=' ')
    if os.environ.get('IMAGES'): print(cle,os.path.getsize(f'{D}/{cle}.webp')//1024,'ko image',flush=True); continue   # les formes sont déjà faites
    if nom.startswith('arbre/'):
        # les feuilles sont des quadrilatères isolés : deux triangles qui se suivent, quatre points à eux
        T=z['tri']; n=np.bincount(T.reshape(-1),minlength=len(v)); 
        import scipy.sparse as sp
        from scipy.sparse.csgraph import connected_components as cc
        g_=sp.coo_matrix((np.ones(len(T)*2),(np.concatenate([T[:,0],T[:,1]]),np.concatenate([T[:,1],T[:,2]]))),shape=(len(v),)*2); _,lab=cc(g_,directed=False); lt=lab[T[:,0]]; nb=np.bincount(lt,minlength=lab.max()+1); ordre=np.argsort(lt,kind='stable'); f=nb[lt[ordre]]==2; paire=ordre[f].reshape(-1,2);
        q=np.zeros(len(T),bool); q[paire.reshape(-1)]=True; tronc=~q; g=np.random.default_rng(4)
        for suf,part in(('',1.0),('-loin',.24)):   # (un limbe de bananier, en lanières jointives, reste entier)
            jointif=part<1 and 'bananier' in nom
            t=(paire if jointif else g.permutation(paire)[:int(len(paire)*part)]).reshape(-1); Q=P[t].reshape(-1,6,3); c=(Q.min(1,keepdims=True)+Q.max(1,keepdims=True))/2; Q=(c+(Q-c)*(1 if jointif else (1/part)**.42)).reshape(-1,3,3); tr=np.where(tronc)[0]; Pt,Ut=(P[tr],U[tr]) if part==1 else de_loin(P,U,tr,lt,nb,'neige' in nom,len(paire)+(nb[lt]==1).sum(),a[np.clip((U.mean(1)[:,1]*im.height).astype(int),0,im.height-1),np.clip((U.mean(1)[:,0]*im.width).astype(int),0,im.width-1),:3].mean(1)); 
            if part<1:   # les folioles d'une seule facette (une palme) : comme les feuilles
                s1=g.permutation(np.where(nb[lt]==1)[0]); s1=s1[:int(len(s1)*part)]; c=P[s1].mean(1,keepdims=True); touffes=np.where((nb>2)&(nb<=12))[0]; touffes=g.permutation(touffes)[:int(len(touffes)*.45)] if len(paire)+(nb[lt]==1).sum()>=200 and 'neige' not in nom and not jointif else touffes[:0]; s2=np.where(np.isin(lt,touffes))[0]; Pt=np.concatenate([Pt,P[s2]]); Ut=np.concatenate([Ut,U[s2]]); Pt=np.concatenate([Pt,c+(P[s1]-c)*(1/part)**.42]); Ut=np.concatenate([Ut,U[s1]])
            r.append(ecrit(cle+suf,np.concatenate([Pt,Q]),np.concatenate([Ut,U[t]]),cle))
        print('feuilles',len(paire),'reste',tronc.sum(),end=' ')
    else: r.append(ecrit(cle,P,U,cle,lots)); lots and J[cle].__setitem__('gonds',json.loads(str(z['gonds'])))
    o=f'{R}/{nom}-ombre.png'
    if os.path.exists(o):   # l'ombre, rognée à ce qu'elle couvre : sa place au sol [x0,z0,x1,z1] dans le repère du modèle
        b=np.array(Image.open(o).convert('RGBA'))[...,3]; c_=12 if '/' in nom and nom.split('/')[0] in('arbre','filon') else 26; ys,xs=np.where(b>5); x0,x1,y0,y1=max(0,xs.min()-2),min(512,xs.max()+3),max(0,ys.min()-2),min(512,ys.max()+3); m_=lambda v_: round(float(v_)*c_/512-c_/2,3); dx=1.5 if c_==12 else 3
        q_=b[y0:y1,x0:x1]; Image.merge('LA',(Image.new('L',q_.shape[::-1],0),Image.fromarray(q_))).save(f'{D}/{cle}-ombre.webp',quality=80); J[cle]['ombre']=[round(m_(x0)+dx,3),m_(y0),round(m_(x1)+dx,3),m_(y1)]
    [J[k].__setitem__('troue',bool(troue)) for k in(cle,cle+'-loin') if k in J]
    J[cle]['poids']=sum(os.path.getsize(f) for f in(f'{D}/{cle}{q}' for q in('.bin','.webp','-ombre.webp','-loin.bin')) if os.path.exists(f)); print(cle,r,os.path.getsize(f'{D}/{cle}.webp')//1024,'ko image')
if not os.environ.get('IMAGES'): json.dump(J,open(F,'w'))
