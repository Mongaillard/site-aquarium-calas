# morts_matieres.py : les matières des Morts-vivants — l'os craquelé et sale, la peau séchée, le fer rouillé, l'étoffe en lambeaux, la lueur verte
from boreens import *
import ossements
OS_C=(.250,.172,.095); VERT=(.10,.95,.30)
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
    kd=ramp(t,n,[(.35,(.30,.200,.085)),(.60,(.50,.375,.195))]); kd=mixc(t,plage(t,cr,.02,.40,0,.85),kd,(.13,.070,.030)); k=mixc(t,de,k,kd)
    fb=bruitr(t,30,5,(1,1,.22),rug=.7); kp=ramp(t,fb,[(.32,(.060,.026,.014)),(.52,(.165,.082,.046)),(.72,(.30,.170,.100))]); kp=mixc(t,plage(t,cr,.05,.45,0,.8),kp,(.025,.012,.008)); k=mixc(t,plage(t,pe,.35,.65,0,1),k,kp)
    L(t,k,p.inputs['Base Color']); L(t,mixc(t,de,ramp(t,n,[(.3,(.74,)*3),(.7,(.52,)*3)]),(.34,)*3),p.inputs['Roughness'])
    h=math_(t,'ADD',math_(t,'MULTIPLY',tr,-1.),math_(t,'MULTIPLY',fz,-.8)); no_dent=math_(t,'SUBTRACT',1.,de); relief(t,p,(math_(t,'MULTIPLY',h,no_dent),.75,.0022),(math_(t,'MULTIPLY',n,no_dent),.40,.005),(fin,.22,.0016),(math_(t,'MULTIPLY',fb,pe),.8,.004)); return m
def lueur_(nom='lueur',c=VERT,f=6.): m,t,p=nt(nom); p.inputs['Base Color'].default_value=(0,0,0,1); p.inputs['Emission Color'].default_value=(*c,1); p.inputs['Emission Strength'].default_value=f; return m
def halo_(nom='halo',c=VERT,f=.55,dur=3.4):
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
