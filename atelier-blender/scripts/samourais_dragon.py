# samourais_dragon.py : le grand dragon des Samouraïs, d'après l'image de référence : un long corps qui ondule, des écailles au bleu du camp, un ventre clair à plaques, crinière, crête et panache nacrés,
# bois d'or, longues moustaches, et la perle lumineuse dans la patte droite. Il tient la place de l'Hydre.
#   samourais_dragon.py essai <geste@image:dir.dir;...> <sortie.png>      samourais_dragon.py rendu <geste:dir.dir;...>      samourais_dragon.py ombre
# Repère : l'avant vers -Y, le sol à z=0. Le fil du corps est une suite de vingt points, de la nuque (0) au bout de la queue (19).
import hydre as H_
from hydre import *
from dragon import lig
from tenues import metal_
from scipy.interpolate import CubicSpline,PchipInterpolator
BRO=f'{R_}/broderies'; NOM='sam-dragon'; CADRE=(1000,900,470,560); TAILLE=.93; PRES='PORTRAIT' in os.environ or 'VUE' in os.environ
FIL=A_([(0,-.93,2.42),(0,-.80,2.34),(0,-.69,2.03),(0,-.90,1.66),(0,-1.10,1.30),(0,-1.06,.99),(0,-.72,.88),(.02,-.28,1.02),(.07,.12,1.18),(.10,.46,1.04),(.06,.76,.78),(-.04,1.06,.92),(-.12,1.32,1.30),(-.12,1.64,1.42),(-.05,1.94,1.22),(.0,2.22,.90),(.05,2.60,.70),(.16,2.98,.74),(.28,3.24,1.04),(.34,3.30,1.36)],float)
RS=[.135,.155,.170,.200,.245,.285,.285,.250,.235,.230,.230,.235,.235,.235,.230,.215,.165,.118,.074,.034]; RH=[.140,.160,.175,.200,.240,.280,.280,.250,.240,.235,.235,.240,.240,.240,.235,.215,.165,.118,.074,.034]
SOL=A_([(.62,-1.92,.17),(.56,-1.80,.17),(.36,-1.56,.17),(.10,-1.36,.19),(-.08,-1.14,.22),(-.06,-.92,.25),(.08,-.62,.25),(.30,-.30,.23),(.42,.06,.22),(.30,.42,.22),(.04,.68,.22),(-.26,.92,.22),(-.42,1.26,.22),(-.30,1.62,.22),(-.02,1.90,.22),(.12,2.18,.20),(.10,2.56,.15),(.24,2.90,.11),(.54,3.06,.08),(.86,2.96,.05)],float)
AVANT,ARRIERE=5.55,15.0      # où s'attachent les pattes, le long du fil
rad=math.radians; un=lambda v:A_(v,float)/max(float(np.linalg.norm(v)),1e-9)
# ---- matières
def attr(t,n,s='Vector'): a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name=n; return a.outputs[s]
def mth(t,op,a,b=None):
    n=t.nodes.new('ShaderNodeMath'); n.operation=op
    for i,x in enumerate((a,b)):
        if x is None: continue
        if isinstance(x,(int,float)): n.inputs[i].default_value=x
        else: L(t,x,n.inputs[i])
    return n.outputs[0]
def m_ecailles():
    """des écailles en tuiles, bleues, un reflet à la pointe ; près du ventre elles tournent au nacré ; le ventre est fait de larges plaques crème en chevron"""
    m,t,p=nt('peau-s'); N=t.nodes.new; u=N('ShaderNodeSeparateXYZ'); L(t,attr(t,'uv'),u.inputs[0]); c=N('ShaderNodeCombineXYZ'); L(t,mth(t,'MULTIPLY',u.outputs[1],.25),c.inputs[0]); L(t,mth(t,'MULTIPLY',u.outputs[0],-.25),c.inputs[1])
    i=N('ShaderNodeTexImage'); i.image=bpy.data.images.load(f'{BRO}/atl-ecailles.png',check_existing=True); i.image.colorspace_settings.name='Non-Color'; i.interpolation='Cubic'; L(t,c.outputs[0],i.inputs[0]); s=N('ShaderNodeSeparateColor'); L(t,i.outputs[0],s.inputs[0]); h,to,bo=s.outputs
    ve=attr(t,'ventre','Fac'); ta=attr(t,'tache','Fac'); n=bruit(t,3.1,4)
    k=ramp(t,to,[(.0,(.0035,.016,.100)),(.5,(.0070,.036,.205)),(1.,(.014,.070,.350))]); k=mixc(t,plage(t,h,.45,.95,0,.50),k,(.032,.140,.56)); k=mixc(t,plage(t,ta,.55,1.,0,.60),k,(.0035,.016,.105)); k=mixc(t,plage(t,n.outputs[0],.52,.75,0,.35),k,(.004,.026,.19))
    k=mixc(t,mth(t,'MULTIPLY',plage(t,ve,.40,.66,0,.80),plage(t,h,.25,.75,.35,1)),k,(.10,.42,.52)); k=mixc(t,plage(t,bo,.0,.35,.0,.0),k,(.002,.006,.03)); k=mixc(t,plage(t,h,.0,.38,.92,0),k,(.0010,.004,.022))
    f=mth(t,'FRACT',mth(t,'ADD',mth(t,'MULTIPLY',u.outputs[0],.50),mth(t,'MULTIPLY',attr(t,'chev','Fac'),1.1))); v=ramp(t,f,[(.0,(.19,.115,.055)),(.10,(.50,.37,.21)),(.55,(.70,.58,.40)),(.92,(.80,.70,.52)),(1.,(.42,.29,.15))]); e=plage(t,ve,.695,.735,0,1); k=mixc(t,e,k,v); L(t,creuse(t,k,.14,.62,(.004,.012,.030)),p.inputs['Base Color'])
    g=N('ShaderNodeMix'); L(t,e,g.inputs[0]); L(t,h,g.inputs[2]); L(t,ramp(t,f,[(0,(0,)*3),(.13,(.75,)*3),(.9,(1,)*3),(1,(0,)*3)]),g.inputs[3]); bosse(t,p,g.outputs[0],.85,.030); L(t,plage(t,h,.2,.9,.55,.30),p.inputs['Roughness']); p.inputs['Coat Weight'].default_value=.25; p.inputs['Coat Roughness'].default_value=.18; p.inputs['Specular IOR Level'].default_value=.55; return m
def m_nacre():
    """le crin nacré : blanc d'argent, l'ombre bleutée à la racine, des reflets rose, lilas et turquoise qui courent le long des mèches"""
    m,t,p=nt('nacre-s'); N=t.nodes.new; s=N('ShaderNodeSeparateXYZ'); L(t,attr(t,'brin'),s.inputs[0]); u,a,r=s.outputs; c=N('ShaderNodeCombineXYZ'); L(t,mth(t,'MULTIPLY',u,1.6),c.inputs[0]); L(t,mth(t,'MULTIPLY',a,7.),c.inputs[1]); L(t,mth(t,'MULTIPLY',r,31.),c.inputs[2])
    f=N('ShaderNodeTexNoise'); f.inputs['Scale'].default_value=2.2; f.inputs['Detail'].default_value=3; L(t,c.outputs[0],f.inputs['Vector']); c2=N('ShaderNodeCombineXYZ'); L(t,mth(t,'MULTIPLY',u,2.2),c2.inputs[0]); L(t,mth(t,'MULTIPLY',a,1.2),c2.inputs[1]); L(t,mth(t,'MULTIPLY',r,17.),c2.inputs[2]); g=N('ShaderNodeTexNoise'); g.inputs['Scale'].default_value=1.3; L(t,c2.outputs[0],g.inputs['Vector'])
    k=ramp(t,f.outputs[0],[(.26,(.42,.40,.42)),(.42,(.80,.77,.76)),(.60,(.98,.95,.92))]); ir=ramp(t,g.outputs[0],[(.30,(.42,.86,.84)),(.40,(.80,.82,.95)),(.50,(1.,.98,.96)),(.60,(.98,.76,.86)),(.74,(.60,.82,.95))]); k=mixc(t,.55,k,mixc(t,1.,k,ir,'MULTIPLY')); k=mixc(t,plage(t,u,.0,.30,.50,0),k,(.26,.25,.30)); L(t,creuse(t,k,.07,.45,(.16,.17,.22)),p.inputs['Base Color'])
    bosse(t,p,f.outputs[0],.55,.012); p.inputs['Roughness'].default_value=.38; p.inputs['Sheen Weight'].default_value=.12; p.inputs['Subsurface Weight'].default_value=.0; p.inputs['Specular IOR Level'].default_value=.5; return m
def m_perle():
    m,t,p=nt('perle-s'); lw=t.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.45; n=bruit(t,3.4,2); k=ramp(t,mth(t,'ADD',lw.outputs['Facing'],mth(t,'MULTIPLY',mth(t,'SUBTRACT',n.outputs[0],.5),1.3)),[(.04,(.70,.56,.34)),(.24,(.62,.33,.40)),(.42,(.16,.46,.52)),(.62,(.27,.20,.58)),(.88,(.60,.46,.55))]); L(t,k,p.inputs['Base Color']); L(t,k,p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=.55; p.inputs['Roughness'].default_value=.08; p.inputs['Coat Weight'].default_value=.6; X.perle=m; return p
def matieres_dragon_s():
    matieres_hydre(); X.peau_h=m_ecailles(); X.nacre=m_nacre(); X.eclat=m_perle(); X.or_s=metal_('or-dr',(.78,.47,.130),.25,.40,patine=(.135,.055,.016),martele=.16,vieux=.9); X.or_l=metal_('or-dl',(.78,.47,.130),.22,.25,patine=(.20,.090,.026),martele=.05,vieux=.5); X.griffe=X.or_s; X.croc=m_uni('croc-s',(.78,.70,.54),.35,0,.15); X.moust=m_uni('moust-s',(.78,.70,.55),.45,0,.12); X.oreille=m_uni('oreille-s',(.010,.050,.27),.5,0,.25); X.rose=m_uni('rose-s',(.40,.16,.13),.6,0,.2)
    X.oeil=m_uni('oeil-s',(.02,.30,.95),.12,0,.02); q=X.oeil.node_tree.nodes['Principled BSDF']; q.inputs['Emission Color'].default_value=(.02,.30,1.,1); q.inputs['Emission Strength'].default_value=.8; import morts_matieres as MM; X.halo=MM.halo_('halo-s',(.70,.88,1.),.035 if PRES else .055,3.0); X.equipe=list(X.equipe)+[X.peau_h]; return X
# ---- des formes par lots : tout un pelage, toutes les griffes, en un seul objet
def maille_q(nom,P,F,mat,**at):
    me=bpy.data.meshes.new(nom); P=np.asarray(P,'f4'); F=np.asarray(F,'i4'); k=F.shape[1]; me.vertices.add(len(P)); me.vertices.foreach_set('co',P.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,k,dtype='i4')); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); me.update(calc_edges=True)
    for n,v in {'repos':P,**at}.items(): v=np.asarray(v,'f4'); d=v.ndim==2; me.attributes.new(n,'FLOAT_VECTOR' if d else 'FLOAT','POINT').data.foreach_set('vector' if d else 'value',v.ravel())
    me.materials.append(mat); o=bpy.data.objects.new(nom,me); bpy.context.collection.objects.link(o); return o
def tourne_v(v,ax,a):
    """v tourné de l'angle a autour de ax (unitaire) ; tout en tableaux"""
    c,s=np.cos(a)[...,None],np.sin(a)[...,None]; return v*c+np.cross(ax,v)*s+ax*(ax*v).sum(-1,keepdims=True)*(1-c)
class Meches:
    """un lot de mèches : chacune part de p vers d, tourne de `tour` radians vers `vers`, longueur l, largeur w ; elle s'enfle puis s'effile"""
    def __init__(s): s.q=[]
    def met(s,p,d,vers,tour,l,w,onde=.35,ep=.40,reb=1.): s.q.append((*p,*d,*vers,tour,l,w,onde,ep,reb,random.random(),random.random()))
    def fin(s,mat,ph=0.,vent=.10,M0=None,nom='crins',m=17,K=8,tombe=0.):
        q=A_(s.q,float); p,d,e=q[:,:3],unit(q[:,3:6]),q[:,6:9]; tour,l,w,onde,ep,rb,r1,r2=q[:,9:].T
        if M0 is not None: R=A_(M0)[:3,:3]; k=np.linalg.norm(R[:,0]); p=p@R.T+A_(M0)[:3,3]; d=unit(d@R.T); e=e@R.T; l,w=l*k,w*k
        e=e-(e*d).sum(1,keepdims=True)*d; e=unit(e+1e-6); ax=np.cross(d,e); t=np.linspace(0,1,m); f=ph+r1*tau; reb=rb*(.55+.6*r2); an=(tour+vent*np.sin(f))[:,None]*t**1.35-reb[:,None]*np.clip((t-.45)/.55,0,1)**1.6*1.5+onde[:,None]*np.sin(tau*(t*.80-.06))[None]*(1-.25*t)-onde[:,None]*np.sin(tau*-.06)+vent*1.3*np.sin(f[:,None]-t*3.2)*t
        dt=tourne_v(np.repeat(d[:,None],m,1),np.repeat(ax[:,None],m,1),an); la=(r2-.5)[:,None]*.55*t**1.3; dt=unit(dt+ax[:,None]*la[...,None]); C=p[:,None]+np.cumsum(np.concatenate([np.zeros((len(p),1,3)),(dt[:,1:]+dt[:,:-1])/2],1),1)*(l/(m-1))[:,None,None]
        if tombe>0: C[:,:,2]=np.maximum(C[:,:1,2]+(C[:,:,2]-C[:,:1,2])*(1-tombe*t**.6)-tombe*l[:,None]*.35*t**1.5,.025+.03*r2[:,None])      # la bête couchée, le crin retombe et s'étale au sol
        pr=(t+.05)**.36*(1-t)**.86*(1-.18*t); pr=pr/pr.max(); W=np.cross(np.repeat(ax[:,None],m,1),dt); W=unit(W); B=unit(np.cross(dt,W)); g=np.linspace(0,tau,K+1)[:-1]; rr=1+.12*np.cos(3*g)
        P=C[:,:,None]+(W[:,:,None]*(np.cos(g)*rr)[None,None,:,None]+B[:,:,None]*(np.sin(g)*rr)[None,None,:,None]*ep[:,None,None,None])*(w[:,None]*pr[None])[:,:,None,None]; n=len(p); b=(np.arange(n)[:,None,None]*m*K+np.arange(m-1)[None,:,None]*K); a=np.arange(K)[None,None]; F=np.stack([b+a,b+(a+1)%K,b+K+(a+1)%K,b+K+a],-1).reshape(-1,4)
        br=np.stack(np.broadcast_arrays(t[None,:,None],(np.cos(g)*.5+.5*(np.sin(g)>0))[None,None],r2[:,None,None]),-1).reshape(-1,3); return maille_q(nom,P.reshape(-1,3),F,mat,brin=br)
class Tubes:
    """un lot de tubes ronds : (points, rayon en chaque point)"""
    def __init__(s,K=10): s.K=K; s.P=[]; s.F=[]; s.n=0
    def met(s,C,r):
        if not len(C): return
        C=A_(C,float); n,K=len(C),s.K; r=A_([r(i/(n-1)) for i in range(n)]) if callable(r) else np.full(n,float(r)); T=unit(np.gradient(C,axis=0)); v=np.cross(T[0],(1,0,0) if abs(T[0][0])<.8 else (0,1,0)); v=un(v); g=np.linspace(0,tau,K+1)[:-1]; Q=[]
        for c,t,q in zip(C,T,r): v=un(v-t*(v@t)); w=np.cross(t,v); Q.append(c+q*(np.cos(g)[:,None]*v+np.sin(g)[:,None]*w))
        a=np.arange(K); s.P.append(np.concatenate(Q)); s.F.append(np.concatenate([np.stack([j*K+a,j*K+(a+1)%K,(j+1)*K+(a+1)%K,(j+1)*K+a],1) for j in range(n-1)]+[np.stack([np.zeros(K//2-1,int)+i0+0,i0+a[1:K//2]*2-1,i0+a[1:K//2]*2,i0+(a[1:K//2]*2+1)%K],1) for i0 in((n-1)*K,0)])+s.n); s.n+=n*K
    def fin(s,mat,nom='tubes',M0=None):
        P=np.concatenate(s.P); R=P
        if M0 is not None: R=P@A_(M0)[:3,:3].T+A_(M0)[:3,3]; R[:,2]=np.maximum(R[:,2],.012+.012*(P[:,2]%.004)/.004)
        o=maille_q(nom,R,np.concatenate(s.F),mat); o.data.attributes['repos'].data.foreach_set('vector',P.astype('f4').ravel()); return o
# ---- la tête, sculptée une fois : le museau vers -Y, la nuque à l'origine
def sculpte_tete_s(pas=.0058):
    """un long museau au gros nez relevé, des arcades en visière, des joues osseuses, la bouche fendue loin"""
    C_=lambda P,rs,rh,k=.025,v=False:Chaine(P,rs,rh,(0,0,1),k,v,.006,.030)
    H=[C_([(0,.11,.0),(0,-.02,.026),(0,-.14,.022),(0,-.26,.000),(0,-.36,-.004),(0,-.440,-.002),(0,-.475,-.004)],[.078,.104,.084,.058,.052,.050,.034],[.084,.094,.068,.044,.038,.038,.028],.03)]
    for k in(-1,1): H+=[C_([(k*.040,.06,.084),(k*.074,-.040,.104),(k*.086,-.110,.088),(k*.058,-.190,.052)],[.018,.030,.026,.012],[.018,.024,.020,.010],.018),C_([(k*.068,.07,-.026),(k*.098,-.02,-.028),(k*.080,-.12,-.024),(k*.056,-.25,-.028)],[.036,.040,.026,.014],[.048,.048,.026,.013],.03),C_([(k*.032,-.385,.026),(k*.036,-.432,.028),(k*.026,-.468,.016)],[.022,.028,.018],[.020,.026,.018],.018),C_([(k*.052,-.17,-.030),(k*.056,-.30,-.036),(k*.046,-.41,-.036),(k*.014,-.478,-.034)],[.018,.018,.017,.013],[.013,.014,.014,.012],.016)]
    H+=[C_([(0,-.02,.112),(0,-.14,.080),(0,-.28,.040)],[.013,.014,.009],[.015,.014,.008],.020)]
    B=[C_([(0,.075,-.056),(0,-.05,-.078),(0,-.20,-.078),(0,-.350,-.070),(0,-.430,-.064)],[.070,.074,.052,.044,.026],[.034,.030,.022,.020,.015],.02,True)]
    TETE['haut']=peau(H,(-.17,-.54,-.14),(.17,.22,.18),pas); TETE['bas']=peau(B,(-.13,-.48,-.15),(.13,.17,.02),pas)
def bois_tete():
    """les bois d'or : une grande perche qui part en arrière, trois andouillers"""
    T_=Tubes(12)
    for k in(-1,1):
        q=lambda P:[(k*x,y,z) for x,y,z in P]; no=lambda a,b,s_:lambda t:(1.22*a*(1-t)**.62+b)*(1+.08*sin(t*46+s_)*(1-t)+(.30*exp(-((t-.03)/.03)**2) if s_==0 else 0))
        T_.met(lig(q([(.050,.010,.085),(.078,.060,.190),(.118,.140,.285),(.165,.250,.360),(.185,.350,.470),(.160,.420,.590)]),40),no(.0260,.0025,0)); T_.met(lig(q([(.096,.095,.238),(.122,.060,.320),(.128,.070,.405),(.108,.100,.470)]),18),no(.0130,.002,1)); T_.met(lig(q([(.150,.215,.340),(.215,.270,.350),(.262,.345,.385),(.270,.420,.440)]),18),no(.0110,.002,2)); T_.met(lig(q([(.184,.330,.445),(.225,.350,.520),(.232,.390,.590)]),14),no(.0085,.002,3)); T_.met(lig(q([(.066,.035,.140),(.090,-.010,.185),(.092,-.030,.245)]),12),no(.0125,.002,4))
    return T_
from math import exp
def tete_s(M0,ouvre,ph,vent,ferme=False,tombe=0.):
    Rm=A_(M0); O=[maille_peau(*TETE['haut'])]; O[0].name='tete'; or_=Tubes(8); mo=Tubes(8); dt=Tubes(6); me=Meches()
    for k in(-1,1):
        if not ferme: O+=spheres([(k*.089,-.122,.056)],.0255,X.oeil,2)+[tube('pup',[(k*.1105,-.129,.072),(k*.1140,-.131,.056),(k*.1105,-.129,.040)],.0052,X.nuit,res=1)]
        O+=spheres([(k*.036,-.474,.020)],.0095,X.nuit,1); or_.met(lig([(k*.104,.060,-.055),(k*.112,-.040,-.050),(k*.088,-.140,-.046),(k*.066,-.260,-.046),(k*.056,-.380,-.048)],26),lambda t:.0085*(1-t*.5)); or_.met(lig([(k*.070,-.205,.052),(k*.108,-.140,.080),(k*.108,-.055,.108),(k*.082,.030,.118)],20),lambda t:.0030+.0080*sin(pi*t)); or_.met(lig([(k*.020,-.24,.052),(k*.044,-.32,.034),(k*.058,-.405,.036),(k*.050,-.462,.036)],16),lambda t:.0020+.0050*sin(pi*t))
        dt.met([(k*.028,-.452,-.040),(k*.029,-.460,-.075),(k*.027,-.456,-.104)],lambda t:.0110*(1-t)+.001); [dt.met([(k*(.055-.0015*i),-.17-.034*i,-.040),(k*(.054-.0015*i),-.172-.034*i,-.062-.012*(i%3==1))],lambda t:.0085*(1-t)+.001) for i in range(8)]
        s1=.05*sin(ph+k); s2=.07*sin(ph+1.4+k*.6); mo.met(lig([(k*.044,-.455,-.010),(k*.092,-.505,-.040),(k*.180,-.510,-.092),(k*.300,-.445+s1,-.138),(k*.450,-.310+s1,-.140+s2),(k*.590,-.130+s2,-.060+s1),(k*.640,.080+s2,.100+s2),(k*.560,.200+s1,.260+s2)],60),lambda t:.0066*(1-t)**.55+.0016); mo.met(lig([(k*.054,-.40,-.020),(k*.130,-.390,-.080),(k*.210,-.290+s2,-.130),(k*.250,-.150+s1,-.100)],24),lambda t:.0048*(1-t)**.6+.0013)
        for i in range(5): me.met((k*(.062+.010*i),-.150+.036*i,.098+.004*i),(k*(.45+.10*i),.35+.15*i,.85-.08*i),(0,1,.2),.55,.105+.016*i,.0165,.25)      # les sourcils
        for i in range(7): a=i/6; me.met((k*(.096-.012*a),.045+.02*a-.07*(1-a),-.020-.062*a),(k*(.72-.25*a),.70,.10-.75*a),(k*.4,.3,.8),.75+.4*random.random(),.22+.07*random.random(),.026,.42)      # les favoris
        me.met((k*.060,.030,.105),(k*.85,.55,.20),(0,1,.6),.5,.10,.020,.2)
        # l'oreille, pointue, tournée vers l'arrière
        a=lig([(k*.086,.030,.060),(k*.150,.070,.105),(k*.215,.135,.130),(k*.262,.215,.120)],12); la=A_((0,-.55,1.))/1.14; f_=lambda t:.046*sin(pi*min(1,.16+.84*t))**.8*(1-t)**.25+.001; vs=[]; [vs.extend([tuple(p-la*f_(i/11)),tuple(p+A_((k*.016,-.012,0))*sin(pi*i/11)),tuple(p+la*f_(i/11))]) for i,p in enumerate(a)]; fs=[(3*i+j,3*i+j+1,3*i+j+4,3*i+j+3) for i in range(11) for j in range(2)]; o=objet('oreille',vs,fs,X.oreille); so=o.modifiers.new('e','SOLIDIFY'); so.thickness=.010; so.offset=0; O.append(o)
    # la crinière, en couronne derrière la mâchoire et sur le crâne
    for r_,(y,n,l0) in enumerate(((.045,17,.34),(.085,20,.46),(.130,22,.54),(.175,22,.58),(.220,18,.56))):
        for i in range(n):
            a=(i/(n-1)*2-1)*rad(146); b=a+random.uniform(-.08,.08); ha=cos(b); g=.5+.5*sin(b*5.+r_*1.7); p=(sin(b)*(.090+.008*r_),y,ha*.088+.004); d=(sin(b)*.72,1.05,ha*.36-.12); me.met(p,d,(sin(b)*.5,.0,.9 if ha>-.2 else .3),.25+.55*g+random.uniform(-.15,.15),l0*(.90+.42*g)*random.uniform(.85,1.15)*(1-.20*max(0,-ha)),.0235*random.uniform(.75,1.25),random.uniform(.30,.50),.40,.9)
    for x in(-.030,-.010,.012,.032): me.met((x,-.030,.112),(x*4,.55,.85),(0,1,.1),.9,.20+.05*random.random(),.022,.35)
    ba=Meches()
    for i in range(17): x=(i-8)*.0052; ba.met((x,-.400+.0016*(i-8)**2*.6,-.074),(x*4,.12,-1),(0,.7,.3),random.uniform(.0,.6),(.24+.17*(1-abs(i-8)/8))*random.uniform(.8,1.15),.015,.40)
    B=[maille_peau(*TETE['bas'])]; B[0].name='mach'; db=Tubes(6); [db.met([(k*(.050-.0028*i),-.16-.032*i,-.050),(k*(.049-.0028*i),-.163-.032*i,-.050+(.050 if i==7 else .024))],lambda t:.0080*(1-t)+.001) for k in(-1,1) for i in range(8)]; ob=Tubes(8); [ob.met(lig([(k*.082,.02,-.082),(k*.078,-.10,-.082),(k*.052,-.25,-.080),(k*.034,-.40,-.072)],20),lambda t:.0075*(1-.4*t)) for k in(-1,1)]
    q=M.Translation((0,.050,-.050))@M.Rotation(ouvre,4,'X')@M.Translation((0,-.050,.050)); Mb=M(M0)@q
    B+=[db.fin(X.croc,'dents'),ob.fin(X.or_l,'filet'),boite('lan',-.038,.038,-.36,.04,-.058,-.046,X.gueule,.008)]
    for o in B: o.matrix_basis=Mb@o.matrix_basis
    O+=[dt.fin(X.croc,'crocs'),or_.fin(X.or_l,'filets'),bois_tete().fin(X.or_s,'bois'),boite('pal',-.054,.054,-.40,.05,-.052,-.036,X.gueule,.012)]
    for o in O: o.matrix_basis=M(M0)@o.matrix_basis
    return O+B+[mo.fin(X.moust,'moustaches',Rm),me.fin(X.nacre,ph,vent,Rm,'criniere',tombe=tombe*.75),ba.fin(X.nacre,ph,vent*.8,A_(Mb),'barbe',tombe=tombe)]
# ---- la pose
def etat_s(g,x):
    """le fil du corps point par point, les pieds, la tête (décalage, visée, gueule), la perle"""
    w=tau*x; F=FIL.copy(); i=np.arange(20.); s=dict(pieds=[A_((0.,0,0)) for _ in range(4)],v=A_((.06*sin(w+.6),-1,-.24+.03*sin(w+1.7))),g=.10+.04*sin(w),mort=0.,feu=0.,ph=w,vent=.10,perle='patte',main=A_((0,0,.03*sin(w+.8))))
    cou=np.interp(i,[0,1,2,3,4,5],[1,1,.80,.42,.14,0],right=0); mil=np.exp(-((i-10.5)/3.2)**4); qu=np.clip((i-15.5)/3.5,0,1)
    F[:,2]+=.030*mil*np.sin(w-i*.8)+.05*qu*np.sin(w-i*.7); F[:,0]+=.035*mil*np.sin(w-i*.6+1)+.10*qu*np.sin(w-i*.5); F+=cou[:,None]*A_((.04*sin(w),.03*sin(w+1),.030*sin(w+2)))
    if g=='marche':      # le corps ondule d'un bout à l'autre pendant que les pattes marchent ; la perle flotte devant lui, il la suit
        H_.pas(s,x,.46,H=.14); F[:,2]+=.105*mil*np.sin(w-i*.85+.6)+.10*qu*np.sin(w-i*.7)+.018*np.sin(2*w); F[:,0]+=.150*mil*np.sin(w-i*.55)+.040*np.sin(w-i*.5)*(1-mil)+.18*qu*np.sin(w-i*.5); F+=cou[:,None]*A_((.06*sin(w+.4),-.10+.05*sin(2*w),-.06+.05*sin(2*w+.9))); s['v']+=A_((-.05*sin(w+.4),0,-.02+.03*sin(2*w))); s['vent']=.20; s['perle']='vole'; F[16:,1]+=A_([.04,.10,.18,.24]); F[16:,2]-=A_([.0,.02,.08,.14])
    if g=='attaque':      # le cou se replie, puis la tête part en avant, gueule ouverte ; la perle s'allume
        ram=rampe(x,[(0,0),(.27,1),(.42,-1.),(.74,-.88),(1,0)]); r_,a_=max(ram,0),max(-ram,0); F+=cou[:,None]*(A_((0,.36,.16))*r_+A_((0,-1.0,-.36))*a_); F[2:4]+=A_((0,.10,-.05))*r_; F[4:7,2]+=.05*r_-.03*a_; F[4:7,1]+=.08*r_-.10*a_; F[:,2]+=.12*mil*ram*np.sin(i*.9); F[16:,2]+=A_([.03,.10,.22,.30])*r_; s['v']+=A_((0,0,.26*r_-.10*a_)); s['g']=rampe(x,[(0,.10),(.20,.30),(.36,.86),(.72,.80),(.86,.14),(1,.10)]); s['feu']=rampe(x,[(0,0),(.32,0),(.43,1),(.66,.95),(.80,0),(1,0)]); s['main']+=A_((-.05,-.04,.24))*r_+A_((-.16,-.10,-.10))*a_; s['vent']=.10+.25*max(r_,a_)
    if g=='touche':
        k=sin(pi*x)*(1-.4*x); F+=cou[:,None]*A_((.16,.34,.06))*k; F[4:8,1]+=.09*k; F[:,2]+=.07*mil*k*np.sin(i*.9+1); s['v']+=A_((.42,0,.30))*k; s['g']=.10+.62*k; s['vent']=.35*k+.1
    if g=='mort':
        cri=lis(0,.16,x)*(1-lis(.22,.46,x)); s['mort']=x; dep=np.interp(i,[0,4,8,14,19],[.25,.20,.14,.12,.18]); e=A_([lis(a,a+.42,x)**1.3 for a in dep]); reb=.05*sin(pi*min(1,max(0,(x-.78)/.14)))*(x>.78); F+=cou[:,None]*A_((.05,.22,.16))*cri; F=F*(1-e[:,None])+SOL*e[:,None]; F[:3,2]+=reb*A_([1,1,.5]); d=lis(.14,.62,x); h=e[0]
        s['v']=un(s['v']*(1-h)+A_((.40,-1,.40*cri*(1-h)-.05*h))+A_((0,0,.5*cri))); s['g']=.10+.80*cri+.22*h; s['roule']=.55*h; s['perle']='tombe'; s['d']=d
        for k,(c,y) in enumerate(PATTES): s['pieds'][k]+=A_((c*(.36 if y<0 else .34),(-.22 if y<0 else .12),0))*lis(.12,.58,x)
    s['F']=F; return s
def repere(o,v,up,k,roule=0.):
    """la matrice qui pose la tête : le museau (-Y) vers v, le dessus vers up"""
    y=-un(v); z=un(A_(up,float)-y*(A_(up,float)@y)); x=np.cross(y,z); c,s_=cos(roule),sin(roule); x,z=x*c+z*s_,z*c-x*s_; return M([[*(k*A_((x[j],y[j],z[j]))),o[j]] for j in range(3)]+[[0,0,0,1]])
def patte_s(po,f,Rp,c,L_,gr,ec=1.):
    """le pied : quatre doigts écailleux, de longues griffes d'or, un ergot"""
    for a in(-.66,-.22,.22,.66):
        u=Rp((sin(a)+c*.06,-cos(a),0)); p0=f+Rp((0,-.03,.052))+u*.03; p1=f+Rp((0,-.04,.066))+u*.14; p2=f+Rp((0,-.04,.036))+u*.215; L_.append(Chaine([p0,p1,p2],[.046,.046,.034],[.048,.046,.034],(0,0,1),.025,False,ech=.034)); gr.met(lig([p2-u*.012+A_((0,0,.010)),p2+u*.075+A_((0,0,.034)),p2+u*.165-A_((0,0,.026))],12),lambda t:.034*(1-t)**.65+.002)
    gr.met(lig([po+Rp((0,.03,-.02)),po+Rp((0,.12,-.03)),po+Rp((0,.17,-.095))],10),lambda t:.022*(1-t)**.65+.002)
def main_perle(po,O,R,L_,gr):
    """la main qui porte la perle : la paume dessous, cinq doigts qui remontent autour"""
    b=O-A_((0,-.01,R+.030)); L_.append(Chaine([po,(po+b)/2+A_((0,.01,.000)),b+A_((0,-.02,-.006))],[.066,.068,.060],[.062,.050,.034],(0,0,1),.035,False,ech=.036))
    for n_,a in enumerate((rad(8),rad(66),rad(116),rad(174),rad(262))):
        h=A_((cos(a),-sin(a),0)); q=lambda th,e:O+(h*cos(th)+A_((0,0,1))*sin(th))*(R+e); P=[q(rad(-84),.028),q(rad(-58),.046),q(rad(-30),.040),q(rad(-10),.026)]; L_.append(Chaine(P,[.030,.036,.032,.026],[.028,.034,.030,.026],h,.008,False,ech=.026)); gr.met([q(rad(-15+z*13),.026-.004*z) for z in range(5)],lambda t:.026*(1-t)**.7+.002)
def monte_s(g,x):
    s=etat_s(g,x); F=s['F']; mo=s['mort']; O=[]; ph,vent=s['ph'],s['vent']; pl=lis(.12,.6,mo); I=np.linspace(0,19,96); C=CubicSpline(np.arange(20),F)(I); Tn=unit(np.gradient(C,axis=0)); plat=lis(.15,.55,mo); Dd=unit(np.cross(A_((1.,0,0)),Tn)*(1-plat)+(A_((0,0,1.))-Tn*Tn[:,2:3])*plat+1e-6); rs=PchipInterpolator(np.arange(20),RS)(I)*(1+.10*plat); rh=PchipInterpolator(np.arange(20),RH)(I)*(1-.14*plat); C[:,2]=np.maximum(C[:,2],rh*.93)
    corps=Chaine(C,rs,rh,Dd,.10,ech=.058); L_=[corps]; au=lambda i,A:A_([np.interp(i,I,A[:,k]) for k in range(3)]); gr=Tubes(10); touffes=[]
    for k,(c,y) in enumerate(PATTES):
        av=y<0; o=au(AVANT if av else ARRIERE,C); h=o+A_((c*(.235 if av else .185),(-.02 if av else -.02),-.02)); f=A_((c*(.46 if av else .40),(-1.02 if av else 2.12),0))+s['pieds'][k]
        if av: f[1]+=(o[1]+.86)*.55*(1-pl)*(g!='marche')
        porte=(k==0 and s['perle']=='patte')
        if porte:
            R=.150; pe=o+A_((-.34,-.62,.10))+s['main']; po=pe+A_((.02,.17,-.155)); d=po-h; l=np.linalg.norm(d); ge=(h+po)/2+A_((-.12,.10,-max(.06,(.44**2-(l/2)**2 if l<.88 else .004)**.5*.8))); perle=pe
        else:
            dp=(0,.08 if av else .15,(.16 if av else .23)*(1-.55*pl)); po=f+A_(dp); l=np.linalg.norm(po-h); Lg=.440 if av else .425; d=po-h; n=A_((0,-d[2],d[1])); n=n/max(np.linalg.norm(n),1e-6)*(1 if av else -1); ge=(h+po)/2+n*max(.004,Lg*Lg-l*l/4)**.5*(1-.6*pl)+A_((c*(.09+.10*pl),0,.05*pl)); h,po,ge,Rp=H_.patte(s,k,h,f,dp,ge,Lg)
        ge[2]=max(ge[2],.12); L_+=[Chaine([h,h*.45+ge*.55+A_((c*.02,0,.02)),ge],[.170,.150,.098],[.215 if av else .235,.180 if av else .190,.104],(0,-1 if av else 1,.2),.10,False,ech=.050),Chaine([ge,ge*.55+po*.45,po],[.100,.094,.066],[.106,.104,.070],(0,-1,.2),.05,False,ech=.044)]
        if porte: main_perle(po,pe,R,L_,gr)
        else: L_.append(Chaine([po,f+Rp((0,.03,.078)),f+Rp((0,-.08,.052))],[.070,.084,.092],[.070,.074,.054],(0,0,1),.05,False,ech=.040)); patte_s(po,f,Rp,c,L_,gr)
        touffes.append((ge,un(ge-(h+po)/2+A_((0,.10 if av else .02,.0))),c,.30 if av else .24)); touffes.append((po*.75+ge*.25+A_((0,.05,0)),A_((c*.15,1.,.10)),c,.20))
    lo=np.min([c.C.min(0)-max(c.rs.max(),c.rh.max()) for c in L_],0)-.05; hi=np.max([c.C.max(0)+max(c.rs.max(),c.rh.max()) for c in L_],0)+.05; V_,Fa,U_,W,Ta=peau(L_,lo,hi); q=peau.quoi==0; nb=max(6,round(tau*float(np.median(corps.rs))/corps.ech)); chev=np.where(q,(pi-np.minimum(pi,np.abs(U_[:,1]/nb*tau))),0); o=maille_peau(V_,Fa,U_,W,Ta); o.data.attributes.new('chev','FLOAT','POINT').data.foreach_set('value',chev.astype('f4')); O.append(o)
    # la peau comme support : ce qui s'y pose suit sa surface
    n_=np.zeros((len(V_),3)); a_,b_,c_=(V_[Fa[:,i]] for i in range(3)); fn=np.cross(b_-a_,c_-a_); [np.add.at(n_,Fa[:,i],fn) for i in range(3)]; n_=unit(n_); n_*=np.sign((n_[q]*(V_[q]-corps.C[corps.arbre.query(V_[q])[1]])).sum(1).mean()); ar=cKDTree(V_)
    def dessus(i,a,e=.0): p=au(i,C); T_=au(i,Tn); D=un(au(i,Dd)); S=np.cross(T_,D); r=np.interp(i,I,rs); u=S*sin(a)+D*cos(a); _,j=ar.query(p+u*r*1.05); return V_[j]+n_[j]*e,n_[j],T_,D,S
    # l'or : un cordon de chaque côté de la crête, des volutes sur le cou, les épaules et les hanches
    fi=Tubes(8)
    def distincts(P): q=[P[0]]; [q.append(p) for p in P[1:] if np.linalg.norm(p-q[-1])>.004]; return q if len(q)>3 else None      # deux points voisins peuvent tomber sur le même sommet de la peau
    def or_(P,r,saut=.10):
        n=len(P)-1; co=[0]+[i+1 for i in range(n) if np.linalg.norm(P[i+1]-P[i])>saut]+[n+1]      # un cordon s'arrête là où la peau saute d'un membre à l'autre
        for a,b in zip(co[:-1],co[1:]):
            Q=distincts(P[a:b]) if b-a>4 else None; Q=Q and distincts([Q[0]]+[(Q[j-1]+2*Q[j]+Q[j+1])/4 for j in range(1,len(Q)-1)]+[Q[-1]])
            if Q: fi.met(lig(A_(Q),len(Q)*2),lambda t:r((a+t*(b-1-a))/n))
    for k in(-1,1):
        or_([dessus(i,k*rad(24),.002)[0] for i in np.linspace(1.4,17.6,90)],lambda t:.0125*(1-.55*t),.45)
        def volute(i0,a0,sz,sens,ph0,tours=1.45):
            P=[]
            for u in np.linspace(0,1,34): th=ph0+sens*u*tours*tau; r=sz*(1-u)**.85+.012; j=float(np.clip(i0+r*cos(th)/.36,.6,18)); P.append(dessus(j,k*(a0+r*sin(th)/max(.1,np.interp(j,I,rs))),.004)[0])
            or_(P,lambda t:.0165*(.30+.70*sin(pi*min(1,.10+t*.95))))
            for u in(.16,.40): th=ph0+sens*u*tours*tau; r=sz*(1-u)**.85+.012; W_=[(r+sz*.62*v,th-sens*v*1.15) for v in np.linspace(0,1,12)]; or_([dessus(float(np.clip(i0+a*cos(b)/.36,.6,18)),k*(a0+a*sin(b)/max(.1,np.interp(i0,I,rs))),.004)[0] for a,b in W_],lambda t:.0150*(1-t)**.7+.003)      # des feuilles qui s'échappent de la volute
        for a in((5.45,rad(80),.215,1,2.4),(5.95,rad(60),.150,-1,.4),(5.05,rad(52),.120,1,1.2),(6.45,rad(80),.115,1,5.4),(4.45,rad(68),.150,-1,3.4),(3.75,rad(82),.120,1,2.2),(3.15,rad(60),.105,-1,.8),(2.45,rad(76),.100,-1,3.6),(1.9,rad(60),.080,1,2.0),(14.95,rad(74),.170,1,2.6),(15.5,rad(54),.105,-1,.2),(14.4,rad(56),.110,-1,4.4),(15.9,rad(78),.080,1,3.0)): volute(*a)
    O.append(fi.fin(X.or_l,'filigrane'))
    # le crin : la crinière du cou, la crête du dos, les touffes des coudes, le panache de la queue
    me=Meches(); cv=np.interp(np.arange(20),I,-(np.gradient(Tn,axis=0)*Dd).sum(1)/np.maximum(np.linalg.norm(np.gradient(C,axis=0),axis=1),1e-6)); cv=np.clip(cv/2.2,-1,1)
    for i in np.linspace(.2,3.5,30):
        f=1-i/3.5
        for a in(-74,-52,-32,-12,9,30,50,72): a=rad(a+random.uniform(-8,8)); p,n,T_,D,S=dessus(i,a,-.02); me.met(p,n*.60+T_*.55+A_((0,.35,.05)),n*.35+A_((0,.45,.65)),.35+.35*sin(i*4.+a*2)+random.uniform(-.15,.15),(.40+.52*f)*(.85+.25*sin(i*5.+a*3))*random.uniform(.8,1.15)*(1-.25*abs(sin(a))),.034*random.uniform(.7,1.25),random.uniform(.30,.50),.40,.85)
    for i in np.linspace(3.5,17.4,150):
        c=float(np.interp(i,np.arange(20),cv)); l=(.36+.20*max(0,c)-.08*max(0,-c))*np.interp(i,[3.5,4.6,5.6,7,15,17.5],[.75,.50,.85,1.05,1,.95])
        for a in(-13,0,12): p,n,T_,D,S=dessus(i,rad(a+random.uniform(-5,5)),-.02); me.met(p,D*(.62+.35*random.random())+T_*.70+S*sin(rad(a))*.8,T_+D*.15,.30+.25*sin(i*3.3)+random.uniform(-.14,.14),l*(.88+.24*sin(i*4.7))*random.uniform(.80,1.15),.031*random.uniform(.75,1.25),random.uniform(.25,.42),.40,.85)
    for i in np.linspace(15.4,18.4,34): p,n,T_,D,S=dessus(i,pi+random.uniform(-.3,.3),-.01); me.met(p,-D*.60+T_*.95,-D*.2+T_,random.uniform(-.2,.6),random.uniform(.20,.40),.026,.35)
    for p,d,c,l in touffes:
        for j in range(11): e=un(d+A_((random.uniform(-.40,.40)+c*.15,random.uniform(-.1,.3),random.uniform(-.35,.45)))); me.met(p+d*.030+A_((0,0,(j-5)*.024)),e,A_((0,.3,1)),random.uniform(.1,.9),l*random.uniform(.75,1.5),.024,.40)
    for j in range(96):
        q=(j/95)**.80; i=16.4+2.55*q; p=au(i,C); T_=un(au(i,Tn)); D=un(au(i,Dd)); S=np.cross(T_,D); b=random.uniform(-1,1); v=random.random(); long_=np.interp(q,[0,.35,.75,1],[.50,1.0,1.65,2.15])*(.62+.42*v); me.met(p,T_*(.75+.6*q)+D*(.75-.55*q)*(1.1-.9*v)+S*b*.26,D+S*b*.12,(1.05+.95*v)*(1-.45*plat),long_,.056*random.uniform(.7,1.25)*(.70+.45*q),.14+.14*random.random(),.36,-.30)
    O.append(me.fin(X.nacre,ph,vent,tombe=.80*plat)); O.append(gr.fin(X.or_s,'griffes'))
    # la tête
    k=1.62; T0=C[0]+A_((0,0,.02)); up=A_((0,0,1.)); Rm=repere(T0,s['v'],up,k,s.get('roule',0.)); O+=tete_s(Rm,s['g'],ph,vent,mo>.75,plat)
    # la perle
    R=.150; X.eclat.inputs['Emission Strength'].default_value=(.22+1.6*s['feu'])*(1-.75*lis(.5,1,mo))
    if s['perle']=='vole': pe=A_((.10*sin(ph),-1.98+.06*sin(2*ph),1.62+.07*sin(2*ph+1)))
    elif s['perle']=='tombe': t=min(1,max(0,x/.45)); pe=A_((-.34-.30*lis(.0,.9,x),-1.48-.42*lis(0,.9,x),max(R,1.02-(1.02-R)*t*t+.16*abs(sin(pi*min(1,max(0,(x-.45)/.22))))*(x>.45))))
    else: pe=perle
    O+=spheres([tuple(pe)],R,X.perle,4)
    if 'ombre' not in sys.argv[1:2] and mo<.6:
        if s['feu']>.03: O+=boule_l(pe,R*(1.5+1.3*s['feu']))+boule_l(A_(Rm@V((0,-.42,-.07))),.30*min(1,s['feu']*1.4))      # la lueur au fond de la gueule ; le souffle lui-même est dessiné par le jeu
    return O
def boule_l(p,r): o=spheres([(0,0,0)],r,X.halo,4)[0]; o.location=tuple(p); return [o]
class DragonS(Hydre):
    def __init__(s): s.cap=bpy.data.objects.new('cap',None); bpy.context.scene.collection.objects.link(s.cap); s.cap.scale=(TAILLE,)*3; s.mob=[]; sculpte_tete_s()
if __name__=='__main__': H_.monte=monte_s; H_.principal(NOM,matieres_dragon_s,DragonS,CADRE)
