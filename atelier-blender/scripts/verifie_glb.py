# verifie_glb.py <fichier.glb> <sortie.png> [geste,geste…] : ouvre le fichier dans un Blender vide, comme le ferait n'importe qui, le contrôle et le photographie en mouvement.
#   TAILLE=420 ECH=16 AZ=25,205 IMAGES=2 FILS=2
import sys,os,math; import bpy,numpy as np; from mathutils import Vector as V; from PIL import Image,ImageDraw
f,out=sys.argv[1:3]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.preferences.addon_enable(module='io_scene_gltf2'); bpy.ops.import_scene.gltf(filepath=f); sc=bpy.context.scene; T=int(os.environ.get('TAILLE','420'))
arm=next(o for o in sc.objects if o.type=='ARMATURE'); ob=next(o for o in sc.objects if o.type=='MESH' and o.find_armature()); me=ob.data; gestes={a.name.split('_'+arm.name)[0]:a for a in bpy.data.actions}; print('GLB',round(os.path.getsize(f)/1e6,2),'Mo |',len(me.vertices),'sommets',len(me.polygons),'facettes |',len(arm.data.bones),'os |',[(i.name,tuple(i.size)) for i in bpy.data.images if i.size[0]],'| gestes',{n:tuple(round(float(x)/sc.render.fps*1.,2) for x in a.frame_range) for n,a in gestes.items()})
w=np.zeros((len(me.vertices),2)); 
for v in me.vertices: g=[x.weight for x in v.groups if x.weight>0]; w[v.index]=len(g),sum(g)
print('GLB os par sommet au plus',int(w[:,0].max()),'| somme des parts',w[:,1].min().round(3),'à',w[:,1].max().round(3),'| taille',[round(x,2) for x in ob.dimensions],'| matière',[(n.type) for n in me.materials[0].node_tree.nodes if n.type in('TEX_IMAGE','NORMAL_MAP','BSDF_PRINCIPLED')])
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=int(os.environ.get('ECH','16')); sc.cycles.use_denoising=True; sc.render.threads_mode='FIXED'; sc.render.threads=int(os.environ.get('FILS','2')); wd=bpy.data.worlds.new('m'); sc.world=wd; wd.use_nodes=True; wd.node_tree.nodes['Background'].inputs[0].default_value=(.55,.62,.72,1); wd.node_tree.nodes['Background'].inputs[1].default_value=.8
so=bpy.data.objects.new('soleil',bpy.data.lights.new('s','SUN')); so.data.energy=3.2; so.data.angle=.2; so.rotation_euler=(.7,.35,.5); sc.collection.objects.link(so); cd=bpy.data.cameras.new('c'); cd.type='ORTHO'; h=max(1.2,float(ob.dimensions.z)); cd.ortho_scale=h*1.5; co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); sc.camera=co; sc.render.resolution_x=sc.render.resolution_y=T; sc.view_settings.view_transform='Standard'
G=(sys.argv[3].split(',') if len(sys.argv)>3 else ['pose']+list(gestes)); K=int(os.environ.get('IMAGES','2')); L=[]; arm.animation_data_create()
for g in G:
    if g=='pose': arm.animation_data.action=None; [setattr(b,'matrix_basis',b.matrix_basis.Identity(4)) for b in arm.pose.bones]; I=[None]
    else:
        a=gestes[g]; arm.animation_data.action=a
        if getattr(a,'slots',None) and arm.animation_data.action_slot is None: arm.animation_data.action_slot=a.slots[0]
        d,e=a.frame_range; I=[d+(e-d)*(i+.35)/K for i in range(K)]
    r=[]
    for az in map(float,os.environ.get('AZ','25,205').split(',')):
        for t in I:
            if t is not None: sc.frame_set(int(t),subframe=t%1)
            a_,el=math.radians(az),math.radians(18); v=V((math.sin(a_)*math.cos(el),-math.cos(a_)*math.cos(el),math.sin(el))); co.location=V((0,0,h*.5))+v*20; co.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=out+'_t.png'; bpy.ops.render.render(write_still=True); r.append(Image.open(out+'_t.png').convert('RGB').copy())
    L.append((g,r))
S=Image.new('RGB',(T*max(len(r) for _,r in L),T*len(L))); e=ImageDraw.Draw(S)
for j,(g,r) in enumerate(L): [S.paste(q,(i*T,j*T)) for i,q in enumerate(r)]; e.text((6,j*T+5),g,fill='white')
S.save(out); os.remove(out+'_t.png'); print('FINI',S.size)
