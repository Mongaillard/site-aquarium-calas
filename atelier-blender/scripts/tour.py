import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from forge import *
arm,co=construire(True,poils=11000); R=bpy.data.objects.new('_R',None); bpy.context.collection.objects.link(R); c=V((-.05,-.12,.87)); R.location=(c.x,c.y,0); bpy.context.view_layer.update()
for o in list(bpy.data.objects):
    if o.parent is None and o is not R: mw=o.matrix_world.copy(); o.parent=R; o.matrix_parent_inverse=R.matrix_world.inverted(); 
studio(c,1.76); reglages(480,640,14); sc=bpy.context.scene; sc.render.use_persistent_data=True; camera(c+V((0,-2.35,.14))*1.76,c,lens=62); n=48
import os; os.makedirs(f'{S}/tour',exist_ok=True)
for i in range(n):
    R.rotation_euler=(0,0,tau*i/n); sc.render.filepath=f'{S}/tour/{i:03d}.png'; bpy.ops.render.render(write_still=True)
