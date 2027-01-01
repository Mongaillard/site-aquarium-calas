# navires.py : le bateau de pêche, la trirème et le grand navire de guerre, planche par planche, équipage à bord.
#   navires.py <nom> essai <geste:dir.dir> <sortie.png>     planche de contrôle
#   navires.py <nom> rendu <geste:dir.dir;...>               les images définitives, dans sortie/troupes/<nom>
#   navires.py <nom> ombre                                    les ombres sur l'eau
# Repère : la proue vers -Y, la flottaison à z=0 ; une unité vaut un mètre (25,65 pixels monde).
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
def cran(k): k=str(k); return int(k[0])+(.5 if k[-1]=='h' else 0)   # « 2h » : à mi-chemin entre les vues 2 et 3
from batis import *
from vivant import *
import os
R_=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SUR=2; PX=PXM*2*SUR
def lisse(a,b,x): x=min(1,max(0,(x-a)/(b-a))); return x*x*(3-2*x)
# ---- matières propres aux navires
def m_toile(nom,c,part=.42):
    """voile : tissage, laizes cousues, un peu de jour au travers"""
    m=m_uni(nom,c,.86,0,.16,2.2); t,p,k=couleur_de(m); w=t.nodes.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value=5.2; w.inputs['Distortion'].default_value=.25; w.bands_direction='X'; tc=t.nodes.new('ShaderNodeTexCoord'); L(t,tc.outputs['Object'],w.inputs[0]); q=plage(t,w.outputs[1],.0,.10,.30,0); L(t,mixc(t,q,k,tuple(x*.42 for x in c)),p.inputs['Base Color']); bosse(t,p,bruit(t,9,4).outputs[0],.35,.02); translucide(m,part,1.1,(1.0,.97,.86)); return m
def m_bronze(): return m_uni('bronze-nav',(.52,.27,.085),.30,1,.30,5)
def matieres_navires():
    matieres_batis(); matieres_vives(); X.voile=m_toile('voile',(.80,.70,.52)); X.voileb=m_toile('voileb',(.010,.070,.42),.34); X.voiler=X.voile
    X.bord=varie(m_bois('bord',(.300,.165,.072)),.34,.018,.15); X.brai=varie(m_bois('brai',(.075,.044,.026)),.30,.01); X.pontb=varie(m_bois('pontb',(.44,.285,.145)),.30,.02,.12); X.peint=varie(m_uni('peint',(.012,.085,.42),.55,0,.24,5),.18); X.peintb=m_uni('peintb',(.78,.70,.55),.6,0,.18,6); X.bronze=m_bronze(); X.cordage=m_uni('cordage',(.42,.30,.16),.9,0,.3,30); X.filet=m_uni('filet',(.40,.33,.20),.95,0,.35,20); X.argent=varie(m_uni('argent',(.62,.68,.72),.28,.55,.30,20),.30); X.liege=m_uni('liege',(.55,.26,.09),.8); X.oeil=m_uni('oeil',(.86,.82,.72),.45); X.nuit=m_uni('nuit',(.012,.012,.016),.4); X.lampe=m_cristal('lampe',(1.0,.42,.05),.42)
    for m in(X.bord,X.brai,X.pontb): coulures(m,.35,(.06,.05,.03))
    return X
# ---- la coque
class Coque:
    def __init__(s,L,B,H,T,av,ar,fin=2.0,gros=2.8): s.L,s.B,s.H,s.T,s.av,s.ar,s.fin,s.gros=L,B,H,T,av,ar,fin,gros
    def y(s,t): return s.L*(.5-t)
    def w(s,t): q=2*t-1; return s.B/2*max(0,1-abs(q)**(s.fin if q>0 else s.gros))**.80+.016
    def zs(s,t): q=2*t-1; return s.H+(s.av*max(0,q)**2.3 if q>0 else s.ar*(-q)**2.3)
    def zk(s,t): q=abs(2*t-1); return -s.T+(s.T+s.zs(t)*.70)*q**9
    def p(s,t,u,c=1,off=0): z=s.zk(t)+(s.zs(t)-s.zk(t))*u; return V((c*(s.w(t)*(1-(1-min(1,u))**2.3)**.60+off),s.y(t),z))
    def n(s,t,u,c=1): a=s.p(min(.999,t+.01),u,c)-s.p(max(.001,t-.01),u,c); b=s.p(t,min(1,u+.03),c)-s.p(t,u-.03,c); q=a.cross(b).normalized(); return q if q.x*c>0 else -q
    def u_a(s,t,z): return (z-s.zk(t))/(s.zs(t)-s.zk(t))
    def large(s,t,z): return s.p(t,max(.02,min(1,s.u_a(t,z)))).x
def a_l_endroit(o):
    """(vue à 360°) ses faces sont déjà du bon côté : maquette.py ne les retourne plus selon la lumière"""
    o.data.attributes.new('endroit','INT','FACE').data.foreach_set('value',[1]*len(o.data.polygons)); return o
def virures(c,n,mats,e=.016,m=44,u0=.10):
    """bordé à clins : chaque virure recouvre la suivante, et se compose de deux ou trois planches"""
    O=[]
    for j in range(n):
        a,b=u0+(1-u0)*j/n,u0+(1-u0)*(j+1)/n
        for s in(-1,1):
            q=[.004]+sorted(U(.18,.82) for _ in range(2 if n>5 else 1))+[.996]
            for t0,t1 in zip(q,q[1:]):
                k=max(4,int(m*(t1-t0))); T=[t0+.0012+(t1-t0-.0024)*i/k for i in range(k+1)]; vs=[c.p(t,a,s,-.004) for t in T]+[c.p(t,a,s,e) for t in T]+[c.p(t,a+(b-a)*.5,s,e*.80) for t in T]+[c.p(t,b,s,.003) for t in T]
                O.append(objet('vir',vs,[(r*(k+1)+i,r*(k+1)+i+1,(r+1)*(k+1)+i+1,(r+1)*(k+1)+i)[::-s] for r in range(3) for i in range(k)],mats[j%len(mats)])); a_l_endroit(O[-1])   # (chaque bord regarde dehors)
                O[-1].data.shade_auto_smooth(angle=.6) if hasattr(O[-1].data,'shade_auto_smooth') else None
    return O
def dedans(c,mat,u0=.22,n=30,membres=9):
    """le dedans du bordé, chaque bord tourné vers l'autre (sinon, à 360°, l'un des deux se cuit noir)"""
    O=[]
    for s in(-1,1): T=[.02+.96*i/n for i in range(n+1)]; Q=[u0,.45,.7,1]; vs=[c.p(t,u,s,-.035 if c.w(t)>.05 else -.012) for u in Q for t in T]; O.append(a_l_endroit(objet('int',vs,[(r*(n+1)+i,r*(n+1)+i+1,(r+1)*(n+1)+i+1,(r+1)*(n+1)+i)[::s] for r in range(3) for i in range(n)],mat))); O+=[tube('mbr',[c.p(t,u,s,-.05) for u in(.25,.45,.7,.97)],.020,X.bord,res=2) for t in[.12+.76*i/(membres-1) for i in range(membres)]]
    return O
def lisse_(c,u,r,mat,off=.012,t0=.01,t1=.99,n=40): return [tube('lis',[c.p(t0+(t1-t0)*i/n,u,s,off) for i in range(n+1)],r,mat,res=3) for s in(-1,1)]
def clous(c,u,k,r=.013,mat=None,t0=.08,t1=.92): return spheres([c.p(t0+(t1-t0)*i/(k-1),u,s,.022) for i in range(k) for s in(-1,1)],r,mat or X.dore)
def pont(c,z,t0,t1,pas=.085,marge=.05,mat=None):
    """un plancher : des planches dans le sens du navire, coupées à la forme de la coque"""
    b=[]; W=c.B/2; n=int(W/pas)+1
    for i in range(-n,n+1):
        x=i*pas; T=[t0+(t1-t0)*k/60 for k in range(61)]; ok=[t for t in T if c.large(t,z)-marge>abs(x)+pas*.35]
        if len(ok)<4: continue
        a,e=min(ok),max(ok); q=[a]+sorted(U(a+.05,e-.05) for _ in range(max(1,int((e-a)*c.L/1.5))))+[e] if e-a>.15 else [a,e]
        for g,h in zip(q,q[1:]):
            if h-g>.015: b.append(((x,c.y((g+h)/2),z-.012),(pas*.475,c.L*(h-g)/2-.004,.012+U(0,.004)),0))
    return [amas('pont',b,mat or X.pontb,.005)]
def courbe(P,n=6):
    """une courbe souple qui passe par tous les points"""
    P=[V(p) for p in P]; Q=[P[0]*2-P[1],*P,P[-1]*2-P[-2]]; R=[]
    for i in range(1,len(Q)-2):
        a,b,c,d=Q[i-1:i+3]
        for j in range(n): t=j/n; R.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return R+[P[-1]]
def fond(c,z,mat=None,t0=.02,t1=.98,n=40): return [objet('fond',[(s*max(.01,c.large(t,max(z,.0))-.02),c.y(t),z) for t in[t0+(t1-t0)*i/n for i in range(n+1)] for s in(-1,1)],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n)],mat or X.brai,False)]
def lambris(a,b,c_,d,k,mat=None,e=.012):
    """une paroi de planches : a-b en bas, d-c en haut, k planches qui se recouvrent, chacune en deux ou trois morceaux"""
    a,b,c_,d=map(V,(a,b,c_,d)); nn=(b-a).cross(d-a).normalized(); O=[]
    for i in range(k):
        u0,u1=i/k,(i+1)/k; q=[0]+([U(.25,.75)] if (b-a).length>.35 else [])+[1]; g=lambda t,u,o:a.lerp(b,t).lerp(d.lerp(c_,t),u)+nn*o
        for t0,t1 in zip(q,q[1:]): t0+=.004;t1-=.004; O.append(objet('lam',[g(t0,u0,0),g(t1,u0,0),g(t1,u0,e),g(t0,u0,e),g(t1,u1,e*.25),g(t0,u1,e*.25)],[(0,1,2,3),(3,2,4,5)],mat or X.pontb,False))
    return O
def etrave(P,r0,r1,mat,k=5): return [tube('etr',courbe(P),lambda s:r0+(r1-r0)*s,mat,res=k)]
def oeil(c,t,u,r=.085):
    O=[]
    for s in(-1,1):
        p,n=c.p(t,u,s,.022),c.n(t,u,s); q=n.to_track_quat('Z','Y').to_matrix().to_4x4()
        for rr,h,m_,ec in((1.32,.004,X.nuit,1.55),(1.12,.009,X.oeil,1.55),(.60,.016,X.peint,1),(.30,.022,X.nuit,1)):
            o=rond('oeil',(0,0,0),[(r*rr,0),(r*rr*.92,h),(.001,h)],m_,20); o.matrix_basis=M.Translation(p)@q@M.Diagonal((1,ec,1,1)) if abs((q.to_3x3()@V((0,1,0))).y)>.6 else M.Translation(p)@q@M.Diagonal((ec,1,1,1)); O.append(o)
    return O
def volute_(p,r,mat,a0=0,sens=1,tours=1.35,e=.03,plan='YZ'):
    P=[]; n=26
    for i in range(n+1): q=i/n; a=a0+sens*q*tours*tau; k=r*(1-.80*q); P.append(V((p[0],p[1]+k*cos(a),p[2]+k*sin(a))))
    return tube('vol',P,lambda s:e*(1-.45*s),mat,res=3)
# ---- le gréement
def bout(a,b,r=.0085,mou=.0,mat=None): a,b=V(a),V(b); return tube('bout',[a.lerp(b,i/6)-V((0,0,mou*4*(i/6)*(1-i/6))) for i in range(7)],r,mat or X.cordage,res=1)
def mat_(p,h,r=.05,pen=0): p=V(p); f=lambda z:p+V((0,pen*z,z)); return [tube('mat',[f(h*i/4) for i in range(5)],lambda s:r*(1-.42*s),X.boisc2,res=5),*[rond('cap',(f(h*z)),[(r*1.15,0),(r*1.25,.03),(r*1.05,.06)],X.cordage,12) for z in(.10,.34,.62)],*spheres([f(h+.03)],r*1.25,X.dore)]
def voile(W,Hv,z1,y0,creux,bandes='large',phase=0,embleme=True,etroit=.92,nx=24,nz=20,flot=.02,s_embl=1.0):
    """voile carrée gonflée vers la proue, laizes de couleur, ralingues, cargues, trident d'or sur les deux faces"""
    def f(a,v,d=0):   # a de -1 à 1, v de 0 (vergue) à 1 (bas)
        l=W/2*(etroit+(1-etroit)*v); g=creux*(1-abs(a)**2.4)*(.10+.90*sin(pi*min(1,v*.88+.02))**.8)+creux*.16*v; fes=.020*(1-v)**3*abs(sin(a*W*7.5)); r=flot*sin(a*5+v*7-phase*tau)*(.25+v)*(.35+.65*abs(a)); return V((a*l,y0-g-r-fes-d,z1-Hv*v+.07*Hv*(1-a*a)*lisse(.55,1,v)))
    vs=[f(2*i/nx-1,j/nz) for j in range(nz+1) for i in range(nx+1)]; o=objet('voile',vs,[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(nz) for i in range(nx)],X.voile); o.data.materials.append(X.voileb); o.data.materials.append(X.dore)
    for q in o.data.polygons:
        i,j=q.index%nx,q.index//nx; b=(i*6//nx)%2==1 if bandes=='raies' else (j in(2,3) or j in(nz-3,nz-2) or i in(0,1,nx-2,nx-1)) if bandes=='cadre' else j in(nz-5,nz-4,nz-2) if bandes=='bas' else (j*5//nz)%2==1
        q.material_index=1 if b else 0
    O=[o,tube('ral',[f(-1,j/10) for j in range(11)]+[f(-1+2*i/16,1) for i in range(1,17)]+[f(1,1-j/10) for j in range(1,11)],.013,X.cordage,res=2)]
    O+=[tube('car',[f(a,v/9,.012) for v in range(10)],.0055,X.cordage,res=1) for a in(-.72,-.36,.36,.72)]
    if embleme:
        for d in(.020,-.020):
            e=.026*s_embl; g=lambda a,v:f(a*s_embl,.46+(v-.46)*s_embl,d); O+=[tube('tr',[g(0,.20+.055*i) for i in range(11)],e,X.dore,res=2)]+[tube('tr',[g(0,.47),g(s*.13,.455),g(s*.215,.40),g(s*.225,.32),g(s*.215,.25)],e*.9,X.dore,res=2) for s in(-1,1)]+[tube('trp',[g(x,v),g(x,v-.055)],lambda s:e*1.9*(1-s)+.002,X.dore,res=2) for x,v in((0,.21),(-.215,.26),(.215,.26))]
    return O,f
def greement(c,zm,ym,Wv,zv,f,av,ar,haubans=(.42,.50,.58),r=.0085):
    top=V((0,ym,zm)); O=[bout(top,av,r*1.15),bout(top,ar,r*1.15)]
    for s in(-1,1): O+=[bout(top-V((0,0,.12)),c.p(t,1,s),r) for t in haubans]+[bout(f(s,0)+V((0,.02,.03)),c.p(.16,1,s),r*.85,.05),bout(f(s,1),c.p(.30,1,s),r*.95,.03),bout(top-V((0,0,.05)),f(s*.55,0)+V((0,0,.03)),r*.8)]
    return O
# ---- les rames
TRACES=[]   # où les pelles brassent l'eau, image par image : l'écume s'y pose
def rame(p,s,lg,phase,plonge=.10,leve=.16,ouv=.34,rr=.017,mat=None,pel=None):
    """une rame et sa pelle : tirée dans l'eau pendant la première moitié du geste, ramenée en l'air pendant la seconde"""
    a=phase%1; dans=a<.52; q=a/.52 if dans else (a-.52)/.48; b=ouv*(cos(pi*q) if dans else -cos(pi*q)); h=-plonge*sin(pi*min(1,max(0,q)))**.5 if dans else leve*sin(pi*q); p=V(p); e=V((p.x+s*lg*cos(b),p.y-lg*sin(b),h)); d=(e-p).normalized(); m=p.lerp(e,.70); dans and TRACES.append((round(e.x,3),round(e.y,3))); o=[tube('rame',[p-d*.10,m,e-d*.02],rr,mat or X.pontb,res=2)]; k=boite('pelle',-.012,.012,-.050,.050,-.0,.34*lg/1.3,X.bord if pel is X.peint else X.pontb,.008); k.matrix_basis=M.Translation(e-d*.28*lg/1.3)@d.to_track_quat('Z','X').to_matrix().to_4x4()@M.Rotation(pi/2*(0 if dans else .9),4,'Z'); return o+[k]
def gouvernail(c,s,t=.09,lg=1.05): p=c.p(t,1,s,.05); e=V((p.x+s*.10,p.y+.42,-.10)); d=(e-p).normalized(); k=boite('pgv',-.016,.016,-.075,.075,0,.52,X.bord,.012); k.matrix_basis=M.Translation(p.lerp(e,.55))@d.to_track_quat('Z','Y').to_matrix().to_4x4(); return [tube('gov',[p-d*.38,p,e],.024,X.pontb,res=3),k,tube('brr',[p-d*.36,p-d*.34+V((-s*.20,.02,.02))],.013,X.boisc2,res=2),*[rond('lig',p-d*.02,[(.038,-.02),(.042,0),(.038,.03)],X.cordage,10)]]
# ---- à bord
CREW={}; ALLEGEUR=None   # (ce qu'on fait des pièces d'une figure en la chargeant : navires_boreens.assemble, ou .leger pour la vue à 360°)
def homme(nom,p,a=0,s=.8):
    if nom not in CREW:
        with bpy.data.libraries.load(f'{R_}/sortie/equipage/{nom}.blend') as (d,v): v.objects=d.objects
        CREW[nom]=ALLEGEUR(list(v.objects)) if ALLEGEUR else list(v.objects)
    O=[]
    for q in CREW[nom]: o=q.copy(); bpy.context.collection.objects.link(o); o.matrix_basis=M.Identity(4); O.append(o)
    return ici(O,p,a,s)
def poisson(p,l=.16,a=0,r=0): o=[rond('poi',(0,0,0),[(.001,0),(l*.10,l*.10),(l*.155,l*.34),(l*.11,l*.66),(l*.035,l*.88),(l*.02,l*.92)],X.argent,8),objet('que',[(0,0,l*.88),(l*.13,0,l*1.12),(0,0,l*1.02),(-l*.13,0,l*1.12)],[(0,1,2),(0,2,3)],X.argent,False)]; penche(o,(0,0,0),'Y',pi/2+r); return ici(o,p,a)
def panier(p,r=.16,h=.15,n=11,g=0): return [rond('pan',p,[(r*.78,0),(r*.98,h*.6),(r*1.04,h),(r*.96,h),(r*.80,h*.55)],X.paille,18)]+[rond('pac',(p[0],p[1],p[2]+h*z),[(r*k,0),(r*k+.012,.01),(r*k,.02)],X.cordage,18) for z,k in((.25,.87),(.6,.97),(.93,1.03))]+[o for i in range(n) for o in poisson((p[0]+U(-r,r)*.55,p[1]+U(-r,r)*.55,p[2]+h*U(.75,1.02)),U(.13,.19),U(0,tau),U(-.35,.35))]
def rouleau(p,r=.11,n=4): return [corde((p[0],p[1],p[2]+.018*i),r*(1-.06*i),.015) for i in range(n)]+[corde((p[0],p[1],p[2]+.012),r*.62,.015)]
def ancre_(p,a=0,s=1): return ici([tube('an1',[(0,0,0),(0,0,.42)],.020,X.fer,res=3),tube('an2',[(-.17,0,.13),(-.10,0,.02),(0,0,-.02),(.10,0,.02),(.17,0,.13)],.020,X.fer,res=3),tube('an3',[(-.10,0,.36),(.10,0,.36)],.018,X.boisc2,res=3),rond('an4',(0,0,.43),[(.035,0),(.045,.01),(.035,.02)],X.fer,10)],p,a,s)
def fanal(p,s=1): return ici([tube('fa1',[(0,0,-.16),(0,0,0)],.012,X.dore,res=2),prisme('fa2',(0,0,0),.045,.055,.10,X.lampe,6,.004),prisme('fa3',(0,0,.10),.065,.012,.06,X.dore,6,.004),prisme('fa4',(0,0,-.012),.055,.055,.014,X.dore,6,.002)],p,0,s)
def filet_pendu(c,t0,t1,s=1,phase=0,bas=-.05,mailles=17):
    """le filet, hissé par-dessus bord, ses lièges et ses plombs"""
    O=[]; q=[]; H_=9
    for i in range(mailles+1):
        t=t0+(t1-t0)*i/mailles; h=c.p(t,1,s,.03); g=[]
        for j in range(H_+1): v=j/H_; ou=.05+.22*sin(v*pi/2)+.018*sin(i*1.7+j+phase*tau); g.append(V((h.x+s*ou,h.y+.05*sin(v*3+i)*.4,h.z+.03-(h.z-bas+.03)*v**1.25)))
        q.append(g)
    for i in range(mailles):
        for j in range(H_): a=(i+j)%2; O.append((q[i][j],q[i+1][j+1]) if a else (q[i+1][j],q[i][j+1]))
    bm=bmesh.new()
    for a,b in O:
        d=(b-a); x=d.cross(V((0,0,1))).normalized()*.0055; y=d.cross(x).normalized()*.0055; v=[bm.verts.new(a+x),bm.verts.new(a+y),bm.verts.new(a-x),bm.verts.new(a-y),bm.verts.new(b+x),bm.verts.new(b+y),bm.verts.new(b-x),bm.verts.new(b-y)]; [bm.faces.new((v[k],v[(k+1)%4],v[4+(k+1)%4],v[4+k])) for k in range(4)]
    me=bpy.data.meshes.new('filet'); bm.to_mesh(me); bm.free(); me.materials.append(X.filet); o=bpy.data.objects.new('filet',me); bpy.context.collection.objects.link(o)
    return [o,tube('fil',[g[0] for g in q],.012,X.cordage,res=2)]+spheres([q[i][1] for i in range(0,mailles+1,2)],.030,X.liege)
def tas_filet(p,l=.5,g=0): return [houppe([(p[0]+U(-l,l)*.45,p[1]+U(-l,l)*.45,p[2]+.05) for _ in range(5)],[l*.34]*5,X.filet,.030,2600,.42,.7)]+spheres([(p[0]+U(-l,l)*.55,p[1]+U(-l,l)*.55,p[2]+U(.08,.16)) for _ in range(7)],.028,X.liege)
def pavois(c,ts,z,r=.13,mats=None):
    """les boucliers de l'équipage, pendus au bordage"""
    O=[]
    for i,t in enumerate(ts):
        for s in(-1,1):
            u=c.u_a(t,z(t) if callable(z) else z); q=M.Translation(c.p(t,u,s,.035))@c.n(t,u,s).to_track_quat('Z','Y').to_matrix().to_4x4(); B=[rond('ecu',(0,0,0),[(r,0),(r*.97,.022),(r*.5,.055),(.001,.066)],(mats or(X.peint,X.peintb))[i%2],20),rond('ecb',(0,0,0),[(r*1.07,0),(r*1.07,.030),(r*.93,.034)],X.dore,20),rond('ecu2',(0,0,.050),[(r*.24,0),(r*.22,.022),(.001,.034)],X.dore,12)]
            for o in B: o.matrix_basis=q
            O+=B
    return O
def roulee(W,z1,y0,mat=None,r=.055):
    """la voile ferlée sur sa vergue"""
    n=30; return [tube('rou',[(-W/2+W*i/n,y0-.02+.010*sin(i*2.1),z1-.075-.018*abs(sin(i*1.05))) for i in range(n+1)],lambda s:r*(.55+.45*sin(pi*min(1,max(0,s))))*(1+.16*sin(s*41)),mat or X.voile,res=4)]+[rond('gar',(0,0,0),[(r*1.12,-.012),(r*1.2,0),(r*1.12,.012)],X.cordage,10) for _ in range(0)]+[tube('gar',[(x+.008*cos(a),y0-.02+r*1.08*cos(a),z1-.085+r*1.12*sin(a)) for a in[tau*k/10 for k in range(11)]],.009,X.cordage,res=1) for x in[W*(i/6-.5)*.86 for i in range(7)]]
def vergue(W,z1,y0,r=.030,pen=0): return [tube('ver',[(-W/2-.10,y0,z1-pen),(0,y0,z1),(W/2+.10,y0,z1+pen)],lambda s:r*(.62+.38*sin(pi*s)),X.boisc2,res=4),*spheres([(-W/2-.11,y0,z1-pen),(W/2+.11,y0,z1+pen)],r*.95,X.dore)]
def pennon(p,l=.7,h=.10,phase=0,mat=None): return [objet('pen',[(p[0]+.05*sin(6*i/12-phase*tau)*(i/12),p[1]-l*i/12,p[2]+k*h*(1-i/12)/2+.03*sin(5*i/12-phase*tau)*(i/12)) for i in range(13) for k in(-1,1)],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(12)],mat or X.voileb)]
def bassine(z): return z
# ============ LE BATEAU DE PÊCHE
def bateau_peche():
    graine(301); random.seed(301); c=Coque(3.55,1.30,.44,.24,.44,.26,2.1,3.2); O=virures(c,7,[X.brai,X.brai,X.bord,X.bord,X.bord,X.peintb,X.peint]); O+=dedans(c,X.bord,.10)+fond(c,.035)
    O+=lisse_(c,1,.032,X.boisc2,.004)+lisse_(c,.70,.017,X.boisc2,.018)+clous(c,.93,17,.011)
    b=c.p(.995,1); O+=etrave([c.p(.93,.02),V((0,c.y(.985),.10)),V((0,b.y-.05,b.z*.62)),V((0,b.y-.09,b.z+.03)),V((0,b.y-.05,b.z+.19)),V((0,b.y+.05,b.z+.24))],.050,.030,X.bord)+spheres([(0,b.y+.075,b.z+.235)],.046,X.dore)
    e=c.p(.006,1); O+=etrave([c.p(.07,.02),V((0,e.y+.03,.16)),V((0,e.y+.06,e.z+.02)),V((0,e.y+.04,e.z+.15))],.048,.034,X.bord)+oeil(c,.875,.80,.060)
    O+=pont(c,.07,.13,.90,.095,.10)+pont(c,.40,.79,.955,.075,.035)+pont(c,.38,.045,.17,.075,.035)
    for t in(.32,.52,.70): w=c.large(t,.33)-.03; O+=[boite('banc',-w,w,c.y(t)-.075,c.y(t)+.075,.30,.335,X.pontb,.008)]
    # à bord : paniers de poisson, filet, amphores, cordages, ancre, fanal, avirons couchés
    O+=panier((-.27,c.y(.40),.08),.155,.16,13)+panier((.26,c.y(.61),.08),.145,.15,11)+panier((.20,c.y(.86),.41),.105,.11,8)
    O+=tas_filet((.18,c.y(.245),.10),.44)+rouleau((-.13,c.y(.855),.415),.095,4)+ici(jarre((0,0,0),.27),(-.36,c.y(.255),.08))+ici(jarre((0,0,0),.22,X.lin),(-.30,c.y(.20),.08))+ancre_((.02,c.y(.925),.43),.5,.55)
    O+=[tube('pf',[(.13,c.y(.03),.42),(.13,c.y(.03)+.04,1.02),(.13,c.y(.03)-.10,1.10)],.016,X.boisc2,res=3)]+fanal((.13,c.y(.03)-.11,.95),1.0)
    for s in(-1,1): O+=[tube('avi',[c.p(.33,1,s,-.10)+V((0,.35,.045)),c.p(.75,1,s,-.10)+V((0,-.02,.02))],.016,X.pontb,res=2)]
    O+=spheres([c.p(t,.80,s,.06) for t,s in((.30,1),(.36,1),(.62,-1),(.68,-1))],.055,X.liege)+gouvernail(c,1,.075,.9)
    ym=c.y(.60); zm=2.30; O+=mat_((0,ym,.05),zm,.044)
    def anime(g,x):
        fe=g=='recolte'; W,H_,z1=1.62,1.16,2.12; Q=vergue(W,z1,ym-.05,.027)
        if fe: Q+=roulee(W,z1,ym-.05); f=lambda a,v,d=0:V((a*W/2*.95,ym-.05,z1-.06))
        else: q,f=voile(W,H_,z1,ym-.05,.36,'bas',x,True,.93,s_embl=.80); Q+=q
        top=V((0,ym,zm)); Q+=[bout(top,(0,b.y+.03,b.z+.10),.009),bout(top,(0,e.y,e.z+.10),.009)]+[bout(top-V((0,0,.10)),c.p(t,1,s),.0075) for t in(.44,.54) for s in(-1,1)]
        Q+=pennon((0,ym-.03,zm+.10),.42,.09,x)
        if fe: Q+=homme(f'pecheur{int(round(x*8))%8}',(.10,c.y(.44),.08),pi/2,.88)+filet_pendu(c,.32,.66,1,x)+homme('pecheur-porte' if x<0 else 'barreur',(-.12,c.y(.135),.39),.5,.86)
        else: Q+=[bout(f(s,1),c.p(.27,1,s),.0085,.04) for s in(-1,1)]+homme('barreur',(-.02,c.y(.125),.39),.12,.88)+homme('pecheur-repos',(.05,c.y(.79),.41),-.5,.86)
        return Q
    return c,O,anime
# ============ LA TRIRÈME
def proue_relevee(c,h,r0,r1,mat,recul=.22):
    b=c.p(.995,1); return b,[V((0,c.y(.955),.02)),V((0,b.y-.02,b.z*.55)),V((0,b.y-.10,b.z+.05)),V((0,b.y-.10,b.z+h*.55)),V((0,b.y+.02,b.z+h*.92)),V((0,b.y+recul,b.z+h)),V((0,b.y+recul*1.35,b.z+h*.82))]
def eperon(c,l=.62,h=.15):
    y=c.y(.965); O=[]
    vs=[(-.075,y+.30,-.06),(.075,y+.30,-.06),(.085,y+.30,h+.10),(-.085,y+.30,h+.10),(-.045,y-l*.55,-.03),(.045,y-l*.55,-.03),(.045,y-l*.55,h),(-.045,y-l*.55,h)]; O+=[biseaute('epe',vs,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],X.bronze,.018)]
    for z in(.012,h*.5,h*.93): O+=[biseaute('ail',[(-.050,y+.10,z-.016),(.050,y+.10,z-.016),(.115,y-l*.62,z-.012),(-.115,y-l*.62,z-.012),(-.050,y+.10,z+.016),(.050,y+.10,z+.016),(.115,y-l*.62,z+.012),(-.115,y-l*.62,z+.012)],[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],X.bronze,.006)]
    return O+[biseaute('lame',[(-.016,y-l*.4,-.02),(.016,y-l*.4,-.02),(.012,y-l*.86,h*.3),(-.012,y-l*.86,h*.3),(-.016,y-l*.4,h),(.016,y-l*.4,h),(.012,y-l*.86,h*.72),(-.012,y-l*.86,h*.72)],[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],X.bronze,.005)]
def aphlaste(c,s=1.0,n=5):
    """l'éventail de bois doré qui se recourbe au-dessus de la poupe"""
    e=c.p(.006,1); O=[]
    for i in range(n):
        k=(i-(n-1)/2)/((n-1)/2); a=k*.30; h=s*(1.05-.16*abs(k)); P=[V((0,e.y-.10,e.z*.55)),V((k*.05,e.y+.10*s,e.z+.05)),V((k*.13,e.y+.22*s,e.z+h*.42)),V((k*.20,e.y+.16*s,e.z+h*.78)),V((k*.25,e.y-.08*s,e.z+h*.98)),V((k*.27,e.y-.30*s,e.z+h*.94))]; O+=[tube('aph',courbe(P),lambda q:.040*s*(1-.55*q),X.dore if i%2==0 else X.peint,res=3)]+spheres([P[-1]],.030*s,X.dore)
    return O+[rond('apr',(0,e.y+.16*s,e.z+.30*s),[(.001,-.02),(.11*s,-.02),(.12*s,.01),(.001,.03)],X.dore,18)]
def tente(c,t0,t1,z,h=.50,l=.40,raies=9):
    """l'abri du capitaine : une toile rayée sur des arceaux"""
    y0,y1=c.y(t0),c.y(t1); m=raies*2; vs=[(l*cos(pi*(1-j/12)),y0+(y1-y0)*i/m,z+h*.42+h*.62*sin(pi*j/12)-(.018*sin(pi*i) if i%2 else 0)) for i in range(m+1) for j in range(13)]; o=objet('tente',vs,[(i*13+j,i*13+j+1,(i+1)*13+j+1,(i+1)*13+j) for i in range(m) for j in range(12)],X.voile); o.data.materials.append(X.voileb)
    for q in o.data.polygons: q.material_index=(q.index//12//2)%2
    return [o]+[tube('arc',[(l*cos(pi*(1-j/12))*1.01,y,z+(h*.42+h*.63*sin(pi*j/12))) for j in range(13)],.014,X.dore,res=2) for y in(y0,y1)]+[tube('pot',[(s*l,y,z),(s*l,y,z+h*.44)],.015,X.poutre,res=2) for s in(-1,1) for y in(y0,(y0+y1)/2,y1)]
def garde_corps(c,t0,t1,z,h=.17,n=16,off=-.02):
    O=[]
    for s in(-1,1): P=[c.p(t0+(t1-t0)*i/n,1,s,off) for i in range(n+1)]; O+=[tube('gc',[V((p.x,p.y,z+h)) for p in P],.013,X.boisc2,res=2)]+[tube('gcp',[V((p.x,p.y,z-.02)),V((p.x,p.y,z+h))],.010,X.boisc2,res=2) for p in P[::2]]
    return O
def trireme():
    graine(302); random.seed(302); c=Coque(6.3,1.22,.60,.26,.30,.72,1.9,2.7); O=virures(c,8,[X.brai,X.brai,X.brai,X.bord,X.bord,X.bord,X.peint,X.bord])
    O+=lisse_(c,1,.030,X.dore,.006)+lisse_(c,.62,.020,X.boisc2,.020)+lisse_(c,.735,.012,X.dore,.022)+lisse_(c,.88,.012,X.dore,.020)+clous(c,.81,35,.012)
    b,P=proue_relevee(c,.62,.05,.03,X.bord); O+=etrave(P,.060,.030,X.bord)+[tube('etd',[q+V((0,-.045,0)) for q in P[1:-1]],.016,X.dore,res=2)]+[volute_((0,P[-1].y-.02,P[-1].z+.02),.115,X.dore,pi/2,-1,1.3,.026)]+eperon(c)+oeil(c,.905,.62,.072)+aphlaste(c,.92)
    z=.60; O+=fond(c,z-.05)+pont(c,z,.02,.985,.075,.004)+garde_corps(c,.24,.90,z,.15)
    # la galerie des rameurs, en porte-à-faux, et les boucliers
    n=26; T=[.20+.62*i/n for i in range(n+1)]
    for s in(-1,1):
        f=lambda t,dx,h:(lambda p:V((s*(abs(p.x)+dx*lisse(.19,.25,t)*lisse(.83,.76,t)),p.y,h)))(c.p(t,.82,s)); vs=[f(t,.00,.40) for t in T]+[f(t,.13,.40) for t in T]+[f(t,.13,.535) for t in T]+[f(t,.00,.57) for t in T]; O+=[objet('gal',vs,[(r*(n+1)+i,r*(n+1)+i+1,(r+1)*(n+1)+i+1,(r+1)*(n+1)+i) for r in range(3) for i in range(n)],X.bord),tube('gab',[f(t,.14,.535) for t in T],.017,X.dore,res=2),tube('gac',[f(t,.14,.40) for t in T],.017,X.boisc2,res=2)]
        for i in range(11): t=.245+.052*i; p=f(t,.145,.470); B=[rond('ecu',(0,0,0),[(.088,0),(.085,.016),(.045,.038),(.001,.046)],(X.peint,X.peintb)[i%2],18),rond('ecb',(0,0,0),[(.096,0),(.096,.022),(.082,.026)],X.dore,18),rond('ecc',(0,0,.034),[(.024,0),(.022,.014),(.001,.022)],X.dore,10)]; O+=[setattr(o,'matrix_basis',M.Translation(p)@M.Rotation(s*pi/2,4,'Y')) or o for o in B]
    ym=c.y(.52); zm=2.62; O+=mat_((0,ym,z),zm-z,.050)+tente(c,.055,.205,z+.10,.50,.27)+gouvernail(c,1,.13,1.1)+gouvernail(c,-1,.13,1.1)
    ya=c.y(.885); top2=V((0,ya-.30,1.62)); O+=[tube('mt2',[(0,ya,z),top2],.028,X.boisc2,res=3),*spheres([top2],.035,X.dore)]
    O+=ancre_((.10,c.y(.93),z+.01),.4,.55)+rouleau((-.10,c.y(.90),z),.085,4)+rouleau((.20,c.y(.45),z),.10,4)+ici(caisse((0,0,0),.42,.2),(-.20,c.y(.40),z),0,.50)+ici(jarre((0,0,0),.24),(.28,c.y(.385),z))+fanal((0,c.y(.012)+.10,1.98),1.1)
    e=c.p(.02,1); O+=[tube('hst',[(-.20,e.y-.12,z+.4),(-.20,e.y+.02,2.10)],.013,X.boisc2,res=2)]
    fixe_h=homme('barreur',(.02,c.y(.225),z),0,.62)+homme('hoplite',(-.17,c.y(.80),z),.25,.60)+homme('hoplite',(.17,c.y(.80),z),-.25,.60); O+=fixe_h
    def anime(g,x):
        W,H_,z1=2.25,1.42,2.44; q,f=voile(W,H_,z1,ym-.055,.46 if g=='marche' else .34,'large',x,True,.93,s_embl=.95); Q=vergue(W,z1,ym-.055,.034)+q+greement(c,zm,ym,W,z1,f,(0,b.y+.02,b.z+.25),(0,e.y-.02,e.z+.25),(.36,.42,.60,.66))
        q,f2=voile(.86,.62,1.50,ya-.29,.17,'bas',x+.3,False,.92,12,10); Q+=[tube('ve2',[(-.50,ya-.29,1.50),(.50,ya-.29,1.50)],.016,X.boisc2,res=2)]+q+[bout(f2(s,1),c.p(.86,1,s),.006) for s in(-1,1)]+[bout(top2,V((0,ym,zm*.93)),.007)]
        ph=x if g=='marche' else .10
        for i in range(12):
            for s in(-1,1):
                t=.225+.052*i; p=c.p(t,.82,s); Q+=rame((s*(abs(p.x)+.12),p.y,.43),s,1.05,ph+.010*i,.09,.17,.34 if g=='marche' else .05,.013,pel=X.peintb)
                if i<11: p=c.p(t+.026,.62,s); Q+=rame((p.x,p.y,.27),s,.98,ph+.010*i,.09,.12,.34 if g=='marche' else .05,.012,pel=X.peintb)
        for k,(xx,t) in enumerate(((-.21,.71),(.20,.68),(-.22,.60),(.22,.57))): Q+=homme(f'archer-tir{int(round(x*6+k*(0)))%6}' if g=='attaque' else 'archer-repos',(xx,c.y(t),z),0 if g=='attaque' else(.4,-.5,.9,-.9)[k],.62)
        return Q+pennon((0,ym-.03,zm+.06),.62,.11,x)+pennon((-.20,e.y+.02,2.06),.55,.17,x+.4)
    return c,O,anime
# ============ LE GRAND NAVIRE DE GUERRE
def tour_bois(l,p,h,z,mat=None):
    """une tour de combat : madriers, bandes peintes, créneaux"""
    O=[boite('tb',-l/2+.01,l/2-.01,-p/2+.01,p/2-.01,0,h,X.bord,.0)]; a,b=l/2,p/2
    for q in(((-a,-b),(a,-b)),((a,-b),(a,b)),((a,b),(-a,b)),((-a,b),(-a,-b))): O+=lambris((*q[0],0),(*q[1],0),(*q[1],h*.74),(*q[0],h*.74),8)
    O+=[amas('tbd',[((-a+.045+(l-.09)*(i+.5)/9,0,h+.052),((l-.06)/18-.004,p/2+.04,.006),0) for i in range(9)],X.pontb,.003)]
    for x in(-l/2,l/2):
        for y in(-p/2,p/2): O+=[boite('tbp',x-.032,x+.032,y-.032,y+.032,0,h+.02,X.bord,.008)]
    for k in(.30,.62): O+=[boite('tbb',-l/2-.012,l/2+.012,-p/2-.012,p/2+.012,h*k,h*k+.030,X.bord,.005)]
    O+=[boite('tbf',-l/2-.016,l/2+.016,-p/2-.016,p/2+.016,h*.76,h*.93,X.peint,.004),boite('tbo',-l/2-.022,l/2+.022,-p/2-.022,p/2+.022,h*.93,h*.965,X.dore,.004),boite('tbo',-l/2-.022,l/2+.022,-p/2-.022,p/2+.022,h*.735,h*.765,X.dore,.004),boite('tbs',-l/2-.07,l/2+.07,-p/2-.07,p/2+.07,h,h+.05,X.pontb,.01)]
    e=[(-l/2-.05,-p/2-.05),(l/2+.05,-p/2-.05),(l/2+.05,p/2+.05),(-l/2-.05,p/2+.05)]; b=[]
    for (x0,y0),(x1,y1) in zip(e,e[1:]+e[:1]):
        d=math.hypot(x1-x0,y1-y0); n=max(2,round(d/.19)); a=math.atan2(y1-y0,x1-x0)
        for i in range(n+1): q=i/n; b.append(((x0+(x1-x0)*q,y0+(y1-y0)*q,h+.05+.09),(.045,.020,.09),a))
        b.append((((x0+x1)/2,(y0+y1)/2,h+.05+.035),(d/2,.018,.035),a))
    O+=[amas('cre',b,X.bord,.006)]+[boite('meu',x-.014,x+.014,-p/2-.02,p/2+.02,h*.40,h*.56,X.nuit,0) for x in(-l*.22,l*.22)]+[boite('meu',-l/2-.02,l/2+.02,y-.014,y+.014,h*.40,h*.56,X.nuit,0) for y in(-p*.22,p*.22)]; return ici(O,(0,0,z))
def catapulte_nav(p,bras,s=1):
    """la catapulte du pont avant : bras à -0,2 (armé) jusqu'à 1,35 radian (lâché), panier et boulet"""
    O=[prisme('cp0',(0,0,0),.44,.42,.05,X.bord,14,.01),anneau('cp1',(0,0,.05),.36,.42,.03,X.fer),boite('cf1',-.24,-.17,-.42,.42,.08,.17,X.poutre,.012),boite('cf2',.17,.24,-.42,.42,.08,.17,X.poutre,.012)]
    for y in(-.36,.34): O+=[boite('ct',-.24,.24,y-.04,y+.04,.09,.16,X.poutre,.012)]
    for x in(-.205,.205): O+=[boite('mo',x-.035,x+.035,-.20,-.10,.15,.62,X.poutre,.012),tube('ja',[(x,.24,.16),(x,-.13,.56)],.026,X.poutre,res=2),tube('ja',[(x,-.39,.16),(x,-.17,.48)],.022,X.poutre,res=2)]+[boite('fr',x-.040,x+.040,-.21,-.09,h,h+.022,X.fer,.004) for h in(.30,.52)]
    O+=[boite('tr',-.25,.25,-.21,-.09,.60,.70,X.poutre,.015),boite('trc',-.13,.13,-.085,-.050,.585,.70,X.cuir if hasattr(X,'cuir') else X.toile2 if hasattr(X,'toile2') else X.cordage,.015)]+[rond('tor',(0,0,0),[(.055,-.17),(.062,-.12),(.050,0),(.062,.12),(.055,.17)],X.cordage,12)]; O[-1].matrix_basis=M.Translation((0,-.02,.215))@M.Rotation(pi/2,4,'Y')
    q=pi/2-bras; d=V((0,cos(bras),sin(bras))); a=V((0,-.02,.215)); e=a+d*.74; B=[tube('br',[a,a+d*.40,e],lambda s:.036-.010*s,X.bord,res=3),rond('cui',(0,0,0),[(.02,-.02),(.085,.0),(.100,.045),(.088,.045),(.060,.015),(.001,.010)],X.fer,16)]; nq=V((0,-sin(bras),cos(bras))); B[1].matrix_basis=M.Translation(e-nq*.0)@nq.to_track_quat('Z','X').to_matrix().to_4x4()
    if bras<.35: B+=spheres([e+nq*.055],.072,X.roche2 if hasattr(X,'roche2') else X.pierre if hasattr(X,'pierre') else X.mur2,2)
    B+=[tube('cab',[e-d*.12,(0,.40,.14)],.010,X.cordage,res=1)] if bras<.5 else []
    return ici(O+B+[rond('tre',(0,0,0),[(.045,-.29),(.045,.29)],X.poutre,10)][:0],p,0,s)
def chateau(c,t0,t1,z,h):
    """le château de poupe : cabine à fenêtres en arc, corniches d'or, terrasse et balustrade"""
    O=[]; n=10; T=[t0+(t1-t0)*i/n for i in range(n+1)]; w=lambda t:max(.10,c.p(t,1).x-.02)
    for s in(-1,1): vs=[(s*w(t),c.y(t),z) for t in T]+[(s*w(t)*.94,c.y(t),z+h) for t in T]; O+=[objet('ch',vs,[(i,i+1,n+2+i,n+1+i) for i in range(n)],X.bord,False)]
    for i in range(0,n,2):
        for s in(-1,1): q0,q1=(T[i+2],T[i]) if s<0 else (T[i],T[i+2]); g=lambda t,k,h_:(s*(w(t)*k+.004),c.y(t),h_); O+=lambris(*(g(q1,1,z),g(q0,1,z),g(q0,.955,z+h*.80),g(q1,.955,z+h*.80))[::1],6)
    O+=lambris((-w(t1),c.y(t1)-.004,z),(w(t1),c.y(t1)-.004,z),(w(t1)*.955,c.y(t1)-.004,z+h*.80),(-w(t1)*.955,c.y(t1)-.004,z+h*.80),6)
    for t,k in((t1,1),(t0,1)): O+=[objet('chm',[(-w(t),c.y(t),z),(w(t),c.y(t),z),(w(t)*.94,c.y(t),z+h),(-w(t)*.94,c.y(t),z+h)],[(0,1,2,3)],X.pontb,False)]
    for zz,r,m_,k in((z+.02,.022,X.dore,1),(z+h*.80,.014,X.dore,.955),(z+h,.026,X.dore,.945)): O+=[tube('co',[V((-w(T[-1])*k,c.y(T[-1])-.01,zz))]+[V((-w(t)*k-.012,c.y(t),zz)) for t in T[::-1]]+[V((w(t)*k+.012,c.y(t),zz)) for t in T]+[V((w(T[-1])*k,c.y(T[-1])-.01,zz)),V((-w(T[-1])*k,c.y(T[-1])-.01,zz))],r,m_,res=2)]
    for s in(-1,1): vs=[(s*(w(t)*(1-.06*a)+.008),c.y(t),z+h*a) for a in(.82,.97) for t in T]; O+=[objet('chb',vs,[(i,i+1,n+2+i,n+1+i) for i in range(n)],X.peint,False)]
    O+=[objet('cht',[(s*w(t)*.95,c.y(t),z+h+.004) for t in T for s in(-1,1)],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n)],X.bord,False)]+[amas('chp',[((0,c.y(t0+(t1-t0)*(i+.5)/14),z+h+.014),(w(t0+(t1-t0)*(i+.5)/14)*.93,(t1-t0)*c.L/28-.004,.008),0) for i in range(14)],X.pontb,.003)]
    for t in(t0+(t1-t0)*.22,t0+(t1-t0)*.50,t0+(t1-t0)*.78):
        for s in(-1,1): O+=ici(fenetre_nav(),(s*(w(t)*.975+.006),c.y(t),z+h*.24),s*pi/2)
    for x in(-.20,.20): O+=ici(fenetre_nav(),(x,c.y(t1)-.008,z+h*.24))
    O+=ici(porte_nav(),(0,c.y(t1)-.008,z)) if w(t1)>.45 else []
    P=[V((-w(t)*.93,c.y(t),z+h)) for t in T[::-1]]+[V((w(t)*.93,c.y(t),z+h)) for t in T]
    for a,b in zip(P,P[1:]+P[:1]):
        m=max(1,round((b-a).length/.085)); O+=[tube('ba',[a.lerp(b,i/m)+V((0,0,0)),a.lerp(b,i/m)+V((0,0,.15))],.011,X.blanc,res=2) for i in range(m)]
    O+=[tube('bah',[q+V((0,0,.155)) for q in P+[P[0]]],.018,X.dore,res=2)]; return O
def fenetre_nav(): return [boite('fn0',-.045,.045,-.006,.01,0,.13,X.lampe,0),boite('fnm',-.004,.004,-.014,.0,0,.16,X.poutre,0),boite('fnm',-.045,.045,-.014,.0,.070,.078,X.poutre,0),rond('fnr',(0,0,0),[(.045,0),(.001,.004)],X.lampe,14)][:3]+[tube('fna',[(-.055,-.010,-.005),(-.055,-.010,.12),(-.040,-.010,.158),(0,-.010,.178),(.040,-.010,.158),(.055,-.010,.12),(.055,-.010,-.005),(-.055,-.010,-.005)],.012,X.dore,res=2),boite('fnh',-.035,.035,-.004,.008,.12,.160,X.lampe,0)]
def porte_nav(): return [boite('pn',-.075,.075,-.010,.01,0,.27,X.bord,.004),tube('pna',[(-.085,-.012,0),(-.085,-.012,.25),(0,-.012,.32),(.085,-.012,.25),(.085,-.012,0)],.014,X.dore,res=2),*spheres([(.045,-.02,.13)],.010,X.dore)]
def figure_proue(b,h=1.0):
    """un cheval de mer doré dresse son encolure à l'étrave, la crinière en nageoires bleues"""
    y,z=b.y,b.z; P=courbe([V((0,y+.16,z-.72)),V((0,y-.10,z-.38)),V((0,y-.24,z+.0)),V((0,y-.17,z+.36)),V((0,y-.20,z+.62)),V((0,y-.27,z+.71))]); O=[tube('fg',P,lambda s:.165*(1-.48*s),X.dore,res=6)]
    T_=courbe([V((0,y-.16,z+.68)),V((0,y-.32,z+.67)),V((0,y-.47,z+.55)),V((0,y-.56,z+.45))]); O+=[tube('fgt',T_,lambda s:.108*(1-.52*s)+.012*sin(s*9),X.dore,res=6),*spheres([(0,y-.565,z+.445)],.056,X.dore,2)]
    for s in(-1,1): O+=[prisme('fgo',(s*.055,y-.17,z+.74),.030,.002,.15,X.dore,6,.003),*spheres([(s*.088,y-.33,z+.68)],.024,X.nuit),tube('brd',courbe([V((s*.075,y-.50,z+.50)),V((s*.112,y-.36,z+.58)),V((s*.095,y-.20,z+.55))]),.012,X.peint,res=2)]
    for i in range(11): q=i/10; k=int(q*(len(P)-2)); p,d=P[-2-k],(P[-1-k]-P[-2-k]).normalized(); e=V((0,-d.z,d.y)); e=e if e.y>0 else -e; r=.10+.06*q; O+=[objet('cri',[p+e*r+d*.055,p+e*(r+.17-.05*q)+d*.07,p+e*(r+.12-.03*q)-d*.03,p+e*r-d*.05],[(0,1,2,3)],X.peint if i%2 else X.dore,False)]
    for s in(-1,1):   # les nageoires, déployées sur le bordé
        for j in range(5): O+=[tube('na',courbe([V((s*.10,y-.12,z-.18)),V((s*(.20+.03*j),y+.12+.03*j,z-.20+.10*j)),V((s*(.26+.02*j),y+.42-.02*j,z-.26+.17*j))]),lambda q:.026*(1-.7*q),X.dore if j%2==0 else X.peint,res=3)]
    return O
def grand_navire():
    graine(303); random.seed(303); c=Coque(7.5,2.30,1.12,.36,.42,.62,2.3,3.4); O=virures(c,11,[X.brai,X.brai,X.brai,X.bord,X.bord,X.bord,X.bord,X.peint,X.bord,X.bord,X.peint],.018)
    O+=lisse_(c,1,.036,X.dore,.008)+lisse_(c,.42,.028,X.boisc2,.022)+lisse_(c,.655,.014,X.dore,.024)+lisse_(c,.745,.014,X.dore,.024)+lisse_(c,.915,.014,X.dore,.022)+clous(c,.70,41,.015)+clous(c,.42,31,.014,X.fer)
    b=c.p(.995,1); O+=etrave([c.p(.955,.02),V((0,c.y(.985),.25)),V((0,b.y+.02,b.z*.75)),V((0,b.y+.02,b.z+.02))],.085,.070,X.bord)+figure_proue(b)+oeil(c,.90,.62,.105)+eperon(c,.50,.17)+aphlaste(c,1.05)
    z=1.06; O+=fond(c,z-.05)+pont(c,z,.02,.985,.095,.004)+garde_corps(c,.27,.955,z+.06,.17,20)
    O+=pavois(c,[.285+.0475*i for i in range(14)],lambda t:1.10+.25*lisse(.75,1,t),.118)
    # les sabords de rame, cerclés
    S=[.245+.050*i for i in range(12)]
    for t in S:
        for s in(-1,1):
            for tt,uz in((t,.62),(t+.025,.36)): u=c.u_a(tt,uz); q=M.Translation(c.p(tt,u,s,.022))@c.n(tt,u,s).to_track_quat('Z','Y').to_matrix().to_4x4(); B=[rond('sab',(0,0,0),[(.052,0),(.052,.012),(.036,.014),(.034,.002)],X.boisc2,12),rond('san',(0,0,0),[(.036,.003),(.001,.004)],X.nuit,12)]; [setattr(o,'matrix_basis',q) for o in B]; O+=B
    O+=chateau(c,.050,.225,z,.62)+gouvernail(c,1,.12,1.5)+gouvernail(c,-1,.12,1.5)
    zc=z+.62; O+=tente(c,.075,.175,zc+.02,.50,.34)+[tube('hst',[(-.34,c.y(.055),zc),(-.34,c.y(.055)+.12,zc+1.55)],.016,X.boisc2,res=2)]
    for s in(-1,1): O+=fanal((s*.30,c.y(.045)+.14,zc+.52),1.7)+[tube('fap',[(s*.28,c.y(.05),zc+.02),(s*.30,c.y(.045)+.14,zc+.36)],.013,X.dore,res=2)]
    ty=c.y(.555); O+=ici(tour_bois(.92,.74,.88,0),(0,ty,z)); hz=z+.93
    ym=c.y(.375); zm=4.15; O+=mat_((0,ym,z),zm-z,.072)+[rond('hune',(0,ym,3.42),[(.10,0),(.20,.05),(.21,.17),(.185,.17),(.17,.06),(.001,.05)],X.bord,16)]
    ya=c.y(.905); top2=V((0,ya-.42,2.55)); O+=[tube('mt2',[(0,ya,z),top2],.042,X.boisc2,res=4),*spheres([top2],.050,X.dore)]
    O+=[boite('esc',-.30,.30,c.y(.305)-.12,c.y(.305)+.12,z-.004,z+.012,X.nuit,.002),boite('esb',-.33,.33,c.y(.305)-.15,c.y(.305)-.12,z,z+.05,X.bord,.006),boite('esb',-.33,.33,c.y(.305)+.12,c.y(.305)+.15,z,z+.05,X.bord,.006)]+[tube('gri',[(x,c.y(.305)-.13,z+.03),(x,c.y(.305)+.13,z+.03)],.010,X.bord,res=1) for x in[-.27+.09*i for i in range(7)]]
    for x,t in((.55,.33),(-.56,.36),(.62,.47)): O+=rouleau((x,c.y(t),z),.11,4)
    O+=ici(caisse((0,0,0),.42,.3),(-.62,c.y(.47),z),0,.62)+ici(tonneau((0,0,0),.20,.5),(-.40,c.y(.455),z),0,.60)+ici(tonneau((0,0,0),.20,.5),(.45,c.y(.445),z),0,.55)+ancre_((.30,c.y(.925),z+.01),.4,.75)+ancre_((-.30,c.y(.925),z+.01),-.5,.75)
    O+=spheres([(.55+.085*(i%3)-.04*(i//3%2),c.y(.665)+.085*(i//3)-.06,z+.042+(.07 if i>5 else 0)) for i in range(8)],.046,X.mur2,2)
    H_=.52
    O+=homme('barreur',(0,c.y(.205),zc+.02),0,.54)+homme('hoplite',(.36,c.y(.215),zc+.02),.3,H_)+homme('hoplite',(-.36,c.y(.215),zc+.02),-.3,H_)+homme('hoplite',(.55,c.y(.86),z),-.2,H_)+homme('hoplite',(-.55,c.y(.86),z),.2,H_)+homme('marin',(.42,c.y(.72),z),pi/2+.4,H_)+homme('pecheur-porte',(-.66,c.y(.615),z),-.6,H_)
    e=c.p(.02,1)
    def anime(g,x):
        W,Hv,z1=3.35,1.98,3.80; q,f=voile(W,Hv,z1,ym-.08,.62 if g=='marche' else .46,'large',x,True,.93,30,24,s_embl=.95); Q=vergue(W,z1,ym-.08,.050)+q+greement(c,zm,ym,W,z1,f,(0,b.y+.0,b.z+.30),(0,e.y-.02,e.z+.30),(.27,.31,.43,.47),.011)
        for s in(-1,1):   # les échelles de corde
            a,d=V((0,ym,3.40)),(c.p(.31,1,s),c.p(.43,1,s)); Q+=[tube('ech',[d[0].lerp(a,k),d[1].lerp(a,k)],.006,X.cordage,res=1) for k in[.08+.085*i for i in range(9)]]
        q,f2=voile(1.42,.98,2.36,ya-.40,.28,'bas',x+.3,False,.92,14,12); Q+=[tube('ve2',[(-.82,ya-.40,2.36),(.82,ya-.40,2.36)],.024,X.boisc2,res=3)]+q+[bout(f2(s,1),c.p(.88,1,s),.008) for s in(-1,1)]+[bout(top2,V((0,ym,zm*.94)),.010),bout(top2,V((0,b.y-.10,b.z+.28)),.008)]
        ph=x if g=='marche' else .10; o_=.30 if g=='marche' else .05
        for i,t in enumerate(S):
            for s in(-1,1): p=c.p(t,c.u_a(t,.62),s); Q+=rame((p.x,p.y,.62),s,1.30,ph+.010*i,.10,.20,o_,.018,pel=X.peint); p=c.p(t+.025,c.u_a(t+.025,.36),s); Q+=rame((p.x,p.y,.36),s,1.12,ph+.010*i,.10,.15,o_,.016,pel=X.peintb)
        at=g=='attaque'; br=.02 if not at else (.02+1.32*lisse(0,.16,x) if x<.45 else 1.34-1.32*lisse(.45,1,x)); Q+=catapulte_nav((0,c.y(.735),z),br,.98)
        for k,(xx,yy) in enumerate(((-.28,-.20),(.28,-.20),(.02,.16))): Q+=homme(f'archer-tir{int(x*6+k*2)%6}' if at else 'archer-repos',(xx,ty+yy,hz),0 if at else(.3,-.4,2.2)[k],H_)
        return Q+pennon((0,ym-.03,zm+.08),1.0,.16,x)+pennon((-.34,c.y(.055)+.12,zc+1.50),.75,.24,x+.4)
    return c,O,anime
# geste : images, durée, cadence ; roulis et tangage en degrés, pilonnement en mètres
NAVIRES={'bateau-peche':dict(f=bateau_peche,cadre=(560,560,280,370),roulis=(2.2,1.6,.014),gestes={'marche':dict(n=8,duree=1.6,foulee=1.6),'repos':dict(n=6,duree=2.6),'recolte':dict(n=8,duree=1.9)}),
 'trireme':dict(f=trireme,cadre=(880,860,440,560),roulis=(1.1,.9,.014),gestes={'marche':dict(n=8,duree=1.5,foulee=1.9),'repos':dict(n=4,duree=2.4),'attaque':dict(n=6,duree=1.2,lacher=.60)}),
 'grand-navire':dict(f=grand_navire,cadre=(1160,1160,580,790),roulis=(.7,.6,.012),gestes={'marche':dict(n=8,duree=2.0,foulee=2.1),'repos':dict(n=4,duree=2.8),'attaque':dict(n=8,duree=2.4,lacher=.30)})}
def eau_plate():
    """l'eau cache tout ce qui est sous la flottaison"""
    m,t,p=nt('eau-cache'); h=t.nodes.new('ShaderNodeHoldout'); t.links.new(h.outputs[0],[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0].inputs[0]); o=objet('eau-cache',[(-30,-30,0),(30,-30,0),(30,30,0),(-30,30,0)],[(0,1,2,3)],m,False); o.visible_shadow=False; o.visible_diffuse=False; o.visible_glossy=False; return o
def mer_rebond(c=(.030,.110,.135)): o=objet('mer',[(-9,-9,-.004),(9,-9,-.004),(9,9,-.004),(-9,9,-.004)],[(0,1,2,3)],m_uni('mer',c,.5),False); o.visible_camera=False; o.visible_glossy=False; return o
class Navire:
    def __init__(s,nom):
        if nom.startswith('nor-') and nom not in NAVIRES: import navires_boreens; NAVIRES.update(navires_boreens.NORD)   # la flotte des Boréens
        if nom.startswith('mor-') and nom not in NAVIRES: import navires_morts; NAVIRES.update(navires_morts.MORTS)   # la flotte des Morts-vivants
        if nom.startswith('jun-') and nom not in NAVIRES: import navires_jungle; NAVIRES.update(navires_jungle.JUN)   # la flotte des Océlans
        if nom.startswith('sam-') and nom not in NAVIRES: import navires_samourais; NAVIRES.update(navires_samourais.SAM)   # la flotte des Samouraïs
        s.nom=nom; s.d=NAVIRES[nom]; s.avant=set(bpy.data.objects); s.c,s.fixe,s.anime=s.d['f'](); s.piv=bpy.data.objects.new('pivot',None); s.cap=bpy.data.objects.new('cap',None); sc=bpy.context.scene.collection.objects; sc.link(s.piv); sc.link(s.cap); s.piv.parent=s.cap; s.mob=[]
        perdus=[o for o in bpy.context.scene.objects if o not in s.avant and o not in set(s.fixe) and o not in(s.piv,s.cap)]; print('égarés',len(perdus),{o.name.split('.')[0] for o in perdus} or ''); [bpy.data.objects.remove(o) for o in perdus]
        for o in s.fixe: o.parent=s.piv
    def pose(s,g,i):
        q=s.d['gestes'][g]; x=i/q['n']; bpy.data.batch_remove(s.mob); graine(7); random.seed(7); TRACES.clear(); av=set(bpy.data.objects); m=s.anime(g,x); garde=set(m); bord={o for l in CREW.values() for o in l}; bpy.data.batch_remove(list(set(bpy.data.objects)-av-garde-bord)); bpy.data.batch_remove([e for k in(bpy.data.meshes,bpy.data.curves) for e in k if not e.users]); s.mob=list(garde)
        for o in s.mob: o.parent=s.piv
        r,t,h=s.d['roulis']; s.piv.rotation_euler=(math.radians(t)*sin(tau*x+1.1),math.radians(r)*sin(tau*x),0); s.piv.location=(0,0,h*sin(tau*x+.6)); bpy.context.view_layer.update()
    def tourne(s,k): s.cap.rotation_euler=(0,0,cran(k)*pi/4); bpy.context.view_layer.update()
    def serre(s,sc,marge=10):
        """on ne calcule que le rectangle où est le navire : le reste de l'image est vide"""
        from bpy_extras.object_utils import world_to_camera_view as vue; P=[vue(sc,sc.camera,o.matrix_world@V(c)) for o in s.fixe+s.mob if o.type in('MESH','CURVE') for c in(o.bound_box if o.name in bpy.context.view_layer.objects else ())]; r=sc.render; mx,my=marge/r.resolution_x,marge/r.resolution_y; f=lambda v:min(1,max(0,v))
        r.use_border=True; r.use_crop_to_border=False; r.border_min_x,r.border_max_x=f(min(p.x for p in P)-mx),f(max(p.x for p in P)+mx); r.border_min_y,r.border_max_y=f(min(p.y for p in P)-my),f(max(p.y for p in P)+my)
if __name__=='__main__':
    sys.modules['navires']=sys.modules['__main__']   # navires_boreens.py travaille sur ce module-ci, pas sur une copie
    import time; t0=time.time(); nom,mode=sys.argv[1:3]; matieres_navires(); N=Navire(nom); print('monté',round(time.time()-t0),'s',sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH'),'faces',flush=True)
    if mode in('essai','rendu'):
        sc=eclaire(int(os.environ.get('ECH','14')),int(os.environ.get('COEURS','1'))); appoint(); reflets(sc); mer_rebond(); eau_plate(); sc.render.use_persistent_data=True; sc.cycles.adaptive_threshold=.03; sc.cycles.max_bounces=4; sc.cycles.use_denoising=True; sc.cycles.denoising_quality=os.environ.get('NETTETE','HIGH')
        l,h,ax,ay=N.d['cadre']; camera_jeu(sc,l,h,ax,ay,PX)
    if mode=='essai':
        from PIL import Image; out=sys.argv[4]; r=[]
        for b in sys.argv[3].split(';'):
            g,ks=b.split(':'); g,_,i=g.partition('@'); N.pose(g,int(i or 0))
            for k in ks.split('.'): N.tourne(k); N.serre(sc); sc.render.filepath=out+'_t.png'; bpy.ops.render.render(write_still=True); q=Image.open(out+'_t.png').convert('RGBA'); f=Image.new('RGBA',q.size,(28,96,124,255)); f.alpha_composite(q); r.append(f.convert('RGB').copy()); print(g,k,round(time.time()-t0),'s',flush=True)
        S_=Image.new('RGB',(sum(q.width for q in r),r[0].height)); x=0
        for q in r: S_.paste(q,(x,0)); x+=q.width
        S_.save(out); os.remove(out+'_t.png'); print('FINI',S_.size)

    D_=f'{R_}/sortie/troupes/{nom}'; os.makedirs(D_,exist_ok=True)
    if mode=='rendu':
        if sys.argv[3].startswith('marche:0'):
            import json; T=[i/60 for i in range(61)]; J=dict(flottaison=[[round(N.c.y(t),3),round(N.c.large(t,.02),3)] for t in T if N.c.zk(t)<.02],rames={})
            for g,q in N.d['gestes'].items():
                J['rames'][g]=[]
                for i in range(q['n']): N.pose(g,i); J['rames'][g].append(list(TRACES))
            json.dump(J,open(f'{D_}/eau.json','w'))
        for b in sys.argv[3].split(';'):
            g,ks=b.split(':')
            for i in range(0,N.d['gestes'][g]['n'],int(os.environ.get('PAS','1'))):   # (PAS=2 : une image sur deux, ce que planches_navires.py prend des vues à mi-chemin des grands)
                F=[(k,f'{D_}/{g}_{k}_{i:02d}.png') for k in ks.split('.')]; F=[q for q in F if not os.path.exists(q[1])]
                if not F: continue
                N.pose(g,i)
                for k,f in F: N.tourne(k); N.serre(sc); sc.render.filepath=f[:-4]+'.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(f[:-4]+'.tmp.png',f)
        print('FINI',nom,sys.argv[3],round(time.time()-t0),'s')
    if mode=='reflet':   # vu de sous la surface : retourné de haut en bas, c'est exactement le reflet
        g=sys.argv[3] if len(sys.argv)>3 else 'marche'; N.pose(g,0); sc=eclaire(12,int(os.environ.get('COEURS','1'))); appoint(); reflets(sc); sc.cycles.use_denoising=True; l,h,ax,ay=[q//2 for q in N.d['cadre']]
        for o in bpy.data.objects:
            if o.type=='MESH' and o.data.users==1:
                q=o.matrix_world; b=q.inverted()
                for v in o.data.vertices:
                    w=q@v.co
                    if w.z<0: w.z=0; v.co=b@w
        cam=camera_jeu(sc,l,h,ax,h-ay,PX/2); d=V((0,-cos(ELEV),-sin(ELEV))); ha=V((0,-sin(ELEV),cos(ELEV))); cam.location=ha*(((h-ay)-h/2)/(PX/2))+V((1,0,0))*((l/2-ax)/(PX/2))+d*100; cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
        for k in (sys.argv[4] if len(sys.argv)>4 else '0.1.2.3.4').split('.'): N.tourne(k); sc.render.filepath=f'{D_}/reflet-{g}_{k}.png'; bpy.ops.render.render(write_still=True)
        print('FINI reflet',round(time.time()-t0),'s')
    if mode=='ombre':
        import ombres as Om; Om.W,Om.H,Om.AX,Om.AY={'bateau-peche':(180,130,80,70),'trireme':(290,220,130,120),'grand-navire':(380,290,165,155),'nor-barque':(180,130,80,70),'nor-drakkar':(290,220,130,120),'nor-grand-drakkar':(380,290,165,155),'mor-barque':(180,130,80,70),'mor-galere':(290,220,130,120),'mor-vaisseau':(380,290,165,155),'sam-barque':(180,130,80,70),'sam-jonque':(290,220,130,120),'sam-chateau-flottant':(380,290,165,155),'jun-barque':(180,130,80,70),'jun-pirogue':(290,220,130,120),'jun-temple':(380,290,165,155)}[nom]; Om.F=2; os.makedirs(f'{R_}/sortie/ombres',exist_ok=True)
        def points():
            dg=bpy.context.evaluated_depsgraph_get(); Q=[]
            for o in bpy.context.scene.objects:
                if o.type!='MESH': continue
                m=o.data; m.calc_loop_triangles(); v=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',v); t=np.empty(len(m.loop_triangles)*3,int); m.loop_triangles.foreach_get('vertices',t); W=np.array(o.matrix_world); v=v.reshape(-1,3)@W[:3,:3].T+W[:3,3]
                if len(t): Q.append(Om.semis(v,t.reshape(-1,3),.014))
            return np.concatenate(Q)
        for g,q in N.d['gestes'].items():
            if Om.VIRAGE and g!='marche': continue
            S=[]
            for i in range(q['n']): N.tourne(0); N.pose(g,i); P=points(); P=P[P[:,2]>-.02]; S.append([Om.ombre(P,k) for k in Om.VUES])
            S=np.array(S); S[:,:,1]=0; np.savez_compressed(f'{R_}/sortie/ombres/{nom}-{g}{Om.SUITE}.npz',s=(S*255*.80).round().astype(np.uint8)); print(g,S.shape,round(time.time()-t0),'s',flush=True)
