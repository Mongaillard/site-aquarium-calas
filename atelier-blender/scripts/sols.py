# sols.py <nom> [ech] [fils] : une nappe de sol raccordée bord à bord (herbe, herbe-sombre, terre, sable, eau)
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from studio import *; import pieces
nom=sys.argv[1]; ECH=int(sys.argv[2]) if len(sys.argv)>2 else 40; FILS=int(sys.argv[3]) if len(sys.argv)>3 else 1
N={'herbe':1024,'eau':1024}.get(nom,768); W=N/X2; D=W/sin(ELEV)   # côté du motif en mètres : largeur, profondeur
G={'herbe':11,'herbe-sombre':23,'terre':31,'sable':47,'eau':59}[nom]; q=np.random.default_rng(G); n=1024 if nom=='eau' else 512
fx=np.fft.fftfreq(n)*n/W; fy=np.fft.fftfreq(n)*n/D; FR=np.hypot(*np.meshgrid(fx,fy))
def b(cycles,larg=1.0,aniso=None):   # bruit périodique centré sur une fréquence (cycles par mètre) ; aniso : (serré, étiré, angle)
    F=FR
    if aniso: A,B=np.meshgrid(fx,fy); k,e,an=aniso; F=np.hypot((A*cos(an)+B*sin(an))/k,(-A*sin(an)+B*cos(an))*e)
    f=np.exp(-.5*((np.log(np.maximum(F,1e-6)/cycles))/larg)**2); f[0,0]=0; z=np.fft.ifft2(np.fft.fft2(q.normal(size=(n,n)))*f).real; return z/z.std()
def S_(z,a,c): t=np.clip((z-a)/(c-a),0,1); return t*t*(3-2*t)
def mel(a,c,t): return np.asarray(a)*(1-t[...,None])+np.asarray(c)*t[...,None]
def image(nomi,A,lin=False):
    A=np.asarray(A,np.float32); A=A if A.ndim==3 else np.repeat(A[...,None],3,2); P=np.ones((n,n,4),np.float32); P[...,:3]=A; im=bpy.data.images.new(nomi,n,n,float_buffer=True); im.colorspace_settings.name='Non-Color'; im.pixels.foreach_set(P.reshape(-1)); im.pack(); return im
vide(); sc=eclaire(ECH,FILS,False); X=matieres_decor(); pieces.X=X
grand,moyen,fin,grain=b(.16,.45),b(.7,.5),b(2.6,.5),b(7,.4)
if nom=='herbe': c=mel((.100,.165,.030),(.150,.198,.044),S_(grand+.5*moyen,-1.6,1.8)); c*= (1+.055*moyen+.07*fin+.06*grain)[...,None]; h=.022*moyen+.012*fin+.006*grain; T=(75,.10,(.095,.150,.024),(.140,.200,.036),(.200,.250,.058))
elif nom=='herbe-sombre': c=mel((.066,.130,.026),(.104,.160,.036),S_(grand+.5*moyen,-1.6,1.8)); c*=(1+.055*moyen+.07*fin+.06*grain)[...,None]; h=.022*moyen+.012*fin+.006*grain; T=(85,.13,(.066,.120,.020),(.100,.162,.028),(.150,.205,.044))
elif nom=='terre': c=mel((.230,.130,.062),(.330,.205,.105),S_(moyen+.6*fin+.5*grand,-1.8,1.9)); c*=(1+.05*fin+.07*grain)[...,None]; h=.018*moyen+.010*fin+.006*grain; T=(1.6,.12,(.13,.15,.03),(.24,.23,.06),(.36,.31,.11))
elif nom=='sable': c=mel((.45,.29,.135),(.56,.385,.195),S_(moyen+.5*grand+.35*fin,-1.7,1.8)); c*=(1+.03*fin+.05*grain)[...,None]; h=.012*moyen+.004*fin+.0035*grain+.006*b(1.7,.22,(1,2.6,1.25)); T=(.35,.12,(.25,.24,.07),(.40,.36,.13),(.52,.44,.20))
else: cr=lambda f,l,e,an: np.clip(1-np.abs(b(f,l,(1,e,an)))/1.5,0,1); v1,v2,v3=cr(.30,.30,1.7,1.25),cr(.80,.34,1.9,1.05),cr(1.9,.36,1.7,1.45); c=mel((.005,.080,.225),(.008,.105,.265),S_(grand,-1.8,1.8)); c=mel(c,(.045,.24,.42),.34*S_(v1,.55,1)*S_(moyen,-1.2,1)+.30*S_(v2,.6,1)*S_(b(.35),-.6,1.4)); c=mel(c,(.45,.70,.80),.36*S_(v2,.84,1)*S_(b(.5),.4,2.0)); h=.050*v1+.020*v2+.006*v3; T=None
m,t,p=nt('sol'); co=t.nodes.new('ShaderNodeTexCoord'); ic=t.nodes.new('ShaderNodeTexImage'); ic.image=image('coul',np.clip(c,0,1)); ih=t.nodes.new('ShaderNodeTexImage'); ih.image=image('haut',h-h.min()); 
for i in(ic,ih): i.interpolation='Cubic'; L(t,co.outputs['UV'],i.inputs[0])
L(t,ic.outputs[0],p.inputs['Base Color']); bo=t.nodes.new('ShaderNodeBump'); bo.inputs['Distance'].default_value=1; bo.inputs['Strength'].default_value=1.0 if nom!='eau' else .85; L(t,ih.outputs[0],bo.inputs['Height']); L(t,bo.outputs[0],p.inputs['Normal'])
if nom=='eau': p.inputs['Roughness'].default_value=.30; p.inputs['IOR'].default_value=1.33
else: p.inputs['Roughness'].default_value=.95; p.inputs['Specular IOR Level'].default_value=.15
R=2; me=bpy.data.meshes.new('nappe'); me.from_pydata([(-R*W,-R*D,0),(R*W,-R*D,0),(R*W,R*D,0),(-R*W,R*D,0)],[],[(0,1,2,3)]); uv=me.uv_layers.new(name='uv')
for i,(a,d) in enumerate(((-R,-R),(R,-R),(R,R),(-R,R))): uv.data[i].uv=(a,d)
me.materials.append(m); o=bpy.data.objects.new('nappe',me); sc.collection.objects.link(o)
def periodique(P,E,A):   # recopie les pièces proches des bords de l'autre côté
    Q=[(P,E,A)]
    for i in(-1,0,1):
        for j in(-1,0,1):
            if i or j: K=P+[i*W,j*D,0]; ok=(K[:,0]>-1.2)&(K[:,0]<W+1.2)&(K[:,1]>-1.8)&(K[:,1]<D+1.8); Q.append((K[ok],E[ok],A[ok]))
    return [np.concatenate(z) for z in zip(*Q)]
if T:
    dens,ht,*cs=T; X.herbe=m_feuille('brins',*cs); eclat(X.herbe); pieces.rng=q; k=int(dens*W*D); U=q.uniform(size=(k,2)); iu=(U*n).astype(int); garde=S_((moyen+.5*fin)[iu[:,1],iu[:,0]],-1.5,1.2)>q.uniform(size=k)*.95; U=U[garde]; lot=q.integers(0,6,len(U))
    for g in range(6): Pg=np.stack([U[lot==g,0]*W,U[lot==g,1]*D,np.zeros((lot==g).sum())],-1); seme([touffe(X,7,ht)],*periodique(Pg,q.uniform(.6,1.35,len(Pg)),q.uniform(0,tau,len(Pg))),f'brins{g}')
nc={'terre':150,'sable':70,'herbe':10,'herbe-sombre':5}.get(nom,0)
if nc:
    X.roche=m_uni('caillou',(.30,.255,.20) if nom!='sable' else (.40,.33,.24),.9,0,.45,9)
    for g in range(5): r=rocher(80+g,X,1.0); K=max(1,nc//5); Pg=np.stack([q.uniform(0,W,K),q.uniform(0,D,K),np.full(K,.004)],-1); seme([r],*periodique(Pg,q.uniform(.012,.055,K)*(1+.8*(q.uniform(size=K)>.9)),q.uniform(0,tau,K)),f'cailloux{g}')
camera_jeu(sc,N,N,0,N); os.makedirs(f'{S}/sortie',exist_ok=True); f=f'{S}/sortie/sol-{nom}.png'; sc.cycles.use_denoising=nom=='eau'; sc.render.image_settings.color_mode='RGB'; sc.render.filepath=f; bpy.ops.render.render(write_still=True)
from PIL import Image; I=np.asarray(Image.open(f).convert('RGB')).astype(float); print('NAPPE',nom,N,'moyenne',I.mean((0,1)).round().astype(int),'écart',I.std().round(1),'couture h',np.abs(I[:,0]-I[:,-1]).mean().round(1),'/',np.abs(I[:,1]-I[:,0]).mean().round(1),'couture v',np.abs(I[0]-I[-1]).mean().round(1),'/',np.abs(I[1]-I[0]).mean().round(1))
