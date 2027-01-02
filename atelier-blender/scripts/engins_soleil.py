# engins_soleil.py : les engins des Solariens. Le bélier d'Amon (tête de bélier d'or sous le disque du soleil, vélum rayé, proue de barque) et la catapulte de cèdre
# (bras et portique peints, colonnes papyrus, soleil ailé). Les charpentes et les gestes sont ceux d'engins.py ; les matières et les ornements leur sont propres.
import engins as E, batis as BT
from engins import *
from engins_gestes import GESTES
from soleil import raye_
def mat_sol():
    import solariens as SO; matieres_engins(); SO.matieres_sol()
    X.chene_=varie(m_bois('cedre-e',(.430,.245,.090)),.26,.02,.12); X.sombre=varie(m_bois('cedre-s',(.225,.120,.046)),.26,.015); X.clair_=varie(m_bois('cedre-c',(.600,.360,.150)),.24,.02,.12); X.tronc=varie(m_bois('cedre-t',(.470,.275,.115)),.22); X.bronze=m_uni('or-e',(.80,.47,.105),.27,1,.25,5); X.ferb=m_uni('bronze-s',(.46,.245,.085),.34,1,.30,6)
    X.velum=raye_('velum',(.012,.095,.52),(.80,.66,.42)); X.cordage=m_uni('corde-s',(.62,.48,.28),.88,0,.3,30); X.pierre_e=m_uni('gres-e',(.60,.40,.20),.92,0,.40,4); X.cornal=m_uni('cornal-e',(.42,.030,.014),.16,0,.10); X.equipe=list(X.equipe)+[X.velum]
def soleil_e(r,rayons=16,ep=.05):
    """un petit soleil d'or, face à +Z"""
    O=[rond('sod',(0,0,0),[(r*.60,0),(r*.60,ep),(r*.50,ep*1.5),(r*.42,ep*1.1),(.001,ep*2.0)],X.dore,28)]+spheres([(0,0,ep*1.7)],r*.15,X.cornal,2); vs=[];fs=[]
    for i in range(rayons): q=tau*i/rayons; R=r*(1.0 if i%2==0 else .82); w=tau/rayons*.36; k=len(vs); vs+=[(r*.6*cos(q-w),r*.6*sin(q-w),.008),(r*.6*cos(q+w),r*.6*sin(q+w),.008),(R*cos(q),R*sin(q),.014),(r*.70*cos(q),r*.70*sin(q),ep*1.0)]; fs+=[(k,k+2,k+3),(k+3,k+2,k+1),(k,k+3,k+1)]
    return O+[objet('ray',vs,fs,X.dore,False)]
def ecu_s(p,r,a,pen=0):
    """le bouclier du désert : droit en bas, arrondi en haut, bleu du camp, liseré d'or, le soleil dessus"""
    P=[(-r*.78,-r*1.05),(r*.78,-r*1.05)]+[(r*.78*cos(q)*(1+.02*sin(q)),r*.35+r*.80*sin(q)) for q in np.linspace(0,pi,13)]; n=len(P); O=[objet('ecb',[(x,y,z) for z in(0,.045) for x,y in P],[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)],X.drap),tube('ecr',[(x,y,.040) for x,y in P+P[:1]],r*.075,X.dore,res=2)]
    s=soleil_e(r*.56)
    for o in s: o.matrix_basis=M.Translation((0,r*.12,.050))@o.matrix_basis
    O+=s
    for o in O: o.matrix_basis=M.Rotation(a,4,'Z')@M.Rotation(pi/2+pen,4,'X')@o.matrix_basis
    return lot(ici(O,p))
_ban=E.banniere_
def ban_s(p,l,h,a=0,vent=0.,phase=0.):
    O=[o for o in _ban((0,0,0),l,h,0,vent,phase) if not o.name.startswith('bnt')]; e=soleil_e(l*.34,12,.030)
    for o in e: o.matrix_basis=M.Translation((0,-.048,-h*.46))@M.Rotation(pi/2,4,'X')@o.matrix_basis
    return lot(ici(O+e,p,a))
def tete_amon(s=1.):
    """le bélier d'Amon : la tête toute d'or, le disque du soleil entre les cornes, un collier de lapis"""
    O=_tete(1.); k=[rond('dis',(0,0,0),[(.001,-.030),(.150,-.030),(.172,-.012),(.172,.012),(.150,.030),(.001,.036)],X.cornal,30),tube('cer',[(.172*cos(q),.172*sin(q),0) for q in np.linspace(0,tau,31)],.020,X.dore,res=2)]
    for o in k: o.matrix_basis=M.Translation((0,-.13,.455))@M.Rotation(pi/2,4,'X')@o.matrix_basis
    O+=k+[tube('ura',[(0,-.300,.255),(0,-.350,.330),(0,-.335,.405),(0,-.385,.440)],lambda u:.022*(1.1-.6*u),X.dore,res=3)]
    for i,(m,l) in enumerate(((X.dore,.045),(X.drap,.060),(X.dore,.022),(X.turq,.045),(X.dore,.045))): y=.02+sum((.045,.060,.022,.045,.045)[:i]); q=[rond('col',(0,0,0),[(.205,0),(.262-.006*i,.004),(.262-.006*i,l-.004),(.205,l)],m,28)]; q[0].matrix_basis=M.Translation((0,y,.012))@M.Rotation(-pi/2,4,'X')@q[0].matrix_basis; O+=q
    return ici(O,(0,0,0),0,s)
_tete=E.tete_belier
def lotus_(p,h=.42,s=1.):
    """un chapiteau de papyrus : tige d'or, corolle bleue bordée d'or, bouton de cornaline"""
    p=V(p); O=[rond('lob',p,[(.075*s,0),(.090*s,.02),(.050*s,.06),(.034*s,h*.45)],X.dore,14),rond('loc',p,[(.034*s,h*.42),(.060*s,h*.55),(.115*s,h*.80),(.128*s,h*.90),(.090*s,h*.86),(.001,h*.80)],X.drap,18),tube('lor',[p+V((.128*s*cos(q),.128*s*sin(q),h*.90)) for q in np.linspace(0,tau,21)],.012*s,X.dore,res=2)]
    return O+spheres([tuple(p+V((0,0,h*.93)))],.052*s,X.cornal,2)
def velum_(A,B,C,D,*_a,**_k):
    """un pan de toit en toile rayée, un peu creusée entre les chevrons, bordée d'or, des glands à l'égout"""
    A,B,C,D=map(V,(A,B,C,D)); n,m=26,12; q=(B-A).cross(D-A).normalized(); q=q if q.z>0 else -q; f=lambda u,v:A.lerp(B,u).lerp(D.lerp(C,u),v)+q*(.092-.034*sin(pi*v)*(.55+.45*abs(sin(2*pi*u)))); o=objet('velum',[tuple(f(i/n,j/m)) for j in range(m+1) for i in range(n+1)],[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(m) for i in range(n)],X.velum)
    o.data.attributes.new('raie','FLOAT','POINT').data.foreach_set('value',np.array([(B-A).length*(i/n)/.36 for j in range(m+1) for i in range(n+1)],'f4')); o.modifiers.new('e','SOLIDIFY').thickness=.018
    O=[o]+[tube('gal',[f(i/n,j) for i in range(n+1)],.026,X.dore,res=2) for j in(0,1)]+[tube('gal',[f(i,j/m) for j in range(m+1)],.026,X.dore,res=2) for i in(0,1)]; g=26
    # le lambrequin : une bande de festons bleus sous l'égout, un gland à chaque pointe
    vs=[];fs=[]; k=g*4
    for i in range(k+1): p=f(i/k,0); b=.10+.085*abs(sin(pi*i/4)); vs+=[tuple(p),tuple(p-V((0,0,b)))]
    l=objet('lamb',vs,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(k)],X.drap); l.modifiers.new('e','SOLIDIFY').thickness=.012; O+=[l,tube('gab',[V(vs[2*i+1]) for i in range(k+1)],.011,X.dore,res=1)]
    return O+[tube('gla',[V(vs[2*i+1]),V(vs[2*i+1])-V((0,0,.075))],lambda u:.009+.013*min(1,u*2.4),X.dore,res=2) for i in range(2,k,4)]
def remplace(f,**k):
    """monte la charpente commune avec les ornements d'ici, puis remet ceux d'avant"""
    a={n:getattr(E,n) for n in k}; [setattr(E,n,v) for n,v in k.items()]
    try: return f()
    finally: [setattr(E,n,v) for n,v in a.items()]
def belier_amon():
    from solariens import soleil_aile; ep=lambda p,h=.5:lotus_(p,.46); O,an=remplace(E.belier,ecu=ecu_s,banniere_=ban_s,tete_belier=tete_amon,pan_tuiles=velum_,epi=ep); xs,Y0,Y1,zb,zt=.62,-1.50,1.50,.52,1.68; f=zt+.78
    # la proue et la poupe d'une barque solaire : deux ombelles de papyrus qui se dressent au bout des longerons
    for s in(-1,1):
        for y,k in((Y0,-1),): O+=[tube('pro',[(s*xs,y-.06,zb),(s*(xs+.02),y+k*.34,zb+.05),(s*(xs+.05),y+k*.56,zb+.34),(s*(xs+.04),y+k*.50,zb+.66)],lambda u:.098*(1.02-.40*u),X.chene_,res=6)]+[o for t in(.30,.55,.80) for o in [tube('prc',[V((s*(xs+.03),y+k*(.20+.40*t),zb+.02+.62*t*t))+V((.105*(1-.36*t)*cos(q),.075*(1-.36*t)*sin(q)*(1 if t>.5 else .4),.07*(1-t)*sin(q))) for q in np.linspace(0,tau,17)],.018,X.dore,res=2)]]+lot(lotus_((s*(xs+.04),y+k*.49,zb+.62),.40,1.15))
    for y,a in((Y0-.19,0),(Y1+.19,pi)): O+=lot(ici(soleil_aile((0,0,0),1.05),(0,y,f-.30),a))
    s_=soleil_e(.30,16,.06)
    for o in s_: o.matrix_basis=M.Translation((0,Y0-.34,f+.30))@M.Rotation(pi/2,4,'X')@o.matrix_basis
    O+=lot(s_)
    def anime(g,x,m): return remplace(lambda:an(g,x,m),tete_belier=tete_amon)
    return O,anime
def catapulte_sol():
    from solariens import soleil_aile; O,an=remplace(E.catapulte,ecu=ecu_s,banniere_=ban_s,epi=lambda p,h=.5:lotus_(p,.44,1.1)); xs,Y0,Y1,zb,yp,zt=.52,-1.30,1.42,.56,-.42,1.72
    O+=lot(ici(soleil_aile((0,0,0),1.25),(0,yp-.115,zt-.10),0))
    for s in(-1,1):   # bandes peintes des montants, uræus dressés à l'avant, scarabées aux flancs
        O+=[boite('pei',s*xs-.088,s*xs+.088,yp-.113,yp+.113,z,z+.085,m,.006) for z,m in((zb+.36,X.drap),(zb+.445,X.turq),(zb+.70,X.drap),(zb+.785,X.dore))]
        O+=[tube('ure',[(s*xs,Y0-.16,zb+.06),(s*xs,Y0-.30,zb+.22),(s*xs,Y0-.20,zb+.42),(s*xs,Y0-.30,zb+.58),(s*xs,Y0-.42,zb+.55)],lambda u:.060*(1.05-.55*u),X.dore,res=5)]; c=[rond('cob',(0,0,0),[(.001,.0),(.075,.006),(.110,.030),(.085,.050),(.001,.056)],X.drap,18)]
        for o in c: o.matrix_basis=M.Translation((s*xs,Y0-.245,zb+.44))@M.Rotation(pi/2,4,'X')@M.Diagonal((1,1.5,1,1))@o.matrix_basis
        O+=c
    O+=[boite('gor',-.50,.50,yp-.125,yp-.095,zt-.275,zt-.235,X.dore,.006)]
    return O,an
POUR=dict([('sol-belier',dict(f=belier_amon,base='belier',ech=.90,cadre=(780,640,390,390),gestes=GESTES['belier'],mat=mat_sol)),('sol-catapulte',dict(f=catapulte_sol,base='catapulte',cadre=(620,640,310,410),gestes=GESTES['catapulte'],mat=mat_sol))])
