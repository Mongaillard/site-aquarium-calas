# remparts.py <peuple> [fils] : les murs, le portail et les tours d'un rempart, sur une seule planche (jeu/assets/<peuple>/remparts.webp)
#
# Le rempart du jeu se compose case par case (js/remparts-dessin.js) : des BANDES continues, coupées à la case (droites et biaises, quatre
# variantes à la suite), des NŒUDS posés par-dessus aux angles, aux bouts et de part et d'autre d'un portail, et le portail, tendu entre deux nœuds.
#
# UN NOUVEAU PEUPLE donne une entrée à PEUPLES : ses matières et ses six pièces, rien d'autre. Repère : le sol à z=0, le mur couché le long de X, son
# dehors vers -Y (le dedans pareil) ; une unité vaut 13 pixels monde. États : 0 achevé, 1 abîmé, 2 chantier bas, 3 chantier haut.
#   module(l,v,e)   un pan de mur de longueur l, centré, variante v (0 à 3) ; seul son bord gauche porte un contrefort (le voisin porte le suivant)
#   joint(e)        le nœud discret d'un coude à 45° (8 pans, rayon 1), à hauteur du mur      tourelle(e)  la tour carrée d'un angle ou d'un bout (demi-côté 1)
#   tour_porte(e)   la tour qui borde un portail                                              porte(l,o,e) le portail entre deux tours distantes de l ; o : 0 fermé à 1 ouvert
#   vantail(l,h)    un battant, gonds en x=0, qui s'étend vers +X                             tour()       la tour de guet prise dans la ligne : un bastion et son fût
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from batis import *
import solariens as SO
from chantier import mur_brut,tas_pierres,tas_bois
T=32/MONDE; P=T/sin(ELEV)            # une case : sa largeur, et sa profondeur au sol — vue de 40°, elle paraît carrée à l'écran
ORI={'eo':(T,0.0),'ns':(P,-pi/2),'d1':(math.hypot(T,P),-math.atan2(P,T)),'d2':(math.hypot(T,P),math.atan2(P,T))}   # longueur d'un pan, et où il va : est, sud, sud-est, nord-est
VUE=sin(ELEV)                        # de combien la vue classique écrase le sol en profondeur (la vue à 360°, remparts360.py, y met 1)
HAUT=3.20; EP=.46; N_=.98            # le mur : sa hauteur, sa demi-épaisseur ; le demi-côté d'un nœud
G=pi/2
def deux(f): return f()+ici(f(),(0,0,0),pi)                 # la même pièce sur les deux faces du mur
def quatre(f): return [o for k in range(4) for o in ici(f(),(0,0,0),k*G)]
def dalles(a,b,z,mat=None):                                 # le dallage d'une terrasse
    nx,ny=round(a/.36),round(b/.36); return [amas('dalles',[((-a+(i+.5+(j%2)*.0)*2*a/nx,-b+(j+.5)*2*b/ny,z+U(0,.012)),(a/nx-.014,b/ny-.014,.014),0) for i in range(nx) for j in range(ny) if (i*7+j*3)%q==r_],m,.006) for q,r_,m in((2,0,mat or X.pave2),(2,1,X.claveau))]+[boite('dalf',-a,a,-b,b,z-.02,z+.004,X.mur2,0)]
def cailloux(x0,x1,y,n,s=(.07,.20),mat=None):               # les pierres tombées au pied d'un mur abîmé
    O=[]
    for i in range(n): r=U(*s); O.append(pierre((U(x0,x1),y+U(-.25,.25),0),r,3000+i*17+int(y*10),False)); mat and (O[-1].data.materials.clear(),O[-1].data.materials.append(mat))
    return O
def breche(l,v,mat,haut=HAUT,fond=.50,larg=.30):
    """le corps d'un mur abîmé : ses deux bords sont intacts, le milieu est tombé en escalier (rangs de pierres)"""
    c=l*(.5+(.06 if v%2 else -.05)); w=l*larg; H=lambda x: haut*(fond+(1-fond)*min(1,max(0,(abs(x-c)-w*.35)/(w*.65)))**1.2)
    return mur_brut((-l/2,0),(l/2,0),lambda s:min(haut-.16,H(s*l)) if abs(s*l-c)<w else -1,EP-.02,(),.50,.31),c-l/2,w
def crans(P,mat,b=.03,nom='mer'): return [amas(nom,P,mat,b)] if P else []
def etais(l,h,y=-1):
    """perches et plancher devant un pan en travaux"""
    e=y*(EP+.42); O=[]
    for x in(-l*.30,l*.30): O+=[tube('perche',[(x,e,0),(x+U(-.04,.04),e,h+U(.35,.55))],.050,X.poutre,res=2),tube('trav',[(x,e+y*.12,h*.62),(x,y*.1,h*.62)],.035,X.poutre,res=2)]
    return O+[amas('pl',[((U(-.05,.05),e-y*(.10+.17*k),h*.62+.06),(l*.38,.078,.022),U(-.02,.02)) for k in range(2)],X.boisc2,.006),tube('lis',[(-l*.40,e,h*.98),(l*.40,e,h*.98)],.034,X.poutre,res=2)]
# ======== ATLANTES : pierre pâle, toit bleu sur le chemin de ronde, contreforts et bannières
def atl_contrefort(x,h=HAUT-.52): return deux(lambda:[boite('ctf',-.19,.19,-EP-.24,-EP+.05,0,h-.22,X.mur,.035),biseaute('ctt',[(a,b,h-.24+(c)) for a,b,c in((-.22,-EP-.28,0),(.22,-EP-.28,0),(.22,-EP+.02,0),(-.22,-EP+.02,0),(-.22,-EP-.28,.05),(.22,-EP-.28,.05),(.22,-EP+.02,.26),(-.22,-EP+.02,.26))],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],X.blanc,.02),boite('ctp',-.26,.26,-EP-.31,-EP+.05,0,.44,X.mur2,.045)]) if x is None else ici(atl_contrefort(None,h),(x,0,0))
def atl_toit(x0,x1,z=HAUT+.08,m=.72,deb=.30):
    O=[]
    for s in(-1,1): a,b=((x0,-1),(x1,-1)) if s<0 else ((x1,1),(x0,1)); O+=pan_tuiles((a[0],a[1]*(EP+deb),z),(b[0],b[1]*(EP+deb),z),(b[0],0,z+m),(a[0],0,z+m),.246,.30)
    return O+faitiere((x0,0,z+m+.03),(x1,0,z+m+.03),.095)
def atl_corps(x0,x1):
    O=[boite('mu',x0,x1,-EP,EP,0,HAUT,X.mur,0),boite('so',x0,x1+.004,-EP-.10,EP+.10,0,.40,X.mur2,0),boite('co',x0,x1+.008,-EP-.14,EP+.14,HAUT-.06,HAUT+.09,X.blanc,0),boite('riv',x0,x1,-EP-.20,EP+.20,HAUT+.05,HAUT+.12,X.poutre,0)]
    return O+[boite('fr',x0,x1+.004,-EP-.025,EP+.025,HAUT-.40,HAUT-.18,X.drap,0),boite('fi',x0,x1+.006,-EP-.045,EP+.045,HAUT-.45,HAUT-.40,X.dore,0)]
def atl_module(l,v,e):
    if e==2: return mur_brut((-l/2,0),(l/2,0),lambda s:.95+.35*sin(s*7+v*2),EP,(),.52,.30)+(tas_pierres((l*.10,-1.05,0),.2,s=.17) if v%2==0 else tas_bois((0,-1.02,0),.08,1.2))
    if e==3: return mur_brut((-l/2,0),(l/2,0),lambda s:2.35+.30*sin(s*6+v*2),EP,(),.52,.30)+deux(lambda:[boite('so',-l/2,l/2,-EP-.10,-EP+.02,0,.40,X.mur2,0)])+etais(l,2.3)
    if e==1:
        B,c,w=breche(l,v,X.brute); O=B+atl_corps(-l/2,c-w*.92)+atl_corps(c+w*.92,l/2)+[boite('so',c-w*.92,c+w*.92,-EP-.10,EP+.10,0,.40,X.mur2,0)]+atl_contrefort(-l/2)
        O+=atl_toit(-l/2,c-w*1.05)+atl_toit(c+w*1.05,l/2)+[tube('chv',[(c-w*1.05,0,HAUT+.75),(c-w*.35,.05,HAUT+.52)],.05,X.poutre,res=2),tube('chv',[(c+w*1.1,-.3,HAUT+.2),(c+w*.45,-.42,HAUT-.35)],.045,X.poutre,res=2)]
        return O+cailloux(c-w,c+w,-EP-.42,8)+cailloux(c-w,c+w,EP+.42,5)
    O=atl_corps(-l/2,l/2)+atl_toit(-l/2,l/2)+atl_contrefort(-l/2)
    if v%2==0: O+=deux(lambda:ici(fanion(.50,1.55),(0,-EP+.02,HAUT-.42)))
    else: O+=deux(lambda:meurtriere(0,1.30,-EP,.72))
    if l>3.4: O+=deux(lambda:meurtriere(-l*.27,1.30,-EP,.66)+meurtriere(l*.27,1.30,-EP,.66))
    if v==3: O+=lierre(.95,1.6,(l*.22,-EP-.05,HAUT-.35))
    if v==1: O+=lierre(.7,1.1,(-l*.24,-EP-.05,1.25))
    return O
def atl_couronne(a,z,tombes=(),mat=None):
    """la terrasse crénelée d'une tour carrée : corbeaux, dalle, parapet et merlons (tombes : ceux qui manquent)"""
    e=a+.24; O=[amas('corb',[c for i in range(5) for t in(-1,1) for c in(((-a*.8+i*a*.4,t*(a+.10),z-.14),(.075,.16,.13),0),((t*(a+.10),-a*.8+i*a*.4,z-.14),(.16,.075,.13),0))],X.claveau,.02),boite('pl',-e,e,-e,e,z,z+.15,X.blanc,.03),amas('plq',[((-e+.2+(i+.5)*(2*e-.4)/8,0,z+.165),((e-.2)/8-.008,e-.2,.012),0) for i in range(8)],X.boisc2,.004)]; k=0; Q=[];C=[]
    for g in range(4):
        R=M.Rotation(g*G,3,'Z'); O+=ici([boite('par',-e+.02,e-.02,-e+.01,-e+.22,z+.14,z+.42,X.mur,.02)],(0,0,0),g*G)
        for i in range(3):
            k+=1; x=-e+.20+i*(2*e-.40)/3
            if k in tombes: continue
            c=R@V((x,-e+.115,z+.60)); Q.append((tuple(c),(.20,.115,.20),g*G)); C.append(((c.x,c.y,z+.82),(.235,.15,.04),g*G))
    return O+crans(Q,X.mur)+crans(C,X.blanc,.02,'merc')
def atl_fut(a,h):
    O=[boite('fut',-a,a,-a,a,0,h,X.mur,.03),boite('pied',-a-.13,a+.13,-a-.13,a+.13,0,.46,X.mur2,.05),boite('fr',-a-.03,a+.03,-a-.03,a+.03,h-.52,h-.28,X.drap,0),boite('fi',-a-.055,a+.055,-a-.055,a+.055,h-.57,h-.52,X.dore,.008)]; n=int((h-1.1)/.33)
    return O+[amas('chaine',[((sx*(a-.06),sy*(a-.06),.48+(i+.5)*.33),((.17,.10)[(i+(sx*sy>0))%2],(.10,.17)[(i+(sx*sy>0))%2],.155),0) for sx in(-1,1) for sy in(-1,1) for i in range(n)],X.claveau,.015)]
def noeud_brut(a,h,e,etage=1):
    q=a-.26; O=[o for k in range(4) for o in ici(mur_brut((-q,-q),(q,-q),lambda s:h+.18*sin(s*8+k*2),.26,(),.52,.30),(0,0,0),k*G)]+[boite('rem',-a+.3,a-.3,-a+.3,a-.3,0,h-.25,X.sable,0)]
    if e==3: O+=[tube('pch',[(x,y,0),(x*.98,y*.98,h+.8)],.05,X.poutre,res=2) for x in(-a-.35,a+.35) for y in(-a-.35,)]+[tube('lis',[(-a-.5,-a-.35,z),(a+.5,-a-.35,z)],.036,X.poutre,res=2) for z in(h*.55,h+.3)]+[amas('pl',[((0,-a-.24+.15*k,h*.55+.05),(a+.3,.07,.02),0) for k in range(2)],X.boisc2,.006)]
    return O
def atl_tourelle(e):
    h=4.15
    if e>1: return noeud_brut(N_,(1.05,2.9)[e-2],e)
    O=atl_fut(N_,h)+atl_couronne(N_,h,(2,3,7,11) if e else ())+quatre(lambda:ici(fanion(.62,1.85),(0,-N_+.01,h-.58)))
    return O+(cailloux(-1.2,1.2,-N_-.45,8) if e else [])
def atl_joint(e):
    r=1.0; h=HAUT
    if e>1: return noeud_brut(.84,(1.0,2.45)[e-2],e)
    O=[prisme('jf',(0,0,0),r,r,h,X.mur,8,.03),prisme('jp',(0,0,0),r+.13,r+.10,.42,X.mur2,8,.045),prisme('jr',(0,0,h-.40),r+.03,r+.03,.22,X.drap,8,0),prisme('ji',(0,0,h-.45),r+.055,r+.055,.05,X.dore,8,0),prisme('jc',(0,0,h-.06),r+.16,r+.20,.16,X.blanc,8,.025)]
    R=r+.36; z=h+.09; t=z+1.02; A=[(R*cos(tau*i/8+pi/8),R*sin(tau*i/8+pi/8),z) for i in range(8)]
    for i in range(8):
        if e and i in(5,6): continue
        O+=pan_tuiles(A[i],A[(i+1)%8],(0,0,t),(0,0,t),.20,.27)
    for i in range(8):
        if not(e and i==6): O+=faitiere(V(A[i])+V((0,0,.03)),(0,0,t+.03),.055)
    return O+epi((0,0,t),.48)+[o for i in(4,5,6,7) for o in ici(meurtriere(0,1.35,0,.66),(r*cos(pi/8)*cos(tau*i/8+.0),r*cos(pi/8)*sin(tau*i/8),0),tau*i/8+G)]+(cailloux(-1,1,-1.45,6) if e else [])
def atl_tour_porte(e):
    a=1.06; h=4.75
    if e>1: return noeud_brut(a,(1.1,3.2)[e-2],e)
    O=atl_fut(a,h)+atl_couronne(a,h,(2,8) if e else ())+quatre(lambda:ici(fanion(.72,2.2),(0,-a+.01,h-.58)))
    z=h+.17; O+=[prisme('tb',(0,0,z),.88,.86,.86,X.mur,8,.03),prisme('tf',(0,0,z+.72),.90,.90,.15,X.drap,8,0),prisme('tc',(0,0,z+.86),.95,1.0,.12,X.blanc,8,.02)]+coupole((0,0,z+.98),.94,1.0,20,7,8,.70)
    return O
def atl_vantail(l,h):
    n=max(4,int(l/.17)); return [amas('vant',[(((i+.5)*l/n,0,h*.5*(1-.16*((i+.5)/n<.0))),(l/n/2-.008,.05,h/2),0) for i in range(n)],X.planche,.012),amas('pent',[((l*.46,s*.055,h*k),(l*.44,.018,.045),0) for k in(.18,.50,.82) for s in(-1,1)],X.dore,.008)]+spheres([(l*.86,s*.09,h*.45) for s in(-1,1)],.06,X.dore)
def atl_porte(l,o,e):
    w=l-2*1.0; b=min(2.05,w-.42); h=2.75; H_=4.0; E_=.62
    if e>1: return [x for s in(-1,1) for x in mur_brut((s*w/2,0),(s*b/2,0),lambda q:(1.0,2.7)[e-2]+.2*sin(q*9),E_*.8,(),.5,.30)]+(tas_pierres((0,-1.2,0),.2,s=.17) if e==2 else [tube('cin',[(b/2*cos(q),y,1.9+b/2*sin(q)) for q in(0,.6,1.2,1.94,2.54,pi)],.05,X.boisc2,res=2) for y in(-E_*.6,E_*.6)]+[tube('ceb',[(s*b*.45,y,0),(s*b*.45,y,1.9)],.05,X.poutre,res=2) for s in(-1,1) for y in(-E_*.6,E_*.6)]+[tube('tir',[(-b/2,y,1.9),(b/2,y,1.9)],.045,X.poutre,res=2) for y in(-E_*.6,E_*.6)])
    O=[panneau('pf',w,H_,2*E_,[(0,-.4,b,h+.4)],X.mur)]+deux(lambda:arc_claveaux(0,0,b,h,-E_,.24,.12,11)+[boite('fr',-w/2,w/2,-E_-.03,-E_+.05,H_-.42,H_-.20,X.drap,0),boite('fi',-w/2,w/2,-E_-.05,-E_+.05,H_-.47,H_-.42,X.dore,.008)]+coquille((0,-E_-.10,h+.40),.30))+[boite('co',-w/2,w/2,-E_-.16,E_+.16,H_-.06,H_+.10,X.blanc,.03)]
    O+=[x for s in(-1,1) for x in pan_tuiles((-w/2*(-s),s*(E_+.30),H_+.10),(w/2*(-s),s*(E_+.30),H_+.10),(w/2*(-s),0,H_+.95),(-w/2*(-s),0,H_+.95),.246,.30)]+faitiere((-w/2,0,H_+.98),(w/2,0,H_+.98),.10)
    if l>3: O+=deux(lambda:[o_ for s in(-1,1) for o_ in ici(fanion(.46,1.5),(s*(b/2+(w-b)/4+.05),-E_+.01,H_-.50))]) if (w-b)/2>.62 else []
    return O+[x for s in(-1,1) for x in battant(atl_vantail,b,h-.02,s,o,E_)]+[boite('seuil',-b/2,b/2,-E_-.25,E_+.25,0,.05,X.pave2,.02)]
def battant(f,b,h,s,o,E_):
    """un des deux battants : fermé, il est au milieu du passage ; ouvert, il se rabat vers le dedans (+Y) et dépasse du mur"""
    a=o*1.88; return ici(f(b/2-.02,h),(s*b/2,E_*.35+o*(E_*.55),0),(pi if s>0 else 0)+(a if s<0 else -a))
def atl_tour():
    import atlantes; a=30/MONDE; b=30/VUE/MONDE; h=3.55; O=[boite('bas',-a,a,-b,b,0,h,X.mur,.04),boite('bap',-a-.12,a+.12,-b-.12,b+.12,0,.50,X.mur2,.05),boite('bfr',-a-.03,a+.03,-b-.03,b+.03,h-.46,h-.22,X.drap,0),boite('bfi',-a-.055,a+.055,-b-.055,b+.055,h-.51,h-.46,X.dore,.008),boite('bpl',-a-.18,a+.18,-b-.18,b+.18,h-.02,h+.14,X.blanc,.03)]+dalles(a-.20,b-.20,h+.14)
    c=[(-a-.04,-b-.04),(a+.04,-b-.04),(a+.04,b+.04),(-a-.04,b+.04)]
    for i in range(4): O+=creneaux(c[i],c[(i+1)%4],h+.12,X.mur,.46,.34,.14,.46,True)
    for x in(-a*.52,a*.52): O+=ici(fanion(.72,1.9),(x,-b+.01,h-.52))
    O+=meurtriere(0,1.35,-b,.72)
    O+=brasero((-1.55,-2.55,h+.17),.60)+brasero((1.55,-2.55,h+.17),.60)+ici(caisse((0,0,0),.40,.2)+tonneau((.48,.10,0),.19,.50),(1.30,2.55,h+.17))+carquois((-1.60,2.60,h+.17))
    return O+ici(atlantes.tour_guet(False),(0,.10,.95),TOUR)
# ======== SOLARIENS : grès doré en talus, frises peintes, merlons arrondis, soleils d'or
KT=.10
def sol_corps(x0,x1):
    k=KT; O=[biseaute('mu',[(x0,-EP-k,0),(x1,-EP-k,0),(x1,EP+k,0),(x0,EP+k,0),(x0,-EP,HAUT),(x1,-EP,HAUT),(x1,EP,HAUT),(x0,EP,HAUT)],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],X.mur,0),boite('so',x0,x1+.004,-EP-k-.07,EP+k+.07,0,.34,X.mur2,0),boite('cr',x0,x1+.006,-EP-.10,EP+.10,HAUT-.05,HAUT+.09,X.creme,0),boite('ch',x0,x1,-EP+.12,EP-.12,HAUT+.08,HAUT+.10,X.crepi2,0)]
    n=max(1,round((x1-x0)/(T/20))); d=(x1-x0)/n; C=(X.drap,X.drap,X.creme,X.turq,X.creme)
    for m in(X.drap,X.creme,X.turq): O+=crans([((x0+(i+.5)*d,0,HAUT-.30),(d/2+.001,EP+.034,.12),0) for i in range(n) if C[i%5] is m],m,0,'muf')   # la frise peinte
    return O+[boite('frb',x0,x1+.008,-EP-.055,EP+.055,z,z+.045,X.dore,0) for z in(HAUT-.46,HAUT-.18)]
def sol_merlons(x0,x1,saute=lambda x:False):
    n=max(1,round((x1-x0)/(T/3))); pas=(x1-x0)/n; Q=[]
    for i in range(n):
        x=x0+(i+.5)*pas
        if saute(x): continue
        for s in(-1,1): Q+=[((x,s*(EP-.03),HAUT+.27),(.21,.10,.20),0),((x,s*(EP-.03),HAUT+.49),(.13,.096,.075),0)]
    return crans(Q,X.creme,.035)
def sol_contrefort(x): return ici(deux(lambda:[biseaute('ctf',[(-.24,-EP-.42,0),(.24,-EP-.42,0),(.24,-EP+.05,0),(-.24,-EP+.05,0),(-.17,-EP-.10,HAUT-.62),(.17,-EP-.10,HAUT-.62),(.17,-EP+.05,HAUT-.62),(-.17,-EP+.05,HAUT-.62)],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],X.crepi,.04)]),(x,0,0))
def sol_module(l,v,e):
    if e==2: return mur_brut((-l/2,0),(l/2,0),lambda s:.95+.35*sin(s*7+v*2),EP+.05,(),.62,.33)+(tas_pierres((l*.10,-1.10,0),.2,s=.17) if v%2==0 else tas_bois((0,-1.05,0),.08,1.2))
    if e==3: return mur_brut((-l/2,0),(l/2,0),lambda s:2.35+.30*sin(s*6+v*2),EP+.03,(),.62,.33)+etais(l,2.3)
    if e==1:
        B,c,w=breche(l,v,X.brute); O=B+sol_corps(-l/2,c-w*.92)+sol_corps(c+w*.92,l/2)+[boite('so',c-w*.92,c+w*.92,-EP-KT-.07,EP+KT+.07,0,.34,X.mur2,0)]+sol_contrefort(-l/2)
        return O+sol_merlons(-l/2,l/2,lambda x:abs(x-c)<w*1.1)+cailloux(c-w,c+w,-EP-.5,8,mat=X.brute)+cailloux(c-w,c+w,EP+.5,5,mat=X.brute)
    O=sol_corps(-l/2,l/2)+sol_merlons(-l/2,l/2)+sol_contrefort(-l/2); p=math.atan(KT/HAUT); f=lambda z:-EP-KT*(1-z/HAUT)
    if v%2==0: O+=deux(lambda:penche(fanion(.50,1.55),(0,f(2.7)+.03,HAUT-.44),'X',-p))
    elif v==1: O+=deux(lambda:SO.soleil((0,f(1.7)-.01,1.75),.46))
    else: O+=deux(lambda:SO.glyphes(1.15,1.35,(0,f(.9)-.005,.72),0,p,.19,3))
    if l>3.4: O+=deux(lambda:[o for s in(-1,1) for o in SO.baie(s*l*.29,1.25,.17,.62,f(1.5)-.01,False)])
    return O
def sol_tour_(a,h,e,tombes=()):
    k=.13; p=math.atan(k/h); O=[SO.talus('ta',-a,a,-a,a,0,h,k,X.mur,.03),SO.talus('tas',-a-.09,a+.09,-a-.09,a+.09,0,.36,.02,X.mur2,.03)]+[tube('tor',[(x*a,y*a,.34),(x*(a-k),y*(a-k),h)],.055,X.creme,res=3) for x in(-1,1) for y in(-1,1)]+SO.corniche(-a+k,a-k,-a+k,a-k,h,.28,.20); z=h+.38; q=a-k+.10
    O+=[boite('dal',-q,q,-q,q,z-.02,z+.10,X.creme,.02)]+SO.frise(-a+k*.8,a-k*.8,-a+k*.8,a-k*.8,h-.42,.17); Q=[]; n=0
    for g in range(4):
        for i in range(2):
            n+=1
            if n in tombes: continue
            c=M.Rotation(g*G,3,'Z')@V(((-.30,.30)[i]*a*1.05,-q+.10,0)); Q+=[((c.x,c.y,z+.27),(.19,.10,.18),g*G),((c.x,c.y,z+.47),(.12,.096,.07),g*G)]
    O+=crans(Q,X.creme,.035)+[o for x in(-1,1) for y in(-1,1) if not(e and x>0 and y<0) for o in [boite('pic',x*(q-.12)-.15,x*(q-.12)+.15,y*(q-.12)-.15,y*(q-.12)+.15,z+.08,z+.46,X.creme,.02)]+pointe((x*(q-.12),y*(q-.12),z+.46),.23)]
    return O+quatre(lambda:penche(fanion(a*.66,h*.46),(0,-a+k*.80+.01,h*.80),'X',-p)),z
def sol_tourelle(e):
    if e>1: return noeud_brut(N_,(1.05,2.9)[e-2],e)
    return sol_tour_(N_,3.95,e,(3,4) if e else ())[0]+(cailloux(-1.2,1.2,-N_-.5,8,mat=X.brute) if e else [])
def sol_joint(e):
    h=HAUT; r=1.04
    if e>1: return noeud_brut(.84,(1.0,2.45)[e-2],e)
    O=[prisme('jf',(0,0,0),r+.08,r-.02,h,X.mur,8,.03),prisme('jp',(0,0,0),r+.18,r+.15,.36,X.mur2,8,.04),prisme('jr',(0,0,h-.42),r+.02,r+.02,.20,X.drap,8,0),prisme('ji',(0,0,h-.46),r+.05,r+.05,.045,X.dore,8,0),prisme('jj',(0,0,h-.22),r+.05,r+.05,.045,X.dore,8,0),prisme('jc',(0,0,h-.05),r+.08,r+.12,.16,X.creme,8,.025),prisme('jd',(0,0,h+.10),r-.10,r-.10,.02,X.crepi2,8,0)]; Q=[]
    for i in range(8):
        if e and i in(5,6): continue
        a=tau*i/8; c=(r*.93*cos(a),r*.93*sin(a)); Q+=[((*c,h+.29),(.10,.23,.20),a),((*c,h+.51),(.096,.145,.075),a)]
    O+=crans(Q,X.creme,.035)+(SO.coupe_feu((0,0,h+.10),.62) if not e else [])
    return O+[o for i in(5,7) for o in ici(SO.soleil((0,0,1.75),.36),((r*.945)*cos(tau*i/8),(r*.945)*sin(tau*i/8),0),tau*i/8+G)]+(cailloux(-1,1,-1.5,6,mat=X.brute) if e else [])
def sol_tour_porte(e):
    if e>1: return noeud_brut(1.06,(1.1,3.2)[e-2],e)
    O,z=sol_tour_(1.06,4.75,e,(3,) if e else ()); return O+SO.coupe_feu((0,0,z+.08),.80)
def sol_vantail(l,h): n=max(4,int(l/.19)); return [amas('vt',[(((i+.5)*l/n,0,h/2),(l/n/2-.006,.045,h/2),0) for i in range(n)],X.planche,.006),amas('vb',[((l/2,s*.05,h*k),(l/2-.03,.014,.045),0) for k in(.14,.50,.86) for s in(-1,1)],X.dore,.004)]+[o for s in(0,1) for o in ici(SO.soleil((l*.5,-.05,h*.68),.22),(0,0,0) if s==0 else (l,0,0),s*pi)]
def sol_porte(l,o,e):
    w=l-2*1.0; b=min(2.05,w-.42); h=2.72; H_=3.35; E_=.60
    if e>1: return [x for s in(-1,1) for x in mur_brut((s*w/2,0),(s*b/2,0),lambda q:(1.0,2.7)[e-2]+.2*sin(q*9),E_*.8,(),.62,.33)]+(tas_pierres((0,-1.2,0),.2,s=.17) if e==2 else [tube('ceb',[(s*b*.45,y,0),(s*b*.45,y,2.7)],.05,X.poutre,res=2) for s in(-1,1) for y in(-E_*.6,E_*.6)]+[tube('tir',[(-b/2,y,2.7),(b/2,y,2.7)],.05,X.poutre,res=2) for y in(-E_*.6,E_*.6)])
    O=[boite('jb',*sorted((s*b/2,s*w/2)),-E_,E_,0,H_,X.mur,.02) for s in(-1,1)]+[boite('lt',-w/2,w/2,-E_-.03,E_+.03,h,H_+.02,X.creme,.02)]+[boite('pj',s*(b/2+.09)-.11,s*(b/2+.09)+.11,-E_-.08,E_+.08,0,h+.02,X.creme,.018) for s in(-1,1)]
    O+=SO.frise(-w/2,w/2,-E_-.03,E_+.03,H_-.20,.16)+SO.corniche(-w/2,w/2,-E_,E_,H_+.05,.30,.20)+deux(lambda:SO.soleil_aile((0,-E_-.09,h+.24),min(w,2.6)))+[boite('dal',-w/2,w/2,-E_-.12,E_+.12,H_+.44,H_+.52,X.creme,.02)]
    n=max(2,round(w/.62)); O+=crans([q for i in range(n) for s in(-1,1) for x in(-w/2+(i+.5)*w/n,) for q in(((x,s*(E_+.02),H_+.70),(.20,.10,.18),0),((x,s*(E_+.02),H_+.90),(.13,.096,.07),0))],X.creme,.035)
    if (w-b)/2>.62: O+=deux(lambda:[o_ for s in(-1,1) for o_ in ici(fanion(.46,1.4),(s*(b/2+.10+(w-b)/4),-E_+.01,h-.10))])
    return O+[x for s in(-1,1) for x in battant(sol_vantail,b,h-.02,s,o,E_)]+[boite('seuil',-b/2,b/2,-E_-.25,E_+.25,0,.05,X.pave2,.02)]
def sol_tour():
    a=30/MONDE; b=30/VUE/MONDE; h=3.35; k=.14; O=[SO.talus('bas',-a,a,-b,b,0,h,k,X.mur,.04),SO.talus('bap',-a-.12,a+.12,-b-.12,b+.12,0,.40,.02,X.mur2,.04)]+SO.frise(-a+k*.9,a-k*.9,-b+k*.9,b-k*.9,h-.40,.18)+SO.corniche(-a+k,a-k,-b+k,b-k,h,.26,.16); z=h+.36; q=a-.06; r=b-.06
    O+=[o for c,d in(((-q,-r),(q,-r)),((q,-r),(q,r)),((q,r),(-q,r)),((-q,r),(-q,-r))) for o in SO.merlons(c,d,z,X.creme,.38,.44,.20)]; p=math.atan(k/h)
    for x in(-a*.55,a*.55): O+=penche(fanion(.70,1.7),(x,-b+k*.8+.01,h-.55),'X',-p)
    O+=dalles(a-.42,b-.42,z+.08,X.creme)+SO.coupe_feu((-1.45,-2.45,z+.09),.62)+SO.coupe_feu((1.45,-2.45,z+.09),.62)+ici(caisse((0,0,0),.40,.2),(1.35,2.45,z+.09))
    return O+SO.soleil((0,-b+k*.45-.01,1.75),.62)+ici(SO.tour_guet(False),(0,-.45,.85),TOUR)
PEUPLES={
 'atlante':dict(dossier='',matieres=lambda:None,module=atl_module,joint=atl_joint,tourelle=atl_tourelle,tour_porte=atl_tour_porte,porte=atl_porte,vantail=atl_vantail,tour=atl_tour),
 'solarien':dict(dossier='solariens/',matieres=SO.matieres_sol,module=sol_module,joint=sol_joint,tourelle=sol_tourelle,tour_porte=sol_tour_porte,porte=sol_porte,vantail=sol_vantail,tour=sol_tour)}

import remparts_peuples; remparts_peuples.ajoute(globals())   # les orques et les mages
import boreens_remparts; boreens_remparts.ajoute(globals())   # les Boréens
import morts_remparts; morts_remparts.ajoute(globals())       # les Morts-vivants
import samourais_remparts; samourais_remparts.ajoute(globals())   # les Samouraïs
import ocelans_remparts; ocelans_remparts.ajoute(globals())   # les Océlans

# ======== LES IMAGES (monte_remparts.py les range sur la planche) : 3 pixels d'image par pixel monde.
K=3; PX=MONDE*K; CASE=32*K
VARIANTES=(4,2,2,2)                   # combien de variantes par état
LEVE=(33,33,8,20)                     # de combien la crête d'un mur nord-sud paraît remontée à l'écran, par état : là se coupent ses bandes
#   (largeur, hauteur, x et y du milieu de la case de jeu) en pixels monde
C_BANDE={'eo':(32,82,16,64),'ns':(52,32,26,16),'d1':(32,116,16,80),'d2':(32,116,16,80)}
C_NOEUD=(50,104,25,86); C_PORTE={'eo':(70,96,35,76),'ns':(76,132,38,92),'d1':(86,132,43,92),'d2':(86,132,43,92)}; C_TERRE=(64,46,32,23); C_TOUR=(96,156,48,112); C_BOUT=(52,116,26,80)
ETATS_PORTE=((0,0),(.5,0),(1,0),(0,2),(0,3))
def autres():
    """les cases qui ne sont pas des tranches de bande : (nom, (largeur, hauteur, ancre))"""
    return [(f'{n}{e}',C_NOEUD) for n in('joint','tourelle','tourPorte') for e in range(4)]+[(f'porte-{o}{i}',C_PORTE[o]) for o in ORI for i in range(5)]+[(f'bout-{o}',C_BOUT) for o in('s','se','so')]+[(f'terre{i}',C_TERRE) for i in range(3)]+[('tour',C_TOUR)]+[(f'cache-{n}-{o}',C_BOUT) for n in('joint','tourelle','tourPorte') for o in('s','se','so')]
def bande(p,o,e,quoi=None,n=4):
    """une bande de n cases de long, et une de plus à chaque bout ; la case k=0 est à l'origine"""
    l,a=ORI[o]; dx,dy={'eo':(T,0),'ns':(0,-P),'d1':(T,-P),'d2':(T,P)}[o]; O=[]
    for k in range(-2,n+2): graine(500+(k%VARIANTES[e])*31+e*7+len(o)*100); O+=ici(p['module'](l,k%VARIANTES[e],e),(k*dx,k*dy,0),a)
    return O
def soleil_de_face(sc):
    """les pans est-ouest nous font face : avec le soleil du jeu, qui rase, ils seraient tous à l'ombre ; il vient ici un peu plus de notre côté"""
    for o in sc.objects:
        if o.name.startswith('soleil'): o.rotation_euler=V((.50,.30,-1)).to_track_quat('-Z','Y').to_euler()
def photos(peuple):
    """ce qu'il faut rendre : nom -> (fabrique, largeur, hauteur, ancre) en pixels d'image ; les bandes se rendent d'un bloc et se coupent ensuite"""
    p=PEUPLES[peuple]; F={}
    for o in ORI:
        w,h,ax,ay=C_BANDE[o]
        for e in range(4):
            n=VARIANTES[e]; f=lambda o=o,e=e,n=n:bande(p,o,e,n=n)
            F[f'{o}{e}']=(f,)+{'eo':(n*32,h,ax,ay),'ns':(w,n*32+LEVE[e],ax,16+LEVE[e]),'d1':(n*32,h+(n-1)*32,ax,ay),'d2':(n*32,h+(n-1)*32,ax,ay+(n-1)*32)}[o]
    for n,k in(('joint','joint'),('tourelle','tourelle'),('tourPorte','tour_porte')):
        for e in range(4): F[f'{n}{e}']=(lambda k=k,e=e:(graine(700+e*3+len(k)),p[k](e))[1],)+C_NOEUD
    for o in ORI:
        l,a=ORI[o]
        for i,(ouv,e) in enumerate(ETATS_PORTE): F[f'porte-{o}{i}']=(lambda l=l,a=a,ouv=ouv,e=e,o=o:(graine(800+e),ici(p['porte'](2*l,ouv,e),(0,0,0),a+(pi if o=='ns' else 0)))[1],)+C_PORTE[o]
    for o,b in(('s','ns'),('se','d1'),('so','d2')):
        l,a=ORI[b]; q=a+(pi if o=='so' else 0)
        F[f'bout-{o}']=(lambda l=l,q=q:(graine(531),ici(p['module'](l/2,1,0),(l/4*cos(q),l/4*sin(q),0),q))[1],)+C_BOUT
    F['tour']=(lambda:(graine(640),p['tour']())[1],)+C_TOUR
    for i in range(3): F[f'terre{i}']=(lambda i=i:(graine(900+i),terre_battue(lambda t:(1/((abs(cos(t))/1.95)**2.4+(abs(sin(t))/1.75)**2.4))**(1/2.4)*(1+.16*perlin.noise(V((cos(t)*2.2+i*5,sin(t)*2.2,3)))),.42)+verdure([(1.9*cos(q)*U(.72,1),1.7*sin(q)*U(.72,1)) for q in [U(0,tau) for _ in range(6)]],.06,.14))[1],)+C_TERRE
    return F
def rend(peuple,sc,F,cam,suffixe,garde=None):
    import time; d=f"{S}/sortie/remparts/{PEUPLES[peuple]['dossier']}"; os.makedirs(d,exist_ok=True)
    for n,(f,w,h,ax,ay) in F.items():
        if garde and not garde(n): continue
        t0=time.time(); avant=set(bpy.data.objects); f(); L_,H_=round(w*K),round(h*K); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.type=='CAMERA']
        camera_jeu(sc,L_,H_,ax*K,ay*K,PX); sc.render.filepath=f'{d}{n}{suffixe}.png'; bpy.ops.render.render(write_still=True)
        [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o not in avant]; [bpy.data.meshes.remove(m) for m in list(bpy.data.meshes) if not m.users]; print(n+suffixe,L_,H_,round(time.time()-t0,1),'s',flush=True)
def caches(peuple,sc):
    """la part d'un bras qui va vers nous (sud, sud-est, sud-ouest) que le nœud ne cache pas : un mur blanc, un nœud qui le troue"""
    p=PEUPLES[peuple]; blanc=bpy.data.materials.new('blanc_'); blanc.use_nodes=True; t=blanc.node_tree; e=t.nodes.new('ShaderNodeEmission'); t.links.new(e.outputs[0],[q for q in t.nodes if q.type=='OUTPUT_MATERIAL'][0].inputs[0]); F={}
    def f(k,b,sens):
        l,a=ORI[b]; dx,dy={'ns':(0,-P),'d1':(T,-P),'d2':(-T,-P)}[b]; graine(1); O=[]
        for j in range(0,3): O+=ici(p['module'](l,1,0),(j*dx,j*dy,0),a)
        for o in O: o.data.materials.clear(); o.data.materials.append(blanc)
        graine(700+len(k)); N=p[k](0)
        for o in N: o.is_holdout=True
        return O+N
    for n,k in(('joint','joint'),('tourelle','tourelle'),('tourPorte','tour_porte')):
        for o,b in(('s','ns'),('se','d1'),('so','d2')): F[f'cache-{n}-{o}']=(lambda k=k,b=b,o=o:f(k,b,o),)+C_BOUT
    return F
if __name__=='__main__':
    peuple=sys.argv[1]; fils=int(sys.argv[2]) if len(sys.argv)>2 else 2; ech=int(sys.argv[3]) if len(sys.argv)>3 else 64; mot=sys.argv[4] if len(sys.argv)>4 else ''
    from batiments import masque; garde=(lambda n:any(n.startswith(m) for m in mot.split(','))) if mot else None
    from vivant import matieres_vives; matieres_batis(); matieres_vives(); PEUPLES[peuple]['matieres'](); sc=eclaire(ech,fils); sc.cycles.use_denoising=bool(os.environ.get('NET')); appoint(); soleil_de_face(sc); sc.cycles.max_bounces=5; F=photos(peuple); rend(peuple,sc,F,None,'',garde)
    if ech<24: sys.exit()
    rend(peuple,sc,caches(peuple,sc),None,'',garde)
    masque('',X.equipe); sc.view_settings.view_transform='Raw'; sc.view_settings.look='None'; sc.cycles.samples=12; sc.cycles.max_bounces=0; sc.world.node_tree.nodes['Background'].inputs[1].default_value=0; rend(peuple,sc,F,None,'-equipe',garde); print('FINI',peuple,flush=True)
