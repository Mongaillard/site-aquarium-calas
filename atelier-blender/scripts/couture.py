# couture.py : les vêtements tombent pour de vrai. Chaque pièce est coupée un peu large, tenue par sa couture (col, ceinture, épaules), puis lâchée sur le corps :
# son poids et le frottement font les plis. Le résultat est gardé (sortie/couture) et suit ensuite le squelette comme avant.
import bpy,bmesh,os,hashlib,time,numpy as np
from mathutils import Vector as V
from mathutils.kdtree import KDTree
S=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D=f'{S}/sortie/couture/'
#            pièce      ampleur, raideur, tours, images, tenue
PIECES={'manches':(.04,1.,2,26),'braies':(.04,1.,2,22),'tunique':(.05,1.,2,28),'corsage':(.035,1.,2,24),'jupe':(.09,1.5,2,34),'robe':(.07,1.5,1,34),'gilet':(.04,2.5,2,24),'basque':(.09,2.,2,32),'tablier':(.05,2.,2,32),'pagne':(.06,2.,2,32),'bavette':(.02,2.,2,24),
 'etole':(.04,1.5,2,30),'pan':(.04,1.5,2,30),'manche':(.05,1.2,1,32),'mantelet':(.025,2.5,1,36),'echarpe':(.02,2.5,2,34),'camail':(.02,2.5,2,32),'capuche':(.05,2.,1,24),'cape':(.06,2.5,2,38),'col':(.03,2.,2,26),'manteau':(.10,1.1,2,38),'grandcape':(.12,1.6,2,40),'houppelande':(.07,1.5,2,34)}
def base(o): return o.name.split('.')[0]
def bords(bm):
    """les bords d'une pièce, chacun dans l'ordre : [[sommets]]"""
    bm.edges.index_update(); E={e for e in bm.edges if e.is_boundary}; R=[]
    while E:
        e=min(E,key=lambda x:x.index); E.discard(e); l=[e.verts[0],e.verts[1]]
        while True:
            n=[x for x in l[-1].link_edges if x in E]
            if not n: break
            E.discard(n[0]); l.append(n[0].other_vert(l[-1]))
        while True:
            n=[x for x in l[0].link_edges if x in E]
            if not n: break
            E.discard(n[0]); l.insert(0,n[0].other_vert(l[0]))
        R.append(l)
    return R
def affine(o,tours):
    """la pièce telle quelle, en mailles plus fines (les poids suivent) ; ses réglages d'épaisseur sont mis de côté"""
    for m in [m for m in o.modifiers if m.type in('SUBSURF','SOLIDIFY')]: o.modifiers.remove(m)
    bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()   # un coup de ciseaux propre : le bord en escalier devient une ligne
    for l in bords(bm):
        f=l[0]==l[-1]; l=l[:-1] if f else l; n=len(l)
        if n<8: continue
        for _ in range(9):
            q=[v.co.copy() for v in l]
            for i,v in enumerate(l):
                if f or 0<i<n-1: v.co=(q[i-1]+q[i]*2+q[(i+1)%n])/4
    bm.to_mesh(o.data); bm.free()
    a=[(m.object,m.use_deform_preserve_volume) for m in o.modifiers if m.type=='ARMATURE']; [o.modifiers.remove(m) for m in list(o.modifiers)]
    s=o.modifiers.new('s','SUBSURF'); s.levels=s.render_levels=tours; s.boundary_smooth='PRESERVE_CORNERS'; dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); o.modifiers.remove(s)
    o.data=me; m=o.modifiers.new('os','ARMATURE'); m.object,m.use_deform_preserve_volume=a[0]; return o
def lache(o,tenue,ampleur,raide,images,murs,sol=.004):
    """la chute : `tenue` (0 à 1 par sommet) dit ce que la couture retient ; murs : ce sur quoi l'étoffe repose"""
    sc=bpy.context.scene; ar=[m for m in o.modifiers if m.type=='ARMATURE'][0]; ar.show_viewport=False; par=o.parent; o.parent=None; g=o.vertex_groups.new(name='tenue'); n=len(o.data.vertices)
    for k in range(1,11): i=np.nonzero(np.round(tenue*10)==k)[0]; g.add(i.tolist(),k/10,'REPLACE') if len(i) else None
    C=[]
    for m in murs: c=m.modifiers.new('mur','COLLISION'); m.collision.thickness_outer=.003; m.collision.thickness_inner=.02; m.collision.cloth_friction=8; m.collision.damping=.3; C.append((m,c))
    c=o.modifiers.new('tissu','CLOTH'); s=c.settings; s.quality=5; s.mass=.25; s.air_damping=2.; s.tension_stiffness=s.compression_stiffness=18; s.shear_stiffness=8; s.bending_stiffness=raide; s.tension_damping=s.compression_damping=8; s.bending_damping=.6; s.vertex_group_mass='tenue'; s.pin_stiffness=1.; s.shrink_min=-ampleur; s.time_scale=1.
    k=c.collision_settings; k.use_collision=bool(murs); k.distance_min=.004; k.collision_quality=2; k.use_self_collision=False; c.point_cache.frame_start=1; c.point_cache.frame_end=images; f0=sc.frame_current; t=time.time()
    for f in range(1,images+1): sc.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg); q=np.empty(n*3,'f4'); e.data.vertices.foreach_get('co',q); q=q.reshape(-1,3).copy(); o.modifiers.remove(c); [m.modifiers.remove(c_) for m,c_ in C]; o.vertex_groups.remove(g); ar.show_viewport=True; o.parent=par; sc.frame_set(f0)
    q[:,2]=np.maximum(q[:,2],sol); print('  %s : %d points, %.1f s'%(o.name,n,time.time()-t),flush=True); return q
def distance(me,racines):
    """la distance, le long de l'étoffe, à un ensemble de sommets"""
    import heapq; n=len(me.vertices); P=np.empty(n*3); me.vertices.foreach_get('co',P); P=P.reshape(-1,3); E=np.empty(len(me.edges)*2,'i4'); me.edges.foreach_get('vertices',E); E=E.reshape(-1,2)
    from scipy.sparse import csr_matrix; from scipy.sparse.csgraph import dijkstra
    l=np.linalg.norm(P[E[:,0]]-P[E[:,1]],axis=1)+1e-9; G=csr_matrix((np.r_[l,l],(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)); return dijkstra(G,indices=list(racines),min_only=True),P
def contours(o):
    bm=bmesh.new(); bm.from_mesh(o.data); R=[[v.index for v in l] for l in bords(bm)]; bm.free(); return R
def fige(o,q):
    """les nouvelles places, sans toucher au repère de matière"""
    o.data.vertices.foreach_set('co',np.asarray(q,'f4').ravel()); o.data.update()
# ---- toute la garde-robe d'un personnage, de la première couche à la dernière
RANG=dict(braies=0,tunique=1,corsage=1,manches=1,jupe=2,robe=2,gilet=3,basque=3,tablier=4,bavette=4,pagne=5,pan=5,etole=5,manche=5,col=6,echarpe=6,camail=6,mantelet=6,capuche=7,cape=8,manteau=6,houppelande=6,grandcape=8)
LARGEUR={'galon':.024,'lisere-m':.009,'jupe':.028,'galon-bas':.070,'ourlet-m':.022,'galon-camail':.022,'bord-etole':.016,'bord-pan':.016,'lisere':.016,'galon-pagne':.022,'ourlet-cape':.022,'galon-manche':.024,'ourlet':.012,'pan':.024}
RIGIDES=('cuirasse','besace','chapeau','ruban','ceinture','spalliere','brassard','selle','tapis','caparacon','robe-cheval','chanfrein','bandouliere')
FOURRURES=('loup','fourrure','ours','fondpoil','noirci','argent','mailles')
def pts(o): P=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',P); return P.reshape(-1,3)
def matiere(o): return o.data.materials[0].name.split('.')[0] if o.data.materials else ''
def triangles(o): o.data.calc_loop_triangles(); F=np.empty(len(o.data.loop_triangles)*3,'i4'); o.data.loop_triangles.foreach_get('vertices',F); return F.reshape(-1,3)
def poids_de(o):
    n=len(o.data.vertices); G=[g.name for g in o.vertex_groups]; W=np.zeros((n,len(G)),'f4')
    for v in o.data.vertices:
        for g in v.groups: W[v.index,g.group]=g.weight
    return G,W
def lisere_(A,o,f,a,b,mat,dehors=.0016,epais=.0024):
    """la bande de l'étoffe comprise entre les distances a et b de son bord : elle en a tous les plis"""
    from humain import habille; P=pts(o); F=triangles(o); N=np.empty(len(P)*3); o.data.vertices.foreach_get('normal',N); N=N.reshape(-1,3); G,W=poids_de(o); f=np.where(np.isfinite(f),f,9.); vs=[]; ix={}; fs=[]
    def som(i,j=None,s=0.):
        k=(i,-1,0) if j is None else ((i,j,round(s,6)) if i<j else (j,i,round(1-s,6)))
        if k not in ix: ix[k]=len(vs); vs.append((P[i]+N[i]*(dehors+.0035),W[i]) if j is None else ((P[i]*(1-s)+P[j]*s)+(N[i]*(1-s)+N[j]*s)*(dehors+.0035),W[i]*(1-s)+W[j]*s))
        return ix[k]
    def coupe(poly,seuil,sens):   # poly : [(i,j,s,valeur)]
        R=[]
        for q,r in zip(poly,poly[1:]+poly[:1]):
            dq,dr=(q[3]-seuil)*sens,(r[3]-seuil)*sens
            if dq>=0: R.append(q)
            if (dq>=0)!=(dr>=0): t=dq/(dq-dr); R.append(('m',q,r,seuil,t))
        return R
    def pose(q):
        if q[0]=='m':
            _,u,v,_,t=q; pu,wu=pose_(u); pv,wv=pose_(v); return pu*(1-t)+pv*t,wu*(1-t)+wv*t
        return pose_(q)
    def pose_(q): return pose(q) if q[0]=='m' else (P[q[0]]+N[q[0]]*(dehors+.0035),W[q[0]])
    garde=(f[F].min(1)<=b)&(f[F].max(1)>=a)
    for t in F[garde]:
        poly=[(int(i),None,0.,float(f[i])) for i in t]; poly=coupe(poly,b,-1); poly=coupe(poly,a,1) if a>0 and len(poly)>2 else poly
        if len(poly)<3: continue
        l=[]
        for q in poly:
            p,w=pose(q); k=tuple(np.round(p*2e4).astype(int))
            if k not in ix: ix[k]=len(vs); vs.append((p,w))
            if not l or l[-1]!=ix[k]: l.append(ix[k])
        if l[0]==l[-1]: l=l[:-1]
        if len(set(l))>=3: fs.append(l)
    if not fs: return None
    me=bpy.data.meshes.new('galon'); me.from_pydata([v[0].tolist() for v in vs],[],fs); q=bpy.data.objects.new('galon',me); bpy.context.scene.collection.objects.link(q); Wn=np.array([v[1] for v in vs])
    for j,g in enumerate(G):
        i=np.nonzero(Wn[:,j]>.004)[0]
        if len(i): vg=q.vertex_groups.new(name=g); [vg.add([int(x)],float(Wn[x,j]),'REPLACE') for x in i]
    habille(q,A['arm'],mat,0,epais); q.modifiers['ep'].offset=1; return q
def double(o,k=.28):
    """un double léger de la pièce, qui sert de mur aux suivantes"""
    me=o.data.copy(); q=bpy.data.objects.new('mur',me); bpy.context.scene.collection.objects.link(q); q.hide_render=True; m=q.modifiers.new('d','DECIMATE'); m.ratio=k; dg=bpy.context.evaluated_depsgraph_get(); n=bpy.data.meshes.new_from_object(q.evaluated_get(dg)); q.modifiers.remove(m); q.data=n; return q
def endroit(o,corps):
    """l'endroit de l'étoffe regarde dehors"""
    P=pts(o); s=0
    for f in o.data.polygons:
        c=f.center; h=corps.find_nearest(c); s+=(1 if (c-h[0]).dot(f.normal)>0 else -1)*f.area
    if s<0: o.data.flip_normals()
def ecarte(P,murs,jeu=.0075,tours=7):
    """avant de lâcher une pièce, on la passe par-dessus celles du dessous : aucun point ne part du mauvais côté"""
    from mathutils.bvhtree import BVHTree; B=[BVHTree.FromPolygons([V(p) for p in pts(m)],[tuple(f.vertices) for f in m.data.polygons]) for m in murs]; P=P.copy()
    for k in range(tours):
        n_=0
        for i,p in enumerate(P):
            for b in B:
                h=b.find_nearest(V(p),.09)
                if h[0] is None: continue
                n=np.array(h[1]); d=float((p-np.array(h[0]))@n)
                if d<jeu: P[i]=p=p+n*(jeu-d)*1.02; n_+=1
        if not n_: break
    return P
def adoucit(o,P0,P1,tours=6):
    """le déplacement s'étale aux voisins : l'écart ne fait pas de marches"""
    from scipy.sparse import csr_matrix; n=len(P0); E=np.empty(len(o.data.edges)*2,'i4'); o.data.edges.foreach_get('vertices',E); E=E.reshape(-1,2); G=csr_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)); d=np.asarray(G.sum(1)).ravel()[:,None]; De=P1-P0; m=np.linalg.norm(De,axis=1)
    for _ in range(tours): De=np.where((np.linalg.norm(De,axis=1)<m)[:,None],De,.4*De+.6*(G@De)/np.maximum(d,1))
    return P0+De
def tend(o,P,murs,passes,k):
    """une pièce posée d'abord bien à plat par-dessus tout le reste (lissée, puis écartée, plusieurs fois) : elle ne garde pas l'empreinte du corps"""
    from scipy.sparse import csr_matrix; n=len(P); E=np.empty(len(o.data.edges)*2,'i4'); o.data.edges.foreach_get('vertices',E); E=E.reshape(-1,2); G=csr_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)); d=np.asarray(G.sum(1)).ravel()[:,None]; bd=np.zeros(n,bool); C=contours(o); [bd.__setitem__(c,True) for c in C]
    for _ in range(passes):
        for _ in range(k):
            Q=(G@P)/np.maximum(d,1); Q[bd]=P[bd]
            for c in C:
                f=c[0]==c[-1]; c=np.array(c[:-1] if f else c); q=P[c]; m=(np.roll(q,1,0)+2*q+np.roll(q,-1,0))/4
                if not f: m[0],m[-1]=q[0],q[-1]
                Q[c]=m
            P=.35*P+.65*Q
        P=ecarte(P,murs,tours=3)
    return ecarte(P,murs)
def tout(A,X,nom):
    from humain import peau; from scipy.spatial import cKDTree; from mathutils.bvhtree import BVHTree
    O=A['O']; zc=A.get('mes',{}).get('zc',1.03); arme=lambda o:o.type=='MESH' and any(m.type=='ARMATURE' and m.object==A['arm'] for m in o.modifiers)   # pas la monture : son pelage s'appelle aussi « robe »
    poilus=any(base(o)=='poils' for o in O); V_=[o for o in O if arme(o) and base(o) in RANG and matiere(o) not in FOURRURES and not (base(o) in('hanches','mantelet') and poilus)]
    # une jupe ou un pan très court posé au bord d'un autre : c'est un galon
    haut=lambda o:np.ptp(pts(o)[:,2]); V2=[o for o in V_ if not (base(o) in('jupe','pan') and haut(o)<.055)]; B=[o for o in O if arme(o) and base(o) in LARGEUR and (o in V_ and o not in V2 or base(o) not in('jupe','pan'))]; V2.sort(key=lambda o:RANG[base(o)])
    if not V2: return
    corps=peau(A,'corps',lambda C,D:C[:,2]>-1,X.chair,.0015,0); [corps.modifiers.remove(m) for m in list(corps.modifiers)]; murs=[double(corps,.45)]
    from humain import peau as _p; bc=BVHTree.FromPolygons([v.co for v in corps.data.vertices],[tuple(f.vertices) for f in corps.data.polygons]); [endroit(o,bc) for o in V2]
    for o in [o for o in O if o.get('mur')]: m=double(o,.45); m['mur']=o['mur']; murs.append(m)      # une cotte, une cuirasse : l'étoffe de ce rang et des suivants se pose dessus
    for o in [o for o in O if base(o)=='filet-bas']: O.remove(o); bpy.data.objects.remove(o)
    avant={o:pts(o).copy() for o in V2}; bord={}
    for o in V2:
        for c in contours(o): bord.setdefault(o,[]).append(avant[o][c])
    dense=lambda c:np.concatenate([c[:-1]+(c[1:]-c[:-1])*t for t in(0,.25,.5,.75)]); K_=[(o,i,cKDTree(dense(c))) for o,L in bord.items() for i,c in enumerate(L)]; choix={}
    for b in B:
        P=pts(b); r=min(K_,key=lambda k:np.quantile(k[2].query(P)[0],.6)); e=np.quantile(r[2].query(P)[0],.6)
        seuil=.12 if base(b)=='galon-pagne' else .07; pris=[r]
        if e>=seuil:      # un galon d'une seule pièce pour les deux pans d'une même étoffe : on le recoud sur chacun
            for o in bord:
                k=[q for q in K_ if q[0] is o]; d=np.array([q[2].query(P)[0] for q in k]); q_=np.quantile(d.min(0),.6)
                if q_<min(e,seuil): e=q_; pris=[k[t] for t in range(len(k)) if (d.argmin(0)==t).mean()>.15]
        if e<seuil:
            for q in pris: choix.setdefault(q[0],{}).setdefault((bord[q[0]][q[1]].mean(0).round(3).tobytes(),q[1]),[]).append((LARGEUR[base(b)],b.data.materials[0]))
            O.remove(b); bpy.data.objects.remove(b)
    fil=hashlib.md5(nom.encode()); os.makedirs(D,exist_ok=True); Q0,Q1={},{}
    bcoarse={o:[c.mean(0) for c in bord.get(o,[])] for o in V2}
    for o in V2:
        am,ra,to,im=PIECES[base(o)]; ep=max([m.thickness for m in o.modifiers if m.type=='SOLIDIFY'] or [.004]); affine(o,to); P=pts(o); z=P[:,2]; C=contours(o); b=base(o); n=len(P); mz=[P[c][:,2].mean() for c in C]
        pres=lambda cs,d=.02:np.clip(1.15-distance(o.data,[i for c in cs for i in c])[0]/d,0,1) if cs else np.zeros(n)
        if b in('braies','capuche'): t=pres(C)
        elif b=='manches': t=np.maximum(pres([C[int(np.argmax(mz))]]),np.clip(1-(np.abs(P[:,0])-.13)/.03,0,1))
        elif b in('tunique','corsage'): t=np.maximum(np.clip(1-(z-zc+.005)/.03,0,1),pres([C[int(np.argmax(mz))]]) if C else 0)
        elif b=='gilet': t=np.maximum.reduce([np.clip(1-(z-zc+.005)/.03,0,1)*(z.min()>.9),pres([C[int(np.argmax(mz))]]),np.clip((z-z.max()+.055)/.02,0,1)*(np.abs(P[:,0])<.19)])
        elif b=='bavette': t=np.clip(np.maximum(1-(z-zc)/.03,1-(z.max()-z)/.02),0,1)
        elif b in('mantelet','manteau','echarpe','camail','col','manche'): t=pres([C[int(np.argmax(mz))]],.03 if b=='manche' else .02)
        else: t=np.clip(1.5-(z.max()-z)/(.05 if b not in('cape','grandcape') else .03),0,1)
        if b in('etole','houppelande'): t=np.maximum(t,np.clip((z-zc-.10)/.06,0,1))      # une étole passée sur les épaules y reste posée
        fil.update((np.round(P*4000)).astype('i4').tobytes()+str(PIECES[base(o)]).encode()+(b'7' if RANG[base(o)]>5 else b'5')+(b'pr'[:o.get('posee',0)])); f=f'{D}{nom}-{o.name}-{fil.hexdigest()[:10]}.npz'; boite=(P.min(0)-.05,P.max(0)+.05); M_=[m for m in murs if RANG[b]>=m.get('mur',0) and (pts(m).min(0)<boite[1]).all() and (pts(m).max(0)>boite[0]).all()]
        if os.path.exists(f) and len(q:=np.load(f)['q'])==n: pass
        else:
            if o.get('posee')==1: M_=[m for m in M_ if base(m)!='manche']      # déjà tendue à sa place (l'étole du prêtre) : seul le bas pend
            t0=time.time(); P_=P if o.get('posee') else tend(o,P,M_,5,14) if RANG[b]==6 and b not in('mantelet','manteau','houppelande') else ecarte(adoucit(o,P,ecarte(P,M_)),M_); fige(o,P_); print('  %s écartée en %.1f s, %d murs'%(o.name,time.time()-t0,len(M_)),flush=True); q=P_ if o.get('posee')==2 else lache(o,t,am,ra,im,M_); mv=np.linalg.norm(q-P,axis=1)
            if not np.isfinite(q).all() or np.quantile(mv,.98)>.25:   # la pièce a glissé : on la retient mieux, et à défaut on garde la coupe posée
                print('  ! glisse :',o.name,round(float(np.quantile(mv,.98)),2),flush=True); fige(o,P_); q=lache(o,np.maximum(t,np.clip((z-zc)/.04,0,1)*(z.max()>zc+.12)+np.clip((z-z.max()+.12)/.05,0,1)).clip(0,1),am*.5,ra*2,im,M_); mv=np.linalg.norm(q-P,axis=1)
                if not np.isfinite(q).all() or np.quantile(mv,.98)>.25: print('  ! chute refusée :',o.name); q=P_
            np.savez_compressed(f+'.tmp.npz',q=q.astype('f4')); os.replace(f+'.tmp.npz',f)
        Q0[o],Q1[o]=P,q; fige(o,q); murs.append(double(o)); cuir=matiere(o) in('cuir','cuirn','violetc','peaubete')
        for (_,i),L in choix.get(o,{}).items():
            c0=bcoarse[o][i]; j=int(np.argmin([np.linalg.norm(P[c].mean(0)-c0) for c in C])); g=[k for k in C[j] if t[k]<.35]
            if len(g)<4: continue
            d,_=distance(o.data,g); l=max(x for x,_ in L); m=[m for x,m in L if x==l][0]; r=lisere_(A,o,d,0,l,m)
            if r: O.append(r)
            if l>.05: r=lisere_(A,o,d,l+.006,l+.017,X.or_); O.append(r) if r else None
        if b in('mantelet','etole') and o.get('posee') and os.environ.get('PORTRAIT'):      # de près, un bras levé ne la chiffonne plus : elle glisse comme une vraie étoffe
            l=o.modifiers.new('glisse','CORRECTIVE_SMOOTH'); l.rest_source='ORCO'; l.iterations=24; l.factor=.5; l.smooth_type='LENGTH_WEIGHTED'
        s=o.modifiers.new('ep','SOLIDIFY'); s.thickness=.0055 if cuir else .0032; s.offset=1; s.use_even_offset=False; s.material_offset=int(bool(o.get('double')))
    [bpy.data.objects.remove(m) for m in [corps]+murs]
    # un collier large se pose sur l'étoffe : ce qui passait par-dessus rentre dessous
    for c in [o for o in O if base(o)=='ousekh']+[o for o in V2 if o.get('posee')]:
        b=__import__("mathutils.bvhtree",fromlist=["x"]).BVHTree.FromObject(c,bpy.context.evaluated_depsgraph_get())
        for o in V2:
            if base(o) not in('corsage','tunique','robe')+(('manche',) if base(c)!='etole' else ()): continue
            Q=Q1[o].copy(); ax=np.c_[Q[:,0]*.55,np.zeros(len(Q)),np.minimum(Q[:,2],pts(c)[:,2].max())-.10]; d_=Q-ax; l=np.linalg.norm(d_,axis=1); d_/=l[:,None]+1e-9; f=np.zeros(len(Q))      # vu de l'épaule, ou du cœur
            for i in np.flatnonzero(Q[:,2]>pts(c)[:,2].min()-.02):
                h=b.ray_cast(V(ax[i]),V(d_[i]),.5)
                if h[0] is not None: f[i]=max(0,l[i]-(h[0]-V(ax[i])).length+(.016 if base(c)=='etole' else .007))
            Q1[o]=Q-d_*f[:,None]; fige(o,Q1[o]); print('  sous le collier :',o.name,int((f>0).sum()))
    # la ceinture se serre sur l'étoffe, et ce qu'elle porte la suit
    ce=[o for o in O if base(o)=='ceinture']; au=[o for o in V2 if (Q1[o][:,2].max()>zc)&(Q1[o][:,2].min()<zc+.03) and base(o) not in('cape','mantelet','manche','manteau','houppelande','grandcape')]
    if ce and au:
        P=pts(ce[0]); c=P.mean(0); U=np.concatenate([Q1[o] for o in au]); U=U[np.abs(U[:,2]-c[2])<.035]; an=np.linspace(-np.pi,np.pi,49)[:-1]; pol=lambda Q:(np.arctan2(Q[:,1]-c[1],Q[:,0]-c[0]),np.hypot(Q[:,0]-c[0],Q[:,1]-c[1])); a1,r1=pol(U); a2,r2=pol(P); f=[]
        for a in an:
            e=lambda x:np.abs((x-a+np.pi)%(2*np.pi)-np.pi)<.10; f.append((np.quantile(r1[e(a1)],.985)+.0075)-(np.quantile(r2[e(a2)],.15) if e(a2).any() else np.interp(a,np.sort(a2),r2[np.argsort(a2)])) if e(a1).any() else np.nan)
        f=np.array(f); f=np.where(np.isfinite(f),f,np.nanmedian(f) if np.isfinite(f).any() else 0.); f=np.clip(f,-.035,.02)
        for _ in range(2): f=.25*np.roll(f,1)+.5*f+.25*np.roll(f,-1)
        for o in O:
            if o.type!='MESH' or base(o) not in('ceinture','jonc','plaque','gemme','rosace','grimoire','fiole','bourse','sac','boucle','trophee','grenade'): continue
            Q=pts(o); 
            if abs(Q[:,2].mean()-c[2])>.22: continue
            a,_=pol(Q); 
            if base(o) not in('ceinture','jonc'): a=np.full(len(Q),pol(Q.mean(0)[None])[0][0])
            k=np.interp(a,np.r_[an,np.pi],np.r_[f,f[0]]); Q[:,0]+=np.cos(a)*k; Q[:,1]+=np.sin(a)*k; o.data.vertices.foreach_set('co',Q.astype('f4').ravel()); o.data.update()
    # la fourrure cousue sur une étoffe et les breloques de son bord tombent avec elle
    for e in O:
        if e.type!='MESH' or base(e) not in('poils','pointe','frange') or not arme(e): continue
        Q=pts(e); L_=[(float(np.quantile(k.query(Q[::7])[0],.04 if base(e)=='frange' else .25)),o,k) for o,k in ((o,cKDTree(Q0[o])) for o in V2 if (o.name==e['sur'] if 'sur' in e else RANG[base(o)] in(2,3,4,5,8) or base(o) in('manteau','houppelande')))]
        if not L_: continue
        d,o,k=min(L_,key=lambda x:x[0])
        if d>.016: continue
        brin=e.get('brin',0); q=Q if not brin else np.repeat(Q.reshape(-1,brin,3)[:,:e['tour']].mean(1),brin,0)   # (une frange suit d'une pièce le point où elle est cousue)
        dd,ii=k.query(q,3 if brin else 8); w=1/(dd+(.002 if brin else .006)); w/=w.sum(1,keepdims=True); Q=Q+((Q1[o]-Q0[o])[ii]*w[...,None]).sum(1)+((Q0[o][ii]*w[...,None]).sum(1)-q+[0,0,.004] if brin else 0.); e.data.vertices.foreach_set('co',Q.astype('f4').ravel()); e.data.update()
    # les étoiles brodées suivent leur étoffe
    R=[(o,cKDTree(pts(o))) for o in O if o.type=='MESH' and base(o) in RIGIDES]; T=[(o,cKDTree(Q0[o])) for o in V2]
    for e in O:
        if e.type!='MESH' or base(e) not in('etoile','rune','surpiqure'): continue
        Q=pts(e); c=Q.mean(0)[None]; d,o,k=min(((float(k.query(c)[0][0]),i,k) for i,(o,k) in enumerate(T)),key=lambda x:x[0]); 
        if d>.05 or any(float(k_.query(c)[0][0])<d for _,k_ in R): continue
        o=T[o][0]; dd,ii=k.query(Q,6); w=1/(dd+.004); w/=w.sum(1,keepdims=True); De=Q1[o]-Q0[o]; dq=(De[ii]*w[...,None]).sum(1); Q=Q+(dq if base(e)=='surpiqure' else dq.mean(0)); e.data.vertices.foreach_set('co',Q.astype('f4').ravel()); e.data.update()
    pas_dans_les_tissus(A,X,[o for o in V2 if base(o) in FLOTTANTS and pts(o)[:,2].min()<.72*(A.get('kz') or 1)])
FLOTTANTS=('robe','jupe','houppelande','manteau','pan','pagne','tablier','cape','grandcape')
def dedans(P,o,arbre,nor):
    """ce qui, de ces points, est du côté du corps par rapport à cette étoffe (de 0 à 1)"""
    _,i=arbre.query(P); return float((((P-arbre.data[i])*nor[i]).sum(1)<.002).mean())
def pas_dans_les_tissus(A,X,V2):
    """à chaque image d'un geste, une cape, une robe, un manteau s'écartent de la jambe qui avance ou recule et de l'étoffe de dessous : poussés devant ou derrière elles, puis lissés autour sans perdre leurs plis"""
    if not V2: return
    from humain import peau; from scipy.spatial import cKDTree
    kz=A.get('kz') or 1; arme=lambda o:o.type=='MESH' and any(m.type=='ARMATURE' and m.object==A['arm'] for m in o.modifiers)
    def sans_pied(o,z0=.10):
        c=o.copy(); c.data=o.data.copy(); c.name='jambes'; bpy.context.scene.collection.objects.link(c); c.hide_render=True; bm=bmesh.new(); bm.from_mesh(c.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<z0*kz],context='VERTS'); bm.to_mesh(c.data); bm.free(); A['O'].append(c); return c
    def fige_(o,e):      # le double d'une pièce, sans épaisseur, à peine plus large
        c=o.copy(); c.data=o.data.copy(); c.name='jambes'; bpy.context.scene.collection.objects.link(c); c.hide_render=True
        [c.modifiers.remove(m) for m in list(c.modifiers) if m.type in('SOLIDIFY','SUBSURF','NODES')]; m=c.modifiers.new('large','DISPLACE'); m.strength=e; m.mid_level=0; A['O'].append(c); return c
    def bloc_(L,e):      # plusieurs pièces rigides en une seule, avec leurs poids : un seul obstacle à regarder au lieu de dizaines
        Q=[];F=[];Gr={};n=0
        for u in L:
            P=pts(u); Q+=P.tolist(); F+=[tuple(i+n for i in f.vertices) for f in u.data.polygons]; G,W=poids_de(u)
            for k,g in enumerate(G):
                if g in A['arm'].data.bones:
                    for i in np.flatnonzero(W[:,k]>.004): Gr.setdefault(g,[]).append((int(i)+n,float(W[i,k])))
            n+=len(P)
        me=bpy.data.meshes.new('jambes'); me.from_pydata(Q,[],F); c=bpy.data.objects.new('jambes',me); bpy.context.scene.collection.objects.link(c); c.hide_render=True
        for g,L_ in Gr.items(): g=c.vertex_groups.new(name=g); [g.add([i],w,'REPLACE') for i,w in L_]
        m=c.modifiers.new('os','ARMATURE'); m.object=A['arm']; o_=[m_ for m_ in L[0].modifiers if m_.type=='ARMATURE'][0]; m.use_deform_preserve_volume=o_.use_deform_preserve_volume; m=c.modifiers.new('large','DISPLACE'); m.strength=e; m.mid_level=0; A['O'].append(c); return c
    j=peau(A,'jambes',lambda C,D:(C[:,2]<1.0*kz)&(np.abs(C[:,0])<.34)&(D['hand_l']+D['hand_r']+D['lowerarm_l']+D['lowerarm_r']<.2),X.chair,.010,0,lisse=3); j.hide_render=True; A['O'].append(j); j_=sans_pied(j)
    dur=[(o,pts(o)) for o in A['O'] if o not in(j,j_) and o not in V2 and arme(o) and base(o) not in('poils','frange','galon','etoile','rune','surpiqure','lisere','peau','manche','manches') and not base(o).startswith('ourlet')]
    dur=[(o,P[P[:,2]<.95*kz][::3]) for o,P in dur if len(P) and P[:,2].min()<.86*kz and np.ptp(P,0).max()>.05]; T={}
    for o in V2: n=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('normal',n); T[o]=(cKDTree(pts(o)),n.reshape(-1,3))
    rang=lambda o:sum(dedans((lambda P:P[P[:,2]<.9*kz][::5])(pts(u)),o,*T[o])>.6 for u in V2 if u is not o)
    faits=[]; avant_={o:fige_(o,0) for o in V2}
    for o in sorted(V2,key=lambda o:(RANG[base(o)],rang(o))):
        P=pts(o); cape=base(o) in('cape','grandcape'); R_=[u for u,Q in dur if len(Q) and (cape or dedans(Q[Q[:,2]>P[:,2].min()+.06] if (Q[:,2]>P[:,2].min()+.06).sum()>20 else Q,o,*T[o])>.6)]; M=[j]+([bloc_(R_,.014 if cape else .008)] if R_ else [])+[fige_(u,.007) for u in faits if dedans((lambda Q:Q[Q[:,2]<.9*kz][::5])(pts(u)),o,*T[o])>.6]
        M_=[j_]+[c if not pied else sans_pied(c) for c in M[1:] for pied in [pts(c)[:,2].min()<.10*kz and c.data.name.startswith('jambes')]]
        w=np.ones(len(P)) if cape else np.clip((1.0*kz-P[:,2])/(.14*kz),0,1); y=P[:,1]+.03; cote=(np.abs(P[:,0])>1.1*np.abs(y))&(np.abs(P[:,0])>.06)
        G=[('derriere',w,1,1)] if cape else [('dehors_g',w*(cote&(P[:,0]>0)),0,1),('dehors_d',w*(cote&(P[:,0]<0)),0,-1),('derriere',w*(~cote&(y>0)),1,1),('devant',w*(~cote&(y<=0)),1,-1)]; g=o.vertex_groups.new(name='flotte'); [g.add([int(i)],float(w[i]),'REPLACE') for i in np.flatnonzero(w>0)]
        for n,w_,_,_ in G: g=o.vertex_groups.new(name=n); [g.add([int(i)],float(w_[i]),'REPLACE') for i in np.flatnonzero(w_>0)]
        N=[]
        for t in (0,160,0,30,0):
            if t: m=o.modifiers.new('flotte','CORRECTIVE_SMOOTH'); m.rest_source='ORCO'; m.smooth_type='LENGTH_WEIGHTED'; m.factor=.5; m.iterations=t; m.vertex_group='flotte'; N.append(m.name); continue
            for net in (0,1):      # d'abord jusqu'à la jambe, pour ce qui est resté du mauvais côté ; puis au travers
                for n,_,axe,sens in G:
                    for c in (M if axe and sens>0 else M_): m=o.modifiers.new('jambe','SHRINKWRAP'); m.target=c; m.wrap_method='PROJECT'; m.use_project_z=False; m.use_project_x=axe==0; m.use_project_y=axe==1; m.use_positive_direction=sens>0; m.use_negative_direction=sens<0; m.cull_face='FRONT' if net else 'OFF'; m.project_limit=.60 if net else (.30 if axe else .10); m.offset=0; m.vertex_group=n; N.append(m.name)
        k=[i for i,m in enumerate(o.modifiers) if m.type=='ARMATURE'][0]+1
        for i,n in enumerate(N): o.modifiers.move([m.name for m in o.modifiers].index(n),k+i)
        faits.append(o); print('  ',o.name,'s’écarte de',len(M),'obstacle(s) dont',len(R_),'pièce(s) jointes',flush=True)
    # le galon, la frange, l'étoile cousus sur elles les suivent pas à pas : le même écart que les trois points d'étoffe les plus proches
    pour={}; fixes=[(o,cKDTree(pts(o))) for o in A['O'] if arme(o) and o not in V2 and base(o) in RANG and not o.hide_render]
    for e in list(A['O']):
        if e in V2 or not arme(e) or base(e) not in('galon','frange','etoile','rune','surpiqure','lisere') and not base(e).startswith('ourlet'): continue
        Q=pts(e); L=[(float(np.median(T[o][0].query(Q[::3])[0])),i) for i,o in enumerate(V2)]; d,i=min(L)
        if d>.03 or any(float(np.median(k.query(Q[::3])[0]))<d for _,k in fixes): continue
        if i not in pour: pour[i]=(avant_[V2[i]],fige_(V2[i],0)); pour[i][1].name='patron'
        brin=e.get('brin',0); q=Q if not brin else np.repeat(Q.reshape(-1,brin,3)[:,:e['tour']].mean(1),brin,0); dd,ii=T[V2[i]][0].query(q,3); w=1/(dd+.002); w/=w.sum(1,keepdims=True)
        for k in range(3): e.data.attributes.new('pt%d'%k,'INT','POINT').data.foreach_set('value',ii[:,k].astype('i4')); e.data.attributes.new('po%d'%k,'FLOAT','POINT').data.foreach_set('value',w[:,k].astype('f4'))
        m=e.modifiers.new('suit','NODES'); m.node_group=suit_(*pour[i]); e.modifiers.move(len(e.modifiers)-1,[q.type for q in e.modifiers].index('ARMATURE')+1)
def suit_(a,b):
    """nœuds : chaque point prend l'écart entre l'étoffe avant (a) et après (b) avoir été poussée"""
    g=bpy.data.node_groups.new('suit','GeometryNodeTree'); g.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry'); g.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry'); N,L=g.nodes,g.links; e_,s_=N.new('NodeGroupInput'),N.new('NodeGroupOutput'); pos=N.new('GeometryNodeInputPosition'); I=[]
    for o in(a,b): i=N.new('GeometryNodeObjectInfo'); i.transform_space='ORIGINAL'; i.inputs[0].default_value=o; I.append(i.outputs['Geometry'])
    tot=None
    for k in range(3):
        att=[]
        for n,t in(('pt%d'%k,'INT'),('po%d'%k,'FLOAT')): x=N.new('GeometryNodeInputNamedAttribute'); x.data_type=t; x.inputs[0].default_value=n; att.append([q for q in x.outputs if q.enabled and q.name=='Attribute'][0])
        P=[]
        for geo in I: x=N.new('GeometryNodeSampleIndex'); x.data_type='FLOAT_VECTOR'; x.domain='POINT'; L.new(geo,x.inputs['Geometry']); L.new(pos.outputs[0],[q for q in x.inputs if q.enabled and q.name=='Value'][0]); L.new(att[0],x.inputs['Index']); P.append([q for q in x.outputs if q.enabled][0])
        d=N.new('ShaderNodeVectorMath'); d.operation='SUBTRACT'; L.new(P[1],d.inputs[0]); L.new(P[0],d.inputs[1]); f=N.new('ShaderNodeVectorMath'); f.operation='SCALE'; L.new(d.outputs[0],f.inputs[0]); L.new(att[1],f.inputs['Scale'])
        if tot is None: tot=f.outputs[0]
        else: x=N.new('ShaderNodeVectorMath'); L.new(tot,x.inputs[0]); L.new(f.outputs[0],x.inputs[1]); tot=x.outputs[0]
    p=N.new('GeometryNodeSetPosition'); L.new(e_.outputs[0],p.inputs['Geometry']); L.new(tot,p.inputs['Offset']); L.new(p.outputs[0],s_.inputs[0]); return g
