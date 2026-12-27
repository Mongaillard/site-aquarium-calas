# remparts_peuples.py : les murs, portails et tours des orques (palissades de troncs, os et peaux) et des mages (pierre de lune, ardoise violette, cristaux).
# remparts.py les ajoute à ses PEUPLES : `remparts_peuples.ajoute(globals())`. Mêmes pièces, même repère (voir son en-tête).
import sys,math; from math import sin,cos,pi,tau
def ajoute(g):
    globals().update({k:v for k,v in g.items() if not k.startswith('__')})
    import orques_bat2 as OB,mages_bat2 as MB; globals().update(OB=OB,MB=MB)
    g['PEUPLES'].update(orque=dict(dossier='orques/',matieres=OB.matieres_orq,module=orq_module,joint=orq_joint,tourelle=orq_tourelle,tour_porte=orq_tour_porte,porte=orq_porte,vantail=orq_vantail,tour=orq_tour),
        mage=dict(dossier='mages/',matieres=MB.matieres_mag,module=mag_module,joint=mag_joint,tourelle=mag_tourelle,tour_porte=mag_tour_porte,porte=mag_porte,vantail=mag_vantail,tour=mag_tour))
# ======== ORQUES : deux rangs de troncs appointés sur un talus de boue et de pierres, liés de cordes ; boucliers, peaux peintes, défenses et crânes
RY=.33                                # où est chaque rang de troncs
def fut_(x,y,h,r,t=(0,0),pointu=True):
    q=V((x,y,0)); t=V((*t,0)); O=[tube('pieu',[q,q+V((0,0,h*.5))+t*.5,q+V((0,0,h-r*2.4))+t],r,X.pieu,res=3)]
    return O+([tube('bout',[q+V((0,0,h-r*2.45))+t,q+V((0,0,h+r*.7))+t*1.1],lambda u:r*(1-u*.93),X.boisc2,res=3)] if pointu else sciage(q+V((0,0,h-r*2.4))+t,r))
def sciage(p,r): return [cyl('sci',tuple(V(p)+V((0,0,-.03))),r*.99,r*.97,.045,X.boisc2,16),cyl('cer',tuple(V(p)+V((0,0,.012))),r*.60,r*.58,.008,X.planche,14)]   # le bout scié d'un tronc debout
def orq_rang(x0,x1,y,h=HAUT if 'HAUT' in globals() else 3.2,pointu=True,garde=lambda x:True):
    n=max(1,round((x1-x0)/.345)); d=(x1-x0)/n; return [o for i in range(n) for x in(x0+(i+.5)*d,) if garde(x) for o in fut_(x,y,(h(x) if callable(h) else h)*U(.94,1.07),d*.53*U(.90,1.06),(U(-.03,.03),U(-.03,.03)),pointu)]
def orq_talus(x0,x1,pierres=True):
    e=EP+.34; k=.30; O=[biseaute('tal',[(x0,-e,0),(x1,-e,0),(x1,e,0),(x0,e,0),(x0,-e+k,.40),(x1,-e+k,.40),(x1,e-k,.40),(x0,e-k,.40)],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],X.sable,0)]
    if pierres: n=max(1,round((x1-x0)/.46)); d=(x1-x0)/n; O+=[roc((x0+(i+.5)*d+U(-.05,.05),s*(e-.06),.07),(d*U(.40,.56),U(.17,.25),U(.15,.25)),4100+i*7+(s>0)) for i in range(n) for s in(-1,1)]
    return O
def orq_liens(x0,x1,Z=(.95,2.35)):
    """les longerons, d'un bout à l'autre, et leurs cordes"""
    y=RY+.21; n=max(1,round((x1-x0)/.82)); d=(x1-x0)/n; O=[tube('lon',[(x0,s*y,z),(x1,s*y,z)],.062,X.boisc2,res=2) for z in Z for s in(-1,1)]
    return O+[tube('lig',[(x+.10*sin(b),s*y+.085*cos(b)*s,z+.085*sin(b)) for b in np.linspace(0,tau,9)],.024,X.corde,res=2) for i in range(n) for z in Z for s in(-1,1) for x in(x0+(i+.35)*d,x0+(i+.42)*d)]
def orq_corps(x0,x1,garde=lambda x:True):
    n=max(1,round((x1-x0)/.27)); d=(x1-x0)/n; return orq_talus(x0,x1)+orq_rang(x0,x1,-RY,HAUT,garde=garde)+orq_rang(x0,x1,RY,HAUT,garde=garde)+orq_liens(x0,x1)+[amas('ron',[((x0+(i+.5)*d,0,HAUT-.52),(d/2-.012,RY,.035),U(-.02,.02)) for i in range(n)],X.planche,.008)]
def orq_contrefort(x):
    """tous les pans : une jambe de force liée, et une défense tournée vers l'ennemi"""
    return deux(lambda:[tube('jam',[(x,-EP-.62,0),(x,-RY-.10,HAUT*.76)],.115,X.pieu,res=3),defense_((x,-RY-.12,HAUT*.70),(x,-RY-.88,HAUT*1.02),(0,-.12,-.16),.095,n=9)]+ligature_((x,-RY-.17,HAUT*.70),.15))
def ligature_(p,r,n=3): return OB.ligature(p,r,n)
def defense_(*a,**k): return OB.defense_(*a,**k)
def peau_pendue(l,h,p,mat=None): return ici([o for o in OB.toile_peau((-l/2,-.05,-h),(l/2,-.05,-h),(l/2,0,0),(-l/2,0,0),.02,mat or X.peinte,12,8)]+[tube('pep',[(-l/2-.10,-.02,.01),(l/2+.10,-.02,.01)],.045,X.osse,res=2)],p)
def orq_module(l,v,e):
    if e==2: return orq_talus(-l/2,l/2)+orq_rang(-l/2,l/2,-RY,lambda x:1.25+.35*sin(x*4+v*2),False,lambda x:sin(x*9+v)>-.55)+orq_rang(-l/2,l/2,RY,lambda x:1.15+.3*sin(x*5+v),False,lambda x:sin(x*7+v)>-.2)+(tas_bois((0,-1.10,0),.08,1.3) if v%2 else tas_pierres((l*.10,-1.15,0),.2,s=.17))
    if e==3: return orq_talus(-l/2,l/2)+orq_rang(-l/2,l/2,-RY,lambda x:2.55+.30*sin(x*3+v*2),False)+orq_rang(-l/2,l/2,RY,lambda x:2.4+.3*sin(x*4+v),False)+orq_liens(-l/2,l/2,(.95,))+etais(l,2.3)
    if e==1:
        c=l*(.06 if v%2 else -.05); w=l*.30; f=lambda x:abs(x-c)<w; H=lambda x:HAUT*(.26+.62*(abs(x-c)/w)**1.5)*U(.8,1.15)
        O=orq_talus(-l/2,l/2)+[o for y in(-RY,RY) for o in orq_rang(-l/2,l/2,y,HAUT,garde=lambda x:not f(x))+orq_rang(-l/2,l/2,y,H,False,f)]+orq_liens(-l/2,c-w)+orq_liens(c+w,l/2)+orq_contrefort(-l/2)
        O+=[o for a,b in(((c-w*.8,-1.15,.16),(c+w*.7,-.95,.18)),((c-w*.2,-.55,.95),(c+w*.55,-1.30,.14)),((c-w*.5,1.05,.15),(c+w*.8,1.20,.16))) for o in rondin(a,b,.15)]
        return O+cailloux(c-w,c+w,-EP-.62,6,mat=X.brute)+peau_pendue(.62,.70,(-l*.33,-RY-.30,2.42))
    O=orq_corps(-l/2,l/2)+orq_contrefort(-l/2)
    if v==0: O+=deux(lambda:peau_pendue(.86,1.10,(0,-RY-.29,2.46)))
    elif v==1: O+=deux(lambda:[o for s in(-1,1) for o in OB.bouclier_o((s*.42,-RY-.32,1.72),.33)])
    elif v==2: O+=deux(lambda:peau_pendue(.66,.95,(-.42,-RY-.29,2.46))+OB.crane_g((.52,-RY-.34,2.05),.56,0,1.,dents=False))
    else: O+=deux(lambda:OB.bouclier_o((-.40,-RY-.32,1.78),.33)+peau_pendue(.60,.95,(.48,-RY-.29,2.46)))+OB.herse([(l*.10,-EP-.30,-1.5),(l*.32,-EP-.30,-1.7)],.85)
    if l>3.4: O+=deux(lambda:[o for s in(-1,1) for o in(OB.bouclier_o((s*l*.33,-RY-.32,1.72),.33) if v%2==0 else peau_pendue(.60,.95,(s*l*.33,-RY-.29,2.46)))])
    return O
def orq_tour_(a,h,e):
    """une tour carrée de troncs : angles en défenses, plate-forme, garde de pieux courts"""
    q=a-.16; c=[(-q,-q),(q,-q),(q,q),(-q,q)]; O=[o for i in range(4) for o in ici(orq_rang(-q,q,-q,h,False),(0,0,0),i*G)]+[boite('rem',-q,q,-q,q,0,h-.5,X.noir,0)]+[tube('ang',[(x,y,0),(x*.99,y*.99,h+.95)],lambda u:.17*(1.05-.15*u),X.pieu,res=3) for x,y in c]+[o for x,y in c for o in sciage((x*.99,y*.99,h+.95),.155)]
    O+=[roc((x,y,.08),(U(.24,.36),U(.20,.28),U(.18,.28)),4300+i*3) for i in range(4) for k in(-.55,0,.55) for x,y in((k*a*1.2,-a-.06),) for x,y in((x*cos(i*G)-y*sin(i*G),x*sin(i*G)+y*cos(i*G)),)]
    z=h; O+=OB.plateforme(-a-.20,a+.20,-a-.20,a+.20,z)+quatre(lambda:[tube('lon',[(-a-.1,-a-.05,w),(a+.1,-a-.05,w)],.062,X.boisc2,res=2) for w in(h*.32,h*.72)])
    for i in range(4):
        if e and i in(0,1): O+=ici(OB.pieux_z([(-a-.08,-a-.10),(-a*.25,-a-.10)],z,.60),(0,0,0),i*G); continue
        O+=ici(OB.pieux_z([(-a-.08,-a-.10),(a+.08,-a-.10)],z,.68)+[tube('gc',[(-a-.12,-a-.20,z+.36),(a+.12,-a-.20,z+.36)],.042,X.boisc2,res=2)],(0,0,0),i*G)
    for i,(x,y) in enumerate(c):
        if e and i==1: continue
        O+=[defense_((x*1.05,y*1.05,z-.30),(x*1.62,y*1.62,z+1.05),(x*.30,y*.30,-.30),.115)]
    return O
def orq_brut(a,h,e): return [o for i in range(4) for o in ici(orq_rang(-a+.2,a-.2,-a+.2,lambda x:h+.25*sin(x*6+i),False,lambda x:e==3 or sin(x*9+i*2)>-.6),(0,0,0),i*G)]+[roc((U(-a,a),-a-.05,.07),(.28,.22,.20),4400+i) for i in range(4)]+([tube('lis',[(-a-.4,-a-.25,z),(a+.4,-a-.25,z)],.045,X.poutre,res=2) for z in(h*.5,h*.95)]+[tube('pch',[(x,-a-.25,0),(x,-a-.25,h+.6)],.05,X.poutre,res=2) for x in(-a-.2,a+.2)] if e==3 else [])
def orq_joint(e):
    if e>1: return orq_brut(.86,(1.05,2.45)[e-2],e)
    r=.70; O=[]
    for i in range(10):
        b=tau*(i+.5)/10; k=e and i in(6,7,8); O+=fut_(r*cos(b),r*sin(b),(HAUT+.62)*U(.95,1.06) if not k else U(1.1,1.9),.235*U(.93,1.06),(U(-.03,.03),U(-.03,.03)),not k)
    O+=fut_(0,0,HAUT+1.0,.26)+[tube('lig',[((r+.25)*cos(b),(r+.25)*sin(b),z+k*.075) for b in np.linspace(0,tau,25)],.040,X.corde,res=2) for z in((.9,HAUT-.35) if not e else (.8,)) for k in range(4)]+[roc((1.0*cos(b),1.0*sin(b),.07),(.30,.24,.22),4500+int(b*9)) for b in np.linspace(.2,tau+.2,10)[:-1]]
    if not e: O+=OB.crane_g((0,-r-.40,HAUT-.62),.74,0,1.05)+[defense_((.86*cos(b),.86*sin(b),HAUT-.1),(1.62*cos(b),1.62*sin(b),HAUT+.95),(.25*cos(b),.25*sin(b),-.25),.10) for b in(-2.5,-.64,.64,2.5)]
    return O+(cailloux(-1,1,-1.4,5,mat=X.brute) if e else [])
def orq_tourelle(e):
    if e>1: return orq_brut(N_,(1.05,2.9)[e-2],e)
    h=3.75; O=orq_tour_(N_,h,e); O+=quatre(lambda:peau_pendue(1.02,1.55,(0,-N_-.10,h-.20)))+(OB.crane_g((0,-N_-.30,h-.12),.62,0,1.) if not e else [])
    return O+(cailloux(-1.2,1.2,-N_-.5,7,mat=X.brute) if e else brasero((0,.05,h+.05),.42))
def orq_tour_porte(e):
    a=1.02; h=4.05
    if e>1: return orq_brut(a,(1.1,3.2)[e-2],e)
    O=orq_tour_(a,h,e)+quatre(lambda:peau_pendue(1.12,1.9,(0,-a-.10,h-.22)))
    if e: return O+cailloux(-1.2,1.2,-a-.5,7,mat=X.brute)
    t=h+1.35; q=a+.16; c=[(-q,-q,t),(q,-q,t),(q,q,t),(-q,q,t)]; s=(0,0,t+1.25); O+=[tube('po',[(x*.86,y*.86,h),(x*.86,y*.86,t+.05)],.075,X.pieu,res=2) for x,y,_ in c]
    for i in range(4): O+=OB.toile_peau(c[i],c[(i+1)%4],s,s,.07,X.peau if i%2 else X.peinte)
    return O+[tube('ar',[c[i],s,(-c[i][0]*.14,-c[i][1]*.14,t+1.62)],.050,X.pieu,res=2) for i in range(4)]+OB.crane_g((0,-a-.34,h-.10),.72,0,1.1)
def orq_vantail(l,h):
    n=max(3,round(l/.27)); d=l/n; O=[tube('vt',[((i+.5)*d,0,0),((i+.5)*d,0,h-.12-.10*(i%2))],d*.52,X.pieu,res=3) for i in range(n)]+[tube('vb',[((i+.5)*d,0,h-.14-.10*(i%2)),((i+.5)*d,0,h+.16-.10*(i%2))],lambda u:d*.51*(1-u*.9),X.boisc2,res=3) for i in range(n)]
    return O+[amas('fer',[((l/2,s*(d*.50+.03),h*k),(l/2-.02,.030,.075),0) for k in(.22,.70) for s in(-1,1)],X.ferbrut,.01)]+[tube('pt',[((i+.5)*d,s*d*.5,h*k),((i+.5)*d,s*(d*.5+.20),h*k)],lambda u:.045*(1-.9*u),X.ferbrut,res=2) for i in range(n) for k in(.22,.70) for s in(-1,1)]
def orq_porte(l,o,e):
    w=l-2*1.0; b=min(2.05,w-.42); h=2.72; H_=3.45; E_=.60
    if e>1: return [x for s in(-1,1) for x in ici(orq_rang(-(w-b)/4,(w-b)/4,0,(1.2,2.7)[e-2],False),(s*(b/2+(w-b)/4),0,0))]+(tas_bois((0,-1.2,0),.1,1.5) if e==2 else [tube('ceb',[(s*b*.5,y,0),(s*b*.5,y,2.9)],.075,X.pieu,res=2) for s in(-1,1) for y in(-.3,.3)]+[tube('tir',[(-b/2-.2,y,2.8),(b/2+.2,y,2.8)],.08,X.pieu,res=2) for y in(-.3,.3)])
    O=[x for s in(-1,1) for y in(-E_+.15,E_-.15) for x in ici(orq_rang(-(w-b)/4,(w-b)/4,y,H_,False),(s*(b/2+(w-b)/4),0,0))]+[tube('jam',[(s*(b/2+.10),y,0),(s*(b/2+.06),y,H_+.35)],.17,X.pieu,res=3) for s in(-1,1) for y in(-E_,E_)]+[o for s in(-1,1) for y in(-E_,E_) for o in sciage((s*(b/2+.06),y,H_+.35),.17)]
    O+=[x for y in(-E_+.02,0,E_-.02) for z in(h+.20,) for x in rondin((-w/2-.05,y,z),(w/2+.05,y,z),.20)]+[boite('nu',-b/2,b/2,-.02,.02,h-.02,h+.1,X.noir,0)]+OB.plateforme(-w/2,w/2,-E_-.18,E_+.18,H_+.02)+[x for y in(-E_-.12,E_+.12) for x in OB.pieux_z([(-w/2+.1,y),(w/2-.1,y)],H_+.05,.62)]
    O+=deux(lambda:OB.crane_g((0,-E_-.30,h+.30),1.12,0,1.12,not e)+[defense_((s*(b/2+.16),-E_-.62,0),(s*b*.20,-E_-.62,h+.05),(s*.46,-.06,.12),.155) for s in(-1,1)])
    if (w-b)/2>.62: O+=deux(lambda:[x for s in(-1,1) for x in peau_pendue(.80,1.45,(s*(b/2+(w-b)/4+.10),-E_-.12,H_-.25))])
    return O+[x for s in(-1,1) for x in battant(orq_vantail,b,h-.10,s,o,E_)]+[boite('seuil',-b/2,b/2,-E_-.25,E_+.25,0,.04,X.sable,.01)]
def orq_tour():
    a=30/MONDE; b=30/sin(ELEV)/MONDE; h=2.95; q,r=a-.20,b-.20; O=[boite('rem',-q,q,-r,r,0,h-.12,X.noir,0)]
    for l,d,g,m in((q,r,0,0),(r,q,1,0),(q,r,2,0),(r,q,3,0)): O+=ici(orq_rang(-l,l,-d,h,False)+[tube('lon',[(-l-.1,-d-.20,z),(l+.1,-d-.20,z)],.066,X.boisc2,res=2) for z in(.95,2.25)]+OB.pieux_z([(-l,-d-.06),(l,-d-.06)],h-.10,.80),(0,0,0),g*G)
    O+=OB.plateforme(-a,a,-b,b,h)+[tube('ang',[(x*q,y*r,0),(x*q,y*r,h+1.15)],.19,X.pieu,res=3) for x in(-1,1) for y in(-1,1)]+[o for x in(-1,1) for y in(-1,1) for o in sciage((x*q,y*r,h+1.15),.19)]+[defense_((x*q*1.06,y*r*1.03,h-.3),(x*(q+.95),y*(r+.75),h+1.05),(x*.25,y*.25,-.28),.13) for x in(-1,1) for y in(-1,1)]
    O+=[roc((x,-b-.10,.09),(U(.28,.40),U(.22,.30),U(.20,.32)),4600+i) for i,x in enumerate(np.linspace(-a,a,8))]+[x for s in(-1,1) for x in peau_pendue(.95,1.75,(s*a*.52,-b-.10,h-.20))]+OB.crane_g((0,-b-.42,h-.75),1.05,0,1.1)
    H=5.35; O+=OB.guet((0,.10,0),H,1.02)+OB.crane_g((.30,-1.18,H-.30),.80,0,1.1,True)+brasero((.2,.35,H+.05),.42)+[defense_((1.12*cos(t),1.12*sin(t)+.1,H-.25),(1.90*cos(t),1.90*sin(t)+.1,H+.80),(.30*cos(t),.30*sin(t),-.28),.11) for t in(-2.4,-.75,.85,2.35)]
    return O+brasero((-1.55,-2.75,h+.05),.55)+brasero((1.55,-2.75,h+.05),.55)+tonneau((1.45,2.55,h+.05),.20,.52)+drapeau((-.90,.95,H+1.3),2.1,1.05,.50,VENT)
# ======== MAGES : pierre de lune, faîte d'ardoise violette à crête d'or, vitraux allumés, étoiles et cristaux
def mag_contrefort(x):
    """un contrefort à ressauts, et le cristal qui le coiffe"""
    return deux(lambda:[boite('cf1',x-.23,x+.23,-EP-.40,-EP+.05,0,1.35,X.mur,.03),boite('cf2',x-.18,x+.18,-EP-.27,-EP+.05,1.35,HAUT-.35,X.mur,.03),biseaute('cft',[(x-.25,-EP-.43,1.33),(x+.25,-EP-.43,1.33),(x+.25,-EP,1.33),(x-.25,-EP,1.33),(x-.20,-EP-.25,1.62),(x+.20,-EP-.25,1.62),(x+.20,-EP,1.62),(x-.20,-EP,1.62)],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],X.blanc,.015),boite('cfp',x-.29,x+.29,-EP-.46,-EP+.05,0,.34,X.mur2,.03),boite('cfc',x-.24,x+.24,-EP-.34,-EP+.05,HAUT-.37,HAUT-.24,X.blanc,.02)]+MB.gemme_((x,-EP-.13,HAUT-.26),.72,X.gemme,.21))
def mag_corps(x0,x1):
    n=max(1,round((x1-x0)/(T/6))); d=(x1-x0)/n; O=[boite('mu',x0,x1,-EP,EP,0,HAUT,X.mur,0),boite('so',x0,x1+.004,-EP-.10,EP+.10,0,.34,X.mur2,0),boite('co',x0,x1+.008,-EP-.15,EP+.15,HAUT-.05,HAUT+.09,X.blanc,0),boite('fr',x0,x1+.004,-EP-.025,EP+.025,HAUT-.44,HAUT-.18,X.drap,0)]+[boite('fi',x0,x1+.006,-EP-.045,EP+.045,z,z+.045,X.dore,0) for z in(HAUT-.49,HAUT-.18)]
    return O+deux(lambda:[o for i in range(n) for o in ici(penche(MB.etoile_plate((0,0,0),.080,0,X.dore,5,.02),(0,0,0),'X',G),(x0+(i+.5)*d if True else 0,-EP-.03,HAUT-.31))]) if abs(x0+x1)<.01 else O
def mag_toit(x0,x1,z=HAUT+.08 if 'HAUT' in globals() else 3.28,m=.98,deb=.32):
    O=[]
    for s in(-1,1): a,b=((x0,-1),(x1,-1)) if s<0 else ((x1,1),(x0,1)); O+=pan_tuiles((a[0],a[1]*(EP+deb),z),(b[0],b[1]*(EP+deb),z),(b[0],0,z+m),(a[0],0,z+m),.205,.26)
    n=max(1,round((x1-x0)/(T/4))); d=(x1-x0)/n; return O+[tube('cre',[(x0,0,z+m+.02),(x1,0,z+m+.02)],.055,X.dore,res=2)]+[tube('crp',[(x0+(i+.5)*d,0,z+m),(x0+(i+.5)*d,0,z+m+.32)],lambda u:.040*(1-.92*u),X.dore,res=2) for i in range(n)]
def mag_etoile(r,p):
    """une grande étoile d'or dans son cercle de runes"""
    return ici(penche([anneau('hal',(0,0,0),r*1.10,r*1.22,.035,X.dore,40),anneau('run',(0,0,0),r*.84,r*.92,.030,X.runes,36)]+MB.etoile_plate((0,0,.01),r*1.02,0,X.dore,8,.06)+MB.gemme_((0,0,-.03),r*.42,X.gemme,.5),(0,0,0),'X',G),p)
def mag_module(l,v,e):
    if e==2: return mur_brut((-l/2,0),(l/2,0),lambda s:.95+.35*sin(s*7+v*2),EP,(),.52,.30)+(tas_pierres((l*.10,-1.05,0),.2,s=.17) if v%2==0 else tas_bois((0,-1.02,0),.08,1.2))
    if e==3: return mur_brut((-l/2,0),(l/2,0),lambda s:2.35+.30*sin(s*6+v*2),EP,(),.52,.30)+deux(lambda:[boite('so',-l/2,l/2,-EP-.10,-EP+.02,0,.34,X.mur2,0)])+etais(l,2.3)
    if e==1:
        B,c,w=breche(l,v,X.brute); O=B+mag_corps(-l/2,c-w*.92)+mag_corps(c+w*.92,l/2)+[boite('so',c-w*.92,c+w*.92,-EP-.10,EP+.10,0,.34,X.mur2,0)]+mag_contrefort(-l/2)
        O+=mag_toit(-l/2,c-w*1.05)+mag_toit(c+w*1.05,l/2)+[tube('chv',[(c-w*1.05,0,HAUT+.95),(c-w*.35,.05,HAUT+.62)],.05,X.poutre,res=2),tube('chv',[(c+w*1.1,-.3,HAUT+.2),(c+w*.45,-.42,HAUT-.35)],.045,X.poutre,res=2)]
        return O+cailloux(c-w,c+w,-EP-.42,8,mat=X.brute)+cailloux(c-w,c+w,EP+.42,5,mat=X.brute)+MB.gemme_((c+w*.2,-EP-.55,-.05),.40,X.gemme,.28)
    O=mag_corps(-l/2,l/2)+mag_toit(-l/2,l/2)+mag_contrefort(-l/2)
    if v%2==0: O+=deux(lambda:ici(fanion(.52,1.60),(0,-EP+.02,HAUT-.46)))
    elif v==1: O+=deux(lambda:[o for s in(-1,1) for o in MB.fenetre_m(.24,.92,(s*.33,-EP-.01,1.20))])
    else: O+=deux(lambda:mag_etoile(.46,(0,-EP-.02,1.62)))+MB.lavandes([(-.45,-EP-.35,.26),(.55,-EP-.38,.24)])
    if l>3.4: O+=deux(lambda:[o for s in(-1,1) for o in(MB.fenetre_m(.24,.92,(s*l*.27,-EP-.01,1.20)) if v%2==0 else ici(fanion(.44,1.45),(s*l*.29,-EP+.02,HAUT-.46)))])
    if v==2: O+=MB.grappe((l*.24,-EP-.42,0),.52,4,X.gemmev)
    return O
def mag_fut(r,h,ban=()):
    k=.90; rz=lambda z:r*(1-(1-k)*z/h); return rz,[rond('fut',(0,0,0),[(r+.13,0),(r+.12,.24),(r+.01,.50)]+[(rz(z),z) for z in np.linspace(.54,h,6)],X.murr,36),rond('cord',(0,0,h*.46),[(rz(h*.46)-.02,-.07),(rz(h*.46)+.06,-.03),(rz(h*.46)+.06,.04),(rz(h*.46)-.02,.08)],X.blanc,36)]+[o for b in ban for o in ici(fanion(r*.62,min(1.6,h*.42)),(rz(h)*cos(b)*1.03,rz(h)*sin(b)*1.03,h-.22),b+G)]
def mag_ruine(r,h):
    """la tour dont le toit est tombé"""
    rz,O=mag_fut(r,h,(-G,)); R=rz(h)+.20; O+=[rond('cour',(0,0,h),[(rz(h)-.05,-.05),(R-.04,0),(R,.06),(R,.30),(R-.16,.30),(R-.16,.10),(.01,.10)],X.murr,36)]+[tube('chv',[(R*.8*cos(b),R*.8*sin(b),h+.25),(R*.25*cos(b+.5),R*.25*sin(b+.5),h+U(.7,1.25))],.048,X.poutre,res=2) for b in(.4,1.7,2.9,4.4,5.4)]
    for i in range(13):
        if i%4: b=tau*i/13; O.append(boite('mer',-.15,.15,-.07,.07,0,U(.16,.44),X.brute,.03)); ici([O[-1]],((R-.08)*cos(b),(R-.08)*sin(b),h+.28),b+G)
    return O
def mag_joint(e):
    if e>1: return noeud_brut(.84,(1.0,2.45)[e-2],e)
    r=.98; h=HAUT; O=[prisme('jf',(0,0,0),r,r,h,X.mur,8,.03),prisme('jp',(0,0,0),r+.13,r+.10,.36,X.mur2,8,.04),prisme('jr',(0,0,h-.44),r+.03,r+.03,.26,X.drap,8,0)]+[prisme('ji',(0,0,z),r+.055,r+.055,.045,X.dore,8,0) for z in(h-.49,h-.18)]+[prisme('jc',(0,0,h-.05),r+.15,r+.19,.15,X.blanc,8,.025)]
    if e: return O+[tube('chv',[(.8*cos(b),.8*sin(b),h+.1),(.2*cos(b+.4),.2*sin(b+.4),h+U(.6,1.1))],.05,X.poutre,res=2) for b in(.3,1.8,3.2,4.9)]+cailloux(-1,1,-1.4,6,mat=X.brute)
    return O+MB.fleche_toit((0,0,h+.09),r+.36,1.55,10,.12,-G,crist=True)+[o for i in(5,6,7) for o in ici(MB.fenetre_m(.20,.72,(0,-.01,1.25)),(r*cos(pi/8)*cos(tau*i/8),r*cos(pi/8)*sin(tau*i/8),0),tau*i/8+G)]
def mag_tourelle(e):
    if e>1: return noeud_brut(N_,(1.05,2.9)[e-2],e)
    if e: return mag_ruine(.92,3.45)+cailloux(-1.2,1.2,-N_-.45,8,mat=X.brute)
    return MB.tour_ronde((0,0,0),.90,3.45,1.85,.22,0.,ban=(-G,),fen=6,evase_=.08,talus_=.12,dec=.35)
def mag_tour_porte(e):
    if e>1: return noeud_brut(1.0,(1.1,3.2)[e-2],e)
    if e: return mag_ruine(1.0,4.2)+cailloux(-1.2,1.2,-1.45,8,mat=X.brute)
    return MB.tour_ronde((0,0,0),1.0,4.15,2.15,0.,0.,ban=(-G,0.,pi),fen=6,evase_=.12,talus_=.12,dec=.35,crist=True)
def mag_vantail(l,h):
    n=max(4,int(l/.18)); return [amas('vt',[(((i+.5)*l/n,0,h/2),(l/n/2-.006,.048,h/2),0) for i in range(n)],X.planche,.008),amas('vb',[((l/2,s*.056,h*k),(l/2-.03,.016,.045),0) for k in(.13,.50,.87) for s in(-1,1)],X.dore,.005)]+[o for s in(0,1) for o in ici(ici(penche(MB.etoile_plate((0,0,0),.26,0,X.dore,8,.05),(0,0,0),'X',G),(l*.5,-.06,h*.68)),(0,0,0) if s==0 else (l,0,0),s*pi)]
def mag_porte(l,o,e):
    w=l-2*1.0; b=min(2.05,w-.42); h=2.75; H_=3.85; E_=.62
    if e>1: return [x for s in(-1,1) for x in mur_brut((s*w/2,0),(s*b/2,0),lambda q:(1.0,2.7)[e-2]+.2*sin(q*9),E_*.8,(),.5,.30)]+(tas_pierres((0,-1.2,0),.2,s=.17) if e==2 else [tube('cin',[(b/2*cos(q),y,1.9+b/2*sin(q)) for q in(0,.6,1.2,1.94,2.54,pi)],.05,X.boisc2,res=2) for y in(-E_*.6,E_*.6)]+[tube('ceb',[(s*b*.45,y,0),(s*b*.45,y,1.9)],.05,X.poutre,res=2) for s in(-1,1) for y in(-E_*.6,E_*.6)])
    O=[panneau('pf',w,H_,2*E_,[(0,-.4,b,h+.4)],X.mur)]+deux(lambda:arc_claveaux(0,0,b,h,-E_,.24,.12,11)+[boite('fr',-w/2,w/2,-E_-.03,-E_+.05,H_-.44,H_-.18,X.drap,0)]+[boite('fi',-w/2,w/2,-E_-.05,-E_+.05,z,z+.045,X.dore,.006) for z in(H_-.49,H_-.18)])+[boite('co',-w/2,w/2,-E_-.16,E_+.16,H_-.06,H_+.10,X.blanc,.03)]
    # le gâble : une grande étoile dans son cercle, entre deux cristaux ; le toit file de part et d'autre
    g=min(w*.5,1.25); O+=[x for s in(-1,1) for x in pan_tuiles((-w/2*(-s),s*(E_+.30),H_+.10),(w/2*(-s),s*(E_+.30),H_+.10),(w/2*(-s),0,H_+1.15),(-w/2*(-s),0,H_+1.15),.205,.26)]+[tube('cre',[(-w/2,0,H_+1.18),(w/2,0,H_+1.18)],.06,X.dore,res=2)]
    O+=deux(lambda:[biseaute('gab',[(-g,-E_-.20,H_+.02),(g,-E_-.20,H_+.02),(0,-E_-.20,H_+1.62),(-g,-E_+.30,H_+.02),(g,-E_+.30,H_+.02),(0,-E_+.30,H_+1.62)],[(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)],X.mur,.02)]+[tube('gar',[(s*(g+.10),-E_-.22,H_-.02),(0,-E_-.22,H_+1.74)],.075,X.dore,res=2) for s in(-1,1)]+mag_etoile(.40,(0,-E_-.24,H_+.62))+MB.gemme_((0,-E_-.10,H_+1.70),.62,X.gemme,.24))
    if (w-b)/2>.62: O+=deux(lambda:[o_ for s in(-1,1) for o_ in ici(fanion(.46,1.5),(s*(b/2+(w-b)/4+.08),-E_+.01,H_-.52))])
    return O+[x for s in(-1,1) for x in battant(mag_vantail,b,h-.02,s,o,E_)]+[boite('seuil',-b/2,b/2,-E_-.25,E_+.25,0,.05,X.pave2,.02)]
def mag_tour():
    a=30/MONDE; b=30/sin(ELEV)/MONDE; h=3.20; O=[boite('bas',-a,a,-b,b,0,h,X.mur,.04),boite('bap',-a-.12,a+.12,-b-.12,b+.12,0,.42,X.mur2,.05),boite('bfr',-a-.03,a+.03,-b-.03,b+.03,h-.46,h-.20,X.drap,0)]+[boite('bfi',-a-.055,a+.055,-b-.055,b+.055,z,z+.045,X.dore,.006) for z in(h-.51,h-.20)]+[boite('bpl',-a-.18,a+.18,-b-.18,b+.18,h-.02,h+.13,X.blanc,.03)]+dalles(a-.20,b-.20,h+.13)
    c=[(-a-.04,-b-.04),(a+.04,-b-.04),(a+.04,b+.04),(-a-.04,b+.04)]
    for i in range(4): O+=creneaux(c[i],c[(i+1)%4],h+.11,X.mur,.46,.34,.14,.40,True)
    for x,y in c: O+=ici([prisme('pin',(0,0,h+.10),.30,.27,.62,X.mur,8,.02),prisme('pic',(0,0,h+.70),.34,.36,.10,X.blanc,8,.02)]+MB.gemme_((0,0,h+.74),.95,X.gemme,.24),(x*.97,y*.98,0))
    for x in(-a*.56,a*.56): O+=ici(fanion(.72,1.85),(x,-b+.01,h-.50))
    return O+mag_etoile(.62,(0,-b-.02,1.62))+MB.grappe((1.45,2.45,h+.12),.80,5)+MB.livres((-1.5,2.5,h+.14),4)+ici(MB.tour_guet(False),(0,.05,.75),TOUR)
