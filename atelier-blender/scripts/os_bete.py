# os_bete.py : le crâne de bête des Gorvaks, sculpté par calcul (boîte, arcades, pommettes ajourées, nez creux, dents, cornes annelées).
# Repère : largeur 1, le museau vers -Y, le dessus vers +Z, 0 au milieu de la gueule.
import bpy,os,random,numpy as np
from math import sin,cos,pi
from mathutils import Vector as V,Matrix as M
S=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); _F={}
def matiere_os(nom='os-vieux',c=(.50,.415,.285)):
    from tenues import nt,L,bruitr,ramp,mixc,plage,usure,creuse,relief
    m,t,p=nt(nom); q=lambda f:tuple(min(1,x*f) for x in c); n=bruitr(t,11,5,rug=.65); k=ramp(t,n,[(.26,q(.60)),(.50,c),(.74,(min(1,c[0]*1.30),min(1,c[1]*1.32),min(1,c[2]*1.42)))]); k=mixc(t,plage(t,bruitr(t,46,4,rug=.7),.56,.74,0,.55),k,(c[0]*.42,c[1]*.34,c[2]*.26))
    g=t.nodes.new('ShaderNodeNewGeometry'); k=mixc(t,plage(t,g.outputs['Pointiness'],.40,.495,.90,0),k,(c[0]*.17,c[1]*.12,c[2]*.09)); k=usure(t,k,(min(1,c[0]*1.55),min(1,c[1]*1.60),min(1,c[2]*1.75)),.55,.51,.57); L(t,creuse(t,k,.035,.85,(c[0]*.09,c[1]*.065,c[2]*.05)),p.inputs['Base Color'])
    L(t,plage(t,n,.3,.7,.72,.48),p.inputs['Roughness']); p.inputs['Specular IOR Level'].default_value=.30; relief(t,p,(bruitr(t,60,4,(1,1,.4),.7),.40,.0016),(bruitr(t,150,2),.25,.0006)); return m
def forme(creux=None,pas=.020,cle='c'):
    """la boîte et le museau ; creux : (centre, rayons) de la tête qui le porte en casque"""
    if cle in _F: return _F[cle]
    from skimage.measure import marching_cubes; from scipy.ndimage import gaussian_filter
    ax=[np.arange(a,b,pas) for a,b in((-.70,.70),(-1.36,.82),(-.44,.92))]; X,Y,Z=np.meshgrid(*ax,indexing='ij'); X=np.abs(X); Y=-Y; f=np.full(X.shape,9.)
    def ell(c,r,inc=0.,lac=0.):
        a,b,z=X-c[0],Y-c[1],Z-c[2]; ci,si=cos(inc*pi/180),sin(inc*pi/180); b,z=b*ci+z*si,-b*si+z*ci; cl,sl=cos(lac*pi/180),sin(lac*pi/180); a,b=a*cl+b*sl,-a*sl+b*cl; return (np.sqrt((a/r[0])**2+(b/r[1])**2+(z/r[2])**2)-1)*min(r)
    def caps(a,b,r0,r1):
        a,b=np.array(a,float),np.array(b,float); d=b-a; u=((X-a[0])*d[0]+(Y-a[1])*d[1]+(Z-a[2])*d[2])/(d@d); u=np.clip(u,0,1); return np.sqrt((X-a[0]-u*d[0])**2+(Y-a[1]-u*d[1])**2+(Z-a[2]-u*d[2])**2)-(r0+(r1-r0)*u)
    def plus(g,k=.08): nonlocal f; h=np.maximum(k-np.abs(f-g),0)/k; f=np.minimum(f,g)-h*h*k*.25
    def moins(g,k=.04): nonlocal f; g=-g; h=np.maximum(k-np.abs(f-g),0)/k; f=np.maximum(f,g)+h*h*k*.25
    plus(ell((0,-.24,.40),(.385,.46,.33))); plus(ell((0,.12,.50),(.27,.36,.20)),.12); plus(caps((0,.30,.40),(0,1.10,.10),.175,.115),.14); plus(caps((.085,.42,.26),(.080,1.12,.02),.135,.085),.08)           # boîte, front, chanfrein, mâchoire du haut
    plus(caps((.13,.30,.62),(.36,.16,.50),.060,.060),.07); plus(caps((.36,.16,.50),(.39,.04,.34),.058,.050),.05); plus(caps((.205,.52,.22),(.42,.18,.20),.075,.062),.07); plus(caps((.42,.18,.20),(.41,-.16,.23),.054,.046),.05); plus(caps((.41,-.16,.23),(.31,-.42,.26),.046,.060),.08)   # arcade, montant, pommette, arc jusqu'à la tempe
    plus(caps((0,-.62,.62),(0,.02,.70),.045,.030),.10); plus(caps((0,-.66,.42),(.34,-.52,.34),.055,.045),.08); plus(caps((.060,1.08,.055),(.105,1.20,.02),.060,.045),.05)     # crête, nuque, bout du museau
    moins(ell((.245,.26,.375),(.135,.150,.125),lac=-24),.04); moins(ell((.18,.18,.36),(.10,.16,.09)),.03); moins(ell((.052,1.10,.170),(.052,.200,.075),inc=22,lac=4),.03); moins(ell((0,1.02,.120),(.075,.16,.050),inc=18),.03)                        # orbites, nez
    moins(ell((.46,-.14,.30),(.115,.24,.17)),.05); moins(ell((0,.55,-.10),(.12,.62,.12)),.05); moins(ell((0,-.30,-.02),(.24,.36,.20)),.06); moins(caps((.205,.50,.36),(.150,.92,.235),.026,.016),.05); moins(caps((0,.10,.735),(0,.98,.315),.010,.006),.03)       # tempes, palais, dessous, sillons du chanfrein, suture
    R=np.random.RandomState(4); n=gaussian_filter(R.randn(*f.shape),3.); n/=n.std(); n2=gaussian_filter(R.randn(*f.shape),1.4); n2/=n2.std(); f=f+n*.0060+n2*.0022
    if creux and len(creux)==2: c,r=creux; g=-ell(c,r); f=np.maximum(f,g); f=np.maximum(f,-(caps(c,(c[0],c[1],c[2]-.8),r[0],r[0])))
    elif creux:   # la tête entre dedans jusqu'aux tempes : un dôme, ouvert dessous de toute la largeur du crâne ; inc : le crâne basculé en arrière sur une tête restée droite
        c,r,inc=creux; b,z=Y-c[1],Z-c[2]; ci,si=cos(inc*pi/180),sin(inc*pi/180); b,z=b*ci-z*si,b*si+z*ci; dome=lambda e:(np.sqrt(((X-c[0])/(r[0]+e))**2+(b/(r[1]+e))**2+(np.maximum(z,0)/(r[2]+e))**2)-1)*min(r)
        plus(np.maximum(np.maximum(dome(.052),-.17-z+n*.012),b-.12),.05); f=np.maximum(f,-dome(0.))   # l'os a partout son épaisseur derrière les orbites
    f=np.concatenate([f],0); vs,fs,_,_=marching_cubes(gaussian_filter(f,.7),0,spacing=(pas,)*3); vs+=[a[0] for a in ax]
    import bmesh; me=bpy.data.meshes.new('os'); me.from_pydata(vs.tolist(),[],[tuple(int(i) for i in t[::-1]) for t in fs]); o=bpy.data.objects.new('os',me); bpy.context.scene.collection.objects.link(o); bm=bmesh.new(); bm.from_mesh(me); seen=set(); gros=[]
    for v in bm.verts:
        if v in seen: continue
        st=[v]; seen.add(v); l=[v]
        while st:
            for e in st.pop().link_edges:
                for w in e.verts:
                    if w not in seen: seen.add(w); st.append(w); l.append(w)
        gros.append(l)
    gros.sort(key=len); [bmesh.ops.delete(bm,geom=l,context='VERTS') for l in gros[:-1]]; bm.to_mesh(me); bm.free()
    d=o.modifiers.new('d','DECIMATE'); d.ratio=.45; dg=bpy.context.evaluated_depsgraph_get(); m2=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); [setattr(q,'use_smooth',True) for q in m2.polygons]; m2.use_fake_user=True; _F[cle]=m2; return m2
def corne(P0,mat,r0,n=30,m=14,annel=.055,torsion=0.,graine=1):
    """une corne le long des points P0 : grosse et annelée à la base, lisse et pointue au bout"""
    from tenues2 import grille; P0=np.array(P0,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P0,axis=0),axis=1))]; s/=s[-1]; from scipy.interpolate import CubicSpline; C=CubicSpline(s,P0); R=random.Random(graine); G=[]; h=np.array([.13,.92,.31]); ph=[R.uniform(0,6.3) for _ in range(3)]
    for i in range(n+1):
        u=i/n; p=C(u); d=C(u,1); d/=np.linalg.norm(d); a=np.cross(d,h); a/=np.linalg.norm(a); b=np.cross(d,a); r=r0*(1-u)**.72*(1-.10*u)+.0006; r*=1+annel*(1-u)**1.2*(sin(u*70+ph[0])*.6+sin(u*41+ph[1])*.6); G.append([tuple(p+(a*cos(t)*(1+.05*sin(3*t+ph[2]))+b*sin(t)*.90)*r) for t in np.linspace(0,2*pi,m+1)[:-1]])
    G=[g+[g[0]] for g in G]; return grille('corne',G,mat)
def crane_bete(mat,mcorne,e=1.,cornes=1.,creux=None,cle='c',incline=0.,dents=True,museau=1.,crocs=1.):
    """les pièces du crâne ; e : sa largeur en mètres ; museau : sa longueur (1 : entier)"""
    from orques import pointe; from tenues import maille; me=forme(creux,cle=cle).copy(); me.materials.clear(); me.materials.append(mat); o=bpy.data.objects.new('crane',me); bpy.context.scene.collection.objects.link(o); O=[o]; R=random.Random(7)
    if dents:
        for s in(1,-1):
            for i in range(6): y=.46+.095*i; O.append(pointe((s*(.146-.008*i),-y,.185-.026*i),(s*.10,-.05,-1),.165*crocs*R.uniform(.85,1.12),.040*crocs**.5,mat,.0))
            O.append(pointe((s*.115,-1.02,.060),(s*.50,-.30,-1),.34*crocs,.052,mat,.55)); O.append(pointe((s*.045,-1.16,.050),(s*.05,-.25,-1),.125,.032,mat,.0))
    if cornes:
        k=cornes
        for s in(1,-1): O.append(corne([(s*.16,.10,.53),(s*.32,.11,.565),(s*(.30+.26*k),.14,.62),(s*(.30+.50*k),.06,.80+.05*k),(s*(.30+.56*k),-.10,.62+.62*k)],mcorne,.092,graine=2+s))
    O=[maille(o) if o.type!='MESH' or o.modifiers else o for o in O]
    if museau!=1.:
        for o in O:
            Q=np.empty(len(o.data.vertices)*3,'f4'); o.data.vertices.foreach_get('co',Q); Q=Q.reshape(-1,3); u=np.clip(-Q[:,1]-.30,0,None); Q[:,1]+=u*(1-museau); o.data.vertices.foreach_set('co',Q.ravel()); o.data.update()
    T_=M.Rotation(incline,4,'X')@M.Scale(e,4); [o.data.transform(T_) for o in O]
    for o in O:
        a=o.data.attributes.get('repos')
        if a: a.data.foreach_set('vector',np.array([v.co for v in o.data.vertices],dtype='f4').ravel())
    return O
if __name__=='__main__':   # un regard : python ossements.py sortie.png
    import sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from tenues import *; from troupe import eclaire; vide(); X=matieres_tenues(); m=matiere_os(); c=matiere_os('corne',(.17,.115,.070)); T0=[(-.62,0,40),(.62,38,0)]
    for x,inc,az in T0:
        for o in crane_bete(m,c,1.,incline=math.radians(inc)): o.data.transform(M.Translation((x*1.35,0,0))@M.Rotation(math.radians(az),4,'Z'))
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=12; sc.cycles.use_denoising=True; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.42,.48,.55,1); w.node_tree.nodes['Background'].inputs[1].default_value=.7; l=bpy.data.lights.new('s','SUN'); l.energy=3.6; l.angle=.05; lo=bpy.data.objects.new('s',l); lo.rotation_euler=(.75,.25,-.5); sc.collection.objects.link(lo)
    ca=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',ca); ca.type='ORTHO'; ca.ortho_scale=3.7; co.location=(0,-6,1.6); co.rotation_euler=(math.radians(78),0,0); sc.collection.objects.link(co); sc.camera=co; sc.render.resolution_x,sc.render.resolution_y=1100,560; sc.view_settings.view_transform='AgX'; sc.render.filepath=sys.argv[1]; bpy.ops.render.render(write_still=True)
