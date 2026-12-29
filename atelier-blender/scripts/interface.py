# interface.py <pièce>[,<pièce>] : les cadres, plaques et matières de l'interface, sculptés par calcul (un relief et ses
# matières, lus sur une grille), éclairés et rendus dans Blender. Trois pixels d'image par point d'écran (iPhone).
# Les pièces en « neuf morceaux » (border-image) gardent leur milieu lisse : il s'étire. Sortie : sortie/interface/<pièce>.png
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np
from math import pi
K=3                                       # pixels par point
SORTIE=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'sortie','interface')
lisse=lambda a,b,x: (lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def grille(l,h,s=2):
    """une grille de l x h points, s échantillons par pixel ; x vers la droite, y vers le bas, en points, depuis le centre"""
    nx,ny=int(l*K*s),int(h*K*s); x=(np.arange(nx)+.5)/(K*s)-l/2; y=(np.arange(ny)+.5)/(K*s)-h/2; return np.meshgrid(x,y)
def boite_(x,y,a,b,r=0,coupe=0,creux=0):
    """distance au bord d'un rectangle de demi-côtés a, b (négative dedans) : coins ronds (r), en biseau (coupe) ou rentrants (creux)"""
    ax,ay=np.abs(x),np.abs(y); qx,qy=ax-(a-r),ay-(b-r); d=np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-r
    if coupe: d=np.maximum(d,(ax+ay-(a+b-coupe))/np.sqrt(2))
    if creux: d=np.maximum(d,creux-np.hypot(ax-a,ay-b))
    return d
def jonc(d,c,l,h): return h*np.sqrt(np.clip(1-((d-c)/(l/2))**2,0,1))          # une baguette ronde, posée à la distance c du bord
def bruit_(n,m,e0,e1,g,pente=1.6):
    """un grain qui se raccorde bord à bord : du bruit filtré entre deux échelles (en pixels de la grille)"""
    q=np.random.default_rng(g); f=np.fft.rfft2(q.normal(size=(m,n))); fy=np.fft.fftfreq(m)[:,None]; fx=np.fft.rfftfreq(n)[None]; r=np.hypot(fx,fy)+1e-9; w=np.where((r>1/e1)&(r<1/e0),r**-pente,0); z=np.fft.irfft2(f*w,s=(m,n)); return z/z.std()
class Relief:
    def __init__(s,l,h,ech=2): s.l,s.h=l,h; s.x,s.y=grille(l,h,ech); s.z=np.zeros_like(s.x); s.a=np.zeros_like(s.x); s.m=np.zeros_like(s.x)   # hauteur (points), présence, matière (0 : l'or ; 1 : le fond ; 2 : l'émail)
    def pose(s,z,masque,mat=None):
        k=masque>.5; s.z=np.where(k,np.maximum(z,0) if mat is None else z,s.z); s.a=np.maximum(s.a,masque)
        if mat is not None: s.m=np.where(k,mat,s.m)
MAT={}
def matieres():
    def n(nom): m=bpy.data.materials.new(nom); m.use_nodes=True; t=m.node_tree; return m,t,t.nodes['Principled BSDF']
    def attr(t,a): q=t.nodes.new('ShaderNodeAttribute'); q.attribute_name=a; return q
    m,t,p=n('interface'); L=t.links.new; mat=attr(t,'mat'); cr=attr(t,'creux'); gr=attr(t,'grain'); col=attr(t,'teinte')
    def math(op,*v):
        q=t.nodes.new('ShaderNodeMath'); q.operation=op
        for i,w in enumerate(v): (L(w,q.inputs[i]) if hasattr(w,'node') else setattr(q.inputs[i],'default_value',w))
        return q.outputs[0]
    L(col.outputs['Color'],p.inputs['Base Color']); metal=attr(t,'metal'); L(metal.outputs['Fac'],p.inputs['Metallic']); ru=attr(t,'rugosite'); L(ru.outputs['Fac'],p.inputs['Roughness']); p.inputs['Specular IOR Level'].default_value=.45
    return m
OR=np.array([.80,.43,.105]); BRONZE=np.array([.34,.155,.045]); SUIE=np.array([.018,.009,.004])
def flou(z,r):
    """moyenne glissante sur 2r+1 cases, deux fois : de quoi trouver les creux"""
    if r<1: return z
    for _ in range(2):
        for ax in(0,1):
            c=np.cumsum(np.concatenate([np.repeat(np.take(z,[0],ax),r+1,ax),z,np.repeat(np.take(z,[-1],ax),r,ax)],ax),ax); n=2*r+1; z=(np.take(c,range(n,c.shape[ax]),ax)-np.take(c,range(0,c.shape[ax]-n),ax))/n
    return z
def ciel(sc,tourne=0,force=1.0):
    """ce que le métal reflète : un haut clair et chaud, un horizon sombre, un sol brun, une fenêtre de lumière"""
    w=bpy.data.worlds.new('atelier'); sc.world=w; w.use_nodes=True; t=w.node_tree; L=t.links.new; bg=t.nodes['Background']; tc=t.nodes.new('ShaderNodeTexCoord'); se=t.nodes.new('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'],se.inputs[0])
    # la caméra regarde vers le bas : une pente vers le haut de l'écran reflète +y, vers le bas -y
    r=t.nodes.new('ShaderNodeValToRGB'); mr=t.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=-1; L(se.outputs[1],mr.inputs[0]); L(mr.outputs[0],r.inputs[0]); e=r.color_ramp.elements; e[0].position=0; e[0].color=(.010,.006,.004,1); e[1].position=1; e[1].color=(1.0,.84,.62,1)
    for pos,c in((.28,(.030,.018,.010)),(.42,(.10,.068,.042)),(.53,(.24,.18,.125)),(.62,(.95,.80,.60)),(.72,(2.1,1.8,1.35)),(.84,(.60,.50,.38))): q=e.new(pos); q.color=(*c,1)
    L(r.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=force
def rend(R,nom,teinte,metal,rugosite,ech=64,periode=False,soleil=2.6,expose=0.0,fond=None):
    """R : le relief ; teinte (.., 3), metal, rugosite : par point de la grille"""
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; ny,nx=R.x.shape; X,Y,Z,T,ME,RU,A=R.x,R.y,R.z,teinte,metal,rugosite,R.a
    if periode:   # une matière qui se raccorde : on déborde d'un tiers de tour pour que les ombres des bords soient justes
        q=(ny//4,nx//4); pad=lambda v:np.pad(v,((q[0],q[0]),(q[1],q[1]))+((0,0),)*(v.ndim-2),'wrap'); pas=R.x[0,1]-R.x[0,0]; Z,T,ME,RU,A=map(pad,(Z,T,ME,RU,A)); ny2,nx2=Z.shape; X,Y=np.meshgrid((np.arange(nx2)-(nx2-1)/2)*pas,(np.arange(ny2)-(ny2-1)/2)*pas); ny,nx=ny2,nx2
    v=np.stack([X,-Y,Z],-1).reshape(-1,3).astype('f4'); i=np.arange(nx*ny).reshape(ny,nx); g=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4); a=A.reshape(-1); g=g[(a[g]>.02).all(1)]
    me=bpy.data.meshes.new(nom); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel()); me.loops.add(g.size); me.loops.foreach_set('vertex_index',g.ravel().astype('i4')); me.polygons.add(len(g)); me.polygons.foreach_set('loop_start',np.arange(0,g.size,4,dtype='i4')); me.update(calc_edges=True); me.shade_smooth()
    c=me.attributes.new('teinte','FLOAT_COLOR','POINT'); c.data.foreach_set('color',np.concatenate([T,np.ones(T.shape[:2]+(1,))],-1).reshape(-1).astype('f4'))
    for k,w in(('metal',ME),('rugosite',RU)): q=me.attributes.new(k,'FLOAT','POINT'); q.data.foreach_set('value',np.broadcast_to(w,X.shape).ravel().astype('f4'))
    o=bpy.data.objects.new(nom,me); sc.collection.objects.link(o); me.materials.append(matieres())
    ciel(sc); l=bpy.data.lights.new('jour','SUN'); l.energy=soleil; l.angle=.25; l.color=(1,.90,.74); lo=bpy.data.objects.new('jour',l); sc.collection.objects.link(lo); from mathutils import Vector; lo.rotation_euler=Vector((.42,-.62,-1)).to_track_quat('-Z','Y').to_euler()
    cd=bpy.data.cameras.new('c'); cd.type='ORTHO'; cd.ortho_scale=max(R.l,R.h); co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); co.location=(0,0,100); cd.clip_end=300; sc.camera=co
    r=sc.render; r.engine='CYCLES'; r.resolution_x,r.resolution_y=int(R.l*K),int(R.h*K); r.resolution_percentage=100; r.film_transparent=True; r.threads_mode='FIXED'; r.threads=int(os.environ.get('COEURS','3')); y=sc.cycles; y.device='CPU'; y.samples=ech; y.use_denoising=True; y.max_bounces=4; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGBA'; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - High Contrast'; sc.view_settings.exposure=expose
    os.makedirs(SORTIE,exist_ok=True); r.filepath=os.path.join(SORTIE,nom+'.png'); bpy.ops.render.render(write_still=True); print('FINI',nom)
def metal_use(R,or_=OR,sombre=SUIE,r=5,force=1.0,g=3,patine=.30):
    """l'or vieilli : clair sur les arêtes, noirci dans les creux, un grain et une patine"""
    ny,nx=R.z.shape; c=np.clip((flou(R.z,r*2)-R.z)*.9*force,0,1); a=np.clip((R.z-flou(R.z,r))*1.6*force,0,1); gr=bruit_(nx,ny,3,60,g); pt=lisse(.2,1.6,bruit_(nx,ny,10,160,g+1))*patine
    base=or_*(1-.35*pt[...,None])+BRONZE*pt[...,None]*.5; t=base*(1-c[...,None])+sombre*c[...,None]; t=t*(1+.45*a[...,None])*(1+.035*gr[...,None]); return np.clip(t,0,1),np.clip(.30+.30*c+.12*pt+.03*gr-.08*a,.12,.95)
def etire(R,l,demi):
    """l'étirement : au milieu, un relief et une teinte constants dans le sens où ça s'étire (les coins gardent leur dessin)"""
    ny,nx=R.shape[:2]; m=int(l*K*2); i=np.arange(nx); j=np.arange(ny); cx,cy=nx//2,ny//2; w=int(demi*K*2)
    i=np.where(np.abs(i-cx)<=w,cx,i); j=np.where(np.abs(j-cy)<=w,cy,j); return R[np.ix_(j,i)]
# --- les ornements ------------------------------------------------------------------------------
def goutte(x,y,l,b):   # une feuille : longueur l le long de x, demi-largeur b
    t=np.clip(x/l,0,1); w=b*np.sin(pi*t**.72)**.9; return np.abs(y)-w+np.where((x<0)|(x>l),9,0)
def tourne(x,y,a): c,s=np.cos(a),np.sin(a); return c*x+s*y,-s*x+c*y
def dome(d,h,l): return h*np.sqrt(np.clip(1-np.clip(1+d/l,0,1)**2,0,1))
def cadre(nom,l=96,larg=13,coin=True,ech=.66):
    # (dessiné à l'échelle 1, posé à l'échelle `ech` : une baguette de 8,6 points)
    R=Relief(l,l); R.x=R.x/ech; R.y=R.y/ech; a=l/2/ech-1.5; d=-boite_(R.x,R.y,a,a,r=5); ax,ay=a-np.abs(R.x),a-np.abs(R.y)
    z=np.zeros_like(d); z=np.maximum(z,np.where((d>0)&(d<larg),.7,0)); z=np.maximum(z,jonc(d,2.2,4.4,3.2)); z=np.where((d>4.4)&(d<5.3),.12,z); z=np.maximum(z,np.where((d>=5.3)&(d<larg-3.4),1.15-.35*np.cos((d-5.3)/(larg-8.7)*2*pi),0)); z=np.where((d>larg-3.4)&(d<larg-2.7),.12,z); z=np.maximum(z,jonc(d,larg-1.35,2.7,2.0)); pres=((d>0)&(d<larg)).astype(float)
    if coin:
        # la ferrure du coin : une plaque en équerre, deux feuilles qui courent sur les côtés, un clou au milieu
        u,v=ax,ay; pl=np.maximum(np.maximum(u,v)-21,-np.minimum(u,v)+.0); eq=np.minimum(np.hypot(u-9.5,v-9.5)-13.2,9); eq=np.maximum(eq,-np.minimum(u,v)-.3)
        f=9*np.ones_like(u)
        for (p,q) in((u,v),(v,u)):
            f=np.minimum(f,goutte(p-13,q-6.4,24,5.2)); x1,y1=tourne(p-18,q-9.5,.50); f=np.minimum(f,goutte(x1,y1,15,2.9))
        nerv=np.minimum(np.where((u>14)&(u<35),np.abs(v-6.4),9),np.where((v>14)&(v<35),np.abs(u-6.4),9))
        zf=1.2+dome(f,2.6,3.2)-.9*np.exp(-(nerv/.45)**2); z=np.where(f<0,np.maximum(z*.0+zf,0),z); z=np.where((f>=0)&(f<.55),np.minimum(z,.15),z); pres=np.maximum(pres,(f<.35).astype(float))
        ze=2.2+dome(eq,1.6,2.2); z=np.where(eq<0,ze,z); z=np.where((eq>=0)&(eq<.6),np.minimum(z,.2),z); pres=np.maximum(pres,((eq<.35)&(np.minimum(u,v)>-.2)).astype(float))
        c=np.hypot(u-9.5,v-9.5); z=np.where(c<9.4,2.6,z); z=np.where(c<8.8,3.8+dome(c-8.8,1.4,1.6),z); z=np.where(c<6.7,2.6,z); z=np.where(c<6.1,2.6+3.4*np.sqrt(np.clip(1-(c/6.1)**2,0,1)),z); R.m=np.where(c<6.1,1,0)
    R.x=R.x*ech; R.y=R.y*ech; R.z=z*ech; R.a=pres; w=l/2-44*ech
    return R,w
def pieces_():
    def cadre_():
        R,w=cadre('cadre',96); t,ru=metal_use(R,force=1.5); em=R.m==1; t=np.where(em[...,None],t*np.array([.42,.36,.42]),t); ru=np.where(em,.24,ru); me=np.ones_like(ru)
        for k in('z','a'): setattr(R,k,etire(getattr(R,k),96,w))
        t,ru,me=(etire(q,96,w) for q in(t,ru,me)); rend(R,'cadre',t,me,ru)
    def filet():   # le petit cadre des cartes : une baguette, un filet sombre, un losange à chaque coin
        l=48; R=Relief(l,l); a=l/2-1; d=-boite_(R.x,R.y,a,a,r=4); z=np.maximum(np.where((d>0)&(d<3.6),.4,0),jonc(d,1.7,3.0,2.1)); z=np.maximum(z,0); pres=((d>0)&(d<3.7)).astype(float); u,v=a-np.abs(R.x),a-np.abs(R.y); c=(np.abs(u-3.6)+np.abs(v-3.6))-5.2; ok=(np.minimum(u,v)>-.4); z=np.where((c<0)&ok,1.4+np.clip(-c*.62,0,2.4),z); z=np.where((c>=0)&(c<.5)&ok,np.minimum(z,.1),z); pres=np.maximum(pres,((c<.3)&ok).astype(float)); R.z=z; R.a=pres; t,ru=metal_use(R,r=3,g=11); w=l/2-13
        for k in('z','a'): setattr(R,k,etire(getattr(R,k),l,w))
        rend(R,'filet',etire(t,l,w),np.ones_like(d),etire(ru,l,w))
    def barre():   # la moulure du haut d'un panneau : elle se répète de gauche à droite
        l,h=24,10; R=Relief(l,h); y=R.y+h/2; z=np.maximum.reduce([jonc(y,2.0,3.4,2.4),np.where((y>3.6)&(y<4.3),.05,0),jonc(y,5.6,2.4,1.1),np.where((y>=6.9)&(y<7.4),.05,0),jonc(y,8.5,2.1,1.5)]); R.z=z; R.a=((y>.2)&(y<9.7)).astype(float); t,ru=metal_use(R,r=3,g=81,patine=.0); m=lambda q:np.repeat(q[:,:1],q.shape[1],1); R.z,t,ru=m(R.z),m(t),m(ru); rend(R,'barre',t,np.ones_like(ru),ru)
    def anneau():   # le tour d'un médaillon : deux joncs, un rang de perles, le milieu à jour
        l=72; R=Relief(l,l); r=np.hypot(R.x,R.y); d=l/2-1-r; an=np.arctan2(R.y,R.x); n=40; k=(an/(2*pi)*n)%1-.5; p=np.hypot(k*2*pi*(l/2-6.6)/n,d-5.6); z=np.maximum.reduce([np.where((d>0)&(d<10.4),.35,0),jonc(d,2.0,3.8,2.9),jonc(d,9.0,2.8,2.0),1.9*np.sqrt(np.clip(1-(p/1.75)**2,0,1))]); R.z=z; R.a=((d>0)&(d<10.3)).astype(float); t,ru=metal_use(R,r=3,g=91,force=1.4); rend(R,'anneau',t,np.ones_like(d),ru)
    def bouton(nom,coeur,met,rug,bord=OR,creux=.9,g=21,expose=0.0,bombe=1.5):
        # une plaque à coins rentrants : un jonc de métal autour, un filet noir, et le cœur légèrement bombé
        l=60; w_=13; R=Relief(l,l); a=l/2-1; d=-boite_(R.x,R.y,a,a,r=2,creux=7); z=np.maximum(np.where(d>0,.5,0),jonc(d,2.0,3.8,2.9)); dedans=d>4.6; z=np.where((d>3.9)&(d<=4.6),.05,z); zi=creux+bombe*(1-(1-np.clip((d-4.6)/7.6,0,1))**2.6); z=np.where(dedans,zi,z); R.z=z; R.a=(d>0).astype(float)
        t,ru=metal_use(R,or_=bord,r=3,g=g); ny,nx=z.shape; gr=bruit_(nx,ny,3,40,g+2); v=np.sign(R.y)*lisse(w_,l/2-3,np.abs(R.y)); ct=np.array(coeur)*(1-.30*v[...,None])*(1+.03*gr*lisse(w_,l/2-6,np.maximum(np.abs(R.x),np.abs(R.y))))[...,None]*(1-.55*np.exp(-np.clip(d-4.6,0,9)/1.3))[...,None]; t=np.where(dedans[...,None],ct,t); ru=np.where(dedans,rug+.02*gr,ru); me=np.where(dedans,met,1.0); w=l/2-17
        for k in('z','a'): setattr(R,k,etire(getattr(R,k),l,w))
        t,ru,me=(etire(q,l,w) for q in(t,ru,me)); rend(R,nom,np.clip(t,0,1),me,ru,expose=expose)
    def tuile(nom,l,f): R=Relief(l,l,2); R.a[:]=1; t,me,ru=f(R); rend(R,nom,np.clip(t,0,1),me,ru,ech=48,periode=True,soleil=3.2)
    def cuir(R):   # un cuir sombre, grainé, un peu usé
        ny,nx=R.z.shape; f=bruit_(nx,ny,5,22,31,.6); g_=bruit_(nx,ny,60,420,33,1.0); R.z=.22*np.abs(f)**.8*-1+.10*bruit_(nx,ny,2,6,32); us=lisse(.4,2.2,g_); t=np.array([.030,.0205,.0155])*(1+.07*g_[...,None])+np.array([.006,.0035,.002])*us[...,None]; return t,np.zeros_like(f),.62+.05*f*.3
    def parchemin(R):   # une peau claire : fibres, taches, bords fondus
        ny,nx=R.z.shape; a=bruit_(nx,ny,60,900,41,1.5); b=bruit_(nx,ny,4,40,42,1.0); fi=bruit_(nx,ny,2,14,43,.4); R.z=.05*b+.03*fi; t=np.array([.72,.52,.29])*(1+.055*a[...,None]+.045*b[...,None])-np.array([.02,.04,.05])*lisse(.6,2.4,a)[...,None]; return t,np.zeros_like(a),np.full_like(a,.85)
    def bois(R):   # des planches de noyer, joints sombres
        ny,nx=R.z.shape; h=R.h/3; yy=(R.y+R.h/2); k=np.floor(yy/h).astype(int)%3; dy=np.abs(((yy/h)%1)-.5); q=np.random.default_rng(5); onde=bruit_(nx,ny,90,900,51,1.4); veine=np.sin((yy*2.1+onde*3.0+k*7.7))*.5+np.sin((yy*5.7+onde*6.1+k*3.1))*.3; fin=bruit_(nx,ny,2,9,52,.3); 
        fx=np.apply_along_axis(lambda r:np.convolve(np.concatenate([r[-60:],r,r[:60]]),np.ones(121)/121,'valid'),1,fin); fx/=fx.std(); joint=lisse(.5,.468,dy); R.z=-(1-joint)*1.6+.10*fx+.08*veine; c=np.array([[.105,.055,.028],[.088,.045,.022],[.120,.064,.033]])[k]; t=c*(1+.16*veine[...,None]+.13*fx[...,None]+.12*onde[...,None])*(.25+.75*joint[...,None]); return t,np.zeros_like(fin),.55+.05*fx
    return {'cadre':cadre_,'filet':filet,'barre':barre,'anneau':anneau,'bouton-or':lambda:bouton('bouton-or',(.86,.44,.075),1.0,.36,bord=np.array([.42,.20,.055]),bombe=2.4),'bouton-fer':lambda:bouton('bouton-fer',(.055,.052,.055),.55,.46,g=61),'bouton-rouge':lambda:bouton('bouton-rouge',(.21,.016,.012),.35,.36,g=71),
            'cuir':lambda:tuile('cuir',128,cuir),'parchemin':lambda:tuile('parchemin',170,parchemin),'bois':lambda:tuile('bois',170,bois)}
if __name__=='__main__':
    P=pieces_()
    for n in (sys.argv[1].split(',') if len(sys.argv)>1 else P): P[n]()
