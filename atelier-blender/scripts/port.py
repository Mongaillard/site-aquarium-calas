# port.py : le port des Atlantes, à cheval sur la rive ; une image par façon d'être tourné vers l'eau.
# Repère des bâtiments : 13 pixels monde par unité ; l'eau est vers -Y. L'emprise fait 7,4 unités de côté.
from batis import *
from vivant import *
import navires as NV
def pilotis(x,y,h,r=.10): return [tube('pil',[(x,y,0),(x+U(-.02,.02),y+U(-.02,.02),h)],r,X.tronc,res=4),rond('pcg',(x,y,h-.10),[(r*1.18,0),(r*1.24,.05),(r*1.10,.08)],X.corde,12),rond('pcg',(x,y,h),[(r*1.05,0),(.001,.10)],X.tronc,12),rond('alg',(x,y,0),[(r*1.12,0),(r*1.10,.10),(r*1.0,.16)],X.mousse_eau,12)]
def jetee(x0,x1,y0,y1,z,pas=.17):
    """un ponton : planches en travers, longerons, pilotis à colliers de corde"""
    n=int((y0-y1)/pas); O=[amas('pla',[(((x0+x1)/2+U(-.03,.03),y1+(i+.5)*pas,z+U(-.008,.008)),((x1-x0)/2+U(0,.05),pas*.45,.032),U(-.012,.012)) for i in range(n)],X.pontb,.012)]
    for x in(x0+.10,x1-.10): O+=[boite('lon',x-.06,x+.06,y1+.05,y0,z-.17,z-.04,X.poutre,.015)]
    m=max(2,round((y0-y1)/1.15))
    for i in range(m+1):
        y=y1+.12+(y0-y1-.25)*i/m
        for x in(x0-.05,x1+.05): O+=pilotis(x,y,z+(.42 if i%2==0 else .12))
    return O
def bitte(p): return [rond('bit',p,[(.13,0),(.10,.08),(.09,.22),(.15,.30),(.14,.36),(.001,.40)],X.fer,16)]
def grue(p,a=0,h=2.5,l=1.7):
    """la grue à roue d'écureuil : mât haubané, flèche, palan et sa caisse suspendue"""
    q=V((l*.92,0,h*1.10)); O=[boite('gs',-.42,.42,-.42,.42,0,.16,X.mur2,.04),tube('gm',[(0,0,.1),(0,0,h)],.10,X.poutre,res=4),tube('gf',[(-.55,0,h*.42),(0,0,h*.70),tuple(q)],lambda s:.080-.028*s,X.boisc2,res=4),tube('gh',[(0,0,h),tuple(q)],.020,X.corde,res=1),tube('gh2',[(0,0,h),(-.55,0,h*.42)],.020,X.corde,res=1),tube('gj',[(.30,0,.15),(0,0,h*.48)],.05,X.poutre,res=2),tube('gj',[(-.30,0,.15),(0,0,h*.48)],.05,X.poutre,res=2),*spheres([(0,0,h+.05)],.10,X.dore)]
    O+=[rond('pou',(0,0,0),[(.09,-.03),(.06,0),(.09,.03)],X.fer,14)]; O[-1].matrix_basis=M.Translation(q-V((.06,0,.10)))@M.Rotation(pi/2,4,'X')
    b=q.z-1.35; O+=[tube('gc',[tuple(q-V((.0,0,.12))),(q.x,0,b+.62)],.014,X.corde,res=1)]+[tube('gc2',[(q.x,0,b+.62),(q.x+sx*.20,sy*.20,b+.40)],.012,X.corde,res=1) for sx in(-1,1) for sy in(-1,1)]+ici(caisse((0,0,0),.40,.0),(q.x,0,b))
    O+=ici(roue((0,0,.52),.46,pi/2,.05),(-.10,.34,0)); return ici(O,p,a)
def quai(x0,x1,y0,y1,h):
    """le môle : assises de pierre de taille, couronnement clair, dallage"""
    O=[boite('mo',x0,x1,y0,y1,0,h-.05,X.mur2,.03)]; b=[]
    for a_,b_,n_ in(((x0,y0),(x1,y0),0),((x1,y0),(x1,y1),1),((x1,y1),(x0,y1),2),((x0,y1),(x0,y0),3)):
        d=V((b_[0]-a_[0],b_[1]-a_[1],0)); l=d.length; u=d/l; nn=V((u.y,-u.x,0)); ang=math.atan2(u.y,u.x)
        for r in range(2):
            x=-.0+(r%2)*.25
            while x<l: w=min(U(.48,.74),l-x+.02); c=V((a_[0],a_[1],0))+u*(x+w/2)+nn*.02; b.append(((c.x,c.y,(r+.5)*(h-.08)/2),(w/2-.018,.075,(h-.08)/4-.016),ang)); x+=w
    O+=[amas('ass',b,X.pave2,.022)]; c=[]
    for a_,b_ in(((x0,y0),(x1,y0)),((x1,y0),(x1,y1)),((x1,y1),(x0,y1)),((x0,y1),(x0,y0))):
        d=V((b_[0]-a_[0],b_[1]-a_[1],0)); l=d.length; u=d/l; n=round(l/.62); ang=math.atan2(u.y,u.x)
        for i in range(n): q=V((a_[0],a_[1],0))+u*(l*(i+.5)/n); c.append(((q.x,q.y,h-.015),(l/n/2-.012,.17,.055),ang))
    return O+[amas('cou',c,X.brute if getattr(X,'orque',False) else X.blanc,.022)]
def etal_poissons(p,a=0): return ici([boite('ep0',-.62,.62,-.28,.28,.42,.47,X.pontb,.012)]+[tube('ep1',[(x,y,0),(x,y,.43)],.035,X.poutre,res=2) for x in(-.55,.55) for y in(-.22,.22)]+[o for i in range(11) for o in ici(NV.poisson((0,0,0),.26,0,0),(-.50+.10*i,U(-.05,.05)-.10,.50),pi/2+U(-.15,.15))]+[o for x in(-.36,.12,.50) for o in ici(NV.panier((0,0,0),.15,.13,8),(x,.13,.47),0,.85)],p,a)
def sechoir(p,a=0,l=1.7,h=1.05):
    """les filets sèchent, les poissons aussi"""
    O=[tube('se1',[(x,0,0),(x,0,h+.08)],.045,X.poutre,res=2) for x in(-l/2,l/2)]+[tube('se2',[(-l/2-.12,0,h),(l/2+.12,0,h)],.032,X.boisc2,res=2)]; vs=[]
    f=lambda u,v:V((-l/2+.10+(l-.20)*u,.10*sin(u*9)*v+.05*v,h-.02-(h*.80)*v-.10*sin(pi*u*2)*v*.5)); n,m=22,10
    for i in range(n):
        for j in range(m): O.append(tube('fi',[f(i/n,j/m),f((i+1)/n,(j+1)/m)] if (i+j)%2 else [f((i+1)/n,j/m),f(i/n,(j+1)/m)],.010,X.filet,res=1))
    return ici(O+spheres([f(i/8,1) for i in range(9)],.050,X.liege),p,a)
def halle_mer(H):
    O=[]
    # la halle : deux nefs, arcades vers l'eau, toits de tuiles bleues, tour du phare
    b=1.55; O+=[boite('hal',-3.05,1.05,.70,2.95,H,H+b,X.mur,.03)]+bandeau(-3.05,1.05,.70,2.95,H+b-.05)+toit_croupe(-3.05,1.05,.70,2.95,H+b+.24,.95,.24)
    for x in(-2.42,-1.36,-.30): O+=vantaux(x,H,.66,1.08,.69,x!=-1.36)+arc_claveaux(x,H,.66,1.08,.69,.13,.07,7)
    for y in(1.30,2.25): O+=ici(fenetre(0,.62,.34,.55,0),(-3.06,y,H),-pi/2)
    for x in(-2.35,-1.0,.35): O+=ici(fenetre(0,.62,.34,.55,0),(-x-2.0,2.97,H),pi)
    for x in(-2.35,-.55): O+=lucarne((x,.98,H+b+.62),0,.40)
    O+=ici(fanion(.42,1.20),(-1.89,.66,H+1.40))+ici(fanion(.42,1.20),(-.83,.66,H+1.40))
    # le phare : tour ronde, galerie, lanterne et son feu
    px,py=2.35,2.15; O+=[rond('ph',(px,py,H),[(1.02,0),(1.02,.22),(.88,.28),(.80,1.6),(.70,3.05),(.86,3.15),(.90,3.28),(.90,3.36),(.62,3.36)],X.mur,32),rond('phb',(px,py,H+1.72),[(.815,0),(.83,.03),(.815,.24),(.80,.27)],X.drap,32),rond('pho',(px,py,H+1.68),[(.83,0),(.85,.03),(.83,.06)],X.dore,32),rond('pho',(px,py,H+1.96),[(.81,0),(.83,.03),(.81,.06)],X.dore,32),rond('phc',(px,py,H+3.05),[(.74,0),(.95,.12),(.98,.24),(.94,.32),(.60,.34)],X.blanc,32)]
    O+=[tube('phg',[(px+.90*cos(tau*i/24),py+.90*sin(tau*i/24),H+3.72) for i in range(25)],.026,X.dore,res=2)]+[tube('php',[(px+.90*cos(tau*i/16),py+.90*sin(tau*i/16),H+3.36),(px+.90*cos(tau*i/16),py+.90*sin(tau*i/16),H+3.72)],.018,X.dore,res=2) for i in range(16)]
    O+=[tube('phl',[(px+.46*cos(tau*i/6+.3),py+.46*sin(tau*i/6+.3),H+3.36),(px+.46*cos(tau*i/6+.3),py+.46*sin(tau*i/6+.3),H+4.20)],.045,X.blanc,res=3) for i in range(6)]+[o for o in coupole((px,py,H+4.20),.66,.62,22,7,8,.62)]+[cyl('phf',(px,py,H+3.36),.26,.30,.20,X.fer,16)]+ici(flammes((0,0,0),.20,.52,11),(px,py,H+3.52))
    for an,z in((-pi/2,.75),(-pi/2,2.35),(0,1.2),(0,2.5),(pi/2,1.0)): r=.88-.055*z; O+=ici(fenetre(0,0,.20,.40,0),(px+r*cos(an),py+r*sin(an),H+z),an+pi/2)
    O+=ici(vantaux(0,0,.50,.95,0)+arc_claveaux(0,0,.50,.95,0,.11,.07,7),(px,py-1.0,H))
    return O
def halle_orque(H):
    """la halle des orques : côtes et peaux face à l'eau, tour de guet à brasier en guise de phare"""
    import orques_bat as OB; O=[]
    O+=ici(OB.grande_halle(-1.25,1.25,-2.05,2.05,0,2.15,6,X.peau,(1,3)),(-1.0,1.85,H),pi/2)+[boite('nuit',-2.95,.95,1.0,1.1,H,H+1.2,X.noir,0)]
    O+=ici(OB.crane_g((0,0,0),1.05,0,1.1,True),(1.25,1.85,H+1.25),pi/2)+[OB.defense_((x,.35,H),(x,1.55,H+2.25),(0,-.45,.25),.13) for x in(-2.55,-1.0,.55)]
    O+=ici(OB.guet((0,0,0),2.75,.66),(2.55,2.15,H))+ici(brasero((0,0,0),.5),(2.55,2.15,H+2.8))+OB.toile_peau((-3.35,.05,H+1.35),(-1.75,.05,H+1.35),(-1.75,.95,H+1.75),(-3.35,.95,H+1.75),.10,X.peinte)
    return O+ici(OB.tas_cranes((0,0,0),4,.26),(1.55,.55,H))+ici(OB.sechoir((0,0,0),0,1.4),(1.35,.05,H))
def halle_mage(H):
    """la halle des mages : logis pâle à toit violet, phare à cristal"""
    import mages_bat as MB; O=MB.corps_m(-3.05,1.05,.75,2.95,H,1.55,1.35,'x')
    for x in(-2.42,-1.36,-.30): O+=MB.porte_m(.70,1.20,(x,.74,H+.02))
    O+=[o for x in(-1.89,-.83) for o in ici(fanion(.36,1.05),(x,.70,H+1.40))]+[o for x in(-2.2,-.6) for o in __import__('mages_bat2').lucarne_m((x,1.05,H+2.15),0,.54)]
    px,py=2.35,2.15; T=MB.tour_ronde((px,py,H),.80,2.75,.9,0,0,(.5,),(-pi/2,),6,.14,dec=.4); O+=[o for o in T if o.name.split('.')[0] not in('ecailles','dessous','ourlet','cercle','bague','etl')]
    z=H+2.75+.54+.62+.14; O+=[cyl('sommet',(px,py,z-.06),.92,.92,.10,X.blanc,36)]+[tube('gri',[(px+.72*cos(b),py+.72*sin(b),z),(px+.88*cos(b),py+.88*sin(b),z+.55),(px+.62*cos(b),py+.62*sin(b),z+1.05)],lambda u:.075*(1.05-.85*u),X.dore,res=3) for b in np.linspace(0,tau,7)[:-1]]+MB.gemme_((px,py,z+.10),1.55,X.gemme,.26)
    return O
def port(vent=-TOUR+.1):
    if getattr(X,'boreal',False): import boreens_port; return boreens_port.port_b(vent)   # les Boréens ont leur propre port, sur la même emprise
    graine(77); random.seed(77); O=[]; H=.52
    # la terre, derrière ; le môle ; les pontons
    r=autour(4.75,5.0,.36,5); O+=terre_battue(lambda a:min(r(a),.55/max(.001,-sin(a))) if sin(a)<0 else r(a),.72)
    O+=quai(-3.75,3.75,-1.55,3.45,H)+dallage(lambda x,y:1 if abs(x)<3.55 and -1.38<y<3.25 else 0,-3.6,3.6,-1.4,3.3,.40,X.pave,H+.012)
    O+=jetee(-2.95,-1.75,-1.50,-4.75,H-.06)+jetee(1.75,2.95,-1.50,-4.75,H-.06)+jetee(-1.75,1.75,-1.50,-2.35,H-.06)
    if getattr(X,'orque',False): O+=halle_orque(H)
    elif getattr(X,'mage',False): O+=halle_mage(H)
    else: O+=halle_mer(H)
    # la grue, les amarres, la vie du quai
    O+=grue((.95,-.75,H),-pi/2-.35)+etal_poissons((-2.60,-.42,H),.05)+ici(auvent(1.7,.85,1.05,1.45,8),(-2.60,-.10,H))+sechoir((3.35,.10,H),pi/2+.10,1.6,1.0)
    O+=caisse((-.95,-.85,H),.42,.2,0)+caisse((-.50,-.95,H),.38,-.25,2)+caisse((-.80,-.82,H+.42),.32,.5)+tonneau((-1.32,-1.02,H),.20,.52)+tonneau((.10,.18,H),.20,.52)+tonneau((.52,.30,H),.19,.50)+jarre((-3.35,.60,H),.55)+jarre((-3.42,.18,H),.42,X.lin)+sac((.35,-1.10,H),.32)+sac((.12,-1.22,H),.28)+ici(NV.panier((0,0,0),.16,.15,12),(-1.62,-.25,H),0,1.35)+ici(NV.panier((0,0,0),.16,.15,12),(-1.25,.18,H),0,1.25)+ici(NV.panier((0,0,0),.16,.15,12),(2.35,-3.2,H),0,1.25)
    O+=ici(NV.rouleau((0,0,0),.11,5),(-2.15,-1.18,H),0,1.7)+ici(NV.rouleau((0,0,0),.11,5),(1.55,-1.72,H-.02),0,1.6)+ici(NV.tas_filet((0,0,0),.5),(-2.30,-3.0,H-.03),0,1.35)+ici(NV.ancre_((0,0,0),0,1),(2.75,-1.05,H),.5,1.75)
    for x in(-3.35,-.0,3.40): O+=bitte((x,-1.36,H))
    for x,y in((-1.88,-4.45),(-2.82,-2.6),(1.88,-4.45),(2.82,-2.6)): O+=bitte((x,y,H-.04))
    for s in(-1,1): O+=drapeau((s*2.98+(-.05 if s<0 else .05),-4.72,H),1.75,.95,.44,vent)+[tube('lpp',[(s*1.62,-2.28,H),(s*1.62,-2.28,H+.95)],.035,X.poutre,res=2)]+ici(NV.fanal((0,0,0),1),(s*1.62,-2.28,H+1.02),0,2.1)
    # une barque à l'amarre, entre les pontons ; des bouées, des rochers et de l'herbe à terre
    c=NV.Coque(1.75,.70,.27,.10,.16,.10,2.1,3.0); br=NV.virures(c,5,[X.brai,X.bord,X.bord,X.peintb,X.peint],.010,26)+NV.dedans(c,X.bord,.12,20,6)+NV.fond(c,.03)+NV.lisse_(c,1,.020,X.boisc2,.003)+[boite('bn',-c.large(t,.18)+.03,c.large(t,.18)-.03,c.y(t)-.05,c.y(t)+.05,.17,.195,X.pontb,.006) for t in(.30,.62)]+[tube('av',[c.p(.35,1,s,-.07)+V((0,.25,.03)),c.p(.75,1,s,-.07)],.012,X.pontb,res=2) for s in(-1,1)]; O+=ici(br,(.15,-3.55,0),.25,1.55)+[tube('am',[(-.10,-2.35,H),(-.02,-2.55,.42),(.0,-2.62,.38)],.018,X.corde,res=2)]
    O+=rocaille([(-4.35,.9,.36),(-4.45,2.6,.42),(-3.4,4.35,.34),(4.4,1.4,.36),(4.3,3.1,.44),(1.2,4.5,.32),(-4.15,-1.35,.30),(4.2,-1.2,.34),(-3.95,-2.0,.20),(3.95,-1.95,.22)],6)
    for x,y,k in((-3.9,3.75,2.3),(-2.6,4.15,2.9),(.35,4.2,2.7),(3.75,3.95,2.1)):
        if getattr(X,'soleil',False): import solariens; O+=solariens.palmier((x,y,0),k*.92)
        elif getattr(X,'mage',False): import mages_bat; O+=mages_bat.bouleau((x,y,0),k*1.05,int(abs(x*3)))
        elif getattr(X,'orque',False): import orques_bat as OB; O+=OB.totem((x,y,0),1.9,.1) if x<-3 or x>3 else OB.pieux([(x-.9,y),(x+.9,y)],1.05,.11)
        else: O+=cypres_((x,y,0),k,.26)
    for x,y,l,f in((-4.25,1.75,.46,'bleu'),(4.3,2.2,.42,'blanc'),(-1.2,4.15,.46,'blanc'),(1.9,4.05,.44,'bleu'),(-4.3,.0,.36,None)): O+=buisson_((x,y,0),l,f)
    O+=verdure([q for q in bord(4.75,4.55,80,.88,1.08,lambda x,y:y<-.1,5)]); return O
def matieres_port():
    NV.X=X; m=NV.matieres_navires; import batis as B; av=(B.matieres_batis,NV.matieres_batis,NV.matieres_vives); NV.matieres_batis=NV.matieres_vives=lambda:None; m(); NV.matieres_batis,NV.matieres_vives=av[1:]; X.mousse_eau=m_uni('mousse_eau',(.035,.075,.030),.9,0,.4,14)
    if getattr(X,'boreal',False): import coques_nor; coques_nor.matieres_nor(); X.mousse_eau=m_uni('mousse_eaub',(.050,.062,.030),.9,0,.4,14)
