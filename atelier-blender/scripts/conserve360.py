# conserve360.py <nom> : une troupe en vrai fichier 3D, de belle qualité, à garder pour d'autres jeux : <nom>.glb s'ouvre dans Blender, Unity, Unreal, Godot…
#   Donne <nom>.glb (forme, couleur nue, relief, rugosité et métal, squelette de l'atelier au complet, un mouvement par geste) et <nom>-etoffe.png (en blanc : ce qui se teint à la couleur du camp).
#   Réglages : SORTIE (dossier, « modeles » par défaut) TEX=2048 GR=2 FACETTES=45000 OS=100 FILS=2 ; RELEVE=<fichier> : garde le relevé (le même que celui d'anime360.py)
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from anime360 import *; from cuisson360 import *; import struct,io
def nues(M_):
    """chaque matière dira sa couleur nue, puis (rugosité, métal), au lieu de son éclat. Rend de quoi choisir"""
    S={}
    for m in M_:
        t=m.node_tree; s=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output); av=s.inputs[0].links[0].from_socket if s.inputs[0].links else None; p=next((n for n in t.nodes if n.type=='BSDF_PRINCIPLED'),None); e1,e2=t.nodes.new('ShaderNodeEmission'),t.nodes.new('ShaderNodeEmission'); cc=t.nodes.new('ShaderNodeCombineColor'); t.links.new(cc.outputs[0],e2.inputs[0])
        def relie(e,v): t.links.new(e.links[0].from_socket,v) if e.links else setattr(v,'default_value',e.default_value)
        if p: relie(p.inputs['Base Color'],e1.inputs[0]); relie(p.inputs['Roughness'],cc.inputs[1]); relie(p.inputs['Metallic'],cc.inputs[2])
        else:      # (une matière qui brille d'elle-même : sa couleur est celle de sa lumière)
            e=next((n for n in t.nodes if n.type=='EMISSION' and n not in(e1,e2)),None); cc.inputs[1].default_value=.8; relie(e.inputs[0],e1.inputs[0]) if e else None
        S[m]=dict(t=t,s=s,relief=av,couleur=e1.outputs[0],matiere=e2.outputs[0])
    return lambda q:[x['t'].links.new(x[q],x['s'].inputs[0]) for x in S.values() if x[q]]
def cuit_nu(M,TEX=2048,GR=2):
    """rend uv (origine en haut), et les images : couleur, relief (tangent), matiere (vert : rugosité, bleu : métal), étoffe"""
    R=M.R; sc=bpy.context.scene; parts=M.peaux; fi=np.ones(len(M.V))
    for c,r,k in reperes(R): fi=fi*(1+(min(k,5.)**.5-1)*np.clip(1.5-np.linalg.norm(M.V-c,axis=1)/r,0,1))
    uv,o=patron(M.V,M.T,fi[M.T].mean(1),TEX,marge=3,maxi=420); bpy.data.objects.remove(o); sc.render.engine='CYCLES'; sc.render.threads_mode='FIXED'; sc.render.threads=int(os.environ.get('FILS','2')); sc.cycles.device='CPU'; sc.cycles.samples=1; sc.cycles.use_denoising=False; sc.cycles.max_bounces=0; sobre(sc,2048); mats={m for q in parts for i in q.pieces for m in R.pieces[i].mats if m}
    for q in R.pieces: q.haut.hide_render=True
    dep=[]; na=0
    for q in parts: d=np.zeros(3); na+=bool(q.outil); d[0]=4.*na if q.outil else 0; dep.append(d); q.fins=reunit([R.pieces[i].haut for i in q.pieces if R.pieces[i].haut]); au_jour(q.fins); [setattr(h,'location',tuple(d)) for h in q.fins]
    bas=[]
    for j,(q,v,t) in enumerate(M.parts):
        b=maille_('bas',v+dep[j],t); b.data.uv_layers.new(name='plan').uv.foreach_set('vector',uv[M.piece==j].astype('f4').ravel()); b.data.polygons.foreach_set('use_smooth',[True]*len(t)); b.data.materials.append(m_uni('bas',(.5,.5,.5),.9)); b.hide_render=True; b.hide_set(True); bas.append(b)
    vus=[m for b in bas for m in b.data.materials]; bk=sc.render.bake; bk.view_from='ABOVE_SURFACE'; bk.normal_space='TANGENT'; montre=nues(mats); F,X=places(uv,M.V,M.T,TEX); dedans=F>=0
    def passe(genre):
        n=TEX*GR; im=bpy.data.images.new('nu',n,n,alpha=True,float_buffer=True); im.colorspace_settings.name='Non-Color'; cible(vus,im); montre('relief') if genre=='NORMAL' else None
        for j,(q,b) in enumerate(zip(parts,bas)):
            [(setattr(h,'hide_render',p is not q),h.hide_set(p is not q)) for p in parts for h in p.fins]; b.hide_render=False; b.hide_set(False); seul(*q.fins,b); e,l=(.006,.014) if q.outil else (.012,.030); bpy.ops.object.bake(type=genre,use_clear=j==0,margin=0,use_selected_to_active=True,cage_extrusion=e,max_ray_distance=l); b.hide_render=True; b.hide_set(True)
        dit('  ',genre,memoire()); a=lit_(im); bpy.data.images.remove(im); k=(a[...,3:]>.5).astype('f4'); a=a[...,:3]; a*=k; red=lambda x:x.reshape(TEX,GR,TEX,GR,-1).sum((1,3)); nb=red(k); return red(a)/np.maximum(nb,1e-6),nb[...,0]>0
    def comble(a,vu):      # d'abord au plus près sur le modèle, puis, hors des morceaux, au plus près dans l'image
        for g in range(len(parts)):
            m=dedans&(np.where(dedans,M.piece[F],-1)==g); p,t=m&vu,m&~vu
            if p.any() and t.any(): a[t]=a[p][cKDTree(X[p]).query(X[t],workers=2)[1]]
        j=nd.distance_transform_edt(~(vu|dedans),return_distances=False,return_indices=True); return a[tuple(j)]
    I={}; oct_=lambda x:Image.fromarray(np.round(np.clip(x[::-1],0,1)*255).astype(np.uint8))
    montre('couleur'); a,vu=passe('EMIT'); a=np.clip(comble(a,vu),0,1); I['couleur']=oct_(np.where(a<=.0031308,a*12.92,1.055*a**(1/2.4)-.055)); dit('couleur nue, manque',round(float((dedans&~vu).sum()/dedans.sum()),3))
    montre('matiere'); a,vu=passe('EMIT'); a=comble(a,vu); a[...,0]=1; a[...,1]=np.clip(a[...,1],.05,1); I['matiere']=oct_(a); dit('rugosité et métal')
    re=temoin(mats,set(R.equipe)); a,vu=passe('EMIT'); I['etoffe']=oct_(comble(a,vu)[...,0]); [t.nodes.remove(e) for t,_,_,e in re]; dit('étoffe')
    a,vu=passe('NORMAL'); a=a*2-1; plat=(np.linalg.norm(a,axis=2)<.3)|(a[...,2]<.08); a=np.where((plat|~vu)[...,None],(0,0,1.),a); a/=np.linalg.norm(a,axis=2,keepdims=True); I['relief']=oct_(np.where(dedans[...,None],a,(0,0,1.))*.5+.5); dit('relief, points refusés',round(float((plat&dedans).sum()/dedans.sum()),3)); uv=uv.copy(); uv[...,1]=1-uv[...,1]; return uv,I
def decoupe_(P):
    """des matrices (…,4,4) en déplacement, tour (x,y,z,w) et taille"""
    from scipy.spatial.transform import Rotation; A=P[...,:3,:3]; s=np.linalg.norm(A,axis=-2); nul=s.max(-1)<1e-5; A=np.where(nul[...,None,None],np.eye(3),A/np.maximum(s,1e-9)[...,None,:]); u,_,v=np.linalg.svd(A); q=Rotation.from_matrix((u@v).reshape(-1,3,3)).as_quat().reshape(P.shape[:-2]+(4,)); return P[...,:3,3],q,np.where(nul[...,None],1e-4,s)
def glb(M,uv,I,f):
    """le fichier : la norme glTF 2.0, en un seul morceau. Repère : Y en haut, la troupe regarde vers +Z ; en mètres"""
    k=[k for k,o in enumerate(M.noms) if not o.startswith('etoffe') or M.W[:,k].sum()>1e-6]; M.noms=[M.noms[i] for i in k]; M.B=M.B[k]; M.W=M.W[:,k]      # (l'allègement laisse parfois un os d'étoffe sans un seul point : il n'a plus de place où se poser)
    R=M.R; cv=np.eye(4); cv[:3,:3]=JEU_; n=len(M.noms); F_=R.n; Z4=lambda b:np.concatenate([b,np.broadcast_to([[0,0,0,1.]],b.shape[:-2]+(1,4))],-2); par=getattr(R,'parents',{}); vrais={}
    for (a,o),P in R.os.items(): vrais.setdefault(o if o not in vrais else f'{a}.{o}',(a,P))
    V=M.V.copy(); N=M.N.copy(); B=Z4(M.B).copy(); repos=np.tile(np.eye(4),(n,1,1)); parent=[None]*n; mains=[h for h in('hand_r','hand_l') if h in vrais]
    for k,o in enumerate(M.noms):
        if o in vrais:
            a,P=vrais[o]; repos[k]=P[0]; q=par.get((a,o.split('.')[-1]))
            while q and q not in M.noms: q=par.get((a,q))
            parent[k]=q
        elif o.startswith('etoffe'):      # (un os d'étoffe pend au vrai os dont il partage le plus de points)
            w=(M.W[:,k:k+1]*M.W).sum(0); w[[j for j,x in enumerate(M.noms) if x not in vrais]]=-1; parent[k]=M.noms[int(w.argmax())]; w=M.W[:,k]; repos[k][:3,3]=(M.V*w[:,None]).sum(0)/w.sum()
    for j,q in enumerate(M.peaux):       # chaque arme, dans la pose de base, se met dans la main qui la tient
        if not q.outil: continue
        s=slice(M.deb[j],M.deb[j+1]); os_=[k for k in range(n) if M.W[s,k].max()>.01]; vu=np.nonzero(R.pieces[q.pieces[0]].vu)[0]; k=os_[0]; r=[np.abs((np.linalg.inv(vrais[h][1][vu])@B[k][vu])-(np.linalg.inv(vrais[h][1][vu[0]])@B[k][vu[0]])).sum((1,2)).mean() for h in mains]
        if not mains: continue
        h=mains[int(np.argmin(r))]; H=vrais[h][1]; t=getattr(R.pieces[q.pieces[0]],'ref',vu[0]); G_=H[0]@np.linalg.inv(H[t])@B[k][t]; V[s]=V[s]@G_[:3,:3].T+G_[:3,3]; N[s]=N[s]@G_[:3,:3].T
        for k in os_: B[k]=B[k]@np.linalg.inv(G_); repos[k][:3,:3]=H[0][:3,:3]/np.linalg.norm(H[0][:3,:3],axis=0); repos[k][:3,3]=H[0][:3,3]; parent[k]=h
    for k in range(n):       # (sans agrandissement : des os au repos bien d'équerre)
        u,_,v=np.linalg.svd(repos[k][:3,:3]); repos[k][:3,:3]=u@v
    W_=cv@B@repos[:,None]; rp=cv@repos; rang=[]; faits=set()      # W_ : chaque os, image par image, dans le monde
    while len(rang)<n: a=[k for k in range(n) if k not in rang and (parent[k] is None or parent[k] in faits)]; assert a,'os en boucle'; rang+=a; faits|={M.noms[k] for k in a}
    ix={M.noms[k]:i for i,k in enumerate(rang)}; W_=W_[rang]; rp=rp[rang]; pa=[ix[parent[k]] if parent[k] else None for k in rang]; noms=[M.noms[k] for k in rang]; W=M.W[:,rang]
    plein=W_.copy(); cache=np.linalg.norm(plein[...,:3,:3],axis=(2,3))<1e-5
    for i in range(n): plein[i][cache[i]]=plein[i][cache[i]]@np.eye(4); plein[i,cache[i],:3,:3]=np.eye(3)*1e-4
    loc=np.stack([plein[i] if pa[i] is None else np.linalg.inv(plein[pa[i]])@plein[i] for i in range(n)]); rl=np.stack([rp[i] if pa[i] is None else np.linalg.inv(rp[pa[i]])@rp[i] for i in range(n)])
    # les sommets : un par (point, place dans l'image)
    l=M.T.reshape(-1); u=uv.reshape(-1,2).astype('f4'); c=np.concatenate([l[:,None],np.round(u*65536).astype(int)],1); _,pr,inv=np.unique(c,axis=0,return_index=True,return_inverse=True); g=l[pr]; o4=np.argsort(-W,1,kind='stable')[:,:4]; w4=np.take_along_axis(W,o4,1); o4=np.where(w4>.002,o4,0); w4=np.where(w4>.002,w4,0); w4=np.round(w4/w4.sum(1,keepdims=True)*255).astype(int); w4[:,0]+=255-w4.sum(1)
    v=(V[g]@JEU_.T).astype('<f4'); no=N[g]@JEU_.T; no/=np.maximum(np.linalg.norm(no,axis=1,keepdims=True),1e-9); bouts=[];vues=[];acc=[]; pos=0
    def pose_(b,cible=None):
        nonlocal pos
        q=dict(buffer=0,byteOffset=pos,byteLength=len(b)); q|=dict(target=cible) if cible else {}; vues.append(q); b=b+b'\0'*(-len(b)%4); bouts.append(b); pos+=len(b); return len(vues)-1
    def ajoute(a,type_,comp,cible=None,borne=False,norme=False):
        assert a.dtype.kind!='f' or np.isfinite(a).all(),'un nombre impossible dans le .glb'
        q=dict(bufferView=pose_(a.tobytes(),cible),componentType=comp,count=len(a),type=type_); q|=dict(min=[float(x) for x in np.atleast_1d(a.min(0))],max=[float(x) for x in np.atleast_1d(a.max(0))]) if borne else {}; q|=dict(normalized=True) if norme else {}; acc.append(q); return len(acc)-1
    at=dict(POSITION=ajoute(v,'VEC3',5126,34962,True),NORMAL=ajoute(no.astype('<f4'),'VEC3',5126,34962),TEXCOORD_0=ajoute(u[pr].astype('<f4'),'VEC2',5126,34962),JOINTS_0=ajoute(o4[g].astype(np.uint8),'VEC4',5121,34962),WEIGHTS_0=ajoute(w4[g].astype(np.uint8),'VEC4',5121,34962,False,True)); ind=ajoute(inv.reshape(-1).astype('<u4'),'SCALAR',5125,34963)
    ims=[]
    for q,k in(('couleur',93),('relief',95),('matiere',92)): b=io.BytesIO(); I[q].convert('RGB').save(b,'JPEG',quality=k,subsampling=0); ims.append(dict(name=f'{R.nom}-{q}',mimeType='image/jpeg',bufferView=pose_(b.getvalue())))
    t,r,s=decoupe_(rl); noeuds=[dict(name=noms[i],translation=t[i].tolist(),rotation=r[i].tolist()) for i in range(n)]
    for i in range(n):
        if pa[i] is not None: noeuds[pa[i]].setdefault('children',[]).append(i)
    ib=ajoute(np.linalg.inv(rp).transpose(0,2,1).astype('<f4'),'MAT4',5126); racines=[i for i in range(n) if pa[i] is None]; noeuds+= [dict(name=R.nom+'-forme',mesh=0,skin=0),dict(name=R.nom,children=racines+[n])]; an=[]; T_,Q_,S_=decoupe_(loc)
    for q in range(1,F_): m=(Q_[:,q]*Q_[:,q-1]).sum(1)<0; Q_[m,q]*=-1
    for ge,(d,nb,du,bo) in R.gestes.items():
        l=list(range(d,d+nb))+([d] if bo else []); tps=ajoute((np.arange(len(l))*du/(nb if bo else max(1,nb-1))).astype('<f4'),'SCALAR',5126,None,True); ca=[];ech=[]
        for i in range(n):
            q=Q_[i,l].copy()
            if bo and q[-1]@q[-2]<0: q[-1]*=-1
            for nom_,a,ty,re,inter in(('translation',T_[i,l],'VEC3',t[i],'LINEAR'),('rotation',q,'VEC4',r[i],'LINEAR'),('scale',S_[i,l],'VEC3',np.ones(3),'STEP')):
                if nom_=='scale' and np.abs(a-1).max()<2e-3: continue      # (un os qui n'est jamais agrandi n'en dit rien)
                if np.abs(a-a[:1]).max()<1e-6: a=a[:1]
                e=tps if len(a)>1 else None
                if e is None: e=ajoute(np.zeros(1,'<f4'),'SCALAR',5126,None,True)
                ech.append(dict(input=e,output=ajoute(np.ascontiguousarray(a).astype('<f4'),ty,5126),interpolation=inter)); ca.append(dict(sampler=len(ech)-1,target=dict(node=i,path=nom_)))
        an.append(dict(name=ge,channels=ca,samplers=ech,extras=dict(boucle=bool(bo),duree=du)))
    J=dict(asset=dict(version='2.0',generator='atelier-blender conserve360.py'),scene=0,scenes=[dict(name=R.nom,nodes=[n+1])],nodes=noeuds,meshes=[dict(name=R.nom,primitives=[dict(attributes=at,indices=ind,material=0)])],skins=[dict(name=R.nom,joints=list(range(n)),inverseBindMatrices=ib,skeleton=n+1)],materials=[dict(name=R.nom,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicRoughnessTexture=dict(index=2)),normalTexture=dict(index=1))],textures=[dict(source=i,sampler=0) for i in range(3)],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=10497,wrapT=10497)],images=ims,animations=an,accessors=acc,bufferViews=vues,buffers=[dict(byteLength=pos)])
    j=json.dumps(J,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode(); j+=b' '*(-len(j)%4); b=b''.join(bouts); open(f+'.neuf','wb').write(struct.pack('<4sII',b'glTF',2,28+len(j)+len(b))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(b),b'BIN\0')+b); os.replace(f+'.neuf',f); return len(v),len(M.T),n
if __name__=='__main__':
    nom=sys.argv[1]; D=os.environ.get('SORTIE') or f'{ICI360}/../modeles'; os.makedirs(D,exist_ok=True); f=os.environ.get('RELEVE')
    if f and os.path.exists(f+'.pkl'): R=reprend(f); dit('relevé repris')
    else:
        R=releve(nom)
        if f: garde(R,f); R=reprend(f)
    M=fine(R,int(os.environ.get('FACETTES','45000'))); squelette_(M,int(os.environ.get('OS','100')),libre=False,doigts=True,sur=5000); e=M.e[1:]; dit('écart moyen',round(1e3*float(e.mean()),1),'mm, 99e centile',round(1e3*float(np.percentile(e,99)),1),'mm')
    allege(M,True); uv,I=cuit_nu(M,int(os.environ.get('TEX','2048')),int(os.environ.get('GR','2'))); a=glb(M,uv,I,f'{D}/{nom}.glb'); I['etoffe'].resize((1024,1024),Image.BOX).save(f'{D}/{nom}-etoffe.png',optimize=True); dit('CONSERVÉ',nom,a[0],'sommets',a[1],'facettes',a[2],'os',len(R.gestes),'gestes',round(os.path.getsize(f'{D}/{nom}.glb')/1e6,1),'Mo')
