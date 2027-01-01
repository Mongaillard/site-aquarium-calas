# coques_nor.py : ce que partagent le port et les navires des Boréens : coque à clins relevée des deux bouts, étraves sculptées, écus, girouette.
# Repère de navires.py : la proue vers -Y, la flottaison à z=0. Le port s'en sert aussi, à son échelle (13 pixels monde par unité).
import navires as NV
from boreens_outils import *
from boreens_outils import _bloc,_ruban
courbe=NV.courbe
def matieres_nor():
    """les bois goudronnés, la laine et le fer du Nord prennent la place des bois et des ors du Sud dans les outils de navires.py"""
    X.bord=m_vieux('bordn',(.185,.105,.056),.24,.40,0,.10,8); X.brai=m_vieux('brain',(.074,.046,.031),.30,.45,0,.08,8); X.pontb=m_vieux('pontn',(.215,.140,.085),.26,.45,0,.16,8); X.clin=m_vieux('clinn',(.125,.072,.041),.24,.45,0,.10,8); X.boisc2=X.pontb
    X.peint=X.bleui; X.peintb=X.creme_; X.dore=X.ferclair; X.blanc=X.boisc2; X.poutre=X.brun; X.cordage=m_uni('cordagen',(.235,.165,.092),.92,0,.30,30); X.filet=m_uni('filetn',(.23,.185,.115),.95,0,.35,20); X.argent=varie(m_uni('argentn',(.44,.47,.47),.32,.45,.30,20),.30); X.liege=m_uni('liegen',(.34,.185,.075),.85); X.oeil=m_uni('oeiln',(.95,.60,.12),.25,.3,.1)
    X.voile=NV.m_toile('voilen',(.66,.575,.43)); X.voileb=NV.m_toile('voilebn',(.012,.060,.315),.30); X.voiler=X.voile; X.laiton=m_uni('laitonn',(.50,.315,.095),.34,1,.30,6); X.nuit=m_uni('nuitn',(.030,.024,.020),.7)
    for m in(X.bord,X.brai,X.pontb,X.clin,X.cordage,X.filet,X.liege,X.nuit,X.argent): veille(m)
    return X
class CoqueN(NV.Coque):
    """une coque du Nord : basse au milieu, les deux bouts très relevés, l'étrave en longue courbe ; bond : la raideur de la remontée, galbe : celle de la quille"""
    def __init__(s,L_,B,H,T,av,ar,fin=2.0,gros=2.2,bond=3.0,galbe=6): super().__init__(L_,B,H,T,av,ar,fin,gros); s.bond,s.galbe=bond,galbe
    def zs(s,t): q=2*t-1; return s.H+(s.av if q>0 else s.ar)*abs(q)**s.bond
    def zk(s,t): q=abs(2*t-1); return -s.T+(s.T+s.zs(t)*.90)*q**s.galbe
def membrure(P,lx,d,mat=None,nom='etrave',fin=.35,pointu=False):
    """une pièce courbe dans le plan YZ : section en amande, de largeur lx(s) et de profondeur d(s) ; le fil du bois suit la courbe"""
    P=[V(p) for p in P]; n=len(P); vs=[];fs=[];fl=[]; K=8; s_=0
    for i,p in enumerate(P):
        u=(P[min(n-1,i+1)]-P[max(0,i-1)]).normalized(); w=V((1,0,0)); k=w.cross(u).normalized(); t=i/(n-1); a,b=lx(t)/2,d(t)/2; s_+=(p-P[i-1]).length if i else 0
        for x,y in((-1,-.45),(-.55,-1),(.55,-1),(1,-.45),(1,.45),(.55,1),(-.55,1),(-1,.45)): vs.append(p+w*(a*x*(fin if abs(y)==1 and pointu else 1))+k*(b*y)); fl.append((s_*2,a*x*2,b*y*2))
    for i in range(n-1): fs+=[(K*i+j,K*i+(j+1)%K,K*i+K+(j+1)%K,K*i+K+j) for j in range(K)]
    fs+=[tuple(range(K-1,-1,-1)),tuple(K*(n-1)+j for j in range(K))]; o=_bloc(nom,vs,fs,fl,[mat or X.bord],lisse=True); o.data.shade_auto_smooth(angle=.7) if hasattr(o.data,'shade_auto_smooth') else None; return [o]
def tresse_c(P,x,l,mat=None,pas=.34,e=None,t0=0.,t1=1.):
    """l'entrelacs à deux brins sculpté sur les deux joues d'une pièce courbe : P, sa ligne ; x(t) : la demi-épaisseur ; l(t) : la largeur"""
    P=[V(p) for p in P]; D=[0]; [D.append(D[-1]+(b-a).length) for a,b in zip(P,P[1:])]; L_=D[-1]; k=max(1,round(L_*(t1-t0)/pas)); m=k*14; O=[]
    def q(s): j=max(i for i in range(len(D)-1) if D[i]<=s+1e-6); f=(s-D[j])/max(1e-6,D[j+1]-D[j]); return P[j].lerp(P[j+1],f),(P[j+1]-P[j]).normalized()
    for c in(-1,1):
        C=[]
        for b in range(2):
            R=[]
            for i in range(m+1): t=t0+(t1-t0)*i/m; p,u=q(L_*t); n=V((1,0,0)).cross(u); f=tau*(k*i/m+b/2); R.append(p+n*(l(t)*.40*sin(f))+V((c*(x(t)+.004*(1+cos(f)*c)),0,0)))
            C.append((R,False))
        O.append(_ruban('tresse',C,e or l(.5)*.22,.010,mat or X.taille,(c,0,0)))
    return O
def etraves(c,h_av=.55,h_ar=.62,ep=.075,prof=.16,tete=.46,volute=.17,mat=None,sculpte=True):
    """les deux étraves : devant, la tête de dragon ; derrière, la queue qui s'enroule. Rend (objets, haut de l'étrave avant, haut de l'arrière)"""
    O=[]; mat=mat or X.bord; b,e=c.p(.998,1),c.p(.002,1); f=lambda T:[V((0,c.y(t),c.zk(t)-.012)) for t in T]
    y=b.y; z=b.z; Pa=courbe(f((.80,.88,.94,.975))+[V((0,y-.05,z*.98)),V((0,y-.13,z+h_av*.38)),V((0,y-.15,z+h_av*.80))],7); O+=membrure(Pa,lambda s:ep*(1+.25*s),lambda s:prof*(.55+.45*min(1,s*3)),mat)
    q=dragon((0,y-.15+.085*tete,z+h_av*.80+.70*tete),tete,0,False,medaillon=False); O+=q
    y=e.y; z=e.z; r=volute; m=30; cy,cz=y+.13-r*.92,z+h_ar; S=[V((0,cy+r*(1-.78*i/m)*cos(1.30*tau*i/m-.15),cz+r*(1-.78*i/m)*sin(1.30*tau*i/m-.15))) for i in range(m+1)]
    Pb=courbe(f((.20,.12,.06,.025))+[V((0,y+.05,z*.98)),V((0,y+.12,z+h_ar*.45))],7)+S; O+=membrure(Pb,lambda s:ep*(1.08-.45*s),lambda s:prof*(.55+.45*min(1,s*3))*(1-.62*max(0,(s-.45)/.55)),mat)
    if sculpte:
        n=len(Pa); O+=tresse_c(Pa[int(n*.62):],lambda t:ep*.62,lambda t:prof*.76,pas=prof*1.25)
        n=len(Pb); O+=tresse_c(Pb[int(n*.36):int(n*.62)],lambda t:ep*.50,lambda t:prof*.74,pas=prof*1.55)
    return O,Pa[-1],Pb[-m-1]
def ecu_l(r=.13,genre=0):
    """un écu rond d'un seul tenant : umbo de fer, planches peintes, cercle de cuir ; il regarde +Z. genre : quartiers, tourbillon, cercles"""
    if getattr(X,'nor_leger',False):   # à 360° : le même en 142 facettes, dessiné exprès ; simplifié par calcul, son disque peint tournait au losange
        n=12; R=[(.0,.070),(.23,.030),(.42,.021),(.66,.016),(.90,.009),(1.0,.016),(1.0,-.014)]; vs=[(r*q*cos(tau*i/n),r*q*sin(tau*i/n),z*r/.13) for q,z in R for i in range(n)]; fs=[(j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n) for j in range(6) for i in range(n)]+[tuple(range(7*n-1,6*n-1,-1))]
        teinte=lambda j,i:2 if j==0 else 3 if j>3 else {0:i*4//n%2,1:int((i+j-1)*6//n)%2,2:1 if j in(1,3) else 0}[genre]
        return _bloc('ecu',vs,fs,[(y*3,x*3,z) for x,y,z in vs],[X.creme_,X.bleui,X.ferclair,X.brai],[teinte(j,i) for j in range(6) for i in range(n)]+[0],lisse=True)
    n=24; R=[(.0,.070),(.13,.060),(.23,.030),(.26,.022),(.42,.021),(.58,.018),(.74,.014),(.90,.009),(.91,.016),(1.0,.012),(1.0,-.014),(.0,-.014)]; vs=[(r*q*cos(tau*i/n),r*q*sin(tau*i/n),z*r/.13) for q,z in R for i in range(n)]; fs=[];mi=[]
    for j in range(len(R)-1):
        for i in range(n):
            fs.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) if False else (j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n))
            if j<3: k=2
            elif j<7: a=i+{0:0,1:(j-3)*1.5,2:0}[genre]; k=int(a*(4 if genre==0 else 6)//n)%2 if genre<2 else (1 if j in(3,6) else 0)
            else: k=3 if j<10 else 0
            mi.append(k)
    return _bloc('ecu',vs,fs,[(y*3,x*3,z) for x,y,z in vs],[X.creme_,X.bleui,X.ferclair,X.brai],mi,lisse=True)
def pavois_n(c,ts,z,r=.13,cotes=(-1,1),off=.035):
    """les écus de l'équipage, à cheval sur le plat-bord, chacun recouvrant un peu le suivant"""
    O=[]
    for i,t in enumerate(ts):
        for s in cotes:
            h=z(t) if callable(z) else z; o=ecu_l(r,(i+(s>0))%3); n=c.n(t,.93,s); n=V((n.x,n.y,n.z*.25)).normalized(); p=c.p(t,1,s,off); o.matrix_basis=M.Translation(V((p.x,p.y,h)))@n.to_track_quat('Z','Y').to_matrix().to_4x4()@M.Rotation(.12*(i%3)+.05*s,4,'Z')@M.Rotation(.07*s,4,'Y'); O.append(o)
    return O
def girouette(p,s=1.,a=0,phase=0.):
    """la girouette de laiton ajourée des drakkars : un quart de disque gravé et ses pendeloques, une petite bête dessus"""
    n=14; vs=[];fs=[]; f=[(0,0)]+[(-.42*sin(G*i/n),.40*(1-cos(G*i/n))*1.0-.0) for i in range(n+1)]+[(-.44,.44),(0,.50)]; m=len(f); vs=[(-.010,y,z) for y,z in f]+[(.010,y,z) for y,z in f]
    O=[objet('girouette',vs,[tuple(range(m)),tuple(range(2*m-1,m-1,-1))]+[(i,m+i,m+(i+1)%m,(i+1)%m) for i in range(m)],X.laiton,False)]+[tube('pend',[(0,-.42*sin(G*u),.40*(1-cos(G*u))),(0,-.42*sin(G*u)-.01,.40*(1-cos(G*u))-.07)],.008,X.laiton,res=1) for u in(.25,.45,.65,.85)]
    O+=[tube('bete',[(0,-.10,.49),(0,-.16,.57),(0,-.27,.55),(0,-.36,.57),(0,-.42,.63)],lambda u:.024*(1-.4*u),X.laiton,res=2),tube('hampe',[(0,0,-.12),(0,0,.56)],.014,X.fer,res=2)]
    return ici(O,p,a,s)
def bon_cote(O):
    """à 360°, une nappe se cuit d'un seul côté : la paroi du dedans regarde le pont, les virures le dehors (à l'envers, elles sortaient noires) ; marquées, la maquette ne les retourne plus"""
    for o in O:
        g=o.name.split('.')[0]
        if g not in('int','vir'): continue
        m=o.data; m.update(); dehors=sum((f.normal.x*(1 if f.center.x>0 else -1)-f.normal.z)*f.area for f in m.polygons)   # (une coque s'évase : son dehors regarde au large et vers le bas)
        if (dehors>0)!=(g=='vir'): m.flip_normals(); m.update()
        (m.attributes.get('endroit') or m.attributes.new('endroit','INT','FACE')).data.foreach_set('value',[1]*len(m.polygons))
def coque_nor(c,n=7,mats=None,e=.018,m=44,membres=11,lisse=True):
    """le bordé à clins, l'intérieur, les membrures, le plat-bord et ses rivets"""
    mats=mats or [X.brai,X.clin,X.bord]; M_=[mats[j%len(mats)] for j in range(n)]; O=NV.virures(c,n,M_,e,m,.04)+NV.dedans(c,X.clin,.08,30,membres)
    if os.path.basename(getattr(sys.modules['__main__'],'__file__','') or '')=='maquette.py': bon_cote(O)   # (navires et barques des ports ; les images 2D gardent leurs faces)
    for o in O:   # le fil du bois court le long du bordé
        if o.type!='MESH' or 'fil' in o.data.attributes: continue
        a=o.data.attributes.new('fil','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.array([(v.co.y*1.2+7*abs(v.co.x),v.co.x,v.co.z) for v in o.data.vertices],np.float32).ravel())
    if lisse: O+=NV.lisse_(c,1,.024,X.pontb,.004)
    return O
def fond_n(c,z,mat=None):
    """le fond de cale, arrêté là où la quille remonte (sinon il dépasserait sous les étraves)"""
    T=[i/200 for i in range(201)]; ok=[t for t in T if c.zk(t)<z-.03]; return NV.fond(c,z,mat or X.clin,min(ok),max(ok))
