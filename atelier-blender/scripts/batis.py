# batis.py : la boîte à outils des bâtiments (murs, arches, colonnes, tuiles, coupoles, étals, armes, pavage)
# Repère d'une pièce : le sol à z=0, la façade vers -Y. Une unité vaut 13 pixels monde du jeu (studio : 25,65 par mètre).
from nature import *
from mathutils import noise as perlin
# ---- matières
def ile(t): return t.nodes.new('ShaderNodeNewGeometry').outputs['Random Per Island']
def varie(m,val=.30,teinte=.0,sat=.0):
    """chaque morceau (tuile, pavé, claveau, planche) a sa nuance"""
    t=m.node_tree; p=t.nodes['Principled BSDF']; av=p.inputs['Base Color'].links[0].from_socket; h=t.nodes.new('ShaderNodeHueSaturation'); r=ile(t); L(t,av,h.inputs['Color']); L(t,plage(t,r,0,1,1-val,1+val),h.inputs['Value'])
    if teinte: w=t.nodes.new('ShaderNodeTexWhiteNoise'); w.noise_dimensions='1D'; L(t,r,w.inputs['W']); L(t,plage(t,w.outputs['Value'],0,1,.5-teinte,.5+teinte),h.inputs['Hue']); L(t,plage(t,w.outputs['Value'],0,1,1-sat,1+sat),h.inputs['Saturation'])
    L(t,h.outputs[0],p.inputs['Base Color']); return m
def coulures(m,force=.45,coul=(.16,.13,.09)):
    """traînées de pluie sur les murs, plus sombres et étirées vers le bas"""
    t=m.node_tree; p=t.nodes['Principled BSDF']; av=p.inputs['Base Color'].links[0].from_socket; c=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(3.2,3.2,.35); L(t,c.outputs['Object'],mp.inputs[0]); n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1.6; n.inputs['Detail'].default_value=5; L(t,mp.outputs[0],n.inputs['Vector']); L(t,mixc(t,plage(t,n.outputs[0],.50,.72,0,force),av,coul),p.inputs['Base Color']); return m
def m_mur(nom,a,b,l=.74,h=.34,joint=(.155,.112,.070),mousse=.5):
    """pierre de taille : blocs de deux tons, joints creusés, un peu de mousse au pied"""
    m,t,p=nt(nom); o=t.nodes.new('ShaderNodeTexCoord'); s=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,o.outputs['Object'],s.inputs[0]); sn=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,o.outputs['Normal'],sn.inputs[0])
    ab=t.nodes.new('ShaderNodeMath'); ab.operation='ABSOLUTE'; L(t,sn.outputs[0],ab.inputs[0]); gt=t.nodes.new('ShaderNodeMath'); gt.operation='GREATER_THAN'; gt.inputs[1].default_value=.72; L(t,ab.outputs[0],gt.inputs[0]); mx=t.nodes.new('ShaderNodeMix'); L(t,gt.outputs[0],mx.inputs[0]); L(t,s.outputs[0],mx.inputs[2]); L(t,s.outputs[1],mx.inputs[3]); cb=t.nodes.new('ShaderNodeCombineXYZ'); L(t,mx.outputs[0],cb.inputs[0]); L(t,s.outputs[2],cb.inputs[1])
    br=t.nodes.new('ShaderNodeTexBrick'); [setattr(br.inputs[k],'default_value',v) for k,v in(('Scale',1.0),('Brick Width',l),('Row Height',h),('Mortar Size',.020),('Mortar Smooth',.35),('Color1',(*a,1)),('Color2',(*b,1)),('Mortar',(*joint,1)),('Bias',0.0))]; L(t,cb.outputs[0],br.inputs['Vector'])
    n=bruit(t,1.7,6); c=mixc(t,plage(t,n.outputs[0],.42,.72,0,.42),br.outputs[0],tuple(x*.62 for x in a)); n4=bruit(t,7,5); c=mixc(t,plage(t,n4.outputs[0],.55,.75,0,.30),c,tuple(min(1,x*1.18) for x in b))
    if mousse: n2=bruit(t,1.6,5); pied_=plage(t,s.outputs[2],.0,.75,mousse,0); mo=t.nodes.new('ShaderNodeMath'); mo.operation='MULTIPLY'; L(t,pied_,mo.inputs[0]); L(t,plage(t,n2.outputs[0],.42,.62,0,1),mo.inputs[1]); c=mixc(t,mo.outputs[0],c,(.13,.16,.05))
    L(t,creuse(t,c,.60,.82,(.062,.042,.025)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.88; p.inputs['Specular IOR Level'].default_value=.25; n3=bruit(t,8,5); q=t.nodes.new('ShaderNodeMath'); q.operation='SUBTRACT'; L(t,plage(t,n3.outputs[0],.3,.7,0,.40),q.inputs[0]); L(t,br.outputs[1],q.inputs[1]); bosse(t,p,q.outputs[0],.9,.06); return coulures(m)
def m_cristal(nom,c,lueur=.55):
    m,t,p=nt(nom); n=bruit(t,3,3); k=ramp(t,n.outputs[0],[(.3,tuple(x*.45 for x in c)),(.7,tuple(min(1,x*1.5) for x in c))]); L(t,k,p.inputs['Base Color']); p.inputs['Roughness'].default_value=.12; L(t,k,p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=lueur; return m
def matieres_batis():
    X.mur=m_mur('mur',(.455,.340,.205),(.690,.550,.365)); X.mur2=m_mur('mur2',(.360,.270,.170),(.540,.420,.275),.62,.30,mousse=.8)
    X.blanc=coulures(m_enduit('blanc',(.720,.600,.420)),.25); X.claveau=varie(m_enduit('claveau',(.660,.525,.345)),.20); X.pave=varie(m_enduit('pave',(.50,.430,.325)),.26,.012,.2); X.pave2=varie(m_enduit('pave2',(.62,.545,.425)),.20)
    X.ardoise=varie(m_uni('ardoise',(.016,.105,.330),.36,0,.30,3.5),.36,.022,.12); t,p,c=couleur_de(X.ardoise); L(t,creuse(t,c,.10,.70,(.003,.012,.045)),p.inputs['Base Color'])
    X.drap=m_uni('drap',(.012,.075,.40),.80,0,.22,3); X.lin=m_uni('lin',(.70,.60,.44),.85,0,.18,3); X.dore=m_uni('dore',(.93,.56,.13),.27,1,.16); X.planche=varie(m_bois('planche',(.215,.115,.052)),.30); X.poutre=m_bois('poutre',(.165,.088,.042)); X.boisc2=varie(m_bois('boisc2',(.36,.215,.105)),.28); X.fer=m_uni('fer',(.33,.33,.34),.42,1,.25); X.noir=m_uni('noir',(.030,.022,.016),.95); X.terre2=m_uni('terre2',(.42,.200,.095),.75,0,.25,6); X.sable=m_uni('sable',(.50,.385,.235),.95,0,.22,2.2); X.mosa=varie(m_uni('mosa',(.018,.135,.330),.45,0,.15),.30); X.paille=varie(m_bois('paille',(.62,.43,.16)),.25)
    X.cristal=m_cristal('cristal',(.010,.36,.40),.22); X.eau=m_cristal('eau',(.012,.27,.33),.16); X.ecume=m_uni('ecume',(.80,.95,.95),.4); X.rouge=m_uni('rouge',(.45,.05,.03),.7); X.fruit=[m_uni('fr%d'%i,c,.55,0,.15) for i,c in enumerate(((.72,.30,.03),(.52,.045,.03),(.30,.42,.05),(.62,.44,.10)))]
    X.statue=m_enduit('statue',(.56,.50,.41)); X.ble=clair(F('ble',(.42,.26,.06),(.66,.44,.12),(.86,.64,.22))); X.pousse=clair(F('pousse',(.10,.20,.02),(.20,.33,.04),(.36,.48,.10))); X.labour=m_uni('labour',(.170,.095,.046),.95,0,.35,3); X.brute=varie(m_enduit('brute',(.60,.485,.335)),.22); X.tronc=varie(m_bois('tronc',(.250,.140,.070)),.34); X.aubier=m_uni('aubier',(.78,.55,.30),.8,0,.12,5); X.braise=m_cristal('braise',(1.0,.20,.010),1.25); X.robe=[m_uni('robe%d'%i,c,.55,0,.14) for i,c in enumerate(((.200,.080,.030),(.52,.44,.34),(.075,.040,.022)))]; X.crin=m_uni('crin',(.030,.018,.012),.8); X.hydre=m_uni('hydre',(.035,.30,.235),.32,.35,.30,6); X.faite=X.ardoise.copy(); X.faite.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.75; X.faite.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.15; X.equipe=(X.ardoise,X.faite,X.drap,X.mosa); return X
# ---- placement
def ici(O,p=(0,0,0),a=0,s=1):
    T_=M.Translation(V(p))@M.Rotation(a,4,'Z')@M.Scale(s,4)
    for o in O: o.matrix_basis=T_@o.matrix_basis
    return O
def penche(O,p,axe,a):
    T_=M.Translation(V(p))@M.Rotation(a,4,axe)
    for o in O: o.matrix_basis=T_@o.matrix_basis
    return O
def biseaute(nom,vs,fs,mat,b=.03,lisse=False):
    bm=bmesh.new(); q=[bm.verts.new(tuple(v)) for v in vs]; [bm.faces.new([q[i] for i in f]) for f in fs]; bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    if b: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=b,segments=2,affect='EDGES',profile=.6)
    me=bpy.data.meshes.new(nom); bm.to_mesh(me); bm.free(); me.materials.append(mat); o=bpy.data.objects.new(nom,me); bpy.context.collection.objects.link(o); return o
def prisme(nom,p,r0,r1,h,mat,n=8,b=.04,a0=pi/8):   # tronc de pyramide à n pans
    a=[a0+tau*i/n for i in range(n)]; vs=[(p[0]+r0*cos(q),p[1]+r0*sin(q),p[2]) for q in a]+[(p[0]+r1*cos(q),p[1]+r1*sin(q),p[2]+h) for q in a]; return biseaute(nom,vs,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n))[::-1],tuple(range(n,2*n))],mat,b)
def rond(nom,p,prof,mat,n=24):   # profil [(r,z)...] tourné autour de Z
    vs=[];fs=[]; k=len(prof)
    for i in range(n): a=tau*i/n; vs+=[(p[0]+r*cos(a),p[1]+r*sin(a),p[2]+z) for r,z in prof]
    for i in range(n): fs+=[(i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+j+1,i*k+j+1) for j in range(k-1)]
    if prof[-1][0]>.001: fs.append(tuple(i*k+k-1 for i in range(n)))
    o=objet(nom,vs,fs,mat,True); o.data.shade_auto_smooth(angle=.7) if hasattr(o.data,'shade_auto_smooth') else None; return o
def amas(nom,boites,mat,b=.02):   # beaucoup de petites boîtes orientées dans un seul maillage : (centre, demi-tailles, angle Z)
    bm=bmesh.new()
    for c,(x,y,z),a in boites:
        r=bmesh.ops.create_cube(bm,size=2)['verts']; R=M.Rotation(a,3,'Z')
        for v in r: v.co=V(c)+R@V((v.co.x*x,v.co.y*y,v.co.z*z))
    if b: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=b,segments=1,affect='EDGES',profile=.6)
    me=bpy.data.meshes.new(nom); bm.to_mesh(me); bm.free(); me.materials.append(mat); o=bpy.data.objects.new(nom,me); bpy.context.collection.objects.link(o); return o
# ---- ouvertures
def contour(x,z,l,h,arc=True,n=14):
    r=l/2; zs=z+h-(r if arc else 0); P=[(x-r,z),(x+r,z),(x+r,zs)]
    return P+[(x+r*cos(pi*i/n),zs+r*sin(pi*i/n)) for i in range(1,n)]+[(x-r,zs)] if arc else P+[(x-r,zs)]
def panneau(nom,l,h,e,trous,mat,fronton=0):
    """un mur debout (x de -l/2 à l/2, z de 0 à h) percé d'ouvertures (x, z, largeur, hauteur) ; fronton : pignon triangulaire en plus"""
    c=bpy.data.curves.new(nom,'CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=e/2; bord=[(-l/2,0),(l/2,0),(l/2,h)]+([(0,h+fronton)] if fronton else [])+[(-l/2,h)]
    for P in [bord]+[contour(*q)[::-1] for q in trous]:
        s=c.splines.new('POLY'); s.points.add(len(P)-1); s.use_cyclic_u=True
        for i,(x,z) in enumerate(P): s.points[i].co=(x,z,0,1)
    o=bpy.data.objects.new(nom,c); bpy.context.collection.objects.link(o); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); me.transform(M.Rotation(pi/2,4,'X')); me.materials.clear(); me.materials.append(mat); o=bpy.data.objects.new(nom,me); bpy.context.collection.objects.link(o); return o
def arc_claveaux(x,z,l,h,y,ep=.20,av=.10,n=9,jambes=True,mat=None):
    """l'arc de pierres taillées et ses montants, en saillie de `av` devant le plan y"""
    r=l/2; zs=z+h-r; vs=[];fs=[]
    for i in range(n):
        a0,a1=pi*i/n+.012/r,pi*(i+1)/n-.012/r; cle=i==n//2; R=r+ep*(1.32 if cle else 1); Y=y-av*(1.5 if cle else 1); k=len(vs)
        for yy in(Y,y+.04): vs+=[(x+q*cos(a),yy,zs+q*sin(a)) for q,a in((r,a0),(R,a0),(R,a1),(r,a1))]
        fs+=[(k,k+1,k+2,k+3),(k+7,k+6,k+5,k+4)]+[(k+j,k+4+j,k+4+(j+1)%4,k+(j+1)%4) for j in range(4)]
    O=[biseaute('arc',vs,fs,mat or X.claveau,.018)]
    if jambes and zs-z>.1:
        m=max(2,int((zs-z)/.34)); O.append(amas('jambe',[((x+s*(r+(ep*(1.25 if (i%2) else .9))/2),y-av/2+.02,z+(i+.5)*(zs-z)/m),(ep*(1.25 if i%2 else .9)/2,av/2+.02,(zs-z)/m/2-.006),0) for i in range(m) for s in(-1,1)],mat or X.claveau,.018))
    return O
def vantaux(x,z,l,h,y,fermee=True):
    """la grande porte : planches, pentures et clous dorés"""
    n=max(4,int(l/.17)); r=l/2; P=[]
    for i in range(n):
        u=-r+(i+.5)*l/n; H=h-r+(max(0,r*r-u*u))**.5; P.append(((x+u,y,z+H/2),(l/n/2-.008,.05,H/2),0))
    O=[amas('vant',P,X.planche,.012),boite('fente',x-.018,x+.018,y-.062,y,z,z+h-.02,X.noir,0)]
    for zz in(.18,.52): O.append(amas('pent',[((x+s*r*.52,y-.06,z+(h-r*.4)*zz),(r*.42,.018,.035),0) for s in(-1,1)],X.dore,.008))
    return O+spheres([(x+s*.10,y-.09,z+h*.40) for s in(-1,1)],.055,X.dore)
def fenetre(x,z,l,h,y,arc=True):
    """une baie sombre encadrée, appui doré"""
    v=contour(x,z,l,h,arc); O=[objet('baie',[(a,y-.012,b) for a,b in v],[tuple(range(len(v)))],X.noir,False)]
    O+=arc_claveaux(x,z,l,h,y,.10,.06,7) if arc else []
    return O+[boite('appui',x-l/2-.12,x+l/2+.12,y-.12,y+.02,z-.09,z,X.blanc,.02)]
# ---- colonnes, corniches, créneaux
def colonne(p,h,r=.17,mat=None,or_=True):
    n=20; mat=mat or X.blanc; vs=[];fs=[]; m=7; zb,zh=.20,h-.26
    for j in range(m):
        s=j/(m-1); R=r*(1-.16*s**1.5); z=zb+(zh-zb)*s; vs+=[(p[0]+R*(1-.10*(i%2))*cos(tau*i/n),p[1]+R*(1-.10*(i%2))*sin(tau*i/n),p[2]+z) for i in range(n)]
    fs=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(m-1) for i in range(n)]; O=[objet('fut',vs,fs,mat,False)]
    O+=[boite('plinthe',p[0]-r*1.5,p[0]+r*1.5,p[1]-r*1.5,p[1]+r*1.5,p[2],p[2]+.10,mat,.02),rond('base',(p[0],p[1],p[2]+.10),[(r*1.38,0),(r*1.42,.04),(r*1.15,.075),(r*1.2,.10),(r,.13)],mat,18),rond('chap',(p[0],p[1],p[2]+zh-.02),[(r*.86,0),(r*1.0,.05),(r*1.45,.15)],X.dore if or_ else mat,18),boite('tail',p[0]-r*1.65,p[0]+r*1.65,p[1]-r*1.65,p[1]+r*1.65,p[2]+h-.12,p[2]+h,mat,.02)]; return O
def bandeau(x0,x1,y0,y1,z,frise=True,s=.10):
    """une corniche qui fait le tour : larmier de pierre, frise bleue, filet d'or"""
    O=[boite('corn',x0-s*1.5,x1+s*1.5,y0-s*1.5,y1+s*1.5,z+.16,z+.30,X.blanc,.035),boite('corb',x0-s*.8,x1+s*.8,y0-s*.8,y1+s*.8,z+.08,z+.17,X.blanc,.02)]
    if frise: O+=[boite('fris',x0-s*.45,x1+s*.45,y0-s*.45,y1+s*.45,z-.14,z+.09,X.drap,0),boite('filet',x0-s*.7,x1+s*.7,y0-s*.7,y1+s*.7,z-.18,z-.13,X.dore,.01)]
    return O
def creneaux(a,b,z,mat,l=.42,vide_=.30,e=.17,h=.46,coin=False):   # coin : le dernier merlon revient au pan suivant
    a,b=V((*a,0)),V((*b,0)); d=b-a; n=max(1,round((d.length+vide_)/(l+vide_))); pas=(d.length+vide_)/n; g=math.atan2(d.y,d.x); u=d.normalized(); P=[]; C=[]
    for i in range(n-coin): c=a+u*(i*pas+(pas-vide_)/2); P.append(((c.x,c.y,z+h/2),((pas-vide_)/2,e,h/2),g)); C.append(((c.x,c.y,z+h+.035),((pas-vide_)/2+.035,e+.04,.045),g))
    return [amas('mer',P,mat,.03),amas('merc',C,X.blanc,.02)]
def rempart(a,b,h,e=.36,frise=True,mat=None):
    """un pan de mur d'enceinte de a vers b (extérieur à droite de la marche a→b) : socle, frise, chemin de ronde, créneaux"""
    a,b=V((*a,0)),V((*b,0)); d=b-a; l=d.length; g=math.atan2(d.y,d.x); m=mat or X.mur
    O=[boite('mu',-l/2,l/2,-e,e,0,h,m,.03),boite('so',-l/2,l/2,-e-.10,e+.05,0,.42,X.mur2,.05),boite('co',-l/2,l/2,-e-.12,e+.06,h-.05,h+.08,X.blanc,.03)]
    if frise: O+=[boite('fr',-l/2,l/2,-e-.03,-e+.02,h-.34,h-.14,X.drap,0),boite('fi',-l/2,l/2,-e-.05,-e+.02,h-.38,h-.335,X.dore,.008)]
    O+=creneaux((-l/2+.05,-e+.10),(l/2-.05,-e+.10),h+.05,m); return ici(O,tuple((a+b)/2),g)
# ---- couvertures
def pan_tuiles(A,B,C,D,pas=.235,rang=.36,mat=None):
    """pan de toit A-B (égout) / D-C (haut) : chaque tuile est un morceau, chevauchée par celle du dessus"""
    A,B,C,D=map(V,(A,B,C,D)); ex=(B-A).normalized(); w=(B-A).length; up=(D-A)-ex*(D-A).dot(ex); H0=up.length; up.normalize(); n=ex.cross(up); n=n if n.z>0 else -n; dl=(D-A).dot(ex); dr=(B-C).dot(ex); vs=[];fs=[]; r=pas*.47
    m=max(1,round(w/pas)); pas_=w/m
    for i in range(m):
        x=(i+.5)*pas_; H=min(H0,H0*x/dl if dl>1e-3 else H0,H0*(w-x)/dr if dr>1e-3 else H0); k_=0
        while k_*rang<H-.04:
            z0=k_*rang-(.06 if k_==0 else 0); z1=min(H,(k_+1)*rang+.07); j=len(vs); jt=U(-.012,.012); k_+=1
            for z,rr,l_ in((z0,r,.045),(z1,r*.80,.004)):
                for q in range(6): a=pi*q/5; vs.append(A+ex*(x+jt+rr*cos(a))+up*z+n*(rr*.95*sin(a)+l_))
            fs+=[(j+q,j+q+1,j+7+q,j+6+q) for q in range(5)]+[tuple(range(j+5,j-1,-1))]
    f=objet('sous',[A-n*.01,B-n*.01,C-n*.01,D-n*.01],[(0,1,2,3)],X.noir,False); return [objet('tuiles',vs,fs,mat or X.ardoise,False),f]
def faitiere(a,b,r=.10,mat=None):
    a,b=V(a),V(b); l=(b-a).length; n=max(1,round(l/.34)); O=[]; vs=[];fs=[]; u=(b-a).normalized(); w=u.cross(V((0,0,1))).normalized(); t=w.cross(u)
    for i in range(n):
        p0=a+u*(l*i/n-.02); p1=a+u*(l*(i+1)/n+.04); j=len(vs)
        for p,rr in((p0,r),(p1,r*.84)): vs+=[p+w*(rr*cos(pi*q/5))+t*(rr*sin(pi*q/5)) for q in range(6)]
        fs+=[(j+q,j+q+1,j+7+q,j+6+q) for q in range(5)]+[tuple(range(j+5,j-1,-1)),tuple(range(j+6,j+12))]
    return [objet('fait',vs,fs,mat or X.faite,False)]
def epi(p,h=.5): p=V(p); return [rond('epi',p,[(.09,0),(.10,.03),(.045,.08),(.085,.16),(.045,.25),(.02,h*.8),(.001,h)],X.dore,12)]
def toit_croupe(x0,x1,y0,y1,z,h,deb=.28):
    x0-=deb;x1+=deb;y0-=deb;y1+=deb; l=min(x1-x0,y1-y0)/2; O=[boite('rive',x0+.06,x1-.06,y0+.06,y1-.06,z-.12,z-.005,X.poutre,.02)]
    if x1-x0>=y1-y0: a,b=(x0+l,(y0+y1)/2,z+h),(x1-l,(y0+y1)/2,z+h); P=[((x0,y0,z),(x1,y0,z),b,a),((x1,y1,z),(x0,y1,z),a,b),((x1,y0,z),(x1,y1,z),b,b),((x0,y1,z),(x0,y0,z),a,a)]
    else: a,b=((x0+x1)/2,y0+l,z+h),((x0+x1)/2,y1-l,z+h); P=[((x1,y0,z),(x1,y1,z),b,a),((x0,y1,z),(x0,y0,z),a,b),((x0,y0,z),(x1,y0,z),a,a),((x1,y1,z),(x0,y1,z),b,b)]
    for q in P: O+=pan_tuiles(*q)
    for c in((x0,y0,z),(x1,y0,z),(x0,y1,z),(x1,y1,z)): e=min((a,b),key=lambda q:(V(q)-V(c)).length); O+=faitiere(V(c)+V((0,0,.05)),V(e)+V((0,0,.07)),.095)
    if (V(a)-V(b)).length>.05: O+=faitiere(V(a)+V((0,0,.07)),V(b)+V((0,0,.07)),.12)
    for q in{a,b}: O+=epi(V(q)+V((0,0,.08)),.42)
    return O
def toit_pignon(x0,x1,y0,y1,z,h,deb=.25,av=.20):
    """deux pans, faîte le long de Y"""
    c=(x0+x1)/2; xa,xb=x0-deb,x1+deb; ya,yb=y0-av,y1+av; zb=z-h*deb/((x1-x0)/2); O=pan_tuiles((xb,ya,zb),(xb,yb,zb),(c,yb,z+h),(c,ya,z+h))+pan_tuiles((xa,yb,zb),(xa,ya,zb),(c,ya,z+h),(c,yb,z+h))+faitiere((c,ya,z+h+.06),(c,yb,z+h+.06),.12)
    for y in(ya+.03,yb-.03):
        for x in(xa,xb): O.append(biseaute('rampant',[(x,y-.06,zb-.06),(x,y+.06,zb-.06),(x,y+.06,zb+.10),(x,y-.06,zb+.10),(c,y-.06,z+h-.06),(c,y+.06,z+h-.06),(c,y+.06,z+h+.10),(c,y-.06,z+h+.10)],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],X.blanc,.015))
    return O+epi((c,ya+.03,z+h+.10),.5)
def coupole(p,r,h,n=26,rangs=9,cotes=8,fin=1.0):
    """un dôme d'écailles vernissées, nervures et couronne dorées, trident au sommet"""
    p=V(p); vs=[];fs=[]
    def S_(a,b,k=1.0): return V((r*k*cos(b)*cos(a),r*k*cos(b)*sin(a),h*k*sin(b)))
    for j in range(rangs):
        b0=pi/2*(j/rangs)**.96; b1=pi/2*min(1,((j+1.35)/rangs))**.96
        for i in range(n):
            a=tau*(i+.5*(j%2))/n; d=tau/n*.485; q=len(vs)
            for s,(b,lv,e) in enumerate(((b0-.045,1.035,.45),(b0,1.040,.90),((b0+b1)/2,1.018,1.0),(b1,.995,1.0))): vs+=[p+S_(a-d*e,b,lv),p+S_(a,b-(.035 if s==0 else 0),lv+.006),p+S_(a+d*e,b,lv)]
            fs+=[(q+3*s+t,q+3*s+t+1,q+3*s+t+4,q+3*s+t+3) for s in range(3) for t in(0,1)]
    O=[objet('ecailles',vs,fs,X.ardoise,False),rond('dessous',p,[(r*.985*cos(pi/2*j/10),h*.985*sin(pi/2*j/10)) for j in range(11)],X.noir,24)]
    for i in range(cotes): a=tau*(i+.5)/cotes; O.append(tube('cote',[p+S_(a,pi/2*j/12,1.045) for j in range(13)],r*.030+.012,X.dore,res=2))
    O+=[rond('couronne',p+V((0,0,-.05)),[(r*1.02,0),(r*1.10,.02),(r*1.10,.09),(r*1.02,.13)],X.dore,32),rond('lanternon',p+V((0,0,h*.99)),[(r*.20,0),(r*.22,.05),(r*.10,.09),(r*.13,.17),(r*.06,.24)],X.dore,16)]
    return O+trident3(p+V((0,0,h+.16)),fin)
def trident3(p,h):
    p=V(p); e=.030*max(.8,h); O=[tube('hampe',[p,p+V((0,0,h))],lambda s:e*(1 if s<.9 else .4),X.dore,res=3),rond('pommeau',p+V((0,0,h*.42)),[(e*1.1,0),(e*2.4,.03),(e*2.4,.06),(e*1.1,.09)],X.dore,10)]
    for s in(-1,1): O.append(tube('dent',[p+V((0,0,h*.50)),p+V((s*h*.12,0,h*.53)),p+V((s*h*.19,0,h*.64)),p+V((s*h*.17,0,h*.95))],lambda q:e*.85*(1 if q<.8 else .5),X.dore,res=3))
    return O
# ---- tours
def tour8(p,r,h,etage=1.15,dome=1.0,cloche=False,ban=(1,),fin=.9,mat=None,flamme=True):
    """tour à huit pans : fût, corniche, belvédère ajouré à colonnettes, coupole"""
    ap=r*cos(pi/8); O=[prisme('fut8',(0,0,0),r,r*.97,h,mat or X.mur,8,.05),prisme('pied8',(0,0,0),r+.16,r+.12,.46,X.mur2,8,.06),prisme('fr8',(0,0,h-.34),r+.03,r+.03,.22,X.drap,8,0),prisme('fi8',(0,0,h-.38),r+.06,r+.06,.05,X.dore,8,.01),prisme('cor8',(0,0,h-.10),r+.12,r+.24,.14,X.blanc,8,.03),prisme('cor8b',(0,0,h+.04),r+.24,r+.24,.12,X.blanc,8,.03)]
    z=h+.16; R=r*.93
    for i in range(8):
        a=tau*i/8+pi/8; O.append(cyl('colt',(R*cos(a),R*sin(a),z),.075,.07,etage,X.blanc,12)); b=tau*i/8; l=2*R*sin(pi/8)
        q=[panneau('arc8',l,etage*.55,.12,[(0,-.4,l*.66,.4+etage*.40)],X.blanc),boite('gard',-l/2,l/2,-.05,.05,0,.26,X.mur,.02)]; q[0].matrix_basis=M.Translation((0,0,etage*.45))@q[0].matrix_basis; O+=ici(q,(R*cos(pi/8)*cos(b),R*cos(pi/8)*sin(b),z),b+pi/2)
    O.append(prisme('coeur',(0,0,z),R*.52,R*.52,etage,X.noir,8,0))
    if cloche: O.append(rond('cloche',(0,0,z+.26),[(.30,0),(.27,.06),(.20,.20),(.17,.36),(.08,.46)],X.dore,18))
    O+=[prisme('cor9',(0,0,z+etage),r*1.0,r*1.16,.12,X.blanc,8,.03),prisme('cor10',(0,0,z+etage+.12),r*1.16,r*1.10,.08,X.blanc,8,.02)]+coupole((0,0,z+etage+.22),r*.98,r*1.02*dome,20,7,8,fin)
    if flamme: O+=drapeau((r*.80,r*.80,z+etage+.15),r*1.4+.50,.80,.36,VENT)
    O+=[prisme('ann',(0,0,h*.50),r*1.0+.035,r*1.0+.035,.09,X.blanc,8,.02)]
    for i in ban: b=tau*i/8; O+=ici(fanion(r*.62,h*.52),(ap*1.0*cos(b),ap*1.0*sin(b),h-.55),b+pi/2)
    for i in range(8):
        if i not in ban and h>2.4: b=tau*i/8; O+=ici(fenetre(0,0,.17,.55,0),(ap*.985*cos(b),ap*.985*sin(b),h*.55),b+pi/2)
    return ici(O,p)
# ---- étoffes
def onde(nom,l,h,mat,fn,nx=10,nz=14):
    vs=[fn((i/nx-.5)*l,-j/nz*h) for j in range(nz+1) for i in range(nx+1)]; return objet(nom,vs,[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(nz) for i in range(nx)],mat)
def fanion(l,h):
    """longue bannière en pointe, bordée d'or, trident brodé (accrochée en z=0, contre le mur y=0)"""
    f=lambda x,z:(x,-.07-.035*sin(x*7/l+z*3)*min(1,-z*2)-.03,z-(h*.13*(1-abs(x)/(l/2)) if z<-h*.86 else 0)); o=onde('fan',l,h,X.drap,f); o.data.materials.append(X.dore)
    for q in o.data.polygons:
        i,j=q.index%10,q.index//10
        if i in(0,9) or j in(0,13): q.material_index=1
    if getattr(X,'soleil',False):   # chez les Solariens, le soleil d'or remplace le trident
        R=min(l*.20,.115); q=(0,-.13,-h*.36); return [o,tube('barre',[(-l*.62,-.09,.02),(l*.62,-.09,.02)],.035,X.dore,res=3)]+penche([rond('sol',(0,0,0),[(R,0),(R,.02),(.001,.045)],X.dore,14)],q,'X',pi/2)+[tube('ray',[(q[0]+R*1.25*cos(a),q[1]+.01,q[2]+R*1.25*sin(a)),(q[0]+R*(2.0 if i%2 else 1.7)*cos(a),q[1]+.01,q[2]+R*(2.0 if i%2 else 1.7)*sin(a))],lambda t:R*.17*(1-t)+.006,X.dore,res=1) for i,a in enumerate(tau*i/10 for i in range(10))]+[tube('tige',[(0,-.125,-h*.60),(0,-.125,-h*.80)],.014,X.dore,res=1)]
    if getattr(X,'orque',False): return [o,tube('barre',[(-l*.62,-.09,.02),(l*.62,-.09,.02)],.035,X.dore,res=3)]+[tube('gri',[(x-.04*l,-.13,-h*.24),(x+.02*l,-.145,-h*.44),(x+.10*l,-.13,-h*.66)],lambda t:l*.055*sin(pi*(.12+.8*t)),X.blanc,res=2) for x in(-l*.22,0,l*.20)]   # chez les orques, trois griffures
    if getattr(X,'mage',False):   # chez les mages, l'étoile
        R=min(l*.30,.17); q=(0,-.135,-h*.38); P=[(R*(1 if i%2==0 else .42)*sin(pi*i/5),R*(1 if i%2==0 else .42)*cos(pi*i/5)) for i in range(10)]; e_=objet('eto',[(q[0],q[1]-.03,q[2])]+[(q[0]+a,q[1],q[2]+b) for a,b in P],[(0,1+(i+1)%10,1+i) for i in range(10)],X.dore,False); return [o,tube('barre',[(-l*.62,-.09,.02),(l*.62,-.09,.02)],.035,X.dore,res=3),e_]
    y=-.135; c=-h*.46; e=min(l*.045,.030); s_=h*.20; O=[o,tube('ft',[(0,y,c-s_),(0,y,c+s_*1.15)],e,X.dore,res=2),tube('barre',[(-l*.62,-.09,.02),(l*.62,-.09,.02)],.035,X.dore,res=3)]
    return O+[tube('fd',[(0,y,c),(s*l*.20,y,c+.03),(s*l*.24,y,c+s_*.95)],e*.85,X.dore,res=2) for s in(-1,1)]
def drapeau(p,h,l=1.15,H=.52,a=0):
    """un mât et son drapeau au vent, liseré clair"""
    f=lambda x,z:((x+l/2),.13*sin((x+l/2)*5.2+z)*((x+l/2)/l)**.7,z*(1-.30*(x+l/2)/l)-.10*((x+l/2)/l)**1.5+.05*sin((x+l/2)*5)); o=onde('dra',l,H,X.drap,f,16,8); o.data.materials.append(X.lin)
    for q in o.data.polygons:
        if q.index//16 in(3,4): q.material_index=1
    ici([o],(0,0,h-.10)); return ici([tube('mat',[(0,0,0),(0,0,h)],.032,X.poutre,res=3),*spheres([(0,0,h+.04)],.065,X.dore),o],p,a)
def auvent(l,p,h0,h1,raies=9,pieds=True):
    """étal couvert d'une toile rayée : fond en y=0 (haut h1), bord en y=-p (haut h0), festons"""
    O=[]; pr=l/raies
    for i in range(raies):
        x0=-l/2+i*pr; vs=[];fs=[]
        for j in range(7):
            s=j/6; y=-p*s; z=h1+(h0-h1)*s-.10*sin(pi*s); vs+=[(x0,y,z),(x0+pr,y,z)]
        fs=[(2*j,2*j+1,2*j+3,2*j+2) for j in range(6)]; k=len(vs); vs+=[(x0,-p-.02,h0-.10),(x0+pr*.25,-p-.03,h0-.18),(x0+pr*.5,-p-.03,h0-.21),(x0+pr*.75,-p-.03,h0-.18),(x0+pr,-p-.02,h0-.10)]; fs.append((12,k,k+1,k+2,k+3,k+4,13)); O.append(objet('raie',vs,fs,X.drap if i%2==0 else X.lin,False))
    if pieds: O+=[tube('pi',[(s*(l/2-.05),-p+.03,0),(s*(l/2-.05),-p+.03,h0)],.045,X.poutre,res=2) for s in(-1,1)]
    return O+[tube('tr',[(-l/2-.05,-p+.02,h0),(l/2+.05,-p+.02,h0)],.035,X.poutre,res=2)]
# ---- objets
def caisse(p,s=.42,a=0,plein=None):
    O=[boite('fond',-s/2+.03,s/2-.03,-s/2+.03,s/2-.03,0,s*.75,X.poutre,0),amas('lattes',[((q*s/2 if v else 0,0 if v else q*s/2,s*(.14+.25*k)),((.022,s/2,s*.10) if v else (s/2,.022,s*.10)),0) for v in(0,1) for q in(-1,1) for k in range(3)],X.boisc2,.008)]
    if plein is not None: O+=spheres([(U(-s*.33,s*.33),U(-s*.33,s*.33),s*.78+U(-.02,.05)) for _ in range(12)],s*.15,X.fruit[plein])
    return ici(O,p,a)
def tonneau(p,r=.20,h=.52): return [rond('ton',p,[(r*.80,0),(r*.97,h*.25),(r,h*.5),(r*.97,h*.75),(r*.80,h),(r*.74,h),(r*.74,h-.04)],X.boisc2,16)]+[rond('cer',(p[0],p[1],p[2]+h*z),[(r*k,0),(r*k+.012,.0),(r*k+.012,.045),(r*k,.045)],X.fer,16) for z,k in((.16,.93),(.76,.95))]
def jarre(p,h=.55,mat=None): return [rond('jar',p,[(h*.16,0),(h*.30,h*.25),(h*.34,h*.52),(h*.22,h*.80),(h*.13,h*.88),(h*.19,h),(h*.14,h),(h*.10,h*.9)],mat or X.terre2,18)]
def sac(p,s=.3): c=[(p[0],p[1],p[2]+s*.5)]; return [rond('sac',p,[(s*.42,0),(s*.52,s*.22),(s*.48,s*.6),(s*.24,s*.92),(s*.30,s*1.06),(s*.08,s*1.0)],X.lin,14)]
def table(l,p_,a=0,goods=0):
    O=[boite('plat',-l/2,l/2,-.24,.24,.44,.51,X.boisc2,.015)]+[boite('pt',x-.035,x+.035,y-.035,y+.035,0,.45,X.poutre,0) for x in(-l/2+.08,l/2-.08) for y in(-.18,.18)]
    for i in range(int(l/.30)): x=-l/2+.18+i*.30; O+=[rond('bol',(x,U(-.05,.05),.51),[(.07,0),(.12,.07),(.11,.07)],X.terre2 if i%2 else X.boisc2,12)]+spheres([(x+U(-.05,.05),U(-.05,.05),.60+U(0,.03)) for _ in range(5)],.050,X.fruit[(i+goods)%4])
    return ici(O,p_,a)
def cristal(p,s=.3,socle=True):
    if getattr(X,'soleil',False): return pointe(p,s*.62)
    p=V(p); O=[]
    if socle: O=[boite('scl',p.x-s*.42,p.x+s*.42,p.y-s*.42,p.y+s*.42,p.z,p.z+s*.25,X.blanc,.02)]; p=p+V((0,0,s*.25))
    return O+[prisme('cr',p,s*.16,s*.42,s*.42,X.cristal,4,.012,0),prisme('cr',p+V((0,0,s*.42)),s*.42,.01,s*.95,X.cristal,4,.010,0)]
def pointe(p,l): p=V(p); return [prisme('ptb',p,l*.78,l*.72,l*.30,X.creme,4,.012,pi/4),prisme('pte',p+V((0,0,l*.30)),l*.66,.012,l*1.25,X.dore,4,.008,pi/4)]   # petite pyramide dorée
def pilier(p,h,l=.42,crist=True): return ici([boite('pil',-l/2,l/2,-l/2,l/2,0,h,X.mur,.035),boite('pib',-l/2-.07,l/2+.07,-l/2-.07,l/2+.07,0,.16,X.mur2,.03),boite('pit',-l/2-.08,l/2+.08,-l/2-.08,l/2+.08,h-.05,h+.08,X.blanc,.03),boite('pif',-l/2-.02,l/2+.02,-l/2-.02,l/2+.02,h-.22,h-.12,X.drap,0)]+(cristal((0,0,h+.08),.34,False) if crist else []),p)
def fontaine(p,r=.85):
    """bassin rond, vasque et jet d'eau"""
    O=[rond('mar',(0,0,0),[(r*1.12,0),(r*1.12,.10),(r,.12),(r*.98,.30),(r*1.05,.33),(r*1.05,.42),(r*.86,.42),(r*.84,.20)],X.blanc,32),rond('eau',(0,0,.30),[(r*.87,0),(.001,.012)],X.eau,32),rond('pied',(0,0,.2),[(.16,0),(.10,.2),(.11,.45),(.34,.62),(.38,.68),(.33,.68)],X.blanc,20),rond('eau2',(0,0,.86),[(.33,0),(.001,.01)],X.eau,20)]+cristal((0,0,.86),.42,False)
    for i in range(10): a=tau*i/10; O.append(tube('jet',[(.33*cos(a),.33*sin(a),.88),(.46*cos(a),.46*sin(a),.82),(.55*cos(a),.55*sin(a),.55),(.58*cos(a),.58*sin(a),.31)],.022,X.ecume,res=2))
    return ici(O+[rond('rem',(.58*cos(tau*i/10),.58*sin(tau*i/10),.312),[(.09,0),(.06,.008)],X.ecume,8) for i in range(10)],p)
def bouclier_mur(p,r=.24,a=0): return ici(penche([rond('bou',(0,0,0),[(r,0),(r*.96,.03),(r*.5,.07),(.001,.09)],X.drap,20),rond('boo',(0,0,0),[(r*1.08,0),(r*1.08,.04),(r*.95,.045)],X.dore,20),rond('bom',(0,0,.07),[(r*.28,0),(r*.24,.05),(.001,.07)],X.dore,12)],(0,0,0),'X',pi/2),p,a)
def lance(p,h=1.5,pen=.0,a=0): 
    d=V((sin(pen)*cos(a),sin(pen)*sin(a),cos(pen))); p=V(p); return [tube('lan',[p,p+d*h],.020,X.boisc2,res=2),tube('fer',[p+d*h,p+d*(h+.07),p+d*(h+.26)],lambda s:.040*(1-s) if s else .018,X.fer,res=2)]
def ratelier(l=1.3,p=(0,0,0),a=0,n=6,boucl=True):
    O=[boite('rb',-l/2,l/2,.02,.09,z,z+.07,X.poutre,.01) for z in(.35,.85)]+[boite('rm',x-.04,x+.04,0,.10,0,1.0,X.poutre,.01) for x in(-l/2,l/2)]
    for i in range(n): O+=lance((-l/2+.12+i*(l-.24)/(n-1),-.10,0),1.35+U(-.05,.08),.10,pi/2)
    if boucl: O+=bouclier_mur((-l*.25,-.14,.38),.21)+bouclier_mur((l*.25,-.14,.38),.21)
    return ici(O,p,a)
def mannequin(p,a=0): return ici([tube('mp',[(0,0,0),(0,0,1.05)],.05,X.poutre,res=2),tube('mb',[(-.36,0,.80),(.36,0,.80)],.045,X.poutre,res=2),rond('mc',(0,0,.42),[(.10,0),(.19,.12),(.21,.36),(.13,.50),(.05,.52)],X.paille,14),*spheres([(0,0,1.08)],.13,X.paille),rond('mt',(0,0,.60),[(.205,0),(.215,.07),(.205,.14)],X.drap,14)]+bouclier_mur((-.36,-.05,.80),.17),p,a)
def cible(p,r=.36,a=0): return ici([penche([rond('c%d'%i,(0,0,.02*i),[(q,0),(q,.05 if i==0 else .015),(.001,.05 if i==0 else .015)],m_,22)],(0,0,.72),'X',pi/2-.18)[0] for i,(q,m_) in enumerate(((r,X.paille),(r*.80,X.lin),(r*.55,X.drap),(r*.24,X.rouge)))]+[tube('cp',[(s*.22,.06,0),(s*.12,.02,.9)],.035,X.poutre,res=2) for s in(-1,1)]+[tube('cq',[(0,.42,0),(0,.05,.85)],.035,X.poutre,res=2)],p,a)
def brasero(p,h=.75):
    flam=m_cristal('flamme',(1.0,.26,.015),1.15) if 'flamme' not in bpy.data.materials else bpy.data.materials['flamme']; O=[rond('bra',(0,0,h),[(.06,0),(.20,.12),(.23,.20),(.18,.20)],X.dore,16)]+[tube('bp',[(.05*cos(a),.05*sin(a),h+.02),(.20*cos(a),.20*sin(a),0)],.025,X.fer,res=2) for a in(0,tau/3,2*tau/3)]
    return ici(O+[tube('fl',[(.08*cos(i*1.3),.08*sin(i*1.3),h+.16),(.07*cos(i*1.3+.6),.07*sin(i*1.3+.6),h+.30),(.02,.0,h+.42+.06*(i%3))],lambda s:.07*(1-s)+.004,flam,res=3) for i in range(5)],p)
# ---- jardins et sol
def cypres_(p,h=1.9,r=.26): k=12; return ici([tube('ct',[(0,0,0),(0,0,h*.4)],.05,X.ecorce,res=2),houppe([(U(-.02,.02),U(-.02,.02),h*(.10+.86*j/(k-1))) for j in range(k)],[r*max(.10,sin(pi*min(1,(.20+.80*j/(k-1)))**.80))**.7+.03 for j in range(k)],X.cypres,.045,4200,1.0,.9)],p)
def buisson_(p,l=.5,fl=None,mat=None): c,r,O=buis(l,mat or X.chene,900,.075); return ici(O+(fleurs(int(26*l),c,l*.33,FL[fl],.042) if fl else []),p)
def jardiniere(l,p,a=0,fl='bleu',vert=None):
    O=[boite('jd',-l/2,l/2,-.17,.17,0,.26,X.blanc,.025),boite('jt',-l/2+.05,l/2-.05,-.12,.12,.2,.265,X.noir,0)]; n=max(2,int(l/.24)); c=[(-l/2+.15+i*(l-.30)/(n-1),U(-.03,.03),.34+U(-.02,.04)) for i in range(n)]
    return ici(O+[houppe(c,[.17]*n,vert or X.vert,.040,2600,.8,.9)]+fleurs(n*7,c,.16,FL[fl],.040),p,a)
def lierre(l,h,p=(0,0,0),a=0,dens=1.0):
    """un rideau de lierre qui retombe sur un mur (y=0), plus fourni en haut"""
    c=[];r=[]
    for i in range(int(l*h*26*dens)): x=U(-l/2,l/2); s=U(0,1)**1.7; lim=.35+.65*(.5+.5*perlin.noise(V((x*2.3,p[0]*3+p[1],0)))) ; c.append((x,-.04,-s*h*lim)); r.append(U(.07,.13)*(1.1-.4*s))
    return ici([houppe(c,r,X.vert if U(0,1)<.5 else X.chene,.046,3600,1.0,.8)],p,a)
def dallage(dedans,x0,x1,y0,y1,pas=.46,mat=None,z=.035,a=0,joint=.018):
    """dalles posées en rangs décalés ; `dedans(x,y)` rend la chance (0 à 1) qu'une dalle soit là"""
    P=[]; j=0; y=y0
    while y<y1:
        h=pas*U(.86,1.10); x=x0+(j%2)*pas*.5+U(-.05,.05)
        while x<x1:
            l=pas*U(.80,1.35); c=(x+l/2,y+h/2)
            if U(0,1)<dedans(*c): P.append(((c[0],c[1],z/2+U(-.008,.012)),(l/2-joint,h/2-joint,z/2+.02),U(-.02,.02)))
            x+=l
        y+=h; j+=1
    return [amas('dalles',P,mat or X.pave,.022)] if P else []
def terre_battue(rayon,bord,mat=None,n=96,z=.006):
    """la terre foulée autour du bâtiment, qui s'efface dans l'herbe (bord : part du rayon où elle se fond)"""
    m=(mat or X.sable).copy(); t=m.node_tree; p=t.nodes['Principled BSDF']; o=[q for q in t.nodes if q.type=='OUTPUT_MATERIAL'][0]; tr=t.nodes.new('ShaderNodeBsdfTransparent'); mx=t.nodes.new('ShaderNodeMixShader'); at=t.nodes.new('ShaderNodeAttribute'); at.attribute_name='fondu'; nb=bruit(t,3.2,6); ad=t.nodes.new('ShaderNodeMath'); ad.operation='ADD'; L(t,at.outputs['Fac'],ad.inputs[0]); L(t,plage(t,nb.outputs[0],.3,.7,-.38,.38),ad.inputs[1]); L(t,plage(t,ad.outputs[0],.34,.62,0,1),mx.inputs[0]); L(t,tr.outputs[0],mx.inputs[1]); L(t,p.outputs[0],mx.inputs[2]); L(t,mx.outputs[0],o.inputs[0])
    vs=[(0,0,z)];f=[1.0];fs=[]
    for k,q in enumerate((bord,1.0)):
        for i in range(n): a=tau*i/n; R=rayon(a)*q; vs.append((R*cos(a),R*sin(a),z)); f.append(1.0 if k==0 else 0.0)
    fs=[(0,1+i,1+(i+1)%n) for i in range(n)]+[(1+i,1+n+i,1+n+(i+1)%n,1+(i+1)%n) for i in range(n)]; o=objet('terre',vs,fs,m,False); at_=o.data.attributes.new('fondu','FLOAT','POINT'); at_.data.foreach_set('value',f); return [o]
def marches(l,n,h,p_,mat=None,joues=True):
    """un escalier qui descend vers -Y depuis y=0, z=h"""
    O=[amas('marche',[((0,-(i+.5)*p_,(h-h*i/n)/2),(l/2,p_/2+.02,(h-h*i/n)/2),0) for i in range(n)],mat or X.pave2,.022)]
    if joues: O+=[biseaute('joue',[(s*(l/2+a),y,z) for a in(0,.26) for y,z in((0,0),(-n*p_-.12,0),(-n*p_-.12,.20),(0,h+.12))],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],X.blanc,.025) for s in(-1,1)]
    return O
def rosace(p,r):
    """le médaillon de mosaïque : anneaux et vague en spirale"""
    O=[rond('md%d'%i,(0,0,.040+.004*i),[(q*r,0),(.001,.001)],m_,40) for i,(q,m_) in enumerate(((1.0,X.blanc),(.93,X.mosa),(.80,X.lin)))]
    for k in range(3): O.append(tube('sp',[(r*.76*s**.8*cos(tau*k/3+s*4.6),r*.76*s**.8*sin(tau*k/3+s*4.6),.052) for s in[i/22 for i in range(23)]],lambda s:r*.085*(.25+s) ,X.mosa,res=2))
    for o in O[3:]: o.matrix_basis=M.Diagonal((1,1,.12,1))@o.matrix_basis; o.location.z+=.05
    return ici(O+[rond('mc',(0,0,.06),[(r*.14,0),(.001,.004)],X.dore,16)],p)
def merlettes(n,l,p,a=0): return ici(spheres([(-l/2+i*l/(n-1),0,0) for i in range(n)],.045,X.dore),p,a)

def balustrade(a,b,z,h=.34,pas=.20):
    """petite rambarde de pierre à balustres, de a vers b"""
    a,b=V((*a,0)),V((*b,0)); d=b-a; l=d.length; g=math.atan2(d.y,d.x); n=max(2,int(l/pas)); return ici([boite('mainc',-l/2,l/2,-.07,.07,h-.07,h,X.blanc,.015),boite('balb',-l/2,l/2,-.06,.06,0,.05,X.blanc,.01)]+[rond('bals',(-l/2+(i+.5)*l/n,0,.05),[(.030,0),(.055,.08),(.025,.17),(.035,h-.12)],X.blanc,8) for i in range(n)],tuple((a+b)/2+V((0,0,z))),g)
def pot(p,h=.34,fl='bleu',mat=None): return jarre(p,h,mat or X.terre2)+ici([houppe([(0,0,h*1.18)],[h*.55],X.vert,.040,3000,.9,.9)]+fleurs(9,[(0,0,h*1.18)],h*.52,FL[fl],.042),p)
# ---- ornements
VENT=38*pi/180+.12   # les drapeaux flottent vers la droite de l'écran
def coquille(p,r,mat=None):
    """la coquille des frontons : un éventail de côtes, posé contre le plan y"""
    p=V(p); O=[]; n=9
    for i in range(n):
        a=pi*(.08+.84*i/(n-1)); d=V((cos(a),0,sin(a))); O.append(tube('cot',[p+d*r*.12+V((0,-.02,0)),p+d*r*.6+V((0,-.07,0)),p+d*r*(1.0+.05*(i%2))+V((0,-.035,0))],lambda s:r*(.045+.085*s) if s<.99 else r*.07,mat or X.dore,res=3))
    return O+spheres([tuple(p+V((0,-.05,r*.04)))],r*.17,X.dore)+[tube('bas',[p+V((-r*.42,-.03,-.01)),p+V((r*.42,-.03,-.01))],r*.07,X.dore,res=2)]
def volute(p,s,sens=1,mat=None):
    """la vague enroulée, en relief, de part et d'autre de la coquille"""
    p=V(p); P=[p+V((sens*(s*1.9*(1-t)+s*(.52-.42*t)*cos(t*8.2)*min(1,t*3)),-.035,s*.55*min(1,t*2.2)-s*(.52-.42*t)*sin(t*8.2)*min(1,t*2)*1.0)) for t in[i/26 for i in range(27)]]; return [tube('vol',P,lambda q:s*(.10+.05*sin(pi*q)),mat or X.cristal,res=2)]
def lucarne(p,a=0,l=.44):
    """petite fenêtre de toit : joues de pierre, pignon, deux pans de tuiles"""
    h=.42; O=[boite('luc',-l/2,l/2,-.02,.62,-.35,h,X.blanc,.02)]+fenetre(0,.02,l*.46,.34,-.03)+[biseaute('lpi',[(-l/2-.04,y,h) for y in(-.05,.02)]+[(l/2+.04,y,h) for y in(-.05,.02)]+[(0,y,h+.27) for y in(-.05,.02)],[(0,2,4),(5,3,1),(0,1,3,2),(2,3,5,4),(4,5,1,0)],X.blanc,.008)]
    for s in(-1,1): O+=pan_tuiles(*(((l/2+.10,-.12,h-.03),(l/2+.10,.80,h-.03),(0,.80,h+.33),(0,-.12,h+.33)) if s>0 else ((-l/2-.10,.80,h-.03),(-l/2-.10,-.12,h-.03),(0,-.12,h+.33),(0,.80,h+.33))),.17,.24)
    return ici(O+epi((0,-.10,h+.33),.24),p,a)
def cascade(p,a=0,l=.62,h=1.35):
    """une niche d'où l'eau tombe dans une vasque, contre un mur (y=0)"""
    v=contour(0,.34,l*.74,h-.34); O=[objet('nic',[(x,-.02,z) for x,z in v],[tuple(range(len(v)))],X.noir,False)]+arc_claveaux(0,.34,l*.74,h-.34,0,.13,.10,7)
    vs=[];fs=[]; n=9
    for j in range(9):
        t=j/8; vs+=[((i/(n-1)-.5)*l*.52,-.06-.20*t**.5-.02*(i%2),h*.80-(h*.80-.36)*t**1.3) for i in range(n)]
    fs=[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(8) for i in range(n-1)]; O.append(objet('chute',vs,fs,X.eau)); O+=[tube('filet',[(x,-.09,h*.79),(x,-.22,h*.55),(x,-.29,.37)],.013,X.ecume,res=2) for x in(-.13,-.05,.04,.12)]
    r=l*.62; O+=ici([rond('vas',(0,0,0),[(r*.50,0),(r*.62,.06),(r*.95,.26),(r*1.08,.33),(r*1.08,.40),(r*.92,.40),(r*.90,.30)],X.blanc,24),rond('vao',(0,0,.35),[(r*.92,0),(.001,.01)],X.eau,24),rond('vec',(0,.06,.362),[(r*.34,0),(.001,.02)],X.ecume,12)],(0,-.26,0)); return ici(O,p,a)
def garde(p,a=0,h=1.25):
    """un hoplite de pierre sur son socle : casque à cimier, bouclier, lance"""
    m=X.statue; O=[boite('gs',-.27,.27,-.27,.27,0,.30,X.mur,.03),boite('gt',-.31,.31,-.31,.31,.28,.36,X.blanc,.02)]; z=.36; k=h/1.25
    O+=[rond('jam',(s*.085,0,z),[(.060,0),(.050,.12),(.075,.30),(.085,.45)],m,10) for s in(-1,1)]+[rond('tun',(0,0,z+.38),[(.20,0),(.15,.18),(.19,.42),(.17,.52),(.06,.56),(.055,.60)],m,14)]+spheres([(0,0,z+1.04)],.105,m)+[rond('cas',(0,0,z+1.0),[(.125,0),(.128,.08),(.09,.16),(.001,.19)],m,14),tube('cim',[(0,-.13,z+1.17),(0,0,z+1.25),(0,.15,z+1.12)],.032,X.drap,res=2)]
    O+=[tube('brs',[(.18,0,z+.86),(.29,-.08,z+.70),(.31,-.17,z+.80)],.045,m,res=2)]+lance((.33,-.19,.36),1.35)+bouclier_mur((-.15,-.20,z+.62),.24); return ici(O,p,a,k)
def etendard(p,a=0,h=1.55,l=.46): return ici([tube('ep',[(s*(l/2+.07),0,0),(s*(l/2+.07),0,h)],.032,X.poutre,res=2) for s in(-1,1)]+spheres([(s*(l/2+.07),0,h+.04) for s in(-1,1)],.055,X.dore)+[tube('et',[(-l/2-.07,0,h-.08),(l/2+.07,0,h-.08)],.026,X.poutre,res=2)]+ici(fanion(l,h*.66),(0,.09,h-.10)),p,a)
def rocaille(P,g=0):
    """rochers et plantes au pied des murs : (x, y, taille)"""
    O=[]
    for i,(x,y,s) in enumerate(P):
        O.append(pierre((x,y,0),s*U(.85,1.1),500+g*17+i)); 
        if s>.25: O.append(pierre((x+s*U(.7,1.0),y-s*U(.2,.6),0),s*U(.4,.6),560+g*17+i))
        O.append(brins(8,.08,U(.24,.38),.8,X.brin,.018,p=(x-s*.8,y-s*.4,0)))
    return O
def meurtriere(x,z,y,h=.62): return [boite('mt',x-.045,x+.045,y-.012,y+.05,z,z+h,X.noir,0),amas('mtc',[((x+s*.12,y-.015,z+h*(k+.5)/3),(.065,.035,h/6-.006),0) for s in(-1,1) for k in range(3)]+[((x,y-.02,z+h+.06),(.20,.045,.055),0)],X.claveau,.012)]
# ---- le plan
MONDE=13            # pixels monde par unité
TOUR=-38*pi/180     # la façade (-Y) regarde en bas à gauche, du côté du soleil ; le flanc (+X) en bas à droite
def socle(x0,x1,y0,y1,h): return [boite('po',x0,x1,y0,y1,0,h,X.mur2,.05),boite('poc',x0-.09,x1+.09,y0-.09,y1+.09,h-.10,h+.04,X.blanc,.03)]
def autour(a_,b_,amp=.45,graine_=0,dy=0):   # contour irrégulier d'une ellipse carrée
    def r(a): c,s=abs(cos(a)),abs(sin(a)); e=3.0; return (1/((c/a_)**e+(s/b_)**e))**(1/e)*(1+.06*perlin.noise(V((cos(a)*2.2,sin(a)*2.2,graine_)))*amp/.45*2)
    return r
def verdure(P,h0=.10,h1=.22):   # des touffes d'herbe et des cailloux aux endroits donnés
    O=[]
    for x,y in P:
        O.append(brins(int(U(5,9)),.07,U(h0,h1)*1.5,.8,X.brin,.018,p=(x,y,0)))
        if U(0,1)<.35: O.append(pierre((x+U(-.2,.2),y+U(-.2,.2),0),U(.06,.13),int(U(0,999)),False))
    return O
def bord(a_,b_,n,k0=.86,k1=1.06,saute=lambda x,y:False,g=0):
    r=autour(a_,b_,.45,g); P=[]
    for i in range(n):
        a=U(0,tau); q=r(a)*U(k0,k1); p=(q*cos(a),q*sin(a))
        if not saute(*p): P.append(p)
    return P
# ---- corps de bâtiment et outils des métiers
def corps(l,p,h,f,p_=(0,0,0),a=0,deb=.26,av=.20,mat=None,frise=True,quoins=True):
    """une maison à deux pentes, faîte le long de Y, pignon vers -Y (a=pi/2 : pignon vers +X, long mur vers -Y)"""
    m=mat or X.mur; O=[boite('corps',-l/2,l/2,-p/2,p/2,0,h,m,.03),boite('soub',-l/2-.07,l/2+.07,-p/2-.07,p/2+.07,0,.30,X.mur2,.04)]
    for s in(-1,1): O+=ici([panneau('pgn',l,.02,.14,[],m,f)],(0,s*(p/2-.07),h-.01))
    if frise: O+=[boite('frs',-l/2-.035,l/2+.035,-p/2-.035,p/2+.035,h-.30,h-.12,X.drap,0),boite('fil',-l/2-.055,l/2+.055,-p/2-.055,p/2+.055,h-.345,h-.295,X.dore,.008),boite('cor',-l/2-.10,l/2+.10,-p/2-.10,p/2+.10,h-.12,h-.02,X.blanc,.02)]
    if quoins: n=int((h-.35)/.30); O.append(amas('chaine',[((x*(l/2+.02),y*(p/2+.02),.30+(i+.5)*(h-.70)/n),((.15,.08)[(i+(x*y>0))%2],(.08,.15)[(i+(x*y>0))%2],(h-.70)/n/2-.008),0) for x in(-1,1) for y in(-1,1) for i in range(n)],X.claveau,.015))
    return ici(O+toit_pignon(-l/2,l/2,-p/2,p/2,h+.03,f,deb,av),p_,a)
def cheminee(p,h,s=.42,feu=False):
    O=[boite('chm',-s/2,s/2,-s/2,s/2,0,h,X.mur,.03),boite('chc',-s/2-.08,s/2+.08,-s/2-.08,s/2+.08,h-.06,h+.07,X.blanc,.025),boite('cht',-s*.32,s*.32,-s*.32,s*.32,h+.05,h+.08,X.noir,0)]+[cyl('mitre',(x*s*.22,0,h+.06),s*.20,s*.15,.24,X.terre2,12) for x in(-1,1)]
    return ici(O,p)
def muret(a,b,h=.42): a,b=V((*a,0)),V((*b,0)); d=b-a; l=d.length; return ici([boite('mrt',-l/2,l/2,-.11,.11,0,h,X.mur,.03),boite('mrc',-l/2,l/2,-.16,.16,h-.02,h+.08,X.blanc,.025)],tuple((a+b)/2),math.atan2(d.y,d.x))
def lucarne2(p,a=0,l=.62,h=.44):
    """lucarne : jambages clairs, baie sombre, fronton, deux petits pans de tuiles"""
    e=.10; O=[boite('lj',-l/2,l/2,0,.8,-.45,h-.07,X.blanc,.015),boite('lb',-l/2+e,l/2-e,-.012,.02,.03,h-.05,X.noir,0),boite('la',-l/2-.06,l/2+.06,-.09,.02,-.05,.03,X.claveau,.012),boite('lc',-.018,.018,-.03,.0,.03,h-.05,X.planche,0),biseaute('lf',[(-l/2-.02,y,h) for y in(-.02,.06)]+[(l/2+.02,y,h) for y in(-.02,.06)]+[(0,y,h+l*.40) for y in(-.02,.06)],[(0,2,4),(5,3,1),(0,1,3,2),(2,3,5,4),(4,5,1,0)],X.blanc,.008)]
    q=l/2+.12; z1=h+l*.42+.09; z0=z1-(z1-h)*q/(l/2)
    O+=pan_tuiles((q,-.13,z0),(q,.95,z0),(0,.95,z1),(0,-.13,z1),.155,.21,X.faite)+pan_tuiles((-q,.95,z0),(-q,-.13,z0),(0,-.13,z1),(0,.95,z1),.155,.21,X.faite)+faitiere((0,-.15,z1+.02),(0,.95,z1+.02),.06)
    return ici(O,p,a)
def roc(p,d,g,mat=None,a=None,b=.05):
    """un bloc de roche à facettes : l'enveloppe de points tirés sur un ellipsoïde"""
    q=np.random.default_rng(g); bm=bmesh.new()
    for _ in range(15): v=q.normal(size=3); v/=np.linalg.norm(v); v*=q.uniform(.82,1.0); bm.verts.new((v[0]*d[0],v[1]*d[1],v[2]*d[2]))
    r=bmesh.ops.convex_hull(bm,input=bm.verts[:]); bmesh.ops.delete(bm,geom=[e for e in r['geom_interior'] if isinstance(e,bmesh.types.BMVert)],context='VERTS'); bmesh.ops.bevel(bm,geom=bm.edges[:],offset=b*min(d),segments=2,affect='EDGES',profile=.6); R=M.Rotation(q.uniform(0,tau) if a is None else a,3,'Z')
    for v in bm.verts: v.co=R@v.co+V(p)
    me=bpy.data.meshes.new('roc'); bm.to_mesh(me); bm.free(); me.materials.append(mat or X.roche); o=bpy.data.objects.new('roc',me); bpy.context.collection.objects.link(o); return o
def rondin(a,b,r=.13): a,b=V(a),V(b); u=(b-a).normalized(); return [tube('rdn',[a,a.lerp(b,.5)+V((0,0,U(-.01,.01))),b],r,X.tronc,res=4),tube('coeur',[a-u*.018,b+u*.018],r*.86,X.aubier,res=4),tube('moelle',[a-u*.026,b+u*.026],r*.30,X.planche,res=3)]
def pile_rondins(p,a=0,l=1.7,n=4,r=.15):
    """des troncs empilés le long de X, calés par des pieux"""
    O=[]
    for z in range(n):
        for i in range(n-z): y=(i-(n-z-1)/2)*r*2.04; O+=rondin((-l/2+U(-.08,.08),y,r+z*r*1.75),(l/2+U(-.08,.08),y,r+z*r*1.75),r*U(.90,1.04))
    return ici(O+[tube('pieu',[(x*l*.32,s*(n*r+.05),0),(x*l*.32,s*(n*r+.03),r*3.2)],.04,X.poutre,res=2) for x in(-1,1) for s in(-1,1)],p,a)
def anneau(nom,p,r0,r1,h,mat,n=24):
    vs=[];fs=[]
    for i in range(n): c,s=cos(tau*i/n),sin(tau*i/n); vs+=[(p[0]+r*c,p[1]+r*s,p[2]+z) for r,z in((r0,0),(r1,0),(r1,h),(r0,h))]
    for i in range(n): k=(i+1)%n; fs+=[(4*i+j,4*k+j,4*k+(j+1)%4,4*i+(j+1)%4) for j in range(4)]
    return objet(nom,vs,fs,mat,False)
def roue(p,r=.36,a=0,e=.045,pen=0):
    """une roue à rayons, debout, l'axe le long de Y"""
    O=[anneau('jante',(0,0,-e),r*.80,r,2*e,X.poutre),anneau('fret',(0,0,-e*.9),r*.99,r*1.03,1.8*e,X.fer),amas('rais',[((cos(tau*i/8)*r*.46,sin(tau*i/8)*r*.46,0),(r*.38,.022,.022),tau*i/8) for i in range(8)],X.boisc2,.006),cyl('moyeu',(0,0,-e*1.6),r*.17,r*.17,e*3.2,X.fer,12)]
    penche(O,(0,0,0),'X',pi/2+pen); return ici(O,p,a)
def charrette(p,a=0,charge='sacs'):
    O=[amas('fondch',[((0,(i-2)*.145,.44),(.72,.066,.025),0) for i in range(5)],X.boisc2,.008),tube('essieu',[(0,-.50,.36),(0,.50,.36)],.035,X.poutre,res=2)]
    for s in(-1,1): O+=roue((0,s*.47,.36),.36)+[tube('riv',[(-.72,s*.37,.72),(.72,s*.37,.72)],.026,X.poutre,res=2),tube('bran',[(-.6,s*.30,.42),(.75,s*.30,.42),(1.55,s*.24,.10)],.032,X.poutre,res=2)]+[tube('mt',[(x,s*.36,.44),(x,s*.37,.74)],.022,X.poutre,res=2) for x in(-.70,-.25,.25,.70)]
    if charge=='sacs': O+=[o for x,y in((-.42,-.14),(-.40,.18),(.02,-.12),(.05,.17),(.42,.02)) for o in sac((x,y,.46),.36)]+sac((-.15,.02,.74),.32)
    if charge=='foin': O+=meule((0,0,.46),.50,.55)
    if charge=='bois':
        for i,(y,z) in enumerate(((-.22,.58),(0,.58),(.22,.58),(-.11,.77),(.11,.77))): O+=rondin((-.85,y,z),(.85+U(-.1,.1),y,z),.105)
    if charge=='legumes': O+=spheres([(U(-.60,.60),U(-.27,.27),.55+U(0,.10)) for _ in range(34)],.105,X.fruit[0])+spheres([(U(-.60,.60),U(-.27,.27),.58+U(0,.10)) for _ in range(12)],.09,X.fruit[2])
    return ici(O,p,a)
def cloture(P,h=.52,ferme=False):
    O=[]; Q=[V((*q,0)) for q in P]; Q+=[Q[0]] if ferme else []
    for a,b in zip(Q,Q[1:]):
        m=max(1,round((b-a).length/.72))
        for i in range(m+1): q=a.lerp(b,i/m); O.append(tube('potx',[q,q+V((U(-.02,.02),U(-.02,.02),h*U(.98,1.12)))],.042,X.poutre,res=2))
        for z in(.42,.84): O.append(tube('lisse',[a+V((0,0,h*z+U(-.02,.02))),b+V((0,0,h*z+U(-.02,.02)))],.028,X.boisc2,res=2))
    return O
def meule(p,r=.5,h=.7): return ici([rond('meu',(0,0,0),[(r*.86,0),(r,h*.20),(r*.92,h*.50),(r*.58,h*.82),(.001,h)],X.paille,18)]+[brins(16,r*.75,h*.42,1.2,X.ble,.020,.8,(0,0,h*z)) for z in(.12,.40,.66)],p)
def botte(p,a=0,s=1): return ici([boite('bot',-.32,.32,-.20,.20,0,.34,X.paille,.06),boite('l1',-.17,-.13,-.215,.215,-.01,.355,X.poutre,0),boite('l2',.13,.17,-.215,.215,-.01,.355,X.poutre,0),brins(12,.20,.16,1.2,X.ble,.018,.8,(0,0,.28))],p,a,s)
def enclume(p,a=0): return ici([cyl('bil',(0,0,0),.24,.22,.36,X.ecorce,14),cyl('bi2',(0,0,.35),.21,.21,.02,X.boisc2,14),boite('en0',-.14,.14,-.10,.10,.37,.43,X.fer,.02),boite('en1',-.08,.08,-.06,.06,.42,.54,X.fer,.02),boite('en2',-.20,.18,-.09,.09,.53,.64,X.fer,.025),tube('cor',[(.16,0,.59),(.42,0,.62)],lambda s:.075*(1-s)+.012,X.fer,res=3),boite('mart',-.10,.02,-.045,.045,.65,.73,X.fer,.01),tube('man',[(-.04,0,.70),(-.10,-.32,.68)],.018,X.boisc2,res=2)],p,a)
def cheval(p,a=0,s=1.15,robe=0,selle=True):
    """un cheval au repos, tourné vers +X"""
    m=X.robe[robe]; c=X.crin
    O=[tube('tronc',[(-.50,0,.93),(-.38,0,.95),(-.15,0,.90),(.12,0,.88),(.32,0,.94),(.44,0,1.0)],lambda q:.10+.125*min(1,sin(pi*min(1,max(0,q*.92+.05)))**.45),m,res=5),tube('cou',[(.30,0,.98),(.46,0,1.18),(.58,0,1.42),(.62,0,1.54)],lambda q:.175-.085*q,m,res=4),tube('tete',[(.57,0,1.55),(.70,0,1.47),(.86,0,1.30),(.92,0,1.22)],lambda q:(.095,.092,.066,.056)[min(3,int(q*3.01))],m,res=4)]
    O+=[tube('or',[(.58,k*.05,1.60),(.57,k*.07,1.74)],lambda q:.030*(1-q)+.006,m,res=2) for k in(-1,1)]+[tube('crin',[(.54,0,1.66),(.44,0,1.44),(.30,0,1.22),(.18,0,1.10)],lambda q:.060-.02*q,c,res=3),tube('queue',[(-.54,0,1.02),(-.68,0,.88),(-.70,0,.60),(-.66,0,.34)],lambda q:.045+.035*sin(pi*q),c,res=3)]
    for x,k,d in((.33,1,.03),(.30,-1,.10),(-.40,1,-.05),(-.43,-1,.02)): O+=[tube('jb',[(x,k*.11,.86),(x+d*.5,k*.12,.62),(x+d*.8-(.05 if x<0 else 0),k*.12,.44),(x+d,k*.12,.08)],lambda q:.098-.066*min(1,q*1.35),m,res=3),cyl('sab',(x+d,k*.12,0),.050,.038,.09,X.noir,10)]
    if selle: O+=[tube('tapis',[(-.17,0,.905),(.13,0,.885)],.232,X.drap,res=5),tube('tapb',[(-.185,0,.905),(-.165,0,.905)],.238,X.dore,res=5),tube('tapb',[(.125,0,.885),(.145,0,.885)],.238,X.dore,res=5)]
    return ici(O,p,a,s)
def tete_cheval(p,a=0,robe=0): return ici([tube('cou',[(0,.30,.62),(0,.02,.86),(0,-.12,1.06)],lambda q:.17-.07*q,X.robe[robe],res=4),tube('tet',[(0,-.08,1.10),(0,-.22,1.02),(0,-.40,.84)],lambda q:.10-.042*q,X.robe[robe],res=4),tube('crin',[(0,.0,1.18),(0,.12,1.02),(0,.28,.86)],.05,X.crin,res=3)]+[tube('or',[(k*.05,-.05,1.16),(k*.07,-.03,1.29)],lambda q:.028*(1-q)+.006,X.robe[robe],res=2) for k in(-1,1)],p,a)
def catapulte(p,a=0,s=1):
    """un onagre : châssis, quatre roues, bras à cuillère bandé vers l'arrière (tir vers +X)"""
    O=[boite('lg',-1.15,1.15,k*.46-.07,k*.46+.07,.34,.52,X.poutre,.02) for k in(-1,1)]+[boite('tv',x-.07,x+.07,-.55,.55,.36,.50,X.boisc2,.02) for x in(-1.0,-.35,.35,1.0)]
    for x in(-.78,.78):
        for k in(-1,1): O+=roue((x,k*.64,.32),.32)
    for k in(-1,1): O+=[tube('mt1',[(.30,k*.46,.45),(.12,k*.42,1.35)],.062,X.poutre,res=3),tube('mt2',[(-.50,k*.46,.45),(.10,k*.42,1.25)],.050,X.poutre,res=3),tube('mt3',[(.95,k*.46,.45),(.16,k*.42,1.20)],.045,X.poutre,res=3)]
    O+=[tube('trav',[(.12,-.55,1.38),(.12,.55,1.38)],.080,X.boisc2,res=3),tube('cord',[(-.05,-.52,.58),(-.05,.52,.58)],.105,X.lin,res=3),tube('bras',[(-.02,0,.55),(-.55,0,.98),(-1.15,0,1.42)],lambda q:.068-.018*q,X.boisc2,res=3),rond('cuil',(-1.24,0,1.42),[(.05,0),(.17,.05),(.20,.13),(.15,.12)],X.poutre,14),pierre((-1.24,0,1.44),.13,77,False)]
    O+=[tube('tir',[(-.95,s_*.12,1.24),(-1.02,s_*.30,.50)],.016,X.lin,res=2) for s_ in(-1,1)]+[cyl('treuil',(-1.0,0,.5),.01,.01,.01,X.fer,8)]+[boite('plq',-.10,.35,k*.55-.012,k*.55+.012,.36,.50,X.dore,.004) for k in(-1,1)]
    return ici(O,p,a,s)
def wagonnet(p,a=0,charge=True):
    c=[biseaute('benne',[(-.36,-.22,.24),(.36,-.22,.24),(.36,.22,.24),(-.36,.22,.24),(-.46,-.32,.62),(.46,-.32,.62),(.46,.32,.62),(-.46,.32,.62)],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],X.boisc2,.02),anneau('cerw',(0,0,.0),.01,.02,.01,X.fer,4)]+[tube('bw',[(-.47,-.33,.62),(.47,-.33,.62),(.47,.33,.62),(-.47,.33,.62)],.030,X.fer,ferme=True,res=2)]
    for x in(-.24,.24):
        for k in(-1,1): c+=penche([cyl('rw',(0,0,-.03),.13,.13,.06,X.fer,14)],(x,k*.24,.13),'X',pi/2)
    if charge: c+=[pierre((U(-.30,.30),U(-.18,.18),.56),U(.12,.17),900+i,False) for i in range(6)]+spheres([(U(-.34,.34),U(-.21,.21),.72+U(-.02,.09)) for _ in range(22)],.062,X.pepite)
    return ici(c,p,a)
def rails(a,b,e=.24):
    a,b=V((*a,0)),V((*b,0)); d=b-a; u=d.normalized(); n=V((-u.y,u.x,0)); g=math.atan2(u.y,u.x); m=round(d.length/.34)
    return [amas('trv',[(tuple(a+u*(d.length*(i+.5)/m)+V((0,0,.035))),(.065,e*1.65,.035),g+U(-.05,.05)) for i in range(m)],X.poutre,.012)]+[tube('rail',[a+n*k*e+V((0,0,.09)),b+n*k*e+V((0,0,.09))],.026,X.fer,res=2) for k in(-1,1)]
def ailes(r=2.2,a0=.42,l=.62):
    """les quatre ailes entoilées, dans le plan XZ, le vent venant de -Y"""
    O=[]
    for k in range(4):
        q=[tube('verge',[(0,0,.0),(0,0,r)],.048,X.poutre,res=2),tube('bord',[(l,-.02,r*.27),(l,-.02,r)],.026,X.boisc2,res=2)]+[tube('lat',[(-.03,-.02,r*(.27+.73*i/6)),(l,-.02,r*(.27+.73*i/6))],.022,X.boisc2,res=2) for i in range(7)]
        t=onde('toile',l-.05,r*.70,X.lin,lambda x,z:(x+l/2,-.05-.05*sin(pi*(x/(l-.05)+.5)),z+r*.985),4,14); t.data.materials.append(X.drap)
        for f in t.data.polygons:
            if f.index//4 in(1,2,9,10): f.material_index=1
        O+=penche(q+[t],(0,0,0),'Y',a0+k*pi/2)
    return O+penche([rond('moy',(0,0,0),[(.24,0),(.24,.10),(.15,.17),(.001,.24)],X.dore,20),cyl('axe',(0,0,-.55),.09,.09,.6,X.poutre,12)],(0,-.02,0),'X',pi/2)
def arc_(p,a=0,h=.95): p=V(p); return ici([tube('arcb',[(0,0,0),(.13,0,h*.18),(.17,0,h*.5),(.13,0,h*.82),(0,0,h)],lambda q:.026+.018*sin(pi*q),X.tronc,res=2),tube('cde',[(0,0,.01),(0,0,h-.01)],.011,X.lin,res=1)],p,a)
def carquois(p,n=7): return tonneau(p,.17,.42)+[o for i in range(n) for o in(lambda x,y:[tube('fl',[(p[0]+x*.5,p[1]+y*.5,p[2]+.2),(p[0]+x,p[1]+y,p[2]+.82)],.011,X.boisc2,res=1),tube('pl',[(p[0]+x*.96,p[1]+y*.96,p[2]+.70),(p[0]+x,p[1]+y,p[2]+.84)],.030,X.lin if i%2 else X.drap,res=1)])(U(-.13,.13),U(-.13,.13))]
def ble(p,h=.55,mat=None): return brins(9,.11,h*1.25,.42,mat or X.ble,.030,.35,p)
def puits(p): return ici([rond('pui',(0,0,0),[(.42,0),(.42,.42),(.46,.44),(.46,.52),(.30,.52),(.30,.20)],X.mur2,18),cyl('pue',(0,0,.22),.31,.31,.01,X.eau,18)]+[tube('pp',[(k*.40,0,.4),(k*.40,0,1.25)],.040,X.poutre,res=2) for k in(-1,1)]+[tube('trl',[(-.48,0,1.0),(.48,0,1.0)],.045,X.boisc2,res=2),tube('cdp',[(0,0,1.0),(0,0,.62)],.012,X.lin,res=1),cyl('seau',(0,0,.50),.08,.10,.14,X.boisc2,12)]+toit_pignon(-.34,.34,-.45,.45,1.22,.30,.10,.06),p,.0)
def linge(a,b,h=1.05,n=4):
    a,b=V((*a,0)),V((*b,0)); d=b-a; Z=V((0,0,h)); O=[tube('pol',[q,q+Z*1.06],.032,X.poutre,res=2) for q in(a,b)]+[tube('fil',[a+Z,a.lerp(b,.5)+Z*.95,b+Z],.010,X.lin,res=1)]
    for i in range(n): c=a.lerp(b,(i+.6)/(n+.2)); t=onde('lin',d.length/n*.72,U(.45,.62),X.drap if i%2 else X.lin,lambda x,z:(x,.04*sin(x*9+z*4),z),6,6); O+=ici([t],tuple(c+Z*.955),math.atan2(d.y,d.x))
    return O
def tas_or(p,r=.4,g=0): return [pierre((p[0]+U(-r,r)*.7,p[1]+U(-r,r)*.6,0),U(.16,.26),700+g*9+i,False) for i in range(5)]+spheres([(p[0]+U(-r,r)*.8,p[1]+U(-r,r)*.7,U(.12,.42)) for _ in range(30)],.065,X.pepite)
def pioche(p,a=0,pen=.35): return ici(penche([tube('pim',[(0,0,0),(0,0,.95)],.024,X.boisc2,res=2),tube('pif',[(-.30,0,.84),(0,0,.95),(.30,0,.84)],lambda q:.034*(1-abs(2*q-1)*.7),X.fer,res=2)],(0,0,0),'Y',pen),p,a)
def hache(p,a=0,pen=.5): return ici(penche([tube('ham',[(0,0,0),(0,0,.80)],.022,X.boisc2,res=2),boite('haf',-.02,.20,-.018,.018,.62,.82,X.fer,.008)],(0,0,0),'Y',pen),p,a)
