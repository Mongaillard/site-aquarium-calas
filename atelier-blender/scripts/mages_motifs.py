# mages_motifs.py : les motifs des Astréens. Une frise de lunes et d'étoiles, la carte du ciel des capes, les phases de la lune des tabards, l'astrolabe gravé des armures et du grand bouclier rond.
# Écrit broderies/mag-*.png (la couleur) et mag-*-rel.png (rouge : la hauteur ; vert : où est le motif ; bleu : l'émail).   ($PY mages_motifs.py [nom...], hors de Blender)
import sys,numpy as np
from math import sin,cos,pi
from PIL import Image
from scipy.ndimage import gaussian_filter as flou
from atlantes_motifs import Toile,bombe,D,c_
OR=c_(.56,.330,.095); ARGENT=c_(.50,.53,.60); NUIT=c_(.012,.020,.085); EMAIL=c_(.030,.020,.115); CLAIR=c_(.30,.55,.90)
def ecrit(nom,coul,h,m,email=None):
    email=np.zeros_like(h) if email is None else email; Image.fromarray((np.clip(coul,0,1)*255).astype('u1')).save(f'{D}/mag-{nom}.png'); Image.fromarray((np.clip(np.stack([h,m,email],-1),0,1)*255).astype('u1')).save(f'{D}/mag-{nom}-rel.png'); print(nom,h.shape,'motif',round(float(m.mean()),2),flush=True)
def fil(nom,m,h,coul=OR,graine=1):
    R=np.random.default_rng(graine); g=flou(R.normal(0,1,h.shape),(.6,1.8)); g/=g.std(); ecrit(nom,coul*(.62+.45*h+.055*g)[...,None],np.clip(h*.95+.05*g*m,0,1),m)
def etoile(t,x,y,r,n=8,creux=.36,court=.62,tour=0.,v=255):
    """une étoile à n branches, une longue, une courte ; chaque branche est une lame"""
    P=[]; 
    for i in range(2*n): a=-pi/2+tour+pi*i/n; k=(1. if i%4==0 else court) if i%2==0 else creux*(.62 if n>6 else 1.); P.append((x+cos(a)*r*k,y+sin(a)*r*k))
    t.plein(P,v)
def lune(t,x,y,r,s=1,v=255):
    """un croissant : le disque moins un disque décalé (s : de quel côté il s'ouvre)"""
    A=np.linspace(-pi*.74,pi*.74,60); ex=[(x-s*cos(a)*r,y+sin(a)*r) for a in A]; b0,b1=ex[0],ex[-1]; h=abs(b1[1]-b0[1])/2; dedans=[(b0[0]-s*r*.94*max(0.,1-((b0[1]*(1-q)+b1[1]*q-y)/h)**2)**.5,b0[1]*(1-q)+b1[1]*q) for q in np.linspace(1,0,50)]
    t.plein(ex+dedans,v)
def rayons(t,x,y,r0,r1,n,e,v=255):
    for i in range(n): a=2*pi*i/n; k=1. if i%2==0 else .72; t.trait([(x+cos(a)*r0,y+sin(a)*r0),(x+cos(a)*(r0+(r1-r0)*k),y+sin(a)*(r0+(r1-r0)*k))],lambda q:e*(1.25-1.1*q),v)
def cercle(t,x,y,r,e,v=255,a0=0,a1=2*pi): A=np.linspace(a0,a1,max(40,int(r*.9))); t.trait(np.c_[x+np.cos(A)*r,y+np.sin(A)*r],e,v)
def frise(P=256,H=192,k=4):
    t=Toile(P*(k+2),H)
    for i in range(k+2):
        x=(i+.25)*P; lune(t,x,H*.50,H*.225,1 if i%2 else -1); etoile(t,(i+.75)*P,H*.50,H*.245,8); [etoile(t,(i+j)*P,H*yy,H*.050,4) for j,yy in((.0,.34),(.0,.66),(.5,.34),(.5,.66))]
        [t.d.ellipse([((i+j)*P-H*.030)*3,(H*.5-H*.030)*3,((i+j)*P+H*.030)*3,(H*.5+H*.030)*3],fill=255) for j in(0,.5)]
    for y,e in((.060,.060),(.155,.024),(.845,.024),(.940,.060)): t.trait([(0,H*y),(P*(k+2),H*y)],H*e)
    m=t.rend()[:,P:-P]; return m,bombe(np.tile(m,(1,3)),H*.040)[:,P*k:2*P*k]
CIEL=[[(.18,.73),(.30,.68),(.40,.72),(.52,.67),(.66,.70),(.74,.79)],[(.875,.47),(.915,.38),(.865,.30),(.90,.21),(.83,.17)],[(.125,.50),(.090,.41),(.135,.32),(.10,.24),(.19,.18)],[(.40,.88),(.52,.84),(.62,.89),(.74,.90)],[(.12,.90),(.20,.84),(.28,.88)],[(.14,.10),(.24,.07),(.30,.11)],[(.70,.08),(.80,.10),(.86,.06)]]
def cape(L=1024,H=1536):
    """la carte du ciel : le grand astre aux seize rayons, le croissant dessous, sept constellations, une bordure de lunes"""
    t=Toile(L,H); a,b=.5*L,.40*H; etoile(t,a,b,L*.215,16,.60,.70); cercle(t,a,b,L*.250,5); cercle(t,a,b,L*.268,10); rayons(t,a,b,L*.285,L*.345,32,9); t.d.ellipse([(a-L*.075)*3,(b-L*.075)*3,(a+L*.075)*3,(b+L*.075)*3],fill=0); etoile(t,a,b,L*.060,8)
    R=np.random.default_rng(5)
    for C in CIEL:
        P=[(x*L,y*H) for x,y in C]; [t.trait([p,q],4.5) for p,q in zip(P,P[1:])]; [etoile(t,x,y,L*(.030 if i%2==0 else .021),4 if i%2 else 8,court=.55) for i,(x,y) in enumerate(P)]
    for _ in range(90):
        x,y=R.uniform(.10,.90)*L,R.uniform(.04,.93)*H
        if np.hypot(x-a,y-b)>L*.37 and min(np.hypot(x-u*L,y-v*H) for C in CIEL for u,v in C)>L*.05: etoile(t,x,y,R.uniform(.006,.013)*L,4)
    m0,_=frise(256,192,4); w=int(L*.062); l=np.asarray(Image.fromarray((m0*255).astype('u1')).resize((int(w*5.333),w),Image.LANCZOS),float)/255; m=t.rend(); r=np.tile(l,(1,8))
    m[-w:,:]=r[:,:L]; c=np.rot90(r)[:H]; m[:H-w,:w]=c[:H-w,::-1]; m[:H-w,-w:]=c[:H-w]
    return m,bombe(m,7)
def chap(L=1024,H=1024):
    """le chapeau : une ronde de lunes au-dessus du ruban, puis des étoiles et des constellations de plus en plus rares vers la pointe ; se raccorde en largeur"""
    t=Toile(L,H); R=np.random.default_rng(12)
    for i in range(4): x=L*(i+.5)/4; Y=H*.835; (lune(t,x,Y,L*.050,1 if i%2 else -1) if i%2 else etoile(t,x,Y,L*.068,8)); etoile(t,L*i/4 if i else 6,Y,L*.022,4)
    for e,w in((.925,5),(.905,2.5),(.745,2.5)): t.trait([(0,H*e),(L,H*e)],w)
    for C in(((.10,.64),(.19,.58),(.27,.66),(.36,.60)),((.58,.66),(.66,.57),(.77,.62),(.88,.56)),((.30,.42),(.40,.36),(.47,.44)),((.70,.40),(.78,.31),(.90,.37))):
        t.trait([(x*L,y*H) for x,y in C],2.5); [etoile(t,x*L,y*H,L*(.020+.010*(k%2)),4 if k%2 else 8) for k,(x,y) in enumerate(C)]
    for x,y,r,n in((.50,.55,.042,8),(.05,.44,.036,8),(.55,.26,.040,8),(.18,.27,.034,8),(.86,.16,.036,8),(.36,.13,.036,8)): etoile(t,x*L,y*H,r*L,n)
    for _ in range(34): etoile(t,R.uniform(.03,.97)*L,R.uniform(.04,.72)*H,L*R.uniform(.006,.012),4)
    m=t.rend(); return m,bombe(m,6)
def pan(L=384,H=1152,phases=(0,1,2,3,4)):
    """les phases de la lune, de haut en bas, une étoile entre chacune ; l'astre en bas"""
    t=Toile(L,H); x=L*.5; r=L*.155; pas=L*.405; y0=L*.345
    for i,g in enumerate(phases):
        Y=y0+i*pas
        if g==2: t.d.ellipse([(x-r)*3,(Y-r)*3,(x+r)*3,(Y+r)*3],fill=255); cercle(t,x,Y,r*1.24,4)
        elif g in(1,3): s=1 if g==1 else -1; A=np.linspace(-pi/2,pi/2,40); t.plein([(x-s*cos(a_)*r,Y+sin(a_)*r) for a_ in A]+[(x+s*cos(a_)*r*.30,Y+sin(a_)*r) for a_ in A[::-1]]); cercle(t,x,Y,r*1.24,3)
        else: lune(t,x+(r*.1 if g==0 else -r*.1),Y,r*1.0,1 if g==0 else -1); cercle(t,x,Y,r*1.24,3)
        if i<len(phases)-1: etoile(t,x,Y+pas/2,L*.050,8)
        for s in(-1,1): etoile(t,x+s*L*.265,Y-pas/2,L*.032,4)
    Y=H-L*.465; etoile(t,x,Y,L*.245,16,.60,.66); cercle(t,x,Y,L*.290,5); [etoile(t,x+s*L*.32,Y+e*L*.30,L*.034,4) for s in(-1,1) for e in(-1,1)]
    for s in(-1,1): t.trait([(x+s*L*.480,0),(x+s*L*.480,H)],9); t.trait([(x+s*L*.435,0),(x+s*L*.435,H)],3.5)
    t.trait([(0,H*.990),(L,H*.990)],12); t.trait([(0,H*.968),(L,H*.968)],4); m=t.rend(); return m,bombe(m,6)
def ciel_grave(L=768):
    """l'astrolabe qui couvre les plates : des cercles qui se croisent, des étoiles à leurs rencontres (se répète en miroir)"""
    t=Toile(L,L); o=Toile(L,L); c=L*.5
    for r,e in((.150,5),(.172,2.5),(.330,3.5),(.470,7),(.500,3)): cercle(t,c,c,L*r,e)
    for x,y in((0,0),(1,0),(0,1),(1,1)):
        for r,e in((.200,6),(.226,3),(.360,3)): cercle(t,x*L,y*L,L*r,e)
        etoile(o,x*L,y*L,L*.150,16,.58,.68)
    for i in range(24): a=2*pi*i/24; t.trait([(c+cos(a)*L*.485,c+sin(a)*L*.485),(c+cos(a)*L*(.455 if i%2 else .435),c+sin(a)*L*(.455 if i%2 else .435))],3.5)
    etoile(o,c,c,L*.125,8,.40,.62)
    for i in range(8): a=2*pi*i/8+pi/8; etoile(o,c+cos(a)*L*.330,c+sin(a)*L*.330,L*.034,4)
    for i in range(4): a=pi/2*i; lune(o,c+cos(a)*L*.400,c+sin(a)*L*.400,L*.030,1 if i%2 else -1)
    g,d=t.rend(),o.rend(); h=np.maximum(bombe(g,3)*.62,bombe(d,9)); return h,d,np.maximum(g,d)
def ecu(L=1024):
    """le grand bouclier rond : l'astre au centre, le cercle des phases de la lune, le cercle des étoiles, l'émail de nuit entre les ors"""
    t=Toile(L,L); c=L*.5
    for r,e in((.485,20),(.445,6),(.300,12),(.275,5),(.105,8)): cercle(t,c,c,L*r,e)
    etoile(t,c,c,L*.262,16,.52,.72); d=Toile(L,L); d.d.ellipse([(c-L*.098)*3]*2+[(c+L*.098)*3]*2,fill=255); m=t.rend()*(1-d.rend()); q=Toile(L,L); etoile(q,c,c,L*.080,8)
    for i in range(8):
        a=2*pi*i/8-pi/2; x,y=c+cos(a)*L*.372,c+sin(a)*L*.372; r=L*.046; g=(i+4)%8
        if g==4: q.d.ellipse([(x-r)*3,(y-r)*3,(x+r)*3,(y+r)*3],fill=255)
        elif g==0: cercle(q,x,y,r,5)
        elif g in(1,7): lune(q,x,y,r*1.05,1 if g==1 else -1)
        else: s=1 if g<4 else -1; A=np.linspace(-pi/2,pi/2,40); k=0. if g in(2,6) else .45; q.plein([(x-s*cos(u)*r,y+sin(u)*r) for u in A]+[(x+s*cos(u)*r*k,y+sin(u)*r) for u in A[::-1]])
        b=a+pi/8; etoile(q,c+cos(b)*L*.372,c+sin(b)*L*.372,L*.034,8)
    m=np.maximum(m,q.rend()); Y,X=np.mgrid[:L,:L]; R=np.hypot(X-c,Y-c)/L; e=((R<.440)&(R>.306)|(R<.270)|(R<.100))*(1-m); return m,e,np.maximum(bombe(m,10),e*(.20+.06*np.cos(R*160)))
def metal(m,e,h,g=3,fond=ARGENT*.62):
    R=np.random.default_rng(g); n=flou(R.normal(0,1,h.shape),h.shape[0]*.02); n/=n.std(); C=fond*(1+.10*n)[...,None]*(1-m[...,None])+OR*(.62+.62*h)[...,None]*m[...,None]; return C*(1-e[...,None])+(EMAIL*(.75+.5*h+.08*n)[...,None])*e[...,None]
TOUT={'frise':lambda:fil('frise',*frise()),'frise-ar':lambda:fil('frise-ar',*frise(),ARGENT),'cape':lambda:fil('cape',*cape()),'pan':lambda:fil('pan',*pan()),'chap':lambda:fil('chap',*chap()),'pan-court':lambda:fil('pan-court',*pan(384,850,(1,2,3))),'pan-ar':lambda:fil('pan-ar',*pan(),ARGENT),
 'ciel':lambda:(lambda h,d,m:ecrit('ciel',np.clip(np.stack([m]*3,-1)*.5+.3,0,1),h,d))(*ciel_grave()),'ecu':lambda:(lambda m,e,h:ecrit('ecu',metal(m,e,h),h,m,e))(*ecu())}
if __name__=='__main__': [TOUT[n]() for n in(sys.argv[1:] or TOUT)]
