# jungle_guerrier.py : l'habit du guerrier-jaguar des Océlans, mesuré sur son image : tunique, volants d'épaule, jupe et jambières en peau de jaguar à bords frangés de lanières, le grand collier de jade à soleil d'or,
# la ceinture au masque de jade, le pagne du camp bordé de clés d'or, bracelets, genouillères et chevillières de cuir et de jade ; en main, la massue plate à lames d'obsidienne. La tête : jungle_jaguar.py.
from jungle import *; from jungle import _tour,_axe,_joint,_sep
from jungle_jaguar import corps_jaguar,tete_j
from jungle_colosse import matieres_colosse,tour_de,nappe_,dehors,medaille,carre_jade,masque_c,plumes_hanche
from jungle_taille import sculpte_m,teinte_,bruit2,JADE,OR_,OR_S
from samourais import pan_s
import couture,visages
st=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
CREME_P=np.array((.430,.262,.118)); CUIR_J=np.array((.040,.0175,.0090)); OS_J=np.array((.385,.262,.125)); PEAU_L,PEAU_H=1.78,1.022      # la peau peinte de l'image du jaguar, ramenée à l'échelle d'un habit : ses grandes rosettes font 6 à 7 cm
# ---- la peau de jaguar
def peau_j(nom,lieu,ton=(1.36,1.20,.98)):
    """le pelage taillé en habit : les vraies rosettes de l'image, le poil court couché vers le bas ; lieu(t) : la place sur la peau, en mètres"""
    m,t,p=nt(nom); a,z=lieu(t); v=uv_(t,mth(t,'DIVIDE',a,PEAU_L),mth(t,'DIVIDE',z,PEAU_H)); i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(f'{visages.D}jaguar-rosaces.webp',check_existing=True); i.extension='MIRROR'; i.interpolation='Cubic'
    d=t.nodes.new('ShaderNodeVectorMath'); d.operation='ADD'; L(t,v,d.inputs[0]); no=uv_(t,mth(t,'MULTIPLY',mth(t,'SUBTRACT',bruitr(t,260,2,(1,1,.2)),.5),.006),mth(t,'MULTIPLY',mth(t,'SUBTRACT',bruitr(t,190,2,(1,1,.2)),.5),.016)); L(t,no,d.inputs[1]); L(t,d.outputs[0],i.inputs[0]); k=mixc(t,1.,i.outputs[0],tuple(min(1.,x/1.5) for x in ton),'MULTIPLY'); k=mixc(t,1.,k,(1.5,1.5,1.5),'MULTIPLY')
    poil=bruitr(t,210,3,(1,1,.13),.7); k=mixc(t,plage(t,poil,.36,.60,.50,0),k,mixc(t,1.,k,(.42,.34,.28),'MULTIPLY')); k=mixc(t,plage(t,poil,.60,.76,0,.40),k,mixc(t,1.,k,(1.7,1.62,1.5),'MULTIPLY')); k=mixc(t,plage(t,bruitr(t,9,4,rug=.65),.50,.76,0,.36),k,mixc(t,1.,k,(.55,.48,.42),'MULTIPLY')); L(t,creuse(t,k,.04,.6,(.045,.024,.012)),p.inputs['Base Color'])
    p.inputs['Roughness'].default_value=.74; p.inputs['Specular IOR Level'].default_value=.22; p.inputs['Sheen Weight'].default_value=.16; p.inputs['Sheen Roughness'].default_value=.45; relief(t,p,(poil,.75,.0028),(bruitr(t,26,3,(1,1,.4)),.45,.0050)); return m
def _absx(t): return mth(t,'ABSOLUTE',_sep(t).outputs[0])
def lieu_haut(A):
    """le buste tourne autour du corps, la manche autour du bras ; la couture passe à l'emmanchure"""
    def f(t):
        a,z=_tour(t); b,l=_axe(t,*manche_(A)); g=mth(t,'GREATER_THAN',_absx(t),.182*A['kx']); mi=lambda u,v:mth(t,'ADD',mth(t,'MULTIPLY',u,mth(t,'SUBTRACT',1.,g)),mth(t,'MULTIPLY',v,g)); return mi(mth(t,'MULTIPLY',a,.150),mth(t,'ADD',mth(t,'MULTIPLY',b,.066),.37)),mi(z,mth(t,'SUBTRACT',.9,l))
    return f
def lieu_epaule(t): s=_sep(t); return mth(t,'ADD',s.outputs[0],.2),mth(t,'SUBTRACT',s.outputs[2],mth(t,'ABSOLUTE',s.outputs[1]))
# ---- les lanières au bord des pièces
def lisieres(o,garde=None,pas=.0076):
    """les bords d'une pièce, morceau par morceau : des points à pas égal, leur dehors ; garde(points) : ceux qu'on veut"""
    P=np.array([v.co for v in o.data.vertices]); N=np.array([v.normal for v in o.data.vertices]); R=[]
    for c in couture.contours(o):
        c=np.array(c); g=np.ones(len(c),bool) if garde is None else np.asarray(garde(P[c]),bool)
        if g.sum()<5: continue
        if g.all(): S=[(np.r_[c,c[:1]],True)]
        else:
            k=int(np.flatnonzero(~g)[0]); c,g=np.roll(c,-k),np.roll(g,-k); S=[]; i=0
            while i<len(c):
                if g[i]:
                    j=i
                    while j<len(c) and g[j]: j+=1
                    if j-i>4: S.append((c[i:j],False))
                    i=j
                else: i+=1
        for q,tour in S:
            G,H=P[q].copy(),N[q].copy()
            for _ in range(4):
                for K in(G,H): K[1:-1]=(K[:-2]+2*K[1:-1]+K[2:])/4
            s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(G,axis=0),axis=1))]; n=max(4,int(s[-1]/pas)); u=np.linspace(0,s[-1],n+1)[:n if tour else None]; f=lambda K:np.stack([np.interp(u,s,K[:,j]) for j in(0,1,2)],1); h=f(H); R.append((f(G),h/np.maximum(np.linalg.norm(h,axis=1,keepdims=True),1e-9)))
    return R
def lanieres(A,X,L_,l,poids,sens=None,larg=.0086,ep=.0010,graine=2,c=CREME_P,var=.20,nom='frange'):
    """des languettes de peau écrue, coupées à la main, qui pendent d'une lisière ; sens(point, dehors) : vers où"""
    R=np.random.default_rng(graine); vs=[];fs=[];co=[]; T=(0.,.07,.35,.68,.93,1.)
    for P,N in L_:
        for i,(p,n) in enumerate(zip(P,N)):
            a,b=P[max(0,i-1)],P[min(len(P)-1,i+1)]; d=nzv(np.array(sens(p,n) if sens else P3_(n[0]*.10,n[1]*.10,-1.),float)); w=nzv(b-a); w=nzv(w-d*(w@d)); f=np.cross(w,d); f=f if f@n>0 else -f; k=l*R.uniform(1-var,1+var*.45); de=R.normal(0,.075),R.normal(0,.05); e=larg*R.uniform(.44,.56); b0=len(vs); q=c*R.uniform(.70,1.18)*np.array((1.,R.uniform(.96,1.03),R.uniform(.88,1.06)))
            for t in T:
                m=p+n*.0012+d*(k*t-.004)+w*(de[0]*k*t*t)+f*(de[1]*k*t*t+.0018*(i%2)); g=e*(1-.10*t)*(1. if t<.99 else .86); vs+=[tuple(m-w*g-f*ep),tuple(m+w*g-f*ep),tuple(m+w*g*.86+f*ep),tuple(m+f*ep*1.25),tuple(m-w*g*.86+f*ep)]; co+=[q*(.42+.62*st(t,0,.22)-.12*st(t,.85,1.))*u for u in(.5,.5,.8,1.08,.8)]
            n_=len(T); fs+=[(b0+5*r+j,b0+5*r+(j+1)%5,b0+5*r+5+(j+1)%5,b0+5*r+5+j) for r in range(n_-1) for j in range(5)]+[tuple(b0+5*(n_-1)+j for j in range(5)),tuple(b0+j for j in range(4,-1,-1))]
    o=objet(nom,vs,fs,X.etoupe,False); me=o.data; bm=__import__('bmesh').new(); bm.from_mesh(me); __import__('bmesh').ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); teinte_(o,np.clip(np.array(co),.004,.9),np.zeros(len(vs))); return coud(o,A,poids)
# ---- l'habit
def tunique_j(A,X):
    """la tunique ajustée et ses manches, le volant de peau sur chaque épaule, leurs franges ; un ourlet bleu dépasse de la manche"""
    from samourais2 import haut_s
    dz,kx=A['dz'],A['kx']; H=haut_s(A,X,X.pelage_h,-.18,d=.009,amp=.004,ouvre=False,col=(1.452,.10)); O=list(H); pe=poids_peau(A); fin=[]
    for c,s in(('l',1),('r',-1)):
        a,e,h,k,l=axe_bras(A,c); O.append(lanieres(A,X,lisieres(H[0],lambda P,s=s,a=a,e=e,l=l:(P[:,0]*s>.17)&((P-a)@e>l*.70)),.034,pe,lambda p,n,e=e:e*1.+n*.16,graine=3+s)); O.append(bande(A,'ourlet-b',a+e*l*.835,e,.030,X.bleu_j,.0075,(lambda c:lambda C,D:D['upperarm_'+c]+D['lowerarm_'+c]>.6)(c),epais=.004,lisse=3))
    for c,s in(('l',1),('r',-1)):
        a,e,h,k,l=axe_bras(A,c); P_=[((s*.075*kx,0,1.35+dz),(s,0,-.05)),(tuple(a+e*l*.47),tuple(-e)),((0,0,1.225+dz),(0,0,1)),(tuple(a+h*-.030),tuple(nzv(h+P3_(0,0,.15))))]
        v=peau(A,'volant',(lambda c:lambda C,D:(tors_(D)+D['upperarm_'+c]+D['clavicle_'+c]>.4)&(C[:,2]>1.12+dz))(c),X.pelage_e,lambda Q,a=a,e=e,l=l:.019+.044*st((Q-a)@e/l,-.05,.50)+.012*st(-Q[:,2],-1.32-dz,-1.20-dz),1,.004,P_,lisse=5,groupes=('helper-tights',)); O.append(v); fin.append(v)
        L_=lisieres(v,lambda P,s=s:np.abs(P[:,0])>.090*kx); O.append(lanieres(A,X,L_,.046,pe,lambda p,n,a=a,e=e,l=l:e*float(st((p-a)@e/l,.05,.40))+n*.22+P3_(0,0,-.75),graine=7+s))
        R=np.random.default_rng(12+s); K=[]
        for P,N in L_:
            for i in range(3,len(P)-3,9): p,n=P[i],nzv(N[i]); d=nzv(e*float(st((p-a)@e/l,.05,.40))+P3_(0,0,-.75)+n*.30); K+=[(p-d*.022+n*.004,d+np.cross(d,n)*q,n,.056*R.uniform(.8,1.15),.0075,-.12) for q in(-.22,.05,.28)]
        O.append(plumes('touffes-rouges',K,X.pl_f,20+s,pe,A,pointue=True))
    return H,fin,O
def poids_peau(A,groupe='helper-tights',n=4):
    from mages2 import _plus_proches
    f=_plus_proches(A,groupe,n); return lambda q:f(np.array(q))
def jupe_p(A,X):
    """la jupe de peau : plus courte devant, elle descend sur les côtés ; ses lanières"""
    zc=A['mes']['zc']; h0=.700; J=peau(A,'jupe',lambda C,D:C[:,2]>.36,X.pelage_j,.012,1,.006,[((0,0,h0),(0,0,1)),((0,0,zc+.02),(0,0,-1))],lisse=3,forme=jupe_(zc,.022,.11,9),groupes=('helper-skirt',)); me=J.data; Q=np.array([v.co for v in me.vertices]); w=st(-Q[:,2],-(zc-.05),-h0); Q[:,2]-=.56*np.abs(Q[:,0])*w; me.vertices.foreach_set('co',Q.astype('f4').ravel()); me.update()
    if 'repos' in me.attributes: me.attributes['repos'].data.foreach_set('vector',Q.astype('f4').ravel())
    return [J,lanieres(A,X,lisieres(J,lambda P:P[:,2]<zc-.10,.0092),.052,bas_(A),graine=5,larg=.0088)]
def jambes_p(A,X):
    """les jambières de peau, ajustées, jusqu'au genou ; leurs lanières"""
    kz=A['kz']; bas=.408*kz; O=[]; j=lambda D:D['thigh_l']+D['thigh_r']+D['calf_l']+D['calf_r']+D['pelvis']
    B=peau(A,'braies',lambda C,D:(j(D)>.5)&(C[:,2]<1.0*kz)&(C[:,2]>.30*kz),X.pelage_b,lambda Q:.010+.012*st(-Q[:,2],-.56*kz,-.42*kz),1,.004,[((0,0,bas),(0,0,1))],lisse=2,groupes=('helper-tights',)); L_=lisieres(B,lambda P:P[:,2]<bas+.02); return [B,lanieres(A,X,L_,.044,lambda q:{('calf_l' if q[0]>0 else 'calf_r'):1.},lambda p,n:n*.34+P3_(0,0,-1),graine=6)]
# ---- le grand collier
def collier_m(A,X,BV):
    """le collier de jade : un rang de perles longues, un rang de carreaux d'os et de jade, un rang de grandes plaques gravées, les fils d'or, le bord du camp ; il épouse la poitrine et les épaules"""
    from scipy.ndimage import map_coordinates
    dz,kx=A['dz'],A['kx']; na,nt_=(217,31) if FIN else (109,17); an=np.linspace(-pi,pi,na); tv=np.linspace(0,1,nt_); P=np.zeros((nt_,na,3)); N=np.zeros_like(P); Ta=np.zeros_like(P); LA=np.zeros(na)
    for i,a in enumerate(an):
        c,s=cos(a),math.sin(a); av,ar=max(c,0.),max(-c,0.); q=.40+.57*abs(c)**1.3; u=np.array([s,-c,0.]); T=nzv(u*math.sqrt(1-q*q)+np.array([0,0,-q])); n=nzv(u*q+np.array([0,0,math.sqrt(1-q*q)])); p0=np.array([.083*kx*s,-.004-(.101*av-.074*ar),1.480+dz-.040*av**1.5+.010*ar]); W=LA[i]=.120+.022*av+.026*ar+.036*math.sin(2*a)**2*(c>0)+.016*math.sin(2*a)**2*(c<=0)
        for j,t in enumerate(tv):
            o=p0+T*t*W; h=[r for r in(b.ray_cast(V(tuple(o+n*.22)),V(tuple(-n)),.34) for b in BV) if r[0] is not None]; r=min(h,key=lambda r:r[3]) if h else None; P[j,i]=np.array(r[0]) if r else o; N[j,i]=n; Ta[j,i]=T
    for _ in range(16):
        for K in(P,): K[:,1:-1]=(K[:,:-2]+2*K[:,1:-1]+K[:,2:])/4; m=(K[:,0]+K[:,-1]+K[:,1]+K[:,-2])/4; K[:,0]=K[:,-1]=m; K[1:-1]=(K[:-2]+2*K[1:-1]+K[2:])/4
    du=np.roll(P[:,:-1],-1,1)-np.roll(P[:,:-1],1,1); dv=np.gradient(P[:,:-1],axis=0); G=np.cross(dv,du); G/=np.maximum(np.linalg.norm(G,axis=2,keepdims=True),1e-9); G=np.where((G*N[:,:-1]).sum(2,keepdims=True)<0,-G,G); N=np.concatenate([G,G[:,:1]],1)
    for _ in range(5): N[:,1:-1]=(N[:,:-2]+2*N[:,1:-1]+N[:,2:])/4; m=(N[:,0]+N[:,-1])/2; N[:,0]=N[:,-1]=m; N[1:-1]=(N[:-2]+2*N[1:-1]+N[2:])/4
    N/=np.linalg.norm(N,axis=2,keepdims=True); P=P+N*.0095
    ma,mv=(1080,150) if FIN else (300,44); ia,iv=np.meshgrid(np.linspace(0,na-1,ma),np.linspace(0,nt_-1,mv)); f=lambda K:np.stack([map_coordinates(K[...,k],[iv,ia],order=1) for k in range(3)],-1); Q,M_=f(P),f(N); M_/=np.linalg.norm(M_,axis=2,keepdims=True); aa=np.interp(ia,range(na),an); W=np.interp(aa,an,LA); Vv=iv/(nt_-1)*W; Lb=W-Vv
    H=np.zeros(Vv.shape)+.0006; C=np.tile(np.array((.020,.013,.009)),Vv.shape+(1,)); Me=np.zeros(Vv.shape); R=np.random.default_rng(8); gr=bruit2(aa*.16,Vv,.010,5,4); gg=bruit2(aa*.16,Vv,.0035,9,3); U_=aa/(2*pi)+.5
    def rang(v0,v1,n,h,teintes,joint=.0011,ronde=False,grave=False,dec=0.):
        """des pièces côte à côte, de v0 à v1 (mètres depuis le col ; négatif : depuis le bord)"""
        nonlocal H,C,Me
        a0=v0 if np.ndim(v0) or v0>=0 else W+v0; b0=v1 if np.ndim(v1) or v1>0 else W+v1; x=U_*n+dec; i=np.floor(x).astype(int)%n; fr=x-np.floor(x); la=2*pi/n*(.100+Vv*.62); e=np.minimum(np.minimum(fr,1-fr)*la,np.minimum(Vv-a0,b0-Vv)); q=e>joint*.5; r=1-(1-np.clip((e-joint*.5)/(la*.5 if ronde else .0032),0,1))**2; ha=R.uniform(.82,1.08,n)[i]; z=h*ha*np.sqrt(np.clip(r,0,1)); z=z+(R.uniform(-.05,.05,n)[i]*(fr-.5)*la)*(e>.002)*(not ronde)
        if grave: d=e-.0062; z=z-h*.34*np.exp(-(d/.0011)**2); m=(b0-a0)/2; y=(Vv-a0-m)/m; g=np.abs(np.abs(y)-.34-.10*(i%2))*m; z=z-h*.26*np.exp(-(g/.0010)**2)*(e>.0075)*(np.abs(fr-.5)<.30)
        co=np.asarray(teintes)[R.integers(0,len(teintes),n)[i]]*R.uniform(.80,1.22,n)[i][...,None]; co=co*(1+.24*gr+.14*gg)[...,None]*(.30+.70*st(e,joint*.4,.0042))[...,None]; H=np.where(q,z+.0012,H); C=np.where(q[...,None],co,C); Me=np.where(q,0.,Me)
    def fil(v,l,h):
        nonlocal H,C,Me
        d=np.abs((Vv if v>=0 else -Lb)-v)/l; q=d<1; tors=.5+.5*np.sin(aa*150+(Vv-v)*900); z=h*np.sqrt(np.clip(1-d*d,0,1))*(.78+.22*tors); H=np.where(q,z+.001,H); C=np.where(q[...,None],OR_S*(1-z/h)[...,None]+OR_*(z/h)[...,None]*(1+.2*gg)[...,None],C); Me=np.where(q,1.,Me)
    J2=JADE*np.array((.62,.78,.76)); rang(0.,.0315,74,.0072,JADE*np.array((.55,.74,.76)),ronde=True); fil(.0338,.0017,.0036); rang(.0362,.0525,56,.0052,np.concatenate([[OS_J,OS_J*.86],J2[2:4]])); fil(.0548,.0017,.0036); rang(.0572,-.0265,34,.0072,J2,grave=True); fil(-.0240,.0019,.0042)
    q=Lb<.0215; b=1-np.clip(np.abs(Lb-.0108)/.0108,0,1)**4; tr=np.sin(aa*430)*np.sin(Vv*2*pi/.0021); H=np.where(q,.0010+.0062*b**.5+.00025*tr,H); C=np.where(q[...,None],np.array(BLEU_S)*np.array((.42,.46,.62))*(1.05+.30*gr+.10*tr)[...,None]*(.35+.65*b)[...,None],C); Me=np.where(q,0.,Me); fil(-.0024,.0016,.0040)
    G=Q+M_*H[...,None]; vs=np.concatenate([(Q-M_*.007)[:1],G,(Q-M_*.007)[-1:]]); K=np.concatenate([C[:1]*.4,C,C[-1:]*.4]); Mm=np.concatenate([Me[:1],Me,Me[-1:]]); o=nappe_('collier-m',vs[:,:-1],np.clip(K[:,:-1],.003,1.),X.mosaique,Mm[:,:-1],ferme=True); dehors(o,np.array([0,.01,1.15+dz]))
    po=poids_buste(A); pe=poids_peau(A)
    def poids(q):
        k=.55*float(st(abs(q[0]),.10*kx,.22*kx)); a,b=po(q),pe(q); return {n:a.get(n,0)*(1-k)+b.get(n,0)*k for n in set(a)|set(b)}
    O=[coud(o,A,poids)]; E=P[-1,:-1]; F=N[-1,:-1]; D=Ta[-1,:-1]; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[E,E[:1]],axis=0),axis=1))]; n=int(s[-1]/.0098); u=np.linspace(0,s[-1],n+1)[:-1]; g=lambda K:np.stack([np.interp(u,s,np.r_[K[:,j],K[:1,j]]) for j in(0,1,2)],1); E,F,D=g(E),g(F),g(D); dir_={tuple(np.round(p,5)):d for p,d in zip(E,D)}
    O.append(lanieres(A,X,[(E+F*.002,F)],.054,poids,lambda p,n:dir_[tuple(np.round(p-n*.002,5))]+n*.10+P3_(0,0,-.22),larg=.0094,graine=9))
    return O,appui([o])
# ---- la taille, le pagne, les hanches
def ceinture_g(A,X,Ta,zc):
    """l'écharpe du camp, le large cuir entre deux cordes, les petits soleils d'or, le masque de jade qui montre les dents"""
    from samourais2 import pose_taille; f=poids_taille(A,zc); an=np.linspace(-180,180,121 if FIN else 61)[:-1]; O=obi(A,X,Ta,zc+.004,.118,X.bleu_j,ec=.010,tours=4,ep=.007)+[ceinture_j(A,Ta,zc-.012,.074,X.cuir_b,.020,ep=.010)]
    for d_,r,m in((.030,.0062,X.chanvre),(-.054,.0062,X.chanvre),(.040,.0032,X.or_)): P=Ta.p(an,zc+d_,.022); O.append(coud(maille(tube('corde-g',[tuple(p) for p in P],lambda u,r=r:r*(1+.10*math.sin(u*300)),m,ferme=True,res=2)),A,f))
    pose=lambda o,a,ec,d_=0.:pose_taille(A,o,Ta,a,zc-.012+d_,ec); O.append(pose(masque_c(X,.160,.152,.048),0,.020,-.012)); O+=[pose(medaille(X,.024,i),a,.034) for i,a in enumerate((46,-46,88,-88,130,-130,176))]
    for a in(67,-67,109,-109,152,-152): b=carre_jade(X,.0095,.0095,.007); b.data.transform(M.Rotation(rad(45),4,'Y')); O.append(pose(b,a,.033))
    return O
def pagne_g(A,X,J,zc):
    """le long pagne du camp devant et derrière, ses plumes rouges en frange ; deux pans de peau frangés l'encadrent"""
    B=appui(J[:1]); f=bas_(A); O=[]; P=pan_brode(A,X,B,.540,X.b_pagneg,.078,ec=.013,zh=zc-.030,evase=.03,n=13,m=30); O.append(P)
    for s in(1,-1): q=pan_brode(A,X,B,zc-.112,X.pelage_t,.031,x0=s*.112,ec=.012,zh=zc-.030,evase=.10,n=7,m=10,nom='basquine'); q['posee']=1; O+=[q,lanieres(A,X,lisieres(q,lambda K:K[:,2]<zc-.106),.030,f,graine=14+s)]
    Q=np.array([v.co for v in P.data.vertices])[-13:]; R=np.random.default_rng(6); K=[]
    for i,u in enumerate(np.linspace(0,1,19)): p=np.array([np.interp(u,np.linspace(0,1,13),Q[:,j]) for j in(0,1,2)]); K.append((p+P3_(0,.002-.004*(i%2),.010),P3_(R.normal(0,.05),-.03,-1),P3_(0,-1,0),.092*R.uniform(.80,1.12),.0085,-.10))
    O.append(plumes('frange-rouge',K,X.pl_f,4,lambda q:f(np.array([q[0]*.30,q[1],q[2]])),A,pointue=True)); O.append(pan_s(A,X,180,.110,.560,ec=.016,mat=X.b_pagneg,uv=(0,1,0,1),evase=.06)); return O
def touffe_g(A,X,T,a0,z,l,graine):
    """à la hanche, un bouquet de longues plumes étroites qui s'écartent de la cuisse : les vertes dessous, les rouges dessus, chacune se lit"""
    f=bas_(A); O=[]; R=np.random.default_rng(60+graine)
    for mt,n,k,e in((X.pl_v,7,1.,.002),(X.pl_f,8,.86,.012),(X.pl_f,6,.62,.021)):
        L_=[]
        for i in range(n): b=(i-(n-1)/2)/((n-1)/2); p=T.p(a0+b*13,z,.018+e)[0]; de=nzv(P3_(p[0]-T.c[0],p[1]-T.c[1],0)); nf=nzv(de+P3_(0,-1.2 if abs(a0)<90 else 0,0)); la=nzv(np.cross(P3_(0,0,1),nf)); L_.append((p+nf*.0035*(i%2),P3_(0,0,-1)+la*(b*.42+R.normal(0,.05))+de*(.34+R.uniform(0,.12)),nf,l*k*(1-.14*abs(b))*R.uniform(.86,1.08),.0132*(1 if FIN else 1.25),-.16))
        O.append(plumes('plumes-hanche',L_,mt,graine*3+n,lambda q:f(np.array([q[0],q[1],q[2]])),A,pointue=True))
    return O
# ---- cuir et jade aux bras et aux jambes
def _plaque(th,tm,V_,v0,v1,ra):
    """la distance au bord d'une plaque carrée : (angle en degrés, demi-angle, place en long, de v0 à v1, rayon)"""
    return np.minimum((tm-np.abs(th))*rad(1.)*ra,np.minimum(V_-v0,v1-V_))
def _bombe(e,l): return 1-(1-np.clip(e/l,0,1))**2.2
def bracelets_g(A,X,BV):
    """le brassard de cuir : trois sangles, des carreaux d'os cousus, la plaque de jade ; le poignet serré d'os et de cuir"""
    O=[]
    for c in 'lr':
        sg=1 if c=='l' else -1; a,d,hb,co,L_=axe_bras(A,c,'lowerarm_'); n=nzv(co*(1 if co[0]*sg>0 else -1)*.85+hb*.55); w={'lowerarm_'+c:1.}; f=lambda q,w=w:w; t0,t1=.10*L_,1.00*L_; l=t1-t0
        def cuir(U,V_,th,v):
            b=bruit2(U,V_,.028,3,4); g=bruit2(U,V_,.006,4,3); H=.0040+.0011*b+.0004*g; C=CUIR_J*(1+.35*b+.15*g)[...,None]; ra=float(np.abs(U).max()/pi)
            for k,(t_,t2,v0,v1) in enumerate(((58,20,.34,.60),(-62,20,.34,.60),(112,22,.30,.62),(-116,22,.30,.62),(0,24,.66,.80),(52,18,.66,.80),(-54,18,.66,.80))): e=_plaque((th-t_+180)%360-180,t2,V_,v0*l,v1*l,ra); q=e>0; H=np.where(q,.0040+.0050*_bombe(e,.0035)+.0006*g,H); C=np.where(q[...,None],OS_J*(.78+.12*(k%3))*((.40+.60*_bombe(e,.004))*(1+.22*g+.14*b))[...,None],C)
            for v_,la in((.045,.030),(.255,.026),(.625,.022),(.835,.024)): e=la*.5-np.abs(V_-v_*l+.0015*np.sin(np.radians(th)*3)); q=e>0; r=_bombe(e,.0050); H=np.where(q,.0060+.0062*r+.0006*g,H); C=np.where(q[...,None],CUIR_J*1.35*((.30+.70*r)*(1+.30*b))[...,None],C)
            e=np.minimum(V_-.885*l,l-V_); q=e>0; x=(th+180)/360*16; fr=np.abs(x-np.floor(x)-.5)*2; r=_bombe(e,.004)*_bombe((1-fr)*.010,.003); H=np.where(q,.0050+.0060*r,H); C=np.where(q[...,None],np.where((np.floor(x).astype(int)%4==1)[...,None],np.array((.030,.060,.085)),OS_J)*(.35+.65*r)[...,None]*(1+.2*g)[...,None],C)
            return H,np.clip(C,.004,.9)
        O.append(tour_de(A,BV,a,d,n,t0,t1,170 if FIN else 64,110 if FIN else 34,cuir,X.etoupe,f,'canon',ec=.004))
        O+=jades(A,X,BV,a,d,n,f,((0,17,t0+.13*l,t0+.60*l),(-34,10,t0+.30*l,t0+.60*l)),.0125)
    return O
def jades(A,X,BV,a,d,n,f,L_,haut):
    """des plaques de jade bombées, serties sur une pièce qui entoure un membre"""
    O=[]
    for i,(g,dg,t0,t1) in enumerate(L_):
        def jade(U,V_,th,v,i=i): e=np.minimum(np.minimum(v,1-v)*(t1-t0),(1-np.abs(th)/np.abs(th).max())*float(np.abs(U).max())); b=bruit2(U,V_,.012,9+i,4); g_=bruit2(U,V_,.004,19+i,3); r=_bombe(e,.0065); return haut-.002+.0085*r+.0009*b,np.array((.050,.165,.092))*((.36+.64*r)*(1+.30*b+.16*g_)+.22*(b>.55))[...,None]
        h=n*cos(rad(g))+np.cross(d,n)*math.sin(rad(g)); O.append(tour_de(A,BV,a,d,h,t0,t1,26 if FIN else 12,26 if FIN else 12,jade,X.jade_s,f,'jade',(-dg,dg),ec=.002))
    return O
def jambieres_g(A,X,BV):
    """au genou la sangle à boucle de jade et ses plumes rouges, au tibia le cuir et sa bande d'os gravée, à la cheville l'anneau d'os et de jade"""
    O=[]; kz=A['kz']
    for c in 'lr':
        sg=1 if c=='l' else -1; a,b=(np.array(q,float) for q in A['B']['calf_'+c][:2]); L_=np.linalg.norm(b-a); d=(b-a)/L_; w={'calf_'+c:1.}; f=lambda q,w=w:w; T=lambda z:float((a[2]-z*kz)/-d[2]); n=nzv(P3_(sg*.10,-1,0))
        def tibia(U,V_,th,v):
            b_=bruit2(U,V_,.035,5,4); g=bruit2(U,V_,.0055,6,3); ra=float(np.abs(U).max()/pi); x=np.abs(th)*rad(1.)*ra; H=.0024+.0010*b_; C=np.array((.165,.088,.044))*(1+.28*b_+.12*g)[...,None]; C=C*(1-.62*st(bruit2(U,V_,.020,41,2),.52,.72))[...,None]
            e=.0062-np.abs(x-.0290); q=e>0; r=_bombe(e,.004); H=np.where(q,.0040+.0062*r,H); C=np.where(q[...,None],CUIR_J*((.35+.65*r)*(1+.3*b_))[...,None],C)
            for v0,v1,co in((0.,.10,0),(.115,.86,1),(.875,1.,0)):
                e=np.minimum(.0205-x,np.minimum(V_-v0*V_.max(),v1*V_.max()-V_)); q=e>0; r=_bombe(e,.0038); rn=np.sin(x*2*pi/.0082+1.2*b_)*.5+.5; H=np.where(q,.0050+.0062*r-(.0016*(rn>.72)*(e>.004) if co else 0),H); C=np.where(q[...,None],((OS_J*1.12)*(1-.45*(rn>.72)*(e>.004))[...,None] if co else np.array((.045,.135,.085))[None,None])*((.40+.60*r)*(1+.20*g+.14*b_))[...,None],C)
            return H,np.clip(C,.004,.9)
        O.append(tour_de(A,BV,a,d,n,T(.392),T(.196),150 if FIN else 60,100 if FIN else 34,tibia,X.etoupe,f,'greve',ec=.0025))
        def sangle(U,V_,th,v): b_=bruit2(U,V_,.028,7,4); e=np.minimum(v,1-v)*V_.max(); r=_bombe(e,.006); return .0060+.0060*r+.0010*b_,CUIR_J*((.35+.65*r)*(1+.35*b_))[...,None]
        O.append(tour_de(A,BV,a,d,n,T(.420),T(.392),110 if FIN else 48,18,sangle,X.etoupe,f,'sangle',ec=.017)); 
        def boucle(U,V_,th,v): b_=bruit2(U,V_,.014,8,4); e=np.minimum(np.minimum(v,1-v)*V_.max(),(1-np.abs(th)/np.abs(th).max())*float(np.abs(U).max())); r=_bombe(e,.0045); return .0120+.0070*r+.0008*b_,OS_J*1.10*((.35+.65*r)*(1+.22*b_))[...,None]
        O.append(tour_de(A,BV,a,d,n,T(.438),T(.386),34 if FIN else 14,30 if FIN else 12,boucle,X.etoupe,f,'boucle',(-30,30),ec=.016)); O+=jades(A,X,BV,a,d,n,f,((0,19,T(.428),T(.396)),),.0305)
        def anneau(U,V_,th,v):
            b_=bruit2(U,V_,.020,9,4); g=bruit2(U,V_,.006,10,3); ra=float(np.abs(U).max()/pi); M_=V_.max(); H=.0030+0*U; C=np.tile(CUIR_J*.7,U.shape+(1,))
            for v0,v1 in((0.,.27),(.73,1.)): e=np.minimum(V_-v0*M_,v1*M_-V_); q=e>0; r=_bombe(e,.0060); H=np.where(q,.0060+.0082*r+.0009*b_,H); C=np.where(q[...,None],OS_J*((.40+.60*r)*(1+.22*b_+.14*g))[...,None],C)
            x=(th+180)/360*9; fr=np.minimum(x-np.floor(x),1-(x-np.floor(x)))*2*pi*ra/9; e=np.minimum(fr,np.minimum(V_-.29*M_,.71*M_-V_)); q=e>.0008; r=_bombe(e,.005); H=np.where(q,.0050+.0055*r,H); C=np.where(q[...,None],np.array((.040,.128,.076))*((.35+.65*r)*(1+.32*b_))[...,None],C)
            e=_plaque(th,27,V_,.17*M_,.83*M_,ra); q=e>0; r=_bombe(e,.0045); H=np.where(q,.0140+.0060*r,H); C=np.where(q[...,None],OS_J*1.12*((.38+.62*r)*(1+.2*g))[...,None],C); return H,np.clip(C,.004,.9)
        O.append(tour_de(A,BV,a,d,n,T(.194),T(.118),130 if FIN else 54,54 if FIN else 20,anneau,X.etoupe,f,'anneau',ec=.007)); O+=jades(A,X,BV,a,d,n,f,((0,18,T(.176),T(.136)),),.0215)
        R=np.random.default_rng(30+sg); K=[]; c0=a+d*T(.398)
        for i,g in enumerate((-116,-98,-82,-66,-50,-37,37,50,66,82,98,116)):
            u=n*cos(rad(g))+np.cross(d,n)*math.sin(rad(g)); h=[r[0] for r in(q.ray_cast(V(tuple(c0)),V(tuple(u)),.3) for q in BV) if r[0] is not None]; p=c0+u*((max(np.linalg.norm(np.array(q)-c0) for q in h) if h else .06)+.017+.003*(i%2)); K.append((p,d+u*.40+np.cross(d,u)*R.uniform(-.10,.10),u,.112*R.uniform(.82,1.10),.0118,-.16))
        O.append(plumes('plumes-genou',K,X.pl_f,40+sg,f,A,pointue=True))
    return O
# ---- la massue
def eclat_j(l,w,e,graine):
    """une lame d'obsidienne éclatée, plantée sur la tranche : x sort du bois, z le long"""
    R=np.random.default_rng(graine); k=11; t=np.linspace(0,1,k); z=(t-.5)*l; x=w*np.sin(np.clip(t,.02,.98)*pi)**.62*R.uniform(.80,1.10,k); x[0]=x[-1]=w*.10; vs=[];fs=[]; i0=[]
    for s in(1,-1):
        b=len(vs); i0.append(b); vs+=[(-.006,s*e*.75,q) for q in z]; vs+=[(xx*R.uniform(.34,.60),s*e*R.uniform(.70,1.15),q+R.uniform(-.1,.1)*l/k) for xx,q in zip(x,z)]
        for a,c in((0,k),): fs+=[(b+i,b+i+1,b+k+i+1),(b+i,b+k+i+1,b+k+i)] if 0 else [f for i in range(k-1) for f in((b+i,b+i+1,b+k+i+1),(b+i,b+k+i+1,b+k+i))]
    b=len(vs); vs+=[(xx,R.uniform(-.0012,.0012),q+R.uniform(-.12,.12)*l/k) for xx,q in zip(x,z)]
    for q in i0: fs+=[f for i in range(k-1) for f in((q+k+i,q+k+i+1,b+i+1),(q+k+i,b+i+1,b+i))]
    return vs,fs
def massue_o(X,l=.70,main=.078,poignee=.262):
    """la massue plate : le long plat de bois veiné, neuf lames d'obsidienne de chaque côté, le collier de cuir clouté, la poignée serrée ; le tranchant vers +X, la main à 0"""
    z0=main+.012; z1=z0+l; O=[]; Z=np.linspace(z0,z1,17); w=lambda z:.0300+.0055*(z-z0)/l; e=lambda z:.0125+.0015*(z-z0)/l; vs=[]; K=((1,.30),(.92,.86),(.55,1.),(0,1.04),(-.55,1.),(-.92,.86),(-1,.30),(-1,-.30),(-.92,-.86),(-.55,-1.),(0,-1.04),(.55,-1.),(.92,-.86),(1,-.30)); k=len(K)
    for i,z in enumerate(Z): f=1. if i<len(Z)-1 else .90; vs+=[(w(z)*x*f,e(z)*y*f,z+(0 if i<len(Z)-1 else -.002)) for x,y in K]
    O.append(objet('plat',vs,[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(len(Z)-1) for j in range(k)]+[tuple(range(k))[::-1],tuple((len(Z)-1)*k+j for j in range(k))],X.bois_m,False))
    n=9; vs=[];fs=[]; R=np.random.default_rng(3)
    for s in(1,-1):
        for i in range(n): z=z0+.052+(l-.070)*(i+.5)/n; a,f=eclat_j((l-.070)/n*R.uniform(1.02,1.14),.040*R.uniform(.86,1.10),.0125,50+i+(s>0)*20); b=len(vs); vs+=[(s*(w(z)-.004+x),y,z+q) for x,y,q in a]; fs+=[tuple(b+j for j in(g if s>0 else g[::-1])) for g in f]
    ob=objet('lames-obs',vs,fs,X.obsid_m,False); bm=__import__('bmesh').new(); bm.from_mesh(ob.data); __import__('bmesh').ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(ob.data); bm.free(); O.append(ob)
    O+=[boite('collier-m1',-.046,.046,-.0225,.0225,z0-.012,z0+.040,X.cuirn,.008),boite('collier-m2',-.049,.049,-.0250,.0250,z0+.004,z0+.024,X.cuir,.006)]; [O.append(boule_('clou',(0,s*.0255,z0+.014),.0105,X.jade,(1.,.55,1.),3)) for s in(1,-1)]; O+=[boule_('clou',(x,s*.0250,z0+.014),.0036,X.or_,(1,.6,1),2) for s in(1,-1) for x in(-.034,.034)]
    zb=main-poignee; O+=[tube('fusee',[(0,0,z) for z in np.linspace(zb,main,90)],lambda u:.0160+.0012*math.sin(u*230),X.cuirn,res=2),revolution('pommeau',[(.001,zb-.026),(.014,zb-.025),(.0215,zb-.014),(.0215,zb-.004),(.0165,zb+.004)],X.bois_m,18),tours_(.0172,main-.010,.022,X.chanvre),tours_(.0172,zb+.014,.018,X.rouge_j)]
    return _joint('epee',O)
def guerrier_j(X):
    """le guerrier-jaguar"""
    matieres_jungle(X); matieres_colosse(X); X.sculpte=getattr(X,'sculpte',None) or sculpte_m('sculpte'); X.mosaique=sculpte_m('mosaique',pierre=.40,grain=.0007,coat=.22); X.b_pagneg=tisse_('b_pagneg_j','jun-pagne-g',rug=.92,prof=.0032,sale=.30); X.pl_f=plume_m('plume_f',(.285,.019,.021)); X.semelle=cuir_('semelle_g',(.120,.056,.028),.6,.5); X.bois_m=bois_('bois_m',(.062,.026,.013),.50,.55); X.cuir_b=cuir_('cuir_b',(.036,.0155,.0080),.55,.55); X.obsid_m=obsidienne_(); X.obsid_m.name='obsid_m'; q_=principe(X.obsid_m); q_.inputs['Roughness'].default_value=.24; q_.inputs['Coat Weight'].default_value=.12; q_.inputs['Specular IOR Level'].default_value=.45; A=corps_jaguar(X); zc,dz,kz,kx=A['mes']['zc'],A['dz'],A['kz'],A['kx']; Bo=A['B']
    a1,b1=(np.array(q,float) for q in Bo['thigh_l'][:2]); X.pelage_h=peau_j('pelage_h',lieu_haut(A)); X.pelage_e=peau_j('pelage_e',lieu_epaule); X.pelage_j=peau_j('pelage_j',lambda t:(lambda q:(mth(t,'MULTIPLY',q[0],.185),q[1]))(_tour(t))); X.pelage_t=peau_j('pelage_t',lambda t:(lambda s:(mth(t,'ADD',s.outputs[0],.33),mth(t,'ADD',s.outputs[2],.20)))(_sep(t))); X.pelage_b=peau_j('pelage_b',lambda t:(lambda q:(mth(t,'MULTIPLY',q[0],.076),mth(t,'SUBTRACT',.2,q[1])))(_axe(t,a1,b1-a1,P3_(0,-1,0)))); X.equipe=[X.bleu_j,X.b_pagneg]
    H,Vo,O1=tunique_j(A,X); bras={c:axe_bras(A,c) for c in 'lr'}; cou=lambda C,c:(C-bras[c][0])@bras[c][1]/bras[c][4]
    P_=peau(A,'peau',lambda C,D:~(((tors_(D)>.60)&(C[:,2]>.90)&(C[:,2]<1.40+dz)&(np.abs(C[:,0])<.165))|((D['thigh_l']+D['thigh_r']+D['pelvis']+D['calf_l']+D['calf_r']>.6)&(C[:,2]>.455*kz)&(C[:,2]<1.02))|((D['upperarm_l']>.6)&(cou(C,'l')<.68)&(cou(C,'l')>.18))|((D['upperarm_r']>.6)&(cou(C,'r')<.68)&(cou(C,'r')>.18))),X.chair); O=[P_]+O1; BV=appui([P_]); J=jupe_p(A,X); O+=jambes_p(A,X)+J
    Ta=Taille(H+J[:1],zc-.14,zc+.14); A['tronc_bas']=Ta; O+=pagne_g(A,X,J,zc)+ceinture_g(A,X,Ta,zc); [O.extend(touffe_g(A,X,Ta,a,zc-.050,l,i)) for i,(a,l) in enumerate(((52,.285),(-52,.285),(98,.265),(-98,.265)))]
    Bu=appui(H+Vo); Co,Bc=collier_m(A,X,Bu); O+=Co; B=Bc+Bu; zm=min(v.co.z for v in Co[0].data.vertices if abs(v.co.x)<.012 and v.co.y<0)+.014; O+=[pendentif(A,X,B,carre_jade(X,.036,.038,.014),zm-.070,.012),pendentif(A,X,B,medaille(X,.054),zm,.012)]; BM=appui([P_]); O+=bracelets_g(A,X,BM)+jambieres_g(A,X,BM)+sandales(A,X,False,X.cuirn); A['bv_habit']=Bu[0]
    O+=tete_j(A,X); A['outils']={'epee':massue_o(X)}; A['O']=O; return A
