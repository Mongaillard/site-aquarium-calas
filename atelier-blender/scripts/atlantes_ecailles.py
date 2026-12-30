# atlantes_ecailles.py : le dessin des écailles de l'homme-poisson, en rangs qui se recouvrent comme des tuiles, la pointe vers le bas.
# Écrit broderies/atl-ecailles.png (rouge : la hauteur ; vert : la teinte de chaque écaille ; bleu : son bord). Se répète dans les deux sens.   ($PY atlantes_ecailles.py)
import os,numpy as np
from PIL import Image
D=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'broderies'); N=1024; K=4; R=2*K      # K écailles en travers, R rangs en hauteur (un rang vaut une demi-écaille)
def ecailles():
    al=np.random.default_rng(7).random((R,K)); y,x=np.mgrid[0:N,0:N]; x=(x+.5)/N*K; y=(1-(y+.5)/N)*K; H=np.full((N,N),-1.); T=np.zeros((N,N)); B=np.zeros((N,N)); fait=np.zeros((N,N),bool)
    for j in range(R+3,-4,-1):      # le rang du dessus cache celui du dessous
        yc=j*.5; dy=y-yc; dx=(x-.5*(j%2)+.5)%1-.5; i=np.floor(x-.5*(j%2)+.5).astype(int)%K; r=np.where(dy<0,np.hypot(dx/.53,dy/.74),np.abs(dx)/.53); d=(r<1)&(dy<.62)&~fait
        t=np.clip((dy+.74)/1.0,0,1); h=.30+.70*(1-t)**.8; h*=np.sqrt(np.clip(1-np.clip((r-.80)/.20,0,1)**2,0,1))*.55+.45; h-=.10*np.abs(np.sin(dx*np.pi*7))*np.clip(1-r,0,1)*(dy<.1)
        H[d]=h[d]; T[d]=al[j%R,i[d]]; B[d]=np.clip((r[d]-.72)/.20,0,1); fait|=d
    return np.stack([np.clip(H,0,1),T,B],-1)
if __name__=='__main__': a=ecailles(); Image.fromarray((a*255).astype('u1')).save(D+'/atl-ecailles.png'); print('écailles',a.shape,a.reshape(-1,3).mean(0).round(2))
