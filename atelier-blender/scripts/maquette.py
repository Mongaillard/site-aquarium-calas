# (« remparts », « solariens/remparts » : toutes les pièces d'un rempart sur une seule image — remparts360.py)
# maquette.py <nom> [texture] [echantillons] [fils] : un bâtiment en vraie 3D pour le moteur à 360°. Le même modèle que batiments.py, allégé,
# d'un seul bloc, avec une seule image où la lumière est déjà cuite -> sortie/maquettes/<nom>.npz (sommets, facettes) , <nom>.png et <nom>-ombre.png
import sys; NOM=sys.argv[1]; TEX=int(sys.argv[2]) if len(sys.argv)>2 else 2048; ECH=int(sys.argv[3]) if len(sys.argv)>3 else 24; FILS=int(sys.argv[4]) if len(sys.argv)>4 else 4
from batiments import *
GENRE='remparts' if NOM.split('/')[-1]=='remparts' else NOM.split('/')[0] if NOM.split('/')[0] in('arbre','navire','filon','troncs') else 'batiment'; FEUILLES=2600   # arbre/pin-0, filon/or-0, navire/trireme, troncs/troncs (les arbres abattus : troncs.py), ou un bâtiment
import time,collections; t0=time.time(); dit=lambda *a:print(*a,round(time.time()-t0),'s',flush=True)
# ce qui est taillé dans la masse supporte d'être simplifié ; une tuile, un pavé, une moulure restent tels quels
ALLEGE={'m-hoplite':.16,'m-triton':.16,'m-':.18,'roc':.10,'arc':.30,'gou':.35,'ecailles':.5,'s':.5}
MAILLES={'dragon':.070,'neige':.19,'neigef':.19,'pilier':.19,'tresse':.18,'manche':.18,'montant':.18,'lien':.17,'ecu':.17,'moellons':.24,'noeud':.12,'rayon':.17,'umbo':.12,'galon':.16}   # (les Boréens) la maille d'une pièce ronde ou molle, en mètres, quand ce n'est pas celle de tout le monde : une tête de proue fine, une neige large
if NOM=='boreens/remparts': MAILLES|={'pilier':.30,'neige':.25,'bannb':.24,'baguette':.24,'poteau':.24,'chevron':.24}; ALLEGE|={'moellons':.40,'poteau':.5,'pilier':.4}   # deux mille mètres de pièces rondes sur une seule image : un rempart se tient plus loin de l'œil
COMPTE=collections.Counter()
def maille_os(n,o):
    """(les Sans-Repos) un crâne garde ses orbites quelle que soit sa taille, un crâne de géant reste rond ; un os long, ses deux têtes. Un rempart se tient plus loin de l'œil"""
    loin=1.45 if GENRE=='remparts' else 1; d=max(o.dimensions)
    return max(.022,(.17 if d<.7 else .075)*d)*min(loin,1.3) if n.startswith('os_crane') else loin*(.085 if n.startswith('os_') else {'flamme':.11,'vasque':.10,'cote':.09,'moellons':.17}.get(n,.13))
def image_plaquee(me): return any(m and m.node_tree and any(n.type=='TEX_IMAGE' and n.image for n in m.node_tree.nodes) for m in me.materials)
def frontieres(me):
    """les points qu'on peut déplacer sans salir une couleur : tous, sauf ceux où deux matières se touchent (bande d'un drapeau, galon d'une bannière) et ceux où se coud une image plaquée. None : aucun à protéger"""
    nl=len(me.loops); vi=np.empty(nl,np.int32); me.loops.foreach_get('vertex_index',vi); nb=np.empty(len(me.polygons),np.int32); me.polygons.foreach_get('loop_total',nb); mi=np.empty(len(me.polygons),np.int32); me.polygons.foreach_get('material_index',mi); fixe=np.zeros(len(me.vertices),bool)
    def differe(v):   # un point dont les coins ne portent pas tous la même valeur
        a=np.full(len(me.vertices),np.inf); b=np.full(len(me.vertices),-np.inf); np.minimum.at(a,vi,v); np.maximum.at(b,vi,v); return b-a>1e-4
    if len(np.unique(mi))>1: fixe|=differe(np.repeat(mi,nb).astype(float))
    if me.uv_layers.active and image_plaquee(me):
        uv=np.empty(nl*2,np.float32); me.uv_layers.active.data.foreach_get('uv',uv); fixe|=differe(uv[::2])|differe(uv[1::2])
    return np.nonzero(~fixe)[0].tolist() if fixe.any() else None
def allege(o,me):
    n=o.name.split('.')[0]; k=next((v for c,v in ALLEGE.items() if n==c or (c.endswith('-') and n.startswith(c))),1)
    if n=='houppe':   # des feuilles : une sur trois, plus grandes
        c=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',c); c=c.reshape(-1,4,3); k=max(1,len(c)//(900 if 'fleurf' in me.materials[0].name else FEUILLES)) if GENRE=='arbre' else 3; c=c[::k]; m=c.mean(1,keepdims=True); c=(m+(c-m)*(1+.42*(k**.62))).reshape(-1,3); q=len(c)//4; r=bpy.data.meshes.new('f'); r.from_pydata([],[],[]); r.vertices.add(len(c)); r.vertices.foreach_set('co',c.reshape(-1)); r.loops.add(4*q); r.loops.foreach_set('vertex_index',np.arange(4*q,dtype=np.int32)); r.polygons.add(q); r.polygons.foreach_set('loop_start',np.arange(0,4*q,4,dtype=np.int32)); r.update(calc_edges=True); [r.materials.append(x) for x in me.materials]; return r
    if n in('equipier','peint') or GENRE=='remparts' and k==1 and not NOM.startswith(('boreens/','morts/','samourais/','ocelans/')): return me   # (de petites pièces, vues de près et répétées : chaque tuile compte)
    taille=max(.01,sum(o.matrix_world.to_scale())/3); sculpture=(n.startswith('m-') or n=='dragon') and len(me.polygons)>200
    crin=NOM.startswith('samourais/') and n.startswith('m-cheval') and me.materials and 'crin' in me.materials[0].name   # crinière et queue : des mèches détachées, qui s'allègent une à une, sans les recoller
    if crin:   # (une mèche sur deux)
        from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
        e=np.empty(len(me.edges)*2,np.int32); me.edges.foreach_get('vertices',e); e=e.reshape(-1,2); m_=len(me.vertices); l_=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(m_,m_)),directed=False)[1]
        b=__import__('bmesh').new(); b.from_mesh(me); b.verts.ensure_lookup_table(); __import__('bmesh').ops.delete(b,geom=[b.verts[i] for i in np.nonzero(l_%2)[0]],context='VERTS'); b.to_mesh(me); b.free(); me.update(); k=.13
    elif sculpture:   # une statue, une bête : ses facettes arrivent par morceaux ; recollées, sinon la simplification l'éparpille
        b=__import__('bmesh').new(); b.from_mesh(me); __import__('bmesh').ops.remove_doubles(b,verts=b.verts,dist=.0015/taille); b.to_mesh(me); b.free(); me.update(); k=.45
    if n!='brins' and not crin and len(me.polygons)>40:   # pas plus d'une facette par petit carré : au-delà, l'œil ne voit plus rien
        q=np.empty(len(me.polygons),np.float32); me.polygons.foreach_get('area',q); e=((.036 if n=='dragon' else min(.050,.13*max(o.dimensions)) if n.startswith('os_crane') else .050) if GENRE=='navire' else MAILLES.get(n,.050 if sculpture else .13)*(.72 if GENRE=='remparts' and n!='dragon' else 1) if NOM.startswith('boreens/') else maille_os(n,o) if NOM.startswith('morts/') and not sculpture else .050 if sculpture else .13)/taille; k=min(k,max(30,2*q.sum()/e**2)/len(q))
    if k<.85 and len(me.polygons)>40:
        banc=bpy.data.scenes.get('etabli') or bpy.data.scenes.new('etabli'); t=bpy.data.objects.new('t',me); banc.collection.objects.link(t); d=t.modifiers.new('d','DECIMATE'); d.ratio=k; g=frontieres(me)
        if g is not None: t.vertex_groups.new(name='libre').add(g,1.,'REPLACE'); d.vertex_group='libre'
        vl=banc.view_layers[0]; vl.update(); r=bpy.data.meshes.new_from_object(t.evaluated_get(vl.depsgraph)); bpy.data.objects.remove(t)
        return r   # (sur un établi à part : dans la scène, chaque pièce ferait recompter les milliers d'autres)
    return me
def endroit(me):
    """tuiles et faîtières : des demi-tuyaux de 12 points, dont l'extérieur doit regarder dehors (l'envers d'un toit s'enlève)"""
    b=__import__('bmesh').new(); b.from_mesh(me); b.verts.ensure_lookup_table(); axe=[sum((b.verts[i+q].co for q in(0,5,6,11)),V((0,0,0)))/4 for i in range(0,len(b.verts)-11,12)]; q=[f for f in b.faces if f.normal.dot(f.calc_center_median()-axe[min(v.index for v in f.verts)//12])<0]
    __import__('bmesh').ops.reverse_faces(b,faces=q); b.to_mesh(me); b.free(); me.update()
def dehors(me):
    """un solide fermé dont les facettes regardent dedans (un crâne sculpté par calcul) : on le retourne, sinon « ce que personne ne verra » l'emporterait en entier"""
    e=np.empty(len(me.loops),np.int32); me.loops.foreach_get('edge_index',e)
    if not len(e) or (np.bincount(e,minlength=len(me.edges))!=2).mean()>.004: return   # (une ou deux facettes peuvent manquer au bord du calcul)
    c=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',c); c=c.reshape(-1,3); c=c-c.mean(0); me.calc_loop_triangles(); t=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',t); t=t.reshape(-1,3)
    if 'nor-' in NOM or NOM.startswith(('boreens/','samourais/','ocelans/')): b=__import__('bmesh').new(); b.from_mesh(me); __import__('bmesh').ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free(); me.update(); return   # (une seule face à l'envers, le dos d'un poisson pendu, se cuisait noire)
    if np.einsum('ij,ij->i',c[t[:,0]],np.cross(c[t[:,1]],c[t[:,2]])).sum()<0: me.flip_normals(); me.update()
PORTE={'FLOAT':('value',1,np.float32),'INT':('value',1,np.int32),'BOOLEAN':('value',1,bool),'FLOAT_VECTOR':('vector',3,np.float32),'FLOAT2':('vector',2,np.float32),'FLOAT_COLOR':('color',4,np.float32),'BYTE_COLOR':('color',4,np.float32)}
def fusionne(P):
    """des milliers de pièces en un maillage, tableau par tableau : `join` de Blender, pour chacune, relit toutes les autres (dix minutes pour un rempart)"""
    lit=lambda q,ch,n,t:(lambda a:(q.foreach_get(ch,a),a)[1])(np.empty(n,t)); mats=[]; rang={}; C=[];A=[];LV=[];LE=[];DB=[];MI=[]; nv=na=nl=0; Q={}; N=[]
    for o in P:
        me=o.data; W=np.array(o.matrix_world); envers=np.linalg.det(W[:3,:3])<0
        if envers: me=me.copy(); me.flip_normals()   # (une pièce posée en miroir : le miroir retourne ses faces, on les remet à l'endroit)
        v,a,l,p=len(me.vertices),len(me.edges),len(me.loops),len(me.polygons); C.append(lit(me.vertices,'co',v*3,np.float32).reshape(-1,3)@W[:3,:3].T+W[:3,3]); A.append(lit(me.edges,'vertices',a*2,np.int32)+nv)
        s=lit(me.polygons,'loop_start',p,np.int32); lv,le=lit(me.loops,'vertex_index',l,np.int32),lit(me.loops,'edge_index',l,np.int32)
        LV.append(lv+nv); LE.append(le+na); DB.append(s+nl); k=[rang.setdefault(x,len(rang)) for x in me.materials] or [rang.setdefault(None,len(rang))]; MI.append(np.array(k)[np.minimum(lit(me.polygons,'material_index',p,np.int32),len(k)-1)])
        for x in me.attributes:
            if x.data_type in PORTE and x.name[0]!='.' and x.name not in('position','material_index') and not(x.data_type=='FLOAT2' and x.domain=='CORNER'): Q.setdefault((x.name,x.data_type,x.domain),[]).append((len(N),lit(x.data,PORTE[x.data_type][0],len(x.data)*PORTE[x.data_type][1],PORTE[x.data_type][2])))
        N.append(dict(POINT=v,EDGE=a,CORNER=l,FACE=p)); nv+=v; na+=a; nl+=l
        if envers: bpy.data.meshes.remove(me)
    r=bpy.data.meshes.new('bloc'); r.vertices.add(nv); r.vertices.foreach_set('co',np.concatenate(C).astype(np.float32).reshape(-1)); r.edges.add(na); r.edges.foreach_set('vertices',np.concatenate(A)); r.loops.add(nl); r.loops.foreach_set('vertex_index',np.concatenate(LV)); r.loops.foreach_set('edge_index',np.concatenate(LE)); D=np.concatenate(DB); r.polygons.add(len(D)); r.polygons.foreach_set('loop_start',D)
    [r.materials.append(x) for x in rang]; r.polygons.foreach_set('material_index',np.concatenate(MI).astype(np.int32)); debut={d:np.cumsum([0]+[n[d] for n in N]) for d in('POINT','EDGE','CORNER','FACE')}
    for (nom,t,d),L_ in Q.items():
        ch,k,ty=PORTE[t]; tout=np.zeros(debut[d][-1]*k,ty)
        for i,x in L_: tout[debut[d][i]*k:debut[d][i]*k+len(x)]=x
        at=r.attributes.get(nom) or r.attributes.new(nom,t,d); at.data.foreach_set(ch,tout)
    r.update(); r.validate(); b=bpy.data.objects.new('bloc',r); bpy.data.batch_remove(P); bpy.context.collection.objects.link(b); bpy.context.view_layer.objects.active=b; b.select_set(True); return b
def rassemble(O):
    """tout en un maillage ; chaque point garde ses coordonnées d'origine, dont les matières se servent"""
    dg=bpy.context.evaluated_depsgraph_get(); P=[];N0=[]
    for o in O:
        if o.type not in('MESH','CURVE') or o.name.startswith('halo'): continue   # (la lueur d'un feu : une bulle transparente, qui ferait croire caché tout ce qu'elle entoure)
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)
        if not len(me.polygons): continue
        o.name.split('.')[0] in('tuiles','fait') and len(me.vertices)%12==0 and endroit(me)
        dehors(me)
        me=allege(o,me); n=len(me.vertices); c=np.empty(n*3,np.float32); me.vertices.foreach_get('co',c); c=c.reshape(-1,3); a,b=c.min(0),c.max(0); g=(c-a)/np.maximum(b-a,1e-5); no=np.empty(n*3,np.float32); me.vertices.foreach_get('normal',no)
        for nom,v in(('co0',c),('gen0',g),('no0',no.reshape(-1,3))): at=me.attributes.new(nom,'FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',v.reshape(-1).astype(np.float32))
        if me.uv_layers.active and image_plaquee(me):   # une image plaquée garde ses repères : le dépliage pour la cuisson les remplacerait
            uv=np.zeros((len(me.loops),3),np.float32); d=np.empty(len(me.loops)*2,np.float32); me.uv_layers.active.data.foreach_get('uv',d); uv[:,:2]=d.reshape(-1,2); me.attributes.new('uv0','FLOAT_VECTOR','CORNER').data.foreach_set('vector',uv.reshape(-1))
        q=bpy.data.objects.new('p',me); bpy.context.collection.objects.link(q); q.matrix_world=o.matrix_world.copy(); P.append(q); COMPTE[o.name.split('.')[0]]+=len(me.polygons)
    bpy.data.batch_remove(O)
    bpy.context.view_layer.update()
    # le bloc de `join` garde le repère de sa première pièce : une coque tournée et étirée y faussait le haut, le dehors et les distances, et tout l'arrière du navire passait pour caché
    if len(P)>500 or np.abs(np.array(P[0].matrix_world)-np.eye(4)).max()>1e-5: return fusionne(P)
    bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in P]; bpy.context.view_layer.objects.active=P[0]; bpy.ops.object.join(); return bpy.context.view_layer.objects.active
def rattache(m):
    """les matières lisent les coordonnées d'origine au lieu de celles du bloc"""
    t=m.node_tree; at={}
    def A(n):
        if n not in at: at[n]=t.nodes.new('ShaderNodeAttribute'); at[n].attribute_name=n
        return at[n].outputs['Vector']
    for n in list(t.nodes):
        if n.type=='TEX_COORD':
            for k,v in(('Object','co0'),('Generated','gen0'),('Normal','no0')): [L(t,A(v),l.to_socket) for l in list(n.outputs[k].links)]
        if n.type=='TEX_IMAGE' and n.image and not n.inputs['Vector'].links: L(t,A('uv0'),n.inputs['Vector'])
        if n.type.startswith('TEX_') and n.type not in('TEX_COORD','TEX_IMAGE','TEX_WHITE_NOISE') and 'Vector' in n.inputs and not n.inputs['Vector'].links: L(t,A('gen0'),n.inputs['Vector'])
def plancher(im,guide,part=.45):
    """un équipage serré se fait de l'ombre à lui-même : là où la lumière cuite tombe à rien (sous un col, au creux d'une manche), il reste la couleur propre de la matière, comme sous un ciel gris"""
    lit=lambda i:(lambda a:(i.pixels.foreach_get(a),a)[1])(np.empty(TEX*TEX*4,np.float32)).reshape(-1,4); a,c=lit(im),lit(guide); la,lc=a[:,:3].mean(1),c[:,:3].mean(1); q=(lc>.03)&(a[:,3]>.5); k=part*float(np.percentile(la[q]/lc[q],70)); a[:,:3]=(a[:,:3]**4+(k*c[:,:3])**4)**.25; im.pixels.foreach_set(a.reshape(-1)); im.update(); print('plancher de lumière',round(k,3),flush=True)
def debruite(sc,im,guide,f):
    g=bpy.data.node_groups.new('net','CompositorNodeTree'); g.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor'); N=g.nodes.new; o=N('NodeGroupOutput'); d=N('CompositorNodeDenoise'); a,b=N('CompositorNodeImage'),N('CompositorNodeImage'); a.image,b.image=im,guide
    [L(g,x.outputs[0],d.inputs[k]) for x,k in((a,'Image'),(b,'Albedo'))]; L(g,d.outputs[0],o.inputs[0]); r=sc.render; av=(r.resolution_x,r.resolution_y,r.film_transparent); r.resolution_x=r.resolution_y=TEX; r.resolution_percentage=100; r.compositor_device='CPU'; r.use_compositing=True; sc.compositing_node_group=g; r.filepath=f; bpy.ops.render.render(write_still=True); sc.compositing_node_group=None; r.use_compositing=False; r.resolution_x,r.resolution_y,r.film_transparent=av
if __name__=='__main__':
    D=f'{S}/sortie/maquettes'; os.makedirs(os.path.dirname(f'{D}/{NOM}'),exist_ok=True)
    if GENRE=='navire':
        import navires as NAV; NAV.matieres_navires(); NOM.startswith(('navire/nor-','navire/mor-','navire/sam-','navire/jun-')) and setattr(NAV,'ALLEGEUR',__import__('navires_boreens').leger); NV=NAV.Navire(NOM.split('/')[1]); NV.pose('marche',0); NV.piv.rotation_euler=(0,0,0); NV.piv.location=(0,0,0); sc=eclaire(ECH,FILS,True); bpy.context.view_layer.update(); O=[o for o in bpy.context.scene.objects if o.type in('MESH','CURVE')]
        # un navire tourne : la lumière cuite vient d'en haut, de partout ; le côté du soleil se calcule en direct
        so=bpy.data.objects['soleil']; so.rotation_euler=(0,0,0); so.data.angle=2.2; so.data.energy=4.4; sc.world.node_tree.nodes['Background'].inputs[1].default_value=.95
    else:
        if GENRE=='remparts': import remparts360 as R3
        matieres_batis(); matieres_vives(); NOM.startswith('solariens/') and solariens.matieres_sol(); NOM.startswith('orques/') and orques_bat.matieres_orq(); NOM.startswith('mages/') and mages_bat.matieres_mag(); NOM.startswith('boreens/') and boreens_bat.matieres_bor(); 'port' in NOM and PORT.matieres_port(); sc=eclaire(ECH,FILS,True); appoint(); avant=set(bpy.data.objects)
        if GENRE=='arbre': g_,_,i_=NOM.split('/')[1].rpartition('-'); import climats_nature as CN; CN.LEGER=True; O=CN.arbre4(g_,int(i_)) if g_ in CN.ESPECES else arbre3(g_,int(i_))
        elif GENRE=='filon': g_,_,i_=NOM.split('/')[1].partition('-'); O=piece(g_,int(i_))   # filon/or-0, filon/baies-1
        elif GENRE=='remparts': O=R3.etale(NOM,sc)
        elif GENRE=='troncs':   # (couchés en tous sens : comme un navire, la lumière cuite vient d'en haut)
            import troncs as TR; O=TR.etale(); so=bpy.data.objects['soleil']; so.rotation_euler=(0,0,0); so.data.angle=2.2; so.data.energy=4.4; sc.world.node_tree.nodes['Background'].inputs[1].default_value=.95
        else: O=PLANS[NOM][0](); ici(O,(0,0,0),TOUR)
        bpy.context.view_layer.update(); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o not in avant and o not in set(O)]
    dit('monté',len(O)); B=rassemble(O); me=B.data; GENRE=='remparts' and R3.coupe(B); dit('un bloc',len(me.polygons),'facettes')
    if os.environ.get('COMPTE'): dit(COMPTE.most_common(16)); os._exit(0)   # (ce que pèse chaque sorte de pièce, sans rien cuire)
    [rattache(m) for m in {x for x in me.materials if x and x.node_tree}]
    # ce que personne ne verra jamais (l'envers des murs, le dallage sous les pièces) s'en va : l'image cuite ne sert qu'à ce qui se voit
    from mathutils.bvhtree import BVHTree; bm=__import__('bmesh').new(); bm.from_mesh(me); bvh=BVHTree.FromBMesh(bm); g_=np.random.default_rng(3); R_=[V((math.cos(e_)*math.cos(a_),math.cos(e_)*math.sin(a_),math.sin(e_))) for e_,k_ in((.20,12),(.46,16),(.80,14),(1.18,8),(1.5,2)) for a_ in (2*math.pi*(j_+.37*e_)/k_ for j_ in range(k_))]; R_=[R_[i_] for i_ in g_.permutation(len(R_))]; feuille={i for i,m in enumerate(me.materials) if m and any(k in m.name for k in('feuil','houppe','cypres','buis','brin','petale','alfa','palme','chene','olivier','lierre')) and not(GENRE=='navire' and 'palme' in m.name)};
    etoffe={i for i,m in enumerate(me.materials) if GENRE=='remparts' and m and m in(X.drap,X.dore,getattr(X,'peinte',None))}; mort=[]
    def semis(q,c0):
        """une grande face (terrasse, dalle, mur) peut n'être vue que par un bord : un point tous les 20 cm, pas seulement son milieu et ses coins"""
        a=q.calc_area(); v=[x.co for x in q.verts]
        if a<=.02: return [c0.lerp(x,.85) for x in v]
        P=[c0.lerp(x,k_) for x in v for k_ in((.18,.36,.55,.74,.93) if len(v)>4 else (.33,.55,.75,.93))]   # (un fond de fenêtre derrière ses barreaux, un pignon d'une seule facette derrière son médaillon : deux points tombaient juste derrière)
        if a<=.25: return P
        for i in range(len(v)):
            b_,c_=v[i],v[(i+1)%len(v)]; n=min(24,max(2,int(max((b_-c0).length,(c_-c0).length)/.20)))
            P+=[c0+(b_-c0)*(k_/n)+(c_-b_)*(j/k_)*(k_/n) for k_ in range(1,n+1) for j in range(k_)] if n>1 else []
        return [c0.lerp(x,.985) for x in P]
    # une feuille sans épaisseur (bannière, store, peau tendue) se voit de ses deux côtés : son endroit regarde parfois le mur
    feuillet=set(); faite=set()
    for q0 in bm.faces:
        if q0 in faite: continue
        pile,morceau,ouvert=[q0],[],False; faite.add(q0)
        while pile:
            q=pile.pop(); morceau.append(q)
            for e in q.edges:
                ouvert|=len(e.link_faces)==1
                for w in e.link_faces:
                    if w not in faite: faite.add(w); pile.append(w)
        if ouvert and len(morceau)<=4000: feuillet.update(morceau)
    mince=[]; figure=bm.faces.layers.int.get('endroit')
    if figure:   # une figure d'équipage, déjà triée d'un œil plus fin mais seule : à bord, un banc, un bordage, un voisin en cachent encore ; on n'ôte que ce qui n'a, d'aucun de ses deux côtés, aucun coin au jour
        D_=[V((math.cos(z)*math.cos(a),math.cos(z)*math.sin(a),math.sin(z))) for z,k in((.12,10),(.40,14),(.75,12),(1.1,7),(1.5,1)) for a in(2*math.pi*(i+.4*z)/k for i in range(k))]; ombre=set()
        for q in bm.faces:
            if not q[figure]: continue
            n_=q.normal; c0=q.calc_center_median(); v=[w.co for w in q.verts]; P_=[c0]+[c0.lerp(x,.9) for x in v]+[c0.lerp((v[i]+v[i-1])/2,.9) for i in range(len(v))]
            if not any(abs(d.dot(n_))>.03 and bvh.ray_cast(p+n_*(.0015 if d.dot(n_)>0 else -.0015),d)[0] is None for p in P_ for d in D_): ombre.add(q)
        mort+=list(ombre); dit('équipage caché à bord :',len(mort),'facettes sur',sum(1 for q in bm.faces if q[figure]))
    for q in bm.faces:
        if figure and q[figure]: continue   # (une figure d'équipage : déjà triée, d'un œil plus fin)
        if q.material_index in feuille or me.materials[q.material_index].name.startswith('sable'): continue
        n_=q.normal; c0=q.calc_center_median(); P_=[c0]+semis(q,c0); vu=False
        for n_,c_,r in((n__,p_,r_) for n__ in((n_,-n_) if q.material_index in etoffe or (GENRE!='remparts' and q in feuillet and not os.environ.get('UN_COTE')) else(n_,)) for p_ in P_ for r_ in R_):   # (une étoffe d'un rempart se voit d'un côté ou de l'autre)
            d=r
            if r.dot(n_)<.05: continue
            if bvh.ray_cast(c_+n_*.004,d)[0] is None: vu=True; mince.append((q.calc_area(),n_.copy(),P_[1:],q.material_index)) if q.calc_area()>.25 and not any((c_-c0.lerp(v_.co,k_)).length<.02 for v_ in q.verts for k_ in(0,.55,.93)) else None; break
        if not vu: mort.append(q)
    if mince:
        haut=[r_ for r_ in R_ if r_.z>.45]; bilan=sorted(((a*sum(any(r_.dot(n_)>.05 and bvh.ray_cast(p_+n_*.004,r_)[0] is None for r_ in haut) for p_ in P_)/len(P_),round(a,2),[round(x,1) for x in P_[0]],me.materials[i].name) for a,n_,P_,i in mince),key=lambda x:-x[0]); dit('grandes faces vues par un bord seulement :',len(mince),'dont on voit',round(sum(b[0] for b in bilan),2),'m²',[(round(b[0],2),)+b[1:] for b in bilan[:5]])
    toile=[q for q in bm.faces if q in feuillet and me.materials[q.material_index] in X.equipe]; otees=set(mort); dit('toiles du camp : ôté',round(sum(q.calc_area() for q in toile if q in otees),2),'m² sur',round(sum(q.calc_area() for q in toile),2),'; facettes gardées',len(bm.faces)-len(mort))
    if os.environ.get('TROUS'): dit('FINI trous',NOM); os._exit(0)     # (pour chercher les modèles à refaire, sans rien cuire)
    __import__('bmesh').ops.delete(bm,geom=mort,context='FACES')
    # une toile (store, bannière) n'a qu'une face, vue des deux côtés : c'est la mieux éclairée des deux qu'on cuit, pas son envers à l'ombre
    bm.faces.ensure_lookup_table(); tourne_=bm.faces.layers.int.get('endroit'); faite=set(); R2=[V((-.42,-.05,.9)).normalized()]*14+R_; aire=0
    for q0 in bm.faces:
        if q0 in faite: continue
        pile,morceau,ouvert=[q0],[],False; faite.add(q0)
        while pile:
            q=pile.pop(); morceau.append(q)
            for e in q.edges:
                if len(e.link_faces)==1: ouvert=True
                for w in e.link_faces:
                    if w not in faite: faite.add(w); pile.append(w)
        A_=[q.calc_area() for q in morceau]
        if tourne_ and q0[tourne_]: continue   # (une figure d'équipage déjà débarrassée de ses doublures : ce qui reste regarde dehors)
        if GENRE=='remparts' and (q0.material_index not in etoffe or len(morceau)<40): continue   # (ses murs et leurs frises, coupés à la case, sont ouverts aussi, mais tournés comme il faut)
        if not ouvert or q0.material_index in feuille or len(morceau)>4000 or sum(A_)<(.0004 if GENRE=='navire' else .004): continue   # (à bord, chaque palme d'un abri, chaque plume d'une proue)
        libre=lambda c0,n_,r,cote: bvh.ray_cast(c0+n_*(.004*cote),r)[0] is None
        grandes=[morceau[i] for i in np.argsort(A_)[::-1][:6]]
        if any(q.normal.dot(R2[0])>.1 and libre(q.calc_center_median(),q.normal,R2[0],1) for q in grandes[:3]): continue   # déjà au soleil
        bilan=0
        for q in grandes:
            c0=q.calc_center_median(); n_=q.normal; ar=q.calc_area()
            for r,poids in[(R2[0],4)]+[(r,1) for r in R_[:9]]:
                k_=r.dot(n_)
                if abs(k_)>.05 and libre(c0,n_,r,1 if k_>0 else -1): bilan+=poids*k_*ar
        if bilan<-1e-4: [q.normal_flip() for q in morceau]; aire+=sum(q.calc_area() for q in morceau)
    dit('toiles retournées, m²',round(aire,2))
    if os.environ.get('SI_PLIS') and aire<.12: dit('FINI','rien à refaire',NOM); os._exit(0)
    bm.to_mesh(me); bm.free(); me.update(); dit('caché, ôté',len(mort),'reste',len(me.polygons))
    # l'équipe : une marque par facette
    eq=[i for i,m in enumerate(me.materials) if m in X.equipe]; mi=np.empty(len(me.polygons),np.int32); me.polygons.foreach_get('material_index',mi)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.quads_convert_to_tris(); bpy.ops.object.mode_set(mode='OBJECT'); mi=np.empty(len(me.polygons),np.int32); me.polygons.foreach_get('material_index',mi); [me.uv_layers.remove(u) for u in list(me.uv_layers)]; me.uv_layers.new(name='uv')
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=0,area_weight=0,correct_aspect=False,scale_to_bounds=False); dit('déplié'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    # une feuille n'a besoin que de quelques points de couleur : on rétrécit sa place dans l'image
    u=np.empty(len(me.loops)*2,np.float32); me.uv_layers[0].data.foreach_get('uv',u); u=u.reshape(-1,3,2); mi=np.empty(len(me.polygons),np.int32); me.polygons.foreach_get('material_index',mi); f_=np.isin(mi,list(feuille)); vi=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',vi); vi=vi.reshape(-1,3); print('feuillage',f_.sum(),[m.name for i,m in enumerate(me.materials) if i in feuille][:12])
    if f_.any(): o_=vi[f_].min(1)//4; k_,inv=np.unique(o_,return_inverse=True); cc=np.zeros((len(k_),2)); nn=np.zeros(len(k_)); m_=u[f_].mean(1); np.add.at(cc,inv,m_); np.add.at(nn,inv,1); cc/=nn[:,None]; u[f_]=(cc[inv][:,None]+(u[f_]-cc[inv][:,None])*.42).astype(np.float32); me.uv_layers[0].data.foreach_set('uv',u.reshape(-1))
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True,margin_method='FRACTION',margin=.0006,shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT'); dit('rangé')
    im=bpy.data.images.new('cuit',TEX,TEX,alpha=True,float_buffer=True); im.colorspace_settings.name='Linear Rec.709'
    for m in {x for x in me.materials if x}: t=m.node_tree; n=t.nodes.new('ShaderNodeTexImage'); n.image=im; [setattr(q,'select',False) for q in t.nodes]; n.select=True; t.nodes.active=n
    g=80 if GENRE=='remparts' else 30; GENRE=='remparts' and R3.contexte(); sol=objet('presol',[(-g,-g,-.01),(g,-g,-.01),(g,g,-.01),(-g,g,-.01)],[(0,1,2,3)],m_uni('pre',(.115,.150,.040),.95),False)
    bpy.ops.object.select_all(action='DESELECT'); B.select_set(True); bpy.context.view_layer.objects.active=B; sc.cycles.max_bounces=4; sc.render.bake.view_from='ABOVE_SURFACE'; bpy.ops.object.bake(type='COMBINED',margin=3,margin_type='EXTEND',use_clear=True); dit('cuit')
    # la couleur seule, sans bruit, guide le débruiteur : peu de rayons suffisent
    c2=bpy.data.images.new('couleur',TEX,TEX,alpha=True,float_buffer=True); c2.colorspace_settings.name='Linear Rec.709'; [setattr(n,'image',c2) for m in {x for x in me.materials if x} for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image==im]
    sc.cycles.samples=2; bpy.ops.object.bake(type='DIFFUSE',pass_filter={'COLOR'},margin=3,margin_type='EXTEND',use_clear=True); sc.cycles.samples=ECH; NOM.startswith('navire/nor-') and plancher(im,c2); debruite(sc,im,c2,f'{D}/{NOM}.png'); dit('débruité')
    n=len(me.vertices); v=np.empty(n*3,np.float32); me.vertices.foreach_get('co',v); W=np.array(B.matrix_world); v=v.reshape(-1,3)@W[:3,:3].T+W[:3,3]; l=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',l); uv=np.empty(len(me.loops)*2,np.float32); me.uv_layers[0].data.foreach_get('uv',uv); np.savez_compressed(f'{D}/{NOM}.npz',v=v,tri=l.reshape(-1,3),uv=uv.reshape(-1,3,2),equipe=np.isin(mi,eq),**(R3.reperes(v,l.reshape(-1,3)) if GENRE=='remparts' else TR.reperes(v,l.reshape(-1,3)) if GENRE=='troncs' else {})); dit('écrit',len(l)//3,'triangles')
    if GENRE in('navire','remparts','troncs'): dit('FINI',NOM); sys.exit()
    # l'ombre et le contact au sol, vus d'aplomb
    bpy.data.objects.remove(sol); cap=capteur(sc,30); B.visible_camera=False; c=bpy.data.cameras.new('h'); c.type='ORTHO'; c.ortho_scale=26 if GENRE=='batiment' else 12; co=bpy.data.objects.new('h',c); sc.collection.objects.link(co); co.location=(3 if GENRE=='batiment' else 1.5,0,60); sc.camera=co; sc.render.resolution_x=sc.render.resolution_y=512; sc.cycles.samples=32; sc.cycles.use_denoising=True; sc.render.filepath=f'{D}/{NOM}-ombre.png'; bpy.ops.render.render(write_still=True); dit('FINI',NOM)
