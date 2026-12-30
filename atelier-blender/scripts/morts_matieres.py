# morts_matieres.py : les matières des Morts-vivants — l'os craquelé et sale, la peau séchée, le fer rouillé, l'étoffe en lambeaux, la lueur verte
from boreens import *
import ossements
OS_C=(.235,.160,.088); VERT=(.10,.95,.30)
def attr_(t,n,s='Fac'): a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name=n; return a.outputs[s]
def math_(t,op,a,b=None):
    m=t.nodes.new('ShaderNodeMath'); m.operation=op
    for i,q in enumerate((a,b)):
        if q is None: continue
        if hasattr(q,'links') or hasattr(q,'node'): L(t,q,m.inputs[i])
        else: m.inputs[i].default_value=q
    return m.outputs[0]
def os_(nom='os',c=OS_C,sale=1.):
    """l'os : ivoire sur les arêtes, brun de terre dans les creux, piqué, fêlé ; la peau séchée et les dents ont leur teinte"""
    m,t,p=nt(nom); q=lambda f,g=1.,b=1.:(c[0]*f,c[1]*f*g,c[2]*f*b); n=bruitr(t,13,6,rug=.68); fin=bruitr(t,70,4,rug=.6)
    k=ramp(t,n,[(.30,q(.52,.90,.78)),(.47,q(.95)),(.66,q(1.30,1.02,1.10))]); k=mixc(t,plage(t,bruitr(t,5.5,5,rug=.7),.50,.70,0,.60*sale),k,q(.42,.80,.62))
    pi_=cellules(t,120,'F1'); tr=math_(t,'MULTIPLY',plage(t,pi_,.10,.26,1,0),plage(t,bruitr(t,17,3),.50,.62,0,1)); k=mixc(t,math_(t,'MULTIPLY',tr,.75),k,q(.20,.75,.55))     # les piqûres
    fz=attr_(t,'fente'); k=mixc(t,math_(t,'MULTIPLY',fz,.92),k,q(.07,.62,.45)); nf=bruitr(t,7.5,6,rug=.62); fi=math_(t,'MULTIPLY',plage(t,math_(t,'ABSOLUTE',math_(t,'SUBTRACT',nf,.5)),0,.0045,1,0),plage(t,bruitr(t,9,3),.50,.60,0,1)); k=mixc(t,math_(t,'MULTIPLY',fi,.70),k,q(.16,.70,.5)); fz=math_(t,'ADD',fz,math_(t,'MULTIPLY',fi,.6))
    cr=attr_(t,'creux'); c2=attr_(t,'creux2'); de=attr_(t,'dent'); pe=attr_(t,'peau')
    k=mixc(t,plage(t,cr,-.10,-.50,0,.60),k,q(2.1,1.08,1.25)); k=mixc(t,plage(t,c2,-.10,.36,0,.80*sale),k,q(.22,.70,.48)); k=mixc(t,plage(t,cr,.04,.42,0,.92),k,q(.08,.60,.40))
    k=creuse(t,k,.030,.62,q(.13,.62,.42))
    kd=ramp(t,n,[(.35,(.215,.140,.060)),(.60,(.40,.300,.160))]); kd=mixc(t,plage(t,c2,-.45,.10,0,.90),kd,(.085,.045,.020)); k=mixc(t,de,k,kd)
    fb=bruitr(t,30,5,(1,1,.22),rug=.7); kp=ramp(t,fb,[(.32,(.060,.026,.014)),(.52,(.165,.082,.046)),(.72,(.30,.170,.100))]); kp=mixc(t,plage(t,cr,.05,.45,0,.8),kp,(.025,.012,.008)); k=mixc(t,plage(t,pe,.35,.65,0,1),k,kp)
    L(t,k,p.inputs['Base Color']); L(t,mixc(t,de,ramp(t,n,[(.3,(.74,)*3),(.7,(.52,)*3)]),(.34,)*3),p.inputs['Roughness'])
    h=math_(t,'ADD',math_(t,'MULTIPLY',tr,-1.),math_(t,'MULTIPLY',fz,-.8)); no_dent=math_(t,'SUBTRACT',1.,de); relief(t,p,(math_(t,'MULTIPLY',h,no_dent),.75,.0022),(math_(t,'MULTIPLY',n,no_dent),.60,.006),(fin,.40,.0018),(math_(t,'MULTIPLY',fb,pe),.8,.004)); return m
def lueur_(nom='lueur',c=VERT,f=6.): m,t,p=nt(nom); p.inputs['Base Color'].default_value=(0,0,0,1); p.inputs['Emission Color'].default_value=(*c,1); p.inputs['Emission Strength'].default_value=f; return m
def halo_(nom='halo',c=VERT,f=.16,dur=3.4):
    """une boule de lumière sans bord : pleine au centre, rien au contour, et elle n'éclaire ni ne cache rien"""
    m=bpy.data.materials.new(nom); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; o=N('ShaderNodeOutputMaterial'); e=N('ShaderNodeEmission'); tr=N('ShaderNodeBsdfTransparent'); ad=N('ShaderNodeAddShader'); mx=N('ShaderNodeMixShader'); lp=N('ShaderNodeLightPath'); lw=N('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5
    k=math_(t,'MULTIPLY',math_(t,'POWER',math_(t,'SUBTRACT',1.,lw.outputs['Facing']),dur),f); e.inputs[0].default_value=(*c,1); t.links.new(k,e.inputs[1]); t.links.new(tr.outputs[0],ad.inputs[0]); t.links.new(e.outputs[0],ad.inputs[1]); t.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); t.links.new(tr.outputs[0],mx.inputs[1]); t.links.new(ad.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],o.inputs[0]); return m
def charge(nom,mat,T_=None,peu=None):
    """un os sculpté (perso/os-<nom>.npz) devenu objet, ses attributs avec lui"""
    d=np.load(f'{ossements.SORTIE}/os-{nom}.npz'); me=bpy.data.meshes.new('os'); me.from_pydata([],[],[]); P=d['P'].astype('f4'); F=d['F']; me.vertices.add(len(P)); me.vertices.foreach_set('co',P.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,3)); me.polygons.foreach_set('loop_total',np.full(len(F),3)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
    for k in('creux','creux2','dent','peau','fente'): a=me.attributes.new(k,'FLOAT','POINT'); a.data.foreach_set('value',d[k] if k in d else np.zeros(len(P),'f4'))
    a=me.attributes.new('repos','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',P.ravel()); me.materials.append(mat); o=bpy.data.objects.new('os',me); bpy.context.scene.collection.objects.link(o)
    if T_ is not None: o.data.transform(T_)
    return o
# ---- les étoffes en lambeaux : l'attribut « dech » porte (place le long du bord, distance à ce bord, distance au bord de côté), en mètres
def dech_(o,Q): o.data.attributes.new('dech','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.asarray(Q,'f4').ravel()); return o
def dechire_(m,prof=.10,bande_=.055,trous=1.,graine=0.,cote=.0,effile=1.,large=.0):
    """l'étoffe s'arrête en lambeaux : des langues inégales, des fils qui pendent, des trous ; le bord est sale et râpé. (Taillé dans la matière : le bord reste net à toutes les tailles)"""
    t=m.node_tree; p=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED'); s=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,attr_(t,'dech','Vector'),s.inputs[0]); u,h,c=s.outputs
    def br(a,b,z,det=2.,rug=.55): v=t.nodes.new('ShaderNodeCombineXYZ'); L(t,math_(t,'MULTIPLY',u,a),v.inputs[0]); L(t,math_(t,'MULTIPLY',h,b),v.inputs[1]); v.inputs[2].default_value=z+graine; n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1.; n.inputs['Detail'].default_value=det; n.inputs['Roughness'].default_value=rug; L(t,v.outputs[0],n.inputs['Vector']); return n.outputs[0]
    g=br(1/bande_,2.,3.1,1.5); zg=math_(t,'PINGPONG',math_(t,'ADD',math_(t,'MULTIPLY',u,1/bande_),math_(t,'MULTIPLY',br(.45/bande_,1.,7.7),3.)),.5)      # des langues en dents, jamais les mêmes
    E=math_(t,'ADD',math_(t,'MULTIPLY',plage(t,g,.32,.68,0,1),prof*.62),math_(t,'MULTIPLY',zg,prof*1.05)); E=math_(t,'ADD',E,math_(t,'MULTIPLY',math_(t,'SUBTRACT',br(120.,22.,1.3,3.,.7),.5),.030*effile)); E=math_(t,'ADD',E,math_(t,'MULTIPLY',plage(t,br(420.,5.,9.2,1.),.56,.74,0,-1),.020*effile))
    if large: E=math_(t,'ADD',E,math_(t,'MULTIPLY',plage(t,br(5.2,.4,6.3,1.5),.42,.68,0,1),large))     # et par endroits, un grand morceau manque
    d=math_(t,'SUBTRACT',h,E)
    if cote: e2=math_(t,'MULTIPLY',plage(t,br(3.,1/bande_*.7,5.5,3.),.36,.70,0,1),cote); d=math_(t,'MINIMUM',d,math_(t,'SUBTRACT',c,math_(t,'ADD',e2,math_(t,'MULTIPLY',math_(t,'SUBTRACT',br(30.,130.,2.3,3.,.7),.5),.014))))
    if trous: tr=br(24.,13.,4.4,4.,.62); se=plage(t,h,prof*.5,prof*3.2,.585,.585+.13/max(trous,.3)); d2=math_(t,'MULTIPLY',math_(t,'SUBTRACT',se,tr),.10); d=math_(t,'MINIMUM',d,d2)
    b=p.inputs['Base Color']; av=b.links[0].from_socket if b.links else None
    if av is None: r=t.nodes.new('ShaderNodeRGB'); r.outputs[0].default_value=b.default_value; av=r.outputs[0]
    L(t,mixc(t,plage(t,d,.0,.016,.85,0),av,mixc(t,1.,av,(.30,.26,.22),'MULTIPLY')),b)
    o=next(x for x in t.nodes if x.type=='OUTPUT_MATERIAL'); tr_=t.nodes.new('ShaderNodeBsdfTransparent'); mx=t.nodes.new('ShaderNodeMixShader'); L(t,math_(t,'GREATER_THAN',d,0.),mx.inputs[0]); L(t,tr_.outputs[0],mx.inputs[1]); L(t,p.outputs[0],mx.inputs[2]); L(t,mx.outputs[0],o.inputs['Surface']); return m
def sale_(m,k=.6,c=(.055,.036,.020),bas=None):
    """la terre et la moisissure sur une étoffe ou un métal"""
    t=m.node_tree; p=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED'); b=p.inputs['Base Color']; av=b.links[0].from_socket; w=math_(t,'MULTIPLY',plage(t,bruitr(t,8.5,6,rug=.70),.47,.66,0,1),k); w=math_(t,'MAXIMUM',w,math_(t,'MULTIPLY',plage(t,bruitr(t,34,4,rug=.7),.56,.70,0,1),k*.8)); L(t,mixc(t,w,av,c),b); return m
def rouille_(nom='rouille',c=(.115,.105,.10),k=1.,rug=.52,martele=.5,use=.55):
    """un fer noirci, mangé de rouille par plaques, piqué, le fil encore clair"""
    m,t,p=nt(nom); n=bruitr(t,10,6,rug=.70); f=bruitr(t,42,5,rug=.72); fe=ramp(t,n,[(.30,tuple(x*.38 for x in c)),(.55,c),(.75,tuple(x*1.7 for x in c))]); ro=ramp(t,f,[(.30,(.045,.014,.006)),(.50,(.165,.050,.016)),(.66,(.32,.115,.030)),(.80,(.44,.19,.055))])
    w=math_(t,'ADD',math_(t,'MULTIPLY',n,.62),math_(t,'MULTIPLY',f,.38)); w=plage(t,w,.52-.10*k,.60-.06*k,0,1); k_=mixc(t,w,fe,ro); k_=usure(t,k_,(.40,.36,.32),use); L(t,creuse(t,k_,.030,.85,(.020,.010,.006)),p.inputs['Base Color'])
    L(t,plage(t,w,0,1,.95,.10),p.inputs['Metallic']); L(t,plage(t,w,0,1,rug*.78,.92),p.inputs['Roughness']); relief(t,p,(cellules(t,26,'SMOOTH_F1'),martele,.006),(math_(t,'MULTIPLY',f,w),.75,.0035)); return m
def feu_(nom='feu',c=(.06,.85,.22),coeur=(.62,1.,.66),f=1.6,dur=1.3,plein=.92):
    """une langue de feu ou de fumée : opaque au cœur, fondue au bord ; elle se voit aussi sur un fond vide"""
    m=bpy.data.materials.new(nom); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; o=N('ShaderNodeOutputMaterial'); e=N('ShaderNodeEmission'); tr=N('ShaderNodeBsdfTransparent'); mx=N('ShaderNodeMixShader'); lp=N('ShaderNodeLightPath'); lw=N('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5
    k=math_(t,'POWER',math_(t,'SUBTRACT',1.,lw.outputs['Facing']),dur); r=N('ShaderNodeRGB'); r.outputs[0].default_value=(*c,1); t.links.new(mixc(t,plage(t,k,.45,.95,0,1),r.outputs[0],coeur),e.inputs[0]); e.inputs[1].default_value=f; t.links.new(math_(t,'MULTIPLY',math_(t,'MULTIPLY',k,plein),lp.outputs['Is Camera Ray']),mx.inputs[0]); t.links.new(tr.outputs[0],mx.inputs[1]); t.links.new(e.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],o.inputs[0]); return m
def fumee_(m,z0=.06,z1=.62,c=(.16,.30,.72),lueur=.35):
    """l'étoffe d'un spectre : vers le bas elle pâlit, s'éclaire et se défait en fumée (attribut dech : la distance au bord du bas)"""
    t=m.node_tree; p=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED'); s=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,attr_(t,'dech','Vector'),s.inputs[0]); h=s.outputs[1]; n=bruitr(t,5.5,5,(1.,1.,.42),.62); h2=math_(t,'ADD',h,math_(t,'MULTIPLY',math_(t,'SUBTRACT',n,.5),.62)); a=plage(t,h2,z0,z1,0,1); q=plage(t,h2,z0,z1*1.25,1,0)
    b=p.inputs['Base Color']; av=b.links[0].from_socket; k=mixc(t,math_(t,'MULTIPLY',q,.85),av,c); L(t,k,b); L(t,k,p.inputs['Emission Color']); L(t,math_(t,'MULTIPLY',q,lueur),p.inputs['Emission Strength'])
    o=next(x for x in t.nodes if x.type=='OUTPUT_MATERIAL'); s0=o.inputs['Surface'].links[0].from_socket; tr=t.nodes.new('ShaderNodeBsdfTransparent'); mx=t.nodes.new('ShaderNodeMixShader'); L(t,a,mx.inputs[0]); L(t,tr.outputs[0],mx.inputs[1]); L(t,s0,mx.inputs[2]); L(t,mx.outputs[0],o.inputs['Surface']); return m
