# jungle_chasse.py : la chasseresse à la sarbacane, d'après tenues.png et chasseresse-tete.png. Tunique de coton écru, broderies calquées sur l'image (jungle_motifs.py : haut_c, manche_c, jupe_c, tablier_c), le panneau à l'oiseau par-dessus la jupe.
from jungle import *; from jungle import _tour,_axe,_joint,_sep,_brode
from jungle_lancier import lacets_j
ECRU=(.400,.325,.228)
def a_plat(m,f,larg,x0,z1,haut,garde=None):
    """brode un dessin à plat, vu de devant : larg mètres de large, le haut à z1 ; garde(t) : où il passe"""
    t=m.node_tree; p=principe(m); s=_sep(t); u=mth(t,'ADD',mth(t,'DIVIDE',mth(t,'SUBTRACT',s.outputs[0],x0),larg),.5); v=mth(t,'ADD',mth(t,'DIVIDE',mth(t,'SUBTRACT',s.outputs[2],z1),haut),1.); de=1.
    for e in(mth(t,'GREATER_THAN',u,0.),mth(t,'LESS_THAN',u,1.),mth(t,'GREATER_THAN',v,0.),mth(t,'LESS_THAN',v,1.),mth(t,'LESS_THAN',s.outputs[1],0.)): de=e if de==1. else mth(t,'MULTIPLY',de,e)
    _brode(t,p,uv_(t,u,v),de,f); return m
def noeuds_j(A,X):
    """à la jambière : une lanière de cuir, un galet de jade, trois plumes rouges qui en pendent"""
    kz=A['kz']; O=[bande(A,'lien-j',(0,0,.372*kz),(0,0,1),.011,X.cuirn,.0195,lambda C,D:pied_(C,D)&(C[:,2]>.10)&(C[:,2]<.62),groupes=('body',),epais=.006,lisse=3)]; Q=np.array([v.co for v in O[0].data.vertices])
    for s,c in((1,'l'),(-1,'r')):
        q=Q[Q[:,0]*s>0]; q=q[np.argsort(q[:,1])[:12]].mean(0)+P3_(0,-.007,0); O.append(lie(boule_('galet',tuple(q),.0125,X.jade,(1.35,.65,.80),3),A['arm'],'calf_'+c))
        O.append(plumes('plumettes',[(q+P3_(e*.006,.002,-.004),P3_(e*.34,-.10,-1),P3_(0,-1,0),l_,.0105,.05) for e,l_ in((-1,.070),(0,.086),(1,.066))],X.pl_r,3,A=A,os_='calf_'+c,pointue=True))
    return O
def borde(o):
    """note sur l'habit ce qui sépare chaque point du bord le plus proche (le col, les manches ; pas l'ourlet du bas, caché sous l'écharpe)"""
    from couture import contours
    from scipy.spatial import cKDTree
    P=np.array([v.co for v in o.data.vertices]); C=sorted(contours(o),key=lambda c:P[c][:,2].mean())[1:]; L_=[]
    for c in C: a=P[c]; b=np.roll(a,-1,0); g=np.linalg.norm(b-a,axis=1)<.05; L_+=[(a+(b-a)*t)[g] for t in np.linspace(0,1,9)]
    d=cKDTree(np.concatenate(L_)).query(P)[0]; a=o.data.attributes.new('bord','FLOAT','POINT'); a.data.foreach_set('value',d.astype('f4')); return o
def galonne(m,bandes=((-1,.0085,BLEU_S),(.0100,.0190,(.215,.016,.014)),(.0215,.0240,BLEU_S))):
    """les galons cousus le long des bords : bleu du camp, rouge, un filet bleu"""
    from morts_matieres import attr_
    t=m.node_tree; p=principe(m); d=attr_(t,'bord'); b=p.inputs['Base Color']; k=b.links[0].from_socket; tr=plage(t,trame_(t,.0030),-.6,.6,1,.55)
    for a,e,c in bandes: k=mixc(t,mth(t,'MULTIPLY',mth(t,'GREATER_THAN',d,a),mth(t,'LESS_THAN',d,e)),k,mixc(t,tr,tuple(x*.55 for x in c),tuple(c)))
    L(t,k,b); return m
def chasseresse_j(X):
    """la chasseresse à la sarbacane : tunique brodée, écharpe du camp, panneau à l'oiseau, carquois peint en bandoulière, plumes à la hanche et derrière l'oreille"""
    matieres_jungle(X); X.plume_b=etoffe('ouate',(.70,.67,.60),.6,ech=30); X.b_carq=tisse_('b_carq_j','jun-carquois',True); X.b_tun=tisse_('b_tun_j','jun-tablier-c',rug=.93,prof=.0032,sale=.06); A=corps_sam(X,.50,.28,'jun-chasseresse',sexe='female',tete=1.05); zc,dz,kz=A['mes']['zc'],A['dz'],A['kz']
    a_,d_,_=manche_(A); lb=float(np.linalg.norm(d_)); hors=lambda t,z,op='GREATER_THAN',x=.165:mth(t,'ADD',z,mth(t,'MULTIPLY',mth(t,op,mth(t,'ABSOLUTE',_sep(t).outputs[0]),x*A['kx']),9.))
    X.haut_c=bande_m(coton_('haut_c',ECRU),lambda t:(lambda q:(q[0],hors(t,mth(t,'SUBTRACT',lb*.62,q[1]),'LESS_THAN',.175)))(_axe(t,*manche_(A))),1.,.132,'jun-manche-c',0.); a_plat(X.haut_c,'jun-haut-c',.350,0.,1.405+dz,.256); galonne(X.haut_c)
    X.jupe_c=bande_m(coton_('jupe_c',ECRU),lambda t:_tour(t),3.,.150,'jun-jupe-c',.592)
    O=[peau(A,'peau',lambda C,D:~((tors_(D)>.70)&(C[:,2]>1.02)&(C[:,2]<1.34+dz)&(np.abs(C[:,0])<.150)),X.chair)]; J=jupe_j(A,X,X.jupe_c,.590,d=.016,frange=.062,evase=.16); O+=J; H=haut_s(A,X,X.haut_c,-.62,d=.015,ouvre=False,col=(1.470,.10)); borde(H[0]); O+=H
    P=pan_brode(A,X,appui(J[:1]),.500,X.b_tun,.112,ec=.014,zh=zc+.026,evase=.18); O+=[P,frange_pan(A,P,.088,X.frange,pas=.0048)]
    Ta=Taille(H+J[:1]+[P],zc-.14,zc+.14); A['tronc_bas']=Ta; O+=obi(A,X,Ta,zc+.040,.092,X.bleu_j,ec=.022,tours=4)+noeud_obi(A,X,Ta,zc+.038,-74,X.bleu_j,(.15,.21),.023,.85,ec=.020); [O.extend(touffe_hanche(A,X,Ta,a,zc-.002,l_,n=n,graine=i,ec=.026,w=.025)) for i,(a,n,l_) in enumerate(((-62,7,.33),(104,5,.24)))]
    O+=[bande(A,'bandouliere',(0,0,1.235+dz),(.88,0,.47),.036,X.cuir,.030,lambda C,D:(tors_(D)+D['clavicle_r']+D['upperarm_r']>.5)&(C[:,2]>zc+.045)&(C[:,2]<1.52+dz),epais=.008,lisse=2)]; O.append(pose_taille(A,carquois_j(X),Ta,52,zc-.045,.078,-9))
    B=appui(H+O[:1]); Co=collier_j(A,X,B,.080,.108,.066,.0080,.0125,leve=.003,haut=.030); O+=Co; O.append(pendentif(A,X,B,masque_j(X,.033,.037,.015,X.jade),sous_collier(Co,.036),.010)); O+=collier_j(A,X,B,.094,.118,.076,.0036,.0042,(X.or_,),pend=.075,dos=150,haut=.030)
    O+=[bande(A,'brassard',*avantbras(A,c,.52,.94),X.cuir,.0085,(lambda c:lambda C,D:D['lowerarm_'+c]+D['hand_'+c]>.5)(c),groupes=('body',),epais=.006) for c in 'lr']+[bande(A,'lien-r',avantbras(A,c,k,k)[0],avantbras(A,c,k,k)[1],.011,X.or_ if k>.9 else X.cuirn,.0135,(lambda c:lambda C,D:D['lowerarm_'+c]+D['hand_'+c]>.5)(c),groupes=('body',),epais=.005) for c in 'lr' for k in(.55,.91)]+[o for c in 'lr' for o in plaque_jade(A,X,c,.73,.019,.034,.004)]
    O+=jambiere_j(A,X,X.frange,.400,.338,frange=.100,lien=X.cuirn)+noeuds_j(A,X)+lacets_j(A,X); A['bv_habit']=appui(H+Co)[0]; O+=visage(A,X)+cheveux_s(A,X)+bijoux(A,X)
    # les plumes derrière l'oreille gauche : elles partent vers l'arrière et retombent
    q_=PN._lieu(A); p=np.array(q_(150,330,1690),float); R=np.random.default_rng(8); G=lambda n,l,w,mat,g,a0,a1,y_:plumes('aigrette',[(p+P3_(0,y_,0),nzv(P3_(math.cos(a),.22,math.sin(a))),nzv(P3_(.30,-.95,.10)),l*R.uniform(.86,1.06),w,(-.10,-.30*math.cos(a)-.05)) for a in(math.radians(a0+(a1-a0)*i/(n-1)+R.uniform(-3,3)) for i in range(n))],mat,g,A=A,os_='head'); O+=[G(6,.250,.0235,X.pl_r,4,8,-62,.006),G(4,.225,.0245,X.pl_v,5,-28,-80,-.004)]
    A['outils']={'lance':sarbacane_j(X),'dard':dard_j(X)}; A['O']=O; return A
