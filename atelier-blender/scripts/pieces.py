# pieces.py : matières et éléments du décor, communs à toutes les images du jeu
from forge import *
from scipy import ndimage as nd
rng=np.random.default_rng(5)
def ramp(t,sock,pts):
    r=t.nodes.new('ShaderNodeValToRGB'); e=r.color_ramp.elements
    while len(e)<len(pts): e.new(.5)
    for q,(p,c) in zip(e,pts): q.position=p; q.color=(*c,1)
    L(t,sock,r.inputs[0]); return r.outputs[0]
def mixc(t,f,a,b,mode='MIX'):
    n=t.nodes.new('ShaderNodeMix'); n.data_type='RGBA'; n.blend_type=mode
    (L(t,f,n.inputs[0]) if not isinstance(f,(int,float)) else setattr(n.inputs[0],'default_value',f))
    for i,v in((6,a),(7,b)): 
        if isinstance(v,tuple): n.inputs[i].default_value=(*v,1)
        else: L(t,v,n.inputs[i])
    return n.outputs[2]
def bosse(t,p,h,f=.5,d=.03,norm=None):
    b=t.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=f; b.inputs['Distance'].default_value=d; L(t,h,b.inputs['Height'])
    if norm: L(t,norm,b.inputs['Normal'])
    L(t,b.outputs[0],p.inputs['Normal']); return b.outputs[0]
def creuse(t,c,d=.35,force=.75,coul=(.05,.04,.035)):
    ao=t.nodes.new('ShaderNodeAmbientOcclusion'); ao.samples=4; ao.inputs['Distance'].default_value=d; return mixc(t,plage(t,ao.outputs['AO'],.25,.9,force,0),c,coul)
def posn(t):
    g=t.nodes.new('ShaderNodeNewGeometry'); o=t.nodes.new('ShaderNodeTexCoord'); return g,o
def m_pierre(nom='pierre',a=(.52,.49,.43),b=(.66,.63,.56),ech=1.0):
    """blocs taillés, mousse au pied, coulures"""
    m,t,p=nt(nom); g,o=posn(t); s=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,o.outputs['Object'],s.inputs[0]); sn=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,o.outputs['Normal'],sn.inputs[0])
    ab=t.nodes.new('ShaderNodeMath'); ab.operation='ABSOLUTE'; L(t,sn.outputs[0],ab.inputs[0]); gt=t.nodes.new('ShaderNodeMath'); gt.operation='GREATER_THAN'; gt.inputs[1].default_value=.6; L(t,ab.outputs[0],gt.inputs[0])
    mx=t.nodes.new('ShaderNodeMix'); L(t,gt.outputs[0],mx.inputs[0]); L(t,s.outputs[0],mx.inputs[2]); L(t,s.outputs[1],mx.inputs[3]); cb=t.nodes.new('ShaderNodeCombineXYZ'); L(t,mx.outputs[0],cb.inputs[0]); L(t,s.outputs[2],cb.inputs[1])
    br=t.nodes.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value=ech; br.inputs['Brick Width'].default_value=.62; br.inputs['Row Height'].default_value=.27; br.inputs['Mortar Size'].default_value=.018; br.inputs['Mortar Smooth'].default_value=.3; br.inputs['Color1'].default_value=(*a,1); br.inputs['Color2'].default_value=(*b,1); br.inputs['Mortar'].default_value=(.16,.14,.12,1); br.inputs['Bias'].default_value=.1; L(t,cb.outputs[0],br.inputs['Vector'])
    n=bruit(t,2.2,6); c=mixc(t,plage(t,n.outputs[0],.35,.7,0,.55),br.outputs[0],(.30,.27,.22),'MULTIPLY' if 0 else 'MIX'); n2=bruit(t,1.1,5); pied=plage(t,s.outputs[2],.0,1.1,.75,0); mo=t.nodes.new('ShaderNodeMath'); mo.operation='MULTIPLY'; L(t,pied,mo.inputs[0]); L(t,plage(t,n2.outputs[0],.42,.6,0,1),mo.inputs[1]); c=mixc(t,mo.outputs[0],c,(.10,.14,.05))
    L(t,creuse(t,c),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.85; n3=bruit(t,9,5); h=t.nodes.new('ShaderNodeMath'); h.operation='SUBTRACT'; L(t,plage(t,n3.outputs[0],.3,.7,0,.35),h.inputs[0]); L(t,br.outputs[1],h.inputs[1]); bosse(t,p,h.outputs[0],.8,.05); return m
def m_enduit(nom='enduit',c=(.74,.70,.62)):
    m,t,p=nt(nom); n=bruit(t,1.6,7); k=ramp(t,n.outputs[0],[(.3,tuple(x*.62 for x in c)),(.5,c),(.75,tuple(min(1,x*1.12) for x in c))]); L(t,creuse(t,k),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.9; bosse(t,p,bruit(t,14,4).outputs[0],.25,.02); return m
def m_tuile(nom='tuile',c=(.020,.11,.42)):
    """tuiles vernissées bleues"""
    m,t,p=nt(nom); n=bruit(t,3.5,5); k=ramp(t,n.outputs[0],[(.28,tuple(x*.45 for x in c)),(.5,c),(.72,(c[0]*2.2,c[1]*1.9,min(1,c[2]*1.45)))]); L(t,creuse(t,k,.12,.85,(.004,.012,.05)),p.inputs['Base Color']); L(t,plage(t,n.outputs[0],.3,.7,.28,.55),p.inputs['Roughness']); w=t.nodes.new('ShaderNodeTexCoord'); wv=t.nodes.new('ShaderNodeTexWave'); wv.bands_direction='Z'; wv.wave_profile='SAW'; wv.inputs['Scale'].default_value=1.5; L(t,w.outputs['Object'],wv.inputs[0]); bosse(t,p,wv.outputs[1],.55,.05); return m
def m_bois(nom='bois',c=(.24,.13,.06)):
    m,t,p=nt(nom); n=bruit(t,5,6); L(t,creuse(t,ramp(t,n.outputs[0],[(.3,tuple(x*.45 for x in c)),(.55,c),(.75,tuple(x*1.6 for x in c))]),.15),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.8; bosse(t,p,bruit(t,22,4).outputs[0],.4,.02); return m
def m_uni(nom,c,r=.7,met=0,var=.35,ech=4):
    m,t,p=nt(nom); n=bruit(t,ech,5); L(t,ramp(t,n.outputs[0],[(.3,tuple(x*(1-var) for x in c)),(.7,tuple(min(1,x*(1+var)) for x in c))]),p.inputs['Base Color']); p.inputs['Roughness'].default_value=r; p.inputs['Metallic'].default_value=met; return m
def m_feuille(nom,a,b,c):
    """a sombre, b moyen, c clair : varie par arbre et par hauteur"""
    m,t,p=nt(nom); g=t.nodes.new('ShaderNodeTexCoord'); s=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,g.outputs['Generated'],s.inputs[0]); n=bruit(t,2.6,3); ad=t.nodes.new('ShaderNodeMath'); ad.operation='ADD'; L(t,plage(t,s.outputs[2],0,1,-.12,.18),ad.inputs[0]); L(t,n.outputs[0],ad.inputs[1]); k=ramp(t,ad.outputs[0],[(.28,a),(.52,b),(.78,c)]); oi=t.nodes.new('ShaderNodeObjectInfo'); hs=t.nodes.new('ShaderNodeHueSaturation'); L(t,plage(t,oi.outputs['Random'],0,1,.485,.515),hs.inputs['Hue']); L(t,plage(t,oi.outputs['Random'],0,1,.8,1.2),hs.inputs['Value']); L(t,k,hs.inputs['Color']); L(t,hs.outputs[0],p.inputs['Base Color']); p.inputs['Roughness'].default_value=.65; p.inputs['Transmission Weight'].default_value=0; p.inputs['Subsurface Weight'].default_value=0; return m
class Mats: pass
def matieres_decor():
    x=Mats(); x.pierre=m_pierre(); x.marbre=m_enduit(); x.tuile=m_tuile(); x.bois=m_bois(); x.boisc=m_bois('boisc',(.40,.25,.12)); x.or_=m_uni('orfin',(.80,.46,.12),.3,1,.2); x.toile=m_uni('toile',(.015,.07,.40),.85,0,.25); x.chaume=m_bois('chaume',(.46,.33,.14)); x.roche=m_uni('roche',(.17,.155,.14),.9,0,.6,2.5); x.sombre=m_uni('sombre',(.012,.011,.010),.95); x.ecorce=m_bois('ecorce',(.15,.10,.065)); x.ble=m_uni('ble',(.62,.40,.10),.8,0,.35,6); x.terre=m_uni('labour',(.17,.10,.05),.95,0,.4,5)
    x.pin=m_feuille('pin',(.006,.030,.022),(.016,.075,.050),(.05,.15,.075)); x.chene=m_feuille('chene',(.012,.035,.006),(.045,.105,.018),(.13,.21,.04)); x.olive=m_feuille('olivier',(.03,.05,.025),(.085,.125,.06),(.19,.24,.12)); x.herbe=m_feuille('herbe',(.09,.125,.018),(.15,.20,.032),(.26,.29,.06)); return x
# ---- formes
def boite(nom,x0,x1,y0,y1,z0,z1,mat,b=.03):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); 
    for v in bm.verts: v.co=V((x0+(v.co.x+.5)*(x1-x0),y0+(v.co.y+.5)*(y1-y0),z0+(v.co.z+.5)*(z1-z0)))
    if b: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=b,segments=2,affect='EDGES',profile=.6)
    me=bpy.data.meshes.new(nom); bm.to_mesh(me); bm.free(); me.materials.append(mat); o=bpy.data.objects.new(nom,me); bpy.context.collection.objects.link(o); return o
def cyl(nom,p,r0,r1,h,mat,n=20,lisse=True):
    a=[tau*i/n for i in range(n)]; vs=[(p[0]+r0*cos(q),p[1]+r0*sin(q),p[2]) for q in a]+[(p[0]+r1*cos(q),p[1]+r1*sin(q),p[2]+h) for q in a]; fs=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n))[::-1],tuple(range(n,2*n))]; o=objet(nom,vs,fs,mat,False)
    if lisse:
        for f in list(o.data.polygons)[:n]: f.use_smooth=True
    return o
def pan(vs,fs,A,Bp,C,D,pas=.20,r=.075):
    """pan de toit A-B (bas) / D-C (haut) couvert de tuiles rondes"""
    A,Bp,C,D=map(V,(A,Bp,C,D)); ex=(Bp-A).normalized(); w=(Bp-A).length; up=(D-A)-ex*(D-A).dot(ex); h=up.length; up.normalize(); n=ex.cross(up); n=n if n.z>0 else -n; dl=(D-A).dot(ex); dr=(Bp-C).dot(ex); k=len(vs); vs+=[A,Bp,C,D]; fs.append((k,k+1,k+2,k+3))
    m=max(1,int(w/pas))
    for i in range(m):
        x=(i+.5)*w/m; H=min(h,h*x/dl if dl>1e-3 else h,h*(w-x)/dr if dr>1e-3 else h); 
        if H<.05: continue
        k=len(vs)
        for z in(-.07,H):
            for j in range(6): a=pi*j/5; vs.append(A+ex*(x+r*cos(a))+up*z+n*(r*sin(a)+.005))
        fs+=[(k+j,k+j+1,k+7+j,k+6+j) for j in range(5)]+[tuple(range(k,k+6))]
def toit(nom,x0,x1,y0,y1,z,h,X,deb=.35,arete=.35):
    """toit en croupe, débord et faîtières"""
    x0-=deb;x1+=deb;y0-=deb;y1+=deb; vs=[];fs=[]; l=min(x1-x0,y1-y0)/2
    if x1-x0>=y1-y0: a,b=(x0+l,(y0+y1)/2,z+h),(x1-l,(y0+y1)/2,z+h); P=[((x0,y0,z),(x1,y0,z),b,a),((x1,y1,z),(x0,y1,z),a,b),((x1,y0,z),(x1,y1,z),b,b),((x0,y1,z),(x0,y0,z),a,a)]
    else: a,b=((x0+x1)/2,y0+l,z+h),((x0+x1)/2,y1-l,z+h); P=[((x1,y0,z),(x1,y1,z),b,a),((x0,y1,z),(x0,y0,z),a,b),((x0,y0,z),(x1,y0,z),a,a),((x1,y1,z),(x0,y1,z),b,b)]
    for q in P: pan(vs,fs,*q)
    o=objet(nom,vs,fs,X.tuile); O=[o]; O.append(boite(nom+'_rive',x0+.05,x1-.05,y0+.05,y1-.05,z-.13,z-.01,X.bois,.02))
    for c in((x0,y0,z),(x1,y0,z),(x0,y1,z),(x1,y1,z)): e=min((a,b),key=lambda q:(V(q)-V(c)).length); O.append(tube(nom+'_ar',[V(c)+V((0,0,.05)),V(e)+V((0,0,.08))],.085,X.tuile,res=3))
    if (V(a)-V(b)).length>.05: O.append(tube(nom+'_fa',[V(a)+V((0,0,.09)),V(b)+V((0,0,.09))],.11,X.tuile,res=3))
    for q in{a,b}: O.append(tube(nom+'_ep',[V(q),V(q)+V((0,0,.45))],lambda s:.07*(1-s)+.015,X.or_,res=3))
    return O
def banniere(nom,p,dx,l,h,X):   # p : milieu haut ; dx : direction horizontale
    dx=V(dx); n=V((dx.y,-dx.x,0)); vs=[];nx,nz=8,12
    for j in range(nz+1):
        for i in range(nx+1): u=i/nx-.5; w=j/nz; po=.10*(1-abs(u)*2)*max(0,w-.82)/.18; vs.append(V(p)+dx*u*l+V((0,0,-w*h-po*2.2))+n*(.05+.03*sin(u*9+w*3)*w))
    fs=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(nz) for i in range(nx)]; o=objet(nom,vs,fs,X.toile); o.data.materials.append(X.or_)
    for f in o.data.polygons:
        i,j=f.index%nx,f.index//nx
        if i in(0,nx-1) or j in(0,nz-1): f.material_index=1
    c=V(p)+n*.10+V((0,0,-h*.5)); T=[tube(nom+'_t',[c+V((0,0,-h*.22)),c+V((0,0,h*.24))],.018,X.or_,res=2)]+[tube(nom+'_t',[c+dx*s*l*.02,c+dx*s*l*.2+V((0,0,.02)),c+dx*s*l*.2+V((0,0,h*.2))],.015,X.or_,res=2) for s in(-1,1)]; T.append(tube(nom+'_b',[V(p)-dx*l*.58+n*.05,V(p)+dx*l*.58+n*.05],.03,X.bois,res=3)); return [o]+T
def trident(p,h,X): p=V(p); return [tube('tri',[p,p+V((0,0,h))],.03,X.or_,res=3)]+[tube('tri',[p+V((0,0,h*.55)),p+V((s*h*.16,0,h*.6)),p+V((s*h*.16,0,h*.95))],.022,X.or_,res=3) for s in(-1,1)]
def dome(nom,p,r,h,X,mat=None,n=24):
    vs=[];fs=[]; nz=12; p=V(p); ribs=[]
    for j in range(nz+1): a=pi/2*j/nz; [vs.append(p+V((r*cos(a)*cos(tau*i/n),r*cos(a)*sin(tau*i/n),h*sin(a)))) for i in range(n)]
    fs=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(nz) for i in range(n)]; O=[objet(nom,vs,fs,mat or X.tuile)]
    for i in range(12): O.append(tube(nom+'_n',[p+V((1.01*r*cos(pi/2*j/10)*cos(tau*i/12),1.01*r*cos(pi/2*j/10)*sin(tau*i/12),1.01*h*sin(pi/2*j/10))) for j in range(11)],.035,X.or_ if i%3==0 else X.tuile,res=2))
    return O+trident(p+V((0,0,h)),1.1,X)
def groupe(nom,objs):
    C=bpy.data.collections.new(nom)
    for o in objs:
        for c in list(o.users_collection): c.objects.unlink(o)
        C.objects.link(o)
    return C
def pose_coll(C,p,a=0,s=1):
    e=bpy.data.objects.new('i_'+C.name,None); e.instance_type='COLLECTION'; e.instance_collection=C; e.location=p; e.rotation_euler=(0,0,a); e.scale=(s,s,s); bpy.context.scene.collection.objects.link(e); return e
# ---- végétation : touffes de petites feuilles
def feuillage(centres,rayons,n,taille,mat,nom,plat=.6,nor=.5):
    vs=[];fs=[]
    for c,r in zip(centres,rayons):
        k=int(n*r*r); d=rng.normal(size=(k,3)); d/=np.linalg.norm(d,axis=1,keepdims=True); q=d*r*(rng.uniform(.62,1.05,(k,1))); q[:,2]*=plat; q+=c
        for p,dn in zip(q,d):
            nrm=dn*nor+rng.normal(size=3)*.45+np.array([0,0,.45]); nrm/=np.linalg.norm(nrm); t=np.cross(nrm,rng.normal(size=3)); t/=np.linalg.norm(t); b=np.cross(nrm,t); s=taille*rng.uniform(.6,1.35); i=len(vs); vs+=[p-t*s-b*s*.25,p+b*s*.45,p+t*s-b*s*.1,p-b*s*.55]; fs.append((i,i+3,i+2,i+1))
    o=objet(nom,vs,fs,mat,False); return o
def tronc(pts,r0,X): return tube('tronc',pts,lambda s:r0*(1-s*.75),X.ecorce,res=3)
def arbre(genre,g,X):
    global rng; rng=np.random.default_rng(g*17+3); U=rng.uniform
    if genre=='pin':   # étages plats
        h=U(4.2,5.4); O=[tronc([(0,0,0),(U(-.1,.1),U(-.1,.1),h*.5),(0,0,h)],.17,X)]; c=[];r=[]
        for j in range(8):
            z=h*(.24+.76*j/7); R=1.55*(1-j/7.6)**.8; m=max(1,int(6*(1-j/8)))
            for i in range(m): a=tau*i/m+j*1.3+U(-.25,.25); c.append((R*.62*cos(a)*(m>1),R*.62*sin(a)*(m>1),z+U(-.1,.1))); r.append(max(.28,R*.52))
        return O+[feuillage(c,r,560,.115,X.pin,'f_pin',.42,.35)]
    if genre=='chene':
        h=U(2.2,2.9); O=[tronc([(0,0,0),(U(-.15,.15),U(-.15,.15),h*.6),(U(-.3,.3),U(-.3,.3),h)],.20,X)]; c=[(0,0,h+.7)];r=[1.05]
        for i in range(8): a=tau*i/8+U(-.3,.3); R=U(.7,1.25); c.append((R*cos(a),R*sin(a),h+U(-.15,.75))); r.append(U(.55,.85))
        for q in c[1:6]: O.append(tube('br',[(0,0,h*.7),(q[0]*.6,q[1]*.6,q[2]-.25)],.05,X.ecorce,res=2))
        return O+[feuillage(c,r,430,.12,X.chene,'f_chene',.8,.6)]
    if genre=='olivier':
        O=[tronc([(0,0,0),(.12,.05,.6),(-.05,.12,1.3)],.17,X),tronc([(.05,0,.5),(.45,.1,1.1),(.7,.1,1.6)],.09,X)]; c=[(-.1,.1,1.9),(.7,.1,1.9),(-.6,-.2,1.7),(.2,-.6,1.75),(.1,.7,1.8)]; return O+[feuillage(c,[.75,.6,.55,.55,.5],420,.10,X.olive,'f_olive',.62,.5)]
    if genre=='cypres':
        h=U(4.6,5.6); O=[tronc([(0,0,0),(0,0,h*.4)],.11,X)]; c=[(U(-.05,.05),U(-.05,.05),h*(.1+.88*j/11)) for j in range(12)]; r=[.52*sin(pi*(.18+.80*j/11))**.7+.06 for j in range(12)]; return O+[feuillage(c,r,900,.09,X.pin,'f_cyp',1.0,.7)]
    if genre=='buisson': c=[(U(-.4,.4),U(-.4,.4),U(.15,.35)) for _ in range(5)]; return [feuillage(c,[U(.28,.45) for _ in c],600,.085,X.chene if g%2 else X.olive,'f_buis',.8,.5)]
def touffe(X,n=9,h=.22):
    vs=[];fs=[]
    for i in range(n): a=rng.uniform(0,tau); d=V((cos(a),sin(a),0)); b=V((rng.uniform(-.06,.06),rng.uniform(-.06,.06),0)); w=V((-d.y,d.x,0))*.012; H=h*rng.uniform(.5,1.1); k=len(vs); vs+=[b-w,b+w,b+d*H*.25+V((0,0,H*.65))+w*.7,b+d*H*.25+V((0,0,H*.65))-w*.7,b+d*H*.6+V((0,0,H))]; fs+=[(k,k+1,k+2,k+3),(k+3,k+2,k+4)]
    return objet('touffe',vs,fs,X.herbe,False)
def rocher(g,X,r=1):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1); q=np.random.default_rng(g); D=q.normal(size=(9,3)); D/=np.linalg.norm(D,axis=1,keepdims=True)
    for v in bm.verts:
        p=np.array(v.co); f=1.0
        for d in D: f=min(f,.74/max(.05,p@d)) if p@d>.74 else f
        v.co=V(p*f*r*np.array([1,.85,.7]))
    me=bpy.data.meshes.new('roc'); bm.to_mesh(me); bm.free(); me.materials.append(X.roche); o=bpy.data.objects.new('roc',me); bpy.context.collection.objects.link(o); return o
def seme(objs,P,S_,A,nom):
    """instances par faces : P (n,3), échelles, angles"""
    vs=[];fs=[]
    for p,s,a in zip(P,S_,A):
        k=len(vs); h=s/2; c,q=cos(a)*h,sin(a)*h; p=np.asarray(p,float); vs+=[p+[-c+q,-q-c,0],p+[c+q,q-c,0],p+[c-q,q+c,0],p+[-c-q,-q+c,0]]; fs.append((k,k+1,k+2,k+3))
    me=bpy.data.meshes.new(nom); me.from_pydata([tuple(v) for v in vs],[],fs); o=bpy.data.objects.new(nom,me); bpy.context.scene.collection.objects.link(o); o.instance_type='FACES'; o.use_instance_faces_scale=True; o.show_instancer_for_render=False
    for q in objs: q.parent=o
    return o
# ---- bâtiments (repère local, sol z=0, façade vers -Y)
def maison(X,w=4.2,p=3.4,h=2.3):
    O=[boite('soub',-w/2-.12,w/2+.12,-p/2-.12,p/2+.12,0,.35,X.pierre),boite('murs',-w/2,w/2,-p/2,p/2,.3,h,X.marbre,.04)]
    for x in(-1,1):
        for y in(-1,1): O.append(boite('chaine',x*w/2-.14,x*w/2+.14,y*p/2-.14,y*p/2+.14,.3,h,X.pierre,.03))
    O+=[boite('porte',-.42,.42,-p/2-.05,-p/2+.1,.3,1.75,X.bois,.02),boite('lint',-.58,.58,-p/2-.10,-p/2+.1,1.72,1.92,X.pierre)]+[boite('jam',s*.5-.09,s*.5+.09,-p/2-.09,-p/2+.1,.3,1.75,X.pierre) for s in(-1,1)]
    for x in(-1.35,1.35): O+=[boite('fen',x-.27,x+.27,-p/2-.03,-p/2+.1,1.05,1.7,X.sombre,.01),boite('vol',x-.42,x-.27,-p/2-.07,-p/2+.05,1.0,1.75,X.toile,.01),boite('vol',x+.27,x+.42,-p/2-.07,-p/2+.05,1.0,1.75,X.toile,.01)]
    for y in(-.8,.8): O+=[boite('fen',-w/2-.03,-w/2+.1,y-.25,y+.25,1.05,1.7,X.sombre,.01),boite('fen',w/2-.1,w/2+.03,y-.25,y+.25,1.05,1.7,X.sombre,.01)]
    O+=toit('toit',-w/2,w/2,-p/2,p/2,h,1.35,X); O+=[boite('chem',w/4,w/4+.42,.2,.62,h+.3,h+1.75,X.pierre),boite('ch2',w/4-.06,w/4+.48,.14,.68,h+1.7,h+1.85,X.marbre)]; return groupe('maison',O)
def palais(X):
    O=[boite('b1',-4,4,-4,4,0,.35,X.pierre),boite('b2',-3.7,3.7,-3.7,3.7,.35,.7,X.marbre),boite('nef',-2.7,2.7,-2.7,2.7,.7,4.0,X.marbre,.05)]
    for s in(-1,1):
        for i in range(6): t=-3.2+i*1.28; O+=[cyl('col',(t,s*3.25,.7),.21,.17,2.7,X.marbre),cyl('col',(s*3.25,t,.7),.21,.17,2.7,X.marbre)]; O+=[boite('cha',t-.27,t+.27,s*3.25-.27,s*3.25+.27,3.38,3.56,X.or_),boite('cha',s*3.25-.27,s*3.25+.27,t-.27,t+.27,3.38,3.56,X.or_)]
    O+=[boite('ent',-3.6,3.6,-3.6,3.6,3.55,4.0,X.marbre,.05),boite('fri',-3.64,3.64,-3.64,3.64,3.68,3.84,X.toile,.02)]+toit('tp',-3.45,3.45,-3.45,3.45,4.0,1.15,X,.35)
    O+=[cyl('tamb',(0,0,4.3),1.75,1.75,1.5,X.marbre,32),cyl('cor',(0,0,5.75),1.95,1.95,.2,X.or_,32)]+dome('dome',(0,0,5.95),1.75,1.75,X)
    for i in range(10): a=tau*i/10; O.append(boite('ft',1.76*cos(a)-.16,1.76*cos(a)+.16,1.76*sin(a)-.16,1.76*sin(a)+.16,4.75,5.45,X.sombre,.02))
    for k in range(4): O.append(boite('mar',-1.5,1.5,-4.0-.3*(k+1),-4.0-.3*k,0,.62-.15*k,X.pierre,.02))
    for x in(-2.1,2.1): O+=banniere('ban',(x,-3.66,3.5),(1,0,0),.8,2.0,X)
    O.append(boite('prt',-.6,.6,-2.76,-2.6,.7,2.9,X.bois,.02)); return groupe('palais',O)
def tour_mur(X,c=1.55,h=5.6,coiffe=False):
    O=[boite('fut',-c,c,-c,c,-.4,h-.8,X.pierre,.05),boite('pied',-c-.18,c+.18,-c-.18,c+.18,-.4,.7,X.pierre,.08),boite('enc',-c-.26,c+.26,-c-.26,c+.26,h-.8,h-.25,X.pierre,.06),boite('fr',-c-.29,c+.29,-c-.29,c+.29,h-.62,h-.42,X.toile,.02),boite('pl',-c-.1,c+.1,-c-.1,c+.1,h-.3,h-.15,X.boisc,.02)]
    if not coiffe:
        for s in(-1,1):
            for i in range(4): t=-c-.05+i*(2*c+.1)/3; O+=[boite('mer',t-.26,t+.26,s*(c+.12)-.14,s*(c+.12)+.14,h-.3,h+.55,X.pierre,.05),boite('mer',s*(c+.12)-.14,s*(c+.12)+.14,t-.26,t+.26,h-.3,h+.55,X.pierre,.05)]
    else: O+=[cyl('ta',(0,0,h-.2),c*.86,c*.86,1.0,X.marbre,28),cyl('co',(0,0,h+.75),c*1.0,c*1.0,.16,X.or_,28)]+dome('do',(0,0,h+.9),c*.92,c*1.05,X)
    for y in(-1,1): O.append(boite('meu',-c-.02,-c+.1,-.11,.11,2.0,3.1,X.sombre,.01))
    O+=[boite('meu',c-.1,c+.02,-.11,.11,2.0,3.1,X.sombre,.01)]+banniere('ba',(0,-c-.02,h-1.0),(1,0,0),1.0,2.3,X)+banniere('bb',(-c-.02,0,h-1.0),(0,-1,0),1.0,2.3,X); return groupe('tour'+('c' if coiffe else ''),O)
def mur(X,l,nom='mur',h=3.5,e=.62):
    """pan de mur le long de Y, longueur l, centré"""
    O=[boite('m',-e,e,-l/2,l/2,-.6,h,X.pierre,.04),boite('mp',-e-.14,e+.14,-l/2,l/2,-.6,.55,X.pierre,.06),boite('mc',-e-.14,e+.14,-l/2,l/2,h-.18,h+.02,X.marbre,.04)]; vs=[];fs=[]
    pan(vs,fs,(-e-.34,l/2,h),(-e-.34,-l/2,h),(0,-l/2,h+.72),(0,l/2,h+.72)); pan(vs,fs,(e+.34,-l/2,h),(e+.34,l/2,h),(0,l/2,h+.72),(0,-l/2,h+.72)); O+=[objet('mt',vs,fs,X.tuile),tube('mf',[(0,-l/2,h+.76),(0,l/2,h+.76)],.12,X.tuile,res=4)]
    n=max(1,int(l/3.2))
    for i in range(n): y=-l/2+(i+.5)*l/n; O+=banniere('b',(-e-.05,y,h-.5),(0,-1,0),.72,1.6,X); O+=[boite('ct',-e-.24,-e+.05,y+1.3,y+1.75,-.4,h-.5,X.pierre,.05)] if i<n-1 else []
    return groupe(nom,O)
def champ(X,w=5.2,p=4.6):
    global rng; O=[boite('la',-w/2,w/2,-p/2,p/2,-.1,.07,X.terre,.04)]; vs=[];fs=[]
    for j in range(15):
        y=-p/2+.3+j*(p-.6)/14
        for i in range(120):
            x=-w/2+.25+i*(w-.5)/119+rng.normal()*.015; yy=y+rng.normal()*.045; H=rng.uniform(.38,.60); a=rng.uniform(0,pi); d=V((cos(a),sin(a),0))*.011; t=V((rng.normal()*.07,rng.normal()*.07,H)); b=V((x,yy,.05)); k=len(vs); vs+=[b-d,b+d,b+t+d,b+t-d]; fs.append((k,k+1,k+2,k+3)); k=len(vs); e=b+t; z=V((0,0,.17)); D=d*3.4; vs+=[e-D,e+D,e+z+t*.12]; fs.append((k,k+1,k+2))
    O.append(objet('ble',vs,fs,X.ble,False))
    for s in(-1,1):
        for i in range(7): t=i/6-.5; O+=[boite('pi',t*w-.05,t*w+.05,s*(p/2+.12)-.05,s*(p/2+.12)+.05,-.1,.62,X.boisc,.01),boite('pi',s*(w/2+.12)-.05,s*(w/2+.12)+.05,t*p-.05,t*p+.05,-.1,.62,X.boisc,.01)]
        for z in(.25,.48): O+=[boite('li',-w/2-.1,w/2+.1,s*(p/2+.12)-.025,s*(p/2+.12)+.025,z,z+.06,X.boisc,.01),boite('li',s*(w/2+.12)-.025,s*(w/2+.12)+.025,-p/2-.1,p/2+.1,z,z+.06,X.boisc,.01)]
    return groupe('champ',O)
def ponton(X):
    O=[]; 
    for i in range(17): O.append(boite('pl',-.75,.75,-3.4+i*.4,-3.4+i*.4+.36,.32+rng.uniform(-.015,.015),.40,X.boisc,.01))
    for i in range(9): O.append(boite('pl',-2.2+i*.4,-2.2+i*.4+.36,-4.6,-3.5,.32,.40,X.boisc,.01))
    for x in(-.7,.7):
        for y in(-3.2,-1.2,.8,2.6): O.append(cyl('pi',(x,y,-1.2),.09,.08,1.95,X.bois,10))
    for x in(-2.1,1.2): O.append(cyl('pi',(x,-4.5,-1.2),.09,.08,2.0,X.bois,10))
    for k,(x,y) in enumerate([(-1.8,-4.1),(-1.3,-4.2)]): O.append(cyl('ton',(x,y,.40),.22,.22,.5,X.bois,14))
    O.append(boite('cai',.1,.6,-4.3,-3.8,.40,.82,X.boisc,.02)); return groupe('ponton',O)
