# samourais_betes.py : le grand cheval noir des Samouraïs, son masque de dragon laqué, ses plaques rouges lacées de bleu ; l'archère et le cavalier qui le montent
from samourais3 import *; from harnais import *; from harnais import coud as coud_h; from cavaliers import monte_; from samourais import _joint
import cheval as CH, cheval_corps as CC
CH.ROBES['encre']=dict(poil=(.0165,.0140,.0150),noir=(.0085,.0075,.0085),crin=(.0125,.0105,.0115),chaussettes=(),liste=0.,mufle=(.020,.017,.017))
nz_=lambda v:np.asarray(v,float)/max(np.linalg.norm(v),1e-9)
def matieres_sellerie(X):
    if hasattr(X,'ecaille_r'): return X
    if not hasattr(X,'laquer'): matieres_samourais(X)
    if not hasattr(X,'coeur'): matieres_legeres(X)
    matieres_monture(X); X.ecaille_r=laque_('ecaille_r',(.150,.0105,.0080),.19,(.045,.018,.010),.45); X.or_m=metal_('or_m',(.80,.50,.165),.26,.30,patine=(.130,.055,.016),martele=.10,vieux=.7); X.bride=X.laquer
    X.plaque_r=laque_('plaque_r',(.135,.0095,.0075),.21,(.050,.020,.010),.55); return X
# ---- les plaques : des tuiles de laque rouge cerclées d'or, tenues entre elles par des lacets bleus
def tuiles(X,G,dedans,nr,nc,ep=.0075,saillie=.010,jour=.10,rosettes=(),r_or=.0036):
    """G : une nappe [rangée][colonne] ; nr rangs de nc tuiles, chaque rang passe sur le suivant"""
    f=feuille(G,dedans); nG=len(G[0]); O=[]; u_=lambda q,u:np.array([np.interp(u*(nG-1),np.arange(nG),q[:,i]) for i in range(3)]).T
    P=[];F=[];J=[];LA=[]
    for i in range(nr):
        for j in range(nc):
            ua,ub=(j+jour*.5)/nc,(j+1-jour*.5)/nc; us=np.linspace(ua,ub,6); R=[]
            for t in(0.,.12,.5,.88,1.):
                q,k=f(min(1.,(i+t*1.10)/nr)); R.append(u_(q,us)+u_(k,us)*(.004+saillie*t+.0025*math.sin(pi*t)))
            b=len(P); P+=[tuple(p) for r in R for p in r]; F+=[(b+a*6+c,b+a*6+c+1,b+(a+1)*6+c+1,b+(a+1)*6+c) for a in range(4) for c in range(5)]
            R=np.array(R); J.append(np.concatenate([R[0],R[1:,-1],R[-1][::-1][1:],R[1:-1,0][::-1]])); q,k=f(min(1.,(i+.5)/nr)); n=nz_(u_(k,np.array([(ua+ub)/2]))[0]); J[-1]=J[-1]+n*.002
            if (i,j) in rosettes: O.append(_joint('rosette',[fleur(X,.021,X.or_m,tuple(n),tuple(R[2].mean(0)+n*.007))]))
            if i<nr-1:      # les lacets, trois par tuile
                for uu in(.2,.5,.8):
                    q0,k0=f((i+.80)/nr); q1,k1=f((i+1.26)/nr); v=np.array([ua+(ub-ua)*uu]); a,e=u_(q0,v)[0]+nz_(u_(k0,v)[0])*(.004+saillie*.85+.0065),u_(q1,v)[0]+nz_(u_(k1,v)[0])*(.004+saillie*.25+.0070); LA.append((a,(a+e)/2+n*.0050,e))
    o=objet('tuiles',P,F,X.plaque_r); q,k=f(.02)
    if np.array(o.data.polygons[0].normal)@k[0]<0: o.data.flip_normals()
    O.append(epaissi(o,ep)); O.append(_joint('jonc',[tube('jonc',[tuple(p) for p in c],r_or,X.or_m,ferme=True,res=1) for c in J]))
    if LA: O.append(_joint('lacet',[tube('lacet',[tuple(p) for p in l],.0048,X.cordb,res=1) for l in LA]))
    return O
def noeud_c(X,p,n,r=.0085,k=1.,longs=(.10,.20),mat=None,l=.105,rg=.027):
    """le grand nœud de cordon bleu à quatre boucles, d'où pend un gland ; p : le centre, n : la normale"""
    mat=mat or X.cordb; n=nz_(n); h=nz_(P3(0,0,1)-n*n[2]); t=np.cross(h,n); q=lambda x,z,e:tuple(np.array(p)+t*x*k+h*z*k+n*(r*1.1+e)); O=[]
    for sx in(1,-1):
        for sz in(1,-.55): O.append(corde('corde',[q(0,0,.004),q(sx*.030,sz*.012+.010,.007),q(sx*.062,sz*.030+.010,.004),q(sx*.066,sz*.004+.010,.001),q(sx*.034,-.004,.004),q(0,.002,.008)],r*.82,mat,2))
    O.append(corde('corde',[q(-.016,-.012,.010),q(0,.014,.018),q(.016,-.012,.010)],r,mat,2)); O.append(corde('corde',[q(-.012,.014,.012),q(0,-.012,.020),q(.012,.014,.012)],r*.9,mat,2))
    for x,lo in((.0,longs[1]),): e=q(x,-lo,.006); O+=[corde('corde',[q(x,-.008,.006),q(x+.004,-lo*.5,.007),e],r*.95,mat,3),gland(X,e,(0,0,-1),l,rg,mat)]
    return O
# ---- le masque : un mufle et un front de laque rouge moulés sur la tête du cheval ; sourcils, moustaches, crinière de flammes et bois d'or
def masque_dragon(H,X):
    u,w,hh,d,n=tete_uw(H); bv=H['bv']; arm=H['arm']; t_=lambda C:(C[:,1]<-1.0)&(C[:,2]>1.40); tete=lambda p:{'tete':1.}; O=[]; W=lambda s,z:V((0,-s,z)); dd,nn=np.array([0,-d[0],d[1]]),np.array([0,-n[0],n[1]]); X_=np.array([1.,0,0])
    oe=np.array(hh(.195,.040)); loin=lambda C,r:np.hypot(-C[:,1]-oe[0],C[:,2]-oe[1])>r
    def rel(Q):      # le relief du mufle : l'arête du nez, les arcades, la bosse des naseaux
        U=((-Q[:,1]-CC.OS['nuque'][0])*d[0]+(Q[:,2]-CC.OS['nuque'][1])*d[1])/np.linalg.norm(np.array(CC.OS['nez'])-CC.OS['nuque']); xx=np.abs(Q[:,0]); g=lambda v,s:np.exp(-(v/s)**2)
        return .012+.022*g(xx,.020)*st(U,.10,.26)*(1-st(U,.70,.82))+.032*g(U-.125,.050)*g(xx-.056,.030)+.024*g(U-.80,.060)*g(xx-.040,.024)-.008*g(U-.46,.13)*g(xx-.058,.022)+.0042*np.abs(np.sin(U*pi/.058+xx*26))*st(U,.27,.33)*(1-st(U,.72,.78))
    O.append(peau(H,'chanfrein',lambda C,D:t_(C)&(w(C)>-.050)&(u(C)>-.03)&(u(C)<.93)&(loin(C,.034)|(np.abs(C[:,0])<.05)),X.ecaille_r,rel,2,.008,[((0,*W(*hh(.030,0))[1:]),tuple(dd)),((0,*W(*hh(.880,0))[1:]),tuple(-dd)),((0,*W(*hh(.4,-.030))[1:]),tuple(nn))],lisse=2)); m=O[-1]
    bm=arbre(m)
    def sur(t,e,k,de=.0):      # le point de la surface vu de côté (x) à la place (t le long de la tête, e au-dessus)
        s,z=hh(t,e); h=bm.ray_cast(V((.45*k,-s,z)),V((-k,0,0)),.6)
        h=h if h[0] is not None else bv.ray_cast(V((.45*k,-s,z)),V((-k,0,0)))
        return (np.array(h[0])+np.array(h[1])*de,np.array(h[1])) if h[0] is not None else (np.array([.05*k,-s,z]),X_*k)
    def dessus(t,x,de=0.):      # vu d'au-dessus du front
        s,z=hh(t,.5); o=np.array([x,-s,z]); h=bm.ray_cast(V(o),V(-nn),.9); return (np.array(h[0])+np.array(h[1])*de,np.array(h[1])) if h[0] is not None else (o-nn*.42,nn)
    T_=lambda P,r0,m=X.or_m,nom='dore',bout=.12,ga=.8:tube(nom,[tuple(p) for p in lisse_p(P,22)],lambda q:r0*(max(0.,1-q)**ga*(1-bout)+bout)*(.55+.45*st(q,0.,.10)),m,res=2)
    or_=[]
    for k in(1,-1):
        # le sourcil : une grosse flamme d'or à trois pointes, qui plonge vers le nez
        a,b=dessus(.285,k*.018,.008)[0],dessus(.165,k*.050,.018)[0]; c=sur(.105,.078,k,.022)[0]; or_.append(T_([a,b,c,c-dd*.062+nn*.034+X_*k*.034,c-dd*.100+nn*.062+X_*k*.040],.0250,ga=.65)); or_.append(T_([b,c-nn*.004,c-dd*.055-nn*.006+X_*k*.036,c-dd*.105+nn*.010+X_*k*.052],.0185,ga=.65)); or_.append(T_([dessus(.225,k*.034,.003)[0],sur(.165,.070,k,.010)[0],sur(.10,.052,k,.022)[0]-dd*.050+X_*k*.034],.0140))
        # le tour de l'œil
        s_,z_=oe; ce=np.array(bm.ray_cast(V((.45*k,-s_,z_+.045)),V((-k,0,0)))[0] or bv.ray_cast(V((.4*k,-s_,z_)),V((-k,0,0)))[0]); ot=[]
        for q in np.linspace(0,2*pi,21)[:-1]: h=bv.ray_cast(V((.45*k,-(s_+d[0]*cos(q)*.046+n[0]*math.sin(q)*.034),z_+d[1]*cos(q)*.046+n[1]*math.sin(q)*.034)),V((-k,0,0))); ot.append(tuple(np.array(h[0])+np.array(h[1])*.016))
        or_.append(tube('dore',ot,.0062,X.or_m,ferme=True,res=2))
        # la moustache d'or au-dessus des naseaux, qui s'enroule en arrière ; le naseau
        or_.append(T_([dessus(.865,k*.004,.008)[0],dessus(.850,k*.034,.010)[0],sur(.800,.022,k,.012)[0],sur(.700,-.002,k,.014)[0],sur(.610,.020,k,.022)[0]+X_*k*.012,sur(.585,.062,k,.030)[0]+X_*k*.022],.0135))
        p,q=dessus(.800,k*.036,.004); or_.append(tube('dore',[tuple(p+q*.003+dd*.016*cos(g)+np.cross(q,dd)*.012*math.sin(g)) for g in np.linspace(0,2*pi,15)[:-1]],.0052,X.or_m,ferme=True,res=2)); O.append(coud_h(H,boule_('naseau',tuple(p),.012,X.noir_g if hasattr(X,'noir_g') else X.laque,(1.2,1.2,.6),2),tete))
        # la crinière de flammes de la joue : sept langues d'or qui filent en arrière
        for i,(t0,e0,l,mo) in enumerate(((.17,-.012,.125,.050),(.225,-.030,.135,.030),(.285,-.044,.140,.008),(.345,-.054,.130,-.016),(.405,-.058,.110,-.034),(.120,.012,.115,.070),(.465,-.056,.085,-.046))):
            p,q=sur(t0,e0,k,.004); or_.append(T_([p+dd*.020,p+q*.010,p-dd*l*.45+q*.026+nn*mo*.4,p-dd*l*.80+q*.036+nn*mo,p-dd*l*1.08+q*.058+nn*(mo+.026)],.0205-.0010*i,bout=.05,ga=.7))
        # les bois : la perche monte derrière l'oreille, un andouiller devant, un autre dehors
        p=dessus(.055,k*.046,.0)[0]; up=P3(0,.10,1.); up/=np.linalg.norm(up); bk=P3(0,1,.0)
        r_=[p,p+up*.055+X_*k*.026,p+up*.130+X_*k*.052+bk*.034,p+up*.205+X_*k*.056+bk*.076,p+up*.285+X_*k*.036+bk*.090,p+up*.350+X_*k*.050+bk*.120]; or_.append(T_(r_,.0165,X.or_m,'bois',.16,.7)); or_.append(T_([r_[1],r_[1]+up*.050+X_*k*.030-bk*.030,r_[1]+up*.105+X_*k*.034-bk*.040],.0100,X.or_m,'bois')); or_.append(T_([r_[2],r_[2]+up*.040+X_*k*.044+bk*.012,r_[2]+up*.100+X_*k*.066+bk*.006],.0100,X.or_m,'bois')); or_.append(T_([r_[3],r_[3]+up*.030-X_*k*.012+bk*.040,r_[3]+up*.072-X_*k*.010+bk*.074],.0085,X.or_m,'bois'))
        or_.append(boule_('meule',tuple(p+up*.004),.021,X.or_m,(1,1,.55),2))
    or_+=[T_([sur(t,-.048+.012*math.sin(t*9),k,.006)[0] for t in np.linspace(.60,.10,9)],.0072,bout=.8) for k in(1,-1)]      # le bord de la mâchoire
    for t0,l in((.075,.050),(.135,.058),(.205,.046),(.285,.032)):      # la crête du front
        p,q=dessus(t0,0,.0); or_.append(T_([p+dd*.022,p+q*.012,p+q*l*.7-dd*l*.45,p+q*l-dd*l*1.05],.0125,bout=.05))
    or_.append(T_([dessus(t,0,.004)[0] for t in np.linspace(.78,.30,8)],.0070,bout=.8)); O.append(coud_h(H,_joint('dore',[maille(o) if o.type=='CURVE' else o for o in or_]),tete)); return O
# ---- la nappe du poitrail : le tour de l'avant, de plus en plus large vers le bas pour que les plaques pendent
def tour_avant(H,Z,A_,d=.0,s0=.50):
    bv=H['bv']; R=np.full(len(A_),0.); L_=[]
    for z in Z:
        l=[]
        for j,a in enumerate(A_):
            v=V((math.sin(a),-cos(a),0)); h=bv.ray_cast(V((0,-s0,max(z,1.02)))+v*1.2,-v,1.3); r=1.2-h[3] if h[0] is not None else R[j]; R[j]=max(R[j],r); l.append(np.array([v[0]*(R[j]+d),-s0+v[1]*(R[j]+d),z]))
        L_.append(l)
    L_=np.array(L_); return L_
def harnache_s(H,X,masque=True,plaques=True):
    """la selle de laque, les plaques du poitrail et de la croupe, les cordons bleus"""
    O=[]; k=Coupe(H); H['coupe']=k; vo=voisins(H); fh=lambda p:vo(P3(p[0],p[1],max(p[2],1.18))); c0=np.array([0,-.55,1.25])
    O+=[tapis(H,X,-.20,.42,.56,X.laquer,X.or_m,d=.013,ondes=.002)]+selle(H,X,cuir=X.laquer,metal=X.or_m,haut=1.02,quartier=.42,dec=.030)
    for q in(1,-1):      # les flancs de la selle : l'or ciselé, la fleur
        g=[[k.point(.02+.33*b+.05*a,q*(.30+.38*a),.090-.006*a) for b in np.linspace(.12,.88,9)] for a in np.linspace(.20,.86,8)]; O+=[coud_h(H,o,lambda p:{'pelvis':1.}) for o in(plaque_('or-plaque',g,(0,-.1,1.2),0,1,X.g_laque,.004,.004,(1.2,0,1)),)]
        p=np.array(k.point(.225,q*.50,.100)); n=nz_(p-np.array(k.point(.225,q*.50,.0))); O.append(coud_h(H,fleur(X,.040,X.or_m,tuple(n),tuple(p)),lambda p:{'pelvis':1.}))
    O+=[o for o in sangles(H,X,cuir=X.laquer,metal=X.or_m,dec=.030)]
    if plaques:
        # le poitrail : un grand collier d'or ciselé, trois tabliers de tuiles
        A_=np.radians(np.linspace(-78,78,53)); G=tour_avant(H,np.linspace(1.300,1.215,5),A_,.034); G+=np.array([0,0,1.])*(.085*(np.abs(A_)/np.radians(78))**1.7)[None,:,None]; O+=[coud_h(H,o,fh) for o in [plaque_('collier',G,c0,0,1,X.g_or,.004,.008,(4.2,0,1))]+bord_('jonc',G,c0,0,1,X.or_m,.007,.0065)]
        for a0,da,nc,ro in((0,24,3,((0,1),(1,0),(1,2))),(50,20,2,((1,0),(1,1))),(-50,20,2,((1,0),(1,1)))):
            a=np.radians(np.linspace(a0-da,a0+da,19)); g=tour_avant(H,np.linspace(1.235,.955,12),a,.030); g+=np.array([0,0,1.])*(.075*(np.abs(a)/np.radians(78))**1.7)[None,:,None]; O+=[coud_h(H,o,fh) for o in tuiles(X,g,c0,3,nc,rosettes=ro)]
        p=tour_avant(H,[1.258],np.radians([0.]),.062)[0][0]; O.append(coud_h(H,fleur(X,.044,X.or_m,(0,-1,.05),tuple(p)),fh))
        for a0 in(-28,28,-74,74): q=tour_avant(H,[1.250+.075*(abs(a0)/78)**1.7],np.radians([a0]),.052)[0][0]; O+=[coud_h(H,o,fh) for o in noeud_c(X,q,(math.sin(math.radians(a0)),-cos(math.radians(a0)),0),longs=(.1,.17 if abs(a0)<50 else .12))]
        # la croupe : deux grands volets par côté, un rang sur l'échine
        for q in(1,-1):
            for s0,s1,nc,l1 in((-.215,-.455,2,.60),(-.475,-.700,2,.54)):
                g=[[k.point(s,q*l,.026+.012*(l/.6)) for s in np.linspace(s0,s1,11)] for l in np.linspace(.085,l1,15)]; O+=[coud_h(H,o,fh) for o in tuiles(X,g,(0,-(s0+s1)/2,1.2),5,nc,rosettes=((2,0),) if s0>-.4 else ((2,1),))]
            p=np.array(k.point(-.205,q*.36,.040)); O+=[coud_h(H,o,fh) for o in noeud_c(X,p,nz_(p-np.array(k.point(-.205,q*.36,0))),longs=(.1,.16))]
            p=np.array(k.point(.445,q*.34,.040)); O+=[coud_h(H,o,fh) for o in noeud_c(X,p,nz_(p-np.array(k.point(.445,q*.34,0))),longs=(.1,.20))]
        g=[[k.point(s,l,.034) for l in np.linspace(-.080,.080,13)] for s in np.linspace(-.200,-.690,14)]; O+=[coud_h(H,o,fh) for o in tuiles(X,g,(0,.4,1.0),5,1,rosettes=((1,0),(3,0)))]
    O+=bridon(H,X,cuir=X.laquer,metal=X.or_m)
    if masque: O+=masque_dragon(H,X)
    for q in(1,-1): m=H['mors'][q]; O+=[coud_h(H,o,lambda p:{'tete':1.}) for o in noeud_c(X,m+P3(q*.012,.0,.020),(q,-.25,0),k=.72,longs=(.06,.085),l=.095,rg=.022)]
    if masque:      # le toupet passe sous le masque
        for o in [o for o in H['O'] if o.name.startswith('toupet')]: H['O'].remove(o); bpy.data.objects.remove(o)
    H['O']+=O; return H
def fanons(H,mat,long_=.150,n=620):
    """les longs poils qui couvrent le bas des jambes"""
    O=[]; P=H['P']; R=random.Random(3)
    for g in('av','ar'):
        for c in'lr':
            i=[H['N'].index(f'{b}_{g}_{c}') for b in('canon','paturon')]; w=H['W'][:,i].sum(1); q=P[(w>.6)&(P[:,2]>.10)&(P[:,2]<.34)]; a=np.array(H['B'][f'canon_{g}_{c}'][1]); q=q[np.random.default_rng(4).integers(0,len(q),n)]; di=[]; ra=[]
            for p in q: o=nz_(P3(p[0]-a[0],p[1]-a[1],0)); di.append(tuple(o*.30+P3(0,.12,-.95)+np.array([R.gauss(0,.07) for _ in range(3)]))); ra.append(tuple(p-o*.004))
            O.append(meches(H,'fanon',ra,di,mat,long_*(.85+.3*R.random()),.0068,os_=f'canon_{g}_{c}',gravite=.75))
    return O
def monture_s(X,**k):
    matieres_sellerie(X); H=CH.cheval(X,'encre',long=1.55,dru=1.35); H['O']+=fanons(H,H['crin']); return harnache_s(H,X,**k)
def croissant(A,X,r=.150,e=.034):
    """le cimier du cavalier : un grand croissant d'or dressé sur la visière"""
    T0,Rx,Ry=A['kabuto']; a=np.linspace(rad_(-208),rad_(28),41); I=T0@M.Translation((0,-Ry*1.10-.006,.150))@M.Rotation(rad(-10),4,'X'); w=lambda t:e*(np.sin(pi*(t-a[0])/(a[-1]-a[0]))**.75)+.0015; P=[(q*cos(t),y,q*math.sin(t)*1.02) for y in(-.0045,.0045) for t in a for q in(r,r-w(t))]; n=len(a); F=[]
    for i in range(n-1): b=2*i; F+=[(b,b+1,b+3,b+2),(2*n+b,2*n+b+2,2*n+b+3,2*n+b+1),(b,b+2,2*n+b+2,2*n+b),(b+1,2*n+b+1,2*n+b+3,b+3)]
    o=objet('croissant',P,F,X.or_c); b=o.modifiers.new('b','BEVEL'); b.width=.0025; b.segments=2; b.limit_method='ANGLE'; cs=[maille(o),boule_('pied',(0,-.004,-r+.004),.022,X.or_,(1.3,.6,.9),3)]; c=_joint('croissant',cs); c.data.transform(I); return [lie(c,A['arm'],'head')]
def cavalier_s(X):
    """le samouraï à cheval : la grande armure, le casque au croissant d'or"""
    matieres_samourais(X); matieres_legeres(X); A=corps_sam(X,.84,.46); zc=A['mes']['zc']; O=peau_s(A,X,True)+braies_s(A,X)+manches_s(A,X)+col_s(A,X)+cuirasse_s(A,X); T=A['tronc']; J=jupe_s(A,X,.660,d=.028,evase=.16); O+=J+tassettes_s(A,X,((0,.066),(66,.080),(-66,.080),(122,.076),(-122,.076),(180,.080)),.235,4,sur=J[0])
    O+=epaules_s(A,X)+canons_s(A,X)+jambieres_s(A,X)+sandales_s(A,X)+ceinture_corde(A,X,T,zc-.004,longs=(.08,.12))+visage(A,X)+cheveux_s(A,X,True)+casque_s(A,X,cornes=0)+croissant(A,X); A['outils']={'epee':sabre(X,.86,.036,.27,.085,'epee')}; A['O']=O; matieres_sellerie(X); return finit_(A,X)
def archere_montee(X):
    A=archere(X); matieres_sellerie(X); return finit_(A,X,masque=False)
def finit_(A,X,**k):
    H=monture_s(X,**k); b=X.bride; X.bride=X.cordb; A=monte_(A,H,X,A['O']); X.bride=b; return A
