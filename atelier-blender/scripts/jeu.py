# même cadrage que la cuisson du jeu : orthographique, 22 degrés, homme de 84 px d'atlas
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from forge import *
apres=sys.argv[1]=='apres'; arm,co=construire(apres,poils=5000)
R=bpy.data.objects.new('_R',None); bpy.context.collection.objects.link(R)
for o in list(bpy.data.objects):
    if o.parent is None and o is not R: mw=o.matrix_world.copy(); o.parent=R; o.matrix_world=mw
sc=bpy.context.scene; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; t=w.node_tree; bg=t.nodes['Background']; tc=t.nodes.new('ShaderNodeTexCoord'); se=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,tc.outputs['Generated'],se.inputs[0]); r=t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.42; r.color_ramp.elements[0].color=(.10,.09,.06,1); r.color_ramp.elements[1].position=.75; r.color_ramp.elements[1].color=(.85,.92,1,1); mr=t.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=-1; L(t,se.outputs[2],mr.inputs[0]); L(t,mr.outputs[0],r.inputs[0]); L(t,r.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=1.0
l=bpy.data.lights.new('s','SUN'); l.energy=3.2; l.angle=.05; lo=bpy.data.objects.new('s',l); bpy.context.collection.objects.link(lo); lo.rotation_euler=(math.radians(48),0,math.radians(-38))
reglages(168,168,48); sc.render.film_transparent=True; sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'; sc.view_settings.exposure=0
e=math.radians(22); c=V((0,0,.86)); cam=camera(c+V((0,-6*cos(e),6*sin(e))),c); cam.data.type='ORTHO'; cam.data.ortho_scale=2.05*168/168; sc.render.resolution_percentage=60
for i in range(8):
    R.rotation_euler=(0,0,i*pi/4); sc.render.filepath=f'{S}/rendus/jeu_{sys.argv[1]}_{i}.png'; bpy.ops.render.render(write_still=True)
