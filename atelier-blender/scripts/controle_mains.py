# controle_mains.py <troupe> [sortie.png] : est-ce que tout se tient ? À chaque image de chaque geste, l'écart (en cm, dans le monde)
# entre la paume et l'objet tenu ; puis, si l'on donne un fichier, les deux mains en gros plan sous plusieurs gestes.
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from troupe import *
from mathutils.bvhtree import BVHTree; from math import sin,cos,radians
nom=sys.argv[1]; X,A,C,O,T_=monte(nom); arm=A['arm']; e=T_.get('echelle',1); piv=bpy.data.objects.new('pivot',None); piv.scale=(e,)*3; bpy.context.scene.collection.objects.link(piv); arm.parent=piv
for o in A['O']+list(O.values()): o.parent=piv
LIBRES=('fleche','carreau','brin1','brin2','poche','pierre','flamme','fagot')      # ce qui ne se tient pas à pleine main
def paume(D,P,c,r): m=C.main[c]; return (P['hand_'+c]+D['hand_'+c]@(m['f']*m['L']*.86+m['n']*(.019+r)))*e
def signe(bv,h):   # négatif : la paume est dans la poignée, comme il faut
    h=V(tuple(h)); q,n,_,d=bv.find_nearest(h); return d*100*(1 if (h-q).dot(n)>0 else -1)
def pose(p,D,ph): G.applique(arm,C,D,ph); tient(O,C,p,D,ph); bpy.context.view_layer.update()
def ecarts(p,D,ph):
    pose(p,D,ph); P=C.place(D,ph); r=p.get('rayon',.016); H={c:paume(D,P,c,r) for c in 'lr'}; R={}; dg=bpy.context.evaluated_depsgraph_get()
    for n,o in O.items():
        if o.hide_render or n in LIBRES or (n=='arc' and 'arbalete' in O): continue     # l'arc d'acier d'une arbalète tient à l'arbalète, pas à la main
        ev=o.evaluated_get(dg); me=ev.to_mesh(); mw=o.matrix_world; bv=BVHTree.FromPolygons([mw@v.co for v in me.vertices],[tuple(q.vertices) for q in me.polygons]); d={c:signe(bv,h) for c,h in H.items()}; ev.to_mesh_clear(); R[n]=d
    return R
pire={}; vus={}
for g in T_['gestes']:
    if g=='mort': continue
    _,F=geste(C,T_,g)
    for i,(p,D,ph) in enumerate(F):
        for n,d in ecarts(p,D,ph).items():
            c_=min(d,key=lambda q:abs(d[q])); m=d[c_]; k=(g,n); vus[k]=vus.get(k,0)+1
            if m>pire.get(k,(-99,))[0]: pire[k]=(m,i,c_)
mauvais=[]
for (g,n),(m,i,c) in sorted(pire.items()):
    if m>1.2*e: mauvais.append(f'{g}/{n} : {m:.1f} cm (image {i})')
print('MAINS',nom,'OK' if not mauvais else 'A REVOIR — '+' ; '.join(mauvais),'| pire',{f'{g}/{n}':round(m,1) for (g,n),(m,i,c) in pire.items()},flush=True)
if len(sys.argv)>2:
    from PIL import Image,ImageDraw; out=sys.argv[2]; sc,_=eclairage(8); sc.cycles.use_denoising=True; W=300; L_=[]
    cd=bpy.data.cameras.new('c'); cd.type='ORTHO'; cd.ortho_scale=.62*e; co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); sc.camera=co; sc.render.resolution_x=sc.render.resolution_y=W
    for g,q in(('repos',0.),('attaque',.0),('attaque',.33),('attaque',.55)):
        _,F=geste(C,T_,g); p,D,ph=F[int(q*len(F))]; pose(p,D,ph); P=C.place(D,ph)
        for c in 'rl':
            h=paume(D,P,c,.016); dos=c=='l' and 'ecu' in p; az=radians(-38 if c=='r' else 38 if not dos else 148); el=radians(24 if not dos else 30); v=V((sin(az)*cos(el),-cos(az)*cos(el),sin(el))); co.location=V(tuple(h))+v*8; co.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=out+'_t.png'; bpy.ops.render.render(write_still=True); a=Image.open(out+'_t.png').convert('RGBA'); f=Image.new('RGBA',a.size,(100,128,58,255)); f.alpha_composite(a); L_.append((f"{g} {q} {'droite' if c=='r' else 'gauche'}",f.convert('RGB')))
    S_=Image.new('RGB',(W*8,W)); d=ImageDraw.Draw(S_)
    for i,(t,a) in enumerate(L_): S_.paste(a,(i*W,0)); d.text((i*W+5,4),(nom+' ' if i==0 else '')+t,fill='white')
    S_.save(out); os.remove(out+'_t.png')
