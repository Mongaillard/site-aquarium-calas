# boreens_remparts.py : les murs, portails et tours des Boréens : solin de moellons, bordé de planches goudronnées, petit toit de bardeaux enneigé aux rives croisées,
# boucliers et bandes tissées ; portail à pignon gardé par ses têtes de proue. remparts.py l'ajoute à ses PEUPLES : `boreens_remparts.ajoute(globals())`. Mêmes pièces, même repère (voir son en-tête).
import math; from math import sin,cos,pi,tau
def ajoute(g):
    globals().update({k:v for k,v in g.items() if not k.startswith('__') and k!='battant'})   # (les battants d'ici s'accrochent à leur façon, voir plus bas)
    import boreens_bat2 as NB; globals().update({k:v for k,v in vars(NB).items() if not k.startswith('__') and (k not in g or getattr(v,'__module__','').startswith('boreens'))},NB=NB)
    g['PEUPLES'].update(boreen=dict(dossier='boreens/',matieres=NB.BB.matieres_bor,module=bor_module,joint=bor_joint,tourelle=bor_tourelle,tour_porte=bor_tour_porte,porte=bor_porte,vantail=bor_vantail,tour=bor_tour))
SO_=1.02                              # le haut du solin de pierre
ZE=2.86; DB=.36; MT=.74               # l'égout du petit toit, son débord, sa montée
FB=.34                                # où est le bordé (demi-épaisseur du mur de bois)
# ======== le mur
def bor_socle(x0,x1,h=SO_,neige=.5,g=0):
    """le solin : des moellons sur toute l'épaisseur, la neige sur son ressaut"""
    O=mur_pierre((x0,0),(x1,0),h,EP+.05,.50,.33)+[boite('coeur',x0,x1,-EP+.08,EP-.08,0,h-.06,X.joint,0)]
    if neige:
        for s in(-1,1): O+=neige_fil([(x0+.06,s*(EP-.02),h-.01),(x1-.06,s*(EP-.02),h-.01)],.085,.07,neige,g+s*2.3)
    return O
def bor_toit(x0,x1,g=0,neige=.27,pans=(-1,1)):
    """le toit du mur, faîte le long de X : deux pans de bardeaux, le faîtage et sa neige"""
    e=EP+DB; O=[]
    for s in pans: a,b=(x0,x1) if s<0 else (x1,x0); O+=pan_b((a,s*e,ZE),(b,s*e,ZE),(b,0,ZE+MT),(a,0,ZE+MT),'bardeau',neige,g+s*5)+chevrons((a,s*(e-.02),ZE),(b,s*(e-.02),ZE),V((0,-s*e,MT)),max(2,round((x1-x0)/.42)),.30,.075)
    return O+madriers('faite',[((x0,0,ZE+MT+.09),(x1,0,ZE+MT+.09),.15,.15)],X.brun,.02)+neige_fil([(x0+.10,0,ZE+MT+.16),(x1-.04,0,ZE+MT+.16)],.10,.065,.62,g+1.7)
def bor_bois(x0,x1,g=0):
    """le bordé des deux faces, sa semelle, sa sablière et la frise sculptée sous l'égout"""
    l=x1-x0; O=[boite('nuit',x0,x1,-FB+.05,FB-.05,SO_-.1,ZE+.18,X.creux,0)]
    F=lambda:bardage(x0,x1,SO_+.02,ZE+.10,-FB,.20,X.sombre_)+madriers('semelle',[((x0,-FB-.05,SO_+.07),(x1,-FB-.05,SO_+.07),.15,.15)],X.brun,.018)
    return O+F()+ici(F(),(x0+x1,0,0),pi)+[o for s in(-1,1) for o in planche_sculptee((x0+.01,s*(FB+.06),2.40),(x1-.01,s*(FB+.06),2.40),.27,.07,(0,s,0),2,pas=.42,marge=.05)]
def bor_corps(x0,x1,g=0,toit=True): return bor_socle(x0,x1,g=g)+bor_bois(x0,x1,g)+(bor_toit(x0,x1,g) if toit else [])
def bor_contrefort(x,g=0):
    """tous les pans : un poteau et sa jambe de force de chaque côté ; sur le toit, deux rives qui se croisent au faîte"""
    O=deux(lambda:troncs_('poteau',[((x*0,-EP-.13,0),(0,-EP-.10,ZE-.02),.150,.135),((0,-EP-.66,0),(0,-EP-.20,ZE*.66),.105,.095)],X.brun)+liens((0,-EP-.19,ZE*.63),.165,3)+liens((0,-EP-.11,ZE-.32),.150,2)+blocs('cale',[((q,-EP-.68+w,.06),(.12,.10,.10),q*4) for q,w in((-.17,.02),(.16,-.03),(.02,-.17))],X.moellon,.4,.16))
    e=EP+DB; u=V((0,e,MT)).normalized()
    for s in(-1,1):
        w=V((0,-s*u.y,u.z)); n=V((0,s*u.z,u.y)); a=V((0,s*e,ZE))-w*.13+n*.13; b=V((0,0,ZE+MT))+w*.34+n*.13; O+=ici(madriers('rive',[(a,b,.17,.11,n)],X.sculpte,.02)+neige_fil([a+n*.055,a.lerp(b,.72)+n*.055],.065,.055,.6,g+s),(s*.05,0,0))
    return ici(O,(x,0,0))
def bor_ecu(x,z=1.72,g=0,r=.37): return bouclier_b((x,-FB-.07,z),r,0,-.06,g)
def bor_archere(x,z=1.72): return [boite('fente',x-.05,x+.05,-FB-.045,-FB-.02,z-.36,z+.36,X.noir,0)]+madriers('cadre',[((x+k*.10,-FB-.05,z-.44),(x+k*.10,-FB-.05,z+.44),.09,.08) for k in(-1,1)]+[((x-.17,-FB-.05,z+k*.43),(x+.17,-FB-.05,z+k*.43),.08,.09) for k in(-1,1)],X.sculpte,.012)
def bor_bande(x,l=.52,h=1.30,z=2.24): return ici(bande_b(l,h),(x,-FB-.10,z))
def bor_module(l,v,e):
    a,b=-l/2,l/2; g=v*3.7+l*1.3
    if e==2:   # le solin qui monte, les premiers poteaux
        c=l*(.12 if v%2 else -.10); O=mur_pierre((a,0),(b,0),.52,EP+.05,.50,.30)+mur_pierre((a,0) if v%2 else (c,0),(c,0) if v%2 else (b,0),.36,EP+.03,.50,.32,z0=.50)+[boite('coeur',a,b,-EP+.08,EP-.08,0,.44,X.joint,0)]+troncs_('poteau',[((a+.12,s*(EP+.12),0),(a+.12,s*(EP+.12),1.45),.125,.115) for s in(-1,1)],X.boisc2)
        return O+(pile_planches_b((.05,-1.22,0),.05,min(1.5,l*.55)) if v%2 else [pierre((U(-.45,.45),-1.12+U(-.22,.22),z),U(.14,.22),3100+i,False) for i in range(8) for z in((0,.15) if i%3==0 else (0,))])
    if e==3:   # la carcasse, le bordé à mi-hauteur, les chevrons sans couverture
        n=max(3,round(l/.62)); ey=EP+DB; O=bor_socle(a,b,neige=0)+[boite('nuit',a,b,-FB+.05,FB-.05,SO_-.1,1.75,X.creux,0)]+deux(lambda:bardage(a,b,SO_,0,-FB,.20,X.boisc2,haut_=lambda x:1.92+.26*sin(x*3.1+v*2)+U(-.09,.09)))
        O+=madriers('poteau',[((a+.10+(l-.2)*i/(n-1)*1.,s*(FB-.06),SO_),(a+.10+(l-.2)*i/(n-1),s*(FB-.06),ZE-.05),.13,.13) for i in range(n) for s in(-1,1)]+[((a,s*(FB-.02),ZE),(b,s*(FB-.02),ZE),.16,.14) for s in(-1,1)]+[((a,0,ZE+MT),(b,0,ZE+MT),.12,.13)],X.boisc2,.015)
        return O+madriers('chevron',[((x,s*ey,ZE-.02),(x,-s*.05,ZE+MT+.09),.085,.085) for i in range(n) for x in(a+.14+(l-.2)*i/(n-1)*.96,) for s in(-1,1)],X.boisc2,.012)+etais(l,2.3)
    if e==1:   # la brèche : le toit crevé, les planches arrachées, les moellons au pied
        c=l*(.06 if v%2 else -.05); w=l*.27; O=bor_corps(a,c-w,g)+bor_corps(c+w,b,g+2)+bor_contrefort(a,g)+bor_socle(c-w,c+w,.62,0)+mur_pierre((c-w,0),(c-w*.35,0),.40,EP,.46,.30,z0=.60)
        H=lambda x:SO_+.10+1.55*min(1,abs(x-c)/w)**1.6; O+=bardage(c-w,c-w*.42,.90,0,-FB,.20,X.sombre_,haut_=lambda x:H(x)*U(.80,1.12))+bardage(c+w*.45,c+w,.60,0,-FB,.20,X.sombre_,haut_=lambda x:H(x)*U(.80,1.12))+bardage(c-w,c-w*.55,.90,0,FB,.20,X.sombre_,haut_=lambda x:H(x)*U(.8,1.1))+bardage(c+w*.30,c+w,.60,0,FB,.20,X.sombre_,haut_=lambda x:H(x)*U(.8,1.1))
        O+=madriers('casse',[((c-w-.10,0,ZE+MT+.05),(c-w*.45,.06,ZE+MT-.16),.13,.13),((c+w+.10,-.36,ZE+.12),(c+w*.35,-.50,ZE-.44),.13,.12),((c-w*.75,-1.22,.10),(c+w*.55,-.98,.16),.17,.15),((c-w*.15,-.55,.72),(c+w*.62,-1.42,.09),.15,.13),((c-w*.5,1.10,.10),(c+w*.7,1.22,.10),.16,.14)],X.brun,.02)
        O+=[o for i,(x,y,t) in enumerate(((c-w*.55,-1.45,.5),(c+w*.15,-1.55,-.35),(c+w*.9,-1.30,1.1))) for o in ici(madriers('plk',[((-.36,0,.035),(.36,0,.035),.19,.04)],X.sombre_,.006),(x,y,.0),t)]
        O+=[pierre((U(c-w,c+w),s*(EP+.42)+U(-.24,.24),0),U(.12,.23),3300+i*7+(s>0),False) for s in(-1,1) for i in range(8 if s<0 else 5)]
        if v%2==0: O+=bouclier_b((c-w-.34 if l<3.4 else -l*.36,-FB-.07,1.72),.33,0,-.06,1)
        elif l>3.4: O+=bor_bande(-l*.36)
        return O
    O=bor_corps(a,b,g)+bor_contrefort(a,g)
    if v==0: O+=deux(lambda:bor_ecu(-.40,g=0)+bor_ecu(.42,g=1))
    elif v==1: O+=deux(lambda:bor_bande(0,.60,1.32))
    elif v==2: O+=deux(lambda:bor_ecu(-.42,g=2)+bor_archere(.40))
    else: O+=deux(lambda:bor_bande(-.40)+bor_ecu(.44,g=3))
    if l>3.4: O+=deux(lambda:[o for s in(-1,1) for o in(bor_bande(s*l*.31) if v%2==0 else bor_ecu(s*l*.31,g=s+1))])
    return O
# ======== les nœuds
def bor_carre(a,h,hs,mat=None):
    """le corps d'une tour carrée : solin haut, bordé, angles de troncs liés"""
    q=a-.02; C=[(-q,-q),(q,-q),(q,q),(-q,q)]; O=[o for i in range(4) for o in mur_pierre(C[i],C[(i+1)%4],hs,.20,.46,.32,retrait=.03)]+[boite('nuit',-a+.16,a-.16,-a+.16,a-.16,0,h-.05,X.creux,0)]
    O+=quatre(lambda:bardage(-a+.12,a-.12,hs-.05,h,-a+.08,.20,mat or X.sombre_)+madriers('semelle',[((-a,-a+.02,hs+.07),(a,-a+.02,hs+.07),.15,.16)],X.brun,.02))
    for x in(-1,1):
        for y in(-1,1): O+=pile_pierre((x*(a-.02),y*(a-.02),0),.56,hs+.16,.46,.32,False)+troncs_('angle',[((x*(a-.03),y*(a-.03),hs+.05),(x*(a-.05),y*(a-.05),h),.165,.150)],X.brun)+liens((x*(a-.04),y*(a-.04),h-.42),.175,3)+liens((x*(a-.03),y*(a-.03),hs+.42),.185,3)
    return O
def bor_brut(a,h,e):
    """un nœud en chantier : le solin, les poteaux d'angle, puis la carcasse et ses croix"""
    q=a-.10; C=[(-q,-q),(q,-q),(q,q),(-q,q)]; hs=min(h,.95); O=[o for i in range(4) for o in mur_pierre(C[i],C[(i+1)%4],hs,.20,.46,.32)]+[boite('coeur',-q,q,-q,q,0,hs*.6,X.joint,0)]+troncs_('angle',[((x*q,y*q,0),(x*q,y*q,h+.45*(e==2)+.35*(x*y>0)),.150,.135) for x in(-1,1) for y in(-1,1)],X.boisc2)
    if e==3: O+=quatre(lambda:madriers('lisse',[((-q,-q-.02,z),(q,-q-.02,z),.13,.13) for z in(h*.55,h-.06)]+[((-q+.1,-q-.03,hs+.1),(q-.1,-q-.03,h*.55-.05),.10,.08,(0,1,0))],X.boisc2,.014))+quatre(lambda:bardage(-q+.12,q-.12,hs-.04,0,-q+.10,.20,X.boisc2,haut_=lambda x:h*.52+.22*sin(x*4)+U(-.1,.1)))+troncs_('perche',[((x,-a-.42,0),(x*.98,-a-.40,h+.55),.05,.042) for x in(-a-.18,a+.18)]+[((-a-.40,-a-.42,h*.62),(a+.40,-a-.42,h*.62),.042,.038)],X.pieu)+madriers('plk',[((-a-.30,-a-.30+.19*i,h*.62+.07),(a+.30,-a-.30+.19*i,h*.62+.07),.17,.045) for i in range(2)],X.boisc2,.006)
    return O
def bor_eboulis(y,n=7,l=1.2): return [pierre((U(-l,l),y+U(-.22,.22),0),U(.12,.24),3500+i*9,False) for i in range(n)]+madriers('casse',[((-l*.7,y-.10,.09),(l*.35,y+.18,.12),.16,.14)],X.brun,.02)
def bor_pavillon(R,z,h,g,n=4,e=0,epi=.9):
    """un toit en pointe à n pans : bardeaux, arêtiers enneigés, l'épi ; e : deux pans crevés, leurs chevrons à nu"""
    t=(pi/n) if n!=4 else pi/4; A=[V((R*cos(tau*i/n+t-G-pi/n*0),R*sin(tau*i/n+t-G),z)) for i in range(n)]; S_=V((0,0,z+h)); O=[]
    for i in range(n):
        a,b=A[i],A[(i+1)%n]
        if e and i in(0,n-1 if n>4 else 0): O+=madriers('chevron',[(a.lerp(b,q),S_.lerp(a.lerp(b,q),.12+.5*(j%2)),.09,.09) for j,q in enumerate((.25,.5,.75) if n==4 else (.5,))],X.brun,.014); continue
        O+=pan_b(a,b,S_,S_,'bardeau',.26,g+i)
        if n==4: O+=chevrons(a.lerp(b,.08),a.lerp(b,.92),S_-(a+b)/2,6,.32,.08)
    for i,a in enumerate(A): u=(S_-a).normalized(); O+=madriers('aretier',[(a-u*.05+Z*.08,S_+Z*.08,.17 if n==4 else .11,.12 if n==4 else .09)],X.brun,.018)+neige_fil([a+Z*(.145 if n==4 else .13),S_.lerp(a,.10)+Z*(.145 if n==4 else .13)],.07 if n==4 else .05,.05,.55,g+i*2.3)
    return O+[boite('nuit',-.35,.35,-.35,.35,z-.2,z+h*.45,X.creux,0)]+(ici(pile_epi((0,0,0)),S_-Z*.03,0,epi) if not e else [])
def bor_joint(e):
    """le coude : une petite tour ronde (huit pans) sous son chapeau de bardeaux"""
    if e>1: return bor_brut(.86,(1.05,2.45)[e-2],e)
    r=1.0; k=r*cos(pi/8); l=r*sin(pi/8); O=[boite('nuit',-.72,.72,-.72,.72,0,HAUT-.1,X.creux,0)]
    for i in range(8):
        F=mur_pierre((-l-.04,-k),(l+.04,-k),SO_+.08,.18,.44,.33)+bardage(-l,l,SO_,HAUT,-k+.05,.19,X.sombre_)+madriers('semelle',[((-l-.03,-k+.01,SO_+.14),(l+.03,-k+.01,SO_+.14),.14,.15),((-l-.03,-k+.01,HAUT-.06),(l+.03,-k+.01,HAUT-.06),.15,.15)],X.brun,.018)+troncs_('poteau',[((-l,-k,SO_+.05),(-l,-k,HAUT),.095,.088)],X.brun)
        if i%2==0: F+=bouclier_b((0,-k-.05,1.92),.33,0,-.06,i//2)
        else: F+=ici(bande_b(.44,1.15),(0,-k-.08,2.50))
        O+=ici(F,(0,0,0),i*tau/8)
    return O+bor_pavillon(1.46,HAUT-.02,1.12,301,8,e,.72)+(bor_eboulis(-1.45,6,1.0) if e else [])
def bor_tourelle(e):
    """la tour d'angle : solin, bordé, une bannière par face, le toit en pavillon"""
    if e>1: return bor_brut(N_,(1.05,2.9)[e-2],e)
    h=3.72; a=N_; O=bor_carre(a,h,1.45)+quatre(lambda:planche_sculptee((-a-.06,-a-.05,h-.10),(a+.06,-a-.05,h-.10),.27,.10,(0,-1,0),2,pas=.42,marge=.10)+ici(banniere_b(.86,1.62),(0,-a-.02,h-.30)))+madriers('sabliere',[((-a-.22,s*a*.98,h+.10),(a+.22,s*a*.98,h+.10),.18,.17) for s in(-1,1)]+[((s*a*.98,-a-.22,h+.12),(s*a*.98,a+.22,h+.12),.18,.17) for s in(-1,1)],X.brun,.02)
    return O+bor_pavillon((a+.44)*2**.5,h+.10,1.36,311,4,e)+(bor_eboulis(-a-.5) if e else [])
def bor_tour_porte(e):
    """la tour du portail : une galerie ouverte garnie de boucliers, un toit à deux pentes et sa tête de proue"""
    a=1.02
    if e>1: return bor_brut(a,(1.1,3.2)[e-2],e)
    h=3.62; O=bor_carre(a,h,1.60)+quatre(lambda:planche_sculptee((-a-.10,-a-.07,h+.02),(a+.10,-a-.07,h+.02),.30,.12,(0,-1,0),2,pas=.42,marge=.10)+ici(bande_b(.66,1.62),(0,-a-.04,h-.20)))
    O+=madriers('plancher',[((-a-.08+.225*(i+.5),-a-.08,h+.10),(-a-.08+.225*(i+.5),a+.08,h+.10),.215,.08) for i in range(10)],X.planche,.01); z=h+1.42
    O+=[o for x in(-1,1) for y in(-1,1) if not(e and x>0 and y<0) for o in troncs_('poteau',[((x*a*.95,y*a*.95,h),(x*a*.95,y*a*.95,z),.115,.105)],X.brun)+liens((x*a*.95,y*a*.95,z-.22),.125,3)]
    O+=quatre(lambda:bardage(-a+.1,a-.1,h+.12,h+.66,-a+.02,.18,X.boisc2)+madriers('main',[((-a-.05,-a,h+.70),(a+.05,-a,h+.70),.13,.10)],X.brun,.018)+[o for k in(-1,1) for o in bouclier_b((k*.44,-a-.05,h+.42),.33,0,-.08,k+1)])
    if e: return O+madriers('casse',[((-a*.95,-a*.95,z),(a*.4,-a*.8,h+.75),.15,.14),((-a*.95,a*.95,z+.05),(a*.95,a*.95,z+.05),.15,.15),((-a*.95,-a*1.1,z+.05),(-a*.95,a*1.1,z+.05),.15,.15)],X.brun,.02)+bor_eboulis(-a-.5)
    O+=madriers('sabliere',[((s*a*.95,-a-.18,z+.02),(s*a*.95,a+.18,z+.02),.17,.17) for s in(-1,1)]+[((-a-.1,s*a*.95,z-.10),(a+.1,s*a*.95,z-.10),.16,.16) for s in(-1,1)],X.brun,.02)
    O+=toit_b(-a,a,-a,a,z+.12,1.20,.34,.30,'bardeau',(.26,.26),321,.30,True,True,sens=2)+pignon_b(-a+.05,a-.05,z+.12,1.10,-a+.06,None,.20,X.sombre_,z)+dos(pignon_b(-a+.05,a-.05,z+.12,1.10,0,None,.20,X.sombre_,z),0,a-.06)
    return O+dragon((0,-a-.28,z+1.32),.92,0)
# ======== le portail
def bor_vantail(l,h):
    O=bardage(0,l,0,h,-.035,.19,X.boisc2,.06)+ici(bardage(0,l,0,h,-.035,.19,X.boisc2,.06),(l,0,0),pi)
    for s in(-1,1): O+=madriers('penture',[((.02,s*.085,h*z),(l*.90,s*.085,h*z),.030,.10,(0,0,1)) for z in(.15,.50,.85)],X.fer,.008,.002)+spheres([(l*x,s*.105,h*z) for x in(.15,.4,.65,.86) for z in(.15,.50,.85)],.032,X.ferclair,2)
    f=lambda:[o for z in(.325,.675) for o in noeud((0,-.085,h*z),l*.62,h*.24,(0,-1,0),'losange',X.sculpte,.050)]+[tube('anneau',[(l*.34+.07*cos(tau*i/12),-.13,h*.50+.08*sin(tau*i/12)) for i in range(12)],.020,X.ferclair,True,2)]
    return O+ici(f(),(l*.5,0,0))+ici(f(),(l*.5,0,0),pi)
def battant(f,b,h,s,o,E_):
    """comme `battant` de remparts.py, mais fermé près de la façade : sous ce porche profond, vu de biais, on ne saurait pas si la porte est close"""
    return ici(f(b/2-.005,h),(s*b/2,-E_*.52+o*E_*1.42,0),(pi if s>0 else 0)+(o*1.88 if s<0 else -o*1.88))
def bor_porte(l,o,e):
    """deux piles de moellons, des montants sculptés, le linteau tressé, un pignon croisé que gardent deux têtes de proue, dedans et dehors"""
    w=l-2*1.0; b=min(2.05,w-.42); h=2.72; E_=.62; zb=3.10
    if e>1:
        O=[x for s in(-1,1) for x in mur_pierre((s*b/2,0) if s>0 else (-w/2,0),(w/2,0) if s>0 else (-b/2,0),(1.0,1.5)[e-2],E_*.8,.50,.32)]+troncs_('montant',[((s*(b/2+.10),y,0),(s*(b/2+.10),y,(1.5,2.9)[e-2]+.2*(s*y>0)),.15,.14) for s in(-1,1) for y in(-E_*.7,E_*.7)],X.boisc2)
        return O+(pile_planches_b((0,-1.35,0),.08,1.5) if e==2 else madriers('traverse',[((-b/2-.35,y,2.86),(b/2+.35,y,2.86),.20,.20) for y in(-E_*.7,E_*.7)]+[((s*(b/2+.35),y,2.95),(-s*.12,y,4.10),.14,.14,(0,1,0)) for s in(-1,1) for y in(-E_*.7,E_*.7)],X.boisc2,.02))
    O=[]; j=(w-b)/2
    for s in(-1,1):   # les joues : le mur de part et d'autre, sous son toit
        x0,x1=sorted((s*b/2,s*w/2)); O+=mur_pierre((x0,0),(x1,0),1.35,E_,.46,.33)+[boite('coeur',x0+.02,x1-.02,-E_+.1,E_-.1,0,1.3,X.joint,0),boite('nuit',x0,x1,-E_+.12,E_-.12,1.2,zb,X.creux,0)]+[x for q in(0,pi) for x in ici(bardage(*(x0,x1) if q==0 else (-x1,-x0),1.32,zb,-E_+.07,.20,X.sombre_),(0,0,0),q)]
        for y in(-1,1): O+=poteau_sculpte((s*(b/2+.10),y*(E_+.06),0),zb+.05,.29,((0,y,0),(-s,0,0)),.42,.28,True,2,.50)
    ze=zb+.02; O+=[x for y in(-1,1) for x in planche_sculptee((-w/2,y*(E_+.10),h+.21),(w/2,y*(E_+.10),h+.21),.40,.13,(0,y,0),3,pas=.60,marge=.08)]+madriers('linteau',[((-b/2-.15,y,h+.12),(b/2+.15,y,h+.12),.24,.22) for y in(-.30,0,.30)],X.brun,.02)+[boite('nuit',-b/2,b/2,-E_+.1,E_-.1,h+.02,zb+.1,X.creux,0)]
    # le petit toit le long du mur, puis le pignon croisé au-dessus du passage
    ey=E_+.36
    for s in(-1,1): p,q=(-w/2,w/2) if s<0 else (w/2,-w/2); O+=pan_b((p,s*ey,ze),(q,s*ey,ze),(q,0,ze+.80),(p,0,ze+.80),'bardeau',.25,331+s)+chevrons((p,s*ey,ze),(q,s*ey,ze),V((0,-s*ey,.80)),max(4,round(w/.42)),.30,.075)
    O+=madriers('faite',[((-w/2,0,ze+.89),(w/2,0,ze+.89),.15,.15)],X.brun,.02)+neige_fil([(-w/2+.1,0,ze+.97),(w/2-.1,0,ze+.97)],.10,.06,.6,5.1)
    hw=min(b/2+.12,w/2-.12); hh=1.62; O+=toit_b(-hw,hw,-E_-.34,E_+.34,ze+.02,hh,.24,.24,'bardeau',(.26,.26),341,.33,True,True,sens=3)+[x for q in(0,pi) for x in ici(pignon_b(-hw,hw,ze+.02,hh-.05,-E_-.26,None,.20,X.planche,ze-.02)+noeud((0,-E_-.33,ze+.60),.66,.66,(0,-1,0),'rond',X.sculpte,.050,True)+(dragon((0,-E_-.56,ze+hh+.04),1.12,0) if q==0 or l>5.2 else []),(0,0,0),q)]   # face à nous, la tête du revers ne montrerait que sa nuque
    O+=[x for q in(0,pi) for s in(-1,1) for x in ici(bande_b(.46,1.40) if j>.62 else bande_b(.30,1.25),(s*(b/2+.10+(j+.05)/2+.05) if j>.62 else s*(b/2+.10),-E_-.16-(0 if j>.62 else .10),h-.02),0)] if j>.62 else []
    O+=[x for q in(0,pi) for x in ici(bande_b(min(b-.10,1.86),.40,True),(0,-E_-.20,h+.02),q)]
    return O+[x for s in(-1,1) for x in battant(bor_vantail,b,h-.02,s,o,E_)]+blocs('seuil',[((-b/2+b*(i+.5)/6,y,.0),(b/12-.006,.275,.05),0) for i in range(6) for y in(-.56,0,.56)],X.dalle,.3,.06)
# ======== la tour de guet prise dans la ligne
def bor_tour():
    a=30/MONDE; b=30/sin(ELEV)/MONDE; h=3.02; hs=1.45; O=[boite('nuit',-a+.2,a-.2,-b+.2,b-.2,0,h-.05,X.creux,0)]
    for l,d,q in((a,b,0),(b,a,1),(a,b,2),(b,a,3)):
        F=mur_pierre((-l,-d+.10),(l,-d+.10),hs,.24,.52,.34,retrait=.04)+bardage(-l+.1,l-.1,hs-.05,h,-d+.16,.21,X.sombre_)+madriers('semelle',[((-l,-d+.10,hs+.08),(l,-d+.10,hs+.08),.17,.17)],X.brun,.02)+planche_sculptee((-l-.05,-d+.05,h-.05),(l+.05,-d+.05,h-.05),.32,.13,(0,-1,0),3,pas=.55,marge=.12)
        n=round(2*l/.78); F+=bardage(-l+.1,l-.1,h+.08,h+.66,-d+.14,.19,X.boisc2)+madriers('main',[((-l,-d+.12,h+.70),(l,-d+.12,h+.70),.14,.10)],X.brun,.02)+neige_fil([(-l+.3,-d+.12,h+.75),(l-.3,-d+.12,h+.75)],.075,.05,.45,q*1.9)+[x for i in range(n) for x in bouclier_b((-l+(i+.5)*2*l/n,-d+.06,h+.42),.35,0,-.08,i+q)]
        O+=ici(F,(0,0,0),q*G)
    for x in(-1,1):
        for y in(-1,1): O+=pile_pierre((x*(a-.10),y*(b-.10),0),.66,hs+.20,.56,.34,False)+troncs_('angle',[((x*(a-.10),y*(b-.10),hs),(x*(a-.10),y*(b-.10),h+1.05),.19,.17)],X.brun)+liens((x*(a-.10),y*(b-.10),h-.34),.20,4)
    D_=madriers('plancher',[((-a+.14,-b+.22+.24*i,h+.04),(a-.14,-b+.22+.24*i,h+.04),.23,.08) for i in range(int((2*b-.3)/.24))],X.planche,.012); O+=D_
    for x in(-1,1): O+=ici(bande_b(.74,1.72),(x*a*.62,-b-.02,h-.24))+ici(bande_b(.74,1.72),(x*a*.62,b+.02,h-.24),pi)
    O+=dragon((0,-b+.10,h+.60),1.45,0)+vasque((-1.60,-2.62,h+.42),.72,0)+vasque((1.60,-2.62,h+.42),.72,0)+troncs_('pied',[((x,-2.62,h),(x,-2.62,h+.44),.09,.08) for x in(-1.60,1.60)],X.brun)+tonneau_b((1.55,2.75,h+.08),.24,.60)+ici(ratelier_b(1.2,'lll',.95),(-1.35,2.70,h+.08),.1)
    O+=neige_ciel(D_,-a+.3,a-.3,-b+.3,b-.3,.30,.07,7,.06,None,lambda x,y:1 if x*x+y*y<3.6 or(abs(x)<.6 and y<0) else 0)
    return O+ici(NB.BB.tour_guet(False),(0,.05,.95),TOUR,.86)
