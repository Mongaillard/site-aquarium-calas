# solariens.py : les treize bâtiments du peuple du désert (grès doré, murs en talus, corniches peintes, palmes, voiles bleues, soleils d'or)
from batis import *
from vivant import *
from atlantes import porte, flanc, ratelier_arcs, epee, ratelier_epees, tas_charbon, foyer, chevalet, pile_planches, buche, brouette_
G=pi/2
def matieres_sol():
    """les mêmes outils, d'autres matières : on remplace la pierre, le sol et les plantes des Atlantes"""
    X.soleil=True; X.mur=m_mur('gres',(.455,.262,.098),(.640,.400,.170),.92,.40,(.330,.195,.085),0); X.mur2=m_mur('gres2',(.350,.200,.078),(.500,.310,.130),.80,.34,(.260,.150,.065),0); X.crepi=coulures(m_enduit('crepi',(.640,.420,.190)),.28); X.crepi2=coulures(m_enduit('crepi2',(.530,.330,.140)),.30)
    X.creme=X.blanc=m_enduit('creme',(.720,.520,.265)); X.claveau=varie(m_enduit('clav2',(.610,.400,.180)),.20); X.pave=varie(m_enduit('pavor',(.520,.335,.145)),.26,.010,.2); X.pave2=varie(m_enduit('pavor2',(.640,.440,.215)),.18); X.brute=varie(m_enduit('brutor',(.640,.420,.190)),.24)
    X.sable=m_enduit('sableor',(.560,.325,.092)); X.sable.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.95; X.roche=m_roche('rocor',(.400,.245,.105),part=0); X.nue=m_roche('nuor',(.480,.300,.130),part=0)
    X.turq=m_uni('turq',(.015,.360,.340),.50,0,.2); X.ocre=m_uni('ocre',(.500,.120,.035),.75,0,.2); X.galond=m_uni('galond',(.620,.330,.045),.55,.15,.25); X.glyphe=m_uni('glyphe',(.250,.130,.050),.9,0,.25); X.roseau=varie(m_bois('roseau',(.520,.345,.130)),.35); X.stipe=m_bois('stipe',(.250,.155,.080)); X.datte=m_uni('datte',(.420,.130,.020),.5,0,.3)
    X.palme=F('palme',(.030,.085,.012),(.085,.190,.026),(.220,.350,.060),.38); X.chene=F('arga',(.055,.085,.022),(.130,.170,.048),(.260,.300,.105)); X.brin=clair(F('alfa',(.230,.200,.050),(.400,.340,.095),(.580,.500,.180)),.45); X.statue=X.creme; X.faite=X.dore
    X.mosaique=m_mosaique('mosaol',(.030,.33,.40),(.22,.72,.68),(.55,.50,.36),6)
# ---- murs en talus, corniches, peintures
def talus(nom,x0,x1,y0,y1,z0,z1,k,mat,b=.03):
    """un bloc dont les murs rentrent de k vers le haut"""
    return biseaute(nom,[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0+k,y0+k,z1),(x1-k,y0+k,z1),(x1-k,y1-k,z1),(x0+k,y1-k,z1)],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat,b)
def ceinture(nom,x0,x1,y0,y1,prof,mats,pas=.15):
    """un profil (débord, z) qui fait le tour d'un rectangle, peint en bandes verticales"""
    vs=[];fs=[];mi=[]; c=lambda e:[(x0-e,y0-e),(x1+e,y0-e),(x1+e,y1+e),(x0-e,y1+e)]; t=0
    for s in range(4):
        L_=((x1-x0) if s%2==0 else (y1-y0)); n=max(2,round(L_/pas)); k=len(vs)
        for e,z in prof:
            a,b=c(e)[s],c(e)[(s+1)%4]
            for i in range(n+1): u=i/n; vs.append((a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u,z))
        for j in range(len(prof)-1):
            for i in range(n): fs.append((k+j*(n+1)+i,k+j*(n+1)+i+1,k+(j+1)*(n+1)+i+1,k+(j+1)*(n+1)+i)); mi.append((i+t)%len(mats))
        t+=n
    o=objet(nom,vs,fs,mats[0],True)
    for m in mats[1:]: o.data.materials.append(m)
    o.data.polygons.foreach_set('material_index',mi); return o
def corniche(x0,x1,y0,y1,z,s=.30,ev=.17,pas=.14,toit=True):
    """la gorge égyptienne : boudin, gorge peinte évasée, bandeau"""
    O=[boite('bdn',x0-.045,x1+.045,y0-.045,y1+.045,z-.05,z+.04,X.creme,.035),ceinture('gor',x0,x1,y0,y1,[(.012,z+.03),(.018,z+s*.40),(.055,z+s*.66),(.115,z+s*.88),(ev,z+s)],[X.drap,X.creme,X.turq,X.creme],pas)]
    e=ev; return O+[boite('bnd',x0-e,x1+e,y0-e,y1+e,z+s,z+s+.10,X.creme,.018)]+([boite('trs',x0-e+.10,x1+e-.10,y0-e+.10,y1+e-.10,z+s+.09,z+s+.115,X.crepi2,0)] if toit else [])
def frise(x0,x1,y0,y1,z,h=.17,mats=None): return [ceinture('fri',x0,x1,y0,y1,[(.016,z),(.018,z+h)],mats or [X.drap,X.drap,X.creme,X.turq,X.creme,X.dore],.085),*[ceinture('frb',x0,x1,y0,y1,[(0,q),(.030,q),(.030,q+.045),(0,q+.045)],[X.dore],9) for q in(z-.045,z+h)]]
def glyphes(l,h,p,a=0,pente=0,pas=.17,g=0):
    """des colonnes de hiéroglyphes gravées dans le mur (plan y=0)"""
    P=[]; n=max(1,int(l/pas)); graine(9000+g) if g else None
    for i in range(n):
        x=(i+.5)*l/n-l/2; z=.06
        while z<h-.10:
            k=int(U(0,5)); d=U(.045,.075)
            P+={0:[((x,0,z+d*.5),(d*.75,.006,d*.18),0)],1:[((x,0,z+d*.6),(d*.22,.006,d*.62),0)],2:[((x-d*.4,0,z+d*.5),(d*.25,.006,d*.45),0),((x+d*.4,0,z+d*.3),(d*.25,.006,d*.25),0)],3:[((x,0,z+d*.55),(d*.42,.006,d*.42),0)],4:[((x,0,z+d*.9),(d*.70,.006,d*.12),0),((x,0,z+d*.35),(d*.50,.006,d*.14),0)]}[k]; z+=d*1.75
        if i: P.append(((x-l/n/2,0,h/2),(.007,.005,h/2),0))
    o=amas('gly',P,X.glyphe,0); o.matrix_basis=M.Rotation(-pente,4,'X')@o.matrix_basis; return ici([o],p,a)
def soleil(p,r,a=0,n=16,ep=.06):
    """le disque d'or et ses rayons, contre un mur (vers -Y)"""
    O=penche([rond('sd',(0,0,0),[(r*.60,0),(r*.60,ep),(r*.52,ep*1.5),(r*.46,ep*1.1),(r*.40,ep*1.2),(.001,ep*2.2)],X.dore,28)],(0,0,0),'X',pi/2); vs=[];fs=[]
    for i in range(n): q=tau*i/n; R=r*(1.0 if i%2==0 else .84); w=tau/n*.36; k=len(vs); vs+=[(r*.62*cos(q-w),-.01,r*.62*sin(q-w)),(r*.62*cos(q+w),-.01,r*.62*sin(q+w)),(R*cos(q),-.02,R*sin(q)),(r*.70*cos(q),-ep*1.1,r*.70*sin(q))]; fs+=[(k,k+3,k+2),(k+3,k+1,k+2),(k,k+1,k+3)]
    return ici(O+[objet('ry',vs,fs,X.dore,False)],p,a)
def soleil_aile(p,l,a=0):
    """le soleil ailé au-dessus des portes"""
    r=l*.11; O=penche([rond('sd',(0,0,0),[(r,0),(r,.05),(.001,.09)],X.dore,18)],(0,-.02,0),'X',pi/2); n=9
    for s in(-1,1):
        for i in range(n): t=i/(n-1); q=.10-.62*t; L_=l*(.50-.22*t); O.append(tube('ail',[(s*r*.9,-.03,.02-.02*t),(s*(r+L_*.55),-.05,.05+L_*.55*sin(q)),(s*(r+L_),-.03,.02+L_*sin(q)*.9)],lambda u:l*.022*(1-u*.55),(X.dore,X.turq,X.drap)[i%3],res=2))
    return ici(O,p,a)
def baie(x,z,l,h,y,claustra=True):
    """une fenêtre étroite à claustra de bois"""
    O=[boite('bn',x-l/2,x+l/2,y-.012,y+.04,z,z+h,X.noir,0),amas('bc',[((x+s*(l/2+.035),y-.03,z+h/2),(.035,.045,h/2+.03),0) for s in(-1,1)]+[((x,y-.035,z+h+.05),(l/2+.10,.055,.05),0),((x,y-.035,z-.03),(l/2+.09,.055,.03),0)],X.creme,.010)]
    if claustra: O.append(amas('cl',[((x-l/2+(i+.5)*l/3,y-.03,z+h/2),(.012,.012,h/2),0) for i in range(3)]+[((x,y-.03,z+(i+.5)*h/4),(l/2,.012,.012),0) for i in range(4)],X.boisc2,0))
    return O
def portail(x,z,l,h,y,ouvert=False):
    """une porte à jambages peints, linteau à gorge, vantaux ferrés d'or"""
    O=[boite('pn',x-l/2,x+l/2,y-.012,y+.05,z,z+h,X.noir,0)]+[boite('pj',x+s*(l/2+.10)-.10,x+s*(l/2+.10)+.10,y-.10,y+.05,z,z+h+.02,X.creme,.018) for s in(-1,1)]+[boite('pl',x-l/2-.22,x+l/2+.22,y-.11,y+.05,z+h,z+h+.20,X.creme,.018)]
    O+=[ceinture('pg',x-l/2-.20,x+l/2+.20,y-.09,y+.02,[(.01,z+h+.20),(.02,z+h+.30),(.07,z+h+.40)],[X.drap,X.creme,X.turq,X.creme],.10),boite('pt',x-l/2-.28,x+l/2+.28,y-.17,y+.04,z+h+.40,z+h+.47,X.creme,.012)]+soleil_aile((x,y-.11,z+h+.09),l*1.05)
    if not ouvert: O+=[amas('vt',[((x+(i-2.5)*l/6,y-.030,z+h/2),(l/12-.006,.020,h/2),0) for i in range(6)],X.planche,.006),amas('vb',[((x,y-.055,z+h*k),(l/2,.010,.030),0) for k in(.18,.52,.86)],X.dore,.004)]
    return O+glyphes(.12,h*.9,(x-l/2-.10,y-.105,z+.05))+glyphes(.12,h*.9,(x+l/2+.10,y-.105,z+.05))
def pylone(x0,x1,y0,y1,h,k=.26,ban=True,g=1,mat=None):
    """le môle d'une porte monumentale : murs en talus, tores aux angles, corniche, gravures, longue bannière"""
    O=[talus('pyl',x0,x1,y0,y1,0,h,k,mat or X.mur,.02),talus('pys',x0-.08,x1+.08,y0-.08,y1+.08,0,.34,.03,X.mur2,.03)]
    for x,sx in((x0,1),(x1,-1)):
        for y,sy in((y0,1),(y1,-1)): O.append(tube('tor',[(x,y,.30),(x+sx*k,y+sy*k,h)],.050,X.creme,res=3))
    q=k*.97; O+=corniche(x0+q,x1-q,y0+q,y1-q,h); l=x1-x0; p=math.atan(k/h)
    if g: O+=glyphes(l*.80,h*.30,((x0+x1)/2,y0+k*.42/h*1.0-.008+k*.0,.42),0,p,.19)+ici(glyphes((y1-y0)*.70,h*.30,(0,0,0),0,p,.19),(x1-k*.42/h+.008,(y0+y1)/2,.42),G)
    if ban: O+=penche(fanion(min(.62,l*.44),h*.62),((x0+x1)/2,y0+k*.93+.01,h*.93),'X',-p)
    return O
def obelisque(p,h,l=.20,g=0):
    """une aiguille de pierre gravée, à pointe d'or, sur son socle"""
    e=l*.68; z=.34; O=[boite('obs',-l*1.75,l*1.75,-l*1.75,l*1.75,0,.24,X.mur2,.025),boite('obs2',-l*1.40,l*1.40,-l*1.40,l*1.40,.23,z,X.creme,.020),biseaute('obl',[(s*l,t*l,z) for s,t in((-1,-1),(1,-1),(1,1),(-1,1))]+[(s*e,t*e,h) for s,t in((-1,-1),(1,-1),(1,1),(-1,1))],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],X.creme,.012),prisme('obp',(0,0,h),e*1.44,.010,l*2.0,X.dore,4,.006,pi/4),boite('obd',-e-.015,e+.015,-e-.015,e+.015,h-.05,h+.01,X.dore,.006)]
    t=math.atan((l-e)/(h-z)); return ici(O+glyphes(l*1.1,(h-z)*.88,(0,-l-.002,z+.05),0,t,.22)+ici(glyphes(l*1.1,(h-z)*.88,(0,0,0),0,t,.22),(l+.002,0,z+.05),G),p)
def colonne_p(p,h,r=.17):
    """une colonne papyrus : fût renflé, liens peints, chapiteau en corolle"""
    n=24; vs=[];fs=[];mi=[]; pr=[(r*.86,h*.80),(r*.92,h*.84),(r*1.18,h*.90),(r*1.62,h*.955),(r*1.66,h*.965),(r*1.2,h*.965)]
    for u,z in pr: vs+=[(u*cos(tau*i/n),u*sin(tau*i/n),z) for i in range(n)]
    for j in range(len(pr)-1):
        for i in range(n): fs.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)); mi.append((i//2)%3 if j<4 else 1)
    c=objet('cor',vs,fs,X.drap); c.data.materials.append(X.creme); c.data.materials.append(X.turq); c.data.polygons.foreach_set('material_index',mi)
    O=[rond('fut',(0,0,0),[(r*1.45,0),(r*1.45,.07),(r*1.30,.10),(r*.84,.11),(r*1.05,h*.12),(r*1.06,h*.22),(r*.98,h*.58),(r*.86,h*.80)],X.creme,20),c,boite('aba',-r*.95,r*.95,-r*.95,r*.95,h*.96,h,X.creme,.015)]
    return ici(O+[rond('li%d'%i,(0,0,h*(.70+.026*i)),[(r*.945,0),(r*.965,.012),(r*.945,h*.020)],(X.dore,X.drap,X.dore,X.turq)[i],20) for i in range(4)],p)
# ---- toits plats, toiles et bois
def parapet(x0,x1,y0,y1,z,h=.24,e=.13,mat=None): m=mat or X.crepi; return [boite('pp',x0,x1,y0,y0+e,z,z+h,m,.025),boite('pp',x0,x1,y1-e,y1,z,z+h,m,.025),boite('pp',x0-.004,x0+e,y0-.004,y1+.004,z,z+h+.008,m,.025),boite('pp',x1-e,x1+.004,y0-.004,y1+.004,z,z+h+.008,m,.025),boite('tr',x0+e*.5,x1-e*.5,y0+e*.5,y1-e*.5,z-.02,z+.03,X.crepi2,0)]
def merlons(a,b,z,mat=None,l=.30,h=.34,e=.16):
    """créneaux arrondis d'une enceinte de terre"""
    a,b=V((*a,0)),V((*b,0)); d=b-a; n=max(2,round(d.length/(l*1.75))); an=math.atan2(d.y,d.x); return [amas('mer',[(tuple(a.lerp(b,(i+.5)/n)+V((0,0,z+h*.42))),(l/2,e/2,h*.42),an) for i in range(n)]+[(tuple(a.lerp(b,(i+.5)/n)+V((0,0,z+h*.86))),(l*.32,e/2-.004,h*.14),an) for i in range(n)],mat or X.crepi,.035)]
def vigas(x0,x1,y,z,n=6): return [tube('vg',[(x0+(i+.5)*(x1-x0)/n,y+.12,z),(x0+(i+.5)*(x1-x0)/n,y-.16,z)],.045,X.stipe,res=2) for i in range(n)]
def terre(x0,x1,y0,y1,z0,h,k=.07,par=.24,mat=None): return [talus('mt',x0,x1,y0,y1,z0,z0+h,k,mat or X.crepi,.05)]+parapet(x0+k,x1-k,y0+k,y1-k,z0+h-.02,par,.14,mat)
def voile(A,B,C,D,creux=.22,nx=14,ny=10,bande=1,mat=None):
    """une toile tendue entre quatre points (A-B devant, D-C derrière), creusée, liserée d'or, à franges"""
    A,B,C,D=map(V,(A,B,C,D)); vs=[];fs=[];mi=[]
    for j in range(ny+1):
        for i in range(nx+1): u,v=i/nx,j/ny; p=A.lerp(B,u).lerp(D.lerp(C,u),v); vs.append(p-V((0,0,creux*4*(u*(1-u)*.55+v*(1-v)*.45)+.012*sin(u*17+v*5))))
    for j in range(ny):
        for i in range(nx): fs.append((j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i)); mi.append(1 if i<bande or i>=nx-bande or j<bande or j>=ny-bande else 0)
    k=len(vs)   # la frange du bord de devant et des côtés visibles
    for q in([i for i in range(nx+1)],[j*(nx+1)+nx for j in range(ny+1)]):
        for a_,b_ in zip(q,q[1:]): c=len(vs); m=(vs[a_]+vs[b_])/2; vs+=[vs[a_],vs[b_],vs[b_]-V((0,0,.07)),m-V((0,0,.15)),vs[a_]-V((0,0,.07))]; fs.append((c,c+1,c+2,c+3,c+4)); mi.append(0)
    o=objet('voi',vs,fs,mat or X.drap); o.data.materials.append(X.galond); o.data.polygons.foreach_set('material_index',mi); return [o]
def mat_(p,h,r=.040,or_=True): return [tube('mt',[p,(p[0],p[1],p[2]+h)],r,X.poutre,res=3)]+(pointe((p[0],p[1],p[2]+h),.11) if or_ else [])
def dais(x0,x1,y0,y1,z,h,creux=.20,dz=0,or_=True):
    """quatre mâts et leur voile (dz : l'arrière est plus haut)"""
    return mat_((x0,y0,z),h,.04,or_)+mat_((x1,y0,z),h,.04,or_)+mat_((x1,y1,z),h+dz,.04,or_)+mat_((x0,y1,z),h+dz,.04,or_)+voile((x0,y0,z+h-.04),(x1,y0,z+h-.04),(x1,y1,z+h+dz-.04),(x0,y1,z+h+dz-.04),creux)
def store(l,p,h0,h1,p_=(0,0,0),a=0,pieds=True):
    """un auvent bleu contre un mur : fond en y=0 (haut h1), bord en y=-p (haut h0)"""
    O=voile((-l/2,-p,h0),(l/2,-p,h0),(l/2,0,h1),(-l/2,0,h1),.09,12,7); 
    if pieds: O+=[o for s in(-1,1) for o in mat_((s*(l/2-.04),-p+.04,0),h0,.034,True)]
    return ici(O+[tube('sb',[(-l/2-.05,-p+.02,h0+.005),(l/2+.05,-p+.02,h0+.005)],.026,X.poutre,res=2)],p_,a)
def toit_roseaux(x0,x1,y0,y1,z0,z1,pas=.085):
    """un toit de roseaux : bottes couchées dans la pente (y0 bas, y1 haut), perches et liens"""
    n=int((x1-x0)/pas); O=[]
    for i in range(n): x=x0+(i+.5)*pas; d=U(-.10,.06); O.append(tube('ros',[(x+U(-.02,.02),y0-.10+d,z0+U(-.015,.02)),(x,(y0+y1)/2,(z0+z1)/2+U(0,.03)),(x+U(-.02,.02),y1+U(0,.05),z1+U(-.01,.03))],pas*.62,X.roseau,res=2))
    return O+[tube('per',[(x0-.10,y0+(y1-y0)*t,z0+(z1-z0)*t+.075),(x1+.10,y0+(y1-y0)*t,z0+(z1-z0)*t+.075)],.032,X.poutre,res=2) for t in(.06,.36,.66,.95)]
# ---- plantes et objets du désert
def palmier(p,h=2.6,g=0,r=.105,s=1.0,pen=.18):
    """un dattier : stipe à écailles, vraies palmes pennées qui retombent, régimes de dattes"""
    q=U(0,tau); dx,dy=pen*h*cos(q)*.45,pen*h*sin(q)*.45; m=int(h/.085); P=[V((dx*(k/m)**1.7,dy*(k/m)**1.7,h*k/m)) for k in range(m+1)]; O=[tube('sti',P,lambda t:r*(1.55-.75*min(1,t*3.2)+.0*t)*(1-.22*t)*(1.0 if int(t*m+.01)%2 else 1.17),X.stipe,res=2)]; c=P[-1]; vs=[];fs=[]
    for i in range(26):
        t=i/26; a=tau*i*.382+U(-.12,.12); e0=1.25-1.55*t+U(-.08,.08); L_=s*U(1.02,1.28)*(1-.10*t); d=V((cos(a),sin(a),0)); w=V((-d.y,d.x,0)); N=20; b=c+V((0,0,.05)); el=e0; Q=[]
        for j in range(N+1): Q.append((b.copy(),el)); u=d*cos(el)+V((0,0,sin(el))); b=b+u*(L_/N); el-=(.055+.050*(j/N))*(1.1 if e0>.4 else .85)
        for j in range(N):   # la nervure et ses folioles
            A,ea=Q[j]; B_,_=Q[j+1]; k=len(vs); vs+=[A-w*.012,A+w*.012,B_+w*.010,B_-w*.010]; fs.append((k,k+1,k+2,k+3))
            if j<2: continue
            f=s*.36*sin(pi*min(1,(j+2)/(N+3)))**.7*U(.85,1.1); u=(B_-A).normalized()
            for z in(-1,1):
                for h_ in(0,.5): S0=A.lerp(B_,h_); T_=S0+w*z*f*.72+u*f*.62-V((0,0,f*U(.28,.46))); k=len(vs); vs+=[S0-u*.016,S0+u*.020,T_]; fs.append((k,k+1,k+2))
    O.append(objet('palm',vs,fs,X.palme,False))
    for i in range(3): a=tau*i/3+q; e=c+V((cos(a)*.20,sin(a)*.20,-.22)); O+=spheres([tuple(e+V((U(-.055,.055),U(-.055,.055),U(-.12,.08)))) for _ in range(13)],.032,X.datte)
    return ici(O,p)
def aloes(p,l=.40,g=0): a=piece('agave',g%3); return ici([o for o in a[:1]],p,U(0,tau),l/.55)+[bpy.data.objects.remove(o) or None for o in a[1:]][:0]
def buissons(P): return [o for x,y,l,f in P for o in buisson_((x,y,0),l,f)]
def rochers(P,g=0): return [pierre((x,y,0),s,2200+g*13+i,False,U(.8,1.15)) for i,(x,y,s) in enumerate(P)]
def vase(p,h=.55,bleu=True): r=h; return jarre(p,h,X.terre2 if not bleu else X.creme)+([rond('vb',(p[0],p[1],p[2]+r*z),[(r*k,0),(r*k+.008,.01),(r*k,r*.07)],m,18) for z,k,m in((.38,.335,X.drap),(.55,.340,X.turq),(.66,.300,X.drap))] if bleu else [])
def coussins(P): return [boite('cs',x-.17,x+.17,y-.12,y+.12,z,z+.11,(X.drap,X.ocre,X.creme,X.turq)[i%4],.05) for i,(x,y,z) in enumerate(P)]
def natte(x0,x1,y0,y1,z): return [boite('nt',x0,x1,y0,y1,z,z+.018,X.dore,0),boite('nt2',x0+.05,x1-.05,y0+.05,y1-.05,z+.014,z+.026,X.drap,0)]
def degres(l,n,h,p_,q=(0,0,0),a=0): return ici(marches(l,n,h,p_,X.pave2),q,a)
def bassin(x0,x1,y0,y1,h=.34):
    """un bassin de pierre à margelle peinte, papyrus et lotus"""
    return [boite('b0',x0,x1,y0,y0+.16,0,h,X.creme,.025),boite('b0',x0,x1,y1-.16,y1,0,h,X.creme,.025),boite('b0',x0-.004,x0+.16,y0-.004,y1+.004,0,h+.008,X.creme,.025),boite('b0',x1-.16,x1+.004,y0-.004,y1+.004,0,h+.008,X.creme,.025),ceinture('bf',x0,x1,y0,y1,[(.010,h*.30),(.012,h*.66)],[X.drap,X.creme,X.turq,X.creme],.11),boite('bm',x0+.1,x1-.1,y0+.1,y1-.1,.01,.04,X.mosaique,0),boite('be',x0+.1,x1-.1,y0+.1,y1-.1,h*.72,h*.722,X.onde,0)]
def papyrus(p,h=.8,n=9): return [o for _ in range(n) for o in(lambda x,y,k:[tube('pt',[(p[0]+x*.4,p[1]+y*.4,p[2]),(p[0]+x,p[1]+y,p[2]+k)],.010,X.jonc,res=1),brins(9,.01,.17*h/.8,1.5,X.jonc,.008,.3,(p[0]+x,p[1]+y,p[2]+k))])(U(-.16,.16),U(-.16,.16),h*U(.7,1.05))]
def sol2s(g=0): return terre_battue(autour(3.95,3.95,.40,g),.70)
def sol3s(g=0): return terre_battue(autour(5.75,5.75,.45,g),.72)
def touffes(s,n,g,saute=lambda x,y:False): return verdure(bord(s,s,n,.86,1.05,saute,g),.06,.17)
def dattiers(P): return [o for x,y,h in P for o in palmier((x,y,0),h,s=.92+.06*h)]
def alfas(P): return [o for x,y,l in P for o in aloes((x,y,0),l,int(abs(x*7+y*3)))]
def dromadaire(p,a=0,s=1.30,boit=False): return modele('dromadaire-boit' if boit else 'dromadaire',p,a+G,s)
def sphinx_(p,a=0,s=.80,mat='gres'):
    """un sphinx couché sur son socle peint"""
    w,l=.46*s+.06,1.02*s+.10; return ici([boite('sps',-w-.06,w+.06,-l-.06,l+.06,0,.16,X.mur2,.03),boite('spm',-w,w,-l,l,.15,.46,X.creme,.02),ceinture('spf',-w,w,-l,l,[(.010,.24),(.012,.38)],[X.drap,X.drap,X.dore,X.turq],.10)]+modele('sphinx-couche',(0,0,.46),0,s,mat),p,a)
def chacal_(p,a=0,s=.78,mat='granit'):
    """le chacal veilleur, de granit noir, couché sur un coffre doré"""
    w,l=.30*s+.08,1.02*s+.06; return ici([boite('chs',-w-.05,w+.05,-l-.05,l+.05,0,.12,X.creme,.02),boite('chm',-w,w,-l,l,.11,.50,X.dore,.02),ceinture('chf',-w,w,-l,l,[(.010,.20),(.012,.40)],[X.drap,X.dore],.12)]+modele('chacal-couche',(0,0,.50),0,s,mat),p,a)
def colosse(p,a=0,s=1.75,mat='gres'):
    """un roi assis sur son trône, les mains sur les genoux"""
    b=.42*s; h=.80*s; return ici([boite('cos',-b-.12,b+.12,-.68*s-.06,.42*s+.08,0,.30,X.mur2,.03),boite('cot',-b,b,-.12*s,.40*s,.28,.28+h*.86,X.creme,.03),boite('cod',-b,b,.24*s,.40*s,.28,.28+h*1.20,X.creme,.03),boite('cop',-b*.9,b*.9,-.66*s,-.10*s,.28,.36,X.creme,.02)]+ici(glyphes(.42*s,h*.72,(0,0,0),0,0,.17),(b+.004,.14*s,.32),G)+modele('colosse',(0,-.02*s,.34),0,s,mat),p,a)
def veilleur(p,a=0,h=1.30,qui='gardien',mat='gres'): return garde(p,a,h,qui,mat)
def coupe_feu(p,h=.95):
    """un piédestal gravé, sa coupe d'or et son feu"""
    z=h*.62; return ici([talus('cfp',-.24,.24,-.24,.24,0,z,.05,X.creme,.02),boite('cfs',-.30,.30,-.30,.30,0,.12,X.mur2,.02),ceinture('cff',-.18,.18,-.18,.18,[(.022,z-.16),(.018,z-.05)],[X.drap,X.creme,X.turq],.08),rond('cfc',(0,0,z),[(.10,0),(.13,.04),(.30,.17),(.34,.24),(.34,.28),(.28,.27),(.20,.20)],X.dore,24)]+braises((0,0,z+.22),.22,14,.05)+flammes((0,0,z+.20),.20,.56,11),p)
def table_or(p,a=0): return ici([amas('tb',[((0,0,.46),(.55,.30,.03),0)]+[((x,y,.23),(.035,.035,.23),0) for x in(-.48,.48) for y in(-.24,.24)],X.boisc2,.01)],p,a)
def etagere_vases(p,a=0,n=4): return ici([o for i in range(n) for o in vase(((i-(n-1)/2)*.36,U(-.05,.05),0),(.52,.38,.46,.34)[i%4],i%2==0)],p,a)
def pergola(x0,x1,y0,y1,z,h): 
    """treille de bois et ses feuillages"""
    O=[tube('pgp',[(x,y,z),(x,y,z+h)],.045,X.poutre,res=2) for x in(x0,x1) for y in(y0,y1)]+[tube('pgt',[(x0-.12,y,z+h),(x1+.12,y,z+h)],.040,X.poutre,res=2) for y in(y0,y1)]; n=6
    return O+[tube('pgl',[(x0+(x1-x0)*i/n,y0-.12,z+h+.06),(x0+(x1-x0)*i/n,y1+.12,z+h+.06)],.026,X.boisc2,res=2) for i in range(n+1)]+[houppe([(U(x0,x1),U(y0,y1),z+h+.10) for _ in range(9)],[U(.16,.26) for _ in range(9)],X.vert,.050,1300,.5,.7)]
def verdures(l,p,a=0,fl=None): return jardiniere(l,p,a,fl)
def cascade_plantes(l,h,p,a=0): return lierre(l,h,(0,0,0),0) and ici(lierre(l,h),p,a)
VENT_S=-TOUR+.10
P2=(12.2,10.6,5.2,6.7); P3=(17.0,14.6,7.2,9.3)
# ======== 2×2
def maison():
    """maison de terre crue à deux étages, escalier dehors, terrasse sous sa voile"""
    graine(301); O=sol2s(1); x0,x1,y0,y1,h=-1.85,1.35,-.25,2.35,1.65
    O+=terre(x0,x1,y0,y1,0,h,.07,.26)+frise(x0+.04,x1-.04,y0+.04,y1-.04,h-.44,.15)+vigas(x0+.15,x1-.15,y0,h-.60,8)+portail(-.95,.04,.66,1.02,y0+.01)+baie(.30,.72,.34,.52,y0+.02)+flanc(baie(-.75,.80,.30,.48,0),x1-.03,1.05)
    # la chambre haute, la terrasse, sa toile et ses coussins
    O+=terre(x0+.12,-.30,.95,y1-.05,h,1.15,.05,.22)+frise(x0+.15,-.33,.98,y1-.08,h+.86,.12)+baie(-1.15,h+.45,.30,.42,.97)+flanc(baie(0,h+.42,.28,.40,0),-.31,1.62)
    O+=dais(-.12,1.12,.02,2.02,h+.02,1.22,.16,.10)+natte(.05,.95,.50,1.55,h+.02)+coussins([(.25,1.45,h+.04),(.62,1.48,h+.04),(.22,.70,h+.04)])+vase((-.02,2.12,h+.02),.36)+vase((-1.45,.20,h+.02),.40)+pot((-1.05,.12,h+.02),.28,'blanc')+pot((-.62,.10,h+.02),.26,'rose')
    O+=pointe((x0+.17,y0+.17,h+.22),.20)+pointe((x1-.17,y0+.17,h+.22),.20)+pointe((x0+.27,y1-.20,h+1.35),.18)
    # l'escalier contre le flanc
    O+=degres(.60,8,h,.27,(x1+.33,2.10,0))+flanc(ici(fanion(.36,1.05),(.0,-.05,1.45)),x1-.02,.05)
    # devant : store, jarres, banc, métier du potier
    O+=store(1.30,.80,.98,1.24,(.62,y0+.02,0))+etagere_vases((.62,y0-.32,0),0,3)+ici(fanion(.34,1.00),(-1.55,y0-.03,1.42))+[boite('banc',-.42,-.05,y0-.32,y0-.02,0,.26,X.crepi2,.04)]
    O+=muret((-2.75,-2.35),(-1.62,-2.35),.34)+muret((-2.75,-2.35),(-2.75,-.6),.34)+pilier((-1.45,-2.35,0),.62,.28)+pilier((-.35,-2.35,0),.62,.28)+muret((-.18,-2.35),(.70,-2.35),.34)+table_or((-2.05,-1.35,0),.5)+vase((-2.12,-1.32,.49),.26)+vase((-1.82,-1.18,.49),.20,False)+jarre((-2.45,-1.85,0),.46)
    O+=dallage(lambda x,y:.92 if abs(x+.90+.12*sin(y*3))<.42 and y<y0-.3 else (.55 if 0<x<1.6 and -1.5<y<y0 else 0),-2.0,1.8,-3.35,-.2,.34,X.pave)
    O+=dattiers([(-2.55,1.05,2.5),(-1.75,3.0,3.0),(2.55,1.55,2.2)])+buissons([(-2.45,-.10,.40,'blanc'),(1.15,-1.95,.40,'rose'),(2.45,-.45,.34,None),(-.70,-2.80,.28,None),(2.75,.50,.36,'blanc')])+alfas([(1.85,-1.25,.42),(-2.95,.35,.40),(2.35,2.60,.40),(-1.95,-2.75,.34)])
    return O+rochers([(-3.05,-1.45,.24),(2.75,-1.25,.24),(-2.85,2.25,.30),(.35,-2.95,.18),(3.0,1.55,.26)],1)+touffes(3.6,46,1,lambda x,y:-1.5<x<-.3 and y<-2)
def silo(p,r,h,m=20):
    """un grenier en pain de sucre, chaulé de terre, ses bandes peintes, sa porte et son épi d'or"""
    f=lambda t:r*(1-.10*t-.62*t**2.6); O=[rond('silo',(0,0,0),[(f(t),h*t) for t in [i/m for i in range(m+1)]]+[(.001,h*1.03)],X.crepi,36),rond('sil0',(0,0,0),[(r*1.08,0),(r*1.06,.16),(r*1.0,.22)],X.crepi2,36)]
    for t,e,c in((.40,.050,X.drap),(.455,.018,X.dore),(.48,.030,X.turq),(.80,.040,X.drap),(.845,.016,X.dore)): O.append(rond('sb',(0,0,0),[(f(t)+.006,h*t),(f(t+e/h*1.6)+.008,h*t+e*1.6)],c,36))
    return ici(O+pointe((0,0,h*1.0),.20),p)
def moulin():
    """trois greniers coniques, et la meule que fait tourner un dromadaire"""
    graine(302); O=sol2s(2); O+=[talus('ter',-2.55,.75,.25,2.75,0,.46,.05,X.mur,.03),boite('tec',-2.56,.76,.24,2.76,.42,.52,X.creme,.025)]; H=.50
    for x,y,r,h in((-1.75,1.05,.78,2.25),(-.55,1.95,.86,2.85),(.02,.98,.66,1.85)): O+=silo((x,y,H),r,h)+ici([boite('po',-.17,.17,-r-.02,-r+.12,.10,.60,X.noir,0),boite('poc',-.23,.23,-r-.05,-r+.05,.60,.70,X.creme,.015),amas('pv',[((k*.085,-r-.03,.34),(.038,.014,.25),0) for k in(-1.5,-.5,.5,1.5)],X.planche,.004)],(x,y,H),-.05)
    O+=degres(.70,3,H,.24,(-.85,.25,0))+[tube('ech',[(-1.42+k*.26,.10,H*.0+.02),(-1.42+k*.26,.62,2.0)],.024,X.boisc2,res=2) for k in(0,1)]+[tube('eb',[(-1.42,.10+.052*i,.02+.198*i),(-1.16,.10+.052*i,.02+.198*i)],.018,X.boisc2,res=1) for i in range(1,10)]
    # la halle aux grains sous sa voile
    O+=dais(.95,2.65,.55,2.35,0,1.45,.20,.12)+[o for x,y,z,s in((1.25,1.95,0,.40),(1.65,2.02,0,.38),(2.05,1.95,0,.40),(1.45,1.92,.30,.34),(1.85,1.95,.30,.34),(1.30,1.45,0,.36)) for o in sac((x,y,z),s)]+jarre((2.35,1.45,0),.62,X.terre2)+vase((2.32,.98,0),.50)+[rond('cg',(1.72,1.10,0),[(.24,0),(.30,.18),(.28,.20),(.20,.17),(.001,.24)],X.ble,18)]+ici(fanion(.36,1.0),(-2.20,.22,1.55-.9+.85))
    # la meule : cuve, meule debout, bras et dromadaire
    mx,my=.55,-1.35; O+=[rond('cuv',(mx,my,0),[(.66,0),(.66,.30),(.60,.36),(.50,.36),(.48,.28),(.001,.28)],X.claveau,32),rond('grn',(mx,my,.27),[(.46,0),(.44,.035),(.001,.04)],X.ble,24),tube('axe',[(mx,my,.28),(mx,my,1.12)],.055,X.poutre,res=3)]+roue_pierre((mx+.27*cos(.55),my+.27*sin(.55),.60),.30,.55)
    O+=[tube('bras',[(mx-.35*cos(.55),my-.35*sin(.55),.90),(mx,my,.88),(mx+1.55*cos(.55),my+1.55*sin(.55),.80)],.040,X.boisc2,res=3)]+dromadaire((mx+1.45*cos(.55)+.05,my+1.45*sin(.55)-.05,0),-.35,1.05)
    O+=etagere_vases((-2.05,-.35,0),.1,3)+charrette((-1.65,-1.85,0),.35,'sacs')+pilier((-2.75,-1.05,0),.62,.28)+etendard((-2.55,-2.35,0),.1,1.45,.40)
    O+=dallage(lambda x,y:.85 if abs(x+.75+.12*sin(y*3))<.42 and y<.0 else (.75 if 1.10<math.hypot(x-mx,y-my)<1.75 and U(0,1)<.7 else 0),-2.0,2.6,-3.35,.4,.34,X.pave)
    O+=dattiers([(-2.75,1.95,2.3),(1.05,3.05,3.1)])+buissons([(-2.95,.35,.40,'blanc'),(2.95,1.30,.36,'rose'),(-.55,-2.75,.34,None),(2.75,-.35,.34,None)])+alfas([(-3.05,-.55,.38),(1.75,-2.75,.40),(2.55,2.85,.42)])+[ble((U(-.25,.75),U(-2.75,-2.4),0),.42) for _ in range(9)]
    return O+rochers([(-2.95,-1.75,.24),(3.0,-1.55,.24),(-1.75,3.0,.26),(.45,-3.05,.16)],2)+touffes(3.6,46,2,lambda x,y:-1.4<x<-.1 and y<-2)
def roue_pierre(p,r,a): O=penche([rond('mdb',(0,0,-.08),[(.05,0),(r,0),(r+.012,.02),(r+.012,.14),(r,.16),(.05,.16)],X.claveau,28)],(0,0,0),'Y',G); return ici(O,p,a)
def camp_bucherons():
    """un hangar de roseaux, les troncs de palmier, le chevalet de scieur"""
    graine(303); O=sol2s(3); h=1.42; x0,x1,y0,y1=-1.70,1.15,.55,2.45
    O+=[talus('mf',x0,x1,y1-.24,y1,0,h+.42,.03,X.crepi,.05),talus('mg',x0,x0+.26,y0+.15,y1,0,h+.10,.03,X.crepi,.05),boite('sol',x0,x1,y0,y1,0,.07,X.crepi2,.02)]+[tube('pt',[(x,y0+.05,0),(x,y0+.05,h)],.065,X.stipe,res=3) for x in(x0+.12,-.28,x1-.10)]+[tube('sab',[(x0-.15,y0+.05,h+.02),(x1+.15,y0+.05,h+.02)],.065,X.stipe,res=3)]+toit_roseaux(x0-.12,x1+.12,y0-.18,y1+.05,h+.02,h+.56)
    O+=pile_planches((-.95,1.75,.07),0,1.15)+[o for i in range(4) for o in rondin((-.05+.10*i,1.95-.0*i,.10+.0*i),(.95,1.95,.18+.12*i),.075)]+ici(hache((0,0,0),0,.12),(.40,y0-.05,0))+ici(hache((0,0,0),0,-.12),(.72,y0-.02,0))
    O+=dais(-3.0+.15,-1.95,.35,1.75,0,1.25,.14,.08)+pile_rondins((-2.40,1.05,0),G,1.5,3,.15)
    # le chantier : piles de troncs, billot, chevalet, copeaux
    O+=pile_rondins((1.95,-.35,0),G+.12,2.05,4,.175)+pile_rondins((-1.55,-1.85,0),.15,1.55,3,.155)+chevalet((-.25,-.62,0),.35)+rondin((-.92,-.88,.62),(.42,-.38,.66),.13)+[o for x,y,a in((.35,-1.55,.4),(.68,-1.75,1.9),(.15,-1.95,2.5),(.58,-1.35,2.9)) for o in buche((x,y),a)]
    O+=[cyl('bil',(-1.35,-.55,0),.27,.25,.40,X.stipe,16),cyl('bi2',(-1.35,-.55,.39),.24,.24,.02,X.boisc2,16)]+ici(hache((0,0,0),0,2.35),(-1.30,-.55,1.02))+brouette_((1.25,-2.45,0),.4)+vase((1.42,.35,0),.50)+jarre((1.72,.62,0),.38)
    O+=[brins(22,.45,.030,2.2,X.ble,.018,.2,(U(-1.0,.9),U(-1.7,-.4),.01)) for _ in range(6)]+etendard((-2.65,-1.25,0),.1,1.5,.42)+pilier((-2.85,-2.05,0),.60,.28)+pilier((.35,-2.85,0),.60,.28)
    O+=dallage(lambda x,y:.60 if abs(x+.45+.12*sin(y*3))<.5 and y<-1.9 else (.35 if abs(x)<1.3 and -1.8<y<.4 else 0),-2.0,2.0,-3.35,.4,.36,X.pave)
    O+=dattiers([(-1.55,2.95,2.7),(.25,3.10,3.2),(2.05,2.15,2.5),(2.75,1.05,1.9)])+buissons([(-3.0,-.35,.38,None),(2.55,-1.85,.38,'blanc'),(1.75,1.45,.34,None),(-.85,-2.75,.30,'rose')])+alfas([(2.85,.05,.36),(-3.0,2.25,.40),(-2.25,-2.65,.36)])
    return O+rochers([(3.0,-1.05,.24),(-3.1,.25,.22),(2.35,2.85,.28),(-.25,-3.0,.16)],3)+touffes(3.6,46,3)
def camp_mineurs():
    """la carrière : le front de taille, les blocs équarris, la chèvre de levage, les filons d'or"""
    graine(304); O=sol2s(4); R=[]
    for i,(x,y,l,p_,h) in enumerate(((1.35,2.05,1.55,1.05,1.95),(2.35,1.35,.85,1.05,1.35),(.45,2.35,1.05,.80,2.45),(-.35,2.30,.70,.75,1.55),(1.25,1.15,1.05,.62,1.05),(2.45,2.30,.70,.65,.85),(.35,1.45,.72,.55,.72),(1.95,.55,.80,.45,.52))): R.append(((x,y,h/2),(l/2,p_/2,h/2),U(-.06,.06)))
    O+=[amas('front',R,X.nue,.05)]+[roc((x,y,z),(a,b,c),2300+i,X.nue) for i,(x,y,z,a,b,c) in enumerate(((2.95,1.75,.3,.45,.6,.75),(2.75,.65,.15,.45,.42,.5),(-.85,2.55,.3,.5,.5,.8),(1.55,2.75,.6,.95,.5,1.1),(.65,2.55,2.35,.45,.30,.28),(1.15,2.15,1.95,.35,.3,.22)))]
    for i,(x,y,z,r_) in enumerate(((.95,1.52,1.15,.17),(1.75,1.50,1.45,.20),(2.05,.78,.75,.17),(.28,1.93,1.75,.19),(2.80,1.02,.85,.17),(1.45,.82,.55,.17),(.62,1.15,.45,.15),(2.42,.32,.30,.16),(-.32,1.92,.85,.17))): O.append(roc((x,y,z),(r_*1.3,r_,r_),2360+i,X.filon))
    # l'échafaudage et sa voile, la loge des carriers
    O+=[tube('ec',[(x,y,0),(x,y,1.62)],.040,X.poutre,res=2) for x in(.05,1.75) for y in(.55,.95)]+[tube('ec2',[(-.10,y,z),(1.90,y,z)],.032,X.boisc2,res=2) for y in(.55,.95) for z in(1.02,)]+[amas('pch',[((.90,.60+.10*k,1.07),(1.0,.045,.02),0) for k in range(4)],X.planche,.006)]+[tube('ecx',[(.05,.55,.05),(.95,.55,1.0)],.024,X.boisc2,res=2),tube('ecx',[(1.75,.55,.05),(.95,.55,1.0)],.024,X.boisc2,res=2)]
    O+=terre(-2.75,-1.05,.55,2.25,0,1.28,.06,.22)+frise(-2.72,-1.08,.58,2.22,.92,.13)+portail(-1.95,.03,.56,.72,.57)+dais(-2.62,-1.18,.68,2.10,1.28,.92,.14,.06)+vase((-1.42,.92,1.30),.34)
    from chantier import chevre,brouette
    O+=chevre((-.30,-.35,0),2.05,.4)+[boite('blo',-.60,-.02,-.62,-.12,.75,1.12,X.claveau,.025)]
    O+=[amas('blocs',[((x,y,z),(.27,.20,.17),a) for x,y,z,a in((1.55,-.85,.17,.1),(2.10,-.80,.17,-.05),(1.80,-.42,.17,.08),(1.82,-.75,.51,.15),(2.42,-.42,.17,.3),(1.20,-1.55,.17,.5))],X.claveau,.025)]
    # le traîneau à blocs, l'or trié, les outils
    O+=ici([tube('tr',[(-.75,k*.26,.10),(.55,k*.26,.07),(.85,k*.26,.20)],.05,X.poutre,res=3) for k in(-1,1)]+[boite('tt',-.6+i*.38,-.48+i*.38,-.34,.34,.13,.18,X.boisc2,.01) for i in range(4)]+[boite('tb',-.50,.35,-.24,.24,.18,.55,X.claveau,.025)]+[corde((-.1,0,.38),.30)],(-.35,-1.95,0),.25)
    O+=tas_or((2.35,-1.75,0),.46,1)+caisse((-1.65,-1.35,0),.44,.2)+[*spheres([(-1.65+U(-.14,.14),-1.35+U(-.14,.14),.36+U(0,.05)) for _ in range(14)],.062,X.pepite)]+caisse((-2.10,-1.55,0),.40,-.2)+[*spheres([(-2.10+U(-.13,.13),-1.55+U(-.13,.13),.33+U(0,.05)) for _ in range(12)],.062,X.pepite)]
    O+=pioche((-1.10,.42,0),.2,.12)+pioche((-2.55,.42,0),.1,-.18)+pioche((.95,.35,0),.1,.25)+brouette((1.05,-2.45,0),2.7)+vase((-2.85,.10,0),.48)+coupe_feu((-1.02,-.35,0),.85)+etendard((-2.75,-.75,0),.1,1.4,.40)
    O+=[roc((U(-.4,1.4),U(-.4,.3),.03),(U(.05,.12),U(.05,.10),U(.04,.09)),2400+i,X.nue) for i in range(16)]+dallage(lambda x,y:.85 if abs(x+1.95+.1*sin(y*3))<.40 and y<.4 else 0,-2.7,-1.2,-3.2,.4,.34,X.pave)
    O+=dattiers([(-2.95,1.60,2.5),(-1.45,2.95,2.9)])+buissons([(-3.05,-1.05,.34,'blanc'),(2.95,-.25,.34,None),(.15,-2.95,.30,None)])+alfas([(-.65,-2.75,.36),(3.0,-1.25,.36),(1.85,-2.75,.34)])
    return O+rochers([(3.0,.25,.24),(-3.1,.6,.22),(2.25,-2.55,.22),(-2.65,-2.4,.20)],4)+touffes(3.6,44,4)
def chadouf(p,a=0):
    """la perche à puiser l'eau du canal"""
    return ici([tube('cp',[(k*.16,0,0),(k*.10,0,1.25)],.045,X.stipe,res=2) for k in(-1,1)]+[tube('ca',[(-.18,0,1.22),(.18,0,1.22)],.035,X.poutre,res=2),tube('cb',[(0,.75,.62),(0,0,1.27),(0,-1.05,2.05)],.034,X.boisc2,res=3),tube('cc',[(0,-1.05,2.05),(0,-1.06,.62)],.010,X.corde,res=1),rond('cs',(0,-1.06,.36),[(.10,0),(.14,.22),(.12,.23),(.09,.05)],X.cuir,14)]+[roc((0,.78,.52),(.17,.15,.17),2450,X.nue)],p,a)
def ferme(etape=3):
    """le champ irrigué : canal, chadouf, orge dorée et fèves, la maisonnette sous sa voile ; etape 0 à 2 : le champ qui pousse"""
    graine(305); s=2.62; O=sol2s(5)+[boite('lab',-s,s,-s,s,-.02,.05,X.labour,0)]; n=13; vs=[];fs=[]; cx=.28   # le canal, le long de Y
    for i in range(n):
        y=-s+.20+i*(2*s-.40)/(n-1); m=40; k=len(vs)
        for j in range(m+1): x=-s+.08+(2*s-.16)*j/m; b=U(-.018,.018); g=.35 if abs(x-cx)<.30 else 1; vs+=[(x,y-.17,.03),(x,y-.05+b,.03+(.12+U(-.02,.02))*g),(x,y+.05+b,.03+(.12+U(-.02,.02))*g),(x,y+.17,.03)]
        fs+=[(k+4*j+q,k+4*j+4+q,k+4*j+5+q,k+4*j+1+q) for j in range(m) for q in range(3)]
    O.append(objet('sillon',vs,fs,X.labour)); Y=[-s+.20+i*(2*s-.40)/(n-1) for i in range(n)]; libre=lambda x,y:not(y>1.0 and x<-.35) and abs(x-cx)>.30
    if etape: 
        O+=[amas('rive',[((cx+k*.24,-s+.18+i*.36,.09),(.06,.165,.08),U(-.04,.04)) for k in(-1,1) for i in range(15)],X.creme,.02),boite('can',cx-.18,cx+.18,-s,s+.1,.05,.06,X.mosaique,0),boite('eau',cx-.18,cx+.18,-s,s+.1,.115,.117,X.onde,0)]
        for y in(-1.45,.10): O+=[amas('rig',[((cx+1.35,y+k*.11,.10),(1.05,.035,.045),0) for k in(-1,1)],X.creme,.012),boite('rie',cx+.28,cx+2.35,y-.08,y+.08,.098,.10,X.onde,0)]
    else: O+=piquets_s([(-s*.98,-s*.98),(s*.98,-s*.98),(s*.98,s*.98),(-s*.98,s*.98)])+ici(charrette((0,0,0),0,None),(1.4,-.6,.10),.35)
    for i,y in enumerate(Y):
        for x in np.arange(-s+.20,s-.10,.185 if etape>=2 else .24):
            x=float(x)+U(-.03,.03)
            if not etape or not libre(x,y): continue
            if x<cx: O.append(ble((x,y,.12),{1:.16,2:.40,3:.62}[etape]*U(.9,1.1),X.pousse if etape<3 else X.ble))
            elif min(abs(y+1.45),abs(y-.10))<.20: continue
            elif y>.20: O.append(ble((x,y,.12),{1:.14,2:.34,3:.52}[etape]*U(.9,1.1),X.pousse if etape<3 else X.ble))
            elif int(round((x+s)/.185))%2==0: O+=[brins(10,.06,{1:.10,2:.22,3:.30}[etape],1.2,X.pousse,.060 if etape>1 else .04,.8,(x,y,.12))]+(spheres([(x+U(-.05,.05),y-.08,.20)],.050,FL['rouge']) if etape==3 and i%2 else [])
    q=s+.14; O+=muret((-q,-q),(cx-.55,-q),.24)+muret((cx+.55,-q),(q,-q),.24)+muret((-q,-q),(-q,.7),.24)
    for x in(cx-.55,cx+.55): O+=pilier((x,-q,0),.50,.26)
    if etape:   # la maisonnette, sa toile, l'escalier ; le chadouf au bout du canal
        O+=terre(-2.60,-.85,1.15,2.65,0,1.22,.06,.22)+frise(-2.56,-.89,1.19,2.61,.86,.13)+portail(-1.95,.03,.50,.68,1.17)+flanc(baie(0,.45,.28,.40,0),-.90,1.95)+dais(-2.45,-1.02,1.30,2.50,1.22,.98,.15,.06)+vase((-1.25,1.45,1.24),.30)+natte(-2.2,-1.5,1.55,2.2,1.24)
        O+=degres(.46,6,1.22,.22,(-.58,2.60,0))+store(.80,.62,.86,1.06,(-1.25,1.17,0))+vase((-1.42,.92,.05),.38)+vase((-1.08,.88,.05),.32,False)
        O+=[boite('bs0',cx-.45,cx+.95,s+.02,s+.75,0,.24,X.creme,.03),boite('bs1',cx-.33,cx+.83,s+.14,s+.63,.20,.245,X.onde,0)]+chadouf((cx+1.35,s+.15,0),G*.95)+papyrus((cx+.72,s+.52,.2),.72)+papyrus((cx-.25,s+.55,.2),.60)
        if etape==3: O+=[*meule((2.95,1.15,0),.42,.68),*meule((3.0,.30,0),.34,.52)]+dromadaire((1.75,1.75,.10),pi*.92,.92,True)+[brins(20,.12,.60,.25,X.ble,.020,.3,(-2.95+.16*i,-3.0,0)) for i in range(3)]+etagere_vases((1.55,-3.05,0),.1,3)+[rond('cor',(1.05,-3.05,0),[(.18,0),(.24,.20),(.22,.21),(.001,.26)],X.roseau,16)]
    return O+dattiers([(-2.95,2.25,2.3),(-.2,3.25,2.8)] if etape else [(-2.95,2.75,2.2)])+buissons([(-3.05,-.5,.32,None),(3.05,-2.35,.32,'blanc')])+alfas([(3.05,-1.05,.34),(-3.05,-2.95,.34)])+rochers([(3.05,2.25,.22),(-3.15,.95,.20),(.95,-3.2,.14)],5)+touffes(3.6,40,5,lambda x,y:abs(x-cx)<.5 and y<0)
def piquets_s(P): from chantier import piquets; return piquets(P)
def tour_guet(cour=True):
    """la haute tour en talus, son balcon de voiles, son feu et son grand drapeau"""
    graine(306); O=sol2s(6) if cour else []; y0,y1,w=-.55,2.15,1.35; h=4.35; k=.30; yc=(y0+y1)/2; p=math.atan(k/h)
    O+=([boite('emb',-1.85,1.85,y0-.42,y1+.40,0,.34,X.mur2,.04),boite('emc',-1.90,1.90,y0-.47,y1+.45,.31,.42,X.creme,.025)] if cour else [])+[talus('fut',-w,w,y0,y1,.40,h,k,X.mur,.03)]+[tube('tor',[(x,y,.42),(x-k*np.sign(x),y+k*(1 if y<yc else -1),h)],.060,X.creme,res=3) for x in(-w,w) for y in(y0,y1)]
    f=lambda z:k*(z-.40)/(h-.40)
    for z,e in((1.55,.17),(3.45,.17)): O+=frise(-w+f(z),w-f(z),y0+f(z),y1-f(z),z,e)
    O+=portail(0,.42,.62,.86,y0+.05)+degres(.95,3,.42,.20,(0,y0-.45,0))+baie(-.62,2.35,.22,.52,y0+f(2.5)-.01,False)+baie(.62,2.35,.22,.52,y0+f(2.5)-.01,False)
    O+=penche(fanion(.60,1.75),(0,y0+f(3.3)-.02,3.36),'X',-p)+flanc(baie(-.55,2.35,.22,.52,0,False)+baie(.55,2.35,.22,.52,0,False)+penche(fanion(.60,1.75),(0,-.03,3.36),'X',-p)+glyphes(1.7,.85,(0,.02,.62),0,p,.20),w-f(2.8),yc)
    # le balcon et ses voiles, la plate-forme crénelée
    q=k; O+=corniche(-w+q,w-q,y0+q,y1-q,h,.30,.30)+[boite('plf',-w-.02,w+.02,y0-.02,y1+.02,h+.38,h+.50,X.creme,.03)]; z=h+.50; cs=[(x,y) for x in(-w+.15,w-.15) for y in(y0+.15,y1-.15)]
    for x,y in cs: O+=colonne_p((x,y,z),1.15,.11)
    O+=[talus('chb',-w+.48,w-.48,y0+.48,y1-.48,z,z+1.15,.02,X.crepi,.03),boite('dal',-w-.05,w+.05,y0-.05,y1+.05,z+1.15,z+1.30,X.creme,.03),boite('dn',-.22,.22,y0+.455,y0+.50,z,z+.78,X.noir,0)]+frise(-w-.02,w+.02,y0-.02,y1+.02,z+1.16,.12)
    for s in(-1,1): O+=ici(voile((-.58,-.50,.72),(.58,-.50,.72),(.58,.0,1.10),(-.58,0,1.10),.07,8,5),(s*.62,y0+.02,z))
    O+=flanc([o for s in(-1,1) for o in ici(voile((-.58,-.50,.72),(.58,-.50,.72),(.58,.0,1.10),(-.58,0,1.10),.07,8,5),(s*.62,0,0))],w-.02,yc,z)
    zt=z+1.30; e=.10; O+=[o for a,b in(((-w+e,y0+e),(w-e,y0+e)),((w-e,y0+e),(w-e,y1-e)),((-w+e,y1-e),(w-e,y1-e)),((-w+e,y0+e),(-w+e,y1-e))) for o in merlons(a,b,zt,X.creme,.36,.42,.18)]+[boite('tfs',-w-.03,w+.03,y0-.03,y1+.03,zt-.012,zt+.006,X.crepi2,0)]
    for x in(-w+.10,w-.10):
        for y in(y0+.10,y1-.10): O+=[boite('pic',x-.16,x+.16,y-.16,y+.16,zt,zt+.42,X.creme,.02)]+pointe((x,y,zt+.42),.24)
    O+=coupe_feu((.0,yc,zt),.95)+drapeau((-.55,yc+.62,zt),2.05,1.35,.56,VENT_S)
    if not cour: return O   # prise dans un rempart (remparts.py)
    # au pied : veilleurs de granit, vases, palmes
    for s in(-1,1): O+=veilleur((s*1.05,y0-.80,0),0,1.05,'anubis','granit')
    O+=store(1.25,.72,1.0,1.28,(1.88,.95,0),G)+ratelier(1.05,(2.35,.95,0),G,5)+vase((2.10,-.35,0),.52)+vase((2.42,-.15,0),.38,False)+etendard((-1.95,-1.95,0),.1,1.45,.42)+coupe_feu((1.95,-1.75,0),.85)
    O+=dallage(lambda x,y:.95 if abs(x+.10*sin(y*3))<.72 and y<y0-.9 else (.6 if -1.9<x<2.2 and -2.0<y<y0-.4 else 0),-2.0,2.4,-3.35,-.9,.36,X.pave)
    O+=dattiers([(-2.45,1.35,2.5),(-2.15,2.75,3.1),(2.55,2.05,2.4),(-2.75,.15,1.7)])+buissons([(-2.65,-.75,.42,'blanc'),(2.75,-.85,.38,'rose'),(-1.45,-2.65,.34,None),(1.15,-2.65,.32,'blanc')])+alfas([(-2.95,-1.55,.40),(2.95,.55,.36),(1.55,2.95,.42)])
    return O+rochers([(-2.55,-2.15,.24),(2.75,-1.75,.22),(3.0,1.55,.26),(-3.05,.85,.24)],6)+touffes(3.6,46,6,lambda x,y:abs(x)<.8 and y<-2)
# ======== 3×3
def mur_enceinte(a,b,h,e=.26,mer=True,fr=True):
    """un pan de mur en terre crue, frise peinte et créneaux (extérieur à droite de la marche a→b)"""
    a,b=V((*a,0)),V((*b,0)); d=b-a; l=d.length; O=[talus('mur',-l/2,l/2,-e,e,0,h,.07,X.crepi,.03),boite('mus',-l/2,l/2,-e-.06,e+.06,0,.30,X.mur2,.03),boite('muc',-l/2,l/2,-e+.02,e-.02,h-.03,h+.05,X.creme,.02)]
    if fr: O+=ici([ceinture('muf',-l/2,l/2,-.01,.01,[(e-.075,h-.36),(e-.080,h-.18)],[X.drap,X.drap,X.creme,X.turq,X.creme,X.dore],.085)])
    if mer: O+=merlons((-l/2+.05,-e+.12),(l/2-.05,-e+.12),h+.04,X.creme,.34,.36,.17)
    return ici(O,tuple((a+b)/2),math.atan2(d.y,d.x))
def tour_angle(x,y,l,h,ban=0):
    """une tour carrée en talus, corniche et quatre pointes d'or"""
    k=.12; O=[talus('ta',-l/2,l/2,-l/2,l/2,0,h,k,X.mur,.03),talus('tas',-l/2-.07,l/2+.07,-l/2-.07,l/2+.07,0,.34,.02,X.mur2,.03)]+corniche(-l/2+k,l/2-k,-l/2+k,l/2-k,h,.26,.15); z=h+.36; q=l/2-k+.06
    O+=[o for a in(-1,1) for b in(-1,1) for o in pointe((a*q*.82,b*q*.82,z),.20)]+(pointe((0,0,z),.40) if ban!=2 else coupe_feu((0,0,z-.05),.72)); p=math.atan(k/h)
    O+=penche(fanion(l*.42,h*.52),(0,-l/2+k*.85+.0,h*.86),'X',-p)+flanc(penche(fanion(l*.42,h*.52),(0,k*.85,h*.86),'X',-p),l/2)
    return ici(O,(x,y,0))
def caserne():
    """l'enceinte : porte à pylônes gardée par Anubis, cour d'exercice, galerie ombragée"""
    graine(311); O=sol3s(1); X0,X1,Y0,Y1=-4.05,4.05,-2.75,4.05; h=1.45
    O+=mur_enceinte((X0,Y1),(X0,Y0),h)+mur_enceinte((X1,Y0),(X1,Y1),h)+mur_enceinte((X1,Y1),(X0,Y1),h+.9)+mur_enceinte((X0,Y0),(-1.7,Y0),h)+mur_enceinte((1.7,Y0),(X1,Y0),h)
    for x,y,b in((X0,Y0,1),(X1,Y0,1),(X1,Y1,1),(X0,Y1,2)): O+=tour_angle(x,y,1.25,h+(1.05 if y<0 else 1.75),b)
    for s in(-1,1): O+=pylone(*sorted((s*.62,s*1.80)),Y0-.55,Y0+.55,2.75,.17)+[o for u in(-.36,.36) for o in pointe((s*1.21+u,Y0-.0,3.14),.17)]
    O+=portail(0,.05,1.0,1.45,Y0-.18)+[boite('pas',-.66,.66,Y0-.12,Y0+.42,1.45,2.05,X.crepi,.03)]+soleil((0,Y0-.20,2.18),.36)+[boite('pas2',-.60,.60,Y0-.10,Y0+.40,2.03,2.42,X.crepi,.03)]
    # la galerie du fond : colonnes papyrus et longue voile
    O+=[boite('cour',X0,X1,Y0,Y1,0,.045,X.sable,0),boite('gal',-3.3,3.3,2.55,3.85,0,.14,X.pave2,.02),boite('pal',-3.3,3.3,2.50,2.72,1.60,1.76,X.creme,.02)]+[o for i in range(6) for o in colonne_p((-3.1+i*1.24,2.62,.14),1.46,.12)]+voile((-3.35,2.30,1.66),(3.35,2.30,1.66),(3.35,3.75,2.20),(-3.35,3.75,2.20),.10,26,8)
    O+=ratelier(1.3,(-2.4,3.35,.14),0,6)+ratelier(1.3,(1.4,3.35,.14),0,6)+ratelier_epees((-.5,3.35,.14),0)
    # l'exercice : mannequins, cible, la natte des lutteurs (pas de soldats : à l'échelle du bâtiment, ils auraient l'air de jouets devant les vrais)
    for x,y,a in((-1.55,.95,.2),(-.55,1.25,-.1),(.45,.95,.15),(1.45,1.25,-.2)): O+=mannequin((x,y,.05),a)
    O+=natte(-3.2,-2.1,-1.2,-.3,.05)+cible((-3.35,1.35,.05),.42,.5)+cible((3.2,1.75,.05),.42,-.5)+ratelier(1.2,(3.62,-.35,.05),-G,5)+ratelier_epees((3.62,-1.55,.05),-G)+table_or((2.45,-1.75,.05),.1)+vase((2.65,-1.72,.53),.24)+carquois((2.15,-1.70,.53),5)+vase((-3.45,2.15,.05),.50)+tonneau((3.45,.65,.05),.20,.52)
    # devant la porte
    for s in(-1,1): O+=veilleur((s*1.25,Y0-1.05,0),0,1.45,'anubis','granit')+coupe_feu((s*2.15,Y0-.95,0),1.0)+etendard((s*2.95,Y0-1.05,0),0,1.6,.46)
    O+=flanc(store(1.7,.80,1.02,1.38,(.2,0,0))+ratelier(1.5,(.2,-.30,0),0,6),X1+.22,.75)+flanc(ici(fanion(.44,.92),(-1.15,-.06,1.30))+ici(fanion(.44,.92),(2.15,-.06,1.30)),X1+.20,.35)
    O+=dallage(lambda x,y:.95 if abs(x+.12*sin(y*3))<.85 and y<Y0-.2 else (.7 if abs(x)<2.5 and Y0-1.6<y<Y0-.4 else (.35 if abs(x)<.8 and y<.5 else 0)),-2.6,2.6,-5.2,.5,.42,X.pave)
    O+=dattiers([(-4.95,1.25,2.8),(-4.7,3.0,3.3),(4.95,2.35,2.6),(-3.1,4.95,3.4),(2.35,4.95,3.4),(5.15,-.35,1.9)])+buissons([(-4.85,-1.05,.46,'blanc'),(-3.75,-3.75,.42,'rose'),(3.65,-3.65,.44,'blanc'),(5.05,-.75,.36,None),(-2.05,-4.65,.34,None),(1.95,-4.55,.36,'blanc')])+alfas([(-4.95,-2.35,.46),(5.1,.85,.42),(-1.35,-4.85,.36),(2.95,-4.35,.42),(4.75,-3.05,.40)])
    return O+rochers([(-5.1,.25,.32),(5.25,1.55,.26),(-4.35,-3.35,.28),(4.35,-3.45,.24),(.95,-4.95,.18)],11)+touffes(5.3,70,11,lambda x,y:abs(x)<1 and y<-3)
def archerie():
    """le grand préau de voile, ses cibles, les arcs aux râteliers"""
    graine(312); O=sol3s(2); x0,x1,y0,y1=-3.35,2.75,1.75,3.45; H=.34; h=2.15
    O+=[boite('soc',x0-.35,x1+.35,y0-.65,y1+.30,0,H,X.mur,.03),boite('soc2',x0-.42,x1+.42,y0-.72,y1+.36,H-.10,H+.012,X.pave2,.025),talus('fond',x0,x1,y1-.24,y1+.20,H,H+h+.15,.05,X.crepi,.03)]+frise(x0+.05,x1-.05,y1-.20,y1+.16,H+h-.30,.18)
    for x in(x0,x1): O+=[talus('mg',x-.18,x+.18,y0+.75,y1,H,H+h-.15,.04,X.crepi,.03)]+tour_angle_b(x,y1-.05,.86,H+h+.55)
    for x in(x0,(x0+x1)/2,x1): O+=colonne_p((x,y0,H),h,.18)
    O+=[boite('poutre',x0-.2,x1+.2,y0-.10,y0+.12,H+h-.02,H+h+.16,X.creme,.02),ceinture('pof',x0-.2,x1+.2,y0-.10,y0+.12,[(.008,H+h+.03),(.008,H+h+.12)],[X.drap,X.creme,X.turq,X.creme],.12)]+voile((x0-.1,y0-.30,H+h+.10),(x1+.1,y0-.30,H+h+.10),(x1+.1,y1,H+h+.52),(x0-.1,y1,H+h+.52),.12,28,9)
    # le pas de tir : quatre cibles au fond, bottes de roseaux
    O+=ratelier_arcs(1.5,(-1.9,y1-.75,H),0,1.1)+ratelier_arcs(1.5,(.95,y1-.75,H),0,1.1)+[boite('pas',-4.0,2.6,-2.55,.95,0,.045,X.sable,0)]
    for i,x in enumerate((-3.35,-2.10,-.85)): O+=cible((x,.55,.03),.50,.12)+botte((x+.0,.98,.03),.1)+[o for k in range(3) for o in fleche_s((x+U(-.2,.2),.32,U(.55,.95)))]
    O+=[boite('ligne',-3.9,-.3,-2.02,-1.94,.04,.07,X.creme,.01)]
    O+=degres(1.7,2,H,.26,(1.45,y0-.65,0))+carquois((-2.95,y0+.25,H),9)+carquois((2.35,y0+.25,H),9)+coussins([(-1.2,y0+.15,H),(.9,y0+.12,H)])
    # la cour : râteliers d'arcs, établi du facteur, étendards
    O+=ratelier_arcs(1.55,(2.15,-1.75,0),-.1,1.15)+table_or((1.45,-.45,0),.05)+[o for k in range(3) for o in arc_((1.12+k*.30,-.45,.49),1.3,.5)]+carquois((.75,-1.95,0),8)+carquois((-1.75,-2.35,0),8)+carquois((-3.35,-2.35,0),8)+tonneau((3.15,-1.15,0),.20,.52)+caisse((3.45,-.65,0),.42,.2)
    O+=muret((-4.35,-2.85),(-1.45,-3.35),.40)+muret((.75,-3.45),(3.45,-3.05),.40)+[o for x,y in((-4.45,-2.80),(-1.35,-3.40),(.65,-3.50),(3.55,-3.0)) for o in pilier((x,y,0),.92,.36)]+muret((-4.45,-2.6),(-4.45,.2),.40)
    for x,y in((-1.95,-4.15),(1.25,-4.25)): O+=etendard((x,y,0),0,1.65,.48)
    O+=flanc(store(1.5,.95,1.05,1.48,(.0,0,0))+ratelier_arcs(1.3,(.0,-.32,0),0,1.0),x1+.24,2.45,.0)+vase((3.55,.45,0),.56)+vase((3.85,.72,0),.40,False)+veilleur((4.05,-1.85,0),.3,1.35,'lancier-sol','gres')+coupe_feu((-3.55,-3.95,0),.95)
    O+=drapeau((x0+.05,y1-.05,H+h+1.0),1.55,1.10,.46,VENT_S)
    O+=dallage(lambda x,y:.95 if abs(x+.35+.12*sin(y*3))<.85 and y<y0-1.0 else (.6 if -3.5<x<3.2 and -2.4<y<y0-.8 else 0),-3.6,3.4,-5.2,-.3,.42,X.pave)
    O+=dattiers([(-4.55,1.35,2.7),(-4.15,3.55,3.4),(-1.2,4.65,3.6),(1.55,4.75,3.4),(4.35,3.45,2.8),(5.0,.35,2.1)])+buissons([(-4.95,-.75,.46,'blanc'),(-3.15,-3.75,.40,None),(2.45,-3.85,.44,'rose'),(4.75,-.95,.40,'blanc'),(4.55,1.75,.38,None),(-.35,-4.85,.30,'blanc')])+alfas([(-4.95,.55,.44),(4.65,-2.85,.44),(-2.75,-4.45,.40),(3.35,-4.0,.36),(5.15,1.25,.40)])
    return O+rochers([(-5.1,-1.85,.32),(5.15,-.35,.28),(-4.95,2.55,.34),(4.15,-3.75,.26),(.35,-4.95,.18)],12)+touffes(5.3,70,12,lambda x,y:abs(x+.3)<1 and y<-3)
def tour_angle_b(x,y,l,h): k=.09; O=[talus('ta',-l/2,l/2,-l/2,l/2,0,h,k,X.mur,.03)]+corniche(-l/2+k,l/2-k,-l/2+k,l/2-k,h,.24,.14)+pointe((0,0,h+.33),.44); p=math.atan(k/h); return ici(O+penche(fanion(l*.50,h*.50),(0,-l/2+k*.88,h*.90),'X',-p)+flanc(penche(fanion(l*.50,h*.50),(0,k*.88,h*.90),'X',-p),l/2),(x,y,0))
def fleche_s(p): p=V(p); q=p+V((U(-.05,.05),-.42,.10)); return [tube('fl',[p,q],.012,X.boisc2,res=1),tube('pl',[p.lerp(q,.82),q],.030,X.lin,res=1)]
def ecurie():
    """les longues stalles sous leur toit de roseaux, le bassin, les dromadaires et les chevaux"""
    graine(313); O=sol3s(3); x0,x1,y0,y1=-3.55,2.55,1.35,3.45; h=2.02
    O+=[talus('mf',x0,x1,y1-.26,y1+.05,0,h+.75,.04,X.crepi,.05),boite('sol',x0,x1,y0-.05,y1,0,.08,X.crepi2,.02),boite('fnd',x0+.1,x1-.1,y1-.29,y1-.25,.1,h+.5,X.glyphe,0)]+[o for i in range(6) for o in colonne_p((x0+.18+i*1.15,y0,.08),h-.10,.115)]+[boite('sab',x0-.1,x1+.1,y0-.10,y0+.10,h-.03,h+.11,X.poutre,.02)]+toit_roseaux(x0-.15,x1+.15,y0-.16,y1+.10,h+.10,h+.92)
    O+=[talus('cl',x0+.18+i*1.15-.05,x0+.18+i*1.15+.05,y0+.1,y1-.2,0,h*.78,.01,X.planche,.01) for i in range(1,5)]+[o for i in range(5) if i!=2 for o in(boite('dp',x0+.32+i*1.15,x0+1.19+i*1.15,y0-.06,y0+.0,.52,.60,X.boisc2,.01),boite('dp',x0+.32+i*1.15,x0+1.19+i*1.15,y0-.06,y0+.0,.22,.30,X.boisc2,.01))]
    for i,(q,b) in enumerate((('d',0),('c',1),(None,0),('c',0),('d',0))):   # les bêtes passent la tête dehors
        x=x0+.75+i*1.15
        if q=='d': O+=dromadaire((x,y0+.38,.08),-G+.06,1.18)
        elif q=='c': O+=cheval((x,y0+.74,.08),-G+.06,1.22,b)
    for x in(x0-.05,x1+.05): O+=tour_angle_b(x,y1-.75,.84,h+.95)
    O+=[o for i in range(1,5) for o in ici(fanion(.24,.62),(x0+.18+i*1.15,y0-.13,h-.38))]
    # l'enclos : le bassin, un dromadaire qui boit, un cheval qui broute
    O+=bassin(-1.05,1.05,-1.95,-.95,.36)+papyrus((.80,-1.20,.1),.85)+papyrus((-.85,-1.15,.1),.70)+dromadaire((-1.95,-1.55,0),.0,1.28,True)+cheval((1.95,-1.15,0),pi+.25,1.24,0,True,'cheval-boit')
    O+=cloture([(-4.35,.65),(-4.35,-3.05),(-1.15,-3.35)],.66)+cloture([(.55,-3.45),(3.65,-3.15),(3.65,-1.65)],.66)+[o for x,y in((-4.35,-3.05),(-1.15,-3.35),(.55,-3.45),(3.65,-3.15)) for o in pilier((x,y,0),.92,.36)]
    O+=[o for x,y,z,a in((-3.75,.15,0,.1),(-3.10,.10,0,-.1),(-3.45,.12,.34,.05),(2.95,-2.55,0,.3),(2.45,-2.85,0,.2)) for o in botte((x,y,z),a)]+meule((-3.55,-2.25,0),.46,.72)+[boite('auge',2.15,3.25,.15,.55,0,.34,X.mur2,.03),*[brins(12,.10,.22,1.2,X.ble,.018,.4,(2.35+.2*i,.35,.30)) for i in range(5)]]
    # le flanc : store des selliers, foin, charrette
    O+=flanc(store(1.9,.95,1.05,1.48,(0,0,0))+table_or((-.35,-.45,0)),x1+.34,2.55)+[o for x,y,z in((3.35,3.25,0),(3.85,3.15,0),(3.60,3.20,.34)) for o in botte((x,y,z),.05)]+charrette((4.45,.55,0),G+.25,'foin')+vase((3.15,1.05,0),.52)+vase((-4.35,1.25,0),.50)
    for x in(-1.65,1.15): O+=etendard((x,-4.15,0),0,1.65,.48)
    O+=dallage(lambda x,y:.95 if abs(x+.30+.12*sin(y*3))<.80 and y<-2.2 else (.6 if -2.4<x<2.6 and -2.3<y<.6 else 0),-2.5,2.7,-5.2,.7,.42,X.pave)
    O+=dattiers([(-4.75,2.25,2.9),(-3.0,4.55,3.5),(-.35,4.75,3.7),(2.25,4.65,3.4),(4.75,3.05,2.6)])+buissons([(-4.95,-.65,.44,'blanc'),(-3.0,-3.95,.42,'rose'),(2.35,-4.05,.42,'blanc'),(4.95,1.75,.36,None),(4.65,-1.75,.40,None)])+alfas([(-5.0,.75,.44),(4.45,-2.85,.44),(-2.1,-4.65,.38),(5.15,-.45,.40)])
    return O+rochers([(-5.05,-1.95,.32),(5.1,-1.15,.26),(-4.9,3.35,.34),(3.75,-3.85,.26),(.15,-4.95,.18)],13)+touffes(5.3,70,13,lambda x,y:abs(x+.3)<1 and y<-3)
_ENG={}
def engin(nom,p,a=0,s=.62):
    """un vrai engin de l'armée (engins_soleil.py), à l'arrêt, exposé dans la cour. Ses matières à lui ne remplacent pas celles du bâtiment."""
    import pieces, engins_soleil as ES; from engins_peuples import ENGINS; from engins import etat
    avant,r=dict(vars(X)),pieces.rng; eq=list(X.equipe)
    if not _ENG: ES.mat_sol(); _ENG.update(vars(X))
    else: vars(X).update(_ENG)
    graine(7); av=set(bpy.data.objects); O,an=ES.POUR[nom]['f'](); O=list(O)+list(an('repos',0.,etat(nom,'repos',0.))); [bpy.data.objects.remove(o) for o in set(bpy.data.objects)-av-set(O)]
    e=[m for m in X.equipe if m not in eq]; [delattr(X,k) for k in list(vars(X)) if k not in avant]; vars(X).update(avant); X.equipe=eq+e; pieces.rng=r
    return ici(O,p,a,s)
def atelier_siege():
    """la halle aux machines : pylônes, grande voile, un bélier et un onagre prêts à partir"""
    graine(314); O=sol3s(4); x0,x1,y0,y1=-2.75,2.95,.25,3.45; h=2.85
    O+=[boite('soc',x0-.25,x1+.25,y0-.15,y1+.2,0,.14,X.pave2,.02),talus('fnd',x0,x1,y1-.28,y1+.12,.1,h+.25,.06,X.crepi,.03),talus('mg',x0-.02,x0+.34,y0+.6,y1,.1,h,.05,X.crepi,.03),talus('md',x1-.34,x1+.02,y0+.6,y1,.1,h*.62,.05,X.crepi,.03)]+frise(x0+.06,x1-.06,y1-.22,y1+.06,h-.20,.18)
    for x in(x0+.05,x1-.05): O+=pylone(x-.55,x+.55,y0-.45,y0+.55,h+.55,.16)+pointe((x,y0+.05,h+.93),.42)
    O+=[boite('lin',x0+.4,x1-.4,y0-.12,y0+.16,h-.12,h+.16,X.poutre,.03)]+vigas(x0+.6,x1-.6,y0-.12,h+.02,9)+voile((x0+.45,y0-.75,h-.45),(x1-.45,y0-.75,h-.45),(x1-.3,y1-.9,h+.55),(x0+.3,y1-.9,h+.55),.20,26,14)+[tube('per',[(x0+.45,y0-.72,h-.43),(x1-.45,y0-.72,h-.43)],.035,X.poutre,res=2)]+[tube('pec',[(x,y0-.02,h-.02),(x,y0-.74,h-.42)],.028,X.poutre,res=2) for x in(x0+.55,(x0+x1)/2,x1-.55)]
    # sous la halle : charpente et roues ; dehors : l'onagre et le bélier du jeu
    O+=pile_planches((-1.55,2.55,.14),0,1.6)+roue((-.35,2.75,.60),.46,0,.055,.18)+roue((.45,2.72,.56),.42,0,.055,.18)+rondin((1.0,2.75,.25),(2.3,2.75,.25),.13)+rondin((1.0,2.50,.25),(2.3,2.50,.25),.13)+rondin((1.05,2.62,.47),(2.25,2.62,.47),.13)+chevalet((1.55,1.45,.14),.1)+rondin((.85,1.45,.80),(2.25,1.45,.80),.12)
    O+=engin('sol-catapulte',(-1.15,-1.05,.02),G*.35,.70)+engin('sol-belier',(.95,-2.25,.02),-G*.10,.68)
    O+=pile_rondins((-3.55,-1.35,0),G-.08,2.2,4,.175)+[o for x,y in((-2.55,-2.55),(-2.20,-2.70),(-2.38,-2.35)) for o in spheres([(x,y,.16)],.17,X.claveau,2)]+spheres([(-2.38,-2.54,.42)],.17,X.claveau,2)+table_or((3.65,-1.05,0),G)+[boite('ou',3.55,3.70,-1.35,-1.0,.49,.53,X.fer,.01)]+ici(hache((0,0,0),0,.12),(3.35,-.55,0))+caisse((-.45,-3.05,0),.42,.2)+tonneau((-.95,-2.95,0),.20,.52)
    from chantier import chevre
    O+=chevre((4.05,1.95,0),2.35,.3)+flanc(store(1.7,.85,1.05,1.42,(0,0,0))+roue((.35,-.22,.42),.40,0,.05,.15)+roue((-.45,-.22,.42),.40,0,.05,.15),x1+.10,1.55)+pile_planches((4.35,-.05,0),G-.1,1.5)
    O+=muret((-4.35,-2.95),(-2.95,-3.25),.40)+pilier((-4.45,-2.90,0),.92,.36)+pilier((-2.85,-3.30,0),.92,.36)+[brins(24,.6,.030,2.2,X.ble,.018,.2,(U(-2.0,2.5),U(-2.6,.2),.03)) for _ in range(6)]
    for x,y in((-1.95,-4.05),(3.55,-3.35)): O+=etendard((x,y,0),0,1.65,.48)
    O+=drapeau((x1-.2,y1-.1,h+.2),2.15,1.10,.48,VENT_S)+dallage(lambda x,y:.92 if abs(x-.15+.12*sin(y*3))<1.7 and y<y0-.2 and y>-3.4 or abs(x-.3)<.95 and y<-3.2 else 0,-2.2,2.6,-5.2,.1,.44,X.pave)
    O+=dattiers([(-4.35,.95,2.8),(-3.95,3.35,3.4),(-1.0,4.75,3.7),(1.65,4.75,3.6),(4.55,3.55,2.8)])+buissons([(-4.95,-.35,.44,'blanc'),(-3.65,-3.85,.40,None),(3.95,-3.05,.44,'rose'),(4.95,1.0,.38,'blanc'),(1.35,-4.35,.32,None)])+alfas([(-4.95,-1.75,.42),(4.75,-1.85,.44),(-1.25,-4.55,.38),(3.25,-3.95,.36),(5.1,2.75,.40)])
    return O+rochers([(-5.05,1.85,.34),(5.15,-.85,.28),(-4.75,-3.15,.24),(4.45,-3.55,.24),(.35,-4.95,.18)],14)+touffes(5.3,70,14,lambda x,y:abs(x-.3)<1.2 and y<-3)
def dome(p,r,h,gueule=0,m=26):
    """une coupole de terre, ses bandes peintes, son lanterneau"""
    f=lambda t:r*max(0,1-t**2.3)**.5; T_=[i/m for i in range(m)]+[.992]; O=[rond('dom',(0,0,0),[(f(t),h*t) for t in T_]+[(.001,h)],X.crepi,48)]
    for t0,t1,c in((.02,.10,X.drap),(.10,.13,X.dore),(.13,.17,X.turq),(.17,.19,X.dore),(.62,.68,X.drap),(.68,.70,X.dore)): O.append(rond('dob',(0,0,0),[(f(t0+(t1-t0)*k/3)+.008,h*(t0+(t1-t0)*k/3)) for k in range(4)],c,48))
    return ici(O,p)
def forge_():
    """le four à coupole rougeoyant, la halle à colonnes, la maison à terrasse"""
    graine(315); O=sol3s(5); O+=terre(-3.55,-.55,.35,3.45,0,2.55,.09,.28)+frise(-3.48,-.62,.42,3.38,2.05,.18)+portail(-2.65,.04,.80,1.22,.38)+baie(-1.55,1.20,.36,.55,.40)
    O+=ici(fanion(.44,1.45),(-3.32,.36,1.95))+dais(-3.30,-.85,.65,3.20,2.55,1.30,.22,.10)+vase((-1.15,.75,2.57),.46)+vase((-3.1,2.95,2.57),.42,False)+table_or((-2.0,1.95,2.57),.1)+coussins([(-2.6,1.75,2.58),(-2.6,2.15,2.58)])
    # le four : tambour maçonné, coupole, gueule en arche et flammes
    cx,cy,r=1.35,1.75,1.55; z=1.45; O+=[rond('tam',(cx,cy,0),[(r+.10,0),(r+.10,.30),(r+.02,.34),(r,z),(r+.10,z+.02),(r+.10,z+.12),(r-.02,z+.13)],X.mur,48)]+dome((cx,cy,z+.12),r-.04,1.42)+[rond('lan',(cx,cy,z+1.45),[(.40,0),(.40,.34),(.48,.36),(.48,.44),(.34,.45),(.30,.20)],X.creme,28),cyl('lab',(cx,cy,z+1.60),.31,.31,.02,X.noir,20)]
    O+=braises((cx,cy,z+1.66),.24,16,.06)+flammes((cx,cy,z+1.62),.16,.46,8)
    gy=cy-r-.02; O+=[boite('gm',cx-.86,cx+.86,gy-.28,gy+.5,0,1.42,X.mur,.03),boite('gmc',cx-.94,cx+.94,gy-.36,gy+.4,1.40,1.54,X.creme,.025),ceinture('gmf',cx-.86,cx+.86,gy-.28,gy+.5,[(.012,1.20),(.012,1.36)],[X.drap,X.creme,X.turq,X.creme],.11)]
    v=contour(cx,0,.92,.92); O+=[objet('gueule',[(a,gy-.295,b+.18) for a,b in v],[tuple(range(len(v)))],X.noir,False)]+arc_claveaux(cx,.18,.92,.92,gy-.28,.16,.10,9)+[boite('sole',cx-.62,cx+.62,gy-.72,gy-.26,0,.24,X.mur2,.03),boite('sol2',cx-.55,cx+.55,gy-.66,gy-.28,.22,.27,X.noir,0)]
    O+=[o for x in(-.32,0,.32) for o in braises((cx+x,gy-.46,.28),.20,13,.065)]+flammes((cx-.20,gy-.36,.28),.18,.62,10)+flammes((cx+.18,gy-.38,.28),.20,.74,11)
    # la halle : colonnes et voile devant, enclumes, armes, trempe
    for x in(-2.95,-.45): O+=colonne_p((x,-1.35,0),1.85,.15)
    O+=[boite('hp',-3.1,-.3,-1.44,-1.26,1.83,1.98,X.creme,.02)]+voile((-3.15,-1.50,1.94),(-.25,-1.50,1.94),(-.25,.36,2.28),(-3.15,.36,2.28),.13,18,10)+ratelier_epees((-1.0,-.35,0),0)
    O+=enclume((.15,-1.75,0),-.4)+enclume((2.35,-1.75,0),.3)+tonneau((1.30,-1.95,0),.32,.50)+[cyl('eauc',(1.30,-1.95,.42),.27,.27,.02,X.onde,16)]+tas_charbon((3.10,-.45,0),.44)+brouette_((3.35,-2.35,0),.6)+armure((-.35,-2.55,0),.1)+armure((-1.05,-2.75,0),-.1)+ratelier_epees((3.55,-1.35,0),.1)+table_or((-1.75,-.75,0),.05)+[boite('ling',-2.05+.02*i,-1.55+.02*i,-.90+.13*j,-.79+.13*j,.49+.07*i,.55+.07*i,X.fer,.008) for i in range(2) for j in range(3-i)]
    O+=[amas('sou',[((3.05,.55,.42),(.32,.22,.03),.2)],X.boisc2,.01)]+flanc(store(1.8,.95,1.05,1.50,(0,0,0))+ratelier(1.4,(0,-.40,0),0,6),cx+r+.08,2.15)+vase((3.15,.75,0),.50)+vase((3.45,1.00,0),.36,False)
    O+=[boite('chg',2.35,2.95,2.95,3.55,0,3.35,X.mur,.03)]+corniche(2.35,2.95,2.95,3.55,3.3,.22,.12)+[boite('chn',2.48,2.82,3.08,3.42,3.60,3.66,X.noir,0)]+braises((2.65,3.25,3.66),.12,8,.05)
    O+=veilleur((-3.75,-2.15,0),-.1,1.35,'gardien','gres')+coupe_feu((-2.55,-2.65,0),.95)+muret((-4.45,-2.9),(-3.25,-3.35),.40)+pilier((-4.5,-2.85,0),.92,.36)+pilier((-3.15,-3.40,0),.92,.36)+muret((.85,-3.55),(3.45,-3.35),.40)+pilier((.75,-3.55,0),.92,.36)+pilier((3.55,-3.35,0),.92,.36)
    for x in(-2.15,.15): O+=etendard((x,-4.15,0),0,1.65,.48)
    O+=drapeau((-3.35,3.25,2.6),2.45,1.10,.48,VENT_S)+dallage(lambda x,y:.95 if abs(x+1.15+.12*sin(y*3))<.85 and y<-2.4 else (.9 if -3.4<x<3.4 and -2.6<y<.2 else 0),-3.5,3.6,-5.2,.3,.42,X.pave)
    O+=dattiers([(-4.65,1.15,2.8),(-4.35,3.55,3.5),(-1.6,4.75,3.7),(1.25,4.75,3.5),(4.55,3.65,2.9)])+buissons([(-4.95,-.55,.46,'blanc'),(-4.05,-3.95,.40,'rose'),(2.05,-4.15,.42,'blanc'),(4.55,-2.25,.40,None),(4.95,1.55,.38,'blanc')])+alfas([(-5.0,-1.85,.44),(4.95,-.75,.42),(-1.0,-4.75,.38),(3.15,-4.15,.40),(5.05,2.75,.40)])
    return O+rochers([(-5.1,.45,.32),(5.2,.35,.28),(-4.9,2.55,.34),(4.35,-3.25,.24),(.95,-4.85,.18)],15)+touffes(5.3,70,15,lambda x,y:abs(x+1.1)<1 and y<-3)
def temple():
    """le grand temple : deux pylônes, le disque d'or, les colosses assis, les obélisques et l'allée des sphinx"""
    graine(316); O=sol3s(6); y0=-.55; H=3.95
    # la salle à colonnes derrière, ses toits en gradins
    O+=[talus('sal',-2.75,2.75,.35,3.95,0,2.45,.10,X.mur,.03)]+frise(-2.68,2.68,.42,3.88,1.72,.20)+corniche(-2.65,2.65,.45,3.85,2.45)+[talus('sa2',-1.55,1.55,.75,3.45,2.8,3.65,.07,X.mur,.03)]+corniche(-1.48,1.48,.82,3.38,3.62,.26,.15)
    O+=flanc([o for y in(-1.15,-.40,.35,1.10) for o in baie(y,.78,.30,.72,.0)]+glyphes(3.1,.55,(0,-.03,.12),0,.04,.18),2.72,2.15)+flanc([o for y in(-.8,-.27,.27,.8) for o in baie(y,3.05,.24,.38,.0)],1.51,2.10)
    O+=[o for a in(-1,1) for b in(.55,3.75) for o in pointe((a*2.62,b,2.86),.26)]+[o for y in(1.25,2.15,3.05) for o in pot((2.45,y,2.88),.28,'blanc')]+dais(-1.05,1.05,1.35,2.95,4.02,.92,.16,.0)
    # les pylônes et la porte au grand soleil
    for s in(-1,1): O+=pylone(*sorted((s*.78,s*2.85)),y0-.55,y0+.75,H,.26)+[o for u in(-.72,.72) for o in pointe((s*1.81+u,y0+.1,H+.40),.28)]
    O+=portail(0,.34,1.05,1.65,y0-.32)+[boite('por',-.82,.82,y0-.24,y0+.55,2.0,3.05,X.mur,.03)]+corniche(-.78,.78,y0-.20,y0+.50,3.02,.24,.12)+soleil((0,y0-.36,3.02),.88,0,20,.09)
    O+=[boite('per',-3.0,3.0,y0-1.45,y0-.4,0,.34,X.mur2,.03),boite('per2',-3.06,3.06,y0-1.51,y0-.4,.30,.40,X.pave2,.02)]+degres(1.7,2,.40,.28,(0,y0-1.50,0))
    for s in(-1,1): O+=colosse((s*1.72,y0-.98,.38),0,1.42)+obelisque((s*3.45,y0-.95,0),3.55,.23,s+3)+coupe_feu((s*1.18,y0-2.35,0),1.05)
    # l'allée : quatre sphinx tournés vers le chemin, étendards
    for s in(-1,1): O+=[o for i in(0,1) for o in sphinx_((s*(1.95+.10*i),-3.05-1.12*i,0),-s*G,.62)]
    # le flanc : l'étang sacré, les chacals de granit, le kiosque
    O+=ici(bassin(-1.25,1.25,-.62,.62,.34),(4.15,1.15,0),G)+papyrus((4.35,2.05,.1),.95)+papyrus((3.92,.25,.1),.80)+papyrus((4.55,.35,.1),.70)+[o for x,y in((4.0,1.3),(4.35,.95),(4.15,1.75)) for o in ici(piece('nenuphar',0),(x,y,.26),U(0,6),.42)]
    O+=chacal_((3.55,-2.45,0),-.15,.80)+chacal_((-3.55,-2.45,0),.15,.80)+dais(3.45,4.75,2.75,3.85,0,1.55,.18,.06)+vase((3.75,3.45,0),.52)+vase((4.15,3.55,0),.40,False)+vase((4.45,3.25,0),.46)
    for x in(-2.95,2.95): O+=etendard((x,-3.55,0),0,1.75,.50)
    O+=dallage(lambda x,y:.97 if abs(x)<1.30 and y<y0-1.6 else (.85 if abs(x)<3.2 and -3.0<y<y0-1.4 else (.75 if 3.0<x<5.1 and -.6<y<3.0 else 0)),-3.3,5.1,-5.3,3.0,.40,X.pave2)
    O+=dattiers([(-4.15,.95,2.6),(-4.55,2.65,3.3),(-2.35,4.85,3.8),(.65,4.95,3.7),(2.95,4.75,3.4)])+buissons([(-4.35,-1.05,.46,'blanc'),(-3.25,-3.95,.42,'rose'),(3.35,-4.05,.42,'blanc'),(4.65,-1.35,.44,'rose'),(-4.95,1.55,.40,None),(-1.05,-4.95,.30,'blanc')])+alfas([(-5.0,-.05,.44),(5.15,-.45,.42),(-4.45,-2.85,.40),(4.55,-2.95,.42),(-3.75,3.95,.40)])
    return O+rochers([(-5.1,-1.65,.32),(5.25,2.35,.26),(-5.05,3.35,.34),(5.05,-2.05,.24),(1.25,-5.05,.16)],16)+touffes(5.3,70,16,lambda x,y:abs(x)<1.4 and y<-3)
def centre_ville():
    """le palais du soleil : pylônes, jardins suspendus en terrasses, cascades, cour aux sphinx"""
    graine(317); O=terre_battue(autour(6.5,6.5,.45,7),.72); y0=-1.35
    # les trois terrasses qui montent, corniches et toiles
    O+=[talus('t1',-4.15,4.15,-.95,4.25,0,1.55,.10,X.mur,.03)]+frise(-4.09,4.09,-.89,4.19,.98,.18)+corniche(-4.05,4.05,-.85,4.15,1.52,.26,.15)
    O+=[talus('t2',-2.95,2.95,.45,4.05,1.85,3.25,.09,X.mur,.03)]+frise(-2.90,2.90,.50,4.0,2.72,.17)+corniche(-2.86,2.86,.54,3.96,3.22,.26,.15)
    O+=[talus('t3',-1.65,1.65,1.55,3.85,3.55,4.95,.08,X.crepi,.03)]+frise(-1.60,1.60,1.60,3.80,4.46,.17)+corniche(-1.57,1.57,1.63,3.77,4.92,.26,.15)
    a,b,c=1.90,3.60,5.30
    O+=portail(0,b,.66,.86,1.58)+[o for x in(-1.15,1.15) for o in baie(x,b+.35,.28,.46,1.60)]+[o for x in(-1.35,-.62,.62,1.35) for o in colonne_p((x,.95,b),1.02,.10)]+[boite('lg',-1.55,1.55,.86,1.04,b+1.0,b+1.12,X.creme,.02)]+voile((-1.6,.72,b+1.16),(1.6,.72,b+1.16),(1.6,1.62,b+1.41),(-1.6,1.62,b+1.41),.035,16,6)
    O+=dais(-1.15,1.15,1.95,3.45,c,1.15,.18,.05)+soleil((0,1.42,5.02),.42)+[o for x in(-1.45,1.45) for y in(1.75,3.65) for o in pointe((x,y,c),.26)]+vase((-1.25,2.05,c),.32)+vase((1.28,3.2,c),.32)
    # façade et flanc : fenêtres, colonnes, stores
    O+=[o for x in(-2.35,-1.75,1.75,2.35) for o in baie(x,a+.42,.30,.56,.50)]+flanc([o for y in(-1.15,-.35,.45,1.25) for o in baie(y,a+.42,.30,.56,0)],2.90,2.25)+flanc([o for y in(-1.95,.15,1.95) for o in baie(y,.35,.32,.50,0)],4.10,1.65)
    O+=flanc(ici(fanion(.46,1.0),(-1.55,-.10,3.10)),2.86,2.25)+flanc(ici(fanion(.46,1.05),(1.10,-.10,1.45))+ici(fanion(.46,1.05),(-.85,-.10,1.45)),4.10,1.65)
    # les jardins suspendus
    O+=[o for x,y,z,l in((-3.55,.05,a,.9),(3.45,-.45,a,1.0),(-3.55,2.6,a,.9)) for o in verdures(l,(x,y,z),0,'blanc')]+[o for y in(.75,1.95,3.15) for o in verdures(.95,(3.72,y,a),G,('blanc','rose','bleu')[int(y)%3])]+[o for y in(1.25,2.55) for o in verdures(.95,(2.55,y,b),G,'rose')]+[o for x in(-2.1,2.1) for o in verdures(.8,(x,.80,b),0,'blanc')]
    O+=flanc(lierre(1.2,1.0,(1.9,-.10,a-.05)),4.10,1.65)+flanc(lierre(1.0,.9,(.55,-.10,b-.05)),2.88,2.25)+lierre(1.1,1.0,(-3.35,-1.02,a-.05))+lierre(.9,.8,(2.35,.40,b-.05))
    O+=dais(3.05,3.95,2.75,3.95,a,1.05,.12,.04)+dais(-3.95,-3.10,.65,1.95,a,1.05,.12,.04)+[o for x,y,h,z in((-3.45,3.55,1.35,a),(3.55,.10,1.05,a),(-2.45,3.45,1.25,b),(2.45,3.55,1.15,b)) for o in ici(palmier((0,0,0),h,s=.70,r=.07),(x,y,z))]
    # les pylônes de l'entrée et le grand soleil
    H=4.05
    for s in(-1,1): O+=pylone(*sorted((s*.80,s*2.55)),y0-.55,y0+.65,H,.25)+[o for u in(-.60,.60) for o in pointe((s*1.68+u,y0+.05,H+.40),.27)]
    O+=portail(0,.60,1.10,1.55,y0-.34)+[boite('por',-.84,.84,y0-.26,y0+.45,2.15,3.05,X.mur,.03)]+corniche(-.80,.80,y0-.22,y0+.40,3.02,.24,.12)+soleil((0,y0-.38,3.0),.82,0,20,.09)
    O+=[boite('per',-2.75,2.75,y0-1.35,y0-.3,0,.58,X.mur,.03),boite('per2',-2.82,2.82,y0-1.42,y0-.3,.54,.66,X.pave2,.02)]+degres(2.0,4,.66,.25,(0,y0-1.40,0))+[o for s in(-1,1) for o in veilleur((s*1.65,y0-.98,.64),0,1.35,'gardien','or')]
    # la cour : bassins à cascades de part et d'autre, sphinx, obélisques
    for s in(-1,1): O+=obelisque((s*1.72,-4.35,0),2.95,.20,s+5)+sphinx_((s*3.05,-4.35,0),s*.12,.74)
    O+=[boite('rtn',-4.15,-2.95,-1.55,-.9,0,1.25,X.mur,.03),boite('rt2',2.95,4.15,-1.55,-.9,0,1.25,X.mur,.03)]+ici(bassin(-.72,.72,-.62,.62,.34),(-3.55,-2.25,0))+ici(bassin(-.72,.72,-.62,.62,.34),(3.55,-2.25,0))
    for s in(-1,1): O+=[o for u in(-.34,0,.34) for o in jet((s*3.55+u,-1.58,1.02),(s*3.55+u,-1.98,.26),.04,.030,20,.9)]+[boite('mlf',s*3.55-.50,s*3.55+.50,-1.66,-1.50,.98,1.08,X.dore,.02)]+papyrus((s*4.05,-2.60,.1),.75)+papyrus((s*3.05,-2.65,.1),.60)+[o for o in ici(piece('nenuphar',0),(s*3.55,-2.45,.255),1.0,.40)]
    O+=[o for s in(-1,1) for o in coupe_feu((s*2.60,-3.25,0),1.0)]
    # le marché sous ses toiles, sur le flanc
    O+=flanc(store(1.9,1.0,1.10,1.55,(0,0,0)),4.14,.35)+etagere_vases((4.85,.05,0),G,4)+[o for x,y,s in((4.65,.75,.36),(4.95,1.05,.32),(4.70,1.30,.34)) for o in sac((x,y,0),s)]+dais(4.55,5.75,2.05,3.35,0,1.45,.16,.05)+natte(4.75,5.55,2.25,3.15,.01)+[rond('cor',(5.0,2.55,.03),[(.18,0),(.24,.18),(.22,.19),(.001,.22)],X.datte,16),rond('cor',(5.35,2.95,.03),[(.18,0),(.24,.18),(.22,.19),(.001,.22)],X.ble,16)]+vase((5.05,3.05,.03),.42)+dromadaire((5.35,-.95,0),pi*.93,1.20)
    for x,y in((-1.15,-5.75),(1.15,-5.75)): O+=etendard((x,y,0),0,1.65,.48)
    O+=drapeau((-3.75,3.85,a),3.1,1.35,.54,VENT_S)+drapeau((3.85,-.65,a),2.05,1.05,.46,VENT_S)
    O+=dallage(lambda x,y:.97 if abs(x)<1.25 and y>-6.1 else (.92 if abs(x)<4.4 and -4.9<y<-2.6 else (.85 if x>4.1 and -2.6<y<3.4 and x<5.7 else (.6 if abs(x)<3 and -5.4<y<=-4.9 else 0))),-4.5,5.8,-6.3,3.4,.42,X.pave2)+[rond('md%d'%i,(0,-4.75,.05+.004*i),[(r_,0),(r_,.012),(.001,.013)],m,40) for i,(r_,m) in enumerate(((.92,X.creme),(.84,X.drap),(.70,X.creme),(.60,X.turq),(.50,X.creme)))]+penche(soleil((0,0,0),.46,0,16,.02),(0,-4.75,.08),'X',-G)
    O+=dattiers([(-4.95,-.35,2.7),(-5.05,1.75,3.3),(-4.35,4.75,3.7),(-1.45,5.15,4.1),(1.55,5.15,3.9),(4.65,4.65,3.2),(-4.85,-3.35,2.1)])+buissons([(-4.75,-1.75,.50,'blanc'),(-4.35,-4.25,.46,'rose'),(-2.35,-5.35,.42,'blanc'),(2.35,-5.35,.42,'rose'),(4.35,-4.35,.46,'blanc'),(4.95,-3.05,.44,None),(5.65,1.35,.38,'blanc'),(-5.65,.55,.40,None)])+alfas([(-5.55,-1.15,.46),(-3.45,-5.15,.44),(3.35,-5.15,.44),(5.65,-2.15,.44),(-5.65,2.95,.44),(5.75,3.95,.42)])
    return O+rochers([(-5.75,-2.35,.34),(5.85,.35,.28),(-5.65,3.95,.38),(5.25,-3.85,.28),(-1.85,-6.0,.20),(4.05,-5.15,.22)],17)+touffes(5.9,80,17,lambda x,y:abs(x)<1.5 and y<-3)
PLANS_SOLARIENS={'maison':(maison,*P2),'moulin':(moulin,*P2),'camp-bucherons':(camp_bucherons,*P2),'camp-mineurs':(camp_mineurs,*P2),'ferme':(ferme,*P2),'tour-guet':(tour_guet,13.6,14.6,5.2,10.7),**{f'champ-{e}':(lambda e=e:ferme(e),*P2) for e in range(3)},
 'archerie':(archerie,*P3),'ecurie':(ecurie,*P3),'atelier-siege':(atelier_siege,*P3),'caserne':(caserne,*P3),'forge':(forge_,*P3),'temple':(temple,*P3),'centre-ville':(centre_ville,17.4,15.6,7.6,9.8)}
