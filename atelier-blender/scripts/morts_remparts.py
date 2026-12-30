# morts_remparts.py : les murs, portails et tours des Morts-vivants : pierre noire crénelée hérissée de fer, grandes côtes en guise de contreforts, frise de crânes,
# meurtrières qui luisent, bannières en loques ; le portail s'ouvre sous le crâne d'un géant. remparts.py l'ajoute à ses PEUPLES : `morts_remparts.ajoute(globals())`. Mêmes pièces, même repère (voir son en-tête).
import math; from math import sin,cos,pi,tau
def ajoute(g):
    import morts_bat2 as M2
    globals().update({k:v for k,v in g.items() if not k.startswith('__')}); globals().update({k:v for k,v in vars(M2).items() if not k.startswith('__') and (k not in g or getattr(v,'__module__','').startswith('morts'))},M2=M2)
    g['PEUPLES'].update(mort=dict(dossier='morts/',matieres=M2.MO_.matieres_mor,module=mor_module,joint=mor_joint,tourelle=mor_tourelle,tour_porte=mor_tour_porte,porte=mor_porte,vantail=mor_vantail,tour=mor_tour))
ZC=2.78                               # le dessus du mur, sous le parapet
# ======== le mur
def mor_pieu(p,h=.42): return rond('pieu',tuple(p),[(.040,0),(.060,.03),(.034,.08),(.030,h*.45),(.001,h)],X.rouille,6)
def mor_parapet(x0,x1,saute=lambda x:False):
    """les merlons des deux bords, leur pointe de fer ; saute : là où ils sont tombés"""
    n=max(1,round((x1-x0)/(T/3))); pas=(x1-x0)/n; B=[];C=[];O=[]
    for i in range(n):
        x=x0+(i+.5)*pas
        if saute(x): continue
        for s in(-1,1): y=s*(EP-.02); B.append(((x,y,ZC+.40),(pas*.30,.125,.21),0)); C.append(((x,y,ZC+.645),(pas*.345,.165,.045),0)); O+=[mor_pieu((x,y,ZC+.67),.40)] if i%2==0 else []
    m=max(1,round((x1-x0)/.62)); l=(x1-x0)/m; return blocs('merlon',B,X.noire2,.24,.08)+blocs('chapeau',C,X.taillee,.4,.05)+blocs('parapet',[((x0+(i+.5)*l,s*(EP-.02),ZC+.10),(l/2-.008,.135,.11),0) for i in range(m) for s in(-1,1) if not saute(x0+(i+.5)*l)],X.noire2,.26,.07)+O
def mor_corps(x0,x1,h=ZC,frise=True):
    """un pan : le talus, l'appareil noir, la moulure pâle et son rang de crânes, le chemin de ronde"""
    l=x1-x0; O=mur_pierre((x0,0),(x1,0),.46,EP+.13,.62,.44,0,X.grise)+mur_pierre((x0,0),(x1,0),h-.52,EP-.02,.56,.36,.46,X.noire2)+[boite('coeur',x0,x1,-EP+.08,EP-.08,0,h-.04,X.joint,0)]
    n=max(1,round(l/.54)); w=l/n; O+=blocs('moulure',[((x0+(i+.5)*w,s*(EP-.02),h-.01),(w/2-.007,.20,.075),0) for i in range(n) for s in(-1,1)],X.taillee,.34,.06)+blocs('ronde',[((x0+(i+.5)*w,0,h-.04),(w/2-.012,EP-.18,.05),0) for i in range(n)],X.dalle,.3,.10)
    if frise: k=max(1,round(l/.40)); O+=[o for i in range(k) for s in(-1,1) for o in crane_b((x0+(i+.5)*l/k,s*(EP+.05),h-.235),.255,pi*(s>0),.05,petit=True)]
    return O
def mor_cote(x,h=ZC+.30,g=0):
    """tous les pans : une grande côte de chaque côté, le pied dans son sabot de pierre, la pointe au-dessus du parapet"""
    return ici(deux(lambda:cote((0,-EP-.62,.12),(0,-EP+.06,h+.36),.50,.155,(0,-.86,.40),(.03,.62),(.30,.80),X.os,.42,24)+blocs('sabot',[((0,-EP-.58,.14),(.23,.27,.17),0)],X.taillee,.32,.10)),(x,0,0))
def mor_niche(x,g=0):
    """une niche et son mort enchaîné"""
    og=ogive(.62,1.62); return ici([objet('nuit',[(q,-EP-.005,z) for q,z in og],[tuple(range(len(og)))],X.noir,False)]+ici(voussoirs(og,.11,.20,X.taillee,.22,.10),(0,-EP,0))+gisant((0,-EP-.07,.0),1.36,0,'croise')+[tube('chaine',[(-.20,-EP-.20,.72),(0,-EP-.26,.64),(.20,-EP-.20,.72)],.022,X.rouille,res=1)]+blocs('appui',[((0,-EP-.10,-.05),(.42,.20,.06),0)],X.taillee,.3,.06),(x,0,.62))
def mor_baie(x,z=1.02,h=1.02): return baie(.27,h,True,False,.10,.12,p=(x,-EP-.01,z))
def mor_ban(x,l=.58,h=1.42,g=0,z=ZC-.42): return ici(banniere_m(l,h,True,g,2),(x,-EP-.10,z))
def mor_module(l,v,e):
    a,b=-l/2,l/2; g=int(v*3+l*7)
    if e==2:   # l'assise, quelques blocs du second rang, la terre rejetée
        c=l*(.12 if v%2 else -.10); O=mur_pierre((a,0),(b,0),.46,EP+.13,.62,.44,0,X.grise)+mur_pierre((a,0) if v%2 else (c,0),(c,0) if v%2 else (b,0),.38,EP-.02,.56,.36,.45,X.noire2)+[boite('coeur',a,b,-EP+.08,EP-.08,0,.40,X.joint,0)]
        return O+(blocs('reserve',[((-.30+.42*(i%2)+.16*z,-1.12-.34*(i//2),.15+.28*z),(.20,.16,.14),U(-.12,.12)) for z,m in((0,4),(1,1)) for i in range(m)],X.taillee,.22,.10) if v%2 else tas_os((0,-1.25,0),G+.08,min(1.35,l*.5),3,.10)+[rond('motte',(.1,1.05,-.03),[(.55,0),(.42,.14),(.2,.26),(.001,.30)],X.terrem,14)])
    if e==3:   # le mur aux trois quarts, l'échafaud
        O=mur_pierre((a,0),(b,0),.46,EP+.13,.62,.44,0,X.grise)+mur_perce(a,b,.45,lambda x:2.05+.26*sin(x*3.3+v*2)-.45,(),0,EP-.02,.56,.36,X.noire2)+[boite('coeur',a,b,-EP+.08,EP-.08,0,1.5,X.joint,0)]
        return O+etais(l,2.25)
    if e==1:   # la brèche : le mur tombé en escalier, une côte brisée, les moellons au pied
        c=l*(.06 if v%2 else -.05); w=l*.30; H=lambda x:.10+(ZC-.75)*min(1,max(0,(abs(x-c)-w*.25)/(w*.75)))**1.15; O=mor_corps(a,c-w)+mor_corps(c+w,b)+mor_parapet(a,c-w*1.05)+mor_parapet(c+w*1.05,b)+mor_cote(a,g=g)
        O+=mur_pierre((c-w,0),(c+w,0),.46,EP+.13,.62,.44,0,X.grise)+mur_perce(c-w,c+w,.45,H,(),0,EP-.02,.50,.34,X.noire2)+[boite('coeur',c-w,c+w,-EP+.10,EP-.10,0,.52,X.joint,0)]
        O+=blocs('chute',[((c+U(-w,w),s*(EP+.45)+U(-.26,.26),U(.10,.15)),(U(.13,.22),U(.11,.17),U(.10,.15)),U(0,3)) for s in(-1,1) for i in range(9 if s<0 else 6)],X.noire2,.3,.16)+cote((c-w*.7,-EP-.85,.12),(c+w*.95,-EP-.55,.30),.42,.12,(0,-.4,.9),(.03,),(.4,),X.os,.40,20)+crane_b((c+w*.15,-EP-.95,.17),.36,.5,-.25)
        return O+(ici(banniere_m(.52,1.1,False,g,3),(c-w-.34,-EP-.10,ZC-.45)) if l>3.4 or v%2 else [])
    O=mor_corps(a,b)+mor_parapet(a,b)+mor_cote(a,g=g); z=l>3.4
    if v==0: O+=deux(lambda:mor_ban(0,.62,1.50,g))
    elif v==1: O+=deux(lambda:mor_baie(-.42)+mor_baie(.42))
    elif v==2: O+=deux(lambda:mor_niche(0,g))
    else: O+=deux(lambda:mor_ban(-.34,.52,1.36,g+1)+mor_baie(.50))
    if z: O+=deux(lambda:[o for s in(-1,1) for o in(mor_baie(s*l*.29) if v%2==0 else mor_ban(s*l*.30,.50,1.36,g+2+s))])
    if v==1: O+=racines_mur(.8,1.5,2,g,p=(l*.20,-EP-.06,0))
    return O
# ======== les nœuds
def mor_carre(a,h,mat=None):
    """le fût d'une tour carrée : talus, appareil, chaînes d'angle, moulure"""
    q=a-.06; C=[(-q,-q),(q,-q),(q,q),(-q,q)]; O=[boite('coeur',-a+.14,a-.14,-a+.14,a-.14,0,h-.03,X.joint,0)]
    for i in range(4): A,B=C[i],C[(i+1)%4]; k=1.12; O+=mur_pierre((A[0]*k,A[1]*k),(B[0]*k,B[1]*k),.50,.22,.52,.46,0,X.grise)+mur_pierre(A,B,h-.45,.17,.48,.35,.46,mat or X.noire2,.03)
    for x in(-1,1):
        for y in(-1,1): O+=pile_pierre((x*(a-.03),y*(a-.03),0),.56,h-.02,.46,.36,False,X.grise)
    return O+corniche(-a,a,-a,a,h-.03,.15,.17)
def mor_creneaux(a,z,tombes=(),pieux=True):
    """la terrasse d'une tour carrée"""
    e=a+.13; O=blocs('dalle',[((-e+.2+(i+.5)*(2*e-.4)/5,-e+.2+(j+.5)*(2*e-.4)/5,z+.02),((e-.2)/5-.01,(e-.2)/5-.01,.05),0) for i in range(5) for j in range(5)],X.dalle,.25,.08); k=0; B=[];C=[]
    for g in range(4):
        R=M.Rotation(g*G,3,'Z'); B+=[(tuple(R@V((-e+(i+.5)*2*e/4,-e+.10,z+.13))),(e/4-.01,.12,.12),g*G) for i in range(4)]
        for i in range(3):
            k+=1
            if k in tombes: continue
            c=R@V((-e+.10+(i+.0)*(2*e-.20)/3,-e+.10,z+.44)); B.append((tuple(c),(.20,.14,.21),g*G)); C.append(((c.x,c.y,z+.685),(.245,.18,.045),g*G)); O+=[mor_pieu((c.x,c.y,z+.70),.46 if i==0 else .34)] if pieux and i!=2 else []
    return O+blocs('merlon',B,X.noire2,.24,.08)+blocs('chapeau',C,X.taillee,.4,.05)
def mor_brut(a,h,e):
    """un nœud en chantier"""
    q=a-.10; C=[(-q,-q),(q,-q),(q,q),(-q,q)]; O=[boite('coeur',-q+.1,q-.1,-q+.1,q-.1,0,h-.25,X.joint,0)]
    for i in range(4): A,B=C[i],C[(i+1)%4]; O+=mur_pierre((A[0]*1.1,A[1]*1.1),(B[0]*1.1,B[1]*1.1),.46,.22,.52,.44,0,X.grise)+mur_pierre(A,B,h-.46+.18*(i%2),.17,.48,.35,.45,X.noire2)
    if e==3: O+=troncs_('perche',[((x,-a-.42,0),(x*.98,-a-.40,h+.55),.05,.042) for x in(-a-.18,a+.18)]+[((-a-.40,-a-.42,h*.62),(a+.40,-a-.42,h*.62),.042,.038),((-a-.40,-a-.44,h+.15),(a+.40,-a-.42,h+.13),.040,.036)],X.mortbois)+madriers('plk',[((-a-.30,-a-.30+.19*i,h*.62+.06),(a+.32,-a-.30+.19*i,h*.62+.06),.17,.045) for i in range(2)],X.boisc2,.008)
    else: O+=blocs('reserve',[((-.45+.44*i,-a-.52,.15),(.20,.16,.14),U(-.15,.15)) for i in range(3)],X.taillee,.22,.10)
    return O
def mor_eboulis(y,n=8,l=1.2): return blocs('chute',[((U(-l,l),y+U(-.26,.26),U(.10,.15)),(U(.12,.21),U(.10,.16),U(.09,.15)),U(0,3)) for _ in range(n)],X.noire2,.3,.16)+crane_b((l*.35,y-.25,.15),.32,-.4,-.3)
def mor_pavillon(R,z,h,g,n=4,e=0,cr=.55):
    """une flèche d'ardoises à n pans, ses arêtes de fer ; e : un pan crevé"""
    A=[V((R*cos(tau*(i+.5)/n-G),R*sin(tau*(i+.5)/n-G),z)) for i in range(n)]; Q=V((0,0,z+h)); O=[rond('coiffe',(0,0,z+.02),[(R*cos(pi/n)*.93,0),(.02,h*.93)],X.creux,n*4)]
    for i in range(n): a,b=A[i],A[(i+1)%n]; O+=ardoises(tuple(a),tuple(b),tuple(Q.lerp(b,.03)),tuple(Q.lerp(a,.03)),((.45,.38,.52,.46),) if e and i in(0,n//2) else (),pas=.26,rang=.31,g=g+i,dessous=False,fond=False)
    return O+[tube('arete',[a+Z*.05,Q+Z*.03],lambda s:.052-.02*s,X.rouille,res=2) for a in A]+([rond('fleuron',(0,0,z+h-.10),[(.12,0),(.16,.06),(.07,.14),(.055,.22),(.10,.30),(.05,.38),(.001,.38+cr*1.6)],X.rouille,8)] if not e else [])
def mor_joint(e):
    """le coude : une petite tour à huit pans, sa flèche d'ardoises"""
    if e>1: return mor_brut(.86,(1.05,2.35)[e-2],e)
    r=1.02; k=r*cos(pi/8); l=r*sin(pi/8); h=HAUT+.02; O=[prisme('coeur',(0,0,0),r-.16,r-.16,h-.03,X.joint,8,0)]
    for i in range(8): O+=ici(mur_pierre((-l-.09,-k-.06),(l+.09,-k-.06),.50,.20,.46,.46,0,X.grise)+mur_pierre((-l-.02,-k+.06),(l+.02,-k+.06),h-.45,.15,.42,.35,.46,X.noire2)+blocs('moulure',[((0,-k-.02,h+.02),(l+.07,.19,.085),0)],X.taillee,.34,.05)+(baie(.24,.95,True,False,.10,.12,p=(0,-k-.10,1.25)) if i%2==0 else mor_colle(k)),(0,0,0),i*tau/8)
    return O+mor_pavillon(1.40,h+.10,1.42,401,8,e,.50)+(mor_eboulis(-1.5,7,1.0) if e else [])
def mor_colle(k): return cote((0,-k-.42,.12),(0,-k-.06,HAUT-.18),.26,.115,(0,-.9,.3),(.03,),(.75,),X.os,.40,18)
def mor_tourelle(e):
    """la tour d'angle : une bannière et deux meurtrières par face, la terrasse à pointes, quatre pans d'ardoises"""
    if e>1: return mor_brut(N_,(1.05,2.9)[e-2],e)
    h=3.86; a=N_; O=mor_carre(a,h)+mor_creneaux(a,h+.10,(2,7,8) if e else ())+quatre(lambda:ici(banniere_m(.72,1.72,True,410,3),(0,-a-.16,h-.24))+[o for s in(-1,1) for o in crane_b((s*.62,-a-.18,h-.12),.30,s*.12,.08,petit=True)])
    return O+mor_pavillon((a-.20)*2**.5,h+.20,1.72,411,4,e,.60)+(mor_eboulis(-a-.5) if e else [])
def mor_tour_porte(e):
    """la tour du portail : plus haute, un grand feu vert dans sa vasque entre quatre griffes d'os"""
    a=1.04
    if e>1: return mor_brut(a,(1.1,3.2)[e-2],e)
    h=4.42; O=mor_carre(a,h)+mor_creneaux(a,h+.10,(2,8) if e else ())+quatre(lambda:ici(banniere_m(.70,2.0,True,420,3),(0,-a-.16,h-.52))+crane_b((0,-a-.20,h-.22),.46,0,.10))
    O+=[o for i,t in enumerate((pi/4,3*pi/4,5*pi/4,7*pi/4)) if not(e and i==3) for o in cote((1.02*cos(t),1.02*sin(t),h+.12),(.50*cos(t),.50*sin(t),h+1.62),.34,.10,(cos(t),sin(t),.35),(.03,),(),X.os,.25,18)]
    return O+blocs('socle',[((0,0,h+.36),(.34,.34,.26),0)],X.taillee,.25,.06)+(vasque_m((0,0,h+.60),1.20,34,True,421) if not e else [])+(mor_eboulis(-a-.5) if e else [])
# ======== le portail
def mor_vantail(l,h):
    """un battant de planches noires, ses pentures à pointes, sa chaîne"""
    n=max(4,int(l/.19)); O=madriers('vant',[(((i+.5)*l/n,0,.03),((i+.5)*l/n,0,h-.02-(.05*(i%3==1))),l/n-.012,.085,(0,1,0)) for i in range(n)],X.planche,.010)+madriers('couvre',[((l+.005,s*.045,.05),(l+.005,s*.045,h-.06),.085,.035,(0,1,0)) for s in(-1,1)],X.mortbois,.008)
    for s in(-1,1): O+=madriers('penture',[((.02,s*.060,h*z),(l*.94,s*.060,h*z),.028,.11,(0,0,1)) for z in(.14,.48,.80)],X.rouille,.008,.002)+[ici(penche([mor_pieu((0,0,0),.16)],(0,0,0),'X',s*-G),(l*x,s*.07,h*z)) [0] for x in(.22,.52,.82) for z in(.14,.48,.80)]+crane_b((l*.52,s*.10,h*.64),.30,pi*(s>0),0,petit=True)
    return O
def mor_porte(l,o,e):
    """une ogive de pierre pâle dans un mur noir, le crâne d'un géant au-dessus, ses côtes en guise de montants"""
    w=l-2*1.0; b=min(2.05,w-.42); h=2.78; H_=3.42; E_=.56
    if e>1: return [x for s in(-1,1) for x in mur_perce(*sorted((s*b/2,s*w/2)),0,lambda x:(1.0,2.5)[e-2]+.2*sin(x*9),(),0,E_*.85,.42,.34,X.noire2)]+(tas_os((0,-1.35,0),G+.1,1.4,3,.11) if e==2 else [tube('cintre',[(x,y,z) for x,z in ogive(b,h)],.055,X.mortbois,res=2) for y in(-E_*.6,E_*.6)]+troncs_('etai',[((s*b*.44,y,0),(s*b*.44,y,2.0),.055,.05) for s in(-1,1) for y in(-E_*.6,E_*.6)],X.mortbois))
    g_=ogive(b,h); O=mur_perce(-w/2,w/2,0,lambda x:H_,((0,-.02,g_),),0,E_,.46,.35,X.noire2)+deux(lambda:ici(voussoirs(g_,.22,.40,X.taillee,.28,.14),(0,-E_,0)))
    n=max(2,round(w/.52)); d=w/n; O+=blocs('moulure',[((-w/2+(i+.5)*d,s*(E_-.02),H_+.05),(d/2-.007,.20,.085),0) for i in range(n) for s in(-1,1)],X.taillee,.34,.06)+blocs('ronde',[((-w/2+(i+.5)*d,0,H_+.02),(d/2-.012,E_-.18,.05),0) for i in range(n)],X.dalle,.3,.1)
    O+=blocs('merlon',[((-w/2+(i+.5)*d,s*(E_-.02),H_+.33),(d*.30,.125,.21),0) for i in range(n) for s in(-1,1)],X.noire2,.24,.08)+blocs('chapeau',[((-w/2+(i+.5)*d,s*(E_-.02),H_+.58),(d*.345,.165,.045),0) for i in range(n) for s in(-1,1)],X.taillee,.4,.05)+[mor_pieu((-w/2+(i+.5)*d,s*(E_-.02),H_+.60),.42) for i in range(n) for s in(-1,1)]
    c=min(1.55,b*.86); O+=deux(lambda:crane_b((0,-E_-.30,h+.52),c,0,.14)+[o_ for s in(-1,1) for q in(0,1) for o_ in cote((s*c*.24,-E_-.10,h+.40-.10*q),(s*(b/2+.10+.12*q),-E_-.16,1.10+.62*q),.40-.06*q,.085,(s*.8,-.35,.5),(.02,),(),X.os,.35,16)])
    if (w-b)/2>.62: O+=deux(lambda:[o_ for s in(-1,1) for o_ in ici(banniere_m(.46,1.45,True,430+s,3),(s*(b/2+.14+(w-b)/4),-E_-.10,H_-.40))])
    return O+[x for s in(-1,1) for x in battant(mor_vantail,b,h-.35,s,o,E_)]+blocs('seuil',[((-b/2+b*(i+.5)/6,y,.0),(b/12-.006,.275,.05),0) for i in range(6) for y in(-.56,0,.56)],X.dalle,.3,.06)
# ======== la tour de guet prise dans la ligne
def mor_tour():
    a=30/MONDE; b=30/VUE/MONDE; h=2.92; O=[boite('coeur',-a+.2,a-.2,-b+.2,b-.2,0,h-.03,X.joint,0)]
    for l,d,q in((a,b,0),(b,a,1),(a,b,2),(b,a,3)):
        F=mur_pierre((-l-.10,-d-.02),(l+.10,-d-.02),.52,.26,.60,.48,0,X.grise)+mur_pierre((-l+.08,-d+.14),(l-.08,-d+.14),h-.48,.19,.56,.36,.48,X.noire2,.03); n=round(2*l/.66); s_=2*l/n
        F+=blocs('parapet',[((-l+(i+.5)*s_,-d+.10,h+.18),(s_/2-.008,.14,.13),0) for i in range(n)],X.noire2,.26,.07)+blocs('merlon',[((-l+(i+.5)*s_,-d+.10,h+.52),(s_*.29,.15,.23),0) for i in range(n)],X.noire2,.24,.08)+blocs('chapeau',[((-l+(i+.5)*s_,-d+.10,h+.79),(s_*.34,.19,.05),0) for i in range(n)],X.taillee,.4,.05)+[mor_pieu((-l+(i+.5)*s_,-d+.10,h+.82),.44) for i in range(0,n,2)]
        O+=ici(F,(0,0,0),q*G)
    for x in(-1,1):
        for y in(-1,1): O+=pile_pierre((x*(a-.05),y*(b-.05),0),.80,h+.72,.62,.40,True,X.grise)+[mor_pieu((x*(a-.05),y*(b-.05),h+.80),.85)]
    O+=corniche(-a+.05,a-.05,-b+.05,b-.05,h-.06,.15,.18)+ici(dalles_(lambda x,y:1 if abs(x)<a-.25 and abs(y)<b-.25 else 0,-a,a,-b,b,.56,.05,X.dalle),(0,0,h+.02))
    for q in(0,pi): O+=ici([o for s in(-1,1) for o in ici(banniere_m(.72,1.78,True,440+s,3),(s*a*.60,-b-.10,h-.26))+cote((s*a*.26,-b-.72,.12),(s*a*.20,-b+.02,h+.62),.52,.15,(0,-.9,.35),(.03,.62),(.3,.8),X.os,.4,22)]+crane_b((0,-b-.10,h-.62),1.05,0,.12)+[o for i in range(7) if abs(i-3)>1 for o in crane_b((-a*.86+i*a*.287,-b-.05,h-.24),.27,0,.05,petit=True)],(0,0,0),q)
    O+=vasque_m((-1.62,-2.72,h+.42),.70,10,True,441)+vasque_m((1.62,-2.72,h+.42),.70,10,True,442)+tas_cranes((1.45,2.75,h+.08),.34,6,.32,443)+ici(ratelier_b(1.2,'lll',.95),(-1.35,2.75,h+.08),.1)
    return O+ici(M2.MB.tour_os(False),(0,.05,.85),TOUR,.84)
