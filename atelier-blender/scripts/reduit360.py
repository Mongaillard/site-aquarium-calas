# reduit360.py : réduit une peau à tant de facettes, sans perdre sa silhouette dans AUCUNE des poses qu'on lui montre (un genou garde les facettes qu'il
# lui faut pour plier). Fusion d'arêtes à moindre écart (quadriques de Garland et Heckbert), additionnées sur toutes les poses ; `poids` dit où
# l'écart compte davantage (un visage, une main) ou moins (ce qu'on n'aperçoit que rarement).
import heapq
import numpy as np
def aretes(T): e=np.sort(np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1); return np.unique(e,axis=0,return_counts=True)
def compacte(T): v,t=np.unique(T,return_inverse=True); return v,t.reshape(-1,3)
def reduit(V,T,but,poids=None,bord=2.,forme=2e-3,puissance=.0,maxi=None,fil=None,qui=False):
    """V : (P,n,3), la même peau dans P poses (la première est la pose de base) ; but : nombre de facettes. maxi : longueur d'arête à ne pas dépasser. fil : une facette dix-sept fois plus longue que large est refusée ; ici, seulement si elle est aussi plus étroite que cela (en mètres). Rend V' (P,m,3), T' ; et, si `qui`, de quel point de départ vient chacun (deux points ne se fondent que le long d'une arête : il est toujours de la même peau)."""
    V=np.array(V,float); P,n,_=V.shape; T=np.array(T,np.int64); w=np.ones(n) if poids is None else np.asarray(poids,float); wf=w[T].mean(1)
    a,b,c=(V[:,T[:,i]] for i in range(3)); N=np.cross(b-a,c-a); ar=np.linalg.norm(N,axis=2)/2; N/=np.maximum(2*ar,1e-15)[...,None]; ar0=ar[0]; k=ar*wf[None]/P; d=-(N*a).sum(2); A_=np.einsum('pf,pfi,pfj->pfij',k,N,N); b_=(k*d)[...,None]*N; c_=k*d*d
    QA=np.zeros((n,P,3,3)); Qb=np.zeros((n,P,3)); Qc=np.zeros((n,P)); S=np.zeros(n)
    for i in range(3): np.add.at(QA,T[:,i],A_.transpose(1,0,2,3)); np.add.at(Qb,T[:,i],b_.transpose(1,0,2)); np.add.at(Qc,T[:,i],c_.T); np.add.at(S,T[:,i],ar0*wf)
    NA=np.zeros((n,3)); SA=np.zeros(n)
    for i in range(3): np.add.at(NA,T[:,i],N[0]*ar0[:,None]); np.add.at(SA,T[:,i],ar0)
    # les bords (là où la peau s'arrête, cachée) tiennent leur place
    E,nb=aretes(T); d1={}
    for f,(x,y,z) in enumerate(T.tolist()):
        for u,v in((x,y),(y,z),(z,x)): d1[(u,v) if u<v else (v,u)]=f
    for (u,v),m in zip(E.tolist(),nb.tolist()):
        if m!=1: continue
        f=d1[(u,v)]; e=V[:,v]-V[:,u]; l=np.linalg.norm(e,axis=1); nn=np.cross(e,N[:,f]); nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-12); k_=bord*l*l*(w[u]+w[v])/2/P; dd=-(nn*V[:,u]).sum(1)
        A1=np.einsum('p,pi,pj->pij',k_,nn,nn); 
        for x in(u,v): QA[x]+=A1; Qb[x]+=(k_*dd)[:,None]*nn; Qc[x]+=k_*dd*dd
    Vv=V.transpose(1,0,2).copy(); I3=np.eye(3)
    def couts(i,j):
        A=QA[i]+QA[j]; b=Qb[i]+Qb[j]; c=Qc[i]+Qc[j]; vi,vj=Vv[i],Vv[j]; mi=(vi+vj)/2; tr=np.trace(A,axis1=2,axis2=3)[...,None]; l=tr*3e-3+1e-14; X=np.linalg.solve(A+l[...,None]*I3,(l*mi-b)[...,None])[...,0]; lo=np.linalg.norm(vi-vj,axis=2); e=np.linalg.norm(X-mi,axis=2); mal=(e>lo*1.2).any(1); X[mal]=mi[mal]
        q=(np.einsum('mpi,mpij,mpj->mp',X,A,X)+2*(b*X).sum(2)+c).clip(0).sum(1); s=S[i]+S[j]; l0=lo.max(1); q=q+forme*l0*l0*s
        if puissance: q=q*np.maximum(s,1e-12)**-puissance
        if maxi: q=np.where(l0>maxi,q+1e3*l0,q)
        return q,X
    F=[t for t in T.tolist()]; vif=[True]*len(F); VF=[set() for _ in range(n)]
    for f,t in enumerate(F): [VF[x].add(f) for x in t]
    ver=[0]*n; tas=[]; i,j=E[:,0],E[:,1]
    for s in range(0,len(E),20000): q,_=couts(i[s:s+20000],j[s:s+20000]); tas+=[(float(x),int(u),int(v),0,0) for x,u,v in zip(q,i[s:s+20000],j[s:s+20000])]
    heapq.heapify(tas); reste=len(F); rates=0
    def voisins(x): r=set(); [r.update(F[f]) for f in VF[x]]; r.discard(x); return r
    while reste>but and tas:
        q,u,v,a,b=heapq.heappop(tas)
        if a!=ver[u] or b!=ver[v]: continue
        com=VF[u]&VF[v]
        if not com: continue
        nu,nv=voisins(u),voisins(v)
        if len(nu&nv)!=len(com): continue      # (la peau ne se pince pas)
        _,X=couts(np.array([u]),np.array([v])); X=X[0]; fs=list((VF[u]|VF[v])-com)
        if fs:
            t=np.array([F[f] for f in fs]); A0=Vv[t].transpose(2,0,1,3); m=(t==u)|(t==v); A1=np.where(m[None,...,None],X[:,None,None],A0); n0=np.cross(A0[:,:,1]-A0[:,:,0],A0[:,:,2]-A0[:,:,0]); n1=np.cross(A1[:,:,1]-A1[:,:,0],A1[:,:,2]-A1[:,:,0]); l0=np.linalg.norm(n0,axis=2); l1=np.linalg.norm(n1,axis=2); co=(n0*n1).sum(2)/np.maximum(l0*l1,1e-20)
            e2=np.maximum(np.maximum(((A1[0,:,1]-A1[0,:,0])**2).sum(1),((A1[0,:,2]-A1[0,:,1])**2).sum(1)),((A1[0,:,0]-A1[0,:,2])**2).sum(1)); fin=l1[0]/np.maximum(e2,1e-20)      # (ni retournée, ni réduite à un fil)
            f0=l0[0]/np.maximum(np.maximum(np.maximum(((A0[0,:,1]-A0[0,:,0])**2).sum(1),((A0[0,:,2]-A0[0,:,1])**2).sum(1)),((A0[0,:,0]-A0[0,:,2])**2).sum(1)),1e-20)
            na=np.where(m[...,None],(NA[u]+NA[v])[None,None],NA[t]).sum(1); sa=np.where(m,SA[u]+SA[v],SA[t]).sum(1); ln=np.linalg.norm(na,axis=1); dos=(ln>.45*sa)&((n1[0]*na).sum(1)<.12*l1[0]*ln)      # (jamais tournée le dos à la peau d'origine)
            if dos.any() or (co[0]<.25).any() or (co<-.1).any() or ((fin<.06)&(fin<f0)&(fil is None or l1[0]<fil*np.sqrt(e2))).any(): rates+=1; continue
        for f in com:
            for x in F[f]: VF[x].discard(f)
            vif[f]=False
        reste-=len(com)
        for f in VF[v]: F[f]=[u if x==v else x for x in F[f]]; VF[u].add(f)
        VF[v]=set(); Vv[u]=X; QA[u]+=QA[v]; Qb[u]+=Qb[v]; Qc[u]+=Qc[v]; S[u]+=S[v]; NA[u]+=NA[v]; SA[u]+=SA[v]; ver[u]+=1; ver[v]+=1; N_=list(voisins(u))
        if N_:
            q,_=couts(np.full(len(N_),u),np.array(N_))
            for x,z in zip(q.tolist(),N_): heapq.heappush(tas,(x,u,z,ver[u],ver[z]))
    T2=np.array([t for t,k in zip(F,vif) if k],np.int64); v,t=compacte(T2); return (Vv[v].transpose(1,0,2),t,v) if qui else (Vv[v].transpose(1,0,2),t)
def gros(V,T,but):
    """un premier passage, vite fait, par Blender (une seule pose) : de quelques centaines de milliers de facettes à quelques milliers. Rend V, T"""
    if len(T)<=but: return V,T
    import bpy
    me=bpy.data.meshes.new('gros'); me.vertices.add(len(V)); me.vertices.foreach_set('co',np.asarray(V,'f4').ravel()); me.loops.add(T.size); me.loops.foreach_set('vertex_index',np.asarray(T,np.int32).ravel()); me.polygons.add(len(T)); me.polygons.foreach_set('loop_start',np.arange(0,T.size,3,dtype=np.int32)); me.update(calc_edges=True); o=bpy.data.objects.new('gros',me); bpy.context.scene.collection.objects.link(o)
    m=o.modifiers.new('d','DECIMATE'); m.ratio=but/len(T); m.use_collapse_triangulate=True
    dg=bpy.context.evaluated_depsgraph_get(); q=o.evaluated_get(dg).to_mesh(); q.calc_loop_triangles(); v=np.empty(len(q.vertices)*3,'f4'); q.vertices.foreach_get('co',v); t=np.empty(len(q.loop_triangles)*3,np.int32); q.loop_triangles.foreach_get('vertices',t); o.evaluated_get(dg).to_mesh_clear(); bpy.data.objects.remove(o); bpy.data.meshes.remove(me); return v.reshape(-1,3).astype(float),t.reshape(-1,3).astype(np.int64)
