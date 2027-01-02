# compare360.py <nom> [gestes] [sortie.png] : la troupe légère à côté de la vraie, même côté, même instant. Le contrôle à l'œil avant de livrer.
#   La vraie : les planches du jeu (jeu/assets/troupes/<nom>-<geste>.webp), agrandies ; rien à calculer. Rangées par deux : au-dessus l'atelier, dessous le modèle.
#   gestes : marche:1.3,attaque (les côtés, 0 de face à 4 de dos ; 1 et 3 si rien n'est dit) ; tous sans rien. DOSSIER ; IMAGES=4 (par geste) ZOOM=3
from regarde360 import *; from PIL import ImageDraw
ELEV_=40.      # la caméra des planches (studio.py)
def compare(nom,quoi='',D=None,K=4,Z_=3.):
    base=f'{os.path.dirname(os.path.dirname(os.path.abspath(__file__)))}/../jeu/assets'; D=D or f'{base}/vue360'; m=lit(nom,D); t=json.load(open(f'{base}/troupes/{nom}.json'))['clips']; L_=[]; A=[];B=[]
    for g in (quoi.split(',') if quoi else m['r']['gestes']):
        g,*v=g.split(':'); d,n,_,bo,_=m['r']['gestes'][g]; c=t[g]; N,w,h=c['images'],c['cellW'],c['cellH']; P_=Image.open(f'{base}/troupes/{nom}-{g}.webp').convert('RGBA'); H=round(h*Z_)
        for k in map(int,(v[0] if v else '1.3').split('.')):
            r=[]; col=c.get('colonnes',[dict(x=j*w,l=w,ancre=w//2) for j in range(5)])[k]; l_,an=col['l'],col['ancre']; w=max(l_+8,40)
            for i in sorted({int(x) for x in np.linspace(0,N-(N/K if bo else 1),K)}):
                f=Image.new('RGBA',(w,h),(100,128,58,255)); q=P_.crop((col['x'],i*h,col['x']+l_,i*h+h)); A.append(np.asarray(q)[np.asarray(q)[...,3]>128][:,:3]); f.alpha_composite(q,(4,0)); W=round(w*Z_); f=f.convert('RGB').resize((W,H),Image.BICUBIC)
                P,no=pose(m,g,i*n/N if bo else i*(n-1)/max(1,N-1)); de=round((4+an-w/2)*Z_); a=np.asarray(vue(P,no,m['T'],-45*k,ELEV_,W+2*abs(de),H,51.3*Z_*m['r']['echelle'],c['ancreY']/h,m['uv'],m['image']))[:,abs(de)-de:abs(de)-de+W];      # (dessiné plus large, puis recadré comme la planche : sinon une arme tendue se coupe au bord)
                B.append(a[np.abs(a.astype(int)-(100,128,58)).max(2)>6]); r.append((f,Image.fromarray(a)))
            L_.append((f'{g} {k}',r))
    S=Image.new('RGB',(max(sum(f.width for f,_ in r) for _,r in L_),sum(2*r[0][0].height for _,r in L_)),(60,60,60)); y=0; e=ImageDraw.Draw(S)
    for nom_,r in L_:
        x=0
        for f,a in r: S.paste(f,(x,y)); S.paste(a,(x,y+f.height)); x+=f.width
        e.text((5,y+4),nom_,fill='white'); y+=2*r[0][0].height
    A,B=np.concatenate(A),np.concatenate(B); print(nom,'clarté 10/50/90/98 : planche',np.percentile(A.max(1),[10,50,90,98]).round().tolist(),'modèle',np.percentile(B.max(1),[10,50,90,98]).round().tolist(),'surface modèle / planche',round(len(B)/Z_**2/len(A),2)); return S
def clarte(nom,D=None,gestes=('marche','repos'),K=2):
    """la clarté moyenne du modèle, à l'écran, rapportée à celle de ses planches (1 : pareil), les cinq côtés"""
    base=f'{os.path.dirname(os.path.dirname(os.path.abspath(__file__)))}/../jeu/assets'; m=lit(nom,D or f'{base}/vue360'); t=json.load(open(f'{base}/troupes/{nom}.json'))['clips']; R_=[]
    for g in gestes:
        if g not in m['r']['gestes']: continue
        n=m['r']['gestes'][g][1]; c=t[g]; N,w,h=c['images'],c['cellW'],c['cellH']; P_=np.asarray(Image.open(f'{base}/troupes/{nom}-{g}.webp').convert('RGBA')); col=c.get('colonnes',[dict(x=j*w,l=w,ancre=w//2) for j in range(5)])
        for k in range(5):
            for i in range(0,N,max(1,N//K)):
                q=P_[i*h:i*h+h,col[k]['x']:col[k]['x']+col[k]['l']]; q=q[q[...,3]>200][:,:3]; P,no=pose(m,g,i*n/N); a=np.asarray(vue(P,no,m['T'],-45*k,ELEV_,w*2+40,h*2,51.3*2*m['r']['echelle'],c['ancreY']/h,m['uv'],m['image'],fond=(255,0,255))); a=a[np.abs(a.astype(int)-(255,0,255)).max(2)>40]
                if len(q) and len(a): R_.append(a.mean()/q.mean())
    return float(np.mean(R_))/1.035      # (mesuré sur cinq troupes : ce dessin-ci donne 3 à 4 % de plus que la carte graphique, test/troupes360.test.mjs)
def accorde(nom,D,image,qualite=88):
    """l'image du modèle, éclaircie ou assombrie pour qu'il ait à l'écran la clarté de ses planches : ce sont elles que le joueur connaît. Rend (avant, après)"""
    a=r=clarte(nom,D); f=1.; A=np.asarray(image.convert('RGBA')).astype(float)
    for _ in range(2):
        if abs(r-1)<.02: break
        f=float(np.clip(f/r,.7,1.35)); B=A.copy(); B[...,:3]=np.clip(A[...,:3]*f,0,255); Image.fromarray(B.round().astype(np.uint8),'RGBA').save(f'{D}/{nom}.webp',quality=qualite,method=6,exact=True); r=clarte(nom,D)
    return a,r
if __name__=='__main__': a=sys.argv[1:]+['','']; compare(a[0],a[1],os.environ.get('DOSSIER'),int(os.environ.get('IMAGES','4')),float(os.environ.get('ZOOM','3'))).save(a[2] or f'{a[0]}-compare.png')
