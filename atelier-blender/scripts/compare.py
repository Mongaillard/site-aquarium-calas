# reproduit le traitement du jeu (netteteEtContour) et compare ancien jeu / nouveau à la même taille
import numpy as np,sys,glob; from PIL import Image
S=__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))+'/'
def jeu(a,gamma,con,sat,net):
    a=a.astype(float); pl=a[...,3]>=110; c=255*(a[...,:3]/255)**gamma; g=c@[.299,.587,.114]; mx,mn=c.max(-1),c.min(-1); k=1+(sat-1)*(1-np.where(mx>0,(mx-mn)/np.maximum(mx,1),0)*.6); p=np.clip((g[...,None]+(c-g[...,None])*k[...,None]-128)*con+128,0,255); l=(p@[.299,.587,.114])*pl
    from numpy.lib.stride_tricks import sliding_window_view as sw
    f=lambda x:sw(np.pad(x,1),(3,3)).sum((2,3)); e=(l-f(l)/np.maximum(f(pl.astype(float)),1))*net; p=np.clip(p+e[...,None],0,255); p[~pl]=0; b=(~pl)&(f(pl.astype(float))>0); out=np.dstack([p,np.where(pl|b,255,0)]); out[b,:3]=18; return Image.fromarray(out.astype('uint8'))
def red(p):
    a=np.asarray(Image.open(p).convert('RGBA')).astype(float)/255; H,W=a.shape[0]//2,a.shape[1]//2; a[...,:3]*=a[...,3:]; a=a[:H*2,:W*2].reshape(H,2,W,2,4).mean((1,3)); a[...,:3]/=np.maximum(a[...,3:],1e-6); return (a.clip(0,1)*255+.5)
if __name__=='__main__':
    R=dict(gamma=float(sys.argv[1]),con=float(sys.argv[2]),sat=float(sys.argv[3]),net=float(sys.argv[4])); W=Image.new('RGB',(2000,1000),(84,104,58)); F=sys.argv[6:]
    for q,f in enumerate(F): i=jeu(red(f),**R).crop((22,20,122,145)).resize((400,500),Image.NEAREST); W.paste(i,(q%5*400,q//5*500),i)
    W.save(S+'rendus/'+sys.argv[5]+'.png')
