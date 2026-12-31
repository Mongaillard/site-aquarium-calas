# jungle_javelots.py : le lanceur de javelots, d'après ouvriers-engins.png. Torse nu, cape courte jetée en travers de la poitrine, grande cape, couronne de plumes rouges et vertes, lames d'obsidienne à la ceinture ; le propulseur dans la main droite, trois javelots dans la gauche.
from jungle import *; from jungle import _tour,_axe,_joint,_sep
import visages
from boreens2 import cape_n,frange_n,longs
from boreens3 import sculpte_torse,muscles_
from samourais import borde_attr
from jungle_lancier import lacets_j
from jungle_guerrier import jades,_plaque,_bombe
from jungle_colosse import tour_de,nappe_,dehors,CUIR_
from jungle_motifs import CLE
from jungle_taille import OR_,OR_S,sculpte_m,bruit2
from jungle_pretresse import Mantelet,poids_mantelet,plaque_or,cabochon,pose_o,tube_o,matieres_pr,crepe,_front,_lacet
from poils_neufs import poil_,crane_,_lieu
from poils_jungle import disques,sourcils_c
JADE_N=np.array((.040,.140,.078)); BLEU_N=np.array((.012,.036,.150)); OCRE=np.array((.360,.225,.090)); CREME_N=np.array((.470,.345,.190))
def corps_javelots(X,muscle=.96,poids=.42,tete=1.03):
    """le corps et le visage du guerrier ; sous chaque œil, une barre rouge et sa coulure"""
    im=visages._image; visages._image=lambda n,b=False:im(n.replace('jun-guerrier','jun-lanceur' if n.endswith('peau') else 'jun-colosse'),b)
    try: A=corps_sam(X,muscle,poids,'jun-guerrier',tete=tete,nue=True); A['eclat']=.04; return A,visage(A,X)
    finally: visages._image=im
def matieres_l(X):
    matieres_pr(X); X.chair=chair('chair_l',(.300,.146,.080)); X.mosaique=sculpte_m('mosaique',pierre=.40,grain=.0007,coat=.22); X.kilt=crepe(coton_('kilt_l',(.425,.335,.215)),1.15); X.mante=borde_attr(crepe(coton_('mante_l',tuple(x*1.05 for x in BLEU_S)),.60),'jun-mante-t'); X.b_cape=tisse_('b_cape_l','jun-cape-t',rug=.92,prof=.0030,sale=.10); X.b_pagnet=tisse_('b_pagne_t','jun-pagne-t',rug=.92,prof=.0032,sale=.10)
    X.bambou=bois_('bambou_l',(.330,.160,.046),.40,.55); X.bois_l=bois_('bois_l',(.150,.060,.021),.46,.60); X.obsid_l=obsidienne_(); X.obsid_l.name='obsid_l'; q_=principe(X.obsid_l); q_.inputs['Roughness'].default_value=.20; q_.inputs['Coat Weight'].default_value=.20; X.rouge_l=etoffe('rouge_l',(.330,.014,.013),.8,ech=20,rug=.85); X.semelle=cuir_('semelle_l',(.105,.052,.024),.62,.5); X.cuirn=cuir_('bride_l',(.070,.033,.017),.55,.5); X.lien_l=cuir_('lien_l',(.200,.095,.036),.60,.5); X.plr=plume_m('plume_lr',(.330,.0135,.0150)); X.plv=plume_m('plume_lv',(.0085,.070,.026)); X.pls=plume_m('plume_ls',(.0050,.040,.017))
    X.equipe=[X.bleu_j,X.mante,X.b_cape,X.b_pagnet]; return X
# ---- la cape courte : elle passe sur l'épaule droite, barre la poitrine et couvre tout le bras gauche
_AL=(-180,-135,-95,-60,-30,0,30,58,90,120,150,180); _LL=(.300,.235,.172,.128,.119,.108,.172,.360,.385,.360,.315,.300)
def poids_cape(A):
    from jungle_guerrier import poids_peau
    h_=poids_buste(A); kx=A['kx']; g_=poids_peau(A,'body',60)
    def f(q):
        k=float(st(abs(q[0]),.095*kx,.150*kx)); a=f0(q); b=g_(q); return {n:(1-k)*a.get(n,0)+k*b.get(n,0) for n in set(a)|set(b)}
    def f0(q):
        s='l' if q[0]>0 else 'r'; k=float(st(abs(q[0]),.105*kx,.225*kx)); u=.58+.42*float(st(abs(q[0]),.215*kx,.300*kx)); w={b:v*(1-.86*k) for b,v in h_(q).items()}; w['clavicle_'+s]=.86*k*(1-u); w['upperarm_'+s]=.86*k*u; return w if k<.999 or u<.999 else {'upperarm_'+s:1.}
    return f
def cape_courte(A,X,BV):
    from scipy.interpolate import PchipInterpolator as PI; g=PI(_AL,_LL); Mt=Mantelet(A,BV,lambda a:float(g(a)),ec=.0150); m,k=(289,41) if FIN else (121,17); an=np.linspace(-pi,pi,m); tv=np.linspace(0,1,k); L_=np.interp(an,Mt.an,Mt.L); G=[]
    for t in tv:
        d=t*L_; p,n,_=Mt.p(an,t,0.); x=p[:,0]; pli=np.abs(np.sin(d/.026+1.5*np.sin(an*1.3+.6)+.8*x/.1))**.7*.0075+np.sin(d/.034+1.3*np.sin(an*2.1)+2.2)*.0050-.0030; bord=np.exp(-(((L_-d)/.012)**2)); col=.0105*np.exp(-((d-.012)/.012)**2)+.0080*np.exp(-((d-.042)/.012)**2)*(.6+.4*np.sin(an*3+1)); r=p+n*(.0040+pli*st(d,.020,.060)*(1-.55*bord)+col)[:,None]; r[-1]=r[0]; G.append(r)
    G=np.array(G); u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(G[-1],axis=0),axis=1))]; u=u/u[-1]*round(u[-1]/.300); o=drape_ferme(A,'mantelet',G,X.mante,poids_cape(A),.0062); o.data.attributes.new('cuf','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array([(u[j],(1-t)*L_[j]/.165,0) for t in tv for j in range(m)],'f4').ravel()); o['posee']=2; return o,Mt
# ---- la couronne
def bandeau(A,X,z0,h=.066,penche=.046,ec=.0135):
    """le large bandeau : deux gros cordons d'or tressés, entre eux la mosaïque de pierres vertes et bleues"""
    from visages import _peau_bvh; bv,bf=crane_(A)[0],_peau_bvh(A); c=np.array([0,-.068,0]); n,m=(220,30) if FIN else (90,14); an=np.linspace(-pi,pi,n+1)[:-1]; T=np.linspace(0,1,m); R=np.zeros((m,n)); from scipy.ndimage import gaussian_filter
    z=lambda t,a:z0+h*t-penche*(1-np.cos(a))/2
    for i,t in enumerate(T):
        for j,a in enumerate(an): u=np.array([math.sin(a),-cos(a),0]); p0=c+[0,0,float(z(t,a))]; q=(bf if abs(a)<1.05 else bv).ray_cast(V(tuple(p0+u*.3)),V(tuple(-u)))[0]; R[i,j]=np.linalg.norm(np.array(q)[:2]-c[:2]) if q else 0
    for j in range(n): v=R[:,j]; R[:,j]=np.where(v>0,v,v.max())
    R=np.maximum.accumulate(R[::-1],0)[::-1]; R=np.maximum(gaussian_filter(R,(3,3),mode=('nearest','wrap')),R-.001); R=R*.55+R.max(0)[None]*.45; r0=R.mean(); AA,TT=np.meshgrid(an,T); U,V_=AA*r0,TT*h; H=np.zeros(U.shape); C=np.tile(CREME_N*.35,U.shape+(1,)); b=bruit2(U,V_,.012,3,4); g=bruit2(U,V_,.004,4,3)
    for v0,v1,co in((.0,.23,OCRE*1.15),(.77,1.,OCRE)):
        e=np.minimum(V_-v0*h,v1*h-V_); q=e>0; r=_bombe(e,.0075); w=np.sin((U+V_*1.1)*2*pi/.0125)*.5+.5; H=np.where(q,.0060+.0085*r-.0022*(1-w),H); C=np.where(q[...,None],co*((.35+.65*r)*(.45+.55*w)*(1+.2*g))[...,None],C)
    pas=.0150; x=U/pas+.5*(np.floor((V_/h-.25)/.25)%2); k=np.floor(x); rg=np.floor((V_/h-.25)/.25); fr=np.minimum(x-k,1-(x-k))*pas; fv=np.minimum((V_/h-.25)%.25,.25-(V_/h-.25)%.25)*h; e=np.minimum(fr,fv)-.0007; q=(e>0)&(V_>.25*h)&(V_<.75*h); r=_bombe(e,.0028); s=((k*7+rg*13)%11).astype(int); pal=np.array([JADE_N,BLEU_N,JADE_N*1.35,CREME_N*.8,BLEU_N*1.5,JADE_N*.8,(.10,.20,.21),JADE_N,OCRE,BLEU_N,(.075,.180,.150)]); H=np.where(q,.0045+.0032*r,np.where((V_>.23*h)&(V_<.77*h),.0040,H)); C=np.where(q[...,None],pal[s]*((.45+.55*r)*(1+.28*b))[...,None],C)
    D=np.stack([np.sin(AA),-np.cos(AA),0*AA],-1); P=c+D*(R+ec+H)[...,None]; P[...,2]=z(TT,AA); o=nappe_('bandeau',P,np.clip(C,.004,.9),X.mosaique,ferme=True,jupe=-D*(.010+H)[...,None]); dehors(o,c+[0,0,z0+h/2]); return lie(o,A['arm'],'head'),(c,R+ec,z)
def couronne_l(A,X):
    """le bandeau, la plaque d'or et son grand cabochon de jade, l'éventail de plumes rouges devant de longues plumes vertes qui retombent"""
    dz=A['dz']; z0=1.683+dz; O=[]; o,(c,R,z)=bandeau(A,X,z0); O.append(o); fy=float(c[1]-R[len(R)//2,R.shape[1]//2]); rx=float(R[len(R)//2,R.shape[1]//4])
    zp=z0+.050; pl=[plaque_or(X,.0350,.0500,4,ep=.0100,evase=.16),]; pl[0].data.transform(M.Translation((0,0,0))); pl+=[pose_o(tube_o(X,.0268,1.44),(0,-.0095,-.004)),pose_o(cabochon(X,.0250,1.46,.50,6),(0,-.0080,-.004)),pose_o(tube_o(X,.0110,1.05),(0,-.0185,.004)),pose_o(cabochon(X,.0080,1.05,.70,8),(0,-.0180,.004))]
    for s in(1,-1): pl+=[boule_('clou',(s*.027,-.0095,.037),.0042,X.or_,(1,.7,1),2),boule_('clou',(s*.0245,-.0095,-.040),.0040,X.or_,(1,.7,1),2)]
    pl=_joint('plaque-front',[maille(q) if q.type!='MESH' else q for q in pl]); pose_o(pl,(0,fy-.0125,zp),0,0,rad(-7)); O.append(lie(pl,A['arm'],'head'))
    rg=np.random.default_rng(23); zo=z0+.030; L1,L2,L3,L4=[],[],[],[]
    def rang(L_,A_,r0,y0,l0,w,lean,chute,tour=1.):
        for a in A_:
            s=1. if a>=0 else -1.; b=abs(a); aa=a+rg.uniform(-.022,.022); si=math.sin(aa); p=P3_((rx-.004)*si*r0,fy+.012+.085*si*si+y0,zo-.016*(1-cos(aa))+.020*max(cos(aa),0)); ad=aa*tour; d=P3_(math.sin(ad),lean+rg.uniform(-.04,.04),cos(ad)); L_.append((p,d,P3_(0,-1,0),l0(b)*rg.uniform(.93,1.07),w*rg.uniform(.90,1.10),(-.05,0.,-s*(chute(b)+rg.uniform(-.07,.07)))))
    ip=lambda X_,Y_:(lambda b:float(np.interp(b,X_,Y_)))
    lv,cv=ip([0,.5,1.1,1.7,2.3],[.235,.250,.255,.245,.215]),ip([0,.18,.7,1.4,2.3],[.30,1.05,1.45,1.25,.60]); lr,cr=ip([0,.22,1.0,1.7,2.3],[.215,.172,.158,.160,.150]),ip([0,.2,.8,1.6,2.3],[.02,.30,.62,.60,.30])
    rang(L3,np.linspace(-2.25,2.25,21),.95,.046,lambda b:lv(b)*1.06,.0250,.30,cv,.80); rang(L2,np.linspace(-2.12,2.12,16),.97,.031,lambda b:lv(b)*.93,.0245,.20,cv,.84); rang(L1,np.linspace(-2.02,2.02,20),1.,.018,lambda b:lr(b)*1.02,.0185,.12,cr,.92); rang(L4,np.linspace(-1.86,1.86,15),1.02,.006,lambda b:lr(b)*(1. if b<.05 else .90),.0195,.05,cr,.94)
    return O+[plumes('eventail',L3,X.pls,7,A=A,os_='head',pointue='feuille'),plumes('eventail',L2,X.plv,8,A=A,os_='head',pointue='feuille'),plumes('eventail',L1,X.pl_f,18,A=A,os_='head',pointue='feuille'),plumes('eventail',L4,X.plr,9,A=A,os_='head',pointue='feuille')]
def boucles_l(A,X):
    """les deux grands disques de jade cerclés d'or, tournés vers l'avant, un œil plus sombre au milieu"""
    q_=_lieu(A); O=[]
    for s in(1,-1):
        c=np.array(q_(s*190,440,1790),float); c[0]=s*max(abs(c[0]),.094); L_=[cabochon(X,.0235,1.08,.20,4),pose_o(tube_o(X,.0245,1.08),(0,0,0)),pose_o(tube_o(X,.0125,1.05),(0,-.0044,0)),pose_o(cabochon(X,.0100,1.,.40,9),(0,-.0034,0)),boule_('perle',(0,-.0080,0),.0032,X.jade,(1,.7,1),2),tube('tige',[(0,.012,.016),(0,.0,.012)],.0030,X.or_,res=2)]; o=_joint('boucle',[maille(q) if q.type!='MESH' else q for q in L_]); pose_o(o,c,s*.60); O.append(lie(o,A['arm'],'head'))
    return O
def cheveux_l(A,X):
    """les cheveux noirs, libres jusqu'aux épaules, passés derrière l'oreille"""
    mat=poil_('jais_l',(.013,.0100,.0090)); a=dict(front=106,fin_=-26,dehors=.012,onde=.010,monte=.0045); return [longs(A,X,mat,n=1200 if FIN else 230,long=.165,**a),longs(A,X,mat,nom='meches',zone=lambda a,e:(np.abs(a)>94)&(np.abs(a)<126)&(e>-28)&(e<14),n=300 if FIN else 70,graine=9,**{**a,'long':.150,'front':101,'onde':.014})]
# ---- le grand jade du torse
def _ligne(U,V_,L,w):
    """la crête d'un trait qui passe par des points"""
    d=np.full(U.shape,9.)
    for (a,b),(x,y) in zip(L[:-1],L[1:]): ux,uy=x-a,y-b; t=np.clip(((U-a)*ux+(V_-b)*uy)/(ux*ux+uy*uy+1e-9),0,1); d=np.minimum(d,np.hypot(U-a-t*ux,(V_-b-t*uy)*1.55))
    return np.exp(-(d/w)**2)
def dieu_jade(X,l=.044,h=.071,e=.0150):
    """la plaque de jade sculptée : le dieu accroupi, sa coiffe, ses bras repliés, ses genoux"""
    n,m=(132,88) if FIN else (44,30); U,V_=np.meshgrid(np.linspace(-1,1,m),np.linspace(-1,1,n)); d=(np.abs(U)**7+np.abs(V_)**9)**(1/8.); x=np.abs(U); H=.30*np.ones(U.shape); f=face_h(U*1.22,(V_-.38)/.42,.6); H=H+np.where((V_>-.04)&(V_<.80),.46*np.clip(f,-.4,1.2),0)
    for L,w,k in(([(.62,.86),(.0,.94)],.085,.50),([(.80,.70),(.86,.20)],.085,.42),([(.34,-.08),(.80,-.10),(.84,-.36),(.40,-.42),(.12,-.26)],.095,.62),([(.10,-.60),(.62,-.52),(.84,-.72),(.62,-.92)],.105,.62),([(.0,-.50),(.0,-.86)],.110,.46),([(.24,-.80),(.44,-.72)],.060,.40),([(.0,-.93),(.46,-.94)],.070,.42)): H=H+k*_ligne(x,V_,L,w)
    H=H*(1-st(d,.86,1.0)*.75); H=np.maximum(H,.62*np.exp(-((d-.90)/.050)**2)); b=bruit2(U*l,V_*h,.013,5,4); g=bruit2(U*l,V_*h,.004,6,3); y=-e*(.30+.70*np.clip(H,0,1.25)/1.25)*(1-st(d,.955,1.0)*.7)-.0006*g; k=np.clip(H/.95,0,1); C=np.array((.130,.330,.180))*((.18+.92*k)*(1+.30*b+.10*g))[...,None]+np.array((.110,.150,.100))*(np.clip(b-.6,0,1)*k)[...,None]*.6
    return dehors(nappe_('jade-dieu',np.stack([U*l*(1-.05*np.abs(V_)**6),y,V_*h],-1),np.clip(C,.004,.7),X.jade_s,jupe=np.stack([0*U,0*U+e*.8,0*U],-1)),np.array([0,.03,0]))
def collier_l(A,X,B):
    """le fil de petites perles qui descend en pointe, les huit barrettes d'or, la grande plaque de jade posée sur les plis"""
    dz=A['dz']; kx=A['kx']; f=poids_buste(A); z=1.398+dz; r=.0060; O=[]; sol=lambda x,y,z1:max([q.z for q in(t.ray_cast(V((x,y,z1)),V((0,0,-1)),.30)[0] for t in B) if q is not None] or [z1-.1]); dv=lambda x,z:min(devant_(B,x+k,z+j) for k in(-.006,0,.006) for j in(-.006,0,.006)); P=[]
    for t_ in np.linspace(0,1,34): a=pi*(1-t_*.60); x,y=.073*kx*math.sin(a),-.004-.070*cos(a); P.append(P3_(x,y,sol(x,y,1.530+dz)+r+.002))
    p=P[-1]
    for t_ in np.linspace(0,1,34)[1:]: x=p[0]+(.030-p[0])*t_**.9; zz=p[2]+(z-.002-p[2])*t_; P.append(P3_(x,min(dv(x,zz)-r-.003,p[1]+(0 if t_>.2 else .0)),zz))
    P=np.array(P)
    for _ in range(4): P[1:-1]=(P[:-2]+2*P[1:-1]+P[2:])/4
    l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; q=lambda d:P3_(*[np.interp(d,l,P[:,j]) for j in(0,1,2)]); fin=l[-1]; L_=[]; or_l=[]
    for s in(1,-1):
        for i,d in enumerate(np.arange(r,fin-.052,2*r+.0004)): L_.append(boule_('perle',tuple(q(d)*[s,1,1]),r*(1. if i%4 else 1.16),X.jade,(1,1,.95),2))
        for i in range(5):
            d=fin-.047+i*.0100; c=q(d); e=nzv(q(d+.004)-q(d-.004)); n=P3_(0,-1,-.2); u=nzv(np.cross(e,n)); u=u*(1 if u[2]>0 else -1); h_=.0165-.0012*abs(i-2); or_l.append(tube('barrette',[tuple((c+P3_(0,-.0035,0)+u*h_*k+P3_(0,.004*k*k,0))*[s,1,1]) for k in(-1,-.6,0,.6,1)],lambda u_:.0050*(.70+.30*math.sin(u_*pi)),X.or_,res=3))
    O+=[coud(_joint('perles',L_),A,f),coud(_joint('barrettes',[maille(o) for o in or_l]),A,f)]
    zc_=z-.070; hy=lambda z_:min(devant_(B,x,z_) for x in(-.036,-.018,0,.018,.036)); y0,y1=min(hy(q_) for q_ in np.linspace(zc_+.02,zc_+.068,5)),min(hy(q_) for q_ in np.linspace(zc_-.068,zc_-.02,5)); pe=float(np.clip((y0-y1)/.10,-.16,.30)); o=dieu_jade(X); o.data.transform(M.Translation((0,min(y0-.050*pe*-1,y1-.050*pe,(y0+y1)/2)-.012,zc_))@M.Rotation(-math.atan(pe),4,'X')); w=f(np.array([0,-.1,zc_])); O.append(coud(o,A,lambda q:w)); O.append(coud(maille(tube('barrette',[(-.024,float(o.data.vertices[0].co.y)-.001,z+.002),(0,float(o.data.vertices[0].co.y)-.003,z+.004),(.024,float(o.data.vertices[0].co.y)-.001,z+.002)],.0050,X.or_,res=3)),A,f)); return O
# ---- la taille
def lame_taillee(l,w,e,mat,z0=0.,graine=5,nom='fer'):
    """la feuille d'obsidienne taillée à petits coups : de larges éclats plats en chevrons, l'arête au milieu, le bord mordu"""
    R=np.random.default_rng(graine); k=max(9,int(l/.0135)); T=np.linspace(0,1,k); W=np.interp(T,[0,.05,.12,.22,.34,.48,.66,.84,.95,1.],[.36,.42,.70,.93,1.,.95,.74,.42,.17,.0]); U=(-1,-.52,0,.52,1); vs=[]; ix={}; dz_=l/k
    for f in(-1,1):
        for i,(t,q) in enumerate(zip(T,W)):
            for j,u in enumerate(U):
                b=abs(u); x=u*w*q*(1+(R.uniform(-.09,.05) if b>.9 else R.uniform(-.20,.20) if b>.2 else 0))+(R.uniform(-.05,.05)*w*q if b<.1 else 0); z=z0+l*t-(b*.75+R.uniform(-.30,.30)*(0<i<k-1))*dz_*(0<i<k-1); y=f*e*max(q,.03)**.7*(1.*R.uniform(.88,1.08) if b<.1 else .62*R.uniform(.72,1.25) if b<.9 else 0)
                if b>.9 and f>0: ix[f,i,j]=ix[-1,i,j]; continue
                ix[f,i,j]=len(vs); vs.append((x,y,z))
    F=[]
    for f in(-1,1):
        for i in range(k-1):
            for j in range(4):
                a,b,c,d=ix[f,i,j],ix[f,i,j+1],ix[f,i+1,j+1],ix[f,i+1,j]; Q=[(a,b,c),(a,c,d)] if j>1 else [(a,b,d),(b,c,d)]; F+=[q[::-f] for q in Q]
    F+=[tuple(ix[-1,0,j] for j in range(5))+tuple(ix[1,0,j] for j in(3,2,1))]; return objet(nom,vs,F,mat,False)
def lame_ceinture(X,l,w,graine):
    """une lame d'obsidienne pendue, la pointe en bas : sa poignée d'os liée de cuir ; l'attache en z=0"""
    o=lame_taillee(l,w,.0120,X.obsid_l,0.,graine); o.data.transform(M.Translation((0,0,-.105))@M.Rotation(pi,4,'Y')); L_=[o,tube('manche-l',[(0,0,.022),(0,0,-.030),(0,0,-.112)],lambda u:.0108+.0024*u,X.lien_l,res=3),tours_(.0118,-.100,.026,X.chanvre,.0032),tours_(.0112,-.050,.016,X.cuirn,.0034),tours_(.0112,.016,.010,X.chanvre,.0032),boule_('pommeau',(0,0,.024),.0120,X.lien_l,(1,.9,.6),2)]; return _joint('lame-l',[maille(q) if q.type!='MESH' else q for q in L_])
def bande_l(A,T,z,larg,mat,ec,ep=.009):
    """une bande de cuir ou d'étoffe autour de la taille : un anneau plein, son épaisseur toujours vers le corps"""
    an=np.linspace(-180,180,181 if FIN else 73)[:-1]; G=[T.p(an,z+k*larg,ec-e) for k,e in((-.5,ep),(-.5,.0025),(-.42,.0006),(0,0),(.42,.0006),(.5,.0025),(.5,ep),(-.5,ep))]; o=grille('ceinture-l',[[tuple(p) for p in l] for l in G[:-1]]+[[tuple(p) for p in G[0]]],mat); return coud(maille(o),A,poids_taille(A,z))
def ceinture_l(A,X,Ta,zc):
    """la bande écrue du haut, le cuir rouge entre deux cordes, les carreaux bleus et verts, le disque de jade, les six lames"""
    from samourais2 import pose_taille; f=poids_taille(A,zc); b_=bas_(A); an=np.linspace(-180,180,121 if FIN else 61)[:-1]; O=[bande_l(A,Ta,zc+.034,.034,X.kilt,.013),bande_l(A,Ta,zc,.044,X.cuirr,.019,.012)]
    for d_,r,m in((.021,.0044,X.lien_l),(-.021,.0044,X.lien_l),(.0,.0036,X.lien_l)): P=Ta.p(an,zc+d_,.0225); O.append(coud(maille(tube('jonc-l',[tuple(p) for p in P],lambda u,r=r:r*(1+.10*math.sin(u*300)),m,ferme=True,res=2)),A,f))
    for i,a in enumerate((30,-30,58,-58,88,-88,120,-120,152,-152)): q=plaque_or(X,.0165,.0200,4,ep=.0055,graine=i); c=cabochon(X,.0088,1.15,.5,i+3); pose_o(c,(0,-.0048,0)); O.append(pose_taille(A,_joint('plaque-l',[q,c]),Ta,a,zc,.0215))
    d=[cabochon(X,.0290,1.,.26,5),pose_o(tube_o(X,.0300),(0,-.002,0)),pose_o(tube_o(X,.0165),(0,-.0078,0)),pose_o(cabochon(X,.0125,1.,.55,7),(0,-.0064,0))]; O.append(pose_taille(A,_joint('plaque-l',[maille(q) if q.type!='MESH' else q for q in d]),Ta,0,zc,.030))
    for i,(a,r,l,ec) in enumerate(((36,7,.190,.036),(-36,-7,.190,.036),(55,15,.176,.042),(-55,-15,.176,.042),(76,25,.182,.036),(-76,-25,.182,.036))):
        o=lame_ceinture(X,l,.0265,11+i); p=np.array(Ta.p(np.array([float(a)]),zc-.004,ec)[0],float); o.data.transform(M.Translation(V(tuple(p)))@M.Rotation(rad(a*.80),4,'Z')@M.Rotation(rad(-r),4,'Y')@M.Rotation(rad(-7),4,'X')); w=b_(np.array([p[0]*.8,p[1],zc-.16])); O.append(coud(o,A,lambda q,w=w:w))
    return O
def pagne_l(A,X,bas):
    """le pagne droit de gros coton : des plis souples qui s'ouvrent vers le bas, l'ourlet effrangé"""
    zc=A['mes']['zc']
    def f(q):
        a=math.atan2(q[0],-(q[1]+.028)); k=min(max((zc-q[2])/.30,0),1); s=k**.55*(1-.55*math.exp(-(a/.42)**2)); r=1.012+.004*k+s*(.030*(abs(math.sin(a*4.5+.7+.5*math.sin(2*a+1)))**.6-.62)+.019*math.sin(a*17+3*math.sin(a*2))+.007*math.sin(a*9+q[2]*38)); return P3_(q[0]*r,(q[1]+.028)*r*(1.0+.02*k)-.028,q[2]+.0035*k*math.sin(a*9+.7))
    K=peau(A,'jupe',lambda C,D:C[:,2]>.36,X.kilt,.008,2 if FIN else 1,.006,[((0,0,bas),(0,0,1)),((0,0,zc+.02),(0,0,-1))],lisse=3,forme=f,groupes=('helper-skirt',)); K['posee']=2; from jungle_guerrier import poids_peau; return [K,franges(A,bord_bas(K,bas+.001,tol=.007)+P3_(0,0,.004),.028,X.frange,poids_peau(A,'helper-skirt',6),r=.0020,var=.30)]
# ---- les bras et les jambes
def carreaux(n,co,L0=.10,L1=.90,bords=OCRE,haut=.0095):
    """des pierres carrées serties côte à côte entre deux lisières d'or"""
    def f(U,V_,th,v):
        l=V_.max(); ra=float(np.abs(U).max()/pi); b=bruit2(U,V_,.012,4,4); g=bruit2(U,V_,.004,5,3); H=.0040+0*U; C=np.tile(CUIR_*.6,U.shape+(1,))
        for v0,v1 in((0.,L0),(L1,1.)): e=np.minimum(V_-v0*l,v1*l-V_); q=e>-.0002; r=_bombe(np.maximum(e,0),.0032); H=np.where(q,.0060+.0050*r,H); C=np.where(q[...,None],bords*((.40+.60*r)*(1+.2*g))[...,None],C)
        x=(th+180)/360*n; k=np.floor(x); fr=np.minimum(x-k,1-(x-k))*2*pi*ra/n-.0009; e=np.minimum(fr,np.minimum(V_-L0*l,L1*l-V_)-.0008); q=e>0; r=_bombe(e,.0050); pal=np.array(co); C=np.where(q[...,None],pal[k.astype(int)%len(co)]*((.36+.64*r)*(1+.30*b+.12*g))[...,None],C); return np.where(q,.0050+haut*r,H),np.clip(C,.004,.9)
    return f
def grecque_n(lignes=.17,fond=BLEU_N,trait=CREME_N):
    """une bande bleue, ses clés écrues en relief, deux lisières d'or"""
    G=np.array([[c=='#' for c in l] for l in CLE])
    def f(U,V_,th,v):
        l=V_.max(); ra=float(np.abs(U).max()/pi); b=bruit2(U,V_,.016,4,4); g=bruit2(U,V_,.0035,5,3); h0,h1=lignes*l,(1-lignes)*l; c=(h1-h0)/8.; n=max(1,round(2*pi*ra/(8*c))); i=np.clip(np.floor((V_-h0)/c-.5),-1,7).astype(int); j=(np.floor((th+180)/360*n*8)%8).astype(int); on=(i>=0)&(i<7)&G[np.clip(i,0,6),j]&(V_>h0)&(V_<h1); H=np.where(on,.0072,.0045)+.0004*g; C=np.where(on[...,None],trait*(1+.22*g+.12*b)[...,None],fond*(1+.25*b+.15*g)[...,None])
        for v0,v1 in((0.,lignes*.8),(1-lignes*.8,1.)): e=np.minimum(V_-v0*l,v1*l-V_); q=e>-.0002; r=_bombe(np.maximum(e,0),.0040); H=np.where(q,.0062+.0052*r,H); C=np.where(q[...,None],OCRE*1.1*((.40+.60*r)*(1+.2*g))[...,None],C)
        return H,np.clip(C,.004,.9)
    return f
def tour_pts(BV,a,d,h0,t,n,ec):
    d=nzv(np.array(d,float)); h0=nzv(np.array(h0,float)-d*(np.array(h0,float)@d)); l_=np.cross(d,h0); c=np.array(a,float)+d*t; O=[]
    for g in np.linspace(0,2*pi,n,endpoint=False): u=h0*cos(g)+l_*math.sin(g); h=[q[0] for q in(b.ray_cast(V(tuple(c)),V(tuple(u)),.4) for b in BV) if q[0] is not None]; O.append(c+u*(max((np.linalg.norm(np.array(q)-c) for q in h),default=.05)+ec))
    return np.array(O)
def membres_l(A,X,BV):
    """au bras droit l'anneau de jades ; aux poignets la grecque et un rang de perles ; sous le genou la bande bleue à la plaque de jade et ses franges rouges"""
    O=[]; N,M_=(170,46) if FIN else (64,18); kz=A['kz']; pal=[JADE_N*1.1,JADE_N*.75,CREME_N*.9,JADE_N*1.3,JADE_N*.9,BLEU_N*1.3,JADE_N]
    a,d,hb,co,L_=axe_bras(A,'r'); w={'upperarm_r':1.}; O.append(tour_de(A,BV,a+d*L_*.60,d+P3_(.10,0,-.06),hb,-.020,.020,N,M_,carreaux(9,pal),X.mosaique,lambda q:w,'brassard-l',ec=.003))
    for c in 'lr':
        a,d,hb,co,L_=axe_bras(A,c,'lowerarm_'); w1={'lowerarm_'+c:1.}; f=lambda q,w1=w1:w1; O.append(tour_de(A,BV,a,d,hb,.66*L_,.90*L_,N,M_+20,grecque_n(.16,BLEU_N*1.15,CREME_N*.9),X.mosaique,f,'canon-l',ec=.003)); O.append(tour_de(A,BV,a,d,hb,.915*L_,.985*L_,N,20 if FIN else 10,carreaux(13,[JADE_N,JADE_N*1.3,JADE_N*.8,OCRE],.0,1.,haut=.0085),X.mosaique,f,'perles-l',ec=.003))
        sg=1 if c=='l' else -1; a,b=(np.array(q,float) for q in A['B']['calf_'+c][:2]); d=nzv(b-a); T=lambda z:float((a[2]-z*kz)/-d[2]); n=nzv(P3_(-sg*.06,-1,0)); w2={'calf_'+c:1.}; f=lambda q,w2=w2:w2; R=np.random.default_rng(5+sg)
        for z_,e_,k in((.316,.0095,0),(.322,.0065,1)): P=tour_pts(BV,a,d,n,T(z_),150 if FIN else 60,e_); O.append(franges(A,P,.094-.006*k,X.rouge_l,f,r=.0040,graine=3+k,var=.12,nom='frange-genou'))
        def sangle(U,V_,th,v): b_=bruit2(U,V_,.02,7,4); e=np.minimum(v,1-v)*V_.max(); r=_bombe(e,.006); return .0050+.0040*r+.0010*b_,BLEU_N*1.1*((.45+.55*r)*(1+.3*b_))[...,None]
        O+=[tour_de(A,BV,a,d,n,T(.432),T(.392),N,14,sangle,X.etoupe,f,'sangle-l',ec=.004),tour_de(A,BV,a,d,n,T(.404),T(.312),N,M_+20,grecque_n(.15),X.mosaique,f,'jambiere-l',ec=.007)]
        def cadre(U,V_,th,v): b_=bruit2(U,V_,.014,8,4); g=bruit2(U,V_,.004,9,3); e=np.minimum(np.minimum(v,1-v)*V_.max(),(1-np.abs(th)/np.abs(th).max())*float(np.abs(U).max())); r=_bombe(e,.0045); cr=np.exp(-((e-.0095)/.0016)**2); return .0125+.0070*r-.0028*cr,CREME_N*1.05*((.35+.65*r)*(1+.2*b_+.14*g)*(1-.55*cr))[...,None]
        O.append(tour_de(A,BV,a,d,n,T(.428),T(.306),40 if FIN else 16,60 if FIN else 20,cadre,X.etoupe,f,'cadre-l',(-39,39),ec=.012)); O+=jades(A,X,BV,a,d,n,f,((0,23,T(.410),T(.326)),),.0265)
    return O
# ---- les armes
def propulseur(X):
    """le propulseur de bois sculpté : son crochet en croissant en haut, un jade serti, les nœuds gravés, la boucle de cuir en bas ; la main en z=0"""
    z0,z1=-.325,.496; n,m=(48,220) if FIN else (20,60); an=np.linspace(0,2*pi,n+1)[:-1]; Z=np.linspace(z0,z1,m); AA,ZZ=np.meshgrid(an,Z); k=np.interp(Z,[-.325,-.30,-.09,-.05,.05,.09,.14,.38,.496],[.80,1.,1.08,.90,.86,1.05,1.0,.90,.70])[:,None]; e=2/3.4; s=lambda q:np.sign(q)*np.abs(q)**e; x=.0205*s(np.cos(AA)); y=.0140*s(np.sin(AA)); U=AA*.017; b=bruit2(U*3,ZZ*.35,.020,3,4); g=bruit2(U,ZZ,.005,4,3); H=.0012*b
    fr=(np.sin(ZZ*2*pi/.024+3*np.sin(AA*2))*.5+.5)**6*((ZZ>.115)&(ZZ<.215)); an_=sum(np.exp(-((ZZ-c)/.0042)**2) for c in(-.285,-.262,-.105,.080,.105,.225,.248,.362,.380)); H=H-.0030*fr+.0036*an_; C=np.array((.165,.066,.023))*((1+.34*b+.16*g)*(1-.62*fr)*(1+.35*an_))[...,None]; q=1+H/.017; P=np.stack([x*k*q,y*k*q,ZZ],-1); o=nappe_('propulseur',P,np.clip(C,.004,.9),X.etoupe,ferme=True); dehors(o,np.array([0,0,.05])); L_=[o,boule_('bout',(0,0,z0),.0165,X.bois_l,(1.15,.78,.7),3)]
    L_.append(tube('crochet',[(-.060,0,.452),(-.054,0,.480),(-.032,0,.503),(.002,0,.513),(.036,0,.503),(.061,0,.474),(.067,0,.436),(.056,0,.400),(.040,0,.376),(.030,0,.364)],lambda u:float(np.interp(u,[0,.08,.25,.50,.70,.86,1],[.0060,.0110,.0165,.0205,.0200,.0125,.0040])),X.bois_l,res=4))
    j=carre_j(X); j.data.transform(M.Translation((0,-.0135,.300))); L_+=[j,tube('serti',[(x_,-.0150,.300+z_) for x_,z_ in((-.0165,-.045),(.0165,-.045),(.0165,.045),(-.0165,.045))],.0032,X.or_,ferme=True,res=2)]
    a=np.linspace(-pi*.5,pi*1.5,40); L_.append(tube('boucle-l',[(.020*cos(t)*(1.+.35*math.sin(t)*-1),.003*math.sin(3*t),-.405+.092*math.sin(t)) for t in a],.0042,X.cuirn,ferme=True,res=2)); L_.append(tours_(.0175,-.306,.022,X.cuirn,.0036))
    L_.append(tube('poignee-l',[(0,0,z) for z in np.linspace(-.056,.056,40)],lambda u:.0158+.0012*math.sin(u*120),X.lien_l,res=3)); return _joint('epee',[maille(q) if q.type!='MESH' else q for q in L_])
def carre_j(X):
    from jungle_colosse import carre_jade; return carre_jade(X,.0145,.0430,.0080)
HAUT_J,BAS_J=.720,.640
def javelot_l(X,graine=1,nom='trait'):
    """un javelot : la feuille d'obsidienne, trois ligatures rouges, la canne à nœuds, les plumes rouges du pied ; la main en z=0"""
    R=np.random.default_rng(graine); h,b=HAUT_J,BAS_J; no=R.uniform(-.03,.03)+np.array([-.44,-.21,.05,.27,.44]); ra=lambda u:.0098+.0012*sum(math.exp(-(((-b+u*(h-.185+b))-c)/.006)**2) for c in no); L_=[lame_taillee(.205,.0265,.0115,X.obsid_l,h-.205,graine+30),tube('canne',[(0,0,z) for z in np.linspace(-b,h-.185,90)],ra,X.bambou,res=3)]
    for z,l in((h-.250,.090),(h-.545,.086),(-b+.150,.080)): L_.append(tours_(.0108,z,l,X.rouge_l,.0040))
    K=[(P3_(.009*cos(t),.009*math.sin(t),-b+.112-.004*(i%2)),P3_(.16*cos(t),.16*math.sin(t),-1),P3_(cos(t),math.sin(t),0),.132*R.uniform(.85,1.08),.0125,-.10) for i,t in enumerate(np.linspace(0,2*pi,8)[:-1])]; L_.append(plumes('plumes-pied',K,X.plr,graine+4,pointue='feuille')); return _joint(nom,[maille(q) if q.type!='MESH' else q for q in L_])
def botte(X):
    """les trois javelots serrés dans la main gauche, les pointes un peu écartées ; rangés comme un bouclier : l'axe en X, la main à 6 cm derrière"""
    L_=[]
    for i,(x,y,a,t,dz_) in enumerate(((-.0105,.004,-2.6,1.2,-.028),(.0015,-.0095,.2,-.8,.012),(.0125,.0055,2.9,1.0,-.022))): o=javelot_l(X,i+1); o.data.transform(M.Translation((x,y,dz_))@M.Rotation(rad(a),4,'Y')@M.Rotation(rad(t),4,'X')@M.Rotation(i*1.3,4,'Z')); L_.append(o)
    o=_joint('bouclier',L_); T=np.array([[0,0,1,0],[-1,0,0,0],[0,-1,0,-.060],[0,0,0,1.]]); o.data.transform(M([tuple(l) for l in T])); return o
def javelots_j(X):
    """le lanceur de javelots"""
    matieres_l(X); X.cuirr=cuir_('cuirr_l',(.150,.036,.019),.55,.5); A,Vi=corps_javelots(X); zc,dz,kz=A['mes']['zc'],A['dz'],A['kz']; muscles_(X.chair,.60)
    P_=normales_(sculpte_torse(A,peau(A,'peau',lambda C,D:C[:,2]>-1,X.chair),.80)); sm=P_.modifiers.new('lisse','CORRECTIVE_SMOOTH'); sm.factor=.5; sm.iterations=6; sm.rest_source='ORCO'; P_.modifiers.move(len(P_.modifiers)-1,1+[m.type for m in P_.modifiers].index('ARMATURE')); O=[P_]; BV=appui([P_]); zt=zc+.010
    J=pagne_l(A,X,.745*kz); O+=J; tr_=peau(A,'tronc',lambda C,D:tors_(D)+D['thigh_l']+D['thigh_r']>.60,X.chair); Ta=Taille(J[:1]+[tr_],zc-.16,zc+.12); jette([tr_]); A['tronc_bas']=Ta; O+=ceinture_l(A,X,Ta,zt)
    P=pan_brode(A,X,appui(J[:1]),.665*kz,X.b_pagnet,.078,ec=.018,zh=zt-.002,evase=.05); P['posee']=2; O+=[P,frange_pan(A,P,.056,X.frange,pas=.0055)]
    bu=peau(A,'buste',lambda C,D:tors_(D)+D['neck_01']+D['upperarm_l']+D['upperarm_r']>.60,X.chair); Bt=appui([bu]); jette([bu]); Mt,_=cape_courte(A,X,Bt); O.append(Mt); G=cape_n(A,X,X.b_cape,haut=1.285,bas=.330,l0=.255,l1=.415,y0=.128,y1=.235,frange=False); n,m=19,21; bro_(G[0],[(j/(m-1),1-i/(n-1)) for i in range(n) for j in range(m)]); O+=G+[frange_n(A,X,G[0],[tuple(v.co) for v in G[0].data.vertices][-m:],X.bleu_j,long=.075,r=.0030)]
    O.append(bande(A,'sangle-t',(-.142*A['kx'],0,1.25+dz),(1,0,-.16),.015,X.lien_l,.005,lambda C,D:tors_(D)>.55,groupes=('body',),epais=.005))
    O+=collier_l(A,X,appui([Mt,P_]))+membres_l(A,X,BV)+lacets_j(A,X,.190); O+=Vi+cheveux_l(A,X)+sourcils_c(A); O+=boucles_l(A,X); O+=couronne_l(A,X); A['bv_habit']=Bt[0]
    A['outils']={'epee':propulseur(X),'bouclier':botte(X),'trait':javelot_l(X,7)}; A['O']=O; return A
