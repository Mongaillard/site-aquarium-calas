import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from commun import *
vide(); arm,noms=charge('champion','garde',0.1)
arm.data.pose_position='REST'
for o in bpy.data.objects:
    if 'cosphere' in o.name or 'accessoire' in o.name: o.hide_render=True
for n in ['Head','Neck','RightHand','LeftLowerArm','Hips','Spine']:
    b=arm.data.bones.get(n); 
    if b: print('OS',n,[round(x,3) for x in arm.matrix_world@b.head_local],[round(x,3) for x in arm.matrix_world@b.tail_local])
print('OSLISTE',[b.name for b in arm.data.bones][:60])
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=16; sc.cycles.use_denoising=True
sc.render.resolution_x=800; sc.render.resolution_y=800; sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[1].default_value=2; w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.6,.6,1)
V=mathutils.Vector
for i,(loc,t,sc_) in enumerate([((5,0,1.45),(0,0,1.45),.8),((0,5,1.45),(0,0,1.45),.8),((0,5,.9),(0,0,.9),1.8),((5,0,.9),(0,0,.9),1.8)]):
    c=camera(loc,t); c.data.type='ORTHO'; c.data.ortho_scale=sc_; sc.render.filepath=f'{S}/rendus/rep{i}.png'; bpy.ops.render.render(write_still=True)
