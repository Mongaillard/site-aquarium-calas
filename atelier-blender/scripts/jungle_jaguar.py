# jungle_jaguar.py : le guerrier-jaguar des Océlans, d'après son image : la tête du grand jaguar portée en casque (jaguar_casque.py), l'éventail de plumes rouges et vertes, les disques et les glands de part et d'autre du visage,
# le grand collier de jade à soleil d'or, l'habit de peau de jaguar, le masque de jade à la ceinture, le pagne du camp ; le bouclier de plumes et la massue à lames d'obsidienne.
from jungle import *; from jungle import _tour,_axe,_joint
import jaguar as JG,jaguar_robe as JR,jaguar_corps as JC,jaguar_casque as KQ,porc as PO,cheval_corps as CC
from jungle_lancier import matelasse,piquee_,au_bras,lacets_j,lame_obs
from poils_neufs import _lieu,_ech
import humain,visages,poils_jungle as PJ,poils_neufs as PN; from poils_neufs import den
from samourais import gland,corde
from mathutils.bvhtree import BVHTree
st=KQ.st
def corps_jaguar(X,muscle=.96,poids=.46,tete=1.03):
    """le corps du guerrier ; son visage nu, trois griffures noires sous chaque œil"""
    im=visages._image; visages._image=lambda n,b=False:im(n.replace('jun-guerrier','jun-jaguar' if n.endswith('peau') else 'jun-colosse'),b)
    try: return corps_sam(X,muscle,poids,'jun-guerrier',tete=tete,nue=True)
    finally: visages._image=im
def casque_sculpte():
    f=KQ.FICHIER
    if not os.path.exists(f) or os.path.getmtime(f)<max(os.path.getmtime(q.__file__) for q in(KQ,JC)): import subprocess; subprocess.check_call([sys.executable,KQ.__file__])
    d=np.load(f); return d['P'].astype(float),d['F'],d['creux'].astype(float)
def _normales(P,F):
    n=np.zeros_like(P); a,b,c=(P[F[:,i]] for i in range(3)); g=np.cross(b-a,c-a); [np.add.at(n,F[:,i],g) for i in range(3)]; return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
def _homme(o,A):
    """une pièce bâtie dans le repère de la bête : portée sur la tête de l'homme"""
    q=KQ.vers_homme(np.array([v.co for v in o.data.vertices])); o.data.vertices.foreach_set('co',q.astype('f4').ravel()); o.data.update()
    if 'repos' in o.data.attributes: o.data.attributes['repos'].data.foreach_set('vector',q.astype('f4').ravel())
    for g in o.vertex_groups: g.name='head'
    for m in o.modifiers:
        if m.type=='ARMATURE': m.object=A['arm']
    return o
def casque_j(A,X):
    """la tête de jaguar : la peau peinte d'après l'image, les yeux d'or, la truffe, les crocs, les oreilles, les moustaches, le poil ; tout suit la tête"""
    P,F,cr=casque_sculpte(); O=[]; arm=A['arm']; b0=BVHTree.FromPolygons([V(p) for p in P],[list(map(int,f)) for f in F]); H=dict(bv=b0,arm=arm,oreilles=[]); N=_normales(P,F); Q=KQ.vers_homme(P); NH=KQ.dir_homme(N); lf,lz,lw=KQ.LEVRE()
    m=JG.MO.peau_bete('jaguar'); x_=np.abs(Q[:,0]); f_,z_=-Q[:,1],Q[:,2]
    # le tour de l'ouverture : le poil y passe au crème, comme les babines ; l'intérieur, un cuir sombre
    zl=np.interp(f_,np.r_[.085,.100,.125,.150,lf],np.r_[1.556,1.556,1.590,1.622,lz]); bord=(1-st(z_-zl,.003,.022))*st(f_,.070,.092); bo2=np.where(z_<1.60,(1-st(.102-f_,.003,.018))*(1-st(z_,1.570,1.600)),0); bord=np.maximum(bord,bo2)
    def ce_(P_,N_,bo=None):
        h_=KQ.vers_homme(P_); jo=st(np.abs(h_[:,0]),.052,.084)*(1-st(-h_[:,1],.145,.195))*(1-st(h_[:,2],1.655,1.735)); B_=P_.copy(); B_[:,2]+=.17*jo; B_[:,1]+=.10*jo; C=JG.clair_(JR.robe(B_,N_*np.stack([1+0*jo,1-.8*jo,1-.8*jo],1)))      # les joues tombent en capuche : la robe orangée y descend, sans le blanc de la gorge
        if bo is not None: l=C@np.array([.3,.55,.15]); k=(bo*.86)[:,None]; C=C*(1-k)+JG.CREME*(.70+.9*np.clip(l,0,.4)[:,None])*k
        return C
    CR=ce_(P,N,bord); fo=np.array((.030,.012,.010))*(.7+.6*np.random.default_rng(4).random((len(P),1))); k=st(cr,.15,.65)[:,None]; C=CR*.72*(1-k)+fo*k
    P1=P.copy(); dn=JG.OEIL[0]-np.abs(P[:,0]); q_=np.hypot(dn/np.where(dn>0,.0325,.041),(P[:,2]-JG.OEIL[2])/.030); de=(-P[:,1]>1.20)*(1-st(q_,.92,1.14))*(cr<.5); P1[:,1]+=de*np.maximum(-1.282-P[:,1],.004)      # la peau s'efface derrière le globe
    pe=objet('casque',[tuple(p) for p in P1],[tuple(map(int,t)) for t in F],m); [setattr(p_,'use_smooth',True) for p_ in pe.data.polygons]; O.append(lie(JG.peint(pe,C),arm,'head'))
    JG.REGARD,JG.PAUP=-.14,(.62,.92); O+=JG.yeux_j(H,m); JG.REGARD,JG.PAUP=-.03,(1.,1.); Pt,Ft_=JG.truffe_j(); tn=_normales(Pt,Ft_); tr=objet('truffe',[tuple(p) for p in Pt],[tuple(map(int,t)) for t in Ft_],JG.nez_m()); [setattr(p_,'use_smooth',True) for p_ in tr.data.polygons]; O.append(lie(JG.peint(tr,JR.robe(Pt,np.where(np.abs(tn[:,:1])>.92,tn,np.array([[0,-1.,0]])))),arm,'head'))
    for c,s in(('l',1),('r',-1)): O.append(_oreille(H,m,s,arm))
    R=np.random.default_rng(8); fil=m_uni('moustache',(.86,.83,.78),.45); L_=[]
    for s in(1,-1):
        for i in range(15):
            rg=i%4; zz=1.512-.020*rg; xx=.062+.013*(i//4)+R.uniform(-.004,.004); h=b0.ray_cast(V((s*xx,-2.2,zz)),V((0,1,0)))[0]
            if h is None: continue
            p=np.array(h); v=nzv(np.array([s*1.,.05+.30*R.random(),.10-.17*rg+R.uniform(-.05,.05)])); l=R.uniform(.12,.21); L_.append(tube('m',[tuple(p+v*l*q+P3(0,.10,-.42)*l*q*q) for q in np.linspace(0,1,7)],lambda q:.00062*(1-.75*q),fil,res=1))
    O.append(lie(_joint('moustaches',L_),arm,'head')); [_homme(o,A) for o in O]
    # le poil : la règle de la bête, ramenée à la taille du casque ; rien dans le creux
    ar=JG.cKDTree(P); k_=KQ.KX; nu=lambda P_,n:np.zeros(len(P_),bool); pj=JG.poil_j(H,nu)
    def regle(Pp,n):
        B_=KQ.vers_bete(Pp); de,lo,se,re=pj(B_,KQ.dir_bete(n)); j=ar.query(B_)[1]; return de/k_**2*(1-st(cr[j],.05,.30))*(1-de_[j]),lo*k_*(1+.45*bord[j]),KQ.dir_homme(se),re
    de_=de; nb=N; teinte=lambda Pp:(lambda B_,j:ce_(B_,nb[j],bord[j]))(KQ.vers_bete(Pp),ar.query(KQ.vers_bete(Pp))[1])
    S=[(pe,KQ.vers_homme(P1),[tuple(map(int,t)) for t in F],teinte,regle)]
    for ob,q,fc,co,rg in H['oreilles']:
        def r2(Pp,n,rg=rg): d,l,s,r=rg(KQ.vers_bete(Pp),KQ.dir_bete(n)); return d/k_**2,l*k_,KQ.dir_homme(s),r
        S.append((ob,KQ.vers_homme(np.asarray(q,float)),fc,(lambda Pp,co=co:co(KQ.vers_bete(Pp))),r2))
    G_=dict(O=[]); JG.pelage(G_,X,S,1.15,.00125*k_*(1. if FIN else 1.25),.07,touffes=(.030*k_,.22)); bpy.context.view_layer.update(); G_['soies'].pose(); so=G_['soies'].ob; so.name='poil-casque'; import poing; poing.lie([so],arm,'head'); O.append(so); A['poil_casque']=G_['soies']
    A['bv_casque']=BVHTree.FromPolygons([V(p) for p in Q],[list(map(int,f)) for f in F]); return O+crocs_j(A,X)
def _oreille(H,m,k,arm):
    """l'oreille ronde de la bête, un peu plus droite sur le casque"""
    ax=nzv(np.array([k*.60,-.06,.80])); fa=np.array([k*.26,-.96,.06]); fa=nzv(fa-ax*(fa@ax)); lo,la_,cr_=.142,.060,.020; p0=P3(k*.170,-1.128,1.742); a1=lie(JG.dresse(JG.oreille_ronde(lo,la_,cr_,m,epais=.011,n=22,m=17),p0,ax,fa),arm,'head'); q,f_=JG.tri(a1); lat=np.cross(ax,fa)
    def devant(P_): t=np.clip((P_-p0)@ax/lo,0,1); w=la_*np.where(t>.52,np.sqrt(np.clip(1-((t-.52)/.48)**2,0,1)),.82+.18*np.sin(pi/2*t/.52))+.0015; h_=np.clip(((P_-p0)@lat)/w,-1,1); return (P_-p0)@fa>-(cr_*(1-h_*h_)*(1-.35*t)-.012*t*t)
    def co(P_):
        t=np.clip((P_-p0)@ax/lo,0,1); l_=(P_-p0)@lat; ded=devant(P_)[:,None]; bo=np.maximum(st(np.abs(l_)/(la_*np.sqrt(np.clip(1-((t-.52)/.50)**2,.05,1))),.82,.98),st(t,.91,.99))[:,None]*st(t,.18,.42)[:,None]
        C=np.array((.560,.400,.260))*(1-st(t,.10,.60))[:,None]+np.array((.330,.195,.140))*st(t,.10,.60)[:,None]; g=np.exp(-(((l_*-k-.010)/.032)**2+((t-.36)/.32)**2))[:,None]; C=C*(1-g)+np.array((.92,.84,.73))*g; C=C*(1-bo)+np.array((.42,.26,.12))*bo; bl=np.exp(-((l_/.022)**2+((t-.42)/.16)**2))[:,None]; D=np.array((.030,.018,.013))*(1-bl)+JG.CREME*.55*bl; ba=(1-st(t,.10,.34))[:,None]; D=D*(1-ba)+JG.FAUVE*ba; return np.where(ded,C,D)
    JG.peint(a1,co(q)*.8)
    def rg(P_,n_): t=np.clip((P_-p0)@ax/lo,0,1); ded=devant(P_+n_*.002); l_=np.abs((P_-p0)@lat); lg=ded&(l_<.044)&(t<.78); return np.where(ded,170000.,120000.),np.where(lg,.034*(1-.75*np.clip((t-.35)/.43,0,1)),np.where(ded,.0070,.0080))*(1.1-.35*t),nzv(np.tile(ax,(len(P_),1))-np.where(lg,1.,-.3)[:,None]*(P_-(p0+ax*(((P_-p0)@ax)[:,None])))*7.),np.where(lg,.35,.14)
    H['oreilles'].append((a1,q,f_,co,rg)); return a1
def crocs_j(A,X):
    """les crocs du haut, plantés dans la gencive : deux longs, six petits entre eux, une rangée qui suit la babine"""
    iv=m_uni('croc',(.86,.76,.56),.26,0,.22,9); lf,lz,lw=KQ.LEVRE(); L_=[]; f_=lambda u:np.array([np.interp(u,np.linspace(0,1,len(lf)),q) for q in(lw,lf,lz)])      # u : du coin des lèvres (0) au milieu (1)
    def dent(p,l,r,recule,ecarte=0.): n=9; return tube('croc',[(p[0]+ecarte*l*t,p[1]-recule*l*t*t*-1,p[2]-l*t) for t in np.linspace(0,1,n)],lambda q:r*(1-q**1.7*.97)*(1+.10*sin(pi*min(1,q*2))),iv,res=5)
    bv=A['bv_casque']
    def sous(x,f,rab=.006): h=bv.ray_cast(V((x,-f,1.56)),V((0,0,1)))[0]; return (x,-f,(h.z if h is not None else 1.70)+rab)      # la gencive au-dessus de ce point
    for s in(1,-1):
        L_.append(dent(sous(s*.0395,lf[3]-.010,.012),.064,.0092,.30,-s*.05))
        for x,l,r in((.006,.022,.0034),(.0165,.023,.0038),(.0265,.024,.0041)): L_.append(dent(sous(s*x,lf[-1]-.018-x*.30),l,r,.1))
        for u,l,r in((.62,.020,.0048),(.51,.025,.0060),(.39,.021,.0058),(.27,.017,.0048),(.15,.014,.0042)): w,f,z=f_(u); L_.append(dent(sous(s*(w-.008),f),l,r,.15))
    return [lie(_joint('crocs',[maille(o) for o in L_]),A['arm'],'head')]
def eventail_j(A,X):
    """les longues plumes du casque : trois rangs en éventail, d'une joue à l'autre par le sommet ; les pointes retombent"""
    bv=A['bv_casque']; R=np.random.default_rng(12); c=P3(0,.020,1.735); S={'r':[], 'v':[]}
    def pied(a,rec,e): d=P3(math.sin(a),0,math.cos(a)); h=bv.ray_cast(V(c+P3(0,rec,0)+d*.5),V(-d))[0]; return (np.array(h) if h is not None else c+P3(0,rec,0)+d*.13)-d*e,d
    for n,rec,l0,w,arr,ec,g in((25,.012,.262,.0345,.36,2.05,'rrvvrrvvrrvvrrvvrrvvr'),(26,.032,.345,.0395,.52,2.14,'vvrrvvrrvvrrvvrrvvrr'),(22,.052,.345,.0385,.75,2.02,'rvvrrvvrrvvrrvvrr')):
        for i,b in enumerate(np.linspace(-1,1,n)):
            a=b*ec+R.normal(0,.030); p,d=pied(a,rec,.012); l=l0*(1-.10*abs(b)**3)*R.uniform(.90,1.10); f=P3(0,-1,0); s=np.sign(a) or 1.; to=.25+.75*min(1,abs(a)/.9); S[g[i%len(g)]].append((p,d+P3(0,arr*.72+R.normal(0,.05),0),f,l,w*R.uniform(.80,.98),(-.46-R.uniform(0,.22),-s*(.62+.30*R.random())*to)))
    return [plumes('plumes-casque',S['r'],X.pl_b,31,A=A,os_='head',pointue=True),plumes('plumes-casque',S['v'],X.pl_v,32,A=A,os_='head',pointue=True)]
def pendants_j(A,X):
    """de chaque côté du visage : le disque de jade dans son cercle d'os, la plaquette, les brins de chanvre, les glands rouges"""
    bv=A['bv_casque']; O=[]; ja=PJ.jade_(); os_=m_uni('os_j',(.40,.30,.165),.60,0,.7,14)
    for s in(1,-1):
        x,z=s*.119,1.590; h=bv.ray_cast(V((x,-.6,z)),V((0,1,0)))[0]; y=(h.y if h is not None else -.075)-.006; n=(s*.42,-.90,.04); r=.0265; p=P3(x,y,z)
        O+=[PJ.pose_(o,p,n,A) for o in(revolution('disque',[(.001,.0085),(r*.20,.0085),(r*.26,.0060),(r*.52,.0060),(r*.58,.0085),(r*.80,.0080),(r*.88,.0045),(r*.90,-.004),(.001,-.004)],ja,48),revolution('cercle',[(r*.88,-.005),(r*.90,.0050),(r*1.02,.0070),(r*1.12,.0030),(r*1.12,-.005)],os_,48),*[boule_('grain',(r*.69*cos(t),r*.69*math.sin(t),.0085),.0017,ja,n=1) for t in np.linspace(0,2*pi,13)[:-1]])]
        q=p+P3(s*.004,-.002,-.0); L_=[boite('os',-.0165,.0165,-.0050,.0050,-.080,-.030,os_,.003),boite('plaquette',-.0118,.0118,-.0105,-.0030,-.074,-.036,ja,.002),tube('g',[(-.006,-.011,-.052),(.004,-.011,-.052),(.004,-.011,-.066),(-.004,-.011,-.066),(-.004,-.011,-.059)],.0014,ja,res=1)]
        for i,(dx,l) in enumerate(((-.0225,.064),(.0225,.072),(.0285,.060))): L_.append(tube('brin',[(dx,-.001,-.022),(dx*1.04,-.003,-.022-l*.5),(dx*1.02,-.002,-.022-l)],lambda u:.0042*(1+.14*math.sin(u*60)),X.chanvre,res=2))
        o=_joint('pendant',[maille(k) for k in L_]); t=rad(25*s); o.data.transform(M.Translation(V(q))@M.Rotation(t,4,'Z')); O.append(lie(o,A['arm'],'head'))
        for dx,l in((-.012,.060),(.004,.067),(.018,.057)): g=q+P3(dx*cos(t),dx*math.sin(t),-.078); O.append(lie(gland(X,tuple(g),(s*.03,-.02,-1),l,.0115,X.rouge_j,bague=False),A['arm'],'head'))
    return O
def cheveux_j(A,X):
    """les longs cheveux noirs qui sortent du casque, derrière les joues et sur la nuque"""
    mt=poil_('jais_g',(.012,.010,.010)); O=[]; d=lambda q:den(int(q),int(q*.10))
    for s in(1,-1): O+=PN.faisceau(A,[mt],[(s*.068,-.045,1.640),(s*.086,-.042,1.585),(s*.093,-.036,1.530),(s*.098,-.030,1.480),(s*.108,-.030,1.440),(s*.112,-.040,1.395)],lambda u:.017+.008*sin(pi*u),d(5200),graine=11+s,depart=(0,.10),long_=(.70,1.),nom='cheveux',vague=.0028,fous=.20)
    O+=PN.faisceau(A,[mt],[(0,.020,1.60),(0,.052,1.54),(0,.075,1.48),(0,.094,1.42),(0,.104,1.36)],lambda u:.050+.030*u,d(9000),graine=15,depart=(0,.10),long_=(.75,1.),nom='cheveux',vague=.0035,fous=.12,plat=.42); return O
def tete_j(A,X): return visage(A,X)+casque_j(A,X)+eventail_j(A,X)+pendants_j(A,X)+cheveux_j(A,X)
def essai_j(X):
    """la tête seule sur le corps nu : pour juger le casque"""
    matieres_jungle(X); A=corps_jaguar(X); O=[peau(A,'peau',lambda C,D:np.ones(len(C),bool),X.chair)]+tete_j(A,X); A['O']=O; return A
