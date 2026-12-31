# mains_fines.py : une main qu'on regarde de près. Le corps de base a des doigts lisses comme des saucisses : ici les articulations saillent, la peau y plisse,
# les tendons courent sur le dos de la main, chaque doigt a son ongle. Tout se calcule sur le modèle au repos ; le geste (poigne.py) n'y change rien.
#   mains_fines(A) après monte() : affine toute peau nue qui porte des doigts, forme et matière
from tenues2 import *
DOIGTS=('thumb','index','middle','ring','pinky'); GRAS={'thumb':1.25,'index':1.,'middle':1.03,'ring':.97,'pinky':.82}
nz_=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
TEINT=(.86,.74,.68)      # une main qui travaille est un peu plus hâlée que le visage…
DOUX={'mage-guerisseuse':.30,'pretresse':.25,'nor-voyante':.45,'sol-archer':.45,'mage-mage':.60,'sol-pretre':.60}      # … plus ou moins, selon qui la porte
bosse_=lambda x,s:np.exp(-(x/s)**2)
def _forme(o,B,ech):
    """déplace les sommets, et note pour la matière : main (0..1), ongle (0..1), pli (distance signée à l'articulation, en mm), plim (où la peau plisse)"""
    me=o.data; n=len(me.vertices); P=np.empty(n*3,'f4'); me.vertices.foreach_get('co',P); P=P.reshape(-1,3).astype(float); N_=np.empty(n*3,'f4'); me.vertices.foreach_get('normal',N_); N_=N_.reshape(-1,3).astype(float); G={g.index:g.name for g in o.vertex_groups}; W={}
    for v in me.vertices:
        for g in v.groups:
            k=G.get(g.group,'')
            if k.startswith(DOIGTS+('hand_',)):
                if k not in W: W[k]=np.zeros(n)
                W[k][v.index]=g.weight
    D=np.zeros(n); main=np.zeros(n); ongle=np.zeros(n); pli=np.zeros(n); plim=np.zeros(n)
    for c in 'lr':
        if f'hand_{c}' not in W: continue
        main=np.maximum(main,np.clip(sum(w for k,w in W.items() if k.endswith('_'+c))*1.6-.3,0,1)); poignet=np.array(B['hand_'+c][0]); mcp=[np.array(B[f'{d}_01_{c}'][0]) for d in DOIGTS[1:]]; dos=None
        for d in DOIGTS:
            J=[np.array(B[f'{d}_0{i}_{c}'][0]) for i in(1,2,3)]; bout=np.array(B[f'{d}_03_{c}'][1]); e=[nz_(J[1]-J[0]),nz_(J[2]-J[1]),nz_(bout-J[2])]; q=e[2]-e[0]
            if d=='thumb': k=nz_(np.cross(mcp[0]-J[0],e[1])); q=k if k@(e[2]-e[0])>0 else -k       # le pouce se plie en travers des autres
            up=lambda a:nz_(-(q-a*(q@a))); w=[W.get(f'{d}_0{i}_{c}',np.zeros(n)) for i in(1,2,3)]; g_=GRAS[d]*ech
            if d=='middle': dos=up(e[0])
            de=lambda i:(P-J[i])@e[i]; haut=lambda i:np.clip((nz_(P-J[i]-de(i)[:,None]*e[i])@up(e[i]))*1.6-.25,0,1)
            for i,(f,s,am) in enumerate(((.0016,.0095,.25),(.0014,.0062,1.),(.0009,.0050,.85))):      # les trois articulations, du poing au bout
                if i==0 and d=='thumb': f=.0010
                x=de(i); pr=np.clip(w[i]+(w[i-1] if i else W[f'hand_{c}'])*1.,0,1); h=haut(i)*pr; D+=f*g_*h*bosse_(x-.0006,s*g_); m=h*bosse_(x,s*.80*g_)*am; pose=m>plim; pli[pose]=x[pose]*1000/g_; plim=np.maximum(plim,m)
            for i in(0,1): L_=np.linalg.norm(J[i+1]-J[i]); D-=.0007*g_*np.clip(w[i],0,1)*bosse_(de(i)-L_*.5,L_*.24)      # un peu plus mince entre deux
            x=(P-J[2])@e[2]; k=w[2]>.5
            if not k.any(): continue
            fin=x[k].max(); lat=np.cross(e[2],up(e[2])); axe=P[k&(x>fin*.35)&(x<fin*.8)].mean(0) if (k&(x>fin*.35)&(x<fin*.8)).any() else J[2]; l=(P-axe)@lat; h=(P-axe)@up(e[2]); demi=(.0083 if d=='thumb' else .0066)*g_; Lo=(.0150 if d=='thumb' else .0122)*g_; u=(fin-.0010*g_-x)/Lo; bord=np.maximum(np.abs(l)/demi,np.where(u>.55,np.sqrt(np.clip((u-.55)/.45,0,None)**2+(l/demi*.80)**2),0)); bord=np.maximum(bord,np.where(u<0,1-u*6,0)); de_=k&(h>0)&(u<1.6)
            on=np.clip((1.02-bord)/.12,0,1)*de_; creux=bosse_(bord-1.10,.13)*de_; D+=on*.00035*g_-creux*.00060*g_; ongle=np.maximum(ongle,on); plim*=1-np.clip(on+creux,0,1)
        for i,m in enumerate(mcp):      # les tendons, du poignet à chaque doigt
            a=nz_(m-poignet); r=P-poignet; x=r@a; L_=np.linalg.norm(m-poignet); lat=np.linalg.norm(r-x[:,None]*a-((r-x[:,None]*a)@dos)[:,None]*dos,axis=1); D+=.0011*ech*bosse_(lat,.0034*ech)*np.clip(N_@dos*1.6-.4,0,1)*np.clip(W[f'hand_{c}'],0,1)*np.clip(x/L_*2.2-.35,0,1)*np.clip((1.02-x/L_)*5,0,1)
    me.vertices.foreach_set('co',(P+N_*D[:,None]).astype('f4').ravel())
    for a,v in(('main_',main),('ongle',ongle),('pli',pli),('plim',plim)): (me.attributes.get(a) or me.attributes.new(a,'FLOAT','POINT')).data.foreach_set('value',v.astype('f4'))
    me.update()
def _matiere(m,dur=1.):
    m=m.copy(); t=m.node_tree; p=t.nodes['Principled BSDF']; at=lambda a:(lambda q:(setattr(q,'attribute_name',a),q.outputs['Fac'])[1])(t.nodes.new('ShaderNodeAttribute')); ma,on,x,pm=(at(a) for a in('main_','ongle','pli','plim')); f=lambda op,a,b:mth(t,op,a,b); b=p.inputs['Base Color']; k0=b.links[0].from_socket
    # (tout se règle sur le teint de chacun : on multiplie sa peau, on ne la peint pas)
    te=lambda f_,k,c:mixc(t,f_,k,tuple(1-(1-x)*dur for x in c),'MULTIPLY'); k=te(1.,k0,TEINT); k=te(plage(t,bruitr(t,34,5,rug=.6),.42,.68,0,.75),k,(.80,.55,.48)); k=te(plage(t,bruitr(t,110,4,rug=.7),.52,.74,0,.55),k,(.86,.74,.68)); k=te(f('MULTIPLY',pm,.80),k,(.86,.56,.50))
    s=t.nodes.new('ShaderNodeMath'); s.operation='SINE'; L(t,f('ADD',f('MULTIPLY',x,2.9),f('MULTIPLY',bruitr(t,260,3),4.2)),s.inputs[0]); pl=f('MULTIPLY',plage(t,s.outputs[0],-.95,-.30,1,0),pm); k=te(f('MULTIPLY',pl,.80),k,(.42,.24,.20)); cr=t.nodes.new('ShaderNodeAmbientOcclusion'); cr.inputs['Distance'].default_value=.010; cr.samples=8; k=te(plage(t,cr.outputs['AO'],0,.85,.85,0),k,(.26,.15,.12))
    ong=te(1.,k0,(1.12,1.16,1.18)); ong=te(plage(t,bruitr(t,70,2),.3,.7,.30,0),ong,(.75,.68,.62)); k=mixc(t,f('MULTIPLY',on,.80),k,ong); L(t,mixc(t,ma,k0,k),b)
    r=p.inputs['Roughness']; r0=r.links[0].from_socket if r.links else r.default_value; r1=f('SUBTRACT',plage(t,bruitr(t,60,4),.3,.7,.60,.42),f('MULTIPLY',on,.20)); q=t.nodes.new('ShaderNodeMix'); q.data_type='FLOAT'; L(t,ma,q.inputs[0]); L(t,r0,q.inputs[2]) if not isinstance(r0,float) else setattr(q.inputs[2],'default_value',r0); L(t,r1,q.inputs[3]); L(t,q.outputs[0],r)
    nu=f('SUBTRACT',1.,on); h=f('ADD',f('MULTIPLY',f('SUBTRACT',0.,pl),1.),f('MULTIPLY',f('MULTIPLY',plage(t,cellules(t,460,'DISTANCE_TO_EDGE'),0,.22,0,1),nu),.24)); h=f('ADD',h,f('MULTIPLY',f('MULTIPLY',bruitr(t,240,5,rug=.7),nu),.30)); h=f('MULTIPLY',h,ma); bu=t.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.85; bu.inputs['Distance'].default_value=.00075; L(t,h,bu.inputs['Height']); n=p.inputs['Normal']
    if n.links: L(t,n.links[0].from_socket,bu.inputs['Normal'])
    L(t,bu.outputs[0],n); return m
def mains_fines(A,nom='',niveau=2):
    if 'B' not in A: return      # (une bête sans mains)
    rentrer(A)
    B=A['B']; ech=np.linalg.norm(np.array(B['middle_01_l'][0])-np.array(B['hand_l'][0]))/.128
    for o in A['O']:
        if o.type!='MESH' or 'index_03_l' not in o.vertex_groups or not any('chair' in m.name or 'peau' in m.name for m in o.data.materials if m): continue
        for m in o.modifiers:
            if m.type=='SUBSURF': m.levels=m.render_levels=0
        s=o.modifiers.new('fin','SUBSURF'); s.levels=s.render_levels=niveau if len(o.data.vertices)<40000 else niveau-1      # (un torse nu sculpté est déjà découpé fin)
        with bpy.context.temp_override(object=o,active_object=o,selected_objects=[o]): bpy.ops.object.modifier_move_to_index(modifier='fin',index=0); bpy.ops.object.modifier_apply(modifier='fin')
        _forme(o,B,ech)
        for i,m in enumerate(o.data.materials): o.data.materials[i]=_matiere(m,DOUX.get(nom,1. if nom.startswith('nor-') else .75))
        print('mains',o.name,len(o.data.vertices),'ech',round(float(ech),3))
def rentrer(A,creux=.014,portee=.07):
    """la peau qu'un vêtement couvre au repos rentre un peu : bras plié, elle ne perce plus la manche"""
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    dg=bpy.context.evaluated_depsgraph_get(); arm=A['arm']; pos=arm.data.pose_position; arm.data.pose_position='REST'; bpy.context.view_layer.update(); dg.update(); Pe=[]; Ve=[]; Fa=[]
    for o in A['O']:
        if o.type!='MESH' or o.hide_render: continue
        nu=any(m and('chair' in m.name or 'peau' in m.name) for m in o.data.materials) and 'index_03_l' in o.vertex_groups
        if nu: Pe.append(o); continue
        e=o.evaluated_get(dg); me=e.to_mesh(); k=len(Ve); Ve+=[o.matrix_world@v.co for v in me.vertices]; Fa+=[tuple(i+k for i in f.vertices) for f in me.polygons]; e.to_mesh_clear()
    arm.data.pose_position=pos; bpy.context.view_layer.update()
    if not Fa: return
    T=BVHTree.FromPolygons(Ve,Fa)
    for o in Pe:
        G={g.index for g in o.vertex_groups if g.name.startswith(('hand_','thumb_','index_','middle_','ring_','pinky_','head','neck'))}; n=0
        for v in o.data.vertices:
            if sum(g.weight for g in v.groups if g.group in G)>.15: continue
            d=v.normal.normalized(); h=T.ray_cast(v.co+d*.0005,d,portee)
            if h[0] is None: continue
            # (couverte pour de bon : l'étoffe est là aussi un peu à côté — un bord de manche garde son bras)
            t=d.orthogonal().normalized(); w=d.cross(t)
            if all(T.ray_cast(v.co+q*.02,d,portee+.03)[0] is not None for q in(t,-t,w,-w)): v.co=v.co-d*creux; n+=1
        o.data.update(); print('rentrée',o.name,n,'sur',len(o.data.vertices))
