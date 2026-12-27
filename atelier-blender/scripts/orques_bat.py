# orques_bat.py : les bâtiments des orques (rondins appointés, peaux cousues, côtes et crânes de géants, fer noir, feux)
from batis import *
from vivant import *
from atlantes import flanc, ratelier_epees, tas_charbon, foyer, chevalet, pile_planches, buche, brouette_, epee
from mathutils import noise as perlin
G=pi/2
def m_peau(nom,c=(.33,.200,.105),ech=1.15,peint=None,use=(.36,.50,.25)):
    """des peaux de bêtes cousues bord à bord : chacune sa couleur, coutures sombres, coulures"""
    m,t,p=nt(nom); co=t.nodes.new('ShaderNodeTexCoord').outputs['Object']; n=bruit(t,2.2,4); mv=t.nodes.new('ShaderNodeMixRGB'); mv.inputs[0].default_value=.18; L(t,co,mv.inputs[1]); L(t,n.outputs['Color'],mv.inputs[2]); v=t.nodes.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=ech; L(t,mv.outputs[0],v.inputs['Vector']); d=t.nodes.new('ShaderNodeTexVoronoi'); d.feature='DISTANCE_TO_EDGE'; d.inputs['Scale'].default_value=ech; L(t,mv.outputs[0],d.inputs['Vector']); s=t.nodes.new('ShaderNodeSeparateColor'); L(t,v.outputs['Color'],s.inputs[0]); q=lambda f:tuple(min(1,x*f) for x in c)
    k=ramp(t,s.outputs[0],[(0,q(.50)),(.30,(c[0]*.95,c[1]*.80,c[2]*.70)),(.55,c),(.80,(c[0]*1.30,c[1]*1.36,c[2]*1.45)),(1,q(.72))]); a=bruit(t,5,6); k=mixc(t,plage(t,a.outputs[0],.42,.72,0,.55),k,q(.42)); k=mixc(t,plage(t,bruit(t,1.1,3).outputs[0],.55,.72,0,.35),k,q(1.7))
    if peint: k=mixc(t,plage(t,a.outputs[0],*use,1),k,peint)
    k=mixc(t,plage(t,d.outputs['Distance'],.0,.035,.92,0),k,q(.10)); L(t,creuse(t,k,.40,.75,q(.13)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.78; bosse(t,p,plage(t,d.outputs['Distance'],0,.09,0,1),.8,.05,None); return coulures(m,.40,q(.30))
def m_os(nom='os_'):
    """vieil os : ivoire jauni, brun dans les creux, taches de mousse, longues fentes"""
    m,t,p=nt(nom); a=bruit(t,2.4,6); k=ramp(t,a.outputs[0],[(.30,(.30,.200,.100)),(.46,(.56,.44,.265)),(.62,(.68,.565,.375)),(.80,(.48,.355,.200))]); co=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(5,1.6,1.6); L(t,co.outputs['Object'],mp.inputs[0]); v=t.nodes.new('ShaderNodeTexVoronoi'); v.feature='DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value=2.1; b=bruit(t,3,4); mx=t.nodes.new('ShaderNodeMixRGB'); mx.inputs[0].default_value=.30; L(t,mp.outputs[0],mx.inputs[1]); L(t,b.outputs['Color'],mx.inputs[2]); L(t,mx.outputs[0],v.inputs['Vector'])
    fm=t.nodes.new('ShaderNodeMath'); fm.operation='MULTIPLY'; L(t,plage(t,v.outputs['Distance'],0,.022,.85,0),fm.inputs[0]); L(t,plage(t,bruit(t,1.7,3).outputs[0],.50,.62,0,1),fm.inputs[1]); fente=fm.outputs[0]; k=mixc(t,fente,k,(.075,.040,.018)); k=mixc(t,plage(t,bruit(t,1.3,5).outputs[0],.60,.74,0,.55),k,(.16,.17,.060)); L(t,creuse(t,k,.40,.86,(.085,.048,.020)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.62; bosse(t,p,plage(t,fente,0,.8,1,0),.5,.03,None); return m
def matieres_orq():
    """les mêmes outils, d'autres matières : pierre noire, bois brut, peaux, os et boue"""
    X.orque=True; X.mur=m_mur('moellon',(.150,.128,.105),(.255,.220,.180),.62,.38,(.045,.036,.028),.8); X.mur2=m_mur('moellon2',(.120,.102,.085),(.200,.172,.142),.80,.46,(.036,.030,.022),1.); X.blanc=X.creme=varie(m_os(),.20); X.claveau=X.blanc; X.pave=varie(m_enduit('pavn',(.235,.200,.160)),.30,.012,.2); X.pave2=varie(m_enduit('pavn2',(.30,.255,.200)),.24); X.brute=varie(m_enduit('brutn',(.22,.185,.145)),.30)
    X.sable=m_uni('boue',(.180,.112,.062),.92,0,.42,2.2); X.roche=m_roche('rocn',(.190,.165,.138),part=.35); X.nue=m_roche('nun',(.21,.180,.150),part=.2); X.peau=m_peau('peau'); X.peau2=m_peau('peau2',(.215,.125,.070),1.6); X.peinte=m_peau('peinte',(.33,.200,.105),1.3,(.012,.075,.40)); X.ferbrut=m_uni('ferbrut',(.115,.105,.100),.52,1,.5,6); X.rouille=m_uni('rouille',(.20,.085,.035),.7,.6,.4,6); X.dore=m_uni('cuivre',(.55,.265,.10),.42,1,.35,5); X.faite=X.ferbrut
    X.osse=X.blanc; X.pieu=varie(m_bois('pieu',(.185,.105,.056)),.40); X.poutre=m_bois('poutre',(.120,.066,.034)); X.planche=varie(m_bois('planche',(.155,.086,.044)),.36); X.boisc2=varie(m_bois('boisc2',(.245,.145,.075)),.32); X.viande=m_uni('viande',(.36,.050,.030),.45,0,.45,7); X.statue=X.blanc; X.mousse_=F('mou',(.045,.085,.018),(.090,.140,.030),(.160,.215,.055)); X.equipe=list(X.equipe)+[X.peinte]
    X.pied_=m_uni('pied_',(.62,.54,.40),.7,0,.25,5); X.feuv=m_feu('feuv',((.75,1.0,.35),(.25,.95,.10),(.05,.60,.05),(.01,.22,.03))); X.soupe=m_uni('soupe',(.16,.26,.035),.25,0,.5,9); X.vase_=m_uni('vase_',(.085,.062,.034),.18,0,.4,3)
    for n_,c1,c2 in(('chap',(.42,.075,.030),(.78,.62,.42)),('chap2',(.36,.20,.060),(.62,.46,.22))):
        m,t,p=nt(n_); v=t.nodes.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=9; L(t,t.nodes.new('ShaderNodeTexCoord').outputs['Object'],v.inputs['Vector']); L(t,mixc(t,plage(t,v.outputs['Distance'],.16,.24,1,0),mixc(t,plage(t,bruit(t,5,5).outputs[0],.35,.70,0,.6),c1,tuple(x*.45 for x in c1)),c2),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.42; setattr(X,n_,m)
# ---- l'os
def defense_(a,b,fleche=(0,0,.4),r=.16,mat=None,n=12,pointe_=.96):
    """une côte ou une défense de géant : du pied a à la pointe b, bombée de `fleche`"""
    a,b,f=V(a),V(b),V(fleche); P=[a.lerp(b,s)+f*(4*s*(1-s)) for s in np.linspace(0,1,n)]; return tube('def',P,lambda u:r*(1.0-pointe_*u**1.6)*(1+.05*sin(u*31)),mat or X.osse,res=4)
def corne(p,sens,l=1.,r=.12,mat=None):
    """une corne torse : part vers sens, se relève"""
    p=V(p); d=V(sens).normalized(); P=[p+d*l*(s*.95-.25*s*s)+V((0,0,l*.62*s**2)) for s in np.linspace(0,1,12)]; return tube('cor',P,lambda u:r*(1.06-1.02*u)*(1+.07*sin(u*44)),mat or X.osse,res=4)
_CR={}
def crane_mesh():
    """un crâne de bête géante, sculpté par calcul : boîte haute, arcades, orbites vides, nez creux, pommettes, mâchoire du haut ; largeur 1, face -Y, 0 au milieu de la gueule"""
    if 'c' in _CR: return _CR['c']
    from skimage.measure import marching_cubes; e=.024; ax=[np.arange(a,b,e) for a,b in((-.68,.68),(-.95,.80),(-.42,.95))]; Xg,Yg,Zg=np.meshgrid(*ax,indexing='ij'); f=np.full(Xg.shape,9.); Q=(np.abs(Xg),-Yg,Zg)
    def ell(c,r,inc=0.,lac=0.):
        a,b,z=Q[0]-c[0],Q[1]-c[1],Q[2]-c[2]; ci,si=cos(inc*pi/180),sin(inc*pi/180); b,z=b*ci+z*si,-b*si+z*ci; cl,sl=cos(lac*pi/180),sin(lac*pi/180); a,b=a*cl+b*sl,-a*sl+b*cl; return (np.sqrt((a/r[0])**2+(b/r[1])**2+(z/r[2])**2)-1)*min(r)
    def plus(c,r,k=.10,**o): nonlocal f; g=ell(c,r,**o); h=np.maximum(k-np.abs(f-g),0)/k; f=np.minimum(f,g)-h*h*k*.25
    def moins(c,r,k=.05,**o): nonlocal f; g=-ell(c,r,**o); h=np.maximum(k-np.abs(f-g),0)/k; f=np.maximum(f,g)+h*h*k*.25
    plus((0,-.18,.44),(.42,.50,.36),.01); plus((0,.10,.62),(.26,.40,.14),.12); plus((0,.48,.24),(.27,.44,.20),.16); plus((0,.70,.14),(.23,.22,.15),.12)      # boîte, crête, museau
    plus((.27,.34,.47),(.19,.15,.075),.08,inc=-6,lac=-22); plus((.36,.22,.20),(.12,.24,.085),.09,lac=18); plus((.25,.40,.06),(.075,.30,.085),.08)                    # arcades, pommettes, os de la mâchoire
    moins((.225,.44,.33),(.135,.20,.110),.05,lac=-16); moins((.075,.90,.25),(.060,.16,.085),.04,inc=20,lac=6); moins((.40,-.05,.20),(.10,.22,.13),.08); moins((0,.30,-.10),(.16,.56,.13),.06)      # orbites, nez, tempes, palais
    b=np.array([[perlin.noise(V((x*5,y*5,z*5)))*.012 for z in ax[2][::3]] for x in ax[0][::3] for y in ax[1][::3]]).reshape(len(ax[0][::3]),len(ax[1][::3]),-1); from scipy.ndimage import zoom; f=f+zoom(b,[a/b_ for a,b_ in zip(f.shape,b.shape)],order=1)
    vs,fs,_,_=marching_cubes(f,0,spacing=(e,)*3); vs=vs+[a[0] for a in ax]; me=bpy.data.meshes.new('crane'); me.from_pydata([tuple(v) for v in vs],[],[tuple(int(i) for i in t[::-1]) for t in fs]); me.materials.append(X.osse); [setattr(q,'use_smooth',True) for q in me.polygons]; me.use_fake_user=True; _CR['c']=me; return me
def crane_g(p,s=1.,a=0,cornes=1.,yeux=False,pen=0.,dents=True):
    o=bpy.data.objects.new('crane',crane_mesh()); bpy.context.collection.objects.link(o); O=[o]
    if dents: O+=[defense_((k*.20,-.80,.02),(k*.24,-.86,-.36),(k*.03,-.10,0),.055,n=8) for k in(-1,1)]+[defense_((k*x,y,.0),(k*x,y-.02,-.12-.04*(i%2)),(0,0,0),.032,n=5) for i,(x,y) in enumerate(((.07,-.88),(.14,-.86),(.25,-.66),(.28,-.52),(.30,-.38))) for k in(-1,1)]
    if cornes: O+=[tube('cor',[(k*(.30+.62*cornes*sin(u*1.9)),.02-.34*u*cornes,.62+cornes*(.10*u+.78*u**2.2)) for u in np.linspace(0,1,14)],lambda u:.115*(1.08-1.02*u)*(1+.06*sin(u*60)),X.osse,res=4) for k in(-1,1)]
    if yeux: O+=[x for k in(-1,1) for x in spheres([(k*.215,-.36,.33)],.075,X.braise)]
    if pen: penche(O,(0,0,0),'X',pen)
    return ici(O,p,a,s)
# ---- le bois
def pieux(P,h=1.6,r=.115,ferme=False,sang=True):
    """une palissade : rondins appointés, serrés, tous un peu différents, tenus par deux liens"""
    O=[]; Q=[V((*q,0)) for q in P]; Q+=[Q[0]] if ferme else []; g=[]
    for a,b in zip(Q,Q[1:]):
        m=max(1,round((b-a).length/(r*1.92)))
        for i in range(m+(0 if ferme else 1)):
            q=a.lerp(b,i/m); H=h*U(.90,1.10); k=r*U(.86,1.08); t=V((U(-.05,.05),U(-.05,.05),0)); O.append(tube('pieu',[q,q+V((0,0,H*.5))+t*.5,q+V((0,0,H-k*2.4))+t],k,X.pieu,res=3)); O.append(tube('bout',[q+V((0,0,H-k*2.45))+t,q+V((0,0,H+k*.6))+t*1.1],lambda u,k=k:k*(1-u*.93),X.aubier2 if hasattr(X,'aubier2') else X.boisc2,res=3))
        d=(b-a).normalized(); no=V((d.y,-d.x,0))
        for z in(.34,.72): O+=[tube('lien',[a+no*r*s+V((0,0,h*z)),a.lerp(b,.5)+no*r*1.08*s+V((0,0,h*z-.03)),b+no*r*s+V((0,0,h*z))],.034,X.corde,res=2) for s in(-1,1)]
    return O
def herse(P,l=.95,r=.055):
    """des pieux croisés tournés vers l'ennemi"""
    return [tube('pic',[V((x,y,0))-V((cos(a),sin(a),0))*.14,V((x,y,0))+V((cos(a),sin(a),0))*l*.72+V((0,0,l*.72))],lambda u:r*(1.05-.92*u**3),X.boisc2,res=2) for x,y,a in P]
def poteau(p,h,r=.12,pen=(0,0)): p=V(p); return [tube('pot',[p,p+V((pen[0],pen[1],h))],lambda u:r*(1.12-.22*u),X.pieu,res=3)]
def ligature(p,r,n=4,axe=(0,0,1)): p=V(p); return [tube('lig',[p+V((r*cos(tau*i/12),r*sin(tau*i/12),.045*(k-n/2))) for i in range(13)],.026,X.corde,res=2) for k in range(n)]
def plateforme(x0,x1,y0,y1,z,ep=.09): n=max(3,round((x1-x0)/.24)); return [amas('plf',[((x0+(i+.5)*(x1-x0)/n,(y0+y1)/2+U(-.05,.05),z),((x1-x0)/n/2-.012,(y1-y0)/2+U(-.02,.06),ep/2),U(-.012,.012)) for i in range(n)],X.planche,.012)]+[tube('sol',[(x0-.1,y,z-ep*.9),(x1+.1,y,z-ep*.9)],.065,X.pieu,res=2) for y in(y0+.15,y1-.15)]
def echelle_(p,h,a=0,l=.42): return ici([tube('mon',[(k*l/2,0,0),(k*l/2,.22,h)],.038,X.pieu,res=2) for k in(-1,1)]+[tube('bar',[(-l/2-.04,.22*t,h*t),(l/2+.04,.22*t,h*t)],.026,X.boisc2,res=2) for t in np.linspace(.12,.94,max(3,int(h/.28)))],p,a)
# ---- la peau
def tente(p,r,h,a=0,porte=.62,mats=8,mat=None,bande=True,os_=False):
    """une hutte : peaux tendues sur des perches qui se croisent au sommet, bas froncé, entrée sombre, bande peinte aux couleurs du camp"""
    n=64; m=16; fn=[]; mat=mat or X.peau
    for j in range(m+1):
        t=j/m; l=[]
        for i in range(n):
            b=tau*i/n; k=abs(sin(b*mats/2)); rr=r*((1-t)**1.12*.93+.07)*(1-.085*sin(pi*min(1,t*1.15))*(k**.6))*(1+.03*sin(b*3+1)); rr*=1+.05*(1-t)**8*sin(b*mats*2); l.append((rr*sin(b),-rr*cos(b),h*t))
        fn.append(l)
    vs=[q for l in fn for q in l]; fs=[];mi=[]
    for j in range(m):
        for i in range(n):
            q=((i+.5)/n*tau+pi)%tau-pi; z=(j+.5)/m*h; larg=porte*.5*(1-z/(max(porte,.01)*2.1))/max(.2,r*(1-z/h))
            if porte and abs(q)<larg and z<porte*2.0: continue
            fs.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)); mi.append(1 if bande and j in(5,6,7) else 0)
    o=objet('tente',vs,fs,mat); o.data.materials.append(X.peinte); o.data.polygons.foreach_set('material_index',mi); e=o.modifiers.new('e','SOLIDIFY'); e.thickness=.05; e.offset=-1; O=[o]
    for i in range(mats): b=tau*(i+.5)/mats; O.append(tube('per',[(r*1.02*sin(b),-r*1.02*cos(b),-.05),(r*.10*sin(b),-r*.10*cos(b),h*.985),(-r*.16*sin(b),r*.16*cos(b),h*1.20+.10*(i%3))],.036 if not os_ else lambda u:.075*(1.1-.7*u),X.pieu if not os_ else X.osse,res=2))
    if porte: O+=[tube('mon',[(k*porte*.52,-r*1.0,0),(k*porte*.40,-r*.84,porte*1.0),(0,-r*.60,porte*2.02)],.045,X.osse,res=3) for k in(-1,1)]+[cyl('noir',(0,0,.01),r*.88,r*.80,.02,X.noir,24)]
    return ici(O+ligature((0,0,h*.97),r*.115,3),p,a)
def toile_peau(A,B,C,D,creux=.22,mat=None,nx=16,ny=10,frange=True):
    """une peau tendue entre quatre points, qui pend au milieu, bord déchiqueté"""
    A,B,C,D=map(V,(A,B,C,D)); vs=[]
    for j in range(ny+1):
        for i in range(nx+1): u,v=i/nx,j/ny; p=A.lerp(B,u).lerp(D.lerp(C,u),v); p.z-=creux*4*u*(1-u)*.5+creux*4*v*(1-v)*.5+.03*sin(u*19+v*7); vs.append(tuple(p))
    fs=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]
    if frange:
        k=len(vs)
        for i in range(nx): a,b=V(vs[i]),V(vs[i+1]); vs.append(tuple(a.lerp(b,U(.3,.7))+V((0,0,-U(.10,.30))))); fs.append((i,k+i,i+1))
    o=objet('toile',vs,fs,mat or X.peau); e=o.modifiers.new('e','SOLIDIFY'); e.thickness=.035; return [o]
def grande_halle(x0,x1,y0,y1,z0,h,cotes=7,mat=None,bandes=(1,4)):
    """la halle : une carène de peaux cousues sur des côtes de géant qui se croisent au faîte"""
    n=(cotes-1)*6; m=30; cx=(x0+x1)/2; w=(x1-x0)/2; vs=[];mi=[]; pr=lambda s:(cx+w*(abs(1-2*s)**.80)*(1 if s>.5 else -1)*(1.0),z0+h*(1-abs(1-2*s)**1.9))
    for i in range(n+1):
        y=y0+(y1-y0)*i/n; k=abs(sin(pi*i/6)); fl=1-.10*(2*i/n-1)**2
        for j in range(m+1): s=j/m; a,z=pr(s); sag=.085*k*sin(pi*s)**.4; vs.append((cx+(a-cx)*(1-sag*.7)*fl,y,z0+(z-z0)*(1-sag)*fl+.10*(2*i/n-1)**2*sin(pi*s)))
    fs=[]
    for i in range(n):
        for j in range(m): fs.append((i*(m+1)+j,i*(m+1)+j+1,(i+1)*(m+1)+j+1,(i+1)*(m+1)+j)); mi.append(1 if i//6 in bandes else 0)
    o=objet('halle',vs,fs,mat or X.peau); o.data.materials.append(X.peinte); o.data.polygons.foreach_set('material_index',mi); e=o.modifiers.new('e','SOLIDIFY'); e.thickness=.05; O=[o]
    for c in range(cotes):
        y=y0+(y1-y0)*c/(cotes-1); fl=1-.10*(2*c/(cotes-1)-1)**2; dz=.10*(2*c/(cotes-1)-1)**2
        for k in(-1,1):   # deux côtes qui se croisent et dépassent au sommet
            P=[]
            for s in np.linspace(0,.5,12): a,z=pr(s); P.append((cx+k*(cx-a)*fl*1.035,y,z0+(z-z0)*fl+dz*sin(pi*s)+.05))
            P+=[(cx-k*.20,y,z0+h*fl+dz+.22),(cx-k*.42,y,z0+h*fl+dz+.52)]; O.append(tube('cote',P,lambda u:.125*(1.12-.86*u**2.2)*(1+.04*sin(u*40)),X.osse,res=3))
        O+=[x for x in penche(ligature((0,0,0),.15,4),(cx,y,z0+h*fl+dz+.08),'X',G)]
    return O
# ---- le reste du camp
def totem(p,h=2.4,a=0,s=1.):
    """un mât sculpté : trois gueules empilées, cornes, plumes et bande du camp"""
    O=[tube('tot',[(0,0,0),(0,0,h)],lambda u:.20*(1.1-.22*u),X.pieu,res=4)]
    for i in range(3):
        z=h*(.20+.27*i); O+=[boite('front',-.21,.21,-.27,.0,z+.17,z+.27,X.boisc2,.04),boite('nez',-.06,.06,-.34,-.1,z+.02,z+.19,X.boisc2,.03),boite('gueule',-.16,.16,-.235,-.1,z-.12,z-.02,X.noir,.02)]+[boite('oeil',k*.115-.05,k*.115+.05,-.235,-.1,z+.08,z+.15,X.drap if i%2==0 else X.braise,.015) for k in(-1,1)]+[defense_((k*.10,-.24,z-.13),(k*.13,-.29,z+.04),(k*.02,-.04,0),.028,n=6) for k in(-1,1)]
    O+=[corne((k*.15,0,h*.93),(k,0,.1),.62,.075) for k in(-1,1)]+[rond('tb',(0,0,h*z),[(.215,0),(.225,.02),(.225,.10),(.215,.12)],X.drap,16) for z in(.09,.985)]; return ici(O+crane_g((0,-.04,h+.02),.34,0,0,dents=False),p,a,s)
def marmite(p,s=1.,feu=True):
    O=[rond('mar',(0,0,.30),[(.02,0),(.24,.04),(.36,.18),(.38,.34),(.33,.46),(.37,.50),(.40,.53),(.36,.55),(.30,.50),(.30,.44)],X.ferbrut,26),cyl('sou',(0,0,.74),.31,.31,.012,X.soupe if hasattr(X,'soupe') else X.brin,20)]+[tube('tre',[(.62*cos(a),.62*sin(a),0),(0,0,1.62)],.040,X.pieu,res=2) for a in(.4,2.5,4.6)]+[tube('cha',[(0,0,1.55),(0,0,.95)],.018,X.ferbrut,res=1)]+[tube('ans',[(-.35,0,.82),(0,0,.98),(.35,0,.82)],.020,X.ferbrut,res=2)]+ligature((0,0,1.52),.09,3)
    return ici(O+(braises((0,0,.05),.34,16,.07)+flammes((0,0,.02),.32,.46,12) if feu else [])+[roc((.52*cos(tau*i/9),.52*sin(tau*i/9),.05),(.12,.10,.09),2100+i) for i in range(9)],p,U(0,6),s)
def feu_camp(p,s=1.): return ici([tube('bu',[(.52*cos(a),.52*sin(a),.02),(0,0,.50)],.065,X.pieu,res=2) for a in np.linspace(0,tau,8)[:-1]]+braises((0,0,.04),.34,18,.075)+flammes((0,0,.05),.34,1.15,16)+[roc((.66*cos(tau*i/11),.66*sin(tau*i/11),.05),(.13,.11,.10),2200+i) for i in range(11)],p,0,s)
def sechoir(p,a=0,l=1.5):
    """la viande et les peaux sèchent"""
    O=[x for k in(-1,1) for x in(tube('sx',[(k*l/2,-.24,0),(k*l/2,.04,1.28)],.038,X.pieu,res=2),tube('sx',[(k*l/2,.24,0),(k*l/2,-.04,1.28)],.038,X.pieu,res=2))]+[tube('sb',[(-l/2-.12,0,1.20),(l/2+.12,0,1.20)],.034,X.pieu,res=2)]
    for i in range(int(l/.26)): x=-l/2+.20+i*.26; h=U(.38,.62); O+=[tube('vi',[(x,0,1.16),(x+U(-.02,.02),U(-.03,.03),1.16-h*.5),(x,0,1.16-h)],lambda u:.045+.055*sin(pi*min(1,u*1.05))**.7,X.viande,res=3),tube('osv',[(x,0,1.16-h),(x,0,1.10-h)],.020,X.osse,res=2)]
    return ici(O,p,a)
def tas_cranes(p,n=7,r=.36,g=0): return ici([o for i in range(n) for o in crane_g((r*.9*(i%4-1.5)/2*U(.8,1.1),U(-r,r)*.5,.16*(i//4)),.30*U(.85,1.1),U(-.7,.7),0,dents=False)],p)
def bouclier_o(p,r=.30,a=0): return ici(penche([rond('bo',(0,0,0),[(r,0),(r,.04),(.001,.06)],X.planche,20),rond('bc',(0,0,0),[(r*1.08,-.01),(r*1.08,.05),(r*.94,.055)],X.ferbrut,20),rond('bu',(0,0,.04),[(r*.34,0),(r*.26,.06),(.001,.10)],X.ferbrut,14)]+[boite('gr',x-.026,x+.026,-r*.62,r*.62,.045,.066,X.drap,.004) for x in(-r*.5,r*.5)],(0,0,0),'X',G),p,a)
def tambour(p,s=1.): return ici([rond('tam',(0,0,.0),[(.26,0),(.34,.16),(.36,.34),(.31,.52)],X.boisc2,22),cyl('tap',(0,0,.52),.32,.31,.03,X.peau2,22)]+[tube('tac',[(.30*cos(b),.30*sin(b),.52),(.27*cos(b+.3),.27*sin(b+.3),.02)],.012,X.corde,res=1) for b in np.linspace(0,tau,13)[:-1]]+[rond('tar',(0,0,.44),[(.335,0),(.35,.02),(.35,.08),(.33,.10)],X.drap,22)],p,0,s)
def etendard_o(p,h=2.2,a=0,l=.62):
    """la perche du clan : traverse, bannière griffée, crâne et queues de crin"""
    f=lambda x,z:(x,.05*sin(x*8+z*4),z-(.16*abs(sin(x*13)) if z<-h*.40 else 0)); o=onde('eto',l,h*.46,X.drap,f,14,12); O=[o,tube('per',[(0,.05,0),(0,.05,h)],.042,X.pieu,res=2),tube('tra',[(-l*.62,.02,h*.86),(l*.62,.02,h*.86)],.032,X.osse,res=2)]; o.matrix_basis=M.Translation((0,0,h*.85))
    O+=[tube('gri',[(x-.05,-.075,h*.76),(x+.01,-.085,h*.66),(x+.05,-.075,h*.54)],lambda u:.024*sin(pi*(.12+.8*u)),X.osse,res=2) for x in(-.15,0,.15)]+[brins(10,.03,.34,.6,X.mousse_,.02,.2,(k*l*.60,.02,h*.86-.34)) for k in(-1,1)][:0]
    return ici(O+crane_g((0,0,h-.02),.30,0,1.,dents=False),p,a)
def mousse_au_sol(P,g=0): return verdure(P,.07,.18)
def marais(P): return [o for x,y,r in P for o in (cyl('mare',(x,y,.004),r,r*.97,.012,X.vase_ if hasattr(X,'vase_') else X.eau,28),)]
P2=(11.0,11.4,5.2,7.1); P3=(15.4,14.0,7.2,8.6)
def guet(p,h=3.6,l=.85,a=0,toit=True):
    """une tour de guet de rondins : quatre pieds croisillonnés, plate-forme, garde-corps de boucliers, toit de peau"""
    O=[]
    for sx in(-1,1):
        for sy in(-1,1): O+=[tube('pied',[(sx*l*1.18,sy*l*1.18,0),(sx*l*.86,sy*l*.86,h+1.55)],lambda u:.115*(1.1-.25*u),X.pieu,res=3)]
    for i,(z0,z1) in enumerate(((.25,h*.52),(h*.52,h*.96))):
        e=lambda z:l*(1.18-.32*z/(h+1.55))
        for k in(-1,1): O+=[tube('cx',[(-e(z0),k*e(z0),z0),(e(z1),k*e(z1),z1)],.048,X.pieu,res=2),tube('cx',[(e(z0),k*e(z0),z0),(-e(z1),k*e(z1),z1)],.048,X.pieu,res=2),tube('cx',[(k*e(z0),-e(z0),z0),(k*e(z1),e(z1),z1)],.048,X.pieu,res=2),tube('cx',[(k*e(z0),e(z0),z0),(k*e(z1),-e(z1),z1)],.048,X.pieu,res=2)]
    q=l*1.12; O+=plateforme(-q,q,-q,q,h)+[boite('gc',-q,q,-q-.03,-q+.05,h+.05,h+.12,X.planche,.01)]
    for k in(-1,1): O+=[tube('ml',[(k*q,-q,h+.52),(k*q,q,h+.52)],.042,X.pieu,res=2),tube('ml',[(-q,k*q,h+.52),(q,k*q,h+.52)],.042,X.pieu,res=2)]
    O+=bouclier_o((-.38,-q-.07,h+.32),.27)+bouclier_o((.38,-q-.07,h+.32),.27)+bouclier_o((q+.07,-.38,h+.32),.27,G)+bouclier_o((q+.07,.38,h+.32),.27,G)
    if toit:
        T_=h+1.5; n=4; c=[(-q*1.05,-q*1.05,T_),(q*1.05,-q*1.05,T_),(q*1.05,q*1.05,T_),(-q*1.05,q*1.05,T_)]; s=(0,0,T_+1.0)
        for i in range(4): O+=toile_peau(c[i],c[(i+1)%4],s,s,.10,X.peau if i%2 else X.peinte)
        O+=[tube('ar',[c[i],s,(-c[i][0]*.12,-c[i][1]*.12,T_+1.32)],.045,X.pieu,res=2) for i in range(4)]
    return ici(O,p,a)
def centre_ville():
    """le Grand Crâne : une halle de côtes et de peaux sur son rocher, dont l'entrée est la gueule d'une bête géante"""
    graine(511); O=terre_battue(autour(6.5,6.5,.45,21),.72); H=.95
    # le rocher et la halle
    O+=[boite('soc',-2.85,2.85,-.75,4.35,0,H,X.mur,.10)]+[roc((x,y,U(.10,.34)),(U(.42,.70),U(.38,.60),U(.40,.66)),1700+i) for i,(x,y) in enumerate([(-2.95,-.8),(-3.05,.4),(-3.1,1.5),(-3.0,2.7),(-2.9,3.9),(2.95,-.8),(3.1,.3),(3.05,1.5),(3.1,2.6),(2.95,3.8),(-2.1,-.95),(2.1,-.95),(-1.0,4.5),(1.0,4.5),(2.2,4.5)])]
    O+=grande_halle(-2.55,2.55,-.45,4.25,H,3.75,7)
    # la façade : planches, portes de fer, le crâne et ses deux grandes défenses
    f=[]; 
    for i in range(18): x=-2.2+4.4*(i+.5)/18; h=3.35*(1-abs(x/2.45)**2.2); f.append(((x,-.42,H+h/2),(.112,.06,h/2),0)) if abs(x)>.62 else f.append(((x,-.42,H+1.75+(h-1.75)/2),(.112,.06,(h-1.75)/2),0))
    O+=[amas('fac',f,X.planche,.015),boite('trou',-.62,.62,-.30,-.2,H,H+1.8,X.noir,0)]+[tube('tv',[(-2.05,-.52,H+z),(2.05,-.52,H+z)],.055,X.pieu,res=2) for z in(1.80,)]
    O+=[amas('vt',[((k*.31,-.50,H+.86),(.29,.035,.86),0)],X.planche,.01) for k in(-1,1)]+[boite('fr',-.60,.60,-.56,-.52,H+z,H+z+.09,X.ferbrut,.01) for z in(.30,1.25)]+spheres([(k*x,-.57,H+z+.045) for k in(-1,1) for x in(.12,.30,.48) for z in(.30,1.25)],.030,X.fer)
    O+=crane_g((0,-1.00,H+2.35),2.15,0,1.0,True,.10)
    O+=[defense_((k*1.62,-1.75,0),(k*.62,-2.35,3.05),(k*.62,-.25,.20),.235) for k in(-1,1)]+[x for k in(-1,1) for x in ligature((k*1.60,-1.78,.34),.265,5)]+[defense_((k*2.35,-1.35,0),(k*1.95,-1.95,2.05),(k*.42,-.20,.10),.165) for k in(-1,1)]
    O+=plateforme(-1.15,1.15,-1.75,-.45,H-.02)+[amas('ramp',[((0,-1.82-.30*i,H-.10-.155*i),(1.05,.165,.07),U(-.02,.02)) for i in range(6)],X.pieu,.03)]
    for k in(-1,1): O+=ici(fanion(.52,1.55),(k*1.42,-.58,H+2.05))
    O+=flanc([x for y in(-.0,1.35,2.7) for x in bouclier_o((y+.45,-.10,.62),.30)],2.90,0)
    # la tour de guet, à gauche ; la hutte du chef, à droite ; l'auvent des trophées
    O+=guet((-4.25,-1.35,0),3.75,.82)+echelle_((-3.95,-2.55,0),3.7,0)
    O+=tente((4.75,1.95,0),1.28,2.75,-TOUR*.6+.55,.62,9)+tente((-4.55,2.35,0),1.12,2.35,.3,.55,8,X.peau2)
    O+=toile_peau((3.05,-1.15,1.95),(3.05,.35,1.95),(4.65,.25,1.35),(4.65,-1.25,1.35),.16,X.peinte)+poteau((4.62,-1.22,0),1.42,.06)+poteau((4.62,.22,0),1.42,.06)+tas_cranes((3.75,-.35,0),6,.40)+tonneau((3.45,-1.05,0),.22,.56)+caisse((4.15,-1.0,0),.42,.3)
    # l'enceinte de pieux, derrière et sur les côtés
    O+=pieux([(-5.65,.6),(-5.55,3.4),(-4.2,5.0),(-1.6,5.55),(1.6,5.55),(4.3,5.0),(5.7,3.7)],1.75,.135)+pieux([(-5.75,-1.0),(-5.35,-2.6)],1.45,.125)+herse([(5.95,2.7,-.2),(6.05,1.6,-.1),(6.0,.6,-.3),(-5.95,-.1,3.1),(-5.25,-3.35,3.7),(-4.6,-4.15,3.9)],1.05)
    # la place : le grand feu, la marmite, les totems, le séchoir, les tambours
    O+=feu_camp((0,-4.55,0),1.12)+marmite((3.05,-3.35,0),1.05)+totem((-2.05,-3.15,0),2.35,.12)+totem((2.05,-2.95,0),2.35,-.12)+sechoir((-3.95,-4.05,0),.35,1.55)+tambour((4.55,-3.05,0),1.05)+tambour((4.95,-2.45,0),.8)
    for x,y,a in((-1.45,-5.75,.12),(1.45,-5.75,-.12)): O+=etendard_o((x,y,0),2.25,a)
    O+=drapeau((-4.25,-1.35,4.9),2.0,1.25,.55,-TOUR+.12)+drapeau((2.75,4.1,.9),4.6,1.35,.58,-TOUR+.10)
    O+=[roc((x,y,.05),(s,s*.85,s*.7),1800+i) for i,(x,y,s) in enumerate([(-5.6,-4.2,.34),(-2.9,-5.6,.26),(3.3,-5.35,.30),(5.35,-4.1,.36),(6.05,-.6,.30),(-6.1,2.0,.34),(5.0,-5.0,.20),(-4.9,-5.0,.22)])]
    O+=dallage(lambda x,y:.85 if abs(x)<1.2 and -6.1<y<-2.9 and math.hypot(x,y+4.55)>.95 else 0,-2,2,-6.3,-2.8,.46,X.pave,.03)
    return O+verdure(bord(5.9,5.9,85,.88,1.06,lambda x,y:abs(x)<1.6 and y<-3,21),.09,.22)
PLANS_ORQUES={'centre-ville':(centre_ville,17.4,16.2,7.6,9.6)}
