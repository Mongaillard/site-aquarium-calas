# cuisson360.py : l'image d'une troupe légère, photographiée sur la vraie (tous ses poils, ses broderies, ses gravures), sous le ciel large et d'aplomb
# de betes360.py : le côté du soleil se calcule en direct dans le jeu. Chaque peau n'est photographiée que sur ses propres pièces ; les armes, à part.
import os,math; import numpy as np, bpy
from studio import eclaire,reflets; from pieces import objet,m_uni
from mathutils import Vector as V_, Matrix as M_
from couleurs import vif; from planches_troupes import du_camp,franc; from releve360 import dit
from PIL import Image; from scipy import ndimage as nd
def maille_(nom,V,T):
    me=bpy.data.meshes.new(nom); me.vertices.add(len(V)); me.vertices.foreach_set('co',np.asarray(V,'f4').ravel()); me.loops.add(T.size); me.loops.foreach_set('vertex_index',np.asarray(T,np.int32).ravel()); me.polygons.add(len(T)); me.polygons.foreach_set('loop_start',np.arange(0,T.size,3,dtype=np.int32)); me.polygons.foreach_set('use_smooth',np.ones(len(T),bool)); me.update(calc_edges=True); o=bpy.data.objects.new(nom,me); bpy.context.scene.collection.objects.link(o); return o
def seul(*O):
    bpy.ops.object.select_all(action='DESELECT'); [(o.hide_set(False),o.select_set(True)) for o in O]; bpy.context.view_layer.objects.active=O[-1]
def decoupe(V,T,ecart=.62,tours=5,maxi=170):
    """partage la forme en morceaux presque plats, d'un seul tenant (approximation de Cohen-Steiner, Alliez et Desbrun) : autant qu'il en faut pour qu'aucune facette ne se détourne trop de son morceau. Rend le morceau de chaque facette"""
    import heapq
    a,b,c=(V[T[:,i]] for i in range(3)); N=np.cross(b-a,c-a); ar=np.linalg.norm(N,axis=1); N/=np.maximum(ar,1e-15)[:,None]; ar=ar/2+1e-9; C=(a+b+c)/3; d={}; n=len(T); vo=[[] for _ in range(n)]
    for f,t in enumerate(T.tolist()):
        for i in range(3): k=(t[i],t[(i+1)%3]); d.setdefault((min(k),max(k)),[]).append(f)
    for l in d.values():
        if len(l)==2: vo[l[0]].append(l[1]); vo[l[1]].append(l[0])
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    I=[i for i in range(n) for _ in vo[i]]; J=[j for l in vo for j in l]; il=connected_components(coo_matrix((np.ones(len(I)),(I,J)),shape=(n,n)),directed=False)[1]; graines=[int(np.nonzero(il==k)[0][0]) for k in range(il.max()+1)]; P=N[graines].copy(); O=C[graines].copy(); rayon=.16
    for tour in range(60):
        lab=np.full(n,-1); tas=[(0.,g,k) for k,g in enumerate(graines)]; heapq.heapify(tas); Pl,Nl=P,N; vu=0
        while tas:
            e,f,k=heapq.heappop(tas)
            if lab[f]>=0: continue
            lab[f]=k; vu+=1
            for g in vo[f]:
                if lab[g]<0: q=1-float(Nl[g]@Pl[k]); heapq.heappush(tas,(q+.25*min(1.,float(((C[g]-O[k])**2).sum())/rayon**2)*.4,g,k))
        K=len(graines); P=np.stack([np.bincount(lab,ar*N[:,i],K) for i in range(3)],1); P/=np.maximum(np.linalg.norm(P,axis=1,keepdims=True),1e-9); O=np.stack([np.bincount(lab,ar*C[:,i],K) for i in range(3)],1)/np.bincount(lab,ar,K)[:,None]; dv=1-(N*P[lab]).sum(1); o=np.argsort(dv+1e-3*((C-O[lab])**2).sum(1)*400); u,p=np.unique(lab[o],return_index=True); graines=[int(x) for x in o[p]]
        if tour>=tours-1:
            pire=dv*np.sqrt(ar/ar.mean()); x=np.nonzero(dv>ecart)[0]
            if not len(x) or K>=maxi or tour==59: break
            x=x[np.argsort(-pire[x])]; pris=[]
            for f in x:
                if lab[f] in [lab[g] for g in pris]: continue
                pris.append(int(f))
                if len(pris)>=max(1,K//8): break
            graines+=pris; P=np.concatenate([P,N[pris]]); O=np.concatenate([O,C[pris]])
    # les miettes rejoignent la voisine qui regarde le plus du même côté
    for _ in range(6):
        nb=np.bincount(lab,minlength=len(P)); fait=False
        for k in np.argsort(nb):
            if nb[k]==0 or nb[k]>5: continue
            m=np.nonzero(lab==k)[0]; v={lab[g] for f in m for g in vo[f]}-{k}
            if v: j=max(v,key=lambda q:float(P[q]@P[k])); 
            if v and float(P[j]@P[k])>.05: lab[m]=j; nb[j]+=nb[k]; nb[k]=0; fait=True
        if not fait: break
    return np.unique(lab,return_inverse=True)[1]
def patron(V,T,finesse,TEX,marge=1.5,maxi=170):
    """déplie la forme ; finesse (par facette) : combien de points d'image elle mérite. Rend (nT,3,2), origine en bas à gauche, et l'objet"""
    lab=decoupe(V,T,maxi=maxi); o=maille_('leger',V,T); me=o.data; me.uv_layers.new(name='plan'); d={}
    for f,t in enumerate(T.tolist()):
        for i in range(3): k=(t[i],t[(i+1)%3]); d.setdefault((min(k),max(k)),[]).append(f)
    e=np.empty(len(me.edges)*2,np.int32); me.edges.foreach_get('vertices',e); couture=[bool(len(l)!=2 or lab[l[0]]!=lab[l[1]]) for l in(d[(min(x),max(x))] for x in e.reshape(-1,2).tolist())]; me.edges.foreach_set('use_seam',couture)
    seul(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='ANGLE_BASED',margin=0,correct_aspect=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    # un morceau par clé ; un morceau mal déplié (retourné, écrasé) se pose à plat, tout simplement
    lire=lambda:(lambda u:(me.uv_layers['plan'].uv.foreach_get('vector',u),u.reshape(-1,3,2))[1])(np.empty(len(me.loops)*2,'f4')).astype(float); uv=lire(); il=ilots_uv(T,uv); a,b,c=(V[T[:,i]] for i in range(3)); n=np.cross(b-a,c-a); a3=np.linalg.norm(n,axis=1)/2; aire=lambda u:((u[:,1,0]-u[:,0,0])*(u[:,2,1]-u[:,0,1])-(u[:,1,1]-u[:,0,1])*(u[:,2,0]-u[:,0,0]))/2; a2=aire(uv); tot=np.bincount(il,a3); repris=0
    for k in range(il.max()+1):
        m=il==k; s=np.median((np.maximum(a2[m],0)+1e-15)/(a3[m]+1e-15)); r=a2[m]/(a3[m]+1e-15)/max(s,1e-12)
        if (a3[m][(r<.12)|(r>8)].sum()>.06*tot[k]):
            z=n[m].sum(0); z/=max(np.linalg.norm(z),1e-12); x=np.cross((.3,.9,.2) if abs(z[1])<.8 else (1,0,.1),z); x/=np.linalg.norm(x); y=np.cross(z,x); q=V[T[m]]; uv[m]=np.stack([q@x,q@y],-1); repris+=1
    il,bouge=couches(T,uv,il); tot=np.bincount(il,a3)
    a2=np.abs(aire(uv)); k2=np.bincount(il,finesse*a3)/np.maximum(tot,1e-15)*np.sqrt(tot/np.maximum(np.bincount(il,a2),1e-15)); c=np.stack([np.bincount(il,uv.mean(1)[:,j])/np.bincount(il) for j in(0,1)],1); uv=(uv-c[il][:,None])*k2[il][:,None,None]*.2; g=int(np.ceil(np.sqrt(il.max()+1))); uv+=np.stack([il%g,il//g],1)[:,None]*1.
    me.uv_layers['plan'].uv.foreach_set('vector',uv.astype('f4').ravel()); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True,scale=True,margin_method='ADD',margin=marge/TEX,shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT'); uv=lire(); dit('patron',il.max()+1,'morceaux dont',repris,'posés à plat,',bouge,'facettes sorties d\'un pli, rempli à',round(float(np.abs(aire(uv)).sum()),2)); return uv,o
def couches(T,uv,il,serre=40):
    """un morceau qui se replie en se dépliant pose deux couches au même endroit de l'image, et la seconde se peint sur la première : la robe noire d'un cheval sur les plaques rouges qui la couvrent. On étale le morceau sur un quadrillage, de proche en proche ; ce qui retombe sur du déjà pris part former un autre morceau. Rend les morceaux, et combien de facettes ont déménagé"""
    import heapq
    d={}; vo=[[] for _ in T]; il=il.copy(); K=il.max()+1; bouge=0; A=np.abs((uv[:,1,0]-uv[:,0,0])*(uv[:,2,1]-uv[:,0,1])-(uv[:,1,1]-uv[:,0,1])*(uv[:,2,0]-uv[:,0,0]))/2
    for f,t in enumerate(T.tolist()):
        for i in range(3): k=(t[i],t[(i+1)%3]); d.setdefault((min(k),max(k)),[]).append(f)
    for l in d.values():
        for f in l: vo[f]+=[g for g in l if g!=f and il[g]==il[f]]
    for k in range(K):
        reste=np.nonzero(il==k)[0]
        if len(reste)<2: continue
        u=uv[reste]; lo=u.min((0,1)); e=float((u.max((0,1))-lo).max()); m=A[reste][A[reste]>0]
        if e<=0 or not len(m): continue
        n=int(np.clip(np.sqrt(serre*e*e/np.median(m)),32,1600)); cases={}
        for f in reste:      # (les cases dont le centre est franchement dans la facette ; d'une miette sans case, celle de son milieu)
            a=(uv[f]-lo)/e*(n-1); D=(a[1,0]-a[0,0])*(a[2,1]-a[0,1])-(a[2,0]-a[0,0])*(a[1,1]-a[0,1]); c=None
            if abs(D)>1e-9:
                b0=np.floor(a.min(0)).astype(int); b1=np.ceil(a.max(0)).astype(int)+1; x,y=np.meshgrid(np.arange(b0[0],b1[0]),np.arange(b0[1],b1[1])); px,py=x+.5-a[0,0],y+.5-a[0,1]; q=(px*(a[2,1]-a[0,1])-(a[2,0]-a[0,0])*py)/D; r=((a[1,0]-a[0,0])*py-px*(a[1,1]-a[0,1]))/D; w=(q>.05)&(r>.05)&(q+r<.95); c=y[w]*(n+2)+x[w]
            cases[int(f)]=c if c is not None and len(c) else np.zeros(0,int)
        premier=True; reste=set(reste.tolist())
        while reste:
            pris=np.zeros((n+2)*(n+2),bool); g0=max(reste,key=lambda f:A[f]); tas=[(-A[g0],g0)]; vus={g0}; moi=[]
            while tas:
                _,f=heapq.heappop(tas); c=cases[f]
                if len(c) and pris[c].mean()>.08: continue
                pris[c]=True; moi.append(f); reste.discard(f)
                for g in vo[f]:
                    if g in reste and g not in vus: vus.add(g); heapq.heappush(tas,(-A[g],g))
            if not premier: il[moi]=K; K+=1; bouge+=len(moi)
            premier=False
    return il,bouge
def ilots_uv(T,uv):
    """les morceaux du patron : des facettes voisines dont le bord commun est au même endroit de l'image"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    d={}; I=[];J=[]; q=np.round(uv*1e4).astype(int)
    for f,(t,u) in enumerate(zip(T.tolist(),q.tolist())):
        for a in range(3):
            b=(a+1)%3; x,y=(t[a],*u[a]),(t[b],*u[b]); k=(x,y) if x<y else (y,x)
            if k in d: I.append(f); J.append(d[k])
            else: d[k]=f
    return connected_components(coo_matrix((np.ones(len(I)),(I,J)),shape=(len(T),len(T))),directed=False)[1]
def lit_(im): a=np.empty(im.size[0]*im.size[1]*4,np.float32); im.pixels.foreach_get(a); return a.reshape(im.size[1],im.size[0],4)
def developpe(px,tmp,sc):
    """la lumière brute, développée comme une photo (origine en bas, comme ce qu'on lui donne : le fichier, lui, commence par le haut)"""
    im=bpy.data.images.new('d',px.shape[1],px.shape[0],alpha=True,float_buffer=True); im.colorspace_settings.name='Linear Rec.709'; im.pixels.foreach_set(np.concatenate([px[...,:3],np.ones(px.shape[:2]+(1,))],2).astype(np.float32).ravel()); im.save_render(tmp,scene=sc); a=np.asarray(Image.open(tmp).convert('RGB'),float)[::-1]/255; os.remove(tmp); bpy.data.images.remove(im); return a
def cible(M,im):
    for m in M: t=m.node_tree; n=t.nodes.get('cible') or t.nodes.new('ShaderNodeTexImage'); n.name='cible'; n.image=im; [setattr(x,'select',False) for x in t.nodes]; n.select=True; t.nodes.active=n
def ajoure(t,av):
    """une peau, une étoffe en loques : ce qui dit où elle est trouée. Rend (prise, vrai si la prise dit au contraire où elle est pleine) ou None ; un verre, une lueur ne sont pas des trous"""
    n=av.node
    if n.type=='MIX_SHADER' and n.inputs[0].links:
        b=[i.links[0].from_node.type if i.links else '' for i in n.inputs[1:3]]
        q=[i.links[0].from_node for i in n.inputs[1:3] if i.links]; lueur=any(x.type=='BSDF_PRINCIPLED' and x.inputs['Emission Strength'].links for x in q)      # (un spectre se défait en fumée : pas un trou)
        if 'BSDF_TRANSPARENT' in b and 'EMISSION' not in b and not lueur: return n.inputs[0].links[0].from_socket,b[0]=='BSDF_TRANSPARENT'
    p=n if n.type=='BSDF_PRINCIPLED' else None
    if p and p.inputs['Alpha'].links: return p.inputs['Alpha'].links[0].from_socket,True
def temoin(M,equipe):
    """chaque matière dira seulement si elle est d'étoffe de camp (rouge), de métal (vert), trouée (bleu). Rend de quoi remettre les choses en place"""
    R=[]
    for m in M:
        t=m.node_tree; s=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output); av=s.inputs[0].links[0].from_socket; e=t.nodes.new('ShaderNodeEmission'); p=next((n for n in t.nodes if n.type=='BSDF_PRINCIPLED'),None); c=t.nodes.new('ShaderNodeCombineColor'); c.inputs[0].default_value=float(m in equipe)
        if p:
            q=p.inputs['Metallic']
            if q.links: t.links.new(q.links[0].from_socket,c.inputs[1])
            else: c.inputs[1].default_value=q.default_value
        tr=ajoure(t,av)
        if tr:
            u=t.nodes.new('ShaderNodeMath'); u.operation='SUBTRACT' if tr[1] else 'MULTIPLY'; u.inputs[0].default_value=1; u.inputs[1].default_value=1; t.links.new(tr[0],u.inputs[1 if tr[1] else 0]); t.links.new(u.outputs[0],c.inputs[2])
        t.links.new(c.outputs[0],e.inputs[0]); t.links.new(e.outputs[0],s.inputs[0]); R.append((t,av,s,e)); R[-1][0].nodes[c.name]['temoin']=1
    return R
def perce(q,pas):
    """une voilure en loques (dechire_) n'est trouée que dans sa matière : les points qu'on sème sur elle, sans ceux qui tombent dans un trou. Rend (points, parts), ou None si rien n'y est troué"""
    m=q.mats[0] if len(q.mats)==1 else None; s=next((n for n in m.node_tree.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output),None) if m and m.use_nodes else None
    if not s or not s.inputs[0].links or not ajoure(m.node_tree,s.inputs[0].links[0].from_socket): return None
    from coque360 import semis
    i,w=semis(q.Y[0],q.T,pas); n=len(i); h=q.haut.data; P=(q.Y[0][i]*w[...,None]).sum(1).repeat(3,0)+np.tile([[0,0,0],[2e-4,0,0],[0,2e-4,0]],(n,1)); me=bpy.data.meshes.new('perce'); me.from_pydata(P.tolist(),[],np.arange(3*n).reshape(-1,3).tolist()); me.materials.append(m)      # (une facette minuscule par point, qui dira ce que la matière y laisse voir)
    for a in h.attributes:
        k={'FLOAT_VECTOR':('vector',3),'FLOAT':('value',1)}.get(a.data_type)
        if a.domain!='POINT' or not k or a.name=='position': continue
        x=np.empty(len(h.vertices)*k[1],'f4'); a.data.foreach_get(k[0],x); x=(x.reshape(-1,k[1])[i]*w[...,None]).sum(1).repeat(3,0); (me.attributes.get(a.name) or me.attributes.new(a.name,a.data_type,'POINT')).data.foreach_set(k[0],x.astype('f4').ravel())
    c=me.color_attributes.new('trou','FLOAT_COLOR','CORNER'); me.color_attributes.active_color=c; o=bpy.data.objects.new('perce',me); sc=bpy.context.scene; sc.collection.objects.link(o); sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=1; sc.render.threads_mode='FIXED'; sc.render.threads=int(os.environ.get('FILS','2')); [x.select_set(False) for x in bpy.context.view_layer.objects]; o.select_set(True); bpy.context.view_layer.objects.active=o
    R=temoin([m],set()); bpy.ops.object.bake(type='EMIT',target='VERTEX_COLORS',use_selected_to_active=False); x=np.empty(12*n,'f4'); o.data.color_attributes['trou'].data.foreach_get('color',x); trou=x.reshape(n,3,4)[:,:,2].mean(1)>.5
    for t,av,s,e in R: t.links.new(av,s.inputs[0]); t.nodes.remove(e)
    bpy.data.objects.remove(o); bpy.data.meshes.remove(me); dit('voilure percée :',q.nom,round(float(trou.mean()),2)); return i[~trou],w[~trou]
def genere(m):
    """cette matière prend-elle la boîte de sa pièce pour repère ? (alors la pièce ne peut pas se joindre à une autre)"""
    def vus(t): return any(n.type=='TEX_COORD' and n.outputs['Generated'].links or n.type.startswith('TEX_') and n.type not in('TEX_COORD','TEX_IMAGE','TEX_WHITE_NOISE') and 'Vector' in n.inputs and not n.inputs['Vector'].links or n.type=='GROUP' and n.node_tree and vus(n.node_tree) for n in t.nodes)
    return bool(m and m.node_tree and vus(m.node_tree))
def au_repere(M_):
    """les matières d'un engin, d'une grande créature, se repèrent sur l'objet et sur sa boîte ; or toutes ses pièces sont ici ramenées au repère du monde et jointes : le grain, la rouille, les veines s'y brouillaient. Chacune lit désormais la place que releve360.py a gardée pour chaque point. Et les morceaux qu'au_jour retourne changent leurs arêtes en creux, leurs creux en arêtes : l'usure couvrait de gris clair des jantes de fer noir ; on lit pour eux le contraire"""
    for m in M_:
        t=m.node_tree if m and m.use_nodes else None
        if not t: continue
        def at(n): a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name=n; return a.outputs['Vector']
        for n in list(t.nodes):
            if n.type=='NEW_GEOMETRY' and n.outputs['Pointiness'].links:
                l_=[l.to_socket for l in n.outputs['Pointiness'].links]; a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='envers'; u,w=(t.nodes.new('ShaderNodeMath') for _ in range(2)); u.operation=w.operation='MULTIPLY_ADD'; t.links.new(n.outputs['Pointiness'],u.inputs[0]); u.inputs[1].default_value=-2.; u.inputs[2].default_value=1.; t.links.new(u.outputs[0],w.inputs[0]); t.links.new(a.outputs['Fac'],w.inputs[1]); t.links.new(n.outputs['Pointiness'],w.inputs[2]); [t.links.new(w.outputs[0],x) for x in l_]
            elif n.type=='TEX_COORD' and not n.object:
                for s_,q in(('Object','rep'),('Generated','gen')):
                    if n.outputs[s_].links: o=at(q); [t.links.new(o,x) for x in [l.to_socket for l in n.outputs[s_].links]]
            elif n.type.startswith('TEX_') and n.type not in('TEX_IMAGE','TEX_WHITE_NOISE','TEX_ENVIRONMENT','TEX_SKY') and 'Vector' in n.inputs and not n.inputs['Vector'].links: t.links.new(at('gen'),n.inputs['Vector'])
def reunit(L):
    """les pièces fines d'une même peau, jointes : pour chaque point de l'image, Blender n'a plus qu'une forme à sonder au lieu de cent"""
    a=[o for o in L if not any(genere(s.material) for s in o.material_slots)]; b=[o for o in L if o not in a]
    if len(a)>1: [bpy.context.scene.collection.objects.link(o) for o in a if o.name not in bpy.context.scene.objects]; seul(*a); bpy.ops.object.join(); a=[bpy.context.view_layer.objects.active]
    if b: dit('  à part :',len(b),'pièces')
    return a+b
def sobre(sc,cote):
    """les étoffes de l'atelier sont en 4096 : pour une image qui tient tout le personnage, c'est dix fois trop, et des giga-octets"""
    sc.render.use_simplify=True; sc.render.simplify_subdivision_render=6; sc.cycles.texture_limit_render=str(cote); sc.render.use_persistent_data=False
def memoire(): import resource; return f'{resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1048576:.1f} Go au plus'
def mailles_de(o):
    me=o.data; v=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',v); me.calc_loop_triangles(); t=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',t); p=np.empty(len(me.loop_triangles),np.int32); me.loop_triangles.foreach_get('polygon_index',p); return v.reshape(-1,3).astype(float),t.reshape(-1,3),p
def brins_de(o,n):
    a=o.data.attributes.get('brin'); z=np.zeros(n,'f4')
    if a: a.data.foreach_get('value',z)
    return z>.5
def retourne(me,F):
    """les facettes F d'un maillage, retournées sur place : le même premier coin, les autres à rebours, et tout ce que portent les coins avec eux (sans passer par bmesh, qui recopie le maillage entier)"""
    n=len(me.polygons); de=np.empty(n,np.int32); me.polygons.foreach_get('loop_start',de); nb=np.diff(np.r_[de,len(me.loops)]); F=np.asarray(F); P=np.arange(len(me.loops)); E=P.copy()
    for k in np.unique(nb[F]): d=de[F[nb[F]==k]][:,None]; j=np.arange(k)[None]; P[d+j]=d+(k-j)%k; E[d+j]=d+k-1-j
    for x,Q in(('vertex_index',P),('edge_index',E)): v=np.empty(len(P),np.int32); me.loops.foreach_get(x,v); me.loops.foreach_set(x,v[Q])
    for a in list(me.attributes):
        if a.domain!='CORNER' or a.name.startswith('.'): continue
        g={'FLOAT':('value',1,'f4'),'INT':('value',1,np.int32),'BOOLEAN':('value',1,bool),'FLOAT2':('vector',2,'f4'),'FLOAT_VECTOR':('vector',3,'f4'),'FLOAT_COLOR':('color',4,'f4'),'BYTE_COLOR':('color',4,'f4')}.get(a.data_type)
        if g: v=np.empty(len(P)*g[1],g[2]); a.data.foreach_get(g[0],v); a.data.foreach_set(g[0],v.reshape(len(P),-1)[P].ravel())
    me.update()
def au_jour(L,rayons=5,facettes=6,trace=False,murs=None):
    """une facette qui regarde vers le dedans sort noire à la cuisson (le rendu ordinaire, lui, s'en moque). Chaque morceau d'un seul tenant est mis du bon côté : fermé, son volume le dit ; ouvert, c'est le côté qui voit le plus de ciel. trace : chaque point retient (« envers ») qu'on l'a retourné. murs (V,T) : ce que les autres pièces cachent ; sans le corps du cheval, les deux faces d'une lamelle qui pend sur son flanc voient autant de ciel, et le côté se tirait au sort"""
    from mathutils.bvhtree import BVHTree; from mathutils import Vector; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    # (les brins de poil, refaits en tubes par releve360.tresse_, naissent du bon côté : les tirer au sort en retournait un sur quatre, autant de mèches noires — et leurs millions de facettes remplissaient la mémoire)
    Q=[mailles_de(o) for o in L]; Z=[brins_de(o,len(v)) for o,(v,_,_) in zip(L,Q)]; Q=[(v,t[~z[t[:,0]]],p[~z[t[:,0]]]) for z,(v,t,p) in zip(Z,Q)]; L,Q=zip(*([(o,x) for o,x in zip(L,Q) if len(x[1])] or [(None,None)]))
    if L[0] is None: return 0,0
    d=np.cumsum([0]+[len(v) for v,_,_ in Q]); V=np.concatenate([v for v,_,_ in Q]); T=np.concatenate([t+d[i] for i,(_,t,_) in enumerate(Q)]); b=BVHTree.FromPolygons(V.tolist()+(murs[0].tolist() if murs else []),T.tolist()+((murs[1]+len(V)).tolist() if murs else [])); n=len(V); c=connected_components(coo_matrix((np.ones(2*len(T)),(np.r_[T[:,0],T[:,1]],np.r_[T[:,1],T[:,2]])),shape=(n,n)),directed=False)[1]; c=np.unique(c[T[:,0]],return_inverse=True)[1]; K=c.max()+1
    A,B,C=(V[T[:,i]] for i in range(3)); N=np.cross(B-A,C-A); ar=np.linalg.norm(N,axis=1); N/=np.maximum(ar,1e-15)[:,None]; ce=(A+B+C)/3; o=np.stack([np.bincount(c,ce[:,i]) for i in range(3)],1)/np.bincount(c)[:,None]; vol=np.bincount(c,((ce-o[c])*N).sum(1)*ar)
    e=np.sort(np.r_[T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]],1); k=e[:,0].astype(np.int64)*n+e[:,1]; _,j,nb=np.unique(k,return_inverse=True,return_counts=True); ouvert=np.bincount(np.tile(c,3),nb[j]==1,K)>0; envers=~ouvert&(vol<0); rng=np.random.default_rng(0); ordre=np.argsort(c,kind='stable'); deb=np.searchsorted(c[ordre],np.arange(K+1)); D=rng.normal(size=(64,3)); D[:,2]=np.abs(D[:,2])*.8+D[:,2]*.2; D/=np.linalg.norm(D,axis=1,keepdims=True); h=0
    if trace and ouvert.sum()>20000: rayons,facettes=2,3      # (cent soixante-dix mille brins : au plus court)
    for k in np.nonzero(ouvert)[0]:
        l=ordre[deb[k]:deb[k+1]]; l=l if len(l)<=facettes else rng.choice(l,facettes,False,ar[l]/max(ar[l].sum(),1e-15)) if (ar[l]>0).sum()>=facettes else l[:facettes]; vu=[0,0]
        for f in l:
            for s in(0,1):
                m=N[f]*(1-2*s); p=Vector(ce[f]+m*.0012)
                for r in range(rayons): h+=1; x=D[h%64]; x=x if x@m>0 else x-2*(x@m)*m; vu[s]+=b.ray_cast(p,Vector(x),4.)[2] is None
        envers[k]=vu[1]>vu[0]
    z=0
    for o,(v,t,p) in zip(L,Q):
        re=envers[c[z:z+len(t)]]; m=np.unique(p[re]); z+=len(t); me=o.data
        if me.attributes.get('custom_normal'): me.attributes.remove(me.attributes['custom_normal'])
        if len(m): retourne(me,m)
        if trace: x=np.zeros(len(v),'f4'); x[np.unique(t[re])]=1; me.attributes.new('envers','FLOAT','POINT').data.foreach_set('value',x)
    return int(envers.sum()),int(K)
def places(uv,V,T,N):
    """le point du modèle que montre chaque point d'une image de N de côté (origine en bas) : facette, ou -1, et position"""
    F=np.full((N,N),-1,np.int32); X=np.zeros((N,N,V.shape[1]),'f4')      # (V peut porter autre chose que des positions)
    for f in range(len(T)):
        p=uv[f]*N-.5; a,b=np.ceil(p.min(0)-.5).astype(int),np.floor(p.max(0)+.5).astype(int); a=np.maximum(a,0); b=np.minimum(b,N-1)
        if (b<a).any(): continue
        x,y=np.meshgrid(np.arange(a[0],b[0]+1),np.arange(a[1],b[1]+1)); d=(p[1,0]-p[0,0])*(p[2,1]-p[0,1])-(p[1,1]-p[0,1])*(p[2,0]-p[0,0])
        if abs(d)<1e-9: continue
        v=((x-p[0,0])*(p[2,1]-p[0,1])-(y-p[0,1])*(p[2,0]-p[0,0]))/d; w=((p[1,0]-p[0,0])*(y-p[0,1])-(p[1,1]-p[0,1])*(x-p[0,0]))/d; m=(v>-.02)&(w>-.02)&(v+w<1.02); F[y[m],x[m]]=f; X[y[m],x[m]]=((1-v-w)[...,None]*V[T[f,0]]+v[...,None]*V[T[f,1]]+w[...,None]*V[T[f,2]])[m]
    return F,X
def ciel(M,rayons=26,poses=11):
    """combien de ciel voit chaque sommet, dans la pose de base et au fil des gestes : (les images, E (images, sommets), les sommets qui comptent)"""
    from mathutils.bvhtree import BVHTree; from mathutils import Vector
    n=len(M.V); g=M.R.gestes; ts=[0]+sorted({d+int(k) for d,m,_,_ in g.values() for k in np.linspace(0,m-1,max(2,poses//len(g)+1))}); k=np.concatenate([np.arange(M.deb[i],M.deb[i+1]) for i,q in enumerate(M.peaux) if not q.outil]); f=np.isin(M.piece,[i for i,q in enumerate(M.peaux) if not q.outil]); D=np.random.default_rng(5).normal(size=(rayons,3)); D/=np.linalg.norm(D,axis=1,keepdims=True); E=np.zeros((len(ts),n))
    for a,t in enumerate(ts):
        Y=M.Y[t]; N=np.zeros((n,3)); c=np.cross(Y[M.T[:,1]]-Y[M.T[:,0]],Y[M.T[:,2]]-Y[M.T[:,0]]); [np.add.at(N,M.T[:,i],c) for i in range(3)]; N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12); b=BVHTree.FromPolygons(Y.tolist(),M.T[f].tolist())
        for v in k:
            x=D+N[v]*1.02; x/=np.linalg.norm(x,axis=1,keepdims=True); w=np.where(x[:,2]>-.1,1.,.3); p=Vector(Y[v]+N[v]*.022); E[a,v]=sum(w[i] for i in range(rayons) if b.ray_cast(p,Vector(x[i]),2.)[2] is None)/rayons
    return ts,E,k
def choisit_jours(M,maxi=3,utile=.007):
    """un engin, une grande créature : les deux ou trois images des gestes où se découvre le plus de ce que la pose de base cache (le dessous du bras d'une catapulte, le ventre d'une bête) ; on l'y photographiera une seconde fois. Une troupe n'en a pas besoin. À faire avant d'alléger : M.jours, et ce que chaque sommet voit de ciel, M.ciel"""
    M.jours=[]; M.ciel=None
    if getattr(M.R,'sorte','troupe') not in('engin','creature'): return
    ts,E,k=M.ciel=ciel(M,poses=22); a=np.zeros(len(M.V)); q=np.linalg.norm(np.cross(M.V[M.T[:,1]]-M.V[M.T[:,0]],M.V[M.T[:,2]]-M.V[M.T[:,0]]),axis=1); [np.add.at(a,M.T[:,i],q) for i in range(3)]; m=np.isin(np.arange(len(a)),k); a=a*m/max((a*m).sum(),1e-12); b=np.minimum(E[0],.5)
    while len(M.jours)<maxi:      # (au-delà d'une demi-voûte, on n'y gagne plus rien)
        g=(np.maximum(np.minimum(E,.5)-b,0)*a).sum(1); i=int(g.argmax())
        if g[i]<utile: break
        M.jours.append(ts[i]); b=np.maximum(b,np.minimum(E[i],.5)); dit('à photographier aussi : image',ts[i],next((f'{n} {ts[i]-d}' for n,(d,m,_,_) in M.R.gestes.items() if d<=ts[i]<d+m),''),'y gagne',round(float(g[i]),3))
def jour(M,rayons=26,poses=11):
    """ce que chaque sommet voit de ciel dans la pose de base, et ce qu'il en voit quand il se montre le mieux au fil des gestes. Rend de quoi multiplier la lumière cuite : l'aisselle, le dessous d'une pèlerine, l'entrejambe se découvrent en bougeant et n'ont pas à rester noirs ; et la part de chaque photographie (la base, puis M.jours), pour chaque sommet"""
    n=len(M.V); ts,E,k=getattr(M,'ciel',None) or ciel(M,rayons,poses); H=E[[0]+[ts.index(t) for t in getattr(M,'jours',())]]; W=np.exp(12*np.minimum(H,.6)); [W[a+1:a+2,M.deb[i]:M.deb[i+1]].fill(0) for a in range(len(H)-1) for i in range(len(M.peaux)) if (np.minimum(H[a+1],.5)-np.minimum(H[0],.5)>.06)[M.deb[i]:M.deb[i+1]].mean()<.04]; W/=W.sum(0);      # (une peau qui n'y gagne rien n'est pas reprise)
    e0=(W*H).sum(0) if len(H)>1 else E[0]
    j=((np.sort(E,0)[-2]+.06)/(np.maximum(e0,0)+.06))**.8; j=np.where(e0>.30,1+(j-1)*np.clip((.45-e0)/.15,0,1),j);      # (le jour de la pose où on le voit, pas la moyenne : le dessous d'une manche ne se montre qu'à l'attaque)
    m=np.setdiff1d(np.arange(n),k); j[m]=1; W[:,m]=0; W[0,m]=1; A=np.concatenate([M.T[:,[0,1]],M.T[:,[1,2]],M.T[:,[2,0]]]); nb=np.maximum(np.bincount(A.ravel(),minlength=n),1); j=.5*j+.5*np.bincount(A.ravel(),j[A[:,::-1].ravel()],n)/nb; return np.clip(j,1,3.2),W      # (départ des rayons à 22 mm de la peau : deux plaques d'armure qui se chevauchent ne se cachent pas le ciel ; et ce qui voit déjà le jour garde sa lumière)
def recul(q,v,t,lo,hi):
    """d'où partir, au-dessus de chaque sommet léger, pour photographier la forme fine : la peau d'origine passe parfois quatre centimètres au-dessus d'une grande facette (une crinière, un pli), et l'on partirait de dessous"""
    from scipy.spatial import cKDTree
    n=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); a=np.linalg.norm(n,axis=1); n/=np.maximum(a[:,None],1e-12); r=np.full(len(v),lo)
    if getattr(q,'V',None) is None or not len(q.V): return r
    g=np.random.default_rng(2); m=np.minimum(np.ceil(a/2/1.5e-5).astype(int)+2,400); k=np.repeat(np.arange(len(t)),m); p=(v[t[k]]*g.dirichlet((1,1,1),len(k))[...,None]).sum(1); X=q.V[::max(1,len(q.V)//150000)]; d,j=cKDTree(p).query(X,workers=2); k=k[j]; h=((X-p[j])*n[k]).sum(1); ok=(h>0)&(h>.6*d)&(h<hi); f=np.zeros(len(t)); np.maximum.at(f,k[ok],h[ok])
    for i in range(3): np.maximum.at(r,t[:,i],f+.012)
    return np.clip(r,lo,hi)
def cuit(M,TEX=512,GR=None,garde=None):
    """rend les places dans l'image (nT,3,2, origine en haut à gauche) et l'image RVBA"""
    GR=GR or int(os.environ.get('GR','4')); R=M.R; grand=getattr(R,'sorte','troupe') in('engin','creature'); ECH=int(os.environ.get('ECH','1' if grand else '2')); FILS=int(os.environ.get('FILS','2')); sc=bpy.context.scene; parts=M.peaux; rep=__import__('anime360').reperes(R); vis=np.concatenate([np.full(len(v),.5) if q.outil else q.vis[np.argmin(((q.V[None]-v[:,None])**2).sum(2),1)] if len(q.V)<20 else plus_pres(q,v) for q,v,_ in M.parts])
    fi=np.clip(vis/.16,.12,1)**.5
    for c,r,k in rep: fi=fi*(1+(min(k,4.5)**.62-1)*np.clip(1.5-np.linalg.norm(M.V-c,axis=1)/r,0,1))
    fi=fi*np.concatenate([np.full(len(v),1.15 if q.outil else 1.) for q,v,_ in M.parts]); uv,o=patron(M.V,M.T,fi[M.T].mean(1),TEX,maxi=900 if grand else 170); bpy.data.objects.remove(o)
    # le décor : le sol (un peu bas : la semelle, qu'on voit à chaque pas, reçoit la lumière qui en remonte), le ciel, et chaque arme à sa place, loin des autres
    for x in [x for x in sc.objects if x.type in('LIGHT','CAMERA')]: bpy.data.objects.remove(x)
    eclaire(ECH,FILS,True); reflets(sc); so=bpy.data.objects['soleil']; so.rotation_euler=(0,0,0); so.data.angle=2.2; so.data.energy=3.0; sc.world.node_tree.nodes['Background'].inputs[1].default_value=.95; sc.cycles.max_bounces=4; sc.render.threads_mode='FIXED'; sc.render.threads=FILS; sc.cycles.use_adaptive_sampling=False; sobre(sc,1024)
    if grand: sc.world.cycles.sampling_method='MANUAL'; sc.world.cycles.sample_map_resolution=256      # (Cycles remesure le ciel à chaque lot : en grand, il y passait plus de temps qu'à photographier)
    bs=R.sol-.28; objet('presol',[(-60,-60,bs),(60,-60,bs),(60,60,bs),(-60,60,bs)],[(0,1,2,3)],m_uni('pre',(.105,.105,.055),.95),False)
    mats={m for q in parts for i in q.pieces for m in R.pieces[i].mats if m}
    for q in R.pieces: q.haut.hide_render=True
    if grand: au_repere(mats)
    for m in mats if grand else():      # (un bronze poli, photographié facette par facette, montre à chacune un autre coin du ciel : un cuilleron tout en taches. Dépoli, il a une couleur ; ses éclats lui reviennent des planches, couleurs360.py)
        for p in m.node_tree.nodes:
            if p.type=='BSDF_PRINCIPLED' and not p.inputs['Metallic'].links and p.inputs['Metallic'].default_value>.5 and not p.inputs['Roughness'].links: p.inputs['Roughness'].default_value=max(.62,p.inputs['Roughness'].default_value)
    dep=[]; na=0; jours=list(getattr(M,'jours',()))
    for q in parts:
        d=np.zeros(3)
        if q.outil: na+=1; d=np.array([4.*na,0,0]); d[2]=max(0,R.sol+.05-float(q.V[:,2].min()))
        dep.append(d)
        for i in q.pieces if jours and not q.outil else():      # (où est chaque point de la pièce fine aux images qu'on photographiera aussi : la réunion les garde)
            me=R.pieces[i].haut.data; c=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',c)
            for k_,y in enumerate(R.pieces[i].Y[1:]): me.attributes.new(f'jour{k_}','FLOAT_VECTOR','POINT').data.foreach_set('vector',y.astype('f4').ravel() if y.size==c.size else c)
        q.fins=reunit([R.pieces[i].haut for i in q.pieces if R.pieces[i].haut])
        autres=[] if grand or q.outil else [(v,t) for o,v,t in M.parts if o is not q and not o.outil]; d_=np.cumsum([0]+[len(v) for v,_ in autres]); r=au_jour(q.fins,trace=grand,murs=(np.concatenate([v for v,_ in autres]),np.concatenate([t+k for (_,t),k in zip(autres,d_)])) if autres else None); dit('  remis du bon côté :',r[0],'morceaux sur',r[1])
        for h in q.fins: h.location=tuple(d); h.hide_render=False
    N=TEX*GR; bas=[]; cages=[]; larg=[]; reculs=[]; moitie=2 if GR>=2 else 1
    for j,(q,v,t) in enumerate(M.parts):
        b=maille_('bas',v+dep[j],t); b.data.uv_layers.new(name='plan').uv.foreach_set('vector',uv[M.piece==j].astype('f4').ravel()); b.data.materials.append(m_uni('bas',(.5,.5,.5),.9)); lo,hi=(.008,.030) if q.outil else (.022,.075); e=recul(q,v,t,lo,hi)
        x=[r['crete'] for r in getattr(M,'reliefs',()) if not q.outil and r['i'] in q.pieces]+[R.pieces[i].Y[0] for i in q.pieces if i in getattr(M,'plats',())]      # (partir de sous une tuile qui dépasse de la dalle, c'est photographier la suivante dans son ombre ; de sous un ornement, ne pas le voir)
        if x: e=np.maximum(e,recul(__import__('types').SimpleNamespace(V=np.concatenate(x)),v,t,lo,.13))
        no=np.zeros((len(v),3)); c_=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); [np.add.at(no,t[:,i],c_) for i in range(3)]; no/=np.maximum(np.linalg.norm(no,axis=1,keepdims=True),1e-12); cg=maille_('cage',v+dep[j]+no*e[:,None],t); cg.hide_render=True; cages.append(cg); reculs.append(e); larg.append(float((e>lo*1.5).mean())); [setattr(b,'visible_'+x,False) for x in('diffuse','glossy','transmission','shadow','camera')]; bas.append(b); b.hide_render=True
    dit('photographiée de plus haut :',[round(x,2) for x in larg])
    vus=[m for b in bas for m in b.data.materials]; bk=sc.render.bake; bk.view_from='ABOVE_SURFACE'
    def lots(Y,parmi=None):
        """les peaux à photographier d'un même coup : un engin en a soixante, qu'on ne prend pas une à une ; celles qui sont à plus de neuf centimètres l'une de l'autre vont ensemble, un rayon parti de l'une ne rencontre pas l'autre. Une troupe : chacune à part"""
        L=[j for j in range(len(parts)) if parmi is None or j in parmi]
        if not jours: return [[j] for j in L]
        from scipy.spatial import cKDTree; from coque360 import semis; o=[j for j in L if parts[j].outil]; L=[j for j in L if not parts[j].outil]; X={}
        for j in L: y,t=Y[M.deb[j]:M.deb[j+1]],M.parts[j][2]; a,b=semis(y,t,.03); X[j]=(y[a]*b[...,None]).sum(1)
        A={j:cKDTree(X[j]) for j in L}; pres=lambda a,b:(X[a].min(0)-.09<X[b].max(0)).all() and (X[b].min(0)-.09<X[a].max(0)).all() and np.isfinite(A[a].query(X[b],distance_upper_bound=.09)[0]).any(); V={j:set() for j in L}
        for a in L:
            for b in L:
                if a<b and pres(a,b): V[a].add(b); V[b].add(a)
        G=[]
        for j in sorted(L,key=lambda j:-len(V[j])):
            g=next((g for g in G if not V[j]&set(g)),None)
            if g is None: G.append([j])
            else: g.append(j)
        return ([o] if o else [])+G
    def ensemble(L):
        """la forme légère et la cage d'un lot"""
        if len(L)==1: return bas[L[0]],cages[L[0]]
        co=lambda O:np.concatenate([(lambda c:(O[j].data.vertices.foreach_get('co',c),c.reshape(-1,3))[1])(np.empty(3*len(O[j].data.vertices),'f4')) for j in L]); d=np.cumsum([0]+[len(M.parts[j][1]) for j in L]); T=np.concatenate([M.parts[j][2]+a for j,a in zip(L,d)]); b=maille_('bas',co(bas),T); b.data.uv_layers.new(name='plan').uv.foreach_set('vector',np.concatenate([uv[M.piece==j] for j in L]).astype('f4').ravel()); b.data.materials.append(bas[L[0]].data.materials[0]); [setattr(b,'visible_'+x,False) for x in('diffuse','glossy','transmission','shadow','camera')]; c=maille_('cage',co(cages),T); c.hide_render=True; return b,c
    def passe(genre,ech,seule=False,div=1,groupes=None):
        sc.cycles.samples=ech; n=N//div; im=bpy.data.images.new('cuit',n,n,alpha=True,float_buffer=True); im.colorspace_settings.name='Linear Rec.709'; cible(vus,im)
        for r,L in enumerate(groupes or [[j] for j in range(len(parts))]):
            for p in parts:
                for h in p.fins: h.hide_render=seule and p is not parts[L[0]] or bool(jours) and genre=='EMIT' and not any(p is parts[j] for j in L)      # (repérer l'étoffe ne demande pas le décor)
            b,cg=ensemble(L); H=[h for j in L for h in parts[j].fins]; [x.hide_set(False) for x in H]; b.hide_render=False; b.hide_set(False); seul(*H,b); l=.045 if parts[L[0]].outil else max(.105,.07+max(float(reculs[j].max()) for j in L)) if grand else .105; bpy.ops.object.bake(type=genre,use_clear=r==0,margin=0,use_selected_to_active=True,use_cage=True,cage_object=cg.name,max_ray_distance=l); b.hide_render=True; b.hide_set(True); [x.hide_set(True) for x in H]
            if len(L)>1: [bpy.data.objects.remove(x) for x in(b,cg)]
        a=lit_(im); bpy.data.images.remove(im); return a.repeat(div,0).repeat(div,1)
    def installe(k_):
        """tout, forme fine et forme légère, à l'image jours[k_] ; les armes ne bougent pas"""
        for j,(q,v,t) in enumerate(M.parts):
            if q.outil: continue
            y=M.Y[jours[k_]][M.deb[j]:M.deb[j+1]]; no=np.zeros((len(y),3)); c_=np.cross(y[t[:,1]]-y[t[:,0]],y[t[:,2]]-y[t[:,0]]); [np.add.at(no,t[:,i],c_) for i in range(3)]; no/=np.maximum(np.linalg.norm(no,axis=1,keepdims=True),1e-12)
            for o,x in((bas[j],y),(cages[j],y+no*reculs[j][:,None])): o.data.vertices.foreach_set('co',x.astype('f4').ravel()); o.data.update()
            for h in q.fins: c=np.empty(len(h.data.vertices)*3,'f4'); h.data.attributes[f'jour{k_}'].data.foreach_get('vector',c); h.data.vertices.foreach_set('co',c); h.data.update()
    if garde and os.path.exists(garde): z=np.load(garde); P,S,K=(z[q].astype('f4') for q in 'PSK'); PJ=list(z['J'].astype('f4')) if 'J' in z else []; dit('cuisson reprise')
    else:
        G_=lots(M.V); P=passe('COMBINED',ECH,groupes=G_); S=passe('COMBINED',ECH,True,moitie) if not jours else np.zeros_like(P); dit(len(G_),'lots,','lumière cuite,',memoire())
        # ce qu'une autre peau enferme dans la pose de base (les braies sous la cotte) se découvre en marchant : il garde un peu de la lumière qu'il aurait seul
        re=temoin(mats,set(R.equipe)); mb=sc.cycles.max_bounces; sc.cycles.max_bounces=0; K=passe('EMIT',1,False,moitie,G_); dit('étoffe repérée'); part_=jour(M)[1]
        for t,av,s,e in re: t.links.new(av,s.inputs[0]); t.nodes.remove(e)
        sc.cycles.max_bounces=mb; PJ=[]
        for k_ in range(len(jours)): installe(k_); PJ.append(passe('COMBINED',2*ECH,False,moitie,lots(M.Y[jours[k_]],{j for j,q in enumerate(parts) if not q.outil and part_[k_+1,M.deb[j]:M.deb[j+1]].max()>0}))); dit('lumière de l\'image',jours[k_],'cuite')
        if garde: np.savez(garde,P=P.astype('f2'),S=S.astype('f2'),K=K.astype('f2'),J=np.array(PJ,'f2'))      # (pour régler la suite sans recuire)
    # photographié en grand, puis réduit ; ce qui est du camp se reconnaît comme sur les planches : au bleu franc
    poil=np.concatenate([plus_pres(q,v,q.poil.astype(float)) if getattr(q,'poil',None) is not None and len(q.V) else np.zeros(len(v)) for q,v,_ in M.parts]); j_,part=jour(M); F,X=places(uv,np.concatenate([M.V,(np.minimum(j_,np.where(poil>.5,1.25,9))*(1-.24*poil))[:,None],part.T,poil[:,None]],1),M.T,TEX); toison=X[...,-1];      # (un pelage se fait de l'ombre à lui-même, ce que la cuisson, qui regarde chaque brin de face, ne voit pas)
    if PJ:      # (chaque point prend sa lumière dans la photographie où il voit le mieux le ciel)
        w=[X[...,4+k_:5+k_].repeat(GR,0).repeat(GR,1)*(p[...,3:]>.5) for k_,p in enumerate([P]+PJ)]; t_=sum(w); P=np.concatenate([np.where(t_>1e-3,sum(a*p[...,:3] for a,p in zip(w,[P]+PJ))/np.maximum(t_,1e-3),P[...,:3]),np.maximum(P[...,3:],(t_>1e-3)*1.)],2); del PJ
    P[...,:3]=np.minimum(np.maximum(P[...,:3],.62*S[...,:3]),1.4)
    gain=np.where(X[...,3:4]>0,X[...,3:4],1).repeat(GR,0).repeat(GR,1); X=X[...,:3]; dit('se découvrent en bougeant :',round(float((gain>1.4).mean()/max(1e-6,(F>=0).mean())),2)); P[...,:3]*=gain; trou=K[...,2:3]>.5; bete=__import__('anime360').en_loques(R); P[...,3:]*=~(trou&bete); trou&=not bete; P[...,:3]=np.where(trou,np.clip(P[...,:3]*.3,(.0075,.006,.0048),(.024,.019,.015)),P[...,:3]); a=((P[...,3:]>.5)&(P[...,:3].max(-1,keepdims=True)>5e-5))*1.; dit('trouée :',round(float(trou.mean()/max(1e-6,(F>=0).mean())),3));      # (là où une loque est trouée, on voit le noir du dedans : ce n'est pas un envers à repeindre)
    if grand and not bete and getattr(M,'ciel',None) is not None:      # (une feuille simple, le fond doré d'un bouclier, ne se cuit que de face : au dos du bouclier tombé, c'est la face enfermée sous le bombé que l'on photographiait, noire et semée de grains clairs. Ce qui voit bien le ciel et sort noir tout alentour est un envers : au plus proche, comme les autres)
        vu_=places(uv,M.ciel[1].max(0)[:,None],M.T,TEX)[1][...,0]; b_=P[...,3]>.5; som=lambda z:nd.uniform_filter(z.reshape(TEX,GR,TEX,GR).sum((1,3)).astype(float),5); nb_=som(b_); nuit=(vu_>.25)&(nb_>1e-3)&(som(b_&(P[...,:3].max(-1)<.004)&~trou[...,0])>.72*nb_); a*=~nuit.repeat(GR,0).repeat(GR,1)[...,None]; dit('envers repris :',round(float(nuit.mean()/max(1e-6,(F>=0).mean())),4))
    for r in getattr(M,'reliefs',()):      # (un toit de tuiles n'est plus qu'une dalle : photographiées de face sous un ciel large, ses tuiles n'ont ni flancs ni joints ; on les leur rend)
        t=np.nonzero(M.piece==next(j for j,q in enumerate(parts) if not q.outil and r['i'] in q.pieces))[0]; F2,X2=places(uv[t],M.V,M.T[t],N); m=F2>=0; x=X2[m]-r['c']; u=((x@r['B']-r['lo'])/r['pas']-.5).T; lit2=lambda z:nd.map_coordinates(z,u,order=1,mode='nearest'); no=np.cross(M.V[M.T[t][:,1]]-M.V[M.T[t][:,0]],M.V[M.T[t][:,2]]-M.V[M.T[t][:,0]]); no/=np.maximum(np.linalg.norm(no,axis=1,keepdims=True),1e-12); k_=np.clip(2.4-np.abs(x@r['n']-lit2(r['e']))/.05,0,1)*np.clip(((no@r['n'])[F2[m]]-.6)/.2,0,1); P[m,:3]*=(1+(np.clip(lit2(r['l']),.15,1.6)-1)*k_)[:,None]; dit('relief rendu à un pan de toit')
    dv=developpe(np.where(a>0,P,0),f'/tmp/dev-{os.getpid()}.png',sc); eq=du_camp(dv)&(K[...,0]>.5)&~trou[...,0]; eq=eq[...,None]*a; red=lambda x:x.reshape(TEX,GR,TEX,GR,-1).sum((1,3)); n=red(a); c=red(P[...,:3]*a)/np.maximum(n,1e-6); k=(red(eq)/np.maximum(n,1e-6))[...,0]; fer=(red(np.clip(K[...,1:2],0,1)*a)/np.maximum(n,1e-6))[...,0]; plein=n[...,0]>=GR*GR*.12
    if grand and (toison>.5).any():      # (un rayon tombe sur un brin clair ou dans le creux d'à côté : le pelage d'une grande bête sortait moucheté, quand les planches le montrent lisse)
        m=plein&(toison>.5); fl=lambda z:nd.gaussian_filter(z.astype(float),1.6); q=np.stack([fl(c[...,e]*m) for e in range(3)],2)/np.maximum(fl(m),1e-6)[...,None]; c[m]+=.9*(q-c)[m]
    im2=developpe(c,f'/tmp/dev-{os.getpid()}.png',sc); from scipy.spatial import cKDTree; trous=0
    Q_=X if not grand or bete else np.concatenate([X]+[.3*red(z.astype(float))/GR**2 for z in(K[...,:1]>.5,np.clip(K[...,1:2],0,1))],2)      # (d'un engin, l'envers prend au plus proche de même nature, métal à métal, étoffe à étoffe : au dos doré d'un bouclier, le plus proche est le bleu de sa face, trois centimètres devant)
    for g in range(len(parts)):      # (l'envers d'une étoffe reste noir : il prend la couleur du point éclairé le plus proche sur le modèle, un peu assombrie)
        m=(F>=0)&(np.where(F>=0,M.piece[F],-1)==g); a_,b_=m&plein,m&~plein
        if a_.any() and b_.any(): q=cKDTree(Q_[a_]).query(Q_[b_],4,workers=2)[1].reshape(int(b_.sum()),-1)%int(a_.sum()); im2[b_]=im2[a_][q].mean(1)*.8; k[b_]=k[a_][q].mean(1); fer[b_]=fer[a_][q].mean(1); trous+=int(b_.sum())
    plein|=F>=0; dit('repris au plus proche :',round(trous/max(1,int((F>=0).sum())),3),'de l\'image'); j=nd.distance_transform_edt(~plein,return_distances=False,return_indices=True); im2=im2[tuple(j)]; k=k[tuple(j)]; fer=fer[tuple(j)]; f=vif(im2.reshape(-1,3),'troupe').reshape(im2.shape); m=f.max(-1,keepdims=True); b_=np.clip((m-.10)/.22,0,1); f=f*(.96+.30*b_*b_*(3-2*b_)-.35*m*m);      # (le jeu éclaire encore par-dessus, et assombrit les côtés : on rend d'avance aux tons moyens ce qu'il leur prendra, et l'on retient les blancs ; les noirs, un crin, une nuit d'armure, restent noirs. Mesuré contre les planches.)
    m=f.max(-1,keepdims=True); f=f*(1-fer[...,None]*(1-(.58+.42*np.clip((m-.45)/.5,0,1)**1.6)))      # (cuit de face sous un ciel large, un métal poli n'en montre que le reflet, partout le même gris clair ; sur les planches, vu de biais, il est sombre et n'a que des éclats : on assombrit ses demi-teintes, pas ses éclats)
    f=franc(f,np.ones(k.shape,bool))*k[...,None]+franc(f,np.zeros(k.shape,bool))*(1-k[...,None]); k=np.where(k<.08,0,np.where(k>.92,1,k)); A=np.round(255-127*k).astype(np.uint8); I=np.concatenate([np.round(np.clip(f,0,1)*255).astype(np.uint8),A[...,None]],2)[::-1]
    dit('image',TEX,'remplie à',round(float(plein.mean()),2),'étoffe',round(float((k[plein]>.5).mean()),2)); uv=uv.copy(); uv[...,1]=1-uv[...,1]; return uv,Image.fromarray(I,'RGBA')
def plus_pres(q,v,quoi=None):
    from scipy.spatial import cKDTree
    return (q.vis if quoi is None else quoi)[cKDTree(q.V).query(v,4,workers=2)[1]].mean(1)
