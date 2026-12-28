# troncs.py <k/n> [ech] [genres] : l'arbre abattu — son fût couché, entier puis entamé, et sa souche (sortie/troncs/<genre>-long|court-<deg>.png, <genre>-souche.png)
# Le fût part de la souche (0,0,0) et s'étend vers <deg> (0 : l'est, 90 : le nord de l'image). Même lumière que les arbres (studio.py).
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from climats_nature import *
from atlantes import *
import nature
from math import radians
GENRES={'feuillu':(X.ecorce,.215,7),'gris':(X.gris,.205,6),'resineux':(X.ecorce,.165,11),'palme':(X.stipe,.165,0),'bouleau':(X.blanc,.125,7),'neige':(X.ecorce,.175,9),'mort':(X.gris,.165,5)}
DEGRES=(0,35,145,180,215,270,325); LONG,COURT=2.75,1.45
def m_coupe():
    """le bois frais : clair, ses cernes, le cœur plus roux"""
    m,t,p=nt('coupe'); tc=t.nodes.new('ShaderNodeTexCoord'); w=t.nodes.new('ShaderNodeTexWave'); w.wave_type='RINGS'; w.rings_direction='Z'; w.inputs['Scale'].default_value=11; w.inputs['Distortion'].default_value=1.2; L(t,tc.outputs['Object'],w.inputs['Vector'])
    L(t,ramp(t,w.outputs[0],[(0,(.40,.235,.105)),(.45,(.66,.44,.225)),(1,(.78,.56,.31))]),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.8; return m
X.coupe=m_coupe()
def rondelle(p,d,r):
    """la face sciée d'un bout de bois, à peine bombée"""
    d=V(d).normalized(); w=d.orthogonal().normalized(); u=d.cross(w); n=18; k=[r*U(.95,1.03) for _ in range(n)]
    o=objet('coupe',[(0,0,.012)]+[(k[i]*cos(tau*i/n),k[i]*sin(tau*i/n),0) for i in range(n)],[(0,1+i,1+(i+1)%n) for i in range(n)],X.coupe,False); o.matrix_world=M.Translation(V(p))@V((0,0,1)).rotation_difference(d).to_matrix().to_4x4(); return o
def copeaux(n,x0,x1,l):
    """les éclats de la hache, clairs, épars"""
    vs=[];fs=[]
    for i in range(n):
        p=V((U(x0,x1),U(-l,l),.012)); a=U(0,tau); q=U(.022,.055); u=V((cos(a),sin(a),U(-.2,.2)))*q; w=V((-sin(a),cos(a),0))*q*U(.35,.7); b=len(vs); vs+=[p-u-w,p+u-w,p+u+w,p-u+w]; fs.append((b,b+1,b+2,b+3))
    return objet('copeau',vs,fs,X.coupe,False)
def souche(genre):
    mat,r,_=GENRES[genre]; k=1.18 if genre!='palme' else 1.10; h=.27; O=[tube('sou',[(0,0,-.05),(0,0,h*.5),(.02,0,h)],lambda s:r*k*(1.22-.22*s),mat,res=5),rondelle((.02,0,h+.002),(-.10,-.14,1),r*k*.94)]
    if genre!='palme':
        for i in range(5): a=tau*i/5+.5; O.append(tube('rac',[V((r*.6*cos(a),r*.6*sin(a),h*.55)),V((r*1.7*cos(a),r*1.7*sin(a),.07)),V((r*2.7*cos(a+.2),r*2.7*sin(a+.2),-.05))],lambda s:r*.42*(1-s*.7),mat,res=2))
    O.append(copeaux(16,-.55,.55,.45))
    if genre=='neige': O.append(nappe([(0,0,h+.02),(-.16,.12,.05),(.20,-.05,.04)],[r*.80,.15,.14],.35))
    return O
def fut(genre,etape):
    """couché vers +x : le gros bout scié près de la souche, des chicots là où étaient les branches"""
    mat,r,nb=GENRES[genre]; l=LONG if etape=='long' else COURT; x0=.34; fin=.42 if etape=='long' else .66; R=lambda s:r*(1-(1-fin)*s); c=(.05 if genre!="palme" else .11)*(l/LONG)**2
    axe=lambda s:V((x0+l*s,c*sin(pi*s)*1.2-.02,r*.96+(R(s)-r)*.55)); n=9; O=[tube('fut',[axe(s) for s in np.linspace(0,1,n)],R,mat,res=5)]
    O.append(rondelle(axe(0)-V((.004,0,0)),(-1,.10,.05),r*.97)); O.append(rondelle(axe(1)+V((.004,0,0)),(1,.04,.05),R(1)*.97)); P=[]
    for i in range(nb if etape=='long' else nb//2):
        s=.16+.78*(i+.5)/(nb if etape=='long' else nb//2)+U(-.03,.03); a=(i*2.4+.7)%(pi*1.25)-.12; p=axe(s); d=V((.42,cos(a),max(.08,sin(a)))).normalized(); lg=R(s)+U(.10,.24)*(1 if etape=='long' else .6); q=p+d*lg; rr=R(s)*U(.26,.40)
        O.append(tube('chi',[p,q],lambda s_:rr*(1-.15*s_),mat,res=2)); O.append(rondelle(q+d*.002,d,rr*.82)); P.append((q,rr))
    if genre=='palme' and etape=='long': O+=[tube('bas',[axe(.97),axe(1)+V((U(.05,.16),.16*cos(a),.05+.13*sin(a)))],lambda s:.045*(1-.5*s),X.palmseche,res=2) for a in np.linspace(.1,pi,6)]
    if genre=='mort': O.append(tube('fente',[axe(.55)+V((0,-.01,R(.5)*.97)),axe(.95)+V((0,.01,R(.95)*.97))],.012,m_uni("fente",(.03,.022,.016),.9),res=1))
    if genre=='neige':
        k=13 if etape=="long" else 7; O.append(nappe([tuple(axe(s)+V((0,.02,R(s)*.62))) for s in np.linspace(.03,.97,k)],[R(s)*.95*U(.85,1.2) for s in np.linspace(0,1,k)],.62))
    O.append(copeaux(26 if etape=='court' else 14,.1,.4+l,.42))
    if etape=='court':   # deux bûches déjà débitées, et des quartiers
        for x,y,a in((x0+l+.32,.10,.5),(x0+l+.05,-.42,-.25)):
            d=V((cos(a),sin(a),0)); p=V((x,y,r*.62)); O+=[tube('bu',[p-d*.20,p+d*.20],r*.62,mat,res=4),rondelle(p-d*.203,-d,r*.60),rondelle(p+d*.203,d,r*.60)]
    return O
# --- pour la vue à 360° (maquette.py troncs/troncs) : toutes les pièces sur une seule image, chacune dans sa case
MAILLE,COLS,CASES=5.0,7,[]
def etale():
    O=[]; L_=[(g,q) for q in('souche','long','court') for g in GENRES]
    for i,(g,q) in enumerate(L_):
        x,y=((i%COLS)-3)*MAILLE,(1-i//COLS)*MAILLE; nature.graine(sum(map(ord,g+q))); P=souche(g) if q=='souche' else fut(g,q); T_=M.Translation(V((x,y,0))); bpy.context.view_layer.update(); CASES.append((f'{q}-{g}',x,y))
        for o in P: o.matrix_world=T_@o.matrix_world
        O+=P
    return O
def reperes(v,tri):
    c=v[tri].mean(1); C=np.array([(x,y) for _,x,y in CASES]); d=np.abs(c[:,None,:2]-C[None]-np.array([1.1,0])); k=np.where((d[...,0]<MAILLE/2+.2)&(d[...,1]<MAILLE/2),d.sum(-1),99).argmin(1)
    return dict(piece=k.astype(np.int32),noms=np.array([n for n,_,_ in CASES]),origines=C,gonds=np.array('{}'))
if __name__=='__main__':
    k,n=map(int,sys.argv[1].split('/')); ECH=int(sys.argv[2]) if len(sys.argv)>2 else 48; seul=sys.argv[3].split(',') if len(sys.argv)>3 else list(GENRES)
    sc=eclaire(ECH,1); os.makedirs(f'{S}/sortie/troncs',exist_ok=True); cap=capteur(sc); sc.cycles.use_denoising=False; i=-1
    for g in seul:
        for quoi in('souche','long','court'):
            for deg in((0,) if quoi=='souche' else tuple(map(int,os.environ['DEG'].split(','))) if 'DEG' in os.environ else DEGRES):
                i+=1
                if i%n!=k: continue
                nature.graine(sum(map(ord,g+quoi))); avant=set(bpy.data.objects); O=souche(g) if quoi=='souche' else fut(g,quoi); T_=M.Rotation(radians(deg),4,'Z')
                bpy.context.view_layer.update()
                for o in O: o.matrix_world=T_@o.matrix_world
                if os.environ.get('REPRISE') and os.path.exists(f'{S}/sortie/troncs/'+(f'{g}-souche' if quoi=='souche' else f'{g}-{quoi}-{deg}')+'.png'): [bpy.data.objects.remove(o,do_unlink=True) for o in set(bpy.data.objects)-avant]; continue
                camera_jeu(sc,*((110,90,52,52) if quoi=='souche' else (400,300,200,160))); nom=f'{g}-souche' if quoi=='souche' else f'{g}-{quoi}-{deg}'; sc.render.filepath=f'{S}/sortie/troncs/{nom}.png'; bpy.ops.render.render(write_still=True); print('TRONC',nom,flush=True)
                for o in set(bpy.data.objects)-avant: bpy.data.objects.remove(o,do_unlink=True)
