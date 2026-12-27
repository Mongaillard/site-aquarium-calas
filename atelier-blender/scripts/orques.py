# orques.py : le peuple des orques. Le corps humain de humain.py poussé à bout (mâchoire, arcades, cou de taureau, bras énormes),
# une peau verte tannée, des défenses ; puis chaque troupe et son attirail de peaux, d'os et de fer noir.
from troupes_ligues import *; from tenues import _joint; from troupes_ligues import _devant; import visages
def deux(n,k): return [(n.replace('*',c),k) for c in 'lr']
VISAGE_ORQUE=[('chin/chin-prognathism-incr',1.25),('chin/chin-width-incr',1.25),('chin/chin-bones-incr',1.),('chin/chin-prominent-incr',.4),('chin/chin-height-incr',.5),('head/head-square',.7),('head/head-scale-depth-incr',.4),
 ('nose/nose-scale-horiz-incr',1.2),('nose/nose-width1-incr',1.),('nose/nose-width2-incr',1.),('nose/nose-width3-incr',.8),('nose/nose-flaring-incr',1.2),('nose/nose-base-up',1.),('nose/nose-point-up',.6),('nose/nose-compression-compress',.9),('nose/nose-point-width-incr',.9),('nose/nose-nostrils-width-incr',.8),
 ('forehead/forehead-trans-backward',1.),('eyebrows/eyebrows-trans-forward',1.3),('eyebrows/eyebrows-trans-down',1.1),('eyebrows/eyebrows-angle-up',.8),
 ('mouth/mouth-scale-horiz-incr',1.2),('mouth/mouth-lowerlip-volume-incr',.9),('mouth/mouth-angles-down',.9),('mouth/mouth-trans-forward',.4),('mouth/mouth-laugh-lines-in',1.),
 ('neck/neck-scale-horiz-incr',1.3),('neck/neck-scale-depth-incr',1.2),('neck/neck-scale-vert-decr',.8),('neck/neck-trans-forward',.8)]+deux('cheek/*-cheek-bones-incr',1.2)+deux('eyes/*-eye-scale-decr',.3)+deux('eyes/*-eye-corner1-down',.6)+deux('ears/*-ear-shape-pointed',1.3)+deux('ears/*-ear-scale-incr',1.4)+deux('ears/*-ear-wing-incr',1.)+deux('ears/*-ear-rot-backward',.6)
CARRURE_ORQUE=[('torso/measure-shoulder-dist-incr',1.1),('torso/torso-vshape-incr',.8),('torso/torso-muscle-dorsi-incr',1.),('torso/torso-muscle-pectoral-incr',.9),('torso/torso-scale-depth-incr',.7),('torso/torso-scale-horiz-incr',.6)]+deux('arms/*-upperarm-muscle-incr',1.1)+deux('arms/*-upperarm-shoulder-muscle-incr',1.2)+deux('arms/*-lowerarm-muscle-incr',1.2)+deux('arms/*-lowerarm-scale-horiz-incr',.6)+deux('legs/*-upperleg-muscle-incr',.8)+deux('legs/*-lowerleg-muscle-incr',.8)
VERT=(.105,.180,.045)
def peau_orque(nom='peau_orque',c=VERT,ventre=(.235,.285,.105),sombre=(.030,.062,.018),guerre=None,rude=0.,grain=1.):
    """un cuir vivant : marbré de vert et de brun, plus pâle au ventre, des verrues, des plis sombres, des pommettes et des jointures rougies"""
    m,t,p=nt(nom); q=lambda f:tuple(min(1,x*f) for x in c); s=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,repos_(t),s.inputs[0]); n=bruitr(t,6,5,rug=.65); k=ramp(t,n,[(.28,sombre),(.46,q(.80)),(.60,c),(.78,q(1.55))])
    k=mixc(t,plage(t,bruitr(t,3.2,4),.52,.70,0,.45),k,(c[0]*1.35,c[1]*.80,c[2]*.75)); av=mth(t,'MULTIPLY',plage(t,mth(t,'ADD',s.outputs[1],mth(t,'MULTIPLY',mth(t,'SUBTRACT',n,.5),.12)),-.115,-.055,.80,0),plage(t,mth(t,'ABSOLUTE',s.outputs[0]),.07,.17,1,0)); k=mixc(t,mth(t,'MULTIPLY',av,plage(t,s.outputs[2],1.42,1.50,1,.15)),k,ventre)
    if guerre:   # la peinture de guerre, à la couleur du camp : un bandeau sur les yeux et deux griffures sur la joue, bords mangés
        zg,yg=guerre; vz=mth(t,'ABSOLUTE',mth(t,'SUBTRACT',mth(t,'ADD',s.outputs[2],mth(t,'MULTIPLY',mth(t,'ABSOLUTE',s.outputs[0]),-.10)),zg)); bb=mth(t,'ADD',vz,mth(t,'MULTIPLY',mth(t,'SUBTRACT',bruitr(t,42,4,(1,1,.5),.7),.5),.030)); k=mixc(t,mth(t,'MULTIPLY',plage(t,bb,.013,.019,.92,0),plage(t,s.outputs[1],yg,yg+.03,1,0)),k,(.014,.085,.46))
    ta=cellules(t,17); k=mixc(t,mth(t,'MULTIPLY',plage(t,ta,.16,.30,.60,0),plage(t,bruitr(t,4,2),.48,.60,0,1)),k,sombre); k=dessus(t,k,q(1.75),.35); k=creuse(t,k,.17,.60,tuple(x*.42 for x in sombre)); L(t,creuse(t,k,.030,.85,tuple(x*.14 for x in sombre)),p.inputs['Base Color'])
    L(t,plage(t,bruitr(t,20,3),.3,.7,.58+rude,.34+rude),p.inputs['Roughness']); p.inputs['Specular IOR Level'].default_value=.45; p.inputs['Subsurface Weight'].default_value=.10; p.inputs['Subsurface Radius'].default_value=(.010,.014,.004)
    ve=cellules(t,46); relief(t,p,(bruitr(t,52,3),.32*grain,.0045*grain),(plage(t,cellules(t,120,'DISTANCE_TO_EDGE'),0,.12,0,1),.16,.0010),(bruitr(t,34/grain,3,(.5,1,3.2)),.35*grain,.0040*grain),(mth(t,'MULTIPLY',plage(t,ve,.10,.26,1,0),plage(t,bruitr(t,5,2),.50,.60,0,1)),.55,.0040)); return m
def ivoire_(nom='ivoire',c=(.62,.53,.36)):
    """os et défenses : jaune, strié, brun à la racine et dans les fentes"""
    m,t,p=nt(nom); q=lambda f:tuple(min(1,x*f) for x in c); n=bruitr(t,30,4,(1,1,.25)); k=ramp(t,n,[(.28,(c[0]*.42,c[1]*.34,c[2]*.24)),(.48,c),(.75,q(1.25))]); k=mixc(t,plage(t,bruitr(t,8,4),.55,.75,0,.55),k,(.22,.14,.065)); k=creuse(t,k,.10,.7,(.10,.060,.028)); L(t,k,p.inputs['Base Color']); p.inputs['Roughness'].default_value=.42; relief(t,p,(n,.45,.004)); return m
def matieres_orques(X):
    matieres_deux(X); X.vert=peau_orque(); X.ivoire=ivoire_(); X.ambre=m_uni('ambre',(.95,.42,.030),.12,0,.15); X.noir_=m_uni('noir',(.006,.005,.004),.15,0,.05); X.ferbrut=metal_('ferbrut',(.30,.29,.28),.46,.45,patine=(.16,.070,.030),martele=.75,vieux=1.1); X.fil=metal_('fil',(.62,.60,.56),.30,.35,patine=(.20,.10,.05),martele=.3,vieux=.7)
    X.bois2=bois_('bois2',(.20,.105,.050),.75,.6); ossement_(X); X.peaubete=cuir_('peaubete',(.200,.105,.048),.75,.6); X.fondpoil=etoffe('fondpoil',(.052,.036,.025),.6,.95,ombre=(.4,.36,.34),ech=22); X.fourrure=poil_('fourrure',(.085,.052,.030)); X.loup=poil_('loup',(.16,.14,.12)); X.noirci=poil_('noirci',(.018,.014,.012)); X.teint=etoffe('teint',BLEU,1.1,ombre=(.30,.32,.42),ech=9); X.equipe=[X.bleu,X.teint,X.peint,X.crin,X.braies]; return X
def sculpte_tete(A,k=1.):
    """ce que les curseurs ne donnent pas : crâne bas et fuyant, mâchoire plus large que le front, arcade froncée, mufle avancé"""
    P,W=A['P'],A['W'][:,A['N'].index('head')]; I=A['I']; e=P[I['helper-l-eye']].mean(0); ze,xe,ye=e[2],e[0],e[1]; w=st(W,.35,.95)*k; x,y,z=P[:,0].copy(),P[:,1].copy(),P[:,2].copy(); av=st(ye+.075-y,0,.07); oreille=st(np.abs(x),.088,.100)
    bas=st(ze-.030-z,0,.055); haut=st(z-ze-.028,0,.07); P[:,0]+=w*(1-oreille)*x*(.24*bas-.13*haut); P[:,2]-=w*.20*np.maximum(z-ze-.030,0); P[:,1]+=w*haut*av*.020      # mâchoire, sommet, front qui fuit
    P[:,1]-=w*av*st(ze-.048-z,0,.05)*.016*(1-.4*st(np.abs(x),.03,.07))      # le bas du visage avance
    br=np.exp(-((z-ze-.016)/.013)**2)*av; P[:,1]-=w*br*.010*(1+.5*np.exp(-(x/.022)**2)); P[:,2]-=w*br*(.015*np.exp(-(x/.024)**2)-.008*st(np.abs(x),.035,.065))      # arcade : plus bas au milieu
    ri=np.exp(-((z-ze-.022)/.030)**2)*np.exp(-(x/.030)**2)*av; P[:,1]-=w*ri*.0035*np.sin((z-ze)*520)      # rides du front
    return A
def corps_orque(X,muscle=1.,poids=.72,carrure=1.,visage=1.,tete=1.13,main=1.36,sexe='male',autres=(),ref=True):
    A=anatomie(muscle,poids,.30,details=[(n,k*visage) for n,k in VISAGE_ORQUE]+[(n,k*carrure) for n,k in CARRURE_ORQUE]+list(autres),sexe=sexe); sculpte_tete(A,visage); grossir(A,'head',tete); [grossir(A,'hand_'+c,main) for c in 'lr']; A['tete']=tete; ref and visages.ACTIF and visages.prend(A,'orque' if ref is True else ref,visage if ref is True else 1.); squelette(A); return A
def visage_orque(A,X,defense=1.,anneau=True,crocs=True):
    """yeux d'ambre sous l'arcade, défenses qui sortent de la lèvre du bas, un anneau à l'oreille"""
    from mathutils.bvhtree import BVHTree; I,P=A['I'],A['P']; O=[]; arm=A['arm']; e0=P[I['helper-l-eye']].mean(0); F=[f for g,f in A['F'] if g=='body']; bv=BVHTree.FromPolygons([V(p) for p in P],F); dev=lambda x,z:float((bv.ray_cast(V((x,-1,z)),V((0,1,0)))[0] or V((x,e0[1],z)))[1])
    for c,s in(('l',1),('r',-1)):
        e=P[I[f'helper-{c}-eye']]; m=e.mean(0); r=(e.max(0)-e.min(0))[2]/2; O+=[lie(boule_('oeil',m,r*1.0,X.ambre,n=3),arm,'head'),lie(boule_('pupille',m+P3(0,-r*.70,0),r*.42,X.noir_,(.7,1,1.2),2),arm,'head')]
    L_=np.concatenate([P[I[g]] for g in I if 'teeth' in g]) if any('teeth' in g for g in I) else None; zb=float(L_[:,2].mean()) if L_ is not None else e0[2]-.095; A['bouche']=zb; xb=float(np.abs(L_[:,0]).max()) if L_ is not None else .035
    if 'vis' in A:   # la tête de l'image : ses yeux, et deux défenses épaisses au coin de la bouche
        [bpy.data.objects.remove(o) for o in O]; O=visages.yeux_ref(A,X,getattr(X,'nue',False)); q=lambda u,v,p:visages.place(A,u,v,p); d=defense
        if A['vis']['nom']=='gobelin': O+=visages.crocs_ref(A,X)
        elif defense: O+=visages.defenses_ref(A,X,d)
        defense=0
    if defense:
        for s in(1,-1):
            x=s*xb*.70; y=dev(x,zb-.004); d=defense; O.append(lie(maille(tube('defense',[(x*.96,y+.012,zb-.020),(x*1.05,y-.007,zb-.007),(x*1.18,y-.017,zb+.014*d),(x*1.30,y-.017,zb+.034*d),(x*1.30,y-.009,zb+.053*d)],lambda u:.0105*(1.12-1.02*u**1.4)*(.8+.2*d),X.ivoire,res=4)),arm,'head'))
            if crocs: x=s*xb*.30; y=dev(x,zb-.004); O.append(lie(maille(tube('croc',[(x,y+.006,zb-.012),(x,y-.004,zb-.002),(x*1.02,y-.004,zb+.014)],lambda u:.0055*(1.1-u),X.ivoire,res=3)),arm,'head'))
    if anneau:
        q=[p for p,w in zip(P[I['body']],A['W'][I['body'],A['N'].index('head')]) if w>.8 and p[0]>0]; q=np.array(q); o=q[q[:,0]>q[:,0].max()-.03]; b=o[o[:,2].argmin()] if A.get('vis',{}).get('nom')!='gobelin' else np.array(visages.place(A,538,366,1884)); O.append(lie(maille(tube('anneau',[(b[0]-.004,b[1]+.016*cos(a),b[2]-.008+.016*sin(a)) for a in np.linspace(0,2*pi,13)[:-1]],.0032,X.or_,ferme=True,res=2)),arm,'head'))
    return O
def peinture_(A,X,**k):
    if 'vis' in A: X.ivoire_v=ivoire_('ivoire_v',(.50,.36,.17)); X.vert=visages.peau_ref(peau_orque('peau_peinte',**{'c':(.096,.120,.036),'ventre':(.160,.172,.076),**k}),A,getattr(X,'nue',False)); return
    e=A['P'][A['I']['helper-l-eye']].mean(0); X.vert=peau_orque('peau_peinte',guerre=(e[2]-.004,e[1]+.050),**k)
def fourrure_(A,o,n,mat,long=.05,r=.0075,sens=(0,0,-1),leve=.55,graine=3,zone=None,gravite=.45,fou=.10):
    """un tapis de poils sur un vêtement déjà cousu : chaque mèche suit les os du morceau d'étoffe où elle pousse"""
    me=o.data; Q=np.array([v.co for v in me.vertices]); F=[tuple(p.vertices) for p in me.polygons]; C=np.array([Q[list(f)].mean(0) for f in F]); k=np.ones(len(F),bool) if zone is None else zone(C); F=[f for f,b in zip(F,k) if b]; N=np.array([np.cross(Q[f[2]]-Q[f[0]],Q[f[-1]]-Q[f[1]]) for f in F]); S_=np.linalg.norm(N,axis=1); N/=np.maximum(S_[:,None],1e-12); R=np.random.default_rng(graine); fin=6 if os.environ.get('PORTRAIT') else 1; import tenues; r*=.62 if tenues.DROIT else 1; n=int(n*1.5) if tenues.DROIT else n; n*=fin; ix=R.choice(len(F),n,p=S_/S_.sum()); pts=[];di=[];pro=[]
    for j in ix: f=F[j]; w=R.dirichlet(np.ones(len(f))); p=(Q[list(f)]*w[:,None]).sum(0); pts.append(p); di.append(N[j]*leve+np.array(sens,float)*(1-leve)+R.normal(0,.10,3)); pro.append(f[int(w.argmax())])
    G=[{o.vertex_groups[g.group].name:g.weight for g in me.vertices[i].groups} for i in pro]; m=meches(A,'poils',pts,di,mat,long,r/fin**.5,graine,gravite=gravite,fou=fou); m.vertex_groups.clear(); pas=len(m.data.vertices)//n; B_={}
    for i,g in enumerate(G):
        for b,w in g.items(): B_.setdefault(b,{}).setdefault(round(w,2),[]).extend(range(i*pas,(i+1)*pas))
    for b,d in B_.items():
        vg=m.vertex_groups.new(name=b); [vg.add(l,w,'REPLACE') for w,l in d.items() if w>0]
    return m
def pointe(p,d,l,r,mat,courbe=0.):
    """un clou, une corne, une griffe : du point p vers d"""
    p=P3(*p); d=np.array(d,float); d/=np.linalg.norm(d); u=np.cross(d,P3(0,0,1) if abs(d[2])<.9 else P3(0,1,0)); u=np.cross(u,d); return maille(tube('pointe',[tuple(p+d*l*t+u*courbe*l*t*t) for t in np.linspace(0,1,6)],lambda q:r*(1.05-1.0*q),mat,res=3))
def fendoir_(X,l=.74):
    """le hachoir de l'orque : lame épaisse, ébréchée, fil clair, dos percé ; le tranchant vers +X"""
    c=[(-.030,.09),(.030,.09),(.040,.16),(.066,.26),(.098,.40),(.122,.53),(.128,.63),(.100,.70),(.050,l),(.022,.705),(-.030,.66),(-.044,.50),(-.046,.30)]; f=[(.030,.10),(.044,.16),(.072,.26),(.086,.31),(.080,.325),(.106,.40),(.122,.47),(.114,.49),(.131,.53),(.137,.63),(.108,.705),(.052,l+.006),(.046,l-.030),(.098,.665),(.112,.60),(.100,.50),(.072,.36),(.044,.24)]
    return _joint('epee',[lame('fer',c,.030,X.ferbrut,.55),lame('fil',f,.013,X.fil,.25),tube('fusee',[(0,0,-.09),(0,0,.095)],lambda u:.0205+.0025*math.sin(u*40),X.cuirn,res=3),boite('garde',-.055,.062,-.020,.020,.078,.104,X.ferbrut,.006),pointe((0,0,-.085),(0,0,-1),.055,.021,X.ivoire)]+[boule_('rivet',(x,s*.016,z),.0085,X.fil,n=1) for x,z in((-.012,.30),(-.006,.44),(.0,.58)) for s in(-1,1)])
def rondache_(X,r=.36):
    """planches grossières cerclées de fer, umbo à pointe, trois griffes de peinture du camp ; normale +Z, haut +X"""
    b=lambda x,y:.055*(1-(x*x+y*y)/r**2); R=random.Random(4); O=[]; n=7
    for i in range(n):
        x0=-r+2*r*i/n+.004; x1=-r+2*r*(i+1)/n-.004; m=9; j=R.uniform(-.012,.012); f=lambda x:(max(r*r-x*x,0))**.5+j; y0=lambda x:-f(x); g=[[(x,y0(x)+(2*f(x))*t,b(x,0)*.7+.012+R.uniform(-.001,.001)) for t in np.linspace(0,1,m)] for x in np.linspace(x0,x1,3)]; o=grille('planche',g,X.bois if i%2 else X.bois2,False); e=o.modifiers.new('e','SOLIDIFY'); e.thickness=.026; O.append(maille(o))
    O.append(revolution('cercle',[(r*.93,.020),(r*.945,.040),(r*1.03,.036),(r*1.05,.004),(r*1.02,-.020),(r*.95,-.018)],X.ferbrut)); O.append(revolution('umbo',[(.110,.040),(.112,.056),(.085,.062),(.075,.090),(.050,.115),(.022,.128),(.001,.131)],X.ferbrut,28)); O.append(pointe((0,0,.120),(0,0,1),.10,.024,X.fil))
    O+=[boule_('clou',(r*.985*cos(a),r*.985*math.sin(a),.040),.0135,X.fil,(1,1,.8),1) for a in np.linspace(0,2*pi,13)[:-1]]+[tube('barre',[(-r*.93,s*.15,.046),(0,s*.15,.062),(r*.93,s*.15,.046)][:3],.012,X.ferbrut,res=2) for s in(-1,1)]
    O+=[tube('poignee',[(-.085,0,.010),(-.070,0,-.058),(.070,0,-.058),(.085,0,.010)],.014,X.cuirn,res=2),tube('enarme',[(-.060,.150,.010),(-.055,.150,-.075),(0,.150,-.100),(.055,.150,-.075),(.060,.150,.010)],.016,X.cuirn,res=2)]     # la poignée où la main se ferme, l'énarme où passe l'avant-bras
    for k,(a,b_) in enumerate(((-.20,.24),(-.05,.28),(.10,.24))):   # la griffe, à la couleur du camp
        g=[]
        for t in np.linspace(0,1,9): x=-.25+.50*t; w=.030*math.sin(pi*min(1,.12+t*.95))**.7; y=a+.05*math.sin(t*2.2)+.02*k; g.append([(x,y-w,b(x,0)*.7+.046),(x,y+w,b(x,0)*.7+.046)])
        O.append(grille('griffe',g,X.peint,False))
    return _joint('bouclier',O)
def ossement_(X):
    import tenues,ossements
    if tenues.DROIT: X.osv=ossements.matiere_os(); X.cornev=ossements.matiere_os('corne',(.150,.100,.062))
def crane_(X,e=1.):
    """un petit crâne de bête, trophée de ceinture ou d'épaule ; face -Y"""
    import tenues
    if tenues.DROIT:
        import ossements; return [o for o in ossements.crane_bete(X.osv,X.cornev,.118*e,.62,incline=rad(46))]
    O=[boule_('boite',(0,0,0),.050*e,X.ivoire,(1,1.1,.9),3),boule_('museau',(0,-.055*e,-.022*e),.030*e,X.ivoire,(.85,1.4,.75),2)]+[boule_('orbite',(s*.022*e,-.043*e,.004*e),.015*e,X.noir_,(1,.8,1),2) for s in(-1,1)]+[boule_('nez',(s*.008*e,-.095*e,-.016*e),.006*e,X.noir_,n=1) for s in(-1,1)]
    return O+[pointe((s*.040*e,.005*e,.028*e),(s*.8,.1,.6),.095*e,.014*e,X.ivoire,.35) for s in(-1,1)]+[pointe((s*.016*e,-.082*e,-.038*e),(0,-.1,-1),.026*e,.0055*e,X.ivoire) for s in(-1,1)]
def pose_(o,T_):
    o.data.transform(T_); a=o.data.attributes.get('repos')
    if a: a.data.foreach_set('vector',np.array([v.co for v in o.data.vertices],dtype='f4').ravel())
    return o
# ---- le cogneur : torse nu sous un harnais, col de fourrure, une épaulière de fer à pointes, pagne du camp
def cogneur(X):
    matieres_orques(X); A=corps_orque(X); peinture_(A,X); arm=A['arm']; B=A['B']; O=[]; zc=1.000; P=A['P']
    O.append(peau(A,'peau',lambda C,D:(D['head']+D['neck_01']>.3)|(tors_(D)+bras_(D)+mains_(D)>.30)&(C[:,2]>.96),X.vert,sub=2)); O+=visage_orque(A,X)
    # braies de peau, bottes de fourrure lacées
    O.append(peau(A,'braies',lambda C,D:(jambe_(D)+D['pelvis']>.5)&(C[:,2]<1.02)&(C[:,2]>.24),X.peaubete,lambda Q:.012+.016*st(Q[:,2],.36,.46)*(1-st(Q[:,2],.62,.92))+plis(Q,14,.012,(1,1,.55),3.),1,0,[((0,0,.32),(0,0,1))],groupes=('helper-tights',)))
    O+=bottes_(A,X,.36,X.cuirn); b=peau(A,'guetre',lambda C,D:pied_(C,D)&(C[:,2]<.60),X.fourrure,lambda Q:.026+.010*st(Q[:,2],.18,.40),1,.0,[((0,0,.13),(0,0,1)),((0,0,.42),(0,0,-1))],groupes=('helper-tights',)); O+=[b,fourrure_(A,b,2600,X.fourrure,.050,.0075)]
    for z in(.20,.31): O.append(bande(A,'lacet',(0,0,z),(0,.12,1),.020,X.cuir,.050,lambda C,D:pied_(C,D)&(C[:,2]<.60),epais=.010))
    # pagne du camp devant et derrière, peau de bête sur les hanches
    fente=lambda C:(np.abs(C[:,0])<.125)
    O.append(peau(A,'pagne',lambda C,D:(C[:,2]>.40)&fente(C),X.teint,.030,1,.008,[((0,0,.560),(0,0,1)),((0,0,zc+.01),(0,0,-1))],forme=jupe_(zc,.040,.10,7,.42),groupes=('helper-skirt',)))
    h=peau(A,'hanches',lambda C,D:(C[:,2]>.5)&(np.abs(C[:,0])>.085),X.fourrure,.040,1,.0,[((0,0,.760),(0,0,1)),((0,0,zc+.02),(0,0,-1))],forme=jupe_(zc,.030,.12),groupes=('helper-skirt',)); O+=[h,fourrure_(A,h,3000,X.fourrure,.060,.0085,leve=.42)]
    O.append(bande(A,'ceinture',(0,0,zc+.015),(0,.10,1),.095,X.cuirn,.044,lambda C,D:(C[:,2]>.80)&(C[:,2]<1.28)&(np.abs(C[:,0])<.34),epais=.016)); yb=_devant(O[-1],zc+.01)
    k=_joint('trophee',crane_(X,1.05)); O.append(lie(pose_(k,M.Translation((0,yb-.018,zc+.010))),arm,'pelvis'))
    for a in(-.62,-.38,.38,.62): x=.235*math.sin(a*1.6); y=_devant(O[-2],zc+.015,x)-.004; O.append(lie(boule_('clou',(x,y,zc+.015),.017,X.ferbrut,(1,.7,1),2),arm,'pelvis'))
    # harnais croisé, anneau de fer au milieu
    q=lambda C,D:(tors_(D)>.5)&(C[:,2]>.98)&(C[:,2]<1.52)
    for s in(1,-1): O.append(bande(A,'harnais',(0,0,1.225),(s*.66,0,.75),.060,X.cuir,.014,q,groupes=('body',),epais=.012))
    ya=_devant(O[-1],1.225); O.append(lie(maille(tube('anneau',[(.046*cos(a),ya-.012,1.225+.046*math.sin(a)) for a in np.linspace(0,2*pi,21)[:-1]],.0105,X.ferbrut,ferme=True,res=3)),arm,'spine_02'))
    # col de fourrure sur les épaules
    c=peau(A,'col',lambda C,D:(tors_(D)+D['upperarm_l']+D['upperarm_r']>.4)&(C[:,2]>1.28)&(D['head']<.2),X.noirci,lambda Q:.028+plis(Q,17,.014,(1,1,1),7.),1,.012,[((0,0,1.395),(0,-.30,1),lambda q:q.y<.02),((0,0,1.345),(0,.25,1),lambda q:q.y>=.02),((0,0,1.500),(0,-.55,-1))]+[((k*.255,0,1.40),(-k,0,.30)) for k in(1,-1)],lisse=2,groupes=('helper-tights',)); O+=[c,fourrure_(A,c,3600,X.fourrure,.060,.0085,(0,-.1,-1),.45,gravite=.55)]
    # épaulière de fer à trois pointes, à gauche ; lanières et brassards cloutés
    a,b_=np.array(B['upperarm_l'][0]),np.array(B['upperarm_l'][1]); d=(b_-a)/np.linalg.norm(b_-a); g=lambda C,D:D['upperarm_l']+D['clavicle_l']>.35; l=np.linalg.norm(b_-a)
    for k0,k1,e in((-.16,.26,.060),(.18,.48,.050)): O.append(bande(A,'spalliere',a+d*l*(k0+k1)/2,d,l*(k1-k0),X.ferbrut,e,g,groupes=('helper-tights',),epais=.014,lisse=2)); O.append(bande(A,'jonc',a+d*l*(k1-.02),d,.016,X.fil,e+.005,g,groupes=('helper-tights',),epais=.008,lisse=2))
    n=nzv(np.cross(np.cross(d,P3(0,0,1)),d)); 
    for t,y_ in((.02,-.055),(.02,.055),(.20,0)): p=a+d*l*t+n*.115+P3(0,y_,0); O.append(lie(pointe(p,n*1.+d*.25+P3(0,y_*3,0),.105,.021,X.fil),arm,'upperarm_l'))
    O.append(bande(A,'brassiere',*avantbras(A,'r',.0,.0)[:2],.0,X.cuir,.0,lambda C,D:C[:,2]<-9) if 0 else bande(A,'bracelet',np.array(B['upperarm_r'][0])*.42+np.array(B['upperarm_r'][1])*.58,np.array(B['upperarm_r'][1])-np.array(B['upperarm_r'][0]),.050,X.cuirn,.012,lambda C,D:D['upperarm_r']>.5,groupes=('body',),epais=.010))
    O+=brassards(A,X,.30,.93,X.cuirn,.014,X.ferbrut)
    for c in 'lr':
        p,e,l_=avantbras(A,c,.30,.93); de=nzv(P3(1 if c=='l' else -1,-.2,.5)-e*(P3(1 if c=='l' else -1,-.2,.5)@e))
        for t in(-.28,.0,.28): O.append(lie(pointe(p+e*l_*t+de*.048,de,.050,.014,X.fil),arm,'lowerarm_'+c))
    # crête de cheveux noirs, nouée
    if 'vis' in A: O+=visages.crete_ref(A,poil_('crete',(.0085,.0080,.0078)))
    else:
        zt=P[A['I']['body'],2].max(); yf=P[A['I']['helper-l-eye']].mean(0)[1]; z_=lambda C:(np.abs(C[:,0])<.022)&(C[:,2]>zt-.100)&(C[:,1]>yf+.050); pt,nn=crane(A,900 if os.environ.get('PORTRAIT') else 380,z_,2); O.append(meches(A,'crete',pt-nn*.004,nn*.8+np.array([0,.55,.35]),X.noirci,.092,.0052 if os.environ.get('PORTRAIT') else .0080,gravite=.35)); O.append(peau(A,'calotte',lambda C,D:(D['head']>.8)&z_(C),X.noirci,.004))
    A['outils']={'epee':fendoir_(X),'bouclier':rondache_(X)}; A['O']=O; return A
def nzv(v): v=np.asarray(v,float); return v/max(np.linalg.norm(v),1e-9)
