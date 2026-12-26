# tenues2.py : les tenues et les armes du lancier et de l'archer (mêmes outils de couture que tenues.py)
from tenues import *
def mth(t,op,a,b=None):
    n=t.nodes.new('ShaderNodeMath'); n.operation=op
    for i,v in enumerate((a,b)):
        if v is None: continue
        if isinstance(v,(int,float)): n.inputs[i].default_value=v
        else: L(t,v,n.inputs[i])
    return n.outputs[0]
def _tour(t,y0=-.01):
    """le tour du corps (angle) et la hauteur, dans la pose de repos"""
    s=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,repos_(t),s.inputs[0]); return mth(t,'ARCTAN2',mth(t,'SUBTRACT',s.outputs[1],y0),s.outputs[0]),s.outputs[2]
def ecailles_(nom,c,taille=.050):
    """cuirasse d'écailles : des rangs qui se chevauchent, bord arrondi clair, ombre sous le rang du dessus"""
    m,t,p=nt(nom); a,z=_tour(t); u=mth(t,'MULTIPLY',a,.165/taille); v=mth(t,'MULTIPLY',z,1.12/taille); r=mth(t,'FLOOR',v); fv=mth(t,'FRACT',v); fu=mth(t,'ABSOLUTE',mth(t,'SUBTRACT',mth(t,'FRACT',mth(t,'ADD',u,mth(t,'MULTIPLY',mth(t,'MODULO',r,2.),.5))),.5)); k=mth(t,'SUBTRACT',fv,mth(t,'MULTIPLY',mth(t,'POWER',mth(t,'MULTIPLY',fu,2.),2.5),.45))
    q=lambda f:tuple(min(1,x*f) for x in c); co=ramp(t,k,[(0,q(.08)),(.06,q(.10)),(.14,q(1.25)),(.45,q(.95)),(.95,q(.35))]); co=mixc(t,plage(t,bruitr(t,6,3),.35,.65,.35,0),co,q(.45)); L(t,creuse(t,co,.05,.8,q(.08)),p.inputs['Base Color']); p.inputs['Metallic'].default_value=.9; p.inputs['Roughness'].default_value=.34; bosse(t,p,plage(t,k,0,.5,0,1),.9,.010); return m
def lanieres_(nom,c,n=22,clou=None,z0=.785):
    """jupe de lanières de cuir : des bandes séparées par une ombre, un clou doré au bout de chacune"""
    m,t,p=nt(nom); a,z=_tour(t); f=mth(t,'ABSOLUTE',mth(t,'SUBTRACT',mth(t,'FRACT',mth(t,'MULTIPLY',a,n/(2*pi))),.5)); q=lambda k:tuple(x*k for x in c); co=ramp(t,f,[(0,q(1.25)),(.30,c),(.40,q(.35)),(.46,q(.06))]); b=mth(t,'MULTIPLY',mth(t,'LESS_THAN',mth(t,'ABSOLUTE',mth(t,'SUBTRACT',z,z0)),.016),mth(t,'LESS_THAN',f,.30))
    if clou: co=mixc(t,b,co,clou); L(t,b,p.inputs['Metallic'])
    L(t,creuse(t,co,.05,.8,q(.08)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.45; bosse(t,p,plage(t,f,.28,.46,1,0),.9,.012); return m
def matieres_deux(X):
    if not hasattr(X,'mailles'): matieres_armes(X)
    X.bronze=metal_('bronze',(.70,.375,.115),.26,.40,patine=(.10,.115,.055)); X.ecailles=ecailles_('ecailles',(.70,.40,.14)); X.lanieres=lanieres_('lanieres',(.17,.072,.027),clou=(.86,.52,.16)); X.blanc=etoffe('blanc',(.80,.78,.72),1.1,ombre=(.50,.52,.58),sale=(.42,(.42,.36,.27)),ech=8); X.turquoise=etoffe('turquoise',(.010,.30,.34),1.0,ombre=(.35,.40,.45)); X.cordelette=m_uni('cordelette',(.78,.72,.58),.6); X.plume=m_uni('plume',(.80,.78,.74),.7); X.if_=bois_('if',(.25,.095,.030),.42,.55); return X
tors_=lambda D: D['pelvis']+D['spine_01']+D['spine_02']+D['spine_03']+D['clavicle_l']+D['clavicle_r']+D['neck_01']
mains_=lambda D: sum(D[k+c] for k in('hand_','thumb_01_','thumb_02_','thumb_03_','index_01_','index_02_','index_03_','middle_01_','middle_02_','middle_03_','ring_01_','ring_02_','ring_03_','pinky_01_','pinky_02_','pinky_03_') for c in 'lr')
jambe_=lambda D: D['thigh_l']+D['thigh_r']+D['calf_l']+D['calf_r']
pied_=lambda C,D: D['calf_l']+D['calf_r']+D['foot_l']+D['foot_r']+D['ball_l']+D['ball_r']>.5
def sol_(q): return P3(q[0],q[1],max(q[2],.004))
def jupe_(zc,amp,evase,n=8,h=.32):
    def f(q): a=np.arctan2(q[1],q[0]); k=np.clip((zc-q[2])/h,0,1); r=1+evase*k+amp*k*np.sin(a*n+1.1)+amp*.5*k*np.sin(a*15); return P3(q[0]*r,(q[1]-.01)*r*1.04+.01,q[2])
    return f
def mesures_tete(A):
    P=A['P']; ih=A['N'].index('head'); K=np.array([P[i] for i in A['I']['body'] if A['W'][i,ih]>.85]); zt=K[:,2].max(); K=K[K[:,2]>zt-.13]; y0,y1=K[:,1].min(),K[:,1].max(); return dict(zt=zt,x=(K[:,0].max()-K[:,0].min())/2,cy=(y0+y1)/2+.004,ry=(y1-y0)/2,yeux=P[A['I']['helper-l-eye']].mean(0)[2])
def grille(nom,G,mat,ferme=True):
    n,m=len(G),len(G[0]); return objet(nom,[tuple(p) for l in G for p in l],[(i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j) for i in range(n-1) for j in range(m if ferme else m-1)],mat)
def cape_(A,X,mat,haut=1.465,bas=.86,l0=.165,l1=.255,y0=.090,y1=.185,ourlet=None):
    """une cape courte : accrochée aux épaules, elle suit le dos en haut et flotte un peu en bas"""
    n,m=12,13; g=[]
    for i in range(n+1):
        s=i/n; w=l0+(l1-l0)*s**.8; z=haut-(haut-bas)*s; g.append([(u*w*(1+.02*math.sin(j)),y0+(y1-y0)*s**.6-.085*(abs(u)**2.2)*(1-.55*s)+.020*(.3+s)*math.sin(u*9+s*1.2),z-.030*(1-s)*abs(u)**2-.012*s*math.cos(u*9)) for j in range(m) for u in(2*j/(m-1)-1,)])
    po=lambda q:{'spine_03':1-float(st(haut-q[2],.10,.42)),'spine_01':float(st(haut-q[2],.10,.42))*(1-.55*float(st(haut-q[2],.36,.60))),'pelvis':.55*float(st(haut-q[2],.10,.42))*float(st(haut-q[2],.36,.60))}
    O=[drape(A,'cape',g,mat,po,.008)]
    if ourlet: O.append(drape(A,'ourlet-cape',[[(x*1.004,y+.004,z+.034*(1-k)-.004) for x,y,z in g[-1]] for k in(0,1)],ourlet,po,.014))
    return O
# ---- le lancier : hoplite aux bras nus, casque corinthien, cuirasse d'écailles
def lancier(X):
    matieres_deux(X); A=anatomie(.88,.47,.80); grossir(A,'head',1.10); [grossir(A,'hand_'+c,1.20) for c in 'lr']; squelette(A); arm=A['arm']; B=A['B']; O=[]; zc=1.045
    O.append(peau(A,'peau',lambda C,D:(D['head']+D['neck_01']>.4)|(bras_(D)+mains_(D)>.30)|(jambe_(D)>.5)&(C[:,2]<.86)|pied_(C,D)|(D['foot_l']+D['foot_r']+D['ball_l']+D['ball_r']>.3),X.chair))
    mc={c:avantbras(A,c,0,0) for c in 'lr'}; ub={c:(np.array(B['upperarm_'+c][0]),np.array(B['upperarm_'+c][1])) for c in 'lr'}
    # tunique bleue : manches courtes, bas de jupe sous les lanières
    O.append(peau(A,'manches',lambda C,D:(D['upperarm_l']+D['upperarm_r']+D['clavicle_l']+D['clavicle_r']+D['spine_03']>.5)&(C[:,2]>1.15),X.bleu,lambda Q:.018+.020*st(np.abs(Q[:,0]),.20,.33)+plis(Q,17,.012,(1,1,.5)),1,.008,[(ub[c][0]*.40+ub[c][1]*.60,ub[c][0]-ub[c][1],(lambda s:lambda q:q.x*s>.17)(1 if c=='l' else -1)) for c in 'lr']+[((0,0,1.50),(0,-.35,-1))],groupes=('helper-tights',)))
    for c in 'lr': d=ub[c][1]-ub[c][0]; d/=np.linalg.norm(d); O.append(bande(A,'galon',ub[c][0]*.44+ub[c][1]*.56,d,.026,X.or_,.043,(lambda c:lambda C,D:D['upperarm_'+c]>.5)(c),epais=.006))
    O.append(peau(A,'bas-tunique',lambda C,D:C[:,2]>.5,X.bleu,.008,1,.006,[((0,0,.690),(0,0,1)),((0,0,.93),(0,0,-1))],forme=jupe_(zc,.040,.07),groupes=('helper-skirt',)))
    # cuirasse, lanières de cuir, ceinture
    O.append(peau(A,'cuirasse',lambda C,D:(tors_(D)>.45)&(C[:,2]>.98),X.ecailles,lambda Q:.030+.006*st(Q[:,2],1.15,1.30),1,.010,[((k*.172,0,1.36),(-k,0,.10)) for k in(1,-1)]+[((0,0,1.485),(0,-.42,-1))],lisse=1,groupes=('helper-tights',)))
    O.append(bande(A,'encolure',(0,-.02,1.462),(0,-.42,-1),.030,X.bronze,.036,lambda C,D:(tors_(D)>.4)&(C[:,2]>1.36)&(np.abs(C[:,0])<.20),epais=.008))
    O.append(peau(A,'lanieres',lambda C,D:C[:,2]>.5,X.lanieres,.026,1,.008,[((0,0,.765),(0,0,1)),((0,0,zc+.01),(0,0,-1))],forme=jupe_(zc,.018,.07,11),groupes=('helper-skirt',)))
    O.append(bande(A,'ceinture',(0,0,zc),(0,.10,1),.066,X.cuir,.044,lambda C,D:(C[:,2]>.85)&(C[:,2]<1.25)&(np.abs(C[:,0])<.25),epais=.012)); yb=-.192
    O.append(_joint('plaque',[revolution('p',[(.046,0),(.048,.010),(.036,.016),(.026,.014),(.001,.020)],X.or_,20)])); O[-1].data.transform(M.Translation((0,yb,zc-.018))@M.Rotation(pi/2,4,'X')); O[-1]=lie(O[-1],arm,'pelvis')
    # épaulières de cuir cloutées
    for k in(1,-1): O.append(peau(A,'epauliere',lambda C,D:(tors_(D)+D['upperarm_l']+D['upperarm_r']>.5)&(C[:,2]>1.22),X.cuir,.046,1,.012,[((k*.080,0,0),(k,0,0)),((k*.175,0,0),(-k,0,0)),((0,0,1.285),(0,0,1))],lisse=1,groupes=('helper-tights',))); [O.append(peau(A,'liston',lambda C,D:(tors_(D)+D['upperarm_l']+D['upperarm_r']>.5)&(C[:,2]>1.22),X.or_,.054,1,.010,[((k*(x-.008),0,0),(k,0,0)),((k*(x+.008),0,0),(-k,0,0)),((0,0,1.285),(0,0,1))],lisse=1,groupes=('helper-tights',))) for x in(.086,.170)]
    O+=cape_(A,X,X.bleu,ourlet=X.or_)
    # jambières de bronze, sandales
    yt=(B['calf_l'][0][1]+B['foot_l'][0][1])/2
    O.append(peau(A,'jambieres',lambda C,D:pied_(C,D)&(C[:,2]<.60)&(C[:,2]>.08)&(C[:,1]<yt+.026),X.bronze,lambda Q:.012+.010*st(Q[:,2],.40,.50),1,.008,[((0,0,.120),(0,.25,1)),((0,0,.520),(0,0,-1))],lisse=1,groupes=('body',)))
    for z in(.515,.130): O.append(bande(A,'filet-jambiere',(0,0,z),(0,.1,1),.020,X.or_,.024,lambda C,D:pied_(C,D)&(C[:,1]<yt+.032),groupes=('body',),epais=.006))
    O.append(bande(A,'semelle',(0,0,.008),(0,0,1),.036,X.semelle,.014,lambda C,D:C[:,2]<.10,groupes=('body',),epais=.0,forme=sol_))
    for y,z,n in((-.075,.070,(0,.75,.66)),(-.130,.050,(0,.80,.60)),(-.035,.095,(0,.5,.86))): O.append(bande(A,'bride',(0,y,z),n,.024,X.cuirn,.007,lambda C,D:C[:,2]<.16,groupes=('body',),epais=.006))
    for c in 'lr': g=(lambda c:lambda C,D:D['lowerarm_'+c]+D['hand_'+c]>.5)(c); p,d,l=avantbras(A,c,.52,.94); O.append(bande(A,'bracelet',p,d,l,X.cuirn,.010,g,groupes=('body',),epais=.006)); [O.append(bande(A,'filet',p+d*l*k,d,.014,X.or_,.0165,g,groupes=('body',),epais=.004)) for k in(-.46,.46)]
    # casque corinthien : une coque percée d'un T, un haut cimier
    q=mesures_tete(A); Rx,Ry,cy=q['x']+.022,q['ry']+.024,q['cy']; zr=q['yeux']+.030; h=q['zt']-zr+.032; T0=M.Translation((0,cy,zr)); prof=[(-.150,1.02),(-.120,.97),(-.085,.965),(-.055,.985),(-.030,1.0),(-.006,1.015),(.016,1.03),(.030,1.0),(h*.38,.975),(h*.62,.89),(h*.82,.70),(h*.95,.42),(h*1.02,.14),(h*1.035,.004)]; n=48
    def pt(i,j):
        z,r=prof[i]; a=2*pi*j/n-pi/2; f=max(0,-math.sin(a)); k=st(-z,.02,.15); return P3(Rx*r*cos(a)*(1-.05*k),Ry*r*math.sin(a)*(1+.10*k*f)-(.0),z-.028*float(k)*f**4)
    trou={}   # demi-ouverture (en cases) à chaque rang, vers l'avant
    for i in range(5): trou[i]={0:2,1:2,2:2,3:7,4:7}[i]
    vs=[tuple(pt(i,j)) for i in range(len(prof)) for j in range(n)]; fs=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(prof)-1) for j in range(n) if not(i in trou and (j<trou[i] or j>=n-trou[i]))]
    co=objet('coque',vs,fs,X.bronze); m=co.modifiers.new('e','SOLIDIFY'); m.thickness=.010; m.offset=1; cs=[maille(co)]
    cs.append(objet('nasal',[(x*w,-(Ry*1.03+f),z) for z,w,f in((.010,.020,0),(-.030,.013,.008),(-.082,.016,.012)) for x,f in((-1,f),(0,f+.009),(1,f))],[(0,1,4,3),(1,2,5,4),(3,4,7,6),(4,5,8,7)],X.bronze,False))
    cs.append(tube('arcade',[tuple(pt(5,j)*P3(1.02,1.02,1)+P3(0,-.004,.004)) for j in range(-8,9)],.0085,X.or_,res=2)); cs.append(tube('bandeau',[(Rx*1.045*cos(a),Ry*1.045*math.sin(a),.022) for a in np.linspace(0,2*pi,40)[:-1]],.0075,X.or_,ferme=True,res=2))
    cr=lambda b,d:P3(0,-(Ry+d)*cos(b),.020+(h*1.03-.012+d)*math.sin(b))   # l'arête du crâne, de l'avant (0) à la nuque (pi)
    cs.append(tube('porte-cimier',[tuple(cr(b,.018)) for b in np.linspace(.42*pi/2,1.75*pi/2,14)],.0125,X.or_,res=2)); cq=_joint('casque',cs); cq.data.transform(T0); O.append(lie(cq,arm,'head'))
    ra=[];di=[]; R=random.Random(9)
    for i in range(900): b=R.uniform(.40,1.98)*pi/2; w=T0@V(cr(b,.020)+P3(R.gauss(0,.010),0,0)); u=P3(R.gauss(0,.07),-cos(b)*.9+.22+R.gauss(0,.05),math.sin(b)*1.0+R.gauss(0,.04)); ra.append(tuple(w)); di.append(tuple(u))
    O.append(meches(A,'cimier',ra,di,X.crin,.115,.0080,gravite=.10)); O.append(meches(A,'queue',[tuple(T0@V((R.gauss(0,.014),Ry+.020,.03-.02*R.random()))) for _ in range(160)],[(R.gauss(0,.10),.42,-.8) for _ in range(160)],X.crin,.20,.0085,gravite=.35)); O+=visage(A,X)
    A['outils']={'lance':lance_(X)}; A['O']=O; return A
def lance_(X,l=2.16):
    """la lance : 0 au talon ferré ; fer en feuille, touffe de crin bleu dessous"""
    f=[(-.004,l-.30),(-.018,l-.27),(-.040,l-.19),(-.030,l-.08),(0,l),(.030,l-.08),(.040,l-.19),(.018,l-.27),(.004,l-.30)]; n=len(f)
    O=[tube('hampe',[(0,0,z) for z in np.linspace(.10,l-.27,12)],.0165,X.bois,res=3),revolution('talon',[(.001,0),(.012,.05),(.020,.10),(.022,.115),(.017,.13)],X.bronze,12),revolution('douille',[(.020,l-.42),(.024,l-.40),(.021,l-.34),(.014,l-.27)],X.bronze,14)]
    for s in(-1,1): O.append(objet('fer',[(x,0,z) for x,z in f]+[(0,s*.014,l-.25),(0,s*.016,l-.19),(0,s*.010,l-.08)],[(1,2,n+1,n),(2,3,n+2,n+1),(3,4,n+2),(7,n,n+1,6)[::-1][::1],(6,n+1,n+2,5),(5,n+2,4),(0,1,n),(8,n,7)],X.lame,False))
    O.append(tube('poignee',[(0,0,z) for z in np.linspace(.90,1.18,8)],lambda u:.0195+.002*math.sin(u*60),X.cuirn,res=3))
    R=random.Random(2); vs=[];fs=[]
    for i in range(70):
        a=R.uniform(0,2*pi); b=len(vs); d=P3(cos(a),math.sin(a),0); c=[d*.020+P3(0,0,l-.425),d*.040+P3(0,0,l-.47),d*.036*R.uniform(.8,1.3)+P3(0,0,l-.555-.03*R.random())]; w=np.cross(d,(0,0,1))*.011; vs+=[tuple(p+s*w*k) for p,k in zip(c,(1,1.2,.3)) for s in(-1,1)]; fs+=[(b,b+1,b+3,b+2),(b+2,b+3,b+5,b+4)]
    tf=objet('touffe',vs,fs,X.crin); a=tf.data.attributes.new('teinte','FLOAT','POINT'); a.data.foreach_set('value',np.array([R.uniform(.35,.9) for _ in vs],dtype='f4')); O.append(tf); return _joint('lance',O)
# ---- l'archer : capuche bleue, col turquoise, pantalon blanc, carquois dans le dos
def archer(X):
    matieres_deux(X); A=anatomie(.66,.46,.78); grossir(A,'head',1.11); [grossir(A,'hand_'+c,1.20) for c in 'lr']; squelette(A); arm=A['arm']; B=A['B']; O=[]; zc=1.045; q=mesures_tete(A); zt,cy,yeux=q['zt'],q['cy'],q['yeux']; x_=q['x']
    O.append(peau(A,'peau',lambda C,D:(D['head']+D['neck_01']>.4)|(bras_(D)+mains_(D)>.30),X.chair)); ub={c:(np.array(B['upperarm_'+c][0]),np.array(B['upperarm_'+c][1])) for c in 'lr'}
    # tunique à manches courtes, galons dorés, jupe fendue
    O.append(peau(A,'tunique',lambda C,D:(tors_(D)+D['upperarm_l']+D['upperarm_r']>.55)&(C[:,2]>1.0),X.bleu,lambda Q:.013+.022*st(np.abs(Q[:,0]),.20,.33)+.010*st(1.16-Q[:,2],0,.14)*(np.abs(Q[:,0])<.2)+plis(Q,16,.012,(1,1,.45)),1,.007,[(ub[c][0]*.30+ub[c][1]*.70,ub[c][0]-ub[c][1],(lambda s:lambda q:q.x*s>.17)(1 if c=='l' else -1)) for c in 'lr']+[((0,0,1.50),(0,-.35,-1))],groupes=('helper-tights',)))
    for c in 'lr': d=ub[c][1]-ub[c][0]; d/=np.linalg.norm(d); O.append(bande(A,'galon',ub[c][0]*.34+ub[c][1]*.66,d,.030,X.or_,.041,(lambda c:lambda C,D:D['upperarm_'+c]>.5)(c),epais=.006))
    for z0,z1,mt,d in((.752,zc+.02,X.bleu,.024),(.728,.760,X.or_,.027)): O.append(peau(A,'jupe',lambda C,D:C[:,2]>.55,mt,d,1,.006,[((0,0,z0),(0,0,1)),((0,0,z1),(0,0,-1))],forme=jupe_(zc,.050,.11,9),groupes=('helper-skirt',)))
    O.append(bande(A,'ceinture',(0,0,zc),(0,.10,1),.064,X.cuir,.036,lambda C,D:(C[:,2]>.85)&(C[:,2]<1.25)&(np.abs(C[:,0])<.25),epais=.012)); yb=-.182
    O.append(lie(maille(tube('boucle',[(x,yb,zc-.018+z) for x,z in((-.034,-.030),(.034,-.030),(.034,.030),(-.034,.030))],.0085,X.or_,ferme=True,res=3)),arm,'pelvis')); O.append(lie(boule_('bourse',(.180,-.075,zc-.10),.044,X.cuirn,(.9,.75,1.15)),arm,'pelvis'))
    # baudrier du carquois
    O.append(bande(A,'baudrier',(0,0,1.235),(.72,0,.69),.044,X.cuir,.034,lambda C,D:(tors_(D)>.5)&(C[:,2]>1.0)&(C[:,2]<1.265),epais=.008))
    # pantalon blanc, bottes
    O.append(peau(A,'pantalon',lambda C,D:(jambe_(D)+D['pelvis']>.5)&(C[:,2]<.88)&(C[:,2]>.24),X.blanc,lambda Q:.010+.030*st(Q[:,2],.40,.50)*(1-st(Q[:,2],.60,.80))+plis(Q,13,.016,(1,1,.55),3.),1,0,[((0,0,.33),(0,0,1))],groupes=('helper-tights',)))
    O.append(peau(A,'bottes',lambda C,D:pied_(C,D)&(C[:,2]<.54),X.cuir,lambda Q:.013+.010*st(Q[:,2],.24,.40)+plis(Q,24,.007,(1,1,1.6)),1,.006,[((0,0,.425),(0,0,-1))],forme=sol_,groupes=('helper-tights',)))
    O.append(bande(A,'revers-botte',(0,0,.405),(0,0,1),.056,X.cuirn,.034,lambda C,D:pied_(C,D)&(C[:,2]<.64),epais=.014)); O.append(bande(A,'semelle',(0,0,.008),(0,0,1),.034,X.semelle,.021,lambda C,D:C[:,2]<.10,epais=.0,forme=sol_)); O.append(bande(A,'bride',(.197,-.055,.075),(0,.75,.66),.030,X.cuirn,.021,lambda C,D:C[:,2]<.22,epais=.006))
    for c in 'lr': g=(lambda c:lambda C,D:D['lowerarm_'+c]+D['hand_'+c]>.5)(c); p,d,l=avantbras(A,c,.36,.94); O.append(bande(A,'brassard',p,d,l,X.cuir,.011,g,groupes=('body',),epais=.006)); [O.append(bande(A,'filet',p+d*l*k,d,.014,X.or_,.0175,g,groupes=('body',),epais=.004)) for k in(-.46,.46)]
    # capuche : la tête sans le visage, une pointe vers l'arrière ; le camail d'étoffe sur les épaules
    face=lambda C:(C[:,1]<cy-.020)&(np.abs(C[:,0])<x_*.86)&(C[:,2]<yeux+.062)&(C[:,2]>yeux-.135)
    def pointe(p): k=float(st(p[1],cy-.02,cy+.10)*st(p[2],yeux-.06,yeux+.05)); av=float(st(cy-.02-p[1],0,.08)*st(p[2],yeux+.02,yeux+.08)); w=float(st(p[2],yeux-.095,yeux-.060)*(1-st(p[2],yeux+.015,yeux+.050))*st(abs(p[0]),x_*.55,x_*.85)); a=np.arctan2((p[1]-cy)/(q['ry']+.040),p[0]/(x_+.036)); p=np.array([p[0]*(1-w)+(x_+.036)*cos(a)*w,p[1]*(1-w)+(cy+(q['ry']+.040)*math.sin(a))*w,p[2]]); return P3(p[0]*(1-.18*k),p[1]+.050*k-.022*av,p[2]-.018*k+.004)
    O.append(peau(A,'capuche',lambda C,D:((D['head']+D['neck_01']>.5)&~face(C)|(tors_(D)>.5)&(C[:,2]>1.44)),X.bleu,lambda Q:.040+.016*st(1.56-Q[:,2],0,.10)+plis(Q,13,.020,(1,1,.6)),1,.012,[((0,0,1.42),(0,-.15,1))],lisse=9,forme=pointe))
    O+=ourlet(A,O[-1],lambda c:c[1]<cy and c[2]>yeux-.10,X.bleu,.011)
    O.append(peau(A,'camail',lambda C,D:(tors_(D)+D['upperarm_l']+D['upperarm_r']>.40)&(C[:,2]>1.27),X.bleu,lambda Q:.036+plis(Q,12,.020,(1,1,.35),5.),1,.010,[((0,.02,1.350),(0,-.42,1),lambda q:q.y<.02),((0,.02,1.350),(0,.30,1),lambda q:q.y>=.02),((0,0,1.50),(0,-.50,-1))]+[((k*.255,0,1.36),(-k,0,.55)) for k in(1,-1)],lisse=5,groupes=('helper-tights',)))
    for nn,f in((-.42,lambda y:y<.03),(.30,lambda y:y>=.01)): O.append(bande(A,'galon-camail',(0,.02,1.356),(0,nn,1),.024,X.or_,.049,(lambda f:lambda C,D:(tors_(D)>.5)&f(C[:,1])&(C[:,2]>1.22)&(C[:,2]<1.50)&(np.abs(C[:,0])<.23))(f),lisse=5,epais=.006))
    col=[]
    for i in range(40): a=2*pi*i/40; f=max(0,-math.sin(a)); col.append((.118*cos(a)*(1+.04*math.sin(a*7)),-.006+.104*sin(a)-.022*f,1.500-.080*f**1.6+.010*math.sin(a*5+1)))
    for dz,rr,f in((0,.030,3),(-.030,.027,5)): O.append(lie(maille(tube('col',[(x*(1-dz*4.4),y*(1-dz*4.4),z+dz) for x,y,z in col],lambda u,rr=rr,f=f:rr*(1+.22*math.sin(u*2*pi*f)+.12*math.sin(u*2*pi*11)),X.turquoise,ferme=True,res=3)),arm,'spine_03'))
    O.append(lie(boule_('agrafe',(0,-.170,1.400),.022,X.or_,(1,.6,1)),arm,'spine_03'))
    # mèches sous la capuche
    z_=lambda C:(C[:,1]<cy-.045)&(C[:,2]>yeux+.045)&(C[:,2]<yeux+.095)&(np.abs(C[:,0])<x_*.8); p,n=crane(A,90,z_,2); O.append(meches(A,'frange',p-n*.004,n*.5+np.array([0,-.25,-.9]),X.cheveux,.050,.0085,gravite=.4)); O+=visage(A,X)
    # carquois et ses flèches, en travers du dos, l'ouverture derrière l'épaule droite
    cs=[revolution('etui',[(.001,-.30),(.050,-.30),(.054,-.28),(.060,.22),(.064,.235),(.052,.235),(.050,.10),(.001,.10)],X.cuirn,18)]+[revolution('cercle',[(r,z-.016),(r+.009,z-.012),(r+.009,z+.012),(r,z+.016)],X.or_,18) for r,z in((.052,-.275),(.0565,-.03),(.0605,.215))]; R=random.Random(4)
    for i in range(7):
        a=2*pi*i/7; r=.030*(i>0); x,y=r*cos(a),r*math.sin(a); hh=.36+.04*R.random(); cs.append(tube('fut',[(x,y,.05),(x*1.3,y*1.3,hh)],.0055,X.bois,res=2)); mt=X.bleu if i%2 else X.plume
        for k in range(3): b=2*pi*k/3+i; d=P3(cos(b),math.sin(b),0)*.024; o=P3(x*1.3,y*1.3,0); cs.append(objet('plume',[tuple(o+P3(0,0,hh-.115)),tuple(o+d+P3(0,0,hh-.095)),tuple(o+d+P3(0,0,hh-.012)),tuple(o+P3(0,0,hh-.004))],[(0,1,2,3)],mt,False))
    cq=_joint('carquois',cs); cq.data.transform(M.Translation((-.035,.185,1.235))@M.Rotation(-.50,4,'Y')@M.Rotation(.10,4,'X')); O.append(lie(cq,arm,'spine_03')); A['outils']=arc_(X); A['O']=O; return A
ARC=dict(repos=[(0,0),(.012,.10),(.004,.22),(-.055,.38),(-.130,.52),(-.150,.585),(-.128,.625)],bande=[(0,0),(.006,.10),(-.030,.215),(-.130,.350),(-.265,.445),(-.310,.495),(-.300,.540)])   # (vers la cible, le long de l'arc)
def arc_(X):
    """l'arc : 0 à la poignée, X vers la cible ; une clé de forme le bande. La corde : deux brins qu'on tend du bout à l'encoche"""
    def branche(P,n=9):
        x=np.linspace(0,1,len(P)); from scipy.interpolate import PchipInterpolator as Pc; f=Pc(x,np.array(P,float)); return [f(u) for u in np.linspace(0,1,n)]
    def forme(P): h=branche(P); return [(x,0,-z) for x,z in h[:0:-1]]+[(x,0,z) for x,z in h]
    ray=lambda u:.0205*(1-.62*abs(2*u-1)**1.5)+.006*(abs(2*u-1)<.10); a,b=(maille(tube('arc',forme(ARC[k]),ray,X.if_,res=3)) for k in('repos','bande')); a.shape_key_add(name='base'); k=a.shape_key_add(name='bande'); co=np.empty(len(b.data.vertices)*3,dtype='f4'); b.data.vertices.foreach_get('co',co); k.data.foreach_set('co',co); a.data.attributes.new('repos','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array([v.co for v in a.data.vertices],dtype='f4').ravel()); bpy.data.objects.remove(b)
    po=_joint('poignee',[tube('p',[(.004,0,z) for z in np.linspace(-.058,.058,7)],.0245,X.cuirn,res=3)]+[revolution('v',[(.022,z-.012),(.029,z),(.022,z+.012)],X.or_,14) for z in(-.066,.066)]); br=[_joint(n,[tube('b',[(0,0,0),(0,0,.5),(0,0,1)],.0050,X.cordelette,res=2)]) for n in('brin1','brin2')]
    O=[tube('fut',[(0,0,0),(0,0,.40),(0,0,.74)],.0075,X.bois,res=2),revolution('pointe',[(.001,.82),(.016,.755),(.007,.735)],X.fer,8)]
    for k in range(3): b=2*pi*k/3+.5; d=P3(cos(b),math.sin(b),0)*.027; O.append(objet('plume',[(0,0,.02),tuple(d+P3(0,0,.035)),tuple(d+P3(0,0,.115)),(0,0,.150)],[(0,1,2,3)],X.bleu if k else X.plume,False))
    return {'arc':a,'poignee':po,'brin1':br[0],'brin2':br[1],'fleche':_joint('fleche',O)}
from tenues import _joint
