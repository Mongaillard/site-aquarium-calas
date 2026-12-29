# vignettes.py [<planche>…] : les 126 vignettes de l'album, chacune une petite scène — une troupe, une bête, un bâtiment ou
# un objet de nos quatre peuples, posé dans un vrai décor du jeu. Planches 3 × 3 de cases de 320 px : jeu/assets/collections/<planche>.webp
#   sources (sortie/) : troupes/<nom>/<geste>_<vue>_<image>.png, portraits/, affiches/, decors/ (photos du jeu, sans l'interface : decors.mjs), objets/ (objets3d.py)
import sys,os,random,math
import numpy as np
from PIL import Image,ImageFilter,ImageDraw,ImageOps
ICI=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SO=ICI+'/sortie/'; JEU=os.path.dirname(ICI)+'/jeu/assets/'; N=480
def ouvre(*l):
    for f in l:
        if os.path.exists(f): return Image.open(f).convert('RGBA')
    raise FileNotFoundError(l[0])
def T(nom,geste='attaque_1',k=.5,**q):   # une troupe en action : k, l'instant du geste (0 à 1)
    import glob; l=sorted(glob.glob(f'{SO}troupes/{nom}/{geste}_*.png')); l=[f for f in l if 'h_' not in f.split('/')[-1]]; assert l,(nom,geste); return dict(im=lambda:ouvre(l[min(len(l)-1,int(k*len(l)))]),sol=True,**q)
def P(nom,**q): return dict(im=lambda:ouvre(f'{SO}affiches/portrait-{nom}.png',f'{SO}portraits/portrait-{nom}.png'),buste=True,**q)
def B(nom,part=None,**q):   # un bâtiment ; part : (rang, nombre) pour une planche de plusieurs images
    def im(): i=ouvre(f'{JEU}{nom}.webp'); return i if not part else i.crop((i.width*part[0]//part[1],0,i.width*(part[0]+1)//part[1],i.height))
    return dict(im=im,bat=True,**q)
def O(nom,**q): return dict(im=lambda:ouvre(f'{SO}objets/{nom}.png',f'{SO}icones/{nom}.png'),sol=True,**q)
def premul(im,t): a=np.asarray(im.convert('RGBA')).astype('f4')/255; a[...,:3]*=a[...,3:]; b=np.stack([np.asarray(Image.fromarray(a[...,c]).resize(t,Image.LANCZOS)) for c in range(4)],-1).clip(0,1); return b
def flou(a,r):   # un flou gaussien, en flottants, axe par axe
    a=np.asarray(a,'f4')
    if r<.2: return a
    n=int(3*r+1); k=np.exp(-(np.arange(-n,n+1)/r)**2/2).astype('f4'); k/=k.sum()
    for ax in(0,1):
        L=a.shape[ax]; m=L+2*n; p=[(0,0)]*a.ndim; p[ax]=(n,n); q=np.pad(a,p,mode='edge'); f=np.fft.rfft(k,m); f=f.reshape([-1 if i==ax else 1 for i in range(a.ndim)]); v=np.fft.irfft(np.fft.rfft(q,axis=ax)*f,m,axis=ax); a=np.take(v,range(2*n,2*n+L),axis=ax).astype('f4')
    return a
def nuage(g,r,e=1.): q=np.random.RandomState(g).rand(N,N).astype('f4'); a=sum(flou(q,r/2**i)*0+ (lambda f:(f-f.min())/(f.max()-f.min()))(flou(q,r/2**i))*.5**i for i in range(3)); return ((a-a.min())/(a.max()-a.min()))**e
Y,X=np.mgrid[0:N,0:N].astype('f4')/N
CIEL={'jour':((.36,.58,.86),(.93,.90,.78)),'soir':((.34,.36,.60),(1.,.70,.36)),'marais':((.30,.38,.36),(.86,.78,.50)),'etoiles':((.13,.10,.36),(.66,.50,.86)),'froid':((.42,.58,.80),(.93,.95,.98)),'nuit':((.030,.045,.13),(.17,.19,.42))}
def capitale(p,ciel,x=.5,z=1.25,b=3.,v=.24):   # le ciel, et la capitale du peuple au loin
    h,l=(np.array(c,'f4') for c in CIEL[ciel]); f=h+(l-h)*(Y[...,None]/.80).clip(0,1)**1.3; n=nuage(len(p)*7+3,60,1.6)[...,None]*(1-Y[...,None]*.7); f=f+(np.minimum(1,l*1.12)-f)*n*.65
    if b<1: so=np.array({'atlante':(.42,.46,.20),'solarien':(.72,.50,.28),'orque':(.36,.30,.17),'mage':(.40,.40,.34)}[p],'f4')*(.70+.45*nuage(3,9))[...,None]*(1.15-.5*Y[...,None]); k=((Y-.74)/.05).clip(0,1)[...,None]; f=f*(1-k)+so*k   # le sol, jusqu'à l'horizon
    im=ouvre(f'{SO}affiches/{p}-fond.png'); im=im.crop(im.getbbox()); t=int(N*z); im=premul(im,(t,int(t*im.height/im.width))); H=im.shape[0]; F=np.zeros((N,N,4),'f4'); x0=int(N*x-t/2); y0=int(N*.98-H*.86)
    sx,sy=max(0,-x0),max(0,-y0); ex,ey=min(t,N-x0),min(H,N-y0); F[y0+sy:y0+ey,x0+sx:x0+ex]=im[sy:ey,sx:ex]; q=(F[...,:3].max(-1)>.055*np.maximum(F[...,3],.01))|(Y<.62); F*=flou(q,1.)[...,None]; F=flou(F,b); F[...,:3]=F[...,:3]*(1-v)+l*F[...,3:]*v; f=f*(1-F[...,3:])+F[...,:3]
    s=((Y-.80)/.2).clip(0,1)[...,None]*.55 if b>1 else 0; return f*(1-s)+np.array((.16,.12,.08),'f4')*s
def decor(nom,cx=.5,cy=.5,z=1.5,b=1.1):   # une photo du jeu ; z : le grossissement
    im=ouvre(f'{SO}decors/{nom}.png').convert('RGB'); L=im.width/z; x0,y0=min(max(0,cx*im.width-L/2),im.width-L),min(max(0,cy*im.height-L/2),im.height-L); a=np.asarray(im.resize((N,N),Image.LANCZOS,(x0,y0,x0+L,y0+L))).astype('f4')/255; f=flou(a,b*1.0); g=flou(a,b*3.2); k=((.55-Y)/.5).clip(0,1)[...,None]; return f*(1-k)+g*k
def etabli(c=(.20,.10,.05),l=(.52,.30,.13)):   # un velours ou un cuir sous une lampe
    r=np.hypot(X-.42,Y-.36)[...,None]; n=nuage(5,22)[...,None]; f=np.array(l,'f4')*(1-r*1.15).clip(0,1)+np.array(c,'f4')*(r*1.15).clip(0,1); return f*(.86+.28*n)
def poser(f,q):
    im=q['im'](); im=im.crop(im.getbbox()); 
    if q.get('rogne'): a,b,c,d=q['rogne']; im=im.crop((int(a*im.width),int(b*im.height),int(c*im.width),int(d*im.height)))
    if q.get('miroir'): im=ImageOps.mirror(im)
    h=q.get('h',.80 if not q.get('buste') else .96); e=h*N/im.height
    if q.get('l') : e=q['l']*N/im.width
    w_,h_=max(1,int(im.width*e)),max(1,int(im.height*e)); a=premul(im,(w_,h_))
    if e>1.05: b=flou(a,1.6); a=(a+(a-b)*.55).clip(0,1); a[...,:3]=np.minimum(a[...,:3],a[...,3:])
    x,y=q.get('x',.5),q.get('y',.93 if not q.get('buste') else 1.02); x0,y0=int(x*N-w_/2),int(y*N-h_); F=np.zeros((N,N,4),'f4'); sx,sy=max(0,-x0),max(0,-y0); ex,ey=min(w_,N-x0),min(h_,N-y0); F[y0+sy:y0+ey,x0+sx:x0+ex]=a[sy:ey,sx:ex]
    if q.get('sol') and q.get('ombre',True):   # l'ombre portée : la silhouette couchée vers la droite
        S=Image.fromarray((F[...,3]*255).astype('u1')); yb=min(N-1,y0+h_-int(.045*h_)); c,s=.30,.62; S=S.transform((N,N),Image.AFFINE,(1,s/c,-yb*s/c,0,1/c,yb-yb/c),Image.BILINEAR); o=flou(np.asarray(S).astype('f4')/255,5)*.50; f=f*(1-o[...,None])
        r=np.exp(-((X*N-x*N)/(w_*.34))**2-((Y*N-yb)/(h_*.045))**2)*.34; f=f*(1-r[...,None])
    if q.get('spectre'):   # un fantôme : une lueur, plus de matière
        g=(F[...,:3]@np.array((.35,.5,.15),'f4')); c=np.array(q['spectre'],'f4'); k=F[...,3]*(.40+.55*(1-Y)); h2=flou(F[...,3],16); f=f+(1-f)*(h2[...,None]*c*.55); v=(c*(.25+1.5*g[...,None])+.25*g[...,None]).clip(0,1); return f*(1-k[...,None]*.80)+v*k[...,None]*.80
    if q.get('teinte') is not None: F[...,:3]*=np.array(q['teinte'],'f4')
    if q.get('contre',True):   # un liseré de lumière d'en haut à gauche, un bord d'ombre : elle se détache du décor
        m=F[...,3]; d=np.roll(np.roll(m,3,0),3,1); li=((m-d).clip(0,1)*m)[...,None]*q.get('bord',.24); c=np.array(q.get('lueur',(1.,.90,.70)),'f4'); F[...,:3]=np.minimum(F[...,3:],F[...,:3]+li*c); f=f*(1-(flou(m,9)*(1-m))[...,None]*.38)
    return f*(1-F[...,3:])+F[...,:3]
def neige(f,g,n=70):
    q=random.Random(g); L=Image.new('L',(N,N),0); d=ImageDraw.Draw(L)
    for _ in range(n): x,y,r=q.random()*N,q.random()*N,q.choice((1.4,2,2.8,4)); d.ellipse((x-r,y-r,x+r,y+r),fill=int(255*q.uniform(.5,1)))
    a=flou(np.asarray(L).astype('f4')/255,1.0)[...,None]; return f+(1-f)*a*.95
def braises(f,g,n=26,c=(1.,.55,.12)):
    q=random.Random(g); L=Image.new('L',(N,N),0); d=ImageDraw.Draw(L)
    for _ in range(n): x,y,r=q.random()*N,(1-q.random()**1.5)*N,q.choice((1.2,1.8,2.6)); d.ellipse((x-r,y-r,x+r,y+r),fill=255)
    a=np.asarray(L).astype('f4')/255; return f+(1-f)*((flou(a,1.)+flou(a,6)*2.2).clip(0,1))[...,None]*np.array(c,'f4')
def brume(f,g,c=(.8,.85,.9),k=.5): n=nuage(g,70,1.2)*((Y-.35)/.65).clip(0,1); return f+(np.array(c,'f4')-f)*(n*k)[...,None]
def finir(f,heure):
    r=np.hypot(X-.5,Y-.46); l=(f@np.array((.3,.6,.1),'f4'))[...,None]
    if heure=='nuit': k=((f[...,:1]-1.55*f[...,2:]-.20)/.42).clip(0,1)*(f[...,1:2]>.12); k=np.maximum(k,((f[...,:1]-.90)/.06).clip(0,1)*((f[...,:1]-f[...,2:]-.22)/.12).clip(0,1)); k=np.maximum(k,(flou(k,9)*2.2-.5).clip(0,1)*((l-.52)/.12).clip(0,1)); f=(l+(f-l)*.66)*np.array((.46,.56,.92),'f4')*(1-k)+(f*(1-.75*np.clip((f[...,1:2]-.62)/.12,0,1))+np.array((1.25,.92,.26),'f4')*.75*np.clip((f[...,1:2]-.62)/.12,0,1))*np.array((1.06,.80,.60),'f4')*k; ch=np.exp(-(((X-.12)/.55)**2+((Y-1.)/.55)**2))[...,None]; f=f+ch*(l*.75+.02)*np.array((1.,.45,.10),'f4')*1.1
    if heure=='soir': f=f*np.array((1.08,.96,.80),'f4')+np.exp(-(((X-.1)/.6)**2+((Y-.05)/.5)**2))[...,None]*np.array((.20,.12,.03),'f4')
    if heure=='froid': f=(l+(f-l)*.90)*np.array((.95,1.0,1.08),'f4')+.02
    f=(l*0+f); m=.5; f=m+(f-m)*1.07; l=(f@np.array((.3,.6,.1),'f4'))[...,None]; f=l+(f-l)*1.10; v=1-.50*((r-.38)/.40).clip(0,1)[...,None]**1.6; return (f*v).clip(0,1)
def scene(fond,*L,heure='jour',neige_=0,braises_=0,brume_=None,g=1):
    f=fond.copy()
    for q in L: f=poser(f,dict(bord=.62,lueur=(.80,1.,1.30),**q) if heure=='nuit' and 'bord' not in q else q)
    if brume_: f=brume(f,g,*brume_)
    f=finir(f,heure)
    if neige_: f=neige(f,g,neige_)
    if braises_: f=braises(f,g,braises_)
    return Image.fromarray((f*255).round().astype('u1')).resize((320,320),Image.LANCZOS)
def monte(nom):
    from vignettes_scenes import PLANCHES
    G=Image.new('RGB',(960,960))
    for i,(cle,s) in enumerate(PLANCHES[nom]()):
        try: G.paste(scene(*s[0],g=i+11,**s[1]),(i%3*320,i//3*320))
        except FileNotFoundError as e: print('MANQUE',nom,cle,str(e)[-60:])
    os.makedirs(JEU+'collections',exist_ok=True); f=f'{JEU}collections/{nom}.webp' if not os.environ.get('ESSAI') else os.environ['ESSAI']+f'/{nom}.png'; G.save(f,**({} if f.endswith('png') else dict(quality=86,method=6))); print('fait',nom,os.path.getsize(f)//1024,'Ko',flush=True)
if __name__=='__main__':
    from vignettes_scenes import PLANCHES
    for n in sys.argv[1:] or PLANCHES: monte(n)
