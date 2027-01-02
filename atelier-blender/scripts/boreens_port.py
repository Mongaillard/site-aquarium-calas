# boreens_port.py : le port des Boréens : hangar à drakkar ouvert sur l'eau, tour à feu, claies à morues, pontons de bois noir.
# Même emprise, même ligne de quai et mêmes pontons que port.py (l'eau est vers -Y) ; port.py appelle port_b quand le peuple est boréen.
from coques_nor import *
from boreens_bat import *
from boreens_bat2 import *
import navires as NV
def pieu_quai(x,y,h,r=.115,tete=True):
    """un pieu battu dans la vase : algues à la flottaison, corde, tête taillée"""
    d=(U(-.03,.03),U(-.03,.03)); return troncs_('pilot',[((x+d[0],y+d[1],-.02),(x,y,h),r*1.06,r)],X.brun,None,11,.05,.12 if tete else 0)+[rond('algue',(x+d[0],y+d[1],-.01),[(r*1.16,0),(r*1.15,.09),(r*1.06,.17)],X.mousse_eau,12)]
def jetee_b(x0,x1,y0,y1,z,pas=.235,g=0):
    """un ponton : planches noires en travers, longerons de rondins, pieux et colliers de corde, glaçons sous le tablier"""
    n=max(2,round((y0-y1)/pas)); p=(y0-y1)/n; O=madriers('pla',[((x0-U(.0,.09),y1+(i+.5)*p,z+U(-.006,.006)),(x1+U(.0,.09),y1+(i+.5)*p,z+U(-.006,.006)),p-.006,.060) for i in range(n)],X.planche if g%2 else X.brun,.008,.006)+troncs_('lon',[((x,y1-.05,z-.11),(x,y0,z-.11),.075,.075) for x in(x0+.14,x1-.14)],X.sombre_)
    m=max(2,round((y0-y1)/1.10))
    for i in range(m+1):
        y=y1+.10+(y0-y1-.22)*i/m
        for x in(x0-.07,x1+.07): h=z+(.50 if i%2==0 else .10); O+=pieu_quai(x,y,h)+(liens((x,y,z+.10),.125,4,e=.018) if i%2==0 else [])
    return O+glacons([((x0+(x1-x0)*U(.08,.92),y1-.012,z-.03),U(.10,.24)) for _ in range(5)])
def quai_b(x0,x1,y0,y1,h):
    """le quai : pierre sèche, chaîne de gros madriers vers l'eau, dallage gris"""
    O=[boite('coeur',x0+.10,x1-.10,y0+.10,y1-.10,0,h-.055,X.joint,.0)]
    for a,b in(((x0,y0),(x1,y0)),((x1,y0),(x1,y1)),((x1,y1),(x0,y1)),((x0,y1),(x0,y0))): O+=mur_pierre(a,b,h-.02,.24,.52,.26)
    O+=ici(dalles_(lambda x,y:x0+.24<x<x1-.24 and y0+.34<y<y1-.22,x0,x1,y0,y1,.58,.09,X.dalle),(0,0,h-.085))
    O+=madriers('chaine',[((x0-.05,y0+.06,h+.03),(x0+(x1-x0)*.34,y0+.06,h+.03),.27,.19),((x0+(x1-x0)*.345,y0+.06,h+.03),(x0+(x1-x0)*.69,y0+.06,h+.03),.27,.19),((x0+(x1-x0)*.695,y0+.06,h+.03),(x1+.05,y0+.06,h+.03),.27,.19)],X.brun,.03)
    return O+[o for x in np.linspace(x0+.12,x1-.12,8) if abs(abs(x)-2.35)>.75 for o in pieu_quai(x,y0-.13,h+.06,.10,False)]
def coque_b(L_=2.6,B=.82,H=.32,T=.15,av=.34,ar=.30,ecus=(),monstre=True,n=6,bancs=(.32,.5,.68),tete=.52):
    """une petite coque à clins, à l'échelle des bâtiments après agrandissement"""
    c=CoqueN(L_,B,H,T,av,ar,2.1,2.2,3.0,5); O=coque_nor(c,n,[X.brai,X.clin,X.bord],.013,26,7)+fond_n(c,-.02)+NV.pont(c,.03,.14,.86,.075,.05)
    if monstre: O+=etraves(c,.24,.30,.070,.15,tete,.11)[0]
    else:
        for sg in(1,-1):
            b=c.p(.998 if sg>0 else .002,1); P=courbe([V((0,c.y(.5+sg*t),c.zk(.5+sg*t)-.010)) for t in(.30,.38,.44,.475)]+[V((0,b.y-sg*.03,b.z*.98)),V((0,b.y-sg*.07,b.z+.14)),V((0,b.y-sg*.04,b.z+.24))],5); O+=membrure(P,lambda s:.050*(1-.35*s),lambda s:.10*(.55+.45*min(1,s*3))*(1-.35*s),X.bord)
    for t in bancs: w=c.large(t,H*.75)-.02; O+=madriers('banc',[((-w,c.y(t),H*.75),(w,c.y(t),H*.75),.13,.035)],X.pontb,.008)
    return c,O+(pavois_n(c,ecus,lambda t:c.zs(t)-.035,.115) if ecus else [])
def tour_feu(p):
    """la tour à feu : soubassement de pierre, quatre troncs inclinés, croix, plate-forme, vasque de fer où brûle le feu des marins"""
    O=[]; b,t=.86,.60; H=3.10; e=lambda z:b+(t-b)*z/H; Q=[]
    c=b+.12; O+=[x for p_,q in(((-c,-c),(c,-c)),((c,-c),(c,c)),((c,c),(-c,c)),((-c,c),(-c,-c))) for x in mur_pierre(p_,q,.62,.18,.38,.24,retrait=.05)]+[boite('coeur',-c+.1,c-.1,-c+.1,c-.1,0,.56,X.joint,0)]
    for k in range(4):
        y=lambda z,q=.05:-e(z)-q; B=[]; z=.60
        while z<1.62: d=float(hasard().uniform(.15,.20)); B.append(((-e(z)+.03,-e(z+d/2)+.03,z+d/2),(e(z)-.03,-e(z+d/2)+.03,z+d/2),.09,d-.010,(0,0,1))); z+=d
        F_=madriers('mur',B,X.sombre_,.02,.010)+troncs_('moise',[((-e(z)-.20,y(z,.08),z),(e(z)+.20,y(z,.08),z),.070,.062) for z in(1.70,2.62)],X.brun)+madriers('croix',[((s*(e(1.80)-.04),y(1.80,.0),1.80),(-s*(e(2.55)-.04),y(2.55,.0),2.55),.10,.07,(0,1,.1)) for s in(-1,1)],X.brun,.014)+madriers('console',[((s*.42,y(2.70,-.02),2.70),(s*.42,-.98,H-.04),.09,.09) for s in(-1,1)],X.brun,.012)
        F_+=[x for s in(-1,1) for x in liens((s*(e(1.70)+.02),y(1.70,.08),1.70),.085,3,(1,0,0),.015)]
        if k>1: F_+=bouclier_b((0,y(1.20,-.02),1.18),.30,0,-.08,k)
        O+=ici(F_,(0,0,0),k*G)
    O+=troncs_('angle',[((sx*(b+.02),sy*(b+.02),.55),(sx*(t+.02),sy*(t+.02),H+.02),.115,.10) for sx in(-1,1) for sy in(-1,1)],X.brun)
    q=.98; O+=madriers('solive',[((-q-.08,y,H+.0),(q+.08,y,H+.0),.12,.13) for y in(-q+.04,0,q-.04)],X.brun,.015)+madriers('plancher',[((-q+.20*i+.10-.02,-q-.04,H+.09),(-q+.20*i+.08,q+.04,H+.09),.19,.06) for i in range(10)],X.planche,.010)
    for k in range(4): O+=ici(madriers('potelet',[((-q+.03,-q+.03,H),(-q+.03,-q+.03,H+.72),.14,.14)],X.brun,.02)+madriers('garde',[((-q+.06,-q+.02,H+z),(q-.06,-q+.02,H+z),.10,.05,(0,0,1)) for z in(.30,.52)]+[((s*.34,-q+.02,H+.08),(s*.34,-q+.02,H+.60),.08,.07) for s in(-1,1)],X.boisc2,.012)+troncs_('pomme',[((-q+.03,-q+.03,H+.70),(-q+.03,-q+.03,H+.86),.075,.045)],X.brun),(0,0,0),k*G)
    O+=blocs('atre_',[((.26*cos(a),.26*sin(a),H+.20),(.13,.10,.10),a) for a in np.linspace(0,tau,8)[:-1]],X.moellon,.4,.14)+vasque((0,0,H+.12),1.05,34)
    O+=ici(banniere_b(.98,1.85,True,3),(0,-1.06,H-.02))+ici(banniere_b(.98,1.85,True,3),(1.06,0,H-.02),G)+echelle_b((-.98,-.20,0),(-.70,-.20,H+.10),.40)
    return ici(O,p)
def mat_charge(p,a=0,h=2.55,l=1.65):
    """le mât de charge : un tronc haubané, sa bigue, le palan, un filet de tonneaux"""
    q=V((l,0,h*.98)); O=troncs_('gm',[((0,0,0),(0,0,h),.115,.085)],X.brun)+troncs_('gf',[((.05,0,h*.44),tuple(q),.070,.050)],X.pieu)+liens((0,0,h-.10),.10,5,e=.02)+liens((.06,0,h*.46),.12,4,e=.02)+blocs('cale',[((.24*cos(t),.24*sin(t),.07),(.13,.11,.11),t) for t in np.linspace(.3,6.0,6)],X.moellon,.4,.16)
    O+=[tube('corde',[(0,0,h-.06),tuple(q)],.018,X.corde,res=1),tube('corde',[(0,0,h-.06),(-.80,.30,.04)],.018,X.corde,res=1),tube('corde',[(0,0,h-.06),(-.55,-.62,.04)],.018,X.corde,res=1),tube('corde',[tuple(q),(q.x,0,1.10)],.016,X.corde,res=1)]+troncs_('poulie',[((q.x,-.07,q.z-.16),(q.x,.07,q.z-.16),.085,.085)],X.boisc2)
    z=1.06; O+=[tube('corde',[(q.x,0,z+.02),(q.x+.19*cos(t),.19*sin(t),z-.30),(q.x+.21*cos(t),.21*sin(t),z-.62),(q.x,0,z-.72)],.013,X.corde,res=1) for t in np.linspace(0,tau,9)[:-1]]+tonneau_b((q.x,0,z-.69),.165,.42)
    return ici(O,p,a)
def port_b(vent):
    toile_(); graine(677); random.seed(677); H=.52; af=VENT-vent; O=[]; B_=[]
    r=autour(4.75,5.0,.36,5); O+=terre_battue(lambda a:min(r(a),.55/max(.001,-sin(a))) if sin(a)<0 else r(a),.84,X.gel)
    O+=quai_b(-3.75,3.75,-1.55,3.45,H)+jetee_b(-2.95,-1.75,-1.62,-4.75,H-.06)+jetee_b(1.75,2.95,-1.62,-4.75,H-.06,g=1)+jetee_b(-1.75,1.75,-1.62,-2.35,H-.06,g=1)
    # le hangar : le pignon ouvert regarde l'eau, l'étrave du drakkar en sort
    x0,x1,y0,y1=-3.20,.80,.55,3.18; m=(x0+x1)/2; zp,h=1.42,1.85; F_=salle_b(x0,x1,y0,y1,zp,h,'bardeau',(.27,.27),41,.34,.55,.42,1.31,X.planche,tete=1.02,trou=(m,1.14,1.92),rive=.36)
    F_+=[boite('nuit',x0+.12,x1-.12,y1-.30,y1-.24,0,zp+.5,X.creux,0),boite('sol_h',x0+.10,x1-.10,y0-.05,y1-.10,.0,.035,X.planche,0)]
    F_+=[o for s in(-1,1) for o in poteau_sculpte((m+s*1.22,y0-.10,0),2.02,.27,((0,-1,0),(s,0,0)),.36,.26,True,2,.42)]+planche_sculptee((m-1.42,y0-.12,2.08),(m+1.42,y0-.12,2.08),.30,.13,(0,-1,0),3,pas=.46,marge=.12)
    F_+=bouclier_b((m,y0-.07,2.62),.34,0,-.05)+[o for s in(-1,1) for o in ici(bande_b(.50,1.28),(m+s*1.66,y0-.12,1.62))]+[o for s in(-1,1) for o in lanterne_b((m+s*1.36,y0-.42,1.42),1.0)+[tube('corde',[(m+s*1.36,y0-.42,1.86),(m+s*1.36,y0-.12,2.0)],.012,X.corde,res=1)]]+feu_lueur((m,y0+1.0,1.55),16,.10)
    F_+=[o for y in(1.22,2.50) for o in flanc_g(bouclier_b((0,0,0),.27,0,-.05,1),x0-.16,y,1.02)]+flanc_g(ici(bande_b(1.35,.52,True,3)),x0-.14,(y0+y1)/2,1.36)+flanc(ici(banniere_b(.72,1.02)),x1+.16,1.86,1.42)
    F_+=dos(ici(porte_b(.86,1.36,.07,False))+ici(bouclier_b((0,-.10,2.06),.34,0,-.05,1))+ici(bande_b(.46,1.16),(-1.18,-.10,1.60))+ici(bande_b(.46,1.16),(1.18,-.10,1.60)),m,y1+.07)
    O+=ici(F_,(0,0,H))
    c,D=coque_b(2.62,.84,.32,.15,.34,.26,(.60,.67,.74,.81)); k=1.52; yb=.62; zb=H+.34; B_+=ici(D,(m,yb,zb),0,k)
    O+=troncs_('rouleau',[((m-.66,y,H+.075),(m+.66,y,H+.075),.070,.066) for y in(-1.22,-.70,-.18,.34,.86)],X.boisc2)+madriers('ber',[((m+s*.52,y,H+.03),(m+s*.30,y,H+.44),.10,.10) for s in(-1,1) for y in(-.02,1.30)]+[((m+s*.13,-1.40,H+.045),(m+s*.13,.75,H+.045),.10,.07) for s in(-1,1)],X.brun,.014)
    O+=tour_feu((2.55,2.15,H))
    # la vie du quai
    O+=mat_charge((1.42,-.42,H),-G+.38)+ici(sechoir_b((0,0,0),0,1.95,1.55,3),(3.18,-.12,H),G-.08,.92)+ici(treuil_b((0,0,0)),(1.62,.62,H),.15,.62)
    O+=tonneau_b((-3.35,-.28,H),.23,.60)+tonneau_b((-3.30,-.82,H),.21,.54)+tonneau_b((-2.86,-.50,H),.20,.50)
    P_=NV.panier; O+=ici(P_((0,0,0),.16,.15,12),(-2.62,-1.02,H),0,1.55)+ici(P_((0,0,0),.16,.15,12),(-2.98,-1.14,H),.7,1.35)+ici(P_((0,0,0),.16,.15,12),(2.35,-3.15,H-.03),0,1.35)+ici(P_((0,0,0),.16,.15,12),(.28,-1.14,H),1.,1.35)+sacs_b([(.62,-1.12,H,.34),(.86,-.86,H,.30)])
    O+=ici(NV.rouleau((0,0,0),.11,5),(-2.20,-1.98,H-.02),0,1.7)+ici(NV.rouleau((0,0,0),.11,5),(1.35,-1.92,H-.02),0,1.6)+ici(NV.tas_filet((0,0,0),.5),(-2.38,-3.05,H-.03),0,1.45)+ici(NV.ancre_((0,0,0),0,1),(2.72,-1.02,H+.02),.5,1.75)
    O+=ici(NV.panier((0,0,0),.17,.16,14),(2.36,-1.98,H-.03),.4,1.5)+tonneau_b((2.62,-2.42,H-.03),.18,.46)
    for s in(-1,1): O+=mat_b((s*3.02,-4.66,H-.05),2.55,1.50,.74,af,False)+ici(lanterne_b((0,0,0),1.05),(s*1.62,-2.27,H+.62))+troncs_('potence',[((s*1.62,-2.27,H-.4),(s*1.62,-2.27,H+.60),.065,.055)],X.brun)
    # la barque à l'amarre, une coque retournée à terre, les morues au vent, la pierre dressée
    c,D=coque_b(1.95,.74,.26,.12,.20,.18,(),False,5,(.34,.62)); B_+=ici(D+[tube('avi',[c.p(.30,1,s,-.07)+V((0,.20,.035)),c.p(.78,1,s,-.07)+V((0,0,.02))],.013,X.pontb,res=2) for s in(-1,1)],(.12,-3.52,0),.25,1.55)
    O+=[tube('am',[(-.20,-2.33,H+.02),(-.08,-2.42,.36),(-.02,-2.40,.46)],.020,X.corde,res=2)]
    O+=ici(sechoir_b((0,0,0),0,2.2,1.75,3),(-.55,4.25,0),.10,.95)+pierre_runique((-3.55,3.98,0),-2.2,1.75,.72)
    for x in(1.55,2.75): O+=ici(treteau_b((0,0,0),0,1.0,.42),(x,4.12,0),G-.06)
    c,D=coque_b(1.55,.66,.24,.11,.16,.15,(),False,5,()); B_+=ici(penche(D,(0,0,.78),'Y',pi),(2.15,4.14,0),G-.06,1.38)
    O+=rochers([(-4.35,.9,.36),(-4.45,2.6,.42),(4.4,1.4,.36),(4.3,3.1,.44),(.95,4.75,.30),(-4.15,-1.15,.30),(4.2,-1.05,.34),(-3.98,-1.9,.20),(3.98,-1.85,.22),(-2.4,4.75,.30)],61)+touffes([(-4.2,1.75),(4.35,2.25),(-1.95,4.6),(3.55,4.35),(-4.35,.05),(4.45,.35),(-4.0,3.5),(.45,4.85)],.40,22)
    nz_=neigeux(5.7,23); sol=lambda x,y:0 if y<-.42 else nz_(x,y); pas_=lambda x,y:.95 if (abs(x-m)<.95 and y<.6) else .42 if y>-1.5 else .55
    O+=neige_ciel(O,-5.2,5.2,-4.95,5.25,.44,.10,9,.055,sol,pas_)+verdure(bord(4.75,4.55,80,.88,1.08,lambda x,y:y<-.1,5),.09,.21); return O+B_
