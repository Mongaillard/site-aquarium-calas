# navires_jungle.py : la flotte des Océlans : la pirogue de la pêcheuse, la pirogue de guerre à tête de jaguar, le temple flottant sur ses deux coques. Chargé par navires.py (mêmes commandes, mêmes noms de gestes).
#   navires.py jun-barque|jun-pirogue|jun-temple essai|rendu|reflet|ombre …
# Repère de navires.py : la proue vers -Y, la flottaison à z=0, une unité par mètre. Les coques sont creusées dans un seul tronc ; l'équipage pagaie face à la proue.
# L'équipage vient de equipage_nor.py : jun-pagaie-g0..7, jun-pagaie-d0..7, jun-pagayeuse0..7, jun-haleuse0..7, jun-pecheuse-repos, jun-barreur, jun-tir0..5, jun-tireuse-repos, jun-lancier-repos, jun-capitaine, jun-pretresse-repos.
from navires_boreens import *
import navires as NV, engins_jungle as EJ, engins_samourais as ES, numpy as np
from engins_jungle import grille,bambous,ligature,frange_e,tapis_,touffe,disque,palmes,flanc,pilier,lien,liane,pierre_,A3,nz
from vivant import m_feu,m_charbon,flammes,braises
import jungle as J
Z_=V((0,0,1))
def prepare():
    if getattr(X,'jun_flotte',False): return
    matieres_bor(); matieres_nor(); av={k:getattr(X,k) for k in('drap',) if hasattr(X,k)}; EJ.X=X; ES.X=X; EJ.mat_jungle(); X.jun_flotte=True; X.nor_nav=True; NV.ALLEGEUR=NV.ALLEGEUR or assemble; [setattr(X,k,v) for k,v in av.items()]
    X.coque_=EJ.TN.bois_('coque-j',(.150,.064,.024),.74,.80); X.coquei=EJ.TN.bois_('coque-i',(.070,.030,.013),.86,.70); X.bord=X.bjs; X.planche=EJ.TN.bois_('planche-j',(.165,.082,.038),.80,.60); X.pontb=X.planche; X.vmousse=EJ.JO.feuille_m('mousse-j',(.105,.135,.016),(.190,.215,.036)) if hasattr(EJ,'JO') else __import__('jungle_ouvriers').feuille_m('mousse-j',(.105,.135,.016),(.190,.215,.036)); X.clin=X.bj; X.boisc2=X.bjc; X.poutre=X.bj; X.cordage=X.corde_; X.dore=X.jade; X.paille=X.natte; X.feu=m_feu(); X.charbon=m_charbon()
    X.cuite=m_uni('cuite-j',(.255,.072,.030),.72,0,.35); X.creme=m_uni('creme-j',(.50,.40,.25),.80,0,.25); X.stuc=m_uni('stuc-j',(.215,.022,.018),.85,0,.45); X.noirj=m_uni('noir-j',(.010,.008,.007),.95); X.lianeb=m_uni('liane-b',(.075,.090,.022),.8); X.calebasse=m_uni('calebasse',(.33,.155,.040),.45,0,.45)
# ============ LA COQUE CREUSÉE DANS UN TRONC
class Monoxyle(NV.Coque):
    """une pirogue taillée dans un seul tronc : flancs presque droits, les deux bouts relevés en plate-forme épaisse"""
    def __init__(s,L_,B,H,T,av,ar,bout=.20,fin=3.,bond=4.,galbe=5.,ep=.13): super().__init__(L_,B,H,T,av,ar); s.bout,s.fin,s.bond,s.galbe,s.ep=bout,fin,bond,galbe,ep
    def w(s,t): q=abs(2*t-1); return (s.B-s.bout)/2*max(0,1-q**s.fin)**.75+s.bout/2
    def zs(s,t): q=2*t-1; return s.H+(s.av if q>0 else s.ar)*abs(q)**s.bond
    def zk(s,t): q=abs(2*t-1); return -s.T+(s.T+s.zs(t)-s.ep)*q**s.galbe
def creusee(c,e=.055,sol=.045,pleins=(.075,.080),n=72,g=1):
    """la coque : le dehors taillé à l'herminette, la lèvre épaisse, le creux ; pleins : la longueur (en t) des deux bouts laissés pleins"""
    R=np.random.default_rng(g); a=R.uniform(0,tau,6); U_=[0,.05,.12,.22,.34,.48,.62,.76,.88,.965,1.]; W=np.linspace(0,1,10)[1:-1]; vs=[]; li=lambda q:min(1,max(0,q))**2*(3-2*min(1,max(0,q)))
    for i in range(n+1):
        t=i/n; z1=c.zs(t); d=(z1-sol)*li((t-pleins[1])/.07)*li((1-pleins[0]-t)/.07); y=c.y(t)
        def dehors(u,s): p=c.p(t,u,s); k=.0045*sin(t*71+u*9+a[0])+.0035*sin(t*133-u*17+a[1]+s); return (p.x*(1+k/max(.05,c.w(t))),y,p.z-(.010 if u==1 else 0))
        r=[dehors(u,-1) for u in U_[::-1]]+[dehors(u,1) for u in U_[1:]]; wi=max(.012,c.w(t)-e)
        r+=[(c.w(t)-.012,y,z1+.006),(wi+.008,y,z1+.004)]+[(wi*cos(pi*w)*(abs(cos(pi*w))**-.45 if abs(cos(pi*w))>1e-3 else 0),y,z1-.004-d*sin(pi*w)**.55) for w in W]+[(-wi-.008,y,z1+.004),(-c.w(t)+.012,y,z1+.006)]; vs.append(r)
    m=len(vs[0]); P=[(x,z,-y) for r in vs for x,y,z in r]; fs=[(i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j) for i in range(n) for j in range(m)]+[tuple(range(m))[::-1],tuple(n*m+j for j in range(m))]; o=objet('tronc',P,fs,X.coque_); o.data.attributes.new('repos','FLOAT_VECTOR','POINT').data.foreach_set('vector',(np.array(P,'f4')*.42+g).ravel()); o.data.materials.append(X.coquei); no=2*len(U_)-1
    for q in o.data.polygons:
        if len(q.vertices)==4 and no+1<=q.index%m<m-2 and q.index<n*m: q.material_index=1
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); hasattr(o.data,'shade_auto_smooth') and o.data.shade_auto_smooth(angle=.9); o.matrix_basis=M.Rotation(pi/2,4,'X'); return [o]
def bande_c(c,u0,u1,mat,t0,t1,rep=3.,off=.007,n=80,cotes=(-1,1)):
    """une bande peinte le long du flanc ; rep : la longueur du motif, en hauteurs de bande"""
    O=[]; T=np.linspace(t0,t1,n+1); P=np.array([c.p(t,(u0+u1)/2,1)[:] for t in T]); s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; h=(c.zs((t0+t1)/2)-c.zk((t0+t1)/2))*(u1-u0)
    for s in cotes: O.append(grille('bande',lambda u,v:A3(*c.p(t0+(t1-t0)*(u if s<0 else 1-u),u0+(u1-u0)*v,s,off)),n,4,mat,lambda u,v:(np.interp(u if s<0 else 1-u,np.linspace(0,1,n+1),s_)/(h*rep),v)))
    return O
def lisse_c(c,u,r,mat,off=.008,t0=.03,t1=.97,n=60): return [tube('lis',[c.p(t0+(t1-t0)*i/n,u,s,off) for i in range(n+1)],r,mat,res=2) for s in(-1,1)]
def lie_lisse(c,ts,s_=(-1,1),e=.012,k=4):
    """des tours de corde autour de la lèvre de la coque"""
    O=[]
    for t in ts:
        for s in s_:
            for i in range(k): q=c.p(t+(i-k/2)*.0045,1,s); O.append(tube('tl',[q+V((s*(.022),0,-.085)),q+V((s*.022,0,.0)),q+V((s*.004,0,.022)),q+V((-s*.052,0,.020)),q+V((-s*.066,0,-.02)),q+V((-s*.062,0,-.085))],e*.62,X.corde_,res=1))
    return O
def banc(c,t,z,l=.16,ep=.035,mat=None): w=c.large(t,z)-.035; return madriers('banc',[((-w,c.y(t),z),(w,c.y(t),z),l,ep)],mat or X.planche,.010)
def eventail(p,k=-1,s=1.,av=.42,g=60,n=(13,10,8),ouv=74):
    """la gerbe de plumes debout : les grandes bleues du camp, les rouges, les vertes ; k : le sens où elle se penche (-1 vers la proue)"""
    B_,R_,V_=[],[],[]; r=math.radians
    for i in range(n[0]): q=r(-ouv+2*ouv*i/(n[0]-1)); d=nz((sin(q),k*av,cos(q))); B_.append((tuple(d*.03),tuple(d),(0,k,-.2),.46*(1-.16*abs(sin(q))),.040,(-.10,-.18*sin(q))))
    for i in range(n[1]): q=r(-ouv*.9+1.8*ouv*i/(n[1]-1)); d=nz((sin(q),k*(av+.2),cos(q))); R_.append((tuple(A3(0,k*.02,0)+d*.02),tuple(d),(0,k,-.2),.27,.031,(-.08,-.12*sin(q))))
    for i in range(n[2]): q=r(-ouv*.8+1.6*ouv*i/(n[2]-1)); d=nz((sin(q),k*(av+.38),cos(q))); V_.append((tuple(A3(0,k*.035,0)+d*.01),tuple(d),(0,k,-.2),.165,.026,(-.06,0)))
    return ici([J.plumes('crb',B_,X.pl_b,g,pointue=True),J.plumes('crr',R_,X.pl_r,g+2,pointue=True),J.plumes('crv',V_,X.pl_v,g+4,pointue=True)]+disque(A3(0,k*.075,0),(0,k,.15),.085,.05),tuple(p),0,s)
def toile_t(l,h,phase=0.,amp=.03,g=1):
    """une tenture du camp pendue à sa barre : le glyphe d'or, la frange ; elle pend de (0,0,0), dans le plan XZ, et bat vers +Y"""
    f=lambda u,v:A3((u-.5)*l*(1+.02*v),-.045+amp*v*(1.2*sin(v*4.2-phase*tau+u*1.4)+.6*sin(u*6+v*3-phase*tau)-1.),-h*v); return [grille('ten',f,14,22,X.tenture_s,lambda u,v:(u,1-v),ep=.012),frange_e([tuple(f(i/16,1)) for i in range(17)],.075,graine_=g)]
def hampe_j(h,l): return bambous((0,0,0),(0,0,h),.022,1,.26)+bambous((-l/2-.07,-.03,h-.10),(l/2+.07,-.03,h-.10),.016,1,.18)+ligature((0,0,h-.18),(0,0,h-.02),.5,.030,.09,None,.009)+EJ.lot(touffe((l/2+.05,-.03,h-.12),.62,7))+EJ.lot(touffe((-l/2-.05,-.03,h-.12),.62,9))
def jarre(p,r=.12,h=.26,g=0): m=(X.cuite,X.creme)[g%2]; b=(X.creme,X.cuite)[g%2]; pr=lambda z:r*(.52+.52*sin(pi*min(1,z*1.08+.02))**.8) if z<.86 else r*(.62+.9*(z-.86)); return [rond('jarre',p,[(.001,0)]+[(pr(z),h*z) for z in np.linspace(.0,1,16)]+[(r*.60,h*.99),(r*.52,h*.90),(.001,h*.82)],m,22)]+[rond('jb',(p[0],p[1],p[2]),[(pr(z)+.002,h*z) for z in np.linspace(a,b_,4)],b,22) for a,b_ in((.36,.42),(.56,.68))]
def calebasse(p,r=.075): return [rond('cal',p,[(.001,0),(r*.7,r*.12),(r,r*.75),(r*.86,r*1.4),(r*.40,r*2.0),(r*.34,r*2.5),(r*.40,r*2.8),(.001,r*2.82)],X.calebasse,16),rond('cor',(p[0],p[1],p[2]+r*1.95),[(r*.44,0),(r*.50,r*.1),(r*.44,r*.2)],X.corde_,12)]
def pagayeurs(c,T_,pl,g,x,s_=.60,noms=('jun-pagaie-g','jun-pagaie-d'),cotes=(1,-1),dec=0.,port=.445,dx=0.):
    """les rangs de pagayeurs, face à la proue, chacun de son côté ; au repos, la pagaie sort de l'eau"""
    ph=(x+dec)%1 if g=='marche' else .74+.02*sin(tau*x); i_=int(round(ph*8))%8; O=[]
    for t in T_:
        for s in cotes:
            x0,y0=s*(c.w(t)+.015-port*s_),c.y(t); O+=NV.homme(f'{noms[0] if s>0 else noms[1]}{i_}',(x0,y0,pl),0,s_)
            if g=='marche' and i_/8<.52: av=.5+.5*cos(pi*i_/8/.52); lo,up=A3(s*.475,-.215-.40*av,.80),A3(s*.155,-.350-.21*av,1.300); d=nz(lo-up); k=(up[2]+pl/s_)/-d[2]; e=up+d*min(k,1.9); NV.TRACES.append((round(dx+x0+float(e[0])*s_,3),round(y0+float(e[1])*s_,3)))      # la pelle entre dans l'eau : l'écume s'y pose
    return O
# ============ LA PIROGUE DE LA PÊCHEUSE
def barque():
    prepare(); graine(701); random.seed(701); c=Monoxyle(3.55,1.12,.40,.20,.30,.26,.24,3.0,4.,5.); O=creusee(c,.052,.05,(.085,.080),64,3); pl=.055
    O+=bande_c(c,.70,.93,X.frise,.10,.90,3.)+lisse_c(c,.675,.0085,X.frg,.010,.10,.90)+lie_lisse(c,(.245,.395,.60,.775))
    for t in(.225,.42,.745): O+=banc(c,t,.335)
    b=c.p(.985,1); a=c.p(.015,1); O+=ici(eventail((0,0,0),-1,.72,.55,60,(11,9,7)),(0,b.y+.13,b.z+.02))+ici(eventail((0,0,0),1,.52,.60,70,(9,7,5)),(0,a.y-.12,a.z+.01))
    # l'abri de palmes sur ses arceaux de bambou
    y0,y1=c.y(.690),c.y(.525); w=.50; zb=.40; hh=.56; A_=lambda q,y,d=0:A3((w+d)*cos(q),y,zb+(hh+d)*max(0,sin(q))**.85); O+=[tube('arc',[tuple(A_(pi*i/16,y,-.012)) for i in range(17)],.015,X.bamb,res=2) for y in(y0+.02,(y0+y1)/2,y1-.02)]+[tube('arl',[tuple(A_(q,y0-.03,-.02)),tuple(A_(q,y1+.03,-.02))],.011,X.bamb,res=1) for q in np.linspace(.25,pi-.25,7)]; R=np.random.default_rng(5); L_=[]
    for s in(-1,1):
        for k in range(8):
            q0=(pi/2)*(k+.2)/8.; n=17
            for i in range(n):
                y=y0+.0+(y1-y0)*(i+R.uniform(.1,.9))/n; q=q0+R.uniform(-.05,.05); q_=q if s>0 else pi-q; e=.010+.003*k+R.uniform(0,.010); p=A_(q_,y,e); d=nz(A_(q_-s*.12,y,e)-A_(q_,y,e)); no=nz((cos(q_)*hh,0,sin(q_)*w)); sg=(y-(y0+y1)/2)/((y1-y0)/2); d=nz(d+A3(0,1,0)*(.45*sg**3+R.normal(0,.18))+no*R.uniform(.02,.14)); L_.append((tuple(p),tuple(d),tuple(no),R.uniform(.24,.34),R.uniform(.018,.027),(-.10-R.uniform(0,.10),R.normal(0,.08))))
    O+=palmes(L_,31)+[grille('fond',lambda u,v:A_(pi*u,y0+.02+(y1-y0-.04)*v,-.004),18,4,X.palmes[2])]+[tube('fai',[tuple(A_(pi/2,y0+(y1-y0)*i/12,.035)) for i in range(13)],.017,X.corde_,res=2)]
    O+=[grille('drp',lambda u,v:A_(pi*(.5+(v-.5)*.46),y0+.17+(y1-y0-.34)*u,.045+.008*sin(v*9+u*4)),16,18,X.frise,lambda u,v:(v*2.0,u),ep=.012)]
    # la pêche, le maïs, les jarres, les calebasses, le filet de rechange
    O+=NV.panier((.24,c.y(.335),pl),.135,.15,12)+NV.panier((-.26,c.y(.34),pl),.115,.13,9)+jarre((.17,c.y(.815),pl+.02),.095,.21,0)+jarre((-.10,c.y(.835),pl+.03),.080,.17,1)+calebasse((.05,c.y(.79),pl+.02),.055)+NV.rouleau((-.16,c.y(.775),pl+.02),.075,4)+NV.tas_filet((-.02,c.y(.285),pl+.01),.30)
    O+=[tube('gaule',[c.p(.30,1,-1,-.03)+V((0,0,.02)),c.p(.52,1,-1,-.02)+V((0,0,.04)),c.p(.78,1,-1,-.03)+V((0,0,.03))],.013,X.bamb,res=2)]
    def anime(g,x):
        fe=g=='recolte'; Q=pagayeurs(c,(.180,),pl,g,x,.80,cotes=(-1,))
        if fe: Q+=NV.homme(f'jun-haleuse{int(round(x*8))%8}',(.09,c.y(.455),pl),pi/2,.80)+NV.filet_pendu(c,.36,.58,1,x)
        else: Q+=pagayeurs(c,(.745,),pl,g,x,.80,('jun-pagayeuse','jun-pagayeuse'),(1,))
        return Q
    return c,O,anime
# ============ LA PIROGUE DE GUERRE
def hutte(ouvert=False,g=3):
    """la hutte de palmes du bélier, sans ses roues : le plancher à z=0, 1.9 de large, 3 de long"""
    xs=.64; O=[]; zt=1.66
    for s in(-1,1):
        for y in(-1.20,0.,1.20): a,b=(s*xs,y,0),(s*(xs-.01),y,zt+.05); O+=[pilier(a,b,.070,X.bj,40+int(y*3)+s)]+lien(a,b,.80,.072,l=.17,e=.0150)
        a,b=(s*xs,-1.50,zt),(s*xs,1.50,zt); O+=[pilier(a,b,.055,X.bj,13+s)]
        if not ouvert:
            for j,(y0,y1) in enumerate(((-1.125,-.075),(.075,1.125))): O+=flanc(s,y0,y1,.42,1.18,g+j+s*2)
        for i,y in enumerate((-1.25,-.10,.10,1.25)): O+=EJ.lot(touffe((s*(xs+.10),y,zt-.02),1.15,90+i+s))
    return O+EJ.toit_palmes()
def pirogue():
    prepare(); graine(702); random.seed(702); c=Monoxyle(6.7,1.36,.50,.26,.40,.46,.40,3.2,4.5,6.,.20); O=creusee(c,.062,.075,(.075,.075),96,5); pl=.09
    O+=bande_c(c,.70,.92,X.frise,.075,.925,3.,n=130)+lisse_c(c,.675,.011,X.frg,.010,.07,.93,90)+lisse_c(c,.945,.011,X.frg,.010,.07,.93,90)+lie_lisse(c,(.205,.275,.345,.655,.725),e=.013)
    b=c.p(.975,1); a=c.p(.025,1)
    # la proue : la tête de jaguar de pierre, son collier de cordes, sa gerbe de plumes
    t=patine(pierre_('jaguar',None if EJ.FIN else .0110),(.56,.54,.50)); t.matrix_basis=M.Translation((0,b.y+.02,b.z+.215))@M.Scale(.66,4); O+=[t]+ici(eventail((0,0,0),-1,.98,.30,60),(0,b.y+.17,b.z+.42))+[tube('col',[(.235*cos(q)*(abs(cos(q))**-.35 if abs(cos(q))>.01 else 0),b.y+.135+.012*(q/tau%1),b.z+.20+.285*sin(q)*(abs(sin(q))**-.35 if abs(sin(q))>.01 else 0)) for q in np.linspace(0,tau*3,90)],.017,X.corde_,res=2)]
    O+=madriers('socle',[((0,b.y+.32,b.z-.02),(0,b.y-.10,b.z-.02),.36,.07)],X.bjs,.012)
    # la poupe : l'éventail couché vers l'arrière, la grande bannière du camp
    O+=ici(eventail((0,0,0),1,.80,.55,70),(0,a.y-.13,a.z+.03)); yb=c.y(.088); O+=ici(hampe_j(1.95,.46),(0,yb,c.zs(.088)-.10),G)
    # la hutte au milieu, les tapis jetés sur le bord, les glands
    yh=c.y(.500); O+=ici(hutte(),(0,yh,pl+.10),0,.52)
    for s in(-1,1):
        for i,t_ in enumerate((.170,.500,.835)): q=c.p(t_,1,s,-.028); O+=EJ.lot(tapis_((q.x,q.y,q.z+.0),.46 if i!=1 else .62,.40,.13,.042,s*pi/2-(0,0,0)[i],15+i+s))
        for i,t_ in enumerate((.135,.235,.312,.692,.762,.872)): q=c.p(t_,.96,s,.035); O+=EJ.lot(touffe(q,.62,120+i+s))
    T_=(.195,.270,.345,.655,.725)
    for t_ in T_: O+=banc(c,t_+.002,.355,.15)
    # le pont avant des tireuses
    O+=NV.pont(c,.40,.775,.915,.085,.055,X.planche); O+=jarre((-.24,c.y(.590)-.0,pl+.02),.085,.19,0)+NV.rouleau((.20,c.y(.600),pl+.01),.085,4)+calebasse((.02,c.y(.592),pl+.02),.05)
    g_,m_=gouvernail_n(c,.085,-1,1.0,.026,.405+.98*.62); O+=g_+madriers('arr',[((-.30,c.y(.115)+.0,.385),(.30,c.y(.115),.385),.34,.04)],X.planche,.008)
    def anime(g,x):
        Q=pagayeurs(c,T_,pl,g,x,.60)+NV.homme('jun-barreur',(m_.x+.36*.62,m_.y+.24*.62,.405),0,.62)+NV.homme('jun-capitaine',(.0,yh-1.62*.52-.16,pl+.02),0,.62)
        for i,(xx,t_,r) in enumerate(((-.21,.795,.35),(.22,.805,-.35),(.0,.885,.05))): Q+=NV.homme(f'jun-tir{int(round(x*6))%6}' if g=='attaque' else 'jun-tireuse-repos',(xx,c.y(t_),.42),0 if g=='attaque' else r,.62)
        return Q+ici(toile_t(.46,.98,x,.055,3),(0,yb,c.zs(.088)+1.74),G)
    return c,O,anime
# ============ LE TEMPLE FLOTTANT
_BL=None
def blocs(L_,g=1,b=.014,coul=(.150,.125,.094),var=.24,mousse=.75,nom='pierres',jeu=.004):
    """des pierres taillées en un seul maillage : chacune par ses huit coins (bas : 0-3, haut : 4-7, en tournant), arêtes abattues, sa teinte, la mousse sur le dessus et au pied"""
    from jungle_taille import attribut
    global _BL
    if _BL is None:
        S_=[(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]; ix={s:i for i,s in enumerate(S_)}; vo=[[ix[tuple(-v if k==a else v for k,v in enumerate(s))] for a in range(3)] for s in S_]; V_=lambda i,a:3*i+a; F=[]
        for a in range(3):
            u,w=[k for k in range(3) if k!=a]
            for s in(-1,1):
                q=[]
                for x,y in((-1,-1),(1,-1),(1,1),(-1,1)): t=[0,0,0]; t[a]=s; t[u]=x; t[w]=y; q.append(V_(ix[tuple(t)],a))
                F.append(q)
        for a in range(3):
            u,w=[k for k in range(3) if k!=a]
            for x in(-1,1):
                for y in(-1,1): t=[0,0,0]; t[u]=x; t[w]=y; t[a]=-1; i=ix[tuple(t)]; t[a]=1; j=ix[tuple(t)]; F.append([V_(i,u),V_(j,u),V_(j,w),V_(i,w)])
        for i in range(8): F.append([V_(i,0),V_(i,1),V_(i,2)])
        P=np.array(S_,float); D=np.array([[sum((P[vo[i][k]]-P[i])*.1 for k in range(3) if k!=a)+P[i] for a in range(3)] for i in range(8)]).reshape(-1,3)
        for q in F:
            n=np.cross(D[q[1]]-D[q[0]],D[q[2]]-D[q[0]])
            if n@D[q].mean(0)<0: q.reverse()
        _BL=(np.array(vo),F)
    vo,F=_BL; R=np.random.default_rng(g); vs=[];fs=[];C=[]; m0=np.array(coul)
    for k,Q in enumerate(L_):
        Q=np.array(Q,float); Q=Q+(Q.mean(0)-Q)*jeu/ max(.02,np.linalg.norm(Q[0]-Q[6])/2)+R.normal(0,b*.16,(8,3)); E_=Q[vo]-Q[:,None]; ln=np.linalg.norm(E_,axis=2,keepdims=True); E_=E_/np.maximum(ln,1e-6)*np.minimum(b*R.uniform(.7,1.35),ln*.45); D=(Q[:,None]+E_.sum(1,keepdims=True)-E_).reshape(-1,3); o=len(vs)*24; vs.append(D); fs+=[tuple(o+i for i in f) for f in F]; C.append(np.tile(m0*(1+R.normal(0,var))*(1+R.normal(0,.035,3)),(24,1)))
    P=np.concatenate(vs); C=np.clip(np.concatenate(C),.004,.9); Zr=P[:,2]; n=EJ.__dict__.get('_br') or __import__('gardien_forme').bruit; q=n(P,.22,g%50,3); mo=np.clip((q-.02)*2.4,0,1)*mousse; C=C*(1-mo[:,None])+np.array((.070,.085,.016))*mo[:,None]*(1.15+.4*n(P,.05,(g+7)%50,2))[:,None]
    o=objet(nom,P.tolist(),fs,X.ruine,False); o.data.attributes.new('repos','FLOAT_VECTOR','POINT').data.foreach_set('vector',P.astype('f4').ravel()); c=o.data.color_attributes.new('robe','FLOAT_COLOR','POINT'); c.data.foreach_set('color',np.c_[np.clip(C,.003,.9),np.ones(len(P))].astype('f4').ravel()); attribut(o,'jade',np.zeros(len(P))); attribut(o,'mousse',mo); return o
def pave(x0,x1,y0,y1,z0,z1): return [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
def assises(hx,hy,yc,z0,z1,talus,rangs,lb,ep=.12,g=1,saute=None):
    """une ceinture de murs en talus, par rangs de pierres décalées ; talus : le retrait en haut"""
    R=np.random.default_rng(g); L_=[]
    for r in range(rangs):
        a,b=r/rangs,(r+1)/rangs; za,zb=z0+(z1-z0)*a,z0+(z1-z0)*b
        for k,(l,h) in enumerate(((hx,hy),(hy,hx),(hx,hy),(hy,hx))):
            n=max(2,int(round(2*l/lb))); X_=np.linspace(-1,1,n+1); X_[1:-1]+=(.5/n*(1 if r%2 else -1)*.5)*2*.5+R.uniform(-.10,.10,n-1)/n
            for i in range(n):
                def pt(u,d,t): e=talus*t; x=u*(l-e); y=-(h-e)+d; return x,y
                q=[]
                for t,z in((a,za),(b,zb)):
                    for u,d in((X_[i],0),(X_[i+1],0),(X_[i+1],ep),(X_[i],ep)): u_=u*(1-(ep/(l) if d and abs(u)>.999 else 0)); x,y=pt(u_,d,t); q.append((x,y,z))
                q=[{0:(x,y),1:(-y,x),2:(-x,-y),3:(y,-x)}[k]+(z,) for x,y,z in q]; q=[(x,y+yc,z) for x,y,z in q]; c_=np.mean(q,0)
                if saute and saute(c_): continue
                L_.append(q)
    return L_
def dalles(x0,x1,y0,y1,z,ep=.05,l=.26,g=1):
    R=np.random.default_rng(g); nx,ny=max(1,round((x1-x0)/l)),max(1,round((y1-y0)/l)); return [pave(x0+(x1-x0)*i/nx,x0+(x1-x0)*(i+1)/nx,y0+(y1-y0)*j/ny,y0+(y1-y0)*(j+1)/ny,z-ep,z+R.uniform(-.004,.004)) for i in range(nx) for j in range(ny)]
def grecque_p(l,h,ep,n,mat):
    """la frise en relief : des clés carrées qui se suivent ; dans le plan XZ, contre y=0, vers -Y"""
    e=h*.17; B=[]; w=l/n
    for i in range(n): x=-l/2+w*(i+.5); B+=[((x,-ep/2,h-e/2),(w*.44,ep/2,e/2),0),((x-w*.44+e/2,-ep/2,h/2),(e/2,ep/2,h/2),0),((x-w*.06,-ep/2,e/2),(w*.38,ep/2,e/2),0),((x+w*.32-e/2,-ep/2,h*.32),(e/2,ep/2,h*.32),0),((x+w*.12,-ep/2,h*.60),(w*.20,ep/2,e/2),0)]
    return [amas('grecque',B,mat,.003)]
def brasero_p(p,s=1.):
    """le socle de pierre et la vasque noire ; les flammes viennent à part"""
    return ici([blocs([pave(-.17,.17,-.17,.17,0,.15),pave(-.14,.14,-.14,.14,.15,.36),pave(-.18,.18,-.18,.18,.36,.44)],33,.012,mousse=.5),rond('vasque',(0,0,.44),[(.07,0),(.09,.03),(.07,.05),(.17,.11),(.205,.185),(.200,.200),(.175,.200),(.13,.13),(.001,.12)],X.noirj,20)]+braises((0,0,.575),.12,9,.045),p,0,s)
def feu_p(p,s,x,g): graine(900+g*8+int(round(x*8))%8); return ici(flammes((0,0,.57),.13,.40,8),p,0,s)
def mousses(L_,g=1):
    """des touffes de mousse et de lierre qui pendent d'une corniche : (point, dehors, longueur)"""
    R=np.random.default_rng(g); F_=[]
    for p,n,l in L_:
        p,n=A3(*p),nz(n); t=np.cross(n,A3(0,0,1)); w=R.uniform(.05,.12)
        for i in range(int(10+l*70)):
            u=R.normal(0,.5); k=R.uniform(0,1); h=l*k*max(0,1-abs(u)*.8); d=nz(A3(0,0,-1)+n*R.uniform(.15,.9)+t*R.normal(0,.45)); F_.append((tuple(p+t*u*w-A3(0,0,h)+n*(.010+.012*k)),tuple(d),tuple(nz(n+A3(0,0,.6))),R.uniform(.035,.070),R.uniform(.012,.020),(-.15,R.normal(0,.1))))
    return [J.plumes('mou',F_,X.vmousse,g,pointue='feuille')]
def corniche(hx,hy,yc,z,n,g,l=.16,vide=None):
    R=np.random.default_rng(g); O=[]
    for k,(a,b) in enumerate(((hx,hy),(hy,hx),(hx,hy),(hy,hx))):
        for i in range(n):
            u=(i+R.uniform(.1,.9))/n*2-1; q=(u*a,-b,z); d=(0,-1,0); c,s=[(1,0),(0,1),(-1,0),(0,-1)][k]; P=(q[0]*c-q[1]*s,q[0]*s+q[1]*c+yc,z); D=(d[0]*c-d[1]*s,d[0]*s+d[1]*c,0)
            if vide and vide(P): continue
            O.append((P,D,l*R.uniform(.3,1.25)))
    return O
def patine(o,f):
    """la même pierre, plus sombre : au soleil du large elle blanchirait"""
    c=o.data.color_attributes['robe'].data; v=np.empty(len(c)*4,'f4'); c.foreach_get('color',v); v=v.reshape(-1,4); v[:,:3]*=np.asarray(f); c.foreach_set('color',v.ravel()); return o
def fougere(p,r=.22,n=9,g=1,a=0.,ouv=tau):
    R=np.random.default_rng(g); L_=[]
    for i in range(n): q=a+ouv*(i+R.uniform(.2,.8))/n-ouv/2; d=nz((cos(q),sin(q),R.uniform(.55,1.3))); L_.append((tuple(d*.01),tuple(d),tuple(nz(A3(0,0,1)-d*d[2]*.6)),r*R.uniform(.8,1.2),r*.13,(-.32,R.normal(0,.08))))
    return ici([J.plumes('fou',L_,X.palmes[(g*7)%3],g,pointue='feuille')],tuple(p))
class Jumelles(Monoxyle):
    """les deux coques vues de l'eau comme une seule : la ligne d'écume en fait le tour"""
    def large(s,t,z): return s.ec+super().large(t,z)
def temple():
    prepare(); graine(703); random.seed(703); xc=1.06; c=Monoxyle(7.3,.98,.56,.30,.34,.42,.42,3.4,4.5,6.,.24); O=[]; H1=creusee(c,.060,.09,(.10,.09),96,7)+bande_c(c,.70,.92,X.frise,.09,.91,3.,n=130)+lisse_c(c,.675,.011,X.frg,.010,.08,.92,90)+lisse_c(c,.945,.011,X.frg,.010,.08,.92,90)
    pl=.105; zp=.86; b=c.p(.975,1); a_=c.p(.025,1); T_=(.175,.245,.735,.800,.865)
    H2=[o.copy() for o in H1]; [bpy.context.collection.objects.link(o) for o in H2]
    for s in(-1,1):
        q=H1 if s<0 else H2
        t=patine(pierre_('serpent',None if EJ.FIN else .0110),(.58,.56,.52)); t.matrix_basis=M.Translation((0,b.y+.13,b.z+.225))@M.Scale(.78,4); q+=[t]+[tube('col',[(.245*cos(k)*(abs(cos(k))**-.35 if abs(cos(k))>.01 else 0),b.y+.30+.012*(k/tau%1),b.z+.02+.21*sin(k)*(abs(sin(k))**-.35 if abs(sin(k))>.01 else 0)) for k in np.linspace(0,tau*3,90)],.015,X.corde_,res=2)]
        q+=ici(eventail((0,0,0),1,.80,.45,70+s),(0,a_.y-.12,a_.z+.03))+[o for t_ in T_ for o in banc(c,t_+.002,.385,.15)]+[o for i,t_ in enumerate((.13,.21,.77,.90)) for o in EJ.lot(touffe(c.p(t_,.96,s,.035),.62,140+i+s))]
        O+=ici(q,(s*xc,0,0))
    # le plancher : des traverses de bambou sur les deux coques, des madriers, la frise du camp tout autour
    xb,ya,yb=1.62,-2.10,2.18; O+=[o for y in np.linspace(ya+.12,yb-.12,9) for o in bambous((-xb-.10,y,zp-.155),(xb+.10,y,zp-.155),.052,1,.30)]+madriers('longeron',[((s*x,ya-.05,zp-.080),(s*x,yb+.05,zp-.080),.10,.075) for s in(-1,1) for x in(.55,1.06,1.55)],X.bj,.010)
    O+=[amas('plancher',[((0,ya+(yb-ya)*(i+.5)/34,zp-.020),(xb,(yb-ya)/68-.004,.022),0) for i in range(34)],X.planche,.004)]
    for s in(-1,1): f=lambda u,v:A3(s*(xb+.022+.012*v*(1+sin(u*31))),ya+(yb-ya)*(u if s>0 else 1-u),zp+.004-.225*v); O+=[grille('jupe',f,60,6,X.frise,lambda u,v:(u*(yb-ya)/(.225*3),1-v),ep=.012),frange_e([tuple(f(i/60,1)) for i in range(61)],.070,graine_=5+s)]
    for k,y in((-1,ya),(1,yb)): f=lambda u,v:A3((u-.5)*2*xb*(1 if k<0 else -1),y+k*(.022+.012*v*(1+sin(u*27))),zp+.004-.225*v); O+=[grille('jupe',f,44,6,X.frise,lambda u,v:(u*2*xb/(.225*3),1-v),ep=.012),frange_e([tuple(f(i/44,1)) for i in range(45)],.070,graine_=7+k)]
    O+=[tube('lisb',[(s*xb,ya-.02,zp+.012),(s*xb,yb+.02,zp+.012)],.022,X.corde_,res=2) for s in(-1,1)]+[tube('lisb',[(-xb-.02,y,zp+.012),(xb+.02,y,zp+.012)],.022,X.corde_,res=2) for y in(ya,yb)]
    # la pyramide : trois degrés en talus, leurs corniches, l'escalier et ses rampes
    yc=.66; hd=.345; D=[(1.16,1.24),(.94,1.02),(.72,.80)]; S0=zp+3*hd; sw=.36; P_=[]
    for i,(hx,hy) in enumerate(D):
        z=zp+i*hd; P_+=assises(hx,hy,yc,z,z+hd-.075,.075,2 if i else 3,.27,.13,11+i,lambda q:abs(q[0])<sw-.10 and q[1]<yc-.3); hx2,hy2=hx-.010,hy-.010; nxt=(D[i+1] if i<2 else(.0,.0)); e=.30
        P_+=[p for p in dalles(-hx2,hx2,yc-hy2,yc+hy2,z+hd,.075,.245,21+i) if i==2 or not(max(abs(x) for x,_,_ in p)<nxt[0]-.12 and max(abs(y-yc) for _,y,_ in p)<nxt[1]-.12)]
    O.append(blocs(P_,41)); n=13; yf=yc-D[2][1]+.02; pas=(S0-zp)/n; run=1.02/n; O.append(blocs([pave(-sw+2*sw*j/3,-sw+2*sw*(j+1)/3,yf-run*(n-i),yf-run*(n-i-1)+.05,zp+pas*i-.02,zp+pas*(i+1)) for i in range(n) for j in range(3)],42,.010,(.165,.138,.104),mousse=.45))
    for s in(-1,1):
        x0,x1=s*sw,s*(sw+.135); L_=[]
        for i in range(5): u0,u1=i/5,(i+1)/5; A_=lambda u,z:(yf-1.02*(1-u)-.10,zp+(S0-zp)*u+z); ya0,za0=A_(u0,.075); ya1,za1=A_(u1,.075); L_.append([(min(x0,x1),ya0,zp-.0 if i==0 else za0-.30),(max(x0,x1),ya0,zp if i==0 else za0-.30),(max(x0,x1),ya1,za1-.30),(min(x0,x1),ya1,za1-.30),(min(x0,x1),ya0,za0),(max(x0,x1),ya0,za0),(max(x0,x1),ya1,za1),(min(x0,x1),ya1,za1)])
        O.append(blocs(L_,43+s,.014,(.180,.150,.114),mousse=.55))
    # le temple rouge, sa porte, sa frise blanche, ses créneaux
    tx,ty,tz=.54,.47,.50; yt=yc+.17; W_=assises(tx,ty,yt,S0,S0+tz,.025,4,.21,.09,51,lambda q:abs(q[0])<.15 and q[1]<yt-.2 and q[2]<S0+.42); O.append(blocs(W_,52,.008,(.215,.030,.022),.20,.22)); O.append(boite('dedans',-tx+.08,tx-.08,yt-ty+.09,yt+ty-.08,S0,S0+tz,X.noirj,0))
    O.append(blocs([pave(s*.17-.045,s*.17+.045,yt-ty-.030,yt-ty+.07,S0,S0+.40) for s in(-1,1)]+[pave(-.26,.26,yt-ty-.040,yt-ty+.07,S0+.40,S0+.485)],53,.009,(.195,.165,.125),mousse=.25)); zz=S0+tz
    O.append(blocs(assises(tx+.05,ty+.05,yt,zz,zz+.055,-.0,1,.24,.12,54)+assises(tx+.02,ty+.02,yt,zz+.055,zz+.235,-.03,1,.30,.12,55)[:0]+assises(tx+.045,ty+.045,yt,zz+.250,zz+.300,.0,1,.24,.14,56)+dalles(-tx+.03,tx-.03,yt-ty+.03,yt+ty-.03,zz+.290,.05,.24,57),58,.009,(.180,.150,.114),mousse=.50)); O.append(blocs(assises(tx+.025,ty+.025,yt,zz+.050,zz+.255,.035,1,.30,.12,55),59,.008,(.215,.030,.022),.18,.18))
    for k,(l,h) in enumerate(((tx,ty),(ty,tx),(tx,ty),(ty,tx))): O+=ici(grecque_p(2*l-.06,.115,.022,5,X.creme),(0,yt,zz+.078),k*G) if 0 else [o for o in ici(ici([setattr(o,'matrix_basis',M.Rotation(.17,4,'X')@o.matrix_basis) or o for o in grecque_p(2*l-.10,.140,.026,4,X.creme)],(0,-h-.020,zz+.085)),(0,yt,0),k*G)]
    me=[]; hh=zz+.300
    for k,(l,h) in enumerate(((tx+.03,ty+.03),(ty+.03,tx+.03))*2):
        for i in range(4): x=-l+.06+(2*l-.12)*i/3; q=[pave(x-.058,x+.058,-h-.02,-h+.09,hh,hh+.070),pave(x-.046,x+.046,-h-.010,-h+.080,hh+.070,hh+.175)]; me+=[[({0:(a,b_),1:(-b_,a),2:(-a,-b_),3:(b_,-a)}[k][0],{0:(a,b_),1:(-b_,a),2:(-a,-b_),3:(b_,-a)}[k][1]+yt,z) for a,b_,z in p] for p in q]
    O.append(blocs(me,60,.010,(.175,.147,.110),mousse=.45))
    # la gerbe de plumes au-dessus de la porte, les tentures sur les degrés, les vasques, les plantes, les lianes
    O+=eventail((0,yt-ty-.05,zz+.31),-1,.62,.25,75)+eventail((0,yt+ty+.05,zz+.31),1,.62,.25,77)
    F_=[((s*.55,yf-1.24,zp),.66,s+2) for s in(-1,1)]+[((s*.56,yc-.66,S0-.0),.50,s+6) for s in(-1,1)]; O+=[o for p,k,_ in F_ for o in brasero_p(p,k)]
    for i,(x,y,z,r,a) in enumerate(((-1.03,yc-1.08,zp+hd,.24,-2.3),(1.03,yc-1.08,zp+hd,.22,-.8),(1.03,yc+1.10,zp+hd,.24,.8),(-1.03,yc+1.10,zp+hd,.22,2.3),(.82,yc+.88,zp+2*hd,.20,.8),(-.82,yc+.88,zp+2*hd,.22,2.3),(-.82,yc-.86,zp+2*hd,.17,-2.3),(.82,yc-.86,zp+2*hd,.17,-.8),(-1.30,yc-1.28,zp,.24,-2.3),(1.32,yc+1.22,zp,.26,.8),(-1.32,yc+1.24,zp,.22,2.3))): O+=fougere((x,y,z),r,10,80+i,a,3.6)
    for i,(p,q) in enumerate((((1.10,yc+.4,zp+hd),(1.20,yc+.5,zp+.02)),((-1.10,yc-.5,zp+hd),(-1.20,yc-.6,zp+.05)),((.88,yc-.2,zp+2*hd),(.96,yc-.3,zp+hd+.05)),((-.88,yc+.5,zp+2*hd),(-.97,yc+.6,zp+hd)),((.4,yc+1.18,zp+hd),(.5,yc+1.28,zp)),((-.3,yc+.96,zp+2*hd),(-.45,yc+1.06,zp+hd)))): O+=liane([tuple(A3(*p)+(A3(*q)-A3(*p))*t+A3(.04*sin(t*9+i),.05*sin(t*7),0)) for t in np.linspace(0,1,9)],.018,90+i,7)
    L_=[]
    for i,(hx,hy) in enumerate(D): L_+=corniche(hx-.005,hy-.005,yc,zp+(i+1)*hd-.01,5-i,60+i,.17,lambda p:abs(p[0])<sw+.18 and p[1]<yc)
    L_+=corniche(tx+.05,ty+.05,yt,S0+tz+.29,3,66,.09); O+=mousses(L_,67)
    def pendue(l,h,p,a,pen): return ici(ici(bambous((-l/2-.06,-.03,0),(l/2+.06,-.03,0),.015,1,.18)+toile_t(l,h,0,.006,3),(0,0,0)),p,a)
    for s in(-1,1):
        q=pendue(.36,.56,(0,0,0),0,0); [setattr(o,'matrix_basis',M.Rotation(.20,4,'X')@o.matrix_basis) for o in q]; O+=ici(q,(s*.84,yc-1.02-.215,zp+hd*1.86),0)
        for y in(yc-.42,yc+.62): q=pendue(.36,.56,(0,0,0),0,0); [setattr(o,'matrix_basis',M.Rotation(.20,4,'X')@o.matrix_basis) for o in q]; O+=ici(q,(s*(.94+.215),y,zp+hd*1.86),s*G)
    for s in(-1,1): q=pendue(.36,.56,(0,0,0),0,0); [setattr(o,'matrix_basis',M.Rotation(.20,4,'X')@o.matrix_basis) for o in q]; O+=ici(q,(s*.45,yc+1.02+.215,zp+hd*1.86),pi)
    M_=[]
    for s in(-1,1): M_.append((s*(D[1][0]-.10),yc-.90,zp+2*hd-.02)); O+=ici(hampe_j(1.72,.40),M_[-1],s*.5)
    for s in(-1,1): g_,m_=gouvernail_n(c,.085,-1,1.05,.028,.415+.98*.60); O+=ici(g_,(s*xc,0,0))+ici(madriers('arr',[((-.26,c.y(.115),.395),(.26,c.y(.115),.395),.32,.04)],X.planche,.008),(s*xc,0,0))
    O+=jarre((-1.38,-1.0,zp),.12,.27,0)+jarre((-1.36,-1.30,zp),.09,.20,1)+NV.panier((1.36,-1.12,zp),.13,.14,0)+NV.rouleau((1.34,-1.55,zp),.10,4)+calebasse((-1.18,-1.12,zp),.06)
    def anime(g,x):
        at=g=='attaque'; br=.02 if not at else (.02+1.32*NV.lisse(0,.16,x) if x<.45 else 1.34-1.32*NV.lisse(.45,1,x)); p_=X.poutre,X.bord,X.fer; X.poutre,X.bord,X.fer=X.bamb,X.bj,X.corde_; X.roche2=X.ruine; Q=NV.catapulte_nav((0,-1.56,zp),br,1.05); X.poutre,X.bord,X.fer=p_
        for s in(-1,1): Q+=ici(pagayeurs(c,T_,pl,g,x,.56,cotes=(s,),dx=s*xc),(s*xc,0,0))+ici(NV.homme('jun-barreur',(m_.x+.36*.60,m_.y+.24*.60,.415),0,.60),(s*xc,0,0))
        for p,k,i in F_: Q+=feu_p(p,k,x,i)
        for s,p in zip((-1,1),M_): Q+=ici(toile_t(.40,.92,x+.3*s,.045,3+s),(p[0],p[1],p[2]+1.60),s*.5)
        Q+=NV.homme('jun-pretresse-repos',(0,yc-.62,S0),0,.60)+NV.homme('jun-capitaine',(.72,-1.62,zp),.3,.60)+NV.homme('jun-lancier-repos',(-1.40,ya+.22,zp),-.3,.58)+NV.homme('jun-lancier-repos',(1.40,ya+.22,zp),.3,.58)+NV.homme('jun-lancier-repos',(1.42,yb-.20,zp),2.6,.58)+NV.homme('jun-lancier-repos',(-1.42,yb-.20,zp),-2.6,.58)
        for k,(xx,yy,zz_) in enumerate(((-.62,yc-1.10,zp+hd),(.62,yc-1.10,zp+hd),(-.86,-1.70,zp))): Q+=NV.homme(f'jun-tir{int(x*6+k*2)%6}' if at else 'jun-tireuse-repos',(xx,yy,zz_),0 if at else(.3,-.2,-.4)[k],.58)
        return Q
    j=Jumelles(7.3,.98,.56,.30,.34,.42,.42,3.4,4.5,6.,.24); j.ec=xc; return j,O,anime
JUN={'jun-barque':dict(f=barque,cadre=(560,560,280,370),roulis=(2.0,1.5,.014),gestes={'marche':dict(n=8,duree=1.6,foulee=1.6),'repos':dict(n=6,duree=2.6),'recolte':dict(n=8,duree=1.9)}),
 'jun-pirogue':dict(f=pirogue,cadre=(880,860,440,560),roulis=(1.2,.9,.013),gestes={'marche':dict(n=8,duree=1.5,foulee=1.9),'repos':dict(n=4,duree=2.4),'attaque':dict(n=6,duree=1.2,lacher=.60)}),
 'jun-temple':dict(f=temple,cadre=(1160,1160,580,790),roulis=(.6,.5,.012),gestes={'marche':dict(n=8,duree=2.0,foulee=2.1),'repos':dict(n=4,duree=2.8),'attaque':dict(n=8,duree=2.4,lacher=.30)})}
