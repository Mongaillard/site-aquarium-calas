# chantier.py : un bâtiment qui se construit, en trois étapes, pour les emprises 3×3 et 2×2 (tous les peuples)
from batis import *
def mur_brut(a,b,haut,e=.24,trous=(),l=.52,h=.29):
    """rangs de pierres posés un à un ; haut(s) : hauteur atteinte à la fraction s ; trous : (s0, s1, z0, z1)"""
    a,b=V((*a,0)),V((*b,0)); d=b-a; L_=d.length; g=math.atan2(d.y,d.x); u=d.normalized(); P=[]; j=0
    while j*h<4.2:
        x=-(j%2)*l*.5
        while x<L_+e:
            w=l*U(.85,1.15); x0,x1=max(e,x),min(L_+e,x+w); s=(x0+x1)/2/L_; z=(j+.5)*h; x+=w
            if x1-x0<.10 or z>haut(s)+U(-.06,.06) or any(p<s<q and zz<z<zt for p,q,zz,zt in trous): continue
            c=a+u*((x0+x1)/2); P.append(((c.x,c.y,z),((x1-x0)/2-.008,e+U(-.015,.02),h/2-.006),g))
        j+=1
    return [amas('brut',P,X.brute,.02)] if P else []
def echafaudage(a,b,h,rec=.62,pas=1.25,echelle=True):
    """perches, traverses, planchers et échelle, à `rec` devant le mur a→b (dehors à droite)"""
    a,b=V((*a,0)),V((*b,0)); d=b-a; L_=d.length; u=d.normalized(); n=V((u.y,-u.x,0)); m=max(2,round(L_/pas)+1); O=[]; Z=V((0,0,1))
    for i in range(m):
        p=a+u*(L_*i/(m-1))
        for q,r in((rec,.050),(rec*.42,.042)): O.append(tube('perche',[p+n*q,p+n*q+Z*(h+U(.25,.6))+u*U(-.04,.04)],r,X.poutre,res=2))
        for z in np.arange(1.0,h+.01,1.0): O.append(tube('trav',[p+n*(rec+.18)+Z*z,p-n*.05+Z*z],.035,X.poutre,res=2))
    for z in np.arange(1.0,h+.01,1.0):
        O.append(tube('lisse',[a+n*rec+Z*(z+.02)-u*.15,b+n*rec+Z*(z+.02)+u*.15],.038,X.poutre,res=2)); P=[]
        for k in range(3): c=(a+b)/2+n*(rec*.42+.02+k*.17)+Z*(z+.07)+u*U(-.12,.12); P.append(((c.x,c.y,c.z),(L_/2*U(.86,1.02),.078,.022),math.atan2(u.y,u.x)+U(-.01,.01)))
        O.append(amas('planches',P,X.boisc2,.006))
    for i in range(m-1):
        if i%2==0: O.append(tube('diag',[a+u*(L_*i/(m-1))+n*(rec+.05)+Z*.1,a+u*(L_*(i+1)/(m-1))+n*(rec+.05)+Z*min(h,1.9)],.030,X.poutre,res=2))
    if echelle:
        c=a+u*L_*.62+n*(rec+.55); t=a+u*L_*.62+n*(rec+.06)+Z*(min(h,2.0)+.35)
        for s in(-1,1): O.append(tube('mont',[c+u*s*.15,t+u*s*.15],.028,X.boisc2,res=2))
        for k in range(1,9): q=c.lerp(t,k/9); O.append(tube('barreau',[q-u*.15,q+u*.15],.018,X.boisc2,res=2))
    return O
def tas_pierres(p,a=0,n=9,s=.26):
    P=[]; k=0
    for z,m in((0,3),(1,2),(2,1)):
        for i in range(m):
            for j in range(2 if z<2 else 1): P.append((((i-(m-1)/2)*s*2.15+U(-.03,.03),(j-.5)*s*1.5*(z<2)+U(-.03,.03),s*(.62+z*1.22)),(s*U(.90,1.02),s*.66,s*.58),U(-.10,.10))); k+=1
    return ici([amas('tas',P,X.brute,.025)],p,a)
def tas_bois(p,a=0,l=1.7): return ici([amas('madriers',[((U(-.06,.06),(i-(3-z)/2)*.19+.09,.07+z*.13),(l/2*U(.92,1.04),.085,.058),U(-.03,.03)) for z in range(3) for i in range(4-z)],X.boisc2,.010)],p,a)
def tas_sable(p,r=.55,mat=None):
    vs=[(0,0,r*.62)];fs=[]; n=22
    for k in range(1,7):
        for i in range(n): a=tau*i/n; q=r*k/6*(1+.12*perlin.noise(V((cos(a)*1.5,sin(a)*1.5,p[0])))); vs.append((q*cos(a),q*sin(a),r*.62*(1-k/6)**1.25))
    fs=[(0,1+i,1+(i+1)%n) for i in range(n)]+[(1+k*n+i,1+(k+1)*n+i,1+(k+1)*n+(i+1)%n,1+k*n+(i+1)%n) for k in range(5) for i in range(n)]; return ici([objet('tsable',vs,fs,mat or X.sable)]+[tube('pelle',[(-.05,0,r*.5),(.30,-.12,r*1.55)],.025,X.boisc2,res=2)],p)
def brouette(p,a=0):
    c=[biseaute('caissebr',[(-.32,-.20,.30),(.30,-.16,.24),(.30,.16,.24),(-.32,.20,.30),(-.40,-.27,.56),(.44,-.24,.52),(.44,.24,.52),(-.40,.27,.56)],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],X.boisc2,.015)]; c+=penche([rond('roue',(0,0,-.035),[(.02,0),(.19,0),(.19,.07),(.02,.07)],X.poutre,16)],(.50,0,.19),'X',pi/2)
    for s in(-1,1): c+=[tube('bras',[(.50,s*.08,.19),(-.95,s*.26,.46)],.028,X.poutre,res=2),tube('pied',[(-.32,s*.22,.34),(-.36,s*.24,0)],.026,X.poutre,res=2)]
    return ici(c+[amas('chgt',[((U(-.22,.25),U(-.12,.12),.58+U(0,.06)),(.13,.09,.08),U(0,3)) for _ in range(5)],X.brute,.02)],p,a)
def chevre(p,h=2.6,a=0):
    """la chèvre de levage : trois perches, une poulie, un bloc suspendu"""
    t=V((0,0,h)); O=[tube('ch',[V((.85*cos(b),.85*sin(b),0)),t+V((.05*cos(b),.05*sin(b),.12))],.055,X.poutre,res=3) for b in(pi/2,pi/2+tau/3,pi/2+2*tau/3)]
    return ici(O+spheres([tuple(t-V((0,0,.12)))],.10,X.fer)+[tube('corde',[t-V((0,0,.15)),(0,0,h*.42)],.014,X.lin,res=2),boite('bloc',-.26,.26,-.18,.18,h*.42-.36,h*.42,X.brute,.03)],p,a)
def piquets(P,z=.42): return [tube('pq',[(x,y,0),(x+U(-.03,.03),y,z)],.030,X.boisc2,res=2) for x,y in P]+[tube('fil',[(*P[i],z*.82),(*P[(i+1)%len(P)],z*.82)],.010,X.lin,res=1) for i in range(len(P))]
def chantier(c,etape):
    """c : demi-côté du plan ; etape 0 à 2"""
    if not hasattr(X,'brute'): X.brute=varie(m_enduit('brute',(.60,.485,.335)),.22)
    graine(61+etape+int(c*10)); a=c; O=terre_battue(lambda t:(1/((abs(cos(t))/(a*1.50))**3+(abs(sin(t))/(a*1.50))**3))**(1/3)*(1+.10*perlin.noise(V((cos(t)*2,sin(t)*2,etape*3+a)))),.74); g=a>3; H=(.40,1.55,2.55)[etape]*(1 if g else .86); C=[(-a,-a),(a,-a),(a,a),(-a,a)]
    onde_=lambda k,am:(lambda s:H+am*perlin.noise(V((s*3.1,k*7.3,etape*2.0)))*1.7)
    porte=(.5-.62/(2*a),.5+.62/(2*a),-1,1.75); fen=[(q-.28/(2*a),q+.28/(2*a),.95,1.75) for q in((.2,.8) if g else (.18,.82))]
    for k in range(4): O+=mur_brut(C[k],C[(k+1)%4],onde_(k,(.12,.55,.30)[etape]),.24,([porte]+fen if k==0 else fen+[(.5-.28/(2*a),.5+.28/(2*a),.95,1.75)]) if etape else ([porte] if k==0 else []))
    if g: O+=mur_brut((-a*.1,-a+.02),(-a*.1,a-.50),(lambda s:H*.75*(1+.3*sin(s*9))),.18,[(.40,.55,-1,1.6)])
    O+=[boite('solint',-a,a,-a,a,0,.05,X.sable,0)]
    if etape==0: O+=piquets([(-a*1.16,-a*1.16),(a*1.16,-a*1.16),(a*1.16,a*1.16),(-a*1.16,a*1.16)])+tas_pierres((a*.45,a*.05,.05),.3)+tas_bois((-a*.62,a*.30,.05),1.25,1.6 if g else 1.2)
    if etape>=1:
        O+=echafaudage((-a,-a),(a,-a),1.0 if etape==1 else 2.0)+echafaudage((a,-a),(a,a),1.0 if etape==1 else 2.0,.62,1.25,False)
    if etape==1: O+=tas_pierres((a*.5,a*.35,.05),.5)+tas_bois((-a*.55,-a*.2,.05),.2,1.5 if g else 1.0)
    if etape==2:   # la charpente
        z=H-.05; f=1.05 if g else .85; n=6 if g else 4
        for k in range(n): y=-a+2*a*k/(n-1); O+=[tube('ferme',[(-a,y,z),(0,y,z+f)],.065,X.boisc2,res=3),tube('ferme',[(a,y,z),(0,y,z+f)],.065,X.boisc2,res=3),tube('entrait',[(-a,y,z),(a,y,z)],.06,X.poutre,res=3),tube('poincon',[(0,y,z),(0,y,z+f)],.05,X.poutre,res=2)]
        O+=[tube('faitage',[(0,-a-.15,z+f),(0,a+.15,z+f)],.07,X.boisc2,res=3)]+[tube('panne',[(s*a*q,-a-.12,z+f*(1-q)+.05),(s*a*q,a+.12,z+f*(1-q)+.05)],.045,X.boisc2,res=2) for s in(-1,1) for q in(.33,.66,.98)]
    O+=drapeau((-a-.12,-a-.25,0),H+1.5,.95,.44,38*pi/180+.12)
    # autour : la chèvre, la brouette, le mortier, les réserves
    k=a/3.7; O+=chevre((-a*.72,-a-1.25*k-.25,0),2.3 if g else 1.8,.4)+tas_pierres((a+1.15,-a*.30,0),pi/2-.1)+tas_sable((a*.62,-a-1.15,0),.52 if g else .42)+brouette((.05,-a-1.30,0),.5)
    if g: O+=tas_bois((a+1.2,a*.45,0),pi/2+.08)+tonneau((a*.98,-a-1.05,0),.20,.50)+sac((a*1.12,-a-.75,0),.32)
    return O+[q for x,y in[(U(-1.45,1.45)*a,U(-1.45,1.45)*a) for _ in range(60)] if max(abs(x),abs(y))>a*1.28 for q in(brins(6,.07,U(.12,.26),.8,X.brin,.018,p=(x,y,0)),)]
