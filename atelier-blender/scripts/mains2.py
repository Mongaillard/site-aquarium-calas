import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from forge import *
arm,co=construire(True,sys.argv[2] if len(sys.argv)>2 else 'garde',float(sys.argv[3]) if len(sys.argv)>3 else .1,poils=300)
sc=bpy.context.scene; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.7,.75,.8,1); w.node_tree.nodes['Background'].inputs[1].default_value=.8
cote=sys.argv[1]; b=arm.pose.bones['RightHand' if cote=='d' else 'LeftHand']; c=(arm.matrix_world@b.head).copy()+(V((-.01,-.08,-.01)) if cote=='d' else V((-.03,-.05,0)))
aire(c+V((-1,-1.5,1.5)),c,.5,22); aire(c+V((1,1.5,.8)),c,.8,22); reglages(440,440,14); sc.view_settings.look='None'; sc.view_settings.view_transform='Standard'; sc.view_settings.exposure=-.3; sc.render.threads_mode='FIXED'; sc.render.threads=2
for i,p in enumerate([(.3,-1.2,.2),(-1.2,-.3,.2),(-.1,1.2,.3),(.3,.3,1.2)] if cote=='d' else [(-.2,1.2,.5),(-1.1,.6,.4),(1.2,.4,.3),(.0,.4,1.2)]):
    camera(c+V(p),c,lens=105); sc.render.filepath=f'{S}/rendus/m{cote}{i}.png'; bpy.ops.render.render(write_still=True)
