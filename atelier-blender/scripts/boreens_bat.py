# boreens_bat.py : les bâtiments des Boréens (les Nordiques) : Grande Halle, maison longue, tour de guet, forge. Les outils sont dans boreens_outils.py
from boreens_outils import *
from boreens_outils import _ruban,_bloc
from atlantes import tas_charbon
def solb(r,g=0,bord_=.80): return sol_boreal(r,r,g,.45,bord_)
def neigeux(r,g=0,nu=lambda x,y:0.):
    """ce que le sol garde de neige : pleine près du bâtiment, déchirée au bord de l'emprise"""
    R=autour(r,r,.45,g)
    def f(x,y): d=math.hypot(x,y)/R(math.atan2(y,x)); return min(1,max(0,(1.0-d)/.24))*(1-nu(x,y))
    return f
# ======== la Grande Halle
def grande_halle():
    """façade vers -Y, faîte le long de Y"""
    O=[]; H=.92; zp=5.0; h=3.55; yf=-2.70; z2,h2=zp-.45,h-.70
    # le soubassement de pierre et les planchers
    for a,b in(((-4.25,-3.02),(-1.62,-3.02)),((1.62,-3.02),(4.25,-3.02)),((4.25,-3.02),(4.25,4.55)),((4.25,4.55),(-4.25,4.55)),((-4.25,4.55),(-4.25,-3.02))): O+=mur_pierre(a,b,H-.03,.24,.56,.33)
    O+=madriers('plancher',[((-4.2,-2.95+.24*i,H-.03),(4.2,-2.95+.24*i,H-.03),.23,.07) for i in range(31)],X.planche,.01)+blocs('terrasse',[((x,y,H-.10),(.36,.24,.13),0) for x in(-1.26,-.42,.42,1.26) for y in(-3.10,-2.72)],X.dalle,.3,.08)
    # la nef : murs, pignon, porte
    O+=pignon_b(-2.12,2.12,zp,h,yf,(0,1.0,H+2.82),.22,X.sombre_,H)+[boite('nuit',-2.0,2.0,yf+.12,yf+.20,H,zp,X.creux,0)]+ici(porte_b(1.96,2.80),(0,yf-.02,H))
    for s in(-1,1): O+=ici(bardage(-1.85 if s<0 else -1.85,1.85,H,zp,0,.24,X.sombre_),(s*2.12,-.85,0),s*G)+ici(bardage(-1.75,1.75,H,z2,0,.24,X.sombre_),(s*1.90,2.75,0),s*G)
    O+=dos(pignon_b(-1.90,1.90,z2,h2,0,None,.24,X.sombre_,H),0,4.42)
    # la charpente de façade : poteaux sculptés, traverses liées de corde, poinçon
    for x in(-2.08,2.08): O+=poteau_sculpte((x,yf-.26,H),3.18,.36,((0,-1,0),(1,0,0),(-1,0,0)))
    for x in(-1.24,1.24): O+=poteau_sculpte((x,yf-.24,H),3.06,.46,((0,-1,0),(1,0,0),(-1,0,0)),brins_=3,pas=.68)
    O+=madriers('traverse',[((-2.42,yf-.26,H+3.22),(2.42,yf-.26,H+3.22),.30,.30),((-1.62,yf-.24,H+4.42),(1.62,yf-.24,H+4.60),.24,.24),((-.92,yf-.26,H+6.08),(.92,yf-.26,H+6.08),.24,.26)],X.brun,.03)
    for x in(-.92,.92): O+=poteau_sculpte((x,yf-.20,H+3.36),1.60,.26,((0,-1,0),(1,0,0)),.10,.24,False,2,.42)
    for x,z,r in((-1.92,3.22,.24),(1.92,3.22,.24),(-.92,3.22,.24),(.92,3.22,.24),(-1.30,4.60,.20),(1.30,4.60,.20)): O+=liens((x,yf-.26,H+z),r,4,(1,0,0))
    O+=madriers('jambe',[((s*2.02,yf-.20,H+2.62),(s*1.50,yf-.20,H+3.12),.17,.15,(0,1,0)) for s in(-1,1)]+[((s*1.45,yf-.18,H+3.4),(s*1.00,yf-.18,H+4.5),.15,.12,(0,1,0)) for s in(-1,1)]+[((s*.75,yf-.16,H+4.72),(s*.30,yf-.16,H+5.96),.14,.10,(0,1,0)) for s in(-1,1)],X.brun,.02)
    # les toits : la nef, puis sa seconde travée, plus basse
    O+=toit_b(-2.12,2.12,yf,.95,zp,h,.52,.62,'bardeau',(.26,.26),3,.46,True,False,sens=3); k=h/2.12
    O+=toit_b(-1.90,1.90,1.05,4.40,z2,h2,.50,.35,'bardeau',(.28,.28),13,.40,False,False)
    O+=dragon((0,yf-.62,zp+h+.02),1.55,0)+dragon((0,.97+.55,zp+h+.10),.72,pi,medaillon=False)+dragon((0,4.80,z2+h2+.05),1.0,pi,medaillon=False)
    # la grande bannière
    O+=ici(banniere_b(1.42,3.3),(0,yf-.40,H+5.98))+[o for s in(-1,1) for o in ici(bande_b(.60,2.62),(s*1.66,yf-.40,H+3.02))]
    # les bas-côtés : poteaux sur dés de pierre, mur en retrait, fenêtres et boucliers
    for s in(-1,1):
        X0,X1=2.10,4.34; z0,z1=3.80,2.86; y0,y1=-1.75,4.55; q=((X1,y0,z1),(X1,y1,z1),(X0,y1,z0),(X0,y0,z0)); q=q if s>0 else tuple((-x,y,z) for x,y,z in(q[1],q[0],q[3],q[2]))
        O+=pan_b(*q,'bardeau',.34,20+7*s)+chevrons((s*X1,y0+.2,z1),(s*X1,y1-.15,z1),(-s*(X1-X0),0,z0-z1),11,.5,.085)+madriers('sabliere',[((s*4.02,-1.8,2.90),(s*4.02,4.45,2.90),.17,.17),((s*2.22,-1.7,3.88),(s*2.22,4.5,3.88),.12,.14)],X.brun,.02)+neige_fil([(s*2.22,-1.7,3.95),(s*2.22,4.5,3.95)],.09,.06,.55,s*4+1)
        O+=ici(bardage(-3.15,3.15,H,3.0,0,.22,X.planche),(s*3.66,1.35,0),s*G); Y=[-1.62,-.45,.72,1.89,3.06,4.23]
        for y in Y: O+=pile_pierre((s*4.02,y,H-.05),.40,.46,.32,.24,False)+madriers('poteau',[((s*4.02,y,H+.36),(s*4.02,y,2.84),.23,.23)],X.brun,.03)+madriers('moulure',[((s*4.02,y,2.56),(s*4.02,y,2.68),.32,.32)],X.sculpte,.02)+madriers('jambe',[((s*4.02,y+t*.08,2.38),(s*4.02,y+t*.42,2.82),.10,.10) for t in(-1,1)],X.brun,.012)
        O+=madriers('lisse',[((s*4.02,a+.12,H+.42),(s*4.02,b-.12,H+.42),.09,.11) for a,b in zip(Y,Y[1:])],X.brun,.015)
        O+=madriers('lisse',[((s*4.02,a+.10,1.98),(s*4.02,b-.10,1.98),.09,.10) for i,(a,b) in enumerate(zip(Y,Y[1:])) if i not in(0,3)],X.brun,.012)   # la barre où pendent les boucliers
        for i,(a,b) in enumerate(zip(Y,Y[1:])): O+=ici(fenetre_b(.42,.78) if i in(0,3) else bouclier_b((0,-.36,.52),.44,g=i),(s*3.70,(a+b)/2,1.42 if i in(0,3) else 1.32),s*G)
        for y in(1.89,3.06): O+=ici(bande_b(.50,1.42),(s*4.07,y,2.56),s*G)
        # le petit pignon d'angle, sa tête, sa bannière
        c=3.34; O+=toit_b(c-.86,c+.86,-2.72,-1.55,2.96,1.22,.34,.42,'bardeau',(.34,.34),40+s,.33,True,False,sens=2) if s>0 else ici(toit_b(-.86,.86,-2.72,-1.55,2.96,1.22,.34,.42,'bardeau',(.34,.34),40+s,.33,True,False,sens=2),(-c,0,0))
        O+=dragon((s*c,-3.12,4.22),.70,0,True,0.,False)+ici(pignon_b(-.86,.86,2.96,1.22,0,None,.18,X.planche,H),(s*c,-2.62,0))
        for x in(c-.80,c+.80): O+=pile_pierre((s*x,-2.92,H-.05),.42,.50,.34,.25,False)+madriers('poteau',[((s*x,-2.92,H+.40),(s*x,-2.92,2.96),.25,.25)],X.brun,.03)+madriers('moulure',[((s*x,-2.92,2.62),(s*x,-2.92,2.76),.35,.35)],X.sculpte,.02)
        O+=madriers('traverse',[((s*(c-.84),-2.92,2.86),(s*(c+.84),-2.92,2.86),.19,.19),((s*(c-.7),-2.92,H+.40),(s*(c+.7),-2.92,H+.40),.10,.12)],X.brun,.02)+ici(banniere_b(.86,1.66,True),(s*c,-2.965,2.74))+ici(fenetre_b(.36,.60),(s*c,-2.66,1.45))
    # l'escalier, les vasques
    n=4; B=[]; B2=[]; r=hasard()
    for i in range(n):
        z=H*(1-(i+1)/(n+.45)); y=-3.36-.42*i; x=-1.42-.05*i
        while x<1.42+.05*i-.1: w=min(1.42+.05*i-x,float(r.uniform(.45,.85))); B.append(((x+w/2,y-.06,z/2-.02),(w/2-.004,.27,z/2+.02),0)); B2.append(((x+w/2,y-.075,z-.045),(w/2-.004,.31,.060),0)); x+=w
    O+=blocs('contremarches',B,X.joint,.10,.03,3,.004)+blocs('marches',B2,X.dalle,.30,.06,4,.005)
    for s in(-1,1): O+=blocs('joue',[((s*1.66,-3.28-.36*i,.46-.080*i),(.17,.19,.48-.080*i),0) for i in range(5)],X.moellon,.3,.10)+pile_pierre((s*2.12,-4.05,0),.84,1.22,.70,.36)+vasque((s*2.12,-4.05,1.30),1.18,44)
    return O
def centre_ville(a=0.):
    """la Grande Halle : nef de bardeaux à deux étages, bas-côtés, têtes de proue, vasques de feu"""
    graine(611); O=ici(grande_halle(),(-.35,.35,0),a); r=6.5; R=M.Rotation(-a,3,'Z'); loc=lambda x,y:R@V((x+.35,y-.35,0))
    def nu(x,y): q=loc(x,y); return .92 if abs(q.x)<1.5 and q.y<-2.6 else 0
    P=[(-4.75,-2.2,.44),(-4.85,-1.0,.30),(-4.8,.9,.40),(-4.75,2.3,.28),(-4.8,3.7,.42),(-3.6,-3.65,.40),(-2.95,-3.6,.26),(3.1,-3.65,.36),(3.85,-3.55,.44),(4.8,-1.6,.36),(4.85,.4,.42),(4.8,1.5,.26),(4.75,3.4,.40),(-1.5,5.1,.34),(1.8,5.1,.40)]
    O+=ici(mat_b((-4.75,-3.35,0),5.0,1.55,.68,a)+mat_b((4.75,4.85,0),6.6,1.55,.68,a),(-.35,.35,0),a)
    O+=solb(r,61)+ici(rochers(P,1)+dalles_(lambda x,y:.95 if abs(x)<1.75+.2*sin(y*3) and y<-4.75 else 0,-2.3,2.3,-6.0,-4.75,.58),(-.35,.35,0),a)+ici(touffes([(-5.0,-1.6),(-4.9,.2),(-5.0,3.0),(-3.3,-4.1),(3.5,-4.1),(2.7,-3.8),(5.05,-.6),(5.1,2.4),(-2.6,-4.9),(2.9,-4.9)]),(-.35,.35,0),a)
    return O+neige_ciel(O,-7,7,-7,7,.55,.10,5,.06,neigeux(r,61,nu),lambda x,y:nu(x,y)*.8)+verdure(bord(5.9,5.9,60,.9,1.05,lambda x,y:nu(x,y)>0,21),.10,.22)+ici(fonds_bas_cotes(),(-.35,.35,0),a)
def fonds_bas_cotes():
    """le bout des bas-côtés, à l'arrière : on ne le voit que dans la vue à 360° (posé en dernier, le reste de l'image n'en bouge pas)"""
    return madriers('bardage',[((s*x,4.36,.88),(s*x,4.36,3.76-.42*(x-2.10)),.212,.05,(0,1,0)) for s in(-1,1) for x in np.arange(1.98,3.70,.22)],X.planche,.012)+madriers('lisse',[((s*1.92,4.42,1.02),(s*3.76,4.42,1.02),.14,.12) for s in(-1,1)],X.brun,.02)
# ======== la maison longue
def maison_longue():
    """faîte le long de Y, pignon et porte vers -Y, long mur vers +X"""
    O=[]; w=1.42; y0,y1=-3.15,3.15; zp=2.62; h=1.78; f=y0
    for s in(-1,1): O+=ici(mur_pierre((-3.1,0),(3.1,0),.74,.20,.44,.27)+bardage(-3.1,3.1,.70,zp,.05,.24,X.planche)+madriers('lisse',[((-3.15,-.10,.80),(3.15,-.10,.80),.12,.13),((-3.3,-.12,zp-.02),(3.3,-.12,zp-.02),.15,.17)],X.brun,.02),(s*w,0,0),s*G)
    O+=pignon_b(-w,w,zp,h,f,(0,.76,2.42),.19,X.sombre_)+dos(pignon_b(-w,w,zp,h,0,None,.20,X.sombre_),0,y1)+[boite('nuit',-1.2,1.2,f+.10,f+.18,0,2.9,X.creux,0)]
    O+=ici(porte_b(1.38,2.34,.08,False),(0,f+.02,.04))+madriers('jambage',[((k*.79,f-.10,0),(k*.79,f-.10,2.38),.20,.20) for k in(-1,1)],X.brun,.025)
    # poteaux d'angle sur leurs dés de moellons, traverses, panneau sculpté
    for x in(-w,w): O+=pile_pierre((x,f-.10,0),.66,.86,.46,.30,False)+troncs_('poteau',[((x,f-.10,.80),(x,f-.10,zp+.05),.17,.155)],X.brun)+liens((x,f-.10,zp-.22),.18,3)
    O+=madriers('traverse',[((-w-.08,f-.22,2.46),(w+.08,f-.22,2.46),.20,.20),((0,f-.08,2.70),(0,f-.08,4.15),.15,.12,(0,1,0))],X.brun,.025)+noeud((0,f-.146,3.24),.62,.66,(0,-1,0),'rond',X.sculpte,.055,True)
    O+=liens((-w+.10,f-.22,2.46),.15,3,(1,0,0))+liens((w-.10,f-.22,2.46),.15,3,(1,0,0))
    # la tenture : un feston, deux pans noués
    yt=f-.36; O.append(etoffe('drapeb',lambda u,v:((u-.5)*1.36,yt-.05-.05*sin(pi*u)-.03*sin(v*16),2.52-(.10+.46*sin(pi*u))*(v*.82+.18*v*v)),18,9))
    for k in(-1,1):
        def pan_(u,v,k=k): e=1-.62*sin(pi*min(1,v/.72)*.5)**2 if v<.72 else .38+.55*(v-.72)/.28; x=k*(.66+.40*sin(pi*min(1,v/.75)*.5)**1.5+(.5-u)*.66*e*-1); return (x,yt-.07-.045*sin(u*17+v*2)*(.4+.6*v)-.02*v,2.54-2.26*v)
        O.append(etoffe('drapeb',pan_,18,22)); O+=liens((k*1.06,yt-.07,.94),.115,2)
        O.append(_ruban('galon',[([V(pan_(u,v))+V((0,-.03,0)) for v in np.linspace(.02,.98,24)],False) for u in(.04,.96)],.035,.012,X.brode,(0,-1,0)))
    O.append(_ruban('galon',[([V(((u-.5)*1.36,yt-.12-.05*sin(pi*u),2.52-(.10+.46*sin(pi*u))*.97)) for u in np.linspace(.02,.98,20)],False)],.045,.012,X.brode,(0,-1,0)))
    # le toit de tourbe, ses rives croisées, sa perche de faîte et ses chevalets
    O+=toit_b(-w,w,y0,y1,zp,h,.32,.42,'tourbe',(.27,.32),5,.34,True,False,.85,sens=2); zt=zp+h
    O+=troncs_('faite',[((0,y0-.62,zt+.32),(0,y1+.5,zt+.32),.085,.075)],X.pieu)+neige_fil([(0,y0-.3,zt+.40),(0,y1+.4,zt+.40)],.085,.06,.62,8)
    for y in(-2.1,-1.0,1.55,2.55): O+=madriers('chevalet',[((s*.42,y+s*.05,zt-.12),(-s*.24,y+s*.05,zt+.62),.12,.10) for s in(-1,1)],X.brun,.02)
    O+=pile_pierre((.10,.40,zt-.75),.80,1.95,.62,.30,False)+couronne((.10,.40,zt+1.18),.82,.26)
    # le long mur : poteaux, fenêtres, boucliers
    for s in(-1,1):
        for y in(-1.70,-.35,1.0,2.35): O+=pile_pierre((s*(w+.10),y,0),.40,.70,.32,.27,False)+troncs_('poteau',[((s*(w+.10),y,.68),(s*(w+.10),y,zp),.115,.105)],X.brun)
        for y,q in((-1.02,'f'),(.32,'b'),(1.68,'f'),(-2.40,'b')) if s>0 else ((-1.02,'b'),(.32,'f'),(1.68,'b')): O+=ici(fenetre_b(.38,.52) if q=='f' else bouclier_b((0,.055,.22),.47,g=int(y*3)),(s*(w+(.02 if q!='f' else -.02)),y,1.22),s*G)
    return O
def maison(a=-9*pi/180):
    """la maison longue au toit d'herbe"""
    graine(621); r=3.95; p=(.0,.42,0); f=-3.15; O=ici(maison_longue(),p,a); R=M.Rotation(-a,3,'Z'); loc=lambda x,y:R@V((x-p[0],y-p[1],0))
    def nu(x,y): q=loc(x,y); return .95 if abs(q.x+.05)<.72 and q.y<f+.3 else 0
    A_=tas_buches((2.05,-1.95,0),G,.70,4,.105)+tonneau_b((1.98,.95,0),.21,.52)+claie([(-1.62,-3.10),(-2.15,-3.0),(-2.38,-2.2)],.72)+tonneau_b((-1.30,-3.62,0),.20,.48)
    # le séchoir et sa peau
    A_+=troncs_('piquet',[((2.15,y,0),(2.15,y,1.62),.050,.042) for y in(1.55,2.95)]+[((2.15,1.35,1.40),(2.15,3.15,1.40),.040,.036),((2.15,1.35,.45),(2.15,3.15,.45),.036,.032)],X.pieu)
    pe=lambda u:.30+.34*(abs(u-.5)*2)**2.2+.10*abs(sin(u*11))          # la peau pend de la perche, les pattes plus bas que le ventre
    A_.append(etoffe('peau',lambda u,v:(2.15+(.055 if v>.12 else -.03)+.05*sin(u*9)*v,1.92+(u-.5)*(.92-.20*sin(pi*v)),1.46-(.40+pe(u))*max(0,v-.08)-.05*(v<.05)),16,12,X.laine,.03))
    A_+=ici(bande_b(.62,1.02,barre=False),(2.20,2.76,1.42),G)
    A_+=pieux_b([(-.95,-3.62,1.02,-.02,0),(.98,-3.62,.94,.03,0)],.085)
    A_+=dalles_(lambda x,y:.95 if abs(x)<.78 else 0,-.95,.95,-4.35,-3.25,.46)+rochers([(1.9,-3.45,.24),(2.35,-2.95,.17),(-1.9,-1.4,.26),(-1.85,1.2,.28),(1.95,3.25,.30),(-1.7,3.3,.30),(2.55,.3,.16)],2)+touffes([(1.35,-4.0),(2.6,-1.1),(2.55,.5),(-2.15,-.5),(-2.6,-3.2),(2.7,3.4),(-.95,-4.35),(-2.2,2.2)],.36,18)
    A_+=mat_b((2.35,3.35,0),5.0,1.55,.70,a)
    O+=solb(r,62)+ici(A_,p,a); return O+neige_ciel(O,-4.4,4.4,-4.4,4.4,.68,.09,9,.05,neigeux(r,62,nu),lambda x,y:nu(x,y)*.8)+verdure(bord(3.6,3.6,34,.9,1.05,lambda x,y:nu(x,y)>0,31),.08,.20)
# ======== la tour de guet
def tour_guet(complet=True):
    """la tour de bois : fruit marqué, quatre angles de troncs sur leurs dés de pierre, croix, plate-forme à créneaux de planches, toit en pavillon ; complet=False : sans le sol, pour le bastion d'un rempart"""
    graine(631); r=3.95; O=[]; b,t=1.52,1.14; H=5.28; e=lambda z:b+(t-b)*z/H
    # le socle
    c=b+.10; O+=[x for p,q in(((-c,-c),(c,-c)),((c,-c),(c,c)),((c,c),(-c,c)),((-c,c),(-c,-c))) for x in mur_pierre(p,q,1.18,.22,.46,.30,retrait=.06)]
    for sx in(-1,1):
        for sy in(-1,1): O+=pile_pierre((sx*(b+.08),sy*(b+.08),0),1.02,1.42,.70,.40,False)
    # les quatre faces : troncs couchés, poteaux d'angle, moises liées, croix, consoles
    for k in range(4):
        F_=[]; z=1.10; B=[]; i=0
        while z<H-.05: d=float(hasard().uniform(.19,.27)); B.append(((-e(z)+.04,-e(z+d/2)+.10,z+d/2),(e(z)-.04,-e(z+d/2)+.10,z+d/2),.12,d-.012,(0,0,1))); z+=d
        F_+=madriers('mur',B,X.sombre_,.025,.012); y=lambda z,q=.10:-e(z)-q
        for z,l in((2.42,.36),(3.86,.30)): F_+=troncs_('moise',[((-e(z)-l,y(z,.17),z),(e(z)+l,y(z,.17),z),.115,.105)] if k!=1 or z<3 else [((-e(z)-l,y(z,.17),z),(-.50,y(z,.17),z),.115,.105),((.62,y(z,.17),z),(e(z)+l,y(z,.17),z),.115,.105)],X.brun)+[x for s in(-1,1) for x in liens((s*(e(z)+.02),y(z,.17),z),.135,4,(1,0,0))]
        F_+=madriers('croix',[((-e(1.35)+.12,y(1.35),1.35),(e(2.3)-.12,y(2.3),2.30),.16,.10,(0,1,.1)),((e(1.35)-.12,y(1.35,.15),1.35),(-e(2.3)+.12,y(2.3,.15),2.30),.16,.10,(0,1,.1))]+[((s*.12,y(3.95),3.95),(s*(e(4.6)-.10),y(4.8),4.90),.13,.10,(0,1,.1)) for s in(-1,1) if k!=1]+[((s*x,y(4.30,0),4.30),(s*x,-1.62,H-.05),.15,.14) for s,x in(((-1,.94),(1,.94),(1,0)) if k!=1 else ((-1,.94),(1,.94)))],X.brun,.022)
        if k==0: F_+=bouclier_b((.02,y(3.15,-.055),3.16),.47,0,-.08)+ici(banniere_b(1.06,2.55,True,3),(-.80,-1.68,H+.66))
        if k==1: F_+=ici(penche(porte_b(1.0,2.30,.06,False),(0,0,0),'X',-.079),(.06,y(2.54,-.045),2.54))+madriers('cadre',[((.06+s*.56,y(2.5,.05),2.50),(.06+s*.56,y(4.95,.05),4.95),.13,.16,(0,1,0)) for s in(-1,1)]+[((-.64,y(4.93,.05),4.91),(.76,y(4.93,.05),4.91),.13,.16,(0,1,0))],X.boisc2,.015)+echelle_b((.12,-3.05,0),(.06,-1.66,2.78),.54)+ici(banniere_b(.96,2.45,True,3),(1.12,-1.68,H+.66))
        if k in(2,3): F_+=bouclier_b((0,y(3.15,-.055),3.16),.44,0,-.08,1)
        O+=ici(F_,(0,0,0),k*G)
    for sx in(-1,1):
        for sy in(-1,1): O+=troncs_('angle',[((sx*(b+.05),sy*(b+.05),1.25),(sx*(t+.04),sy*(t+.04),H+.05),.185,.16)],X.brun)+liens((sx*(e(1.6)+.05),sy*(e(1.6)+.05),1.62),.20,3)
    # la plate-forme
    q=1.66; O+=madriers('solive',[((-q-.12,y,H+.0),(q+.12,y,H+.0),.16,.18) for y in(-q+.02,-.55,.55,q-.02)],X.brun,.02)+madriers('plancher',[((-q+.22*i+.11,-q-.05,H+.13),(-q+.22*i+.11,q+.05,H+.13),.21,.08) for i in range(15)],X.planche,.012)
    for k in range(4):
        F_=madriers('ceinture',[((-q-.20,-q-.06,H+.17),(q+.20,-q-.06,H+.17),.13,.24)],X.brun,.025)+madriers('garde',[((-q+.13+.186*i,-q-.02,H+.2),(-q+.13+.186*i,-q-.02,H+.86+U(-.05,.07)),.15,.06,(0,1,0)) for i in range(18)],X.boisc2,.022)+troncs_('main',[((-q-.05,-q-.09,H+.72),(q+.05,-q-.09,H+.72),.055,.05)],X.brun)
        F_+=madriers('potelet',[((-q-.02,-q-.02,H-.02),(-q-.02,-q-.02,H+1.02),.20,.20)],X.brun,.03)+troncs_('pomme',[((-q-.02,-q-.02,H+1.0),(-q-.02,-q-.02,H+1.14),.10,.055)],X.brun)+liens((-q-.02,-q-.02,H+.74),.145,3); O+=ici(F_,(0,0,0),k*G)
    # le pavillon : poteaux, sablières, quatre pans de bardeaux, arêtiers
    zt=H+2.42; p=1.12; zs=zt+.46; O+=madriers('poteau',[((sx*p,sy*p,H+.1),(sx*p,sy*p,zs),.22,.22) for sx in(-1,1) for sy in(-1,1)]+[((-p-.12,s*p,zs),(p+.12,s*p,zs),.17,.17) for s in(-1,1)]+[((s*p,-p-.12,zs+.02),(s*p,p+.12,zs+.02),.17,.17) for s in(-1,1)]+[((sx*p,sy*(p-.05),zt-.50),(sx*p,sy*(p-.48),zt-.06),.11,.11) for sx in(-1,1) for sy in(-1,1)]+[((sx*(p-.05),sy*p,zt-.50),(sx*(p-.48),sy*p,zt-.06),.11,.11) for sx in(-1,1) for sy in(-1,1)],X.brun,.022)
    d=1.95; hh=1.42; z=zt+.02; C=[(-d,-d,z),(d,-d,z),(d,d,z),(-d,d,z)]; s=(0,0,z+hh)
    for i in range(4): A,B=C[i],C[(i+1)%4]; O+=pan_b(A,B,s,s,'bardeau',.30,50+i)+chevrons(V(A).lerp(V(B),.06),V(A).lerp(V(B),.94),V(s)-(V(A)+V(B))/2,8,.4)
    for c_ in C: u=(V(s)-V(c_)); O+=madriers('aretier',[(V(c_)-u*.06+Z*.10,V(s)+Z*.10,.24,.15)],X.brun,.02)+neige_fil([V(c_)-u*.05+Z*.18,V(s)-u*.06+Z*.18],.085,.06,.60,c_[0]*3+c_[1])
    O+=pile_epi((0,0,z+hh))+vasque((-.50,-.62,H+.66),.80,34)+troncs_('pied',[((-.50,-.62,H+.1),(-.50,-.62,H+.68),.10,.09)],X.brun)
    O+=mat_b((-.98,.98,H+.1),4.95,1.60,.74,0,False)+ici(bande_b(1.50,.46,True),(.62,-1.77,H+.80))+ici(bande_b(1.95,.46,True),(1.77,-.52,H+.80),G)
    if not complet: return O+neige_ciel(O,-2.2,2.2,-2.2,2.2,.50,.09,13,.055)
    # au pied : rochers, pieux, un tonneau de javelots
    O+=pieux_b([(-2.45,-1.15,1.95,-.10,-.02),(-2.60,-.72,1.70,-.16,.02),(-2.35,-.35,2.05,-.02,.05),(2.40,1.75,1.95,.05,.05),(2.62,1.30,2.15,.12,-.03),(2.70,.92,1.65,.16,-.06)],.085)+rochers([(-.55,-2.62,.46),(.12,-2.75,.27),(-2.75,-1.55,.34),(-2.95,.35,.26),(-2.9,1.6,.34),(2.95,1.75,.32),(2.35,-1.75,.30),(1.2,2.6,.34),(-1.4,2.6,.30)],3)
    O+=touffes([(.35,-2.55),(-2.0,-2.35),(-2.95,-1.0),(1.75,-2.6),(2.95,.05),(2.85,-1.2),(-.75,-3.05)],.44,22)+dalles_(lambda x,y:.8 if y<.75 and x>2.4 else 0,2.4,3.7,-.65,.75,.44)
    nu=lambda x,y:.8 if x>2.35 and -.7<y<.8 else 0
    O+=solb(r,63); return O+neige_ciel(O,-4.4,4.4,-4.4,4.4,.62,.11,13,.05,neigeux(r,63,nu),lambda x,y:nu(x,y)*.6)+verdure(bord(3.6,3.6,36,.9,1.05,lambda x,y:False,36),.08,.20)
def pile_epi(p): p=V(p); return troncs_('epi',[(p-Z*.1,p+Z*.34,.12,.10)],X.brun)+madriers('moulure',[(p+Z*.18,p+Z*.27,.32,.32)],X.sculpte,.02)+spheres([p+Z*.46],.155,X.sculpte,3)+[objet('neigef',[p+Z*.50+V((.155*cos(tau*i/12)*c,.155*sin(tau*i/12)*c,.155*s)) for c,s in((.98,.0),(.75,.72),(.35,1.05)) for i in range(12)]+[p+Z*.665],[(j*12+i,j*12+(i+1)%12,j*12+12+(i+1)%12,j*12+12+i) for j in(0,1) for i in range(12)]+[(24+i,24+(i+1)%12,36) for i in range(12)],X.neige,True)]
# ======== la forge
def couronne(p,l,ep=.30):
    """le bord d'une cheminée : quatre dalles autour du conduit noir de suie ; l : la largeur hors tout"""
    a=l/2; b=ep/2; return ici(blocs('dalle',[((x*(a-b),y*(a-b),.07),(a,b-.004,.075) if y else (b-.004,a-ep-.004,.075),0) for x,y in((0,-1),(0,1),(-1,0),(1,0))],X.moellon,.45,.05)+[boite('suie',-a+ep*.8,a-ep*.8,-a+ep*.8,a-ep*.8,-.06,.02,X.creux,0)],p)
def four_b(haut=6.6):
    """le four, bouche vers -Y : socle de moellons, dalle d'âtre, arc de claveaux, hotte, cheminée jusqu'à haut"""
    w=1.08; d=1.50; R=.54; zs=1.24; O=[boite('coeur',-w+.06,w-.06,.08,d,0,.80,X.joint,0),boite('fond',-w+.06,w-.06,1.15,d,.8,2.4,X.joint,0)]
    for h,z0,e in((.82,0,.20),(1.48,.94,.18)): O+=mur_pierre((w,0),(w,d),h,e,.44,.29,z0)+mur_pierre((-w,d),(-w,0),h,e,.44,.29,z0)+mur_pierre((-w,0),(w,0),h,e,.44,.29,z0,trous=((w-R-.17,w+R+.17,-1,.30+R+.02),) if z0 else ())
    O+=blocs('atre',[((x,-.10,.88),(.268,.32,.075),0) for x in(-.81,-.27,.27,.81)],X.dalle,.35,.06)+[boite('sole',-.8,.8,.1,1.2,.80,.93,X.creux,0)]
    T_=[pi*i/16 for i in range(17)]; q=lambda a:(min(w,max(-w,1.5*cos(a))),min(2.38,zs+1.5*sin(a))); vs=[(R*cos(a),.05,zs+R*sin(a)) for a in T_]+[(q(a)[0],.05,q(a)[1]) for a in T_]; O.append(objet('coeur',vs+[(R,.05,.92),(w,.05,.92),(-R,.05,.92),(-w,.05,.92)],[(i,17+i,18+i,i+1) for i in range(16)]+[(34,35,17,0),(16,33,37,36)],X.joint,False))
    V_=[(R*cos(a),y,zs+R*sin(a)) for y in(.05,1.16) for a in T_]; O.append(objet('voute',V_+[(R,.05,.92),(R,1.16,.92),(-R,.05,.92),(-R,1.16,.92)],[(i,i+1,18+i,17+i) for i in range(16)]+[(34,0,17,35),(16,36,37,33)],X.roche,False)); O.append(boite('voute',-R,R,1.12,1.2,.9,zs+R,X.roche,0))
    for i in range(9): a=pi*(i+.5)/9; O+=ici(penche(blocs('claveau',[((0,0,0),(pi*(R+.13)/18-.006,.25,.135),0)],X.moellon,.34,.07),(0,0,0),'Y',G-a),((R+.13)*cos(a),-.02,zs+(R+.13)*sin(a)))
    O+=blocs('claveau',[((k*(R+.13),-.02,1.085),(.135,.25,.150),0) for k in(-1,1)],X.moellon,.34,.07)
    O+=ici(pile_pierre((0,0,0),2.16,1.15,1.10,.34,False),(0,d/2+.02,2.38),0,1)+pile_pierre((0,d/2+.02,3.50),1.08,haut-3.50,.92,.36,False)+couronne((0,d/2+.02,haut),1.14)
    O+=[o for x in(-.30,-.10,.12,.32) for y in(.02,.24) for o in braises((x+U(-.04,.04),y,.965),.13,8,.070)]+flammes((-.14,.10,.95),.20,.86,12)+flammes((.18,.14,.95),.17,.70,10)+flammes((.02,.34,.95),.22,.80,10)+troncs_('buche',[((-.40,.25,1.0),(.25,.05,1.04),.05,.045),((.38,.30,1.0),(-.15,.08,1.06),.05,.045)],X.creux)
    return O+feu_lueur((0,-.42,1.35),70,.16)+feu_lueur((0,.45,1.45),26,.10)
def enclume_b(p,a=0,s=1.):
    """l'enclume sur son billot de pierre : pied, taille, table polie, bigorne et talon ; un fer rouge posé dessus"""
    c=[(.30,.20,0),(.30,.20,.07),(.15,.12,.15),(.13,.10,.25),(.24,.13,.33),(.30,.145,.36),(.30,.145,.50)]; vs=[(x*i,y*j,z) for x,y,z in c for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]; o=objet('enclume',vs,[(4*k+j,4*k+(j+1)%4,4*k+4+(j+1)%4,4*k+4+j) for k in range(len(c)-1) for j in range(4)]+[(24,25,26,27)],X.fer,False); m=o.modifiers.new('b','BEVEL'); m.width=.016; m.segments=2
    O=[o,tube('bigorne',[(.26,0,.425),(.46,0,.440),(.68,0,.475)],lambda t:.092*(1-t)**.75+.008,X.fer,res=4),boite('table',-.31,.29,-.148,.148,.495,.515,X.ferclair,.006)]+[objet('talon',[(-.28,-.135,.50),(-.28,.135,.50),(-.28,.135,.37),(-.28,-.135,.37),(-.60,-.05,.505),(-.60,.05,.505),(-.60,.05,.465),(-.60,-.05,.465)],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],X.fer,False)]
    O+=[boite('ambre',-.16,.26,-.045,.045,.517,.545,X.ambre,.006)]+troncs_('manche',[((-.10,-.30,.55),(.02,.16,.55),.022,.020)],X.boisc2)+[boite('masse',-.17,-.01,-.38,-.27,.515,.605,X.fer,.012)]
    return ici(pile_pierre((0,0,0),.94,.60,.84,.32,False)+blocs('dalle',[((x,y,.64),(.235,.235,.07),0) for x in(-.235,.235) for y in(-.235,.235)],X.moellon,.35,.06)+ici(O,(0,0,.71),0,1.12),p,a,s)
def meule_b(p,a=0):
    """la meule à aiguiser : roue de grès (face vers -Y), axe et manivelle, tréteau"""
    r=.62; O=penche([rond('meule',(0,0,-.13),[(.05,0),(r-.03,0),(r,.03),(r,.23),(r-.03,.26),(.05,.26)],X.dalle,36),rond('moyeu',(0,0,-.17),[(.001,0),(.10,0),(.12,.03),(.12,.31),(.10,.34),(.001,.34)],X.fer,18)],(0,0,0),'X',G); O=ici(O,(0,0,.86))
    O+=[tube('axe',[(0,-.42,.86),(0,.42,.86)],.032,X.fer,res=3),tube('axe',[(0,-.42,.86),(.05,-.44,.62),(.05,-.58,.62)],.024,X.fer,res=3)]+troncs_('poignee',[((.05,-.50,.62),(.05,-.70,.62),.036,.036)],X.boisc2)
    for y in(-.30,.30): O+=madriers('treteau',[((k*.62,y*1.25,0),(k*.40,y,.92),.11,.09) for k in(-1,1)]+[((-.62,y,.72),(.62,y,.72),.11,.09),((0,y,.70),(0,y,.93),.17,.11)],X.brun,.014)
    return ici(O+madriers('treteau',[((k*.50,-.36,.40),(k*.50,.36,.40),.08,.08) for k in(-1,1)],X.brun,.012),p,a)
def chaine_b(p,n=6,r=.050):
    """une chaîne pendue, un crochet au bout"""
    O=[]
    for i in range(n): O.append(tube('maillon',[(r*.62*cos(t) if i%2 else 0,0 if i%2 else r*.62*cos(t),-i*r*1.75-r+r*1.15*sin(t)) for t in(tau*k/12 for k in range(12))],r*.27,X.fer,True,2))
    z=-n*r*1.75; return ici(O+[tube('crochet',[(0,0,z+.02),(0,0,z-.08),(.05,0,z-.15),(.11,0,z-.11),(.11,0,z-.06)],.017,X.fer,res=2)],p)
def outils_b(p,l,genre):
    """pinces et marteaux pendus à une barre, le long de X (contre y=0)"""
    O=[]
    for i,g in enumerate(genre):
        x=-l/2+l*(i+.5)/len(genre); h=float(hasard().uniform(.62,.84))
        if g=='p': O+=[tube('pince',[(x+k*.055,-.06,0),(x+k*.045,-.07,-h*.45),(x-k*.012,-.07,-h*.70),(x-k*.060,-.07,-h*.84),(x-k*.010,-.07,-h)],.017,X.fer,res=2) for k in(-1,1)]
        elif g=='m': O+=troncs_('manche',[((x,-.07,-h),(x,-.07,.06),.024,.022)],X.boisc2)+[boite('masse',x-.13,x+.13,-.13,-.01,.02,.13,X.fer,.014)]
        else: O.append(tube('ferch',[(x+.10*cos(t),-.06,-.12+.13*sin(t)) for t in np.linspace(-1.1,pi+1.1,14)],.022,X.ferclair,res=2))
    return ici(O,p)
def tabouret(p,h=.55,l=.42): return ici(madriers('dessus',[((-l/2,y,h),(l/2,y,h),l/2-.01,.07) for y in(-l/4,l/4)],X.boisc2,.014)+madriers('pied',[((x*l*.46,y*l*.46,0),(x*l*.34,y*l*.34,h-.03),.075,.075) for x in(-1,1) for y in(-1,1)]+[((-l*.36,y*l*.38,.20),(l*.36,y*l*.38,.20),.05,.05) for y in(-1,1)],X.brun,.01),p)
def forge_():
    """l'atelier ouvert : pignon vers -Y, le long côté ouvert vers +X"""
    x0,x1=-2.40,1.55; c=(x0+x1)/2; ya,yb=-2.75,2.25; zp=3.66; h=1.88; k=h/((x1-x0)/2); O=[]
    # les poteaux sur leurs dés, sablières, entraits, liens de charpente
    for x,y in((x1,ya),(x1,yb),(x0,ya),(x0,-.25),(x0,yb)): O+=pile_pierre((x,y,0),.78,.56,.56,.30,False)+troncs_('poteau',[((x,y,.50),(x,y,zp-.12),.205,.185)],X.brun)+liens((x,y,1.05),.205,3)+liens((x,y,2.75),.20,3)
    O+=madriers('sabliere',[((x,ya-.36,zp-.16),(x,yb+.30,zp-.16),.22,.22) for x in(x0,x1)]+[((x0-.20,y,zp-.36),(x1+.20,y,zp-.36),.20,.22) for y in(ya,yb)],X.brun,.026)+[o for x in(x0,x1) for y in(ya,yb) for o in liens((x,y+(.24 if y<0 else -.24),zp-.16),.19,3,(0,1,0))]
    O+=madriers('jambe',[((x1,y+s*.12,2.70),(x1,y+s*.80,zp-.20),.15,.14) for y,s in((ya,1),(yb,-1))]+[((x+s*.12,ya,2.70),(x+s*.80,ya,zp-.42),.15,.14) for x,s in((x0,1),(x1,-1))],X.brun,.018)
    O+=poteau_sculpte((c,ya-.10,zp-.25),1.80,.30,((0,-1,0),(1,0,0)),.10,.16,False,2,.44)+madriers('arbaletrier',[((c+s*1.62,ya-.02,zp-.26),(c+s*.10,ya-.02,zp+.92),.16,.15,(0,1,0)) for s in(-1,1)]+[((c+s*.92,ya-.02,zp-.26),(c+s*.62,ya-.02,zp+.80),.12,.12,(0,1,0)) for s in(-1,1)],X.brun,.02)
    # le toit, ses têtes, le pan relevé au pied de la cheminée
    O+=toit_b(x0,x1,ya,yb,zp,h,.36,.50,'bardeau',(.24,.30),17,.40,True,False,sens=3)+dragon((c,ya-.50,zp+h+.02),1.12,0)+dragon((c,yb+.42,zp+h+.02),1.0,pi,medaillon=False)
    zt=lambda x:zp+h-k*abs(x-c); u0,u1=-.28,1.38; xa,xb=.66,2.03; O+=pan_b((xb,u0,zt(xb)+.20),(xb,u1,zt(xb)+.20),(xa,u1,zt(xa)+.20),(xa,u0,zt(xa)+.20),'bardeau',.30,29)+madriers('rail',[((xb+.06,y,zt(xb+.06)+.20),(xa-.05,y,zt(xa-.05)+.20),.13,.24,(0,1,0)) for y in(u0-.05,u1+.05)],X.brun,.02)+neige_fil([(xb,u0-.05,zt(xb)+.38),(xa,u0-.05,zt(xa)+.38)],.075,.055,.6,3)+neige_fil([(xb,u1+.05,zt(xb)+.38),(xa,u1+.05,zt(xa)+.38)],.075,.055,.6,5)
    # le four et le feu
    O+=ici(four_b(6.75),(.80,.55,0),G)
    # les fonds : planches à mi-hauteur derrière, cloison aux outils, mur du bout
    O+=ici(bardage(-2.5,2.5,.10,1.75,0,.24,X.planche)+madriers('lisse',[((-2.5,-.05,1.78),(2.5,-.05,1.78),.13,.14)],X.brun,.02),(x0,-.25,0),-G)+dos(bardage(-1.3,1.3,.05,zp-.2,0,.24,X.planche),-1.0,yb)
    O+=ici(bardage(-.78,.78,.05,1.20,0,.20,X.planche)+madriers('lisse',[((-.92,-.05,z),(.92,-.05,z),.12,.12) for z in(1.24,2.02)]+[((q,0,0),(q,0,2.25),.15,.15) for q in(-.86,.86)],X.brun,.02)+outils_b((0,-.06,2.02),1.56,'pmpfpmf'),(.42,-1.62,0),G)
    # au pignon : la perche aux chaînes, la bannière, une lisse basse
    O+=troncs_('perche',[((x0-.12,ya,2.62),(x1+.42,ya,2.62),.085,.080)],X.boisc2)+[o for x,n in((-1.72,7),(-1.42,5),(-.92,8),(-.42,5),(.10,7),(.62,4)) for o in chaine_b((x,ya,2.52),n,.062)]
    O+=ici(banniere_b(.92,2.05),(x1,ya-.20,3.02))+ici(banniere_b(.92,2.05),(x0,ya-.20,3.02))+troncs_('bout',[((x0-.55,ya-.26,3.10),(x0+.55,ya-.26,3.10),.085,.080)],X.boisc2)+troncs_('bout',[((x1-.45,ya-.26,3.10),(x1+.45,ya-.26,3.10),.085,.080)],X.boisc2)
    # l'auvent d'étoffe sur ses perches
    C=((2.30,2.62,2.66),(2.30,4.42,2.36),(-.15,4.50,2.90),(-.15,2.55,3.16)); O+=troncs_('perche',[((x,y,0),(x+dx,y+dy,z+.42),.115,.095) for (x,y,z),dx,dy in((C[0],0,0),(C[1],.05,.05),(C[2],-.04,.05))],X.pieu,X.boisc2,11,.05,.20)
    def toile(u,v): a=V(C[0]).lerp(V(C[1]),u); b=V(C[3]).lerp(V(C[2]),u); p=a.lerp(b,v); p.z-=.34*sin(pi*u)*(.35+.65*sin(pi*v))+.02*sin(u*19+v*5)*sin(pi*v); p.x-=.10*sin(pi*u)*(1-v); return tuple(p)
    O.append(etoffe('auvent',toile,26,22,X.drap,.025)); O.append(_ruban('galon',[([V(toile(u,v))+V((0,0,.018)) for u,v in [(t,.045) for t in np.linspace(.03,.97,24)]+[(.97,t) for t in np.linspace(.05,.96,16)]],False)],.055,.012,X.brode,(0,0,1)))
    O+=[o for q in C[:3] for o in liens((q[0],q[1],q[2]+.02),.13,4)]+[o for q in C[:3] for o in liens((q[0],q[1],1.0),.125,3)]
    for (x,y,z),dx,dy in((C[0],.10,.12),(C[1],.10,-.10)): O.append(etoffe('drapeb',lambda u,v,x=x,y=y,z=z,dx=dx,dy=dy:(x+dx+.05*sin(u*8),y+dy+(u-.5)*(.13+.10*v),z-.04-.46*v+.05*sin(u*6)),7,8))
    # sous l'auvent et autour : établi, caisse, tonneaux, bouclier, charbon
    O+=madriers('etabli',[((x,2.75,.86),(x,4.30,.86),.25,.08) for x in(.72,.98,1.24)]+[((x,y,0),(x,y,.82),.13,.13) for x in(.66,1.30) for y in(2.9,4.15)]+[((1.30,2.9,.36),(1.30,4.15,.36),.10,.10)],X.boisc2,.016)+[boite('caisse',.80,1.20,3.62,4.05,.90,1.16,X.planche,.02)]+tonneau_b((2.38,4.02,0),.29,.74)+tonneau_b((1.42,1.72,0),.27,.70,X.fer)
    O+=ici(bouclier_b((0,0,.56),.55,0,-.24),(2.30,3.28,0),G)+panier((2.62,2.52,0),.36,.44)+tabouret((1.55,-.95,0))+tabouret((-.3,-2.35,0),.62,.46)+enclume_b((2.62,-.42,0),.30,.94)+meule_b((-.30,-3.72,0))
    return O+ici(tas_charbon((0,0,0),.34),(1.45,-1.95,0))
def forge(a=-9*pi/180):
    """la forge ouverte : four de pierre, enclume, meule, auvent bleu"""
    graine(641); r=5.75; p=(-.35,-.05,0); k=1.10; O=ici(forge_(),p,a,k); R=M.Rotation(-a,3,'Z'); loc=lambda x,y:R@V((x-p[0],y-p[1],0))/k
    def pav(x,y):
        if -2.3<x<1.75 and -2.6<y<2.5: return 1
        d=max(x-3.35-.35*sin(y*2.1),abs(y+.15)-2.7-.3*sin(x*3),-x); return max(0,min(1,.97-d*1.6)) if x>0 else 0
    nu=lambda x,y:(lambda q:min(1,pav(q.x,q.y)*1.1))(loc(x,y))
    A_=dalles_(pav,-2.3,4.4,-3.6,3.2,.60)+rochers([(-2.75,-3.45,.34),(-3.1,-.9,.30),(-3.05,1.4,.36),(2.9,4.6,.30),(3.5,-3.2,.26),(-1.9,3.2,.40)],7)+touffes([(-1.55,-3.7),(1.2,-3.75),(2.35,-3.35),(-2.95,-2.6),(3.05,3.35),(3.75,1.6),(2.0,4.95),(.4,5.0),(4.1,-1.8),(-3.2,.4)],.40,22)
    A_+=mat_b((2.95,4.75,0),4.9,1.60,.74,a)
    O+=solb(r,64)+ici(A_,p,a,k); return O+neige_ciel(O,-6.3,6.3,-6.3,6.3,.60,.10,17,.055,neigeux(r,64,nu),lambda x,y:nu(x,y)*.75)+verdure(bord(5.2,5.2,52,.9,1.05,lambda x,y:nu(x,y)>.3,41),.10,.22)
P2=(12.2,12.6,5.4,8.7); P3=(17.0,15.4,7.2,9.8); P4=(17.4,17.0,8.2,10.9)
PLANS_BOREENS={'centre-ville':(centre_ville,*P4),'maison':(maison,*P2),'tour-guet':(tour_guet,13.6,14.4,5.4,10.6),'forge':(forge,*P3)}
