# ocelans_bat2.py : les autres bâtiments des Océlans, dans la manière des quatre de l'image : caserne, pas de tir, enclos aux jaguars, atelier de siège, temple, moulin, camps, ferme et milpa, chantiers.
# Chargé par ocelans_bat.py. Repères : la façade vers -Y, le flanc au soleil bas vers +X ; une unité = 13 px du monde.
from ocelans_bat_outils import *; from ocelans_bat_outils import _mul,_attr,_ao,_bruit,_calc,_coord; import ocelans_bat as OB
from ocelans_bat import avec,socle_o,escalier_o,toit_maison,sabliere,mur_enduit,porte_o,fanion_o,halle_toit,guirlande,table_o,merlons,temple_rouge,degre,serpent_o,eclaircit,natte_o,obsidienne,conque,plateforme,rive_palmes,P2,P3
# ======== les pièces communes
def banniere_o(p,h=3.0,l=.60,H=1.75,a=0.,g=1,plumes=True):
    """le grand mât de bois lié, la bannière au soleil d'or, un bouquet de plumes au bout"""
    O=perche((0,0,0),(0,0,h),.060,X.boisb_,.05)+tours((0,0,h-.16),(0,0,1),.062,.14,.018)+tours((0,0,.34),(0,0,1),.062,.10,.018)+perche((-l/2-.13,-.07,h-.16),(l/2+.13,-.07,h-.16),.036,X.boisb_,.05)+ici(tenture_o(l,H,.13,False,g,.05,.17,r=.040),(0,-.07,h-.16))
    if plumes: O+=gerbe_plumes((0,-.03,h-.06),0,.52,5,55,.1,g)
    O+=blocs_o([pv(-.17,.02,-.15,.02,-.03,.13),pv(.02,.17,-.16,.03,-.03,.11),pv(-.15,.16,.03,.17,-.03,.12)],g,.03,mousse=.6); return ici(O,p,a)
def cour(p,rx,ry,g=1,mat=None):
    """une cour de terre battue"""
    q=terre_battue(autour(rx,ry,.28,g),.84,mat or X.sol_nu,z=.012); [setattr(o,'location',(p[0],p[1],0)) for o in q]; return q
def allee(x0,x1,y0,y1,g=1,part=.30,l=.50):
    """des dalles usées jetées dans la terre : une sur trois manque"""
    R=R_(g); q=[p for p in dalles_o(x0,x1,y0,y1,.095,.12,l,g,None,.014) if R.uniform()>part]; return blocs_o(q,g,.05,DALLE*.88,.16,mousse=.42)
def tambour_o(p,r=.30,h=.62,a=0.,g=1):
    """le grand tambour de bois creusé : la peau tendue, ses cordes en zigzag, un bandeau du camp"""
    k=9; z0,z1=.10,h; O=[rond('fut_t',(0,0,0),[(.001,0),(r*.78,.0),(r*.86,.06),(r*1.0,h*.55),(r*.98,h*.92),(r*.96,h)],X.brun,22),rond('peau',(0,0,h-.01),[(r*1.01,-.09),(r*1.02,.0),(r*.96,.025),(.001,.035)],X.stuc,22),rond('bleu_t',(0,0,0),[(r*1.035,h*.40),(r*1.045,h*.52),(r*1.035,h*.64)],X.bleu_uni,22)]
    O+=[tube('lac',[(r*1.05*cos(tau*i/k),r*1.05*sin(tau*i/k),h-.08),(r*1.06*cos(tau*(i+.5)/k),r*1.06*sin(tau*(i+.5)/k),h*.30),(r*1.05*cos(tau*(i+1)/k),r*1.05*sin(tau*(i+1)/k),h-.08)],.013,X.corde,res=1) for i in range(k)]+tours((0,0,h-.07),(0,0,1),r*1.02,.05,.018)+tours((0,0,h*.28),(0,0,1),r*.98,.05,.018); return ici(O,p,a)
def murs_o(x0,x1,y0,y1,z,h,trou=None,bande=(.16,.66),n=(7,5),g=1,dos_=True):
    """les quatre murs d'enduit ocre à bande rouge ; trou : (s0, s1, hauteur) dans la façade"""
    O=mur_enduit((x0,y0),(x1,y0),z,h,trou=trou,n=n[0],bande=bande)+mur_enduit((x1,y0),(x1,y1),z,h,n=n[1],bande=bande); return O+(au_dos(g,lambda:mur_enduit((x1,y1),(x0,y1),z,h,n=n[0],bande=bande)+mur_enduit((x0,y1),(x0,y0),z,h,n=n[1],bande=bande)) if dos_ else [])
def halle_o(hx,hy,z,h,H,fx,c=(0,0),g=1,n=(4,2),deb=.42,rangs=4,vert=.08,r=.10,noeuds=4,mat=None,lisse=()):
    """une halle ouverte : ses poteaux liés, ses perches d'égout, le grand toit de palmes à quatre pans, palmes dessous"""
    cx,cy=c; O=[]; X_=np.linspace(-hx,hx,n[0]); P=[(x,y) for x in X_ for y in(-hy,hy)]+[(x,y) for x in(-hx,hx) for y in np.linspace(-hy,hy,n[1]+1)[1:-1]]
    for i,(x,y) in enumerate(P): O+=bambou((cx+x,cy+y,z-.02),(cx+x,cy+y,z+h),r,.62)+tours((cx+x,cy+y,z+h-.24),(0,0,1),r*1.04,.18,.021,g=i)+tours((cx+x,cy+y,z+.30),(0,0,1),r*1.04,.09,.020,g=i+3)
    O+=sabliere(hx,hy,z+h,c,.085)+[q for x in X_ for q in perche((cx+x,cy-hy-.14,z+h+.10),(cx+x,cy+hy+.14,z+h+.10),.062,X.boisb_)]+toit_maison(hx+deb,hy+deb,z+h-.05,H,fx,c,rangs,g+20,vert=vert,noeuds=noeuds,dessous=True)
    return O+[q for zz,s in lisse for q in bambou((cx+s*hx if s else cx-hx,cy-hy,zz),(cx+s*hx if s else cx+hx,cy+hy if s else cy-hy,zz),.05,.5)]
def disque_o(r,C,e=.05,dy=0.):
    """un disque de face (vers -Y) : des anneaux de matières différentes, du bord au centre [(rayon, matière)]"""
    O=[]
    for i,(q,m) in enumerate(C): O.append(rond('dq',(0,0,0),[(.001,e*.5+i*.012),(q*r*.97,e*.5+i*.012),(q*r,e*.35+i*.012),(q*r,0)],m,26))
    return penche(O,(0,0,0),'X',G)
def bouclier_o(r=.36,g=1,plumes=True):
    """le bouclier rond : jonc tressé, anneau rouge, cabochon de jade ; la frange de plumes du camp"""
    O=disque_o(r,[(1.,X.osier),(.86,X.rouge_),(.62,X.creme),(.40,X.rouge_)])+[tube('jonc',[(r*q*cos(t),-.045-.012*k,r*q*sin(t)) for t in np.linspace(0,tau,29)[:-1]],.018,X.corde,True,1) for k,q in enumerate((.99,.86,.62))]+[rond('jade',(0,0,0),[(.001,.13),(r*.14,.12),(r*.22,.07),(r*.24,0)],X.jade,14)][:0]
    O+=penche([rond('jade',(0,0,0),[(.001,.13),(r*.14,.12),(r*.22,.085),(r*.24,0)],getattr(X,'jade',X.stuc),14)],(0,0,0),'X',G)
    if plumes: O+=penche(gerbe_plumes((0,-.02,r*.55),0,r*2.0,7,62,0.,g),(0,0,0),'Y',pi)
    return O
def macana(l=1.25,g=1):
    """l'épée de bois aux tranchants d'obsidienne, debout, le manche en bas"""
    w=.085; O=[boite('pale',-w,w,-.028,.028,l*.34,l,X.boisb_,.02)]+perche((0,0,0),(0,0,l*.36),.034,X.boisc2,.02)+tours((0,0,l*.17),(0,0,1),.036,.16,.014,g=g)+[rond('pom',(0,0,-.03),[(.001,0),(.05,.01),(.055,.04),(.03,.07)],X.boisc2,10)]
    n=5; T=[]
    for s in(-1,1):
        for i in range(n): z=l*.40+(l*.56)*(i+.5)/n; T+=[(s*(w-.01),-.016,z-.055*l),(s*(w+.055),0,z-.035*l),(s*(w+.060),0,z+.030*l),(s*(w-.01),-.016,z+.055*l),(s*(w-.01),.016,z+.055*l),(s*(w-.01),.016,z-.055*l)]
    k=len(T)//6; fs=[f for i in range(k) for b in(i*6,) for f in((b,b+1,b+2,b+3),(b+5,b+4,b+2,b+1),(b+5,b+1,b),(b+3,b+2,b+4))]; return O+[objet('dents',T,fs,X.obs,False)]
def lance_o(l=1.9,g=1):
    """une lance à pointe d'obsidienne, une touffe de plumes au col"""
    return perche((0,0,0),(0,0,l),.024,X.boisb_,.03)+penche(lame_obs((0,0,0),.38,.062,.03,g=g),(0,0,0),'X',G)[:0]+ici(penche(lame_obs((0,0,0),.40,.066,.032,g=g),(0,0,0),'X',G),(0,0,l+.15))+tours((0,0,l-.05),(0,0,1),.026,.14,.013,g=g)
def ratelier_o(l=1.9,g=1,h=1.15,genre='ml'):
    """le râtelier : deux fourches de bois, deux barres, les épées et les lances appuyées"""
    O=[]; R=R_(g)
    for s in(-1,1): O+=perche((s*l/2,.10,0),(s*l/2,.10,h+.14),.055,X.boisb_)+perche((s*l/2,.55,0),(s*l/2,.12,h*.80),.042,X.boisb_)+croise((s*l/2,.10,h),(1,0,0),(0,0,1),.06,.018,2)
    O+=perche((-l/2-.16,.06,h),(l/2+.16,.06,h),.045,X.boisb_)+perche((-l/2-.10,.14,.34),(l/2+.10,.14,.34),.040,X.boisb_); n=max(3,int(l/.30))
    for i in range(n): x=-l/2+l*(i+.6)/(n+.2); O+=ici(penche(macana(1.28*R.uniform(.94,1.05),g+i) if genre[i%len(genre)]=='m' else lance_o(1.75*R.uniform(.95,1.06),g+i),(0,0,0),'X',-.17),(x,-.22,.02),R.normal(0,.10))
    return O
def mannequin_o(p,a=0.,g=1):
    """un homme de paille ficelé sur son poteau, un bouclier au bras, une écharpe du camp"""
    O=perche((0,0,0),(0,0,1.55),.065,X.boisb_)+perche((-.52,0,1.12),(.52,0,1.12),.045,X.boisb_)+[rond('torse',(0,0,.52),[(.10,0),(.21,.04),(.24,.25),(.27,.52),(.22,.68),(.10,.74)],X.osier,16),rond('tete',(0,0,1.34),[(.05,-.04),(.13,.03),(.155,.14),(.13,.26),(.05,.32),(.001,.33)],X.osier,14)]+[q for z,r in((.62,.225),(.86,.255),(1.14,.262),(1.40,.13)) for q in tours((0,0,z),(0,0,1),r,.06,.018)]
    O+=ici(bouclier_o(.27,g,False),(-.44,-.07,1.06))+[EJ.grille('echarpe',lambda u,v:A3(-.24+.50*u,-.27-.02*sin(u*3)+.05*abs(u-.5),1.18-.52*u-.15*v),12,4,X.bleu_uni,lambda u,v:(u,v),ep=.016)]; return ici(O,p,a)
def tete_jaguar_o(p,a=0.,s=1.5,socle=.55,g=1):
    """la tête de jaguar de pierre sur son dé"""
    t=pierre_('jaguar',.0110); eclaircit(t,(1.05,1.0,.95)); return ici(ici([t],(0,0,socle+.41*s),0,s)+blocs_o([pv(-.36*s,0,-.40*s,.26*s,0,socle),pv(0,.36*s,-.40*s,.26*s,0,socle)],g,.045,DALLE,mousse=.55)+blocs_o([pv(-.27*s,.27*s,.02*s,.26*s,socle-.03,socle+.62*s)],g+1,.05,mousse=.5),p,a)
def muret_o(a,b,h=.62,g=1,ep=.22,mousse=.6,cap=True):
    """un muret de pierres sèches, ses dalles de couverture"""
    a,b=ar(*a,0),ar(*b,0); L_=float(np.linalg.norm(b-a)); an=math.atan2(b[1]-a[1],b[0]-a[0]); m=(a+b)/2; hh=h-.13 if cap else h; O=blocs_o(assises_o(L_/2,ep,0,hh,.03,max(1,round(hh/.26)),.42,ep*.95,g),g,.045,mousse=mousse)+coeur(L_/2,ep,0,hh,.03,.06)
    if cap: O+=blocs_o(dalles_o(-L_/2-.03,L_/2+.03,-ep-.05,ep+.05,h,.14,.56,g+1),g+1,.036,DALLE,mousse=mousse*.8)
    return ici(O,tuple(m),an)
def grume_o(a,b,r=.2,g=1):
    """un tronc abattu : l'écorce, les bouts sciés"""
    return troncs_('grume',[(tuple(a),tuple(b),r,r*.94)],X.brun,X.bout,16,.10)
def tas_grumes(p,a=0.,l=2.2,n=4,r=.20,g=1):
    R=R_(g); O=[]
    for z in range(n):
        for i in range(n-z): x=(i-(n-z-1)/2)*r*2.02; O+=grume_o((x,-l/2+R.normal(0,.07),r+z*r*1.72),(x,l/2+R.normal(0,.07),r+z*r*1.72),r*R.uniform(.90,1.04),g+i)
    return ici(O,p,a)
def tas_bambous(p,a=0.,l=2.4,n=5,g=1):
    R=R_(g); O=[]
    for z in range(3):
        for i in range(n-z): x=(i-(n-z-1)/2)*.15; O+=bambou((x,-l/2+R.normal(0,.10),.08+z*.13),(x,l/2+R.normal(0,.10),.08+z*.13),.070,.44)
    return ici(O+[q for y in(-l*.28,l*.30) for q in [tube('lien_b',[(-n*.082,y,.02),(-n*.078,y,.12),(-n*.045,y,.36),(0,y,.44),(n*.045,y,.36),(n*.078,y,.12),(n*.082,y,.02)],.024,X.corde,res=2)]],p,a)
def pile_pl(p,a=0.,l=1.7,n=4,g=1):
    R=R_(g); return ici(madriers('planches',[((-l/2+R.normal(0,.04),(i-1)*.22+R.normal(0,.01),.045+z*.075),(l/2+R.normal(0,.04),(i-1)*.22+R.normal(0,.01),.045+z*.075),.20,.060) for z in range(n) for i in range(3)],X.boisc2,.010),p,a)
def copeaux_o(x0,x1,y0,y1,n=36,g=1):
    R=R_(g); P=np.c_[R.uniform(x0,x1,n),R.uniform(y0,y1,n),R.uniform(.02,.045,n)]; a=R.uniform(0,tau,n); return lames('copeau',P,np.c_[np.cos(a),np.sin(a),R.uniform(-.05,.4,n)],np.tile([0,0,1.],(n,1)),R.uniform(.07,.16,n),R.uniform(.016,.030,n),ar(.52,.33,.15)*R.uniform(.7,1.25,(n,1)),-.4,0.,n=4,profil=lambda t:np.ones_like(t))
def corde_lovee(p,r=.24,g=1): return [tube('love',[(p[0]+(r-.004*i%7*.01)*cos(tau*i/20),p[1]+r*cos(0)*sin(tau*i/20),p[2]+.035+.055*i/20) for i in range(int(20*3.6))],.032,X.corde,res=2)]
def bananier(p,h=2.2,g=1,n=8):
    """un grand pied de palmes sur son tronc court : la jungle derrière les bâtiments"""
    R=R_(g); lean=R.normal(0,.08,2); T=[(0,0,0),(lean[0]*.4*h,lean[1]*.4*h,h*.34),(lean[0]*h,lean[1]*h,h*.62)]; O=[tube('stipe',T,lambda u:.115*(1.15-.40*u),X.brun,res=4)]+[q for t in(.2,.42,.64,.86) for q in tours(tuple(ar(*T[0])*(1-t)+ar(*T[2])*t),(lean[0],lean[1],.62),.10*(1.12-.35*t),.03,.014,X.osier)]
    return ici(O,p)+plante((p[0]+T[2][0],p[1]+T[2][1],p[2]+T[2][2]-.05),h*.62,n+3,g,(.35,1.25),larg=.24)
# ============ LA CASERNE
def caserne(g=340):
    """la salle des guerriers-jaguars : la haute halle sur sa terrasse, l'escalier entre deux têtes de jaguar, les boucliers à plumes au mur ; la cour d'exercice, ses mannequins, le râtelier"""
    graine(g); random.seed(g); O=[]; H=.86; cx,cy=-.35,2.05; hx,hy=3.55,1.72; c=(cx,cy); y0=cy-hy
    O+=socle_o(hx,hy,H,c,3,.50,g,.06)+ici(escalier_o(1.70,5,H,.27,g+20,.34,.12,.14,k=4,lb=.66),(cx,y0+.04,0)); hm=2.12; ya,yb=y0+.62,cy+hy-.40; xa,xb=cx-hx+.50,cx+hx-.50
    O+=murs_o(xa,xb,ya,yb,H,hm,(( xb-xa)/2-.62,(xb-xa)/2+.62,1.58),(.16,.70),(9,4),g+30)+ici(porte_o(1.24,1.56,g+3),(cx,ya,H)); px,py=hx-.24,hy-.22
    for i,(x,y) in enumerate([(x,-py) for x in(-px,-px*.36,px*.36,px)]+[(x,py) for x in(-px,-px*.36,px*.36,px)]+[(s*px,0) for s in(-1,1)]): O+=poteau_o((cx+x,cy+y,H-.02),hm+.02,.112,X.brun,(.80,.08),g=i)
    O+=sabliere(px,py,H+hm,c)+toit_maison(px+.38,py+.38,H+hm-.02,1.78,2.05,c,5,g+40,vert=.09,noeuds=5)
    # au mur, les boucliers et les épées croisées ; aux poteaux, les bannières
    for s in(-1,1):
        x=cx+s*1.72; O+=ici(bouclier_o(.42,g+s),(x,ya-.07,H+1.40))+[q for k in(-1,1) for q in ici(penche(ici(macana(1.35,g),(0,0,-.68)),(0,0,0),'Y',k*.78),(x,ya-.045,H+1.36))]
        O+=perche((cx+s*px*.36-.42,cy-py-.13,H+hm-.12),(cx+s*px*.36+.42,cy-py-.13,H+hm-.12),.034,X.boisc2)[:0]+ici(tenture_o(.60,1.45,.14,True,g+8+s,.03,.17,r=.036),(cx+s*px*.985,cy-py-.15,H+hm-.16))
    O+=ici(tenture_o(.70,1.50,.14,True,g+11,.03,.17,r=.036),(cx+px+.15,cy-.75,H+hm-.14),G)+ici(tenture_o(.70,1.50,.14,True,g+12,.03,.17,r=.036),(cx+px+.15,cy+.75,H+hm-.14),G)
    O+=au_dos(g+31,lambda:ici(tenture_o(.70,1.5,.14,True,g+13,.03,.17,r=.036),(cx-1.4,cy+py+.15,H+hm-.14),pi)+ici(tenture_o(.70,1.5,.14,True,g+14,.03,.17,r=.036),(cx+1.4,cy+py+.15,H+hm-.14),pi)+ici(tenture_o(.70,1.5,.14,True,g+15,.03,.17,r=.036),(cx-px-.15,cy,H+hm-.14),-G)+massif((cx-2.6,cy+hy+.35,0),.9,g+6,1)+massif((cx+1.9,cy+hy+.4,0),1.0,g+7,1)+bananier((cx-4.2,cy+hy-.2,0),2.6,g+8))
    # les deux jaguars de l'escalier, les braseros de la terrasse
    for s in(-1,1): O+=tete_jaguar_o((cx+s*1.62,y0-.42,0),0,1.42,.52,g+50+s)
    O+=brasero_o((cx-hx-.05,y0-.10,0),1.2,1.10,.42,g+9)+brasero_o((cx+hx+.02,y0-.12,0),1.2,1.10,.42,g+10)
    # la cour : le sable, les mannequins, le râtelier, le bouclier et les lances
    O+=cour((-.5,-2.75),3.9,1.85,g+3)+mannequin_o((-3.55,-2.35,0),.25,1)+mannequin_o((-2.25,-3.25,0),-.1,2)+allee(cx-.85,cx+.85,-4.35,-1.06,g+70,.20)+tambour_o((-2.75,-1.50,0),.36,.72,0,g)+tambour_o((-2.05,-1.72,0),.26,.55,0,g+1)+ici(ratelier_o(2.15,g+4,1.12),(2.55,-2.55,0),.05)+ici(bouclier_o(.36,g+6),(.85,-3.10,.42),.1)[:0]
    O+=blocs_o([pv(4.02,4.72,-.55,.12,0,.42)],g+60,.06,mousse=.5)+panier_o((4.36,-.22,.42),.27,.30,'obs',g+5)+jarre_o((4.05,-1.0,0),.24,.58,1)+jarre_o((4.52,-1.15,0),.19,.44,0)
    O+=banniere_o((-4.55,-.95,0),3.5,.68,2.05,0,g+1)+banniere_o((4.55,-2.35,0),3.4,.68,2.0,.1,g+2)+banniere_o((-4.65,-3.05,0),3.0,.60,1.75,0,g+3)
    O+=massif((3.75,.55,0),.95,g+1,2)+massif((-4.35,.55,0),.95,g+2,1)+massif((-3.75,-3.85,0),.62,g+3,1)+massif((1.45,-4.25,0),.60,g+4,1)+massif((4.35,2.7,0),1.0,g+5,1)+bananier((4.40,3.70,0),2.5,g+9)
    O+=rochers_o([(-4.85,-2.15,.30),(4.75,1.45,.32),(4.15,-3.35,.26),(-2.65,-4.35,.22),(2.6,-4.1,.18)],g)+mousse_bord(couronne_o(hx+.04,hy+.04,0,c),g+1,.12,.85,(.9,2.1))+lierre_o([((cx+hx+.02,cy-.9,H-.1),(1,0,0),.6,.6),((cx+hx+.02,cy+.9,H-.1),(1,0,0),.6,.5),((cx-2.6,y0-.02,H-.1),(0,-1,0),.55,.6),((cx+2.6,y0-.02,H-.1),(0,-1,0),.5,.5)],g+3)
    return O+sol_o((5.35,5.05),g,.87,lambda x,y:False,64,46)
# ============ LE PAS DE TIR
def cible_o(p,r=.66,a=0.,g=1,fleches=3):
    """la cible : un disque de paille tressée sur son trépied, ses anneaux peints, des flèches dedans"""
    z=r+.42; O=ici(disque_o(r,[(1.,X.osier),(.80,X.rouge_),(.56,X.creme),(.32,X.rouge_)],.16)+[tube('jonc',[(r*q*cos(t),-.09-.008*k,r*q*sin(t)) for t in np.linspace(0,tau,41)[:-1]],.022,X.corde,True,1) for k,q in enumerate((.99,.90,.80,.68,.56,.44,.32))],(0,0,z)); O=penche(O,(0,0,0),'X',-.12)
    O+=perche((-r*.75,.10,0),(-.10,.36,z+r+.22),.055,X.boisb_)+perche((r*.75,.10,0),(.10,.36,z+r+.22),.055,X.boisb_)+perche((0,1.15,0),(0,.40,z+r+.10),.050,X.boisb_)+croise((0,.36,z+r+.06),(1,0,2),(-1,0,2),.07,.02,3)+perche((-r*.72,-.02,z-r+.06),(r*.72,-.02,z-r+.06),.045,X.boisb_); R=R_(g)
    for i in range(fleches): q=R.uniform(0,tau); d=r*R.uniform(.05,.55); x,zz=d*cos(q),z+d*sin(q); O+=fleche_o((x,-.10-(zz-z)*0,zz),(x+R.normal(0,.05),-.80,zz+.10+R.normal(0,.05)),g+i)
    return ici(O,p,a)
def fleche_o(a,b,g=1):
    a,b=ar(*a),ar(*b); u=nz_(b-a); w=nz_(np.cross(u,ar(0,0,1))); v=np.cross(w,u); P=np.array([b-u*.20]*3); D=np.array([w*cos(q)+v*sin(q) for q in(.5,.5+tau/3,.5+2*tau/3)])*.5+u; return [tube('fut',[tuple(a),tuple(b)],.014,X.boisc2,res=1)]+lames('empenne',P,D,np.cross(D,u),.20,.030,ar(.72,.66,.54),0.,0.,n=4)
def arc_o(h=1.55):
    """un grand arc, la corde tendue, la poignée de cuir ; debout, dans le plan XZ"""
    return [tube('arc',[(.0+.26*(1-(2*t-1)**2)**1.0-.02,0,h*t) for t in np.linspace(0,1,15)],lambda t:.030*(1-.55*abs(2*t-1)),X.boisb_,res=3),tube('cordea',[(-.01,0,.02),(-.01,0,h-.02)],.007,X.corde,res=1)]+tours((.24,0,h/2),(0,0,1),.030,.20,.012,X.corde)
def carquois_o(p,n=8,g=1):
    R=R_(g); O=[rond('carq',(0,0,0),[(.001,.0),(.105,.0),(.12,.10),(.135,.55),(.150,.58),(.12,.58),(.001,.50)],X.osier,14)]+[q for z in(.12,.34,.54) for q in tours((0,0,z),(0,0,1),.128,.05,.014)]
    for i in range(n): a=R.uniform(0,tau); d=.075*R.uniform(0,1); O+=fleche_o((d*cos(a)*.5,d*sin(a)*.5,.30),(d*cos(a)*1.7,d*sin(a)*1.7,.92+R.uniform(-.06,.06)),g+i)
    return ici(O,p,R.uniform(0,3))
def archerie(g=350):
    """le pas de tir : trois cibles de paille sous une longue halle de palmes, la hutte des chasseurs sur pilotis, les arcs, les sarbacanes, les carquois"""
    graine(g); random.seed(g); O=[]; c=(-2.05,2.95)
    # les cibles en plein soleil devant leur palissade, un étroit auvent de palmes derrière elles
    ch=(c[0],c[1]+.62); O+=halle_o(2.62,.40,0,2.46,.80,2.15,ch,g,(4,1),.40,2,noeuds=4)+[q for i,x in enumerate(np.arange(-2.55,2.56,.165)) for q in bambou((c[0]+x,ch[1]-.34,0),(c[0]+x,ch[1]-.34,2.02+.10*sin(i*2.1)),.078,.55)]+[q for z in(.55,1.55) for q in perche((c[0]-2.75,ch[1]-.46,z),(c[0]+2.75,ch[1]-.46,z),.055,X.boisb_)]
    for x,r,k in((-1.78,.74,3),(0,.80,4),(1.78,.74,3)): O+=cible_o((c[0]+x,c[1]-1.02,0),r,.03*x,g+int(x*3)+9,k)
    O+=[q for x in(-1.72,1.72) for q in ici(guirlande((-.80,0,0),(.80,0,0),.12,.36,g+int(x)),(c[0]+x*.52,ch[1]-.52,2.52))]+ici(tenture_o(.62,1.35,.14,True,g+6,.03,.16,r=.036),(c[0]+2.62+.13,ch[1],2.34),G)
    # la hutte des chasseurs, haute sur ses pilotis, l'échelle
    hx,hy,zp=1.36,1.42,1.02; d=(3.15,1.35); O+=ici(plateforme(zp-.30,hx-.08,.55,g+5,False,False),(*d,0))+[q for x in(-1,1) for y in(-1,0,1) for q in bambou((d[0]+x*(hx-.10),d[1]+y*(hy-.16),0),(d[0]+x*(hx-.10),d[1]+y*(hy-.16),zp+1.98),.105,.60)+tours((d[0]+x*(hx-.10),d[1]+y*(hy-.16),zp+1.70),(0,0,1),.11,.16,.02)+tours((d[0]+x*(hx-.10),d[1]+y*(hy-.16),zp-.42),(0,0,1),.11,.14,.02)]
    O+=murs_o(d[0]-hx+.20,d[0]+hx-.20,d[1]-hy+.42,d[1]+hy-.20,zp,1.92,(.66,1.46,1.46),(.08,.58),(4,4),g+30)+ici(porte_o(.80,1.44,g+3),(d[0]-hx+.20+1.06,d[1]-hy+.42,zp))+sabliere(hx-.10,hy-.12,zp+1.96,d,.07)+toit_maison(hx+.42,hy+.42,zp+1.92,1.40,.42,d,4,g+40,vert=.10,noeuds=2)
    O+=[q for s in(-1,1) for q in perche((d[0]+s*.27,d[1]-hy-.95,0),(d[0]+s*.24,d[1]-hy-.02,zp+.42),.05,X.boisb_)]+[q for i in range(4) for t in((i+.7)/5.2,) for q in perche((d[0]-.36,d[1]-hy-.95+.93*t,(zp+.42)*t),(d[0]+.36,d[1]-hy-.95+.93*t,(zp+.42)*t),.034,X.boisb_)]
    O+=ici(tenture_o(.66,1.30,.14,True,g+11,.03,.17,r=.036),(d[0]+hx+.05,d[1]+.1,zp+1.72),G)+ici(tenture_o(.42,1.05,.14,True,g+12,.03,.14,r=.034),(d[0]+.86,d[1]-hy+.22,zp+1.62))+ici(bouclier_o(.28,g+4),(d[0]-.92,d[1]-hy+.36,zp+1.12))
    O+=au_dos(g+31,lambda:ici(tenture_o(.70,1.5,.14,True,g+13,.03,.17,r=.036),(c[0]-1.2,ch[1]+.60,2.34),pi)+ici(tenture_o(.70,1.5,.14,True,g+14,.03,.17,r=.036),(c[0]+1.2,ch[1]+.60,2.34),pi)+ici(tenture_o(.6,1.2,.14,True,g+15,.03,.17,r=.036),(d[0],d[1]+hy+.05,zp+1.7),pi)+massif((c[0]-1.8,c[1]+1.4,0),.9,g+6,1)+massif((2.,3.9,0),1.0,g+7,1)+bananier((c[0]-3.2,c[1]+1.0,0),2.3,g+8))
    # le pas de tir : le sable, la ligne de pierres, le portique aux arcs, les carquois
    O+=cour((-1.85,-.55),3.0,2.55,g+3)+blocs_o([pv(-3.95+.62*i-.24,-3.95+.62*i+.26,-2.42,-2.14,-.02,.11) for i in range(8)],g+60,.04,DALLE,mousse=.4)
    q=[]
    for s in(-1,1): q+=perche((s*1.0,0,0),(s*1.0,0,1.62),.055,X.boisb_)+perche((s*1.0,.5,0),(s*1.0,.02,1.2),.04,X.boisb_)
    q+=perche((-1.18,-.05,1.50),(1.18,-.05,1.50),.045,X.boisb_)+[k for x in(-.78,-.32,.14,.60) for k in ici(arc_o(1.55),(x,-.12,.06),.12,1.12)]+[k for s in(-1,1) for k in croise((s*1.0,-.02,1.50),(1,0,0),(0,0,1),.06,.018,2)]; O+=ici(q,(.95,-2.65,0),-.05)
    O+=carquois_o((-.35,-2.95,0),9,g+1)+carquois_o((-.02,-3.25,0),7,g+2)+carquois_o((2.75,-2.45,0),9,g+3)+[q for x,y,t in((-2.9,-.1,.5),(-1.2,.35,-.3),(-.75,-.75,1.0)) for q in fleche_o((x,y,-.05),(x+.16*cos(t),y-.42,.62),g)]
    O+=panier_o((4.25,-1.05,0),.27,.34,'mais',g)+jarre_o((4.62,-.55,0),.22,.52,0)+ici(bouclier_o(.34,g+7),(3.55,-1.62,.40),.2)[:0]
    O+=banniere_o((-4.85,.45,0),3.4,.66,1.95,0,g+1)+banniere_o((-4.55,-2.35,0),3.0,.60,1.75,0,g+2)+banniere_o((3.95,-2.35,0),3.1,.62,1.80,.1,g+3)+allee(-3.4,-.4,-3.55,-2.55,g+70,.42)
    O+=massif((4.75,.35,0),.95,g+1,2)+massif((-4.75,-1.15,0),.80,g+2,1)+massif((-3.75,-2.95,0),.62,g+3,1)+massif((.55,-3.95,0),.55,g+4,1)+massif((4.6,2.9,0),1.05,g+5,1)+bananier((-4.75,3.75,0),2.4,g+9)
    O+=rochers_o([(-4.85,-.25,.24),(4.95,-1.75,.30),(3.05,-3.75,.22),(-1.15,-4.25,.20),(-3.0,-3.85,.18),(4.9,1.75,.26)],g)
    return O+sol_o((5.30,4.95),g,.87,lambda x,y:False,62,44)
# ============ L'ENCLOS AUX JAGUARS
def jaguar_o(pose,p,a=0.,s=1.):
    """un jaguar de l'enclos (ocelans_jaguars.py) : la robe à rosaces aux points, le bandeau et le collier du camp"""
    import ocelans_jaguars as OJ; P,C,F=OJ.charge(pose); bleu=C[:,0]<-.5
    if not hasattr(X,'pelage_j'):
        m,t,q=nt('pelage_j'); k=_mul(t,_attr(t,'robe','Color'),(1.35,1.30,1.22)); k=mixc(t,plage(t,_ao(t,.10),.10,.85,.75,0),k,_mul(t,k,(.25,.18,.13))); tc=t.nodes.new('ShaderNodeTexCoord'); vo=t.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=10.5; vo.inputs['Randomness'].default_value=.75; L(t,tc.outputs['Object'],vo.inputs[0]); an=_calc(t,'MULTIPLY',plage(t,vo.outputs['Distance'],.36,.44,1,0),plage(t,vo.outputs['Distance'],.10,.20,.35,1)); k=mixc(t,an,k,(.030,.018,.012))   # de grosses rosaces, qui se voient encore à la taille du jeu
        L(t,k,q.inputs['Base Color']); q.inputs['Roughness'].default_value=.62; q.inputs['Specular IOR Level'].default_value=.25; bosse(t,q,bruit(t,60.,2).outputs[0],.25,.01); X.pelage_j=m; veille(m)
    o=objet('m-jaguar' if LEGER else 'jaguar',P.tolist(),F.tolist(),X.pelage_j,True); o.data.materials.append(X.bleu_uni); o.data.attributes.new('robe','FLOAT_COLOR','POINT').data.foreach_set('color',np.c_[np.clip(C,0,1),np.ones(len(C))].astype('f4').ravel()); o.data.polygons.foreach_set('material_index',bleu[F].all(1).astype('i4')); u=o.data.uv_layers.new(name='uv') if not o.data.uv_layers else o.data.uv_layers[0]
    if LEGER:   # la vue à 360° : sept mille facettes suffisent à un jaguar, ses grosses rosaces sont dans la matière
        import bpy; d=o.modifiers.new('moins','DECIMATE'); d.ratio=7000/max(7000,sum(len(f)-2 for f in F)); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data=me; print('jaguar',len(F),'->',len(me.polygons),'facettes',[x.name for x in me.attributes][:6],flush=True)
    return ici([o],p,a,s)
def os_o(p,a=0.,l=.42):
    """un gros os rongé"""
    O=[tube('os',[(-l/2,0,.05),(0,.01,.06),(l/2,0,.05)],lambda u:.030+.020*abs(2*u-1)**3,X.stuc,res=3)]+spheres([(s*l/2,e*.035,.055) for s in(-1,1) for e in(-1,1)],.045,X.stuc,2); return ici(O,p,a)
def bassin_o(p,rx=.85,ry=.5,h=.34,a=0.,g=1):
    """un bassin de pierres, l'eau dedans"""
    O=blocs_o(assises_o(rx,ry,0,h-.02,.02,1,.40,.20,g),g,.045,DALLE,mousse=.65)+blocs_o(assises_o(rx+.03,ry+.03,h-.10,h+.02,0,1,.46,.24,g+1),g+1,.035,DALLE*1.05,mousse=.45)+[boite('eau',-rx+.16,rx-.16,-ry+.16,ry-.16,.02,h-.08,X.eau_o,0)]; return ici(O,p,a)
def cage_o(l,h,g=1,n=None):
    """une grille de bambous liés dans une baie de largeur l"""
    n=n or max(3,int(l/.24)); O=[q for i in range(n) for q in bambou((-l/2+l*(i+.5)/n,0,0),(-l/2+l*(i+.5)/n,0,h),.045,.36)]; return O+[q for z in(h*.22,h*.80) for q in perche((-l/2-.10,-.06,z),(l/2+.10,-.06,z),.048,X.boisb_)+[k for i in range(0,n,2) for k in croise((-l/2+l*(i+.5)/n,-.03,z),(1,0,0),(0,0,1),.045,.014,2)]]
def cloture_o(P,h=.95,g=1,pas=1.05):
    """la barrière de l'enclos : pieux de bois taillés en pointe, deux lisses de bambou liées, un pied de pierres"""
    O=[]; R=R_(g)
    for k,(a,b) in enumerate(zip(P,P[1:])):
        a,b=ar(*a,0),ar(*b,0); L_=float(np.linalg.norm(b-a)); d=(b-a)/L_; w=ar(d[1],-d[0],0); n=max(1,round(L_/pas)); O+=muret_o(tuple(a[:2]),tuple(b[:2]),.36,g+k*5,.17,.65,False)
        for i in range(n+(k==len(P)-2)): q=a+d*L_*i/n; O+=perche(tuple(q),tuple(q+ar(0,0,h+.16)),.082,X.boisb_)+[rond('pointe',tuple(q+ar(0,0,h+.15)),[(.076,0),(.055,.08),(.001,.19)],X.bout,10)]+[y for z in(h*.62,h*.98) for y in tours(tuple(q+ar(0,0,z)),(0,0,1),.095,.13,.020,g=i)]
        for z in(h*.62,h*.98): O+=bambou(tuple(a-d*.16+w*.10+ar(0,0,z)),tuple(b+d*.16+w*.10+ar(0,0,z)),.052,.48)
        m=max(2,int(L_/.26)); O+=[y for i in range(m) for y in bambou(tuple(a+d*L_*(i+.5)/m+w*.03+ar(0,0,.30)),tuple(a+d*L_*(i+.5)/m+w*.03+ar(0,0,h*1.02)),.032,.32)]
    return O
def ecurie(g=360):
    """l'enclos aux jaguars : la tanière de pierre à trois baies grillées sous son toit de palmes, le grand masque de jaguar au milieu ; la cour close où ils rôdent, le rocher où l'un d'eux se couche"""
    graine(g); random.seed(g); O=[]; cx,cy=-.55,2.55; hx,hy=3.50,1.30; c=(cx,cy); hm=2.05; yf=cy-hy
    # la tanière : trois baies dans la pierre
    ba=[(-2.95,-1.55),(1.55,2.95)]; Tr=[(0,a,b,0,1.42) for a,b in ba]; O+=coeur(hx,hy,0,hm-.05,.14,.55,c)+blocs_o(assises_o(hx,hy,0,hm-.16,.14,5,.52,.36,g,Tr,None,c),g,.045,mousse=lambda q:.45+.35*max(0,1-q[2]/.9))+blocs_o(assises_o(hx-.06,hy-.06,hm-.16,hm+.02,0,1,.72,.5,g+1,centre=c),g+1,.04,DALLE,mousse=.55)
    O+=[boite('noirb',cx+a-.02,cx+b+.02,yf+.42,yf+.56,0,1.44,X.noir,0) for a,b in ba]+[q for a,b in ba for q in ici(cage_o(b-a-.04,1.40,g+int(a)),(cx+(a+b)/2,yf+.16,0))]+blocs_o([pv(cx+a-.26,cx+b+.26,yf-.02,yf+.34,1.42,1.66) for a,b in ba],g+3,.04,DALLE*1.06,mousse=.45)
    # l'avant-corps au masque
    O+=blocs_o(assises_o(1.02,.42,0,2.02,.08,5,.50,.34,g+4,centre=(cx,yf-.18)),g+4,.045,mousse=.42)+coeur(1.02,.42,0,2.0,.08,.12,(cx,yf-.18))+[boite('rgp',cx-.80,cx+.80,yf-.60,yf-.5,.98,1.92,X.rouge_,.02)][:0]; t=pierre_('jaguar',.0110); eclaircit(t,(1.08,1.03,.97)); O+=ici([t],(cx,yf-.62,1.18),0,1.75)
    O+=toit_maison(hx+.42,hy+.46,hm-.02,1.42,2.30,c,4,g+40,vert=.09,noeuds=5)
    for s in(-1,1): O+=ici(tenture_o(.56,1.25,.14,True,g+8+s,.03,.16,r=.036),(cx+s*1.28,yf-.10,1.90))
    O+=ici(tenture_o(.70,1.35,.14,True,g+11,.03,.17,r=.036),(cx+hx+.06,cy-.1,1.88),G)+au_dos(g+31,lambda:ici(tenture_o(.70,1.4,.14,True,g+13,.03,.17,r=.036),(cx-1.5,cy+hy+.06,1.9),pi)+ici(tenture_o(.70,1.4,.14,True,g+14,.03,.17,r=.036),(cx+1.5,cy+hy+.06,1.9),pi)+ici(tenture_o(.70,1.35,.14,True,g+15,.03,.17,r=.036),(cx-hx-.06,cy,1.88),-G)+massif((cx-2.4,cy+hy+.45,0),.9,g+6,1)+massif((cx+2.2,cy+hy+.45,0),1.0,g+7,1))
    # la cour close, le rocher, le bassin, les os
    O+=cour((-.75,-1.25),3.85,2.35,g+3)+cloture_o([(-4.55,.95),(-4.65,-1.75),(-3.35,-3.55),(-.45,-3.75)],.92,g+60)+cloture_o([(.95,-3.75),(3.0,-3.05),(3.55,-1.0),(3.35,1.15)],.92,g+80)
    for s in(-.52,.98): O+=perche((s,-3.76,0),(s,-3.76,2.25),.10,X.boisb_)+tours((s,-3.76,2.0),(0,0,1),.10,.18,.022)+tours((s,-3.76,.95),(0,0,1),.10,.16,.022)
    O+=perche((-.92,-3.78,2.06),(1.38,-3.78,2.06),.085,X.boisb_)+ici(tenture_o(1.02,.62,.0,False,g+16,.03,.15,r=.08),(.23,-3.80,2.04))+gerbe_plumes((.23,-3.80,2.10),0,.80,9,72,.05,g)
    O+=rochers_o([(-2.85,-.85,.66),(-2.25,-1.35,.46),(-3.25,-1.45,.42)],g+5)+blocs_o([pv(-3.45,-1.95,-1.60,-.42,-.05,.62),pv(-3.10,-2.15,-1.35,-.62,.60,.80)],g+6,.11,mousse=.55,use=.09)
    O+=jaguar_o('couche',(-2.62,-1.00,.80),.62,1.18)+jaguar_o('marche',(.35,-1.30,.02),1.05,1.18)+jaguar_o('rode',(1.75,-.15,.02),-.75,1.12)
    O+=bassin_o((-1.05,-2.75,0),.80,.48,.32,.10,g+7)+os_o((.95,-2.55,0),.7)+os_o((-.35,-.35,0),-.5,.34)+os_o((2.35,-1.75,0),1.9,.36)
    O+=banniere_o((-4.95,-2.75,0),3.2,.62,1.85,0,g+1)+banniere_o((4.65,-2.35,0),3.2,.62,1.85,.1,g+2)+panier_o((4.55,-1.45,0),.30,.36,'feuilles',g)+jarre_o((4.25,-.95,0),.24,.58,0)
    O+=massif((4.35,.25,0),1.0,g+1,2)+massif((-4.95,.85,0),.85,g+2,1)+massif((1.85,-4.15,0),.62,g+3,1)+massif((-2.15,-4.25,0),.62,g+4,1)+massif((4.05,2.85,0),1.05,g+5,1)+bananier((3.95,3.85,0),2.7,g+9)+bananier((-4.75,2.95,0),2.4,g+10)
    O+=rochers_o([(-4.95,-.55,.28),(4.75,1.35,.34),(3.35,-3.95,.26),(-3.95,-3.95,.24),(.25,-4.55,.16)],g)+lierre_o([((cx+hx-.02,cy+.7,hm-.05),(1,0,0),.9,.6),((cx-2.25,yf+.02,hm-.05),(0,-1,0),.5,.7),((cx+2.25,yf+.02,hm-.05),(0,-1,0),.45,.5)],g+3)
    return O+sol_o((5.40,4.95),g,.87,lambda x,y:abs(x-.23)<.6 and y<-4,64,46)
# ============ L'ATELIER DE SIÈGE
def endroit_(o,garde=1.):
    """la vue à 360° : les palmes d'un toit d'engin, leur face vers le ciel (c'est elle qu'on cuit), et une partie seulement"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; me=o.data; n=len(me.vertices); v=np.empty(n*3,'f4'); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); ed=np.empty(len(me.edges)*2,'i4'); me.edges.foreach_get('vertices',ed); ed=ed.reshape(-1,2); k,lab=connected_components(coo_matrix((np.ones(len(ed)),(ed[:,0],ed[:,1])),shape=(n,n)))
    bm=bmesh.new(); bm.from_mesh(me); bm.normal_update(); z=np.zeros(k); pr=[lab[f.verts[0].index] for f in bm.faces]; np.add.at(z,pr,[f.normal.z*f.calc_area() for f in bm.faces]); ote=R_(k).uniform(0,1,k)>garde; [f.normal_flip() for f,q in zip(bm.faces,pr) if z[q]<0]; bmesh.ops.delete(bm,geom=[f for f,q in zip(list(bm.faces),pr) if ote[q]],context='FACES'); bm.to_mesh(me); bm.free(); me.update(); print(o.name,k,'palmes, retournées',int((z<0).sum()),flush=True)
def engin(f,p,a=0.,s=1.,**k):
    """le bélier ou la catapulte des Océlans (engins_jungle.py), à l'arrêt"""
    av={n:getattr(X,n) for n in('mousse',) if hasattr(X,n)}; O,an=f(); O=O+an('repos',0.,{**dict(roule=0,elan=0,bras=.17,mou=.3,boulet=True,treuil=0.),**k}); [setattr(X,n,v) for n,v in av.items()]; [endroit_(o,.62) for o in O if LEGER and o.name.startswith('plm')]; return ici(O,p,a,s)
def atelier_siege(g=370):
    """le chantier des machines : la longue halle de palmes, ses troncs et son établi ; devant, la catapulte de bambou et le bélier à tête de jaguar"""
    graine(g); random.seed(g); O=[]; c=(.15,2.55)
    O+=halle_o(3.45,1.20,0,2.62,1.62,2.35,c,g,(5,1),.55,5,noeuds=5)+[q for x0,x1 in((-3.40,-1.80),(-1.66,-.06),(.06,1.66)) for q in ici([y for i in range(9) for y in bambou((-.80+.2*i,0,.05),(-.80+.2*i,0,2.05),.075,.5)]+[y for z in(.45,1.65) for y in perche((-.85,-.09,z),(.85,-.09,z),.05,X.boisb_)],(c[0]+(x0+x1)/2,c[1]+1.18,0))]
    O+=[q for x in(-2.62,.86) for q in ici(guirlande((-.80,0,0),(.80,0,0),.16,.40,g+int(x)),(c[0]+x,c[1]-1.34,2.50))]+ici(tenture_o(.72,1.55,.14,True,g+6,.03,.17,r=.036),(c[0]+3.45+.14,c[1]-.05,2.50),G)
    O+=tas_grumes((-2.35,2.95,0),G,2.1,3,.21,g)+ici(OB.table_b_(1.7,.70,.78)+eclats([(-.5,.05,.84),(-.3,-.12,.84),(.62,.1,.84)],.08,g)+ici(macana(.9,g),(0,0,.83),0)[:0],(.55,2.70,0),0)+corde_lovee((1.75,2.35,0),.30,g)+corde_lovee((1.75,2.35,.19),.24,g)+[q for x in(2.55,3.05) for q in ici(penche(EJ.roue_j(.42,1,1),(0,0,0),'Y',-.16),(x,c[1]-1.02,.44),-G+.10)]
    O+=au_dos(g+31,lambda:[q for x in(-2.2,0,2.2) for q in ici(tenture_o(.66,1.4,.14,True,g+13+int(x),.03,.17,r=.036),(c[0]+x,c[1]+1.36,2.45),pi)]+massif((c[0]-2.4,c[1]+1.9,0),.9,g+6,1)+massif((c[0]+2.6,c[1]+1.9,0),1.0,g+7,1))
    O+=cour((-.25,-.95),4.35,2.35,g+3)+engin(EJ.catapulte_jungle,(-2.55,-1.15,.02),-.62,1.12)+engin(EJ.belier_jaguar,(1.72,-1.05,.02),.08,.98)
    O+=tas_bambous((-.55,-3.75,0),G+.08,2.3,5,g)+tas_grumes((4.35,-.15,0),.06,2.0,3,.18,g+3)+pile_pl((4.10,-2.10,0),G-.1,1.6,4,g)+copeaux_o(-1.2,.5,-3.0,-1.3,40,g)+rochers_o([(-4.35,.35,.28),(-4.05,.70,.26),(-4.55,.80,.25),(-4.25,.52,.24)],g+4)+panier_o((3.55,-3.05,0),.30,.36,'obs',g)+corde_lovee((-3.95,-2.55,0),.26,g+2)
    O+=banniere_o((-4.85,-1.05,0),3.5,.68,2.05,0,g+1)+banniere_o((4.85,-1.75,0),3.3,.64,1.90,.08,g+2)+banniere_o((-2.35,-4.05,0),3.0,.60,1.75,0,g+3)
    O+=massif((-4.65,2.05,0),1.0,g+1,2)+massif((4.95,1.25,0),.90,g+2,1)+massif((1.35,-4.25,0),.62,g+3,1)+massif((-3.65,-3.45,0),.66,g+4,1)+bananier((-4.75,3.05,0),2.6,g+9)+bananier((4.75,3.15,0),2.4,g+10)
    O+=rochers_o([(-5.0,-2.15,.28),(4.95,-1.05,.24),(2.35,-4.45,.20),(-3.05,-4.35,.20)],g)
    return O+sol_o((5.45,5.0),g,.87,lambda x,y:False,64,46)
# ============ LE TEMPLE DU SOLEIL
def couronne_blocs(r0,r1,z0,z1,n,g=1,a0=0.):
    """un rang de pierres en cercle"""
    R=R_(g); B=[]
    for i in range(n):
        a,b=a0+tau*(i+.02)/n,a0+tau*(i+.98)/n; e=R.normal(0,.02); P=lambda r,q,z:(r*cos(q),r*sin(q),z); B.append([P(r0,a,z0),P(r1+e,a,z0),P(r1+e,b,z0),P(r0,b,z0),P(r0,a,z1),P(r1+e,a,z1),P(r1+e,b,z1),P(r0,b,z1)])
    return B
def soleil_o(r=.5,g=1):
    """le disque du soleil : la pierre dorée, ses rayons carrés, le visage au milieu (face à -Y)"""
    O=disque_o(r,[(1.,X.stuc),(.80,X.rouge_),(.60,X.stuc),(.34,X.rouge_)],.10); q=[]
    for i in range(16): a=tau*i/16; k=1.14 if i%2==0 else 1.05; q+=ici(penche([amas('rai',[((0,-.05,r*k*.98),(.070*r/.5 if i%2==0 else .045*r/.5,.05,.10*r/.5),0)],X.stuc,.012)],(0,0,0),'Y',a))
    v=pierre_('visage',.0085); eclaircit(v,(1.15,1.08,.98)); return O+q+ici([v],(0,-.10,0),0,1.35*r/.5)
def stele_o(p,h=1.55,a=0.,g=1):
    """une stèle : la dalle dressée, le visage sculpté, ses clés rouges"""
    v=pierre_('visage',.0085); return ici(blocs_o([pv(-.44,.44,-.30,.30,0,.26)],g,.045,DALLE,mousse=.6)+blocs_o([[(-.34,-.17,.24),(.34,-.17,.24),(.34,.17,.24),(-.34,.17,.24),(-.29,-.14,h),(.30,-.14,h-.05),(.30,.14,h-.05),(-.29,.14,h)]],g+1,.05,PIERRE*1.1,mousse=.5)+ici([v],(0,-.16,h*.68),0,1.45)+ici(grecque_o(.52,.20,2,.05,X.rouge_),(0,-.17,.38)),p,a)
def temple(g=380):
    """le temple du soleil : trois degrés raides, le sanctuaire rouge et sa haute crête percée où brille le soleil, l'éventail de plumes ; devant, les stèles à visage, l'autel, le bassin sacré"""
    graine(g); random.seed(g); O=[]; cy=1.25; h=.74; n=3; hx=[3.00-.50*i for i in range(n)]; hy=[2.62-.46*i for i in range(n)]; z=.06; sw,sr=1.36,.34
    for i in range(n):
        c=(0,cy+.10*i); O+=degre(hx[i],hy[i],z+i*h,h,c,g+3*i,.20,.18,lambda q:abs(q[0])<sw/2+sr-.38 and q[1]<cy-1,2,.60,.46,(hx[i+1],hy[i+1]) if i<n-1 else (1.4,1.1))
    zt=z+n*h; ct=(0,cy+.42); tx,ty=1.42,1.04; O+=temple_rouge(tx,ty,zt,1.42,ct,g+30,(.70,1.16),.44,True,False); zz=zt+1.42+.17+.44+.15; y0=cy+.20-hy[2]+.20; run=2.55/13
    O+=ici(escalier_o(sw,13,zt,run,g+40,sr,.18,.15,mousse=.34,lb=.62,k=7,rang=.36),(0,y0+.05,0)); yp=y0-13*run
    # la crête percée, le soleil, les plumes
    R=R_(g); L_=[]; nb=6; hr=.36
    for k in range(nb):
        w=(1.30,1.30,1.18,1.18,.98,.70)[k]; z0=zz+k*hr; tr=[(-.86,-.50),(.50,.86)] if k in(1,2) else [(-.60,-.36),(.36,.60)] if k==4 else []; xs=[-w]+[q for a in tr for q in a]+[w]
        for a,b in zip(xs[::2],xs[1::2]):
            m=max(1,round((b-a)/.46))
            for j in range(m): L_.append(pv(a+(b-a)*j/m,a+(b-a)*(j+1)/m,ct[1]-.20,ct[1]+.20,z0,z0+hr-.004))
    O+=blocs_o(L_,g+50,.030,ROUGE_P,.12,mousse=.14,peint=.92,joint=.006)+blocs_o([pv(s*w-.10,s*w+.10,ct[1]-.24,ct[1]+.24,zz+k*hr-.02,zz+k*hr+.15) for k,w in((2,1.24),(4,1.08),(5,.84)) for s in(-1,1)]+[pv(-.74+.37*j,-.74+.37*(j+1),ct[1]-.25,ct[1]+.25,zz+nb*hr,zz+nb*hr+.15) for j in range(4)],g+51,.03,DALLE*1.1,mousse=.4)
    O+=ici(soleil_o(.50,g),(0,ct[1]-.22,zz+hr*2.05))+gerbe_plumes((0,ct[1]-.05,zz+nb*hr+.10),0,1.30,11,82,.02,g)+au_dos(g+35,lambda:ici(soleil_o(.50,g+1),(0,ct[1]+.22,zz+hr*2.05),pi))
    # les tentures des degrés, celles du sanctuaire, le feu
    pen=-math.atan2(.48,h)*.92; te=lambda l,H,k:penche(tenture_o(l,H,barre=True,g=g+k,frange=.22,r=.042,vent=.02,plat=True),(0,0,0),'X',pen); zb=z+2*h-.06
    for s in(-1,1): O+=ici(te(.78,1.42,1+s),(s*1.72,cy+.1-hy[1]+.06,zb))
    O+=ici(te(.82,1.42,4),(hx[1]-.02,cy-.05,zb),G)+ici(tenture_o(.52,1.15,.14,True,g+61,.03,.16,r=.036),(tx+.16,ct[1]-.05,zt+1.44),G)+[q for s in(-1,1) for q in ici(tenture_o(.46,1.10,.14,True,g+62+s,.03,.16,r=.036),(s*(tx-.22),ct[1]-ty-.17,zt+1.44))]
    O+=au_dos(g+31,lambda:ici(te(.82,1.42,5),(-1.1,cy+.1+hy[1]-.06,zb),pi)+ici(te(.82,1.42,6),(1.1,cy+.1+hy[1]-.06,zb),pi)+ici(te(.82,1.42,7),(-hx[1]+.02,cy,zb),-G)+massif((-2.0,cy+hy[0]+.4,0),1.0,g+6,1)+massif((1.7,cy+hy[0]+.4,0),1.0,g+7,1)+bananier((-3.6,cy+hy[0]-.3,0),2.6,g+8))
    for s in(-1,1): O+=brasero_o((s*(sw/2+sr+.42),yp+.52,0),1.25,.92,.40,g+9+s)+brasero_o((s*(sw/2+sr*.5),y0-.10,zt+.02),.80,0,.3,g+12,12)+stele_o(((-2.62,yp-.10,0),(3.45,-1.35,0))[s>0],1.75,s*.10,g+20+s)
    # l'autel rond et son tapis, le bassin sacré
    O+=ici(blocs_o(couronne_blocs(.0,.60,0,.34,9,g+70),g+70,.045,DALLE,mousse=.5)+blocs_o(couronne_blocs(.40,.76,.33,.56,11,g+72,.2),g+72,.040,DALLE*1.08,mousse=.35)+blocs_o(couronne_blocs(.0,.41,.30,.545,7,g+73),g+73,.02,ROUGE_P,.12,mousse=.08,peint=.98)+brasero_o((0,0,.54),.85,0,.3,g+15,10),(-1.55,-3.65,0))
    bx,by=2.65,-3.25; O+=ici(blocs_o(couronne_blocs(1.02,1.36,-.02,.26,15,g+71),g+71,.045,DALLE,mousse=.62)+[rond('eau',(0,0,.0),[(1.06,.10),(1.06,.13)],X.eau_o,36)]+plante((.62,.42,.12),.40,8,g+5)+[rond('nenu',(x,y,.138),[(.001,.006),(.15,.004),(.155,0)],X.brin,12) for x,y in((-.35,.30),(-.55,-.15),(.22,-.45),(.05,.62))],(bx,by,0))+jarre_o((bx-1.25,by-.75,0),.20,.46,1)+jarre_o((bx+1.35,by-.55,0),.22,.52,0)
    O+=blocs_o([pv(x-.26,x+.26,y-.20,y+.20,-.04,.055) for x,y in((-.32,yp-.55),(.30,yp-.52),(-.25,yp-1.05),(.33,yp-1.02),(-.05,yp-1.55),(.55,yp-1.58))],g+91,.05,DALLE*.85,mousse=.6)
    O+=banniere_o((-4.45,-1.55,0),3.4,.66,1.95,0,g+1)+banniere_o((4.65,-.55,0),3.3,.64,1.90,.05,g+2)
    O+=massif((3.55,.45,0),1.0,g+1,2)+massif((-3.55,.05,0),.95,g+2,2)+massif((-3.05,-3.35,0),.75,g+3,1)+massif((.75,-4.15,0),.55,g+4,1)+massif((3.75,2.5,0),1.05,g+5,1)+bananier((-4.35,2.35,0),2.6,g+9)+bananier((4.15,3.55,0),2.7,g+10)
    T=lambda i:z+(i+1)*h; O+=massif((hx[1]-.15,cy+1.4,T(0)),.75,g+11,0)+massif((-hx[1]+.1,cy-.9,T(0)),.55,g+12,1)+lierre_o([(((hx[i]-.12)*s if k else q,(cy+.1*i+q) if k else cy+.1*i-hy[i]+.10,T(i)-.05),(s if k else 0,0 if k else -1,0),R.uniform(.3,.7),R.uniform(.2,.5)) for i in range(3) for k,s,q in((0,1,-hx[i]*.82),(0,1,hx[i]*.70),(0,1,hx[i]*.86),(1,1,-1.1),(1,1,.3),(1,1,1.2))],g+3)
    for i in range(3): O+=mousse_bord(couronne_o(hx[i]-.25,hy[i]-.25,T(i)-.01,(0,cy+.1*i)),g+30+i,.15,.5,(.7,1.4))
    O+=rochers_o([(-4.75,-.35,.30),(4.75,.55,.32),(-4.15,-2.75,.24),(3.95,-3.95,.22),(-.45,-4.75,.16)],g)+mousse_bord(couronne_o(hx[0]+.04,hy[0]+.04,0,(0,cy)),g+1,.12,.85,(1.,2.2)); return O+sol_o((5.35,5.15),g,.87,lambda x,y:abs(x)<.9 and y<-3.6,64,46)
# ============ LE MOULIN
def roue_eau_o(r=1.30,e=.30,g=1):
    """la roue à eau de bambou : deux cercles liés, les rayons, les godets taillés dans des bambous, le moyeu de bois (axe le long de Y)"""
    O=[]; n=12
    for y in(-e,e): O+=[tube('jante',[(r*cos(q),y,r*sin(q)) for q in np.linspace(0,tau,49)[:-1]],.050,X.boisb_,True,3),tube('jante2',[(r*.60*cos(q),y,r*.60*sin(q)) for q in np.linspace(0,tau,33)[:-1]],.034,X.boisb_,True,2)]
    for i in range(n):
        q=tau*i/n+.13; d=ar(cos(q),0,sin(q)); O+=[k for y in(-e,e) for k in bambou(tuple(d*.10+ar(0,y*.8,0)),tuple(d*(r+.05)+ar(0,y,0)),.040,.40)]+perche(tuple(d*r+ar(0,-e-.08,0)),tuple(d*r+ar(0,e+.08,0)),.036,X.boisb_)+[k for y in(-e,e) for k in croise(tuple(d*r+ar(0,y*1.12,0)),(-sin(q),0,cos(q)),(0,1,0),.045,.016,2)]
        t=ar(-sin(q),0,cos(q)); a=d*(r+.12)+t*.02; O+=[k for y in(-.14,.14) for k in bambou(tuple(a+ar(0,y,0)-t*.16),tuple(a+ar(0,y,0)+t*.18),.075,.5)]
    return O+ici(penche([rond('moyeu',(0,0,-e-.42),[(.001,0),(.13,0),(.15,.06),(.15,.36),(.19,.40),(.19,2*e+.44),(.15,2*e+.48),(.15,2*e+.78),(.13,2*e+.84),(.001,2*e+.84)],X.brun,16)],(0,0,0),'X',G))
def mare_o(P,g=1,pierres=.17):
    """une mare au bord de pierres moussues"""
    n=len(P); O=[objet('eau',[(x,y,.045) for x,y in P],[tuple(range(n))],X.eau_o,False),objet('vase',[(x,y,.012) for x,y in P],[tuple(range(n))],X.joint,False)]; R=R_(g); Q=[]
    for (a,b) in zip(P,P[1:]+P[:1]): L_=math.dist(a,b); m=max(1,round(L_/(pierres*1.55))); Q+=[(a[0]+(b[0]-a[0])*(i+R.uniform(.2,.8))/m,a[1]+(b[1]-a[1])*(i+R.uniform(.2,.8))/m,pierres*R.uniform(.7,1.25)) for i in range(m)]
    return O+rochers_o(Q,g)
def meule_o(p,g=1):
    """la meule : le grand plat de pierre, la pierre roulante, la farine et les grains d'or"""
    O=blocs_o(couronne_blocs(0,.50,0,.30,6,g),g,.05,PIERRE*1.05,mousse=.45)+[en_pierre(rond('plat',(0,0,.28),[(.55,.0),(.62,.10),(.60,.18),(.50,.17),(.42,.10),(.001,.10)],X.pierre,34),DALLE*1.05,.25),en_pierre(penche([rond('roul',(0,0,-.14),[(.001,0),(.27,0),(.30,.03),(.30,.25),(.27,.28),(.001,.28)],X.pierre,24)],(0,0,0),'X',G)[0],DALLE*1.15,.1)]
    q=O[-1]; q.location=V(q.location)+V((.12,.0,.66)); O+=perche((.12,-.52,.68),(.12,.75,.68),.040,X.boisb_)+[rond('farine',(-.22,-.05,.37),[(.24,.0),(.16,.05),(.001,.09)],X.creme,16)]+[k for i in range(4) for k in epi_o((-.30+.12*i,-.34,.45),(cos(i*1.3),sin(i*1.3)*.5,.12),.22,.034,g+i,False)]; return ici(O,p)
def epis_pendus(a,b,n,g=1,z=.0):
    """les épis de maïs qui sèchent, tresse après tresse, sous l'égout"""
    a,b=ar(*a),ar(*b); O=[]; R=R_(g)
    for i in range(n):
        p=a+(b-a)*(i+.5)/n; O+=[tube('tresse',[tuple(p),tuple(p-ar(0,0,.50))],.018,X.corde,res=1)]+[k for j in range(5) for k in epi_o(tuple(p-ar(0,0,.10+.085*j)),(R.uniform(-.8,.8),R.uniform(-.5,.5),-.9),.20,.034,g+i*7+j,False)]
    return O
def moulin(g=390):
    """le moulin à maïs : la grande roue de bambou sous sa rigole de bois, la mare, la maison au toit de palmes ; la meule de pierre, les corbeilles d'épis"""
    graine(g); random.seed(g); O=[]; H=.46; c=(.95,1.00); hx,hy=1.98,1.55; cx,cy=c; y0=cy-hy
    O+=socle_o(hx,hy,H,c,2,.46,g,.05)+ici(escalier_o(.92,3,H,.25,g+20,.22,.10,.12,k=3,lb=.62),(1.35,y0+.04,0)); hm=1.92; xa,xb,ya,yb=cx-hx+.36,cx+hx-.36,y0+.40,cy+hy-.34
    O+=murs_o(xa,xb,ya,yb,H,hm,(1.35-xa-.45,1.35-xa+.45,1.42),(.14,.60),(6,5),g+30)+ici(porte_o(.90,1.40,g+3),(1.35,ya,H))+[q for i,(x,y) in enumerate([(s*(hx-.20),k*(hy-.18)) for s in(-1,1) for k in(-1,1)]) for q in poteau_o((cx+x,cy+y,H-.02),hm+.02,.100,X.brun,(.76,),g=i)]
    O+=sabliere(hx-.20,hy-.18,H+hm,c,.07)+toit_maison(hx+.26,hy+.28,H+hm-.02,1.62,.72,c,4,g+40,vert=.11,noeuds=3)+epis_pendus((xa+.05,y0-.02,H+hm-.12),(xa+.72,y0-.02,H+hm-.12),3,g+3)
    O+=ici(tenture_o(.70,1.25,barre=True,g=5,mat=X.tenture,frange=.14,r=.04),(cx+hx-.06,cy-.45,H+1.62),G)+ici(tenture_o(.44,1.10,.14,True,g+4,.03,.14,r=.034),(cx+hx-.42,y0+.02,H+1.72))
    # la roue, ses deux appuis de pierre, la rigole et sa chute
    xr,yr,zr=-1.72,.05,1.32; O+=ici(roue_eau_o(1.26,.27,g),(xr,yr,zr)); O+=[k for s in(-1,1) for k in ici(blocs_o(assises_o(.24,.17,0,zr-.14,.05,4,.40,.17,g+s),g+s,.04,mousse=.65)+blocs_o([pv(-.22,.22,-.17,.17,zr-.15,zr+.0)],g+4+s,.04,DALLE,mousse=.5),(xr,yr+s*.60,0))][:0]+[k for s in(-1,1) for q in(-1,1) for k in bambou((xr+q*.62,yr+s*.60,0),(xr-q*.05,yr+s*.56,zr+.06),.075,.55)]+[k for s in(-1,1) for k in croise((xr,yr+s*.60,zr-.02),(1,0,2),(-1,0,2),.09,.022,3)]
    zc=zr+1.26+.42; O+=[k for y,zz in((.88,zc+.02),(1.66,zc+.08)) for q in(-1,1) for k in bambou((xr+q*.42,y,0),(xr+q*.24,y,zz+.18),.070,.55)]+[k for y,zz in((.88,zc-.08),(1.66,zc-.02)) for k in perche((xr-.46,y,zz),(xr+.46,y,zz),.055,X.boisb_)]
    O+=madriers('rigole',[((xr+x,.18,zc+z_),(xr+x,2.16,zc+.14+z_),l,e_,n_) for x,z_,l,e_,n_ in((0,0,.40,.05,(0,0,1)),(-.20,.12,.26,.05,(1,0,0)),(.20,.12,.26,.05,(1,0,0)))],X.boisb_,.010)+[objet('eau',[(xr-.17,.16,zc+.10),(xr+.17,.16,zc+.10),(xr+.17,2.16,zc+.24),(xr-.17,2.16,zc+.24)],[(0,1,2,3)],X.eau_o,False)]
    # la prise d'eau : une pile d'aqueduc maçonnée, en deux retraits, son bassin en tête d'où part la rigole
    ys=2.55; zt=zc+.02; O+=blocs_o(assises_o(.66,.60,0,1.02,.07,3,.46,.30,g+7,centre=(xr,ys)),g+7,.045,mousse=lambda c:.60-.12*c[2])+coeur(.66,.60,0,1.0,.07,.12,(xr,ys))+blocs_o(assises_o(.58,.52,1.02,zt-.16,.05,5,.44,.28,g+8,centre=(xr,ys)),g+8,.045,mousse=.40)+coeur(.58,.52,.9,zt-.18,.05,.12,(xr,ys))
    O+=blocs_o([pv(xr-.72,xr+.72,ys-.60,ys+.60,zt-.18,zt+.01)],g+9,.05,DALLE,mousse=.55)+blocs_o([pv(xr-.66,xr-.44,ys-.54,ys+.54,zt,zt+.36),pv(xr+.44,xr+.66,ys-.54,ys+.54,zt,zt+.36),pv(xr-.44,xr+.44,ys+.32,ys+.54,zt,zt+.38),pv(xr-.44,xr-.22,ys-.54,ys-.34,zt,zt+.34),pv(xr+.22,xr+.44,ys-.54,ys-.34,zt,zt+.34)],g+10,.045,DALLE,mousse=.50)+[objet('eau',[(xr-.45,ys-.36,zt+.235),(xr+.45,ys-.36,zt+.235),(xr+.45,ys+.34,zt+.235),(xr-.45,ys+.34,zt+.235)],[(0,1,2,3)],X.eau_o,False)]
    O+=lierre_o([((xr+.60,ys-.10,zt-.10),(1,0,0),1.1,.5),((xr-.25,ys+.50,zt-.15),(0,1,0),1.3,.6),((xr-.62,ys+.20,zt-.55),(-1,0,0),1.0,.5)],g+9)+rochers_o([(xr+.82,ys+.35,.22),(xr-.80,ys-.25,.24),(xr-.55,ys+.55,.18)],g+12)
    ch=[(.16,zc+.10),(.02,zc+.05),(-.07,zc-.10),(-.10,zc-.34)]; O.append(objet('chute',[(xr+s*.15,yr+.0+y,z) for y,z in ch for s in(-1,1)],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(3)],getattr(X,'jet',X.eau_o),True))
    O+=mare_o([(-3.35,-.55),(-2.55,-1.25),(-1.45,-1.30),(-.82,-.80),(-.78,.35),(-1.05,1.05),(-2.35,1.10),(-3.20,.55)],g+5,.19)+au_dos(g+31,lambda:ici(tenture_o(.60,1.25,.14,True,g+13,.03,.17,r=.036),(cx,cy+hy-.02,H+1.72),pi)+massif((cx-.9,cy+hy+.35,0),.7,g+6,1)+massif((cx+1.1,cy+hy+.35,0),.8,g+7,1))
    # devant : la meule, les corbeilles, les jarres
    O+=cour((.05,-2.15),1.55,.95,g+3)+meule_o((-.15,-2.10,0),g+6)+panier_o((.95,-2.05,0),.29,.32,'mais',3)+panier_o((1.45,-2.45,0),.25,.28,'mais',5)+jarre_o((-1.15,-2.35,0),.24,.58,0)+jarre_o((-1.55,-2.05,0),.19,.44,1)+panier_o((2.35,-.95,0),.26,.30,'courge',6)
    O+=banniere_o((3.38,-1.05,0),2.7,.54,1.55,.05,g+1)+massif((3.25,.35,0),.80,g+1,2)+massif((2.35,-2.55,0),.50,g+2,1)+massif((-2.65,-2.05,0),.62,g+3,1)+massif((-3.05,1.25,0),.70,g+4,0)+massif((3.05,2.35,0),.75,g+5,1)+plante((-.62,-1.05,0),.42,8,g+8)
    O+=rochers_o([(3.25,-.75,.20),(.55,-3.05,.16),(-1.95,-2.75,.20),(3.35,1.45,.22)],g)+mousse_bord(couronne_o(hx+.03,hy+.03,0,c),g+1,.12,.8,(.9,1.8)); return O+sol_o((3.72,3.52),g,.87,lambda x,y:abs(x-1.35)<.4 and y<-2.7,42,32)
# ============ LES CAMPS
def camp_bucherons(g=400):
    """le camp des bûcherons : l'abri de palmes sur ses troncs, la pirogue qu'on creuse dans un grand fût, le billot et sa hache d'obsidienne, les troncs empilés"""
    graine(g); random.seed(g); O=[]; c=(-.25,1.55)
    O+=halle_o(1.92,.92,0,2.02,1.42,1.12,c,g,(3,1),.48,4,noeuds=4)+tas_grumes((c[0]-.55,c[1]+.15,0),0,1.5,3,.20,g)+ici([q for i in range(8) for q in bambou((-.62+.175*i,0,.05),(-.62+.175*i,0,1.75),.07,.5)]+[q for z in(.40,1.35) for q in perche((-.70,-.08,z),(.70,-.08,z),.045,X.boisb_)],(c[0]+.98,c[1]+.90,0))+ici(tenture_o(.62,1.25,.14,True,g+6,.03,.16,r=.036),(c[0]+1.92+.13,c[1]-.05,1.92),G)+ici(guirlande((-.78,0,0),(.78,0,0),.14,.34,g),(c[0]+.96,c[1]-1.05,1.90))
    O+=cour((-.35,-1.25),2.55,1.35,g+3)
    # la pirogue qu'on creuse, en bois frais, sur ses cales : la coque de celles du port, sans bancs ni peinture
    import navires_jungle as NJ; vieux=getattr(X,'coque_',None),getattr(X,'coquei',None)
    if not hasattr(X,'coque_n'): X.coque_n=NJ.EJ.TN.bois_('coque-neuve',(.330,.185,.080),.78,.75); X.coquei_n=NJ.EJ.TN.bois_('coque-neuve-i',(.440,.275,.125),.84,.65); veille(X.coque_n); veille(X.coquei_n)
    X.coque_,X.coquei=X.coque_n,X.coquei_n; q=NJ.creusee(NJ.Monoxyle(2.95,.80,.34,.13,.28,.24,.28,3.,4.,5.),.062,.06,(.10,.10),44,g); X.coque_,X.coquei=vieux
    O+=ici(ici(q,(0,0,.33))+[k for y in(-.80,.75) for k in grume_o((-.52,y,.10),(.52,y,.10),.10,g)]+[k for s in(-1,1) for y in(-.80,.75) for k in perche((s*.50,y,.10),(s*.42,y,.52),.045,X.boisb_)],(-1.55,-1.30,0),-.62)+copeaux_o(-2.6,-.4,-2.3,-.5,90,g)
    # le billot, la hache ; le chevalet
    O+=grume_o((.35,-2.05,0),(.35,-2.05,.46),.27,g)+perche((.28,-2.20,.95),(.42,-1.95,.52),.030,X.boisc2)+ici(penche(lame_obs((0,0,0),.34,.11,.045,g=g),(0,0,0),'X',.9),(.44,-1.90,.52),1.2)+tours((.41,-1.96,.56),(.2,.35,-.6),.034,.09,.014)+[k for i,(x,y) in enumerate(((.95,-1.75),(1.05,-2.15),(.75,-2.45),(-.10,-2.45))) for k in grume_o((x-.16,y,.075),(x+.18,y+.08*(-1)**i,.075),.075,g+i)]
    O+=tas_grumes((2.35,-.35,0),.10,1.9,4,.215,g+3)+corde_lovee((1.45,-1.05,0),.22,g)+banniere_o((-2.95,.35,0),2.8,.56,1.60,0,g+1)+banniere_o((3.15,-1.45,0),2.6,.54,1.50,.05,g+2)
    O+=au_dos(g+31,lambda:ici(tenture_o(.60,1.25,.14,True,g+13,.03,.17,r=.036),(c[0],c[1]+1.06,1.90),pi)+massif((-1.4,3.05,0),.7,g+6,1)+massif((1.0,3.05,0),.8,g+7,1))
    O+=bananier((2.75,2.15,0),2.3,g+9)+bananier((-2.75,2.35,0),2.0,g+10,7)+massif((3.05,1.05,0),.75,g+1,1)+massif((-2.95,-.75,0),.55,g+2,1)+massif((-.95,-2.95,0),.48,g+3,1)+massif((3.05,-1.75,0),.52,g+4,0)+rochers_o([(-3.15,-1.45,.20),(1.15,-3.05,.18),(3.25,-1.15,.20),(-2.35,-2.45,.16)],g)
    return O+sol_o((3.72,3.52),g,.87,lambda x,y:False,42,32)
def taille_(N,d,T=None,c=(0,0,0),e=.040):
    """un bloc taillé à plat par les plans N.x <= d : ses pans francs, chacun bordé d'un liseré (« arete ») où l'angle s'use ; rend (points, facettes, arete)"""
    from scipy.spatial import HalfspaceIntersection
    q=np.linalg.norm(N,axis=1); N,d=N/q[:,None],d/q; P=HalfspaceIntersection(np.c_[N,-d],np.zeros(3)).intersections; P=P[np.isfinite(P).all(1)]; vs,fs,ar_=[],[],[]
    for n,k in zip(N,d):
        v=P[np.abs(P@n-k)<1e-6]; v=v[np.unique(np.round(v,5),axis=0,return_index=True)[1]] if len(v) else v
        if len(v)<3: continue
        m=v.mean(0); u=nz_(np.cross(n,(1,0,0) if abs(n[0])<.8 else (0,1,0))); w=np.cross(n,u); v=v[np.argsort(np.arctan2((v-m)@w,(v-m)@u))]; r=np.linalg.norm(v-m,axis=1).mean(); j=m+(v-m)*max(.45,1-e/r); b,l=len(vs),len(v); vs+=list(v)+list(j); ar_+=[1.]*l+[0.]*l; fs+=[tuple(range(b+l,b+2*l))]+[(b+o,b+(o+1)%l,b+l+(o+1)%l,b+l+o) for o in range(l)]
    vs=np.array(vs); return (vs@T if T is not None else vs)+np.asarray(c),fs,ar_
def rocs_leger(L_,g=1,mousse=.40,vide=None):
    """la falaise de la vue à 360° : chaque grand bloc est taillé à plans francs, et des écailles de roche, couchées dans le même lit, en débordent tout autour"""
    R=R_(g); vs,fs,ar_,co,mo=[],[],[],[],[]; lit=M.Rotation(.16,3,'X')@M.Rotation(-.13,3,'Y')
    def pose(q,coul,m,noyau=False):
        if vide and not noyau and ((q[0][:,0]>vide[0])&(q[0][:,0]<vide[1])&(q[0][:,1]<vide[2])&(q[0][:,2]<vide[3])).any(): return   # l'entrée de la mine reste libre
        b=sum(map(len,vs)); vs.append(q[0]); fs.extend(tuple(k+b for k in f) for f in q[1]); ar_.extend(q[2]); co.append(np.tile(np.asarray(PIERRE)*coul,(len(q[0]),1))); mo.append(np.full(len(q[0]),m))
    for i,(x,y,z,a,b,h) in enumerate(L_):
        q=R_(g*31+i); S=np.array((a,b,h/2))*1.16; C=np.array((x,y,z+h/2)); D=nz_(q.normal(size=(15,3))*(1,1,.75)); k=q.uniform(.56,.82,15); B=np.r_[np.eye(3),-np.eye(3)]; N=np.r_[D,B]; kk=np.r_[k,np.full(6,.92)]; Nc,kc=N/S,kk
        if vide and z<vide[3]: dv,nv=max([(C[1]-vide[2],(0,-1,0)),(C[0]-vide[1],(-1,0,0)),(vide[0]-C[0],(1,0,0))]); Nc,kc=(np.r_[Nc,[nv]],np.r_[kc,dv]) if dv>.05 else (Nc,kc)
        pose(taille_(Nc,kc,None,C),R.uniform(.80,.95),mousse*.8,True)
        n=int(6+6*(a*b*h)**.5); az=q.uniform(0,tau); cap=.35+q.normal(0,.22)
        for j in range(n):   # réparties en spirale sur le pourtour et le dessus
            zz=1-1.55*(j+.5)/n; r=max(0,1-zz*zz)**.5; f=az+j*2.39996+q.normal(0,.12); u=np.array((r*cos(f),r*sin(f),zz)); m=(kk/np.maximum(N@u,1e-3)).min(); T=np.array(lit@M.Rotation(cap+q.normal(0,.13),3,'Z')@M.Rotation(q.normal(0,.07),3,'X')).T
            s=(a*b*h)**(1/3)*np.array((.42,.40,.27))*q.uniform(.72,1.25,3); E=nz_(q.normal(size=(7,3))*(1,1,.9)); pose(taille_(np.r_[B/np.maximum(s,.05),E/s.mean()],np.r_[np.ones(6),q.uniform(.84,1.16,7)],T,C+u*m*S*.91),R.uniform(.82,1.16),mousse*q.uniform(.5,1.5))
    V_=np.concatenate(vs); V_[:,2]=np.maximum(V_[:,2],-.05); o=en_pierre(objet('roc',V_.tolist(),fs,X.pierre,False),PIERRE); A=o.data.attributes; n=len(V_); A['robe'].data.foreach_set('color',np.c_[np.concatenate(co),np.ones(n)].ravel().astype('f4')); A['arete'].data.foreach_set('value',np.array(ar_,'f4')); A['mousse'].data.foreach_set('value',np.concatenate(mo).astype('f4')); print('falaise',len(fs),'facettes',flush=True); return [o]
def rocs_o(L_,g=1,mousse=.40,vide=None):
    """une falaise : de grands blocs de pierre brute empilés, chacun taillé à grands pans, débité par ses fentes en lits et en écailles : (x, y, z du pied, demi-largeur, demi-profondeur, hauteur)"""
    if LEGER: return rocs_leger(L_,g,mousse,vide)
    from scipy.spatial import cKDTree
    R=R_(g); O=[]
    for i,(x,y,z,a,b,h) in enumerate(L_):
        q=R_(g*31+i); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=4 if LEGER else 6,radius=1); p=np.array([v.co[:] for v in bm.verts]); fs=[tuple(v.index for v in f.verts) for f in bm.faces]; bm.free(); D=nz_(q.normal(size=(15,3))*(1,1,.75)); k=q.uniform(.54,.84,15); d=np.maximum(p@D.T,.04); m=-np.log(np.exp(-190*np.concatenate([k/d,np.ones((len(p),1))],1)).sum(1))/190; o=q.uniform(0,90); w=p*m[:,None]*np.array((a,b,h/2))*1.32
        # les pans : des cellules couchées le long des lits de la roche ; chacune est un plan incliné, en avant ou en retrait de ses voisines (une marche franche) ; quelques bords seulement s'ouvrent en fente sombre
        T_=np.array(M.Rotation(q.uniform(-.30,.30),3,'X')@M.Rotation(q.uniform(-.30,.30),3,'Y')); u=w@T_.T; e=np.zeros(len(p)); cr=np.zeros(len(p)); te=np.ones(len(p))
        for pas,re,pe,fe,la in((.74,.100,.30,.075,.022),(.31,.022,.20,.022,.012)):
            E=np.array((pas,pas,pas*.52)); B=np.array((a,b,h/2))*1.6; n=int(np.prod(2*B/E)*1.1)+8; C=q.uniform(-1,1,(n,3))*B; dd,ii=cKDTree(C/E).query(u/E,k=2); s=(dd[:,1]-dd[:,0])*pas*.5; i1,i2=ii[:,0],ii[:,1]
            r_=q.uniform(-1,1,n); pl=q.normal(0,pe,(n,3)); ou=q.uniform(0,1,n); f_=np.clip((ou[i1]+ou[i2]-1.05)*2.4,0,1); pan=lambda k:re*r_[k]+np.clip(((u-C[k])*pl[k]).sum(1),-re*1.3,re*1.3); k_=.5+.5*np.clip(s/.018,0,1)
            e+=pan(i1)*k_+pan(i2)*(1-k_)-fe*f_*np.exp(-(s/la)**2); cr=np.maximum(cr,(.25+.75*f_)*np.exp(-(s/la)**2)*(1. if pas>.5 else .5)); te*=1+(.14 if pas>.5 else .06)*q.uniform(-1,1,n)[i1]
        if not LEGER: e+=np.array([.016*perlin.noise(V(v*4.)+V((o,0,0)))+.010*perlin.noise(V(v*13.)) for v in w])
        w=w+p*e[:,None]; t_=q.uniform(-.3,.3); c,s=cos(t_),sin(t_)
        O.append(en_pierre(objet('roc',np.c_[x+w[:,0]*c-w[:,1]*s,y+w[:,0]*s+w[:,1]*c,z+h/2+w[:,2]].tolist(),fs,X.pierre,True),PIERRE*R.uniform(.86,1.10),mousse*R.uniform(.6,1.3),0.,.22)); A=O[-1].data.attributes
        col=np.c_[(np.asarray(PIERRE)*R.uniform(.88,1.10))[None,:]*(te*(1-.55*cr))[:,None],np.ones(len(p))]; A['robe'].data.foreach_set('color',col.ravel().astype('f4'))
    return O
def camp_mineurs(g=410):
    """le camp des mineurs : la falaise veinée d'or et d'obsidienne, la bouche de la mine sous son linteau au visage de pierre, le traîneau chargé, l'abri de palmes"""
    graine(g); random.seed(g); O=[]
    O+=rocs_o([(1.25,2.15,0,1.25,1.05,2.7),(2.55,1.55,0,.82,.95,2.1),(-.15,2.35,0,.95,.90,2.05),(1.95,.55,0,.90,.62,1.35),(.55,2.45,1.5,.92,.78,2.1),(1.85,2.05,1.7,.85,.80,1.55),(2.85,.55,0,.52,.60,1.0),(-.95,2.25,0,.55,.62,1.15),(1.35+.55*LEGER,1.25+.1*LEGER,.9,.72,.55,1.35)],g,vide=(-.42,1.26,1.30,1.50))
    # la bouche de la mine
    xm,ym=.42,1.12; O+=blocs_o([pv(xm+s*.72-.24,xm+s*.72+.24,ym-.34,ym+.34,z*.46,(z+1)*.46-.01) for s in(-1,1) for z in range(3)]+[pv(xm-1.08,xm+1.08,ym-.40,ym+.36,1.38,1.74)],g+1,.045,DALLE,mousse=.45)+[boite('noirm',xm-.50,xm+.50,ym+.10,ym+.35,0,1.40,X.noir,0)]; v=pierre_('visage',.0085); eclaircit(v,(1.1,1.04,.96)); O+=ici([v],(xm,ym-.44,1.58),0,1.35)+blocs_o([pv(xm-.40,xm+.40,ym-.24,ym+.30,1.74,2.02)],g+2,.05,PIERRE,mousse=.5)
    O+=[q for s in(-1,1) for q in perche((xm+s*.42,ym-.20,0),(xm+s*.40,ym-.20,1.32),.065,X.boisb_)]+perche((xm-.52,ym-.22,1.30),(xm+.52,ym-.22,1.30),.070,X.boisb_)+[q for s in(-1,1) for q in croise((xm+s*.41,ym-.22,1.28),(1,0,0),(0,0,1),.07,.018,2)]
    # les veines : l'or et l'obsidienne affleurent
    R=R_(g+4); bv=[(1.45,.02,.85),(1.70,.0,1.10),(2.05,-.02,.95),(2.35,.10,.60),(1.95,.75,1.75),(1.30,.80,2.05),(1.55,.78,1.95),(2.55,.62,1.65),(-.25,1.55,1.35),(-.55,1.62,.95),(.60,1.68,2.75),(.90,1.65,2.55),(.30,1.72,2.35)]
    for i,(x,y,z) in enumerate(bv): O+=[roc((x+R.normal(0,.10),y-.17*LEGER+R.normal(0,.03),z+R.normal(0,.10)),(R.uniform(.07,.15),R.uniform(.09,.14),R.uniform(.06,.13)),g*50+i*4+j,X.pepite if i%3 else X.obs) for j in range(4)]
    # l'abri, les corbeilles, le traîneau
    d=(-1.95,.95); O+=halle_o(.92,.72,0,1.62,.92,.34,d,g+5,(2,1),.36,3,noeuds=2,r=.085)+ici(OB.table_b_(1.2,.55,.62),(d[0],d[1]+.1,0))+[roc((d[0]-.3+.16*i,d[1]+.05*(-1)**i,.72),(.08,.07,.06),g*60+i,X.pepite) for i in range(4)]+eclats([(d[0]+.35,d[1]+.05,.70),(d[0]+.48,d[1]-.05,.70)],.08,g)+ici(guirlande((-.70,0,0),(.70,0,0),.11,.28,g),(d[0],d[1]-.80,1.52))
    O+=cour((-.25,-1.05),2.45,1.45,g+3); q=perche((-.42,-1.15,.10),(-.30,1.35,.34),.055,X.boisb_)+perche((.42,-1.15,.10),(.30,1.35,.34),.055,X.boisb_)+[k for i in range(6) for k in perche((-.46,-1.0+.28*i,.17+.022*i),(.46,-1.0+.28*i,.17+.022*i),.036,X.boisb_)]+[roc((R.uniform(-.26,.26),R.uniform(-.90,-.05),.30+.10*(i%3)),(.13,.12,.10),g*70+i,X.pepite if i%2 else X.obs) for i in range(16)]; O+=ici(q,(-.85,-1.35,0),.45)
    O+=panier_o((.95,-.55,0),.30,.36,'obs',g)+panier_o((1.55,-.85,0),.28,.32,'obs',g+1)+[roc((1.55+.14*cos(a),-.85+.14*sin(a),.36),(.08,.07,.06),g*80+int(a*10),X.pepite) for a in np.linspace(0,tau,7)[:-1]]+jarre_o((-2.75,-.25,0),.20,.48,0)+[k for x,y,a in((1.05,-1.65,.5),) for k in ici(perche((0,-.45,.05),(0,.45,.05),.030,X.boisc2)+ici(lame_obs((0,0,0),.52,.075,.05,g=g),(0,.42,.08),G)+tours((0,.42,.06),(0,1,0),.034,.10,.014),(x,y,0),a)]+eclats([(.35+.2*i,-1.95+.13*(i%3),.04) for i in range(6)],.09,g+5)
    O+=banniere_o((-2.95,-.75,0),2.8,.56,1.60,0,g+1)+banniere_o((3.70,-1.70,0),2.6,.54,1.50,.08,g+2)+ici(tenture_o(.50,1.05,.14,True,g+6,.03,.15,r=.034),(d[0]+1.05,d[1],1.55),G)[:0]
    O+=au_dos(g+31,lambda:banniere_o((-1.2,3.05,0),2.6,.54,1.5,pi,g+13)+massif((.8,3.25,0),.7,g+6,1)+massif((-2.4,2.6,0),.8,g+7,1))
    O+=massif((2.95,-.45,0),.75,g+1,2)+massif((-2.35,-2.15,0),.55,g+2,1)+massif((.65,-2.75,0),.48,g+3,1)+plante((2.05,.75,1.32),.55,9,g+4)+plante((.55,2.0,3.55),.60,10,g+5)+plante((2.6,1.35,2.05),.50,9,g+6)+lierre_o([((1.6,-.02,1.30),(0,-1,0),.6,.6),((2.72,.0,1.0),(.3,-1,0),.5,.4),((-.1,1.45,1.95),(0,-1,0),.8,.6),((3.1,1.2,1.9),(1,0,0),.9,.7),((1.35,.75,2.2),(0,-1,0),.5,.5)],g+3)+rochers_o([(2.75,-.05,.30),(1.45,-.15,.24),(-.55,1.15,.22),(-3.15,-1.55,.18),(1.55,-2.55,.20),(3.25,1.55,.30)],g)
    return O+sol_o((3.72,3.52),g,.87,lambda x,y:False,42,32)
# ============ LA FERME : LA MILPA
def pieds_mais(P,h,g=1,mur=0.):
    """les pieds de maïs : la tige, ses longues feuilles arquées, l'aigrette ; mur : 0 vert, 1 blond, avec ses épis"""
    R=R_(g); a_,b_,c_,l_,w_,co,cb=[[] for _ in range(7)]; O=[]; V1,V2,BL=ar(.060,.175,.018),ar(.120,.235,.026),ar(.440,.320,.075)
    for x,y,z in P:
        k=h*R.uniform(.82,1.15); az=R.uniform(0,tau); pen=R.normal(0,.05,2); d=nz_(ar(pen[0],pen[1],1)); col=(V1 if R.uniform()<.6 else V2)*R.uniform(.75,1.25); col=col*(1-mur*.55)+BL*mur*.55*R.uniform(.7,1.2)
        for q in(0,G): a_.append((x,y,z)); b_.append(d); c_.append((cos(az+q),sin(az+q),0)); l_.append(k); w_.append(.012+.014*h); co.append(col*.85); cb.append(.02)
        n=max(3,int(3+6*min(1,h)))
        for i in range(n): t=.12+.74*i/n; q=az+pi*i+R.normal(0,.35); u=ar(cos(q),sin(q),0); a_.append(ar(x,y,z)+d*k*t); b_.append(u*.62+ar(0,0,.80)); c_.append(ar(0,0,1)-u*.6); l_.append(k*R.uniform(.42,.62)); w_.append(.016+.020*h); co.append(col*R.uniform(.8,1.3)); cb.append(R.uniform(.45,.75))
        if h>.45:
            for i in range(5): q=az+tau*i/5; a_.append(ar(x,y,z)+d*k*.97); b_.append(ar(cos(q)*.45,sin(q)*.45,1)); c_.append((cos(q+1),sin(q+1),.2)); l_.append(.22*h); w_.append(.015); co.append(ar(.52,.36,.11)*R.uniform(.8,1.2)); cb.append(.3)
        if mur and R.uniform()<.75: q=az+R.uniform(-.5,.5); O+=epi_o((x+.03*cos(q),y+.03*sin(q),z+k*R.uniform(.44,.58)*(1.30 if h>.9 else 1.)),(cos(q)*.60,sin(q)*.60,.8),.27+.05*(h>.9),.047+.008*(h>.9),g+int(x*50+y*170)%9999)
    return lames('mais',a_,b_,c_,l_,w_,np.array(co),np.array(cb),0.,mat=X.feuille,n=6,pied=.75,bout=1.2,pli=.45,profil=lambda t:np.where(t<.15,.65+.35*t/.15,np.cos(np.clip((t-.15)/.85,0,1)*pi/2)**.7+.06))+O
def courges_sol(P,g=1,fruits=True):
    """les courges qui courent entre les pieds : de larges feuilles, des fruits"""
    R=R_(g); a_,b_,c_=[[] for _ in range(3)]; O=[]
    for x,y in P:
        for i in range(7): q=R.uniform(0,tau); d=R.uniform(.03,.20); a_.append((x+d*cos(q),y+d*sin(q),R.uniform(.07,.14))); b_.append((cos(q),sin(q),R.uniform(-.1,.35))); c_.append((R.normal(0,.2),R.normal(0,.2),1))
        if fruits and R.uniform()<.75: O+=courge((x+R.uniform(-.1,.1),y+R.uniform(-.1,.1),.035),R.uniform(.085,.14),int(R.integers(0,4)))
    n=len(a_); return lames('fcourge',a_,b_,c_,R.uniform(.11,.19,n),R.uniform(.055,.085,n),ar(.070,.170,.024)*R.uniform(.7,1.35,(n,1)),.25,0.,mat=X.feuille,n=5,pied=.7,bout=1.2,profil=lambda t:np.sin(np.clip(.12+t*.88,0,1)*pi)**.6)+O if n else O
def grenier_o(x0,x1,y0,y1,g=1):
    """le grenier à maïs : une claire-voie de rondins sur pilotis, pleine d'épis, son petit toit de palmes"""
    zp,h=.52,1.22; cx,cy=(x0+x1)/2,(y0+y1)/2; hx,hy=(x1-x0)/2,(y1-y0)/2; O=[]
    for x in(x0,x1):
        for y in(y0,y1): O+=perche((x,y,0),(x,y,zp+h),.080,X.brun)+[rond('chap',(x,y,zp-.13),[(.08,0),(.17,.02),(.17,.06),(.08,.08)],X.osier,14)]+tours((x,y,zp+h-.12),(0,0,1),.082,.14,.018)
    O+=madriers('planch',[((x0-.10,y0+(y1-y0)*(i+.5)/6,zp),(x1+.10,y0+(y1-y0)*(i+.5)/6,zp),(y1-y0)/6-.01,.06) for i in range(6)],X.boisb_,.01)+[q for k in range(5) for z in(zp+.14+k*.155,) for a,b in(((x0-.12,y0,z),(x1+.12,y0,z)),((x1,y0-.12,z+.07),(x1,y1+.12,z+.07)),((x0-.12,y1,z),(x1+.12,y1,z)),((x0,y0-.12,z+.07),(x0,y1+.12,z+.07))) for q in perche(a,b,.050,X.boisb_)]
    R=R_(g); O+=[boite('tas',x0+.08,x1-.08,y0+.08,y1-.08,zp+.03,zp+.80,X.mais,.05)]+[q for i in range(26) for q in epi_o((R.uniform(x0+.15,x1-.15),R.uniform(y0+.10,y1-.15),zp+.82+R.uniform(0,.08)),(R.normal(0,1),R.normal(0,1),.25),.22,.038,g+i,i%3==0)]
    return O+sabliere(hx,hy,zp+h,(cx,cy),.055,.16)+toit_maison(hx+.40,hy+.42,zp+h-.02,1.02,hx*.42,(cx,cy),3,g+20,vert=.12,noeuds=2)
def ferme(etape=3,g=420):
    """la milpa : les buttes de maïs, les haricots, les courges au sol ; le grenier de rondins, l'homme de paille ; etape 0 à 2 : le champ qui pousse"""
    graine(g); random.seed(g); R=R_(g); s=2.62; al=-.35; O=[]; Z_=[(-s+.14,al-.20,-s+.14,s-.14),(al+.20,s-.14,-s+.14,.36)]; Z_+=[(al+.20,s-.14,.62,s-.14)] if etape==0 else []; hb=lambda x,y,x0,x1,y0,y1:.13*max(0,.5+.5*cos((y-y0-.29)*tau/.58))*min(1,(x-x0)/.12,(x1-x)/.12)*min(1,(y1-y)/.06+.2)
    for x0,x1,y0,y1 in Z_:
        nx,ny=int((x1-x0)/.09),int((y1-y0)/.06); O.append(objet('buttes',[(x0+(x1-x0)*i/nx,y0+(y1-y0)*j/ny,.025+hb(x0+(x1-x0)*i/nx,y0+(y1-y0)*j/ny,x0,x1,y0,y1)+R.normal(0,.010)) for j in range(ny+1) for i in range(nx+1)],[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)],X.sol_nu,True))
        if not etape: continue
        h={1:.24,2:.62,3:1.06}[etape]; pas={1:.30,2:.29,3:.28}[etape]; P=[(x+R.normal(0,.03),y+R.normal(0,.02),.10) for y in np.arange(y0+.29,y1-.02,.58) for x in np.arange(x0+.16,x1-.08,pas)]; P=[q for q in P if not(etape==3 and q[0]>1.15 and q[1]<-1.35)]
        O+=pieds_mais(P,h,g+int(x0*10),{1:0.,2:.05,3:.42}[etape])
        if etape>1: O+=courges_sol([(x+R.normal(0,.08),y+R.normal(0,.03)) for y in np.arange(y0+.58,y1-.05,.58) for x in np.arange(x0+.2,x1-.1,.42 if etape==3 else .5)],g+9+int(x0*10),etape==3)
    # le bord : des pierres, une claie de branches
    q=s+.20; D_=[((al-.52,-q),(-q,-q)),((-q,-q),(-q,q)),((-q,q),(-.95,q)),((al+.52,-q),(q,-q)),((q,-q),(q,.62))]
    for k,(a,b) in enumerate(D_):
        a,b=ar(*a,0),ar(*b,0); L_=float(np.linalg.norm(b-a)); n=max(2,round(L_/.62)); d=(b-a)/L_
        for i in range(n+1): p=a+d*L_*i/n; O+=perche(tuple(p),tuple(p+ar(0,0,.50+R.normal(0,.04))),.040,X.boisb_)
        O+=[y for z in(.18,.38) for i in range(n) for y in perche(tuple(a+d*L_*(i-.08)/n+ar(0,0,z+R.normal(0,.02))),tuple(a+d*L_*(i+1.08)/n+ar(0,0,z+R.normal(0,.02))),.026,X.boisb_)]+rochers_o([(*(a+d*L_*u+ar(d[1],-d[0],0)*.10)[:2],R.uniform(.06,.12)) for u in R.uniform(0,1,int(L_/.4))],g+k)
    if etape==0: O+=[y for x,y_ in((-s*.98,-s*.98),(s*.98,-s*.98),(s*.98,s*.98),(-s*.98,s*.98)) for y in perche((x,y_,0),(x,y_,.75),.04,X.boisb_)]+perche((.55,-.35,.02),(.95,.25,1.05),.036,X.boisb_)+panier_o((.15,.35,.05),.24,.26,'mais',g)
    else:
        O+=cour((1.25,1.75),1.5,1.15,g+3)+grenier_o(.45,2.15,1.30,2.40,g+5)+ici(tenture_o(.50,1.05,.14,True,g+6,.03,.15,r=.034),(2.15+.12,1.85,1.66),G)+ici(tenture_o(.46,.95,.14,True,g+7,.03,.14,r=.034),(.75,1.30-.13,1.66))+au_dos(g+31,lambda:ici(tenture_o(.50,1.05,.14,True,g+13,.03,.15,r=.034),(1.3,2.53,1.66),pi)); ep=ici(mannequin_o((0,0,0),0,1),(1.05,-.62,.05),.22,1.02); O+=ep+[rond('chapeau',(1.05,-.62,1.66),[(.30,0),(.28,.03),(.14,.09),(.10,.20),(.001,.24)],X.osier,20)]
        O+=panier_o((.02,1.02,.04),.24,.28,'mais',3)+jarre_o((2.52,1.02,.02),.19,.44,0)
        if etape==3: O+=banniere_o((-s-.30,s-.10,0),2.7,.54,1.55,0,g+1)+panier_o((1.55,-1.85,.04),.28,.30,'mais',4)+panier_o((2.15,-2.05,.04),.26,.28,'courge',5)+[k for i,(x,y) in enumerate(((1.55,-2.35),(1.95,-1.55),(2.30,-1.65))) for k in courge((x,y,.03),.15,i)]
    O+=massif((3.25,1.35,0),.62,g+1,2 if etape else 1)+massif((-3.20,-1.75,0),.42,g+2,0)+massif((.45,-3.30,0),.42,g+3,1)+massif((3.05,2.65,0),.70,g+4,1)+massif((-3.05,2.95,0),.50,g+5,0)+rochers_o([(-3.35,1.2,.20),(3.30,-.8,.18),(-1.2,-3.40,.15)],g)
    if etape<3: O+=au_dos(g+35,lambda:banniere_o((-s-.30,s-.10,0),2.7,.54,1.55,0,g+1))   # (l'étendard de la ferme est planté dès le premier labour)
    return O+sol_o((3.80,3.60),g,.87,lambda x,y:abs(x-al)<.4 and y<-2.8,46,30)
# ============ LES CHANTIERS
def echafaud_o(x0,x1,y,h,n=3,sens=-1,g=1):
    """l'échafaud de bambou lié, devant un mur (y)"""
    X_=np.linspace(x0,x1,n); y1=y+sens*.95; R=R_(g); O=[]
    for x in X_: O+=[q for yy in(y+sens*.15,y1) for q in bambou((x+R.normal(0,.02),yy,-.02),(x,yy,h+(.85 if yy==y1 else .40)*R.uniform(.9,1.1)),.048,.48)]+perche((x,y+sens*.02,h),(x,y1+sens*.18,h),.042,X.boisb_)
    O+=[q for yy,z in((y+sens*.15,h-.06),(y1,h-.06),(y1,h+.55),(y1,h*.48)) for q in bambou((x0-.24,yy,z),(x1+.24,yy,z),.040,.5)]+bambou((x0,y1+sens*.06,.15),(X_[1],y1+sens*.06,h+.40),.036,.5)
    return O+madriers('plk',[((x0-.26+R.normal(0,.05),y+sens*(.27+.20*i),h+.06),(x1+.24+R.normal(0,.05),y+sens*(.27+.20*i),h+.06),.185,.045) for i in range(4)],X.boisc2,.008)+[q for x in X_ for yy in(y+sens*.15,y1) for z in((h-.04,h*.48) if yy==y1 else (h-.04,)) for q in croise((x,yy,z),(1,0,0),(0,0,1),.050,.016,2)]
def echelle_o(a,b,l=.42):
    a,b=ar(*a),ar(*b); L_=float(np.linalg.norm(b-a)); w=nz_(np.cross(b-a,ar(0,0,1)))*l/2; n=max(3,int(L_/.30)); return [q for s in(-1,1) for q in bambou(tuple(a+w*s),tuple(b+w*s),.040,.42)]+[q for i in range(n) for t in((i+.6)/n,) for q in perche(tuple(a+(b-a)*t-w*1.2),tuple(a+(b-a)*t+w*1.2),.028,X.boisb_)]
def bottes_palmes(p,a=0.,n=4,s=1.,g=1):
    """des bottes de palmes coupées, liées au pied"""
    R=R_(g); O=[]
    for i in range(n):
        x=(i%3-1)*.34+.10*(i//3); z=.06+.17*(i//3); k=46; P=np.c_[R.normal(x,.05,k),R.normal(-.55,.05,k),R.uniform(z,z+.14,k)]; D=np.c_[R.normal(0,.16,k),np.ones(k),R.uniform(-.02,.16,k)]; O+=lames('botte',P,D,np.tile([0,0,1.],(k,1)),R.uniform(.95,1.35,k),R.uniform(.022,.036,k),teintes_p(P,R,.30,g+i),.10,R.normal(0,.06,k),pied=.5,bout=1.25)+tours((x,-.36,z+.09),(0,1,0),.12,.10,.018)
    return ici(O,p,a,s)
def tas_pierres(p,a=0.,n=9,s=1.,g=1):
    """les blocs taillés, prêts à poser"""
    R=R_(g); B=[]
    for i in range(n): c=i%4 if i<8 else i-8+.5; z=(i//4)*.24; j=R.normal(0,.02,2); B.append(pv(c*.47-.94+j[0],c*.47-.52+j[0],-.24+j[1]+(.02 if i%2 else 0),.18+j[1],z,z+.235))
    return ici(blocs_o(B,g,.045,DALLE,mousse=.20),p,a,s)
def charpente_o(hx,hy,z,H,fx,c=(0,0),g=1,pans=2):
    """la charpente du toit : le faîte, les arêtiers, les chevrons, les pannes liées"""
    cx,cy=c; F0,F1=ar(cx-fx,cy,z+H),ar(cx+fx,cy,z+H); C=[ar(cx-hx,cy-hy,z),ar(cx+hx,cy-hy,z),ar(cx+hx,cy+hy,z),ar(cx-hx,cy+hy,z)]; O=bambou(tuple(F0-ar(.28,0,0)),tuple(F1+ar(.28,0,0)),.085,.5)+[q for a,b in zip(C,(F0,F1,F1,F0)) for q in bambou(tuple(a),tuple(b),.070,.5)]; k=max(3,int(2*hx/.55))
    for i in range(1,k): x=cx-hx+2*hx*i/k; t=min(1,(x-(cx-hx))/max(1e-6,hx-fx),(cx+hx-x)/max(1e-6,hx-fx)); O+=[q for s in(-1,1) for q in bambou((x,cy+s*hy,z),(x,cy+s*hy*(1-t),z+H*t),.045,.45)]
    for i in range(1,max(2,int(2*hy/.6))): y=cy-hy+2*hy*i/max(2,int(2*hy/.6)); t=1-abs(y-cy)/hy; O+=[q for s in(-1,1) for q in bambou((cx+s*hx,y,z),(cx+s*(hx-(hx-fx)*t),y,z+H*t),.045,.45)]
    for t in(.33,.66): e=ar(hx-(hx-fx)*t,hy*(1-t)); zz=z+H*t+.06; O+=[q for a,b in(((-1,-1),(1,-1)),((1,-1),(1,1)),((1,1),(-1,1)),((-1,1),(-1,-1))) for q in bambou((cx+a[0]*e[0],cy+a[1]*e[1],zz),(cx+b[0]*e[0],cy+b[1]*e[1],zz),.040,.45)]
    return O+[q for f in(F0,F1) for q in tours(tuple(f),(1,0,0),.10,.16,.022)]
def chantier_o(c=3.55,etape=0,g=430):
    """on bâtit : le terrain au cordeau et les premières pierres ; le socle, les poteaux et la charpente liée, l'échafaud ; les murs d'enduit et les palmes qui montent"""
    g=g+etape+(0 if c>3 else 10); graine(g); random.seed(g); gr=c>3; a=c; k=c/3.55; r=5.30 if gr else 3.62; hx,hy,cy=(3.05,1.75,.95) if gr else (1.95,1.22,.55); H=.62 if gr else .44; hm=2.05 if gr else 1.62; ht=1.70 if gr else 1.20; cc=(0,cy); y0=cy-hy; O=cour((0,cy-.25),hx+.85,hy+.95,g+3); px,py=hx-.24,hy-.22; dx,dy=px+.44,py+.44; fx=max(.35,dx-dy*1.02); nr=3 if gr else 2
    if etape==0:
        def saute(q): return (q[1]<cy-.2 and q[0]<hx*.35) or (q[0]<-hx*.6 and q[1]<cy+.5)
        O+=blocs_o(assises_o(hx,hy,0,.30,.02,1,.50,.34,g,centre=cc,saute=saute),g,.045,mousse=.20)+(blocs_o(assises_o(hx-.01,hy-.01,.30,.56,.02,1,.50,.34,g+1,centre=cc,saute=lambda q:saute(q) or q[0]<hx*.1),g+1,.045,mousse=.15) if gr else [])
        e=.42; C=[(-hx-e,y0-e),(hx+e,y0-e),(hx+e,cy+hy+e),(-hx-e,cy+hy+e)]; O+=[q for x,y in C for q in perche((x,y,0),(x,y,.95),.052,X.boisb_)]+[tube('cordeau',[(*p,.72),((p[0]+q[0])/2,(p[1]+q[1])/2,.66),(*q,.72)],.020,X.corde,res=2) for p,q in zip(C,C[1:]+C[:1])]+[EJ.grille('fanion_c',lambda u,v,x=p[0]+(q[0]-p[0])*t,y=p[1]+(q[1]-p[1])*t,d=nz_(ar(q[0]-p[0],q[1]-p[1],0)):ar(x,y,.67-.24*v)+d*(u-.5)*.17*(1-v*.8),4,4,X.bleu_uni,lambda u,v:(u,v),ep=.010) for p,q in zip(C,C[1:]+C[:1]) for t in((.14,.38,.62,.86) if gr else (.2,.5,.8))]
        O+=tas_grumes((-a*.55,-a*.80,0),G-.06,2.0*k+.15,3,.19*k+.02,g)+tas_pierres((a*.72,-a*.62,0),.12,9,1.02,g+5)+tas_pierres((.1,cy+.1,0),-.3,5,.9,g+6)+perche((-.6,cy-.5,.02),(-.1,cy-.1,.95),.035,X.boisb_)+panier_o((-1.0*k,cy+.1,0),.26,.24,'courge' if 0 else 'obs',g)[:0]+tas_bambous((-hx*.35,cy+.75*k,0),G,1.7*k+.3,4,g)
    else:
        O+=socle_o(hx,hy,H,cc,nr,.48,g,.05,mousse=.25)+ici(escalier_o(1.10*k+.10,4 if gr else 3,H,.26,g+20,.26,.10,.12,k=3,lb=.62,mousse=.25),(-hx*.42,y0+.04,0)); X_=np.linspace(-px,px,4 if gr else 3); P=[(x,y) for x in X_ for y in(-py,py)]+[(s*px,0) for s in(-1,1)]
        O+=[q for i,(x,y) in enumerate(P) for q in poteau_o((x,cy+y,H-.02),hm+.02,.105*k**.5,X.brun,(.90,),g=i)]+sabliere(px,py,H+hm,cc,.075)
        zt=H+hm+.02
        if etape==1: O+=charpente_o(dx-.08,dy-.08,zt,ht,fx,cc,g)+[q for i in(range(3) if gr else range(2)) for x0,x1 in((X_[i]+.12,X_[i+1]-.12),) if i!=(0) for q in ici([y for j in range(int((x1-x0)/.17)) for y in bambou((x0+.09+.17*j,0,0),(x0+.09+.17*j,0,hm*.52),.035,.35)]+[y for z in(.22,.60,.95) for y in perche((x0,-.04,z*hm*.52/1.05),(x1,-.04,z*hm*.52/1.05),.024,X.boisb_)],(0,cy-py,H))]+mur_enduit((px-.02,cy-py+.1),(px-.02,cy+py-.1),H,hm*.42,bande=(.14,.0))
        else:
            xa,xb,ya,yb=-px+.12,px-.12,cy-py+.18,cy+py-.10; s0=-hx*.42-xa; O+=murs_o(xa,xb,ya,yb,H,hm-.04,(s0-.46,s0+.46,1.40),(.14,.60),(7 if gr else 5,5 if gr else 4),g+30)+ici(porte_o(.92,1.38,g+3),(xa+s0,ya,H)); O+=charpente_o(dx-.08,dy-.08,zt,ht,fx,cc,g)
            # les palmes : l'arrière couvert, la façade à mi-pente
            z0=H+hm-.02; P4=[ar(-dx,cy-dy,z0),ar(dx,cy-dy,z0),ar(dx,cy+dy,z0),ar(-dx,cy+dy,z0)]; F0,F1=ar(-fx,cy,z0+ht),ar(fx,cy,z0+ht); m=lambda p,q,t:tuple(p+(q-p)*t); t_=.52
            O+=versant(tuple(P4[0]),m(P4[0],P4[1],.60),m(m_(P4[0],F0,t_),m_(P4[1],F1,t_),.60),tuple(m_(P4[0],F0,t_)),2,g+40,vert=.22)+versant(m(P4[0],P4[1],.60),tuple(P4[1]),tuple(m_(P4[1],F1,.26)),m(m_(P4[0],F0,.26),m_(P4[1],F1,.26),.60),1,g+41,vert=.25)+versant(tuple(P4[1]),tuple(P4[2]),tuple(m_(P4[2],F1,t_)),tuple(m_(P4[1],F1,t_)),2,g+42,vert=.22)+aretier(tuple(P4[1]),tuple(m_(P4[1],F1,.30)),g+43,1,vert=.2)+aretier(tuple(P4[0]),tuple(m_(P4[0],F0,t_)),g+44,2,vert=.2)
            O+=au_dos(g+50,lambda:versant(tuple(P4[2]),tuple(P4[3]),tuple(F0),tuple(F1),4 if gr else 3,g+45,vert=.18)+versant(tuple(P4[3]),tuple(P4[0]),tuple(F0),tuple(F0),4 if gr else 3,g+46,vert=.18)+aretier(tuple(P4[2]),tuple(F1),g+47,4,vert=.15)+aretier(tuple(P4[3]),tuple(F0),g+48,4,vert=.15))+ici(tenture_o(.60*k+.05,1.20*k+.1,.14,True,g+9,.03,.16,r=.036),(px+.14,cy-.2,H+hm-.12),G)
        O+=echafaud_o(hx*.18,hx+.12,y0-.12,H+hm*.46,3 if gr else 2,-1,g)+echelle_o((hx*.18-.55,y0-1.35,0),(hx*.18-.42,y0-.72,H+hm*.46+.5))+au_dos(g+60,lambda:echafaud_o(-hx*.6,hx*.3,cy+hy+.12,H+hm*.5,3 if gr else 2,1,g+1))
        O+=bottes_palmes((a*.93,-a*.62,0),.15,5 if gr else 4,.95*k+.05,g+7)+tas_bambous((-a*.62,-a*.92,0),G-.10,1.9*k+.2,4,g+2)+(tas_pierres((-a*1.0,-a*.35,0),G+.1,7,.9,g+8) if gr else [])+copeaux_o(-a*.5,a*.3,-a*1.05,-a*.6,24,g)+(corde_lovee((.15,-a*.98,0),.22,g) if gr else [])
    O+=banniere_o((-a*1.12,-a*.52,0),3.0 if gr else 2.3,.60 if gr else .48,1.70 if gr else 1.30,0,g+1)
    O+=rochers_o([(r*.88*cos(t),r*.88*sin(t),.18+.05*(i%3)) for i,t in enumerate((-1.25,-.05,2.95,1.2,2.2))],g)+massif((r*.86*cos(.35),r*.86*sin(.35),0),.62*k+.1,g+1,1)+massif((r*.86*cos(2.55),r*.86*sin(2.55),0),.62*k+.1,g+2,1)+massif((r*.88*cos(-.55),r*.88*sin(-.55),0),.50*k+.1,g+3,0)+massif((r*.88*cos(-2.05),r*.88*sin(-2.05),0),.50*k+.1,g+4,1)
    return O+sol_o((r,r*.97),g,.87,lambda x,y:False,58 if gr else 42,40 if gr else 30)
def m_(p,q,t): return p+(q-p)*t
PLANS2={'caserne':(avec(caserne),17.0,16.0,7.2,10.4),'archerie':(avec(archerie),*P3),'ecurie':(avec(ecurie),*P3),'atelier-siege':(avec(atelier_siege),17.0,16.0,7.2,10.4),'temple':(avec(temple),17.4,16.2,7.4,10.6),'moulin':(avec(moulin),*P2)}
PLANS2|={'camp-bucherons':(avec(camp_bucherons),*P2),'camp-mineurs':(avec(camp_mineurs),*P2),'ferme':(avec(ferme),*P2),**{f'champ-{e}':(avec(ferme,etape=e),*P2) for e in range(3)}}
PLANS2|={**{f'chantier-grand-{e}':(avec(chantier_o,c=3.55,etape=e),15.4,11.6,7.2,6.2) for e in range(3)},**{f'chantier-petit-{e}':(avec(chantier_o,c=2.25,etape=e),11.0,9.4,5.2,5.0) for e in range(3)}}
