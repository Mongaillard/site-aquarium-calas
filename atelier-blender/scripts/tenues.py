# tenues.py : les habits, les cheveux et les outils des personnages, cousus sur le corps de humain.py
from studio import *; from humain import *
import random,os
P3=lambda *a:np.array(a,float)
def repos_(t):
    a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='repos'; return a.outputs['Vector']
def bruitr(t,ech,detail=3,etire=(1,1,1),rug=.55):
    m=t.nodes.new('ShaderNodeMapping'); m.inputs['Scale'].default_value=etire; L(t,repos_(t),m.inputs[0]); n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=ech; n.inputs['Detail'].default_value=detail; n.inputs['Roughness'].default_value=rug; L(t,m.outputs[0],n.inputs['Vector']); return n.outputs[0]
def hauteur(t):
    s=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,repos_(t),s.inputs[0]); return s.outputs[2]
def usure(t,k,c,force=.6,a=.515,b=.57):
    """les arêtes frottées sont plus claires"""
    g=t.nodes.new('ShaderNodeNewGeometry'); u=t.nodes.new('ShaderNodeMath'); u.operation='MULTIPLY'; L(t,plage(t,g.outputs['Pointiness'],a,b,0,force),u.inputs[0]); L(t,plage(t,bruitr(t,26,3),.32,.62,.25,1),u.inputs[1]); return mixc(t,u.outputs[0],k,c)
def dessus(t,k,c,force=.3):
    """ce qui regarde le ciel est passé par le soleil et la poussière"""
    g=t.nodes.new('ShaderNodeNewGeometry'); z=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,g.outputs['Normal'],z.inputs[0]); return mixc(t,plage(t,z.outputs[2],.25,.95,0,force),k,c)
def relief(t,p,*h):
    """plusieurs reliefs l'un sur l'autre : (hauteur, force, profondeur en mètres)"""
    n=None
    for s,f,d in h: n=bosse(t,p,s,f,d,n)
def trame_(t,pas=.0045):
    """les fils croisés d'un tissu"""
    r=[]
    for e in((1,.2,0),(0,0,1)): v=t.nodes.new('ShaderNodeVectorMath'); v.operation='DOT_PRODUCT'; L(t,repos_(t),v.inputs[0]); v.inputs[1].default_value=e; m=t.nodes.new('ShaderNodeMath'); m.operation='SINE'; q=t.nodes.new('ShaderNodeMath'); q.operation='MULTIPLY'; L(t,v.outputs['Value'],q.inputs[0]); q.inputs[1].default_value=2*pi/pas; L(t,q.outputs[0],m.inputs[0]); r.append(m.outputs[0])
    a=t.nodes.new('ShaderNodeMath'); a.operation='MULTIPLY'; L(t,r[0],a.inputs[0]); L(t,r[1],a.inputs[1]); return a.outputs[0]
def cellules(t,ech,trait='F1',alea=1.):
    v=t.nodes.new('ShaderNodeTexVoronoi'); v.feature=trait; v.inputs['Scale'].default_value=ech; v.inputs['Randomness'].default_value=alea; L(t,repos_(t),v.inputs['Vector']); return v.outputs['Distance']
def tissu_(nom,c,sale=None,rug=.9):
    """une étoffe dont les plis sont dans la forme : il ne reste ici que le fil, l'usure des arêtes et l'ombre des creux"""
    m,t,p=nt(nom); q=lambda f:tuple(min(1,x*f) for x in c); u=bruitr(t,4,4,rug=.6); k=ramp(t,u,[(.30,q(.80)),(.52,c),(.74,q(1.18))]); fil=trame_(t,.0026); k=mixc(t,plage(t,fil,-.6,.6,.18,0),k,q(.62)); k=mixc(t,plage(t,bruitr(t,38,3,(1,1,.5),.7),.52,.74,0,.20),k,q(.66))
    k=usure(t,k,tuple(min(1,x*1.45+.018) for x in c),.55,.505,.545)
    g=t.nodes.new('ShaderNodeNewGeometry'); k=mixc(t,plage(t,g.outputs['Pointiness'],.435,.495,.62,0),k,q(.36))   # le fond des plis
    if sale: a=t.nodes.new('ShaderNodeMath'); a.operation='MULTIPLY'; L(t,plage(t,hauteur(t),sale[0]-.10,sale[0]+.12,1,0),a.inputs[0]); L(t,plage(t,bruitr(t,14,3),.35,.6,.25,.95),a.inputs[1]); k=mixc(t,a.outputs[0],k,sale[1])
    L(t,creuse(t,k,.055,.55,q(.22)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=rug; p.inputs['Specular IOR Level'].default_value=.18; p.inputs['Sheen Weight'].default_value=.06; p.inputs['Sheen Roughness'].default_value=.45; p.inputs['Sheen Tint'].default_value=(*(min(1,x*1.6+.12) for x in c),1); relief(t,p,(bruitr(t,30,3,(1,1,.6)),.30,.0045),(bruitr(t,90,2),.22,.0014),(fil,.16,.0005)); return m
def etoffe(nom,c,plis=.9,rug=.85,var=.30,ombre=(.35,.35,.45),sale=None,ech=7,etire=(1,1,.24),creux=.06):
    """une étoffe : plis larges (relief), trame, taches et passé du soleil, creux et dessous plus sombres ; `sale` : (hauteur, couleur) la poussière du bas"""
    if DROIT: return tissu_(nom,c,sale)
    m,t,p=nt(nom); q=lambda f:tuple(min(1,x*f) for x in c); n=bruitr(t,ech,2.5,etire); ab=t.nodes.new('ShaderNodeMath'); ab.operation='PINGPONG'; ab.inputs[1].default_value=.16; L(t,n,ab.inputs[0]); n=plage(t,ab.outputs[0],0,.16,.18,.82); u=bruitr(t,5,5,rug=.65); k=ramp(t,u,[(.28,q(1-var*1.35)),(.52,c),(.76,q(1+var))])
    k=dessus(t,k,tuple(min(1,x*1.25+.010) for x in c),.25); k=mixc(t,plage(t,n,.18,.62,.88,0),k,tuple(x*o*.70 for x,o in zip(c,ombre))); k=mixc(t,plage(t,n,.72,.82,0,.45),k,tuple(min(1,x*1.4+.020) for x in c))
    k=mixc(t,plage(t,bruitr(t,13,4,rug=.7),.58,.78,0,.22),k,tuple(x*.60+.008 for x in c))
    if sale: a=t.nodes.new('ShaderNodeMath'); a.operation='MULTIPLY'; L(t,plage(t,hauteur(t),sale[0]-.10,sale[0]+.12,1,0),a.inputs[0]); L(t,plage(t,bruitr(t,14,3),.35,.6,.25,.95),a.inputs[1]); k=mixc(t,a.outputs[0],k,sale[1])
    k=creuse(t,k,.24,.62,tuple(x*.24 for x in c)); L(t,creuse(t,k,creux,.8,tuple(x*.10 for x in c)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=rug; p.inputs['Specular IOR Level'].default_value=.22; p.inputs['Sheen Weight'].default_value=.10; p.inputs['Sheen Roughness'].default_value=.5; relief(t,p,(n,min(1,plis*1.1),.055),(bruitr(t,26,2,(1,1,.3)),.30,.010),(trame_(t),.25,.0012)); return m
def cuir2_(nom,c,rug=.5,var=.45,crac=1.):
    """un cuir vu de près : grain serré, plis de marche, arêtes claires et creux gras"""
    m,t,p=nt(nom); q=lambda f:tuple(min(1,x*f) for x in c); n=bruitr(t,9,5,rug=.62); k=ramp(t,n,[(.28,q(1-var*.95)),(.50,c),(.74,q(1+var*1.1))]); k=mixc(t,plage(t,bruitr(t,34,4,rug=.7),.54,.76,0,.35),k,q(.50)); pl=bruitr(t,22,3,(1,1,.35)); g=cellules(t,210,'DISTANCE_TO_EDGE')
    k=usure(t,k,tuple(min(1,x*2.0+.035) for x in c),.70,.505,.55); k=creuse(t,k,.05,.60,q(.18)); L(t,k,p.inputs['Base Color']); L(t,plage(t,n,.3,.7,rug*1.30,rug*.75),p.inputs['Roughness']); p.inputs['Specular IOR Level'].default_value=.35; relief(t,p,(pl,.40,.006),(plage(t,g,0,.16,0,1),.30*crac,.0010),(bruitr(t,70,3),.25,.0016)); return m
def chair2_(nom,c):
    """la peau : sang sous la surface, taches, veines à peine, pores et rides fines"""
    m,t,p=nt(nom); n=bruitr(t,6,5,rug=.6); k=ramp(t,n,[(.28,(c[0]*.72,c[1]*.56,c[2]*.50)),(.50,c),(.76,(c[0]*1.16,c[1]*1.16,c[2]*1.14))]); k=mixc(t,plage(t,bruitr(t,24,4,rug=.7),.50,.74,0,.45),k,(c[0]*.98,c[1]*.66,c[2]*.60)); k=mixc(t,plage(t,bruitr(t,85,2),.63,.74,0,.45),k,(c[0]*.55,c[1]*.42,c[2]*.36))
    v=t.nodes.new('ShaderNodeMath'); v.operation='PINGPONG'; v.inputs[1].default_value=.5; L(t,bruitr(t,7,2,(1,1,.45)),v.inputs[0]); ve=plage(t,v.outputs[0],.462,.495,0,1); k=mixc(t,plage(t,ve,0,1,0,.16),k,(c[0]*.55,c[1]*.70,c[2]*.85))
    k=creuse(t,k,.05,.60,(c[0]*.34,c[1]*.19,c[2]*.15)); L(t,k,p.inputs['Base Color']); L(t,plage(t,bruitr(t,26,3),.3,.7,.60,.42),p.inputs['Roughness']); p.inputs['Specular IOR Level'].default_value=.35; p.inputs['Subsurface Weight'].default_value=.12; p.inputs['Subsurface Radius'].default_value=(.02,.008,.004)
    relief(t,p,(ve,.22,.0016),(cellules(t,260,'DISTANCE_TO_EDGE'),.25,.0006),(bruitr(t,44,4,(1,1,2.2),.7),.30,.0022)); return m
def cuir_(nom,c,rug=.5,var=.45,crac=1.):
    """un cuir : marbrures, craquelures, arêtes usées"""
    if DROIT: return cuir2_(nom,c,rug,var,crac)
    m,t,p=nt(nom); q=lambda f:tuple(min(1,x*f) for x in c); n=bruitr(t,13,5,rug=.65); k=ramp(t,n,[(.28,q(1-var*1.2)),(.50,c),(.74,q(1+var*1.7))]); fi=cellules(t,42,'DISTANCE_TO_EDGE'); k=mixc(t,plage(t,fi,0,.09,.45*crac,0),k,q(.35)); k=usure(t,k,tuple(min(1,x*2.3+.03) for x in c),.75); k=creuse(t,k,.18,.55,q(.20)); L(t,creuse(t,k,.035,.85,q(.08)),p.inputs['Base Color']); L(t,plage(t,n,.3,.7,rug*1.35,rug*.65),p.inputs['Roughness']); relief(t,p,(bruitr(t,30,4),.50,.009),(plage(t,fi,0,.12,0,1),.40*crac,.0035)); return m
def bois_(nom,c,rug=.6,var=.55):
    """un bois poli par la main : fil dans la longueur, nœuds, veines sombres"""
    m,t,p=nt(nom); q=lambda f:tuple(min(1,x*f) for x in c); n=bruitr(t,46,4,(1,1,.07)); k=ramp(t,n,[(.30,q(1-var*1.1)),(.48,c),(.70,q(1+var))]); k=mixc(t,plage(t,bruitr(t,7,4),.50,.72,0,.55),k,q(.42)); k=usure(t,k,q(2.0),.6); L(t,creuse(t,k,.04,.8,q(.10)),p.inputs['Base Color']); L(t,plage(t,n,.3,.7,rug*1.2,rug*.75),p.inputs['Roughness']); relief(t,p,(n,.45,.004)); return m
def chair(nom,c=(.50,.265,.165)):
    if DROIT: return chair2_(nom,c)
    m,t,p=nt(nom); n=bruitr(t,7,4); k=ramp(t,n,[(.30,(c[0]*.78,c[1]*.62,c[2]*.55)),(.55,c),(.78,(c[0]*1.20,c[1]*1.16,c[2]*1.12))]); k=dessus(t,k,(c[0]*1.18,c[1]*1.02,c[2]*.90),.35); k=creuse(t,k,.16,.50,(c[0]*.42,c[1]*.26,c[2]*.20)); L(t,creuse(t,k,.030,.80,(c[0]*.26,c[1]*.13,c[2]*.10)),p.inputs['Base Color']); L(t,plage(t,bruitr(t,20,3),.3,.7,.56,.38),p.inputs['Roughness']); p.inputs['Subsurface Weight'].default_value=.12; p.inputs['Subsurface Radius'].default_value=(.02,.008,.004); relief(t,p,(bruitr(t,60,3),.18,.003)); return m
def metal_(nom,c,rug=.3,var=.35,creux=.02,patine=None,martele=.35,vieux=1.):
    """un métal battu : martelage, voile de patine, rayures, arêtes polies"""
    m,t,p=nt(nom); q=lambda f:tuple(min(1,x*f) for x in c); n=bruitr(t,11,5,rug=.65); k=ramp(t,n,[(.26,q(1-var*1.5)),(.50,q(1-var*.35)),(.70,c)]); pa=patine or q(.30); ta=plage(t,bruitr(t,6,5,rug=.7),.52,.70,0,.65*vieux); k=mixc(t,ta,k,pa); ra=bruitr(t,30,2,(1,1,.06)); k=mixc(t,plage(t,ra,.60,.68,0,.40*vieux),k,q(.40)); k=usure(t,k,q(1.35),.9); k=creuse(t,k,.14,.55,q(.16)); L(t,creuse(t,k,creux,.9,q(.05)),p.inputs['Base Color']); p.inputs['Metallic'].default_value=1
    r=t.nodes.new('ShaderNodeMath'); r.operation='ADD'; L(t,plage(t,n,.3,.7,rug*1.55,rug*.75),r.inputs[0]); L(t,plage(t,ta,0,.65,0,.25),r.inputs[1]); L(t,r.outputs[0],p.inputs['Roughness']); relief(t,p,(cellules(t,30,'SMOOTH_F1'),martele,.007),(bruitr(t,48,3),.25,.003)); return m
def poil_(nom,c):
    m,t,p=nt(nom); o=t.nodes.new('ShaderNodeAttribute'); o.attribute_name='teinte'; L(t,ramp(t,o.outputs['Fac'],[(0,tuple(x*.45 for x in c)),(.5,c),(1,tuple(x*2.1 for x in c))]),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.42; return m
BLEU=(.012,.095,.52)
class Teint: pass
def matieres_tenues():
    X=Teint(); X.chair=chair('chair'); X.lin=etoffe('lin',(.70,.645,.54),1.0,ombre=(.52,.50,.52),sale=(.72,(.36,.28,.18))); X.bleu=etoffe('bleu',BLEU,1.0,ombre=(.30,.32,.42)); X.braies=etoffe('braies',(.014,.085,.42),1.1,ombre=(.30,.32,.42),sale=(.42,(.055,.075,.16)),ech=8)
    X.cuir=cuir_('cuir',(.165,.070,.026)); X.cuirn=cuir_('cuirn',(.060,.028,.014)); X.semelle=cuir_('semelle',(.035,.020,.012),.8); X.or_=metal_('or',(.86,.52,.16),.28); X.fer=metal_('fer',(.52,.54,.57),.30); X.bois=bois_('bois',(.27,.140,.060)); X.cheveux=poil_('cheveux',(.075,.028,.011))
    X.oeil=m_uni('oeil',(.62,.58,.52),.2,0,.05); X.iris=m_uni('iris',(.020,.012,.008),.15,0,.1); X.osier=cuir_('osier',(.42,.25,.095),.75,.5); X.baie=[m_uni('baie%d'%i,c,.25,0,.2) for i,c in enumerate(((.42,.018,.030),(.55,.05,.035),(.26,.010,.05)))]; X.ecorce=cuir_('ecorce',(.165,.095,.052),.9,.5); X.aubier=bois_('aubier',(.62,.40,.19),.8,.3); X.corde=cuir_('corde',(.46,.34,.18),.9,.3); X.equipe=[X.bleu,X.braies]; return X
# ---- mise en forme
def boule_(nom,c,r,mat,ech=(1,1,1),n=2):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=n,radius=r); [setattr(v,'co',V((v.co.x*ech[0]+c[0],v.co.y*ech[1]+c[1],v.co.z*ech[2]+c[2]))) for v in bm.verts]; me=bpy.data.meshes.new(nom); bm.to_mesh(me); bm.free(); me.materials.append(mat); [setattr(f,'use_smooth',True) for f in me.polygons]; o=bpy.data.objects.new(nom,me); bpy.context.scene.collection.objects.link(o); return o
def bande(A,nom,c,n,larg,mat,decolle,qui,groupes=('helper-tights',),epais=.012,sub=1,**k):
    """une bande coupée entre deux plans parallèles : ceinture, écharpe, bracelet, revers"""
    n=np.array(n,float); n/=np.linalg.norm(n); c=np.array(c,float); return peau(A,nom,qui,mat,decolle,sub,epais,[(c-n*larg/2,n),(c+n*larg/2,-n)],groupes=groupes,**k)
def meches(A,nom,racines,dirs,mat,long=.075,r=.010,graine=4,os_='head',gravite=.55,fou=.10,racine=1.0):
    """des mèches de cheveux : petits fuseaux courbes, d'un seul maillage, chacune sa teinte"""
    R=random.Random(graine); vs=[];fs=[];te=[]; K=5; N=6
    for p,d in zip(racines,dirs):
        p=np.array(p); d=np.array(d)/np.linalg.norm(d); l=long*R.uniform(.7,1.3); q=p.copy(); C=[]; a=np.array([R.uniform(-1,1) for _ in range(3)])
        for i in range(N): C.append(q.copy()); d=d+P3(0,0,-gravite*.28)+a*fou; d/=np.linalg.norm(d); q=q+d*l/(N-1)
        t0=R.random(); b=len(vs)
        for i,c in enumerate(C):
            s=i/(N-1); rr=r*R.uniform(.92,1.08)*(racine if i==0 else (1-s**2.2)+.05); T_=C[min(i+1,N-1)]-C[max(i-1,0)]; T_/=np.linalg.norm(T_); u=np.cross(T_,P3(.3,.2,1)); u/=np.linalg.norm(u); w=np.cross(T_,u)
            for j in range(K): x=2*pi*j/K; vs.append(c+(u*cos(x)*1.25+w*sin(x)*.8)*rr); te.append(min(1,max(0,t0*.65+s*.35)))
        for i in range(N-1):
            for j in range(K): fs.append((b+i*K+j,b+i*K+(j+1)%K,b+(i+1)*K+(j+1)%K,b+(i+1)*K+j))
        fs.append(tuple(b+(N-1)*K+j for j in range(K)))
    o=objet(nom,vs,fs,mat); a=o.data.attributes.new('teinte','FLOAT','POINT'); a.data.foreach_set('value',np.array(te,dtype='f4')); return lie(o,A['arm'],os_)
def crane(A,n,zone,graine=1):
    """n points au hasard sur le crâne (zone : points -> vrai), et leurs normales"""
    P,N=A['P'],A['N']; i=N.index('head'); F=[f for g,f in A['F'] if g=='body' and A['W'][list(f),i].mean()>.8]; C=np.array([P[list(f)].mean(0) for f in F]); k=zone(C); F=[f for f,q in zip(F,k) if q]; Q=[P[list(f)] for f in F]; S_=np.array([np.linalg.norm(np.cross(q[2]-q[0],q[-1]-q[1]))/2 for q in Q]); R=np.random.default_rng(graine); ix=R.choice(len(F),n,p=S_/S_.sum()); pts=[];nn=[]
    for j in ix:
        q=Q[j]; u,v=R.random(2); pts.append((q[0]*(1-u)+q[1]*u)*(1-v)+(q[-1]*(1-u)+q[2 if len(q)>3 else 1]*u)*v); m=np.cross(q[2]-q[0],q[-1]-q[1]); nn.append(m/np.linalg.norm(m))
    return np.array(pts),np.array(nn)
def visage(A,X,arc=((-.022,-.011),(-.006,-.004),(.010,-.001),(.025,-.005)),rs=.0052,gros=1.):
    """yeux et sourcils : deux points sombres suffisent à donner un regard"""
    if 'vis' in A: import visages; return visages.yeux_ref(A,X,A['vis'].get('nue',False))
    I,P=A['I'],A['P']; O=[]
    for c,s in(('l',1),('r',-1)):
        e=P[I[f'helper-{c}-eye']]; m=e.mean(0); r=(e.max(0)-e.min(0))[2]/2
        for n,p,rr,mt in(('oeil',m,r*gros,X.oeil),('iris',m+P3(0,-r*.62*gros,0),r*.55*gros,X.iris)):
            O.append(lie(boule_(n,p,rr,mt),A['arm'],'head'))
        b=tube('sourcil',[m+P3(s*x,-r*1.35-.004*(1-abs(x)*30),r*1.75+z) for x,z in arc],rs,X.cheveux,res=2); b=maille(b); O.append(lie(b,A['arm'],'head'))
    return O
def maille(o):
    """une courbe devient un maillage"""
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); q=bpy.data.objects.new(o.name,me); bpy.context.scene.collection.objects.link(q); bpy.data.objects.remove(o); [setattr(f,'use_smooth',True) for f in me.polygons]; return q
def drape(A,nom,grille,mat,poids,epais=.006,sub=1):
    """un pan d'étoffe : grille de points [i][j], poids(point) -> {os: part}"""
    n,m=len(grille),len(grille[0]); o=objet(nom,[p for l in grille for p in l],[(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j) for i in range(n-1) for j in range(m-1)],mat); G={}
    for i,v in enumerate(o.data.vertices):
        for b,w in poids(np.array(v.co)).items():
            if w>.01: G.setdefault(b,o.vertex_groups.new(name=b) if b not in o.vertex_groups else o.vertex_groups[b]).add([i],float(w),'REPLACE')
    return habille(o,A['arm'],mat,sub,epais)
def st(x,a,b): t=np.clip((np.asarray(x)-a)/(b-a),0,1); return t*t*(3-2*t)
bras_=lambda D: sum(D[f'{n}_{c}'] for n in('upperarm','lowerarm','hand') for c in 'lr')
def avantbras(A,c,k0,k1):   # deux plans le long de l'avant-bras
    a,b=A['B']['lowerarm_'+c][:2]; d=(b-a)/np.linalg.norm(b-a); l=np.linalg.norm(b-a); return a+d*l*(k0+k1)/2,d,l*abs(k1-k0)
DROIT=False   # vrai : les pièces sont coupées droites, leurs plis viendront en tombant (couture.py)
def plis(Q,ech,amp,etire=(1,1,.3),graine=0.):
    if DROIT: return np.zeros(len(Q))
    from mathutils import noise; return np.array([noise.noise(V((q[0]*ech*etire[0]+graine,q[1]*ech*etire[1],q[2]*ech*etire[2]))) for q in Q])*amp
def ourlet(A,o,zone,mat,r=.009,os_='head',n=54):
    """un bourrelet cousu au bord ouvert d'un vêtement, là où zone(point) est vrai"""
    bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); E=[e for e in bm.edges if e.is_boundary]; vo={}; [(vo.setdefault(e.verts[0].index,[]).append(e.verts[1].index),vo.setdefault(e.verts[1].index,[]).append(e.verts[0].index)) for e in E]; vus=set(); L_=[]
    for d in vo:
        if d in vus: continue
        c=[d]; vus.add(d)
        while True:
            q=[x for x in vo[c[-1]] if x not in vus]
            if not q: break
            c.append(q[0]); vus.add(q[0])
        L_.append(np.array([bm.verts[i].co for i in c]))
    bm.free(); L_=[c for c in L_ if zone(c.mean(0))]
    if not L_: return []
    P=max(L_,key=len)
    for _ in range(6): P=(np.roll(P,1,0)+2*P+np.roll(P,-1,0))/4
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.vstack([P,P[:1]]),axis=0),axis=1))]; P2=np.vstack([P,P[:1]]); u=np.linspace(0,s[-1],n,endpoint=False); C=np.stack([np.interp(u,s,P2[:,i]) for i in range(3)],1); return [lie(maille(tube('ourlet',[tuple(x) for x in C],r,mat,ferme=True,res=2)),A['arm'],os_)]
# ---- le villageois
def villageois(X):
    A=anatomie(.74,.50,.75); grossir(A,'head',1.12); [grossir(A,'hand_'+c,1.20) for c in 'lr']; squelette(A); arm=A['arm']; B=A['B']; O=[]
    tors=lambda D: D['pelvis']+D['spine_01']+D['spine_02']+D['spine_03']+D['clavicle_l']+D['clavicle_r']+D['neck_01']
    O.append(peau(A,'peau',lambda C,D:(D['head']+D['neck_01']>.4)|(C[:,2]>1.30)&(C[:,1]<.02)&(np.abs(C[:,0])<.12)|(D['lowerarm_l']+D['lowerarm_r']+D['hand_l']+D['hand_r']>.35)|(sum(D[k+c] for k in('thumb_01_','thumb_02_','thumb_03_','index_01_','index_02_','index_03_','middle_01_','middle_02_','middle_03_','ring_01_','ring_02_','ring_03_','pinky_01_','pinky_02_','pinky_03_') for c in 'lr')>.3),X.chair))
    # tunique : le haut à manches retroussées, la jupe sous la ceinture
    av=lambda c:(lambda C,D:(D['lowerarm_'+c]+D['upperarm_'+c]>.5))
    coude={c:avantbras(A,c,.12,.12) for c in 'lr'}
    O.append(peau(A,'tunique',lambda C,D:(tors(D)+D['upperarm_l']+D['upperarm_r']+D['lowerarm_l']+D['lowerarm_r']>.55)&(C[:,2]>1.00),X.lin,lambda Q:.012+.016*st(np.abs(Q[:,0]),.20,.30)+.012*st(1.16-Q[:,2],0,.14)*(np.abs(Q[:,0])<.2)+plis(Q,16,.012,(1,1,.45)),1,.006,
        [(coude[c][0],-coude[c][1],(lambda s:lambda q:q.x*s>.22)(1 if c=='l' else -1)) for c in 'lr']+[((0,0,1.505),(0,-.35,-1))]+[((0,0,1.335),(k*1.25,0,-1),(lambda k:lambda q:q.x*k>0 and q.y<.0 and abs(q.x)<.13 and q.z>1.30)(k)) for k in(1,-1)],groupes=('helper-tights',)))
    for c in 'lr': O.append(bande(A,'revers',*avantbras(A,c,.03,.20)[:2],.055,X.lin,.030,av(c),epais=.014))
    zc=1.045   # la ceinture
    def jupe(q):
        a=np.arctan2(q[1],q[0]); k=np.clip((zc-q[2])/.30,0,1); r=1+.10*k+.055*k*np.sin(a*9+1.3)+.03*k*np.sin(a*17); return P3(q[0]*r,(q[1]-.01)*r*1.04+.01,q[2])
    O.append(peau(A,'jupe',lambda C,D:C[:,2]>.55,X.lin,.012,1,.006,[((0,0,.725),(0,0,1)),((0,0,zc+.02),(0,0,-1))],forme=jupe,groupes=('helper-skirt',)))
    O.append(bande(A,'ourlet',(0,0,.738),(0,0,1),.026,X.bleu,.0155,lambda C,D:C[:,2]>.5,groupes=('helper-skirt',),epais=.004,forme=jupe))
    O.append(bande(A,'ceinture',(0,0,zc),(0,.10,1),.062,X.cuir,.034,lambda C,D:(C[:,2]>.85)&(C[:,2]<1.25)&(np.abs(C[:,0])<.25),epais=.012))
    yb=-.180
    bcl=maille(tube('boucle',[(x,yb,zc-.018+z) for x,z in((-.036,-.030),(.036,-.030),(.036,.030),(-.036,.030))],.0085,X.or_,ferme=True,res=3)); O.append(lie(bcl,arm,'pelvis')); O.append(lie(boite('ardillon',-.030,.036,yb-.008,yb+.004,zc-.022,zc-.014,X.or_,.002),arm,'pelvis'))
    O.append(bande(A,'lanière',(.13,0,zc),(1,0,0),.0,X.cuir,.0,lambda C,D:C[:,2]<0) if 0 else lie(maille(tube('pend',[(.075,-.172,zc-.02),(.082,-.196,zc-.08),(.085,-.205,zc-.16)],.0125,X.cuir,res=2)),arm,'pelvis'))
    # bourse à la hanche gauche
    O.append(lie(boule_('bourse',(.185,-.075,zc-.10),.048,X.cuirn,(.9,.75,1.15)),arm,'pelvis'))
    # braies bouffantes, serrées dans les bottes
    O.append(peau(A,'braies',lambda C,D:(D['thigh_l']+D['thigh_r']+D['calf_l']+D['calf_r']+D['pelvis']>.5)&(C[:,2]<.87)&(C[:,2]>.24),X.braies,lambda Q:.010+.030*st(Q[:,2],.36,.46)*(1-st(Q[:,2],.62,.92))+plis(Q,13,.016,(1,1,.55),3.),1,0,[((0,0,.30),(0,0,1))],groupes=('helper-tights',)))
    # bottes
    pied=lambda C,D: D['calf_l']+D['calf_r']+D['foot_l']+D['foot_r']+D['ball_l']+D['ball_r']>.5
    def sol(q): return P3(q[0],q[1],max(q[2],.004))
    O.append(peau(A,'bottes',lambda C,D:pied(C,D)&(C[:,2]<.50),X.cuir,lambda Q:.013+.010*st(Q[:,2],.20,.36)+plis(Q,24,.007,(1,1,1.6)),1,.006,[((0,0,.375),(0,0,-1))],forme=sol,groupes=('helper-tights',)))
    O.append(bande(A,'revers-botte',(0,0,.352),(0,0,1),.060,X.cuirn,.034,lambda C,D:pied(C,D)&(C[:,2]<.60),epais=.014)); O.append(bande(A,'semelle',(0,0,.008),(0,0,1),.034,X.semelle,.021,lambda C,D:C[:,2]<.10,epais=.0,forme=sol))
    O.append(bande(A,'bride',(.197,-.055,.075),(0,.75,.66),.030,X.cuirn,.021,lambda C,D:C[:,2]<.22,epais=.006)); 
    # bracelets
    for c in 'lr': p,d,l=avantbras(A,c,.66,.92); O.append(bande(A,'bracelet',p,d,l,X.cuir,.009,(lambda c:lambda C,D:D['lowerarm_'+c]+D['hand_'+c]>.5)(c),groupes=('body',),epais=.004)); [O.append(bande(A,'filet',p+d*l*k,d,.012,X.or_,.0135,(lambda c:lambda C,D:D['lowerarm_'+c]+D['hand_'+c]>.5)(c),groupes=('body',),epais=.004)) for k in(-.44,.44)]
    # écharpe : le châle autour du cou, la bande en travers, le pan qui pend
    O.append(peau(A,'chale',lambda C,D:(tors(D)>.40)&(C[:,2]>1.30),X.bleu,lambda Q:.026+plis(Q,17,.018,(.6,1,1.4),7.),1,.010,[((0,0,1.335),(0,-.50,1),lambda q:q.y<.03),((0,0,1.350),(0,.35,1),lambda q:q.y>=.03),((0,0,1.485),(0,-.55,-1))]+[((k*.205,0,1.40),(-k,0,.35)) for k in(1,-1)],lisse=2,groupes=('helper-tights',)))
    col=[]; 
    for i in range(40): a=2*pi*i/40; f=max(0,-math.sin(a)); col.append((.112*cos(a)*(1+.04*math.sin(a*7)),-.004+.098*sin(a)-.020*f,1.492-.085*f**1.6+.010*math.sin(a*5+1)))
    for dz,rr,f in((0,.030,3),(-.030,.026,5)): O.append(lie(maille(tube('tour-de-cou',[(x*(1-dz*4),y*(1-dz*4),z+dz) for x,y,z in col],lambda u,rr=rr,f=f:rr*(1+.22*math.sin(u*2*pi*f)+.12*math.sin(u*2*pi*11)),X.bleu,ferme=True,res=3)),arm,'spine_03'))
    O.append(bande(A,'echarpe',(0,0,1.235),(-.72,0,.69),.125,X.bleu,lambda Q:.030+plis(Q,24,.016,(1,1,1),2.),lambda C,D:(tors(D)>.5)&(C[:,2]>.98)&(C[:,2]<1.52),epais=.010))
    g=[]
    for i in range(9):
        s=i/8; z=zc+.035-.31*s; w=.052+.030*s; g.append([(-.165-.012*s+(j/6-.5)*w*1.15,-.118-.055*s-.05*(j/6-.5)*0+.016*(1+s)*math.sin(j*2.1+s*1.5)-.10*(j/6-.5)*-.9,z-.03*(j/6)) for j in range(7)])
    O.append(drape(A,'pan',g,X.bleu,lambda q:{'pelvis':1-.72*float(st(zc-q[2],.03,.28)),'thigh_r':.72*float(st(zc-q[2],.03,.28))},.010))
    # cheveux bruns en bataille
    H=B['head'][1]; c0=np.array(B['head'][0])+P3(0,.0,.085); ztop=A['P'][A['I']['body'],2].max(); fr=ztop-.075
    z_=lambda C:(C[:,2]>ztop-.055-.0*C[:,1])|((C[:,1]>c0[1]-.030)&(C[:,2]>ztop-.175)&(np.abs(C[:,0])>.0))|((C[:,1]>c0[1]+.035)&(C[:,2]>ztop-.225))
    fin=bool(os.environ.get('PORTRAIT')); q,n=crane(A,3600 if fin else 520,z_,2); cen=P3(0,c0[1]+.035,ztop-.01); d=(q-cen); d[:,2]*=.25; d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-6); O.append(meches(A,'cheveux',q-n*.006,n*.55+d*.85+np.array([0,-.10,0]),X.cheveux,.066 if fin else .062,.0050 if fin else .0115,gravite=.62 if fin else .50)); O.append(peau(A,'calotte',lambda C,D:(D['head']>.8)&z_(C),X.cheveux,.006)); O+=visage(A,X); A['O']=O; return A
def sans_repos(o): return o
# ---- outils : le manche le long de Z, 0 au bout tenu ; le tranchant vers +X
def _joint(nom,O):
    """plusieurs objets en un seul maillage, chacun gardant sa matière"""
    O=[maille(o) if o.type=='CURVE' else o for o in O]; bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in O]; bpy.context.view_layer.objects.active=O[0]; bpy.ops.object.join(); o=O[0]; o.name=nom; mw=o.matrix_world.copy(); o.data.transform(mw); o.matrix_world=M.Identity(4); o.data.attributes.new('repos','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array([v.co for v in o.data.vertices],dtype='f4').ravel()); return o
def lame(nom,contour,ep,mat,bord=.25):
    """une lame plate dans le plan XZ : contour [(x,z)], plus mince vers le tranchant (x grand)"""
    x1=max(x for x,_ in contour); x0=min(x for x,_ in contour); n=len(contour); e=lambda x:ep*(1-(1-bord)*max(0,(x-x0)/(x1-x0))**1.5); return objet(nom,[(x,s*e(x)/2,z) for s in(-1,1) for x,z in contour],[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],mat,False)
def manche_(l,r,mat,z0=-.05): return tube('manche',[(.010*math.sin((z0+(l-z0)*i/8-z0)*4),0,z0+(l-z0)*i/8) for i in range(9)],lambda u:r*(1.18-.30*u+.25*max(0,.12-u)/.12),mat,res=3)
def outils(X):
    t=lambda n,*O:_joint(n,list(O)); o={}
    o['hache']=t('hache',manche_(.80,.0185,X.bois),lame('fer',[(-.055,.70),(.02,.715),(.09,.765),(.155,.800),(.172,.73),(.168,.655),(.140,.575),(.08,.640),(.02,.668),(-.055,.668)],.040,X.fer,.12))
    o['pioche']=t('pioche',manche_(.84,.0190,X.bois),tube('fer',[(-.235,0,.690),(-.150,0,.745),(-.05,0,.775),(.05,0,.775),(.160,0,.745),(.265,0,.675)],lambda u:.026*(1-.80*abs(2*u-1)**1.7),X.fer,res=2),boite('oeil',-.035,.035,-.030,.030,.735,.805,X.fer,.006))
    o['marteau']=t('marteau',manche_(.36,.0165,X.bois,-.06),boite('masse',-.075,.085,-.036,.036,.300,.372,X.fer,.012))
    o['hachette']=t('hachette',manche_(.46,.0175,X.bois,-.07),lame('fer',[(-.040,.40),(.02,.41),(.08,.450),(.125,.470),(.135,.40),(.130,.345),(.105,.285),(.06,.345),(.02,.365),(-.040,.365)],.036,X.fer,.12))
    o['couteau']=t('couteau',tube('m',[(0,0,-.05),(0,0,.055)],.0155,X.bois,res=3),boite('garde',-.026,.026,-.010,.010,.052,.066,X.or_,.003),lame('fer',[(-.016,.066),(.022,.066),(.030,.16),(.022,.25),(-.012,.31),(-.016,.20)],.010,X.fer,.3))
    # panier d'osier, tenu par l'anse (0 : la main)
    R=random.Random(3); O=[tube('anse',[(.150*cos(a),0,-.235+.235*sin(a)) for a in np.linspace(0,pi,13)],.0105,X.osier,res=2)]
    for i in range(8): q=i/7; r=.118+.045*q; O.append(tube('tresse',[(r*cos(a)*(1+.02*math.sin(a*12+i*pi)),r*sin(a)*.82*(1+.02*math.sin(a*12+i*pi)),-.395+.165*q) for a in np.linspace(0,2*pi,25)[:-1]],.0140,X.osier,ferme=True,res=2))
    O.append(cyl('fond',(0,0,-.40),.125,.150,.03,X.cuirn,16)); 
    for i in range(34): a=R.uniform(0,6.3); r=.135*R.random()**.5; O.append(boule_('baie',(r*cos(a),r*sin(a)*.8,-.225+.030*(1-r/.14)+R.uniform(-.01,.012)),R.uniform(.020,.027),X.baie[i%3],n=1))
    o['panier']=t('panier',*O)
    # fagot : des bûches liées, couchées le long de Y, 0 au milieu dessous
    O=[]
    for i,(x,z) in enumerate([(-.075,.055),(.0,.050),(.078,.056),(-.040,.125),(.045,.122),(.002,.190),(-.110,.118),(.112,.120)]):
        r=.044*R.uniform(.85,1.12); l=.43*R.uniform(.88,1.08); O+=[tube('buche',[(x,-l,z),(x+R.uniform(-.01,.01),0,z+.004),(x+R.uniform(-.012,.012),l,z)],r,X.ecorce,res=3)]+[cyl2('coupe',(x,s*(l+.001),z),r*.86,X.aubier,s) for s in(-1,1)]
    for y in(-.24,.24): O.append(tube('corde',[(.175*cos(a),y+.01*math.sin(3*a),.110+.135*sin(a)) for a in np.linspace(0,2*pi,17)[:-1]],.0120,X.corde,ferme=True,res=2))
    o['fagot']=t('fagot',*O); return o
def cyl2(nom,p,r,mat,s,n=12): return objet(nom,[p]+[(p[0]+r*cos(2*pi*i/n),p[1],p[2]+r*sin(2*pi*i/n)) for i in range(n)],[(0,1+i,1+(i+1)%n)[::s] for i in range(n)],mat,False)
# ---- armes et armures
def mailles_(nom,c=(.40,.41,.44)):
    """cotte de mailles : des rangs d'anneaux en relief, sombre entre les anneaux"""
    m,t,p=nt(nom); s=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,repos_(t),s.inputs[0]); vo=t.nodes.new('ShaderNodeTexVoronoi'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,1.35); L(t,repos_(t),mp.inputs[0]); L(t,mp.outputs[0],vo.inputs['Vector']); vo.inputs['Scale'].default_value=62; vo.inputs['Randomness'].default_value=.35
    k=ramp(t,vo.outputs['Distance'],[(.10,c),(.45,tuple(x*.75 for x in c)),(.72,tuple(x*.10 for x in c))]); u=bruitr(t,5,3); k=mixc(t,plage(t,u,.35,.65,.35,0),k,tuple(x*.35 for x in c)); L(t,creuse(t,k,.05,.8,(.02,.02,.022)),p.inputs['Base Color']); p.inputs['Metallic'].default_value=.85; p.inputs['Roughness'].default_value=.42; bosse(t,p,plage(t,vo.outputs['Distance'],0,.7,1,0),.9,.010); return m
def matieres_armes(X):
    X.mailles=mailles_('mailles'); X.acier=metal_('acier',(.70,.72,.75),.26,.25); X.lame=metal_('lame',(.86,.88,.91),.24,.10,martele=.05,vieux=.2); X.crin=poil_('crin',(.016,.10,.50)); X.peint=cuir_('peint',(.012,.085,.46),.42,.42,.35); X.gambison=etoffe('gambison',(.155,.105,.062),1.1,ombre=(.4,.4,.42),sale=(.40,(.10,.075,.045)),ech=10); X.gant=cuir_('gant',(.11,.055,.028),.6); return X
def revolution(nom,prof,mat,n=40,ech=(1,1)):
    """profil [(r, z)] tourné autour de Z"""
    k=len(prof); return objet(nom,[(r*cos(2*pi*i/n)*ech[0],r*sin(2*pi*i/n)*ech[1],z) for i in range(n) for r,z in prof],[(i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+j+1,i*k+j+1) for i in range(n) for j in range(k-1)],mat)
def epee_(X,l=.66,w=.066):
    zs=[.055,.10,.30,l*.62,l*.80,l*.90,l*.96,l]; ws=[1,1,.92,.84,.76,.56,.32,.02]; sec=[(1,0),(.35,1),(0,.75),(-.35,1),(-1,0),(-.35,-1),(0,-.75),(.35,-1)]; k=8; vs=[(a*w/2*q,b*.0095*(.4+.6*q),z) for z,q in zip(zs,ws) for a,b in sec]; fs=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(len(zs)-1) for j in range(k)]
    return _joint('epee',[objet('lame',vs,fs,X.lame,False),tube('garde',[(-.105,0,.062),(-.05,0,.050),(.05,0,.050),(.105,0,.062)],.0145,X.or_,res=3),tube('fusee',[(0,0,-.065),(0,0,.045)],lambda u:.0165+.002*math.sin(u*28),X.cuirn,res=3),boule_('pommeau',(0,0,-.083),.028,X.or_,(1,.75,.9))])
def bouclier_(X,r=.345):
    """rond, bombé, bois peint au bleu du camp, cerclé d'acier, trident doré ; normale +Z, haut +X"""
    b=lambda q:.075*(1-(q/r)**2); O=[revolution('dos',[(0.001,b(0)-.022),(r*.5,b(r*.5)-.022),(r,-.018)],X.cuirn),revolution('peint',[(r,-.004)]+[(r*q,b(r*q)) for q in(.98,.85,.7,.5,.3,.12,.003)],X.peint),revolution('cercle',[(r*.955,b(r*.955)+.001),(r*.965,b(r*.965)+.014),(r*1.015,.012),(r*1.035,-.006),(r*1.0,-.026)],X.acier),revolution('filet',[(r*.735,b(r*.735)),(r*.74,b(r*.74)+.008),(r*.785,b(r*.785)+.008),(r*.79,b(r*.79))],X.or_),revolution('umbo',[(.098,b(.098)),(.096,b(.09)+.014),(.072,b(.07)+.020),(.060,b(.05)+.048),(.034,b(.02)+.066),(.001,b(0)+.072)],X.or_)]
    O+=[tube('poignee',[(-.085,0,.050),(-.070,0,-.058),(.070,0,-.058),(.085,0,.050)],.014,X.cuirn,res=2),tube('enarme',[(-.060,.150,.040),(-.055,.150,-.075),(0,.150,-.100),(.055,.150,-.075),(.060,.150,.040)],.016,X.cuirn,res=2)]   # la poignée où la main se ferme, l'énarme de l'avant-bras
    for i in range(12): a=2*pi*i/12; q=r*.875; O.append(boule_('clou',(q*cos(a),q*sin(a),b(q)+.004),.0125,X.or_,(1,1,.7),1))
    for a in(0,pi/2,pi,-pi/2): O.append(tube('rayon',[(q*cos(a),q*sin(a),b(q)+.004) for q in np.linspace(.09,r*.74,5)],lambda u:.013+.007*u,X.or_,res=2))
    return _joint('bouclier',O)
def arbre(o):
    """pour poser un dessin sur une étoffe"""
    from mathutils.bvhtree import BVHTree; me=o.data; return BVHTree.FromPolygons([v.co for v in me.vertices],[p.vertices for p in me.polygons])
def sur(bvh,P,dehors=.010,vers=(0,1,0),recul=1.):
    R=[]
    for p in P: h=bvh.ray_cast(V(p)-V(vers)*recul,V(vers)); R.append(tuple((h[0] if h[0] else V(p))-V(vers)*dehors))
    return R
# ---- le milicien
def milicien(X):
    matieres_armes(X); A=anatomie(.80,.50,.72); grossir(A,'head',1.10); [grossir(A,'hand_'+c,1.20) for c in 'lr']; squelette(A); arm=A['arm']; B=A['B']; O=[]; tors=lambda D: D['pelvis']+D['spine_01']+D['spine_02']+D['spine_03']+D['clavicle_l']+D['clavicle_r']+D['neck_01']; zc=1.045
    O.append(peau(A,'peau',lambda C,D:(D['head']+D['neck_01']>.4)|(D['lowerarm_l']+D['lowerarm_r']+D['hand_l']+D['hand_r']>.35)|(sum(D[k+c] for k in('thumb_01_','thumb_02_','thumb_03_','index_01_','index_02_','index_03_','middle_01_','middle_02_','middle_03_','ring_01_','ring_02_','ring_03_','pinky_01_','pinky_02_','pinky_03_') for c in 'lr')>.3),X.chair))
    coude={c:avantbras(A,c,.16,.16) for c in 'lr'}
    O.append(peau(A,'cotte',lambda C,D:(tors(D)+D['upperarm_l']+D['upperarm_r']+D['lowerarm_l']+D['lowerarm_r']>.55)&(C[:,2]>.98),X.mailles,lambda Q:.017+.012*st(np.abs(Q[:,0]),.20,.30)+plis(Q,15,.008,(1,1,.6)),1,.007,[(coude[c][0],-coude[c][1],(lambda s:lambda q:q.x*s>.22)(1 if c=='l' else -1)) for c in 'lr']+[((0,0,1.53),(0,-.35,-1))],groupes=('helper-tights',)))
    def jupe(amp,evase):
        def f(q): a=np.arctan2(q[1],q[0]); k=np.clip((zc-q[2])/.32,0,1); r=1+evase*k+amp*k*np.sin(a*8+1.1)+amp*.5*k*np.sin(a*15); return P3(q[0]*r,(q[1]-.01)*r*1.04+.01,q[2])
        return f
    O.append(peau(A,'jupe-mailles',lambda C,D:C[:,2]>.50,X.mailles,.010,1,.008,[((0,0,.690),(0,0,1)),((0,0,zc+.01),(0,0,-1))],forme=jupe(.022,.07),groupes=('helper-skirt',)))
    # surcot bleu : devant et dos, fendu sur les côtés, ourlet doré
    fente=lambda C:np.abs(C[:,1]-.01)>.050+.25*np.clip(.98-C[:,2],0,1)*0
    O.append(peau(A,'surcot',lambda C,D:(tors(D)>.45)&(C[:,2]>.98),X.bleu,lambda Q:.036+plis(Q,16,.012,(1,1,.4),4.),1,.007,[((k*.178,0,1.35),(-k,0,.16)) for k in(1,-1)]+[((0,0,1.500),(0,-.45,-1))],lisse=1,groupes=('helper-tights',))); torse=O[-1]
    for z0,z1,mt,d in((.775,zc+.02,X.bleu,.026),(.752,.782,X.or_,.029)): O.append(peau(A,'pan',lambda C,D:(C[:,2]>.5)&fente(C),mt,d,1,.006,[((0,0,z0),(0,0,1)),((0,0,z1),(0,0,-1))],forme=jupe(.045,.12),groupes=('helper-skirt',)))
    O.append(bande(A,'ceinture',(0,0,zc),(0,.10,1),.070,X.cuir,.046,lambda C,D:(C[:,2]>.85)&(C[:,2]<1.25)&(np.abs(C[:,0])<.25),epais=.012)); yb=-.196
    O.append(lie(_joint('plaque',[revolution('p',[(.050,0),(.052,.010),(.040,.016),(.030,.014),(.001,.020)],X.or_,20)]),arm,'pelvis')); O[-1].data.transform(M.Translation((0,yb,zc-.018))@M.Rotation(pi/2,4,'X'))
    # fourreau au côté gauche
    fo=_joint('fourreau',[boite('f',-.040,.040,-.016,.016,-.60,.02,X.cuirn,.012),boite('f2',-.044,.044,-.020,.020,-.02,.03,X.or_,.004),boite('f3',-.034,.034,-.020,.020,-.62,-.55,X.or_,.008)]); fo.data.transform(M.Translation((.205,-.01,zc-.03))@M.Rotation(.10,4,'Y')@M.Rotation(-.42,4,'X')@M.Rotation(pi/2,4,'Z')); fo.data.attributes['repos'].data.foreach_set('vector',np.array([v.co for v in fo.data.vertices],dtype='f4').ravel()); O.append(lie(fo,arm,'pelvis'))
    # trident brodé
    bv=arbre(torse); F=lambda pts,r,**k:O.append(lie(maille(tube('trident',sur(bv,[(x,0,z) for x,z in pts],.006),r,X.or_,res=2)),arm,'spine_02')); F([(0,1.13),(0,1.20),(0,1.30),(0,1.385)],.0110); F([(-.062,1.375),(-.060,1.315),(-.030,1.275),(0,1.268),(.030,1.275),(.060,1.315),(.062,1.375)],.0105); [F([(s*.062,1.365),(s*.062,1.392)],.017) for s in(-1,1)]; F([(0,1.375),(0,1.405)],.018)
    # camail et casque à nasal
    P=A['P']; ih=A['N'].index('head'); K=np.array([P[i] for i in A['I']['body'] if A['W'][i,ih]>.85]); zt=K[:,2].max(); K=K[K[:,2]>zt-.13]; x_=(K[:,0].max()-K[:,0].min())/2; y0,y1=K[:,1].min(),K[:,1].max(); cy,ry=(y0+y1)/2+.004,(y1-y0)/2; yeux=P[A['I']['helper-l-eye']].mean(0)[2]; zr=yeux+.034
    visage_=lambda C:(C[:,1]<cy-.035)&(np.abs(C[:,0])<x_*.80)&(C[:,2]>yeux-.115)
    O.append(peau(A,'camail',lambda C,D:((D['head']+D['neck_01']>.5)&~visage_(C)|(tors(D)>.5)&(C[:,2]>1.42))&(C[:,2]<zr+.03),X.mailles,lambda Q:.016+.040*st(1.56-Q[:,2],0,.10),1,.008,[((0,0,1.425),(0,-.15,1))],lisse=2))
    h=zt-zr+.030; Rx,Ry=x_+.021,ry+.021; pr=[(1.045,-.012),(1.06,.0),(1.045,.018),(1.005,.022),(1.0,.035),(.985,h*.35),(.90,h*.62),(.70,h*.84),(.38,h*.97),(.12,h*1.03),(.001,h*1.05)]; T0=M.Translation((0,cy,zr))
    def tete(o): o.data.transform(T0) if o.type=='MESH' else None; return o
    cs=[revolution('timbre',[(r,z) for r,z in pr[4:]],X.acier,40,(Rx,Ry)),revolution('bandeau',[(r,z) for r,z in pr[:5]],X.or_,40,(Rx,Ry))]
    dome=lambda a,b,d=.006:( (Rx+d)*cos(b)*math.sin(a),-(Ry+d)*cos(b)*cos(a),.022+(h*1.03-.018+d)*math.sin(b))
    for a in(0,pi/2,pi,-pi/2): cs.append(tube('nervure',[dome(a,b) for b in np.linspace(0,pi/2,8)],.0085,X.or_,res=2))
    cs.append(objet('nasal',[(x*w,-(Ry*1.055+.004+f),z) for z,w,f in((.012,.018,0),(-.03,.012,.006),(-.075,.015,.014)) for x,f in((-1,f),(0,f+.007),(1,f))]+[(x*w,-(Ry*1.0-.006+f),z) for z,w,f in((.012,.018,0),(-.03,.012,.006),(-.075,.015,.014)) for x in(-1,0,1)],[(0,1,4,3),(1,2,5,4),(3,4,7,6),(4,5,8,7),(9,12,13,10),(10,13,14,11),(12,15,16,13),(13,16,17,14),(0,3,12,9),(3,6,15,12),(2,11,14,5),(5,14,17,8),(6,7,16,15),(7,8,17,16)],X.acier,False))
    for s in(-1,1): cs.append(objet('joue',[(s*(Rx*q),-Ry*f+d,z) for d in(0,.012) for q,f,z in((1.03,.38,-.005),(.80,.78,-.005),(.76,.78,-.075),(.86,.55,-.110),(1.0,.30,-.080))],[(0,1,2,3,4),(9,8,7,6,5)]+[(i,i+5,(i+1)%5+5,(i+1)%5) for i in range(5)],X.acier,False))
    cq=_joint('casque',cs); cq.data.transform(T0); O.append(lie(cq,arm,'head'))
    # cimier de crin, court, d'avant en arrière
    ra=[];di=[]; R=random.Random(5)
    for i in range(420): b=-R.uniform(-.42,1.02)*pi/2; q=V(dome(0,b+pi/2 if 0 else pi/2-b,.004)); u=V((0,-math.sin(b),cos(b))) ; ra.append(T0@(q+V((R.gauss(0,.008),0,0)))); di.append(u+V((R.gauss(0,.10),.30+R.gauss(0,.08),0)))
    O.append(meches(A,'cimier',[tuple(q) for q in ra],[tuple(d) for d in di],X.crin,.088,.0085,gravite=.18)); O+=visage(A,X)
    # jambes : braies brunes, bottes, grèves d'acier
    O.append(peau(A,'braies',lambda C,D:(D['thigh_l']+D['thigh_r']+D['calf_l']+D['calf_r']+D['pelvis']>.5)&(C[:,2]<.90)&(C[:,2]>.24),X.gambison,lambda Q:.010+.022*st(Q[:,2],.40,.50)*(1-st(Q[:,2],.62,.92))+plis(Q,13,.012,(1,1,.55),3.),1,0,[((0,0,.34),(0,0,1))],groupes=('helper-tights',)))
    pied=lambda C,D: D['calf_l']+D['calf_r']+D['foot_l']+D['foot_r']+D['ball_l']+D['ball_r']>.5
    def sol(q): return P3(q[0],q[1],max(q[2],.004))
    O.append(peau(A,'bottes',lambda C,D:pied(C,D)&(C[:,2]<.52),X.cuirn,lambda Q:.013+plis(Q,24,.005,(1,1,1.6)),1,.006,[((0,0,.43),(0,0,-1))],forme=sol,groupes=('helper-tights',))); O.append(bande(A,'semelle',(0,0,.008),(0,0,1),.034,X.semelle,.021,lambda C,D:C[:,2]<.10,epais=.0,forme=sol))
    yt=(B['calf_l'][0][1]+B['foot_l'][0][1])/2
    O.append(peau(A,'greves',lambda C,D:pied(C,D)&(C[:,2]<.56)&(C[:,2]>.08)&(C[:,1]<yt+.030),X.acier,lambda Q:.024+.008*st(Q[:,2],.36,.46),1,.008,[((0,0,.130),(0,.25,1)),((0,0,.455),(0,0,-1))],lisse=1,groupes=('helper-tights',)))
    for z in(.455,.140): O.append(bande(A,'filet-greve',(0,0,z),(0,.1,1),.022,X.or_,.033,lambda C,D:pied(C,D)&(C[:,1]<yt+.035),epais=.006))
    for c in 'lr':
        g=(lambda c:lambda C,D:D['lowerarm_'+c]+D['hand_'+c]>.5)(c); p,d,l=avantbras(A,c,.36,.94); O.append(bande(A,'canon',p,d,l,X.acier,.012,g,groupes=('body',),epais=.006)); [O.append(bande(A,'filet',p+d*l*k,d,.014,X.or_,.0185,g,groupes=('body',),epais=.004)) for k in(-.46,.46)]
    A['outils']={'epee':epee_(X),'bouclier':bouclier_(X)}; A['O']=O; return A
