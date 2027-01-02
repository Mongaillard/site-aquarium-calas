# mages_bat.py : les bâtiments des mages (pierre pâle, tours rondes élancées, toits violets courbés, cristaux, runes, étoiles d'or)
from batis import *
from vivant import *
from atlantes import flanc, ratelier_arcs, ratelier_epees, epee, tas_charbon, foyer, chevalet, pile_planches, buche, brouette_
G=pi/2; P2=(11.0,11.8,5.2,7.5); P3=(15.4,14.8,7.2,9.4)
def m_mur_rond(nom,a,b,l=.62,h=.34,joint=(.18,.165,.19)):
    """pierre de taille enroulée autour de l'axe de la tour"""
    m,t,p=nt(nom); o=t.nodes.new('ShaderNodeTexCoord'); s=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,o.outputs['Object'],s.inputs[0]); at=t.nodes.new('ShaderNodeMath'); at.operation='ARCTAN2'; L(t,s.outputs[1],at.inputs[0]); L(t,s.outputs[0],at.inputs[1]); ml=t.nodes.new('ShaderNodeMath'); ml.operation='MULTIPLY'; ml.inputs[1].default_value=14*l/tau; L(t,at.outputs[0],ml.inputs[0]); cb=t.nodes.new('ShaderNodeCombineXYZ'); L(t,ml.outputs[0],cb.inputs[0]); L(t,s.outputs[2],cb.inputs[1])
    br=t.nodes.new('ShaderNodeTexBrick'); [setattr(br.inputs[k],'default_value',v) for k,v in(('Scale',1.0),('Brick Width',l),('Row Height',h),('Mortar Size',.018),('Mortar Smooth',.35),('Color1',(*a,1)),('Color2',(*b,1)),('Mortar',(*joint,1)),('Bias',0.0))]; L(t,cb.outputs[0],br.inputs['Vector'])
    n=bruit(t,1.7,6); c=mixc(t,plage(t,n.outputs[0],.42,.72,0,.40),br.outputs[0],tuple(x*.66 for x in a)); c=mixc(t,plage(t,bruit(t,7,5).outputs[0],.55,.75,0,.30),c,tuple(min(1,x*1.15) for x in b)); c=mixc(t,plage(t,s.outputs[2],0,.7,.35,0),c,(.13,.16,.07))
    L(t,creuse(t,c,.55,.82,(.060,.050,.070)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.82; p.inputs['Specular IOR Level'].default_value=.3; q=t.nodes.new('ShaderNodeMath'); q.operation='SUBTRACT'; L(t,plage(t,bruit(t,8,5).outputs[0],.3,.7,0,.35),q.inputs[0]); L(t,br.outputs[1],q.inputs[1]); bosse(t,p,q.outputs[0],.9,.05); return coulures(m,.35,(.16,.15,.17))
def m_gemme(nom,c,force=.9):
    """cristal : cœur lumineux, arêtes claires, facettes franches"""
    m,t,p=nt(nom); w=t.nodes.new('ShaderNodeLayerWeight'); w.inputs[0].default_value=.42; n=bruit(t,2.6,3); k=ramp(t,n.outputs[0],[(.32,tuple(x*.55 for x in c)),(.68,tuple(min(1,x*1.35+.03) for x in c))]); k=mixc(t,plage(t,w.outputs['Facing'],.30,.95,0,.75),k,tuple(min(1,x*.85+.20) for x in c)); L(t,k,p.inputs['Base Color']); p.inputs['Roughness'].default_value=.08; L(t,k,p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=force; return m
def matieres_mag():
    """les mêmes outils, d'autres matières : calcaire pâle bleuté, ardoise violette, or, verre de lune"""
    X.mage=True; A_,B_=(.455,.435,.440),(.665,.640,.625); X.mur=m_mur('lune',A_,B_,.70,.34,(.190,.175,.195),.35); X.mur2=m_mur('lune2',(.330,.315,.345),(.480,.460,.485),.66,.32,(.135,.125,.150),.6); X.murr=m_mur_rond('luner',A_,B_); X.murr2=m_mur_rond('luner2',(.330,.315,.345),(.480,.460,.485))
    X.blanc=X.creme=coulures(m_enduit('albatre',(.760,.735,.700)),.22,(.25,.23,.26)); X.claveau=varie(m_enduit('clavm',(.640,.610,.600)),.18); X.pave=varie(m_enduit('pavm',(.430,.415,.450)),.24,.012,.2); X.pave2=varie(m_enduit('pavm2',(.600,.575,.590)),.18); X.brute=varie(m_enduit('brutm',(.58,.555,.550)),.22)
    X.ardoise=varie(m_uni('ardoisev',(.110,.030,.270),.38,0,.30,3.5),.40,.022,.14); t,p,c=couleur_de(X.ardoise); L(t,creuse(t,c,.10,.70,(.018,.006,.050)),p.inputs['Base Color']); X.faite=X.dore; X.poutre=m_bois('poutrem',(.130,.070,.052)); X.planche=varie(m_bois('planchem',(.185,.095,.070)),.28)
    X.gemme=m_gemme('gemme',(.040,.42,.95),.85); X.gemmev=m_gemme('gemmev',(.36,.10,.88),.75); X.cristal=X.gemme; X.runes=m_gemme('runes',(.10,.55,1.0),2.2); X.vitre=m_gemme('vitre',(.95,.52,.13),1.15); X.nuit=m_uni('nuit',(.030,.018,.085),.45,0,.25,3)
    X.chene=F('argent',(.040,.090,.050),(.090,.165,.085),(.190,.290,.150)); X.sauge=F('saug',(.10,.045,.20),(.22,.11,.40),(.42,.26,.68)); X.statue=X.blanc; X.roche=m_roche('rocm',(.330,.315,.345),part=.2); X.nue=m_roche('num',(.38,.365,.40),part=.1); X.lune=clair(F('lune_b',(.34,.27,.16),(.60,.50,.30),(.82,.72,.50)))
    m,t,p=nt('verre_s'); p.inputs['Base Color'].default_value=(.55,.80,.95,1); p.inputs['Roughness'].default_value=.05; p.inputs['Alpha'].default_value=.30; X.verre=m; X.equipe=list(X.equipe)+[X.gemme,X.runes]; X.mosaique=m_mosaique('mosam',(.050,.10,.45),(.20,.42,.82),(.55,.50,.60),4)
# ---- les toits
def fleche_toit(p,r,h,rangs=None,courbe=0.,dir_=0.,evase=.24,orne=True,crist=False,mat=None):
    """un toit pointu couvert d'écailles, évasé en bas et dont la pointe se courbe comme un chapeau de mage"""
    p=V(p); rangs=rangs or max(8,round(h/.17)); vs=[];fs=[]; R=lambda t:r*((1-t)**1.05*(1-evase)+evase*(1-t)**5.5)+.012
    def S_(a,t,k=0.): b=courbe*h*max(0,t-.35)**2*1.9; q=R(t)+k; return p+V((q*cos(a)+b*cos(dir_),q*sin(a)+b*sin(dir_),h*(t-.32*abs(courbe)*max(0,t-.35)**2)))
    for j in range(rangs):
        t0=j/rangs; t1=min(1.,(j+1.42)/rangs); n=max(6,int(round(tau*R(t0)/.205)))
        for i in range(n):
            a=tau*(i+.5*(j%2))/n+U(-.01,.01); d=pi/n*.95; q=len(vs); jt=U(-.004,.010)
            for t,e,k in((t0-.018*(8/rangs if rangs>8 else 1),.42,.042),(t0+.10/rangs,.95,.046),((t0+t1)/2,1.,.024),(t1,1.,.002)): vs+=[S_(a-d*e,t,k+jt),S_(a,t-(.006 if e<.5 else 0),k+jt+.008),S_(a+d*e,t,k+jt)]
            fs+=[(q+3*s+u,q+3*s+u+1,q+3*s+u+4,q+3*s+u+3) for s in range(3) for u in(0,1)]
    m=20; dv=[S_(tau*i/m,j/14,-.012) for j in range(15) for i in range(m)]; O=[objet('ecailles',vs,fs,mat or X.ardoise,False),objet('dessous',dv,[(j*m+i,j*m+(i+1)%m,(j+1)*m+(i+1)%m,(j+1)*m+i) for j in range(14) for i in range(m)]+[tuple(range(m))[::-1]],X.noir,False)]
    if orne:
        O+=[tube('ourlet',[S_(tau*i/40,.0,.03) for i in range(41)],.034,X.dore,res=2),tube('cercle',[S_(tau*i/24,.62,.035) for i in range(25)],.026,X.dore,res=2)]; s=S_(0,1.)-V((R(1),0,0)); u=(S_(0,1.)-S_(0,.93)); 
        O+=[rond('bague',s-V((0,0,.10)),[(.075,0),(.10,.03),(.055,.09),(.085,.15),(.04,.20)],X.dore,12)]; O+=gemme_(s+V((0,0,.12)),.40,X.gemme) if crist else etoile3(s+V((0,0,.30)),.20)
    return O
def etoile3(p,r,a=.6,mat=None):
    """une étoile d'or en volume, debout"""
    p=V(p); P=[(r*(1 if i%2==0 else .42)*sin(pi*i/5),r*(1 if i%2==0 else .42)*cos(pi*i/5)) for i in range(10)]; q=lambda x,y,z:p+V((x*cos(a)-y*sin(a),x*sin(a)+y*cos(a),z)); return [objet('etl',[q(0,-r*.24,0),q(0,r*.24,0)]+[q(x,0,z) for x,z in P],[(0,2+i,2+(i+1)%10) for i in range(10)]+[(1,2+(i+1)%10,2+i) for i in range(10)],mat or X.dore,False)]
def etoile_plate(p,r,a=0,mat=None,n=8,e=.02): P=[(r*(1 if i%2==0 else .40)*sin(pi*i/n),r*(1 if i%2==0 else .40)*cos(pi*i/n)) for i in range(2*n)]; return ici([objet('etp',[(0,0,e)]+[(x,y,e*.4) for x,y in P],[(0,1+(i+1)%(2*n),1+i) for i in range(2*n)],mat or X.dore,False)],p,a)
def gemme_(p,h,mat=None,k=.26,n=6,a=None):
    """un cristal à six pans, pointu aux deux bouts, un peu irrégulier"""
    p=V(p); a=U(0,tau) if a is None else a; vs=[p]+[p+V((h*k*U(.88,1.10)*f*cos(a+tau*i/n),h*k*U(.88,1.10)*f*sin(a+tau*i/n),h*z)) for z,f in((.26,1.),(.62,.93)) for i in range(n)]+[p+V((0,0,h))]
    return [biseaute('gem',vs,[(0,1+(i+1)%n,1+i) for i in range(n)]+[(1+i,1+(i+1)%n,1+n+(i+1)%n,1+n+i) for i in range(n)]+[(1+n+i,1+n+(i+1)%n,1+2*n) for i in range(n)],mat or X.gemme,h*.008)]
def grappe(p,h=.7,n=5,mat=None,roche=True):
    """des cristaux qui poussent du sol, penchés en éventail"""
    O=gemme_((0,0,-h*.12),h,mat,.17)
    for i in range(n-1): a=tau*i/(n-1)+U(-.3,.3); O+=ici(penche(gemme_((0,0,-h*.14),h*U(.45,.78),mat,.18),(0,0,0),'Y',U(.35,.70)),(.10*h*cos(a),.10*h*sin(a),0),a)
    return ici(O+([roc((.30*h*cos(b),.30*h*sin(b),.03),(.20*h,.17*h,.13*h),2600+int(b*9)) for b in(.4,1.9,3.3,4.9)] if roche else []),p)
def sphere_armillaire(p,r,a=0):
    """trois cercles d'or autour d'un cristal qui flotte"""
    O=gemme_((0,0,-r*.62),r*1.24,X.gemme,.27)
    for ax,g,k in(('X',.30,1.),('Y',.95,.90),('X',-1.05,.80)): O+=penche([anneau('arm',(0,0,-.022),r*k-.035,r*k,.044,X.dore,40)]+([o for i in range(12) for o in spheres([(r*k*cos(tau*i/12),r*k*sin(tau*i/12),0)],.026,X.dore)] if k==1. else []),(0,0,0),ax,g)
    return ici(O,p,a)
# ---- murs ronds, ouvertures
def fenetre_m(l=.26,h=.72,p=(0,0,0),a=0,lumiere=True):
    """une lancette : ogive, vitrail doré allumé, meneau, appui"""
    z=h-l*.95; P=[(-l/2,0),(l/2,0),(l/2,z)]+[(l/2-l*(1-cos(q)),z+l*sin(q)) for q in np.linspace(.2,pi/3,5)]+[(-(l/2-l*(1-cos(q))),z+l*sin(q)) for q in np.linspace(pi/3,.2,5)[1:]]+[(-l/2,z)]
    O=[objet('vit',[(x,-.02,y) for x,y in P],[tuple(range(len(P)))],X.vitre if lumiere else X.nuit,False),tube('enc',[(x,-.035,y) for x,y in P[2:]+[P[0]]][:0] or [(P[1][0],-.03,P[1][1])]+[(x,-.03,y) for x,y in P[2:]]+[(P[0][0],-.03,P[0][1])],.040,X.blanc,res=2),tube('men',[(0,-.032,0),(0,-.032,h*.97)],.013,X.dore,res=1),tube('men',[(-l/2,-.032,h*.46),(l/2,-.032,h*.46)],.013,X.dore,res=1),boite('app',-l/2-.09,l/2+.09,-.11,.02,-.09,-.01,X.blanc,.02)]
    return ici(O,p,a)
def porte_m(l,h,p=(0,0,0),a=0):
    """la porte en ogive : claveaux, vantaux sombres étoilés, linteau à gemme"""
    z=h-l*.80; Q=lambda k:[(-l/2*k,0),(-l/2*k,z)]+[(-(l/2*k-l*k*(1-cos(q))),z+l*k*sin(q)) for q in np.linspace(.18,pi/3,6)]+[(l/2*k-l*k*(1-cos(q)),z+l*k*sin(q)) for q in np.linspace(pi/3,.18,6)[1:]]+[(l/2*k,z),(l/2*k,0)]
    O=[objet('vtx',[(x,-.03,y) for x,y in Q(1.)],[tuple(range(len(Q(1.))))],X.planche,False),boite('fen',-.012,.012,-.05,-.02,0,h*.98,X.noir,0),tube('enp',[(x,-.05,y) for x,y in Q(1.10)],.075,X.claveau,res=3),tube('end',[(x,-.085,y) for x,y in Q(1.015)],.026,X.dore,res=2)]+[boite('pn',s*l*.25-l*.21,s*l*.25+l*.21,-.055,-.03,h*q,h*q+.05,X.dore,.006) for s in(-1,1) for q in(.16,.48)]+spheres([(s*l*.08,-.07,h*.36) for s in(-1,1)],.035,X.dore)
    e=etoile3((0,-.13,h+.10),.20,0); return ici(O+e,p,a)
def tour_ronde(p,r,h,toit=1.9,courbe=.35,dir_=0.,etages=(.42,),ban=(-G,0.),fen=6,evase_=.16,crist=False,garde_=True,talus_=.14,dec=0.,lum=True):
    """la tour des mages : fût qui s'affine, cordons, couronne évasée sur consoles, lancettes allumées, toit-chapeau"""
    k=.86; rz=lambda z:r*(1-(1-k)*z/h); O=[rond('fut',(0,0,0),[(r+talus_,0),(r+talus_*.9,.20),(r+.02,.52)]+[(rz(z),z) for z in np.linspace(.54,h,8)],X.murr,40)]
    for q in etages: z=h*q; O+=[rond('cord',(0,0,z),[(rz(z)-.02,-.08),(rz(z)+.065,-.03),(rz(z)+.065,.04),(rz(z)-.02,.08)],X.blanc,40)]
    R=rz(h)+evase_+.10; O+=[amas('cons',[(((rz(h)+.08)*cos(b),(rz(h)+.08)*sin(b),h-.13),(.13,.045,.13),b) for b in np.linspace(0,tau,max(10,int(R*15))+1)[:-1]],X.blanc,.02),rond('cour',(0,0,h),[(rz(h)-.05,-.05),(R-.04,0),(R,.06),(R,.52),(R-.05,.56),(R-.18,.56)],X.murr,40),rond('frm',(0,0,h+.14),[(R+.002,0),(R+.018,.005),(R+.018,.215),(R+.002,.22)],X.drap,40),rond('fil',(0,0,h+.10),[(R,0),(R+.030,.0),(R+.030,.045),(R,.045)],X.dore,40),rond('fil',(0,0,h+.35),[(R,0),(R+.030,.0),(R+.030,.045),(R,.045)],X.dore,40)]
    n=max(8,int(R*9)); O+=[o for i in range(n) for o in etoile_plate((0,0,0),.075,0,X.dore,5,.02) and ici(penche(etoile_plate((0,0,0),.072,0,X.dore,5,.02),(0,0,0),'X',G),((R+.018)*cos(tau*i/n),(R+.018)*sin(tau*i/n),h+.245),tau*i/n+G)]
    # l'étage ajouré sous le toit
    z=h+.54; e=.62; O+=[cyl('coeur',(0,0,z-.05),R*.74,R*.74,e+.1,X.vitre if lum else X.nuit,24)]+[cyl('clt',(R*.86*cos(b),R*.86*sin(b),z),.055,.050,e,X.blanc,10) for b in np.linspace(0,tau,max(8,int(R*9))+1)[:-1]]+[rond('entb',(0,0,z+e),[(R*.60,0),(R*.99,0),(R*1.03,.05),(R*1.03,.12),(R*.6,.13)],X.blanc,40)]+fleche_toit((0,0,z+e+.10),R*1.20,toit,None,courbe,dir_,crist=crist)
    for b in ban: O+=ici(fanion(r*.60,min(1.7,h*.42)),(rz(h)*cos(b)*1.03,rz(h)*sin(b)*1.03,h-.22),b+G)
    for i in range(fen):
        b=tau*i/fen+dec
        if any(abs(((b-q+pi)%tau)-pi)<.30 for q in ban): continue
        for q in(.20,.62) if h>3 else(.30,): zz=h*q; O+=fenetre_m(.20,.56,(rz(zz)*cos(b),rz(zz)*sin(b),zz),b+G,lum)
    return ici(O,p)
def corps_m(x0,x1,y0,y1,z0,h,pignon=1.05,ax='y',fr=True,orne=True):
    """un corps de logis pâle : cordon, frise bleue étoilée, toit raide d'écailles violettes, crête d'or"""
    O=[boite('cps',x0,x1,y0,y1,z0,z0+h,X.mur,.03),boite('cpp',x0-.07,x1+.07,y0-.07,y1+.07,z0,z0+.26,X.mur2,.03),boite('cpc',x0-.08,x1+.08,y0-.08,y1+.08,z0+h-.06,z0+h+.06,X.blanc,.025)]
    if fr: O+=[boite('cpf',x0-.03,x1+.03,y0-.03,y1+.03,z0+h-.32,z0+h-.10,X.drap,0),boite('cpg',x0-.05,x1+.05,y0-.05,y1+.05,z0+h-.36,z0+h-.315,X.dore,.008)]
    d=.20; z=z0+h+.05
    if ax=='y':   # faîte le long de Y, pignons devant et derrière
        cx=(x0+x1)/2; w=(x1-x0)/2; zp=z+pignon; k=pignon/w
        O+=[biseaute('pig',[(x0,y,z-.05),(x1,y,z-.05),(cx,y,zp-.06),(x0,y+.12,z-.05),(x1,y+.12,z-.05),(cx,y+.12,zp-.06)],[(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)],X.mur,.01) for y in(y0,y1-.12)]
        O+=pan_tuiles((x1+d,y0-d,z-d*k),(x1+d,y1+d,z-d*k),(cx,y1+d,zp),(cx,y0-d,zp),.175,.27)+pan_tuiles((x0-d,y1+d,z-d*k),(x0-d,y0-d,z-d*k),(cx,y0-d,zp),(cx,y1+d,zp),.175,.27)+[tube('fai',[(cx,y0-d-.05,zp+.05),(cx,y1+d+.05,zp+.05)],.050,X.dore,res=2)]
        for y in(y0-d,y1+d): O+=[tube('riv',[(x0-d-.02,y,z-d*k),(cx,y,zp+.03),(x1+d+.02,y,z-d*k)],.052,X.blanc,res=2)]+(etoile3((cx,y,zp+.26),.17,0) if orne else [])
        O+=[tube('cret',[(cx,y,zp+.05),(cx,y,zp+.22)],.018,X.dore,res=1) for y in np.linspace(y0+.1,y1-.1,max(3,int((y1-y0)/.30))) if orne]
        return O
    cx,cy=(x0+x1)/2,(y0+y1)/2; return ici(corps_m(y0-cy,y1-cy,x0-cx,x1-cx,0,h,pignon,'y',fr),(cx,cy,z0),G)
def coupole_m(p,r,h=None,fente=None):
    """le dôme de l'observatoire : écailles violettes, côtes d'or, couronne d'étoiles, lunette par la fente"""
    h=h or r*.95; O=[o for o in coupole((0,0,0),r,h,26,9,8,.01) if not o.name.startswith(('hampe','pommeau','dent'))]+etoile3((0,0,h+.55),.26)
    if fente is not None:
        q=[]; vs=[]; 
        for j in range(12): b=.10+1.05*j/11; vs+=[((r*1.055)*cos(b),s*.20*(1-.25*j/11),h*1.055*sin(b)) for s in(-1,1)]
        q+=[objet('fente',vs,[(2*j,2*j+1,2*j+3,2*j+2) for j in range(11)],X.nuit,False)]+[tube('bf',[(x*1.01,y,z*1.01) for x,y,z in vs[k::2]],.035,X.dore,res=2) for k in(0,1)]
        u=V((cos(.62),0,sin(.62))); c=V((0,0,h*.18)); q+=[tube('lun',[c+u*r*.6,c+u*r*1.25],.135,X.dore,res=4),tube('lun2',[c+u*r*1.20,c+u*r*1.62],.165,X.nuit,res=4),tube('lun3',[c+u*r*1.58,c+u*r*1.68],.190,X.dore,res=4),tube('lun4',[c+u*r*1.675,c+u*r*1.69],.150,X.gemme,res=4)]
        O+=ici(q,(0,0,0),fente)
    return ici(O,p)
# ---- le sol, les jardins
def cercle_runes(p,r,a=0):
    """le cercle d'appel : dalles pâles, anneaux d'or, étoile et runes qui luisent"""
    O=[cyl('cr0',(0,0,.02),r*1.03,r,.035,X.pave2,56),anneau('cr1',(0,0,.05),r*.93,r*.965,.014,X.dore,64),anneau('cr2',(0,0,.05),r*.70,r*.728,.014,X.dore,64),anneau('cr3',(0,0,.05),r*.735,r*.925,.006,X.nuit,64),cyl('cr4',(0,0,.05),r*.69,r*.69,.006,X.nuit,48)]
    for k in(0,1): P=[(r*.68*cos(tau*i*2/5+k*0+G),r*.68*sin(tau*i*2/5+G),.064) for i in range(6)]
    O+=[tube('pen',P,.026,X.runes,res=1)]+[anneau('cr5',(0,0,.057),r*.24,r*.262,.010,X.runes,40)]
    for i in range(14):   # quatorze runes : traits courts, chacune différente
        b=tau*i/14; q=[]
        for _ in range(3): x,y=U(-.055,.055),U(-.07,.07); u,v=U(-.06,.06),U(-.075,.075); q.append(tube('run',[(x,y,0),(u,v,0)],.014,X.runes,res=1))
        q.append(tube('run',[(0,-.075,0),(0,.075,0)],.014,X.runes,res=1)); O+=ici(ici(q,(0,0,0),0,r*.83/1.1),(r*.83*cos(b),r*.83*sin(b),.062),b-G)
    return ici(O,p,a)
def lanterne(p,h=1.25,a=0):
    """un réverbère de bronze dont la flamme est un cristal"""
    return ici([tube('lt',[(0,0,0),(0,0,h*.8),(0,-.04,h),(0,-.20,h*1.04),(0,-.27,h*.97)],.026,X.dore,res=2),rond('ltp',(0,0,0),[(.13,0),(.13,.05),(.07,.09),(.045,.20)],X.blanc,14)]+gemme_((0,-.27,h*.97-.34),.30,X.gemme,.26)+[rond('ltc',(0,-.27,h*.97-.07),[(.10,0),(.03,.07),(.012,.10)],X.dore,12)],p,a)
def pierres_volantes(P): return [o for i,(x,y,z,s) in enumerate(P) for o in [roc((x,y,z),(s,s*.85,s*.70),2700+i,X.brute),tube('ruv',[(x-s*.30,y-s*.82,z+s*.12),(x,y-s*.88,z-s*.12),(x+s*.28,y-s*.82,z+s*.14)],.016,X.runes,res=1)]]
def lavandes(P): return [o for x,y,l in P for o in [houppe([(x+U(-l,l)*.6,y+U(-l,l)*.45,.10+U(0,.05)) for _ in range(4)],[l*.42]*4,X.chene,.05,900,.7,1.1),*[brins(26,l*.55,l*.95,.5,X.sauge,.034,.35,(x,y,.04))]]]
def bouleau(p,h=2.6,g=0):
    """un arbre d'argent : fût blanc, feuillage violet pâle en nuages"""
    q=np.random.default_rng(700+g); O=[tube('bl',[(0,0,0),(.05,.02,h*.4),(-.02,0,h*.78)],lambda u:.075*(1.15-.8*u),X.blanc,res=3)]; C=[(q.uniform(-.34,.34)*h*.42,q.uniform(-.34,.34)*h*.42,h*(.55+.42*q.uniform())) for _ in range(9)]
    for c in C[:5]: O.append(tube('bb',[(0,0,h*.42),(c[0]*.5,c[1]*.5,c[2]*.86),c],lambda u:.030*(1.1-.9*u),X.blanc,res=2))
    return ici(O+[houppe(C,[h*.17*q.uniform(.8,1.2) for _ in C],X.sauge2 if hasattr(X,'sauge2') else X.sauge,.055,1500,.85,1.0)],p)
def bassin_m(p,r=.8): return bassin_rond(r,.36)+eau_ronde((0,0,0),r*.86,.28,.2) and ici(bassin_rond(r,.36)+eau_ronde((0,0,0),r*.86,.28,.2)+gemme_((0,0,.42),.85,X.gemme,.22),p)
def livres(p,n=5,a=0): return ici([boite('lv',-.15+U(-.02,.02),.15,-.10,.10+U(-.02,.02),i*.065,i*.065+.055,(X.drap,X.nuit,X.cuir,X.rouge)[(i+n)%4],.008) for i in range(n)],p,a)
def terrasse(x0,x1,y0,y1,h): return [boite('ter',x0,x1,y0,y1,0,h,X.mur2,.04),boite('tec',x0-.08,x1+.08,y0-.08,y1+.08,h-.09,h+.05,X.blanc,.03)]
def centre_ville():
    """la citadelle des étoiles : la haute tour, l'observatoire, la grande salle, la place au cercle de runes"""
    graine(611); H=.95; O=terre_battue(autour(6.5,6.5,.45,31),.72)
    O+=terrasse(-4.1,4.1,-1.15,4.2,H)+[cyl('avc',(0,-1.05,0),1.95,1.90,H,X.murr2,40),rond('avb',(0,-1.05,H-.09),[(1.92,0),(2.0,0),(2.0,.155),(1.8,.155)],X.blanc,48)]
    # la grande salle et son portail
    O+=corps_m(-1.55,1.55,-.55,3.35,H,2.55,1.75)+porte_m(1.15,2.05,(0,-.56,H))
    O+=[o for x in(-1.08,1.08) for o in fenetre_m(.30,1.15,(x,-.56,H+.85))]+ici(rosace_m(.40),(0,-.62,H+3.00))
    O+=[o for y in(.35,1.25,2.15) for o in fenetre_m(.28,1.05,(1.56,y,H+.80),G)]+[o for x in(-1.42,1.42) for o in ici(fanion(.34,1.35),(x,-.60,H+2.35))]
    # la haute tour, derrière à gauche ; l'observatoire à droite ; deux tourelles devant
    O+=tour_ronde((-2.65,2.15,H),1.12,5.0,4.1,.42,2.5,(.30,.66),(-G,0.),6,.20,True,dec=.52)
    O+=[rond('obf',(2.85,1.75,H),[(1.22,0),(1.18,.3),(1.12,2.1)],X.murr,40),rond('obc',(2.85,1.75,H+2.05),[(1.10,0),(1.26,.06),(1.26,.18),(1.10,.22)],X.blanc,40),rond('obd',(2.85,1.75,H+1.72),[(1.135,0),(1.15,.0),(1.15,.22),(1.13,.22)],X.drap,40),rond('obe',(2.85,1.75,H+1.67),[(1.13,0),(1.165,.0),(1.165,.045),(1.13,.045)],X.dore,40)]+coupole_m((2.85,1.75,H+2.22),1.16,1.12,-.55)
    O+=[o for b in(-1.35,-.55,.25) for o in fenetre_m(.24,.85,(2.85+1.17*cos(b),1.75+1.17*sin(b),H+.55),b+G)]
    O+=tour_ronde((-2.95,-1.10,0),.62,2.95,1.95,.45,2.6,(.5,),(-G,),5,.12,dec=.3)+tour_ronde((2.95,-1.10,0),.62,2.95,1.95,.45,1.7,(.5,),(-G,0.),5,.12,dec=.8)
    # les arcades de la terrasse, l'escalier rond, la sphère au-dessus du portail
    O+=balustrade((-2.25,-1.08),(-1.75,-1.08),H+.04)+balustrade((1.75,-1.08),(2.25,-1.08),H+.04)+balustrade((4.02,-.35),(4.02,.55),H+.04)
    for i in range(6): O+=[cyl('mar%d'%i,(0,-1.05-.02,0),1.95+.24*(6-i)*.92,1.95+.24*(6-i)*.92,H*(i+.4)/6.4,X.pave2,48)] if i<5 else []
    O+=sphere_armillaire((0,-1.75,H+4.75),.72)
    # la place
    O+=cercle_runes((0,-4.55,0),1.45,.2)+[o for a in(.55,2.59,3.75,5.67) for o in lanterne((1.95*cos(a),-4.55+1.75*sin(a),0),1.35,a-G)]
    O+=dallage(lambda x,y:0 if math.hypot(x,y+4.55)<1.55 else (.95 if math.hypot(x,(y+4.55)*1.05)<2.35 else (.9 if abs(x)<1.1 and y<-4.5 else (.55 if abs(x)<4.4 and -3.3<y<-1.2 else (.6 if 4.2<x<5.2 and -2.4<y<2.5 else 0)))),-4.6,5.4,-6.4,2.8,.40,X.pave)
    O+=bassin_m((-3.85,-3.45,0),.78)+grappe((3.75,-3.55,0),1.35,7)+grappe((5.15,3.15,0),1.0,5,X.gemmev)+grappe((-5.35,.35,0),.85,5,X.gemmev)+pierres_volantes([(3.05,-4.05,1.05,.27),(4.55,-3.15,1.45,.23),(4.05,-4.05,1.75,.17)])
    for x,y,a in((-1.75,-5.95,.1),(1.75,-5.95,-.1)): O+=etendard((x,y,0),a,1.65,.48)
    # le jardin des simples, la table d'étude
    O+=table(1.35,(4.75,-1.15,0),G,2)+livres((4.70,-1.55,.51),4,.3)+livres((4.80,-.75,.51),3,-.4)+ici(auvent(1.7,1.05,1.20,1.62,7),(4.14,.95,0),G)+caisse((4.55,.45,0),.38,.2,3)+jarre((4.55,1.35,0),.50,X.drap)+jarre((4.85,1.15,0),.38,X.blanc)
    O+=lavandes([(-4.75,-1.35,.42),(-4.95,-.55,.38),(-4.55,-2.35,.36),(-2.35,-5.45,.38),(2.35,-5.45,.38),(4.85,-4.65,.40),(5.65,-2.35,.36),(5.55,1.75,.40),(-5.45,2.05,.42),(-3.35,-5.05,.32)])+[o for x,y,h,g in((-4.95,3.35,2.9,1),(-3.65,4.95,3.2,2),(-.85,5.05,3.0,3),(2.05,4.95,3.1,4),(4.35,4.45,2.7,5),(-5.65,-1.95,2.1,6)) for o in bouleau((x,y,0),h,g)]
    O+=[o for x,y,l,f in((-5.0,1.25,.46,'blanc'),(3.35,4.85,.44,'bleu'),(5.65,-.55,.38,'blanc'),(5.95,-3.55,.34,None),(-5.15,-3.55,.42,'blanc')) for o in buisson_((x,y,0),l,f)]
    O+=drapeau((1.62,3.40,H+2.6),2.6,1.15,.50,-TOUR+.12)
    return O+verdure(bord(5.95,5.95,95,.88,1.07,lambda x,y:abs(x)<1.5 and y<-3,31),.09,.22)
def rosace_m(r):
    """la rose : vitrail allumé, huit pétales d'or"""
    O=[penche([cyl('rs',(0,0,0),r,r,.02,X.vitre,32),anneau('rc',(0,0,0),r*.96,r*1.20,.09,X.blanc,40),anneau('rd',(0,0,.02),r*.90,r*.98,.05,X.dore,40)]+[tube('rp',[(0,0,.03),(r*.93*cos(tau*i/8),r*.93*sin(tau*i/8),.03)],.016,X.dore,res=1) for i in range(8)]+[anneau('ri',(0,0,.02),r*.34,r*.40,.03,X.dore,24)],(0,0,0),'X',G)]; return O[0]
PLANS_MAGES={'centre-ville':(centre_ville,17.4,19.4,7.6,12.6)}
