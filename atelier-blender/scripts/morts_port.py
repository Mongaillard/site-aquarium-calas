# morts_port.py : le port des Morts-vivants : la crypte aux barques sous les côtes d'un léviathan, le phare aux morts, les pontons sur pilotis coiffés de crânes.
# Même emprise, même ligne de quai et mêmes pontons que port.py (l'eau est vers -Y) ; les bois et les coques servent aussi à navires_morts.py.
from coques_nor import *
from coques_nor import _bloc,_ruban
import morts_bat as MB
from morts_bat2 import *
import navires as NV
def matieres_nav_m():
    """le bois noyé, la toile pourrie, l'os et la rouille prennent la place des bois et des ors du Sud"""
    if getattr(X,'mor_nav',False): return X
    matieres_mor(); NV.X=X; X.mor_nav=True
    X.brai=m_vieux('braim',(.052,.044,.040),.34,.45,0,.22,8); X.clin=m_vieux('clinm',(.092,.074,.060),.30,.45,0,.28,8); X.bord=m_vieux('bordm',(.135,.104,.078),.30,.42,0,.30,8); X.pontb=m_vieux('pontm',(.165,.132,.100),.30,.45,0,.34,8); X.boisc2=X.pontb
    X.peint=X.drap; X.peintb=X.os2; X.dore=X.rouille; X.ferclair=m_uni('ferclairn',(.24,.205,.175),.42,1,.45,7); X.blanc=X.os; X.poutre=X.mortbois; X.cordage=m_uni('cordagem',(.150,.118,.080),.95,0,.40,24); X.corde=X.cordage; X.filet=m_uni('filetm',(.105,.110,.075),.95,0,.45,18); X.liege=X.os2; X.argent=X.os; X.laiton=X.rouille; X.nuit=m_uni('nuitm',(.018,.018,.018),.7)
    X.oeil=X.braise_v; X.lampe=X.braise_v; X.voile=NV.m_toile('voilem',(.40,.355,.27),.55); X.voileb=NV.m_toile('voilebm',(.010,.047,.255),.42); X.voiler=X.voile; X.mousse_eau=m_uni('mousse_eaum',(.040,.075,.030),.9,0,.5,14)
    for m in(X.bord,X.brai,X.pontb,X.clin,X.cordage,X.filet,X.nuit): veille(m)
    X.equipe=(X.drap,X.ardoise,X.voileb); return X
def pieu_m(x,y,h,r=.115,crane_=0.,a=0.):
    """un pieu noir battu dans la vase, cerclé de fer ; crane_ : la taille du crâne qui le coiffe, tourné de a"""
    d=(U(-.04,.04),U(-.04,.04)); O=troncs_('pilot',[((x+d[0],y+d[1],-.02),(x,y,h),r*1.08,r*.96)],X.mortbois,None,11,.08,0 if crane_ else .12)+[rond('algue',(x+d[0],y+d[1],-.01),[(r*1.18,0),(r*1.17,.10),(r*1.07,.19)],X.mousse_eau,12),rond('cercle',(x,y,h-.13),[(r*1.08,0),(r*1.13,.01),(r*1.13,.06),(r*1.08,.07)],X.rouille,14)]
    return O+(crane_b((x,y-.01,h+crane_*.40),crane_,a,.10,petit=True) if crane_ else [])
def jetee_m(x0,x1,y0,y1,z,g=0,cote_=0):
    """un ponton de planches pourries : il en manque, d'autres sont de travers ; pilotis à crânes, chaînes d'un pieu à l'autre du côté `cote_`"""
    q=np.random.default_rng(5200+g); pas=.225; n=max(2,round((y0-y1)/pas)); p=(y0-y1)/n; B=[]; saute={int(k) for k in q.integers(2,max(3,n-2),max(1,n//7))} if n>5 else set()
    for i in range(n):
        if i in saute: continue
        y=y1+(i+.5)*p; t=float(q.normal())*.022; B.append(((x0-float(q.uniform(0,.11)),y-t,z+float(q.uniform(-.012,.008))),(x1+float(q.uniform(0,.11)),y+t,z+float(q.uniform(-.012,.008))),p-.012,.055))
    O=madriers('pla',B,X.pontb,.010,.012)+troncs_('lon',[((x,y1-.05,z-.11),(x,y0,z-.11),.075,.075) for x in(x0+.14,x1-.14)],X.brai)
    m=max(2,round((y0-y1)/1.10)); T={-1:[],1:[]}
    for i in range(m+1):
        y=y1+.10+(y0-y1-.22)*i/m
        for s,x in((-1,x0-.07),(1,x1+.07)): haut=i%2==0; h=z+(.46 if haut else .08); O+=pieu_m(x,y,h,.115,.30 if haut else 0.,(-.5 if i==0 else -1.3)*(-s)+(0 if i==0 else .25)); haut and T[s].append((x,y,h-.10))
    for s in(-1,1):
        if cote_==s: O+=[o for a,b in zip(T[s],T[s][1:]) for o in chaine_m(a,b,.20,.10,.016)]
    return O
def quai_m(x0,x1,y0,y1,h):
    """le quai : gros blocs noirs, crânes scellés dans le parement, dalles disjointes"""
    O=[boite('coeur',x0+.10,x1-.10,y0+.10,y1-.10,0,h-.055,X.joint,0)]
    for a,b in(((x0,y0),(x1,y0)),((x1,y0),(x1,y1)),((x1,y1),(x0,y1)),((x0,y1),(x0,y0))): O+=mur_pierre(a,b,h-.02,.24,.52,.26,0,X.noire2)
    O+=ici(dalles_(lambda x,y:x0+.24<x<x1-.24 and y0+.30<y<y1-.22,x0,x1,y0,y1,.58,.09,X.dalle),(0,0,h-.085))
    n=round((x1-x0)/.62); O+=blocs('arete',[((x0+(x1-x0)*(i+.5)/n,y0+.05,h+.02),((x1-x0)/n/2-.008,.17,.075),U(-.02,.02)) for i in range(n)],X.taillee,.40,.06)
    for x,y,a in[(x,y0-.20,0) for x in(-3.35,-1.15,.0,1.15,3.35)]+[(x1+.20,y,G) for y in(-.6,1.1,2.7)]+[(x0-.20,y,-G) for y in(-.6,1.1,2.7)]: O+=crane_b((x,y,.27),.32,a,.08,petit=True)
    return O
def arete(p,l=.42,a=0.,pend=True):
    """ce qui reste d'un poisson : la tête, l'échine, les arêtes, la queue ; pendu par la queue ou couché"""
    O=[tube('echine',[(0,0,0),(0,.01,-l*.72)],.010,X.os,res=1),rond('tetep',(0,0,-l),[(.001,0),(.030,.045),(.050,.11),(.030,.13),(.001,.135)],X.os,8),objet('queue',[(0,0,.0),(-.065,0,.085),(0,0,.050),(.065,0,.085)],[(0,1,2),(0,2,3)],X.os,False)]
    O+=[tube('arete',[(s*.004,0,-l*(.14+.085*k)),(s*(.028+.045*sin(pi*(k+1)/8)),0,-l*(.14+.085*k)-.040)],.0062,X.os,res=1) for k in range(7) for s in(-1,1)]
    return ici(O if pend else penche(O,(0,0,0),'X',G),p,a)
def sechoir_m(p,a=0.,l=1.6,h=1.25):
    """le séchoir : deux fourches d'os, une perche, les arêtes et un filet moussu"""
    O=[o for s in(-1,1) for o in os_long((s*l/2,-.20,0),(s*l/2,.04,h+.06),1.1,'femur',s)+os_long((s*l/2,.20,0),(s*l/2,-.04,h+.06),1.1,'femur',1+s)]+troncs_('perche',[((-l/2-.16,0,h),(l/2+.16,0,h),.030,.026)],X.mortbois)
    f=lambda u,v:V((l*.02+l*.42*u,.06*sin(u*9)*v+.04*v,h-.02-h*.78*v-.09*sin(pi*u*2)*v*.5)); n,m=10,9; O+=[tube('fi',[f(i/n,j/m),f((i+1)/n,(j+1)/m)] if (i+j)%2 else [f((i+1)/n,j/m),f(i/n,(j+1)/m)],.011,X.filet,res=1) for i in range(n) for j in range(m) if (i*7+j*3)%11]
    return ici(O+[o for i in range(5) for o in arete((-l*.44+i*l*.105,0,h-.06),U(.40,.52),U(-.5,.5))],p,a)
def cage_m(p,h=.95,r=.26,mort_=True):
    """une cage de fer rouillé pendue par p, son squelette"""
    O=[tube('barreau',[(r*cos(t),r*sin(t),-h),(r*cos(t),r*sin(t),-h*.28),(r*.62*cos(t),r*.62*sin(t),-h*.07),(0,0,0)],.013,X.rouille,res=1) for t in np.linspace(0,tau,11)[:-1]]+[tube('cerceau',[(r*cos(t),r*sin(t),z) for t in np.linspace(0,tau,17)[:-1]],.016,X.rouille,True,1) for z in(-h,-h*.64,-h*.28)]+[rond('fondc',(0,0,-h-.01),[(r,0),(r,.02),(.001,.022)],X.rouille,16)]
    return ici(O+(gisant((0,.05,-h+.02),1.02,.3,'assis') if mort_ else []),p)
def potence_m(p,a=0.,h=2.65,l=1.55):
    """la grue : un mât mort haubané de chaînes, un bras de géant pour flèche ; la cage au bout"""
    O=troncs_('gm',[((0,0,0),(.03,0,h),.135,.095)],X.mortbois)+os_long((-.30,0,h*.60),(l,0,h*.98),.55,'femur',.8)+liens((.02,0,h*.66),.14,5,e=.022,)+blocs('cale',[((.27*cos(t),.27*sin(t),.08),(.14,.12,.12),t) for t in np.linspace(.3,6.0,6)],X.grise,.4,.16)
    O+=chaine_m((0,0,h-.04),(l*.96,0,h*.98),.04,.10,.015)+chaine_m((0,0,h-.06),(-.85,.42,.05),.05,.11,.016)+chaine_m((0,0,h-.06),(-.62,-.62,.05),.05,.11,.016)+chaine_m((l*.96,0,h*.96),(l*.96,0,h*.98-.52),0,.09,.014)+crane_b((.02,-.02,h+.13),.34,0,.05,petit=True)
    return ici(O+cage_m((l*.96,0,h*.98-.52)),p,a)
def phare_m(p):
    """le phare aux morts : un fût noir percé de meurtrières vertes, une couronne de griffes d'os, le grand feu"""
    H=2.85; O=blocs('socle',[((x,y,.14),(.36,.36,.17),0) for x in(-.70,0,.70) for y in(-.70,0,.70) if (x or y)],X.taillee,.30,.08)+fut_pierre(.86,.66,H,.10,.33,.46,X.noire2,galbe=.9)+corniche_r(.74,H-.02)+[rond('dessus',(0,0,H+.06),[(.86,0),(.001,.02)],X.joint,24)]
    for k in range(7):
        t=tau*k/7+.2; O+=cote((.74*cos(t),.74*sin(t),H+.05),(.40*cos(t),.40*sin(t),H+1.18),.36,.075,(cos(t),sin(t),.12),(.02,),(),X.os,.28,18)
    for i in range(12): t=tau*(i+.5)/12; O+=crane_b((.80*cos(t),.80*sin(t),H-.20),.24,t+G,.08,petit=True)
    O+=vasque_m((0,0,H+.06),1.30,30,True,21)
    for t,z in((-G,1.35),(-G+1.5,.85),(-G-1.4,1.9),(G,1.2),(-G+.75,2.05)): R=.86-.20*(z/H)**.9; O+=ici(baie(.24,.62,p=(0,-R-.01,z)),(0,0,0),t+G)
    O+=ici(portail_(.58,1.12,2,'noir',True,p=(0,-.93,.08),ep=.11),(0,0,0),0)+ici(banniere_m(.44,1.10,True,91),(.60,-.52,2.35),.86)+ici(banniere_m(.44,1.10,True,92),(-.60,-.52,2.35),-.86)
    return ici(O,p)
def barque_m(L_=2.6,B=.80,H=.32,av=.46,ar=.34,n=6,bancs=(.34,.56),cotes=0,crane_=0.,lanterne=True):
    """une petite barque noire aux deux bouts relevés ; cotes : des côtes d'os par-dessus le bordé ; un crâne et une lanterne à l'étrave"""
    c=CoqueN(L_,B,H,.15,av,ar,2.1,2.2,3.0,5); O=coque_nor(c,n,[X.brai,X.brai,X.clin],.013,26,7)+fond_n(c,-.02)+NV.pont(c,.03,.14,.86,.075,.05)
    for sg,h in((1,.34),(-1,.22)):
        b=c.p(.998 if sg>0 else .002,1); P=courbe([V((0,c.y(.5+sg*t),c.zk(.5+sg*t)-.010)) for t in(.30,.38,.44,.475)]+[V((0,b.y-sg*.03,b.z*.98)),V((0,b.y-sg*.09,b.z+h*.55)),V((0,b.y-sg*.02,b.z+h))],5); O+=membrure(P,lambda s:.055*(1-.35*s),lambda s:.11*(.55+.45*min(1,s*3))*(1-.35*s),X.bord)
        if sg>0:
            if crane_: O+=crane_b((0,b.y-.17,b.z+h*.42),crane_,0,.12,petit=crane_<.4)
            if lanterne: O+=[tube('croc',[(0,b.y-.02,b.z+h-.02),(0,b.y-.20,b.z+h+.10),(0,b.y-.34,b.z+h+.02)],.016,X.rouille,res=2),*lanterne_v((0,b.y-.34,b.z+h-.02),.80)]
    for t in bancs: w=c.large(t,H*.75)-.02; O+=madriers('banc',[((-w,c.y(t),H*.75),(w,c.y(t),H*.75),.13,.035)],X.pontb,.008)
    for i in range(cotes): t=.24+.52*(i+.5)/cotes; O+=[tube('cotel',[c.p(t,u,s,.022) for u in(.18,.40,.62,.82,1.)]+[c.p(t,1,s,.0)+V((-s*.03,0,.08))],lambda q:.026*(1-.45*q)+.006,X.os,res=2) for s in(-1,1)]
    return c,O
def lanterne_v(p,s=1.,lueur=5):
    """une lanterne de fer où brûle le feu vert, pendue par p"""
    O=[tube('anse',[(-.07,0,-.10),(-.05,0,-.02),(0,0,0),(.05,0,-.02),(.07,0,-.10)],.009,X.rouille,res=1),rond('chapeau',(0,0,-.17),[(.10,0),(.075,.045),(.02,.085),(.001,.09)],X.rouille,8),rond('fondl',(0,0,-.40),[(.001,0),(.085,.005),(.085,.03),(.001,.03)],X.rouille,8),rond('flammel',(0,0,-.36),[(.030,0),(.052,.05),(.036,.12),(.001,.18)],X.braise_v,8)]
    return ici(O+[tube('montant',[(.078*cos(t),.078*sin(t),-.39),(.088*cos(t),.088*sin(t),-.16)],.009,X.rouille,res=1) for t in np.linspace(.4,tau+.4,7)[:-1]]+(feu_lueur((0,0,-.28),lueur,.07,(.16,1.,.34)) if lueur else []),p,0,s)
def leviathan(m,y0,y1,z,n=5,b=1.62,h=3.05):
    """les côtes d'un monstre marin dressées de part et d'autre du bassin : la barque passe dessous"""
    O=[]
    for i in range(n):
        y=y0+(y1-y0)*i/(n-1); k=1-.10*abs(i-1.5)
        for s in(-1,1): O+=cote((m+s*b,y+U(-.05,.05),z),(m+s*.16,y-.10,z+h*k),.95*k,.115,(s*.86,0,.42),(.02,),((.12,) if i%2 else ()),X.os,.22,30)
    return O
def port_m(vent=0.):
    toile_(); graine(777); random.seed(777); H=.52; O=[]; B_=[]
    r=autour(4.75,5.0,.36,5); O+=terre_battue(lambda a:min(r(a),.55/max(.001,-sin(a))) if sin(a)<0 else r(a),.78,X.terrem)
    O+=quai_m(-3.75,3.75,-1.55,3.45,H)+jetee_m(-2.95,-1.75,-1.62,-4.75,H-.06,1,-1)+jetee_m(1.75,2.95,-1.62,-4.75,H-.06,2,1)+jetee_m(-1.75,1.75,-1.62,-2.35,H-.06,3)
    # la crypte aux barques : le pignon regarde l'eau, sa grande ogive luit ; un crâne de monstre au-dessus
    m,w,y0,y1=-1.20,1.92,.95,3.05; hw,f=1.95,1.55; z0=.14; f0=y0
    O+=ici(salle_m(w,y0,y1,hw,f,z0,td=((.30,.42,.52,.44),),tg=((.62,.58,.52,.46),),devant=((w-.95,w+.95,-.1,1.95),),flanc_d=((.95,1.31,.55,1.45),),g=91,contre=(.35,1.75),contre_g=(.35,1.75)),(m,0,H))+[boite('nuit',m-1.2,m+1.2,f0+.55,f0+.62,H,H+2.0,X.vertf,0)]
    O+=ici(voussoirs(ogive(1.86,2.12),.21,.46,X.taillee,.27,.20)+voussoirs(ogive(2.30,2.42),.15,.26,X.grise,.30,.12),(m,f0-.02,H+.02))+crane_b((m,f0-.40,H+3.02),1.22,0,.14)+feu_lueur((m,f0-.10,H+1.0),18,.16,(.16,1.,.34))
    O+=[o for s in(-1,1) for o in ici(banniere_m(.46,1.45,True,93+s),(m+s*1.60,f0-.26,H+1.92))]+ici(baie(.36,.90,p=(0,0,0)),(m+w+.17,y0+1.13,H+.69),G)
    # le dos et le flanc couchant, qu'on voit quand le port est tourné : la rosace verte, le crâne, les bannières
    O+=ici(baie(.42,1.05)+[o for k in(-1,1) for o in ici(banniere_m(.50,1.40,True,101+k),(k*.98,-.10,1.12))]+crane_b((0,-.16,1.62),.44,0,.10),(m,y1+.19,H+.62),pi)+ici(ici(baie(.34,.86),(0,0,0))+[o for k in(-1,1) for o in ici(banniere_m(.40,1.15,True,104+k),(k*1.02,-.08,.98))],(m-w-.19,(y0+y1)/2,H+.62),-G)
    # la barque noire sur ses rouleaux d'os, sous les côtes du léviathan
    c,D=barque_m(2.62,.84,.32,.40,.26,6,(.36,.58),5,.34,False); k=1.50; yb=.42; B_+=ici(D,(m,yb,H+.36),0,k)
    O+=[o for y in(-1.18,-.66,-.14,.38,.90) for o in os_long((m-.72,y,H+.09),(m+.72,y,H+.09),.95,'femur',U(0,6))]+madriers('ber',[((m+s*.54,y,H+.03),(m+s*.32,y,H+.46),.10,.10) for s in(-1,1) for y in(-.20,1.05)],X.mortbois,.014)
    O+=leviathan(m,-1.22,.50,H-.02,4)
    B_+=ici(cercueil_b((0,0,0),0,1.05,-G,X.mortbois),(m,.86,H+.86),0,1.)
    # le phare, la potence, la vie du quai
    O+=phare_m((2.55,2.10,H))+potence_m((1.35,.10,H),-G+.42)+sechoir_m((3.28,-.05,H),G-.08,1.55,1.20)
    O+=cercueil_b((1.12,1.42,H),G-.10,1.42,.17,X.mortbois)+cercueil_b((1.12,2.18,H),G+.08,1.50,.16,X.taillee)
    O+=tonneau_b((-3.35,-.35,H),.23,.58)+tonneau_b((-3.32,-.90,H),.21,.54)+urne((-3.30,.28,H),1.25)+urne((.62,-.98,H),1.15)+urne((.92,-1.14,H),.95)+tas_cranes((2.35,-.95,H),.30,6,.30,95)+tas_cranes((-3.30,.72,H),.22,3,.28,96)
    O+=ici(NV.rouleau((0,0,0),.11,5),(-2.20,-2.05,H-.02),0,1.7)+ici(NV.rouleau((0,0,0),.11,5),(1.30,-1.98,H-.02),0,1.6)+ici(NV.tas_filet((0,0,0),.5),(-2.35,-3.30,H-.03),0,1.35)+ici(NV.ancre_((0,0,0),0,1),(2.92,-1.05,H+.02),.5,1.75)+[o for i in range(5) for o in arete((2.12+.13*i,-3.0+.05*(i%2),H-.01),U(.40,.50),U(-.3,.3)+pi,False)]
    for s in(-1,1): O+=gonfalon((s*3.02,-4.66,H-.05),0,2.35,.62,1.45,97+s)+[tube('potel',[(s*1.62,-2.27,H-.4),(s*1.62,-2.27,H+1.05),(s*1.62,-2.42,H+1.22),(s*1.62,-2.58,H+1.10)],.034,X.rouille,res=2)]+lanterne_v((s*1.62,-2.58,H+1.08),1.35,8)
    O+=gisant((2.32,-4.30,H-.02),1.55,.2,'assis')+gisant((.35,.55,H),1.6,-.5,'assis')
    # la barque du passeur à l'amarre, son cercueil ; une carcasse échouée, les tombes des noyés
    c,D=barque_m(2.05,.74,.27,.34,.22,5,(.34,),0,.0,True); B_+=ici(D+ici(cercueil_b((0,0,0),0,.80,-G,X.mortbois),(0,.30,.18),0),(.10,-3.55,0),.25,1.50)
    O+=[tube('am',[(-.20,-2.33,H+.02),(-.08,-2.42,.36),(-.02,-2.40,.46)],.020,X.corde,res=2)]
    c,D=barque_m(1.75,.70,.26,.20,.16,5,(),0,0.,False); B_+=ici(penche(D,(0,0,.62),'Y',2.35),(1.75,4.18,.02),G-.10,1.40)
    O+=tombe((-3.35,4.05,0),.2,.95,'ogive',-.12)+tombe((-2.45,4.30,0),-.1,.85,'croix',.08)+tombe((-1.55,4.10,0),.12,.80,'ronde',-.10)+tombe((3.65,3.90,0),-.25,.85,'ogive',.1)+arbre_mort((-4.05,3.05,0),2.6,97,.14)+arbre_mort((3.35,4.35,0),2.4,98,.13)+cloture_os([(-.75,4.35),(.55,4.40)],.66,.9)
    O+=rochers([(-4.35,.9,.36),(-4.45,2.3,.42),(4.4,1.4,.36),(4.3,3.1,.44),(.95,4.75,.30),(-4.15,-1.15,.30),(4.2,-1.05,.34),(-3.98,-1.9,.20),(3.98,-1.85,.22),(-2.4,4.8,.30)],61)+ronces((-4.35,1.55,0),1.3,4,98)+ronces((4.40,2.25,0),1.4,4,99)+ronces((-.35,4.70,0),1.1,3,100)+ossements_sol([(-4.35,.05),(4.45,.35),(.25,4.75),(2.85,4.65),(-3.0,4.75)],97)+mousse_([(-3.75,-1.3,.35,.18),(3.75,.55,.45,.18),(-2.9,3.5,.5,.2)])
    return O+B_+verdure(bord(4.75,4.55,80,.88,1.08,lambda x,y:y<-.1,5),.09,.21)
def _port_m(phi,x,y):
    a=phi*pi/180; t=M.Rotation(-TOUR,4,'Z')@V((x,y,0)); return lambda:(matieres_nav_m(),ici(port_m(.1-a),tuple(t),a-TOUR))[1]
MB.PLANS_MORTS|={k:(_port_m(*q),17.4,15.6,8.7,9.0) for k,q in {'port':(10,0,.2),'port-sud-est':(50,-.67,1.04),'port-est':(80,-.75,0),'port-nord-est':(130,-.67,-1.04),'port-nord':(170,0,-.2),'port-nord-ouest':(-130,.67,-1.04),'port-ouest':(-80,.75,0),'port-sud-ouest':(-50,.67,1.04)}.items()}
