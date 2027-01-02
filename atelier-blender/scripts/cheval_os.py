# cheval_os.py : le squelette du cheval, sculpté os par os DANS le cheval vivant (cheval_corps.py) : ses vertèbres suivent son dos, ses côtes ses flancs.
# Il porte donc le même harnais et prend les mêmes allures. Tout est dit de profil : s vers l'avant, z vers le haut, x de côté ; le monde est (x, -s, z).
#   cheval_os.py [jeu] [portrait]    refait les os (perso/os-cheval*.npz)
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from math import pi,cos,sin
import bpy; import ossements as OS_, cheval_corps as CC, allures as AL
from ossements import Champ,lisse_courbe,st,nz
W=lambda s,z,x=0.:np.array((x,-s,z),float)
XA,XR=AL.XAV,AL.XAR
class Vivant:
    """la peau du cheval vivant : ce que les os ne doivent pas dépasser"""
    def __init__(v):
        from mathutils.bvhtree import BVHTree; from mathutils import Vector as V; d=np.load(f'{OS_.SORTIE}/cheval.npz'); v.V=V; v.bv=BVHTree.FromPolygons([V(p) for p in d['P'].astype(float)],[list(map(int,f)) for f in d['F']])
    def dehors(v,o,d):
        """du dedans vers le dehors : la dernière peau rencontrée"""
        o=np.array(o,float); d=nz(d); q=v.bv.ray_cast(v.V(o+d*1.2),v.V(-d))[0]; return np.array(q) if q is not None else o
    def haut(v,s,x=0.): return float(v.dehors(W(s,1.30,x),(0,0,1))[2])
def tete_(pas=.0032):
    """le crâne long, la mâchoire entrouverte ; t le long de la tête, e au-dessus de son axe"""
    a,b=np.array(CC.OS['nuque']),np.array(CC.OS['nez']); L=np.linalg.norm(b-a); d=(b-a)/L; n=np.array([-d[1],d[0]]); h=lambda t,e,x=0.:W(*(a+(b-a)*t+n*e),x); g=np.array(((1.,0,0),(0,-d[0],d[1]),(0,-n[0],n[1])))     # axes : de côté, le long, au-dessus
    ch=np.array((.115,-.030)); an=-4.5*pi/180; j=lambda t,e,x=0.:h(ch[0]+(cos(an)*(t-ch[0])*L-sin(an)*(e-ch[1]))/L,ch[1]+sin(an)*(t-ch[0])*L+cos(an)*(e-ch[1]),x)
    v=Champ((-.135,-1.56,1.36),(.135,-.97,2.12),pas); o=lambda t,e,x,r,k=.02,**q:v.oeuf(h(t,e,x),r,k,axes=g,**q); c=lambda P,R,k=.018,**q:v.chaine([h(*p) for p in P],R,k,**q); cj=lambda P,R,k=.014,**q:v.chaine([j(*p) for p in P],R,k,**q); X1=(1.,0,0); lon=(0,-d[0],d[1])
    o(.105,.012,0,(.066,.088,.070),.03); o(.03,.030,0,(.040,.050,.040),.03); c([(-.02,.040,0),(.10,.080,0),(.20,.086,0)],[.012,.012,.010],.03)      # la boîte, la crête de la nuque
    o(.255,.050,0,(.080,.090,.030),.03); c([(.24,.055,0),(.45,.050,0),(.66,.040,0),(.82,.032,0),(.905,.022,0)],[.040,.036,.029,.022,.010],.025)    # le front plat, l'os du nez, sa pointe libre
    for s in(1,-1):
        c([(.33,.010,s*.044),(.50,.004,s*.044),(.66,-.004,s*.034),(.78,-.014,s*.026)],[.044,.040,.031,.024],.030); c([(.76,-.014,s*.026),(.88,-.022,s*.026),(.985,-.022,s*.018)],[.018,.0150,.0175],.016)      # la joue, puis l'os qui porte les incisives
        c([(.17,.055,s*.070),(.20,.078,s*.080),(.265,.082,s*.082),(.325,.056,s*.080),(.335,.018,s*.080),(.285,-.008,s*.086),(.215,.000,s*.090),(.175,.030,s*.086),(.17,.055,s*.070)],[.0135,.0150,.0145,.0135,.0130,.0135,.0135,.0125,.0135],.018)     # le tour de l'orbite
        c([(.105,-.005,s*.074),(.16,.004,s*.092),(.22,-.006,s*.094),(.33,-.016,s*.078),(.46,-.018,s*.062),(.56,-.016,s*.050)],[.012,.0125,.0140,.0140,.0115,.007],.016,plat=(X1,.75))      # l'arc de la pommette, la crête de la joue
        c([(.05,-.020,s*.036),(.035,-.070,s*.040)],[.020,.010],.02)
        # la mâchoire : la branche haute et plate, l'angle rond, le long corps fin
        for t0,t1,e1,r in((.115,.150,-.120,.017),(.140,.200,-.150,.018),(.165,.265,-.158,.018),(.185,.330,-.140,.016)): cj([(t0,-.040,s*.074),((t0+t1)/2,(e1-.04)/2,s*.066),(t1,e1,s*.054)],[r,r,r*1.05],.020,plat=(X1,.55))
        cj([(.120,-.080,s*.066),(.150,-.130,s*.060),(.215,-.166,s*.056),(.300,-.165,s*.052),(.42,-.130,s*.044),(.58,-.096,s*.034),(.74,-.074,s*.024),(.88,-.066,s*.018),(.965,-.056,s*.014)],[.013,.016,.018,.018,.0185,.0170,.0145,.0140,.0150],.018); cj([(.10,-.030,s*.074),(.135,-.055,s*.070)],[.014,.012],.012); cj([(.155,-.030,s*.066),(.165,.020,s*.062)],[.010,.007],.012,plat=(X1,.6))
        o(.255,.036,s*.094,(.030,.040,.032),.008,signe=-1); o(.255,.034,s*.066,(.030,.036,.028),.010,signe=-1); o(.105,.030,s*.088,(.022,.060,.034),.02,signe=-1); c([(.80,.010,s*.040),(.88,.004,s*.030),(.95,-.002,s*.020)],[.013,.017,.013],.008,signe=-1); v.cone(h(.50,.012,s*.095),h(.52,.012,s*.070),.0065,.005,.004,-1)
        for i in range(6): t=.405+.050*i; x=s*(.050-.0035*i); v.oeuf(h(t,-.044,x),(.0105,.0128,.0200),.0012,axes=g,marque='dent',p=3.4); v.oeuf(j(t+.004,-.076+.0*i,x*.92),(.0095,.0128,.0170),.0012,axes=g,marque='dent',p=3.4)      # les molaires
        for i in range(3): f=(i+.5)/3; x=s*(.006+.0225*f); t=1.012-.018*f*f; v.oeuf(h(t,-.038,x),(.0058,.0085,.0170),.0010,axes=g,marque='dent',p=3.); v.oeuf(j(t-.004,-.044,x*.94),(.0054,.0085,.0165),.0010,axes=g,marque='dent',p=3.)      # les incisives, en éventail
    c([(.80,.012,0),(.97,.004,0)],[.014,.012],.008,signe=-1); v.cone(h(.62,-.075,-.03),h(.62,-.075,.03),.010,.010,.01,-1)
    v.use(.0010,.0006,graine=4); v.pique(110,.0010,.0024,graine=6); v.lambeau([h(.16,.050,.080),h(.10,-.02,.090),j(.17,-.09,.074),j(.24,-.15,.062)],[.012,.020,.020,.008],.0045,graine=3); v.lambeau([h(.14,.060,-.070),h(.11,-.03,-.088),j(.20,-.12,-.070)],[.016,.018,.007],.0045,graine=8); v.lambeau([h(.36,.030,.070),h(.50,.006,.066),h(.62,-.010,.050)],[.006,.014,.004],.0035,graine=13); v.lambeau([h(.30,.075,-.040),h(.44,.060,-.030),h(.58,.040,-.040)],[.008,.015,.004],.0035,graine=14)
    for s,P in((1,[(.36,.088,.010),(.47,.080,.022),(.60,.066,.012)]),(-1,[(.20,.095,-.02),(.27,.086,-.05),(.30,.060,-.080)])): v.fente([h(*p) for p in P],.0016,20+s)
    return v,'tete'
COU=((.500,1.405),(.600,1.420),(.735,1.515),(.855,1.650),(.955,1.790),(1.045,1.925))
DOS=((.500,1.400),(.36,1.425),(.16,1.400),(-.06,1.390),(-.28,1.410),(-.47,1.425),(-.62,1.415),(-.76,1.385),(-.86,1.310),(-.905,1.220))
def _vert(v,V_,C,noms,e=1.):
    """les vertèbres : C = (centre, direction, longueur, genre, épine) ; genre 0 cou, 1 dos, 2 rein, 3 sacrum, 4 queue"""
    X=np.array((1.,0,0))
    for c,d,l,g,ep in C:
        up=nz(np.cross(X,d)); up=up if up[2]>0 or(g==0 and up@np.array((0,1.,.5))>0) else -up; r=(.044,.029,.033,.030,.019)[g]*e
        v.chaine([c-d*l*.47,c-d*l*.30,c,c+d*l*.30,c+d*l*.47],[r*1.02,r*.92,r*.70,r*.92,r*1.02],.004)
        if g==0:
            for s in(1,-1): v.chaine([c+X*s*r*.6-up*r*.3+d*l*.32,c+X*s*r*1.75-up*r*.55+d*l*.10,c+X*s*r*1.75-up*r*.60-d*l*.28],[r*.42,r*.40,r*.36],.010,plat=(up,.62)); v.chaine([c+X*s*r*.75+up*r*.85+d*l*.42,c+X*s*r*.80+up*r*.80-d*l*.42],[r*.44,r*.44],.008)
            v.chaine([c+up*r*.8+d*l*.20,c+up*r*(1.45+ep*20)-d*l*.10],[r*.34,r*.26],.010,plat=(X,.6))
        elif g<4:
            v.chaine([c+up*r*.6,c+up*(r+ep*.45)-d*ep*.10,c+up*(r+ep)-d*ep*(.34 if g==1 else .02)],[r*.42,r*.36,r*.42],.010,plat=(X,.62)); [v.cone(c+X*s*r*.4+up*r*.7,c+X*s*(r*1.25 if g==1 else .085 if g==2 else .055)+up*r*(.55 if g==1 else .15),r*.38,r*(.34 if g==1 else .24),.008,plat=(up,.6)) for s in(1,-1)]
        else: v.cone(c+up*r*.5,c+up*r*1.5,r*.4,r*.3,.006)
def chemin(P,n0=20):
    Q=np.array([W(*p) for p in lisse_courbe(np.array([(a,b) for a,b in P]),n0)]); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; f=lambda s:np.array([np.interp(s,l,Q[:,k]) for k in range(3)]); return f,l[-1]
def cou_(vi,pas=.0040):
    f,L=chemin(COU); v=Champ((-.090,-1.115,1.30),(.090,-.42,2.05),pas); n=7; C=[]
    for i in range(n): s=L*(i+.5)/n; C.append((f(s),nz(f(s+.01)-f(s-.01)),L/n,0,.0015*(n-i)))
    _vert(v,vi,C,None); v.use(.0011,.0007,graine=5); v.pique(70,.0012,.0024,graine=2); return v,None
def dos_(vi,pas=.0040):
    f,L=chemin(DOS); v=Champ((-.110,-.55,1.16),(.110,.96,1.62),pas); C=[]; l=[.0445]*15+[.0480]*6+[.0360]*5+[.0300]*9; g=[1]*15+[2]*6+[3]*5+[4]*9; l=np.array(l)*L/sum(l); c=np.cumsum(l)-l/2
    for s,k,q in zip(c,l,g): p=f(s); C.append((p,nz(f(s+.01)-f(s-.01)),k,q,max(.02,vi.haut(-p[1])-.026-p[2]-.027) if q<4 else 0.))
    _vert(v,vi,C,None); v.use(.0011,.0007,graine=7); v.pique(90,.0012,.0024,graine=3); return v,None
NC=15
def cotes(vi,pas=.0036):
    """quinze paires de côtes prises juste sous la peau du cheval vivant, le sternum, les cartilages"""
    v=Champ((-.275,-.80,.82),(.275,.40,1.46),pas); f,L=chemin(DOS); B0=[(.655,1.13),(.60,1.02),(.50,.945),(.34,.895),(.14,.880)]; R=np.random.default_rng(2)
    v.chaine([W(*p) for p in B0],[.022,.026,.026,.022,.013],.010,plat=((1.,0,0),.8)); bas=lisse_courbe(np.array(B0),12)
    for i in range(NC):
        t=i/(NC-1); s0=.455-.0455*i*1.02; h=np.array((0.,-s0,np.interp(-s0,[-q[0] for q in DOS],[q[1] for q in DOS]))); se=s0+.075-.20*t; ze=np.interp(se,bas[::-1,0],bas[::-1,1]) if i<8 else .895+.022*(i-7)+.0035*(i-7)**2; x1=.030 if i<8 else .075+.012*(i-8)
        for k in(1,-1):
            P=[h+(k*.026,0,.0)]; m=11
            for j in range(1,m+1):
                a=np.radians(np.interp(j/m,[0,.12,1],[-72,-52,78 if i<8 else 62-3.*(i-8)])); c=np.array((0,-(s0+(se-s0)*(j/m)**1.2+.0-.045*sin(pi*j/m)),1.165)); d=np.array((k*cos(a),0,-sin(a))); q=vi.dehors(c,d); P.append(q-nz(q-c)*(.026+.006*(j<3)+.022*st(j/m,.70,1.)))
            fin=W(se+.02,ze+.012,k*x1); P.append(P[-1]*.45+fin*.55+np.array((0,0,.004))); P.append(fin); P=np.array(P); P[2:-1]=(P[1:-2]+2*P[2:-1]+P[3:])/4; Q=lisse_courbe(P,3); r=.0136*(1+.10*(i<6)); n=len(Q); cas=(i,k) in((9,1),(12,-1))
            if cas: Q=Q[:int(n*.62)]; n=len(Q)
            v.chaine(Q,[r*np.interp(u/(n-1),[0,.10,.5,1],[1.25,.95,1.,.70 if cas else .92]) for u in range(n)],.0045,plat=((1.,0,0),.72))
    v.chaine([W(se_,z_,k_*x_) for se_,z_,x_,k_ in((.14,.885,.045,1),(.02,.905,.085,1),(-.10,.945,.120,1),(-.17,1.000,.150,1))],[.011,.010,.010,.008],.008); v.chaine([W(se_,z_,-x_) for se_,z_,x_ in((.14,.885,.045),(.02,.905,.085),(-.10,.945,.120),(-.17,1.000,.150))],[.011,.010,.010,.008],.008)
    v.use(.0009,.0006,graine=9); v.pique(120,.0010,.0022,graine=4); return v,'pelvis'
def _long(v,a,b,ra,rm,rb,flex=(0,0,0),k=.014):
    a,b,f=(np.array(q,float) for q in(a,b,flex)); return v.chaine([a+(b-a)*t+f*sin(pi*t) for t in(.02,.10,.22,.36,.55,.74,.86,.94,.99)],[ra*1.02,ra*.90,rm*1.05,rm*.88,rm*.84,rm*.92,rb*.82,rb*1.0,rb*.98],k*.8)
def _boite(*P,m=.075): P=np.array(P); return P.min(0)-m,P.max(0)+m
def omoplate(vi,pas=.0036):
    a=W(.690,1.185,XA-.004); T=[W(s,z,x) for s,z,x in((.515,1.500,.085),(.455,1.530,.080),(.385,1.520,.086),(.320,1.475,.104),(.290,1.420,.122))]; v=Champ(*_boite(a,*T,m=.055),pas); pl=((1.,0,.25),.42)
    for c in lisse_curve_(T,4): v.cone(a+(c-a)*.12,c,.026,.013,.007,plat=pl)
    v.chaine(T,.019,.012,plat=((1.,0,0),.75)); v.chaine([a+(T[1]-a)*u+np.array((.018*sin(pi*min(1,u*1.1))+.006,0,0)) for u in(.10,.3,.55,.8,.97)],[.017,.0155,.0145,.013,.009],.010); v.oeuf(a,(.036,.040,.040),.018); v.oeuf(a+W(.040,.018,-.006),(.016,.018,.020),.016); v.oeuf(a+W(.028,-.034),(.030,.030,.030),.008,-1); v.use(.0010,.0006,graine=11); v.pique(40,.0010,.0022,graine=5); return v,'omoplate_l'
def lisse_curve_(T,n): return lisse_courbe(np.array(T),n)
def humerus_c(vi,pas=.0034):
    a,b=W(.715,1.135,XA),W(.455,1.020,XA); v=Champ(*_boite(a,b),pas); _long(v,a,b,.046,.0285,.039,W(.0,-.012)); v.oeuf(a+W(.012,.022,.012),(.036,.040,.038),.014); v.oeuf(a+W(.030,-.012,-.010),(.026,.028,.030),.014); v.cone(a+(b-a)*.35+W(0,0,.018),a+(b-a)*.45+W(0,0,.028),.016,.010,.014)
    for s in(1,-1): v.oeuf(b+W(.012,-.012,s*.020),(.022,.030,.030),.010)
    v.cone(b+W(.050,-.030,0),b+W(.026,-.016,0),.012,.010,.010,-1); v.lambeau([b+W(-.03,.07,.030),b+W(-.01,.03,.040),b+W(.0,-.02,.034)],[.010,.018,.008],.004,graine=31); v.use(.0010,.0006,graine=12); v.pique(30,.0010,.0022,graine=6); return v,'bras_l'
def radius_c(vi,pas=.0034):
    a,b=W(.455,1.000,XA),W(.465,.515,XA); v=Champ(*_boite(a+W(-.05,.10),a,b,m=.055),pas); _long(v,a,b,.043,.0290,.040,W(.014,0)); [v.oeuf(a+W(.002,-.010,s*.022),(.022,.032,.018),.012) for s in(1,-1)]; [v.oeuf(b+W(0,.012,s*.020),(.018,.028,.024),.012) for s in(1,-1)]
    v.chaine([W(.385,1.095,XA+.004),W(.398,1.050,XA+.004),W(.415,.980,XA+.004),W(.435,.880,XA+.006),W(.447,.780,XA+.006)],[.022,.019,.018,.012,.006],.010,plat=((1.,0,0),.75)); v.lambeau([a+W(.030,-.02,.030),a+W(.034,-.10,.022),a+W(.030,-.20,.012)],[.016,.013,.004],.0035,graine=32); v.lambeau([b+W(.030,.12,.004),b+W(.036,.05,.014),b+W(.036,.0,.010)],[.005,.012,.010],.0035,graine=33); v.use(.0010,.0006,graine=13); v.pique(40,.0010,.0022,graine=7); return v,'avbras_l'
def canon(vi,av=True,pas=.0030):
    """le genou (ou le jarret), l'os du canon, ses stylets, le boulet"""
    x=XA if av else XR; a=W(.464,.440,x) if av else W(-.684,.500,x); b=W(.456,.195,x) if av else W(-.694,.195,x); v=Champ(*_boite(a+W(0,.10),b,m=.075 if av else .115),pas); av_=np.array((0,-1.,0))
    _long(v,a,b,.036,.0235 if av else .0245,.034,k=.012); [v.oeuf(b+W(.0,-.004,s*.0145),(.0135,.030,.027),.008) for s in(1,-1)]; v.oeuf(b+W(.002,-.006,0),(.006,.033,.029),.006)
    for s in(1,-1): v.chaine([a+W(-.020,.006,s*.018),a+W(-.022,-.08,s*.016),a+W(-.019,-.165,s*.013)],[.0095,.0070,.0045],.004); v.oeuf(b+W(-.032,-.002,s*.014),(.0115,.0125,.0175),.0025)     # les stylets, les sésamoïdes
    if av:
        for z,q in((.502,((.026,.018,.020),(.000,.024,.018),(-.020,.014,.016))),(.465,((.020,.022,.017),(-.012,.020,.016)))):
            for s_,xx,r in q: [v.oeuf(W(.466+s_,z,x+s*xx*.92),(r*1.02,r*1.06,.0195),.0022,p=2.6) for s in(1,-1)]
        v.chaine([W(.425,.505,x),W(.408,.500,x)],[.017,.014],.004)
    else:
        v.chaine([W(-.700,.560,x+.004),W(-.722,.610,x+.006),W(-.752,.672,x+.006)],[.022,.019,.021],.010,plat=((1.,0,0),.78)); [v.oeuf(W(-.668,.600,x+s*.017),(.017,.034,.034),.006) for s in(1,-1)]; v.oeuf(W(-.690,.552,x),(.036,.036,.0175),.0030,p=2.6); v.oeuf(W(-.688,.520,x),(.034,.034,.0140),.0025,p=2.6)
    v.lambeau([a+W(-.030,.0,.010),a+W(-.032,-.10,.010),b+W(-.034,.03,.006)],[.012,.008,.009],.0035,graine=34); v.lambeau([b+W(.020,.10,.010),b+W(.030,.03,.014),b+W(.030,-.01,.008)],[.004,.012,.010],.0035,graine=35); v.use(.0008,.0005,graine=14+av); v.pique(40,.0008,.0020,graine=8); return v,'canon_av_l' if av else 'canon_ar_l'
def paturon(vi,av=True,pas=.0028):
    x=XA if av else XR; a=W(.464,.160,x) if av else W(-.688,.160,x); b=W(.505,.108,x) if av else W(-.648,.108,x); c=W(.535,.066,x) if av else W(-.618,.066,x); v=Champ(*_boite(a,b,c,m=.050),pas); v.chaine([a,a+(b-a)*.5,b-(b-a)*.08],[.034,.0265,.0290],.008,plat=((1.,0,0),1.12)); v.chaine([b+(c-b)*.18,b+(c-b)*.6,c],[.0310,.0290,.0330],.004,plat=((1.,0,0),1.12)); v.use(.0008,.0005,graine=16+av); return v,'paturon_av_l' if av else 'paturon_ar_l'
def bassin_c(vi,pas=.0040):
    v=Champ((-.235,.20,1.12),(.235,.80,1.54),pas)
    for s in(1,-1):
        a=W(-.525,1.300,s*XR*.74); T=[W(-.250,1.425,s*.178),W(-.262,1.470,s*.160),W(-.315,1.500,s*.110),W(-.385,1.492,s*.060)]; pl=((s*.5,0,1.),.50)
        for c in lisse_courbe(np.array(T),4): v.cone(a+(c-a)*.16,c,.025,.0145,.009,plat=pl)
        v.chaine(T,.0200,.012); v.oeuf(T[0],(.026,.032,.036),.012); v.oeuf(a,(.036,.040,.040),.020); v.chaine([a,W(-.62,1.315,s*.100),W(-.715,1.330,s*.082)],[.028,.022,.026],.014); v.oeuf(W(-.735,1.335,s*.085),(.026,.026,.028),.012); v.chaine([a+W(.01,-.01,-s*.01),W(-.52,1.225,s*.050),W(-.55,1.205,s*.006)],[.022,.018,.018],.014); v.chaine([W(-.72,1.320,s*.075),W(-.65,1.235,s*.040),W(-.56,1.205,s*.008)],[.018,.014,.015],.014); v.oeuf(a+W(-.0,-.012,s*.036),(.022,.028,.028),.008,-1)
    v.use(.0011,.0007,graine=18); v.pique(60,.0012,.0024,graine=9); return v,'bassin'
def femur_c(vi,pas=.0036):
    a,b=W(-.525,1.285,XR*.80),W(-.345,1.050,XR); v=Champ(*_boite(a+W(-.06,.05,.05),a,b,m=.070),pas); _long(v,a+np.array((.022,0,0)),b,.040,.0320,.045,W(.012,.010,.006)); v.oeuf(a-np.array((.010,0,0)),(.032,.032,.032),.010); v.chaine([a+W(-.030,.034,.034),a+W(-.022,-.010,.040)],[.023,.020],.016); v.cone(a+(b-a)*.32+W(-.012,-.006,.026),a+(b-a)*.38+W(-.012,-.010,.040),.016,.011,.012)
    for s in(1,-1): v.oeuf(b+W(-.016,-.014,s*.026),(.022,.040,.036),.010)
    v.oeuf(b+W(.030,.014,0),(.028,.022,.034),.012); v.oeuf(W(-.272,1.050,XR),(.021,.017,.026),.002); v.use(.0011,.0007,graine=19); v.pique(40,.0010,.0022,graine=10); return v,'cuisse_l'
def tibia_c(vi,pas=.0034):
    a,b=W(-.352,.985,XR),W(-.662,.632,XR); v=Champ(*_boite(a,b,m=.065),pas); _long(v,a,b,.047,.0290,.037,W(-.010,-.012)); [v.oeuf(a+W(0,.006,s*.024),(.024,.034,.022),.010) for s in(1,-1)]; v.chaine([a+W(.022,-.012),a+W(-.012,-.075),a+W(-.06,-.140)],[.017,.012,.006],.012); v.chaine([a+W(-.030,-.004,.034),a+W(-.090,-.110,.030),a+W(-.150,-.200,.022)],[.012,.0080,.0045],.005); [v.oeuf(b+W(0,-.004,s*.018),(.016,.026,.024),.010) for s in(1,-1)]
    v.lambeau([a+W(.026,.0,.024),a+W(-.03,-.10,.030),a+W(-.10,-.19,.022)],[.016,.016,.004],.0035,graine=36); v.lambeau([b+W(.06,.10,-.004),b+W(.0,.03,.018),b+W(-.02,-.01,.020)],[.005,.014,.010],.0035,graine=37); v.use(.0011,.0007,graine=21); v.pique(40,.0010,.0022,graine=12); return v,'jambe_l'
def tout():
    vi=Vivant(); R={}
    def met(n,q): v,o=q; P,F,A=v.maille(); R[n]=(P,F,A,o)
    for n,f in(('omoplate',omoplate),('humerus',humerus_c),('radius',radius_c),('canon_av',lambda q:canon(q,True)),('canon_ar',lambda q:canon(q,False)),('paturon_av',lambda q:paturon(q,True)),('paturon_ar',lambda q:paturon(q,False)),('femur',femur_c),('tibia',tibia_c)): met(n,f(vi))
    for n in list(R): P,F,A,o=R[n]; R[n+'_d']=(P*(-1,1,1),F[:,::-1],A,o[:-1]+'r')
    for n,f in(('tete',lambda q:tete_()),('cou',cou_),('dos',dos_),('cotes',cotes),('bassin',bassin_c)): met(n,f(vi))
    return R
def sculpte(fin):
    OS_.FIN=1. if fin else 1.6; D={}; R=tout()
    for n,(P,F,A,o) in R.items(): D[n+'|P']=P.astype('f4'); D[n+'|F']=F.astype('i4'); D[n+'|os']=np.array(o or ''); D.update({f'{n}|{k}':q.astype('f4') for k,q in A.items()})
    f=f'{OS_.SORTIE}/os-cheval{"" if fin else "-jeu"}.npz'; np.savez_compressed(f+'.tmp.npz',**D); os.replace(f+'.tmp.npz',f); OS_.FIN=1.; print('cheval',len(R),'pièces',sum(len(r[0]) for r in R.values()),'sommets',flush=True); return f
if __name__=='__main__':
    import time
    for q in sys.argv[1:] or('jeu','portrait'): t=time.time(); sculpte(q=='portrait'); print(round(time.time()-t,1),'s')
