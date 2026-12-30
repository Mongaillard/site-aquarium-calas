# studio.py : la caméra et la lumière communes à TOUTES les images du jeu
from pieces import *
from carte import sur_carte
ELEV=40*pi/180            # hauteur de la caméra au-dessus de l'horizon
PXM=25.65                 # pixels monde du jeu par mètre
X2=2*PXM                  # pixels d'image par mètre (images à 2 pixels par pixel monde)
SOLEIL=V((.50,-.06,-1))   # le soleil vient de la gauche : les ombres partent à droite, un peu vers nous
def eclaire(ech=64,fils=1,film=True):
    sc=bpy.context.scene; w=bpy.data.worlds.new('ciel'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(.50,.66,.95,1); bg.inputs[1].default_value=.80
    so=bpy.data.lights.new('soleil','SUN'); so.energy=4.8; so.angle=.03; so.color=(1,.87,.68); o=bpy.data.objects.new('soleil',so); sc.collection.objects.link(o); o.rotation_euler=SOLEIL.to_track_quat('-Z','Y').to_euler()
    sc.render.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.samples=ech; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.max_bounces=4; c.transparent_max_bounces=8; c.use_denoising=False; sc.render.threads_mode='FIXED'; sc.render.threads=fils; sc.render.film_transparent=film; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'
    sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=0; return sur_carte(sc)
def camera_jeu(sc,L,H,ax,ay,pxm=X2):
    """image de L x H pixels ; le point du sol (0,0,0) tombe au pixel (ax, ay) compté du haut à gauche"""
    d=V((0,-cos(ELEV),sin(ELEV))); haut_=V((0,sin(ELEV),cos(ELEV))); c=V((1,0,0))*((L/2-ax)/pxm)+haut_*((ay-H/2)/pxm)
    cd=bpy.data.cameras.new('cam'); cd.type='ORTHO'; cd.ortho_scale=max(L,H)/pxm; cd.clip_end=300; co=bpy.data.objects.new('cam',cd); sc.collection.objects.link(co); co.location=c+d*100; co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); sc.camera=co; sc.render.resolution_x=L; sc.render.resolution_y=H; sc.render.resolution_percentage=100; return co
def capteur(sc,t=14):
    o=objet('capteur',[(-t,-t,0),(t,-t,0),(t,t,0),(-t,t,0)],[(0,1,2,3)],m_uni('blanc',(.5,.5,.5)),False); o.is_shadow_catcher=True; return o
def couleur_de(mat): t=mat.node_tree; return t,t.nodes['Principled BSDF'],t.nodes['Principled BSDF'].inputs['Base Color'].links[0].from_socket
def eclat(mat,force=1.18):
    """brins minuscules : la clarté du sol éclairé, sans calcul d'ombre propre (vus par la tranche, ils seraient noirs)"""
    t,p,c=couleur_de(mat); e=t.nodes.new('ShaderNodeEmission'); e.inputs[1].default_value=force; L(t,mixc(t,1.0,c,(.90,1.0,.80),'MULTIPLY'),e.inputs[0]); L(t,e.outputs[0],[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0].inputs[0])
def translucide(mat,part=.45,gain=1.25,vert=(1.0,1.0,.72)):
    """la lumière traverse les feuilles : à contre-jour elles restent claires"""
    t,p,c=couleur_de(mat); tr=t.nodes.new('ShaderNodeBsdfTranslucent'); L(t,mixc(t,1.0,c,tuple(gain*v for v in vert),'MULTIPLY'),tr.inputs[0]); mx=t.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=part; L(t,p.outputs[0],mx.inputs[1]); L(t,tr.outputs[0],mx.inputs[2]); L(t,mx.outputs[0],[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0].inputs[0])
def houppe(centres,rayons,mat,taille=.055,dens=1300,plat=.7,biais=1.1,creux=.55):
    """un feuillage : des touffes de petites feuilles tournées vers le dehors, serrées en surface"""
    q=pieces_rng(); vs=[];fs=[];k0=0
    for c,r in zip(centres,rayons):
        k=max(6,int(dens*r*r)); d=q.normal(size=(k,3)); d/=np.linalg.norm(d,axis=1,keepdims=True); p=d*r*q.uniform(creux,1.06,(k,1))**.7; p[:,2]*=plat; p+=np.asarray(c)
        n_=d*biais+q.normal(size=(k,3))*.42+np.array([0,0,.35]); n_/=np.linalg.norm(n_,axis=1,keepdims=True); t=np.cross(n_,q.normal(size=(k,3))); t/=np.linalg.norm(t,axis=1,keepdims=True); b=np.cross(n_,t); s=taille*q.uniform(.65,1.35,(k,1))
        vs.append(np.stack([p-t*s,p+b*s*.42,p+t*s,p-b*s*.42],1).reshape(-1,3)); i=k0+4*np.arange(k); fs.append(np.stack([i,i+3,i+2,i+1],1)); k0+=4*k
    v=np.concatenate(vs); g=np.concatenate(fs); me=bpy.data.meshes.new('houppe'); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.astype(np.float32).reshape(-1)); me.loops.add(4*len(g)); me.loops.foreach_set('vertex_index',g.reshape(-1).astype(np.int32)); me.polygons.add(len(g)); me.polygons.foreach_set('loop_start',np.arange(0,4*len(g),4,dtype=np.int32)); me.update(calc_edges=True); me.materials.append(mat); o=bpy.data.objects.new('houppe',me); bpy.context.collection.objects.link(o); return o
def pieces_rng():
    import pieces; return pieces.rng
def m_roche(nom,c,mousse=(.115,.155,.030),part=.5):
    """pierre à facettes, grain, mousse sur le dessus"""
    m,t,p=nt(nom); n1=bruit(t,3.2,6); k=ramp(t,n1.outputs[0],[(.28,tuple(x*.62 for x in c)),(.5,c),(.74,tuple(min(1,x*1.35) for x in c))]); g=t.nodes.new('ShaderNodeNewGeometry'); z=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,g.outputs['Normal'],z.inputs[0]); n2=bruit(t,5.5,5); a=t.nodes.new('ShaderNodeMath'); a.operation='MULTIPLY_ADD'; L(t,z.outputs[2],a.inputs[0]); a.inputs[1].default_value=.55; L(t,n2.outputs[0],a.inputs[2]); k=mixc(t,plage(t,a.outputs[0],1.20-part*.5,1.36-part*.5,0,.80),k,mousse); L(t,creuse(t,k,.16,.7,(.05,.045,.03)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.93; p.inputs['Specular IOR Level'].default_value=.2; bosse(t,p,bruit(t,13,5).outputs[0],.55,.03); return m
def clair(mat,force=.55):
    """ajoute une lueur propre : pour les brins fins, que la caméra voit par leur côté à l'ombre"""
    t,p,c=couleur_de(mat); o=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0]; av=o.inputs[0].links[0].from_socket; e=t.nodes.new('ShaderNodeEmission'); e.inputs[1].default_value=force; L(t,c,e.inputs[0]); a=t.nodes.new('ShaderNodeAddShader'); L(t,av,a.inputs[0]); L(t,e.outputs[0],a.inputs[1]); L(t,a.outputs[0],o.inputs[0]); return mat
def m_filon(nom,c):
    """roche veinée d'or"""
    m=m_roche(nom,c,part=0); t=m.node_tree; p=t.nodes['Principled BSDF']; av=p.inputs['Base Color'].links[0].from_socket; n=bruit(t,2.6,3); n.inputs['Distortion'].default_value=1.2; a=t.nodes.new('ShaderNodeMath'); a.operation='SUBTRACT'; L(t,n.outputs[0],a.inputs[0]); a.inputs[1].default_value=.5; b_=t.nodes.new('ShaderNodeMath'); b_.operation='ABSOLUTE'; L(t,a.outputs[0],b_.inputs[0]); v=plage(t,b_.outputs[0],.024,.042,1,0); L(t,mixc(t,v,av,(1.0,.53,.02)),p.inputs['Base Color']); L(t,plage(t,v,0,1,0,.78),p.inputs['Metallic']); L(t,plage(t,v,0,1,.93,.32),p.inputs['Roughness']); return m
def appoint(force=.75):
    """le ciel de droite : une lueur douce qui débouche les façades à l'ombre"""
    l=bpy.data.lights.new('appoint','SUN'); l.energy=force; l.angle=1.2; l.color=(1.0,.93,.84); l.use_shadow=False; o=bpy.data.objects.new('appoint',l); bpy.context.scene.collection.objects.link(o); o.rotation_euler=V((-.75,.75,-.55)).to_track_quat('-Z','Y').to_euler(); return o
def reflets(sc,bas=(.17,.165,.14),clair=1.15):
    """les plaques d'armure reflètent un ciel clair et une terre sombre : sans quoi l'acier est plat"""
    t=sc.world.node_tree; bg=t.nodes['Background']; out=[n for n in t.nodes if n.type=='OUTPUT_WORLD'][0]; tc=t.nodes.new('ShaderNodeTexCoord'); se=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,tc.outputs['Generated'],se.inputs[0]); r=t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.36; r.color_ramp.elements[0].color=(*bas,1); r.color_ramp.elements[1].position=.70; r.color_ramp.elements[1].color=(.86,.92,1.0,1); mr=t.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=-1; L(t,se.outputs[2],mr.inputs[0]); L(t,mr.outputs[0],r.inputs[0]); b2=t.nodes.new('ShaderNodeBackground'); L(t,r.outputs[0],b2.inputs[0]); b2.inputs[1].default_value=clair; lp=t.nodes.new('ShaderNodeLightPath'); mx=t.nodes.new('ShaderNodeMixShader'); L(t,lp.outputs['Is Glossy Ray'],mx.inputs[0]); L(t,bg.outputs[0],mx.inputs[1]); L(t,b2.outputs[0],mx.inputs[2]); L(t,mx.outputs[0],out.inputs[0])
def sol_rebond(sc,c=(.115,.150,.040)):
    """le pré sous les pieds, invisible à l'image : il renvoie un peu de vert et assombrit tout ce qui regarde le sol ; sans lui, le corps semble flotter"""
    o=objet('pre',[(-4,-4,-.004),(4,-4,-.004),(4,4,-.004),(-4,4,-.004)],[(0,1,2,3)],m_uni('pre',c,.95),False); o.visible_camera=False; o.visible_glossy=False; return o
def serre(sc,marge=7):
    """ne calcule que la partie de l'image où il y a quelque chose : l'enveloppe des objets visibles, vue par la caméra (l'image garde sa taille)"""
    dg=bpy.context.evaluated_depsgraph_get(); co=sc.camera; M=co.matrix_world.normalized().inverted(); L_,H_=sc.render.resolution_x,sc.render.resolution_y; k=max(L_,H_)/co.data.ortho_scale; X_=[];Y_=[]
    for o in sc.objects:
        if o.type not in('MESH','CURVE','CURVES') or o.hide_render or not o.visible_camera or o.is_shadow_catcher: continue
        e=o.evaluated_get(dg); m=M@e.matrix_world
        for c in e.bound_box: p=m@V(c); X_.append(L_/2+p.x*k); Y_.append(H_/2+p.y*k)
    r=sc.render; r.use_border=True; r.use_crop_to_border=False; f=lambda v,n:min(1,max(0,v/n)); r.border_min_x,r.border_max_x=f(min(X_)-marge,L_),f(max(X_)+marge,L_); r.border_min_y,r.border_max_y=f(min(Y_)-marge,H_),f(max(Y_)+marge,H_); return r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y
