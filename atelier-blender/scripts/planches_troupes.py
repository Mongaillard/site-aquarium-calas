# planches_troupes.py : assemble les images d'une troupe en planches pour le jeu, telles que js/modele3d.js les lit.
#   planches_troupes.py <nom>  ->  jeu/assets/troupes/<nom>-<geste>.webp et <nom>.json
# Une colonne par direction (sud, sud-est, est, nord-est, nord), une rangée par image ; une opacité paire dit la couleur d'équipe (`fondu`).
import sys,os,json,glob; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import numpy as np; from PIL import Image; from couleurs import vif
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); JEU=os.environ.get('JEU') or os.path.join(os.path.dirname(R),'jeu'); K=5; MARGE=2; ANCRES={(430,400):(215,250),(280,270):(140,170),(390,430):(195,290),(200,220):(100,145),(260,290):(125,185),200:(100,125),300:(150,135),320:(160,190),400:(200,195),390:(195,175),310:(155,195),380:(190,210),430:(215,250),(390,320):(195,195),(310,320):(155,205),(360,320):(180,215),(400,320):(200,215),(450,410):(225,255),(400,350):(200,220),(320,340):(160,220),(390,340):(195,215),(310,330):(155,215),(280,300):(140,190),(310,340):(155,235),(400,360):(200,230),(330,370):(165,245),(330,390):(165,265),(280,320):(140,205),(260,250):(130,175),'sam-renard':(160,200),'sam-dragon':(235,280),'jun-serpent':(240,280)}; PXM=25.65; CONTOUR=.16; BORD=int(os.environ.get('BORD','96')); FINESSE=int(os.environ.get('FINESSE','12'))   # le liseré : une ombre légère d'un pixel, pas un trait d'encre ; FINESSE : les degrés du fondu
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
def net(eq):
    """un point bleu perdu dans l'ombre d'une chemise n'est pas l'étoffe du camp : il lui faut au moins trois voisins, puis on regarnit les bords"""
    v=lambda m:sum(np.roll(np.roll(m.astype(int),i,0),j,1) for i in(-1,0,1) for j in(-1,0,1))
    ok=eq&(v(eq)>=5)
    for _ in range(3): ok=eq&(v(ok)>0)
    return ok
def glisse(a,d,ax):
    """un pixel plus loin, sans que ce qui sort par un bord revienne par l'autre"""
    r=np.roll(a,d,ax); r[(slice(None),)*ax+(0 if d>0 else -1,)]=0; return r
def finit(c,al,n=.42):
    """couleurs développées (couleurs.py), bords fondus (le contour garde sa finesse, la corde d'un arc reste un trait), piqué, et une ombre légère tout autour.
    L'opacité dit aussi à qui est le pixel : paire, c'est l'étoffe du camp (elle change de couleur) ; impaire, tout le reste."""
    eq=net(du_camp(c)&(al>.12)); m=al>.004; c=np.clip(c,0,1); c[m]=vif(c[m],'troupe'); l=(c*[.299,.587,.114]).sum(-1)*al
    v=lambda x:sum(np.roll(np.roll(x,i,0),j,1) for i in(-1,0,1) for j in(-1,0,1)); c=np.clip(c+((l/np.maximum(al,1e-3)-v(l)/np.maximum(v(al),1e-3))*n*(al>.5))[...,None],0,1); c=franc(c,eq)
    o=np.zeros(al.shape); S=c*al[...,None]; N=al.copy()
    for ax,d,k in((0,1,1),(0,-1,1),(1,1,1),(1,-1,1)): q=glisse(al,d,ax); o=np.maximum(o,q*k); S=S+glisse(c*al[...,None],d,ax); N+=q
    o=o*BORD/255; A=al+(1-al)*o; noir=(S/np.maximum(N,1e-3)[...,None]*CONTOUR).mean(-1,keepdims=True); C=(c*al[...,None]+noir*((1-al)*o)[...,None])/np.maximum(A,1e-3)[...,None]; camp=eq&(al>.30); C=np.where(camp[...,None],franc(C,camp),C)
    a=np.round(np.round(A*FINESSE)/FINESSE*127).astype(int)*2; a=np.where(A<.05,0,np.where(camp,np.clip(a,2,254),np.clip(a+1,1,255))); r=np.zeros(al.shape+(4,),np.uint8); r[...,:3]=np.round(np.clip(C,0,1)*255); r[...,3]=a; return r
def palette(P,camp=110,reste=230):
    """peu de couleurs, bien choisies, à part pour le camp et le reste : image sans perte et légère, sans bavure de bleu"""
    a=P[...,3]
    for m,n,e in(((a>0)&(a%2==0),camp,True),(a%2==1,reste,False)):
        if not m.any(): continue
        x=P[m][:,:3]; q=Image.fromarray(x[None],'RGB').quantize(n,method=Image.Quantize.MEDIANCUT,kmeans=3,dither=Image.Dither.NONE); t=np.array(q.getpalette()[:3*n]).reshape(-1,3)/255; t=np.round(franc(t[None],np.full((1,len(t)),e))[0]*255).astype(np.uint8); P[m]=np.concatenate([t[np.asarray(q)[0]],a[m][:,None]],1)
    P[P[...,3]==0]=0; return P
def planche(nom,geste,infos):
    # « marche-virage » : les vues à mi-chemin (0h à 3h, rendu_virages.sh), dans leur planche à part
    base,_,demi=geste.partition('-'); VK=[f'{k}h' for k in range(K-1)] if demi else [str(k) for k in range(K)]; n=infos['images']; I=[[finit(*lit(f"{R}/sortie/troupes/{nom}/{base}_{k}_{i:02d}.png")) for i in range(n)] for k in VK]; A=[np.stack([o[...,3] for o in l]).max(0)>0 for l in I]; ys=np.where(np.any(A,axis=(0,2)))[0]; y0,y1=ys.min()-MARGE,ys.max()+1+MARGE; h_,l_=A[0].shape; ax,ay=ANCRES.get(nom) or ANCRES.get((l_,h_)) or ANCRES[l_]; col=[];X=0;xs=[]
    assert ys.min()>0 and y1<=h_+MARGE,(nom,geste,'cadre trop petit'); y0,y1=max(y0,0),min(y1,h_)   # une hampe tombée peut frôler le bas du cadre : la marge s'arrête là
    for k in range(len(VK)): q=np.where(A[k].any(0))[0]; g,d=ax-min(q.min(),ax)+MARGE,max(q.max()+1,ax)-ax+MARGE; assert ax-g>=0 and ax+d<=A[0].shape[1],(nom,geste,k,'cadre trop étroit'); xs.append((ax-g,ax+d)); col.append(dict(x=X,l=int(g+d),ancre=int(g))); X+=int(g+d)
    h=int(y1-y0); P=np.zeros((h*n,X,4),np.uint8)
    for k in range(len(VK)):
        for i in range(n): P[i*h:(i+1)*h,col[k]['x']:col[k]['x']+col[k]['l']]=I[k][i][y0:y1,xs[k][0]:xs[k][1]]
    D=f'{JEU}/assets/troupes'; os.makedirs(D,exist_ok=True); f=f'{D}/{nom}-{geste}.webp'; Image.fromarray(palette(P),'RGBA').save(f,lossless=True,quality=100,method=6)
    return {**infos,'colonnes':col,'cellW':max(c['l'] for c in col),'cellH':h,'ancreY':int(ay-y0),'hauteurMonde':h/2,'directions':len(VK)},os.path.getsize(f)
def fait(a): nom,g,d=a; q,t=planche(nom,g,d); print(g,q['cellW'],q['cellH'],t//1024,'ko',flush=True); return g,q,t
if __name__=='__main__':
    from multiprocessing import Pool; from peuples_gestes import T_ as TROUPES; from engins_gestes import GESTES; import betes_gestes; TROUPES={**TROUPES,**{e:dict(gestes=q) for e,q in {**GESTES,**betes_gestes.GESTES}.items()}}; nom=sys.argv[1]; L=[]
    TG=TROUPES[nom]['gestes']; TG={**TG,**{f'{g}-virage':TG[g] for g in('marche','porter','course') if g in TG and len(glob.glob(f'{R}/sortie/troupes/{nom}/{g}_*h_??.png'))==4*TG[g]['n']}}
    for g,q in TG.items():
        d=dict(images=q['n'],duree=q['duree'],boucle=q.get('boucle',True))
        d.update({k:q[k] for k in('lacher','garde') if k in q})
        if 'foulee' in q: d['cycle']=round(q['foulee']*TROUPES[nom].get('echelle',1)*PXM,1)
        if len(sys.argv)<3 or g in sys.argv[2].split(','): L.append((nom,g,d))
    with Pool(4) as p: F=p.map(fait,sorted(L,key=lambda a:-a[2]['images']),chunksize=1)
    f=f'{JEU}/assets/troupes/{nom}.json'; J=json.load(open(f)) if os.path.exists(f) else dict(clips={}); J['clips'].update({g:q for g,q,_ in F}); J['clips']={g:J['clips'][g] for g in TG if g in J['clips']}
    if 'marche' in J['clips']: J=dict(cycle=J['clips']['marche']['cycle'],fondu=True,clips=J['clips'],**({'ombre':J['ombre']} if 'ombre' in J else {}))
    json.dump(J,open(f,'w'),separators=(',',':')); m=sum(sum(c['l'] for c in q['colonnes'])*q['cellH']*q['images']*4 for q in J['clips'].values())/1048576; print('total',sum(t for _,_,t in F)//1024,'ko ; en mémoire',round(m,1),'Mo')
