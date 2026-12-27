# orques_bat2.py : les douze autres bâtiments des orques
from orques_bat import *
import orques_bat as OB
def solo2(g): return terre_battue(autour(3.95,3.95,.40,g),.70)
def solo3(g): return terre_battue(autour(5.75,5.75,.45,g),.72)
def herbeo2(g,saute=lambda x,y:False): return verdure(bord(3.6,3.6,58,.88,1.06,saute,g),.08,.20)
def herbeo3(g,saute=lambda x,y:False): return verdure(bord(5.25,5.25,85,.88,1.07,saute,g),.09,.22)
def rocs(P,g=0): return [roc((x,y,.05),(s,s*.85,s*.72),2300+g*17+i) for i,(x,y,s) in enumerate(P)]
def champignon(p,h=.5,r=.26,m=None):
    """un gros champignon des marais : pied pâle, chapeau rond tacheté"""
    a=U(-.06,.06); return [tube('cpd',[p,(p[0]+a*.5,p[1],p[2]+h*.5),(p[0]+a,p[1],p[2]+h*.86)],lambda u:r*(.36-.14*u),X.pied_,res=3),rond('cch',(p[0]+a,p[1],p[2]+h*.70),[(r*.30,.0),(r*.95,.02),(r,r*.16),(r*.86,r*.46),(r*.52,r*.72),(.001,r*.82)],m or X.chap,18)]
def arche_defenses(x,y,l,h,r=.16): return [defense_((x+k*l*.62,y,0),(x+k*l*.10,y-.10,h),(k*l*.36,0,h*.10),r) for k in(-1,1)]+[o for k in(-1,1) for o in ligature((x+k*l*.63,y,.22),r*1.10,4)]
def mur_rondins(a,b,h,r=.13,mat=None):
    """un mur de troncs couchés l'un sur l'autre, bouts sciés"""
    a,b=V((*a,0)),V((*b,0)); n=max(2,round(h/(r*1.85))); O=[]
    for i in range(n): e=(b-a).normalized()*U(.08,.16); O+=rondin(a-e+V((0,0,r+i*r*1.85)),b+e+V((0,0,r+i*r*1.85)),r*U(.94,1.05))
    return O
def cabane(l,d,h,f,p=(0,0,0),a=0,porte=True,peau=None):
    """une cabane : murs de rondins croisés, toit de peaux et de chaume tenu par des perches, crâne au pignon"""
    O=mur_rondins((-l/2,-d/2),(l/2,-d/2),h)+mur_rondins((-l/2,d/2),(l/2,d/2),h)+mur_rondins((l/2,-d/2),(l/2,d/2),h)+mur_rondins((-l/2,-d/2),(-l/2,d/2),h); e=.30; z=h+f
    for y in(-d/2,d/2): O.append(biseaute('pig',[(-l/2,y-.06,h-.05),(l/2,y-.06,h-.05),(0,y-.06,z-.08),(-l/2,y+.06,h-.05),(l/2,y+.06,h-.05),(0,y+.06,z-.08)],[(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)],X.planche,.01))
    k=f/(l/2); m1,m2=peau or(X.peau,X.peau)
    O+=toile_peau((l/2+e,-d/2-e,h-e*k),(l/2+e,d/2+e,h-e*k),(0,d/2+e,z+.05),(0,-d/2-e,z+.05),.05,m1)+toile_peau((-l/2-e,d/2+e,h-e*k),(-l/2-e,-d/2-e,h-e*k),(0,-d/2-e,z+.05),(0,d/2+e,z+.05),.05,m2)
    for y in np.linspace(-d/2-e*.7,d/2+e*.7,max(3,int(d/.7))): O+=[tube('per',[(s*(l/2+e*1.15),y,h-e*1.15*k+.09),(-s*.24,y,z+.28)],.050,X.pieu,res=2) for s in(-1,1)]
    O+=[tube('fait',[(0,-d/2-e*1.3,z+.12),(0,d/2+e*1.3,z+.12)],.065,X.pieu,res=2)]
    if porte: O+=[boite('po',-.34,.34,-d/2-.20,-d/2-.10,0,min(h*.95,1.25),X.noir,0),*[tube('pom',[(s*.40,-d/2-.22,0),(s*.34,-d/2-.22,min(h*.98,1.32))],.070,X.osse,res=3) for s in(-1,1)],tube('pol',[(-.52,-d/2-.22,min(h*.98,1.32)),(.52,-d/2-.22,min(h*.98,1.32))],.070,X.osse,res=3)]+crane_g((0,-d/2-.24,h+f*.34),.46,0,.9,dents=False)
    return ici(O,p,a)
def maison():
    graine(521); O=solo2(31)+tente((-.75,.85,0),1.62,3.15,-TOUR*.35,.70,9,None,True,True)+tente((1.65,1.55,0),1.02,2.05,-TOUR*.7,.52,7,X.peau2)
    O+=crane_g((-.42,-.98,1.62),.62,.12,1.0,dents=True)+marmite((.95,-1.25,0),.82)+sechoir((-2.35,-1.55,0),.45,1.35)+totem((2.45,-.55,0),1.55,-.3,.80)+tas_cranes((-1.95,-.35,0),3,.24)
    O+=cloture([(-2.75,-2.45),(-1.25,-2.65)],.50)+cloture([(.15,-2.65),(2.35,-2.35)],.50)+tonneau((2.35,.55,0),.21,.54)+caisse((2.65,.95,0),.38,.3,3)+[tube('bille',[(-.25,-1.75,.13),(.35,-2.0,.13)],.13,X.tronc,res=3)]
    O+=dallage(lambda x,y:.7 if abs(x+.45)<.42 and y<-1.1 else 0,-1.2,.3,-3.3,-1,.40,X.pave,.03)+rocs([(-3.1,-.9,.26),(3.0,-1.7,.24),(-3.05,1.7,.30),(2.95,2.1,.28),(.3,3.0,.24)],1); return O+herbeo2(31,lambda x,y:-1.2<x<.2 and y<-2)
def moulin():
    """le moulin à vent des orques : tour de troncs, quatre ailes de peaux sur des côtes de géant"""
    graine(522); O=solo2(32); x0,y0=-.35,.65; H=3.3
    for i in range(14): b=tau*i/14; O.append(tube('mt',[(x0+1.42*cos(b),y0+1.42*sin(b),0),(x0+.98*cos(b),y0+.98*sin(b),H)],.205,X.pieu,res=3))
    for z in(.42,1.55,2.85): r=1.42-.44*z/H+.19; O+=[tube('ce',[(x0+r*cos(tau*i/24),y0+r*sin(tau*i/24),z+.03*k) for i in range(25)],.042,X.corde if z!=1.55 else X.drap,res=2) for k in(-1,1)]
    O+=[cyl('int',(x0,y0,0),1.25,.85,H,X.noir,16)]+tente((x0,y0,H-.05),1.38,1.35,0,0,10,X.peau,True)+[boite('po',x0-.36,x0+.36,y0-1.66,y0-1.1,0,1.18,X.noir,0)]+[tube('pj',[(x0+s*.42,y0-1.66,0),(x0+s*.36,y0-1.58,1.28)],.075,X.osse,res=3) for s in(-1,1)]+[tube('pj',[(x0-.55,y0-1.60,1.28),(x0+.55,y0-1.60,1.28)],.075,X.osse,res=3)]
    hy=y0-1.55; hz=H-.35; A=[tube('axe',[(x0,hy+.0,hz),(x0,y0,hz)],.12,X.pieu,res=3)]
    for k in range(4):
        q=[defense_((0,0,.1),(.10,0,2.45),(-.22,0,0),.105,pointe_=.80)]+toile_peau((.05,-.02,.55),(.05,-.02,2.20),(.78,-.10,2.0),(.70,-.06,.62),.05,X.peinte if k%2 else X.peau,10,6,False)+[tube('la',[(-.06,-.03,z),(.78,-.10,z*.97)],.028,X.pieu,res=2) for z in(.62,1.15,1.65,2.10)]; A+=ici(penche(q,(0,0,0),'Y',tau*k/4+.42),(x0,hy,hz))
    O+=A+crane_g((x0,hy-.06,hz-.10),.40,0,.8,dents=False)
    O+=[penche([rond('meule',(0,0,-.07),[(.09,0),(.46,0),(.48,.02),(.48,.14),(.46,.16),(.09,.16)],X.brute,24)],(1.55,-.95,.46),'X',G-.22)[0]]+[o for x,y in((.95,-1.55),(1.30,-1.72),(1.70,-1.60),(1.32,-1.45)) for o in sac((x,y,0),.36)]+cabane(1.35,1.5,.95,.72,(2.05,1.10,0),0)+charrette((1.85,-2.35,0),-.25,'foin')+tonneau((-1.95,-1.05,0),.21,.54)+caisse((-2.35,-.65,0),.42,.3)
    O+=pieux([(-2.95,1.0),(-2.55,2.45),(-1.0,3.0)],.95,.095)+etendard_o((-2.45,-2.05,0),1.75,.2,.50)+[ble((U(-2.9,-2.0),U(-1.6,.6),0),.5) for _ in range(12)]+rocs([(-3.1,-.6,.24),(3.0,-.5,.26),(3.0,2.2,.28),(.6,2.95,.26)],2); return O+herbeo2(32)
def camp_bucherons():
    graine(523); O=solo2(33); O+=toile_peau((-1.55,-.15,1.55),(1.75,-.15,1.55),(1.75,2.25,2.25),(-1.55,2.25,2.25),.13,X.peau)+toile_peau((1.75,2.95,1.50),(-1.55,2.95,1.50),(-1.55,2.25,2.25),(1.75,2.25,2.25),.05,X.peinte)
    for x in(-1.50,.10,1.70): O+=poteau((x,-.12,0),1.62,.095)+poteau((x,2.25,0),2.42,.11)+[tube('tr',[(x,-.45,1.46),(x,2.55,2.42)],.055,X.pieu,res=2)]
    O+=[tube('sab',[(-1.95,-.12,1.56),(2.15,-.12,1.56)],.075,X.pieu,res=2)]+mur_rondins((-1.55,2.55),(1.75,2.55),1.25)+pile_planches((-.45,1.65,0),0,1.6)+pile_planches((1.05,1.55,0),.08,1.0)+crane_g((.10,-.28,1.72),.46,0,1.,dents=False)
    O+=pile_rondins((-2.05,-1.55,0),.12,2.0,5,.175)+pile_rondins((2.65,.20,0),G+.05,1.9,4,.165)+[tube('gros',[(-.35,-2.45,.34),(1.75,-2.75,.34)],.33,X.tronc,res=5)]+[cyl('gb',(0,0,0),.29,.29,.02,X.aubier,18)]; o=O[-1]; o.matrix_basis=M.Translation((-.36,-2.449,.34))@M.Rotation(-G,4,'Y')@M.Rotation(.14,4,'X')
    O+=[cyl('bil',(.45,-.95,0),.30,.27,.42,X.ecorce,16),cyl('bi2',(.45,-.95,.415),.26,.26,.02,X.boisc2,16)]+ici(hache((0,0,0),0,-.75),(.68,-.92,.05),0,1.2)+ici(hache((0,0,0),0,.3),(1.15,-2.62,.55),.4,1.2)+[o for x,y,a in((.95,-.55,.4),(1.12,-1.05,1.9),(.15,-1.45,.9),(.72,-1.52,2.7),(.02,-.55,.2)) for o in buche((x,y),a)]+chevalet((2.05,-1.55,0),.4)
    O+=tente((-2.35,1.30,0),.92,1.85,.3,.5,7,X.peau2)+etendard_o((-2.95,-.55,0),1.75,.2,.5)+[tube('sou',[(2.9,1.75,0),(2.9,1.75,.30)],lambda q:.24-.05*q,X.ecorce,res=4),cyl('soc',(2.9,1.75,.29),.18,.18,.02,X.boisc2,14)]+[brins(26,.55,.035,2.2,X.ble,.020,.2,(U(-.3,1.4),U(-2.0,-.5),.01)) for _ in range(5)]
    return O+rocs([(-3.2,-2.2,.24),(3.1,-.9,.22),(-3.15,.5,.24),(.4,3.2,.26)],3)+herbeo2(33)
def camp_mineurs():
    """la mine : une gueule de bête ouverte dans le rocher"""
    graine(524); O=solo2(34)
    for i,(x,y,z,a_,b_,c_) in enumerate(((.95,1.95,.55,1.35,1.10,1.75),(2.15,1.45,.35,.95,.95,1.25),(-.25,1.85,.30,.90,.90,1.20),(2.05,.72,.25,.72,.55,1.15),(-.30,.95,.25,.55,.55,.95),(.95,2.70,.25,1.05,.65,1.10),(2.75,.75,.15,.55,.60,.75),(2.75,2.15,.2,.65,.65,.85),(-1.15,2.30,.15,.60,.60,.75),(.95,1.15,1.75,.95,.60,.72),(1.75,1.75,1.65,.60,.65,.80),(.10,1.70,1.45,.60,.60,.65),(2.95,-.05,.05,.32,.30,.32))): O.append(roc((x,y,z),(a_,b_,c_),1700+i,X.roche if i%3 else X.nue))
    O+=[roc((x,y,z),(r_*1.3,r_,r_),1760+i,X.filon) for i,(x,y,z,r_) in enumerate(((-.25,.55,1.15,.21),(2.05,.35,1.05,.22),(.95,.85,2.35,.24),(2.75,.35,.45,.20),(-.75,1.15,.70,.20),(1.75,1.25,2.15,.20)))]
    ex,ey=.92,.35; O+=[boite('trou',ex-.62,ex+.62,ey+.10,ey+1.0,0,1.45,X.noir,0)]+crane_g((ex,ey+.55,1.45),1.75,0,1.0,True)+[defense_((ex+k*.78,ey-.35,0),(ex+k*.34,ey-.62,1.15),(k*.22,-.10,.1),.115) for k in(-1,1)]
    O+=rails((ex,ey+.6),(ex,-2.25))+wagonnet((ex,-1.15,.08),G)+tas_or((2.35,-1.55,0),.52,1)+tas_or((-.15,-.85,0),.34,2)+[boite('but',ex-.42,ex+.42,-2.42,-2.28,.05,.42,X.pieu,.02)]
    O+=cabane(1.5,1.7,1.15,.85,(-2.05,.55,0),0)+pioche((-1.15,-.55,0),.2,.12)+pioche((-1.35,-.55,0),.1,-.18)+tonneau((-2.85,-.75,0),.21,.52)+caisse((-.75,-1.95,0),.46,.2)+[*spheres([(-.75+U(-.15,.15),-1.95+U(-.15,.15),.37+U(0,.05)) for _ in range(14)],.062,X.pepite)]+feu_camp((-1.75,-1.85,0),.62)+etendard_o((2.75,-2.25,0),1.75,-.2,.5)
    return O+rocs([(3.05,-1.0,.28),(1.9,-2.75,.26),(-3.15,-1.4,.24),(.2,-2.9,.18),(3.2,1.3,.34),(-2.9,2.3,.34)],4)+herbeo2(34)
def ferme(etape=3):
    """la champignonnière : planches de boue où poussent les gros champignons des marais ; etape 0 à 2 : le champ qui pousse"""
    graine(525); s=2.62; O=solo2(35)+[boite('lab',-s,s,-s,s,-.02,.05,X.labour,0)]; n=9; vs=[];fs=[]; Y=[-s+.30+i*(2*s-.60)/(n-1) for i in range(n)]
    for y in Y:
        k=len(vs); m=40
        for j in range(m+1): x=-s+.10+(2*s-.20)*j/m; vs+=[(x,y-.25,.03),(x,y-.09,.17+U(-.02,.02)),(x,y+.09,.17+U(-.02,.02)),(x,y+.25,.03)]
        fs+=[(k+4*j+q,k+4*j+4+q,k+4*j+5+q,k+4*j+1+q) for j in range(m) for q in range(3)]
    O.append(objet('sillon',vs,fs,X.labour)); libre=lambda x,y:not(y>.95 and x>-.60) and abs(x+.35)>.26
    if etape==0: O+=[x for x in __import__('chantier').piquets([(-s*.98,-s*.98),(s*.98,-s*.98),(s*.98,s*.98),(-s*.98,s*.98)])]
    for i,y in enumerate(Y):
        for x in np.arange(-s+.28,s-.16,.40):
            x=float(x)+U(-.05,.05)+.20*(i%2)
            if not libre(x,y) or x>s-.2 or etape==0: continue
            e={1:.32,2:.68,3:1.}[etape]*U(.82,1.12); O+=champignon((x,y,.13),.42*e,.215*e,X.chap if i%3 else X.chap2)
            if etape>1 and U(0,1)<.5: O+=champignon((x+.15,y-.11,.12),.22*e,.10*e,X.chap2 if i%3 else X.chap)
    q=s+.18; O+=cloture([(-.75,-q),(-q,-q),(-q,q),(-.80,q)],.52)+cloture([(.05,-q),(q,-q),(q,q*.35)],.52)+[defense_((x,-q-.03,0),(x+k*.12,-q-.08,1.15),(-k*.22,0,0),.095) for x,k in((-.80,1),(.10,-1))]
    if etape:
        O+=toile_peau((-.75,1.05,1.05),(2.35,1.05,1.05),(2.35,2.65,1.60),(-.75,2.65,1.60),.10,X.peau if etape<3 else X.peinte)+[o for x in(-.68,.80,2.28) for o in poteau((x,1.10,0),1.12,.07)+poteau((x,2.60,0),1.68,.08)]+mur_rondins((-.70,2.62),(2.30,2.62),.9,.11)+tonneau((1.95,1.55,0),.22,.55)+caisse((1.35,1.65,0),.42,.1)+champignon((1.28,1.62,.34),.22,.16)+champignon((1.44,1.70,.34),.20,.14,X.chap2)+tas_cranes((-.05,1.75,0),2,.2)+jarre((.55,1.95,0),.55)
        O+=ici(epouvantail_o(),(1.35,-1.10,.10),.25)
        if etape==3: O+=charrette((1.55,-3.25,0),.12,None)+[o for i in range(9) for o in champignon((1.0+.13*i,-3.25+U(-.2,.2),.48),.20,.14,X.chap if i%2 else X.chap2)]
    return O+rocs([(-3.2,1.7,.22),(3.1,-.9,.18),(-1.6,-3.2,.16)],5)+herbeo2(35,lambda x,y:abs(x+.35)<.4 and y<0)
def epouvantail_o(): return [tube('em',[(0,0,0),(0,0,1.35)],.045,X.pieu,res=2),tube('eb',[(-.46,0,.98),(.46,0,.94)],.036,X.pieu,res=2),rond('er',(0,0,.42),[(.26,0),(.19,.28),(.13,.55),(.05,.60)],X.drap,12)]+crane_g((0,-.06,1.12),.42,0,1.,dents=False)
def tour_guet():
    """la tour des orques : un échafaud de troncs qui porte une nacelle à défenses, un brasier et un crâne"""
    graine(526); O=solo2(36); H=4.7; O+=guet((0,0,0),H,1.12)+echelle_((-.45,-1.62,0),H*.98,0,.46)+crane_g((.35,-1.36,H-.32),.95,0,1.1,True)+brasero((.25,.35,H+.05),.45)
    for a in(-2.4,-.75,.85,2.35): O.append(defense_((1.22*cos(a)*1.02,1.22*sin(a)*1.02,H-.25),(2.05*cos(a),2.05*sin(a),H+.85),(.32*cos(a),.32*sin(a),-.30),.115))
    O+=ici(fanion(.50,1.55),(-.62,-1.32,H-.12))+flanc(ici(fanion(.50,1.55),(-.55,-.02,H-.12))+ici(fanion(.50,1.55),(.55,-.02,H-.12)),1.32,0)
    O+=pieux([(-2.45,-1.55),(-2.65,.35),(-2.05,2.05),(-.25,2.65),(1.65,2.25)],1.25,.115)+herse([(2.55,-.35,-.1),(2.45,.65,.1),(1.75,-1.95,-.9),(-1.65,-2.35,3.9)],.95)
    O+=tas_cranes((1.55,-1.05,0),5,.32)+ratelier(1.35,(1.95,.95,0),G,6)+tonneau((1.85,1.75,0),.21,.54)+marmite((-1.95,-.45,0),.62)+drapeau((-.98,.98,H+1.4),2.2,1.10,.50,VENT)
    O+=dallage(lambda x,y:.7 if abs(x+.45)<.5 and y<-1.7 else 0,-1.2,.4,-3.3,-1.6,.40,X.pave,.03)+rocs([(-2.9,-2.0,.30),(2.95,1.6,.32),(2.6,-1.5,.26),(-3.0,1.4,.28),(.9,-2.9,.22),(.9,2.9,.26)],6); return O+herbeo2(36)
P2=(12.2,11.2,5.2,7.3); P3=(17.0,14.8,7.2,9.4)
# ======== 3×3
from atlantes import fleche
def bete_o(nom,p,a=0,s=1.): return modele(nom,p,a,s) if os.path.exists(f'{S}/perso/m-{nom}.blend') else []
def archerie():
    """le champ de tir : longue halle de peaux ouverte, cibles, arcs d'os"""
    graine(531); O=solo3(41); O+=grande_halle(-1.25,4.05,1.05,3.65,0,2.55,5,X.peau,(1,)) if False else []
    x0,x1,y0,y1,h=-1.45,3.95,.85,3.35,2.05; O+=toile_peau((x0-.35,y0-.45,h),(x1+.35,y0-.45,h),(x1+.35,2.1,h+1.15),(x0-.35,2.1,h+1.15),.10,X.peau,26,10)+toile_peau((x1+.35,y1+.45,h),(x0-.35,y1+.45,h),(x0-.35,2.1,h+1.15),(x1+.35,2.1,h+1.15),.10,X.peau,26,10)
    for x in(-1.35,.45,2.15,3.85): O+=[defense_((x,y0-.25,0),(x,2.35,h+1.75),(0,-.55,.55),.150,pointe_=.75),defense_((x,y1+.25,0),(x,1.85,h+1.75),(0,.55,.55),.150,pointe_=.75)]+penche(ligature((0,0,0),.17,4),(x,2.1,h+1.33),'Y',G)
    O+=toile_peau((-.55,y0-.52,h-.02),(1.45,y0-.52,h-.02),(1.45,2.0,h+1.20),(-.55,2.0,h+1.20),.10,X.peinte,14,10)+mur_rondins((x0,y1),(x1,y1),1.5)+mur_rondins((x0,1.6),(x0,y1),1.5)+[tube('ft',[(x0-.6,2.1,h+1.30),(x1+.7,2.1,h+1.30)],.095,X.pieu,res=3)]+flanc(crane_g((0,-.15,h+.55),1.05,0,1.1),x1+.28,2.1)
    O+=ratelier_o(1.5,(-.65,1.05,0))+ratelier_o(1.4,(1.35,1.05,0))+table(1.3,(3.05,1.15,0),0,2)[:3]+tonneau((3.55,2.35,0),.22,.55)+caisse((2.65,2.65,0),.44,.2)
    O+=[boite('pas',-4.1,-.5,-3.55,.35,0,.045,X.sable,0)]
    for x,y,r in((-3.65,-.05,.52),(-2.55,.10,.48)): O+=cible((x,y,.03),r,.45)
    for x,y in((-3.75,-.25),(-3.52,-.30),(-2.62,-.10),(-2.42,-.02)): O+=fleche((x,y,U(.62,.92)))
    O+=mannequin((-1.45,-.35,.03),.3)+mannequin((-4.05,-1.35,.03),.6)+[tube('lig',[(-3.6,-2.95,.09),(-.7,-2.95,.09)],.07,X.pieu,res=2)]+carquois((-2.65,-2.65,.04),9)+carquois((-1.25,-2.65,.04),9)+arc_((-3.05,-2.65,.04),.6)+arc_((-1.65,-2.62,.04),.3)
    O+=pieux([(-4.65,1.05),(-4.75,-1.2),(-4.55,-3.65),(-2.9,-3.95)],1.05,.110)+pieux([(-1.2,-3.95),(.35,-3.85)],1.05,.110)+arche_defenses(-2.05,-4.05,1.55,1.85,.15)
    O+=feu_camp((1.85,-1.55,0),.85)+sechoir((3.75,-1.05,0),.9,1.6)+totem((4.55,.55,0),2.1,-.5)+tente((3.75,-2.85,0),.95,1.95,-.5,.5,7,X.peau2)+tas_cranes((1.05,-2.85,0),6,.34)+tambour((2.85,-.35,0),.9)+tonneau((.55,-.35,0),.21,.54)+carquois((.95,-.25,0),9)
    O+=etendard_o((.15,-4.75,0),2.1,.05)+etendard_o((2.35,-4.35,0),2.1,-.1)+drapeau((-1.65,3.55,0),4.1,1.25,.52,VENT)+guet((-3.05,2.75,0),2.6,.72)
    return O+dallage(lambda x,y:.7 if abs(x+2.0)<.6 and y<-3.6 else 0,-3,-1,-5.3,-3.4,.44,X.pave,.03)+rocs([(-5.0,-.4,.34),(-5.0,2.1,.36),(-3.6,-4.75,.28),(4.75,-3.7,.32),(5.35,-.6,.26),(5.1,2.9,.34),(1.3,4.6,.3)],7)+herbeo3(41,lambda x,y:-2.8<x<-1.2 and y<-3)
def ratelier_o(l=1.3,p=(0,0,0),a=0,h=1.05): return ici([tube('rm',[(x,.05,0),(x,.05,h*.98)],.05,X.pieu,res=2) for x in(-l/2,l/2)]+[tube('rb',[(-l/2-.08,.05,h*.70),(l/2+.08,.05,h*.70)],.038,X.osse,res=2)]+[o for i in range(5) for o in arc_((-l/2+.12+i*(l-.34)/4,-.06,.03),0,h)],p,a)
def ecurie():
    """la bauge : l'enclos des sangliers de guerre, niches sous une côte de géant, auges, fumier et paille"""
    graine(532); O=solo3(42); y1=3.35
    O+=mur_rondins((-3.55,y1),(3.45,y1),1.35)+mur_rondins((3.45,.95),(3.45,y1),1.35)+mur_rondins((-3.55,.95),(-3.55,y1),1.35)+toile_peau((-3.95,.55,1.55),(3.85,.55,1.55),(3.85,3.0,2.65),(-3.95,3.0,2.65),.12,X.peau,30,10)+toile_peau((3.85,3.75,1.75),(-3.95,3.75,1.75),(-3.95,3.0,2.65),(3.85,3.0,2.65),.06,X.peau2,30,6)
    O+=toile_peau((-1.05,.45,1.58),(1.25,.45,1.58),(1.25,2.95,2.72),(-1.05,2.95,2.72),.12,X.peinte,16,10)
    for i,x in enumerate((-3.5,-1.75,0,1.75,3.4)): O+=[defense_((x,.65,0),(x,3.35,3.35),(0,-.72,.55),.155,pointe_=.70)]+penche(ligature((0,0,0),.17,4),(x,3.0,2.75),'Y',G)
    O+=[boite('nuit',-3.4,3.3,3.0,3.1,0,1.4,X.noir,0),tube('ft',[(-4.15,3.0,2.80),(4.05,3.0,2.80)],.090,X.pieu,res=3)]
    for x in(-2.6,-.9,.85,2.55): O+=cloture([(x-.72,.85),(x+.72,.85)],.72)+meule((x+.3,2.1,0),.5,.35)
    O+=bete_o('sanglier',(-2.55,1.35,0),.15,1.15)+bete_o('sanglier',(.90,1.45,0),-.20,1.10)
    # l'enclos de boue
    O+=[cyl('mare',(-2.35,-1.75,.02),1.25,1.2,.02,X.vase_,32)]+pieux([(-4.55,.45),(-4.75,-1.6),(-4.35,-3.65),(-2.2,-4.05),(-.55,-3.75)],.85,.105)+pieux([(-.35,-.15),(-.15,-1.45)],.85,.105)+bete_o('sanglier',(-2.75,-1.65,.0),-.7,1.20)+bete_o('sanglier',(-1.35,-2.65,0),1.9,1.12)
    O+=[boite('auge',-3.95,-2.55,-3.35,-2.9,0,.36,X.pieu,.04),boite('augee',-3.86,-2.64,-3.26,-2.99,.30,.33,X.soupe,0)]+arche_defenses(.45,-3.75,1.75,2.15,.17)+crane_g((.45,-3.85,2.05),.75,0,1.1)
    # la cour : selles, paille, forge à mors
    O+=charrette((3.65,-1.05,0),G+.35,'foin')+meule((2.35,-3.25,0),.60,.85)+botte((1.55,-2.85,0),.3)+botte((1.75,-2.55,0),1.1)+ratelier(1.4,(1.35,-.55,0),0,5)+tonneau((4.15,.35,0),.22,.55)+tonneau((4.55,.05,0),.20,.50)+totem((4.55,-2.35,0),2.15,-.4)+marmite((2.65,-1.15,0),.75,False)+tas_cranes((3.15,-3.85,0),5,.34)
    O+=etendard_o((-.75,-4.85,0),2.1,.05)+etendard_o((1.75,-4.85,0),2.1,-.05)+drapeau((3.45,3.45,0),4.0,1.25,.52,VENT)+drapeau((-3.55,3.45,0),4.0,1.25,.52,VENT)
    return O+dallage(lambda x,y:.75 if abs(x-.45)<.75 and y<-2.9 else 0,-.6,1.5,-5.2,-2.6,.44,X.pave,.03)+[brins(26,.7,.035,2.2,X.ble,.020,.2,(U(-3.2,2.8),U(.2,2.6),.01)) for _ in range(9)]+rocs([(-5.2,-.6,.34),(-5.0,2.4,.34),(-3.4,-4.65,.28),(5.25,-.9,.28),(4.75,-3.6,.30),(5.0,2.6,.34)],8)+herbeo3(42,lambda x,y:-.4<x<1.4 and y<-3)
def atelier_siege():
    """le chantier des machines : grande chèvre de troncs, bélier à cornes, catapulte, forge à ciel ouvert"""
    graine(533); O=solo3(43); O+=grande_halle(-1.35,3.05,.15,4.05,0,3.35,6,X.peau,(2,))+[boite('nuit',-1.05,2.75,.35,.45,0,2.3,X.noir,0)]
    O+=[tube('lin',[(-1.35,.02,2.15),(3.05,.02,2.15)],.12,X.pieu,res=3)]+arche_defenses(.85,-.10,2.95,2.75,.19)+crane_g((.85,-.05,2.55),1.45,0,1.1,True)
    O+=catapulte((.75,-2.05,.03),.10,1.25)+[roc((2.45+U(-.35,.35),-2.95+U(-.2,.2),.14),(.19,.17,.16),2900+i) for i in range(7)]+roc_([2.45,-2.95,.40])
    O+=belier_o((-2.75,-2.55,0),.22,1.12)
    # la chèvre
    c=(-3.05,1.25); O+=[tube('chv',[(c[0]+a,c[1]+b,0),(c[0]+a*.08,c[1]+b*.08,3.95)],lambda u:.12*(1.1-.3*u),X.pieu,res=3) for a,b in((-1.05,-.75),(1.05,-.75),(0,1.15))]+penche(ligature((0,0,0),.17,5),(c[0],c[1],3.62),'X',0)+[tube('cab',[(c[0],c[1],3.6),(c[0],c[1],1.55)],.022,X.corde,res=1)]+rondin((c[0]-.95,c[1]+.05,1.42),(c[0]+.95,c[1]-.05,1.42),.17)+[tube('elg',[(c[0]-.45,c[1],1.42),(c[0],c[1],1.85),(c[0]+.45,c[1],1.42)],.024,X.corde,res=2)]
    O+=pile_rondins((-3.75,-.75,0),G-.05,1.9,4,.17)+pile_planches((-2.15,.05,0),.2,1.6)+roue((3.45,-.35,.50),.50,.3,.07,.15)+roue((3.95,.15,.50),.50,1.0,.07,.12)+roue((3.35,.25,.44),.44,G,.06,.16)+chevalet((-1.25,-.85,0),.35)+[o for x,y,a in((-1.7,-1.25,.4),(-.75,-1.35,2.5),(-.4,-.95,1.2)) for o in buche((x,y),a)]
    O+=toile_peau((3.25,1.05,1.85),(3.25,3.25,1.85),(4.85,3.15,1.35),(4.85,1.15,1.35),.12,X.peinte)+poteau((4.80,1.20,0),1.42,.07)+poteau((4.80,3.10,0),1.42,.07)+enclume((3.95,1.65,0),.5)+brasero((4.25,2.45,0),.7)+tas_charbon((3.75,2.95,0),.36)
    O+=pieux([(-4.85,2.2),(-4.95,.2)],1.15,.115)+totem((3.95,-1.75,0),2.2,-.4)+tonneau((4.45,-.75,0),.22,.55)+caisse((3.35,-3.55,0),.46,.2)+etendard_o((-.95,-4.75,0),2.1,.05)+etendard_o((2.35,-4.65,0),2.1,-.05)+drapeau((3.05,4.15,0),4.3,1.30,.55,VENT)
    return O+dallage(lambda x,y:.6 if abs(x-.8)<1.3 and y<-.4 else 0,-.6,2.2,-5.0,-.2,.46,X.pave,.03)+[brins(24,.6,.035,2.2,X.ble,.020,.2,(U(-3.0,-.6),U(-1.8,.2),.01)) for _ in range(6)]+rocs([(-5.2,-1.6,.32),(-4.6,3.4,.36),(-4.3,-3.9,.28),(5.15,-1.6,.28),(4.75,-3.6,.28),(5.4,2.4,.30)],9)+herbeo3(43)
def roc_(p): return [roc(p,(.19,.17,.16),2990)]
def belier_o(p,a=0,s=1.):
    """le bélier orque : un tronc à tête de crâne cornu sous un toit de peaux, roues pleines"""
    O=[tube('lg',[(-1.15,k*.46,.42),(1.15,k*.46,.42)],.075,X.pieu,res=3) for k in(-1,1)]+[tube('tv',[(x,-.52,.42),(x,.52,.42)],.060,X.pieu,res=2) for x in(-.95,0,.95)]
    for x in(-.75,.75):
        for k in(-1,1): O+=penche([cyl('rp',(0,0,-.05),.34,.34,.10,X.planche,20),cyl('rm',(0,0,-.08),.08,.08,.16,X.ferbrut,10),anneau('rf',(0,0,-.045),.33,.36,.09,X.ferbrut,24)],(x,k*.62,.34),'X',G)
    O+=[tube('pt',[(x,k*.46,.42),(x,-k*.08,1.52)],.055,X.pieu,res=2) for x in(-.95,0,.95) for k in(-1,1)]+[tube('ft',[(-1.15,0,1.44),(1.15,0,1.44)],.065,X.pieu,res=2)]
    for k in(-1,1): O+=toile_peau((-1.2*k,k*-.62,.72),(1.2*k,k*-.62,.72),(1.2*k,0,1.52),(-1.2*k,0,1.52),.03,X.peinte if k<0 else X.peau,12,6)
    O+=rondin((-1.15,0,.74),(1.25,0,.74),.155)+[tube('cor',[(x,0,1.4),(x,0,.85)],.020,X.corde,res=1) for x in(-.6,.6)]+ici(crane_g((0,0,-.18),.72,0,1.15),(1.55,0,.72),G); return ici(O,p,a,s)
def caserne():
    """le fort des guerriers : palissade de pieux, porte aux défenses croisées, fosse de combat, hutte des armes"""
    graine(534); O=solo3(44); h=2.15; a,b0,b1=3.95,-3.35,3.85
    O+=pieux([(-1.25,b0),(-a,b0),(-a-.15,.3),(-a,b1),(0,b1+.25),(a,b1),(a+.15,.3),(a,b0),(1.25,b0)],h,.150)
    # la porte : deux tours de troncs, passerelle, crâne
    for k in(-1,1): O+=mur_rondins((k*1.05-.42,b0-.55),(k*1.05+.42,b0-.55),2.55,.15)+mur_rondins((k*1.05-.42,b0+.35),(k*1.05+.42,b0+.35),2.55,.15)+mur_rondins((k*1.05-.45,b0-.5),(k*1.05-.45,b0+.3),2.55,.15)+mur_rondins((k*1.05+.45,b0-.5),(k*1.05+.45,b0+.3),2.55,.15)+pieux([(k*1.05-.42,b0-.6),(k*1.05+.42,b0-.6)],0.85,.10)[:0]
    O+=plateforme(-1.65,1.65,b0-.70,b0+.50,2.72)+pieux_z([(-1.6,b0-.68),(1.6,b0-.68)],2.72,.62)+pieux_z([(1.62,b0-.66),(1.62,b0+.46)],2.72,.62)+pieux_z([(-1.62,b0+.46),(-1.62,b0-.66)],2.72,.62)+[boite('nuit',-.60,.60,b0-.10,b0-.02,0,2.35,X.noir,0)]
    O+=crane_g((0,b0-.72,2.35),1.55,0,1.15,True)+[defense_((k*1.95,b0-1.15,0),(k*.45,b0-1.35,3.05),(k*.55,-.10,.15),.19) for k in(-1,1)]+[o for k in(-1,1) for o in ici(fanion(.44,1.45),(k*1.12,b0-.74,2.45))]
    # la cour : fosse, mannequins, armes, hutte
    O+=[cyl('fos',(.15,-.15,.02),1.55,1.5,.03,X.sable,40)]+[defense_((.15+1.62*cos(q),-.15+1.62*sin(q),0),(.15+1.95*cos(q),-.15+1.95*sin(q),.85),(-.10*cos(q),-.10*sin(q),.05),.085,n=8) for q in np.linspace(0,tau,13)[:-1]]
    for x,y,k in((-.35,.15,.3),(.85,-.45,-.2),(.45,.65,.5)): O+=mannequin((x,y,.05),k-TOUR)
    O+=tente((-2.35,2.05,0),1.35,2.75,-TOUR*.9,.62,9)+tente((1.95,2.45,0),1.25,2.55,-TOUR*.4,.60,8,X.peau2)+ratelier(1.5,(3.35,1.15,0),-G,7)+ratelier_epees((-3.25,-.55,0),G,1.4)+tas_cranes((2.75,-1.75,0),6,.36)+tonneau((3.15,-.75,0),.22,.56)+tonneau((3.35,-.25,0),.20,.50)+feu_camp((-2.25,-1.55,0),.80)+tambour((-1.15,2.95,0),1.0)+totem((.15,2.75,0),2.6,0)
    # les tours d'angle
    O+=guet((a,b0,0),2.75,.70)+guet((-a,b1,0),2.9,.72)+[o for x,y,q in((-1.9,b0-.28,0),(-2.85,b0-.28,0),(2.15,b0-.28,0),(2.95,b0-.28,0)) for o in bouclier_o((x,y,1.25),.32,q)]+flanc([o for y in(-1.6,-.3,1.1,2.4) for o in bouclier_o((y,-.24,1.25),.32)],a+.12,0)
    O+=herse([(-3.1,-4.35,-1.3),(-2.3,-4.55,-1.5),(2.6,-4.5,-1.7),(3.4,-4.2,-1.2),(4.95,-1.6,-.1),(5.0,-.3,.1),(4.95,1.4,-.1)],1.05)+etendard_o((-1.65,-5.35,0),2.2,.1)+etendard_o((1.65,-5.35,0),2.2,-.1)+drapeau((a,b1,0),3.7,1.25,.55,VENT)
    return O+dallage(lambda x,y:.75 if abs(x)<.95 and y<b0-.3 else 0,-1.1,1.1,-6.1,-3.3,.46,X.pave,.03)+rocs([(-5.1,-2.6,.34),(-5.1,1.5,.36),(5.4,-3.1,.30),(5.3,3.0,.34),(-3.9,-4.9,.26),(3.9,-5.0,.28)],10)+herbeo3(44,lambda x,y:abs(x)<1.3 and y<-3.5)
def pieux_z(P,z,h): return ici(pieux(P,h,.085),(0,0,z))
def forge_():
    """la forge : un four de pierre noire à gueule ouverte, haute cheminée, enclumes, lames neuves"""
    graine(535); O=solo3(45); cx,cy=-1.35,1.35
    O+=[rond('four',(cx,cy,0),[(1.75,0),(1.72,.5),(1.48,1.5),(1.05,2.35),(.72,3.1),(.62,4.6),(.74,4.72),(.74,4.95),(.52,4.95),(.50,4.6)],X.mur,24)]+[roc((cx+1.75*cos(q),cy+1.75*sin(q),.18),(.42,.34,.40),3000+i) for i,q in enumerate(np.linspace(0,tau,12)[:-1])]+[tube('cer',[(cx+r*cos(tau*i/28),cy+r*sin(tau*i/28),z) for i in range(29)],.055,X.ferbrut,res=2) for r,z in((1.50,1.5),(1.08,2.35),(.70,3.5))]
    O+=flammes((cx,cy,4.75),.34,.85,12)+crane_g((cx,cy-1.55,.95),1.85,0,1.05,True)+[boite('gueu',cx-.46,cx+.46,cy-2.02,cy-1.55,.22,1.02,X.noir,.02)]+braises((cx,cy-2.05,.30),.36,26,.085)+flammes((cx-.12,cy-2.0,.30),.26,.62,11)+flammes((cx+.18,cy-2.05,.30),.20,.48,9)
    # l'appentis des forgerons
    O+=toile_peau((.55,-.05,1.75),(4.05,-.05,1.75),(4.05,2.65,2.55),(.55,2.65,2.55),.14,X.peau,20,12)+toile_peau((1.55,-.12,1.77),(3.05,-.12,1.77),(3.05,2.60,2.58),(1.55,2.60,2.58),.14,X.peinte,10,12)+[o for x in(.65,2.3,3.95) for o in poteau((x,0,0),1.85,.10)+poteau((x,2.6,0),2.72,.11)]+mur_rondins((.6,2.75),(4.0,2.75),1.35)+[tube('sb',[(.3,-.02,1.78),(4.3,-.02,1.78)],.075,X.pieu,res=2)]
    O+=enclume((1.35,.55,0),-.4)+enclume((2.85,.45,0),.3)+ratelier_epees((2.05,2.35,0),0,1.6)+ratelier(1.3,(3.55,1.85,0),-G,6)+tonneau((1.05,1.85,0),.30,.55)+table(1.2,(2.05,1.35,0),0,1)[:3]
    O+=enclume((.55,-1.65,0),.2)+[tonneau((1.55,-1.95,0),.34,.50)[0],cyl('eauc',(1.55,-1.95,.42),.28,.28,.02,X.eau,16)]+ratelier_epees((3.45,-1.35,0),-.1,1.4)+armure((-3.35,-1.15,0),.3)+armure((2.55,-1.25,0),.1)+tas_charbon((-3.55,.55,0),.55)+tas_charbon((-3.35,1.55,0),.42)+brouette_((-2.55,-2.55,0),.5)+[boite('ling',2.0+.02*i,2.5+.02*i,-3.05+.13*j,-2.94+.13*j,.02+.07*i,.08+.07*i,X.ferbrut,.008) for i in range(3) for j in range(4-i)]+tas_cranes((4.35,-2.45,0),5,.34)
    O+=[o for q in(-1.05,.0) for o in bouclier_o((cx+1.62*cos(q),cy+1.62*sin(q),1.15),.30,q+G)]+ici(fanion(.46,1.25),(cx+.0,cy-.86,3.05))+flanc(ici(fanion(.46,1.25),(0,0,3.05)),cx+.80,cy)+pieux([(-4.55,2.7),(-3.2,3.8),(-1.2,4.05)],1.35,.120)+totem((-3.95,-2.25,0),2.1,.4)+etendard_o((-1.05,-4.75,0),2.1,.05)+etendard_o((1.85,-4.65,0),2.1,-.05)+drapeau((4.05,2.85,0),3.7,1.25,.52,VENT)+tente((4.25,-3.35,0),.85,1.75,-.5,.45,7,X.peau2)
    return O+dallage(lambda x,y:.75 if abs(x+.4)<1.1 and y<-1.6 else (.55 if .5<x<4 and -1<y<2.5 else 0),-1.6,4.1,-5.0,2.5,.46,X.pave,.03)+rocs([(-5.1,-1.2,.34),(-4.9,1.6,.36),(-3.3,-4.05,.26),(5.25,-.65,.28),(5.05,1.9,.34),(.4,-5.1,.2)],11)+herbeo3(45,lambda x,y:abs(x+.4)<1.3 and y<-3)
def temple():
    """le cercle du chamane : pierres levées, côtes dressées, autel, feu vert et idole cornue"""
    graine(536); O=solo3(46); O+=[cyl('t%d'%i,(0,.85,0),3.45-.42*i,3.40-.42*i,.24*(i+1),(X.mur2,X.mur,X.pave2)[i],14) for i in range(3)]; H=.72
    # les pierres levées et les côtes qui se rejoignent
    for i in range(9):
        q=G+tau*(i+.5)/9*.86+tau*.07; c,s=cos(q),sin(q); hh=U(1.75,2.35); O.append(ici([biseaute('men',[(-.34,-.20,0),(.34,-.20,0),(.32,.20,0),(-.32,.20,0),(-.22,-.14,hh),(.20,-.13,hh*.94),(.18,.13,hh*.94),(-.20,.14,hh)],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],X.brute,.05)],(3.0*c,.85+3.0*s,.2),q-G)[0]); O+=ici([tube('sgn',[(-.12,-.215,hh*.62),(0,-.205,hh*.42),(.12,-.215,hh*.66)],.028,X.drap,res=2),tube('sgn',[(0,-.21,hh*.75),(0,-.20,hh*.34)],.022,X.drap,res=2)],(3.0*c,.85+3.0*s,.2),q+G if False else q-G+pi)
    for i in range(6): q=tau*(i+.5)/6+G; O.append(defense_((2.25*cos(q),.85+2.25*sin(q),H-.05),(.42*cos(q),.85+.42*sin(q),4.55),(.95*cos(q),.95*sin(q),.55),.205,pointe_=.80))
    O+=ligature((0,.85,4.25),.50,6)+toile_peau((-1.55,2.35,3.05),(1.55,2.35,3.05),(.55,1.15,4.35),(-.55,1.15,4.35),.10,X.peinte)
    # l'idole et l'autel
    O+=[tube('ido',[(0,1.55,H),(0,1.60,H+1.55)],lambda u:.62-.18*u,X.brute,res=5)]+crane_g((0,1.35,H+1.35),2.05,0,1.25,True)+[boite('aut',-.85,.85,-.15,.45,H,H+.62,X.mur2,.05),boite('aut2',-.98,.98,-.24,.54,H+.60,H+.74,X.pave2,.04)]+toile_peau((-.42,-.26,H+.72),(.42,-.26,H+.72),(.42,.52,H+.77),(-.42,.52,H+.77),0,X.peinte,8,6,False)+ici(fanion(.62,.55),(0,-.22,H+.70))+tas_cranes((-.62,.15,H+.74),2,.16)+jarre((.62,.15,H+.74),.42)
    for x,y in((-1.65,-.65),(1.65,-.65)): O+=[rond('vc',(x,y,H),[(.12,0),(.16,.30),(.13,.55),(.34,.72),(.42,.92),(.36,.94),(.28,.80)],X.ferbrut,18)]+flammes((x,y,H+.82),.30,.95,14,X.feuv)
    O+=[amas('mar',[((0,-2.55-.36*i+.36,.60-.22*i),(1.25,.20,.12),0) for i in range(3)],X.pave2,.03)]+totem((-2.65,-2.75,0),2.75,.2)+totem((2.65,-2.75,0),2.75,-.2)+[defense_((k*1.75,-3.55,0),(k*.65,-3.85,3.0),(k*.62,-.15,.2),.20) for k in(-1,1)]+[o for k in(-1,1) for o in ligature((k*1.75,-3.57,.32),.225,4)]
    O+=marmite((-4.05,-1.55,0),1.05)+sechoir((4.25,-.95,0),1.1,1.4)+tambour((3.75,-2.15,0),1.1)+tambour((4.25,-1.95,0),.85)+tente((-4.15,1.85,0),1.05,2.25,.3,.52,8,X.peau2)+[o for x,y,z,r in((4.35,1.55,.55,.28),(4.65,1.85,.42,.22),(4.25,2.05,.36,.18),(-3.65,3.35,.5,.26),(-3.95,3.05,.36,.18)) for o in champignon((x,y,0),z,r,X.chap2)]
    O+=etendard_o((-1.45,-5.05,0),2.3,.1)+etendard_o((1.45,-5.05,0),2.3,-.1)+drapeau((3.65,2.95,0),4.0,1.25,.55,VENT)+[o for q in(-2.5,-.62) for o in brasero((3.95*cos(q),3.55*sin(q),0),.75)]
    return O+dallage(lambda x,y:.85 if abs(x)<1.05 and y<-2.9 else 0,-1.2,1.2,-5.8,-2.8,.46,X.pave,.03)+rocs([(-5.1,-.5,.34),(-4.6,3.9,.36),(-3.5,-4.0,.28),(5.25,.3,.28),(3.7,-4.1,.28),(4.9,3.3,.32)],12)+herbeo3(46,lambda x,y:abs(x)<1.3 and y<-3)
def chantier_o(c,etape):
    """les orques bâtissent : la fosse et les tas d'os ; les premières côtes dressées ; la carcasse ligaturée, à demi couverte de peaux"""
    from chantier import tas_pierres; graine(561+etape+int(c*10)); g=c>3; a=c; k=a/3.55; O=terre_battue(lambda t:(1/((abs(cos(t))/(a*1.45))**3+(abs(sin(t))/(a*1.45))**3))**(1/3)*(1+.10*perlin.noise(V((cos(t)*2,sin(t)*2,etape*3+a)))),.74); C=[(-a,-a),(a,-a),(a,a),(-a,a)]
    O+=__import__('chantier').piquets([(-a*1.10,-a*1.10),(a*1.10,-a*1.10),(a*1.10,a*1.10),(-a*1.10,a*1.10)]) if etape==0 else []
    w,h=a*.74,(3.3 if g else 2.45); n=(6 if g else 4); Y=[-a*.72+a*1.62*i/(n-1) for i in range(n)]; monte={0:0,1:.55,2:1}[etape]
    for i,y in enumerate(Y):
        O+=[cyl('trou',(s_*w,y,.01),.26,.24,.015,X.noir,14) for s_ in(-1,1)]
        if i<n*monte:
            for s_ in(-1,1): O.append(defense_((s_*w,y,0),(-s_*.30,y,h),(s_*w*.42,0,h*.24),.15*(1.1 if g else .9),pointe_=.72))
            O+=penche(ligature((0,0,0),.15,4),(0,y,h*.985),'X',G)
    if etape>=1: O+=[tube('ft',[(0,Y[0]-.3,h*.93),(0,Y[max(1,int(n*monte)-1)]+.3,h*.93)],.075,X.pieu,res=2)]+[tube('li',[(s_*w*q,Y[0]-.25,h*z),(s_*w*q,Y[max(1,int(n*monte)-1)]+.25,h*z)],.05,X.pieu,res=2) for s_ in(-1,1) for q,z in((1.12,.33),(.86,.66))]+[o for s_ in(-1,1) for o in echelle_((s_*w*.55,Y[0]-.75,0),h*.72,0)][:9]
    if etape==2: O+=toile_peau((w*1.18,Y[-1]+.2,.95),(w*1.18,Y[n//2],.95),(0,Y[n//2],h*1.0),(0,Y[-1]+.2,h*1.0),-.16,X.peau,14,10)+toile_peau((-w*1.18,Y[n//2],.95),(-w*1.18,Y[-1]+.2,.95),(0,Y[-1]+.2,h),(0,Y[n//2],h),-.16,X.peinte,14,10)+[o for i in range(3) for o in [boite('rl',-.5,.5,-.12,.12,.02+.2*i,.2+.2*i,X.peau2,.08)]][:1]
    # les réserves : os, rondins, crânes, la marmite des bâtisseurs
    O+=[defense_((-a*.55+U(-.1,.1),-a*1.28+.16*i,.12+.05*(i%3)),(a*.02+U(-.2,.2),-a*1.24+.16*i,.10+.05*(i%2)),(0,.10,.18),.10,n=8) for i in range(6 if g else 4)]+pile_rondins((a*1.12,a*.1,0),G+.05,1.9*k+.3,3 if g else 2,.15)+tas_pierres((a*.75,-a*1.10,0),.4)+marmite((-a*1.12,a*.25,0),.72)+tas_cranes((a*.25,-a*1.32,0),3,.24)+pieux([(-a*1.2,a*1.0),(-a*.5,a*1.28)],1.0,.10)+tonneau((-a*1.08,-a*.55,0),.21,.54)
    return O+drapeau((-a-.12,-a-.25,0),{0:1.9,1:3.0,2:4.0}[etape]*(1 if g else .86),.95,.44,38*pi/180+.12)+[q for x,y in[(U(-1.42,1.42)*a,U(-1.42,1.42)*a) for _ in range(50)] if max(abs(x),abs(y))>a*1.26 for q in(brins(6,.07,U(.12,.26),.8,X.brin,.018,p=(x,y,0)),)]
OB.PLANS_ORQUES|={f'chantier-grand-{e}':(lambda e=e:chantier_o(3.55,e),15.4,11.6,7.2,6.2) for e in range(3)}|{f'chantier-petit-{e}':(lambda e=e:chantier_o(2.25,e),11.0,9.4,5.2,5.0) for e in range(3)}
OB.PLANS_ORQUES|={'maison':(maison,*P2),'moulin':(moulin,12.6,12.4,5.4,8.3),'camp-bucherons':(camp_bucherons,*P2),'camp-mineurs':(camp_mineurs,*P2),'ferme':(ferme,*P2),'tour-guet':(tour_guet,13.6,14.6,5.2,10.7),**{f'champ-{e}':(lambda e=e:ferme(e),*P2) for e in range(3)},
 'archerie':(archerie,*P3),'ecurie':(ecurie,*P3),'atelier-siege':(atelier_siege,*P3),'caserne':(caserne,*P3),'forge':(forge_,*P3),'temple':(temple,*P3)}
