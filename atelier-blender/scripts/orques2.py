# orques2.py : le reste de l'armée des orques. Des pièces communes (guêtres, pagne, fourrures, fer noir, crânes), puis chaque troupe :
# le gobelin, l'embrocheur, le chasseur, le perforeur, le gros-bouclier, le caillasseur, l'artificier, le briseur, le chamane, le troll.
from orques import *; from orques import nzv; from troupes_ligues import _devant; from tenues import _joint
from math import sin,cos,pi
T_ab=lambda C,D:(tors_(D)>.45)&(C[:,2]>.96)
# ---- pièces communes
import visages
from mathutils.bvhtree import BVHTree
from coiffes import Tour,foulard_,calotte_,lunettes_
from boreens_motifs import courbe as souple
def jambes_o(A,X,mat=None,guetre=True,haut=.42,poil=None,n=2200):
    """braies de peau, bottes, guêtres de fourrure lacées"""
    O=[peau(A,'braies',lambda C,D:(jambe_(D)+D['pelvis']>.5)&(C[:,2]<1.02)&(C[:,2]>.24),mat or X.peaubete,lambda Q:.012+.016*st(Q[:,2],.36,.46)*(1-st(Q[:,2],.62,.92))+plis(Q,14,.012,(1,1,.55),3.),1,0,[((0,0,.32),(0,0,1))],groupes=('helper-tights',))]+bottes_(A,X,haut-.06,X.cuirn)
    if guetre:
        p=poil or X.fourrure; b=peau(A,'guetre',lambda C,D:pied_(C,D)&(C[:,2]<haut+.18),p,lambda Q:.026+.010*st(Q[:,2],.18,.40),1,.0,[((0,0,.13),(0,0,1)),((0,0,haut),(0,0,-1))],groupes=('helper-tights',)); O+=[b,fourrure_(A,b,n,p,.050,.0075)]+[bande(A,'lacet',(0,0,z),(0,.12,1),.020,X.cuir,.050,lambda C,D:pied_(C,D)&(C[:,2]<haut+.18),epais=.010) for z in(.20,.31)]
    return O
def pagne_o(A,X,zc,mat=None,demi=.125,bas=.560,d=.030): return [peau(A,'pagne',lambda C,D:(C[:,2]>.36)&(np.abs(C[:,0])<demi),mat or X.teint,d,1,.008,[((0,0,bas),(0,0,1)),((0,0,zc+.01),(0,0,-1))],forme=jupe_(zc,.040,.10,7,.42),groupes=('helper-skirt',))]
def hanches_o(A,X,zc,poil,bas=.760,n=2600,l=.060,d=.040):
    h=peau(A,'hanches',lambda C,D:(C[:,2]>.5)&(np.abs(C[:,0])>.085),poil,d,1,.0,[((0,0,bas),(0,0,1)),((0,0,zc+.02),(0,0,-1))],forme=jupe_(zc,.030,.12),groupes=('helper-skirt',)); return [h,fourrure_(A,h,n,poil,l,.0085,leve=.42)]
def ceinture_o(A,X,zc,trophee=1.,larg=.095,d=.044,clous=True):
    O=[bande(A,'ceinture',(0,0,zc+.015),(0,.10,1),larg,X.cuirn,d,lambda C,D:(C[:,2]>.80)&(C[:,2]<1.28)&(np.abs(C[:,0])<.36),epais=.016)]; c=O[0]; yb=_devant(c,zc+.01)
    if trophee: O.append(lie(pose_(_joint('trophee',crane_(X,1.05*trophee)),M.Translation((0,yb-.018,zc+.010))),A['arm'],'pelvis'))
    if clous:
        for a in(-.62,-.38,.38,.62): x=.235*sin(a*1.6); O.append(lie(boule_('clou',(x,_devant(c,zc+.015,x)-.004,zc+.015),.017,X.ferbrut,(1,.7,1),2),A['arm'],'pelvis'))
    return O
def col_o(A,X,poil,n=3200,l=.060,bas=1.395,dos=1.345,larg=.255,fond=None):
    c=peau(A,'col',lambda C,D:(tors_(D)+D['upperarm_l']+D['upperarm_r']>.4)&(C[:,2]>bas-.12)&(D['head']<.2),fond or X.fondpoil,lambda Q:.028+plis(Q,17,.014,(1,1,1),7.),1,.012,[((0,0,bas),(0,-.30,1),lambda q:q.y<.02),((0,0,dos),(0,.25,1),lambda q:q.y>=.02),((0,0,1.500),(0,-.55,-1))]+[((k*larg,0,1.40),(-k,0,.30)) for k in(1,-1)],lisse=2,groupes=('helper-tights',)); return [c,fourrure_(A,c,n,poil,l,.0085,(0,-.1,-1),.45,gravite=.55)]
def spalle_o(A,X,c='l',mat=None,bord=None,pointes=3,plaques=((-.16,.26,.060),(.18,.48,.050))):
    """une épaulière de lames qui se chevauchent, hérissée"""
    mat,bord=mat or X.ferbrut,bord or X.fil; B=A['B']; O=[]; a,b=np.array(B['upperarm_'+c][0]),np.array(B['upperarm_'+c][1]); d=(b-a)/np.linalg.norm(b-a); l=np.linalg.norm(b-a); g=lambda C,D:D['upperarm_'+c]+D['clavicle_'+c]>.35
    for k0,k1,e in plaques: O+=[bande(A,'spalliere',a+d*l*(k0+k1)/2,d,l*(k1-k0),mat,e,g,groupes=('helper-tights',),epais=.014,lisse=2),bande(A,'jonc',a+d*l*(k1-.02),d,.016,bord,e+.005,g,groupes=('helper-tights',),epais=.008,lisse=2)]
    n=nzv(np.cross(np.cross(d,P3(0,0,1)),d))
    for t,y in((.02,-.055),(.02,.055),(.20,0),(.34,-.03),(.34,.05))[:pointes]: O.append(lie(pointe(a+d*l*t+n*.115+P3(0,y,0),n+d*.25+P3(0,y*3,0),.105,.021,bord),A['arm'],'upperarm_'+c))
    return O
def griffes_o(A,X,mat=None,k0=.30,k1=.93,fer=None,pics=True):
    O=brassards(A,X,k0,k1,mat or X.cuirn,.014,fer or X.ferbrut)
    if pics:
        for c in 'lr':
            p,e,l=avantbras(A,c,k0,k1); s=1 if c=='l' else -1; de=nzv(P3(s,-.2,.5)-e*(P3(s,-.2,.5)@e)); O+=[lie(pointe(p+e*l*t+de*.048,de,.050,.014,X.fil),A['arm'],'lowerarm_'+c) for t in(-.28,.0,.28)]
    return O
def gilet_o(A,X,mat,d=.020,bas=.98,ouvert=False,larg=.190,col=1.490,creux=-.42):
    c=[((k*larg,0,1.36),(-k,0,.10)) for k in(1,-1)]+[((0,0,col),(0,creux,-1))]
    if ouvert: c+=[((k*.012,0,1.30),(k*.86,0,.36),(lambda k:lambda q:q.x*k>-.0 and q.y<.02)(k)) for k in(1,-1)][:0]
    return [peau(A,'gilet',lambda C,D:(tors_(D)>.45)&(C[:,2]>bas),mat,lambda Q:d+plis(Q,14,.012,(1,1,.6)),1,.010,c,groupes=('helper-tights',))]
def crete_o(A,X,mat,n=380,l=.092,larg=.022,leve=.8):
    if 'vis' in A: return visages.crete_ref(A,poil_('crete',(.0085,.0080,.0078)) if mat is X.noirci else mat,l/.092)
    q=mesures_tete(A); zt=A['P'][A['I']['body'],2].max(); yf=A['P'][A['I']['helper-l-eye']].mean(0)[1]; z_=lambda C:(np.abs(C[:,0])<larg)&(C[:,2]>zt-.100)&(C[:,1]>yf+.050); fin=bool(os.environ.get('PORTRAIT')); p,n_=crane(A,n*3 if fin else n,z_,2)
    return [meches(A,'crete',p-n_*.004,n_*leve+np.array([0,.55,.35]),mat,l,.0052 if fin else .0080,gravite=.35),peau(A,'calotte',lambda C,D:(D['head']>.8)&z_(C),mat,.004)]
def queue_vraie(A,X,mat,l=.26,n=170):
    """les mêmes, cheveu par cheveu : tirés sur le crâne, serrés dans un anneau d'os, puis lâchés sur la nuque en mèches torsadées"""
    from visages import touffe,brins,FIN,normales; t=Tour(A,-6); P=A['P']; F=[f for g,f in A['F'] if g=='body']; bv=BVHTree.FromPolygons([V(p) for p in P],F); R=np.random.default_rng(5); I=t.T; zq=t.zt-.030; ry=t.peau(pi/2,zq); nq=np.array(I@V((0,ry+.014,zq))); O=[]; m=mat if mat is not X.noirci else poil_('crin-orque',(.0105,.0095,.0090))
    def dehors(p,d):
        h=bv.find_nearest(V(p)); k=(V(p)-h[0]).dot(h[1]); return np.array(h[0]+h[1]*d) if k<d else np.array(p)
    for i in range(130 if FIN else 90):   # le crâne
        a=R.uniform(0,2*pi); av=max(0,-sin(a)); z0=zq-R.uniform(.004,.030+.030*(1-av)); p=np.array(I@V((cos(a)*t.peau(a,z0),sin(a)*t.peau(a,z0),z0))); G=[dehors(p*(1-u)+nq*u+P3(0,0,.010*sin(pi*u)),.0035+.0030*sin(pi*u)) for u in np.linspace(0,1,16)]; G[-1]=nq+R.normal(0,.0035,3); O+=touffe(G,R,40 if FIN else 9,.0060,.00042 if FIN else .0013,serre=.30,folie=.0006,teinte=.3)
    k=max(14,n//8)
    for i in range(k):   # la queue
        a=2*pi*i/k; q=nq+P3(cos(a)*.010,.004,sin(a)*.010); d=np.array([cos(a)*.42+R.normal(0,.10),.95,.42+.30*sin(a)]); G=[]; lg=l*R.uniform(.72,1.12)
        for j in range(16): G.append(q.copy()); d=d+np.array([0,-.030,-.155]); d/=np.linalg.norm(d); q=dehors(q+d*lg/15,.010+.018*R.random())
        O+=touffe(G,R,70 if FIN else 12,.0052,.00045 if FIN else .0016,serre=.45,folie=.0018,fous=.06,teinte=.35)
    b=_joint('bague',[revolution('b',[(.017,-.013),(.0225,-.010),(.0235,0),(.0225,.010),(.017,.013)],getattr(X,'osv',X.ivoire),20)]); b.data.transform(M.Translation(V(nq))@M.Rotation(rad(-62),4,'X')); A['coiffe']=A.get('coiffe') or None
    if A['coiffe'] is None: A.pop('coiffe')
    return [brins(A,'queue',O,m),lie(b,A['arm'],'head')]
def queue_o(A,X,mat,n=170,l=.26):
    """les cheveux ramenés en une longue queue serrée d'os"""
    if 'vis' in A: return queue_vraie(A,X,mat,l,n)
    q=mesures_tete(A); R=random.Random(5); y=q['cy']+q['ry']*.86; z=q['zt']-.020; ra=[(R.gauss(0,.012),y+R.gauss(0,.008),z+R.gauss(0,.010)) for _ in range(n*(3 if os.environ.get('PORTRAIT') else 1))]; O=[meches(A,'queue',ra,[(R.gauss(0,.16),.70+R.gauss(0,.10),.45) for _ in ra],mat,l,.0085,gravite=.62)]
    b=_joint('bague',[revolution('b',[(.020,-.020),(.028,-.012),(.028,.012),(.020,.020)],X.ivoire,14)]); b.data.transform(M.Translation((0,y+.018,z+.012))@M.Rotation(rad(-58),4,'X')); O.append(lie(b,A['arm'],'head')); z_=lambda C:(C[:,2]>q['zt']-.055)|((C[:,1]>q['cy'])&(C[:,2]>q['yeux']+.010)); p,nn=crane(A,420,z_,3); d=np.array([0,y,z])-p; d-=nn*(d*nn).sum(1,keepdims=True); d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-6); O+=[meches(A,'cheveux',p+nn*.002,d+nn*.10,mat,.070,.0085,gravite=.05,fou=.05),peau(A,'calotte',lambda C,D:(D['head']>.8)&z_(C),mat,.004)]; return O
def cornes_o(A,X,l=.30,r=.030,ecart=.94,z=.052,ouvre=1.,monte=.35,courbe=1.1,y=0.,mat=None,pts=None):
    """deux grandes cornes de chaque côté du casque : elles sortent, montent, puis rentrent"""
    q=mesures_tete(A); O=[]
    for s in(1,-1):
        b=P3(s*(q['x']+.012)*ecart,q['cy']+y,q['yeux']+z); P=pts or[(0,0,0),(.34,.02,.03),(.66,-.02,.20),(.80,-.10,.48),(.74,-.20,.78)]; P=[tuple(b+P3(s*x*l*ouvre,yy*l,zz*l*(1+monte))) for x,yy,zz in P]; P=[tuple(x) for x in souple(P,14)]; O.append(lie(maille(tube('corne',P,lambda u:r*(1.05-.98*u**1.15)*(1+.05*sin(u*60)*(u<.75)),mat or X.ivoire,res=5)),A['arm'],'head')); O.append(lie(maille(tube('bague',[tuple(b+P3(s*.030,r*1.12*cos(a),r*1.12*sin(a)+.004)) for a in np.linspace(0,2*pi,15)[:-1]],.0075,X.ferbrut,ferme=True,res=2)),A['arm'],'head'))
    return O
def criniere_(A,X,mat,l=.21,n=260):
    """les cheveux qui sortent de dessous le crâne porté en casque et tombent sur la nuque"""
    import tenues
    if not (tenues.DROIT and 'vis' in A): return queue_o(A,X,mat,120,l+.02)[:1]
    q=mesures_tete(A); fin=bool(os.environ.get('PORTRAIT')); R=random.Random(9); p,nn=crane(A,n*(5 if fin else 1),lambda C:(C[:,1]>q['cy']+.030)&(C[:,2]<q['yeux']+.004)&(C[:,2]>q['yeux']-.075),2); d=nn*.22+np.array([[-1.6*x+R.gauss(0,.10),.05+R.gauss(0,.07),-1.] for x in p[:,0]]); return [meches(A,'cheveux',p-nn*.002,d,mat,l,.0042 if fin else .0095,gravite=.55)]
def coiffe_crane(A,X,e=1.,cornes=None,recul=.014,haut=.0):
    """le crâne d'une bête porté en casque : la boîte sur la tête, les orbites au-dessus des yeux de l'orque, les crocs sur le front"""
    q=mesures_tete(A); import tenues
    if tenues.DROIT and 'vis' in A:   # le vrai crâne, évidé à la forme de la tête
        # il descend jusqu'aux tempes : la boîte coiffe la tête (un doigt d'os au-dessus), les orbites sur le front, les pommettes le long des oreilles ; il bascule en arrière pour que la gueule fasse visière au ras des sourcils
        import os_bete; t=Tour(A,0); inc=25.; lx=max(t.rayon(a_,z_) for a_ in (0,pi) for z_ in(.045,.075)); rf,rb=max(t.rayon(-pi/2,z_) for z_ in(.035,.06)),max(t.rayon(pi/2,z_) for z_ in(.0,.04)); ly=(rf+rb)/2; k=max((lx+.016)/.385,(ly+.018)/.46); zc=t.zt+.018-.33*k; ha=t.zt-zc+.005
        O=os_bete.crane_bete(X.osv,X.cornev,k,cornes if isinstance(cornes,(int,float)) and cornes else (.8 if cornes else 0),((0,-.24,.40),((lx+.004)/k,(ly+.006)/k,ha/k),inc),'casque%.3f'%k,incline=rad(-inc),museau=.62,crocs=.85)
        v=V((0,(rb-rf)/2,zc))-M.Rotation(rad(-inc),3,'X')@V((0,.24*k,.40*k)); [o.data.transform(M.Translation(v)) for o in O]; y_=q['yeux']; O=[lie(o,A['arm'],'head') for o in t.pose(O)]
        return O+[peau(A,'calotte',lambda C,D:(D['head']>.8)&(C[:,2]>y_+.052),X.cuirn,.0035)]   # une calotte de cuir dessous : on ne voit pas la peau par les orbites
    Rx,Ry=q['x']+.022,q['ry']+.024; h=q['zt']-q['yeux']+.010; n=40; os_=X.ivoire; X.ivoire=ivoire_('vieil_os',(.47,.385,.245)); pr=[(-.030,1.02),(.0,1.05),(h*.30,1.06),(h*.55,.98),(h*.78,.76),(h*.93,.46),(h*1.0,.15),(h*1.02,.004)]
    def pt(z,r,j): a=2*pi*j/n-pi/2; av=max(0,-sin(a)); return (Rx*r*cos(a)*(1-.10*av),Ry*r*sin(a)*(1+.16*av**3*(1-z/h*.6)),z+(.030*av**2 if z<.01 else 0))
    vs=[pt(z,r,j) for z,r in pr for j in range(n)]; o=objet('timbre',vs,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(pr)-1) for j in range(n)],X.ivoire); m=o.modifiers.new('e','SOLIDIFY'); m.thickness=.014; m.offset=1; cs=[maille(o)]
    g=[]; k=13   # le museau, qui avance en auvent au-dessus du front
    for i in range(7):
        t=i/6; w=Rx*.62*(1-.42*t**1.5); g.append([(w*cos(a),-(Ry*1.02+.120*e*t),h*.40-.050*t+.052*(1-.45*t)*sin(a)) for a in np.linspace(-.10,pi+.10,k)])
    mu=grille('museau',g,X.ivoire,False); m=mu.modifiers.new('e','SOLIDIFY'); m.thickness=.012; cs.append(maille(mu)); f=-(Ry*1.02+.120*e)
    for s in(1,-1):
        cs+=[boule_('orbite',(s*Rx*.50,-Ry*1.02,h*.62),.030*e,X.noir_,(1.0,.8,.85),2),tube('arcade',[(s*Rx*.16,-Ry*1.13,h*.70),(s*Rx*.50,-Ry*1.12,h*.86),(s*Rx*.86,-Ry*.86,h*.72)],.0115,X.ivoire,res=2),boule_('narine',(s*.016,f+.004,h*.40+.004),.010,X.noir_,(1,.6,1.2),1)]
        for i in range(4): t=.35+.65*i/3; w=Rx*.62*(1-.42*t**1.5); cs.append(pointe((s*w*.96,-(Ry*1.02+.120*e*t)+.006,h*.40-.050*t),(0,-.10,-1),(.030 if i<3 else .062)*e,.0075 if i<3 else .0115,X.ivoire,.0))
    o=_joint('crane',cs); o.data.transform(M.Translation((0,q['cy']+recul,q['yeux']+.034+haut))@M.Rotation(rad(-15),4,'X')); X.ivoire=os_; return [lie(o,A['arm'],'head')]+(cornes_o(A,X,**cornes) if cornes else [])
def plumes_o(A,X,pts,os_='head',mats=None,l=.20,w=.022):
    """des plumes : (x,y,z),(dx,dy,dz)"""
    O=[]; mats=mats or(X.bleu,X.plume)
    for i,(p,d) in enumerate(pts):
        p,d=np.array(p,float),nzv(d); u=nzv(np.cross(d,P3(0,1,.2))); k=l*(1-.12*(i%3)); vs=[];n=8
        for j in range(n): t=j/(n-1); q=p+d*k*t+P3(0,.10*k*t*t,-.04*k*t*t); b=w*sin(pi*min(1,.10+.92*t))**.7*(1-.25*t); vs+=[tuple(q-u*b),tuple(q+P3(0,.004,0)),tuple(q+u*b)]
        f=objet('plume',vs,[(3*j+a,3*j+a+1,3*j+a+4,3*j+a+3) for j in range(n-1) for a in(0,1)],mats[i%len(mats)]); m=f.modifiers.new('e','SOLIDIFY'); m.thickness=.004; O.append(lie(maille(f),A['arm'],os_))
    return O
def colliers_o(A,X,z=1.40,n=9,r=.115,dents=True,os_='spine_03',prof=.115,pend=.10):
    """un collier de crocs"""
    P=[(r*cos(a),-.004+prof*sin(a),z+.055-pend*max(0,-sin(a))**1.5) for a in np.linspace(0,2*pi,33)[:-1]]; O=[lie(maille(tube('collier',P,.0070,X.cuirn,ferme=True,res=2)),A['arm'],os_)]
    if dents:
        for i in range(n): a=-pi/2+(i-(n-1)/2)*.24; O.append(lie(pointe((r*1.02*cos(a),-.006+prof*1.04*sin(a),z+.052-pend*max(0,-sin(a))**1.5),(cos(a)*.15,-.10,-1),.050 if i%2==0 else .036,.0115,X.ivoire),A['arm'],os_))
    return O
def bandes_bras(A,X,c,k,mat,larg=.036,d=.012): B=A['B']; a,b=np.array(B['upperarm_'+c][0]),np.array(B['upperarm_'+c][1]); return [bande(A,'bracelet',a*(1-k)+b*k,b-a,larg,mat,d,lambda C,D:D['upperarm_'+c]>.5,groupes=('body',),epais=.010)]
def peau_o(A,X,tout=False): return [peau(A,'peau',(lambda C,D:C[:,2]>-1) if tout else (lambda C,D:(D['head']+D['neck_01']>.3)|(mains_(D)>.30)|(tors_(D)+bras_(D)>.30)&(C[:,2]>.96)),X.vert,sub=2)]
def sac_o(X,p,r,mat,A,os_='pelvis',ech=(.62,1.05,1.)): return lie(boule_('sac',p,r,mat,ech,3),A['arm'],os_)
def tete_bestiaire(X): X.or_=X.fil   # les orques n'ont pas d'or : leurs ferrures sont de fer
# ---- le corps du gobelin : petit, sec, de grandes oreilles, un long nez, la peau plus claire et plus jaune
OREILLES_G=deux('ears/*-ear-scale-incr',1.5)+deux('ears/*-ear-scale-horiz-incr',1.0) if 0 else deux('ears/*-ear-scale-incr',1.4)+deux('ears/*-ear-shape-pointed',.9)+deux('ears/*-ear-wing-incr',.8)
def corps_gobelin(X,guerre=True,c=(.150,.215,.040),ref='gobelin'):
    A=corps_orque(X,.34,.26,.28,.62,1.36,1.42,ref=ref,autres=OREILLES_G+[('nose/nose-scale-vert-incr',.9),('nose/nose-hump-incr',1.1),('nose/nose-point-down',1.),('chin/chin-width-decr',.8)]); e=A['P'][A['I']['helper-l-eye']].mean(0); X.vert=peau_orque('peau_gobelin',c,(.30,.33,.12),(.050,.085,.020),(e[2]-.004,e[1]+.050) if guerre and 'vis' not in A else None)
    if 'vis' in A: X.vert=visages.peau_ref(peau_orque('peau_gobelin',(c[0]*1.14,c[1]*.76,c[2]*1.12),(.240,.231,.090),(.064,.066,.020)),A); X.ivoire_v=ivoire_('ivoire_v',(.50,.36,.17))
    return A
def oreilles_o(A,X,l=.150,mat=None):
    """de longues oreilles en feuille, qui partent de côté : ce qu'on voit de loin"""
    if 'vis' in A: return []   # la tête de l'image a ses propres oreilles
    q=mesures_tete(A); O=[]
    for s in(1,-1):
        G=[]; b=P3(s*q['x']*.90,q['cy']+.004,q['yeux']+.006); n,m=12,9
        for i in range(n):
            t=i/(n-1); c=b+P3(s*l*t,.055*t*t*l/.15,.070*t**1.3*l/.15); w=.040*(1-t)**.65*(1-.35*(1-t)**6)+.002; G.append([tuple(c+P3(-s*.012*abs(u)*(1-t),-.020*(1-u*u)*(1-t)*-1+.006*u,w*u)) for u in np.linspace(-1,1,m)])
        o=grille('oreille',G,mat or X.vert,False); e=o.modifiers.new('e','SOLIDIFY'); e.thickness=.009; e.offset=0; sb=o.modifiers.new('s','SUBSURF'); sb.levels=sb.render_levels=1; O.append(lie(maille(o),A['arm'],'head'))
    return O
def gobelin(X):
    """l'ouvrier : tablier du camp, capuche rejetée, sac de peau, une dague à la ceinture"""
    matieres_orques(X); A=corps_gobelin(X); arm=A['arm']; zc=1.010; q=mesures_tete(A); O=peau_o(A,X,True)+oreilles_o(A,X)+visage_orque(A,X,.55,True,False)
    O+=gilet_o(A,X,X.peaubete,.018,.97,larg=.200,col=1.470); O.append(bande(A,'surpiqure',(0,0,1.02),(0,0,1),.020,X.cuir,.034,T_ab,epais=.006))
    O.append(peau(A,'jupe',lambda C,D:C[:,2]>.5,X.peaubete,.018,1,.008,[((0,0,.690),(0,0,1)),((0,0,zc+.02),(0,0,-1))],forme=jupe_(zc,.055,.14,9),groupes=('helper-skirt',))); O+=pagne_o(A,X,zc,X.teint,.115,.560,.034)
    O.append(peau(A,'bavette',lambda C,D:T_ab(C,D)&(C[:,1]<.02),X.teint,.036,1,.010,[((k*.115,0,1.2),(-k,0,-.10)) for k in(1,-1)]+[((0,0,1.330),(0,0,-1))],lisse=2,groupes=('helper-tights',)))
    O+=ceinture_o(A,X,zc,0,.062,.040,False); O.append(sac_o(X,(.215,-.030,zc-.110),.078,X.cuir,A)); O.append(sac_o(X,(-.205,-.050,zc-.095),.052,X.cuirn,A))
    O+=foulard_(A,X,X.teint)
    O+=[bande(A,'bande-jambe',(0,0,z),(0,s*.25,1),.034,X.corde,.010,lambda C,D:pied_(C,D)&(C[:,2]<.50)&(C[:,2]>.05),groupes=('body',),epais=.006) for z,s in((.14,1),(.20,-1),(.26,1),(.32,-1))]
    O+=brassards(A,X,.46,.93,X.cuirn,.012,X.ferbrut); O+=crete_o(A,X,X.noirci,150,.075,.014) if 'vis' not in A else []; A['O']=O; return A
def caillasseur(X):
    """un gobelin à la fronde, une marmite de fer sur la tête"""
    matieres_orques(X); A=corps_gobelin(X); arm=A['arm']; zc=1.010; q=mesures_tete(A); O=peau_o(A,X,True)+oreilles_o(A,X,.165)+visage_orque(A,X,.55,False,False)
    O+=gilet_o(A,X,X.teint,.020,.97,larg=.215,col=1.470); O+=hanches_o(A,X,zc,X.loup,.780,2200,.050,.030)+pagne_o(A,X,zc,X.teint,.115,.600,.034)+ceinture_o(A,X,zc,0,.066,.044,False)
    O.append(bande(A,'bandouliere',(0,0,1.250),(.80,0,.60),.050,X.cuir,.034,lambda C,D:(tors_(D)+D['upperarm_l']+D['upperarm_r']>.40)&(C[:,2]>.98)&(np.abs(C[:,0])<.23),epais=.010))
    X.pierre_=m_uni('caillou',(.30,.285,.26),.8,0,.35,9); sac=_joint('besace',[boule_('sac',(0,0,0),.118,X.cuir,(.66,1.05,1.0),3),boule_('rabat',(.010,.012,.034),.121,X.cuirn,(.66,.92,.66),3)]+[boule_('caillou',(x,y,.098+z),.038,X.pierre_,(1.1,.9,.8),1) for x,y,z in((-.01,-.05,0),(.018,-.080,-.016),(-.02,-.02,.006),(.02,.03,-.006))]); sac.data.transform(M.Translation((.250,.0,zc-.125))); O.append(lie(sac,arm,'pelvis'))
    O+=[bande(A,'bande-jambe',(0,0,z),(0,s*.25,1),.034,X.cuir,.010,lambda C,D:pied_(C,D)&(C[:,2]<.50)&(C[:,2]>.05),groupes=('body',),epais=.006) for z,s in((.14,1),(.20,-1),(.26,1),(.32,-1))]; O+=brassards(A,X,.52,.93,X.cuirn,.012)+bandes_bras(A,X,'l',.55,X.ferbrut)
    # la marmite, renversée sur la tête, son anse sous le menton
    if 'vis' in A: q['x']=.098; q['ry']=min(q['ry'],.128); q['yeux']+=.030   # la marmite pose sur le crâne, au-dessus des oreilles
    Rx=max(q['x'],q['ry']*.92)+.034; z0=q['yeux']+.050; h=q['zt']-z0+.045; cs=[revolution('marmite',[(1.10,-.012),(1.14,.0),(1.10,.014),(1.0,.022),(1.03,h*.30),(1.02,h*.62),(.90,h*.86),(.62,h*.985),(.25,h*1.01),(.001,h*1.01)],X.ferbrut,40,(Rx,Rx*1.04)),tube('anse',[(Rx*1.10*cos(a),-.010,-.225*abs(sin(a))) for a in np.linspace(pi,2*pi,17)],.0065,X.fil,res=2)]+[tube('pied',[(Rx*.62*cos(a),Rx*.62*sin(a),h*.94),(Rx*.72*cos(a),Rx*.72*sin(a),h*1.02+.040)],lambda u:.013*(1.1-.4*u),X.ferbrut,res=2) for a in(.6,.6+2*pi/3,.6+4*pi/3)]+[boule_('rivet',(s*Rx*1.08,-.010,.012),.014,X.fil,n=1) for s in(-1,1)]
    o=_joint('marmite',cs); o.data.transform(M.Translation((0,q['cy']+.008,z0))@M.Rotation(rad(-15),4,'X')@M.Rotation(rad(5),4,'Y')); O.append(lie(o,arm,'head')); A['outils']=fronde_(X); A['O']=O; return A
def artificier(X):
    """un gobelin sapeur : lunettes de cuivre, bonnet de cuir, tonnelet de poudre au dos, grosse pioche"""
    matieres_orques(X); A=corps_gobelin(X,False,(.135,.205,.050)); arm=A['arm']; zc=1.010; q=mesures_tete(A); O=peau_o(A,X)+oreilles_o(A,X,.150)+visage_orque(A,X,.55,True,False)
    O+=jambes_o(A,X,X.cuir,False,.40)+gilet_o(A,X,X.teint,.020,.97,larg=.205,col=1.500); O+=manches_(A,X.teint,.55,.022,None,1.50)
    O.append(peau(A,'bavette',lambda C,D:T_ab(C,D)&(C[:,1]<.02),X.cuirn,.036,1,.012,[((k*.150,0,1.2),(-k,0,-.14)) for k in(1,-1)]+[((0,0,1.370),(0,0,-1))],lisse=2,groupes=('helper-tights',)))
    O.append(peau(A,'tablier',lambda C,D:(C[:,2]>.30)&(C[:,1]<-.010),X.cuirn,.044,1,.012,[((0,0,.560),(0,0,1)),((0,0,zc+.02),(0,0,-1))]+[((k*.150,0,.8),(-k,0,-.06)) for k in(1,-1)],forme=jupe_(zc,.040,.10,8),groupes=('helper-skirt',))); O.append(peau(A,'jupe',lambda C,D:C[:,2]>.5,X.teint,.020,1,.008,[((0,0,.735),(0,0,1)),((0,0,zc+.02),(0,0,-1))],forme=jupe_(zc,.045,.12,8),groupes=('helper-skirt',))); O+=ceinture_o(A,X,zc,0,.070,.056,False)
    for s in(1,-1): n=nzv([s*.86,0,.51]); O.append(peau(A,'bretelle',T_ab,X.cuir,.040,1,.010,[(P3(0,0,1.290)-n*.024,n),(P3(0,0,1.290)+n*.024,-n)],lisse=1,groupes=('helper-tights',)))
    # le tonnelet : douves, cercles de fer, mèche allumée
    t=_joint('tonnelet',[revolution('douves',[(.001,-.150),(.082,-.150),(.100,-.090),(.108,0),(.100,.090),(.082,.150),(.001,.150)],X.bois,24)]+[revolution('cercle',[(r,z-.013),(r+.008,z-.011),(r+.008,z+.011),(r,z+.013)],X.ferbrut,24) for r,z in((.092,-.120),(.107,-.045),(.107,.045),(.092,.120))]+[tube('meche',[(0,0,.150),(.012,-.010,.185),(-.010,-.020,.215),(.014,-.012,.245)],.0065,X.corde,res=2),boule_('braise',(.014,-.012,.250),.013,m_uni('braise',(1.,.30,.03),.4,0,4.),n=2)]); t.data.transform(M.Translation((0,.225,1.245))@M.Rotation(rad(10),4,'Y')@M.Rotation(rad(8),4,'X')); O.append(lie(t,arm,'spine_03'))
    for x,y in((.205,-.095),(-.215,-.080)):   # deux grenades rondes à la ceinture
        g=_joint('grenade',[boule_('g',(0,0,0),.050,X.ferbrut,n=3),revolution('col',[(.014,.044),(.018,.056),(.012,.060)],X.fil,12),tube('m',[(0,0,.058),(.008,0,.085),(-.004,0,.105)],.005,X.corde,res=1)]); g.data.transform(M.Translation((x,y,zc-.095))); O.append(lie(g,arm,'pelvis'))
    # bonnet de cuir et lunettes
    bo=calotte_(A,X,X.cuir,.046,-12,.008,X.cuirn); O+=bo+lunettes_(A,X,X.cuirn,X.bronze,m_uni('verre',(.02,.16,.20),.08,0,.25),.062,-8,.030,.041,bo)
    O.append(peau(A,'gants',lambda C,D:mains_(D)>.30,X.cuirn,.0060,1)); O+=brassards(A,X,.42,.95,X.cuir,.014,X.ferbrut); x=X.fer; X.fer=X.ferbrut; A['outils']={'pic':pic_(X)}; X.fer=x; A['O']=O; return A
# ---- les armes
def lance_orque(X,l=2.20):
    """une hampe tordue, un fer dentelé, une gueule d'os, deux lanières du camp"""
    f=[(-.004,l-.34),(-.030,l-.33),(-.058,l-.28),(-.030,l-.27),(-.044,l-.20),(-.074,l-.175),(-.032,l-.155),(-.028,l-.08),(0,l),(.028,l-.08),(.032,l-.155),(.074,l-.175),(.044,l-.20),(.030,l-.27),(.058,l-.28),(.030,l-.33),(.004,l-.34)]; O=[tube('hampe',[(.010*sin(z*4),.008*sin(z*5+1),z) for z in np.linspace(.0,l-.30,14)],lambda u:.0185+.0015*sin(u*30),X.bois2,res=3),lame('fer',f,.022,X.ferbrut,.55),lame('fil',[(x*.62,l-.17+(z-(l-.17))*.80) for x,z in f],.028,X.fil,.4),pointe((0,0,.03),(0,0,-1),.090,.020,X.ferbrut)]
    O+=[tube('ligature',[(.026*cos(a),.026*sin(a),l-.42+.10*a/(2*pi*7)) for a in np.linspace(0,2*pi*7,70)],.0070,X.cuir,res=1),tube('poignee',[(.010*sin(z*4),.008*sin(z*5+1),z) for z in np.linspace(.86,1.20,8)],lambda u:.0225+.002*sin(u*60),X.cuirn,res=3)]+[pointe((s*.018,0,l-.40),(s*.8,0,-.55),.080,.013,X.ivoire,.3) for s in(-1,1)]
    for k,(a,b) in enumerate(((.5,.36),(2.7,.30))):   # les lanières
        g=[[(.022*cos(a)+(.030*t+.020*sin(t*6+k))*cos(a)+e*.020*(1-.4*t)*sin(a),.022*sin(a)+(.030*t+.020*sin(t*6+k))*sin(a)-e*.020*(1-.4*t)*cos(a),l-.40-b*t) for e in(-1,0,1)] for t in np.linspace(0,1,8)]; o=grille('laniere',g,X.bleu,False); e=o.modifiers.new('e','SOLIDIFY'); e.thickness=.005; O.append(maille(o))
    return _joint('lance',O)
def arc_orque(X):
    """l'arc de corne : les mêmes branches, en corne sombre, avec deux pointes d'os au bout"""
    a,b,c=X.if_,X.or_,X.cordelette; X.if_=X.corne; X.or_=X.ivoire; O=arc_(X); X.if_,X.or_,X.cordelette=a,b,c; return O
def pavois_orque(X):
    """une porte arrachée : planches, ferrures, pointes ; un crâne cornu au milieu, trois griffures du camp"""
    b,h,w,r=PAV; f=lambda y,d=0.:((r+d)*sin(y/r),(r+d)*cos(y/r)-r); R=random.Random(7); O=[]; n=6
    for i in range(n):
        y0,y1=-w+2*w*i/n+.004,-w+2*w*(i+1)/n-.004; hh=h+R.uniform(-.03,.09); bb=b+R.uniform(0,.05); g=[[(bb+(hh-bb)*t+(.05*(1-abs(2*v-1)) if t==1 else 0),*f(y0+(y1-y0)*v,.004)) for v in(0,.5,1)] for t in np.linspace(0,1,8)]; o=grille('planche',g,X.bois if i%2 else X.bois2,False); e=o.modifiers.new('e','SOLIDIFY'); e.thickness=.034; e.offset=0; O.append(maille(o))
    P=lambda x,d=.030:[(x+.006*sin(k*3),*f(y,d)) for k,y in enumerate(np.linspace(-w*1.02,w*1.02,11))]
    for x in(b+.16,(b+h)/2+.02,h-.10):
        g=[[(x+e,y,z) for e in(-.030,-.012,.012,.030)] for _,y,z in P(x,.026)]; o=grille('ferrure',g,X.ferbrut,False); e=o.modifiers.new('e','SOLIDIFY'); e.thickness=.012; O.append(maille(o)); O+=[boule_('clou',(x,*f(y,.036)),.0145,X.fil,(1,1,.8),1) for y in np.linspace(-w*.88,w*.88,5)]
    for y in(-.20,.20): p=f(y,.036); O+=[pointe((x,*p),(0,sin(y/r),cos(y/r)),.085,.019,X.fil) for x in(b+.16,h-.10)]
    k=_joint('crane',crane_(X,2.15)); k.data.transform(M.Translation(((b+h)/2+.03,0,.072))@M(((0,0,1,0),(1,0,0,0),(0,-1,0,0),(0,0,0,1)))@M.Rotation(rad(18),4,'X')); O.append(k)
    for i,y in enumerate((-.17,-.10,.13)):   # la griffure peinte
        g=[]
        for t in np.linspace(0,1,9): x=b+.24+.42*t; e=.026*sin(pi*min(1,.12+t*.95))**.7; yy=y+.05*sin(t*2)+.03*(1-t); g.append([(x,*f(yy-e,.030)),(x,*f(yy+e,.030))])
        O.append(grille('griffe',g,X.peint,False))
    for x in((b+h)/2-.30,(b+h)/2+.24): O.append(tube('traverse',[(x,(r-.030)*sin(a),(r-.030)*cos(a)-r) for a in np.linspace(-w/r*.92,w/r*.92,9)],.018,X.bois2,res=2))
    O.append(tube('poignee',[(-.085,0,-.020),(-.070,0,-.058),(.070,0,-.058),(.085,0,-.020)],.014,X.cuirn,res=2)); return _joint('pavois',O)
def hache_orque(X,l=1.12):
    """la grande hache : 0 au bout du manche, Z vers le fer ; un croissant ébréché vers +X, un bec derrière"""
    c=[(.020,l-.30),(.075,l-.285),(.150,l-.345),(.215,l-.430),(.270,l-.330),(.292,l-.200),(.285,l-.080),(.250,l+.060),(.205,l+.125),(.150,l+.030),(.080,l-.030),(.020,l-.040)]; f=[(.205,l-.455),(.238,l-.415),(.285,l-.330),(.300,l-.270),(.286,l-.255),(.312,l-.200),(.306,l-.110),(.290,l-.095),(.298,l-.060),(.268,l+.065),(.215,l+.150),(.200,l+.120),(.240,l+.030),(.262,l-.090),(.262,l-.210),(.240,l-.330)]
    O=[tube('manche',[(.014*sin(z*4),0,z) for z in np.linspace(-.04,l+.060,14)],lambda u:.0225*(1.05-.10*u+.2*max(0,u-.9)),X.bois2,res=3),lame('fer',c,.040,X.ferbrut,.5),lame('fil',f,.016,X.fil,.25),boite('oeil',-.046,.060,-.042,.042,l-.32,l-.02,X.ferbrut,.012),pointe((-.040,0,l-.17),(-1,0,.10),.190,.036,X.ferbrut,-.25),pointe((0,0,l+.05),(0,0,1),.120,.024,X.fil),pointe((0,0,-.03),(0,0,-1),.075,.026,X.ivoire)]
    O+=[tube('grip',[(.014*sin(z*4),0,z) for z in np.linspace(.0,.40,10)],lambda u:.0250+.0022*sin(u*55),X.cuirn,res=3),tube('ligature',[(.030*cos(a),.030*sin(a),l-.42+.075*a/(2*pi*5)) for a in np.linspace(0,2*pi*5,60)],.0075,X.cuir,res=1)]+[boule_('rivet',(x,s*.022,z),.011,X.fil,n=1) for x,z in((.095,l-.17),(.170,l-.24),(.170,l-.08)) for s in(-1,1)]; return _joint('pic',O)
def massue_troll(X,l=1.22):
    """un tronc arraché : l'écorce, des moignons de branches, un cercle de fer, des pieux et une pierre prise dedans"""
    R=random.Random(3); st_=lambda z:min(1.,max(0.,(z-.24)/.30)); ax=lambda z:P3(.030*sin(z*3)*st_(z),.022*sin(z*4+1)*st_(z),z); ray=lambda u:.026+.110*max(0.,u-.10)**1.35+(.007*sin(u*38)+.006*sin(u*17+1))*min(1.,max(0.,(u-.24)*5)); O=[tube('tronc',[tuple(ax(z)) for z in np.linspace(-.10,l,16)],ray,X.ecorce,res=5),boule_('bout',tuple(ax(l)),.128,X.ecorce,(1,1,.55),3)]
    for z in(l-.50,l-.20): u=(z+.10)/(l+.10); O.append(tube('cercle',[tuple(ax(z)+P3(cos(a),sin(a),0)*(ray(u)+.004)) for a in np.linspace(0,2*pi,25)[:-1]],.0170,X.ferbrut,ferme=True,res=2))
    for i in range(13): z=l-.56+.56*(i+.5)/13; a=i*2.4; u=(z+.10)/(l+.10); d=P3(cos(a),sin(a),.18); O.append(pointe(ax(z)+d*ray(u)*.86,d,.100,.022,X.ferbrut if i%3 else X.ivoire))
    O+=[tube('moignon',[tuple(ax(z)+P3(cos(a),sin(a),0)*.05),tuple(ax(z)+P3(cos(a),sin(a),.55)*.15)],lambda q:.030*(1-.35*q),X.ecorce,res=3) for z,a in((.46,1.0),(.60,3.9))]+[tube('grip',[tuple(ax(z)) for z in np.linspace(-.02,.30,10)],lambda u:.029+.0025*sin(u*45),X.cuirn,res=3)]; o=_joint('epee',O); o.data.transform(M.Scale(1.0,4)@M.Translation((0,0,-.12))); return o
def baton_crane(X,l=1.90):
    """le bâton du chamane : bois noueux, crâne cornu, plumes, une braise verte dans la gueule"""
    z0=l-.24; O=[tube('hampe',[(.020*sin(z*4.6),.014*sin(z*3.7+1),z) for z in np.linspace(.0,z0,20)],lambda u:.0185*(1+.14*sin(u*31)*.6+.22*u),X.bois2,res=3),tube('ligature',[(.034*cos(a)+.020*sin(z0*4.6)*0,.034*sin(a),z0-.10+.09*a/(2*pi*6)) for a in np.linspace(0,2*pi*6,70)],.0075,X.cuir,res=1)]
    O.append(tube('emmanchure',[(.020*sin(z0*4.6)*(1-u),.014*sin(z0*3.7+1)*(1-u),z0-.02+.185*u) for u in np.linspace(0,1,6)],lambda u:.0225-.0035*u,X.bois2,res=3))      # le bois entre dans le crâne : sans lui, de dos, le crâne flottait
    k=_joint('crane',crane_(X,1.55)); k.data.transform(M.Translation((0,0,z0+.070))@M.Rotation(rad(6),4,'X')); O.append(k); O+=[boule_('oeil',(s*.034,-.074,z0+.076),.019,X.feu,n=2) for s in(-1,1)]+[boule_('ame',(0,.010,z0+.205),.038,X.feu,(1,1,1.35),3)]+[pointe((.045*cos(a),.045*sin(a)+.01,z0+.120),(cos(a)*.35,sin(a)*.35,1),.165,.0125,X.ivoire,-.5) for a in(.8,2.4,4.0,5.5)]
    for i in range(5):
        a=i*1.3+.4; g=[[(.030*cos(a)+.05*t*cos(a)-e*.018*sin(pi*min(1,.12+t*.9))*sin(a),.030*sin(a)+.05*t*sin(a)+e*.018*sin(pi*min(1,.12+t*.9))*cos(a),z0-.055-.215*t) for e in(-1,0,1)] for t in np.linspace(0,1,7)]; o=grille('plume',g,(X.bleu,X.plume,X.noirplume)[i%3],False); m=o.modifiers.new('e','SOLIDIFY'); m.thickness=.004; O.append(maille(o))
    return _joint('trident',O)
# ---- les fantassins
def embrocheur(X):
    """la lance, un crâne de loup en casque, une cape de fourrure"""
    matieres_orques(X); X.corne=ivoire_('corne',(.10,.075,.050)); A=corps_orque(X,.92,.55,.85); peinture_(A,X); arm=A['arm']; zc=1.000; O=peau_o(A,X)+visage_orque(A,X)+jambes_o(A,X,poil=X.loup)+pagne_o(A,X,zc,bas=.520)+hanches_o(A,X,zc,X.loup,.740)+ceinture_o(A,X,zc,0)
    O+=gilet_o(A,X,X.lanieres,.022,1.0,larg=.205,col=1.40); O+=[bande(A,'cote',(0,-.02,z),(0,-.10,1),.024,X.ivoire,.034+.006*st(z,1.12,1.25),lambda C,D:(tors_(D)>.45)&(C[:,2]>1.0)&(C[:,1]<.02)&(np.abs(C[:,0])<.165),epais=.018,lisse=2) for z in(1.115,1.180,1.245,1.310)]   # un plastron de côtes
    O+=col_o(A,X,X.loup,3400,.070,larg=.205)+spalle_o(A,X,'r',X.cuir,X.ferbrut,3)+spalle_o(A,X,'l',X.cuir,X.ferbrut,0)+griffes_o(A,X); ca=cape_(A,X,X.fourrure,1.455,.66,.175,.29,.105,.215); O+=ca+[fourrure_(A,ca[0],3000,X.loup,.075,.0095,leve=.35)]
    O+=coiffe_crane(A,X,1.05)+criniere_(A,X,X.noirci); A['outils']={'lance':lance_orque(X)}; A['O']=O; return A
def chasseur(X):
    """l'archer : capuche de loup, torse barré d'un carquois, arc de corne"""
    matieres_orques(X); X.corne=ivoire_('corne',(.13,.090,.055)); A=corps_orque(X,.72,.42,.66); peinture_(A,X); arm=A['arm']; zc=1.000; q=mesures_tete(A); O=peau_o(A,X)+visage_orque(A,X,.9)+jambes_o(A,X,X.cuir,poil=X.fourrure,n=1800)
    O+=gilet_o(A,X,X.teint,.018,.97,larg=.150,col=1.455)+pagne_o(A,X,zc,bas=.600)+hanches_o(A,X,zc,X.fourrure,.800,2200)+ceinture_o(A,X,zc,.0,.075); O+=col_o(A,X,X.fourrure,3000,.062,larg=.205); O.append(bande(A,'baudrier',(0,0,1.235),(.72,0,.69),.050,X.cuirn,.036,lambda C,D:(tors_(D)>.5)&(C[:,2]>1.0)&(C[:,2]<1.40),epais=.010))
    O+=griffes_o(A,X,X.cuir,pics=False)+bandes_bras(A,X,'l',.60,X.cuirn)+bandes_bras(A,X,'r',.60,X.cuirn)+queue_o(A,X,X.noirci,190,.30); y,cy,Ry,Rx=q['yeux'],q['cy'],q['ry'],q['x']
    b=_joint('bandeau',[revolution('b',[(.97,-.020),(1.05,-.016),(1.06,.0),(1.05,.016),(.97,.020)],X.bleu,40,(Rx+.018,Ry+.020))]); b.data.transform(M.Translation((0,cy,y+.058))@M.Rotation(rad(-4),4,'X')); O.append(lie(b,arm,'head')); O+=plumes_o(A,X,[((Rx*.80,cy+Ry*.45,y+.062),(.35,.55,1)),((Rx*.86,cy+Ry*.20,y+.058),(.62,.40,.95)),((Rx*.62,cy+Ry*.70,y+.066),(.12,.70,.95))],l=.19)
    O.append(lie(pose_(_joint('trophee',crane_(X,.72)),M.Translation((0,cy-Ry-.030,y+.064))),arm,'head'))
    from cavaliers import carquois_; X.or_=X.ivoire; O.append(carquois_(A,X)); A['outils']=arc_orque(X); A['O']=O; return A
def perforeur(X):
    """l'arbalétrier : chapeau de fer à pointe, brigandine cloutée, carreaux en bandoulière"""
    matieres_orques(X); X.corne=ivoire_('corne',(.10,.075,.050)); A=corps_orque(X,.90,.66,.85); peinture_(A,X); arm=A['arm']; zc=1.000; q=mesures_tete(A); O=peau_o(A,X)+visage_orque(A,X)+jambes_o(A,X,X.cuir,False,.42)
    O+=gilet_o(A,X,X.cuirn,.030,.97,larg=.205,col=1.470); g=O[-1]; bv=arbre(g)
    for z in(1.08,1.17,1.26,1.35):
        for x in np.linspace(-.13,.13,5): p=sur(bv,[(x,0,z)],.004); O.append(lie(boule_('clou',tuple(np.array(p[0])),.0135,X.fil,(1,.6,1),1),arm,'spine_01' if z<1.15 else 'spine_02' if z<1.30 else 'spine_03'))
    O.append(peau(A,'jupe',lambda C,D:C[:,2]>.5,X.teint,.022,1,.010,[((0,0,.660),(0,0,1)),((0,0,zc+.02),(0,0,-1))],forme=jupe_(zc,.050,.13,9),groupes=('helper-skirt',))); O.append(peau(A,'tassettes',lambda C,D:C[:,2]>.5,X.lanieres,.034,1,.010,[((0,0,.790),(0,0,1)),((0,0,zc+.02),(0,0,-1))],forme=jupe_(zc,.018,.10,11),groupes=('helper-skirt',))); O+=ceinture_o(A,X,zc,1.)
    O+=manches_(A,X.teint,.50,.022,None,1.48)+spalle_o(A,X,'l',pointes=0)+spalle_o(A,X,'r',pointes=0)+griffes_o(A,X,X.cuirn,pics=False); O.append(bande(A,'cartouchiere',(0,0,1.235),(-.72,0,.69),.070,X.cuir,.046,lambda C,D:(tors_(D)>.5)&(C[:,2]>1.0)&(C[:,2]<1.40),epais=.012)); bv=arbre(O[-1])
    for i in range(5): t=(i-2)/2; x=.095*t; z=1.235+x*1.04; p=np.array(sur(bv,[(x,0,z)],.012)[0]); c=_joint('c',[tube('f',[(0,0,-.055),(0,0,.040)],.0075,X.bois,res=2),pointe((0,0,.040),(0,0,1),.040,.0105,X.fil)]); c.data.transform(M.Translation(tuple(p))@M.Rotation(rad(-46),4,'Y')); O.append(lie(c,arm,'spine_02'))
    # le chapeau de fer : une cloche évasée, une pointe, une mentonnière
    Rx,Ry=q['x']+.032,q['ry']+.034; h=q['zt']-q['yeux']+.010; cs=[revolution('chapeau',[(1.44,-.040),(1.48,-.030),(1.27,.002),(1.08,.030),(1.03,.050),(1.0,h*.45),(.88,h*.70),(.64,h*.90),(.30,h*1.02),(.10,h*1.10),(.001,h*1.12)],X.ferbrut,44,(Rx,Ry)),pointe((0,0,h*1.05),(0,0,1),.150,.026,X.fil)]+[tube('bandeau',[(Rx*1.09*cos(a),Ry*1.09*sin(a),.034) for a in np.linspace(0,2*pi,41)[:-1]],.0095,X.cuirn,ferme=True,res=2)]+[boule_('clou',(Rx*1.30*cos(a),Ry*1.30*sin(a),.004),.0125,X.fil,n=1) for a in np.linspace(0,2*pi,13)[:-1]]; o=_joint('chapeau',cs); o.data.transform(M.Translation((0,q['cy']+.012,q['yeux']+.060))@M.Rotation(rad(-14),4,'X')); O.append(lie(o,arm,'head'))
    s=(X.bois,X.if_,X.or_,X.lame,X.bronze); X.bois,X.if_,X.or_,X.lame,X.bronze=X.bois2,X.corne,X.ferbrut,X.fil,X.ferbrut; A['outils']=arbalete_(X); X.bois,X.if_,X.or_,X.lame,X.bronze=s; A['O']=O; return A
def grosbouclier(X):
    """le pavoisier : une porte de bois en guise de bouclier, casque à cornes, hachoir"""
    matieres_orques(X); A=corps_orque(X,1.,.95,1.); peinture_(A,X); arm=A['arm']; zc=1.000; O=peau_o(A,X)+visage_orque(A,X)+jambes_o(A,X)+pagne_o(A,X,zc)+hanches_o(A,X,zc,X.fourrure)+ceinture_o(A,X,zc,1.)
    O+=gilet_o(A,X,X.cuirn,.026,.97,larg=.215,col=1.440)
    for i,z in enumerate((1.095,1.170,1.245,1.320)): O+=[bande(A,'lame',(0,0,z),(0,.05,1),.074,X.ferbrut,.038+.007*st(z,1.12,1.25),lambda C,D:(tors_(D)>.45)&(C[:,2]>.98),epais=.015,lisse=2),bande(A,'jonc',(0,0,z-.032),(0,.05,1),.012,X.fil,.046+.007*st(z,1.12,1.25),lambda C,D:(tors_(D)>.45)&(C[:,2]>.98),epais=.012,lisse=2)]
    O+=col_o(A,X,X.fourrure)+spalle_o(A,X,'l')+spalle_o(A,X,'r')+griffes_o(A,X,X.ferbrut,fer=X.fil); X.or_=X.fil; O+=casque_nu(A,X,X.ferbrut,X.fil)+cornes_o(A,X,.30,.034); A['outils']={'epee':fendoir_(X,.62),'pavois':pavois_orque(X)}; A['O']=O; return A
def briseur(X):
    """le champion : tout en fer noir, casque fermé à grandes cornes, cape du camp, hache à deux mains"""
    matieres_orques(X); A=corps_orque(X,1.05,.85,1.10,tete=1.08); peinture_(A,X); arm=A['arm']; B=A['B']; zc=1.000; q=mesures_tete(A); O=peau_o(A,X)+visage_orque(A,X,1.15,False)+manches_(A,X.mailles,.80,.020,None,1.52)+jambes_o(A,X,X.cuirn,False,.40)+pagne_o(A,X,zc,X.teint,.135,.470,.036)+hanches_o(A,X,zc,X.noirci,.760)+ceinture_o(A,X,zc,1.25,.105,.062)
    O.append(peau(A,'plastron',lambda C,D:(tors_(D)>.45)&(C[:,2]>1.03),X.ferbrut,lambda Q:.034+.016*st(-Q[:,1],.02,.12)*np.exp(-((Q[:,2]-1.26)/.12)**2),1,.014,[((k*.205,0,1.36),(-k,0,.12)) for k in(1,-1)]+[((0,0,1.460),(0,-.42,-1))],lisse=6,groupes=('helper-tights',))); bv=arbre(O[-1])
    for s in(1,-1): O.append(lie(maille(tube('nervure',sur(bv,[(s*x,0,z) for x,z in((.020,1.08),(.060,1.18),(.105,1.28),(.130,1.38))],.006),.0110,X.fil,res=2)),arm,'spine_02'))
    O.append(lie(pose_(_joint('trophee',crane_(X,1.7)),M.Translation(tuple(np.array(sur(bv,[(0,0,1.300)],.020)[0])))),arm,'spine_02'))
    for i,(z0,z1,d) in enumerate(((.965,1.060,.050),(.905,.985,.060),(.845,.925,.068))): O.append(peau(A,'faude',lambda C,D:(C[:,2]>.5)&(np.abs(C[:,0])>.10),X.ferbrut,d-.010,1,.010,[((0,0,z0),(0,0,1)),((0,0,z1),(0,0,-1))],forme=jupe_(zc,.0,.10),groupes=('helper-skirt',)))
    pl=((-.24,.10,.080),(.02,.32,.070),(.24,.52,.058)); O+=spalle_o(A,X,'l',pointes=5,plaques=pl)+spalle_o(A,X,'r',pointes=5,plaques=pl)+griffes_o(A,X,X.ferbrut,.24,.94,X.fil); yt=(B['calf_l'][0][1]+B['foot_l'][0][1])/2
    O.append(peau(A,'greves',lambda C,D:pied_(C,D)&(C[:,2]<.60)&(C[:,2]>.08)&(C[:,1]<yt+.030),X.ferbrut,lambda Q:.028+.008*st(Q[:,2],.36,.46),1,.010,[((0,0,.130),(0,.25,1)),((0,0,.500),(0,0,-1))],lisse=1,groupes=('helper-tights',))); O+=[lie(pointe((s*abs(B['calf_l'][0][0]),yt-.105,.470),(0,-1,.45),.080,.020,X.fil),arm,'calf_'+c) for c,s in(('l',1),('r',-1))]
    O+=cape_(A,X,X.teint,1.455,.50,.180,.32,.115,.25)+col_o(A,X,X.noirci,2600,.055,1.42,1.36)[1:]*0
    # casque à visière : la coque de fer descend sur les joues, une fente en T laisse voir les yeux et les défenses
    Rx,Ry=q['x']+.030,q['ry']+.034; zr=q['yeux']+.030; h=q['zt']-zr+.034; prof=[(-.105,1.05),(-.070,1.03),(-.035,1.03),(-.006,1.04),(.018,1.06),(.034,1.02),(h*.42,.99),(h*.66,.88),(h*.85,.66),(h*.97,.36),(h*1.02,.10),(h*1.03,.004)]; n=48; tr={0:9,1:8,2:4,3:9}; pt=lambda z,r,j:(Rx*r*cos(2*pi*j/n-pi/2),Ry*r*sin(2*pi*j/n-pi/2)*(1+.06*max(0,-sin(2*pi*j/n-pi/2))),z)
    co=objet('coque',[pt(z,r,j) for z,r in prof for j in range(n)],[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(prof)-1) for j in range(n) if not(i in tr and (j<tr[i] or j>=n-tr[i]))],X.ferbrut); m=co.modifiers.new('e','SOLIDIFY'); m.thickness=.014; m.offset=1; cs=[maille(co),objet('nasal',[(x*w,-(Ry*1.08+f),z) for z,w,f in((.016,.024,.002),(-.030,.015,.010),(-.066,.020,.014)) for x,f in((-1,f),(0,f+.011),(1,f))],[(0,1,4,3),(1,2,5,4),(3,4,7,6),(4,5,8,7)],X.fil,False),tube('bandeau',[(Rx*1.075*cos(a),Ry*1.09*sin(a),.024) for a in np.linspace(0,2*pi,41)[:-1]],.0115,X.fil,ferme=True,res=2)]+[pointe((0,-Ry*cos(b)*1.0,.020+h*1.0*sin(b)),(0,-cos(b),sin(b)),.075,.018,X.fil) for b in(.45*pi/2,.80*pi/2,1.15*pi/2,1.5*pi/2)]
    o=_joint('casque',cs); o.data.transform(M.Translation((0,q['cy'],zr))); O.append(lie(o,arm,'head')); X.corne=ivoire_('corne',(.12,.085,.055)); O+=cornes_o(A,X,.40,.042,1.0,.060,mat=X.corne); A['outils']={'pic':hache_orque(X)}; A['O']=O; return A
def chamane(X):
    """vieux, voûté sous un crâne de cerf et des plumes ; robe de peaux, grelots d'os, bâton qui luit vert"""
    from pretresse import robe_,_plus_proches,drape_ferme; matieres_orques(X); X.feu=m_uni('feu',(.16,1.,.10),.3,0,3.2); X.noirplume=m_uni('noirplume',(.020,.018,.024),.6); A=corps_orque(X,.55,.45,.45,tete=1.16); peinture_(A,X,c=(.145,.190,.085)); arm=A['arm']; B=A['B']; P=A['P']; ep=B['upperarm_l'][0][2]; zc=float(B['spine_01'][0][2])+.020; A['mes']=dict(ep=ep,zc=zc,po=float(B['spine_03'][0][2])); q=mesures_tete(A); O=peau_o(A,X,True)+visage_orque(A,X,.85)
    O.append(peau(A,'corsage',lambda C,D:(tors_(D)+D['upperarm_l']+D['upperarm_r']>.40)&(C[:,2]>zc-.10),X.peaubete,lambda Q:.018+plis(Q,16,.012,(1,1,.4)),1,.008,[((0,0,ep+.060),(0,-.40,-1))]+[((k*.30,0,1.2),(-k,0,.0)) for k in(1,-1)],groupes=('helper-tights',)))
    o,G=robe_(A,X.peaubete,zc+.012,.115,13,.055,.26,d=.020); O.append(o); O.append(fourrure_(A,o,1500,X.fourrure,.060,.0085,leve=.35,zone=lambda C:C[:,2]<.26)); pw=_plus_proches(A,'helper-skirt',6)
    def bas(p): w=pw(np.array([p[0]*.85,p[1]*.85,max(p[2],P[A['I']['helper-skirt'],2].min()+.01)])); w={b:x*(1-.35*(b[:5] in('calf_','foot_','ball_'))) for b,x in w.items()}; w['pelvis']=w.get('pelvis',0)+max(0,1-sum(w.values()))*.5; e=sum(w.values()); return {b:x/e for b,x in w.items()}
    pan=[[(x*(1+.35*t),min(p[1] for p in G[min(25,int(t*21))] if abs(p[0])<.12)-.022-.006*cos(x*60),zc+.015-(zc-.33)*t) for x in np.linspace(-.095,.095,11)] for t in np.linspace(0,1,16)]; O.append(drape(A,'pan',pan,X.teint,bas,.010))
    for i in range(7): x=-.105+.035*i; l_=pan[-1]; j=min(10,int(i*10/6)); x,y,z=l_[j]; c=pointe((x,y-.004,z+.006),(0,-.05,-1),.052,.010,X.ivoire); a=c.data.attributes.new('repos','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.array([v.co for v in c.data.vertices],dtype='f4').ravel()); [c.vertex_groups.new(name=b).add(range(len(c.data.vertices)),w,'REPLACE') for b,w in bas(np.array([x,y,z])).items()]; m=c.modifiers.new('os','ARMATURE'); m.object=arm; O.append(c)
    O+=ceinture_o(A,X,zc,1.0,.080,.046,False); O+=[sac_o(X,(.205,-.060,zc-.090),.056,X.cuirn,A),sac_o(X,(-.200,-.075,zc-.080),.046,X.cuir,A)]
    c=peau(A,'mantelet',lambda C,D:(tors_(D)+D['upperarm_l']+D['upperarm_r']>.4)&(C[:,2]>ep-.23)&(D['head']<.2),X.loup,lambda Q:.040+.040*st(ep-.02-Q[:,2],0,.14)+plis(Q,15,.020,(1,1,.25),7.),1,.010,[((0,0,ep-.150),(0,0,1)),((0,0,ep+.080),(0,-.35,-1))]+[((k*.300,0,ep-.05),(-k,0,.35)) for k in(1,-1)],lisse=3,groupes=('helper-tights',)); O+=[c,fourrure_(A,c,4200,X.loup,.075,.0090,leve=.40)]+colliers_o(A,X,ep+.005,9,.150,prof=.165,pend=.13)+griffes_o(A,X,X.cuirn,.50,.93,X.ivoire,False)
    ca=cape_(A,X,X.teint,1.440,.40,.170,.30,.115,.230); O+=ca; y,cy,Ry,Rx,zt=q['yeux'],q['cy'],q['ry'],q['x'],q['zt']; O+=coiffe_crane(A,X,1.05)
    for s in(1,-1):   # les bois
        b=P3(s*Rx*.66,cy+.010,zt+.004); r=lambda P,a,e:O.append(lie(maille(tube('bois',[tuple(b+P3(s*x,yy,z)) for x,yy,z in P],lambda u:(a+(e-a)*u)*(1-.88*float(st(u,.72,1.))),X.ivoire,res=3)),arm,'head'))   # le bout s'affine en pointe
        r([(0,0,0),(.075,.030,.090),(.165,.045,.190),(.205,.020,.310)],.0195,.0050); r([(.065,.028,.080),(.090,-.045,.125),(.085,-.085,.185)],.0125,.0035); r([(.150,.044,.170),(.215,.060,.205),(.265,.050,.265)],.0120,.0035)
    O+=plumes_o(A,X,[((x*Rx,cy+Ry*(.85-.35*abs(x)),y+.075),(x*1.1,.75,.85)) for x in(-1.,-.6,-.2,.2,.6,1.)],l=.24,mats=(X.bleu,X.noirplume,X.plume),w=.026)+criniere_(A,X,X.gris_ if hasattr(X,'gris_') else X.noirci,.24)
    A['outils']={'trident':baton_crane(X)}; A['O']=O; return A
def troll(X):
    """la créature : énorme, voûté, la peau de pierre moussue ; un crâne au cou, un tronc d'arbre pour massue"""
    matieres_orques(X); X.ecorce=bois_('ecorce',(.115,.075,.045),.85,.6); A=corps_orque(X,1.25,1.25,1.5,1.25,1.06,1.62,ref=False,autres=[('neck/neck-scale-vert-decr',.8),('stomach/stomach-tone-decr',1.),('nose/nose-scale-vert-incr',1.2)]+deux('arms/*-upperarm-scale-horiz-incr',.6)+deux('arms/*-lowerarm-scale-horiz-incr',.8)); e=A['P'][A['I']['helper-l-eye']].mean(0); X.vert=peau_orque('peau_troll',(.125,.135,.078),(.250,.230,.140),(.036,.042,.022),(e[2]-.004,e[1]+.050),.26,2.2); X.mousse=poil_('mousse',(.070,.100,.022)); arm=A['arm']; B=A['B']; zc=.960; q=mesures_tete(A)
    O=peau_o(A,X,True)+visage_orque(A,X,1.9,False); O+=pagne_o(A,X,zc,X.teint,.150,.500,.036)+hanches_o(A,X,zc,X.fourrure,.700,3000,.075)+ceinture_o(A,X,zc,1.4,.110,.046)
    O+=[bande(A,'cordage',(0,0,1.235),(s*.60,0,.80),.050,X.corde,.014,lambda C,D:(tors_(D)>.5)&(C[:,2]>.94)&(C[:,2]<1.50),groupes=('body',),epais=.020) for s in(1,)]
    O+=col_o(A,X,X.fourrure,2600,.080)+spalle_o(A,X,'l',pointes=5,plaques=((-.24,.12,.075),(.02,.34,.066)))+brassards(A,X,.30,.90,X.ferbrut,.016,X.fil)
    for c in 'lr': O.append(bande(A,'fers',(0,0,.155),(0,.1,1),.070,X.ferbrut,.018,lambda C,D:pied_(C,D)&(C[:,2]>.05)&(C[:,2]<.40),groupes=('body',),epais=.014)) if c=='l' else 0
    zt=A['P'][A['I']['body'],2].max()
    # des roches et des champignons poussent sur le dos et l'épaule droite
    from mathutils.bvhtree import BVHTree; bv=BVHTree.FromPolygons([V(p) for p in A['P']],[f for g,f in A['F'] if g=='body']); pi_=m_uni('roche',(.17,.17,.155),.9,0,.35,7); R=random.Random(9)
    for x,z,r in((.02,1.36,.085),(-.10,1.30,.070),(.11,1.27,.075),(-.02,1.21,.062),(.08,1.13,.050),(-.12,1.17,.052),(-.17,1.39,.060)):
        h=bv.ray_cast(V((x,1.2,z)),V((0,-1,0)))
        if h[0]: b=boule_('roche',tuple(h[0]+V((0,-r*.25,0))),r,pi_,(R.uniform(.8,1.2),R.uniform(.7,1.),R.uniform(.9,1.4)),1); O.append(lie(b,arm,'spine_03' if z>1.25 else 'spine_02'))
    mo=peau(A,'mousse',lambda C,D:(tors_(D)+D['upperarm_l']+D['upperarm_r']>.5)&(C[:,1]>.03)&(C[:,2]>1.12),X.vert,.004,1,.0); O+=[mo,fourrure_(A,mo,2600,X.mousse,.040,.0100,leve=.6,zone=lambda C:np.sin(C[:,0]*23+1)*np.sin(C[:,2]*19)+.35*np.sin(C[:,0]*51)>.25)]
    O+=crete_o(A,X,X.noirci,260,.100,.028); A['outils']={'epee':massue_troll(X)}; A['O']=O; return A
