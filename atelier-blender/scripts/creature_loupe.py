# creature_loupe.py <nom> <sortie.jpg> [bas %] [haut %] : la tête du modèle peint, en grand et sous cinq angles (dont celui du jeu), à côté de la planche
import sys; import numpy as np
from PIL import Image
import creature_forme as CF
def loupe(nom,f,z0=66,z1=101,h=640,fin=True):
    q=np.load(f"{CF.SORTIE}/{nom}{'' if fin else '-jeu'}.npz"); P,F,C=q['P'].astype(float),q['F'],q['C'].astype(float)/255; H=CF.FICHES[nom]['taille']; k=(P[F][:,:,2].max(1)>(z0-6)*H/100); F=F[k]; A,B,D=P[F[:,0]],P[F[:,1]],P[F[:,2]]; n=CF.nz(np.cross(B-A,D-A)); s=h/((z1-z0)*H/100); cz=(z0+z1)/2*H/100; w=int(h*1.02); L=[]
    U=np.random.default_rng(0).random((26,2)); U=np.where(U.sum(1,keepdims=True)>1,1-U,U)
    for az,el in((0,0),(38,8),(90,0),(-38,52),(180,0)):
        a,e=np.radians(az),np.radians(el); d=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)]); r=np.array([np.cos(a),np.sin(a),0]); u=np.cross(d,r)*-1; u=u if u[2]>0 else -u; im=np.full((h,w,3),.60); zb=np.full((h,w),-9.); o=np.array([0,0,cz]); lum=(.74+.34*np.clip(n@CF.nz(d*.6+np.array([0,0,.7])-r*.4),0,1))[:,None]; dev=(n@d)>-.15
        for a_,b_ in U:
            p=(A+(B-A)*a_+(D-A)*b_-o)[dev]; c=((C[F[:,0]]*(1-a_-b_)+C[F[:,1]]*a_+C[F[:,2]]*b_)*lum)[dev]; x=(p@r*s+w/2).astype(int); y=(h/2-p@u*s).astype(int); z=p@d; g=(x>=0)&(y>=0)&(x<w-1)&(y<h-1); x,y,z,c=x[g],y[g],z[g],c[g]
            for i in(0,1):
                for j in(0,1): t=np.argsort(z); q_=z[t]>zb[y[t]+j,x[t]+i]; t=t[q_]; zb[y[t]+j,x[t]+i]=z[t]; im[y[t]+j,x[t]+i]=c[t]
        L.append(np.clip(im,0,1))
    for v in('face','profil'):
        a,m,c=CF.vue(nom,v); hp=c[3]-c[2]; y0,y1=int(c[3]-z1/100*hp),int(c[3]-z0/100*hp); q=np.where(m[...,None],a,.60)[max(y0,0):y1,c[0]:c[1]]; k=s*(H/hp); q=np.asarray(Image.fromarray((q*255).astype('uint8')).resize((int(q.shape[1]*k),int(q.shape[0]*k)),Image.LANCZOS))/255; g=np.full((h,w,3),.60); a_=min(w,q.shape[1]); b_=min(h,q.shape[0]); x=(q.shape[1]-a_)//2; x_=(w-a_)//2; g[h-b_:,x_:x_+a_]=q[-b_:,x:x+a_]; L.append(g)
    L.append(np.full((h,w,3),.60)); I=[np.concatenate([L[5],L[0],L[1],L[3]],1),np.concatenate([L[6],L[2],L[4],L[7]],1)]; Image.fromarray((np.concatenate(I)*255).astype('uint8')).save(f,quality=90)
if __name__=='__main__': loupe(sys.argv[1],sys.argv[2],*[float(v) for v in sys.argv[3:5]])
