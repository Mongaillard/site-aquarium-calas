# nature.py <lot> <k/n> [ech] : arbres, rochers, plantes, or et baies, une image par pièce avec son ombre
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from studio import *; import pieces, json
vide(); X=matieres_decor(); pieces.X=X
def F(nom,a,b,c,tr=.42): m=m_feuille(nom,a,b,c); translucide(m,tr); return m
X.pin=F('pin',(.018,.058,.018),(.048,.122,.036),(.120,.225,.066)); X.cedre=F('cedre',(.022,.066,.016),(.062,.145,.034),(.150,.260,.066)); X.chene=F('chene',(.022,.055,.008),(.065,.135,.022),(.17,.25,.05)); X.olive=F('olivier',(.045,.080,.026),(.115,.170,.058),(.235,.300,.120)); X.cypres=F('cypres',(.010,.045,.012),(.030,.095,.024),(.085,.18,.045)); X.saule=F('saule',(.05,.09,.012),(.12,.185,.028),(.25,.31,.07))
X.vert=F('vert',(.070,.125,.018),(.140,.215,.032),(.26,.34,.065)); X.sec=F('sec',(.24,.17,.045),(.42,.31,.095),(.60,.48,.18)); X.jonc=F('jonc',(.05,.085,.015),(.12,.16,.032),(.27,.28,.07)); X.fouge=F('fouge',(.050,.120,.016),(.110,.205,.030),(.21,.32,.055)); X.aga=F('agave',(.045,.095,.075),(.105,.19,.145),(.22,.31,.23),.15); X.nenu=F('nenu',(.05,.12,.018),(.11,.215,.035),(.21,.31,.06),.1)
X.roche=m_roche('roche',(.285,.245,.195)); X.nue=m_roche('nue',(.30,.26,.205),part=0); [clair(m_) for m_ in(X.sec,X.jonc,X.fouge)]; X.brin=clair(F('brin',(.070,.130,.018),(.140,.220,.032),(.26,.35,.065)),.6); X.filon=m_filon('filon',(.200,.140,.090)); X.epi=m_uni('epi',(.11,.045,.015),.9); X.plume=F('plume',(.55,.45,.28),(.72,.61,.42),(.86,.77,.58)); X.pepite=m_uni('pepite',(1.0,.53,.02),.34,.78,.10); X.quartz=m_uni('quartz',(.55,.47,.36),.75,0,.3,5)
FL={k:m_uni('fl'+k,c,.6,0,.12) for k,c in(('bleu',(.10,.20,.75)),('jaune',(.90,.52,.03)),('rose',(.80,.14,.36)),('blanc',(.88,.86,.80)),('coeur',(.75,.42,.04)),('rouge',(.62,.02,.02)),('myrt',(.06,.08,.36)))}
U=lambda a,b: float(pieces.rng.uniform(a,b))
def graine(g): pieces.rng=np.random.default_rng(g)
def pierre(p,r,g,mousse=True,plat=1.0):
    o=rocher(g,X,r); me=o.data; a=U(0,tau); R=M.Rotation(a,3,'Z')
    for v in me.vertices: c=R@v.co; v.co=V((c.x+p[0],c.y+p[1],c.z*plat+p[2]+r*.34*plat))
    
    if not mousse: me.materials.clear(); me.materials.append(X.nue)
    return o
def brins(n,r,h,ouv,mat,l=.022,courbe=.6,p=(0,0,0)):
    """une gerbe : n feuilles longues qui s'ouvrent"""
    vs=[];fs=[]
    for i in range(n):
        a=U(0,tau); d=V((cos(a),sin(a),0)); b=V(p)+d*U(0,r); w=V((-d.y,d.x,0))*l*U(.7,1.25); H=h*U(.55,1.08); o=ouv*U(.35,1.1); k=len(vs)
        for j in range(5): s=j/4; q=b+d*(o*H*(s**(1+courbe)))+V((0,0,H*(s-.28*o*s**3))); e=(1-s)**.7 if j<4 else 0; vs+=[q-w*e,q+w*e]
        fs+=[(k+2*j,k+2*j+1,k+2*j+3,k+2*j+2) for j in range(4)]
    return objet('brins',vs,fs,mat,False)
def pied(X,r=.45,n=16):   # herbes et cailloux au pied d'un arbre
    O=[]
    for i in range(n): a=U(0,tau); R=r*U(.35,1.15); O.append(brins(6,.06,U(.12,.24),.8,X.brin,.013,p=(R*cos(a),R*sin(a),0)))
    for i in range(3): a=U(0,tau); O.append(pierre((r*.9*cos(a),r*.9*sin(a),0),U(.05,.11),int(U(0,99)),False))
    return O
def racines(X,r=.2,n=5): return [tube('rac',[V((.05*cos(a),.05*sin(a),r*1.1)),V((r*1.0*cos(a),r*1.0*sin(a),r*.45)),V((r*2.1*cos(a+.2),r*2.1*sin(a+.2),-.04))],lambda s:r*.42*(1-s*.75),X.ecorce,res=3) for a in [tau*i/n+U(-.3,.3) for i in range(n)]]
def branche(a,b,r): m=(V(a)+V(b))/2+V((U(-.12,.12),U(-.12,.12),U(-.05,.12))); return tube('br',[V(a),m,V(b)],lambda s:r*(1-s*.6),X.ecorce,res=3)
def arbre3(genre,g):
    graine(g*31+7); O=[]; P=[(0,0,0)]
    if genre=='cypres':
        h=U(4.7,5.3); O=[tube('t',[(0,0,0),(0,0,h*.5)],lambda s:.12*(1-.5*s),X.ecorce,res=3)]; k=22; c=[(U(-.06,.06),U(-.06,.06),h*(.09+.88*j/(k-1))) for j in range(k)]; r=[.60*max(.05,sin(pi*min(1,(.16+.84*j/(k-1)))**.82))**.75+.05 for j in range(k)]; O.append(houppe(c,r,X.cypres,.050,1500,1.0,.9)); pr=.34
    elif genre=='sapin':
        h=U(4.9,5.4); O=[tube('t',[(0,0,0),(0,0,h*.97)],lambda s:.15*(1-.93*s),X.ecorce,res=3)]; c=[];r=[]; E_=9
        for j in range(E_):   # étages de branches qui s'affaissent vers le bout
            s=j/(E_-1); z=h*(.19+.77*s); R=1.22*(1-s)**.92+.06; m=max(3,int(11*(1-s)+3))
            for i in range(m):
                a=tau*i/m+j*.9+U(-.22,.22); lg=R*U(.82,1.12)
                for w in(.30,.58,.86): c.append((lg*w*cos(a),lg*w*sin(a),z-.30*lg*w*w)); r.append((.23-.10*w)*(.45+.65*(1-s)))
        c.append((0,0,h*.985)); r.append(.07); O.append(houppe(c,r,X.pin,.042,2600,.55,.7)); pr=.40
    elif genre=='olivier':
        O=[tube('t',[(0,0,0),(.10,.04,.55),(-.04,.10,1.15),(-.25,.12,1.75)],lambda s:.23*(1-.62*s),X.ecorce,res=4),tube('t2',[(.06,.03,.6),(.34,-.02,1.1),(.62,.02,1.8)],lambda s:.15*(1-.6*s),X.ecorce,res=4)]+racines(X,.20); c=[(-.45,.15,2.35),(.05,.05,2.75),(.62,.05,2.35),(-.95,-.1,2.0),(.25,-.45,2.1),(1.0,.15,2.0),(-.2,.6,2.3),(.35,.5,2.5),(-.4,-.45,2.0)]; c=[tuple(v+U(-.1,.1) for v in p) for p in c]; O+=[branche((.0,.05,1.2) if p[0]<.2 else (.4,0,1.3),(p[0]*.8,p[1]*.8,p[2]-.15),.05) for p in c[:7]]; O.append(houppe(c,[U(.50,.68) for _ in c],X.olive,.050,2100,.74,1.1)); pr=.42
    elif genre=='parasol':
        h=U(3.0,3.3); O=[tube('t',[(0,0,0),(.16,.05,h*.35),(-.05,.05,h*.68),(.02,0,h*.92)],lambda s:.17*(1-.5*s),X.ecorce,res=4)]+racines(X,.17); c=[];r=[]
        for i in range(15): a=tau*i*.382; R=1.32*(i/14)**.55; c.append((R*cos(a),R*sin(a),h+.42-.26*(R/1.32)**2+U(-.07,.07))); r.append(U(.44,.60))
        O+=[branche((0,.02,h*.70),(q[0]*.8,q[1]*.8,q[2]-.14),.055) for q in c[4:]]; O.append(houppe(c,r,X.cedre,.048,2100,.50,1.1)); pr=.40
    elif genre=='saule':
        h=2.5; O=[tube('t',[(0,0,0),(-.10,.03,.8),(.08,0,1.6),(.05,0,h)],lambda s:.21*(1-.5*s),X.ecorce,res=4)]+racines(X,.19); c=[];r=[]
        for i in range(9): a=tau*i*.382; R=.75*(i/8)**.6; c.append((R*cos(a),R*sin(a),h+.65-.35*R+U(-.08,.08))); r.append(U(.40,.52))
        O+=[branche((.05,0,1.7),(q[0]*.85,q[1]*.85,q[2]-.1),.05) for q in c]; O.append(houppe(c,r,X.saule,.050,1400,.7,1.0)); vs=[];fs=[]
        for i in range(330):   # rameaux tombants
            a=U(0,tau); R=U(.55,1.25); z0=h+.75-.40*R; lg=U(.9,1.9)*(.6+.4*R); 
            for j in range(int(lg/.07)):
                s=j*.07; p=V((cos(a)*(R+.10*sin(s*2)),sin(a)*(R+.10*sin(s*2)),max(.25,z0-s))); d=V((U(-1,1),U(-1,1),-.9)).normalized()*U(.06,.10); w=V((-sin(a),cos(a),0))*.026; k=len(vs); vs+=[p-w,p+w,p+d*2]; fs.append((k,k+1,k+2))
        O.append(objet('ram',vs,fs,X.saule,False)); pr=.45
    else:   # chêne
        h=1.65; O=[tube('t',[(0,0,0),(.06,.03,.7),(0,0,h)],lambda s:.25*(1-.4*s),X.ecorce,res=4)]+racines(X,.22); c=[(0,0,h+1.35)];r=[.86]
        for i in range(16): a=tau*i*.382; R=1.30*((i+1)/16)**.55; c.append((R*cos(a),R*sin(a),h+1.02-.78*(R/1.30)**2+U(-.14,.18))); r.append(U(.50,.74))
        O+=[branche((0,0,h*.75),(q[0]*.75,q[1]*.75,q[2]-.2),.07) for q in c[3:11]]; O.append(houppe(c,r,X.chene,.055,1700,.82,1.15)); pr=.46
    return O+pied(X,pr)
def fleurs(k,centres,r,mat,taille=.050):   # corolles à cinq pétales tournées vers le ciel
    vs=[];fs=[];vc=[];fc=[]
    for i in range(k):
        c=centres[int(U(0,len(centres)))]; a=U(0,tau); b=U(.15,1.0); p=V((c[0]+r*cos(a)*(1-b*b)**.5*1.02,c[1]+r*sin(a)*(1-b*b)**.5*1.02,c[2]+r*b*.92+.02)); n=(V((cos(a)*.6,sin(a)*.6-.35,b+.5))).normalized(); t=n.cross(V((0,0,1.01))).normalized(); w=n.cross(t); T=taille*U(.8,1.2)
        for j in range(5): q=tau*j/5+a; d=t*cos(q)+w*sin(q); e=t*-sin(q)+w*cos(q); m0=len(vs); vs+=[p,p+d*T*.6+e*T*.42,p+d*T*1.1,p+d*T*.6-e*T*.42]; fs.append((m0,m0+1,m0+2,m0+3))
        m0=len(vc); vc+=[p+n*.008+(t*cos(tau*j/5)+w*sin(tau*j/5))*T*.30 for j in range(5)]; fc.append(tuple(range(m0,m0+5)))
    return [objet('petales',vs,fs,mat,False),objet('coeurs',vc,fc,FL['coeur'] if mat is not FL['jaune'] else X.epi,False)]
def buis(l,mat,n=640,t=.062,h=1.0):
    c=[(0,0,l*.42*h)]+[(l*.5*cos(tau*i/6+.4)*U(.7,1.1),l*.42*sin(tau*i/6+.4),l*.28*h*U(.8,1.25)) for i in range(6)]; r=[l*.40]+[l*U(.27,.34) for _ in range(6)]; return c,r,[houppe(c,r,mat,t*.68,n/(l*l)*2.0,.85,1.0)]
def spheres(P,r,mat,n=1):
    O=[]
    for p in P: bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=n,radius=r*U(.8,1.15)); me=bpy.data.meshes.new('s'); [setattr(v,'co',v.co+V(p)) for v in bm.verts]; bm.to_mesh(me); bm.free(); me.materials.append(mat); [setattr(f,'use_smooth',True) for f in me.polygons]; o=bpy.data.objects.new('s',me); bpy.context.collection.objects.link(o); O.append(o)
    return O
def piece(classe,g):
    graine(hash_(classe)+g*13)
    if classe=='galet': return [pierre((0,0,0),(.09,.13,.17,.11,.15,.08,.12,.19)[g],200+g,False,.8)]+([pierre((.17,-.05,0),.07,220+g,False)] if g in(2,5,7) else [])
    if classe=='roche': r=(.26,.34,.45,.30,.52,.38,.24,.42)[g]; return [pierre((0,0,0),r,300+g)]+([pierre((r*1.05,-r*.35,0),r*.45,320+g)] if g%2 else [])+[brins(7,.05,.2,.8,X.brin,.014,p=(-r*.95,-r*.4,0))]
    if classe=='amas': n=(3,4,3,5,4)[g]; S_=(1.0,.85,1.15,.95,.75)[g]; P=[(0,.15,.72),(.78,-.10,.50),(-.72,-.05,.44),(.28,-.55,.30),(-.35,-.58,.24)][:n]; return [pierre((x*S_,y*S_,0),r*S_*U(.88,1.1),340+g*7+i,True,(1.25 if i==0 else 1.0)) for i,(x,y,r) in enumerate(P)]+[brins(9,.08,.32,.8,X.brin,.016,p=(U(-.9,.9)*S_,-.62*S_,0)) for _ in range(3)]
    if classe=='roseau':
        O=[brins(26,.20,1.25,.45,X.jonc,.022,.9)]; 
        for i in range((5,3,7)[g]): a=U(0,tau); b=V((cos(a),sin(a),0))*U(.02,.18); H=U(1.15,1.65); q=b*1.8+V((0,0,H)); O+=[tube('tige',[b,q],.011,X.jonc,res=2),tube('epi',[q-V((0,0,.02)),q+V((0,0,.22))],.034,X.epi,res=3)]
        return O
    if classe=='touffe': return [brins((14,20,26,16,22,12)[g],.10,(.55,.70,.85,.45,.62,.40)[g],.85,X.sec,.016,.9)]
    if classe=='herbe': return [brins((16,24,30,18,26,34,20,14)[g],.12,(.42,.55,.68,.36,.50,.60,.75,.32)[g],.85,X.brin,.020,.8)]
    if classe=='pampa':
        O=[brins(44,.14,.85,.95,X.jonc,.016,.8)]
        for i in range((7,5)[g]): a=U(0,tau); b=V((cos(a),sin(a),0))*.06; H=U(1.05,1.45); d=V((cos(a)*.16,sin(a)*.16,H)); O+=[tube('tige',[b,b+d],.009,X.sec,res=2),feuillage([tuple(b+d+V((cos(a)*.02*j,sin(a)*.02*j,.055*j-.05))) for j in range(6)],[.055-.004*abs(j-2) for j in range(6)],9000,.030,X.plume,'pl',1.6,.3)]
        return O
    if classe=='buisson': l=(.62,.78,.70,.86,.58,.74,.66,.82)[g]; m=(X.chene,X.vert,X.olive,X.pin,X.vert,X.chene,X.cypres,X.olive)[g]; c,r,O=buis(l,m); return O+([pierre((l*.55,-l*.45,0),.13,500+g)] if g%3==0 else [])
    if classe.startswith('fleur'):
        co=FL[classe[5:].lower()]; l=(.36,.30,.42)[g]; c,r,O=buis(l,X.vert,300,.045,.8); return O+fleurs((16,12,22)[g],c,l*.40,co)
    if classe=='massif':   # buissons fleuris, plus hauts
        co=(FL['blanc'],FL['rose'],FL['bleu'],FL['jaune'])[g]; l=.72; c,r,O=buis(l,(X.chene,X.vert,X.pin,X.chene)[g]); return O+fleurs(46,c,l*.37,co,.055)
    if classe=='fougere':
        vs=[];fs=[]
        for i in range((13,10)[g]):
            a=tau*i/(13,10)[g]+U(-.2,.2); d=V((cos(a),sin(a),0)); w=V((-d.y,d.x,0)); H=U(.60,.85)
            for j in range(1,17):
                s=j/16; p=d*(H*s*.95)+V((0,0,H*(1.05*s-.95*s*s)+.05)); e=.17*H/.7*(1-s)**.8+.012; 
                for q in(-1,1): k=len(vs); vs+=[p-d*.016,p+d*.016,p+w*q*e+d*.05-V((0,0,.03))]; fs.append((k,k+1,k+2))
        return [objet('foug',vs,fs,X.fouge,False)]
    if classe=='couvre': c=[(U(-.62,.62),U(-.34,.34),.07) for _ in range(15)]; return [houppe(c,[U(.17,.26) for _ in c],(X.chene,X.vert,X.olive)[g],.040,3000,.5,.8)]+(fleurs(9,c,.18,FL['blanc'],.036) if g==1 else [])
    if classe=='agave':
        vs=[];fs=[]; n=(26,20,30)[g]
        for i in range(n):
            a=tau*i*.382; s0=i/n; d=V((cos(a),sin(a),0)); w=V((-d.y,d.x,0)); l=(.62,.50,.70)[g]*U(.85,1.1); inc=.25+1.0*s0; k=len(vs)
            for j in range(5): s=j/4; p=d*(l*s*cos(inc)+.03)+V((0,0,l*(s*sin(inc)+.10*s*s)+.03)); e=.050*(1-s)**.55*(1+.6*s) if j<4 else .002; vs+=[p-w*e+V((0,0,.018)),p,p+w*e+V((0,0,.018))]
            fs+=[(k+3*j+q,k+3*j+q+1,k+3*j+q+4,k+3*j+q+3) for j in range(4) for q in(0,1)]
        return [objet('aga',vs,fs,X.aga,True),pierre((.32,-.20,0),.12,600+g)]
    if classe=='nenuphar':
        vs=[];fs=[]
        for x,y,r in [((0,0,.27),(.42,.18,.20),(-.36,.24,.22)),((0,0,.25),(-.40,-.12,.19)),((0,0,.22),(.34,-.20,.25),(.05,.42,.18),(-.38,.10,.20))][g]:
            a0=U(0,tau); k=len(vs); vs.append(V((x,y,.012))); m=22; vs+=[V((x+r*cos(a0+.22+(tau-.44)*i/m),y+r*sin(a0+.22+(tau-.44)*i/m),.022)) for i in range(m+1)]; fs+=[(k,k+1+i,k+2+i) for i in range(m)]
        O=[objet('nen',vs,fs,X.nenu,False)]
        if g!=1: O+=fleurs(3,[(.12,.05,.03)],.03,FL['rose' if g==0 else 'blanc'],.10)
        return O
    if classe=='or':
        P=[(0,.14,.50),(.52,.0,.36),(-.52,.03,.38)]; O=[pierre((x*U(.9,1.1),y,0),r*U(.94,1.06),700+g*9+i,False,1.35 if i==0 else 1.1) for i,(x,y,r) in enumerate(P)]
        for o in O: o.data.materials.clear(); o.data.materials.append(X.filon)
        for i,(x,y,z,r) in enumerate([(.20,-.34,0,.21),(-.22,-.36,0,.17),(.62,-.32,0,.14),(-.62,-.30,0,.13),(.27,-.02,.42,.17),(-.28,.0,.46,.15),(.02,-.22,.36,.14),(-.72,.02,.32,.10),(.74,.02,.28,.11),(.02,-.56,0,.10)]):   # pépites à facettes
            if U(0,1)<.9: q=pierre((x+U(-.06,.06),y,z),r*U(.85,1.15),900+g*20+i,False); q.data.materials.clear(); q.data.materials.append(X.pepite); O.append(q)
        return O+[pierre((U(-.9,.9),U(-.62,-.5),0),U(.05,.09),780+i,False) for i in range(4)]
    if classe=='baies':
        l=1.02; c,r,O=buis(l,X.chene,1500,.075,1.05); P=[]
        for i in range(70): k=int(U(0,len(c))); a=U(0,tau); b=U(-.1,1); s=(1-b*b)**.5; P.append((c[k][0]+r[k]*1.02*s*cos(a),c[k][1]+r[k]*1.02*s*sin(a),c[k][2]+r[k]*.87*b))
        P=[p for p in P if p[2]>.08]; return O+spheres(P[:46],.045,FL['rouge'])+spheres(P[46:],.038,FL['myrt'])+[pierre((.62,-.40,0),.13,800+g),brins(8,.06,.26,.8,X.brin,.014,p=(-.60,-.35,0))]
def hash_(t): return sum((i+1)*ord(c)*7 for i,c in enumerate(t))
LOTS={'arbres':[(e,g,300,300,104,232) for g in range(2) for e in('cypres','sapin','olivier','parasol','saule','chene')],
 'decor':[('galet',i) for i in range(8)]+[('roche',i) for i in range(8)]+[('amas',i) for i in range(5)]+[('roseau',i) for i in range(3)]+[('touffe',i) for i in range(6)]+[('herbe',i) for i in range(8)]+[('pampa',i) for i in range(2)]+[('buisson',i) for i in range(8)]+[('massif',i) for i in range(4)]+[(f'fleur{c}',i) for c in('Bleu','Jaune','Rose','Blanc') for i in range(3)]+[('fougere',i) for i in range(2)]+[('couvre',i) for i in range(3)]+[('agave',i) for i in range(3)]+[('nenuphar',i) for i in range(3)],
 'filons':[('or',i) for i in range(4)]+[('baies',i) for i in range(4)]}
if __name__=='__main__':
    lot=sys.argv[1]; k,n=map(int,sys.argv[2].split('/')); ECH=int(sys.argv[3]) if len(sys.argv)>3 else 48; seul=sys.argv[4].split(',') if len(sys.argv)>4 else None
    sc=eclaire(ECH,1); os.makedirs(f'{S}/sortie/{lot}',exist_ok=True); cap=capteur(sc); sc.cycles.use_denoising=False
    ANC=lambda q: q[2:] if len(q)>2 else {'or':(180,130,78,104),'baies':(170,130,72,104),'amas':(260,200,110,150),'pampa':(140,130,60,108),'roseau':(140,150,56,130)}.get(q[0],(150,110,62,84))
    if k==0:
        f=f'{S}/sortie/ancres.json'; A=json.load(open(f)) if os.path.exists(f) else {}; A.update({f'{lot}/{q[0]}-{q[1]}':ANC(q)[2:] for q in LOTS[lot]}); json.dump(A,open(f,'w'))
    for i,q in enumerate(LOTS[lot]):
        if i%n!=k or (seul and q[0] not in seul): continue
        avant=set(bpy.data.objects); O=arbre3(q[0],q[1]) if lot=='arbres' else piece(q[0],q[1])
        if lot=='arbres' and q[1]:   # la seconde silhouette : tournée, plus trapue
            T_=M.Rotation(2.2,4,'Z')@M.Diagonal((1.07,1.07,.90,1))
            for o in O: o.matrix_world=T_@o.matrix_world
        L_,H_,ax,ay=ANC(q)
        cam=camera_jeu(sc,L_,H_,ax,ay); cap.hide_render=q[0]=='nenuphar'; sc.render.filepath=f'{S}/sortie/{lot}/{q[0]}-{q[1]}.png'; bpy.ops.render.render(write_still=True); print('PIECE',q[0],q[1],ax,ay,flush=True)
        for o in set(bpy.data.objects)-avant: bpy.data.objects.remove(o,do_unlink=True)
