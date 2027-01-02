import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from forge import *
arm,co=construire(False); M_=arm.matrix_world
for n in('RightHand','index_1_d','index_2_d','index_3_d','majeur_1_d','majeur_3_d','auriculaire_1_d','auriculaire_3_d','pouce_1_d','pouce_2_d','pouce_3_d'):
    b=arm.pose.bones[n]; print('OS',n,[round(x,3) for x in M_@b.head],[round(x,3) for x in M_@b.tail])
e=bpy.data.objects['accessoire_epee'].matrix_world; print('EPEE axe',[round(x,3) for x in e.to_3x3().col[2]],'origine',[round(x,3) for x in e.translation])
sc=bpy.context.scene; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.7,.7,.7,1); w.node_tree.nodes['Background'].inputs[1].default_value=1.0
c=e.translation.copy(); aire(c+V((-1,-1.5,1.5)),c,.5,40); reglages(420,420,12); sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'; sc.render.threads_mode='FIXED'; sc.render.threads=2
for i,p in enumerate([(.3,-1.2,.2),(-1.2,-.2,.2),(0,1.2,.2),(1.1,-.3,.1)]):
    camera(c+V(p),c+V((0,0,-.02)),lens=110); sc.render.filepath=f'{S}/rendus/main{i}.png'; bpy.ops.render.render(write_still=True)
