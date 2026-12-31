# samourais_bat2.py : les autres bâtiments des Samouraïs : salle d'armes, pas de tir, écurie, atelier de siège, sanctuaire au portique rouge, moulin à eau, camps, rizière, chantiers.
# Même vocabulaire que samourais_bat.py (l'image de référence de l'auteur) ; un peu d'attirail (cibles, treuil, foin, sacs) vient de boreens_bat2.py
import samourais_bat as SB
from samourais_bat import *
import boreens_bat2 as B2
from boreens_bat2 import fleche_b,carquois_b,cible_b,foin_b,treuil_b,treteau_b,pile_troncs,pile_planches_b,sacs_b,toile_,rocher_mine,pioche_b,pepite_,hache_b,orge_b,echelle_b,copeaux
from morts_bat2 import wagon_b
from vivant import cheval
def sables():
    """les matières de plus : sable ratissé, paille de riz, boue et riz"""
    if hasattr(X,'sable_s'): return
    X.sable_s=m_uni('sable_sm',(.335,.270,.175),.95,0,.35,16); X.boue=m_uni('boue_s',(.105,.072,.046),.75,0,.55,9); X.rizv=clair(F('feuil_rizv',(.070,.120,.022),(.145,.225,.040),(.27,.36,.090)),.38); X.rizo=clair(F('brin_rizo',(.25,.165,.045),(.45,.32,.095),(.68,.53,.20)),.32); X.eau_r=m_nappe('eau_riz',(.040,.066,.056)); veille(X.eau_r)
    for m in(X.sable_s,X.boue,X.rizv,X.rizo): veille(m)
# ======== les salles
def travee(c,l,h):
    """une travée de mur, du sol à la sablière (milieu du bas en 0, contre y=0) : s papier, S papier éclairé, b enduit blanc, f fenêtre à barreaux, p planches, d porte, n rideau, o ouverte"""
    if c in 'sS': return shoji(l,h,lum=c=='S')
    if c=='b': return pans_bois(l,h,2,plein=X.chaux,traverses=(.02,.36,.98))
    if c=='f': return pans_bois(l,h,1,plein=X.chaux,traverses=(.02,.40,.98))+ici(barreaux(l*.56,h*.28),(0,-.03,h*.52))
    if c=='p': return bardage(-l/2,l/2,0,h,-.01,.18,X.boisf,.045)+madriers('traverse',[((-l/2,-.045,h*k),(l/2,-.045,h*k),.075,.06,(0,1,0)) for k in(.06,.52)],X.boiss,.010,.003)
    if c=='d': q=min(h,1.72); return porte_s(l,q)+ici(pans_bois(l,h-q,2,plein=X.chaux,traverses=(.05,.95)),(0,0,q))
    if c=='n': return [boite('nuit',-l/2,l/2,.28,.30,0,h,X.lueur_,0)]+ici(rideau(l,h*.42,3),(0,-.03,h-.06))
    return []
def solin(x0,x1,y0,y1,h,f=.08): return socle_pente(x0,x1,y0,y1,h,f,.36)
def salle_s(x0,x1,y0,y1,zp,zt,dev,dro,arr,gau,e=.14,mat=None,plein=True):
    """une salle de charpente : poteaux, sablières, un panneau par travée ; dev, dro, arr, gau : les travées de chaque face, de gauche à droite vues du dehors"""
    O=[]; m=mat or X.boiss; P=set()
    for a,b,T_,an,g in(((x0,y0),(x1,y0),dev,0,0),((x1,y0),(x1,y1),dro,G,0),((x1,y1),(x0,y1),arr,pi,1),((x0,y1),(x0,y0),gau,-G,1)):
        n=len(T_); l=math.hypot(b[0]-a[0],b[1]-a[1])/n; q=lambda t,a=a,b=b:(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t); f=lambda n=n,T_=T_,q=q,l=l,an=an:[o for i,c in enumerate(T_) for o in ici(travee(c,l-e,zt-zp-.08),(*q((i+.5)/n),zp),an)]; O+=au_dos(71+int(an*10),f) if g else f(); P|={tuple(round(v,3) for v in q(i/n)) for i in range(n+1)}
    O+=madriers('poteau',[((x,y,zp),(x,y,zt),e,e) for x,y in sorted(P)]+[((x0-.20,y,zt-.03),(x1+.20,y,zt-.03),e*1.05,e*1.2) for y in(y0,y1)]+[((x,y0-.20,zt-.05),(x,y1+.20,zt-.05),e*1.05,e*1.2) for x in(x0,x1)]+[((x0-.05,y,zp+.04),(x1+.05,y,zp+.04),e*1.05,.10) for y in(y0,y1)]+[((x,y0-.05,zp+.04),(x,y1+.05,zp+.04),e*1.05,.10) for x in(x0,x1)],m,.012)
    return O+([boite('dedans',x0+.32,x1-.32,y0+.32,y1-.10,zp,zt-.05,X.boisf,0)] if plein else [])
def faite_y(x0,x1,y0,y1,z,H,genre='irimoya',**k): return ici(toit_s(y0,y1,-x1,-x0,z,H,genre,**k),(0,0,0),G)   # un toit dont le faîte court le long de Y (le pignon vers nous)
def auvent_kara(l,p,h,st=None):
    """l'auvent au pignon ondulé, qui s'avance de p devant y=0 ; égout en z=0"""
    return ici(toit_s(-.30,p,-l/2,l/2,0,h,'pignon',rel=.0,f=KARA,st=st or style(chev=None,rang=.22,pas=.16,hafub=X.boisf,hafuh=.11),pignon=lambda a,b:[],R=.3,debp=.10),(0,0,0),-G)+medaillon((0,-p-.09,h*.42),h*.26)+volute((0,-p+.02,h+.20),(0,-1),.62)
# ======== les armes et l'attirail
def jinmaku(P,h=1.0,g=0):
    """la tenture de camp : l'étoffe du camp tendue de poteau en poteau, la fleur d'or sur chaque pan, des deux côtés"""
    O=[];B=[];K=[]; Q=[V((*q,0)) for q in P]
    for i,(a,b) in enumerate(zip(Q,Q[1:])):
        L_=(b-a).length; n=max(1,round(L_/1.25)); u=(b-a)/L_; an=math.atan2(u.y,u.x); l=L_/n
        for k in range(n):
            c=a.lerp(b,(k+.5)/n); O+=ici(oriflamme(l-.10,h*.80,0.,True,g+i*3+k,4,False,min(l*.24,h*.27),.5,.028),(c.x,c.y,h-.05),an)+ici(fleur_or(min(l*.24,h*.27),.022,None,None,-h*.40),(c.x-u.y*-.0+.045*-u.y,c.y+.045*u.x,h-.05),an+pi)
            O+=[o for t in(-.42,-.14,.14,.42) for o in ici([boite('attache',-.025,.025,-.10,-.02,-.05,.055,X.or_s,.008)],(c.x+u.x*t*l,c.y+u.y*t*l,h-.05),an)]
        B+=[(a.lerp(b,k/n),a.lerp(b,k/n)+Z*(h+.16),.050,.045) for k in range(n+1)]; w=V((u.y,-u.x,0))*.06; K+=[(a+w-u*.10+Z*(h-.02),b+w+u*.10+Z*(h-.02),.026,.026)]
    return O+troncs_('mats',B,X.laquen)+troncs_('mats',K,X.boiss)+boules([(tuple(q[1]+Z*.03),.065) for q in B],X.or_s)
def taiko(p,a=0.,s=1.):
    """le grand tambour de guerre sur son berceau noir (la peau vers -Y)"""
    O=[rond('fut_t',(0,0,-.42),[(.40,0),(.47,.10),(.52,.28),(.53,.42),(.52,.56),(.47,.74),(.40,.84)],X.laquer,30)]+[cyl('peau',(0,0,z),.385,.385,.03,X.papier,30) for z in(-.435,.405)]+[tube('cercle_t',[(.40*cos(tau*i/28),.40*sin(tau*i/28),z) for i in range(28)],.034,X.laquen,True,2) for z in(-.42,.42)]+boules([((.445*cos(tau*i/22),.445*sin(tau*i/22),z),.022) for i in range(22) for z in(-.35,.35)],X.or_s,1)
    O=ici(penche(O,(0,0,0),'X',G)+ici(fleur_or(.25,.016),(0,-.455,0))+ici(fleur_or(.25,.016),(0,.455,0),pi),(0,0,1.16))
    O+=madriers('berceau',[((k*.56,y,0),(-k*.10,y,.78),.11,.10) for k in(-1,1) for y in(-.27,.27)]+[((k*.40,-.40,.24),(k*.40,.40,.24),.10,.10) for k in(-1,1)]+[((-.56,y,.10),(.56,y,.10),.10,.09) for y in(-.27,.27)],X.laquen,.012)+ferrure([(k*.40,y,.24) for k in(-1,1) for y in(-.41,.41)],.050)
    return ici(O,p,a,s)
def armure(p,a=0.,s=1.,g=0):
    """une armure sur son chevalet : casque au croissant d'or, cuirasse à lames laquées, lacets du camp, jupe et épaulières"""
    O=madriers('chevalet',[((0,.02,0),(0,.02,1.30),.07,.07),((-.34,.02,1.08),(.34,.02,1.08),.06,.06),((-.26,0,.03),(.26,0,.03),.09,.07),((0,-.24,.03),(0,.26,.03),.09,.07)],X.boiss,.008); L_=X.laquer if g%2 else X.laquen
    for i in range(6): z=.60+i*.085; r=(.205,.200,.200,.210,.222,.225)[i]; O+=[rond('lame_a',(0,0,z),[(r-.02,0),(r+.012,.004),(r+.002,.078),(r-.03,.082)],L_,20)]+([tube('lacet_a',[(1.03*r*cos(tau*q/20),1.03*r*sin(tau*q/20),z+.004) for q in range(20)],.011,X.or_s if i in(0,5) else X.drap,True,1)])
    for i in range(6):   # la jupe : six pans de lames
        t=tau*i/6+pi/6; O+=ici([amas('lame_a',[((0,-.235-.030*k,.55-.095*k),(.105+.008*k,.016,.046),0) for k in range(4)],L_,.006),amas('lacet_a',[((x,-.252-.030*k,.55-.095*k),(.010,.008,.046),0) for k in range(4) for x in(-.06,.0,.06)],X.drap,0)],(0,0,0),t)
    for k in(-1,1): O+=ici(penche([amas('lame_a',[((0,0,-.05-.085*i),(.018,.145,.044),0) for i in range(5)],L_,.006),amas('lacet_a',[((k*.018,y,-.05-.085*i),(.010,.012,.044),0) for i in range(5) for y in(-.09,0,.09)],X.drap,0),boite('bord_a',-.024,.024,-.155,.155,-.01,.03,X.or_s,.008)],(0,0,0),'Y',-k*.20),(k*.30,0,1.10))
    O+=[rond('casque_a',(0,0,1.36),[(.165,0),(.172,.03),(.160,.10),(.115,.175),(.04,.205),(.001,.21)],X.laquen,22),boite('visiere',-.12,.12,-.235,-.13,1.355,1.385,X.or_s,.012)]+[rond('nuque_a',(0,.03,1.36-.055*(i+1)),[(.175+.032*i,.062),(.205+.032*i,.004),(.195+.032*i,-.004)],L_,22) for i in range(3)]+[rond('masque_a',(0,-.035,1.20),[(.04,0),(.11,.05),(.125,.12),(.10,.17)],X.laquer,14)]
    C=[(.30*cos(t),.30*sin(t)) for t in np.linspace(-.25,pi+.25,15)]+[(.205*cos(t),.06+.215*sin(t)) for t in np.linspace(pi+.10,-.10,13)]; O+=ici(decoupe_('croissant',[(x*.92,z*.92) for x,z in C],.022,X.or_s,.005),(0,-.175,1.60))+medaillon((0,-.17,1.45),.045)
    return ici(O,p,a,s)
def yari(h=2.3,nag=False):
    """une lance droite, ou la hallebarde à lame courbe : hampe laquée, viroles d'or"""
    O=troncs_('hampe',[((0,0,0),(0,0,h-.40),.026,.023)],X.laquer if nag else X.laquen,None,8,.01)+[cyl('virole',(0,0,z),.036,.034,.06,X.or_s,10) for z in(h-.45,h*.52,.02)]
    if not nag: return O+B2.lame_([(0,h-.40,.014),(.030,h-.32,.012),(.040,h-.16,.009),(.0,h+.04,.002),(-.040,h-.16,.009),(-.030,h-.32,.012)],0,B2.acier())
    return O+B2.lame_([(-.02,h-.42,.012),(.030,h-.40,.010),(.055,h-.20,.007),(.15,h+.06,.002),(.02,h-.06,.010),(-.025,h-.24,.012)],0,B2.acier())
def ratelier_l(l=1.7,n=6,h=1.25):
    """le râtelier aux lances, laqué de rouge, le long de X"""
    O=madriers('pied',[((k*l/2,0,0),(k*l/2,0,h+.10),.10,.10) for k in(-1,1)]+[((k*l/2,-.34,.05),(k*l/2,.34,.05),.11,.10) for k in(-1,1)]+[((-l/2-.12,-.02,z),(l/2+.12,-.02,z),.08,.08) for z in(h*.42,h)],X.laquer,.012)+ferrure([(k*(l/2+.14),-.02,z) for k in(-1,1) for z in(h*.42,h)]+[(k*l/2,0,h+.13) for k in(-1,1)],.055)
    for i in range(n): O+=ici(penche(yari(U(2.15,2.35),i%2==1),(0,0,0),'X',-.10),(-l/2+.14+(l-.28)*i/(n-1),-.22,.03))
    return O
def makiwara(p,a=0.,g=0):
    """le mannequin de paille des exercices : pieu, corps ficelé, chapeau de jonc, un bandeau du camp"""
    O=troncs_('pieu',[((0,0,0),(0,0,1.55),.060,.055),((-.48,0,1.14),(.48,0,1.17),.040,.036)],X.boiss)+[rond('paille',(0,0,.55),[(.12,0),(.20,.06),(.215,.30),(.225,.56),(.19,.72),(.09,.78)],X.chaume,18),rond('paille',(0,0,1.36),[(.07,0),(.125,.06),(.135,.16),(.08,.26)],X.chaume,14)]+B2.gerbe_((0,0,.55),[(.12,0),(.20,.06),(.215,.30),(.225,.56),(.19,.72)],260,.22,mat=X.chaume)+[x for z,r in((.70,.215),(1.05,.225),(1.32,.10)) for x in liens((0,0,z),r,3,e=.016)]
    O+=[rond('chapeau_j',(0,0,1.50),[(.36,0),(.37,.012),(.20,.13),(.04,.235),(.001,.24)],X.chaume,24)]+[tube('jonc',[(r*cos(tau*i/24),r*sin(tau*i/24),z) for i in range(24)],.010,X.chanvre,True,1) for r,z in((.365,1.508),(.235,1.615),(.12,1.69))]+[tube('bandeau',[(.138*cos(tau*i/16),.138*sin(tau*i/16),1.46) for i in range(16)],.022,X.drap,True,2)]
    return ici(O,p,a)
def yumi(h=2.0):
    """le grand arc dissymétrique, debout, la corde vers -X"""
    P=[(.03,0),(.085,.07),(.150,.20),(.175,.34),(.180,.46),(.155,.62),(.105,.80),(.045,.94),(.04,1.0)]; q=lambda t:(float(np.interp(t,[z for x,z in P],[x for x,z in P]))*h-.03*h,0,t*h)
    return [tube('arc_y',[q(t) for t in np.linspace(0,1,15)],lambda u:.014+.020*sin(pi*min(1,u*.9+.08)),X.laquen,res=3),tube('poignee',[q(.32),q(.42)],.040,X.drap,res=2),tube('corde',[q(.01),q(.99)],.009,X.lin,res=1)]+[tube('rotin',[q(t),q(t+.022)],.033,X.laquer if i%2 else X.or_s,res=2) for i,t in enumerate((.12,.20,.27,.50,.60,.70,.82))]
def porte_arcs(l=1.6,n=4,h=1.5):
    """les arcs debout dans leur portique laqué"""
    O=madriers('portique',[((k*l/2,0,0),(k*l/2,0,h),.09,.09) for k in(-1,1)]+[((-l/2-.16,0,h),(l/2+.16,0,h),.09,.10),((-l/2,-.03,.42),(l/2,-.03,.42),.07,.07)]+[((k*l/2,-.30,.05),(k*l/2,.30,.05),.11,.10) for k in(-1,1)],X.laquer,.012)+ferrure([(k*(l/2+.19),0,h) for k in(-1,1)],.055)
    for i in range(n): O+=ici(penche(yumi(U(1.95,2.15)),(0,0,0),'X',-.10),(-l/2+.16+(l-.40)*i/(n-1),-.22,.02))
    return O
# ======== la salle d'armes
def caserne():
    """la salle d'armes : le grand toit à pignons d'or, l'auvent ondulé, le tambour de guerre, les armures, les lances, la cour de sable et ses tentures"""
    graine(1611); toile_(); B2.acier(); sables(); x0,x1,y0,y1,zp,zt=-3.45,2.55,1.05,3.65,.40,3.02; O=solin(x0-.42,x1+.42,y0-1.02,y1+.40,zp)+plancher_s(x0-.12,x1+.12,y0-.92,y0+.05,zp+.10,.07,.20)
    O+=salle_s(x0,x1,y0,y1,zp+.02,zt,'fsddsf','fbf','fbfbfb','bfb'); xm=(x0+x1)/2; st=style(hafuh=.21,pas=.215,rang=.33)
    # le grand pignon blanc regarde la cour, la fleur d'or au milieu : on ne peut pas la prendre pour le sanctuaire
    ga=lambda l,h:medaillon((0,-.02,h*.47),h*.235)+ici(fentes(l*.13,h*.20),(-l*.20,-.01,h*.10))+ici(fentes(l*.13,h*.20),(l*.20,-.01,h*.10))+madriers('entrait',[((-l*.47,-.03,h*.035),(l*.47,-.03,h*.035),.11,.09,(0,1,0))],X.boiss,.012)
    O+=faite_y(x0-.58,x1+.58,y0-.66,y1+.60,zt-.02,2.42,'irimoya',dx=2.45,tg=.36,rel=.26,st=st,volutes=1.0,pignon=ga)
    O+=madriers('poteau',[((x,y0-.80,zp+.10),(x,y0-.80,zt-.10),.14,.14) for x in np.linspace(x0,x1,4)]+[((x0-.25,y0-.80,zt-.12),(x1+.25,y0-.80,zt-.12),.13,.16)],X.boiss,.012)+ici(marches_s(2.10,2,zp+.04,.26,joues=False),(xm,y0-1.06,0))
    O+=ici(rideau(1.86,.62,4),(xm,y0-.90,zt-.20))+[o for s in(-1,1) for o in ici(oriflamme(.66,1.45,.09,True,1+s,3),(xm+s*2.0,y0-.90,zt-.20))+lanterne_c((xm+s*1.18,y0-.98,zt-.18),1.15,.06,4)]+ici(oriflamme(.70,1.60,.09,True,3,3),(x1+.10,(y0+y1)/2,zt-.20),G)
    O+=au_dos(72,lambda:ici(marches_s(1.0,2,zp,.24,joues=False),(-.45,y1+.40,0),pi)+ici(oriflamme(.62,1.45,.09,True,4,3),(-2.0,y1+.10,zt-.20),pi)+ici(oriflamme(.62,1.45,.09,True,5,3),(1.1,y1+.10,zt-.20),pi)+rochers_s([(-3.4,4.4,.34),(2.6,4.35,.30)],21)+buisson_s((1.7,4.4,0),.5)+buisson_s((-2.4,4.5,0),.45,X.feuil2)+tonnelet((.6,4.3,0),.22,.46,pi)+tonnelet((1.05,4.35,0),.22,.46,pi))
    O+=taiko((-3.75,-.65,0),.12,1.12)+[o for i,x in enumerate((1.55,2.35,3.15)) for o in armure((x,-.35+.06*i,0),.05,1.02,i)]+ici(ratelier_l(1.75,6),(3.05,-2.75,0),.06)+makiwara((-2.05,-3.05,0),.2,1)+makiwara((-3.15,-2.45,0),-.1,2)
    q=terre_battue(autour(2.25,1.45,.30,3),.84,X.sable_s,z=.012); [setattr(o,'location',(-2.1,-2.35,0)) for o in q]; O+=q
    O+=jinmaku([(-4.95,-1.55),(-4.95,2.35)],1.12,1)+jinmaku([(4.55,-.45),(4.55,3.35)],1.12,2)+nobori((-2.75,-4.15,0),3.1,.58,1.95,0,-1,1)+nobori((1.65,-4.20,0),3.1,.58,1.95,0,1,2)+lanterne_p((.95,-2.55,0),1.05)
    O+=pin((4.35,4.00,0),2.9,11)+arbuste((-4.55,3.35,0),1.35,12)+rochers_s([(-4.95,-2.45,.34),(4.55,-2.75,.34),(2.45,-4.05,.24),(-3.75,-3.75,.24),(5.05,1.15,.24)],22)+buisson_s((4.35,-3.15,0),.40)+buisson_s((-4.25,-3.15,0),.38,X.feuil2)+fougere((4.95,-1.65,0),.45)
    O+=pave_s(lambda x,y:1 if abs(x-xm-.12*sin(y*2))<.62 else 0,-1.6,.8,-5.0,y0-1.62,.42)
    return O+sol_s((5.35,5.05),21,.86,lambda x,y:abs(x-xm)<.9 and y<-3.5,56,[(-3.6,-3.3,.5)])
# ======== le pas de tir
def archerie():
    """le pas de tir : les cibles contre leur butte de sable sous un long toit, la salle des archers à droite, les grands arcs dans leur portique"""
    graine(1612); toile_(); B2.acier(); sables(); O=[]; xa,xb,yb=-4.75,.65,3.55
    # la butte et son toit
    n=26; vs=[];g=hasard()
    for i in range(n+1):
        x=xa+(xb-xa)*i/n
        for y,z in((yb-1.35,0),(yb-1.10,.20),(yb-.70,.72),(yb-.30,1.16),(yb,1.24),(yb+.10,0)): vs.append((x,y+float(g.normal())*.025,z+(float(g.normal())*.030 if z else 0)))
    O+=[objet('butte',vs,[(6*i+j,6*i+6+j,6*i+7+j,6*i+1+j) for i in range(n) for j in range(5)]+[(0,1,2,3,4,5),tuple(6*n+j for j in range(5,-1,-1))],X.sable_s,True)]+madriers('retenue',[((xa-.05,yb+.14,.12+.22*k),(xb+.05,yb+.14,.12+.22*k),.07,.20,(0,1,0)) for k in range(6)]+[((x,yb-1.35,.12),(x,yb+.1,.12),.09,.24) for x in(xa-.04,xb+.04)],X.boisf,.010)
    zt=2.42; X_=np.linspace(xa+.05,xb-.05,4); O+=blocs('des',[((x,yb-1.28,.08),(.16,.16,.12),0) for x in X_],X.taillee,.24,.05)+madriers('poteau',[((x,y,.0),(x,y,zt+(.0 if y<yb else .0)),.13,.13) for x in X_ for y in(yb-1.28,yb+.02)]+[((xa-.35,y,zt),(xb+.35,y,zt),.14,.17) for y in(yb-1.28,yb+.02)]+[((x,yb-1.45,zt-.02),(x,yb+.20,zt-.02),.12,.14) for x in X_],X.boiss,.012)
    O+=toit_s(xa-.42,xb+.42,yb-1.85,yb+.52,zt+.05,.92,'pignon',rel=.10,st=style(hafub=X.boisf,hafuh=.13,chevp=.30),R=1.2)+ici(rideau(xb-xa-.2,.36,9,False),((xa+xb)/2,yb-1.36,zt-.10))
    for x,r,k in((-3.95,.66,4),(-2.15,.70,3),(-.35,.66,4)): O+=cible_b((x,yb-1.62,0),r,.0,k)
    # la salle des archers
    x0,x1,y0,y1=1.75,4.35,-.75,3.05; zp,z2=.34,2.62; O+=solin(x0-.28,x1+.28,y0-.55,y1+.28,zp)+salle_s(x0,x1,y0,y1,zp+.02,z2,'sns','fbf','bf','bsb',plein=True)+faite_y(x0-.50,x1+.50,y0-.62,y1+.55,z2-.02,1.55,'irimoya',dx=.95,tg=.42,rel=.20,st=style(hafuh=.14),volutes=.78,pignon=lambda l,h:ici(fentes(l*.26,h*.22),(0,0,h*.12))+medaillon((0,0,h*.52),h*.10))
    O+=ici(oriflamme(.62,1.55,.09,True,6,3),(x1+.10,1.15,z2-.20),G)+ici(marches_s(.95,2,zp+.02,.24,joues=False),((x0+x1)/2,y0-.55,0))+lanterne_c((x0+.28,y0-.50,z2-.12),1.0,.05,4)+lanterne_c((x1-.28,y0-.50,z2-.12),1.0,.05,0)
    O+=au_dos(73,lambda:ici(oriflamme(.62,1.45,.09,True,7,3),(3.05,y1+.10,z2-.20),pi)+jinmaku([(.45,yb+.42),(-4.55,yb+.42)],1.0,5)+rochers_s([(1.35,3.9,.30),(-2.2,4.45,.26)],23)+buisson_s((.4,4.35,0),.42)+buisson_s((-3.7,4.35,0),.40,X.feuil2))
    # devant : les arcs, les carquois, la lice de bambou
    O+=ici(porte_arcs(1.75,4),(.45,-2.35,0),-.05)+carquois_b((-.85,-2.55,0),9)+carquois_b((1.75,-2.30,0),9)+carquois_b((2.05,-2.75,0),7)+ici(taiko((0,0,0),0,.62),(4.35,-1.85,0),.15)+palissade([(-4.75,-1.35),(-3.15,-2.35),(-1.55,-3.10)],.55)
    O+=nobori((-4.95,.35,0),3.0,.56,1.85,0,-1,3)+nobori((-1.55,-3.65,0),2.8,.56,1.75,0,-1,4)+nobori((3.15,-3.05,0),2.8,.56,1.75,0,1,5)+lanterne_p((-3.45,-3.05,0),1.0)+cerisier((4.55,3.95,0),3.2,12,.95)+bambous((-5.05,1.35,0),8,2.2,3,.34)
    O+=rochers_s([(-4.85,-.65,.30),(4.95,-.85,.34),(4.55,-2.75,.28),(1.35,-3.95,.24),(-2.65,-3.65,.22)],24)+buisson_s((5.05,.35,0),.45)+buisson_s((.45,-3.95,0),.36,X.feuil2)+fougere((3.95,-2.55,0),.45)+fougere((-4.35,-2.25,0),.42)
    q=terre_battue(autour(2.75,2.55,.25,5),.84,X.sable_s,z=.012); [setattr(o,'location',(-2.05,-.45,0)) for o in q]; O+=q
    O+=blocs('ligne',[((-3.6+.44*i,-1.95,.03),(.19,.10,.035),U(-.06,.06)) for i in range(9)],X.taillee,.3,.1)+[o for x,y,t in((-2.9,-.1,.5),(-1.2,.35,-.3),(-.75,-.75,1.0)) for o in fleche_b((x,y,-.05),(x+.16*cos(t),y-.42,.62))]
    return O+sol_s((5.30,4.95),22,.86,lambda x,y:False,54,[(3.6,-2.2,.9),(4.4,2.2,1.0),(-3.3,-2.9,.6),(2.4,-3.4,.7)])
# ======== l'écurie
def lice(P,h=.92):
    """la barrière de l'enclos : poteaux carrés coiffés, deux lisses rondes liées"""
    Q=[V((*q,0)) for q in P]; B=[];L_=[];T_=[]
    for i,(a,b) in enumerate(zip(Q,Q[1:])):
        n=max(1,round((b-a).length/1.15)); u=(b-a).normalized(); w=V((u.y,-u.x,0))*.085; K=[a.lerp(b,k/n) for k in range(n+1)]; B+=[(q,q+Z*(h+.14),.12,.12) for q in K[:n+(i==len(Q)-2)]]
        for z in(.42,.80): L_.append((a-u*.18+w+Z*h*z,b+u*.18+w+Z*h*z,.050,.044)); T_+=[x for q in K for x in liens(q+Z*h*z+w*.4,.105,2,tuple(u),.013)]
    return madriers('poteau',B,X.boiss,.012)+[prisme('coiffe_l',(q[1].x,q[1].y,q[1].z-.01),.105,.03,.07,X.boisf,4,.004,pi/4) for q in B]+troncs_('lisse',L_,X.boisb,X.boisb,10,.03)+T_
def tawara(p,n=3,a=0.,r=.23,l=.62):
    """des balles de riz empilées en pyramide, les bouts vers -Y"""
    O=[]
    for z in range(n):
        for i in range(n-z):
            x=(i-(n-z-1)/2)*r*2.02; c=(x+U(-.01,.01),U(-.04,.04),r+z*r*1.74); q=[rond('balle',(0,0,-l/2),[(.0,.02),(r*.72,.0),(r*.93,.05),(r,l*.2),(r*1.02,l*.5),(r,l*.8),(r*.93,l-.05),(r*.72,l),(.0,l-.02)],X.chaume,18)]+[tube('cordt',[(r*k*cos(tau*j/18),r*k*sin(tau*j/18),l*t-l/2) for j in range(18)],.017,X.chanvre,True,2) for t,k in((.16,1.0),(.38,1.03),(.62,1.03),(.84,1.0))]+[tube('cordt',[(-r*.6,0,-l/2-.01),(0,0,-l/2-.02),(r*.6,0,-l/2-.01)],.016,X.chanvre,res=1),tube('cordt',[(0,-r*.6,-l/2-.01),(0,0,-l/2-.025),(0,r*.6,-l/2-.01)],.016,X.chanvre,res=1)]; O+=ici(penche(q,(0,0,0),'X',-G),c,U(-.04,.04))
    return ici(O,p,a)
def ecurie():
    """l'écurie : trois stalles ouvertes sous le grand toit, rideaux du camp, chevaux ; l'enclos, l'abreuvoir de pierre, le foin"""
    graine(1613); toile_(); sables(); x0,x1,y0,y1,zp,zt=-4.15,2.85,1.35,3.75,.14,2.92; O=blocs('solin',[((x0+(x1-x0)*(i+.5)/14,y0-.02,.07),((x1-x0)/28-.006,.20,.10),0) for i in range(14)]+[((x1+.02,y0+(y1-y0)*(i+.5)/5,.07),(.20,(y1-y0)/10-.006,.10),0) for i in range(5)],X.taillee,.26,.06)
    S_=[(x0+(x1-x0)*(i+.5)/7) for i in range(7)]; O+=[boite('solst',x0,x1,y0,y1,0,.10,X.boue,0)]+salle_s(x0,x1,y0,y1,zp,zt,'fooooof','pp','ppppppp','pp',plein=False,e=.15)+[boite('ombre',x0+.1,x1-.1,y1-.09,y1-.05,.1,zt,X.boisf,0)]
    l=(x1-x0)/7
    for i,(x,b) in enumerate(((S_[1]+l*.5,0),(S_[3]+l*.0,1),(S_[4]+l*.5,0))):
        O+=ici(rideau(l*(1.86 if i!=1 else .90),.42,5 if i!=1 else 3,i!=1),(x,y0-.11,zt-.30))
    for x,b,k in((S_[1]+.35,0,.06),(S_[3],1,-.08),(S_[5]-.30,2,.05)): O+=cheval((x,y0+.36,.10),-G+k,1.12,b)
    O+=madriers('demi',[((S_[i]-l/2+.08,y0-.02,z),(S_[i]+l/2-.08,y0-.02,z),.10,.09,(0,1,0)) for i in(1,2,3,4,5) for z in(.46,.80)],X.laquer,.012)+madriers('cloison',[((x0+l*k,y0+.1,z),(x0+l*k,y1-.1,z),.06,.16,(1,0,0)) for k in(2.5,4) for z in(.35,.60,.85,1.10)],X.boisf,.010)
    O+=toit_planches(x0-.50,x1+.50,y0-.56,y1+.50,zt+.10,1.45)+[o for x,an in((x0-.02,-G),(x1+.02,G)) for o in ici([objet('pignon_p',[(-1.2,0,0),(1.2,0,0),(1.2,0,.40),(0,0,1.42),(-1.2,0,.40)],[(0,1,2,3,4)],X.chaux,False)]+madriers('pignon_c',[((-1.25,-.03,.02),(1.25,-.03,.02),.12,.08,(0,1,0)),((0,-.03,0),(0,-.03,1.38),.10,.07,(0,1,0)),((-.62,-.03,.0),(-.62,-.03,.85),.08,.06,(0,1,0)),((.62,-.03,.0),(.62,-.03,.85),.08,.06,(0,1,0))],X.boiss,.01)+medaillon((0,-.06,.62),.17),(x,(y0+y1)/2,zt+.02),an)]
    O+=ici(oriflamme(.66,1.60,.09,True,1,3),(x1+.10,(y0+y1)/2,zt-.18),G)+au_dos(74,lambda:ici(oriflamme(.62,1.45,.09,True,2,3),(-2.6,y1+.10,zt-.18),pi)+ici(oriflamme(.62,1.45,.09,True,3,3),(1.3,y1+.10,zt-.18),pi)+foin_b((-.65,4.25,0),.52,.62)+tawara((.55,4.30,0),2,pi)+rochers_s([(-3.6,4.3,.30),(2.5,4.4,.28)],31)+buisson_s((-1.9,4.4,0),.42)+tonneau_b((1.55,4.15,0),.22,.54))
    # l'enclos
    O+=lice([(-4.55,.35),(-4.55,-3.05),(1.35,-3.05),(1.35,-1.55)])+cheval((-2.35,-1.35,.03),-.42,1.18,1)+cheval((-.35,-2.05,.03),pi-.35,1.12,0,True,'cheval-broute')+foin_b((-3.65,-2.25,0),.50,.55)
    O+=ici(blocs('auge',[((0,s*.27,.24),(.78,.075,.24),0) for s in(-1,1)]+[((s*.74,0,.24),(.075,.25,.24),0) for s in(-1,1)],X.taillee,.2,.04)+[boite('eau',-.70,.70,-.21,.21,.36,.38,X.eau_s,0),boite('auge_f',-.72,.72,-.24,.24,.0,.10,X.pierre,0)]+troncs_('tuyau',[((1.02,0,0),(1.02,0,.92),.045,.040),((1.12,0,.80),(.44,0,.66),.034,.028)],X.bambou,X.bambouv,9)+[tube('filet',[(.45,0,.65),(.40,0,.55),(.39,0,.38)],.014,X.eau,res=2)],(2.55,-.55,0),.12)
    O+=tawara((3.35,-1.75,0),3,-.15)+baquet((2.45,-1.55,0),.26,.38)+nobori((-1.60,-3.65,0),2.9,.56,1.8,0,-1,1)+nobori((2.05,-2.75,0),2.9,.56,1.8,0,1,2)+lanterne_p((-4.05,-3.75,0),.95)+cerisier((4.25,3.35,0),3.4,14,1.0)+arbuste((-4.95,1.75,0),1.35,6)
    O+=rochers_s([(-5.05,.55,.28),(4.95,.55,.36),(4.55,-1.05,.26),(.35,-3.85,.24),(2.95,-3.25,.28),(-2.95,-3.95,.22)],32)+buisson_s((4.35,-2.45,0),.44)+buisson_s((-5.0,-2.35,0),.36,X.feuil2)+fougere((3.75,-3.05,0),.42)+buisson_s((4.95,1.65,0),.42)
    q=terre_battue(autour(3.0,2.35,.25,6),.86,X.boue,z=.012); [setattr(o,'location',(-1.55,-1.0,0)) for o in q]; O+=q
    return O+sol_s((5.40,4.95),23,.86,lambda x,y:False,54,[(3.7,1.0,1.3),(3.2,-2.6,.7),(-4.7,-3.0,.4)])
# ======== l'atelier de siège
def roue_s(r=.36,e=.15):
    """une roue pleine laquée de rouge, cerclée de fer, moyeu d'or (axe le long de X, au milieu)"""
    O=[rond('roue_s',(0,0,-e/2),[(.0,0),(r*.90,.0),(r*.90,e),(.0,e)],X.laquer,28),rond('cercle_s',(0,0,-e/2-.006),[(r*.88,.012),(r*.90,.0),(r*1.0,.0),(r*1.02,.015),(r*1.02,e-.003),(r,e+.012),(r*.90,e+.012),(r*.88,e)],X.fer,28)]+[amas('rais_s',[((r*.42*cos(t),r*.42*sin(t),z),(r*.42,.014,.008),t) for t in [tau*i/8 for i in range(8)] for z in(-e/2-.006,e/2+.006)],X.laquen,.004)]+[rond('moyeu_s',(0,0,s*e/2),[(.12,-.01),(.13,.03),(.085,.075),(.075,.12),(.001,.135)] if s>0 else [(.001,-.135),(.075,-.12),(.085,-.075),(.13,-.03),(.12,.01)],X.or_s,16) for s in(-1,1)]
    O+=boules([((r*.92*cos(tau*i/10),r*.92*sin(tau*i/10),s*(e/2+.012)),.020) for i in range(10) for s in(-1,1)],X.or_s,1); return penche(O,(0,0,0),'Y',G)
def tete_dragon(s=1.):
    """la tête de dragon de bronze doré au bout du bélier : gueule ouverte, crocs, cornes, crinière de flammes (elle regarde -Y ; l'axe du tronc en z=0)"""
    m=X.or_dr; O=[rond('collier',(0,0,-.10),[(.24,0),(.285,.02),(.285,.14),(.25,.18)],m,22)]; O=penche(O,(0,0,0),'X',G)
    O+=boules([((0,-.24,.05),.215),((0,-.38,.075),.175),((0,-.53,.065),.135),((0,-.62,.055),.115),((-.075,-.67,.085),.055),((.075,-.67,.085),.055),((-.115,-.34,.20),.075),((.115,-.34,.20),.075),((0,-.22,-.10),.17)],m,2)
    O+=[tube('machoire',[(k*.10,-.26,-.12),(k*.095,-.44,-.155),(k*.05,-.58,-.150)],.050,m,res=3) for k in(-1,1)]+boules([((0,-.58,-.145),.065),((0,-.42,-.135),.085)],m,2)+[tube('langue',[(0,-.30,-.05),(0,-.48,-.075),(0,-.60,-.045)],.035,X.laquer,res=2)]
    O+=[tube('croc',[(k*x,y,z),(k*x*.95,y-.01,z+d)],lambda q:.018*(1-q)+.002,X.papier,res=1) for k in(-1,1) for x,y,z,d in((.085,-.61,.0,-.075),(.105,-.50,-.02,-.055),(.045,-.62,-.11,.065),(.075,-.50,-.11,.050))]+boules([((k*.135,-.405,.195),.030) for k in(-1,1)],X.noir,1)
    O+=[tube('corne',[(k*.10,-.20,.22),(k*.17,-.05,.36),(k*.20,.14,.44),(k*.17,.30,.55)],lambda q:.042*(1-q)+.006,m,res=3) for k in(-1,1)]+[tube('moustache',[(k*.10,-.62,.05),(k*.24,-.66,.10),(k*.31,-.55,.02),(k*.38,-.58,.10)],lambda q:.016*(1-q)+.004,m,res=2) for k in(-1,1)]
    for i in range(11): t=tau*i/11+.1; q=decoupe_('flamme',[(x*.42,z*.42) for x,z in((-.22,0),(-.16,.28),(-.24,.52),(-.02,.38),(.04,.72),(.14,.40),(.28,.50),(.20,.24),(.22,0))],.030,m,.006); O+=ici(penche(ici(penche(q,(0,0,0),'X',-.75),(0,.02,.22)),(0,0,0),'Y',t),(0,0,0))
    return ici(O,(0,0,0),0,s)
def belier_s(p,a=0.,s=1.):
    """le bélier couvert : châssis laqué rouge et noir sur quatre roues, le tronc à tête de dragon pendu à ses cordes, le petit toit de tuiles, les tentures"""
    w,l,h=.62,1.25,2.02; O=madriers('chassis',[((k*w,-l,.44),(k*w,l,.44),.15,.17) for k in(-1,1)]+[((-w-.10,y,.46),(w+.10,y,.46),.14,.15) for y in(-l+.12,0,l-.12)],X.laquen,.014)+madriers('chassis_r',[((k*(w+.004),y0_,.70),(k*(w+.004),y1_,.70),.10,.10) for k in(-1,1) for y0_,y1_ in((-l+.1,-.05),(.05,l-.1))],X.laquer,.012)
    O+=madriers('montant',[((k*w,y,.50),(k*w,y,1.05),.15,.15) for k in(-1,1) for y in(-l+.12,l-.12)],X.laquer,.012)+madriers('montant',[((k*w,y,1.05),(k*w,y,h),.13,.13) for k in(-1,1) for y in(-l+.12,l-.12)]+[((k*w,0,.50),(k*w,0,h),.11,.11) for k in(-1,1)],X.laquen,.012)+madriers('haut_b',[((k*w,-l-.10,h),(k*w,l+.10,h),.14,.15) for k in(-1,1)]+[((-w-.14,y,h+.10),(w+.14,y,h+.10),.13,.14) for y in(-l+.12,0,l-.12)],X.laquer,.012)
    O+=[amas('ferrure',[((k*w,y,z),(.092,.092,.045),0) for k in(-1,1) for y in(-l+.12,l-.12) for z in(.56,1.04,h-.10)],X.or_s,.012)]+[o for k in(-1,1) for y in(-l+.30,l-.30) for o in ici(roue_s(.37),(k*(w+.20),y,.39))]+[tube('essieu',[(-w-.2,y,.39),(w+.2,y,.39)],.05,X.fer,res=2) for y in(-l+.30,l-.30)]
    O+=ici(toit_s(-l-.32,l+.32,-w-.42,w+.42,h+.08,.74,'pignon',rel=.12,st=style(pas=.16,rang=.24,larg=.14,haut_=.10,rive=X.laquer,hafub=X.laquer,hafu=X.or_s,hafuh=.12,chev=None,bout=X.or_s,disque=X.or_s,pignon=X.laquen),R=.6,pignon=lambda a_,h_:medaillon((0,0,h_*.35),.12)),(0,0,0),G)
    zt=1.18; O+=troncs_('tronc_b',[((0,-l-.30,zt),(0,l+.10,zt),.21,.20)],X.boisf,X.bout,16,.03)+ici(tete_dragon(1.12),(0,-l-.34,zt))+[tube('cercle_b',[(.225*cos(tau*i/20),y,zt+.225*sin(tau*i/20)) for i in range(20)],.030,X.drap if abs(y+.62)<.2 else X.or_s,True,2) for y in(-.98,-.68,-.62,-.56,.75)]+[tube('corde_b',[(k*.20,y,zt+.05),(k*.10,y+.05,h+.08)],.026,X.chanvre,res=2) for k in(-1,1) for y in(-.80,.55)]
    O+=[o for k,an in((1,G),(-1,-G)) for y in(-.56,.56) for o in ici(oriflamme(.74,.80,0.,True,y+k,4,True,.17,.5),(k*(w+.10),y,h-.12),an)]+[tube('gland_b',[(k*(w+.13),y,h-.10),(k*(w+.13),y,h-.36)],lambda q:.018+.020*(q>.3),X.cordr,res=2) for k in(-1,1) for y in(-l+.0,l-.0)]
    return ici(O,p,a,s)
def catapulte_s(p,a=0.,s=1.):
    """la catapulte : châssis rouge et noir, chevalet, bras de bambou fretté, son boulet dans un filet, le treuil"""
    w,l,h=.62,1.15,2.05; O=madriers('chassis',[((k*w,-l,.44),(k*w,l,.44),.16,.18) for k in(-1,1)],X.laquen,.014)+madriers('chassis_r',[((-w-.14,y,.48),(w+.14,y,.48),.15,.16) for y in(-l+.10,.05,l-.10)],X.laquer,.014)+[o for k in(-1,1) for y in(-l+.24,l-.24) for o in ici(roue_s(.36),(k*(w+.20),y,.38))]
    O+=madriers('jambe',[((k*w,y,.54),(k*.24,0,h),.13,.13) for k in(-1,1) for y in(-.72,.72)],X.laquen,.012)+madriers('jambe_r',[((k*w*.80,-.46,1.04),(k*w*.80,.46,1.04),.10,.10) for k in(-1,1)]+[((-w*.80,y,1.06),(w*.80,y,1.06),.10,.10) for y in(-.44,.44)]+[((-.40,0,h),(.40,0,h),.18,.18)],X.laquer,.012)+ferrure([(k*.43,0,h) for k in(-1,1)],.075)+[tube('attache_c',[(k*(w*.80),y,.96),(k*w*.80,y,1.14)],.085,X.chanvre,res=2) for k in(-1,1) for y in(-.44,.44)]
    A,B=V((0,1.02,.80)),V((0,-1.80,3.62)); u=(B-A).normalized(); n=V((1,0,0)); q=u.cross(n)
    O+=troncs_('bras',[(A+n*x+q*z,B+n*x*.5+q*z*.5-u*d,.075,.052) for x,z,d in((-.07,0,0),(.07,0,.12),(0,.11,.25))],X.bambou,X.bambouv,10,.02)+[tube('frette',[A+(B-A)*t+n*(.17*cos(tau*i/14)*(1-.42*t))+q*(.04+.15*sin(tau*i/14)*(1-.42*t)) for i in range(14)],.030,c,True,2) for t,c in((.08,X.laquer),(.11,X.laquer),(.30,X.chanvre),(.33,X.chanvre),(.36,X.chanvre),(.56,X.laquer),(.76,X.chanvre),(.79,X.chanvre),(.95,X.laquer))]
    c=B-Z*.92; O+=[roc(tuple(c),(.25,.24,.23),77,X.roche)]+[tube('filet_c',[c+V((.27*cos(t)*sin(v),.27*sin(t)*sin(v),.25*cos(v))) for v in np.linspace(.1,pi-.1,9)],.016,X.chanvre,res=1) for t in np.linspace(0,tau,7)[:-1]]+[tube('filet_c',[c+V((.275*cos(t),.275*sin(t),0)) for t in np.linspace(0,tau,15)[:-1]],.016,X.chanvre,True,1)]+[tube('filet_c',[c+V((.12*cos(t),.12*sin(t),.22)),B-Z*.10],.014,X.chanvre,res=1) for t in np.linspace(0,tau,5)[:-1]]
    O+=ici(troncs_('tambour',[((-w-.05,0,0),(w+.05,0,0),.105,.105)],X.boisb,X.boisb,12,.0)+[tube('cable_c',[(-.30+.60*t/(9*tau),.125*cos(t),.125*sin(t)) for t in np.linspace(0,9*tau,9*12)],.024,X.chanvre,res=2)]+[o for k in(-1,1) for o in ici(penche([rond('joue_c',(0,0,-.03),[(.0,0),(.21,0),(.21,.06),(.0,.06)],X.laquer,20)],(0,0,0),'Y',G),(k*.36,0,0))]+troncs_('levier',[((k*(w+.03),-.36*cos(t),-.36*sin(t)),(k*(w+.03),.36*cos(t),.36*sin(t)),.028,.024) for k in(-1,1) for t in(.4,.4+G)],X.boisb,X.boisb,8),(0,.62,.82))+[tube('cable_t',[(0,.62,.93),A.lerp(B,.10)],.022,X.chanvre,res=1)]
    O+=[amas('ferrure',[((k*(w+.0),y,.44),(.090,.05,.10),0) for k in(-1,1) for y in(-l+.02,l-.02)],X.or_s,.012)]+[tube('gland_b',[(k*(w+.18),-l+.10,.50),(k*(w+.18),-l+.10,.22)],lambda q:.018+.022*(q>.3),X.drap,res=2) for k in(-1,1)]
    return ici(O,p,a,s)
def atelier_siege():
    """le chantier des machines : le hangar de tuiles, ses établis ; devant, la catapulte de bambou et le bélier à tête de dragon sous son petit toit"""
    graine(1614); toile_(); B2.acier(); sables(); x0,x1,y0,y1,zt=-3.35,3.65,1.35,3.75,2.85; ym=(y0+y1)/2; O=[]; X_=np.linspace(x0,x1,5)
    O+=blocs('des',[((x,y,.10),(.20,.20,.14),0) for x in X_ for y in(y0,y1)],X.taillee,.24,.05)+madriers('poteau',[((x,y,.2),(x,y,zt),.18,.18) for x in X_ for y in(y0,y1)]+[((x0-.45,y,zt),(x1+.45,y,zt),.17,.20) for y in(y0,y1)]+[((x,y0-.35,zt-.03),(x,y1+.30,zt-.03),.16,.19) for x in X_]+[((x,ym,zt),(x,ym,zt+1.35),.14,.14) for x in X_]+[((x+k*.05,y0,zt-.55),(x+k*.48,y0,zt-.10),.09,.09) for x in X_ for k in(-1,1) if x0<=x+k*.3<=x1],X.boiss,.014)
    O+=toit_s(x0-.55,x1+.55,y0-.72,y1+.55,zt+.04,1.55,'pignon',rel=.12,f=lambda t:.82*t+.18*t*t,st=style(rive=X.boisf,bout=X.boisb,hafu=X.or_s,hafub=X.boiss,hafuh=.16,larg=.20,haut_=.14),R=1.2,pignon=lambda a,h:ici(barreaux(a*.30,h*.30),(0,0,h*.10))+medaillon((0,0,h*.60),h*.10))
    O+=bardage(x0,x1,.10,zt-.10,y1-.02,.20,X.boisf,.05)+ici(bardage(-1.1,1.1,.10,zt-.1,0,.20,X.boisf,.05),(x0,ym,0),-G)+ici(rideau(3.35,.46,7,False),(-1.55,y0-.12,zt-.16))+ici(fleur_or(.20,.02),(-1.55,y0-.22,zt-.40))+ici(oriflamme(.66,1.65,.09,True,1,3),(x1+.12,ym,zt-.16),G)
    O+=table_b((-2.35,2.35,0),0,1.6,.6,.72)+treteau_b((.35,2.55,0),.0,1.1,.70)+troncs_('piece',[((-.65,2.55,.86),(1.75,2.55,.86),.12,.11)],X.boisb,X.bout,12)+pile_planches_b((2.55,2.75,0),0,1.7)+[o for x in(-3.05,-2.55) for o in ici(penche(roue_s(.42),(0,0,0),'X',0),(x,y0-.32,.44),-G+.12)]
    O+=au_dos(75,lambda:jinmaku([(3.2,y1+.45),(-2.9,y1+.45)],1.0,7)+tas_buches((-3.2,4.35,0),pi,.5,3,.10)+rochers_s([(1.9,4.75,.28),(-1.4,4.8,.26)],41)+buisson_s((.4,4.75,0),.42))
    O+=catapulte_s((-2.55,-1.35,0),-.80,1.06)+belier_s((1.55,-1.35,0),-.06,1.06)
    O+=pile_troncs((4.30,-.55,0),.05,2.1,3,.19)+ici(troncs_('canne_t',[((-1.15+U(-.1,.1),(i-2)*.115+(z%2)*.05,.07+z*.10),(1.15+U(-.1,.1),(i-2)*.115+(z%2)*.05,.07+z*.10),.056,.050) for z in range(3) for i in range(5-z)],X.bambou,X.bambouv,10,.02),(-.45,-3.65,0),.08)+copeaux(-1.2,.6,-2.9,-1.2,36)+[o for k in range(5) for o in [roc((-4.35+.30*(k%3)+.12*(k//3),.35+.27*(k//3),.15+.24*(k//3)),(.17,.16,.16),90+k,X.roche)]]
    O+=nobori((-4.65,-.75,0),3.1,.58,1.95,0,-1,1)+nobori((4.60,-2.45,0),2.9,.56,1.8,0,1,2)+lanterne_p((-.55,-2.55,0),.95)+cerisier((-4.55,2.85,0),3.2,15,.95)+arbuste((4.95,2.75,0),1.35,7)
    O+=rochers_s([(-4.75,-2.35,.32),(4.95,1.25,.30),(2.35,-3.95,.24),(-2.95,-3.75,.26)],42)+buisson_s((-3.95,-3.05,0),.40)+buisson_s((4.55,-2.35,0),.42,X.feuil2)+fougere((-1.75,-3.95,0),.42)+fougere((4.95,-1.55,0),.40)
    q=terre_battue(autour(4.1,2.35,.25,7),.84,X.boue,z=.012); [setattr(o,'location',(-.2,-.75,0)) for o in q]; O+=q
    return O+sol_s((5.45,5.0),24,.86,lambda x,y:False,56,[(-3.9,1.4,1.2),(-3.4,-3.3,.7),(4.2,-2.9,.6)])
# ======== le sanctuaire
def torii(l=3.3,h=3.25,cartouche=True):
    """le grand portique laqué de rouge : deux fûts à peine penchés sur leurs socles, la traverse, le double linteau qui se relève aux bouts, coiffé de noir ; la corde sacrée et ses papiers"""
    O=[]; e=.10; f=lambda x:.17*(abs(x)/(l*.70))**2.4
    for s in(-1,1): O+=[tube('fut_to',[(s*(l/2+e),0,.18),(s*l/2,0,h-.28)],lambda q:.185-.025*q,X.laquer,res=6),rond('sabot',(s*(l/2+e),0,.0),[(.26,0),(.26,.10),(.215,.14),(.212,.52),(.19,.54)],X.laquen,24),rond('bague_to',(s*(l/2+.004),0,h-.36),[(.168,0),(.20,.02),(.20,.08),(.168,.10)],X.or_s,22)]+blocs('des',[((s*(l/2+e),0,.05),(.34,.34,.10),0)],X.taillee,.2,.04)
    X_=np.linspace(-l*.70,l*.70,19); O+=[balaye('linteau',[(x,0,h-.12+f(x)) for x in X_],sec_(.30,.24,.02),X.laquer),balaye('linteau_n',[(x*1.035,0,h+.07+f(x)) for x in X_],sec_(.40,.15,.02),X.laquen),balaye('linteau_o',[(x*1.02,0,h+.000+f(x)) for x in X_],sec_(.36,.030,.0),X.or_s)]+madriers('traverse_to',[((-l*.60,0,h-.78),(l*.60,0,h-.78),.17,.24)],X.laquer,.016)+[amas('bout_to',[((s*l*.602,0,h-.78),(.018,.095,.13),0) for s in(-1,1)]+[((s*l*.70*1.036,0,h+.07+.17*1.04),(.018,.21,.085),0) for s in(-1,1)],X.or_s,.006)]
    if cartouche: O+=[boite('cartouche',-.23,.23,-.12,.12,h-.68,h-.22,X.laquen,.02),amas('cartouche_o',[((0,s*.125,z),(.25,.018,.022),0) for s in(-1,1) for z in(h-.67,h-.23)]+[((k*.235,s*.125,h-.45),(.022,.018,.23),0) for s in(-1,1) for k in(-1,1)],X.or_s,.006)]+ici(fleur_or(.17,.016),(0,-.125,h-.45))+ici(fleur_or(.17,.016),(0,.125,h-.45),pi)
    return O+ici(shimenawa(l-.30,.11),(0,-.0,h-1.04))
def shimenawa(l,r=.10):
    """la grosse corde de paille torsadée, renflée au milieu, ses papiers blancs en zigzag et ses houppes"""
    O=[]; c=lambda t:V(((t-.5)*l,0,-.26*sin(pi*t)))
    for k in range(3): O.append(tube('corde_s',[c(t)+V((0,cos(t*15+tau*k/3),sin(t*15+tau*k/3)))*r*.55*(.45+.55*sin(pi*t)) for t in np.linspace(0,1,40)],lambda q:r*.62*(.45+.55*sin(pi*q)),X.chanvre,res=3))
    for t in(.2,.5,.8):
        q=c(t)-Z*r*.8; vs=[];fs=[]; x=0; w=.055
        for j in range(4): x=(-1)**j*.035; k=len(vs); vs+=[(q.x+x-w,q.y-.02-.02*j,q.z-.115*j),(q.x+x+w,q.y-.02-.02*j,q.z-.115*j),(q.x+x+w,q.y-.03-.02*j,q.z-.115*j-.125),(q.x+x-w,q.y-.03-.02*j,q.z-.115*j-.125)]; fs.append((k,k+1,k+2,k+3))
        O.append(objet('papier_s',vs,fs,X.papier,False))
    for t in(.35,.65): q=c(t); O.append(tube('houppe_s',[q,q-Z*.16,q-Z*.34],lambda u:.030+.035*u,X.chaume,res=2))
    return O
def renard(p,a=0.,s=1.):
    """le renard de pierre, gardien du seuil, assis sur son socle, un foulard rouge"""
    m=X.taillee; O=blocs('socle_r',[((0,0,.10),(.24,.30,.11),0),((0,0,.32),(.19,.25,.13),0),((0,0,.47),(.22,.28,.045),0)],m,.22,.04); z=.50
    O+=[tube('corps_r',[(0,.12,z+.10),(0,.09,z+.30),(0,-.02,z+.52),(0,-.06,z+.64)],lambda q:.150-.075*q,m,res=4),tube('tete_r',[(0,-.02,z+.70),(0,-.12,z+.70),(0,-.27,z+.645)],lambda q:.092-.068*q,m,res=4),tube('queue_r',[(.0,.20,z+.06),(.05,.30,z+.26),(.03,.27,z+.50),(-.02,.18,z+.68)],lambda q:.045+.075*sin(pi*min(1,q*.9+.05)),m,res=4)]+[tube('patte_r',[(k*.07,-.08,z+.42),(k*.075,-.14,z+.20),(k*.075,-.16,z+.01)],lambda q:.050-.012*q,m,res=3) for k in(-1,1)]+[tube('cuisse_r',[(k*.10,.12,z+.20),(k*.13,.0,z+.10),(k*.12,-.08,z+.03)],.070,m,res=3) for k in(-1,1)]+[tube('oreille_r',[(k*.050,-.02,z+.76),(k*.065,-.01,z+.90)],lambda q:.040*(1-q)+.004,m,res=2) for k in(-1,1)]
    O+=[tube('foulard',[(.088*cos(tau*i/14),-.045+.088*sin(tau*i/14),z+.60-.02*sin(tau*i/14)) for i in range(14)],.026,X.cordr,True,2),objet('foulard',[(-.07,-.135,z+.60),(.07,-.135,z+.60),(0,-.165,z+.44)],[(0,1,2)],X.cordr,False)]; return ici(O,p,a,s)
def temple():
    """le sanctuaire : le grand portique rouge, l'allée de lanternes, l'escalier, la galerie laquée, le toit à pignons d'or et sa cloche de prière"""
    graine(1615); O=[]; x0,x1,y0,y1=-1.95,1.95,1.35,3.75; h=.82; zp,zt=h+.14,h+2.55; O+=socle_pente(-2.95,2.95,.35,4.45,h,.20,.40)+ici(marches_s(1.55,4,h,.27),(0,.30,0))+plancher_s(-2.72,2.72,.58,4.25,zp,.08,.22)
    gc=[(-1.0,.62,zp),(-2.68,.62,zp),(-2.68,4.20,zp),(2.68,4.20,zp),(2.68,.62,zp),(1.0,.62,zp)]; O+=garde_corps(gc,.44,X.laquer,pas=.62,e=.060,boules_=X.or_s)
    O+=salle_s(x0,x1,y0,y1,zp,zt,'sds','fbf','fbf','fbf',e=.17,mat=X.laquer)+[amas('ferrure',[((x,y-.0,z),(.100,.100,.035),0) for x in(x0,-x1/3,x1/3,x1) for y in(y0,y1) for z in(zp+.16,zt-.24)],X.or_s,.01)]
    O+=toit_s(x0-.98,x1+.98,y0-.92,y1+.82,zt-.02,2.05,'irimoya',dx=1.30,tg=.44,rel=.32,f=CREUX2,st=style(hafuh=.17),volutes=1.0,pignon=lambda l,k:ici(fentes(l*.26,k*.22),(0,0,k*.12))+medaillon((0,0,k*.52),k*.10))
    zf=zt+2.05; O+=[o for x in(-1.05,-.35,.35,1.05) for o in ici(blocs('rondin_f',[((0,0,0),(.30,.075,.075),0)],X.laquen,.3,.03)+[boite('rondin_o',s*.29-.02,s*.29+.02,-.080,.080,-.080,.080,X.or_s,.01) for s in(-1,1)],(x,(y0+y1)/2-.05,zf+.38),G)]
    O+=madriers('poteau',[((s*1.0,.30,.0),(s*1.0,.30,zt-.18),.17,.17) for s in(-1,1)]+[((-1.32,.30,zt-.26),(1.32,.30,zt-.26),.15,.18)],X.laquer,.014)+ici(auvent_kara(2.70,1.42,.78),(0,y0-.10,zt-.06))+ici(shimenawa(1.75,.13),(0,.26,zt-.42))
    O+=[tube('corde_c',[(0,.62,zt-.30),(.01,.60,zp+1.0),(0,.58,zp+.55)],.040,X.cordr,res=3),rond('grelot',(0,.62,zt-.50),[(.01,0),(.11,.04),(.13,.12),(.09,.20),(.01,.23)],X.or_s,16)]+[boite('tronc_o',-.48,.48,.92,1.22,zp,zp+.34,X.boisf,.02),amas('grille_o',[((-.40+.115*i,1.07,zp+.35),(.022,.15,.02),0) for i in range(8)],X.boisb,.004)]
    O+=[o for s in(-1,1) for o in ici(oriflamme(.62,1.60,.09,True,s,3),(s*1.45,y0-.55,zt-.10))+lanterne_c((s*1.95,.62,zt-.02),1.15,.05,5)]+ici(oriflamme(.70,1.60,.09,True,3,3),(x1+.55,(y0+y1)/2,zt-.10),G)+au_dos(76,lambda:ici(oriflamme(.70,1.60,.09,True,4,3),(x0-.55,(y0+y1)/2,zt-.10),-G)+[o for s in(-1,1) for o in ici(oriflamme(.62,1.55,.09,True,5+s,3),(s*1.2,y1+.45,zt-.10),pi)])
    O+=ici(torii(3.15,3.30),(0,-3.05,0))+[o for s in(-1,1) for o in renard((s*1.75,-.85,0),-s*.25,1.12)]+[o for s in(-1,1) for y in(-1.95,) for o in lanterne_p((s*1.30,y,0),.98)]+lanterne_p((-2.55,-3.55,0),1.1)+lanterne_p((2.55,-3.55,0),1.1)
    O+=cerisier((-4.05,.75,0),3.75,16,1.05)+cerisier((4.25,2.55,0),3.3,17,.95)+au_dos(77,lambda:cerisier((-3.4,4.15,0),2.9,18,.9)+rochers_s([(3.3,4.45,.34),(-1.2,4.85,.26)],51)+buisson_s((1.9,4.85,0),.46)+buisson_s((-2.3,4.85,0),.42,X.feuil2)+lanterne_p((.3,4.95,0),.9))
    O+=bassin_s((3.45,-1.55,0),.40,.4)+ici(madriers('ema',[((k*.55,0,0),(k*.55,0,1.05),.075,.075) for k in(-1,1)]+[((-.62,0,z),(.62,0,z),.05,.05) for z in(.55,.92)],X.laquer,.01)+toit_s(-.75,.75,-.22,.22,1.03,.20,'pignon',rel=.02,st=style(chev=None,pas=.16,rang=.2,rive=X.boisf,hafu=X.boisf,larg=.10,haut_=.06),R=.5)+[amas('voeu',[((-.45+.18*i+.02*(j%2),-.045,.80-.36*j-.02*(i%2)),(.070,.010,.055),0) for i in range(6) for j in range(2)],X.boisb,.004)],(-3.35,-2.15,0),.30)
    O+=nobori((-4.35,-1.25,0),3.2,.58,2.0,0,-1,1)+nobori((4.35,-2.35,0),3.0,.58,1.9,0,1,2)+rochers_s([(-4.85,-.35,.34),(4.95,-.75,.32),(-3.65,-3.75,.28),(3.55,-3.95,.26),(5.0,2.5,.28)],52)+buisson_s((-1.75,-4.05,0),.42)+buisson_s((1.75,-4.15,0),.40,X.feuil2)+buisson_s((2.35,-.35,0),.42)+buisson_s((-2.45,-.35,0),.42)+arbuste((3.35,-.25,0),1.1,8)+fougere((-4.6,-2.45,0),.45)+fougere((4.55,-3.05,0),.42)
    O+=pave_s(lambda x,y:1 if abs(x)<.80+.06*sin(y*5) else 0,-1.1,1.1,-5.05,-.95,.42)
    return O+sol_s((5.35,5.15),25,.86,lambda x,y:abs(x)<1. and y<-3.8,56,[(-3.4,-.6,1.7),(3.5,.2,1.5),(0,-3.9,1.2),(-2.7,-3.0,.7)])
# ======== le moulin à eau
def roue_a(p,r=1.28,l=.50):
    """la roue à aubes (axe le long de Y) : deux couronnes, huit rais, les augets, l'arbre"""
    O=[]; n=14; q=lambda i,R,y=0.:V((R*cos(tau*i/n),y,R*sin(tau*i/n)))
    for y in(-l/2,l/2): O+=madriers('jante',[(q(i-.04,r*.90,y),q(i+1.04,r*.90,y),.075,.19,tuple(q(i+.5,1.))) for i in range(n)],X.boisb,.012)+madriers('rais',[(q(i*1.75,.10,y),q(i*1.75,r*.92,y),.10,.07,(0,1,0)) for i in range(8)],X.boiss,.012)
    O+=madriers('aube',[(q(i+.5,r*1.03,-l/2-.03),q(i+.5,r*1.03,l/2+.03),.05,.36,tuple(q(i+.62,1.))) for i in range(n)],X.boisb,.010)+troncs_('arbre',[((0,-l/2-.36,0),(0,l/2+.75,0),.13,.13)],X.boiss,X.bout)+[tube('frette',[(.15*cos(tau*i/14),y,.15*sin(tau*i/14)) for i in range(14)],.024,X.fer,True,1) for y in(-l/2-.28,-l/2-.12)]
    return ici(O,p)
def mare(C,g=0,pierres=.16):
    """une pièce d'eau bordée de pierres : le contour (x, y)"""
    n=len(C); c=np.mean(C,axis=0); O=[objet('eau',[(x,y,.035) for x,y in C]+[(c[0],c[1],.035)],[(i,(i+1)%n,n) for i in range(n)],X.eau_s,True)]; r=np.random.default_rng(90+g); B=[]
    for i in range(n):
        a,b=np.array(C[i]),np.array(C[(i+1)%n]); m=max(1,round(np.linalg.norm(b-a)/(pierres*1.5)))
        for k in range(m): q=a+(b-a)*(k+.5)/m; z=pierres*float(r.uniform(.6,1.25)); B.append(((q[0]+float(r.normal())*.03,q[1]+float(r.normal())*.03,z*.3),(z*1.05,z*.8,z*.65),float(r.uniform(0,3))))
    return O+blocs('galets',B,X.roche,.7,.14,3,.008)
def nappe_eau(P,l,nom='chute'):
    """une nappe d'eau qui tombe : P, le fil (x, y, z) ; l : la largeur, le long de Y"""
    n=len(P); return [objet(nom,[(x+.012*sin(j*2.1+i),y+(j/5-.5)*l,z+.015*sin(j*1.7+i*.8)) for i,(x,y,z) in enumerate(P) for j in range(6)],[(6*i+j,6*i+j+1,6*i+7+j,6*i+6+j) for i in range(n-1) for j in range(5)],X.eau,True)]
def moulin():
    """le moulin à eau : la chaumière sur son soubassement de pierre, la grande roue au soleil, l'aqueduc de bois, le bief ; les balles de riz, le mortier"""
    graine(1616); toile_(); sables(); x0,x1,y0,y1,zp,zt=-1.75,1.95,.55,2.55,.55,2.62; O=socle_pente(x0-.12,x1+.12,y0-.12,y1+.12,zp,.14,.34)+salle_s(x0,x1,y0,y1,zp+.02,zt,'bbdf','fb','bfb','pp')
    O+=toit_chaume(x0-.48,x1+.52,y0-.46,y1+.46,zt-.05,1.62,.44,1.12,.36)+ici(marches_s(.85,3,zp,.22,joues=False),((x0+x1)/2+(x1-x0)*.125,y0-.14,0))
    # la roue, son bief et son aqueduc
    xr,yr,zr=-1.30,-.10,1.30; O+=roue_a((xr,yr,zr),1.26,.52)+madriers('palier',[((xr+s*.55,yr-.60,.0),(xr+s*.10,yr-.60,zr-.08),.12,.12) for s in(-1,1)]+[((xr-.26,yr-.60,zr-.14),(xr+.26,yr-.60,zr-.14),.16,.12),((xr-.36,yr-.60,.52),(xr+.36,yr-.60,.52),.09,.09)],X.boiss,.012)+blocs('palier',[((xr+s*.56,yr-.60,.06),(.17,.15,.10),0) for s in(-1,1)],X.taillee,.24,.05)
    za=zr+1.42; A,B=(-3.45,yr,za+.14),(xr-.30,yr,za); O+=madriers('auge_a',[((A[0],yr+s*.22,A[2]+.10),(B[0],yr+s*.22,B[2]+.10),.05,.24) for s in(-1,1)]+[((A[0],yr,A[2]),(B[0],yr,B[2]),.42,.05)],X.boiss,.010)+[objet('eau',[(A[0],yr-.19,A[2]+.13),(A[0],yr+.19,A[2]+.13),(B[0],yr+.19,B[2]+.13),(B[0],yr-.19,B[2]+.13)],[(3,2,1,0)],X.eau_s,False)]
    O+=madriers('pile_a',[((x+s*.02,yr+s*.42,0),(x,yr+s*.24,za+.02),.09,.09) for x in(-3.25,-2.45) for s in(-1,1)]+[((x,yr-.36,za-.02),(x,yr+.36,za-.02),.09,.09) for x in(-3.25,-2.45)]+[((x,yr-.34,za*.52),(x,yr+.34,za*.52),.07,.07) for x in(-3.25,-2.45)],X.boisf,.010)
    O+=nappe_eau([(B[0]-.02,yr,B[2]+.12),(B[0]+.12,yr,B[2]+.08),(B[0]+.22,yr,B[2]-.08),(B[0]+.25,yr,B[2]-.24)],.34)+nappe_eau([(xr-1.22,yr,zr+.10),(xr-1.32,yr,zr-.35),(xr-1.28,yr,zr-.85),(xr-1.05,yr,.10)],.40)
    O+=mare([(-2.85,-.55),(-2.75,.32),(-1.9,.42),(-.75,.38),(-.10,.25),(-.02,-.62),(-.75,-.95),(-1.25,-1.15),(-2.0,-1.0)],1,.17)+ruisseau([(-1.35,-.95),(-1.55,-1.75),(-2.15,-2.45),(-2.55,-3.25)],.80,3)+boules([((xr+U(-.75,.55),yr+U(-.35,.35),.045),U(.03,.065)) for _ in range(34)],X.lin,1)
    # la cour : riz, mortier, van
    O+=tawara((2.45,-.70,0),3,-.10,.215,.58)+[rond('mortier',(1.35,-1.75,0),[(.24,0),(.26,.06),(.20,.14),(.21,.24),(.33,.46),(.34,.52),(.27,.52),(.10,.36),(.001,.34)],X.tronc,20)]+[rond('riz',(1.35,-1.75,.40),[(.21,0),(.14,.06),(.001,.09)],X.papier,16)]+ici(penche(troncs_('pilon',[((0,0,-.2),(0,0,.85),.030,.030)],X.boisb,X.boisb,9)+troncs_('tete_p',[((0,0,-.30),(0,0,.05),.085,.095)],X.tronc,X.bout,12),(0,0,0),'Y',.30),(1.38,-1.75,.72))+sacs_b([(.55,-.35,0,.46),(.95,-.12,0,.42)])
    O+=[rond('van',(2.25,-1.95,.04),[(.0,.0),(.36,.0),(.42,.07),(.40,.07),(.34,.025),(.0,.025)],X.chaume,22),rond('riz',(2.25,-1.95,.06),[(.24,0),(.12,.05),(.001,.07)],X.papier,14)]+nobori((3.25,-.05,0),2.8,.54,1.75,0,1,1)+ici(oriflamme(.56,1.30,.09,True,2,3),(x1+.09,(y0+y1)/2+.5,zt-.42),G)+lanterne_c((x1-.05,y0-.36,zt-.10),.95,.05,3)
    O+=au_dos(78,lambda:ici(oriflamme(.56,1.30,.09,True,3,3),(.1,y1+.09,zt-.45),pi)+rochers_s([(.7,3.25,.26),(-1.6,3.2,.24)],61)+buisson_s((1.6,3.2,0),.42)+buisson_s((-.6,3.3,0),.40,X.feuil2)+tas_buches((2.35,1.55,0),G,.5,4,.085)+ici([rond('meule_m',(0,0,0),[(.07,0),(.50,0),(.52,.03),(.52,.17),(.50,.20),(.07,.20)],X.taillee,28)],(-2.45,2.2,0)))
    O+=cerisier((-2.75,1.95,0),3.0,19,.88)+lanterne_p((.25,-2.55,0),.95)+rochers_s([(-3.25,-1.15,.30),(3.25,.55,.28),(-1.45,-3.15,.20),(2.85,-2.55,.22),(-3.35,.75,.30)],62,.8)+buisson_s((-3.05,-2.05,0),.36)+fougere((-.65,-1.75,0),.42)+buisson_s((1.35,-2.85,0),.34)+fougere((3.35,-.45,0),.40)
    O+=pas_japonais([(.78,-1.05),(.62,-1.45,.9),(.85,-1.95),(.95,-2.45,1.1),(.70,-2.95)],.22)
    return O+sol_s((3.72,3.52),26,.86,lambda x,y:abs(x-.8)<.4 and y<-2.6,40,[(-2.6,1.0,.7),(-2.3,-2.2,.5),(1.9,-2.3,.7)])
# ======== les camps
def pin(p,h=1.6,g=0,a=0.):
    """un pin tordu, ses nuages d'aiguilles"""
    r=np.random.default_rng(900+g); s=h/1.6; T=[(0,0,-.05),(.10*s,.02,.40*s),(-.06*s,.04,.80*s),(.14*s,.0,1.15*s),(.06*s,.0,1.45*s)]; O=[tube('tronc_c',T,lambda q:s*(.085-.055*q),X.ecorce,res=3)]; c=[];R=[]
    for z,x,y,l in((.72,-.48,.05,.26),(.92,.50,-.10,.27),(1.12,-.32,-.22,.24),(1.22,.42,.22,.24),(1.50,.08,.0,.28)):
        b=(x*s,y*s,z*s); O.append(tube('ram_c',[(T[2][0] if z<1. else T[3][0],0,(z-.14)*s),(x*s*.5,y*s*.5,(z-.02)*s),b],lambda u:s*(.030-.018*u),X.ecorce,res=2)); c+=[b]+[(b[0]+l*s*.62*cos(t),b[1]+l*s*.62*sin(t),b[2]+float(r.uniform(-.03,.04))*s) for t in r.uniform(0,tau,4)]; R+=[l*s*.62]+[l*s*.44]*4
    return ici(O+[houppe(c,R,X.pin_s,.050,2600/s,.55,.95,.35)],p,a)
def grumes(p,a=0.,l=1.9,n=3,r=.20,mat=None):
    """des grumes de cèdre en pile, calées"""
    return pile_troncs(p,a,l,n,r)
def fagot_bambou(p,a=0.,l=2.4,n=5):
    """des cannes de bambou couchées, liées de corde"""
    return ici(troncs_('canne_t',[((-l/2+U(-.12,.12),(i-(n-1-z)/2)*.125,.075+z*.105),(l/2+U(-.12,.12),(i-(n-1-z)/2)*.125,.075+z*.105),.060,.053) for z in range(3) for i in range(n-z)],X.bambou,X.bambouv,10,.02)+[o for x in(-l*.30,l*.30) for o in liens((x,0,.17),.30,3,(1,0,0),.018)],p,a)
def camp_bucherons():
    """le camp des bûcherons : l'appentis de bardeaux, les bûches rangées, le chevalet et la grande scie, la bille et sa hache, les cannes de bambou"""
    graine(1617); B2.acier(); toile_(); sables(); x0,x1,y0,y1,zt=-2.15,1.05,1.05,2.75,2.35; O=blocs('des',[((x,y,.08),(.17,.17,.12),0) for x in(x0,(x0+x1)/2,x1) for y in(y0,y1)],X.taillee,.24,.05)+madriers('poteau',[((x,y,.15),(x,y,zt),.15,.15) for x in(x0,(x0+x1)/2,x1) for y in(y0,y1)]+[((x0-.35,y,zt),(x1+.35,y,zt),.14,.17) for y in(y0,y1)]+[((x,y0-.25,zt-.02),(x,y1+.25,zt-.02),.13,.15) for x in(x0,(x0+x1)/2,x1)]+[((x+k*.04,y0,zt-.48),(x+k*.40,y0,zt-.08),.08,.08) for x in(x0,(x0+x1)/2,x1) for k in(-1,1) if x0<=x+k*.3<=x1],X.boiss,.013)
    O+=toit_planches(x0-.45,x1+.45,y0-.55,y1+.45,zt+.12,1.12,3)+bardage(x0,x1,.10,zt-.1,y1-.02,.20,X.boisf,.05)+ici(bardage(-.85,.85,.10,zt*.62,0,.20,X.boisf,.05),(x0,(y0+y1)/2,0),-G)+[boite('ombre',x0+.1,x1-.1,y1-.10,y1-.06,.1,zt,X.boisf,0)]
    O+=[o for i in range(7) for z in range(6) for o in troncs_('buche',[((x0+.25+.23*i+(z%2)*.10,1.75,.13+.205*z),(x0+.25+.23*i+(z%2)*.10,2.45,.13+.205*z),.108,.100)],X.tronc,X.bout,9)]+ici(rideau(1.35,.40,3),((x0+x1)/2+.80,y0-.10,zt-.14))+lanterne_c((x0+.30,y0-.12,zt-.10),1.0,.05,4)
    O+=grumes((2.20,.65,0),.03,2.3,4,.215)+ici([o for k in(-1,1) for o in madriers('chevalet',[((k*.62,-.38,0),(k*.62,.30,1.02),.11,.10),((k*.62,.38,0),(k*.62,-.30,1.02),.11,.10)],X.boisb,.014)]+troncs_('grume',[((-1.20,0,.86),(1.10,0,.86),.215,.195)],X.tronc,X.bout,14),(-1.35,-.95,0),.12)
    # la grande scie, prise dans la grume
    n=16; vs=[(-.52+1.04*i/n,0,(-.30-.05*sin(pi*i/n)-(.035 if i%2 else 0))) for i in range(n+1)]+[(.52,0,.02),(-.52,0,.02)]; O+=ici([objet('scie_s',vs,[tuple(range(len(vs)))],B2.acier(),False)]+troncs_('manche',[((s*.52,0,-.12),(s*.56,0,.26),.034,.030) for s in(-1,1)],X.boisb,X.boisb,8),(-1.20,-.93,1.27),.12+G)
    O+=troncs_('billot',[((.72,-1.70,0),(.72,-1.70,.50),.34,.31)],X.tronc,X.bout,16)+ici(penche(ici(hache_b(1.15,1.0),(0,0,-1.02)),(0,0,0),'Y',2.05),(.72,-1.70,.68),.6)+[o for x,y,t in((1.30,-1.30,.3),(1.40,-1.90,1.2),(.30,-2.25,2.2),(1.00,-2.35,2.9)) for o in troncs_('buche',[((x-.22*cos(t),y-.22*sin(t),.095),(x+.22*cos(t),y+.22*sin(t),.095),.10,.095)],X.tronc,X.bout,8)]
    O+=fagot_bambou((-1.35,-2.55,0),.10,2.0)+copeaux(-2.2,1.6,-2.1,-.5,44)+troncs_('souche',[((2.45,-2.05,0),(2.45,-2.05,.34),.30,.26)],X.tronc,X.bout,13)+nobori((-2.95,-1.05,0),2.8,.54,1.75,0,-1,1)+nobori((2.95,-1.35,0),2.6,.52,1.6,0,1,2)
    O+=bambous((-2.85,1.45,0),11,3.3,5,.42)+bambous((2.55,2.35,0),8,2.7,6,.34)+au_dos(79,lambda:ici(oriflamme(.56,1.30,.09,True,3,3),((x0+x1)/2,y1+.08,zt-.18),pi)+fagot_bambou((-.45,3.25,0),0,2.0)+rochers_s([(1.55,3.1,.26),(-1.85,3.25,.24)],71)+buisson_s((.95,3.25,0),.38))
    O+=rochers_s([(-3.25,-.25,.28),(3.35,-.15,.24),(1.85,-2.95,.22),(-2.65,-2.35,.24)],72)+buisson_s((-3.15,.55,0),.38)+buisson_s((-.35,-3.15,0),.32,X.feuil2)+fougere((3.25,.75,0),.40)+fougere((2.95,-2.55,0),.38)+lanterne_p((.15,-3.05,0),.80)
    q=terre_battue(autour(2.55,1.75,.25,8),.84,X.boue,z=.012); [setattr(o,'location',(-.1,-1.05,0)) for o in q]; O+=q
    return O+sol_s((3.72,3.52),27,.86,lambda x,y:False,40,[(-2.3,-1.7,.4),(2.0,-2.6,.3)])
def filon(p,i): return pepite_(p,i)
def camp_mineurs():
    """la mine : la galerie étayée s'ouvre dans le rocher sous un auvent de tuiles ; les rails, le wagonnet, le tas de minerai d'or, les pics"""
    graine(1618); B2.acier(); sables(); c=.30; yf=.0; O=rocher_mine([(.95,2.15,1.55,1.0,2.45),(-1.05,2.35,1.30,.55,2.15),(2.45,1.75,1.15,.55,1.85),(.10,2.55,1.35,1.5,3.05),(1.75,2.75,1.15,1.25,2.65),(-2.05,1.55,.80,.25,1.15),(2.75,.55,.75,.25,1.05),(-1.35,1.05,.62,.30,1.35),(1.95,.70,.70,.35,1.45),(.30,1.34,1.05,1.55,.95),(-.86,.98,.56,.85,1.25),(1.46,.98,.56,.85,1.25)],8)
    O+=[boite('nuit',c-.75,c+.75,yf+.40,yf+.46,0,1.95,X.noir,0),boite('masse',c-1.02,c+1.02,yf+.46,yf+1.4,0,2.05,X.joint,0)]+madriers('etai',[((c+s*.84,yf+y,0),(c+s*.74,yf+y,1.95),.20,.20) for s in(-1,1) for y in(-.30,.28)]+[((c-1.12,yf+y,2.03),(c+1.12,yf+y,2.03),.20,.22) for y in(-.30,.28)]+[((c+s*.72,yf-.30,1.45),(c+s*.32,yf-.30,1.95),.11,.11) for s in(-1,1)]+[((c+s*.92,yf-.95,2.10),(c+s*.92,yf+.55,2.10),.13,.14) for s in(-1,1)],X.boiss,.018)+[o for s in(-1,1) for z in np.linspace(.2,1.7,5) for o in madriers('blinde',[((c+s*.90,yf-.28,z),(c+s*.90,yf+.5,z),.06,.30,(1,0,0))],X.boisf,.01)]
    O+=ferrure([(c+s*1.14,yf-.30,2.03) for s in(-1,1)],.085)+ici(toit_s(-.55,1.10,-1.28,1.28,0,.78,'pignon',rel=.14,st=style(pas=.17,rang=.26,larg=.15,haut_=.11,hafuh=.13,chevp=.24),R=.8,pignon=lambda l,h:medaillon((0,0,h*.34),.13)),(c,yf-.02,2.16),-G)+volute((c,yf-1.10,3.10),(0,-1),.62)
    O+=[o for s in(-1,1) for o in lanterne_c((c+s*1.02,yf-.95,2.02),1.0,.05,5)]+feu_lueur((c,yf+.1,1.0),8,.12,(1.,.58,.24))
    O+=[tube('railm',[(c+k*.30,yf+.35,.09),(c+k*.30-.03,-1.0,.09),(c+k*.30-.25,-2.55,.09)],.030,X.fer,res=2) for k in(-1,1)]+madriers('traverse',[((c-.52-.07*i,yf+.1-.40*i,.035),(c+.52-.07*i,yf+.1-.40*i,.035),.14,.06) for i in range(7)],X.boisf,.012)
    mi=[roc((U(-.28,.28),U(-.42,.42),.68+U(0,.12)),(U(.12,.18),)*3,800+i,X.roche) for i in range(12)]+[filon((U(-.30,.30),U(-.42,.42),.86+U(0,.10)),i) for i in range(26)]; O+=wagon_b((.10,-1.75,.05),-.10,mi)
    O+=[roc((-1.95+U(-.5,.5),-1.05+U(-.4,.4),.12),(U(.17,.27),)*3,820+i,X.roche) for i in range(9)]+[roc((-1.95+U(-.28,.28),-1.05+U(-.22,.22),.34),(U(.15,.22),)*3,840+i,X.roche) for i in range(5)]+[filon((-1.95+U(-.42,.42),-1.05+U(-.34,.34),U(.32,.52)),40+i) for i in range(26)]
    O+=[o for x,y,t,q in((1.75,-.62,.1,-.20),(2.08,-.60,-.2,-.24)) for o in ici(penche(pioche_b(1.35),(0,0,0),'X',q),(x,y,.0),t)]+ici([rond('hotte',(0,0,0),[(.20,0),(.27,.10),(.33,.42),(.35,.50),(.31,.50),(.24,.38),(.001,.36)],X.chaume,18)]+[tube('jonc',[(r_*cos(tau*i/18),r_*sin(tau*i/18),z) for i in range(18)],.016,X.chanvre,True,1) for r_,z in((.275,.12),(.31,.30),(.35,.50))]+[filon((U(-.20,.20),U(-.20,.20),.46),70+i) for i in range(14)],(1.42,-1.95,0))+tonneau_b((2.85,-.95,0),.23,.56)
    O+=nobori((-2.85,-.05,0),2.8,.54,1.75,0,-1,1)+nobori((2.75,-2.15,0),2.5,.52,1.55,0,1,2)+pin((-1.35,2.25,2.45),1.35,1)+pin((2.45,1.75,2.25),1.15,2,1.)+cerisier((-3.0,1.85,0),2.5,21,.80,nb=34)+[o for x,y,z in((.4,2.3,3.3),(1.6,2.6,3.7),(-1.9,1.6,1.3),(2.7,.7,1.2)) for o in buisson_s((x,y,z),.30,X.feuil2)]
    O+=au_dos(80,lambda:rochers_s([(-.4,3.35,.34),(1.4,3.45,.30)],73)+buisson_s((.5,3.5,0),.40)+buisson_s((-1.5,3.35,0),.38,X.feuil2)+fougere((2.6,3.0,0),.4))
    O+=rochers_s([(-3.25,-1.0,.28),(3.35,-.25,.26),(1.35,-3.0,.20),(-2.35,-2.35,.24)],74)+buisson_s((-1.15,-2.75,0),.34)+fougere((-3.05,-1.75,0),.40)+fougere((3.2,-1.55,0),.38)+lanterne_p((-.85,-2.15,0),.85)
    q=terre_battue(autour(2.35,1.55,.25,9),.84,X.boue,z=.012); [setattr(o,'location',(-.2,-1.15,0)) for o in q]; O+=q
    return O+sol_s((3.72,3.52),28,.86,lambda x,y:False,40,[(-2.7,.6,.7),(-2.0,-2.2,.3)])
# ======== la ferme et la rizière
def kakashi(p,a=0.):
    """l'épouvantail : une croix de bambou, une veste du camp, le grand chapeau de jonc"""
    f0=U(0,6); O=troncs_('pieu',[((0,0,0),(0,0,1.75),.045,.040),((-.62,0,1.26),(.62,0,1.30),.034,.030)],X.bambou,X.bambouv,9)
    for y,k in((-.06,1),(.06,-1)): O.append(etoffe('veste',lambda u,v,y=y,k=k:((u-.5)*(1.02-.42*min(1,v*2.4)+.16*v),y*(1+.6*sin(pi*u))-k*.03*sin(u*12+f0)*v,1.36-.78*v),16,10,X.drap,.018))
    O+=[amas('col',[((s*.05,-.12,1.20),(.018,.012,.17),0) for s in(-1,1)],X.papier,.004),tube('ceinture',[(.19*cos(tau*i/16),.13*sin(tau*i/16),.98) for i in range(16)],.030,X.cordr,True,2),rond('paille',(0,0,1.40),[(.06,0),(.12,.05),(.135,.15),(.08,.25)],X.chaume,14),rond('chapeau_j',(0,0,1.56),[(.40,0),(.41,.012),(.22,.14),(.04,.25),(.001,.255)],X.chaume,24)]+[tube('jonc',[(r*cos(tau*i/24),r*sin(tau*i/24),z) for i in range(24)],.011,X.chanvre,True,1) for r,z in((.405,1.568),(.255,1.68),(.13,1.755))]
    return ici(O+B2.gerbe_((0,0,.62),[(.10,0),(.13,.10),(.13,.16)],60,.22,mat=X.chaume),p,a)
def hasa(p,l=1.9,a=0.,n=9):
    """les gerbes de riz qui sèchent, à cheval sur leur perche"""
    O=troncs_('hasa',[((k*l/2,-.30,0),(k*l/2,.06,1.12),.034,.030) for k in(-1,1)]+[((k*l/2,.30,0),(k*l/2,-.06,1.12),.034,.030) for k in(-1,1)]+[((-l/2-.18,0,1.02),(l/2+.18,0,1.02),.036,.032)],X.bambou,X.bambouv,9); g=hasard(); vs=[];fs=[]
    for i in range(n):
        x=-l/2+.12+(l-.24)*(i+.5)/n
        for s in(-1,1):
            for _ in range(46): d=float(g.normal())*.045; y=s*float(g.uniform(.04,.10)); L_=float(g.uniform(.45,.66)); k=len(vs); e=.010; q0=V((x+d*.35,y*.3,1.06)); q1=V((x+d*1.6,y+s*float(g.uniform(.03,.16)),1.06-L_)); vs+=[q0-V((e,0,0)),q0+V((e,0,0)),q1+V((e*1.6,0,0)),q1-V((e*1.6,0,0))]; fs.append((k,k+1,k+2,k+3))
    return ici(O+[objet('gerbe_h',vs,fs,X.rizo,False)],p,a)
def ferme(etape=3):
    """la ferme : la rizière en deux planches bordées de diguettes, l'eau, le riz (vert, puis blond), la grange de chaume, l'épouvantail au chapeau de jonc ; etape 0 à 2 : le champ qui pousse"""
    graine(1619); B2.cultures(); toile_(); sables(); s=2.62; al=-.35; O=[boite('lab',-s,s,-s,s,-.02,.03,X.boue,0)]; g=hasard()
    # la terre labourée, et l'eau par-dessus dès que le riz est repiqué
    B=[(-s+.16,al-.22,-s+.16,s-.16),(al+.22,s-.16,-s+.16,.30)]; B+=[(al+.22,s-.16,.62,s-.16)] if etape==0 else []
    for x0,x1,y0,y1 in B:
        if etape==0: x0,x1,y0,y1=x0-.13,x1+.13,y0-.13,y1+.13
        nx,ny=max(6,int((x1-x0)/.12)),max(6,int((y1-y0)/.07)); vs=[(x0+(x1-x0)*i/nx,y0+(y1-y0)*j/ny,.035+(.055*min(1,.25+min(i,nx-i)*(x1-x0)/nx/.45) if etape==0 else .010)*(1+sin((y0+(y1-y0)*j/ny)*tau/.36))+.016*float(g.normal())) for j in range(ny+1) for i in range(nx+1)]; O.append(objet('planchet',vs,[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)],X.boue,True))
        if etape: O.append(objet('eau',[(x0-.06,y0-.06,.105),(x1+.06,y0-.06,.105),(x1+.06,y1+.06,.105),(x0-.06,y1+.06,.105)],[(0,1,2,3)],X.eau_r,False))
        if etape:
            mur_=etape==3 and x0<al; h={1:.17,2:.40,3:.62 if mur_ else .40}[etape]; pas={1:.27,2:.20,3:.135 if mur_ else .20}[etape]; P=[(float(x)+U(-.02,.02),float(y)+U(-.02,.02),.06) for x in np.arange(x0+.10,x1-.04,pas) for y in np.arange(y0+.10,y1-.04,pas*.95)]
            if etape==3 and x0>al: P=[q for q in P if q[1]<-1.05 or q[0]>1.2]
            O+=orge_b(P,h,X.rizo if mur_ else X.rizv,mur_,{1:5,2:8,3:8}[etape])
    # les diguettes : bourrelets de terre herbue, quelques pierres
    D_=[((-s,-s),(s,-s)),((s,-s),(s,s)),((s,s),(-s,s)),((-s,s),(-s,-s)),((al,-s),(al,s if etape==0 else .45)),((al,.46),(s,.46))]
    for a,b in D_: a,b=V((*a,0)),V((*b,0)); m=max(3,round((b-a).length/.30)); O.append(balaye('diguette',[a.lerp(b,i/m)+Z*(.06+.015*sin(i*1.7+a.x)) for i in range(m+1)],[(-.23,-.10),(.23,-.10),(.155,.050),(.05,.080),(-.05,.080),(-.155,.050)],X.mousse,lisse=True))
    O+=verdure([(q[0]+U(-.06,.06),q[1]+U(-.06,.06)) for a,b in D_ for t in np.arange(.04,1,.07) for q in[(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)]],.09,.17)
    if etape==0: O+=[x for x in __import__('chantier').piquets([(-s*.98,-s*.98),(s*.98,-s*.98),(s*.98,s*.98),(-s*.98,s*.98)])]
    q=s+.24; O+=palissade([(al-.62,-q),(-q,-q),(-q,q),(-.95,q)],.50,.19)+palissade([(al+.62,-q),(q,-q),(q,.62)],.50,.19)
    if etape:
        x0,x1,y0,y1,zp,zt=.15,2.30,1.15,2.45,.20,1.72; O+=blocs('des',[((x,y,.10),(.13,.13,.12),0) for x in(x0,(x0+x1)/2,x1) for y in(y0,y1)],X.taillee,.24,.05)+[boite('aire',x0-.35,x1+.32,y0-.45,y1+.2,.0,.10,X.mousse,.04)]+salle_s(x0,x1,y0,y1,zp,zt,'pob','bf','pp','bp',e=.11,plein=False)+[boite('ombre',x0+.08,x1-.08,y1-.10,y1-.06,zp,zt,X.boisf,0),boite('solg',x0,x1,y0,y1,zp-.05,zp+.02,X.boisb,0)]
        O+=toit_chaume(x0-.36,x1+.38,y0-.40,y1+.36,zt-.03,1.18,.44,.82,.30)+tawara(((x0+x1)/2+.02,y0+.45,zp+.02),2,0,.17,.44)+ici(oriflamme(.50,1.10,.09,True,4,3),(x1+.08,(y0+y1)/2,zt-.20),G)+au_dos(81,lambda:ici(oriflamme(.50,1.10,.09,True,5,3),((x0+x1)/2,y1+.08,zt-.22),pi)+tas_buches((x0-.25,y1-.35,0),-G,.4,4,.075))
        O+=kakashi((1.05,-.62,.05),.22)+ici([rond('hotte',(0,0,0),[(.15,0),(.20,.08),(.25,.32),(.26,.38),(.23,.38),(.18,.28),(.001,.26)],X.chaume,16)],(-.05,1.02,.10))+baquet((2.45,.78,.08),.20,.30)
        if etape==3: O+=hasa((.98,-1.62,.05),1.55,.05,8)+nobori((-s-.30,s-.05,0),2.6,.52,1.6,0,1,95)+tawara((-1.65,-3.25,0),2,.06,.19,.50)+lanterne_p((1.75,-3.30,0),.80)+cerisier((-2.95,-.25,0),2.2,22,.72,nb=30)
    O+=rochers_s([(-3.35,1.2,.20),(3.30,-.8,.18),(-1.2,-3.45,.15),(3.1,2.4,.24)],75)+buisson_s((3.2,1.2,0),.32)+fougere((-3.25,-1.75,0),.36)+fougere((.55,-3.35,0),.34)
    O+=pas_japonais([(al,-2.95,.9),(al+.05,-3.35)],.20)
    return O+sol_s((3.80,3.60),29,.86,lambda x,y:abs(x-al)<.4 and y<-2.8,44,[(-2.9,-1.2,.4)] if etape==3 else ())
SB.PLANS_SAM|={'camp-bucherons':(avec(camp_bucherons),*P2),'camp-mineurs':(avec(camp_mineurs),*P2),'ferme':(avec(ferme),*P2),**{f'champ-{e}':(avec(ferme,etape=e),*P2) for e in range(3)}}
SB.PLANS_SAM|={'caserne':(avec(caserne),17.0,16.0,7.2,10.4),'archerie':(avec(archerie),*P3),'ecurie':(avec(ecurie),*P3),'atelier-siege':(avec(atelier_siege),17.0,16.0,7.2,10.4),'temple':(avec(temple),17.4,16.2,7.4,10.6),'moulin':(avec(moulin),*P2)}
# ======== les chantiers
def echafaud(x0,x1,y,h,n=3,sens=-1):
    """l'échafaud de bambou lié à la corde, devant un mur (y) : deux files de perches, un plancher à h, un garde-corps, une croix"""
    X_=np.linspace(x0,x1,n); y1=y+sens*.98; B=[((x+U(-.03,.03),yy,-.04),(x,yy,h+(U(.75,1.0) if yy==y1 else U(.35,.5))),.050,.042) for x in X_ for yy in(y+sens*.16,y1)]+[((x,y+sens*.02,h),(x,y1+sens*.18,h),.042,.038) for x in X_]+[((x0-.22,yy,z),(x1+.22,yy,z),.042,.038) for yy,z in((y+sens*.16,h-.06),(y1,h-.06),(y1,h+.55),(y1,h*.48))]
    B+=[((x0,y1+sens*.06,.18),(X_[1],y1+sens*.06,h+.40),.036,.032)]
    return troncs_('ech_t',B,X.bambou,X.bambouv,9,.02)+madriers('plk',[((x0-.26+U(-.07,.07),y+sens*(.26+.20*i),h+.055),(x1+.24+U(-.07,.07),y+sens*(.26+.20*i),h+.055),.185,.045) for i in range(4)],X.boisb,.008)+[o for x in X_ for yy in(y+sens*.16,y1) for z in((h,h*.48) if yy==y1 else (h,)) for o in liens((x,yy,z-.04),.075,3,e=.017)]
def chantier_s(c,etape):
    """on bâtit en bois : le terrain purifié (quatre bambous, la corde sacrée), le solin et les dés ; la charpente levée sous l'échafaud de bambou ; les murs blancs et les tuiles qui montent"""
    graine(1701+etape+int(c*10)); random.seed(1701+etape); toile_(); B2.acier(); sables(); g=c>3; a=c; k=c/3.55; r=5.30 if g else 3.62; L_,w,cy=(2.95,1.62,.95) if g else (1.86,1.10,.55); h,f=(2.35,1.55) if g else (1.72,1.08); so=.42 if g else .30; x0,x1,y0,y1=-L_,L_,cy-w,cy+w; nt=4 if g else 3; zp,zt=so,so+h; O=[]
    q=terre_battue(autour(L_+.75,w+.85,.22,31+etape),.86,X.boue,z=.012); [setattr(o,'location',(0,cy-.22,0)) for o in q]; O+=q
    XP=[x0+(x1-x0)*i/nt for i in range(nt+1)]
    if etape==0:
        # le solin commencé : deux côtés montés, une amorce ; les dés de pierre déjà d'aplomb
        O+=blocs('solin',[((x0+(x1-x0)*(i+.5)/n,y1,.13+.22*z),((x1-x0)/n/2-.012,.19,.115),U(-.04,.04)) for n in(round(2*L_/.50),) for z in range(2 if g else 1) for i in range(n-(z*4))],X.pierre,.42,.14)+blocs('solin',[((x1,y0+(y1-y0)*(i+.5)/n,.13+.22*z),(.19,(y1-y0)/n/2-.012,.115),U(-.04,.04)) for n in(round(2*w/.50),) for z in range(2 if g else 1) for i in range(z*2,n)],X.pierre,.42,.14)+blocs('solin',[((x0+.25+.50*i,y0,.13),(.24,.19,.12),U(-.05,.05)) for i in range(3 if g else 2)],X.pierre,.42,.14)
        O+=blocs('des',[((x,cy,.09),(.20*k+.03,.20*k+.03,.12),0) for x in XP[1:-1]]+[((x0,y,.09),(.20*k+.03,.20*k+.03,.12),0) for y in(cy,)],X.taillee,.24,.05)
        # la terre purifiée : quatre bambous verts, la corde et ses papiers
        e=.46; C=[(x0-e,y0-e),(x1+e,y0-e),(x1+e,y1+e),(x0-e,y1+e)]; hb=1.65*k+.25; O+=[o for i,(x,y) in enumerate(C) for o in bambous((x,y,0),1,hb*1.55,60+i,.01)]+troncs_('mat_b',[((x,y,0),(x,y,hb),.040,.034) for x,y in C],X.bambouv,X.bambou,9,.02)
        for i in range(4):
            A,B=V((*C[i],hb*.80)),V((*C[(i+1)%4],hb*.80)); n=max(4,round((B-A).length/.55)); P=lambda t,A=A,B=B:A.lerp(B,t)-Z*.20*sin(pi*t); u=(B-A).normalized(); O.append(tube('corde_j',[P(t) for t in np.linspace(0,1,14)],.026,X.chanvre,res=2))
            for j in range(1,n): q_=P(j/n); O.append(objet('papier_z',[q_+u*(.05*x)+Z*z for x,z in((-1,0),(1,0),(1,-.10),(2.2,-.13),(2.2,-.27),(0,-.24),(0,-.13),(-1,-.10))],[(0,1,2,3,4,5,6,7)],X.papier,False))
        O+=ici(madriers('autel',[((-.40,0,.62),(.40,0,.62),.34,.05),((-.32,0,0),(-.32,0,.6),.07,.28),((.32,0,0),(.32,0,.6),.07,.28)],X.boisb,.01)+[rond('sake',(-.22,0,.645),[(.06,0),(.085,.07),(.05,.17),(.025,.20),(.028,.25),(.001,.25)],X.papier,12),rond('sake',(.22,0,.645),[(.06,0),(.085,.07),(.05,.17),(.025,.20),(.028,.25),(.001,.25)],X.papier,12),rond('coupe_r',(0,0,.645),[(.05,0),(.04,.04),(.12,.09),(.10,.09),(.001,.05)],X.laquer,14)],(x0*.25,cy-.10,0),.0,k)
        O+=grumes((-a*.62,-a*.80,0),G-.06,2.0*k+.15,4 if g else 3,.19*k+.02)
        O+=[rond('motte',(x*a,y*a,-.03),[(.62*k,0),(.50*k,.16*k),(.26*k,.32*k),(.001,.38*k)],X.boue,14) for x,y in((-1.18,.12),(1.20,.34))]
    else:
        O+=solin(x0-.16,x1+.16,y0-.16,y1+.16,so)+[boite('aire',x0-.10,x1+.10,y0-.10,y1+.10,so-.10,so+.02,X.boisb,0)]
        e=.17 if g else .14; P={(x,y) for x in XP for y in(y0,y1)}|{(x,cy) for x in(x0,x1)}
        O+=madriers('poteau',[((x,y,zp),(x,y,zt),e,e) for x,y in sorted(P)]+[((x0-.24,y,zt-.03),(x1+.24,y,zt-.03),e*1.05,e*1.2) for y in(y0,y1)]+[((x,y0-.24,zt+.07),(x,y1+.24,zt+.07),e,e*1.25) if etape==1 else ((x,y0,zt-.12),(x,y1,zt-.12),e,e*1.2) for x in XP]+[((x0-.05,y,zp+.05),(x1+.05,y,zp+.05),e*1.05,.12) for y in(y0,y1)]+[((x,y0-.05,zp+.05),(x,y1+.05,zp+.05),e*1.05,.12) for x in(x0,x1)]+[((x0,y,zp+h*.50),(x1,y,zp+h*.50),.09,.11) for y in(y0,y1)]+[((x,y0,zp+h*.50),(x,y1,zp+h*.50),.09,.11) for x in(x0,x1)],X.boisb,.012)
        # les fermes : poinçon, arbalétriers, faîtière
        zf=zt+f; fe=lambda x:[((x,cy,zt+.05),(x,cy,zf-.02),e*.85,e*.85)]+([((x,cy+s*(w+.05),zt+.12),(x,cy,zf-.02),e*.8,e) for s in(-1,1)] if etape==1 else [((x,cy+s*w*.96,zt-.02),(x,cy+s*w*.46,zt+f*.24),e*.7,e*.8) for s in(-1,1)]+[((x,cy+s*w*.46,zt+f*.24),(x,cy,zf-.24),e*.7,e*.8) for s in(-1,1)])+[((x,cy-w*.46,zt+f*(.50 if etape==1 else .22)),(x,cy+w*.46,zt+f*(.50 if etape==1 else .22)),e*.7,e*.85)]
        X2=XP if etape==2 else XP[:-1] if g else XP[1:]; O+=madriers('ferme_c',[b for x in X2 for b in fe(x)]+[((X2[0]-.36,cy,zf-(.0 if etape==1 else .16)),(X2[-1]+.36,cy,zf-(.0 if etape==1 else .16)),e,e*1.2)]+[((X2[0]-.30,cy+s*w*.50,zt+f*(.53 if etape==1 else .22)),(X2[-1]+.30,cy+s*w*.50,zt+f*(.53 if etape==1 else .22)),e*.8,e*.8) for s in(-1,1)],X.boisb,.012)
        if etape==1:   # le clayonnage de bambou des murs, un premier enduit
            l=(x1-x0)/nt
            def claie(l_,h_): return troncs_('claie',[((-l_/2+l_*(i+.5)/7,0,0),(-l_/2+l_*(i+.5)/7,0,h_),.018,.016) for i in range(7)]+[((-l_/2,.02,h_*(j+.5)/6),(l_/2,.02,h_*(j+.5)/6),.016,.016) for j in range(6)],X.bambou,X.bambouv,6,.02)
            hh=h*.50-.10; O+=[o for i in(range(nt)) if i!=1 for o in ici(claie(l-e,hh),((XP[i]+XP[i+1])/2,y0,zp+.10))]+[o for y in((y0+cy)/2,(cy+y1)/2) for o in ici(claie(w-e,hh),(x1,y,zp+.10),G)]+[o for i in range(nt) for o in ici(claie(l-e,hh),((XP[i]+XP[i+1])/2,y1,zp+.10),pi)]+[o for y in((y0+cy)/2,(cy+y1)/2) for o in ici(claie(w-e,hh),(x0,y,zp+.10),-G)]
            O+=[boite('torchis',x1-.03,x1+.03,(y0+y1)/2+.08,y1-.08,zp+.11,zp+h*.50-.05,X.boue,.01),boite('torchis',XP[2]+.09,XP[3]-.09,y0-.03,y0+.03,zp+.11,zp+h*.50-.05,X.boue,.01)]
        else:   # les murs : blancs, presque finis ; la porte attend ses vantaux
            dev='bofb' if g else 'bob'; O+=salle_s(x0,x1,y0,y1,zp,zt,dev,'bf','bfb' if not g else 'bfbb','bb',e=e,plein=False)+[boite('ombre',x0+.12,x1-.12,y1-.12,y1-.07,zp,zt,X.boisf,0)]
        if etape==2:   # le toit : les chevrons, la volige, les tuiles qui montent ; l'arrière est couvert
            d=.42 if g else .32; ze=zt-.02-d*f/w*.42; H=zf+.16-ze; pt=.20 if g else .185; st=style(pas=pt,rang=.30*k+.02); kw={q_:st[q_] for q_ in('mat','disque','rive','dessous','chev','bout','pas','rang','ep','chevp','long_')}; D=w+d; X0,X1=x0-d,x1+d; W=X1-X0
            O+=couvre(Pan((X1,y1+d,0),(-1,0,0),(0,-1,0),W,D,ze,H,0,0,D,D,.16,CREUX,1.4),**kw)
            av=Pan((X0,y0-d,0),(1,0,0),(0,1,0),W,D,ze,H,0,0,D,D,.0,CREUX,1.4); wq=W*.44; O+=couvre(Pan((X0,y0-d,0),(1,0,0),(0,1,0),wq,D,ze,H,0,0,D,D,.0,CREUX,1.4),**kw)+couvre(Pan((X0+wq,y0-d,0),(1,0,0),(0,1,0),W*.27,D,ze,H,0,0,D,D*.46,.0,CREUX,1.4),**kw)
            n=round(W*.56/.36); O+=[balaye('chevron_c',[av.pt(wq+(W-wq)*(i+.5)/n,D*t)-Z*.06 for t in np.linspace(-.02,1,7)],sec_(.085,.10),X.boisb) for i in range(n)]
            O+=madriers('volige',[(av.pt(wq+.02,y)+Z*.012,av.pt(W-(.10 if j<nv*.62 else U(.7,1.6)*k),y)+Z*.012,D/nv-.018,.028,tuple(av.rep(W*.7,y)[3])) for nv in(9,) for j in range(nv) for y in(D*(j+.5)/nv,)],X.boisb,.006)
            O+=balaye_faite(X0,X1,cy,ze+H,k)+[rond('tuiles_p',tuple(av.pt(W*.80,D*.30)+Z*.02),[(.001,0)],X.tuile,3)][:0]
            # des tuiles en pile sur la volige et au pied
            q_=av.pt(W*.80,D*.20); O+=ici(pile_tuiles(4,3),tuple(q_+Z*.05),0,.8)
        ex=(XP[-2]-.1,x1+.05) if g else (XP[-2]-.3,x1+.05); O+=echafaud(XP[2]+.05 if g else XP[1]+.12,x1+.12,y0-.16,h*.60+so,3 if g else 2)+echelle_b((XP[2]-.42 if g else XP[1]-.30,y0-1.55,0),(XP[2]-.36 if g else XP[1]-.26,y0-.80,h*.60+so+.45),.38)
        O+=au_dos(82+etape,lambda:echafaud(x0+.2,x0+.2+L_*.95,y1+.16,h*.62+so,3 if g else 2,1))
        O+=pile_tuiles_au_sol(k,a,etape)
    # le bois d'œuvre, le tréteau et son ouvrage, les outils
    O+=pile_planches_b((a*.52,-a*1.10,0),.05,1.55*k+.15)+(ici(treteau_b((-.55,0,0),G,.7,.62)+treteau_b((.55,0,0),G,.7,.62)+madriers('piece',[((-1.05,0,.80),(1.05,0,.80),.20,.20)],X.boisb,.012)+[boite('rabot',.10,.38,-.05,.05,.90,.98,X.boiss,.01),boite('ferr',.22,.25,-.045,.045,.95,1.06,X.fer,.004)],(-a*.30,-a*.98,0),.10,.92*k+.06)+copeaux(-a*.62,a*.02,-a*1.22,-a*.76,26) if etape else [])
    O+=nobori((-a*1.10,-a*.92,0),2.7 if g else 2.1,.54 if g else .44,1.7 if g else 1.3,0,-1,7+etape)
    if g: O+=fagot_bambou((a*1.12,-a*.32,0),G+.12,1.9,4)+ici(baquet((0,0,0),.24,.30),(a*.95,-a*.80,0))+lanterne_p((-a*1.22,-a*.38,0),.85)
    O+=rochers_s([(r*.88*cos(t),r*.88*sin(t),.20+.05*q_) for q_,t in enumerate((-1.25,-.05,2.95,1.2,2.2))],71+etape)+buisson_s((r*.86*cos(.35),r*.86*sin(.35),0),.34)+buisson_s((r*.86*cos(2.55),r*.86*sin(2.55),0),.36,X.feuil2)+fougere((r*.88*cos(-.55),r*.88*sin(-.55),0),.38)+fougere((r*.88*cos(-2.05),r*.88*sin(-2.05),0),.38)
    return O+sol_s((r,r*.97),33+etape+(0 if g else 5),.86,lambda x,y:False,54 if g else 40,[(-r*.5,-r*.35,.5)])
def balaye_faite(x0,x1,y,z,k):
    """la faîtière qui avance : ses tuiles posées sur les deux tiers"""
    n=9; w=(x1-x0)*.62/n; return [rond_couche((x0+w*i,y,z+.03),(x0+w*(i+1)-.012,y,z+.03),.125*k+.015,X.tuile2) for i in range(n)]
def rond_couche(a,b,r,mat): return tube('faite_t',[a,b],r,mat,res=5)
def pile_tuiles(n=5,m=3):
    """des tuiles rondes en piles serrées"""
    vs=[];fs=[]
    for i in range(n):
        for j in range(m):
            x=(i-(n-1)/2)*.155; z=.035+j*.050+float(U(0,.006)); b=len(vs)
            for y in(-.19,.19): vs+=[(x+q_*cos(pi*t/6),y,z+.92*q_*sin(pi*t/6)) for q_ in(.072,.055) for t in range(7)]
            for t in range(6): fs+=[(b+t,b+t+1,b+15+t,b+14+t),(b+7+t,b+21+t,b+22+t,b+8+t),(b+t,b+7+t,b+8+t,b+t+1),(b+14+t,b+15+t,b+22+t,b+21+t)]
            fs+=[(b,b+14,b+21,b+7),(b+6,b+13,b+27,b+20)]
    return [objet('pile_t',vs,fs,X.tuile,False)]
def pile_tuiles_au_sol(k,a,etape): return ici(pile_tuiles(6,7 if etape==1 else 4),(a*1.02,-a*.55,0),.12,1.15)+ici(pile_tuiles(5,5 if etape==1 else 3),(a*.98,-a*.38,0),-.08,1.15)
SB.PLANS_SAM|={**{f'chantier-grand-{e}':(avec(chantier_s,c=3.55,etape=e),15.4,11.6,7.2,6.2) for e in range(3)},**{f'chantier-petit-{e}':(avec(chantier_s,c=2.25,etape=e),11.0,9.4,5.2,5.0) for e in range(3)}}
