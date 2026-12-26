# planches_troupes.py : assemble les images d'une troupe en planches pour le jeu, telles que js/modele3d.js les lit.
#   planches_troupes.py <nom>  ->  jeu/assets/troupes/<nom>-<geste>.webp et <nom>.json
# Une colonne par direction (sud, sud-est, est, nord-est, nord), une rangée par image ; l'opacité 254 dit la couleur d'équipe.
import sys,os,json,glob; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import numpy as np; from PIL import Image
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); JEU=os.environ.get('JEU') or os.path.join(os.path.dirname(R),'jeu'); K=5; MARGE=2; ANCRE=(100,125); PXM=25.65; CONTOUR=.16; BORD=int(os.environ.get('BORD','118'))   # le liseré : une ombre légère d'un pixel, pas un trait d'encre
def lit(f):
    """moyenne de quatre points par pixel, en lumière ; couleur non prémultipliée"""
    a=np.asarray(Image.open(f).convert('RGBA'),dtype=float)/255; h,w=a.shape[0]//2,a.shape[1]//2; al=a[...,3:]; c=np.where(a[...,:3]<=.04045,a[...,:3]/12.92,((a[...,:3]+.055)/1.055)**2.4)*al; m=lambda x:x.reshape(h,2,w,2,-1).mean((1,3)); c,al=m(c),m(al); c=c/np.maximum(al,1e-6); return np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055),al[...,0]
def tsl(c):
    """teinte, saturation, clarté : le calcul de js/sprites.js"""
    mx,mn=c.max(-1),c.min(-1); d=np.maximum(mx-mn,1e-9); l=(mx+mn)/2; r,g,b=c[...,0],c[...,1],c[...,2]; s=np.where(mx-mn<1e-6,0,np.where(l>.5,d/np.maximum(2-mx-mn,1e-9),d/np.maximum(mx+mn,1e-9))); h=np.where(mx==r,((g-b)/d)%6,np.where(mx==g,(b-r)/d+2,(r-g)/d+4))*60; return h,s,l
def du_camp(c):
    """les pixels bleus : ceux qui changent de couleur avec le camp"""
    h,s,l=tsl(c); return (h>200)&(h<254)&(s>.40)&(l<.92)
def franc(c,eq):
    """le bleu du camp est franc, l'acier et le lin ne tirent pas sur le bleu : le jeu ne confond jamais les deux"""
    h,s,l=tsl(c); gris=(c.max(-1)+c.min(-1))/2; k=np.where(~eq&(h>185)&(h<265)&(s>.20),.20/np.maximum(s,1e-6),np.where(eq&(s<.42),.42/np.maximum(s,1e-6),1)); return np.clip(gris[...,None]+(c-gris[...,None])*k[...,None],0,1)
def finit(c,al,etal=(1.16,1.14,.55)):
    """silhouette nette, piqué, et une ombre d'un pixel tout autour"""
    plein=al>=.43; eq=du_camp(c)&plein; g,s,n=etal; c=np.clip(c,0,1)**(1/g); gris=(c*[.299,.587,.114]).sum(-1,keepdims=True); c=np.clip(gris+(c-gris)*s,0,1); l=(c*[.299,.587,.114]).sum(-1)*plein
    v=lambda x:sum(np.roll(np.roll(x,i,0),j,1) for i in(-1,0,1) for j in(-1,0,1)); c=np.clip(c+((l-v(l)/np.maximum(v(plein*1.),1))*n)[...,None],0,1); c=franc(c,eq)
    S=np.zeros(c.shape); N=np.zeros(plein.shape)
    for ax,d in((0,1),(0,-1),(1,1),(1,-1)): q=np.roll(plein,d,ax); S+=np.roll(c*plein[...,None],d,ax); N+=q
    bord=~plein&(N>0); o=np.zeros(plein.shape+(4,),np.uint8); t=np.where(plein[...,None],c,np.where(bord[...,None],(S/np.maximum(N,1)[...,None]*CONTOUR).mean(-1,keepdims=True),0)); o[...,:3]=np.round(franc(t,eq&plein)*255); o[...,3]=np.where(plein,np.where(eq,254,255),np.where(bord,BORD,0)); return o
def palette(P,camp=80,reste=170):
    """peu de couleurs, bien choisies, à part pour le camp et le reste : image sans perte et légère, sans bavure de bleu"""
    for al,n in((254,camp),(255,reste),(BORD,24)):
        m=P[...,3]==al
        if not m.any(): continue
        x=P[m][:,:3]; q=Image.fromarray(x[None],'RGB').quantize(n,method=Image.Quantize.MEDIANCUT,kmeans=3,dither=Image.Dither.NONE); t=np.array(q.getpalette()[:3*n]).reshape(-1,3)/255; t=np.round(franc(t[None],np.full((1,len(t)),al==254))[0]*255).astype(np.uint8); P[m]=np.concatenate([t[np.asarray(q)[0]],np.full((len(x),1),al,np.uint8)],1)
    P[P[...,3]==0]=0; return P
def planche(nom,geste,infos):
    n=infos['images']; I=[[finit(*lit(f"{R}/sortie/troupes/{nom}/{geste}_{k}_{i:02d}.png")) for i in range(n)] for k in range(K)]; A=[np.stack([o[...,3] for o in l]).max(0)>0 for l in I]; ys=np.where(np.any(A,axis=(0,2)))[0]; y0,y1=ys.min()-MARGE,ys.max()+1+MARGE; ax,ay=ANCRE; col=[];X=0;xs=[]
    assert y0>=0 and y1<=A[0].shape[0],(nom,geste,'cadre trop petit')
    for k in range(K): q=np.where(A[k].any(0))[0]; g,d=ax-min(q.min(),ax)+MARGE,max(q.max()+1,ax)-ax+MARGE; assert ax-g>=0 and ax+d<=A[0].shape[1],(nom,geste,k,'cadre trop étroit'); xs.append((ax-g,ax+d)); col.append(dict(x=X,l=int(g+d),ancre=int(g))); X+=int(g+d)
    h=int(y1-y0); P=np.zeros((h*n,X,4),np.uint8)
    for k in range(K):
        for i in range(n): P[i*h:(i+1)*h,col[k]['x']:col[k]['x']+col[k]['l']]=I[k][i][y0:y1,xs[k][0]:xs[k][1]]
    D=f'{JEU}/assets/troupes'; os.makedirs(D,exist_ok=True); f=f'{D}/{nom}-{geste}.webp'; Image.fromarray(palette(P),'RGBA').save(f,lossless=True,quality=100,method=6)
    return {**infos,'colonnes':col,'cellW':max(c['l'] for c in col),'cellH':h,'ancreY':int(ay-y0),'hauteurMonde':h/2,'directions':K},os.path.getsize(f)
def fait(a): nom,g,d=a; q,t=planche(nom,g,d); print(g,q['cellW'],q['cellH'],t//1024,'ko',flush=True); return g,q,t
if __name__=='__main__':
    from multiprocessing import Pool; from mouvements import TROUPES; nom=sys.argv[1]; L=[]
    for g,q in TROUPES[nom]['gestes'].items():
        d=dict(images=q['n'],duree=q['duree'],boucle=q.get('boucle',True))
        if 'foulee' in q: d['cycle']=round(q['foulee']*PXM,1)
        if len(sys.argv)<3 or g in sys.argv[2].split(','): L.append((nom,g,d))
    with Pool(4) as p: F=p.map(fait,sorted(L,key=lambda a:-a[2]['images']),chunksize=1)
    f=f'{JEU}/assets/troupes/{nom}.json'; J=json.load(open(f)) if os.path.exists(f) else dict(clips={}); J['clips'].update({g:q for g,q,_ in F}); J['clips']={g:J['clips'][g] for g in TROUPES[nom]['gestes'] if g in J['clips']}
    if 'marche' in J['clips']: J=dict(cycle=J['clips']['marche']['cycle'],clips=J['clips'])
    json.dump(J,open(f,'w'),separators=(',',':')); m=sum(sum(c['l'] for c in q['colonnes'])*q['cellH']*q['images']*4 for q in J['clips'].values())/1048576; print('total',sum(t for _,_,t in F)//1024,'ko ; en mémoire',round(m,1),'Mo')
