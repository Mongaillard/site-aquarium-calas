# sol.py nom : hauteur réelle du maillage déformé au-dessus du sol, pour chaque pied et chaque image
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from perso2 import *
Z=np.load(f'{S}/mouvements/mouv_{sys.argv[1]}.npz'); ph=Z['ph']; D={k[2:]:Z[k] for k in Z.files if k.startswith('D_')}
arm,co=construire2(50); so=studio(V((0,-.05,.8)),1.76); so.location.z=-.004; bpy.context.view_layer.update()
o=bpy.data.objects['_sol']; print('sol z',[round((o.matrix_world@V(c)).z,4) for c in o.bound_box][:4:3], 'repos semelle min',min((co.matrix_world@v.co).z for v in co.data.vertices))
for m in co.modifiers: 
    if m.type=='SUBSURF': m.show_viewport=False
R=np.array([v.co for v in co.data.vertices]); g=(R[:,2]<.16)&(R[:,0]>.1); d=(R[:,2]<.16)&(R[:,0]<-.1); L=[]
for i in range(len(ph)):
    poser(arm,{k:v[i] for k,v in D.items()},ph[i]); bpy.context.view_layer.update(); e=co.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=e.to_mesh(); X=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',X); X=X.reshape(-1,3); L.append((X[g,2].min(),X[d,2].min())); e.to_mesh_clear()
L=np.array(L)*100; np.set_printoptions(linewidth=220,suppress=True,precision=1); print('pied gauche (cm)',L[:,0]); print('pied droit  (cm)',L[:,1]); print('pied le plus bas : mini %.1f cm, maxi %.1f cm'%(L.min(1).min(),L.min(1).max()))
