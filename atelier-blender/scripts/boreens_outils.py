# boreens_outils.py : la boîte à outils des Boréens (bois goudronné, bardeaux posés un à un, pierre grise, tourbe, neige, entrelacs, têtes de dragon)
# Mêmes conventions que batis.py : sol à z=0, façade vers -Y, 13 pixels monde par unité ; chaque outil rend une liste d'objets.
# Chaque pièce de bois porte un attribut « fil » (le long du fil, en travers, en épaisseur) : le veinage suit la pièce, quel que soit son sens.
from batis import *
from vivant import *
from scipy import ndimage as nd
from mathutils.bvhtree import BVHTree
G=pi/2; Z=V((0,0,1))
def hasard(): return pieces_rng()
# ======== les matières
def _fil(t,ech,nom='fil'):
    """les coordonnées de la pièce de bois, décalées au hasard d'une pièce à l'autre ; sans attribut (tonneaux, caisses…) : celles de l'objet, le fil debout"""
    a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name=nom; ln=t.nodes.new('ShaderNodeVectorMath'); ln.operation='LENGTH'; L(t,a.outputs['Vector'],ln.inputs[0]); g=t.nodes.new('ShaderNodeMath'); g.operation='GREATER_THAN'; g.inputs[1].default_value=.001; L(t,ln.outputs['Value'],g.inputs[0])
    s=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,t.nodes.new('ShaderNodeTexCoord').outputs['Object'],s.inputs[0]); c=t.nodes.new('ShaderNodeCombineXYZ'); [L(t,s.outputs[i],c.inputs[j]) for i,j in((2,0),(0,1),(1,2))]
    m=t.nodes.new('ShaderNodeMix'); m.data_type='VECTOR'; L(t,g.outputs[0],m.inputs[0]); L(t,c.outputs[0],m.inputs[4]); L(t,a.outputs['Vector'],m.inputs[5]); r=ile(t); d=t.nodes.new('ShaderNodeCombineXYZ'); [L(t,plage(t,r,0,1,0,k),d.inputs[i]) for i,k in enumerate((37,11,5))]
    ad=t.nodes.new('ShaderNodeVectorMath'); ad.operation='ADD'; L(t,m.outputs[1],ad.inputs[0]); L(t,d.outputs[0],ad.inputs[1]); q=t.nodes.new('ShaderNodeMapping'); q.inputs['Scale'].default_value=ech; L(t,ad.outputs[0],q.inputs[0]); return q.outputs[0]
def _bruit(t,vec,ech=1.,detail=5,rug=.62,dist=0.):
    n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=ech; n.inputs['Detail'].default_value=detail; n.inputs['Roughness'].default_value=rug; n.inputs['Distortion'].default_value=dist; L(t,vec,n.inputs['Vector']); return n.outputs[0]
def _calc(t,op,a,b):
    n=t.nodes.new('ShaderNodeMath'); n.operation=op
    for i,v in enumerate((a,b)): L(t,v,n.inputs[i]) if not isinstance(v,(int,float)) else setattr(n.inputs[i],'default_value',v)
    return n.outputs[0]
def _arete(t,d=.03,force=1.):
    """1 sur les arêtes vives, 0 ailleurs : ce que les mains, le vent et la pluie ont usé"""
    a=t.nodes.new('ShaderNodeAmbientOcclusion'); a.samples=4; a.inside=True; a.only_local=True; a.inputs['Distance'].default_value=d; return plage(t,a.outputs['AO'],.42,.86,force,0)
def _haut(t):
    g=t.nodes.new('ShaderNodeNewGeometry'); s=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,g.outputs['Normal'],s.inputs[0]); return s.outputs[2]
NEIGE=(.80,.855,.94)
def _poudre(t,k,force,seuil=.54,ech=11.):
    """un voile de givre sur ce qui regarde le ciel"""
    n=bruit(t,ech,6); q=_calc(t,'MULTIPLY',plage(t,_haut(t),.45,.85,0,1),plage(t,n.outputs[0],seuil,seuil+.10,0,force)); return mixc(t,q,k,NEIGE)
def m_vieux(nom,c,val=.30,use=.55,givre=0.,gris=.22,larg=9.,clair=None,creux_=.72,fente=.75,voile=0.):
    """vieux bois goudronné : veines étirées dans le fil, fentes sèches, arêtes usées plus claires, gris au ciel, givre"""
    m,t,p=nt(nom); f=lambda k:tuple(min(1,x*k) for x in c); n1=_bruit(t,_fil(t,(1.15,larg,larg)),1,6,.62,.35); n2=_bruit(t,_fil(t,(.8,larg*2.9,larg*2.9)),1,3,.5,.2)
    k=ramp(t,n1,[(.27,f(.42)),(.48,c),(.66,f(1.55)),(.80,f(2.0))]); k=mixc(t,plage(t,n2,.30,.43,fente,0),k,f(.20)); g_=sum(c)/3; k=mixc(t,_calc(t,'MULTIPLY',plage(t,_haut(t),.1,.9,.25,1),plage(t,bruit(t,1.7,4).outputs[0],.38,.66,0,gris*2)),k,(g_*1.55,g_*1.50,g_*1.45))
    h=t.nodes.new('ShaderNodeHueSaturation'); r=ile(t); L(t,k,h.inputs['Color']); L(t,plage(t,r,0,1,1-val,1+val),h.inputs['Value']); k=h.outputs[0]
    if use: k=mixc(t,_calc(t,'MULTIPLY',_arete(t,.028),plage(t,n1,.30,.60,use*.35,use)),k,clair or (min(1,c[0]*2.6+.06),min(1,c[1]*2.6+.045),min(1,c[2]*2.6+.03)))
    if creux_: k=creuse(t,k,.24,creux_,f(.16))
    if givre: k=_poudre(t,k,givre)
    if voile: k=_poudre(t,k,voile,.50,1.9)   # la neige soufflée, à peine une pellicule, par plaques
    L(t,k,p.inputs['Base Color']); p.inputs['Roughness'].default_value=.78; p.inputs['Specular IOR Level'].default_value=.28; bosse(t,p,_calc(t,'ADD',_calc(t,'MULTIPLY',n1,.5),plage(t,n2,.28,.45,0,.6)),.75,.035); return m
def m_bout(nom,c):
    """le bout scié d'un tronc : cernes, moelle, fentes en étoile"""
    m,t,p=nt(nom); a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='fil'; s=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,a.outputs['Vector'],s.inputs[0]); r=_calc(t,'SQRT',_calc(t,'ADD',_calc(t,'MULTIPLY',s.outputs[1],s.outputs[1]),_calc(t,'MULTIPLY',s.outputs[2],s.outputs[2])),0); n=bruit(t,5,4).outputs[0]; w=_calc(t,'SINE',_calc(t,'ADD',_calc(t,'MULTIPLY',r,130.),_calc(t,'MULTIPLY',n,7.)),0)
    f=lambda k:tuple(min(1,x*k) for x in c); k=mixc(t,plage(t,w,-.4,.8,0,.55),c,f(.50)); k=mixc(t,plage(t,bruit(t,9,3).outputs[0],.52,.68,0,.5),k,f(.35)); L(t,creuse(t,k,.12,.6,f(.15)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.85; return m
def m_roc_gris(nom,c,val=.30,mousse=.0,givre=.0):
    """pierre grise : facettes, grain, lichen, arêtes claires, joints sombres"""
    m,t,p=nt(nom); f=lambda k:tuple(min(1,x*k) for x in c); r=ile(t); o=t.nodes.new('ShaderNodeTexCoord'); d=t.nodes.new('ShaderNodeCombineXYZ'); [L(t,plage(t,r,0,1,0,k),d.inputs[i]) for i,k in enumerate((23,17,9))]; ad=t.nodes.new('ShaderNodeVectorMath'); ad.operation='ADD'; L(t,o.outputs['Object'],ad.inputs[0]); L(t,d.outputs[0],ad.inputs[1]); v=ad.outputs[0]
    n1=_bruit(t,v,2.6,7,.62); n2=_bruit(t,v,11,5,.6); k=ramp(t,n1,[(.28,f(.55)),(.48,c),(.62,f(1.25)),(.78,f(1.65))]); k=mixc(t,plage(t,n2,.56,.70,0,.5),k,f(.45)); w=t.nodes.new('ShaderNodeTexWhiteNoise'); w.noise_dimensions='1D'; L(t,r,w.inputs['W']); h=t.nodes.new('ShaderNodeHueSaturation'); L(t,k,h.inputs['Color']); L(t,plage(t,r,0,1,1-val,1+val),h.inputs['Value']); k=mixc(t,plage(t,w.outputs['Value'],.55,1,0,.35),h.outputs[0],(c[0]*1.12,c[1]*.98,c[2]*.78))
    k=mixc(t,_calc(t,'MULTIPLY',_arete(t,.045),plage(t,n2,.30,.60,.35,.8)),k,f(2.0))
    if mousse: k=mixc(t,_calc(t,'MULTIPLY',plage(t,_haut(t),.0,.8,.2,1),plage(t,_bruit(t,v,1.9,5),.56,.68,0,mousse)),k,(.105,.115,.040))
    k=creuse(t,k,.28,.85,f(.12))
    if givre: k=_poudre(t,k,givre)
    L(t,k,p.inputs['Base Color']); p.inputs['Roughness'].default_value=.86; p.inputs['Specular IOR Level'].default_value=.3; bosse(t,p,_calc(t,'ADD',_calc(t,'MULTIPLY',n1,.9),_calc(t,'MULTIPLY',n2,.35)),.85,.07); return m
def m_neige_():
    """neige tassée : grain fin, creux bleutés ; pas de blanc pur, pour garder le modelé"""
    m,t,p=nt('neige_'); k=ramp(t,bruit(t,5,5).outputs[0],[(.30,(.40,.475,.60)),(.52,(.545,.595,.68)),(.75,(.625,.665,.725))]); L(t,creuse(t,k,.30,.62,(.34,.44,.63)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.70; p.inputs['Specular IOR Level'].default_value=.25; a,b=bruit(t,7,5),bruit(t,24,3); bosse(t,p,_calc(t,'ADD',a.outputs[0],_calc(t,'MULTIPLY',b.outputs[0],.35)),.55,.06); return m
def m_etoffe(nom,c,plis=1.):
    """laine tissée : trame, usure, creux des plis plus sombres"""
    m,t,p=nt(nom); f=lambda k:tuple(min(1,x*k) for x in c); n=bruit(t,2.6,6); k=ramp(t,n.outputs[0],[(.28,f(.60)),(.50,c),(.74,f(1.42))]); k=mixc(t,plage(t,bruit(t,30,2).outputs[0],.42,.62,0,.30),k,f(.55)); L(t,creuse(t,k,.22,.6,f(.18)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.88; p.inputs['Sheen Weight'].default_value=.15; bosse(t,p,bruit(t,34,2).outputs[0],.35,.02); return m
def m_ambre():
    """la fenêtre éclairée du dedans : peau huilée, plus claire au milieu"""
    m,t,p=nt('ambre'); k=ramp(t,bruit(t,3.4,3).outputs[0],[(.30,(.62,.13,.010)),(.50,(1.0,.36,.030)),(.72,(1.0,.60,.12))]); p.inputs['Base Color'].default_value=(.25,.09,.01,1); L(t,k,p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=1.35; p.inputs['Roughness'].default_value=.4; return m
def veille(m,k=.012):
    p=m.node_tree.nodes.get('Principled BSDF')
    if p and not p.inputs['Emission Color'].links and p.inputs['Emission Strength'].default_value==0: p.inputs['Emission Color'].default_value=(1.,.86,.74,1); p.inputs['Emission Strength'].default_value=k
def matieres_bor():
    X.boreal=True; X.brun=m_vieux('brun',(.140,.080,.045)); X.sombre_=m_vieux('sombreb',(.098,.060,.039),.34,.45); X.poutre=X.brun; X.planche=m_vieux('plancheb',(.100,.060,.037),.38,.40); X.boisc2=m_vieux('boisc2b',(.200,.118,.064),.30,.5); X.sculpte=m_vieux('sculpte',(.200,.115,.060),.10,.65,0,.10,6,(.62,.43,.24)); X.taille=m_vieux('taille',(.40,.252,.130),.10,.35,0,.06,7,(.74,.54,.31),.85,.35); X.creux=m_uni('creuxb',(.056,.036,.025),.9)
    X.bardeau=m_vieux('bardeau',(.056,.055,.061),.45,.62,.10,.0,10,(.36,.33,.31),.85,.6,.42); X.bardeau2=m_vieux('bardeau2',(.060,.050,.044),.45,.62,.10,.0,10,(.38,.32,.27),.85,.6,.42); X.pieu=m_vieux('pieub',(.150,.092,.055),.34); X.bout=m_bout('boutb',(.42,.265,.135)); X.tronc=m_vieux('troncb',(.135,.083,.050),.34); X.aubier=X.bout; X.ecorce=X.tronc
    X.moellon=m_roc_gris('moellonb',(.240,.225,.216)); X.dalle=m_roc_gris('dalleb',(.325,.298,.274),.30,0,.12); X.roche=m_roc_gris('rocheb',(.245,.232,.224),.18,.10); X.nue=X.roche; X.mur=X.mur2=X.moellon; X.pave=X.pave2=X.dalle; X.joint=m_uni('jointb',(.040,.037,.037),.95)
    X.neige=m_neige_(); X.glace=m_cristal('glaceb',(.42,.62,.80),.10); X.gel=m_uni('gelb',(.150,.112,.078),.95,0,.42,2.6); X.drap=m_etoffe('drapb',(.013,.052,.255)); X.creme_=m_vieux('cremeb',(.50,.435,.335),.16,.4,0,0,8,(.70,.62,.50)); X.bleui=m_etoffe('bleuib',(.016,.062,.255)); X.brode=m_uni('brode',(.70,.52,.29),.75,0,.18,6); X.lin=m_etoffe('linb',(.52,.44,.33))
    X.fer=m_uni('ferb',(.105,.105,.115),.42,1,.40,7); X.ferclair=m_uni('ferclair',(.34,.345,.37),.30,1,.30,7); X.ferbrut=X.fer; X.ambre=m_ambre(); X.corde=m_uni('cordeb',(.31,.222,.122),.9,0,.30,12); X.noir=m_uni('noirb',(.044,.033,.027),.95); X.oeil=m_uni('oeilb',(.95,.60,.12),.25,.3,.1); X.osse=m_uni('osseb',(.72,.64,.50),.5,0,.15)
    X.houille=m_uni('houille',(.030,.029,.033),.45,0,.4,9); X.motte=m_uni('motteb',(.112,.094,.036),.95,0,.62,13); X.gazon=clair(F('gazon',(.072,.067,.025),(.150,.142,.050),(.290,.245,.112)),.40); X.paille_=clair(F('pailleb',(.20,.132,.052),(.375,.272,.112),(.58,.455,.225)),.35); X.brin=X.paille_; X.sable=X.gel; X.laine=m_uni('laineb',(.36,.25,.155),.95,0,.35,7)
    # au montage, un pixel presque noir passe pour de l'ombre portée et devient translucide (monte_bat.prepare) : les creux gardent donc une lueur infime
    for m in {v for v in vars(X).values() if isinstance(v,bpy.types.Material) and v.node_tree}: veille(m)
    X.fond=X.bleui; X.equipe=(X.drap,X.bleui); return X   # fond : la couleur du camp, peinte au creux des entrelacs
# ======== le maillage : tout le bois passe par là
def _bloc(nom,vs,fs,fil,mats,mi=None,lisse=False):
    me=bpy.data.meshes.new(nom); vs=np.asarray(vs,np.float32).reshape(-1,3); me.from_pydata(vs.tolist(),[],fs); [me.materials.append(m) for m in mats]
    if fil is not None: a=me.attributes.new('fil','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.asarray(fil,np.float32).reshape(-1))
    if mi is not None: me.polygons.foreach_set('material_index',np.asarray(mi,np.int32))
    if lisse: me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
    me.update(); o=bpy.data.objects.new(nom,me); bpy.context.collection.objects.link(o); return o
def _repere(a,b,up=None):
    a,b=V(a),V(b); u=(b-a).normalized(); up=V(up) if up is not None else (Z if abs(u.z)<.92 else V((0,1,0))); w=u.cross(up).normalized(); return a,b,u,w,w.cross(u)
def madriers(nom,B,mat,b=.020,irr=.010,pas=.6):
    """des pièces équarries à la hache, dans un seul maillage : (a, b, largeur, épaisseur[, sens de l'épaisseur])"""
    r=hasard(); vs=[];fs=[];fl=[]
    for q in B:
        a,c,u,w,n=_repere(q[0],q[1],q[4] if len(q)>4 else None); l,h=q[2]/2,q[3]/2; e=min(b,l*.45,h*.45); lg=(c-a).length; m=max(1,round(lg/pas)); S_=[(l-e,-h),(l,-h+e),(l,h-e),(l-e,h),(-l+e,h),(-l,h-e),(-l,-h+e),(-l+e,-h)]; T_=[0,e]+[lg*i/m for i in range(1,m)]+[lg-e,lg]; k0=len(vs); d0=float(r.uniform(3,40)); ir=min(irr,l*.16,h*.16)
        for i,t in enumerate(T_):
            f=1 if 0<i<len(T_)-1 else None
            for x,y in S_:
                if f is None: x-=e*np.sign(x)*(abs(x)>l-e-1e-6); y-=e*np.sign(y)*(abs(y)>h-e-1e-6)
                j=r.normal(size=2)*ir; vs.append(a+u*t+w*(x+j[0])+n*(y+j[1])); fl.append((t+d0,x,y))
        for i in range(len(T_)-1): fs+=[(k0+8*i+j,k0+8*i+(j+1)%8,k0+8*i+8+(j+1)%8,k0+8*i+8+j) for j in range(8)]
        fs+=[tuple(k0+j for j in range(7,-1,-1)),tuple(k0+8*(len(T_)-1)+j for j in range(8))]
    return [_bloc(nom,vs,fs,fl,[mat])]
def troncs_(nom,B,mat=None,bout=None,n=11,irr=.05,pointe_=0.):
    """des troncs écorcés : (a, b, rayon au pied, rayon en tête) ; bouts sciés, ou taillés en pointe (longueur pointe_)"""
    r=hasard(); vs=[];fs=[];fl=[];mi=[]; mat=mat or X.pieu; bout=bout or X.bout
    for q in B:
        a,c,u,w,k=_repere(q[0],q[1]); r0,r1=q[2],q[3] if len(q)>3 else q[2]; lg=(c-a).length; m=max(2,round(lg/.42)); T_=[(-.0,.88),(.025,1.)]+[(lg*i/m,1.) for i in range(1,m)]+([(lg-.025,1.),(lg,.88)] if not pointe_ else [(lg-pointe_,1.),(lg-pointe_*.5,.62),(lg-.01,.10)]); k0=len(vs); d0=float(r.uniform(3,40)); cb=r.normal(size=(len(T_),2))*r0*.10; of=r.normal(size=n)*irr
        for i,(t,f) in enumerate(T_):
            R=(r0+(r1-r0)*t/lg)*f
            for j in range(n): th=tau*j/n; e=R*(1+of[j]+.4*irr*float(r.normal())); vs.append(a+u*t+w*(e*cos(th)+cb[i][0])+k*(e*sin(th)+cb[i][1])); fl.append((t+d0,R*cos(th),R*sin(th)))
        for i in range(len(T_)-1): fs+=[(k0+n*i+j,k0+n*i+(j+1)%n,k0+n*i+n+(j+1)%n,k0+n*i+n+j) for j in range(n)]; mi+=[1 if pointe_ and i>=len(T_)-3 else 0]*n
        fs+=[tuple(k0+j for j in range(n-1,-1,-1)),tuple(k0+n*(len(T_)-1)+j for j in range(n))]; mi+=[1,1]
    o=_bloc(nom,vs,fs,fl,[mat,bout],mi); [setattr(f,'use_smooth',len(f.vertices)==4) for f in o.data.polygons]; return [o]
def liens(P,r,n=3,axe=(0,0,1),e=.021):
    """des tours de corde autour d'un tronc ou d'un assemblage"""
    a=V(axe).normalized(); w=a.cross(V((.3,.9,.1))).normalized(); k=a.cross(w); p=V(P); O=[]
    for i in range(n): c=p+a*((i-(n-1)/2)*e*1.9); O.append(tube('lien',[c+w*(r*cos(tau*j/14))+k*(r*sin(tau*j/14)) for j in range(15)],e,X.corde,res=2))
    return O
def bardage(x0,x1,z0,z1,y=0,l=.21,mat=None,ep=.05,couche=False,haut_=None):
    """un mur de planches (plan y, vers -Y) : debout ou couchées ; haut_(x) : hauteur du haut (pignon)"""
    r=hasard(); B=[]; a,b=(z0,z1) if couche else (x0,x1); t=a
    while t<b-.03:
        w=min(b-t,l*float(r.uniform(.72,1.28))); c=t+w/2; e=y+float(r.uniform(-.012,.012)); t+=w
        if couche: B.append(((x0,e,c),(x1,e,c),ep,w-.012,(0,0,1)))
        else: B.append(((c,e,z0),(c,e,haut_(c) if haut_ else z1),w-.012,ep,(0,1,0)))
    return madriers('bardage',B,mat or X.planche,.010,.005,.9)
# ======== la pierre
_CUBE={}
def _cube(n=3,r=.34):
    if (n,r) not in _CUBE:
        bm=bmesh.new(); bmesh.ops.create_cube(bm,size=2); bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=n-1,use_grid_fill=True); bm.verts.ensure_lookup_table(); p=np.array([v.co[:] for v in bm.verts]); q=np.clip(p,-(1-r),1-r); d=p-q; ln=np.linalg.norm(d,axis=1,keepdims=True); p=q+r*d/np.maximum(ln,1e-6)*(ln>0); _CUBE[(n,r)]=(p,[tuple(v.index for v in f.verts) for f in bm.faces]); bm.free()
    return _CUBE[(n,r)]
def blocs(nom,B,mat,r=.34,gauche=.16,n=3,grain=.012):
    """des pierres : (centre, demi-tailles, angle Z) ; chaque coin est tiré un peu au hasard, les angles sont mangés"""
    g=hasard(); p,f=_cube(n,r); C=np.array([(x,y,z) for x in(-1,1) for y in(-1,1) for z in(-1,1)],float); W=np.prod((1+p[:,None,:]*C[None])/2,axis=2); vs=[];fs=[]; k=0
    for c,d,a in B:
        q=p+W@(g.normal(size=(8,3))*gauche); q=q*np.asarray(d)[None]+g.normal(size=p.shape)*grain; ca,sa=cos(a),sin(a); q=np.stack([q[:,0]*ca-q[:,1]*sa,q[:,0]*sa+q[:,1]*ca,q[:,2]],1)+np.asarray(c)[None]; vs.append(q); fs+=[tuple(i+k for i in t) for t in f]; k+=len(p)
    return [_bloc(nom,np.concatenate(vs),fs,None,[mat],lisse=True)] if vs else []
def mur_pierre(a,b,h,e=.26,l=.52,rang=.34,z0=0.,mat=None,retrait=0.,trous=()):
    """un mur de moellons à joints creux, de a vers b (dehors à droite de la marche) ; retrait : le fruit du mur ; trous : (s0, s1, z0, z1) le long du mur"""
    g=hasard(); a,b=V((*a,0)),V((*b,0)); d=b-a; L_=d.length; u=d.normalized(); n=V((u.y,-u.x,0)); an=math.atan2(u.y,u.x); B=[]; z=0; j=0
    while z<h-.05:
        k=min(h-z,rang*float(g.uniform(.82,1.2))); k=h-z if h-z-k<rang*.45 else k; x=-l*.5*(j%2)*float(g.uniform(.6,1.1))
        while x<L_-.02:
            w=l*float(g.uniform(.62,1.35)); x0,x1=max(-.02,x),min(L_+.02,x+w); x+=w
            if x1-x0<.10 or any(q[0]<(x0+x1)/2<q[1] and q[2]<z+k/2<q[3] for q in trous): continue
            c=a+u*((x0+x1)/2)+n*(-retrait*(z+k/2)+float(g.uniform(-.02,.03))); B.append(((c.x,c.y,z0+z+k/2),((x1-x0)/2-.004,e,k/2-.002),an))
        z+=k; j+=1
    m=a.lerp(b,.5)-n*(retrait*h*.5); O=blocs('moellons',B,mat or X.moellon,.26,.12)
    return O if trous else O+ici([boite('coeur',-L_/2+.04,L_/2-.04,-e*.50,e*.50,0,h-.06,X.joint,0)],(m.x,m.y,z0),an)
def pile_pierre(p,l,h,l2=None,rang=.36,chapeau=True,mat=None):
    """un pilier de moellons, plus large au pied ; une dalle dessus"""
    g=hasard(); l2=l2 or l; k=max(2,round(l/.40)); B=[]; z=0
    while z<h-.04:
        r=min(h-z,rang*float(g.uniform(.85,1.15))); r=h-z if h-z-r<rang*.45 else r; s=(l+(l2-l)*(z+r/2)/h)/2; X_=[-1]+sorted(float(-1+2*(i+g.uniform(-.24,.24))/k) for i in range(1,k))+[1]; Y_=[-1]+sorted(float(-1+2*(i+g.uniform(-.24,.24))/k) for i in range(1,k))+[1]
        B+=[(((X_[i]+X_[i+1])/2*s,(Y_[j]+Y_[j+1])/2*s,z+r/2),((X_[i+1]-X_[i])/2*s-.003,(Y_[j+1]-Y_[j])/2*s-.003,r/2-.002),float(g.normal())*.03) for i in range(k) for j in range(k) if i in(0,k-1) or j in(0,k-1)]; z+=r
    O=blocs('pilier',B,mat or X.moellon,.26,.11)+[boite('coeur',-l2*.42,l2*.42,-l2*.42,l2*.42,0,h-.05,X.joint,0)]
    if chapeau: O+=blocs('dalle',[((0,0,h+.055),(l2/2+.055,l2/2+.055,.075),0)],mat or X.moellon,.5,.05)
    return ici(O,p)
def dalles_(dedans,x0,x1,y0,y1,pas=.55,z=.05,mat=None):
    """un pavage de dalles irrégulières ; dedans(x,y) : la chance qu'une dalle soit là"""
    g=hasard(); B=[]; y=y0; j=0
    while y<y1:
        h=pas*float(g.uniform(.78,1.18)); x=x0+(j%2)*pas*.5+float(g.uniform(-.1,.1)); y+=h; j+=1
        while x<x1:
            l=pas*float(g.uniform(.75,1.45)); c=(x+l/2,y-h/2); x+=l
            if g.uniform()<dedans(*c): B.append(((*c,z*.35+float(g.uniform(-.010,.014))),(l/2-.012,h/2-.012,z*.75),float(g.normal())*.025))
    return blocs('dallage',B,mat or X.dalle,.30,.13,3,.006)
def rochers(P,g=0):
    """des rochers au pied des murs : (x, y, taille) ; une boule taillée de pans, aux arêtes mangées"""
    O=[]
    for i,(x,y,s) in enumerate(P):
        q=np.random.default_rng(4100+g*31+i); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=4,radius=1); p=np.array([v.co[:] for v in bm.verts]); D=q.normal(size=(13,3)); D/=np.linalg.norm(D,axis=1,keepdims=True); k=q.uniform(.70,.90,13); d=np.maximum(p@D.T,.05)
        r=-np.log(np.exp(-22*np.concatenate([k/d,np.ones((len(p),1))],1)).sum(1))/22; a=q.uniform(0,tau); o_=float(q.uniform(0,90)); vs=[]
        for v,m in zip(p,r): m=m*(1+.045*perlin.noise(V(v*2.6)+V((o_,0,0)))+.02*perlin.noise(V(v*7)+V((0,o_,0)))); w=v*m*np.array((1.,.84,.80))*s; vs.append((x+w[0]*cos(a)-w[1]*sin(a),y+w[0]*sin(a)+w[1]*cos(a),s*.30+w[2]))
        O.append(objet('roc',vs,[tuple(v.index for v in f.verts) for f in bm.faces],X.roche,True)); bm.free()
    return O
# ======== les toits
def bardeaux(A,B,C,D,pas=.255,rang=.41,mat=None,ep=.060):
    """un pan A-B (égout) / D-C (haut) couvert de bardeaux fendus, posés un à un : bouts arrondis, un peu de travers, relevés par le temps"""
    g=hasard(); A,B,C,D=map(V,(A,B,C,D)); ex=(B-A).normalized(); w=(B-A).length; up=(D-A)-ex*(D-A).dot(ex); H=up.length; up.normalize(); n=ex.cross(up); n=n if n.z>0 else -n; dl=(D-A).dot(ex); dr=(B-C).dot(ex); lg=rang*1.62; vs=[];fs=[];fl=[]; k=0
    F_=[(0,.34),(.08,.15),(.27,.02),(.50,.0),(.73,.02),(.92,.15),(1,.34)]
    while k*rang<H-.06:
        y0=k*rang-(.07 if k==0 else 0); x=-pas*float(g.uniform(.1,.9)); xl,xr=dl*max(0,y0)/H,w-dr*max(0,y0)/H; k+=1
        while x<xr:
            l=pas*float(g.uniform(.70,1.32)); a,b=max(x,xl),min(x+l,xr); x+=l
            if b-a<.06: continue
            dy=float(g.normal())*.028; inc=float(g.normal())*.030; lev=float(g.uniform(.085,.150)); e=ep*float(g.uniform(.75,1.25)); i0=len(vs); fo=float(g.uniform(.35,1.15)); d0=float(g.uniform(3,40)); y1=min(H+.02,y0+lg); q=[]
            for u,v in F_: q.append((a+.008+(b-a-.016)*u,y0+dy+v*fo*(b-a)))
            q+=[(b-.012,y1),(a+.012,y1)]
            for s in(0,1):   # dessus, dessous
                for (xx,yy) in q:
                    t=(yy-y0)/max(.05,y1-y0); xx2=min(max(xx+inc*(yy-y0),dl*max(0,yy)/H),w-dr*max(0,yy)/H); vs.append(A+ex*xx2+up*yy+n*(lev*(1-t)+.012-s*e*(1-.5*t))); fl.append((yy+d0,xx,-s*e))
            m=len(q); fs+=[tuple(i0+j for j in range(m)),tuple(i0+m+j for j in range(m-1,-1,-1))]+[(i0+j,i0+m+j,i0+m+(j+1)%m,i0+(j+1)%m) for j in range(m)]
    o=_bloc('bardeaux',vs,fs,fl,[mat or X.bardeau]); return [o,objet('sous',[A-n*.03,B-n*.03,C-n*.03,D-n*.03],[(0,1,2,3)],X.creux,False)]
def tourbe(A,B,C,D,ep=.16,dens=460,g=0,long_=.24):
    """un pan de tourbe : mottes épaisses, herbe rase et sèche en touffes inégales, qui déborde à l'égout"""
    r=hasard(); A,B,C,D=map(V,(A,B,C,D)); ex=(B-A).normalized(); w=(B-A).length; up=(D-A).normalized(); H=(D-A).length; n=ex.cross(up); n=n if n.z>0 else -n; nx,ny=max(6,int(w/.16)),max(6,int(H/.16)); bos=lambda x,y:.05*perlin.noise(V((x*1.3,y*1.3,g)))+.035*perlin.noise(V((x*3.4,y*3.4,g+5)))
    vs=[];fs=[]
    for j in range(ny+1):
        for i in range(nx+1): x,y=w*i/nx,H*j/ny; b_=min(1,min(x,w-x)/.10+.35,y/.12+.25); vs.append(A+ex*x+up*(y-.05*(j==0))+n*(ep*b_+bos(x,y)))
    fs=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]; k=len(vs); vs+=[A,B,C,D]; fs+=[(k+3,k+2,k+1,k)]
    bas=[i for i in range(nx+1)]; q=len(vs); vs+=[A+ex*(w*i/nx)-up*.05 for i in range(nx+1)]; fs+=[(q+i,q+i+1,i+1,i) for i in range(nx)]; O=[objet('motte',vs,fs,X.motte,True)]
    m=int(w*H*dens); x=r.uniform(0,w,m); y=r.uniform(-.02,H,m); t=np.array([perlin.noise(V((a*1.1,b*1.1,g+9)))+.6*perlin.noise(V((a*3.1,b*3.1,g+3))) for a,b in zip(x,y)]); garde_=r.uniform(-.95,.45,m)<t+.30; x,y,t=x[garde_],y[garde_],t[garde_]; m=len(x)
    E,U_,N=np.array(ex),np.array(up),np.array(n); p=np.array(A)+x[:,None]*E+y[:,None]*U_+(ep+np.array([bos(a,b) for a,b in zip(x,y)]))[:,None]*N-.02*N; h=long_*(.75+.75*np.clip(t,-.4,.7))*r.uniform(.6,1.25,m); d=N*.75+np.array([0,0,.55])-U_*.30+r.normal(size=(m,3))*.36; d/=np.linalg.norm(d,axis=1,keepdims=True); s=np.cross(d,r.normal(size=(m,3))); s/=np.linalg.norm(s,axis=1,keepdims=True); e=(.013*r.uniform(.8,1.5,m))[:,None]; tom=np.array([0,0,-1.])*.35-U_*.22
    a0,a1=p-s*e,p+s*e; m1=p+d*h[:,None]*.6; c1=m1+tom*h[:,None]*.12; v=np.stack([a0,a1,c1+s*e*.8,c1-s*e*.8,p+d*h[:,None]+tom*h[:,None]*.5],1).reshape(-1,3); i=5*np.arange(m); f=[(int(a),int(a+1),int(a+2),int(a+3)) for a in i]+[(int(a+3),int(a+2),int(a+4)) for a in i]; return O+[objet('gazon',v,f,X.gazon,False)]
# ======== la neige
def _fbm(x,y,g): return perlin.noise(V((x,y,g)))+.55*perlin.noise(V((x*2.1,y*2.1,g+7)))+.34*perlin.noise(V((x*4.6,y*4.6,g+13)))+.20*perlin.noise(V((x*10.3,y*10.3,g+19)))
def neige_pan(A,B,C,D,part=.30,ep=.13,g=0,pas=.05,base=.08,bas=.46,haut_=.30,ech=1.0,etire=1.0):
    """la neige restée sur un pan de toit : des plaques épaisses aux bords ronds, plus serrées à l'égout et au faîte. part : ce qui en est couvert"""
    A,B,C,D=map(V,(A,B,C,D)); ex=(B-A).normalized(); w=(B-A).length; up=(D-A)-ex*(D-A).dot(ex); H=up.length; up.normalize(); n=ex.cross(up); n=n if n.z>0 else -n; dl=(D-A).dot(ex); dr=(B-C).dot(ex); nx,ny=int(w/pas)+1,int((H+.06)/pas)+1; T_=np.empty((ny+1,nx+1)); P=np.empty((ny+1,nx+1,3)); a_,e_,u_,n_=map(np.array,(A,ex,up,n))
    for j in range(ny+1):
        y=-.06+(H+.06)*j/ny
        for i in range(nx+1):
            x=w*i/nx; xl,xr=dl*max(0,y)/H,w-dr*max(0,y)/H; b_=min(x-xl,xr-x); T_[j,i]=_fbm(x*ech,y*ech*etire,g+.37)+bas*max(0,1-y/(H*.24))+haut_*max(0,1-(H-y)/(H*.16))-(2 if b_<-.02 else 0); P[j,i]=a_+e_*min(max(x,xl),xr)+u_*y
    val=T_[T_>-1.2]; s=np.quantile(val,1-part); la,nb=nd.label(T_>s); ta=np.bincount(la.ravel()); T_=np.where((la>0)&(ta[la]<.10/pas**2),s-.12,T_); q=np.clip((T_-s)/.16,-1,1); h=np.where(q>0,ep*np.sqrt(np.clip(q,0,1))*(1+.35*np.clip(T_-s,0,1)),q*.13); X_=np.linspace(0,1,nx+1); bord_=np.minimum(np.minimum(X_*w,(1-X_)*w)/.07,1); h=np.where(h>0,h*np.sqrt(np.clip(bord_+.05,0,1))[None,:],h); Y_=-.06+(H+.06)*np.arange(ny+1)/ny; h=np.where((h>0)&(Y_[:,None]<.06),h*np.sqrt(np.clip((Y_[:,None]+.075)/.135,0,1)),h); h=np.where((h>0)&(Y_[:,None]>H-.05),h*.8,h)
    vs=(P+n_[None,None]*(base+h)[...,None]).reshape(-1,3); ok=h>-.125; fs=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx) if ok[j,i] or ok[j,i+1] or ok[j+1,i] or ok[j+1,i+1]]; O=[]
    if fs: O.append(_net(objet('neige',vs,fs,X.neige,True)))
    # à l'égout, quelques glaçons sous les plaques
    r=hasard(); gl=[]
    for i in range(1,nx):
        if h[1,i]>.05 and r.uniform()<.20: gl.append((P[1,i]+n_*(base-.03),float(r.uniform(.10,.34))))
    return O+glacons(gl)
def _net(o):
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bm.to_mesh(o.data); bm.free(); return o
def glacons(P): return [tube('glacon',[V(p)+V((0,0,.02)),V(p)-V((0,0,l*.5)),V(p)-V((0,0,l))],lambda s:.026*(1-s)**.8+.003,X.glace,res=2) for p,l in P]
def neige_fil(P,l,ep=.07,part=.6,g=0,pas=.05,base=0.):
    """la neige en bourrelet sur une poutre, un faîte, une rampe : P, l'arête du dessus ; l : la largeur"""
    P=[V(p) for p in P]; D_=[0]; [D_.append(D_[-1]+(b-a).length) for a,b in zip(P,P[1:])]; L_=D_[-1]; m=max(4,int(L_/pas)); q=[]
    for i in range(m+1):
        s=L_*i/m; j=max(k for k in range(len(D_)-1) if D_[k]<=s+1e-6); q.append((P[j].lerp(P[j+1],(s-D_[j])/max(1e-6,D_[j+1]-D_[j])),(P[j+1]-P[j]).normalized(),perlin.noise(V((s*1.05,g*3.1,.7)))+.55*perlin.noise(V((s*3.3,g*1.7,4.)))))
    s0=np.quantile([x[2] for x in q],1-part) if part<1 else -9; vs=[];fs=[]; av=False; K=7
    for i,(p,u,t) in enumerate(q):
        k=min(1,max(0,(t-s0)/.12))*min(1,(i+.4)*pas/.10,(m-i+.4)*pas/.10); k=k**.5; ok=k>.05
        if ok:
            w=u.cross(Z).normalized(); n=w.cross(u); e=ep*k*(1+.5*max(0,t-s0)); a=l*(.52+.10*min(1,max(0,t)))*(.55+.45*k); vs+=[p+w*(a*cos(pi*j/(K-1)))+n*(e*sin(pi*j/(K-1))**.8+base-(.05*k if j in(0,K-1) else 0)) for j in range(K)]; b=len(vs)
            if av: fs+=[(b-2*K+j,b-K+j,b-K+j+1,b-2*K+j+1) for j in range(K-1)]
            else: fs.append(tuple(b-K+j for j in range(K)))
        elif av: b=len(vs); fs.append(tuple(b-1-j for j in range(K)))
        av=ok
    return [objet('neigef',vs,fs,X.neige,True)] if fs else []
SANS=('meuleb','loup','pelage','mechesb','collier','bois','morue','paille','oreille','neige','neigef','bannb','galon','galonb','drapeb','pointe','auvent','noeud','ambre','sous','bardeaux','motte','vasque','buche_','roc_','umbo','dragon','oeil','atre','sole','suie','table','masse')   # la neige du ciel ne s'y pose pas (ou l'a déjà)
PEU=('caisse','etabli','foin','bot','plk')   # il n'y en reste qu'un peu
IGNORE=('feu','dra','frange','glacon','gazon','brins','houppe','corde','lien','lueur','treillis')                                                         # et ne les voit même pas
def neige_ciel(O,x0,x1,y0,y1,part=.5,ep=.11,g=0,pas=.055,sol=None,chemin=None,ech=.75,zmax=99.):
    """la neige tombée du ciel : on regarde d'en haut ce qui la reçoit (sol, rochers, piliers, poutres) et on la pose dessus, épaisse au plat, amincie aux bords.
    sol(x,y) : ce qui tient au sol, 0 (rien) à 1 ; chemin(x,y) : ce que les pas ont dégagé, 0 à 1"""
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); V_=[];F_=[];K_=[]; k=0
    for o in O:
        if o.type not in('MESH','CURVE') or o.name.split('.')[0] in IGNORE: continue
        e=o.evaluated_get(dg); me=e.to_mesh(); m=len(me.vertices)
        if not m: e.to_mesh_clear(); continue
        c=np.empty(m*3,np.float32); me.vertices.foreach_get('co',c); mw=np.array(o.matrix_world); V_.append(c.reshape(-1,3)@mw[:3,:3].T+mw[:3,3]); ps=[tuple(i+k for i in f.vertices) for f in me.polygons]; F_+=ps; K_+=[0 if o.name.split('.')[0] in SANS else .25 if o.name.split('.')[0] in PEU else 1]*len(ps); k+=m; e.to_mesh_clear()
    b=BVHTree.FromPolygons(np.concatenate(V_).tolist(),F_) if V_ else None; nx,ny=int((x1-x0)/pas)+1,int((y1-y0)/pas)+1; H=np.full((ny,nx),-9.); N=np.zeros((ny,nx)); ok=np.zeros((ny,nx),bool); bas=V((0,0,-1)); T_=np.empty((ny,nx))
    for j in range(ny):
        for i in range(nx):
            x,y=x0+i*pas,y0+j*pas; p,n,q,_=b.ray_cast(V((x,y,30)),bas); s=sol(x,y) if sol else 0
            if p is None or p.z<.03: H[j,i]=max(0,p.z if p else 0); N[j,i]=1; ok[j,i]=s>.02; T_[j,i]=_fbm(x*ech,y*ech,g+.7)-1.2*(1-s)-(1.6*chemin(x,y) if chemin else 0)
            else: H[j,i]=p.z; N[j,i]=abs(n.z); ok[j,i]=K_[q]>0 and p.z<zmax; T_[j,i]=_fbm(x*ech,y*ech,g+.7)+.12-(1-K_[q])-(1.6*chemin(x,y) if chemin and p.z<.45 else 0)
    haut=nd.maximum_filter(H,3)-H>1.2; g_=nd.distance_transform_edt(~haut)*pas; T_=np.where(H<.6,T_-1.1*np.clip(1-g_/.42,0,1),T_)   # sous l'égout d'un toit, le sol reste nu : pas de bord en dents de scie
    N=nd.gaussian_filter(N,.8); pente=N>.70; ch=np.zeros_like(ok)   # un vide à côté : la neige s'y amincit, puis plonge sous l'arête
    for dy,dx in((0,1),(0,-1),(1,0),(-1,0)): ch|=(H-np.roll(H,(dy,dx),(0,1)))>.11
    d=nd.distance_transform_edt(~ch)*pas; val=T_[ok&(T_>-.9)]; s0=np.quantile(val,1-part) if len(val) else 0; q=(T_-s0)/.15; t=np.where(q>0,ep*np.sqrt(np.clip(q,0,1))*(1+.6*np.clip(T_-s0,0,1)),np.clip(q,-1,0)*.05); t=np.where(t>0,t*np.sqrt(np.clip(d/.10,0,1))*np.sqrt(np.clip((N-.70)/.18,0,1)),t); m_=ok&pente; m_&=~(m_&(t>0)&~nd.binary_opening(m_&(t>0),np.ones((3,3)))); t=np.where(m_,t,-.045); t=np.where(t>0,nd.gaussian_filter(np.maximum(t,0),.7),t); t=np.where(ch,np.minimum(t,-.035),t); t=np.where(t<=0,np.minimum(t,-.004)/np.clip(N,.25,1),t); Zz=H+t
    vs=[];ix=-np.ones((ny,nx),int); fs=[]
    for j in range(ny-1):
        for i in range(nx-1):
            c=((j,i),(j,i+1),(j+1,i+1),(j+1,i)); h=[H[q] for q in c]
            if max(t[q] for q in c)<=0 or max(h)-min(h)>.11 or not all(ok[q] for q in c): continue
            for q in c:
                if ix[q]<0: ix[q]=len(vs); vs.append((x0+q[1]*pas,y0+q[0]*pas,Zz[q]))
            fs.append(tuple(int(ix[q]) for q in c))
    e_={(f[i],f[(i+1)%4]) for f in fs for i in range(4)}; bas_={}   # une jupe sous le bord : la plaque a une épaisseur, elle ne flotte pas
    for a,c in list(e_):
        if (c,a) in e_: continue
        for q in(a,c):
            if q not in bas_: bas_[q]=len(vs); vs.append((vs[q][0],vs[q][1],vs[q][2]-.075))
        fs.append((c,a,bas_[a],bas_[c]))
    return [objet('neige',vs,fs,X.neige,True)] if fs else []
def sol_boreal(a_,b_,g=0,amp=.45,bord_=.80): return terre_battue(autour(a_,b_,amp,g),bord_,X.gel)
def touffes(P,h=.42,n=22): return [brins(n,.10,h*U(.75,1.2),.85,X.paille_,.020,.8,(x,y,0)) for x,y in P]
# ======== les entrelacs
def _ruban(nom,C,l,ep,mat,n):
    """des rubans bombés : C, une liste de lignes de points (point, ferme) ; l : largeur, ep : hauteur ; n : la normale du panneau"""
    vs=[];fs=[];fl=[]; K=5; n=V(n);
    for P,ferme in C:
        k0=len(vs); m=len(P)
        for i,p in enumerate(P):
            a=P[(i-1)%m] if ferme or i else P[0]; b=P[(i+1)%m] if ferme or i<m-1 else P[-1]; u=(b-a).normalized(); w=u.cross(n).normalized()
            for j in range(K): c=cos(pi*j/(K-1)); s=sin(pi*j/(K-1)); vs.append(p+w*(l/2*c)+n*(ep*s-(.02 if j in(0,K-1) else 0))); fl.append((i*.05+k0*.013,l*c,ep*s))
        fs+=[(k0+i*K+j,k0+((i+1)%m)*K+j,k0+((i+1)%m)*K+j+1,k0+i*K+j+1) for i in range(m if ferme else m-1) for j in range(K-1)]
    return _bloc(nom,vs,fs,fl,[mat],lisse=True)
def tresse(a,b,n,l,brins_=2,pas=.62,e=None,mat=None,points=True):
    """une tresse sculptée en relief, de a à b, sur la face de normale n ; l : largeur de la tresse"""
    a,b,n=V(a),V(b),V(n).normalized(); u=(b-a).normalized(); w=u.cross(n).normalized(); L_=(b-a).length; k=max(1,round(L_/pas)); lam=L_/k; e=e or l*(.24 if brins_==2 else .19); A=l/2-e/2; C=[]; m=int(k*18)
    for j in range(brins_):
        P=[]
        for i in range(m+1): s=L_*i/m; f=tau*(s/lam+j/brins_); y,z=(A*sin(f),cos(f)) if brins_==2 else (A*sin(f),sin(2*f)); P.append(a+u*s+w*y+n*(.016*(1+z)))
        C.append((P,False))
    O=[_ruban('tresse',C,e,.022,mat or X.taille,n)]
    if points and brins_==2: O+=[x for i in range(2*k) for x in _pastille(a+u*(lam*(i/2+.25)),n,l*.13,mat)]
    return O
def _pastille(p,n,r,mat=None): return [_bloc('point',*_disque(p,V(n),r),None,[mat or X.taille],lisse=True)]
def _disque(p,n,r,m=8):
    w=n.cross(V((.31,.52,.79))).normalized(); u=n.cross(w); p=V(p); return [p+n*.035]+[p+w*(r*cos(tau*i/m))+u*(r*sin(tau*i/m)) for i in range(m)],[(0,1+i,1+(i+1)%m) for i in range(m)]
def noeud(p,l,h,n=(0,-1,0),genre='long',mat=None,e=None,cadre=False):
    """un nœud d'entrelacs dans un rectangle l x h centré en p : 'long' (la figure des bannières), 'rond' (trois boucles et un anneau), 'losange' (portes)"""
    p,n=V(p),V(n).normalized(); w=V((0,0,1)).cross(n).normalized() if abs(n.z)<.9 else V((1,0,0)); v=n.cross(w); v=v if v.z>=0 or abs(n.z)>.9 else -v; e=e or l*.085; m=120; P=lambda x,y,z:p+w*(x*l/2)+v*(y*h/2)+n*(.014*(1+z)); C=[]
    if genre=='long':   # deux amandes pointues prises l'une dans l'autre, et un huit couché qui les lace
        T_=np.linspace(0,tau,m,False); C=[([P(.56*sin(f)*abs(sin(f)),d*.38+.60*cos(f),d*cos(3*f)) for f in T_],True) for d in(-1,1)]+[([P(.92*sin(2*f),.50*cos(f),cos(5*f+.6)) for f in T_],True)]
    elif genre=='rond':
        C.append(([P((sin(f)+2*sin(2*f))/2.75,(cos(f)-2*cos(2*f))/2.75,-sin(3*f)) for f in np.linspace(0,tau,m,False)],True)); C.append(([P(.60*sin(f),.60*cos(f),sin(6*f)) for f in np.linspace(0,tau,m,False)],True))
    else:
        C.append(([P(.85*sin(2*f),.95*sin(3*f+pi/2),cos(5*f)) for f in np.linspace(0,tau,m,False)],True))
    O=[_ruban('noeud',C,e,.020,mat or X.taille,n)]
    if cadre: q=[(-1,-1),(1,-1),(1,1),(-1,1)]; O+=[_ruban('noeud',[([P(x*1.08,y*1.05,0) for x,y in q]+[P(-1.08,-1.05,0)],False)],e*1.1,.03,mat or X.taille,n)]
    return O
def planche_sculptee(a,b,l,ep,n,brins_=3,pas=.60,marge=.14,mat=None,champ=True):
    """une rive ou un poteau sculpté : la pièce de bois, une gorge sombre bordée de deux baguettes, la tresse en relief dedans ; n : la face sculptée"""
    a,b,n=V(a),V(b),V(n).normalized(); u=(b-a).normalized(); w=u.cross(n).normalized(); O=madriers('rive',[(a,b,l,ep,n)],mat or X.sculpte,.026,.006,.7); f=n*(ep/2); c,d=a+u*marge+f,b-u*marge+f; t=l*.64
    O+=madriers('gorge',[(c,d,t,.012,n)],X.fond,.003,0,9)+madriers('baguette',[(c+w*s*(t/2+.016),d+w*s*(t/2+.016),.036,.052,n) for s in(-1,1)]+[(q-w*(t/2+.03),q+w*(t/2+.03),.036,.052,n) for q in(c,d)],X.taille if champ else X.sculpte,.010,.003,.8)
    return O+tresse(c+u*.03+n*.006,d-u*.03+n*.006,n,t*.90,brins_,pas)
def poteau_sculpte(p,h,l=.36,faces=((0,-1,0),(1,0,0)),z0=.42,z1=.30,socle=True,brins_=3,pas=.60):
    """un poteau carré : base moulurée, chapiteau, et la tresse sur les faces qu'on voit"""
    p=V(p); O=madriers('poteau',[(p,p+Z*(h-.03),l,l)],X.sculpte,.03,.006); m=[]
    for z,q,e in((.10,.16,.20),(.27,.09,.14)) if socle else (): m.append((p+Z*(z-e/2),p+Z*(z+e/2),l+q,l+q))
    for z,q,e in((h-.08,.16,.16),(h-.22,.07,.11)): m.append((p+Z*(z-e/2),p+Z*(z+e/2),l+q,l+q))
    O+=madriers('moulure',m,X.sculpte,.025,.005)
    for f in faces:
        f=V(f); c,d=p+Z*z0+f*(l/2),p+Z*(h-z1-.02)+f*(l/2); w=Z.cross(f).normalized(); t=l*.70; O+=madriers('gorge',[(c,d,t,.012,f)],X.fond,.003,0,9)+madriers('baguette',[(c+w*s*(t/2+.012),d+w*s*(t/2+.012),.030,.045,f) for s in(-1,1)]+[(q-w*(t/2),q+w*(t/2),.030,.045,f) for q in(c,d)],X.taille,.008,.003,.8)+tresse(c+Z*.03+f*.006,d-Z*.03+f*.006,f,t*.88,brins_,pas)
    return O
# ======== la tête de dragon
_DR={}
def _galbe(vs,fs,tours=2):
    """le relief d'une sculpture, point par point : 1 sur les crêtes, 0 au fond des creux, .5 au plat (le courbure moyenne, lissée)"""
    from scipy.sparse import coo_matrix,diags; n=len(vs); e=np.concatenate([fs[:,[0,1]],fs[:,[1,2]],fs[:,[2,0]]]); W=coo_matrix((np.ones(len(e)*2),(np.concatenate([e[:,0],e[:,1]]),np.concatenate([e[:,1],e[:,0]]))),(n,n)).tocsr(); W.data[:]=1; W=diags(1/np.maximum(1,np.asarray(W.sum(1)).ravel()))@W
    fn=np.cross(vs[fs[:,1]]-vs[fs[:,0]],vs[fs[:,2]]-vs[fs[:,0]]); no=np.zeros_like(vs); [np.add.at(no,fs[:,k],fn) for k in range(3)]; no/=np.maximum(1e-9,np.linalg.norm(no,axis=1,keepdims=True)); lisse=vs
    for _ in range(5): lisse=W@lisse
    c=((vs-lisse)*no).sum(1)
    for _ in range(tours): c=W@c
    return np.clip(.5+c/(np.percentile(np.abs(c),93)*2),0,1)
def dragon_mesh():
    """une tête de proue, sculptée par calcul : col en langue sur le pignon, crinière de plumes, crâne, arcade, bec crochu, gueule ouverte ; elle regarde -Y, 0 au faîte, haute de 1,4"""
    if 'd' in _DR: return _DR['d']
    from skimage.measure import marching_cubes; e=.0145; ax=[np.arange(a,b,e) for a,b in((-.44,.44),(-1.18,.80),(-.92,1.42))]; Xg,Yg,Zg=[q.astype(np.float32) for q in np.meshgrid(*ax,indexing='ij')]; A_=np.abs(Xg); Fg=-Yg; f=np.full(Xg.shape,9.,np.float32); T_=.30   # T_ : la tête est posée plus bas que dans ses propres cotes
    def cap(P,k=.06,sym=False,plat=1.,t_=0.):
        """une chaîne de cônes arrondis : (x, avant, haut, rayon)"""
        nonlocal f; g=np.full(Xg.shape,9.,np.float32); xx=A_ if sym else Xg
        for (x0,f0,z0,r0),(x1,f1,z1,r1) in zip(P,P[1:]):
            z0,z1=z0-t_,z1-t_; d=np.array((x1-x0,f1-f0,z1-z0)); q=d@d+1e-9; t=np.clip(((xx-x0)*d[0]+(Fg-f0)*d[1]+(Zg-z0)*d[2])/q,0,1); g=np.minimum(g,np.sqrt(((xx-x0-t*d[0])*plat)**2+(Fg-f0-t*d[1])**2+(Zg-z0-t*d[2])**2)-(r0+(r1-r0)*t))
        union(g,k); return g
    def ell(c,r,inc=0.,lac=0.):
        a,b,z=A_-c[0],Fg-c[1],Zg-(c[2]-T_); ci,si=cos(inc),sin(inc); b,z=b*ci+z*si,-b*si+z*ci; cl,sl=cos(lac),sin(lac); a,b=a*cl+b*sl,-a*sl+b*cl; return (np.sqrt((a/r[0])**2+(b/r[1])**2+(z/r[2])**2)-1)*min(r)
    def union(g,k): nonlocal f; h=np.maximum(k-np.abs(f-g),0)/k; f=np.minimum(f,g)-h*h*k*.25
    def moins(g,k=.03): nonlocal f; g=-g; h=np.maximum(k-np.abs(f-g),0)/k; f=np.maximum(f,g)+h*h*k*.25
    # le col : une langue qui descend sur le pignon, puis monte en S
    col=[(0,.15,-.86,.030),(0,.14,-.62,.150),(0,.11,-.34,.215),(0,.04,-.04,.240),(0,-.05,.22,.222),(0,-.08,.46,.205),(0,-.02,.68,.200),(0,.09,.82,.200)]; g=cap(col,.01,plat=1.10)
    # les plumes taillées du col : rangs de feuilles pointues, en relief, sur les flancs ; des côtes sous la gorge
    s=(Zg+1.0)/.195; an=np.arctan2(A_,-(Fg-np.interp(Zg,[c[2] for c in col],[c[1] for c in col])))/pi   # 0 : la nuque, 1 : la gorge
    r_=np.floor(s); u=an*5.0+.5*(r_%2); fr=s-r_; pl=np.abs(u-np.floor(u)-.5)*2; feuille=np.clip((fr-pl**1.5*.72)*4.5,0,1)*(1-.55*fr)+.16*(pl<.10); gor=np.clip((an-.70)/.03,0,1); feuille=feuille*(1-gor)+gor*(.22+.22*np.sin(Zg*58)); prox=np.clip(1-np.abs(g)/.06,0,1)*np.clip((.74-Zg)/.10,0,1)*np.clip((Zg+.86)/.1,0,1); f=f-.050*feuille*prox
    # le crâne, le bec, la mâchoire
    union(ell((0,.17,1.17),(.215,.290,.205)),.07); cap([(0,.30,1.22,.170),(0,.56,1.225,.138),(0,.80,1.185,.116),(0,.95,1.085,.072),(0,.990,.955,.018)],.06,False,.90,T_); cap([(0,.13,1.00,.140),(0,.36,.815,.100),(0,.57,.672,.088),(0,.73,.655,.068),(0,.83,.735,.018)],.05,False,.86,T_)
    moins(ell((0,.60,.930),(.32,.31,.096),-.24),.04)                                                     # la gueule
    union(ell((.150,.16,1.055),(.085,.150,.115),.3),.05); union(ell((.130,.36,1.350),(.082,.195,.052),-.16,-.28),.03)   # joue, arcade
    moins(ell((.215,.375,1.245),(.080,.090,.064)),.02)                                                  # l'orbite
    union(ell((.075,.86,1.235),(.054,.074,.050)),.02); moins(ell((.108,.905,1.215),(.032,.038,.026)),.015)  # la narine
    for i in range(4): moins(ell((.150,.50+.080*i,1.180-.012*i),(.11,.014,.090),.35),.012)                   # les rides du mufle
    cap([(.090,.44,1.360,.030),(.078,.66,1.348,.030),(.062,.84,1.298,.026)],.02,True,1.,T_)                  # l'arête du bec
    cap([(.150,.00,1.300,.080),(.215,-.18,1.425,.074),(.235,-.36,1.520,.040),(.215,-.45,1.60,.010)],.03,True,1.,T_); moins(ell((.272,-.19,1.432),(.036,.150,.040),-.62),.015)   # l'oreille, creusée
    # la crinière : des mèches pointues qui se retroussent
    for i,(ff,zz,lg,mo) in enumerate(((.00,1.40,.27,.05),(-.13,1.31,.33,.02),(-.205,1.12,.33,-.03),(-.235,.90,.29,-.07),(-.235,.68,.25,-.09),(-.21,.46,.20,-.08))):
        for x in((0,.115) if i else (.060,)): cap([(x,ff+.10,zz-.02,.085),(x*1.30,ff-lg*.42,zz+mo*.45-.02,.074),(x*1.45,ff-lg*.78,zz+mo*1.5-.05,.042),(x*1.5,ff-lg*1.06,zz+mo*2.3-.07,.005)],.012,x>0,1.,T_)
    # la volute de la joue
    cap([(.172+.02*sin(t),.05-.120*t/6*cos(t)-.02,1.045+.120*t/6*sin(t),.026) for t in np.linspace(1.2,7.6,16)],.010,True,1.,T_)
    vs,fs,_,_=marching_cubes(f,0,spacing=(e,)*3); vs=vs+[a[0] for a in ax]; fs=fs[:,::-1]; ga=_galbe(vs,fs); me=bpy.data.meshes.new('dragon'); me.from_pydata(vs.tolist(),[],fs.tolist()); a=me.attributes.new('galbe','FLOAT','POINT'); a.data.foreach_set('value',ga.astype(np.float32)); me.materials.append(X.dragon); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); me.use_fake_user=True; _DR['d']=me; return me
def m_dragon(c=(.155,.088,.049)):
    """le bois des têtes sculptées : les creux noircis de goudron, les crêtes polies par le vent"""
    m=m_vieux('dragonb',c,.04,.25,0,.05,4.5,(.60,.42,.24),.80,.25); t=m.node_tree; p=t.nodes['Principled BSDF']; av=p.inputs['Base Color'].links[0].from_socket; a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='galbe'; s=a.outputs['Fac']; k=mixc(t,plage(t,s,.10,.46,.92,0),av,tuple(x*.13 for x in c)); L(t,mixc(t,plage(t,s,.58,.95,0,.62),k,(.66,.46,.265)),p.inputs['Base Color']); return m
def dragon(p,s=1.,a=0,neige=True,pen=0.,medaillon=True):
    """la tête de proue : a=0, elle regarde la façade (-Y)"""
    if not hasattr(X,'dragon'): X.dragon=m_dragon(); veille(X.dragon)
    o=bpy.data.objects.new('dragon',dragon_mesh()); bpy.context.collection.objects.link(o); O=[o]+spheres([(k*.176,-.40,.950) for k in(-1,1)],.050,X.oeil,2); q=lambda z:z-.30
    cr=lambda x,f1,z,l,av=0.: tube('croc',[(x*.96,-f1,q(z)+(.055 if l>0 else -.045)),(x,-f1,q(z)),(x*.95,-f1-av,q(z-l*.82))],lambda u:.023*min(1,1.5*(1-u))+.003,X.osse,res=2)
    O+=[cr(k*x,f1,z,l) for k in(-1,1) for x,f1,z,l in((.055,.86,1.10,.16),(.088,.74,1.10,.09),(.104,.63,1.10,.09),(.110,.52,1.09,.07))]+[cr(k*x,f1,z,-l) for k in(-1,1) for x,f1,z,l in((.044,.75,.700,.16),(.078,.61,.735,.09),(.090,.50,.785,.08))]
    O.append(tube('langue',[(0,-.30,q(.90)),(0,-.48,q(.835)),(0,-.62,q(.840)),(0,-.70,q(.90))],lambda u:.050*(1-.55*u),X.cuir,res=3))
    if medaillon: O+=ici(penche([rond('boss',(0,0,0),[(.165,-.10),(.165,.0),(.150,.022),(.128,.022),(.120,.008),(.001,.012)],X.dragon,24)],(0,0,0),'X',G*.96),(0,-.335,-.40))+noeud((0,-.350,-.40),.20,.21,(0,-1,.06),'rond',e=.026)
    if neige: O+=neige_fil([(0,-.42,q(1.375)),(0,-.20,q(1.380)),(0,.02,q(1.400)),(0,.14,q(1.44)),(0,.25,q(1.45))],.13,.040,.8,s*7,.015)
    if pen: penche(O,(0,0,0),'X',pen)
    return ici(O,p,a,s)
# ======== les pièces du village
def bouclier_b(p,r=.42,a=0,pen=0.,g=0):
    """un bouclier rond de planches peintes : quartiers aux couleurs du camp et crème, cercle de cuir clouté, umbo de fer (dos contre le mur, y=0)"""
    n=32; vs=[];fs=[];mi=[]; K=8
    for j,(q,z) in enumerate(((.0,.075),(.30,.070),(.62,.055),(.94,.030),(.94,-.02))): vs+=[(r*q*cos(tau*i/n+.12),-z*r/.42-.03,r*q*sin(tau*i/n+.12)) for i in range(n)]
    for j in range(4):
        for i in range(n): fs.append((j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n)); mi.append(0 if (i*K//n+g)%2 else 1)
    O=[_bloc('ecu',vs,fs,[(z+9,x,y) for x,y,z in vs],[X.creme_,X.bleui],mi)]+[tube('cercle',[(r*.97*cos(tau*i/28),-.045,r*.97*sin(tau*i/28)) for i in range(28)],r*.062,X.boisc2,True,3)]+penche([rond('umbo',(0,0,.05),[(r*.30,0),(r*.29,.03),(r*.20,.05),(r*.17,.10),(r*.09,.135),(.001,.145)],X.ferclair,18)],(0,0,0),'X',G)+spheres([(r*.97*cos(tau*(i+.5)/12),-.075,r*.97*sin(tau*(i+.5)/12)) for i in range(12)],r*.032,X.ferclair)
    O+=madriers('rayon',[((r*.30*cos(q),-.045-.034*r/.42,r*.30*sin(q)),(r*.92*cos(q),-.050,r*.92*sin(q)),.013,.02,(0,1,0)) for q in(tau*(i+.0)/K+.12 for i in range(K))],X.creux,.002,0)
    if pen: penche(O,(0,0,0),'X',pen)
    return ici(O,p,a)
def etoffe(nom,fn,nx,ny,mat=None,ep=.02,bord_=True):
    """une étoffe épaisse : fn(u,v) de 0 à 1 ; galon brodé au bord"""
    vs=[fn(i/nx,j/ny) for j in range(ny+1) for i in range(nx+1)]; o=objet(nom,vs,[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)],mat or X.drap); e=o.modifiers.new('e','SOLIDIFY'); e.thickness=ep; e.offset=0; return o
def banniere_b(l,h,noeud_=True,dents=1,barre=True,haut_=0.):
    """une bannière de laine : galon double, nœud brodé, bas en pointe (dents=1) ou à trois pointes (dents=3) ; accrochée en z=0, contre y=0"""
    bas=lambda x:(1-abs(x)/(l/2)) if dents==1 else max(1-abs(x)/(l*.30),(abs(x)-l*.30)/(l*.20)*.55); cr=.20 if dents==1 else .26; f0=U(0,6); y=lambda x,z:-.075-.030*sin(x*8/l+z*2.2+f0)*min(1,-z*1.4)
    P=lambda u,v:((u-.5)*l,y((u-.5)*l,-v*h),-v*(h*(1-cr)+h*cr*bas((u-.5)*l))); o=etoffe('bannb',P,16,20); O=[o]
    def ligne(k,e):   # le galon suit le bord
        Q=[V(P(.5+(x-.5)*k,.015)) for x in(0,)]+[V(P(.5+(-.5)*k,v)) for v in np.linspace(.03,.985-.02*(1/k-1),18)]+[V(P(.5+x*k,.985-(1-k)*.45*l/h*1.4)) for x in np.linspace(-.5,.5,25)]+[V(P(.5+.5*k,v)) for v in np.linspace(.985-.02*(1/k-1),.03,18)]; return ([q+V((0,-.018,0)) for q in Q],False)
    O.append(_ruban('galon',[ligne(.93,0)],l*.055,.012,X.brode,(0,-1,0)))
    if l>.6: O.append(_ruban('galon',[ligne(.78,0)],l*.022,.010,X.brode,(0,-1,0)))
    if noeud_: O+=noeud((0,-.125,-h*.43),l*.56,min(h*.50,l*1.30),(0,-1,0),'long',X.brode,l*.052)
    if barre: O+=troncs_('barre',[((-l*.64,-.07,.03),(l*.64,-.07,.03),.042,.036)],X.boisc2)+[tube('corde',[(k*l*.42,-.07,.03),(k*l*.42,-.06,.10+haut_)],.018,X.corde,res=2) for k in(-1,1)]
    return O
def bande_b(l,h,couche=False,brins_=2,barre=True):
    """une longue bande de laine tissée d'un entrelacs : debout (l de large, h de haut, frange au bas) ou couchée, en frise (l de long, h de haut) ; accrochée en z=0, contre y=0"""
    f0=U(0,6); n=max(1,round(l/.85)); e=min(l,h)
    if couche:
        y=lambda x,z:-.055-.016*sin(x*5+f0)*min(1,-z*3); P=lambda u,v:((u-.5)*l,y((u-.5)*l,-v*h),-v*h-.035*abs(sin(pi*n*u))*(1-.4*v)); O=[etoffe('bannb',P,max(16,int(l*9)),6)]
        O.append(_ruban('galon',[([V(P(u,v))+V((0,-.016,0)) for u in np.linspace(.004,.996,max(20,int(l*10)))],False) for v in(.08,.92)],h*.060,.010,X.brode,(0,-1,0)))
        O+=tresse((-l/2+.08,-.085,-h*.52),(l/2-.08,-.085,-h*.52),(0,-1,0),h*.54,brins_,h*1.55,h*.080,X.brode,False)
        return O+troncs_('barre',[((-l/2-.10,-.045,.02),(l/2+.10,-.045,.02),.034,.030)],X.boisc2)+[tube('lien',[(l*(i/n-.5)+.035*cos(tau*j/10)*0,-.045+.045*cos(tau*j/10),.02+.045*sin(tau*j/10)) for j in range(11)],.013,X.corde,res=2) for i in range(n+1)]
    y=lambda x,z:-.075-.022*sin(x*7/l+z*2.1+f0)*min(1,-z*1.4); P=lambda u,v:((u-.5)*l,y((u-.5)*l,-v*h),-v*h); O=[etoffe('bannb',P,12,max(16,int(h*9)))]
    O.append(_ruban('galon',[([V(P(u,v))+V((0,-.016,0)) for v in np.linspace(.01,.985,max(20,int(h*10)))],False) for u in(.07,.93)],l*.055,.010,X.brode,(0,-1,0)))
    O+=tresse((0,-.122,-.12),(0,-.122,-h+.14),(0,-1,0),l*.54,brins_,l*1.5,l*.078,X.brode,False)+madriers('galonb',[((-l/2+.02,-.095,-h+.05),(l/2-.02,-.095,-h+.05),.05,.03)],X.brode,.006,0)
    O+=[tube('frange',[(l*(i/13-.5)*.98,y(l*(i/13-.5),-h),-h+.01),(l*(i/13-.5)*.98+U(-.01,.01),y(l*(i/13-.5),-h)-.012,-h-U(.09,.13))],.013,X.brode,res=1) for i in range(14)]
    return O+(troncs_('barre',[((-l*.66,-.07,.03),(l*.66,-.07,.03),.042,.036)],X.boisc2)+[tube('corde',[(k*l*.40,-.07,.03),(k*l*.40,-.05,.12)],.018,X.corde,res=2) for k in(-1,1)] if barre else [])
def mat_b(p,h,l=1.30,H=.58,a=0.,pied=True):
    """le fanion des peuples, sur une hampe de bois goudronné : ferrures, tours de corde, pointe de fer ; a : l'angle du corps de bâtiment qui le porte (le vent souffle toujours vers la droite de l'écran)"""
    d=drapeau((0,0,0),h,l,H,VENT-a); [bpy.data.objects.remove(o) for o in d[:-1]]; O=d[-1:]+troncs_('hampe',[((0,0,-.05),(0,0,h),.062,.044)],X.brun)+liens((0,0,h-.12),.058,3,e=.016)+liens((0,0,h-.10-H*.98),.060,3,e=.016)
    O+=[rond('pointe',(0,0,h-.02),[(.050,0),(.062,.03),(.050,.06),(.030,.09),(.052,.17),(.001,.36)],X.ferclair,10)]
    if pied: O+=blocs('cale',[((.15*cos(t),.15*sin(t),.07),(.10,.085,.11),t) for t in(.4,1.7,2.9,4.1,5.4)],X.moellon,.4,.16)
    return ici(O,p)
def fenetre_b(l=.42,h=.72,prof=.05):
    """une fenêtre éclairée : treillis de losanges devant la lueur, cadre de madriers, appui (milieu du bas en 0, contre y=0)"""
    O=[objet('ambre',[(-l/2,-.012,0),(l/2,-.012,0),(l/2,-.012,h),(-l/2,-.012,h)],[(0,1,2,3)],X.ambre,False)]; n=max(2,round(l/.17)); pas=l/n; B=[]
    for s in(-1,1):
        for i in range(-int(h/pas/1.35)-1,n+int(h/pas/1.35)+2):   # les bâtons du treillis, coupés au cadre
            x0=-l/2+i*pas; q=[(x0+s*t*pas/1.35/pas*1.0,t) for t in(0,h)]; (xa,za),(xb,zb)=q
            def coupe(xa,za,xb,zb):
                t0,t1=0.,1.
                for lim,sg in((-l/2,1),(l/2,-1)):
                    d0,d1=(xa-lim)*sg,(xb-lim)*sg
                    if d0<0 and d1<0: return None
                    if d0<0: t0=max(t0,d0/(d0-d1))
                    elif d1<0: t1=min(t1,d0/(d0-d1))
                return None if t1-t0<.04 else ((xa+(xb-xa)*t0,-.03,za+(zb-za)*t0),(xa+(xb-xa)*t1,-.03,za+(zb-za)*t1))
            c=coupe(xa,za,xb,zb); B+=[(*c,.026,.022,(0,1,0))] if c else []
    O+=madriers('treillis',B,X.creux,.004,0,9)+madriers('cadre',[((k*(l/2+.045),-.045,-.09),(k*(l/2+.045),-.045,h+.09),.10,.12,(0,1,0)) for k in(-1,1)]+[((-l/2-.13,-.055,z),(l/2+.13,-.055,z),e,.13,(0,1,0)) for z,e in((-.05,.10),(h+.05,.10))],X.boisc2,.014)
    return O
def porte_b(l,h,ep=.09,noeuds=True):
    """la porte à deux battants : planches, pentures de fer, nœuds sculptés, anneaux ; jambages compris (seuil en 0, contre y=0)"""
    O=bardage(-l/2,l/2,0,h,-ep/2,.19,X.boisc2 if noeuds else X.planche,ep)+[boite('fente',-.016,.016,-ep-.012,0,0,h,X.noir,0)]
    for k in(-1,1):
        O+=madriers('penture',[((k*.05,-ep-.004,h*z),(k*(l/2-.02),-ep-.004,h*z),.020,.075,(0,0,1)) for z in(.16,.84)],X.fer,.008,.002)+spheres([(k*x*l/2,-ep-.03,h*z) for x in(.2,.5,.8) for z in(.16,.84)],.024,X.ferclair)
        if noeuds: O+=noeud((k*l*.25,-ep-.006,h*.52),l*.30,h*.44,(0,-1,0),'losange',X.sculpte,.045)
        O+=[tube('anneau',[(k*.12+.055*cos(tau*i/12),-ep-.045,h*.47+.065*sin(tau*i/12)) for i in range(12)],.015,X.ferclair,True,2)]+spheres([(k*.12,-ep-.018,h*.47+.065)],.032,X.ferclair)
    return O
def feu_lueur(p,force=26,r=.12,coul=(1.0,.42,.10)):
    """la lumière d'un feu sur ce qui l'entoure"""
    l=bpy.data.lights.new('lueur','POINT'); l.energy=force; l.color=coul; l.shadow_soft_size=r; o=bpy.data.objects.new('lueur',l); bpy.context.collection.objects.link(o); o.location=p; return [o]
def vasque(p,s=1.,lueur=22):
    """une coupe de fer noir, bûches et flammes"""
    O=[rond('vasque',(0,0,0),[(.10,0),(.14,.02),(.30,.12),(.385,.235),(.41,.25),(.41,.285),(.36,.285),(.27,.17)],X.fer,24)]+troncs_('buche',[((-.22,-.10,.25),(.22,.10,.30),.05,.045),((-.18,.14,.26),(.20,-.12,.31),.045,.04),((.02,-.22,.26),(-.03,.22,.33),.045,.04)],X.creux)+braises((0,0,.24),.26,16,.06)+flammes((0,0,.24),.25,.72,13)
    return ici(O+(feu_lueur((0,-.12,.62),lueur*s*s) if lueur else []),p,0,s)
def tonneau_b(p,r=.24,h=.62,plein=None):
    n=12; B=[((p[0],p[1],p[2]),0)]; vs=[]; D=[]
    for i in range(n):
        a=tau*i/n; c,s_=cos(a),sin(a); D.append((V((c,s_,0)),a))
    O=[]; pr=[(.84,0),(.97,.28),(1.,.5),(.97,.72),(.84,1.)]; V_=[];F_=[];fl=[]; g=hasard()
    for d,a in D:   # douelle par douelle
        t=V((-d.y,d.x,0)); w=r*tau/n*.485; k0=len(V_); o_=float(g.uniform(3,40))
        for q,z in pr: V_+=[V(p)+d*(r*q)+t*(w*q)+Z*(h*z),V(p)+d*(r*q*1.03)+Z*(h*z),V(p)+d*(r*q)-t*(w*q)+Z*(h*z),V(p)+d*(r*q-.04)-t*(w*q*.8)+Z*(h*z),V(p)+d*(r*q-.04)+t*(w*q*.8)+Z*(h*z)]; fl+=[(h*z+o_,w,0),(h*z+o_,0,0),(h*z+o_,-w,0),(h*z+o_,-w,.04),(h*z+o_,w,.04)]
        F_+=[(k0+5*i+j,k0+5*i+5+j,k0+5*i+5+(j+1)%5,k0+5*i+(j+1)%5) for i in range(4) for j in range(5)]+[(k0,k0+1,k0+2,k0+3,k0+4),(k0+24,k0+23,k0+22,k0+21,k0+20)]
    O=[_bloc('douelles',V_,F_,fl,[X.boisc2]),cyl('fondt',(p[0],p[1],p[2]+h*.90),r*.80,r*.80,.02,plein or X.planche,18)]
    return O+[rond('cercle',(p[0],p[1],p[2]+h*z),[(r*k,0),(r*k+.022,0),(r*k+.022,.05),(r*k,.05)],X.fer,24) for z,k in((.10,.915),(.30,.985),(.64,.99),(.84,.925))]
def panier(p,r=.30,h=.36,plein='charbon'):
    """un panier d'osier tressé, plein de charbon, de poisson ou de pommes"""
    m=18; O=[]; C=[]
    for j in range(7):
        z=.03+h*j/6.5; R=r*(.80+.20*j/6); C.append(([V((R*(1+.05*(-1)**(i+j))*cos(tau*i/(2*m)),R*(1+.05*(-1)**(i+j))*sin(tau*i/(2*m)),z)) for i in range(2*m)],True))
    O=[tube('osier',P,.028,X.boisc2,True,2) for P,_ in C]+[tube('osier',[(r*1.02*cos(tau*i/40),r*1.02*sin(tau*i/40),h+.03) for i in range(40)],.034,X.boisc2,True,2),cyl('fondp',(0,0,.02),r*.74,r*.90,h*.75,X.creux,18)]
    if plein=='charbon': O+=[roc((r*.75*(q:=U(0,1)**.5)*cos(a),r*.75*q*sin(a),h+.02+.10*(1-q)),(.07,.06,.055),2500+i,X.houille) for i,a in enumerate(U(0,tau) for _ in range(24))]
    return ici(O,p)
def tas_buches(p,a=0,l=.85,n=5,r=.105):
    """des bûches empilées entre deux piquets, bouts sciés vers -Y"""
    B=[]
    for z in range(n):
        for i in range(n-(z%2)): B.append((((i-(n-(z%2)-1)/2)*r*2.05+U(-.012,.012),-l/2+U(-.06,.04),r+z*r*1.78),((i-(n-(z%2)-1)/2)*r*2.05,l/2,r+z*r*1.78),r*U(.86,1.05)))
    w=n*r+.09; return ici(troncs_('buche',B,X.tronc,X.bout,10)+troncs_('piquet',[((k*w,y,0),(k*(w+.03),y,n*r*2.0+.16),.045,.036) for k in(-1,1) for y in(-l*.28,l*.28)],X.pieu),p,a)
def claie(P,h=.75,pas=.42):
    """une clôture de branches tressées entre des piquets"""
    O=[]; B=[]; Q=[V((*q,0)) for q in P]; T_=[]
    for a,b in zip(Q,Q[1:]):
        m=max(2,round((b-a).length/pas)); B+=[(a.lerp(b,i/m),a.lerp(b,i/m)+Z*h*U(1.0,1.22),.050,.042) for i in range(m+1)]; n=V(((b-a).y,-(b-a).x,0)).normalized()
        for j in range(5): z=h*(.14+.18*j); T_.append(tube('osier',[a.lerp(b,s/(2*m))+n*(.055*(-1)**(s//2+j)*(s%2==0))+Z*(z+U(-.02,.02)) for s in range(-1,2*m+2)],lambda q:.032*(1-.3*q),X.boisc2 if j%2 else X.pieu,res=2))
    return troncs_('piquet',B,X.pieu)+T_
def pieux_b(P,r=.075,bas=.0):
    """des pieux appointés : (x, y, hauteur, dx, dy)"""
    return troncs_('pieu',[((x,y,bas),(x+dx,y+dy,h),r,r*.9) for x,y,h,dx,dy in P],X.pieu,X.boisc2,10,.05,.26)
def echelle_b(a,b,l=.46):
    a,b=V(a),V(b); u=(b-a).normalized(); w=u.cross(Z).normalized(); m=round((b-a).length/.30); return troncs_('montant',[(a+w*k*l/2,b+w*k*l/2+u*.15,.048,.040) for k in(-1,1)],X.boisc2)+troncs_('barreau',[(a.lerp(b,i/m)-w*(l/2+.05),a.lerp(b,i/m)+w*(l/2+.05),.030,.030) for i in range(1,m)],X.boisc2)
def chevrons(A,B,u,n=8,l=.34,s=.075,mat=None):
    """les bouts de chevrons sous l'égout, de A à B ; u : vers le haut du pan"""
    A,B,u=V(A),V(B),V(u).normalized(); return madriers('chevron',[(A.lerp(B,(i+.5)/n)+u*-.02-Z*.05,A.lerp(B,(i+.5)/n)+u*l-Z*.05,s,s) for i in range(n)],mat or X.brun,.012)
# ======== les corps de bâtiment
def flanc(O,x,y=0,z=0): return ici(O,(x,y,z),G)       # une pièce faite pour la façade, posée sur le flanc de droite (+X)
def flanc_g(O,x,y=0,z=0): return ici(O,(x,y,z),-G)    # … sur celui de gauche (-X)
def dos(O,x,y,z=0): return ici(O,(x,y,z),pi)
def pan_b(A,B,C,D,couv='bardeau',neige=.3,g=0,mat=None):
    """un pan de toit A-B (égout) / D-C (haut), sa couverture et sa neige"""
    if couv=='tourbe': return tourbe(A,B,C,D,g=g)+neige_pan(A,B,C,D,neige,.075,g+3,base=.225,bas=.12,haut_=.35,ech=1.3)
    return bardeaux(A,B,C,D,mat=mat)+neige_pan(A,B,C,D,neige,.082,g+3,etire=.8,ech=1.45)
def toit_b(x0,x1,y0,y1,z,h,deb=.50,av=.50,couv='bardeau',neige=(.30,.30),g=0,rive=.42,avant=True,arriere=False,croix=0.,faite=.17,sens=3):
    """un toit à deux pans, faîte le long de Y (z : le haut des murs, h : la montée) : pans, chevrons, faîtière enneigée, rives sculptées
    avant / arriere : la rive porte sa tresse (sinon une planche nue) ; croix : les rives se croisent au faîte et dépassent"""
    c=(x0+x1)/2; k=h/((x1-x0)/2); xa,xb=x0-deb,x1+deb; ya,yb=y0-av,y1+av; zb=z-k*deb; zt=z+h; O=pan_b((xb,ya,zb),(xb,yb,zb),(c,yb,zt),(c,ya,zt),couv,neige[0],g)+pan_b((xa,yb,zb),(xa,ya,zb),(c,ya,zt),(c,yb,zt),couv,neige[1],g+11); ep=.20 if couv=='tourbe' else .06
    for s,x in((-1,xa),(1,xb)):
        u=V((c-x,0,zt-zb)).normalized(); n=V((-u.z,0,u.x)); n=n if n.z>0 else -n
        for y,f,sc in((ya,-1,avant),(yb,1,arriere)):
            e=.075; P0=V((x,y+f*e,zb))-u*.16+n*(ep*.55); P1=V((c,y+f*e*(1 if s>0 else 1.9 if croix else 1),zt))+u*(croix if croix else rive*.22)+n*(ep*.55)
            O+=planche_sculptee(P0,P1,rive,.14,(0,f,0),sens,pas=.56,marge=.12 if not croix else .14) if sc else madriers('rive',[(P0,P1,rive*.86,.13,(0,f,0))],X.brun,.022,.008)
            q=n*(rive*(.5 if sc else .43)); O+=neige_fil([P0+q,P0.lerp(P1,.96)+q],.075,.06,.62,g+x*3+y,.05)
        O+=chevrons((x,ya+.12,zb),(x,yb-.12,zb),u,max(3,round((yb-ya)/.52)))
    if couv!='tourbe': O+=madriers('faite',[((c,ya+.06,zt+.10),(c,yb-.06,zt+.10),faite,faite)],X.brun,.02)+neige_fil([(c,ya+.10,zt+.10+faite/2),(c,yb-.10,zt+.10+faite/2)],faite*.62,.075,.66,g+1.3)
    return O
def pignon_b(x0,x1,z,h,y,trou=None,l=.20,mat=None,z0=0.):
    """un mur de pignon en planches debout, de z0 au rampant ; trou : (x, demi-largeur, haut) d'une porte"""
    c=(x0+x1)/2; w=(x1-x0)/2; ht=lambda x:z+h*(1-min(1,abs(x-c)/w))-.05
    if not trou: return bardage(x0,x1,z0,0,y,l,mat,haut_=ht)
    tx,tl,th=trou; return bardage(x0,tx-tl,z0,0,y,l,mat,haut_=ht)+bardage(tx+tl,x1,z0,0,y,l,mat,haut_=ht)+bardage(tx-tl,tx+tl,th,0,y,l,mat,haut_=ht)
