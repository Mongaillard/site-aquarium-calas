# icones3d.py <clé>[,<clé>…] : les pictogrammes de l'interface, en vrais objets — les mêmes bronze, bois, cuir et étoffe que nos troupes.
# Chaque fonction bâtit un objet (n'importe où, à n'importe quelle taille) ; la caméra se cale dessus. Sortie : sortie/icones/<clé>.png
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from tenues import *; from tenues import _joint as J
SORTIE=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'sortie','icones'); ICI={}
def icone(*noms,**k): return lambda f:[ICI.__setitem__(n,(f,n,k)) for n in noms] and f
def met(o,p=(0,0,0),r=(0,0,0),s=1.):
    """déplace un objet ou une liste : taille, puis angles (degrés), puis place"""
    for q in(o if isinstance(o,list) else [o]): q.matrix_world=M.Translation(V(p))@mathutils.Euler([x*pi/180 for x in r]).to_matrix().to_4x4()@(M.Diagonal((*s,1)) if isinstance(s,tuple) else M.Scale(s,4))@q.matrix_world
    return o
def lisse_(o,n=2,ep=0,dur=False):
    if ep: m=o.modifiers.new('e','SOLIDIFY'); m.thickness=ep; m.offset=0
    if n: m=o.modifiers.new('s','SUBSURF'); m.levels=m.render_levels=n
    bpy.context.view_layer.update(); return maille(o)
def taille(nom,contour,ep,b,mat,bombe=0,trous=()):
    """un contour [(x, z)] taillé dans l'épaisseur, arêtes abattues ; bombe : le milieu avance"""
    c=bpy.data.curves.new(nom,'CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=ep/2; c.bevel_depth=b; c.bevel_resolution=2
    for P in(contour,*trous):
        s=c.splines.new('POLY'); s.points.add(len(P)-1); s.use_cyclic_u=True
        for i,(x,z) in enumerate(P): s.points[i].co=(x,z,0,1)
    c.materials.append(mat); o=bpy.data.objects.new(nom,c); bpy.context.collection.objects.link(o); o.rotation_euler=(pi/2,0,0); bpy.context.view_layer.update(); o=maille(o); o.matrix_world=M.Identity(4)
    if bombe:
        bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm,faces=bm.faces)
        for _ in range(3): bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.05],cuts=1,use_grid_fill=True); bmesh.ops.triangulate(bm,faces=bm.faces)
        bm.to_mesh(o.data); bm.free(); P=np.array(contour); c0=P.mean(0); R=np.linalg.norm(P-c0,axis=1).max()
        for v in o.data.vertices: v.co.y-=bombe*max(0,1-((v.co.x-c0[0])**2+(v.co.z-c0[1])**2)/R**2)
    return o
def pierre_precieuse(nom,c,lueur=.6):
    m,t,p=nt(nom); p.inputs['Base Color'].default_value=(*c,1); p.inputs['Roughness'].default_value=.07; p.inputs['Specular IOR Level'].default_value=.9; p.inputs['Coat Weight'].default_value=1; p.inputs['Emission Color'].default_value=(*c,1); p.inputs['Emission Strength'].default_value=lueur; return m
def lueur_(nom,c,f): m,t,p=nt(nom); p.inputs['Base Color'].default_value=(*c,1); p.inputs['Emission Color'].default_value=(*c,1); p.inputs['Emission Strength'].default_value=f; return m
def feuille_metal(nom,l,w,mat,n=7):
    """une feuille de laurier : une nervure, deux ailes, le bout qui se relève ; le long de Z"""
    vs=[];fs=[]
    for i in range(n):
        u=i/(n-1); q=w*math.sin(pi*u**.8)*(1-.15*u)+.001; y=-.10*l*math.sin(pi*u)+.05*l*u*u
        vs+=[(-q,y+.22*q,u*l),(0,y,u*l),(q,y+.22*q,u*l)]
    for i in range(n-1): a=3*i; fs+=[(a,a+1,a+4,a+3),(a+1,a+2,a+5,a+4)]
    return lisse_(objet(nom,vs,fs,mat),1,.05*l)
def laurier(mat,R=.30,n=8,ouvre=26,l=.17):
    O=[]
    for s in(1,-1):
        A_=np.linspace(-90+8,90-ouvre,n+4)*pi/180; O.append(tube('tige',[(s*R*cos(a),0,R*sin(a)) for a in A_],.012,mat,res=2))
        for i,a in enumerate(np.linspace(-90+14,90-ouvre,n)*pi/180):
            for k in(-1,1): f=feuille_metal('f',l*(1-.25*i/n),.040,mat); ang=(a*180/pi+k*28); met(f,(s*R*cos(a),-.01*k,R*sin(a)),(0,s*(-ang) if s>0 else ang,0)); O.append(f)
    return O
def monnaie(X,p=(0,0,0),r=(0,0,0),R=.16,e=.034):
    O=[revolution('piece',[(.001,e*.62),(R*.60,e*.62),(R*.64,e*.80),(R*.70,e*.80),(R*.74,e*.62),(R*.86,e*.62),(R*.90,e),(R*.97,e),(R,e*.8),(R,-e*.8),(R*.97,-e),(.001,-e)],X.or_,44)]
    O.append(met(taille('couronne',[(-.055,-.035),(.055,-.035),(.075,.045),(.030,.010),(0,.060),(-.030,.010),(-.075,.045)],.010,.003,X.or_),(0,0,e*.62),(-90,0,0),R/.16)); return met(O,p,r)
def buche(X,l,r,g):
    """une bûche le long de Y : écorce crevassée, coupes claires aux anneaux"""
    q=random.Random(g); n=26; k=15; f=[q.uniform(0,6.3) for _ in range(4)]; ray=lambda a,y:r*(1+.05*math.sin(3*a+f[0])+.035*math.sin(7*a+f[1]+y*3)+.03*math.sin(13*a+f[2])+.02*math.sin(y*9+f[3]))
    vs=[(ray(2*pi*i/n,-l+2*l*j/(k-1))*cos(2*pi*i/n),-l+2*l*j/(k-1),ray(2*pi*i/n,-l+2*l*j/(k-1))*sin(2*pi*i/n)) for j in range(k) for i in range(n)]; O=[objet('ec',vs,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(k-1) for i in range(n)],X.ecorce_)]
    for s in(-1,1):
        m=12; vs=[(ray(2*pi*i/n,s*l)*(.99*u/m)*cos(2*pi*i/n),s*(l+.006*(1-(u/m)**6)),ray(2*pi*i/n,s*l)*(.99*u/m)*sin(2*pi*i/n)) for u in range(1,m+1) for i in range(n)]
        o=objet('coupe',vs,[tuple(range(n))]+[((u)*n+i,(u)*n+(i+1)%n,(u+1)*n+(i+1)%n,(u+1)*n+i) for u in range(m-1) for i in range(n)],X.anneaux,False); a=o.data.attributes.new('anneau','FLOAT','POINT'); a.data.foreach_set('value',np.repeat(np.arange(1,m+1)/m,n).astype('f4')); O.append(o)
    return O
def matieres():
    X=matieres_armes(matieres_tenues()); m,t,p=nt('anneaux'); a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='anneau'; s=t.nodes.new('ShaderNodeMath'); s.operation='SINE'; q=t.nodes.new('ShaderNodeMath'); q.operation='MULTIPLY'; L(t,a.outputs['Fac'],q.inputs[0]); q.inputs[1].default_value=36; L(t,q.outputs[0],s.inputs[0])
    k=mixc(t,plage(t,s.outputs[0],-1,1,0,.62),(.80,.50,.22),(.42,.20,.068)); k=mixc(t,plage(t,a.outputs['Fac'],.0,.16,.6,0),k,(.26,.11,.035)); k=mixc(t,plage(t,a.outputs['Fac'],.86,.96,0,.85),k,(.20,.090,.035)); L(t,k,p.inputs['Base Color']); p.inputs['Roughness'].default_value=.7; X.anneaux=m
    m,t,p=nt('ecorce_'); n=bruitr(t,26,5,(1,.22,1),.7); k=ramp(t,n,[(.30,(.030,.015,.008)),(.50,(.110,.052,.024)),(.74,(.24,.135,.066))]); L(t,k,p.inputs['Base Color']); p.inputs['Roughness'].default_value=.9; relief(t,p,(n,1.,.030)); X.ecorce_=m
    m,t,p=nt('roti'); n=bruitr(t,9,5,rug=.65); k=ramp(t,n,[(.28,(.16,.032,.010)),(.50,(.40,.105,.026)),(.72,(.62,.24,.065))]); k=mixc(t,plage(t,bruitr(t,30,4,rug=.7),.56,.72,0,.5),k,(.11,.024,.009)); L(t,k,p.inputs['Base Color']); L(t,plage(t,n,.3,.7,.40,.22),p.inputs['Roughness']); p.inputs['Coat Weight'].default_value=.35; p.inputs['Subsurface Weight'].default_value=.10; relief(t,p,(bruitr(t,24,4),.5,.010)); X.roti=m
    m,t,p=nt('os_'); n=bruitr(t,14,4); L(t,ramp(t,n,[(.3,(.52,.40,.25)),(.55,(.82,.72,.54)),(.8,(.93,.87,.72))]),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.45; relief(t,p,(n,.3,.006)); X.os=m
    X.or_=metal_('or_ic',(1.0,.50,.085),.26,.30,patine=(.26,.085,.012)); X.argent=metal_('argent',(.80,.80,.78),.22,.22); X.bronze=metal_('bronze',(.72,.30,.075),.30,.35,patine=(.16,.050,.012)); X.bleu_=cuir_('laque',(.020,.13,.62),.30,.30,.2); X.rouge_=etoffe('rouge_',(.46,.025,.018),1.); X.blanc=etoffe('blanc',(.80,.76,.66),1.); X.parch=etoffe('parch',(.74,.58,.34),.4); X.olive=m_uni('olive',(.14,.20,.055),.55,0,.4); X.pierre=m_uni('pierre_',(.46,.42,.35),.9,0,.35,14); X.sable=m_uni('sable_',(.80,.50,.16),.9,0,.3,60); X.rouge_c=cuir_('rouge_c',(.40,.016,.012),.30,.30,.2); X.noir=m_uni('noir_',(.010,.008,.006),.8)
    X.saphir=pierre_precieuse('saphir',(.004,.17,.85),.22); X.rubis=pierre_precieuse('rubis',(.62,.004,.008),.16); X.emeraude=pierre_precieuse('emeraude',(.02,.48,.14),.4); X.eclair=lueur_('eclair',(.05,.36,1.),1.5); X.cire=pierre_precieuse('cire',(.42,.014,.010),.05); X.cire.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.35; return X
# ---- ce qui se compte
@icone('food',az=-18,el=12)
def _(X):
    n,m=34,22; R=random.Random(4); prof=[(.03,-.02),(.10,.0),(.150,.05),(.178,.12),(.180,.20),(.160,.28),(.122,.35),(.080,.41),(.050,.455),(.040,.48)]; u=np.linspace(0,1,m); rr=np.interp(u,np.linspace(0,1,len(prof)),[p[0] for p in prof]); zz=np.interp(u,np.linspace(0,1,len(prof)),[p[1] for p in prof])
    vs=[(r*cos(2*pi*i/n)*(1.10+.10*math.sin(2*pi*i/n+1)),r*sin(2*pi*i/n)*.92,z+.012*math.sin(3*2*pi*i/n+z*20)) for r,z in zip(rr,zz) for i in range(n)]
    v=lisse_(objet('viande',vs,[tuple(range(n))[::-1]]+[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(m-1) for i in range(n)],X.roti),1)
    O=[v,tube('os',[(0,0,.40),(0,0,.56),(.006,0,.66)],lambda q:.030-.006*q,X.os,res=4),boule_('b1',(-.026,0,.675),.036,X.os,(1,.9,1),3),boule_('b2',(.034,0,.680),.036,X.os,(1,.9,1),3)]+[tube('ficelle',[(1.10*np.interp(z,zz,rr)*1.02*cos(a),.93*np.interp(z,zz,rr)*1.02*sin(a),z+.016*math.sin(a)) for a in np.linspace(0,2*pi,25)[:-1]],.0055,X.corde,ferme=True,res=2) for z in(.12,.21,.30)]
    return met([J('gigot',O)],(0,0,0),(0,52,0))
@icone('wood',az=-34,el=20)
def _(X): return [J('b%d'%i,met(buche(X,.34,.105*k,i),(x,y,z),(0,a,b))) for i,(x,y,z,a,b,k) in enumerate([(-.115,0,.10,0,4,1),(.112,.03,.10,40,-3,1.02),(0,-.02,.282,90,7,.96)])]
@icone('gold',az=0,el=34)
def _(X):
    R=random.Random(2); O=[]
    for x,y,n in((-.17,.06,3),(.17,.08,4),(0,.10,6)):
        for i in range(n): O.append(J('m',monnaie(X,(x+R.uniform(-.012,.012),y+R.uniform(-.012,.012),.034+i*.068),(0,0,R.uniform(0,360)))))
    return O+[J('m',monnaie(X,(-.05,-.19,.05),(16,-10,10))),J('m',monnaie(X,(.20,-.16,.042),(8,8,40))),J('m',monnaie(X,(-.26,-.13,.045),(10,14,-30))),J('m',monnaie(X,(.03,-.075,.185),(64,0,14)))]
def casque(X,front=-22):
    """un casque à cimier : timbre, nasal, garde-joues, brosse au bleu du camp"""
    vs=[];fs=[];n,m=48,20
    for j in range(m):
        for i in range(n):
            a=2*pi*i/n; u=j/(m-1); av=max(0,-math.sin(a)); z=.24-.62*u; r=.205*math.sqrt(max(0,1-(max(0,z+.0)/.24)**2)) if z>0 else .205*(1+.05*u); r=max(r,.002); vs.append((r*cos(a)*.88,r*sin(a)*1.08,z))
    def garde(i,j):
        a=2*pi*(i+.5)/n; u=(j+.5)/(m-1); z=.24-.62*u; c=cos(a); dv=-sin(a)
        if dv>.0:
            if z<.015 and z>-.075 and .10<abs(c)<.80: return False
            if z<=-.075 and abs(c)<.30: return False
        return z>(-.17 if dv<.2 else -.28 if dv<.55 else -.32+.10*max(0,.5-abs(c)))
    fs=[(j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n) for j in range(m-1) for i in range(n) if garde(i,j)]
    c=lisse_(objet('timbre',vs,fs,X.bronze),2,.020); O=[c,tube('sourcil',[(.215*cos(a)*.88,.215*sin(a)*1.10,.030+.020*abs(cos(a))) for a in np.linspace(-pi*.98,-.02*pi,21)],.011,X.or_,res=2),tube('nasal',[(0,-.232,.05),(0,-.245,-.03),(0,-.240,-.10)],lambda u:.016-.004*u,X.or_,res=2)]
    b=[]; 
    for k in range(520):
        a=front+(202-front)*((k*.61803)%1); q=a*pi/180; x=((k*.7548)%1-.5)*.050; l=.135*(.92+.16*((k*.5698)%1)); p=V((x,-cos(q)*.225,.03+sin(q)*.225)); d=V((x*.6,-cos(q),sin(q))); b.append([p,p+d*l*.6,p+d*l])
    O.append(J('brosse',[tube('poil',[tuple(v) for v in s],.0085,X.crin_,res=1) for s in b[:260]]+[tube('socle',[(0,-cos(q)*.224,.03+sin(q)*.224) for q in np.linspace(front,202,24)*pi/180],.024,X.or_,res=2)])); return O
@icone('population',az=34,el=8)
def _(X): X.crin_=etoffe('crin_',(.016,.12,.60),1.); return casque(X)
def etoile_(X,mat,R=.30,r=.125,e=.10,n=5):
    vs=[(0,-e,0),(0,e*.6,0)]+[((R if i%2==0 else r)*math.sin(pi*i/n),0,(R if i%2==0 else r)*cos(pi*i/n)) for i in range(2*n)]; fs=[(0,2+i,2+(i+1)%(2*n)) for i in range(2*n)]+[(1,2+(i+1)%(2*n),2+i) for i in range(2*n)]; return objet('etoile',vs,fs,mat,False)
@icone('etoile',az=8,el=6)
def _(X): o=etoile_(X,X.or_); b=o.modifiers.new('b','BEVEL'); b.width=.008; b.segments=2; return [J('e',[maille(o)])]
@icone('score',az=0,el=4)
def _(X): O=laurier(X.or_,.30,8,28,.17); return [J('l',O),J('e',[met(etoile_(X,X.or_,.17,.072,.06),(0,0,.0))]),J('n',[tube('noeud',[(-.05,-.02,-.30),(.05,-.02,-.30)],.030,X.rouge_,res=2)])]
@icone('pointsDeVie',az=6,el=6)
def _(X):
    P=[(.016*16*math.sin(t)**3*1.0,.016*(13*cos(t)-5*cos(2*t)-2*cos(3*t)-cos(4*t))) for t in np.linspace(0,2*pi,41)[:-1]+pi/40]; return [J('c',[taille('coeur',P,.05,.020,X.rubis,.11),taille('bord',[(x*1.16,z*1.16+.004) for x,z in P],.05,.010,X.or_)])]
# ---- les ordres
@icone('chantier',az=-12,el=8)
def _(X): return met([J('marteau',[tube('manche',[(0,0,-.10),(0,0,.20),(0,0,.52)],lambda u:.027-.004*u+.006*(u<.08),X.bois,res=4),boite('masse',-.150,.150,-.062,.062,.40,.525,X.fer,.018),boite('oeil',-.045,.045,-.070,.070,.392,.533,X.fer,.010),tube('f',[(.031*cos(a),.031*sin(a),.345) for a in np.linspace(0,2*pi,17)[:-1]],.007,X.or_,ferme=True,res=2)])],r=(0,38,0))
def _pioche(X): return J('pioche',[tube('m',[(0,0,-.12),(0,0,.62)],.024,X.bois,res=4),tube('fer',[(-.30,0,.47),(-.18,0,.565),(-.05,0,.60),(.05,0,.60),(.18,0,.565),(.30,0,.47)],lambda u:.040*(1-.82*abs(2*u-1)**1.6),X.fer,res=4),boite('oeil',-.046,.046,-.044,.044,.54,.655,X.fer,.010)])
def _hache(X): return J('hache',[tube('m',[(.012,0,-.12),(-.006,0,.2),(0,0,.66)],.024,X.bois,res=4),lame('fer',[(-.055,.50),(.03,.505),(.10,.47),(.185,.38),(.225,.50),(.225,.60),(.185,.70),(.10,.625),(.03,.60),(-.055,.605)],.062,X.fer,.10)])
@icone('ouvriers',az=0,el=6)
def _(X): return [met(_pioche(X),(-.10,.03,0),(0,34,0)),met(_hache(X),(.10,-.04,0),(0,-34,0))]
@icone('idle',az=10,el=6)
def _(X):
    a=np.linspace(-118,118,30)*pi/180; b=np.linspace(98,-98,26)*pi/180; P=[(-.30*cos(t),.30*sin(t)) for t in a]+[(.075-.235*cos(t),.262*sin(t)) for t in b]
    return [J('lune',[taille('lune',P,.045,.030,X.argent)]),J('e',[met(etoile_(X,X.or_,.095,.040,.035),(.115,-.02,.075))]),J('e2',[met(etoile_(X,X.or_,.062,.026,.025),(.020,-.02,-.105))])]
def _epee(X):   # l'épée de nos troupes, plus trapue : elle se lit à vingt points
    return J('epee',[objet('lame',*(lambda zs,ws,sec:([(a*.052*q,b*.018*(.4+.6*q),z) for z,q in zip(zs,ws) for a,b in sec],[(i*8+j,i*8+(j+1)%8,(i+1)*8+(j+1)%8,(i+1)*8+j) for i in range(len(zs)-1) for j in range(8)]))([.05,.12,.40,.55,.64,.70,.745],[1,1,.94,.86,.62,.32,.02],[(1,0),(.35,1),(0,.6),(-.35,1),(-1,0),(-.35,-1),(0,-.6),(.35,-1)]),X.lame,False),tube('garde',[(-.155,0,.082),(-.08,0,.052),(.08,0,.052),(.155,0,.082)],lambda u:.021+.008*abs(2*u-1),X.or_,res=4),tube('fusee',[(0,0,-.115),(0,0,.045)],lambda u:.0225+.003*math.sin(u*34),X.cuir,res=4),boule_('pommeau',(0,0,-.145),.042,X.or_,(1,.75,.9),3)])
@icone('attaquer',az=0,el=6)
def _(X): return [met(_epee(X),r=(0,40,0))]
@icone('aggressive',az=0,el=6)
def _(X): return [met(_epee(X),(-.20,.03,-.17),(0,38,0)),met(_epee(X),(.20,-.03,-.17),(0,-38,0))]
@icone('defensive',az=14,el=4)
def _(X): return [met(bouclier_(X),r=(90,0,0))]
@icone('standGround',az=16,el=6)
def _(X):
    n,m=17,25; f=lambda u,v:(.215*u*(1-.10*max(0,-v)**2),-.075*(1-u*u)+0,.36*v); vs=[f(-1+2*i/(n-1),-1+2*j/(m-1)) for j in range(m) for i in range(n)]; F=[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(m-1) for i in range(n-1)]; bord=[f(u,-1) for u in np.linspace(-1,1,9)]+[f(1,v) for v in np.linspace(-1,1,13)[1:]]+[f(u,1) for u in np.linspace(1,-1,9)[1:]]+[f(-1,v) for v in np.linspace(1,-1,13)[1:-1]]
    O=[lisse_(objet('pavois',vs,F,X.bleu_),1,.026),tube('cercle',bord,.018,X.or_,ferme=True,res=3),tube('epine',[(0,-.090,z) for z in(-.33,0,.33)],.013,X.or_,res=2),boule_('umbo',(0,-.090,0),.058,X.or_,(1,.6,1),3)]+[tube('v',[(s*.03,-.088,.05*k),(s*.12,-.070,.05*k+.13*k),(s*.17,-.048,.27*k)],.009,X.or_,res=2) for s in(-1,1) for k in(-1,1)]+[boule_('clou',(s*.175,-.040,z),.013,X.or_,n=2) for s in(-1,1) for z in(-.31,-.10,.10,.31)]
    return [J('p',O)]
@icone('passive',az=0,el=10)
def _(X):
    P=[(-.26,0,-.20),(-.10,0,-.10),(.06,0,.04),(.20,0,.22)]; O=[tube('branche',P,lambda u:.014-.008*u,X.bois,res=2)]; R=random.Random(5)
    for i,u in enumerate(np.linspace(.12,1,9)):
        p=np.array([np.interp(u,np.linspace(0,1,4),[q[k] for q in P]) for k in range(3)])
        for s in((1,-1) if u<1 else (0,)): O.append(met(feuille_metal('f',.17*(1-.25*abs(u-.5)),.034,X.olive),tuple(p+[0,-.01*s,0]),(R.uniform(-12,12),46+s*44+R.uniform(-8,8),0)))
    O+=[boule_('o',(x,-.03,z),.026,X.noir if k else X.olive,(1,1,1.25),3) for x,z,k in((-.05,-.13,0),(.12,.03,0),(-.15,-.06,0))]; return [J('rameau',O)]
@icone('ralliement',az=0,el=6)
def _(X):
    n,m=18,9; vs=[]; 
    for i in range(n):
        u=i/(n-1); h=.200*(1-u*.50); vs+=[(.015+.56*u,-.045*math.sin(u*7.5)*u**.5,.38+h*(1-2*j/(m-1))-.04*u) for j in range(m)]
    F=[(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j) for i in range(n-1) for j in range(m-1) if not(i>12 and abs(j+.5-(m-1)/2)<(i-12)*.55)]; o=lisse_(objet('toile',vs,F,X.bleu),1,.010)
    return [met([J('mat',[tube('mat',[(0,0,-.30),(0,0,.60)],.022,X.bois,res=4),revolution('fer',[(.026,.59),(.036,.605),(.022,.63),(.040,.665),(.001,.76)],X.or_,16)]),J('toile',[o]+[tube('b',[(x,-.045*math.sin((x-.015)/.56*7.5)*max(0,(x-.015)/.56)**.5-.004,.38+s*.200*(1-(x-.015)/.56*.50)-.04*(x-.015)/.56) for x in np.linspace(.02,.40,12)],.0075,X.or_,res=2) for s in(1,-1)])],r=(0,6,0))]
@icone('cloche',az=12,el=2)
def _(X): return [J('cloche',[revolution('robe',[(.001,.235),(.05,.232),(.085,.205),(.105,.14),(.118,.05),(.140,-.05),(.180,-.125),(.215,-.155),(.212,-.175),(.185,-.170),(.12,-.05),(.09,.10)],X.bronze,48),revolution('f1',[(.110,.115),(.119,.105),(.115,.095)],X.or_),revolution('f2',[(.150,-.070),(.163,-.082),(.163,-.092)],X.or_),boule_('battant',(.02,-.02,-.185),.042,X.fer,n=3),tube('anse',[(-.035,0,.225),(-.030,0,.275),(.030,0,.275),(.035,0,.225)],.013,X.bronze,res=3),tube('joug',[(-.20,0,.300),(0,0,.320),(.20,0,.300)],.036,X.bois,res=4)]+[tube('c',[(s*.20+.040*0,.040*cos(a),.300+.040*sin(a)) for a in np.linspace(0,2*pi,13)[:-1]],.009,X.or_,ferme=True,res=2) for s in(-1,1)])]
@icone('chrono',az=14,el=8)
def _(X):
    v,t,p=nt('verre'); g=t.nodes.new('ShaderNodeBsdfGlossy'); g.inputs[1].default_value=.05; tr=t.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(.80,.90,.92,1); fr=t.nodes.new('ShaderNodeFresnel'); fr.inputs[0].default_value=1.7; mx=t.nodes.new('ShaderNodeMixShader'); L(t,fr.outputs[0],mx.inputs[0]); L(t,tr.outputs[0],mx.inputs[1]); L(t,g.outputs[0],mx.inputs[2]); L(t,mx.outputs[0],[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0].inputs[0])
    b=[(.140,-.26),(.148,-.19),(.125,-.10),(.060,-.035),(.016,0),(.060,.035),(.125,.10),(.148,.19),(.140,.26)]; O=[boite('s%d'%s,-.20,.20,-.20,.20,s*.30-.028,s*.30+.028,X.bois,.014) for s in(-1,1)]+[tube('c',[(x,y,-.28),(x,y,0),(x,y,.28)],lambda u:.017+.008*(abs(u-.5)<.1),X.or_,res=3) for x,y in((-.165,-.165),(.165,-.165),(-.165,.165),(.165,.165))]
    return [J('cadre',O),J('sable',[revolution('bas',[(.128,-.265),(.134,-.20),(.10,-.150),(.001,-.085)],X.sable),revolution('haut',[(.012,.004),(.056,.040),(.100,.088),(.001,.070)],X.sable),tube('filet',[(0,0,0),(0,0,-.09)],.006,X.sable,res=1)]),J('v',[revolution('verre',b,v)])]
@icone('detruire',az=0,el=4)
def _(X):   # la masse d'armes
    O=[tube('m',[(0,0,-.34),(0,0,.20)],.025,X.bois,res=4),boule_('t',(0,0,.30),.115,X.fer,n=3),revolution('col',[(.030,.13),(.048,.15),(.044,.19),(.052,.21)],X.or_)]+[revolution('b',[(.030,z),(.036,z+.012),(.030,z+.024)],X.or_) for z in(-.35,-.13)]
    for a,e in [(k*60,0) for k in range(6)]+[(k*60+30,45) for k in range(6)]+[(k*60+30,-45) for k in range(6)]+[(0,90)]:
        d=V((cos(a*pi/180)*cos(e*pi/180),sin(a*pi/180)*cos(e*pi/180),sin(e*pi/180))); O.append(tube('p',[tuple(V((0,0,.30))+d*.10),tuple(V((0,0,.30))+d*.185)],lambda u:.028*(1-u)+.001,X.lame,res=3))
    return [met(J('masse',O),r=(0,40,0))]
def _porte(X,ouvre):
    c=lambda r,z0,n=15:[(r*cos(a),z0+r*sin(a)) for a in np.linspace(0,pi,n)]; ex=[(.30,-.36)]+c(.30,.06)+[(-.30,-.36)]; inn=[(.19,-.36)]+c(.19,.06)+[(-.19,-.36)]; O=[taille('mur',ex+inn[::-1],.14,.012,X.pierre)]
    for i in range(9): a=(10+20*i)*pi/180; O.append(met(boite('v',-.062,.062,-.085,.085,-.045,.045,X.pierre,.012),(.245*cos(a),-.02,.06+.245*sin(a)),(0,-a*180/pi,0)))
    O+=[boite('j',s*.245-.062,s*.245+.062,-.105,.065,-.36+k*.105,-.265+k*.105,X.pierre,.012) for s in(-1,1) for k in range(4)]; v=[]
    for i in range(6):
        x=-.16+.064*i; h=.06+math.sqrt(max(0,.19**2-x*x)); v.append(boite('ais',x-.031,x+.031,-.018,.018,-.355,h-.012,X.bois,.006))
    v+=[boite('pent',-.185,.185,-.030,.024,z-.018,z+.018,X.fer,.005) for z in(-.24,.02)]+[boule_('clou',(x,-.032,z),.011,X.fer,n=2) for x in np.linspace(-.15,.15,5) for z in(-.24,.02)]+[tube('anneau',[(.115+.030*cos(a),-.036,-.12+.030*sin(a)) for a in np.linspace(0,2*pi,13)[:-1]],.007,X.or_,ferme=True,res=2)]
    v=J('vantail',v); 
    if ouvre: met(v,(.19,0,0)); met(v,r=(0,0,66)); met(v,(-.19,-.03,0))
    return [J('arche',O),v]+[J('nuit',[boite('nuit',-.24,.24,.05,.06,-.36,.24,X.lueur if ouvre else X.noir,0)])]
@icone('garrison',az=-8,el=8)
def _(X): return _porte(X,False)
@icone('sortir',az=12,el=8)
def _(X): X.lueur=lueur_('jour',(1.,.62,.22),1.6); return _porte(X,True)
# ---- la progression
@icone('ligue',az=10,el=4)
def _(X):
    P=[(-.25,.28),(-.13,.262),(0,.30),(.13,.262),(.25,.28)]; b=[(.25,.05),(.225,-.09),(.15,-.22),(0,-.33)]; C=P+b+[(-x,z) for x,z in b[:-1]][::-1]; s=lambda k:[(x*k,z*k) for x,z in C]
    return [J('ecu',[taille('dos',s(1.),.05,.016,X.or_,.05),met(taille('champ',s(.80),.05,.008,X.bleu_,.05),(0,-.030,.002)),met(J('c',[taille('cour',[(-.115,-.070),(.115,-.070),(.150,.085),(.066,.022),(0,.120),(-.066,.022),(-.150,.085)],.022,.008,X.or_)]+[boule_('p',(x,0,z),.018,X.or_,n=2) for x,z in((-.150,.10),(0,.138),(.150,.10))]),(0,-.115,.02))])]
def _cadenas(X,ouvert): return [J('cad',[boite('corps',-.17,.17,-.070,.070,-.26,.045,X.bronze,.030),boite('b1',-.180,.180,-.080,.080,-.02,.020,X.or_,.008),boite('b2',-.180,.180,-.080,.080,-.245,-.205,X.or_,.008),tube('anse',[(-.105,0,.0),(-.105,0,.15)]+[(-.105*cos(a),0,.15+.105*sin(a)) for a in np.linspace(0,pi,13)[1:-1]]+[(.105,0,.15),(.105,0,.115 if ouvert else 0)],.030,X.fer,res=4),revolution('t',[(.001,0)],X.noir) if 0 else met(J('trou',[cyl('t',(0,0,-.004),.030,.030,.012,X.noir),boite('t2',-.013,.013,-.085,0,-.004,.008,X.noir,0)]),(0,-.074,-.095),(90,0,0)),met(revolution('ros',[(.034,.0),(.040,.012),(.052,.012),(.058,0)],X.or_,28),(0,-.070,-.095),(90,0,0))]+[boule_('r',(sx*.145,-.072,z),.014,X.or_,n=2) for sx in(-1,1) for z in(-.055,-.17)])]
@icone('cadenas',az=16,el=6)
def _(X): return _cadenas(X,False)
@icone('cadenasOuvert',az=16,el=6)
def _(X):
    O=_cadenas(X,True); return O
def coffre(X,ouvert=0.,bois=None,metal_1=None,gemme=None,riche=False):
    b,o_=bois or X.bois,metal_1 or X.or_; l,p,h=.30,.19,.20; O=[]
    for i in range(4): O.append(boite('ais',-l,l,-p,-p+.03,i*h/4+.002,(i+1)*h/4-.002,b,.006))
    O+=[boite('dos',-l,l,p-.03,p,0,h,b,.006)]+[boite('cote',s*l-.015,s*l+.015,-p,p,0,h,b,.006) for s in(-1,1)]+[boite('fond',-l,l,-p,p,0,.03,b,.006)]
    O+=[boite('eq',s*l-.035,s*l+.035,-p-.012,p+.012,z,z+.030,o_,.006) for s in(-.985,.985) for z in(-.006,h-.026)]+[boite('m',s*l-.024,s*l+.024,-p-.014,-p+.01,0,h,o_,.006) for s in(-.985,.985)]+[boite('band',x-.022,x+.022,-p-.012,-p+.01,0,h,o_,.006) for x in(-.13,.13)]+[boite('bas',-l-.02,l+.02,-p-.014,p+.014,-.012,.022,o_,.006)]
    O+=[boule_('clou',(x,-p-.016,z),.0095,o_,n=2) for x in(-.13,.13,-l*.985,l*.985) for z in(.045,.10,.155)]
    # le couvercle bombé, charnière au dos
    C=[]; n=9; r=p
    for i in range(n): a0,a1=pi*i/n+.012,pi*(i+1)/n-.012; q=[(-r*cos(a)*k,r*.80*sin(a)*k) for a,k in((a0,1),(a1,1),(a1,.84),(a0,.84))]; C.append(objet('douve',[(x,y,z) for x in(-l,l) for y,z in q],[(0,1,2,3)[::-1],(4,5,6,7)]+[(i_,(i_+1)%4,(i_+1)%4+4,i_+4) for i_ in range(4)],b,False))
    for x,w in((-.13,.022),(.13,.022),(-l*.985,.034),(l*.985,.034)): A_=np.linspace(0,pi,17); vs=[(x+s*w,-(r+k)*cos(a),(r*.80+k)*sin(a)) for a in A_ for s,k in((-1,-.02),(-1,.012),(1,.012),(1,-.02))]; C.append(objet('cerce',vs,[(i_*4+j,i_*4+(j+1)%4,(i_+1)*4+(j+1)%4,(i_+1)*4+j) for i_ in range(16) for j in range(4)]+[(0,1,2,3),(64,65,66,67)[::-1]],o_,False)); C+=[boule_('clou',(x,-(r+.012)*cos(a),(r*.80+.012)*sin(a)),.0095,o_,n=2) for a in(.35,.75,1.15,1.57)]
    for s in(-1,1): A_=np.linspace(0,pi,17); C.append(objet('joue',[(s*l*.985,-r*.93*cos(a),r*.80*.93*sin(a)) for a in A_],[tuple(range(17))],b,False))
    C+=[boite('lev',-l-.02,l+.02,-p-.014,-p+.012,-.004,.026,o_,.006)]
    serr=[boite('plaque',-.052,.052,-p-.026,-p,-.075,.045,o_,.010),met(cyl('t',(0,0,0),.013,.013,.006,X.noir),(0,-p-.026,-.018),(90,0,0)),boite('t2',-.006,.006,-p-.032,-p-.02,-.05,-.018,X.noir,0)]
    if gemme: serr.append(met(boule_('g',(0,0,0),.026,gemme,(1,.6,1),2),(0,-p-.030,.018)))
    C=J('couvercle',C+serr); 
    if riche: C=J('c2',[C]+[met(boule_('g',(0,0,0),.022,gemme,(1,.7,1),2),(x,-(r+.014)*cos(1.),(r*.80+.014)*sin(1.))) for x in(-.215,0,.215)])
    met(C,(0,-p,0)); met(C,r=(-ouvert,0,0)); met(C,(0,p,h)); return [J('caisse',O),C]
@icone('coffre',az=-26,el=18)
def _(X): return coffre(X)
@icone('eclat',az=20,el=10)
def _(X):
    n=6; R=.16; vs=[(0,0,.36),(0,0,-.36)]+[(R*q*cos(2*pi*i/n+.2),R*q*sin(2*pi*i/n+.2),z) for q,z in((1,.13),(1.06,-.06)) for i in range(n)]; fs=[(0,2+i,2+(i+1)%n) for i in range(n)]+[(2+i,2+n+i,2+n+(i+1)%n,2+(i+1)%n) for i in range(n)]+[(1,2+n+(i+1)%n,2+n+i) for i in range(n)]
    g=lambda s,p,r:met(objet('g',[tuple(np.array(v)*s) for v in vs],fs,X.saphir,False),p,r); return [J('c',[g(1,(0,0,0),(0,12,0)),g(.52,(.20,-.05,-.17),(0,30,0)),g(.42,(-.19,-.05,-.20),(0,-24,10))])]
@icone('couronne',az=12,el=16)
def _(X):
    n=96; R=.25; f=lambda a:.10+.135*max(0,cos(a*8/2*1.0))**1.3 ; vs=[]; 
    for i in range(n):
        a=2*pi*i/n; k=(a*8/(2*pi))%1; h=.075+.165*(1-abs(2*k-1))**1.5; vs+=[(R*q*cos(a),R*q*sin(a),z) for q,z in((1,-.10),(1.0,.0),(1.06,h))]
    o=lisse_(objet('bandeau',vs,[(3*i+j,3*((i+1)%n)+j,3*((i+1)%n)+j+1,3*i+j+1) for i in range(n) for j in(0,1)],X.or_),1,.020); O=[o]+[tube('c',[(R*1.015*cos(a),R*1.015*sin(a),z) for a in np.linspace(0,2*pi,49)[:-1]],.015,X.or_,ferme=True,res=3) for z in(-.10,-.005)]
    for i in range(8): a=2*pi*(i+.5)/8; O.append(boule_('p',(R*1.075*cos(a),R*1.075*sin(a),.258),.026,X.or_,n=3)); O.append(met(boule_('g',(0,0,0),.030,(X.rubis,X.saphir)[i%2],(1,.6,1),2),(R*1.02*cos(a),R*1.02*sin(a),-.052),(0,0,a*180/pi+90))); 
    return [J('couronne',O),J('t',[revolution('toque',[(R*.95,-.08),(R*.93,.05),(R*.70,.12),(R*.35,.15),(.001,.15)],X.rouge_)])]
@icone('album',az=22,el=14)
def _(X):
    O=[boite('plat',-.21,.21,y-.012,y+.012,-.28,.28,X.cuir_livre,.008) for y in(-.062,.062)]+[tube('dos',[(-.205,0,-.27),(-.205,0,.27)],.066,X.cuir_livre,res=5),boite('pages',-.19,.195,-.050,.050,-.262,.262,X.parch,.004)]+[tube('nerf',[(-.205+.070*cos(a),.070*sin(a),z) for a in np.linspace(pi*.5,pi*1.5,9)],.009,X.or_,res=2) for z in(-.18,0,.18)]
    for sx in(1,-1):
        for sz in(1,-1): O.append(met(taille('coin',[(0,0),(-.085*sx,0),(0,-.085*sz)],.010,.004,X.or_),(.212*sx if sx>0 else -.200,-.078,.282*sz)))
    O+=[met(revolution('med',[(.001,.022),(.050,.020),(.066,.010),(.074,.012),(.082,0)],X.or_,32),(.005,-.074,0),(90,0,0)),met(boule_('g',(0,0,0),.034,X.saphir,(1,.6,1),2),(.005,-.095,0)),boite('fermoir',.13,.225,-.082,.075,-.022,.022,X.or_,.006)]; return [J('livre',O)]
@icone('saison',az=8,el=6)
def _(X):   # le parchemin scellé
    n,m=22,9; vs=[((-.185+.37*i/(m-1)),-.02*math.sin(pi*j/(n-1))-.012*math.sin(i),-.26+.52*j/(n-1)) for j in range(n) for i in range(m)]; O=[lisse_(objet('feuille',vs,[(j*m+i,j*m+i+1,(j+1)*m+i+1,(j+1)*m+i) for j in range(n-1) for i in range(m-1)],X.parch),1,.008)]
    for z,s in((.275,1),(-.275,-1)): O+=[tube('roul',[(-.185,-.004,z),(.185,-.004,z)],.040,X.parch,res=5),tube('baton',[(-.25,-.004,z),(.25,-.004,z)],.018,X.bois,res=3)]+[boule_('b',(k*.255,-.004,z),.030,X.or_,n=3) for k in(-1,1)]
    O+=[tube('ligne',[(-.135,-.036,z),(-.03,-.040,z),(.135-.05*(k%2),-.036,z)],.0055,X.encre,res=1) for k,z in enumerate((.17,.12,.07,.02))]; O+=[met(boite('ruban',-.022,.022,-.004,.004,-.15,.02,X.rouge_,.002),(x,-.044,-.12),(0,a,0)) for x,a in((-.02,14),(.03,-12))]+[met(revolution('sceau',[(.001,.020),(.042,.020),(.048,.030),(.064,.026),(.074,0)],X.cire,26),(0,-.050,-.10),(90,0,0)),met(etoile_(X,X.cire,.036,.016,.012),(0,-.074,-.10))]; return [J('p',O)]
# ---- les techniques
@icone('wheelbarrow',az=-32,el=16)
def _(X):
    O=[tube('br',[(s*.10,-.42,.17),(s*.12,-.05,.10),(s*.055,.33,.085)],.017,X.bois,res=3) for s in(-1,1)]+[tube('pied',[(s*.12,-.13,.12),(s*.13,-.15,-.06)],.015,X.bois,res=2) for s in(-1,1)]
    f=[(-.13,-.18,.115),(.13,-.18,.115),(.10,.17,.10),(-.10,.17,.10)]; h=[(-.20,-.23,.31),(.20,-.23,.31),(.17,.25,.30),(-.17,.25,.30)]; O+=[lisse_(objet('caisse',f+h,[(3,2,1,0)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],X.bois,False),0,.022)]+[tube('b',h,.012,X.or_,ferme=True,res=2)]
    O+=[tube('jante',[(0,.33+.125*cos(a),.075+.125*sin(a)) for a in np.linspace(0,2*pi,29)[:-1]],.020,X.bois,ferme=True,res=3),tube('cercl',[(0,.33+.143*cos(a),.075+.143*sin(a)) for a in np.linspace(0,2*pi,29)[:-1]],.009,X.fer,ferme=True,res=2),boule_('moyeu',(0,.33,.075),.034,X.or_,n=2)]+[tube('r',[(0,.33,.075),(0,.33+.12*cos(a),.075+.12*sin(a))],.010,X.bois,res=1) for a in np.linspace(0,2*pi,9)[:-1]]
    R=random.Random(3); O+=[boule_('ble',(R.uniform(-.13,.13),R.uniform(-.16,.18),.27+R.uniform(0,.08)),R.uniform(.045,.065),X.pierre,(1.2,1,.8),1) for _ in range(16)]; return [J('brouette',O)]
@icone('forging',az=-22,el=12)
def _(X):   # l'enclume, l'épée dessus
    P=[(-.36,.12),(-.20,.175),(.24,.175),(.24,.06),(.10,.045),(.075,-.06),(.16,-.13),(.16,-.175),(-.14,-.175),(-.14,-.13),(-.055,-.06),(-.075,.035),(-.20,.055)]; e=J('enclume',[taille('e',P,.13,.022,X.fer)]); b=J('billot',[revolution('b',[(.001,-.18),(.20,-.18),(.21,-.20),(.215,-.40),(.001,-.40)],X.ecorce_)]); ep=met(_epee(X),(.32,-.02,.215),(90,-84,0),.86); return [e,b,ep]
@icone('fletching',az=0,el=6)
def _(X):
    O=[]
    for k,a in((-1,-32),(0,0),(1,32)):
        o=[tube('fut',[(0,0,-.34),(0,0,.30)],.018,X.bois,res=2),taille('pointe',[(0,.44),(.066,.27),(.014,.295),(-.014,.295),(-.066,.27)],.018,.006,X.lame),tube('lien',[(0,0,.275),(0,0,.31)],.018,X.or_,res=2)]+[met(objet('plume',[(.010,0,-.31),(.080,0,-.38),(.080,0,-.24),(.010,0,-.14)],[(0,1,2,3)],X.plume),r=(0,0,r)) for r in(0,180,90,270)]; O.append(met(J('fl',o),(0,-.02*k,.0),(0,a,0)))
    met(O,(0,0,0)); return O
def _ecailles(X,m1,m2):
    P=lambda k:[(x*k,z*k) for x,z in[(-.24,.27),(0,.30),(.24,.27),(.24,.02),(.19,-.14),(0,-.32),(-.19,-.14),(-.24,.02)]]; O=[taille('dos',P(1.),.03,.018,m2,.05)]; r=.062
    for j in range(8):
        z=.215-.068*j; w=.20 if z>-.02 else .20*(1-((-.02-z)/.30)**1.4); nb=max(1,int(2*w/.092)+(j%2))
        for i in range(nb):
            x=(i-(nb-1)/2)*.092
            if abs(x)>w: continue
            y=-.045-.05*(1-(x*x+z*z)/.10); s=objet('ec',[(x+a*.046,y-.026*(1-a*a)*(1-.0*b)-.022*b,z+.050-.115*b*(1-.35*a*a)) for b in(0,.35,.7,1) for a in(-1,-.5,0,.5,1)],[(q*5+p,(q+1)*5+p,(q+1)*5+p+1,q*5+p+1) for q in range(3) for p in range(4)],m1); O.append(lisse_(s,1,.010))
    return [J('ecailles',O)]
@icone('scaleArmor',az=14,el=4)
def _(X): return _ecailles(X,X.acier,X.or_)
@icone('ecailles',az=14,el=4)
def _(X): return _ecailles(X,X.bleu_,X.or_)
@icone('ageUp',az=-24,el=12)
def _(X):   # un temple : trois marches, quatre colonnes, un fronton d'or
    O=[boite('m%d'%i,-.32+.03*i,.32-.03*i,-.22+.03*i,.22-.03*i,-.28+.035*i,-.245+.035*i,X.os,.005) for i in range(3)]+[revolution('c',[(.042,-.175),(.034,-.16),(.031,.07),(.044,.095),(.044,.11)],X.os,20) for _ in range(0)]
    for x in(-.20,-.067,.067,.20):
        for y in(-.13,.13): O.append(met(revolution('c',[(.044,-.175),(.044,-.160),(.034,-.150),(.030,.07),(.044,.095),(.046,.11)],X.os,20),(x,y,0)))
    O+=[boite('arch',-.27,.27,-.18,.18,.11,.155,X.os,.006),boite('fr',-.285,.285,-.195,.195,.155,.172,X.or_,.004),taille('fronton',[(-.27,.172),(.27,.172),(0,.300)],.35,.004,X.os),met(taille('tuile1',[(0,.330),(.31,.178),(.31,.160),(0,.306)],.40,.004,X.bleu_)),met(taille('tuile2',[(0,.330),(-.31,.178),(-.31,.160),(0,.306)],.40,.004,X.bleu_)),met(etoile_(X,X.or_,.05,.022,.02),(0,-.185,.215)),boule_('ac',(0,-.18,.350),.026,X.or_,n=2),boite('cella',-.15,.15,-.03,.12,-.18,.11,X.noir,0)]; return [J('t',O)]
@icone('marche',az=0,el=6)
def _(X): return [J('soleil',[met(revolution('d',[(.001,.050),(.09,.045),(.135,.022),(.150,.030),(.165,0),(.001,-.02)],X.or_,48),r=(90,0,0))]+[taille('r',[((.18)*cos(a-.13),.18*sin(a-.13)),((.33 if i%2==0 else .26)*cos(a),(.33 if i%2==0 else .26)*sin(a)),(.18*cos(a+.13),.18*sin(a+.13))],.020,.006,X.or_ if i%2==0 else X.bronze) for i,a in enumerate(np.linspace(0,2*pi,17)[:-1])]+[met(boule_('g',(0,0,0),.052,X.rubis,(1,.6,1),3),(0,-.052,0))])]
@icone('rage',az=0,el=4)
def _(X):   # deux haches de guerre, croisées sur un crâne : le clan
    def h():   # le fer : un corps de bronze qui s'évase, un tranchant d'acier en croissant, l'œil cerclé
        def corps(s): return [(s*a,b) for a,b in((.0,.16),(.05,.175),(.10,.15),(.150,.105),(.178,.17),(.186,.235),(.178,.30),(.150,.365),(.10,.32),(.05,.295),(.0,.31))][::s]
        def fil(s): A=np.linspace(-1,1,15); return ([(s*(.150+.036*(1-a*a)),.235+.130*a) for a in A]+[(s*(.168+.075*(1-a*a)),.235+.165*a) for a in A[::-1]])[::-s]
        return J('hg',[tube('m',[(0,0,-.34),(0,0,.36)],.020,X.bois,res=3),tube('lien',[(0,0,.06),(0,0,.13)],.026,X.cuirn,res=3),tube('oeil',[(0,0,.165),(0,0,.305)],.034,X.bronze,res=3)]+[o for s in(1,-1) for o in(taille('corps',corps(s),.026,.008,X.bronze,bombe=.012),taille('fil',fil(s),.012,.006,X.fer))])
    return [met(h(),(-.02,.05,-.02),(0,52,0)),met(h(),(.02,.09,-.02),(0,-52,0))]+_crane(X,(0,-.10,-.06),.92)
def _crane(X,p=(0,-.08,-.03),s=1.):
    vs=[];n,m=40,28
    for j in range(m):
        ph=pi*j/(m-1)
        for i in range(n):
            a=2*pi*i/n; x,y,z=math.sin(ph)*cos(a),math.sin(ph)*sin(a),cos(ph); r=.15; X_,Y_,Z_=r*x,r*1.12*y,r*1.05*z
            if Z_<-.03: k=min(1,(-.03-Z_)/.12); X_*=1-.38*k; Y_*=1-.10*k; Z_-=.055*k
            f=max(0,-y)
            for sx in(-1,1): d=((X_-sx*.058)/.044)**2+((Z_+.022)/.040)**2; Y_+=.070*math.exp(-d**1.6)*(f>.2); Y_-=.016*math.exp(-((X_-sx*.055)/.05)**2-((Z_-.030)/.018)**2)*(f>.2)
            d=(X_/.021)**2+((Z_+.082)/.030)**2; Y_+=.045*math.exp(-d**1.5)*(f>.2); vs.append((X_,Y_,Z_))
    c=objet('crane',vs,[(j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n) for j in range(m-1) for i in range(n)],X.crane_); O=[c]+[boite('d',x-.0125,x+.0125,-.158+abs(x)*.5,-.12,-.185,-.142,X.os,.005) for x in np.linspace(-.065,.065,5)]+[boule_('o',(sx*.058,-.088,-.022),.038,X.noir,(1,.5,1),2) for sx in(-1,1)]; return [met(J('cr',O),p,(0,0,0),s)]
@icone('chaine',az=0,el=4)
def _(X): return [J('eclair',[taille('e',[(.06,.36),(-.17,-.02),(-.03,.0),(-.10,-.36),(.17,.06),(.02,.045),(.14,.36)],.06,.018,X.or_,0),met(taille('e2',[(x*.60+.002,z*.70) for x,z in[(.06,.36),(-.17,-.02),(-.03,.0),(-.10,-.36),(.17,.06),(.02,.045),(.14,.36)]],.03,.008,X.eclair),(0,-.045,0))])]
@icone('modeExpress',az=0,el=6)
def _(X):   # le fer à cheval
    a=np.linspace(-60,240,40)*pi/180; e=[(.27*cos(t)*(.92 if t<0 or t>pi else 1),.29*sin(t)) for t in a]; i=[(.155*cos(t)*(.92 if t<0 or t>pi else 1),.18*sin(t)) for t in a]; return [J('fer',[taille('f',e+i[::-1],.045,.014,X.fer)]+[boite('c',.213*cos(t)-.012,.213*cos(t)+.012,-.050,-.02,.236*sin(t)-.017,.236*sin(t)+.017,X.noir,.003) for t in np.linspace(-30,210,7)*pi/180])]
@icone('modeClassique',az=14,el=10)
def _(X):   # la tour du jeu d'échecs, de bronze
    O=[revolution('t',[(.001,-.34),(.21,-.34),(.215,-.30),(.20,-.27),(.165,-.255),(.175,-.235),(.150,-.215),(.120,-.12),(.110,.08),(.135,.11),(.165,.125),(.165,.145),(.150,.155),(.165,.170),(.165,.24),(.125,.24),(.120,.18),(.001,.18)],X.bronze,56)]+[met(boite('cr',.118,.172,-.052,.052,.22,.33,X.bronze,.008),r=(0,0,k*60)) for k in range(6)]+[revolution('f',[(.122,-.13),(.136,-.12),(.121,-.11)],X.or_,48)]; return [J('tour',O)]
@icone('mur',az=-26,el=16)
def _(X):
    O=[]; R=random.Random(1)
    for j in range(4):
        for i in range(-3,4):
            x0=(i-.5+(j%2)*.5)*.16; x1=x0+.155; x0,x1=max(-.40,x0),min(.40,x1)
            if x1-x0>.04: O.append(boite('b',x0,x1,-.09-R.uniform(0,.010),.09,-.26+j*.105,-.26+(j+1)*.105-.006,X.pierre,.012))
    O+=[boite('cor',-.42,.42,-.115,.115,.162,.198,X.pierre,.010)]+[boite('cr',x-.068,x+.068,-.105,.02,.198,.31,X.pierre,.014) for x in(-.345,-.115,.115,.345)]; return [J('mur',O)]
# ---- le pouvoir de chaque peuple
def _astre(X): X.astre=pierre_precieuse('astre',(.075,.035,.80),.34); X.astre2=pierre_precieuse('astre2',(.13,.42,1.),.75); X.ambre=pierre_precieuse('ambre',(1.,.30,.012),.62); return X
def _brillant(R,r,e,mat,n=4,p=(0,0,0),t=0):   # une étoile à branches fines
    return met(taille('br',[((R if i%2==0 else r)*math.sin(i*pi/n),(R if i%2==0 else r)*cos(i*pi/n)) for i in range(2*n)],e,e*.3,mat,e*.9),p,(0,t,0))
@icone('maree',az=0,el=6)
def _(X):   # le trident au-dessus de la lame qui déferle
    def vague(s,mat):   # la crête s'enroule : un dos en pente, une volute
        dos=[(-.42,-.30),(-.40,-.16),(-.30,-.02),(-.16,.09),(.00,.13),(.12,.10),(.20,.02),(.205,-.07),(.15,-.13),(.085,-.115),(.07,-.06),(.11,-.035)]; ventre=[(.075,-.005),(.02,-.03),(.00,-.10),(.03,-.18),(.12,-.225),(.26,-.215),(.42,-.17),(.42,-.30)]
        return taille('vague',[(x*s,z*s) for x,z in dos+ventre],.10,.020,mat,.03)
    X.mer=pierre_precieuse('mer_',(.003,.085,.62),.10); X.mer2=pierre_precieuse('mer2',(.006,.30,.74),.20); T=[tube('hampe',[(0,0,-.34),(0,0,.20)],.021,X.or_,res=3),tube('u',[(-.135,0,.40),(-.135,0,.235),(-.10,0,.17),(0,0,.150),(.10,0,.17),(.135,0,.235),(.135,0,.40)],.019,X.or_,res=4),tube('mi',[(0,0,.15),(0,0,.44)],.019,X.or_,res=3),boule_('n',(0,0,.15),.040,X.or_,n=3)]+[taille('pt',[(x-.045,z),(x,z+.105),(x+.045,z),(x,z+.022)],.020,.006,X.or_) for x,z in((-.135,.385),(0,.43),(.135,.385))]
    return [J('trident',met(T,(.05,.02,.05),(0,12,0),1.12)),met(vague(.98,X.mer),(-.015,-.03,-.05)),met(vague(.66,X.mer2),(.13,-.13,-.128))]
@icone('zenith',az=0,el=4)
def _(X):
    _astre(X); return [J('soleil',[met(revolution('d',[(.001,.060),(.10,.055),(.150,.034),(.172,.040),(.190,.020),(.190,0),(.001,-.02)],X.or_,56),r=(90,0,0)),met(revolution('c',[(.001,.082),(.06,.078),(.105,.064),(.125,.040)],X.ambre,48),r=(90,0,0))]+[taille('r',[(.20*cos(a-w),.20*math.sin(a-w)),(R*cos(a),R*math.sin(a)),(.20*cos(a+w),.20*math.sin(a+w))],.026,.007,m) for i,a in enumerate(np.linspace(0,2*pi,25)[:-1]+pi/2) for R,w,m in [((.44,.115,X.or_),(.30,.07,X.bronze),(.37,.095,X.or_))[(0,1,2,1)[i%4]]]])]
@icone('cri',az=-6,el=8)
def _(X):   # la corne de guerre : os sombre, embouchure, bagues et pavillon de bronze
    c=lambda t:np.array([-.36*cos(t)+.02,0,.14-.33*math.sin(t)]); T0,T1=.10,pi*.93; at=lambda u:T0+(T1-T0)*u; r=lambda u:.026+.100*u**1.6
    def bague(u,prof,mat):   # une pièce tournée, enfilée sur la corne à cet endroit
        p=c(at(u)); d=c(at(u)+.01)-c(at(u)-.01); return met(revolution('bg',prof,mat,44),tuple(p),(0,math.degrees(math.atan2(d[0],d[2])),0))
    an=lambda u,h:[(r(u)*.9,-h),(r(u)*1.16,-h*.9),(r(u)*1.22,0),(r(u)*1.16,h*.9),(r(u)*.9,h)]; X.corne=m_uni('corne_',(.62,.44,.24),.38,0,.25,18)
    O=[tube('corne',[tuple(c(at(u))) for u in np.linspace(0,1,30)],r,X.corne,res=2),bague(1.,[(.118,-.05),(.132,-.02),(.150,.030),(.176,.066),(.184,.066),(.176,.050),(.10,-.03),(.001,-.05)],X.bronze),bague(0.,[(.001,-.075),(.036,-.075),(.044,-.062),(.026,-.030),(.034,.015),(.022,.035)],X.bronze)]
    O+=[bague(.80,an(.80,.030),X.or_),bague(.52,an(.52,.026),X.or_),bague(.26,an(.26,.020),X.or_)]
    return [J('corne',O),tube('lien',[tuple(c(at(.26))+V((0,-.045,.03))),(-.20,-.07,.10),(-.05,-.08,.17),(.12,-.09,.14),(.22,-.10,.02),tuple(c(at(.80))+V((0,-.10,.02)))],.013,X.rouge_c,res=6)]
@icone('pluie',az=0,el=4)
def _(X):   # trois étoiles qui tombent, chacune sa traîne
    _astre(X); O=[]
    for x,z,k in((.13,-.17,1.),(-.20,-.06,.66),(.23,.17,.52)):
        for d,l,w,m in((0,.56,.052,X.astre),(-.085,.36,.026,X.astre2),(.085,.40,.026,X.astre2)): O.append(met(taille('tr',[(-w,0),(w,0),(0,l)],.030,.008,m),((x+d*k*.78),.03,z+d*k*.62),(0,-38,0),k))
        O.append(met(etoile_(X,X.or_,.175,.072,.085),(x,-.03,z),(0,14,0),k))
    return [J('pluie',O)]
@icone('dome',az=0,el=14)
def _(X):
    _astre(X); m=X.astre; A=np.linspace(0,pi,25); O=[revolution('d',[(.300*cos(t),.300*math.sin(t)-.12) for t in np.linspace(0,pi/2-.002,16)],m,56),revolution('s',[(.30,-.19),(.385,-.19),(.395,-.165),(.385,-.135),(.350,-.130),(.340,-.112),(.302,-.108)],X.or_,64)]
    for k in range(6): c_,s_=cos(k*pi/6+.26),math.sin(k*pi/6+.26); O.append(tube('n',[(.306*cos(t)*c_,.306*cos(t)*s_,.306*math.sin(t)-.12) for t in A],.0095,X.or_,res=2))
    O+=[tube('tour',[(.268*cos(t),.268*math.sin(t),.03) for t in np.linspace(0,2*pi,40)[:-1]],.0085,X.or_,ferme=True,res=2),boule_('b',(0,0,.205),.040,X.or_,n=3)]; return [J('dome',O),_brillant(.13,.030,.03,X.astre2,4,(0,0,.33))]
@icone('portailAstral',az=16,el=8)
def _(X):   # l'arche des Astréens : un anneau d'or, la lumière qui y tourne
    _astre(X); n=30; O=[tube('an',[(.30*cos(t),0,.30*math.sin(t)+.04) for t in np.linspace(0,2*pi,49)[:-1]],.038,X.or_,ferme=True,res=2),tube('an2',[(.245*cos(t),-.02,.245*math.sin(t)+.04) for t in np.linspace(0,2*pi,49)[:-1]],.014,X.bronze,ferme=True,res=2),met(revolution('f',[(.001,.0),(.245,.0)],X.astre,48),(0,.012,.04),(90,0,0))]
    for k in range(3): O.append(tube('v',[((.018+.21*u)*cos(k*2.094+4.4*u),-.022,(.018+.21*u)*math.sin(k*2.094+4.4*u)+.04) for u in np.linspace(0,1,n)],lambda u:.022*(1-.75*u)+.003,X.astre2,res=2))
    O+=[boule_('g',(.30*cos(a),-.035,.30*math.sin(a)+.04),.036,X.saphir,(1,.7,1),3) for a in(pi/2,pi/2+1.257,pi/2-1.257)]+[boite('m1',-.25,.25,-.10,.10,-.345,-.295,X.pierre,.010),boite('m2',-.18,.18,-.075,.075,-.295,-.250,X.pierre,.010)]; return [J('arche',O)]
@icone('poussiere',az=0,el=4)
def _(X):
    _astre(X); return [_brillant(.36,.085,.085,X.astre2,4,(-.03,0,-.02)),met(_brillant(.20,.070,.07,X.astre,4,(0,.0,0),45),(-.03,.02,-.02)),_brillant(.150,.036,.045,X.or_,4,(.235,-.02,.235)),_brillant(.105,.026,.035,X.or_,4,(-.27,-.02,-.265))]
@icone('gel',az=0,el=4)
def _(X):   # le flocon des Boréens : six branches de glace taillée, serties sur un disque de fer
    X.glace=pierre_precieuse('glace',(.20,.56,.95),.30); X.glace2=pierre_precieuse('glace2',(.55,.85,1.),.55); O=[]
    for k in range(6):
        b=[taille('br',[(-.034,.06),(-.040,.27),(0,.385),(.040,.27),(.034,.06)],.050,.016,X.glace,.045)]+[met(taille('ep',[(-.020,0),(-.024,.090),(0,l),(.024,.090),(.020,0)],.034,.011,X.glace2,.03),(0,0,z),(0,s*52,0)) for z,l in((.150,.150),(.245,.105)) for s in(-1,1)]; O+=[met(o,r=(0,k*60,0)) for o in b for o in(o if isinstance(o,list) else [o])]
    return [J('flocon',O+[met(revolution('d',[(.001,.062),(.045,.060),(.078,.052),(.098,.058),(.112,.046),(.112,0),(.001,-.01)],X.fer,48),(0,-.012,0),(90,0,0)),met(taille('c',[(.052*cos(a),.052*math.sin(a)) for a in np.linspace(0,2*pi,7)[:-1]],.05,.014,X.glace2,.05),(0,-.050,0))])]
@icone('haches',az=0,el=4)
def _(X):   # deux haches barbues croisées, le fer noir, le tranchant affûté
    X.ferb=m_uni('fer_brut',(.060,.064,.074),.34,1.,.35,14); H=[]
    for s in(-1,1):
        fer=[(.030,.300),(.10,.318),(.205,.375),(.238,.250),(.236,.110),(.196,-.010),(.150,.090),(.085,.165),(.030,.180)]; fil=[(.198,.368),(.232,.392),(.272,.250),(.266,.095),(.214,-.030),(.192,-.006),(.232,.110),(.234,.250)]
        h=[tube('m',[(0,0,-.40),(.006,0,-.10),(0,0,.20),(0,0,.36)],lambda u:.024-.004*math.sin(u*pi),X.bois,res=4),taille('f',fer,.052,.012,X.ferb,.012),taille('t',fil,.030,.012,X.fer,.004),boite('d',-.036,.034,-.036,.036,.180,.300,X.ferb,.008),boule_('p',(0,0,-.41),.032,X.fer,n=3)]+[tube('l',[(.0265*cos(t),.0265*math.sin(t),-.30+.010*t) for t in np.linspace(0,14,60)],.0075,X.cuir,res=1)]
        h=met(h,(0,.035*s,0),(0,0,0 if s>0 else 180)); H+=met(h,(0,0,-.02),(0,s*36,0))
    return [J('haches',H)]
# ---- les Sans-Repos : leurs os sont ceux de leurs squelettes (morts.py)
def _morts(X):
    import morts3 as M3,morts4 as M4; from morts2 import matieres_soldats; M3.matieres_morts(X); matieres_soldats(X); M3.matieres_morts3(X); M4.matieres_necro(X); return M3,M4
def os_seul(X,M3,noms,dehors=(0,0,0),tourne=(0,0,0),s=1.):
    """des pièces du squelette sorties de leur place : recentrées, tournées (degrés), posées"""
    D=M3.lit_os(); P=np.concatenate([D[n+'|P'] for n in noms]).astype(float); c=(P.min(0)+P.max(0))/2; n0=0; F=[]
    for n in noms: F.append(D[n+'|F']+n0); n0+=len(D[n+'|P'])
    F=np.concatenate(F); me=bpy.data.meshes.new('os'); me.vertices.add(len(P)); me.vertices.foreach_set('co',(P-c).astype('f4').ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,3)); me.polygons.foreach_set('loop_total',np.full(len(F),3)); me.update(calc_edges=True)
    for k in M3.ATTRS: me.attributes.new(k,'FLOAT','POINT').data.foreach_set('value',np.concatenate([D[f'{n}|{k}'] if f'{n}|{k}' in D else np.zeros(len(D[n+'|P'])) for n in noms]).astype('f4'))
    me.materials.append(X.os); o=bpy.data.objects.new('os',me); bpy.context.scene.collection.objects.link(o); return met(o,dehors,tourne,s)
def terre_(X,r,h,g=1,trou=0.,n=40):
    """un tas de terre remuée : une motte, ses mottes plus petites et des cailloux"""
    m,t,p=nt('terre'); k=ramp(t,bruitr(t,9,6,rug=.75),[(.30,(.020,.011,.006)),(.50,(.062,.036,.020)),(.72,(.135,.085,.050))]); L(t,k,p.inputs['Base Color']); p.inputs['Roughness'].default_value=.95; q=random.Random(g); f=[q.uniform(0,6.3) for _ in range(5)]
    H=lambda a,u:h*(1-u**2.2)*(1-trou*max(0,1-(u/.42)**2))*(1+.22*math.sin(3*a+f[0])+.14*math.sin(7*a+f[1])+.08*math.sin(13*a+f[2]))+h*.10*math.sin(u*19+a*5+f[3])*(1-u)
    O=[objet('motte',[(r*u/9*(1+.10*math.sin(4*a+f[4]))*cos(a),r*u/9*(1+.10*math.sin(4*a+f[4]))*math.sin(a),H(a,u/9)) for u in range(0,10) for a in np.linspace(0,2*pi,n+1)[:-1]],[(u*n+i,u*n+(i+1)%n,(u+1)*n+(i+1)%n,(u+1)*n+i) for u in range(9) for i in range(n)],m)]
    for i in range(34): a=q.uniform(0,6.28); u=q.uniform(.30,1.04); d=r*q.uniform(.035,.095); O.append(met(boule_('m',(0,0,0),d,m,(1,q.uniform(.6,.9),q.uniform(.5,.8)),2),(r*u*cos(a),r*u*math.sin(a),max(0,H(a,min(1,u)))+d*.15),(q.uniform(0,90),q.uniform(0,90),q.uniform(0,180))))
    return O
@icone('levee',az=0,el=10)
def _(X):   # un crâne qui sort de terre, et la main qui le précède ; le feu vert des morts derrière
    M3,M4=_morts(X); O=terre_(X,.40,.13,3)+M3.crane_objet(X,(-.055,-.06,.165),.40,(.10,-1,.10),yeux=1.7)
    O+=[os_seul(X,M3,['main_']+[f'{d}{i}' for d in('index','middle','ring','pinky','thumb') for i in(1,2,3)],(.265,-.05,.265),(0,196,18),1.75),os_seul(X,M3,['avant_bras'],(.258,-.03,.035),(0,8,0),1.1)]
    O+=M4.flamme_(X,(-.05,.20,.14),.50,n=9,graine=3,r0=1.5); return [J('levee',[o if o.type=='MESH' else maille(o) for o in O])]
@icone('rites',az=0,el=22)
def _(X):   # le grimoire des nécromanciens : cuir noir, coins de fer, un crâne serti sur la couverture
    M3,M4=_morts(X); O=[boite('p1',-.25,.27,-.055,.055,-.31,.31,X.lin if hasattr(X,'lin') else X.os,.010)]+[boite('c',-.285,.285,y-.012,y+.012,-.345,.345,X.cuirn,.010) for y in(-.070,.070)]+[boite('dos',-.300,-.262,-.082,.082,-.345,.345,X.cuirn,.020)]
    for sx,sz in((1,1),(1,-1),(-1,1),(-1,-1)): O.append(taille('coin',[(sx*.292,sz*.352),(sx*.292,sz*.225),(sx*.165,sz*.352)],.040,.006,X.rouille2)); O[-1]=met(O[-1],(0,-.072,0))
    O+=[met(tube('filet',[(-.215,0,-.275),(.215,0,-.275),(.215,0,.275),(-.215,0,.275)],.008,X.rouille,ferme=True,res=2),(0,-.084,0))]+[met(boite('fermoir',.225,.305,-.030,.030,-.030,.030,X.rouille2,.008),(0,-.075,z)) for z in(-.14,.14)]
    O+=M3.crane_objet(X,(0,-.105,.02),.33,(0,-1,.05),yeux=1.9); return [met(J('rites',[o if o.type=='MESH' else maille(o) for o in O]),(0,0,0),(-8,0,-16))]
# ---- les Kazéens : leurs sabres et leurs fleurs de cerisier (samourais.py, samourais2.py)
def _sam(X):
    import samourais as S1,samourais2 as S2; S1.matieres_samourais(X); S2.matieres_legeres(X); return S1,S2
@icone('petales',az=0,el=4)
def _(X):   # une grande fleur de cerisier, une petite, et trois pétales que le vent emporte
    S1,S2=_sam(X); m,t,p=nt('petale_i'); c=t.nodes.new('ShaderNodeTexCoord'); g=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,c.outputs['Object'],g.inputs[0]); k=ramp(t,bruitr(t,6,3),[(.3,(.80,.12,.26)),(.7,(.93,.36,.52))]); L(t,k,p.inputs['Base Color']); p.inputs['Roughness'].default_value=.42; p.inputs['Subsurface Weight'].default_value=.35; p.inputs['Subsurface Scale'].default_value=.05; p.inputs['Subsurface Radius'].default_value=(.05,.02,.02)
    from tenues2 import grille; O=[met(S2.fleur(X,.330,m,(0,-1,0),(0,0,0),12),(-.055,0,-.035)),met(S2.fleur(X,.165,m,(0,-1,0),(0,0,0),40),(.290,-.05,.270))]
    for o in [q for l in O for q in(l if isinstance(l,list) else [l]) if q.type=='MESH']: s_=o.modifiers.new('s','SUBSURF'); s_.levels=s_.render_levels=2
    for x,z,a,r in((.350,-.080,35,.30),(.235,-.335,100,.26),(-.330,.350,-50,.24)):
        G=[]
        for u in np.linspace(.03,1,9):
            w=.42*math.sin(pi*(u*.74+.05))**.62; G.append([(r*w*v,-r*(.16*v*v+.22*u*u),r*(u*(1-.16*max(0,1-abs(v)*2.4)*float(u>.80)*(u-.80)/.2)-.5)) for v in np.linspace(-1,1,9)])
        o=grille('petale',G,m,False); e=o.modifiers.new('e','SOLIDIFY'); e.thickness=.006; s_=o.modifiers.new('s','SUBSURF'); s_.levels=s_.render_levels=2; O.append(met(maille(o),(x,-.03,z),(0,a,0)))
    return [J('petales',[q if q.type=='MESH' else maille(q) for o in O for q in(o if isinstance(o,list) else [o])])]
@icone('lames',az=0,el=4)
def _(X):   # le sabre et son fourreau croisés, l'acier plié en vagues le long du tranchant
    S1,S2=_sam(X); a=S1.sabre(X,l=.40,w=.052,poignee=.145,main=.060); b=J('g',[o if o.type=='MESH' else maille(o) for o in S1.fourreau_(X,.42,poignee=False)])
    a=met(a,(0,0,0),(90,0,0),1.62) if False else met(a,(0,0,-.155),(0,0,0),1.0); b=met(b,(0,.055,.20),(0,0,0),1.0)
    return [J('lames',[met(a,(0,-.03,0),(0,40,0),1.62),met(b,(0,.05,0),(0,-40,0),1.62)])]
# ---- les Océlans : la jungle qui regarde, et la fléchette empoisonnée
def _limbe(l,w,mat,fentes=(),cote=None,bombe=.05):
    """une grande feuille couchée dans le plan (x, z), la pointe en haut, fendue comme celles du monstera ; sa nervure en relief"""
    e=lambda s:w*sin(pi*min(1,.05+.95*s**.80))**.72; P=[]
    for s in sorted(set([round(x,3) for x in np.linspace(.02,.99,22)])):
        if any(abs(s-q)<.030 for q in fentes): continue
        P.append((e(s),s*l))
    for q in fentes: P+=[(e(q-.03),(q-.030)*l),(e(q)*.40,(q-.055)*l),(e(q+.03),(q+.026)*l)]
    P=sorted(P[:0]+P,key=lambda p:p[1]) if not fentes else _tour(e,l,fentes); C=[(0,0)]+P+[(0,l*1.02)]+[(-x,z) for x,z in P[::-1]]
    o=taille('limbe',C,.010,.006,mat,bombe); c=cote or mat; return [o,tube('nerv',[(0,-.012-bombe*sin(pi*s)*.9,s*l) for s in np.linspace(-.18,.96,9)],lambda s:.014*(1-.75*s),c,res=2)]
def _tour(e,l,F):
    P=[]; S=np.linspace(.02,.99,34)
    for s in S:
        for q in F:
            if abs(s-q)<.026: break
        else: P.append((s,e(s),s*l))
    for q in F: P+=[(q-.026,e(q-.026),(q-.026)*l),(q,e(q)*.42,(q-.075)*l),(q+.026,e(q+.026),(q+.022)*l)]
    return [(x,z) for _,x,z in sorted(P)]
@icone('jungle',az=0,el=4)
def _(X):   # deux yeux d'ambre dans l'ombre des feuilles
    def vert(n,a,b,c): m,t,p=nt(n); L(t,ramp(t,bruitr(t,5,4),[(.28,a),(.55,b),(.80,c)]),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.34; p.inputs['Coat Weight'].default_value=.25; return m
    v1=vert('v1',(.012,.085,.016),(.035,.190,.030),(.10,.33,.06)); v2=vert('v2',(.020,.120,.012),(.075,.270,.022),(.22,.46,.06)); v3=vert('v3',(.006,.045,.014),(.016,.095,.026),(.04,.17,.04)); cl=vert('cl',(.20,.38,.07),(.32,.50,.12),(.46,.62,.20))
    nuit=vert('nuit',(.002,.006,.003),(.004,.010,.005),(.007,.016,.008)); O=[met(boule_('ombre',(0,0,0),.30,nuit,(1.05,.30,.95),3),(0,.10,0))]
    ambre=pierre_precieuse('ambre',(1.,.36,.005),.55); noir=lueur_('noir_i',(.002,.002,.002),.0)
    for s in(-1,1):
        q=[met(boule_('oeil',(0,0,0),.078,ambre,(1.22,.42,.80),4)),met(boule_('pup',(0,0,0),.060,noir,(.26,.30,.98),3),(0,-.022,0)),met(boule_('ec',(0,0,0),.013,lueur_('ecl',(1,1,1),2.5),(1,.5,1),2),(-.030,-.040,.026))]; O+=met(q,(s*.108,-.045,.030),(0,s*14,0))
    for a,l,w,m,y,x,z,F in((8,.44,.150,v3,.06,.00,.10,(.36,.54,.72)),(62,.42,.150,v1,.03,.12,.06,(.34,.52,.70)),(-58,.43,.150,v3,.04,-.12,.06,(.34,.52,.70)),(112,.42,.160,v2,-.04,.13,-.07,(.32,.50,.68)),(-116,.42,.160,v1,-.05,-.13,-.07,(.32,.50,.68)),(160,.40,.165,v1,-.10,.10,-.12,(.34,.54,.72)),(-154,.42,.170,v2,-.13,-.07,-.12,(.34,.54,.72))):
        O+=met(_limbe(l,w,m,F,cl),(x,y,z),(12,a,0))
    return [J('jungle',[o if o.type=='MESH' else maille(o) for o in O])]
@icone('venin',az=0,el=4)
def _(X):   # la fléchette de sarbacane : sa pointe trempée, son empennage de plumes, la goutte qui tombe
    ve=pierre_precieuse('venin_',(.10,.62,.02),.85); m,t,p=nt('hampe_v'); L(t,ramp(t,bruitr(t,9,4,(1,1,6)),[(.3,(.22,.105,.035)),(.7,(.46,.27,.10))]),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.5
    def plume_(n,c): q,t_,p_=nt(n); L(t_,ramp(t_,bruitr(t_,14,3,(1,1,.2)),[(.3,tuple(x*.55 for x in c)),(.7,c)]),p_.inputs['Base Color']); p_.inputs['Roughness'].default_value=.55; return q
    R_,J_,B_=plume_('pr',(.72,.045,.020)),plume_('pj',(.92,.50,.03)),plume_('pb',(.86,.82,.72)); O=[tube('h',[(0,0,-.30),(0,0,.34)],lambda s:.024+.010*s,m,res=3),tube('ptv',[(0,0,-.31),(0,0,-.385),(0,0,-.50)],lambda s:max(.003,.040*(1-s)**.8),ve,res=3),met(boule_('enduit',(0,0,0),.041,ve,(1,1,1.7),3),(0,0,-.300))]
    O+=[tube('lien',[(.034*cos(a),.034*sin(a),.020+.011*a/tau) for a in np.linspace(0,tau*5,70)],.0085,X.rouille if hasattr(X,'rouille') else R_,res=2)]
    for k,(a,l,w,q) in enumerate(((26,.33,.085,R_),(-26,.33,.085,R_),(0,.40,.090,J_),(48,.24,.070,B_),(-48,.24,.070,B_))): O+=met(_limbe(l,w,q,(.42,.70) if k<3 else(),B_ if k<3 else J_,.02),(0,-.02 if k<2 else .012*(k-2),.19),(0,a,0))
    g=met(revolution('goutte',[(.001,.185),(.012,.150),(.040,.085),(.062,.030),(.058,-.020),(.034,-.050),(.001,-.060)],ve,32),(0,0,0)); O=met([J('fl',[o if o.type=='MESH' else maille(o) for o in O])],(.06,0,.06),(0,42,0),1.05)
    return O+[met(g,(-.345,-.02,-.385),(0,0,0),.95),met(revolution('gt2',[(.001,.10),(.018,.055),(.028,.010),(.022,-.022),(.001,-.032)],ve,24),(-.190,-.03,-.455),(0,0,0),.8)]
# ---- posé sur la carte, pas dans l'interface : vu de haut comme en jeu (icones_vers_jeu.py le range au bas de la planche)
GRANDS={}
def _puits(X):   # un puits d'étoiles : une margelle de vieilles pierres, huit bornes gravées d'or, l'eau de lumière au milieu
    m,t,p=nt('pierre_v'); n=bruitr(t,7,6,rug=.7); k=ramp(t,n,[(.28,(.085,.075,.070)),(.46,(.235,.215,.195)),(.60,(.36,.335,.30)),(.80,(.50,.47,.42))]); k=mixc(t,plage(t,bruitr(t,5,5,(1.3,1,1),.75),.56,.70,0,.75),k,(.070,.105,.030)); L(t,k,p.inputs['Base Color']); p.inputs['Roughness'].default_value=.92; relief(t,p,(bruitr(t,16,6,rug=.75),.9,.022)); X=_astre(X); X.pierre=m; R=random.Random(7); O=[]; X.eau=pierre_precieuse('eau_',(.05,.10,.95),.9); X.rune=lueur_('rune',(.30,.55,1.),2.2)
    for ray,z0,z1,n,j in((.355,0,.060,15,.004),(.290,.055,.130,12,.006)):
        for i in range(n):
            a=2*pi*(i+R.uniform(-.06,.06))/n; w=ray*pi/n*.93; b=boite('p',-w,w,-.060-R.uniform(0,.010),.060,z0,z1-R.uniform(0,.014),X.pierre,.014); O.append(met(b,(ray*cos(a),ray*math.sin(a),0),(R.uniform(-j,j)*180,0,a*180/pi+90)))
    O.append(met(revolution('eau',[(.001,.096),(.18,.096),(.255,.090)],X.eau,48))); O.append(tube('filet',[(.262*cos(t),.262*math.sin(t),.124) for t in np.linspace(0,2*pi,49)[:-1]],.012,X.or_,ferme=True,res=2))
    for i in range(5):
        a=2*pi*i/5+pi/2; h=.36 if i==0 else .27; q=taille('borne',[(-.052,0),(.052,0),(.046,h*.72),(0,h),(-.046,h*.72)],.060,.012,X.pierre); g=[_brillant(.050,.013,.012,X.rune,4,(0,-.043,h*.55)),tube('tr',[(-.024,-.042,h*.20),(0,-.042,h*.28),(.024,-.042,h*.20)],.006,X.or_,res=2)]
        O+=met([q]+g,(.43*cos(a),.43*math.sin(a),0),(0,0,0))
    for i in range(9): a=R.uniform(0,6.28); r_=R.uniform(.47,.56); b=boule_('c',(0,0,0),R.uniform(.018,.040),X.pierre,(1,.8,.6),2); O.append(met(b,(r_*cos(a),r_*math.sin(a),.012),(0,0,R.uniform(0,180))))
    return O
GRANDS['puits']=(_puits,'puits',dict(az=0,el=40)); ICI['puits']=GRANDS['puits']
def _ossements(X):   # ce que laisse un squelette : le crâne, la cage, quelques os longs jetés autour
    M3,M4=_morts(X); O=[os_seul(X,M3,['cage'],(.02,.05,.075),(-84,0,24),.92),os_seul(X,M3,['bassin'],(-.20,.10,.045),(-70,0,-30),.80)]+M3.crane_objet(X,(.10,-.21,.095),.215,(.35,-1,.28),(.12,0,1))
    for n,p,a in(('femur',(-.20,-.17,.028),62),('jambe',(.26,-.03,.026),-38),('humerus',(-.03,-.31,.022),84),('avant_bras_d',(-.31,-.02,.020),14),('humerus_d',(.22,.24,.022),70),('femur_d',(-.10,.30,.028),-72)): O.append(os_seul(X,M3,[n],p,(90,0,a),.86))
    return O
GRANDS['ossements']=(_ossements,'ossements',dict(az=0,el=40)); ICI['ossements']=GRANDS['ossements']
# ---- les dix ligues : le même écu, de plus en plus riche ; le numéro se pose au milieu (l'interface l'écrit)
def _ecu(X,n):
    P=[(-.25,.28),(-.13,.262),(0,.30),(.13,.262),(.25,.28)]; b=[(.25,.05),(.225,-.09),(.15,-.22),(0,-.33)]; C=P+b+[(-x,z) for x,z in b[:-1]][::-1]; s=lambda k,dz=0:[(x*k,z*k+dz) for x,z in C]
    cristal=pierre_precieuse('cristal_',(.030,.36,.60),.05); ori=metal_('orichalque',(.030,.62,.46),.24,.35,patine=(.004,.16,.13)); violet=cuir_('violet',(.16,.030,.46),.30,.3,.2); nuit=cuir_('nuit',(.030,.026,.040),.4,.3,.2)
    bord,champ={1:(X.fer,X.bois),2:(X.fer,X.pierre),3:(X.bronze,X.bronze),4:(X.fer,X.fer),5:(X.argent,X.bleu_),6:(X.or_,X.rouge_c),7:(X.argent,cristal),8:(X.or_,ori),9:(X.or_,X.bleu_),10:(X.or_,violet)}[n]; O=[]
    O+=[J('ecu',[taille('dos',s(1.),.05,.016,bord,.05),met(taille('champ',s(.80),.05,.008,champ,.05),(0,-.030,.002))]+[boule_('clou',(x*.90,-.046,z*.90),.017 if n<3 else .014,bord if n<6 else X.or_,n=2) for x,z in C if n in(1,2,3,4,8)])]
    if n>=4: O.append(J('filet',[tube('f',[(x*.70,-.092+.05*min(1,(x*x+z*z)*6),z*.70) for x,z in C],.0085,{4:X.acier,5:X.argent,7:X.argent}.get(n,X.or_),ferme=True,res=2)]))
    if n>=6: O.append(met(J('cour',[taille('c',[(-.115,-.050),(.115,-.050),(.150,.085),(.066,.022),(0,.110),(-.066,.022),(-.150,.085)],.035,.010,X.or_)]+[boule_('p',(x,-.01,z),.020,X.rubis if x==0 else X.or_,n=2) for x,z in((-.150,.10),(0,.132),(.150,.10))]),(0,-.01,.345)))
    if n in(5,8,10): O.append(met(J('laurier',laurier(X.argent if n==5 else X.or_,.33,8,38,.15)),(0,.035,-.04)))
    if n==9: O.append(met(J('rayons',[taille('r',[(.20*cos(a-.10),.20*sin(a-.10)),((.44 if i%2==0 else .37)*cos(a),(.44 if i%2==0 else .37)*sin(a)),(.20*cos(a+.10),.20*sin(a+.10))],.018,.006,X.or_ if i%2==0 else X.bronze) for i,a in enumerate(np.linspace(0,2*pi,25)[:-1])]),(0,.06,-.01)))
    return O
for _n in range(1,11): ICI['ligue%d'%_n]=((lambda n:lambda X:_ecu(X,n))(_n),'ligue%d'%_n,dict(az=0,el=3))
def rend(nom,ech=48,px=256,dossier=SORTIE,suffixe=''):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; f,n,k=ICI[nom]; X=matieres(); X.crane_=X.os; X.lueur=X.noir; X.encre=m_uni('encre',(.10,.045,.018),.8); X.cuir_livre=cuir_('livre',(.115,.012,.008),.36,.35,.5); X.plume=etoffe('plume',(.70,.66,.58),.5); O=f(X)
    P=[]; dg=bpy.context.evaluated_depsgraph_get()
    for o in [o for o in sc.collection.all_objects if o.type in('MESH','CURVE')]:
        e=o.evaluated_get(dg); me=e.to_mesh(); q=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',q); q=q.reshape(-1,3); mw=np.array(o.matrix_world); P.append(q@mw[:3,:3].T+mw[:3,3])
    P=np.vstack(P); a,e=k.get('az',0)*pi/180,k.get('el',8)*pi/180; d=np.array([math.sin(a)*cos(e),-cos(a)*cos(e),sin(e)]); r=np.array([cos(a),math.sin(a),0]); h=np.cross(d,r)*1.; h=-h if h[2]<0 else h; u,v=P@r,P@h; T=max(np.ptp(u),np.ptp(v))*1.10; c=r*(u.max()+u.min())/2+h*(v.max()+v.min())/2+d*(P@d).mean()
    if 'fixe' in k: T=k['fixe']; c=np.zeros(3)   # (un cadre : même taille et même milieu pour tous)
    cd=bpy.data.cameras.new('c'); cd.type='ORTHO'; cd.ortho_scale=T; cd.clip_end=100; co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); co.location=V(c+d*20); co.rotation_euler=V(-d).to_track_quat('-Z','Y').to_euler(); sc.camera=co
    # la lumière : un jour chaud d'en haut à gauche, un contre-jour bleu à droite, un ciel d'atelier que le métal reflète
    for vers,en,ang,coul in(((.62,.80,-.95),5.2,.25,(1,.90,.74)),((-.95,-.42,-.25),3.0,.3,(.62,.78,1.)),((-.25,1,.15),.9,.8,(1,.88,.74))):
        l=bpy.data.lights.new('s','SUN'); l.energy=en; l.angle=ang; l.color=coul; o=bpy.data.objects.new('s',l); sc.collection.objects.link(o); w=r*vers[0]-np.array([d[0],d[1],0])/max(1e-6,math.hypot(d[0],d[1]))*vers[1]+np.array([0,0,vers[2]]); o.rotation_euler=V(w).to_track_quat('-Z','Y').to_euler()
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; t=w.node_tree; tc=t.nodes.new('ShaderNodeTexCoord'); se=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,tc.outputs['Generated'],se.inputs[0]); q=ramp(t,plage(t,se.outputs[2],-1,1,0,1),[(0,(.10,.060,.032)),(.42,(.14,.10,.07)),(.50,(.34,.28,.22)),(.58,(1.25,1.10,.92)),(.70,(1.7,1.55,1.30)),(.84,(.55,.62,.74)),(1,(.42,.52,.70))]); L(t,q,t.nodes['Background'].inputs[0]); t.nodes['Background'].inputs[1].default_value=.85
    sc.render.engine='CYCLES'; y=sc.cycles; y.device='CPU'; y.samples=ech; y.use_adaptive_sampling=True; y.adaptive_threshold=.03; y.max_bounces=5; y.transparent_max_bounces=10; y.use_denoising=True; y.film_exposure=k.get('expo',.80); sc.render.threads_mode='FIXED'; sc.render.threads=int(os.environ.get('COEURS','1')); sc.render.film_transparent=True; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - High Contrast'
    sc.render.resolution_x=sc.render.resolution_y=px; sc.render.filepath=f'{dossier}/{nom}{suffixe}.png'; bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    os.makedirs(SORTIE,exist_ok=True); import traceback
    for n in(list(ICI) if sys.argv[1]=='tout' else sys.argv[1].split(',')):
        try: rend(n); print('fait',n,flush=True)
        except Exception: print('RATÉ',n,traceback.format_exc()[-600:],flush=True)
