# alea_carte.py : le même tirage au hasard que celui d'une carte T4 (Philox 4x32, torch.randn sur « cuda »), calculé sans carte : une forme
# tirée avec le même numéro est donc la même, que la machine ait une carte ou non.
import numpy as np
def tirage(graine,n,fils=40960):      # fils : 40 blocs de calcul x 4 x 256 sur une T4 ; au-delà, chaque fil tire son nombre suivant
    f=min(-(-n//256)*256,fils); i=np.arange(f,dtype=np.uint64); M=np.uint64(0xffffffff); d=np.uint64(32)
    c=[np.zeros(f,np.uint64),np.zeros(f,np.uint64),i,np.zeros(f,np.uint64)]; k0,k1=graine&0xffffffff,graine>>32
    for r in range(10):
        a=c[0]*np.uint64(0xD2511F53); b=c[2]*np.uint64(0xCD9E8D57)
        c=[(b>>d)^c[1]^np.uint64(k0),b&M,(a>>d)^c[3]^np.uint64(k1),a&M]; k0=(k0+0x9E3779B9)&0xffffffff; k1=(k1+0xBB67AE85)&0xffffffff
    L=[]
    for x,y in((c[0],c[1]),(c[2],c[3])):
        u=x.astype(np.float64)*2**-32+2**-33; v=(y.astype(np.float64)*2**-32+2**-33)*2*np.pi; s=np.sqrt(-2*np.log(u)); L+=[s*np.sin(v),s*np.cos(v)]
    T=np.concatenate(L).astype(np.float32); assert n<=len(T),'tirage trop long'; return T[:n]
if __name__=='__main__':
    print(tirage(0,4),'attendu (torch, carte) : -0.9247 -0.4253 -2.6438 0.1452'); t=tirage(43,131072); print(t.mean(),t.std())
