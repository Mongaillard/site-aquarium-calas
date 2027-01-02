# cadre.py <nom> [dt] : la troupe tient-elle dans son image ? Bords atteints (pixels) par geste, sans rien rendre ; dt=2 : une pose sur deux hors attaque.
import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); nom=sys.argv[1]; dt=int(sys.argv[2]) if len(sys.argv)>2 else 2; t0=time.time(); LIM=float(os.environ.get('LIM','95'))
import numpy as np, bpy
from math import pi
ENG=nom in('orc-belier','orc-lance-rocs','mage-belier','mage-canon')
if ENG:
    import engins_peuples as EP; from engins_peuples import *; ENGINS[nom].get('mat')(); N=E.Engin(nom); cad=N.d['cadre']; from troupe import PX
else:
    from troupe import *; import troupe as TR
    X,A,C,O,T_=monte(nom); arm=A['arm']; piv=bpy.data.objects.new('pivot',None); piv.scale=(T_.get('echelle',1),)*3; bpy.context.scene.collection.objects.link(piv); arm.parent=piv
    for o in A['O']+list(O.values()):
        if o.parent_type!='BONE': o.parent=piv
    cad=T_.get('cadre',CADRES.get(T_.get('base',nom),CADRE))
sc=bpy.context.scene; from troupe import camera_; camera_(sc,*cad); cam=sc.camera; bpy.context.view_layer.update(); l,h=cad[:2]
print(nom,'cadre',cad,'monté',round(time.time()-t0),'s',flush=True)
P_=np.array(cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=l,y=h)@cam.matrix_world.inverted())
def pts():
    dg=bpy.context.evaluated_depsgraph_get(); Q=[]
    for o in sc.objects:
        if o.type not in('MESH','CURVE','CURVES') or o.hide_render: continue
        e=o.evaluated_get(dg)
        try: m=e.to_mesh()
        except Exception: continue
        if m is None or not len(m.vertices): continue
        v=np.empty(len(m.vertices)*3,'f4'); m.vertices.foreach_get('co',v); W=np.array(o.matrix_world); v=v.reshape(-1,3); v=v[::max(1,len(v)//4000)]; Q.append(v@W[:3,:3].T+W[:3,3]); e.to_mesh_clear()
    return np.concatenate(Q)
VUES=(0,1,2,3,4,.5,1.5,2.5,3.5)
G_=N.d['gestes'] if ENG else T_['gestes']
for g in('attaque','marche','mort','repos','touche'):
    if g not in G_: continue
    if ENG: L=range(G_[g]['n'])
    else: _,F=geste(C,T_,g); L=range(len(F))
    if time.time()-t0>LIM: print('  pas le temps :',g); continue
    B=[9e9,-9e9,9e9,-9e9]; pire=None
    for i in L:
        if g!='attaque' and i%dt and i!=len(L)-1: continue
        if ENG: N.pose(g,i)
        else: p,D,ph=F[i]; G.applique(arm,C,D,ph); tient(O,C,p,D,ph); bpy.context.view_layer.update()
        P=pts()
        for k in VUES:
            if k%1 and g!='marche': continue
            a=k*pi/4; c,s=np.cos(a),np.sin(a); q=np.c_[P[:,0]*c-P[:,1]*s,P[:,0]*s+P[:,1]*c,P[:,2],np.ones(len(P))]@P_.T; x=(q[:,0]/q[:,3]+1)/2*l; y=(1-q[:,1]/q[:,3])/2*h
            b=[x.min(),x.max(),y.min(),y.max()]; marge=min(b[0],l-b[1],b[2],h-b[3]); 
            if pire is None or marge<pire[0]: pire=(marge,k,i)
            B=[min(B[0],b[0]),max(B[1],b[1]),min(B[2],b[2]),max(B[3],b[3])]
    print(f"  {g:8s} x {B[0]:.0f}..{B[1]:.0f} / {l}   y {B[2]:.0f}..{B[3]:.0f} / {h}   marge {pire[0]:.0f} (vue {pire[1]}, image {pire[2]})",'  <<<< COUPE' if pire[0]<4 else '',flush=True)
print('fini',round(time.time()-t0),'s')
