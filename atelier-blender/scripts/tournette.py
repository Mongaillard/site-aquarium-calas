# tournette.py : une troupe en pied, au studio, photographiée tout autour pour le menu où on la fait tourner du doigt.
#   tournette.py <nom> <dossier> [vues : 0,1,2… ou « toutes »] ; N=36 (vues par tour) TAILLE=900 (hauteur) ECH=128 FILS=4 ; GROS=z,largeur : un gros plan, pour contrôler
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); os.environ.setdefault('PORTRAIT','1'); os.environ.setdefault('FINESSE','3')
from portrait import *
from boreens_motifs import *
from mains_fines import mains_fines
from carte import sur_carte
def studio_(sc,ech,fils):
    """trois grandes boîtes à lumière, comme chez un photographe : la clé douce et chaude, un débouchage froid, deux liserés derrière ; le tout tourne avec l'appareil, le sujet a l'air de pivoter"""
    w=bpy.data.worlds.new('studio'); sc.world=w; w.use_nodes=True; t=w.node_tree; bg=t.nodes['Background']; tc=t.nodes.new('ShaderNodeTexCoord'); se=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,tc.outputs['Generated'],se.inputs[0]); r=t.nodes.new('ShaderNodeValToRGB'); mr=t.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=-1; L(t,se.outputs[2],mr.inputs[0]); L(t,mr.outputs[0],r.inputs[0])
    r.color_ramp.elements[0].position=.40; r.color_ramp.elements[0].color=(.020,.018,.016,1); r.color_ramp.elements[1].position=.85; r.color_ramp.elements[1].color=(.36,.44,.56,1); L(t,r.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=.55
    regie=bpy.data.objects.new('regie',None); sc.collection.objects.link(regie)
    for n,lieu,vise,(lx,ly),force,c in(('cle',(-2.2,-2.5,3.0),(0,0,1.15),(1.3,1.6),215,(1,.89,.76)),('debouche',(3.0,-2.4,1.5),(0,0,1.0),(2.2,2.4),46,(.74,.86,1)),('lisere_g',(-2.2,2.3,2.4),(0,0,1.2),(.7,2.2),230,(.66,.82,1)),('lisere_d',(2.3,2.0,2.2),(0,0,1.2),(.6,2.2),260,(1,.80,.56))):
        l=bpy.data.lights.new(n,'AREA'); l.shape='RECTANGLE'; l.size,l.size_y=lx,ly; l.energy=force; l.color=c; o=bpy.data.objects.new(n,l); sc.collection.objects.link(o); o.location=lieu; o.rotation_euler=(V(vise)-V(lieu)).to_track_quat('-Z','Y').to_euler(); o.parent=regie; o.visible_camera=False
    sc.render.engine='CYCLES'; sur_carte(sc); c=sc.cycles;  c.samples=ech; c.use_adaptive_sampling=True; c.adaptive_threshold=.012; c.max_bounces=8; c.diffuse_bounces=4; c.glossy_bounces=4; c.transmission_bounces=6; c.transparent_max_bounces=16; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.sample_clamp_indirect=6
    sc.render.threads_mode='FIXED'; sc.render.threads=fils; sc.render.film_transparent=True; sc.render.use_persistent_data=True; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; return regie
def peau_vivante():
    """la lumière entre un peu dans la peau et en ressort rouge : c'est ce qui la distingue de la cire et du plastique"""
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        p=m.node_tree.nodes.get('Principled BSDF')
        if p and any(x in m.name.lower() for x in('chair','peau','visage','vis_')) and 'os' not in m.name.lower().split('_'):
            p.subsurface_method='RANDOM_WALK_SKIN'; p.inputs['Subsurface Weight'].default_value=.55; p.inputs['Subsurface Radius'].default_value=(1.,.36,.20); p.inputs['Subsurface Scale'].default_value=.0045; print('peau',m.name)
def cheveu_(mat,rude=.34):
    """la même couleur, mais la lumière y glisse et le traverse comme dans un vrai poil"""
    m=mat.copy(); t=m.node_tree; p=t.nodes['Principled BSDF']; b=p.inputs['Base Color']; h=t.nodes.new('ShaderNodeBsdfHairPrincipled'); h.model='CHIANG'; h.parametrization='COLOR'; h.inputs['Roughness'].default_value=rude; h.inputs['Radial Roughness'].default_value=.45; h.inputs['Coat'].default_value=.15
    if b.links: g=t.nodes.new('ShaderNodeHueSaturation'); g.inputs['Hue'].default_value=.488; g.inputs['Saturation'].default_value=1.05; g.inputs['Value'].default_value=float(os.environ.get('POIL_CLAIR','.30')); L(t,b.links[0].from_socket,g.inputs['Color']); L(t,g.outputs[0],h.inputs['Color'])      # (un poil laisse passer la lumière : à couleur égale, il paraît bien plus clair)
    else: h.inputs['Color'].default_value=b.default_value
    x=t.nodes.new('ShaderNodeMixShader'); x.inputs[0].default_value=.42; L(t,p.outputs[0],x.inputs[1]); L(t,h.outputs[0],x.inputs[2]); L(t,x.outputs[0],[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0].inputs[0]); return m      # (pour part seulement : tout en transparence, une barbe rousse devient blonde)
def poils_fins(k=5,ray=.00044,ecart=.0021,graine=8):
    """la fourrure du jeu a de gros poils : autour de chacun, k poils fins ; et tous les cheveux prennent la matière du poil"""
    sc=bpy.context.scene; dg=bpy.context.evaluated_depsgraph_get(); R=np.random.default_rng(graine); K,M_=3,6; mats={}
    for o in [o for o in sc.objects if o.type=='MESH' and o.data.name.startswith('poils') and not o.hide_render]:
        me=o.evaluated_get(dg).to_mesh(); q=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',q); te=np.empty(len(me.vertices),'f4'); me.attributes['teinte'].data.foreach_get('value',te); W=np.array(o.matrix_world); q=(q.reshape(-1,3)@W[:3,:3].T+W[:3,3]).reshape(-1,M_,K,3).mean(2); te=te.reshape(-1,M_,K)[...,0]; o.evaluated_get(dg).to_mesh_clear(); m=len(q)
        T=np.gradient(q,axis=1); T/=np.maximum(np.linalg.norm(T,axis=2,keepdims=True),1e-9); u=np.cross(T,np.array([.3,.2,1.])); u/=np.maximum(np.linalg.norm(u,axis=2,keepdims=True),1e-9); w=np.cross(T,u); s=np.linspace(0,1,M_)[None,:,None]; C=[]; H=[]
        for i in range(k): a,b=R.normal(0,ecart,(2,m,1,1)); g=1-.45*s+.35*s**3; l=R.uniform(.72,1.06,(m,1,1)); fr=R.normal(0,.0006,(m,M_,3))*s; C.append(q[:,:1]+(q-q[:,:1])*l+u*a*g+w*b*g+fr); H.append(np.clip(te+R.normal(0,.10,(m,1)),0,1))
        C=np.concatenate(C); H=np.concatenate(H); c=bpy.data.hair_curves.new('poils-fins'); c.add_curves([M_]*len(C)); c.position_data.foreach_set('vector',C.astype('f4').ravel()); ra=np.broadcast_to(ray*(1-.86*np.linspace(0,1,M_)**2),(len(C),M_))*R.uniform(.7,1.2,(len(C),1))
        for a,v in(('radius',ra),('teinte',H)): (c.attributes.get(a) or c.attributes.new(a,'FLOAT','POINT')).data.foreach_set('value',v.astype('f4').ravel())
        c.materials.append(o.data.materials[0]); n=bpy.data.objects.new('poils-fins',c); sc.collection.objects.link(n); o.hide_render=True; print('poils',o.name,m,'->',len(C))
    for o in sc.objects:
        if o.type=='CURVES':
            for i,x in enumerate(o.data.materials): o.data.materials[i]=mats.setdefault(x.name,None) or mats.update({x.name:cheveu_(x)}) or mats[x.name]
    for m in bpy.data.materials:      # sous le poil, le cuir de la peau reste dans l'ombre
        if m.name.startswith('fondpoil') and m.use_nodes:
            t=m.node_tree; b=t.nodes['Principled BSDF'].inputs['Base Color']; L(t,mixc(t,1.,b.links[0].from_socket,(.22,.20,.19),'MULTIPLY'),b) if b.links else None; t.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.1
    sc.cycles_curves.shape='RIBBONS'; sc.cycles_curves.subdivisions=3
SOLS={'nor':((.62,.68,.76),.80),'sol':((.56,.40,.21),.85),'orc':((.085,.100,.030),.62),'mage':((.30,.36,.56),.30),'mor':((.16,.165,.15),.70),'atl':((.40,.42,.36),.30)}      # ce qui s'est déposé sur la pierre : neige, sable, mousse, givre d'étoiles, cendre, poussière claire
def socle(nom):
    """un disque de pierre sous les pieds, au sol de son peuple : il porte l'ombre du sujet et le pose quelque part"""
    m,t,p=nt('socle'); c,part=SOLS.get(nom.split('-')[0],SOLS['atl']); n=bruitr(t,6,9,rug=.66); k=ramp(t,n,[(.30,(.020,.020,.021)),(.50,(.062,.060,.058)),(.72,(.150,.142,.132))]); f_=cellules(t,3.1,'DISTANCE_TO_EDGE'); k=mixc(t,plage(t,f_,0,.030,.85,0),k,(.008,.008,.008))
    g=t.nodes.new('ShaderNodeNewGeometry'); z=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,g.outputs['Normal'],z.inputs[0]); h=t.nodes.new('ShaderNodeMath'); h.operation='MULTIPLY'; L(t,plage(t,z.outputs[2],.55,.95,0,1),h.inputs[0]); L(t,plage(t,bruitr(t,4.2,8,rug=.62),.44,.56,0,part),h.inputs[1]); k=mixc(t,h.outputs[0],k,c); k=creuse(t,k,.03,.6,(.010,.010,.010)); L(t,k,p.inputs['Base Color'])
    L(t,plage(t,bruitr(t,17,5),.3,.7,.80,.40),p.inputs['Roughness']); relief(t,p,(n,.9,.016),(h.outputs[0],.8,.010),(f_,.5,.006),(bruitr(t,90,4),.35,.002))
    P=[(0,0),(.555,0),(.566,-.006),(.572,-.018),(.572,-.080),(.608,-.092),(.616,-.104),(.616,-.150)]; N=160; X_=[(0,0,0)]+[(r*cos(2*pi*i/N),r*sin(2*pi*i/N),z) for r,z in P[1:] for i in range(N)]; F=[(0,1+i,1+(i+1)%N) for i in range(N)]+[(1+j*N+i,1+(j+1)*N+i,1+(j+1)*N+(i+1)%N,1+j*N+(i+1)%N) for j in range(len(P)-2) for i in range(N)]; o=objet('socle',X_,F,m,False)
    o.data.attributes.new('repos','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array([v.co for v in o.data.vertices],dtype='f4').ravel()); return o
JAMBES=dict(pied_l=(.055,-.115,0,20,0),pied_r=(-.045,.095,0,-34,0))      # d'aplomb comme on se tient : un pied en avant, l'autre ouvert
def pose(nom,C,T_):
    ba=T_.get('base',nom); p,_=T_['portrait'] if 'portrait' in T_ else POSES.get(nom) or POSES[ba]; p=p if isinstance(p,tuple) else {**JAMBES,**p}
    return T_['gestes'][p[0]]['f'](C,p[1]) if isinstance(p,tuple) else tenue_(nom,C,{**MV.APLOMB,**p} if ba in('pavoisier','frondeur','sapeur') else G.manche({**MV.APLOMB,**p}))
if __name__=='__main__':
    nom,ou=sys.argv[1:3]; N=int(os.environ.get('N','36')); H=int(os.environ.get('TAILLE','900')); vues=range(N) if len(sys.argv)<4 or sys.argv[3]=='toutes' else [int(x) for x in sys.argv[3].split(',')]
    X,A,C,O,T_=monte(nom); arm=A['arm']; p,D,ph=pose(nom,C,T_); p.setdefault('montre',()); G.applique(arm,C,D,ph); tient(O,C,p,D,ph); mains_fines(A,nom); peau_vivante(); socle(nom); bpy.context.view_layer.update(); poils_fins()
    sc=bpy.context.scene; regie=studio_(sc,int(os.environ.get('ECH','128')),int(os.environ.get('FILS','4'))); cd=bpy.data.cameras.new('p'); cd.sensor_fit='VERTICAL'; cd.sensor_height=24; co=bpy.data.objects.new('p',cd); sc.collection.objects.link(co); sc.camera=co; co.parent=regie
    z,haut=.900,2.34
    x0=0.
    if 'GROS' in os.environ: z,haut,x0=(*map(float,os.environ['GROS'].split(',')),0.)[:3]
    dist=6.2; el=math.radians(7); d=V((0,-cos(el),sin(el))); co.location=V((x0,0,z))+d*dist; co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); cd.lens=24*dist/haut; sc.render.resolution_x,sc.render.resolution_y=int(H*float(os.environ.get('RAPPORT','.80')))//2*2,H
    os.makedirs(ou,exist_ok=True)
    for k in vues:
        f=f'{ou}/{nom}-{k:02d}.png'
        if os.path.exists(f) and 'GROS' not in os.environ: continue
        regie.rotation_euler=(0,0,-2*pi*k/N); bpy.context.view_layer.update(); sc.render.filepath=f; bpy.ops.render.render(write_still=True); print('VUE',k,flush=True)
