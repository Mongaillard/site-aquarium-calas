from forge import *; import poing as pg, os2
from os2 import B,ORDRE
def np3(R): return M([list(map(float,r)) for r in R])
def cadre(n,f,up): return M([[n[i],-f[i],up[i]] for i in range(3)]).to_4x4()
def construire2(poils=9000,rayon=1.0):
    vide(); arm0,_=charge('champion','garde',0); arm0.data.pose_position='REST'; bpy.context.view_layer.update()
    for o in list(bpy.data.objects):
        if 'cosphere' in o.name or 'accessoire' in o.name: bpy.data.objects.remove(o)
    co=bpy.data.objects['personnage_corps']; mw=co.matrix_world.copy(); co.data.transform(mw); co.parent=None; co.matrix_world=M.Identity(4); co.modifiers.clear(); co.vertex_groups.clear(); bpy.data.objects.remove(arm0)
    # retire mains et restes de poignets
    me=co.data; bm=bmesh.new(); bm.from_mesh(me); sup=[]
    for v_ in bm.verts:
        for c in('Left','Right'):
            a,b=V(B[c+'LowerArm'][0]),V(B[c+'LowerArm'][1]); d=(b-a).normalized(); e=(v_.co-a).dot(d)
            if e>(b-a).length-.062 and v_.co.x*a.x>0 and abs(v_.co.x)>.42 and .62<v_.co.z<1.05: sup.append(v_); break
    bmesh.ops.delete(bm,geom=sup,context='VERTS'); bm.to_mesh(me); bm.free(); corps(co); co.data.materials.clear(); co.data.materials.append(mat_corps())
    X=np.array([v_.co for v_ in me.vertices]); E=[tuple(e.vertices) for e in me.edges]; N,W=os2.poids(X,E)
    ad=bpy.data.armatures.new('squelette'); arm=bpy.data.objects.new('squelette',ad); bpy.context.collection.objects.link(arm); bpy.context.view_layer.objects.active=arm; bpy.ops.object.select_all(action='DESELECT'); arm.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
    for n in ORDRE: b=ad.edit_bones.new(n); b.head,b.tail=V(B[n][0]),V(B[n][1]); b.parent=ad.edit_bones[B[n][2]] if B[n][2] else None
    bpy.ops.object.mode_set(mode='OBJECT')
    for k,n in enumerate(N):
        g=co.vertex_groups.new(name=n)
        for i in np.nonzero(W[:,k]>.004)[0]: g.add([int(i)],float(W[i,k]),'REPLACE')
    md=co.modifiers.new('os','ARMATURE'); md.object=arm; md.use_deform_preserve_volume=True; bpy.ops.object.select_all(action='DESELECT'); co.select_set(True); bpy.context.view_layer.objects.active=co; bpy.ops.object.modifier_move_to_index(modifier='os',index=0); co.parent=arm
    mats=matieres(); acier,or_,em,cuir,ge,pl=mats; F=mats[:5]
    # main droite + épée ; main gauche + bouclier : repères tirés de l'avant-bras, pouce vers l'avant
    for c in('Right','Left'):
        a,w=V(B[c+'LowerArm'][0]),V(B[c+'LowerArm'][1]); f=(w-a).normalized(); up=V((0,-1,0)); up=(up-f*up.dot(f)).normalized(); n=up.cross(f) if c=='Right' else f.cross(up)
        Mf=M.Translation(w)@cadre(n,f,up)@M.Translation((.031,-.088,.008))
        P_=pg.poing(F); 
        if c=='Right':
            for o in epee(F)+P_: o.matrix_world=Mf@o.matrix_basis if o in P_ else Mf@o.matrix_basis; pg.lie([o],arm,'RightHand')
        else:
            P_.append(tube('b_poignee',[(0,0,z) for z in np.linspace(-.085,.055,12)],.0115,cuir)); 
            for o in P_: o.matrix_world=Mf@o.matrix_world
            Ms=M.Translation(w+f*.015-n*.062)@M([[-f[i],n[i],up[i]] for i in range(3)]).to_4x4(); Bq=bouclier(F)
            for o in Bq: o.matrix_world=Ms@o.matrix_basis
            Mi=Ms.inverted()
            for z in(-.078,.048):
                p=Mi@(Mf@V((0,0,z))); r=(p.x**2+p.z**2)**.5; k=min(1,.19/r); q=V((p.x*k,-.012,p.z*k)); t=tube('b_patte',[p.lerp(q,j/7) for j in range(8)],.0085,or_,res=3); t.matrix_world=Ms; s=pg.boule('b_rivet',p,.0135,or_); s.matrix_world=Ms; P_+=[t,s]
            pg.lie(P_+Bq,arm,'LeftLowerArm')
        pg.lie(pg.manchette(F,w-f*.002,a),arm,c+'LowerArm')
    pg.lie(panache(pl,or_,acier,M.Identity(4),poils),arm,'Head'); return arm,co
def poser(arm,D,p,f=None):
    """D : rotations monde {os:3x3}, p : position des hanches"""
    pose={}
    for n in ORDRE:
        pb=arm.pose.bones[n]; rest=pb.bone.matrix_local; par=B[n][2]
        h=V(B[n][0]) if par is None else (V(p) if n=='Hips' else pose[par]@pb.parent.bone.matrix_local.inverted()@V(B[n][0]))
        R=np3(D[n]) if n in D else (pose[par].to_3x3()@pb.parent.bone.matrix_local.to_3x3().inverted() if par else M.Identity(3))
        T=(R@rest.to_3x3()).to_4x4(); T.translation=h; pose[n]=T
        bs=rest.inverted()@T if par is None else rest.inverted()@pb.parent.bone.matrix_local@pose[par].inverted()@T
        pb.rotation_mode='QUATERNION'; l,q,_=bs.decompose(); pb.location=l; 
        if f is not None and f>0: q0=pb.rotation_quaternion.copy(); q=q if q.dot(q0)>=0 else -q
        pb.rotation_quaternion=q
        if f is not None: pb.keyframe_insert('rotation_quaternion',frame=f); (pb.keyframe_insert('location',frame=f) if n in('Hips','Root') else None)
