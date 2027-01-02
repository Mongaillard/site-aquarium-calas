# jungle_gardien.py : le gardien de pierre des Océlans (sapeur) : un colosse de ruines que la mousse et le jade tiennent debout ; il abat les murs à coups de poing.
import bpy,os,hashlib; from jungle import *; from jungle import _joint; from jungle_taille import *; from humain import *; from humain import _descend; import gestes as G,gardien_forme as GF
FIN=bool(os.environ.get('PORTRAIT')); ICI=os.path.dirname(os.path.abspath(__file__))
def deplace(A,os_,d):
    """écarte une partie (bras, jambe) de tant, avec ses os"""
    N,B=A['N'],A['B']; fam=[n for n in N if n==os_ or _descend(B,n,os_)]; A['P']+=np.array(d)*A['W'][:,[N.index(n) for n in fam]].sum(1)[:,None]
    for n in fam: B[n][0]=np.array(B[n][0])+d; B[n][1]=np.array(B[n][1])+d
def charpente():
    """les proportions du colosse : épaules très larges, bras lourds, jambes courtes, pieds énormes"""
    A=anatomie(1.,1.,.2); B=A['B']
    for c,s in(('l',1),('r',-1)): grossir(A,'upperarm_'+c,1.14); grossir(A,'hand_'+c,1.95); deplace(A,'upperarm_'+c,(s*.244,0,-.030)); B['clavicle_'+c][1]=np.array(B['upperarm_'+c][0]); deplace(A,'thigh_'+c,(s*.072,0,0)); grossir(A,'thigh_'+c,.86); grossir(A,'foot_'+c,1.62)
    z=min(A['P'][A['I']['body'],2].min(),9); A['P'][:,2]-=z
    for n in B: B[n][0]=np.array(B[n][0],float)-[0,0,z]; B[n][1]=np.array(B[n][1],float)-[0,0,z]
    return A
POSE_=dict(main_l=('pend',14,2,16),main_r=('pend',14,2,16),doigts_l=(46,62,40),doigts_r=(46,62,40),epaule=0)      # les bras pendants où l'on sculpte
def articulations(C):
    """les articulations dans la pose de l'image (x, f, z), et de quoi ramener chaque bloc à la pose de repos"""
    D,ph=C.pose(dict(POSE_)); P=C.place(D,ph); f=lambda p:np.array((p[0],-p[1],p[2])); fd=lambda v:np.array((v[0],-v[1],v[2])); J={}; Dn=lambda n:D.get(n,np.eye(3)); bout=lambda n:P[n]+Dn(n)@(C.B[n][1]-C.B[n][0])
    for c in 'lr':
        m=C.main[c]; H=D['hand_'+c]; J[c]=dict(epaule=f(P['upperarm_'+c]),coude=f(P['lowerarm_'+c]),poignet=f(P['hand_'+c]),main=(fd(H@m['f']),fd(H@m['a']),fd(H@m['n']),float(m['L'])),doigts={f'{q}_0{i}':(f(P[f'{q}_0{i}_{c}']),f(P[f'{q}_0{i+1}_{c}']) if i<3 else f(bout(f'{q}_0{i}_{c}'))) for q in('index','middle','ring','pinky','thumb') for i in(1,2,3)},hanche=f(P['thigh_'+c]),genou=f(P['calf_'+c]),cheville=f(P['foot_'+c]),pointe=f(bout('ball_'+c)))
    return J,D,P

# ---- les matières
def ruine(nom='ruine'):
    """la pierre des ruines : « robe » donne la couleur, « jade » ce qui est poli, « mousse » ce qui est velu"""
    m,t,p=nt(nom)
    def a_(n,s='Fac'): a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name=n; return a.outputs[s]
    k,ja,mo=a_('robe','Color'),a_('jade'),a_('mousse'); g=t.nodes.new('ShaderNodeNewGeometry'); k=mixc(t,plage(t,g.outputs['Pointiness'],.52,.60,0,.45),k,mixc(t,1.,k,(1.7,1.62,1.5),'MULTIPLY')); k=mixc(t,plage(t,bruitr(t,46,5,rug=.72),.44,.74,0,.55),k,mixc(t,1.,k,(.40,.38,.35),'MULTIPLY')); k=mixc(t,plage(t,bruitr(t,150,3,rug=.7),.50,.72,0,.35),k,mixc(t,1.,k,(1.6,1.55,1.45),'MULTIPLY'))
    L(t,creuse(t,k,.030,.85,(.020,.016,.010)),p.inputs['Base Color']); x=t.nodes.new('ShaderNodeMix'); L(t,ja,x.inputs[0]); L(t,plage(t,bruitr(t,30,3),.3,.7,.92,.74),x.inputs[2]); L(t,plage(t,bruitr(t,24,4,rug=.7),.35,.72,.46,.70),x.inputs[3]); L(t,x.outputs[0],p.inputs['Roughness']); p.inputs['Specular IOR Level'].default_value=.38; L(t,mth(t,'MULTIPLY',ja,.12),p.inputs['Coat Weight']); p.inputs['Coat Roughness'].default_value=.22; L(t,mth(t,'MULTIPLY',mo,.10),p.inputs['Sheen Weight'])
    n1=mth(t,'MULTIPLY',bruitr(t,85,5,rug=.75),mth(t,'SUBTRACT',1.,mth(t,'MULTIPLY',ja,.85))); n2=mth(t,'MULTIPLY',bruitr(t,230,3,rug=.8),mo); relief(t,p,(n1,.95,.0075),(bruitr(t,26,4,rug=.7),.35,.0060),(n2,.9,.0060)); return m
def lueur_g(nom,c,f):
    m,t,p=nt(nom); p.inputs['Base Color'].default_value=(*[x*.5 for x in c],1); p.inputs['Emission Color'].default_value=(*c,1); p.inputs['Emission Strength'].default_value=f; p.inputs['Roughness'].default_value=.3; return m
# ---- les poids : la pierre ne plie pas ; seuls le ventre, les pans et le pied se partagent entre deux os
_s=GF.st
def _poids_g(A,os_,P):
    """P : au repos (x, y, z). Rend {os: poids par point}"""
    B=A['B']; n=len(P); z=P[:,2]
    if os_=='tronc':
        h=[(.905,'pelvis','spine_01'),(.985,'spine_01','spine_02'),(1.060,'spine_02','spine_03'),(1.425,'spine_03','neck_01')]; W={'pelvis':np.ones(n)}
        for z0,a,b in h: k=_s(z,z0-.040,z0+.040); W[b]=W[a]*k; W[a]=W[a]*(1-k)
        return W
    if os_=='tablier' or os_[0]=='tasse':
        if os_=='tablier': k=_s(z,GF.ZC-.06,.42)*.62; g=.5+np.clip(P[:,0]/.16,-1,1)*.42; return {'pelvis':1-k,'thigh_l':k*g,'thigh_r':k*(1-g)}
        _,c,a,o,l=os_; k=_s(z,o[2]-.02,o[2]-l)*(.60 if abs(a)<110 else .34); return {'pelvis':1-k,'thigh_'+c:k}
    if os_.startswith('pied_'): c=os_[-1]; y=float(B['ball_'+c][0][1]); k=_s(P[:,1],y+.028,y-.028); return {'foot_'+c:1-k,'ball_'+c:k}
    return {os_:np.ones(n)}
def _pose_poids(A,o,W):
    for b,w in W.items():
        i=np.flatnonzero(w>.004)
        if not len(i): continue
        g=o.vertex_groups.new(name=b); q=np.round(w[i],2)
        for v in np.unique(q): g.add(i[q==v].tolist(),float(v),'REPLACE')
    m=o.modifiers.new('os','ARMATURE'); m.object=A['arm']; return o
def _os_de(os_,B): return ('pelvis' if os_ in('tronc','tablier') or os_[0]=='tasse' else 'foot_'+os_[-1] if os_.startswith('pied_') else os_)
def _repose(C,D,P0,os_,P):
    """des points sculptés (x, f, z) dans la pose de l'image, à la pose de repos"""
    b=_os_de(os_,C.B); Q=P*[1,-1,1]; return (Q-P0[b])@D.get(b,np.eye(3))+C.B[b][0]
def _taille_gardien(A,C,pas):
    """la sculpture, gardée d'une fois sur l'autre tant que ni le dessin ni l'ossature ne changent"""
    J,D,P0=articulations(C); k=hashlib.md5((open(ICI+'/gardien_forme.py').read()+repr(sorted((c,n,np.round(v[0] if isinstance(v,tuple) else v,4).tolist()) for c in J for n,v in J[c].items() if n!='doigts'))+str(pas)).encode()).hexdigest()[:10]; f=f'{ICI}/../perso/gardien-{k}.npz'
    if os.path.exists(f): Z=np.load(f,allow_pickle=True); return Z['O'].tolist(),D,P0
    O=GF.forme(J,pas); q=np.empty(len(O),object)
    for i,x in enumerate(O): q[i]=x
    os.makedirs(os.path.dirname(f),exist_ok=True); np.savez(f,O=q); return O,D,P0
def lianes(A,X,C,D,P0,S,s,graine):
    """des lianes couchées sur l'épaulière, qui retombent sur le bras ; S : la peau de pierre (x, y, z monde, dans la pose de l'image)"""
    from mathutils.bvhtree import BVHTree; P,F=S; t=BVHTree.FromPolygons(P.tolist(),F.tolist()); R=np.random.default_rng(graine); a=np.array(P0['upperarm_l' if s>0 else 'upperarm_r']); os_='upperarm_'+('l' if s>0 else 'r'); T=[];L_=[]; n=11 if FIN else 8
    for i in range(n):
        an=np.radians(-128+218*(i+R.uniform(.2,.8))/n); de=np.array((s*np.cos(an)*.55+s*.45,-np.sin(an)*1.,0.)); de=np.array((s*max(.12,np.cos(an)),np.sin(an),0.)); de=de/np.linalg.norm(de); w=np.cross((0,0,1.),de); lg=R.uniform(.16,.40); x=0.; pts=[]; m=int(lg/.016); z=a[2]+.215-R.uniform(0,.05); r=R.uniform(.03,.09); vide_=False
        for j in range(m):
            x+=R.normal(0,.007)+.0025*np.sin(j*.9+i)
            if j*.016<.10 and not vide_: q=a+de*(r+j*.016)+w*x+[0,0,.40]; h=t.ray_cast(V(tuple(q)),V((0,0,-1)),.6)
            else: q=a+de*.45+w*x; q[2]=pts[-1][2]-.016 if pts else z; h=t.ray_cast(V(tuple(q)),V(tuple(-de)),.42)
            if h[0] is None:
                if not pts: continue
                p=pts[-1]+np.array((0,0,-.016)); nn=np.array(de); vide_=True
            else:
                p=np.array(h[0]); nn=np.array(h[1]); nn=nn if nn@(de+[0,0,.8])>0 else -nn; p=p+nn*.006
                if pts and np.linalg.norm(p-pts[-1])>.05: p=pts[-1]+(p-pts[-1])*.05/np.linalg.norm(p-pts[-1]) if np.linalg.norm(p-pts[-1])<.11 else pts[-1]+np.array((0,0,-.016))
            pts.append(p)
            if j%2==1 or R.random()<.35:
                sg=1 if R.random()<.5 else -1; d_=np.array((0,0,-1.))*R.uniform(.4,1.1)+w*sg*R.uniform(.4,1.1)+nn*R.uniform(.15,.6); L_.append((p,d_,nn+de*.5,R.uniform(.030,.054)*(1 if FIN else 1.25),R.uniform(.0095,.0150)*(1 if FIN else 1.35),R.uniform(-.35,.05)))
        if len(pts)>3: T.append(maille(tube('tige',[tuple(p) for p in pts],lambda u:.0040*(1-.6*u)*(1 if FIN else 1.4),X.tige,res=2 if FIN else 1)))
    f=plumes('feuilles',L_,X.feuille,graine,pointue='feuille'); O=[_joint('tiges',T),f]
    for o in O:
        q=np.array([v.co for v in o.data.vertices]); q=(q-P0[os_])@D.get(os_,np.eye(3))+C.B[os_][0]; o.data.vertices.foreach_set('co',q.astype('f4').ravel()); o.data.update(); o.data.attributes.remove(o.data.attributes['repos']) if 'repos' in o.data.attributes else None; lie(o,A['arm'],os_)
    return O
def plumail(A,X,C,D,P0):
    """les longues plumes bleues du camp, plantées derrière les rayons de pierre de la coiffe"""
    L_=[]; R=np.random.default_rng(12)
    for k,(n,r0,l,w,dn) in enumerate(((15,.135,.285,.034,.050),(14,.120,.235,.031,.030))):
        for i in range(n):
            a=np.radians(-104+208*(i+.5*(k==1)+(0 if n==15 else 0))/14); s,c=np.sin(a),np.cos(a); q=abs(s); d=np.array((s,-.30-.12*q,c)); d/=np.linalg.norm(d); u=np.array((c,0,-s)); u=u-d*(u@d); u/=np.linalg.norm(u); m=np.cross(u,d); m=m if m[1]>0 else -m
            p=np.array((0,.062-.105*q,1.532))+d*r0-m*(dn+R.uniform(0,.006)); g=lambda v:v*np.array((1,-1,1)); L_.append((g(p),g(d+u*R.uniform(-.03,.03)),g(m),l*R.uniform(.94,1.05)*(1.10-.16*q),w,(R.uniform(-.20,-.08),0)))
    o=plumes('plumail',L_,X.pl_b,12); q=np.array([v.co for v in o.data.vertices]); q=(q-P0['head'])@D.get('head',np.eye(3))+C.B['head'][0]; o.data.vertices.foreach_set('co',q.astype('f4').ravel()); o.data.update(); o.data.attributes.remove(o.data.attributes['repos']) if 'repos' in o.data.attributes else None; return [lie(o,A['arm'],'head')]
def etoffe(A,X,C,face,larg0,larg1,zb,y0,dy,nom):
    """le pan bleu du camp : derrière le tablier de pierre, et dans le dos ; ses plis, sa frange"""
    n,m=(41,46) if FIN else(17,20); f=1 if face else -1; zh=GF.ZC-.030; U=np.linspace(-1,1,n); T=np.linspace(0,1,m); G=[];uv=[]
    for t in T:
        w=larg0+(larg1-larg0)*t; z=zh+(zb-zh)*t; r=GF.CA*.93; x=U*w; yb=(np.sqrt(np.clip(1-(x/.42)**2,.05,1))*.190 if face else np.sqrt(np.clip(1-(x/r)**2,.05,1))*GF.CB*.96)+(.020 if face else -.020); y=yb+dy*t+.010*np.sin(U*7.5+f)*t**.7+.005*np.sin(U*17+2)*t; G.append([(a*1.,-f*b,z+.010*abs(a/w)**2*t) for a,b in zip(x,y)]); uv+=[(.5+.5*u,1-t) for u in U]
    o=grille(nom,G,X.tapis_g); bro_(o,uv); q=np.array([v.co for v in o.data.vertices]); so=o.modifiers.new('e','SOLIDIFY'); so.thickness=.009; so.offset=0; o=maille(o); q=np.array([v.co for v in o.data.vertices]); _fixe(o,q); Q0=q
    def W(q): k=_s(q[:,2],zh-.03,zb)*(.70 if face else .46); g=.5+np.clip(q[:,0]/.14,-1,1)*.46; return {'pelvis':1-k,'thigh_l':k*g,'thigh_r':k*(1-g)}
    b=[np.array(p) for p in G[-1]]; s=np.r_[0,np.cumsum([np.linalg.norm(b[i+1]-b[i]) for i in range(n-1)])]; N=int(s[-1]/(.0062 if FIN else .012)); B_=np.stack([np.interp(np.linspace(0,s[-1],N),s,[p[k] for p in b]) for k in range(3)],1); R=np.random.default_rng(3 if face else 4); vs=[];fs=[]
    for p in B_:
        l=.050*R.uniform(.8,1.1); e=R.normal(0,.005,2); c=len(vs); r=.0030 if FIN else .0055
        for i,t in enumerate((0,.4,.8,1.)): q=p+[e[0]*t*t,e[1]*t*t,.004-l*t]; vs+=[tuple(q+[r*(1,1.1,.95,.4)[i]*cos(a),r*(1,1.1,.95,.4)[i]*math.sin(a),0]) for a in(0,pi/2,pi,3*pi/2)]
        fs+=[(c+4*i+j,c+4*i+(j+1)%4,c+4*i+4+(j+1)%4,c+4*i+4+j) for i in range(3) for j in range(4)]
    h=objet('meches',vs,fs,X.ecru_f); _fixe(h,np.array(vs)); return [_pose_poids(A,o,W(Q0)),_pose_poids(A,h,W(np.array(vs)))]
def _fixe(o,P): a=o.data.attributes.get('repos') or o.data.attributes.new('repos','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.asarray(P,'f4').ravel()); return o
def gardien_j(X):
    matieres_jungle(X); X.ruine=ruine(); X.oeil_g=lueur_g('oeil-g',(.0,.60,.52),1.15); X.tapis_g=tisse_('tapis-g','jun-tapis',False,.84,.0050,.34); X.tige=m_uni('tige',(.060,.052,.012),.8); X.feuille=plume_m('feuille-g',(.040,.078,.010),(.085,.120,.018)); X.ecru_f=m_uni('ecru-f',(.52,.44,.30),.9)
    A=charpente(); C=G.Corps(A); pas=float(os.environ.get('PAS_GARDIEN',.0052 if FIN else .0078)); O_,D,P0=_taille_gardien(A,C,pas); squelette(A); O=[]; S={}
    for nom,os_,q in O_:
        P=_repose(C,D,P0,os_,q['P']); o=objet('roc-'+nom,P,q['F'][:,::-1],X.ruine); _fixe(o,P); c=o.data.color_attributes.new('robe','FLOAT_COLOR','POINT'); c.data.foreach_set('color',np.c_[q['C'],np.ones(len(P))].astype('f4').ravel()); attribut(o,'jade',q['jade']); attribut(o,'mousse',q['mousse']); O.append(_pose_poids(A,o,_poids_g(A,os_,P)))
        if nom=='epauliere': S[os_[-1]]=(q['P']*[1,-1,1],q['F'])
    for os_,p,r in(('head',(.051,.139,1.5300),(.0205,.012,.0050)),('pelvis',(.0326,.3200,.9025),(.0105,.008,.0040))):
        for s in(-1,1): w=_repose(C,D,P0,os_,np.array([[p[0]*s,p[1],p[2]]]))[0]; O.append(lie(boule_('oeil-g',tuple(w),1.,X.oeil_g,r,3),A['arm'],os_))
    for i,(c,s) in enumerate((('l',1),('r',-1))): O+=lianes(A,X,C,D,P0,S[c],s,31+i)
    O+=plumail(A,X,C,D,P0)+etoffe(A,X,C,True,.215,.265,.440,0,.012,'drap-devant')+etoffe(A,X,C,False,.245,.315,.345,0,.060,'drap-dos'); A['outils']={}; A['O']=O; return A
