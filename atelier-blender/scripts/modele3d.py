# modele3d.py : une troupe en vrai modèle 3D, dessiné en direct par le téléphone (le personnage qu'on fait tourner et qu'on regarde de près).
#   modele3d.py <nom> <dossier> ; TEX=4096 (côté des images) FILS=3 ECH=4 (rayons par point pour les couleurs) POILS=60000 (poils de fourrure au plus)
# Donne : <nom>.json (facettes, poils), <nom>-couleur.png, <nom>-relief.png (normales, dans le repère du modèle : il ne bouge pas), <nom>-matiere.png (rouge : creux, vert : rugosité, bleu : métal).
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); os.environ.setdefault('FINESSE','1')
from tournette import *
import json,time,base64
LEGER={'peau':40000,'manches':10000,'braies':6000,'jupe':10000}      # les étoffes souples et la peau, très serrées : allégées à tant de triangles, leur relief passe dans l'image
DENSITE={'socle':.45,'oeil':5.,'peau':1.3}; VISAGE=2.6                 # (finesse d'image, par pièce ; le visage, autour des yeux, en demande bien plus)
t0=time.time(); dit=lambda *a:print('M3D',round(time.time()-t0),*a,flush=True)
def geler(o,dg):
    """la pièce telle qu'elle est posée : maillage à part, au repère du monde"""
    me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); me.transform(o.matrix_world); n=bpy.data.objects.new(o.name,me); bpy.context.scene.collection.objects.link(n); n.data.materials.clear() if False else None
    for i,s in enumerate(o.material_slots): 
        if i<len(me.materials): me.materials[i]=s.material
    return n
def seul(*O):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in O]; bpy.context.view_layer.objects.active=O[-1]
def tris(o): return sum(len(p.vertices)-2 for p in o.data.polygons)
def brins(o,dg,M_=4):
    """les brins d'une fourrure (ou d'une barbe) : leurs points, leur teinte"""
    if o.type=='MESH':
        me=o.evaluated_get(dg).to_mesh(); q=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',q); te=np.empty(len(me.vertices),'f4'); me.attributes['teinte'].data.foreach_get('value',te); q=q.reshape(-1,6,3,3).mean(2); te=te.reshape(-1,6,3)[:,:,0]; o.evaluated_get(dg).to_mesh_clear()
    else:
        c=o.evaluated_get(dg).data; n=len(c.points); p=np.empty(n*3,'f4'); c.position_data.foreach_get('vector',p); p=p.reshape(-1,3); de=np.array([x.first_point_index for x in c.curves]); nb=np.array([x.points_length for x in c.curves]); te=np.full(n,.5,'f4')
        if 'teinte' in c.attributes:
            a=c.attributes['teinte']; te=np.empty(len(a.data),'f4'); a.data.foreach_get('value',te); te=te if a.domain=='POINT' else np.repeat(te,nb)
        u=np.linspace(0,1,6)[None,:]*(nb-1)[:,None]; i=np.minimum(u.astype(int),nb[:,None]-2); f=(u-i)[...,None]; q=p[de[:,None]+i]*(1-f)+p[de[:,None]+i+1]*f; te=te[de[:,None]+i]*(1-f[...,0])+te[de[:,None]+i+1]*f[...,0]
    W=np.array(o.matrix_world); q=q@W[:3,:3].T+W[:3,3]; u=np.linspace(0,5,M_); i=np.minimum(u.astype(int),4); f=(u-i)[None,:,None]; return q[:,i]*(1-f)+q[:,i+1]*f,te
def rampe(m,R,q):
    """la couleur d'un brin selon sa teinte ; une fourrure mêle, par touffes, le gris et le brun"""
    r=[n for n in m.node_tree.nodes if n.type=='VALTORGB']; b=m.node_tree.nodes.get('Principled BSDF'); T=[n for n in r if n.inputs[0].links and n.inputs[0].links[0].from_node.type=='ATTRIBUTE']; x=np.linspace(0,1,65)
    if not T: return lambda t:np.tile(np.array(b.inputs['Base Color'].default_value)[:3],t.shape+(1,))
    C=[np.array([n.color_ramp.evaluate(float(v))[:3] for v in x]) for n in T]; lu=lambda c,t:np.stack([np.interp(t,x,c[:,i]) for i in range(3)],-1)
    if len(T)<2: return lambda t:lu(C[0],t)
    C.sort(key=lambda c:c[32,2]/c[32,0],reverse=True); from mathutils import noise; k=np.clip((np.array([noise.noise(V(v)*6) for v in q[:,0].tolist()])*.5+.5-.40)/.26,0,1)*.55; return lambda t:lu(C[0],t)*(1-k[:,None,None])+lu(C[1],t)*k[:,None,None]
def sorties(M_):
    """chaque matière saura montrer sa couleur nue, ou (rugosité, métal), au lieu de son éclat : c'est ce qu'on cuit"""
    S_={}
    for m in M_:
        t=m.node_tree; p=next((n for n in t.nodes if n.type=='BSDF_PRINCIPLED'),None); s=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output); e1,e2=t.nodes.new('ShaderNodeEmission'),t.nodes.new('ShaderNodeEmission'); cc=t.nodes.new('ShaderNodeCombineColor'); L(t,cc.outputs[0],e2.inputs[0])
        def relie(e,v): L(t,e.links[0].from_socket,v) if e.links else setattr(v,'default_value',e.default_value)
        relie(p.inputs['Base Color'],e1.inputs[0]); relie(p.inputs['Roughness'],cc.inputs[1]); relie(p.inputs['Metallic'],cc.inputs[2]); d1,d2=t.nodes.new('ShaderNodeBsdfDiffuse'),t.nodes.new('ShaderNodeBsdfDiffuse')      # (du plâtre : d1 garde le relief, d2 rien — l'ombre des creux n'a que faire des couleurs, qui coûtent cher)
        if p.inputs['Normal'].links: L(t,p.inputs['Normal'].links[0].from_socket,d1.inputs['Normal'])
        e1.inputs[1].default_value=1.45 if m.name.startswith('oeil') else 1.      # (au fond de l'orbite, l'œil garde son éclat)
        S_[m.name]=(t,s,d1.outputs[0],e1.outputs[0],e2.outputs[0],d2.outputs[0])
    def montre(q): [L(t,x[q],s.inputs[0]) for t,s,*x in S_.values()]
    return montre
def image(nom,c,donnees):
    im=bpy.data.images.new(nom,c,c,alpha=True,float_buffer=False); im.colorspace_settings.name='Non-Color' if donnees else 'sRGB'; return im
def cible(M_,im):
    for m in M_: t=m.node_tree; n=t.nodes.get('cible') or t.nodes.new('ShaderNodeTexImage'); n.name='cible'; n.image=im; [setattr(x,'select',False) for x in t.nodes]; n.select=True; t.nodes.active=n
def attr(me,n,g,d,v,champ='value'): (me.attributes.get(n) or me.attributes.new(n,g,d)).data.foreach_set(champ,v)
if __name__=='__main__':
    nom,ou=sys.argv[1:3]; TEX=int(os.environ.get('TEX','4096')); FILS=int(os.environ.get('FILS','3')); ECH=int(os.environ.get('ECH','4')); os.makedirs(ou,exist_ok=True)
    pb=f'{ou}/pose.blend'      # (la troupe montée et posée, gardée d'un essai à l'autre)
    if os.path.exists(pb): bpy.ops.wm.open_mainfile(filepath=pb)
    else:
        X,A,C,O,T_=monte(nom); arm=A['arm']; p,D,ph=pose(nom,C,T_); p.setdefault('montre',()); G.applique(arm,C,D,ph); tient(O,C,p,D,ph); mains_fines(A,nom); socle(nom); bpy.context.view_layer.update(); bpy.ops.wm.save_as_mainfile(filepath=pb)
    sc=bpy.context.scene; dg=bpy.context.evaluated_depsgraph_get(); dit('posé')
    vus=[o for o in sc.objects if not o.hide_render and o.type in('MESH','CURVES')]; poil=[o for o in vus if o.type=='CURVES' or o.data.name.startswith('poils')]; corps=[o for o in vus if o not in poil]
    # --- les poils
    R=np.random.default_rng(4); Q=[]; K=[]; N_=[]; E_=[]; fourrure=[o for o in poil if o.type=='MESH']; tot=0; lots=[(o,*brins(o,dg)) for o in poil]; nf=sum(len(q) for o,q,_ in lots if o.type=='MESH'); part=min(1,float(os.environ.get('POILS','60000'))/max(1,nf))
    for o,q,te in lots:
        gros=o.type=='MESH'; k=R.random(len(q))<part if gros else np.ones(len(q),bool); q=q[k]; te=te[k]; c=rampe(o.data.materials[0],R,q)(np.clip(te,0,1)); Q.append(q); K.append(np.stack([c[:,:2].mean(1),c[:,4:].mean(1)],1)); E_.append(np.full(len(q),(.78e-3/math.sqrt(part) if gros else .50e-3))); dit('brins',o.name,len(k),'->',len(q))
    H=[geler(o,dg) for o in corps]
    for o in vus: o.hide_render=True; o.hide_set(True)
    # --- la version légère : même pièces, les plus serrées réduites
    Lg=[]; Ha=[]; ye=[np.array([v.co[:] for v in o.data.vertices]).mean(0) for o in H if o.name.startswith('oeil')]; yeux=np.mean(ye,0) if ye else None
    for o in H:
        b=o.name.split('.')[0]; n=tris(o); l=o.copy(); l.data=o.data.copy(); sc.collection.objects.link(l); but=LEGER.get(b); a=bool(but and n>but*1.3)
        if a: m=l.modifiers.new('d','DECIMATE'); m.ratio=but/n; seul(l); bpy.ops.object.modifier_apply(modifier='d'); Ha.append((o,b))
        attr(l.data,'piece','INT','FACE',np.full(len(l.data.polygons),len(Ha) if a else 0,np.int32)); fi=np.full(len(l.data.polygons),DENSITE.get(b,1.),'f4')
        if b=='peau' and yeux is not None: ce=np.empty(len(fi)*3,'f4'); l.data.polygons.foreach_get('center',ce); d_=np.linalg.norm(ce.reshape(-1,3)-yeux,axis=1); fi=np.maximum(fi,VISAGE-(VISAGE-fi)*np.clip((d_-.13)/.05,0,1))
        attr(l.data,'finesse','FLOAT','FACE',fi); Lg.append(l)
        for q in [u for u in l.data.uv_layers]: l.data.uv_layers.remove(q)
    seul(*Lg); bpy.ops.object.join(); B=bpy.context.view_layer.objects.active; B.name='modele'; dit('réuni',tris(B),'triangles, allégées',[b for _,b in Ha])
    # --- ce que personne ne verra (le corps sous l'étoffe, l'envers des sangles) s'en va : c'est de la place pour le reste
    for o in H: o.hide_render=True; o.hide_set(True)
    sc.render.engine='CYCLES'; sur_carte(sc); sc.render.threads_mode='FIXED'; sc.render.threads=FILS; cy=sc.cycles; cy.use_denoising=False; cy.max_bounces=2; sc.render.bake.margin=0; w=bpy.data.worlds.new('m'); sc.world=w; w.light_settings.distance=3.
    montre=sorties({m for o in [B]+H for m in o.data.materials if m}); montre(3); cy.samples=32; nf_=len(B.data.polygons); de=np.empty(nf_,np.int32); B.data.polygons.foreach_get('loop_start',de)
    def jour():
        ca=B.data.color_attributes.new('jour','FLOAT_COLOR','CORNER'); B.data.color_attributes.active_color=ca; seul(B); bpy.ops.object.bake(type='AO',target='VERTEX_COLORS'); j=np.empty(len(B.data.loops)*4,'f4'); ca=B.data.color_attributes['jour']; ca.data.foreach_get('color',j); B.data.color_attributes.remove(ca); return np.maximum.reduceat(j.reshape(-1,4)[:,0],de)
    # (une coque tournée du mauvais côté ne voit que son propre dedans : on compare les deux sens, morceau par morceau, et on garde celui qui voit le jour)
    j1=jour(); B.data.flip_normals(); j2=jour(); B.data.flip_normals(); from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    ar=np.empty(len(B.data.edges)*2,np.int32); B.data.edges.foreach_get('vertices',ar); ar=ar.reshape(-1,2); nv=len(B.data.vertices); _,mo=connected_components(coo_matrix((np.ones(len(ar)),(ar[:,0],ar[:,1])),shape=(nv,nv)),directed=False); vl=np.empty(len(B.data.loops),np.int32); B.data.loops.foreach_get('vertex_index',vl); mo=mo[vl[de]]; ai=np.empty(nf_,'f4'); B.data.polygons.foreach_get('area',ai)
    env=(np.bincount(mo,j2*ai)>np.bincount(mo,j1*ai)*1.15)[mo]; mx=np.maximum(j1,j2)
    # (une longue facette dont les coins se cachent dans une autre pièce — un manche entre deux viroles — se voit pourtant en son milieu : on y regarde)
    from mathutils.bvhtree import BVHTree; sb=BVHTree.FromObject(B,bpy.context.evaluated_depsgraph_get()); Vb,Pb=B.data.vertices,B.data.polygons; R2=np.random.default_rng(2); rayons=R2.normal(0,1,(40,3)); rayons/=np.linalg.norm(rayons,axis=1,keepdims=True); gagne=0
    for i in np.nonzero(mx<.004)[0].tolist():
        c=[Vb[k].co for k in Pb[i].vertices]; L_=max((c[k]-c[k-1]).length for k in range(len(c)))
        if L_<.012: continue
        ce=Pb[i].center; vu=False
        for q in [ce]+[ce.lerp((c[k]+c[k-1])/2,.7) for k in range(len(c))]:
            for d in rayons.tolist():
                d=V(d)
                if sb.ray_cast(q+d*2e-4,d,3.)[0] is None: vu=True; break
            if vu: break
        if vu: mx[i]=1; gagne+=1
    dit('regagnées',gagne); bm=bmesh.new(); bm.from_mesh(B.data); bm.faces.ensure_lookup_table(); [bm.faces[i].normal_flip() for i in np.nonzero(env)[0]]; bmesh.ops.delete(bm,geom=[bm.faces[i] for i in np.nonzero(mx<.004)[0]],context='FACES'); bm.to_mesh(B.data); bm.free(); dit('visible',tris(B),'triangles, cachées',int((mx<.004).sum()),'retournées',int(env.sum()))
    # --- le patron
    B.data.uv_layers.new(name='plan'); B.data.uv_layers.active=B.data.uv_layers['plan']; seul(B); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(72),island_margin=0,area_weight=0,scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    n=len(B.data.loops); uv=np.empty(n*2,'f4'); B.data.uv_layers['plan'].uv.foreach_get('vector',uv); fi=np.empty(len(B.data.polygons),'f4'); B.data.attributes['finesse'].data.foreach_get('value',fi); nb=np.empty(len(B.data.polygons),np.int32); B.data.polygons.foreach_get('loop_total',nb); uv=(uv.reshape(-1,2)*np.repeat(fi,nb)[:,None]).ravel(); B.data.uv_layers['plan'].uv.foreach_set('vector',uv)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True,scale=True,margin_method='ADD',margin=1.5/TEX,shape_method='CONVEX'); bpy.ops.object.mode_set(mode='OBJECT'); B.data.uv_layers['plan'].uv.foreach_get('vector',uv); dit('patron',float(uv.min()),float(uv.max()))
    # --- la cuisson : d'abord les pièces gardées telles quelles, sur elles-mêmes ; puis les allégées, d'après leur grand modèle
    pi_=np.empty(len(B.data.polygons),np.int32); B.data.attributes['piece'].data.foreach_get('value',pi_); parts=[]
    for i in range(len(Ha)+1):
        o=B.copy(); o.data=B.data.copy(); sc.collection.objects.link(o); bm=bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.faces[k] for k in np.nonzero(pi_!=i)[0]],context='FACES'); bm.to_mesh(o.data); bm.free(); parts.append(o)
    M_={m for o in parts+H for m in o.data.materials if m}; bk=sc.render.bake; bk.margin_type='EXTEND'; bk.normal_space='OBJECT'; bk.cage_extrusion=.004; bk.max_ray_distance=.012; B.hide_render=True; ims={}
    for passe,q,ech,donnees in(('couleur',1,ECH,False),('matiere',2,2,True),('relief',0,3,True),('creux',3,64,True)):
        c=TEX if passe in('couleur','relief') else TEX//2; im=ims[passe]=image(passe,c,donnees); cible(M_,im); montre(q); cy.samples=ech; bk.margin=0; genre={'couleur':'EMIT','matiere':'EMIT','relief':'NORMAL','creux':'AO'}[passe]
        for i,o in enumerate(parts):
            if not len(o.data.polygons): continue
            h=Ha[i-1][0] if i else None
            for x in parts+H: x.hide_render=True; x.hide_set(True)
            if passe=='creux': [setattr(x,'hide_render',False) for x in parts]; h=None      # (l'ombre des creux : toutes les pièces se font de l'ombre)
            for x in(o,h):
                if x: x.hide_set(False); x.hide_render=False
            seul(*([h,o] if h else [o])); bpy.ops.object.bake(type=genre,use_clear=(i==0),use_selected_to_active=bool(h),margin=0)
        dit('cuit',passe)
    # (le bord de chaque morceau du patron déborde sur le vide, jamais sur le voisin)
    from scipy.ndimage import distance_transform_edt as loin
    def lu(im):
        a=np.empty(im.size[0]*im.size[1]*4,'f4'); im.pixels.foreach_get(a); a=a.reshape(im.size[1],im.size[0],4)[::-1]; vide=a[...,3]<.5; dit(im.name,'rempli à',round(float(1-vide.mean()),3)); d,ij=loin(vide,return_indices=True); return np.where((d<=9)[...,None],a[ij[0],ij[1],:3],a[~vide][:,:3].mean(0))
    from PIL import Image; enr=lambda a,f:Image.fromarray((np.clip(a,0,1)*255+.5).astype('u1')).save(f'{ou}/{nom}-{f}.png'); enr(lu(ims['couleur']),'couleur'); enr(lu(ims['relief']),'relief'); ma=lu(ims['matiere']).copy(); ma[...,0]=lu(ims['creux'])[...,0]; enr(ma,'matiere')
    # --- le fichier : sommets sur 16 bits, facettes, poils
    me=B.data; me.calc_loop_triangles(); T=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('loops',T); vi=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',vi); P=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',P); P=P.reshape(-1,3); me.uv_layers['plan'].uv.foreach_get('vector',uv); u=np.clip(uv.reshape(-1,2),0,1)
    Q=np.concatenate(Q) if Q else np.zeros((0,4,3)); K=np.concatenate(K) if K else np.zeros((0,2,3)); E_=np.concatenate(E_) if E_ else np.zeros(0); tout=np.concatenate([P,Q.reshape(-1,3)]); lo=tout.min(0); ec=float((tout.max(0)-lo).max()); q16=lambda a:np.clip((a-lo)/ec*65535+.5,0,65535).astype('<u2')
    cle=np.concatenate([q16(P)[vi],(u*65535+.5).astype('<u2')],1); un,inv=np.unique(cle,axis=0,return_inverse=True); I=inv.ravel()[T]; pr=np.full(len(un),-1,np.int64); vu,ix=np.unique(I,return_index=True); od=vu[np.argsort(ix)]; pr[od]=np.arange(len(od)); I=pr[I]; un=un[od]
    # (la peau du dessous, là où pousse le poil : son dehors éclaire le poil)
    from mathutils.bvhtree import BVHTree
    b_=BVHTree.FromObject(B,bpy.context.evaluated_depsgraph_get()); nr=np.array([(b_.find_nearest(V(x))[1] or V((0,0,1)))[:] for x in Q[:,0].tolist()]) if len(Q) else np.zeros((0,3)); b64=lambda a:base64.b64encode(a.tobytes()).decode()
    d=dict(nom=nom,bas=lo.tolist(),cote=ec,sommets=len(un),triangles=len(I)//3,brins=len(Q),v=b64(un.astype('<u2')),i=b64(I.astype('<u4')),bp=b64(q16(Q.reshape(-1,3))),bn=b64((np.clip(nr,-1,1)*127).astype('i1')),bc=b64((np.clip(np.where(K<=.0031308,K*12.92,1.055*np.maximum(K,1e-9)**(1/2.4)-.055),0,1)*255+.5).astype('u1')),be=b64((E_/2e-5).clip(0,255).astype('u1')))
    json.dump(d,open(f'{ou}/{nom}.json','w'),separators=(',',':')); dit('FINI',len(un),'sommets',len(I)//3,'triangles',len(Q),'brins',os.path.getsize(f'{ou}/{nom}.json')//1024,'Ko')
