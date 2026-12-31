# monte_bat.py [noms] : range les bâtiments rendus (sortie/batiments) dans jeu/assets et donne leurs mesures pour js/sprites.js
# Le masque d'équipe garantit les couleurs : hors du masque, rien d'assez bleu pour basculer dans l'autre camp ; dedans, rien qui y échappe.
from PIL import Image,ImageFilter; import numpy as np,os,sys,json,colorsys; from couleurs import vif; S=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D=f'{S}/sortie/batiments/'; J=f'{S}/../jeu/assets/'
ECHELLE={'centre-ville':1.057,'caserne':.92,'archerie':.95,'ecurie':.99,'atelier-siege':.96,'forge':.95,'temple':.98,'maison':.95,'moulin':.95,'camp-bucherons':.95,'camp-mineurs':.97,'tour-guet':1.02,'ferme':.91,'champ':.91,'solariens/centre-ville':1.06,'solariens/forge':.96,'solariens/archerie':.98,'solariens/tour-guet':1.03,**{p+'port'+c:1.04 for p in('','solariens/') for c in('','-sud-est','-est','-nord-est','-nord','-nord-ouest','-ouest','-sud-ouest')}}   # taille dans le jeu : le débord à gauche suit debordImage (decor.js)
OMBRE=.62; FEN=(188,257); SAT=.32
P=json.load(open(D+'plans.json')) if os.path.exists(D+'plans.json') else {}
def hsl(c):
    c=c/255; mx=c.max(-1); mn=c.min(-1); d=mx-mn; l=(mx+mn)/2; s=np.where(d<1e-6,0,d/np.maximum(1e-6,np.where(l>.5,2-mx-mn,mx+mn))); r,g,b=c[...,0],c[...,1],c[...,2]; dd=np.maximum(d,1e-6)
    h=np.where(mx==r,((g-b)/dd)%6,np.where(mx==g,(b-r)/dd+2,(r-g)/dd+4))*60; return h,s,l
def rgb(h,s,l):
    c=(1-abs(2*l-1))*s; x=c*(1-abs((h/60)%2-1)); m=l-c/2; k=(h//60).astype(int)%6; z=0*c; T=[(c,x,z),(x,c,z),(z,c,x),(z,x,c),(x,z,c),(c,z,x)]; return np.stack([np.choose(k,[t[i] for t in T])+m for i in range(3)],-1)*255
def camp(R,eq,nom=''):
    """R : l'image développée (0 à 255) ; eq : le masque d'équipe (0 à 1)"""
    h,s,l=hsl(R); h0=h
    if nom.startswith('mages/'): h=np.where((eq<.35)&(h>232)&(h<264)&(s>.2),264,h)   # l'ardoise violette à l'ombre reste violette, jamais bleue
    fen=(h>=FEN[0])&(h<=FEN[1])
    hors=(eq<.35)&fen&(s>.24); s2=np.where(hors,.24,s)                                  # la pierre à l'ombre du ciel reste de la pierre
    ded=(eq>=.35)&(h>150)&(h<275)&(s>.18); h2=np.where(ded,np.clip(h,200,232),h); s2=np.where(ded,np.maximum(s2,.36),s2)   # une tuile est toujours une tuile
    return np.where((hors|ded|(h2!=h0))[...,None],rgb(h2,s2,l),R)
def prepare(nom):
    I=Image.open(D+nom+'.png').convert('RGBA'); E=np.asarray(Image.open(D+nom+'-equipe.png').convert('RGBA')).astype(float); eq=E[...,0]/255*(E[...,3]/255); A=np.asarray(I).astype(float); mx=A[...,:3].max(-1); w=1-np.clip((mx-3)/16,0,1); w*=eq<.05; a=A[...,3]*(1-w*(1-OMBRE)); a=np.where(w>.5,np.clip((a-13)*1.09,0,255),a); a[a<5]=0
    R=np.asarray(I.convert('RGB').filter(ImageFilter.UnsharpMask(.9,60,0))).astype(float); R=camp(vif(np.clip(R*1.04,0,255)/255,'bati')*255,eq,nom); I=Image.fromarray(np.dstack([np.clip(R,0,255),a]).round().astype(np.uint8),'RGBA'); return I,*P[nom][2:]
def monte(nom):
    I,ax,ay,pxm=prepare(nom)
    b=I.getbbox(); I=I.crop(b); ax-=b[0]; ay-=b[1]; os.makedirs(os.path.dirname(J+nom) or '.',exist_ok=True); I.save(J+nom+'.webp',quality=int(os.environ.get('QUALITE',90)),method=6,exact=False)
    m=pxm/13; g=lambda v:round(v/m,1); k=ECHELLE.get(nom,1); print(f"{nom}: bati('assets/{nom}.webp', {I.width}, {I.height}, {g(I.width)*k:.1f}, {round(ax)}, {round(ay)})   // {os.path.getsize(J+nom+'.webp')//1024} Ko ; monte à {g(ay)} px, descend à {g(I.height-ay)} px, déborde de {g(ax)} / {g(I.width-ax)} px",flush=True)
def rangee(nom,n):
    """plusieurs étapes côte à côte, même ancre : le chantier"""
    Q=[prepare(f'{nom}-{i}') for i in range(n)]; B=[q[0].getbbox() for q in Q]; ax,ay,pxm=Q[0][1:]; x0=min(b[0] for b in B)-1; y0=min(b[1] for b in B)-1; w=max(b[2] for b in B)+1-x0; h=max(b[3] for b in B)+1-y0; W=Image.new('RGBA',(w*n,h))
    for i,q in enumerate(Q): c=Image.new('RGBA',(w,h)); c.paste(q[0],(-x0,-y0)); W.paste(c,(i*w,0))
    W.save(J+nom+'.webp',quality=int(os.environ.get('QUALITE',90)),method=6); print(f"{nom}: bati('assets/{nom}.webp', {w}, {h}, {w/pxm*13*ECHELLE.get(nom,1):.1f}, {round(ax-x0)}, {round(ay-y0)})   // {n} cases, {os.path.getsize(J+nom+'.webp')//1024} Ko",flush=True)
for n in () if __name__!='__main__' else (sys.argv[1:] or [k for k in P if os.path.exists(D+k+'.png') and k!='essai' and not k.split('/')[-1].startswith(('chantier','champ'))]+['chantier-grand','chantier-petit','champ','solariens/champ','solariens/chantier-grand','solariens/chantier-petit']): rangee(n,3) if n.split('/')[-1].startswith(('chantier','champ')) else monte(n)
