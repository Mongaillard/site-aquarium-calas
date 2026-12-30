# morts_outils.py : la boîte à outils des bâtiments des Morts-vivants (pierre noircie et moussue, ogives, pinacles, ardoises crevées, grands os,
# statues de squelettes, bannières en lambeaux, fer rouillé, feu vert), d'après l'image de référence de l'auteur (morts-vivants-consignes.md).
# Mêmes conventions que batis.py : sol à z=0, façade vers -Y, 13 pixels monde par unité ; chaque outil rend une liste d'objets.
#   python morts_outils.py os   refait les os et les statues, allégés pour les bâtiments (perso/os-bat.npz, une fois pour toutes)
from boreens_outils import *
from boreens_outils import _bruit,_fil,_calc,_arete,_haut,_poudre,_bloc,_repere,_net
from boreens_bat import enclume_b,meule_b,outils_b,tabouret
ICI=os.path.dirname(os.path.abspath(__file__)); OS_BAT=f'{ICI}/../perso/os-bat.npz'; ATTRS=('creux','creux2','dent','peau','fente')
# ======== les os, une fois pour toutes
def _rep(u,n): u=u/np.linalg.norm(u); n=n-u*(n@u); n=n/np.linalg.norm(n); return np.stack([u,n,np.cross(u,n)],1)
def _pli(a,b,l1,l2,pole):
    """le coude (ou le genou) entre a et b, plié du côté de pole"""
    d=b-a; D=min(np.linalg.norm(d),(l1+l2)*.999); u=d/np.linalg.norm(d); x=(l1*l1-l2*l2+D*D)/(2*D); h=math.sqrt(max(1e-6,l1*l1-x*x)); p=np.array(pole,float); p=p-u*(p@u); return a+u*x+p/np.linalg.norm(p)*h,a+u*D
def refait_os():
    import morts as MO; D=MO.lit_os(); B=MO.anatomie_os()['B']; R={}
    def allege(P,F,at,n,nom):
        me=bpy.data.meshes.new('q'); me.from_pydata(P.tolist(),[],F.tolist()); [me.attributes.new(k,'FLOAT','POINT').data.foreach_set('value',np.asarray(v,'f4')) for k,v in at.items()]; o=bpy.data.objects.new('q',me); bpy.context.collection.objects.link(o); m=o.modifiers.new('d','DECIMATE'); m.ratio=min(1,n/len(F))
        e=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); e.calc_loop_triangles(); v=np.empty(3*len(e.vertices),'f4'); e.vertices.foreach_get('co',v); f=np.empty(3*len(e.loop_triangles),'i4'); e.loop_triangles.foreach_get('vertices',f); R[nom+'|P']=v.reshape(-1,3); R[nom+'|F']=f.reshape(-1,3)
        for k in at: q=np.empty(len(e.vertices),'f4'); e.attributes[k].data.foreach_get('value',q); R[f'{nom}|{k}']=q
        bpy.data.objects.remove(o); print(nom,len(R[nom+'|F']),flush=True)
    lit=lambda n:(D[n+'|P'].astype(float),D[n+'|F'],{k:(D[f'{n}|{k}'] if f'{n}|{k}' in D else np.zeros(len(D[n+'|P']))) for k in ATTRS})
    def range_(P,axe=None):   # recentré ; un os long : couché le long de Z, de 0 à 1
        if axe is None: return P-(P.min(0)+P.max(0))/2
        c=P.mean(0); w,v=np.linalg.eigh(np.cov((P-c).T)); u=v[:,-1]; u=u*np.sign(u[2]); T=_rep(u,v[:,-2]); q=(P-c)@T; q=q[:,(1,2,0)]; q[:,2]-=q[:,2].min(); return q/np.ptp(q[:,2])
    for n,k in(('crane_nu',9000),): P,F,a=lit(n); allege(range_(P),F,a,k,'crane'); allege(range_(P),F,a,1400,'crane_p')
    for n,k in(('femur',1500),('humerus',1200),('jambe',2200),('avant_bras',1800)): P,F,a=lit(n); allege(range_(P,1),F,a,k,n)
    for n,k in(('cage',9000),('bassin',3500)): P,F,a=lit(n); allege(range_(P),F,a,k,n)
    J=lambda n:np.array(B[n][0],float)
    def pose(nom,mains,poles,pieds,incline=14,n=26000,basse=0.):
        Ps=[];Fs=[];As={k:[] for k in ATTRS}; k0=0; T_={}
        for c,s in(('l',1),('r',-1)):
            for (a,b,e),but,pole in((('upperarm_','lowerarm_','hand_'),mains[c],poles[0]),(('thigh_','calf_','foot_'),pieds[c],poles[1])):
                S_,E_,W_=J(a+c),J(b+c),J(e+c); S2=S_+np.array((0,0,-basse)); N_,W2=_pli(S2,np.array(but,float),np.linalg.norm(E_-S_),np.linalg.norm(W_-E_),np.array(pole)*np.array((s,1,1))); n0=np.cross(E_-S_,W_-E_); n1=np.cross(N_-S2,W2-N_); R1=_rep(N_-S2,n1)@_rep(E_-S_,n0).T; R2=_rep(W2-N_,n1)@_rep(W_-E_,n0).T
                T_[a+c]=(R1,S_,S2); T_[b+c]=(R2,E_,N_); T_[e+c]=(R2 if a[0]=='u' else np.eye(3),W_,W2)
        def bouge(P,os_n):
            c=os_n[-1:] or '-'
            if os_n in T_: R1,a,b=T_[os_n]
            elif c in 'lr' and os_n.split('_')[0] in('index','middle','ring','pinky','thumb'): R1,a,b=T_['hand_'+c]
            elif os_n.startswith('ball'): R1,a,b=T_['foot_'+c]
            elif os_n=='head': t=incline*pi/180; R1=np.array([[1,0,0],[0,cos(t),-sin(t)],[0,sin(t),cos(t)]]); a=J('head'); b=a-np.array((0,0,basse))
            else: return P-np.array((0,0,basse))
            return (P-a)@R1.T+b
        for q in [n_+d for n_ in MO.MEMBRES for d in('','_d')]+list(MO.TRONC)+['tendons','crane_nu']:
            P,F,a=lit(q); Ps.append(bouge(P,str(D[q+'|os']))); Fs.append(F+k0); k0+=len(P); [As[k].append(a[k]) for k in ATTRS]
        P=np.concatenate(Ps); P[:,2]-=P[:,2].min(); allege(P,np.concatenate(Fs),{k:np.concatenate(v) for k,v in As.items()},n,nom)
    droit={'l':(.095,.02,.085),'r':(-.095,.02,.085)}
    pose('croise',{'l':(-.075,-.165,1.335),'r':(.085,-.185,1.285)},((1,.15,-.8),(.3,-1,0)),droit)
    pose('prie',{'l':(.030,-.215,1.215),'r':(-.030,-.215,1.215)},((1,.3,-.9),(.3,-1,0)),droit,20)
    pose('pend',{'l':(.21,-.075,.90),'r':(-.20,-.10,.905)},((.7,1,-.2),(.3,-1,0)),{'l':(.10,.0,.085),'r':(-.115,-.05,.085)},24)
    pose('assis',{'l':(.20,-.36,.545),'r':(-.17,-.33,.50)},((1,.4,-.6),(.35,-1,.9)),{'l':(.17,-.47,.085),'r':(-.15,-.40,.085)},30,basse=.60)
    np.savez_compressed(OS_BAT+'.tmp.npz',**R); os.replace(OS_BAT+'.tmp.npz',OS_BAT)
_OS={}
def _mesh_os(nom,mat):
    if 'D' not in _OS: d=np.load(OS_BAT); _OS['D']={k:d[k] for k in d.files}
    try:   # (remparts.py vide les modèles entre deux pièces, et en repeint)
        me=_OS[(nom,mat.name)]
        if me.materials[0]==mat: return me
    except(KeyError,ReferenceError,IndexError): pass
    D=_OS['D']; P,F=D[nom+'|P'],D[nom+'|F']; me=bpy.data.meshes.new(nom); me.vertices.add(len(P)); me.vertices.foreach_set('co',P.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,3)); me.polygons.foreach_set('loop_total',np.full(len(F),3)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
    for k in ATTRS: me.attributes.new(k,'FLOAT','POINT').data.foreach_set('value',D[f'{nom}|{k}'])
    me.materials.append(mat); me.use_fake_user=True; _OS[(nom,mat.name)]=me; return me
def _pose_os(nom,mat=None): o=bpy.data.objects.new('os_'+nom,_mesh_os(nom,mat or X.os)); bpy.context.collection.objects.link(o); return o
def crane_b(p,h,a=0.,pen=0.,roule=0.,mat=None,petit=False):
    """un crâne de hauteur h, qui regarde -Y tourné de a ; pen : il baisse la tête ; roule : couché sur le côté"""
    o=_pose_os('crane_p' if petit else 'crane',mat); o.matrix_basis=M.Translation(V(p))@M.Rotation(a,4,'Z')@M.Rotation(roule,4,'Y')@M.Rotation(pen,4,'X')@M.Scale(h/.235,4); return [o]
def os_long(a,b,gros=1.,genre='femur',tour_=0.,mat=None):
    """un os long de a à b ; gros : son épaisseur (1 : celle d'un vrai)"""
    a,c,u,w,n=_repere(a,b); l=(c-a).length; o=_pose_os(genre,mat); R=M((w,n,u)).transposed().to_4x4(); o.matrix_basis=M.Translation(a)@R@M.Rotation(tour_,4,'Z')@M.Diagonal((l*gros,l*gros,l,1)); return [o]
def gisant(p,h,a=0.,pose='croise',mat=None):
    """un squelette sculpté, debout (croise, prie, pend) ou affalé (assis) ; h : la taille qu'il aurait debout"""
    o=_pose_os(pose,mat); o.matrix_basis=M.Translation(V(p))@M.Rotation(a,4,'Z')@M.Scale(h/1.75,4); return [o]
def tas_cranes(p,r=.5,n=9,h=.36,g=0):
    """un tas de crânes et d'os au pied d'un mur"""
    q=np.random.default_rng(900+g); O=[]
    for i in range(n):
        e=r*math.sqrt(i/n); t=i*2.4+q.uniform(-.3,.3); k=h*q.uniform(.78,1.15); O+=crane_b((p[0]+e*cos(t),p[1]+e*sin(t)*.8,p[2]+k*.40+(r*.72-e)*.62*(i<n*.45)),k,float(q.uniform(-1.1,1.1)),float(q.uniform(-.2,.4)),float(q.normal()*.35),petit=k<.45)
    for i in range(n//2): t=q.uniform(0,tau); c=V(p)+V((r*1.15*cos(t),r*.95*sin(t),.05)); d=V((cos(t+1.2),sin(t+1.2),.10))*h*.8; O+=os_long(c-d,c+d,1.2,('femur','humerus')[i%2],q.uniform(0,6))
    return O
def cote(a,b,fleche,r=.12,dir_=(0,0,1),noeuds=(),fer=(),mat=None,pointe=.35,n=34):
    """un grand arc d'os (une côte de géant) de a à b, bombé de `fleche` vers dir_ ; noeuds : les renflements ; fer : les colliers de fer rouillé"""
    a,b=V(a),V(b); d=V(dir_); f0=U(0,9); P=[a.lerp(b,t)+d*(fleche*(1-abs(2*t-1)**2.3)) for t in np.linspace(0,1,n)]
    def ray(s): return r*((1-s)+pointe*s)*(1+.09*sin(s*13+f0)+.06*sin(s*29+f0*2)+.035*sin(s*61))*(1+.55*max(0,1-s/.05)+.30*max(0,1-(1-s)/.05))+sum(r*.38*math.exp(-((s-k)/.022)**2) for k in noeuds)
    O=[tube('cote',P,ray,mat or X.os,res=5)]; u=(P[1]-P[0]).normalized(); w=u.cross(d).normalized()
    if r>.09: O+=[tube('condyle',[P[0]-u*r*.5+w*r*.62*k,P[0]+u*r*.35+w*r*.55*k,P[0]+u*r*1.3+w*r*.25*k],lambda q:r*(.98-.45*q),mat or X.os,res=4) for k in(-1,1)]
    for k in fer: i=min(n-2,int(k*(n-1))); u=(P[i+1]-P[i]).normalized(); O.append(tube('collier',[P[i]-u*r*.45,P[i]+u*r*.45],ray(k)*1.13,X.rouille,res=4))
    return O
# ======== les matières
def m_ardoise(nom,c,val=.42):
    """ardoise bleue : chaque plaque a sa teinte, feuilletée, éraflée, moussue par endroits (couleur du camp)"""
    m,t,p=nt(nom); f=lambda k:tuple(min(1,x*k) for x in c); r=ile(t); n1=_bruit(t,_fil(t,(1.6,5.,5.)),1.,6,.62,.3); n2=_bruit(t,_fil(t,(5.,1.2,5.)),2.4,4,.6); k=ramp(t,n1,[(.28,f(.45)),(.48,c),(.68,(c[0]*2.3+.012,c[1]*1.7+.010,c[2]*1.35))])
    h=t.nodes.new('ShaderNodeHueSaturation'); L(t,k,h.inputs['Color']); L(t,plage(t,r,0,1,1-val,1+val),h.inputs['Value']); k=h.outputs[0]; k=mixc(t,_calc(t,'MULTIPLY',_arete(t,.030),plage(t,n2,.35,.62,.25,.85)),k,(c[0]*3.2+.05,c[1]*2.4+.06,min(1,c[2]*1.7+.08)))
    k=mixc(t,plage(t,bruit(t,1.5,6).outputs[0],.60,.70,0,.55),k,(.060,.080,.045)); L(t,creuse(t,k,.20,.8,f(.12)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.62; p.inputs['Specular IOR Level'].default_value=.35; bosse(t,p,_calc(t,'ADD',_calc(t,'MULTIPLY',n1,.6),_calc(t,'MULTIPLY',n2,.4)),.8,.030); return m
def matieres_mor():
    if getattr(X,'mort',False): return X
    from morts_matieres import os_,rouille_,feu_,halo_
    matieres_bor(); X.mort=True; X.boreal=False
    X.noire=m_roc_gris('noirem',(.122,.113,.106),.34,.50); X.noire2=m_roc_gris('noirem2',(.170,.158,.146),.20,.35); X.grise=m_roc_gris('grisem',(.262,.244,.205),.28,.62); X.taillee=m_roc_gris('tailleem',(.350,.325,.272),.16,.42); X.dalle=m_roc_gris('dallem',(.275,.258,.222),.30,.55); X.roche=m_roc_gris('rochem',(.205,.194,.172),.18,.55)
    X.moellon=X.grise; X.mur=X.mur2=X.grise; X.pave=X.pave2=X.dalle; X.joint=m_uni('jointm',(.046,.042,.036),.95); X.ardoise=m_ardoise('ardoisem',(.024,.068,.225),.55); X.drap=m_etoffe('drapm',(.011,.050,.270)); X.bleui=X.drap
    X.os=os_('osbat',(.420,.340,.235)); X.os2=os_('osbat2',(.310,.262,.200),1.3); X.rouille=rouille_('rouillebat',(.13,.105,.085)); X.fer=X.ferbrut=X.rouille; X.ferclair=m_uni('ferclairm',(.26,.225,.195),.42,1,.45,7)
    X.mortbois=m_vieux('mortboism',(.150,.112,.080),.30,.5,0,.35); X.brun=X.poutre=X.mortbois; X.planche=m_vieux('planchem',(.112,.078,.056),.36,.45); X.boisc2=m_vieux('boisc2m',(.175,.120,.080),.30,.5); X.tronc=X.pieu=X.mortbois; X.ronce=m_uni('roncem',(.115,.080,.052),.9,0,.40,9)
    X.terrem=m_uni('terrem',(.098,.086,.058),.95,0,.42,2.6); X.gel=X.sable=X.terrem; X.brin=X.paille_=clair(F('brinm',(.095,.090,.032),(.165,.160,.060),(.29,.265,.125)),.38); X.vert=X.chene=clair(F('lierrem',(.030,.042,.012),(.070,.092,.026),(.150,.172,.058)),.30)
    m,t,p=nt('vertlueur'); k=ramp(t,bruit(t,2.6,3).outputs[0],[(.30,(.010,.26,.055)),(.50,(.045,.80,.20)),(.72,(.42,1.,.50))]); p.inputs['Base Color'].default_value=(.01,.08,.02,1); L(t,k,p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=1.25; p.inputs['Roughness'].default_value=.4; X.vertl=m; X.ambre=m
    m,t,p=nt('vertfond'); k=ramp(t,bruit(t,1.8,4).outputs[0],[(.32,(.006,.070,.022)),(.55,(.018,.26,.075)),(.78,(.08,.62,.20))]); p.inputs['Base Color'].default_value=(.01,.03,.015,1); L(t,k,p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=.50; X.vertf=m
    X.feu_v=feu_('feu_vb',(.015,.62,.13),(.40,1.,.45),1.25,1.0,.95); X.halo_v=halo_('halo_vb',f=.10,dur=2.4); X.braise_v=m_uni('braisevb',(.05,.7,.2),.6); q=X.braise_v.node_tree.nodes['Principled BSDF']; q.inputs['Emission Color'].default_value=(.30,1.,.42,1); q.inputs['Emission Strength'].default_value=3.2
    X.toile=m_etoffe('toilem',(.30,.262,.20)); X.houille=m_uni('houillem',(.050,.046,.044),.6,0,.4,9)
    for m in {v for v in vars(X).values() if isinstance(v,bpy.types.Material) and v.node_tree and v.node_tree.nodes.get('Principled BSDF')}: veille(m)
    X.fond=X.drap; X.equipe=(X.drap,X.ardoise); return X
# ======== la pierre taillée
def ogive(l,h,k=0.,n=9,pointu=1.):
    """le contour d'une ogive de largeur l et de hauteur h (à la clé) : du pied gauche au pied droit, élargi de k (en unités) vers dehors"""
    l0=l/2; r=l*pointu; t1=math.acos(max(-1,min(1,(r-l0)/r))); mt=r*sin(t1); z=max(.0,h-mt); G_=[(l0-r+(r+k)*cos(t),z+(r+k)*sin(t)) for t in np.linspace(0,math.acos((r-l0)/(r+k)) if k else t1,n)]
    D=[(l0+k,0)]+([] if z<.02 else [(l0+k,z*q) for q in np.linspace(0,1,max(2,int(z/.32)+1))[1:-1]])+G_; return [(-x,y) for x,y in D[:-1]]+[(0,D[-1][1])]+[(x,y) for x,y in D[:-1][::-1]]
def _iso(P,pas):
    """le même contour, à pas réguliers"""
    P=np.array(P,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=max(2,round(d[-1]/pas)); s=np.linspace(0,d[-1],n+1); return np.stack([np.interp(s,d,P[:,k]) for k in range(P.shape[1])],1)
def voussoirs(P,ep,av,mat=None,pas=.24,y=0.,joint=.014,grain=.014,g=None):
    """des claveaux le long d'une ligne du plan (x,z) : ep vers dehors (à gauche de la marche), av en saillie vers -Y"""
    r=hasard(); Q=_iso(P,pas); t=np.gradient(Q,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); n=np.stack([-t[:,1],t[:,0]],1); bm=bmesh.new()
    for i in range(len(Q)-1):
        a,b=Q[i]+t[i]*joint,Q[i+1]-t[i+1]*joint; e=ep*float(r.uniform(.90,1.10)); v_=av*float(r.uniform(.88,1.10)); C=[(a,0),(b,0),(b+n[i+1]*e,0),(a+n[i]*e,0)]; vs=[bm.verts.new((c[0]+float(r.normal())*grain*.5,yy+float(r.normal())*grain*.4,c[1]+float(r.normal())*grain*.5)) for yy in(y,y-v_) for c,_ in C]
        for f in((0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)): bm.faces.new([vs[j] for j in f])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bmesh.ops.bevel(bm,geom=bm.edges[:],offset=min(.022,ep*.14,av*.3),segments=2,affect='EDGES',profile=.6); me=bpy.data.meshes.new('vouss'); bm.to_mesh(me); bm.free(); me.materials.append(mat or X.taillee); o=bpy.data.objects.new('vouss',me); bpy.context.collection.objects.link(o); return [o]
def _plaque(P,y,mat): return [objet('plaq',[(x,y,z) for x,z in P],[tuple(range(len(P)))],mat,False)]
def baie(l=.34,h=.95,lum=True,men=True,ep=.11,av=.12,mat=None,appui=True,p=(0,0,0),a=0.):
    """une fenêtre en ogive : le fond vert, un encadrement de claveaux, un meneau, une rose, un appui (milieu du bas en 0, contre y=0)"""
    O=_plaque(ogive(l,h),-.015,X.vertl if lum else X.noir)+voussoirs(ogive(l,h),ep,av,mat,max(.15,l*.42)); m=mat or X.taillee
    if men and l>.30: z=h-l*.62; O+=[boite('men',-.022,.022,-.055,-.01,0,z,m,.006)]+[tube('rem',[(s*l*.25+l*.25*cos(t),-.035,z-l*.02+l*.25*sin(t)) for t in np.linspace(0,pi,9)],.022,m,res=1) for s in(-1,1)]+[anneau_v(0,z+l*.30,l*.13,.020,m)]
    if h>1.1: O+=[boite('trv',-l/2,l/2,-.050,-.01,h*.42,h*.42+.045,m,.006)]
    if appui: O+=blocs('appui',[((0,-av*.55,-.06),(l/2+ep*1.05,av*.62,.065),0)],m,.4,.05)
    return ici(O,p,a)
def anneau_v(x,z,r,e,mat,y=-.035): return tube('ann',[(x+r*cos(tau*i/14),y,z+r*sin(tau*i/14)) for i in range(14)],e,mat,True,1)
def portail_(l=1.1,h=2.2,ordres=2,fond='vert',vantaux_=False,mat=None,p=(0,0,0),a=0.,ep=.20):
    """une porte en ogive à plusieurs rouleaux de claveaux ; fond : 'vert' (la lueur du dedans) ou 'noir' ; vantaux_ : deux battants de bois ferrés"""
    O=_plaque(ogive(l,h),-.01,X.vertf if fond=='vert' else X.noir)
    for k in range(ordres): e=ep*k; O+=voussoirs(ogive(l+2*e,h+e*1.02),ep*.94,.16+.13*k if False else .34-.13*k,mat,.27)
    if vantaux_:
        zt=lambda x:np.interp(abs(x),[q[0] for q in ogive(l,h)[len(ogive(l,h))//2:]],[q[1] for q in ogive(l,h)[len(ogive(l,h))//2:]]); O+=bardage(-l/2+.01,l/2-.01,.02,h,-.05,.17,X.planche,.06,haut_=lambda x:float(zt(min(l/2-.02,abs(x)+.05)))-.02)+[boite('fente',-.014,.014,-.098,0,.02,h*.95,X.noir,0)]
        for s in(-1,1): O+=madriers('penture',[((s*.05,-.095,h*z),(s*(l/2-.03),-.095,h*z),.020,.070,(0,0,1)) for z in(.16,.52)],X.rouille,.008,.002)+spheres([(s*x*l/2,-.112,h*z) for x in(.25,.55,.85) for z in(.16,.52)],.022,X.rouille)+[tube('anneau',[(s*.12+.055*cos(tau*i/12),-.13,h*.40+.065*sin(tau*i/12)) for i in range(12)],.015,X.rouille,True,2)]
    return ici(O,p,a)
def corniche(x0,x1,y0,y1,z,h=.16,s=.10,mat=None,pas=.52):
    """un cordon de pierres taillées qui fait le tour d'un corps"""
    r=hasard(); B=[]
    for (ax,ay),(bx,by),an in(((x0-s,y0-s/2),(x1+s,y0-s/2),0),((x1+s/2,y0-s),(x1+s/2,y1+s),G),((x1+s,y1+s/2),(x0-s,y1+s/2),0),((x0-s/2,y1+s),(x0-s/2,y0-s),G)):
        l=math.hypot(bx-ax,by-ay); n=max(1,round(l/pas))
        for i in range(n): t=(i+.5)/n; B.append(((ax+(bx-ax)*t,ay+(by-ay)*t,z+h/2+float(r.normal())*.006),(l/n/2-.006,s*.95,h/2),an))
    return blocs('corniche',B,mat or X.taillee,.34,.05,3,.006)
def creneaux_m(a,b,z,mat=None,l=.40,vide_=.30,e=.18,h=.46,manque=.10,chap=True):
    """des merlons, dont il manque un ou deux ; chacun sa petite pierre de chapeau"""
    r=hasard(); a,b=V((*a,0)),V((*b,0)); d=b-a; L_=d.length; u=d.normalized(); an=math.atan2(u.y,u.x); n=max(1,int((L_+vide_)/(l+vide_))); s=(L_-n*l)/max(1,n-1) if n>1 else 0; B=[];C=[]
    for i in range(n):
        c=a+u*(l/2+i*(l+s)) if n>1 else a+d/2; f=1. if r.uniform()>manque else float(r.uniform(.25,.55)); B.append(((c.x,c.y,z+h*f/2),(l/2,e,h*f/2),an))
        if chap and f==1: C.append(((c.x,c.y,z+h+.045),(l/2+.045,e+.045,.05),an))
    return blocs('merlon',B,mat or X.moellon,.24,.09)+blocs('chapeau',C,X.noire2 if mat in(X.noire,X.noire2) else X.taillee,.4,.05)
def fleche_m(p,l,h,mat=None,crochets=True,fer=True,n=8,g=0):
    """une flèche de pierre très pointue, hérissée de crochets sur ses arêtes, une aiguille de fer au bout"""
    p=V(p); m=mat or X.noire2; r=l/2; R_=[r*1.16,r*1.18,r*.96,r*.60,r*.24,.022]; Z_=[0,h*.05,h*.09,h*.38,h*.74,h]; o=[]; vs=[];fs=[]
    for q,z in zip(R_,Z_): vs+=[(q*cos(pi/n+tau*i/n)*1.06,q*sin(pi/n+tau*i/n)*1.06,z) for i in range(n)]
    fs=[(k*n+i,k*n+(i+1)%n,k*n+n+(i+1)%n,k*n+n+i) for k in range(len(R_)-1) for i in range(n)]+[tuple(range(n))[::-1],tuple(range(len(vs)-n,len(vs)))]; O=[biseaute('fleche',vs,fs,m,.012)]
    if crochets:
        B=[]
        for k in range(1,max(3,int(h/.42))):
            t=.09+.80*k/max(3,int(h/.42)); q=float(np.interp(t*h,Z_,R_))*1.10; B+=[((q*cos(tau*i/4+pi/4),q*sin(tau*i/4+pi/4),t*h),(.045+r*.07,.030+r*.03,.035+r*.05),tau*i/4+pi/4) for i in range(4)]
        O+=blocs('crochet',B,m,.7,.12,2,.004)
    if fer: O+=[rond('aiguille',(0,0,h-.10),[(.040,0),(.044,.10),(.075,.13),(.028,.18),(.020,.24),(.001,.24+h*.16)],X.rouille,8)]
    return ici(O,p)
def pinacle(p,l,h,fl,mat=None,gables=True,clair_=None,lum=False,l2=None):
    """un contrefort-pinacle : pile de pierre, larmier, quatre petits gâbles, flèche ; h : la pile, fl : la flèche"""
    m=mat or X.noire; O=pile_pierre((0,0,0),l,h,l2 or l*1.12,.36,False,m)+corniche(-l/2,l/2,-l/2,l/2,h-.02,.13,.075,clair_ or X.noire2,l)
    if gables: O+=[x for k in range(4) for x in ici([biseaute('gable',[(-l*.44,y,h+.10) for y in(-l/2-.03,-l/2+.12)]+[(l*.44,y,h+.10) for y in(-l/2-.03,-l/2+.12)]+[(0,y,h+.10+l*.95) for y in(-l/2-.03,-l/2+.12)],[(0,2,4),(5,3,1),(0,1,3,2),(2,3,5,4),(4,5,1,0)],clair_ or X.noire2,.014)]+(baie(l*.24,l*.42,True,False,.03,.03,clair_ or X.noire2,False,(0,-l/2-.035,h+.16)) if lum else []),(0,0,0),k*G)]
    return ici(O+fleche_m((0,0,h+.10),l*.86,fl,clair_ or X.noire2),p)
def rampant(x0,x1,z,h,y,ep=.20,av=.26,mat=None,pas=.34,clef=True):
    """les pierres de rive d'un pignon, du pied au faîte, qui dépassent du toit"""
    c=(x0+x1)/2; O=voussoirs([(x0,z),(c,z+h)],ep,av,mat,pas,y)+voussoirs([(c,z+h),(x1,z)],ep,av,mat,pas,y)
    if clef: O+=blocs('clef',[((c,y-av/2,z+h+ep*.55),(ep*.95,av*.62,ep*.80),0)],mat or X.taillee,.4,.06)
    return O
def au_dos(g,f):
    """ce qu'on ne voit qu'en tournant autour (vue à 360°) : f, bâti avec son propre hasard, pour que le reste du bâtiment garde le sien et l'image classique ne bouge pas"""
    import pieces; r=pieces.rng; pieces.rng=np.random.default_rng(9000+g); O=f(); pieces.rng=r; return O
def pignon_m(x0,x1,z,h,y,e=.13,mat=None,rang=.34):
    """le triangle de moellons d'un pignon (face vers -Y)"""
    g=hasard(); c=(x0+x1)/2; w=(x1-x0)/2; B=[]; q=z; j=0
    while q<z+h-.10:
        k=min(rang*float(g.uniform(.85,1.15)),z+h-q); d=w*(1-(q+k*.62-z)/h); x=c-d-.10*(j%2)
        while x<c+d-.04: l=.50*float(g.uniform(.65,1.3)); a,b=max(x,c-d),min(x+l,c+d); x+=l; b-a>.08 and B.append((((a+b)/2,y+e*.4+float(g.uniform(-.012,.02)),q+k/2),((b-a)/2-.004,e,k/2-.002),0))
        q+=k; j+=1
    return blocs('moellons',B,mat or X.moellon,.26,.12)+[objet('coeur',[(x0+.05,y+e*.6,z),(x1-.05,y+e*.6,z),(c,y+e*.6,z+h-.06)],[(0,1,2)],X.joint,False)]
def mur_perce(x0,x1,z0,haut,trous,y=0.,e=.17,l=.50,rang=.34,mat=None,marge=.05):
    """un mur du plan (x,z) troué d'arcades : haut(x), le dessus du mur ; trous : (centre, pied, contour d'ogive) ; les claveaux viennent couvrir le bord mordu"""
    g=hasard(); B=[]; T_=[(c,z,np.array(P)) for c,z,P in trous]; zm=max(haut(x) for x in np.linspace(x0,x1,41)); z=z0; j=0
    def dedans(x,zz):
        for c,zb,P in T_:
            u=abs(x-c); D=P[len(P)//2:]; h=float(np.interp(u,D[:,0],D[:,1])) if u<=D[:,0].max() else -9
            if zz<zb+h+marge: return True
        return False
    while z<zm-.05:
        k=rang*float(g.uniform(.85,1.15)); x=x0-.25*(j%2)
        while x<x1-.03:
            w=l*float(g.uniform(.62,1.32)); a,b=max(x,x0),min(x+w,x1); x+=w; m=(a+b)/2
            if b-a<.09 or dedans(m,z+k*.5) or z+k*.45>haut(m): continue
            t=min(z+k,haut(m)+.04); B.append(((m,y+float(g.uniform(-.015,.02)),(z+t)/2),((b-a)/2-.004,e,(t-z)/2-.002),0))
        z+=k; j+=1
    return blocs('moellons',B,mat or X.moellon,.26,.12)
def voile_m(p,a,pente,l,h,g=0):
    """un pan d'étoffe bleue jeté sur un toit : p, son bord haut ; a : le côté (G pour +X) ; pente : l'angle du toit"""
    return ici(penche(banniere_m(l,h,False,g,2,.05),(0,0,0),'X',-(pi/2-pente)),p,a)
def fut_pierre(r0,r1,h,z0=0.,rang=.36,l=.50,mat=None,e=.15,galbe=1.):
    """une tour ronde de moellons, qui s'affine de r0 à r1"""
    g=hasard(); B=[]; z=0; j=0
    while z<h-.05:
        k=min(h-z,rang*float(g.uniform(.84,1.18))); k=h-z if h-z-k<rang*.45 else k; r=r0+(r1-r0)*((z+k/2)/h)**galbe; n=max(7,round(tau*r/l)); w=g.uniform(.72,1.28,n); w=w/w.sum()*tau; a=.5*(j%2)*tau/n+float(g.uniform(-.1,.1))
        for q in w: t=a+q/2; a+=q; B.append((((r-e*.6+float(g.uniform(-.018,.022)))*cos(t),(r-e*.6+float(g.uniform(-.018,.022)))*sin(t),z0+z+k/2),(e,r*q/2-.005,k/2-.003),t))
        z+=k; j+=1
    return blocs('moellons',B,mat or X.moellon,.28,.11)+[cyl('coeur',(0,0,z0),r0-e*.9,r1-e*.9,h-.05,X.joint,24)]
def colonne_m(p,h,r=.16,mat=None,os_v=False):
    """une colonne fendue et rongée ; os_v : un fagot d'os longs à la place du fût"""
    m=mat or X.taillee; g=U(0,9); O=blocs('base',[((0,0,.07),(r*1.65,r*1.65,.075),0),((0,0,h-.07),(r*1.70,r*1.70,.075),0)],m,.3,.05)+[rond('tore',(0,0,.13),[(r*1.45,0),(r*1.50,.05),(r*1.18,.10),(r*1.05,.13)],m,16),rond('chap',(0,0,h-.34),[(r*1.0,0),(r*1.12,.05),(r*1.02,.09),(r*1.35,.17),(r*1.60,.21)],m,16)]
    if os_v: O+=[x for i in range(3) for x in os_long((r*.55*cos(tau*i/3+.5),r*.55*sin(tau*i/3+.5),.18),(r*.55*cos(tau*i/3+.9),r*.55*sin(tau*i/3+.9),h-.22),1.7,('femur','jambe','femur')[i],i*2.)]+[tube('collier',[(r*1.05*cos(tau*i/12),r*1.05*sin(tau*i/12),h*k) for i in range(12)],.026,X.rouille,True,1) for k in(.36,.68)]
    else: O.append(rond('fut',(0,0,.24),[(r*(1.02-.10*t)*(1+.018*sin(t*31+g)),(h-.56)*t) for t in np.linspace(0,1,9)],m,16))
    return ici(O,p)
# ======== les toits d'ardoise
def ardoises(A,B,C,D,trous=(),pas=.30,rang=.36,mat=None,ep=.042,g=0,dessous=True,fond=True):
    """un pan A-B (égout) / D-C (haut) couvert d'ardoises posées une à une, ébréchées, de travers ; trous : (u, v, ru, rv) en parts du pan, là où le toit est crevé (les chevrons se voient)"""
    r=hasard(); A,B,C,D=map(V,(A,B,C,D)); ex=(B-A).normalized(); w=(B-A).length; up=(D-A)-ex*(D-A).dot(ex); H=up.length; up.normalize(); n=ex.cross(up); n=n if n.z>0 else -n; dl=(D-A).dot(ex); dr=(B-C).dot(ex); vs=[];fs=[];fl=[]; k=0; lg=rang*1.55
    def creve(x,y): return min([math.hypot((x-u*w)/ru,(y-v*H)/rv)*(1+.30*perlin.noise(V((x*2.2,y*2.2,g+u*9)))) for u,v,ru,rv in trous] or [9.])
    while k*rang<H-.06:
        y0=k*rang-(.06 if k==0 else 0); x=-pas*float(r.uniform(.1,.9)); xl,xr=dl*max(0,y0)/H,w-dr*max(0,y0)/H; k+=1
        while x<xr:
            l=pas*float(r.uniform(.76,1.26)); a,b=max(x,xl),min(x+l,xr); x+=l; d=creve((a+b)/2,y0+rang*.5)
            if b-a<.07 or d<1: continue
            fou=max(0,1.35-d)/.35; dy=float(r.normal())*(.018+.05*fou)-(.10*fou*float(r.uniform(0,1))); inc=float(r.normal())*(.022+.20*fou); lev=float(r.uniform(.050,.085))+.05*fou*float(r.uniform(0,1)); e=ep*float(r.uniform(.75,1.3)); i0=len(vs); d0=float(r.uniform(3,40)); y1=min(H+.02,y0+lg); m_=(a+b)/2
            q=[(a+.007,y0+dy+float(r.uniform(0,.03))),(b-.007,y0+dy+float(r.uniform(0,.03)))]; c=r.uniform()
            if c<.24: s=float(r.uniform(.25,.5))*(b-a); q=[(a+.007,y0+dy+s*.7),(a+s,y0+dy),q[1]]          # un coin cassé
            elif c<.48: s=float(r.uniform(.25,.5))*(b-a); q=[q[0],(b-s,y0+dy),(b-.007,y0+dy+s*.7)]
            q+=[(b-.010,y1),(a+.010,y1)]
            for s in(0,1):
                for xx,yy in q: t=(yy-y0)/max(.05,y1-y0); xx2=min(max(xx+inc*(yy-y0),dl*max(0,yy)/H),w-dr*max(0,yy)/H); vs.append(A+ex*xx2+up*yy+n*(lev*(1-t)+.012-s*e*(1-.4*t)+inc*.35*(xx-m_))); fl.append((yy+d0,xx,-s*e))
            j_=len(q); fs+=[tuple(i0+j for j in range(j_)),tuple(i0+j_+j for j in range(j_-1,-1,-1))]+[(i0+j,i0+j_+j,i0+j_+(j+1)%j_,i0+(j+1)%j_) for j in range(j_)]
    O=[_bloc('ardoises',vs,fs,fl,[mat or X.ardoise])]
    if trous:   # le grenier se voit : liteaux cassés, chevrons, fond sombre
        nb=max(2,round(w/.44)); O+=madriers('chevron',[(A+ex*(w*(i+.5)/nb)+up*.02-n*.13,A+ex*(w*(i+.5)/nb)+up*(H-.04)-n*.13,.10,.12,tuple(n)) for i in range(nb) if dl*.98<w*(i+.5)/nb<w-dr*.98 or dl==dr==0],X.mortbois,.014)+madriers('liteau',[(A+ex*(dl*y/H+.03)+up*y-n*.05,A+ex*(w-dr*y/H-.03)+up*y-n*.05,.055,.035,tuple(n)) for y in np.arange(.18,H-.1,.34)],X.mortbois,.006)
        if fond: O.append(objet('sousn',[A-n*.62+up*.10,B-n*.62+up*.10,C-n*.62-up*.1,D-n*.62-up*.1],[(0,1,2,3)],X.creux,False))
    elif dessous: O.append(objet('sous',[A-n*.03,B-n*.03,C-n*.03,D-n*.03],[(0,1,2,3)],X.creux,False))
    return O
def crete_fer(a,b,z,h=.34,pas=.30):
    """la crête de fer forgé du faîte, ou d'un parapet : une lisse et des pointes, quelques-unes tordues"""
    r=hasard(); a,b=V((*a,z)),V((*b,z)); d=b-a; n=max(2,round(d.length/pas)); O=[tube('lisse',[a+Z*h*.34,b+Z*h*.34],.022,X.rouille,res=1)]
    for i in range(n+1):
        if r.uniform()<.08: continue
        p=a.lerp(b,i/n); q=V((float(r.normal())*.05,float(r.normal())*.05,0))*(2.2 if r.uniform()<.16 else .5); k=h*float(r.uniform(.85,1.12))*(1.35 if i%4==0 else 1); O.append(tube('pointe',[p-Z*.04,p+Z*k*.55+q*.4,p+Z*k+q],lambda s:.020*(1-s)**.55+.004+(.020 if .52<s<.72 else 0),X.rouille,res=1))
    return O
def urne(p,s=1.): return ici([rond('urne',(0,0,0),[(.20,0),(.20,.07),(.09,.11),(.08,.17),(.17,.27),(.205,.38),(.17,.48),(.10,.53),(.13,.56),(.05,.63),(.001,.76)],X.taillee,14)],p,0,s)
def croix_fer(p,h=.7,a=0.):
    e=.032; O=[tube('cx',[(0,0,-.05),(0,0,h)],e,X.rouille,res=2),tube('cx',[(-h*.27,0,h*.62),(h*.27,0,h*.62)],e,X.rouille,res=2),anneau_v(0,h*.62,h*.15,e*.6,X.rouille,0)]+spheres([(0,0,h+.02),(-h*.28,0,h*.62),(h*.28,0,h*.62)],e*1.7,X.rouille); return ici(O,p,a)
# ======== l'étoffe, le fer, le feu
def banniere_m(l,h,barre=True,g=0,trous=3,dec=.10):
    """une longue bannière bleue mangée aux bords, en lambeaux au bas, percée ; accrochée en z=0, contre y=0"""
    r=np.random.default_rng(1300+g*7+int(l*100)); nx,ny=max(8,int(l/.045)),max(20,int(h/.045)); f0=float(r.uniform(0,6)); T_=[(float(r.uniform(.2,.8)),float(r.uniform(.35,.85)),float(r.uniform(.05,.11))) for _ in range(trous)]; k=np.interp(np.arange(nx+1),np.linspace(0,nx,6),r.uniform(0,1,6)); bas=h*(1-.30*k**1.4-.10*r.uniform(0,1,nx+1))-(.10*h*(np.arange(nx+1)%4==0)); vs=[];fs=[]
    for j in range(ny+1):
        for i in range(nx+1):
            x=(i/nx-.5)*l; v=h*j/ny; s=v/h; vs.append((x*(1-.10*s)+.02*sin(s*7+f0),-dec*.55-.035*sin(x*9/l*1.0+s*5+f0)*min(1,s*3)-.03*s,-v))
    def ok(i,j):
        v=h*(j+.5)/ny; u=(i+.5)/nx; b=min(bas[i],bas[i+1]); e=min(u,1-u)*l
        return v<b and e>.030*max(0,math.sin(v*17+f0*3)+.25*math.sin(v*41+u*3))*(v>.15*h) and all(math.hypot((u-a)*l,(v/h-c)*h*.55)>q for a,c,q in T_)
    fs=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx) if ok(i,j)]; o=_net(objet('bannm',vs,fs,X.drap,True)); e=o.modifiers.new('e','SOLIDIFY'); e.thickness=.016; e.offset=0; O=[o]
    if barre: O+=[tube('barre',[(-l*.66,-dec*.5,.035),(l*.66,-dec*.5,.035)],.030,X.rouille,res=2)]+spheres([(s*l*.68,-dec*.5,.035) for s in(-1,1)],.050,X.rouille)+[tube('lien',[(x*l,-dec*.5+.040*cos(t),.035+.040*sin(t)) for t in np.linspace(0,tau,9)],.013,X.corde,res=1) for x in(-.42,-.14,.16,.43)]
    return O
def enseigne_m(p,a=0.,h=1.5,l=.46,g=0):
    """deux piquets rouillés et leur bannière en loques, au bord du chemin"""
    return ici([tube('piq',[(s*(l/2+.08),0,-.02),(s*(l/2+.08)+.02,0,h+.10)],.030,X.rouille,res=2) for s in(-1,1)]+[rond('pt',(s*(l/2+.08)+.02,0,h+.08),[(.034,0),(.046,.03),(.02,.07),(.001,.20)],X.rouille,8) for s in(-1,1)]+ici(banniere_m(l,h*.72,True,g,2,.0),(0,0,h-.06)),p,a)
def chaine_m(a,b,mou=.0,l=.11,r=.017,mat=None):
    """une chaîne de fer de a à b ; mou : ce qu'elle pend au milieu"""
    a,b=V(a),V(b); n=max(3,int(((b-a).length+mou)/(l*.72))); P=[a.lerp(b,i/n)-Z*(mou*4*(i/n)*(1-i/n)) for i in range(n+1)]; O=[]
    for i in range(n): c=(P[i]+P[i+1])/2; u=(P[i+1]-P[i]).normalized(); w=u.cross(V((.3,.9,.2))).normalized(); w=u.cross(w) if i%2 else w; O.append(tube('maillon',[c+u*(l*.52*cos(t))+w*(l*.30*sin(t)) for t in np.linspace(0,tau,11)[:-1]],r,mat or X.rouille,True,1))
    return O
def flammes_v(p,h,n=9,g=1,r0=1.):
    """le feu des morts : des langues vertes, sans bord"""
    R=np.random.default_rng(g); O=[]; p=np.array(p,float)
    for i in range(n):
        a=tau*i/n+R.uniform(-.4,.4); k=R.uniform(.55,1.) if i else 1.15; d=h*.24*r0*(i>0); q=[tuple(p+np.array((cos(a)*d*(1-.35*t)+sin(t*5+a*2)*h*.06*t,sin(a)*d*(1-.35*t)+cos(t*4+a)*h*.05*t,-h*.06+h*k*t))) for t in np.linspace(0,1,12)]; O.append(tube('flamme',q,lambda u,k=k:h*.205*k*(max(0,sin(pi*(u*.90+.10)))**.9)*(1-u)**.55+.001,X.feu_v,res=4))
    return O
def feu_m(p,h=.7,force=22,g=1,r0=1.,halo=True): return flammes_v(p,h,9,g,r0)+(ici([rond('halo',(0,0,0),[(max(.001,h*.85*sin(t)),-h*.85*cos(t)) for t in np.linspace(0,pi,16)],X.halo_v,28)],V(p)+Z*h*.4) if halo else [])+(feu_lueur(V(p)+V((0,-.12,h*.55)),force,.12,(.16,1.,.34)) if force else [])
def vasque_m(p,s=1.,lueur=24,pics=True,g=1):
    """une coupe de fer rouillé où brûle le feu vert"""
    O=[rond('vasque',(0,0,0),[(.10,0),(.15,.02),(.30,.12),(.40,.25),(.44,.27),(.44,.31),(.38,.30),(.27,.19)],X.rouille,24)]+spheres([(.30*cos(t)*k,.30*sin(t)*k,.25) for t,k in((.3,.3),(1.4,.8),(2.6,.5),(3.7,.9),(4.8,.4),(5.7,.8))],.075,X.braise_v)
    if pics: O+=[tube('pic',[(.42*cos(t),.42*sin(t),.20),(.50*cos(t),.50*sin(t),.34),(.47*cos(t),.47*sin(t),.52)],lambda q:.024*(1-q)**.7+.004,X.rouille,res=1) for t in np.linspace(0,tau,9)[:-1]]
    return ici(O+feu_m((0,0,.24),.85,lueur*s*s,g,1.05),p,0,s)
# ======== les tombes, les ronces, le sol
def tombe(p,a=0.,h=.85,genre='ronde',pen=.0,l=.50):
    """une pierre tombale : ronde, ogive ou croix ; un peu couchée"""
    if genre=='croix': e=l*.20; O=blocs('tombe',[((0,0,h*.5),(e*.55,.075,h*.5),0),((0,0,h*.70),(l*.42,.070,e*.55),0)],X.taillee,.3,.08)
    else:
        C=ogive(l,h) if genre=='ogive' else [(-l/2,0),(-l/2,h-l/2)]+[(l/2*cos(t),h-l/2+l/2*sin(t)) for t in np.linspace(pi,0,9)[1:-1]]+[(l/2,h-l/2),(l/2,0)]; n=len(C); O=[biseaute('tombe',[(x,y,z) for y in(-.075,.075) for x,z in C],[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],X.taillee,.018)]+[boite('gr',x0,x1,-.084,-.07,z0,z1,X.joint,0) for x0,x1,z0,z1 in((-.022,.022,h*.42,h*.80),(-l*.20,l*.20,h*.64,h*.69))]
    return ici(blocs('pied',[((0,0,.05),(l*.62,.17,.075),0)],X.grise,.4,.10)+ici(penche(O,(0,0,0),'X',pen),(0,0,.08)),p,a)
def cercueil_b(p,a=0.,h=1.6,pen=.16,mat=None,ouvert=False):
    """un cercueil dressé contre un mur (ou couché avec pen=-pi/2)"""
    l=h*.36; C=[(-l*.34,0),(-l*.5,h*.70),(-l*.30,h),(l*.30,h),(l*.5,h*.70),(l*.34,0)]; m=mat or X.taillee; q=lambda k,y:[(x*k,y,h*.5+(z-h*.5)*(1-(1-k)*.45)) for x,z in C]; f=[tuple(range(6)),tuple(range(11,5,-1))]+[(i,i+6,(i+1)%6+6,(i+1)%6) for i in range(6)]
    O=[biseaute('cerc',q(1.,-.13)+q(.94,.13),f,m,.016),biseaute('cercc',q(.90,-.185)+q(1.02,-.125),f,m,.014)]+[boite('cxa',-.030,.030,-.215,-.17,h*.30,h*.86,X.rouille if mat else X.taillee,.008),boite('cxb',-l*.24,l*.24,-.215,-.17,h*.62,h*.62+.065,X.rouille if mat else X.taillee,.008)]; return ici(penche(O,(0,0,0),'X',pen),p,a)
def ronces(p,h=1.2,n=5,g=0,ouv=.55,e=.030):
    """des ronces mortes : tiges tordues qui s'enchevêtrent, épines, rameaux"""
    r=np.random.default_rng(2000+g); O=[]
    def tige(q,d,l,e,k):
        P=[V(q)]; m=max(5,int(l/.09)); d=V(d)
        for i in range(m): d=(d+V((float(r.normal())*.30,float(r.normal())*.30,float(r.normal())*.22+.03))).normalized(); P.append(P[-1]+d*l/m)
        O.append(tube('ronce',P,lambda s:e*(1-s)**.7+.0055,X.ronce,res=1))
        for i in range(2,m,2): w=V(r.normal(size=3)).normalized(); O.append(tube('epine',[P[i],P[i]+w*.05],lambda s:.009*(1-s)+.001,X.ronce,res=0))
        if k: [tige(P[int(m*t)],(d+V((float(r.normal()),float(r.normal()),float(r.uniform(-.2,.7))))).normalized(),l*float(r.uniform(.35,.55)),e*.62,k-1) for t in(.35,.60,.80)]
    for i in range(n): a=tau*i/n+float(r.uniform(-.4,.4)); tige((p[0]+.12*cos(a),p[1]+.12*sin(a),p[2]-.03),(cos(a)*ouv,sin(a)*ouv,1),h*float(r.uniform(.7,1.15)),e*float(r.uniform(.8,1.2)),2 if i%2==0 else 1)
    return O
def racines_mur(l,h,n=4,g=0,e=.036,feuilles=.5,p=(0,0,0),a=0.):
    """des tiges mortes qui grimpent à un mur (plan y=0, face vers -Y), avec ce qui leur reste de feuilles"""
    r=np.random.default_rng(2500+g); O=[]; F_=[]
    def monte(x,z,l_,an,e,k):
        P=[(x,-.05,z)]; m=max(5,int(l_/.10))
        for i in range(m): an+=float(r.normal())*.34; an=min(max(an,-1.2),1.2); x=min(max(x+sin(an)*l_/m,-l/2),l/2); z=min(z+cos(an)*l_/m,h); P.append((x,-.045-.030*abs(sin(i*1.3+g)),z))
        O.append(tube('ronce',P,lambda s:e*(1-s)**.6+.007,X.ronce,res=1)); F_.extend(q for q in P[2:] if r.uniform()<feuilles*.5)
        if k: [monte(*[P[int(m*t)][j] for j in(0,2)],l_*float(r.uniform(.40,.62)),an+float(r.choice((-1,1)))*float(r.uniform(.6,1.1)),e*.62,k-1) for t in(.30,.55,.78)]
    for i in range(n): monte((i+.5)/n*l-l/2+float(r.uniform(-.12,.12)),-.02,h*float(r.uniform(.75,1.2)),float(r.normal())*.25,e*float(r.uniform(.8,1.25)),2)
    if F_ and feuilles: O.append(houppe([(x,y-.03,z) for x,y,z in F_],[float(r.uniform(.07,.14)) for _ in F_],X.vert,.042,2400,.9,.9))
    return ici(O,p,a)
def mousse_(P): return [houppe([(x,y,z)],[s],X.vert,.036,2600,.45,1.) for x,y,z,s in P]
def ossements_sol(P,g=0):
    """au sol : un crâne, un os, une côte, çà et là"""
    r=np.random.default_rng(3000+g); O=[]
    for i,(x,y) in enumerate(P):
        k=i%3
        if k==0: O+=crane_b((x,y,.10),float(r.uniform(.24,.32)),float(r.uniform(-1.2,1.2)),float(r.uniform(.0,.4)),float(r.normal()*.5),petit=True)
        else: t=float(r.uniform(0,tau)); d=V((cos(t),sin(t),0))*float(r.uniform(.20,.32)); O+=os_long(V((x,y,.045))-d,V((x,y,.060))+d,1.25,('femur','humerus')[k-1],float(r.uniform(0,6)))
    return O
def sol_mort(r,g=0,bord_=.80,chemin=lambda x,y:False,n=40): return terre_battue(autour(r,r,.45,g),bord_,X.terrem)+verdure(bord(r*.98,r*.98,n,.84,1.05,chemin,g+3),.10,.24)
def table_b(p,a=0.,l=1.2,la=.55,h=.66): return ici(madriers('table',[((-l/2,y,h),(l/2,y,h),la/3-.01,.07) for y in(-la/3,0,la/3)],X.boisc2,.012)+madriers('pied',[((x*(l/2-.10),y*(la/2-.07),0),(x*(l/2-.10),y*(la/2-.07),h-.03),.09,.09) for x in(-1,1) for y in(-1,1)]+[((-l/2+.1,0,h*.32),(l/2-.1,0,h*.32),.07,.07)],X.mortbois,.012),p,a)
if __name__=='__main__' and sys.argv[1:]==['os']: refait_os()
