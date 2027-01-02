# jungle_colosse.py : le colosse des Océlans, d'après son image : un corps énorme et sec, une petite tête au chignon cerclé d'or, deux têtes de jaguar en blocs de pierre sur les épaules, manchettes de pierre et de jade, grand masque de jade à la ceinture, cuisses nues et peintes, la masse sculptée.
from jungle import *; from jungle import _joint,_poids,_axe,_sep
import visages,humain; from boreens3 import muscles_,sculpte_torse,normales_; from boreens6 import _gonfle,_tronc; from jungle2 import pochoir_,peinte_; from samourais import pan_s; from visages import place,INFO
from humain import anatomie,grossir; import jungle_taille as JT; from jungle_taille import sculpte_m,teinte_,attribut,appareil,visage_calme,bruit2,OR_,OR_S; import pierre_colosse as PC
CARRURE=[('torso/measure-shoulder-dist-incr',1.05),('torso/torso-vshape-incr',.30),('torso/torso-muscle-dorsi-incr',1.),('torso/torso-muscle-pectoral-incr',1.),('torso/torso-scale-depth-incr',.55),('torso/torso-scale-horiz-incr',.7),('neck/neck-scale-horiz-incr',.2),('stomach/stomach-tone-incr',1.)]
TETE=1.12      # mesuré sur l'image : la tête, oreilles comprises, fait 11 % de la taille en largeur
def deux_(n,k): return [(n.replace('*',s),k) for s in 'lr']
CARRURE+=deux_('arms/*-upperarm-muscle-incr',1.2)+deux_('arms/*-upperarm-shoulder-muscle-incr',1.2)+deux_('arms/*-lowerarm-muscle-incr',1.2)+deux_('arms/*-lowerarm-scale-horiz-incr',.8)
def _st(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def _enfle(A,b,T,K):
    """épaissit un membre autour de son axe, de K[i] à la distance T[i] (0 : l'articulation du haut, 1 : celle du bas), sans marche"""
    P,B=A['P'],A['B']; p,q=np.array(B[b][0]),np.array(B[b][1]); e=q-p; l=np.linalg.norm(e); e/=l; c=b[-1]; fam=[i for i,n in enumerate(A['N']) if n[-2:]=='_'+c and n.startswith(('upperarm','lowerarm','hand','index','middle','ring','pinky','thumb') if 'arm' in b else('thigh','calf','foot','ball'))]
    w=A['W'][:,fam].sum(1); t=(P-p)@e/l; k=np.interp(t,T,K); ra=(P-p)-np.outer((P-p)@e,e); P+=ra*((k-1)*w)[:,None]
def forme():
    """les volumes, mesurés sur l'image (largeurs rapportées à la taille)"""
    A=anatomie(1.24,.90,.45,details=CARRURE,sexe='male'); P,B,N=A['P'],A['B'],A['N']
    w=A['W'][:,[N.index(n) for n in('pelvis','spine_01','spine_02','spine_03','thigh_l','thigh_r')]].sum(1); z0=B['spine_01'][0][2]; f=np.exp(-((P[:,2]-z0-.05)/.150)**2)*w; P[:,0]*=1+.17*f; ym=(P[:,1]*w).sum()/w.sum(); P[:,1]+=(P[:,1]-ym)*.16*f
    _gonfle(A,('neck_01',),1.17,.0,1.0,.5)
    for c in 'lr': _enfle(A,'upperarm_'+c,[-.25,.0,.32,.62,.95,1.2],[1.,1.10,1.30,1.30,1.15,1.]); _enfle(A,'thigh_'+c,[-.1,.05,.4,.85,1.1],[1.,1.05,1.10,1.07,1.])
    for c in 'lr': _enfle(A,'lowerarm_'+c,[-.35,.0,.45,.9,1.15],[1.,1.13,1.24,1.38,1.]); _enfle(A,'calf_'+c,[-.35,.0,.5,.95,1.15],[1.,1.09,1.07,1.18,1.])
    grossir(A,'head',TETE); [grossir(A,'hand_'+c,1.40) for c in 'lr']; [grossir(A,'foot_'+c,1.16) for c in 'lr']; A['P'][:,2]-=A['P'][A['I']['body'],2].min(); return A

def corps_colosse(X):
    A=forme(); A['tete']=TETE; A['toupet']=True; A['eclat']=.04; visages.prend(A,'jun-guerrier'); A['vis']['nue']=True; im=visages._image; visages._image=lambda n,b=False:im(n.replace('jun-guerrier','jun-colosse'),b)
    try: X.chair=visages.peau_ref(X.chair,A,True)
    finally: visages._image=im
    humain.squelette(A); B=A['B']
    A['mes']=dict(ep=B['upperarm_l'][0][2],zc=float(B['spine_01'][0][2])+.030,po=float(B['spine_03'][0][2])); A['dz']=float(B['upperarm_l'][0][2])-1.401; A['kx']=.55+.45*float(B['upperarm_l'][0][0])/.204; A['kz']=float(B['calf_l'][0][2])/JAMBE; return A
# ---- les pièces sculptées : une nappe de points, sa couleur à chaque point
def matieres_colosse(X):
    X.roche=sculpte_m('roche',pierre=.86,grain=.0030); X.jade_s=sculpte_m('jade_s',pierre=.30,grain=.0006,coat=.35); X.etoupe=sculpte_m('etoupe',pierre=.92,grain=.0016); return X
def nappe_(nom,P,C,mat,metal=None,ferme=False,jupe=None,vide=None):
    """P : (rangées, colonnes, 3) ; jupe : ce qu'on ajoute au bord pour le rabattre vers le dedans (une épaisseur)"""
    P=np.asarray(P,float); C=np.asarray(C,float); vi=np.zeros(P.shape[:2],bool) if vide is None else np.asarray(vide,bool)      # vide : les points hors de la pièce
    if jupe is not None:      # le tranchant : le bord repris, à des points à lui, et rabattu
        P=np.concatenate([P[:1]+jupe[:1],P[:1],P,P[-1:],P[-1:]+jupe[-1:]],0); C=np.concatenate([C[:1]*.45,C[:1]*.8,C,C[-1:]*.8,C[-1:]*.45],0); jj=np.concatenate([jupe[:1],jupe[:1],jupe,jupe[-1:],jupe[-1:]],0)
        vi=np.concatenate([vi[:1],vi[:1],vi,vi[-1:],vi[-1:]],0)
        if not ferme: vi=np.concatenate([vi[:,:1],vi[:,:1],vi,vi[:,-1:],vi[:,-1:]],1)
        if not ferme: jj[0]=0; jj[-1]=0; P=np.concatenate([P[:,:1]+jj[:,:1],P[:,:1],P,P[:,-1:],P[:,-1:]+jj[:,-1:]],1); C=np.concatenate([C[:,:1]*.45,C[:,:1]*.8,C,C[:,-1:]*.8,C[:,-1:]*.45],1)
    n,m=P.shape[:2]; F=[(i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j) for i in range(n-1) for j in range(m if ferme else m-1) if not(vi[i,j] and vi[i,(j+1)%m] and vi[i+1,j] and vi[i+1,(j+1)%m])]; o=objet(nom,[tuple(p) for l in P for p in l],F,mat); return teinte_(o,C,np.zeros(n*m) if metal is None else metal)
def dehors(o,c):
    """les faces regardent à l'opposé de c"""
    me=o.data; s=sum(float(np.dot(np.array(f.normal),np.array(f.center)-c))*f.area for f in me.polygons)
    if s<0: me.flip_normals()
    return o
def tour_de(A,BV,a,d,h0,t0,t1,n,m,relief_,mat,poids,nom='tour',th=(-180.,180.),ec=.006,lisse=(2.,3.)):
    """une pièce qui fait le tour d'un membre (ou une part du tour, th en degrés, 0 : la direction h0) entre t0 et t1 mètres de a le long de d ; relief_(arc en mètres, long en mètres, angle, v de 0 à 1) rend (hauteur, couleur)"""
    from scipy.ndimage import gaussian_filter
    d=nzv(np.array(d,float)); h0=np.array(h0,float); h0=nzv(h0-d*(h0@d)); l_=np.cross(d,h0); ferme=th[1]-th[0]>=359.9; an=np.radians(np.linspace(*th,n+1)[:-1] if ferme else np.linspace(*th,n)); T=np.linspace(t0,t1,m); U=np.cos(an)[:,None]*h0+np.sin(an)[:,None]*l_; R=np.zeros((m,n))
    for i,t in enumerate(T):
        c=np.array(a)+d*t
        for j,u in enumerate(U): h=[q[0] for q in(b.ray_cast(V(c),V(u),.4) for b in BV) if q[0] is not None]; R[i,j]=max((np.linalg.norm(np.array(q)-c) for q in h),default=0)
        z=R[i]>0; R[i]=np.interp(np.arange(n),np.flatnonzero(z),R[i][z]) if z.any() else .05
    R=np.maximum(gaussian_filter(R,lisse,mode=('nearest','wrap' if ferme else 'nearest')),R-.002); r0=R.mean(); TH,VV=np.meshgrid(an,(T-t0)/(t1-t0)); H,C=relief_(TH*r0,VV*(t1-t0),np.degrees(TH),VV); r=R+ec+H; P=(np.array(a)+T[:,None]*d)[:,None]+U[None]*r[...,None]; o=nappe_(nom,P,C,mat,ferme=ferme,jupe=-U[None]*np.maximum(ec+H-.001,.004)[...,None]); dehors(o,np.array(a)+d*(t0+t1)/2); return coud(o,A,poids)
def epaules_c(A,X,BV,larg=.322,haut=.284,prof=.060,pente=.16,x0=.140):
    """les deux têtes de jaguar en blocs de pierre, à cheval sur les épaules, la gueule vers le dehors"""
    H,C,_=PC.tete(); from scipy.ndimage import label,binary_erosion,distance_transform_edt; la_,_n=label(H<.06); bo=set(np.r_[la_[0],la_[-1],la_[:,0]])-{0}; fond=binary_erosion(np.isin(la_,list(bo)),iterations=2,border_value=1).astype(float); n,m=(170,330) if FIN else (64,120); O=[]; s=np.linspace(0,1,n)
    for c,sg in(('l',1),('r',-1)):
        dx=nzv(np.array([sg*cos(pente),0,-math.sin(pente)])); hz=np.array([sg*math.sin(pente),0,cos(pente)]); hz=nzv(hz-dx*(hz@dx)); a=np.array(A['B']['upperarm_'+c][0]); base=np.array([sg*x0,a[1],a[2]]); ha=[];av=[];ar=[]
        for e in np.linspace(.10,.92,9):
            for f in(-.05,0,.05): q=[b.ray_cast(V(base+dx*larg*e+np.array([0,f,0])+hz*.6),V(-hz),1.2)[0] for b in BV]; ha+=[(np.array(p)-base)@hz for p in q if p is not None]
        z=max(ha)+.030
        for e in np.linspace(.45,.95,6):
            for k in(.30,.45,.60,.75): p=base+dx*larg*e+hz*(z-haut*k); q0=[b.ray_cast(V(p+np.array([0,-.6,0])),V((0,1,0)),1.2)[0] for b in BV]; q1=[b.ray_cast(V(p+np.array([0,.6,0])),V((0,-1,0)),1.2)[0] for b in BV]; av+=[q.y for q in q0 if q is not None]; ar+=[q.y for q in q1 if q is not None]
        y0,y1=np.percentile(av,6)-.024,np.percentile(ar,94)+.024; dos=(y1-y0)/2; ym=(y0+y1)/2; rond=.60; L_=haut-dos*rond; arc=pi*dos*.8; T_=2*L_+arc; W=np.linspace(0,T_,m); P=np.zeros((m,n,3)); K=np.zeros((m,n,3)); J=np.zeros((m,n,3)); Vi=np.zeros((m,n),bool); Q_=np.zeros((m,n,3)); N_=np.zeros((m,n,3)); ht,kt=appareil(np.tile(s*larg,(m,1)),np.tile(W[:,None],(1,n)),.052,(.050,.095),11,.0050,.022,COL); print('épaule',c,'demi-épaisseur',round(dos,3),'haut',round(z,3))
        for i,u in enumerate(W):
            if u<L_: q=(-dos,-haut+u); no=(-1.,0.); y=u/haut
            elif u>L_+arc: q=(dos,-haut+(T_-u)); no=(1.,0.); y=(T_-u)/haut
            else: g=pi*(u-L_)/arc; q=(-dos*cos(g),-dos*rond+dos*rond*math.sin(g)); no=nzv(np.array([-cos(g)*rond,math.sin(g)])); y=(L_+(haut-L_)*math.sin(g)**.8)/haut
            y=float(np.clip(y,.004,.996)); bd=float(PC.bord(np.clip(np.linspace(y-.17,y+.17,25),.02,.98)).mean()); x=s*bd; xl=np.minimum(x,bd*.955); yy=np.full(n,y); h=PC.lis(H,xl,yy); K[i]=PC.lis(C,xl,yy); Vi[i]=PC.lis(fond,xl,yy)>.5;      # le relief garde sa hauteur jusqu'au bout : le bloc finit par une arête, pas par une pente
            e=np.maximum((h-.42)*prof,-.018); wt=float(_st(abs(no[1]),.70,.92)); e=e*(1-wt)+(ht[i]*.95-.004)*wt; w_=_st(s,.90,.955); e=e*(1-w_)+.020*w_; K[i]=K[i]*(1-wt)+kt[i]*wt; Vi[i]&=wt<.5; f=1-.26*x**3; Q_[i]=np.outer(x*larg,dx)+np.outer(q[0]*f,[0,1.,0])+np.outer(np.full(n,q[1]),hz)+base+hz*z+np.array([0,ym-a[1],0]); N_[i]=np.array([0,no[0],0])+hz*no[1]; P[i]=Q_[i]+N_[i]*e[:,None]; J[i]=np.array([0,-no[0],0])*.045-hz*no[1]*.045
        if Vi.any(): i_=distance_transform_edt(Vi,return_distances=False,return_indices=True); P[Vi]=(Q_-N_*.034)[i_[0][Vi],i_[1][Vi]]; K[Vi]=K[i_[0][Vi],i_[1][Vi]]*.55      # au bord du vide, la pierre a son épaisseur : une paroi droite, pas une facette étirée
        o=nappe_('roche',P,K,X.roche,jupe=J,vide=Vi); dehors(o,base+dx*larg*.5+hz*(z-haut*.5)); w={'clavicle_'+c:.60,'upperarm_'+c:.30,'spine_03':.10}; O.append(coud(o,A,lambda q,w=w:w))
    return O
COL=np.array([(.164,.142,.106),(.142,.124,.094),(.184,.160,.120)]); PAILLE_=np.array((.330,.245,.140)); CUIR_=np.array((.070,.036,.020))
def cordage(U,V_,pas,graine=1,co=PAILLE_,h=.0050,bi=.10):
    """des tours de fibre serrés, un peu de travers : (hauteur, couleur)"""
    w=(V_+bi*pas*np.sin(U*9+graine)+U*.012*(1 if graine%2 else -1))/pas; f=w-np.floor(w); t=np.sqrt(np.clip(1-(2*f-1)**2,0,1)); k=np.floor(w); R=np.random.default_rng(graine).uniform(.80,1.15,200); b=bruit2(U*6,V_,.006,graine,3); return h*(.25+.75*t)+.0010*b,co*(R[(k.astype(int))%200]*(.34+.66*t)*(1+.28*b))[...,None]
def cuir_lace(U,V_,graine=1):
    """du cuir sombre serré de lanières en travers"""
    b=bruit2(U,V_,.03,graine,4); f=np.abs(((V_+.35*U)/.020)%1-.5); g=np.exp(-((f-.5)/.10)**2); return .004+.0012*b-.0030*g,CUIR_*((1+.35*b)*(1-.55*g))[...,None]
def manchettes(A,X,BV):
    """aux avant-bras : le cuir lacé entre deux bourrelets de fibre, et devant la plaque de pierre à trois rangs, le jade serti au milieu"""
    O=[]
    for c in 'lr':
        sg=1 if c=='l' else -1; a,d,hb,co,L_=axe_bras(A,c,'lowerarm_'); n=nzv(co*(1 if co[0]*sg>0 else -1)*.80+hb*.60); w={'lowerarm_'+c:1.}; f=lambda q,w=w:w; t0,t1=.40*L_,1.03*L_; N,M=(150,70) if FIN else (64,30)
        def fourreau(U,V_,th,v): h1,c1=cuir_lace(U,V_,2); h2,c2=cordage(U,V_,.0095,3,h=.0125); m=(v<.13)|(v>.87); return np.where(m,h2,h1),np.where(m[...,None],c2,c1)
        O.append(tour_de(A,BV,a,d,n,t0,t1,N,M,fourreau,X.etoupe,f,'manchette',ec=.005))
        def pierre(U,V_,th,v):
            H=np.zeros(U.shape); C=np.zeros(U.shape+(3,)); R=np.random.default_rng(8+sg); b=bruit2(U,V_,.010,5,4); b2=bruit2(U,V_,.05,6,3)
            for i,(v0,v1,ha,bo) in enumerate(((0.,.27,.021,(-101,-46,8,58,101)),(.27,.76,.014,(-101,-66,-38,-18,18,42,70,101)),(.76,1.,.021,(-101,-60,-6,52,101)))):
                for j,(g0,g1) in enumerate(zip(bo[:-1],bo[1:])):
                    e=np.minimum(np.minimum(th-g0,g1-th)*float(np.abs(U).max()/101),np.minimum(v-v0,v1-v)*(t1-t0)*1.02); q=e>=0; H=np.where(q,.006+ha*R.uniform(.88,1.06)*(1-(1-np.clip(e/.007,0,1))**2.2),H); C=np.where(q[...,None],np.array((.180,.162,.138))*R.uniform(.84,1.16)*(.45+.55*np.clip(e/.006,0,1))[...,None],C)
            return H+.0016*b,np.clip(C*(1+.16*b+.14*b2)[...,None],.01,.9)
        O.append(tour_de(A,BV,a,d,n,t0-.004,t1+.004,N,M+20,pierre,X.roche,f,'roche',(-101.,101.),ec=.010))
        def jade(U,V_,th,v): e=np.minimum(np.minimum(v,1-v)*.075,(np.abs(th).max()-np.abs(th))*float(np.abs(U).max()/np.abs(th).max())); b=bruit2(U,V_,.012,9,4); r=1-(1-np.clip(e/.006,0,1))**2.; return .020+.010*r+.0012*b,np.array((.062,.180,.104))*((.40+.60*r)*(1+.30*b)+.25*(b>.55))[...,None]
        for g,dg in((0,15),(-52,11),(56,11)):
            h0=n*cos(rad(g))+np.cross(d,n)*math.sin(rad(g)); O.append(tour_de(A,BV,a,d,h0,t0+(t1-t0)*.31,t0+(t1-t0)*.72,24 if FIN else 12,26 if FIN else 12,jade,X.jade_s,f,'jade',(-dg,dg),ec=.010))
    return O
def masque_c(X,l=.200,h=.186,e=.052):
    """le grand masque de jade, tourné vers -Y, posé en y=0"""
    H,C,de=PC.masque(); nz_,nx=(150,160) if FIN else (60,64); xs,zs=np.linspace(-1,1,nx),np.linspace(1,-1,nz_); hh,ww=H.shape; from scipy.ndimage import map_coordinates; G,Z=np.meshgrid(xs,zs); c=[(1-Z)/2*(hh-1),(G+1)/2*(ww-1)]; h_=map_coordinates(H,c,order=1); d_=map_coordinates(de,c,order=1); K=np.stack([map_coordinates(C[...,k],c,order=1) for k in range(3)],-1); m=d_<.5
    P=np.stack([G*l/2,-.012-h_*e*(1-.12*G**2)+.030*np.abs(G)**2.5,Z*h/2],-1); id_=-np.ones(m.shape,int); id_[m]=np.arange(m.sum()); vs=P[m]; fs=[(id_[i,j],id_[i,j+1],id_[i+1,j+1],id_[i+1,j]) for i in range(nz_-1) for j in range(nx-1) if m[i,j] and m[i,j+1] and m[i+1,j] and m[i+1,j+1]]; o=objet('masque-jade',[tuple(p) for p in vs],[f[::-1] for f in fs],X.jade_s); teinte_(o,K[m]*1.15,np.zeros(len(vs))); q=o.modifiers.new('e','SOLIDIFY'); q.thickness=.014; q.offset=-1; o=maille(o)
    return o
def medaille(X,r,graine=1):
    """un disque d'or au visage serein, son jonc et ses crans, tourné vers -Y"""
    nr,na=(44,96) if FIN else (20,48); T=np.linspace(0,1,nr); an=np.linspace(0,2*pi,na+1)[:-1]; U,V_=np.outer(T,np.cos(an)),np.outer(T,np.sin(an)); q=T[:,None]*np.ones(na); H=visage_calme(U/.74,V_/.74)*(q<.80)*.9; H=np.where(q>=.80,.30+.16*(np.cos(an*22)>-.2)*((q>.83)&(q<.92)),H); H=np.maximum(H,.62*np.exp(-((q-.79)/.022)**2)); H=np.maximum(H,.62*np.exp(-((q-.95)/.035)**2)); H=H*(1-.5*st(q,.97,1.)); b=bruit2(U*r,V_*r,.012,graine,3); y=-.004-H*r*.24-.0008*b; P=np.stack([U*r*(1+.02*np.sin(an*3+graine)),y,V_*r*(1+.03*np.sin(an*2+graine))],-1); C=OR_S*(1-np.clip(H/.62,0,1)[...,None]**.9)+OR_*np.clip(H/.62,0,1)[...,None]**.9*(1+.12*b)[...,None]
    P=np.concatenate([P,P[-1:]*[1,0,1]+[0,.004,0]],0); C=np.concatenate([C,C[-1:]*.5],0); o=nappe_('medaille',P,np.clip(C,.01,1),X.sculpte,np.ones(P.shape[:2]),ferme=True); return dehors(o,np.array([0,.03,0]))
def ceinture_c(A,X,Ta,zc):
    """la ceinture : deux bourrelets bleus, le cuir entre deux cordes de fibre, les disques d'or, les losanges de jade, le grand masque"""
    O=[]; f=poids_taille(A,zc); an=np.linspace(-180,180,121 if FIN else 61)[:-1]
    O+=obi(A,X,Ta,zc,.150,X.bleu_j,ec=.010,tours=5,ep=.007); O.append(ceinture_j(A,Ta,zc,.094,X.cuirn,.019,ep=.009))
    for k in(1,-1):
        for dz_,r in((.040,.0085),(.052,.0060)): P=Ta.p(an,zc+k*dz_,.024); O.append(coud(maille(tube('corde-c',[tuple(p+np.array([0,0,.0014*math.sin(i*1.3)])) for i,p in enumerate(P)],lambda u,r=r:r*(1+.10*math.sin(u*260)),X.chanvre,ferme=True,res=2)),A,f))
    pose=lambda o,a,ec,dz_=0.:pose_taille(A,o,Ta,a,zc+dz_,ec)
    O.append(pose(masque_c(X),0,.012,-.006)); O+=[pose(medaille(X,.040,i),a,.026) for i,a in enumerate((54,-54,112,-112,168))]
    for a in(36,-36,82,-82,140,-140): b=carre_jade(X,.012,.012,.009); b.data.transform(M.Rotation(rad(45),4,'Y')); O.append(pose(b,a,.026))
    return O
def languettes(A,X,Ta,zc,angles,l=.215,w=.040):
    """les languettes de fibre et d'os, en petits blocs écrus cousus, qui pendent à la ceinture"""
    O=[]; f=bas_(A); pal=np.array([(.36,.27,.155),(.41,.32,.19),(.32,.235,.13),(.45,.36,.225)]); n,m=(16,60) if FIN else (8,24); r=None
    for i,a0 in enumerate(angles):
        z=zc-.055-np.linspace(0,l,m); r=np.maximum.accumulate(np.array([float(Ta.r(a0,max(q,Ta.zs[0]))) for q in z]))+.014+.020*np.linspace(0,1,m); b=rad(a0)-pi/2; x=np.linspace(-1,1,n); U,V_=np.meshgrid(x*w,np.linspace(0,l,m)); h,c=appareil(U,V_,.030,(.026,.052),30+i,.0032,.0085,pal); h=h*(1+0*U); la=np.array([-math.sin(b),cos(b),0]); de=np.array([cos(b),math.sin(b),0]); P=de*(r[:,None]+h-.10*U**2/w)[...,None]+la*(U*(1+.10*np.linspace(0,1,m))[:,None])[...,None]+np.array([0,0,1.])*z[:,None,None]
        o=nappe_('languette',P,c*1.1,X.etoupe,jupe=np.tile(-de*.012,(m,n,1))); dehors(o,np.array([0,0,zc-.15])); O.append(coud(o,A,f))
    return O
def plumes_hanche(A,X,T,a0,z,l,n,graine):
    """un éventail de grandes plumes à la hanche, qui s'écarte de la cuisse : les vertes dessous, plus longues, les rouges dessus"""
    f=bas_(A); O=[]
    for r,(mt,k,e) in enumerate(((X.pl_v,1.,.004),(X.pl_b if abs(a0)>140 else X.pl_r,.74 if abs(a0)>140 else .68,.016))):      # derrière, les plumes du camp
        L_=[]; m=n+1-r
        for i in range(m): b=(i-(m-1)/2)/max(1,(m-1)/2); p=T.p(a0+b*15,z,.018+e)[0]; de=nzv(P3_(p[0]-T.c[0],p[1]-T.c[1],0)); la=P3_(-de[1],de[0],0); nf=nzv(de+P3_(0,-1.5 if abs(a0)<90 else 0,0)); la=nzv(np.cross(P3_(0,0,1),nf)); L_.append((p+nf*.004*(i%2),P3_(0,0,-1)+la*b*.34+de*.40,nf,l*k*(1-.16*abs(b)),.0215*(1 if FIN else 1.25),-.14))
        O.append(plumes('plumes-hanche',L_,mt,graine*2+r,lambda q:f(np.array([q[0],q[1],q[2]])),A,pointue=True))
    return O
def mollets(A,X,BV):
    """au mollet : la clé noire sur la pierre blonde entre deux bourrelets, puis la toile écrue enroulée jusqu'à la cheville"""
    O=[]; N=150 if FIN else 64
    for c in 'lr':
        a,b=(np.array(q,float) for q in A['B']['calf_'+c][:2]); l=np.linalg.norm(b-a); d=(b-a)/l; w={'calf_'+c:1.}; f=lambda q,w=w:w; G=np.array([[ch=='#' for ch in r] for r in('########','.......#','.#####.#','.#...#.#','.#.###.#','.#.....#','.#######')])
        def bande_c(U,V_,th,v):
            h1,c1=cordage(U,V_,.0110,4,h=.0125); k=5; x=(th+180)/360*k*8; y=(v-.17)/.66*9-1; q=(y>=0)&(y<7); K=np.zeros(U.shape,bool); K[q]=G[y[q].astype(int),x[q].astype(int)%8]; K|=((y>-1)&(y<-.45))|((y>7.45)&(y<8)); from scipy.ndimage import gaussian_filter; K_=gaussian_filter(K.astype(float),.7); b=bruit2(U,V_,.012,7,4); m=(v<.13)|(v>.87); h2=.008-.0045*K_+.0012*b; c2=np.array((.330,.265,.180))*(1+.25*b)[...,None]*(1-K_[...,None])+np.array((.022,.019,.017))*K_[...,None]; return np.where(m,h1,h2),np.where(m[...,None],c1,c2)
        def toile(U,V_,th,v):      # une bande étroite enroulée bien à plat : chaque tour recouvre le bas du précédent, un peu de travers, quelques plis serrés en travers
            ru=lambda e,g:bruit2(U,V_,e,g,3); pas=.0265; y=(V_+.0042*np.sin(np.radians(th)*1+.6)+.0030*np.sin(np.radians(th)*2+2.1))/pas+(1 if c=='l' else -1)*th/360; i=np.floor(y); q=y-i; r=np.random.default_rng(3).uniform(-1,1,64)[(i.astype(int))%64]
            pl=np.sin(q*2*np.pi*3.2+1.4*ru(.05,5)+r*3)*(.55+.45*ru(.06,9)); fil=np.sin(U*2*np.pi/.0024)*np.sin(V_*2*np.pi/.0024); h=.0012+.0040*np.clip(1-q,0,1)*_st(q,0,.06)+.00055*pl+.00016*fil; om=1-.60*np.exp(-q/.045)-.22*np.exp(-(1-q)/.05)
            return h,np.array((.420,.335,.225))*((1+.15*r+.07*pl+.05*fil)*np.clip(om,.25,1))[...,None]
        O.append(tour_de(A,BV,a,d,(0,-1,0),.13*l,.40*l,N,60 if FIN else 26,bande_c,X.etoupe,f,'jambiere')); O.append(tour_de(A,BV,a,d,(0,-1,0),.40*l,.86*l,N,70 if FIN else 30,toile,X.etoupe,f,'toile',ec=.0015))
    return O
def masse_c(X,r=.196,z=.80):
    """la masse : un boulet de blocs taillés à visage, son col à deux anses, le manche gainé de cuir et de fibre ; la main à 0"""
    from pierre_colosse import boulet; from scipy.ndimage import map_coordinates; H,C=boulet(); n,m=(220,120) if FIN else (90,48); th=np.linspace(0,2*pi,n+1)[:-1]; t=np.linspace(.003,pi-.003,m); A_,T_=np.meshgrid(th,t); D=np.stack([np.sin(T_)*np.sin(A_),-np.sin(T_)*np.cos(A_),-np.cos(T_)],-1); D0=np.stack([-D[...,1],D[...,0],D[...,2]],-1); av=np.abs(D[...,1])      # le visage devant et derrière, un appareil sur les côtés
    px=282+258*D[...,0]*np.sign(-D[...,1]+1e-9); py=942-255*D[...,2]; c=[np.clip(942-(py-942)*1.-684,0,516) if 0 else py-684,px-22]; h1=map_coordinates(H,c,order=1,mode='nearest'); c1=np.stack([map_coordinates(C[...,k],c,order=1,mode='nearest') for k in range(3)],-1); h2,c2=appareil(A_*r,T_*r,.036,(.040,.085),4,.0045,.020,COL); po=st(np.abs(D[...,2]),.74,.86); h3=map_coordinates(H,[942+255*D[...,1]*np.sign(D[...,2])-684,px*0+282+258*D[...,0]-22],order=1,mode='nearest'); c3=np.stack([map_coordinates(C[...,k],[942+255*D[...,1]*np.sign(D[...,2])-684,260+258*D[...,0]],order=1,mode='nearest') for k in range(3)],-1); h2=h2*(1-po)+(h3*.024-.006)/.85*po; c2=c2*(1-po[...,None])+c3*po[...,None]; w=st(av,.30,.42); h=(h1*.024)*w+(.006+h2*.85)*(1-w); K=c1*w[...,None]+c2*(1-w)[...,None]; R=(r-.018+h)*(1-.02*np.cos(T_*2)); P=D0*R[...,None]+np.array([0,0,z]);      # les visages regardent de côté : à l'épaule, c'est ce côté-là qu'on voit
    o=nappe_('roche',P,K,X.roche,ferme=True); O=[dehors(o,np.array([0,0,z]))]; b=z-r
    na,nt_=(96,60) if FIN else (40,26); an=np.linspace(0,2*pi,na+1)[:-1]; tz=np.linspace(0,1,nt_); rz=np.interp(tz,[0,.05,.26,.52,.80,.92,1.],[.026,.052,.056,.060,.078,.100,.075]); Aa,Zz=np.meshgrid(an,tz*.190); hc,cc=appareil(Aa*.062,Zz,.034,(.030,.060),7,.0040,.018,COL); rr=rz[:,None]-.004+hc*.55*np.clip(np.minimum(tz,1-tz)*12,0,1)[:,None]
    O.append(dehors(nappe_('roche',np.stack([rr*np.sin(Aa),-rr*np.cos(Aa),b-.150+Zz],-1),cc,X.roche,ferme=True),np.array([0,0,b-.05])))
    for s in(1,-1):      # les deux anses, taillées d'un bloc, entaillées de rainures
        ng,nq=(40,20) if FIN else (18,10); G=[]; K_=[]
        for i,q in enumerate(np.linspace(.10,pi-.10,ng)):
            c0=np.array([s*(.056+.046*math.sin(q)),0,b-.050-.056*cos(q)]); e1=np.array([s*math.sin(q),0,-cos(q)]); u=i/(ng-1); r_=.020+.006*math.sin(u*pi); ra=1-.20*math.exp(-(((u*5)%1-.5)/.10)**2)*(.08<u<.92); w=np.linspace(0,2*pi,nq+1)[:-1]; G.append(c0+r_*ra*(np.outer(np.cos(w),e1)+np.outer(np.sin(w),[0,1.15,0]))); K_.append(np.tile(COL[i//4%3]*(.45+.55*(ra-.8)/.2),(nq,1)))
        O.append(dehors(nappe_('roche',np.array(G),np.array(K_),X.roche,ferme=True),np.array([s*.075,0,b-.05])))
    O+=[tube('manche',[(0,0,q) for q in np.linspace(-.36,b-.10,12)],.0235,X.bois_j,res=3),tube('gaine',[(0,0,q) for q in np.linspace(-.24,.34,110)],lambda u:.0252+.0018*math.sin(u*190),X.cuirn,res=2)]+[tours_(.0262,q,h_,mt,.0062) for q,h_,mt in((-.270,.056,X.chanvre),(.350,.060,X.chanvre),(b-.180,.075,X.chanvre),(-.318,.034,X.pl_v))]+[revolution('pommeau',[(.001,-.392),(.026,-.388),(.035,-.372),(.035,-.350),(.024,-.340)],X.jade,18)]
    return _joint('pic',O)
def carre_jade(X,l,h,e):
    """un coussin de jade carré, un peu bombé, ses arêtes rondes ; tourné vers -Y"""
    n=40 if FIN else 18; u=np.linspace(-1,1,n); U,V_=np.meshgrid(u,u); f=lambda q:np.sign(q)*(1-(1-np.abs(q))**1.6); x,z=f(U),f(V_); q=(1-np.abs(x)**5)*(1-np.abs(z)**5); b=bruit2(x*l,z*h,.010,int(l*9e4)%97,4); y=-e*q**.42*(1-.16*(x*x+z*z)/2)-.0007*b*q; C=np.array((.052,.165,.092))*(1+.34*b+.10*bruit2(x*l,z*h,.004,3,3))[...,None]; C=C+np.array((.10,.14,.10))*np.clip(b-1,0,1)[...,None]*.6; o=nappe_('jade',np.stack([x*l,y,z*h],-1),np.clip(C,.004,.6),X.jade_s); return dehors(o,np.array([0,.02,0]))
def collier_c(A,X,B,Bt):
    """de grosses perles de jade, deux carrés de jade, le médaillon d'or"""
    Co=collier_j(A,X,Bt,.112,.116,.092,.0165,.0215,leve=.001,haut=.16); O=list(Co); z=sous_collier(Co,.052); O.append(pendentif(A,X,B,medaille(X,.056),z+.004,.014))
    for s in(1,-1): b=carre_jade(X,.030,.029,.020); b.data.transform(M.Rotation(s*.22,4,'Y')); O.append(pendentif(A,X,B,b,z+.040,.013,s*.082))
    return O
def carrure(A,O,k=.085,kj=.115,pt=.875):
    """la tête large et petite de l'image (le corps est immense) : tout ce qui est au-dessus du cou s'élargit un peu, d'un seul tenant (peau, yeux, cheveux, bijoux d'oreille)"""
    z0,z1=float(A['B']['head'][0][2])-.015,float(A['B']['head'][0][2])+.045
    from poils_neufs import _lieu; q_=_lieu(A); zm=float(q_(0,492,1600)[2]); zb=float(q_(0,556,1600)[2]); ya,yb=float(q_(0,0,1650)[1]),float(q_(0,0,1800)[1]); yc=float(A['B']['head'][0][1])      # la mâchoire : large et lourde à l'angle, le menton un peu descendu
    def f(P):
        P=P.reshape(-1,3); pr=np.abs(P[:,0])<.30; P[:,0]*=1+k*np.clip((P[:,2]-z0)/(z1-z0),0,1)*pr
        g=np.exp(-((P[:,2]-zm)/.034)**2)*np.clip((yb-P[:,1])/(yb-ya),0,1)*pr; P[:,0]*=1+kj*g
        w=1-(1-pt)*np.clip((P[:,2]-z0+.02)/(z1-z0+.02),0,1)*pr; P[:,2]=z0+(P[:,2]-z0)*np.where(P[:,2]>z0,w,1); P[:,0]*=w; P[:,1]=yc+(P[:,1]-yc)*w; return P.ravel()
    for o in O:
        if o.type=='MESH': v=o.data.vertices; q=np.empty(len(v)*3); v.foreach_get('co',q)
        elif o.type=='CURVES': v=o.data.points; q=np.empty(len(v)*3); v.foreach_get('position',q)
        else: continue
        if len(q) and q.reshape(-1,3)[:,2].max()>z0 and not o.name.startswith(('roche','perles')): v.foreach_set('co' if o.type=='MESH' else 'position',f(q).astype('f4')); o.data.update_tag()
def colosse_j(X):
    """le colosse : torse nu et peint de clés noires, épaules de pierre en têtes de jaguar, grand masque de jade à la ceinture, pagne du camp sur les cuisses nues, la masse de pierre"""
    matieres_jungle(X); import jaguar_harnais as JH; X.sculpte=getattr(X,'sculpte',None) or sculpte_m('sculpte'); matieres_colosse(X); X.b_pagnec=tisse_('b_pagnec_j','jun-pagne-c'); X.equipe.append(X.b_pagnec)
    A=corps_colosse(X); zc,dz,kz,ep,kx=A['mes']['zc'],A['dz'],A['kz'],A['mes']['ep'],A['kx']; B_=A['B']; muscles_(X.chair); PEINT=(.024,.018,.016)
    # les peintures : le torse et le visage à plat, les bras et les cuisses enroulés
    k=.000777; zp=ep-.150; cz=lambda py:zp-(py-635)*k; pochoir_(X.chair,[((0,-.16,(cz(440)+cz(920))/2),(0,-1,0),(0,0,1),300*k*.97,240*k,(0,1,0,1))],'jun-peinture-torse',.90,PEINT)
    from poils_neufs import _lieu,_ech; q_v,e_v=_lieu(A),_ech(A); pochoir_(X.chair,[(tuple(q_v(0,373,1620)),(0,-1,0),(0,0,1),245*e_v,265*e_v,(0,1,0,1))],'jun-peinture-visage',.80,PEINT)
    loin=lambda t,z,ax_,op,x:mth(t,'ADD',z,mth(t,'MULTIPLY',mth(t,op,mth(t,'ABSOLUTE',_sep(t).outputs[0]) if ax_==0 else _sep(t).outputs[2],x),99.)); demi=lambda t,q:mth(t,'ADD',q[0],pi)      # le droit est le reflet du gauche
    a,b=(np.array(q,float) for q in B_['upperarm_l'][:2]); la=float(np.linalg.norm(b-a)); peinte_(X.chair,lambda t:(lambda q:(demi(t,q),loin(t,q[1],0,'LESS_THAN',.225*kx)))(_axe(t,a,b-a,P3_(0,-1,0))),1.,-la*1.10,la*1.358,'jun-peinture-bras',.90,PEINT)
    a1,b1=(np.array(q,float) for q in B_['thigh_l'][:2]); lc=float(np.linalg.norm(b1-a1)); peinte_(X.chair,lambda t:(lambda q:(demi(t,q),loin(t,loin(t,q[1],2,'GREATER_THAN',zc-.05),0,'GREATER_THAN',.300)))(_axe(t,a1,b1-a1,P3_(0,-1,0))),1.,-lc*.93,lc*.93,'jun-peinture-cuisse',.90,PEINT)
    O=[normales_(sculpte_torse(A,peau(A,'peau',lambda C,D:C[:,2]>-1,X.chair),1.7))]; sm=O[0].modifiers.new('lisse','CORRECTIVE_SMOOTH'); sm.factor=.5; sm.iterations=6; sm.rest_source='ORCO'; O[0].modifiers.move(len(O[0].modifiers)-1,1+[m.type for m in O[0].modifiers].index('ARMATURE')); BV=appui([O[0]]); A['bv_dos']=BV[0]
    cu=peau(A,'culotte',lambda C,D:(D['pelvis']+D['thigh_l']+D['thigh_r']+D['spine_01']>.5)&(C[:,2]>zc-.24)&(C[:,2]<zc+.06),X.cuirn,.008,1,.004,[((0,0,zc-.165),(0,0,1))],groupes=('body',)); O.append(cu); tr_=peau(A,'tronc',lambda C,D:tors_(D)+D['thigh_l']+D['thigh_r']>.60,X.chair); Ta=Taille([cu,tr_],zc-.16,zc+.14); bu_=peau(A,'buste',lambda C,D:tors_(D)+D['neck_01']>.60,X.chair); Bt=appui([bu_]); A['bv_buste']=Bt[0]; jette([tr_,bu_]); A['tronc_bas']=Ta
    O.append(pan_s(A,X,180,.125,.480,ec=.022,mat=X.b_pagnec,uv=(0,1,0,1),evase=.10)); P=pan_brode(A,X,appui([cu]),.455,X.b_pagnec,.112,ec=.034,zh=zc-.040,evase=.04); O+=[P,frange_pan(A,P,.092,X.frange,pas=.0065)]
    for i,(a,l,n) in enumerate(((66,.36,8),(-66,.36,8),(108,.36,7),(-108,.36,7),(150,.32,5),(-150,.32,5))): O.extend(plumes_hanche(A,X,Ta,a,zc-.045,l,n,i))
    O+=languettes(A,X,Ta,zc,(43,-43))+ceinture_c(A,X,Ta,zc+.010)+collier_c(A,X,BV,Bt)+epaules_c(A,X,BV)+manchettes(A,X,BV)+mollets(A,X,BV)+sandales(A,X,False,X.cuirn)
    from poils_jungle import sourcils_c; O+=visage(A,X)+cheveux_s(A,X)+sourcils_c(A)+bijoux(A,X); carrure(A,O); A['outils']={'pic':masse_c(X)}; A['O']=O; return A
