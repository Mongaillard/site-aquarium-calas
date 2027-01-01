# dessin360.py : dessine un modèle léger sans Blender ni carte graphique, avec les mêmes calculs que la vue à 360° du jeu (js/vue360-matieres.js,
# `betes`) : l'image du modèle, le côté du soleil par-dessus. Sert à juger ce que le téléphone montrera.
import os; import numpy as np
DOUBLE=os.environ.get('DOUBLE')=='1'      # DOUBLE=1 : les facettes se voient des deux côtés, comme dans le jeu, la doublure deux centimètres plus loin ; sans lui, un trou de l'enveloppe saute aux yeux
SOLEIL=np.array([-.5,1,-.06]); SOLEIL=SOLEIL/np.linalg.norm(SOLEIL)      # dans le repère du jeu : Y en haut
def regard(az,el):
    """la caméra du jeu : az, de combien on tourne autour (degrés, 0 : la troupe nous fait face), el : la hauteur du regard. Rend droite, haut, vers l'œil (repère du jeu)"""
    a,e=np.radians(az),np.radians(el); f=np.array([np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e)]); d=np.array([np.cos(a),0,-np.sin(a)]); return d,np.cross(f,d),f
def trame(P2,Z,T,L,H):
    """quelle facette sur quel pixel ? P2 : places en pixels (V,2), Z : plus grand, plus près. Rend (facette ou -1, parts des trois coins)"""
    a,b,c=(P2[T[:,i]] for i in range(3)); lo=np.floor(np.minimum(np.minimum(a,b),c)-.5).astype(int); hi=np.ceil(np.maximum(np.maximum(a,b),c)-.5).astype(int); lo=np.maximum(lo,0); hi=np.minimum(hi,(L-1,H-1)); aire=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0])
    w=np.maximum(hi-lo+1,0); n=w[:,0]*w[:,1]; n=np.where((np.abs(aire)>1e-9) if DOUBLE else (aire<-1e-9),n,0); k=np.repeat(np.arange(len(T)),n); j=np.arange(len(k))-np.repeat(np.concatenate([[0],np.cumsum(n)[:-1]]),n); x=lo[k,0]+j%w[k,0]; y=lo[k,1]+j//w[k,0]; px,py=x+.5,y+.5
    u=((b[k,0]-px)*(c[k,1]-py)-(b[k,1]-py)*(c[k,0]-px))/aire[k]; v=((c[k,0]-px)*(a[k,1]-py)-(c[k,1]-py)*(a[k,0]-px))/aire[k]; q=1-u-v; ok=(u>=-1e-6)&(v>=-1e-6)&(q>=-1e-6); k,x,y=k[ok],x[ok],y[ok]; B=np.stack([u,v,q],1)[ok]; z=(Z[T[k]]*B).sum(1)-(.022*(aire[k]>0) if DOUBLE else 0); o=np.argsort(z,kind='stable'); f=np.full(L*H,-1,np.int64); g=y*L+x; f[g[o]]=o; q=f>=0; F=np.full(L*H,-1,np.int64); F[q]=k[f[q]]; W=np.zeros((L*H,3)); W[q]=B[f[q]]; return F,W
def vue(P,N,T,az,el,L,H,pxm,pied=.82,uv=None,image=None,couleur=None,fond=(100,128,58),fin=2,camp=None,brut=False):
    """P, N : sommets et côtés (repère du jeu : Y en haut) ; T : facettes ; pxm : pixels par mètre ; image (h,l,4) avec uv, ou couleur par sommet"""
    d,h,f=regard(az,el); s=fin; X=P@d*pxm*s+L*s/2; Y=H*s*pied-P@h*pxm*s; Z=P@f; F,W=trame(np.stack([X,Y],1),Z,T,L*s,H*s); vu=F>=0; t=T[F[vu]]; w=W[vu]; n=(N[t]*w[...,None]).sum(1); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
    if image is not None:
        q=(uv[t]*w[...,None]).sum(1); h_,l_=image.shape[:2]; x=np.clip(q[:,0]*l_-.5,0,l_-1.001); y=np.clip(q[:,1]*h_-.5,0,h_-1.001); i,j=x.astype(int),y.astype(int); a,b=(x-i)[:,None],(y-j)[:,None]; I=image.astype(float); c=(I[j,i]*(1-a)+I[j,i+1]*a)*(1-b)+(I[j+1,i]*(1-a)+I[j+1,i+1]*a)*b
        if camp is not None: k=np.clip((255-c[:,3:])/127,0,1); g=c[:,:3].max(1,keepdims=True); c=c[:,:3]*(1-k)+k*np.array(camp)/255*g*1.0
        c=c[:,:3]
    else: c=(couleur[t]*w[...,None]).sum(1)
    if not brut: c=c*(.66+.54*np.maximum(n@SOLEIL,0)+.06*n[:,1])[:,None]
    o=np.tile(np.array(fond,float),(L*s*H*s,1)); o[vu]=np.clip(c,0,255); return o.reshape(H,s,L,s,3).mean((1,3)).round().astype(np.uint8)
def planche(cases,colonnes,legendes=None):
    from PIL import Image,ImageDraw
    h,l=cases[0].shape[:2]; n=len(cases); S=Image.new('RGB',(l*colonnes,h*((n+colonnes-1)//colonnes)),(60,60,60)); d=ImageDraw.Draw(S)
    for i,c in enumerate(cases):
        S.paste(Image.fromarray(c),((i%colonnes)*l,(i//colonnes)*h))
        if legendes and legendes[i]: d.text(((i%colonnes)*l+5,(i//colonnes)*h+4),legendes[i],fill='white')
    return S
def cotes(P,T):
    n=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); N=np.zeros_like(P,dtype=float); [np.add.at(N,T[:,i],n) for i in range(3)]; return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
JEU=np.array([[1,0,0],[0,0,1],[0,-1,0]],float)      # de Blender (Z en haut, la troupe regarde -Y) au jeu (Y en haut, elle regarde +Z)
