# samourais_port.py : le port des Samouraïs : la halle aux barques aux murs blancs, le phare de bois à la grande lanterne, le portique rouge les pieds dans l'eau, les pontons.
# Même emprise, même ligne de quai et mêmes pontons que port.py (l'eau est vers -Y) ; les bois et les coques peuvent servir aux navires du peuple.
from coques_nor import *
from coques_nor import _bloc,_ruban
import samourais_bat as SB
from samourais_bat2 import *
import navires as NV
def matieres_nav_s():
    """le cèdre, la laque, l'or et la toile du peuple prennent la place des bois et des ors du Sud"""
    if getattr(X,'sam_nav',False): return X
    matieres_samb(); NV.X=X; X.sam_nav=True; B2.acier()
    X.brai=m_vieux('brais',(.060,.046,.038),.28,.45,0,.10,8); X.clin=m_vieux('clins',(.215,.128,.066),.26,.45,0,.10,8); X.bord=X.laquen; X.pontb=m_vieux('ponts',(.330,.212,.122),.26,.45,0,.12,8); X.boisc2=X.pontb
    X.peint=X.drap; X.peintb=X.laquer; X.dore=X.or_s; X.blanc=X.papier; X.poutre=X.boiss; X.cordage=X.corde=X.chanvre; X.filet=m_uni('filets',(.190,.150,.085),.95,0,.45,18); X.liege=X.boisb; X.argent=X.ferclair; X.laiton=X.or_s; X.nuit=m_uni('nuits',(.018,.018,.018),.7)
    X.oeil=X.papierl; X.lampe=X.papierl; X.voile=NV.m_toile('voiles',(.70,.62,.46),.55); X.voileb=NV.m_toile('voilebs',(.012,.055,.245),.42); X.voiler=X.voile; X.mousse_eau=m_uni('mousse_eaus',(.050,.085,.030),.9,0,.5,14)
    for m in(X.brai,X.clin,X.pontb,X.filet,X.nuit): veille(m)
    X.equipe=(X.drap,X.voileb); return X
def pieu_s(x,y,h,r=.115,coiffe=False):
    """un pieu battu dans la vase, cerclé ; coiffe : son chapeau de bronze doré, sa tour de corde"""
    d=(U(-.02,.02),U(-.02,.02)); O=troncs_('pilot',[((x+d[0],y+d[1],-.02),(x,y,h),r*1.05,r*.98)],X.boiss,X.boisb,12,.03)+[rond('algue',(x+d[0],y+d[1],-.01),[(r*1.14,0),(r*1.13,.10),(r*1.05,.19)],X.mousse_eau,12)]
    return O+([rond('coiffe_b',(x,y,h-.02),[(r*1.10,0),(r*1.12,.09),(r*.80,.13),(r*.62,.16),(r*.92,.23),(r*.80,.32),(.001,.40)],X.or_s,16)]+liens((x,y,h-.20),r*1.02,3,e=.018) if coiffe else [])
def jetee_s(x0,x1,y0,y1,z,g=0,cote_=0):
    """un ponton de cèdre sur pilotis, ses pieux coiffés de bronze ; une rambarde laquée du côté `cote_`"""
    q=np.random.default_rng(5300+g); pas=.225; n=max(2,round((y0-y1)/pas)); p=(y0-y1)/n
    O=madriers('pla',[((x0-float(q.uniform(.02,.08)),y1+(i+.5)*p,z+float(q.uniform(-.006,.006))),(x1+float(q.uniform(.02,.08)),y1+(i+.5)*p,z+float(q.uniform(-.006,.006))),p-.014,.055) for i in range(n)],X.pontb,.010,.006)+troncs_('lon',[((x,y1-.05,z-.11),(x,y0,z-.11),.075,.075) for x in(x0+.14,x1-.14)],X.boisf)
    m=max(2,round((y0-y1)/1.10)); T={-1:[],1:[]}
    for i in range(m+1):
        y=y1+.10+(y0-y1-.22)*i/m
        for s,x in((-1,x0-.07),(1,x1+.07)): haut=cote_==s or i%2==0; h=z+(.46 if haut else .06); O+=pieu_s(x,y,h,.105,haut); haut and T[s].append((x,y,z))
    for s in(-1,1):
        if cote_==s and T[s]: a,b=T[s][0],T[s][-1]; O+=madriers('lisse',[((a[0],a[1],z+zz),(b[0],b[1],z+zz),.055,.065) for zz in(.18,.36)],X.laquer,.010)
    return O
def quai_s(x0,x1,y0,y1,h):
    """le quai : grosses pierres ajustées un peu en pente, dalles irrégulières, l'arête taillée"""
    O=socle_pente(x0+.06,x1-.06,y0+.06,y1-.06,h-.05,.14,.46,dessus=False,creux_=1.2)+[boite('coeur',x0+.12,x1-.12,y0+.12,y1-.12,0,h-.065,X.joint,0)]+ici(pave_s(lambda x,y:1 if x0+.20<x<x1-.20 and y0+.26<y<y1-.20 else 0,x0,x1,y0,y1,.46),(0,0,h-.075))
    for a,b,k in(((x0,y0),(x1,y0),0),((x1,y0),(x1,y1),G),((x1,y1),(x0,y1),0),((x0,y1),(x0,y0),G)):
        L_=math.hypot(b[0]-a[0],b[1]-a[1]); n=round(L_/.60); O+=blocs('arete',[((a[0]+(b[0]-a[0])*(i+.5)/n,a[1]+(b[1]-a[1])*(i+.5)/n,h-.005),(L_/n/2-.008,.15,.065),k+U(-.015,.015)) for i in range(n)],X.taillee,.40,.05)
    return O
def sampan(L_=2.6,B=.86,H=.32,av=.30,ar=.30,n=6,taud=True,charge=()):
    """la barque de rivière : coque de cèdre à l'étrave noire ferrée d'or, un taud de jonc tressé, la godille, une lanterne à la proue"""
    c=CoqueN(L_,B,H,.18,av,ar,2.6,2.8,3.2,5); O=coque_nor(c,n,[X.clin,X.clin,X.laquen],.012,26,7)+fond_n(c,-.02)+NV.pont(c,.03,.16,.86,.075,.05)+NV.pont(c,.84,.97,.86,.075,.05)
    for sg,h in((1,.22),(-1,.14)):
        b=c.p(.998 if sg>0 else .002,1); P=courbe([V((0,c.y(.5+sg*t),c.zk(.5+sg*t)-.010)) for t in(.30,.38,.44,.475)]+[V((0,b.y-sg*.03,b.z*.98)),V((0,b.y-sg*.06,b.z+h*.55)),V((0,b.y-sg*.10,b.z+h))],5); O+=membrure(P,lambda s:.055*(1-.2*s),lambda s:.11*(.55+.45*min(1,s*3))*(1-.25*s),X.laquen)
        if sg>0: O+=[tube('croc',[(0,b.y-.02,b.z+h-.04),(0,b.y-.16,b.z+h+.10),(0,b.y-.30,b.z+h+.04)],.016,X.or_s,res=2)]+lanterne_c((0,b.y-.30,b.z+h+.05),.62,.03,3)
    for t in(.30,.70): w=c.large(t,H*.75)-.02; O+=madriers('banc',[((-w,c.y(t),H*.75),(w,c.y(t),H*.75),.13,.035)],X.pontb,.008)
    if taud:
        y0,y1=c.y(.40),c.y(.64); y0,y1=min(y0,y1),max(y0,y1); w=c.large(.52,H)-.01; m=9; vs=[];fs=[]; zb=H*.88; hh=.42
        for j in range(3):
            for i in range(m+1): a=pi*i/m; vs.append((w*cos(a),y0+(y1-y0)*j/2,zb+hh*sin(a)**.8))
        fs=[(j*(m+1)+i,j*(m+1)+i+1,(j+1)*(m+1)+i+1,(j+1)*(m+1)+i) for j in range(2) for i in range(m)]; o=objet('taud',vs,fs,X.chaume,True); e=o.modifiers.new('e','SOLIDIFY'); e.thickness=.035; O.append(o); O+=[tube('cerce',[(w*1.03*cos(pi*i/m),y,zb+(hh+.02)*sin(pi*i/m)**.8) for i in range(m+1)],.018,X.bambou,res=2) for y in(y0+.02,(y0+y1)/2,y1-.02)]+[tube('cerce',[(w*1.03*cos(a),y0-.02,zb+(hh+.02)*sin(a)**.8),(w*1.03*cos(a),y1+.02,zb+(hh+.02)*sin(a)**.8)],.012,X.bambou,res=1) for a in np.linspace(.35,pi-.35,5)]
    q=c.p(.03,1); O+=[tube('godille',[(.10,q.y+.75,q.z+.42),(.05,q.y+.05,q.z+.13),(.0,q.y-.50,.02)] if q.y<0 else [(.10,q.y-.75,q.z+.42),(.05,q.y-.05,q.z+.13),(.0,q.y+.50,.02)],.024,X.boisb,res=2)]
    return c,O+list(charge)
def phare_s(p):
    """le phare : un pied de grosses pierres, un étage de bois blanc, la galerie rouge et la chambre de papier où brûle la lampe, sous un toit en pointe"""
    hp,z1,z2=1.25,2.62,3.86; O=socle_pente(-.86,.86,-.86,.86,hp,.22,.34); w=.70; e=.12
    for k in range(4): O+=ici(pans_bois(2*w-e,z1-hp-.05,2,plein=X.chaux,traverses=(.03,.45,.97))+(ici(barreaux(.46,.42),(0,-.03,(z1-hp)*.52)) if k else ici(porte_s(.52,1.02),(0,-.02,.0))),(w*sin(k*G),-w*cos(k*G),hp),k*G)
    O+=madriers('poteau',[((x*w,y*w,hp),(x*w,y*w,z1),e,e) for x in(-1,1) for y in(-1,1)]+[((-w-.08,s*w,z1-.04),(w+.08,s*w,z1-.04),e,.13) for s in(-1,1)]+[((s*w,-w-.08,z1-.04),(s*w,w+.08,z1-.04),e,.13) for s in(-1,1)],X.boiss,.012)+[boite('dedans',-w+.06,w-.06,-w+.06,w-.06,hp,z1,X.boisf,0)]
    st=style(pas=.16,rang=.25,larg=.14,haut_=.10,chevp=.22); q=.56; d=w+.40; O+=toit_s(-d,d,-d,d,z1+.02,.40,'etage',(-q,q,-q,q),rel=.16,st=st,volutes=.55)
    g=.86; zg=z1+.42; O+=plancher_s(-g,g,-g,g,zg+.06,.07,.20)+madriers('ceinture',[((-g-.03,s*g,zg+.02),(g+.03,s*g,zg+.02),.08,.11) for s in(-1,1)]+[((s*g,-g,zg+.02),(s*g,g,zg+.02),.08,.11) for s in(-1,1)],X.laquer,.012)+garde_corps([(-g+.04,-g+.04,zg+.06),(g-.04,-g+.04,zg+.06),(g-.04,g-.04,zg+.06),(-g+.04,g-.04,zg+.06)],.30,X.laquer,True,.45,boules_=X.or_s)
    c=.52; za,zb=zg+.08,zg+1.02; O+=[boite('lampe',-c+.05,c-.05,-c+.05,c-.05,za,zb,X.papierl,0)]+madriers('cage_p',[((x*c,y*c,za),(x*c,y*c,zb),.10,.10) for x in(-1,1) for y in(-1,1)]+[((-c-.05,s*c,z),(c+.05,s*c,z),.09,.09) for s in(-1,1) for z in(za+.04,zb-.03)]+[((s*c,-c-.05,z),(s*c,c+.05,z),.09,.09) for s in(-1,1) for z in(za+.04,zb-.03)],X.boiss,.010)
    for k in range(4): O+=ici([amas('croisee',[((x,-c+.03,(za+zb)/2),(.013,.016,(zb-za)/2),0) for x in(-.25,0,.25)]+[((0,-c+.03,za+(zb-za)*t),(c-.05,.016,.013),0) for t in(.33,.66)],X.laquen,.0)],(0,0,0),k*G)+feu_lueur((.95*sin(k*G),-.95*cos(k*G),za+.5),7,.12,(1.,.62,.26))
    d2=c+.46; return ici(O+toit_s(-d2,d2,-d2,d2,zb+.02,.84,'pyramide',rel=.22,f=CREUX2,st=st,volutes=.62,boule=.72),p)
def sechoir_s(p,a=0.,l=1.7,h=1.30):
    """le séchoir de bambou : le filet d'un côté, les poissons ouverts qui sèchent de l'autre"""
    O=troncs_('perche',[((s*l/2,k*.24,0),(s*l/2,-k*.05,h+.12),.034,.030) for s in(-1,1) for k in(-1,1)]+[((-l/2-.20,0,h),(l/2+.20,0,h),.034,.030),((-l/2-.12,-.10,h*.60),(l/2+.12,-.10,h*.60),.026,.024)],X.bambou,X.bambouv,9)+[o for s in(-1,1) for o in liens((s*l/2,0,h-.02),.06,3,e=.015)]
    f=lambda u,v:V((-l*.02+l*.46*u,.05*sin(u*9)*v+.05,h-.02-h*.72*v-.10*sin(pi*u*2)*v*.5)); n,m=12,10; O+=[tube('fi',[f(i/n,j/m),f((i+1)/n,(j+1)/m)] if (i+j)%2 else [f((i+1)/n,j/m),f(i/n,(j+1)/m)],.010,X.filet,res=1) for i in range(n) for j in range(m)]+boules([(tuple(f(i/6,1.)),.035) for i in range(7)],X.boisb)
    for z,k in((h,5),(h*.60,5)):
        for i in range(k): x=-l*.45+i*l*.095; y=0 if z==h else -.10; O+=[amas('pois',[((x,y,z-.20),(.050,.012,.125),0),((x,y,z-.055),(.024,.010,.030),0)],X.ferclair,.02),tube('fil',[(x,y,z-.06),(x,y,z+.02)],.007,X.chanvre,res=1)]
    return ici(O,p,a)
def port_s(vent=0.):
    toile_(); sables(); graine(1777); random.seed(1777); H=.52; O=[]; B_=[]
    r=autour(4.75,5.0,.36,5); O+=terre_battue(lambda a:min(r(a),.55/max(.001,-sin(a))) if sin(a)<0 else r(a),.80,X.mousse)
    O+=quai_s(-3.75,3.75,-1.55,3.45,H)+jetee_s(-2.95,-1.75,-1.62,-4.75,H-.06,1,-1)+jetee_s(1.75,2.95,-1.62,-4.75,H-.06,2,1)+jetee_s(-1.75,1.75,-1.62,-2.35,H-.06,3)
    # la halle aux barques : le pignon ondulé regarde l'eau, l'intérieur est éclairé ; les murs blancs, la charpente
    m,w,y0,y1=-1.20,1.86,.80,3.02; zp,zt=H+.12,H+2.62; x0,x1=m-w,m+w
    O+=solin(x0-.12,x1+.12,y0-.10,y1+.10,H+.16,.04)+salle_s(x0,x1,y0,y1,zp,zt,'o','bf','bpb','bf',e=.15,plein=False)+[boite('ombre',x0+.14,x1-.14,y1-.16,y1-.10,zp,zt,X.lueur_,0),boite('solh',x0,x1,y0,y1,zp-.06,zp+.03,X.boisb,0)]
    O+=[o for s in(-1,1) for o in ici(pans_bois(.50,zt-zp-.1,1,plein=X.chaux,traverses=(.02,.36,.98)),(m+s*(w-.33),y0,zp))]+madriers('poteau',[((m+s*(w-.62),y0,zp),(m+s*(w-.62),y0,zt),.17,.17) for s in(-1,1)]+[((x0-.1,y0-.05,zt-.34),(x1+.1,y0-.05,zt-.34),.15,.22)],X.boiss,.012)+feu_lueur((m,y0+.9,H+1.7),26,.16,(1.,.62,.26))
    O+=faite_y(x0-.50,x1+.50,y0-.62,y1+.46,zt-.02,1.62,'irimoya',dx=.95,tg=.42,rel=.22,st=style(pas=.205,rang=.31),volutes=.85,pignon=lambda l,h:medaillon((0,-.02,h*.34),.24)+ici(fentes(l*.24,h*.18),(0,-.01,h*.08)))
    O+=ici(rideau(2*(w-.72),.62,5),(m,y0-.08,zt-.46))+[o for s in(-1,1) for o in lanterne_c((m+s*(w-.18),y0-.40,zt-.12),1.15,.08,6)]+[o for s in(-1,1) for o in ici(oriflamme(.44,1.35,.09,True,3+s,3),(m+s*(w-.33),y0-.10,zt-.55))]
    O+=ici(oriflamme(.52,1.35,.09,True,8,3),(x1+.10,y0+.72,zt-.40),G)+au_dos(91,lambda:[o for s in(-1,1) for o in ici(oriflamme(.52,1.35,.09,True,9+s,3),(m+s*1.22,y1+.10,zt-.40),pi)]+ici(oriflamme(.52,1.35,.09,True,12,3),(x0-.10,y0+.72,zt-.40),-G)+lanterne_c((m,y1+.36,zt-.14),1.05,.08,5))
    # une barque sur son ber, à moitié sortie de la halle
    c,D=sampan(2.62,.84,.32,.34,.30,6,False); B_+=ici(D,(m,.10,H+.34),0,1.36); O+=troncs_('rouleau',[((m-.78,y,H+.10),(m+.78,y,H+.10),.085,.085) for y in(-1.05,-.45,.15,.75,1.35)],X.boisb,X.bout,10)+madriers('ber',[((m+s*.52,y,H+.06),(m+s*.34,y,H+.46),.10,.10) for s in(-1,1) for y in(-.55,.75)],X.boiss,.014)
    # le phare, la vie du quai
    O+=phare_s((2.55,2.12,H))+sechoir_s((3.22,-.10,H),G-.08,1.70,1.28)+pile_tonnelets((1.25,1.55,H),.1)+tawara((1.30,.62,H),5,G+.06,.18,.50)
    O+=ici([rond('hotte',(0,0,0),[(.20,0),(.27,.10),(.31,.30),(.33,.34),(.29,.34),(.24,.26),(.001,.24)],X.chaume,18)]+[amas('pois',[((U(-.16,.16),U(-.16,.16),.30+U(0,.05)),(.10,.030,.022),U(0,3)) for _ in range(12)],X.ferclair,.012)],(2.35,-1.05,H))+ici([rond('hotte',(0,0,0),[(.18,0),(.24,.09),(.28,.27),(.30,.31),(.26,.31),(.21,.23),(.001,.21)],X.chaume,18)]+[amas('pois',[((U(-.14,.14),U(-.14,.14),.27+U(0,.05)),(.10,.030,.022),U(0,3)) for _ in range(10)],X.ferclair,.012)],(1.72,-1.10,H))+baquet((-3.35,-.65,H),.22,.32)+tonnelet((-3.38,.0,H),.21,.42)+tonnelet((-3.36,.48,H),.20,.40)
    O+=ici(NV.rouleau((0,0,0),.11,5),(-2.20,-2.05,H-.02),0,1.7)+ici(NV.rouleau((0,0,0),.11,5),(1.30,-1.98,H-.02),0,1.6)+ici(NV.tas_filet((0,0,0),.5),(-2.35,-3.30,H-.03),0,1.35)+ici(NV.ancre_((0,0,0),0,1),(.55,-.95,H+.02),.5,1.75)+tonnelet((2.30,-2.95,H-.03),.20,.40)+tonnelet((2.52,-3.35,H-.03),.20,.40)
    for s in(-1,1): O+=nobori((s*2.95,-4.62,H-.06),2.75,.54,1.75,0,s,97+s,False)+lanterne_m((s*1.62,-2.27,H-.04),1.05,.95,7)
    # le grand portique, les pieds dans l'eau
    O+=ici(torii(2.55,2.95),(0,-4.30,-.12))
    c,D=sampan(2.05,.76,.28,.26,.24,5,True); B_+=ici(D,(.12,-3.38,0),.22,1.36); O+=[tube('am',[(-.20,-2.33,H+.02),(-.05,-2.42,.38),(.0,-2.44,.46)],.020,X.chanvre,res=2)]
    O+=lanterne_p((3.30,-1.18,H),.80)+cerisier((-4.05,1.35,0),2.9,31,.80)+au_dos(92,lambda:cerisier((3.05,4.15,0),2.6,32,.78,nb=36)+ici(sampan(1.75,.72,.26,.20,.18,5,False)[1],(.55,4.22,.12),G-.10,1.35)+madriers('chantierb',[((.05,4.0,.06),(.05,4.5,.06),.14,.14),((1.05,3.95,.06),(1.05,4.45,.06),.14,.14)],X.boiss,.014)+lanterne_p((-.90,4.05,0),.90)+rochers_s([(-1.65,4.35,.34),(-3.2,4.05,.42),(1.95,4.55,.28)],93)+buisson_s((-2.35,4.20,0),.44)+buisson_s((-.25,4.45,0),.36,X.feuil2)+fougere((2.35,4.35,0),.42)+pin((-3.85,3.55,0),2.3,33))
    O+=rochers_s([(-4.35,.45,.34),(-4.40,2.35,.40),(4.4,1.4,.36),(4.3,3.1,.42),(-4.15,-1.10,.28),(4.2,-1.05,.32),(-3.98,-1.9,.20),(3.98,-1.85,.22)],61)+buisson_s((4.35,2.25,0),.42)+buisson_s((-4.40,1.75,0),.36,X.feuil2)+fougere((4.30,.35,0),.44)+fougere((-4.35,-.35,0),.40)+petales([(-3.4,.9,.7),(-3.9,2.0,.5)])
    return O+B_+verdure(bord(4.75,4.55,80,.88,1.08,lambda x,y:y<-.1,5),.09,.21)
def pile_tonnelets(p,a=0.,r=.21,h=.42):
    """les tonnelets de saké offerts, rangés en pyramide"""
    return ici([o for z,n in((0,3),(1,2),(2,1)) for i in range(n) for o in tonnelet(((i-(n-1)/2)*r*2.06,0,z*h),r,h)]+[o for i in range(2) for o in tonnelet(((i-.5)*r*2.06,-r*2.0,0),r,h)],p,a)
def _port_s(phi,x,y):
    a=phi*pi/180; t=M.Rotation(-TOUR,4,'Z')@V((x,y,0)); return lambda:(matieres_nav_s(),ici(port_s(.1-a),tuple(t),a-TOUR))[1]
SB.PLANS_SAM|={k:(_port_s(*q),17.4,15.6,8.7,9.0) for k,q in {'port':(10,0,.2),'port-sud-est':(50,-.67,1.04),'port-est':(80,-.75,0),'port-nord-est':(130,-.67,-1.04),'port-nord':(170,0,-.2),'port-nord-ouest':(-130,.67,-1.04),'port-ouest':(-80,.75,0),'port-sud-ouest':(-50,.67,1.04)}.items()}
