# bavures360.py <nom> [nom…] : ôte de la peinture d'un modèle léger le bleu du camp qui a bavé sur ce qu'il touchait (une jambe sous un pagne, une manche contre une cape).
#   À la cuisson, un rayon lancé vers une jambe rencontre parfois l'étoffe posée dessus : la jambe en garde l'image, et changerait de couleur avec le joueur. Les planches, elles, montrent
#   la jambe nue quand elle s'avance : ce qui est bleu ici et ne l'est jamais là-bas est une bavure ; elle prend la couleur des planches, et n'est plus « du camp ».
#   DOSSIER ; ESSAI=<dossier> : y écrit l'image au lieu de remplacer celle du modèle ; à passer après couleurs360.py
import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import numpy as np; from PIL import Image; from scipy import ndimage as nd; from scipy.spatial import cKDTree
from couleurs360 import releve_,BASE; from regarde360 import lit; from dessin360 import trame
bleu=lambda c:(c[...,2]-np.maximum(c[...,0],c[...,1]))/np.maximum(c.max(-1),40.)
def cases_(m,cote):
    """pour chaque case de la peinture : peinte ou non, sa place (m), l'os qui la mène"""
    X=m['uv']*cote; z=np.zeros(len(X)); F,W=trame(X,z,m['T'],cote,cote); G,U=trame(X*[1,-1]+[0,cote],z,m['T'],cote,cote); G=G.reshape(cote,cote)[::-1].ravel(); U=U.reshape(cote,cote,3)[::-1].reshape(-1,3); F,W=np.where(F>=0,F,G),np.where((F>=0)[:,None],W,U)
    t=m['T'][np.maximum(F,0)]; s=np.take_along_axis(t,W.argmax(1)[:,None],1)[:,0]; return F>=0,(m['P'][t]*W[...,None]).sum(1),m['at'][s,m['pa'][s].argmax(1)]
def ote(nom,D,sortie=None,qualite=88,cote=256):
    m=lit(nom,D); img=m['image'].astype(float); p=img.shape[0]//cote; n2=cote*cote; nu=np.zeros(n2); teinte=np.zeros((n2,3)); plein=np.zeros(n2); etoffe=np.zeros((n2,3))
    def note(r,c):
        a=bleu(c)<.10; nu[:]+=np.bincount(r[a],minlength=n2)
        for e in range(3): teinte[:,e]+=np.bincount(r[a],c[a,e],n2)
        a=bleu(c)>.42; plein[:]+=np.bincount(r[a],minlength=n2)
        for e in range(3): etoffe[:,e]+=np.bincount(r[a],c[a,e],n2)
    C=releve_(m,nom,K=6,cote=cote,note=note)[2]; peint,ou,os_=cases_(m,cote); petit=img.reshape(cote,p,cote,p,4).mean((1,3)).reshape(-1,4); g=.02*m['r']['echelle']; bp=bleu(petit[:,:3])
    E=np.concatenate([ou/g,os_[:,None]*50.],1); franche=(petit[:,3]<235)|(bp>.16); louche=peint&(franche|(bp>.05)); L=np.nonzero(louche)[0]; A=np.nonzero(peint&franche&(C>=2))[0]; N=np.nonzero(peint&(nu>=2))[0]
    if len(L)<8 or len(A)<8 or len(N)<8: return 0.
    # la part des images où cette case n'est pas bleue : une étoffe du camp l'est presque toujours, une jambe tachée ne l'est que lorsque l'étoffe passe devant
    d,j=cKDTree(E[A]).query(E[L],min(24,len(A)),distance_upper_bound=4); w=np.exp(-.5*np.minimum(d,9)**2)*np.isfinite(d); j=np.minimum(j,len(A)-1); s=(w*np.minimum(C[A][j],30)).sum(1); b=(w*np.minimum(C[A][j],30)*(nu[A]/C[A])[j]).sum(1)/np.maximum(s,1e-9); k=np.clip((b-.30)/.15,0,1)*np.clip(s/2,0,1)
    d,j=cKDTree(E[N]).query(E[L],min(24,len(N)),distance_upper_bound=5); w=np.exp(-.5*(np.minimum(d,9)/1.2)**2)*np.isfinite(d); j=np.minimum(j,len(N)-1); s=(w*np.minimum(nu[N][j],12)).sum(1); c=((w*np.minimum(nu[N][j],12))[...,None]*(teinte[N]/nu[N,None])[j]).sum(1)/np.maximum(s,1e-9)[:,None]; k*=np.clip(s,0,1)
    # et l'inverse : là où les planches montrent presque toujours l'étoffe franche, une peinture terne (un reflet de ciel, un trou, un vert de mousse) reprend le bleu du camp
    K=np.zeros(n2); K[L]=k; G=np.zeros((n2,3)); G[L]=c; M=np.nonzero(peint&(C>=3)&(plein>.6*C)&(bp>-.05)&(bp<.42))[0]; net=peint&(petit[:,3]<200)&(bp>.45); alpha=float(np.median(petit[net,3])) if net.sum()>20 else 0.; Z=np.full(n2,255.)
    if len(M)>=8:
        d,j=cKDTree(E[M]).query(E[M],min(12,len(M)),distance_upper_bound=2); w=np.exp(-.5*(np.minimum(d,9)/.6)**2)*np.isfinite(d); j=np.minimum(j,len(M)-1); w=w*np.minimum(plein[M][j],12); s=w.sum(1); G[M]=(w[...,None]*(etoffe[M]/plein[M,None])[j]).sum(1)/np.maximum(s,1e-9)[:,None]; K[M]=np.clip((.42-bp[M])/.10,0,1)*np.clip((plein[M]/C[M]-.6)/.15,0,1); Z[M]=alpha
    k=K
    if (k>.5).sum()<8: return 0.
    q=peint.reshape(cote,cote); K=K.reshape(cote,cote); G=G.reshape(cote,cote,3); x=tuple(nd.distance_transform_edt(~q,return_distances=False,return_indices=True)); K=K[x]; G=G[x]; Z=Z.reshape(cote,cote)[x]; sur=K>0; y=tuple(nd.distance_transform_edt(~sur,return_distances=False,return_indices=True)); G=G[y]; Z=Z[y]
    a=lambda z:nd.zoom(z,p,order=1,mode='nearest',grid_mode=True); K=a(K)[...,None]; Z=a(Z)[...,None]; G=np.stack([a(G[...,e]) for e in range(3)],2); l=img[...,:3].mean(2,keepdims=True); fond=nd.uniform_filter(l[...,0],3*p)[...,None]; grain=np.clip((l+15)/(fond+15),.72,1.3)
    B=img.copy(); B[...,:3]=np.clip(img[...,:3]*(1-K)+G*grain*K,0,255); B[...,3:]=img[...,3:]*(1-K)+Z*K; Image.fromarray(B.round().astype(np.uint8),'RGBA').save(f'{sortie or D}/{nom}.webp',quality=qualite,method=6,exact=True); return round(float((k>.5).sum()/peint.sum()),4)
if __name__=='__main__':
    D=os.environ.get('DOSSIER') or f'{BASE}/vue360'; essai=os.environ.get('ESSAI')
    for nom in sys.argv[1:]:
        x=ote(nom,D,essai,int(os.environ.get('QUALITE','88'))); print(nom,'bavures ôtées, part de la peinture :',x,flush=True)
        if x and not essai:
            import fcntl; verrou=open(f'{D}/.verrou','w'); fcntl.flock(verrou,fcntl.LOCK_EX); r=json.load(open(f'{D}/modeles.json')); r[nom]['poids']=sum(os.path.getsize(f'{D}/{nom}{e}') for e in('.bin','-gestes.bin','.webp') if os.path.exists(f'{D}/{nom}{e}')); json.dump(r,open(f'{D}/modeles.json.c','w'),ensure_ascii=False,separators=(',',':')); os.replace(f'{D}/modeles.json.c',f'{D}/modeles.json'); verrou.close()
