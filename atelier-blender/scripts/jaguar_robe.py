# jaguar_robe.py : la robe du grand jaguar, reprise de l'image de référence. Trois cartes, à 345 points par mètre du corps :
#   visages/jaguar-profil.webp   le flanc, l'encolure, la tête, les membres et la queue vus de côté ; sans le harnais (la couche alpha dit où l'image fait foi)
#   visages/jaguar-face.webp     la face, la gorge et l'avant des pattes
#   visages/jaguar-rosaces.webp  une peau continue, recousue avec des morceaux de la robe : pour tout ce que l'image ne montre pas
#   jaguar_robe.py <image>       refait les cartes ; robe(P,N) donne ensuite la couleur (linéaire) en tout point du corps
import os,sys,numpy as np; from PIL import Image,ImageDraw
D=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'visages'); E=345.
S0,Z0,CX=1478.,728.,190.      # dans l'image : la colonne de s = 0 (profil), la ligne du sol, l'axe de la face
XP,YP,XF=945,55,20            # l'origine des cartes de profil et de face
st=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def poly(forme,Q,vers):
    m=Image.new('L',(forme[1],forme[0]),0); d=ImageDraw.Draw(m); [d.polygon([vers(*p) for p in q],fill=255) for q in Q]; return np.asarray(m)>0
CORPS=[[(1.56,1.95),(-.42,1.95),(-.42,1.42),(-.55,1.40),(-.68,1.35),(-.745,1.27),(-.768,1.17),(-.768,1.02),(-.745,.92),(-.728,.82),(-.738,.72),(-.760,.62),(-.770,.54),(-.795,.485),(-.824,.44),(-.824,.40),(-.812,.30),(-.802,.20),(-.792,.12),(-.785,.03),(-.74,.005),
        (-.55,.005),(-.485,.03),(-.485,.10),(-.52,.140),(-.595,.165),(-.632,.22),(-.640,.30),(-.638,.38),(-.618,.455),(-.560,.52),(-.500,.60),(-.432,.70),(-.395,.80),(-.36,.86),(-.36,.70),(.45,.70),(.475,.74),(.495,.62),(.520,.50),(.545,.40),(.556,.30),(.555,.20),(.590,.14),(.615,.05),(.63,.005),
        (.93,.005),(.958,.04),(.955,.10),(.90,.135),(.815,.150),(.765,.20),(.752,.30),(.755,.50),(.768,.62),(.790,.73),(.84,.77),(.93,.80),(1.02,.92),(1.2,1.2),(1.56,1.3)]]
HARNAIS=[[(1.345,1.835),(1.415,1.79),(1.405,1.715),(1.355,1.725),(1.300,1.748),(1.06,1.638),(1.025,1.645),(1.030,1.695),(1.300,1.800)],      # le bandeau, son cabochon
         [(1.180,1.92),(1.195,1.83),(1.120,1.755),(1.060,1.690),(1.020,1.72),(1.075,1.80),(1.120,1.92)],                                         # l'oreille
         [(.475,1.72),(.50,1.62),(.545,1.612),(.76,1.425),(1.035,1.215),(1.09,1.18),(1.09,.40),(.905,.40),(.905,.90),(.800,.99),(.775,1.05),(.785,1.17),(.690,1.215),(.695,1.27),(.595,1.265),(.580,1.17),(.570,.885),(.455,.885),(.450,.66),(-.37,.66),(-.37,.86),(-.520,.84),(-.610,.985),(-.605,1.12),(-.515,1.31),(-.415,1.43),(-.415,1.95),(.475,1.95)]]
QUEUE=[[(-.752,1.225),(-.80,1.28),(-.88,1.10),(-.905,1.00),(-.925,.90),(-.950,.75),(-.985,.62),(-1.030,.46),(-1.075,.385),(-1.125,.36),(-1.145,.40),(-1.140,.455),(-1.18,.475),(-1.245,.45),(-1.26,.36),(-1.22,.27),(-1.13,.225),(-1.05,.235),(-.98,.32),(-.91,.45),(-.86,.60),(-.82,.76),(-.79,.90),(-.768,1.03)]]
FACE=[[(-.075,1.905),(.075,1.905),(.15,1.86),(.205,1.75),(.238,1.66),(.236,1.57),(.215,1.50),(.262,1.44),(.225,1.345),(.150,1.262),(.075,1.225),(0,1.212),(-.075,1.225),(-.150,1.262),(-.225,1.345),(-.262,1.44),(-.215,1.50),(-.236,1.57),(-.238,1.66),(-.205,1.75),(-.15,1.86)]]
for k in(1,-1): FACE.append([(.375*k,1.0),(.385*k,.80),(.362*k,.62),(.345*k,.50),(.318*k,.40),(.303*k,.30),(.300*k,.20),(.335*k,.13),(.375*k,.06),(.36*k,.005),(.10*k,.005),(.085*k,.06),(.112*k,.14),(.118*k,.20),(.115*k,.30),(.128*k,.42),(.150*k,.60),(.165*k,.74),(.205*k,.78),(.205*k,.95),(.29*k,1.02)])
BANDEAU=[[(-.262,1.665),(-.225,1.665),(-.12,1.768),(-.055,1.775),(-.055,1.745),(0,1.725),(.055,1.745),(.055,1.775),(.12,1.768),(.225,1.665),(.262,1.665),(.225,1.79),(.12,1.835),(.055,1.835),(.03,1.86),(-.03,1.86),(-.055,1.835),(-.12,1.835),(-.225,1.79)]]
def cartes(image):
    from scipy.ndimage import binary_erosion,gaussian_filter,distance_transform_edt
    I=np.asarray(Image.open(image).convert('RGB')).astype(np.float32); p=I[YP:745,XP:1919]; f=I[YP:745,XF:360]; vp=lambda s,z:(S0-E*s-XP,Z0-E*z-YP); vf=lambda x,z:(CX+E*x-XF,Z0-E*z-YP)
    mp=poly(p.shape,CORPS,vp)&~poly(p.shape,HARNAIS,vp); mq=poly(p.shape,QUEUE,vp); mf=poly(f.shape,FACE,vf)&~poly(f.shape,BANDEAU,vf); gris=lambda a:(np.abs(a-np.median(I[:30].reshape(-1,3),0)).max(2)<15)&(a.max(2)-a.min(2)<9)
    mp&=~gris(gaussian_filter(p,(1,1,0)))|(p[:,:,0]>150); mp=binary_erosion(mp,iterations=2); mf=binary_erosion(mf,iterations=2); mq=binary_erosion(mq,iterations=2)
    # une peau plate : l'orangé ramené partout au même ton, pour coudre des morceaux de l'épaule, de l'encolure et de la cuisse
    lum=p.mean(2); src=poly(p.shape,[[(1.02,1.74),(.62,1.64),(.56,1.58),(.74,1.44),(.93,1.31),(1.02,1.50)],[(-.44,1.36),(-.62,1.33),(-.735,1.20),(-.74,.95),(-.70,.66),(-.48,.68),(-.43,.80),(-.55,.86),(-.62,.98),(-.61,1.13),(-.52,1.31)],[(.76,1.10),(.585,1.10),(.575,.88),(.50,.86),(.53,.55),(.74,.55),(.76,.80)]],vp)&mp
    clair=src&(p[:,:,0]-p[:,:,2]>45)&(lum>95); w=gaussian_filter(clair.astype(np.float32),22)+1e-4; bas=np.stack([gaussian_filter(p[:,:,c]*clair,22)/w for c in range(3)],2); ton=p[clair].mean(0); plat=np.clip(p*(ton/np.maximum(bas,20))**.85,0,255); print('ton moyen',ton.round())
    T,O=54,18; ok=np.zeros(src.shape,bool); q=np.cumsum(np.cumsum(np.pad(src.astype(int),((1,0),(1,0))),0),1); H,W=src.shape; ok[:H-T+1,:W-T+1]=(q[T:,T:]-q[:-T,T:]-q[T:,:-T]+q[:-T,:-T])==T*T; Y,X=np.nonzero(ok); print('morceaux possibles',len(Y)); R=np.random.default_rng(5); n,n2=17,30; G=np.zeros((n*(T-O)+O,n2*(T-O)+O,3),np.float32); B=np.stack([plat[y:y+T,x:x+T] for y,x in zip(Y,X)]); vus=np.zeros(len(B))
    def couture(e):      # le chemin de moindre différence, de haut en bas
        c=e.copy(); 
        for i in range(1,len(c)): a=np.pad(c[i-1],1,constant_values=1e9); c[i]+=np.minimum(np.minimum(a[:-2],a[1:-1]),a[2:])
        j=int(c[-1].argmin()); ch=[j]
        for i in range(len(c)-2,-1,-1): a=max(0,j-1); j=a+int(c[i,a:j+2].argmin()); ch.append(j)
        return np.array(ch[::-1])
    for i in range(n):
        for j in range(n2):
            y,x=i*(T-O),j*(T-O); d=np.zeros(len(B)); a=G[y:y+T,x:x+T]
            if i: d+=((B[:,:O]-a[:O])**2).mean((1,2,3))
            if j: d+=((B[:,:,:O]-a[:,:O])**2).mean((1,2,3))
            d=d*(1+.35*vus)+vus*60; c=np.flatnonzero(d<=d.min()*1.12+1e-6) if i or j else np.arange(len(B)); k=int(R.choice(c)); pr=(np.abs(Y-Y[k])<14)&(np.abs(X-X[k])<14); vus[pr]+=1; b=B[k]; m=np.ones((T,T),np.float32)
            if j: ch=couture(((b[:,:O]-a[:,:O])**2).sum(2)); m*=np.clip((np.arange(T)[None]-ch[:,None])/2.+.5,0,1)
            if i: ch=couture(((b[:O]-a[:O])**2).sum(2).T); m*=np.clip((np.arange(T)[:,None]-ch[None])/2.+.5,0,1)
            G[y:y+T,x:x+T]=a*(1-m[...,None])+b*m[...,None]
    def etend(a,m): i=distance_transform_edt(~m,return_distances=False,return_indices=True); return a[tuple(i)]
    m2=mp|mq; p2=np.where(m2[...,None],p,etend(p,m2)); al=np.where(mp,255,np.where(mq,128,0)); f2=np.where(mf[...,None],f,etend(f,mf)); sv=lambda n_,a,al=None:Image.fromarray(np.dstack([a,al] if al is not None else [a]).clip(0,255).astype('u1')).save(f'{D}/{n_}.webp',lossless=al is not None,quality=95,exact=True)
    sv('jaguar-profil',p2,al); sv('jaguar-face',f2,mf*255); sv('jaguar-rosaces',G)
_C={}
def carte(n):
    if n not in _C:
        from scipy.ndimage import distance_transform_edt
        a=np.asarray(Image.open(f'{D}/jaguar-{n}.webp')).astype(np.float32); c=(a[...,:3]/255.); lin=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); al=a[...,3] if a.shape[2]>3 else None; _C[n]=(lin.astype(np.float32),None if al is None else np.minimum(distance_transform_edt(al>200),14).astype(np.float32),al)
    return _C[n]
def lit(a,x,y):
    H,W=a.shape[:2]; x,y=np.clip(x,0,W-1.001),np.clip(y,0,H-1.001); i,j=x.astype(int),y.astype(int); u,v=x-i,y-j; u,v=(u[:,None],v[:,None]) if a.ndim==3 else (u,v); return (a[j,i]*(1-u)+a[j,i+1]*u)*(1-v)+(a[j+1,i]*(1-u)+a[j+1,i+1]*u)*v
def rosaces(P,N):
    """la peau continue, posée selon la direction qui regarde le mieux le point"""
    G=carte('rosaces')[0]; H,L=G.shape[:2]; pli=lambda q,L:np.where(q>=L,2*L-1-q,q); m=lambda u,v:lit(G,pli(np.mod(u*E,2*L),L),pli(np.mod(v*E,2*H),H)); w=np.abs(N)**7; w/=w.sum(1,keepdims=True); x,s,z=P[:,0],-P[:,1],P[:,2]; return m(s+1.28,1.90-z)*w[:,:1]+m(x+.65,1.90-z)*w[:,1:2]+m(s+1.28,.95+x)*w[:,2:]
def blanchit(C,k,ton=(.50,.445,.375)):
    """le ventre et l'intérieur des pattes : le fauve passe au crème, les taches restent noires"""
    l=C@np.array([.3,.5,.2]); a=st(l,.050,.17)[:,None]; B=np.array(ton)*(.80+.55*np.clip(l,0,.45)[:,None]); return C*(1-k[:,None])+(C*(1-a)+B*a)*k[:,None]
def robe(P,N,front=.62):
    x,s,z=P[:,0],-P[:,1],P[:,2]; ax=np.abs(x); nx=N[:,0]*np.sign(np.where(ax<1e-6,1,x)); nf,nz=-N[:,1],N[:,2]; C=rosaces(P,N); cr=st(s,1.00,1.12)*st(z,1.58,1.68); C=C*(1-cr[:,None])+rosaces(P*2.1,N)*cr[:,None]      # au crâne, de petites taches serrées
    p,dp,_=carte('profil'); u,v=S0-E*s-XP,Z0-E*z-YP; pr,vu=lit(p,u,v),st(lit(dp,u,v),1.,9.); w=st(np.abs(nx),.15,.50)*vu*(1-st(z,.60,.80)); C=C*(1-w[:,None])+pr*w[:,None]      # les membres : la même robe dehors et dedans
    ve=np.maximum.reduce([st(-nz,-.10,.80)*(z>.40),st(-nx,-.10,.80)*(1-st(z,.70,1.00))*st(ax,.03,.12),st(s,.45,.80)*st(nf,.20,.95)*(1-st(z,1.25,1.50))*(1-st(ax,.08,.30))]); C=blanchit(C,ve); pi_=.75*(1-st(z,.03,.19))*(1-w*.6); C=C*(1-pi_)[:,None]+pi_[:,None]*(np.array((.56,.44,.315))*(.75+.5*st(z,.02,.16))[:,None])
    p,dp,_=carte('profil'); u,v=S0-E*s-XP,Z0-E*z-YP; w=st(nx,.34,.62)*vu; C=C*(1-w[:,None])+pr*w[:,None]
    f,df,_=carte('face'); u,v=CX+E*x-XF,Z0-E*z-YP; fr=st(z,1.60,1.68)*st(s,1.0,1.1); w=(st(nf,.30,.62)*(1-fr)+st(nf,.08,.34)*fr)*(1-st(nx,front,front+.22)*st(s,1.0,1.1))*(1-st(nx,.45,.70)*(1-st(s,1.0,1.1)))*(st(lit(df,u,v),1.,8.)*(1-fr)+st(lit(df,u,v),.5,3.5)*fr)*st(s,.55,.68); return np.clip(C*(1-w[:,None])+lit(f,u,v)*w[:,None],0,1)
def queue(P):
    p,_,al=carte('profil'); return lit(p,S0-E*-P[:,1]-XP,Z0-E*P[:,2]-YP)
if __name__=='__main__': cartes(sys.argv[1])
