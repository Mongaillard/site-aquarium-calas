# morts_bat.py : les bâtiments des Morts-vivants, d'après l'image de référence de l'auteur (morts-vivants-consignes.md) — la crypte, la tour d'os, la forge des ruines, la nécropole
from morts_outils import *
P2=(12.2,12.6,5.4,8.7); P3=(17.0,15.4,7.2,9.8); P4=(17.4,17.0,8.2,10.9)
def avec(f,**k): return lambda:(matieres_mor(),f(**k))[1]
# ======== la crypte (les maisons)
def crypte_():
    """un mausolée : pignon à rives de pierre, porche à fronton, crânes, orants dans leurs niches, ardoises bleues crevées"""
    O=[]; x0,x1,y0,y1=-2.12,2.12,-1.15,2.55; z0,h=.34,2.02; H=z0+h; f=1.86
    # le soubassement, les murs, les pilastres d'angle
    O+=mur_pierre((x0-.16,y0-.16),(x1+.16,y0-.16),z0,.26,.62,.34)+mur_pierre((x1+.16,y0-.16),(x1+.16,y1+.16),z0,.26,.62,.34)+[boite('coeur',x0,x1,y0,y1,0,z0,X.joint,0)]
    O+=mur_pierre((x0,y0),(x1,y0),h,.17,.50,.33,z0,trous=((.46,1.06,.20,1.75),(3.18,3.78,.20,1.75)))+mur_pierre((x1,y0),(x1,y1),h,.17,.50,.33,z0)+mur_pierre((x0,y1),(x0,y0),h,.17,.50,.33,z0)+mur_pierre((x1,y1),(x0,y1),h,.17,.50,.33,z0)+[boite('coeur',x0+.10,x1-.10,y0+.30,y1-.1,z0,H,X.joint,0)]
    for x,y in((x0,y0),(x1,y0),(x1,y1)): O+=pile_pierre((x,y,0),.50,H+.02,.58,.36,False,X.taillee)
    O+=corniche(x0,x1,y0,y1,H-.02,.15,.13)
    # le pignon et le toit : le pan de droite est crevé
    O+=pignon_m(x0,x1,H+.1,f,y0)+rampant(x0-.30,x1+.30,H-.06,f+.34,y0+.10,.22,.42)
    ya,yb=y0-.02,y1+.30; zb=H+.02; zt=H+f+.18; e=.36; k=(zt-zb)/(x1+e)
    O+=ardoises((x1+e,ya,zb),(x1+e,yb,zb),(0,yb,zt),(0,ya,zt),((.62,.52,.62,.44),(.28,.80,.40,.24),(.86,.16,.30,.22)),g=1)+ardoises((x0-e,yb,zb),(x0-e,ya,zb),(0,ya,zt),(0,yb,zt),g=2)
    O+=blocs('faitiere',[((0,ya+.24+i*.46,zt+.03),(.15,.225,.09),0) for i in range(int((yb-ya-.2)/.46))],X.taillee,.4,.07)+crete_fer((0,ya+.45),(0,yb-.35),zt+.10,.36)+croix_fer((0,y0-.10,zt+.36),.92)
    O+=rampant(x0-.30,x1+.30,H-.06,f+.34,yb+.10,.20,.24,clef=False)
    for x,y in((x0,y0),(x1,y0)): O+=blocs('de',[((x,y-.02,H+.24),(.29,.29,.14),0)],X.taillee,.3,.05)+urne((x,y-.02,H+.37),.92)
    # le crâne du pignon, la petite rose au-dessus
    # le porche : deux colonnes, l'entablement, le fronton, son petit toit
    p0=-2.28; w=1.12; zh=z0+1.72; O+=blocs('perron',[((s*.42,-1.72,z0/2),(.44,.62,z0/2),0) for s in(-1,1)],X.dalle,.2,.06)+[amas('marche',[((0,-2.42-.26*i,(z0-.10*(i+1))/2+.02),(.92+.02*i,.16,(z0-.10*(i+1))/2+.02),0) for i in range(3)],X.dalle,.022)]
    O+=portail_(.92,1.62,2,'noir',True,p=(0,y0-.14,z0),ep=.15)
    for s in(-1,1): O+=colonne_m((s*.90,p0+.24,z0),1.72,.165)+blocs('pilastre',[((s*.92,y0-.18,z0+.2+.36*i),(.17,.12,.175),0) for i in range(5)],X.taillee,.2,.06)+blocs('joue',[((s*1.24,-2.42,.20),(.17,.52,.21),0),((s*1.24,-2.05,.44),(.19,.30,.10),0)],X.taillee,.25,.08)
    O+=blocs('entab',[((s*.62,p0+.24,zh+.12),(.62,.24,.125),0) for s in(-1,1)]+[((s*1.06,-1.62,zh+.12),(.17,.52,.125),0) for s in(-1,1)],X.taillee,.22,.05)
    O+=[biseaute('fronton',[(x,y,z) for y in(p0+.06,p0+.22) for x,z in((-1.12,zh+.24),(1.12,zh+.24),(0,zh+.98))],[(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)],X.grise,.01)]+rampant(-1.34,1.34,zh+.22,.98,p0+.12,.17,.30)+crane_b((0,p0-.06,zh+.56),.60,0,.10)
    O+=ardoises((1.34,p0+.02,zh+.24),(1.34,y0+.2,zh+.24),(0,y0+.2,zh+1.16),(0,p0+.02,zh+1.16),g=3)+ardoises((-1.34,y0+.2,zh+.24),(-1.34,p0+.02,zh+.24),(0,p0+.02,zh+1.16),(0,y0+.2,zh+1.16),g=4)
    # les orants, dans leurs niches
    for s,q in((-1,'croise'),(1,'prie')): O+=ici([boite('niche',-.34,.34,.10,.16,0,1.6,X.creux,0)]+voussoirs(ogive(.62,1.50),.13,.20,X.taillee,.24)+blocs('socle',[((0,-.10,-.05),(.40,.24,.08),0)],X.taillee,.35,.06)+gisant((0,-.05,.02),1.36,0,q),(s*1.50,y0-.10,z0+.12))
    # le flanc : deux fenêtres vertes, un cercueil de pierre, les tiges mortes
    for y in(.02,1.12): O+=baie(.40,1.02,p=(x1+.17,y,z0+.72),a=G)
    O+=racines_mur(1.0,2.2,3,3,p=(x1+.16,2.05,z0),a=G)+racines_mur(.9,2.1,2,5,p=(x1+.16,-.68,z0),a=G)+racines_mur(.55,1.9,2,8,p=(1.12,y0-.16,z0))+cercueil_b((x1+.62,.62,.02),G-.12,1.42,.20)
    # la cheminée
    O+=pile_pierre((.95,1.85,H+.55),.56,1.75,.60,.32,False)+corniche(.67,1.23,1.57,2.13,H+2.24,.13,.08)+pile_pierre((.95,1.85,H+2.36),.40,.26,.42,.26,True)
    # le jardin des morts
    O+=tombe((2.55,-1.62,0),.12,.86,'ogive',-.10)+tombe((3.10,-.72,0),.30,.70,'croix',.05,.52)+tombe((-2.75,-1.55,0),-.10,.66,'ronde',-.16)+tombe((-3.02,-.35,0),-.25,.80,'ogive',.08)+enseigne_m((-1.72,-2.72,0),-.10,1.36,.40,1)+enseigne_m((1.86,-2.66,0),.08,1.36,.40,2)
    O+=rochers([(-2.62,.55,.40),(-2.75,1.55,.32),(3.0,1.75,.34),(2.78,2.55,.42),(-2.45,2.75,.36),(3.25,.25,.20),(-3.25,-1.2,.20)],7)+ronces((-2.85,.95,0),1.5,4,1)+ronces((3.12,2.3,0),1.5,4,2)+ronces((-2.62,-.85,0),1.0,3,4)
    O+=dalles_(lambda x,y:.92 if abs(x+.10*sin(y*2))<.86 else .22 if abs(x)<1.3 else 0,-1.6,1.6,-4.0,-2.75,.46,.055)+ossements_sol([(2.05,-3.05),(-2.35,-2.35),(3.35,-1.45),(-1.25,-3.25),(2.9,-2.35)],1)
    O+=mousse_([(x0+.2,y0-.35,.1,.16),(1.35,-2.75,.12,.12),(x1+.35,-.2,.10,.18),(x1+.3,1.5,.1,.16),(-1.3,-2.7,.10,.12)])+feu_lueur((0,-1.62,z0+.62),7,.1,(.16,1.,.34))
    O+=au_dos(1,lambda:ici(pignon_m(x0,x1,H+.1,f,0),(0,y1,0),pi)+baie(.46,1.12,p=(-.35,y1+.17,z0+.52),a=pi)+ici(crane_b((0,0,0),.50,0,.10),(0,y1+.20,H+.72),pi)+[o for y in(.02,1.12) for o in baie(.40,1.02,p=(x0-.17,y,z0+.72),a=-G)]+racines_mur(1.0,2.0,3,13,p=(1.35,y1+.16,z0),a=pi)+racines_mur(.9,2.1,3,15,p=(x0-.16,2.0,z0),a=-G))
    return O+sol_mort(3.65,71,.80,lambda x,y:abs(x)<1.0 and y<-2.4,46)
def crypte(a=-9*pi/180): graine(711); return ici(crypte_(),(0,0,0),a)
# ======== la tour d'os
def tour_os(complet=True):
    """la tour de guet : fût de moellons cerclé de grands os liés de fer, chemin de ronde aux crânes, quatre colonnes d'os qui portent la vasque du feu vert"""
    graine(721); O=[]; H=5.10; r0,r1=1.42,1.02; R=lambda z:r0+(r1-r0)*(z/H)**.8
    O+=fut_pierre(r0,r1,H,0,.38,.50,X.grise,galbe=.8)
    # le pied : contreforts trapus, porte basse
    for t in(-G-.95,-G+.98,.62,2.3,3.5): O+=ici(pile_pierre((0,0,0),.72,1.02,.62,.36,False)+blocs('talus',[((0,.0,1.12),(.30,.30,.13),0)],X.taillee,.5,.08),((r0+.18)*cos(t),(r0+.18)*sin(t),0),t+G)
    O+=portail_(.60,1.34,2,'noir',False,p=(.10,-r0-.10,.06),ep=.14)+blocs('seuil',[((.10,-r0-.42,.05),(.50,.26,.07),0),((.06,-r0-.80,.02),(.60,.24,.05),0)],X.dalle,.3,.08)
    # les os : deux par face, bout à bout, liés de croisillons et de colliers de fer
    for k in range(6):
        t=-G-.42+k*tau/6; u=V((cos(t),sin(t),0)); w=V((-sin(t),cos(t),0)); P=lambda z,s=0,e=.16:u*(R(z)+e)+w*s+Z*z
        O+=os_long(P(1.02,.0,.20),P(3.02,.0),1.05,'femur',k*1.1)+os_long(P(4.92,.0,.17),P(2.92,.0),1.05,'femur',k*1.7)
        for z in(1.34,2.97,4.58): O.append(tube('collier',[P(z,-.24,.02),P(z,-.20,.24),P(z,.0,.33),P(z,.20,.24),P(z,.24,.02)],.034,X.rouille,res=2))
        t2=t+tau/6; q=lambda z,t_: V((cos(t_),sin(t_),0))*(R(z)+.13)+Z*z
        if k in(5,0,1): O+=os_long(q(2.02,t+.16),q(2.88,t2-.16),.85,'humerus',.5)+os_long(q(2.88,t+.16),q(2.02,t2-.16),.85,'humerus',2.)
    for t,z in((-G+.12,3.55),(-.10,3.10),(.05,1.55)): O+=ici(baie(.24,.84,z>3.3,False,.10,.12,p=(0,-R(z)-.02,z)),(0,0,0),t+G)
    # le chemin de ronde
    z=H-.05; O+=[rond('encorb',(0,0,z-.36),[(r1-.02,0),(r1+.08,.08),(r1+.12,.18),(r1+.34,.34),(r1+.36,.40)],X.taillee,30)]+fut_pierre(r1+.38,r1+.36,.62,z,.31,.42,X.grise,.13)+[cyl('plancher',(0,0,z+.05),r1+.2,r1+.2,.10,X.dalle,24)]
    n=9
    for i in range(n): t=tau*i/n+.12; q=r1+.30; O+=blocs('merlon',[((q*cos(t),q*sin(t),z+.80),(.13,.24,.19),t)],X.grise,.26,.10)+blocs('chapeau',[((q*cos(t),q*sin(t),z+1.02),(.17,.28,.05),t)],X.taillee,.4,.05)
    for t in(-G-.55,-G+.42,.0,-G-1.5,.95): O+=crane_b(((r1+.42)*cos(t),(r1+.42)*sin(t),z+.10),.44,t+G,.12)
    # les colonnes d'os et la vasque
    zt=z+2.25; p=.74
    for t in(-G-.78,-G+.78,G-.78,G+.78): c=V((p*cos(t),p*sin(t),0)); O+=ici(colonne_m((0,0,0),zt-z-.05,.115,X.taillee,True),(c.x,c.y,z+.12))
    O+=[rond('plateau',(0,0,zt),[(p-.02,0),(p+.22,.02),(p+.26,.10),(p+.20,.17),(p-.1,.18)],X.rouille,30)]+[cyl('fondp',(0,0,zt+.02),p+.1,p+.1,.13,X.dalle,24)]+vasque_m((0,0,zt+.20),1.42,60)
    for t in(-G-.95,.20): c=V(((p+.24)*cos(t),(p+.24)*sin(t),zt-.10)); O+=[rond('pique',(c.x,c.y,c.z),[(.075,0),(.10,.08),(.10,.16),(.060,.22),(.058,.44),(.10,.50),(.085,.56),(.045,.66),(.001,1.72)],X.rouille,8)]+[tube('griffe',[c+Z*.12,c+V((cos(t),sin(t),0))*.16+Z*.18,c+V((cos(t),sin(t),0))*.20+Z*.36],lambda s:.028*(1-s)+.004,X.rouille,res=1)]
    # les deux potences et leurs bannières en loques
    for t,g in((-G-.62,3),(-.10,4)):
        u=V((cos(t),sin(t),0)); a_=u*(r1+.30)+Z*(z+.48); b=u*(r1+1.42)+Z*(z+.56); O+=[tube('potence',[a_,b],.040,X.rouille,res=2),tube('potence',[a_-Z*.42,u*(r1+.92)+Z*(z+.50)],.026,X.rouille,res=1),rond('pt',tuple(b-Z*.05),[(.05,0),(.06,.05),(.03,.10),(.001,.34)],X.rouille,8)]+ici(banniere_m(.62,2.05,True,g),tuple(u*(r1+.98)+Z*(z+.44)),t)
    O+=racines_mur(1.1,2.4,3,11,p=(1.08,.55,.1),a=G-.35)
    if not complet: return O
    O+=rochers([(-1.55,-1.55,.52),(-2.10,-.75,.42),(-2.35,.20,.36),(1.30,-1.75,.46),(2.05,-1.05,.34),(2.15,.65,.44),(-1.65,1.6,.42),(.6,2.2,.4),(2.55,-.15,.22),(-.85,-2.25,.30)],8)+tas_cranes((-1.45,-2.35,0),.42,7,.36,1)+tas_cranes((1.75,-1.95,0),.30,4,.34,2)
    O+=ronces((-2.35,-.35,0),2.1,5,21,.45)+ronces((2.3,.35,0),2.2,5,22,.40)+ronces((-1.9,1.2,0),1.9,4,23)+ossements_sol([(-2.75,-1.45),(2.65,-1.35),(.95,-2.75),(-.45,-3.05),(2.9,.65)],3)
    O+=dalles_(lambda x,y:.75 if abs(x-.1)<.55 else .15 if abs(x)<1.1 else 0,-1.2,1.4,-3.5,-2.25,.42,.05)+mousse_([(-1.2,-1.35,.4,.18),(1.45,-1.1,.45,.20),(1.5,.4,.9,.2)])
    return O+sol_mort(3.35,73,.80,lambda x,y:abs(x)<.7 and y<-1.9,40)
# ======== la forge des ruines
def fourneau_m(haut=5.2):
    """le four des morts : une hotte ronde de pierre, bouche en plein cintre, le feu vert au fond"""
    O=fut_pierre(1.16,1.10,.80,0,.32,.44,X.grise)+[cyl('atre',(0,0,.80),1.24,1.24,.13,X.dalle,26)]; R=1.02
    def dans(z): return .56 if z<1.62 else .56*math.sqrt(max(0,1-((z-1.62)/.52)**2))
    g=hasard(); z=.93; B=[]
    while z<haut-.05:   # la hotte se resserre en cheminée ; la bouche reste ouverte devant
        k=.30*float(g.uniform(.85,1.12)); r=float(np.interp(z,(.9,2.0,2.7,3.3,haut),(1.05,1.02,.74,.44,.38))); n=max(6,round(tau*r/.42)); a0=float(g.uniform(0,1))
        for i in range(n):
            t=a0+tau*(i+.5)/n; x=r*cos(t); y=r*sin(t)
            if y<0 and abs(x)<dans(z+k/2)+.10: continue
            B.append((((r-.10)*cos(t),(r-.10)*sin(t),z+k/2),(.14,pi*r/n-.006,k/2-.003),t))
        z+=k
    O+=blocs('moellons',B,X.grise,.28,.11)+[cyl('fondf',(0,.22,.93),.72,.60,1.4,X.houille,20)]+ici(voussoirs([(.56*cos(t),.52*sin(t)) for t in np.linspace(pi,0,14)],.22,.26,X.taillee,.24),(0,-.80,1.62))+ici(voussoirs([(-.56,0),(-.56,.70)],.22,.26,X.taillee,.24)+voussoirs([(.56,.70),(.56,0)],.22,.26,X.taillee,.24),(0,-.80,.93))+corniche(-.42,.42,-.42,.42,haut-.02,.14,.08)
    q=np.random.default_rng(5); O+=spheres([(float(q.uniform(-.42,.42)),float(q.uniform(-.75,-.2)),.98+float(q.uniform(0,.06))) for _ in range(26)],.075,X.braise_v)+feu_m((0,-.42,.98),.78,60,3,1.5,False)+feu_lueur((0,-1.25,1.55),42,.16,(.16,1.,.34)); return O
def forge_m():
    """sous des arches ruinées : la grande ogive au crâne, les bas-côtés, un toit d'ardoises qui s'effondre, l'enclume et la meule"""
    O=[]; x0,x1,y0,y1=-3.30,3.30,-1.95,2.35; zs=1.92; hc=1.92+2.05
    O+=[boite('sol',x0-.25,x1+.25,y0-.35,y1+.2,0,.16,X.dalle,.03)]+dalles_(lambda x,y:1,x0-.2,x1+.2,y0-.3,y1+.1,.56,.10); O[-1].location.z+=.13
    # les piles et leurs chapiteaux
    def pile(x,y,l=.52): return pile_pierre((x,y,.14),l,zs-.36,l*1.10,.34,False,X.grise)+blocs('chapiteau',[((x,y,zs-.16),(l*.60,l*.60,.075),0),((x,y,zs-.03),(l*.70,l*.70,.070),0),((x,y,.24),(l*.74,l*.74,.10),0)],X.taillee,.35,.05)+[tube('collier',[(x+l*.56*sx,y+l*.56*sy,zs-.42) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))],.028,X.rouille,True,1)]
    P_=[(-3.05,y0),(-1.62,y0),(1.62,y0),(3.05,y0),(3.05,.20),(3.05,y1)]; O+=[o for p in P_ for o in pile(*p)]
    # la façade : une grande ogive, deux petites
    ce,la=ogive(2.72,2.02),ogive(1.00,1.02); zh=lambda x:float(np.interp(abs(x),(0,1.62,2.4,3.35),(5.05,3.72,3.42,2.90)))
    O+=ici(mur_perce(x0,x1,zs+.02,zh,((0,zs,ce),(-2.34,zs,la),(2.34,zs,la)),0,.20),(0,y0,0))+ici(voussoirs(ce,.27,.52,X.taillee,.32,.24),(0,y0,zs))+[o for x in(-2.34,2.34) for o in ici(voussoirs(la,.19,.50,X.taillee,.25,.24),(x,y0,zs))]
    # le flanc droit : deux arcades ; le fond et la gauche, murs pleins à demi tombés
    lb=ogive(1.55,.86); zf=lambda y:3.20
    O+=flanc(mur_perce(-2.15,2.15,zs+.02,zf,((-1.075,zs,lb),(1.075,zs,lb)),0,.18),x1-.25,.20)+[o for y in(-1.075,1.075) for o in flanc(voussoirs(lb,.18,.44,X.taillee,.24,.22),x1-.25,.20+y,zs)]
    O+=mur_pierre((x1-.2,y1),(x0+.1,y1),3.2,.20,.52,.34,.14)+mur_pierre((x0+.22,y1),(x0+.22,y0+.2),2.35,.20,.52,.34,.14)
    # les rives, le toit crevé, les voiles
    f=5.30; e=3.62; za=2.98; k=(f-za)/e; ya,yb=y0+.12,y1+.42; pente=math.atan(k)
    O+=ici(voussoirs([(-3.55,za+.14),(0,f+.16)],.20,.50,X.taillee,.36)+voussoirs([(0,f+.16),(3.55,za+.14)],.20,.50,X.taillee,.36),(0,y0+.24,0))
    yc_=1.28; O+=ardoises((e,yc_,za),(e,yb,za),(0,yb,f),(0,yc_,f),((.0,.62,.50,.70),(.02,.18,.34,.46),(.62,.40,.30,.26)),g=5,fond=False)+ardoises((-e,yb,za),(-e,ya,za),(0,ya,f),(0,yb,f),((.84,.72,.72,.80),(.30,.85,.40,.30)),g=6,fond=False)
    O+=madriers('arbal',[((s*(e-.1),y,za-.20),(s*.05,y,f-.22),.15,.19) for y,s in((-.62,-1),(.60,-1),(1.05,1))],X.mortbois,.02)+madriers('panne',[((s*x,(ya+.1) if s<0 else y0_,za+(e-x)*k-.26),(s*x,yb-.1,za+(e-x)*k-.26),.16,.18) for s,y0_ in((-1,0),(1,.55)) for x in(1.25,2.5)]+[((2.62,-1.05,.22),(1.72,-.35,.95),.15,.17),((3.55,-.95,.02),(3.25,.55,2.05),.13,.14)]+[((0,ya+.1,f-.24),(0,yb-.1,f-.24),.18,.20)],X.mortbois,.02)+blocs('faitiere',[((0,ya+.3+i*.46,f+.05),(.15,.225,.09),float(U(-.1,.1))) for i in range(9) if i in(0,1,6,7,8)],X.taillee,.4,.07)
    O+=voile_m((.10,1.62,f+.06),G,pente,.95,1.75,7)+voile_m((-1.0,-.70,za+(e-1.0)*k+.10),-G,pente,.95,1.6,8)
    for x,z in((-3.05,3.05),(3.05,3.05)): O+=blocs('de',[((x,y0-.02,z+.10),(.30,.30,.16),0)],X.taillee,.3,.05)+urne((x,y0-.02,z+.24),.90)
    # les crânes de la clef et la grande cage de côtes
    yc=y0-.34; O+=crane_b((0,yc-.16,4.22),1.18,0,.14)+crane_b((.04,y0-.08,5.22),.74,.12,.16)+urne((0,y0+.1,f+.30),.70)
    for s in(-1,1):
        for i,(xe,ze,fl,r) in enumerate(((1.98,3.42,.42,.095),(1.72,2.98,.36,.085),(1.42,2.62,.26,.072))): O+=cote((s*.34,yc+.06,4.42-i*.24),(s*xe,yc-.02,ze),fl,r,(s*.35,-.32,.80),(.0,),pointe=.30)
    # dedans : le four, l'établi, l'enclume, le râtelier
    O+=ici(fourneau_m(5.75),(.10,1.12,.14),.52)+enclume_b((.55,-3.02,.06),.55,1.08)+ici(outils_b((0,0,0),1.5,'pmpcm'),(-1.72,y1-.22,2.35))+table_b((-2.42,-.75,.14),G-.08,1.35,.60)+[boite('masse',-2.52,-2.30,-.70,-.55,.87,1.0,X.fer,.012)]+crane_b((-2.40,-1.10,1.02),.32,.5,.0,petit=True)+table_b((2.35,.85,.14),.1,1.0,.55,.60)
    O+=[o for i in range(5) for o in tube_l((-2.72+.02*i,1.0+.26*i,.16),(-3.0,1.0+.26*i,2.05),.026)]
    O+=ici(meule_b((0,0,0)),(3.05,-2.85,0),.35,.92)+tonneau_b((-3.35,-2.62,0),.26,.62)+[o for x,y,n in((-.55,-.2,9),(1.05,.1,11),(2.3,-.45,7)) for o in chaine_m((x,y,3.9),(x,y,3.9-n*.11),0)]+[tube('anneau',[(1.05+.10*cos(t),.1,2.58+.13*sin(t)) for t in np.linspace(0,tau,13)[:-1]],.022,X.rouille,True,1)]
    # les loques pendues aux arcades
    O+=ici(banniere_m(.62,1.55,False,11),(-2.55,y0+.18,3.02),.1)+ici(banniere_m(.70,1.25,False,12),(3.12,1.42,3.05),G)+ici(banniere_m(.40,1.05,False,13),(1.46,y0-.30,3.0),0)
    # dehors
    O+=dalles_(lambda x,y:.9 if abs(x-.3)<1.25 and y>-3.6 else .35 if abs(x-.3)<1.6 else 0,-1.6,2.3,-4.3,-2.28,.56,.06)+blocs('bloc',[((-1.35,-2.72,.24),(.30,.27,.25),.3),((-1.05,-3.15,.10),(.17,.15,.11),-.4)],X.taillee,.25,.12)
    O+=rochers([(-3.75,-1.35,.42),(-3.85,.35,.36),(-3.7,1.9,.44),(3.95,1.15,.36),(3.85,2.35,.46),(3.95,-1.35,.28),(-2.45,-2.95,.24)],9)+ronces((3.85,1.75,0),2.3,6,31,.4)+ronces((-3.75,1.15,0),1.7,4,32)+tas_cranes((-2.25,-3.05,0),.26,4,.32,3)+ossements_sol([(-.95,-3.95),(2.15,-3.55),(3.65,-3.25),(-3.4,-3.35),(4.15,-.25)],5)
    O+=racines_mur(.6,2.9,2,33,p=(x1+.05,y1-.05,.1),a=G)+mousse_([(-3.05,y0-.35,2.05,.18),(1.62,y0-.36,2.06,.16),(3.35,.25,2.05,.18),(-1.6,y0-.3,3.75,.20),(1.3,y0-.3,4.25,.18),(3.3,2.2,3.35,.24),(-2.6,y0-.2,3.35,.16)])
    # le dos, qu'on voit en tournant autour : trois baies vertes, une bannière, un orant assis
    O+=au_dos(2,lambda:[o for x in(-1.95,0,1.95) for o in baie(.46,1.36,p=(x,y1+.20,1.02),a=pi)]+[o for y in(-.85,1.05) for o in baie(.40,1.05,p=(x0+.02,y,.88),a=-G)]+[o for x,g in((-1.0,81),(1.0,82)) for o in ici(banniere_m(.50,1.45,True,g),(x,y1+.30,2.92),pi)]+gisant((-2.85,y1+.55,.02),1.55,pi,'assis')+racines_mur(1.0,2.3,3,83,p=(2.85,y1+.20,.1),a=pi))
    return O+sol_mort(4.75,81,.80,lambda x,y:abs(x-.3)<1.3 and y<-2.2,54)
def tube_l(a,b,r): return [tube('lance',[a,b],r,X.mortbois,res=2),rond('fer',tuple(V(b)-Z*.02),[(.05,0),(.062,.06),(.03,.22),(.001,.38)],X.rouille,8)]
def forge(a=-9*pi/180): graine(731); return ici(forge_m(),(0,0,0),a)
# ======== la nécropole (la capitale)
def fenetre_haute(l,h,p,a=0.,gable=True):
    """une haute baie verte sous son gâble pointu"""
    O=baie(l,h,ep=.13,av=.18,mat=X.noire2)
    if gable: g=l*1.25; O+=voussoirs([(-l*.86,h*.70),(0,h+g*.62)],.12,.24,X.noire2,.26)+voussoirs([(0,h+g*.62),(l*.86,h*.70)],.12,.24,X.noire2,.26)+fleche_m((0,-.12,h+g*.62),.20,.62,X.noire2,False)
    return ici(O,p,a)
def bloc_m(x0,x1,y0,y1,z0,h,cren=True,mat=None):
    """un étage de pierre noire : quatre murs, un cordon, des merlons, sa dalle"""
    m=mat or X.noire; O=[o for a,b in(((x0,y0),(x1,y0)),((x1,y0),(x1,y1)),((x1,y1),(x0,y1)),((x0,y1),(x0,y0))) for o in mur_pierre(a,b,h,.18,.54,.36,z0,m)]+[boite('coeur',x0+.1,x1-.1,y0+.1,y1-.1,z0,z0+h-.02,X.joint,0),boite('dalle',x0-.02,x1+.02,y0-.02,y1+.02,z0+h-.06,z0+h+.03,X.noire2,.02)]+corniche(x0,x1,y0,y1,z0+h-.10,.15,.13,X.noire2)
    if cren: O+=[o for a,b in(((x0,y0-.05),(x1,y0-.05)),((x1+.05,y0),(x1+.05,y1)),((x1,y1+.05),(x0,y1+.05)),((x0-.05,y1),(x0-.05,y0))) for o in creneaux_m(a,b,z0+h+.04,m,.34,.26,.13,.34)]
    return O
def necropole_():
    """la cathédrale noire : enceinte à pinacles, porche au grand crâne, trois étages qui montent vers la flèche, arcs-boutants en côtes de géant"""
    O=[]; w=3.72; h1=1.72
    # l'enceinte pleine (la terrasse), son parapet, ses tours d'angle
    O+=bloc_m(-w,w,-2.95,w,0,h1)
    O+=[o for (a,b) in(((-w,-3.12),(-1.6,-3.12)),((1.6,-3.12),(w,-3.12)),((w+.16,-2.9),(w+.16,w))) for o in crete_fer(a,b,h1+.36,.42,.36)]
    for x,y,k in((-w,-2.95,1.),(w,-2.95,1.),(w,w,1.08),(-w,w,1.08)): O+=pinacle((x,y,0),.86*k,2.35*k,1.75*k,X.noire,True,X.noire2,True,1.06)
    for x in(-2.62,2.62): O+=pinacle((x,-3.05,0),.46,1.95,1.15,l2=.56)
    for y in(-.85,1.35): O+=pinacle((w+.12,y,0),.62,2.75,1.55,l2=.86)+pinacle((-w-.12,y,0),.62,2.75,1.55,l2=.86)
    # le premier étage, la nef
    O+=bloc_m(-2.32,2.32,-1.75,2.75,h1,1.95); z2=h1+1.95
    for x,y in((-2.32,-1.75),(2.32,-1.75),(2.32,2.75),(-2.32,2.75)): O+=pinacle((x,y,h1),.56,2.30,1.55,l2=.62)
    O+=[o for y in(-.85,.45,1.75) for o in baie(.36,1.12,p=(2.32+.19,y,h1+.52),a=G,mat=X.noire2)]+[]
    # le deuxième étage : la grande baie de façade
    O+=bloc_m(-1.36,1.36,-1.05,1.70,z2,1.95); z3=z2+1.95
    for x,y in((-1.36,-1.05),(1.36,-1.05),(1.36,1.70),(-1.36,1.70)): O+=pinacle((x,y,z2),.46,2.20,1.45,l2=.52)
    O+=fenetre_haute(.72,1.62,(0,-1.05-.19,z2+.12))+[o for y in(-.35,.95) for o in baie(.32,1.10,p=(1.36+.19,y,z2+.45),a=G,mat=X.noire2)]
    # la lanterne et la flèche
    O+=bloc_m(-.66,.66,-.32,.98,z3,1.30,False); z4=z3+1.30
    for x,y in((-.66,-.32),(.66,-.32),(.66,.98),(-.66,.98)): O+=pinacle((x,y,z3),.30,1.50,1.05,l2=.34)
    O+=baie(.40,.98,p=(0,-.32-.19,z3+.14),mat=X.noire2)+baie(.40,.98,p=(.66+.19,.33,z3+.14),a=G,mat=X.noire2)+fleche_m((0,.33,z4+.02),1.16,2.35,X.ardoise)
    # les arcs-boutants : des côtes de géant, cerclées de fer
    for s in(-1,1):
        for y,g in((-.85,0),(1.35,1)): O+=cote((s*(w+.02),y,3.05),(s*1.52,y+.02,z2+1.42),1.02,.135,(s*.62,0,.80),(.0,.30,.62,1.),(.20,.50,.82),X.os,.72)+[o for q in(.34,.50,.66) for o in os_long((s*(w+.02-(w-1.5)*q+.62*1.02*(1-abs(2*q-1)**2.3)),y,3.05+(z2+1.42-3.05)*q+.80*1.02*(1-abs(2*q-1)**2.3)-.08),(s*(w-.35-(w-1.6)*q),y,2.55+(z2+.55-2.55)*q),1.15,'femur',q*9)]
        O+=cote((s*2.62,-2.98,1.95),(s*1.50,-1.95,h1+1.62),.52,.105,(s*.30,-.65,.72),(.0,.5,1.),(.28,.76),X.os,.75)
    O+=cote((-.98,1.98+1.75,2.35),(-.55,1.85,z2+1.2),.6,.13,(0,.7,.7),(.0,.5,1.),(.3,),X.os,.8)
    # le porche : l'avant-corps, le portail, le grand crâne et ses pattes d'os
    y0=-4.12; O+=bloc_m(-1.34,1.34,y0,-2.7,0,2.92); O+=portail_(1.10,2.05,3,'vert',False,X.noire2,(0,y0-.20,.62),0,.17)+feu_lueur((0,y0-.75,1.35),26,.16,(.16,1.,.34))
    for s in(-1,1): O+=pinacle((s*1.42,y0+.02,0),.58,3.15,1.45,l2=.70)+blocs('socle',[((s*.98,y0-.42,.55),(.25,.24,.56),0),((s*.98,y0-.42,1.14),(.29,.28,.055),0)],X.noire2,.25,.07)+gisant((s*.98,y0-.42,1.19),1.52,-s*.10,'croise')
    zc=3.18; O+=crane_b((0,y0-.34,zc),1.16,0,.12)
    for s in(-1,1):
        for i,(xe,ze,fl,r) in enumerate(((1.12,3.18,.44,.075),(1.06,2.72,.36,.070),(.86,2.34,.24,.060))): O+=cote((s*.30,y0-.26,zc+.10-i*.20),(s*xe,y0-.34,ze),fl,r,(s*.30,-.42,.72),(.0,),pointe=.28)
    # le grand escalier, ses joues et leurs flammes
    O+=ici(marches(1.75,6,.62,.27,X.dalle,False),(0,y0-.30,0))
    for s in(-1,1): O+=blocs('joue',[((s*1.12,y0-.62,.36),(.20,.34,.37),0),((s*1.14,y0-1.25,.24),(.20,.30,.25),0),((s*1.15,y0-1.80,.13),(.21,.27,.15),0)],X.noire2,.25,.08)+vasque_m((s*1.15,y0-1.80,.28),.62,9,True,int(2+s))
    # les morts enchaînés au pied des murs, les tas de crânes
    for x,t,q,k in((-2.10,.04,'pend',1.62),(2.12,-.05,'prie',1.62)): O+=gisant((x,-3.42,.10),k,t,q)+[o for s in(-1,1) for o in chaine_m((x+s*.36,-3.16,1.62),(x+s*.20,-3.46,.86 if q=='pend' else 1.02),.05,.10,.015)]
    O+=gisant((w+.52,.25,.02),1.62,G,'assis')+tas_cranes((-2.75,-3.72,0),.46,9,.36,11)+tas_cranes((2.80,-3.70,0),.44,8,.36,12)+tas_cranes((w+.62,-1.55,0),.38,7,.34,13)+tas_cranes((-1.72,-3.95,0),.24,4,.30,14)
    # les bannières
    for x,l,hh,z,g in((-3.18,.52,1.60,1.74,21),(3.18,.52,1.60,1.74,22),(-2.12,.52,1.60,1.74,29),(2.12,.52,1.60,1.74,30)): O+=ici(banniere_m(l,hh,True,g),(x,-3.16,z))
    for y,g in((-1.92,23),(2.42,24)): O+=ici(banniere_m(.50,1.55,True,g),(w+.20,y,1.74),G)
    O+=ici(banniere_m(.60,2.15,True,25),(-1.52,-1.75-.26,z2+.42))+ici(banniere_m(.60,2.15,True,26),(1.52,-1.75-.26,z2+.42))+ici(banniere_m(.40,1.60,True,31),(-.86,-1.05-.24,z3-.02))+ici(banniere_m(.40,1.60,True,32),(.86,-1.05-.24,z3-.02))+ici(banniere_m(.46,1.60,True,27),(1.36+.24,.30,z3+.12),G)+ici(banniere_m(.60,1.85,True,28),(2.32+.26,-.20,z2+.22),G)+ici(banniere_m(.60,1.85,True,33),(2.32+.26,1.10,z2+.22),G)
    # le dos et le flanc gauche, qu'on voit en tournant autour
    def dos():
        Q=[o for x in(-1.15,1.15) for o in baie(.40,1.20,p=(x,2.75+.19,h1+.48),a=pi,mat=X.noire2)]+fenetre_haute(.66,1.50,(0,1.70+.19,z2+.12),pi)+baie(.40,.98,p=(0,.98+.19,z3+.14),a=pi,mat=X.noire2)+baie(.40,.98,p=(-.66-.19,.33,z3+.14),a=-G,mat=X.noire2)
        Q+=[o for y in(-.85,.45,1.75) for o in baie(.36,1.12,p=(-2.32-.19,y,h1+.52),a=-G,mat=X.noire2)]+[o for y in(-.35,.95) for o in baie(.32,1.10,p=(-1.36-.19,y,z2+.45),a=-G,mat=X.noire2)]
        for x,g in((-2.55,61),(-.95,62),(.95,63),(2.55,64)): Q+=ici(banniere_m(.52,1.55,True,g),(x,w+.22,1.74),pi)
        for y,g in((-1.92,65),(2.42,66)): Q+=ici(banniere_m(.50,1.55,True,g),(-w-.20,y,1.74),-G)
        for y,g in((-.20,67),(1.10,68)): Q+=ici(banniere_m(.60,1.85,True,g),(-2.32-.26,y,z2+.22),-G)
        return Q+ici(banniere_m(.46,1.60,True,69),(-1.36-.24,.30,z3+.12),-G)+gisant((1.75,w+.50,.05),1.62,pi,'pend')+tas_cranes((-1.75,w+.62,0),.44,9,.36,70)+tas_cranes((-w-.62,-1.2,0),.38,7,.34,71)
    O+=au_dos(4,dos)
    # le sol des morts
    O+=dalles_(lambda x,y:.95 if abs(x+.1*sin(y))<1.05 else .4 if abs(x)<1.55 else 0,-1.8,1.8,-7.1,-5.95,.56,.06)+rochers([(-4.35,-3.05,.52),(-4.55,-1.75,.40),(-4.6,.35,.46),(-4.5,2.45,.50),(-2.2,4.45,.44),(.8,4.5,.42),(4.55,-3.35,.46),(4.75,-.45,.32),(4.7,2.35,.42),(4.35,4.1,.48),(-3.45,-3.85,.32),(1.9,-4.35,.26)],12)
    O+=ronces((-4.45,-.75,0),1.7,5,41)+ronces((4.75,1.15,0),1.6,5,42)+ronces((-3.95,-3.75,0),1.2,4,43)+racines_mur(1.2,1.6,3,44,p=(w+.17,3.05,0),a=G)+racines_mur(.9,1.6,3,45,p=(-2.75,-3.14,0))
    O+=mousse_([(w+.25,-.2,.9,.16),(-1.9,-3.2,1.75,.16),(2.3,-3.2,1.72,.18),(2.45,.9,h1+1.9,.18),(w+.2,2.2,1.7,.2),(-.9,y0-.2,2.95,.16),(1.45,.4,z3,.15)])+ossements_sol([(-2.45,-4.75),(2.35,-5.05),(3.75,-4.35),(-3.55,-4.55),(5.15,-1.05),(5.05,1.95),(1.65,-6.15),(-1.75,-6.2)],7)
    return O+sol_mort(5.55,91,.82,lambda x,y:abs(x)<1.5 and y<-4.5,80)
def necropole(a=0.): graine(741); return ici(necropole_(),(0,.35,0),a)
PLANS_MORTS={'maison':(avec(crypte),*P2),'tour-guet':(avec(tour_os),13.6,14.8,5.4,11.0),'forge':(avec(forge),*P3),'centre-ville':(avec(necropole),17.4,17.0,8.2,10.9)}
