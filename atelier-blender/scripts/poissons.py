# poissons.py : la planche des petits poissons d'un banc (jeu/assets/poissons.webp) — 16 caps en colonnes, 4 battements de queue en rangées, deux espèces.
#   poissons.py [echantillons] puis monte_poissons.py ; ou poissons.py vue <sortie.png>
from batis import *
from vivant import *
import port, navires as NV
from scipy.interpolate import PchipInterpolator as Pc
C=64   # une case de la planche ; un poisson nage à demi couché dans la lumière, juste sous la surface
def m_peinte(nom,r=.34,spec=.45):
    """la robe est peinte point par point (attribut « robe ») ; mouillée, elle luit"""
    m=bpy.data.materials.new(nom); m.use_nodes=True; n=m.node_tree.nodes; b=n['Principled BSDF']; a=n.new('ShaderNodeAttribute'); a.attribute_name='robe'; m.node_tree.links.new(a.outputs['Color'],b.inputs['Base Color']); b.inputs['Roughness'].default_value=r; b.inputs['Specular IOR Level'].default_value=spec
    k=n.new('ShaderNodeTexVoronoi'); k.inputs['Scale'].default_value=46; u=n.new('ShaderNodeBump'); u.inputs['Strength'].default_value=.10; u.inputs['Distance'].default_value=.01; m.node_tree.links.new(k.outputs['Distance'],u.inputs['Height']); m.node_tree.links.new(u.outputs['Normal'],b.inputs['Normal']); return m
def bruit_(a,b,g): return np.modf(np.abs(np.sin(a*12.9898+b*78.233+g*37.7)*43758.5453))[0]
def robe(e,t,h,x,g):
    """t : du nez (0) à la queue (1) ; h : du ventre (-1) au dos (1) ; x : le côté"""
    c=lambda *v:np.array(v,float)[None]; m=lambda a,b,k:a*(1-k[:,None])+b*k[:,None]; pas=lambda a,b,v:np.clip((v-a)/(b-a),0,1)**2*(3-2*np.clip((v-a)/(b-a),0,1)); n=len(t)
    if e=='maquereau':
        q=m(np.repeat(c(.80,.84,.84),n,0),np.repeat(c(.50,.60,.62),n,0),pas(-.35,.10,h)); q=m(q,np.repeat(c(.070,.230,.270),n,0),pas(.12,.42,h))
        r=np.sin(t*74+2.4*np.sin(h*7+np.sign(x)*.8)+1.3*np.sin(t*23)); q=m(q,np.repeat(c(.010,.028,.045),n,0),pas(.05,.45,r)*pas(.22,.42,h)*pas(.10,.17,t)); q=m(q,np.repeat(c(.035,.085,.105),n,0),(1-pas(.10,.19,t))*pas(.10,.40,h))
    else:
        q=m(np.repeat(c(.90,.72,.60),n,0),np.repeat(c(.70,.27,.17),n,0),pas(-.40,.05,h)); q=m(q,np.repeat(c(.38,.075,.042),n,0),pas(.10,.60,h)); q=m(q,np.repeat(c(.86,.56,.14),n,0),.55*np.exp(-((h-.12)/.10)**2)*pas(.18,.28,t)); q=m(q,np.repeat(c(.40,.060,.035),n,0),(1-pas(.08,.18,t))*pas(.0,.3,h)*.7)
        q=q*(1+.13*np.sin(t*92)*np.sin(h*17))[:,None]   # les écailles
    ouie=np.exp(-((t-.215-.02*h*h)/.008)**2)*pas(-.7,-.2,h)*(1-pas(.55,.8,h)); q=q*(1-.45*ouie[:,None]); return q*(.94+.12*bruit_(t*61,h*17,g))[:,None]
def corps(l,haut,large,espece,mat,nageoire,oeil,phase):
    """vu de dessus, le poisson ondule : l'onde grandit vers la queue ; la tête est en -Y"""
    onde=lambda t:l*.085*(.10+.9*t**1.7)*np.sin(phase-3.0*t+.4)*1.25; n,m=72,44; T_=np.array([0,.03,.09,.20,.34,.50,.68,.84,.94,1.]); mq=espece=='maquereau'
    E=Pc(T_,[.03,.30,.58,.90,1.,.95,.66,.30,.15,.15] if mq else [.04,.29,.54,.86,1.,.88,.56,.27,.17,.17]); K=Pc(T_,[.03,.27,.54,.86,1.,.97,.70,.36,.20,.22] if mq else [.04,.27,.60,.98,1.02,.86,.58,.33,.24,.25]); LC=l*.86
    t=np.repeat(np.linspace(0,1,n+1),m); a=np.tile(np.linspace(0,tau,m,endpoint=False),n+1); sa,ca=np.sin(a),np.cos(a); X=large*E(t)*np.sign(ca)*np.abs(ca)**.92; V=np.stack([onde(t)+X,-l/2+LC*t,haut*K(t)*sa*np.where(sa>0,1,.9)],1)
    F=[(i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j) for i in range(n) for j in range(m)]+[tuple(range(m))[::-1],tuple(range(n*m,n*m+m))]; o=objet('corps',[tuple(v) for v in V],F,mat,True)
    q=np.ones((len(V),4),np.float32); q[:,:3]=np.clip(robe(espece,t,sa,X,1),0,1); at=o.data.attributes.new('robe','FLOAT_COLOR','POINT'); at.data.foreach_set('color',q.ravel()); O=[o]
    def nag(nom,P,mt=nageoire): O.append(objet(nom,[tuple(p) for p in P],[tuple(range(len(P)))],mt,False))
    y=lambda t:-l/2+LC*t; z=lambda t:haut*float(K(t)); w=lambda t:float(onde(t))
    # la caudale, fourchue, prolonge l'onde ; les rayons par deux lobes
    b=w(1.); d=(w(1.)-w(.93))/(LC*.07); fo=l*.20 if mq else l*.17; lo=haut*(.98 if mq else .95)
    for s in(-1,1): nag('caudale',[(b,y(.975),0),(b+d*fo*.35,y(1)+fo*.30,s*lo*.50),(b+d*fo*.9+.010*s,y(1)+fo,s*lo),(b+d*fo*.6,y(1)+fo*.62,s*lo*.42),(b+d*fo*.35,y(1)+fo*.34,0)]); nag('etale',[(b,y(.975),.002),(b+d*fo*.35+s*large*.30,y(1)+fo*.34,.002),(b+d*fo*.9+s*large*.95,y(1)+fo*.96,-.004),(b+d*fo*.6+s*large*.40,y(1)+fo*.60,0),(b+d*fo*.35,y(1)+fo*.38,.002)])
    # les dorsales, les petits fuseaux du maquereau, et les pectorales qui battent
    for t0,t1,hh in((.34,.50,.85),(.60,.70,.42)) if mq else((.26,.52,.80),(.60,.76,.50)): nag('dorsale',[(w(t0),y(t0),z(t0)*.92),(w(t0+.02)+.012,y(t0+.035),z(t0)+haut*hh),(w((t0+t1)/2)+.010,y((t0+t1)/2),z((t0+t1)/2)+haut*hh*.62),(w(t1),y(t1),z(t1)*.92)])
    if mq:
        for i in range(5): t0=.74+.045*i; nag('fuseau',[(w(t0),y(t0),z(t0)*.9),(w(t0+.02),y(t0+.022),z(t0)+haut*.20),(w(t0+.03),y(t0+.03),z(t0+.03)*.9)])
    for s in(-1,1):
        b_=.5+.35*sin(phase*1.0+s*.6); k=large*float(E(.24)); p=l*(.13 if mq else .17); nag('pec',[(w(.24)+s*k*.92,y(.235),-.02),(w(.25)+s*(k+p*.70*b_+.02),y(.235)+p*.52,-.03),(w(.27)+s*(k+p*.62*b_),y(.235)+p*.98,-.035),(w(.27)+s*k*.90,y(.275),-.03)])
        r=large*.17; ex,ey,ez=w(.09)+s*large*float(E(.095))*.80,y(.095),haut*float(K(.095))*.52; O.append(objet('oeil',[(ex+r*sin(u)*cos(v),ey+r*sin(u)*sin(v),ez+r*cos(u)) for u in np.linspace(.01,pi,7) for v in np.linspace(0,tau,8,endpoint=False)],[(i*8+j,(i+1)*8+j,(i+1)*8+(j+1)%8,i*8+(j+1)%8) for i in range(6) for j in range(8)],oeil,True))
    return O
if __name__=='__main__':
    from PIL import Image; vue=len(sys.argv)>1 and sys.argv[1]=='vue'; c=C if not vue else 260
    matieres_batis(); matieres_vives(); port.matieres_port(); sc=eclaire(24 if vue else int(sys.argv[1]) if len(sys.argv)>1 else 24,1); appoint(); sc.render.use_persistent_data=True
    camera_jeu(sc,c,c,c/2,c/2,c/1.5); D=f'{S}/sortie/poissons'; os.makedirs(D,exist_ok=True); noir=m_uni('oeil',(.012,.012,.014),.12,.02,.0,20)
    E_=[dict(l=1.06,haut=.125,large=.098,espece='maquereau',mat=m_peinte('robea'),nageoire=m_uni('nageoirea',(.13,.20,.22),.40,.2,.05,60)),dict(l=.92,haut=.150,large=.108,espece='rouget',mat=m_peinte('robeb',.38),nageoire=m_uni('nageoireb',(.52,.22,.13),.42,.2,.05,60))]; P=[]
    for e,q in enumerate(E_):
        for f in((0,2) if vue else range(4)):
            O=corps(phase=tau*f/4,oeil=noir,**q); base=[o.matrix_world.copy() for o in O]
            for k in((0,2,5,10) if vue else range(16)):
                for o,b in zip(O,base): o.matrix_world=M.Rotation(tau*k/16,4,'Z')@b
                P.append(f'{D}/{"v" if vue else ""}{e}_{f}_{k:02d}.png'); sc.render.filepath=P[-1]; bpy.ops.render.render(write_still=True)
            for o in O: bpy.data.objects.remove(o)
    n=4 if vue else 16; q=Image.new('RGBA',(n*c,len(P)//n*c),(28,78,88,255) if vue else (0,0,0,0)); [q.alpha_composite(Image.open(f).convert('RGBA'),((j%n)*c,(j//n)*c)) for j,f in enumerate(P)]
    if vue: q.convert('RGB').save(sys.argv[2])   # (la planche du jeu : monte_poissons.py)
    print('FINI poissons',flush=True)
