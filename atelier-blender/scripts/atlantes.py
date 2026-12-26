# atlantes.py : les onze autres bâtiments du peuple de la mer (le Centre-Ville et la caserne sont dans batiments.py)
from batis import *
G=pi/2   # pour les pièces accrochées au flanc +X
def jardin(P): return [o for x,y,l,f in P for o in buisson_((x,y,0),l,f)]
def bois(P): return [o for x,y,h in P for o in cypres_((x,y,0),h,.25)]
def flanc(O,x,y=0,z=0): return ici(O,(x,y,z),G)
def porte(x,z,l,h,y): return vantaux(x,z,l,h,y-.02)+arc_claveaux(x,z,l,h,y,.15,.10,9)
def sol2(s=3.95,g=0): return terre_battue(autour(s,s,.40,g),.70)
def herbes2(g,saute=lambda x,y:False): return verdure(bord(3.55,3.55,62,.88,1.06,saute,g),.08,.20)
def sol3(s=5.8,g=0): return terre_battue(autour(s,s,.45,g),.72)
def herbes3(g,saute=lambda x,y:False): return verdure(bord(5.2,5.2,90,.88,1.07,saute,g))
# ======== 2×2
def maison():
    graine(101); O=sol2(3.95,1); h,f=2.25,1.25; yc,d,l=.60,2.4,3.4; ya=yc-d/2; xb=-.35+l/2
    O+=corps(d,l,h,f,(-.35,yc,0),G,.16,.18); toit=lambda y:h+.03+f*(1-abs(y-yc)/(d/2))
    O+=porte(-.75,.16,.74,1.36,ya-.02)+[boite('seuil',-1.25,-.25,ya-.42,ya,0,.16,X.pave2,.03)]+coquille((-.75,ya-.12,1.74),.22)
    O+=fenetre(.35,.78,.42,.66,ya-.02)+jardiniere(.80,(.35,ya-.16,.50),0,'bleu')+ici(fanion(.40,1.25),(-1.68,ya-.03,1.85))
    O+=lucarne2((-1.10,yc-.72,toit(yc-.72)),0,.60)+lucarne2((.42,yc-.72,toit(yc-.72)),0,.60)+cheminee((.62,yc+.42,h),f+.62,.44)
    # le flanc : fenêtre haute, auvent, table et jarres
    O+=flanc(fenetre(0,2.18,.40,.60,0),xb+.02,yc)+flanc(auvent(1.75,.85,1.02,1.42,7),xb+.04,yc-.05)+flanc(table(1.25,(0,-.48,0),0,1),xb+.04,yc-.05)+jarre((xb+.35,ya-.12,0),.60)+jarre((xb+.72,ya+.02,0),.44,X.lin)+tonneau((xb+.42,yc+1.15,0),.20,.52)
    # devant : murets, piliers, puits, linge, potager
    for x in(-1.35,-.15): O+=pilier((x,-2.45,0),.62,.30)
    O+=muret((-2.75,-2.45),(-1.52,-2.45))+muret((-2.75,-2.45),(-2.75,-.9))+muret((.02,-2.45),(.95,-2.45))
    O+=puits((1.75,-1.75,0))+linge((-2.45,-1.05),(-1.55,-2.10),.98,3)
    O+=dallage(lambda x,y:.95 if abs(x+.75+.12*sin(y*3))<.48 and y<ya-.35 else (.85 if xb<x<xb+.95 and -.9<y<1.6 else 0),-2.4,2.6,-3.35,1.7,.36,X.pave)
    O+=bois([(-2.55,.75,2.2),(-2.45,1.65,2.7),(.9,2.45,2.4),(-.9,2.55,2.6)])+jardin([(-2.35,-.55,.46,'blanc'),(.62,-2.10,.38,'bleu'),(1.05,-2.75,.36,'blanc'),(-2.45,-2.05,.34,'rose'),(2.75,1.35,.46,'bleu'),(2.5,-.75,.34,'blanc'),(-3.1,.1,.40,None)])
    O+=lierre(1.0,1.1,(-1.05,ya-.04,h-.1))+flanc(lierre(.8,1.0),xb+.03,yc+.95,h-.05)+rocaille([(-3.1,-1.2,.24),(2.75,-1.9,.24),(-2.9,2.2,.30),(2.7,2.2,.28),(.2,-3.05,.16)],3); return O+herbes2(1,lambda x,y:-1.4<x<0 and y<-2)
def moulin():
    graine(102); O=sol2(3.95,2); x0,y0=-.45,.55; H=3.75; r=lambda z:1.36-.10*z; m=16
    O+=[prisme('fut',(x0,y0,0),1.36,1.36-.10*H,H,X.mur,m,.03,0),prisme('pied',(x0,y0,0),1.50,1.44,.42,X.mur2,m,.05,0),prisme('an1',(x0,y0,1.62),r(1.62)+.05,r(1.62)+.04,.10,X.blanc,m,.02,0),prisme('frb',(x0,y0,H-.42),r(H-.42)+.03,r(H)+.05,.24,X.drap,m,0,0),prisme('frd',(x0,y0,H-.47),r(H)+.09,r(H)+.09,.05,X.dore,m,.008,0),prisme('co',(x0,y0,H-.16),r(H)+.10,r(H)+.24,.16,X.blanc,m,.03,0),prisme('co2',(x0,y0,H),r(H)+.24,r(H)+.24,.10,X.blanc,m,.02,0)]
    O+=coupole((x0,y0,H+.10),1.06,1.12,22,7,8,.75)
    ya=y0-1.33; O+=porte(x0,.14,.72,1.30,ya-.02)+[boite('seuil',x0-.5,x0+.5,ya-.45,ya+.1,0,.14,X.pave2,.03)]
    for b,z in((.62,2.15),(-.62,2.15),(1.25,1.25)): O+=ici(fenetre(0,z,.30,.52,0),(x0+r(z+.2)*sin(b),y0-r(z+.2)*cos(b),0),b)
    hy=y0-r(H-.55)-.42; O+=ici(ailes(2.35,.52,.64),(x0,hy,H-.18))+[boite('dog',x0-.24,x0+.24,hy+.25,y0,H-.45,H+.12,X.planche,.04)]
    # l'annexe aux grains, son auvent, les sacs et la charrette
    xb=2.35; h,f=1.18,.78; O+=corps(1.8,1.95,h,f,(1.35,.85,0),G,.20,.16); O+=flanc(porte(0,.05,.62,1.0,0),xb+.0,.85)+cheminee((1.55,1.35,h),.95,.30)
    O+=ici(auvent(1.55,.80,.92,1.22,7),(1.45,-.06,0)); O+=[o for x,y in((.95,-.35),(1.30,-.42),(1.65,-.34),(1.98,-.44)) for o in sac((x,y,0),.36)]+sac((1.13,-.38,.30),.32)+sac((1.50,-.38,.30),.32)
    O+=[penche([rond('meule',(0,0,-.07),[(.09,0),(.40,0),(.42,.02),(.42,.12),(.40,.14),(.09,.14)],X.claveau,24)],(0,0,0),'X',G-.25)[0]]; ici(O[-1:],(.55,-1.10,.40),-.25)
    O+=charrette((1.55,-1.85,0),-.35,'sacs')+tonneau((2.75,.05,0),.20,.52)+caisse((2.82,1.35,0),.40,.2,1)+panier() 
    for x in(-1.35,.35): O+=pilier((x,-2.55,0),.62,.30)
    O+=muret((-2.75,-2.55),(-1.52,-2.55))+muret((-2.75,-2.55),(-2.75,-.6))+etendard((-2.25,-1.55,0),.1,1.45,.42)+drapeau((2.25,1.75,h),1.55,.80,.36,VENT)
    O+=dallage(lambda x,y:.95 if abs(x-x0+.10*sin(y*3))<.50 and y<ya-.35 else (.7 if 0<x<2.6 and -1.2<y<-.05 else 0),-2.4,2.9,-3.35,1.6,.36,X.pave)
    O+=[ble((U(-2.6,-1.75),U(-2.35,-1.0),0),.5) for _ in range(16)]+bois([(-2.45,1.15,2.3),(-2.0,2.15,2.7),(2.6,2.3,2.0)])+jardin([(-2.55,-.1,.46,'blanc'),(-1.6,-.95,.36,'bleu'),(.75,-2.6,.38,'blanc'),(3.0,-.75,.36,'bleu'),(-.1,2.6,.5,None)])
    O+=ici(lierre(.9,1.2),(x0+1.20*sin(-.9),y0-1.20*cos(-.9),2.2),-.9)+rocaille([(-3.1,.6,.28),(2.95,-1.5,.22),(3.0,2.0,.30),(-1.0,2.95,.24)],4); return O+herbes2(2,lambda x,y:-1.4<x<.4 and y<-2)
def panier(p=(.15,-1.35,0)): return [rond('pan',p,[(.16,0),(.22,.20),(.20,.20)],X.boisc2,14)]+spheres([(p[0]+U(-.12,.12),p[1]+U(-.12,.12),.20) for _ in range(9)],.07,X.fruit[1])
def camp_bucherons():
    graine(103); O=sol2(3.95,3); h=1.55
    # la halle : poteaux, mur de pierre au fond, toit de tuiles bleues
    x0,x1,y0,y1=-1.35,2.05,.25,2.25; O+=[boite('fond',x0,x1,y1-.20,y1,0,h,X.mur,.03),boite('cote',x0,x0+.2,y0+.55,y1,0,h,X.mur,.03),boite('solh',x0-.1,x1+.1,y0-.1,y1,0,.06,X.pave2,.02),boite('nuit',x0+.2,x1,y1-.26,y1-.20,.06,h,X.planche,0)]
    for x in(x0+.05,(x0+x1)/2,x1-.05): O+=[boite('pot',x-.075,x+.075,y0-.075,y0+.075,.0,h,X.poutre,.02),boite('dé',x-.15,x+.15,y0-.15,y0+.15,0,.24,X.blanc,.03)]+[tube('con',[(x,y0,h*.62),(x+s*.36,y0,h-.05)],.045,X.poutre,res=2) for s in(-1,1) if x0<x+s*.36<x1]
    O+=[boite('sab',x0-.1,x1+.1,y-.08,y+.08,h-.06,h+.10,X.poutre,.02) for y in(y0,y1-.1)]+[boite('fr',x0-.12,x1+.12,y0-.11,y0-.08,h-.20,h-.06,X.drap,0)]
    c=(y0+y1)/2; O+=ici(toit_pignon(-(y1-y0)/2,(y1-y0)/2,-(x1-x0)/2,(x1-x0)/2,h+.12,1.02,.24,.18),((x0+x1)/2,c,0),G); q=[panneau('pgn',y1-y0,.02,.12,[],X.planche,1.0)]; O+=flanc(q,x1-.05,c,h+.08)+[boite('fc',x1-.12,x1+.0,y0,y1,h-.02,h+.14,X.poutre,.01)]
    O+=lucarne2((-.45,y0+.42,h+.12+1.02*.42),0,.58)+lucarne2((1.15,y0+.42,h+.12+1.02*.42),0,.58)
    # dessous : planches, outils ; à côté : la cabane et sa cheminée
    O+=pile_planches((.0,1.30,.06),0,1.5)+pile_planches((1.35,1.45,.06),.05,1.0)+ici(hache((0,0,0),0,.12),(.62,.35,.06))+ici(hache((0,0,0),0,-.2),(.80,.30,.06))+cheminee((-1.0,1.95,h-.2),1.75,.38)
    O+=corps(1.5,1.6,1.25,.75,(-2.0,1.20,0),0,.18,.14)+porte(-2.0,.04,.56,.98,.38)+ici(fanion(.30,.70),(-1.42,.36,1.05))
    # devant : les troncs, le billot, le chevalet, la charrette
    O+=pile_rondins((-1.75,-1.35,0),.10,2.0,4,.175)+pile_rondins((2.55,-.25,0),G+.05,1.9,3,.165)
    O+=[cyl('bil',(.35,-.75,0),.27,.25,.40,X.ecorce,16),cyl('bi2',(.35,-.75,.395),.24,.24,.02,X.boisc2,16)]+ici(hache((0,0,0),0,-.75),(.55,-.72,.05))+[o for x,y,a in((.75,-.45,.4),(.92,-.85,1.9),(.15,-1.18,.9),(.55,-1.25,2.7),(-.02,-.42,.2)) for o in buche((x,y),a)]
    O+=chevalet((.35,-2.10,0),.15)+charrette((2.05,-2.05,0),-.45,'bois')
    O+=dallage(lambda x,y:.75 if -.5<x<1.9 and -1.0<y<.2 else (.8 if -2.4<x<-1.6 and -.5<y<.4 else 0),-2.5,2.4,-1.6,.4,.36,X.pave)+[brins(26,.55,.035,2.2,X.ble,.020,.2,(U(-.2,1.4),U(-2.3,-.5),.01)) for _ in range(5)]
    for x in(-2.75,-.6): O+=pilier((x,-2.55,0),.58,.28)
    O+=cloture([(-2.55,-2.55),(-.80,-2.55)],.45)+drapeau((-2.75,.30,0),2.6,.85,.40,VENT)+[tube('sou',[(2.9,1.35,0),(2.9,1.35,.30)],lambda q:.22-.05*q,X.ecorce,res=4),cyl('soc',(2.9,1.35,.29),.17,.17,.02,X.boisc2,14)]
    O+=bois([(-2.95,2.0,2.5),(-1.6,2.75,2.8),(.3,2.95,3.0),(1.7,2.85,2.5)])+jardin([(-3.0,-.35,.42,'blanc'),(-1.55,-2.75,.34,'bleu'),(2.85,2.2,.46,None),(1.15,-3.0,.30,'blanc')])+rocaille([(-3.2,-1.9,.24),(3.1,.75,.22),(-.2,-2.95,.18),(-3.2,.8,.26)],5); return O+herbes2(3)
def buche(p,a,l=.34,r=.075): u=V((cos(a),sin(a),0))*l/2; c=V((*p,r)); return rondin(c-u,c+u,r)
def pile_planches(p,a=0,l=1.5): return ici([amas('plk',[((U(-.05,.05),(i-1.5)*.20,.045+z*.075),(l/2*U(.94,1.03),.092,.028),U(-.015,.015)) for z in range(6) for i in range(4)],X.boisc2,.006)]+[boite('cal',x-.05,x+.05,-.42,.42,0,.03,X.poutre,0) for x in(-l*.3,l*.3)],p,a)
def chevalet(p,a=0): return ici([tube('cx',[(x,-s*.24,0),(x,s*.20,.72)],.036,X.poutre,res=2) for x in(-.42,.42) for s in(-1,1)]+[tube('cl',[(-.42,0,.36),(.42,0,.36)],.028,X.poutre,res=2)]+rondin((-.85,0,.60),(.95,0,.60),.13)+[boite('scie',.10,.66,-.012,.012,.62,.74,X.fer,0),tube('scm',[(.08,0,.66),(.02,0,.86),(.70,0,.86),(.68,0,.66)],.020,X.boisc2,res=2)],p,a)
def camp_mineurs():
    graine(104); O=sol2(3.95,4)
    # la butte de roche et l'entrée de la mine
    for i,(x,y,z,a_,b_,c_) in enumerate(((1.35,1.75,.55,1.15,1.00,1.55),(2.25,1.35,.35,.85,.90,1.15),(.45,1.70,.30,.75,.80,1.05),(1.95,.72,.25,.72,.50,1.35),(.52,.85,.25,.45,.45,.95),(1.25,2.50,.25,.95,.65,1.00),(2.75,.75,.15,.55,.60,.75),(2.60,2.05,.2,.65,.65,.85),(-.10,2.20,.15,.55,.55,.70),(1.25,.95,1.55,.80,.55,.62),(2.05,.18,.10,.42,.38,.55),(3.05,1.45,.1,.38,.45,.45),(1.75,1.65,1.55,.55,.60,.75),(.80,1.55,1.35,.55,.55,.60),(2.85,.10,.05,.32,.30,.32),(.35,2.75,.1,.5,.4,.5))): O.append(roc((x,y,z),(a_,b_,c_),1200+i,X.roche if i%3 else X.nue))
    for i,(x,y,z,r_) in enumerate(((.62,.55,1.10,.20),(1.95,.35,1.15,.22),(1.30,.55,1.95,.24),(2.75,.35,.45,.20),(.28,1.05,.70,.20),(2.35,.85,1.25,.20),(1.75,1.05,2.05,.20))): O.append(roc((x,y,z),(r_*1.25,r_,r_*.95),1260+i,X.filon))
    O+=[brins(8,.06,.24,.9,X.brin,.018,p=q) for q in((1.35,1.5,2.05),(2.2,1.3,1.42),(.5,1.6,1.28),(1.9,.7,1.5))]
    ex,ey=1.25,.30; O+=[boite('trou',ex-.52,ex+.52,ey+.10,ey+1.0,0,1.30,X.noir,0)]+[boite('mon',ex+s*.58-.10,ex+s*.58+.10,ey-.12,ey+.12,0,1.36,X.poutre,.025) for s in(-1,1)]+[boite('lin',ex-.86,ex+.86,ey-.15,ey+.15,1.34,1.56,X.boisc2,.03),boite('mon2',ex-.62,ex+.62,ey+.35,ey+.5,1.18,1.32,X.poutre,.02)]+[tube('jc',[(ex+s*.55,ey-.02,.95),(ex+s*.22,ey-.02,1.36)],.05,X.poutre,res=2) for s in(-1,1)]
    O+=ici(fanion(.36,.62),(ex,ey-.14,1.36))+[o for s in(-1,1) for o in cristal((ex+s*.72,ey,1.56),.26)]
    O+=rails((ex,ey+.6),(ex,-1.95))+wagonnet((ex,-.85,.08),G)+[boite('but',ex-.42,ex+.42,-2.12,-1.98,.05,.42,X.poutre,.02)]
    # la cabane, la chèvre de levage, l'or et les outils
    O+=corps(1.9,2.0,1.45,.92,(-1.45,1.00,0),0,.22,.16)+porte(-1.60,.06,.62,1.10,.0)+ici(fanion(.34,.92),(-.78,-.03,1.18))+lucarne2((-1.45+.60,.75,1.45+.03+.92*.37),G,.54)+cheminee((-1.95,1.45,1.4),1.05,.34)+fenetre(-2.12,.62,.26,.42,-.02)
    O+=ici(auvent(1.30,.72,.88,1.20,5),(-2.38,1.0,0),-G)
    from chantier import chevre,brouette,tas_pierres
    O+=chevre((2.55,-.65,0),1.95,.5)+brouette((.10,-2.15,0),2.6)+tas_or((2.45,-1.95,0),.52,1)+tas_or((-.05,-.85,0),.36,2)+caisse((-.65,-1.75,0),.44,.2)+[*spheres([(-.65+U(-.14,.14),-1.75+U(-.14,.14),.36+U(0,.05)) for _ in range(14)],.062,X.pepite)]+caisse((-1.12,-1.95,0),.40,-.2)+[*spheres([(-1.12+U(-.13,.13),-1.95+U(-.13,.13),.33+U(0,.05)) for _ in range(12)],.062,X.pepite)]
    O+=pioche((-2.45,-.12,0),.2,.12)+pioche((-1.05,-.10,0),.1,-.18)+pioche((.35,-.02,0),.1,.25)+tonneau((-2.75,-.35,0),.20,.52)+tonneau((-2.95,-.02,0),.18,.46)+brasero((.42,-1.45,0),.70)
    for x in(-2.35,-1.0): O+=pilier((x,-2.65,0),.60,.29)
    O+=muret((-2.95,-2.0),(-2.50,-2.60))+dallage(lambda x,y:.9 if abs(x+1.65+.1*sin(y*3))<.46 and y<-.1 else (.35 if -.6<x<2.4 and -1.9<y<.1 else 0),-2.5,2.6,-3.35,.2,.36,X.pave)
    O+=drapeau((-2.55,2.05,1.35),1.55,.85,.40,VENT)+bois([(-2.95,1.55,2.3),(-2.2,2.6,2.6),(-1.0,2.75,2.5)])+jardin([(-3.1,.55,.40,'bleu'),(-.45,-2.75,.34,'blanc'),(3.0,.05,.34,None),(-1.7,-1.45,.30,'blanc')])+rocaille([(3.05,-1.35,.28),(1.45,-2.85,.26),(-3.15,-1.1,.24),(2.0,-2.6,.20),(3.1,1.4,.34),(.75,-2.75,.16)],6); return O+herbes2(4)
def ferme(etape=3):
    """le champ clos d'Age of Empires : labours, blé, choux et citrouilles, un appentis au fond ; etape 0 à 2 : le champ qui pousse"""
    graine(105); s=2.62; O=sol2(3.95,5); O+=[boite('lab',-s,s,-s,s,-.02,.05,X.labour,0)]; n=13
    vs=[];fs=[]
    for i in range(n):   # les sillons, le long de X
        y=-s+.20+i*(2*s-.40)/(n-1); k=len(vs); m=40
        for j in range(m+1): x=-s+.08+(2*s-.16)*j/m; b=U(-.018,.018); vs+=[(x,y-.17,.03),(x,y-.05+b,.15+U(-.02,.02)),(x,y+.05+b,.15+U(-.02,.02)),(x,y+.17,.03)]
        fs+=[(k+4*j+q,k+4*j+4+q,k+4*j+5+q,k+4*j+1+q) for j in range(m) for q in range(3)]
    O.append(objet('sillon',vs,fs,X.labour)); Y=[-s+.20+i*(2*s-.40)/(n-1) for i in range(n)]
    libre=lambda x,y:not(y>.95 and x>-.75) and not(abs(x+.35)<.22)   # l'appentis et l'allée
    if etape==0:
        O+=piquets_([(-s*.98,-s*.98),(s*.98,-s*.98),(s*.98,s*.98),(-s*.98,s*.98)])
    for i,y in enumerate(Y):
        for x in np.arange(-s+.20,s-.10,.185 if etape>=2 else .24):
            x=float(x)+U(-.03,.03)
            if not libre(x,y) or etape==0: continue
            if x<-.35: O.append(ble((x,y,.12),{1:.16,2:.40,3:.62}[etape]*U(.9,1.1),X.pousse if etape<3 else X.ble))       # le blé
            elif y>-.80 and int(round((x+s)/.185))%2==0: O.append(brins(9,.05,{1:.10,2:.20,3:.27}[etape],1.3,X.pousse,.070 if etape>1 else .04,.8,(x,y,.12)))   # les choux
            elif y<=-.80 and etape>=1 and int(round((x+s)/.185))%3==0 and i%2==0: O+=[brins(8,.12,{1:.10,2:.17,3:.20}[etape],1.6,X.pousse,.065,.9,(x,y,.12))]+(spheres([(x+U(-.05,.05),y-.10,.22)],.125 if etape==3 else .07,X.fruit[0]) if etape>1 else [])
    # l'allée, la clôture et les piliers
    O+=dallage(lambda x,y:.95 if abs(x+.35)<.21 else 0,-.6,-.1,-3.3,1.2,.34,X.pave,.055); q=s+.16
    O+=cloture([(-.75,-q),(-q,-q),(-q,q),(-.80,q)],.50)+cloture([(.05,-q),(q,-q),(q,q*.35)],.50)
    for x in(-.75,.05): O+=pilier((x,-q,0),.62,.28)
    if etape==0: O+=ici(charrette((0,0,0),0,None),(1.2,-.6,.10),.35)
    else:   # l'appentis, le foin, l'épouvantail
        h=1.02; O+=[boite('af',-.72,2.30,2.42,2.60,0,h+.50,X.mur,.03),boite('ac',-.72,-.55,1.35,2.6,0,h+.18,X.mur,.03),boite('sola',-.75,2.35,1.10,2.6,0,.08,X.pave2,.02),boite('ad',-.55,2.30,2.36,2.42,.08,h+.45,X.planche,0)]+[boite('ap',x-.06,x+.06,1.12,1.24,0,h,X.poutre,.015) for x in(-.62,.80,2.22)]+[boite('as',-.80,2.40,1.10,1.24,h-.04,h+.08,X.poutre,.02)]
        O+=pan_tuiles((-.92,.95,h-.02),(2.52,.95,h-.02),(2.52,2.70,h+.88),(-.92,2.70,h+.88))+faitiere((-.95,2.70,h+.92),(2.55,2.70,h+.92),.10)
        for x in(-.92,2.52): O.append(biseaute('ra',[(x-.05,.93,h-.10),(x+.05,.93,h-.10),(x+.05,2.72,h+.80),(x-.05,2.72,h+.80),(x-.05,.93,h+.06),(x+.05,.93,h+.06),(x+.05,2.72,h+.97),(x-.05,2.72,h+.97)],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],X.blanc,.012))
        O+=[o for x,y,z in((.0,1.75,.08),(.0,2.12,.08),(.66,2.0,.08),(.10,1.92,.42)) for o in botte((x,y,z),U(-.1,.1),.95)]+tonneau((1.25,1.45,.08),.18,.46)+caisse((1.75,1.55,.08),.40,.1,0)+caisse((1.98,1.98,.08),.38,-.2,2)+[tube('fou',[(-.35,1.05,.0),(-.42,1.35,1.15)],.020,X.boisc2,res=2)]
        O+=epouvantail((1.15,-1.35,.10),.25)+(meule((2.95,1.55,0),.52,.85)+meule((3.05,.55,0),.40,.62) if etape==3 else [])+drapeau((2.30,2.50,h+.6),1.25,.80,.38,VENT)
        if etape==3: O+=charrette((1.55,-3.25,0),.12,'legumes')
    return O+bois([(-1.5,3.05,1.9),(-2.45,3.0,2.2)])+jardin([(-3.0,-2.95,.36,'blanc'),(3.0,-2.55,.34,'bleu'),(-3.15,.4,.34,None)])+rocaille([(-3.2,1.7,.22),(3.1,-.9,.18),(-1.6,-3.2,.16)],7)+herbes2(5,lambda x,y:abs(x+.35)<.4 and y<0)
def piquets_(P): from chantier import piquets; return piquets(P)
def epouvantail(p,a=0): return ici([tube('em',[(0,0,0),(0,0,1.25)],.035,X.poutre,res=2),tube('eb',[(-.42,0,.92),(.42,0,.92)],.030,X.poutre,res=2),rond('er',(0,0,.45),[(.24,0),(.17,.25),(.12,.50),(.05,.55)],X.drap,12),tube('em1',[(-.36,0,.92),(0,0,.96),(.36,0,.92)],lambda q:.075,X.drap,res=3),*spheres([(0,0,1.16)],.13,X.lin),rond('ch',(0,0,1.22),[(.25,0),(.24,.02),(.12,.05),(.09,.17),(.001,.20)],X.paille,14)]+[brins(6,.02,.16,1.6,X.ble,.018,.6,(s*.40,0,.86)) for s in(-1,1)],p,a)
def tour_guet():
    graine(106); O=sol2(3.95,6); H=5.0; a=1.10; b=.96
    def tronc_(z0,z1,a0,a1,mat,bi=.03,nom='fut'): return biseaute(nom,[(sx*a0,sy*a0,z0) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]+[(sx*a1,sy*a1,z1) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))],[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)],mat,bi)
    w=lambda z:a+(b-a)*z/H; T_=[tronc_(0,H,a,b,X.mur),tronc_(0,.95,a+.28,a+.04,X.mur2,.05),tronc_(1.95,2.07,w(2)+.06,w(2)+.06,X.blanc,.02),tronc_(H-.62,H-.40,b+.035,b+.035,X.drap,0),tronc_(H-.67,H-.62,b+.06,b+.06,X.dore,.008)]
    n=int((H-1.2)/.33); T_.append(amas('chaine',[((sx*(w(1.05+(i+.5)*.33)-.06),sy*(w(1.05+(i+.5)*.33)-.06),1.05+(i+.5)*.33),((.17,.10)[(i+(sx*sy>0))%2],(.10,.17)[(i+(sx*sy>0))%2],.155),0) for sx in(-1,1) for sy in(-1,1) for i in range(n)],X.claveau,.015))
    # le couronnement : corbeaux, parapet, créneaux
    e=1.36; T_+=[amas('corb',[c for i in range(6) for t in(-1,1) for c in(((-.85+i*.34,t*(b+.18),H-.17),(.075,.22,.15),0),((t*(b+.18),-.85+i*.34,H-.17),(.22,.075,.15),0))],X.claveau,.02),boite('pl',-e,e,-e,e,H-.02,H+.14,X.blanc,.03)]
    for k in range(4): c=[(-e+.12,-e+.12),(e-.12,-e+.12),(e-.12,e-.12),(-e+.12,e-.12)]; p,q=V((*c[k],0)),V((*c[(k+1)%4],0)); d=q-p; T_+=ici([boite('par',-d.length/2-.12,d.length/2+.12,-.12,.12,H+.12,H+.52,X.mur,.02)],tuple((p+q)/2),math.atan2(d.y,d.x))+creneaux(c[k],c[(k+1)%4],H+.50,X.mur,.34,.26,.13,.34,True)
    for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1)): T_+=cristal((sx*(e-.06),sy*(e-.06),H+.80),.30)
    # le belvédère et sa coupole
    z=H+.14; R=.80
    T_+=[prisme('bs',(0,0,z),.96,.96,.34,X.mur,8,.03)]+[o for i in range(8) for o in colonne((R*cos(tau*i/8+pi/8),R*sin(tau*i/8+pi/8),z+.34),1.05,.085)]+[prisme('be',(0,0,z+1.39),.98,1.06,.14,X.blanc,8,.03),prisme('bf',(0,0,z+1.30),.93,.93,.11,X.drap,8,0)]+coupole((0,0,z+1.56),.98,.98,20,7,8,.90)+brasero((0,0,z+.34),.35)
    O+=T_
    # les faces : porte, meurtrières, longues bannières
    y=-w(1)-.08; O+=porte(0,.42,.66,1.22,y+.04)+ici(marches(.95,3,.42,.24),(0,y-.10,0))+coquille((0,y-.05,1.98),.24)+ici(fanion(.52,1.75),(0,-w(4)-.02,H-.72))
    O+=flanc(fanion(.52,1.75),w(4)+.02,0,H-.72)+flanc(fenetre(0,1.15,.34,.62,0),w(1.4)+.03,0)
    for x in(-.62,.62): O+=meurtriere(x,3.1,-w(3.4)-.0,.6)+flanc(meurtriere(x,3.1,0,.6),w(3.4)+.0,0)
    O+=drapeau((e-.25,e-.25,H+.5),2.35,1.10,.50,VENT)
    # au pied : murets, piliers, armes, feu
    for x,yy in((-1.05,-2.55),(1.05,-2.55),(2.45,-1.15),(-2.45,-1.15)): O+=pilier((x,yy,0),.72,.32)
    O+=muret((-2.40,-1.32),(-1.22,-2.50),.46)+muret((1.22,-2.50),(2.40,-1.32),.46)+muret((2.45,-.97),(2.45,.9),.46)
    O+=ratelier(1.35,(1.62,.10,0),G,6)+brasero((-1.55,-1.55,0),.72)+brasero((1.60,-1.50,0),.72)+caisse((1.85,1.35,0),.42,.2)+tonneau((1.60,1.75,0),.20,.52)+carquois((1.95,-.85,0))
    O+=dallage(lambda x,y:.95 if abs(x+.1*sin(y*3))<.62 and y<-1.5 else (.75 if (abs(x)<2.2 and abs(y)<1.9) else 0),-2.4,2.5,-3.3,2.0,.36,X.pave)
    O+=bois([(-2.15,.55,2.4),(-2.0,1.55,3.0),(-1.05,2.25,3.3),(.7,2.4,2.7)])+jardin([(-2.65,-.45,.42,'bleu'),(-1.75,-2.35,.36,'blanc'),(1.85,-2.35,.36,'bleu'),(2.75,1.45,.42,'blanc'),(-1.45,-.75,.34,'blanc')])+rocaille([(-2.85,.55,.36),(-2.7,1.9,.30),(2.8,.45,.26),(2.2,2.4,.36),(-.75,-2.95,.18),(2.75,-1.75,.24),(-2.75,-1.75,.26)],8)
    return O+lierre(1.0,1.9,(-.55,-w(2.6)-.03,2.9))+flanc(lierre(.7,1.5),w(2)+.03,.65,2.3)+herbes2(6,lambda x,y:abs(x)<.7 and y<-2)
# ======== 3×3
def archerie():
    graine(111); O=sol3(5.75,11); yc,d,l,h,f=2.05,2.6,5.0,2.35,1.35; x0=.75; ya=yc-d/2; xb=x0+l/2; toit=lambda y:h+.03+f*(1-abs(y-yc)/(d/2))
    O+=corps(d,l,h,f,(x0,yc,0),G,.18,.20)+tour8((-2.75,2.05,0),.88,3.75,1.05,1.05,False,(6,5),.9)
    for x in(-.75,.75,2.25): O+=lucarne2((x,yc-.72,toit(yc-.72)),0,.62)
    O+=fenetre(2.55,.85,.46,.76,ya-.02)+jardiniere(.80,(2.55,ya-.16,.55),0,'bleu')
    # le pignon : porche à coquille, bannières ; l'auvent des arcs
    O+=flanc(porte(0,.14,.95,1.62,0),xb+.0,yc)+flanc([boite('seuil',-.75,.75,-.45,0,0,.14,X.pave2,.03)]+coquille((0,-.10,1.98),.30)+volute((.26,-.10,1.96),.14,1)+volute((-.26,-.10,1.96),.14,-1)+fenetre(0,2.55,.40,.56,-.01),xb,yc)
    for y in(-.92,.92): O+=flanc(ici(fanion(.42,1.35),(y,-.02,1.95)),xb,yc)
    O+=ici(auvent(3.0,1.05,1.12,1.60,11),(-.05,ya-.02,0))+ratelier_arcs(1.35,(-.75,ya-.30,0))+ratelier_arcs(1.20,(.75,ya-.30,0))+table(.95,(.75,ya-.85,0),0,2)
    # le pas de tir : cibles à gauche, archers à droite, clôture
    O+=[boite('pas',-4.1,-.3,-3.55,.45,0,.045,X.sable,0)]
    for x,y,r in((-3.55,-.05,.46),(-2.55,.15,.46),(-3.9,-1.25,.40)): O+=cible((x,y,.03),r,.45)
    O+=botte((-3.05,.45,0),.1)+botte((-3.05,.45,.34),-.15)+botte((-4.25,-.55,0),1.3)+meule((-4.35,.55,0),.42,.70)
    for x,y in((-3.62,-.22),(-3.44,-.30),(-2.62,-.05),(-2.45,.0)): O+=fleche((x,y,U(.62,.92)))
    O+=mannequin((-1.55,-.45,.03),.3)+mannequin((-.85,-.85,.03),.2)+[boite('ligne',-3.4,-.4,-3.02,-2.94,.04,.07,X.blanc,.01)]+carquois((-2.55,-2.75,.04))+carquois((-1.15,-2.75,.04))+arc_((-2.85,-2.75,.04),.6)+arc_((-1.45,-2.72,.04),.3)
    O+=cloture([(-1.05,-3.75),(-4.45,-3.75),(-4.45,.95)],.56)+cloture([(.15,-3.75),(1.25,-3.75)],.56)
    for x,y in((-4.45,-3.75),(-1.05,-3.75),(.15,-3.75),(1.35,-3.75)): O+=pilier((x,y,0),.92,.38)
    # la cour à droite : râteliers, caisses, établi du facteur d'arcs
    O+=ici(auvent(2.0,.95,1.05,1.45,8),(xb+.02,yc-2.05,0),G)+flanc(table(1.4,(0,-.5,0),0,0),xb+.02,yc-2.05)
    O+=muret((1.55,-1.95),(3.55,-1.95),.62)+pilier((1.45,-1.95,0),.95,.36)+pilier((3.65,-1.95,0),.95,.36)+ratelier_arcs(1.5,(2.55,-2.20,0),0,1.18)+tonneau((1.65,-1.35,0),.21,.54)+carquois((3.95,-2.05,0),9)+table(1.2,(2.35,-1.15,0),0,0)[:3]+[o for k in range(3) for o in arc_((2.0+k*.35,-1.15,.52),1.2,.5)]+caisse((4.35,-1.30,0),.42,.3)+caisse((4.75,-.85,0),.38,-.2)+carquois((4.45,2.95,0))
    O+=garde((3.95,ya-.15,0),G*.5,1.1)+etendard((-.45,-4.55,0),.05)+etendard((2.55,-3.65,0),-.1)+etendard((5.15,1.15,0),G)+drapeau((3.15,3.25,h+.4),2.1,1.05,.48,VENT)
    O+=dallage(lambda x,y:.95 if abs(x+.45+.12*sin(y*3))<.50 and y<-3.2 else (.92 if xb<x<5.25 and .9<y<3.1 else (.80 if 0<x<4.8 and -3.2+.1*x<y<-1.1 else (.7 if -1.6<x<1.6 and -1.0<y<ya else 0))),-1.7,5.3,-5.2,3.2,.42,X.pave)
    O+=bois([(-4.25,1.75,2.7),(-3.95,2.95,3.2),(-1.6,3.75,3.4),(.2,3.95,3.5),(2.0,3.95,3.3),(4.35,3.65,2.4)])+jardin([(-4.75,-2.3,.46,'blanc'),(-2.75,-4.35,.46,'bleu'),(1.75,-4.25,.50,'blanc'),(3.6,-2.85,.48,'bleu'),(5.0,-1.75,.42,'blanc'),(5.05,2.75,.46,'bleu'),(-4.85,1.25,.46,None),(.75,-3.35,.32,'blanc'),(3.85,.45,.34,'blanc')])
    O+=lierre(1.2,1.3,(1.55,ya-.05,h-.15))+flanc(lierre(.8,1.2),xb+.03,yc+1.0,h-.1)+rocaille([(-4.9,-.9,.32),(-4.95,2.4,.36),(-3.6,-4.45,.28),(4.55,-2.7,.30),(5.35,.15,.24),(5.1,3.7,.34),(.95,-4.75,.20)],11); return O+herbes3(11,lambda x,y:-1.2<x<.4 and y<-3)
def ratelier_arcs(l=1.3,p=(0,0,0),a=0,h=1.05): return ici([boite('rm',x-.045,x+.045,0,.10,0,h*.92,X.poutre,.01) for x in(-l/2,l/2)]+[boite('rb',-l/2,l/2,.02,.09,h*.66,h*.73,X.poutre,.01)]+[o for i in range(5) for o in arc_((-l/2+.12+i*(l-.34)/4,-.06,.03),0,h)],p,a)
def fleche(p): p=V(p); q=p+V((U(-.05,.05),-.42,.10)); return [tube('fl',[p,q],.012,X.boisc2,res=1),tube('pl',[p.lerp(q,.82),q],.030,X.lin,res=1)]
def stalle(x,l,h,y,robe=None):
    """un box ouvert : arche de pierre, demi-porte, et parfois un cheval qui passe la tête"""
    v=contour(x,0,l,h); O=[objet('box',[(a,y-.015,b) for a,b in v],[tuple(range(len(v)))],X.noir,False)]+arc_claveaux(x,0,l,h,y,.15,.10,9)+[amas('demi',[((x+(i-1.5)*l/4,y-.05,.40),(l/8-.008,.035,.36),0) for i in range(4)],X.planche,.01),boite('dp',x-l/2,x+l/2,y-.10,y-.03,.60,.68,X.boisc2,.01),boite('dp',x-l/2,x+l/2,y-.10,y-.03,.16,.24,X.boisc2,.01)]
    return O+(tete_cheval((x+.04,y-.05,.02),.15,robe) if robe is not None else [])
def ecurie():
    graine(112); O=sol3(5.75,12); yc,d,l,h,f=1.95,2.9,6.6,2.30,1.45; x0=-.15; ya=yc-d/2; xb=x0+l/2; toit=lambda y:h+.03+f*(1-abs(y-yc)/(d/2))
    O+=corps(d,l,h,f,(x0,yc,0),G,.20,.22)
    for i,x in enumerate((-2.75,-1.55,-.35)): O+=stalle(x,.86,1.68,ya-.02,(0,1,None)[i])+[o for o in ici(fanion(.30,.62),(x+.60,ya-.05,1.72))]
    for x in(-2.4,-.9,.6,2.0): O+=lucarne2((x,yc-.80,toit(yc-.80)),0,.62)
    # l'avant-corps à grande arche, coquille et bannières
    px=1.85; pw=2.3; O+=corps(pw,1.7,2.55,1.15,(px,ya-.25,0),0,.16,.16); py=ya-.25-.85; O+=porte(px,.0,1.25,1.95,py-.0)+coquille((px,py-.14,2.62),.34)+volute((px+.28,py-.14,2.60),.16,1)+volute((px-.28,py-.14,2.60),.16,-1)
    for s in(-1,1): O+=ici(fanion(.36,1.45),(px+s*.90,py-.04,2.12))+pilier((px+s*1.45,py-.55,0),1.05,.38)
    # le pignon : lanternon au faîte, auvent à foin et charrette
    O+=flanc(fenetre(0,2.45,.46,.66,0)+porte(-.0,.0,.86,1.45,0),xb+.01,yc)+ici(auvent(2.4,1.05,1.15,1.60,9),(xb+.02,yc+.0,0),G); O+=[o for x,y,z in((3.62,3.05,0),(3.62,3.05,.34),(4.05,2.95,0)) for o in botte((x,y,z),.1)]
    z=h+f; O+=[boite('lant',x0-.42,x0+.42,yc-.42,yc+.42,z-.35,z+.42,X.mur,.03),boite('lantc',x0-.54,x0+.54,yc-.54,yc+.54,z+.40,z+.52,X.blanc,.02),boite('lantn',x0-.26,x0+.26,yc-.435,yc-.42,z+.10,z+.36,X.noir,0),boite('lantn',x0+.42,x0+.435,yc-.26,yc+.26,z+.10,z+.36,X.noir,0)]+coupole((x0,yc,z+.54),.50,.52,14,5,8,.75)
    # l'enclos : chevaux, abreuvoir, foin
    O+=[boite('encl',-4.35,.15,-3.65,ya-.35,0,.04,X.sable,0)]+cloture([(-4.45,ya-.05),(-4.45,-3.75),(.25,-3.75),(.25,-.70)],.66)+cheval((-2.85,-1.45,.04),.25,1.32,0)+cheval((-1.75,-2.75,.04),pi+.45,1.28,1)
    O+=[boite('auge',-4.2,-2.95,-3.45,-3.0,0,.42,X.mur2,.03),boite('augee',-4.12,-3.03,-3.37,-3.08,.36,.43,X.eau,0)]+meule((-3.95,-.35,0),.50,.75)+botte((-.35,-1.15,0),.3)+botte((-.45,-1.15,.34),.1)
    for x,y in((-4.45,-3.75),(.25,-3.75)): O+=pilier((x,y,0),.95,.38)
    # la cour, la statue du cheval cabré sur son socle
    O+=[boite('soc',2.95,4.05,-3.25,-2.45,0,.55,X.mur,.04),boite('soc2',2.87,4.13,-3.33,-2.37,.52,.64,X.blanc,.025),boite('soc3',2.94,4.06,-3.265,-2.44,.36,.47,X.drap,0)]+statue_cheval((3.52,-2.85,.64),pi+.35)
    O+=charrette((4.55,.25,0),G+.35,'foin')+ratelier(1.2,(.72,-2.05,0),0,5)+tonneau((3.55,-.35,0),.21,.54)+etendard((1.05,-4.45,0),.05)+etendard((2.65,-4.45,0),-.05)+drapeau((-3.35,yc,z+.05),1.75,1.05,.48,VENT)
    O+=dallage(lambda x,y:.95 if abs(x-px+.10*sin(y*3))<.92 and y<py-.05 else (.88 if .5<x<4.7 and -2.2<y<-.6 else (.75 if xb<x<4.9 and .7<y<3.3 else 0)),-.1,5.2,-5.2,3.3,.42,X.pave)+rosace((px,-3.10,0),.62)
    O+=bois([(-4.35,1.25,2.4),(-4.45,2.45,3.0),(-3.2,3.95,3.3),(-1.4,4.05,3.4),(.6,4.05,3.4),(2.4,3.95,3.1)])+jardin([(-4.9,-1.6,.46,'blanc'),(-2.0,-4.35,.48,'bleu'),(.75,-3.55,.40,'blanc'),(3.65,-4.05,.48,'bleu'),(4.75,-1.95,.46,'blanc'),(4.95,1.85,.42,'bleu'),(-4.9,.35,.42,None),(2.75,-1.75,.30,'bleu')])
    O+=lierre(1.1,1.2,(-3.15,ya-.05,h-.1))+flanc(lierre(.8,1.3),xb+.03,yc-1.05,h-.1)+rocaille([(-5.05,-.55,.34),(-4.95,3.2,.34),(-3.4,-4.45,.28),(4.55,-3.35,.28),(5.25,-.65,.26),(4.9,3.4,.36),(.55,-4.55,.18)],12); return O+herbes3(12,lambda x,y:.9<x<2.8 and y<-3)
def statue_cheval(p,a=0):
    """un cheval doré sur son socle, un antérieur levé"""
    av=(X.robe,X.crin); X.robe=[X.dore]*3; X.crin=X.dore; O=cheval((0,0,0),0,.92,0,False); X.robe,X.crin=av
    T_=M.Scale(.92,4)@M.Translation(V((.33,0,.84)))@M.Rotation(-.85,4,'Y')@M.Translation(V((-.33,0,-.84)))@M.Scale(1/.92,4)
    for o in O[7:9]: o.matrix_basis=T_@o.matrix_basis
    return ici(O,p,a)
def atelier_siege():
    graine(113); O=sol3(5.75,13); w,d,h,f=3.9,4.6,2.75,1.55; xc,yc=.85,1.15; ya=yc-d/2; xb=xc+w/2; toit=lambda x:h+.03+f*(1-abs(x-xc)/(w/2))
    O+=corps(w,d,h,f,(xc,yc,0),0,.22,.22)+tour8((-2.25,2.35,0),.92,3.95,1.10,1.05,False,(6,5),.9)
    # la grande baie de charpente, sombre, et ses deux battants ouverts
    lw,lh=2.55,2.45; v=contour(xc,0,lw,lh); O+=[objet('baie',[(a,ya-.02,b) for a,b in v],[tuple(range(len(v)))],X.noir,False)]+arc_claveaux(xc,0,lw,lh,ya-.02,.24,.15,13)+coquille((xc,ya-.16,2.92),.42)+volute((xc+.35,ya-.16,2.90),.20,1)+volute((xc-.35,ya-.16,2.90),.20,-1)
    O+=[boite('pint',xc+s*1.12-.07,xc+s*1.12+.07,ya-.06,ya+.0,0,1.5,X.poutre,.02) for s in(-1,1)]+[tube('jam',[(xc+s*1.1,ya-.05,1.25),(xc+s*.45,ya-.05,2.10)],.07,X.poutre,res=2) for s in(-1,1)]+[boite('tirant',xc-1.0,xc+1.0,ya-.10,ya-.01,2.02,2.18,X.boisc2,.02)]
    for s in(-1,1): O+=ici(fanion(.42,1.55),(xc+s*1.68,ya-.04,2.28))+pilier((xc+s*2.15,ya-.45,0),1.25,.42)
    for y in(-.05,1.35,2.55): O+=lucarne2((xc+w/2*.62,y,toit(xc+w/2*.62)),G,.62)
    # la machine sur le pavé, prête à partir
    O+=catapulte((xc-.15,ya-1.75,.03),.10,1.18)+[pierre((xc+U(-.35,.35)+1.55,ya-2.75+U(-.20,.20),0),.17,1300+i,False) for i in range(6)]+[pierre((xc+1.55,ya-2.75,.24),.17,1310,False)]
    # le flanc : appentis des charrons, roues, bois d'œuvre
    O+=flanc(fenetre(-1.55,.85,.42,.72,0)+fenetre(1.75,.85,.42,.72,0),xb+.01,yc)+ici(auvent(2.6,1.15,1.15,1.65,9),(xb+.02,yc+.05,0),G)+flanc(table(1.7,(0,-.45,0),0,3)[:3],xb+.02,yc+.05)
    O+=roue((xb+.28,yc-1.55,.46),.46,G,.055,.18)+roue((xb+.45,yc-2.05,.40),.40,G+.2,.05,.20)+roue((xb+1.35,yc+.75,.42),.42,.4,.05,.05)+ici(pile_planches((0,0,0),0,2.0),(xb+1.35,yc+2.1,0),G)
    # à gauche : l'atelier découvert, troncs, chevalet, bélier en chantier
    O+=ici(auvent(2.2,1.10,1.15,1.65,9),(-2.25,1.35,0))+pile_planches((-2.55,.95,0),0,1.5)+ici(hache((0,0,0),0,.15),(-1.45,.65,0))+pile_rondins((-3.35,-1.15,0),G-.05,2.2,4,.17)+chevalet((-1.95,-.90,0),.35)
    O+=belier((-2.35,-2.75,0),.18)+tonneau((-1.35,.35,0),.21,.54)+caisse((-1.05,-3.25,0),.44,.3)+[o for x,y,a in((-1.7,-1.55,.4),(-2.35,-1.45,1.9),(-1.35,-1.35,2.5)) for o in buche((x,y),a)]
    from chantier import chevre
    O+=chevre((4.25,-1.55,0),2.45,.3)+caisse((3.25,-3.35,0),.46,.2)+tonneau((3.75,-3.05,0),.21,.54)+cloture([(-4.55,.35),(-4.55,-3.65),(-3.35,-3.65)],.56)+pilier((-4.55,-3.65,0),.95,.38)+pilier((-3.25,-3.65,0),.95,.38)
    O+=drapeau((xb-.15,3.35,h),2.35,1.10,.50,VENT)+etendard((-.85,-4.75,0),.05)+etendard((2.75,-4.55,0),-.05)
    O+=dallage(lambda x,y:.95 if abs(x-xc+.12*sin(y*3))<1.55 and y<ya-.05 else (.75 if xb<x<4.6 and -1.2<y<3.0 else 0),-1.0,5.0,-5.2,3.2,.44,X.pave)+[brins(24,.6,.035,2.2,X.ble,.020,.2,(U(-3.0,-1.2),U(-2.2,-.3),.01)) for _ in range(6)]
    O+=bois([(-4.0,2.15,2.7),(-3.45,3.25,3.3),(-1.2,3.95,3.5),(.4,4.15,3.6),(1.9,4.15,3.5),(3.4,4.0,2.9)])+jardin([(-4.85,1.2,.46,'blanc'),(-4.95,-1.9,.42,None),(-1.85,-4.15,.46,'bleu'),(4.25,-2.85,.44,'blanc'),(5.15,.45,.42,'bleu'),(5.0,3.65,.46,'blanc'),(3.45,-4.15,.40,'bleu')])
    O+=flanc(lierre(1.0,1.5),xb+.03,yc+1.0,h-.1)+rocaille([(-5.1,-.65,.32),(-4.75,2.8,.36),(-4.15,-4.25,.26),(5.15,-1.15,.26),(4.55,-3.85,.24),(5.35,2.4,.30)],13); return O+herbes3(13,lambda x,y:-.7<x<2.4 and y<-3)
def belier(p,a=0):
    """un bélier sous son toit de cuir, tête de bronze"""
    O=[boite('lg',-1.0,1.0,k*.42-.06,k*.42+.06,.30,.44,X.poutre,.02) for k in(-1,1)]+[o for x in(-.68,.68) for k in(-1,1) for o in roue((x,k*.58,.28),.28)]+[tube('pt',[(x,k*.42,.4),(x,0,1.32)],.050,X.poutre,res=2) for x in(-.85,0,.85) for k in(-1,1)]+[tube('ft',[(-1.0,0,1.34),(1.0,0,1.34)],.06,X.boisc2,res=2)]
    O+=[biseaute('pan',[(-1.02,k*.10,1.27),(1.02,k*.10,1.27),(1.02,k*.44,.66),(-1.02,k*.44,.66),(-1.02,k*.13,1.30),(1.02,k*.13,1.30),(1.02,k*.48,.68),(-1.02,k*.48,.68)],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],X.boisc2,.01) for k in(-1,1)]
    O+=rondin((-1.05,0,.66),(1.32,0,.66),.13)+[rond('tetb',(0,0,0),[(.15,0),(.17,.10),(.15,.24),(.08,.34),(.001,.36)],X.dore,14)]; O[-1].matrix_basis=M.Translation(V((1.28,0,.66)))@M.Rotation(G,4,'Y'); return ici(O,p,a)
def forge_():
    graine(114); O=sol3(5.75,14); w,d,h,f=2.9,3.7,2.35,1.40; xc,yc=-1.65,1.45; ya=yc-d/2; xb=xc+w/2; toit=lambda x:h+.03+f*(1-abs(x-xc)/(w/2))
    O+=corps(w,d,h,f,(xc,yc,0),0,.20,.20)+porte(xc,.14,.95,1.62,ya)+[boite('seuil',xc-.75,xc+.75,ya-.45,ya,0,.14,X.pave2,.03)]+coquille((xc,ya-.12,2.48),.36)+volute((xc+.30,ya-.12,2.46),.17,1)+volute((xc-.30,ya-.12,2.46),.17,-1)
    for s in(-1,1): O+=ici(fanion(.40,1.40),(xc+s*.98,ya-.03,1.95))
    for y in(.25,): O+=lucarne2((xc+w/2*.60,y,toit(xc+w/2*.60)),G,.62)
    # la forge ouverte : poteaux, toit de tuiles, foyer rougeoyant, haute cheminée
    x1,y0,y1=3.75,-.40,2.85; hh=2.45; O+=[boite('fmur',xb,x1,y1-.22,y1,0,hh+.2,X.mur,.03),boite('fsol',xb,x1+.05,y0-.05,y1,0,.10,X.pave2,.02)]+[boite('pot',x-.09,x+.09,y0-.09,y0+.09,.1,hh,X.poutre,.02) for x in(xb+.25,x1-.12)]+[boite('de',x-.17,x+.17,y0-.17,y0+.17,.05,.38,X.blanc,.03) for x in(xb+.25,x1-.12)]+[boite('sab',xb+.05,x1+.12,y0-.10,y0+.10,hh-.05,hh+.13,X.poutre,.02),boite('sabf',xb+.05,x1+.13,y0-.12,y0-.09,hh-.18,hh-.05,X.drap,0),boite('fm2',x1-.22,x1,1.35,y1,0,hh+.2,X.mur,.03)]
    ym=1.45; O+=pan_tuiles((xb-.05,y0-.18,hh+.10),(x1+.30,y0-.18,hh+.10),(x1+.30,ym,hh+.92),(xb-.05,ym,hh+.92))+pan_tuiles((x1+.30,y1+.25,hh+.22),(xb-.05,y1+.25,hh+.22),(xb-.05,ym,hh+.92),(x1+.30,ym,hh+.92))+faitiere((xb-.1,ym,hh+.98),(x1+.32,ym,hh+.98),.12)
    O+=foyer((1.60,.42,.10)); cx,cy=1.55,2.15; O+=[boite('chg',cx-.52,cx+.52,cy-.42,cy+.42,0,4.75,X.mur,.04),boite('chg2',cx-.62,cx+.62,cy-.52,cy+.52,3.75,3.87,X.blanc,.03),boite('chg3',cx-.62,cx+.62,cy-.52,cy+.52,4.70,4.86,X.blanc,.03),boite('chg4',cx-.545,cx+.545,cy-.445,cy+.445,4.34,4.52,X.drap,0),boite('chg5',cx-.34,cx+.34,cy-.26,cy+.26,4.84,4.88,X.noir,0)]+[boite('chp',cx+x-.07,cx+x+.07,cy+y-.07,cy+y+.07,4.84,5.15,X.poutre,.01) for x in(-.38,.38) for y in(-.28,.28)]+[prisme('chap',(cx,cy,5.13),.80,.08,.42,X.ardoise,4,.02,pi/4)]
    O+=ici(fanion(.42,1.25),(cx-.0,cy-.44,4.25))
    # devant le feu : enclume, trempe, épées, soufflet
    O+=enclume((1.15,-1.05,0),-.4)+enclume((2.55,-.95,0),.3)+cuve((1.95,-1.55,0))+ratelier_epees((3.35,-1.35,0),.1)+ici(auvent(1.8,1.0,1.10,1.55,7),(x1+.05,.35,0),G)+flanc(ratelier(1.4,(0,-.45,0),0,6),x1+.05,.35)
    O+=armure((.25,-1.35,0),.1)+armure((-.25,-1.65,0),.25)+tas_charbon((3.05,2.10,.10),.42)+tas_charbon((4.45,1.85,0),.46)+caisse((4.55,-.85,0),.42,.2)+tonneau((4.35,-1.45,0),.21,.54)+brouette_((2.75,-2.75,0),.5)+[boite('ling',2.0+.02*i,2.5+.02*i,.25+.13*j,.36+.13*j,.1+.07*i,.16+.07*i,X.fer,.008) for i in range(2) for j in range(3-i)]
    for x in(-2.95,-.35): O+=pilier((x,-2.95,0),.92,.38)
    O+=muret((-4.25,-2.95),(-3.15,-2.95),.5)+muret((-4.35,-2.90),(-4.35,-.6),.5)+cloture([(-.10,-2.95),(1.45,-3.35)],.52)+brasero((-2.95,-1.15,0),.75)+drapeau((-2.75,2.95,h+.3),2.3,1.10,.50,VENT)+etendard((-3.65,-2.05,0),.1)+etendard((3.95,-2.45,0),-.1)
    O+=dallage(lambda x,y:.95 if abs(x-xc+.12*sin(y*3))<.72 and y<ya-.4 else (.88 if -.4<x<4.2 and -2.3<y<-.6 else (.6 if 3.75<x<4.9 and -.6<y<2.4 else 0)),-3.0,5.0,-4.9,2.5,.42,X.pave)
    O+=bois([(-3.75,.85,2.4),(-3.95,2.05,2.9),(-3.1,3.65,3.3),(-1.3,3.95,3.4),(.2,3.75,3.0),(3.4,3.65,2.7),(4.4,3.0,2.2)])+jardin([(-3.65,-.25,.46,'blanc'),(-3.85,-3.55,.44,'bleu'),(-.05,-3.65,.46,'blanc'),(1.95,-3.85,.42,'bleu'),(4.75,-2.25,.44,'blanc'),(5.15,.55,.40,None),(-4.9,.45,.46,'bleu')])
    O+=rocaille([(-5.0,-1.6,.34),(-4.75,3.0,.36),(-2.3,-4.35,.22),(3.5,-3.65,.28),(5.25,-.65,.26),(5.05,2.75,.34),(.9,-4.15,.20)],14); return O+herbes3(14,lambda x,y:-2.5<x<-.8 and y<-3)
def foyer(p):
    """l'âtre : table de pierre, braises, hotte"""
    O=[boite('fo',-.75,.75,-.55,.75,0,.78,X.mur2,.04),boite('fo2',-.82,.82,-.62,.75,.74,.86,X.blanc,.025),boite('fon',-.42,.42,-.565,-.5,.12,.62,X.noir,0),boite('foe',-.36,.36,-.575,-.55,.14,.34,X.braise,0)]+spheres([(U(-.56,.56),U(-.46,.35),.90+U(0,.08)) for _ in range(60)],.10,X.braise)+spheres([(U(-.60,.60),U(-.48,.40),.88+U(0,.04)) for _ in range(26)],.07,X.noir)
    O+=[tube('fl',[(x,y,.95),(x+U(-.05,.05),y,1.22),(x+U(-.04,.04),y,1.55+U(-.1,.15))],lambda s:.13*(1-s)+.004,X.braise,res=3) for x,y in((-.34,-.15),(-.08,-.05),(.20,-.18),(.38,-.02),(-.18,-.32),(.06,-.34))]
    return ici(O+[prisme('hot',(0,.75,1.45),.95,.42,.95,X.mur,4,.03,pi/4)],p)
def cuve(p): return tonneau(p,.32,.50)+[cyl('eauc',(p[0],p[1],p[2]+.42),.27,.27,.02,X.eau,16)]
def ratelier_epees(p,a=0,l=1.25): return ici([boite('rm',x-.045,x+.045,0,.12,0,1.05,X.poutre,.012) for x in(-l/2,l/2)]+[boite('rb',-l/2,l/2,.02,.10,z,z+.08,X.poutre,.012) for z in(.30,.86)]+[o for i in range(4) for o in epee((-l/2+.18+i*(l-.36)/3,-.06,.12))]+bouclier_mur((0,-.10,.55),.22),p,a)
def epee(p,h=.95): x,y,z=p; return [boite('lam',x-.035,x+.035,y-.012,y+.012,z,z+h*.72,X.fer,.008),boite('gar',x-.12,x+.12,y-.028,y+.028,z+h*.72,z+h*.77,X.dore,.008),tube('poi',[(x,y,z+h*.77),(x,y,z+h*.94)],.024,X.poutre,res=2),*spheres([(x,y,z+h*.97)],.038,X.dore)]
def armure(p,a=0): return ici([tube('ap',[(0,0,0),(0,0,.70)],.045,X.poutre,res=2),boite('aq',-.20,.20,-.20,.20,0,.05,X.poutre,.01),rond('at',(0,0,.48),[(.15,0),(.14,.10),(.21,.34),(.19,.44),(.07,.50)],X.fer,16),rond('ac',(0,0,.62),[(.205,0),(.215,.05),(.205,.10)],X.drap,16),*spheres([(k*.23,0,.88) for k in(-1,1)],.095,X.fer),rond('ah',(0,0,1.0),[(.10,0),(.125,.08),(.115,.18),(.05,.25),(.001,.26)],X.fer,14),tube('cim',[(0,-.10,1.24),(0,0,1.32),(0,.14,1.18)],.036,X.drap,res=2)],p,a)
def tas_charbon(p,r=.4): return ici([roc((U(-r,r)*.75,U(-r,r)*.65,U(.02,.22)),(.13,.12,.11),1400+i,X.noir) for i in range(16)],p)
def brouette_(p,a=0):
    from chantier import brouette
    return brouette(p,a)
def temple():
    graine(115); O=sol3(5.75,15); w,d=2.95,2.35; yc=1.35; H=.90   # demi-côtés de la plate-forme, centre, hauteur du soubassement
    O+=[boite('deg%d'%i,-w-(2-i)*.26,w+(2-i)*.26,yc-d-(2-i)*.26,yc+d+(2-i)*.26,i*H/3,(i+1)*H/3,(X.mur2,X.pave2,X.blanc)[i],.03) for i in range(3)]
    # la cella, sa porte de bronze ; la colonnade tout autour
    cw,cd=1.95,1.45; hc=2.42; O+=[boite('cella',-cw,cw,yc-cd,yc+cd,H,H+hc,X.mur,.03)]+porte(0,H,1.15,2.05,yc-cd)+[boite('celf',-cw-.03,cw+.03,yc-cd-.03,yc+cd+.03,H+1.0,H+1.16,X.drap,0)]
    cx=[-w+.32+i*(2*w-.64)/5 for i in range(6)]; cy=[yc-d+.32+i*(2*d-.64)/4 for i in range(5)]
    for x in cx: O+=colonne((x,cy[0],H),hc,.185)+colonne((x,cy[-1],H),hc,.185)
    for y in cy[1:-1]: O+=colonne((cx[0],y,H),hc,.185)+colonne((cx[-1],y,H),hc,.185)
    z=H+hc; O+=[boite('arc',-w+.08,w-.08,yc-d+.08,yc+d-.08,z,z+.26,X.blanc,.02),boite('fri',-w+.10,w-.10,yc-d+.10,yc+d-.10,z+.26,z+.52,X.drap,0),boite('fil',-w+.05,w-.05,yc-d+.05,yc+d-.05,z+.24,z+.29,X.dore,.008),boite('cor',-w-.10,w+.10,yc-d-.10,yc+d+.10,z+.50,z+.66,X.blanc,.03)]
    O.append(amas('trig',[((x,yc-d+.09,z+.40),(.10,.03,.115),0) for x in [(-w+.32+i*(2*w-.64)/10) for i in range(11)]]+[((w-.09,y,z+.40),(.03,.10,.115),0) for y in [(yc-d+.32+i*(2*d-.64)/8) for i in range(9)]],X.claveau,.012))
    zf=z+.66; f=1.18; q=[panneau('fro',2*w,.02,.16,[],X.blanc,f)]; O+=ici(q,(0,yc-d+.12,zf-.02))+toit_pignon(-w,w,yc-d,yc+d,zf,f,.16,.12)
    O+=coquille((0,yc-d+.02,zf+.30),.56)+volute((.48,yc-d+.02,zf+.24),.30,1)+volute((-.48,yc-d+.02,zf+.24),.30,-1)+merlettes(13,4.6,(0,yc-d-.02,zf+.07))
    O+=trident3((0,yc-d-.02,zf+f+.10),1.15)+[o for s in(-1,1) for o in trident3((s*(w+.10),yc-d-.02,zf+.02),.62)]+[o for s in(-1,1) for o in trident3((s*(w+.10),yc+d,zf+.02),.55)]
    # la volée de marches, les vasques de feu bleu, les étendards
    ya=yc-d-.52; O+=ici(marches(2.7,5,H,.26),(0,ya+.52,0))
    for s in(-1,1): O+=pilier((s*1.95,ya-.95,0),1.05,.56,False)+vasque((s*1.95,ya-.95,1.13))
    # l'hydre de bronze dans son bassin
    O+=bassin_hydre((0,-3.62,0))
    # ailes de jardin : cascades, statues, haies
    O+=garde((-2.75,-2.35,0),0,1.35)+garde((2.75,-2.35,0),0,1.35)
    O+=muret((-4.35,-2.9),(-3.1,-3.75),.46)+muret((3.1,-3.75),(4.35,-2.9),.46)+muret((4.45,-2.7),(4.45,.6),.46)+muret((-4.45,-2.7),(-4.45,.3),.46)
    for x,y in((-3.0,-3.85),(3.0,-3.85),(4.45,-2.80),(-4.45,-2.80),(4.45,.75)): O+=pilier((x,y,0),1.0,.40)
    for x,y,t in((-2.15,-4.95,.1),(2.15,-4.95,-.1),(5.05,-1.05,G)): O+=etendard((x,y,0),t,1.7,.50)
    O+=dallage(lambda x,y:.97 if (abs(x)<2.9 and -4.3<y<ya-.3) or (abs(x)<1.5 and y<-4) else (.88 if 3.5<x<4.35 and -2.6<y<2.8 else (.85 if -4.35<x<-3.5 and -2.6<y<2.8 else 0)),-4.4,4.5,-5.3,2.9,.40,X.pave2)
    for s in(-1,1): O+=[o for y in(-1.75,-.95) for o in jardiniere(.75,(s*3.95,y,0),G,'blanc' if y<-1 else 'bleu')]
    O+=drapeau((w-.1,yc+d-.2,zf+.2),2.1,1.10,.50,VENT)+drapeau((-w+.1,yc+d-.2,zf+.2),2.1,1.10,.50,VENT)
    O+=bois([(-4.05,.85,2.4),(-4.15,2.0,2.9),(-3.9,3.25,3.3),(-2.2,4.45,3.6),(2.2,4.45,3.4),(3.95,3.55,2.5),(4.35,1.75,2.0),(4.35,2.65,2.2)])+jardin([(-3.65,-3.05,.46,'blanc'),(3.65,-3.05,.46,'bleu'),(-4.95,-1.6,.46,'bleu'),(-4.95,1.35,.46,'blanc'),(5.0,-2.2,.42,'blanc'),(-2.65,-4.55,.44,'bleu'),(2.65,-4.55,.44,'blanc'),(5.05,1.35,.42,None),(3.45,-.6,.30,'blanc')])
    O+=rocaille([(-5.15,-.3,.32),(-5.0,2.7,.36),(-3.75,-4.35,.26),(3.85,-4.25,.26),(5.35,.35,.24),(5.15,3.2,.34)],15); return O+herbes3(15,lambda x,y:abs(x)<1.6 and y<-3)
def vasque(p):
    fl=m_cristal('flammeb',(.03,.75,.80),1.9) if 'flammeb' not in bpy.data.materials else bpy.data.materials['flammeb']
    return ici([rond('va',(0,0,0),[(.16,0),(.10,.08),(.30,.22),(.36,.34),(.28,.34)],X.dore,20)]+[tube('fb',[(.12*cos(i*1.3),.12*sin(i*1.3),.28),(.09*cos(i*1.3+.6),.09*sin(i*1.3+.6),.50),(.02,0,.70+.09*(i%3))],lambda s:.10*(1-s)+.004,fl,res=3) for i in range(6)],p)
def bassin_hydre(p):
    """trois serpents de bronze qui sortent de l'eau et crachent un jet"""
    r=1.25; O=[rond('bas',(0,0,0),[(r*1.10,0),(r*1.10,.12),(r,.14),(r*.98,.38),(r*1.06,.42),(r*1.06,.52),(r*.88,.52),(r*.86,.25)],X.blanc,40),rond('eab',(0,0,.40),[(r*.90,0),(.001,.012)],X.eau,40),roc((0,.1,.42),(.50,.42,.28),1500,X.roche)]+[boite('bm',-.055+r*1.075*cos(tau*i/16)-.05,.055+r*1.075*cos(tau*i/16)-.05,r*1.075*sin(tau*i/16)-.05,r*1.075*sin(tau*i/16)+.05,.16,.34,X.mosa,.01) for i in range(16)]
    for a,h in((-2.62,1.75),(-.95,2.45),(.42,1.95)):
        u=V((cos(a),sin(a),0)); C=[(.02,-.05),(.10,0),(.46,.34),(.34,.68),(.44,.98),(.78,1.02),(1.0,.93)]; P=[]
        for n in range(1,len(C)-2):   # une courbe lisse par les points de passage
            for t in np.linspace(0,1,8,endpoint=False): c=[.5*((2*C[n][q])+(C[n+1][q]-C[n-1][q])*t+(2*C[n-1][q]-5*C[n][q]+4*C[n+1][q]-C[n+2][q])*t*t+(3*C[n][q]-C[n-1][q]-3*C[n+1][q]+C[n+2][q])*t**3) for q in(0,1)]; P.append(u*c[0]*.92+V((0,0,.44+h*c[1])))
        w=V((-u.y,u.x,0)); O.append(tube('hyd',P,lambda s:.185-.085*s,X.dore,res=5)); q=P[-1]; dd=(u+V((0,0,-.28))).normalized()
        O+=[tube('gue',[q-dd*.12,q+dd*.06,q+dd*.24,q+dd*.42],lambda s:(.115,.165,.125,.070)[min(3,int(s*3.01))],X.dore,res=4),tube('gub',[q-V((0,0,.08)),q+dd*.30-V((0,0,.17))],lambda s:.075-.03*s,X.dore,res=3)]
        O+=[tube('cre',[q+w*s_*.07+V((0,0,.08)),q-dd*.24+w*s_*.15+V((0,0,.36))],lambda s:.055*(1-s)+.008,X.cristal,res=2) for s_ in(-1,0,1)]+[tube('ep',[P[m]+V((0,0,.05)),P[m]-(P[min(m+1,len(P)-1)]-P[m-1]).cross(w).normalized()*-.20],lambda s:.060*(1-s)+.006,X.cristal,res=2) for m in range(5,len(P)-3,4)]
        O.append(tube('jeh',[q+dd*.44,q+u*.52+V((0,0,-.30)),V((u.x*1.04,u.y*1.04,.42))],.022,X.ecume,res=2)); O.append(rond('rem',(u.x*1.02,u.y*1.02,.414),[(.13,0),(.08,.01)],X.ecume,10))
    return ici(O,p)
P2=(12.2,10.6,5.2,6.7); P3=(17.0,14.6,7.2,9.3)
PLANS_ATLANTES={'maison':(maison,*P2),'moulin':(moulin,12.2,11.4,5.2,7.5),'camp-bucherons':(camp_bucherons,*P2),'camp-mineurs':(camp_mineurs,*P2),'ferme':(ferme,*P2),'tour-guet':(tour_guet,13.6,14.2,5.2,10.3),**{f'champ-{e}':(lambda e=e:ferme(e),*P2) for e in range(3)},
 'archerie':(archerie,*P3),'ecurie':(ecurie,*P3),'atelier-siege':(atelier_siege,*P3),'forge':(forge_,*P3),'temple':(temple,*P3)}
