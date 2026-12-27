# mages_bat2.py : les douze autres bâtiments des mages
from mages_bat import *
import mages_bat as MB
from atlantes import fleche, panier
def solm2(g): return terre_battue(autour(3.95,3.95,.40,g),.70)
def solm3(g): return terre_battue(autour(5.75,5.75,.45,g),.72)
def herbem2(g,saute=lambda x,y:False): return verdure(bord(3.6,3.6,60,.88,1.06,saute,g),.08,.20)
def herbem3(g,saute=lambda x,y:False): return verdure(bord(5.25,5.25,88,.88,1.07,saute,g),.09,.22)
def arbres(P): return [o for i,(x,y,h) in enumerate(P) for o in bouleau((x,y,0),h,i+int(abs(x*7)))]
def buis_(P): return [o for x,y,l,f in P for o in buisson_((x,y,0),l,f)]
def rocm(P,g=0): return [roc((x,y,.05),(s,s*.85,s*.72),3300+g*17+i) for i,(x,y,s) in enumerate(P)]
def muretm(a,b,h=.46): return muret(a,b,h)
def borne(p,h=.85,l=.32): return ici([boite('bo',-l/2,l/2,-l/2,l/2,0,h,X.mur,.03),boite('bo2',-l/2-.06,l/2+.06,-l/2-.06,l/2+.06,h-.03,h+.08,X.blanc,.02),boite('bo3',-l/2-.05,l/2+.05,-l/2-.05,l/2+.05,0,.12,X.mur2,.02)]+gemme_((0,0,h+.07),l*1.25,X.gemme,.30),p)
def lucarne_m(p,a=0,l=.56): return ici(corps_m(-l/2,l/2,0,.95,-.45,.80,.40,'y',False,False)+fenetre_m(l*.46,.50,(0,-.01,-.20)),p,a)
def cheminee_m(p,h,s=.34): return ici([boite('chm',-s/2,s/2,-s/2,s/2,0,h,X.mur,.025),boite('chc',-s/2-.07,s/2+.07,-s/2-.07,s/2+.07,h-.05,h+.06,X.blanc,.02)]+gemme_((0,0,h+.02),s*.95,X.gemmev,.30),p)
def porche(l,p=1.0,h=1.5,x=0,y=0,z=0): return [o for s in(-1,1) for o in colonne((x+s*l/2,y-p,z),h,.085)]+corps_m(x-l/2-.10,x+l/2+.10,y-p-.10,y+.05,z+h,.12,.55*l/1.4,'y',False)
def flotte(O,p,a=0,k=1.): return ici(O,p,a,k)+[anneau('hal',(p[0],p[1],.04),.24*k,.28*k,.008,X.runes,28)]
def maison():
    graine(621); O=solm2(51)+corps_m(-1.75,1.05,-.45,1.95,0,1.65,1.55,'x')+tour_ronde((1.15,.35,0),.72,2.35,1.85,.42,2.5,(.5,),(-G,),6,.12,dec=.35)
    O+=porte_m(.72,1.30,(-.85,-.46,.10))+[boite('seuil',-1.4,-.3,-.95,-.45,0,.12,X.pave2,.03)]+fenetre_m(.32,.80,(-1.42,-.46,.55))[:0]+fenetre_m(.32,.82,(.02,-.46,.58))+jardiniere(.60,(.02,-.60,.36),0,'blanc')+lanterne((-1.55,-1.05,0),1.05,.4)+ici(fanion(.30,.95),(-1.52,-.50,1.45))
    O+=lucarne_m((-.95,-.15,2.25),0,.58)+cheminee_m((-.35,1.25,2.35),1.15)+flanc([],0,0)
    O+=bassin_m((1.75,-1.75,0),.52)+grappe((-2.45,-1.65,0),.72,5)+table(1.0,(2.35,.95,0),G,2)+livres((2.35,.60,.51),3,.3)+tonneau((1.95,1.55,0),.20,.52)+panier((.55,-1.55,0))
    for x in(-1.45,-.25): O+=borne((x,-2.55,0),.62,.27)
    O+=muretm((-2.75,-2.55),(-1.62,-2.55),.36)+muretm((-.08,-2.55),(.95,-2.55),.36)
    O+=dallage(lambda x,y:.95 if abs(x+.85+.10*sin(y*3))<.46 and y<-.8 else 0,-1.6,-.1,-3.35,-.7,.36,X.pave)+lavandes([(-2.85,-.55,.32),(.55,-2.15,.30),(-1.95,-1.95,.28),(2.85,-.35,.32),(1.05,-2.95,.26)])+arbres([(-2.55,.75,2.2),(-1.65,2.65,2.6),(1.35,2.55,2.4)])+buis_([(-2.75,1.85,.40,'blanc'),(2.65,1.95,.38,None),(.05,2.75,.36,'bleu')])
    return O+rocm([(-3.1,-1.1,.22),(3.05,-1.3,.24),(-3.0,1.2,.24),(2.9,1.2,.2)],1)+herbem2(51,lambda x,y:-1.4<x<-.2 and y<-2)
def moulin():
    """le moulin aux étoiles : tour ronde, quatre voiles d'étoffe étoilée autour d'une gemme"""
    graine(622); O=solm2(52); x0,y0=-.45,.60; H=3.25; O+=tour_ronde((x0,y0,0),1.12,H,2.05,.35,2.5,(.46,),(),6,.12,dec=.85)+porte_m(.70,1.25,(x0,y0-1.20,.10))+[boite('seuil',x0-.5,x0+.5,y0-1.75,y0-1.1,0,.12,X.pave2,.03)]
    hy=y0-1.62; hz=H-.10; O+=[tube('axe',[(x0,hy,hz),(x0,y0,hz)],.10,X.dore,res=3)]; A=[]
    for k in range(4):
        w=lambda u:.62*(.55+.45*u); f=onde('voi',1.,1.55,X.drap if k%2 else X.lin,lambda x,z:((x+.5)*w(-z/1.55)+.04,-.05-.10*sin(pi*(x+.5)),.48-z),10,14); q=[f,tube('ve',[(0,0,0),(0,0,2.12)],lambda u:.050*(1.1-.4*u),X.poutre,res=2),tube('vo',[(.03,-.03,.48),(.36,-.05,.48)],.026,X.dore,res=2),tube('vo',[(.03,-.03,2.03),(.66,-.05,2.03)],.026,X.dore,res=2),tube('vo',[(.38,-.05,.48),(.67,-.05,2.03)],.020,X.dore,res=2)]+penche(etoile_plate((0,0,0),.17,0,X.dore if k%2 else X.drap,5,.02),(.30,-.17,1.45),'X',G)
        A+=ici(penche(q,(0,0,0),'Y',tau*k/4+.45),(x0,hy,hz))
    O+=A+penche([anneau('mo',(0,0,-.05),.17,.27,.10,X.dore,24)],(x0,hy-.05,hz),'X',G)+gemme_((x0,hy-.10,hz-.22),.44,X.gemme,.36)
    O+=corps_m(.75,2.35,.10,1.95,0,1.05,.85,'x')+flanc(porte_m(.58,.98,(1.02,-.02,.05)),2.35,0)+[o for x,y in((.95,-.50),(1.30,-.58),(1.65,-.48),(1.32,-.35)) for o in sac((x,y,0),.36)]+sac((1.13,-.52,.30),.32)+charrette((1.65,-1.95,0),-.35,'sacs')+[penche([rond('meule',(0,0,-.07),[(.09,0),(.40,0),(.42,.02),(.42,.12),(.40,.14),(.09,.14)],X.claveau,24)],(.62,-1.25,.40),'X',G-.25)[0]]
    O+=[ble((U(-2.75,-1.75),U(-2.35,-.7),0),.5) for _ in range(18)]+etendard((-2.15,-1.35,0),.1,1.45,.42)+lanterne((.35,-2.35,0),1.05,-.4)+borne((-1.35,-2.6,0),.62,.27)+tonneau((2.75,-.15,0),.20,.52)+caisse((2.85,.95,0),.40,.2,1)
    O+=dallage(lambda x,y:.95 if abs(x-x0+.10*sin(y*3))<.48 and y<y0-1.6 else 0,-1.4,.5,-3.35,-.6,.36,X.pave)+lavandes([(-2.65,.05,.32),(.55,-2.85,.28),(3.0,-.95,.30)])+arbres([(-2.55,1.35,2.3),(-1.85,2.55,2.6),(2.45,2.45,2.2)])+buis_([(.55,2.75,.42,'blanc')])
    return O+rocm([(-3.1,.7,.26),(3.05,-1.55,.22),(3.0,1.7,.26)],2)+herbem2(52)
def hache_volante(p,a=0): return flotte(ici(hache((0,0,0),0,.9),(0,0,0),0,1.25),p,a)
def camp_bucherons():
    """la scierie enchantée : halle à colonnes, scie d'or qui tourne seule, haches qui volent"""
    graine(623); O=solm2(53); x0,x1,y0,y1=-1.45,1.95,.15,2.35; h=1.55; O+=[boite('sol',x0-.15,x1+.15,y0-.15,y1+.1,0,.14,X.pave2,.03),boite('fond',x0,x1,y1-.16,y1,.1,h+.1,X.mur,.03)]+[o for x in np.linspace(x0+.1,x1-.1,4) for o in colonne((x,y0+.05,.12),h,.095)]+corps_m(x0-.1,x1+.1,y0-.1,y1+.05,h+.10,.20,1.20,'x',False)+[boite('fri',x0-.13,x1+.13,y0-.14,y0-.11,h+.12,h+.28,X.drap,0)]
    O+=lucarne_m((-.45,.45,h+.80),0,.56)+lucarne_m((1.05,.45,h+.80),0,.56)+pile_planches((-.55,1.45,.14),0,1.5)+pile_planches((1.05,1.55,.14),.05,1.2)
    # la scie d'or et son tronc
    O+=[amas('dent',[((.50*cos(b),.50*sin(b),0),(.055,.030,.012),b+.5) for b in np.linspace(0,tau,23)[:-1]],X.dore,.004),cyl('sc',(0,0,-.012),.47,.47,.024,X.dore,36),cyl('sm',(0,0,-.05),.10,.10,.10,X.gemme,16)]; penche(O[-3:],(0,0,0),'X',G); ici(O[-3:],(-.35,-1.15,.72),.15)
    O+=[tube('gros',[(-1.35,-1.10,.40),(.75,-1.20,.40)],.24,X.tronc,res=5),cyl('coe',(0,0,0),.21,.21,.02,X.aubier,18)]; O[-1].matrix_basis=M.Translation((-1.36,-1.10,.40))@M.Rotation(-G,4,'Y'); O+=[boite('chv',x-.09,x+.09,-1.42,-.85,0,.20,X.poutre,.02) for x in(-1.05,.45)]
    O+=pile_rondins((-2.35,-.20,0),G+.05,1.8,4,.165)+pile_rondins((2.65,-.55,0),G+.05,1.8,4,.165)+hache_volante((1.35,-1.35,.95),.4)+hache_volante((1.85,-2.05,1.15),1.3)+[o for x,y,a in((1.05,-1.75,.4),(1.45,-2.35,1.9),(.55,-2.05,.9),(1.95,-1.55,2.7)) for o in buche((x,y),a)]+charrette((-1.15,-2.45,0),.15,'bois')
    O+=lanterne((.35,-2.75,0),1.05,.1)+grappe((-2.75,1.35,0),.70,5,X.gemmev)+etendard((2.75,-2.05,0),-.2,1.45,.42)+dallage(lambda x,y:.7 if x0<x<x1 and -1.0<y<0 else 0,-1.6,2.1,-1.1,.1,.36,X.pave)+[brins(26,.55,.035,2.2,X.ble,.020,.2,(U(-1.2,1.2),U(-2.0,-.7),.01)) for _ in range(5)]
    return O+arbres([(-2.65,2.15,2.6),(-1.0,3.0,2.9),(.8,3.05,2.8),(2.45,2.45,2.5)])+lavandes([(-3.0,-1.55,.30),(2.95,.85,.32)])+rocm([(-3.15,.5,.24),(3.1,1.6,.22),(-.2,-3.15,.18)],3)+herbem2(53)
def camp_mineurs():
    """la mine de cristal : arche de pierres gravées, filons d'or et grappes de gemmes"""
    graine(624); O=solm2(54)
    for i,(x,y,z,a_,b_,c_) in enumerate(((1.15,1.85,.55,1.25,1.05,1.65),(2.25,1.45,.35,.90,.90,1.20),(.05,1.85,.30,.85,.85,1.10),(2.05,.72,.25,.72,.50,1.25),(.10,1.0,.25,.45,.50,.95),(1.15,2.60,.25,1.0,.65,1.05),(2.75,.75,.15,.55,.60,.75),(2.65,2.15,.2,.65,.65,.85),(-.75,2.25,.15,.55,.55,.70),(1.15,1.05,1.75,.85,.55,.62),(1.75,1.75,1.55,.55,.60,.75),(.55,1.65,1.35,.55,.55,.60))): O.append(roc((x,y,z),(a_,b_,c_),1800+i,X.roche if i%3 else X.nue))
    O+=[roc((x,y,z),(r_*1.3,r_,r_),1860+i,X.filon) for i,(x,y,z,r_) in enumerate(((.15,.65,1.05,.20),(2.05,.35,1.05,.22),(2.75,.35,.45,.20),(1.85,1.15,2.05,.21)))]+[o for x,y,z,q,m in((.45,1.45,1.85,.85,X.gemme),(2.35,1.35,1.35,.70,X.gemmev),(-.35,1.55,1.05,.62,X.gemmev),(1.35,1.75,2.25,.75,X.gemme)) for o in grappe((x,y,z),q,5,m,False)]
    ex,ey=1.05,.30; O+=[boite('trou',ex-.50,ex+.50,ey+.10,ey+1.0,0,1.45,X.noir,0),amas('arc',[((ex+.68*cos(b),ey,.92+.68*sin(b)),(.115,.19,.115),0) for b in np.linspace(.15,pi-.15,8)]+[((ex+s*.68,ey,z),(.13,.19,.145),0) for s in(-1,1) for z in(.15,.46,.77)],X.claveau,.025),cyl('por',(0,0,0),.52,.52,.01,X.nuit,30)]; O[-1].matrix_basis=M.Translation((ex,ey+.06,.92))@M.Rotation(G,4,'X'); O+=[tube('sg',[(ex+.68*cos(b)-.04,ey-.20,.92+.68*sin(b)-.05),(ex+.68*cos(b)+.04,ey-.20,.92+.68*sin(b)+.05)],.016,X.runes,res=1) for b in np.linspace(.15,pi-.15,8)]+etoile3((ex,ey-.16,1.98),.20,0)
    O+=rails((ex,ey+.6),(ex,-1.95))+wagonnet((ex,-.85,.08),G)+gemme_((ex-.10,-.95,.62),.42)+gemme_((ex+.12,-.62,.60),.36,X.gemmev)+[boite('but',ex-.42,ex+.42,-2.12,-1.98,.05,.42,X.poutre,.02)]
    O+=corps_m(-2.55,-.85,.10,1.75,0,1.35,1.15,'y')+porte_m(.60,1.10,(-1.70,.09,.05))+ici(rosace_m(.17),(-1.70,.04,1.75))+cheminee_m((-2.15,1.35,1.6),1.05,.30)+tas_or((2.45,-1.85,0),.52,1)+tas_or((-.05,-.85,0),.34,2)+caisse((-.65,-1.75,0),.44,.2)+[o for i in range(5) for o in gemme_((-.65+U(-.13,.13),-1.75+U(-.13,.13),.28),.26,X.gemme if i%2 else X.gemmev)]+pioche((-2.75,-.10,0),.2,.12)+pioche((-.70,-.08,0),.1,-.18)+tonneau((-2.85,.65,0),.20,.52)[:0]
    O+=lanterne((-1.05,-.75,0),1.05,.2)+flotte(ici(pioche((0,0,0),0,.7),(0,0,0),0,1.1),(-.35,-2.45,.85),.5)+etendard((-2.55,-1.55,0),.1,1.45,.42)+dallage(lambda x,y:.9 if abs(x+1.70+.1*sin(y*3))<.42 and y<0 else 0,-2.3,-1.1,-3.3,.1,.36,X.pave)
    return O+arbres([(-2.85,2.25,2.4),(-1.7,2.85,2.6)])+lavandes([(-3.05,-.65,.30),(-.95,-2.85,.28)])+rocm([(3.05,-1.25,.28),(1.6,-2.85,.24),(-3.15,-2.0,.22),(3.15,1.4,.3)],4)+herbem2(54)
def ferme(etape=3):
    """le jardin de lune : rangs de blé d'argent et de fleurs-étoiles, serre de verre, arrosoir qui vole ; etape 0 à 2 : le champ qui pousse"""
    graine(625); s=2.62; O=solm2(55)+[boite('lab',-s,s,-s,s,-.02,.05,X.labour,0)]; n=13; vs=[];fs=[]; Y=[-s+.20+i*(2*s-.40)/(n-1) for i in range(n)]
    for y in Y:
        k=len(vs); m=40
        for j in range(m+1): x=-s+.08+(2*s-.16)*j/m; b=U(-.018,.018); vs+=[(x,y-.17,.03),(x,y-.05+b,.15+U(-.02,.02)),(x,y+.05+b,.15+U(-.02,.02)),(x,y+.17,.03)]
        fs+=[(k+4*j+q,k+4*j+4+q,k+4*j+5+q,k+4*j+1+q) for j in range(m) for q in range(3)]
    O.append(objet('sillon',vs,fs,X.labour)); libre=lambda x,y:not(y>.85 and x>-.60) and not(abs(x+.35)<.22)
    if etape==0: O+=__import__('chantier').piquets([(-s*.98,-s*.98),(s*.98,-s*.98),(s*.98,s*.98),(-s*.98,s*.98)])
    for i,y in enumerate(Y):
        for x in np.arange(-s+.20,s-.10,.185 if etape>=2 else .24):
            x=float(x)+U(-.03,.03)
            if not libre(x,y) or etape==0: continue
            if x<-.35: O.append(ble((x,y,.12),{1:.16,2:.38,3:.58}[etape]*U(.9,1.1),X.pousse if etape<3 else X.lune))
            elif int(round((x+s)/.185))%2==0: O.append(brins(9,.06,{1:.10,2:.24,3:.30}[etape],1.0,X.pousse,.050,.8,(x,y,.12)));
            if x>-.35 and etape>1 and int(round((x+s)/.185))%2==0: O+=fleurs(5 if etape==3 else 2,[(x,y,.34)],.10,FL['bleu'] if i%4<2 else FL['blanc'],.062)
    O+=dallage(lambda x,y:.95 if abs(x+.35)<.21 else 0,-.6,-.1,-3.3,1.1,.34,X.pave2,.055); q=s+.16
    O+=muretm((-.75,-q),(-q,-q),.26)+muretm((-q,-q),(-q,q),.26)+muretm((.05,-q),(q,-q),.26)+muretm((q,-q),(q,.75),.26)+[o for x,y in((-.75,-q),(.05,-q),(-q,-q),(q,-q)) for o in borne((x,y,0),.52,.24)]
    if etape:   # la serre de verre
        x0,x1,y0,y1,h=-.55,2.45,1.05,2.55,.75; O+=[boite('sm',x0,x1,y0,y1,0,.30,X.mur,.03),boite('sm2',x0-.05,x1+.05,y0-.05,y1+.05,.28,.35,X.blanc,.02)]; m=10
        P=[(y0+(y1-y0)*(1-cos(pi*j/m))/2,.35+h*1.35*sin(pi*j/m)**.75) for j in range(m+1)]; vs=[(x,y,z) for x in(x0+.05,x1-.05) for y,z in P]; O.append(objet('ver',vs,[(j,j+1,m+2+j,m+1+j) for j in range(m)]+[tuple(range(m+1)),tuple(range(m+1,2*m+2))[::-1]],X.verre))
        O+=[tube('arc',[(x,y,z) for y,z in P],.030,X.dore,res=2) for x in np.linspace(x0+.05,x1-.05,7)]+[tube('lis',[(x0+.05,*P[j]),(x1-.05,*P[j])],.022,X.dore,res=2) for j in(2,5,8)]+[o for x in(.05,.65,1.25,1.85) for o in buisson_((x,1.75,.30),.30,('bleu','blanc')[int(x*2)%2])]+etoile3((x0+1.5,1.8,1.62),.16)
        O+=flotte(ici([rond('ar',(0,0,0),[(.10,0),(.17,.03),(.18,.26),(.14,.32)],X.dore,18),tube('arb',[(.15,0,.08),(.34,0,.30),(.42,0,.32)],.026,X.dore,res=2),tube('ara',[(-.15,0,.28),(-.32,0,.22),(-.17,0,.05)],.020,X.dore,res=2)]+jet((.43,0,.30),(.72,0,-.55),.02,.016,12,.8),(0,0,0),0,1.25),(1.05,-1.15,1.05),-.35)
        O+=lanterne((-.95,1.35,0),1.0,0)+(charrette((1.55,-3.25,0),.12,'legumes')+meule((3.0,1.55,0),.42,.62) if etape==3 else [])
    return O+arbres([(-2.25,3.05,2.0)])+lavandes([(-3.1,-1.2,.26),(3.1,-1.6,.26),(-3.05,1.4,.26)])+rocm([(3.15,.2,.18),(-1.6,-3.2,.16)],5)+herbem2(55,lambda x,y:abs(x+.35)<.4 and y<0)
def tour_guet(cour=True):   # sans sa cour : prise dans un rempart (remparts_peuples.py)
    """la tour de l'œil : fût rond très élancé, griffes d'or, grand cristal qui flotte et qui frappe"""
    graine(626); O=solm2(56) if cour else []; H=4.95; r=.98; k=.80; rz=lambda z:r*(1-(1-k)*z/H)
    O+=[cyl('soc',(0,0,0),1.62,1.58,.34,X.murr2,40),rond('soc2',(0,0,.30),[(1.55,0),(1.66,0),(1.66,.09),(1.3,.09)],X.blanc,44),rond('fut',(0,0,.34),[(r+.22,0),(r+.16,.25),(r+.02,.62)]+[(rz(z),z) for z in np.linspace(.66,H-.34,9)],X.murr,40)]+[rond('cor',(0,0,z),[(rz(z)-.02,-.07),(rz(z)+.07,-.02),(rz(z)+.07,.05),(rz(z)-.02,.08)],X.blanc,40) for z in(1.95,3.55)]
    R=1.34; O+=[amas('cons',[(((rz(H)+.12)*cos(b),(rz(H)+.12)*sin(b),H-.16),(.17,.055,.16),b) for b in np.linspace(0,tau,15)[:-1]],X.blanc,.02),rond('cou',(0,0,H),[(rz(H)-.05,-.05),(R-.05,0),(R,.07),(R,.58),(R-.06,.62),(R-.22,.62),(R-.22,.20),(.02,.20)],X.murr,44),rond('fr',(0,0,H+.15),[(R+.002,0),(R+.02,.005),(R+.02,.24),(R+.002,.245)],X.drap,44)]+[rond('fi',(0,0,H+z),[(R,0),(R+.032,.0),(R+.032,.045),(R,.045)],X.dore,44) for z in(.105,.385)]
    O+=[o for i in range(12) for o in ici(penche(etoile_plate((0,0,0),.080,0,X.dore,5,.02),(0,0,0),'X',G),((R+.02)*cos(tau*i/12),(R+.02)*sin(tau*i/12),H+.27),tau*i/12+G)]
    # les griffes et le cristal
    for i in range(5): b=tau*i/5+.3; O.append(tube('gri',[(R*.80*cos(b),R*.80*sin(b),H+.45),(R*1.02*cos(b),R*1.02*sin(b),H+1.15),(R*.90*cos(b),R*.90*sin(b),H+1.85),(R*.42*cos(b),R*.42*sin(b),H+2.30)],lambda u:.105*(1.05-.92*u),X.dore,res=4))
    O+=gemme_((0,0,H+.62),2.15,X.gemme,.24)+penche([anneau('hal',(0,0,-.02),.92,.985,.04,X.dore,48)],(0,0,H+1.45),'X',.25)+[o for i in range(3) for o in gemme_((.98*cos(tau*i/3+.6),.98*sin(tau*i/3+.6),H+1.28+.18*i),.34,X.gemmev)]
    O+=porte_m(.66,1.22,(0,-r-.16,.36))+ici(marches(.95,3,.36,.24),(0,-1.60,0))+[o for b in(-G,0.) for o in ici(fanion(.52,1.75),((rz(3.9)+.02)*cos(b),(rz(3.9)+.02)*sin(b),H-.30),b+G)]+[o for b,z in((-.62,1.15),(-.62,2.45),(-2.3,2.45),(.75,2.45),(-.80,3.75)) for o in fenetre_m(.22,.62,((rz(z)+.01)*cos(b),(rz(z)+.01)*sin(b),z),b+G)]
    if not cour: return O
    for x,y in((-1.15,-2.65),(1.15,-2.65),(2.55,-1.10),(-2.55,-1.10)): O+=borne((x,y,0),.80,.32)
    O+=muretm((-2.45,-1.25),(-1.30,-2.55))+muretm((1.30,-2.55),(2.45,-1.25))+muretm((2.55,-.92),(2.55,.95))+cercle_runes((0,-2.45,0),.62,.3)[:0]+lanterne((-1.65,-1.35,0),1.05,.5)+lanterne((1.75,-1.35,0),1.05,-.5)+grappe((2.05,1.55,0),.85,5)+grappe((-2.35,.65,0),.70,5,X.gemmev)+ratelier(1.25,(1.95,.15,0),G,5)
    O+=dallage(lambda x,y:.95 if abs(x+.1*sin(y*3))<.62 and y<-1.9 else (.8 if 1.6<math.hypot(x,y)<2.25 else 0),-2.4,2.5,-3.3,2.3,.36,X.pave)+arbres([(-2.25,1.85,2.6),(-.75,2.75,2.9),(1.15,2.75,2.6)])+lavandes([(-2.85,-.35,.32),(1.85,-2.45,.28),(-1.95,-2.25,.28),(2.95,1.35,.30)])
    return O+rocm([(-2.95,1.35,.28),(3.0,-.35,.24),(-.75,-3.1,.16)],6)+herbem2(56,lambda x,y:abs(x)<.7 and y<-2)
# ======== 3×3
def cible_etoile(p,r=.46,a=0): return cible(p,r,a)+ici(penche(etoile_plate((0,0,.09),r*.40,0,X.dore,5,.02),(0,0,.72),'X',G-.18),p,a)
def archerie():
    """l'école de tir : longue galerie à arcades, tourelle, pas de tir gazonné"""
    graine(631); O=solm3(61); x0,x1,y0,y1=-1.45,3.35,.95,3.25; O+=corps_m(x0,x1,y0,y1,0,2.25,1.75,'x')+tour_ronde((-2.35,2.25,0),.92,3.45,2.35,.42,2.5,(.36,.68),(-G,0.),6,.16,dec=.55)
    O+=[o for x in(-.75,.35,1.45,2.55) for o in lucarne_m((x,1.32,2.95),0,.60)]+[boite('gal',x0,x1+.02,y0-1.05,y0,0,.14,X.pave2,.03)]+[o for x in np.linspace(x0+.12,x1-.12,6) for o in colonne((x,y0-.92,.13),1.42,.09)]+[o for i in range(5) for o in arc_claveaux(x0+.12+(i+.5)*(x1-x0-.24)/5,1.0,.78,.58,y0-.88,.10,.06,7,False)]+[boite('glt',x0-.06,x1+.06,y0-1.10,y0-.74,1.56,1.68,X.blanc,.02)]+pan_tuiles((x0-.15,y0-1.22,1.62),(x1+.15,y0-1.22,1.62),(x1+.15,y0+.02,2.02),(x0-.15,y0+.02,2.02),.175,.27)
    O+=ratelier_arcs(1.35,(-.55,y0-.20,.13))+ratelier_arcs(1.35,(1.25,y0-.20,.13))+fenetre_m(.34,1.0,(2.65,y0-.02,.55))+flanc(porte_m(.90,1.60,(2.1,-.02,.08))+[boite('seuil',1.4,2.8,-.45,0,0,.12,X.pave2,.03)]+ici(rosace_m(.30),(2.1,-.03,2.72)),x1,0)+flanc([o for y in(1.25,2.95) for o in ici(fanion(.38,1.25),(y,-.04,1.95))],x1,0)
    O+=[boite('pas',-4.1,-.3,-3.55,.45,0,.045,X.sable,0)]+cible_etoile((-3.55,-.05,.03),.50,.45)+cible_etoile((-2.55,.15,.03),.46,.45)+cible_etoile((-3.95,-1.25,.03),.42,.45)
    for x,y in((-3.62,-.22),(-3.44,-.30),(-2.62,-.05),(-2.45,.0)): O+=fleche((x,y,U(.62,.92)))
    O+=mannequin((-1.55,-.45,.03),.3)+[boite('ligne',-3.4,-.4,-3.02,-2.94,.04,.07,X.blanc,.01)]+carquois((-2.55,-2.75,.04))+carquois((-1.15,-2.75,.04))+arc_((-2.85,-2.75,.04),.6)+arc_((-1.45,-2.72,.04),.3)+muretm((-1.05,-3.75),(-4.45,-3.75),.36)+muretm((-4.45,-3.75),(-4.45,.85),.36)+muretm((.15,-3.75),(1.25,-3.75),.36)+[o for x,y in((-4.45,-3.75),(-1.05,-3.75),(.15,-3.75),(1.35,-3.75)) for o in borne((x,y,0),.80,.32)]
    O+=cercle_runes((2.55,-1.85,0),1.05,.4)+[o for a in(.6,2.5,4.1,5.4) for o in lanterne((2.55+1.35*cos(a),-1.85+1.35*sin(a),0),1.15,a-G)]+grappe((4.35,-.55,0),.95,5)+table(1.2,(4.15,.55,0),G,2)[:3]+[o for k in range(3) for o in arc_((4.15,.25+k*.3,.52),1.2,.5)]+tonneau((4.45,3.35,0),.21,.54)+carquois((3.95,3.45,0))+etendard((-.45,-4.65,0),.05)+etendard((2.55,-4.05,0),-.1)+drapeau((3.15,3.15,3.1),2.0,1.05,.48,VENT)
    O+=dallage(lambda x,y:.95 if abs(x+.45+.12*sin(y*3))<.50 and y<-3.2 else (.9 if x1<x<4.9 and 1.1<y<3.1 else (0 if math.hypot(x-2.55,y+1.85)<1.15 else (.85 if math.hypot(x-2.55,y+1.85)<1.75 else (.7 if -1.0<x<3.4 and -.9<y<-.1 else 0)))),-1.7,5.0,-5.2,3.2,.42,X.pave)
    O+=arbres([(-4.35,1.75,2.7),(-3.75,3.45,3.1),(-1.2,4.15,3.3),(.9,4.25,3.2),(2.9,4.15,3.0)])+lavandes([(-4.85,-2.3,.38),(-2.75,-4.35,.36),(3.95,-3.55,.38),(5.05,-1.55,.36),(5.05,2.65,.38)])+buis_([(1.35,-4.55,.44,'blanc'),(-4.95,.35,.42,'bleu'),(5.15,.65,.38,None)])
    return O+rocm([(-4.95,-.9,.30),(-4.95,2.7,.34),(4.75,-2.7,.28),(4.9,3.9,.30)],7)+herbem3(61,lambda x,y:-1.2<x<.4 and y<-3)
def ecurie():
    """les écuries blanches : aile à box en ogive, pavillon, chevaux d'argent, fontaine"""
    graine(632); O=solm3(62); x0,x1,y0,y1=-3.55,2.85,.65,3.15; O+=corps_m(x0,x1,y0,y1,0,2.15,1.65,'x')
    for i,x in enumerate((-2.95,-1.85,-.75)): O+=box_m(x,.78,1.50,y0,i<2)
    O+=[o for x in(-2.4,-1.3) for o in ici(fanion(.28,.62),(x,y0-.03,1.80))]+[o for x in(-2.6,-1.2) for o in lucarne_m((x,1.02,2.85),0,.60)]+corps_m(.35,2.45,-.55,1.2,0,2.55,1.35,'y')+porte_m(1.15,1.95,(1.40,-.56,.02))+ici(rosace_m(.30),(1.40,-.60,2.92))+[o for s in(-1,1) for o in ici(fanion(.32,1.35),(1.40+s*.82,-.60,2.10))]
    O+=tour_ronde((3.05,2.35,0),.86,3.05,2.15,.42,2.4,(.5,),(-G,0.),6,.14,dec=.4)
    O+=[boite('encl',-4.35,.05,-3.65,.45,0,.04,X.sable,0)]+cloture([(-4.45,.55),(-4.45,-3.75),(.15,-3.75),(.15,-.70)],.66)+cheval((-2.35,-1.55,.04),-.10,1.30,1)+cheval((-2.55,-3.0,.04),pi+.10,1.24,1)+[o for x,y in((-4.45,-3.75),(.15,-3.75)) for o in borne((x,y,0),.85,.34)]+[boite('auge',-4.2,-2.95,-.65,-.2,0,.42,X.mur2,.03),boite('augee',-4.12,-3.03,-.57,-.28,.36,.425,X.eau,0)]+meule((-.65,-.25,0),.46,.70)+botte((-.65,-1.05,0),.3)
    O+=bassin_rond(.92,.42)+[] if False else []
    O+=ici(bassin_rond(.95,.42)+eau_ronde((0,0,0),.82,.34,.24)+modele('cheval-blanc',(0,0,.34),.5,.78,'marbre')+[cyl('sf',(0,0,.0),.42,.38,.36,X.blanc,20)],(3.45,-2.65,0))+charrette((4.35,.05,0),G+.35,'foin')+tonneau((3.35,-.35,0),.21,.54)+ratelier(1.2,(.62,-1.95,0),0,5)+lanterne((.95,-3.35,0),1.2,.1)+lanterne((2.15,-1.35,0),1.2,-.2)
    O+=etendard((.75,-4.65,0),.05)+etendard((2.35,-4.65,0),-.05)+drapeau((-3.35,3.0,3.0),2.1,1.05,.48,VENT)+grappe((4.95,-1.25,0),.85,5,X.gemmev)
    O+=dallage(lambda x,y:.95 if abs(x-1.40+.10*sin(y*3))<.85 and y<-.6 else (.85 if .4<x<4.6 and -1.4<y<-.6 else (.9 if 1.0<math.hypot(x-3.45,y+2.65)<1.5 else 0)),.2,5.0,-5.2,.2,.42,X.pave)+arbres([(-4.45,1.45,2.5),(-4.25,3.25,3.0),(-2.3,4.15,3.3),(-.2,4.25,3.3),(1.7,4.15,3.0)])+lavandes([(-4.95,-1.6,.38),(-2.0,-4.35,.38),(4.85,-3.65,.36),(5.15,1.15,.36)])+buis_([(-4.95,.35,.42,'blanc'),(4.65,3.35,.44,'bleu')])
    return O+rocm([(-5.05,-3.0,.30),(-4.95,2.4,.32),(5.25,-.35,.26),(4.9,2.2,.30),(-3.6,-4.5,.26)],8)+herbem3(62,lambda x,y:.6<x<2.3 and y<-3)
def box_m(x,l,h,y,bete=True):
    z=h-l*.80; Q=lambda k:[(-l/2*k,0),(-l/2*k,z)]+[(-(l/2*k-l*k*(1-cos(q))),z+l*k*sin(q)) for q in np.linspace(.18,pi/3,6)]+[(l/2*k-l*k*(1-cos(q)),z+l*k*sin(q)) for q in np.linspace(pi/3,.18,6)[1:]]+[(l/2*k,z),(l/2*k,0)]
    return ici([objet('bx',[(a,-.02,b) for a,b in Q(1.)],[tuple(range(len(Q(1.))))],X.noir,False),tube('bxe',[(a,-.04,b) for a,b in Q(1.10)],.065,X.claveau,res=3),amas('demi',[(((i-1.5)*l/4,-.06,.38),(l/8-.008,.032,.34),0) for i in range(4)],X.planche,.01),boite('dp',-l/2,l/2,-.10,-.04,.58,.66,X.dore,.01)],(x,y,0))+(tete_cheval((x+.04,y-.05,.02),.15,1) if bete else [])
def catapulte_astrale(p,a=0,s=1.):
    """le cristal de siège : un canon-lunette sur affût doré, anneaux et gemme en suspension (tir vers +X)"""
    O=[boite('lg',-1.05,1.05,k*.44-.07,k*.44+.07,.34,.50,X.poutre,.02) for k in(-1,1)]+[boite('tv',x-.07,x+.07,-.52,.52,.36,.50,X.blanc,.02) for x in(-.9,0,.9)]+[o for x in(-.70,.70) for k in(-1,1) for o in roue((x,k*.62,.34),.34)]
    for k in(-1,1): O+=[tube('mo',[(-.45,k*.44,.48),(.0,k*.40,1.18)],.060,X.dore,res=3),tube('mo',[(.45,k*.44,.48),(.0,k*.40,1.18)],.060,X.dore,res=3),cyl('pv',(0,0,0),.10,.10,.12,X.dore,14)]; O[-1].matrix_basis=M.Translation((0,k*.40-.06,1.18))@M.Rotation(-G,4,'X')
    q=[rond('tub',(0,0,-.75),[(.10,0),(.24,.05),(.26,.25),(.22,.32),(.22,1.05),(.27,1.12),(.30,1.45),(.26,1.45),(.20,1.15)],X.nuit,24)]+[rond('tb',(0,0,z),[(r_,0),(r_+.03,.01),(r_+.03,.07),(r_,.08)],X.dore,24) for z,r_ in((-.52,.255),(-.02,.225),(.34,.27),(.66,.285))]+gemme_((0,0,.72),.70,X.gemme,.26)+[tube('gf',[(.26*cos(b),.26*sin(b),.68),(.36*cos(b),.36*sin(b),.95),(.20*cos(b),.20*sin(b),1.28)],lambda u:.034*(1.1-.8*u),X.dore,res=2) for b in(.5,.5+tau/3,.5+2*tau/3)]+[anneau('an',(0,0,1.0),.42,.46,.03,X.dore,36)]
    penche(q,(0,0,0),'Y',.95); O+=ici(q,(0,0,1.18)); return ici(O,p,a,s)
def atelier_siege():
    """l'atelier des astres : grande nef à verrière, planétaire d'or, canon de cristal"""
    graine(633); O=solm3(63); O+=corps_m(-1.05,2.75,-.75,3.55,0,2.65,1.95)+[objet('gb',[(x,-.80,z) for x,z in((-.35,0),(2.05,0),(2.05,1.35),(1.85,1.85),(1.45,2.2),(.85,2.36),(.25,2.2),(-.15,1.85),(-.35,1.35))],[tuple(range(9))],X.noir,False)]+[tube('ga',[(x,-.83,z) for x,z in((-.40,0),(-.40,1.35),(-.20,1.90),(.22,2.28),(.85,2.45),(1.48,2.28),(1.90,1.90),(2.10,1.35),(2.10,0))],.10,X.claveau,res=3)]+[tube('gd',[(x,-.90,z) for x,z in((-.30,0),(-.30,1.35),(-.10,1.85),(.28,2.18),(.85,2.32),(1.42,2.18),(1.80,1.85),(2.0,1.35),(2.0,0))],.03,X.dore,res=2)]+ici(rosace_m(.42),(.85,-.80,3.35))+[o for s in(-1,1) for o in ici(fanion(.40,1.55),(.85+s*1.55,-.80,2.20))]
    O+=[o for y in(.1,1.35,2.6) for o in fenetre_m(.34,1.15,(2.76,y,.75),G)]+[o for y in(.6,2.1) for o in lucarne_m((2.15,y,3.20),G,.62)]
    O+=[cyl('tb',(-2.35,2.15,0),1.22,1.12,2.25,X.murr,40),rond('tc',(-2.35,2.15,2.20),[(1.10,0),(1.26,.06),(1.26,.18),(1.10,.22)],X.blanc,40),rond('td',(-2.35,2.15,1.88),[(1.13,0),(1.155,0),(1.155,.22),(1.13,.22)],X.drap,40)]+coupole_m((-2.35,2.15,2.38),1.14,1.08,-G-.35)+[o for b in(-G,-.35) for o in fenetre_m(.26,.90,(-2.35+1.17*cos(b),2.15+1.17*sin(b),.65),b+G)]
    O+=catapulte_astrale((.95,-2.45,.02),.15,1.22)+sphere_armillaire((-2.65,-1.35,1.45),.78)+[cyl('ps',(-2.65,-1.35,0),.40,.30,.45,X.blanc,20),rond('ps2',(-2.65,-1.35,.42),[(.30,0),(.36,.03),(.10,.12),(.05,.30),(.09,.38)],X.dore,18)]
    O+=table(1.7,(3.35,1.05,0),G,3)[:3]+livres((3.35,.55,.51),3,.2)+[o for y in(1.15,1.55) for o in gemme_((3.35,y,.50),.34,X.gemme if y<1.3 else X.gemmev)]+ici(auvent(2.5,1.15,1.20,1.70,9),(2.80,1.25,0),G)+pile_planches((-3.55,.15,0),G,1.7)+roue((3.35,-.95,.46),.46,.3,.055,.15)+roue((3.85,-.55,.42),.42,1.0,.05,.12)+chevalet((-1.35,-2.75,0),.35)+grappe((3.95,-2.15,0),1.05,6)+caisse((-.95,-1.45,0),.44,.3)+[o for i in range(4) for o in gemme_((-.95+U(-.12,.12),-1.45+U(-.12,.12),.28),.28,X.gemmev)]
    O+=[o for x,y in((-1.05,-4.05),(2.75,-4.05)) for o in borne((x,y,0),.85,.34)]+muretm((-1.22,-4.05),(-3.55,-3.65),.36)+lanterne((-3.55,-3.15,0),1.15,.5)+lanterne((2.95,-3.45,0),1.15,-.3)+etendard((-.45,-4.95,0),.05)+etendard((2.15,-4.95,0),-.05)+drapeau((2.55,3.45,2.7),2.9,1.10,.50,VENT)
    O+=dallage(lambda x,y:.95 if abs(x-.85+.12*sin(y*3))<1.45 and y<-.9 else (.6 if 2.8<x<4.4 and -.2<y<2.6 else 0),-.8,4.6,-5.2,2.6,.44,X.pave)+arbres([(-4.15,1.35,2.6),(-3.85,3.45,3.1),(-1.3,4.25,3.4),(.7,4.45,3.3),(2.6,4.35,3.1),(4.35,3.35,2.6)])+lavandes([(-4.85,-1.4,.38),(-2.15,-4.45,.36),(4.95,-1.35,.36),(5.05,2.15,.36)])+buis_([(-4.75,.25,.44,'blanc'),(3.95,-4.05,.42,'bleu')])
    return O+rocm([(-5.1,-2.9,.30),(-4.9,2.6,.32),(5.25,.4,.26),(4.6,-3.3,.26)],9)+herbem3(63,lambda x,y:-.7<x<2.4 and y<-3)
def rempart_m(a,b,h=1.75): return rempart(a,b,h,.24,True)
def caserne():
    """la garnison des gardes runiques : cour close, quatre tourelles, châtelet, cercle d'exercice"""
    graine(634); O=solm3(64); a,b0,b1=3.75,-3.25,3.75; h=1.75; O+=rempart_m((-a,b0),(-1.25,b0),h)+rempart_m((1.25,b0),(a,b0),h)+rempart_m((a,b0),(a,b1),h)+rempart_m((a,b1),(-a,b1),h)+rempart_m((-a,b1),(-a,b0),h)+[boite('cour',-a,a,b0,b1,0,.05,X.sable,0)]
    O+=[boite('ch',-1.15,1.15,b0-.55,b0+.55,0,2.75,X.mur,.04),boite('chc',-1.25,1.25,b0-.65,b0+.65,2.70,2.84,X.blanc,.03),boite('chf',-1.18,1.18,b0-.58,b0+.58,2.38,2.62,X.drap,0),boite('chg',-1.20,1.20,b0-.60,b0+.60,2.33,2.385,X.dore,.008)]+porte_m(1.15,2.0,(0,b0-.56,.05))+corps_m(-1.15,1.15,b0-.55,b0+.55,2.80,.10,1.15,'y',False)+[o for k in(-1,1) for o in tour_ronde((k*1.55,b0-.30,0),.55,2.75,1.75,.40,2.5 if k<0 else 1.9,(.5,),(-G,),4,.10,dec=.9)]
    O+=tour_ronde((-a,b1,0),.80,3.05,2.05,.42,2.5,(.5,),(-G,0.),5,.14,dec=.4)+tour_ronde((a,b1,0),.78,2.75,1.85,.42,1.8,(.5,),(-G,0.),5,.14,dec=.4)+tour_ronde((-a,b0,0),.76,2.55,1.85,.42,2.6,(.5,),(-G,),5,.14,dec=.4)+tour_ronde((a,b0,0),.76,2.35,1.75,.42,1.9,(.5,),(-G,0.),5,.14,dec=.4)
    O+=corps_m(-2.45,2.45,1.75,3.25,0,1.45,1.25,'x')+[o for x in(-1.65,-.55,1.65) for o in fenetre_m(.28,.78,(x,1.74,.45))]+porte_m(.64,1.15,(.55,1.74,.05))+[o for x in(-1.35,1.15) for o in lucarne_m((x,2.0,2.05),0,.54)]
    O+=cercle_runes((.05,-.45,.04),1.35,.3)+[o for x,y,k in((-.55,-.15,.3),(.75,-.75,-.2),(.35,.35,.5)) for o in mannequin((x,y,.10),k-TOUR)]+ratelier(1.5,(3.15,.65,.05),-G,7)+ratelier_epees((-3.15,.25,.05),G,1.4)+armure((-3.0,1.35,.05),.6)+armure((2.85,-1.55,.05),-.4)+grappe((-2.75,-2.15,.04),.75,5)+tonneau((2.95,-2.35,.05),.21,.54)+flotte(ici(epee((0,0,0),1.15),(0,0,0)),(1.95,-.25,.85),.3)+flotte(ici(epee((0,0,0),1.15),(0,0,0)),(-1.75,-1.05,.85),-.3)
    O+=flanc([o for y in(-1.75,-.35,1.05,2.45) for o in ici(fanion(.36,.95),(y,-.28,1.35))],a,0)+[o for x in(-2.55,2.65) for o in ici(fanion(.36,.95),(x,b0-.30,1.35))]
    O+=lanterne((-1.05,-4.75,0),1.25,.1)+lanterne((1.05,-4.75,0),1.25,-.1)+etendard((-1.65,-5.45,0),.1)+etendard((1.65,-5.45,0),-.1)+drapeau((0,b0,3.9),1.5,1.05,.48,VENT)+grappe((4.95,-.85,0),.75,5,X.gemmev)
    O+=dallage(lambda x,y:.95 if abs(x+.1*sin(y*3))<.92 and y<b0-.6 else 0,-1.1,1.1,-6.1,-3.6,.42,X.pave)+arbres([(-4.85,1.35,2.5),(-2.1,4.75,3.0),(.2,4.85,3.1),(2.2,4.75,2.9),(5.05,2.15,2.4)])+lavandes([(-4.85,-1.4,.36),(-2.65,-4.45,.38),(2.75,-4.45,.38),(5.05,.65,.36)])+buis_([(-5.05,.05,.42,'blanc'),(5.0,-2.35,.42,'bleu')])
    return O+rocm([(-5.2,-2.9,.30),(-5.05,2.9,.32),(5.3,3.3,.30),(3.95,-4.75,.24)],10)+herbem3(64,lambda x,y:abs(x)<1.2 and y<-3.5)
def forge_():
    """la forge des runes : feu bleu sous une hotte d'or, grande cheminée torse, épées qui volent"""
    graine(635); O=solm3(65); O+=corps_m(-3.15,-.25,-.35,3.25,0,2.25,1.65)+porte_m(.95,1.65,(-1.70,-.36,.05))+ici(rosace_m(.32),(-1.70,-.40,2.60))+[o for s in(-1,1) for o in ici(fanion(.36,1.35),(-1.70+s*1.05,-.40,1.95))]+[o for y in(.75,2.15) for o in fenetre_m(.30,.95,(-.24,y,.65),G)][:0]+lucarne_m((-.75,.35,2.80),G,.60)
    x0,x1,y0,y1=-.15,3.55,-.35,2.95; h=2.05; O+=[boite('sol',x0,x1+.1,y0-.1,y1,0,.14,X.pave2,.03),boite('mf',x0,x1,y1-.2,y1,.1,h+.3,X.mur,.03)]+[o for x in(.35,1.85,3.35) for o in colonne((x,y0+.10,.13),h-.05,.12)]+[o for y in(1.25,2.6) for o in colonne((3.35,y,.13),h-.05,.12)]+corps_m(x0,x1,y0-.05,y1,h+.08,.26,1.25,'x')
    # l'âtre bleu, la cheminée torse
    cx,cy=1.55,1.95; O+=[boite('at',cx-.85,cx+.85,cy-.95,cy+.4,.12,.88,X.mur2,.04),boite('at2',cx-.93,cx+.93,cy-1.03,cy+.4,.84,.95,X.blanc,.025)]+[o for q in(-.45,0,.45) for o in flammes((cx+q,cy-.50,.93),.24,.78,11,X.feu2)]
    vs=[];fs=[]; m=10; k=34
    for j in range(k+1):
        z=2.2+4.1*j/k; r=.50-.16*j/k
        for i in range(m): b=tau*i/m+j*.115; e=r*(1+.12*(i%2)); vs.append((cx+e*cos(b),cy+.35+e*sin(b),z))
    fs=[(j*m+i,j*m+(i+1)%m,(j+1)*m+(i+1)%m,(j+1)*m+i) for j in range(k) for i in range(m)]; O+=[objet('tors',vs,fs,X.blanc,True),rond('tco',(cx,cy+.35,6.25),[(.32,0),(.50,.08),(.52,.22),(.42,.30),(.30,.30),(.28,.1)],X.dore,24)]+flammes((cx,cy+.35,6.40),.24,.75,11,X.feu2)+[rond('tba',(cx,cy+.35,z),[(r_,0),(r_+.05,.02),(r_+.05,.09),(r_,.11)],X.dore,24) for z,r_ in((3.55,.52),(5.05,.45))]
    O+=enclume((1.05,-1.05,0),-.4)+enclume((2.55,-1.15,0),.3)+[tonneau((1.85,-1.65,0),.32,.50)[0],cyl('eauc',(1.85,-1.65,.42),.27,.27,.02,X.eau,16)]+ratelier_epees((3.35,-1.45,0),.1)+armure((.35,-1.55,0),.2)+armure((-3.45,-1.25,0),.4)+[o for x,y,z,q in((-.35,-2.35,1.0,.2),(.25,-2.75,1.25,-.3),(.85,-2.35,1.45,.5)) for o in flotte(ici(epee((0,0,0),1.15),(0,0,0)),(x,y,z),q)]
    O+=[o for i in range(3) for o in gemme_((3.95+.3*(i%2),.35+.35*i,0),.42,(X.gemme,X.gemmev,X.gemme)[i])]+caisse((4.15,1.75,0),.44,.2)+tonneau((4.05,2.45,0),.21,.54)+tas_charbon((-3.75,.85,0),.40)+brouette_((2.85,-2.75,0),.5)+muretm((-4.25,-2.95),(-3.15,-2.95),.4)+[o for x in(-2.95,-.45) for o in borne((x,-3.05,0),.85,.34)]+lanterne((-2.75,-1.55,0),1.15,.3)+etendard((-3.85,-2.05,0),.1)+etendard((3.95,-2.55,0),-.1)+drapeau((-2.95,3.15,2.3),2.9,1.10,.50,VENT)
    O+=dallage(lambda x,y:.95 if abs(x+1.70+.12*sin(y*3))<.72 and y<-.6 else (.85 if -.4<x<4.0 and -2.1<y<-.5 else 0),-3.0,4.5,-5.0,.2,.42,X.pave)+arbres([(-4.25,1.65,2.7),(-3.6,3.75,3.1),(-1.4,4.25,3.3),(.6,4.05,3.1),(2.6,4.05,2.9),(4.55,3.35,2.5)])+lavandes([(-4.85,-1.2,.38),(-1.15,-4.25,.36),(1.75,-4.15,.38),(5.0,-1.45,.36),(5.15,1.35,.34)])+buis_([(-4.85,.35,.44,'blanc'),(4.55,-3.75,.40,'bleu')])
    return O+rocm([(-5.05,-2.4,.32),(-4.85,2.9,.34),(5.3,-.4,.24),(5.05,2.5,.3)],11)+herbem3(65,lambda x,y:-2.5<x<-.9 and y<-3)
def temple():
    """le sanctuaire du ciel : rotonde de colonnes ouverte, cristal géant qui lévite entre des anneaux d'or, dôme étoilé"""
    graine(636); O=solm3(66); y=.95; H=.96
    O+=[cyl('d%d'%i,(0,y,0),3.45-.30*i,3.42-.30*i,H*(i+1)/4,(X.murr2,X.pave2,X.murr2,X.pave2)[i],64) for i in range(4)]
    R=2.05; hc=2.55; O+=[o for i in range(10) for o in colonne((R*cos(tau*i/10+G+tau/20),y+R*sin(tau*i/10+G+tau/20),H),hc,.155)]
    z=H+hc; O+=[rond('en',(0,y,z),[(1.75,0),(2.28,0),(2.30,.08),(2.30,.42),(2.42,.50),(2.42,.62),(1.75,.62)],X.blanc,64),rond('ef',(0,y,z+.12),[(2.305,0),(2.325,.005),(2.325,.235),(2.305,.24)],X.drap,64)]+[rond('eg',(0,y,z+q),[(2.30,0),(2.335,0),(2.335,.045),(2.30,.045)],X.dore,64) for q in(.075,.355)]+[o for i in range(20) for o in ici(penche(etoile_plate((0,0,0),.088,0,X.dore,5,.02),(0,0,0),'X',G),(2.325*cos(tau*i/20),y+2.325*sin(tau*i/20),z+.24),tau*i/20+G)]
    # la couronne de griffes d'or, ouverte sur le ciel, et le grand cristal qui en sort
    O+=[tube('co',[(2.16*cos(b),y+2.16*sin(b),z+.62),(2.34*cos(b),y+2.34*sin(b),z+1.25),(2.02*cos(b),y+2.02*sin(b),z+1.95),(1.42*cos(b),y+1.42*sin(b),z+2.45)],lambda u:.125*(1.08-.86*u),X.dore,res=4) for b in np.linspace(0,tau,11)[:-1]+tau/20]+[rond('ca',(0,y,z+.60),[(1.72,0),(2.34,0),(2.34,.12),(1.72,.12)],X.dore,64)]+[o for b in np.linspace(0,tau,11)[:-1] for o in etoile3((2.02*cos(b),y+2.02*sin(b),z+.98),.24,b+G)]
    vs=[];fs=[]; m=48
    for q in np.linspace(0,.62,7): vs+=[(2.26*cos(tau*i/m)*cos(q),y+2.26*sin(tau*i/m)*cos(q),z+.72+1.15*sin(q)) for i in range(m)]
    O.append(objet('voute',vs,[(j*m+i,j*m+(i+1)%m,(j+1)*m+(i+1)%m,(j+1)*m+i) for j in range(6) for i in range(m)],X.ardoise,False)); O[-1].modifiers.new('e','SOLIDIFY').thickness=.06; O+=[tube('lev',[(2.26*cos(.62)*cos(tau*i/m),y+2.26*cos(.62)*sin(tau*i/m),z+.72+1.15*sin(.62)+.02) for i in range(m+1)],.055,X.dore,res=2)]
    O+=[cyl('au',(0,y,H),.95,.80,.35,X.blanc,40),anneau('ar',(0,y,H+.35),.66,.78,.05,X.dore,48)]+gemme_((0,y,z-.35),4.05,X.gemme,.235)+penche([anneau('an',(0,0,-.03),1.38,1.48,.06,X.dore,64)],(0,y,z+2.05),'X',.36)+[o for i in range(5) for o in gemme_((1.55*cos(tau*i/5),y+1.55*sin(tau*i/5),z+2.55+.22*(i%2)),.52,X.gemmev)]
    O+=ici(marches(2.3,5,H,.28),(0,y-3.32,0))+[o for s in(-1,1) for o in [boite('jo',s*1.45-.22,s*1.45+.22,y-4.55,y-2.95,0,.85,X.mur,.03),boite('jo2',s*1.45-.28,s*1.45+.28,y-4.61,y-2.95,.82,.94,X.blanc,.02)]+[rond('va',(s*1.45,y-4.25,.94),[(.12,0),(.10,.12),(.30,.28),(.36,.40),(.30,.40),(.2,.32)],X.dore,22)]+flammes((s*1.45,y-4.25,1.25),.24,.70,11,X.feu2)]
    O+=[o for s in(-1,1) for o in tour_ronde((s*3.75,2.75,0),.62,2.65,1.85,.42,2.5 if s<0 else 1.9,(.5,),(-G,0.),5,.12,dec=.4)]+garde((-2.95,-2.75,0),0,1.35,'gardien')+garde((2.95,-2.75,0),0,1.35,'gardien')+cercle_runes((0,-4.95,0),.90,.3)+pierres_volantes([(-3.65,-.65,1.15,.26),(-4.15,-1.05,1.65,.19),(3.75,-.55,1.25,.26),(4.25,-.95,1.75,.18)])+grappe((-4.25,-1.05,0),.85,6)+grappe((4.25,-1.15,0),.85,6,X.gemmev)
    O+=[o for x,yy,t in((-1.75,-5.25,.1),(1.75,-5.25,-.1)) for o in etendard((x,yy,0),t,1.7,.50)]+dallage(lambda x,q:0 if math.hypot(x,q+4.95)<1.0 else (.97 if (abs(x)<2.6 and -4.6<q<-3.4) or math.hypot(x,q+4.95)<1.45 else (.85 if 3.5<math.hypot(x,q-y)<4.05 and q<2.2 else 0)),-4.4,4.4,-6.2,2.9,.40,X.pave2)
    O+=arbres([(-4.75,1.15,2.5),(-2.6,4.55,3.2),(-.4,4.85,3.4),(1.8,4.75,3.3),(4.75,1.25,2.4)])+lavandes([(-3.85,-3.45,.40),(3.85,-3.45,.40),(-5.05,-.15,.36),(5.05,-.15,.36),(-2.75,-4.75,.34),(2.75,-4.75,.34)])+buis_([(-4.95,2.6,.44,'blanc'),(4.95,2.6,.44,'bleu'),(3.3,4.35,.42,None)])
    return O+rocm([(-5.2,-2.0,.30),(5.25,-2.0,.28),(-4.2,3.95,.32),(4.55,3.75,.30)],12)+herbem3(66,lambda x,y:abs(x)<1.5 and y<-3)
P2_=(12.2,11.4,5.2,7.5); P3_=(17.0,15.4,7.2,10.0)
MB.PLANS_MAGES|={'maison':(maison,*P2_),'moulin':(moulin,12.6,12.6,5.4,8.5),'camp-bucherons':(camp_bucherons,*P2_),'camp-mineurs':(camp_mineurs,*P2_),'ferme':(ferme,*P2_),'tour-guet':(tour_guet,13.6,15.4,5.2,11.5),**{f'champ-{e}':(lambda e=e:ferme(e),*P2_) for e in range(3)},
 'archerie':(archerie,*P3_),'ecurie':(ecurie,*P3_),'atelier-siege':(atelier_siege,*P3_),'caserne':(caserne,*P3_),'forge':(forge_,17.0,16.6,7.2,11.2),'temple':(temple,17.0,16.6,7.2,11.2)}
