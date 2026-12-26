# planches_ombres.py <nom> : range les ombres portées (ombres.py) dans une seule image, jeu/assets/troupes/<nom>-ombre.webp,
# et leur place dans <nom>.json (`ombre`, geste par geste : une colonne par direction, huit en tout, une rangée par image).
import sys,os,json; import numpy as np; from PIL import Image
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); JEU=os.environ.get('JEU') or os.path.join(os.path.dirname(R),'jeu'); FIN=2; DENS=int(os.environ.get('DENS','1')); ANCRES={170:(70,62),300:(140,120),180:(80,70),260:(120,105),290:(130,120),380:(165,155)}; ENCRE=(8,14,6); SOLEIL,CONTACT=.42,.40; LARGE=2048
def bloc(nom,g,images):
    s=np.load(f'{R}/sortie/ombres/{nom}-{g}.npz')['s'].astype(float)/255; s=s[::len(s)//images]; q=FIN//DENS; n,k,_,h,w=s.shape; AX,AY=ANCRES[w//FIN]; s=s.reshape(n,k,2,h//q,q,w//q,q).mean((4,6)); a=1-(1-SOLEIL*s[:,:,0])*(1-CONTACT*s[:,:,1]); a=np.where(a<.022,0,a); ys=np.where(a.max((0,1,3))>0)[0]; y0,y1=ys.min()-1,ys.max()+2; col=[];M=[];x=0
    for j in range(k): xs=np.where(a[:,j].max((0,1))>0)[0]; x0,x1=xs.min()-1,xs.max()+2; col.append(dict(x=x,l=int(x1-x0),ancre=int(AX*DENS-x0))); x+=int(x1-x0); M.append(a[:,j,y0:y1,x0:x1].reshape(-1,x1-x0))
    return np.concatenate(M,1),dict(h=int(y1-y0),ancreY=int(AY*DENS-y0),colonnes=col)
if __name__=='__main__':
    nom=sys.argv[1]; f=f'{JEU}/assets/troupes/{nom}.json'; J=json.load(open(f)); B={g:bloc(nom,g,q['images']) for g,q in J['clips'].items()}; X=Y=H=0; P=[]
    for g,(a,_) in sorted(B.items(),key=lambda b:-b[1][0].shape[0]):   # des étagères : le plus haut d'abord
        if X and X+a.shape[1]>LARGE: Y+=H; X=H=0
        P.append((g,X,Y)); X+=a.shape[1]; H=max(H,a.shape[0])
    W=max(x+B[g][0].shape[1] for g,x,y in P); I=np.zeros((Y+H,W,4),np.uint8)
    for g,x,y in P:
        a,o=B[g]; q=np.round(np.round(a*40)/40*255).astype(np.uint8); I[y:y+a.shape[0],x:x+a.shape[1],3]=q; [c.__setitem__('x',int(c['x']+x)) for c in o['colonnes']]; J['clips'][g]['ombre']=dict(y=int(y),**o)
    I[...,:3]=np.where(I[...,3:]>0,ENCRE,0); J['ombre']=dict(densite=DENS); s=f'{JEU}/assets/troupes/{nom}-ombre.webp'; Image.fromarray(I,'RGBA').save(s,lossless=True,quality=100,method=6); json.dump(J,open(f,'w'),separators=(',',':')); print(nom,I.shape,os.path.getsize(s)//1024,'ko ; en mémoire',round(I.size/1048576,1),'Mo')
