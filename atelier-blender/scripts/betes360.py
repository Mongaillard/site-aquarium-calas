# betes360.py <cerf|biche|cochon> : la bête en vraie 3D pour la vue à 360° du jeu. La même que betes.py en peu de facettes, sa lumière
# cuite dans une image (d'en haut, de partout : le côté du soleil se calcule en direct), et son squelette : pour chaque image de
# chaque geste, où va chacun de ses os. C'est le téléphone qui la bouge (js/vue360.js, `Bete`).
#   -> jeu/assets/vue360/<nom>.bin (la forme), <nom>-gestes.bin (les os), <nom>.webp, et le registre modeles.json
import sys,os,json,zlib; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import betes as BT; BT.LEGER=True
from betes import *; import betes_gestes as BG; from couleurs import vif; from PIL import Image
NOM=sys.argv[1]; TEX=int(os.environ.get('TEX','1024')); D=os.environ.get('DOSSIER') or f'{ICI}/../jeu/assets/vue360'; FIL=2 if NOM=='cochon' else 1; BANDE=.88   # à droite, les mèches
if __name__=='__main__':
    vide(); HAUT=[]
    if os.environ.get('PELAGE','1')=='1':   # le vrai pelage, brin à brin : il ne part pas dans le téléphone, mais son image oui
        BT.LEGER=False; G0=bete(NOM); BT.LEGER=True; [setattr(m,'show_viewport',False) for o in G0['O'] for m in o.modifiers if m.type in('ARMATURE','CORRECTIVE_SMOOTH')]; so=G0['soies']; so.pose(); dg=bpy.context.evaluated_depsgraph_get()
        for o in G0['O']:
            if o is so.ob: continue
            me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); q=bpy.data.objects.new('haut',me); bpy.context.scene.collection.objects.link(q); q.matrix_world=o.matrix_world.copy(); HAUT.append(q)
            if o.name.startswith('bois'): import bmesh; b_=bmesh.new(); b_.from_mesh(me); bmesh.ops.recalc_face_normals(b_,faces=b_.faces); b_.to_mesh(me); b_.free()   # (retournés, ils seraient noirs)
        HAUT.append(so.rubans(.0013)); [bpy.data.objects.remove(o) for o in G0['O']]; bpy.data.objects.remove(G0['arm'])
    H=bete(NOM); arm=H['arm']; sc=bpy.context.scene; dg=bpy.context.evaluated_depsgraph_get(); os_=[b.name for b in arm.data.bones]; P=[]
    pose_bete(H,BG.pose(NOM,'debout',0)); bpy.context.view_layer.update()
    for o in H['O']:
        [setattr(m,'show_viewport',False) for m in o.modifiers if m.type in('ARMATURE','CORRECTIVE_SMOOTH')]
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
    for o in H['O']:
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); q=bpy.data.objects.new('p',me); sc.collection.objects.link(q); q.matrix_world=o.matrix_world.copy(); [q.vertex_groups.new(name=g.name) for g in o.vertex_groups if g.name not in q.vertex_groups]; [me.uv_layers.remove(u) for u in list(me.uv_layers)]; q['meches']=o.get('meches',0); P.append(q)
        if o.get('meches'):   # les mèches (trois points, trois faces) se partagent quelques bandes, à droite de l'image
            u=me.uv_layers.new(name='uv'); RANG=sum(q['meches'] for q in P)-1; assert RANG<8
            for p in me.polygons:
                js=[me.loops[k].vertex_index%3 for k in p.loop_indices]; w=0 in js and 2 in js
                for k,j in zip(p.loop_indices,js): v_=me.loops[k].vertex_index; c=RANG*8+(v_//9)%8; u.data[k].uv=(BANDE+(1-BANDE)*(c%8+.12+.76*(3 if w and j==0 else j)/3)/8,(c//8+.06+.88*((v_//3)%3)/2)/8)
    for o in H['O']: bpy.data.objects.remove(o)
    def joint_(L):
        bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in L]; bpy.context.view_layer.objects.active=L[0]; bpy.ops.object.join(); return bpy.context.view_layer.objects.active
    def en_edition(*f):
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); [g() for g in f]; bpy.ops.object.mode_set(mode='OBJECT')
    PEAU=[q for q in P if not q['meches']]; C_=joint_([q for q in P if q['meches']]); B=joint_(PEAU); me=B.data; me.uv_layers.new(name='uv')
    [(bpy.ops.object.select_all(action='DESELECT'),q.select_set(True),setattr(bpy.context.view_layer.objects,'active',q),bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)) for q in(C_,B)]
    en_edition(lambda:bpy.ops.mesh.normals_make_consistent(inside=False),bpy.ops.mesh.quads_convert_to_tris,lambda:bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.002,area_weight=0,correct_aspect=False,scale_to_bounds=False),bpy.ops.uv.average_islands_scale,lambda:bpy.ops.uv.pack_islands(rotate=True,margin_method='FRACTION',margin=.002,shape_method='AABB'))
    for l_ in me.uv_layers['uv'].data: l_.uv[0]*=BANDE-.01
    # la lumière : un ciel large, d'aplomb ; elle vaut quel que soit le côté où la bête se tourne
    sc=eclaire(int(os.environ.get('ECH','2' if HAUT else '48')),FIL,True); so=bpy.data.objects['soleil']; so.rotation_euler=(0,0,0); so.data.angle=2.2; so.data.energy=3.0; sc.world.node_tree.nodes['Background'].inputs[1].default_value=.95
    GR=4 if HAUT else 1; im=bpy.data.images.new('cuit',TEX*GR,TEX*GR,alpha=True,float_buffer=True); im.colorspace_settings.name='Linear Rec.709'
    for m in {x for q in(B,C_) for x in q.data.materials if x}: t=m.node_tree; n=t.nodes.new('ShaderNodeTexImage'); n.image=im; [setattr(q,'select',False) for q in t.nodes]; n.select=True; t.nodes.active=n
    objet('presol',[(-30,-30,-.01),(30,-30,-.01),(30,30,-.01),(-30,30,-.01)],[(0,1,2,3)],m_uni('pre',(.105,.105,.055),.95),False)
    def cuit(q,**k):
        bpy.ops.object.select_all(action='DESELECT'); q.select_set(True); bpy.context.view_layer.objects.active=q; bpy.ops.object.bake(margin=4,margin_type='EXTEND',**k)
    sc.cycles.max_bounces=4; sc.render.bake.view_from='ABOVE_SURFACE'
    if HAUT:
        C_.hide_render=True; [setattr(B,'visible_'+x,False) for x in('diffuse','glossy','transmission','shadow','camera')]; bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in HAUT+[B]]; bpy.context.view_layer.objects.active=B
        bpy.ops.object.bake(type='COMBINED',use_clear=True,margin=4*GR,margin_type='EXTEND',use_selected_to_active=True,cage_extrusion=.034,max_ray_distance=.085); [bpy.data.objects.remove(q) for q in HAUT]
    else: C_.hide_render=True; cuit(B,type='COMBINED',use_clear=True)                                                            # la peau, sans l'ombre de ses propres poils
    C_.hide_render=False; B.hide_render=True; cuit(C_,type='DIFFUSE',pass_filter={'COLOR'},use_clear=False)                # les mèches : leur couleur seule
    px=np.empty((TEX*GR)**2*4,np.float32); im.pixels.foreach_get(px); px=px.reshape(TEX*GR,TEX*GR,4)
    if GR>1:   # photographié en grand (un seul rayon par point), puis réduit
        px=np.minimum(px,1.4).reshape(TEX,GR,TEX,GR,4); a_=px[...,3:]; c_=(px[...,:3]*a_).sum((1,3))/np.maximum(a_.sum((1,3)),1e-6); px=np.concatenate([c_,(a_.max((1,3))>0).astype(np.float32)],2); im=bpy.data.images.new('reduit',TEX,TEX,alpha=True,float_buffer=True); im.colorspace_settings.name='Linear Rec.709'
    px[:,int(BANDE*TEX-3):,:3]*=.80; im.pixels.foreach_set(px.ravel())
    tmp=f'{ICI}/sortie/maquettes/bete-{NOM}.png'; os.makedirs(os.path.dirname(tmp),exist_ok=True); im.save_render(tmp,scene=sc)   # développée comme les autres images du jeu
    B.hide_render=False; B=joint_([B,C_]); me=B.data; en_edition(bpy.ops.mesh.quads_convert_to_tris)
    # hors des morceaux, la couleur du plus proche : rien de noir ne bave sur les bords
    from skimage.draw import polygon; from scipy.ndimage import distance_transform_edt as edt
    uv=np.empty(len(me.loops)*2,np.float32); me.uv_layers['uv'].data.foreach_get('uv',uv); Q=uv.reshape(-1,3,2); plein=np.zeros((TEX,TEX),bool)
    for q in Q: r_,c_=polygon((1-q[:,1])*TEX-.5,q[:,0]*TEX-.5,(TEX,TEX)); plein[r_,c_]=True
    a=np.array(Image.open(tmp).convert('RGB')); a=(vif(np.clip(a/255,0,1).reshape(-1,3),'troupe').reshape(a.shape)*255).round().clip(0,255).astype(np.uint8); os.makedirs(D,exist_ok=True)
    j=edt(~plein,return_distances=False,return_indices=True); Image.fromarray(a[tuple(j)]).save(f'{D}/{NOM}.webp',quality=86,method=6)
    # la forme : places, points de l'image, et pour chaque sommet ses quatre os et le côté où il regarde
    n=len(me.vertices); v=np.empty(n*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); no=np.empty(n*3,np.float32); me.vertices.foreach_get('normal',no); no=no.reshape(-1,3); l=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',l); uv=np.empty(len(me.loops)*2,np.float32); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2); uv[:,1]=1-uv[:,1]; W=np.zeros((n,len(os_))); gi=[os_.index(g.name) for g in B.vertex_groups]
    for i,s in enumerate(me.vertices):
        for g in s.groups: W[i,gi[g.group]]+=g.weight
    sert=[k for k in range(len(os_)) if W[:,k].max()>.01]; W=W[:,sert]; noms=[os_[k] for k in sert]; ix=np.argsort(-W,axis=1)[:,:4]; w=np.take_along_axis(W,ix,1); assert w[:,0].min()>.05,'un sommet sans os'; w=np.round(w/w.sum(1,keepdims=True)*255).astype(int); w[:,0]+=255-w.sum(1)
    C=np.array([[1,0,0],[0,0,1],[0,-1,0]],float); v=v@C.T; no=np.round(no@C.T*127).astype(int); lo,hi=v.min(0),v.max(0); q=np.round((v-lo)/(hi-lo)*8191).astype(int); u=np.round(np.clip(uv,0,1)*4095).astype(int); cle=np.concatenate([q[l],u,ix[l],w[l],no[l]],1); k,inv=np.unique(cle,axis=0,return_inverse=True); inv=inv.reshape(-1,3); inv=inv[(inv[:,0]!=inv[:,1])&(inv[:,1]!=inv[:,2])&(inv[:,0]!=inv[:,2])]
    vus,prem=np.unique(inv.reshape(-1),return_index=True); vus=vus[np.argsort(prem)]; rang=np.empty(len(k),np.int64); rang[vus]=np.arange(len(vus)); k=k[vus]; inv=rang[inv]
    e=np.diff(k[:,:5],axis=0,prepend=0); e=np.where(e<0,-2*e-1,2*e).astype(np.uint32); t=inv.reshape(-1); haut=np.maximum.accumulate(np.concatenate([[0],t[:-1]+1])); r=(haut-t).astype(np.uint32); octets=lambda s_,n_: b''.join(((s_>>(8*x))&255).astype(np.uint8).tobytes() for x in range(n_))
    brut=b''.join(octets(e[:,c],2) for c in range(5))+octets(r,3)+b''.join((k[:,c]&255).astype(np.uint8).tobytes() for c in range(5,16)); open(f'{D}/{NOM}.bin','wb').write(zlib.compress(brut,9))
    # les gestes : pour chaque image et chaque os, douze nombres (trois lignes : rotation, puis place)
    cv=np.eye(4); cv[:3,:3]=C; G_=BG.GESTES[NOM]; L_=[]; clips={}; dep=0
    class CC_: pass
    c_=CC_(); c_.B=H['sq'].B
    for g,d in G_.items():
        clips[g]=[dep,d['n'],d['duree'],int(d.get('boucle',True)),round(d['foulee']*PXM,1) if 'foulee' in d else 0]; dep+=d['n']
        for i in range(d['n']):
            D_,ph=H['sq'].pose(BG.pose_image(NOM,g,i)); po=G.applique(arm,c_,D_,ph); L_.append([(cv@np.array(po[b]@arm.data.bones[b].matrix_local.inverted())@cv.T)[:3] for b in noms])
    L_=np.array(L_); tr=np.abs(L_[...,3]).max()*1.001; Z=L_.copy(); Z[...,3]/=tr; assert np.abs(Z).max()<=1.0001; Z=np.round(np.clip(Z,-1,1)*32767).astype(np.int16); Z=np.diff(Z.reshape(len(Z),-1).astype(np.int32),axis=0,prepend=0); Z=((Z+32768)%65536-32768); Z=np.where(Z<0,-2*Z-1,2*Z).astype(np.uint32).reshape(-1)
    open(f'{D}/{NOM}-gestes.bin','wb').write(zlib.compress(octets(Z,2),9))
    f=f'{D}/modeles.json'; J=json.load(open(f)); J[NOM]=dict(n=len(k),i=int(inv.size),min=[round(float(x),4) for x in lo],max=[round(float(x),4) for x in hi],image=NOM,troue=False,echelle=ECHELLE[NOM],os=len(noms),portee=round(float(tr),4),gestes=clips); J[NOM]['poids']=sum(os.path.getsize(f'{D}/{NOM}{s}') for s in('.bin','-gestes.bin','.webp')); json.dump(J,open(f,'w'))
    np.savez_compressed(f'{ICI}/sortie/maquettes/bete-{NOM}.npz',L=L_.astype('f4'),v=v,W=W.astype('f4'),l=l.reshape(-1,3)); print('FINI',NOM,len(k),'sommets',inv.size//3,'facettes',len(noms),'os',dep,'images',{s:os.path.getsize(f'{D}/{NOM}{s}')//1024 for s in('.bin','-gestes.bin','.webp')},'ko')
