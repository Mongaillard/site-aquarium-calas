# boreens6.py : le géant de givre, d'après son image de référence : peau de pierre bleue fendue de gel, éclats de glace aux épaules, aux bras et sur le dos,
# barbe de glaçons, pagne de peaux, ceinturon de fer à l'anneau et aux chaînes, massue de racines prise dans la glace.
from boreens3 import *; from boreens import _devant; from boreens4 import _etoffes,tetes_n; from orques import peau_orque,CARRURE_ORQUE,corps_orque; from boreens import _joint; from pieces import bosse
import visages
def glace_(nom='glace',c=(.130,.330,.470)):
    """la glace d'un éclat : bleue au cœur, laiteuse par plaques, l'arête blanche de givre, luisante"""
    m,t,p=nt(nom); q=lambda f:tuple(min(1,x*f) for x in c); n=bruitr(t,9,5,rug=.7); k=ramp(t,n,[(.28,q(.52)),(.48,c),(.66,q(1.40)),(.84,(.52,.70,.80))]); f_=cellules(t,13,'DISTANCE_TO_EDGE'); k=mixc(t,plage(t,f_,0,.022,.62,0),k,(.60,.78,.88)); v_=cellules(t,31,'DISTANCE_TO_EDGE'); k=mixc(t,mth(t,'MULTIPLY',plage(t,v_,0,.030,.60,0),plage(t,n,.42,.60,0,1)),k,(.52,.72,.82)); k=mixc(t,plage(t,bruitr(t,4,3),.50,.72,0,.55),k,q(.45)); k=usure(t,k,(.60,.79,.90),.80); k=dessus(t,k,(.46,.66,.78),.22); L(t,k,p.inputs['Base Color']); L(t,plage(t,n,.3,.7,.16,.42),p.inputs['Roughness']); p.inputs['Specular IOR Level'].default_value=.62; p.inputs['Subsurface Weight'].default_value=.35; p.inputs['Subsurface Radius'].default_value=(.010,.020,.030); L(t,k,p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=.03; relief(t,p,(n,.30,.006),(bruitr(t,60,3),.25,.0018)); return m
def ajoute_relief(m,*h):
    """des reliefs de plus, par-dessus ceux que la matière a déjà"""
    t=m.node_tree; p=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED'); n=p.inputs['Normal'].links[0].from_socket if p.inputs['Normal'].links else None
    for f in h: n=bosse(t,p,*f(t),n)
    return m
def corde_t(P_,r,mat,ferme=False,pas=.050,nom='corde'):
    """une corde faite de deux torons"""
    P_=np.array(P_,float); P_=np.r_[P_,P_[:1]] if ferme else P_; l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P_,axis=0),axis=1))]; n=max(12,int(l[-1]/r*1.6)); s_=np.linspace(0,l[-1],n); Q=np.stack([np.interp(s_,l,P_[:,k]) for k in range(3)],1); T_=np.gradient(Q,axis=0); T_/=np.linalg.norm(T_,axis=1,keepdims=True)+1e-9; a=np.cross(T_,P3(.2,.3,.93)); a/=np.linalg.norm(a,axis=1,keepdims=True)+1e-9; b=np.cross(T_,a); h=2*pi*s_/pas
    return [maille(tube(nom,[tuple(q) for q in Q+(a*np.cos(h+f)[:,None]+b*np.sin(h+f)[:,None])*r*.52],r*.62,mat,res=2)) for f in(0,pi)]
def eclat(p,d,L_,r,mat,R,plat=.55,face=None,nom='eclat'):
    """un éclat : une aiguille à facettes, plus large au premier tiers, sa pointe un peu de travers"""
    d=nzv(np.array(d,float)); a=np.cross(d,face if face is not None else (P3(0,0,1) if abs(d[2])<.9 else P3(0,1,0))); a=nzv(a); b=np.cross(d,a); n=R.choice((5,6)); th=[2*pi*(i+R.uniform(-.22,.22))/n for i in range(n)]; vs=[]; dv=R.uniform(-.10,.10); dw=R.uniform(-.06,.06)
    for t,k in((-.12,.62),(.30+R.uniform(-.06,.06),1.),(.70+R.uniform(-.05,.05),.50)):
        for h in th: vs.append(tuple(p+d*L_*(t+R.uniform(-.04,.04)*(t>0))+a*r*k*cos(h)*R.uniform(.88,1.1)+b*r*k*plat*sin(h)+a*dv*L_*t*t+b*dw*L_*t*t))
    vs.append(tuple(p+d*L_+a*dv*L_+b*dw*L_)); fs=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in(0,1) for j in range(n)]+[(2*n+j,2*n+(j+1)%n,3*n) for j in range(n)]+[tuple(range(n))[::-1]]; o=objet(nom,vs,fs,mat,False); return o
def glacon(p,l,r,mat,R,d=(0,0,-1)):
    """un glaçon qui pend, annelé"""
    d=nzv(np.array(d,float)); return maille(tube('glacon',[tuple(np.array(p)+d*l*t+P3(R.uniform(-1,1),R.uniform(-1,1),0)*r*.12) for t in np.linspace(0,1,9)],lambda u:r*min(1.,u*7+.06)**.7*(1-u)**.8*(1+.13*sin(u*34))+.0006,mat,res=2))
def _rayons(A):
    from mathutils.bvhtree import BVHTree; bv=BVHTree.FromPolygons([V(p) for p in A['P']],[f for g,f in A['F'] if g=='body'])
    def tir(o,d):
        h=bv.ray_cast(V(o),V(d))
        if h[0] is None: return None,None
        n=np.array(h[1]); return np.array(h[0]),(n if n@np.array(d)<0 else -n)
    return tir
def massue_givre(X,l=1.22):
    """des racines tordues, liées de cordes ; la tête prise dans la glace, hérissée, des glaçons qui pendent"""
    R=random.Random(6); O=[]; s_=lambda z:min(1.,max(0.,(z-.22)/.30)); ax=lambda z:P3(.026*sin(z*3)*s_(z),.020*sin(z*4+1)*s_(z),z); ray=lambda u:float(np.interp(u,[0,.12,.30,.50,.66,.76,.85,.92,.97,1.],[.024,.026,.038,.050,.070,.108,.134,.122,.080,.030]))
    for i in range(7):
        a0=i*2*pi/7; O.append(tube('racine',[tuple(ax(z)+(lambda u,h:P3(cos(h),sin(h),0)*ray(u)*(.80+.16*sin(u*17+i*2.3)*(u>.6)))((z+.10)/(l+.10),a0+z*1.9+.10*sin(z*9+i))) for z in np.linspace(-.10,l,26)],lambda u,i=i:float(np.interp(u,[0,.12,.5,.7,.85,1.],[.0135,.0145,.024,.036,.046,.018]))*(1+.13*sin(u*29+i*2)),X.ecorce,res=3))
    O.append(tube('coeur',[tuple(ax(z)) for z in np.linspace(-.10,l-.02,16)],lambda u:ray(u)*.84,X.ecorce,res=4))
    for z,k_ in((.30,4),(.52,5),(.76,3)): a=np.linspace(0,2*pi*k_,26*k_); O+=corde_t([tuple(ax(z+.026*h/(2*pi)-.010*sin(h))+P3(cos(h),sin(h),0)*(ray((z+.026*h/(2*pi)+.10)/(l+.10))*1.04+.012)) for h in a],.0125,X.corde_g)
    for i in range(46):
        z=R.uniform(l-.31,l+.01); a=R.uniform(0,2*pi); u=(min(z,l)+.10)/(l+.10); ou=float(st(z,l-.12,l)); d=P3(cos(a),sin(a),0)*(1-.55*ou)+P3(0,0,R.uniform(-.15,.35)+.95*ou); O.append(eclat(ax(z)+P3(cos(a),sin(a),0)*ray(u)*.96,d,R.uniform(.055,.125),R.uniform(.026,.044),X.glace,R,.72))
    for i in range(9): a=i*2.4; z=l-R.uniform(.06,.20); O.append(glacon(ax(z)+P3(cos(a),sin(a),0)*ray((z+.1)/(l+.1)),R.uniform(.10,.17),.013,X.glace,R,(cos(a)*.35,sin(a)*.35,1)))
    O.append(tube('grip',[tuple(ax(z)) for z in np.linspace(-.03,.27,40)],lambda u:.0275+.0014*sin(u*120),X.cuirn,res=3)); o=_joint('epee',[maille(q) if q.type=='CURVE' else q for q in O]); o.data.transform(M.Scale(1.0,4)@M.Translation((0,0,-.12))); return o
def chaine_n(P_,mat,r=.019,f=.0052):
    """des maillons le long d'une ligne, un sur deux de champ"""
    P_=np.array(P_,float); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P_,axis=0),axis=1))]; n=max(2,int(l[-1]/(r*1.45))); O=[]
    for i in range(n):
        s=(i+.5)/n*l[-1]; g=lambda s:np.array([np.interp(s,l,P_[:,k]) for k in range(3)]); c=g(s); d=nzv(g(min(l[-1],s+.01))-g(max(0,s-.01))); a=nzv(np.cross(d,P3(0,1,0) if i%2 else P3(1,.2,0))); O.append(tube('maillon',[tuple(c+d*r*1.05*cos(h)+a*r*.66*sin(h)) for h in np.linspace(0,2*pi,13)[:-1]],f,mat,ferme=True,res=1))
    return O
def _gonfle(A,noms,k,a=-.2,b=1.2,fl=.12):
    """épaissit un membre autour de son axe"""
    N,B,P=A['N'],A['B'],A['P']
    for n in noms:
        p,q=np.array(B[n][0]),np.array(B[n][1]); e=q-p; L_=np.linalg.norm(e); e/=L_; t=(P-p)@e/L_; w=A['W'][:,N.index(n)]*st(t,a-fl,a+fl)*(1-st(t,b-fl,b+fl)); ra=(P-p)-np.outer((P-p)@e,e); P+=ra*((np.array(k)-1)*w[:,None] if np.ndim(k) else (k-1)*w[:,None])
def corps_geant(X):
    A=anatomie(1.25,1.05,.30,details=[(n,k*1.60) for n,k in CARRURE_ORQUE]+[('neck/neck-scale-vert-decr',1.),('neck/neck-scale-horiz-incr',1.),('stomach/stomach-tone-incr',.6)]+[(f'arms/{s}-{m}-scale-horiz-incr',v) for s in 'lr' for m,v in(('upperarm',.6),('lowerarm',.9))],sexe='male'); P,B,N=A['P'],A['B'],A['N']
    _gonfle(A,('spine_01','spine_02','pelvis'),(1.30,1.22,1.)); [_gonfle(A,(f'lowerarm_{c}',),1.26) or _gonfle(A,(f'thigh_{c}',),1.20) or _gonfle(A,(f'calf_{c}',),1.30,.16,.95) for c in 'lr']
    grossir(A,'head',1.12); [grossir(A,'hand_'+c,1.68) for c in 'lr']; A['tete']=1.12
    for c in 'lr':
        fam=[i for i,n in enumerate(N) if n in('foot_'+c,'ball_'+c)]; w=A['W'][:,fam].sum(1); o=np.array(B['foot_'+c][0]); P[:,:2]+=(P[:,:2]-o[:2])*np.array([.85,.60])*w[:,None]; z0=P[A['I']['body'],2].min(); P[:,2]+=(P[:,2]-z0)*.28*w*(P[:,2]<o[2]+.02)
    d=P3(0,-.055,-.060); wt,wc=A['W'][:,N.index('head')],A['W'][:,N.index('neck_01')]; P+=d*(wt+.55*wc)[:,None]; B['head'][0]=np.array(B['head'][0])+d; B['head'][1]=np.array(B['head'][1])+d; B['neck_01'][1]=np.array(B['neck_01'][1])+d
    visages.prend(A,'nor-guerrier'); squelette(A); A['vis']['nue']=False; return A
def _tronc(A):
    """le corps sans ses bras : ce sur quoi un pagne s'appuie"""
    from mathutils.bvhtree import BVHTree; ix=[i for i,n in enumerate(A['N']) if n.startswith(('upperarm','lowerarm','hand','index','middle','ring','pinky','thumb'))]; w=A['W'][:,ix].sum(1); return BVHTree.FromPolygons([V(p) for p in A['P']],[f for g,f in A['F'] if g=='body' and max(w[list(f)])<.3])
def peaux_(A,X,B,L_,mat,poil):
    """des peaux qui pendent en pointe : (angle, demi-largeur, longueur, écart)"""
    O=[]; f=bas_(A); zh=A['mes']['zc']+.010; n,m=9,12
    for i,(g,dem,lo,ec) in enumerate(L_):
        a0=rad(g); G=[]; r=0
        r0=max(autour_(B,a0,zh-lo*t) for t in(0,.3,.6))
        for k in range(m):
            t=k/(m-1); la=dem*(1.-t**2.2*.86); l=[(a0+(j/(n-1)*2-1)*la/r0+.05*sin(t*3+i),zh-lo*t+.012*sin(j*1.7+i)*t) for j in range(n)]; r=max(r,max(autour_(B,a,z) for a,z in l)+ec); G.append([(cos(a)*r,sin(a)*r,z) for a,z in l])
        o=grille('fondpoil',G,mat,False); e=o.modifiers.new('e','SOLIDIFY'); e.thickness=.010; e.offset=0; o=coud(maille(o),A,f); o.name='fondpoil'; O.append(o); O.append(toison(A,o,int((900 if FIN else 330)*dem/.085*lo/.36),poil,.088,.0024,24,(0,0,-1),.20,touffe=.016,graine=i))
    return O
def barbe_geant(A,X,mat,tir,R):
    """la longue barbe grise : de la joue et du menton, elle tombe devant la poitrine ; le bout est pris en glaçons"""
    q_=BP._lieu(A); G=np.random.default_rng(8); S_=[]; Z=[]; ng,m,r=(460,20,.0006) if FIN else (130,6,.0019)
    dev=lambda x,z:(lambda h:h[0][1] if h[0] is not None else -.10)(tir(P3(x,-1.,z),P3(0,1.,0)))
    for i in range(ng+17):
        u=G.uniform(-1,1) if i<ng else (i-ng-8)/8; gl=i>=ng; a=np.array(q_(u*92,452-70*u*u-(20 if gl else G.uniform(-10,46)),1668+95*u*u+(4 if gl else G.uniform(0,40)))); lo=(.170+.255*(1-abs(u))**.85)*(G.uniform(.55,1.) if not gl else G.uniform(.45,.74)); g=[]
        for t in np.linspace(0,1,14): z=a[2]-lo*t; x=a[0]*(1-.42*st(t,.1,1))+.010*sin(t*5+i)*t; y=a[1]-.030*float(st(t,0,.35)); g.append(P3(x,min(y,dev(x,z)-.035),z))
        g=np.array(g); g[1:,1]=np.minimum.accumulate(g[1:,1]) if 0 else g[1:,1]
        for _ in range(4): g[1:-1]=(g[:-2]+2*g[1:-1]+g[2:])/4
        if gl: Z.append(glacon(g[-3]+P3(0,-.010,0),(.085+.150*(1-abs(u)))*R.uniform(.8,1.1),.0105*(1.1-.3*abs(u)),X.glace,R,(0,-.04,-1)))
        else: S_+=visages.touffe(list(g),G,m,.0060,r,serre=.55,folie=.0016,fous=.10,long_=(.6,1.05))
    return [visages.brins(A,'barbe',S_,mat),lie(_joint('glacons',Z),A['arm'],'head')]
def geant_givre(X):
    _etoffes(X); X.laine_p=feutre_(etoffe('laine_p',BLEU_N,1.2,ombre=(.28,.30,.42),ech=9,rug=.95)); X.glace=glace_(); X.corde_g=cuir_('corde_g',(.150,.095,.055),.85,.7); X.ecorce=bois_('ecorce_g',(.135,.105,.085),.80,.65); X.fer_g=metal_('fer_g',(.150,.152,.160),.46,.45,patine=(.075,.055,.042),martele=.6,vieux=1.2); X.p_giv=toison_m('poil_giv',(.330,.305,.275)); X.f_giv=etoffe('fondpoil_giv',(.215,.195,.172),.6,.95,ombre=(.55,.53,.50),ech=22); X.f_giv.name='fondpoil'
    c=(.105,.142,.205); b=peau_orque('peau_givre',c,(.135,.175,.240),(.036,.050,.080),None,.14,2.1); t=b.node_tree; p=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED'); i=p.inputs['Base Color']; k=i.links[0].from_socket; n=bruitr(t,9,4,rug=.7)
    for e_,l_,f_ in((8.,.010,.62),(19.,.022,.38)): f=mth(t,'ADD',cellules(t,e_,'DISTANCE_TO_EDGE'),mth(t,'MULTIPLY',mth(t,'SUBTRACT',n,.5),.05)); w=mth(t,'MULTIPLY',plage(t,mth(t,'ABSOLUTE',f),.0,l_,f_,0),plage(t,bruitr(t,e_*.6,3),.44,.60,0,1)); k=mixc(t,w,k,(.42,.55,.66))
    pl=cellules(t,24,'DISTANCE_TO_EDGE'); k=mixc(t,plage(t,pl,0,.05,.45,0),k,(.030,.042,.066)); k=dessus(t,k,(.20,.255,.33),.25); L(t,k,i); p.inputs['Subsurface Radius'].default_value=(.004,.008,.014)
    A=corps_geant(X)
    X.chair=muscles_(visages.peau_ref(b,A,False,gain=(.62,.80,1.10),gris=.88),.8); ajoute_relief(X.chair,lambda t:(plage(t,cellules(t,21,'DISTANCE_TO_EDGE'),0,.12,0,1),.60,.0100),lambda t:(bruitr(t,13,5,(1.,1.,1.8),.7),.70,.0170),lambda t:(bruitr(t,48,4,rug=.7),.50,.0050)); B=A['B']; arm=A['arm']; ep=float(B['upperarm_l'][0][2]); zc=float(B['spine_01'][0][2])-.030; A['mes']=dict(ep=ep,zc=zc,po=float(B['spine_03'][0][2])); A['dz']=ep-1.401; A['kx']=.55+.45*float(B['upperarm_l'][0][0])/.204; A['kz']=float(B['calf_l'][0][2])/JAMBE; dz=A['dz']
    O=[normales_(sculpte_torse(A,peau(A,'peau',lambda C,D:C[:,2]>-1,X.chair),1.9))]; X.p_gris,X.f_gris=X.p_giv,X.f_giv; g=molletieres(A,X,'gris',.36,1500); x_=[o for o in g if o.name.startswith(('bottes','semelle','bride','sangle-g'))]+[g[-1-sum(o.name.startswith(('bottes','semelle','bride')) for o in g)]]; O+=[o for o in g if o not in x_]; jette(x_)
    for c_,s in(('l',1),('r',-1)): yt=(B['calf_'+c_][0][1]+B['foot_'+c_][0][1])/2; r_=bande(A,'fondpoil',(s*abs(B['foot_'+c_][0][0]),yt,.150),(0,.30,1),.085,X.f_giv,.034,(lambda s:lambda C,D:pied_(C,D)&(C[:,0]*s>0)&(C[:,2]<.36))(s),epais=.008,lisse=2); O+=[r_,toison(A,r_,620,X.p_giv,.070,.0022,20,(0,-.15,-1),.36,touffe=.012,graine=5+s)]
    h_=.36*A['kz']; r_=bande(A,'fondpoil',(0,0,h_+.034),(0,-.06,1),.060,X.f_giv,.016,lambda C,D:pied_(C,D)&(C[:,2]>h_-.14),epais=.010,lisse=2); O+=[r_,toison(A,r_,1500,X.p_giv,.062,.0023,22,(0,0,-1),.75,touffe=.013,gravite=.8,graine=12),bande(A,'sangle-g',(0,0,h_-.070),(0,.05,1),.050,X.fer_g,.052,lambda C,D:pied_(C,D)&(C[:,2]>.10),epais=.012,lisse=1)]; O+=clous_(A,X,O[-1],22,(.5,),.0085,X.fer_g)
    bv=[_tronc(A)]; K=peaux_(A,X,bv,[(g,.098,.36+.05*sin(g),.014) for g in range(-62,243,34) if not -112<g<-68]+[(g,.088,.29+.05*sin(g*2),.034) for g in range(-46,227,34)]+[(-116,.070,.30,.032),(-64,.070,.31,.032)],X.f_giv,X.p_giv); O+=K; B_=appui([k for k in K if k.name.startswith('fondpoil')])+bv; O+=[pan_brode(A,X,B_,.345,X.laine_p,.070,x0=.0,ec=.014,evase=.12),galon_pend(A,X,B_,.330,.026,.0,ec=.026)]; O+=lambrequins(A,X,B_,(90,),zh=zc-.010,long_=.44,dem=.100,mat=X.laine_p,bord=X.corde_g,ec=.062,clou=False)
    # le ceinturon de fer, l'anneau, les chaînes
    gd=lambda C,D:(C[:,2]>zc-.18)&(C[:,2]<zc+.18)&(np.abs(C[:,0])<.40); cr=bande(A,'fondpoil',(0,0,zc+.090),(0,.06,1),.060,X.f_giv,.036,gd,epais=.010,lisse=1); O+=[cr,toison(A,cr,1300,X.p_giv,.052,.0024,22,(0,0,1),.60,touffe=.012,gravite=.35,graine=9)]; Bc=B_+appui([cr]); n_=96; an=np.linspace(0,2*pi,n_+1)[:-1]; z_=lambda a:zc+.012-.020*sin(a); ra=np.array([max(autour_(Bc,a,z_(a)+h) for h in(-.045,0,.045)) for a in an])
    from scipy.ndimage import gaussian_filter1d as gf1,maximum_filter1d as mf1; ra=gf1(mf1(ra,7,mode='wrap'),4,mode='wrap')+.010; pc=lambda i,e,h:(cos(an[i])*(ra[i]+e),sin(an[i])*(ra[i]+e),z_(an[i])+h); pr_=[(0,-.054),(.014,-.056),(.017,-.044),(.012,-.038),(.013,.038),(.018,.044),(.014,.056),(0,.054)]; m_=len(pr_)
    cb=objet('ceinture',[pc(i,*q) for i in range(n_) for q in pr_],[(i*m_+k,((i+1)%n_)*m_+k,((i+1)%n_)*m_+(k+1)%m_,i*m_+(k+1)%m_) for i in range(n_) for k in range(m_)],X.fer_g); O.append(lie(cb,arm,'pelvis')); O.append(lie(_joint('clous',[boule_('clou',pc(i,.013,0),.0130,X.fer_g,(1,1,1),2) for i in range(3,n_,6) if abs(an[i]-1.5*pi)>.30]),arm,'pelvis'))
    y=pc(int(n_*.75),.013,0)[1]; O.append(lie(maille(tube('anneau',[(.075*cos(a),y-.014,zc+.026+.075*sin(a)) for a in np.linspace(0,2*pi,33)[:-1]],.0150,X.fer_g,ferme=True,res=3)),arm,'pelvis')); bc=B_+appui([cb])
    for x0,x1,pr in((-.225,-.115,.105),(.125,.235,.120),(.165,.265,.185)):
        L_=[]
        for u in np.linspace(0,1,15): x=x0+(x1-x0)*u; z=zc-.030-pr*(1-(2*u-1)**2); L_.append((x,min(devant_(bc,x,z),devant_(bc,x,zc-.01))-.046,z))
        O.append(lie(_joint('chaine',chaine_n(L_,X.fer_g,.026,.0078)),arm,'pelvis'))
    x=-.170; z=zc-.030-.105; yb=devant_(bc,x,zc-.10)-.056; O.append(lie(maille(tube('anneau',[(x+.046*cos(a),yb,z-.050+.046*sin(a)) for a in np.linspace(0,2*pi,25)[:-1]],.0115,X.fer_g,ferme=True,res=2)),arm,'pelvis'))
    # les éclats : les épaules en écailles, le dos, les avant-bras
    tir=_rayons(A); R=random.Random(11)
    for c_,s in(('l',1),('r',-1)):
        a,b_=np.array(B['upperarm_'+c_][0]),np.array(B['upperarm_'+c_][1]); u0=nzv(P3(s*.70,.10,.70)); e1=nzv(np.cross(u0,P3(0,1,0))); e2=np.cross(u0,e1); G={'clavicle_'+c_:[],'upperarm_'+c_:[]}
        for th,n,l0,l1,r0 in((4,3,.20,.26,.075),(24,7,.19,.25,.074),(45,9,.17,.23,.070),(66,10,.15,.21,.060)):
            for i in range(n):
                h=2*pi*(i+R.uniform(-.25,.25)+.5*(th in(26,66)))/n; w=e1*cos(h)+e2*sin(h); v=u0*cos(rad(th))+w*sin(rad(th)); 
                if v[0]*s<-.12 or (v[2]<-.30): continue
                q,nn=tir(a+v*.7,-v)
                if q is None or np.linalg.norm(q-a)>.30: continue
                bas=float(st(-v[2],-.55,-.10)); d=nn*.26+w*(.70+.2*bas)+P3(s*.16,0,.80*(1-bas)-.95*bas); G['upperarm_'+c_ if v[0]*s>.35 else 'clavicle_'+c_].append(eclat(q-nn*.022,d,R.uniform(l0,l1),r0*R.uniform(.8,1.1),X.glace,R,.30,face=nn))
        O+=[lie(_joint('eclats',l),arm,k_) for k_,l in G.items() if l]
        a,b_=np.array(B['lowerarm_'+c_][0]),np.array(B['lowerarm_'+c_][1]); e=nzv(b_-a); out=nzv(P3(s,.15,.10)-e*(P3(s,.15,.10)@e)); la=np.cross(e,out); G=[]
        for t,n,sens in((.40,6,-1),(.52,6,-1),(.60,6,1),(.74,6,1)):
            for i in range(n):
                h=rad(-88+176*(i+.5)/n+R.uniform(-8,8)); v=out*cos(h)+la*sin(h); q,nn=tir(a+(b_-a)*t+v*.4,-v)
                if q is None: continue
                G.append(eclat(q-nn*.014,e*sens*1.0+nn*.24+v*.08,R.uniform(.13,.21)*(1.05-.25*abs(h)/1.5),R.uniform(.036,.052),X.glace,R,.32,face=nn))
        O.append(lie(_joint('eclats',G),arm,'lowerarm_'+c_))
        for t,k_,d_ in((.34,.45,.026),(.44,-.40,.030),(.52,.30,.032),(.64,-.42,.032),(.72,.40,.030),(.86,.12,.022)): O.append(bande(A,'lien',tuple(a+(b_-a)*t),tuple(e+la*k_),.020,X.corde_g,(lambda a,out,d_:lambda Q:.010+d_*st((Q-a)@out,-.030,.040))(a,out,d_),(lambda c_:lambda C,D:D['lowerarm_'+c_]+D['hand_'+c_]>.5)(c_),epais=.016,lisse=1))
    D={}
    for i in range(46):
        x=R.uniform(-.20,.20); z=ep+.075-.40*((i*.618)%1); q,nn=tir(P3(x,1.,z),P3(0,-1.,0)); 
        if q is None or abs(x)<.0: continue
        k_=1-.45*(ep+.075-z)/.40; o_='spine_03' if z>B['spine_03'][0][2]+.02 else 'spine_02'; D.setdefault(o_,[]).append(eclat(q-nn*.016,nn*.60+P3(x*.8,0,.75),R.uniform(.075,.140)*k_,R.uniform(.026,.042)*k_,X.glace,R,.60))
    O+=[lie(_joint('eclats',l),arm,k_) for k_,l in D.items()]
    # la tête : l'œil qui luit, la crinière et la barbe grises, les glaçons
    y_=visage(A,X); ge=m_uni('oeil_g',(.004,.10,1.),.10,0,4.)
    for o in y_:
        if o.name.startswith('oeil') and o.type=='MESH': o.data.materials.clear(); o.data.materials.append(ge)
    G=np.random.default_rng(4); S_=[]; q_=BP._lieu(A); sc_=BP._ech(A)
    for k in(1,-1):
        for i in range(26 if FIN else 11):   # les sourcils, épais, froncés
            u=i/(25 if FIN else 10); a=np.array(q_(k*(16+58*u),217-34*u**.8+10*max(0,u-.7)*3+G.uniform(-4,4),1636+34*u*u)); d=nzv(P3(k*(.75+.4*u),-.45+.3*u,.62-.55*u)); S_+=visages.touffe([tuple(a+P3(0,.002,0)+d*sc_*62*t+P3(0,-.007*sin(pi*t),-.004*t*t)) for t in np.linspace(0,1,8)],G,16 if FIN else 5,.0030,.0005 if FIN else .0015,serre=.3,folie=.0008)
    gris=poil_('barbe-g',(.260,.262,.262)); O+=y_+[visages.brins(A,'sourcils',S_,gris)]+tetes_n(A,X,(.260,.262,.262),0,False,long=.27,dehors=.070,onde=.034,ecart=.018,n=1000 if FIN else 230)+BP.barbe(A,X,gris,1.,tresse=False)+barbe_geant(A,X,gris,tir,R); X.equipe=[X.laine_g,X.laine_p]; A['outils']={'epee':massue_givre(X)}; A['O']=O; return A
