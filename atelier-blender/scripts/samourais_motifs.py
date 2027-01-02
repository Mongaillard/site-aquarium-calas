# samourais_motifs.py : vagues d'or, fleurs de cerisier, laques et lamelles lacées des Samouraïs. Écrit broderies/sam-*.png (la couleur) et sam-*-rel.png (rouge : la hauteur ; vert : où passe le motif).
#   $PY samourais_motifs.py [nom...]        (Python avec Pillow, scipy et numpy ; hors de Blender)
import sys,os,numpy as np
from math import sin,cos,pi
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter as flou,distance_transform_edt as edt
D=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'broderies'); SUR=3
OR=np.array([.80,.60,.27]); ORS=np.array([.56,.38,.14]); ROSE=np.array([.93,.62,.63]); ROSEF=np.array([.78,.26,.33]); CREME=np.array([.93,.88,.78]); NUIT=np.array([.035,.075,.27]); BRUN=np.array([.36,.24,.15]); ROUGE=np.array([.62,.055,.050]); LAQUE=np.array([.042,.034,.034])
def sp(P,n=90):
    """une courbe douce par les points P"""
    P=np.asarray(P,float); Q=np.concatenate([2*P[:1]-P[1:2],P,2*P[-1:]-P[-2:-1]]); o=[]; m=max(2,n//(len(P)-1))
    for i in range(1,len(Q)-2):
        t=np.linspace(0,1,m,endpoint=False)[:,None]; a,b,c,d=Q[i-1:i+3]; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-3*c+d-a)*t**3))
    return np.concatenate(o+[P[-1:]])
class Toile:
    """la couleur, la hauteur et le masque du motif ; rx, ry : il se répète sans couture dans ce sens"""
    def __init__(s,W,H,fond=NUIT,rx=False,ry=False): s.W,s.H=W,H; s.c=np.ones((H,W,3))*fond; s.h=np.zeros((H,W)); s.m=np.zeros((H,W)); s.D=[(a,b) for a in((-W,0,W) if rx else(0,)) for b in((-H,0,H) if ry else(0,))]
    def _pose(s,I,c,h,bord,m=1.):
        b=I.getbbox()
        if not b: return
        x0,y0,x1,y1=max(0,b[0]//SUR-4),max(0,b[1]//SUR-4),min(s.W,b[2]//SUR+5),min(s.H,b[3]//SUR+5); w=(slice(y0,y1),slice(x0,x1))   # seulement là où l'on a dessiné
        a=np.asarray(I.crop((x0*SUR,y0*SUR,x1*SUR,y1*SUR)).resize((x1-x0,y1-y0),Image.BOX),float)/255; k=a[...,None]; s.c[w]=s.c[w]*(1-k)+c*k; r=np.clip(edt(a>.5)/bord,0,1)**.6 if bord else (a>.5)*1.; s.h[w]=s.h[w]*(1-a)+np.maximum(s.h[w]*a,a*h*r); s.m[w]=np.maximum(s.m[w],a*m)
    def aire(s,L_,c,h=.6,bord=5.,m=1.):
        I=Image.new('L',(s.W*SUR,s.H*SUR),0); d=ImageDraw.Draw(I)
        for P in L_:
            for a,b in s.D: d.polygon([((x+a)*SUR,(y+b)*SUR) for x,y in P],fill=255)
        s._pose(I,c,h,bord,m)
    def traits(s,L_,c,l0,l1=None,h=1.,m=1.):
        I=Image.new('L',(s.W*SUR,s.H*SUR),0); d=ImageDraw.Draw(I); l1=l0 if l1 is None else l1
        for P in L_:
            P=np.asarray(P,float); n=len(P)
            for a,b in s.D:
                for i,(x,y) in enumerate(P):
                    r=(l0+(l1-l0)*i/max(n-1,1))/2*SUR; X,Y=(x+a)*SUR,(y+b)*SUR
                    if -99<X<s.W*SUR+99 and -99<Y<s.H*SUR+99: d.ellipse([X-r,Y-r,X+r,Y+r],fill=255)
        s._pose(I,c,h,l0*.45,m)
    def ecrit(s,n,fil=.10,graine=3,brut=False):
        R=np.random.default_rng(graine); b=flou(R.normal(0,1,(s.H,s.W)),(.6,2.2),mode='wrap'); b/=b.std(); c=np.clip(s.c*(1+fil*.5*b[...,None]*s.m[...,None]),0,1); h=np.clip(flou(s.h,.7)*(1+(0 if brut else .10)*b),0,1); m=np.clip(flou(s.m,.5),0,1)
        Image.fromarray((c*255).astype('u1')).save(f'{D}/sam-{n}.png'); Image.fromarray((np.stack([h,m,m*0],-1)*255).astype('u1')).save(f'{D}/sam-{n}-rel.png'); print(n,s.W,s.H,round(float(m.mean()),2))
# ---- les dessins
def fleur(T,x,y,r,a=0,coul=ROSE,h=.8):
    """une fleur de cerisier : cinq pétales échancrés, le cœur foncé, les étamines d'or"""
    P=[]; 
    for k in range(5):
        b=a+2*pi*k/5; L=[(.12,-.10),(.45,-.36),(.78,-.36),(.98,-.17),(.88,0),(.98,.17),(.78,.36),(.45,.36),(.12,.10)]; P.append(sp([(x+r*(u*cos(b)-v*sin(b)),y+r*(u*sin(b)+v*cos(b))) for u,v in L],60))
    T.traits(P,OR*.95,max(1.6,r*.085),h=h); T.aire(P,coul,h*.82,max(2.,r*.16)); Q=[]
    for k in range(5): b=a+2*pi*k/5; Q.append([(x+r*(u*cos(b)-v*sin(b)),y+r*(u*sin(b)+v*cos(b))) for u,v in((0,0),(.30,-.13),(.58,0),(.30,.13))])
    T.aire(Q,ROSEF*.9+coul*.1,h*.7,2.); T.traits([[(x+r*t*cos(a+2*pi*(k+.5)/5+.0),y+r*t*sin(a+2*pi*(k+.5)/5)) for t in np.linspace(.06,.40,8)] for k in range(5)]+[[(x,y)]],OR*1.1,max(1.4,r*.06),h=1.)
def bouton(T,x,y,r,a): T.aire([sp([(x+r*(u*cos(a)-v*sin(a)),y+r*(u*sin(a)+v*cos(a))) for u,v in((-.9,0),(-.3,-.55),(.6,-.42),(1.,0),(.6,.42),(-.3,.55),(-.9,0))],50)],ROSEF*.55+ROSE*.45,.8,max(2,r*.3))
def branche(T,P,l0,l1,c=OR*.85): P=sp(P,220); T.traits([P],c,l0,l1,h=.7); return P
def rameau(T,P,F,l0=7,l1=2,graine=1,feuilles=3):
    """un rameau et ses fleurs F : (place le long, écart, rayon)"""
    R=np.random.default_rng(graine); C=branche(T,P,l0,l1); t=np.gradient(C,axis=0)
    for u,e,r in F:
        i=int(u*(len(C)-1)); n=np.array([-t[i][1],t[i][0]]); n/=np.hypot(*n)+1e-9; q=C[i]+n*e
        if abs(e)>r*.8: T.traits([[C[i]+n*e*k for k in np.linspace(0,1,40)]],OR*.8,max(1.6,l1),h=.6)
        (fleur if r>9 else bouton)(T,q[0],q[1],r,R.uniform(0,6.3))
def vague(T,x,y,k,s=1,griffes=9,rayures=6,fond=NUIT*1.25,graine=2):
    """une grande vague qui se brise, à la manière des estampes : le dos rayé d'or, l'écume en griffes"""
    R=np.random.default_rng(graine); q=lambda P:[(x+s*k*u,y-k*v) for u,v in P]; dos=[(-1.55,0),(-1.05,.10),(-.62,.36),(-.30,.72),(.05,.96),(.42,1.00),(.74,.84),(.90,.60)]; creux=[(.90,.60),(.70,.70),(.48,.70),(.30,.56),(.24,.34),(.34,.14),(.62,0)]
    A,B=sp(dos,160),sp(creux,120); T.aire([q(np.concatenate([A,B]))],fond,.35,8.)
    B2=B[np.linspace(0,len(B)-1,len(A)).astype(int)][::-1]; dosr=np.asarray(A)
    for i in range(1,rayures): f=i/rayures; C=np.stack([dosr[:,0]*(1-f)+np.interp(np.linspace(0,1,len(A)),np.linspace(0,1,len(B2)),B[::-1][np.linspace(0,len(B)-1,len(B2)).astype(int)][:,0])*f,dosr[:,1]*(1-f)+B[::-1][np.linspace(0,len(B)-1,len(A)).astype(int)][:,1]*f],1); T.traits([q(C[int(len(C)*(.05+.10*(i%2))):int(len(C)*.93)])],OR if i%2 else OR*.8,k*.026,k*.012,h=.7)
    T.traits([q(A),q(B)],OR,k*.040,k*.040,h=.95); E=A[int(len(A)*.52):]; n=np.stack([-np.gradient(E[:,1]),np.gradient(E[:,0])],1); n/=np.hypot(*n.T)[:,None]+1e-9
    G=[]; O_=[]; I_=[]
    for i in range(griffes):   # l'écume : des langues recourbées vers l'avant, ourlées d'or, de plus en plus longues vers la pointe
        j=int((i+.35)/griffes*(len(E)-1)); p=E[j]; m_=n[j]; t=np.array([m_[1],-m_[0]]); l=(.105+.055*(i%2)+.05*i/griffes)*R.uniform(.9,1.1); w=.050
        P=sp([p-t*w-m_*.02,p-t*w*.7+m_*l*.55,p+m_*l*.98+t*w*.55,p+m_*l*.72+t*w*1.75,p+m_*l*.52+t*w*1.15,p+m_*l*.30+t*w*.95,p+t*w*1.05-m_*.02],60); O_.append(q(P)); G.append(q(P)); I_.append(q(sp([p+m_*.02,p+m_*l*.45+t*w*.02,p+m_*l*.74+t*w*.62],30)))
    T.aire(O_,CREME,.95,max(2.,k*.03)); T.traits(G,OR,k*.018,h=1.); T.traits(I_,OR*.9,k*.014,k*.005,h=.8)
    for i in range(griffes//2+1):   # les griffes qui retombent de la pointe
        a=R.uniform(-1.2,.2); p=np.array([.90+.08*cos(a),.60+.05*sin(a)]); C=sp([p,p+(.09*cos(a)+.03,-.03),p+(.13*cos(a)+.05,-.13-.05*R.random()),p+(.09*cos(a)+.02,-.20-.05*R.random())],36); T.traits([q(C)],OR,k*.056,k*.018,h=.85); T.traits([q(C)],CREME,k*.040,k*.008,h=1.)
    for i in range(griffes//2+3): p=(.55+R.uniform(0,.70),1.10+R.uniform(-.06,.28)); T.traits([q([p])],CREME if i%2 else OR,k*R.uniform(.020,.044),h=.9)
def ecailles(T,y0,y1,p,c=OR,x0=0,x1=None):
    """les vaguelettes en demi-cercles emboîtés (seigaiha)"""
    x1=T.W if x1 is None else x1; L=[]; j=0; y=y0
    while y<=y1+p:
        for i in range(-1,int((x1-x0)/p)+2):
            cx=x0+(i+.5*(j%2))*p; T.aire([[(cx+p*.5*cos(a),y-p*.5*sin(a)) for a in np.linspace(0,pi,40)]],NUIT*1.1,.25,4.); T.traits([[(cx+p*r*cos(a),y-p*r*sin(a)) for a in np.linspace(.0,pi,60)] for r in(.47,.33,.19)],c,p*.035,h=.7)
        y+=p*.25; j+=1
def galon(W=1024,H=300):
    """le bas des étoffes : vaguelettes, trois vagues qui se brisent, pétales au vent ; se répète en largeur"""
    T=Toile(W,H,rx=True); p=W/12; ecailles(T,H-64,H-24,p,OR*.85); [vague(T,x,H-52,k,s,9,6,graine=g) for x,k,s,g in((150,150,1,2),(500,112,1,5),(830,165,1,8))]; R=np.random.default_rng(6)
    for x,y,r in((330,74,24),(640,48,20),(985,70,22)): fleur(T,x,y,r,R.uniform(0,6))
    for _ in range(9): bouton(T,R.uniform(0,W),R.uniform(20,120),R.uniform(5,8),R.uniform(0,6.3))
    T.traits([[(x,H-l) for x in range(0,W+1,2)] for l in(9,)],OR,9,h=1.); T.traits([[(x,H-20) for x in range(0,W+1,2)]],OR,3.5,h=.8); T.ecrit('galon')
def pan(W=512,H=1024):
    """le pan de devant : la grande vague au pied, le rameau de cerisier au-dessus, deux filets d'or"""
    T=Toile(W,H); ecailles(T,H-90,H-30,W/7,OR*.85); vague(T,330,H-96,200,-1,10,8,graine=3); vague(T,150,H-70,130,1,8,6,graine=9); vague(T,430,H-60,96,1,7,5,graine=5)
    rameau(T,[(60,560),(150,470),(230,400),(330,250),(420,150)],((.10,-24,30),(.24,26,40),(.36,-34,34),(.50,20,46),(.62,-40,30),(.74,26,38),(.90,-14,28),(1.,0,8)),9,3,2); rameau(T,[(230,400),(300,410),(370,450),(430,520)],((.35,20,30),(.62,-26,38),(.86,18,26),(1.,0,8)),6,2.5,4); rameau(T,[(150,470),(120,360),(130,270)],((.5,16,28),(.85,-14,24),(1.,0,8)),5,2.5,7)
    R=np.random.default_rng(3); [bouton(T,R.uniform(50,W-50),R.uniform(520,760),R.uniform(6,10),R.uniform(0,6.3)) for _ in range(9)]
    for x,l in((14,10),(28,3.5),(W-14,10),(W-28,3.5)): T.traits([[(x,y) for y in range(0,H+1,2)]],OR,l,h=1.)
    T.traits([[(x,H-14) for x in range(10,W-10,2)]],OR,10,h=1.); T.ecrit('pan')
def fleurs(N=1024):
    """le semis des manches et des jupes : rameaux et vagues épars, qui se répète dans les deux sens"""
    T=Toile(N,N,rx=True,ry=True); R=np.random.default_rng(14)
    rameau(T,[(80,330),(190,260),(330,230),(450,130)],((.12,-22,26),(.30,28,38),(.46,-30,32),(.66,22,42),(.84,-22,28),(1.,0,8)),8,3,2); rameau(T,[(330,230),(420,270),(500,350)],((.5,20,28),(.85,-18,34),(1.,0,8)),6,2.5,5); rameau(T,[(620,820),(730,740),(860,720),(960,610)],((.14,24,30),(.34,-26,36),(.52,30,28),(.70,-20,40),(.90,16,26),(1.,0,8)),8,3,8)
    vague(T,270,760,130,1,8,6,graine=4); vague(T,780,330,110,-1,8,6,graine=6); ecailles(T,792,812,56,OR*.8,150,340)
    for _ in range(16): bouton(T,R.uniform(0,N),R.uniform(0,N),R.uniform(6,10),R.uniform(0,6.3))
    T.ecrit('fleurs')
def laque(N=768):
    """le rameau peint sur la laque noire (chapeau, plastron, arc)"""
    T=Toile(N,N,LAQUE); rameau(T,[(60,600),(200,520),(330,400),(520,330),(690,180)],((.08,-30,40),(.22,40,58),(.36,-46,48),(.48,36,66),(.62,-44,52),(.76,34,58),(.92,-20,40),(1.,0,10)),13,4,2); rameau(T,[(330,400),(430,470),(560,500),(640,590)],((.30,26,44),(.62,-30,54),(.88,20,38),(1.,0,10)),9,3,6); rameau(T,[(200,520),(180,400),(230,290)],((.5,24,42),(.9,-16,34),(1.,0,9)),8,3,9)
    R=np.random.default_rng(5); [bouton(T,R.uniform(60,N-60),R.uniform(60,N-60),R.uniform(7,12),R.uniform(0,6.3)) for _ in range(12)]; T.ecrit('laque',fil=.04,brut=True)
def karakusa(T,y,p,a,l):
    """les rinceaux d'or : une tige qui ondule, des vrilles, des feuilles"""
    W=T.W; T.traits([[(x,y+a*sin(2*pi*x/(2*p))) for x in np.arange(-20,W+20,1.)]],OR,l,h=.9); V=[]; F=[]
    for i in range(int(W/p)):
        s=1 if i%2 else -1; x=(i+.5)*p; n=90; k=np.linspace(0,1,n); an=np.radians(-s*25)+s*2*pi*1.25*k**1.35; pas=p*1.5*(1-.84*k)/n*1.6; X=x-p*.30+np.cumsum(np.cos(an)*pas); Y=y+a*sin(2*pi*(x-p*.3)/(2*p))+np.cumsum(np.sin(an)*pas); V.append(np.stack([X,Y],1)); T.traits([[(X[-1],Y[-1])]],OR,l*2.1,h=1.)
        for q in(.2,.42): j=int(q*n); b=an[j]-s*1.1; F.append(sp([(X[j]+p*.16*(u*cos(b)-v*sin(b)),Y[j]+p*.16*(u*sin(b)+v*cos(b))) for u,v in((0,0),(.5,-.32),(1.,0),(.5,.32),(0,0))],30))
    T.traits(V,OR,l,l*.6,h=.9); T.aire(F,OR,.85,3.)
def orne(W=1024,H=160):
    """la bordure d'or ciselé des plaques ; se répète en largeur"""
    T=Toile(W,H,ORS*.42,rx=True); karakusa(T,H/2,W/8,H*.13,7.); T.traits([[(x,l) for x in range(0,W+1,2)] for l in(8,H-8)],OR,14,h=1.); T.ecrit('or',fil=.05,brut=True)
def lames(W=768,H=192,n=8):
    """un rang de lamelles laquées et leur laçage rouge (en haut) ; se répète en largeur"""
    x=(np.arange(W)+.5)/W*n; y=(np.arange(H)+.5)/H; X,Y=np.meshgrid(x,y); u=X-np.floor(X); bo=np.clip(np.minimum(u,1-u)/.055,0,1)**.7; bas=np.clip((1-Y)/.05,0,1); ro=np.clip((Y-.02)/.05,0,1); h=.46*bo*np.minimum(bas,ro)*(1-.18*np.abs(u-.45)*2)+.02
    c=np.ones((H,W,3))*LAQUE; c*=(.55+.75*bo)[...,None]; ecl=np.exp(-((u-.30)/.07)**2)*(Y>.40)*.045; c+=ecl[...,None]*np.array([1.,.95,.9]); ch=np.exp(-((1-Y)/.045)**2)*.10*bo; c+=ch[...,None]*np.array([1.,.72,.40])
    m=np.zeros((H,W)); R=np.random.default_rng(3)
    def lacet(mk,hh,to):
        nonlocal c,h,m
        t=(.72+.42*to)[...,None]; c=c*(1-mk[...,None])+np.clip(ROUGE*t,0,1)*mk[...,None]; h=np.where(mk>.5,np.maximum(h,hh),h); m=np.maximum(m,mk)
    g=lambda d,l:np.clip((l-np.abs(d))/l*3,0,1)
    for x0 in(.27,.73):   # deux brins droits par lamelle, qui descendent du rang du dessus
        d=u-x0; k=g(d,.115)*(Y<.36)*(np.clip((.36-Y)/.03,0,1)); lacet(k,.62+.30*np.sqrt(np.clip(1-(d/.115)**2,0,1)),.5+.5*np.sin((Y*46+d*9)*2))
    for y0 in(.40,.50):   # la ligne de points, en travers
        d=Y-y0; v=(X*2)%1; k=g(d,.050)*np.clip(np.minimum(v,1-v)/.10,0,1); lacet(k,.66+.34*np.sqrt(np.clip(1-(d/.05)**2,0,1))*np.sin(pi*v)**.4,.5+.5*np.sin((v*20+d*40)))
    u_=flou(R.normal(0,1,(H,W)),(3,3),mode='wrap'); u_/=u_.std(); c*=(1+.10*u_)[...,None]; T=Toile(W,H); T.c,T.h,T.m=np.clip(c,0,1),np.clip(h,0,1),m; T.ecrit('lames',fil=.12,brut=True)
def mon(N=512):
    """l'emblème : une vague enroulée dans un cercle, cinq pétales autour"""
    T=Toile(N,N,ORS*.40); c=N/2; T.traits([[(c+c*.93*cos(a),c+c*.93*sin(a)) for a in np.linspace(0,2*pi,900)]],OR,20,h=1.); T.traits([[(c+c*.80*cos(a),c+c*.80*sin(a)) for a in np.linspace(0,2*pi,900)]],OR,7,h=.8)
    for k in range(5):
        b=-pi/2+2*pi*k/5; L=[(.16,-.08),(.40,-.25),(.62,-.24),(.74,-.11),(.68,0),(.74,.11),(.62,.24),(.40,.25),(.16,.08)]; P=sp([(c+c*(u*cos(b)-v*sin(b)),c+c*(u*sin(b)+v*cos(b))) for u,v in L],90); T.aire([P],OR,.85,16.); T.traits([[(c+c*u*cos(b),c+c*u*sin(b)) for u in np.linspace(.22,.55,30)]],ORS*.5,5,h=.4)
    T.traits([[(c,c)]],OR,60,h=1.); T.traits([[(c,c)]],ORS*.5,30,h=.5); T.ecrit('mon',fil=.03,brut=True)
def robe(W=1536,H=620):
    """le bas de la robe de la prêtresse : des vagues d'or et de bleu sur la soie ivoire, des rameaux fleuris au-dessus ; le fond reste nu"""
    T=Toile(W,H,CREME,rx=True)
    for x,k,s,g in((230,250,1,2),(640,170,-1,5),(1010,235,1,8),(1370,150,-1,11)): vague(T,x,H-60,k,s,10,7,fond=np.array([.030,.110,.46]),graine=g)
    for x0,x1,p in((330,560,70),(1120,1300,62),(720,860,56)): ecailles(T,H-96,H-56,p,OR*.9,x0,x1)
    rameau(T,[(60,300),(170,210),(300,170),(420,60)],((.12,-22,26),(.32,26,38),(.50,-30,30),(.70,22,42),(.88,-20,26),(1.,0,8)),7,2.5,2); rameau(T,[(780,270),(880,180),(1010,140),(1120,50)],((.14,22,28),(.36,-26,40),(.56,28,30),(.76,-22,38),(.92,14,24),(1.,0,8)),7,2.5,8)
    R=np.random.default_rng(7); [bouton(T,R.uniform(0,W),R.uniform(60,H-250),R.uniform(6,10),R.uniform(0,6.3)) for _ in range(12)]
    T.traits([[(x,H-l) for x in range(0,W+1,2)] for l in(14,)],OR,13,h=1.); T.traits([[(x,H-32) for x in range(0,W+1,2)]],OR,4,h=.8); T.ecrit('robe')
def nuage(T,x,y,k,s=1):
    """un nuage rouge aux volutes serrées, ourlé d'or"""
    D=[(-1.30,.18,.34),(-.78,.42,.46),(-.02,.62,.60),(.74,.44,.48),(1.32,.16,.36),(.30,.12,.42),(-.45,.10,.40)]; c=lambda u,v,r,e:[(x+s*k*u+k*(r+e)*cos(a),y-k*v+k*(r+e)*sin(a)) for a in np.linspace(0,2*pi,70)]; b=lambda e:[(x+s*k*u,y-k*v) for u,v in((-1.45,-.16-e),(1.45,-.16-e),(1.45,.25+e),(-1.45,.25+e))]
    T.aire([c(u,v,r,.055) for u,v,r in D]+[b(.055)],OR*.75,.75,4.); T.aire([c(u,v,r,.0) for u,v,r in D]+[b(0.)],ROUGE*.95,.55,8.)
    for i,(u,v,r) in enumerate(D[:5]): t=np.linspace(.4,2*pi*1.55,110); q=r*(1-.80*t/t[-1]); T.traits([[(x+s*k*u+(-1)**i*k*a*cos(b_+.8*i),y-k*v+k*a*sin(b_+.8*i)) for a,b_ in zip(q,t)]],ROUGE*.30,k*.050,k*.024,h=.2)
def pavois(W=720,H=1320):
    """la face du grand bouclier : des planches laquées, rouges en haut, noires ailleurs, les nuages rouges au pied"""
    T=Toile(W,H,LAQUE); R=np.random.default_rng(4); haut=int(H*.235); T.aire([[(0,0),(W,0),(W,haut),(0,haut)]],ROUGE*.86,.5,0); nuage(T,W*.60,H*.755,W*.155); nuage(T,W*.27,H*.945,W*.175,-1); nuage(T,W*.80,H*.965,W*.13)
    for y,l in((haut,9),(haut+22,3)): T.traits([[(x,y) for x in range(0,W+1,2)]],OR,l,h=1.)
    for x in(.36,.50,.64): x*=W; T.aire([[(x-15,H*.075),(x+15,H*.075),(x+15,H*.165),(x-15,H*.165)]],OR*.8,.8,3.); T.aire([[(x-9,H*.080),(x+9,H*.080),(x+9,H*.160),(x-9,H*.160)]],LAQUE*.2,.0,0)
    n=8; T.traits([[(W*i/n+R.uniform(-1,1)*2,y) for y in range(0,H+1,2)] for i in range(1,n)],LAQUE*.25,5,h=0.)
    N_=R.normal(0,1,(H,W)); N_=flou(N_,(34,1.1)); N_/=N_.std(); us=np.clip(flou(R.normal(0,1,(H,W)),(16,3.)),-1,1); us/=us.std(); T.c*=(1+.10*N_)[...,None]; k=np.clip((us-1.7)/.5,0,1)[...,None]*.6; T.c=T.c*(1-k)+BRUN*.45*k; T.h=np.clip(T.h+.05*N_,0,1); T.ecrit('pavois',fil=.03,brut=True)
def nuage(T,x,y,k,s=1,c=OR):
    """un petit nuage en volutes, au trait d'or"""
    for dx,r,t in((0,.34,1.),(.55,.26,-1.),(-.50,.24,1.)): a=np.linspace(0,2*pi*1.35,60); q=r*(1-.62*a/a[-1]); T.traits([np.stack([x+s*k*(dx+t*q*np.cos(a+1.2)),y-k*(q*np.sin(a+1.2)+.10*r)],1)],c,k*.050,k*.030,h=.85)
    T.traits([sp([(x-s*k*1.05,y+k*.20),(x-s*k*.3,y+k*.30),(x+s*k*.4,y+k*.24),(x+s*k*1.15,y+k*.32)],60)],c,k*.045,k*.015,h=.8)
def tenture(W=560,H=880):
    """la tenture des engins : un dragon d'or qui se tord parmi les nuages, sur le bleu du camp"""
    T=Toile(W,H,NUIT*1.05); C=sp([(286,196),(196,236),(128,322),(196,408),(330,428),(424,494),(396,592),(270,622),(158,660),(150,742),(236,786),(330,752),(392,700)],520); n=len(C); u=np.linspace(0,1,n); t=np.gradient(C,axis=0); t/=np.hypot(*t.T)[:,None]; N=np.stack([-t[:,1],t[:,0]],1); w=np.interp(u,[0,.06,.22,.55,.80,1],[21,27,37,34,20,3])
    for x,y,k,s in((110,150,58,1),(452,300,62,-1),(96,540,52,1),(458,660,50,-1),(420,120,44,1)): nuage(T,x,y,k,s,OR*.80)
    cr=[]      # la crête : des flammes couchées le long du dos
    for i in range(16,n-40,13): p=C[i]+N[i]*w[i]*.86; cr.append(sp([p-t[i]*9,p+N[i]*17+t[i]*7,p+N[i]*20+t[i]*24,p+N[i]*7+t[i]*14,p+t[i]*7],24))
    T.aire(cr,CREME,.75,3.); T.traits(cr,OR,3.,h=.8); A=C+N*w[:,None]; B=C-N*w[:,None]; T.aire([np.concatenate([A,B[::-1]])],OR*.72,.75,7.); V=C-N*(w*.42)[:,None]; T.aire([np.concatenate([V,B[::-1]])],CREME*.94,.8,4.)
    T.traits([[V[i],B[i]] for i in range(6,n-20,9)],ORS*.8,3.,h=.5)
    ec=[]
    for i in range(10,n-30,11):
        for j in range(3):
            q=C[min(n-1,i+5*(j%2))]+N[i]*w[i]*(-.18+.40*j); r=w[i]*.27; a=np.linspace(-1.9,1.9,16); ec.append(np.stack([q[0]+r*(np.cos(a)*t[i][0]-np.sin(a)*N[i][0]),q[1]+r*(np.cos(a)*t[i][1]-np.sin(a)*N[i][1])],1))
    T.traits(ec,OR*1.12,2.6,h=.95); T.traits([A,B],OR*1.05,6.,3.,h=1.)
    for i,s,k in((150,-1,1.),(172,1,.9),(330,-1,.95),(352,1,.85)):      # les pattes, les griffes ouvertes
        p=C[i]+N[i]*s*w[i]*.7; d=N[i]*s*.8-t[i]*.6; g=p+d*46*k; f=g+(N[i]*s*.35-t[i]*.95)*36*k; T.traits([sp([p,g,f],30)],OR*.9,25*k,14*k,h=.8); b=np.arctan2(*(f-g)[::-1]); T.traits([sp([f,f+20*k*np.array([cos(b+e),sin(b+e)]),f+37*k*np.array([cos(b+e*.6),sin(b+e*.6)])],14) for e in(-.95,-.32,.32,.95)],OR*1.1,8*k,2.,h=1.)
    q=lambda P:[(292+x*1.12,186+y*1.12) for x,y in P]      # la tête, de profil, tournée vers la droite
    T.aire([sp(q([(-34,6),(-52,-22),(-78,-28),(-60,-44),(-86,-62),(-56,-66),(-66,-92),(-34,-80),(-14,-60)]),60),sp(q([(-30,20),(-62,14),(-92,24),(-70,34),(-88,52),(-54,50),(-40,66),(-20,40)]),60)],CREME,.7,4.); T.aire([sp(q([(-30,24),(-36,-10),(-14,-44),(22,-46),(46,-32),(84,-36),(106,-24),(104,-4),(70,2),(34,4),(62,16),(92,16),(88,32),(50,38),(10,36),(-30,24)]),120)],OR*.80,.9,8.)
    T.traits([sp(q([(-10,-50),(-28,-86),(-56,-112),(-60,-140)]),40),sp(q([(-34,-92),(-20,-116),(-24,-138)]),24),sp(q([(8,-50),(0,-90),(-18,-124)]),30)],OR*1.1,10,3.,h=1.); T.traits([sp(q([(98,-8),(134,8),(146,44),(122,74),(136,104)]),50),sp(q([(92,-2),(112,30),(94,66),(104,92)]),40)],CREME,5.,2.,h=1.); T.traits([sp(q([(-30,24),(-36,-10),(-14,-44),(22,-46),(46,-32),(84,-36),(106,-24),(104,-4),(70,2),(34,4)]),100)],OR*1.15,4.,h=1.); T.aire([sp(q([(20,-30),(34,-34),(42,-26),(30,-22),(20,-30)]),20)],CREME,.6,2.); T.traits([q([(32,-28)])],LAQUE,7,h=0.); T.aire([q([(52+9*i,3),(60+9*i,3),(56+9*i,13)]) for i in range(5)],CREME,.9,2.)
    T.traits([q([(158,-62)])],CREME,34,h=1.); T.traits([[(q([(158,-62)])[0][0]+22*cos(a),q([(158,-62)])[0][1]+22*sin(a)) for a in np.linspace(0,6.29,60)]],OR,5,h=.9)      # la perle
    for x,l in((12,9),(26,3.5),(W-12,9),(W-26,3.5)): T.traits([[(x,y) for y in range(0,H+1,2)]],OR,l,h=1.)
    for y,l in((H-13,10),(H-28,3.5),(12,8)): T.traits([[(x,y) for x in range(10,W-10,2)]],OR,l,h=1.)
    T.ecrit('tenture')
if __name__=='__main__':
    F=dict(tenture=tenture,galon=galon,pan=pan,fleurs=fleurs,laque=laque,orne=orne,lames=lames,mon=mon,robe=robe,pavois=pavois); [F[k]() for k in(sys.argv[1:] or F)]
