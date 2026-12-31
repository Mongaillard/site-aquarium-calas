# humain.py : un vrai corps humain (MakeHuman, domaine public CC0), son squelette avec tous ses doigts, et de quoi
# l'habiller : chaque vêtement est une peau décollée du corps, coupée au ciseau (des plans) et cousue au même squelette.
# Données : pip download anny==0.6.2 --no-deps, puis anny/data/mpfb2 -> atelier-blender/src/mpfb2
from commun import *
import numpy as np, gzip, bmesh
from mathutils import Matrix as M, Vector as V
MH=f'{S}/src/mpfb2'
def vb(p): return np.stack([p[...,0],-p[...,2],p[...,1]],-1)*.1
def _obj():
    P=[];F=[];g=''
    for l in open(f'{MH}/3dobjs/base.obj'):
        w=l.split()
        if not w: continue
        if w[0]=='v': P.append(tuple(map(float,w[1:4])))
        elif w[0]=='g': g=w[1]
        elif w[0]=='f': F.append((g,tuple(int(x.split('/')[0])-1 for x in w[1:])))
    return np.array(P),F
def cible(P,nom,k):
    if not k: return
    for l in gzip.open(f'{MH}/targets/{nom}.target.gz','rt'):
        w=l.split()
        if len(w)==4 and w[0][0]!='#': P[int(w[0])]+=np.array(list(map(float,w[1:])))*k
def _melange(x,bas,haut): return [(bas,1-2*x),('average',2*x)] if x<=.5 else [('average',2-2*x),(haut,2*x-1)]
def anatomie(muscle=.6,poids=.5,ideal=.6,race='caucasian',details=(),sexe='male'):
    """la forme du corps : sommets (Blender, mètres, pieds au sol, face -Y), faces rangées par pièce, os (tête, queue, parent), poids"""
    P,F=_obj(); cible(P,f'macrodetails/{race}-{sexe}-young',1)
    for m,a in _melange(muscle,'min','max'):
        for p,b in _melange(poids,'min','max'):
            q=f'{m}muscle-{p}weight'; cible(P,f'macrodetails/universal-{sexe}-young-{q}',a*b); cible(P,f'macrodetails/proportions/{sexe}-young-{q}-idealproportions',a*b*ideal)
    for n,k in details: cible(P,n,k)
    P=vb(P); G=json.load(open(f'{MH}/mesh_metadata/basemesh_vertex_groups.json')); I={k:np.concatenate([np.arange(a,b+1) for a,b in v]) for k,v in G.items()}
    P[:,2]-=P[I['body'],2].min(); R=json.load(open(f'{MH}/rigs/standard/rig.game_engine.json'))
    def bout(b): return P[I[b['cube_name']]].mean(0) if b['strategy']=='CUBE' else P[b['vertex_indices']].mean(0) if b['strategy']=='MEAN' else P[b['vertex_index']]
    B={n:[bout(b['head']),bout(b['tail']),b['parent']] for n,b in R.items()}; W=np.zeros((len(P),len(B))); N=list(B)
    for n,l in json.load(open(f'{MH}/rigs/standard/weights.game_engine.json'))['weights'].items():
        for i,w in l: W[i,N.index(n)]=w
    W/=np.maximum(W.sum(1,keepdims=True),1e-9); return dict(P=P,F=F,I=I,B=B,W=W,N=N)
def grossir(A,os_,k,centre=None):
    """grossit une partie (tête, main) autour de son articulation : à quarante pixels, une main vraie disparaît"""
    N=A['N']; B=A['B']; fam=[n for n in N if n==os_ or _descend(B,n,os_)]; w=A['W'][:,[N.index(n) for n in fam]].sum(1); c=np.array(B[os_][0]) if centre is None else centre
    A['P']+=(A['P']-c)*(k-1)*w[:,None]
    for n in fam:
        for j in(0,1):
            if not(n==os_ and j==0): B[n][j]=c+(B[n][j]-c)*k
def _descend(B,n,a):
    while B[n][2]:
        n=B[n][2]
        if n==a: return True
    return False
def ordre(B):
    L=[]
    def f(n):
        if n in L: return
        if B[n][2]: f(B[n][2])
        L.append(n)
    for n in B: f(n)
    return L
def squelette(A):
    B=A['B']; ad=bpy.data.armatures.new('squelette'); arm=bpy.data.objects.new('squelette',ad); bpy.context.scene.collection.objects.link(arm); bpy.context.view_layer.objects.active=arm; bpy.ops.object.mode_set(mode='EDIT')
    for n in ordre(B): b=ad.edit_bones.new(n); b.head,b.tail=V(B[n][0]),V(B[n][1]); b.parent=ad.edit_bones[B[n][2]] if B[n][2] else None
    bpy.ops.object.mode_set(mode='OBJECT'); A['arm']=arm; return arm
def peau(A,nom,garde,mat,decolle=0,sub=1,epais=0,coupes=(),lisse=0,forme=None,groupes=('body',)):
    """un vêtement (ou la peau) : les faces de ces groupes dont garde(centres, poids par os) est vrai, décollées de `decolle`
    mètres (nombre ou fonction des points), coupées par les plans `coupes` (point, normale : on garde le côté de la normale)"""
    P,W,N=A['P'],A['W'],A['N']; F=[f for g,f in A['F'] if g in groupes]; C=np.array([P[list(f)].mean(0) for f in F]); Wf=np.array([W[list(f)].mean(0) for f in F]); D={n:Wf[:,i] for i,n in enumerate(N)}
    k=garde(C,D); F=[f for f,o in zip(F,k) if o]; use=sorted({i for f in F for i in f}); ix={i:j for j,i in enumerate(use)}; Q=P[use]; Wq=W[use]
    me=bpy.data.meshes.new(nom); me.from_pydata(Q.tolist(),[],[tuple(ix[i] for i in f) for f in F]); o=bpy.data.objects.new(nom,me); bpy.context.scene.collection.objects.link(o)
    for j,n in enumerate(N):
        q=np.nonzero(Wq[:,j]>.004)[0]
        if len(q):
            g=o.vertex_groups.new(name=n)
            for i in q: g.add([int(i)],float(Wq[i,j]),'REPLACE')
    if 'vis' in A and tuple(groupes)==('body',): __import__('visages').attributs(me,A,use)   # une tête peinte d'après une image (visages.py)
    bm=bmesh.new(); bm.from_mesh(me); bm.normal_update()
    if lisse: [bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if not v.is_boundary],factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True) for _ in range(lisse)]; bm.normal_update()
    d=decolle(np.array([v.co for v in bm.verts])) if callable(decolle) else np.full(len(bm.verts),decolle)
    for v,e in zip(bm.verts,[v.normal*float(x) for v,x in zip(bm.verts,d)]): v.co+=e
    for q in coupes:   # (point, normale[, zone]) ; zone(centre) : où passe le ciseau
        c,n=q[:2]; bm.verts.index_update(); bm.edges.index_update(); rg=lambda x:x.index; f=[f for f in bm.faces if len(q)<3 or q[2](f.calc_center_median())]; e=sorted({e for x in f for e in x.edges},key=rg); v=sorted({v for x in f for v in x.verts},key=rg)   # toujours dans le même ordre : la couture retrouve ses pièces d'un calcul à l'autre
        r=bmesh.ops.bisect_plane(bm,geom=v+e+f,plane_co=V(c),plane_no=V(n),dist=1e-5); n=V(n); c=V(c)
        bmesh.ops.delete(bm,geom=[x for x in bm.faces if (len(q)<3 or q[2](x.calc_center_median())) and (x.calc_center_median()-c).dot(n)<0],context='FACES')
    if forme:
        for v in bm.verts: v.co=V(forme(np.array(v.co)))
    bm.to_mesh(me); bm.free(); habille(o,A['arm'],mat,sub,epais); return o
def habille(o,arm,mat,sub=1,epais=0):
    """coud l'objet au squelette ; ses matières restent accrochées à la pose de repos (attribut « repos »)"""
    me=o.data; me.materials.clear(); me.materials.append(mat); [setattr(p,'use_smooth',True) for p in me.polygons]; a=me.attributes.new('repos','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.array([v.co for v in me.vertices],dtype='f4').ravel())
    md=o.modifiers.new('os','ARMATURE'); md.object=arm; md.use_deform_preserve_volume=True
    if epais: m=o.modifiers.new('ep','SOLIDIFY'); m.thickness=epais; m.offset=-1
    if sub: m=o.modifiers.new('sub','SUBSURF'); m.levels=m.render_levels=sub
    return o
def lie(o,arm,os_,mat=None):
    """objet rigide, posé en repère du monde (pose de repos), qui suit un os"""
    if mat: o.data.materials.clear(); o.data.materials.append(mat)
    if o.type=='CURVE': from tenues import maille; o=maille(o)      # une courbe n'aurait suivi aucun os : elle devient un maillage
    mw=o.matrix_world.copy()
    if o.type=='MESH': o.data.transform(mw); o.matrix_world=M.Identity(4); g=o.vertex_groups.new(name=os_); g.add(range(len(o.data.vertices)),1,'REPLACE'); a=o.data.attributes.new('repos','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.array([v.co for v in o.data.vertices],dtype='f4').ravel()); m=o.modifiers.new('os','ARMATURE'); m.object=arm
    return o
