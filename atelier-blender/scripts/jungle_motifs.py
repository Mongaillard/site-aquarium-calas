# jungle_motifs.py : grecques, pyramides à degrés, oiseau, peau de jaguar, glyphes de pierre et mosaïque de jade des Océlans. Écrit broderies/jun-*.png (la couleur) et jun-*-rel.png (rouge : la hauteur ; vert : où passe le motif).
#   $PY jungle_motifs.py [nom...]        (Python avec Pillow, scipy et numpy ; hors de Blender)
import sys,numpy as np
from math import sin,cos,pi
from PIL import Image
from samourais_motifs import sp,Toile,flou,edt,D
CREME=np.array([.90,.84,.71]); ROUGE=np.array([.60,.060,.050]); NUIT=np.array([.040,.085,.330]); OR=np.array([.86,.62,.24]); JADE=np.array([.085,.36,.215]); JADEC=np.array([.24,.56,.38]); NOIR=np.array([.030,.026,.026]); PIERRE=np.array([.46,.445,.415]); PAILLE=np.array([.72,.54,.28]); VERT=np.array([.050,.235,.085])
class T_(Toile):
    def px(s,G,x0,y0,c,coul,h=.75,bord=None,m=1.,repete=False):
        """un dessin fait de carrés : G, des lignes de texte ('#' : plein) ; c, le côté d'un carré en points"""
        A=np.array([[ch!='.' for ch in l] for l in G]) if isinstance(G[0],str) else np.asarray(G,bool); 
        if repete: A=np.tile(A,(1,int(np.ceil(s.W/c/A.shape[1]))+1))
        B=np.repeat(np.repeat(A,c,0),c,1); x0,y0=int(round(x0)),int(round(y0)); P=np.pad(B,2); r=np.clip(edt(P)[2:-2,2:-2]/(bord or c*.42),0,1)**.6
        a0,b0=max(0,-y0),max(0,-x0); B=B[a0:s.H-y0 if s.H-y0<len(B) else None,b0:s.W-x0 if s.W-x0<B.shape[1] else None]; r=r[a0:a0+B.shape[0],b0:b0+B.shape[1]]; w=(slice(max(0,y0),max(0,y0)+B.shape[0]),slice(max(0,x0),max(0,x0)+B.shape[1]))
        s.c[w]=np.where(B[...,None],coul,s.c[w]); s.h[w]=np.where(B,h*r,s.h[w]); s.m[w]=np.where(B,m,s.m[w])
    def barre(s,x0,y0,x1,y1,c,h=.7,bord=4,m=1.): s.aire([[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]],c,h,bord,m)
    def ecrit(s,n,fil=.12,graine=3,brut=False):
        R=np.random.default_rng(graine); b=flou(R.normal(0,1,(s.H,s.W)),(.6,2.2),mode='wrap'); b/=b.std(); c=np.clip(s.c*(1+fil*.5*b[...,None]*s.m[...,None]),0,1); h=np.clip(flou(s.h,.6)*(1+(0 if brut else .10)*b),0,1); m=np.clip(flou(s.m,.5),0,1)
        Image.fromarray((c*255).astype('u1')).save(f'{D}/jun-{n}.png'); Image.fromarray((np.stack([h,m,m*0],-1)*255).astype('u1')).save(f'{D}/jun-{n}-rel.png'); print(n,s.W,s.H,round(float(m.mean()),2))
# ---- les dessins
CLE=['########','.......#','.#####.#','.#...#.#','.#.###.#','.#.....#','.#######']       # la grecque : une spirale carrée, chaque clé tient à la suivante par le haut
DEGRE=['........##......','.......####.....','......##..##....','.....##....##...','....##..##..##..','...##..####..##.','..##..######..##','.##..##....##..#','##..##......##..']      # l'escalier qui monte et redescend
def pyramide(n,porte=True):
    """la pyramide à degrés, son escalier et le temple au sommet"""
    W=4*n+7; L=[]; mi=W//2; L+=[''.join('#' if abs(x-mi)<=2 else '.' for x in range(W)),''.join('#' if abs(x-mi)<=1 and x!=mi or abs(x-mi)==2 else '.' for x in range(W))]
    for k in range(n):
        d=3+2*k; L+=[''.join('#' if abs(x-mi)<=d and not(abs(x-mi)<=1 and porte and False) else '.' for x in range(W)),''.join('#' if abs(x-mi)<=d and abs(x-mi)!=2 else '.' for x in range(W))]
    return L
def tapis(L_=520,H_=900):
    """le tapis de selle du jaguar : bleu du camp usé, clefs d'or sur trois côtés entre deux filets, la plante de maïs au milieu"""
    from PIL import ImageDraw
    T=T_(L_,H_,NUIT*1.10); T.m[:]=1; T.h[:]=.22; c=13; bas=['######.','#....#.','#.##.#.','#..#.#.','####.##']; r=[''.join(q) for q in zip(*bas)]      # la clé : elle court le long du bord, couchée en bas, debout sur les côtés
    A=np.zeros((H_,L_),bool); b=26; f=5; W,H=L_,H_
    for d in(b,b+7*c+18):
        A[:H-d,d:d+f]=1; A[:H-d,W-d-f:W-d]=1; A[H-d-f:H-d,d:W-d]=1
    def clef(G,x0,y0):
        for y,l in enumerate(G):
            for x,ch in enumerate(l):
                if ch=='#': A[max(0,y0+y*c):y0+(y+1)*c,x0+x*c:x0+(x+1)*c]=1
    e=b+f+9
    n=(W-2*e)//(7*c); x0=e+((W-2*e)-n*7*c)//2
    for i in range(n): clef(bas,x0+i*7*c,H-e-5*c-12)
    for i in range((H-e-7*c)//(7*c)): y=H-e-5*c-20-(i+1)*7*c; clef(r,e+8,y); clef([l[::-1] for l in r],W-e-5*c-8,y)
    I=Image.fromarray((A*255).astype('u1')); d=ImageDraw.Draw(I); X,Y=W//2,int(H*.735)
    def feuille(x,y,a,l,w):
        P=[]; 
        for s in(1,-1):
            for t in(np.linspace(0,1,14) if s>0 else np.linspace(1,0,14)): q=w*np.sin(pi*t**.75)*s*(1+.35*(int(t*22)%2)); P.append((x+sin(a)*l*t+cos(a)*q,y-cos(a)*l*t+sin(a)*q))
        d.polygon(P,fill=255)
    d.line([(X,Y+46),(X,Y-250)],fill=255,width=7)
    for i,(h,a,l) in enumerate(((20,1.15,92),(60,.98,122),(104,.80,130),(150,.62,118),(196,.42,96))): feuille(X,Y-h,a,l,9); feuille(X,Y-h,-a,l,9)
    feuille(X,Y-215,0,92,10); A=np.asarray(I)>127; q=np.clip(edt(np.pad(A,2))[2:-2,2:-2]/4.5,0,1); T.c=np.where(A[...,None],OR*.88,T.c); T.h=np.where(A,.40+.45*q,T.h); us=flou(np.random.default_rng(5).normal(0,1,(H,W)),14); us/=us.std(); T.c=np.clip(T.c*(1-.16*np.clip(us,0,2)[...,None]),0,1); T.ecrit('tapis',.20)
def grecque(c=14):
    """la bande des ourlets sur le coton écru : la clé rouge, un filet bleu au-dessus, deux filets rouges au-dessous ; se répète en largeur"""
    T=T_(8*c*8,15*c,CREME,rx=True); T.px(['#'],0,0,c,NUIT,repete=True); T.px(CLE,0,3*c,c,ROUGE,repete=True); T.px(['#'],0,12*c,c,ROUGE,repete=True); T.px(['##..'],0,14*c,c,NUIT,repete=True); T.ecrit('grecque')
def grecque_b(c=14):
    """la même, claire sur le bleu du camp, entre deux filets rouges"""
    T=T_(8*c*8,13*c,NUIT,rx=True); T.m[:]=1; T.h[:]=.25; T.px(['#'],0,0,c,ROUGE,repete=True); T.px(CLE,0,3*c,c,CREME*.96,repete=True); T.px(['#'],0,12*c,c,ROUGE,repete=True); T.ecrit('grecque-b')
def grecque_c(c=14):
    """la ceinture : la clé écrue sur le cuir rouge"""
    T=T_(8*c*8,11*c,ROUGE*.72,rx=True); T.m[:]=1; T.h[:]=.3; T.px(CLE,0,2*c,c,CREME*.94,repete=True); [T.px(['#.'],0,y,c//2,OR,repete=True) for y in(4,11*c-4-c//2)]; T.ecrit('grecque-c')
def grecque_n(c=14):
    """la clé noire sur l'écru, aux mollets du colosse"""
    T=T_(8*c*8,13*c,CREME,rx=True); T.m[:]=1; T.h[:]=.3; T.px(['#'],0,0,c,NOIR,repete=True); T.px(CLE,0,3*c,c,NOIR,repete=True); T.px(['#'],0,12*c,c,NOIR,repete=True); T.ecrit('grecque-n')
def degres(c=13):
    """l'escalier rouge et bleu, au bas des robes et des manches ; se répète en largeur"""
    T=T_(16*c*4,15*c,CREME,rx=True); T.px(DEGRE,0,1*c,c,ROUGE,repete=True); T.px(DEGRE[4:6]+DEGRE[4:5],8*c,8*c,c,NUIT,repete=True); T.px(['#'],0,11*c,c,ROUGE,repete=True); T.px(['#'],0,13*c,c,NUIT,repete=True); T.ecrit('degres')
def pagne(W=480,H=1200,c=20):
    """le pan de devant, sur l'étoffe du camp : le cadre d'or, l'escalier qui le traverse, la pyramide au pied"""
    T=T_(W,H); T.px(['#'],0,H-2*c,c,OR,repete=True)
    for x in(c,W-2*c): T.barre(x,0,x+c*.7,H-c,OR)
    for k,y in enumerate((H*.30,H*.44)): T.px(['####........','...####.....','......####..','.........###'][::1 if k==0 else 1],W/2-6*c,y,c,OR); T.px(['##..','.##.','..##'],W/2-2*c if k else W/2+3*c,y-3*c,c,CREME*.9)
    T.px(pyramide(4),W/2-23*c*.75/2,H-2*c-10*c*.75*1.35,int(c*.75),OR); T.px(['#.#.#.#.#.#.#.#.#.#'],2*c,H-14*c,c,OR*.9); T.px(CLE,W/2-8*c*.8/2,H*.14,int(c*.8),OR); T.ecrit('pagne')
def cadre(W=600,H=1100,c=22):
    """le grand pagne du colosse : un double cadre d'or en escalier, la clé au milieu"""
    T=T_(W,H); 
    for e,co in((c,OR),(2.6*c,CREME*.92)): [T.barre(x,0,x+c*.6,H*.62,co) for x in(e,W-e-c*.6)]
    L=['##..................##','.##................##.','..####..........####..','.....##........##.....','......####..####......','.........####.........']; T.px(L,W/2-11*c,H*.62,c,OR); T.px(L[:5]+['.........#..#.........'],W/2-11*c,H*.62+3.2*c,c,CREME*.92); T.px(CLE,W/2-4*c,H*.30,c,OR); T.px(CLE[::-1],W/2-4*c,H*.30+8*c,c,OR); T.px(['###..'],0,H-2*c,c,OR,repete=True); T.ecrit('cadre')
def oiseau(T,x,y,k,s=1):
    """l'oiseau de la jungle, les ailes levées, bleu et rouge"""
    q=lambda P:[(x+s*k*u,y-k*v) for u,v in P]; T.aire([sp(q([(-.55,-.30),(-.20,-.42),(.25,-.30),(.52,.02),(.60,.30),(.52,.46),(.34,.44),(.18,.22),(-.10,.08),(-.40,-.05),(-.55,-.30)]),90)],NUIT,.8,k*.05)
    T.aire([q([(.56,.44),(.88,.36),(.58,.28)])],OR,.8,3); T.aire([sp(q(P),40) for P in([(-.05,.10),(-.35,.55),(-.62,.86),(-.50,.45),(-.28,.05),(-.05,.10)],[(.05,.14),(-.12,.62),(-.26,1.0),(-.02,.66),(.16,.24),(.05,.14)])],NUIT*1.2,.85,k*.04); T.aire([sp(q(P),40) for P in([(-.16,.10),(-.50,.42),(-.86,.58),(-.60,.28),(-.34,.0),(-.16,.10)],[(-.45,-.18),(-.85,-.30),(-1.15,-.22),(-.85,-.44),(-.48,-.34),(-.45,-.18)],[(-.42,-.28),(-.70,-.56),(-1.0,-.66),(-.62,-.70),(-.34,-.40),(-.42,-.28)])],ROUGE,.85,k*.04)
    T.traits([q([(.10,-.34),(.06,-.62)]),q([(-.10,-.38),(-.16,-.66)])],ROUGE,k*.06,h=.8); T.traits([q([(.44,.34)])],CREME,k*.11,h=1.)
def tunique(W=640,H=1100,c=18):
    """le devant de la robe de chasse : l'oiseau, l'escalier rouge ourlé de bleu, la bande du bas"""
    T=T_(W,H,CREME); oiseau(T,W*.52,H*.33,W*.21); L=[''.join('#' if abs(abs(x-14.5)-(2+2*(k//1)))<=1.1 or (k==0 and abs(x-14.5)<4) else '.' for x in range(30)) for k in range(7)]
    T.px(L,W/2-15*c,H*.55,c,ROUGE); T.px(L[:6],W/2-15*c,H*.55+2.6*c,c,NUIT); T.px(['######','.####.','..##..'],W/2-3*c,H*.55+7*c,c,ROUGE); T.barre(0,H-4*c,W,H-3*c,ROUGE); T.px(['##.'],0,H-2*c,c,NUIT,repete=True); T.ecrit('tunique')
def robe(W=560,H=1800,c=16):
    """le panneau de devant de la prêtresse : deux montants rouges, les carrés du camp et leurs pyramides d'or, la grande pyramide au pied"""
    T=T_(W,H,CREME)
    for x in(c,W-3*c): T.barre(x,0,x+c*.7,H*.80,ROUGE); T.px(['##','##','..']*60,x+(c if x<W/2 else -0)*0+c*.9 if x<W/2 else x-c*.6,0,c//2*2,NUIT)
    for y,n in((H*.34,2),(H*.50,3),(H*.655,3)): a=W*.24; T.barre(W/2-a,y,W/2+a,y+H*.125,NUIT,.5,6); q=int(2*a/(4*n+11)); T.px(pyramide(n),W/2-(4*n+7)*q/2,y+H*.125-(2*n+3)*q,q,OR)
    T.px(CLE,W/2-4*c,H*.24,c,ROUGE); T.barre(0,H*.815,W,H*.815+c*.8,ROUGE); q=20; T.px(pyramide(5),W/2-27*q*.8/2,H*.845,int(q*.8),OR); T.barre(0,H-3.2*c,W,H-2.2*c,ROUGE); T.px(['##.'],0,H-1.4*c,c,NUIT,repete=True); T.ecrit('robe')
def plumes_(T,cx,cy,n,a0,a1,l,w,cs,h=.9):
    """un éventail de plumes brodées"""
    for i,a in enumerate(np.linspace(a0,a1,n)):
        co=cs[i%len(cs)]; L_=l*(1-.10*(i%2)); q=lambda P:[(cx+u*cos(a)-v*sin(a),cy+u*sin(a)+v*cos(a)) for u,v in P]; T.aire([sp(q([(0,0),(L_*.35,-w*.6),(L_*.75,-w),(L_*1.,-w*.15),(L_*.98,w*.15),(L_*.75,w),(L_*.35,w*.6),(0,0)]),60)],co,h,w*.7); T.traits([q([(0,0),(L_*.96,0)])],co*.45,w*.22,w*.08,h=.5); T.traits([q([(L_*k,0),(L_*(k+.10),s*w*.75)]) for k in np.arange(.25,.88,.10) for s in(1,-1)],co*.62,w*.09,h=.6)
def natte(W=900,H=1500,c=22):
    """la face du grand bouclier de vannerie : la natte tressée, deux grecques du camp, l'éventail de plumes et la pyramide"""
    T=T_(W,H,PAILLE); y,x=np.mgrid[0:H,0:W]; p=46; u,v=(x+y)/p,(x-y)/p; k=((np.floor(u/1)+np.floor(v/1))%2)>0; f=np.where(k,np.abs(np.modf(v)[0]),np.abs(np.modf(u)[0])); br=np.abs(np.sin(f*pi*4))**.6; ro=np.sin(pi*np.abs(np.modf(np.where(k,u,v))[0]))**.35; T.h=.18+.42*br*ro; T.c=T.c*(.42+.62*(br*ro))[...,None]*np.where(k,1.,.86)[...,None]; T.m[:]=1
    for yy,s in((H*.045,1),(H*.845,1)): T.barre(W*.06,yy,W*.94,yy+H*.115,NUIT,.55,5); T.px([l*5 for l in CLE],W/2-20*c*.86,yy+H*.115/2-3.5*c*.86,int(c*.86),CREME*.95); [T.barre(W*.06,yy+e,W*.94,yy+e+7,ROUGE,.9,3) for e in(2,H*.115-9)]
    plumes_(T,W/2,H*.475,15,pi*1.0,pi*2.0,W*.33,W*.030,(ROUGE*1.1,VERT*1.2)); plumes_(T,W/2,H*.475,9,pi*1.06,pi*1.94,W*.20,W*.026,(VERT*1.3,ROUGE*1.1)); T.traits([[(W/2,H*.475)]],OR,W*.155,h=1.); T.traits([[(W/2,H*.475)]],JADEC,W*.115,h=.9); T.traits([[(W/2,H*.475)]],JADE*.6,W*.035,h=.4)
    n=6; q=int(W*.68/(4*n+7)); y0=H*.835-(2*n+2)*q*1.; P=np.array([[ch!='.' for ch in l] for l in pyramide(n)]); T.px(P,W/2-P.shape[1]*q/2,y0,q,OR*1.0,.85,3); T.px([['#' if abs(i-3)<=1 else '.' for i in range(7)]]*0 or ['###']*(2*n),W/2-1.5*q,y0+2*q,q,NUIT*1.3,.6,2); [T.barre(W/2-1.5*q,y0+(2+k)*q+q*.62,W/2+1.5*q,y0+(3+k)*q,CREME*.8,.9,2) for k in range(2*n)]
    for x0 in(0,W-W*.045): T.barre(x0,0,x0+W*.045,H,PAILLE*.9,.95,18)
    for y0 in(0,H-W*.045): T.barre(0,y0,W,y0+W*.045,PAILLE*.9,.95,18)
    [T.barre(x0+2,yy,x0+W*.045-2,yy+16,PAILLE*.45,1.,6) for x0 in(0,W*.955) for yy in np.arange(30,H-30,64)]; T.ecrit('natte',fil=.06,brut=True)
def jaguar(N=1024):
    """la robe du jaguar : des rosettes noires brisées au cœur roux, des taches pleines entre elles ; se répète dans les deux sens"""
    R=np.random.default_rng(12); T=T_(N,N,np.array([.80,.50,.175]),rx=True,ry=True); P=[]; d2=lambda a,b:min(((a[0]-b[0]+i)**2+(a[1]-b[1]+j)**2)**.5 for i in(-N,0,N) for j in(-N,0,N))
    for r,essais in((88,2600),(50,900)):
        for _ in range(essais):
            p=(R.uniform(0,N),R.uniform(0,N)); k=r*R.uniform(.88,1.12)
            if all(d2(p,q)>k*.55+qk*.55 for q,qk in((z[:2],z[2]) for z in P)): P.append((*p,k))
    b=flou(R.normal(0,1,(N,N)),60,mode='wrap'); b/=b.std(); T.c*=(1+.10*b)[...,None]; T.c[...,2]*=(1+.12*b)
    for x,y,k in P:
        a0=R.uniform(0,2*pi); e=R.uniform(.80,1.); 
        if k>60:
            f=R.uniform(0,6.3,3); ra=lambda a,m:k*.44*m*(1+.10*np.sin(2*a+f[0])+.08*np.sin(3*a+f[1])); a=np.linspace(0,2*pi,60); T.aire([[(x+ra(t,.92)*cos(t),y+e*ra(t,.92)*sin(t)) for t in a]],np.array([.60,.285,.075]),.0,0,0); n=int(R.integers(3,6)); w=[]
            for i in range(n):
                t0=a0+2*pi*(i+R.uniform(-.10,.10))/n; dl=2*pi/n*R.uniform(.62,.86); t=np.linspace(t0,t0+dl,20); g=k*.105*(.55+.9*np.sin(np.linspace(.25,pi-.25,20))); o=[(x+(ra(u,1.)+gg)*cos(u),y+e*(ra(u,1.)+gg)*sin(u)) for u,gg in zip(t,g)]+[(x+(ra(u,1.)-gg*1.1)*cos(u),y+e*(ra(u,1.)-gg*1.1)*sin(u)) for u,gg in zip(t[::-1],g[::-1])]; w.append(sp(o,80))
            T.aire(w,NOIR*1.2,.0,0,0)
            if R.random()<.55: T.traits([[(x+R.uniform(-.1,.1)*k,y+R.uniform(-.1,.1)*k)]],NOIR*1.4,k*.11,h=0,m=0)
        else: T.aire([sp([(x+k*.36*(1+.22*sin(2*t+a0))*cos(t),y+k*.30*(1+.18*sin(3*t+a0))*sin(t)) for t in np.linspace(0,2*pi,9)],50)],NOIR*1.3,.0,0,0)
    f=flou(R.normal(0,1,(N,N)),(5.5,.9),mode='wrap'); f/=f.std(); g=flou(R.normal(0,1,(N,N)),(12,2.2),mode='wrap'); g/=g.std(); T.c=np.clip(flou(T.c,(2.4,1.0,0),mode='wrap')*(1+.13*f+.06*g)[...,None]+.012*np.maximum(f,0)[...,None],0,1); T.h=np.clip(.5+.17*f+.09*g,0,1); T.m[:]=1; T.ecrit('jaguar',fil=0,brut=True)
def spirale(cx,cy,r,s=1,carre=True):
    """la volute carrée des glyphes"""
    L=[]; x=y=0.; pas=r*2; d=[(1,0),(0,1),(-1,0),(0,-1)]; L.append((-r,-r)); 
    for i in range(7): k=pas*(1-(i//2)*.30) if i else pas; k=max(k,r*.2); x,y=L[-1]; dx,dy=d[i%4]; L.append((x+dx*k,y+dy*k))
    return [(cx+s*u,cy+v) for u,v in L]
def glyphes(N=1024):
    """la pierre sculptée : des blocs aux joints creusés, chacun sa volute, son œil ou sa grecque ; se répète dans les deux sens"""
    T=T_(N,N,PIERRE,rx=True,ry=True); R=np.random.default_rng(8); T.h[:]=0; T.m[:]=1; y=0; H_=[212,170,236,190,216]; L_=[]; C_=[]; r_=lambda x0,y0,x1,y1,q:sp([(x0+q,y0),(x1-q,y0),(x1,y0+q),(x1,y1-q),(x1-q,y1),(x0+q,y1),(x0,y1-q),(x0,y0+q),(x0+q,y0)],90)
    for j,h in enumerate(H_):
        x=R.uniform(0,120); fin=x+N; n=int(R.integers(4,6)); ws=R.uniform(.75,1.3,n); ws=ws/ws.sum()*N
        for i,w in enumerate(ws):
            T.aire([r_(x+7,y+7,x+w-7,y+h-7,16)],PIERRE*R.uniform(.90,1.12),.62,13.); cx,cy=x+w/2,y+h/2; r=min(w,h)*.30; g=int(R.integers(0,5)); e=min(w,h)*.052
            if g==0: C_+=[spirale(cx,cy,r,1)]
            elif g==1: C_+=[[(cx+r*q*cos(a),cy+r*q*sin(a)) for a in np.linspace(0,2*pi,60)] for q in(1.,.55)]+[[(cx,cy)]]
            elif g==2: C_+=[spirale(cx,cy,r,-1)]
            elif g==3: C_+=[[(cx-r*1.1,cy-r*.8),(cx+r*1.1,cy-r*.8)],[(cx-r*1.1,cy+r*.8),(cx-r*.4,cy+r*.8),(cx-r*.4,cy),(cx+r*.4,cy),(cx+r*.4,cy+r*.8),(cx+r*1.1,cy+r*.8)]]
            else: C_+=[[(cx-r,cy+r*(q-.0)),(cx+r,cy+r*q)] for q in(-.7,0,.7)]
            x+=w
        y+=h
    G=T_(N,N,PIERRE,rx=True,ry=True)
    for P in C_:
        P=np.array(P,float)
        if len(P)>1 and len(P)<20: P=np.concatenate([np.linspace(a,b,40) for a,b in zip(P[:-1],P[1:])])
        G.traits([P],PIERRE,15 if len(P)>1 else 30,h=1.)
    g=flou(G.m,1.6,mode='wrap'); T.h=T.h*(1-.80*g); T.c=T.c*(1-.42*g[...,None])
    b=flou(R.normal(0,1,(N,N)),2.2,mode='wrap'); b/=b.std(); d=flou(R.normal(0,1,(N,N)),26,mode='wrap'); d/=d.std(); T.h=flou(T.h,2.6,mode='wrap'); T.h=np.clip(T.h*(1+.05*d)+.045*b,0,1); T.c=np.clip(T.c*(1+.07*b+.10*d)[...,None]*(.45+.85*np.clip(T.h/.6,0,1))[...,None],0,1); mo=np.clip((d*.5+.7-T.h*1.9),0,1)[...,None]*.55; T.c=T.c*(1-mo)+np.array([.16,.19,.075])*mo; T.ecrit('glyphes',fil=0,brut=True)
def mosaique(W=1024,H=384):
    """le grand col de mosaïque : trois rangs de tesselles de jade, d'or et de corail ; se répète en largeur"""
    T=T_(W,H,OR*.30,rx=True); R=np.random.default_rng(5); T.m[:]=1; y=8
    for j,(h,n,cs) in enumerate(((54,32,(OR,OR*.92)),(92,16,(JADE,JADEC,JADE*.8,JADEC*.8)),(34,40,(OR,)),(92,20,(JADEC,JADE,ROUGE,JADE)),(54,32,(ROUGE,ROUGE*.8)))):
        for i in range(n): w=W/n; T.aire([sp([(i*w+5,y+3),(i*w+w-5,y+3),(i*w+w-3,y+h/2),(i*w+w-5,y+h-3),(i*w+5,y+h-3),(i*w+3,y+h/2),(i*w+5,y+3)],40)],np.clip(cs[i%len(cs)]*R.uniform(.80,1.22),0,1),.85,7.)
        y+=h+4
    T.ecrit('mosaique',fil=.03,brut=True)
def tatouage(W=1024,H=512,c=16):
    """la peinture noire du colosse : de grandes clés et des barres, autour du bras ou de la cuisse ; se répète en largeur"""
    T=T_(W,H,NOIR,rx=True); k=2*c; n=W//(8*k); T.px([l for l in CLE],0,4*c,k,NOIR,repete=True); T.px(['#'],0,0,k,NOIR,repete=True); T.px(['#'],0,H-2*k,k,NOIR,repete=True); T.px(['####..##'],0,H-4*k,k,NOIR,repete=True); T.m*=1; T.ecrit('tatouage',fil=0,brut=True)
def pagne_c(W=520,H=1135):
    """le grand pagne du colosse : bleu du camp, deux cadres d'or en escalier l'un dans l'autre, les crans du bord, un rang de glyphes au bas"""
    from PIL import ImageDraw
    T=T_(W,H,NUIT*1.10); T.m[:]=1; T.h[:]=.22; k=1.745; P=lambda s:[((float(a)-757)*k,(float(b)+39)*k) for a,b in(q.split(',') for q in s.split())]; mi=lambda L:[(W-x,y) for x,y in L]; I=Image.new('L',(W,H),0); d=ImageDraw.Draw(I)
    def trait(L,w):
        for (a,b),(c,e) in zip(L[:-1],L[1:]): w2=w/2; d.rectangle([min(a,c)-w2,min(b,e)-w2,max(a,c)+w2,max(b,e)+w2],fill=255)
    for L in(P('778,-60 778,366 806,366 806,430 851,430 851,476 907,476'),P('831,-60 831,320 871,320 871,366 907,366')): trait(L,20); trait(mi(L),20)
    for y in(45,152,268):
        for L in(P(f'778,{y} 800,{y}'),): trait(L,24); trait(mi(L),24)
    trait(P('907,366 907,410'),52)
    A=np.asarray(I)>127; q=np.clip(edt(np.pad(A,2))[2:-2,2:-2]/6,0,1); T.c=np.where(A[...,None],OR*.90,T.c); T.h=np.where(A,.42+.45*q,T.h); c=8; G=CLE; y0=int((562+39)*k); T.px(['#'],0,y0-c*3,c,OR*.8,repete=True); T.px(G,0,y0-c,c,OR*.9,repete=True); T.px(['#'],0,y0+c*7,c,OR*.8,repete=True)
    us=flou(np.random.default_rng(5).normal(0,1,(H,W)),14); us/=us.std(); T.c=np.clip(T.c*(1-.16*np.clip(us,0,2)[...,None]),0,1); T.ecrit('pagne-c',.20)
LIN=np.array([.665,.605,.505]); BLEUV=np.array([.095,.165,.440]); ROUGEV=np.array([.500,.085,.070])
def _use(T,f=.16,g=5):
    us=flou(np.random.default_rng(g).normal(0,1,(T.H,T.W)),14); us/=us.std(); fi=flou(np.random.default_rng(g+1).normal(0,1,(T.H,T.W)),1.6); fi/=fi.std(); T.c=np.clip(T.c*(1-f*np.clip(us,0,2)[...,None])*(1+.055*fi[...,None]),0,1)
def _rects(T,L,c,k=1.,ox=0,oy=0,h=.78,bord=6):
    """des rectangles pris sur l'image, réunis en un seul dessin"""
    from PIL import ImageDraw
    I=Image.new('L',(T.W,T.H),0); d=ImageDraw.Draw(I); [d.rectangle([(x0-ox)*k,(y0-oy)*k,(x1-ox)*k,(y1-oy)*k],fill=255) for x0,y0,x1,y1 in L]; A=np.asarray(I)>127; q=np.clip(edt(np.pad(A,2))[2:-2,2:-2]/bord,0,1); T.c=np.where(A[...,None],c,T.c); T.h=np.where(A,.40+(h-.40)*q,T.h); T.m=np.where(A,1.,T.m)
def _trait(T,P,l,c,ferme=False,h=.78):
    """un trait à angles droits qui passe par les points P"""
    P=P+P[:1] if ferme else P; e=l/2; _rects(T,[(min(a,x)-e,min(b,y)-e,max(a,x)+e,max(b,y)+e) for (a,b),(x,y) in zip(P[:-1],P[1:])],c,h=h,bord=l*.42)
def pagne_l(W=480,H=1158):
    """le pagne du lancier : bleu du camp, le filet d'or au bord, les deux grands escaliers d'or qui le traversent"""
    T=T_(W,H,BLEUV); T.m[:]=1; T.h[:]=.25; k=1.212; q=dict(k=k,ox=372,oy=40)
    _rects(T,[(402,20,414,700),(402,782,414,830),(722,20,734,470),(722,570,734,640),(728,740,740,782),(735,822,747,945),(402,935,747,946)],OR*.86,**q,bord=4)
    _rects(T,[(400,698,462,782),(400,698,565,724),(453,636,565,722),(535,546,580,722),(535,546,662,620),(622,470,664,620),(622,470,728,524),(690,500,728,530)],OR*.90,**q); _rects(T,[(398,856,428,948),(398,912,548,948),(502,793,548,948),(502,793,664,870),(615,698,664,870),(615,698,742,738),(692,648,742,738),(600,658,700,672)],OR*.90,**q)
    R=np.random.default_rng(4); g=flou(R.normal(0,1,(H,W)),3.); g/=g.std(); o=(np.abs(T.c-OR*.90).sum(2)<.02)&(g>2.05); T.c=np.where(o[...,None],BLEUV*.8,T.c); _use(T); T.ecrit('pagne-l',.30)
def pagne_g(W=480,H=1330):
    """le pagne du guerrier-jaguar : bleu du camp, de part et d'autre la clé d'or qui court entre deux filets, au bas l'escalier d'or renversé dans son cadre"""
    B_=BLEUV*[.92,.88,.70]; T=T_(W,H,B_); T.m[:]=1; T.h[:]=.25; k=1.714; q=dict(k=k,ox=632,oy=505); g=OR*.86; R=[]
    for m in(lambda x:x,lambda x:1544-x):
        b=lambda x0,y0,x1,y1:R.append((min(m(x0),m(x1)),y0,max(m(x0),m(x1)),y1)); b(643,505,648,1150)
        for y in range(505,1065,62): b(656,y+4,663,y+46); b(656,y+40,682,y+46); b(675,y+18,682,y+46); b(669,y+18,682,y+24); b(675,y+52,682,y+62)
        b(643,1070,737,1096); b(712,1090,737,1148); b(712,1128,772,1148); b(643,1150,676,1262); b(676,1228,772,1262); b(692,1202,708,1216)
    R.append((744,1140,800,1204)); _rects(T,R,g,**q,bord=3)
    n=np.random.default_rng(5); a=flou(n.normal(0,1,(H,W)),2.6); a/=a.std(); o=(np.abs(T.c-g).sum(2)<.02)&(a>2.0); T.c=np.where(o[...,None],B_*.8,T.c)
    for x in range(20,W,44): T.aire([[(x-7,H-14),(x+7,H-14),(x,H-34)]],B_*.9,.35,2,1.)
    _use(T,.14,6); T.ecrit('pagne-g',.30)
def _signes(T,x,y0,y1,pas,l,c,k,ox,oy,graine=3):
    """une colonne de petits signes tissés : crochets, carrés percés, doubles traits"""
    R=np.random.default_rng(graine); M=[[(0,0,1,.24),(0,0,.32,1),(0,.76,1,1),(.68,.5,1,1)],[(0,0,.42,1),(.58,0,1,1),(0,.4,1,.6)],[(0,0,1,.3),(.6,0,1,1),(.1,.7,1,1)],[(.1,0,.9,.42),(.1,.58,.9,1)],[(0,0,1,.26),(.36,0,.66,1),(0,.74,1,1)],[(0,.1,.44,1),(.44,0,1,.4),(.7,.4,1,.9)]]; L=[]; y=y0
    while y+pas<=y1: m=M[R.integers(len(M))]; h=pas*.74; L+=[(x+a*l,y+b*h,x+d*l,y+e*h) for a,b,d,e in m]; y+=pas
    _rects(T,L,c,k,ox,oy,bord=3)
def panneau_p(W=585,H=2062):
    """le devant de la robe de la prêtresse : deux bords rouges, leurs signes, deux galons d'or, le champ bleu du camp en escalier et ses deux temples d'or"""
    T=T_(W,H,CREME*[.96,.95,.95]); q=dict(k=1.5,ox=100,oy=80); r,g,b=ROUGE*1.02,OR*.90,BLEUV*[1.,.95,.86]
    _rects(T,[(100,80,120,1455),(470,80,490,1455),(100,1436,490,1455)],r,**q,bord=5); _signes(T,132,92,1430,41,30,r,1.5,100,80,3); _signes(T,430,92,1430,41,30,r,1.5,100,80,7)
    _rects(T,[(172,80,188,1428),(404,80,420,1428),(172,1414,420,1428)],g,**q,bord=5); _rects(T,[(200,805,232,1412),(336,805,392,1412),(200,856,262,1412),(308,856,392,1412),(200,900,392,1412),(360,805,392,1412)],b,**q,h=.5,bord=5)
    _rects(T,[(262,1020,314,1052),(240,1057,342,1086),(218,1091,362,1114),(205,1119,281,1216),(307,1119,386,1216),(272,1280,326,1312),(246,1317,354,1350),(224,1355,288,1384),(310,1355,374,1384),(202,1389,288,1412),(310,1389,392,1412)],g,**q,h=.9,bord=7); _rects(T,[(270,1034,276,1046),(286,1034,292,1046),(301,1034,307,1046),(212,1150,276,1154),(312,1150,380,1154),(212,1184,276,1188),(312,1184,380,1188),(280,1294,286,1306),(296,1294,302,1306),(312,1294,318,1306)],g*.42,**q,h=.3,bord=2)
    _use(T,.06,6); return T
def socle_p(W=690,H=600):
    """le bas du panneau : la grande pyramide d'or et son escalier, un gradin rouge et bleu à chaque coin, la barre rouge au-dessus de la frange"""
    T=T_(W,H,CREME*[.96,.95,.95]); q=dict(k=1.5,ox=85,oy=1460); r,g,b=ROUGE*1.02,OR*.90,BLEUV; m=lambda L:L+[(630-c,y0,630-a,y1) for a,y0,c,y1 in L]
    _rects(T,m([(100,1466,112,1600),(196,1466,210,1534),(148,1520,210,1534),(148,1520,162,1600),(100,1586,162,1600)]),r,**q,bord=4); _rects(T,m([(126,1488,184,1506),(126,1488,140,1570)]),b,**q,bord=4)
    _rects(T,[(262,1530,368,1578),(222,1583,408,1622),(190,1627,440,1678),(158,1683,472,1718),(132,1723,498,1768)],g,**q,h=.95,bord=8); _rects(T,[(200,1645,290,1649),(345,1645,430,1649),(180,1700,285,1703),(350,1700,452,1703),(150,1744,280,1747),(355,1744,480,1747),(278,1545,288,1564),(302,1545,328,1564),(342,1545,352,1564)],g*.42,**q,h=.3,bord=2)
    for s in(1,-1): _rects(T,[(315+s*(20+i*6.0)-3,1583+i*31,315+s*(20+i*6.0)+3,1614+i*31) for i in range(6)],r*.8,**q,h=.4,bord=2)
    _rects(T,[(97,1782,533,1804)],r,**q,bord=5); _use(T,.06,8); return T
def robe_p():
    """tout le devant d'un seul tenant : le panneau, puis son socle ; la limite est à SOCLE_P du bas"""
    a,b=panneau_p(),socle_p(); from scipy.ndimage import zoom; k=b.W/a.W; h=int(round(a.H*k)); T=T_(b.W,h+b.H,CREME); z=lambda q:np.stack([zoom(q[...,i],(h/a.H,b.W/a.W),order=1) for i in range(q.shape[2])],-1) if q.ndim==3 else zoom(q,(h/a.H,b.W/a.W),order=1)
    T.c[:h],T.h[:h],T.m[:h]=z(a.c),z(a.h),z(a.m); T.c[h:],T.h[h:],T.m[h:]=b.c,b.h,b.m; T.ecrit('robe-p',.26); print('socle :',round(b.H/T.H,4))
def ourlet_p(c=12):
    """l'ourlet de la robe : la grecque rouge en créneaux, l'arche bleue dans chacun, un filet rouge au-dessous ; se répète en largeur"""
    B_=CREME*[.96,.95,.95]; T=T_(20*c*6,17*c,B_,rx=True); R=['..############......','..############......','..##........##......'[:19]+'.','..##........##......','..##........##......','..##........##......','..##........##......','..##........##......','####........########','####........########']
    R=[(l+'.'*20)[:20] for l in R]; R[2:8]=['..##.......###......'[:12]+'##......' if 0 else '..##........##......' for _ in range(6)]; R[0]=R[1]='..############......'; R[8]=R[9]='####........########'
    N=['....................','....................','....................','.....######.........','.....######....###..'[:20],'.....##..##....####.','.....##..##....#.##.','.....##..##.........','.....##..##.........','.....##..##.........']
    T.px(R,0,c,c,ROUGE*1.02,repete=True); T.px(N,0,c,c,BLEUV,repete=True); T.px(['#'],0,int(12.4*c),c,ROUGE*1.02,repete=True); _use(T,.05,9); T.ecrit('ourlet-p',.26)
def galon_p(c=12):
    """le bord des manches et du manteau : entre deux filets rouges, des carreaux bleus et des signes rouges ; se répète en largeur"""
    T=T_(24*c*5,9*c,CREME*[.96,.95,.95],rx=True); T.px(['#'],0,c,int(c*1.4),ROUGE*1.02,repete=True); T.px(['.###.##..####.#..###.##..','.#.#.##..#..#.##.#...##..','.###.##..##.#.##.###.##..'][0:3],0,int(3.1*c),c,BLEUV,repete=True); T.px(['....................##..'],0,int(3.1*c),c,ROUGE,repete=True); T.px(['#'],0,int(6.8*c),c,ROUGE*1.02,repete=True); T.ecrit('galon-p',.26)
def jupe_l(c=12):
    """la jupe du lancier : le grand escalier rouge, son écho bleu, la ligne du bas ; se répète en largeur"""
    W,H=c*36*2,c*34; T=T_(W,H,LIN,rx=True); T.m[:]=0; T.h[:]=.3
    for o in(-36,0,36,72):
        f=lambda L:[((x+o)*c,y*c) for x,y in L]; _trait(T,f([(-2,29),(4,29),(4,22),(9,22),(9,15),(14,15),(14,8),(22,8),(22,15),(27,15),(27,22),(32,22),(32,29),(35,29)]),c*1.9,ROUGEV); _trait(T,f([(9,29),(9,26.5),(13,26.5),(13,19.5),(23,19.5),(23,26.5),(27,26.5),(27,29)]),c*1.15,BLEUV); _trait(T,f([(16.5,12.5),(19.5,12.5)]),c*1.3,BLEUV); _trait(T,f([(15.5,3.5),(20.5,3.5)]),c*1.3,ROUGEV)
    _trait(T,[(-c,32.6*c),(W+c,32.6*c)],c*1.3,ROUGEV); T.ecrit('jupe-l',.30)
def _libre(T,P,l,c,h=.80,plein=False,k=1.,ox=0,oy=0):
    """un trait souple (ou une tache) brodé : points pris sur l'image"""
    from PIL import ImageDraw
    z=3; I=Image.new('L',(T.W*z,T.H*z),0); d=ImageDraw.Draw(I); Q=[((x-ox)*k*z,(y-oy)*k*z) for x,y in P]
    if plein: d.polygon(Q,fill=255)
    else: d.line(Q,fill=255,width=int(l*k*z),joint='curve'); [d.ellipse([x-l*k*z/2,y-l*k*z/2,x+l*k*z/2,y+l*k*z/2],fill=255) for x,y in(Q[0],Q[-1])]
    A=np.asarray(I.resize((T.W,T.H),3))>127; q=np.clip(edt(np.pad(A,2))[2:-2,2:-2]/5,0,1); T.c=np.where(A[...,None],c,T.c); T.h=np.where(A,.40+(h-.40)*q,T.h); T.m=np.where(A,1.,T.m)
def tablier_c(W=680,H=1476):
    """le panneau de devant de la chasseresse : l'oiseau, puis le grand médaillon à degrés, calqués sur l'image"""
    T=T_(W,H,LIN); T.m[:]=1; T.h[:]=.3; q=dict(k=2.4,ox=1220,oy=485); L=lambda s:_l(s); B=BLEUV*.95; Ro=ROUGEV
    for s,l,c in(('1348,672 1300,640 1254,634',7,Ro),('1342,662 1296,632 1256,612',7,B),('1346,652 1306,614 1272,596',7,Ro),('1350,646 1318,612 1292,592',7,B),('1334,676 1290,660 1250,656',7,B),('1326,686 1288,680 1260,682',7,Ro),('1322,704 1284,722 1250,744',7,B),('1324,708 1290,738 1258,766',7,Ro),('1328,712 1302,742 1278,770',7,B),('1334,714 1316,744 1296,768',7,Ro),('1334,708 1331,764',7,Ro),('1352,704 1352,764',7,B),('1312,767 1340,767',6,Ro),('1342,767 1366,767',6,Ro),('1402,632 1432,632',7,Ro),('1396,656 1430,656',7,Ro)): _libre(T,L(s),l,c,**q)
    _libre(T,L('1306,708 1322,680 1346,656 1368,640 1376,624 1392,618 1406,626 1408,642 1396,658 1388,680 1366,700 1336,716'),0,B,plein=True,**q); _libre(T,L('1318,702 1332,682 1352,664 1376,656 1380,676 1360,694 1334,708'),0,Ro,plein=True,**q)
    for s in('1330,700 1346,676','1344,700 1358,672','1356,694 1370,668'): _libre(T,L(s),3.4,OR*.9,**q)
    _libre(T,L('1390,630 1394,634'),6,CREME,**q)
    f=lambda s:[((x-1220)*2.4,(y-485)*2.4) for x,y in L(s)]; _trait(T,f('1250,1050 1250,946 1302,946 1302,886 1330,886 1330,826 1368,826 1368,886 1424,886 1424,946 1480,946 1480,1050'),27,Ro,True); _trait(T,f('1272,1026 1272,968 1324,968 1324,908 1402,908 1402,968 1458,968 1458,1026'),11,B)
    for s in('1349,842 1349,874','1230,962 1230,1036','1498,962 1498,1036','1268,908 1268,926 1284,926','1460,908 1460,926 1446,926'): _trait(T,f(s),14,B)
    for x in range(1240,1500,13): _trait(T,f(f'{x},1068 {x+6},1068'),11,B)
    _trait(T,f('1212,1087 1512,1087'),11,Ro); [_trait(T,f(f'{x},470 {x},1100'),9,c) for x,c in((1226,Ro),(1500,Ro))]; T.c=np.clip(T.c*1.03,0,1); T.ecrit('tablier-c',.10)
def haut_c(W=1040,H=760):
    """la broderie de la poitrine, à plat devant : le grand degré rouge au-dessus de l'écharpe, les deux crochets sous l'encolure ; 1040 points pour .40 m"""
    T=T_(W,H,LIN); T.m[:]=0; T.h[:]=.3; Ro=ROUGEV; B=BLEUV*.95; m=lambda P:[(W-x,y) for x,y in P]; c=W/2
    _trait(T,[(c-292,H-20),(c-292,H-150),(c-220,H-150),(c-220,H-272),(c-108,H-272),(c-108,H-366),(c+108,H-366),(c+108,H-272),(c+220,H-272),(c+220,H-150),(c+292,H-150),(c+292,H-20)],34,Ro)
    for P in([(c-196,H-60),(c-196,H-118),(c-148,H-118)],[(c-176,H-226),(c-130,H-226),(c-130,H-196)],[(c-60,H-318),(c-60,H-226),(c,H-226)]): _trait(T,P,20,B); _trait(T,m(P),20,B)
    for P,l,k in(([(c-150,120),(c-222,120),(c-222,210),(c-318,210),(c-318,60),(c-392,60),(c-392,150)],28,Ro),([(c-190,60),(c-268,60),(c-268,150)],20,B),([(c-352,110),(c-352,196)],16,B)): _trait(T,P,l,k); _trait(T,m(P),l,k)
    T.ecrit('haut-c',.20)
def manche_c(c=12):
    """le bas des manches : le crochet rouge et bleu, puis les galons ; deux motifs au tour"""
    W,H=c*40*2,c*26; T=T_(W,H,LIN,rx=True); T.m[:]=0; T.h[:]=.3
    for o in(0,40):
        f=lambda L:[((x+o)*c,y*c) for x,y in L]; _trait(T,f([(12,13),(12,3),(26,3),(26,13),(19,13),(19,8)]),c*2.1,ROUGEV); _trait(T,f([(15.4,13),(15.4,6),(22.4,6),(22.4,9.5)]),c*1.2,BLEUV)
        for i in range(10): _trait(T,f([(i*4+.6,20.4),(i*4+2.4,20.4)]),c*1.3,LIN*1.04)
    A=T.c.copy(); _trait(T,[(-c,20.4*c),(W+c,20.4*c)],c*3.6,ROUGEV)
    for o in range(20): _trait(T,[((o*4+.9)*c,19.4*c),((o*4+.9)*c,21.2*c),((o*4+2.5)*c,21.2*c)],c*.75,LIN*1.05,h=.85)
    _trait(T,[(-c,16.6*c),(W+c,16.6*c)],c*1.2,BLEUV); _trait(T,[(-c,24.2*c),(W+c,24.2*c)],c*2.,BLEUV); T.ecrit('manche-c',.30)
def jupe_c(c=12):
    """le bas de la jupe : un degré rouge doublé de bleu, un galon de tirets, la ligne rouge"""
    W,H=c*30*2,c*24; T=T_(W,H,LIN,rx=True); T.m[:]=0; T.h[:]=.3
    for o in(-30,0,30,60):
        f=lambda L:[((x+o)*c,y*c) for x,y in L]; _trait(T,f([(-2,13),(5,13),(5,6),(11,6),(11,1.6),(19,1.6),(19,6),(25,6),(25,13),(29,13)]),c*1.8,ROUGEV); _trait(T,f([(9,13),(9,9.6),(14,9.6),(14,5),(16,5),(16,9.6),(21,9.6),(21,13)]),c*1.1,BLEUV)
    for i in range(30): _trait(T,[((i*2+.4)*c,17*c),((i*2+1.2)*c,17*c)],c*1.3,BLEUV)
    _trait(T,[(-c,20.6*c),(W+c,20.6*c)],c*1.8,ROUGEV); _trait(T,[(-c,23.2*c),(W+c,23.2*c)],c*.9,BLEUV); T.ecrit('jupe-c',.30)
def jupe_u(c=12):
    """le bas de la tunique de la cueilleuse : la large grecque bleue, ses crochets, deux lignes au-dessous"""
    W,H=c*24*3,c*22; T=T_(W,H,LIN,rx=True); T.m[:]=0; T.h[:]=.3
    for o in range(-24,24*4,24): f=lambda L:[((x+o)*c,y*c) for x,y in L]; _trait(T,f([(-1,15),(5,15),(5,3.2),(17,3.2),(17,9.6),(11.6,9.6)]),c*3.1,BLEUV)
    _trait(T,[(-c,16.0*c),(W+c,16.0*c)],c*2.6,BLEUV); _trait(T,[(-c,20.0*c),(W+c,20.0*c)],c*1.1,BLEUV); T.ecrit('jupe-u',.30)
def manche_u(c=12):
    """le bord des manches de la cueilleuse : une bande bleue, des crochets écrus"""
    W,H=c*22*4,c*12; T=T_(W,H,BLEUV,rx=True); T.m[:]=1; T.h[:]=.55
    for o in range(4): f=lambda L:[((x+o*22)*c,y*c) for x,y in L]; _trait(T,f([(3,9.6),(3,3.4),(10,3.4),(10,6.8),(6.8,6.8)]),c*1.5,LIN*1.02,h=.85); _trait(T,f([(13,9.6),(19,9.6),(19,5.8)]),c*1.4,LIN*1.02,h=.85)
    T.ecrit('manche-u',.30)
def echarpe_u(W=360,H=1500):
    """les bouts de l'écharpe : le bleu du camp, tissé ; vers le bas, une grecque d'or entre deux filets"""
    T=T_(W,H,BLEUV); T.m[:]=.6; T.h[:]=.35; y=np.arange(H)[:,None]; x=np.arange(W)[None]; T.c=T.c*(1+.10*np.sin(y*2*pi/11)[...,None]*np.sin(x*2*pi/9)[...,None])
    for x0 in(16,W-16): _trait(T,[(x0,-9),(x0,H+9)],7,BLEUV*.62,h=.5)
    b=H-250; o_=OR*[.98,.92,.86]
    for i in range(3):
        q=lambda L:[(28+(i*102)+a*10.2,b+k*11) for a,k in L]; _trait(T,q([(0,1),(0,15),(4.2,15),(4.2,5)]),13,o_); _trait(T,q([(4.2,5),(8.6,5),(8.6,15)]),13,o_)
    _trait(T,[(18,H-46),(W-18,H-46)],14,o_); _trait(T,[(18,H-20),(W-18,H-20)],8,o_); T.ecrit('echarpe-u',.18)
TAN=np.array([.715,.585,.400])
def mante_t(W=640,H=352):
    """le bas de la cape courte du lanceur (2133 points au mètre) : la lisière écrue, les degrés et les crochets, et plus haut la bande aux petits signes"""
    T=T_(W,H,BLEUV,rx=True); T.m[:]=.4; T.h[:]=.3; _trait(T,[(-9,H-28),(W+9,H-28)],22,TAN); o_=TAN*[.97,.93,.88]
    for i in range(3):
        x=i*W/3+8; q=lambda L:[(x+a,H-52-b) for a,b in L]
        if i%2==0: [_trait(T,q(L),19,o_) for L in([(8,12),(96,12),(96,66),(150,66)],[(40,44),(40,92),(8,92)])]
        else: [_trait(T,q(L),19,o_) for L in([(10,10),(10,82),(84,82),(84,38),(52,38)],[(122,10),(122,60),(176,60)])]
    _trait(T,[(-9,70),(W+9,70)],34,TAN); R=np.random.default_rng(4); x=10
    while x<W-26: w=int(R.integers(6,15)); T.barre(x,61,x+w,80,BLEUV*.45,.3,2); x+=w+int(R.integers(12,24))
    _trait(T,[(-9,40),(W+9,40)],6,TAN*.8); T.ecrit('mante-t',.24)
def cape_t(W=1100,H=1300):
    """la grande cape : bleu du camp ; au bas une haute grecque écrue entre deux filets, un filet le long des côtés, deux signes plus haut"""
    T=T_(W,H,BLEUV*.92); T.m[:]=.4; T.h[:]=.3; y0=H-300; g=TAN*[.95,.90,.80]
    for y,l in((H-26,22),(H-62,9),(y0-26,9)): _trait(T,[(-9,y),(W+9,y)],l,g)
    for i in range(5):
        x=i*204+46; q=lambda L:[(x+a,y0+b) for a,b in L]; _trait(T,q([(0,196),(66,196),(66,14),(178,14),(178,148),(118,148),(118,82)]),27,g)
    for x in(22,W-22): _trait(T,[(x,-9),(x,H+9)],14,g)
    for y in(300,620):
        for x in(90,W-90): s=1 if x<W/2 else -1; _trait(T,[(x,y+110),(x,y),(x+s*96,y),(x+s*96,y+68),(x+s*46,y+68)],20,g)
    T.ecrit('cape-t',.26)
def pagne_t(W=400,H=1060):
    """le pan de devant du lanceur : cadre écru, filet, et sur le bleu du camp les grandes clés qui se répondent"""
    T=T_(W,H,TAN*[1.06,1.10,1.16]); T.m[:]=.2; T.h[:]=.45; T.barre(52,-20,W-52,H-60,BLEUV,.30,3,.6); g=TAN*[1.0,.98,.94]; [_trait(T,[(x,-9),(x,H-60)],6,TAN*.45,h=.2) for x in(26,W-26)]
    L=[[(110,60),(230,60),(230,150),(290,150)],[(110,60),(110,170),(170,170)],[(110,250),(290,250),(290,340),(190,340),(190,410),(110,410)],[(290,410),(290,470)],[(110,490),(110,580),(230,580),(230,520)],[(60,640),(W-60,640)],[(110,720),(110,900),(290,900),(290,820),(200,820),(200,720),(290,720)],[(110,960),(290,960)]]
    [_trait(T,p,30 if i!=5 else 16,g) for i,p in enumerate(L)]; T.ecrit('pagne-t',.26)
def _peint(nom,W,H,L,flouter=1.6):
    """des traits de peinture, noirs sur rien : [(points, largeur)] ; le bord bave un peu"""
    from PIL import ImageDraw
    I=Image.new('L',(W*2,H*2),0); d=ImageDraw.Draw(I)
    for P,w in L:
        P=[(x*2,y*2) for x,y in P]; d.line(P,fill=255,width=int(w*2),joint='curve'); [d.rectangle([x-w,y-w,x+w,y+w],fill=255) for x,y in P[1:-1]]
    a=np.asarray(I.resize((W,H),3),float)/255; R=np.random.default_rng(2); b=flou(R.normal(0,1,(H,W)),3); b/=b.std(); a=np.clip((flou(a,flouter)+.10*b*(a>.02)-.5)*3+.5,0,1); T=T_(W,H,NOIR); T.c[:]=NOIR; Image.fromarray((np.tile(NOIR,(H,W,1))*255).astype('u1')).save(f'{D}/jun-{nom}.png'); Image.fromarray((np.stack([a,a,a*0],-1)*255).astype('u1')).save(f'{D}/jun-{nom}-rel.png'); print(nom,W,H,round(float(a.mean()),3))
_l=lambda s:[tuple(map(float,q.split(','))) for q in s.split()]
def peinture_torse():
    """la peinture de la poitrine et des flancs, à plat devant : cadre de 600 x 480 points de l'image, x 571..1171, y 440..920"""
    L=[('655,650 655,530 805,530',24),('700,470 712,505',26),('700,606 700,574 748,574 748,600',11),('668,656 596,670 596,745',20),('575,786 628,772',20),('588,712 690,698 690,865 636,865',22),('652,734 652,832',18),('1000,536 1112,548 1126,640',22),('1062,474 1080,506',24),('1068,606 1068,580 1112,580',11),('1094,866 1098,694 1132,704',20),('1108,662 1150,672 1146,760',18)]
    _peint('peinture-torse',600,480,[([(x-571,y-440) for x,y in _l(s)],w) for s,w in L])
def peinture_bras():
    """la peinture du haut des bras, enroulée : 0..512 le tour (256 : devant), 0..512 de l'épaule au coude"""
    _peint('peinture-bras',512,512,[(_l(s),w) for s,w in(('40,200 470,150',34),('150,250 330,230 330,330',30),('70,250 70,345 190,345',26),('400,215 400,330',26),('440,330 505,330',24))])
def peinture_cuisse():
    """la peinture des cuisses, enroulée : 0..512 le tour (256 : devant), 0..512 du haut au genou"""
    _peint('peinture-cuisse',512,512,[(_l(s),w) for s,w in(('330,20 330,230 250,230',30),('180,20 180,215 90,205',30),('180,130 330,130',26),('60,285 300,290 275,400 60,380',28),('150,345 60,335',24),('395,60 395,260 470,260',28),('360,330 500,330 500,420 400,420',26),('90,440 90,500',18),('20,60 20,200 -20,200',24))])
def peinture_visage():
    """les traits de guerre du front et des joues : cadre de 240 x 260 points de l'image du haut, x 737..977, y 80..340"""
    L=[('806,98 812,122',4),('840,92 846,128',5),('872,92 868,126',5),('900,98 892,122',4),('800,130 914,124',4),('764,186 806,196',3.5),('762,200 808,212',3.5),('770,216 800,228',3),('908,192 936,184',3.5),('904,208 938,198',3.5),('910,226 934,214',3),('772,226 780,262',5),('932,222 926,258',5),('838,268 836,290',4),('852,270 852,294',4),('866,268 868,290',4)]
    _peint('peinture-visage',480,520,[([((x-737)*2,(y-80)*2) for x,y in _l(s)],w*2) for s,w in L],1.2)
def carquois(W=1024,H=1024,c=16):
    """le cuir rouge du carquois : deux clés écrues et, entre elles, trois rangs de glyphes vert et or"""
    T=T_(W,H,ROUGE*.68,rx=True); T.m[:]=1; T.h[:]=.30; R=np.random.default_rng(3)
    for y in(2*c,H-11*c): T.barre(0,y-c*.6,W,y+7.6*c,NUIT*.9,.4,0); T.px(CLE,0,y,c,CREME*.95,repete=True); [T.barre(0,q,W,q+8,OR,.9,3) for q in(y-c*.9,y+7.6*c)]
    for j in range(3):
        for i in range(8):
            x,y=(i+.5)*W/8+(j%2)*W/16,H*.27+(j+.5)*H*.155; r=44; co=(JADEC,OR,CREME)[(i+j)%3]; T.traits([np.concatenate([np.linspace(a,b,26) for a,b in zip(*(lambda P:(P[:-1],P[1:]))(np.array(spirale(x,y,r,1 if (i+j)%2 else -1))))])],co*.95,13,h=.9)
    T.ecrit('carquois',fil=.05,brut=True)
# ---- les engins de siège : la natte de palme en chevrons, la tenture du camp à la pyramide d'or, la bande à grecques (les trois se répètent)
def natte_e(N=640):
    """la natte dorée tressée en chevrons : des brins couchés dans un sens puis dans l'autre, un creux sombre entre eux"""
    T=T_(N,N,PAILLE,rx=True,ry=True); y,x=np.mgrid[0:N,0:N].astype(float); b=20; n=4; u,v=(x+y)/b,(x-y)/b; q=N/b; i,j=np.floor(u),np.floor(v); k=((i+j)%(2*n))<n; f=np.where(k,v-j,u-i); l=np.where(k,((i+j)%(2*n)+(u-i))/n,(((i+j)%(2*n))-n+(v-j))/n); br=np.sin(pi*f)**.55; bo=np.clip(np.sin(pi*np.clip(l,0,1))*2.2,0,1)**.7
    R=np.random.default_rng(5); te=R.uniform(.80,1.16,(64,64))[(np.where(k,j,i)%64).astype(int),((np.where(k,1,0)*17+np.where(k,i,j)//n)%64).astype(int)]; T.h=.16+.60*br*bo; T.c=np.where(k,1.,.80)[...,None]*T.c*(.24+.90*br*(.35+.65*bo))[...,None]*te[...,None]; T.m[:]=1; T.ecrit('natte-e',fil=.05,brut=True)
def tenture_e(W=760,H=620,c=26):
    """la tenture jetée sur les longerons : bleu du camp, le cadre de natte dorée, la pyramide à degrés d'or et son porche"""
    T=T_(W,H,NUIT*1.35); T.m[:]=1; T.h[:]=.24; b=64
    for x0,y0,x1,y1 in((0,0,b,H),(W-b,0,W,H),(0,H-b,W,H)): T.barre(x0,y0,x1,y1,OR*.86,.80,8)
    for i in range(0,W,26): T.barre(i,H-b+6,i+5,H-6,OR*.40,.30,2)
    for i in range(0,H-b,26): [T.barre(x+6,i,x+b-6,i+5,OR*.40,.30,2) for x in(0,W-b)]
    G=['.......####.......','.......#..#.......','.....###..###.....','.....#......#.....','...###..##..###...','...#...####...#...','.###..######..###.','.#...##....##...#.','##..##......##..##']; T.px(G,(W-len(G[0])*c)/2,(H-b-len(G)*c)/2+10,c,OR*1.02,.92,7); T.ecrit('tenture-e',fil=.08)
def tenture_s(W=500,H=760,c=24):
    """la bannière pendue : bleu du camp, le soleil d'or à degrés, le galon qui fait le tour"""
    T=T_(W,H,NUIT*1.35); T.m[:]=1; T.h[:]=.24; b=46
    for x0,y0,x1,y1 in((0,0,b,H),(W-b,0,W,H),(0,H-b,W,H),(0,0,W,b)): T.barre(x0,y0,x1,y1,OR*.86,.80,8)
    G=['.......#.......','.......#.......','......###......','...#..###..#...','...###...###...','....#.....#....','..##..###..##..','###..#...#..###','###..#.#.#..###','###..#...#..###','..##..###..##..','....#.....#....','...###...###...','...#..###..#...','......###......','.......#.......','.......#.......']; T.px(G,(W-15*c)/2,(H-17*c)/2,c,OR*1.02,.92,7); T.ecrit('tenture-s',fil=.08)
def frise_e(W=832,H=230,c=18):
    """la bande bleue à grands escaliers d'or entre deux galons ; se répète en long"""
    T=T_(W,H,NUIT*1.35,rx=True); T.m[:]=1; T.h[:]=.24; [T.barre(0,y,W,y+24,OR*.88,.85,6) for y in(0,H-24)]; [T.barre(0,y,W,y+6,NUIT*.7,.2,2) for y in(26,H-32)]
    G=['########..','.......#..','.####..#..','.#..#..#..','.#.##..#..','.#.....#..','.#######..']; n=W//(10*c); e=W/n; [T.px(G,i*e+c*.6,(H-7*c)/2,c,OR*1.02,.92,5) for i in range(n)]; T.ecrit('frise-e',fil=.08)
if __name__=='__main__':
    F=dict(tenture_s=tenture_s,natte_e=natte_e,tenture_e=tenture_e,frise_e=frise_e,mante_t=mante_t,cape_t=cape_t,pagne_t=pagne_t,grecque=grecque,grecque_b=grecque_b,grecque_c=grecque_c,grecque_n=grecque_n,degres=degres,pagne=pagne,cadre=cadre,tunique=tunique,robe=robe,natte=natte,jaguar=jaguar,glyphes=glyphes,mosaique=mosaique,tapis=tapis,tatouage=tatouage,carquois=carquois,pagne_c=pagne_c,pagne_l=pagne_l,pagne_g=pagne_g,robe_p=robe_p,ourlet_p=ourlet_p,galon_p=galon_p,jupe_l=jupe_l,tablier_c=tablier_c,haut_c=haut_c,manche_c=manche_c,jupe_c=jupe_c,jupe_u=jupe_u,manche_u=manche_u,echarpe_u=echarpe_u,peinture_torse=peinture_torse,peinture_bras=peinture_bras,peinture_cuisse=peinture_cuisse,peinture_visage=peinture_visage); [F[k]() for k in(sys.argv[1:] or F)]
