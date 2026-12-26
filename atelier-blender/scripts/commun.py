import bpy, json, base64, math, mathutils, os
S=__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
for _d in('src','perso','atl','film','rendus'): os.makedirs(f'{S}/{_d}',exist_ok=True)
def modele(m):
    """le fichier 3D d'une troupe : dans le jeu, ou gardé dans anciens-modeles quand le jeu ne s'en sert plus"""
    f=f'{S}/../jeu/assets/modeles/{m}.json'; return f if os.path.exists(f) else f'{S}/anciens-modeles/{m}.json'
def vide():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def charge(m, action, frame_t):
    src=modele(m)
    dst=f'{S}/src/{m}.gltf'
    if not os.path.exists(dst): open(dst,'wb').write(open(src,'rb').read())
    bpy.ops.import_scene.gltf(filepath=dst)
    arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
    noms=[a.name for a in bpy.data.actions]
    acts=[a for a in bpy.data.actions if a.name.startswith(action)]
    act=acts[0]
    if not arm.animation_data: arm.animation_data_create()
    for t in arm.animation_data.nla_tracks: t.mute=True
    arm.animation_data.action=act
    if hasattr(act,'slots') and len(act.slots): 
        try: arm.animation_data.action_slot=act.slots[0]
        except Exception as e: print('slot',e)
    a,b=act.frame_range
    bpy.context.scene.frame_set(int(a+(b-a)*frame_t))
    return arm,noms
def bornes():
    dg=bpy.context.evaluated_depsgraph_get(); lo=[1e9]*3; hi=[-1e9]*3
    for o in bpy.data.objects:
        if o.type!='MESH' or o.hide_render or o.name.startswith('_'): continue
        e=o.evaluated_get(dg); me=e.to_mesh()
        for v in me.vertices:
            w=o.matrix_world@v.co
            for i in range(3): lo[i]=min(lo[i],w[i]); hi[i]=max(hi[i],w[i])
        e.to_mesh_clear()
    return mathutils.Vector(lo),mathutils.Vector(hi)
def camera(loc,cible,lens=70):
    c=bpy.data.cameras.new('cam'); c.lens=lens; o=bpy.data.objects.new('cam',c); bpy.context.collection.objects.link(o)
    o.location=loc; o.rotation_euler=(mathutils.Vector(cible)-mathutils.Vector(loc)).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.camera=o; return o
def aire(loc,cible,taille,energie,coul=(1,1,1)):
    l=bpy.data.lights.new('a','AREA'); l.size=taille; l.energy=energie; l.color=coul; o=bpy.data.objects.new('a',l); bpy.context.collection.objects.link(o)
    o.location=loc; o.rotation_euler=(mathutils.Vector(cible)-mathutils.Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
