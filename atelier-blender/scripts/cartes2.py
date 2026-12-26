# Sépare les matières de la texture d'origine et en tire couleur / métal / rugosité / relief
import json,base64,numpy as np
from PIL import Image
from scipy import ndimage as nd
S=__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))); N=2048
d=json.load(open(f'{S}/../jeu/assets/modeles/champion.json'))
buf=[base64.b64decode(b['uri'].split(',',1)[1]) for b in d['buffers']]
def acc(i):
    a=d['accessors'][i]; bv=d['bufferViews'][a['bufferView']]
    T={5126:np.float32,5123:np.uint16,5125:np.uint32,5121:np.uint8}[a['componentType']]; n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
    off=bv.get('byteOffset',0)+a.get('byteOffset',0); st=bv.get('byteStride',0) or n*np.dtype(T).itemsize
    raw=np.frombuffer(buf[bv['buffer']],np.uint8)[off:off+st*(a['count']-1)+n*np.dtype(T).itemsize]
    return np.stack([np.frombuffer(raw[k*st:k*st+n*np.dtype(T).itemsize].tobytes(),T) for k in range(a['count'])]) if st!=n*np.dtype(T).itemsize else np.frombuffer(raw.tobytes(),T).reshape(a['count'],n)
mesh=[d['meshes'][n['mesh']] for n in d['nodes'] if n.get('name')=='personnage_corps'][0]; p=mesh['primitives'][0]
P=acc(p['attributes']['POSITION']).astype(float); U=acc(p['attributes']['TEXCOORD_0']).astype(float); I=acc(p['indices']).reshape(-1,3).astype(int)
if P[:,1].max()-P[:,1].min()>1.2: P=np.stack([P[:,0],-P[:,2],P[:,1]],1)  # Y-haut -> Z-haut
print('bornes',P.min(0),P.max(0))
pos=np.full((N,N,3),np.nan)
for t in I:
    uv=U[t]*N-.5; x0,y0=np.floor(uv.min(0)).astype(int)-1; x1,y1=np.ceil(uv.max(0)).astype(int)+1
    x0,y0=max(x0,0),max(y0,0); x1,y1=min(x1,N-1),min(y1,N-1)
    if x1<x0 or y1<y0: continue
    X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1)); a,b,c=uv
    den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
    if abs(den)<1e-9: continue
    l0=((b[1]-c[1])*(X-c[0])+(c[0]-b[0])*(Y-c[1]))/den; l1=((c[1]-a[1])*(X-c[0])+(a[0]-c[0])*(Y-c[1]))/den; l2=1-l0-l1
    m=(l0>-.02)&(l1>-.02)&(l2>-.02)
    pos[Y[m],X[m]]=l0[m,None]*P[t[0]]+l1[m,None]*P[t[1]]+l2[m,None]*P[t[2]]
plein=~np.isnan(pos[...,0]); print('occupation',plein.mean())
idx=nd.distance_transform_edt(~plein,return_distances=False,return_indices=True); pos=pos[idx[0],idx[1]]
im=np.asarray(Image.open(f'{S}/tex/champion_tex0.png').convert('RGB').resize((N,N),Image.LANCZOS))/255.
im=np.clip(im,0,1); im=im[idx[0],idx[1]]
f=np.stack([nd.median_filter(im[...,k],3) for k in range(3)],-1)
mx,mn=f.max(-1),f.min(-1); V=mx; Sa=(mx-mn)/np.maximum(mx,1e-3); r,g,b=f[...,0],f[...,1],f[...,2]
dl=np.maximum(mx-mn,1e-4); H=np.where(mx==r,((g-b)/dl)%6,np.where(mx==g,(b-r)/dl+2,(r-g)/dl+4))*60
bleu=(H>195)&(H<250)&(Sa>.42)
orr=(H>18)&(H<62)&(Sa>.30)&(V>.40)
sombre=(V<.27)&~bleu
acier=~(bleu|orr|sombre)
x,y,z=pos[...,0],pos[...,1],pos[...,2]
cape=(z>.76)&(z<1.41)&(y>.055+(1.38-z)*.17)&(np.abs(x)<np.where(z>1.2,.15,.285))
bas=cape&(z<.845)
bleu|=cape&~(orr&(bas|(Sa>.5))); orr&=~bleu; acier&=~bleu; sombre&=~bleu
loin=(np.abs(x)>.30)&bleu&~cape; bleu&=~loin; acier|=loin
bosse=(z>1.548)&(y<-.03)&bleu   # reste de l'ancien cimier sur le front du casque
bleu&=~bosse; acier|=bosse
cl=np.stack([nd.gaussian_filter(m.astype(float),1.3) for m in (acier,orr,bleu,sombre)],-1); k=cl.argmax(-1)
W=np.stack([nd.gaussian_filter((k==i).astype(float),.7) for i in range(4)],-1); W/=W.sum(-1,keepdims=True)
print('parts acier/or/bleu/sombre',[(k==i)[plein].mean().round(3) for i in range(4)])
L=(im*[.3,.59,.11]).sum(-1)
fin0=np.clip(L/np.maximum(nd.gaussian_filter(L,14),.03),.35,1.6)
moyen=np.clip(L/np.maximum(nd.gaussian_filter(L,70),.03),.25,1.7); trait=np.clip(nd.gaussian_filter(L,.8)/np.maximum(nd.gaussian_filter(L,5),.03),.4,1.5)
ac=acier&plein; ref=np.median(L[ac]); absolu=np.clip(nd.gaussian_filter(L,1)/ref,.25,1.7); print('clarté médiane acier',ref)
fin=np.clip(moyen**.7*trait**1.5*absolu**.7,.08,2.0)
def lin(c): return np.array(c)
# plis de la cape : lumière peinte, trous gris comblés par le bleu voisin
ok=((Sa>.55)&(H>195)&(H<250)).astype(float); num=nd.gaussian_filter(L*ok,5); den=nd.gaussian_filter(ok,5); Lb=np.where(den>.25,num/np.maximum(den,1e-3),np.nan)
num2=nd.gaussian_filter(L*ok,45); den2=nd.gaussian_filter(ok,45); moy=num2/np.maximum(den2,1e-3); Lb=np.where(np.isnan(Lb),moy,Lb); pli=np.clip(nd.gaussian_filter(Lb,3)/np.maximum(moy,.02),.6,1.4)
base=[lin((.34,.355,.385)),lin((.72,.40,.115)),lin((.008,.040,.27)),lin((.045,.040,.038))]
amp=[1.0,.95,1.0,.9]
col=sum(W[...,i:i+1]*np.clip(base[i]*(1+amp[i]*(fin[...,None]-1)),0,1) for i in range(4))
col=np.where(cape[...,None]&(k==2)[...,None],np.clip(base[2]*(pli[...,None]**2.2),0,1),col)
met=W@np.array([1,1,0,.75]); rug=W@np.array([.36,.29,.88,.55]); rug=np.clip(rug+W[...,0]*.35*np.clip(1-fin,0,.8)+W[...,1]*.3*np.clip(1-fin,0,.8),.05,1)
haut=.5+.22*nd.gaussian_filter((k==1).astype(float),2.2)-.12*W[...,3]+.50*(np.clip(np.where(trait<.93,trait**1.6,1+.75*(nd.gaussian_filter(fin0,1.8)-1)),.3,1.2)-1)*(W[...,0]+W[...,1]*.8+W[...,3]*.7)
haut+= .18*(np.clip(nd.gaussian_filter(L,2)/np.maximum(nd.gaussian_filter(L,24),.03),.5,1.5)-1)*W[...,2]*(~cape)
haut+=np.where(cape,.55*(pli-1)*W[...,2],0)
def srgb(c): return np.where(c<=.0031308,c*12.92,1.055*np.power(np.maximum(c,1e-6),1/2.4)-.055)
S8=lambda a:(np.clip(a,0,1)*255+.5).astype(np.uint8)
Image.fromarray(S8(srgb(col))).save(f'{S}/tex/couleur.png')
Image.fromarray(S8(np.stack([np.ones_like(met),rug,met],-1))).save(f'{S}/tex/orm.png')
Image.fromarray((np.clip(haut,0,1)*65535).astype(np.uint16)).save(f'{S}/tex/relief.png')
Image.fromarray(S8(np.stack([W[...,0],W[...,1],W[...,2]],-1))).save(f'{S}/tex/masques.png')
v=Image.new('RGB',(2048,1024)); v.paste(Image.open(f'{S}/tex/couleur.png').resize((1024,1024)),(0,0)); v.paste(Image.open(f'{S}/tex/masques.png').resize((1024,1024)),(1024,0)); v.save(f'{S}/tex/apercu.png')
