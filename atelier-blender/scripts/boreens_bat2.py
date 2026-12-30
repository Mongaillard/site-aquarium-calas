# boreens_bat2.py : les autres bâtiments des Boréens : caserne, tir à l'arc, écurie, atelier de siège, temple, moulin, camps, ferme et champs, chantiers.
# Même vocabulaire que boreens_bat.py (bois goudronné, bardeaux, tourbe, pierre sèche, entrelacs, neige par plaques) ; les outils communs sont dans boreens_outils.py
import boreens_bat as BB
from boreens_bat import *
from boreens_outils import _ruban,_bloc,_galbe,_poudre
# ======== le décor commun
def loc_(p,a,k=1.): R=M.Rotation(-a,3,'Z'); return lambda x,y:R@V((x-p[0],y-p[1],0))/k
def finit(O,r,g,nu=lambda x,y:0.,part=.60,ep=.10,seuil=.3,n=None,bord_=1.05):
    """le sol gelé, la neige tombée du ciel et les touffes du pourtour ; nu(x,y) : ce que les pas ont dégagé"""
    O+=solb(r,g); e=r*1.1; return O+neige_ciel(O,-e,e,-e,e,part,ep,g%29+3,.05 if r<5 else .055,neigeux(r,g,nu),lambda x,y:nu(x,y)*.8)+verdure(bord(r*.91,r*.91,n or int(r*9),.9,bord_,lambda x,y:nu(x,y)>seuil,g%37+5),.09,.21)
# ======== les armes et l'attirail
def acier():
    """l'acier des lames : à demi mat, pour rester clair sans le reflet du ciel"""
    if not hasattr(X,'acierb'): X.acierb=m_uni('acierb',(.50,.52,.56),.42,.35,.25,7); X.acier2=m_uni('acier2',(.115,.115,.125),.50,.55,.55,9); veille(X.acierb); veille(X.acier2)
    return X.acierb
def lame_(P,e,mat,bout=None):
    """une lame plate dans le plan XZ : le contour P (x, z, demi-épaisseur)"""
    n=len(P); return [objet('lame',[(x,-t,z) for x,z,t in P]+[(x,t,z) for x,z,t in P],[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)],mat,False)]
def hache_b(h=1.25,s=1.,deux=False):
    """une hache barbue, debout, le fer en haut, tranchant vers +X"""
    f=[(.02,-.30),(.10,-.29),(.19,-.36),(.31,-.52),(.385,-.40),(.415,-.24),(.400,-.09),(.345,.02),(.20,-.055),(.10,-.09),(.02,-.09)]; O=troncs_('manche',[((0,0,0),(0,0,h+.06*s),.030*s,.026*s)],X.boisc2,None,9,.03)
    fil=acier(); c=[(.02,-.30),(.10,-.29),(.19,-.36),(.285,-.485),(.335,-.38),(.355,-.24),(.345,-.11),(.310,-.015),(.20,-.055),(.10,-.09),(.02,-.09)]
    for k in((1,-1) if deux else (1,)): O+=lame_([(k*x*s,h+z*s,s*(.030*(1-x/.46)+.002)) for x,z in f],0,fil)+lame_([(k*x*s,h+z*s,s*(.040*(1-x/.46)+.006)) for x,z in c],0,X.acier2)
    return O+liens((0,0,h-.18*s),.034*s,2,e=.010*s)
def lance_b(h=2.25): return troncs_('manche',[((0,0,0),(0,0,h-.28),.024,.020)],X.boisc2,None,8,.03)+lame_([(.0,h-.34,.018),(.030,h-.30,.016),(.062,h-.20,.010),(.0,h+.06,.003),(-.062,h-.20,.010),(-.030,h-.30,.016)],0,acier())
def epee_b(h=1.0): return lame_([(-.035,.0,.010),(.035,.0,.010),(.030,h*.70,.008),(0,h*.80,.003),(-.030,h*.70,.008)],0,acier())+[boite('garde',-.13,.13,-.025,.025,-.05,.0,X.fer,.008),tube('poignee',[(0,0,-.05),(0,0,-.21)],.022,X.cuir,res=2)]+spheres([(0,0,-.24)],.042,X.fer,2)
def etendard_b(p,l=.85,h=1.95,H=2.62):
    """une bande tissée portée par sa perche, plantée dans la cour (face vers -Y)"""
    return ici(ici(bande_b(l,h),(0,-.08,H-.30))+troncs_('mat',[((0,0,0),(0,0,H+.04),.075,.062)],X.brun,None,11,.05,.16),p)
def ratelier_b(l,genre,h=1.12):
    """un râtelier le long de X, armes appuyées vers -Y : h hache, l lance, e épée, b bouclier"""
    O=madriers('pied',[((k*l/2,.0,0),(k*l/2,.0,h+.14),.11,.11) for k in(-1,1)]+[((k*l/2,-.42,.05),(k*l/2,.30,.05),.12,.10) for k in(-1,1)]+[((-l/2-.10,-.03,z),(l/2+.10,-.03,z),.09,.085) for z in(h*.42,h)],X.brun,.015); m=len(genre)
    for i,g in enumerate(genre):
        x=-l/2+.10+(l-.20)*(i+.5)/m; pen=-.20+U(-.02,.02); q={'h':lambda:ici(hache_b(U(1.18,1.30)),(0,0,0),U(-.35,.35)),'l':lambda:lance_b(U(2.05,2.35)),'e':lambda:ici(epee_b(1.1),(0,0,.26))}[g](); O+=ici(penche(q,(0,0,0),'X',pen),(x,-.34,.02))
    return O
def gerbe_(p,prof,n=220,l=.24,e=.011,mat=None):
    """des brins couchés sur un corps de révolution : prof, une liste de (rayon, hauteur)"""
    g=hasard(); R,H_=np.array(prof).T; z=g.uniform(H_[0],H_[-1],n); a=g.uniform(0,tau,n); q=lambda z_:np.interp(z_,H_,R); vs=[]
    for zi,ai in zip(z,a):
        z1=zi-l*float(g.uniform(.6,1.1)); b=ai+float(g.normal())*.12; r0,r1=q(zi)+.004,q(max(z1,H_[0]))+float(g.uniform(.01,.06)); w=e/max(.05,r0); vs+=[(r0*cos(ai-w),r0*sin(ai-w),zi),(r0*cos(ai+w),r0*sin(ai+w),zi),(r1*cos(b),r1*sin(b),z1)]
    return ici([objet('paille',vs,[(3*i,3*i+1,3*i+2) for i in range(n)],mat or X.paille_,False)],p)
def mannequin_b(p,a=0,arme=True,g=0):
    """l'homme de paille : un pieu, une traverse, le corps ficelé, un vieux casque, un bouclier"""
    O=troncs_('pieu',[((0,0,0),(0,0,1.62),.075,.065),((-.60,0,1.28),(.60,0,1.32),.050,.045)],X.pieu)+[rond('paille',(0,0,.62),[(.10,0),(.215,.06),(.235,.30),(.255,.58),(.225,.76),(.10,.84)],X.paille_,16),rond('paille',(0,0,1.50),[(.09,0),(.15,.06),(.165,.17),(.10,.29),(.001,.32)],X.paille_,14)]
    O+=gerbe_((0,0,.62),[(.10,0),(.215,.06),(.235,.30),(.255,.58),(.225,.76),(.10,.84)],420,.26)+gerbe_((0,0,1.50),[(.09,-.1),(.15,.06),(.165,.17),(.10,.29)],90,.16)+liens((0,0,.78),.232,3)+liens((0,0,1.18),.262,3)+liens((0,0,1.47),.125,3)
    O+=[rond('casque',(0,0,1.665),[(.185,0),(.180,.07),(.135,.17),(.05,.225),(.001,.235)],X.fer,18),boite('nasal',-.022,.022,-.205,-.165,1.54,1.70,X.ferclair,.006),tube('cerne',[(.186*cos(tau*i/18),.186*sin(tau*i/18),1.675) for i in range(18)],.018,X.ferclair,True,2)]
    if arme: O+=bouclier_b((-.52,-.05,1.18),.37,0,0,g)+ici(penche(hache_b(.95,.9),(0,0,0),'X',.30),(.56,.06,.92))
    return ici(O,p,a)
def arc_b(h=1.75,e=1.):
    """un grand arc d'if, debout, la corde vers -X"""
    P=[(.02,0),(.10,.05),(.205,.20),(.265,.36),(.285,.50),(.265,.64),(.205,.80),(.10,.95),(.02,1.0)]; return [tube('arcb',[(x*h/1.75-.05,0,z*h) for x,z in P],lambda q:e*(.018+.024*sin(pi*q)),X.taille,res=3),tube('poignee',[(.232*h/1.75,0,h*.45),(.232*h/1.75,0,h*.55)],.050*e,X.cuir,res=3),tube('corde',[(-.03,0,.01),(-.03,0,h-.01)],.010,X.lin,res=1)]
def fleche_b(p,q):
    """une flèche de p (la pointe) à q (l'empennage)"""
    p,q=V(p),V(q); u=(q-p).normalized(); w=u.cross(Z).normalized() if abs(u.z)<.95 else V((1,0,0)); n=u.cross(w); L_=(q-p).length; O=[tube('fut',[p,q],.013,X.boisc2,res=1)]
    for d in(w,-w*.5+n*.87,-w*.5-n*.87): O.append(objet('plume',[q-u*.26,q-u*.20+d*.055,q-u*.02+d*.060,q-u*.0],[(0,1,2,3)],X.lin,False))
    return O
def carquois_b(p,n=8,pen=.12):
    O=[rond('carquois',(0,0,0),[(.10,0),(.115,.03),(.135,.52),(.145,.54),(.145,.58),(.12,.58)],X.cuir,14)]+[tube('cerne',[(r*cos(tau*i/14),r*sin(tau*i/14),z) for i in range(14)],.014,X.brode,True,2) for r,z in((.120,.10),(.138,.46))]
    for i in range(n): a=tau*i/n+U(-.2,.2); O+=fleche_b((.04*cos(a),.04*sin(a),.10),(.09*cos(a),.09*sin(a),U(.80,.92)))
    return ici(penche(O,(0,0,0),'X',pen),p,U(0,6))
def cible_b(p,r=.62,a=0,fl=3):
    """une cible de paille : une tresse roulée en colimaçon, les cernes teints aux couleurs du camp, sur son trépied (face vers -Y)"""
    e=r/8; O=[cyl('fond',(0,0,0),r*.97,r*.97,.10,X.paille_,28)]
    for i in range(8): q=e*(i+.5); m=(X.creme_,X.bleui,X.bleui,X.creme_,X.creme_,X.bleui,X.bleui,X.paille_)[i]; O.append(tube('paille',[(q*cos(tau*j/36)*(1+.012*sin(j*5+i)),q*sin(tau*j/36)*(1+.012*cos(j*4+i)),.10+.004*(i%2)) for j in range(36)],e*.60,m,True,2))
    O+=[tube('lien',[((r*.90)*cos(b),(r*.90)*sin(b),.155),(r*1.04*cos(b),r*1.04*sin(b),.09),(r*1.04*cos(b),r*1.04*sin(b),.0)],.016,X.corde,res=1) for b in np.arange(0,tau,tau/14)]; z=r+.52; O=ici(penche(O,(0,0,0),'X',G-.14),(0,-.02,z))
    for k in range(fl): b,q=U(0,tau),r*U(.10,.72); c=V((q*cos(b),-.14,z+q*sin(b))); O+=fleche_b(c,c+V((U(-.06,.06),-.62,U(.03,.12))))
    return ici(O+troncs_('pied',[((k*r*.80,-.10,0),(k*r*.18,.10,z+r+.12),.050,.042) for k in(-1,1)]+[((0,.72,0),(0,.12,z+r*.9),.050,.042),((-r*.95,-.05,z-r*.99),(r*.95,-.05,z-r*.99),.045,.042)],X.pieu),p,a)
def banc_b(l=1.3): return madriers('dessus',[((-l/2,0,.46),(l/2,0,.46),.30,.09)],X.boisc2,.02)+madriers('pied',[((k*l*.36,-.10,0),(k*l*.33,-.06,.43),.09,.09) for k in(-1,1)]+[((k*l*.36,.10,0),(k*l*.33,.06,.43),.09,.09) for k in(-1,1)],X.brun,.012)
def foin_b(p,r=.55,h=.6): return [rond('foin',p,[(r*1.02,0),(r*1.05,h*.15),(r*.88,h*.48),(r*.52,h*.82),(.001,h)],X.paille_,18)]+[brins(46,r*q,h*.42,1.3,X.paille_,.022,.9,(p[0],p[1],p[2]+h*z)) for q,z in((.95,.05),(.80,.36),(.45,.66))]
def cloture_b(P,h=1.02,n=3,r=.080,pas=1.15):
    """une barrière de rondins : poteaux appointés, lisses liées"""
    Q=[V((*q,0)) for q in P]; B=[]; L_=[]; T_=[]
    for i,(a,b) in enumerate(zip(Q,Q[1:])):
        m=max(1,round((b-a).length/pas)); u=(b-a).normalized(); w=V((u.y,-u.x,0))*r; B+=[(a.lerp(b,j/m),a.lerp(b,j/m)+Z*(h*U(1.10,1.24)),r,r*.92) for j in range(m+(i==len(Q)-2))]
        for k in range(n): z=h*(.26+.68*k/max(1,n-1)); L_.append((a-u*.14+w*(1.2)+Z*(z+U(-.03,.03)),b+u*.14+w*1.2+Z*(z+U(-.03,.03)),r*.72,r*.62)); T_+=[x for j in range(m+1) if j%2==i%2 for x in liens(a.lerp(b,j/m)+Z*z+w*.5,r*1.75,2,(u.x,u.y,0),.014)] if k==n-1 else []
    return troncs_('poteau',B,X.pieu,X.boisc2,10,.05,.16)+troncs_('lisse',L_,X.tronc)+T_
# ======== les corps de bâtiment
def faite_b(x,ya,yb,zt,r=.066):
    """la perche qui tient les mottes au faîte d'un toit d'herbe (le long de Y), un filet de neige dessus"""
    return troncs_('faite',[((x,ya,zt+.27),(x,yb,zt+.27),r,r*.92)],X.pieu)+neige_fil([(x,ya+.12,zt+.27+r),(x,yb-.12,zt+.27+r)],.07,.05,.6,x+yb)
def salle_b(x0,x1,y0,y1,zp,h,couv='bardeau',neige=(.26,.26),g=0,deb=.32,av=.42,socle=.55,pas=1.55,mur=None,murs=(1,1),tete=1.1,croix=0.,trou=None,sens=3,rive=.36,arriere=False,poteaux=True):
    """une salle de bois, faîte le long de Y : socle de moellons, planches debout, poteaux, sablières, pignons, toit, tête de proue à l'avant ; murs : lesquels des longs murs (-X, +X) sont fermés"""
    O=[]; L_=(y1-y0)/2; m=(y0+y1)/2; c=(x0+x1)/2; mur=mur or X.planche; zs=zp-.21*h/((x1-x0)/2)-.14; n=max(1,round((y1-y0)/pas))
    for i,(s,x) in enumerate(((-1,x0),(1,x1))):
        M_=madriers('sabliere',[((-L_-.18,-.12,zs),(L_+.18,-.12,zs),.17,.19)],X.brun,.02)
        if murs[i]: M_+=mur_pierre((-L_,0),(L_,0),socle,.20,.46,.28)+bardage(-L_,L_,socle-.04,zp,.05,.24,mur)+madriers('lisse',[((-L_-.05,-.10,socle+.07),(L_+.05,-.10,socle+.07),.13,.13)],X.brun,.018)
        O+=ici(M_,(x,m,0),s*G)
        if poteaux: O+=[o for j in range(n+1) for o in pile_pierre((x+s*.08,y0+(y1-y0)*j/n,0),.42,socle+.10,.36,.28,False)+troncs_('poteau',[((x+s*.08,y0+(y1-y0)*j/n,socle+.06),(x+s*.08,y0+(y1-y0)*j/n,zs),.125,.112)],X.brun)]
    if trou is not False: O+=pignon_b(x0,x1,zp,h,y0,trou,.21,X.sombre_)
    O+=dos(pignon_b(-(x1-x0)/2,(x1-x0)/2,zp,h,0,None,.22,X.sombre_),c,y1)+toit_b(x0,x1,y0,y1,zp,h,deb,av,couv,neige,g,rive,True,arriere,croix,sens=sens)
    if tete: O+=dragon((c,y0-av,zp+h+.02),tete,0)
    return O
# ======== la caserne
def caserne_():
    O=[]; cx,cy=-.25,2.15; w,L_=1.85,3.95; zp,h=2.85,2.10; f=cy-w
    # la salle d'armes : le long mur au soleil, la tête de proue au bout de droite
    O+=ici(salle_b(-w,w,-L_,L_,zp,h,'bardeau',(.26,.26),71,.30,.42,.55,1.58,X.sombre_,tete=1.25,arriere=True),(cx,cy,0),G)+ici(dragon((0,0,0),.95,pi,medaillon=False),(cx-L_-.42,cy,zp+h+.02),G)
    O+=ici(madriers('traverse',[((-w-.05,-.12,zp-.06),(w+.05,-.12,zp-.06),.20,.20),((-1.0,-.10,zp+.92),(1.0,-.10,zp+.92),.16,.17)],X.brun,.02)+ici(banniere_b(1.25,2.30),(0,-.27,zp+.86))+[o for k in(-1,1) for o in bouclier_b((k*1.18,-.06,1.52),.45,g=k)],(cx+L_,cy,0),G)
    # le porche : deux poteaux sculptés, son pignon, les haches croisées, la porte
    px=cx-.10; y0=f-1.38; O+=toit_b(px-1.18,px+1.18,y0,f+1.05,2.95,1.42,.30,.36,'bardeau',(.26,.26),73,.36,True,False,sens=3)
    O+=[o for k in(-1,1) for o in pile_pierre((px+k*1.10,y0+.06,0),.52,.40,.46,.24,False)+poteau_sculpte((px+k*1.10,y0+.06,.38),2.48,.31,((0,-1,0),(k,0,0)),.34,.26,True,2,.50)+madriers('jambe',[((px+k*1.02,y0+.06,2.10),(px+k*.55,y0+.06,2.72),.13,.12,(0,1,0))],X.brun,.015)]
    O+=madriers('traverse',[((px-1.36,y0+.05,2.86),(px+1.36,y0+.05,2.86),.21,.21)]+[((px+k*1.10,y0,2.84),(px+k*1.10,f+.1,2.84),.17,.17) for k in(-1,1)],X.brun,.022)+pignon_b(px-1.10,px+1.10,2.95,1.35,y0+.14,None,.20,X.planche,2.95)
    for k in(-1,1): O+=ici(penche(ici(hache_b(3.05,2.1),(0,0,-1.55),0 if k>0 else pi),(0,0,0),'Y',k*.70),(px,y0-.60-.12*(k>0),4.14))
    O+=liens((px,y0-.62,4.12),.13,4,(0,1,0),.03)+bouclier_b((px,y0-.10,3.36),.40,g=1)+ici(bande_b(1.86,.44,True),(px,y0-.08,2.74))+ici(porte_b(1.50,2.36,.08,False),(px,f-.06,.10))+madriers('jambage',[((px+k*.86,f-.14,.05),(px+k*.86,f-.14,2.60),.18,.18) for k in(-1,1)]+[((px-1.0,f-.14,2.58),(px+1.0,f-.14,2.58),.18,.20)],X.brun,.02)
    O+=blocs('marche',[((px+x,f-.45-.42*j,.05-.02*j),(.36,.205,.075),0) for j in range(4) for x in(-.74,0,.74)],X.dalle,.3,.08)
    # la rangée de boucliers sous l'égout, la lisse qui les porte, les fenêtres
    X_=[cx-L_+.46,cx-L_+1.34,cx-L_+2.22]; X2=[px+1.80,px+2.68,px+3.56]; O+=madriers('lisse',[((a,f-.21,1.86),(b,f-.21,1.86),.09,.10) for a,b in((cx-L_-.1,px-1.35),(px+1.35,cx+L_+.05))],X.brun,.012)
    O+=[o for i,x in enumerate(X_+X2) for o in bouclier_b((x,f-.19,1.40),.46,0,-.06,i)]
    return O
def caserne(a=-6*pi/180):
    """la salle d'armes : boucliers en rangée, haches croisées au porche, râteliers, enclos du duel et homme de paille"""
    graine(651); r=5.75; p=(-.05,.30,0); O=ici(caserne_(),p,a); L=loc_(p,a); A_=[]
    # l'enclos du duel : quatre coudriers, une corde, l'homme de paille
    ex,ey,e=-.35,-3.05,1.18; C=[(ex-e,ey-e*.95),(ex+e,ey-e*.95),(ex+e,ey+e*.80),(ex-e,ey+e*.80)]; A_+=pieux_b([(x,y,1.12,U(-.03,.03),U(-.03,.03)) for x,y in C],.075)+[tube('cordage',[V((*C[i],z))*(1-t)+V((*C[(i+1)%4],z))*t-Z*.12*sin(pi*t) for t in np.linspace(0,1,9)],.022,X.corde,res=2) for i in(0,1,3) for z in(.92,)]
    A_+=mannequin_b((ex-.05,ey-.05,0),-.10)+mannequin_b((2.15,-2.75,0),.20,True,1)+ici(ratelier_b(2.0,'hhhhh'),(-3.55,-1.55,0),.30)+ici(ratelier_b(1.7,'llllll'),(3.95,-1.95,0),.45)
    A_+=meule_b((-3.45,-3.35,0),.5)+ici(banc_b(1.4),(1.85,-1.05,0),.05)+tonneau_b((-1.95,-.95,0),.25,.64)+[o for i in range(5) for o in ici(penche(epee_b(1.05),(0,0,0),'X',U(-.12,.12)),(-1.95+.13*cos(i*1.3),-.95+.13*sin(i*1.3),.98),U(0,3))]
    A_+=pieux_b([(-5.0+.03*i,-1.9+.36*i,U(1.55,2.0),U(-.05,.05),U(-.04,.04)) for i in range(13)]+[(4.75,-.15+.36*i,U(1.5,1.9),U(-.05,.05),U(-.04,.04)) for i in range(4)],.115)
    A_+=etendard_b((-4.35,-3.62,0),.95,2.15,2.80)+ici(tapis_b((0,0,0),1.25,.60),(ex+.05,ey-e*.95-.02,.80))+ici(tapis_b((0,0,0),1.05,.56),(ex+e+.02,ey-.12,.80),G)+mat_b((4.75,2.95,0),5.4,1.80,.84,a)
    A_+=rochers([(-4.9,-2.6,.30),(-5.05,2.95,.36),(4.85,-1.85,.30),(2.35,-4.35,.26),(-2.5,-4.55,.28),(4.95,1.7,.30),(-1.7,4.75,.34),(2.1,4.75,.34)],11)+touffes([(-4.0,-4.1),(1.5,-4.55),(4.3,-3.2),(-5.2,-.6),(5.2,.7),(-3.0,-2.45),(.9,-1.35),(4.0,4.4)],.40,22)
    nu=lambda x,y:(lambda q:.95 if (abs(q.x-ex)<e+.1 and abs(q.y-ey)<e+.15) else .85 if abs(q.x+.35)<.75 and q.y<.4 else 0)(L(x,y)); A_+=dalles_(lambda x,y:.85 if abs(x+.35)<.70 else 0,-1.2,.5,-1.75,-.55,.46)
    O+=ici(A_,p,a); return finit(O,r,65,nu,.56)
# ======== le tir à l'arc
def archerie_():
    O=[]
    # l'abri aux cibles : un long toit bas, ouvert devant, bourré de paille
    x0,x1,y0,y1=-4.55,.85,1.75,3.75; m=(x0+x1)/2; zp,h=2.45,1.30; O+=ici(toit_b(-1.0,1.0,-(x1-x0)/2,(x1-x0)/2,zp,h,.30,.34,'bardeau',(.26,.26),81,.34,True,True,sens=2),(m,(y0+y1)/2,0),G)
    for i in range(5):
        x=x0+.10+(x1-x0-.20)*i/4; O+=pile_pierre((x,y0+.05,0),.42,.34,.38,.24,False)+troncs_('poteau',[((x,y0+.05,.30),(x,y0+.05,zp-.20),.115,.105),((x,y1-.05,0),(x,y1-.05,zp-.2),.115,.105)],X.brun)+liens((x,y0+.05,1.95),.115,3)
    O+=madriers('sabliere',[((x0-.30,y,zp-.26),(x1+.30,y,zp-.26),.17,.17) for y in(y0+.05,y1-.05)]+[((x,y0,zp-.42),(x,y1,zp-.42),.14,.15) for x in(x0+.10,m,x1-.10)],X.brun,.02)+dos(bardage(-(x1-x0)/2,(x1-x0)/2,.05,zp-.3,0,.24,X.planche),m,y1)
    O+=[o for i in range(6) for z in(0,1) for o in ici(botte((0,0,0),0,1.35),(x0+.62+.84*i+U(-.05,.05),y1-.62,.02+.47*z),U(-.08,.08))]+foin_b((x0+.9,y0+.9,0),.50,.42)
    # la loge de l'archer : pignon au soleil, l'arc géant sous la tête de proue
    a,b,f,g_=1.75,4.45,-.45,3.55; c=(a+b)/2; zp,h=2.75,2.05; O+=salle_b(a,b,f,g_,zp,h,'bardeau',(.26,.26),83,.32,.46,.55,1.30,X.planche,tete=1.0,trou=(c,.72,2.52)); O+=[boite('nuit',a+.1,b-.1,f+.10,f+.16,0,2.7,X.creux,0)]+ici(porte_b(1.34,2.34,.08,False),(c,f+.02,.05))
    O+=madriers('jambage',[((c+k*.80,f-.10,0),(c+k*.80,f-.10,2.52),.18,.17) for k in(-1,1)]+[((a-.10,f-.14,2.58),(b+.10,f-.14,2.58),.19,.20)],X.brun,.022)
    O+=ici(penche(ici(arc_b(2.85,1.7),(0,0,-1.425)),(0,0,0),'Y',-G),(c,f-.62,3.02))+[o for o in fleche_b((c,f-.66,4.35),(c,f-.66,2.35))]
    O+=ici(bande_b(.60,1.80),(a+.12,f-.18,2.44))+ici(bande_b(.60,1.80),(b-.12,f-.18,2.44))+ici(bande_b(.74,1.50),(b+.10,1.50,2.22),G)+[o for y in(.62,2.38) for o in ici(bouclier_b((0,-.10,1.32),.42,g=int(y)),(b,y,0),G)]
    return O
def archerie(a=-6*pi/180):
    """le champ de tir : cibles de paille sous leur abri, l'arc géant au pignon, les arcs pendus à leur portique"""
    graine(652); r=5.75; p=(.05,.20,0); O=ici(archerie_(),p,a); L=loc_(p,a); A_=[]
    for i,(x,R) in enumerate(((-3.75,.70),(-1.85,.76),(.05,.68))): A_+=cible_b((x,1.02,0),R,(-.04,.02,.05)[i],(3,4,2)[i])
    # les couloirs : rondins couchés, la ligne du tireur, les arcs au portique, les carquois
    A_+=troncs_('ligne',[((-4.75,-2.75,.09),(.95,-2.85,.09),.095,.085)],X.tronc)+pieux_b([(-4.75,-2.72,.55,0,0),(.98,-2.85,.55,0,0),(-2.85,-2.55,.50,0,0),(-.95,-2.62,.50,0,0)],.07)
    A_+=[o for x in(-3.80,-1.95) for o in carquois_b((x,-3.10,0),8)]+ici(penche(arc_b(1.65),(0,0,0),'X',-.10),(-2.95,-2.98,.02),.5)+fleche_b((-3.2,-.55,.02),(-3.1,-1.05,.42))+fleche_b((-1.1,-.15,.02),(-1.2,-.68,.40))+fleche_b((-.3,-1.35,.02),(-.2,-1.88,.44))
    q=(2.95,-2.95); A_+=troncs_('portique',[((q[0]+k*1.42,q[1],0),(q[0]+k*1.36,q[1],2.38),.095,.080) for k in(-1,1)]+[((q[0]-1.75,q[1],2.20),(q[0]+1.75,q[1],2.24),.078,.070)]+[((q[0]+k*1.40,q[1]+.62,0),(q[0]+k*1.36,q[1]+.05,1.55),.060,.052) for k in(-1,1)],X.pieu)+[o for k in(-1,1) for o in liens((q[0]+k*1.36,q[1],2.21),.105,3)]
    for i in range(5): x=q[0]-1.02+.52*i; A_+=ici(penche(arc_b(1.62),(0,0,0),'Y',U(-.04,.04)),(x,q[1]-.02,.42),U(-.25,.25))+[tube('corde',[(x-.02,q[1],2.02),(x,q[1],2.22)],.014,X.corde,res=1)]
    A_+=carquois_b((q[0]+1.05,q[1]-.55,0),9)+tonneau_b((1.35,-1.35,0),.24,.60)+[o for i in range(9) for o in fleche_b((1.35+.05*cos(i*2.1),-1.35+.05*sin(i*2.1),.1),(1.35+.16*cos(i*2.1),-1.35+.16*sin(i*2.1),1.12+.05*(i%3)))]+ici(banc_b(1.2),(2.15,-1.75,0),.1)
    A_+=pieux_b([(-5.15,-1.6+.38*i,U(1.0,1.35),U(-.05,.05),U(-.04,.04)) for i in range(8)],.10)+mat_b((1.25,3.95,0),5.6,1.55,.72,a)
    A_+=rochers([(-5.0,-2.6,.30),(-5.25,2.4,.34),(5.05,-1.55,.30),(4.6,-3.7,.26),(-.9,-4.35,.28),(5.05,1.5,.30),(-3.1,4.55,.34),(3.1,4.45,.34)],13)+touffes([(-4.4,-3.6),(1.5,-4.35),(4.9,-2.7),(-5.3,.9),(5.2,.4),(-2.4,-4.2),(.9,-.4),(4.7,3.6),(-4.95,.2)],.40,22)
    A_+=etendard_b((-4.55,-3.30,0),.90,2.05,2.70)
    nu=lambda x,y:(lambda q_:.9 if -4.6<q_.x<.9 and -2.6<q_.y<1.6 and abs(sin((q_.x+4.7)*1.654))>.35 else .75 if abs(q_.x-3.1)<.75 and -2.4<q_.y<-.3 else 0)(L(x,y)); A_+=dalles_(lambda x,y:.8 if abs(x-3.1)<.70 else 0,2.3,3.9,-2.0,-.55,.46)
    O+=ici(A_,p,a); return finit(O,r,66,nu,.56)
# ======== les bêtes : les corps sculptés des troupes (betes_corps.py, boreens_corps.py), figés, au poil court
_BE={}
def st_(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def m_poil_b():
    m,t,p=nt('poilb'); a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='robe'; k=mixc(t,plage(t,bruit(t,13,4).outputs[0],.40,.64,0,.42),a.outputs['Color'],(.05,.036,.026)); L(t,creuse(t,k,.20,.55,(.03,.022,.016)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.85; p.inputs['Specular IOR Level'].default_value=.2; return m
def _corps_b(nom):
    """le maillage d'une bête et sa robe ; la peau d'abord, puis des mèches couchées dans le sens du poil"""
    if nom in _BE: return _BE[nom]
    import betes_corps as BC, cheval_corps as CC, boreens_corps as BK
    if nom=='renne': CC.RELIEFS=BC.RELIEFS_CERF; P,F=CC.maille(BC.sculpte_cerf(True,.018))
    else: CC.RELIEFS=[]; P,F=CC.maille(BK.sculpte_ours(.022))
    n=np.zeros_like(P); f=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); [np.add.at(n,F[:,i],f) for i in range(3)]; n/=np.maximum(1e-9,np.linalg.norm(n,axis=1,keepdims=True)); s,z=-P[:,1],P[:,2]
    if nom=='renne':
        C=np.tile((.205,.142,.094),(len(P),1)).astype(float); mel=lambda k,c: C.__setitem__(slice(None),C*(1-np.clip(k,0,1)[:,None])+np.array(c)*np.clip(k,0,1)[:,None]); cou=st_(s+z*.50,1.02,1.18)*(1-st_(s+z*.32,1.42,1.52))
        mel(1-st_(z,.45,.95),(.085,.060,.044)); mel(cou,(.60,.535,.44)); mel(st_(-n[:,2],.3,.8)*st_(z,.8,.95)*.7,(.52,.46,.37)); mel(st_(-s,.52,.62)*st_(z,1.0,1.15),(.62,.56,.47)); mel(1-st_(z,.16,.24),(.40,.35,.28)); mel(st_(s,1.02,1.12),(.10,.075,.058))
        # la tête portée bas, comme les rennes
        w=st_(s+z*.35,.92,1.25)*(z>.95); th=-.62*w; s0,z0=.44,1.30; ds,dz=s-s0,z-z0; s,z=s0+ds*np.cos(th)-dz*np.sin(th),z0+ds*np.sin(th)+dz*np.cos(th); P=np.stack([P[:,0]*(1+.22*cou),-s,z],1)
    else:
        C=np.tile((.62,.545,.42),(len(P),1)).astype(float); k=(1-st_(z,.10,.55))[:,None]*.35; C[:]=C*(1-k)+np.array((.42,.33,.23))*k; k=(st_(-n[:,2],.2,.8)*.45)[:,None]; C[:]=C*(1-k)+np.array((.45,.37,.27))*k
    r=np.random.default_rng(77); ar=np.linalg.norm(f,axis=1); m=9000; i=r.choice(len(F),m,p=ar/ar.sum()); b=r.dirichlet((1,1,1),m); q=(P[F[i]]*b[...,None]).sum(1); u=(n[F[i]]*b[...,None]).sum(1); c=(C[F[i]]*b[...,None]).sum(1)*r.uniform(.72,1.25,(m,1)); d=np.stack([0*q[:,0],np.ones(m)*.8,-.75*np.ones(m)],1)+u*.55+r.normal(size=(m,3))*.18; d/=np.linalg.norm(d,axis=1,keepdims=True); w=np.cross(d,u); w/=np.maximum(1e-6,np.linalg.norm(w,axis=1,keepdims=True)); lg=((.050 if nom=='renne' else .085)*r.uniform(.6,1.3,m)*np.clip((q[:,2]-.12)/.5,.25,1))[:,None]
    H_=np.stack([q-w*.010-u*.004,q+w*.010-u*.004,q+d*lg],1).reshape(-1,3); _BE[nom]=(P,F,C,H_,np.repeat(c,3,0)); return _BE[nom]
def bete_b(nom,p,a=0,s=1.):
    """renne ou ours, debout, tourné vers -Y"""
    if not hasattr(X,'poilb'): X.poilb=m_poil_b(); veille(X.poilb)
    P,F,C,H_,CH=_corps_b(nom); O=[]
    for no,vs,fs,c in(('pelage',P,F.tolist(),C),('mechesb',H_,[(3*i,3*i+1,3*i+2) for i in range(len(H_)//3)],CH)):
        o=objet(no,vs.tolist(),fs,X.poilb,no=='pelage'); at=o.data.attributes.new('robe','FLOAT_COLOR','POINT'); at.data.foreach_set('color',np.c_[c,np.ones(len(c))].astype(np.float32).ravel()); O.append(o)
    if nom=='renne':
        t=P[P[:,1]<P[:,1].min()+.02].mean(0); i=np.argmax(np.where(P[:,1]<-.55,P[:,2],0)); h=P[i]; O+=ici(ramure((0,.02,-.02),.70),(0,h[1],h[2]))+[tube('oreille',[(k*.05,h[1]+.02,h[2]-.04),(k*.16,h[1]+.07,h[2]-.01),(k*.23,h[1]+.09,h[2]-.03)],lambda u:.010+.030*sin(pi*min(1,u*1.05)),X.laine,res=2) for k in(-1,1)]
        O+=[tube('collier',[(.150*cos(b),-.60+.10*sin(b),1.33+.185*sin(b)) for b in np.arange(0,tau,tau/20)],.036,X.drap,True,3)]+spheres([(k*.072,h[1]-.13,h[2]-.10) for k in(-1,1)],.020,X.noir,2)
    else:
        i=np.argmax(np.where(P[:,1]<-.80,P[:,2],0)); h=P[i]; O+=[tube('oreille',[(k*.13,h[1]+.10,h[2]-.05),(k*.175,h[1]+.10,h[2]+.075)],lambda u:.062*(1-.35*u),X.laine,res=3) for k in(-1,1)]; g=P[np.argmin(P[:,1])]; O+=spheres([(0,g[1]+.02,g[2]+.02)],.058,X.noir,3)+spheres([(k*.105,h[1]-.24,h[2]-.115) for k in(-1,1)],.024,X.noir,2)
        O+=[tube('griffe',[(k*.265+e,-y0,.05),(k*.265+e,-y0-.09,.012)],lambda u:.020*(1-u)+.003,X.noir,res=1) for k in(-1,1) for y0 in(.70,-.44) for e in(-.10,-.05,0,.05,.10)]
    return ici(O,p,a,s)
def ramure(p,s=1.,a=0,mat=None):
    """une paire de bois de renne : la perche en C, l'andouiller de fer, la paume"""
    mat=mat or X.osse; O=[]
    for k in(-1,1):
        q=lambda *P:[(k*x,-f,z) for x,f,z in P]; O.append(tube('bois',q((.03,0,0),(.15,-.16,.20),(.31,-.34,.50),(.42,-.32,.84),(.43,-.10,1.12),(.36,.14,1.28)),lambda u:.046*(1-.55*u),mat,res=3))
        for P,r in((((.05,.0,.05),(.05,.20,.13),(.04,.40,.16),(.02,.48,.27)),.032),(((.14,-.13,.17),(.20,.12,.38),(.22,.26,.54)),.030),(((.36,-.36,.62),(.44,-.54,.76)),.026),(((.43,-.22,1.00),(.48,-.28,1.28)),.026),(((.41,-.02,1.18),(.44,-.06,1.46)),.026),(((.37,.12,1.27),(.36,.10,1.52)),.024),(((.36,.14,1.28),(.30,.34,1.38)),.022)): O.append(tube('bois',q(*P),lambda u,r=r:r*(1-.72*u),mat,res=2))
    return ici(O,p,a,s)
def tapis_b(p,l=.8,h=.62,a=0,motif=True):
    """un tapis de selle jeté sur une lisse (en p, le long de X) : un pan de chaque côté"""
    f0=U(0,6); P=lambda u,v:((u-.5)*l*(1+.02*sin(v*9+f0)),(-.075-.03*sin(u*7+f0)*abs(v-.5)*2 if v<.5 else .075+.03*sin(u*6+f0)*abs(v-.5)*2)*min(1,abs(v-.5)*14),.075-max(0,abs(v-.5)*2-.05)*h*(1 if v<.5 else .8)); O=[etoffe('bannb',P,10,26)]
    O.append(_ruban('galon',[([V(P(u,v))+V((0,-.016,0)) for v in np.linspace(.02,.42,14)],False) for u in(.07,.93)]+[([V(P(u,.03))+V((0,-.016,0)) for u in np.linspace(.04,.96,12)],False)],.040,.010,X.brode,(0,-1,0)))
    if motif: O+=tresse((-l*.36,-.115,-h*.52),(l*.36,-.115,-h*.52),(0,-1,0),h*.36,2,h*.95,h*.055,X.brode,False)
    return ici(O,p,a)
def auge_b(p,a=0,l=1.9,r=.34,plein='glace'):
    """un tronc creusé : l'abreuvoir pris dans la glace"""
    n=12; vs=[];fl=[]; Tt=[pi+pi*i/n for i in range(n+1)]; pr=[(r*cos(t),r*sin(t)) for t in Tt]+[(r*.74*cos(t),r*.74*sin(t)) for t in reversed(Tt)]; m=len(pr); fs=[]
    for j,x in enumerate((-l/2,-l/2+.001,l/2-.001,l/2)): vs+=[(x,y,z+r+.10) for y,z in pr]; fl+=[(x+7,y,z) for y,z in pr]
    fs=[(j*m+i,j*m+(i+1)%m,(j+1)*m+(i+1)%m,(j+1)*m+i) for j in range(3) for i in range(m)]; O=[_bloc('auge',vs,fs,fl,[X.tronc])]+[_bloc('auge',[(k*(l/2-e),y,z+r+.10) for e in(0,.10) for y,z in pr[:n+1]],[tuple(range(n+1)),tuple(range(2*n+1,n,-1)),(0,n,2*n+1,n+1)],[(y,z,0) for e in(0,1) for y,z in pr[:n+1]],[X.bout]) for k in(-1,1)]
    O+=[boite('glace',-l/2+.09,l/2-.09,-r*.72,r*.72,r-.02,r+.045,X.glace if plein=='glace' else X.creux,.01)]+madriers('cale',[((k*l*.32,-r*1.15,.08),(k*l*.32,r*1.15,.08),.17,.15) for k in(-1,1)],X.brun,.02)
    if plein=='glace': O+=glacons([((x,-r-.005,r+.10),U(.10,.30)) for x in np.linspace(-l*.45,l*.45,11)])
    return ici(O,p,a)
# ======== l'écurie
def ecurie_():
    O=[]; x0,x1,y0,y1=-4.55,2.15,1.40,3.75; m=(x0+x1)/2; cy=(y0+y1)/2; w=(y1-y0)/2; L_=(x1-x0)/2; zp,h=2.42,1.72
    # la longue étable au toit d'herbe, ouverte sur le soleil
    O+=ici(salle_b(-w,w,-L_,L_,zp,h,'tourbe',(.24,.28),91,.28,.40,.45,1.675,X.planche,murs=(0,1),tete=0,croix=.34,arriere=True,sens=2,rive=.32),(m,cy,0),G); zt=zp+h
    O+=troncs_('faite',[((x0-.55,cy,zt+.30),(x1+.55,cy,zt+.30),.080,.072)],X.pieu)+neige_fil([(x0-.3,cy,zt+.38),(x1+.3,cy,zt+.38)],.08,.06,.62,9)+[boite('nuit',x0+.1,x1-.1,y1-.30,y1-.22,0,zp,X.creux,0)]
    # les bois de renne au pignon et au bout du faîte
    O+=ici(ramure((0,0,0),1.75),(x1+.52,cy,zt+.40),G)+ici(ramure((0,0,0),1.35),(x0-.50,cy,zt+.40),-G)+ici(banniere_b(.95,1.75),(x1+.12,cy,zp+.55),G)
    # les stalles : cloisons, demi-portes, foin
    n=4; b=(x1-x0)/n
    for i in range(n):
        xa,xb=x0+b*i+.16,x0+b*(i+1)-.16; O+=bardage(xa,xb,.10,1.02,y0-.02,.21,X.boisc2,.06)+madriers('lisse',[((xa-.05,y0-.09,z),(xb+.05,y0-.09,z),.10,.08) for z in(.28,.86)],X.brun,.012)+madriers('echarpe',[((xa+.05,y0-.10,.32),(xb-.05,y0-.10,.82),.09,.06,(0,1,0))],X.brun,.01)+foin_b(((xa+xb)/2+.1,y0+.85,0),.55,.95)+(ici(tapis_b((0,0,0),.92,.66),((xa+xb)/2,y0-.09,1.03)) if i!=2 else [])
        if i: O+=madriers('cloison',[((x0+b*i,y0+.1,z),(x0+b*i,y1-.2,z),.07,.22,(0,0,1)) for z in(.25,.50,.75,1.0)],X.planche,.01)
    # la tanière de l'ours : pierre sèche, linteau, toit de mottes
    a0,a1,c0,c1=2.95,4.95,.35,2.35; hz=1.42; O+=mur_pierre((a1,c0),(a1,c1),hz,.24,.50,.32)+mur_pierre((a1,c1),(a0,c1),hz,.24,.50,.32)+mur_pierre((a0,c1),(a0,c0),hz,.24,.50,.32)+mur_pierre((a0,c0),(a1,c0),hz,.24,.46,.32,trous=((.40,1.60,-1,1.22),))+[boite('nuit',a0+.2,a1-.2,c0+.25,c0+.32,0,1.3,X.creux,0)]
    O+=madriers('linteau',[((a0+.15,c0-.10,1.32),(a1-.15,c0-.10,1.32),.26,.22)],X.brun,.03)+toit_b(a0,a1,c0,c1,hz,.72,.26,.30,'tourbe',(.34,.34),95,.24,False,False)+faite_b((a0+a1)/2,c0-.26,c1+.26,hz+.72)
    return O
def ecurie(a=-6*pi/180):
    """l'enclos des bêtes : stalles des rennes sous l'herbe, tanière et parc de l'ours blanc, bois de renne au pignon"""
    graine(653); r=5.75; p=(-.05,.25,0); O=ici(ecurie_(),p,a); L=loc_(p,a); A_=[]
    # le parc des rennes, sa porte aux deux ramures
    A_+=cloture_b([(-4.75,1.0),(-4.85,-3.25),(-2.75,-3.75)],1.02)+cloture_b([(-1.35,-3.95),(1.05,-4.05),(1.05,.75)],1.02)
    for x,y in((-2.70,-3.76),(-1.40,-3.94)): A_+=troncs_('portail',[((x,y,0),(x,y,2.15),.135,.115)],X.brun)+liens((x,y,1.75),.13,4)+ici(ramure((0,0,0),.95),(x,y-.02,2.08))
    A_+=ici(madriers('vantail',[((0,0,z),(1.30,0,z),.05,.13,(0,0,1)) for z in(.30,.60,.90)]+[((x,-.04,.18),(x,-.04,1.02),.12,.05,(0,1,0)) for x in(.10,1.20)]+[((.12,-.05,.26),(1.18,-.05,.94),.10,.04,(0,1,0))],X.boisc2,.012),(-1.42,-3.80,0),pi-.75)
    A_+=bete_b('renne',(-2.35,.10,0),.50,.96)+bete_b('renne',(-.55,-1.05,0),-.42,.92)+auge_b((-.35,-2.55,0),.12,1.9)+foin_b((-4.05,.25,0),.62,.62)+foin_b((-2.15,-2.35,0),.42,.26)
    for x,l in((-3.95,1.25),(-.55,1.0),(.45,.86)):
        y=(-3.25+(-.5)*(x+4.85)/2.1) if x<-2 else -3.95-.1*(x+1.35)/2.4; A_+=ici(tapis_b((0,0,0),l,.66),(x,y-.09,1.02*.94),-.235 if x<-2 else -.04)
    # le parc de l'ours : poteaux serrés, lisses épaisses
    A_+=cloture_b([(1.40,.70),(1.42,-3.55),(4.35,-3.35),(5.05,-1.2),(5.05,.55)],1.28,4,.115,.98)+bete_b('ours',(3.05,-1.25,0),.42,.98)+auge_b((1.95,-2.9,0),G-.1,1.0,.24,'')
    A_+=[o for i in range(3) for o in poisson_b((1.92+.02*i,-3.15+.22*i,.32),.34,U(0,.4)+G,G)]+[tube('os',[(x,y,.05),(x+.28*cos(t),y+.28*sin(t),.05)],lambda u:.022+.020*abs(2*u-1)**3,X.osse,res=2) for x,y,t in((3.6,-2.75,.4),(4.2,-2.1,1.9),(2.4,-.2,2.6))]
    A_+=[o for x in(2.28,3.52) for o in ici(tapis_b((0,0,0),.98,.72),(x,-3.55+.068*(x-1.42)-.13,1.22),.068)]
    A_+=mat_b((2.55,3.95,0),5.2,1.80,.84,a)+tonneau_b((1.75,1.25,0),.25,.62)
    A_+=rochers([(-5.1,2.4,.34),(5.15,2.6,.32),(3.7,2.95,.40),(-3.9,-4.35,.26),(2.4,-4.45,.28),(4.95,-3.0,.30),(-1.6,4.75,.34)],17)+touffes([(-5.2,-1.8),(-.2,-4.6),(3.6,-4.1),(5.4,.2),(-4.6,-4.0),(1.2,-4.6),(4.3,3.4),(-5.2,.9)],.42,24)
    nu=lambda x,y:(lambda q:.80 if (-4.5<q.x<.8 and -3.4<q.y<1.4) else .72 if (1.6<q.x<4.6 and -3.1<q.y<.3) else .9 if abs(q.x+2.05)<.6 and q.y<-3.3 else 0)(L(x,y))
    O+=ici(A_,p,a); return finit(O,r,67,nu,.52)
def poisson_b(p,l=.34,a=0,pen=0.,mat=None):
    """un poisson fendu, tête en haut (pendu) ; pen : couché"""
    if not hasattr(X,'morue'): X.morue=m_uni('morue',(.47,.365,.235),.55,.05,.35,9); veille(X.morue)
    f=[(0,.0),(.13,-.06),(.165,-.22),(.150,-.45),(.085,-.70),(.045,-.84),(.13,-1.0),(-.13,-1.0),(-.045,-.84),(-.085,-.70),(-.150,-.45),(-.165,-.22),(-.13,-.06)]; n=len(f); vs=[(x*l,-.05*l*(1-abs(x)*3),z*l) for x,z in f]+[(x*l,.03*l,z*l) for x,z in f]+[(0,-.11*l,-.10*l),(0,-.09*l,-.45*l),(0,-.05*l,-.80*l)]
    return ici(penche([objet('morue',vs,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(range(2*n-1,n-1,-1)),(0,2*n,1),(1,2*n,2),(2,2*n,2*n+1,3),(3,2*n+1,2*n+2,4),(4,2*n+2,5),(5,2*n+2,6),(6,2*n+2,7),(7,2*n+2,8),(8,2*n+2,9),(9,2*n+2,2*n+1,10),(10,2*n+1,2*n,11),(11,2*n,12),(12,2*n,0)],mat or X.morue,False)],(0,0,0),'X',pen),p,a)
# ======== sculpter une tête : des volumes fondus les uns dans les autres (même méthode que dragon_mesh)
class Bloc_:
    """x à droite, f vers l'avant (-Y), z en haut"""
    def __init__(v,x,f,z,e):
        from numpy import arange; v.e=e; v.ax=[arange(*x,e),arange(-f[1],-f[0],e),arange(*z,e)]; v.X,Y_,v.Z=[q.astype(np.float32) for q in np.meshgrid(*v.ax,indexing='ij')]; v.A=np.abs(v.X); v.F=-Y_; v.f=np.full(v.X.shape,9.,np.float32)
    def plus(v,g,k): h=np.maximum(k-np.abs(v.f-g),0)/k; v.f=np.minimum(v.f,g)-h*h*k*.25
    def moins(v,g,k=.03): g=-g; h=np.maximum(k-np.abs(v.f-g),0)/k; v.f=np.maximum(v.f,g)+h*h*k*.25
    def cap(v,P,sym=False,plat=1.):
        g=np.full(v.X.shape,9.,np.float32); xx=v.A if sym else v.X
        for (x0,f0,z0,r0),(x1,f1,z1,r1) in zip(P,P[1:]): d=np.array((x1-x0,f1-f0,z1-z0)); q=d@d+1e-9; t=np.clip(((xx-x0)*d[0]+(v.F-f0)*d[1]+(v.Z-z0)*d[2])/q,0,1); g=np.minimum(g,np.sqrt(((xx-x0-t*d[0])*plat)**2+(v.F-f0-t*d[1])**2+(v.Z-z0-t*d[2])**2)-(r0+(r1-r0)*t))
        return g
    def ell(v,c,r,inc=0.,lac=0.): a,b,z=v.A-c[0],v.F-c[1],v.Z-c[2]; ci,si=cos(inc),sin(inc); b,z=b*ci+z*si,-b*si+z*ci; cl,sl=cos(lac),sin(lac); a,b=a*cl+b*sl,-a*sl+b*cl; return (np.sqrt((a/r[0])**2+(b/r[1])**2+(z/r[2])**2)-1)*min(r)
    def maille(v,nom,mat):
        from skimage.measure import marching_cubes; vs,fs,_,_=marching_cubes(v.f,0,spacing=(v.e,)*3); vs=vs+[a[0] for a in v.ax]; fs=fs[:,::-1]; ga=_galbe(vs,fs); me=bpy.data.meshes.new(nom); me.from_pydata(vs.tolist(),[],fs.tolist()); a=me.attributes.new('galbe','FLOAT','POINT'); a.data.foreach_set('value',ga.astype(np.float32)); me.materials.append(mat); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); me.use_fake_user=True; return me
def m_loup():
    """du bois frais, entaillé au ciseau : creux bruns, crêtes blondes"""
    c=(.46,.290,.150); m=m_vieux('loupb',c,.04,.20,0,.0,5,(.80,.60,.36),.80,.30); t=m.node_tree; p=t.nodes['Principled BSDF']; av=p.inputs['Base Color'].links[0].from_socket; a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='galbe'; k=mixc(t,plage(t,a.outputs['Fac'],.08,.46,.90,0),av,tuple(x*.20 for x in c)); L(t,mixc(t,plage(t,a.outputs['Fac'],.56,.95,0,.55),k,(.82,.62,.38)),p.inputs['Base Color']); return m
def loup_b(p,s=1.,a=0):
    """la tête de loup du bélier, taillée au bout du tronc : elle regarde -Y ; l'axe du tronc (rayon .36) en z=0"""
    if 'loup' not in _DR2:
        if not hasattr(X,'loupb'): X.loupb=m_loup(); veille(X.loupb)
        v=Bloc_((-.62,.62),(-.75,1.36),(-.70,1.12),.0155); v.plus(v.cap([(0,-.74,0,.36),(0,-.10,0,.37)]),.01)
        v.plus(v.ell((0,.10,.10),(.375,.40,.345)),.10)                                                                        # le crâne
        v.plus(v.cap([(0,.34,.10,.235),(0,.60,.045,.165),(0,.86,.005,.128),(0,.96,.0,.108)],False,.92),.08); v.plus(v.ell((0,1.04,.075),(.080,.060,.055)),.03)   # le museau, la truffe
        v.plus(v.cap([(0,.10,-.22,.190),(0,.42,-.320,.125),(0,.72,-.390,.090),(0,.86,-.390,.055)],False,.88),.06); v.moins(v.ell((0,.72,-.200),(.34,.42,.085),-.16),.03)   # la mâchoire, la gueule ouverte
        v.plus(v.ell((.170,.40,.285),(.110,.150,.060),-.35,-.3),.04); v.moins(v.ell((.215,.475,.185),(.075,.080,.050),-.3),.02); v.plus(v.ell((.262,.18,-.05),(.10,.20,.15),.2),.05)   # l'arcade, l'œil, la joue
        v.moins(v.ell((.052,1.07,.065),(.024,.040,.022)),.01)
        for i in range(4): v.moins(v.ell((.170,.60+.085*i,.090-.020*i),(.10,.013,.085),.45),.012)                              # les rides du nez
        v.plus(v.cap([(.225,.02,.330,.165),(.285,-.03,.640,.110),(.320,-.05,.960,.012)],True),.05); v.moins(v.ell((.290,.105,.620),(.066,.075,.215),.06),.02)      # les oreilles dressées
        for j,(f0,R,lg,n) in enumerate(((.02,.36,.36,8),(-.24,.37,.32,9))):                                                    # la collerette de poil, en mèches taillées
            for i in range(n):
                t=tau*(i+.5*(j%2))/n+.2; c,q=cos(t),sin(t); v.plus(v.cap([(R*.86*c,f0+.06,R*.86*q,.085),(R*1.13*c,f0-lg*.55,R*1.13*q,.060),(R*1.36*c,f0-lg*1.05,R*1.36*q,.006)]),.02)
        _DR2['loup']=v.maille('loup',X.loupb)
    o=bpy.data.objects.new('loup',_DR2['loup']); bpy.context.collection.objects.link(o); O=[o]+spheres([(k*.205,-.485,.180) for k in(-1,1)],.050,X.oeil,2)
    cr=lambda x,f1,z,l:tube('croc',[(x,-f1,z+(.05 if l>0 else -.05)),(x,-f1,z),(x*.94,-f1-.015,z-l)],lambda u:.030*min(1,1.5*(1-u))+.003,X.osse,res=2)
    return ici(O+[cr(k*x,f1,z,l) for k in(-1,1) for x,f1,z,l in((.072,.93,-.100,.19),(.100,.82,-.098,.10),(.118,.71,-.090,.10),(.135,.60,-.08,.10),(.050,.83,-.325,-.17),(.072,.73,-.318,-.10),(.090,.62,-.295,-.09))],p,a,s)
_DR2={}
# ======== l'atelier de siège
def treuil_b(p,a=0):
    """un treuil : le tambour à barres entre deux chevalets, la corde enroulée"""
    O=[o for k in(-1,1) for o in madriers('chevalet',[((k*.72,-.46,0),(k*.72,0,1.02),.13,.12),((k*.72,.46,0),(k*.72,0,1.02),.13,.12),((k*.72,-.32,.36),(k*.72,.32,.36),.11,.10)],X.brun,.018)]+troncs_('tambour',[((-.95,0,.92),(.95,0,.92),.155,.155)],X.boisc2)
    O+=[tube('cable',[(-.46+.92*t/18/tau+.0,.175*cos(t),.92+.175*sin(t)) for t in np.linspace(0,18*tau,18*12)],.026,X.corde,res=2)]
    for x,q in((-.86,.5),(.86,1.1)): O+=troncs_('barre',[((x,-.58*cos(q),.92-.58*sin(q)),(x,.58*cos(q),.92+.58*sin(q)),.034,.030),((x+.05,-.58*cos(q+G),.92-.58*sin(q+G)),(x+.05,.58*cos(q+G),.92+.58*sin(q+G)),.034,.030)],X.boisc2)
    return ici(O,p,a)
def roue_b(p,r=.55,a=0,pen=0.,plein=True):
    """une roue pleine de planches, cerclée de fer (face vers -Y)"""
    O=[]; n=5
    for i in range(n): x=-r+r*2*(i+.5)/n; h=(r*r-min(abs(x)+r/n*.55,r*.97)**2)**.5; O+=madriers('planche',[((x,0,-h),(x,0,h),r*2/n-.012,.12,(0,1,0))],X.boisc2,.010)
    O+=[tube('cercle',[(r*cos(tau*i/32),0,r*sin(tau*i/32)) for i in range(32)],.050,X.fer,True,3)]+madriers('barre',[((-r*.84,-.075,z),(r*.84,-.075,z),.11,.05,(0,1,0)) for z in(-r*.42,r*.42)],X.brun,.010)+penche([rond('moyeu',(0,0,-.13),[(.001,0),(.11,0),(.13,.03),(.13,.23),(.11,.26),(.001,.26)],X.brun,16)],(0,0,0),'X',G)
    return ici(penche(O,(0,0,0),'X',pen),(p[0],p[1],p[2]+r+.05),a)
def treteau_b(p,a=0,l=1.2,h=.78): return ici(madriers('treteau',[((-l/2,0,h),(l/2,0,h),.17,.17)]+[((x*l*.40,k*.34,0),(x*l*.36,k*.03,h-.02),.11,.10) for x in(-1,1) for k in(-1,1)]+[((x*l*.38,-.20,h*.42),(x*l*.38,.20,h*.42),.09,.08) for x in(-1,1)],X.brun,.018),p,a)
def copeaux(x0,x1,y0,y1,n=70):
    """des copeaux blonds sur le sol"""
    O=[]
    for _ in range(n): x,y,a=U(x0,x1),U(y0,y1),U(0,tau); O.append(tube('copeau',[(x+.09*k*cos(a)-.05*(k*k)*sin(a),y+.09*k*sin(a)+.05*k*k*cos(a),.045+.035*k*k) for k in(-1,-.4,.3,1)],U(.012,.024),X.taille,res=1))
    return O
def pile_planches_b(p,a=0,l=2.0): return ici(madriers('plk',[((-l/2+U(-.06,.06),(i-1.5)*.25,.14+z*.085),(l/2+U(-.06,.06),(i-1.5)*.25,.14+z*.085),.23,.065) for z in range(6) for i in range(4)],X.boisc2,.008)+madriers('cale',[((x*l*.35,-.52,.05),(x*l*.35,.52,.05),.12,.10) for x in(-1,1)],X.brun,.01),p,a)
def pile_troncs(p,a=0,l=2.2,n=4,r=.19):
    """des grumes empilées, bouts sciés vers -Y, calées de piquets"""
    B=[]
    for z in range(n):
        for i in range(n-z): x=(i-(n-z-1)/2)*r*2.04; B.append(((x+U(-.02,.02),-l/2+U(-.16,.06),r+z*r*1.75),(x+U(-.02,.02),l/2+U(-.06,.16),r+z*r*1.75),r*U(.90,1.04),r*U(.84,.96)))
    w=n*r+.10; return ici(troncs_('tronc',B,X.tronc,X.bout,13,.05)+troncs_('piquet',[((k*w,y,0),(k*(w+.02),y,r*3.2),.060,.05) for k in(-1,1) for y in(-l*.30,l*.30)],X.pieu,X.boisc2,9,.05,.12),p,a)
def atelier_():
    O=[]; x0,x1=-.25,4.35; c=(x0+x1)/2; ya,yb=-1.55,3.75; ym=1.55; zp,h=3.30,2.30; k=h/((x1-x0)/2); zs=zp-.32; n=5; Y=[ya+(yb-ya)*i/(n-1) for i in range(n)]
    # la charpente : poteaux sur leurs dés, sablières, fermes, pannes ; couverte derrière, à nu devant
    for x in(x0,x1):
        for i,y in enumerate(Y): O+=pile_pierre((x,y,0),.64,.46,.48,.28,False)+troncs_('poteau',[((x,y,.42),(x,y,zs),.180,.160)],X.brun)+(liens((x,y,2.35),.18,3) if i<3 else [])
        O+=madriers('sabliere',[((x,ya-.45,zs+.08),(x,yb+.35,zs+.08),.22,.22)],X.brun,.026)+madriers('jambe',[((x,y+s*.12,zs-.80),(x,y+s*.72,zs+.0),.13,.12) for i,y in enumerate(Y) for s in(-1,1) if 0<=i+s<n],X.brun,.015)
    for i,y in enumerate(Y): e,z=(.28,zs+.26) if i<3 else (-.02,zs+.02); O+=madriers('entrait',[((x0-e,y,z),(x1+e,y,z),.20,.21)],X.brun,.024)+(madriers('arbaletrier',[((c+s*((x1-x0)/2+.20),y,zp-.20*k),(c-s*.10,y,zp+h+.10*k*0),.19,.17,(0,1,0)) for s in(-1,1)]+[((c,y,zs+.3),(c,y,zp+h-.1),.18,.17)]+[((c+s*.16,y,zs+1.0),(c+s*1.05,y,zp+h-1.05*k-.08),.12,.12) for s in(-1,1)],X.brun,.022) if i<3 else [])
    O+=madriers('panne',[((c+s*(x1-x0)/2*q,ya-.42,zp+h*(1-q)+.13),(c+s*(x1-x0)/2*q,ym-.42,zp+h*(1-q)+.13),.15,.14) for s in(-1,1) for q in(.36,.70)]+[((c,ya-.55,zp+h+.12),(c,yb,zp+h+.12),.18,.18)],X.brun,.02)
    O+=toit_b(x0,x1,ym,yb,zp,h,.40,.36,'bardeau',(.26,.26),101,.40,True,False,sens=3)+dragon((c,ya-.50,zp+h+.10),1.10,0)
    # la bâche du camp, jetée sur les pannes de devant, à droite
    kx=lambda x:zp+h-k*abs(x-c)+.40
    def bache(u,v): x=c+.10+(x1-c+.40)*u; y=ya+1.02+1.75*v; return (x,y,kx(x)-.10*sin(pi*((u*3.05)%1.))*(.5+.5*sin(pi*v))+.02*sin(v*21+u*5))
    O.append(etoffe('auvent',bache,30,20,X.drap,.025)); O.append(_ruban('galon',[([V(bache(u,v))+V((.010,0,.018)) for u in np.linspace(.02,.98,34)],False) for v in(.06,.94)]+[([V(bache(.97,v))+V((.010,0,.018)) for v in np.linspace(.05,.95,16)],False)],.060,.012,X.brode,(k,0,1)))
    # le bélier : le tronc suspendu, la tête de loup au soleil
    z=1.42; O+=troncs_('belier',[((c,ya-.62,z),(c,yb-.9,z),.42,.37)],X.taille,X.bout,18,.02)+loup_b((c,ya-.62,z),1.30)+[o for y in(ya+.55,.55,2.1) for o in liens((c,y,z),.425,5,(0,1,0),.030)]+[tube('cable',[(c+s*.42,y,z+.05),(c+s*.10,y,z+.95),(c+s*.04,y,zs+.2)],.030,X.corde,res=2) for y in(ya+.55,.55,2.1) for s in(-1,1)]
    for y in(ya+.10,1.35): O+=treteau_b((c,y,0),0,1.35,z-.47)
    O+=[o for x in(x0,x1) for o in ici(banniere_b(.86,1.85),(x,ya-.20,2.62))]+troncs_('bout',[((x-.52,ya-.27,2.70),(x+.52,ya-.27,2.70),.075,.070) for x in(x0,x1)],X.boisc2)
    return O
def atelier_siege(a=-6*pi/180):
    """le chantier des machines : charpente à demi couverte, bélier à tête de loup qu'on sculpte, treuil et chèvre, grumes"""
    graine(654); r=5.75; p=(-.10,.15,0); O=ici(atelier_(),p,a); L=loc_(p,a); A_=[]
    A_+=copeaux(.9,3.3,-3.6,-1.2,90)+[o for x,y,q in((1.15,-2.55,.8),(3.15,-2.85,2.2)) for o in ici(penche(hache_b(.95,.9),(0,0,0),'X',-1.38),(x,y,.09),q)]+ici(banc_b(1.0),(3.55,-2.35,0),G-.2)+[boite('maillet',3.40,3.62,-2.52,-2.38,.52,.66,X.boisc2,.02)]+troncs_('ciseau',[((3.52,-2.15,.54),(3.62,-1.95,.54),.020,.020)],X.boisc2)
    # la chèvre et sa grume, le treuil qui la lève
    cx,cy=-2.75,.95; h=4.35; A_+=troncs_('chevre',[((cx+x,cy+y,0),(cx+x*.04,cy+y*.04,h),.125,.090) for x,y in((-1.15,-.70),(1.15,-.70),(0,1.30))],X.tronc)+liens((cx,cy,h-.32),.16,6,(0,0,1),.030)+penche([rond('poulie',(0,0,-.06),[(.03,0),(.17,0),(.13,.06),(.17,.12),(.03,.12)],X.boisc2,18)],(cx,cy-.05,h-.72),'X',G)+[boite('chape',cx-.05,cx+.05,cy-.13,cy+.03,h-.75,h-.30,X.fer,.01)]
    A_+=[tube('cable',[(cx+.16,cy-.05,h-.72),(cx+.16,cy-.05,2.74)],.026,X.corde,res=2),tube('cable',[(cx-.16,cy-.05,h-.72),(cx-.55,cy-2.35,1.08)],.026,X.corde,res=2)]+[tube('cable',[(cx+.16+s*.78,cy-.05,2.33),(cx+.16,cy-.05,2.76)],.024,X.corde,res=2) for s in(-1,1)]+troncs_('grume',[((cx-1.10,cy-.16,2.16),(cx+1.45,cy+.06,2.12),.215,.195)],X.tronc,X.bout,14)+[o for s in(-1,1) for o in liens((cx+.16+s*.78,cy-.05,2.145),.225,3,(1,.08,0),.024)]
    A_+=treuil_b((cx-.55,cy-2.45,0),.05)+pile_troncs((-1.75,3.45,0),.10,2.0,3,.21)+ici([o for k in(-1,1) for o in roue_b((k*.72,0,0),.58,k*G)]+madriers('essieu',[((-.95,0,.63),(.95,0,.63),.17,.17)],X.brun,.02)+madriers('timon',[((0,.02,.66),(0,-1.55,.12),.12,.12)],X.boisc2,.02),(-1.55,-2.75,0),-.35)
    A_+=pile_planches_b((-4.35,3.05,0),G+.35,1.9)+tonneau_b((-4.55,-.55,0),.25,.64)+panier((-4.35,-1.05,0),.28,.34,'')+mat_b((-.55,4.35,0),5.9,1.55,.72,a)
    A_+=rochers([(-5.0,.5,.32),(5.15,-.9,.32),(5.2,2.6,.34),(-3.9,-3.3,.28),(4.4,-3.6,.30),(1.0,-4.55,.26),(-2.6,4.75,.32),(2.6,4.55,.32)],19)+touffes([(-5.1,-1.6),(-2.4,-4.2),(2.4,-4.5),(5.2,.8),(4.6,4.0),(-5.0,1.7),(-.3,-4.0),(3.9,-3.9)],.42,24)
    nu=lambda x,y:(lambda q:.92 if -.4<q.x<4.4 and -3.3<q.y<3.8 else .8 if abs(q.x+3.0)<1.4 and -2.3<q.y<1.6 else 0)(L(x,y)); O+=ici(A_,p,a); return finit(O,r,68,nu,.55)
# ======== le temple
def pierre_runique(p,a=0,h=2.35,s=1.):
    """une pierre levée : le serpent gravé fait le tour, sa tête mord sa queue, les runes courent sur son dos, un nœud au milieu"""
    f=[(-.62,0),(-.70,.55),(-.72,1.15),(-.66,1.72),(-.44,2.14),(-.05,2.36),(.34,2.22),(.60,1.82),(.70,1.25),(.70,.60),(.64,0)]; k=h/2.36; n=len(f); q=np.random.default_rng(9); V_=[]
    for y,e in((-.17,.93),(-.21,.86),(.17,.95)): V_.append([(x*e,y+float(q.normal())*.012,z*k*(e if z>.5 else 1)) for x,z in f])
    vs=V_[1]+V_[0]+V_[2]; fs=[tuple(range(n))]+[(n+i,n+(i+1)%n,(i+1)%n,i) for i in range(n)]+[(2*n+i,2*n+(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(3*n-1,2*n-1,-1))]; o=objet('stele',vs,fs,X.dalle,False); m=o.modifiers.new('b','BEVEL'); m.width=.035; m.segments=2; O=[o]
    B=[V((x*.74,-.235,z*k*.90+.10)) for x,z in f]; C=[B[0]]                                                           # le ruban du serpent, lissé
    for i in range(len(B)-1): C+=[B[i].lerp(B[i+1],t) for t in(.33,.66,1)]
    for _ in range(3): C=[C[0]]+[(C[i-1]+C[i]*2+C[i+1])/4 for i in range(1,len(C)-1)]+[C[-1]]
    O.append(_ruban('serpent',[(C,False)],.205,.016,X.bleui,(0,-1,0))); w=[(b-a_).normalized().cross(V((0,-1,0))) for a_,b in zip(C,C[1:]+[C[-1]*2-C[-2]])]
    O+=[_ruban('noeud',[([c+u*(k_*.115)+V((0,-.004,0)) for c,u in zip(C,w)],False)],.034,.020,X.creme_,(0,-1,0)) for k_ in(-1,1)]
    for i in range(2,len(C)-2):                                                                                       # les runes : une hampe et ses rameaux
        c,u=C[i],w[i]; t=(C[i+1]-C[i-1]).normalized(); y=V((0,-.026,0)); O+=[tube('rune',[c-u*.075+y,c+u*.075+y],.0115,X.creme_,res=1)]+[tube('rune',[c+u*(.06-.05*j)+y,c+u*(.02-.05*j)+t*(.055*(1 if i%3 else -1))+y],.0095,X.creme_,res=1) for j in range(1+i%2)]
    return ici(O+noeud((0,-.225,h*.50),.62,.86,(0,-1,0),'long',X.creme_,.052),p,a,s)
def toit_carre(w0,w1,z0,z1,g=0,neige=.26,deb=0.,y0=0.):
    """un rang de toit : quatre pans de bardeaux entre deux carrés (demi-côtés w0 en bas, w1 en haut), arêtiers enneigés"""
    C=[V((x*w0,y0+y*w0,z0)) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]; D=[V((x*w1,y0+y*w1,z1)) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]; O=[]
    for i in range(4): j=(i+1)%4; O+=pan_b(C[i],C[j],D[j],D[i],'bardeau',neige,g+i)+chevrons(C[i].lerp(C[j],.05),C[i].lerp(C[j],.95),(D[i]+D[j]-C[i]-C[j])/2,max(4,round(w0*2/.42)),.34,.07); u=(D[i]-C[i]).normalized(); O+=madriers('aretier',[(C[i]-u*.05+Z*.09,D[i]+Z*.09,.20,.13)],X.brun,.02)+neige_fil([C[i]-u*.03+Z*.16,D[i]+Z*.16],.075,.05,.55,g+i*2)
    return O
def temple_():
    O=[]; H=.52; w=2.62
    # le socle de pierre et la galerie : poteaux tournés, arcades, planches derrière
    for a,b in(((-w-.32,-w-.32),(w+.32,-w-.32)),((w+.32,-w-.32),(w+.32,w+.32)),((w+.32,w+.32),(-w-.32,w+.32)),((-w-.32,w+.32),(-w-.32,-w-.32))): O+=mur_pierre(a,b,H-.02,.24,.55,.28)
    O+=madriers('plancher',[((-w-.25,-w-.2+.26*i,H-.03),(w+.25,-w-.2+.26*i,H-.03),.25,.07) for i in range(int(2*w/.26)+2)],X.planche,.01); zg=2.42
    for k in range(4):
        F_=bardage(-w+.12,w-.12,H,zg-.1,-w+.42,.22,X.sombre_)+madriers('lisse',[((-w-.05,-w,H+.92),(w+.05,-w,H+.92),.13,.12),((-w-.1,-w,zg-.14),(w+.1,-w,zg-.14),.17,.18)],X.brun,.018)+[boite('sousb',-w+.1,w-.1,-w+.34,-w+.40,H,zg-.1,X.creux,0)]
        X_=[-w+2*w*i/8 for i in range(9)]; F_+=[o for x in X_ if not(k==0 and abs(x)<1.0) for o in troncs_('colonne',[((x,-w,H),(x,-w,zg-.18),.092,.082)],X.sculpte)+madriers('moulure',[((x,-w,z),(x,-w,z+.07),.24,.24) for z in(H+.02,zg-.36)],X.sculpte,.012)]
        F_+=[o for a,b in zip(X_,X_[1:]) if not(k==0 and abs(a+b)/2<1.0) for o in bardage(a+.07,b-.07,H+.02,H+.88,-w+.04,.17,X.planche,.045)]+[tube('arcade',[((a+b)/2+(b-a)*.42*cos(t),-w,zg-.62+.36*sin(t)) for t in np.linspace(0,pi,9)],.042,X.sculpte,res=2) for a,b in zip(X_,X_[1:]) if not(k==0 and abs(a+b)/2<1.0)]
        O+=ici(F_,(0,0,0),k*G)
    O+=toit_carre(w+.46,1.78,zg-.26,3.62,111,.24)
    # la nef : murs hauts, petites fenêtres rondes, toit raide aux quatre pignons
    n=1.66; z0,z1=3.35,4.62
    for k in range(4): O+=ici(bardage(-n,n,z0,z1+.1,-n,.21,X.sombre_)+madriers('angle',[((-n,-n-.02,z0),(-n,-n-.02,z1+.12),.24,.24)],X.brun,.02)+madriers('lisse',[((-n,-n-.06,z0+.42),(n,-n-.06,z0+.42),.10,.10)],X.brun,.012),(0,0,0),k*G)
    h=2.45; O+=toit_b(-n,n,-n-.02,n+.02,z1,h,.42,.52,'bardeau',(.24,.24),121,.38,True,True,sens=3); O+=pignon_b(-n,n,z1,h,-n-.02,None,.20,X.sombre_,z1)+dos(pignon_b(-n,n,z1,h,0,None,.20,X.sombre_,z1),0,n+.02)
    h2=1.55; O+=ici(toit_b(-1.02,1.02,-n-.02,n+.02,z1+.02,h2,.30,.42,'bardeau',(.22,.22),131,.32,True,True,sens=2)+pignon_b(-1.02,1.02,z1+.02,h2,-n-.02,None,.19,X.planche,z1),(0,0,0),G)
    O+=ici(fenetre_b(.40,.62),(0,-n-.06,z1+.34))+ici(fenetre_b(.34,.50),(n+.06,0,z1+.22),G)+noeud((0,-n-.09,z1+1.48),.52,.56,(0,-1,0),'rond',X.sculpte,.045,True)
    zt=z1+h; O+=dragon((0,-n-.54,zt+.02),1.05,0)+dragon((0,n+.54,zt+.02),.95,pi,medaillon=False)+dragon((n+.44,0,z1+h2+.04),.78,G,medaillon=False)+dragon((-n-.44,0,z1+h2+.04),.78,-G,medaillon=False)
    # le clocheton : deux rangs, la flèche
    t=.74; za=zt-.75; O+=[o for k in range(4) for o in ici(bardage(-t,t,za,zt+.72,-t,.18,X.sombre_)+madriers('angle',[((-t,-t,za),(-t,-t,zt+.74),.17,.17)],X.brun,.018)+[boite('baie',-.24,.24,-t-.05,-t-.02,zt+.10,zt+.52,X.ambre if k<2 else X.creux,0)]+madriers('cadre',[((q,-t-.05,zt+.04),(q,-t-.05,zt+.58),.08,.09) for q in(-.27,0,.27)]+[((-.34,-t-.05,z),(.34,-t-.05,z),.09,.08) for z in(zt+.06,zt+.56)],X.sculpte,.010),(0,0,0),k*G)]
    O+=toit_carre(1.10,.52,zt+.62,zt+1.34,141,.24)+[o for k in range(4) for o in ici(bardage(-.44,.44,zt+1.1,zt+1.72,-.44,.16,X.sombre_),(0,0,0),k*G)]; zf=zt+1.62
    s_=V((0,0,zf+1.75)); C=[V((x*.74,y*.74,zf)) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]
    for i in range(4): j=(i+1)%4; O+=pan_b(C[i],C[j],s_,s_,'bardeau',.22,151+i); u=(s_-C[i]).normalized(); O+=madriers('aretier',[(C[i]-u*.04+Z*.08,s_+Z*.06,.14,.10)],X.brun,.015)
    O+=troncs_('fleche',[((0,0,zf+1.55),(0,0,zf+2.35),.085,.045)],X.brun)+spheres([(0,0,zf+1.98)],.125,X.brode,2)+[tube('girouette',[(0,0,zf+2.30),(0,0,zf+2.62)],.018,X.fer,res=2)]
    # le porche : pignon sculpté, poteaux à entrelacs, porte, bandes tissées
    y0=-w-1.28; O+=toit_b(-1.16,1.16,y0,-w+.75,2.96,1.62,.30,.36,'bardeau',(.24,.24),161,.36,True,False,sens=3)+dragon((0,y0-.36,4.60),.80,0)+pignon_b(-1.08,1.08,2.96,1.55,y0+.12,None,.19,X.planche,2.96)
    O+=[o for k in(-1,1) for o in poteau_sculpte((k*1.06,y0+.10,H-.04),2.44,.33,((0,-1,0),(k,0,0)),.36,.28,True,3,.62)+madriers('traverse',[((k*1.06,y0,2.86),(k*1.06,-w+.4,2.86),.17,.17)],X.brun,.02)]+madriers('traverse',[((-1.36,y0+.08,2.88),(1.36,y0+.08,2.88),.21,.21)],X.brun,.022)+noeud((0,y0+.075,3.72),.56,.60,(0,-1,0),'rond',X.sculpte,.050,True)+ici(bande_b(1.62,.36,True),(0,y0+.08,3.40))
    O+=ici(porte_b(1.52,2.36,.08,True),(0,-w+.30,H))+madriers('jambage',[((k*.88,-w+.22,H),(k*.88,-w+.22,H+2.50),.18,.18) for k in(-1,1)],X.brun,.02)
    for a,b in(((-1.42,y0-.12),(1.42,y0-.12)),((1.42,y0-.12),(1.42,-w-.3)),((-1.42,-w-.3),(-1.42,y0-.12))): O+=mur_pierre(a,b,H-.02,.24,.5,.28)
    O+=blocs('dalle',[((x,y,H-.07),(.34,.32,.08),0) for x in(-1.02,-.34,.34,1.02) for y in np.arange(y0+.1,-w,.62)],X.dalle,.3,.07)+blocs('marche',[((x,y0-.36-.34*i,H*(2-i)/3-.07),(.40,.20,.10),0) for i in range(2) for x in(-.82,0,.82)],X.dalle,.3,.08)
    O+=[o for k in(-1,1) for o in ici(bande_b(.80,1.80),(k*1.98,-w-.10,zg-.16))]+[o for y in(-1.965,-.655,.655,1.965) for o in ici(bande_b(.78,1.80),(w+.10,y,zg-.16),G)]
    return O
def temple(a=-6*pi/180):
    """l'église de bois : galerie, nef à quatre pignons, clocheton, têtes de proue ; la pierre runique et sa vasque devant"""
    graine(655); r=5.75; p=(.10,.75,0); k=.97; O=ici(temple_(),p,a,k); L=loc_(p,a,k); A_=[]
    A_+=pierre_runique((-3.05,-4.35,-.04),.10,2.45)+pile_pierre((2.85,-4.55,0),.78,.86,.66,.32)+vasque((2.85,-4.55,.92),1.10,40)+pierre_runique((4.35,-3.05,-.04),.35,1.35,.8)
    A_+=mat_b((3.85,3.15,0),6.2,1.95,.90,a)
    A_+=rochers([(-2.15,-4.55,.24),(-3.95,-4.05,.28),(-3.9,-.8,.34),(-3.8,1.2,.28),(3.75,.9,.32),(3.7,2.9,.36),(-1.8,3.9,.34),(1.9,3.95,.32),(3.8,-1.6,.26)],23)+touffes([(-3.55,-2.4),(-1.9,-3.9),(3.6,-3.75),(4.2,-.4),(4.1,2.0),(-4.2,.2),(.9,-6.1),(-2.7,-5.4),(-3.6,3.6)],.42,24)
    A_+=dalles_(lambda x,y:.92 if abs(x)<.98+.15*sin(y*3) else 0,-1.3,1.3,-6.15,-4.45,.52)
    nu=lambda x,y:(lambda q:.92 if abs(q.x)<1.1 and q.y<-3 else 0)(L(x,y)); O+=ici(A_,p,a,k); return finit(O,r,69,nu,.55)
# ======== le moulin
def roue_eau(p,r=1.28,l=.52):
    """la roue à aubes (axe le long de Y) : deux couronnes, huit rais, les aubes, l'arbre, la glace qui pend"""
    O=[]; n=12; q=lambda i,R,y=0.:V((R*cos(tau*i/n),y,R*sin(tau*i/n)))
    for y in(-l/2,l/2): O+=madriers('jante',[(q(i-.04,r*.90,y),q(i+1.04,r*.90,y),.075,.20,(0,1,0) if 0 else tuple(q(i+.5,1.))) for i in range(n)],X.boisc2,.012)+madriers('rais',[(q(i*1.5,.10,y),q(i*1.5,r*.92,y),.105,.075,(0,1,0)) for i in range(8)],X.brun,.012)
    O+=madriers('aube',[(q(i+.5,r*1.06,-l/2-.03),q(i+.5,r*1.06,l/2+.03),.05,.36,tuple(q(i+.5,1.))) for i in range(n)],X.planche,.010)+troncs_('arbre',[((0,-l/2-.42,0),(0,l/2+.75,0),.13,.13)],X.brun)+[rond('frette',(0,0,0),[(.135,0),(.16,.01),(.16,.07),(.135,.08)],X.fer,16) for _ in range(0)]
    O+=glacons([(q(i,r*1.10,y)+V((U(-.10,.10),0,-.02)),U(.16,.46)) for i in range(n) for y in(-l/2,0,l/2) if sin(tau*i/n)>-.75])
    return ici(O,p)
def sechoir_b(p,a=0,l=2.3,h=1.95,rangs=3):
    """la claie aux poissons : deux chevalets, trois perches, la morue fendue qui sèche"""
    O=troncs_('perche',[((x,k*.62,0),(x*.97,-k*.06,h+.22),.060,.048) for x in(-l/2,l/2) for k in(-1,1)],X.pieu)+[o for x in(-l/2,l/2) for o in liens((x*.98,0,h),.095,3)]
    R=[(0.,h-.02)]+[(k*.30,h-.72) for k in(-1,1)][:rangs-1]
    for y,z in R:
        O+=troncs_('perche',[((-l/2-.28,y,z),(l/2+.28,y,z),.042,.036)],X.pieu); m=int(l/.27)
        for i in range(m): x=-l/2+.20+(l-.40)*i/(m-1); O+=ici(poisson_b((0,0,0),U(.46,.58),U(-.35,.35)),(x,y-.02,z-.02))+[tube('corde',[(x,y-.03,z-.03),(x,y,z+.045)],.010,X.corde,res=1)]
    return ici(O,p,a)
def sacs_b(P): return [o for i,(x,y,z,t) in enumerate(P) for o in [rond('sacb',(x,y,z),[(t*.38,0),(t*.52,t*.10),(t*.55,t*.42),(t*.46,t*.78),(t*.24,t*1.0),(t*.20,t*1.06),(t*.32,t*1.20),(t*.10,t*1.16)],X.toileb,16)]+liens((x,y,z+t*1.03),t*.23,2,e=.014)]
def toile_():
    if not hasattr(X,'toileb'): X.toileb=m_etoffe('toileb',(.34,.265,.175)); veille(X.toileb)
def moulin_():
    O=[]; x0,x1,y0,y1=-1.75,2.05,.15,2.45; m=(x0+x1)/2; cy=(y0+y1)/2; w=(y1-y0)/2; L_=(x1-x0)/2; zp,h=2.62,1.60
    O+=ici(salle_b(-w,w,-L_,L_,zp,h,'tourbe',(.24,.28),176,.24,.38,.80,1.27,X.sombre_,tete=0,croix=.32,arriere=True,sens=2,rive=.30),(m,cy,0),G); zt=zp+h
    O+=troncs_('faite',[((x0-.5,cy,zt+.30),(x1+.5,cy,zt+.30),.075,.068)],X.pieu)+neige_fil([(x0-.3,cy,zt+.38),(x1+.3,cy,zt+.38)],.08,.06,.62,9)
    # la porte et la petite fenêtre du pignon
    O+=ici(porte_b(1.12,2.32,.07,False),(1.05,y0-.22,.02))+madriers('jambage',[((1.05+k*.68,y0-.26,0),(1.05+k*.68,y0-.26,2.44),.17,.17) for k in(-1,1)]+[((.25,y0-.26,2.44),(1.85,y0-.26,2.44),.17,.18)],X.brun,.02)
    O+=ici(fenetre_b(.40,.56),(x1+.03,cy,1.45),G)+ici(bouclier_b((0,0,0),.40),(x1+.05,cy,3.05),G)+[o for y in(.52,2.08) for o in ici(bande_b(.50,1.35),(x1+.10,y,2.45),G)]
    # la roue, son bief gelé, le coursier de bois
    rx,ry,rz=-1.05,-.72,1.22; O+=roue_eau((rx,ry,rz)); O+=madriers('palier',[((rx+k*.34,ry-.58,0),(rx+k*.05,ry-.58,rz-.08),.12,.12) for k in(-1,1)]+[((rx-.26,ry-.58,rz-.10),(rx+.26,ry-.58,rz-.10),.17,.15)],X.brun,.018)
    a,b=V((-3.75,ry,3.05)),V((rx+.05,ry,2.72)); O+=madriers('auget',[(a,b,.50,.06)]+[(a+V((0,k*.25,.13)),b+V((0,k*.25,.13)),.06,.32) for k in(-1,1)],X.planche,.012)+madriers('chevalet',[((x,ry+k*.52,0),(x,ry+k*.24,zz-.06),.12,.12) for x,zz in((-3.45,3.02),(-2.35,2.93)) for k in(-1,1)]+[((x,ry-.42,zz-.10),(x,ry+.42,zz-.10),.12,.13) for x,zz in((-3.45,3.02),(-2.35,2.93))]+[((-3.45,ry+k*.42,.8),(-2.35,ry+k*.34,2.2),.09,.08) for k in(-1,1)],X.brun,.016)
    O+=[biseaute('glacef',[tuple(a+V((.05,-.21,.12))),tuple(b+V((0,-.21,.12))),tuple(b+V((0,.21,.12))),tuple(a+V((.05,.21,.12))),tuple(a+V((.05,-.21,.20))),tuple(b+V((.06,-.21,.20))),tuple(b+V((.06,.21,.20))),tuple(a+V((.05,.21,.20)))],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],X.glace,.01)]
    O+=glacons([(b+V((.02+U(-.04,.06),y,.06)),U(.35,.85)) for y in np.linspace(-.24,.24,7)]+[(a.lerp(b,t)+V((0,-.27,-.03)),U(.10,.42)) for t in np.linspace(.04,.96,17)])
    return O
def moulin(a=-6*pi/180):
    """le moulin à eau pris dans la glace, au toit d'herbe : roue à aubes au soleil, sacs, meules, claie de morue"""
    graine(656); toile_(); r=3.95; p=(.10,.35,0); k=.93; O=ici(moulin_(),p,a,k); L=loc_(p,a,k); A_=[]
    A_+=[objet('glacef',[(x,y,.07) for x,y in((-3.55,-.30),(-3.65,-.95),(-3.1,-1.45),(-2.0,-1.62),(-.9,-1.55),(-.05,-1.45),(.10,-.85),(-.15,-.30))],[tuple(range(8))],X.glace,False)]+rochers([(-3.65,-1.35,.24),(-2.75,-1.78,.22),(-1.75,-1.90,.26),(-.75,-1.86,.20),(.10,-1.62,.24),(.22,-.72,.18),(-3.85,-.45,.22)],31)
    A_+=sechoir_b((2.15,-2.35,0),.08,2.2,1.90)+sacs_b([(.42,-.62,0,.50),(1.92,-.55,0,.54),(2.42,-.50,0,.46),(2.18,-.85,0,.44)])+ici([o for i,(q,z) in enumerate(((.56,0),(.52,.22))) for o in [rond('meuleb',(.05*i,0,z),[(.07,0),(q,0),(q+.02,.03),(q+.02,.17),(q,.20),(.07,.20)],X.dalle,30)]]+troncs_('poignee',[((.40,.05,.40),(.42,.05,.72),.035,.032)],X.boisc2),(-.30,-2.75,.0))
    A_+=mat_b((-2.55,2.15,0),5.0,1.45,.66,a)+tonneau_b((2.75,1.55,0),.22,.56)
    A_+=rochers([(-2.4,1.2,.30),(2.75,2.55,.30),(-.4,3.15,.28),(3.4,-1.2,.20),(-1.6,-3.35,.22)],33)+touffes([(-2.9,-2.4),(.7,-3.7),(3.5,-1.9),(-2.3,3.0),(3.3,.6),(1.4,3.4),(-3.3,.6)],.38,20)+dalles_(lambda x,y:.9 if abs(x-1.05)<.62 else 0,.3,1.8,-1.95,-.35,.42)
    nu=lambda x,y:(lambda q:.92 if abs(q.x-1.05)<.75 and q.y<.1 else .7 if q.x>.7 and q.y<-1.6 else 0)(L(x,y)); O+=ici(A_,p,a,k); return finit(O,r,70,nu,.58)
# ======== les camps
def traineau_b(p,a=0,l=2.1,charge='grumes',trait=1.):
    """un traîneau : patins relevés devant (-Y), traverses, brancards, sa charge"""
    O=[tube('patin',[(k*.42,-l/2-.42,.62),(k*.42,-l/2-.28,.30),(k*.42,-l/2,.10),(k*.42,-l/4,.055),(k*.42,l/2,.055)],lambda u:.058,X.boisc2,res=3) for k in(-1,1)]+madriers('traverse',[((-.52,y,.34),(.52,y,.34),.11,.08) for y in np.linspace(-l*.40,l*.45,4)]+[((k*.42,y,.08),(k*.42,y,.34),.09,.08) for k in(-1,1) for y in np.linspace(-l*.40,l*.45,4)]+[((k*.42,-l/2+.02,.40),(k*.42,l/2+.05,.40),.09,.07) for k in(-1,1)],X.brun,.012)
    O+=troncs_('traverse',[((-.50,-l/2-.42,.62),(.50,-l/2-.42,.62),.045,.045)],X.boisc2)+[tube('cordage',[(k*.42,-l/2-.42,.62),(k*.22,-l/2-.42-.53*trait,.30),(0,-l/2-.42-.93*trait,.06)],.020,X.corde,res=2) for k in(-1,1)]
    if charge=='grumes': O+=troncs_('grume',[((x+U(-.02,.02),-l*.46+U(-.10,.10),z),(x,l*.52+U(-.08,.12),z),.165,.150) for x,z in((-.30,.60),(.02,.61),(.33,.60),(-.14,.87),(.18,.88),(.02,1.13))],X.tronc,X.bout,12)+[tube('cordage',[(x*1.0,y,z) for x,z in((-.50,.42),(-.49,.66),(-.33,1.00),(.02,1.32),(.36,1.00),(.51,.66),(.50,.42))],.024,X.corde,res=2) for y in(-l*.25,l*.28)]
    else: O+=madriers('caisse',[((k*.46,-l*.42,.62),(k*.46,l*.46,.62),.05,.36,(0,0,1)) for k in(-1,1)]+[((-.46,y,.62),(.46,y,.62),.05,.36,(0,0,1)) for y in(-l*.42,l*.46)]+[((-.44,y,.44),(.44,y,.44),.22,.05) for y in np.linspace(-l*.36,l*.40,8)],X.planche,.010)+charge
    return ici(O,p,a)
def camp_bucherons(a=-6*pi/180):
    """le camp des bûcherons : appentis au toit d'herbe, grumes sous la neige, chevalet de sciage, billot et sa hache, traîneau chargé"""
    graine(657); r=3.95; p=(0,.15,0); O=[]; L=loc_(p,a)
    x0,x1,y0,y1=-2.35,.75,.85,2.75; m=(x0+x1)/2; cy=(y0+y1)/2; w=(y1-y0)/2; L_=(x1-x0)/2; zp,h=2.42,1.28; zt=zp+h
    O+=ici(salle_b(-w,w,-L_,L_,zp,h,'tourbe',(.24,.28),181,.26,.32,.40,1.55,X.planche,murs=(0,1),tete=0,croix=.30,arriere=True,sens=2,rive=.28),(m,cy,0),G)+troncs_('faite',[((x0-.45,cy,zt+.30),(x1+.45,cy,zt+.30),.075,.068)],X.pieu)+neige_fil([(x0-.3,cy,zt+.38),(x1+.3,cy,zt+.38)],.08,.06,.62,9)+[boite('nuit',x0+.1,x1-.1,y1-.24,y1-.18,0,zp-.1,X.creux,0)]
    O+=tas_buches((x0+.62,y1-.62,0),0,.75,5,.115)+tas_buches((x0+1.86,y1-.62,0),0,.75,5,.115)+[o for x in(-1.55,-.80,-.05) for o in ici(penche(hache_b(1.15),(0,0,0),'X',-.14),(x,y0+.18,.02),U(-.3,.3))]
    O+=ici(tapis_b((0,0,0),1.05,.62),((x0+x1)/2+.02,y0-.06,1.32))+troncs_('lisse',[((x0+.05,y0-.02,1.32),(x1-.05,y0-.02,1.32),.055,.05)],X.pieu)+ici(banniere_b(.72,1.45),(x1+.12,cy,zp+.18),G)
    # le grand tas de grumes, bouts sciés au soleil
    O+=pile_troncs((2.18,.95,0),.03,2.5,4,.235)
    # le chevalet et la grume qu'on scie, la scie à deux mains
    O+=ici([o for k in(-1,1) for o in madriers('chevalet',[((k*.62,-.38,0),(k*.62,.30,1.02),.11,.10),((k*.62,.38,0),(k*.62,-.30,1.02),.11,.10)],X.brun,.014)]+madriers('chevalet',[((-.62,0,.38),(.62,0,.38),.09,.09)],X.brun,.012)+troncs_('grume',[((-1.30,0,.86),(1.15,0,.86),.225,.205)],X.tronc,X.bout,14)+lame_([(-.62,.98,.006),(.62,.98,.006),(.62,1.12,.006),(.30,1.20,.006),(-.30,1.20,.006),(-.62,1.12,.006)],0,acier())[:0],(-1.55,-1.05,0),.12)
    O+=ici(ici(lame_([(-.70,0,.008),(.70,0,.008),(.72,.12,.008),(.32,.21,.008),(-.32,.21,.008),(-.72,.12,.008)],0,acier())+troncs_('poignee',[((k*.71,0,-.02),(k*.71,0,.42),.030,.028) for k in(-1,1)],X.boisc2),(0,0,0),G),(-1.42,-1.05,.93),.12)
    # le billot, la hache plantée, les bûches fendues
    O+=troncs_('billot',[((.42,-1.72,0),(.42,-1.72,.52),.34,.31)],X.tronc,X.bout,16)+ici(penche(ici(hache_b(1.15,1.1),(0,0,-1.02)),(0,0,0),'Y',2.05),(.42,-1.72,.70),.6)+[o for x,y,t in((1.05,-1.35,.3),(1.10,-1.95,1.2),(.05,-2.25,2.2),(.72,-2.35,2.9),(-.15,-1.55,.9),(1.38,-1.62,2.0)) for o in troncs_('buche',[((x-.22*cos(t),y-.22*sin(t),.095),(x+.22*cos(t),y+.22*sin(t),.095),.10,.095)],X.tronc,X.bout,8)]
    O=ici(O,p,a); A_=traineau_b((-1.55,-2.85,0),G-.18,1.75)+copeaux(-2.3,1.3,-2.3,-.6,46)+mat_b((1.05,2.85,0),4.7,1.45,.66,a)+troncs_('souche',[((2.65,-1.55,0),(2.65,-1.55,.34),.30,.27)],X.tronc,X.bout,13)
    A_+=rochers([(-3.05,.55,.28),(3.25,-.75,.24),(-2.6,3.0,.28),(1.9,-3.05,.24),(3.2,2.5,.26)],35)+touffes([(-3.3,-.6),(2.7,-2.3),(.6,-3.55),(3.5,.6),(-3.2,2.0),(2.4,3.1)],.38,20)
    nu=lambda x,y:(lambda q:.85 if abs(q.x+.4)<1.9 and -2.5<q.y<.9 else 0)(L(x,y)); O+=ici(A_,p,a); return finit(O,r,71,nu,.58)
def rocher_mine(P,g=0):
    """l'éperon : des blocs de falaise, fendus d'aplomb et par lits, aux cassures franches ; (x, y, demi-largeur, bas, hauteur)"""
    O=[]
    for i,(x,y,s_,z,h) in enumerate(P):
        q=np.random.default_rng(5200+g*31+i); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=6,radius=1); p=np.array([v.co[:] for v in bm.verts]); F_=[tuple(v.index for v in f.verts) for f in bm.faces]; bm.free(); t0=float(q.uniform(0,tau))
        D=[(cos(t0+k*G+float(q.normal())*.16),sin(t0+k*G+float(q.normal())*.16),float(q.normal())*.14) for k in range(4)]+[(float(q.normal())*.22,float(q.normal())*.22,1)]+[tuple(q.normal(size=3)*(1,1,.8)) for _ in range(9)]; D=np.array(D); D/=np.linalg.norm(D,axis=1,keepdims=True); k=np.r_[q.uniform(.60,.74,4),q.uniform(.66,.82),q.uniform(.74,.95,9)]; d=np.maximum(p@D.T,.04); r=np.minimum(1/(((d/k)**26).sum(1)**(1/26)),1.05); w=p*r[:,None]; o_=float(q.uniform(0,90))
        n1=np.array([perlin.noise(V(a*2.1)+V((o_,0,0))) for a in w]); n2=np.array([perlin.noise(V(a*5.5)+V((0,o_,0))) for a in w]); n3=np.array([perlin.noise(V(a*14)+V((0,0,o_))) for a in w])
        lit=(w[:,2]*3.1+n1*.9+o_)%1.; fe=np.abs(((w[:,0]*cos(t0+.5)+w[:,1]*sin(t0+.5))*2.0+n1*.8+o_*.7)%1.-.5); m=1+.075*n1+.045*n2+.022*n3-.060*np.clip(1-lit/.16,0,1)-.085*np.clip(1-fe/.055,0,1)
        w=w*m[:,None]*np.array((s_,s_*.88,h)); O.append(objet('roc',[(x+a,y+b,z+c) for a,b,c in w],F_,X.roche,True))
    return O
def lanterne_b(p,s=1.): return ici([boite('fondl',-.10,.10,-.10,.10,0,.04,X.fer,.01),boite('ambre',-.075,.075,-.075,.075,.04,.28,X.ambre,0),boite('toitl',-.12,.12,-.12,.12,.28,.33,X.fer,.02)]+[boite('montl',x-.012,x+.012,y-.012,y+.012,.02,.30,X.fer,0) for x in(-.09,.09) for y in(-.09,.09)]+[tube('anse',[(-.07,0,.32),(0,0,.44),(.07,0,.32)],.012,X.fer,res=1)],p,0,s)
def pioche_b(h=1.25): return troncs_('manche',[((0,0,0),(0,0,h),.032,.028)],X.boisc2,None,8,.03)+[tube('picb',[(-.44,0,h-.20),(-.22,0,h-.07),(0,0,h-.03),(.22,0,h-.07),(.44,0,h-.20)],lambda u:.046*(1-abs(2*u-1)*.75),acier(),res=2)]
def pepite_(p,i): return roc(p,(U(.045,.085),U(.040,.070),U(.035,.060)),7100+i,X.pepite)
def camp_mineurs(a=-6*pi/180):
    """le camp des mineurs : la galerie boisée dans le rocher, le traîneau de minerai, les pics"""
    graine(658); r=3.95; p=(0,.10,0); L=loc_(p,a); O=rocher_mine([(.95,2.15,1.55,1.0,2.35),(-1.05,2.35,1.30,.55,2.05),(2.45,1.75,1.15,.55,1.75),(.10,2.55,1.35,1.5,2.75),(1.75,2.75,1.15,1.25,2.35),(-2.05,1.55,.80,.25,1.10),(2.75,.55,.75,.25,1.00),(-1.35,1.05,.62,.30,1.35),(1.95,.70,.70,.35,1.45)],7)
    # le portail : trois cadres, le chapeau, la nuit, les planches du toit
    c=.30; yf=-.05; O+=[boite('nuit',c-.78,c+.78,yf+.55,yf+.62,0,2.45,X.creux,0),boite('nuit',c-.95,c-.80,yf+.1,yf+1.0,0,2.45,X.creux,0),boite('nuit',c+.80,c+.95,yf+.1,yf+1.0,0,2.45,X.creux,0)]
    for y in(yf,yf+.42): O+=madriers('cadre',[((c+k*.92,y,0),(c+k*.76,y,2.42),.24,.24) for k in(-1,1)]+[((c-1.22,y,2.52),(c+1.22,y,2.52),.27,.27)],X.brun,.03)
    O+=[o for k in(-1,1) for o in liens((c+k*.80,yf,2.50),.21,4,(1,0,0))]+planche_sculptee((c-1.18,yf-.16,2.54),(c+1.18,yf-.16,2.54),.26,.06,(0,-1,0),2,pas=.42,marge=.10)
    O+=toit_b(c-1.05,c+1.05,yf-.55,yf+1.2,2.72,.78,.30,.10,'tourbe',(.34,.34),191,.26,True,False,sens=2)+faite_b(c,yf-.80,yf+1.26,3.50)+madriers('jambe',[((c+k*1.08,yf-.05,1.75),(c+k*1.08,yf-.62,2.62),.13,.13) for k in(-1,1)],X.brun,.016)+ramure((c,yf-.86,3.74),.85)
    O+=lanterne_b((c+1.02,yf-.42,1.85),1.1)+[tube('corde',[(c+1.02,yf-.42,2.32),(c+1.02,yf-.42,2.62)],.012,X.corde,res=1)]+feu_lueur((c+.55,yf-.55,1.75),20,.10)+ici(bande_b(.56,1.55),(c-1.02,yf-.17,2.36))
    # rails de rondins, traîneau de minerai, tas de pierre et de pépites, pics
    O+=troncs_('rail',[((c+k*.36,yf+.5,.06),(c+k*.36-.25,-2.4,.06),.055,.050) for k in(-1,1)],X.boisc2)+madriers('traverse',[((c-.58-.09*i,yf+.2-.42*i,.035),(c+.58-.09*i,yf+.2-.42*i,.035),.14,.06) for i in range(6)],X.brun,.012)
    mi=lambda n,x,y,z,rx,ry:[pierre((x+U(-rx,rx),y+U(-ry,ry),z+U(0,.10)),U(.13,.20),800+i,False) for i in range(n)]+[pepite_((x+U(-rx,rx),y+U(-ry,ry),z+U(.12,.24)),i) for i in range(22)]
    O+=traineau_b((-.12,-1.95,0),-.10,1.35,mi(10,0,.02,.62,.30,.42))
    O+=[pierre((-2.15+U(-.5,.5),-1.05+U(-.4,.4),0),U(.20,.32),820+i,False) for i in range(9)]+[pierre((-2.15+U(-.28,.28),-1.05+U(-.22,.22),.26),U(.18,.26),840+i,False) for i in range(5)]+[pepite_((-2.15+U(-.38,.38),-1.05+U(-.30,.30),U(.36,.50)),40+i) for i in range(16)]
    O+=[o for x,y,t,q in((1.72,-.42,.1,-.20),(2.05,-.40,-.2,-.24),(-1.10,-.30,.3,-.20)) for o in ici(penche(pioche_b(1.35),(0,0,0),'X',q),(x,y,.0),t)]+tonneau_b((2.55,-.95,0),.25,.62)+panier((1.95,-1.25,0),.30,.36)+madriers('etai',[((1.35+.25*i,-2.35,.09+.0*i),(1.35+.25*i,-1.55,.09),.19,.16) for i in range(4)]+[((1.48+.25*i,-2.33,.26),(1.48+.25*i,-1.57,.26),.19,.16) for i in range(3)],X.boisc2,.02)
    O+=vasque((-2.55,.25,0),.85,20)
    O=ici(O,p,a); A_=mat_b((-2.65,1.35,0),4.7,1.45,.66,a)+rochers([(-3.2,-.45,.26),(3.3,-.35,.26),(-1.2,-2.95,.22),(2.55,-2.75,.24),(-2.8,2.4,.36)],37)+touffes([(-3.3,-1.7),(3.2,-1.7),(.9,-3.5),(-2.1,-2.75),(3.5,1.2),(-3.3,.9)],.38,20)
    nu=lambda x,y:(lambda q:.9 if abs(q.x-.1)<.85 and q.y<.2 else .5 if q.y<.2 and abs(q.x)<2.6 and q.y>-2.4 else 0)(L(x,y)); O+=ici(A_,p,a); return finit(O,r,72,nu,.58)
# ======== la ferme et le champ
def m_feuille_b(nom,a,b,c,givre=.35):
    """une feuille givrée"""
    m=F(nom,a,b,c); t=m.node_tree; p=t.nodes.get('Principled BSDF')
    if p and p.inputs['Base Color'].links: s_=p.inputs['Base Color'].links[0].from_socket; L(t,_poudre(t,s_,givre,.50,6.),p.inputs['Base Color'])
    return clair(m,.30)
def cultures():
    if hasattr(X,'chou'): return
    X.chou=m_feuille_b('choub',(.055,.085,.050),(.115,.165,.095),(.225,.290,.190)); X.choc=m_feuille_b('chouc',(.12,.16,.075),(.21,.27,.13),(.34,.40,.22),.2); X.orgev=clair(F('orgev',(.075,.095,.022),(.150,.180,.045),(.270,.300,.095)),.35); X.orge=clair(F('orgeb',(.27,.180,.060),(.46,.33,.125),(.66,.52,.25)),.35); X.terreb=m_uni('terreb',(.095,.062,.040),.95,0,.55,9)
    for m in(X.chou,X.choc,X.orgev,X.orge,X.terreb): veille(m)
def chou_b(p,s=.2):
    """un chou : trois rangs de feuilles en coupe, la pomme au milieu"""
    O=[]; vs=[];fs=[]
    for n,R,z1,o in((6,1.0,.30,.0),(6,.78,.55,.5),(5,.55,.72,.2)):
        for i in range(n):
            t=tau*(i+o)/n+U(-.12,.12); k=len(vs); w=.52
            for u,rr,zz in((0,.10,.05),(.45,.62,z1*.55),(.85,1.0,z1),(1.0,1.08,z1*.92)):
                for v in(-1,0,1): q=t+v*w*(.35+.65*sin(pi*min(1,u*.75+.12))); rad_=R*rr*(1-.06*abs(v)); vs.append((p[0]+s*rad_*cos(q),p[1]+s*rad_*sin(q),p[2]+s*(zz+.10*abs(v)*u)+U(-.004,.004)))
            fs+=[(k+3*j+v,k+3*j+v+1,k+3*j+v+4,k+3*j+v+3) for j in range(3) for v in(0,1)]
    return [objet('chou',vs,fs,X.chou,True)]+[o_ for o_ in spheres([(p[0],p[1],p[2]+s*.42)],s*.46,X.choc,3)]
def orge_b(P,h,mat,epis=False,n=9):
    """des touffes d'orge serrées, dans un seul maillage ; epis : l'épi penché et ses barbes"""
    g=hasard(); vs=[];fs=[]
    for x,y,z in P:
        for _ in range(n):
            a=float(g.uniform(0,tau)); q=V((x+float(g.normal())*.055,y+float(g.normal())*.045,z)); H=h*float(g.uniform(.72,1.12)); d=V((cos(a),sin(a),0)); w=V((-d.y,d.x,0)); C=[q,q+d*.05*H+Z*H*.55,q+d*.16*H+Z*H*.95,q+d*.30*H+Z*H*(1.02 if not epis else .97)]; e=(.012,.012,.010,.002) if not epis else (.009,.008,.007,.004); k=len(vs)
            for c,l in zip(C,e): vs+=[c-w*l,c+w*l]
            fs+=[(k+2*j,k+2*j+1,k+2*j+3,k+2*j+2) for j in range(3)]
            if epis:
                c=C[3]; u=(d*.85-Z*.35).normalized(); k=len(vs); n_=w.cross(u); vs+=[c-w*.020,c+n_*.020,c+w*.020,c+u*.13]; fs+=[(k,k+1,k+3),(k+1,k+2,k+3)]
                for b in(-1,0,1): k=len(vs); s_=c+u*.06; vs+=[s_-w*.004,s_+w*.004,c+u*.26+w*.05*b+n_*.03]; fs.append((k,k+1,k+2))
    return [objet('orge',[tuple(v) for v in vs],fs,mat,False)] if vs else []
def epouvantail_b(p,a=0):
    """l'épouvantail : une perche, une cape du camp, un crâne d'élan de paille"""
    O=troncs_('perche',[((0,0,0),(0,0,1.95),.048,.042),((-.62,0,1.38),(.62,0,1.42),.038,.034)],X.pieu); f0=U(0,6)
    O.append(etoffe('drapeb',lambda u,v:((u-.5)*(1.06-.16*sin(pi*min(1,v*1.6))+.34*v*v),-.06-.05*sin(u*13+f0)*v-.10*sin(pi*u),1.46-.86*v-.12*abs(sin(u*9+f0))*(v>.9)),18,10)); O.append(etoffe('drapeb',lambda u,v:((u-.5)*(1.06-.16*sin(pi*min(1,v*1.6))+.30*v*v),.06+.04*sin(u*11+f0)*v+.06*sin(pi*u),1.46-.78*v),14,8))
    return ici(O+[rond('paille',(0,0,1.50),[(.06,0),(.14,.06),(.165,.18),(.11,.31),(.001,.35)],X.paille_,14)]+gerbe_((0,0,1.50),[(.08,-.12),(.14,.06),(.165,.18),(.09,.33)],110,.18)+ramure((0,.02,1.78),.42)+liens((0,0,1.50),.09,3)+[tube('oeilp',[(k*.06,-.155,1.70),(k*.065,-.165,1.66)],.020,X.noir,res=1) for k in(-1,1)],p,a)
def ferme(etape=3):
    """la ferme : planches d'orge et de choux bordées de rondins, claie de coudrier, grange basse au toit d'herbe ; etape 0 à 2 : le champ qui pousse"""
    graine(659); cultures(); toile_(); s=2.62; r=3.95; O=[boite('lab',-s,s,-s,s,-.02,.04,X.terreb,0)]; al=-.35
    # les planches : à gauche l'orge, à droite les choux
    B=[(-s+.10,al-.30,y,y+.78) for y in np.arange(-s+.10,s-.6,.87)]+[(al+.30,s-.10,y,y+.78) for y in np.arange(-s+.10,.2,.87)]; g=hasard()
    for x0,x1,y0,y1 in B:
        nx,ny=max(4,int((x1-x0)/.10)),8; vs=[]
        for j in range(ny+1):
            for i in range(nx+1): u,v=i/nx,j/ny; b=min(1,min(u,1-u)*(x1-x0)/.10,min(v,1-v)*.78/.10); vs.append((x0+(x1-x0)*u,y0+.78*v,.03+.13*b**.5+.022*float(g.normal())+.030*b*cos(v*tau*(3 if x0<al else 2))))
        O.append(objet('planchet',vs,[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)],X.terreb,True))
        if etape: O+=troncs_('bordure',[((x0-.05,y,.07),(x1+.05,y,.07),.052,.046) for y in(y0-.035,y1+.035)],X.tronc,X.bout,8)
        if etape and x0<al: O+=orge_b([(float(x)+U(-.03,.03),y0+.13+.26*q,.13) for x in np.arange(x0+.10,x1-.05,.115) for q in range(3)],{1:.16,2:.42,3:.66}[etape],X.orgev if etape<3 else X.orge,etape==3,{1:5,2:8,3:9}[etape])
        elif etape: O+=[o for q in(0,1) for x in np.arange(x0+.20+.17*q,x1-.12,.36) for o in chou_b((float(x)+U(-.03,.03),y0+.20+.38*q,.13),{1:.075,2:.140,3:.195}[etape]*U(.88,1.12))]
    if etape==0: O+=[x for x in __import__('chantier').piquets([(-s*.98,-s*.98),(s*.98,-s*.98),(s*.98,s*.98),(-s*.98,s*.98)])]
    # la claie de coudrier, l'entrée, l'allée
    q=s+.17; O+=claie([(al-.42,-q),(-q,-q),(-q,q),(-.95,q)],.52,.40)+claie([(al+.42,-q),(q,-q),(q,.65)],.52,.40)
    for k in(-1,1): O+=troncs_('portail',[((al+k*.42,-q-.02,0),(al+k*.42,-q-.02,1.45),.090,.078)],X.brun)+liens((al+k*.42,-q-.02,1.15),.092,3)
    if etape: O+=dalles_(lambda x,y:.95 if abs(x-al)<.22 else 0,al-.22,al+.22,-3.3,.95,.40)
    if etape:   # la grange basse, ouverte au soleil, pleine de foin
        x0,x1,y0,y1=-.35,2.60,1.10,2.75; m=(x0+x1)/2; cy=(y0+y1)/2; w=(y1-y0)/2; L_=(x1-x0)/2; zp,h=1.72,1.12; zt=zp+h
        O+=ici(salle_b(-w,w,-L_,L_,zp,h,'tourbe',(.24,.28),195,.24,.26,.30,1.47,X.planche,murs=(0,1),tete=0,croix=.26,arriere=True,sens=2,rive=.25),(m,cy,0),G)+troncs_('faite',[((x0-.4,cy,zt+.30),(x1+.4,cy,zt+.30),.065,.058)],X.pieu)+neige_fil([(x0-.3,cy,zt+.37),(x1+.3,cy,zt+.37)],.07,.05,.62,9)+[boite('nuit',x0+.1,x1-.1,y1-.22,y1-.16,0,zp-.1,X.creux,0)]
        O+=foin_b((x0+.72,cy+.10,0),.55,.85)+foin_b((x1-.62,cy+.15,0),.48,.70)+tonneau_b((m+.25,y0+.32,0),.19,.48)
        O+=epouvantail_b((1.35,-.95,.12),.18)+ici(banniere_b(.62,1.10),(x1+.12,cy,zp+.18),G)
        if etape==3: O+=ici(tapis_b((0,0,0),.95,.50),(1.05,y0-.05,1.18))+ici(tapis_b((0,0,0),.62,.50),(2.10,y0-.05,1.18))+troncs_('lisse',[((x0,y0-.02,1.18),(x1,y0-.02,1.18),.045,.04)],X.pieu)
        if etape==3: O+=ici(traineau_b((0,0,0),0,1.15,[o for i in range(9) for o in chou_b((U(-.28,.28),U(-.38,.40),.56+.10*(i%3)),.17)],.35),(1.75,-3.22,0),G-.05)+sacs_b([(-1.55,-3.18,0,.40),(-1.98,-3.22,0,.36)])
    if etape==3: O+=mat_b((-s-.10,s+.05,0),4.0,1.30,.58,0)
    O+=rochers([(-3.3,1.2,.20),(3.25,-.8,.17),(-1.2,-3.45,.15),(3.1,2.4,.22)],41)+touffes([(-3.35,-1.4),(3.3,.5),(.6,-3.55),(-2.2,3.3),(1.8,3.3),(-3.2,2.6)],.32,18)
    nu=lambda x,y:.85 if abs(x-al)<.35 and y<1 else (.55 if etape else .30) if max(abs(x),abs(y))<s else 0.; return finit(O,r,73,nu,.42 if etape else .46,.055)
# ======== les chantiers
def portique_b(w,zp,h,y=0.,z0=.30):
    """une ferme de charpente : deux poteaux, l'entrait, les arbalétriers croisés au faîte, l'entrait retroussé, les aisseliers (bois neuf)"""
    k=h/w; return madriers('ferme',[((s*w,y,z0),(s*w,y,zp),.21,.21) for s in(-1,1)]+[((-w-.24,y,zp+.08),(w+.24,y,zp+.08),.19,.20)]+[((s*(w+.30),y+s*.05,zp+.16-k*.30),(-s*.20,y+s*.05,zp+.16+h+k*.20),.17,.17,(0,1,0)) for s in(-1,1)]+[((-w*.47,y-.10,zp+h*.56),(w*.47,y-.10,zp+h*.56),.15,.10,(0,1,0))]+[((s*w,y,zp-.72),(s*(w-.62),y,zp),.12,.12,(0,1,0)) for s in(-1,1)],X.boisc2,.018)
def chantier_b(c,etape):
    """les Boréens bâtissent en charpentiers : le solin de pierre et une ferme assemblée à terre ; les fermes qu'on lève à la corde ; la carcasse voligée, à demi close, à demi couverte de bardeaux"""
    from chantier import piquets
    graine(761+etape+int(c*10)); g=c>3; a=c; k=c/3.55; w,L_,cy=(1.78,3.10,.95) if g else (1.18,2.00,.55); zp,h=(2.62,1.95) if g else (2.05,1.30); n=5 if g else 4; Y=[-L_+2*L_*i/(n-1) for i in range(n)]; O=[]; so=.46 if etape else .27
    # le solin, l'ouverture de la porte au milieu de la façade (en repère du corps : -X devant, +Y à gauche)
    C=[(-w,L_),(-w,.55),(-w,-.55),(-w,-L_),(w,-L_),(w,L_)]; M_=[(0,1),(2,3),(3,4),(4,5),(5,0)]
    for q,(i,j) in enumerate(M_):
        A,B=C[i],C[j]
        if etape==0 and q in(1,2): B=(A[0]+(B[0]-A[0])*.45,A[1]+(B[1]-A[1])*.45)
        O+=mur_pierre(A,B,so,.21,.44,.24)
    if etape==0: O+=ici(penche(portique_b(w*.92,zp*.92,h*.92,0.,0.),(0,0,0),'X',-G),(-.05,-L_*.62 if g else -L_*.72,.30),0)+madriers('cale',[((x,y,.09),(x+.55,y,.09),.18,.17) for x in(-w*.8,w*.8-.55) for y in((-L_*.45,L_*.35) if g else(-L_*.55,L_*.30))],X.brun,.02)
    m={0:0,1:(3 if g else 2),2:n}[etape]; Yl=Y[::-1][:m]                                                                      # on lève en partant de la gauche
    for y in Yl: O+=portique_b(w,zp,h,y,so-.03)
    if m:
        y0,y1=Yl[-1]-.24,Yl[0]+.24; lon=[((s*w,y0,zp+.26),(s*w,y1,zp+.26),.17,.16) for s in(-1,1)]+([((0,y0-.1,zp+h+.10),(0,y1+.1,zp+h+.10),.15,.16)]+[((s*w*.52,y0,zp+.30+h*.48),(s*w*.52,y1,zp+.30+h*.48),.13,.13) for s in(-1,1)] if etape==2 or not g else [])
        O+=madriers('panne',lon,X.boisc2,.016)+madriers('lisse',[((s*w,y0+.2,zp*.55),(s*w,y1-.2,zp*.55),.11,.10) for s in(-1,1)],X.boisc2,.012)
        O+=[o for y in Yl for s in(-1,1) for o in liens((s*w,y,zp+.02),.155,2,(0,1,0),.016)]
    if etape==1:   # la ferme suivante, à demi levée : deux cordes la tirent, deux perches la poussent
        y=Y[n-1-m]; q=.25; f=lambda x,z:V((x,y-sin(q)*(z-so),so+cos(q)*(z-so))); O+=ici(penche(ici(portique_b(w,zp,h,0.,0.),(0,0,-.0)),(0,0,0),'X',q),(0,y,so))
        zt=Yl[-1]; O+=[tube('cordage',[f(s*w*.9,zp+.15+so),V((s*w*.9,(y+zt)/2,zp+.62)),V((s*w*.9,zt,zp+.40))],.022,X.corde,res=2) for s in(-1,1)]+troncs_('perche',[(f(s*w*.55,zp+.1+so)-Z*.08,(s*(w+.15),f(0,zp+so).y-1.35*k-.2,0),.050,.058) for s in(-1,1)],X.pieu)
    if etape==2:
        kz=h/w; ha=lambda x:zp+.27+h*(1-abs(x)/w); e_=.36; P=lambda s,x,y,dz=0.:(s*x,y,ha(x)+dz)                         # les voliges, puis les bardeaux qui montent
        nv=int((w+e_)/.235)
        for s in(-1,1): O+=madriers('volige',[((s*x,y0-.16+U(-.05,.05),ha(x)+.06),(s*x,y1+.16+U(-.05,.05),ha(x)+.06),.13,.045,(s*kz,0,1)) for x in[(w+e_)*(1-(i+.5)/nv) for i in range(nv)]],X.boisc2,.006)+chevrons((s*(w+e_),y0,ha(w+e_)),(s*(w+e_),y1,ha(w+e_)),V((-s,0,kz)),max(5,round(2*L_/.42)),.60,.085,X.boisc2)
        ya,yb,ym=y0-.20,y1+.20,Y[n//2]-.15; x0=w+e_+.04; xm=w*.46
        O+=pan_b(P(-1,x0,yb,.10),P(-1,x0,ym,.10),P(-1,.02,ym+.02,.10),P(-1,.02,yb,.10),'bardeau',.20,711)+pan_b(P(-1,x0,ym,.10),P(-1,x0,ym-L_*.52,.10),P(-1,xm,ym-L_*.40,.10),P(-1,xm,ym,.10),'bardeau',.16,717)+pan_b(P(1,x0,ya,.10),P(1,x0,yb,.10),P(1,.02,yb,.10),P(1,.02,ya,.10),'bardeau',.22,721)
        # les murs : clos derrière et à gauche, les planches avancent en façade
        O+=ici(bardage(-L_,L_,so-.03,zp,.02,.23,X.boisc2),(w,0,0),G)+dos(bardage(-w,w,so-.03,0,0,.23,X.boisc2,haut_=lambda x:zp+h*(1-abs(x)/w)-.05),0,L_-.06)+ici(bardage(-L_,-.62,so-.03,zp,.04,.22,X.planche),(-w,0,0),-G)+ici(bardage(.62,L_*.62,so-.03,0,.04,.22,X.boisc2,haut_=lambda x:zp*(1.02-.42*(x-.62)/L_)+U(-.10,.10)),(-w,0,0),-G)
        if g: O+=dragon((0,y0-.42,zp+h+.12),1.10,0)+madriers('rive',[((s*(w+.42),ya-.05,ha(w+.42)+.02),(-s*.06,ya-.05,ha(0)+.12),.30,.12,(0,1,0)) for s in(-1,1)],X.sculpte,.022)
        else: O+=madriers('rive',[((s*(w+.42),ya-.05,ha(w+.42)+.02),(-s*.26,ya-.05,ha(0)+.30),.24,.11,(0,1,0)) for s in(-1,1)],X.sculpte,.02)
    O=ici(O,(0,cy,0),G); f=cy-w                                                                                              # f : le nu de la façade
    if etape:   # l'échafaud et l'échelle, devant la droite de la façade
        x0,x1=(L_*.20,L_*.98) if etape==2 else (-L_*1.02,-L_*.24); hz=zp*.60; X_=np.linspace(x0,x1,3 if g else 2); O+=troncs_('perche',[((x,f-.95,0),(x+U(-.04,.04),f-.93,hz+U(.75,1.15)),.058,.046) for x in X_]+[((x,f-.42,0),(x,f-.42,hz+.02),.052,.046) for x in X_]+[((x,f-1.12,hz),(x,f+.02,hz),.045,.042) for x in X_]+[((x0-.18,f-.99,hz+.62),(x1+.18,f-.99,hz+.60),.040,.036),((x0,f-1.0,.15),(x1,f-1.0,hz),.038,.034)],X.pieu)
        O+=madriers('plk',[((x0-.24+U(-.08,.08),f-.86+.20*i,hz+.07),(x1+.22+U(-.08,.08),f-.86+.20*i,hz+.07),.185,.05) for i in range(3)],X.boisc2,.008)+[o for x in X_ for o in liens((x,f-.95,hz),.066,3)]+echelle_b((x0+(x1-x0)*.36,f-1.75,0),(x0+(x1-x0)*.36,f-1.04,hz+.42),.40)
    # les réserves : grumes, planches, moellons, l'établi du charpentier, le traîneau
    O+=pile_troncs((a*1.12,-a*.52,0),.04,1.95*k+.25,(4,3,3)[etape] if g else 3,.185 if g else .15)+pile_planches_b((-a*.42,-a*1.16,0),.06,2.0*k+.15)
    O+=[pierre((a*.52+U(-.42,.42)*k,-a*1.20+U(-.30,.30)*k,z),U(.16,.27)*(.7+.3*k),900+i+int(z*50),False) for i in range((11,8,6)[etape]) for z in((0,.17) if i%3==0 else (0,))]
    O+=ici(treteau_b((-.42*k-.1,0,0),G,.7,.62)+treteau_b((.42*k+.1,0,0),G,.7,.62)+madriers('piece',[((-1.0*k-.15,0,.78),(1.0*k+.15,0,.78),.19,.18)],X.boisc2,.02)+ici(penche(ici(hache_b(.95),(0,0,-.92)),(0,0,0),'Y',2.2),(.22,.02,.98),.4),(-a*1.08,-a*.28,0),G+.10)+[o for o in copeaux(-a*1.30,-a*.86,-a*.60,a*.05,26 if g else 14)]
    if g and etape<2: O+=traineau_b((-a*1.10,a*.72,0),.25,1.7)
    if g and etape==1: O+=troncs_('billot',[((a*.12,-a*.92,0),(a*.12,-a*.92,.42),.34,.32)],X.tronc,X.bout,15)+dragon((a*.12,-a*.92,.40),1.05,-.25,neige=False)+copeaux(-.2,1.1,-a*1.12,-a*.72,30)
    r=5.30 if g else 3.62; O+=mat_b((-a-.12,-a-.22,0) if not g else (-a*.98,-a*.98,0),{0:1.9,1:3.0,2:4.0}[etape]*(1 if g else .86),1.05 if g else .92,.46,0)
    O+=touffes([(r*.93*cos(t),r*.93*sin(t)) for t in(-2.75,-1.95,-1.15,-.35,.5,1.4,2.5)],.34,16)+rochers([(r*.88*cos(t),r*.88*sin(t),.17+.06*k) for t in(-1.60,-.12,2.95)],60+etape)
    if etape==0: O+=piquets([(-a*.98,-a*.55),(a*.98,-a*.55),(a*.98,a*.98),(-a*.98,a*.98)])
    nu=lambda x,y:.95 if abs(x)<L_ and abs(y-cy)<w else (.75 if -a*1.25<y<f and abs(x)<a*.8 else 0); return finit(O,r,74+etape+(0 if g else 5),nu,.60,.075)
P2,P3=BB.P2,BB.P3
BB.PLANS_BOREENS|={'caserne':(caserne,17.0,16.0,7.2,10.4),'archerie':(archerie,17.0,15.4,7.2,9.8),'ecurie':(ecurie,17.0,15.4,7.2,9.8),'atelier-siege':(atelier_siege,17.0,16.0,7.2,10.4),'temple':(temple,17.4,15.6,7.4,10.0),
 'moulin':(moulin,*P2),'camp-bucherons':(camp_bucherons,*P2),'camp-mineurs':(camp_mineurs,*P2),'ferme':(ferme,*P2),**{f'chantier-grand-{e}':(lambda e=e:chantier_b(3.55,e),15.4,11.6,7.2,6.2) for e in range(3)},**{f'chantier-petit-{e}':(lambda e=e:chantier_b(2.25,e),11.0,9.4,5.2,5.0) for e in range(3)},
 **{f'champ-{e}':(lambda e=e:ferme(e),*P2) for e in range(3)}}
