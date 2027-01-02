# cheval.py : la monture. Le corps de cheval_corps.py, cousu au squelette d'allures.py, avec sa robe, ses sabots, ses yeux, ses crins.
#   H=cheval(X,'bai')          H : même forme que l'« anatomie » d'un humain (P, F, W, N, B, arm) ; peau() et bande() y taillent donc le harnais
#   pose_cheval(H,q)           q : une pose d'allures.py
from tenues import *; import allures as AL, gestes as G, cheval_corps as CC
ICI=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROBES=dict(bai=dict(poil=(.200,.074,.026),noir=(.014,.010,.009),crin=(.016,.011,.009),chaussettes=('ar_l',),liste=.9,mufle=(.030,.022,.020)),
 alezan=dict(poil=(.300,.110,.034),noir=(.170,.058,.020),crin=(.40,.190,.070),chaussettes=('av_l','av_r','ar_l','ar_r'),liste=1.25,mufle=(.130,.060,.046)),
 gris=dict(poil=(.600,.585,.560),noir=(.150,.150,.160),crin=(.62,.60,.56),chaussettes=(),liste=0.,mufle=(.060,.055,.060),pommele=(.300,.305,.330)),
 noir=dict(poil=(.030,.021,.018),noir=(.010,.008,.008),crin=(.014,.011,.011),chaussettes=('av_r','ar_l','ar_r'),liste=1.0,mufle=(.022,.018,.018)))
def corps_leger(n=30000):
    """le corps allégé et ses poids par os, calculés une fois (perso/cheval-poids.npz)"""
    f=f'{ICI}/perso/cheval-poids.npz'; src=f'{ICI}/perso/cheval.npz'
    if not os.path.exists(src): import subprocess; subprocess.check_call([sys.executable,f'{ICI}/scripts/cheval_corps.py'])
    if os.path.exists(f) and os.path.getmtime(f)>max(os.path.getmtime(src),os.path.getmtime(AL.__file__)): d=np.load(f); return d['P'].astype(float),d['F'],d['W'].astype(float),[str(x) for x in d['N']]
    d=np.load(src); B=AL.os_du_cheval(); sc=bpy.context.scene; me=bpy.data.meshes.new('c'); me.from_pydata(d['P'].tolist(),[],d['F'].tolist()); o=bpy.data.objects.new('c',me); sc.collection.objects.link(o); m=o.modifiers.new('d','DECIMATE'); m.ratio=n/len(d['F']); m.use_symmetry=True; m.symmetry_axis='X'
    dg=bpy.context.evaluated_depsgraph_get(); m2=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=m2; ad=bpy.data.armatures.new('a'); arm=bpy.data.objects.new('a',ad); sc.collection.objects.link(arm); bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active=arm; bpy.ops.object.mode_set(mode='EDIT'); N=[b for b in G_ordre(B) if not(b=='Root' or b.startswith(('crin','oreille','sabot')) or b in('queue2','queue3','queue4'))]
    for b in N: e=ad.edit_bones.new(b); e.head,e.tail=V(B[b][0]),V(B[b][1])
    bpy.ops.object.mode_set(mode='OBJECT'); o.select_set(True); arm.select_set(True); bpy.context.view_layer.objects.active=arm; bpy.ops.object.parent_set(type='ARMATURE_AUTO'); P=np.array([v.co for v in m2.vertices]); F=np.array([tuple(p.vertices) for p in m2.polygons]); W=np.zeros((len(P),len(N))); g=[N.index(x.name) for x in o.vertex_groups]
    for i,v in enumerate(m2.vertices):
        for q in v.groups: W[i,g[q.group]]=q.weight
    vide=W.sum(1)<1e-6; print('poids : sommets orphelins',int(vide.sum())); 
    if vide.any(): from scipy.spatial import cKDTree; W[vide]=W[~vide][cKDTree(P[~vide]).query(P[vide])[1]]
    # une jambe ne tire pas sur l'autre
    for c,k in(('l',1),('r',-1)): W[np.ix_(P[:,0]*k<-.02,[i for i,x in enumerate(N) if x.endswith('_'+c)])]=0
    from scipy.sparse import coo_matrix,diags; e=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]); A=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(P),)*2).tocsr(); A=((A+A.T)>0).astype(float); A=diags(1/np.asarray(A.sum(1)).ravel())@A
    hc=[i for i,x in enumerate(N) if x.startswith('cuisse')]; W[:,hc]*=(1-st(P[:,2],1.22,1.44))[:,None]; hb=[i for i,x in enumerate(N) if x.startswith('bras')]; W[:,hb]*=(1-st(P[:,2],1.16,1.32))[:,None]; W/=np.maximum(W.sum(1,keepdims=True),1e-9)
    tr=st(P[:,2],.80,1.0)[:,None]   # le tronc et la racine des membres : des passages très doux ; le bas des jambes garde ses articulations nettes
    for i in range(70): fr=.6 if i<8 else .6*tr; W=W*(1-fr)+(A@W)*fr
    W/=W.sum(1,keepdims=True); bpy.data.objects.remove(o); bpy.data.objects.remove(arm); np.savez_compressed(f,P=P.astype('f4'),F=F.astype('i4'),W=W.astype('f4'),N=np.array(N)); return P,F,W,N
def G_ordre(B): from humain import ordre; return ordre(B)
def fusion(*a): return np.maximum.reduce(a)
def robe_(nom,R):
    """le poil : court, couché, un reflet long au soleil ; la couleur de chaque point est calculée dans teinte_corps"""
    m,t,p=nt('robe-'+nom); a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='robe'; k=a.outputs['Color']; n=bruitr(t,7,4); k=mixc(t,plage(t,n,.35,.65,0,.28),k,(.5,.5,.5),'SOFT_LIGHT') if 0 else mixc(t,plage(t,n,.30,.70,.0,1.),mixc(t,1.0,k,(.80,.77,.75),'MULTIPLY'),mixc(t,1.0,k,(1.16,1.17,1.20),'MULTIPLY'))
    if 'pommele' in R:   # les pommelures du gris : des ronds clairs cernés de sombre, sur le ventre, l'épaule et la croupe
        c=cellules(t,11,'SMOOTH_F1',.85); f=t.nodes.new('ShaderNodeAttribute'); f.attribute_name='pommele'; q=t.nodes.new('ShaderNodeMath'); q.operation='MULTIPLY'; L(t,plage(t,c,.30,.62,0,1),q.inputs[0]); L(t,f.outputs['Fac'],q.inputs[1]); k=mixc(t,q.outputs[0],k,R['pommele'])
    clair=sum(R['poil'])/3>.30      # sur un cheval blanc, un pli noirci se lit comme une tache
    poil=bruitr(t,150,2,(1,.16,.22)); k=mixc(t,plage(t,poil,.35,.65,0,1),mixc(t,1.0,k,(.86,.85,.84),'MULTIPLY'),k); k=dessus(t,k,tuple(min(1,x*1.9+.012) for x in R['poil']),.22); k=mixc(t,1.0,creuse(t,k,.22,.60,tuple(x*(.72 if clair else .30) for x in R['poil'])),(1,1,1),'MULTIPLY'); L(t,creuse(t,k,.03,.75,tuple(x*(.62 if clair else .12) for x in R['poil'])),p.inputs['Base Color'])
    L(t,plage(t,n,.3,.7,.46,.36),p.inputs['Roughness']); p.inputs['Specular IOR Level'].default_value=.42; p.inputs['Sheen Weight'].default_value=.16; p.inputs['Sheen Roughness'].default_value=.35; p.inputs['Anisotropic'].default_value=.4; relief(t,p,(bruitr(t,9,3),.16,.010),(poil,.10,.0012)); return m
def teinte_corps(P,R):
    """la robe point par point : extrémités noires, balzanes, mufle, liste, ventre plus clair"""
    from mathutils import noise; g=np.array([noise.noise(V(p*9)) for p in P])*.045; x,s,z=P[:,0],-P[:,1],P[:,2]; po,no,mu=(np.array(R[k]) for k in('poil','noir','mufle')); C=np.tile(po,(len(P),1)); mel=lambda k,c:C.__setitem__(slice(None),C*(1-k[:,None])+np.array(c)*k[:,None]); so=lambda v,a,b:st(v,a,b)
    dos=so(z,1.40,1.56)*so(s,-.95,-.6)*(1-so(s,.55,.75)); mel(dos*.30,po*.55); mel((1-so(z,.86,1.02))*so(z,.80,.84)*(np.abs(s)<.6)*.35,po*1.45+.01); mel((1-so(z+g,.56,.84))*(1 if R.get('pommele') is None else .55),no)        # le bas des membres
    a,b=np.array(CC.OS['nuque']),np.array(CC.OS['nez']); d=(b-a)/np.linalg.norm(b-a); n=np.array([-d[1],d[0]]); u=((s-a[0])*d[0]+(z-a[1])*d[1])/np.linalg.norm(b-a); w=(s-a[0])*n[0]+(z-a[1])*n[1]; tete=(s>1.0)&(z>1.40)
    mel(so(u+g,.70,.90)*tete,mu); mel(so(u,.80,.93)*(np.abs(x)<.03)*tete*.35,(.28,.15,.13)); oe=np.exp(-(((u-.185)/.07)**2+((w-.050)/.040)**2))*(np.abs(x)>.05)*tete; mel(np.clip(oe*1.1,0,.85),no)
    if R['liste']:   # l'étoile et la liste, au milieu du chanfrein
        lg=.030*R['liste']*(1-.45*so(u,.25,.55))+.012*np.sin(u*19)*.4+g*.12; k=(1-so(np.abs(x),lg*.8,lg*1.25))*so(u,.08,.16)*(1-so(u,.80,.88))*(w>.01)*tete; mel(k,(.78,.75,.70))
    for m in R['chaussettes']: c=(1 if m.endswith('l') else -1); av=m.startswith('av'); h=.36 if av else .44; k=(x*c>0)*((s>0) if av else (s<0))*(1-so(z+g*1.4,h-.05,h)); mel(k,(.76,.73,.68))
    pom=so(z,.92,1.10)*(1-so(s,.75,1.0))*(.55+.45*so(-s,.1,.5)); return C,pom
def fuseaux(nom,traj,mat,r,poids,arm,K=4,graine=1,plat=.6):
    """des mèches : traj = liste de courbes (n points) ; un seul maillage, chacune sa teinte ; poids(point, t) -> {os: part}"""
    R=random.Random(graine); T=np.array(traj); m,n,_=T.shape; tg=np.gradient(T,axis=1); tg/=np.maximum(np.linalg.norm(tg,axis=2,keepdims=True),1e-9); u=np.cross(tg,np.array([.31,.17,.94])); u/=np.linalg.norm(u,axis=2,keepdims=True); w=np.cross(tg,u); s=np.linspace(0,1,n); pr=(r*(np.minimum(1,.55+s*2.2)*(1-s**3)+.06))[None,:,None]*np.array([R.uniform(.75,1.25) for _ in range(m)])[:,None,None]
    a=2*pi*np.arange(K)/K; Vt=np.stack([T+(u*cos(x)*1.3+w*sin(x)*plat)*pr for x in a],2).reshape(-1,3); q=np.arange(m)[:,None,None]*n*K; i=np.arange(n-1)[None,:,None]*K; j=np.arange(K)[None,None,:]; j2=(j+1)%K; F=np.stack([q+i+j,q+i+j2,q+i+K+j2,q+i+K+j],-1).reshape(-1,4); o=objet(nom,Vt.tolist(),F.tolist(),mat)
    te=np.clip(np.array([R.random() for _ in range(m)])[:,None]*.75+s[None]*.25,0,1); o.data.attributes.new('teinte','FLOAT','POINT').data.foreach_set('value',np.repeat(te.reshape(-1),K).astype('f4')); G_={}
    for i,c in enumerate(T):
        for k in range(n):
            for b,v in poids(c[k],s[k]).items():
                if v>.01: G_.setdefault(b,[]).append(((i*n+k)*K,v))
    for b,l in G_.items():
        g=o.vertex_groups.new(name=b)
        for i0,v in l: g.add(list(range(i0,i0+K)),float(v),'REPLACE')
    o.data.attributes.new('repos','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array(Vt,dtype='f4').ravel()); md=o.modifiers.new('os','ARMATURE'); md.object=arm; return o
def crins(H,X,mat,cote=-1,long=1.,dru=1.,graine=5):
    """crinière tombant d'un côté, toupet, queue"""
    from mathutils.bvhtree import BVHTree; arm=H['arm']; R=random.Random(graine); bv=BVHTree.FromPolygons([V(p) for p in H['P']],[list(map(int,f)) for f in H['Ft']]); O=[]
    def dehors(p,d):
        q=bv.find_nearest(V(p)); v=V(p)-q[0]; return np.array(q[0]+q[1]*d) if v.dot(q[1])<d else p
    def haut(s): q=bv.ray_cast(V((0,-s,2.4)),V((0,0,-1))); return q[0].z
    cous=lambda s:{'cou1':float(1-st(s,.66,.80)),'cou2':float(st(s,.66,.80)*(1-st(s,.86,.98))),'cou3':float(st(s,.86,.98))}
    L_=[]
    for i in range(int(760*dru)):
        t=R.random()**.92; s=.50+.60*t; z=haut(s)-.004; p=np.array([R.gauss(0,.009),-s,z]); c=cote if R.random()<.90 else -cote; lg=(.17+.17*sin(pi*min(1,t*.95+.08)))*long*R.uniform(.70,1.15)*(1 if c==cote else .6); d=np.array([c*.55,R.gauss(.12,.13),.50]); q=[p]
        for k in range(8): d=d+np.array([c*.10,.02,-.42]); d/=np.linalg.norm(d); p=dehors(p+d*lg/8,.005+.020*R.random()); q.append(p)
        L_.append(q)
    def pm(p,u): b=cous(-p[1]); return {**{k:v*(1-u*.8) for k,v in b.items()},**{'crin'+k[-1]:v*u*.8 for k,v in b.items()}}
    O.append(fuseaux('criniere',L_,mat,.0088,pm,arm,graine=graine))
    L_=[]   # le toupet, entre les oreilles
    for i in range(int(46*dru)):
        p=np.array([R.gauss(0,.022),-1.085+R.uniform(-.015,.015),2.055]); d=np.array([p[0]*4+R.gauss(0,.12),-.75,.35]); q=[p]; lg=.20*long*R.uniform(.7,1.15)
        for k in range(8): d=d+np.array([0,-.10,-.32]); d/=np.linalg.norm(d); p=dehors(p+d*lg/8,.006); q.append(p)
        L_.append(q)
    O.append(fuseaux('toupet',L_,mat,.0070,lambda p,u:{'tete':1.},arm,graine=graine+1))
    L_=[]; Q=np.array([CC.OS['queue%d'%i] for i in range(1,6)])   # la queue : le fouet court le long des os, les crins tombent plus bas
    for i in range(int(520*dru)):
        a=R.random()**1.35*.55; k=a*4; j=min(3,int(k)); b=Q[j]+(Q[j+1]-Q[j])*(k-j); an=R.uniform(0,2*pi); w=.020*(1-a*.5); p=np.array([cos(an)*w,-b[0]+math.sin(an)*w*.6,b[1]]); lg=(1.02-a*.62)*long*R.uniform(.72,1.0); q=[p]; dx,dy=R.gauss(0,.055),R.gauss(.0,.05)
        for n in range(8):
            u=(n+1)/8; kk=min(3.999,(a+(1-a)*u)*4); jj=int(kk); d=Q[jj+1]-Q[jj]; d=d/np.linalg.norm(d); vv=np.array([cos(an)*.30*(1-u)**1.5+dx*2.2*(.5-u)+R.gauss(0,.02),-d[0]+math.sin(an)*.22*(1-u)+dy,d[1]]); vv/=np.linalg.norm(vv); p=p+vv*lg/8; q.append(p)
        L_.append(q)
    def pq(p,u):
        k=np.clip((1.43-p[2])/(1.43-.62)*4,0,3.999); j=int(k); f=k-j; w={f'queue{j+1}':1-abs(f-.5)}
        if f>.5 and j<3: w[f'queue{j+2}']=f-.5
        if f<.5: w[f'queue{j}' if j else 'bassin']=.5-f
        return w
    O.append(fuseaux('queue',L_,mat,.0088,pq,arm,graine=graine+2)); return O
def sabot(x,s,coul,mat,dx=0):
    """la corne : évasée, inclinée, un bourrelet de poils au-dessus, le dessous plat"""
    n=22; vs=[]; pr=[(.000,.066,.0),(.010,.067,-.003),(.040,.061,-.018),(.072,.053,-.036),(.090,.050,-.044),(.100,.044,-.050)]
    for z,r,d in pr:
        for j in range(n): a=2*pi*j/n; f=1 if cos(a)>0 else .80; vs.append((x+r*.92*math.sin(a),-(s+d-.052+r*1.04*cos(a)*f),z))
    fs=[(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n) for i in range(len(pr)-1) for j in range(n)]+[tuple(range(n)),tuple(range((len(pr)-1)*n,len(pr)*n))[::-1]]; return objet('sabot',vs,fs,mat)
def poil_ras(nom,c,fond):
    """un poil court et serré ; le creux du cornet est sombre et rosé"""
    m,t,p=nt(nom); n=bruitr(t,34,4,(1,1,.22),.7); k=ramp(t,n,[(.28,tuple(x*.66 for x in c)),(.52,c),(.76,tuple(min(1,x*1.12) for x in c))]); k=creuse(t,k,.045,.92,tuple(x*.30 for x in fond)); L(t,creuse(t,k,.018,.70,tuple(x*.16 for x in fond)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.75; p.inputs['Specular IOR Level'].default_value=.2; relief(t,p,(n,.35,.0025)); return m
def oreille(k,m_dehors,m_dedans):
    """une oreille en cornet, ouverte vers l'avant et le côté"""
    n,m=11,9; vs=[]
    for i in range(n):
        t=i/(n-1); r=.026*(sin(pi*min(1,t*.80+.20))**.8)*(1-t**5)+.0010; z=.148*t; ouv=(2.0 if t<.15 else 2.6)
        for j in range(m): a=-pi+ouv/2+(2*pi-ouv)*j/(m-1); a+=pi; vs.append((r*math.sin(a)*1.0+.010*t*t*(-1),r*cos(a)*.95-.016*t*t,z))
    fs=[(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j) for i in range(n-1) for j in range(m-1)]; o=objet('oreille',vs,fs,m_dehors); s=o.modifiers.new('e','SOLIDIFY'); s.thickness=.006; s.offset=0; u=o.modifiers.new('s','SUBSURF'); u.levels=u.render_levels=1; o=maille(o)
    o.data.transform(M.Translation((.050*k,-1.085,2.018))@M.Rotation(radians_(-14),4,'X')@M.Rotation(radians_(13*k),4,'Y')@M.Rotation(radians_(-32*k),4,'Z')); return o
radians_=math.radians
def cheval(X,robe='bai',crin_cote=-1,long=1.,dru=1.):
    P,F,W,N=corps_leger(); R=ROBES[robe]; B=AL.os_du_cheval(); H=dict(P=P.copy(),W=W,N=N,B={n:[a.copy(),b.copy(),p] for n,(a,b,p) in B.items()},Ft=F,F=[('body',tuple(map(int,f))) for f in F],I={'body':np.arange(len(P))}); arm=squelette(H); arm.name='squelette-cheval'; O=[]
    m=robe_(robe,R); o=peau(H,'robe',lambda C,D:np.ones(len(C),bool),m,0,0); o.modifiers['os'].use_deform_preserve_volume=False; C,po=teinte_corps(P,R); Q=np.array([v.co for v in o.data.vertices]); a=o.data.color_attributes.new('robe','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[C,np.ones(len(C))].astype('f4').ravel()); o.data.attributes.new('pommele','FLOAT','POINT').data.foreach_set('value',po.astype('f4')); sm=o.modifiers.new('lisse','CORRECTIVE_SMOOTH'); sm.factor=.5; sm.iterations=6; sm.rest_source='ORCO'; O.append(o); H['robe']=o
    corne=cuir_('corne',(.080,.058,.042),.42,.5,.4); cclaire=cuir_('corne-claire',(.34,.255,.165),.42,.4,.4); fer=m_uni('fer-sabot',(.20,.20,.21),.4,1.)
    for c,k in(('l',1),('r',-1)):
        for g,x,s in(('av',AL.XAV,CC.OS['pince_av'][0]),('ar',AL.XAR,CC.OS['pince_ar'][0])): O.append(lie(sabot(x*k,s,None,cclaire if f'{g}_{c}' in R['chaussettes'] else corne),arm,f'sabot_{g}_{c}'))
    oeil=m_uni('oeil-cheval',(.012,.006,.004),.06,0,.6); pau=m_uni('paupiere',tuple(x*.7 for x in R['mufle']),.5); a_,b_=np.array(CC.OS['nuque']),np.array(CC.OS['nez']); d=(b_-a_)/np.linalg.norm(b_-a_); n=np.array([-d[1],d[0]]); hh=lambda t,e:a_+(b_-a_)*t+n*e; H['tete']=hh
    from mathutils.bvhtree import BVHTree; bv=BVHTree.FromPolygons([V(p) for p in P],[list(map(int,f)) for f in F])
    for k in(1,-1):
        s,z=hh(.195,.040); q=bv.ray_cast(V((.4*k,-s,z)),V((-k,0,0))); ce=q[0]+V((-k*.012,0,0)); O.append(lie(boule_('oeil',tuple(ce),.022,oeil,(.9,1.15,.95)),arm,'tete')); e=hh(.12,.075)
        for h0,ry_ in((.55,1.),(-.75,.8)):   # les paupières
            pts=[tuple(ce+V((k*(.0215-.35*abs(u)*.030),-(d[0]*u*.032),d[1]*u*.032))+V((0,-n[0]*h0*.021*(1-u*u),n[1]*h0*.021*(1-u*u)))) for u in np.linspace(-1,1,9)]; O.append(lie(maille(tube('paupiere',pts,.0052,pau,res=2)),arm,'tete'))
    mo=poil_ras('oreille-dehors',tuple(R['poil']),tuple(R['mufle'])); [O.append(lie(oreille(k,mo,mo),arm,'oreille_'+c)) for c,k in(('l',1),('r',-1))]
    cr=poil_('crin-'+robe,R['crin']); H['crin']=cr; O+=crins(H,X,cr,crin_cote,long,dru); H['O']=O; H['sq']=AL.Squelette(); H['bv']=bv; return H
class _C: pass
def pose_cheval(H,q):
    D,ph=H['sq'].pose(q); c=_C(); c.B=H['sq'].B; G.applique(H['arm'],c,D,ph); H['soies'].pose() if 'soies' in H else None; return D,ph
if __name__=='__main__':   # cheval.py <robe> <allure> <instant> <sortie.png> : quatre vues
    from PIL import Image; robe,al,t,out=sys.argv[1:5]; vide(); X=matieres_tenues(); H=cheval(X,robe); q=AL.pose_allure(al,float(t)) if al!='repos' else dict(oreille=4,crin=0,queue=(0,)*4); pose_cheval(H,q); sc=eclaire(int(os.environ.get('ECH','16')),4,False); appoint(); reflets(sc); sc.cycles.use_denoising=True; s_=objet('sol',[(-6,-6,0),(6,-6,0),(6,6,0),(-6,6,0)],[(0,1,2,3)],m_uni('pre',(.115,.150,.040),.95),False); I_=[]
    for i,(an,el,z0,la) in enumerate(((-90,6,1.0,3.1),(-35,12,1.0,3.1),(-45,40,.95,3.1),(-62,6,1.72,1.35))):
        a,e=map(math.radians,(an,el)); v=V((-math.sin(a)*cos(e),-cos(a)*cos(e),math.sin(e))); cd=bpy.data.cameras.new('c'); cd.type='ORTHO'; cd.ortho_scale=la; co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); co.location=V((0,-.25 if i<3 else -1.12,z0))+v*12; co.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler(); sc.camera=co; sc.render.resolution_x=780; sc.render.resolution_y=700; f=f'{out}_{i}.png'; sc.render.filepath=f; bpy.ops.render.render(write_still=True); I_.append(Image.open(f).convert('RGB')); os.remove(f)
    q=Image.new('RGB',(1560,1400)); [q.paste(k,((i%2)*780,(i//2)*700)) for i,k in enumerate(I_)]; q.save(out); print('FINI')
