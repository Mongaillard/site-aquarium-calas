# convertit.py <noms…> : sortie/maquettes/<nom>.npz + .png -> page/m/<nom>.bin, .webp et le registre modeles.json
import sys,json,os,zlib,numpy as np; from PIL import Image,ImageDraw
A=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,A+'/scripts'); from couleurs import vif
R=A+'/sortie/maquettes'; D=A+'/sortie/vue-360/m'; os.makedirs(D,exist_ok=True); F=D+'/modeles.json'; J=json.load(open(F)) if os.path.exists(F) else {}
def ecrit(cle,P,U,img):
    """P (n,3,3) triangles, U (n,3,2)"""
    p=P.reshape(-1,3); lo,hi=p.min(0),p.max(0); q=np.round((p-lo)/np.maximum(hi-lo,1e-6)*65535).astype(np.uint16); u=np.round(np.clip(U.reshape(-1,2),0,1)*65535).astype(np.uint16)
    k,inv=np.unique(np.concatenate([q,u],1),axis=0,return_inverse=True); inv=inv.reshape(-1,3); inv=inv[(inv[:,0]!=inv[:,1])&(inv[:,1]!=inv[:,2])&(inv[:,0]!=inv[:,2])]
    # sommets rangés dans l'ordre où les triangles s'en servent
    _,first=np.unique(inv.reshape(-1),return_index=True); ordre=np.argsort(first); rang=np.empty(len(k),np.int64); vus=np.unique(inv); rang[vus[ordre]]=np.arange(len(vus)); k=k[vus[ordre]]; inv=rang[inv]
    a=np.zeros((len(k),4),np.uint16); a[:,:3]=k[:,:3]; it=np.uint16 if len(k)<65536 else np.uint32; brut=a.tobytes()+k[:,3:].astype(np.uint16).tobytes()+inv.astype(it).tobytes(); open(f'{D}/{cle}.bin','wb').write(zlib.compress(brut,9)); J[cle]=dict(n=len(k),i=int(inv.size),min=[round(float(x),4) for x in lo],max=[round(float(x),4) for x in hi],image=img); return len(inv),os.path.getsize(f'{D}/{cle}.bin')//1024
for nom in sys.argv[1:]:
    z=np.load(f'{R}/{nom}.npz'); v=z['v'].astype(np.float64); P=v[z['tri']]; U=z['uv'].astype(np.float64).copy(); U[...,1]=1-U[...,1]; cle=nom.replace('/','-').replace('arbre-','').replace('navire-','')
    P=np.stack([P[...,0],P[...,2],-P[...,1]],-1)   # Blender (z en haut) -> la scène (y en haut)
    im=Image.open(f'{R}/{nom}.png').convert('RGBA'); a=np.array(im)
    k_=Image.new('L',im.size,0); d_=ImageDraw.Draw(k_); [d_.polygon([(float(x)*im.width,float(y)*im.height) for x,y in t],fill=255) for t in U]; vide=a[...,3]<8; perce=(np.array(k_)>0)&vide   # dans une facette et pourtant vide : le bord effrangé de la terre battue
    m=a[...,3]>8; a[m,:3]=(vif(np.clip(a[m,:3]*1.05/255,0,1),'arbre' if nom.startswith('arbre') else 'navire' if nom.startswith('navire') else 'bati')*255).round()
    for _ in range(3):   # les couleurs débordent sur le vide : pas de liseré sombre une fois réduit
        vide=a[...,3]<8; s=np.zeros(a.shape[:2]+(4,)); 
        for dy,dx in((0,1),(0,-1),(1,0),(-1,0)): r=np.roll(a,(dy,dx),(0,1)); m=r[...,3]>=8; s[...,:3]+=r[...,:3]*m[...,None]; s[...,3]+=m
        ok=vide&(s[...,3]>0); a[ok,:3]=(s[ok,:3]/s[ok,3:]); a[ok,3]=255
    bord=perce.copy(); [np.logical_or(bord,np.roll(perce,(i,j),(0,1)),out=bord) for i in range(-4,5) for j in range(-4,5)]; a[...,3]=np.where(bord&vide,0,255); troue=perce.mean()>.002; (Image.fromarray(a) if troue else Image.fromarray(a[...,:3])).save(f'{D}/{cle}.webp',quality=86,method=6); r=[]
    if nom.startswith('arbre/'):
        # les feuilles sont des quadrilatères isolés : deux triangles qui se suivent, quatre points à eux
        T=z['tri']; n=np.bincount(T.reshape(-1),minlength=len(v)); paires={}
        import scipy.sparse as sp
        from scipy.sparse.csgraph import connected_components as cc
        g_=sp.coo_matrix((np.ones(len(T)*2),(np.concatenate([T[:,0],T[:,1]]),np.concatenate([T[:,1],T[:,2]]))),shape=(len(v),)*2); _,lab=cc(g_,directed=False); lt=lab[T[:,0]]; nb=np.bincount(lt,minlength=lab.max()+1); ordre=np.argsort(lt,kind='stable'); f=nb[lt[ordre]]==2; paire=ordre[f].reshape(-1,2); q=np.zeros(len(T),bool); q[paire.reshape(-1)]=True; tronc=~q; g=np.random.default_rng(4)
        for suf,part in(('',1.0),('-loin',.24)):
            t=g.permutation(paire)[:int(len(paire)*part)].reshape(-1); Q=P[t].reshape(-1,6,3); c=(Q.min(1,keepdims=True)+Q.max(1,keepdims=True))/2; Q=(c+(Q-c)*(1/part)**.42).reshape(-1,3,3); tr=np.where(tronc)[0]; tr=tr if part==1 else tr[nb[lt[tr]]>60]; r.append(ecrit(cle+suf,np.concatenate([P[tr],Q]),np.concatenate([U[tr],U[t]]),cle))
        print('feuilles',len(paire),'reste',tronc.sum(),end=' ')
    else: r.append(ecrit(cle,P,U,cle))
    o=f'{R}/{nom}-ombre.png'
    if os.path.exists(o): b=np.array(Image.open(o).convert('RGBA'))[...,3]; Image.merge('LA',(Image.new('L',(512,512),0),Image.fromarray(b))).save(f'{D}/{cle}-ombre.webp',quality=80); J[cle]['ombre']=True
    [J[k].__setitem__('troue',bool(troue)) for k in(cle,cle+'-loin') if k in J]
    print(cle,r,os.path.getsize(f'{D}/{cle}.webp')//1024,'ko image')
json.dump(J,open(F,'w'))
