import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from commun import *
import bmesh, numpy as np, random
from math import pi,sin,cos,tau
V=mathutils.Vector; M=mathutils.Matrix
def nt(nom):
    m=bpy.data.materials.new(nom); 
    try: m.use_nodes=True
    except Exception: pass
    t=m.node_tree; return m,t,t.nodes['Principled BSDF']
def L(t,a,b): t.links.new(a,b)
def bruit(t,ech,detail=4,coord='Object',rug=.6):
    c=t.nodes.new('ShaderNodeTexCoord'); n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=ech; n.inputs['Detail'].default_value=detail; n.inputs['Roughness'].default_value=rug; L(t,c.outputs[coord],n.inputs['Vector']); return n
def plage(t,sock,a,b,c,d):
    r=t.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value=a; r.inputs[2].default_value=b; r.inputs[3].default_value=c; r.inputs[4].default_value=d; L(t,sock,r.inputs[0]); return r.outputs[0]
def metal(nom,coul,rug,ech=30,bosse=.05,biseau=.0015,coord='Object'):
    m,t,p=nt(nom); p.inputs['Base Color'].default_value=(*coul,1); p.inputs['Metallic'].default_value=1
    n=bruit(t,ech,coord=coord); L(t,plage(t,n.outputs[0],.3,.7,rug*.75,rug*1.4),p.inputs['Roughness'])
    n2=bruit(t,ech*1.2,coord=coord); b=t.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=bosse; b.inputs['Distance'].default_value=.004; L(t,n2.outputs[0],b.inputs['Height'])
    bv=t.nodes.new('ShaderNodeBevel'); bv.samples=4; bv.inputs['Radius'].default_value=biseau; L(t,bv.outputs[0],b.inputs['Normal']); L(t,b.outputs[0],p.inputs['Normal'])
    ao=t.nodes.new('ShaderNodeAmbientOcclusion'); ao.samples=4; ao.inputs['Distance'].default_value=.025; mx=t.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MIX'
    L(t,plage(t,ao.outputs['AO'],.35,.85,0,1),mx.inputs[0]); mx.inputs[6].default_value=(coul[0]*.12,coul[1]*.10,coul[2]*.08,1); mx.inputs[7].default_value=(*coul,1); L(t,mx.outputs[2],p.inputs['Base Color'])
    return m
def objet(nom,verts,faces,mat,lisse=True):
    me=bpy.data.meshes.new(nom); me.from_pydata([tuple(v) for v in verts],[],faces); me.validate(); o=bpy.data.objects.new(nom,me); bpy.context.collection.objects.link(o); me.materials.append(mat)
    if lisse: 
        for f in me.polygons: f.use_smooth=True
    return o
def tour(nom,prof,mat,n=128):   # profil (r, y) tourné autour de Y
    vs=[];fs=[]
    for i in range(n):
        a=tau*i/n
        for r,y in prof: vs.append((r*cos(a),y,r*sin(a)))
    k=len(prof)
    for i in range(n):
        for j in range(k-1): fs.append((i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+j+1,i*k+j+1))
    return objet(nom,vs,fs,mat)
def tube(nom,pts,rayon,mat,ferme=False,res=6):
    c=bpy.data.curves.new(nom,'CURVE'); c.dimensions='3D'; c.bevel_depth=rayon if not callable(rayon) else 1; c.bevel_resolution=res; s=c.splines.new('POLY'); s.points.add(len(pts)-1)
    for i,p in enumerate(pts): s.points[i].co=(*p,1); s.points[i].radius=1 if not callable(rayon) else rayon(i/(len(pts)-1))
    s.use_cyclic_u=ferme; s.use_smooth=True; o=bpy.data.objects.new(nom,c); bpy.context.collection.objects.link(o); c.materials.append(mat); return o
def plaque(nom,polys,ep,biseau,mat,forme):   # contours 2D extrudés, posés sur une surface par forme(x,z)->y
    vs=[];fs=[];o=None
    c=bpy.data.curves.new(nom,'CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=ep; c.bevel_depth=biseau; c.bevel_resolution=2
    for P in polys:
        s=c.splines.new('POLY'); s.points.add(len(P)-1); s.use_cyclic_u=True
        for i,(x,z) in enumerate(P): s.points[i].co=(x,z,0,1)
    t=bpy.data.objects.new(nom,c); bpy.context.collection.objects.link(t); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(t.evaluated_get(dg)); bpy.data.objects.remove(t)
    bm=bmesh.new(); bm.from_mesh(me); 
    bmesh.ops.triangulate(bm,faces=bm.faces); bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.02],cuts=2)
    for v in bm.verts: x,z,h=v.co; v.co=(x,forme(x,z)-h,z)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); me.materials.clear(); me.materials.append(mat); o=bpy.data.objects.new(nom,me); bpy.context.collection.objects.link(o); return o
def densifie(P,pas=.006):
    R=[]
    for i in range(len(P)):
        a,b=V(P[i]),V(P[(i+1)%len(P)]); n=max(1,int((b-a).length/pas)); R+=[tuple(a.lerp(b,k/n)) for k in range(n)]
    return R
DECAL=-.004
TRIDENT=[(-.010,-.105),(.010,-.105),(.010,.000),(.038,.006),(.052,.024),(.056,.050),(.056,.072),(.066,.070),(.050,.108),(.034,.070),(.043,.072),(.042,.050),(.036,.032),(.022,.022),(.011,.022),(.011,.085),(.022,.082),(.0,.130),(-.022,.082),(-.011,.085),(-.011,.022),(-.022,.022),(-.036,.032),(-.042,.050),(-.043,.072),(-.034,.070),(-.050,.108),(-.066,.070),(-.056,.072),(-.056,.050),(-.052,.024),(-.038,.006),(-.010,.0)]

def bouclier(mats):
    acier,or_,email,cuir,gemme=mats; R=.225
    def dome(x,z):
        r=min((x*x+z*z)**.5/R,1); return -.052*(1-r**2.2)-.010
    O=[]
    prof=[(r,dome(r,0)) for r in np.linspace(.0005,R*.985,28)]; O.append(tour('b_face',prof,email))
    O.append(tour('b_dos',[(r,dome(r,0)+.010) for r in np.linspace(R*.985,.0005,16)],cuir))
    O.append(tour('b_bord',[(R*.90,dome(R*.90,0)-.001),(R*.905,dome(R*.905,0)-.0055),(R*.925,-.020),(R*.96,-.0215),(R*.99,-.0205),(R*1.012,-.014),(R*1.018,-.004),(R*1.008,.005),(R*.98,.007),(R*.95,.003)],or_,160))
    O.append(tour('b_filet',[(R*.655,dome(R*.655,0)+.001),(R*.66,dome(R*.66,0)-.0042),(R*.675,dome(R*.675,0)-.0052),(R*.69,dome(R*.69,0)-.0042),(R*.695,dome(R*.695,0)+.001)],or_,160))
    # clous
    vs=[]
    for i in range(20):
        a=tau*i/20; bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=.0062,location=(R*.957*cos(a),-.0205,R*.957*sin(a))); o=bpy.context.object; o.scale=(1,.7,1); o.data.materials.append(acier); [setattr(f,'use_smooth',True) for f in o.data.polygons]; O.append(o)
    # grecque : frise de méandres entre filet et bord
    n=18; r0,r1=R*.725,R*.87; m=[(0,0),(0,1),(.80,1),(.80,.28),(.40,.28),(.40,.62),(.56,.62)]
    for i in range(n):
        pts=[]
        for j in range(len(m)-1):
            for k in range(6): 
                u=m[j][0]+(m[j+1][0]-m[j][0])*k/6; w=m[j][1]+(m[j+1][1]-m[j][1])*k/6; pts.append((u,w))
        pts.append(m[-1]); Q=[]
        for u,w in pts:
            a=tau*(i+u*.93)/n; r=r0+(r1-r0)*w; x,z=r*cos(a),r*sin(a); Q.append((x,dome(x,z)-.0012,z))
        O.append(tube('b_grec',Q,.0024,or_,res=2))
        a0=[(r0*cos(tau*(i+q/8)/n),0,r0*sin(tau*(i+q/8)/n)) for q in range(9)]; O.append(tube('b_grec0',[(x,dome(x,z)-.0012,z) for x,_,z in a0],.0024,or_,res=2))
    e=1.0; O.append(plaque('b_trident',[densifie([(x*e,(z-.012)*e) for x,z in TRIDENT])],.0035,.0018,or_,lambda x,z:dome(x,z)-.002))
    return O

def epee(mats):
    acier,or_,email,cuir,gemme=mats; O=[]
    # lame : section losange avec gorge, effilée jusqu'à la pointe ; largeur en Y, épaisseur en X
    zs=list(np.linspace(.045,.56,40))+list(np.linspace(.565,.655,16)); vs=[];fs=[]
    sec=[(0,1),(.55,.42),(.62,.30),(.40,.16),(.36,0),(.40,-.16),(.62,-.30),(.55,-.42),(0,-1),(-.55,-.42),(-.62,-.30),(-.40,-.16),(-.36,0),(-.40,.16),(-.62,.30),(-.55,.42)]
    for z in zs:
        t=(z-.045)/.61; w=.031*(1-.30*t) if z<=.56 else .031*(1-.30*(.515/.61))*max(0.02,(1-((z-.56)/.095)**1.35)); ep=.0072*(1-.45*t); g=1 if z<.42 else max(0,1-(z-.42)/.06)
        for sx,sy in sec:
            if abs(sy)<.35: sx=(sx*g+(1-g)*np.sign(sx)*(1-abs(sy)*1.05)*.95)
            vs.append((sx*ep,sy*w,z))
    k=len(sec)
    for i in range(len(zs)-1):
        for j in range(k): fs.append((i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j))
    lame=objet('e_lame',vs,fs,acier); O.append(lame)
    # garde courbée, bouts en volute
    pts=[(0,.108*u,.030+.030*abs(u)**2.2) for u in np.linspace(-1,1,41)]; O.append(tube('e_garde',pts,lambda t:.0085+.006*abs(2*t-1)**4+.004*(1-min(1,abs(2*t-1)*4)),or_))
    for s in(-1,1):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,radius=.0155,location=(0,.110*s,.061)); o=bpy.context.object; o.data.materials.append(or_); [setattr(f,'use_smooth',True) for f in o.data.polygons]; O.append(o)
    for s in(-1,1):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,radius=.011,location=(.011*s,0,.030)); o=bpy.context.object; o.scale=(.6,1,1); o.data.materials.append(gemme); [setattr(f,'use_smooth',True) for f in o.data.polygons]; O.append(o)
    O.append(tube('e_fusee',[(0,0,z) for z in np.linspace(-.088,.028,30)],lambda t:.0125+.0025*sin(pi*t),cuir))
    O.append(tube('e_fil',[(cos(a)*.0148,sin(a)*.0148,-.085+.108*a/(tau*11)) for a in np.linspace(0,tau*11,400)],.0011,or_,res=2))
    def T(prof,z0):
        o=tour('e_pom',prof,or_,48); o.rotation_euler=(pi/2,0,0); o.location=(0,0,z0); return o
    O.append(T([(.0005,.030),(.010,.029),(.019,.022),(.0235,.010),(.0235,0),(.019,-.010),(.012,-.016),(.0005,-.017)],-.105))
    return O

def attache(O,mat): 
    e=bpy.data.objects.new('_att',None); bpy.context.collection.objects.link(e)
    for o in O: o.parent=e
    e.matrix_world=mat; return e

def panache(mat_poil,mat_or,mat_acier,Mtete,n=15000,graine=3):
    rng=np.random.default_rng(graine)
    C=[(-.128,1.585),(-.075,1.640),(.0,1.662),(.070,1.632),(.118,1.560),(.150,1.470),(.185,1.375),(.225,1.285)]   # (y,z) du porte-cimier
    def spl(u):
        P=[C[0]]+C+[C[-1]]; q=np.clip(u,0,.99999)*(len(C)-1); i=int(q); t=q-i; a,b,c,d=[np.array(P[i+k]) for k in range(4)]
        return .5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3)
    def tan(u): 
        v=spl(min(u+.01,1))-spl(max(u-.01,0)); return v/np.linalg.norm(v)
    K=11; pts=np.zeros((n,K,3)); ray=np.zeros((n,K))
    nt_=620; mu=rng.random(nt_); ml=rng.uniform(-1,1,nt_); mlen=rng.uniform(.86,1.10,nt_); me=rng.uniform(-.5,.5,nt_)
    for i in range(n):
        g=rng.integers(nt_); u=np.clip(mu[g]+rng.normal(0,.010),0,1); la=np.clip(ml[g]+rng.normal(0,.10),-1,1); T=tan(u); N=np.array([-T[1],T[0]]); 
        if N[1]<0 and u<.55: N=-N
        if u>=.55 and N[0]<0: N=-N
        L0=(.090+.085*sin(pi*min(1,u*1.15))**1.0+.10*u**2)*mlen[g]*rng.uniform(.93,1.03)
        base=spl(u); d0=N*(1-.10)+T*.35; d0/=np.linalg.norm(d0); d1=T*(.55+.5*u)+N*(.62-.35*u)+np.array([0,-.28*u]); d1/=np.linalg.norm(d1)
        p=np.array(base,float); x=la*.016; dx=la*.055+me[g]*.02; ph=rng.uniform(0,6.28)
        for k in range(K):
            t=k/(K-1); pts[i,k]=(x+rng.normal(0,.0004),p[0],p[1]); ray[i,k]=.00085*(1-t**3*.85)
            dd=d0*(1-t)+d1*t; dd/=np.linalg.norm(dd); st=L0/(K-1); p=p+dd*st+N*.0010*sin(ph+t*7); x+=dx*st*(1-.6*t)*4*(.4+.6*t)*.8
    hc=bpy.data.hair_curves.new('panache'); hc.add_curves([K]*n); hc.attributes['position'].data.foreach_set('vector',pts.reshape(-1).astype(np.float32))
    r=hc.attributes.get('radius') or hc.attributes.new('radius','FLOAT','POINT'); r.data.foreach_set('value',ray.reshape(-1).astype(np.float32)); hc.materials.append(mat_poil)
    o=bpy.data.objects.new('panache',hc); bpy.context.collection.objects.link(o); O=[o]
    # porte-cimier : une arête d'or, deux filets
    arc=[(0,*spl(u)) for u in np.linspace(0,1,70)]
    for dx in(-.0135,.0135): O.append(tube('p_filet',[(dx,y,z) for _,y,z in arc],.0052,mat_or))
    vs=[];fs=[]
    for i,u in enumerate(np.linspace(0,1,70)):
        T=tan(u); N=np.array([-T[1],T[0]]); N=N if (N[1]>0 or u>.55) else -N; c=spl(u); 
        for sx,h in((-.0135,.004),(.0135,.004),(.0135,-.006),(-.0135,-.006)): vs.append((sx,c[0]+N[0]*h,c[1]+N[1]*h))
    for i in range(69):
        for j in range(4): fs.append((i*4+j,i*4+(j+1)%4,i*4+4+(j+1)%4,i*4+4+j))
    fs+=[(0,1,2,3),(279,278,277,276)]; O.append(objet('p_ame',vs,fs,mat_or,False))
    # pied : relie le porte-cimier au casque
    for y,z0,z1 in((-.105,1.545,1.612),(-.045,1.560,1.650),(.0,1.520,1.655)): O.append(tube('p_pied',[(0,y+.012*(1-t),z0+(z1-z0)*t) for t in np.linspace(0,1,8)],lambda t:.013-.004*sin(pi*t),mat_or))
    for ob in O: ob.matrix_world=Mtete
    return O

def corps(o):
    me=o.data; bm=bmesh.new(); bm.from_mesh(me); 
    # retire l'ancien panache (pose de base, repère local Z-haut)
    sup=[]
    for f in bm.faces:
        c=f.calc_center_median(); y,z=c.y,c.z
        if (z>1.10 and y>max(.145+(1.42-z)*.47,.06 if z>1.42 else -9)) or (z>1.592 and y>-.075): sup.append(f)
    print('faces retirées',len(sup)); bmesh.ops.delete(bm,geom=sup,context='FACES'); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); 
    bm.to_mesh(me); bm.free(); [setattr(f,'use_smooth',True) for f in me.polygons]
    if me.has_custom_normals:
        bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.mesh.customdata_custom_splitnormals_clear()
    bm=bmesh.new(); bm.from_mesh(me); cr=bm.edges.layers.float.get('crease_edge') or bm.edges.layers.float.new('crease_edge')
    for e in bm.edges:
        if len(e.link_faces)==2:
            a=math.degrees(e.calc_face_angle(0)); e[cr]=min(.85,max(0,(a-24)/40))
        else: e[cr]=1
    bm.to_mesh(me); bm.free()
    s=o.modifiers.new('sub','SUBSURF'); s.levels=s.render_levels=2
def mat_corps():
    m,t,p=nt('champion_pbr'); 
    def img(f,nc=False):
        n=t.nodes.new('ShaderNodeTexImage'); n.image=bpy.data.images.load(f'{S}/tex/{f}.png'); n.interpolation='Cubic'
        if nc: n.image.colorspace_settings.name='Non-Color'
        return n
    c,o,r,k=img('couleur'),img('orm',1),img('relief',1),img('masques',1); so=t.nodes.new('ShaderNodeSeparateColor'); L(t,o.outputs[0],so.inputs[0]); sk=t.nodes.new('ShaderNodeSeparateColor'); L(t,k.outputs[0],sk.inputs[0])
    def math(op,a,b=None,cl=False):
        n=t.nodes.new('ShaderNodeMath'); n.operation=op; n.use_clamp=cl
        for i,v in enumerate((a,b)):
            if v is None: continue
            if isinstance(v,(int,float)): n.inputs[i].default_value=v
            else: L(t,v,n.inputs[i])
        return n.outputs[0]
    def mix(f,a,b,mode='MIX'):
        n=t.nodes.new('ShaderNodeMix'); n.data_type='RGBA'; n.blend_type=mode
        (L(t,f,n.inputs[0]) if not isinstance(f,(int,float)) else setattr(n.inputs[0],'default_value',f))
        for i,v in((6,a),(7,b)):
            if isinstance(v,tuple): n.inputs[i].default_value=(*v,1)
            else: L(t,v,n.inputs[i])
        return n.outputs[2]
    ao=t.nodes.new('ShaderNodeAmbientOcclusion'); ao.samples=6; ao.inputs['Distance'].default_value=.06; creux=plage(t,ao.outputs['AO'],.38,.92,1,0)
    g=t.nodes.new('ShaderNodeNewGeometry'); arete=plage(t,g.outputs['Pointiness'],.515,.56,0,1)
    n1=bruit(t,9,6,'Generated'); n2=bruit(t,60,5,'Generated'); n3=bruit(t,220,2,'Generated')
    metalq=so.outputs[2]
    sale=math('MULTIPLY',creux,math('MULTIPLY',metalq,.94)); col=mix(sale,c.outputs[0],(.030,.022,.016))
    usure=math('MULTIPLY',math('MULTIPLY',arete,plage(t,n2.outputs[0],.4,.6,.2,1)),metalq); col=mix(math('MULTIPLY',usure,.75),col,(.80,.80,.80))
    ombre=mix(math('MULTIPLY',creux,math('MULTIPLY',sk.outputs[2],.6)),col,(.002,.008,.05)); L(t,ombre,p.inputs['Base Color'])
    L(t,metalq,p.inputs['Metallic'])
    ru=math('ADD',so.outputs[1],math('MULTIPLY',plage(t,n1.outputs[0],.3,.7,-.10,.14),metalq)); ru=math('ADD',ru,math('MULTIPLY',plage(t,n2.outputs[0],.35,.7,-.03,.08),metalq)); ru=math('ADD',ru,math('MULTIPLY',creux,.25),True); L(t,ru,p.inputs['Roughness'])
    p.inputs['Sheen Weight'].default_value=0; L(t,math('MULTIPLY',sk.outputs[2],.12),p.inputs['Sheen Weight']); p.inputs['Sheen Tint'].default_value=(.10,.22,.8,1); p.inputs['Sheen Roughness'].default_value=.45
    b1=t.nodes.new('ShaderNodeBump'); b1.inputs['Strength'].default_value=.9; b1.inputs['Distance'].default_value=.011; L(t,r.outputs[0],b1.inputs['Height'])
    b2=t.nodes.new('ShaderNodeBump'); b2.inputs['Strength'].default_value=.05; b2.inputs['Distance'].default_value=.004; L(t,n2.outputs[0],b2.inputs['Height']); L(t,b1.outputs[0],b2.inputs['Normal'])
    # trame du tissu
    tc=t.nodes.new('ShaderNodeTexCoord'); w1=t.nodes.new('ShaderNodeTexWave'); w1.inputs['Scale'].default_value=130; w1.bands_direction='X'; w2=t.nodes.new('ShaderNodeTexWave'); w2.inputs['Scale'].default_value=230; w2.bands_direction='Z'
    L(t,tc.outputs['Generated'],w1.inputs['Vector']); L(t,tc.outputs['Generated'],w2.inputs['Vector']); b3=t.nodes.new('ShaderNodeBump'); b3.inputs['Distance'].default_value=.0015; L(t,math('MULTIPLY',sk.outputs[2],.22),b3.inputs['Strength']); L(t,math('ADD',w1.outputs[1],w2.outputs[1]),b3.inputs['Height']); L(t,b2.outputs[0],b3.inputs['Normal'])
    L(t,b3.outputs[0],p.inputs['Normal']); return m

def matieres():
    acier=metal('acier',(.46,.48,.51),.22,25,.03); or_=metal('or',(.74,.42,.125),.25,40,.08); cuir=metal('cuir',(.10,.045,.02),.6,80,.4); cuir.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=0
    em,te,pe=nt('email'); n=bruit(te,14,6); r=te.nodes.new('ShaderNodeMix'); r.data_type='RGBA'; r.inputs[6].default_value=(.006,.030,.23,1); r.inputs[7].default_value=(.014,.075,.46,1); L(te,plage(te,n.outputs[0],.35,.65,0,1),r.inputs[0]); L(te,r.outputs[2],pe.inputs['Base Color']); pe.inputs['Roughness'].default_value=.42; pe.inputs['Coat Weight'].default_value=.7; pe.inputs['Coat Roughness'].default_value=.13; nb=bruit(te,45,5); b=te.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.10; b.inputs['Distance'].default_value=.004; L(te,nb.outputs[0],b.inputs['Height']); L(te,b.outputs[0],pe.inputs['Normal'])
    ge,tg,pg=nt('gemme'); pg.inputs['Base Color'].default_value=(.02,.12,.8,1); pg.inputs['Roughness'].default_value=.05; pg.inputs['Coat Weight'].default_value=1
    pl,tp,pp=nt('poil'); hi=tp.nodes.new('ShaderNodeHairInfo'); rr=tp.nodes.new('ShaderNodeValToRGB'); rr.color_ramp.elements[0].color=(.0015,.008,.085,1); rr.color_ramp.elements[1].color=(.010,.058,.42,1); mm=tp.nodes.new('ShaderNodeMath'); mm.operation='ADD'; ml=tp.nodes.new('ShaderNodeMath'); ml.operation='MULTIPLY'; ml.inputs[1].default_value=.45; mi=tp.nodes.new('ShaderNodeMath'); mi.operation='MULTIPLY'; mi.inputs[1].default_value=.55
    L(tp,hi.outputs['Random'],ml.inputs[0]); L(tp,hi.outputs['Intercept'],mi.inputs[0]); L(tp,ml.outputs[0],mm.inputs[0]); L(tp,mi.outputs[0],mm.inputs[1]); L(tp,mm.outputs[0],rr.inputs[0]); L(tp,rr.outputs[0],pp.inputs['Base Color']); pp.inputs['Roughness'].default_value=.42; pp.inputs['Specular IOR Level'].default_value=.22
    return acier,or_,em,cuir,ge,pl
def construire(apres,anim='garde',t=.1,poils=15000):
    vide(); arm,_=charge('champion',anim,t)
    for o in list(bpy.data.objects):
        if 'cosphere' in o.name: bpy.data.objects.remove(o)
    co=bpy.data.objects['personnage_corps']; ep=bpy.data.objects['accessoire_epee']; bo=bpy.data.objects['accessoire_bouclier']
    bpy.context.view_layer.update()
    if not apres: return arm,co
    Mep,Mbo=ep.matrix_world.copy(),bo.matrix_world.copy(); ep.hide_render=bo.hide_render=True
    import poing as pg0; pg0.coupe_mains(co,arm); corps(co); co.data.materials.clear(); co.data.materials.append(mat_corps())
    acier=metal('acier',(.46,.48,.51),.22,25,.03); or_=metal('or',(.74,.42,.125),.25,40,.08); cuir=metal('cuir',(.10,.045,.02),.6,80,.4); cuir.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=0
    em,te,pe=nt('email'); n=bruit(te,14,6); r=te.nodes.new('ShaderNodeMix'); r.data_type='RGBA'; r.inputs[6].default_value=(.006,.030,.23,1); r.inputs[7].default_value=(.014,.075,.46,1); L(te,plage(te,n.outputs[0],.35,.65,0,1),r.inputs[0]); L(te,r.outputs[2],pe.inputs['Base Color']); pe.inputs['Roughness'].default_value=.42; pe.inputs['Coat Weight'].default_value=.7; pe.inputs['Coat Roughness'].default_value=.13; nb=bruit(te,45,5); b=te.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.10; b.inputs['Distance'].default_value=.004; L(te,nb.outputs[0],b.inputs['Height']); L(te,b.outputs[0],pe.inputs['Normal'])
    ge,tg,pg=nt('gemme'); pg.inputs['Base Color'].default_value=(.02,.12,.8,1); pg.inputs['Roughness'].default_value=.05; pg.inputs['Coat Weight'].default_value=1
    mats=(acier,or_,em,cuir,ge); import poing as pg_
    B=bouclier(mats); E_=epee(mats)
    for o in B: o.matrix_world=Mbo@M.Translation((0,DECAL,0))@o.matrix_basis
    for o in E_: o.matrix_world=Mep@o.matrix_basis
    pg_.lie(B,arm,'LeftLowerArm'); pg_.lie(E_,arm,'RightHand'); pg_.gantelets(arm,co,mats,Mep,Mbo)
    pl,tp,pp=nt('poil'); hi=tp.nodes.new('ShaderNodeHairInfo'); rr=tp.nodes.new('ShaderNodeValToRGB'); rr.color_ramp.elements[0].color=(.0015,.008,.085,1); rr.color_ramp.elements[1].color=(.010,.058,.42,1); mm=tp.nodes.new('ShaderNodeMath'); mm.operation='ADD'; ml=tp.nodes.new('ShaderNodeMath'); ml.operation='MULTIPLY'; ml.inputs[1].default_value=.45; mi=tp.nodes.new('ShaderNodeMath'); mi.operation='MULTIPLY'; mi.inputs[1].default_value=.55
    L(tp,hi.outputs['Random'],ml.inputs[0]); L(tp,hi.outputs['Intercept'],mi.inputs[0]); L(tp,ml.outputs[0],mm.inputs[0]); L(tp,mi.outputs[0],mm.inputs[1]); L(tp,mm.outputs[0],rr.inputs[0]); L(tp,rr.outputs[0],pp.inputs['Base Color']); pp.inputs['Roughness'].default_value=.42; pp.inputs['Specular IOR Level'].default_value=.22
    pb=arm.pose.bones['Head']; Mt=arm.matrix_world@pb.matrix@pb.bone.matrix_local.inverted()@arm.matrix_world.inverted()
    pg_.lie(panache(pl,or_,acier,Mt,poils),arm,'Head'); return arm,co

def studio(c,h,fond=(.018,.024,.038)):
    sc=bpy.context.scene; w=bpy.data.worlds.new('w'); sc.world=w
    try: w.use_nodes=True
    except Exception: pass
    t=w.node_tree; bg=t.nodes['Background']; tc=t.nodes.new('ShaderNodeTexCoord'); gr=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,tc.outputs['Generated'],gr.inputs[0]); r=t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.35; r.color_ramp.elements[0].color=(.02,.018,.016,1); r.color_ramp.elements[1].position=.95; r.color_ramp.elements[1].color=(.20,.25,.34,1); mr=t.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=-1; L(t,gr.outputs[2],mr.inputs[0]); L(t,mr.outputs[0],r.inputs[0]); L(t,r.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=.55
    aire(c+V((-1.5,-1.7,1.5))*h,c+V((0,0,.1))*h,.9*h,95*h*h,(1,.93,.84))      # clé chaude
    aire(c+V((1.9,-1.3,.4))*h,c,1.3*h,26*h*h,(.72,.84,1))                 # débouchage froid
    aire(c+V((1.3,1.7,1.2))*h,c+V((0,0,.2))*h,.7*h,120*h*h,(.70,.84,1))        # contre-jour droit
    aire(c+V((-1.5,1.5,.7))*h,c+V((0,0,.1))*h,.5*h,75*h*h,(1,.80,.58))        # contre-jour gauche
    aire(c+V((0,-2.6,-.1))*h,c,.35*h,10*h*h)
    m,tm,p=nt('sol'); p.inputs['Base Color'].default_value=(*fond,1); n=bruit(tm,3,8); L(tm,plage(tm,n.outputs[0],  .3,.7,.55,.8),p.inputs['Roughness']); nb=bruit(tm,18,8); b=tm.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.06; b.inputs['Distance'].default_value=.02; L(tm,nb.outputs[0],b.inputs['Height']); L(tm,b.outputs[0],p.inputs['Normal'])
    vs=[];fs=[];prof=[(-6,0),(1.6,0)]+[(1.6+1.6*sin(a),1.6-1.6*cos(a)) for a in np.linspace(.1,pi/2,14)]+[(3.2,9)]
    for y,z in prof: vs+=[(-14,y*h,z*h),(14,y*h,z*h)]
    for i in range(len(prof)-1): fs.append((2*i,2*i+1,2*i+3,2*i+2))
    o=objet('_sol',vs,fs,m); o.location=(c.x,c.y,-.022); return o
def reglages(x,y,n):
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=n; sc.cycles.use_denoising=True; sc.cycles.use_adaptive_sampling=True; sc.cycles.adaptive_threshold=.03; sc.cycles.max_bounces=6; sc.render.resolution_x=x; sc.render.resolution_y=y; sc.view_settings.view_transform='AgX'
    for l in('AgX - High Contrast','High Contrast'):
        try: sc.view_settings.look=l; break
        except Exception: pass
    sc.view_settings.exposure=.12
