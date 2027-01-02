# samourais_remparts.py : les murs, portails et tours des Samouraïs : pied de grosses pierres ajustées, mur blanc percé de meurtrières rondes, carrées et triangulaires,
# chaperon de tuiles sombres au filet d'or, bannières à la fleur ; tourelles à toits relevés, portail de cèdre ferré sous sa galerie. remparts.py l'ajoute à ses
# PEUPLES : `samourais_remparts.ajoute(globals())`. Mêmes pièces, même repère (voir son en-tête).
import math; from math import sin,cos,pi,tau
def ajoute(g):
    globals().update({k:v for k,v in g.items() if not k.startswith('__') and k!='battant'})
    import samourais_bat2 as S2; globals().update({k:v for k,v in vars(S2).items() if not k.startswith('__') and (k not in g or getattr(v,'__module__','').startswith('samourais'))},S2=S2)
    g['PEUPLES'].update(samourai=dict(dossier='samourais/',matieres=S2.SB.matieres_samb,module=sam_module,joint=sam_joint,tourelle=sam_tourelle,tour_porte=sam_tour_porte,porte=sam_porte,vantail=sam_vantail,tour=sam_tour))
ZS=1.10                               # le haut du pied de pierre
ZE=2.66; DB=.60; MT=.56               # l'égout du chaperon, sa demi-largeur, sa montée
FB=.31                                # la demi-épaisseur du mur blanc
def st_mur(**k): return style(**dict(dict(pas=.205,rang=.26,larg=.15,haut_=.10,chevp=.246,ep=.06),**k))
# ======== le mur
def sam_pied(x0,x1,h=ZS): return socle_pente(x0,x1,-EP+.02,EP-.02,h,.20,.42,faces='fr',dessus=False,creux_=1.3)+[o for o in blocs('margelle',[((x0+(x1-x0)*(i+.5)/n,s*(EP-.10),h+.01),((x1-x0)/n/2-.006,.13,.05),0) for n in(max(1,round((x1-x0)/.60)),) for i in range(n) for s in(-1,1)],X.taillee,.32,.05)]
def sam_sama(x,z,g):
    """une meurtrière : carrée, ronde ou en triangle, son cadre de bois"""
    y=-FB-.012; r=.125; n={0:4,1:14,2:3}[g%3]; t0={0:pi/4,1:0,2:pi/2}[g%3]; r*={0:1.25,1:1.,2:1.35}[g%3]; P=[(x+r*cos(t0+tau*i/n),z+r*sin(t0+tau*i/n)) for i in range(n)]
    return [objet('fente',[(a,y,b) for a,b in P][::-1],[tuple(range(n))],X.noir,False),balaye('cadre_f',[(a,y-.012,b) for a,b in P],sec_(.045,.05),X.boisf,True,haut=(0,-1,0))]
def sam_blanc(x0,x1,z1=ZE+.10):
    """le mur blanc des deux faces, sa plinthe de planches sombres, sa lisse sous le chaperon"""
    O=[boite('chaux',x0,x1,-FB,FB,ZS-.02,z1,X.chaux,0)]
    return O+deux(lambda:madriers('plinthe',[((x0,-FB-.02,ZS+.17),(x1,-FB-.02,ZS+.17),.25,.05,(0,1,0))],X.boisf,.008,.002)+madriers('lisse',[((x0,-FB-.035,ZS+.31),(x1,-FB-.035,ZS+.31),.055,.075,(0,1,0)),((x0,-FB-.03,ZE-.02),(x1,-FB-.03,ZE-.02),.10,.08,(0,1,0))],X.boiss,.008,.002)) if x0+x1==0 else O+[o for s in(-1,1) for o in madriers('plinthe',[((x0,s*(FB+.02),ZS+.17),(x1,s*(FB+.02),ZS+.17),.25,.05,(0,1,0))],X.boisf,.008,.002)+madriers('lisse',[((x0,s*(FB+.035),ZS+.31),(x1,s*(FB+.035),ZS+.31),.055,.075,(0,1,0)),((x0,s*(FB+.03),ZE-.02),(x1,s*(FB+.03),ZE-.02),.10,.08,(0,1,0))],X.boiss,.008,.002)]
def sam_chaperon(x0,x1,pans=(-1,1),faite=True):
    """le chaperon : deux versants de tuiles, la rive et les disques d'or, le faîtage"""
    st=st_mur(); kw={k:st[k] for k in('mat','disque','rive','dessous','chev','bout','pas','rang','ep','chevp','long_')}; W=x1-x0; O=[]; P={-1:Pan((x0,-DB,0),(1,0,0),(0,1,0),W,DB,ZE,MT,0,0,DB,DB,0,CREUX,1.),1:Pan((x1,DB,0),(-1,0,0),(0,-1,0),W,DB,ZE,MT,0,0,DB,DB,0,CREUX,1.)}
    for s in pans: O+=couvre(P[s],**kw)
    return O+(arete([(x0,0,ZE+MT+.02),((x0+x1)/2,0,ZE+MT+.02),(x1,0,ZE+MT+.02)],.18,.15,X.tuile) if faite else [])
def sam_corps(x0,x1): return sam_pied(x0,x1)+sam_blanc(x0,x1)+sam_chaperon(x0,x1)
def sam_montant(x):
    """tous les pans : de chaque côté un poteau de cèdre ferré d'or sur son dé, et sa pierre dressée au pied ; sur le faîte, une tuile d'ornement"""
    O=deux(lambda:madriers('montant',[((0,-FB-.09,ZS-.02),(0,-FB-.09,ZE+.02),.17,.17)],X.boiss,.014)+blocs('de_m',[((0,-EP-.10,.30),(.20,.24,.30),0),((0,-EP-.04,.80),(.17,.19,.20),0),((0,-EP+.00,ZS+.02),(.19,.19,.06),0)],X.taillee,.26,.07)+[amas('ferr_m',[((0,-FB-.09,z),(.100,.100,.040),0) for z in(ZS+.34,ZE-.16)],X.or_s,.010)])
    return ici(O+blocs('orn',[((0,0,ZE+MT+.16),(.055,.13,.17),0)],X.tuile2,.4,.04)+[o for s in(-1,1) for o in ici(medaillon((0,-.062,0),.085),(0,0,ZE+MT+.19),s*G)],(x,0,0))
def sam_ban(x,l=.60,h=1.20,g=0): return ici(oriflamme(l,h,.09,True,g,3),(x,-FB-.05,ZE-.08))
def sam_fen(x,l=.52,h=.42,z=1.86): return ici(barreaux(l,h),(x,-FB-.02,z))
def sam_module(l,v,e):
    a,b=-l/2,l/2; g=int(v*3+l*7)
    if e==2:   # le pied qui monte, ses piquets ; pierres ou bois en réserve
        c=l*(.12 if v%2 else -.10); O=sam_pied(a,b,.46)+(blocs('assise',[((a+.21+.40*i,s*(EP-.16),.62),(.19,.15,.14),U(-.05,.05)) for i in range(int((c-a if v%2==0 else b-c-.0)/.40)) for s in(-1,1)] if v%2==0 else [((b-.21-.40*i,s*(EP-.16),.62),(.19,.15,.14),U(-.05,.05)) for i in range(int((b-c)/.40)) for s in(-1,1)],X.pierre,.42,.12))+troncs_('jalon',[((a+.12,s*(EP+.16),0),(a+.12,s*(EP+.16),1.30),.045,.040) for s in(-1,1)],X.bambou,X.bambouv,9,.02)
        return O+(pile_planches_b((.05,-1.24,0),.05,min(1.45,l*.55)) if v%2 else blocs('reserve',[((-.42+.40*(i%3)+.16*z,-1.12-.34*(i//3),.13+.25*z),(.18,.15,.125),U(-.12,.12)) for z,m in((0,5),(1,2)) for i in range(m)],X.pierre,.40,.12))
    if e==3:   # la charpente du mur, son clayonnage de bambou, les chevrons à nu, l'échafaud
        n=max(3,round(l/.62)); O=sam_pied(a,b)+[boite('torchis',a+.02,b-.02,-.06,.06,ZS,1.62,X.sable_s if hasattr(X,'sable_s') else X.chaux,.01)]
        X_=[a+.10+(l-.2)*i/(n-1) for i in range(n)]; O+=madriers('poteau',[((x,s*(FB-.06),ZS),(x,s*(FB-.06),ZE),.11,.11) for x in X_ for s in(-1,1)]+[((a,s*(FB-.05),ZE),(b,s*(FB-.05),ZE),.12,.12) for s in(-1,1)]+[((a,s*(FB-.05),z),(b,s*(FB-.05),z),.08,.08) for s in(-1,1) for z in(ZS+.06,1.86)]+[((a,0,ZE+MT-.02),(b,0,ZE+MT-.02),.11,.12)]+[((x,s*DB,ZE-.04),(x,-s*.03,ZE+MT+.04),.075,.075) for i in range(n*2-1) for x in(a+.10+(l-.2)*i/(2*n-2),) for s in(-1,1)],X.boisb,.012)
        m=round(l/.13); O+=troncs_('claie',[((a+.06+(l-.12)*i/m,s*(FB-.06),ZS+.05),(a+.06+(l-.12)*i/m,s*(FB-.06),ZE-.06),.014,.013) for i in range(m+1) for s in(-1,1)]+[((a,s*(FB-.04),z),(b,s*(FB-.04),z),.014,.014) for z in np.linspace(ZS+.25,ZE-.2,6) for s in(-1,1)],X.bambou,X.bambouv,6,.02)
        x0,x1=-l*.32,l*.32; O+=troncs_('ech_t',[((x,-EP-.86,0),(x+U(-.03,.03),-EP-.86,2.05+U(.25,.55)),.046,.040) for x in(x0,x1)]+[((x,-EP-.98,1.72),(x,-FB+.05,1.72),.038,.035) for x in(x0,x1)]+[((x0-.2,-EP-.86,z),(x1+.2,-EP-.86,z),.038,.034) for z in(1.66,2.12)],X.bambou,X.bambouv,9,.02)+madriers('plk',[((x0-.22+U(-.05,.05),-EP-.72+.19*i,1.78),(x1+.22+U(-.05,.05),-EP-.72+.19*i,1.78),.175,.04) for i in range(3)],X.boisb,.007)
        return O
    if e==1:   # la brèche : le blanc crevé jusqu'aux lattes, le chaperon tombé, les tuiles au pied
        c=l*(.05 if v%2 else -.04); w=l*.25; O=sam_pied(a,c-w*.6)+sam_pied(c-w*.6,c+w*.6,.62)+sam_pied(c+w*.6,b)+sam_blanc(a,c-w)+sam_blanc(c+w,b)+sam_chaperon(a,c-w*1.12)+sam_chaperon(c+w*1.12,b)+sam_montant(a)
        # la tranche du mur, déchirée
        for s,x0 in((-1,c-w),(1,c+w)):
            n=8; J_=[(x0-s*w*(.10+.62*(1-t)**1.3+.12*sin(t*17+v)),ZS-.3+(ZE+.02-ZS+.3)*t) for t in np.linspace(0,1,n)]; O+=ici(decoupe_('chaux_c',[(x0+s*.01,ZS-.3)]+J_+[(x0+s*.01,ZE+.05)] if s<0 else [(x0+s*.01,ZS-.3),(x0+s*.01,ZE+.05)]+J_[::-1],2*FB-.02,X.chaux,.012),(0,0,0))
            O+=troncs_('latte',[((x0-s*.10*i-s*.05,y,ZS-.2),(x0-s*.10*i-s*(.05+U(-.03,.05)),y,ZE-.15-.24*i-U(0,.2)),.016,.013) for i in range(5) for y in(-FB*.5,FB*.5)]+[((x0+s*.05,y,z),(x0-s*w*U(.45,.85),y+U(-.04,.04),z+U(-.05,.05)),.015,.012) for z in(1.45,1.75,2.05,2.35) for y in(-FB*.5,FB*.5)],X.bambou,X.bambouv,6,.02)
        O+=madriers('casse',[((c-w*1.25,0,ZE+MT-.04),(c-w*.45,.05,ZE+MT-.30),.11,.11),((c+w*1.25,-FB+.03,ZE),(c+w*.40,-FB-.08,ZE-.34),.11,.10),((c-w*.7,-1.20,.08),(c+w*.6,-.98,.14),.13,.13),((c-w*.1,-.62,.66),(c+w*.7,-1.38,.08),.12,.11),((c-w*.5,1.08,.08),(c+w*.7,1.18,.08),.13,.12)],X.boisf,.014)
        O+=sam_debris(c,w,-EP-.42,14)+sam_debris(c,w,EP+.42,9)
        return O+(sam_ban(a+(c-w-a)*.55,.46,1.05,g) if l>3.4 or v%2==0 else [])
    O=sam_corps(a,b)+sam_montant(a)
    if v==0: O+=deux(lambda:sam_ban(0,.66,1.26,g)+sam_sama(-.72,2.05,0)+sam_sama(.72,2.05,1))
    elif v==1: O+=deux(lambda:sam_sama(-.66,2.02,2)+sam_sama(0,2.02,1)+sam_sama(.66,2.02,0))
    elif v==2: O+=deux(lambda:sam_ban(-.44,.60,1.26,g)+sam_fen(.44))
    else: O+=deux(lambda:sam_sama(-.62,2.02,1)+sam_ban(.12,.66,1.26,g+1)+sam_sama(.80,2.02,2))
    if l>3.4: O+=deux(lambda:[o for s in(-1,1) for o in(sam_fen(s*l*.33,.46) if v%2==0 else sam_ban(s*l*.33,.54,1.2,g+2+s))])
    return O
def sam_debris(c,w,y,n):
    """les pierres du pied, les plaques d'enduit, les tuiles tombées"""
    return blocs('chute',[((c+U(-w,w),y+U(-.24,.24),U(.08,.13)),(U(.12,.20),U(.10,.16),U(.09,.14)),U(0,3)) for _ in range(n//2)],X.pierre,.40,.16)+blocs('platras',[((c+U(-w,w),y+U(-.28,.28),U(.04,.09)),(U(.10,.18),U(.07,.12),.04),U(0,3)) for _ in range(n//2)],X.chaux,.3,.14)+[o for _ in range(n//2) for o in ici([tube('tuile_t',[(-.13,0,0),(.13,0,0)],.055,X.tuile,res=3)],(c+U(-w*1.1,w*1.1),y+U(-.34,.34),.04),U(0,3))]
# ======== les nœuds
def toit_poly(n,R,z,H,rel=.14,st=None,vol=.5,trou=(),f=None,t0=0.):
    """un toit en pointe à n pans réguliers : tuiles, arêtiers, leur flamme d'or ; trou : les pans dont il ne reste que les chevrons"""
    st=st or st_mur(pas=.19); kw={k:st[k] for k in('mat','disque','rive','dessous','chev','bout','pas','rang','ep','chevp','long_')}; f=f or CREUX2; A=[V((R*cos(tau*(i+.5)/n-G+t0),R*sin(tau*(i+.5)/n-G+t0),0)) for i in range(n)]; O=[]
    for i in range(n):
        a,b=A[i-1],A[i]; W=(b-a).length; ex=(b-a)/W; ey=V((-ex.y,ex.x,0)); D=abs((a+ex*(W/2)).dot(ey)); k=W/2/D; P=Pan(tuple(a),tuple(ex),tuple(ey),W,D,z,H,k,k,D,D,rel,f,W*.5)
        if i in trou: O+=[balaye('chevron_c',[P.pt(x+(W/2-x)*t*.98,D*t)-Z*.05 for t in np.linspace(0,.96,7)],sec_(.07,.08),X.boisf) for x in(W*.2,W*.5,W*.8)]; continue
        O+=couvre(P,**kw)
    for i in range(n):
        if i in trou or (i+1)%n in trou: continue
        b=A[i]; j=(i+1)%n; c=A[j]; W=(c-b).length; ex=(c-b)/W; ey=V((-ex.y,ex.x,0)); D=abs((b+ex*(W/2)).dot(ey)); P=Pan(tuple(b),tuple(ex),tuple(ey),W,D,z,H,W/2/D,W/2/D,D,D,rel,f,W*.5); pts=[P.pt(P.xl(y),y) for y in np.linspace(-.02,D*.97,9)]; u=b.normalized(); O+=arete([p+Z*.03 for p in pts],st['larg']*.80,st['haut_']*.9,X.tuile)+(volute(pts[0]+u*.02+Z*.05,u,vol) if vol else [])
    return O+(blocs('socleb',[((0,0,z+H+.02),(.15,.15,.08),0)],X.tuile,.3,.03)+epi_or((0,0,z+H+.09),.55) if not trou else [])
def sam_brut(a,h,e):
    """un nœud en chantier : le pied de pierre, puis la charpente et son échafaud de bambou"""
    q=a-.10; hs=min(h-.1,.62 if e==2 else 1.30); O=socle_pente(-q,q,-q,q,hs,.14,.40,dessus=False)+[boite('rem',-q+.1,q-.1,-q+.1,q-.1,0,hs-.06,X.boue if hasattr(X,'boue') else X.joint,0)]+madriers('angle',[((x*(q-.12),y*(q-.12),hs-.1),(x*(q-.12),y*(q-.12),h+(.35 if e==2 else .15)),.16,.16) for x in(-1,1) for y in(-1,1)],X.boisb,.014)
    if e==3:
        r=q-.12; O+=quatre(lambda:madriers('lisse',[((-r,-r,z),(r,-r,z),.12,.12) for z in(h*.62,h)]+[((-r+.08,-r,hs+.05),(r-.08,-r,h*.62),.08,.07,(0,1,0))],X.boisb,.012)+troncs_('claie',[((-r+.12+(2*r-.24)*i/8,-r,hs),(-r+.12+(2*r-.24)*i/8,-r,h*.60),.014,.013) for i in range(9)],X.bambou,X.bambouv,6,.02))
        O+=troncs_('ech_t',[((x,-a-.46,0),(x,-a-.44,h+.5),.046,.040) for x in(-a-.16,a+.16)]+[((-a-.36,-a-.45,z),(a+.36,-a-.45,z),.038,.034) for z in(h*.58,h*.80)],X.bambou,X.bambouv,9,.02)+madriers('plk',[((-a-.28,-a-.32+.18*i,h*.58+.06),(a+.30,-a-.32+.18*i,h*.58+.06),.165,.04) for i in range(2)],X.boisb,.007)
    else: O+=blocs('reserve',[((-.45+.42*i,-a-.50,.13),(.18,.15,.125),U(-.15,.15)) for i in range(3)],X.pierre,.40,.12)
    return O
def sam_joint(e):
    """le coude : une petite tour blanche à huit pans sous son chapeau de tuiles"""
    if e>1: return sam_brut(.86,(1.05,2.45)[e-2],e)
    r=1.0; k=r*cos(pi/8); l=r*sin(pi/8); zt=HAUT+.02; O=[prisme('coeur',(0,0,0),r-.14,r-.14,ZS+.15,X.joint,8,0),prisme('chaux',(0,0,ZS+.02),r-.08,r-.08,zt-ZS,X.chaux,8,.01)]; q=(r-.08)*cos(pi/8)
    for i in range(8):
        F=mur_pierre((-l-.06,-k-.02),(l+.06,-k-.02),ZS+.08,.17,.44,.34,0,X.pierre)+blocs('margelle',[((0,-k-.0,ZS+.11),(l+.05,.13,.05),0)],X.taillee,.3,.05)+madriers('lisse',[((-l,-q-.02,zz),(l,-q-.02,zz),.09,.08,(0,1,0)) for zz in(ZS+.24,zt-.06)]+[((-l+.02,-q-.02,ZS+.1),(-l+.02,-q-.02,zt),.11,.11)],X.boiss,.010)
        F+=ici(oriflamme(.44,1.20,.09,True,i,3),(0,-q-.06,zt-.16)) if i%2==0 else [o for o in ici(sam_sama(0,2.15,1),(0,-(q-FB),0))]
        O+=ici(F,(0,0,0),i*tau/8)
    return O+toit_poly(8,1.50,zt+.02,1.05,.10,vol=.42,trou=(5,6) if e else ())+(sam_debris(0,.9,-1.45,12) if e else [])
def sam_etage(a,z0,z1,fen=True,ban=0.,g=0,sama=()):
    """un étage carré : l'enduit blanc, ses lisses et ses poteaux d'angle, une fenêtre à barreaux ou une bannière par face"""
    O=[boite('chaux',-a,a,-a,a,z0,z1,X.chaux,.02)]+madriers('poteau',[((x*a,y*a,z0),(x*a,y*a,z1),.13,.13) for x in(-1,1) for y in(-1,1)],X.boiss,.012)
    return O+quatre(lambda:madriers('lisse',[((-a,-a-.02,z),(a,-a-.02,z),.11,.09,(0,1,0)) for z in(z0+.07,z1-.07)],X.boiss,.010)+([o for s in((0,) if fen is True else (-1,1)) for o in ici(barreaux(.50,min(.46,(z1-z0)*.42)),(s*a*.62,-a-.02,z0+(z1-z0)*.44))] if fen else [])+(ici(oriflamme(ban*.56,ban,.09,True,g,3),(0,-a-.08,z1-.30)) if ban else [])+[o for x,z,k in sama for o in ici(sam_sama(x,z,k),(0,-(a-FB),0))])
def sam_tourelle(e):
    """la tour d'angle : haut pied de pierre, étage blanc, une bannière par face, le toit aux coins relevés"""
    if e>1: return sam_brut(N_,(1.05,2.9)[e-2],e)
    a=N_; hs=1.42; zt=3.86; O=socle_pente(-a+.02,a-.02,-a+.02,a-.02,hs,.18,.42,creux_=1.3)+sam_etage(a-.10,hs+.02,zt,False,1.45,3,((-.58,hs+.72,0),(.58,hs+.72,1)))
    d=a+.42; st=st_mur(pas=.195,rang=.28)
    if e: return O+toit_poly(4,d*2**.5,zt-.02,1.20,.24,st,.62,(1,))+[boite('grenier',-a+.25,a-.25,-a+.25,a-.25,zt-.1,zt+.35,X.boisf,0)]+sam_debris(0,1.1,-a-.55,14)
    return O+toit_s(-d,d,-d,d,zt-.02,1.20,'pyramide',rel=.26,f=CREUX2,st=st,volutes=.66,boule=.70)
def sam_tour_porte(e):
    """la tour du portail : deux étages blancs, deux toits, les poissons d'or au faîte"""
    a=1.02
    if e>1: return sam_brut(a,(1.1,3.2)[e-2],e)
    hs=1.62; z1=3.46; z2=5.02; b=.70; st=st_mur(pas=.195,rang=.28); d=a+.36; O=socle_pente(-a+.02,a-.02,-a+.02,a-.02,hs,.20,.42,creux_=1.3)+sam_etage(a-.10,hs+.02,z1,False,1.32,4,((-.60,hs+.72,2),(.60,hs+.72,2)))+toit_s(-d,d,-d,d,z1-.02,.48,'etage',(-b,b,-b,b),rel=.20,st=st,volutes=.60)+sam_etage(b,z1+.30,z2,True)
    d2=b+.44
    if e: return O+toit_poly(4,d2*2**.5,z2-.02,.95,.20,st,.55,(1,2))+[boite('grenier',-b+.2,b-.2,-b+.2,b-.2,z2-.1,z2+.25,X.boisf,0)]+sam_debris(0,1.1,-a-.55,14)
    return O+toit_s(-d2-.06,d2+.06,-d2,d2,z2-.02,.98,'irimoya',dx=.62,tg=.40,rel=.24,st=dict(st,hafuh=.11),volutes=.58,poissons=.62,pignon=lambda l,h:ici(fentes(l*.3,h*.34),(0,0,h*.12)))
# ======== le portail
def sam_vantail(l,h):
    """un battant de cèdre sombre : planches, traverses, clous et pentures d'or, la fleur"""
    n=max(4,int(l/.20)); O=madriers('vant',[(((i+.5)*l/n,0,.03),((i+.5)*l/n,0,h-.02),l/n-.010,.085,(0,1,0)) for i in range(n)],X.boisf,.008,.002)+madriers('cadre',[((l*.5-l*.49,s*.055,h*z),(l*.99,s*.055,h*z),.13,.05,(0,1,0)) for s in(-1,1) for z in(.05,.36,.95)]+[((x,s*.055,.03),(x,s*.055,h-.03),.10,.05,(0,1,0)) for s in(-1,1) for x in(.06,l-.05)],X.boiss,.008,.002)
    O+=[amas('penture',[((l*.24,s*.088,h*z),(l*.22,.012,.045),0) for s in(-1,1) for z in(.05,.36,.95)],X.or_dr,.008)]+boules([((l*x,s*.095,h*z),.034) for s in(-1,1) for x in(.62,.80,.95) for z in(.05,.36,.95)],X.or_s)
    return O+[o for s in(0,1) for o in ici(medaillon((0,-.075,h*.66),min(l*.30,.27)),(l*.52,0,0),s*pi)]
def battant(f,b,h,s,o,E_):
    """comme chez les Boréens : fermé près de la façade, sous le porche profond"""
    return ici(f(b/2-.005,h),(s*b/2,-E_*.52+o*E_*1.42,0),(pi if s>0 else 0)+(o*1.88 if s<0 else -o*1.88))
def sam_porte(l,o,e):
    """le portail : deux gros montants ferrés sur leurs piles de pierre, le linteau, la galerie blanche à barreaux, le toit et son pignon ondulé à la fleur d'or"""
    w=l-2*1.0; b=min(2.05,w-.42); h=2.72; E_=.60; j=(w-b)/2
    if e>1:
        O=[x for s in(-1,1) for x in ici(socle_pente(*sorted((s*(b/2+.02),s*w/2)),-E_*.8,E_*.8,(.62,1.35)[e-2],.10,.36,dessus=False),(0,0,0))]+madriers('montant',[((s*(b/2+.12),y,0),(s*(b/2+.12),y,(1.5,3.0)[e-2]),.22,.22) for s in(-1,1) for y in(-E_*.7,E_*.7)],X.boisb,.016)
        return O+(pile_planches_b((0,-1.35,0),.08,1.5) if e==2 else madriers('traverse',[((-b/2-.40,y,2.90),(b/2+.40,y,2.90),.22,.24) for y in(-E_*.7,E_*.7)]+[((s*(b/2+.12),-E_*.9,3.06),(s*(b/2+.12),E_*.9,3.06),.17,.17) for s in(-1,1)]+[((s*b*.25,y,3.02),(s*b*.25,y,3.75),.12,.12) for s in(-1,1) for y in(-E_*.7,E_*.7)]+[((-b/2-.3,y,3.78),(b/2+.3,y,3.78),.13,.14) for y in(-E_*.7,E_*.7)],X.boisb,.016))
    O=[]
    for s in(-1,1):   # les piles : la pierre, le blanc, le gros montant et sa ferrure
        x0,x1=sorted((s*(b/2+.03),s*w/2)); O+=socle_pente(x0,x1,-E_,E_,1.42,.10,.36,faces='fr'+('d' if s<0 else 'g'),dessus=False)+[boite('chaux',x0,x1,-E_+.10,E_-.10,1.40,h+.30,X.chaux,0)]
        for y in(-1,1): O+=madriers('montant',[((s*(b/2+.13),y*(E_+.02),.10),(s*(b/2+.13),y*(E_+.02),h+.16),.27,.27)],X.boiss,.020)+blocs('de_p',[((s*(b/2+.13),y*(E_+.02),.08),(.23,.23,.13),0)],X.taillee,.24,.05)+[amas('ferr_p',[((s*(b/2+.13),y*(E_+.02),z),(.150,.150,q),0) for z,q in((.34,.10),(h-.10,.07))],X.or_s,.012)]
    zg=h+.34; zt=zg+.92; O+=madriers('linteau',[((-w/2,y*(E_+.02),h+.16),(w/2,y*(E_+.02),h+.16),.30,.34) for y in(-1,1)]+[((-w/2,y*(E_+.16),zg+.03),(w/2,y*(E_+.16),zg+.03),.16,.13) for y in(-1,1)],X.boiss,.020)+[boite('nuit',-b/2,b/2,-E_+.1,E_-.1,h+.02,zg,X.boisf,0)]+[amas('ferr_p',[((s*b*.25,y*(E_+.18),h+.16),(.09,.015,.09),pi/4*0) for s in(-1,1) for y in(-1,1)],X.or_s,.01)]
    O+=[boite('chaux',-w/2,w/2,-E_-.04,E_+.04,zg,zt,X.chaux,.01)]+deux(lambda:madriers('lisse',[((-w/2,-E_-.07,zg+.13),(w/2,-E_-.07,zg+.13),.09,.09,(0,1,0)),((-w/2,-E_-.07,zt-.07),(w/2,-E_-.07,zt-.07),.11,.09,(0,1,0))]+[((x,-E_-.07,zg+.1),(x,-E_-.07,zt),.11,.09,(0,1,0)) for x in(-b*.34,b*.34)],X.boiss,.010)+[o_ for s in(-1,1) for o_ in ici(barreaux(min(.62,b*.30),.40),(s*(b*.34+min(.42,(w/2-b*.34)*.5)),-E_-.06,zg+.26))])
    # le toit, puis le pignon ondulé au-dessus du passage, dedans et dehors
    ey=E_+.50; st=st_mur(pas=.20,rang=.28); W=w; O+=toit_s(-w/2,w/2,-ey,ey,zt-.02,.92,'pignon',rel=.0,st=dict(st,hafu=X.boisf,hafub=X.boisf),volutes=0)
    q=min(b*.92,w-.3); O+=deux(lambda:ici(toit_s(-ey+.02,.16,-q/2,q/2,0,.70,'pignon',rel=.0,f=KARA,st=st_mur(chev=None,pas=.17,rang=.22,hafub=X.boisf,hafuh=.12),pignon=lambda a_,b_:[],R=.3,debp=.10),(0,-ey,zt+.02),-G)+medaillon((0,-ey-.22,zt+.34),.215)+volute((0,-ey-.12,zt+.98),(0,-1),.70))
    # les bannières des piles, la tenture au-dessus du passage, les lanternes
    O+=deux(lambda:([o_ for s in(-1,1) for o_ in ici(oriflamme(min(.52,j*.62),1.45,.09,True,430+s,3),(s*(b/2+.28+(j-.28)/2),-E_+.02,h+.02))] if j>.62 else [])+ici(rideau(b-.16,.38,4),(0,-E_-.12,h+.02))+[o_ for s in(-1,1) for o_ in lanterne_c((s*(b/2+.13),-E_-.34,h+.06),1.0,.06)])
    return O+[x for s in(-1,1) for x in battant(sam_vantail,b,h-.02,s,o,E_)]+blocs('seuil',[((-b/2+b*(i+.5)/6,y,.0),(b/12-.006,.275,.05),0) for i in range(6) for y in(-.56,0,.56)],X.dalle,.3,.06)
# ======== la tour de guet prise dans la ligne
def sam_tour():
    a=30/MONDE; b=30/VUE/MONDE; h=2.72; e=.16; O=socle_pente(-a+.10,a-.10,-b+.10,b-.10,h,.22,.50,dessus=False,creux_=1.3)+ici(pave_s(lambda x,y:1 if abs(x)<a-.36 and abs(y)<b-.36 else 0,-a,a,-b,b,.46),(0,0,h-.03))
    p=(a-.30,b-.30); C=[(-p[0],-p[1]),(p[0],-p[1]),(p[0],p[1]),(-p[0],p[1])]; O+=[o for i in range(4) for o in ici(muret_s(C[i],C[(i+1)%4],.10,.52,.13,fruit=.02),(0,0,h))]
    for q in(0,pi): O+=ici([o for s in(-1,1) for o in ici(oriflamme(.74,1.80,.09,True,440+s,3),(s*a*.56,-b-.06,h-.10))]+ici(fleur_or(.40,.05),(0,-b-.10,h-.95)),(0,0,0),q)
    O+=[o for s in(-1,1) for o in lanterne_p((s*1.52,-2.62,h),.80)]+taiko((1.35,2.45,h),pi-.5,.72)+ici(ratelier_l(1.1,4),(-1.25,2.55,h),pi+.15)
    return O+ici(S2.SB.tour_guet(False),(0,.05,.95),TOUR,.84)
