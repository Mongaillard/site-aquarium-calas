# samourais.py : l'armée des Samouraïs, d'après la planche des cinq tenues (atelier-blender/samourais-consignes.md). Lamelles laquées et lacées de rouge, or ciselé, soie du camp brodée de vagues et de cerisiers, gros cordons.
# D'abord les matières et les pièces communes, puis les troupes. Les motifs viennent de samourais_motifs.py, les têtes de visages.py, les cheveux de poils_neufs.py.
from boreens import *; from boreens import _brode; from tenues2 import _tour; from soleil import _joint,_poids; from mages2 import _bro; import bmesh
from coiffes import Tour
import poils_neufs as PN
FIN=bool(os.environ.get('PORTRAIT')); BLEU_S=(.0080,.024,.165) if FIN else (.011,.060,.360); ROUGE=(.36,.020,.016) if FIN else (.46,.028,.020); rad_=lambda a:a*pi/180
# ---- les matières
def principe(m): return next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
def laque_(nom,c=(.0068,.0054,.0060),rug=.25,use=(.10,.045,.022),vieux=1.):
    """la laque : noire, profonde, un vernis dessus ; elle s'écaille aux arêtes et laisse voir le cuir"""
    m,t,p=nt(nom); q=lambda f:tuple(min(1,x*f) for x in c); n=bruitr(t,9,5,rug=.65); k=ramp(t,n,[(.30,q(.7)),(.52,c),(.76,q(1.9))]); k=usure(t,k,use,.62*vieux,.535,.60); ra=plage(t,bruitr(t,30,2,(1,1,.10)),.66,.72,0,.35*vieux); k=mixc(t,ra,k,tuple(x*.5 for x in use)); L(t,creuse(t,k,.03,.5,(.004,.003,.003)),p.inputs['Base Color'])
    L(t,plage(t,n,.3,.7,rug*1.9,rug*.8),p.inputs['Roughness']); p.inputs['Specular IOR Level'].default_value=.36; p.inputs['Coat Weight'].default_value=.22; p.inputs['Coat Roughness'].default_value=.12; relief(t,p,(bruitr(t,26,3),.20,.0022),(bruitr(t,120,2),.10,.0006)); return m
def lames_(nom='lames_s',f='sam-lames'):
    """un rang de lamelles : la laque brille, le laçage rouge est mat ; l'attribut « bro » compte les lamelles et dit le haut et le bas du rang"""
    m,t,p=nt(nom); v=bro_uv(t); r=rgb_(t,image_(t,f+'-rel',v,True,True)); k=image_(t,f,v,True); k=mixc(t,plage(t,bruitr(t,7,4,rug=.7),.50,.74,0,.45),k,mixc(t,1.,k,(.35,.32,.32),'MULTIPLY')); k=mixc(t,mth(t,'MULTIPLY',r[1],.55),k,mixc(t,1.,k,tuple(1.35 if i==0 else .8 for i in range(3)),'MULTIPLY')); L(t,creuse(t,k,.02,.60,(.006,.003,.003)),p.inputs['Base Color'])
    L(t,plage(t,r[1],0,1,.31,.82),p.inputs['Roughness']); p.inputs['Specular IOR Level'].default_value=.34; L(t,plage(t,r[1],0,1,.16,0),p.inputs['Coat Weight']); p.inputs['Coat Roughness'].default_value=.14; relief(t,p,(r[0],.95,.0042),(bruitr(t,48,3),.12,.0012)); return m
def seme_(m,f='sam-fleurs',ech=2.4,tours=0,force=1.):
    """la soie brodée d'un motif qui se répète ; tours : autour du corps (une jupe), sinon posé par l'attribut « bro » (uv_manches)"""
    t=m.node_tree; p=principe(m)
    if tours: a,z=_tour(t,-.01); v=uv_(t,mth(t,'MULTIPLY',a,tours/(2*pi)),mth(t,'MULTIPLY',z,ech))
    else: v=bro_uv(t)
    _brode(t,p,v,force,f); return m
def borde_attr(m,f='sam-galon',attr='cuf'):
    """la bande brodée au bord d'une manche : l'attribut dit la place le long du bord et la hauteur dans la bande ; on s'arrête avant 1, où l'image recommence par son filet du bas"""
    t=m.node_tree; p=principe(m); a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name=attr; v=a.outputs['Vector']; s=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,v,s.inputs[0]); _brode(t,p,v,mth(t,'MULTIPLY',mth(t,'GREATER_THAN',s.outputs[1],.010),mth(t,'LESS_THAN',s.outputs[1],.965)),f); return m
def lame_s_(nom='lame_s'):
    """l'acier du sabre : le corps poli sombre, le tranchant trempé clair, la ligne ondulée entre les deux"""
    m,t,p=nt(nom); s=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,bro_uv(t),s.inputs[0]); u,v=s.outputs[0],s.outputs[1]; o=mth(t,'ADD',mth(t,'ADD',.36,mth(t,'MULTIPLY',mth(t,'SINE',mth(t,'MULTIPLY',u,88.)),.060)),mth(t,'MULTIPLY',mth(t,'SINE',mth(t,'ADD',mth(t,'MULTIPLY',u,211.),1.)),.035)); d=mth(t,'SUBTRACT',v,o); w=plage(t,d,-.05,.03,1,0); k=mixc(t,w,(.215,.230,.262),(.80,.82,.86)); k=mixc(t,plage(t,bruitr(t,26,2,(1,1,.08)),.60,.70,0,.22),k,(.12,.125,.14)); L(t,k,p.inputs['Base Color']); p.inputs['Metallic'].default_value=1; L(t,plage(t,w,0,1,.17,.30),p.inputs['Roughness']); return m
def soie_(nom,c,**k):
    m=etoffe(nom,c,.95,ombre=(.26,.28,.42),ech=9,rug=.52,**k); p=principe(m); p.inputs['Sheen Weight'].default_value=.18; p.inputs['Specular IOR Level'].default_value=.38; return m
def fil_(nom,c):
    """le cordon de soie : des brins serrés, clairs dessus, sombres entre eux"""
    m,t,p=nt(nom); q=lambda f:tuple(min(1,x*f) for x in c); n=bruitr(t,150,2,rug=.7); k=ramp(t,n,[(.30,q(.42)),(.52,c),(.74,q(1.55))]); L(t,creuse(t,k,.012,.72,q(.14)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.62; p.inputs['Sheen Weight'].default_value=.15; relief(t,p,(n,.55,.0011)); return m
def matieres_samourais(X):
    matieres_soleil2(X); matieres_armes(X); X.chair=chair('chair_s',(.50,.285,.185)); X.or_=metal_('or_s',(.72,.41,.115),.27,.38,patine=(.105,.045,.014),martele=.18,vieux=.9); X.or_c=metal_('or_c',(.66,.345,.080),.33,.60,patine=(.095,.038,.010),martele=.42,vieux=1.25); X.acier=metal_('acier_s',(.66,.68,.71),.16,.18,patine=(.20,.20,.21),martele=.03,vieux=.35); X.fer=X.acier; X.lame_s=lame_s_()
    X.laque=laque_('laque_s'); X.laquer=laque_('laque_r',(.115,.0085,.0070),.20); X.lames=lames_(); X.g_or=grave_('g_or','sam-or',1.,.28,prof=.0028); principe(X.g_or); X.g_mon=grave_('g_mon','sam-mon',1.,.26,prof=.0030); X.g_laque=grave_('g_laque','sam-laque',0.,.20,prof=.0016,vieux=.25); principe(X.g_laque).inputs['Coat Weight'].default_value=.22
    for t in(X.g_or.node_tree,): [setattr(n,'extension','REPEAT') for n in t.nodes if n.type=='TEX_IMAGE']
    X.rouge=fil_('rouge_s',ROUGE); X.cordb=fil_('cordon_b',tuple(x*1.25 for x in BLEU_S)); X.chanvre=fil_('chanvre',(.42,.29,.155)); X.soie=seme_(soie_('soie',BLEU_S)); X.soie_b=soie_('soie_b',BLEU_S); X.soie_j=borde(seme_(soie_('soie_j',BLEU_S),tours=3),.515,.690,3,'sam-galon'); X.pan_s=soie_('pan_s',BLEU_S); borde_uv(X.pan_s,'sam-pan'); X.noir=etoffe('noir_s',(.020,.018,.022),1.05,ombre=(.35,.35,.42),ech=9,rug=.88,sale=(.30,(.060,.050,.042)))
    X.cuir=cuir_('cuir_s',(.115,.052,.026),.50,.5); X.cuirn=cuir_('cuirn_s',(.030,.022,.020),.52,.45); X.paille=cuir_('paille',(.40,.285,.150),.85,.5); X.semelle=X.paille; X.lin2=etoffe('lin_s',(.62,.575,.49),1.0,ombre=(.46,.44,.46),ech=9); X.tabi=etoffe('tabi',(.030,.027,.032),.8,ech=14,rug=.9); X.galuchat=cuir_('galuchat',(.62,.57,.47),.55,.3); X.bois_s=bois_('bois_s',(.105,.040,.022),.35,.5)
    X.equipe=[X.soie,X.soie_b,X.soie_j,X.pan_s,X.cordb,X.bleu]; return X
def corps_sam(X,muscle=.80,poids=.45,ref='sam-samourai',**k): return corps_nor(X,muscle,poids,ref,**k)
# ---- les surfaces : une grille de points, sa normale tournée vers le dehors
def feuille(G,dedans):
    G=np.array(G,float); N=np.cross(np.gradient(G,axis=1),np.gradient(G,axis=0)); N/=np.maximum(np.linalg.norm(N,axis=2,keepdims=True),1e-9); N*=np.sign((N*(G-np.asarray(dedans,float))).sum(2).mean()) or 1.
    if np.abs(G[:,0]-G[:,-1]).max()<1e-6: k=N[:,1]+N[:,-2]; k/=np.linalg.norm(k,axis=1,keepdims=True); N[:,0]=N[:,-1]=k
    m=len(G)-1
    def f(v): x=v*m; i=int(np.clip(np.floor(x),0,m-1)); t=x-i; k=min(max(t,0),1); n=N[i]*(1-k)+N[i+1]*k; return G[i]*(1-t)+G[i+1]*t,n/np.linalg.norm(n,axis=1,keepdims=True)
    return f
def epaissi(o,e=.004,sens=-1,coupe=.7):
    m=o.modifiers.new('e','SOLIDIFY'); m.thickness=e; m.offset=sens; m.use_even_offset=False; m=o.modifiers.new('ar','EDGE_SPLIT'); m.split_angle=coupe; return maille(o)
def nappe(nom,L_,UV,mat,e=.004,retourne=False):
    """des bandes de points (chacune une liste de rangées) en un seul maillage, avec la place dans le motif"""
    P=[];F=[];T=[]
    for R,U in zip(L_,UV):
        n,m=len(R),len(R[0]); b=len(P); P+=[tuple(p) for r in R for p in r]; T+=[tuple(u) for r in U for u in r]; F+=[((b+i*m+j,b+i*m+j+1,b+(i+1)*m+j+1,b+(i+1)*m+j) if not retourne else (b+(i+1)*m+j,b+(i+1)*m+j+1,b+i*m+j+1,b+i*m+j)) for i in range(n-1) for j in range(m-1)]
    o=objet(nom,P,F,mat); bro_(o,T); return epaissi(o,e) if e else o
def vers_dehors(o,G,N):
    """retourne les faces si elles regardent dedans : l'épaisseur se prend vers le corps"""
    f=o.data.polygons[0]
    if np.dot(f.normal,N)<0: o.data.flip_normals()
    return o
def rangs(nom,G,dedans,nr,nl,mat,saillie=.0085,ep=.0042,d=0.,rec=.20,haut=0.,bas=0.):
    """des rangs de lamelles : chaque rang est une bande dont le bas s'écarte et passe devant le suivant. nl : le nombre de lamelles d'un bord à l'autre ; haut, bas : la part gardée pour les plaques d'or"""
    f=feuille(G,dedans); ts=(0.,.10,.35,.65,.92,1.); P=[];F=[];T=[]; n=len(G[0])
    for i in range(nr):
        for t in ts: q,k=f(haut+(1-haut-bas)*(i+t*(1+rec))/nr); b=len(P); P+=[tuple(x) for x in q+k*(d+saillie*t)]; T+=[(j/(n-1)*nl/8,1-.985*t) for j in range(n)]; F+=[(b-n+j,b-n+j+1,b+j+1,b+j) for j in range(n-1)] if t else []
    o=objet(nom,P,F,mat); q,k=f(haut+.01); c=np.array(P[0:1])[0]; n0=np.array(o.data.polygons[0].normal)
    if n0@k[0]<0: o.data.flip_normals()
    bro_(o,T); return epaissi(o,ep)
def plaque_(nom,G,dedans,v0,v1,mat,d=.006,ep=.005,uv=(1.,0.,1.),nv=5):
    """une plaque pleine posée sur la même surface, entre deux hauteurs ; uv : (largeur du motif, bas, haut)"""
    f=feuille(G,dedans); n=len(G[0]); P=[];T=[]
    for i in range(nv): t=i/(nv-1); q,k=f(v0+(v1-v0)*t); P+=[tuple(x) for x in q+k*d]; T+=[(j/(n-1)*uv[0],uv[2]+(uv[1]-uv[2])*t) for j in range(n)]
    o=objet(nom,P,[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(nv-1) for j in range(n-1)],mat); q,k=f(v0)
    if np.array(o.data.polygons[0].normal)@k[0]<0: o.data.flip_normals()
    bro_(o,T); return epaissi(o,ep)
def bord_(nom,G,dedans,v0,v1,mat,d=.008,r=.0042,cotes='hbgd'):
    """le jonc d'or autour d'une plaque, ou d'un seul de ses côtés"""
    f=feuille(G,dedans); V_=np.linspace(v0,v1,18); g=[f(v) for v in V_]; L_=[(q+k*d) for q,k in g]; C=[]
    if cotes=='hbgd': C=[np.concatenate([[l[0] for l in L_],L_[-1][1:],[l[-1] for l in L_[::-1]][1:],L_[0][::-1][1:-1]])]; return [tube(nom,C[0],r,mat,ferme=True,res=2)]
    for c in cotes: C.append({'h':L_[0],'b':L_[-1],'g':np.array([l[0] for l in L_]),'d':np.array([l[-1] for l in L_])}[c])
    return [tube(nom,c,r,mat,res=2) for c in C]
def moule(A,qui,groupes=('body',),d=0.,lisse=0,**k):
    """le moulage d'une partie du corps, pour y poser les plaques ; il ne reste pas dans la scène"""
    o=peau(A,'moule',qui,bpy.data.materials[0],d,0,0,groupes=groupes,lisse=lisse,**k); b=arbre(o); bpy.data.objects.remove(o); return b
def rayons(b,an,zs,c=(0.,0.),defaut=.15,flou=(1.5,3.)):
    from scipy.ndimage import gaussian_filter; R=np.array([[autour_([b],a,z,c,0.) for a in an] for z in zs])
    for l in R:
        q=np.nonzero(l>.02)[0]
        l[:]=np.interp(np.arange(len(l)),q,l[q],period=len(l)) if len(q) else defaut
    return gaussian_filter(R,flou,mode=('nearest','wrap'))
class Tronc:
    """la surface du buste ou des hanches, lissée comme une cuirasse : p(angle en degrés compté de face, hauteur)"""
    def __init__(s,b,z0,z1,d,flou=(1.5,3.),c=(0.,0.),creux=None):
        from scipy.interpolate import RectBivariateSpline as RB; s.an=np.linspace(-pi,pi,97)[:-1]; s.zs=np.linspace(z0,z1,30); R=rayons(b,s.an-pi/2,s.zs,c,flou=flou)+d
        if creux: R=creux(R)
        s.c=c; s.R=RB(s.zs,np.r_[s.an-2*pi,s.an,s.an+2*pi],np.c_[R,R,R],kx=3,ky=3,s=0)
    def r(s,a,z): return s.R.ev(np.clip(z,s.zs[0],s.zs[-1]),rad_(np.asarray(a,float)))
    def p(s,a,z,d=0.): a=np.asarray(a,float); z=np.broadcast_to(np.asarray(z,float),a.shape); r=s.r(a,z)+d; b=rad_(a)-pi/2; return np.stack([s.c[0]+r*np.cos(b),s.c[1]+r*np.sin(b),z],-1)
# ---- les cordons
def corde(nom,pts,r,mat,torons=3,pas=None,ferme=False,res=2,plat=1.):
    """un cordon : des torons qui s'enroulent autour du chemin"""
    P=np.array(pts,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[P,P[:1]] if ferme else P,axis=0),axis=1))]; Q=np.r_[P,P[:1]] if ferme else P; from scipy.interpolate import CubicSpline as CS; f=CS(s,Q,bc_type='periodic' if ferme else 'natural'); l=s[-1]; pas=pas or r*5.2
    if ferme: pas=l/max(1,round(l/pas))
    n=max(8,int(l/(r*.62))); S_=np.linspace(0,l,n+1); S_=S_[:-1] if ferme else S_; X_=f(S_); T=f(S_,1); T/=np.linalg.norm(T,axis=1,keepdims=True); N=np.zeros_like(T); v=np.cross(T[0],(0,0,1) if abs(T[0][2])<.9 else (1,0,0)); v/=np.linalg.norm(v)
    for i,t in enumerate(T): v=v-t*(v@t); v/=np.linalg.norm(v); N[i]=v
    B=np.cross(T,N)
    if ferme:      # la torsion du repère, rattrapée sur tout le tour
        e=N[-1]-T[0]*(N[-1]@T[0]); a=math.atan2(np.cross(N[0],e)@T[0],N[0]@e); w=-a*np.linspace(0,1,len(T)); N,B=N*np.cos(w)[:,None]+B*np.sin(w)[:,None],B*np.cos(w)[:,None]-N*np.sin(w)[:,None]
    rt=r*(.56 if torons==3 else .60); d=r-rt; return _joint(nom,[tube(nom,X_+d*(np.cos(2*pi*S_/pas+2*pi*k/torons)[:,None]*N*plat+np.sin(2*pi*S_/pas+2*pi*k/torons)[:,None]*B),rt,mat,ferme=ferme,res=res) for k in range(torons)])
def gland(X,p,vers=(0,0,-1),l=.085,r=.019,mat=None,bague=True,balance=0.):
    """un gland de soie : la perle d'or, la tête serrée, la frange"""
    mat=mat or X.rouge; n=44; prof=[(.30,.000),(.62,.030),(.78,.075),(.74,.130),(.50,.175),(.52,.200),(.72,.30),(.88,.50),(.98,.78),(1.02,1.0),(.88,.985),(.40,.93)]; P=[(r*q*(1+(.085*cos(n/2*a) if z>.19 else .02*cos(n/2*a))+(.05*sin(3*a+1.)+.04*sin(7*a) if z>.45 else 0))*cos(a),r*q*(1+(.085*cos(n/2*a) if z>.19 else .02*cos(n/2*a)))*sin(a),-l*z-(.045*l*sin(5*a+2.)*cos(9*a) if z>.9 else 0)) for q,z in prof for a in np.linspace(0,2*pi,n,endpoint=False)]
    O=[objet('gland',P,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(prof)-1) for j in range(n)],mat)]
    if bague: O+=[revolution('bague',[(r*.55,-l*.215),(r*.66,-l*.205),(r*.66,-l*.160),(r*.55,-l*.150)],X.or_,20),boule_('perle',(0,0,r*.18),r*.40,X.or_,n=2)]
    o=_joint('gland',O); d=V(nzv(np.array(vers,float))); o.data.transform(M.Translation(V(p))@V((0,0,-1)).rotation_difference(d).to_matrix().to_4x4()); return o
def ceinture_corde(A,X,T,zc,r=.0145,tours=2,noeud=(8,.0),longs=(.13,.21),mat=None,d=.004,poids=None):
    """la grosse ceinture de corde rouge, deux tours, le nœud plat devant et ses deux bouts à glands"""
    mat=mat or X.rouge; O=[]; an=np.linspace(-180,180,73)[:-1]
    for i in range(tours): z=zc+(i-(tours-1)/2)*r*1.72; O.append(corde('corde',T.p(an,z+.004*np.sin(rad_(an)*2+i),r+d),r,mat,ferme=True))
    a0,dz_=noeud; h0=T.p(np.array([a0]),zc)[0]; u=np.array([cos(rad_(a0)),sin(rad_(a0)),0]); n=nzv(np.array([h0[0]-T.c[0],h0[1]-T.c[1],0])); u=np.cross((0,0,1),n)
    def pt(x,z,e):      # à x mètres du nœud le long du ventre, z au-dessus, e en avant
        a=a0+math.degrees(x/max(T.r(a0,zc),.1)); q=T.p(np.array([a]),zc+z)[0]; m=nzv(np.array([q[0]-T.c[0],q[1]-T.c[1],0])); return q+m*(e+r*1.2)
    b=r*.92; N_=[]
    N_.append(corde('corde',[pt(*q) for q in((.012,.004,.024),(-.030,.020,.030),(-.072,.018,.026),(-.092,-.010,.022),(-.070,-.034,.024),(-.030,-.018,.032),(.008,-.004,.034))],b,mat))
    N_.append(corde('corde',[pt(*q) for q in((-.010,.002,.026),(.034,.022,.032),(.082,.020,.028),(.106,-.014,.022),(.082,-.044,.024),(.036,-.024,.032),(-.006,-.006,.036))],b,mat))
    N_.append(corde('corde',[pt(*q) for q in((-.014,-.030,.022),(-.020,.006,.050),(-.004,.030,.040),(.018,.022,.046),(.020,-.012,.054),(.004,-.034,.038))],b*1.05,mat)); N_.append(corde('corde',[pt(*q) for q in((.020,-.030,.024),(.026,.004,.040),(.012,.032,.032),(-.014,.026,.042),(-.024,-.006,.050),(-.010,-.034,.040))],b*.95,mat))
    for (x0,x1,lo) in((-.018,-.062,longs[0]),(.020,.052,longs[1])): c=[pt(x0,-.020,.030),pt((x0+x1)/2,-.055,.030),pt(x1,-.055-lo*.45,.026),pt(x1*1.04,-.055-lo,.026)]; N_+=[corde('corde',c,b*.82,mat),gland(X,c[-1],nzv(c[-1]-c[-2]),.098,.0225,mat)]
    w=poids or (lambda q:{'pelvis':1-st(q[2],zc-.01,zc+.05)*.6,'spine_01':st(q[2],zc-.01,zc+.05)*.6}); b_=bas_(A)
    def suit(q):      # les bouts suivent les cuisses, le nœud suit le ventre
        k=float(st(-q[2],-(zc-.05),-(zc-.20)))*.75; g=b_(q); e=w(q); return {b:e.get(b,0)*(1-k)+g.get(b,0)*k for b in set(e)|set(g)}
    return [coud(o,A,w) for o in O]+[coud(o,A,suit) for o in N_]
# ---- l'armure
def poids_buste(A):
    B=A['B']; z2,z3=float(B['spine_02'][0][2]),float(B['spine_03'][0][2])
    def f(q): a=float(st(q[2],z3-.03,z3+.13)); b=float(st(q[2],z2-.06,z2+.06)); return {'spine_03':a,'spine_02':(1-a)*b,'spine_01':(1-a)*(1-b)}
    return f
def cuirasse_s(A,X,mat=None,d=.030,nl=62,glands=True,rayon=None):
    """la cuirasse : quatre rangs font le tour, deux autres couvrent la poitrine, trois le dos ; la plaque du haut, les bretelles, les deux feuilles et leurs glands"""
    mat=mat or X.lames; dz=A['dz']; zc=A['mes']['zc']; f=poids_buste(A); b=moule(A,lambda C,D:(tors_(D)>.62)&(C[:,2]>zc-.12)&(C[:,2]<1.47+dz)); T=Tronc(b,zc-.08,1.43+dz,d,(2.,3.5)); A['tronc']=T; z0,z1=zc-.004,1.236+dz; O=[]; c=np.array([0,0,1.25+dz]); an=np.linspace(-180,180,97)
    G=[T.p(an,z1+(z0-z1)*v+.0*an) for v in np.linspace(0,1,14)]; O+=[rangs('lamelles',G,c,4,nl,mat)]; O+=[tube('jonc',T.p(an[:-1],z0-.005,.011),.0058,X.or_,ferme=True,res=2)]
    for s,haut,nr,l0,l1 in((0,1.352,2,44.,52.),(180,1.392,3,40.,50.)):      # devant, dos : au-dessus, les bras ont besoin de place
        z2=haut+dz; g=[T.p(s+np.linspace(-1,1,33)*(l0+(l1-l0)*v),z2+(z1+.004-z2)*v,.0045) for v in np.linspace(0,1,10)]; O.append(rangs('lamelles',g,c,nr,round(nl*(l0+l1)/360),mat)); O+=bord_('jonc',g,c,.0,1.03,X.or_,.0085,.0045,'gd')
        zp=(1.424 if s==0 else 1.440)+dz; k=lambda x:.024*(1-np.abs(x)**2.2)*(1. if s==0 else .4); x_=np.linspace(-1,1,33); pl=[T.p(s+x_*(36.+8*v),(zp-k(x_))*(1-v)+(z2-.012)*v,.006-.0065*st(np.abs(x_),.70,.92)*(1-v)) for v in np.linspace(0,1,8)]; O+=[plaque_('plaque',pl,c,0,1,X.laque,.004,.006)]+bord_('jonc',pl,c,0,1,X.or_,.0055,.0048)+([plaque_('or-plaque',pl,c,.60,.93,X.g_or,.0085,.003,(1.25,0,1))] if s==0 else [])
    if not hasattr(X,'_sans_bretelles'):
        for s in(1,-1):
            O.append(bande(A,'bretelle',(s*.112*A['kx'],0,1.40+dz),(s,0,.10),.052,X.laque,d+.0145,lambda C,D:(D['spine_03']+D['clavicle_l']+D['clavicle_r']+D['neck_01']>.4)&(C[:,2]>1.365+dz),epais=.008,lisse=3)); O[-1].name='bretelle'
            for e in(-1,1): O.append(bande(A,'jonc',(s*(.112*A['kx']+e*.026),0,1.40+dz),(s,0,.10),.0085,X.or_,d+.0170,lambda C,D:(D['spine_03']+D['clavicle_l']+D['clavicle_r']+D['neck_01']>.4)&(C[:,2]>1.365+dz),epais=.010,lisse=3))
            q=T.p(np.array([s*41.]),1.388+dz,.024)[0]; n=nzv(np.array([q[0],q[1],0])); O+=[coud(boule_('boucle',tuple(q),.017,X.or_,(1.2,.7,.8),2),A,f)]
            # la feuille laquée bordée d'or, pendue devant l'aisselle, et son gland
            u=np.linspace(-1,1,13); z_=lambda v:1.378+dz-.092*v; L_=lambda v:7.2*(1-.18*abs(2*v-.7)) if v<.8 else 7.2*(1-.18*.9)*math.sqrt(max(0,1-((v-.8)/.205)**2)); g=[T.p(s*44.+u*L_(v),z_(v),.020) for v in np.linspace(0,1,14)]; O+=[plaque_('feuille',g,c,0,1,X.laque,.003,.005)]+bord_('jonc',g,c,0,1,X.or_,.0045,.0038); p=T.p(np.array([s*44.]),1.378+dz-.066,.0245)[0]; O.append(coud(boule_('clou',tuple(p),.0125,X.or_,(1,.6,1),2),A,f))
            if glands: p=T.p(np.array([s*44.]),1.378+dz-.088,.024)[0]; q=T.p(np.array([s*45.]),1.378+dz-.128,.026)[0]; O+=[corde('corde',[p,(p+q)/2+np.array([s*.004,0,0]),q],.0042,X.rouge,2),gland(X,q,(0,-.10,-1),.082,.0165)]
    P_=[o for o in O if any(m.type=='ARMATURE' for m in o.modifiers)]; return P_+[coud(o,A,f) for o in O if o not in P_]
def tassettes_s(A,X,angles=((0,.066),(62,.082),(-62,.082),(117,.080),(-117,.080),(180,.084)),long_=.300,nr=5,mat=None,ec=.016,haut=None,or_=True,sur=None):
    """les pans de lamelles pendus à la cuirasse, bordés d'or, une plaque ciselée au bas"""
    mat=mat or X.lames; zc=A['mes']['zc']; zh=haut or zc-.030; f=bas_(A); b=arbre(sur) if sur else moule(A,lambda C,D:C[:,2]>.40,('helper-skirt',)); T=Tronc(b,zh-long_-.06,zh+.03,0.,(2.,6.)); A['tronc_bas']=T; O=[]; c=np.array([0,0,.9]); Z=np.linspace(0,1,12)
    for a0,dem in angles:
        r=np.array([float(np.max(T.r(np.array([a0-12,a0,a0+12]),zh-long_*v))) for v in Z]); k=min(((e,p_) for e in np.linspace(r[0]-.02,r[0]+.05,29) for p_ in np.linspace(0,.16,33) if (e+p_*Z>=r-.004).all()),key=lambda q:float((q[0]+q[1]*Z).sum()),default=(r.max(),.03)); r=k[0]+max(k[1],.03)*Z+ec; G=[]
        for v,q in zip(Z,r): x=np.linspace(-1,1,17)*dem*(1+.13*v); a=rad_(a0)-pi/2+x/q; G.append(np.stack([np.cos(a)*q,np.sin(a)*q,np.full(17,zh-long_*v)],-1))
        b_=.135 if or_ else 0.; P=[rangs('tassette',G,c,nr,round(dem*2/.0118),mat,.0080,.0042,bas=b_)]+([plaque_('or-plaque',G,c,1-b_*.98,1.,X.g_or,.0085,.004,(dem*7.5,0,1))] if or_ else [])+bord_('jonc',G,c,0,1.,X.or_,.0085,.0046); O+=P
        for e in(-.55,0,.55): i=8+round(e*8); q=np.array(G[0][i]); O.append(corde('corde',[q*np.array([.93,.93,1])+np.array([0,0,.050]),q*np.array([1.03,1.03,1])+np.array([0,0,.016]),np.array(G[1][i])*np.array([1.045,1.045,1])],.0040,X.rouge,2))
    return [coud(o,A,f) for o in O]
def axe_bras(A,c,os_='upperarm_'): a,b=(np.array(x,float) for x in A['B'][os_+c][:2]); l=np.linalg.norm(b-a); d=(b-a)/l; h=nzv(P3(0,0,1)-d*d[2]); return a,d,h,np.cross(d,h),l
def epaules_s(A,X,L_=.262,W=.232,nr=6,R=.092,mat=None,haut=-.050):
    """les grands volets d'épaule : une plaque d'or en haut, six rangs lacés, la bordure ciselée ; ils pendent du bras"""
    import os; SR,ST=map(float,os.environ.get('SODR','.020,.020').split(',')); mat=mat or X.lames; O=[]
    for c in 'lr':
        a,d,h,k,l=axe_bras(A,c); rho=.24; th=np.linspace(-1,1,17)*(W/2)/rho; G=[[a+d*(haut+L_*v)+(h*math.cos(t)+k*math.sin(t))*rho*(1+.0*v)+h*(R-SR-ST*(1-v)**2+.012*math.sin(pi*v*.9)-rho+.020*v) for t in th] for v in np.linspace(0,1,14)]; G=np.array(G); c0=a+d*.10; sens=1 if c=='l' else -1
        P=[rangs('volet',G,c0,nr,round(W/.0118),mat,.0085,.0044,haut=.130,bas=.150),plaque_('or-plaque',G,c0,.0,.150,X.g_or,.0095,.005,(1.6,0,1)),plaque_('or-plaque',G,c0,.862,1.,X.g_or,.0110,.005,(1.6,0,1))]+bord_('jonc',G,c0,0,1.,X.or_,.0100,.0052)+bord_('jonc',G,c0,.152,.99,X.or_,.0115,.0030,'h')
        n0=G[0].mean(0); P.append(corde('corde',[G[0][5]-h*.004,n0-d*.045-h*.010,G[0][11]-h*.004],.0052,X.rouge,3)); import os; pw=float(os.environ.get('SODE','.88')); w={'upperarm_'+c:pw,'clavicle_'+c:1-pw}; O+=[coud(o,A,lambda q,w=w:w) for o in P]
    return O
def uv_manches(A,o,ech=2.4,bout=None,haut=.13,tours=3):
    """la place dans le motif : à plat sur le buste, autour du bras ensuite ; bout : la part de l'avant-bras où finit la manche, pour la bande du bord"""
    Q=np.array([v.co for v in o.data.vertices]); U=np.stack([Q[:,0]*ech,Q[:,2]*ech],1); E=np.full((len(Q),3),6.)   # (le buste est loin AU-DESSUS de la bande : mis en dessous, elle se redessinait en liseré là où la manche le rejoint)
    for c,s in(('l',1),('r',-1)):
        a,d,h,k,l=axe_bras(A,c); b,d2,h2,k2,l2=axe_bras(A,c,'lowerarm_'); t=(Q-a)@d; m=(Q[:,0]*s>.17)&(t>-.03); th=np.arctan2(Q@k-a@k,Q@h-a@h); t2=np.maximum(0,(Q-b)@d2); T=np.where(t<l,t,l+t2); U[m]=np.stack([th*.085*ech,-T*ech],1)[m]
        if bout is not None: f=l+l2*bout if bout>=0 else l*(1+bout); E[m]=np.stack([(th/(2*pi)+.5)*tours,(f-.016-T)/haut,0*T],1)[m]
    bro_(o,U)
    if bout is not None: o.data.attributes.new('cuf','FLOAT_VECTOR','POINT').data.foreach_set('vector',E.astype('f4').ravel())
    return o
def peau_m(A,X):
    """la peau sous des manches_s : ni dos, ni poitrine, ni épaules, ni haut des bras — l'aisselle perçait la soie dès que le poing se posait sur la hanche"""
    f=lambda C,D:~(((tors_(D)>.70)&(C[:,2]>1.02)&(C[:,2]<1.40)&(np.abs(C[:,0])<.165))|((np.abs(C[:,0])>.135)&(C[:,2]>1.02)&(tors_(D)+D['clavicle_l']+D['clavicle_r']+D['upperarm_l']+D['upperarm_r']>.55)))
    return [peau(A,'peau',f,X.chair)]
def manches_s(A,X,k=.42,mat=None,amp=.030,ouvre=True,bord=False,haut=.13):
    """les manches de soie, larges au coude, serrées dans le canon ; ouvre : le col croisé en V"""
    V_=[((0,-.1,1.352+A['dz']),(s*.86,0,-.50),(lambda s:lambda q:(q.y<-.01)and(q.x*s>=-.0005)and(q.x*s<.10)and(q.z>1.30+A['dz']))(s)) for s in(1,-1)] if ouvre else []
    o=_manches(A,X,k,mat,amp,V_)[0]; return [uv_manches(A,o,bout=k if bord else None,haut=haut)]
def _manches(A,X,k,mat,amp,V_):
    co={c:avantbras(A,c,k,k) for c in 'lr'}; dz=A['dz']; return [peau(A,'manches',lambda C,D:(D['upperarm_l']+D['upperarm_r']+D['lowerarm_l']+D['lowerarm_r']+D['clavicle_l']+D['clavicle_r']+D['spine_03']>.5)&(C[:,2]>1.02+dz),mat or X.soie,lambda Q:.014+amp*st(np.abs(Q[:,0]),.24,.42)+plis(Q,17,.012,(1,1,.5)),1,.006,[(co[c][0],-co[c][1],(lambda s:lambda q:q.x*s>.24)(1 if c=='l' else -1)) for c in 'lr']+[((0,0,1.50+dz),(0,-.35,-1))]+V_,groupes=('helper-tights',))]
def col_s(A,X,mats=None,bas=1.335,large=.020,sur=None):
    """le col croisé du kimono : deux bandes de soie qui se croisent sur la poitrine, une claire dessous, une du camp dessus ; sur : les étoffes qu'il recouvre"""
    dz=A['dz']; bs=appui(sur) if sur else []; from scipy.ndimage import gaussian_filter as gf_,maximum_filter as mf_; b=moule(A,lambda C,D:(tors_(D)+D['head']>.6)&(C[:,2]>1.22+dz)&(C[:,2]<1.60+dz)); O=[]; from scipy.interpolate import CubicSpline as CS; co=[(180,1.528),(135,1.524),(100,1.512),(72,1.492),(48,1.460),(27,1.418),(11,1.376),(-5,bas)]; zc_=lambda z:-.012+.020*float(st(z,1.40+dz,1.52+dz)); w=poids_buste(A); nk=float(A['B']['neck_01'][0][2])
    for i,(m,e,r0) in enumerate(mats or ((X.lin2,.000,-.0165),(X.soie_b,.0035,0.))):
        for s in(1,-1):
            T=np.linspace(0,1,34); f=CS(np.linspace(0,1,len(co)),np.array(co,float)); C=f(T); P=[]
            for a,z in C: z=z+dz; c=(0.,zc_(z)); g=rad_(s*a)-pi/2; h=autour_([b],g,z,c,.075); P.append((c[0]+cos(g)*h,c[1]+math.sin(g)*h,z))
            P=np.array(P); P[1:-1]=(P[:-2]+2*P[1:-1]+P[2:])/4; Tg=np.gradient(P,axis=0); Tg/=np.linalg.norm(Tg,axis=1,keepdims=True); N_=np.array([nzv(p-np.array([0,.03,p[2]-.02])) for p in P]); W_=np.cross(Tg,N_)*(-s); W_/=np.linalg.norm(W_,axis=1,keepdims=True); W_*=np.sign(W_[:,2:3]+1e-9); G=[]      # W : vers le cou
            for p,n,v in zip(P,N_,W_):
                l=[]
                for q in np.linspace(1,-1,6): x=p+v*(q*large-r0); h=b.find_nearest(V(x)); y=np.array(h[0]); l.append((y,n,e+.0016*(s>0)+.0030*(1-q*q)))
                G.append(l)
            D_=np.full((len(G),6),.0125)
            for i_,l in enumerate(G):
                for j_,(y,n,_) in enumerate(l):
                    for t in bs: h=t.ray_cast(V(y+n*.09),V(-n),.09); D_[i_,j_]=max(D_[i_,j_],(np.array(h[0])-y)@n+.003 if h[0] is not None else 0)
            if bs: D_=np.maximum(D_,gf_(mf_(D_,(3,5)),(1.2,1.))); D_=.0125+(np.minimum(D_,.034)-.0125)*(1-st(P[:,2:3],nk-.075,nk-.030))      # (au cou, plus d'étoffe dessous)
            G=[[y+n*(D_[i_,j_]+c) for j_,(y,n,c) in enumerate(l)] for i_,l in enumerate(G)]
            o=grille('col-croise',G,m,False); epaissi_(o,.0045,np.array(N_[5])); O.append(coud(o,A,lambda q:{**{k:x*(1-float(st(q[2],nk-.02,nk+.07))) for k,x in w(q).items()},'neck_01':float(st(q[2],nk-.02,nk+.07))}))
    return O
def epaissi_(o,e,dehors):
    if np.array(o.data.polygons[len(o.data.polygons)//5].normal)@dehors<0: o.data.flip_normals()
    m=o.modifiers.new('e','SOLIDIFY'); m.thickness=e; m.offset=-1; return o
def cheveux_s(A,X,coiffe=False,barbe=True):
    """les cheveux ; sous un casque ou un chapeau, ni chignon ni queue"""
    O=PN.chevelure(A,X,None,barbe)
    if coiffe: g=[o for o in O if o.name.split('.')[0] in('chignon','chignon-coeur','queue','lien')]; jette(g); O=[o for o in O if o not in g]
    return O
def canons_s(A,X,k0=.36,k1=.93,plaque=True,gant=True):
    """les canons d'avant-bras : laque noire, trois arêtes d'or, deux liens rouges, la plaque du dos de la main"""
    O=[]
    for c in 'lr':
        a,d,h,k,l=axe_bras(A,c,'lowerarm_'); g=(lambda c:lambda C,D:D['lowerarm_'+c]+D['hand_'+c]>.5)(c); p=lambda t:a+d*l*t; O.append(bande(A,'canon',p((k0+k1)/2),d,l*(k1-k0),X.laque,lambda Q,a=a,d=d,l=l:.011+.013*(1-st((Q-a)@d,l*k0,l*k1)),g,groupes=('body',),epais=.006,lisse=3)); b=arbre(O[-1])
        for t in(k0+.02,k1-.015): O.append(bande(A,'jonc',p(t),d,.011,X.or_,.016+(.012 if t<.6 else 0.),g,groupes=('body',),epais=.006,lisse=3))
        for t in(k0+.16,k1-.12): O.append(bande(A,'lien-r',p(t),d,.016,X.rouge,.0175+(.008 if t<.6 else 0.),g,groupes=('body',),epais=.008,lisse=3))
        for an in(-52,0,52):      # les arêtes
            u=h*math.cos(rad_(an))+k*math.sin(rad_(an)); q=[]
            for t in np.linspace(k0+.03,k1-.03,9): x=b.ray_cast(V(p(t)+u*.2),V(-u),.25); q.append(np.array(x[0])+u*.002 if x[0] else p(t)+u*.05)
            O.append(coud(tube('arete',q,.0034,X.or_,res=2),A,lambda q_,c=c:{'lowerarm_'+c:1.}))
        if gant: O.append(peau(A,'gant',(lambda c:lambda C,D:(D['hand_'+c]+sum(D[f'{f}_0{i}_{c}'] for f in('index','middle','ring','pinky','thumb') for i in((1,) if f!='thumb' else (1,2)))>.55))(c),X.cuirn,.0058,1,.002,groupes=('body',)))
    return O
def jambieres_s(A,X,haut=.455,genou=True):
    """les jambières : longues lames laquées, joncs d'or, liens rouges ; au-dessus, la genouillère"""
    kz=A['kz']; haut=haut*kz; q=lambda C,D:pied_(C,D)&(C[:,2]>.07)&(C[:,2]<haut+.12); O=[peau(A,'mollet',q,X.tabi,.008,1,.004,[((0,0,.10),(0,0,1)),((0,0,haut+.02),(0,0,-1))],groupes=('helper-tights',)),peau(A,'jambiere',q,X.laque,lambda Q:.017+.006*st(-Q[:,1],.0,.05),1,.007,[((0,0,.125),(0,-.20,1)),((0,0,haut),(0,.30,-1)),((0,.022,0),(0,-1,0))],lisse=3,groupes=('body',))]; b=arbre(O[1])
    O+=[bande(A,'jonc',(0,0,z),n,.013,X.or_,.0245,q,groupes=('body',),epais=.006,lisse=2) for z,n in((haut-.010,(0,-.30,1)),(.140,(0,-.20,1)))]+[bande(A,'lien-r',(0,0,z),(0,0,1),.017,X.rouge,.0265,q,groupes=('body',),epais=.009,lisse=2) for z in(.215*kz,haut-.075)]
    for c in 'lr':
        a,e=(np.array(x,float) for x in A['B']['calf_'+c][:2])
        for an in(-46,0,46):
            L_=[]
            for z in np.linspace(.155,haut-.03,8): t=(a[2]-z)/(a[2]-e[2]); o=a+(e-a)*t; u=np.array([math.sin(rad_(an)),-math.cos(rad_(an)),0]); x=b.ray_cast(V(o+u*.25),V(-u),.3); L_.append(np.array(x[0])+u*.0015 if x[0] else o+u*.06)
            O.append(coud(tube('arete',L_,.0036,X.or_,res=2),A,lambda q_,c=c:{'calf_'+c:1.}))
        if genou:
            u=np.linspace(-62,62,15); zg=a[2]-.030; G=[]
            for v in np.linspace(0,1,9): z=zg+.062-.110*v; rr=.074+.012*math.sin(pi*v); G.append([(a[0]+rr*1.02*math.sin(rad_(t)),a[1]-.004-rr*math.cos(rad_(t)),z-.020*(abs(t)/62)**2*(1 if v>.5 else -1)) for t in u])
            G=np.array(G); c0=a; P=[plaque_('genouillere',G,c0,0,1,X.laque,.004,.006),plaque_('or-plaque',G,c0,.30,.70,X.g_or,.0085,.003,(1.0,0,1))]+bord_('jonc',G,c0,0,1,X.or_,.006,.0048); O+=[coud(o,A,lambda q_,c=c:{'calf_'+c:.55,'thigh_'+c:.45}) for o in P]
    return O
def braies_s(A,X,bas=.487,mat=None,amp=.052):
    """la culotte bouffante, serrée sous le genou"""
    kz=A['kz']; bas=bas*kz; return [peau(A,'braies',lambda C,D:(jambe_(D)+D['pelvis']>.5)&(C[:,2]<1.02*kz)&(C[:,2]>bas-.10),mat or X.noir,lambda Q:.013+amp*st(Q[:,2],bas+.01,bas+.12)*(1-st(Q[:,2],.66*kz,.94*kz))+plis(Q,14,.012,(1,1,.55),3.),1,0,[((0,0,bas),(0,0,1))],groupes=('helper-tights',))]
def sandales_s(A,X,mat=None):
    """la chaussette à orteil et la sandale de paille, sa bride rouge ou de corde"""
    b=mat or X.chanvre; O=[peau(A,'tabi',lambda C,D:pied_(C,D)&(C[:,2]<.20),X.tabi,lambda Q:.009+.004*st(Q[:,2],.08,.14),1,.004,[((0,0,.135),(0,0,-1))],forme=sol_,groupes=('helper-tights',)),bande(A,'semelle',(0,0,.012),(0,0,1),.034,X.paille,.026,lambda C,D:C[:,2]<.10,epais=.0,forme=sol_)]
    return O+[bande(A,'bride',(0,y,z),n,.017,b,.0185,lambda C,D:C[:,2]<.20,epais=.009) for y,z,n in((-.085,.055,(0,.80,.60)),(-.035,.085,(0,.35,.94)),(.035,.095,(0,-.35,.94)))]
def pan_s(A,X,a0,dem,bas,zh=None,ec=.010,uv=(0.,1.,0.,1.),mat=None,n=9,m=20,nom='pan',evase=.10):
    """un pan de soie brodé qui tombe de la ceinture, n'importe où autour des hanches ; uv : la part du motif (gauche, droite, bas, haut)"""
    T=A['tronc_bas']; zh=zh or A['mes']['zc']-.010; f=bas_(A); G=[]; r=None
    for i in range(m):
        t=i/(m-1); z=zh+(bas-zh)*t; q=float(np.max(T.r(np.array([a0-10,a0,a0+10]),max(z,T.zs[0]))))+ec; r=q if r is None else max(r,q*.5+r*.5); a=rad_(a0)-pi/2+np.linspace(-1,1,n)*dem*(1+evase*t)/r; G.append([(math.cos(x)*r,math.sin(x)*r,z) for x in a])
    o=drape(A,nom,G,mat or X.pan_s,f,.006); return bro_(o,[(uv[0]+(uv[1]-uv[0])*j/(n-1),uv[3]+(uv[2]-uv[3])*i/(m-1)) for i in range(m) for j in range(n)])
def jupe_s(A,X,bas=.515,mat=None,d=.022,evase=.13):
    zc=A['mes']['zc']; return [peau(A,'jupe',lambda C,D:C[:,2]>.36,mat or X.soie_j,d,1,.007,[((0,0,bas),(0,0,1)),((0,0,zc+.02),(0,0,-1))],lisse=3,forme=jupe_(zc,.030,evase,9),groupes=('helper-skirt',))]
# ---- le casque
CORNE=[(534,352),(585,342),(632,308),(672,268),(706,246),(717,190),(712,140),(698,88),(668,38),(681,96),(687,140),(680,178),(660,203),(641,200),(624,186),(597,190),(614,214),(622,243),(615,274),(592,298),(560,318),(534,330)]      # relevée sur l'image de référence (points de l'image ; le milieu du casque est à x=500, le disque à y=275)
def corne_(X,s,k,mat):
    """une corne d'or découpée, bombée au milieu"""
    from scipy.interpolate import splprep,splev; P=np.array(CORNE,float); P=np.stack([(P[:,0]-500)*k,(275-P[:,1])*k],1); coins=[4,8,12,15]; L_=[]
    for a,b in zip([0]+coins,coins+[len(P)-1]):
        q=P[a:b+1]
        if len(q)>3: tck,_=splprep(q.T,s=0,k=3); q=np.array(splev(np.linspace(0,1,14),tck)).T
        L_+=list(q[:-1])
    L_.append(P[-1]); C=np.array(L_); bm=bmesh.new(); vs=[bm.verts.new((s*x,0,z)) for x,z in C]; f=bm.faces.new(vs); bm.normal_update()
    if f.normal.y>0: f.normal_flip()
    bmesh.ops.triangulate(bm,faces=[f]); r=bmesh.ops.extrude_face_region(bm,geom=list(bm.faces)); [setattr(v,'co',v.co+V((0,.008,0))) for v in r['geom'] if isinstance(v,bmesh.types.BMVert)]; me=bpy.data.meshes.new('corne'); bm.normal_update(); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); me.materials.append(mat); o=bpy.data.objects.new('corne',me); bpy.context.scene.collection.objects.link(o); [setattr(p,'use_smooth',True) for p in me.polygons]
    m=o.modifiers.new('b','BEVEL'); m.width=.0030; m.segments=3; m.limit_method='ANGLE'; m.angle_limit=.6; e=np.linalg.norm(C-np.roll(C,1,0),axis=1)>.0012; return [maille(o),maille(tube('jonc',[(s*x,-.0005,z) for x,z in C[e]],.0030,X.or_,ferme=True,res=2))]
def casque_s(A,X,cornes=1.,d=.018,noeud=True,ailes=True,nr=5,mat=None,mon=True,lien=True):
    """le grand casque : le bol à côtes, la visière, le couvre-nuque évasé de lamelles lacées, les revers dorés aux tempes, le disque et les cornes"""
    mat=mat or X.lames; q=mesures_tete(A); tr=Tour(A,-4) if 'vis' in A else None; Rx,Ry,cy=(tr.lx if tr else q['x'])+d,q['ry']+d+.004,q['cy']; zr=q['yeux']+.030; h=q['zt']-zr+.030; T0=M.Translation((0,cy,zr))@M.Rotation(rad(-5),4,'X'); cs=[]; n=192; prof=[(1.,-.002),(1.,.012),(.992,h*.22),(.955,h*.42),(.880,h*.60),(.750,h*.76),(.560,h*.89),(.330,h*.97),(.140,h*1.)]
    P=[(Rx*r*(1+.020*max(0,cos(16*a))**10*min(1,r*1.4))*cos(a),Ry*r*(1+.020*max(0,cos(16*a))**10*min(1,r*1.4))*sin(a),z) for r,z in prof for a in np.linspace(0,2*pi,n,endpoint=False)]; cs.append(objet('timbre',P,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(prof)-1) for j in range(n)],X.laque))
    cs+=[revolution('cimier',[(.030,h*.985),(.034,h*1.0),(.026,h*1.03),(.020,h*1.035),(.023,h*1.075),(.014,h*1.12),(.001,h*1.125)],X.or_,24),revolution('bandeau',[(1.012,-.006),(1.030,.002),(1.030,.016),(1.008,.022)],X.or_,64,(Rx,Ry))]+[boule_('rivet',(Rx*1.022*cos(a),Ry*1.022*sin(a),h*.30),.0036,X.or_,n=1) for a in np.linspace(0,2*pi,32,endpoint=False)]
    # la visière
    u=np.linspace(-66,66,31); G=np.array([[(Rx*(1.01+.10*v)*math.sin(rad_(t)),-Ry*(1.01+.36*v*math.cos(rad_(t)*1.15))*math.cos(rad_(t)),.010-.030*v**1.4*(1-.25*(t/66)**2)) for t in u] for v in np.linspace(0,1,8)]); c0=np.array([0,0,-.30]); cs+=[plaque_('visiere',G,c0,0,1,X.laque,.002,.004)]+bord_('jonc',G,c0,0,1,X.or_,.001,.0046,'b')
    # le couvre-nuque : cinq rangs, de tempe à tempe par derrière
    N_=[]
    for v in np.linspace(0,1,12): t=np.linspace(-112,112,57); e=1.05+.80*v**.85; N_.append([(Rx*e*math.sin(rad_(180+x)),-Ry*(e-.10*v)*math.cos(rad_(180+x)),-.006-.128*v**1.15-.012*v*(1-(x/112)**2)) for x in t])
    N_=np.array(N_); ci=np.array([0,0,.02]); cs+=[rangs('nuque',N_,ci,nr,58,mat,.0075,.0042)]+bord_('jonc',N_,ci,0,1.03,X.or_,.0085,.0045,'bgd')
    if ailes:
        for s in(1,-1):      # le revers : le bout des premiers rangs se retourne en arrière
            p0=N_[1][0 if s<0 else -1] if False else np.array([s*Rx*1.10*math.sin(rad_(70)),-Ry*1.10*math.cos(rad_(70)),0.]); W=[]; r=.036; k=np.linspace(0,1,17); an_=rad_(-18)+rad_(205)*k; x_=np.concatenate([[0],np.cumsum(np.cos(an_[1:])*r*rad_(205)/16)]); y_=np.concatenate([[0],np.cumsum(-np.cos(an_[1:]+pi/2)*0-np.sin(pi/2-an_[1:]+0)*0-np.cos(an_[1:]-pi/2)*0)]); th=np.linspace(-.35,2.55,17); X_=p0[0]+s*(.012+r*1.25*(1-np.cos(th))/2*1.7); Y_=p0[1]-r*np.sin(th)*1.05+.012
            for v in np.linspace(0,1,8): W.append([(x+s*.010*v,y,.030-.074*v-.010*t_) for x,y,t_ in zip(X_,Y_,k)])
            W=np.array(W); ci2=np.array([p0[0]+s*.030,p0[1]+.018,-.01]); cs+=[plaque_('or-plaque',W,ci2,.17,.62,X.g_or,.005,.004,(.8,0,1)),rangs('revers',W,ci2,1,9,mat,.004,.004,d=.002,haut=.64,bas=.0),plaque_('revers',W,ci2,0,.18,X.laque,.004,.005)]+bord_('jonc',W,ci2,0,1.02,X.or_,.006,.0040); m_=W[3][7]; cs.append(boule_('clou',tuple(m_+nzv(m_-ci2)*.010),.0085,X.or_,(1,1,1),2))
    if cornes:
        ky=.00088*cornes; I=M.Translation((0,-Ry*1.10-.010,.078))@M.Rotation(rad(-9),4,'X')
        for s in(1,-1):
            for o in corne_(X,s,ky,X.or_c): o.data.transform(I); cs.append(o)
        o=revolution('mon',[(.001,.006),(.0395,.006),(.0395,.0)],X.g_mon,48); Q=np.array([v.co for v in o.data.vertices]); _bro(o,np.c_[.5+Q[:,0]/.0835,.5+Q[:,1]/.0835]); t=revolution('jonc',[(.0385,.001),(.0445,.003),(.0460,.008),(.0425,.0115),(.0385,.009)],X.or_,48)
        for w in(o,t): w.data.transform(I@M.Translation((0,-.006,0))@M.Rotation(rad(90),4,'X')); cs.append(w)
        cs+=[w for w in [boule_('base',(0,-Ry*1.10-.016,.024),.018,X.or_,(1.5,.7,.9),3)]]
    c=_joint('kabuto',cs); c.data.transform(T0); O=[lie(c,A['arm'],'head')]; A['kabuto']=(T0,Rx,Ry)
    if lien: O+=jugulaire(A,X,T0,Rx,Ry,noeud)
    return O
def jugulaire(A,X,T0,Rx,Ry,noeud=True,mat=None,r=.0048):
    """le cordon du casque : il descend le long des joues et se noue sous le menton, ses deux glands pendent"""
    mat=mat or X.rouge; P=A['P']; ih=A['N'].index('head'); q=mesures_tete(A); F=[f for g,f in A['F'] if g=='body']; bv=BVHTree_(P,F); ym=q['yeux']; K=np.array([P[i] for i in A['I']['body'] if A['W'][i,ih]>.6 and abs(P[i][0])<.012 and P[i][1]<q['cy']]); zb=K[(K[:,2]<ym-.06)]; men=zb[np.argmin(zb[:,2]+zb[:,1]*.55)]; O=[]; f=lambda q_:{'head':1.}
    for s in(1,-1):
        L_=[]
        for t in np.linspace(0,1,13): z=(ym+.030)*(1-t)+(men[2]-.004)*t; a=s*(82*(1-t**1.6)+6*t**1.6); c=np.array([0,q['cy']-.004-.050*t**1.5,z]); u=np.array([math.sin(rad_(a)),-math.cos(rad_(a)),-.55*t**3]); u/=np.linalg.norm(u); h=bv.ray_cast(V(c+u*.30),V(-u),.30); L_.append(np.array(h[0])+u*(r*.9+.002) if h[0] else c+u*.07)
        L_.append(np.array([s*.002,men[1]-.006,men[2]-.012])); O.append(coud(corde('corde',L_,r,mat,2),A,f))
    c=np.array([0,men[1]-.014,men[2]-.016]); g=lambda x,z,e:c+np.array([x,-e,z])
    if noeud: O+=[coud(o,A,f) for o in [corde('corde',[g(*k) for k in((0,0,0),(-.024,.016,.006),(-.050,.010,.004),(-.052,-.012,.004),(-.026,-.008,.008),(0,0,.006))],r,mat,2),corde('corde',[g(*k) for k in((0,0,.002),(.024,.017,.007),(.050,.009,.004),(.050,-.014,.004),(.026,-.009,.008),(0,0,.007))],r,mat,2),boule_('noeud',tuple(g(0,.0,.008)),.0105,mat,(1.1,.8,1.),2),corde('corde',[g(0,-.004,.006),g(-.010,-.028,.010),g(-.014,-.052,.012)],r*.85,mat,2),corde('corde',[g(0,-.004,.006),g(.012,-.030,.010),g(.017,-.060,.012)],r*.85,mat,2),gland(X,g(-.014,-.054,.012),(-.05,-.10,-1),.046,.0098,mat,False),gland(X,g(.017,-.062,.012),(.05,-.10,-1),.046,.0098,mat,False)]]
    return O
def BVHTree_(P,F):
    from mathutils.bvhtree import BVHTree; return BVHTree.FromPolygons([V(p) for p in P],[tuple(f) for f in F])
# ---- les sabres
def sabre(X,l=.74,w=.034,poignee=.27,main=.085,nom='epee',fourreau=False):
    """un sabre : la lame courbe et son arête, la garde ronde ciselée, la poignée tressée. Le tranchant vers +X, la main à 0 ; main : ce qui reste de poignée au-dessus d'elle"""
    z0=main+.022; so=.030*l/.74; fx=lambda z:-so*((z-z0)/l)**1.7 if z>z0 else 0.; Z=np.r_[np.linspace(z0,z0+l*.93,26),z0+l*.96,z0+l*.985,z0+l]; O=[]; P=[]
    for i,z in enumerate(Z):
        t=(z-z0)/l; e=w*(1-.22*t)*(1 if t<.93 else max(.02,1-((t-.93)/.07)**1.6)); b=.0042*(1-.25*t)*(1 if t<.95 else max(.05,1-(t-.95)/.05)); x=fx(z); dos=x-w*.40*(1-.1*t); P+=[(dos+e,0,z),(dos+e*.42,b,z),(dos+.002,b*.72,z),(dos,0,z),(dos+.002,-b*.72,z),(dos+e*.42,-b,z)]
    k=6; lam=objet('lame',P,[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(len(Z)-1) for j in range(k)],X.lame_s,False); bro_(lam,[(z,q) for z in Z for q in(0,.62,.82,1.,.82,.62)]); O.append(lam); O+=poignee_(X,poignee,main); return _joint(nom,O)
def poignee_(X,lo,main,garde=.040):
    zb=main-lo; ov=(1.15,.82); r=.0150; O=[revolution('fusee',[(r,zb+.012),(r*1.0,zb+lo*.5),(r*1.04,main-.004)],X.galuchat,20,ov)]; n=60; Z=np.linspace(zb+.018,main-.012,n)
    for s in(1,-1):
        for q in(0,pi): O.append(tube('tresse',[((r+.0016)*ov[0]*cos(s*(z-zb)*2*pi/.062+q),(r+.0016)*ov[1]*sin(s*(z-zb)*2*pi/.062+q),z) for z in Z],.0046,X.noir_l if hasattr(X,'noir_l') else X.cuirn,res=1))
    O+=[revolution('pommeau',[(.001,zb-.008),(r*1.0,zb-.006),(r*1.18,zb+.004),(r*1.18,zb+.020),(r*1.02,zb+.024)],X.or_,20,ov),revolution('virole',[(r*1.05,main-.020),(r*1.20,main-.016),(r*1.20,main-.002),(r*1.05,main+.002)],X.or_,20,ov),revolution('habaki',[(.0135,main+.010),(.0140,main+.034),(.001,main+.036)],X.or_,16,(1.25,.45))]
    g=revolution('garde',[(.012,main+.001),(garde*.80,main+.001),(garde*.86,main-.001),(garde,main+.001),(garde*1.03,main+.005),(garde,main+.009),(garde*.86,main+.011),(garde*.80,main+.009),(.012,main+.009)],X.g_mon,48); Q=np.array([v.co for v in g.data.vertices]); _bro(g,np.c_[.5+Q[:,0]/(garde*2.1),.5+Q[:,1]/(garde*2.1)]); return O+[g]
def fourreau_(X,l=.78,mat=None,poignee=True,lo=.25):
    """le fourreau laqué, courbe comme la lame, ses bagues d'or et son cordon ; la bouche à 0, le bout vers -Z"""
    mat=mat or X.laque; f=lambda t:-.030*l/.74*t**1.7; ov=(1.25,.72); T=np.linspace(0,1,24); n=18; P=[((.0205-.003*t)*ov[0]*cos(a)+f(t),(.0205-.003*t)*ov[1]*sin(a),-l*t) for t in T for a in np.linspace(0,2*pi,n,endpoint=False)]; O=[objet('gaine',P,[(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n) for i in range(23) for j in range(n)],mat)]
    for t,h in((.0,.028),(.16,.016),(.965,.034)): o=revolution('bague',[(.0190,-h/2),(.0225,-h/2),(.0225,h/2),(.0190,h/2)] if t<.9 else [(.0190,h/2),(.0215,h/2),(.0205,-h/2),(.001,-h/2-.004)],X.or_,20,ov); o.data.transform(M.Translation((f(t),0,-l*t-(0 if t else -.0)))); O.append(o)
    O.append(corde('corde',[(f(.13)+.026*cos(a),.017*sin(a),-l*(.11+.03*a/6.3)) for a in np.linspace(0,4*pi,26)],.0042,X.rouge,2))
    if poignee: P_=poignee_(X,lo,lo-.012); [o.data.transform(M.Rotation(pi,4,'X')) if False else None for o in P_ if o.type=='MESH']; H=[maille(o) if o.type=='CURVE' else o for o in P_]; R=M.Translation((0,0,lo+.008))@M.Rotation(pi,4,'Y')@M.Translation((0,0,0)); [o.data.transform(M.Translation((0,0,lo))@M.Rotation(pi,4,'Y')@M.Translation((0,0,-.0))) for o in H]; O+=H
    return O
def au_cote(A,X,p,sens,avant,objs,os_='pelvis',poids=None):
    """glisse un sabre au fourreau dans la ceinture : p, la bouche ; sens, où va le bout ; avant, où regarde le dos de la lame"""
    o=_joint('fourreau',objs); z=-nzv(np.array(sens,float)); x=np.array(avant,float); x=nzv(x-z*(x@z)); y=np.cross(z,x); o.data.transform(M([[x[i],y[i],z[i],p[i]] for i in range(3)]+[[0,0,0,1]])); return lie(o,A['arm'],os_)
# ---- les troupes
def general(X):
    """le vieux maître dans la grande armure : tout ce que le peuple sait faire de plus beau"""
    matieres_samourais(X); A=corps_sam(X,.86,.50,'sam-maitre'); zc=A['mes']['zc']; O=peau_m(A,X)+braies_s(A,X)+manches_s(A,X)+col_s(A,X)+cuirasse_s(A,X); T=A['tronc']; J=jupe_s(A,X); O+=J+tassettes_s(A,X,sur=J[0])
    O+=epaules_s(A,X)+canons_s(A,X)+jambieres_s(A,X)+sandales_s(A,X)+ceinture_corde(A,X,T,zc-.004)+visage(A,X)+cheveux_s(A,X,True)+casque_s(A,X); q=T.p(np.array([58.]),zc+.01,.050)[0]; O.append(au_cote(A,X,q,(.36,.62,-.62),(0,0,1),fourreau_(X,.58,lo=.21)))
    A['outils']={'pic':sabre(X,1.00,.040,.38,.33,'pic')}; A['O']=O; return A
