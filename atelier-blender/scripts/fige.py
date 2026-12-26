# fige.py nom modele action t [rouge] : fige un personnage du jeu dans une pose et le range dans perso/nom.blend
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
nom,mod,act,t=sys.argv[1],sys.argv[2],sys.argv[3],float(sys.argv[4])
if mod=='champion2':
    from perso2 import *
    Z=np.load(f'{S}/mouvements/mouv_{act}.npz'); i=int(t*(len(Z['ph'])-1)); arm,co=construire2(1500); co.modifiers['sub'].levels=1; poser(arm,{k[2:]:Z[k][i] for k in Z.files if k.startswith('D_')},Z['ph'][i])
else:
    from forge import *
    vide(); arm,_=charge(mod,act,t)
for o in list(bpy.data.objects):
    if 'cosphere' in o.name: bpy.data.objects.remove(o)
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); C=bpy.data.collections.new(nom); lo=9; P=[]
for o in list(bpy.data.objects):
    if o.type not in('MESH','CURVE','CURVES'): continue
    mw=o.matrix_world.copy()
    if o.type=='CURVES': n=bpy.data.objects.new(nom+'_poil',o.data.copy()); n.matrix_world=mw
    else:
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); me.transform(mw); n=bpy.data.objects.new(nom+'_'+o.name,me); 
        if len(me.vertices): c=np.array([v.co for v in me.vertices]); lo=min(lo,c[:,2].min()); P.append(c)
    C.objects.link(n)
A=np.concatenate(P); print(nom,'objets',len(C.objects),'bas %.3f haut %.3f'%(A[:,2].min(),A[:,2].max()),'larg',(A.max(0)-A.min(0)).round(2))
bpy.data.libraries.write(f'{S}/perso/{nom}.blend',{C},path_remap='ABSOLUTE')
