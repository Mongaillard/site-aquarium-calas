# arbaletrier.py : l'arbalétrier. Chapeau de fer doré et sa plume, camail de mailles, gambison matelassé, cape turquoise ; son arbalète s'arme pour de bon.
from cavaliers import *; from tenues import _joint; from tenues2 import _tour; from math import radians as rad, sin, cos
def matelas_(nom,c,n=30,pas=.115,fil=None):
    """un gambison : des boudins verticaux cousus, une piqûre en travers de loin en loin, l'étoffe qui fronce au ras des coutures"""
    m,t,p=nt(nom); a,z=_tour(t); q=lambda k:tuple(min(1,x*k) for x in c); f=mth(t,'ABSOLUTE',mth(t,'SUBTRACT',mth(t,'FRACT',mth(t,'MULTIPLY',a,n/(2*pi))),.5)); g=mth(t,'ABSOLUTE',mth(t,'SUBTRACT',mth(t,'FRACT',mth(t,'MULTIPLY',z,1/pas)),.5)); d=mth(t,'MULTIPLY',mth(t,'SUBTRACT',.5,g),pas/.040)
    s=mth(t,'MINIMUM',mth(t,'SUBTRACT',.5,f),d); fr=bruitr(t,9,3,(1,1,.35)); s=mth(t,'ADD',s,mth(t,'MULTIPLY',mth(t,'SUBTRACT',fr,.5),.10)); co=ramp(t,s,[(0,q(.10)),(.045,q(.22)),(.14,q(.80)),(.34,q(1.12)),(.5,q(1.22))]); co=mixc(t,plage(t,bruitr(t,4.5,3),.38,.66,.45,0),co,q(.50)); L(t,creuse(t,co,.06,.8,q(.10)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.82; p.inputs['Specular IOR Level'].default_value=.22; p.inputs['Sheen Weight'].default_value=.12; bosse(t,p,plage(t,s,0,.42,0,1),1.,.020); return m
def chapeau_fer(A,X,metal,crin):
    """le chapeau de fer : une calotte à arête, un large bord tombant, une grande plume couchée vers l'arrière"""
    q=mesures_tete(A); Rx,Ry,cy=q['x']+.030,q['ry']+.030,q['cy']; zr=q['yeux']+.038; h=q['zt']-zr+.040; n=48; T0=M.Translation((0,cy,zr))@M.Rotation(rad(-3),4,'X'); prof=[(-.046,1.56),(-.030,1.42),(-.012,1.22),(.0,1.06),(.010,1.005),(h*.34,.985),(h*.60,.90),(h*.80,.72),(h*.94,.45),(h*1.01,.17),(h*1.03,.004)]
    vs=[(Rx*r*cos(a),Ry*r*sin(a)*(1+.04*(r>1.1)),z-.012*(r>1.1)*sin(a)**2*(r-1)*2+.007*max(0,1-abs(abs(cos(a)))*6)*(z>.01)*(r>.1)) for z,r in prof for a in(2*pi*j/n for j in range(n))]; co=objet('coque',vs,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(prof)-1) for j in range(n)],metal); m=co.modifiers.new('e','SOLIDIFY'); m.thickness=.007; m.offset=-1; cs=[maille(co)]
    cs.append(tube('bord',[(Rx*1.565*cos(a),Ry*1.565*1.04*sin(a),-.046-.0134*sin(a)**2) for a in np.linspace(0,2*pi,56)[:-1]],.0075,X.or_,ferme=True,res=2)); cs.append(tube('bandeau',[(Rx*1.03*cos(a),Ry*1.03*sin(a),.012) for a in np.linspace(0,2*pi,44)[:-1]],.0095,X.cuir,ferme=True,res=2))
    cs+=[boule_('clou',(Rx*1.05*cos(a),Ry*1.05*sin(a),.020),.0075,X.or_) for a in np.linspace(0,2*pi,17)[:-1]]; cs.append(tube('arete',[(0,-Ry*cos(b)*.99,(h*1.03)*sin(b)+.004) for b in np.linspace(.06*pi,.94*pi,14)],.0070,X.or_,res=2)); cs.append(boule_('porte',(Rx*.98,-.010,.045),.020,X.or_,(.7,1,1)))
    cq=_joint('chapeau',cs); cq.data.transform(T0); O=[lie(cq,A['arm'],'head')]; R=random.Random(6); ra=[];di=[]
    ax=lambda u:P3(Rx*1.02+.030*u,-.015+.235*u,.050+.150*math.sin(u*2.5)-.045*u*u)      # l'axe de la plume
    for i in range(560): u=R.random()**.9; s=1 if i%2 else -1; w=.055*(1-.55*u)*(.35+.65*min(1,u*5)); ra.append(tuple(T0@V(ax(u)))); di.append((s*w*9+R.gauss(0,.05),.75+R.gauss(0,.10),.10+R.gauss(0,.12)))
    O.append(meches(A,'plume',ra,di,crin,.085,.0085,gravite=.30)); O.append(lie(maille(tube('rachis',[tuple(T0@V(ax(u))) for u in np.linspace(0,.96,9)],lambda u:.006*(1-.6*u),X.plume,res=2)),A['arm'],'head')); return O
ARB=dict(noix=.030,repos=.215,arc=.330,nez=.440)     # le long du fût (Z = vers la cible), depuis la main de tir : la noix, la corde détendue, l'arc, l'étrier
def arbalete_(X):
    """l'arbalète : 0 à la main de tir, Z vers la cible, X vers le haut ; une clé de forme la bande"""
    fut=[(-.330,.032,.100,-.062),(-.324,.037,.110,-.062),(-.300,.038,.106,-.060),(-.235,.036,.084,-.050),(-.155,.032,.061,-.034),(-.090,.030,.047,-.019),(-.035,.031,.042,-.007),(.010,.034,.047,.0),(.040,.036,.050,.002),(.160,.034,.046,.003),(.300,.036,.048,.003),(.362,.034,.042,.004),(.372,.026,.032,.004)]; k=12      # la crosse tombe vers l'épaule et s'élargit, comme celle d'un fusil
    def rang(z,l,h,x0): return [(x0+h/2*np.sign(cos(a))*abs(cos(a))**.7,l/2*np.sign(sin(a))*abs(sin(a))**.7,z) for a in(2*pi*j/k for j in range(k))]
    G=[rang(*f) for f in fut]; O=[objet('fut',[p for l in G for p in l],[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(len(G)-1) for j in range(k)]+[tuple(range(k))[::-1],tuple((len(G)-1)*k+j for j in range(k))],X.bois)]
    O+=[revolution('frette',[(.0,z-.010),(1.06,z-.010),(1.12,z),(1.06,z+.010),(.0,z+.010)],X.or_,20,(h/2*1.05,l/2*1.05)) for z,l,h in((.120,.040,.054),(.300,.042,.056))]
    T_=[rang(z,l,h,-.062) for z,l,h in((-.3345,.030,.100),(-.3345,.041,.114),(-.3290,.044,.117),(-.3180,.0415,.1145),(-.3180,.030,.100))]; O.append(objet('talon',[p for l in T_ for p in l],[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(len(T_)-1) for j in range(k)]+[tuple(range(k))[::-1]],X.or_))      # la plaque de couche
    O.append(tube('gouttiere',[(.0275,0,.045),(.0275,0,.36)],.0045,X.if_,res=2)); O.append(_joint('noix',[revolution('n',[(.001,-.011),(.021,-.011),(.021,.011),(.001,.011)],X.bronze,16)])); O[-1].data.transform(M.Translation((.016,0,ARB['noix']))@M.Rotation(pi/2,4,'X'))
    O.append(tube('gachette',[(-.020,0,.056),(-.036,0,.055),(-.051,0,.048),(-.062,0,.052)],.0050,X.fer,res=2)); O.append(tube('etrier',[(.018,-.030,.362),(.022,-.046,.400),(.012,-.046,.455),(.004,-.030,.478),(.0,0,.484),(.004,.030,.478),(.012,.046,.455),(.022,.046,.400),(.018,.030,.362)],.0070,X.fer,res=2))
    O.append(tube('ligature',[(.027*cos(a)*1.05+.004,.024*sin(a)*1.05,.318+.024*(a/(2*pi*4))) for a in np.linspace(0,2*pi*4,64)],.0040,X.cordelette,res=1))
    base=_joint('arbalete',O); base.data.attributes.new('repos','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array([v.co for v in base.data.vertices],dtype='f4').ravel())
    # l'arc d'acier et sa corde : deux états, la clé passe de l'un à l'autre
    def arc(b):
        y1,z1=(.330,.205) if not b else (.285,.140); P=[(.012,s*y1*u,ARB['arc']+.012-(ARB['arc']+.012-z1)*u**1.9) for s,U in((-1,np.linspace(1,0,9)),(1,np.linspace(0,1,9)[1:])) for u in U]; a=tube('arc',P,lambda u:.0150*(1-.55*abs(2*u-1)**1.6),X.lame,res=3); c=P3(.027,0,ARB['noix'] if b else ARB['repos']); o=[a]
        for s in(-1,1): e=P3(.012,s*y1,z1); o.append(tube('corde',[tuple(e+(c-e)*u) for u in(0,.33,.66,1)],.0042,X.cordelette,res=2))
        o.append(tube('tranchefile',[tuple(c+P3(0,s*.028,0)) for s in(-1,0,1)],.0062,X.cuirn,res=2)); o+=[boule_('bout',(.012,s*y1,z1),.011,X.or_) for s in(-1,1)]; return _joint('arc',o)
    a,b=arc(0),arc(1); a.shape_key_add(name='base'); kb=a.shape_key_add(name='bande'); co=np.empty(len(b.data.vertices)*3,dtype='f4'); b.data.vertices.foreach_get('co',co); kb.data.foreach_set('co',co); a.data.attributes.new('repos','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array([v.co for v in a.data.vertices],dtype='f4').ravel()); bpy.data.objects.remove(b)
    return {'arbalete':base,'arc':a,'carreau':carreau_(X)}
def carreau_(X,l=.30):
    O=[tube('fut',[(0,0,0),(0,0,l*.5),(0,0,l)],.0080,X.bois,res=2),revolution('pointe',[(.001,l+.055),(.012,l+.020),(.012,l+.010),(.007,l-.008)],X.fer,4)]
    for s in(-1,1): O.append(objet('aileron',[(0,0,.015),(.004,s*.024,.022),(.004,s*.022,.085),(0,0,.110)],[(0,1,2,3)],X.bleu,False))
    return _joint('carreau',O)
def arbaletrier(X):
    matieres_monture(X); X.gambison=matelas_('gambison',(.012,.065,.40)); X.gambison_m=X.gambison; A=anatomie(.80,.52,.80); grossir(A,'head',1.11); [grossir(A,'hand_'+c,1.20) for c in 'lr']; squelette(A); arm=A['arm']; B=A['B']; O=[]; zc=1.035; q=mesures_tete(A); yeux,cy=q['yeux'],q['cy']
    O.append(peau(A,'peau',lambda C,D:(D['head']+D['neck_01']>.4)|(mains_(D)+D['lowerarm_l']+D['lowerarm_r']>.30),X.chair)); ub={c:(np.array(B['upperarm_'+c][0]),np.array(B['upperarm_'+c][1])) for c in 'lr'}; la={c:(np.array(B['lowerarm_'+c][0]),np.array(B['lowerarm_'+c][1])) for c in 'lr'}
    # chemise blanche bouffante, manchettes de cuir
    O.append(peau(A,'manches',lambda C,D:D['upperarm_l']+D['upperarm_r']+D['lowerarm_l']+D['lowerarm_r']+D['clavicle_l']+D['clavicle_r']>.45,X.blanc,lambda Q:.018+.016*st(np.abs(Q[:,0]),.22,.36)+plis(Q,17,.016,(1,1,.5)),1,.0,[(la[c][0]*.42+la[c][1]*.58,la[c][0]-la[c][1],(lambda s:lambda q:q.x*s>.2)(1 if c=='l' else -1)) for c in 'lr']+[((k*.165,0,0),(k,0,0),(lambda k:lambda q:q.x*k>0)(k)) for k in(1,-1)],groupes=('helper-tights',)))
    for c in 'lr': g=(lambda c:lambda C,D:D['lowerarm_'+c]+D['hand_'+c]>.5)(c); p,d,l=avantbras(A,c,.46,.95); O.append(bande(A,'brassard',p,d,l,X.cuir,.014,g,groupes=('body',),epais=.007)); [O.append(bande(A,'filet',p+d*l*k,d,.014,X.or_ if k else X.cuirn,.0215,g,groupes=('body',),epais=.004)) for k in(-.44,0,.44)]
    # gambison : le corps, puis la jupe fendue ; galon d'or au bas et aux emmanchures
    O.append(peau(A,'gambison',lambda C,D:(tors_(D)+D['upperarm_l']*.6+D['upperarm_r']*.6>.45)&(C[:,2]>.98),X.gambison,lambda Q:.036+.010*st(Q[:,2],1.15,1.32),1,.012,[((k*.232,0,1.36),(-k,0,-.12)) for k in(1,-1)]+[((0,0,1.490),(0,-.38,-1))],lisse=2,groupes=('helper-tights',)))
    for k in(1,-1): O.append(bande(A,'emmanchure',(k*.236,0,1.36),(k,0,.12),.024,X.or_,.054,(lambda k:lambda C,D:(tors_(D)+D['upperarm_l']+D['upperarm_r']>.4)&(C[:,2]>1.18)&(C[:,0]*k>.10))(k),epais=.007,lisse=2))
    for z0,z1,mt,d in((.700,zc+.02,X.gambison,.036),(.672,.708,X.or_,.040)): O.append(peau(A,'jupe',lambda C,D:C[:,2]>.5,mt,d,1,.010,[((0,0,z0),(0,0,1)),((0,0,z1),(0,0,-1))],forme=jupe_(zc,.030,.12,8),groupes=('helper-skirt',)))
    O.append(tube('fermeture',[(0,-.188-.012*sin((z-1.08)*8),z) for z in np.linspace(1.08,1.41,9)],.008,X.or_,res=2)); O[-1]=lie(maille(O[-1]),arm,'spine_02'); O+=[lie(boule_('bouton',(0,-.202-.012*sin((z-1.08)*8),z),.0125,X.or_,(1,.6,1)),arm,'spine_02' if z<1.28 else 'spine_03') for z in np.linspace(1.10,1.39,6)]
    # ceinturon, second baudrier pour le carquois de carreaux, bourse
    O.append(bande(A,'ceinture',(0,0,zc),(0,.10,1),.062,X.cuir,.056,lambda C,D:(C[:,2]>.85)&(C[:,2]<1.25)&(np.abs(C[:,0])<.26),epais=.012)); O.append(rosace(A,X,zc-.016,-.206)); O.append(bande(A,'pendant',(0,0,zc-.055),(-.30,.05,1),.036,X.cuirn,.066,lambda C,D:(C[:,2]>.80)&(C[:,2]<1.2)&(np.abs(C[:,0])<.28),epais=.008)); O.append(lie(boule_('bourse',(.185,-.095,zc-.105),.048,X.cuir,(.9,.75,1.15)),arm,'pelvis'))
    # col de mailles, écharpe et cape turquoise
    O.append(peau(A,'camail',lambda C,D:(tors_(D)>.4)&(C[:,2]>1.36)|(D['neck_01']>.4)&(C[:,2]<yeux-.10),X.mailles,lambda Q:.052+.010*st(1.50-Q[:,2],0,.10),1,.008,[((0,0,1.405),(0,-.15,1)),((0,0,yeux-.125),(0,-.55,-1)),((.150,0,0),(-1,0,0)),((-.150,0,0),(1,0,0))],lisse=4,groupes=('helper-tights',)))
    col=[]
    for i in range(40): a=2*pi*i/40; f=max(0,-math.sin(a)); col.append((.150*cos(a)*(1+.03*math.sin(a*7)),-.004+.128*sin(a)-.062*f,1.472-.070*f**1.6+.010*math.sin(a*5+1)))
    O.append(lie(maille(tube('col',col,lambda u:.026*(1+.22*math.sin(u*2*pi*3)+.12*math.sin(u*2*pi*11)),X.turquoise,ferme=True,res=3)),arm,'spine_03')); O.append(lie(boule_('agrafe',(0,-.214,1.404),.023,X.or_,(1,.6,1)),arm,'spine_03')); O+=cape_(A,X,X.turquoise,haut=1.482,bas=.74,l0=.168,l1=.285,y0=.158,y1=.238,ourlet=X.or_)
    # culotte blanche, bottes hautes
    O.append(peau(A,'pantalon',lambda C,D:(jambe_(D)+D['pelvis']>.5)&(C[:,2]<.88)&(C[:,2]>.24),X.blanc,lambda Q:.012+.032*st(Q[:,2],.42,.52)*(1-st(Q[:,2],.60,.80))+plis(Q,13,.016,(1,1,.55),3.),1,0,[((0,0,.35),(0,0,1))],groupes=('helper-tights',)))
    O.append(peau(A,'bottes',lambda C,D:pied_(C,D)&(C[:,2]<.60),X.cuir,lambda Q:.014+.010*st(Q[:,2],.24,.42)+plis(Q,24,.007,(1,1,1.6)),1,.006,[((0,0,.455),(0,0,-1))],forme=sol_,groupes=('helper-tights',)))
    O.append(bande(A,'revers-botte',(0,0,.430),(0,0,1),.066,X.cuirn,.036,lambda C,D:pied_(C,D)&(C[:,2]<.66),epais=.016)); O.append(bande(A,'filet-botte',(0,0,.398),(0,0,1),.012,X.or_,.046,lambda C,D:pied_(C,D)&(C[:,2]<.66),epais=.006)); O.append(bande(A,'semelle',(0,0,.008),(0,0,1),.034,X.semelle,.021,lambda C,D:C[:,2]<.10,epais=.0,forme=sol_))
    for y,z,nn in((-.055,.075,(0,.75,.66)),(-.02,.20,(0,.1,1))): O.append(bande(A,'bride',(.197,y,z),nn,.028,X.cuirn,.021,lambda C,D:C[:,2]<.30,epais=.007))
    # une barbe courte, quelques mèches sous le chapeau ; le chapeau de fer
    X.barbe=X.cheveux; z_=lambda C:(C[:,2]>yeux-.105)&(C[:,2]<yeux+.030)&(C[:,1]>cy-.030); p,n=crane(A,260,z_,2); O.append(meches(A,'cheveux',p-n*.004,n*.35+np.array([0,.20,-.9]),X.cheveux,.070,.0095,gravite=.5)); z_=lambda C:(C[:,2]>yeux-.135)&(C[:,2]<yeux-.070)&(C[:,1]<cy-.02); p,n=crane(A,420,z_,5); O.append(meches(A,'barbe',p-n*.004,n*.5+np.array([0,-.10,-.8]),X.cheveux,.034,.0060,gravite=.4)); O+=visage(A,X)+chapeau_fer(A,X,X.bronze,X.crin)
    # le carquois de carreaux, à la hanche droite
    cs=[revolution('etui',[(.001,-.19),(1.0,-.19),(1.04,-.17),(1.22,.10),(1.28,.115),(1.05,.115),(1.0,.02),(.001,.02)],X.cuir,18,(.036,.058))]+[revolution('cercle',[(r,z-.012),(r+.12,z-.008),(r+.12,z+.008),(r,z+.012)],X.or_,18,(.036,.058)) for r,z in((1.02,-.165),(1.24,.100))]; R=random.Random(4)
    for i in range(9): x,y=(R.uniform(-.022,.022),-.045+.0112*i); hh=.150+.030*R.random(); cs.append(tube('fut',[(x,y,.0),(x*1.2,y*1.2,hh)],.0062,X.bois,res=2)); cs+=[objet('aileron',[(x*1.2,y*1.2,hh-.075),(x*1.2+s*.020,y*1.2,hh-.070),(x*1.2+s*.020,y*1.2,hh-.015),(x*1.2,y*1.2,hh)],[(0,1,2,3)],X.bleu if i%2 else X.plume,False) for s in(-1,1)]
    cq=_joint('carquois',cs); cq.data.transform(M.Translation((-.262,.030,zc-.110))@M.Rotation(rad(16),4,'X')@M.Rotation(rad(-9),4,'Y')); O.append(lie(cq,arm,'pelvis'))
    A['outils']=arbalete_(X); A['O']=O; return A
