# porc.py : ce qui fait un vrai porc par-dessus le corps sculpté (betes_corps.py) : la peau rosée et sale, un pelage de soies
# couchées dans le bon sens, de grandes oreilles à demi tombantes, de petits yeux dans leurs paupières, une queue en boucle lâche.
# Observé sur des photos de porcs de plein air. Appelé par betes.py.
from tenues import *; import betes_corps as BC
from math import pi,sin,cos
unit=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def bosses(P,e,d=0.):
    from mathutils import noise; return np.array([noise.noise(V(p*e)+V((d,0,0))) for p in P])
def repere_tete(P):
    a,b=np.array(BC.COCHON['nuque']),np.array(BC.COCHON['nez']); L_=np.linalg.norm(b-a); d=(b-a)/L_; m=np.array([-d[1],d[0]]); s,z=-P[:,1],P[:,2]; return ((s-a[0])*d[0]+(z-a[1])*d[1])/L_,(s-a[0])*m[0]+(z-a[1])*m[1]
ARDOISE=(.075,.060,.054)
def robe(P,n):
    """point par point : la couleur de la peau, et celle des soies qui y poussent"""
    x,s,z=P[:,0],-P[:,1],P[:,2]; nz=n[:,2]; u,w=repere_tete(P); tete=st(u,-.10,.10)*(s>.60); C=np.tile(np.array((.500,.300,.225)),(len(P),1)); S=np.tile(np.array((.640,.505,.345)),(len(P),1)); g=bosses(P,9); f=bosses(P,24,3.)
    def mel(A,k,c): k=np.clip(k,0,1)[:,None]; A[:]=A*(1-k)+np.array(c)*k
    mel(C,st(bosses(P,3.1),-.3,.5)*.45,(.53,.345,.265)); mel(C,st(-nz,.1,.8)*.55,(.52,.255,.195)); mel(S,st(bosses(P,2.4,9.),-.2,.5)*.55,(.560,.400,.240)); mel(S,st(nz,.45,.95)*(1-tete)*.35,(.470,.320,.180))
    # les taches d'ardoise : une grande sur le rein, une sur l'épaule, une sur la joue ; leurs bords se perdent dans les soies
    b=.62*bosses(P,3.6,7.)+.40*bosses(P,8.,2.)+.10*f; t=lambda c,r:1-st(np.sqrt((((s-c[0])/r[0])**2+((z-c[1])/r[1])**2))+b,.80,1.12)
    ta=np.maximum.reduce([t((-.34,.845),(.27,.23))*st(x,-.16,-.08),t((.02,.585),(.12,.12))*(x<0),t((-.50,.605),(.12,.15))*(x<0),t((.37,.875),(.12,.12))*st(x,-.10,-.02),t((.70,.765),(.10,.075))*st(x,.0,.03),t((.10,.485),(.07,.06))*(x>0),t((-.10,.625),(.045,.05))*(x>0)]); mel(C,ta*.93,ARDOISE); mel(S,ta*.93,(.062,.047,.038))
    # le groin, nu et rose ; le disque plus vif, sali
    mel(C,st(u,.60,.92)*tete*.60*(1-ta*.6),(.470,.250,.190)); mel(C,st(u,.945,.975)*tete*.85,(.360,.175,.140)); mel(C,st(f+g*.6,-.10,.35)*st(u,.72,.95)*tete*.80,(.130,.078,.055)); mel(C,st(bosses(P,60,5.),.05,.4)*st(u,.5,.9)*tete*.5,(.20,.115,.085))
    H=BC.tete_(BC.COCHON)
    for k in(1,-1): q=H(1.0,.020); mel(C,np.exp(-(((np.abs(x)-.0235)/.012)**2+((s-q[0])/.030)**2+((z-q[1])/.017)**2)**1.5)*tete*1.3,(.045,.018,.015))
    for A in(C,S): mel(A,np.exp(-(((u-.335)/.055)**2+((w-.026)/.020)**2))*(np.abs(x)>.05)*tete*.80,(.150,.080,.062))                                  # le tour de l'œil
    # la terre : bas des pattes, ventre, éclaboussures, museau
    ec=st(bosses(P,13,20.)+.35*bosses(P,34,4.),.16,.34); boue=np.maximum.reduce([(1-st(z+g*.10,.10,.40))*.90,(1-st(z+g*.12,.33,.55))*ec*.95,st(-nz,.3,.9)*.35,ec*st(u,.45,.75)*tete*.55,ec*(1-st(z,.62,.87))*.35])
    mel(C,boue,(.125,.082,.052)); mel(S,boue*.92,(.185,.125,.078)); return C,S
def peau_porc(nom='peau-porc'):
    m,t,p=nt(nom); a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='robe'; k=a.outputs['Color']; n1,n2,n3=bruitr(t,16,4),bruitr(t,75,3),bruitr(t,210,2)
    k=mixc(t,plage(t,n1,.30,.70,.0,1.),mixc(t,1.0,k,(.80,.76,.74),'MULTIPLY'),mixc(t,1.0,k,(1.14,1.12,1.10),'MULTIPLY')); k=mixc(t,plage(t,n2,.40,.62,.30,0),k,mixc(t,1.0,k,(.66,.55,.50),'MULTIPLY'))
    ao=t.nodes.new('ShaderNodeAmbientOcclusion'); ao.samples=4; ao.only_local=True; ao.inputs['Distance'].default_value=.05; k=mixc(t,plage(t,ao.outputs['AO'],.30,.92,.62,0),k,mixc(t,1.0,k,(.42,.27,.23),'MULTIPLY')); L(t,k,p.inputs['Base Color'])
    p.inputs['Subsurface Weight'].default_value=.16; p.inputs['Subsurface Radius'].default_value=(.040,.013,.007); p.inputs['Subsurface Scale'].default_value=.5; L(t,plage(t,n2,.3,.7,.62,.44),p.inputs['Roughness']); p.inputs['Specular IOR Level'].default_value=.34; relief(t,p,(n1,.22,.008),(n2,.30,.0035),(n3,.22,.0012)); return m
def matiere_soies():
    m,t,p=nt('soies'); a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='teinte'; L(t,a.outputs['Color'],p.inputs['Base Color']); p.inputs['Roughness'].default_value=.46; p.inputs['Specular IOR Level'].default_value=.45
    tr=t.nodes.new('ShaderNodeBsdfTranslucent'); L(t,a.outputs['Color'],tr.inputs[0]); mx=t.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.28; o=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0]; L(t,p.outputs[0],mx.inputs[1]); L(t,tr.outputs[0],mx.inputs[2]); L(t,mx.outputs[0],o.inputs[0]); return m
def oreille(k,mat,leger=False):
    """à demi tombante : elle monte de côté, s'élargit, puis se couche vers l'avant ; creuse, bord ourlé"""
    from scipy.interpolate import PchipInterpolator as Pc
    H=BC.tete_(BC.COCHON); s,z=H(.030,.050); n,m=(30,19) if not leger else (6,5); f=np.linspace(0,1,n)**.92; T0=unit(np.array([.70,-.40,.60])); N0=np.array([-.05,-.80,-.55]); N0=unit(N0-T0*(N0@T0)); th=(-.30+1.45*f**1.35) if k>0 else (-.32+1.18*f**1.6)
    Tg=T0*np.cos(th)[:,None]+N0*np.sin(th)[:,None]; N=N0*np.cos(th)[:,None]-T0*np.sin(th)[:,None]; B=np.cross(Tg,N); df=np.diff(f,prepend=0.)[:,None]; Q=np.array([.060,-s,z])+np.cumsum(Tg*df,0)*.300
    l=Pc([0,.10,.25,.42,.60,.78,.92,1],[.048,.066,.095,.108,.092,.056,.024,.003])(f); cr=Pc([0,.2,.5,1],[1.0,.72,.42,.24])(f); h=np.linspace(-1,1,m); on=.007*np.sin(f*15+1)*f*(1-f)*4
    G_=Q[:,None]+B[:,None]*(h[None,:,None]*(l*(1-.18*cr))[:,None,None])+N[:,None]*((np.abs(h)**1.8)[None,:]*(l*cr*.62)[:,None]+(np.abs(h)**3)[None,:]*on[:,None])[...,None]
    ep=(.0065*(1-.45*np.abs(h)[None,:]**2)*(1-.40*f)[:,None])[...,None]; de=G_-N[:,None]*ep; vs=np.concatenate([de.reshape(-1,3),G_.reshape(-1,3)]); o=n*m; fs=[]
    for i in range(n-1):
        for j in range(m-1): a=i*m+j; fs+=[(a,a+1,a+m+1,a+m),(o+a,o+a+m,o+a+m+1,o+a+1)]
        for j,s_ in((0,1),(m-1,-1)): a=i*m+j; q=(a,a+m,o+a+m,o+a); fs.append(q if s_>0 else q[::-1])
    a=(n-1)*m; fs+=[(a+j,a+j+1,o+a+j+1,o+a+j) for j in range(m-1)]; vs=vs*np.array([k,1,1]); fs=fs if k<0 else [q[::-1] for q in fs]
    ob=objet('oreille',vs.tolist(),fs,mat); C=np.tile(np.array((.500,.270,.205)),(2*o,1)); t2=np.tile(np.repeat(f,m),2); hh=np.tile(np.tile(np.abs(h),n),2); sale=bosses(vs,30)*.5+.5; C*=(1-.28*t2-.20*hh**3-.25*sale)[:,None]; C[o:]=np.array((.440,.225,.185))*(1-.55*(1-hh[o:])**1.5*(1-t2[o:]*.7))[:,None]
    if k>0: C[:o]=C[:o]*.12+np.array(ARDOISE)*.88; C[o:]=C[o:]*.55+np.array(ARDOISE)*.45
    ob.data.attributes.new('repos','FLOAT_VECTOR','POINT').data.foreach_set('vector',vs.astype('f4').ravel()); ob.data.color_attributes.new('robe','FLOAT_COLOR','POINT').data.foreach_set('color',np.c_[C,np.ones(len(C))].astype('f4').ravel())
    ob['dehors']=o; return ob
def oeil(k,bv,leger=False):
    """petit, sombre, humide, enfoncé ; deux paupières qui se rejoignent en amande"""
    H=BC.tete_(BC.COCHON); s,z=H(.335,.026); q,nn,*_=bv.ray_cast(V((.4*k,-s,z)),V((-k,0,0))); a,b=np.array(BC.COCHON['nuque']),np.array(BC.COCHON['nez']); d=unit(b-a); X=unit(np.array(nn)); Y=np.array([0,-d[0],d[1]]); Y=unit(Y-X*(X@Y)); Z=np.cross(X,Y); Z=Z*np.sign(Z[2]); r=.0150; c=np.array(q)-X*r*.40
    noir=m_uni('oeil-porc',(.030,.014,.008),.05,0,.5); O=[boule_('oeil',tuple(c),r,noir,(1,1,1),3 if not leger else 1)]
    if leger: return O
    mp,t,p=nt('paupiere-porc'); g=t.nodes.new('ShaderNodeAttribute'); g.attribute_name='robe'; L(t,g.outputs['Color'],p.inputs['Base Color']); p.inputs['Roughness'].default_value=.45; p.inputs['Subsurface Weight'].default_value=.1; p.inputs['Subsurface Radius'].default_value=(.02,.007,.004)
    for sg,ouv in((1,.44),(-1,.42)):
        n,m=9,17; vs=[]; C=[]
        for i in range(n):
            for j in range(m):
                y=(j/(m-1)*2-1)*1.18; lim=ouv*(max(0,1-(y/1.02)**2))**.6; e=lim+(1.75-lim)*(i/(n-1)); R=r*(1.10+.10*sin(min(1,i/2.)*pi/2)-.02*(i==0)); vs.append(c+R*(X*cos(e)*cos(y)+Y*sin(y)*cos(e*.55)+Z*sg*sin(e)*cos(y*.6))); C.append((.07,.035,.028) if i==0 else (.21,.115,.088) if i<3 else (.30,.170,.128))
        fs=[(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j) for i in range(n-1) for j in range(m-1)]; o=objet('paupiere',vs,fs,mp); o.data.color_attributes.new('robe','FLOAT_COLOR','POINT').data.foreach_set('color',np.c_[np.array(C),np.ones(len(C))].astype('f4').ravel()); O.append(o)
    return O
def queue(mat,leger=False):
    P=[]
    for t in np.linspace(0,1,34):
        if t<.32: q=t/.32; P.append((0,.672+.070*q,.757-.030*q**2-.004*q))
        else: q=(t-.32)/.68; a=2*pi*1.12*q; r=.036*(1-.15*q); P.append((r*sin(a),.742+.030*q,.723-r*(1-cos(a))-.012*q))
    o=maille(tube('queue',P,lambda t:.0120*(1-t)**.7+.0036,mat,res=5 if not leger else 0)); n=len(o.data.vertices); o.data.color_attributes.new('robe','FLOAT_COLOR','POINT').data.foreach_set('color',np.tile(np.array((.47,.255,.19,1),'f4'),n)); return o,P[-1]
class Soies:
    """le pelage : chaque soie garde sa place dans sa facette de peau, et la suit quand la bête bouge"""
    PTS=5; VAR=1.; RACINE=.72; TOUFFES=None; CHROMA=.05; ETAL=(.70,1.28)      # VAR : la force des taches d'une mèche à l'autre ; RACINE : l'ombre au pied du poil ; TOUFFES=(écart, serrage) : les pointes voisines se rejoignent en mèches
    def __init__(so,surfaces,mat,graine=11,dru=float(os.environ.get('DRU','1'))):
        """surfaces : (objet, sommets au repos, facettes, couleur des soies par sommet, fonction(points, normales) -> densité, longueur, sens, redressement)"""
        R=np.random.default_rng(graine); so.S=[]; TE=[]; RA=[]; K=so.PTS; tt=np.linspace(0,1,K)
        for ob,P,F,S,regle in surfaces:
            F=np.array([(f[0],f[i],f[i+1]) for f in F for i in range(1,len(f)-1)]); a,b,c=(P[F[:,i]] for i in range(3)); g=np.cross(b-a,c-a); ar=np.linalg.norm(g,axis=1)/2; nn=unit(g); ce=(a+b+c)/3; de,lo,se,re=regle(ce,nn); q=ar*de; n=R.poisson(q*dru); i=np.repeat(np.arange(len(F)),n); m=len(i)
            u,v=R.random((2,m)); k=u+v>1; u[k],v[k]=1-u[k],1-v[k]; ra=a[i]+(b[i]-a[i])*u[:,None]+(c[i]-a[i])*v[:,None]; N=nn[i]; D=se[i]+R.normal(size=(m,3))*.13; D=unit(D-(D*N).sum(1,keepdims=True)*N); L_=lo[i]*R.uniform(.62,1.25,m); rd=re[i]*R.uniform(.6,1.5,m)
            # la courbe : elle sort de la peau, puis se couche ; quelques mèches s'écartent ensemble
            me=bosses(ra[:]*1.,38,5.)[:,None]*np.clip(L_/.045,.55,1.15)[:,None]; Y=np.cross(N,D); Q=[]
            for t in tt: Q.append((D*t+Y*me*t*t*.6)*L_[:,None]+N*(rd*L_*(t-.62*t*t))[:,None])
            Q=np.stack(Q,1); cl=1.
            if so.TOUFFES and m:
                from scipy.spatial import cKDTree
                pas,ser=so.TOUFFES; ce_=ra[R.choice(m,max(1,int(ar.sum()/pas**2)),replace=False)]; _,j=cKDTree(ce_).query(ra); vm=ce_[j]-ra; vm-=N*(vm*N).sum(1,keepdims=True); kk=np.clip(L_/.045,0,1.2)[:,None]*ser; Q=Q+(vm*kk)[:,None]*(tt[None,:,None]**1.1); s1,s2=R.uniform(.78,1.24,len(ce_)),R.normal(0,.15,(len(ce_),3)); Q=Q*s1[j][:,None,None]; w_=s2[j]; w_=w_-N*(w_*N).sum(1,keepdims=True); Q=Q+(w_*L_[:,None])[:,None]*(tt[None,:,None]**1.6); cl=R.uniform(.86,1.13,len(ce_))[j][:,None]
            E1,E2=b[i]-a[i],c[i]-a[i]; G=np.stack([E1,E2,N],2); so.S.append((ob,F[i],u,v,np.einsum('nij,nkj->nki',np.linalg.inv(G),Q),np.linalg.norm(Q[:,-1],axis=1))); k=(S(ra) if callable(S) else S[F[i]].mean(1))*R.uniform(*so.ETAL,(m,1))*R.normal(1,so.CHROMA,(m,3))*cl*(1+so.VAR*(.42*bosses(ra*np.array([1,.45,1]),26,2.)+.30*bosses(ra,9,6.)))[:,None]; TE.append(np.clip(k,.004,.95)); RA.append(np.outer(np.full(m,1.)*R.uniform(.75,1.2,m),(1-tt**2.2)*.9+.1))
        so.n=sum(len(q[2]) for q in so.S); cu=bpy.data.hair_curves.new('soies'); cu.add_curves([K]*so.n); so.cu=cu; so.ob=bpy.data.objects.new('soies',cu); bpy.context.scene.collection.objects.link(so.ob); cu.materials.append(mat); te=np.repeat(np.concatenate(TE),K,0)*(1.18-(1.18-(so.RACINE+(.86-so.RACINE)*np.clip((.040-np.repeat(np.concatenate([q[5] for q in so.S]),K))/.028,0,1) if so.TOUFFES else so.RACINE))*(1-np.tile(np.linspace(0,1,K),so.n)))[:,None]
        cu.attributes.new('teinte','FLOAT_COLOR','POINT').data.foreach_set('color',np.c_[te,np.ones(len(te))].astype('f4').ravel()); so.ra=np.concatenate(RA).ravel(); so.gros(.00068)
        bpy.context.scene.cycles_curves.shape='RIBBONS'; bpy.context.scene.cycles_curves.subdivisions=2
    def gros(so,r): a=so.cu.attributes.get('radius') or so.cu.attributes.new('radius','FLOAT','POINT'); a.data.foreach_set('value',(so.ra*r).astype('f4'))
    def rubans(so,r):
        """les mêmes soies en rubans de facettes, à plat sur la peau : de quoi les photographier dans l'image d'un modèle léger"""
        K=so.PTS; Q=np.empty(so.n*K*3,'f4'); so.cu.position_data.foreach_get('vector',Q); Q=Q.reshape(-1,K,3).astype(float); N=[]
        for ob,F,u,v,_,_ in so.S: P=np.array([p.co for p in ob.data.vertices]); a,b,c=(P[F[:,i]] for i in range(3)); N.append(unit(np.cross(b-a,c-a)))
        T_=unit(np.gradient(Q,axis=1)); L_=unit(np.cross(T_,np.concatenate(N)[:,None])); w=(so.ra.reshape(-1,K)*r)[...,None]; X=np.stack([Q-L_*w,Q+L_*w],2).reshape(-1,3); h=(np.arange(so.n)[:,None]*K+np.arange(K-1)[None]).ravel()*2; fs=np.stack([h,h+1,h+3,h+2],1); me=bpy.data.meshes.new('rubans'); me.vertices.add(len(X)); me.vertices.foreach_set('co',X.astype('f4').ravel()); me.loops.add(fs.size); me.loops.foreach_set('vertex_index',fs.ravel().astype('i4')); me.polygons.add(len(fs)); me.polygons.foreach_set('loop_start',np.arange(len(fs),dtype='i4')*4); me.update(calc_edges=True)
        te=np.empty(so.n*K*4,'f4'); so.cu.attributes['teinte'].data.foreach_get('color',te); me.color_attributes.new('teinte','FLOAT_COLOR','POINT').data.foreach_set('color',np.repeat(te.reshape(-1,4),2,0).ravel()); me.materials.append(so.cu.materials[0]); o=bpy.data.objects.new('rubans',me); bpy.context.scene.collection.objects.link(o); return o
    def pose(so):
        bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); W=[]
        for ob,F,u,v,Q,l0 in so.S:
            e=ob.evaluated_get(dg); me=e.to_mesh(); P=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',P); P=P.reshape(-1,3).astype(float); e.to_mesh_clear(); a,b,c=(P[F[:,i]] for i in range(3)); E1,E2=b-a,c-a; N=unit(np.cross(E1,E2)); X=Q[:,:,:1]*E1[:,None]+Q[:,:,1:2]*E2[:,None]+Q[:,:,2:]*N[:,None]; l=np.linalg.norm(X[:,-1],axis=1); X*=np.clip(1.08*l0/np.maximum(l,1e-6),0,1)[:,None,None]; W.append((a+E1*u[:,None]+E2*v[:,None]+N*.0006)[:,None]+X)   # la peau s'étire, pas le poil
        so.cu.position_data.foreach_set('vector',np.concatenate(W).astype('f4').ravel()); so.cu.update_tag()
def regle_corps(P,n):
    x,s,z=P[:,0],-P[:,1],P[:,2]; u,w=repere_tete(P); te=st(u,-.05,.15)*(s>.62); pa=(1-st(z,.29,.45))*(1-te); dos=st(n[:,2],.35,.85)*(1-te)*(1-pa); ve=st(-n[:,2],.25,.8)*(1-pa)*(1-te); d=np.array(BC.COCHON['nuque'])-np.array(BC.COCHON['nez']); d=unit(d)
    de=25000*(1-.55*ve)*(1+.35*dos)*(1-.35*te)*(1-st(u,.72,.93)*te*.93)*(1-st(u,.945,.96)*te); de[(z<.075)]*=.2; lo=.036+.013*dos*st(s,-.55,-.1)-.012*ve; lo=lo*(1-pa)+.021*pa; lo=lo*(1-te)+(.026-.014*st(u,.25,.7))*te
    se=np.stack([np.zeros(len(P)),np.full(len(P),1.),-.30-.45*np.abs(n[:,0])],1); jb=np.stack([np.zeros(len(P)),np.full(len(P),.30),np.full(len(P),-1.)],1); tt_=np.stack([np.sign(x)*.12,np.full(len(P),-d[0]),np.full(len(P),d[1])],1); se=se*(1-pa[:,None])+jb*pa[:,None]; se=se*(1-te[:,None])+tt_*te[:,None]
    return de,lo,unit(se),.42+.30*dos-.12*te-.10*pa
def regle_queue(P,n):
    d=np.stack([np.zeros(len(P)),np.full(len(P),.5),np.full(len(P),-1.)],1); return np.full(len(P),60000.),np.full(len(P),.016),unit(d),np.full(len(P),.30)
def regle_oreille(ob,k):
    o=ob['dehors']; H=BC.tete_(BC.COCHON); s,z=H(.030,.050); p0=np.array([k*.060,-s,z])
    def f(P,n):
        d=P-p0; t=np.linalg.norm(d,axis=1)/.29; de=np.full(len(P),52000.)*(1-.25*np.clip(t,0,1))*np.where(st(P[:,2]-P[:,2].min(),0,.01)*0+(n[:,2]>-.15),1.,.35); return de,.017+.012*(1-t),unit(d+np.array([0,0,.02])),np.full(len(P),.35)
    return f
