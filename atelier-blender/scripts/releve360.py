# releve360.py : relève une troupe entière, point par point et image par image, telle que l'atelier la déforme vraiment (muscles, étoffes
# calculées, poils, armes tenues, monture…), et la fige une fois dans sa « pose de base » : bras écartés, mains fermées, armes à part.
# Sert à anime360.py. Rien n'est supposé de la façon dont une pièce bouge : on lit ses sommets.
#   R=releve(nom)  ->  R.pieces (Piece), R.os {nom:(F+1,4,4)}, R.images [(geste,i,t)], R.gestes {nom:(debut,n,duree,boucle)}
# La première image (0) est la pose de base ; les autres suivent, geste après geste.
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import time,math; import numpy as np
from troupe import *
t0=time.time(); dit=lambda *a:print('360',f'{time.time()-t0:6.0f}s',*a,flush=True)
BRINS=5000      # au plus tant de brins suivis par pièce de poil (les autres suivent leurs voisins)
class Piece:
    """nom ; genre : 'maille', 'poil' ; outil : son nom dans O, ou None ; Y (F+1,V,3) ; T (n,3) les facettes ; vu (F+1,) ; o : l'objet d'origine ; haut : la pièce figée dans la pose de base, avec ses matières"""
    def __init__(s,**k): s.__dict__.update(k)
def monde(o): return np.array(o.matrix_world,float)
def fils(o,dg,M_=6):
    """les brins d'une fourrure, d'une barbe, d'une crinière : (n,M_,3), dans le monde"""
    if o.type=='MESH':
        e=o.evaluated_get(dg); me=e.to_mesh(); q=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',q); e.to_mesh_clear(); q=q.reshape(-1,6,3,3).mean(2)
    else:
        c=o.evaluated_get(dg).data; n=len(c.points); p=np.empty(n*3,'f4'); c.position_data.foreach_get('vector',p); p=p.reshape(-1,3); m=len(c.curves); de=np.empty(m,np.int32); c.curves.foreach_get('first_point_index',de); nb=np.empty(m,np.int32); c.curves.foreach_get('points_length',nb)
        u=np.linspace(0,1,M_)[None,:]*(nb-1)[:,None]; i=np.minimum(u.astype(int),np.maximum(nb[:,None]-2,0)); f=(u-i)[...,None]; q=p[de[:,None]+i]*(1-f)+p[de[:,None]+np.minimum(i+1,nb[:,None]-1)]*f
    W=monde(o); return (q@W[:3,:3].T+W[:3,3]).astype('f4')
def points(o,dg):
    e=o.evaluated_get(dg); me=e.to_mesh(); q=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',q); e.to_mesh_clear(); W=monde(o); return (q.reshape(-1,3)@W[:3,:3].T+W[:3,3]).astype('f4')
def tresse_(o,dg,nom='haut',cotes=3):
    """des brins en courbes, refaits en petits tubes : la cuisson ne sait lire que des facettes"""
    c=o.evaluated_get(dg).data; n=len(c.points); p=np.empty(n*3,'f4'); c.position_data.foreach_get('vector',p); W=monde(o); p=p.reshape(-1,3)@W[:3,:3].T+W[:3,3]; m=len(c.curves); de=np.empty(m,np.int32); c.curves.foreach_get('first_point_index',de); nb=np.empty(m,np.int32); c.curves.foreach_get('points_length',nb); r=np.full(n,.0008,'f4')
    if 'radius' in c.attributes: c.attributes['radius'].data.foreach_get('value',r)
    r=r*np.linalg.norm(W[:3,0]); q=np.repeat(np.arange(m),nb); a=np.maximum(np.arange(n)-1,de[q]); b=np.minimum(np.arange(n)+1,(de+nb-1)[q]); T=p[b]-p[a]; T/=np.maximum(np.linalg.norm(T,axis=1,keepdims=True),1e-9); u=np.cross(T,(.31,.22,.93)); u/=np.maximum(np.linalg.norm(u,axis=1,keepdims=True),1e-9); w=np.cross(T,u)
    an=2*np.pi*np.arange(cotes)/cotes; X=(p[:,None]+(u[:,None]*np.cos(an)[None,:,None]+w[:,None]*np.sin(an)[None,:,None])*np.maximum(r,.0006)[:,None,None]).reshape(-1,3); i=np.nonzero(q[:-1]==q[1:])[0]; F=np.concatenate([np.stack([i*cotes+k,i*cotes+(k+1)%cotes,(i+1)*cotes+(k+1)%cotes,(i+1)*cotes+k],1) for k in range(cotes)])
    me=bpy.data.meshes.new(nom); me.vertices.add(len(X)); me.vertices.foreach_set('co',X.astype('f4').ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,4,dtype=np.int32)); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); me.update(calc_edges=True)
    for a in c.attributes:
        if a.name in('position','radius','curve_offsets') or a.name.startswith('.'): continue
        g={'FLOAT':('value',1,'f4'),'FLOAT_COLOR':('color',4,'f4'),'FLOAT_VECTOR':('vector',3,'f4')}.get(a.data_type)
        if not g: continue
        v=np.empty(len(a.data)*g[1],g[2]); a.data.foreach_get(g[0],v); v=v.reshape(-1,g[1]); v=v if a.domain=='POINT' else np.repeat(v,nb,0); me.attributes.new(a.name,a.data_type,'POINT').data.foreach_set(g[0],np.repeat(v,cotes,0).ravel())
    for s in o.material_slots: me.materials.append(s.material)
    n=bpy.data.objects.new(nom,me); bpy.context.scene.collection.objects.link(n); return n
def fige(o,dg,nom='haut'):
    """la pièce telle qu'elle est posée : maillage à part, au repère du monde"""
    if o.type!='MESH': return tresse_(o,dg,nom)
    me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); W=o.matrix_world.copy(); me.transform(W); n=bpy.data.objects.new(nom,me); bpy.context.scene.collection.objects.link(n)
    if W.determinant()<0: me.flip_normals()
    for i,s in enumerate(o.material_slots):
        if i<len(me.materials): me.materials[i]=s.material
    return n
def facettes(o,dg):
    e=o.evaluated_get(dg); me=e.to_mesh(); me.calc_loop_triangles(); T=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',T); mi=np.empty(len(me.loop_triangles),np.int32); me.loop_triangles.foreach_get('material_index',mi); e.to_mesh_clear(); return T.reshape(-1,3),mi
def pose_de_base(C,T_,F0,monture):
    """à pied : la troupe au repos de l'atelier (bras écartés), les mains déjà fermées ; en selle ou à quatre pattes : le geste du repos, les bras écartés du corps"""
    p,D,ph=F0
    if T_.get('fauve'): return dict(p),dict(D),np.array(ph)
    if monture:
        q={k:v for k,v in p.items() if k not in('ecu','outil','prise_l','prise_r','main_l','main_r','coude_l','coude_r','pose_outils')}; q['main_l']=('pend',34,6,14); q['main_r']=('pend',34,6,14); q['epaule']=0
        try: D2,ph2=C.pose(q)
        except Exception as e: dit('pose de base en selle :',e); return dict(p),dict(D),np.array(ph)
        # (`C.pose` le rend debout sur le sol, au milieu de sa monture : le bassin dit où est la selle, et tout le corps l'y suit ; la cape reste comme au repos)
        S_=np.asarray(D['pelvis'])@np.asarray(D2['pelvis']).T; D2={k:S_@np.asarray(v) for k,v in D2.items()}; D2.update({k:v for k,v in D.items() if k.startswith('cape')}); ph2=np.array(ph,float); H0=D
    else: D2={n:np.eye(3) for n in C.B}; ph2=np.array(C.B['pelvis'][0],float); H0=D
    for c in 'lr':
        h='hand_'+c
        if h not in C.B: continue
        for n in C.B:
            if n.endswith('_'+c) and n.split('_')[0] in('index','middle','ring','pinky','thumb') and n in H0: D2[n]=D2.get(h,np.eye(3))@H0[h].T@H0[n]
    return dict(p),D2,np.array(ph2)
def monte_engin(nom):
    """un engin ou un navire (les bêtes : creatures360.py) : ses scripts refont à chaque image leurs pièces mobiles, toujours dans le même ordre. Rend l'objet (pose, tourne), ses gestes et les matières du camp"""
    import engins as E,engins_peuples
    if nom in E.ENGINS: E.ENGINS[nom].get('mat',E.matieres_engins)(); N=E.Engin(nom); return N,N.d['gestes'],list(getattr(E.X,'equipe',()))
    import navires as V_; V_.matieres_navires(); N=V_.Navire(nom); return N,N.d['gestes'],list(getattr(V_.X,'equipe',()))
def releve_engin(nom):
    """même résultat que releve, pour ce qui n'a pas de squelette : chaque ensemble de pièces qui bouge d'un bloc devient un os"""
    import json
    import creatures360 as CR; bete=nom in CR.NOMS; N,G,eq,sv=CR.monte(nom) if bete else (*monte_engin(nom),None); cad=[]; J=json.load(open(f'{os.path.dirname(os.path.dirname(os.path.abspath(__file__)))}/../jeu/assets/troupes/{nom}.json'))['clips']; N.tourne(0); dit('monté',nom)
    R=Piece(nom=nom,echelle=1,gestes={},images=[('base',0,0.)],equipe=eq,parents={}); suite=[]
    for g in J:
        if g.endswith('-virage') or g not in G: continue
        n=G[g]['n']; assert n==J[g]['images'],(g,n,J[g]['images']); R.gestes[g]=(len(suite)+1,n,J[g]['duree'],bool(J[g].get('boucle',True))); suite+=[(g,i) for i in range(n)]
    R.images+=[(g,i,0.) for g,i in suite]; n=len(suite)+1; D={}; ordre=[]
    for t,(g,i) in enumerate([suite[R.gestes['repos'][0]-1 if 'repos' in R.gestes else 0]]+suite):
        N.pose(g,i); dg=bpy.context.evaluated_depsgraph_get(); C={}; L=[o for o in list(getattr(N,'fixe',()))+list(N.mob) if o.type in('MESH','CURVES','CURVE') and not o.hide_render and o.name in bpy.context.view_layer.objects and not(bete and o.name.startswith(CR.FEU))]
        if sv: cad.append(sv.cadres(N.cap.matrix_world))
        def rang(o): a,_,b=o.name.rpartition('.'); return (a,int(b)) if b.isdigit() and a else (o.name,0)
        for o in sorted(L,key=rang):
            poil=o.type=='CURVES'; Y=fils(o,dg) if poil else points(o,dg)
            if not len(Y): continue
            b=(rang(o)[0],len(Y)); C[b]=C.get(b,0)+1; k=b+(C[b],)
            if k not in D:
                T,mi=(None,None) if poil else facettes(o,dg)
                if not poil and not len(T): continue
                h=fige_(o,dg,'haut-'+rang(o)[0]); h.hide_render=True; h.hide_set(True); D[k]=q=Piece(nom=k[0],o=None,genre='poil' if poil else 'maille',outil=None,T=T,mi=mi,vu=np.zeros(n,bool),haut=h,mats=[s.material for s in h.material_slots],ne=t); ordre.append(k)
                if poil: q.choix=np.random.default_rng(3).permutation(len(Y))[:BRINS]; q.tous=Y
                q.Y=np.empty((n,)+(Y[q.choix].reshape(-1,3) if poil else Y).shape,'f4')
            q=D[k]; q.Y[t]=Y[q.choix].reshape(-1,3) if poil else Y; q.vu[t]=True
        if t%20==0: dit('image',t,'/',n,len(D),'pièces')
    P=[D[k] for k in ordre]; B=[]
    for a,q in enumerate(P):
        if q.vu.mean()<(.6 if bete else .98):      # (ce qui ne se montre que par moments — un boulet, une corde retendue — est traité comme une arme : à part, réduit à un point quand il n'est pas là)
            q.outil=f'piece{a}'; q.ref=q.ne; q.Y[0]=q.Y[q.ne]; q.vu[0]=False
        for t in range(1,n):
            if not q.vu[t]: q.Y[t]=q.Y[t-1]
        if q.outil: continue
        # le mouvement d'ensemble de la pièce : tout d'un bloc, ou souple (un cordage qui se tend)
        from attache360 import rigides,applique_; j=np.random.default_rng(0).permutation(q.Y.shape[1])[:60]; X=q.Y[0][j]; b=rigides(np.broadcast_to(X,(n,len(j),3)),q.Y[:,j]); q.bloc=b if np.percentile(np.linalg.norm(applique_(b,X)-q.Y[:,j],axis=2),98)<.012 else None
    R.pieces=P; R.n=n; b_=R.blocs=blocs(P,n); g=sorted(set(b_.values())); B=[next(P[i].bloc for i in sorted(b_,key=lambda i:-np.ptp(P[i].Y[0],0).max()) if b_[i]==c and P[i].bloc is not None) for c in g if c<1000]
    R.os={('piece',f'piece{i}'):np.concatenate([b,np.broadcast_to([[0,0,0,1.]],(n,1,4))],1) for i,b in enumerate(B)}; 
    if bete: R.blocs=None; R.os.update({('chaine',f'chaine{i}'):np.array([c[i] for c in cad]) for i in range(len(cad[0]) if cad else 0)})      # (une bête a une peau d'un seul tenant, et ses os où il en faut)
    R.parents={k:None for k in R.os}; R.sol=min(float(q.Y[0][:,2].min()) for q in P if not q.outil); dit('relevé',len(P),'pièces dont',sum(bool(q.outil) for q in P),'par moments,',len(B),'blocs,',sum(c>=1000 for c in g),'souples,',n,'images'); return R
def blocs(P,n,K=int(os.environ.get('BLOCS','34'))):
    """les pièces qui vont ensemble : {pièce: bloc}, au plus K blocs, chacun sa peau et son os, que rien ne s'étire entre deux poutres qui se séparent ; les pièces souples (1000 et plus) ont la leur"""
    from attache360 import applique_; from scipy.cluster.hierarchy import linkage,fcluster; L=[i for i,q in enumerate(P) if not q.outil and q.bloc is not None]; S={i:1000+k for k,i in enumerate(i for i,q in enumerate(P) if not q.outil and q.bloc is None)}
    c=[]
    for i in L: X=P[i].Y[0]; a,b=X.min(0),X.max(0); c.append(np.array([[(a,b)[(k>>e)&1][e] for e in range(3)] for k in range(8)]))
    c=np.array(c); t=np.array([np.linalg.norm(np.ptp(x,0)) for x in c]); m=len(L); D=np.zeros((m,m)); A=np.array([applique_(P[i].bloc,c.reshape(-1,3)).reshape(n,m,8,3) for i in L]).astype('f4') if m<420 else None
    for a in range(m):
        ya=A[a] if A is not None else applique_(P[L[a]].bloc,c.reshape(-1,3)).reshape(n,m,8,3); vrai=np.stack([ya[:,b] for b in range(m)],1); propre=np.stack([(A[b][:,b] if A is not None else applique_(P[L[b]].bloc,c[b])) for b in range(m)],1); D[a]=np.linalg.norm(vrai-propre,axis=3).mean(2).max(0)*(.05+t)      # (ce que b perd à suivre a : un clou peu, une poutre beaucoup)
    D=np.minimum(D,D.T); np.fill_diagonal(D,0); 
    if m<2: G={i:0 for i in L}
    else: from scipy.spatial.distance import squareform; Z=linkage(squareform(D,checks=False),'average'); f=fcluster(Z,.0004,'distance'); f=fcluster(Z,K,'maxclust') if len(set(f))>K else f; G={i:int(x) for i,x in zip(L,f)}
    if G:      # (un clou qui disparaît, une petite boucle : avec le bloc le plus proche ; seules les grandes pièces souples ont leur peau à elles)
        from scipy.spatial import cKDTree; X=np.concatenate([P[i].Y[0][::3] for i in L]); g=np.concatenate([np.full(len(P[i].Y[0][::3]),G[i]) for i in L]); t_=cKDTree(X); pt=sorted(S,key=lambda i:-np.ptp(P[i].Y[0],0).max())
        for r,i in enumerate(pt):
            if r>=5 or np.ptp(P[i].Y[0],0).max()<.15: S[i]=int(np.bincount(g[t_.query(P[i].Y[0][::3])[1]]).argmax())
    return {**G,**S}
def fige_(o,dg,nom):
    """comme fige, et les courbes gonflées (tubes, cordages) en facettes"""
    return fige(o,dg,nom) if o.type=='MESH' or o.type=='CURVES' else (lambda me:(me.transform(o.matrix_world),(lambda n:(bpy.context.scene.collection.objects.link(n),n)[1])(bpy.data.objects.new(nom,me)))[1])(bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg))
def defait(o,dg,T,mi):
    """l'étoffe d'un spectre se défait en fumée vers le bas : là où l'image la montre transparente, le modèle n'a plus de facette, et l'ourlet reste en lambeaux"""
    def fume(m):
        if not(m and m.use_nodes): return False
        N=m.node_tree.nodes; p=next((x for x in N if x.type=='BSDF_PRINCIPLED'),None); return bool(p and p.inputs['Emission Strength'].is_linked and any(x.type=='BSDF_TRANSPARENT' for x in N) and any(x.type=='ATTRIBUTE' and x.attribute_name=='dech' for x in N))
    if not any(fume(s.material) for s in o.material_slots): return T,mi
    from mathutils import noise,Vector
    e=o.evaluated_get(dg); me=e.to_mesh(); a=me.attributes.get('dech')
    if a is None or a.domain!='POINT': e.to_mesh_clear(); return T,mi
    d=np.empty(len(me.vertices)*3,'f4'); a.data.foreach_get('vector',d); d=d.reshape(-1,3); e.to_mesh_clear(); u,h=d[:,0],d[:,1]
    n=np.array([noise.noise(Vector((x*7.5,y,7.7))) for x,y in zip(u,h)]); zg=np.abs((u/.060+3*n)%1-.5); q=np.array([noise.noise(Vector((x*16,y*2,3.1))) for x,y in zip(u,h)]); E=.30*(1.05*zg+.31*(1+q))
    g=(h-E)[np.asarray(T)].mean(1)>0; dit('étoffe défaite',o.name,round(1-float(g.mean()),3)); return np.asarray(T)[g],np.asarray(mi)[g]
def releve(nom,finesse=1,haut=True):
    """finesse : une image sur tant (pour les essais)"""
    if nom not in MV.TROUPES: return releve_engin(nom)
    X,A,C,O,T_=monte(nom); arm=A['arm']; sc=bpy.context.scene; bpy.context.view_layer.update(); dit('monté',nom)
    R=Piece(nom=nom,X=X,A=A,C=C,T_=T_,echelle=T_.get('echelle',1),gestes={},images=[('base',0,0.)]); suite=[]
    for g in T_['gestes']:
        d,F=geste(C,T_,g); F=[(dict(p),dict(D),np.array(ph,float)) for p,D,ph in F]; R.gestes[g]=(len(suite)+1,len(F),d['duree'],d.get('boucle',True)); suite+=F; R.images+=[(g,i,0.) for i in range(len(F))]
    outils_={o.name:n for n,o in O.items() if o is not None}; montrables=set()
    for p,_,_ in suite: montrables|=set(p.get('montre',()))
    g0='repos' if 'repos' in R.gestes else next(iter(R.gestes)); base=pose_de_base(C,T_,suite[R.gestes[g0][0]-1],C.monture if hasattr(C,'monture') else None)
    lueur=lambda o:o.name.startswith('halo')      # une lueur n'a pas de peau : figée, elle ferait une boule
    vus=[o for o in sc.objects if o.type in('MESH','CURVES') and not o.hide_render and o.name not in outils_ and not lueur(o)]+[O[n] for n in montrables if n in O]; arms=[o for o in sc.objects if o.type=='ARMATURE']; P=[]; n=len(suite)+1
    R.os={}; dep=R.gestes[g0]; vu_=lambda n,t:n in suite[t-1][0].get('montre',()); ref={n:next((t for t in [*range(dep[0],dep[0]+dep[1]),*range(1,len(suite)+1)] if vu_(n,t)),None) for n in montrables}      # l'image où chaque arme se montre d'abord (au repos si possible) : c'est là qu'on la fige
    def met(p,D,ph): G.applique(arm,C,D,ph); tient(O,C,p,D,ph); bpy.context.view_layer.update(); return bpy.context.evaluated_depsgraph_get()
    # la pose de base : c'est elle qu'on fige, avec ses matières ; les armes seront photographiées à part, telles qu'on les tient
    p0={**base[0],'montre':()}
    for t,(p,D,ph) in enumerate([(p0,*base[1:])]+suite):
        for o in O.values():
            if o is not None: o.hide_render=o.hide_viewport=False
        dg=met(p,D,ph)
        for a in arms:
            e=a.evaluated_get(dg); W=monde(a)
            for b in e.pose.bones: R.os.setdefault((a.name,b.name),np.empty((n,4,4)))[t]=W@np.array(b.matrix)
        for k,o in enumerate(vus):
            poil=o.type=='CURVES' or o.data.name.startswith('poils'); out=outils_.get(o.name)
            if t==0: T,mi=(None,None) if poil else defait(o,dg,*facettes(o,dg)); P.append(Piece(nom=o.name.split('.')[0],o=o,genre='poil' if poil else 'maille',outil=out,T=T,mi=mi,vu=np.ones(n,bool),haut=None,mats=[s.material for s in o.material_slots]));
            q=P[k]
            if poil:
                Y=fils(o,dg)
                if t==0: q.tous=Y; q.choix=np.random.default_rng(3).permutation(len(Y))[:BRINS]
                Y=Y[q.choix].reshape(-1,3)
            else: Y=points(o,dg)
            if t==0: q.Y=np.empty((n,)+Y.shape,'f4')
            assert Y.shape==q.Y.shape[1:],('le nombre de points change',o.name,Y.shape,q.Y.shape); q.Y[t]=Y
            if out: q.vu[t]=out in p.get('montre',())
        for q in P:
            if haut and t==(ref[q.outil] if q.outil else 0): q.haut=fige(q.o,dg,'haut-'+q.o.name); q.haut.hide_render=True; q.haut.hide_set(True)
        if t%20==0: dit('image',t,'/',n)
    for q in P:
        assert np.isfinite(q.Y).all(),('point perdu',q.o.name)
        if q.outil: q.vu[0]=False; q.ref=ref[q.outil]; q.Y[0]=q.Y[q.ref]      # (sa pose de base : là où on l'a figée)
    R.parents={(a.name,b.name):b.parent.name if b.parent else None for a in arms for b in a.data.bones}; R.pieces=P; R.n=n; R.equipe=list(getattr(X,'equipe',())); R.sol=min(float(q.Y[0][:,2].min()) for q in P if not q.outil); dit('relevé',len(P),'pièces,',sum(q.Y.shape[1] for q in P),'points,',n,'images'); return R
def garde(R,f):
    """range le relevé (points et matières) : les essais suivants repartent de là, et la mémoire de l'atelier est rendue"""
    import pickle
    garde_={q.haut for q in R.pieces if q.haut}; mats=[[m.name if m else None for m in q.mats] for q in R.pieces]; eq=[m.name for m in R.equipe]; [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o not in garde_]
    for _ in range(3): bpy.data.orphans_purge(do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=f+'.blend',compress=False); L_=[{k:v for k,v in q.__dict__.items() if k not in('o','haut','mats')}|{'haut':q.haut.name if q.haut else None,'mats':mats[i]} for i,q in enumerate(R.pieces)]
    pickle.dump(dict(parents=getattr(R,'parents',{}),blocs=getattr(R,'blocs',None),nom=R.nom,echelle=R.echelle,gestes=R.gestes,images=R.images,os=R.os,n=R.n,sol=R.sol,equipe=eq,pieces=L_),open(f+'.pkl','wb'),4); dit('rangé',round(os.path.getsize(f+'.pkl')/1e6),'+',round(os.path.getsize(f+'.blend')/1e6),'Mo')
def reprend(f,blend=True):
    import pickle
    d=pickle.load(open(f+'.pkl','rb')); R=Piece(**d); R.pieces=[Piece(**q) for q in d['pieces']]
    if blend:
        bpy.ops.wm.open_mainfile(filepath=f+'.blend')
        for q in R.pieces: q.haut=bpy.data.objects[q.haut]; q.mats=[bpy.data.materials.get(m) if m else None for m in q.mats]
        R.equipe=[bpy.data.materials.get(m) for m in R.equipe]
    return R
if __name__=='__main__':
    R=releve(sys.argv[1]); garde(R,sys.argv[2]) if len(sys.argv)>2 else None; [print(q.nom,q.genre,q.outil,q.Y.shape,q.vu.mean()) for q in R.pieces]; print(len(R.os),'os')
