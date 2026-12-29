# soleil2.py : le reste de l'infanterie des Solariens, taillé dans les mêmes pièces que les cinq de la planche :
# le fellah, le porteur de pavois, la frondeuse, le sapeur, l'arbalétrier.
from soleil import *; from soleil import _devant,_joint
from arbaletrier import arbalete_; from troupes_ligues import fronde_,pic_
def matieres_soleil2(X):
    armes(matieres_soleil(X)); X.ecailles_b=ecailles_('ecailles_b',(.50,.235,.080),.050); X.lin3=etoffe('lin3',(.70,.65,.54),1.05,ombre=(.52,.48,.46),sale=(.60,(.40,.32,.21)),ech=9); X.pierre_=m_uni('caillou',(.36,.335,.30),.8,0,.35,9); X.cuirb=cuir_('cuirb',(.115,.048,.022),.46,.45,.7); return X
def khat_(A,X,mat=None,bord=None,**k):
    """la coiffe de toile unie des petites gens et des hommes de peine : le némès sans ses raies ni ses pans"""
    return nemes_(A,X,mat or X.lin3,uraeus=False,bord=bord or X.bleu,natte=False,pans=False,flanc=k.pop('flanc',.165),**k)
def noeud_(A,e,p,mat):
    """le nœud de l'écharpe, cousu sur elle : accroché au bassin seul, il flottait devant le ventre dès que le buste se penchait"""
    from mages2 import cousu
    v=min(e.data.vertices,key=lambda v:(v.co-V(p)).length); n={g.index:g.name for g in e.vertex_groups}; return cousu(boule_('gemme',p,.029,mat,(1.15,.75,1.05),3),A,{n[g.group]:g.weight for g in v.groups if g.weight>.01})
def ceinture_e(A,X,B,bas=.62,d=.036,larg=.080,x0=.075,mat=None,brode=True):
    """l'écharpe du camp, nouée sur la hanche, un pan qui pend"""
    mat=mat or X.bleu; zc=A['mes']['zc']; ce=ceinture_b(A,X,d=serre_(A,d) if d<.05 else d,mat=mat,larg=larg,disque=0); jette(ce[1:]); B=B+appui(ce[:1]); y=devant_(B,x0-.02,zc+.012); return [ce[0],pan_brode(A,X,B,bas,X.b_pagne if brode else mat,.046,x0=x0,uv=(0.,.42),ec=.012),noeud_(A,ce[0],(x0-.02,y-.012,zc+.014),mat)]
# ---- le fellah : torse nu, pagne court, écharpe du camp, bandeau noué sur le crâne ras, sac de toile à la hanche
def fellah(X):
    matieres_soleil2(X); A=corps_sol(X,.70,.36,'sol-soldat'); zc=A['mes']['zc']; O=peau_s(A,X); J=shendyt(A,X,bas=.650,mat=X.lin3,amp=.050); O+=J+ceinture_e(A,X,appui(J),.700)+[bande(A,'bandouliere',(0,0,1.262),SANGLE,.034,X.cuirb,.012,lambda C,D:(tors_(D)>.5)&(C[:,2]>1.0)&(C[:,2]<1.52),groupes=('body',),epais=.008)]
    s=_joint('besace',[boule_('sac',(0,0,0),.088,X.lin3,(.60,1.0,1.05),3),boule_('rabat',(.008,.006,.034),.090,X.cuirb,(.62,.95,.62),3),boule_('bouton',(.052,-.004,.002),.012,X.or_,n=2)]); s.data.transform(M.Translation((.225,.030,zc-.105))); O.append(lie(s,A['arm'],'pelvis'))
    O+=canon(A,X,X.cuirb,X.cuirb,k0=.72,d=.007)+sandales(A,X,False,X.cuirb)+bandeau_(A,X,X.bleu,z=.046,larg=.034,ep=.0060,ras=True)+visage(A,X); A['O']=O; return A
# ---- le porteur de pavois : corselet d'écailles, némès brun, hache de bronze, pavois en peau de bœuf au soleil d'or
def hache_sol(X,l=.62):
    """la hache d'armes : une lame ronde de bronze, ligaturée au manche"""
    f=[(.012,l-.20),(.060,l-.235),(.112,l-.215),(.150,l-.150),(.162,l-.085),(.150,l-.020),(.112,l+.045),(.060,l+.065),(.012,l+.030),(.040,l-.040),(.040,l-.130)]; return _joint('epee',[tube('manche',[(0,0,-.10),(.004,0,.15),(-.004,0,l*.7),(0,0,l+.075)],lambda u:.0165*(1.1-.15*u),X.bois,res=3),lame('fer',f,.022,X.lame_or,.18)]+[tube('lien',[(.019*cos(a)+.004,.019*sin(a),z) for a in np.linspace(0,2*pi,13)[:-1]],.0055,X.cuirn,ferme=True,res=1) for z in(l-.185,l-.170,l-.155,l-.005,l+.010,l+.025)]+[revolution('virole',[(.016,-.110),(.026,-.100),(.018,-.080)],X.or_,14),tube('poignee',[(0,0,z) for z in np.linspace(-.075,.075,6)],.0195,X.cuirn,res=2)])
def pavois_soleil(X):
    m=X.vache; o=ecu_soleil(X,1.16,.60,'pavois',champ=m,rond=.195); return o
def porte_pavois(X):
    matieres_soleil2(X); X.nemes2=raye_('nemes2',(.105,.034,.018),(.80,.70,.50)); A=corps_sol(X,.95,.56,'sol-soldat'); zc=A['mes']['zc']; O=peau_s(A,X); J=shendyt(A,X,bas=.580,croise=False); C_=corselet(A,X,X.ecailles_b,X.cuirn,.840); B=appui(J+[o for o in C_ if o.name.startswith('faude')]); O+=J+C_+[pan_brode(A,X,B,.500,X.b_pagne,.074,ec=.018)]+ceinture_b(A,X,d=.062,mat=X.cuirn,clous=10)+manches_ecailles(A,X,X.ecailles_m)+canon(A,X,X.bronze,k0=.48)+jambieres(A,X,X.bronze)+sandales(A,X,False,X.cuirn)+nemes_(A,X,X.nemes2,uraeus=False,sur=C_)+visage(A,X); A['outils']={'epee':hache_sol(X),'pavois':pavois_soleil(X)}; A['O']=O; return A
# ---- la frondeuse : tunique courte de lin, écharpe du camp, sac de pierres, fronde
def frondeuse(X):
    matieres_soleil2(X); A=corps_sol(X,.46,.34,'sol-archere','female',1.10); zc=A['mes']['zc']; O=peau_s(A,X,True); T=tunique_s(A,X,X.lin3,zc,X.or_,.24,.640,1.465); jette([o for o in T if o.name.split('.')[0]=='jupe']); O+=[o for o in T if _vivant(o)]; J=shendyt(A,X,bas=.660,mat=X.lin3,croise=False,amp=.060,evase=.16); O+=J+ceinture_e(A,X,appui(J),.700,larg=.090,x0=-.080)+[bande(A,'bandouliere',(0,0,1.262),SANGLE,.040,X.cuirb,.038,lambda C,D:(tors_(D)>.5)&(C[:,2]>1.0)&(C[:,2]<1.52),epais=.009)]
    s=_joint('besace',[boule_('sac',(0,0,0),.098,X.cuirb,(.62,1.05,1.0),3)]+[boule_('pierre',(x,y,.080+z),.030,X.pierre_,(1,1.1,.85),2) for x,y,z in((-.01,-.05,0),(.018,-.080,-.012),(-.02,-.015,.004),(.02,.022,-.002))]); s.data.transform(M.Translation((.232,.005,zc-.120))); O.append(lie(s,A['arm'],'pelvis'))
    c=visages.coiffure(A,X.cheveux); O+=c+bandeau_(A,X,X.bleu,[o for o in c if o.name.startswith('cheveux')],noeud=False)+canon(A,X,X.cuirb,X.cuirb,k0=.60)+lacees(A,X)+visage(A,X); A['outils']=fronde_(X); A['O']=O; return A
def _vivant(o):
    try: return bool(o.name)
    except ReferenceError: return False
# ---- le sapeur : coiffe de toile, tablier de cuir sur le torse nu, gros bras, pic de bronze
def sapeur_soleil(X):
    matieres_soleil2(X); A=corps_sol(X,1.0,.56,'sol-soldat'); zc=A['mes']['zc']; O=peau_s(A,X); J=shendyt(A,X,bas=.600,mat=X.lin3,croise=False); O+=J
    O+=[peau(A,'bavette',lambda C,D:T_ab2(C,D)&(C[:,1]<.02),X.cuirb,.030,1,.012,[((k*.135,0,1.2),(-k,0,-.16)) for k in(1,-1)]+[((0,0,1.365),(0,0,-1))],lisse=2,groupes=('helper-tights',)),*[peau(A,'tablier',lambda C,D:(C[:,2]>.30)&(C[:,1]<-.010),m,d,1,.010,[((0,0,b),(0,0,1)),((0,0,zc+.02),(0,0,-1))]+[((k*w,0,.8),(-k,0,-.10)) for k in(1,-1)],forme=jupe_(zc,.012,.05,5),groupes=('helper-skirt',)) for m,d,b,w in((X.cuirn,.026,.548,.116),(X.cuirb,.033,.566,.100))]]     # étroit et bordé de cuir noir : large, il gonflait comme un sac quand il se fend
    O+=[bande(A,'bretelle',(k*.100,0,1.42),(1,0,-.10*k),.030,X.cuirb,.014,lambda C,D:(tors_(D)>.4)&(C[:,2]>1.30)&(C[:,2]<1.60),groupes=('body',),epais=.008) for k in(1,-1)]+ceinture_b(A,X,d=serre_(A,.044),mat=X.bleu,larg=.080)+lambrequins(A,X,appui(J),(-172,-8),long_=.17,mat=X.cuirn)+canon(A,X,X.cuirn,X.bronze,k0=.50)+lacees(A,X)+khat_(A,X)+visage(A,X); x=(X.fer,X.lame); X.fer=X.bronze; X.lame=X.lame_or; A['outils']={'pic':pic_(X)}; X.fer,X.lame=x; A['O']=O; return A
# ---- l'arbalétrier : corselet de cuir clouté, camail d'écailles, coiffe rayée, arbalète aux ferrures d'or
def arbaletrier_soleil(X):
    matieres_soleil2(X); A=corps_sol(X,.80,.42,'sol-soldat'); zc=A['mes']['zc']; O=peau_s(A,X); J=shendyt(A,X,bas=.600,croise=True); C_=plastron_(A,X,X.cuirb,X.or_,1.488,zc-.02,.028); O+=J+C_; bv=arbre(C_[0]); O+=[lie(boule_('gemme',tuple(sur(bv,[(x,0,z)],.004)[0]),.0105,X.or_,(1,.7,1),2),A['arm'],'spine_02') for z in(1.15,1.225,1.30) for x in(-.105,-.035,.035,.105)]
    O+=lambrequins(A,X,appui(J),(-162,-126,-54,-18),long_=.20,mat=X.cuirb)+ceinture_e(A,X,appui(J),.640,d=.054,x0=.0,larg=.080)+manches_ecailles(A,X,rangs=((-.24,.16,.070),))+canon(A,X,X.cuirn,X.or_,k0=.46)+lacees(A,X)+nemes_(A,X,natte=False,uraeus=False,flanc=.185,long_=.15)
    cq=_joint('carquois',[boite('etui',-.050,.050,-.034,.034,-.150,.110,X.cuirn,.010),boite('cercle',-.055,.055,-.039,.039,.070,.095,X.or_,.004),boite('cercle',-.055,.055,-.039,.039,-.130,-.108,X.or_,.004)]+[tube('fut',[(x,y,.05),(x,y,.175)],.0060,X.bois,res=2) for x in(-.030,0,.030) for y in(-.014,.014)]+[objet('plume',[(x,y-.015,.125),(x,y+.015,.125),(x,y+.015,.180),(x,y-.015,.180)],[(0,1,2,3)],X.bleu,False) for x in(-.030,0,.030) for y in(-.014,.014)]); cq.data.transform(M.Translation((-.245,.030,zc-.110))@M.Rotation(rad(16),4,'X')@M.Rotation(rad(-9),4,'Y')); O.append(lie(cq,A['arm'],'pelvis'))
    s=(X.lame,X.fer,X.bois); X.lame,X.bois=X.bronze,bois_('acajou',(.115,.040,.016),.42,.40); O+=visage(A,X); A['outils']=arbalete_(X); X.lame,X.fer,X.bois=s; A['O']=O; return A
