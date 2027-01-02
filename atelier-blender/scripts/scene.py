# scene.py <sortie> <W> <H> <ech> [threads] : scène de référence « style du jeu »
import sys, time; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import pieces; from pieces import *
sortie,W,H,ECH=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); TH=int(sys.argv[5]) if len(sys.argv)>5 else 4
t0=time.time(); vide(); X=matieres_decor(); pieces.X=X; sc=bpy.context.scene; rng=np.random.default_rng(12)
# ---- relief : x vers la droite, y vers le fond. Mer à gauche au fond, anse devant à gauche
def lisse(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def bruit2(x,y,f,g=0):
    q=np.random.default_rng(g); s=0
    for k in range(5): a=q.uniform(0,tau); w=f*2**(k*.55); s=s+np.sin((x*cos(a)+y*sin(a))*w+q.uniform(0,tau))/(1.45**k)
    return s/3
def terre(x,y):   # >0 terre, <0 eau (distance approchée au rivage)
    mer=(x*.26-y*.97)+17.5+1.7*bruit2(x,y,.26,3)
    anse=np.hypot((x+13)*.72,(y+13.5)*1.0)-6.2+1.1*bruit2(x,y,.45,8)
    return np.minimum(mer,anse)
def haut(x,y):
    d=terre(x,y); z=np.where(d>0,.42*lisse(0,3.0,d),-1.7*lisse(0,4.5,-d)); return z+np.where(d>1.5,.10*bruit2(x,y,.35,4),0)
N=420; xs=np.linspace(-48,48,N); ys=np.linspace(-40,60,N); GX,GY=np.meshgrid(xs,ys); GZ=haut(GX,GY); D=terre(GX,GY)
vs=np.stack([GX,GY,GZ],-1).reshape(-1,3); idx=np.arange(N*N).reshape(N,N); fs=np.stack([idx[:-1,:-1],idx[:-1,1:],idx[1:,1:],idx[1:,:-1]],-1).reshape(-1,4)
me=bpy.data.meshes.new('sol'); me.from_pydata(vs.tolist(),[],fs.tolist()); sol=bpy.data.objects.new('sol',me); sc.collection.objects.link(sol)
for f in me.polygons: f.use_smooth=True
# chemins et usure : attributs peints
def seg(x,y,P):
    r=np.full_like(x,99.)
    for (a,b),(c,d) in zip(P[:-1],P[1:]): t=np.clip(((x-a)*(c-a)+(y-b)*(d-b))/((c-a)**2+(d-b)**2),0,1); r=np.minimum(r,np.hypot(x-a-t*(c-a),y-b-t*(d-b)))
    return r
CH=[[(-4,-26),(-3,-14),(-1,-6),(0,0),(4,6),(13,9),(20,9.5),(34,12)],[(-1,-6),(-8,-7),(-10,-8)],[(0,0),(-7,5),(-12,10)]]
ch=np.min([seg(GX+.6*bruit2(GX,GY,.5,2),GY+.6*bruit2(GX,GY,.5,5),c) for c in CH],0)
BAT=[(0,1.5,6.0),(-7.5,-1.5,3.6),(7.8,-3.6,3.4),(-7,8.5,3.4),(6,-12,4.2),(12.5,-12.5,4.2),(9.5,-19,4.2)]
us=np.clip(1.15-ch/1.5,0,1)
for (a,b,r) in BAT: us=np.maximum(us,np.clip((r-np.hypot(GX-a,GY-b))/1.6,0,.72))
us=np.maximum(us,np.clip(.8-np.abs(GX-15.4)/2.4,0,.6))
for nom,A in(('usure',us),('rive',np.clip(D/3.2,-1,1)*.5+.5)):
    at=me.attributes.new(nom,'FLOAT','POINT'); at.data.foreach_set('value',A.reshape(-1).astype(np.float32))
def m_sol():
    m,t,p=nt('sol');
    def att(n): a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name=n; return a.outputs['Fac']
    g=bruit(t,.16,6); g2=bruit(t,1.7,8); g3=bruit(t,11,5)
    h1=ramp(t,g2.outputs[0],[(.25,(.085,.125,.018)),(.5,(.135,.185,.028)),(.75,(.20,.24,.045))]); h2=ramp(t,g2.outputs[0],[(.25,(.18,.17,.040)),(.5,(.25,.225,.058)),(.75,(.33,.28,.085))]); herbe=mixc(t,plage(t,g.outputs[0],.44,.62,0,.85),h1,h2)
    terre_=ramp(t,g2.outputs[0],[(.28,(.16,.095,.045)),(.5,(.29,.185,.092)),(.75,(.42,.29,.155))]); sable=ramp(t,g3.outputs[0],[(.3,(.42,.30,.16)),(.7,(.58,.44,.25))])
    def ajoute(a,b,k): n=t.nodes.new('ShaderNodeMath'); n.operation='MULTIPLY_ADD'; L(t,b,n.inputs[0]); n.inputs[1].default_value=k; L(t,a,n.inputs[2]); return n.outputs[0]
    u=ajoute(att('usure'),g2.outputs[0],.75); c=mixc(t,plage(t,u,.72,.92,0,1),herbe,terre_)
    r=ajoute(att('rive'),g2.outputs[0],.22); c=mixc(t,plage(t,r,.70,.90,1,0),c,sable); c=mixc(t,plage(t,att('rive'),.44,.52,.55,0),c,(.17,.115,.055))
    L(t,creuse(t,c,.6,.35),p.inputs['Base Color']); L(t,plage(t,att('rive'),.47,.55,.35,.95),p.inputs['Roughness']); bosse(t,p,ajoute(g2.outputs[0],g3.outputs[0],.5),.55,.10); return m
me.materials.append(m_sol())
# ---- eau : couleur selon la profondeur, vagues, écume
def m_eau():
    m,t,p=nt('eau'); a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='prof'; pr=a.outputs['Fac']
    n=bruit(t,.9,4); ad=t.nodes.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; L(t,n.outputs[0],ad.inputs[0]); ad.inputs[1].default_value=.16; L(t,pr,ad.inputs[2])
    c=ramp(t,ad.outputs[0],[(.06,(.16,.40,.38)),(.24,(.035,.27,.38)),(.55,(.010,.125,.31)),(1,(.005,.060,.20))]); fo=bruit(t,3.2,7); f2=t.nodes.new('ShaderNodeMath'); f2.operation='MULTIPLY_ADD'; L(t,fo.outputs[0],f2.inputs[0]); f2.inputs[1].default_value=-.26; L(t,pr,f2.inputs[2]); ec=plage(t,f2.outputs[0],-.095,-.06,.92,0); L(t,mixc(t,ec,c,(.80,.88,.88)),p.inputs['Base Color'])
    p.inputs['Roughness'].default_value=.11; p.inputs['IOR'].default_value=1.33; L(t,plage(t,pr,.0,.16,.25,1),p.inputs['Alpha']); w=t.nodes.new('ShaderNodeTexNoise'); w.inputs['Scale'].default_value=1.5; w.inputs['Detail'].default_value=6; w.inputs['Distortion'].default_value=.6; co=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,.45,1); mp.inputs['Rotation'].default_value=(0,0,.65); L(t,co.outputs['Object'],mp.inputs[0]); L(t,mp.outputs[0],w.inputs[0]); bosse(t,p,w.outputs[0],.6,.16); return m
em=bpy.data.meshes.new('eau'); keep=D[:-1,:-1]<1.0; em.from_pydata((vs*[1,1,0]).tolist(),[],fs[keep.reshape(-1)].tolist()); at=em.attributes.new('prof','FLOAT','POINT'); at.data.foreach_set('value',np.clip(-D/7,0,1).reshape(-1).astype(np.float32)); eo=bpy.data.objects.new('eau',em); eo.location.z=.03; em.materials.append(m_eau()); sc.collection.objects.link(eo)
def zz(x,y): return float(haut(np.array([x]),np.array([y]))[0])
def met(C,x,y,a=0,s=1,dz=0): return pose_coll(C,(x,y,zz(x,y)+dz),a,s)
# ---- village
P=palais(X); Mz=maison(X); T=tour_mur(X); TC=tour_mur(X,1.7,6.4,True); CHM=champ(X); PO=ponton(X)
met(P,0,1.5,.0); met(Mz,-7.5,-1.5,.12); met(Mz,7.8,-3.6,-.10); met(Mz,-7,8.5,.2); met(CHM,6,-12,.04); met(CHM,12.3,-12.4,.0,.9); met(CHM,9.3,-18.6,.03,.95)
pose_coll(PO,(-9.4,-9.6,.06),-1.0);
# ---- rempart (le long de Y, à droite), du premier plan jusqu'à la mer
XM=16.6; YT=[-32,-18.5,-5,8.5,22]; pans={}
for i,y in enumerate(YT): met(T if i!=2 else TC,XM,y)
for a,b in zip(YT[:-1],YT[1:]): l=round(b-a-3.0,2); pans.setdefault(l,mur(X,l,f'mur{l}')); met(pans[l],XM,(a+b)/2)
# ---- figurines du jeu
FIG={}
def fig(n):
    if n not in FIG:
        with bpy.data.libraries.load(f'{S}/perso/{n}.blend') as (s,d): d.collections=[n]
        FIG[n]=bpy.data.collections[n]
    return FIG[n]
k=1.12
for i,y in enumerate(YT):
    if i==2: continue
    for (dx,dy) in((-.75,-.8),(.7,-.8),(.7,.75),(-.6,.8)): pose_coll(fig('archer_tir'),(XM+dx,y+dy,zz(XM,y)+5.47),pi/2+rng.uniform(-.2,.2),k)
for r in range(5):   # l'armée ennemie en rangs, tournée vers le mur
    for c in range(8): x=25+r*1.75+rng.normal()*.10; y=-6+c*1.45+rng.normal()*.10; met(fig(('garde_s','garde_s2')[(r+c)%2] if r<2 else ('lancier_s','lancier_s2')[(r+c)%2]),x,y,-pi/2+rng.normal()*.08,k)
for r in range(3):
    for c in range(5): met(fig(('lancier_s','lancier_s2')[(r+c)%2]),24.5+r*1.7+rng.normal()*.1,9+c*1.45+rng.normal()*.1,-pi/2+rng.normal()*.08,k)
for i in range(6): met(fig('champ_marche' if i%2 else 'champ_garde'),2.2+(i%3)*1.7,-6.4-(i//3)*1.8,.35+rng.normal()*.06,k*1.05)
for n,x,y,a in(('villageois',-3.2,-9.2,.6),('villageois',-4.6,-4.6,2.2),('paysan',5.2,-12.6,.5),('paysan',12.6,-13.2,-.8),('paysan',8.4,-18.9,1.4),('villageois',2.4,-15.6,-1.2),('villageois',10.9,-6.4,.9)): met(fig(n),x,y,a,k)
# ---- végétation
ARB={(g,i):groupe(f'a_{g}{i}',arbre(g,i,X)) for g in('pin','chene','olivier','cypres') for i in range(2)}; BUI=[groupe(f'bui{i}',arbre('buisson',i,X)) for i in range(3)]; ROC=[groupe(f'roc{i}',[rocher(i+4,X)]) for i in range(4)]
def libre(x,y,r):
    if terre(np.array([x]),np.array([y]))[0]<1.2+r*.4 or abs(x-XM)<2.0+r: return False
    if any(np.hypot(x-a,y-b)<q+r for a,b,q in BAT): return False
    if min(float(seg(np.array([x]),np.array([y]),c)[0]) for c in CH)<1.1+r: return False
    return not(22<x<36 and -9<y<23) and not(.8<x<8 and -10<y<-4.5)
pl=[]
def bosquet(cx,cy,n,e,genres):
    for _ in range(n*12):
        if n<=0: break
        x,y=cx+rng.normal()*e,cy+rng.normal()*e
        if libre(x,y,.7) and all(np.hypot(x-a,y-b)>1.55 for a,b in pl): met(ARB[(genres[rng.integers(len(genres))],rng.integers(2))],x,y,rng.uniform(0,tau),rng.uniform(.82,1.2),-.05); pl.append((x,y)); n-=1
bosquet(-4,12.5,14,3.2,('pin','pin','chene')); bosquet(9,14.5,14,2.8,('pin','chene')); bosquet(24,21,10,2.6,('pin','chene')); bosquet(33,17,8,3,('pin',)); bosquet(-3.5,-19,8,2.6,('chene','olivier')); bosquet(26,30,18,5,('pin',)); bosquet(24,-16,12,4,('chene','pin')); bosquet(3,9.5,4,2.2,('cypres',)); bosquet(-5.5,3.5,3,1.5,('cypres','olivier')); bosquet(34,-22,10,4,('pin','olivier')); bosquet(2,30,16,6,('pin','chene')); bosquet(14.0,-24,3,1.6,('olivier',))
for _ in range(260):
    x,y=rng.uniform(-22,40),rng.uniform(-28,34)
    if libre(x,y,.2): met(BUI[rng.integers(3)],x,y,rng.uniform(0,tau),rng.uniform(.45,1.05),-.05) if rng.random()<.32 else None
for _ in range(900):   # rochers le long du rivage
    x,y=rng.uniform(-34,30),rng.uniform(-24,50); d=terre(np.array([x]),np.array([y]))[0]
    if -.9<d<.7 and bruit2(np.array([x]),np.array([y]),.3,21)[0]>.12: pose_coll(ROC[rng.integers(4)],(x,y,zz(x,y)+.1),rng.uniform(0,tau),rng.uniform(.35,1.15))
for (x,y,s) in((XM-1.6,24.2,1.5),(XM+1.5,24.3,1.3),(XM,25.2,1.7),(XM-.4,26.6,1.1)): met(ROC[0],x,y,x,s)
T_=[touffe(X) for _ in range(3)];
for q,tf in enumerate(T_):
    n=8000; x=rng.uniform(-24,44,n); y=rng.uniform(-30,36,n); d=terre(x,y); iu=np.clip(((x+48)/96*(N-1)).astype(int),0,N-1); iv=np.clip(((y+40)/100*(N-1)).astype(int),0,N-1); ok=(d>1.6)&(us[iv,iu]<.25)&(bruit2(x,y,.6,30)>-.35); x,y=x[ok],y[ok]; seme([tf],np.stack([x,y,haut(x,y)-.01],-1),rng.uniform(.6,1.2,len(x)),rng.uniform(0,tau,len(x)),f'herbes{q}')
# ---- lumière chaude rasante, ombres bleutées
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(.42,.60,.95,1); bg.inputs[1].default_value=.62
so=bpy.data.lights.new('soleil','SUN'); so.energy=5.0; so.angle=.02; so.color=(1,.84,.62); o=bpy.data.objects.new('soleil',so); sc.collection.objects.link(o); o.rotation_euler=V((.62,.42,-.72)).to_track_quat('-Z','Y').to_euler()
# ---- caméra du jeu : parallèle, plongeante, de trois quarts
az,el=radians(-38) if 'radians' in globals() else -38*pi/180,40*pi/180; c=V((9.0,-.5,0)); d=V((sin(az)*cos(el),-cos(az)*cos(el),sin(el))); cd=bpy.data.cameras.new('cam'); cd.type='ORTHO'; cd.ortho_scale=46*(H/max(W,H)) if W>H else 49; cd.clip_end=400; co=bpy.data.objects.new('cam',cd); sc.collection.objects.link(co); co.location=c+d*120; co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); sc.camera=co
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=ECH; sc.cycles.use_adaptive_sampling=True; sc.cycles.adaptive_threshold=.03; sc.cycles.use_denoising=True; sc.cycles.max_bounces=4; sc.cycles.transparent_max_bounces=6; sc.render.threads_mode='FIXED'; sc.render.threads=TH
sc.view_settings.view_transform='AgX';
try: sc.view_settings.look='AgX - Medium High Contrast'
except Exception as e: print(e)
sc.view_settings.exposure=.30; sc.render.resolution_x=W; sc.render.resolution_y=H; sc.render.resolution_percentage=100; sc.render.filepath=sortie
print('SCENE prête %.1f s, %d objets'%(time.time()-t0,len(bpy.data.objects))); bpy.ops.render.render(write_still=True); print('FINI %.1f s'%(time.time()-t0))
