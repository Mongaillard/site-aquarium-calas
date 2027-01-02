# equipage_nor.py : l'équipage des navires boréens, figé pour navires_boreens.py. Deux gestes de plus : ramer assis, tenir la barre.
#   equipage_nor.py <troupe> <nom>=<geste>@<instant>[,...]   ->   sortie/equipage/<nom>.blend
#   equipage_nor.py voir <sortie.png> <nom> [<nom>...]          planche de contrôle des figures déjà faites
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from troupe import *
from gestes import nz; import bmesh
def ramer(C,t):
    """assis sur son coffre, dos à la proue : bras tendus à l'attaque (t=0), la poignée sur la poitrine à .52, puis le retour, mains plus basses"""
    tire=t<.52; q=t/.52 if tire else (t-.52)/.48; k=(cos(pi*q) if tire else -cos(pi*q)); av=.5+.5*k; z=.86+(.06*sin(pi*q) if tire else -.12*sin(pi*q))   # av : 1, bras tendus ; 0, contre la poitrine
    y=-(.34+.40*av); g=lambda s:np.array((s*.17,y,z)); p=dict(bassin=(0,.02,-.50),bassin_r=(-4+16*av,0,0),dos=(-10+34*av,0,0),regard=(4+8*av,0,0),pied_l=(.06,-.62,.03,6,-18),pied_r=(-.06,-.62,.03,-6,-18),genou_l=(.25,-.6,1.),genou_r=(-.25,-.6,1.),epaule=.30,main_l=('tient',g(1),np.array((-1.,0,0))),main_r=('tient',g(-1),np.array((1.,0,0))),coude_l=(.8,.45,-.45),coude_r=(-.8,.45,-.45),rayon=.024,biais=6)
    p['montre']=(); return (p,*C.pose(p))
def barrer(C,t):
    """debout à la poupe, la main droite sur la barre, l'autre à la ceinture"""
    p=dict(bassin=(.01,.0,-.03),bassin_r=(2,1,-10),dos=(5,-2,-4),regard=(-2,0,6),pied_l=(.05,-.12,0,16,0),pied_r=(-.06,.08,0,-24,0),epaule=.18,main_r=('tient',np.array((-.36,-.24,.98)),np.array((-.9,-.42,.05))),main_l=('va',(.20,-.10,1.02),(-.55,-.55,-.15),(-.6,.5,-.2),(30,40,30)),coude_l=(.95,.35,-.4),rayon=.024); p['montre']=(); return (p,*C.pose(p))
def haler(C,t):
    """le pêcheur penché sur le plat-bord : les deux mains remontent le filet, l'une après l'autre"""
    a,b=(.5+.5*cos(tau*(t+d)) for d in(0,.5)); g=lambda s,k:np.array((s*.15,-.52+.10*k,.62+.34*(1-k))); s=sin(tau*t)
    p=dict(bassin=(0,.10,-.12),bassin_r=(16,0,3*s),dos=(28,0,7*s),regard=(34,0,3*s),pied_l=(.06,-.16,0,10,0),pied_r=(-.06,.12,0,-18,6),epaule=.28,main_l=('tient',g(1,a),np.array((-.15,-.25,1.))),main_r=('tient',g(-1,b),np.array((.15,-.25,1.))),rayon=.022); p['montre']=(); return (p,*C.pose(p))
def pagayer(C,t,c=1):
    """assis face à la proue, la pagaie à deux mains du côté c (1 : bâbord de l'homme, x>0) : elle plonge devant, tire jusqu'à la hanche, puis ressort et revient par-dessus l'eau"""
    dans=t<.52; q=t/.52 if dans else (t-.52)/.48; k=cos(pi*q) if dans else -cos(pi*q); av=.5+.5*k; h=0 if dans else sin(pi*q); Lo=np.array((c*(.475+.05*h),-.215-.40*av,.80+.20*h)); Up=np.array((c*(.155-.05*h),-.350-.21*av,1.300-.12*h)); d=nz(Lo-Up); L_,R_=('l','r') if c>0 else('r','l')
    p=dict(bassin=(0,.02,-.50),bassin_r=(3+9*av,0,0),dos=(4+20*av,0,-c*(13*k)),regard=(2-10*av,0,c*8*k),pied_l=(.07,-.50,.03,8,-10),pied_r=(-.07,-.50,.03,-8,-10),genou_l=(.35,-.6,1.),genou_r=(-.35,-.6,1.),epaule=.30,rayon=.021,biais=4)
    p['main_'+L_]=('tient',Lo,-d if 0 else d*1.); p['main_'+R_]=('tient',Up,np.array((-c*.20,-.95,.10))); p['coude_'+L_]=(c*.8,.35,-.5); p['coude_'+R_]=(-c*.75,.25,.25); p['montre']=(); p['pagaie']=(Up,Lo,d); return (p,*C.pose(p))
def pagaie(U_,Lo,d,mats):
    """la pagaie de bois peint : la poignée en travers, le manche, la longue pelle en feuille"""
    U_,Lo,d=(np.array(v,float) for v in(U_,Lo,d)); x=nz(np.cross(d,(0,-1.,0))); y=np.cross(d,x); K=10; Q=[(-.03,.017,.017),(.30,.016,.016),(1.02,.0165,.0165),(1.36,.034,.012),(1.46,.070,.010),(1.62,.090,.008),(1.78,.084,.007),(1.89,.054,.006),(1.95,.012,.005)]; vs=[tuple(U_+d*s+x*a*cos(tau*i/K)+y*b*sin(tau*i/K)) for s,a,b in Q for i in range(K)]; n=len(Q)
    fs=[(K*j+i,K*j+(i+1)%K,K*j+K+(i+1)%K,K*j+K+i) for j in range(n-1) for i in range(K)]+[tuple(range(K))[::-1],tuple(K*(n-1)+i for i in range(K))]; me=bpy.data.meshes.new('pagaie'); me.from_pydata(vs,[],fs); [me.materials.append(m) for m in mats]
    for i,q in enumerate(me.polygons): q.use_smooth=True; q.material_index=min(len(mats)-1,1 if 1.40<(np.mean([vs[v] for v in q.vertices],0)-U_)@d<1.70 else 0)
    h=np.array([-.95,0,0]); e=nz(np.array((-.95 if x[0]>0 else .95,0,0))+x*0); g=nz(np.cross(d,np.cross(np.array((0,-1.,0)),d))); w=bpy.data.meshes.new('poignee'); vw=[tuple(U_-d*.02+g*l+(x*cos(tau*i/8)+d*sin(tau*i/8))*r) for l,r in((-.065,.013),(-.05,.019),(.05,.019),(.065,.013)) for i in range(8)]; w.from_pydata(vw,[],[(8*j+i,8*j+(i+1)%8,8*j+8+(i+1)%8,8*j+8+i) for j in range(3) for i in range(8)]+[tuple(range(8))[::-1],tuple(24+i for i in range(8))]); w.materials.append(mats[0])
    me.update(); w.update(); return [me,w]
def eclaircir(me,garde=9000,g=5):
    """une fourrure vue de si loin n'a pas besoin de tous ses poils : on en garde une part, tirée au sort, un peu plus gros"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    if len(me.polygons)<=garde: return
    e=np.empty(len(me.edges)*2,int); me.edges.foreach_get('vertices',e); e=e.reshape(-1,2); nv=len(me.vertices); k,L_=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(nv,nv)),False)
    if k<200: return
    part=garde/len(me.polygons); ok=np.random.default_rng(g).random(k)<part; v=np.empty(nv*3); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); n=np.empty(nv*3); me.vertices.foreach_get('normal',n); v+=n.reshape(-1,3)*.0011*min(3,part**-.5); me.vertices.foreach_set('co',v.ravel())
    bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[q for q in bm.verts if not ok[L_[q.index]]],context='VERTS'); bm.to_mesh(me); bm.free()
if __name__=='__main__' and sys.argv[1]!='voir':
    nom=sys.argv[1]; X,A,C,O,T_=monte(nom); arm=A['arm']; D_=f"{os.path.dirname(os.path.dirname(os.path.abspath(__file__)))}/sortie/equipage"; os.makedirs(D_,exist_ok=True); tau=2*pi
    F_G={k:q['f'] for k,q in T_['gestes'].items()}|dict(ramer=ramer,barrer=barrer,haler=haler,pagayer=pagayer,pagayer_d=lambda C,t:pagayer(C,t,-1))
    for o in bpy.data.objects:
        for m in o.modifiers:
            if m.type=='SUBSURF': m.levels=m.render_levels=0
    SANS_=tuple(x for x in os.environ.get('SANS','').split(',') if x)      # les pièces laissées à terre (hotte, manteau…)
    os.environ.get('NOMS')=='1' and print('pièces',sorted({o.name.split('.')[0] for o in list(A['O'])+list(O.values()) if not o.hide_render}),flush=True)
    if any('pagayer' in q for q in sys.argv[2].split(',')): PAG_=[m_uni('pagaie-b',(.21,.098,.042),.55),m_uni('pagaie-r',(.012,.045,.24),.55)]
    for q in sys.argv[2].split(','):
        n,g=q.split('='); g,t=g.split('@'); p,D,ph=F_G[g](C,float(t)); G.applique(arm,C,D,ph); tient(O,C,p,D,ph); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); F_=[]
        for o in list(A['O'])+list(O.values()):
            if o.hide_render or o.type!='MESH' or (SANS_ and o.name.startswith(SANS_)): continue
            me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)
            if not len(me.polygons): continue
            me.transform(o.matrix_world); o.name.startswith(('poils','brins','meche','cheveux','barbe')) and eclaircir(me); f=bpy.data.objects.new(f'{n}-{o.name}',me); F_.append(f)
        if 'pagaie' in p: F_+=[bpy.data.objects.new(f'{n}-{m.name}',m) for m in pagaie(*p['pagaie'],PAG_)]
        bpy.data.libraries.write(f'{D_}/{n}.blend',set(F_),compress=True); print(n,len(F_),'pièces',sum(len(f.data.polygons) for f in F_),'faces',os.path.getsize(f'{D_}/{n}.blend')//1024,'ko',flush=True)
        for f in F_: bpy.data.objects.remove(f)
elif __name__=='__main__':
    import navires as NV; from PIL import Image; NV.vide() if hasattr(NV,'vide') else None; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; sc=NV.eclaire(12,2); NV.appoint(); out=sys.argv[2]; r=[]; NV.camera_jeu(sc,260,300,130,250,PXM*4)
    for n in sys.argv[3:]:
        H=NV.homme(n,(0,0,0),0,1.)
        for k in(1,5) : NV.ici(H,(0,0,0),k*pi/4); sc.render.film_transparent=True; sc.render.filepath=out+'_t.png'; bpy.ops.render.render(write_still=True); NV.ici(H,(0,0,0),-k*pi/4); q=Image.open(out+'_t.png').convert('RGBA'); f=Image.new('RGBA',q.size,(110,128,120,255)); f.alpha_composite(q); r.append(f.convert('RGB'))
        [bpy.data.objects.remove(o) for o in H]
    S_=Image.new('RGB',(260*len(r),300)); [S_.paste(q,(260*i,0)) for i,q in enumerate(r)]; S_.save(out); os.remove(out+'_t.png')
