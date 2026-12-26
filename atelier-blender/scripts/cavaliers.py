# cavaliers.py : les trois cavaliers et leur monture. Le cavalier est un corps comme les autres ; la selle le porte (mouvements3.py).
from harnais import *; from tenues import _joint
def os_cape(A,x=0.,haut=1.44,l=.30,n=3):
    """trois os derrière les épaules : la cape flotte"""
    p='spine_03'
    for i in range(n): A['B'][f'cape{i+1}']=[np.array([x,.16+.02*i,haut-l*i]),np.array([x,.18+.02*i,haut-l*(i+1)]),p]; p=f'cape{i+1}'
def grande_cape(A,X,mat,haut=1.475,bas=.70,l0=.175,l1=.36,ourlet=None,l=.30):
    """une cape longue accrochée aux deux épaules, à plis profonds, menée par les os cape1..3"""
    n,m=20,25; g=[]
    for i in range(n+1):
        s=i/n; w=l0+(l1-l0)*s**.8; z=haut-(haut-bas)*s; g.append([(u*w,.085+.115*s**.45-.125*(abs(u)**2.4)*(1-.75*s)+.030*(.15+s)*math.sin(u*11+s*1.6)+.012*s*math.sin(u*23),z-.035*(1-s)*abs(u)**2-.014*s*math.cos(u*11)) for u in np.linspace(-1,1,m)])
    def po(q):
        k=(1.44-q[2])/l; w={'spine_03':float(1-st(k,.05,.55))}; r=1-w['spine_03']; a=float(st(k,.75,1.25)); b=float(st(k,1.7,2.2)); w['cape1']=r*(1-a); w['cape2']=r*a*(1-b); w['cape3']=r*a*b; return w
    O=[drape(A,'cape',g,mat,po,.009)]; O[0].modifiers['os'].use_deform_preserve_volume=False
    if ourlet: borde(O[0],n+1,m,[ourlet],lambda i,j:int(i>=n-1 or j<1 or j>=m-2))
    return O
def casque_crete(A,X,metal,bord,crin,joues=True,nasal=False,visiere=False,crete=.10,queue=.18):
    """timbre, bandeau, couvre-nuque, joues, et une crête de crins d'avant en arrière"""
    q=mesures_tete(A); Rx,Ry,cy=q['x']+.021,q['ry']+.022,q['cy']; zr=q['yeux']+.032; h=q['zt']-zr+.030; T0=M.Translation((0,cy,zr)); pr=[(1.05,-.014),(1.07,.0),(1.05,.020),(1.005,.024),(1.0,.036),(.985,h*.35),(.90,h*.62),(.70,h*.84),(.38,h*.97),(.12,h*1.03),(.001,h*1.05)]
    cs=[revolution('timbre',pr[4:],metal,44,(Rx,Ry)),revolution('bandeau',pr[:5],bord,44,(Rx,Ry))]; ang=np.linspace(.62,2*pi-.62,40)   # depuis l'avant
    nuq=[[(Rx*f*math.sin(a)*1.0,-Ry*f*cos(a),z-.030*max(0,-cos(a))*(1 if z<-.02 else 0)) for a in ang] for f,z in((1.03,-.006),(1.05,-.045),(1.10,-.095),(1.22,-.135))]; o=grille('couvre-nuque',nuq,metal,False); md=o.modifiers.new('e','SOLIDIFY'); md.thickness=.010; cs.append(maille(o)); cs.append(tube('jonc',[tuple(p) for p in nuq[-1]],.0075,bord,res=2))
    if joues:
        for s in(-1,1): o=objet('joue',[(s*Rx*x,-Ry*y,z) for x,y,z in((1.05,.30,-.004),(.88,.66,-.004),(.80,.80,-.050),(.74,.86,-.100),(.80,.72,-.140),(.98,.42,-.120),(1.07,.20,-.070))],[tuple(range(7))],metal,False); md=o.modifiers.new('e','SOLIDIFY'); md.thickness=.012; md.offset=0; cs.append(maille(o)); cs.append(tube('jonc',[(s*Rx*x*1.02,-Ry*y*1.02,z) for x,y,z in((.88,.66,-.004),(.80,.80,-.050),(.74,.86,-.100),(.80,.72,-.140),(.98,.42,-.120))],.0055,bord,res=2))
    cr=lambda b,d:P3(0,-(Ry+d)*cos(b),.024+(h*1.03-.016+d)*math.sin(b)); cs.append(tube('porte-cimier',[tuple(cr(b,.012)) for b in np.linspace(.30*pi/2,1.80*pi/2,16)],.0130,bord,res=2)); cq=_joint('casque',cs); cq.data.transform(T0); O=[lie(cq,A['arm'],'head')]
    ra=[];di=[]; R=random.Random(9)
    for i in range(980): b=R.uniform(.30,2.0)*pi/2; w=T0@V(cr(b,.016)+P3(R.gauss(0,.010),0,0)); ra.append(tuple(w)); di.append((R.gauss(0,.08),-cos(b)*.85+.30+R.gauss(0,.05),math.sin(b)*1.0+R.gauss(0,.04)))
    O.append(meches(A,'cimier',ra,di,crin,crete,.0080,gravite=.12)); O.append(meches(A,'queue',[tuple(T0@V((R.gauss(0,.014),Ry+.020,.03-.02*R.random()))) for _ in range(180)],[(R.gauss(0,.10),.50,-.7) for _ in range(180)],crin,queue,.0085,gravite=.32)); return O
def armet(A,X,crin):
    """le heaume fermé d'un chevalier : timbre, visière pointue, fente du regard, trous d'aération, gorgerin, grand panache"""
    q=mesures_tete(A); Rx,Ry,cy=q['x']+.026,q['ry']+.028,q['cy']; zr=q['yeux']; h=q['zt']-zr+.036; T0=M.Translation((0,cy,zr)); n=56; prof=[(-.175,1.06),(-.150,.99),(-.120,.97),(-.080,1.0),(-.040,1.02),(0,1.03),(.040,1.02),(h*.45,.985),(h*.68,.88),(h*.85,.68),(h*.96,.40),(h*1.02,.14),(h*1.03,.003)]
    def pt(z,r,a,d=0.): f=max(0,-math.sin(a)); return P3((Rx*r+d)*cos(a),(Ry*r+d)*math.sin(a),z)
    cs=[grille('coque',[[pt(z,r,2*pi*j/n) for j in range(n)] for z,r in prof],X.acier)]; noir=m_uni('fente',(.004,.004,.005),.9)
    vis=[]   # la visière : un soc qui avance en pointe, de la joue gauche à la joue droite
    for z,av,d in((.052,.0,.010),(.022,.030,.012),(.010,.042,.012),(-.030,.108,.012),(-.070,.078,.012),(-.110,.030,.010),(-.128,.010,.008)):
        l=[]
        for a in np.linspace(-pi/2-1.62,-pi/2+1.62,33): b=(a+pi/2)/1.62; p=pt(z*(1-.5*abs(b)**3),1.02,a,d); p[1]-=av*(1-abs(b)**1.1)**1.25; l.append(p)
        vis.append(l)
    o=grille('visiere',vis,X.lame,False); md=o.modifiers.new('e','SOLIDIFY'); md.thickness=.008; cs.append(maille(o))
    for s in(-1,1):   # la fente et les trous
        P=[np.array(vis[2][16+s*j])*.5+np.array(vis[1][16+s*j])*.5 for j in range(1,11)]; cs.append(objet('fente',[tuple(p+P3(p[0]*.09,-.0125+.0045*(dz<0)*-1,dz)) for p in P for dz in(-.0105,.0105)],[(2*i,2*i+1,2*i+3,2*i+2)[::s] for i in range(len(P)-1)],noir,False))
        for i in range(3):
            for j in range(3): p=np.array(vis[4][16+s*(3+2*i)])*(1-j*.33)+np.array(vis[5][16+s*(3+2*i)])*j*.33; cs.append(boule_('trou',tuple(p+P3(p[0]*.07,-.0095,0)),.0078,noir,(1,.6,1),1))
        cs.append(revolution('pivot',[(.001,.016),(.020,.012),(.024,0)],X.or_,14)); cs[-1].data.transform(M.Translation((s*(Rx*1.03+.012),-.004,.028))@M.Rotation(s*pi/2,4,'Y'))
    cs.append(tube('filet-visiere',[tuple(p+P3(0,-.004,.002)) for p in map(np.array,vis[0])],.0065,X.or_,res=2)); cs.append(tube('arete',[(0,-(Ry*1.02+.004)*cos(b),.030+(h*1.0-.024)*math.sin(b)) for b in np.linspace(.20,2.7,18)],.0085,X.acier,res=2))
    for z,r,e in((-.160,1.055,.0095),(-.190,1.16,.0095),(-.220,1.30,.010)): cs.append(grille('gorgerin',[[pt(z+dz-.012*max(0,-math.sin(a)),r+dr,a) for a in np.linspace(0,2*pi,n,endpoint=False)] for dz,dr in((.030,-.06),(.004,.03),(-.006,.03),(-.004,-.02))],X.acier))
    cs.append(revolution('douille',[(.013,0),(.017,.02),(.012,.055)],X.or_,12)); cs[-1].data.transform(M.Translation((0,Ry*.42,h*.92))@M.Rotation(-.45,4,'X')); cq=_joint('armet',cs); cq.data.transform(T0); O=[lie(cq,A['arm'],'head')]; R=random.Random(4); o=np.array(T0@V((0,Ry*.55,h*.92+.045)))
    ra=[tuple(o+P3(R.gauss(0,.010),R.gauss(0,.010),R.gauss(0,.006))) for _ in range(420)]; di=[(R.gauss(0,.17),.62+R.gauss(0,.20),1.05) for _ in range(420)]; O.append(meches(A,'panache',ra,di,crin,.36,.0120,gravite=1.05)); return O
bras_av=lambda c:(lambda C,D:D['lowerarm_'+c]+D['hand_'+c]>.5)
def plaques_bras(A,X,bord=True):
    """spallières à trois lames, canons, cubitières, gantelets"""
    O=[]; B=A['B']
    for c,s in(('l',1),('r',-1)):
        a,b=np.array(B['upperarm_'+c][0]),np.array(B['upperarm_'+c][1]); d=(b-a)/np.linalg.norm(b-a); l=np.linalg.norm(b-a); g=(lambda c:lambda C,D:D['upperarm_'+c]+D['clavicle_'+c]>.35)(c)
        for i,(k0,k1,e) in enumerate(((-.16,.22,.058),(.14,.36,.050),(.28,.50,.043))): O.append(bande(A,'spalliere',a+d*l*(k0+k1)/2,d,l*(k1-k0),X.acier,e,g,groupes=('helper-tights',),epais=.010,lisse=2)); O.append(bande(A,'filet-spalliere',a+d*l*(k1-.02),d,.014,X.or_,e+.005,g,groupes=('helper-tights',),epais=.006,lisse=2)) if bord and i!=1 else 0
        O.append(bande(A,'canon-bras',a+d*l*.66,d,l*.42,X.acier,.030,(lambda c:lambda C,D:D['upperarm_'+c]+D['lowerarm_'+c]>.6)(c),groupes=('helper-tights',),epais=.008)); O.append(lie(boule_('cubitiere',tuple(b+P3(0,.014,0)),.068,X.lame,(1.05,1.0,1.05)),A['arm'],'lowerarm_'+c)); O.append(lie(boule_('rosace',tuple(b+P3(s*.052,.018,.030)),.024,X.or_,(1,1,1),1),A['arm'],'lowerarm_'+c))
        p,dd,ll=avantbras(A,c,.12,.80); O.append(bande(A,'canon',p,dd,ll,X.acier,.022,bras_av(c),groupes=('body',),epais=.008)); p,dd,ll=avantbras(A,c,.72,1.02); O.append(bande(A,'manchette',p,dd,ll,X.lame,.030,bras_av(c),groupes=('body',),epais=.008)); O.append(bande(A,'filet',p-dd*ll*.46,dd,.014,X.or_,.036,bras_av(c),groupes=('body',),epais=.005))
    O.append(peau(A,'gantelets',lambda C,D:mains_(D)>.30,X.acier,.0065,1)); return O
def plaques_jambes(A,X):
    """cuissots, genouillères, grèves, solerets"""
    O=[]; B=A['B']
    for c,s in(('l',1),('r',-1)):
        h,k,f=(np.array(B[n+c][0]) for n in('thigh_','calf_','foot_')); d=(k-h)/np.linalg.norm(k-h); l=np.linalg.norm(k-h); q=(lambda c:lambda C,D:D['thigh_'+c]+D['calf_'+c]>.5)(c); O.append(bande(A,'cuissot',h+d*l*.66,d,l*.52,X.acier,.020,q,groupes=('helper-tights',),epais=.008,lisse=1)); O.append(bande(A,'filet-cuissot',h+d*l*.42,d,.016,X.or_,.026,q,groupes=('helper-tights',),epais=.005))
        O.append(lie(boule_('genouillere',tuple(k+P3(0,-.030,.004)),.076,X.lame,(.96,.92,1.05)),A['arm'],'calf_'+c)); O.append(lie(boule_('rosace',tuple(k+P3(s*.066,-.018,.004)),.030,X.or_,(.5,1,1),1),A['arm'],'calf_'+c)); d2=(f-k)/np.linalg.norm(f-k); l2=np.linalg.norm(f-k); q=(lambda c:lambda C,D:D['calf_'+c]+D['foot_'+c]>.5)(c); O.append(bande(A,'greve',k+d2*l2*.55,d2,l2*.80,X.acier,.016,q,groupes=('helper-tights',),epais=.008,lisse=1)); O.append(bande(A,'filet-greve',k+d2*l2*.93,d2,.016,X.or_,.024,q,groupes=('helper-tights',),epais=.005))
    O.append(peau(A,'solerets',lambda C,D:(D['foot_l']+D['foot_r']+D['ball_l']+D['ball_r']>.5)&(C[:,2]<.14),X.acier,.014,1,.0,forme=sol_,groupes=('helper-tights',)))
    for y,z,n in((-.055,.080,(0,.72,.69)),(-.100,.062,(0,.80,.60)),(-.140,.050,(0,.85,.52))): O.append(bande(A,'lame-pied',(0,y,z),n,.010,X.lame,.019,lambda C,D:C[:,2]<.16,groupes=('helper-tights',),epais=.005))
    O.append(bande(A,'semelle',(0,0,.008),(0,0,1),.034,X.semelle,.018,lambda C,D:C[:,2]<.10,epais=.0,forme=sol_)); return O
def rosace(A,X,z,yb,os_='pelvis',r=1.):
    o=_joint('plaque',[revolution('p',[(.046*r,0),(.048*r,.010),(.036*r,.016),(.026*r,.014),(.001,.020)],X.or_,20)]); o.data.transform(M.Translation((0,yb,z))@M.Rotation(pi/2,4,'X')); return lie(o,A['arm'],os_)
# ---- le cavalier lourd : armure de plates, destrier noir en housse bleue brodée du trident, chanfrein d'acier
def cavalier(X):
    matieres_monture(X); A=anatomie(.86,.50,.78); grossir(A,'head',1.06); [grossir(A,'hand_'+c,1.16) for c in 'lr']; squelette(A); O=[]; zc=1.045
    O.append(peau(A,'mailles',lambda C,D:(tors_(D)+bras_(D)+jambe_(D)>.55)&(C[:,2]>.20),X.mailles,.010,1,.0,[((0,0,1.53),(0,-.35,-1))],groupes=('helper-tights',)))
    O.append(peau(A,'plastron',lambda C,D:(tors_(D)>.45)&(C[:,2]>1.06),X.acier,lambda Q:.030+.022*st(-Q[:,1],.02,.12)*np.exp(-((Q[:,2]-1.28)/.12)**2),1,.010,[((k*.172,0,1.36),(-k,0,.12)) for k in(1,-1)]+[((0,0,1.480),(0,-.42,-1)),((0,0,1.075),(0,0,1))],lisse=7,groupes=('helper-tights',)))
    O.append(bande(A,'filet-col',(0,-.02,1.458),(0,-.42,-1),.022,X.or_,.045,lambda C,D:(tors_(D)>.4)&(C[:,2]>1.36)&(np.abs(C[:,0])<.18),epais=.007,lisse=5)); O.append(bande(A,'filet-taille',(0,0,1.085),(0,0,1),.018,X.or_,.040,lambda C,D:(tors_(D)>.5)&(C[:,2]>.95)&(C[:,2]<1.25)&(np.abs(C[:,0])<.24),epais=.007,lisse=5))
    bv=arbre(O[1]); F=lambda pts,r:O.append(lie(maille(tube('trident',sur(bv,[(x,0,z) for x,z in pts],.012),r,X.or_,res=2)),A['arm'],'spine_02')); F([(0,1.14),(0,1.21),(0,1.30),(0,1.375)],.0100); F([(-.060,1.365),(-.058,1.305),(-.030,1.268),(0,1.26),(.030,1.268),(.058,1.305),(.060,1.365)],.0095); [F([(x,1.352),(x,1.382)],.0155) for x in(-.060,.060)]; F([(0,1.365),(0,1.395)],.0165)
    for i,(z0,z1,d) in enumerate(((1.000,1.085,.046),(.950,1.015,.054),(.900,.965,.062))): O.append(peau(A,'faude',lambda C,D:(C[:,2]>.5),X.acier,d-.014,1,.008,[((0,0,z0),(0,0,1)),((0,0,z1),(0,0,-1))],forme=jupe_(zc,.0,.10),groupes=('helper-skirt',)))
    O.append(peau(A,'pan',lambda C,D:C[:,2]>.5,X.bleu,.030,1,.007,[((0,0,.800),(0,0,1)),((0,0,.925),(0,0,-1))],forme=jupe_(zc,.030,.12,9),groupes=('helper-skirt',))); O.append(peau(A,'pan-galon',lambda C,D:C[:,2]>.5,X.galon,.033,1,.007,[((0,0,.782),(0,0,1)),((0,0,.806),(0,0,-1))],forme=jupe_(zc,.030,.12,9),groupes=('helper-skirt',)))
    O.append(bande(A,'ceinture',(0,0,zc-.01),(0,.10,1),.040,X.cuir,.062,lambda C,D:(C[:,2]>.85)&(C[:,2]<1.25)&(np.abs(C[:,0])<.25),epais=.010)); O.append(rosace(A,X,zc-.028,-.212)); O+=plaques_bras(A,X)+plaques_jambes(A,X)+armet(A,X,X.crin); A['outils']={'epee':epee_(X,.78,.070)}
    H=CH.cheval(X,'noir',dru=.8); H['O']+=caparacon(H,X,X.blason,X.galon,bas=.62)+trident(H,X,-.47,1.33,1.25,X.or_)+trident(H,X,.60,1.32,.85,X.or_)+barde(H,X,plumet=X.crin)+bridon(H,X)+selle(H,X,siege=X.feutre,dec=.036); return monte_(A,H,X,O)
def monte_(A,H,X,O):
    H['renes']=Renes(H,X.bride); A['monture']=H; A['O']=O+H['O']+[H['renes'].o,H['arm']]; return A
# ---- l'éclaireur : cuirasse de cuir, cape bleue au vent, capuchon baissé, bandeau, lance à flamme, cheval bai
def eclaireur(X):
    matieres_monture(X); A=anatomie(.62,.44,.82); grossir(A,'head',1.09); [grossir(A,'hand_'+c,1.16) for c in 'lr']; os_cape(A); squelette(A); arm,B=A['arm'],A['B']; O=[]; zc=1.045; q=mesures_tete(A); cy,yeux,zt=q['cy'],q['yeux'],q['zt']; ub={c:(np.array(B['upperarm_'+c][0]),np.array(B['upperarm_'+c][1])) for c in 'lr'}
    O.append(peau(A,'peau',lambda C,D:(D['head']+D['neck_01']>.4)|(bras_(D)+mains_(D)>.30),X.chair))
    O.append(peau(A,'tunique',lambda C,D:(tors_(D)+D['upperarm_l']+D['upperarm_r']>.55)&(C[:,2]>1.0),X.lin,lambda Q:.013+.020*st(np.abs(Q[:,0]),.20,.33)+plis(Q,16,.012,(1,1,.45)),1,.007,[(ub[c][0]*.30+ub[c][1]*.70,ub[c][0]-ub[c][1],(lambda s:lambda q:q.x*s>.17)(1 if c=='l' else -1)) for c in 'lr']+[((0,0,1.50),(0,-.35,-1))],groupes=('helper-tights',)))
    for c in 'lr': d=ub[c][1]-ub[c][0]; d/=np.linalg.norm(d); O.append(bande(A,'galon',ub[c][0]*.34+ub[c][1]*.66,d,.030,X.bleu,.039,(lambda c:lambda C,D:D['upperarm_'+c]>.5)(c),epais=.006))
    O.append(peau(A,'cuirasse',lambda C,D:(tors_(D)>.45)&(C[:,2]>.99),X.cuir,lambda Q:.030+.004*np.sin(Q[:,2]*70),1,.010,[((k*.168,0,1.36),(-k,0,.12)) for k in(1,-1)]+[((0,0,1.470),(0,-.42,-1))],lisse=2,groupes=('helper-tights',)))
    for z in(1.16,1.27): O.append(bande(A,'sanglon',(0,0,z),(0,0,1),.026,X.cuirn,.038,lambda C,D:(tors_(D)>.55)&(np.abs(C[:,0])<.22),epais=.008,lisse=2)); O.append(rosace(A,X,z,-.178 if z<1.2 else -.196,'spine_02',.42))
    O.append(peau(A,'lanieres',lambda C,D:C[:,2]>.5,X.lanieres,.026,1,.008,[((0,0,.800),(0,0,1)),((0,0,zc+.01),(0,0,-1))],forme=jupe_(zc,.018,.07,11),groupes=('helper-skirt',))); O.append(peau(A,'bas-tunique',lambda C,D:C[:,2]>.5,X.bleu,.010,1,.006,[((0,0,.745),(0,0,1)),((0,0,.95),(0,0,-1))],forme=jupe_(zc,.035,.08),groupes=('helper-skirt',)))
    O.append(bande(A,'ceinture',(0,0,zc),(0,.10,1),.060,X.cuirn,.046,lambda C,D:(C[:,2]>.85)&(C[:,2]<1.25)&(np.abs(C[:,0])<.25),epais=.012)); O.append(rosace(A,X,zc-.018,-.192)); O.append(lie(boule_('bourse',(-.185,-.070,zc-.09),.044,X.cuirn,(.9,.75,1.15)),arm,'pelvis'))
    O.append(peau(A,'braies',lambda C,D:(jambe_(D)+D['pelvis']>.5)&(C[:,2]<.88)&(C[:,2]>.24),X.braies,lambda Q:.010+.022*st(Q[:,2],.40,.50)*(1-st(Q[:,2],.60,.80))+plis(Q,13,.014,(1,1,.55),3.),1,0,[((0,0,.33),(0,0,1))],groupes=('helper-tights',)))
    O.append(peau(A,'bottes',lambda C,D:pied_(C,D)&(C[:,2]<.56),X.cuir,lambda Q:.013+.008*st(Q[:,2],.24,.40)+plis(Q,24,.006,(1,1,1.6)),1,.006,[((0,0,.445),(0,0,-1))],forme=sol_,groupes=('helper-tights',))); O.append(bande(A,'revers-botte',(0,0,.425),(0,0,1),.060,X.cuirn,.032,lambda C,D:pied_(C,D)&(C[:,2]<.64),epais=.014)); O.append(bande(A,'semelle',(0,0,.008),(0,0,1),.034,X.semelle,.021,lambda C,D:C[:,2]<.10,epais=.0,forme=sol_))
    for c in 'lr': g=bras_av(c); p,d,l=avantbras(A,c,.40,.94); O.append(bande(A,'brassard',p,d,l,X.cuirn,.011,g,groupes=('body',),epais=.006)); [O.append(bande(A,'filet',p+d*l*k,d,.014,X.or_,.0175,g,groupes=('body',),epais=.004)) for k in(-.46,0,.46)]
    O+=grande_cape(A,X,X.bleu,ourlet=X.galon); col=[]   # le capuchon rabattu autour du cou, l'agrafe
    for i in range(40): a=2*pi*i/40; f=max(0,-math.sin(a)); r=max(0,math.sin(a)); col.append((.122*cos(a)*(1+.04*math.sin(a*7)),-.004+.108*sin(a)-.024*f+.030*r,1.495-.080*f**1.6+.012*r+.010*math.sin(a*5+1)))
    for dz,rr,f in((0,.032,3),(-.032,.030,5)): O.append(lie(maille(tube('col',[(x*(1-dz*4.4),y*(1-dz*4.4),z+dz) for x,y,z in col],lambda u,rr=rr,f=f:rr*(1+.22*math.sin(u*2*pi*f)+.12*math.sin(u*2*pi*11)),X.bleu,ferme=True,res=3)),arm,'spine_03'))
    O.append(lie(boule_('agrafe',(0,-.172,1.392),.024,X.or_,(1,.6,1)),arm,'spine_03'))
    # le bonnet de cuir ceint d'un bandeau bleu noué, dont les pans volent
    x_,ry=q['x'],q['ry']; Rx,Ry=x_+.018,ry+.020; zr=yeux+.036; h=zt-zr+.024; T0=M.Translation((0,cy,zr)); cs=[revolution('bandeau',[(.98,-.022),(1.07,-.018),(1.09,.0),(1.07,.022),(.98,.026)],X.bleu,40,(Rx,Ry)),boule_('bijou',(0,-Ry*1.09,.002),.017,X.or_,(1,.5,1))]
    for s in(-1,1): cs.append(objet('pan',[(s*(.012+.030*t+u*.022),Ry*1.05+.20*t,-.005-.10*t**1.3+.012*math.sin(t*7+s)+u*.010) for t in np.linspace(0,1,8) for u in(-1,1)],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(7)],X.bleu,True))
    cq=_joint('coiffe',cs); cq.data.transform(T0); O.append(lie(cq,arm,'head')); z_=lambda C:((C[:,1]>cy-.030)&(C[:,2]>yeux-.090)&(C[:,2]<yeux+.055))|((C[:,1]>cy+.02)&(C[:,2]>yeux-.13)&(C[:,2]<yeux+.055)); p,n=crane(A,320,z_,2); O.append(meches(A,'cheveux',p-n*.004,n*.28+np.array([0,.45,-.8]),X.cheveux,.095,.0085,gravite=.50)); haut_=lambda C:(C[:,2]>yeux+.036)&((C[:,1]>cy-.060)|(C[:,2]>yeux+.050)); p,n=crane(A,1100,haut_,3); O.append(meches(A,'sommet',p+n*.005,n*.42+np.array([0,.85,.0])+np.stack([p[:,0]*2.2,p[:,0]*0,p[:,0]*0],1),X.cheveux,.080,.0088,gravite=.45)); O.append(peau(A,'calotte',lambda C,D:(D['head']>.8)&haut_(C),X.cheveux,.003)); O+=visage(A,X)
    la=lance_(X,2.25); fl=flamme_(X); A['outils']={'lance':la,'flamme':fl}
    H=CH.cheval(X,'bai'); H['O']+=[tapis(H,X,-.34,.40,.66,X.housse,X.galon)]+selle(H,X,haut=.45,siege=X.laine)+sangles(H,X)+bridon(H,X); r=X.cuirn   # la couverture roulée derrière la selle
    H['O'].append(coud(H,_joint('rouleau',[tube('r',[(.24*u,.235+.02*u*u,1.600-.055*abs(u)**1.8) for u in np.linspace(-1,1,9)],.058,X.laine,res=3)]+[tube('lien',[(x+.0,.235+.062*cos(a),1.592+.062*math.sin(a)) for a in np.linspace(0,2*pi,13)[:-1]],.0085,r,ferme=True,res=2) for x in(-.13,.13)]),lambda p:{'rein':.6,'pelvis':.4})); return monte_(A,H,X,O)
def flamme_(X,l=.46):
    """la flamme de la lance : deux formes entre lesquelles elle ondule (la clé « bande »)"""
    n,m=15,5; f=lambda ph:[(.034*u**.7*math.sin(u*8.5+ph),.014+.130*v*(1-.80*u**1.3)+.035*u+.012*math.sin(u*6+ph),1.80-l*u-.07*v*(1-u)) for u in np.linspace(0,1,n) for v in np.linspace(0,1,m)]
    o=objet('flamme',f(0.),[(i*m+j,(i+1)*m+j,(i+1)*m+j+1,i*m+j+1) for i in range(n-1) for j in range(m-1)],X.bleu); o.data.attributes.new('repos','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array(f(0.),dtype='f4').ravel()); borde(o,n,m,[X.galon],lambda i,j:int(j in(0,m-2))); o.shape_key_add(name='base'); k=o.shape_key_add(name='bande'); k.data.foreach_set('co',np.array(f(pi),dtype='f4').ravel()); return o
# ---- l'archer monté : casque de bronze à crête bleue, tunique bleue galonnée d'or, écailles, carquois ; cheval gris pommelé
def archer_monte(X):
    matieres_monture(X); A=anatomie(.70,.46,.80); grossir(A,'head',1.08); [grossir(A,'hand_'+c,1.18) for c in 'lr']; squelette(A); arm,B=A['arm'],A['B']; O=[]; zc=1.045; ub={c:(np.array(B['upperarm_'+c][0]),np.array(B['upperarm_'+c][1])) for c in 'lr'}
    O.append(peau(A,'peau',lambda C,D:(D['head']+D['neck_01']>.4)|(bras_(D)+mains_(D)>.30),X.chair))
    O.append(peau(A,'tunique',lambda C,D:(tors_(D)+D['upperarm_l']+D['upperarm_r']>.55)&(C[:,2]>1.0),X.bleu,lambda Q:.013+.022*st(np.abs(Q[:,0]),.20,.33)+plis(Q,16,.012,(1,1,.45)),1,.007,[(ub[c][0]*.24+ub[c][1]*.76,ub[c][0]-ub[c][1],(lambda s:lambda q:q.x*s>.17)(1 if c=='l' else -1)) for c in 'lr']+[((0,0,1.50),(0,-.35,-1))],groupes=('helper-tights',)))
    for c in 'lr': d=ub[c][1]-ub[c][0]; d/=np.linalg.norm(d); O.append(bande(A,'galon',ub[c][0]*.28+ub[c][1]*.72,d,.034,X.galon,.041,(lambda c:lambda C,D:D['upperarm_'+c]>.5)(c),epais=.006))
    O.append(peau(A,'ecailles',lambda C,D:(tors_(D)>.45)&(C[:,2]>1.0),X.ecailles,.030,1,.010,[((k*.150,0,1.36),(-k,0,.12)) for k in(1,-1)]+[((0,0,1.475),(0,-.42,-1))],lisse=2,groupes=('helper-tights',))); O.append(bande(A,'encolure',(0,-.02,1.455),(0,-.42,-1),.028,X.or_,.037,lambda C,D:(tors_(D)>.4)&(C[:,2]>1.36)&(np.abs(C[:,0])<.17),epais=.008,lisse=2))
    for z0,z1,mt,d in((.770,zc+.02,X.bleu,.026),(.742,.778,X.galon,.029)): O.append(peau(A,'jupe',lambda C,D:C[:,2]>.55,mt,d,1,.006,[((0,0,z0),(0,0,1)),((0,0,z1),(0,0,-1))],forme=jupe_(zc,.045,.10,9),groupes=('helper-skirt',)))
    O.append(bande(A,'ceinture',(0,0,zc),(0,.10,1),.062,X.cuir,.044,lambda C,D:(C[:,2]>.85)&(C[:,2]<1.25)&(np.abs(C[:,0])<.25),epais=.012)); O.append(rosace(A,X,zc-.018,-.190)); O.append(bande(A,'baudrier',(0,0,1.235),(.72,0,.69),.044,X.cuirn,.042,lambda C,D:(tors_(D)>.5)&(C[:,2]>1.0)&(C[:,2]<1.265),epais=.008))
    O.append(peau(A,'pantalon',lambda C,D:(jambe_(D)+D['pelvis']>.5)&(C[:,2]<.88)&(C[:,2]>.24),X.blanc,lambda Q:.010+.024*st(Q[:,2],.40,.50)*(1-st(Q[:,2],.60,.80))+plis(Q,13,.015,(1,1,.55),3.),1,0,[((0,0,.33),(0,0,1))],groupes=('helper-tights',)))
    O.append(peau(A,'bottes',lambda C,D:pied_(C,D)&(C[:,2]<.56),X.cuir,lambda Q:.013+.008*st(Q[:,2],.24,.40)+plis(Q,24,.006,(1,1,1.6)),1,.006,[((0,0,.455),(0,0,-1))],forme=sol_,groupes=('helper-tights',))); O.append(bande(A,'revers-botte',(0,0,.445),(0,0,1),.030,X.or_,.026,lambda C,D:pied_(C,D)&(C[:,2]<.64),epais=.008)); O.append(bande(A,'semelle',(0,0,.008),(0,0,1),.034,X.semelle,.021,lambda C,D:C[:,2]<.10,epais=.0,forme=sol_))
    for c in 'lr': g=bras_av(c); p,d,l=avantbras(A,c,.36,.94); O.append(bande(A,'brassard',p,d,l,X.bronze,.011,g,groupes=('body',),epais=.006)); [O.append(bande(A,'filet',p+d*l*k,d,.014,X.or_,.0175,g,groupes=('body',),epais=.004)) for k in(-.46,.46)]
    O+=casque_crete(A,X,X.bronze,X.or_,X.crin)+[carquois_(A,X)]+visage(A,X); A['outils']=arc_(X)
    H=CH.cheval(X,'gris'); H['O']+=[tapis(H,X,-.38,.42,lambda u:.74-.12*u,X.housse,X.galon,larg=3)]+selle(H,X,haut=.62,siege=X.feutre)+sangles(H,X,avaloire=True,pampilles=4)+bridon(H,X); return monte_(A,H,X,O)
def carquois_(A,X):
    cs=[revolution('etui',[(.001,-.30),(.050,-.30),(.054,-.28),(.060,.22),(.064,.235),(.052,.235),(.050,.10),(.001,.10)],X.cuirn,18)]+[revolution('cercle',[(r,z-.016),(r+.009,z-.012),(r+.009,z+.012),(r,z+.016)],X.or_,18) for r,z in((.052,-.275),(.0565,-.03),(.0605,.215))]; R=random.Random(4)
    for i in range(7):
        a=2*pi*i/7; r=.030*(i>0); x,y=r*cos(a),r*math.sin(a); hh=.36+.04*R.random(); cs.append(tube('fut',[(x,y,.05),(x*1.3,y*1.3,hh)],.0055,X.bois,res=2)); mt=X.bleu if i%2 else X.plume
        for k in range(3): b=2*pi*k/3+i; d=P3(cos(b),math.sin(b),0)*.024; o=P3(x*1.3,y*1.3,0); cs.append(objet('plume',[tuple(o+P3(0,0,hh-.115)),tuple(o+d+P3(0,0,hh-.095)),tuple(o+d+P3(0,0,hh-.012)),tuple(o+P3(0,0,hh-.004))],[(0,1,2,3)],mt,False))
    cq=_joint('carquois',cs); cq.data.transform(M.Translation((-.035,.195,1.235))@M.Rotation(-.50,4,'Y')@M.Rotation(.10,4,'X')); return lie(cq,A['arm'],'spine_03')
