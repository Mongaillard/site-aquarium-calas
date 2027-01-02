# epaule.py : l'arme posée sur l'épaule. EPAULE (epaule.json) dit, dans le repère du haut du buste (spine_03), le poing (g), l'axe de l'arme (d), le côté de son tranchant (x) et la prise.
#   epaule.py <nom> [poing x,y,z] [azimut] [prise] [tranchant en degrés] : mesure ce que l'arme touche (armure, fourrure, tissu), la relève juste assez pour qu'elle y repose, puis cherche ce qu'elle traverse
#     au repos et en marche, et la relève encore (ou tourne son fer) jusqu'à ce que plus rien ne soit traversé ; écrit la ligne dans epaule.json
#   epaule.py <nom> leve : monte (et incline) l'arme au départ et au retour du coup jusqu'à ce qu'elle ne touche plus ni épaulière ni corne
#   epaule.py <nom> verifie [geste] [instants] : dit seulement ce que l'arme traverse (le poil mis à part, elle s'y enfonce)
import json,os; _F=os.path.join(os.path.dirname(os.path.abspath(__file__)),'epaule.json'); EPAULE=json.load(open(_F)) if os.path.exists(_F) else {}
if __name__=='__main__':
    import sys; from math import atan2,degrees,radians; import numpy as np; import troupe as T; from mathutils import Vector as V; from mathutils.bvhtree import BVHTree; MV,G,bpy=T.MV,T.G,T.bpy
    nom=sys.argv[1]; seul=len(sys.argv)>2 and sys.argv[2] in('verifie','leve'); arg=lambda i,d:sys.argv[i] if len(sys.argv)>i and not seul else d
    main=np.array([float(x) for x in arg(2,'-.225,-.300,1.255').split(',')]); az=float(arg(3,'175')); prise=float(arg(4,'.20')); roule=float(arg(5,'140'))
    X,A,C,O,T_=T.monte(nom); arm=A['arm']; pic=O['pic']
    if 'PRISE' in os.environ: C.epaulee={**C.epaulee,'prise':float(os.environ['PRISE'])}      # pour essayer les portraits (portrait.py : PORTE)
    def tete(o):   # ce qui ne tient qu'à la tête (casque, cheveux, barbe) ne porte pas l'arme
        if o.parent_type=='BONE': return o.parent_bone in('head','neck_01')
        g={i.index:i.name for i in o.vertex_groups}; w=[max(((e.weight,g.get(e.group)) for e in v.groups),default=(0,''))[1] for v in list(o.data.vertices)[::37]]; return bool(w) and sum(q in('head','neck_01') for q in w)>.6*len(w)
    tout=[o for o in bpy.data.objects if o.type=='MESH' and o not in O.values() and not o.hide_render and len(o.data.polygons)]; corps=[o for o in tout if not tete(o)]
    def met(g,t):
        p,D,ph=MV.garde_pic(C,t) if g=='garde' else T_['gestes'][g]['f'](C,t); G.applique(arm,C,D,ph); T.tient(O,C,p,D,ph); bpy.context.view_layer.update(); return p,D,ph,np.array(p['outil'][0]),G.nz(np.array(p['outil'][1]))
    def maillage(o,garde=None):
        e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m=e.to_mesh(); m.calc_loop_triangles(); W=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',W); M=np.array(o.matrix_world); W=W.reshape(-1,3)@M[:3,:3].T+M[:3,3]; L=np.empty(len(m.loop_triangles)*3,int); m.loop_triangles.foreach_get('vertices',L); L=L.reshape(-1,3); e.to_mesh_clear(); return W,L if garde is None else L[garde(W)[L].all(1)]
    porte=T_['gestes']['marche']['f'] is MV.TROUPES['sapeur']['gestes']['marche']['f']      # le spectre plane, sa faux droite : elle n'est sur l'épaule que dans son portrait
    def traverse(poses=None):
        r={}; poses=poses or ([(sys.argv[3],float(t)) for t in sys.argv[4].split(',')] if seul and len(sys.argv)>4 else [('garde',0.)]+[('marche',t) for t in(.0,.25,.5,.75)]*porte)
        for g,t in poses:
            p,D,ph,o0,ax=met(g,t); W,L=maillage(pic,lambda W:(W-o0)@ax>p['prise_r']+.11); B=BVHTree.FromPolygons(W.tolist(),L.tolist())
            for o in tout:
                if o.name.startswith('poils'): continue
                W,L=maillage(o); h=BVHTree.FromPolygons(W.tolist(),L.tolist()).overlap(B) if len(L) else []
                if h: s=(W[L[[q for q,_ in h]].ravel()]-o0)@ax; r[o.name]=max(r.get(o.name,(0,)),(len(h),round(float(s.min()),2),round(float(s.max()),2)))
        return r
    Dr,phr=C.pose({**MV._S0}); R=Dr['spine_03']; P0=C.place(Dr,phr)['spine_03']
    def regle(el,roule):
        d=MV.dir_(el,az); u=np.array((0,0,1.)); u=G.nz(u-d*d[2]); x=np.array((-1.,0,0)); x=G.nz(x-d*(x@d)); a=radians(roule); x=np.cos(a)*x+np.sin(a)*u      # tranchant : 0 à plat vers l'extérieur, 90 dressé, 180 à plat vers la tête ; à 140 les caméras du jeu voient le fer de face
        C.epaulee=dict(g=[round(float(q),4) for q in R.T@(main-P0)],d=[round(float(q),4) for q in R.T@d],x=[round(float(q),4) for q in R.T@x],prise=prise)
    if len(sys.argv)>2 and sys.argv[2]=='leve':
        C.epaulee['leve']=[[0,0],[0,0]]
        for k,ts in enumerate(((0,1/14,2/14),(11/14,12/14,13/14))):
            essais=[]
            for h,e in sorted(((h,e) for h in(0,.05,.10,.15,.20) for e in(0,8,-8,16,-16)),key=lambda q:q[0]*8+abs(q[1])*.04):
                C.epaulee['leve'][k]=[h,e]; r=traverse([('attaque',t) for t in ts]); essais.append((sum(q[0] for q in r.values()),len(essais),[h,e])); print('LEVE',nom,k,h,e,r or 'rien',flush=True)
                if not r: break
            C.epaulee['leve'][k]=min(essais)[2]
        l=C.epaulee['leve']
        J=json.load(open(_F)); J[nom]={**C.epaulee}; json.dump(J,open(_F,'w'),indent=0); print('GARDE',nom,l); sys.exit()
    if seul:
        for t in (sys.argv[4].split(',') if len(sys.argv)>4 else ('',)): sys.argv[4:]=[t] if t else []; print('TRAVERSE',nom,t,traverse() or 'rien',flush=True)
        sys.exit()
    el=48.; bas,haut=30.,76.
    for k in range(14):
        if haut-bas<.8:
            if el<36: main[2]-=.045; bas,haut,el=30.,76.,42.      # l'épaule est basse : le poing descend plutôt que de coucher l'arme
            else: break
        regle(el,roule); p,D,ph,o0,ax=met('garde',0.); vs=[];fs=[]
        for o in corps: W,L=maillage(o); fs+=(L+len(vs)).tolist(); vs+=W.tolist()
        B=BVHTree.FromPolygons(vs,fs); F=o0+ax*prise; W=np.array([pic.matrix_world@v.co for v in pic.data.vertices]); s=(W-o0)@ax; W=W[s>prise+.13]; s=s[s>prise+.13]; need=[];pen=[]
        for w,q in zip(W[::2],s[::2]):
            h=B.ray_cast(V((w[0],w[1],w[2]+.30)),V((0,0,-1)),.60)[0]
            if h is None: continue
            pen.append((h.z-w[2],q,w[0],w[1])); c=F+ax*(q-prise); need.append(degrees(atan2(h.z-w[2]+c[2]-F[2],np.linalg.norm(c[:2]-F[:2]))))
        a,q,cx,cy=max(pen); print(f'tour {k} : élévation {el:.1f}  enfoncée de {1000*a:.0f} mm à {q:.2f} m du talon, x {cx:.2f} y {cy:.2f}',flush=True)
        if abs(a)<.004:
            if el>=36: break
            haut=bas; continue
        if a>0: bas=el
        else: haut=el
        el=float(np.clip(max(need),bas+.25*(haut-bas),haut-.25*(haut-bas)))      # entre la dernière qui touche et la dernière qui ne touche pas
        if haut-bas<.8: el=haut
    for k in range(12):
        regle(el,roule); r=traverse(); print(f'contrôle {k} : élévation {el:.1f} tranchant {roule:.0f} traverse',r or 'rien',flush=True)
        if not r: break
        if any(tete(bpy.data.objects[n]) for n in r) and roule>90: roule-=12
        if any(not tete(bpy.data.objects[n]) for n in r): el+=1.
    J=json.load(open(_F)) if os.path.exists(_F) else {}; J[nom]=C.epaulee; json.dump(J,open(_F,'w'),indent=0); print('GARDE',nom,round(el,1),C.epaulee)
