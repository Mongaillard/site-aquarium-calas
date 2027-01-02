import numpy as np,sys,glob,os
from PIL import Image
def vue(V,F,ax,h=620):
    """vue de face/profil/dos : projection droite, ombrage simple, tampon de profondeur"""
    c=V[F].mean(1); n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12
    d,u=ax; d=np.array(d,float); u=np.array(u,float); r=np.cross(u,d)      # d : vers la camera ; u : haut ; r : droite
    s=(h-20)/2.02; x=(c@r*s+h*.5).astype(int); y=(h*.5-c@u*s).astype(int); z=c@d; k=(n@d)>-.2; lum=np.clip(n@(d*.55+u*.55+r*-.45)/.9,0,1)*.8+.2
    im=np.full((h,h),.35); o=np.argsort(z[k]); X=np.clip(x[k][o],0,h-2); Y=np.clip(y[k][o],0,h-2); L=lum[k][o]
    for dx in(0,1):
        for dy in(0,1): im[Y+dy,X+dx]=L
    return im
if __name__=='__main__':
    L=[]
    for f in sys.argv[2:]:
        a=np.load(f); V,F=a['V'],a['F']; L.append(np.concatenate([vue(V,F,x) for x in(((0,0,1),(0,1,0)),((1,0,0),(0,1,0)),((0,0,-1),(0,1,0)),((-1,0,0),(0,1,0)))],1))
    Image.fromarray((np.concatenate(L,0)*255).astype('uint8')).save(sys.argv[1],quality=88)
