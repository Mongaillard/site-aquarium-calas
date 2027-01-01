# glb_du_jeu.py <noms… | troupes | decor> : les modèles de la vue à 360°, tels que le jeu les montre, en fichiers standard (.glb : Blender, Unity, Unreal, Godot, Aperçu…), à garder pour
#   d'autres jeux. Une troupe garde ses os et ses gestes (marche, repos, attaque, touche, mort) ; <nom>-etoffe.png dit en blanc ce qui est à la couleur du camp.
#   DOSSIER (jeu/assets/vue360) SORTIE (modeles/legers). Rien n'est recalculé : une seconde par modèle. Une version plus fine, au vrai squelette : conserve360.py.
#   Repère : Y en haut, la troupe regarde vers +Z ; un mètre vaut un. Les os, sans parenté (le jeu ne garde que leurs mouvements), pendent tous à la racine.
import sys,os,io,json,struct,zlib
import numpy as np
from PIL import Image
ICI=os.path.dirname(os.path.abspath(__file__)); D=os.environ.get('DOSSIER') or f'{ICI}/../../jeu/assets/vue360'; OU=os.environ.get('SORTIE') or f'{ICI}/../modeles/legers'
zig=lambda e:np.where(e&1,-((e+1)>>1),e>>1)
def decoupe(A):
    """des matrices (…,3,4) en place, tour (x,y,z,w) et taille ; un os effacé (une flèche partie) devient minuscule"""
    from scipy.spatial.transform import Rotation; R=A[...,:3]; s=np.linalg.norm(R,axis=-2); nul=s.max(-1)<1e-4; R=np.where(nul[...,None,None],np.eye(3),R/np.maximum(s,1e-9)[...,None,:]); u,_,v=np.linalg.svd(R); d=np.linalg.det(u@v); u=u.copy(); u[...,:,2]*=d[...,None]
    return A[...,3],Rotation.from_matrix((u@v).reshape(-1,3,3)).as_quat().reshape(A.shape[:-2]+(4,)),np.where(nul[...,None],1e-4,s)
def lit(nom,r):
    """la forme d'un modèle, avec ou sans os (js/modele360.js dit le rangement)"""
    o=np.frombuffer(zlib.decompress(open(f'{D}/{nom}.bin','rb').read()),np.uint8).astype(np.int64); n,m=r['n'],r['i']; C=[np.cumsum(zig(o[2*c*n:2*c*n+n]|(o[2*c*n+n:2*c*n+2*n]<<8))) for c in range(5)]; lo,hi=np.array(r['min']),np.array(r['max'])
    P=np.stack(C[:3],1)/8191*(hi-lo)+lo; d=10*n; e=o[d:d+m]|(o[d+m:d+2*m]<<8)|(o[d+2*m:d+3*m]<<16); h=np.concatenate([[0],np.cumsum(e==0)[:-1]]); T=(h-e).reshape(-1,3); q=dict(P=P,uv=np.stack(C[3:],1)/4095,T=T)
    if r.get('os'): s=o[d+3*m:d+3*m+11*n].reshape(11,n); q|=dict(os=s[:4].T,parts=s[4:8].T,N=np.where(s[8:]>127,s[8:]-256,s[8:]).T/127.)
    else:       # (le jeu déduit la lumière des facettes : une normale par sommet, pesée par l'aire, adoucie entre les sommets au même point)
        f=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); N=np.zeros_like(P)
        for k in range(3): np.add.at(N,T[:,k],f)
        q['N']=N
    q['N']=q['N']/np.maximum(np.linalg.norm(q['N'],axis=1,keepdims=True),1e-9); q['N'][np.abs(q['N']).sum(1)<.5]=(0,1,0); return q
def convertit(nom,r,f):
    M=lit(nom,r); n=len(M['P']); vues=[];bouts=[];acc=[]; pos=0
    def pose(b,cible=None):
        nonlocal pos
        q=dict(buffer=0,byteOffset=pos,byteLength=len(b))|(dict(target=cible) if cible else {}); vues.append(q); b=b+b'\0'*(-len(b)%4); bouts.append(b); pos+=len(b); return len(vues)-1
    def ajoute(a,type_,comp,cible=None,borne=False,norme=False):
        a=np.ascontiguousarray(a); assert a.dtype.kind!='f' or np.isfinite(a).all(),f'{nom} : un nombre impossible'
        q=dict(bufferView=pose(a.tobytes(),cible),componentType=comp,count=len(a),type=type_)|(dict(min=[float(x) for x in np.atleast_1d(a.min(0))],max=[float(x) for x in np.atleast_1d(a.max(0))]) if borne else {})|(dict(normalized=True) if norme else {}); acc.append(q); return len(acc)-1
    at=dict(POSITION=ajoute(M['P'].astype('<f4'),'VEC3',5126,34962,True),NORMAL=ajoute(M['N'].astype('<f4'),'VEC3',5126,34962),TEXCOORD_0=ajoute(M['uv'].astype('<f4'),'VEC2',5126,34962)); noeuds=[dict(name=nom+'-forme',mesh=0)]; extra={}
    im=Image.open(f'{D}/{r["image"]}.webp'); a=np.array(im.convert('RGBA'))
    if r.get('os'):
        O=r['os']; w=M['parts'].astype(int); w[:,0]+=255-w.sum(1); at['JOINTS_0']=ajoute(np.where(w>0,M['os'],0).astype(np.uint8),'VEC4',5121,34962); at['WEIGHTS_0']=ajoute(w.astype(np.uint8),'VEC4',5121,34962,False,True)
        g=np.frombuffer(zlib.decompress(open(f'{D}/{nom}-gestes.bin','rb').read()),np.uint8).astype(np.int64); L=len(g)//2; G=((np.cumsum(zig(g[:L]|(g[L:]<<8)).reshape(-1,O*12),0)+32768)%65536-32768)/32767; G=G.reshape(-1,O,3,4).copy(); G[...,3]*=r['portee']
        c=np.zeros((O,3)); q=np.zeros(O)        # chaque os, au repos, au milieu des points qu'il porte
        for k in range(4): np.add.at(c,M['os'][:,k],M['P']*w[:,k:k+1]); np.add.at(q,M['os'][:,k],w[:,k])
        c=np.where(q[:,None]>0,c/np.maximum(q,1)[:,None],M['P'].mean(0)); G[...,3]+=np.einsum('foij,oj->foi',G[...,:3],c); B=np.tile(np.eye(4),(O,1,1)); B[:,:3,3]=-c; ib=ajoute(B.transpose(0,2,1).astype('<f4'),'MAT4',5126); t,tour,s=decoupe(G); vu=s.max(-1)>1e-3
        for i in range(1,len(tour)): j=(tour[i]*tour[i-1]).sum(1)<0; tour[i,j]*=-1
        noeuds[0]['skin']=0; noeuds+=[dict(name=f'os-{i:02d}',translation=c[i].tolist()) for i in range(O)]; racine=dict(name=nom,children=list(range(O+1))); extra['skins']=[dict(name=nom,joints=list(range(1,O+1)),inverseBindMatrices=ib,skeleton=O+1)]; an=[]; fixe=ajoute(np.zeros(1,'<f4'),'SCALAR',5126,None,True)
        for ge,(d,nb,du,bo,_) in r['gestes'].items():
            l=list(range(d,d+nb))+([d] if bo else []); tps=ajoute((np.arange(len(l))*du/(nb if bo else max(1,nb-1))).astype('<f4'),'SCALAR',5126,None,True); ca=[];ech=[]
            for i in range(O):
                qt=tour[l,i].copy()
                if bo and qt[-1]@qt[-2]<0: qt[-1]*=-1
                for quoi,x,ty,inter in(('translation',t[l,i],'VEC3','LINEAR'),('rotation',qt,'VEC4','LINEAR'),('scale',s[l,i],'VEC3','LINEAR' if vu[l,i].all() else 'STEP')):
                    if quoi=='scale' and np.abs(s[:,i]-1).max()<4e-3: continue
                    if np.abs(x-x[:1]).max()<1e-5: x=x[:1]
                    ech.append(dict(input=tps if len(x)>1 else fixe,output=ajoute(x.astype('<f4'),ty,5126),interpolation=inter)); ca.append(dict(sampler=len(ech)-1,target=dict(node=i+1,path=quoi)))
            an.append(dict(name=ge,channels=ca,samplers=ech,extras=dict(boucle=bool(bo),duree=du)))
        extra['animations']=an
        if r.get('troupe'): Image.fromarray(np.clip((255-a[...,3].astype(float))/127*255,0,255).astype(np.uint8)).resize((im.width//2,im.height//2),Image.BOX).save(f'{f}-etoffe.png',optimize=True)
    else: racine=dict(name=nom,children=[0])
    noeuds.append(racine); E=r.get('echelle',1); racine|=dict(scale=[E]*3) if E!=1 else {}
    it=ajoute(M['T'].reshape(-1).astype('<u4' if n>65535 else '<u2'),'SCALAR',5125 if n>65535 else 5123,34963); b=io.BytesIO(); mat=dict(name=nom,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=.85))
    if r.get('troue'): Image.fromarray(a).save(b,'PNG'); genre='image/png'; mat|=dict(alphaMode='MASK',alphaCutoff=.5,doubleSided=True)
    else: Image.fromarray(a[...,:3]).save(b,'JPEG',quality=92,subsampling=0); genre='image/jpeg'
    ims=[dict(name=nom+'-couleur',mimeType=genre,bufferView=pose(b.getvalue()))]
    J=dict(asset=dict(version='2.0',generator='atelier-blender glb_du_jeu.py'),scene=0,scenes=[dict(name=nom,nodes=[len(noeuds)-1])],nodes=noeuds,meshes=[dict(name=nom,primitives=[dict(attributes=at,indices=it,material=0)])],materials=[mat],textures=[dict(source=0,sampler=0)],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)],images=ims,accessors=acc,bufferViews=vues,buffers=[dict(byteLength=pos)])|extra
    j=json.dumps(J,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode(); j+=b' '*(-len(j)%4); b=b''.join(bouts); open(f+'.neuf','wb').write(struct.pack('<4sII',b'glTF',2,28+len(j)+len(b))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(b),b'BIN\0')+b); os.replace(f+'.neuf',f+'.glb'); return n,len(M['T']),os.path.getsize(f+'.glb')
if __name__=='__main__':
    R=json.load(open(f'{D}/modeles.json')); os.makedirs(OU,exist_ok=True); noms=sys.argv[1:]
    if noms==['troupes']: noms=[k for k,v in R.items() if v.get('os')]
    if noms==['decor']: noms=[k for k,v in R.items() if not v.get('os') and not k.endswith('-loin')]
    for k in noms: a,b,c=convertit(k,R[k],f'{OU}/{k}'); print(k,a,'points',b,'facettes',f'{c/1e6:.2f} Mo',flush=True)
