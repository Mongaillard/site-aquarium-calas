# atlantes_motifs.py : les motifs du peuple de la mer, d'après les deux planches de tenues. Vagues enroulées, frise grecque, trident, coquille, et le décor entier des deux boucliers.
# Écrit broderies/atl-*.png (la couleur) et atl-*-rel.png (rouge : la hauteur ; vert : où est le motif ; bleu : l'émail).   (Python avec Pillow, scipy et numpy, hors de Blender : $PY atlantes_motifs.py [nom...])
import sys,os,numpy as np
from math import sin,cos,pi
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter as flou,distance_transform_edt as loin
D=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'broderies'); S=3
c_=lambda *c:np.array(c)**(1/2.2)
BLEU=c_(.018,.075,.30); OR=c_(.50,.270,.070); BRONZE=c_(.36,.205,.085); BRONZE_F=c_(.155,.088,.042); EMAIL=c_(.010,.200,.235); EMAIL_C=c_(.045,.400,.420)
class Toile:
    """un dessin en noir et blanc, en grand ; les places vont de 0 à L en travers, de 0 à H en hauteur, le haut en haut"""
    def __init__(s,L,H): s.L,s.H=L,H; s.i=Image.new('L',(int(L*S),int(H*S)),0); s.d=ImageDraw.Draw(s.i)
    def trait(s,P,w,v=255):
        """un trait plein, d'épaisseur w (un nombre, ou une fonction de 0 à 1 le long du trait)"""
        P=np.asarray(P,float); t=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; n=max(8,int(t[-1]*S/1.5)); u=np.linspace(0,t[-1],n); x,y=np.interp(u,t,P[:,0]),np.interp(u,t,P[:,1]); f=w if callable(w) else (lambda q:w)
        for a,b,q in zip(x,y,u/t[-1]): r=f(q)*S/2; s.d.ellipse((a*S-r,b*S-r,a*S+r,b*S+r),fill=v)
    def plein(s,P,v=255): s.d.polygon([(x*S,y*S) for x,y in P],fill=v)
    def rend(s): return np.asarray(s.i.resize((int(s.L),int(s.H)),Image.LANCZOS),float)/255
def bombe(m,r): d=loin(m>.5); k=np.clip(d/r,0,1); return np.sqrt(np.clip(1-(1-k)**2,0,1))*np.clip(m,0,1)
def ecrit(nom,coul,h,m,email=None):
    email=np.zeros_like(h) if email is None else email; Image.fromarray((np.clip(coul,0,1)*255).astype('u1')).save(f'{D}/atl-{nom}.png'); Image.fromarray((np.clip(np.stack([h,m,email],-1),0,1)*255).astype('u1')).save(f'{D}/atl-{nom}-rel.png'); print(nom,h.shape,'motif',round(float(m.mean()),2),flush=True)
def fil(nom,m,h,coul,graine=1):
    """un motif brodé : tout le carré est de la couleur du fil, l'étoffe se voit où le masque est noir"""
    R=np.random.default_rng(graine); g=flou(R.normal(0,1,h.shape),(.6,1.8)); g/=g.std(); ecrit(nom,coul*(.62+.45*h+.055*g)[...,None],np.clip(h*.95+.05*g*m,0,1),m)
# ---- les vagues
def rouleau(cx,cy,R,s=1,tours=1.45,queue=2.1,bas=1.,fin=.16,n=120):
    """une vague qui s'enroule : la queue monte du bas (à gauche si s vaut 1), passe par-dessus, plonge et s'enroule"""
    a0=pi*1.02; T=np.linspace(0,1,n); a=a0+T*2*pi*tours; r=R*(1-(1-fin)*T**.85); C=np.stack([cx+s*r*np.cos(a),cy+r*np.sin(a)],1); p=C[0]; d=C[1]-C[0]; d/=np.hypot(*d); q=np.array([cx-s*queue*R,cy+bas*R]); u=np.linspace(0,1,50)[:-1,None]; b1=q+np.array([s*R*.75,0.]); b2=p-d*R*.85; return np.vstack([(1-u)**3*q+3*(1-u)**2*u*b1+3*(1-u)*u*u*b2+u**3*p,C])
def decale(P,e):
    g=np.gradient(P,axis=0); g/=np.hypot(*g.T)[:,None]+1e-9; e=e if np.ndim(e) else np.full(len(P),e); return P+np.c_[g[:,1],-g[:,0]]*np.asarray(e)[:,None]
def frise_vagues(P=200,H=192,k=5):
    """la vague grecque qui court au bord des étoffes : un seul flot, dont chaque lame s'enroule, entre deux filets"""
    t=Toile(P*(k+2),H); by=H*.815; R=H*.235
    for i in range(-1,k+3):
        cx=i*P+P*.60; cy=H*.435; Q=rouleau(cx,cy,R,1,1.16,P*.70/R,(by-cy)/R,.13); u=np.linspace(0,1,30)[:,None]; f0,f1,f2=np.array([cx-R*.62,cy+R*.05]),np.array([cx-R*.45,by-R*.05]),np.array([cx+P*.56,by]); av=(1-u)**2*f0+2*(1-u)*u*f1+u*u*f2
        t.plein([tuple(q) for q in Q[:52]]+[tuple(q) for q in av]+[(cx+P*.56,by+H*.012),(cx-P*.72,by+H*.012)]); t.trait(Q,lambda q:H*(.040+.125*sin(pi*min(1,q*1.10))**1.6)*(1 if q<.78 else 1.-.35*(q-.78)/.22))
    for y,e in((.070,.050),(.915,.065)): t.trait([(0,H*y),(P*(k+2),H*y)],H*e)
    m=t.rend()[:,P:-P]; return m,bombe(np.tile(m,(1,3)),H*.045)[:,P*k:2*P*k]
def frise_cle(P=128,H=192,k=8,filets=True):
    """la frise grecque : la clé qui rentre sur elle-même"""
    t=Toile(P*(k+2),H); y0,y1=(.24,.76) if filets else (.12,.88); w=H*.074
    for i in range(k+2): X=lambda u:(i+u)*P; Y=lambda v:H*(y1+(y0-y1)*v); t.trait([(X(0),Y(0)),(X(0.),Y(1)),(X(.76),Y(1)),(X(.76),Y(.33)),(X(.42),Y(.33)),(X(.42),Y(.62))],w); t.trait([(X(0),Y(0)),(X(1.),Y(0))],w)
    if filets: [t.trait([(0,H*y),(P*(k+2),H*y)],H*e) for y,e in((.060,.075),(.940,.075))]
    m=t.rend()[:,P:-P]; return m,bombe(np.tile(m,(1,3)),H*.03)[:,P*k:2*P*k]
# ---- le trident, la coquille
def trident(t,cx,haut,bas,l,e,v=255):
    """la fourche royale : le fer du milieu en feuille, les deux autres en lyre ; e : l'épaisseur"""
    h=bas-haut; y=haut+h*.46; b=lambda s:[(cx,y+h*.045),(cx+s*l*.42,y+h*.02),(cx+s*l*.86,y-h*.09),(cx+s*l*.80,y-h*.21),(cx+s*l*.98,y-h*.335)]
    from scipy.interpolate import splprep,splev
    for s in(1,-1):
        k,_=splprep(np.array(b(s)).T,s=0,k=3); q=np.array(splev(np.linspace(0,1,60),k)).T; t.trait(q,lambda u:e*(1.15-.35*u),v); x,z=q[-1]; t.plein([(x,z-h*.105),(x+s*l*.10,z+h*.02),(x+s*l*.02,z+h*.012),(x-s*l*.16,z+h*.050)],v)
    t.trait([(cx,haut+h*.12),(cx,bas)],lambda u:e*(.80+.45*u),v); t.plein([(cx,haut),(cx+l*.17,haut+h*.135),(cx+l*.045,haut+h*.115),(cx+l*.05,haut+h*.18),(cx-l*.05,haut+h*.18),(cx-l*.045,haut+h*.115),(cx-l*.17,haut+h*.135)],v); t.trait([(cx-l*.14,y+h*.055),(cx+l*.14,y+h*.055)],e*1.25,v); t.trait([(cx-l*.10,y+h*.13),(cx+l*.10,y+h*.13)],e*.9,v)
def coquille(t,cx,cy,r,n=9,v=255):
    for i in range(n): a=-pi/2+(i-(n-1)/2)*(2.45/(n-1)); R=r*(1-.10*abs(i-(n-1)/2)/(n/2)); t.trait([(cx+r*.05*cos(a),cy+r*.05*sin(a)),(cx+R*cos(a),cy+R*sin(a))],lambda u:r*(.040+.225*u),v)
    t.plein([(cx-r*.26,cy+r*.02),(cx+r*.26,cy+r*.02),(cx+r*.20,cy+r*.20),(cx-r*.20,cy+r*.20)],v)
def mer(L,H,V,ep,houle=0):
    """la mer démontée : V = [(cx, cy, R, sens, queue)] de l'arrière à l'avant. Rend (or : les crêtes et leur écume ; eau : l'émail ; h : la hauteur)"""
    O=np.zeros((int(H),int(L))); E=O.copy(); Z=O.copy()
    if houle:      # la houle, d'un bord à l'autre, sous les grandes vagues
        x=np.linspace(-.02*L,1.02*L,160); f=lambda j:houle*H+j*L*.040+L*(.020+.004*j)*np.sin(x/L*2*pi*(1.6+.12*j)+j*.8+.6); t=Toile(L,H); t.plein(list(zip(x,f(0)))+[(L*1.02,H),(-.02*L,H)]); E=t.rend(); a,b=Toile(L,H),Toile(L,H); a.trait(np.c_[x,f(0)],ep*1.35); [(a if j%3==0 else b).trait(np.c_[x,f(j)],lambda q,j=j:ep*(.75+.35*sin(q*22+j))) for j in range(1,14)]; O=a.rend(); E*=1-O; Z=np.maximum(bombe(O,ep*.8),E*(.22+.42*bombe(b.rend(),ep*.5)))
    for cx,cy,R,s,qu in V:
        P=rouleau(cx,cy,R,s,1.30,qu,1.15,.12); n=len(P); u=np.linspace(0,1,n); t=Toile(L,H); corps=[tuple(p) for p in P[:int(n*.62)]]; 
        # l'eau : tout ce que la vague enferme, jusqu'au bas
        f=Toile(L,H); f.plein([(P[0][0],H)]+corps+[(P[int(n*.62)][0],H)]); f.plein([tuple(p) for p in P[49:]]); eau=f.rend(); lam=Toile(L,H)
        for k in range(1,7): e=-(s)*ep*1.55*k*np.sin(np.pi*np.clip(u*1.02+.02,0,1))**.7; Q=decale(P,e)[int(n*.03*k):int(n*(.93-.07*k))]; lam.trait(Q,lambda q:ep*.95*sin(pi*q)**.6)
        cr=Toile(L,H); cr.trait(P,lambda q:ep*(.55+1.25*sin(pi*min(1,q*1.05))**1.5)); g=np.gradient(P,axis=0); g/=np.hypot(*g.T)[:,None]; N=np.c_[g[:,1],-g[:,0]]*s
        for i in range(int(n*.30),int(n*.80),max(2,int(n*.034))):      # l'écume : des doigts qui se recourbent en avant
            p=P[i]; a=g[i]; b=N[i]; l=R*(.20+.12*sin(i*1.7))*sin(pi*(i/n-.26)/.60)**.6; cr.trait([p+b*l*q*(1-.25*q)+a*l*1.05*q*q for q in np.linspace(0,1,9)],lambda q:ep*(1.05-.70*q))
        c=cr.rend(); la=lam.rend()*eau; O=O*(1-np.maximum(eau,c)); E=E*(1-np.maximum(eau,c)); Z=Z*(1-np.maximum(eau,c)); O=np.maximum(O,c); E=np.maximum(E,eau*(1-c)); Z=np.maximum(Z,np.maximum(bombe(c,ep*.8),eau*(1-c)*(.22+.42*bombe(la,ep*.55))))
    return O,E,Z
def bronze(h,m,email,eau_h,g=7):
    """les couleurs d'un bronze ancien : le fond brun, les reliefs dorés, l'émail des eaux"""
    R=np.random.default_rng(g); H,L=h.shape; n1=flou(R.normal(0,1,(H,L)),L*.022); n1/=n1.std(); n2=flou(R.normal(0,1,(H,L)),L*.0045); n2/=n2.std(); f=BRONZE_F*(1+.16*n1+.12*n2)[...,None]; o=BRONZE*(.62+.80*h+.06*n2)[...,None]; k=np.clip(h*1.25-.10,0,1)[...,None]; o=o*(1-k*.45)+OR*1.02*k*.45; C=f*(1-m[...,None])+o*m[...,None]; e=EMAIL+(EMAIL_C-EMAIL)*np.clip((eau_h-.22)/.42,0,1)[...,None]; C=C*(1-email[...,None])+e*email[...,None]*(1+.05*n1)[...,None]; ombre=flou(np.maximum(m,email),L*.006)*(1-np.maximum(m,email)); return C*(1-.55*ombre[...,None])
def polaire(F,N,r0,r1,tours):
    """une frise enroulée en cercle (r0 dedans, r1 dehors)"""
    y,x=(np.mgrid[:N,:N]+.5)/N*2-1; r=np.hypot(x,y); a=(np.arctan2(y,x)/(2*pi))%1; H,L=F.shape; j=((a*tours)%1*L).astype(int)%L; i=np.clip((r1-r)/(r1-r0)*H,0,H-1).astype(int); return np.where((r>r0)&(r<r1),F[i,j],0.)
# ---- les pièces
def tabard():
    """le bas du devanteau : la frise, de grandes vagues d'or, deux filets sur les côtés"""
    L,H=400,1000; t=Toile(L,H); O,E,Z=mer(L,H,[(L*.36,H*.560,L*.135,1,2.0),(L*.66,H*.625,L*.185,-1,1.6),(L*.36,H*.715,L*.215,1,1.5),(L*.68,H*.790,L*.165,-1,1.9)],L*.021); lam=np.clip((Z-.22)*3.2,0,1)*E*.9; k,_=frise_cle(128,192,4); F=Image.fromarray((k*255).astype('u1')).resize((int(L*.92),int(H*.090)),Image.LANCZOS); m=np.maximum(O,lam); y0=int(H*.880); m[y0:]=0; q=np.asarray(F,float)/255; m[y0:y0+q.shape[0],int(L*.04):int(L*.04)+q.shape[1]]=q
    for x in(.035,.965): t.trait([(L*x,0),(L*x,H)],L*.022)
    for x in(.080,.920): t.trait([(L*x,0),(L*x,H*.88)],L*.008)
    t.trait([(0,H*.988),(L,H*.988)],H*.014); m=np.maximum(m,t.rend()); fil('tabard',m,bombe(m,L*.012),OR)
def poitrine(L=480,H=720):
    """le haut du tabard : le trident d'or entre deux galons"""
    t=Toile(L,H); trident(t,L*.5,H*.24,H*.78,L*.215,L*.046)
    for x in(.030,.970): t.trait([(L*x,0),(L*x,H)],L*.040)
    for x in(.095,.905): t.trait([(L*x,0),(L*x,H)],L*.010)
    m=t.rend(); fil('poitrine',m,bombe(m,L*.016),OR)
def disque_coquille(N=320):
    """le médaillon à la coquille, pour les ceintures"""
    t=Toile(N,N); coquille(t,N*.5,N*.66,N*.36); a=np.linspace(0,2*pi,90); t.trait(np.c_[N*(.5+.455*np.cos(a)),N*(.5+.455*np.sin(a))],N*.040); m=t.rend(); h=bombe(m,N*.030); ecrit('coquille',bronze(h,m,np.zeros_like(h),h),h*.95,m)
def ecume(L=700,H=900):
    """le bas de la robe de la prêtresse : une gerbe de vagues, l'eau en fil turquoise, les crêtes et leur écume en fil d'or"""
    O,E,Z=mer(L,H,[(L*.60,H*.300,L*.095,1,2.0),(L*.40,H*.440,L*.115,-1,1.8),(L*.66,H*.520,L*.150,1,1.5),(L*.34,H*.660,L*.165,-1,1.4),(L*.62,H*.760,L*.190,1,1.4)],L*.0165); eau=np.clip((Z-.24)*3.6,0,1)*E*(1-O); m=np.maximum(O,E*.0+eau*.95); h=np.maximum(bombe(O,L*.010),eau*.7); c=OR*O[...,None]+c_(.020,.255,.300)*(1-O)[...,None]; fil('ecume',m,flou(h,.6),c)
def cape():
    """le bas de la grande cape : deux gerbes de vagues aux coins, la frise tout du long"""
    L,H=1400,1000; t=Toile(L,H); V=[]
    for s,x in((1,0),(-1,L)): V+=[(x+s*L*.115,H*.330,L*.040,-s,2.2),(x+s*L*.085,H*.445,L*.054,s,1.5),(x+s*L*.200,H*.560,L*.056,-s,2.4),(x+s*L*.095,H*.640,L*.074,s,1.3),(x+s*L*.290,H*.705,L*.050,s,2.8),(x+s*L*.170,H*.760,L*.060,-s,2.4),(x+s*L*.400,H*.785,L*.036,-s,3.0)]
    O,E,Z=mer(L,H,V,L*.0072); m=np.maximum(O,np.clip((Z-.22)*3.2,0,1)*E*.9); k,_=frise_cle(128,192,16); y0=int(H*.850); m[y0:]=0; q=np.asarray(Image.fromarray((k*255).astype('u1')).resize((L,int(H*.115)),Image.LANCZOS),float)/255; m[y0:y0+q.shape[0]]=q
    for x in(.010,.990): t.trait([(L*x,0),(L*x,H)],L*.010)
    t.trait([(0,H*.985),(L,H*.985)],H*.018); m=np.maximum(m,t.rend()); fil('cape',m,bombe(m,L*.0045),OR)
def ecu(N=1024):
    """le rond : la frise au bord, le trident, la mer d'émail, la coquille"""
    O,E,Z=mer(N,N,[(N*.690,N*.520,N*.072,-1,2.3),(N*.735,N*.600,N*.092,-1,1.5),(N*.285,N*.515,N*.108,1,1.5),(N*.415,N*.655,N*.070,1,2.6)],N*.0125,.655); y,x=(np.mgrid[:N,:N]+.5)/N*2-1; r=np.hypot(x,y); fond=np.clip((.52-y-.10*np.cos(x*5))/.02,0,1); O*=fond; E*=fond; Z*=fond; t=Toile(N,N); trident(t,N*.5,N*.145,N*.66,N*.150,N*.030); T=t.rend(); T*=1-np.clip(np.maximum(O,E)*2,0,1)*(y>.18); t=Toile(N,N); coquille(t,N*.5,N*.880,N*.105); C=t.rend(); m=np.maximum.reduce([O,T,C]); E=E*(1-np.maximum(T,C)); h=np.maximum.reduce([Z*(1-T)*(1-C),bombe(T,N*.012),bombe(C,N*.012)])
    k,_=frise_cle(128,192,1,False); F=polaire(k,N,.795,.945,40); b=np.maximum(F,((r>.955)&(r<.999)|(r>.755)&(r<.785)).astype(float)); dedans=(r<.755); m=np.where(dedans,m,b); E=np.where(dedans,E,0.); h=np.where(dedans,h,np.maximum(bombe(F,N*.004)*.75,(b>F)*.95)); m,E=flou(m,.7),flou(E,.7); ecrit('ecu',bronze(h,m,E,np.where(dedans,Z,0)),flou(h,.8),m,E)
def pavois(L=600,H=1280):
    """le grand bouclier : le trident en haut, la mer au milieu, la coquille en bas, la frise tout autour"""
    O,E,Z=mer(L,H,[(L*.735,H*.455,L*.115,-1,1.7),(L*.320,H*.470,L*.165,1,1.5),(L*.660,H*.590,L*.165,-1,1.7),(L*.315,H*.655,L*.135,1,1.9),(L*.640,H*.725,L*.105,-1,2.6)],L*.0165,.580); y,x=np.mgrid[:H,:L]; fond=np.clip((H*.800+L*.03*np.sin(x/L*9)-y)/(L*.02),0,1); O*=fond; E*=fond; Z*=fond; t=Toile(L,H); trident(t,L*.5,H*.115,H*.480,L*.215,L*.040); T=t.rend(); T*=1-np.clip(np.maximum(O,E)*2,0,1)*(y>H*.36); t=Toile(L,H); coquille(t,L*.5,H*.905,L*.150); C=t.rend(); m=np.maximum.reduce([O,T,C]); E=E*(1-np.maximum(T,C)); h=np.maximum.reduce([Z*(1-T)*(1-C),bombe(T,L*.016),bombe(C,L*.018)])
    b=L*.115; k,_=frise_cle(128,192,1,False); K=k.shape[0]; d=np.minimum.reduce([x,L-1-x,y,H-1-y]).astype(float); cote=np.minimum(x,L-1-x)<=np.minimum(y,H-1-y); pas=b*.66; s=np.where(cote,(y/pas)%1,(x/(L/round(L/pas)))%1); i=np.clip((d-b*.24)/(b*.60)*K,0,K-1).astype(int); F=np.where((d>b*.24)&(d<b*.84),k[K-1-i,(s*k.shape[1]).astype(int)%k.shape[1]],0.); jonc=((d<b*.17)|(d>b*.90)&(d<b*1.10)).astype(float); dedans=d>b*1.10; m=np.where(dedans,m,np.maximum(F,jonc)); E=np.where(dedans,E,0.); h=np.where(dedans,h,np.maximum(bombe(F,L*.006)*.75,jonc*.95)); m,E=flou(m,.7),flou(E,.7); ecrit('pavois',bronze(h,m,E,np.where(dedans,Z,0)),flou(h,.8),m,E)
def fibule(N=320):
    t=Toile(N,N); trident(t,N*.5,N*.17,N*.86,N*.225,N*.050); T=t.rend(); y,x=(np.mgrid[:N,:N]+.5)/N*2-1; r=np.hypot(x,y); b=((r>.88)|(r>.76)&(r<.81)).astype(float); m=np.maximum(T,b); h=np.maximum(bombe(T,N*.02),b*.9); ecrit('fibule',bronze(h,m,T*0,T*0),flou(h,.8),m)
def greve(L=512,H=900):
    """la jambière : la coquille sous le genou, deux longues volutes qui descendent le mollet"""
    t=Toile(L,H); coquille(t,L*.5,H*.225,L*.150)
    for s in(1,-1):
        X=lambda u:L*(.5+s*u); g=lambda Q,w:t.trait([(X(u),H*v) for u,v in Q],w); T=np.linspace(0,1,70)
        for a,z0,z1,w in((.150,.29,.90,.030),(.250,.20,.80,.026),(.340,.12,.70,.022)): q=[(a+.050*sin(pi*2*v+1.)-(a-.06)*v**2*.75,z0+(z1-z0)*v) for v in T]; g(q,lambda u,w=w:L*w*(1.1-.7*u)); x0,y0=q[0]; g([(x0-.052*(1-v)*cos(v*7.5)+.052,y0-.028*(1-v)*sin(v*7.5)) for v in T],lambda u,w=w:L*w*(.95-.45*u))
    for y,e in((.022,.030),(.060,.010),(.978,.030),(.942,.010)): t.trait([(0,H*y),(L,H*y)],H*e)
    for x in(.012,.988): t.trait([(L*x,0),(L*x,H)],L*.024)
    m=t.rend(); h=bombe(m,L*.012); ecrit('greve',bronze(h,m,m*0,m*0),flou(h,.8),m)
def volutes(L=768,H=768):
    """les rinceaux d'une armure : de longues lames d'eau qui s'enroulent"""
    O,E,Z=mer(L,H,[(L*.20,H*.18,L*.070,1,2.),(L*.62,H*.16,L*.075,-1,2.2),(L*.86,H*.36,L*.070,-1,2.2),(L*.36,H*.42,L*.085,1,2.4),(L*.70,H*.60,L*.085,-1,2.4),(L*.20,H*.68,L*.080,1,2.2),(L*.52,H*.86,L*.080,1,2.4),(L*.88,H*.88,L*.075,-1,2.2)],L*.0130); m=np.maximum(O,np.clip((Z-.3)*3,0,1)*E*.55); h=np.maximum(bombe(O,L*.012),Z*.55*E); ecrit('volutes',np.ones((H,L,3))*(.55+.45*h)[...,None],flou(h,.8),m,E*.0)
def rinceaux(N=1024):
    """les longs rinceaux d'une armure de parade : des tiges qui ondulent ; au creux de chaque courbe une vague s'enroule, des lames d'eau partent de son dos, l'émail la remplit. Se répète en miroir"""
    from PIL import Image as Im,ImageDraw as Dr; W=N*2; g=Im.new('L',(W,W),0); d=Dr.Draw(g); em=Im.new('L',(W,W),0); de=Dr.Draw(em); p=W/3; R=np.random.default_rng(4)
    def crosse(x,y,th,sg,l,r0,r1,w,v=None):      # une courbe dont la courbure se resserre : (départ, direction, sens, longueur, rayon au départ, à la fin), épaisseur w(t)
        n=int(l/2); t=np.linspace(0,1,n); k=1/(r0*(r1/r0)**(t**.75)); a=th+sg*np.cumsum(k)*l/n; X=x+np.cumsum(np.cos(a))*l/n; Y=y+np.cumsum(np.sin(a))*l/n
        for u,q,e in zip(X,Y,w(t)): d.ellipse((u-e,q-e,u+e,q+e),fill=255)
        return X,Y,a
    for c in range(3):
        xc=W*(c+.5)/3; sc=1 if c%2 else -1; A=p*.20; fx=lambda y:xc+sc*A*np.cos(np.pi*y/p*2); q=p/2
        for y in np.arange(-p,W+p,3): e=p*.017*(1+.25*np.sin(y/p*4*np.pi)); x=fx(y); d.ellipse((x-e,y-e,x+e,y+e),fill=255)
        for i in range(-1,8):      # une crosse par demi-onde, née à l'inflexion de la tige, enroulée dans le creux
            y0=(i+.25)*q; s_=sc*(1 if i%2 else -1); x0=fx(y0); pente=np.arctan2(1,-sc*A*np.sin(np.pi*y0/p*2)*np.pi/p*2); X,Y,a=crosse(x0,y0,pente,s_,p*1.32,p*.40,p*.045,lambda t:p*(.012+.030*np.sin(np.pi*np.clip(t*1.15,0,1))**1.3+.010*(t>.985)))
            n=len(X); m=int(n*.80); de.polygon([(float(u),float(v)) for u,v in zip(X[int(n*.12):m],Y[int(n*.12):m])],fill=255); e=p*.030; d.ellipse((X[-1]-e,Y[-1]-e,X[-1]+e,Y[-1]+e),fill=255)
            for k,l in((.16,.34),(.30,.30),(.44,.24),(.57,.17)): j=int(k*n); crosse(X[j],Y[j],a[j]-s_*.30,-s_,p*l,p*.34,p*.07,lambda t:p*.027*np.sin(np.pi*np.clip(.18+.82*t,0,1))**.8+1)
    r=lambda q:np.asarray(q.resize((N,N),1),float)/255; m=r(g); E=np.clip(r(em)-m,0,1); h=bombe(m,N*.010); ecrit('rinceaux',np.ones((N,N,3))*(.55+.45*h)[...,None],flou(h,.8),m,E)
def bords():
    m,h=frise_vagues(); fil('vague',m,h,BLEU); fil('vague-or',m,h,OR); m,h=frise_cle(); fil('cle-or',m,h,OR); fil('cle',m,h,BLEU)
if __name__=='__main__': T=dict(bords=bords,ecume=ecume,coquille=disque_coquille,poitrine=poitrine,tabard=tabard,cape=cape,ecu=ecu,pavois=pavois,fibule=fibule,greve=greve,volutes=volutes,rinceaux=rinceaux); [T[n]() for n in (sys.argv[1:] or T)]
