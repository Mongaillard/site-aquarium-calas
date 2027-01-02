# golem.py : le colosse des mages. Des blocs de roche taillés à grands éclats, posés le long d'un squelette d'homme massif ;
# la lumière court dans les fissures du dedans ; une tête taillée dans la pierre d'après un vrai crâne ; des cristaux poussent sur son dos.
import bpy,bmesh,os,random; from mages2 import *; from mages2 import _bro,_pts; from mathutils import noise as _B; from tenues import _joint
FIN=bool(os.environ.get('PORTRAIT'))
def pierre_golem(nom='roc',clair=1.):
    """un gneiss bleu nuit : strates, mouchetis de mica, coulures sombres, arêtes éclatées plus pâles, lichen doré sur le dessus"""
    m,t,p=nt(nom); q=(.62 if FIN else 1.)*clair; c=lambda *x:tuple(min(1,v*q) for v in x); g=bruitr(t,2.6,6,rug=.62); s=bruitr(t,7,5,(1,1,5.5),.66); k=ramp(t,g,[(.30,c(.070,.076,.108)),(.50,c(.165,.172,.215)),(.72,c(.300,.300,.335))])
    k=mixc(t,plage(t,s,.44,.66,0,.55),k,c(.085,.088,.125)); k=mixc(t,plage(t,bruitr(t,95,3),.58,.70,0,.55),k,c(.42,.42,.47)); k=mixc(t,plage(t,bruitr(t,70,3),.60,.72,0,.60),k,c(.035,.036,.055)); k=mixc(t,plage(t,bruitr(t,5,4,(3.2,3.2,.5),.6),.55,.72,0,.45),k,c(.050,.052,.075))
    k=usure(t,k,c(.62,.62,.68),.85,.510,.56); k=dessus(t,k,c(.36,.36,.39),.35); L_=t.nodes.new('ShaderNodeMath'); L_.operation='MULTIPLY'; L(t,plage(t,bruitr(t,9,6,rug=.72),.54,.62,0,1),L_.inputs[0]); L(t,plage(t,bruitr(t,2.2,2),.50,.64,0,.80),L_.inputs[1]); k=mixc(t,L_.outputs[0],k,c(.300,.215,.055))
    L(t,creuse(t,k,.07,.85,(.010,.011,.022)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.80; p.inputs['Specular IOR Level'].default_value=.35; relief(t,p,(g,.55,.030),(s,.45,.010),(bruitr(t,34,6,rug=.70),.55,.0060),(bruitr(t,150,3),.40,.0012)); return m
def coeur_roche(nom='ame_g'):
    """entre les blocs : une roche noire, et dans ses fissures la lumière"""
    m,t,p=nt(nom); f=cellules(t,7.5,'DISTANCE_TO_EDGE'); b=bruitr(t,6,4); L(t,ramp(t,b,[(.35,(.010,.012,.022)),(.65,(.035,.038,.060))]),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.75
    v=t.nodes.new('ShaderNodeMath'); v.operation='MULTIPLY'; L(t,plage(t,f,.0,.045,1,0),v.inputs[0]); L(t,plage(t,b,.40,.62,.08,1),v.inputs[1]); L(t,ramp(t,v.outputs[0],[(.0,(0,0,0)),(.45,(.010,.14,.50)),(1.,(.35,.80,1.))]),p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=2.2 if FIN else 3.2; relief(t,p,(b,.6,.02)); return m
def grille_(n):
    """les six faces d'un cube tendues sur une boule : une peau régulière"""
    V_={}; F=[]; u=np.tan(np.linspace(-pi/4,pi/4,n+1))
    def s(p): k=tuple(np.round(p,6)); return V_.setdefault(k,len(V_))
    for ax in range(3):
        for sg in(-1,1):
            G=[[None]*(n+1) for _ in range(n+1)]
            for i in range(n+1):
                for j in range(n+1): q=np.zeros(3); q[ax]=sg; q[(ax+1)%3]=u[i]; q[(ax+2)%3]=u[j]; G[i][j]=s(q/np.linalg.norm(q))
            for i in range(n):
                for j in range(n): f=(G[i][j],G[i+1][j],G[i+1][j+1],G[i][j+1]); F.append(f if sg>0 else f[::-1])
    return np.array(list(V_)),F
_G={}
def roche_(t,g,n=None,carre=1.16,eclats=16,rude=1.,plats=()):
    """un bloc éclaté : l'enveloppe de plans (six faces de travers, des éclats aux coins) dont les arêtes s'usent, puis le grain, les strates et les fissures.
    t : ses côtés ; `plats` : des plans imposés (normale, distance)"""
    t=np.array(t,float); h=t/2; R=np.random.default_rng(g*7919+11); n=n or max(8,int((46 if FIN else 15)*(t.max()/.40)**.45)); D,F=_G[n] if n in _G else _G.setdefault(n,grille_(n))
    N=[np.eye(3)[a]*s+R.normal(0,.085,3) for a in range(3) for s in(-1,1)]+[R.normal(0,1,3) for _ in range(eclats)]; N=np.array([v/np.linalg.norm(v) for v in N]); H=(np.abs(N*h)**carre).sum(1)**(1/carre); H[6:]*=R.uniform(.80,.985,eclats)
    if len(plats): N=np.r_[N,[nzv(a) for a,_ in plats]]; H=np.r_[H,[b for _,b in plats]]
    r=((np.maximum(D@N.T,0)/H)**34).sum(1)**(-1/34); P=D*r[:,None]; e=float(np.cbrt(np.prod(t))); o=R.uniform(-40,40,3); d=np.empty(len(P))
    for i,p in enumerate(P):
        q=p/e*2.1+o; a=_B.fractal(V(q),1.,2.1,6); s=_B.fractal(V((q[0]*1.2,q[1]*1.2,q[2]*5.5)),.9,2.,4); w=_B.voronoi(V(q*.62+.30*a),distance_metric='DISTANCE',exponent=2.5)[0]; k=w[1]-w[0]; d[i]=.030*a+.018*s-.055*max(0.,1-k/.045)**1.4*min(1.,max(0.,.55+1.6*_B.noise(V(q*.9+9))))
    return P+D*(d*e*rude)[:,None],F
def objet_(nom,P,F,mat):
    me=bpy.data.meshes.new(nom); me.from_pydata(P.tolist(),[],F); me.materials.append(mat); o=bpy.data.objects.new(nom,me); bpy.context.scene.collection.objects.link(o); [setattr(f,'use_smooth',True) for f in me.polygons]; me.attributes.new('repos','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array(P,dtype='f4').ravel()); return o
def _repos(o): a=o.data.attributes.get('repos') or o.data.attributes.new('repos','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.array([v.co for v in o.data.vertices],dtype='f4').ravel()); return o
def grave_rune(P,D_,nn,c,r,genre,prof,larg):
    """creuse le signe dans la roche ; rend ses traits posés au fond du sillon"""
    n=nzv(nn); u=nzv(np.cross((0,0,1),n)); v=np.cross(n,u); G=[[((0,-1),(0,1)),((0,.35),(.6,1)),((0,-.1),(.6,.5))],[((-.5,-1),(-.5,1)),((.5,-1),(.5,1)),((-.5,.3),(.5,-.3))],[((0,-1),(0,1)),((-.6,.2),(0,1)),((.6,.2),(0,1))],[((-.5,-.8),(.5,.8)),((.5,-.8),(-.5,.8)),((-.6,0),(.6,0))]][genre%4]
    X_=np.stack([(P-c)@u,(P-c)@v],1)/r; devant=(D_@n)>.35; dm=np.full(len(P),9.)
    for a,b in G: a,b=np.array(a,float),np.array(b,float); l=b-a; k=np.clip(((X_-a)@l)/(l@l),0,1); dm=np.minimum(dm,np.linalg.norm(X_-a-k[:,None]*l,axis=1)*r)
    e=np.where(devant,np.clip(1-dm/larg,0,1)**.7,0); hs=P@n; L_=[]
    for a,b in G:      # chaque trait suit la pierre, au fond de son sillon
        l=[]
        for k in np.linspace(0,1,7): q=np.array(a,float)*(1-k)+np.array(b,float)*k; d=np.linalg.norm(X_-q,axis=1)+9*~devant; w=np.argsort(d)[:4]; l.append(c+(u*q[0]+v*q[1])*r+n*(float(np.median(hs[w]))-c@n-prof*.62))
        L_.append(l)
    return P-n*(prof*e)[:,None],L_,n
def tete_(A,X,c,k):
    """la tête : un crâne d'homme taillé à grands coups de ciseau, arcade lourde et mâchoire carrée"""
    P,W,N=A['P'],A['W'],A['N']; j=N.index('head'); o=peau(A,'tete',lambda C,D:D['head']>.55,X.roc,0,0); o.modifiers.clear(); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0); bm.to_mesh(o.data); bm.free()
    m=o.modifiers.new('v','REMESH'); m.mode='VOXEL'; m.voxel_size=.0052; o=maille(o); m=o.modifiers.new('d','DECIMATE'); m.ratio=.055; o=maille(o)
    Q=_pts(o); lo,hi=Q.min(0),Q.max(0); z=(Q[:,2]-lo[2])/(hi[2]-lo[2]); av=np.clip((Q[:,1].mean()-Q[:,1])/(Q[:,1].mean()-lo[1]),0,1); x=np.abs(Q[:,0])
    Q[:,0]*=1.10+.18*np.exp(-((z-.20)/.16)**2); y_=mesures_tete(A)['yeux']; ob=np.exp(-((x-.034)/.021)**2-((Q[:,2]-y_)/.0135)**2); Q[:,1]+=av*.021*ob; Q[:,1]-=av*(.020*np.exp(-((Q[:,2]-y_-.026)/.012)**2)*np.where(x<.062,1,.3)+.016*np.exp(-((z-.12)/.12)**2)+.012*np.exp(-(x/.013)**2-((Q[:,2]-y_+.030)/.022)**2)+.010*np.exp(-((x-.045)/.018)**2-((Q[:,2]-y_+.028)/.012)**2))      # arcade et menton en avant
    o.data.vertices.foreach_set('co',Q.ravel()); s=o.modifiers.new('s','SUBSURF'); s.subdivision_type='SIMPLE'; s.levels=s.render_levels=1; b=o.modifiers.new('b','BEVEL'); b.width=.0045; b.segments=2; b.limit_method='ANGLE'; b.angle_limit=rad(9); o=maille(o)
    s=o.modifiers.new('s','SUBSURF'); s.subdivision_type='SIMPLE'; s.levels=s.render_levels=2 if FIN else 0; o=maille(o); o.data.calc_loop_triangles(); Q=_pts(o); M_=np.array([v.normal for v in o.data.vertices]); d=np.array([.0050*_B.fractal(V(q*11+3),1.,2.1,5)+.0040*_B.fractal(V((q[0]*14,q[1]*14,q[2]*70)),1.,2.,3)-.0075*max(0.,1-(lambda w:w[1]-w[0])(_B.voronoi(V(q*6.5+.30*_B.noise(V(q*20))))[0])/.040)**1.4 for q in Q]); Q=Q+M_*d[:,None]
    Q=(Q-(lo+hi)/2)*k+np.array(c); o.data.vertices.foreach_set('co',Q.ravel()); o.data.materials.clear(); o.data.materials.append(X.roc); o.vertex_groups.clear(); [setattr(f,'use_smooth',True) for f in o.data.polygons]; return _repos(o),lambda q:(np.array(q)*[1.10,1,1]-(lo+hi)/2)*k+np.array(c)
def cristaux(X,p,n,l,k,g):
    """une grappe de cristaux qui sort de la pierre"""
    from objets3d import cristal_ as eclat; R=random.Random(g); n=nzv(n); u=nzv(np.cross(n,(0,.3,1.))); v=np.cross(n,u); O=[]
    for i in range(k): a=2*pi*i/max(1,k-1)+R.uniform(-.4,.4); q=0 if i==0 else R.uniform(.30,.62); d=nzv(n+q*(cos(a)*u+sin(a)*v)); L_=l*(1. if i==0 else R.uniform(.42,.78)); o=eclat(X,L_,L_*.155,X.cristal); o.data.transform(M.Translation(V(np.array(p)+(cos(a)*u+sin(a)*v)*l*.17*(i>0)-n*l*.10))@V(d).to_track_quat('Z','Y').to_matrix().to_4x4()); O.append(o)
    return _joint('cristaux',O)
def marteau_astral(X,l=1.00):
    """un maillet de roche fretté de bronze gravé, un cristal pris dedans"""
    z=l-.015; P,F=roche_((.40,.27,.29),77,carre=1.10,eclats=12); m=objet_('masse',P+np.array([0,0,z]),F,X.roc); O=[tube('manche',[(0,0,q) for q in np.linspace(-.16,l-.12,10)],.028,X.boisv,res=4),m]
    for s in(-1,1): o=boite('frette',s*.150-.022,s*.150+.022,-.147,.147,l-.172,l+.142,X.or_,.012); O+=[o]+[boule_('clou',(s*.150,cos(b)*.148,z+sin(b)*.156),.013,X.or_,n=2) for b in(0,pi/2,pi,3*pi/2)]
    O+=[revolution('douille',[(.034,l-.215),(.052,l-.200),(.044,l-.180),(.060,l-.150)],X.or_,20),boule_('pommeau',(0,0,-.18),.042,X.or_)]+[boule_('coeur',(0,s*.128,z),.062,X.cristal,(1,.55,1),3) for s in(-1,1)]+[tube('serti',[(.066*cos(a),s*.139,z+.066*sin(a)) for a in np.linspace(0,2*pi,25)[:-1]],.0105,X.or_,ferme=True,res=2) for s in(-1,1)]
    O.append(tube('grip',[(0,0,q) for q in np.linspace(-.10,.20,8)],.033,X.violetc,res=3)); [_repos(maille_(o)) if 0 else None for o in O]; return _joint('epee',O)
def golem(X):
    matieres_mages2(X); X.roc=pierre_golem(); X.ame=coeur_roche(); X.boisv=X.bois; A=anatomie(1.,1.,.2,details=[('torso/measure-shoulder-dist-incr',1.3),('torso/torso-scale-depth-incr',.8),('torso/torso-vshape-incr',1.)]); grossir(A,'head',1.0); [grossir(A,'hand_'+c,1.5) for c in 'lr']; squelette(A); B=A['B']; arm=A['arm']; O=[]; num=[0]
    O.append(peau(A,'ame',lambda C,D:(D['head']<.30)&(D['foot_l']+D['foot_r']+D['ball_l']+D['ball_r']<.4)&(mains_(D)<.5),X.ame,-.012,1))
    def bloc(os_,c,t,rot=None,runes=(),carre=1.16,eclats=16,n=None,plats=(),rude=1.):
        num[0]+=1; P,F=roche_(t,num[0],n,carre,eclats,rude,plats); D_=P/np.linalg.norm(P,axis=1,keepdims=True); T_=[]
        for p,nn,r,g in runes:
            nn=nzv(nn); q=np.array(p)*np.array(t)/2; k=((P-q)-((P-q)@nn)[:,None]*nn); w=(np.linalg.norm(k,axis=1)<r*1.3)&(D_@nn>.2); q=q+nn*(np.median((P[w]-q)@nn) if w.any() else 0); P,s,nn=grave_rune(P,D_,nn,q,r,g,r*.42,r*.40); T_+=[(l,r) for l in s]
        M_=np.array(rot) if rot is not None else np.eye(3); f=lambda q:np.array(q)@M_.T+np.array(c); o=objet_('bloc',f(P),F,X.roc); L_=[o]+[maille(tube('rune',[tuple(f(q)) for q in l],r*.115,X.rune,res=2)) for l,r in T_]
        o=_repos(_joint('bloc',L_) if len(L_)>1 else o); O.append(lie_(o,arm,os_)); return o
    def os3(n):
        a,b=np.array(B[n][0]),np.array(B[n][1]); z=nzv(b-a); x=nzv(P3(1,0,0)-z*z[0]) if abs(z[0])<.9 else nzv(P3(0,-1,0)-z*(-z[1])); return a,b,np.stack([x,np.cross(z,x),z],1),np.linalg.norm(b-a)
    J=lambda n:np.array(B[n][0]); sp1,sp2,sp3,ne,he=J('spine_01'),J('spine_02'),J('spine_03'),J('neck_01'),J('head'); f=(0,-1,0); ry=lambda a:np.array(M.Rotation(rad(a),3,'Y')); rz=lambda a:np.array(M.Rotation(rad(a),3,'Z'))
    # le tronc : bassin, ventre en trois assises, deux plastrons, une carapace dans le dos
    bloc('pelvis',J('pelvis')+P3(0,.005,.015),(.40,.28,.20)); 
    for s in(-1,1): bloc('spine_01',(sp1+sp2)/2+P3(s*.092,-.062,.004),(.215,.200,.165),ry(s*4)); bloc('spine_02',(sp2+sp3)/2+P3(s*.108,-.074,.004),(.240,.215,.185),ry(s*7))
    bloc('spine_01',(sp1+sp2)/2+P3(0,.070,0),(.34,.150,.180)); bloc('spine_02',(sp2+sp3)/2+P3(0,.080,.02),(.44,.180,.200))
    c3=(sp3+ne)/2+P3(0,-.010,-.005)
    for s in(-1,1): bloc('spine_03',c3+P3(s*.172,-.082,-.012),(.330,.235,.285),ry(s*8)@rz(s*9),carre=1.24,runes=[((-s*.16,-1,.12),f,.050,1 if s>0 else 0)])
    bloc('spine_03',c3+P3(0,.095,.030),(.62,.270,.350),carre=1.28,eclats=22,runes=[((-.42,1,.0),(0,1,0),.060,2),((.42,1,.0),(0,1,0),.060,3)]); bloc('spine_03',c3+P3(0,-.050,.120),(.330,.250,.120),carre=1.3)
    y=-.205; o=revolution('serti',[(.058,-.010),(.096,-.010),(.106,.004),(.098,.020),(.084,.024),(.074,.012),(.058,.006)],X.or_,48); o.data.transform(M.Translation(tuple(c3+P3(0,y,-.010)))@M.Rotation(rad(90),4,'X')); O.append(lie(o,arm,'spine_03')); O.append(lie(boule_('coeur',tuple(c3+P3(0,y-.002,-.010)),.076,X.cristal,(1,.42,1),3),arm,'spine_03'))
    for a in np.linspace(pi/4,2*pi+pi/4,5)[:-1]: O.append(lie(boule_('rivet',tuple(c3+P3(cos(a)*.092,y-.020,-.010+sin(a)*.092)),.0095,X.or_,n=2),arm,'spine_03'))
    # la tête
    hc=he+P3(0,-.040,.108); t,pose=tete_(A,X,hc,1.30); O.append(lie_(t,arm,'head')); bloc('neck_01',ne+P3(0,.010,.030),(.20,.19,.13)); vis=arbre(t); q=mesures_tete(A)
    for s in(-1,1):
        e=pose((s*.033,0,q['yeux'])); h=vis.ray_cast(V((e[0],-1.,e[2])),V((0,1,0)))[0]; O.append(lie(boule_('oeil',(e[0],h.y+.004,e[2]),.0185,X.rune,(1.25,.60,.58),3),arm,'head'))
    for i,c in enumerate('lr'):
        s=1-2*i; a,b,Rm,l=os3('upperarm_'+c); bloc('upperarm_'+c,a+(b-a)*.10+P3(s*.024,0,.040),(.285,.310,.270),Rm,carre=1.40,eclats=22,runes=[((s*.70,-.30,.05),Rm.T@nzv((s*.62,-.78,.10)),.044,2+i)]); bloc('upperarm_'+c,a+(b-a)*.66,(.170,.185,l*.52),Rm)
        a,b,Rm,l=os3('lowerarm_'+c); bloc('lowerarm_'+c,a+(b-a)*.28,(.190,.200,l*.42),Rm); bloc('lowerarm_'+c,a+(b-a)*.72,(.240,.255,l*.50),Rm,carre=1.30,eclats=20)
        d=nzv(b-a); p=a+(b-a)*.800; O.append(lie(maille(tube('bracelet',[tuple(p+(Rm[:,0]*cos(w)*.123+Rm[:,1]*sin(w)*.130)) for w in np.linspace(0,2*pi,33)[:-1]],.0170,X.or_,ferme=True,res=2)),arm,'lowerarm_'+c))
        a2,b2,Rh,lh=os3('hand_'+c); bloc('hand_'+c,a2+(b2-a2)*.62,(.155,.092,lh*1.15),Rh)
        for dg in('index','middle','ring','pinky','thumb'):
            for j in(1,2,3): a3,b3,Rd,ld=os3(f'{dg}_0{j}_{c}'); bloc(f'{dg}_0{j}_{c}',(a3+b3)/2,(.045,.045,ld*1.06),Rd,carre=1.3,eclats=9,n=14 if FIN else 6,rude=.7)
        a,b,Rm,l=os3('thigh_'+c); bloc('thigh_'+c,a+(b-a)*.40,(.220,.245,l*.62),Rm,carre=1.30,eclats=22); bloc('thigh_'+c,a+(b-a)*.86,(.180,.200,l*.24),Rm); a,b,Rm,l=os3('calf_'+c); bloc('calf_'+c,a+(b-a)*.03+P3(0,-.044,0),(.170,.115,.155),Rm,runes=[((0,-1,.1),f,.034,i)]); bloc('calf_'+c,a+(b-a)*.40,(.210,.232,l*.54),Rm,carre=1.30); bloc('calf_'+c,a+(b-a)*.82,(.235,.255,l*.32),Rm); af=J('foot_'+c); bloc('foot_'+c,P3(af[0],af[1]-.060,.057),(.210,.335,.114),carre=1.12,plats=[((0,0,-1),.056)])
    # des cristaux sur les épaules et l'échine
    a,b,Rm,l=os3('upperarm_r'); O.append(lie(cristaux(X,a+P3(-.045,.045,.135),(-.45,.45,1),.215,6,3),arm,'upperarm_r')); O.append(lie(cristaux(X,c3+P3(.10,.190,.120),(.25,.95,.75),.260,7,5),arm,'spine_03')); O.append(lie(cristaux(X,c3+P3(-.16,.195,.0),(-.25,1,.45),.170,5,9),arm,'spine_03'))
    # le pagne brodé du camp, pendu à sa ceinture
    zc=float(sp1[2])+.010; pg=peau(A,'pagne',lambda C,D:(C[:,2]>.36)&(np.abs(C[:,0])<.190),X.manteau,.085,1,.010,[((0,0,.455),(0,0,1)),((0,0,zc+.02),(0,0,-1)),((-.128,0,0),(1,0,0)),((.128,0,0),(-1,0,0))],forme=jupe_(zc,.040,.10,7,.42),groupes=('helper-skirt',)); Q=_pts(pg); O.append(pg); pv=Q[:,1]<0; h=zc-.455; _bro(pg,np.c_[.5+Q[:,0]/(h*.45*1.0),(Q[:,2]-.455)/h]); pg.data.materials[0]=X.m_panc
    O.append(peau(A,'galon-pagne',lambda C,D:(C[:,2]>.36)&(np.abs(C[:,0])<.190),X.or_,.089,1,.010,[((0,0,.443),(0,0,1)),((0,0,.468),(0,0,-1)),((-.131,0,0),(1,0,0)),((.131,0,0),(-1,0,0))],forme=jupe_(zc,.040,.10,7,.42),groupes=('helper-skirt',)))
    ce=[tube('ceinture',[(.228*cos(a),-.012+.196*sin(a),zc+.012) for a in np.linspace(0,2*pi,41)[:-1]],.030,X.violetc,ferme=True,res=2)]+[tube('filet',[(.244*cos(a),-.012+.212*sin(a),zc+.012+dz) for a in np.linspace(0,2*pi,41)[:-1]],.0085,X.or_,ferme=True,res=2) for dz in(-.018,.018)]+[boule_('boucle',(0,-.232,zc+.012),.050,X.or_,(1,.40,1),3),boule_('gemme',(0,-.250,zc+.012),.026,X.cristal,(1,.5,1),3)]
    O.append(lie(_joint('ceinture',ce),arm,'pelvis')); A['outils']={'epee':marteau_astral(X)}; A['O']=O; return A
