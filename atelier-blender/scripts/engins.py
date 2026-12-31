# engins.py : le bélier et la catapulte, pièce par pièce : charpente, ferrures, roues à rayons, cordages, tuiles et boucliers.
#   engins.py <nom> essai <geste@image:dir.dir;...> <sortie.png>     planche de contrôle
#   engins.py <nom> rendu <geste:dir.dir;...>                          les images définitives, dans sortie/troupes/<nom>
#   engins.py <nom> ombre                                               l'ombre de chaque pose
# Repère : l'avant vers -Y, le sol à z=0 ; une unité vaut un mètre (25,65 pixels monde).
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
def cran(k): k=str(k); return int(k[0])+(.5 if k[-1]=='h' else 0)   # « 2h » : à mi-chemin entre les vues 2 et 3
from batis import *
from vivant import *
import os
R_=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SUR=2; PX=PXM*2*SUR
def lisse(a,b,x): x=min(1,max(0,(x-a)/(b-a))); return x*x*(3-2*x)
def matieres_engins():
    matieres_batis(); matieres_vives()
    X.chene_=varie(m_bois('chene-e',(.255,.138,.062)),.34,.02,.12); X.sombre=varie(m_bois('sombre-e',(.120,.066,.034)),.30,.015); X.clair_=varie(m_bois('clair-e',(.40,.245,.120)),.30,.02,.12); X.bronze=m_uni('bronze-e',(.56,.30,.095),.30,1,.30,5); X.ferb=m_uni('fer-e',(.135,.130,.135),.42,1,.35,6)
    X.cordage=m_uni('cordage-e',(.46,.33,.18),.9,0,.3,30); X.cuir_e=varie(m_uni('cuir-e',(.185,.085,.040),.62,0,.3,7),.2); X.pierre_e=m_uni('pierre-e',(.40,.385,.35),.92,0,.40,4); X.nuit=m_uni('nuit-e',(.012,.012,.014),.35,0,.1); X.coussin=varie(m_uni('coussin',(.012,.095,.48),.78,0,.22,7),.12)
    X.equipe=list(X.equipe)+[X.coussin]
    for m in(X.chene_,X.sombre,X.clair_): coulures(m,.35,(.055,.040,.026))
    return X
# ---- petites pièces
NLOT=[0]
def lot(O):
    """ce qui tient ensemble quand l'engin s'effondre : une roue, un bouclier, la poutre et sa tête"""
    NLOT[0]+=1
    for o in O: o['lot']=NLOT[0]
    return O
def perle(O):
    for o in O: o['clou']=1
    return O
def poutre(a,b,l=.09,h=None,mat=None,b_=.012):
    """une pièce de bois équarrie de a vers b : largeur l, hauteur h"""
    a,b=V(a),V(b); d=b-a; h=h or l; o=boite('pou',-l,l,-h,h,0,d.length,mat or X.chene_,b_); z=d.normalized(); u=V((0,0,1)) if abs(z.z)<.95 else V((0,1,0)); x=u.cross(z).normalized() if abs(z.z)<.95 else V((1,0,0)); y=z.cross(x); o.matrix_basis=M.Translation(a)@M(((x.x,y.x,z.x,0),(x.y,y.y,z.y,0),(x.z,y.z,z.z,0),(0,0,0,1))); return o
def frette(a,b,t,l,h,e=.012,ep=.030,mat=None):
    """un cerclage de fer autour d'une poutre, à la fraction t, avec ses clous"""
    a,b=V(a),V(b); d=b-a; p=a+d*t; u=d.normalized()*ep; return [poutre(p-u,p+u,l+e,h+e,mat or X.ferb,.004)]
def clous_(P,r=.020,mat=None): return perle(spheres([tuple(p) for p in P],r,mat or X.bronze,1))
def cordes(a,b,r=.022,mou=.0,mat=None,n=8): a,b=V(a),V(b); return tube('cor',[a.lerp(b,i/n)-V((0,0,mou*4*(i/n)*(1-i/n))) for i in range(n+1)],r,mat or X.cordage,res=2)
def torsade(a,b,r=.05,n=5,tours=3.0,e=.020,mat=None):
    """un écheveau : n torons qui s'enroulent de a vers b"""
    a,b=V(a),V(b); d=b-a; z=d.normalized(); x=z.orthogonal().normalized(); y=z.cross(x); K=int(8*tours); return [tube('tor',[a+d*(i/K)+(x*cos(tau*(tours*i/K+j/n))+y*sin(tau*(tours*i/K+j/n)))*r*(1-.32*sin(pi*i/K)) for i in range(K+1)],e,mat or X.cordage,res=2) for j in range(n)]
def roue_(r,g,cote,rais=8,l=.075):
    """une roue de charron, l'axe le long de X : jante en six pièces, bandage clouté, moyeu tourné ; g : son angle ; cote : -1 ou 1"""
    O=[]; ri,re=r*.74,r*.965; n=36
    for k in range(6):   # les jantes, assemblées bout à bout
        vs=[];fs=[]; m=n//6; a0=tau*k/6+.012; a1=tau*(k+1)/6-.012
        for i in range(m+1): a=a0+(a1-a0)*i/m; vs+=[(x,q*cos(a),q*sin(a)) for q,x in((ri,-l),(re,-l),(re,l),(ri,l))]
        for i in range(m): fs+=[(4*i+j,4*i+(j+1)%4,4*i+4+(j+1)%4,4*i+4+j) for j in range(4)]
        fs+=[(3,2,1,0),(4*m,4*m+1,4*m+2,4*m+3)]; O.append(biseaute('jan',vs,fs,X.chene_ if k%2 else X.clair_,.010))
    vs=[];fs=[]
    for i in range(n): a=tau*i/n; vs+=[(x,q*cos(a),q*sin(a)) for q,x in((re-.004,-l*.86),(r,-l*.86),(r,l*.86),(re-.004,l*.86))]
    for i in range(n): k=(i+1)%n; fs+=[(4*i+j,4*i+(j+1)%4,4*k+(j+1)%4,4*k+j) for j in range(4)]
    O.append(objet('ban',vs,fs,X.ferb,False))
    for i in range(rais): a=tau*i/rais; u=V((0,cos(a),sin(a))); O+=[tube('rai',[u*r*.14,u*r*.45,u*r*.78],lambda s:r*(.075-.030*sin(pi*s*.9)),X.clair_,res=3)]
    O+=clous_([(cote*(l+.004),(ri+re)/2*cos(tau*(i+.5)/12),(ri+re)/2*sin(tau*(i+.5)/12)) for i in range(12)],r*.034,X.ferb)
    my=rond('moy',(0,0,0),[(.001,-l*1.5),(r*.17,-l*1.5),(r*.205,-l*.9),(r*.225,0),(r*.205,l*.9),(r*.17,l*1.7),(r*.12,l*2.0),(.001,l*2.0)],X.chene_,18); fr=[rond('mof',(0,0,q*l),[(r*.215,-.012),(r*.235,-.012),(r*.235,.012),(r*.215,.012)],X.bronze,18) for q in(-.75,.75)]; bo=rond('mob',(0,0,l*1.9),[(r*.13,0),(r*.135,.02),(r*.09,.05),(.001,.065)],X.bronze,14)
    for o in[my,*fr,bo]: o.matrix_basis=M.Rotation(cote*pi/2,4,'Y')@o.matrix_basis
    O+=[my,*fr,bo]
    for o in O: o.matrix_basis=M.Rotation(g,4,'X')@o.matrix_basis
    return O
def en(O,p): return ici(O,p)
def ecu(p,r,a,pen=0):
    """un bouclier rond du camp, son trident d'or au milieu, face à la direction a (0 : vers -Y)"""
    O=[rond('ecb',(0,0,0),[(r,0),(r*.97,.030),(r*.55,.062),(.001,.080)],X.drap,28),rond('ecr',(0,0,0),[(r*.90,.010),(r*1.06,.0),(r*1.07,.030),(r*.93,.046)],X.dore,28)]
    tr=[tube('ect',P,r*.050,X.dore,res=2) for P in([(0,-r*.72,.040),(0,0,.086),(0,r*.72,.044)],[(-r*.36,r*.58,.044),(-r*.36,r*.24,.066),(-r*.22,r*.04,.080),(0,-r*.02,.086),(r*.22,r*.04,.080),(r*.36,r*.24,.066),(r*.36,r*.58,.044)])]
    for o in O+tr: o.matrix_basis=M.Rotation(a,4,'Z')@M.Rotation(pi/2+pen,4,'X')@o.matrix_basis
    return lot(ici(O+tr,p))
def banniere_(p,l,h,a=0,vent=0.,phase=0.):
    """une bannière pendue : bande bleue, liseré et trident d'or, bas en queue d'aronde"""
    f=lambda u,v:(u*l/2,-.018-.030*sin(2.6*u+4*v+phase*tau)*v*(1+vent)-vent*.10*v*v,-v*h*(1-.13*(1-abs(u))*(v>.99)))
    n,m=8,10; q=objet('bnn',[f(-1+2*i/n,j/m) for j in range(m+1) for i in range(n+1)],[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(m) for i in range(n)],X.drap)
    av=lambda u,v:tuple(V(f(u,v))+V((0,-.010,0))); O=[q]+[tube('bnl',[av(s*.90,j/m) for j in range(m+1)],l*.026,X.dore,res=1) for s in(-1,1)]+[tube('bnt',P,l*.034,X.dore,res=1) for P in([av(0,.22+.055*i) for i in range(10)],[av(-.42,.24),av(-.42,.42),av(0,.52),av(.42,.42),av(.42,.24)])]
    O+=[tube('bnp',[(-l*.62,0,.015),(l*.62,0,.015)],.018,X.bronze,res=2)]+spheres([(-l*.64,0,.015),(l*.64,0,.015)],.030,X.dore,2); return lot(ici(O,p,a))
def essieux(L,xr,r,g,ess=.055):
    """les deux essieux et les quatre roues, à l'angle g"""
    O=[]
    for y in L:
        O+=[poutre((-xr+.05,y,r),(xr-.05,y,r),ess,ess,X.sombre)]
        for s in(-1,1): O+=lot(en(roue_(r,g+(.3 if y>0 else 0)+(.16 if s>0 else 0),s),(s*xr,y,r)))
    return O
def tete_belier(s=1.):
    """la tête de bélier en bronze au bout de la poutre : front busqué, chanfrein, naseaux, yeux, oreilles et cornes en volute"""
    vs=[];fs=[]; P=[(0,.215,.215,0),(-.08,.225,.235,.015),(-.18,.205,.235,.045),(-.29,.170,.205,.040),(-.40,.135,.160,.000),(-.50,.118,.130,-.050),(-.57,.105,.110,-.085),(-.615,.070,.075,-.100),(-.63,.001,.001,-.105)]; n=18
    for y,a,b,z in P:
        for i in range(n): q=tau*i/n; c,s_=cos(q),sin(q); vs.append((a*c*(1-.16*max(0,s_)**2),y,z+b*s_*(1.0 if s_>0 else .92)))
    for j in range(len(P)-1): fs+=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for i in range(n)]
    O=[objet('tet',vs,fs,X.bronze)]
    for k in(-1,1):
        C=[];
        for i in range(30): t=i/29; a=1.95-t*6.6; q=.285*(1-.70*t); C.append((k*(.150+.030*sin(pi*t)+.200*t**1.25),-.105-q*cos(a)*-1*.95-.02,.115+q*sin(a)*.98-.02))
        O+=[tube('crn',C,lambda t:.086*(1-t)**.62+.010,X.bronze,res=6)]+[tube('crr',[V(C[i])+(V(C[i+1])-V(C[i])).normalized().orthogonal().normalized()*0+V((0,0,0)) for i in(j,j+1)],.086*(1-j/29)**.62+.019,X.dore,res=5) for j in range(1,25,2)]
        O+=[tube('ore',[(k*.17,-.13,.02),(k*.29,-.10,-.03),(k*.37,-.07,-.08)],lambda t:.050*(1-t)**.6+.006,X.bronze,res=3)]+spheres([(k*.148,-.335,.098)],.036,X.dore,2)+spheres([(k*.166,-.345,.100)],.018,X.nuit,2)+[tube('sou',[(k*.16,-.26,.150),(k*.175,-.34,.150),(k*.140,-.42,.105)],.022,X.bronze,res=2)]+spheres([(k*.052,-.612,-.062)],.020,X.nuit,1)
    O+=[tube('bou',[(-.085,-.575,-.135),(0,-.622,-.142),(.085,-.575,-.135)],.011,X.nuit,res=2)]+[tube('toi',[(U(-.10,.10),-.10-.05*i,.235+.012*(i%2)),(U(-.08,.08),-.16-.05*i,.262),(U(-.06,.06),-.21-.05*i,.215)],.034,X.bronze,res=2) for i in range(4)]
    return ici(O,(0,0,0),0,s)
# ---- le bélier
def belier():
    graine(71); random.seed(71); O=[]; xs=.62; Y0,Y1=-1.50,1.50; zb=.52
    for s in(-1,1): a,b=(s*xs,Y0-.10,zb),(s*xs,Y1+.10,zb); O+=[poutre(a,b,.095,.115,X.chene_)]+[f for t in(.03,.20,.50,.80,.97) for f in frette(a,b,t,.095,.115)]+clous_([(s*(xs+.112),Y0-.10+(Y1-Y0+.20)*t,zb+dz) for t in(.03,.20,.50,.80,.97) for dz in(-.06,.06)],.018)
    for y in(Y0,-.52,.52,Y1): a,b=(-xs-.13,y,zb+.02),(xs+.13,y,zb+.02); O+=[poutre(a,b,.075,.080,X.sombre)]+frette(a,b,.03,.075,.080,.010,.022,X.bronze)+frette(a,b,.97,.075,.080,.010,.022,X.bronze)
    # le plancher des pousseurs, à l'arrière et sur les côtés
    O+=[amas('pla',[((s*(.36+.12*j),(Y0+Y1)/2+U(-.03,.03),zb+.105),(.052,(Y1-Y0)/2-.05,.016),0) for s in(-1,1) for j in range(2)],X.clair_,.006)]
    zt=1.68; Yp=(-1.28,0,1.28)
    for y in Yp:
        for s in(-1,1):
            a,b=(s*xs,y,zb+.10),(s*xs,y,zt); O+=[poutre(a,b,.068,.068,X.chene_)]+frette(a,b,.10,.068,.068,.010,.03)+frette(a,b,.86,.068,.068,.010,.03,X.bronze)
            if y: O+=[poutre((s*xs,y-.52*(1 if y>0 else -1),zb+.10),(s*xs,y-.05*(1 if y>0 else -1),zt-.34),.040,.040,X.sombre)]
        O+=[poutre((-xs-.24,y,zt+.05),(xs+.24,y,zt+.05),.060,.070,X.chene_)]+[poutre((s*(xs+.16),y,zt+.10),(0,y,zt+.70),.050,.055,X.sombre) for s in(-1,1)]+[poutre((0,y,zt+.10),(0,y,zt+.62),.045,.045,X.sombre)]
    for s in(-1,1): O+=[poutre((s*xs,Y0-.06,zt+.02),(s*xs,Y1+.06,zt+.02),.060,.075,X.chene_)]
    # les flancs : claies de cuir clouté, boucliers et bannières du camp
    for s in(-1,1):
        O+=[amas('cla',[((s*(xs+.082),y0+.115*i+U(-.004,.004),1.02+U(-.012,.012)),(.014,.052,.36+U(-.02,.02)),0) for y0 in(-1.12,.17) for i in range(9)],X.chene_,.006)]
        for z in(.80,1.24): O+=[poutre((s*(xs+.105),-1.27,z),(s*(xs+.105),1.27,z),.012,.036,X.ferb,.003)]+clous_([(s*(xs+.122),-1.18+.118*i,z) for i in range(21)],.0165)
        for y in(-.62,.66): O+=ecu((s*(xs+.115),y,1.02),.265,s*pi/2)
        O+=banniere_((s*(xs+.12),0,1.56),.30,.72,s*pi/2)
    # le toit : tuiles du camp sur voliges, rives de bronze, épis et pignons
    f=zt+.78; q=xs+.34; e=zt-.015
    for s in(-1,1):
        A,B,C,D=(s*q,Y0-.24,e),(s*q,Y1+.24,e),(0,Y1+.24,f),(0,Y0-.24,f);
        if s>0: O+=lot(pan_tuiles(A,B,C,D,.165,.250))
        else: O+=lot(pan_tuiles(B,A,D,C,.165,.250))
        O+=[poutre((s*q,Y0-.26,e-.030),(s*q,Y1+.26,e-.030),.026,.034,X.bronze,.005)]+[poutre((s*(q+.02),y,e-.03),(0,y,f+.005),.026,.050,X.bronze,.005) for y in(Y0-.26,Y1+.26)]+clous_([(s*(q-(q)*t),y+k_,e+(f-e)*t+.01) for y,k_ in((Y0-.26,-.028),(Y1+.26,.028)) for t in(.12,.32,.52,.72,.90)],.020,X.dore)
        O+=spheres([(s*(q+.005),Y0-.24+.27*i,e-.055) for i in range(13)],.022,X.dore,1)
    for o in O:
        if o.name.startswith('sous'): o.data.materials[0]=X.sombre
    O+=faitiere((0,Y0-.28,f+.02),(0,Y1+.28,f+.02),.075,X.bronze)
    for y in(Y0-.27,Y1+.27): O+=lot(epi((0,y,f+.05),.42))
    for k,y in((-1,Y0-.16),(1,Y1+.16)):
        O+=[objet('pig',[(-q+.12,y,e+.05),(q-.12,y,e+.05),(0,y,f-.05)],[(0,1,2)[::-k]],X.clair_,False)]+[poutre((x_*.62,y+k*.004,e+.05),(x_*.62,y+k*.004,e+.05+(f-e-.12)*(1-abs(x_*.62)/(q-.12))),.010,.012,X.sombre,.002) for x_ in(-.9,-.6,-.3,.3,.6,.9)]+[poutre((-q+.06,y+k*.01,e+.035),(q-.06,y+k*.01,e+.035),.045,.045,X.chene_)]
        O+=ecu((0,y+k*.02,e+.30),.190,0 if k<0 else pi)
    # les bras de poussée, à l'arrière, et un fanal
    for s in(-1,1): O+=[tube('bra',[(s*xs,Y1+.08,zb+.06),(s*xs,Y1+.42,zb+.20),(s*xs,Y1+.62,zb+.34)],.040,X.clair_,res=4),*spheres([(s*xs,Y1+.64,zb+.355)],.052,X.bronze,2)]
    O+=[tube('brt',[(-xs-.02,Y1+.56,zb+.30),(xs+.02,Y1+.56,zb+.30)],.034,X.clair_,res=4)]
    def anime(g,x,m):
        P=essieux((-1.02,1.02),xs+.27,.42,m['roule'])
        # la poutre : elle recule, part, cogne et revient, pendue à ses cordes
        d=m['elan']; L=1.05; zp=zt-.02; a=asin_(d/L); h=zp-L*cos(a)+.10; c=V((0,d,h)); r=.150; O2=[tube('trc',[c+V((0,-2.02,0)),c+V((0,-.6,.006)),c+V((0,.7,-.006)),c+V((0,1.62,0))],lambda s:r*(1.02-.10*s),X.tronc,res=8),tube('aub',[c+V((0,1.60,0)),c+V((0,1.66,0))],r*.86,X.aubier,res=8)]
        for y in(-1.93,-1.40,-.55,.30,1.05,1.50): O2+=[rond('cel',(0,0,0),[(r*1.00,-.035),(r*1.16,-.035),(r*1.16,.035),(r*1.00,.035)],X.ferb if abs(y)<1.4 else X.bronze,20)]; O2[-1].matrix_basis=M.Translation(c+V((0,y,0)))@M.Rotation(pi/2,4,'X'); O2+=clous_([c+V((r*1.17*cos(tau*i/8),y,r*1.17*sin(tau*i/8))) for i in range(8)],.017,X.dore)
        t=tete_belier(1.16)
        for o in t: o.matrix_basis=M.Translation(c+V((0,-1.98,0)))@o.matrix_basis
        O2=lot(O2+t)
        for y in(-1.05,-.92,.92,1.05):
            for s in(-1,1): O2+=[cordes((s*.36,y,zp),c+V((s*r*1.05,y,.02)),.019)]
            O2+=[tube('lia',[c+V((r*1.14*cos(tau*i/12),y,r*1.14*sin(tau*i/12))) for i in range(13)],.024,X.cordage,res=2)]
        return P+O2
    return O,anime
def asin_(x): return math.asin(max(-1,min(1,x)))
# ---- la catapulte
def catapulte():
    graine(72); random.seed(72); O=[]; xs=.52; Y0,Y1=-1.30,1.42; zb=.56
    for s in(-1,1):
        a,b=(s*xs,Y0-.14,zb),(s*xs,Y1+.14,zb); O+=[poutre(a,b,.095,.135,X.chene_)]+[f for t in(.03,.30,.62,.97) for f in frette(a,b,t,.095,.135)]+clous_([(s*(xs+.112),Y0-.14+(Y1-Y0+.28)*t,zb+dz) for t in(.03,.30,.62,.97) for dz in(-.075,.075)],.019)+[prisme('bot',(0,0,0),.115,.060,.10,X.bronze,4,.008,pi/4)]; O[-1].matrix_basis=M.Translation((s*xs,Y0-.14,zb))@M.Rotation(pi/2,4,'X')
    for y in(Y0,.62,Y1): a,b=(-xs-.11,y,zb),(xs+.11,y,zb); O+=[poutre(a,b,.075,.090,X.sombre)]+frette(a,b,.03,.075,.090,.010,.022,X.bronze)+frette(a,b,.97,.075,.090,.010,.022,X.bronze)
    # le portique et sa butée rembourrée, ses jambes de force
    yp=-.42; zt=1.72
    for s in(-1,1):
        a,b=(s*xs,yp,zb+.12),(s*xs,yp,zt); O+=[poutre(a,b,.080,.105,X.chene_)]+[f for t in(.12,.45,.80) for f in frette(a,b,t,.080,.105)]+[poutre((s*xs,Y0+.10,zb+.12),(s*xs,yp-.10,zt-.22),.055,.055,X.sombre),poutre((s*xs,yp+.98,zb+.12),(s*xs,yp+.10,zt-.34),.055,.055,X.sombre)]
        O+=[boite('cha',s*xs-.105,s*xs+.105,yp-.13,yp+.13,zt-.01,zt+.055,X.bronze,.012)]+lot(epi((s*xs,yp,zt+.05),.34))+ecu((s*(xs+.105),yp+.30,.92),.255,s*pi/2)
    O+=[poutre((-xs-.12,yp,zt-.13),(xs+.12,yp,zt-.13),.095,.120,X.chene_)]+[f for t in(.14,.86) for f in frette((-xs-.12,yp,zt-.13),(xs+.12,yp,zt-.13),t,.095,.120,.012,.03,X.bronze)]
    co=[tube('cou',[(-.34,yp+.15,zt-.13),(-.17,yp+.175,zt-.13),(0,yp+.18,zt-.13),(.17,yp+.175,zt-.13),(.34,yp+.15,zt-.13)],lambda s:.115-.030*abs(2*s-1)**3,X.coussin,res=7)]; O+=co+[tube('sag',[(x,yp+.05,zt-.02),(x,yp+.21,zt-.02),(x,yp+.285,zt-.13),(x,yp+.21,zt-.245),(x,yp+.05,zt-.25)],.017,X.cuir_e,res=2) for x in(-.27,-.135,0,.135,.27)]
    O+=banniere_((0,yp-.105,zt-.20),.44,.62,0)
    # l'écheveau de torsion : barillets de bronze, leviers, torons
    ze=zb+.16
    for s in(-1,1):
        q=[rond('bar',(0,0,0),[(.001,.0),(.150,.0),(.158,.03),(.158,.09),(.120,.115),(.105,.16),(.001,.16)],X.bronze,22),rond('bac',(0,0,.03),[(.150,0),(.172,.01),(.172,.045),(.150,.055)],X.dore,22)]+clous_([(.13*cos(tau*i/8),.13*sin(tau*i/8),.105) for i in range(8)],.016,X.dore)
        for o in q: o.matrix_basis=M.Translation((s*(xs+.10),yp+.02,ze))@M.Rotation(s*pi/2,4,'Y')@o.matrix_basis
        O+=lot(q)+[poutre((s*(xs+.27),yp-.17,ze-.10),(s*(xs+.27),yp+.21,ze+.10),.018,.026,X.ferb,.004)]
    O+=torsade((-xs+.09,yp+.02,ze),(-.075,yp+.02,ze),.082,6,2.2,.030)+torsade((.075,yp+.02,ze),(xs-.09,yp+.02,ze),.082,6,2.2,.030)
    # le treuil, à l'arrière : tambour, roue à cliquet, leviers en croix
    yt,zu=1.12,zb+.34
    for s in(-1,1): O+=[poutre((s*xs,yt,zb+.10),(s*xs,yt,zu+.12),.065,.090,X.chene_)]+frette((s*xs,yt,zb+.10),(s*xs,yt,zu+.12),.82,.065,.090,.010,.022,X.bronze)
    # les munitions, le seau, les outils
    O+=[poutre((-.36,.62,zb+.06),(.36,.62,zb+.06),.018,.10,X.clair_,.005)]+[amas('pla',[((-.40+.115*i,.92,zb+.105),(.050,.46,.016),0) for i in range(8)],X.clair_,.006)]
    O+=spheres([(-.30,.72,zb+.215),(-.105,.76,zb+.215),(-.21,.90,zb+.215),(-.20,.79,zb+.365),(.30,.74,zb+.215)],.098,X.pierre_e,2)+[corde((.27,1.36,zb+.17+.030*i),.10-.004*i,.017) for i in range(4)]
    O+=[tube('mai',[(xs+.13,.38,.70),(xs+.14,1.20,.86)],.018,X.clair_,res=3),boite('mat',xs+.075,xs+.185,1.17,1.30,.80,.92,X.ferb,.012)]
    def anime(g,x,m):
        P=essieux((-.98,1.02),xs+.27,.45,m['roule']); br=m['bras']; a=V((0,yp+.02,ze)); d=V((0,cos(br),sin(br))); n=V((0,-sin(br),cos(br))); lb=1.62; e=a+d*lb
        Q=[poutre(a-d*.10,a+d*lb*.52,.060,.085,X.chene_),poutre(a+d*lb*.48,a+d*(lb-.10),.050,.066,X.chene_)]+[f for t in(.10,.30,.52,.72,.88) for f in frette(a,e,t,.064-.012*t,.090-.026*t,.010,.026,X.ferb if t not in(.52,) else X.bronze)]
        cu=[rond('cui',(0,0,0),[(.05,-.075),(.100,-.060),(.185,.010),(.215,.095),(.228,.100),(.228,.125),(.205,.125),(.170,.030),(.090,-.030),(.001,-.040)],X.bronze,26),rond('cub',(0,0,.105),[(.215,0),(.238,.005),(.238,.030),(.215,.035)],X.dore,26)]+clous_([(.232*cos(tau*i/12),.232*sin(tau*i/12),.072) for i in range(12)],.016,X.dore)
        q=M.Translation(e+n*.035)@M(((1,0,0,0),(0,d.y,n.y,0),(0,d.z,n.z,0),(0,0,0,1)))
        for o in cu: o.matrix_basis=q@o.matrix_basis
        Q+=cu
        Q=lot(Q)
        if m['boulet']: Q+=spheres([e+n*.145],.150,X.pierre_e,3)
        # la corde du treuil : tendue quand le bras est tiré, molle après le tir
        t=m['treuil']; k=V((0,yt,zu)); at=a+d*lb*.74; Q+=[cordes(at-n*.09+V((s*.045,0,0)),k+V((s*.10,0,.055)),.017,m['mou']) for s in(-1,1)]+[tube('cro',[at-n*.10+V((-.075,0,0)),at-n*.13,at-n*.10+V((.075,0,0))],.020,X.ferb,res=2)]
        T_=[rond('tam',(0,0,0),[(.001,-xs-.17),(.060,-xs-.17),(.060,-xs+.05),(.078,-xs+.08),(.078,xs-.08),(.060,xs-.05),(.060,xs+.17),(.001,xs+.17)],X.clair_,18)]+[anneau('enr',(0,0,-.17+.036*i),.076,.100,.034,X.cordage,16) for i in range(10)]
        for o in T_: o.matrix_basis=M.Rotation(pi/2,4,'Y')@o.matrix_basis
        T_+=[tube('lev',[(s*(xs+.13),-.36*cos(b),-.36*sin(b)),(s*(xs+.13),.36*cos(b),.36*sin(b))],lambda u:.024-.006*abs(2*u-1),X.clair_,res=4) for s in(-1,1) for b in(0,pi/2)]
        for o in T_: o.matrix_basis=M.Rotation(t,4,'X')@o.matrix_basis
        return P+Q+lot(ici(T_,tuple(k)))
    return O,anime
# ---- les gestes : ce que chaque pièce fait à l'instant x (0 à 1)
def rampe(x,P):
    for (a,u),(b,v) in zip(P,P[1:]):
        if x<=b: return u+(v-u)*lisse(a,b,x)
    return P[-1][1]
def etat(nom,g,x):
    nom=ENGINS.get(nom,{}).get('base',nom)      # un engin d'un autre peuple joue les gestes de l'engin atlante dont il tient le rôle
    m=dict(roule=0,elan=0,bras=.17,boulet=True,treuil=0,mou=0,recul=0,secousse=0,tangue=0)
    if g=='marche': m['roule']=x*tau/8; m['secousse']=.010*sin(2*tau*x); m['tangue']=.006*sin(tau*x+1); m['elan']=.035*sin(tau*x)
    if nom=='belier' and g=='attaque': m['elan']=rampe(x,[(0,0),(.42,.56),(.60,-.52),(.66,-.44),(.84,.12),(1,0)]); m['recul']=rampe(x,[(0,0),(.55,0),(.61,-.045),(.75,.025),(1,0)]); m['tangue']=rampe(x,[(0,0),(.42,-.010),(.60,.022),(.76,-.008),(1,0)])
    if nom=='catapulte' and g=='attaque':   # le bras part, claque sur la butée, rebondit ; puis le treuil le ramène
        m['bras']=rampe(x,[(0,.17),(.06,.19),(.16,1.60),(.21,1.44),(.27,1.58),(.33,1.54),(.42,1.54),(.93,.17),(1,.17)]); m['boulet']=x<.10 or x>.94; m['treuil']=rampe(x,[(0,0),(.16,2.6),(.42,2.6),(.93,-pi/2*3),(1,-pi/2*3)]); m['mou']=rampe(x,[(0,0),(.10,.05),(.16,.16),(.42,.12),(.55,0),(1,0)]); m['recul']=rampe(x,[(0,0),(.10,.02),(.18,-.07),(.30,.03),(.42,0),(1,0)]); m['tangue']=rampe(x,[(0,0),(.12,-.018),(.18,.050),(.28,-.014),(.40,0),(1,0)])
    if g=='touche': m['recul']=.05*sin(pi*x); m['tangue']=-.040*sin(pi*x)*(1-x); m['secousse']=.02*sin(pi*x); m['elan']=.16*sin(pi*x)
    return m
from engins_gestes import GESTES
ENGINS={'belier':dict(f=belier,ech=.90,cadre=(780,600,390,350),gestes=GESTES['belier']),'catapulte':dict(f=catapulte,cadre=(620,620,310,390),gestes=GESTES['catapulte'])}
def terre(c=(.125,.150,.050)): o=objet('terre',[(-9,-9,-.004),(9,-9,-.004),(9,9,-.004),(-9,9,-.004)],[(0,1,2,3)],m_uni('terre',c,.9),False); o.visible_camera=False; o.visible_glossy=False; return o
class Engin:
    def __init__(s,nom):
        s.nom=nom; s.d=ENGINS[nom]; av=set(bpy.data.objects); s.fixe,s.anime=s.d['f'](); s.piv=bpy.data.objects.new('pivot',None); s.cap=bpy.data.objects.new('cap',None); sc=bpy.context.scene.collection.objects; sc.link(s.piv); sc.link(s.cap); s.piv.parent=s.cap; s.cap.scale=(s.d.get('ech',1),)*3; s.mob=[]
        [bpy.data.objects.remove(o) for o in list(bpy.context.scene.objects) if o not in av and o not in set(s.fixe) and o not in(s.piv,s.cap)]
        for o in s.fixe: o.parent=s.piv
        s.base={o:o.matrix_basis.copy() for o in s.fixe}
    def pose(s,g,i):
        q=s.d['gestes'][g]; x=i/q['n'] if g=='marche' else i/max(1,q['n']-1); m=etat(s.nom,g,x); [bpy.data.objects.remove(o) for o in s.mob]; graine(7); random.seed(7); av=set(bpy.data.objects); L_=s.anime(g,x,m); [bpy.data.objects.remove(o) for o in set(bpy.data.objects)-av-set(L_)]; [bpy.data.meshes.remove(e) for e in list(bpy.data.meshes) if not e.users]; s.mob=L_
        for o in s.mob: o.parent=s.piv
        s.piv.rotation_euler=(m['tangue'],0,0); s.piv.location=(0,m['recul'],m['secousse']); bpy.context.view_layer.update()
        for o,b in s.base.items(): o.matrix_basis=b
        if g=='mort': s.effondre(x)
        bpy.context.view_layer.update()
    def effondre(s,x):
        """la charpente cède : chaque pièce tombe de son poids, roule un peu, et reste au sol"""
        r=random.Random(9); G={}
        for o in s.fixe+s.mob:
            if o.type not in('MESH','CURVE'): continue
            if o.get('clou') and not o.get('lot'): o.matrix_basis=M.Scale(0 if x>.08 else 1,4)@o.matrix_basis; continue
            G.setdefault(o.get('lot') or o.name,[]).append(o)
        for L_ in G.values():
            P_=[o.matrix_basis@V(b) for o in L_ for b in o.bound_box]; lo=V([min(p[i] for p in P_) for i in range(3)]); hi=V([max(p[i] for p in P_) for i in range(3)]); c=(lo+hi)/2; g=hi-lo; plat=min(g)/2
            dep=.30*min(1,max(0,1-c.z/2.4))*r.random(); t=max(0,min(1,(x-dep)/(1-dep))); ch=min(1,(t*1.35)**2); bas=plat+.02+(.05+.30*r.random())*min(1,c.z/1.6); z=c.z+(min(c.z,bas)-c.z)*ch; ec=1+.30*ch*min(1,c.z)
            roue=max(g.y,g.z)<1.0 and g.x<.45 and abs(g.y-g.z)<.05   # une roue se couche à plat
            a=V((0,(1 if c.x>0 else -1)*(1.35+.2*r.random()),r.uniform(-.5,.5)))*ch if roue else V((r.uniform(-1,1)*(.9 if c.z>1.2 else .35),r.uniform(-1,1)*(.55 if c.z>1.2 else .30),r.uniform(-.6,.6)))*ch
            if any(o.get('calme') for o in L_): a=a*.24; Q_=__import__('mathutils').Euler(a).to_matrix(); z=max(z,.015-min((Q_@(p-c)).z for p in P_))      # un grand pan de toit s'affaisse d'une pièce, sans s'enfoncer dans le sol
            m_=M.Translation((c.x*ec,c.y*(1+.12*ch),z))@__import__('mathutils').Euler(a).to_matrix().to_4x4()@M.Translation(-c)
            for o in L_: o.matrix_basis=m_@o.matrix_basis
    def tourne(s,k): s.cap.rotation_euler=(0,0,cran(k)*pi/4); bpy.context.view_layer.update()
def ombres_portees(nom,gestes,pose):
    """l'ombre de chaque pose au sol, dans les huit directions, à partir d'un semis de points sur toutes les surfaces"""
    import ombres as Om,time; t0=time.time(); Om.W,Om.H,Om.AX,Om.AY=260,200,120,105; Om.F=2; os.makedirs(f'{R_}/sortie/ombres',exist_ok=True)
    def points():
        dg=bpy.context.evaluated_depsgraph_get(); Q=[]
        for o in bpy.context.scene.objects:
            if o.type not in('MESH','CURVE'): continue
            e=o.evaluated_get(dg); m=e.to_mesh(); m.calc_loop_triangles(); v=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',v); t=np.empty(len(m.loop_triangles)*3,int); m.loop_triangles.foreach_get('vertices',t); W=np.array(o.matrix_world); v=v.reshape(-1,3)@W[:3,:3].T+W[:3,3]
            if len(t): Q.append(Om.semis(v,t.reshape(-1,3),.011))
            e.to_mesh_clear()
        return np.concatenate(Q)
    for g,q in gestes.items():
        if Om.VIRAGE and g not in('marche','course'): continue
        S=[]
        for i in range(q['n']): pose(g,i); P=points(); S.append([Om.ombre(P,k) for k in Om.VUES])
        S=np.array(S); np.savez_compressed(f'{R_}/sortie/ombres/{nom}-{g}{Om.SUITE}.npz',s=(S*255).round().astype(np.uint8)); print(g,S.shape,round(time.time()-t0),'s',flush=True)
def principal():
    import time; t0=time.time(); nom,mode=sys.argv[1:3]; ENGINS[nom].get('mat',matieres_engins)(); N=Engin(nom); print('monté',round(time.time()-t0),'s',sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH'),'faces',flush=True)
    if mode in('essai','rendu'):
        sc=eclaire(int(os.environ.get('ECH','14')),int(os.environ.get('COEURS','1'))); appoint(); reflets(sc); terre(); sc.render.use_persistent_data=True; sc.cycles.adaptive_threshold=.03; sc.cycles.max_bounces=4; sc.cycles.use_denoising=True
        l,h,ax,ay=N.d['cadre']; camera_jeu(sc,l,h,ax,ay,PX)
        if os.environ.get('VUE'): z,la,az,el=map(float,os.environ['VUE'].split(',')); t=int(os.environ.get('TAILLE','900')); co=sc.camera; d=V((sin(math.radians(az))*cos(math.radians(el)),-cos(math.radians(az))*cos(math.radians(el)),sin(math.radians(el)))); co.data.ortho_scale=la; co.location=V((0,float(os.environ.get('Y0','0')),z))+d*60; co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); sc.render.resolution_x=t; sc.render.resolution_y=int(t*.8)      # une vue de près, pour contrôler
    if mode=='essai':
        from PIL import Image; out=sys.argv[4]; r=[]
        for b in sys.argv[3].split(';'):
            g,ks=b.split(':'); g,_,i=g.partition('@'); N.pose(g,int(i or 0))
            for k in ks.split('.'): N.tourne(k); sc.render.filepath=out+'_t.png'; bpy.ops.render.render(write_still=True); q=Image.open(out+'_t.png').convert('RGBA'); f=Image.new('RGBA',q.size,(104,128,52,255)); f.alpha_composite(q); r.append(f.convert('RGB').copy()); print(g,k,round(time.time()-t0),'s',flush=True)
        S_=Image.new('RGB',(sum(q.width for q in r),r[0].height)); x=0
        for q in r: S_.paste(q,(x,0)); x+=q.width
        S_.save(out); os.remove(out+'_t.png'); print('FINI',S_.size)
    D_=f'{R_}/sortie/troupes/{nom}'; os.makedirs(D_,exist_ok=True)
    if mode=='rendu':
        for b in sys.argv[3].split(';'):
            g,ks=b.split(':')
            for i in range(N.d['gestes'][g]['n']):
                F=[(k,f'{D_}/{g}_{k}_{i:02d}.png') for k in ks.split('.')]; F=[q for q in F if not os.path.exists(q[1])]
                if not F: continue
                N.pose(g,i)
                for k,f in F: N.tourne(k); serre(sc); sc.render.filepath=f[:-4]+'.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(f[:-4]+'.tmp.png',f)
        print('FINI',nom,sys.argv[3],round(time.time()-t0),'s')
    if mode=='ombre': ombres_portees(nom,N.d['gestes'],lambda g,i:(N.tourne(0),N.pose(g,i)))
if __name__=='__main__': principal()
