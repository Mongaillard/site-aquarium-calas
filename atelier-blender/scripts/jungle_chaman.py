# jungle_chaman.py : le vieux chaman des Océlans, le frondeur. Son visage est celui de l'image (tatouages verts, longs cheveux gris, anneaux de jade) ; sa tenue suit celle du peuple :
# la peau de jaguar jetée sur les épaules, ses deux pattes nouées sur la poitrine ; le collier de griffes et de jade ; le pagne et l'écharpe du camp ; à la ceinture les calebasses de venin, dessus leurs grenouilles jaunes ; aux chevilles les sonnailles.
from jungle import *; from jungle import _tour,_axe,_joint,_sep; from samourais import borde_attr
import visages,poils_jungle as PJ
from boreens3 import sculpte_torse,muscles_
from samourais2 import pose_taille
from jungle_lancier import lacets_j
from jungle_guerrier import peau_j,poids_peau,_bombe
from jungle_colosse import tour_de,nappe_,dehors
from jungle_taille import sculpte_m,bruit2,teinte_
from jungle_pretresse import Mantelet,_repere,plaque_or,cabochon,pose_o,tube_o,crepe
from jungle_javelots import matieres_l,poids_cape,pagne_l,carreaux,grecque_n,tour_pts,OCRE,CREME_N,JADE_N,BLEU_N
from casque_pavois import ell,cap,plus,moins
VENIN=np.array((.060,.420,.035)); CORNE=np.array((.052,.034,.022)); GOURDE=np.array((.330,.140,.036)); GRAINE_=np.array((.120,.050,.022))
def corps_chaman(X):
    """un vieil homme sec : peu de muscle, peu de chair"""
    A=corps_sam(X,.40,.20,'jun-chaman',tete=1.05,nue=True); A['eclat']=.04; return A,visage(A,X)
def matieres_c(X):
    matieres_l(X); X.chair=chair('chair_v',(.330,.150,.072)); X.sculpt=sculpte_m('sculpt_c',pierre=.38,grain=.0007,coat=.20); X.gourde=sculpte_m('gourde',pierre=.34,grain=.0006,coat=.30); X.kilt=borde_attr(crepe(coton_('kilt_c',(.360,.262,.150)),1.15),'jun-degres'); X.raphia=X.chanvre
    X.rouge_c=cuir_('perle_rc',(.330,.020,.014),.30,.2); X.jade_v=PJ.jade_pale()
    def lieu(t): a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='lieu'; s=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,a.outputs['Vector'],s.inputs[0]); return s.outputs[0],s.outputs[1]
    X.pelage_c=peau_j('pelage_c',lieu); X.equipe=[X.bleu_j,X.b_pagnet]; return X
def a_lieu(o,V_): o.data.attributes.new('lieu','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.asarray(V_,'f4').ravel()); return o
# ---- la peau de jaguar : longue dans le dos, courte sur les bras, deux pattes qui descendent sur la poitrine
_AP=(-180,-160,-140,-118,-92,-66,-46,-36,-26,-16,-9,0,9,16,26,36,46,66,92,118,140,160,180); _LP=(.470,.430,.330,.205,.112,.108,.140,.268,.318,.262,.066,.046,.066,.262,.318,.268,.140,.108,.112,.205,.330,.430,.470)
def pelisse(A,X,BV):
    from scipy.interpolate import PchipInterpolator as PI; g=PI(_AP,_LP); rg=np.random.default_rng(8); ph=rg.uniform(0,6.3,5)
    dent=lambda a:.0070*math.sin(a*.42+ph[0]+1.6*math.sin(a*.11+ph[1]))+.0045*math.sin(a*.93+ph[2]); Mt=Mantelet(A,BV,lambda a:float(g(a))+dent(a),ec=.0125); m,k=(433,45) if FIN else (145,17); an=np.linspace(-pi,pi,m); tv=np.linspace(0,1,k); L_=np.interp(an,Mt.an,Mt.L); G=[];W=[]
    for t in tv:
        d=t*L_; p,n,_=Mt.p(an,t,0.); dos=st(np.abs(an),1.9,2.6); pli=(.0052*np.sin(an*9+1.3*np.sin(an*2.3+.5))+.0030*np.sin(an*15+2.*np.sin(an*3+1)))*st(d,.05,.16)*(.35+.65*dos); r=p+n*(.0040+pli+.010*st(d,.20,.42)*dos+.0050*np.exp(-(d/.022)**2))[:,None]; r[-1]=r[0]; G.append(r); tri=np.where(np.abs(an)<pi/2,an,np.sign(an)*(pi-np.abs(an))); W.append(np.stack([.42+tri*(.100+.26*d)*1.,.62-d,0*d],1))
    G=np.array(G); f=poids_cape(A); o=drape_ferme(A,'mantelet',G,X.pelage_c,f,.0072); a_lieu(o,np.array(W).reshape(-1,3)); o['posee']=2; O=[o]
    b=G[-1]; q=np.r_[0,np.cumsum(np.linalg.norm(np.diff(b,axis=0),axis=1))]; s=np.arange(0,q[-1],.0042); P=np.stack([np.interp(s,q,b[:,j]) for j in range(3)],1); a_=np.interp(s,q,an); _,_,D=Mt.p(a_,1.,0.); O.append(poils_bord(A,X,P,D,f))
    for sg in(1,-1):      # au bout de chaque patte, ses griffes
        for j,da in enumerate((-6.5,-2.2,2.2,6.5)): p,n,D=Mt.p(rad(sg*26+da),.985,.006); O.append(coud(_repere(griffe(X,.026,.0044,X.corne_c),p[0],n[0],D[0]),A,f))
    p,n,D=Mt.p(rad(92),.42,.0115); gr=grenouille(X,.064,'vive',5); gr.data.transform(M.Rotation(rad(90),4,'X')@M.Rotation(rad(-52),4,'Z')); O.append(coud(_repere(gr,p[0],n[0],D[0]),A,f))
    p,n,D=Mt.p(pi,.93,.004); O+=queue(A,X,p[0],f)
    return O,Mt
def poils_bord(A,X,P,D,f):
    """le poil clair du ventre, qui dépasse tout autour de la peau"""
    R=np.random.default_rng(4); vs=[];fs=[]
    for p,d in zip(P,D):
        for _ in range(3 if FIN else 1):
            l=R.uniform(.010,.019); e=R.normal(0,.0032,3); u=nzv(d+R.normal(0,.20,3)); b=len(vs); w=.0019; x=nzv(np.cross(u,(0,1,.2))); y=np.cross(u,x); q=p-u*.004+e*.6
            for i,t in enumerate((0,.5,1.)): c=q+u*l*t+np.array([0,0,-.003])*t*t; vs+=[tuple(c+(x*cos(a)+y*math.sin(a))*w*(1,.8,.15)[i]) for a in(0,2.09,4.19)]
            fs+=[(b+3*i+j,b+3*i+(j+1)%3,b+3*i+3+(j+1)%3,b+3*i+3+j) for i in(0,1) for j in range(3)]
    return coud(objet('poil-bord',vs,fs,X.frange),A,f)
def griffe(X,l,r,mat):
    """une griffe courbe ; la racine en 0, la pointe vers le bas et vers le dehors (-Y)"""
    return maille(tube('griffe',[(0,-.30*l*math.sin(t*1.9)+.05*l,-l*t+.10*l*t*t) for t in np.linspace(0,1,9)],lambda u:r*float(np.interp(u,[0,.12,.35,.7,1],[.72,1.,.86,.48,.05])),mat,res=4))
def queue(A,X,p,f):
    """la queue du jaguar, qui pend au milieu du dos, le bout noir"""
    n=60 if FIN else 24; k=14 if FIN else 9; T=np.linspace(0,1,n); C=np.stack([.020*np.sin(T*5.2)*T,p[1]+.004+.010*np.sin(T*3.1),p[2]+.030-.430*T],1); r=np.interp(T,[0,.06,.5,.86,.96,1.],[.0190,.0175,.0150,.0165,.0110,.0015]); a=np.linspace(0,2*pi,k+1)[:-1]; P=C[:,None]+np.stack([np.cos(a),np.sin(a),0*a],-1)[None]*r[:,None,None]; o=grille('queue-c',[[tuple(q) for q in l] for l in P],X.pelage_c); W=np.stack([np.broadcast_to(a*.018+.30,(n,k)),np.broadcast_to((.55-.43*T)[:,None],(n,k)),np.zeros((n,k))],-1); o=maille(o); a_lieu(o,W.reshape(-1,3)[:len(o.data.vertices)]); w=f(p); return [coud(o,A,lambda q:w)]
# ---- le collier : griffes de jaguar, perles de jade et de graine rouge ; dessous, un rang de jade ; au milieu, la grenouille de jade
def collier_c(A,X,B):
    Mt=Mantelet(A,B,.22,ec=.0030); f=poids_buste(A); O=[]; os_=X.os_p
    def rang(d,r,mats,a0=180.,pas=2.02,e=(1,1,.9),nom='perles',coupe=None):
        an=np.radians(np.linspace(-a0,a0,361)); L_=np.interp(an,Mt.an,Mt.L); D_=d(np.degrees(an)) if callable(d) else np.full(len(an),d); p,n,D=Mt.p(an,D_/L_,r*.85); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; k=max(4,int(s[-1]/(pas*r))); L=[]
        for i in range(k):
            x=(i+.5)/k*s[-1]; c=np.array([np.interp(x,s,p[:,j]) for j in range(3)]); a=float(np.interp(x,s,np.degrees(an)))
            if coupe and abs(a)<coupe: continue
            L.append(boule_('perle',tuple(c),r,mats[i%len(mats)],e,2))
        return coud(_joint(nom,L),A,f)
    O.append(rang(.030,.0068,(X.jade_v,X.jade_v,X.jade_v,X.os_p))); prof=lambda a:.058+.062*np.exp(-(np.asarray(a)/52.)**2); O.append(rang(prof,.0056,(X.graine_c,X.rouge_c,X.graine_c),150))
    A_=np.arange(-74,75,12.3)
    for i,a in enumerate(A_): k=1-.38*(abs(a)/74)**1.5; l=.060*k; L_=np.interp(rad(a),Mt.an,Mt.L); p,n,D=Mt.p(rad(a),(prof(a)+.007)/L_,.0055); g=_joint('griffe-c',[griffe(X,l,.0090*k,X.os_g),tours_(.0084*k,-.004,.0095,X.lien_l,.0022)]); O.append(coud(_repere(g,p[0],n[0],D[0]),A,f))
    L_=np.interp(0,Mt.an,Mt.L); p,n,D=Mt.p(0.,(prof(0.)+.074)/L_,.004); gr=grenouille(X,.066,'jade'); gr.data.transform(M.Rotation(rad(90),4,'X')); O.append(coud(_repere(gr,p[0],n[0],D[0]),A,f)); q,n2,D2=Mt.p(np.array([0.,0.]),np.array([prof(0.)+.020,prof(0.)+.052])/L_,.005); O.append(coud(_joint('perles',[boule_('perle',tuple(q[0]),.0080,X.os_p,(1,.9,1),2),boule_('perle',tuple(q[1]*.5+q[0]*.5),.0072,X.rouge_c,(1,.9,1),2),boule_('perle',tuple(q[1]),.0064,X.jade_v,(1,.9,1),2)]),A,f)); return O
# ---- la grenouille de venin : le dos vers +Z, la tête vers -Y
def grenouille(X,l=.046,genre='vive',graine=3):
    from skimage.measure import marching_cubes as mc; pas=.026 if FIN else .045; x=np.arange(-pas*2,.62,pas); y=np.arange(-.66,.62,pas); z=np.arange(-.10,.46,pas); X_,Y,Z=np.meshgrid(x,y,z,indexing='ij'); x_=np.abs(X_); p=(x_,Y,Z); c=lambda a,b,r0,r1:cap(p,a,b,r0,r1)
    d=ell(p,(0,.06,.150),(.185,.330,.135)); d=plus(d,ell(p,(0,-.28,.180),(.175,.200,.115)),.12); d=plus(d,ell(p,(.112,-.300,.262),(.062,.070,.060)),.035)
    d=plus(d,c((.13,.30,.120),(.36,.10,.120),.085,.065),.05); d=plus(d,c((.36,.10,.110),(.30,.42,.055),.056,.036),.03); d=plus(d,c((.30,.42,.045),(.44,.30,.025),.034,.028),.03)
    d=plus(d,c((.14,-.14,.120),(.31,-.10,.090),.056,.042),.05); d=plus(d,c((.31,-.10,.080),(.33,-.32,.035),.040,.028),.03)
    for q in((.42,-.42),(.32,-.46),(.24,-.42)): d=plus(d,c((.33,-.32,.030),(*q,.018),.020,.024),.02)
    for q in((.56,.24),(.55,.34),(.48,.43)): d=plus(d,c((.44,.30,.024),(*q,.018),.018,.026),.02)
    d=d+.012*np.exp(-((Z-.150+.02*np.cos(Y*5))/.012)**2)*(Y<-.28)*(x_<.17); v,f,_,_=mc(d,0.,spacing=(pas,)*3); v=v+np.array([x[0],y[0],z[0]]); v2=v.copy(); v2[:,0]*=-1; g=v[:,0]>-1e-6
    k=np.all(g[f],1); F=f[k]; m=len(v); milieu=np.abs(v[:,0])<pas*.9; V_=np.r_[v,v2]; F=np.r_[F,F[:,::-1]+m]; o=objet('grenouille',[tuple(q) for q in V_*l],[tuple(map(int,q)) for q in F],X.sculpt); P=V_; ax=np.abs(P[:,0])
    if genre=='jade': b=bruit2(P[:,0]*l,P[:,1]*l,.010,4,4); C=np.array((.130,.200,.085))*(1+.45*b)[:,None]*(.55+.45*st(P[:,2],0,.16))[:,None]
    else:
        R=np.random.default_rng(graine); S=np.c_[R.uniform(-.2,.2,9),R.uniform(-.42,.42,9)]; e=np.min(np.hypot(P[:,None,0]-S[None,:,0],P[:,None,1]-S[None,:,1])/R.uniform(.7,1.25,9),1); noir=np.where(P[:,2]>.09,st(e,.085,.070),0); noir=np.maximum(noir,st(P[:,2],.050,.030)*.8); noir=np.maximum(noir,st(np.sqrt((ax-.128)**2+(P[:,1]+.345)**2+(P[:,2]-.275)**2),.052,.044)); noir=np.maximum(noir,.9*np.exp(-((np.sin(ax*34+P[:,1]*9))/.35)**2)*(ax>.27)); C=np.array((.900,.540,.010))*(1-noir)[:,None]+np.array((.010,.009,.012))*noir[:,None]
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=l*1e-4); bm.to_mesh(o.data); bm.free(); Q=np.array([v.co for v in o.data.vertices])/l; from scipy.spatial import cKDTree; i=cKDTree(P).query(Q)[1]; teinte_(o,np.clip(C[i],.004,.9),np.zeros(len(i))); o.data.shade_smooth(); return o
# ---- la calebasse de venin : deux panses, une bande gravée, le venin qui a coulé du goulot, le bouchon de bois sous sa feuille, son filet de corde ; l'attache en z=0
def calebasse_c(X,k=1.,graine=1,corde_=True):
    n,m=(96,120) if FIN else (30,36); T=np.linspace(0,1,m); z=-.155+.140*T; r=np.interp(T,[0,.03,.08,.18,.32,.46,.58,.66,.74,.82,.89,.95,1.],[.004,.018,.030,.043,.0490,.0445,.030,.0205,.0225,.0245,.0205,.0128,.0112]); from scipy.ndimage import gaussian_filter1d as gf; r[4:]=gf(r,m/48)[4:]; an=np.linspace(0,2*pi,n+1)[:-1]; AA,TT=np.meshgrid(an,T); RR=np.broadcast_to(r[:,None],AA.shape).copy(); U=AA*.045; V_=TT*.140; b=bruit2(U,V_,.030,4+graine,4); g=bruit2(U,V_,.006,5+graine,3)
    C=GOURDE*(1+.40*b+.16*g)[...,None]*(1+.30*st(TT,.30,.95))[...,None]; H=.0007*b
    v=(TT-.235)/.200; q=(v>0)&(v<1); fr=np.floor(AA/(2*pi)*48).astype(int)%8; i=np.clip(np.floor(v*8-.5),-1,7).astype(int); from jungle_motifs import CLE; G=np.array([[c=='#' for c in l] for l in CLE]); on=q&(i>=0)&(i<7)&G[np.clip(i,0,6),fr]; li=np.minimum(np.abs(v),np.abs(v-1))<.055; tr=on|li; C=np.where(tr[...,None],CREME_N*.95*(1+.2*g)[...,None],np.where(q[...,None],C*.42,C)); H=H-.0011*(q&~tr)
    R=np.random.default_rng(20+graine); co=np.zeros_like(AA)      # les coulures
    for a0 in R.uniform(0,2*pi,6): bas=R.uniform(.34,.74); w=R.uniform(.10,.20); da=np.abs((AA-a0+pi)%(2*pi)-pi); la=w*(1+.55*np.exp(-((TT-bas-.02)/.035)**2)); co=np.maximum(co,st(da/la,1.,.62)*st(TT,bas-.012,bas+.012))
    co=np.maximum(co,st(TT+.03*np.sin(AA*3+graine),.915,.945)); C=C*(1-co)[...,None]+VENIN*(1+.35*b)[...,None]*co[...,None]; H=H+.0016*co; RR=RR+H; P=np.stack([RR*np.cos(AA),RR*np.sin(AA),np.broadcast_to(z[:,None],AA.shape)],-1); o=nappe_('panse',P,np.clip(C,.004,.9),X.gourde,ferme=True); dehors(o,np.array([0,0,-.105])); L_=[o]
    L_+=[revolution('bouchon',[(.0095,-.022),(.0125,-.014),(.0150,-.004),(.0120,.004),(.004,.006)],X.bois_l,14),tours_(.0215,-.0655,.012,X.raphia,.0026),tours_(.0140,-.0225,.0085,X.raphia,.0022)]
    if corde_: L_.append(maille(tube('anse',[(.0150*cos(a),.004,-.018+.050*math.sin(a)) for a in np.linspace(0,pi,14)],.0026,X.raphia,res=2)))
    o=_joint('calebasse-c',[maille(q) if q.type!='MESH' else q for q in L_]); o.data.transform(M.Scale(k,4)); return o
def charge(A,X,Ta,z,ec):
    """à la ceinture : quatre calebasses, un bouquet de feuilles séchées, une bourse de peau"""
    O=[]; b0=bas_(A)
    def pend(o,a,dz_=0.,e=0.,r=0.):      # ce qui pend suit le pagne quand la cuisse se lève
        p=np.array(Ta.p(np.array([float(a)]),z+dz_,ec+e)[0],float); o.data.transform(M.Translation(V(tuple(p)))@M.Rotation(rad(a),4,'Z')@M.Rotation(rad(r),4,'Y')); w=b0(np.array([p[0]*.8,p[1],z-.13])); return coud(o,A,lambda q,w=w:w)
    for i,(a,k,r) in enumerate(((41,1.04,4),(106,.90,-3),(-86,.94,-4),(-142,.84,4))): O.append(pend(calebasse_c(X,k,i+1),a,-.020,.049*k,r))
    R=np.random.default_rng(12); K=[(P3_(.014*(i%3-1),-.004*(i%2),-.006*(i%2)),P3_(R.uniform(-.42,.42),R.uniform(-.25,.05),-1),P3_(R.uniform(-.4,.4),-1,0),R.uniform(.105,.150),.0125,-.16) for i in range(9)]; b_=plumes('feuilles-c',K,X.herbe_c,9,pointue='feuille'); O.append(pend(_joint('herbes-c',[b_,tours_(.0165,-.012,.016,X.raphia,.0026)]),132,-.020,.024))
    b_=_joint('bourse-c',[boule_('sac',(0,-.004,-.055),.044,X.cuir_c,(1.,.62,1.12),3),tours_(.0190,-.012,.012,X.raphia,.0026),revolution('fronce',[(.013,-.010),(.018,.002),(.026,.012),(.024,.013),(.012,.004)],X.cuir_c,18,(1,.7)),boule_('perle',(0,-.0325,-.052),.0085,X.jade_v,(1,.6,1),2)]); O.append(pend(b_,-114,-.018,.022)); return O
def echarpe_c(A,X,Ta,zc):
    """l'écharpe du camp, nouée à gauche, ses deux bouts frangés ; dessus, une corde de raphia"""
    from samourais2 import obi,noeud_obi; f=poids_taille(A,zc); O=obi(A,X,Ta,zc,.074,X.bleu_j,ec=.011,tours=3); P=Ta.p(np.linspace(-180,180,97)[:-1],zc-.004,.0245); O.append(coud(maille(tube('jonc-c',[tuple(p) for p in P],lambda u:.0062*(1+.12*math.sin(u*420)),X.raphia,ferme=True,res=2)),A,f)); return O
# ---- les membres
def frise(o,bas,h=.112,n=3):
    """la bande tissée de montagnes à degrés, tout autour de l'ourlet"""
    q=np.array([v.co for v in o.data.vertices]); a=np.arctan2(q[:,0],-(q[:,1]+.028)); o.data.attributes.new('cuf','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.stack([a/(2*pi)*n+.5,(q[:,2]-bas)/h-.06,0*a],1).astype('f4').ravel())
def membres_c(A,X,BV):
    O=[]; N,M_=(170,46) if FIN else (64,18); kz=A['kz']; pal=[CREME_N*.9,JADE_N*1.2,CREME_N*.8,(.200,.022,.016),CREME_N*.95,JADE_N*.9]
    for c in 'lr':
        a,d,hb,co,L_=axe_bras(A,c,'lowerarm_'); w1={'lowerarm_'+c:1.}; f=lambda q,w1=w1:w1; O.append(tour_de(A,BV,a,d,hb,.70*L_,.90*L_,N,M_+20,grecque_n(.16,BLEU_N*1.15,CREME_N*.9),X.mosaique,f,'canon-c',ec=.003)); O.append(tour_de(A,BV,a,d,hb,.915*L_,.985*L_,N,20 if FIN else 10,carreaux(12,pal,.0,1.,haut=.0080),X.mosaique,f,'perles-c',ec=.003))
        a,d,hb,co,L_=axe_bras(A,c); w={'upperarm_'+c:1.}; P=tour_pts(BV,a,d,hb,L_*.63,120 if FIN else 48,.0062); O.append(coud(maille(tube('lien-bras',[tuple(p) for p in P],lambda u:.0062*(1+.12*math.sin(u*260)),X.raphia,ferme=True,res=2)),A,lambda q,w=w:w)); O.append(franges(A,P+d*.004,.058,X.rouge_l,lambda q,w=w:w,r=.0032,graine=6,var=.20,nom='frange-bras'))
        sg=1 if c=='l' else -1; a,b=(np.array(q,float) for q in A['B']['calf_'+c][:2]); d=nzv(b-a); T=lambda z:float((a[2]-z*kz)/-d[2]); n=nzv(P3_(-sg*.06,-1,0)); w2={'calf_'+c:1.}; f=lambda q,w2=w2:w2
        for z_,k in((.405,0),): P=tour_pts(BV,a,d,n,T(z_),130 if FIN else 50,.0064); O.append(coud(maille(tube('lien-genou',[tuple(p) for p in P],lambda u:.0066*(1+.12*math.sin(u*300)),X.raphia,ferme=True,res=2)),A,f)); O.append(franges(A,P+d*.004,.085,X.rouge_l,f,r=.0036,graine=8,var=.16,nom='frange-genou'))
        for j,z_ in enumerate((.205,.172,.139)): O.append(sonnailles(A,X,tour_pts(BV,a,d,n,T(z_),96,.0040),d,f,.0135-.0006*j,j+3*(sg>0)))
    return O
def sonnailles(A,X,P,d,f,r,graine):
    """un rang de coques de graines ouvertes, serrées sur leur corde : le chaman sonne en marchant"""
    s=np.r_[0,np.cumsum(np.linalg.norm(np.roll(P,-1,0)-P,axis=1))]; Q=np.r_[P,P[:1]]; n=int(s[-1]/(r*1.62)); R=np.random.default_rng(graine); c0=P.mean(0); L_=[maille(tube('corde',[tuple(p) for p in P],.0034,X.raphia,ferme=True,res=1))]
    for i in range(n):
        c=np.array([np.interp((i+R.uniform(.35,.65))/n*s[-1],s,Q[:,j]) for j in range(3)]); u=nzv((c-c0)-d*((c-c0)@d)); o=boule_('coque',(0,0,0),r*R.uniform(.88,1.08),(X.graine_c,X.graine_d)[int(R.integers(2))],(.80,.62,1.05),2); z=nzv(d*(1.)+u*R.uniform(.10,.45)+np.cross(d,u)*R.normal(0,.16)); y=-nzv(u-z*(u@z)); x=np.cross(y,z); T=np.eye(4); T[:3,0],T[:3,1],T[:3,2],T[:3,3]=x,y,-z,c+u*r*.42+d*r*.55; o.data.transform(M(T.tolist())); L_.append(o)
    return coud(_joint('sonnailles',L_),A,f)
# ---- les plumes piquées dans les cheveux, à l'arrière
def aigrette_c(A,X):
    dz=A['dz']; R=np.random.default_rng(5); bv=PJ.crane_(A)[0]; c0=P3_(0,-.055,1.640+dz); h=bv.ray_cast(V(tuple(c0)),V(tuple(nzv(P3_(-.30,.62,1)))))[0]; p=np.array(h)+nzv(np.array(h)-c0)*.0085; K=[(p+P3_(.004*(i-2),.003*abs(i-2),0),P3_(-.16+.10*(i-2),.80,.62-.10*abs(i-2)),P3_(.10*(i-2),-.45,1),l,.0150,(-.05,.34)) for i,l in enumerate((.300,.345,.375,.340,.290))]; O=[plumes('plumes-c',[(*k[:3],k[3]*1.12,k[4]*1.35,k[5]) for k in K],X.pl_b,3,pointue='feuille'),plumes('plumes-c2',[(p+P3_(-.004,-.004,.004),P3_(-.18,.72,.80),P3_(0,-.5,1),.190,.0125,(-.05,.20)),(p+P3_(.006,-.004,.004),P3_(.06,.76,.76),P3_(0,-.5,1),.165,.0120,(-.05,.20))],X.plr,4,pointue='feuille')]; o=_joint('aigrette-c',O+[boule_('perle',tuple(p),.0110,X.os_p,(1,1,1.2),2)]); return [lie(o,A['arm'],'head')]
# ---- la fronde : deux brins tressés, la poche de cuir du camp, la petite calebasse de venin
def fronde_c(X):
    brin=lambda n,m:_joint(n,[maille(tube('b',[(.0009*math.sin(t*170),.0009*cos(t*170),t) for t in np.linspace(0,1,130 if FIN else 40)],.0050,m,res=2))]); g=[[(.064*u*(1-.25*v*v),.048*v,-.032*(1-u*u)*(1-.35*v*v)) for v in np.linspace(-1,1,9)] for u in np.linspace(-1,1,13)]; p=grille('poche',g,X.cuir_c,False); m=p.modifiers.new('e','SOLIDIFY'); m.thickness=.007; m.offset=-1; b=[maille(tube('ourlet',[g[i][j] for i in range(13)],.0042,X.bleu_j,res=2)) for j in(0,8)]
    c=calebasse_c(X,.74,9,False); c.data.transform(M.Rotation(rad(90),4,'Y')@M.Translation((0,0,.070))); return {'brin1':brin('brin1',X.raphia),'brin2':brin('brin2',X.lien_l),'poche':_joint('poche',[maille(p)]+b),'pierre':_joint('pierre',[c])}
class _Dos:
    """la peau et la pelisse ensemble, pour que les cheveux tombent dessus"""
    def __init__(s,B): s.B=B
    def ray_cast(s,*a): h=[r for r in(b.ray_cast(*a) for b in s.B) if r[0] is not None]; return min(h,key=lambda r:r[3]) if h else (None,)*4
    def find_nearest(s,*a): return min((r for r in(b.find_nearest(*a) for b in s.B) if r[0] is not None),key=lambda r:r[3])
def chaman_j(X):
    """le vieux chaman"""
    matieres_c(X); X.corne_c=cuir_('corne_c',tuple(CORNE),.26,.2); X.os_g=cuir_('os_g',(.520,.385,.215),.30,.25); X.graine_c=cuir_('graine_c',tuple(GRAINE_),.34,.35); X.graine_d=cuir_('graine_d',(.210,.110,.046),.38,.35); X.cuir_c=cuir_('cuir_c',(.170,.074,.030),.56,.5); X.herbe_c=plume_m('herbe_c',(.105,.120,.030))
    A,Vi=corps_chaman(X); zc,dz,kz=A['mes']['zc'],A['dz'],A['kz']; muscles_(X.chair,.45); P_=normales_(sculpte_torse(A,peau(A,'peau',lambda C,D:C[:,2]>-1,X.chair),.42)); O=[P_]; BV=appui([P_]); J=pagne_l(A,X,.585*kz); O+=J; frise(J[0],.585*kz)
    tr_=peau(A,'tronc',lambda C,D:tors_(D)+D['thigh_l']+D['thigh_r']>.60,X.chair); Ta=Taille(J[:1]+[tr_],zc-.16,zc+.12); jette([tr_]); A['tronc_bas']=Ta; zt=zc+.012; O+=echarpe_c(A,X,Ta,zt); Oj=O[-2:-1]
    for s,bas,w in((1,.440,.080),(-1,.500,.086)):
        Q=pan_brode(A,X,appui(J[:1]+Oj),bas*kz,X.b_pagnet,w,ec=.010,zh=zt-.004,evase=.04) if s>0 else None
        if Q: Q['posee']=2; O+=[Q,frange_pan(A,Q,.070,X.bleu_j,pas=.0055)]
    D_=pan_s(A,X,180,.098,.455*kz,zh=zt-.004,ec=.024,mat=X.b_pagnet,evase=.10); D_['posee']=2; O+=[D_,frange_pan(A,D_,.060,X.bleu_j,pas=.0055)]      # le même pan derrière : on reconnaît le camp de dos
    O+=charge(A,X,Ta,zt-.026,.022); Pe,Mt=pelisse(A,X,BV); O+=Pe; O+=collier_c(A,X,appui([Pe[0],P_])); O+=membres_c(A,X,BV)+lacets_j(A,X,.098)
    nu=PJ.nue_; bp=appui([Pe[0]]); PJ.nue_=lambda A_:_Dos([nu(A_)]+list(bp))
    try: ch=PJ.chevelure(A,X)
    finally: PJ.nue_=nu
    O+=Vi+ch+PJ.bijoux(A,X)+aigrette_c(A,X); A['bv_habit']=bp[0]; A['outils']=fronde_c(X); A['O']=O; return A
