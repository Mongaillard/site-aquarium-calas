# poissons.py : la planche des petits poissons d'un banc (jeu/assets/poissons.webp) — 16 caps en colonnes, 4 battements de queue en rangées, deux espèces.
#   poissons.py [echantillons]
from batis import *
from vivant import *
import port, navires as NV
def corps(l,haut,large,dos,ventre,queue,nageoire,phase):
    """vu de dessus, le poisson ondule : l'onde grandit vers la queue ; la tête est en -Y"""
    onde=lambda t:l*.105*(t**1.6)*sin(phase-2.6*t+.4)*1.25; n,m=22,14; vs=[];fs=[]; e=lambda t:(sin(pi*min(1,(t*1.02)**.62))**.85)*(1-.55*t**3)+.02
    for i in range(n+1):
        t=i/n; y=-l/2+l*.86*t; k=max(.012,e(t)); x0=onde(t)
        for j in range(m): a=tau*j/m; vs.append((x0+large*k*cos(a),y,haut*k*sin(a)*(1.0 if sin(a)>0 else .85)))
    for i in range(n):
        for j in range(m): fs.append((i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j))
    o=objet('corps',vs,fs,dos,True); o.data.materials.append(ventre)
    for p in o.data.polygons: p.material_index=1 if p.center.z<haut*.10 else 0
    x1,x2=onde(.86),onde(1.12); y1=-l/2+l*.84; O=[o,objet('queue',[(x1,y1,0),(x2-l*.10+(x2-x1)*.2,y1+l*.24,l*.075),(x2,y1+l*.13,0),(x2+l*.10+(x2-x1)*.2,y1+l*.24,-l*.03)],[(0,1,2),(0,2,3)],queue,False)]
    for s in(-1,1): O.append(objet('pec',[(s*large*.75,-l*.20,0),(s*(large+l*.13),-l*.06+l*.03*sin(phase)*s,-.01),(s*large*.7,-l*.08,0)],[(0,1,2)],nageoire,False))
    O.append(objet('dor',[(onde(.30),-l*.24,haut*.93),(onde(.42),-l*.10,haut*1.55),(onde(.62),l*.06,haut*1.0),(onde(.46),-l*.06,haut*.7)],[(0,1,2,3)],nageoire,False)); return O
if __name__=='__main__':
    matieres_batis(); matieres_vives(); port.matieres_port(); sc=eclaire(int(sys.argv[1]) if len(sys.argv)>1 else 24,1); appoint(); sc.render.use_persistent_data=True; C=88; PX=C/1.5
    camera_jeu(sc,C,C,C/2,C/2,PX); D=f'{S}/sortie/poissons'; os.makedirs(D,exist_ok=True)
    M_=dict(argent=m_uni('dosa',(.16,.30,.38),.22,.35,.05,20),blanc=m_uni('ventrea',(.86,.90,.90),.18,.30,.05,20),bleu=m_uni('nageoirea',(.20,.33,.40),.30,.2,.05,20),or_=m_uni('dosb',(.95,.34,.05),.25,.15,.05,20),creme=m_uni('ventreb',(.98,.78,.42),.25,.1,.05,20),feu=m_uni('nageoireb',(.98,.50,.14),.30,.1,.05,20))
    E_=[dict(l=1.05,haut=.14,large=.100,dos=M_['argent'],ventre=M_['blanc'],queue=M_['bleu'],nageoire=M_['bleu']),dict(l=.96,haut=.155,large=.115,dos=M_['or_'],ventre=M_['creme'],queue=M_['feu'],nageoire=M_['feu'])]
    for e,q in enumerate(E_):
        for f in range(4):
            O=corps(phase=tau*f/4,**q); base=[o.matrix_world.copy() for o in O]
            for k in range(16):
                for o,b in zip(O,base): o.matrix_world=M.Rotation(tau*k/16,4,'Z')@b
                sc.render.filepath=f'{D}/{e}_{f}_{k:02d}.png'; bpy.ops.render.render(write_still=True)
            for o in O: bpy.data.objects.remove(o)
    print('FINI poissons',flush=True)
