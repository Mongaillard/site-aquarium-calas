# boreens_motifs.py : les entrelacs des Nordiques, dessinés brin par brin (dessus, dessous). Écrit broderies/nor-*.png (la couleur) et nor-*-rel.png (rouge : la hauteur ; vert : où passe le brin).
# (Python avec Pillow, scipy et numpy ; hors de Blender : $PY boreens_motifs.py [nom...])
import sys,os,numpy as np
from math import sin,cos,pi
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter as flou
D=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'broderies'); SUR=4
BLEU=np.array([.012,.095,.52])**(1/2.2); OCRE=np.array([.80,.66,.42]); IVOIRE=np.array([.83,.79,.70])
def croise(S,ferme):
    """les croisements de tous les brins : [(brin a, place, brin b, place)] ; place = rang du point, avec sa fraction"""
    R=[]; G=[(np.asarray(s,float)[:-1],np.asarray(s,float)[1:]) for s in S]
    for i,(a0,a1) in enumerate(G):
        for j in range(i,len(G)):
            b0,b1=G[j]; r=(a1-a0)[:,None]; s=(b1-b0)[None]; q=b0[None]-a0[:,None]; d=r[...,0]*s[...,1]-r[...,1]*s[...,0]; d=np.where(abs(d)<1e-9,1e-9,d); t=(q[...,0]*s[...,1]-q[...,1]*s[...,0])/d; u=(q[...,0]*r[...,1]-q[...,1]*r[...,0])/d; k=(t>=0)&(t<1)&(u>=0)&(u<1)
            if i==j: I_,J_=np.indices(k.shape); n=len(a0); e=J_-I_; k&=(e>2)&((e<n-2) if ferme[i] else True)
            for x,y in zip(*np.nonzero(k)): R.append((i,x+t[x,y],j,y+u[x,y]))
    return R
def tresse_(S,ferme,taille,l,jour,profil=None):
    """les brins S (points en pixels) tressés : le brin passe dessus, dessous, dessus... Rend (hauteur, masque) entre 0 et 1"""
    W,H=taille; S=[np.asarray(s,float) for s in S]; l=np.broadcast_to(np.asarray(l,float),(len(S),)); C=croise(S,ferme); ev=[[] for _ in S]
    for k,(i,a,j,b) in enumerate(C): ev[i].append((a,k,0)); ev[j].append((b,k,1))
    [e.sort() for e in ev]; dessus={}     # dessus[k] = 0 : c'est le premier des deux brins qui passe dessus
    ou={}; [ou.setdefault(k,[]).append((i,r,q)) for i,e in enumerate(ev) for r,(_,k,q) in enumerate(e)]
    for i0 in range(len(S)):
        if not ev[i0] or ev[i0][0][1] in dessus: continue
        k0,q0=ev[i0][0][1:]; dessus[k0]=q0; pile=[k0]
        while pile:
            k=pile.pop()
            for i,r,q in ou[k]:
                n=len(ev[i])
                for r2 in(r-1,r+1):
                    if ferme[i]: r2%=n
                    if not 0<=r2<n: continue
                    k2,q2=ev[i][r2][1:]
                    if k2 in dessus: continue
                    haut=(dessus[k]==q); dessus[k2]=(1-q2) if haut else q2; pile.append(k2)
    P=[]
    for i,s in enumerate(S):
        n=len(s)-1; e=ev[i]
        if not e: P.append((0,i,0.,float(n))); continue
        a=[x[0] for x in e]
        if ferme[i]: m=[(a[r-1]-(n if r==0 else 0)+a[r])/2 for r in range(len(a))]+[(a[-1]+a[0]+n)/2]
        else: m=[0.]+[(a[r]+a[r+1])/2 for r in range(len(a)-1)]+[float(n)]
        for r,x in enumerate(e): P.append((1 if dessus[x[1]]==x[2] else 0,i,m[r],m[r+1]))
    P.sort(key=lambda p:p[0]); k=SUR; I=Image.new('L',(W*k,H*k),0); M=I.copy(); di,dm=ImageDraw.Draw(I),ImageDraw.Draw(M); PR=profil or [(1.,95),(.88,150),(.74,205),(.60,240),(.34,190),(.20,160)]
    def pts(i,a,b,ext=0.):
        s=S[i]; n=len(s)-1; u=np.r_[a-ext,np.arange(np.floor(a-ext)+1,np.ceil(b+ext)),b+ext]; u=u%n if ferme[i] else np.clip(u,0,n); q=np.floor(u).astype(int).clip(0,n-1); f=(u-q)[:,None]; return (s[q]*(1-f)+s[q+1]*f)*k
    def trait(d,p,w,c):
        q=[tuple(x) for x in p]; d.line(q,fill=c,width=max(1,int(round(w*k))),joint='curve')
    for z,i,a,b in P:
        p=pts(i,a,b); trait(di,p,l[i]+2*jour,0); trait(dm,p,l[i]+2*jour,0); p=pts(i,a,b,.8)
        for f,c in PR: trait(di,p,l[i]*f,c)
        trait(dm,p,l[i],255)
        if not ferme[i]:
            for u,bout in((0,a==0),(len(S[i])-1,b>=len(S[i])-1)):
                if bout: x,y=S[i][int(u)]*k; r=l[i]*k*.5; di.ellipse((x-r,y-r,x+r,y+r),fill=205); dm.ellipse((x-r,y-r,x+r,y+r),fill=255)
    f=lambda J:np.asarray(J.resize((W,H),Image.LANCZOS),float)/255
    return f(I),f(M)
def ecrit(nom,h,m,fond,fil,bruit=.10,graine=1):
    """la couleur et le relief ; le fil a ses points de broderie, le fond son grain"""
    R=np.random.default_rng(graine); g=flou(R.normal(0,1,h.shape),(.6,1.6)); g/=g.std(); g2=flou(R.normal(0,1,h.shape),9); g2/=g2.std(); C=fond*(1+bruit*.5*g+bruit*.5*g2)[...,None]; F=fil*(.50+.62*h+bruit*.6*g)[...,None]; o=flou(m,2.2)*(1-m); C=C*(1-.75*o[...,None]); J=np.clip(C*(1-m[...,None])+F*m[...,None],0,1); Image.fromarray((J*255).astype('u1')).save(f'{D}/nor-{nom}.png'); Image.fromarray((np.stack([np.clip(h*.95+.04*g*m,0,1),m,m*0],-1)*255).astype('u1')).save(f'{D}/nor-{nom}-rel.png'); print(nom,h.shape,'brin',round(float(m.mean()),2))
sinus=lambda x0,x1,P,A,y,ph,n:np.stack([np.linspace(x0,x1,n),y+A*np.sin(2*pi*(np.linspace(x0,x1,n)-x0)/P+ph)],1)
rond=lambda x,y,a,b,n=48,t0=.13:np.stack([x+a*np.cos(np.linspace(0,2*pi,n+1)+t0),y+b*np.sin(np.linspace(0,2*pi,n+1)+t0)],1)
def galon(P=256,H=192,tours=4):
    """la bande qui borde l'étoffe : une chaîne de boucles, un anneau pris dans chaque croisement, deux filets"""
    W=P*(tours+2); y=H/2; A=H*.285; S=[sinus(0,W,P,A,y,q,24*(tours+2)+1) for q in(.02,pi+.02)]+[rond(i*P/2,y,P*.205,H*.225) for i in range(1,2*(tours+2))]; h,m=tresse_(S,[False]*2+[True]*(len(S)-2),(W,H),H*.082,H*.026); h,m=h[:,P:-P],m[:,P:-P]
    for v0,v1 in((.055,.110),(.890,.945)): a,b=int(v0*H),int(v1*H); h[a:b]=.72; m[a:b]=1.
    return h,m
def ecu(N=1024):
    """le rond de bouclier : deux grands croissants d'entrelacs, en haut et en bas, sur le bois peint"""
    c=N/2; S=[]; F=[]
    for s in(1,-1):
        a0,a1=rad(12),rad(168); n=150; T=np.linspace(0,1,n); am=.128*np.clip(np.sin(pi*T),0,1)**.55+.004
        for k in range(3): r=.575+am*np.sin(2*pi*T*3.5+2*pi*k/3+.4); a=a0+(a1-a0)*T; S.append(np.stack([c+c*r*np.cos(a),c-s*c*r*np.sin(a)],1)); F.append(False)
        for a in(a0,a1): # les deux bouts s'enroulent en crosse
            q=1 if a<1.5 else -1; t=np.linspace(0,1,40); e=a-q*(.02+t*4.6*0); x0,y0=.575*cos(a),.575*sin(a); g=2*pi*1.15*t; R=.078*(1-.55*t); S.append(np.stack([c+c*(x0+q*(-.078+R*np.cos(g))),c-s*c*(y0-R*np.sin(g)*1.)],1)); F.append(False)
    return tresse_(S,F,(N,N),N*.0215,N*.0080)
rad=lambda a:a*pi/180
def noeud(W,H,p,q,l,jour,forme=lambda u,v:(u,v),rond_=.955):
    """un panneau d'entrelacs à l'ancienne : une corde sans fin qui rebondit d'un bord à l'autre (q bords touchés en travers, p en long, premiers entre eux). forme : (u, v) de 0 à 1 -> place dans l'image, de 0 à 1"""
    t=np.linspace(0,2*pi,90*max(p,q)+1); tri=lambda x:np.arcsin(rond_*np.sin(x))/np.arcsin(rond_); u=.5+.5*tri(q*t+.0); v=.5+.5*tri(p*t+pi/(2*q)); x,y=forme(u,v); return tresse_([np.stack([x*W,y*H],1)],[True],(W,H),l,jour)
def cadre(h,m,l,marge,v=.75):
    H,W=h.shape; a,b=int(marge),int(marge+l)
    for q in((slice(a,b),slice(a,W-a)),(slice(H-b,H-a),slice(a,W-a)),(slice(a,H-a),slice(a,b)),(slice(a,H-a),slice(W-b,W-a))): h[q]=v; m[q]=1
    return h,m
def disque(N=320):
    """la fibule : une croix d'entrelacs dans deux cercles"""
    c=N/2; t=np.linspace(0,2*pi,260); S=[np.stack([c+N*(.215+.105*np.cos(4*t))*np.cos(t+.2*np.sin(4*t)),c+N*(.215+.105*np.cos(4*t))*np.sin(t+.2*np.sin(4*t))],1),rond(c,c,N*.205,N*.205,96)]; h,m=tresse_(S,[True,True],(N,N),N*.040,N*.014); y,x=np.mgrid[:N,:N]; r=np.hypot(x-c,y-c)/N
    for a,b,v in((.355,.385,.8),(.415,.485,.9),(0,.045,.95)): k=(r>=a)&(r<b); h[k]=v; m[k]=1
    k=(r>=.385)&(r<.415); p=.5+.5*np.cos(np.arctan2(y-c,x-c)*36); h[k]=(.35+.6*p)[k]; m[k]=1; return h,m
def hache(W=640,H=512):
    """la joue de la hache : u du manche au tranchant, v du bas vers le haut ; l'entrelacs s'ouvre vers le tranchant"""
    return noeud(W,H,7,3,W*.034,W*.013,lambda u,v:(.08+.80*u,.5+(v-.5)*(.30+.52*u**1.5)))
def courbe(P,n=26):
    """une courbe souple par ces points (Catmull-Rom)"""
    P=np.asarray(P,float); P=np.r_[2*P[:1]-P[1:2],P,2*P[-1:]-P[-2:-1]]; t=np.linspace(0,1,n,endpoint=False)[:,None]; C=[]
    for a,b,c,d in zip(P,P[1:],P[2:],P[3:]): C.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.r_[np.concatenate(C),P[-2:-1]]
def dragon(W=320,H=1408):
    """le pan de la voyante : deux dragons noués l'un dans l'autre, à la manière des pierres gravées"""
    e=np.array([W,W]); y0=684   # (tout se compte en largeurs du pan ; y0 : le haut du motif)
    q=lambda P:courbe(P)*e+np.array([0,y0])
    A_=q([(.50,.20),(.66,.13),(.80,.27),(.76,.50),(.52,.72),(.27,.94),(.20,1.22),(.36,1.46),(.62,1.50),(.79,1.34),(.72,1.14),(.50,1.08),(.30,1.20)])
    B_=q([(.40,.62),(.26,.54),(.17,.68),(.26,.88),(.52,1.02),(.76,1.16),(.84,1.40),(.70,1.66),(.44,1.74),(.22,1.62),(.24,1.42),(.46,1.34)])
    T=[q(P) for P in ([(.62,.30),(.40,.34),(.24,.24),(.20,.05),(.32,-.10),(.44,-.04)],[(.84,.86),(.62,.86),(.44,.76),(.50,.50),(.66,.46)],[(.14,1.44),(.34,1.62),(.60,1.60),(.86,1.72),(.80,1.90),(.62,1.88)],[(.86,1.02),(.62,1.24),(.44,1.52),(.24,1.80),(.36,1.92),(.48,1.84)],[(.12,1.06),(.34,1.04),(.46,.90),(.68,.82),(.86,.66)])]
    S=[A_,B_]+T; h,m=tresse_(S,[False]*len(S),(W,H),[W*.105,W*.092]+[W*.036]*len(T),W*.014,[(1.,110),(.90,235),(.70,200),(.58,95),(.42,90),(.30,215),(.16,230)])
    k=SUR; I=Image.new('L',(W*k,H*k),0); M=I.copy(); di,dm=ImageDraw.Draw(I),ImageDraw.Draw(M)
    for (x,y),s,g in(((.50,.20),1.,-1),((.40,.62),.88,1)):   # les têtes : le museau, la mâchoire ouverte, l'œil en amande, la crête
        f=lambda P:[tuple((np.array([x+g*a*s,y+b*s])*e+[0,y0])*k) for a,b in P]
        for P in([(-.06,-.075),(.05,-.095),(.13,-.060),(.235,-.045),(.250,.000),(.150,.010),(.060,.035),(-.03,.060)],[(-.03,.035),(.060,.050),(.130,.045),(.185,.075),(.090,.105),(-.02,.085)],[(-.04,-.060),(-.150,-.150),(-.105,-.030)],[(.02,-.080),(-.060,-.190),(-.020,-.070)]): di.polygon(f(P),fill=225); dm.polygon(f(P),fill=255)
        di.line(f([(-.02,-.050),(.06,-.062),(.10,-.035),(.04,-.020),(-.02,-.050)]),fill=40,width=int(W*k*.010)); di.line(f([(.225,-.030),(.200,-.022)]),fill=40,width=int(W*k*.012)); di.line(f([(-.05,.010),(.05,.010),(.15,-.012)]),fill=70,width=int(W*k*.009))
    z=lambda J:np.asarray(J.resize((W,H),Image.LANCZOS),float)/255; a,b=z(I),z(M); h=h*(1-b)+a*b; m=np.maximum(m,b)
    g,gm=galon(120,86,4); G=lambda A:np.asarray(Image.fromarray((A*255).astype('u1')).resize((W,int(86*W/480*1.5)),Image.LANCZOS),float)/255; a,b=G(g),G(gm); n=len(a); h[H-n-8:H-8]=a; m[H-n-8:H-8]=b
    for x in(10,W-16): h[:,x:x+6]=np.maximum(h[:,x:x+6],.7); m[:,x:x+6]=1
    return h,m
def boucles(W,H,L_,l,jour):
    """des boucles fermées nouées ensemble ; chacune : t de 0 à 2 pi -> (u, v)"""
    t=np.linspace(0,2*pi,361); S=[np.stack([x*W,y*H],1) for x,y in(f(t) for f in L_)]; return tresse_(S,[True]*len(S),(W,H),l,jour)
pointu=lambda x,k=.55:np.sign(x)*np.abs(x)**k
def plaque_():
    """l'épaule : le triple nœud, passé dans un anneau"""
    W,H=640,512; k=H/W; tr=lambda t:(.5+k*.124*(np.sin(t)+2*np.sin(2*t)),.455-.124*(np.cos(t)-2*np.cos(2*t))); an=lambda t:(.5+k*.250*np.cos(t),.455+.250*np.sin(t)); return cadre(*boucles(W,H,[tr,an],[24,18],7.),13,17)
def poitrail_():
    """le poitrail : deux ailes croisées et une longue feuille qui descend vers la pointe"""
    W,H=1120,448; huit=lambda a,b,y0,d=0.:(lambda t:(.5+a*np.sin(t),y0+b*np.sin(2*t)+d*(np.abs(np.sin(t)))**2)); fe=lambda a,b,y0:(lambda t:(.5+a*np.sin(t)*np.abs(np.sin(t))**.35,y0-b*np.cos(t)))
    return cadre(*boucles(W,H,[huit(.40,.23,.46),huit(.27,-.29,.50),fe(.085,.40,.50)],[20,18,20],6.),13,16)
def masque_():
    """le frontal : les mêmes ailes, resserrées ; la feuille vise l'entre-deux des yeux"""
    W,H=768,512; huit=lambda a,b,y0:(lambda t:(.5+a*np.sin(t),y0+b*np.sin(2*t))); fe=lambda a,b,y0:(lambda t:(.5+a*np.sin(t)*np.abs(np.sin(t))**.35,y0-b*np.cos(t)))
    return cadre(*boucles(W,H,[huit(.37,.21,.47),huit(.22,-.25,.44),fe(.075,.36,.52)],[18,16,18],5.5),12,15)
def tatouages(N=512):
    """quatre cases (lues de gauche à droite, de haut en bas) : l'anneau de la poitrine, la bête nouée du flanc et des bras, la tresse du biceps, les traits de guerre du visage"""
    t_=lambda t:(.5+.125*(np.sin(t)+2*np.sin(2*t)),.52-.125*(np.cos(t)-2*np.cos(2*t))); an=lambda r:(lambda t:(.5+r*np.cos(t),.5+r*np.sin(t))); a,_=boucles(N,N,[t_,an(.27),an(.43)],[34,20,14],10.); A_=boucles(N,N,[t_,an(.27),an(.43)],[34,20,14],10.)[1]
    huit=lambda a,b,y0,k=2.:(lambda t:(.5+a*np.sin(k*t),y0-b*np.cos(t))); fe=lambda a,b,y0:(lambda t:(.5+a*np.sin(t)*np.abs(np.sin(t))**.35,y0-b*np.cos(t))); B_=boucles(N,N,[huit(.17,.44,.5),huit(.26,.30,.52,3.),fe(.12,.40,.5)],[26,20,16],9.)[1]
    W=N*3; S=[sinus(0,W,N*.5,N*.20,N/2,q,481) for q in(.02,2*pi/3+.02,4*pi/3+.02)]; C_=tresse_(S,[False]*3,(W,N),46,12)[1][:,N:2*N]; C_[int(N*.12):int(N*.16)]=1; C_[int(N*.84):int(N*.88)]=1
    I=Image.new('L',(N*4,N*4),0); d=ImageDraw.Draw(I)
    def trait(P,l):   # un trait de pinceau : il s'effile aux deux bouts
        P=courbe(P); n=len(P); u=np.linspace(0,1,n); w=l*np.sin(pi*np.clip(u*.92+.06,0,1))**.7; T=np.gradient(P,axis=0); T/=np.maximum(np.linalg.norm(T,axis=1),1e-9)[:,None]; Q=np.stack([-T[:,1],T[:,0]],1)*w[:,None]; d.polygon([tuple(x*N*4) for x in np.r_[P+Q,(P-Q)[::-1]]],fill=255)
    for s in(-1,1): [trait([(.5+s*x,y) for x,y in L],l) for L,l in(([(.205,.02),(.175,.18),(.215,.34),(.200,.455)],.016),([(.285,.10),(.250,.22),(.275,.36)],.011),([(.130,.12),(.120,.24),(.150,.38)],.010),([(.200,.545),(.215,.66),(.185,.80),(.200,.97)],.018),([(.130,.57),(.120,.70),(.140,.84)],.011),([(.290,.55),(.300,.64),(.275,.76)],.012))]
    D_=np.asarray(I.resize((N,N),Image.LANCZOS),float)/255; R=np.random.default_rng(3); g=flou(R.normal(0,1,(2*N,2*N)),2.2); g/=g.std(); J=np.block([[A_,B_],[C_,D_]]); J=np.clip(flou(J,1.1)*(1-.25*np.clip(g-.6,0,2)),0,1); Image.fromarray((np.stack([J]*3,-1)*255).astype('u1')).save(f'{D}/nor-tatouages.png'); print('tatouages')
def tout():
    G=dict(dragon=lambda:(*dragon(),BLEU,OCRE),galon=lambda:(*galon(),BLEU,OCRE),ecu=lambda:(*ecu(),np.zeros(3),IVOIRE),brassard=lambda:(*cadre(*noeud(256,512,3,7,16,6.,lambda u,v:(.17+.66*u,.10+.80*v)),10,12),np.array([.27,.17,.10]),np.array([.70,.66,.58])),disque=lambda:(*disque(),np.array([.16,.16,.17]),np.array([.80,.81,.83])),hache=lambda:(*hache(),np.array([.20,.20,.215]),np.array([.86,.88,.90])),
        plaque=lambda:(*plaque_(),np.array([.33,.33,.335]),np.array([.78,.78,.80])),poitrail=lambda:(*poitrail_(),np.array([.33,.33,.335]),np.array([.78,.78,.80])),masque=lambda:(*masque_(),np.array([.33,.33,.335]),np.array([.78,.78,.80])))
    for n in sys.argv[1:] or [*G,'tatouages']: tatouages() if n=='tatouages' else ecrit(n,*G[n]())
if __name__=='__main__': tout()
