# visages.py : des têtes sculptées et peintes d'après une image de référence (visages/<nom>.npz, -peau.png, -relief.png, faits par visages_forme.py et visages_peau.py).
#   prend(A,'orque')          donne à un corps la tête de l'image (sa forme) et retient où tombe chaque sommet dans l'image (sa peau)
#   peau_ref(X.vert,A,nue=)   la matière du corps, avec la peau de l'image sur la tête, fondue dans le cou
#   yeux_ref(A,X)             les globes, peints par l'image eux aussi, humides
# Une troupe garde la même tête d'un geste à l'autre : VISAGES=0 ou 1 dans l'environnement force l'ancienne ou la nouvelle.
from tenues2 import *; import os; from mathutils import Vector as V
D=f'{S}/visages/'; ACTIF=os.environ['VISAGES']!='0' if 'VISAGES' in os.environ else not {'orc-cogneur','orc-embrocheur','orc-chasseur','mage-mage'}&set(sys.argv)   # ces quatre-là ont commencé avec l'ancienne tête : VISAGES=1 pour les refaire en entier
_N={}
INFO={'orque':dict(taille=(1303,793),coupe=1300,milieu=314,front=([0,30,70,110,150],[190,172,152,140,134]),ech=.000445,tete=1.13,oeil=(317,1489),cornee=1471,iris=dict(l=(400,316),r=(228,316)),rayon=33,gain=(1.28,1.36,1.02),creux=(.010,.012,.006),oeil_=1.25),'mage':dict(taille=(1267,856),coupe=1190,milieu=295,front=([0,60,110,125,140],[92,90,110,150,300]),ech=.00052,tete=1.12,oeil=(259,1391),cornee=1366,iris=dict(l=(361,258),r=(228,260)),rayon=27,gain=(1.04,.86,.72),creux=(.055,.022,.014),oeil_=.72)}
def prend(A,nom,k=1.,forme=True):
    R=_N.setdefault(nom,np.load(D+nom+'.npz')); P=A['P']; e0=P[A['I']['helper-l-eye']].mean(0)*[0,1,1]   # l'oeil d'avant : le point d'appui de toutes les mesures
    if forme: P+=R['delta']*k*A.get('tete',float(R['tete']))/float(R['tete'])
    if nom=='orque' and forme:   # la lèvre fait un bourrelet au pied des défenses : elles en sortent, elles ne sont pas posées dessus
        F=[f for g,f in A['F'] if g=='body']; n=normales(P,F); q=R['face']; dv=np.zeros(len(P))
        for m in(1,-1): u=(q[:,0]-314)*m+314; dv=np.maximum(dv,np.exp(-(((u-414)/20)**2+((q[:,1]-524-.45*(u-414))/9)**2)))
        P+=n*(.0050*dv*(n[:,1]<.2)*(R['w']>.5)*(P[:,1]<P[A['I']['helper-l-eye'],1].mean()+.03))[:,None]
    A['vis']=dict(nom=nom,face=R['face'],profil=R['profil'],w=R['w'],e=e0); return A
def normales(P,F):
    N=np.zeros_like(P)
    for f in F:
        q=P[list(f)]; n=np.cross(q[2]-q[0],q[-1]-q[1])
        for i in f: N[i]+=n
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
def reperes(A):
    """par sommet : place dans l'image de face et poids de la face ; place dans l'image de profil et poids de l'image"""
    v=A['vis']; I=INFO[v['nom']]; w,h=I['taille']; F=[f for g,f in A['F'] if g=='body']; n=normales(A['P'],F); f,p=v['face'],v['profil'].copy(); ha=np.interp(np.abs(f[:,0]-I['milieu']),*I['front']); kf=st(-n[:,1],.30,.72)*st(f[:,1],ha,ha+16)*(1-st(np.abs(f[:,0]-I['milieu']),172,190))
    pw=v['w']
    if v['nom']=='orque':   # passé le bord de la crête, on prend la peau rasée juste dessous
        c=np.array([1650,330.]); d=p-c; r=np.linalg.norm(d,axis=1); a=np.arctan2(-d[:,1],d[:,0]); lim=np.interp(a,*LIM); k=np.where((a>-1.25)&(a<2.8),np.minimum(1,lim/np.maximum(r,1)),1); p=c+d*k[:,None]; pw=np.where((a>-1.25)&(a<2.5)&(p[:,0]>1500),pw*(1-st(r-lim,6,40)),pw)
    pw=pw*(1-st(np.abs(n[:,2]),.62,.90)*np.where(f[:,1]>560,1,.0)); pw=np.maximum(pw,v['w']*st(kf,0,.5)); p=np.stack([p[:,0]-I['coupe']+620,p[:,1]],1); u=lambda q:np.stack([q[:,0]/w,1-q[:,1]/h],1); return np.c_[u(f),kf],np.c_[u(p),pw]
def attributs(me,A,use):
    """appelé par humain.peau, avant toute découpe : les places dans les images suivent la peau"""
    a,b=reperes(A)
    for n,q in(('vis_f',a),('vis_p',b)): me.attributes.new(n,'FLOAT_VECTOR','POINT').data.foreach_set('vector',q[use].astype('f4').ravel())
def _image(nom,brut=False):
    f=f'{D}{nom}.png'; im=bpy.data.images.load(f,check_existing=True)
    if brut: im.colorspace_settings.name='Non-Color'
    return im
def _prise(t,nom,nue,quoi,brut=False):
    """l'image lue au point, face et profil mêlés ; l'image a trois étages : telle quelle, sans cicatrice, nue. Le profil du côté droit est celui du gauche, sans la cicatrice"""
    N=t.nodes; at=lambda n:(lambda a:(setattr(a,'attribute_name',n),a)[1])(N.new('ShaderNodeAttribute')); f,p=at('vis_f'),at('vis_p'); sf,sp,sr=(N.new('ShaderNodeSeparateXYZ') for _ in range(3)); L(t,f.outputs['Vector'],sf.inputs[0]); L(t,p.outputs['Vector'],sp.inputs[0]); L(t,repos_(t),sr.inputs[0]); O=[]
    for s in(sf,sp):
        c=N.new('ShaderNodeCombineXYZ'); L(t,s.outputs[0],c.inputs[0]); y=mth(t,'MULTIPLY',s.outputs[1],1/3); et=mth(t,'MULTIPLY',mth(t,'GREATER_THAN',sr.outputs[0],0),1/3) if s is sp else None   # le côté droit prend le profil gauche, sans sa cicatrice
        L(t,y if nue else mth(t,'ADD',y,2/3) if et is None else mth(t,'ADD',mth(t,'ADD',y,1/3),et),c.inputs[1]); i=N.new('ShaderNodeTexImage'); i.image=_image(f'{nom}-{quoi}',brut); i.interpolation='Cubic'; i.extension='EXTEND'; L(t,c.outputs[0],i.inputs[0]); O.append(i.outputs[0])
    m=N.new('ShaderNodeMix'); m.data_type='RGBA'; L(t,sf.outputs[2],m.inputs['Factor']); L(t,O[1],m.inputs['A']); L(t,O[0],m.inputs['B']); return m.outputs['Result'],sp.outputs[2]
def peau_ref(mat,A,nue=False,gain=None,relief_=.9,prof=.0024):
    nom=A['vis']['nom']; m=mat.copy(); m.name=mat.name+'_vis'; t=m.node_tree; p=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED'); base=p.inputs['Base Color']; av=base.links[0].from_socket; k,w=_prise(t,nom,nue,'peau'); g=t.nodes.new('ShaderNodeMix'); g.data_type='RGBA'; g.blend_type='MULTIPLY'; g.inputs['Factor'].default_value=1; L(t,k,g.inputs['A']); g.inputs['B'].default_value=(*(gain or INFO[nom]['gain']),1); g.clamp_result=False
    if p.inputs['Roughness'].links: ru=p.inputs['Roughness'].links[0].from_socket; x=t.nodes.new('ShaderNodeMix'); L(t,w,x.inputs['Factor']); L(t,ru,x.inputs['A']); x.inputs['B'].default_value=.60; L(t,x.outputs['Result'],p.inputs['Roughness'])
    k=creuse(t,g.outputs['Result'],.030,.55,INFO[nom]['creux']); q=t.nodes.new('ShaderNodeMix'); q.data_type='RGBA'; L(t,w,q.inputs['Factor']); L(t,av,q.inputs['A']); L(t,k,q.inputs['B']); L(t,q.outputs['Result'],base)
    h,_=_prise(t,nom,nue,'relief',True); b=t.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=relief_; b.inputs['Distance'].default_value=prof; L(t,h,b.inputs['Height']); vieux=p.inputs['Normal'].links[0].from_socket if p.inputs['Normal'].links else None
    if vieux: x=t.nodes.new('ShaderNodeMix'); x.data_type='VECTOR'; L(t,w,x.inputs['Factor']); L(t,vieux,x.inputs['A']); L(t,b.outputs[0],x.inputs['B']); L(t,x.outputs['Result'],p.inputs['Normal'])
    else: L(t,b.outputs[0],p.inputs['Normal'])
    return m
def yeux_ref(A,X,nue=False,avance=0.):
    """chaque globe reçoit l'image de face, posée à plat : l'iris, la pupille et le blanc tombent où ils sont peints ; et il brille"""
    nom=A['vis']['nom']; I_=INFO[nom]; w,h=I_['taille']; P,I=A['P'],A['I']; O=[]; m,t,p=nt('oeil_ref'); f=t.nodes.new('ShaderNodeAttribute'); f.attribute_name='vis_f'; s=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,f.outputs['Vector'],s.inputs[0]); c=t.nodes.new('ShaderNodeCombineXYZ'); L(t,s.outputs[0],c.inputs[0]); L(t,mth(t,'ADD',mth(t,'MULTIPLY',s.outputs[1],1/3),.0 if nue else 2/3),c.inputs[1]); i=t.nodes.new('ShaderNodeTexImage'); i.image=_image(nom+'-peau'); i.interpolation='Cubic'; L(t,c.outputs[0],i.inputs[0])
    g=t.nodes.new('ShaderNodeMix'); g.data_type='RGBA'; g.blend_type='MULTIPLY'; g.inputs['Factor'].default_value=1; L(t,i.outputs[0],g.inputs['A']); g.inputs['B'].default_value=(I_['oeil_'],)*3+(1,); L(t,g.outputs['Result'],p.inputs['Base Color']); p.inputs['Roughness'].default_value=.35; p.inputs['Specular IOR Level'].default_value=.25; p.inputs['Coat Weight'].default_value=.35; p.inputs['Coat Roughness'].default_value=.02; L(t,g.outputs['Result'],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=.05
    v=A['vis']
    for c_ in 'lr':
        ix=I[f'helper-{c_}-eye']; e=P[ix]; o0=e.mean(0); r=(e.max(0)-e.min(0))[2]/2; sg=1 if c_=='l' else -1; k_=I_['ech']*A.get('tete',I_['tete'])/I_['tete']; ir=I_['iris'][c_]; r=I_['rayon']*k_; o0=place(A,*ir,I_['cornee']+I_['rayon']); b=boule_('oeil',o0+P3(0,-avance,0),r,m,n=4); q=np.array([(b.matrix_world@x.co)[:] for x in b.data.vertices]); u=np.stack([(q[:,0]-o0[0])/k_+ir[0],ir[1]-(q[:,2]-o0[2])/k_],1); b.data.attributes.new('vis_f','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.c_[u[:,0]/w,1-u[:,1]/h,0*u[:,0]].astype('f4').ravel()); O.append(lie(b,A['arm'],'head'))
    return O
def place(A,u,v,p=None):
    """un point de l'image de face (u,v), et sa profondeur lue sur le profil (p), dans le repère du corps"""
    I_=INFO[A['vis']['nom']]; s=I_['ech']*A.get('tete',I_['tete'])/I_['tete']; e=A['vis']['e']; return P3((u-I_['milieu'])*s,e[1]+((p if p is not None else I_['oeil'][1])-I_['oeil'][1])*s,e[2]-(v-I_['oeil'][0])*s)
def brins(A,nom,L_,mat,os_='head'):
    """de vrais cheveux : des courbes fines (Cycles les épaissit au rendu), portées par la tête. L_ : [(points, rayon, teinte)], tous du même nombre de points"""
    c=bpy.data.hair_curves.new(nom); n=len(L_[0][0]); c.add_curves([n]*len(L_)); Q=np.concatenate([np.asarray(p,dtype='f4') for p,_,_ in L_]); c.position_data.foreach_set('vector',Q.ravel()); t=np.linspace(0,1,n); prof=(.55+.45*np.minimum(1,t*5))*(1-.85*t**4); ra=np.concatenate([prof*r for _,r,_ in L_]).astype('f4'); te=np.concatenate([np.clip(k*.8+.2*t,0,1) for _,_,k in L_]).astype('f4')
    for a,q in(('radius',ra),('teinte',te)): (c.attributes.get(a) or c.attributes.new(a,'FLOAT','POINT')).data.foreach_set('value',q)
    c.materials.append(mat); o=bpy.data.objects.new(nom,c); bpy.context.scene.collection.objects.link(o); bpy.context.scene.cycles_curves.shape='THICK'; b=A['arm'].data.bones[os_]; o.parent=A['arm']; o.parent_type='BONE'; o.parent_bone=os_; o.matrix_parent_inverse=(A['arm'].matrix_world@b.matrix_local@M.Translation((0,b.length,0))).inverted(); return o
def touffe(G,R,m,ecart,ray,serre=.55,folie=.0007,long_=(.80,1.04),fous=.04,teinte=None):
    """autour d'une mèche guide, ses brins : écartés à la racine, réunis au milieu, un peu défaits au bout"""
    G=np.asarray(G); n=len(G); t=np.linspace(0,1,n)[:,None]; O=[]; t0=R.random() if teinte is None else teinte; T_=np.gradient(G,axis=0); T_/=np.maximum(np.linalg.norm(T_,axis=1,keepdims=True),1e-9); u=np.cross(T_,P3(.31,.22,.92)); u/=np.maximum(np.linalg.norm(u,axis=1,keepdims=True),1e-9); w=np.cross(T_,u)
    for _ in range(m):
        a,b=R.normal(0,ecart,2); fou=R.random()<fous; k=(1-serre*st(t[:,0],0,.45)+.35*st(t[:,0],.7,1))[:,None]*(1+fou*2.2*t); L=R.uniform(*long_); q=np.stack([np.interp(t[:,0]*L,t[:,0],G[:,i]) for i in range(3)],1); f1,f2=R.uniform(0,6.3,2); q=q+u*(a*k+folie*np.sin(t*R.uniform(9,17)+f1)*st(t,0,.3)*(1+2*fou))+w*(b*k+folie*np.sin(t*R.uniform(9,17)+f2)*st(t,0,.3)*(1+2*fou)); O.append((q,ray*R.uniform(.7,1.15),float(np.clip(t0+R.normal(0,.16),0,1))))
    return O
def _facettes(A):
    P=A['P']; v=A['vis']; F=[q for g,q in A['F'] if g=='body']; n_=normales(P,F); m=lambda q:np.array([q[list(f)].mean(0) for f in F]); ar=np.array([np.linalg.norm(np.cross(P[f[2]]-P[f[0]],P[f[-1]]-P[f[1]])) for f in F]); return P,v,F,m(v['face']),m(v['profil']),m(n_),m(P),np.array([v['w'][list(f)].mean() for f in F]),ar
def _point(P,q,R): b=R.dirichlet(np.ones(len(q))); return (P[list(q)]*b[:,None]).sum(0)
FIN=bool(os.environ.get('PORTRAIT'))   # de près : beaucoup de brins très fins ; dans le jeu : moins, plus gros, pour qu'ils ne scintillent pas
def _mg(A):
    I_=INFO[A['vis']['nom']]; return lambda dx,v,p:place(A,I_['milieu']+dx,v,p)
CHEV=([-60,-51,-39,-23,0,18,40,59,74,90,108,128,150],[200,206,220,228,220,226,248,269,296,312,316,292,262])   # le contour de la chevelure de profil : angle autour de (1560,330), rayon
def cheveux_ref(A,mat,graine=5,haut=True):
    """la chevelure du mage : peignée vers l'arrière depuis le front et les tempes, ondulée, elle retombe sur la nuque ; ses contours sont ceux de l'image"""
    from mathutils.bvhtree import BVHTree; P=A['P']; F=[q for g,q in A['F'] if g=='body']; bv=BVHTree.FromPolygons([V(p) for p in P],F); R=np.random.default_rng(graine); q_=_mg(A); ng,m,r=(430,34,.00042) if FIN else (150,7,.0017); C0=q_(0,330,1560); O=[]; n=26 if FIN else 12
    for _ in range(ng):
        rho=1-R.random()**1.5*.62; sg=R.choice([-1,1]); av=np.interp(rho,[.38,.55,.66,.85,1.],[134,126,116,117,119]); a0=av-R.random()**1.3*(105 if haut else 60); a1=R.uniform(-58,-24)-12*(1-rho); couche=R.uniform(.87,.985); f1=rho*8+sg+R.normal(0,.35); G=[]
        if not haut and rho>.86: continue
        for k in range(n):
            t=k/(n-1); a=a0+(a1-a0)*t; ra=np.interp(a,*CHEV)*couche*(rho if rho<.97 else 1)*(1+.10*math.sin(pi*t)*(1-rho)); rl=rho-.22*st(t,.0,.45)*st(rho,.62,.9); lar=198*couche*math.sqrt(max(0,1-rl**2*(.97 if rho<.97 else 1.)))*(1+.02*math.sin(t*5)); on=(.0062*math.sin(f1+t*14)+.0024*math.sin(f1*2+t*23))*st(t,.05,.3); x=np.radians(a); ps=q_(sg*lar,330-math.sin(x)*ra,1560+cos(x)*ra); d=ps-C0; dl=np.linalg.norm(d); d/=dl; ps=ps+np.array([sg*.25,-math.sin(x)*0,0])*on*0+np.array([sg*.80,math.sin(x),cos(x)*-1])*on
            best=0; org=C0+d*.25; h=bv.ray_cast(V(org),V(-d))   # jamais sous la peau
            if h[0] is not None and np.linalg.norm(np.array(h[0])-C0)<.150: best=np.linalg.norm(np.array(h[0])-C0)
            d2=ps-C0; dl=np.linalg.norm(d2); mini=best+(.0015 if k==0 else .004+.004*couche); ps=C0+d2/dl*(max(dl,mini) if k else (best-.002 if best else dl)); G.append(ps)
        O+=touffe(G,R,m,.0052 if FIN else .0042,r,serre=.45,folie=.0005)
    return [brins(A,'cheveux',O,mat)]
def sourcils_ref(A,mat,graine=8):
    """les sourcils broussailleux, en relief sur ceux de l'image"""
    P,v,F,C,Q,Nq,Pq,Wq,ar=_facettes(A); R=np.random.default_rng(graine); I_=INFO[v['nom']]; dx=np.abs(C[:,0]-I_['milieu']); y=np.interp(dx,[18,40,70,100,122],[230,224,218,219,231]); ix=np.nonzero((dx>16)&(dx<124)&(np.abs(C[:,1]-y)<14)&(Nq[:,1]<-.2)&(Wq>.5))[0]; O=[]; n,r=(900,.00036) if FIN else (110,.0012)
    if not len(ix): return []
    for i in R.choice(ix,n,p=ar[ix]/ar[ix].sum()):
        p=_point(P,F[i],R); u_=abs(p[0])/I_['ech']
        if abs(np.interp(u_,[18,40,70,100,122],[230,224,218,219,231])-(I_['oeil'][0]-(p[2]-v['e'][2])/I_['ech']))>11: continue
        sg=np.sign(p[0]) or 1; u=min(1,max(0,(u_-18)/104)); d=Nq[i]*.30+np.array([sg*(.55+.9*u),0,.62-.80*u])+R.normal(0,.17,3); d/=np.linalg.norm(d); l=R.uniform(.006,.012); G=[]; q=p-Nq[i]*.0008
        for k in range(8): G.append(q.copy()); d=d+np.array([sg*.10,0,-.07]); d/=np.linalg.norm(d); q=q+d*l/7
        O.append((np.array(G),r*R.uniform(.7,1.2),R.uniform(.2,1)))
    return [brins(A,'sourcils',O,mat)]
def barbe_ref(A,mat,graine=3,long_=1.,moustache=True):
    """la longue barbe du mage : elle suit de face comme de profil les contours de l'image ; chaque mèche a son ondulation"""
    P,v,F,C,Q,Nq,Pq,Wq,ar=_facettes(A); I_=INFO[v['nom']]; R=np.random.default_rng(graine); q_=_mg(A); dx=np.abs(C[:,0]-I_['milieu']); z=C[:,1]; ng,m,r=(520,30,.00042) if FIN else (190,7,.0017); n=30 if FIN else 15; O=[]; Lb=lambda h:440+(h-440)*long_
    ix=np.nonzero((z>np.interp(dx,[0,40,62,95,125,150],[446,450,444,416,366,322]))&(z<575)&(Q[:,0]<1535)&(Wq>.4)&~((dx<44)&(z<450)))[0]; lar=lambda h:np.interp(h,[320,400,450,550,620,700,760,800,845],[165,172,174,166,158,124,84,52,12]); av=lambda h:np.interp(h,[380,450,500,550,600,650,700,750,800,845],[1318,1296,1278,1264,1252,1243,1250,1266,1290,1320]); ar_=lambda h:np.interp(h,[380,450,550,600,640,700,750,800,845],[1520,1532,1532,1518,1482,1440,1400,1362,1326])
    for i in R.choice(ix,ng,p=ar[ix]/ar[ix].sum()):
        p=_point(P,F[i],R); nn=Nq[i]; h0=I_['oeil'][0]-(p[2]-v['e'][2])/I_['ech']; x0=p[0]/I_['ech']; p0=I_['oeil'][1]+(p[1]-v['e'][1])/I_['ech']; u=np.clip(x0/lar(h0),-.97,.97); w=np.clip((p0-av(h0))/(ar_(h0)-av(h0)),0,1); wm=.5*(1-math.sqrt(1-u*u)); w=max(wm,min(1-wm*.6,wm+(w-wm)*R.uniform(.15,.9))); hf=(R.uniform(640,850) if w<.45 else R.uniform(590,740))-60*abs(u)**2; f1=u*5+w*4+R.normal(0,.7); f2=f1+1.4+R.normal(0,.4); la=.066+.010*math.sin(u*9)+R.normal(0,.004); am=R.uniform(.0040,.0075); G=[]
        for k in range(n):
            t=k/(n-1); h=h0+(hf-h0)*t; g=st(t,0,.30); e_=q_(u*lar(h),440+(h-440)*long_ if h>440 else h,av(h)+(ar_(h)-av(h))*w); s0=p+nn*(-.002+.030*t); c=s0*(1-g)+e_*g; ph=(h-h0)*I_['ech']/la*2*pi; o_=am*st(t,.05,.35)*(1+.35*t); G.append(c+np.array([math.sin(ph+f1)*o_,math.cos(ph*.93+f2)*o_*.6,0]))
        O+=touffe(G,R,m,.0048 if FIN else .0042,r,serre=.62,folie=.0005)
    if moustache:
        ix=np.nonzero((z>370)&(z<408)&(dx<60)&(Nq[:,1]<-.2)&(Wq>.5))[0]
        for i in R.choice(ix,ng//4,p=ar[ix]/ar[ix].sum()):
            p=_point(P,F[i],R); sg=np.sign(p[0]) or 1; x0=abs(p[0])/I_['ech']; h0=I_['oeil'][0]-(p[2]-v['e'][2])/I_['ech']; b=R.uniform(-8,12); fin_=R.uniform(.70,1.); G=[]; X_=[x0,x0+22,x0*.5+62,x0*.35+92,x0*.2+112]; H_=[h0,h0+9,h0*.5+215+b,h0*.3+345+b,h0*.2+445+b]; D_=[0,.010,.013,.012,.010]
            for k in range(n):
                t=k/(n-1)*fin_*4; xx=np.interp(t,range(5),X_); hh=np.interp(t,range(5),H_); pp=1303+(xx/125)**2*92; e_=q_(sg*xx,hh,pp-6); g=st(t,0,1.1); G.append((p-Nq[i]*.001+Nq[i]*.012*min(1,t))*(1-g)+e_*g+np.array([0,0,.0016*math.sin(t*3+b)]))
            for _ in range(2): G=[G[0]]+[(G[k-1]+2*G[k]+G[k+1])/4 for k in range(1,n-1)]+[G[-1]]
            O+=touffe(G,R,m,.0030,r*.95,serre=.35,long_=(.6,1.04))
    return [brins(A,'barbe',O,mat)]
LIM=([-1.2,-.6,-.2,.2,.6,1.0,1.57,2.1,2.5,2.8],[190,226,230,226,212,204,206,206,212,226])   # le bord de la crête sur le profil de l'image, en rayon autour de (1650,330)
def crete_ref(A,mat,k=1.,graine=2):
    """la crête de l'image : elle pousse exactement là où elle pousse sur l'image, de face (la pointe sur le front) comme de profil ; mèches dressées et rabattues vers l'arrière, réunies en touffes"""
    fin=FIN; P=A['P']; v=A['vis']; F=[f for g,f in A['F'] if g=='body']; f_,p_=v['face'],v['profil']; no=normales(P,F); s=INFO['orque']['ech']; T_=P[A['I']['helper-l-eye']].mean(0)
    C=np.array([f_[list(q)].mean(0) for q in F]); Q=np.array([p_[list(q)].mean(0) for q in F]); a=np.arctan2(330-Q[:,1],Q[:,0]-1650); a=np.where(a<-2,a+2*pi,a); ray=np.hypot(Q[:,0]-1650,330-Q[:,1]); dx=np.abs(C[:,0]-314); W_=np.array([v['w'][list(q)].mean() for q in F])
    ok=(W_>.4)&(ray>np.interp(a,*LIM)-25)&(a>-.95)&(a<3.0)&((C[:,1]<215)|(a<1.3))&(dx<175); ix=np.nonzero(ok)[0]; ar=np.array([np.linalg.norm(np.cross(P[F[i][2]]-P[F[i][0]],P[F[i][-1]]-P[F[i][1]])) for i in ix]); R=np.random.default_rng(graine); n=1500 if fin else 330; ra=[];di=[];lo=[]; front=lambda x,y,t:(y<np.interp(x,[0,30,70,110,150],[197,180,156,138,125])) or t<1.3
    for i in R.choice(ix,n,p=ar/ar.sum()):
        q=F[i]; b=R.dirichlet(np.ones(len(q))); p=(P[list(q)]*b[:,None]).sum(0); m=(no[list(q)]*b[:,None]).sum(0); m/=np.linalg.norm(m); cf=(f_[list(q)]*b[:,None]).sum(0); cp=(p_[list(q)]*b[:,None]).sum(0); t=np.arctan2(330-cp[1],cp[0]-1650); t+=2*pi*(t<-2); xf=abs(cf[0]-314)
        if np.hypot(cp[0]-1650,330-cp[1])<np.interp(t,*LIM)+R.normal(0,2) or not front(xf,cf[1]+R.normal(0,1.5),t) or xf>np.interp(t,[-.95,-.5,.3,1.0,1.6],[34,52,84,126,160])+R.normal(0,3): continue
        u=min(1,xf/115); tou=.22*sin(p[0]*330+t*29)+.16*sin(p[0]*610-t*51); avant=st(t,1.5,2.6); bas=1-st(t,-.6,.7)
        w=m*[.32,1,1]+np.array([tou*.5+R.normal(0,.05),.46+.20*avant+tou*.6+R.normal(0,.05),.55*avant+.15-.75*bas+R.normal(0,.05)]); ra.append(p-m*.003); di.append(w); lo.append(k*(.0275-.007*u**2)*(1-.42*bas)*(1-.18*avant)*R.uniform(.70,1.12))
    O=[]; N=14 if fin else 8
    for p,d,l in zip(ra,di,lo):
        d=np.array(d)/np.linalg.norm(d); G=[]; q=np.array(p); a=R.normal(0,.035,3)
        for _ in range(N): G.append(q.copy()); d=d+np.array([0,.035,-.050])*8/N+a*8/N; d/=np.linalg.norm(d); q=q+d*l*1.55/(N-1)
        O+=touffe(G,R,22 if fin else 5,.0031 if fin else .0026,.00042 if fin else .0016,serre=.38,folie=.0005,long_=(.70,1.05),fous=.05,teinte=.35)
    return [brins(A,'crete',O,mat)]
def defenses_ref(A,X,d=1.):
    """les défenses de l'image : deux cornes larges au pied, couchées du coin de la bouche vers le dehors, puis redressées ; leur ivoire est celui de l'image"""
    m,t,p=nt('defense_ref'); g=t.nodes.new('ShaderNodeAttribute'); g.attribute_name='vis_f'; i=t.nodes.new('ShaderNodeTexImage'); i.image=_image('orque-defense'); i.extension='EXTEND'; i.interpolation='Cubic'; L(t,g.outputs['Vector'],i.inputs[0]); k=t.nodes.new('ShaderNodeMix'); k.data_type='RGBA'; k.blend_type='MULTIPLY'; k.inputs['Factor'].default_value=1; k.clamp_result=False; L(t,i.outputs[0],k.inputs['A']); k.inputs['B'].default_value=(1.45,1.40,1.25,1); L(t,k.outputs['Result'],p.inputs['Base Color']); p.inputs['Roughness'].default_value=.36; p.inputs['Subsurface Weight'].default_value=.10; p.inputs['Subsurface Radius'].default_value=(.01,.006,.003)
    b=t.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.5; b.inputs['Distance'].default_value=.0012; L(t,i.outputs[0],b.inputs['Height']); L(t,b.outputs[0],p.inputs['Normal'])
    C=[(386,540,1452,15),(397,524,1444,19),(408,508,1432,19.5),(417,490,1421,17),(421.5,472,1414,12.5),(421,457,1411,7.5),(418.5,444,1410,1.2)]; s=INFO['orque']['ech']*A.get('tete',1.13)/1.13; N,K=41,24; O=[]; c=np.array(C); c[4:,1]-=np.array([4,9,15])*(d-1)*1.6
    from scipy.interpolate import CubicSpline as CS; tt=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c[:,:2],axis=0),axis=1))]; tt/=tt[-1]; f=CS(tt,c); R=np.random.default_rng(4)
    for sg in(1,-1):
        vs=[];fs=[];uv=[]; bosses=R.normal(0,1,(4,3))
        for a in range(N):
            u=1-(1-a/(N-1))**1.25; q=f(u); dq=f(u,1); ax=np.array([dq[0],-dq[1]]); ax/=np.linalg.norm(ax); la=np.array([ax[1],-ax[0]]); ray=max(.4,q[3])*(.82+.18*d)*1.22
            for j in range(K):
                h=2*pi*j/K; w=1+.022*sum(math.sin(b_[0]*3+u*(9+4*i)+h*(i+1)+b_[1]) for i,b_ in enumerate(bosses)); du,dv_=la*cos(h)*ray*w; o_=place(A,q[0]+du,q[1]-dv_,q[2]+math.sin(h)*ray*.92*w); vs.append((o_[0]*sg,o_[1],o_[2])); uv.append(((q[0]+du-360)/100,1-(q[1]-dv_-430)/110,0))
        for a in range(N-1):
            for j in range(K): fs.append((a*K+j,a*K+(j+1)%K,(a+1)*K+(j+1)%K,(a+1)*K+j)[::sg])
        fs.append(tuple(range((N-1)*K,N*K))[::sg]); o=objet('defense',vs,fs,m); o.data.attributes.new('vis_f','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array(uv,dtype='f4').ravel()); O.append(lie(o,A['arm'],'head'))
    return O
