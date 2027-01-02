# equipage.py : les hommes à bord des navires, figés dans une pose de leurs gestes, pour navires.py.
#   equipage.py <troupe> <nom>=<geste>@<instant 0-1>[,...]   ->   sortie/equipage/<nom>.blend
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from troupe import *
if __name__=='__main__':
    nom=sys.argv[1]; X,A,C,O,T_=monte(nom); arm=A['arm']; D_=f"{os.path.dirname(os.path.dirname(os.path.abspath(__file__)))}/sortie/equipage"; os.makedirs(D_,exist_ok=True)
    for o in bpy.data.objects:
        for m in o.modifiers:
            if m.type=='SUBSURF': m.levels=m.render_levels=0
    for q in sys.argv[2].split(','):
        n,g=q.split('='); g,t=g.split('@'); p,D,ph=T_['gestes'][g]['f'](C,float(t)); G.applique(arm,C,D,ph); tient(O,C,p,D,ph); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); F_=[]
        for o in list(A['O'])+list(O.values()):
            if o.hide_render or o.type!='MESH': continue
            me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)
            if not len(me.polygons): continue
            me.transform(o.matrix_world); f=bpy.data.objects.new(f'{n}-{o.name}',me); F_.append(f)
        bpy.data.libraries.write(f'{D_}/{n}.blend',set(F_),compress=True); print(n,len(F_),'pièces',sum(len(f.data.polygons) for f in F_),'faces',os.path.getsize(f'{D_}/{n}.blend')//1024,'ko',flush=True)
        for f in F_: bpy.data.objects.remove(f)
