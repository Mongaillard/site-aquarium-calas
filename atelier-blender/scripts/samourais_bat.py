# samourais_bat.py : les bâtiments des Samouraïs — le château, la chaumière, la pagode à la cloche, la forge ouverte (la suite dans samourais_bat2.py)
# D'après l'image de référence de l'auteur (samourais-consignes.md), aux mêmes cadres que les Sans-Repos : même emprise, même échelle, même angle.
from samourais_bat_outils import *
def fenetres(L_,z,h=.42,l=.42,y=0.,x0=0.):
    """des fenêtres à barreaux, contre le plan y"""
    return [o for x in L_ for o in ici(fentes(l,h),(x0+x,y,z))]
def quatre_faces(f,cx,cy,dx,dy):
    """la même garniture sur les quatre faces d'un corps : f(l, k) la dessine contre y=0, face vers -Y ; k : 0 façade, 1 droite, 2 arrière, 3 gauche"""
    return ici(f(2*dx,0),(cx,cy-dy,0))+ici(f(2*dy,1),(cx+dx,cy,0),G)+ici(f(2*dx,2),(cx,cy+dy,0),pi)+ici(f(2*dy,3),(cx-dx,cy,0),-G)
def porche():
    """le châtelet d'entrée : deux piles de pierre, la grande porte ferrée d'or, son toit au pignon ondulé"""
    O=socle_pente(-1.50,1.50,-.50,1.1,.80,.22,.40)+[boite('chaux',-1.22,1.22,-.34,1.0,.80,2.42,X.chaux,.02)]; O+=ici(porte_s(1.14,1.30),(0,-.36,.84)); B=[((s*.66,-.42,.84),(s*.66,-.42,2.32),.14,.13) for s in(-1,1)]+[((-.80,-.42,2.24),(.80,-.42,2.24),.13,.14)]; O+=madriers('jambage',B,X.boisf,.012)+[o for s in(-1,1) for o in ici(fentes(.26,.44),(s*.98,-.345,1.18))]
    O+=ferrure([(s*.66,-.50,z) for s in(-1,1) for z in(1.0,2.24)],.042)
    O+=toit_s(-1.52,1.52,-.76,1.05,2.42,.52,'croupe',dx=.60,rel=.15,st=style(chev=None,hafuh=.10),volutes=.60); O+=ici(toit_s(-.75,.0,-.72,.72,0,.40,'pignon',rel=.0,f=KARA,st=style(chev=None,rang=.22,pas=.16,hafub=X.boisf,hafuh=.10),pignon=lambda l,h:[],R=.3,debp=.10),(0,-.82,2.46),-G)+medaillon((0,-.75,2.62),.11)
    return O
def chateau():
    """le château blanc à cinq étages : socle de grosses pierres, terrasse et ses murs, toits sombres aux coins d'or, grands pignons, poissons d'or au faîte"""
    graine(1601); cy=.70; O=socle_pente(-2.98,2.98,cy-2.44,cy+2.44,1.52,.52,.50)
    ET=[(2.76,2.20,1.50,2.92,.42,.42),(2.40,1.86,3.26,4.52,.41,.40),(2.04,1.53,4.84,6.06,.40,.38),(1.68,1.20,6.36,7.52,.39,.37),(1.32,.90,7.81,8.90,.0,.0)]; st=style()
    for k,(dx,dy,z0,z1,deb,H) in enumerate(ET):
        O+=corps_s(-dx,dx,cy-dy,cy+dy,z0,z1)
        def garni(l,j,k=k,z0=z0,z1=z1):
            n=(4,5,4,3,3)[k] if j%2==0 else (3,4,3,2,2)[k]; X_=[l*((i+.5)/n-.5) for i in range(n)]; X_=[x for x in X_ if k!=0 or j!=0 or abs(x)>1.4]
            return fenetres(X_,z0+(.34 if k==0 else .24),.44 if k==0 else .38,(.40,.36,.34,.32,.30)[k])
        O+=quatre_faces(garni,0,cy,dx,dy)
        if deb: a,b=ET[k+1][:2]; O+=toit_s(-dx-deb,dx+deb,cy-dy-deb,cy+dy+deb,z1-.06,H,'etage',(-a,a,cy-b,cy+b),rel=.22-.015*k,st=st,volutes=.86-.05*k)
        else: O+=toit_s(-dx-.48,dx+.44,cy-dy-.44,cy+dy+.44,z1-.06,1.06,'irimoya',dx=.72,tg=.38,rel=.24,st=style(hafuh=.13),volutes=.70,poissons=.92,pignon=lambda l,h:ici(fentes(l*.26,.18),(0,0,.12)))
    gar=lambda n=1:(lambda l,h:ici(fentes(l*.20,h*.18),(0,0,h*.10))+medaillon((0,0,h*.44),h*.095))
    # les grands pignons triangulaires, posés sur les toits
    lu=lambda l,h,k,cote:ici(lucarne(l,h,l*.62,st,gar(),vol=.30+.10*l),((0,cy-ET[k][1]-ET[k][4]+.10,ET[k][3]-.02),(ET[k][0]+ET[k][4]-.10,cy,ET[k][3]-.02),(0,cy+ET[k][1]+ET[k][4]-.10,ET[k][3]-.02),(-ET[k][0]-ET[k][4]+.10,cy,ET[k][3]-.02))[cote],(0,G,pi,-G)[cote])
    O+=lu(3.60,1.56,0,0)+lu(2.75,1.32,2,0)+lu(2.5,1.24,0,1)+lu(2.0,1.04,1,1)+lu(1.6,.86,2,1)
    O+=au_dos(11,lambda:lu(2.8,1.32,0,2)+lu(2.1,1.08,2,2)+lu(2.3,1.16,0,3)+lu(1.9,1.0,1,3)+lu(1.5,.82,2,3))
    O+=ici(toit_s(-.62,.0,-.58,.58,0,.32,'pignon',rel=.0,f=KARA,st=style(chev=None,rang=.2,pas=.15,hafub=X.boisf,larg=.13,haut_=.09,hafuh=.09),R=.3,debp=.08),(0,cy-.90-.46,8.88),-G)
    # l'entrée
    yp=cy-2.44-.52-.38; O+=ici(porche(),(0,yp+.35,0))+ici(marches_s(1.60,6,.80,.27,k=2),(0,yp-.24,0))
    for s in(-1,1): O+=ici(pile_pierre((0,0,0),.36,.86,.44),(s*1.38,yp-.58,0))+lanterne_m((s*1.38,yp-.58,.92),.80,.30,5)
    # la terrasse et ses murs blancs coiffés de tuiles
    ya,yb,xt,ht=-1.10,cy+2.62,4.55,.98; O+=socle_pente(-xt,xt,ya,yb,ht,.30,.46)+[boite('terrasse',-xt+.1,xt-.1,ya+.1,yb-.1,ht-.1,ht+.035,X.mousse,0)]
    mu=lambda a,b:ici(muret_s(a,b,.10,.58,.12,fruit=.02),(0,0,ht)); e=.20
    for s in(-1,1): a_,b_=((-xt+e,ya+e),(-3.05,ya+e)) if s<0 else ((3.05,ya+e),(xt-e,ya+e)); O+=mu(a_,b_)
    O+=mu((xt-e,ya+e),(xt-e,yb-e))+au_dos(13,lambda:mu((-xt+e,yb-e),(-xt+e,ya+e))+mu((xt-e,yb-e),(1.1,yb-e))+mu((-1.1,yb-e),(-xt+e,yb-e))+ici(marches_s(1.5,5,ht,.22),(0,yb+.10,0),pi))
    O+=au_dos(12,lambda:rochers_s([(-3.4,4.0,.34),(3.2,4.15,.30),(-1.5,4.25,.24)],7)+lanterne_p((1.35,4.45,0),.95)+buisson_s((2.2,4.1,0),.5)+buisson_s((-2.4,4.15,0),.45,X.feuil2)+fougere((3.9,4.0,0),.5))
    O+=cerisier((-3.75,2.15,ht),3.5,1,1.0)+cerisier((3.72,2.45,ht),3.1,2,.90)+cerisier((-2.45,-3.15,0),1.75,3,1.0,1.1,nb=26)+arbuste((3.70,.25,ht),1.05,1)+arbuste((-3.70,-.10,ht),1.1,2)+buisson_s((3.65,-.55,ht),.36,X.feuil2)
    O+=nobori((-3.45,-2.45,0),3.5,.62,2.25,0,1,1)+nobori((3.15,-2.55,0),3.3,.62,2.15,.12,1,2)+nobori((5.25,.75,0),3.1,.58,2.0,G,1,3)+au_dos(14,lambda:nobori((-5.2,1.3,0),3.1,.58,2.0,-G,1,4)+nobori((2.6,4.35,0),3.1,.58,2.0,pi,1,5))
    O+=lanterne_p((-3.25,-3.45,0),1.15)+lanterne_p((2.30,-3.65,0),1.10)+rochers_s([(-4.35,-2.05,.46),(-3.95,-2.60,.30),(4.45,-1.95,.40),(4.95,-1.45,.26),(1.75,-3.05,.30),(-1.85,-3.85,.24),(2.95,-3.2,.26),(5.3,2.4,.34)],1)
    O+=buisson_s((-4.95,-1.65,0),.50)+buisson_s((-2.75,-2.60,0),.46)+buisson_s((2.45,-2.75,0),.46,X.feuil2)+buisson_s((4.0,-2.15,0),.44)+fougere((3.5,-3.0,0),.5)
    pave=lambda x,y:(1 if abs(x)<1.05+.12*sin(y*5) and y<yp-1.80 else 0)
    O+=pave_s(pave,-1.6,1.6,-5.25,yp-1.82,.40)
    return O+sol_s((5.55,5.15),1,.86,lambda x,y:abs(x)<1.2 and y<-3.5,60,[(-2.4,-3.6,1.2),(3.8,-2.9,.9),(.9,-4.15,.6),(5.1,1.8,.6),(-4.4,-2.6,.6)])
def interieur(l,p,h):
    """la pièce qu'on voit par la porte ouverte : nattes, table basse, théière, cloison claire (devant en y=0, vers le fond +Y)"""
    O=[boite('fondi',-l/2,l/2,p-.02,p,0,h,X.lueur_,0)]+[boite('coti',s*l/2-.012,s*l/2+.012,0,p,0,h,X.lueur_,0) for s in(-1,1)]+madriers('natte',[((-l/2+l*(i+.5)/3,0,.02),(-l/2+l*(i+.5)/3,p,.02),l/3-.02,.035) for i in range(3)],X.tatami,.004,.001)
    return O+ici(table_b((0,0,0),0,.62,.40,.24),(0,p*.42,.03))+[rond('theiere',(.06,p*.40,.30),[(.05,0),(.085,.03),(.085,.07),(.045,.10),(.012,.13)],X.bronze,12),rond('bol',(-.14,p*.44,.30),[(.025,0),(.045,.05),(.038,.05)],X.papier,10)]
def maison():
    """la chaumière : plancher sur pilotis, cloisons de papier, galerie, grand toit de chaume, un appentis sur le flanc"""
    graine(1602); x0,x1,y0,y1,zp,zt=-1.75,1.75,-.62,1.72,.36,2.12; O=[]
    O+=blocs('des',[((x,y,.07),(.13,.13,.09),U(-.2,.2)) for x in(-1.70,-.6,.6,1.70) for y in(-1.18,-.5,.6,1.62)],X.taillee,.35,.08)+madriers('pilotis',[((x,y,.10),(x,y,zp-.05),.11,.11) for x in(-1.70,-.6,.6,1.70) for y in(-1.18,-.5,.6,1.62)]+[((x0-.12,y,zp-.13),(x1+.12,y,zp-.13),.10,.12) for y in(-1.18,1.62)]+[((x,-1.25,zp-.13),(x,y1+.05,zp-.13),.10,.12) for x in(x0,x1)],X.boisf,.012)
    O+=plancher_s(x0-.14,x1+.14,-1.30,y0+.02,zp+.02,.07,.20)+[boite('sombrei',x0+.05,x1-.05,y0+.05,y1-.05,zp-.08,zp,X.boisf,0)]
    P=[(x,y) for x in(x0,x1) for y in(y0,y1)]+[(-.58,y0),(.58,y0),(-.58,y1),(.58,y1),(x0,.55),(x1,.55)]; O+=madriers('poteau',[((x,y,zp),(x,y,zt),.12,.12) for x,y in P]+[((x0-.18,y,zt),(x1+.18,y,zt),.13,.15) for y in(y0,y1)]+[((x,y0-.18,zt-.02),(x,y1+.18,zt-.02),.13,.15) for x in(x0,x1)],X.boiss,.012)
    H=zt-zp-.10; O+=[o for s in(-1,1) for k in(0,1) for o in ici(shoji(.54,H),(s*(.62+.27+.555*k-.0),y0-.005,zp+.03))]
    O+=ici(interieur(1.10,1.5,H),(0,y0+.04,zp+.01))+ici(lanterne_c((0,0,0),.72,.05,3.),(.12,y0+.42,zt-.12))
    O+=[o for k in(0,1) for o in ici(shoji(.54,H),(x1+.005,y0+.36+.56*k,zp+.03),G)]+ici(pans_bois(1.0,H,3,plein=X.chaux,traverses=(.02,.34,.98)),(x1+.0,1.14,zp+.03),G)
    O+=au_dos(21,lambda:[o for k in(-1,1) for o in ici(pans_bois(1.08,H,3,plein=X.chaux,traverses=(.02,.34,.98)),(k*1.165,y1,zp+.03),pi)]+ici(bardage(-.54,.54,0,H,0,.18,X.boisf,.05),(0,y1,zp+.03),pi)+ici(barreaux(.55,.40),(0,y1+.04,zp+.62),pi)+[o for k in(0,1) for o in ici(pans_bois(1.10,H,2,plein=X.chaux,traverses=(.02,.34,.98)),(x0,y0+.60+1.14*k,zp+.03),-G)]+tas_buches((-.95,y1+.42,0),pi,.55,4,.085)+ici(barreaux(.45,.36),(x0-.04,1.14,zp+.66),-G))
    O+=toit_chaume(x0-.55,x1+.55,y0-.52,y1+.52,zt-.04,1.72,.46,1.22,.38)
    # l'appentis du flanc : deux poteaux, un petit pan de chaume, un banc, une lanterne
    zq=1.62; xq=x1+.98; O+=madriers('poteau',[((xq,y,.12),(xq,y,zq),.10,.10) for y in(.42,1.60)]+[((xq,.30,zq),(xq,1.72,zq),.10,.11)],X.boiss,.012)+blocs('des',[((xq,y,.06),(.13,.13,.08),.1) for y in(.42,1.60)],X.taillee,.35,.08); O+=chaume(Pan((xq+.24,.12,0),(0,1,0),(-1,0,0),1.78,1.25,zq-.02,.42,0,0,1.25,1.25,0,DROIT,1.),.17,340,.34)
    O+=madriers('banc',[((x1+.30,.62,.40),(x1+.30,1.45,.40),.30,.06)]+[((x1+.30,y,0),(x1+.30,y,.38),.07,.22) for y in(.72,1.35)],X.boisb,.012)+ici(lanterne_c((0,0,0),.80,.03,3.),(xq-.02,.62,zq-.04))+tonnelet((x1+.33,1.32,.43),.13,.24,G)
    O+=madriers('marchem',[((-.42,-1.30-.20*i,.30-.11*i),(.42,-1.30-.20*i,.30-.11*i),.22,.055) for i in range(1,3)]+[((s*.44,-1.28,.30),(s*.44,-1.86,.0),.06,.16) for s in(-1,1)],X.boisb,.010)
    O+=tonneau_b((1.55,-1.0,zp+.02),.17,.38)+cerisier((-2.35,2.35,0),3.35,4,.95)+arbuste((-2.95,1.0,0),1.2,3)+nobori((2.55,-1.55,0),2.75,.52,1.65,.0,1,1)
    O+=bassin_s((-1.55,-2.10,0),.30,.5)+lanterne_p((-3.05,-1.55,0),1.0)+palissade([(-3.35,-.75),(-2.30,.07)],.52)+rochers_s([(-2.35,-2.30,.28),(-1.95,-2.62,.20),(1.55,-2.55,.26),(3.05,-.75,.30),(2.95,.2,.20),(-3.1,1.6,.30),(3.0,2.1,.28)],2)
    O+=au_dos(22,lambda:rochers_s([(.7,2.95,.22),(1.9,2.75,.18)],8)+buisson_s((1.3,2.75,0),.42)+fougere((-.2,2.9,0),.45)+tonneau_b((2.15,2.2,0),.18,.42))
    O+=pas_japonais([(.0,-2.18),(.42,-2.50,.8),(-.32,-2.62,1.05),(.12,-3.0,1.1),(.75,-2.95,.8),(-.75,-2.35,.7),(-.6,-3.05,.7)],.21)+buisson_s((-2.75,-2.05,0),.34)+fougere((2.2,-1.9,0),.45)+fougere((-1.1,-1.75,0),.34)
    return O+sol_s((3.65,3.50),2,.86,lambda x,y:abs(x)<.5 and y<-2.5,40,[(-1.3,-2.2,.9),(1.1,-2.4,.8),(2.6,-1.2,.5),(-2.6,.2,.6)])
def tour_guet(complet=True):
    """la pagode à la cloche : socle de pierre, fût de bois évasé, étage de papier, toit de tuiles, beffroi ouvert"""
    graine(1603); b=1.18; h0=.62; h1=2.62; t=.86; O=[]
    if complet: O+=socle_pente(-1.50,1.50,-1.50,1.50,h0,.24,.36)+ici(marches_s(.80,4,h0,.21),(0,-1.55,0))
    else: O+=socle_pente(-1.36,1.36,-1.36,1.36,h0,.10,.34)
    f=lambda z:b+(t-b)*((z-h0)/(h1-h0))**.8   # le galbe du fût
    def face(l,k):   # une face du fût : planches, traverses, contreventement ; elle penche vers le dedans
        Q=[]; n=9; zz=[h0+(h1-h0)*i/4 for i in range(5)]
        for i in range(n):
            u=(i+.5)/n*2-1; w=2/n
            for za,zb in zip(zz,zz[1:]): a,c=f(za),f(zb); Q.append(((u*(a-.05),b-a+.0,za),(u*(c-.05),b-c+.0,zb),w*(a+c)/2-.012,.05,(0,1,0)))
        T_=[((-f(z)+.02,b-f(z)-.05,z),(f(z)-.02,b-f(z)-.05,z),.10,.07,(0,1,0)) for z in(h0+.07,h0+.78,h0+1.46,h1-.06)]
        return madriers('bardage',Q,X.boisf,.008,.004,9)+madriers('traverse',T_,X.boiss,.010,.003)
    O+=quatre_faces(face,0,0,b,b); O+=madriers('cornier',[((sx*f(za),sy*f(za),za),(sx*f(zb),sy*f(zb),zb+.01),.17,.17) for sx in(-1,1) for sy in(-1,1) for za,zb in zip(*(lambda q:(q,q[1:]))([h0+(h1-h0)*i/4 for i in range(5)]))],X.boiss,.018)
    O+=[boite('coeurt',-.8,.8,-.8,.8,h0,h1,X.boisf,0)]
    if complet: O+=ici(porte_s(.62,1.10),(0,-b+.03,h0+.02))
    # le premier balcon, l'étage de papier, son toit
    e=1.36; O+=plancher_s(-e,e,-e,e,h1+.09,.08,.22)+madriers('ceinture',[((-e-.04,s*e,h1+.05),(e+.04,s*e,h1+.05),.09,.12) for s in(-1,1)]+[((s*e,-e,h1+.05),(s*e,e,h1+.05),.09,.12) for s in(-1,1)],X.boiss,.012)+garde_corps([(-e+.04,-e+.04,h1+.09),(e-.04,-e+.04,h1+.09),(e-.04,e-.04,h1+.09),(-e+.04,e-.04,h1+.09)],.36,ferme=True,pas=.60)
    for k in range(4): O+=ici(consoles([(x,-t+.02,h1-.06) for x in(-.62,0,.62)],(0,-1),1.15),(0,0,0),k*G)
    zt=h1+1.42; O+=[boite('corpse',-t+.03,t-.03,-t+.03,t-.03,h1+.09,zt,X.boisf,0)]+madriers('poteau',[((sx*t,sy*t,h1+.09),(sx*t,sy*t,zt),.13,.13) for sx in(-1,1) for sy in(-1,1)]+[((-t-.1,s*t,zt-.04),(t+.1,s*t,zt-.04),.11,.13) for s in(-1,1)]+[((s*t,-t-.1,zt-.04),(s*t,t+.1,zt-.04),.11,.13) for s in(-1,1)],X.boiss,.012)
    for k in range(4): O+=[o for s in(-1,1) for o in ici(shoji(t-.10,zt-h1-.20,.22,lum=False),(s*(t/2-.03)*cos(k*G)+(t+.005)*sin(k*G),s*(t/2-.03)*sin(k*G)-(t+.005)*cos(k*G),h1+.11),k*G)]
    d=t+.54; q=.62; st=style(pas=.17,rang=.26,larg=.15,haut_=.11,chevp=.22); O+=toit_s(-d,d,-d,d,zt+.02,.58,'etage',(-q,q,-q,q),rel=.22,st=st,volutes=.72)
    # le beffroi : balcon, quatre poteaux, la cloche de bronze
    z2=zt+.70; e2=.98; O+=plancher_s(-e2,e2,-e2,e2,z2+.08,.08,.20)+madriers('ceinture',[((-e2-.04,s*e2,z2+.04),(e2+.04,s*e2,z2+.04),.08,.11) for s in(-1,1)]+[((s*e2,-e2,z2+.04),(s*e2,e2,z2+.04),.08,.11) for s in(-1,1)],X.boiss,.012)+garde_corps([(-e2+.04,-e2+.04,z2+.08),(e2-.04,-e2+.04,z2+.08),(e2-.04,e2-.04,z2+.08),(-e2+.04,e2-.04,z2+.08)],.32,ferme=True,pas=.50)+[boite('corpse',-.62,.62,-.62,.62,zt+.2,z2,X.boisf,0)]
    for k in range(4): O+=ici(consoles([(x,-.60,z2-.05) for x in(-.42,.42)],(0,-1),.95),(0,0,0),k*G)
    w=.68; z3=z2+1.98; O+=madriers('poteau',[((sx*w,sy*w,z2+.08),(sx*w,sy*w,z3),.12,.12) for sx in(-1,1) for sy in(-1,1)]+[((-w-.12,s*w,z3-.05),(w+.12,s*w,z3-.05),.10,.13) for s in(-1,1)]+[((s*w,-w-.12,z3-.05),(s*w,w+.12,z3-.05),.10,.13) for s in(-1,1)]+[((-w,0,z3-.02),(w,0,z3-.02),.09,.11)]+[((sx*w,sy*w,z3-.40),(sx*(w-.30) if a else sx*w,sy*w if a else sy*(w-.30),z3-.10),.055,.055) for sx in(-1,1) for sy in(-1,1) for a in(0,1)],X.boiss,.012)
    bx,by=-.27,-.25; O+=ici([rond('cloche',(0,0,z2+.24),[(.385,0),(.430,.035),(.405,.10),(.350,.17),(.325,.45),(.300,.70),(.215,.84),(.085,.90),(.060,.98)],X.cloche_,28),tube('anse',[(0,0,z2+1.18),(0,0,z3)],.018,X.chanvre,res=2)]+[tube('cerclec',[(r_*cos(tau*i/20),r_*sin(tau*i/20),z2+.24+zz) for i in range(20)],.016,X.bronze,True,1) for r_,zz in((.352,.19),(.332,.42),(.306,.68))],(bx,by,0))+madriers('poutrec',[((-w,by,z3-.10),(w,by,z3-.10),.10,.12)],X.boiss,.012)
    d2=w+.52; O+=toit_s(-d2,d2,-d2,d2,z3+.0,.92,'pyramide',rel=.26,f=CREUX2,st=st,volutes=.72,boule=.78)
    # les étoffes : deux pans sur le fût, une longue bannière au bout d'une potence
    for k in(0,1,2,3): O+=ici(penche(oriflamme(.56,1.62,.09,True,k,3),(0,0,0),'X',-.10),((t+.20)*sin(k*G)+(.0 if k else .0),-(t+.20)*cos(k*G),h1-.12),k*G) if (k or not complet) else ici(penche(oriflamme(.44,1.55,.09,True,k,3),(0,0,0),'X',-.10),(-.72,-(t+.17),h1-.12))+ici(penche(oriflamme(.44,1.55,.09,True,9,3),(0,0,0),'X',-.10),(.72,-(t+.17),h1-.12))
    u=V((.788,.616,0)); q=V((w,w,z3-.34)); O+=madriers('potence',[(q,q+u*1.38,.05,.05)],X.boiss,.010,.002)+ferrure([q+u*1.40],.045)+ici(oriflamme(.50,1.85,.09,True,5,3,False,dos=True),tuple(q+u*1.06-Z*.09+V((-.616,.788,0))*.075),-TOUR)+[o for x in(-.18,0,.18) for o in ici([boite('attache',-.03,.03,-.035,.035,-.14,.05,X.or_s,.010)],tuple(q+u*(1.06+x)),-TOUR)]
    if not complet: return O
    O+=cerisier((-2.45,-.45,0),3.05,5,.92)+lanterne_p((-1.25,-2.45,0),1.05)+lanterne_p((2.25,-1.55,0),1.0)+rochers_s([(-2.75,-.95,.42),(-2.45,-1.45,.32),(-1.95,-1.95,.24),(.95,-2.55,.26),(2.55,-.65,.24),(-2.75,.35,.34),(1.55,-2.10,.18)],3,.7)+arbuste((2.35,.35,0),1.15,4)+buisson_s((-1.70,-1.95,0),.34)+buisson_s((1.65,-1.85,0),.34)+buisson_s((-2.05,-.05,0),.40,X.feuil2)
    O+=au_dos(31,lambda:rochers_s([(.9,2.35,.30),(1.45,2.1,.20),(-.8,2.55,.26)],9)+buisson_s((.1,2.3,0),.42)+buisson_s((2.0,1.65,0),.40)+fougere((-1.4,2.3,0),.45)+lanterne_p((1.9,2.35,0),.85))
    O+=pave_s(lambda x,y:1 if abs(x)<.62+.1*sin(y*6) else 0,-.9,.9,-3.15,-2.42,.32)
    return O+sol_s((3.10,3.05),3,.86,lambda x,y:abs(x)<.7 and y<-2.3,34,[(-1.9,-.9,.9),(-.5,-2.5,.7),(1.6,-2.3,.6),(-2.2,1.2,.7)])
def four_s(h=4.4):
    """le four : une voûte de pierres autour du feu, sa table, la cheminée coiffée (gueule vers -Y, milieu en 0)"""
    O=blocs('table',[((x,-.36,.24),(.30,.24,.25),0) for x in(-.60,0,.60)]+[((x,-.40,.53),(.31,.24,.06),0) for x in(-.60,0,.60)],X.taillee,.24,.06); r=.58; z0=.56; B=[]
    for i in range(11): a=pi*(i+.5)/11; B.append((((r+.13)*cos(a),-.10,z0+.12+(r+.13)*sin(a)),(.115 if i!=5 else .13,.17,.085),0,a))
    for c,d,_,a in B: q=blocs('voute',[((0,0,0),(d[0],d[1],r*pi/11*.62),0)],X.taillee,.24,.08); penche(q,(0,0,0),'Y',-(a)); O+=ici(q,c)
    O+=blocs('voute',[((s*(r+.13),-.10,z0+.02),(.125,.17,.10),0) for s in(-1,1)],X.taillee,.24,.06)
    O+=mur_perce(-.98,.98,.0,lambda x:1.72-.30*max(0,abs(x)-.45),[(0,z0,[(-r-.14,0),(-r-.14,.12),(-r*.80,.45),(0,r+.26),(r*.80,.45),(r+.14,.12),(r+.14,0)])],.10,.17,.42,.27,X.pierre,.0)
    O+=ici(mur_pierre((-.98,.12),(-.98,-.98),1.40,.15,.42,.27,mat=X.pierre),(0,0,0)) if False else []
    O+=socle_pente(-.42,.42,.06,.82,h,.50,.32,dessus=False,creux_=3.2)+[boite('fondf',-r-.05,r+.05,.10,.30,z0,z0+.75,X.braise,0),boite('sole',-r-.05,r+.05,-.30,.20,z0-.02,z0+.03,X.houille,0)]+[boite('fondf',-r-.02,r+.02,-.02,.0,z0,z0+.30,X.braise,.02)]+braises((0,-.12,z0+.08),.46,34,.075)+flammes((-.18,-.16,z0+.08),.28,.78,13)+flammes((.20,-.14,z0+.08),.28,.70,13)+flammes((.0,-.26,z0+.08),.24,.62,12)+feu_lueur((0,-.50,z0+.40),30,.18,(1.,.33,.055))
    O+=blocs('coiffe',[((0,.44,h+.05),(.48,.44,.06),0)],X.taillee,.4,.04)+[boite('fumee',-.30,.30,.16,.72,h+.08,h+.26,X.noir,0)]+blocs('coiffe',[((sx*.34,.44+sy*.30,h+.17),(.06,.06,.10),0) for sx in(-1,1) for sy in(-1,1)],X.taillee,.4,.04)+[biseaute('coiffe',[(x*l,.44+y*l*.92,z) for l,z in((.50,h+.26),(.50,h+.31),(.10,h+.50)) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))],[(4*k+j,4*k+(j+1)%4,4*k+4+(j+1)%4,4*k+4+j) for k in range(2) for j in range(4)]+[(3,2,1,0),(8,9,10,11)],X.tuile,.014)]
    return O
def enclume_s(p,a=0.):
    """l'enclume sur son billot, un sabre rougi dessus"""
    O=[tube('billot',[(0,0,0),(0,0,.40)],.27,X.tronc,res=5),rond('bout_b',(0,0,.40),[(.262,0),(.001,.012)],X.bout,22),rond('cercb',(0,0,.08),[(.275,0),(.292,.01),(.292,.05),(.275,.06)],X.fer,24)]
    O+=[biseaute('enclume',[(x*l,y*w,z) for l,w,z in((.17,.11,.41),(.17,.11,.47),(.13,.080,.51),(.13,.080,.57),(.30,.10,.64),(.30,.10,.72)) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))],[(4*k+j,4*k+(j+1)%4,4*k+4+(j+1)%4,4*k+4+j) for k in range(5) for j in range(4)]+[(3,2,1,0),(20,21,22,23)],X.ferclair,.012),rond('corne',(0,0,0),[(.085,0),(.07,.09),(.035,.19),(.004,.25)],X.ferclair,12)]; O[-1].matrix_basis=M.Translation((.29,0,.67))@M.Rotation(G,4,'Y')
    O+=ici(lame_s(.72,rouge=True),(-.26,.02,.735),.25)+madriers('manche',[((.05,-.05,.735),(.34,-.22,.75),.03,.03)],X.boisb,.006,.001)+[boite('masse',.0,.12,-.10,.0,.72,.80,X.fer,.012)]; return ici(O,p,a)
def lame_s(l=.86,rouge=False,garde=True):
    """un sabre couché le long de X, à peine courbe : lame, garde d'or, poignée tressée (z=0 : son dessous)"""
    n=10; f=lambda t:.06*l*(1-(2*t-1)**2)*.8; vs=[];fs=[]
    for i in range(n+1): t=i/n; w=.030*(1 if t<.88 else (1-t)/.12+.05); x=l*.28+l*.72*t; vs+=[(x,f(t)-w,.006),(x,f(t)+w*.6,.016),(x,f(t)+w*.6,.002),(x,f(t)-w,.002)]
    fs=[(4*i+j,4*i+(j+1)%4,4*i+4+(j+1)%4,4*i+4+j) for i in range(n) for j in range(4)]; O=[objet('lame',vs,fs,X.braise if rouge else X.ferclair,False)]
    if garde: O+=[tube('poignee',[(0,-.012,.012),(l*.14,-.004,.012),(l*.27,.0,.012)],.020,X.laquen,res=2),cyl('garde',(0,0,0),.05,.05,.014,X.or_s,14),tube('virole',[(-.01,-.012,.012),(.015,-.012,.012)],.024,X.or_s,res=2)]; O[-2].matrix_basis=M.Translation((l*.275,0,.012))@M.Rotation(G,4,'Y')
    return O
def ratelier_s(l=1.2,n=4,h=1.45):
    """le râtelier : des sabres couchés sur deux montants (contre y=0)"""
    O=madriers('montant',[((s*l*.32,-.05,0),(s*l*.32,-.05,h),.08,.07) for s in(-1,1)]+[((-l*.42,-.05,h*.97),(l*.42,-.05,h*.97),.07,.07),((-l*.40,-.08,.10),(l*.40,-.08,.10),.07,.12)],X.boisf,.010)
    for i in range(n): z=h*(.34+.56*i/max(1,n-1)); O+=madriers('taquet',[((s*l*.32,-.06,z),(s*l*.32,-.20,z+.03),.05,.045) for s in(-1,1)],X.boiss,.008,.002)+ici(penche(lame_s(l*.92),(0,0,0),'X',G*.8),(-l*.46,-.14,z+.045))
    return O
def meule_s(p,a=0.):
    """la meule de grès sur son bâti, sa manivelle"""
    O=madriers('bati',[((x,s*.16,0),(x*.55,s*.16,.52),.07,.06) for x in(-.34,.34) for s in(-1,1)]+[((-.34,s*.16,.50),(.34,s*.16,.50),.07,.07) for s in(-1,1)]+[((-.26,s*.16,.16),(.26,s*.16,.16),.05,.05) for s in(-1,1)],X.boiss,.010)+penche([rond('meule_g',(0,0,-.055),[(.0,0),(.275,.0),(.29,.02),(.29,.09),(.275,.11),(.0,.11)],X.taillee,30)],(0,0,.60),'X',G)+[tube('axe',[(0,-.24,.60),(0,.24,.60)],.022,X.fer,res=2),tube('maniv',[(0,-.24,.60),(.0,-.24,.44),(.0,-.36,.44)],.018,X.fer,res=2)]
    return ici(O,p,a)
def forge_():
    """la halle ouverte, le pignon vers nous : le rideau bleu, le feu, les sabres ; l'enclume et la meule devant, au jour"""
    x0,x1,y0,y1,zt=-1.95,1.95,-.35,2.15,2.55; ym=.95; O=[]; P=[(x,y) for x in(x0,x1) for y in(y0,ym,y1)]
    O+=blocs('des',[((x,y,.11),(.19,.19,.13),0) for x,y in P],X.taillee,.24,.05)+madriers('poteau',[((x,y,.22),(x,y,zt),.19,.19) for x,y in P]+[((0,y1,.2),(0,y1,zt+.9),.17,.17)],X.boiss,.018)
    O+=madriers('sabliere',[((x,y0-.50,zt),(x,y1+.42,zt),.17,.20) for x in(x0,x1)]+[((x0-.30,y,zt-.03),(x1+.30,y,zt-.03),.17,.20) for y in(y0,ym,y1)]+[((0,y,zt+.06),(0,y,zt+1.00),.15,.15) for y in(y0,ym)]+[((0,y0-.45,zt+1.04),(0,y1+.4,zt+1.04),.14,.15)]+[((s*.98,y,zt+.06),(s*.98,y,zt+.42),.11,.11) for s in(-1,1) for y in(y0,ym)]+[((-1.10,y,zt+.44),(1.10,y,zt+.44),.11,.12) for y in(y0,ym)],X.boiss,.016)
    O+=madriers('gousset',[((x,y+sy*.05,zt-.55),(x,y+sy*.46,zt-.10),.09,.09) for x in(x0,x1) for y,sy in((y0,1),(ym,-1),(ym,1),(y1,-1))]+[((x-math.copysign(.05,x),y,zt-.50),(x-math.copysign(.48,x),y,zt+.0),.09,.09) for x in(x0,x1) for y in(y0,)],X.boiss,.012)
    st=style(pas=.23,rang=.34,rive=X.boisf,bout=X.boisb,coin=X.tuile,hafu=X.boiss,hafub=X.boiss,larg=.20,haut_=.13,chevp=.34,disque=X.tuile); O+=ici(toit_s(y0-.60,y1+.48,x0-.66,x1+.66,zt-.06,1.34,'pignon',rel=.07,f=lambda t:.86*t+.14*t*t,st=st,R=1.0),(0,0,0),G)
    O+=bardage(x0,x1,.12,zt,y1-.02,.22,X.boisf,.05)+ici(bardage(-.55,.55,.12,zt-.1,0,.22,X.boisf,.05),(x0,1.55,0),-G)+[boite('interne',x0+.03,x1-.03,y1-.09,y1-.05,.1,zt,X.boisf,0)]
    O+=ici(four_s(4.55),(-.46,.26,0))+ici(ratelier_s(1.15,4,1.55),(1.22,.75,0))+ici(lanterne_c((0,0,0),1.0,.06,5.),(x0+.34,y0-.02,zt+.02))
    O+=ici(rideau(2.60,.42,6,False),(-.45,y0-.10,zt-.11))+ici(fleur_or(.20,.022),(-.45,y0-.215,zt-.33))
    O+=ici(rideau(1.10,.52,3),(x1+.10,.30,zt-.14),G)+ici(oriflamme(.56,1.45,.1),(x1+.10,1.55,zt-.14),G)+au_dos(42,lambda:ici(rideau(1.10,.52,3),(x0-.10,.30,zt-.14),-G)+ici(oriflamme(.62,1.35,.1),(-.95,y1+.08,zt-.08),pi)+ici(oriflamme(.62,1.35,.1),(.35,y1+.08,zt-.08),pi))
    O+=ici(enclume_s((0,0,0),.45),(.95,-1.25,0),0,1.18)+meule_s((-1.55,-1.05,0),.35)+table_b((1.00,-.32,0),.06,1.05,.46,.52)+ici(lame_s(.80),(.57,-.39,.56),.14)+ici(lame_s(.62),(.69,-.23,.56),-.06)+baquet((1.75,-.95,0),.29,.44)+panier((1.62,.12,0),.24,.30)
    return O
def forge():
    graine(1604); O=ici(forge_(),(.45,.35,0),-.10)
    O+=cerisier((-2.75,2.15,0),3.55,6,1.0)+nobori((-2.55,-.45,0),2.7,.52,1.6,.1,-1,1)+nobori((3.75,-1.15,0),2.7,.52,1.6,0,1,2)+lanterne_p((-3.15,.35,0),1.05)
    O+=ruisseau([(-4.35,-1.45),(-3.35,-2.25),(-2.45,-2.95),(-1.45,-3.75),(-.85,-4.45)],1.05,1)+ici(pont_rouge(2.5,.82,.42),(-2.35,-3.02,.02),pi/2-.62+.05)
    O+=lanterne_p((.45,-3.45,0),1.0)+rochers_s([(-3.65,-1.05,.42),(-3.05,-1.55,.22),(-3.45,-3.35,.32),(-1.25,-2.95,.22),(.05,-3.85,.28),(1.45,-3.25,.26),(4.1,.35,.34),(3.95,1.45,.24),(-3.9,.95,.36)],4,.8)
    O+=tonneau_b((3.05,.05,0),.26,.60)+tonneau_b((3.12,.68,0),.22,.50)+buisson_s((3.75,2.35,0),.50)+buisson_s((-3.95,1.75,0),.45,X.feuil2)+fougere((.95,-3.75,0),.48)+fougere((-1.65,-4.15,0),.42)+buisson_s((3.55,-2.05,0),.38)
    O+=au_dos(43,lambda:tas_buches((1.1,3.05,0),pi,.62,5,.10)+rochers_s([(-1.1,3.35,.28),(2.9,3.1,.30)],10)+tonneau_b((.05,2.95,0),.24,.55)+buisson_s((-1.7,3.3,0),.45))
    def pav(x,y): q=max(abs(x-.45)-2.30,abs(y+.1)-2.45); return 1 if q<0 else .75 if q<.35 and y<-1.5 else .9 if abs(x-1.6-.25*y)<.5 and y<-2.4 else 0
    O+=pave_s(pav,-2.4,3.3,-4.3,2.75,.44)
    return O+sol_s((4.45,4.35),4,.86,lambda x,y:False,46,[(-2.6,-.9,1.0),(-.6,-2.8,.9),(2.2,-3.0,.7),(-2.9,1.6,.8)])
P2,P3=(12.2,12.6,5.4,8.7),(17.0,15.4,7.2,9.8)
PLANS_SAM={'centre-ville':(avec(chateau),17.4,17.0,8.2,10.9),'maison':(avec(maison),*P2),'tour-guet':(avec(tour_guet),13.6,14.8,5.4,11.0),'forge':(avec(forge),*P3)}
