import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from commun import *
import numpy as np
vide(); arm,noms=charge('champion','garde',0.1)
for o in list(bpy.data.objects):
    if 'cosphere' in o.name: o.hide_render=True
lo,hi=bornes(); h=hi.z-lo.z; c=(lo+hi)/2; print('BORNES',lo,hi)
dg=bpy.context.evaluated_depsgraph_get()
for o in bpy.data.objects:
    if o.type=='MESH': 
        e=o.evaluated_get(dg); me=e.to_mesh(); co=np.array([v.co for v in me.vertices]); 
        print('OBJ',o.name,'parent',o.parent and o.parent.name,o.parent_type,o.parent_bone,'verts',len(co),'polys',len(me.polygons),'local',co.min(0).round(3),co.max(0).round(3),'mods',[m.type for m in o.modifiers],'world', [round(x,3) for x in (o.matrix_world.translation)], 'attr',[a.name for a in o.data.color_attributes])
        if 'accessoire' in o.name: print(o.matrix_world)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=40; sc.cycles.use_denoising=True
sc.render.resolution_x=600; sc.render.resolution_y=800; sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.55,.55,1); w.node_tree.nodes['Background'].inputs[1].default_value=.8
aire(c+mathutils.Vector((-h,-2*h,1.5*h)),c,h,60*h*h)
import mathutils
cam=None
V=mathutils.Vector
for i,(p,t,l) in enumerate([((.9,-2.6,.2),(0,0,0),75),((-.9,-2.6,.2),(0,0,0),75),((1.2,2.4,.3),(0,0,0),75),((.7,-1.6,.5),(0,0,.28),110)]):
    camera(c+V(p)*h,c+V(t)*h,lens=l); sc.render.filepath=f'{S}/rendus/gros{i}.png'; bpy.ops.render.render(write_still=True)
