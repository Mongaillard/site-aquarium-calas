# troupes_ligues.py : le pavoisier et son grand bouclier, le frondeur, le sapeur et sa pioche ; plus bas, on y rattache l'homme-poisson et la prêtresse.
from arbaletrier import *; from tenues import _joint
def casque_nu(A,X,metal,bord,nasal=True,rivets=10,d=.020,arete=True):
    """une calotte de métal : timbre, bandeau riveté, nasal, une arête d'avant en arrière"""
    q=mesures_tete(A); Rx,Ry,cy=q['x']+d,q['ry']+d,q['cy']; zr=q['yeux']+.034; h=q['zt']-zr+.030; T0=M.Translation((0,cy,zr)); pr=[(1.05,-.018),(1.075,.0),(1.055,.026),(1.005,.030),(1.0,.040),(.985,h*.35),(.90,h*.62),(.70,h*.84),(.38,h*.97),(.12,h*1.03),(.001,h*1.05)]
    cs=[revolution('timbre',pr[4:],metal,44,(Rx,Ry)),revolution('bandeau',pr[:5],bord,44,(Rx,Ry))]; dome=lambda a,b,e=.005:((Rx+e)*cos(b)*math.sin(a),-(Ry+e)*cos(b)*cos(a),.026+(h*1.03-.020+e)*math.sin(b))
    if arete: cs+=[tube('nervure',[dome(a,b) for b in np.linspace(0,pi/2,9)],.0095,bord,res=2) for a in(0,pi/2,pi,-pi/2)]
    cs+=[boule_('rivet',((Rx*1.085)*math.sin(a),-(Ry*1.085)*cos(a),.004),.0090,X.or_) for a in np.linspace(0,2*pi,rivets+1)[:-1]]
    if nasal: cs.append(objet('nasal',[(x*w,-(Ry*1.055+f),z) for z,w,f in((.020,.022,0),(-.03,.013,.008),(-.070,.017,.015)) for x,f in((-1,f),(0,f+.009),(1,f))],[(0,1,4,3),(1,2,5,4),(3,4,7,6),(4,5,8,7)],bord,False))
    cq=_joint('casque',cs); cq.data.transform(T0); return [lie(cq,A['arm'],'head')]
def tignasse(A,X,n=520,long_=.062,r=.0115,frange=0.):
    """des cheveux en bataille : un tapis de mèches sur tout le crâne"""
    if 'vis' in A: import visages; return visages.coiffure(A,X.cheveux)
    c0=np.array(A['B']['head'][0])+P3(0,0,.085); zt=A['P'][A['I']['body'],2].max(); z_=lambda C:(C[:,2]>zt-.055)|((C[:,1]>c0[1]-.030)&(C[:,2]>zt-.175))|((C[:,1]>c0[1]+.035)&(C[:,2]>zt-.225))
    fin=bool(os.environ.get('PORTRAIT')); q,nn=crane(A,n*7 if fin else n,z_,2); d=q-P3(0,c0[1]+.035,zt-.01); d[:,2]*=.25; d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-6); return [meches(A,'cheveux',q-nn*.006,nn*.55+d*.85+np.array([0,-.10-frange,0]),X.cheveux,long_*(1.06 if fin else 1),r*.45 if fin else r,gravite=.62 if fin else .50),peau(A,'calotte',lambda C,D:(D['head']>.8)&z_(C),X.cheveux,.006)]
def barbe_(A,X,n=700,long_=.055,bas=.140,haut=.060,r=.0068):
    """barbe pleine et moustache"""
    if 'vis' in A: import visages; return visages.coiffure(A,X.cheveux,haut=False) if A['vis']['nom']=='soldat' else []
    q=mesures_tete(A); y,cy=q['yeux'],q['cy']; f=2 if os.environ.get('PORTRAIT') else 1; z_=lambda C:(C[:,2]>y-bas)&(C[:,2]<y-haut)&(C[:,1]<cy+.012)&~((np.abs(C[:,0])<.019)&(C[:,2]>y-.088)&(C[:,2]<y-.070)); p,n_=crane(A,n*f,z_,5); O=[meches(A,'barbe',p-n_*.004,n_*.55+np.array([0,-.12,-.8]),X.cheveux,long_,r/f**.5,gravite=.45)]
    z_=lambda C:(C[:,2]>y-.068)&(C[:,2]<y-.052)&(C[:,1]<cy-.05)&(np.abs(C[:,0])<.036); p,n_=crane(A,70*f,z_,6); O.append(meches(A,'moustache',p-n_*.002,n_*.35+np.stack([np.sign(p[:,0])*.9,0*p[:,0]-.1,0*p[:,0]-.45],1),X.cheveux,.040,.0055/f**.5,gravite=.4)); return O
def bottes_(A,X,haut=.40,mat=None,revers=None):
    mat=mat or X.cuir; O=[peau(A,'bottes',lambda C,D:pied_(C,D)&(C[:,2]<haut+.14),mat,lambda Q:.015+.011*st(Q[:,2],.22,.40)+plis(Q,24,.008,(1,1,1.6)),1,.006,[((0,0,haut+.02),(0,0,-1))],forme=sol_,groupes=('helper-tights',)),bande(A,'semelle',(0,0,.010),(0,0,1),.038,X.semelle,.023,lambda C,D:C[:,2]<.10,epais=.0,forme=sol_)]
    if revers: O.append(bande(A,'revers-botte',(0,0,haut),(0,0,1),.064,revers,.037,lambda C,D:pied_(C,D)&(C[:,2]<haut+.24),epais=.016))
    O+=[bande(A,'bride',(0,y,z),n,.030,X.cuirn,.023,lambda C,D:C[:,2]<.30,epais=.007) for y,z,n in((-.055,.075,(0,.75,.66)),(-.02,.20,(0,.1,1)))]; return O
def ceinturon(A,X,zc,d=.046,larg=.066,mat=None,boucle=True):
    q=lambda C,D:(C[:,2]>.80)&(C[:,2]<1.28)&(np.abs(C[:,0])<.30); O=[bande(A,'ceinture',(0,0,zc),(0,.10,1),larg,mat or X.cuir,d,q,epais=.012)]
    if boucle: O.append(rosace(A,X,zc-.016,_devant(O[0],zc-.016)-.004))
    return O
def _devant(o,z,x=0.,rayon=.03):
    """le y le plus en avant d'un vêtement, à une hauteur"""
    V_=np.array([v.co for v in o.data.vertices]); k=(np.abs(V_[:,2]-z)<rayon)&(np.abs(V_[:,0]-x)<rayon*1.3); return float(V_[k,1].min()) if k.any() else float(V_[:,1].min())
def manches_(A,mat,k=.60,d=.018,galon=None,col=1.50):
    """manches courtes : k, la part du bras couverte"""
    B=A['B']; ub={c:(np.array(B['upperarm_'+c][0]),np.array(B['upperarm_'+c][1])) for c in 'lr'}; O=[peau(A,'manches',lambda C,D:(D['upperarm_l']+D['upperarm_r']+D['clavicle_l']+D['clavicle_r']+D['spine_03']>.5)&(C[:,2]>1.10),mat,lambda Q:d+.020*st(np.abs(Q[:,0]),.20,.33)+plis(Q,17,.012,(1,1,.5)),1,.008,[(ub[c][0]*(1-k)+ub[c][1]*k,ub[c][0]-ub[c][1],(lambda s:lambda q:q.x*s>.17)(1 if c=='l' else -1)) for c in 'lr']+[((0,0,col),(0,-.35,-1))],groupes=('helper-tights',))]
    if galon:
        for c in 'lr': e=ub[c][1]-ub[c][0]; e/=np.linalg.norm(e); O.append(bande(A,'galon',ub[c][0]*(1.04-k)+ub[c][1]*(k-.04),e,.026,galon,d+.025,(lambda c:lambda C,D:D['upperarm_'+c]>.5)(c),epais=.006))
    return O
def brassards(A,X,k0,k1,mat,d=.012,filet=None,cotes='lr'):
    O=[]
    for c in cotes: g=bras_av(c); p,e,l=avantbras(A,c,k0,k1); O.append(bande(A,'brassard',p,e,l,mat,d,g,groupes=('body',),epais=.007)); O+=[bande(A,'filet',p+e*l*k,e,.014,filet,d+.0068,g,groupes=('body',),epais=.004) for k in(-.46,.46)] if filet else []
    return O
# ---- le pavoisier : cuirasse à lames, casque à crête, grand bouclier debout
def pavoisier(X):
    matieres_deux(X); A=anatomie(.92,.62,.70); grossir(A,'head',1.10); [grossir(A,'hand_'+c,1.20) for c in 'lr']; squelette(A); arm=A['arm']; B=A['B']; O=[]; zc=1.040
    O.append(peau(A,'peau',lambda C,D:(D['head']+D['neck_01']>.4)|(bras_(D)+mains_(D)>.30)|(jambe_(D)>.5)&(C[:,2]<.86),X.chair)); O+=manches_(A,X.bleu,.72,.020,X.or_)
    O.append(peau(A,'bas-tunique',lambda C,D:C[:,2]>.5,X.bleu,.010,1,.006,[((0,0,.640),(0,0,1)),((0,0,.93),(0,0,-1))],forme=jupe_(zc,.040,.09),groupes=('helper-skirt',))); O.append(peau(A,'ourlet',lambda C,D:C[:,2]>.5,X.or_,.013,1,.006,[((0,0,.622),(0,0,1)),((0,0,.646),(0,0,-1))],forme=jupe_(zc,.040,.09),groupes=('helper-skirt',)))
    # la cuirasse : un fond de cuir, des lames de bronze qui se chevauchent, des attaches dorées devant
    O.append(peau(A,'fond',lambda C,D:(tors_(D)>.45)&(C[:,2]>.98),X.cuirn,.026,1,.008,[((k*.176,0,1.36),(-k,0,.10)) for k in(1,-1)]+[((0,0,1.480),(0,-.42,-1))],lisse=1,groupes=('helper-tights',)))
    for i,z in enumerate(np.arange(1.082,1.345,.0525)):
        O.append(bande(A,'lame',(0,0,z),(0,.05,1),.050,X.bronze,.034+.007*st(z,1.15,1.30),lambda C,D:(tors_(D)>.45)&(C[:,2]>.98),epais=.013,lisse=2)); O.append(bande(A,'jonc',(0,0,z-.022),(0,.05,1),.010,X.or_,.041+.007*st(z,1.15,1.30),lambda C,D:(tors_(D)>.45)&(C[:,2]>.98),epais=.012,lisse=2))
        y=_devant(O[-2],z)-.004; O.append(lie(boite('attache',-.030,.030,y-.012,y+.004,z-.010,z+.010,X.or_,.004),arm,'spine_01' if z<1.17 else 'spine_02' if z<1.29 else 'spine_03'))
    ep=lambda C,D:(tors_(D)+D['upperarm_l']+D['upperarm_r']>.5)&(C[:,2]>1.20)
    for k in(1,-1):   # trois lames courbes par-dessus chaque épaule, puis les spallières
        for x0,x1,e in((.062,.108,.046),(.104,.152,.050),(.148,.196,.054)): O.append(peau(A,'epauliere',ep,X.bronze,e,1,.012,[((k*x0,0,0),(k,0,0)),((k*x1,0,0),(-k,0,0)),((0,0,1.300),(0,0,1))],lisse=2,groupes=('helper-tights',))); O.append(peau(A,'jonc',ep,X.or_,e+.006,1,.010,[((k*(x1-.011),0,0),(k,0,0)),((k*x1,0,0),(-k,0,0)),((0,0,1.300),(0,0,1))],lisse=2,groupes=('helper-tights',)))
    for c in 'lr':
        a,b=np.array(B['upperarm_'+c][0]),np.array(B['upperarm_'+c][1]); d=(b-a)/np.linalg.norm(b-a); l=np.linalg.norm(b-a); g=(lambda c:lambda C,D:D['upperarm_'+c]+D['clavicle_'+c]>.35)(c)
        for k0,k1,e in((-.10,.24,.056),(.18,.42,.050),(.36,.56,.046)): O.append(bande(A,'spalliere',a+d*l*(k0+k1)/2,d,l*(k1-k0),X.bronze,e,g,groupes=('helper-tights',),epais=.011,lisse=2)); O.append(bande(A,'jonc',a+d*l*(k1-.02),d,.013,X.or_,e+.005,g,groupes=('helper-tights',),epais=.007,lisse=2))
    O.append(peau(A,'lanieres',lambda C,D:C[:,2]>.5,X.lanieres,.030,1,.008,[((0,0,.765),(0,0,1)),((0,0,zc+.01),(0,0,-1))],forme=jupe_(zc,.018,.08,11),groupes=('helper-skirt',))); O+=ceinturon(A,X,zc,.050,.070)
    fo=_joint('fourreau',[boite('f',-.038,.038,-.016,.016,-.50,.02,X.cuirn,.012),boite('f2',-.043,.043,-.020,.020,-.02,.03,X.or_,.004),boite('f3',-.034,.034,-.020,.020,-.52,-.45,X.or_,.008)]); fo.data.transform(M.Translation((-.225,.02,zc-.03))@M.Rotation(-.08,4,'Y')@M.Rotation(-.30,4,'X')@M.Rotation(pi/2,4,'Z')); O.append(lie(fo,arm,'pelvis'))
    # jambières de bronze à arête, bottines
    yt=(B['calf_l'][0][1]+B['foot_l'][0][1])/2; O+=bottes_(A,X,.20,X.cuirn); O.append(peau(A,'jambieres',lambda C,D:pied_(C,D)&(C[:,2]<.62)&(C[:,2]>.08)&(C[:,1]<yt+.028),X.bronze,lambda Q:.018+.012*st(Q[:,2],.40,.50),1,.009,[((0,0,.120),(0,.25,1)),((0,0,.535),(0,0,-1))],lisse=1,groupes=('body',))); O+=[bande(A,'filet-jambiere',(0,0,z),(0,.1,1),.020,X.or_,.031,lambda C,D:pied_(C,D)&(C[:,1]<yt+.034),groupes=('body',),epais=.007) for z in(.528,.330,.140)]
    O+=brassards(A,X,.36,.94,X.bronze,.012,X.or_); O+=casque_crete(A,X,X.bronze,X.or_,X.crin,crete=.105,queue=.15); O+=barbe_(A,X,300,.024); O+=visage(A,X); A['outils']={'epee':epee_(X,.54,.074),'pavois':pavois_(X)}; A['O']=O; return A
PAV=(-.86,.36,.325,.46)      # sous la poignée, au-dessus, demi-largeur, rayon du cintre
def pavois_(X):
    """le grand bouclier : X vers le haut, Z vers l'ennemi, 0 à la poignée ; planches cintrées, cuir peint, cadre doré, trident en relief"""
    b,h,w,r=PAV; f=lambda u,y,d=0.:((r+d)*math.sin(u*w/r),(r+d)*cos(u*w/r)-r); bord=lambda u,s:(b+.045*abs(u)**3.5) if s<0 else (h+.055*(1-u*u)-.045*abs(u)**3.5); n,m=15,21; U=np.linspace(-1,1,m)
    def G(d,k=1.): return [[(bord(u*k,-1)*(1-t)*k+bord(u*k,1)*t*k+(1-k)*(b+h)/2,*f(u*k,0,d)) for u in U] for t in np.linspace(0,1,n)]
    O=[grille('face',G(.012),X.peint,False)]; dos=grille('dos',[l[::-1] for l in G(-.012)],X.bois,False); O.append(dos)
    P=[G(0)[0][j] for j in range(m)]+[G(0)[i][-1] for i in range(1,n)]+[G(0)[-1][j] for j in range(m-2,-1,-1)]+[G(0)[i][0] for i in range(n-2,0,-1)]; O.append(tube('cadre',P,.0215,X.or_,ferme=True,res=3)); g=G(.014,.86); Q=[g[0][j] for j in range(m)]+[g[i][-1] for i in range(1,n)]+[g[-1][j] for j in range(m-2,-1,-1)]+[g[i][0] for i in range(n-2,0,-1)]; O.append(tube('filet',Q,.0075,X.or_,ferme=True,res=2))
    for i in range(0,len(P),4): p=np.array(P[i]); O.append(boule_('clou',(p[0],p[1],p[2]+.018),.0125,X.bronze,(1,1,.8),1))
    s=lambda x,y,d=.026:(x,y,(r+d)*cos(y/r)-r); T_=lambda pts,rr:O.append(tube('trident',[s(*p) for p in pts],rr,X.or_,res=3)); c=(b+h)/2
    T_([(c-.42,0),(c-.2,0),(c,0),(c+.20,0),(c+.40,0)],lambda u:.0175); T_([(c+.34,-.150),(c+.20,-.145),(c+.10,-.105),(c+.06,-.045),(c+.055,0),(c+.06,.045),(c+.10,.105),(c+.20,.145),(c+.34,.150)],.0155)
    for y,x in((0,c+.40),(-.150,c+.34),(.150,c+.34)): O.append(objet('pointe',[s(x-.02,y-.034),s(x+.075,y),s(x-.02,y+.034),s(x-.005,y,.050)],[(0,3,2),(0,1,3),(3,1,2)],X.or_,False))
    O.append(revolution('noeud',[(.040,0),(.038,.014),(.020,.026),(.001,.030)],X.or_,18)); O[-1].data.transform(M.Translation(s(c-.20,0,.012)))
    # derrière : deux traverses, la poignée, la sangle
    for x in(c-.30,c+.24): O.append(tube('traverse',[(x,(r-.022)*math.sin(a),(r-.022)*cos(a)-r) for a in np.linspace(-w/r*.92,w/r*.92,9)],.016,X.cuirn,res=2))
    O.append(tube('poignee',[(-.085,0,-.020),(-.070,0,-.058),(.070,0,-.058),(.085,0,-.020)],.014,X.cuirn,res=2)); return _joint('pavois',O)
# ---- le frondeur : tunique d'une épaule, bandeau, fronde
def frondeur(X):
    matieres_deux(X); A=anatomie(.66,.36,.85); grossir(A,'head',1.12); [grossir(A,'hand_'+c,1.20) for c in 'lr']; squelette(A); arm=A['arm']; B=A['B']; O=[]; zc=1.045
    O.append(peau(A,'peau',lambda C,D:C[:,2]>-1,X.chair)); T0=lambda C,D:(tors_(D)>.45)&(C[:,2]>.98)
    # la tunique, nouée sur l'épaule gauche : l'autre épaule reste nue
    bi=((-.055,0,1.395),(.66,0,-.75)); O.append(peau(A,'tunique',T0,X.bleu,lambda Q:.012+.012*st(1.16-Q[:,2],0,.14)+plis(Q,16,.014,(1,1,.45)),1,.008,[bi,((.168,0,1.36),(-1,0,.10),lambda q:q.z>1.24),((-.176,0,1.30),(1,0,.02),lambda q:q.z>1.26)],groupes=('helper-tights',))); n=np.array(bi[1])/np.linalg.norm(bi[1]); O.append(bande(A,'galon',np.array(bi[0])+n*.012,n,.024,X.or_,.026,lambda C,D:(tors_(D)>.45)&(C[:,2]>1.18)&(C[:,0]<.16),epais=.007)); O.append(lie(boule_('noeud',(.098,-.050,1.468),.030,X.bleu,(1.2,1,.8)),arm,'spine_03')); O.append(lie(boule_('fibule',(.095,-.078,1.462),.018,X.or_,(1,.6,1)),arm,'spine_03'))
    for z0,z1,mt,d in((.690,zc+.02,X.bleu,.018),(.668,.698,X.or_,.021)): O.append(peau(A,'jupe',lambda C,D:C[:,2]>.5,mt,d,1,.007,[((0,0,z0),(0,0,1)),((0,0,z1),(0,0,-1))],lisse=4,forme=jupe_(zc,.060,.13,8),groupes=('helper-skirt',)))
    O+=ceinturon(A,X,zc,.032,.050,X.cuir,False); O.append(lie(maille(tube('boucle',[(x,_devant(O[-1],zc)-.006,zc-.012+z) for x,z in((-.030,-.026),(.030,-.026),(.030,.026),(-.030,.026))],.0080,X.or_,ferme=True,res=3)),arm,'pelvis'))
    # la besace aux pierres, en bandoulière
    O.append(bande(A,'bandouliere',(0,0,1.318),(.857,0,.514),.040,X.cuir,.030,lambda C,D:(tors_(D)+D['upperarm_l']+D['upperarm_r']>.40)&(C[:,2]>.98)&(np.abs(C[:,0])<.21),epais=.008))
    X.pierre_=m_uni('caillou',(.36,.335,.30),.8,0,.35,9); sac=[boule_('sac',(0,0,0),.098,X.cuir,(.62,1.05,1.0),3),boule_('rabat',(.010,.012,.030),.101,X.cuirn,(.62,.92,.66),3),boule_('bouton',(.070,0,-.030),.016,X.or_)]+[boule_('caillou',(x,y,.080+z),.030,X.pierre_,(1.1,.9,.8),1) for x,y,z in((-.01,-.05,0),(.018,-.072,-.012),(-.02,-.085,-.014))]
    o=_joint('besace',sac); o.data.transform(M.Translation((.235,.005,zc-.125))@M.Rotation(rad(-6),4,'Y')); O.append(lie(o,arm,'pelvis'))
    # poignets bandés, sandales lacées jusqu'au genou
    O+=brassards(A,X,.62,.96,X.cuirn,.009); O+=[bande(A,'lacet',*(lambda p,e,l:(p,e+np.array([0,.0,s*.35]),.014))(*avantbras(A,c,.79,.79)),X.corde,.014,bras_av(c),groupes=('body',),epais=.005) for c in 'lr' for s in(1,-1)]
    O.append(bande(A,'semelle',(0,0,.008),(0,0,1),.036,X.semelle,.014,lambda C,D:C[:,2]<.10,groupes=('body',),epais=.0,forme=sol_)); O+=[bande(A,'bride',(0,y,z),nn,.024,X.cuir,.007,lambda C,D:C[:,2]<.16,groupes=('body',),epais=.006) for y,z,nn in((-.075,.070,(0,.75,.66)),(-.130,.050,(0,.80,.60)),(-.035,.095,(0,.5,.86)))]
    O+=[bande(A,'lacet',(0,-.01,z),(0,s*.42,1),.018,X.cuir,.0065,lambda C,D:pied_(C,D)&(C[:,2]>.10),groupes=('body',),epais=.006) for z in(.185,.275,.365) for s in(1,-1)]; O.append(bande(A,'jarretiere',(0,0,.425),(0,0,1),.026,X.cuirn,.008,lambda C,D:pied_(C,D)&(C[:,2]>.30),groupes=('body',),epais=.006))
    O+=tignasse(A,X,560,.066); q=mesures_tete(A); Rx,Ry=q['x']+.026,q['ry']+.028; cs=[revolution('bandeau',[(.96,-.022),(1.03,-.019),(1.05,.0),(1.03,.019),(.96,.022)],X.bleu,44,(Rx,Ry))]; cs[0].data.transform(M.Rotation(rad(7),4,'X'))
    for s in(-1,1): cs.append(grille('pan',[[(s*.012+s*.075*k+e*.018*(1+.4*k),Ry+.010+.055*k-.02*k*k,-.012-.17*k-.02*e*s*k) for e in(-1,-.3,.4,1)] for k in np.linspace(0,1,7)],X.bleu,False)); cs[-1].modifiers.new('e','SOLIDIFY').thickness=.006; cs[-1]=maille(cs[-1])
    cs.append(boule_('noeud',(0,Ry+.012,-.014),.022,X.bleu,(1.2,.8,.9))); o=_joint('bandeau',cs); o.data.transform(M.Translation((0,q['cy'],q['yeux']+.062))); O.append(lie(o,arm,'head')); O+=visage(A,X); A['outils']=fronde_(X); A['O']=O; return A
def fronde_(X):
    """deux brins qu'on tend du poing à la poche, la poche de cuir, la pierre"""
    brin=lambda n:_joint(n,[tube('b',[(0,0,0),(0,0,.5),(0,0,1)],.0085,X.corde,res=2)]); g=[[(.062*u*(1-.25*v*v),.046*v,-.030*(1-u*u)*(1-.35*v*v)) for v in np.linspace(-1,1,7)] for u in np.linspace(-1,1,9)]; p=grille('poche',g,X.cuirn,False); m=p.modifiers.new('e','SOLIDIFY'); m.thickness=.008; m.offset=-1; return {'brin1':brin('brin1'),'brin2':brin('brin2'),'poche':_joint('poche',[maille(p)]),'pierre':_joint('pierre',[boule_('pierre',(0,0,0),.040,X.pierre_,(1.12,.92,.88),2)])}
# ---- le sapeur : colosse barbu, tablier de cuir, calotte de bronze, grande pioche
def sapeur(X):
    matieres_deux(X); X.cheveux=poil_('noir',(.030,.016,.010)); A=anatomie(.95,.80,.62); grossir(A,'head',1.10); [grossir(A,'hand_'+c,1.20) for c in 'lr']; squelette(A); arm=A['arm']; B=A['B']; O=[]; zc=1.045; T0=lambda C,D:(tors_(D)>.45)&(C[:,2]>.98)
    O.append(peau(A,'peau',lambda C,D:(D['head']+D['neck_01']>.4)|(bras_(D)+mains_(D)>.30),X.chair)); O+=manches_(A,X.bleu,.66,.024,X.or_,1.55)
    O.append(peau(A,'tunique',T0,X.bleu,lambda Q:.018+.012*st(1.16-Q[:,2],0,.14)+plis(Q,14,.014,(1,1,.45)),1,.008,[((k*.215,0,1.36),(-k,0,.10)) for k in(1,-1)]+[((0,0,1.550),(0,-.38,-1))],groupes=('helper-tights',)))
    for z0,z1,mt,d in((.715,zc+.02,X.bleu,.022),(.692,.722,X.or_,.025)): O.append(peau(A,'jupe',lambda C,D:C[:,2]>.5,mt,d,1,.007,[((0,0,z0),(0,0,1)),((0,0,z1),(0,0,-1))],forme=jupe_(zc,.040,.10,8),groupes=('helper-skirt',)))
    # le tablier de cuir : bavette rivetée, grand pan jusqu'aux genoux, bretelles croisées dans le dos
    O.append(peau(A,'bavette',lambda C,D:T0(C,D)&(C[:,1]<.02),X.cuir,.036,1,.012,[((k*(.150),0,1.2),(-k,0,-.18)) for k in(1,-1)]+[((0,0,1.385),(0,0,-1))],lisse=2,groupes=('helper-tights',))); bv=arbre(O[-1])
    O.append(lie(maille(tube('surpiqure',sur(bv,[(-.155,0,1.06),(-.140,0,1.20),(-.118,0,1.362),(0,0,1.368),(.118,0,1.362),(.140,0,1.20),(.155,0,1.06)],.004),.0075,X.cuirn,res=2)),arm,'spine_02'))
    pan=lambda z0,z1,mt,d:peau(A,'tablier',lambda C,D:(C[:,2]>.30)&(C[:,1]<-.012),mt,d,1,.012,[((0,0,z0),(0,0,1)),((0,0,z1),(0,0,-1))]+[((k*.138,0,.8),(-k,0,-.06)) for k in(1,-1)],forme=jupe_(zc,.040,.10,8),groupes=('helper-skirt',)); O+=[pan(.555,zc+.02,X.cuir,.046),pan(.540,.568,X.cuirn,.050)]
    for s in(1,-1):   # le dos croisé, puis le devant ; les deux se rejoignent au sommet de l'épaule
        n=np.array([s*.86,0,.51]); n/=np.linalg.norm(n); O.append(peau(A,'bretelle',T0,X.cuirn,.040,1,.010,[(P3(0,0,1.300)-n*.022,n),(P3(0,0,1.300)+n*.022,-n),((0,.004,0),(0,1,0))],lisse=1,groupes=('helper-tights',)))
        n=np.array([1,0,.10*s]); n/=np.linalg.norm(n); O.append(peau(A,'bretelle-devant',T0,X.cuirn,.042,1,.010,[(P3(s*.105,0,1.42)-n*.022,n),(P3(s*.105,0,1.42)+n*.022,-n),((0,.004,0),(0,-1,0)),((0,0,1.335),(0,0,1))],lisse=1,groupes=('helper-tights',)))
    for x,z in((-.108,1.350),(.108,1.350)): O.append(lie(boule_('rivet',tuple(np.array(sur(bv,[(x,0,z)],.010)[0])),.019,X.or_,(1,.6,1)),arm,'spine_03'))
    O+=ceinturon(A,X,zc,.060,.072)
    # à la ceinture : un rouleau de corde, un marteau, une bourse
    co=_joint('corde',[tube('tour',[(.012*math.sin(3*a+i),(.092+.006*i)*cos(a),(.100+.006*i)*math.sin(a)) for a in np.linspace(0,2*pi,25)[:-1]],.0145,X.corde,ferme=True,res=2) for i in(-1,0,1,2)]+[tube('lien',[(.030*cos(a),.012,.105+.030*math.sin(a)) for a in np.linspace(0,2*pi,9)[:-1]],.012,X.cuirn,ferme=True,res=2)]); co.data.transform(M.Translation((-.262,.03,zc-.150))@M.Rotation(rad(5),4,'Y')); O.append(lie(co,arm,'pelvis'))
    ma=_joint('marteau',[tube('m',[(0,0,-.26),(0,0,0),(0,0,.03)],.0150,X.bois,res=3),boite('masse',-.030,.030,-.070,.076,-.005,.062,X.fer,.010)]); ma.data.transform(M.Translation((.252,.045,zc-.020))@M.Rotation(rad(-8),4,'X')); O.append(lie(ma,arm,'pelvis')); O.append(lie(boule_('bourse',(.205,-.120,zc-.090),.052,X.cuirn,(.9,.75,1.1)),arm,'pelvis'))
    # braies sombres, grosses bottes, gants et brassards
    O.append(peau(A,'braies',lambda C,D:(jambe_(D)+D['pelvis']>.5)&(C[:,2]<.90)&(C[:,2]>.24),X.braies,lambda Q:.012+.030*st(Q[:,2],.40,.50)*(1-st(Q[:,2],.62,.92))+plis(Q,13,.016,(1,1,.55),3.),1,0,[((0,0,.34),(0,0,1))],groupes=('helper-tights',))); O+=bottes_(A,X,.375,X.cuirn,X.cuir)
    O.append(peau(A,'gants',lambda C,D:mains_(D)>.30,X.gant,.0060,1)); O+=brassards(A,X,.30,.98,X.cuir,.014,X.bronze)
    O+=casque_nu(A,X,X.bronze,X.or_); z_=(lambda q:lambda C:(C[:,2]>q['yeux']-.105)&(C[:,2]<q['yeux']+.034)&(C[:,1]>q['cy']-.020))(mesures_tete(A)); p,n=crane(A,300,z_,2); O.append(meches(A,'cheveux',p-n*.004,n*.4+np.array([0,.20,-.9]),X.cheveux,.074,.0098,gravite=.5)); O+=barbe_(A,X,820,.070); O+=visage(A,X); A['outils']={'pic':pic_(X)}; A['O']=O; return A
def pic_(X,l=1.02):
    """la grande pioche : 0 au bout du manche, Z vers le fer, la pointe vers +X, le tranchant derrière"""
    F=tube('fer',[(.330,0,l-.165),(.225,0,l-.090),(.110,0,l-.052),(0,0,l-.040),(-.090,0,l-.050),(-.170,0,l-.078)],lambda u:.0330*(1-.88*max(0,.55-u)/.55*1.0)*(1-.35*max(0,u-.6)/.4),X.fer,res=3)
    T_=objet('tranchant',[(x,s*w,z+e) for x,z,w,e in((-.150,l-.070,.030,.024),(-.235,l-.118,.070,.010),(-.245,l-.126,.074,-.002),(-.150,l-.070,.030,-.024)) for s in(-1,1)],[(0,1,3,2),(2,3,5,4),(4,5,7,6),(6,7,1,0),(0,2,4,6),(1,7,5,3)],X.lame,False)
    return _joint('pic',[tube('manche',[(.012*math.sin(z*5),0,z) for z in np.linspace(-.03,l+.030,12)],lambda u:.0205*(1.10-.25*u+.30*max(0,u-.9)),X.bois,res=3),F,T_,boite('oeil',-.045,.045,-.038,.038,l-.085,l+.004,X.fer,.010)]+[tube('ligature',[(.0265*cos(a),.0265*math.sin(a),l-.150+.050*a/(2*pi*5)) for a in np.linspace(0,2*pi*5,60)],.0062,X.corde,res=1)]+[tube('grip',[(.012*math.sin(z*5),0,z) for z in np.linspace(.02,.34,9)],lambda u:.0225+.002*math.sin(u*50),X.cuirn,res=3)])
from triton import triton; from pretresse import pretresse
