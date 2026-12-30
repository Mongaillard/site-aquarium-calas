# boreens4.py : les fantassins du peuple : colon, lance-haches, javelinier, porteur du mur de bois, brise-murs.
from boreens3 import *; import boreens2 as B2; from boreens import _joint,_devant; from mages2 import capuche_; from troupes_ligues import PAV
import random
def _etoffes(X):
    """les étoffes communes : laine grise ou brune, laine bordée du camp, cuir clair"""
    matieres_boreens(X); X.gris_l=feutre_(etoffe('gris_l',(.098,.086,.076),1.2,ombre=(.35,.35,.40),ech=12,rug=.95)); X.brun_l=feutre_(etoffe('brun_l',(.110,.066,.038),1.2,ombre=(.38,.33,.32),ech=12,rug=.95)); X.laine_g=borde_uv(feutre_(etoffe('laine_g',BLEU_N,1.,ombre=(.28,.30,.42),ech=9))); X.laine_c=feutre_(etoffe('laine_c',BLEU_N,1.25,ombre=(.28,.30,.42),ech=11,rug=.96)); X.laine_mt=laine_epaisse('laine_mt',l=0.,cote=.046); X.cuir2=cuir_('cuir2_n',(.072,.033,.016),.52,.6); X.equipe+=[X.laine_g,X.laine_c,X.laine_mt]
def gilet_poil(A,X,poil='gris',n=2600,long=.040,bas=-.09,ouvre=.030,d=.030):
    """le gilet de peau retournée : ouvert devant, sans manches"""
    zc,dz=A['mes']['zc'],A['dz']; o=peau(A,'gilet',lambda C,D:(tors_(D)+D['pelvis']>.45)&(C[:,2]>zc-.16)&~((C[:,1]<0)&(np.abs(C[:,0])<ouvre)),getattr(X,'f_'+poil),lambda Q:d+.012*st(zc+.02-Q[:,2],0,.10),1,.010,[((k*.182*A['kx'],0,1.35),(-k,0,.10)) for k in(1,-1)]+[((0,0,1.500+dz),(0,-.42,-1)),((0,0,zc+bas),(0,0,1))],lisse=2,groupes=('helper-tights',)); o.name='fondpoil'; return [o,toison(A,o,n,getattr(X,'p_'+poil),long,.0021,22,(0,0,-1),.40,touffe=.011,gravite=.8)]
def gilet_cuir(A,X,mat,d=.026,ec=.165):
    zc,dz=A['mes']['zc'],A['dz']; return peau(A,'gilet',lambda C,D:(tors_(D)>.45)&(C[:,2]>.96+dz),mat,d,1,.009,[((k*ec*A['kx'],0,1.35),(-k,0,.10)) for k in(1,-1)]+[((0,0,1.495+dz),(0,-.42,-1)),((0,0,zc-.02),(0,0,1))],lisse=2,groupes=('helper-tights',))
def calotte_n(A,X,mat,poil='gris',haut=.052,n=1500):
    """le bonnet de laine au revers de fourrure, enfoncé jusqu'aux sourcils"""
    q=mesures_tete(A); Rx,Ry,cy=q['x']+.012,q['ry']+.013,q['cy']; zr=q['yeux']+.040; h=q['zt']-zr+.030; T0=M.Translation((0,cy,zr))@M.Rotation(rad(-7),4,'X')
    b=poser(revolution('bonnet',[(1.0,-.012),(1.02,.020),(1.0,h*.40),(.93,h*.66),(.74,h*.90),(.46,h*1.06),(.16,h*1.12),(.001,h*1.13)],mat,40,(Rx,Ry)),T0); r=poser(revolution('fondpoil',[(1.02,haut),(1.14,haut+.002),(1.19,haut*.55),(1.19,-.004),(1.14,-.020),(1.01,-.018)],getattr(X,'f_'+poil),40,(Rx,Ry)),T0); O=[lie(o,A['arm'],'head') for o in(b,r)]; O[1].name='fondpoil'; return O+[toison(A,r,n,getattr(X,'p_'+poil),.030,.0019,20,(0,0,-1),.55,touffe=.009,gravite=.6)]
def tetes_n(A,X,c,barbe=1.,tresse=True,long=.22,front=84,coupe=None,**k):
    """les cheveux longs et la barbe, dans une couleur donnée"""
    m=poil_('cheveux-n',c); O=[longs(A,X,m,long=long,front=front,n=k.pop('n',760 if FIN else 170),**{**dict(fin_=-22,dehors=.034,onde=.012,monte=.010,ecart=.011),**k})]; return O+(BP.barbe(A,X,m,barbe,tresse=tresse) if barbe else [])
BLOND,ROUX,CENDRE,BRUN,GRIS=(.330,.200,.082),(.150,.052,.020),(.200,.150,.100),(.060,.034,.018),(.300,.290,.280)
# ---- le colon : tunique bordée, gilet de mouton, bonnet de laine
def colon_nor(X):
    _etoffes(X); borde(X.laine_b,.610,.690,3); A=corps_nor(X,.72,.44,'nor-guerrier'); zc=A['mes']['zc']; O=peau_s(A,X,True)+braies_n(A,X)+molletieres(A,X,n=0); s=X.laine; X.laine=X.gris_l; T=tunique_n(A,X,X.laine_b,bas=.600,manches=.86); X.laine=s; O+=T+[peau(A,'gilet',lambda C,D:(tors_(D)>.45)&(C[:,2]>.96+A['dz']),X.laine_c,.022,1,.007,[((k*.150,0,1.35),(-k,0,.10)) for k in(1,-1)]+[((0,0,1.50+A['dz']),(0,-.42,-1)),((0,0,zc-.02),(0,0,1))],lisse=2,groupes=('helper-tights',))]; G=gilet_poil(A,X,'blanc'); O+=G; B=appui([T[0],G[0]]); O+=ceinture_n(A,X,B,d=.050,larg=.056,disque=.030,double_=False,angles=(-110,),long_=.17)+besace_n(A,X); O+=calotte_n(A,X,X.brun_l,'blanc')+visage(A,X)+BP.barbe(A,X,poil_('barbe-n',CENDRE),.55,tresse=False)+[longs(A,X,poil_('cheveux-n',CENDRE),long=.10,zone=lambda a,e:(e<14)&(np.abs(a)>74)&(e>-30),n=260 if FIN else 84,front=90,fin_=-26,dehors=.016)]; A['O']=O; return A
# ---- le lance-haches : bras nus tatoués, gilet de cuir gravé, des haches plein le dos et la ceinture
def hachette_n(X,l=.50,k=.80,nom='epee'): o=hache_n(X,l,k); o.name=nom; return o
def crete(A,X,mat,demi=.034,haut=.030,graine=9):
    """les tempes rasées, une bande de cheveux drue sur le dessus, brossée vers l'arrière jusqu'à la nuque"""
    bv=B2._peau_bvh(A); q=mesures_tete(A); c=np.array([0,q['cy'],q['yeux']+.030]); R=np.random.default_rng(graine); B=[]
    def sol(x,th): o=c+P3(x,0,0); u=P3(0,-cos(th),sin(th)); h=bv.ray_cast(V(tuple(o+u*.4)),V(tuple(-u)))[0]; return (np.array(h) if h is not None else o+u*.10),u
    for i in range(760 if FIN else 230):
        th=rad(R.uniform(47,196)); x=demi*R.uniform(-1,1)*np.interp(np.degrees(th),[45,62,130,196],[.62,1,1,.55]); fl=np.interp(np.degrees(th),[45,70,120,196],[.80,1.,.85,.45])*(1-.45*(x/demi)**2); da=rad(R.uniform(24,40)); g=[]; f=R.uniform(0,6.3); ha=haut*fl*R.uniform(.75,1.12)
        for t in np.linspace(0,1,10):
            b,u=sol(x*(1-.45*t),min(th+da*t**1.15,rad(212))); g.append(b+u*(ha*np.sin(min(1,t*1.5)*pi/2)-(.0015 if t==0 else 0))+P3(sin(f+t*4)*.0022*t,0,0))
        B+=touffe(g,R,22 if FIN else 7,.0036,.00040 if FIN else .0016,serre=.35,folie=.0016,fous=.10)
    return brins(A,'crete',B,mat)
def lance_haches(X):
    _etoffes(X); A=corps_nor(X,1.12,.42,'nor-guerrier'); zc,dz,ep=A['mes']['zc'],A['dz'],A['mes']['ep']; B_=A['B']; H=[]
    for c,k in(('l',1),('r',-1)): a,b=np.array(B_['upperarm_'+c][0]),np.array(B_['upperarm_'+c][1]); e=nzv(a-b); H+=[(tuple(a+(b-a)*.40),(k*.55,-.80,.25),tuple(e),.064,.084,1 if k<0 else 0,ENCRE),(tuple(a+(b-a)*.86),(k*.45,-.85,.30),tuple(e),.056,.034,2,ENCRE)]
    q=place(A,INFO['nor-guerrier']['milieu'],INFO['nor-guerrier']['oeil'][0]); H.append((tuple(q),(0,-1,.05),(0,0,1),.084,.084,3,GUEDE,.50)); X.chair=tatoue(muscles_(X.chair),H)
    O=[normales_(sculpte_torse(A,peau(A,'peau',lambda C,D:(C[:,2]>1.02)|(np.abs(C[:,0])>.27),X.chair)))]+braies_n(A,X)+molletieres(A,X,'brun',.44,700); T=tunique_n(A,X,X.laine_c,bas=.640,manches=None,d=.020,evase=.13); O+=T; g=gilet_cuir(A,X,X.cuir2); O.append(g); B=appui([T[0],g]); O+=lambrequins(A,X,appui([T[0]]),(-160,-138,-118,-36,-14,8,34,118,142,166),zh=zc-.004,long_=.20,dem=.034,mat=X.cuir2,bord=X.cuir,ec=.008,clou=False)+ceinture_n(A,X,B,angles=(-104,),long_=.20)+baudrier_n(A,X,.038)+brassards_n(A,X,poil=None,k0=.42)+[galon_pend(A,X,B,.520,.028,.075)]
    c=col_n(A,X,'brun',2300,.060,.255,1.415,1.340,ouvre=.070,d=.030); O+=c; bv=appui([g]+c[:1])[0]
    for (x,z,an,s) in((.105,1.275,152,1),(-.055,1.290,-150,-1)):   # deux haches croisées dans le dos, le fer en haut
        h=hachette_n(X,.50,.84,'hachette'); y=bv.ray_cast(V((x*.4,.6,z+dz-.05)),V((0,-1,0)))[0]; y=(y.y if y is not None else .15)+.036; O.append(lie(poser(h,M.Translation((x*.4,y,z+dz-.18))@M.Rotation(rad(-s*24),4,'Y')@M.Rotation(rad(0 if s>0 else 180),4,'Z')),A['arm'],'spine_03'))
    O.append(lie(bande(A,'porte',(0,0,1.235+dz),(0,.06,1),.060,X.cuirn,.044,lambda C,D:(tors_(D)>.5)&(C[:,1]>.02)&(C[:,2]>1.05+dz)&(C[:,2]<1.42+dz)&(np.abs(C[:,0])<.13),epais=.010,lisse=2),A['arm'],'spine_03'))
    h=hachette_n(X,.44,.78,'hachette'); O.append(au_flanc(A,h,B,.165,zc-.30,ec=.042,penche=-7)); m=poil_('cheveux-n',ROUX)
    O+=visage(A,X)+BP.barbe(A,X,m,.80,tresse=True)+[crete(A,X,m)]
    q_=BP._lieu(A); s=BP._ech(A); P_=BP.lisse_([(0,q_(0,300,1700)[1]*0+mesures_tete(A)['cy']+mesures_tete(A)['ry']+u,mesures_tete(A)['yeux']+w) for u,w in((.004,.060),(.026,.020),(.034,-.040),(.040,-.110),(.052,-.190),(.060,-.260))],60); O+=BP.natte(A,'tresse',P_,np.tile(P3(0,1,.1),(60,1)),lambda u:s*np.interp(u,[0,.15,.8,1],[26,30,22,9]),m,pas=4.4,dens=.9,graine=31,fous=.12)+[x for i in(24,44) for x in BP.bague(A,X,P_[i],P_[i-1]-P_[i+1],27*s,11*s)]
    A['outils']={'epee':hachette_n(X,.52,.92)}; A['O']=O; return A
# ---- le javelinier : jeune, léger, capuche de laine bordée de fourrure, petit rond et javelots dans le dos
def javelot(X,l=1.62,nom='epee',p=.74):
    """le javelot : 0 à la prise, la pointe vers +Z"""
    a,b=-p,l-p; o=_joint(nom,[tube('hampe',[(0,0,z) for z in np.linspace(a,b-.20,12)],lambda u:.0128*(.80+.75*sin(pi*(.12+.76*u))*.35),X.manche_h,res=3),lame('fer',[(-.006,b-.13),(-.030,b-.090),(-.024,b-.05),(0,b+.055),(.024,b-.05),(.030,b-.090),(.006,b-.13)],.013,X.fil,.45),revolution('douille',[(.0135,b-.27),(.0165,b-.262),(.0140,b-.17),(.0075,b-.10)],X.fer,14),tube('grip',[(0,0,z) for z in np.linspace(-.085,.085,26)],lambda u:.0168+.0012*sin(u*80),X.cuirn,res=2),revolution('talon',[(.001,a-.030),(.0085,a-.012),(.0130,a+.030),(.0110,a+.045)],X.fer,12)]); return o
def javelinier(X):
    _etoffes(X); A=corps_nor(X,.70,.36,'nor-archere','female',1.12); zc,dz=A['mes']['zc'],A['dz']; X.peau_c=cuir_('peau_c',(.105,.055,.030),.70,.55); borde(X.gris_l,.520,.592,3)
    O=peau_s(A,X,True)+braies_n(A,X,X.peau_c,haut=.535)+molletieres(A,X,'gris',.45,700); s=X.laine; X.laine=X.lin2; T=tunique_n(A,X,X.gris_l,bas=.505,manches=.34,d=.020,evase=.13); X.laine=s; O+=T; g=gilet_cuir(A,X,X.cuir2,.022,.150); O.append(g); B=appui([T[0],g]); O+=ceinture_n(A,X,B,angles=(-112,),disque=.032,d=.046,larg=.052)+brassards_n(A,X,poil='gris',k0=.30,n=300)+[galon_pend(A,X,B,.500,.028,.02)]+besace_n(A,X,k=.9)
    cp=capuche_(A,X,X.laine_c,X.cuirn); O+=cp; cap=cp[0]; m=next(o for o in cp if o.name.startswith('camail')); q=mesures_tete(A)
    O+=[toison(A,cap,1100,X.p_gris,.034,.0019,20,(0,-.5,.2),.70,touffe=.009,gravite=.35,zone=lambda C:C[:,1]<np.quantile(C[:,1],.16)),toison(A,m,900,X.p_gris,.040,.0020,20,(0,0,-1),.36,touffe=.010,graine=6,zone=lambda C:C[:,2]<np.quantile(C[:,2],.20))]
    bv=appui([m])[0]; y=(lambda f:f.y if f is not None else .15)(bv.ray_cast(V((0,.6,1.36+dz)),V((0,-1,0)))[0])+.045
    J=[poser(javelot(X,1.30,'dos',.60),M.Translation((x,dy,0))@M.Rotation(rad(a),4,'Y')) for x,dy,a in((-.034,0,1.5),(0,.018,0),(.034,.002,-1.2),(.004,-.016,.6))]; et=_joint('etui',[tube('tube',[(0,0,-.42),(0,0,-.10),(0,0,.16)],lambda u:.058+.010*u,X.cuir,res=4)]+[revolution('cercle',[(.058,z-.012),(.071,z-.010),(.071,z+.010),(.058,z+.012)],X.cuirn,24) for z in(-.40,-.12,.14)]); T_=M.Translation((-.03,y+.026,1.20+dz))@M.Rotation(rad(-22),4,'Y')@M.Rotation(rad(4),4,'X'); O+=[lie(poser(o,T_),A['arm'],'spine_03') for o in J+[et]]
    O+=visage(A,X)+[longs(A,X,poil_('cheveux-n',BLOND),long=.16,zone=lambda a,e:(np.abs(a)>40)&(np.abs(a)<88)&(e<34)&(e>-20),front=62,n=150 if FIN else 50,fin_=-34,dehors=.006,vers_av=.05)]
    b=bouclier_n(X,.265); A['outils']={'epee':javelot(X),'bouclier':b}; A['O']=O; return A
# ---- le mur de bois : une porte de forteresse au bras, haubert, casque à lunettes
def pavois_n(X):
    """des madriers goudronnés, ferrés, bordés de rondins ; l'entrelacs du camp peint au milieu, l'umbo"""
    b,h,w,r=PAV; b-=.02; h+=.10; f=lambda y,d=0.:((r+d)*sin(y/r),(r+d)*cos(y/r)-r); R=random.Random(5); O=[]; n=5
    for i in range(n):
        y0,y1=-w+2*w*i/n+.003,-w+2*w*(i+1)/n-.003; m_=abs((y0+y1)/2)/w; hh=h+.13*(1-m_**1.5)+R.uniform(-.01,.01); bb=b+R.uniform(0,.03); g=[[(bb+(hh-bb)*t-(.050*(v if (y0+y1)>0.01 else 1-v if (y0+y1)<-.01 else 2*abs(v-.5)*.5) if t==1 else 0),*f(y0+(y1-y0)*v,.006*(1-(2*v-1)**2)+R.uniform(-.001,.001))) for v in np.linspace(0,1,5)] for t in np.linspace(0,1,12)]; o=grille('planche',g,X.planches if i in(1,3) else X.bois_n,False); e=o.modifiers.new('e','SOLIDIFY'); e.thickness=.040; e.offset=0; O.append(maille(o))
    for x in(b+.13,b+.52,h-.10):
        g=[[(x+e,*f(y,.034+(.004 if abs(e)<.03 else 0))) for e in(-.036,-.030,.030,.036)] for y in np.linspace(-w*1.03,w*1.03,15)]; o=grille('ferrure',g,X.fer,False); e=o.modifiers.new('e','SOLIDIFY'); e.thickness=.012; O.append(maille(o)); O+=[boule_('clou',(x,*f(y,.047)),.0125,X.acier,(1,1,.8),2) for y in np.linspace(-w*.93,w*.93,9)]
    for s in(-1,1): O.append(tube('montant',[(x,*f(s*w*1.02,.004)) for x in np.linspace(b-.02,h+.02,9)],lambda u:.029+.002*sin(u*21),X.bois_n,res=3)); O+=[tube('lien',[(x+.030*0+e*.011,f(s*w*1.02,.004)[0]+.036*cos(a),f(s*w*1.02,.004)[1]+.036*sin(a)) for a in np.linspace(0,2*pi,13)[:-1]],.0055,X.corde,ferme=True,res=1) for x in(b+.33,b+.74) for e in(-1,0,1)]
    cx=(b+h)/2+.10; g=[[(cx+.155*q*sin(a),*f(.155*q*cos(a),.036+.002*(1-q))) for a in np.linspace(0,2*pi,41)] for q in np.linspace(.40,1,7)]; o=grille('rond',g,X.g_fer,False); bro_(o,[(.5+.49*q*cos(a),.5+.49*q*sin(a)) for q in np.linspace(.40,1,7) for a in np.linspace(0,2*pi,41)]); O.append(o); O.append(tube('jonc',[(cx+.158*sin(a),*f(.158*cos(a),.038)) for a in np.linspace(0,2*pi,41)[:-1]],.0080,X.acier,ferme=True,res=2)); u=revolution('umbo',[(.076,.022),(.078,.032),(.060,.036),(.054,.060),(.034,.078),(.001,.086)],X.acier,32); O.append(poser(u,M.Translation((cx,*f(0,.008)))))
    d=[[(x,*f(y,.0325)) for y in np.linspace(-w*.90,w*.90,25)] for x in np.linspace(b+.205,b+.445,5)]; o=grille('drap',d,X.laine_pv,False); bro_(o,[(i/24*.62+.05,-.10+1.20*j/4) for j in range(5) for i in range(25)]); O.append(o)
    O+=[tube('poignee',[(-.085,0,-.012),(-.070,0,-.070),(.070,0,-.070),(.085,0,-.012)],.015,X.cuirn,res=2)]; return _joint('pavois',O)
def mur_de_bois(X):
    _etoffes(X); X.bois_n=bois_('bois_n',(.072,.040,.022),.62,.65); X.planches=bois_('planches_p',(.115,.064,.034),.60,.65); X.laine_pv=borde_uv(feutre_(etoffe('laine_pv',BLEU_N,1.,ombre=(.28,.30,.42),ech=9))); X.equipe.append(X.laine_pv); X.g_fer=X.g_disque
    A=corps_nor(X,1.02,.70,'nor-guerrier'); zc=A['mes']['zc']; O=peau_s(A,X,True)+braies_n(A,X)+molletieres(A,X,'gris',.44,1000); T=tunique_n(A,X,X.laine_c,bas=.560); Hb=haubert(A,X); O+=T+Hb; B=appui([T[0],Hb[1]]); O+=ceinture_n(A,X,B,d=.058,larg=.086,disque=.050)+brassards_n(A,X,poil='brun'); c=col_n(A,X,'brun',3000,.080,.310,1.400,1.320,ouvre=.066); O+=c; y=devant_(appui(c[:1]),.0,1.40+A['dz'],-.13); O.append(fibule(A,X,(.0,y-.050,1.395+A['dz']),(0,-1,.22),.044))
    m=poil_('cheveux-n',GRIS); O+=casque_n(A,X)+visage(A,X)+BP.barbe(A,X,m,1.15,tresse=True)+[longs(A,X,m,long=.14,zone=lambda a,e:(e<16)&(np.abs(a)>72)&(e>-30),n=240 if FIN else 80,front=88,fin_=-26,dehors=.020)]; A['outils']={'epee':hache_n(X,.58,.96),'pavois':pavois_n(X)}; A['O']=O; return A
# ---- le brise-murs : tablier de cuir, bras de forgeron, une masse de pierre cerclée de fer
def masse_n(X,l=1.06):
    """la masse : un bloc de granit gravé, pris dans deux cercles de fer ; 0 au bout du manche"""
    z=l-.10; a_,b_=.215,.098; vs=[];n=24
    prof=[(-a_,.70),(-a_*.97,.86),(-a_*.80,.97),(-a_*.45,1.0),(0,1.02),(a_*.45,1.0),(a_*.80,.97),(a_*.97,.86),(a_,.70)]; R=np.random.default_rng(4); f=lambda t:(abs(cos(t))**3.2+abs(sin(t))**3.2)**(-1/3.2)
    g=[[(x+R.normal(0,.0016),b_*k*f(t)*cos(t)*(1+R.normal(0,.010)),z+b_*k*f(t)*sin(t)*(1+R.normal(0,.010))) for t in np.linspace(0,2*pi,n+1)[:-1]] for x,k in prof]; g=[r+[r[0]] for r in g]; O=[grille('bloc',g,X.roche)]
    for s,q in((-1,0),(1,-1)): O.append(objet('face',[(s*(a_-.002),p[1],p[2]) for p in g[q][:-1]],[tuple(range(n))[::s]],X.roche,False))
    for x in(-.120,.120): c=[(x,b_*1.05*f(t)*cos(t),z+b_*1.05*f(t)*sin(t)) for t in np.linspace(0,2*pi,41)]; o=grille('cercle',[[(p[0]+e,p[1],p[2]) for p in c] for e in(-.022,-.018,.018,.022)],X.fer,False); e=o.modifiers.new('e','SOLIDIFY'); e.thickness=.012; e.offset=1; O.append(maille(o)); O+=[boule_('clou',(x,b_*1.12*f(t)*cos(t),z+b_*1.12*f(t)*sin(t)),.0095,X.acier,(1,1,1),2) for t in np.linspace(0,2*pi,13)[:-1]+.13]
    O+=[boite('bride',-.034,.034,-b_-.018,b_+.018,z-.120,z+.120,X.fer,.010),tube('manche',[(.005*sin(q*5),0,q) for q in np.linspace(-.05,l+.045,14)],lambda u:.0225*(1.05-.08*u),X.manche_h,res=3),tube('gaine',[(.005*sin(q*5),0,q) for q in np.linspace(-.02,.40,50)],lambda u:.0250+.0014*sin(u*130),X.cuirn,res=2),revolution('pommeau',[(.001,-.085),(.026,-.078),(.030,-.056),(.022,-.040)],X.acier,18)]; return _joint('pic',O)
def brise_murs(X):
    _etoffes(X); X.roche=m_uni('roche-n',(.165,.168,.172),.86,0,.9,18) if 'm_uni' in globals() else X.fer
    A=corps_nor(X,1.20,.78,'nor-guerrier'); zc,dz,ep=A['mes']['zc'],A['dz'],A['mes']['ep']; B_=A['B']; H=[]
    for c,k in(('l',1),('r',-1)): a,b=np.array(B_['upperarm_'+c][0]),np.array(B_['upperarm_'+c][1]); e=nzv(a-b); H.append((tuple(a+(b-a)*.45),(k*.55,-.80,.25),tuple(e),.070,.070,0 if k>0 else 2,ENCRE))
    X.chair=tatoue(muscles_(X.chair),H); O=[normales_(sculpte_torse(A,peau(A,'peau',lambda C,D:(C[:,2]>.98)|(np.abs(C[:,0])>.27),X.chair)))]+braies_n(A,X,X.brun_l)+molletieres(A,X,'brun',.44,900); T=tunique_n(A,X,X.laine_c,bas=.560,manches=None,d=.020,evase=.13); jette([o for o in T if o.name.split('.')[0] in('tunique','corsage')]); O+=[o for o in T if vivant_(o)]; J=[o for o in O if vivant_(o) and o.name.split('.')[0] in('jupe','basque')]
    O+=[peau(A,'bavette',lambda C,D:(tors_(D)+D['pelvis']>.4)&(C[:,1]<.02)&(C[:,2]>.90),X.cuir2,.024,1,.012,[((k*.150,0,1.2),(-k,0,-.16)) for k in(1,-1)]+[((0,0,ep-.045),(0,0,-1))],lisse=2,groupes=('helper-tights',)),*[peau(A,'tablier',lambda C,D:(C[:,2]>.30)&(C[:,1]<-.010),m,d,1,.010,[((0,0,b),(0,0,1)),((0,0,zc+.02),(0,0,-1))]+[((k*w,0,.8),(-k,0,-.10)) for k in(1,-1)],forme=jupe_(zc,.012,.05,5),groupes=('helper-skirt',)) for m,d,b,w in((X.cuir2,.034,.470,.142),)]]
    O+=[bande(A,'bretelle',(k*.100,0,1.42),(1,0,-.10*k),.034,X.cuir,.014,lambda C,D:(tors_(D)>.4)&(C[:,2]>1.24)&(C[:,2]<1.66),groupes=('body',),epais=.009) for k in(1,-1)]; B=appui([o for o in O if o.name.split('.')[0] in('tablier','bavette','jupe','basque','tunique')])
    O+=ceinture_n(A,X,B,d=.062,larg=.082,disque=.046,angles=(-122,),long_=.18)+brassards_n(A,X,poil='brun',k0=.34); m=poil_('cheveux-n',BRUN); O+=visage(A,X)+BP.barbe(A,X,m,1.25,tresse=True)+[longs(A,X,m,long=.07,front=96,n=760 if FIN else 170,fin_=-28,dehors=.012,onde=.008,monte=.008,ecart=.010)]
    A['outils']={'pic':masse_n(X)}; A['O']=O; return A
def vivant_(o):
    try: return bool(o.name)
    except ReferenceError: return False
