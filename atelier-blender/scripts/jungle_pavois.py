# jungle_pavois.py : le porte-pavois, d'après ouvriers-engins.png. Le casque sculpté en tête de jaguar (casque_pavois.py), le grand éventail de plumes vertes, le pavois de vannerie dorée bordé de plumes, son soleil de jade et sa pyramide.
from jungle import *; from jungle import _tour,_axe,_joint,_sep
import visages, casque_pavois as CP
from boreens2 import cape_n,frange_n,longs
from boreens3 import sculpte_torse,muscles_
from jungle_lancier import lacets_j
from jungle_guerrier import jades,_bombe,poids_peau
from jungle_colosse import tour_de,nappe_,dehors,CUIR_
from jungle_motifs import CLE
from jungle_taille import sculpte_m,bruit2,teinte_
from jungle_pretresse import Mantelet,poids_mantelet,cabochon,pose_o,tube_o,crepe
from jungle_javelots import matieres_l,poids_cape,pagne_l,bande_l,JADE_N,BLEU_N,OCRE,CREME_N
from jungle_ouvriers import echancre
from samourais import borde_attr
from poils_neufs import poil_,crane_,_lieu,sourcils
SOURCIL_P=((17,223),(32,220),(60,214),(90,208),(115,207),(135,213),(152,226))
PAILLE=np.array((.400,.222,.070)); PIERRE_P=np.array((.300,.165,.058)); BLEU_P=np.array((.014,.045,.215))
def corps_pavois(X,muscle=.90,poids=.46,tete=1.03):
    """le corps et le visage du guerrier ; sous chaque œil, une fine barre rouge"""
    im=visages._image; visages._image=lambda n,b=False:im(n.replace('jun-guerrier','jun-pavois' if n.endswith('peau') else 'jun-colosse'),b)
    try: A=corps_sam(X,muscle,poids,'jun-guerrier',tete=tete,nue=True); A['eclat']=.04; return A,visage(A,X)
    finally: visages._image=im
def brin_m(nom,rug=.62,prof=.0011):
    """le jonc fendu : la teinte de chaque brin (« robe ») et ses fibres couchées dans sa longueur (« bro » : le long, en travers, en mètres)"""
    m,t,p=nt(nom); a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='robe'; k=a.outputs['Color']; mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(26.,520.,1.); L(t,bro_uv(t),mp.inputs[0]); n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Detail'].default_value=4; n.inputs['Roughness'].default_value=.62; n.inputs['Scale'].default_value=1.; L(t,mp.outputs[0],n.inputs['Vector']); f=n.outputs[0]
    k=mixc(t,plage(t,f,.40,.62,.62,0),k,mixc(t,1.,k,(.42,.34,.27),'MULTIPLY')); k=mixc(t,plage(t,f,.60,.74,0,.55),k,mixc(t,1.,k,(1.55,1.50,1.40),'MULTIPLY')); k=mixc(t,plage(t,bruitr(t,9,3),.44,.72,0,.45),k,mixc(t,1.,k,(.55,.46,.38),'MULTIPLY')); L(t,creuse(t,k,.010,.80,(.040,.019,.007)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=rug; p.inputs['Specular IOR Level'].default_value=.34; relief(t,p,(plage(t,f,.3,.7,0,1),.75,prof),(bruitr(t,130,2),.25,.0006)); return m
def matieres_p(X):
    matieres_l(X); X.brin=brin_m('brin_p'); X.roseau=brin_m('roseau_p',.55,.0009); X.sculpt=sculpte_m('sculpt_p',pierre=.60,grain=.0016); X.stuc=sculpte_m('stuc_p',pierre=.80,grain=.0022); X.laque_p=sculpte_m('laque_p',pierre=.46,grain=.0013); X.pave=sculpte_m('pave_p',pierre=.42,grain=.0008,coat=.18); X.dos_p=bois_('dos_p',(.120,.058,.024),.7,.7)
    X.lin_p=crepe(coton_('lin_p',(.400,.300,.180)),.9); X.kilt=crepe(coton_('kilt_p',(.235,.040,.022)),1.1); X.mante=borde_attr(crepe(coton_('mante_p',tuple(x*1.05 for x in BLEU_S)),.60),'jun-mante-t'); X.lien_p=cuir_('lien_p',(.300,.170,.060),.72,.5); X.plvp=plume_m('plume_vp',(.034,.128,.028)); X.plsp=plume_m('plume_sp',(.017,.070,.016)); X.plrs=plume_m('plume_ps',(.200,.0080,.0110)); X.equipe=[X.bleu_j,X.mante,X.b_cape,X.b_pagnet,X.laque_p]; return X
# ---- le pavois : X vers le haut, Y en travers, Z vers l'ennemi ; la poignée à 0
B0,B1,LB=-.690,.265,.222      # le bas et le haut du cadre, sa demi-largeur
def bloc(x0,x1,y0,y1,z0,z1,c,mat,b=.0020): o=boite('bloc',x0,x1,y0,y1,z0,z1,mat,b); return teinte_(o,np.tile(np.asarray(c,float),(len(o.data.vertices),1)),np.zeros(len(o.data.vertices)))
def vannerie(X,x0,x1,l,z,w=.0205,n=3,graine=3):
    """le tressage en chevrons : de vrais brins bombés, dont les bouts plongent sous les voisins"""
    R=np.random.default_rng(graine); vs=[];fs=[];co=[];uv=[]; c=(x0+x1)/2; e=int((x1-x0+2*l)/w)+6; q=math.sqrt(.5); N,M_=(9,5) if FIN else (5,3); A_,B_=np.linspace(0,1,N),np.linspace(-1,1,M_)
    for i in range(-e,e):
        for j in range(-e,e):
            d=(i-j)%(2*n)
            if d not in(0,2*n-1): continue      # le premier carreau de chaque brin
            h=d==0; a0,b0=i*w,j*w; long_=n*w; t0=R.uniform(.80,1.16); k=PAILLE*t0*np.array([1,R.uniform(.93,1.05),R.uniform(.82,1.10)]); k=k*(.62 if R.random()<.07 else 1); b=len(vs); P=[]
            for a in A_:
                for v in B_:
                    u=a*long_; m=(v*.5+.5)*w*.985; p=(a0+u,b0+m) if h else (a0+m,b0+u); x=c+(p[0]+p[1])*q; y=(p[0]-p[1])*q; P.append((x,y)); vs.append((min(max(x,x0),x1),min(max(y,-l),l),z+.0046*(1-abs(v)**2.4)-.0042*abs(2*a-1)**5+(.0007 if h else 0)))
            if all(x<x0 or x>x1 or abs(y)>l for x,y in P): del vs[b:]; continue
            for a in A_:
                for v in B_: co.append(k*(1-.60*abs(v)**5)*(1-.42*abs(2*a-1)**9)); uv.append((a*long_+.13*(i*7%31)+b*.001,v*w*.5+.021*(j%17)))
            fs+=[(b+s*M_+t,b+(s+1)*M_+t,b+(s+1)*M_+t+1,b+s*M_+t+1) if not h else (b+s*M_+t,b+s*M_+t+1,b+(s+1)*M_+t+1,b+(s+1)*M_+t) for s in range(N-1) for t in range(M_-1)]
    o=objet('vannerie',vs,fs,X.brin); teinte_(o,np.clip(co,.004,.9),np.zeros(len(vs))); bro_(o,uv); vers_z(o); return [o,bloc(x0-.004,x1+.004,-l-.004,l+.004,z-.012,z-.0035,(.030,.014,.006),X.brin,0)]
def vers_z(o):
    me=o.data; n=np.array([p.normal[2] for p in me.polygons]); f=[i for i in np.flatnonzero(n<0)]
    if f: bm=__import__('bmesh').new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); __import__('bmesh').ops.reverse_faces(bm,faces=[bm.faces[i] for i in f]); bm.to_mesh(me); bm.free()
    return o
def canne(X,a,b,r,graine=1,noeuds=.078,lie=True):
    """une canne du cadre : ses nœuds, ses éclats gravés, et une ligature sur trois nœuds"""
    R=np.random.default_rng(graine); a,b=np.array(a,float),np.array(b,float); l=np.linalg.norm(b-a); d=(b-a)/l; u=np.array([0,0,1.]); v=np.cross(d,u); k=max(2,round(l/noeuds)); C_=[(i+.5+R.uniform(-.14,.14))*l/k for i in range(k)]; m,n=(int(l/.0040),20) if FIN else (int(l/.012),10); T=np.linspace(0,l,m); an=np.linspace(0,2*pi,n+1)[:-1]; AA,TT=np.meshgrid(an,T); seg=np.searchsorted(C_,TT)
    s_=np.array([R.uniform(-1,1) for _ in range(k+2)]); ec=np.sin(TT*2*pi/(.0215)+s_[seg]*2.2+AA*(1.5+s_[seg]*2.0))**2; gr=np.exp(-((1-ec)/.055)**2)*(s_[seg]>-.35); no=sum(np.exp(-((TT-c)/.0040)**2) for c in C_); cr=sum(np.exp(-((np.abs(TT-c)-.0085)/.0024)**2) for c in C_); ra=r*(1+.10*no-.075*cr-.085*gr+.030*s_[seg])
    P=a+TT[...,None]*d+(np.cos(AA)*ra)[...,None]*v+(np.sin(AA)*ra)[...,None]*u; t_=np.array([R.uniform(.80,1.14) for _ in range(k+2)]); C=PAILLE*(t_[seg]*(1-.60*gr)*(1-.55*np.clip(cr,0,1))*(1+.22*no))[...,None]; o=nappe_('canne',P,np.clip(C,.004,.9),X.roseau,ferme=True); bro_(o,[(x+graine*.37,y*r) for x,y in zip(TT.ravel(),AA.ravel())]); dehors(o,(a+b)/2); L_=[o]
    for i,c in enumerate(C_):
        if not lie or i%2: continue
        for j in range(3): L_.append(tube('ligature',[tuple(a+d*(c+(j-1)*r*.42+.0010*math.sin(3*q))+v*cos(q)*(r*1.10+.0018)+u*math.sin(q)*(r*1.10+.0018)) for q in np.linspace(0,2*pi,19)[:-1]],r*.20,X.lien_p,ferme=True,res=1))
    return L_
HAUT_=['............####............','............####............','..######...######...######..','..######...######...######..','..##.###...######...###.##..','.....###............###.....','.....###............###.....']
BAS_=['............................','..######...######...######..','..######...######...######..','..##.###...##.###...###.##..','.....###......###...###.....','.....###......###...###.....','.....###......###...###.....']
def bandeau_p(X,x0,x1,l,z,G,graine=1):
    """la bande bleue et ses clefs de pierre dorée, taillées dans un même panneau"""
    from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as gf, map_coordinates as mc
    nl,nc=len(G),len(G[0]); s=14; M_=np.kron(np.array([[c=='#' for c in r] for r in G]),np.ones((s,s),bool)); px=2*l/(nc*s); D=(edt(M_)-edt(~M_))*px; m,n=(max(2,int((x1-x0)/.0013)),int(2*l/.0013)) if FIN else (24,90); xs,ys=np.linspace(x0,x1,m),np.linspace(-l,l,n); YY,XX=np.meshgrid(ys,xs); d=mc(gf(D,.8),[(x1-XX)/(x1-x0)*(nl*s-1),(YY+l)/(2*l)*(nc*s-1)],order=1,mode='nearest')
    R=np.random.default_rng(graine); S_=np.c_[R.uniform(x0,x1,150),R.uniform(-l,l,150)]; Q=np.stack([XX,YY],-1)[...,None,:]-S_; dd=np.sort(np.linalg.norm(Q*[1,.75],axis=-1),-1); f=dd[...,1]-dd[...,0]; id_=np.argmin(np.linalg.norm(Q*[1,.75],axis=-1),-1); te=R.uniform(.80,1.18,150)[id_]; fe=np.exp(-(f/.0011)**2)
    b=bruit2(XX,YY,.012,graine,4); g=bruit2(XX,YY,.0032,graine+1,3); st_=np.sin(YY*2*pi/.0085+2.2*bruit2(XX,YY,.03,8,2))*.5+.5; k=st(d,-.0006,.0012); H=.0010*g+.0072*st(d,-.0009,.0022)-.0022*fe*k-.0012*(1-k)*st_**4; C=(PAILLE*1.12)*(te*(1-.62*fe)*(1+.16*g))[...,None]*k[...,None]+BLEU_P*((1+.34*b+.18*g)*(1-.38*st_**4))[...,None]*(1-k)[...,None]; C=C*(1-.55*np.exp(-((d+.0008)/.0011)**2))[...,None]
    o=nappe_('bandeau',np.stack([XX,YY,z+H],-1),np.clip(C,.004,.9),X.laque_p); return vers_z(o)
def soleil_p(X,cx,z):
    """le disque de jade cerclé, le demi-soleil de sept lames dorées, l'éventail de plumes rouges et vertes"""
    O=[]; r_=lambda a,r:P3_(cx+r*cos(a),r*math.sin(a),0)
    prof=[(.0005,.0170),(.0060,.0166),(.0105,.0140),(.0122,.0096),(.0150,.0090),(.0172,.0118),(.0205,.0122),(.0226,.0096),(.0245,.0090),(.0330,.0094),(.0350,.0126),(.0392,.0128),(.0416,.0100),(.0422,.0040),(.0422,-.004)]; o=revolution('disque',prof,X.jade,72 if FIN else 28); o.data.transform(M.Translation((cx,0,z+.004))); O.append(o)
    O+=[boule_('perle',(cx+.0290*cos(a),.0290*math.sin(a),z+.0130),.0034,X.jade,(1.,1.,.7),1) for a in np.linspace(0,2*pi,17)[:-1]]; vs=[];fs=[];co=[]; n,m=(22,11) if FIN else (8,5)
    for i,a in enumerate(np.linspace(-68,68,7)):
        a=rad(a); w0,w1=.0062,.0165; b=len(vs); l0,l1=.036,.103-.006*abs(i-3)/3; d=P3_(cos(a),math.sin(a),0); e=P3_(-math.sin(a),cos(a),0)
        for u in np.linspace(0,1,n):
            for v in np.linspace(-1,1,m):
                w=w0+(w1-w0)*u; bout=math.sqrt(max(1-max(0,(u-.86)/.14)**2*.75,0)); q=min((1-abs(v))*w,(1-u)*(l1-l0)); h=.0085*float(_bombe(np.array(max(q,0)),.0040)); tr=math.exp(-((abs(v)-.52)/.10)**2)*(u>.10)*(u<.90); pt=math.exp(-((u-.84)/.035)**2)*(abs(v)<.5); vs.append(tuple(P3_(cx,0,z+.0035+h-.0028*max(tr,pt))+d*(l0+(l1-l0)*u-(1-bout)*.004)+e*(v*w*bout))); co.append(PAILLE*1.18*(.36+.64*min(1,h/.007))*(1-.58*max(tr,pt)))
        fs+=[(b+s*m+t,b+(s+1)*m+t,b+(s+1)*m+t+1,b+s*m+t+1) for s in range(n-1) for t in range(m-1)]
    o=objet('rayons',vs,fs,X.sculpt); teinte_(o,np.clip(co,.004,.9),np.zeros(len(vs))); O.append(vers_z(o)); R=np.random.default_rng(6); V_,Rg,Rs=[],[],[]
    def met(L_,a,r0,l,w,arc,zz): s=1. if a>=0 else -1.; a=rad(a); d=P3_(cos(a),math.sin(a),.05); L_.append((P3_(cx,0,z+zz)+d*r0,d,P3_(0,0,1),l*R.uniform(.96,1.05),w,(.05,0.,-s*arc)))
    for a,l,w,arc in((29,.150,.0150,.06),(41,.148,.0150,.12),(53,.140,.0140,.20),(66,.132,.0140,.28),(80,.120,.0130,.35),(98,.118,.0125,.45)):
        for s in(1,-1): met(V_,s*a,.066,l,w,arc,.0045)
    met(Rg,0,.062,.190,.0165,0,.0085)
    for a,l,w,arc in((13.5,.168,.0150,.05),(74,.126,.0145,.42),(89,.128,.0150,.62),(105,.128,.0150,.80)):
        for s in(1,-1): met(Rg,s*a,.060 if a<50 else .040,l,w,arc,.0088 if a>50 else .0070)
    for a in(47,60):
        for s in(1,-1): met(Rs,s*a,.066,.128,.0080,.2,.0072)
    return O+[plumes('soleil',L_,mt,g,pointue='feuille') for L_,mt,g in((V_,X.plvp,4),(Rs,X.plrs,5),(Rg,X.plr,6))]
def pyramide_p(X,x0,z):
    """la pyramide à cinq degrés : les gradins bleus en retrait, le parement de pierre claire, le grand escalier et le temple"""
    R=np.random.default_rng(12); O=[]; h=.0315; p=lambda: PIERRE_P*R.uniform(.80,1.16)*np.array([1,R.uniform(.94,1.04),R.uniform(.86,1.06)])
    def rang(xa,xb,ya,yb,za,zb,c=None,larg=.030):
        k=max(1,round((yb-ya)/larg)); Y=np.linspace(ya,yb,k+1); Y[1:-1]+=R.uniform(-.004,.004,k-1)
        for a,b in zip(Y[:-1],Y[1:]): O.append(bloc(xa,xb,a+.0004,b-.0004,za,zb+R.uniform(-.0008,.0008),p() if c is None else c*R.uniform(.82,1.16),X.stuc if c is None else X.laque_p,.0016))
    for i in range(5):
        x=x0+i*h; w=.138-i*.0215; d=z+.0190-.0022*i
        for s in(1,-1): rang(x,x+h*.985,*sorted((s*(w-.020),s*w)),z-.002,d-.0045,BLEU_P*1.1,.040); rang(x+h*.60,x+h*.985,*sorted((s*(w-.004),s*(w-.030))),z-.002,d-.0020,BLEU_P*.8,.040)
        rang(x,x+h*.56,-w+.017,w-.017,z-.002,d); rang(x+h*.57,x+h*.985,-w+.014,w-.014,z-.002,d+.0024)
    n=15
    for i in range(n): u=i/(n-1); w=.0560-.0225*u; x=x0+5*h*i/n; O.append(bloc(x,x+5*h/n*.90,-w,w,z,z+.0290-.0060*u,p()*(1.08-.12*(i%2)),X.stuc,.0014))
    for s in(1,-1): O.append(tube('rampe',[(x0+.002,s*.0605,z+.0245),(x0+5*h,s*.0370,z+.0185)],.0052,X.lien_p,res=2))
    x=x0+5*h; rang(x,x+.0075,-.046,.046,z,z+.0215); [rang(x+.0075,x+.0290,*sorted((s*.0125,s*.0385)),z,z+.0190) for s in(1,-1)]; O.append(bloc(x+.0075,x+.0290,-.0135,.0135,z,z+.0060,(.018,.010,.006),X.stuc,0)); [O.append(bloc(x+.0075,x+.0285,*sorted((s*.0385,s*.0500)),z,z+.0125,BLEU_P,X.laque_p,.0016)) for s in(1,-1)]; rang(x+.0290,x+.0380,-.0440,.0440,z,z+.0225,larg=.022); rang(x+.0380,x+.0440,-.0360,.0360,z,z+.0170); return O
def tour_plumes(X):
    """la bordure : une rangée de plumes vertes devant une rangée de rouges ; elles s'ouvrent en haut, tombent sur les côtés et pendent en bas"""
    R=np.random.default_rng(31); V_,Vs,Rg,Rs=[],[],[],[]; x0,x1,l=B0,B1,LB
    P=[]      # le tour du cadre : (point, sens), en haut, puis à droite, en bas, à gauche
    def cote(k,rang):
        for i in range(k):
            t=(i+(.5 if rang else 0.))/k
            for s in(1,-1): x=x1-.010-(x1-x0-.020)*t; a=float(np.interp(t,[0,.10,.30,.60,.90,1],[38,66,100,122,136,148])); P.append((x,s*(l+.004),s*a,rang))
    def bout(k,rang,haut):
        for i in range(k): y=((i+.5)/k*2-1)*(l+.002)*(.96 if rang else 1.); P.append(((x1+.004) if haut else (x0-.004),y,(y/l*30. if haut else 180.-y/l*26.),rang))
    cote(31,0); cote(34,1); bout(16,0,True); bout(15,1,True); bout(16,0,False); bout(15,1,False)
    for x,y,a,r in P:
        a=rad(a+R.uniform(-9,9)); d=P3_(cos(a),math.sin(a),R.uniform(-.10,.03)-.05*r); f=P3_(R.uniform(-.14,.14),R.uniform(-.14,.14),1); s=1. if math.sin(a)>=0 else -1.; bas=x<x0
        if r==0: (V_ if R.random()<.68 else Vs).append((P3_(x,y,.0035+R.uniform(-.0015,.002))-d*.022,d,f,R.uniform(.080,.098)*(1.12 if bas else 1),.0185*R.uniform(.88,1.12),(-.10,0.,-s*R.uniform(.02,.20))))
        else: (Rg if R.random()<.72 else Rs).append((P3_(x,y,-.0045+R.uniform(-.002,.0015))-d*.010,d,f,R.uniform(.128,.158)*(1.10 if bas else 1),.0205*R.uniform(.88,1.12),(-.10,0.,-s*R.uniform(.04,.26))))
    return [plumes('bord',L_,m,g,pointue='feuille') for L_,m,g in((Rs,X.plrs,2),(Rg,X.plr,3),(Vs,X.plsp,4),(V_,X.plvp,5))]
def pavois_p(X):
    """le grand pavois : un cadre de roseaux ligaturés, deux bandes bleues à clefs, la vannerie en chevrons, le soleil de jade et la pyramide"""
    r=.0195; y=LB-r*.55; O=[]; xb,xh=B0+r*.6,B1-r*.6; zi=.0060; r2=.0098
    a0=B1-r*1.85-.012; b0=B0+r*1.85+.012; h=.0850; O+=vannerie(X,b0+h+.020,a0-h-.020,LB-.026,zi,.0168); O.append(bloc(B0+.01,B1-.01,-LB+.02,LB-.02,zi-.012,zi-.0025,(.030,.014,.006),X.brin,0))
    for i,s in enumerate((1,-1)): O+=canne(X,(B0,s*y,zi+.004),(B1,s*y,zi+.004),r,3+i); O+=canne(X,(B0+.03,s*(y-r-.0075),zi+.006),(B1-.03,s*(y-r-.0075),zi+.006),r2,5+i,.060,False)
    for i,x in enumerate((xb,xh)): O+=canne(X,(x,-LB+.004,zi+.007),(x,LB-.004,zi+.007),r,8+i,.070)
    l=y-r-.013
    for i,(x,q) in enumerate(((a0,1),(a0-h-.022,0),(b0,1),(b0+h+.022,0))): O+=canne(X,(x,-l-.010,zi+.007),(x,l+.010,zi+.007),r2*1.12,12+i,.052,False)
    O+=[bandeau_p(X,a0-h-.012,a0-.010,l+.006,zi+.004,HAUT_,2),bandeau_p(X,b0+.010,b0+h+.012,l+.006,zi+.004,BAS_,5)]; x0=b0+h+.036; O+=pyramide_p(X,x0,zi+.004); O+=soleil_p(X,x0+.285,zi+.006); O+=tour_plumes(X)
    zd=-.0125; O+=[boite('dos',B0+.008,B1-.008,a,b,zd-.004,zd+.004,X.dos_p,.002) for a,b in zip(np.linspace(-LB+.010,LB-.010,6)[:-1]+.001,np.linspace(-LB+.010,LB-.010,6)[1:]-.001)]+[boite('traverse',x-.016,x+.016,-LB+.016,LB-.016,zd-.018,zd-.004,X.dos_p,.004) for x in(B1-.090,-.200,B0+.110)]
    O+=[tube('poignee',[(-.085,0,-.014),(-.070,0,-.066),(.070,0,-.066),(.085,0,-.014)],.0148,X.cuirn,res=2)]; return _joint('pavois',O)
# ---- le casque et son éventail
def casque_p(A,X):
    Q,F,C=CP.forme(.0025 if FIN else .0055); dz=A['dz']; P=np.stack([Q[:,0],-Q[:,1],Q[:,2]+dz],1); o=objet('casque',[tuple(p) for p in P],[tuple(int(i) for i in f[::-1]) for f in F],X.sculpt); teinte_(o,C,np.zeros(len(P))); O=[lie(o,A['arm'],'head')]
    for s in(1,-1):      # les plaques d'oreille : un jade ovale dans son cadre
        L_=[cabochon(X,.0165,1.45,.30,4),teinte_ov(X,.0165,.0260),pose_o(tube_o(X,.0075,1.45),(0,-.0030,0))]; q=_joint('oreille',[maille(k) if k.type!='MESH' else k for k in L_]); pose_o(q,(s*.1130,-(CP.CF+.004),1.648+dz),s*rad(72)); O.append(lie(q,A['arm'],'head'))
    return O
def teinte_ov(X,a,b,r=.0052):
    """le cadre ovale de bois doré, tourné vers -Y"""
    an=np.linspace(0,2*pi,41)[:-1]; b_=np.linspace(0,2*pi,11)[:-1]; P=np.array([[((a+r*cos(t))*cos(q),-.0030-r*.9*math.sin(t),(b+r*cos(t))*math.sin(q)) for q in an] for t in np.r_[b_,b_[:1]]]); C=np.tile(PAILLE*1.1,P.shape[:2]+(1,))*(.7+.3*np.sin(np.r_[b_,b_[:1]]))[:,None,None]; return nappe_('cadre-o',P,C,X.sculpt,ferme=True)
def eventail_p(A,X):
    """les longues plumes vertes qui jaillissent derrière le casque et retombent, la grande rouge au milieu, les petites rouges au ras du crâne, deux rouges aux tempes"""
    rg=np.random.default_rng(17); zo=1.690+A['dz']; c=P3_(0,-.050,zo); G1,G2,G3,R1,R2=[],[],[],[],[]
    def met(L_,a,r0,y,l,w,arc,lean=.05,dv=0.,cb=-.05): s=1. if a>=0 else -1.; q=rad(a+rg.uniform(-1.6,1.6)); d=P3_(math.sin(q),lean+rg.uniform(-.03,.03),cos(q)); L_.append((c+P3_(math.sin(q)*r0[0],y,cos(q)*r0[1]+dv),d,P3_(0,-1,0),l*rg.uniform(.95,1.05),w*rg.uniform(.93,1.08),(cb,0.,-s*arc)))
    r0=(.074,.058); L0=lambda b:float(np.interp(b,[0,20,60,100,130],[.268,.285,.318,.300,.240])); K=lambda b:float(np.interp(b,[0,8,35,80,130],[.05,.45,.95,1.25,.70]))
    for a in(0,17,33,48,63,78,93,108,122):
        for s in((1,) if a==0 else (1,-1)): met(G1,s*a,r0,.010,L0(a),.0205,K(a),.04)
    for a in(9,25,41,56,71,86,101,116):
        for s in(1,-1): met(G2,s*a,r0,.024,L0(a)*.99,.0200,K(a)*.96,.12)
    for a in(4,30,56,82,108,127):
        for s in(1,-1): met(G3,s*a,r0,.040,L0(a)*.88,.0195,K(a)*.9,.22)
    met(R1,0,r0,-.006,.200,.0195,.0,.0)
    for a,l,arc in((104,.200,.62),(112,.165,.50)):
        for s in(1,-1): met(R1,s*a,(.092,.070),-.004,l,.0215,arc,.0)
    for a in(14,27,40,52,64,77,90): 
        for s in(1,-1): met(R2,s*a,r0,-.002,.082*(1.15 if a in(27,52) else .95),.0135,.10,-.03)
    return [plumes('eventail',L_,m,g,A=A,os_='head',pointue='feuille') for L_,m,g in((G3,X.plsp,7),(G2,X.plsp,8),(G1,X.plvp,9),(R2,X.plrs,10),(R1,X.plr,11))]
def boucles_p(A,X):
    """les deux grands disques de jade gravés d'une volute, cerclés de bois doré"""
    q_=_lieu(A); O=[]
    for s in(1,-1):
        c=np.array(q_(s*190,452,1790),float); c[0]=s*max(abs(c[0]),.088); c[2]=1.5590+A['dz']; sp=[(.0035+.0135*t,rad(560)*t) for t in np.linspace(0,1,46)]; L_=[cabochon(X,.0210,1.10,.16,4),teinte_ov(X,.0215,.0240,.0050),tube('volute',[(r*cos(a),-.0052+.0018*(r/.017)**2,r*1.1*math.sin(a)) for r,a in sp],.0019,X.jade,res=2),boule_('perle',(0,-.0050,0),.0036,X.jade,(1,.7,1),2),tube('tige',[(0,.012,.034),(0,.0,.022)],.0030,X.lien_p,res=2)]; o=_joint('boucle',[maille(q) if q.type!='MESH' else q for q in L_]); pose_o(o,c,s*.42); O.append(lie(o,A['arm'],'head'))
    return O
def cheveux_p(A,X):
    mat=poil_('jais_p',(.013,.0100,.0090)); return [longs(A,X,mat,n=900 if FIN else 220,long=.085,front=104,fin_=-26,dehors=.006,onde=.004,monte=.0005,zone=lambda a,e:(e>np.interp(np.abs(a),[0,60,80,100,180],[90,90,4,-14,-30]))&(e<np.interp(np.abs(a),[0,80,100,180],[4,10,2,-6])))]
# ---- les habits
def etages(L_,flare=0.):
    """les étages d'un brassard ou d'une jambière : (de, à, genre, nombre), de 0 à 1 dans la longueur"""
    G=np.array([[c=='#' for c in l] for l in CLE]); pal=np.array([JADE_N*1.2,OCRE*1.3,JADE_N*.8,CREME_N,JADE_N*1.5,BLEU_N*1.3,OCRE*1.1,JADE_N])
    def f(U,V_,th,v):
        l=V_.max(); ra=float(np.abs(U).max()/pi); b=bruit2(U,V_,.014,4,4); g=bruit2(U,V_,.0038,5,3); H=.0035+0*U; C=np.tile(CUIR_*.5,U.shape+(1,)); T=(th+180)/360
        for v0,v1,k,n in L_:
            e=np.minimum(V_-v0*l,v1*l-V_); q=e>-.0002; e=np.maximum(e,0); r=_bombe(e,.0040)
            if k=='jonc': h=.0060+.0060*r; c=OCRE*1.35*((.36+.64*r)*(.62+.38*(np.sin((U+V_*.8)*2*pi/.011)*.5+.5))*(1+.2*g))[...,None]
            elif k in('mosa','perles'):
                x=T*n; i=np.floor(x); fr=np.minimum(x-i,1-(x-i))*2*pi*ra/n-.0008; m=np.minimum(fr,e-.0004); r=_bombe(np.maximum(m,0),.0048 if k=='mosa' else .0060); an=np.hypot((x-i-.5)*2*pi*ra/n,V_-(v0+v1)/2*l); cr=np.exp(-((an-.0072)/.0014)**2)*((i%2==0)&(k=='mosa')); h=.0045+(.0070 if k=='mosa' else .0085)*r-.0028*cr; c=(pal[(i*3%8).astype(int)] if k=='mosa' else JADE_N*1.15)*((.34+.66*r)*(1+.28*b+.12*g)*(1-.55*cr))[...,None]
            elif k=='lattes': x=T*n+.10*np.sin(V_*60+np.floor(T*n)*2); i=np.floor(x); m=np.minimum(x-i,1-(x-i))*2*pi*ra/n; r2=_bombe(np.maximum(m-.0006,0),.0042); u=np.clip((V_-v0*l)/max((v1-v0)*l,1e-6),0,1); s_=np.sin(U*2*pi/.0032+3*np.sin(V_*40+i))*.5+.5; h=.0050+.0060*r2+flare*u-.0008*s_; c=PAILLE*.92*((.24+.76*r2)*(1+.12*np.sin(i*2.4))*(1-.30*s_**3)*(1+.22*b))[...,None]
            elif k=='clef':
                c0=(v1-v0)*l/8.4; m_=max(1,round(2*pi*ra/(8*c0))); i=np.floor((V_-v0*l)/c0-.7).astype(int); j=(np.floor(T*m_*8)%8).astype(int); on=(i>=0)&(i<7)&G[np.clip(i,0,6),j]; h=np.where(on,.0078,.0048)+.0004*g; c=np.where(on[...,None],OCRE*1.45*(1+.24*g+.12*b)[...,None],BLEU_N*1.25*(1+.25*b+.15*g)[...,None])
            else: h=.0052+.0014*r+.0006*np.sin(V_*2*pi/.0045); c=BLEU_N*1.15*((.55+.45*r)*(1+.3*b)*(.86+.14*np.sin(V_*2*pi/.0045)))[...,None]
            H=np.where(q,h,H); C=np.where(q[...,None],c,C)
        return H,np.clip(C,.004,.9)
    return f
def membres_p(A,X,BV):
    """l'anneau de jade au bras droit, les hauts brassards bleus et or, les jambières à étages : jades, toile bleue, lattes d'or évasées, jades encore"""
    O=[]; N,M_=(170,46) if FIN else (64,18); kz=A['kz']; a,d,hb,co,L_=axe_bras(A,'r'); w={'upperarm_r':1.}; O.append(tour_de(A,BV,a+d*L_*.62,d+P3_(.10,0,-.06),hb,-.024,.024,N,M_,etages(((0,.24,'jonc',0),(.24,.76,'mosa',14),(.76,1,'jonc',0))),X.pave,lambda q:w,'brassard-p',ec=.003))
    for c in 'lr':
        a,d,hb,co,L_=axe_bras(A,c,'lowerarm_'); w1={'lowerarm_'+c:1.}; f=lambda q,w1=w1:w1; O.append(tour_de(A,BV,a,d,hb,.36*L_,.97*L_,N,M_*2,etages(((0,.07,'jonc',0),(.07,.50,'clef',0),(.50,.57,'jonc',0),(.57,.77,'lattes',16),(.77,.82,'jonc',0),(.82,.93,'mosa',12),(.93,1,'jonc',0))),X.pave,f,'canon-p',ec=.004))
        a,b=(np.array(q,float) for q in A['B']['calf_'+c][:2]); d=nzv(b-a); T=lambda z:float((a[2]-z*kz)/-d[2]); sg=1 if c=='l' else -1; n=nzv(P3_(-sg*.06,-1,0)); w2={'calf_'+c:1.}; f=lambda q,w2=w2:w2
        O.append(tour_de(A,BV,a,d,n,T(.300),T(.135),N,M_*2,etages(((0,.52,'lattes',13),(.52,.57,'jonc',0),(.57,.84,'mosa',10),(.84,.89,'jonc',0),(.89,1,'perles',18))),X.pave,f,'bas-p',ec=.003)); O.append(tour_de(A,BV,a,d,n,T(.432),T(.252),N,M_*2,etages(((0,.07,'jonc',0),(.07,.33,'mosa',12),(.33,.40,'jonc',0),(.40,.55,'toile',0),(.55,.60,'jonc',0),(.60,1,'lattes',20)),.010),X.pave,f,'haut-p',ec=.006))
    return O
def collerette(A,X,BV):
    """la collerette de lames dorées, arrondies au bout, gravées d'un double trait"""
    Mt=Mantelet(A,BV,lambda a:.082+.012*abs(math.sin(rad(a))),ec=.0165); k=34; n,m=(k*9,26) if FIN else (k*4,9); an=np.linspace(-pi,pi,n+1)[:-1]; T=np.linspace(0,1,m); x=(an+pi)/(2*pi)*k; fr=np.abs((x-np.floor(x))*2-1); P=[];C=[]; long_=.94+.06*np.cos(np.floor(x)*1.9)
    for t in T: bout=np.sqrt(np.maximum(1-(fr*.98)**2*.0,0))*(1-.10*fr**3); p,nn,D=Mt.p(an,np.minimum(t*bout*long_,1),0.); e=np.minimum((1-fr)*.0080,(1-t)*.085*bout); r=_bombe(np.maximum(e,0),.0040); tr=np.exp(-((fr-.50)/.14)**2)*(t>.12)*(t<.90); P.append(p+nn*(.0012+.0062*r-.0026*tr)[:,None]); C.append(PAILLE*1.18*((.26+.74*r)*(1-.55*tr)*(1+.10*np.sin(np.floor(x)*2.3)))[:,None])
    o=nappe_('col',np.array(P),np.clip(C,.004,.9),X.sculpt,ferme=True); dehors(o,np.array([0,.0,1.36+A['dz']])); o['posee']=2; return coud(o,A,poids_mantelet(A)),Mt
def cape_p(A,X,BV):
    """le court manteau bleu jeté sur les deux épaules"""
    from scipy.interpolate import PchipInterpolator as PI; g=PI((-180,-140,-95,-55,-25,0,25,55,95,140,180),(.300,.262,.215,.170,.125,.112,.125,.170,.215,.262,.300)); Mt=Mantelet(A,BV,lambda a:float(g(a)),ec=.0130); m,k=(289,37) if FIN else (121,15); an=np.linspace(-pi,pi,m); tv=np.linspace(0,1,k); L_=np.interp(an,Mt.an,Mt.L); G=[]
    for t in tv: d=t*L_; p,n,_=Mt.p(an,t,0.); pli=np.sin(an*13+1.7*np.sin(an*3+.4))*.0046+np.sin(an*21+2.1*np.sin(an*2)+1)*.0024; r=p+n*(.0040+pli*st(d,.030,.090)+.024*st(d,.13,.24)*st(np.abs(an),1.75,2.35))[:,None]; r[-1]=r[0]; G.append(r)
    G=np.array(G); u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(G[-1],axis=0),axis=1))]; u=u/u[-1]*round(u[-1]/.300); o=drape_ferme(A,'mantelet',G,X.mante,poids_cape(A),.0062); o.data.attributes.new('cuf','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array([(u[j],(1-t)*L_[j]/.165,0) for t in tv for j in range(m)],'f4').ravel()); o['posee']=2; return o
def hache_p(X):
    """la hache de pierre verte : la lame polie passée dans le manche, le lien rouge croisé ; le tranchant vers +X, la main à 0"""
    n,m=(40,30) if FIN else (18,12); U,V_=np.meshgrid(np.linspace(0,2*pi,n+1)[:-1],np.linspace(0,1,m)); w=.0190+.0215*V_**1.6; e=.0165*np.sqrt(np.maximum(1-(np.maximum(V_-.30,0)/.70)**2.4,0))*np.sqrt(np.minimum(V_/.10+.05,1)); x=-.055+.190*V_+.010*(1-np.cos(U)**2)*V_**4; P=np.stack([x,e*np.sin(U),.365+w*np.cos(U)*np.sqrt(np.minimum(V_/.06+.10,1))],-1); b=bruit2(U*.03,V_*.19,.030,4,4); g=bruit2(U*.03,V_*.19,.006,5,3); C=JADE_N*1.0*(1+.42*b+.14*g)[...,None]*(1+.55*st(V_,.86,1.))[...,None]
    lm=nappe_('lame-j',P,np.clip(C,.004,.7),X.jade_s,ferme=True); dehors(lm,np.array([.04,0,.365])); L_=[lm,tube('manche-j',[(.006*math.sin(z*9),0,z) for z in np.linspace(-.105,.425,60)],lambda u:.0150+.0022*math.sin(u*9)+.0105*float(st(u,.74,.86))*(1-.35*float(st(u,.93,1.))),X.bois_l,res=4),boule_('pommeau',(0,0,-.108),.0200,X.bois_l,(1,1,.8),3),tours_(.0165,-.050,.100,X.lien_l,.0042),tours_(.0262,.318,.026,X.rouge_l,.0042),tours_(.0262,.398,.020,X.rouge_l,.0042)]
    for s in(1,-1):
        for q in(1,-1): L_.append(tube('croix',[(q*.030*u,s*(.0262+.004*(1-u*u)),.365+.040*u) for u in np.linspace(-1,1,12)],.0046,X.rouge_l,res=2))
    return _joint('epee',[maille(q) if q.type!='MESH' else q for q in L_])
def pavois_j(X):
    """le porte-pavois"""
    matieres_p(X); X.cuirr=cuir_('cuirr_p',(.150,.036,.019),.55,.5); A,Vi=corps_pavois(X); zc,dz,kz=A['mes']['zc'],A['dz'],A['kz']; muscles_(X.chair,.50)
    P_=peau(A,'peau',lambda C,D:~((tors_(D)>.70)&(C[:,2]>1.02)&(C[:,2]<1.30+dz)&(np.abs(C[:,0])<.150)),X.chair); O=[P_]; BV=appui([P_]); O+=pagne_l(A,X,.640*kz); J=O[1:2]; H=[echancre(peau(A,'corsage',lambda C,D:(tors_(D)>.66)&(C[:,2]>zc-.10)&(np.abs(C[:,0])<.172*A['kx']),X.lin_p,lambda Q:.011+.012*np.exp(-((Q[:,2]-zc-.135)/.035)**2)+plis(Q,16,.013,(1,1,.30)),1,.006,groupes=('helper-tights',)),dz=dz)]; O+=H; Ta=Taille(H+J,zc-.14,zc+.14); A['tronc_bas']=Ta
    O+=obi(A,X,Ta,zc+.030,.080,X.bleu_j,ec=.012,tours=3); Oj=O[-1:]; Q=pan_brode(A,X,appui(J+Oj),.560*kz,X.b_pagnet,.066,ec=.008,zh=zc-.004,evase=0.); Q['posee']=2; O+=[Q,frange_pan(A,Q,.075,X.bleu_j,pas=.0055)]
    B=appui(H+[P_]); Ma=cape_p(A,X,B); O.append(Ma); G=cape_n(A,X,X.b_cape,haut=1.325,bas=.330,l0=.180,l1=.350,y0=.106,y1=.235,frange=False); G[0].name='pan-dos'; G[0]['posee']=1; n,m=19,21; bro_(G[0],[(j/(m-1),1-i/(n-1)) for i in range(n) for j in range(m)]); O+=G+[frange_n(A,X,G[0],[tuple(v.co) for v in G[0].data.vertices][-m:],X.bleu_j,long=.075,r=.0030)]
    Co,_=collerette(A,X,appui([Ma,P_])); O.append(Co); O+=membres_p(A,X,BV)+lacets_j(A,X,.098); O+=Vi+cheveux_p(A,X)+sourcils(A,poil_('sourcil_c',(.012,.009,.008)),SOURCIL_P,9,900 if FIN else 150,(.005,.0080),pente=(.62,.85))+boucles_p(A,X)+casque_p(A,X)+eventail_p(A,X); A['bv_habit']=appui([Ma]+H)[0]
    A['outils']={'epee':hache_p(X),'pavois':pavois_p(X)}; A['O']=O; return A
