# fige_monture.py <troupe> <nom> [geste t] : la monture seule (sans cavalier ni harnais) d'une troupe montée, figée dans une pose et rangée dans perso/m-<nom>.blend — pour la tanière des orques
import sys; sys.argv,a=['x'],sys.argv
from troupe import *
tr,nom=a[1:3]; g,t=(a[3],float(a[4])) if len(a)>4 else ('repos',.2); X,A,C,O,T_=monte(tr); p,D,ph=T_['gestes'][g]['f'](C,t); G.applique(A['arm'],C,D,ph); tient(O,C,p,D,ph); bpy.context.view_layer.update()
QUI=('robe','oreille','onglon','queue','defense','oeil','pupille','paupiere','croc','sabot','langue','soies'); bete=[o for o in bpy.data.objects if o.type=='ARMATURE' and o.name!='squelette']
def a_elle(o): return o.parent in bete or any(m.type=='ARMATURE' and m.object in bete for m in o.modifiers) or o.type=='CURVES'
dg=bpy.context.evaluated_depsgraph_get(); C_=bpy.data.collections.new('m-'+nom); P=[]
for o in list(bpy.data.objects):
    if o.type not in(('MESH','CURVE','CURVES') if os.environ.get('POILS') else ('MESH','CURVE')) or o.name.split('.')[0] not in QUI or not a_elle(o): continue
    mw=o.matrix_world.copy()
    if o.type=='CURVES': n=bpy.data.objects.new(f'm-{nom}_poil',o.data.copy()); n.matrix_world=mw
    else:
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); me.transform(mw); n=bpy.data.objects.new(f'm-{nom}_{o.name}',me); P.append(np.array([v.co for v in me.vertices]))
    C_.objects.link(n)
r_=bpy.data.objects[f'm-{nom}_robe']
if 'sanglier' in nom:   # de loin, une crinière dressée du front à la croupe dit « sanglier » mieux que cent mille soies
    q=np.array([v.co for v in r_.data.vertices]); R_=np.random.default_rng(2); vs=[];fs=[]
    for y in np.linspace(-.92,.55,120):
        k=(np.abs(q[:,1]-y)<.035)&(np.abs(q[:,0])<.10)
        if not k.any(): continue
        z=q[k,2].max(); l=(.17-.09*abs(y+.35))*R_.uniform(.75,1.15); x=R_.normal(0,.016); w=.026; n=len(vs); b=V((x*2.2,y+l*.45,z+l)); vs+=[(x-w,y,z-.03),(x+w,y,z-.03),(x,y+w*1.6,z-.03),b]; fs+=[(n,n+1,n+3),(n+1,n+2,n+3),(n+2,n,n+3)]
    me=bpy.data.meshes.new('criniere'); me.from_pydata(vs,[],fs); me.materials.append(m_uni('criniere',(.055,.034,.022),.6)); C_.objects.link(bpy.data.objects.new(f'm-{nom}_criniere',me))
for m in r_.data.materials:
    p=m.node_tree.nodes.get('Principled BSDF')
    if p and not p.inputs['Roughness'].links: p.inputs['Roughness'].default_value=.80; p.inputs['Specular IOR Level'].default_value=.18
def eclaircit(at,g=np.array((3.0,2.45,2.0))):   # de loin, un pelage presque noir ne se lit plus : la bête garde sa robe, en plus clair
    c=np.empty(len(at.data)*4,np.float32); at.data.foreach_get('color',c); c=c.reshape(-1,4); c[:,:3]=np.minimum(c[:,:3]*g,.45); at.data.foreach_set('color',c.ravel())
for o in C_.objects:
    for at in list(o.data.attributes if o.type=='CURVES' else o.data.color_attributes):
        if at.name in('teinte','robe'): eclaircit(at)
for m in {m for o in C_.objects for m in o.data.materials if m}:
    if not m.name.startswith('vif-'): m.name='vif-'+nom+'-'+m.name   # vivant.py garde ces matières telles quelles
A_=np.concatenate(P); print(nom,len(C_.objects),'objets, bas %.3f haut %.3f'%(A_[:,2].min(),A_[:,2].max()),(A_.max(0)-A_.min(0)).round(2),[o.name for o in C_.objects]); r=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bpy.data.libraries.write(f'{r}/perso/m-{nom}.blend',{C_},path_remap='ABSOLUTE')
