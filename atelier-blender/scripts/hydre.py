# hydre.py : l'Hydre, sept têtes sur un seul corps. La peau est un volume fondu (muscles, cous, pattes, queue) remis en
# facettes à chaque pose ; par-dessus : écailles, plastron rayé, crêtes du camp, colliers d'or, crocs, cornes et griffes.
#   hydre.py essai <geste@image:dir.dir;...> <sortie.png>      hydre.py rendu <geste:dir.dir;...>      hydre.py ombre
# Repère : l'avant vers -Y, le sol à z=0 ; une unité vaut un mètre (25,65 pixels monde).
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
def cran(k): k=str(k); return int(k[0])+(.5 if k[-1]=='h' else 0)   # « 2h » : à mi-chemin entre les vues 2 et 3
from batis import *
from vivant import *
import os; from scipy.spatial import cKDTree; from skimage.measure import marching_cubes; from scipy.ndimage import gaussian_filter
R_=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SUR=2; PX=PXM*2*SUR; PAS=float(os.environ.get('PAS','.022')); A_=np.array
def lis(a,b,x): x=min(1,max(0,(x-a)/(b-a))); return x*x*(3-2*x)
def rampe(x,P):
    for (a,u),(b,v) in zip(P,P[1:]):
        if x<=b: return u+(v-u)*lis(a,b,x)
    return P[-1][1]
unit=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
# ---- matières
def m_peau(nom='peau-h',DOS=((.30,.56,.30),(.030,.40,.25),(.008,.245,.175),(.004,.075,.070),(.002,.026,.030)),ecl=(.10,.56,.34),joint=(.003,.030,.026),VEN=((.16,.10,.045),(.62,.50,.27),(.78,.67,.40),(.50,.38,.18)),creux_=(.004,.030,.026),astres=None):
    """écailles : une mosaïque à demi régulière le long du corps, chaque écaille un peu différente ; ventre clair rayé de plaques"""
    m,t,p=nt(nom); N=t.nodes.new; at=lambda n:(lambda q:(setattr(q,'attribute_name',n),q)[1])(N('ShaderNodeAttribute')); uv=at('uv'); ve=at('ventre'); ta=at('tache')
    vo=N('ShaderNodeTexVoronoi'); vo.voronoi_dimensions='2D'; vo.inputs['Randomness'].default_value=.60; L(t,uv.outputs['Vector'],vo.inputs['Vector']); vo.inputs['Scale'].default_value=1
    bo=N('ShaderNodeTexVoronoi'); bo.voronoi_dimensions='2D'; bo.feature='DISTANCE_TO_EDGE'; bo.inputs['Randomness'].default_value=.60; bo.inputs['Scale'].default_value=1; L(t,uv.outputs['Vector'],bo.inputs['Vector'])
    s=N('ShaderNodeSeparateColor'); L(t,vo.outputs['Color'],s.inputs[0]); dos=ramp(t,ta.outputs['Fac'],list(zip((.0,.22,.46,.68,1.),DOS))); dos=mixc(t,plage(t,s.outputs[0],.25,.95,0,.36),dos,ecl); dos=mixc(t,plage(t,bo.outputs[0],.0,.13,.80,0),dos,joint)
    x=N('ShaderNodeSeparateXYZ'); L(t,uv.outputs['Vector'],x.inputs[0]); fr=N('ShaderNodeMath'); fr.operation='FRACT'; q=N('ShaderNodeMath'); q.operation='MULTIPLY'; q.inputs[1].default_value=.62; L(t,x.outputs[0],q.inputs[0]); L(t,q.outputs[0],fr.inputs[0]); ven=ramp(t,fr.outputs[0],list(zip((.0,.14,.75,1.),VEN)))
    c=mixc(t,plage(t,ve.outputs['Fac'],.42,.56,0,1),dos,ven); L(t,creuse(t,c,.16,.62,creux_),p.inputs['Base Color'])
    h1=plage(t,bo.outputs[0],.0,.24,0,1); h=N('ShaderNodeMix'); L(t,plage(t,ve.outputs['Fac'],.42,.56,0,1),h.inputs[0]); L(t,h1,h.inputs[2]); L(t,fr.outputs[0],h.inputs[3]); bosse(t,p,h.outputs[0],.75,.030); p.inputs['Roughness'].default_value=.52; p.inputs['Coat Weight'].default_value=.10; p.inputs['Coat Roughness'].default_value=.25; 
    if astres:   # une écaille sur quinze porte un point de lumière
        mu=N('ShaderNodeMath'); mu.operation='MULTIPLY'; L(t,plage(t,s.outputs[1],.930,.945,0,1),mu.inputs[0]); L(t,plage(t,vo.outputs['Distance'],.06,.20,1,0),mu.inputs[1]); mv=N('ShaderNodeMath'); mv.operation='MULTIPLY'; L(t,mu.outputs[0],mv.inputs[0]); L(t,plage(t,ve.outputs['Fac'],.42,.56,1,0),mv.inputs[1]); fo=N('ShaderNodeMath'); fo.operation='MULTIPLY'; fo.inputs[1].default_value=2.6; L(t,mv.outputs[0],fo.inputs[0]); p.inputs['Emission Color'].default_value=(*astres,1); L(t,fo.outputs[0],p.inputs['Emission Strength'])
    return m
def m_crete():
    """la membrane des crêtes, au bleu du camp : claire au bord, sombre à l'attache, laissant passer un peu de jour"""
    m,t,p=nt('crete-h'); N=t.nodes.new; a=N('ShaderNodeAttribute'); a.attribute_name='bord'; c=ramp(t,a.outputs['Fac'],[(.0,(.003,.030,.22)),(.55,(.006,.085,.56)),(1.,(.012,.17,.86))]); L(t,c,p.inputs['Base Color']); p.inputs['Roughness'].default_value=.42; p.inputs['Transmission Weight'].default_value=0; p.inputs['Subsurface Weight'].default_value=.0; return m
def matieres_hydre():
    matieres_batis(); matieres_vives(); X.peau_h=m_peau(); X.crete=m_crete(); X.os_h=varie(m_uni('os-h',(.66,.55,.36),.42,0,.25,6),.12); X.griffe=m_uni('griffe-h',(.050,.040,.034),.30,0,.25,6); X.gueule=m_uni('gueule-h',(.42,.030,.028),.35,0,.25,8); X.oeil=m_uni('oeil-h',(1.0,.52,.03),.15,0,.02); X.oeil.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(1,.45,.02,1); X.oeil.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.55; X.nuit=m_uni('nuit-h',(.010,.012,.012),.2,0,.05)
    X.or_h=m_uni('or-h',(.72,.43,.085),.24,1,.22,6); X.saphir=m_uni('saphir-h',(.010,.12,.70),.08,0,.05); X.equipe=list(X.equipe)+[X.crete,X.saphir]; return X
# ---- le volume : des chaînes de sections ovales, fondues les unes dans les autres
class Chaine:
    """une suite de points C, demi-largeurs rs (de côté) et rh (dos-ventre), et la direction du dos en chaque point"""
    def __init__(s,C,rs,rh,dos=(0,0,1),fond=.05,ventre=True,pas=.012,ech=.075):
        from scipy.interpolate import CubicSpline,PchipInterpolator as Pc
        C=A_(C,float); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; n=max(8,int(l[-1]/pas)); w=np.linspace(0,l[-1],n); s.C=CubicSpline(l,C)(w) if len(C)>2 else np.stack([np.interp(w,l,C[:,k]) for k in range(3)],1); f=lambda r:np.full(n,float(r)) if np.isscalar(r) else (Pc(l,A_(r,float))(w) if len(r)==len(l) else np.interp(np.linspace(0,1,n),np.linspace(0,1,len(r)),r))
        s.rs,s.rh=f(rs),f(rh); s.T=unit(np.gradient(s.C,axis=0)); D=A_(dos,float); D=np.broadcast_to(D,(n,3)) if D.ndim==1 else np.stack([np.interp(w,l,D[:,k]) for k in range(3)],1); s.D=unit(D-(D*s.T).sum(1,keepdims=True)*s.T); s.S=np.cross(s.T,s.D); s.u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(s.C,axis=0),axis=1))]; s.fond=fond; s.ventre=ventre; s.poitrail=False; s.sens=-1; s.ech=ech; s.arbre=cKDTree(s.C)
    def champ(s,P):
        _,i=s.arbre.query(P,workers=2); q=P-s.C[i]; a=(q*s.S[i]).sum(1); h=(q*s.D[i]).sum(1); t=(q*s.T[i]).sum(1); rs,rh=s.rs[i],s.rh[i]; m=np.minimum(rs,rh); return (np.sqrt((a/rs)**2+(h/rh)**2+(t/m)**2)-1)*m,i,a,h
def fonds(a,b,k): h=np.clip(k-np.abs(a-b),0,None)/k; return np.minimum(a,b)-h*h*k*.25
def peau(L_,lo,hi,pas=PAS):
    """la surface commune à toutes les chaînes ; à chaque sommet : le long du corps, autour du corps, dos ou ventre"""
    ax=[np.arange(lo[k],hi[k]+pas,pas) for k in range(3)]; F=np.full([len(a) for a in ax],1.,np.float32)
    for c in L_:
        g=max(c.rs.max(),c.rh.max())+.10; a,b=c.C.min(0)-g,c.C.max(0)+g; sl=tuple(slice(max(0,np.searchsorted(ax[k],a[k])),np.searchsorted(ax[k],b[k])) for k in range(3)); G=np.stack(np.meshgrid(*[ax[k][sl[k]] for k in range(3)],indexing='ij'),-1); sh=G.shape[:3]
        if 0 in sh: continue
        P=G.reshape(-1,3); d0,_=c.arbre.query(P,distance_upper_bound=g,workers=2); ok=np.isfinite(d0); v=np.full(len(P),1.,np.float32); v[ok]=c.champ(P[ok])[0]; F[sl]=fonds(F[sl],v.reshape(sh),c.fond)
    F=gaussian_filter(F,.55); V_,Fa,_,_=marching_cubes(F,0.); V_=V_*pas+A_([a[0] for a in ax]); Q=np.stack([c.champ(V_)[0] for c in L_]); j=Q.argmin(0); U_=np.zeros((len(V_),3)); W=np.zeros(len(V_)); Ta=np.zeros(len(V_))
    for k,c in enumerate(L_):
        m=np.where(j==k)[0]
        if not len(m): continue
        _,i,a,h=c.champ(V_[m]); an=np.arctan2(a/c.rs[i],h/c.rh[i]); nb=max(6,round(tau*float(np.median(c.rs))/c.ech)); U_[m,0]=c.u[i]/c.ech+k*37; U_[m,1]=an/tau*nb+k*11; hh=h/np.maximum(np.hypot(a/c.rs[i]*c.rh[i],h),1e-6); W[m]=np.clip(.5-hh*.72,0,1) if c.ventre else 0; ray=np.sin(c.u[i]/.052+1.9*np.sin(3.1*hh+k)+.8*np.sin(c.u[i]/.11+k)); Ta[m]=np.clip(.38+.36*hh+.42*np.clip(ray*1.8-.45,-.25,1)*np.clip(.45+hh,0,1),0,1)
    c=L_[0]
    if c.poitrail:   # le poitrail, de face, prolonge le plastron du ventre
        m=np.where(j==0)[0]; q=V_[m]-c.C[0]; av=-(q*c.T[0]).sum(1); la=np.abs((q*c.S[0]).sum(1)); f=np.clip((av+.22)/.08,0,1)*np.clip((.235-la)/.05,0,1); W[m]=np.maximum(W[m],f); k=f>.42; U_[m[k],0]=(q[k]*c.D[0]).sum(1)/c.ech
    peau.quoi=j; return V_,Fa,U_,W,Ta      # quoi : la chaîne à laquelle appartient chaque sommet
def maille_peau(V_,Fa,U_,W,Ta):
    me=bpy.data.meshes.new('peau'); me.vertices.add(len(V_)); me.vertices.foreach_set('co',V_.astype('f4').ravel()); me.loops.add(3*len(Fa)); me.loops.foreach_set('vertex_index',Fa[:,::-1].astype('i4').ravel()); me.polygons.add(len(Fa)); me.polygons.foreach_set('loop_start',np.arange(0,3*len(Fa),3,dtype='i4')); me.polygons.foreach_set('use_smooth',np.ones(len(Fa),bool)); me.update()
    for n,ty,d,w in(('uv','FLOAT_VECTOR','vector',U_),('ventre','FLOAT','value',W),('tache','FLOAT','value',Ta)): a=me.attributes.new(n,ty,'POINT'); a.data.foreach_set(d,np.asarray(w,'f4').ravel())
    me.materials.append(X.peau_h); o=bpy.data.objects.new('peau',me); bpy.context.collection.objects.link(o)
    n=np.empty(3*len(V_),'f4'); me.vertices.foreach_get('normal',n); n=n.reshape(-1,3); c=np.empty(3*len(V_),'f4');
    if (n*(V_-V_.mean(0))).sum()<0: me.flip_normals()
    return o
# ---- la tête, sculptée une fois : le museau vers -Y, le dessus vers +Z, la nuque à l'origine
TETE={}
def sculpte_tete(pas=.0065):
    s=lambda k:(k,)  # deux moitiés
    H=[Chaine([(0,.06,.0),(0,-.05,.018),(0,-.17,.012),(0,-.30,-.008),(0,-.385,-.020)],[.082,.104,.074,.054,.038],[.080,.084,.062,.044,.030],(0,0,1),.03,False,.006,.030)]
    for k in(-1,1): H+=[Chaine([(k*.052,.02,.068),(k*.066,-.07,.076),(k*.050,-.16,.050)],[.020,.026,.012],[.018,.024,.010],(0,0,1),.022,False,.006,.030),Chaine([(k*.070,.04,-.030),(k*.082,-.03,-.030),(k*.060,-.12,-.022)],[.036,.044,.024],[.040,.044,.026],(0,0,1),.03,False,.006,.030),Chaine([(k*.026,-.345,.004),(k*.022,-.372,.006)],.016,.015,(0,0,1),.015,False,.006,.030),Chaine([(k*.046,-.16,-.022),(k*.040,-.27,-.030),(k*.018,-.375,-.034)],[.018,.017,.013],[.012,.012,.011],(0,0,1),.016,False,.006,.030)]
    M_=[Chaine([(0,.055,-.050),(0,-.06,-.066),(0,-.20,-.066),(0,-.330,-.058),(0,-.355,-.052)],[.066,.068,.046,.032,.018],[.030,.026,.021,.018,.012],(0,0,1),.02,True,.006,.030)]
    TETE['haut']=peau(H,(-.16,-.44,-.13),(.16,.16,.16),pas); TETE['bas']=peau(M_,(-.12,-.40,-.13),(.12,.13,.02),pas)
def tete(M0,ouvre,ferme_yeux=False):
    """une tête complète, posée par la matrice M0 ; ouvre : l'angle de la mâchoire"""
    O=[maille_peau(*TETE['haut'])]; O[0].name='tete'
    for k in(-1,1):
        O+=[tube('cor',[(k*.052,.030,.070),(k*.082,.095,.118),(k*.094,.165,.134),(k*.084,.225,.128)],lambda t:.027*(1-t)**.75+.003,X.os_h,res=3),tube('co2',[(k*.088,.030,-.005),(k*.128,.085,.008),(k*.150,.150,.004)],lambda t:.017*(1-t)**.75+.002,X.os_h,res=2),tube('co3',[(k*.076,.050,-.060),(k*.105,.105,-.072),(k*.118,.150,-.080)],lambda t:.013*(1-t)**.75+.002,X.os_h,res=2)]
        if not ferme_yeux: O+=spheres([(k*.088,-.105,.040)],.0215,X.oeil,2)+[tube('pup',[(k*.1075,-.108,.054),(k*.1095,-.110,.040),(k*.1075,-.108,.026)],.0050,X.nuit,res=1)]
        O+=spheres([(k*.028,-.392,.004)],.0085,X.nuit,1)
        # la collerette du camp, tendue sur trois épines
        E=[(k*.225,.030,.135),(k*.285,.110,.040),(k*.225,.150,-.090)]; b=[(k*.085,.030,.045),(k*.092,.040,.000),(k*.078,.045,-.045)]; O+=[voile(b,E,.022)]+[tube('epi',[p,A_(p)*.5+A_(q)*.5+A_((0,.004,.008)),q],lambda t:.0085*(1-t)+.002,X.os_h,res=1) for p,q in zip(b,E)]
        O+=[tube('dh',[(k*(.052-.034*i/6+.004),-.175-.033*i,-.040),(k*(.050-.034*i/6),-.178-.033*i,-.040-(.052 if i in(1,5) else .026))],lambda t:.0085*(1-t)+.001,X.os_h,res=1) for i in range(7)]
    O+=[tube('cre',[(0,-.02,.10),(0,.03,.135)],lambda t:.012*(1-t)+.002,X.os_h,res=1)]
    B=[maille_peau(*TETE['bas']),]+[tube('db',[(k*(.046-.030*i/6),-.165-.030*i,-.045),(k*(.044-.030*i/6),-.168-.030*i,-.045+(.044 if i==5 else .022))],lambda t:.0075*(1-t)+.001,X.os_h,res=1) for k in(-1,1) for i in range(7)]; B[0].name='mach'
    pal=[boite('pal',-.052,.052,-.20,.05,-.050,-.034,X.gueule,.012)]; lg=[boite('lan',-.040,.040,-.26,.04,-.050,-.040,X.gueule,.008)]
    if ouvre>.18: lg+=[tube('lgu',[(0,-.12,-.034),(0,-.26,-.022),(0,-.36,-.040),(0,-.43,-.030)],lambda t:.013*(1-t*.6),X.gueule,res=2)]+[tube('lgf',[(0,-.425,-.031),(k*.022,-.475,-.022),(k*.034,-.515,-.032)],lambda t:.007*(1-t)+.001,X.gueule,res=1) for k in(-1,1)]
    q=M.Translation((0,.045,-.048))@M.Rotation(ouvre,4,'X')@M.Translation((0,-.045,.048))
    for o in B+lg: o.matrix_basis=q@o.matrix_basis
    O+=B+lg+pal
    for o in O: o.matrix_basis=M0@o.matrix_basis
    return O
def voile(P,Q,feston=.03,ep=.004,m=5):
    """une membrane tendue entre les racines P et les pointes Q, son bord libre creusé en festons"""
    P,Q=A_(P,float),A_(Q,float); vs=[];fs=[];b=[]; n=len(P); K=5
    for i in range((n-1)*K+1):
        t=i/K; j=min(int(t),n-2); f=t-j; p=P[j]*(1-f)+P[j+1]*f; q=Q[j]*(1-f)+Q[j+1]*f; q=q-(q-p)*(4*f*(1-f))*feston/max(np.linalg.norm(q-p),1e-6)*2.2
        for k in range(m+1): vs.append(tuple(p+(q-p)*k/m)); b.append(k/m)
    c=m+1; fs=[(i*c+k,i*c+k+1,(i+1)*c+k+1,(i+1)*c+k) for i in range((n-1)*K) for k in range(m)]; o=objet('voile',vs,fs,X.crete); a=o.data.attributes.new('bord','FLOAT','POINT'); a.data.foreach_set('value',A_(b,'f4')); so=o.modifiers.new('ep','SOLIDIFY'); so.thickness=ep*2; so.offset=0; return o
def crete(c,a,b,h,n,rec=.35):
    """une crête le long du dos de la chaîne c, de la fraction a à b ; h(t) : sa hauteur ; ses épines penchent vers l'arrière"""
    N_=len(c.C); I=[int((a+(b-a)*i/n)*(N_-1)) for i in range(n+1)]; P=[c.C[i]+c.D[i]*c.rh[i]*.90 for i in I]; H=[h(j/n) for j in range(n+1)]; Q=[p+c.D[i]*q*(1-.25*rec)-c.T[i]*q*rec*c.sens for p,i,q in zip(P,I,H)]
    return [voile(P,Q,.034)]+[tube('ept',[p,p*.45+q*.55+c.D[i]*.006,q+(q-p)*.12],lambda t:.0125*(1-t)+.003,X.os_h,res=1) for p,q,i in zip(P,Q,I)]
def collier(c,f,l=.052):
    """un collier d'or ciselé autour du cou, un saphir au poitrail"""
    i=int(f*(len(c.C)-1)); R3=M(((c.S[i][0],c.D[i][0],c.T[i][0],c.C[i][0]),(c.S[i][1],c.D[i][1],c.T[i][1],c.C[i][1]),(c.S[i][2],c.D[i][2],c.T[i][2],c.C[i][2]),(0,0,0,1))); r=max(c.rs[i],c.rh[i])*1.02
    O=[rond('col',(0,0,0),[(r*.96,-l),(r+.020,-l*.95),(r+.014,-l*.55),(r+.030,-l*.25),(r+.030,l*.25),(r+.014,l*.55),(r+.020,l*.95),(r*.96,l)],X.or_h,26)]+spheres([((r+.024)*cos(tau*k/10),(r+.024)*sin(tau*k/10),0) for k in range(10) if k not in(7,8)],.011,X.or_h,1)+[rond('cha',(0,0,0),[(.040,0),(.040,.016),(.030,.022),(.030,.010)],X.or_h,14)]+spheres([(0,0,.010)],.030,X.saphir,2)
    for o in O[-2:]: o.matrix_basis=M.Translation((0,-(r+.020),0))@M.Rotation(pi/2,4,'X')@M.Scale(1.0,4)@o.matrix_basis
    for o in O: o.matrix_basis=R3@o.matrix_basis
    return O
# ---- la pose
#    chaque cou : sa base, l'élan de départ, la place de la tête (x, y, z), sa visée ; du centre vers le bas
COUS=[((0,-.46,1.16),(0,.30,1),(0,-.86,2.52),(0,-1,-.36)),((-.20,-.52,1.12),(-.50,.10,1),(-.64,-1.16,2.14),(-.26,-1,-.34)),((.20,-.52,1.12),(.50,.10,1),(.64,-1.16,2.14),(.26,-1,-.34)),((-.37,-.46,.98),(-1,.05,.80),(-1.20,-.84,1.72),(-.55,-1,-.28)),((.37,-.46,.98),(1,.05,.80),(1.20,-.84,1.72),(.55,-1,-.28)),((-.20,-.80,.86),(-.60,-.70,.60),(-.56,-1.66,1.16),(-.16,-1,-.16)),((.20,-.80,.86),(.60,-.70,.60),(.56,-1.66,1.16),(.16,-1,-.16))]
RC=[.142,.134,.134,.128,.128,.122,.122]
PATTES=[(-1,-.44),(1,-.44),(-1,.52),(1,.52)]
def bezier(b,e,h,v,L1,L2,n=26): b,e,h,v=map(lambda q:A_(q,float),(b,e,h,v)); e=e/np.linalg.norm(e); v=v/np.linalg.norm(v); p1=b+e*L1; p2=h-v*L2; t=np.linspace(0,1,n)[:,None]; return (1-t)**3*b+3*(1-t)**2*t*p1+3*(1-t)*t*t*p2+t**3*h
def pas(s,x,S,D=.62,H=.17,recul=.10):
    """la marche d'une grande bête : quatre longues foulées décalées d'un quart de tour (patte arrière puis avant du même côté) ; S : la demi-course du pied au sol, D : la part du temps où il y reste.
    `talon` : le talon qui se lève en fin d'appui ; `pointe` : le pied qui pend quand la patte passe. La bête avance de 2 S / D par cycle (engins_gestes.py : foulee)."""
    s['pas']=True; s['talon']=[0.]*4; s['pointe']=[0.]*4
    for k,ph in enumerate((.75,.25,0,.5)):
        f=(x+ph)%1; c,yp=PATTES[k]; ar=yp>0
        if f<D: t=f/D; y=-S+2*S*t; z=0; s['talon'][k]=(.62 if ar else .50)*lis(.60,1.05,t)
        else: t=(f-D)/(1-D); y=S-2*S*lis(0,1,t); b=.62*sin(pi*min(1,t/.72))**2 if t<.72 else 0; s['pointe'][k]=b; s['talon'][k]=(.50 if ar else .40)*(1-lis(0,.45,t)); z=H*sin(pi*t)+.27*sin(b)
        s['pieds'][k]+=A_((c*(.05 if ar else 0),y-(recul if ar else 0),z))
def patte(s,k,h,f,dp,ge,L):
    """en marche : l'épaule suit le pied, le talon et la pointe tournent, les os gardent leur longueur ; rend la hanche, le poignet, le genou et la rotation du pied"""
    if not s.get('pas'): return h,f+A_(dp,float),ge,lambda v:A_(v,float)
    av=PATTES[k][1]<0; y=s['pieds'][k][1]+(0 if av else .10); h=h+A_((0,(.17 if av else .07)*y,0)); a=s['talon'][k]+s['pointe'][k]; b=s['pointe'][k]
    q=A_(dp,float)+A_((0,.10,0)); po=f-A_((0,.10,0))+A_((0,q[1]*cos(a)-q[2]*sin(a),q[1]*sin(a)+q[2]*cos(a))); d=po-h; l=np.linalg.norm(d); n=A_((0,-d[2],d[1])); n=n/np.linalg.norm(n)*(1 if av else -1); pl=max(.0036,L*L-l*l/4)**.5
    return h,po,(h+po)/2+n*pl+A_((PATTES[k][0]*.10,0,0)),lambda v:A_((v[0],v[1]*cos(b)-v[2]*sin(b),v[1]*sin(b)+v[2]*cos(b)))
def etat(g,x):
    """les nombres de la pose : corps, pattes, et pour chaque tête un décalage, une visée, une gueule"""
    w=tau*x; s=dict(corps=A_((0,0,0),float),tangue=0.,roule=0.,pieds=[A_((0,0,0),float) for _ in range(4)],tetes=[dict(d=A_((0,0,0),float),v=A_((0,0,0),float),g=.05,cou=1.) for _ in range(7)],queue=0.,q2=0.,mort=0.)
    vie=1.
    for j,t in enumerate(s['tetes']):   # les têtes ne sont jamais immobiles : chacune son rythme
        a=w+j*2.4; t['d']+=A_((.055*sin(a),.045*sin(a+1.1),.045*sin(a+2.3)))*vie; t['v']+=A_((.13*sin(a+.7),0,.09*sin(a+1.9))); t['g']=.06+.10*max(0,sin(a+.4))**3
    s['queue']=.22*sin(w); s['q2']=.22*cos(w); s['corps'][2]=.010*sin(w)
    if g=='marche':   # le pas : une patte à la fois ou presque, le corps roule d'une épaule à l'autre
        pas(s,x,.52,H=.13); s['corps']+=A_((.045*sin(w),0,.026*sin(2*w))); s['roule']=.060*sin(w+.5); s['tangue']=.022*sin(2*w+.8); s['queue']=.34*sin(w); s['q2']=.34*cos(w)
        for j,t in enumerate(s['tetes']): t['d']+=A_((0,-.03+.05*sin(2*w+j),.03*sin(2*w+j*.8)))
    if g=='attaque':   # elle se ramasse, puis les têtes fondent l'une après l'autre, gueule ouverte
        ram=rampe(x,[(0,0),(.22,1),(.40,-.55),(.62,-.35),(1,0)]); s['corps']+=A_((0,.10*ram,-.05*max(ram,0)+.02*max(-ram,0))); s['tangue']=-.10*max(ram,0)+.07*max(-ram,0)
        for j,(t,dep) in enumerate(zip(s['tetes'],(.20,.28,.24,.36,.34,.30,.26))):
            q=(x-dep)/.40; m=rampe(q,[(-.55,0),(0,-.32),(.32,1),(.50,.92),(1.1,0)]); av,ap=max(m,0),max(-m,0); b=COUS[j][2]; but=A_((b[0]*.72,-2.05+.12*abs(b[0]),(.82,.94,.90,.86,.88,.56,.60)[j])); t['d']=t['d']*(1-av)+(but-A_(b))*av*.94+A_((0,.62,.18))*ap; t['v']+=A_((0,0,.30*ap-.10*av)); t['g']=rampe(q,[(-.5,.08),(.02,.75),(.27,.98),(.36,.10),(.6,.10),(1.1,.06)])
        s['queue']=.5*sin(w);
    if g=='touche':
        k=sin(pi*x)*(1-.4*x); s['corps']+=A_((0,.09*k,-.04*k)); s['tangue']=-.10*k
        for j,t in enumerate(s['tetes']): t['d']+=A_((.10*sin(j*2),.26,.10*cos(j*3)))*k; t['v']+=A_((.3*sin(j*2.2),0,.35))*k; t['g']=.06+.55*k
    if g=='mort':
        s['mort']=x; d=lis(.10,.62,x); s['corps']+=A_((.05*d,.05*d,-.60*d)); s['roule']=.20*lis(.2,.7,x); s['tangue']=.03*d
        for k,(c,y) in enumerate(PATTES): s['pieds'][k]+=A_((c*(.40 if y<0 else .46),(-.20 if y<0 else .10),0))*lis(.12,.60,x)
        SOL=[(.16,-1.72),(-.66,-1.62),(.80,-1.50),(-1.22,-1.06),(1.26,-.92),(-.24,-1.96),(.48,-1.98)]
        for j,t in enumerate(s['tetes']):
            dep=(.30,.16,.24,.08,.12,.05,.20)[j]; cri=lis(0,.14,x)*(1-lis(dep,dep+.18,x)); e=lis(dep,dep+.42,x)**1.5; reb=.05*sin(pi*min(1,max(0,(x-dep-.42)/.14)))*(x>dep+.42); b=A_(COUS[j][2]); t['d']=t['d']*(1-e)+A_((.0,.12,.16))*cri+(A_((SOL[j][0],SOL[j][1],.10+reb))-b)*e; t['v']=t['v']*(1-e)+A_((.25*sin(j*1.7)*e,0,.5*cri+.26*e)); t['g']=.08+.80*cri+(.22+.1*(j%3))*e; t['cou']=1-e
        s['queue']=.25*(1-d); s['q2']=.2*(1-d)
    return s
def rot(p,tg,rl,c=(0,0,.95)):
    p=A_(p,float)-c; ca,sa=cos(tg),sin(tg); p=A_((p[0],p[1]*ca-p[2]*sa,p[1]*sa+p[2]*ca)); cb,sb=cos(rl),sin(rl); return A_((p[0]*cb+p[2]*sb,p[1],-p[0]*sb+p[2]*cb))+c
def monte(g,x):
    s=etat(g,x); B=lambda p:rot(p,s['tangue'],s['roule'])+s['corps']; Bv=lambda v:rot(A_(v)+A_((0,0,.95)),s['tangue'],s['roule'])-A_((0,0,.95)); L_=[]; O=[]; mo=s['mort']
    dos_=Bv((0,0,1)); aplat=1-.16*lis(.2,.6,mo)
    tr=Chaine([B(p) for p in((0,-.86,.80),(0,-.58,.90),(0,-.18,.90),(0,.24,.80),(0,.60,.76),(0,.86,.72))],[.30,.480,.450,.375,.345,.20],[A_(.30)*aplat,.455*aplat,.425*aplat,.345*aplat,.320*aplat,.20],dos_,.12,ech=.070); tr.poitrail=True; L_.append(tr)
    # la queue, qui balaie le sol et finit en palme
    q0=B((0,.80,.73)); zq=lambda z:z*(1-lis(.1,.6,mo))+.10*lis(.1,.6,mo); Q=[q0,q0+A_((.10*s['queue'],.32,-.13*(1-lis(.1,.6,mo)*.6))),A_((.10+.35*s['queue'],1.42,max(.13,zq(.36)))),A_((.34+.5*s['q2'],1.78,max(.10,zq(.15)))),A_((.74+.45*s['q2'],2.00,.085)),A_((1.10+.35*s['queue'],1.94,.075)),A_((1.36+.30*s['queue'],1.72,.10))]
    qu=Chaine(Q,[.275,.245,.195,.146,.104,.066,.026],[.265,.235,.185,.138,.098,.062,.024],(0,0,1),.12,ech=.062); L_.append(qu)
    # les pattes : épaule ou hanche, coude ou genou, poignet, quatre doigts griffus
    for k,(c,y) in enumerate(PATTES):
        av=y<0; h=B((c*(.38 if av else .33),y,.80 if av else .74)); f=A_((c*(.70 if av else .66),y+(-.05 if av else .06),0))+s['pieds'][k]; pl=lis(.12,.6,mo); po=f+A_((0,.10 if av else .13,.15*(1-.55*pl))); m=(h+po)/2; l=np.linalg.norm(h-po); fl=max(0,.92-l)**.5*.46; ge=m+A_((c*(.22-.16*pl),(.55 if av else -.62)*fl*(1-pl)+(.06 if av else -.10)*(1-pl),.05+.10*pl*(1-pl))); ge[2]=max(ge[2],.13); h,po,ge,Rp=patte(s,k,h,f,(0,.10 if av else .13,.15*(1-.55*pl)),ge,.425)
        L_+=[Chaine([h,h*.45+ge*.55+A_((c*.02,0,.02)),ge],[.245,.222,.140],[.285 if av else .315,.245 if av else .275,.146],(0,-1 if av else 1,.2),.11,False,ech=.058),Chaine([ge,ge*.55+po*.45,po],[.144,.140,.102],[.148,.156,.104],(0,-1,.2),.06,False,ech=.052),Chaine([po,f+Rp((0,.02,.070)),f+Rp((0,-.09,.055))],[.104,.140,.128],[.100,.092,.066],(0,0,1),.05,False,ech=.046)]
        for i,a in enumerate((-.62,-.20,.20,.62)):
            u=Rp((sin(a)+c*.10,-cos(a),0)); p0=f+Rp((0,-.04,.050))+u*.03; p1=f+Rp((0,-.04,.052))+u*.15; p2=f+Rp((0,-.04,.030))+u*.215; L_.append(Chaine([p0,p1,p2],[.056,.052,.038],[.054,.050,.038],(0,0,1),.03,False,ech=.04)); O.append(tube('gri',[p2-u*.01+A_((0,0,.012)),p2+u*.070+A_((0,0,.020)),p2+u*.140-A_((0,0,.022))],lambda t:.036*(1-t)**.7+.002,X.griffe,res=3))
        O.append(tube('erg',[po+A_((0,.05,-.02)),po+A_((0,.13,-.03)),po+A_((0,.17,-.075))],lambda t:.020*(1-t)**.7+.002,X.griffe,res=2))
    # les sept cous et leurs têtes
    for j,((b,e,h,v),t,r) in enumerate(zip(COUS,s['tetes'],RC)):
        b=B(b); e=Bv(e); u=lis(.05,.5,mo) if mo else 0; e=e*(1-u)+A_((b[0]*2.2,-1,.10))*u; H_=A_(h)+t['d']+s['corps']*(.6,.6,.6*(1-u)); H_[2]=max(H_[2],.115); vi=unit(A_(v)+t['v']); d=np.linalg.norm(H_-b); C=bezier(b,e,H_,vi,.62*d*(1-.35*u),.52*d*(1-.25*u)); ra=np.interp(np.linspace(0,1,26),[0,.12,.45,.86,1],[1.70,1.32,1.0,.80,.80])*r; C[:,2]=np.maximum(C[:,2],ra*.92); D_=unit(A_([(0,1,1)]*26)*(1-u)+A_([(0,.05,1)]*26)*u)
        c=Chaine(C,ra*.96,ra,D_,.085,ech=.046); L_.append(c); O+=crete(c,.16,.90,lambda q:.065+.105*sin(pi*min(1,.18+q*.75)),9)+collier(c,.70)
        i=len(c.C)-1; T_,D,S=c.T[i],c.D[i],c.S[i]; k=1.24*r/.10; Rm=M(((-S[0]*k,-T_[0]*k,D[0]*k,H_[0]),(-S[1]*k,-T_[1]*k,D[1]*k,H_[1]),(-S[2]*k,-T_[2]*k,D[2]*k,H_[2]),(0,0,0,1))); O+=tete(Rm,t['g'],mo>.75)
    lo=np.min([c.C.min(0)-max(c.rs.max(),c.rh.max()) for c in L_],0)-.05; hi=np.max([c.C.max(0)+max(c.rs.max(),c.rh.max()) for c in L_],0)+.05; O.append(maille_peau(*peau(L_,lo,hi)))
    O+=crete(tr,.12,.96,lambda q:.13+.24*sin(pi*(.12+.80*q)),9)+crete(qu,.02,.86,lambda q:.16*(1-q)+.06,11)
    # la palme de la queue
    i=len(qu.C)-1; p,T_,D=qu.C[i],qu.T[i],qu.D[i]; S=np.cross(T_,D); P=[p-T_*.10+S*q*.02 for q in(-1,-.5,0,.5,1)]; Q_=[p+T_*l+S*w_+D*.03 for l,w_ in((.06,-.24),(.24,-.17),(.33,0),(.24,.17),(.06,.24))]; O+=[voile(P,Q_,.05)]+[tube('ept',[a,(a+b)/2+D*.012,b],lambda t:.012*(1-t)+.002,X.os_h,res=1) for a,b in zip(P,Q_)]
    return O
from engins_gestes import GESTES
CADRE=(760,700,380,420)
class Hydre:
    def __init__(s): s.cap=bpy.data.objects.new('cap',None); bpy.context.scene.collection.objects.link(s.cap); s.cap.scale=(.86,)*3; s.mob=[]; sculpte_tete()
    def pose(s,g,i):
        q=GESTES['hydre'][g]; x=i/q['n'] if q.get('boucle',True) else i/max(1,q['n']-1); [bpy.data.objects.remove(o) for o in s.mob]; [bpy.data.meshes.remove(e) for e in list(bpy.data.meshes) if not e.users]; [bpy.data.curves.remove(e) for e in list(bpy.data.curves) if not e.users]; graine(7); random.seed(7); s.mob=monte(g,x)
        for o in s.mob: o.parent=s.cap
        bpy.context.view_layer.update()
    def tourne(s,k): s.cap.rotation_euler=(0,0,cran(k)*pi/4); bpy.context.view_layer.update()
def principal(nom='hydre',mat=matieres_hydre,Bete=Hydre,CADRE=CADRE):
    import time; from engins import terre; t0=time.time(); mode=sys.argv[1]; mat(); N=Bete(); D_=f'{R_}/sortie/troupes/{nom}'; os.makedirs(D_,exist_ok=True)
    if mode in('essai','rendu'):
        sc=eclaire(int(os.environ.get('ECH','14')),int(os.environ.get('COEURS','1'))); appoint(); reflets(sc); terre(); sc.render.use_persistent_data=True; sc.cycles.adaptive_threshold=.03; sc.cycles.max_bounces=4; sc.cycles.use_denoising=True; camera_jeu(sc,*CADRE,PX)
        if os.environ.get('VUE'): z,la,az,el=map(float,os.environ['VUE'].split(',')); az,el=az*pi/180,el*pi/180; t=int(os.environ.get('TAILLE','900')); co=sc.camera; d=V((sin(az)*cos(el),-cos(az)*cos(el),sin(el))); co.data.ortho_scale=la; co.location=V((0,float(os.environ.get('Y0','0')),z))+d*60; co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); sc.render.resolution_x=t; sc.render.resolution_y=int(t*.75)      # une vue de près, pour contrôler
    if mode=='essai':
        from PIL import Image; out=sys.argv[3]; r=[]
        for b in sys.argv[2].split(';'):
            g,ks=b.split(':'); g,_,i=g.partition('@'); N.pose(g,int(i or 0)); print('pose',round(time.time()-t0),'s',sum(len(o.data.polygons) for o in N.mob if o.type=='MESH'),flush=True)
            for k in ks.split('.'): N.tourne(k); sc.render.filepath=out+'_t.png'; bpy.ops.render.render(write_still=True); q=Image.open(out+'_t.png').convert('RGBA'); f=Image.new('RGBA',q.size,(104,128,52,255)); f.alpha_composite(q); r.append(f.convert('RGB').copy()); print(g,k,round(time.time()-t0),'s',flush=True)
        S_=Image.new('RGB',(sum(q.width for q in r),r[0].height)); x=0
        for q in r: S_.paste(q,(x,0)); x+=q.width
        S_.save(out); os.remove(out+'_t.png'); print('FINI',S_.size)
    if mode=='ombre': from engins import ombres_portees; ombres_portees(nom,GESTES[nom],lambda g,i:(N.tourne(0),N.pose(g,i)))
    if mode=='rendu':
        for b in sys.argv[2].split(';'):
            g,ks=b.split(':')
            for i in range(GESTES[nom][g]['n']):
                F=[(k,f'{D_}/{g}_{k}_{i:02d}.png') for k in ks.split('.')]; F=[q for q in F if not os.path.exists(q[1])]
                if not F: continue
                N.pose(g,i)
                for k,f in F: N.tourne(k); serre(sc); sc.render.filepath=f[:-4]+'.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(f[:-4]+'.tmp.png',f)
        print('FINI hydre',sys.argv[2],round(time.time()-t0),'s')
if __name__=='__main__': principal()
