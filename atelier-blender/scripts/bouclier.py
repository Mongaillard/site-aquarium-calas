# bouclier.py : le bouclier tenu à l'écart du corps. ECART (bouclier.json) dit, pour chaque troupe et chaque geste, de combien de mètres le bouclier s'éloigne (vers l'avant, le long de sa normale) à chaque image.
#   bouclier.py <nom> mesure : dit seulement ce qui passe à travers le bouclier (au plus profond, par geste et par image)
#   bouclier.py <nom>        : cherche l'écart juste suffisant, lissé d'une image à l'autre, et l'écrit dans bouclier.json
import json,os; _F=os.path.join(os.path.dirname(os.path.abspath(__file__)),'bouclier.json'); ECART=json.load(open(_F)) if os.path.exists(_F) else {}
def ecarte(p,l,t,b):   # p : la pose ; l : l'écart de chaque image du geste ; t : l'instant ; b : le geste boucle
    n=len(l); x=t*(n if b else n-1); i=int(x); k=x-i; e=l[i%n if b else min(i,n-1)]*(1-k)+l[(i+1)%n if b else min(i+1,n-1)]*k
    c,z,h=p['ecu']; m=sum(q*q for q in z)**.5; p['ecu']=(tuple(a+e*q/m for a,q in zip(c,z)),z,h)
if __name__=='__main__':
    import sys; import numpy as np; import troupe as T; from mathutils import Vector as V; from mathutils.bvhtree import BVHTree; MV,G,bpy=T.MV,T.G,T.bpy
    nom=sys.argv[1]; seul=len(sys.argv)>2; X,A,C,O,T_=T.monte(nom); arm=A['arm']; b=O.get('bouclier') or O.get('pavois')
    if not b: print('SANS BOUCLIER',nom); sys.exit()
    # la face avant du bouclier, dans son repère (z vers l'avant), relevée sur une grille d'un centimètre
    v=np.array([q.co for q in b.data.vertices]); lo,hi=v[:,:2].min(0),v[:,:2].max(0); nx,ny=(np.ceil((hi-lo)/.01)).astype(int)+1; B=BVHTree.FromPolygons(v.tolist(),[tuple(q.vertices) for q in b.data.polygons]); Z=np.full((nx,ny),np.nan)
    for i in range(nx):
        for j in range(ny):
            h=B.ray_cast(V((lo[0]+i*.01,lo[1]+j*.01,1.)),V((0,0,-1)),1.045)[0]      # rien sous -4,5 cm : la poignée ne compte pas
            if h is not None: Z[i,j]=h.z
    tout=[o for o in bpy.data.objects if o.type=='MESH' and o not in O.values() and not o.hide_render and len(o.data.polygons)]
    def points(o):
        e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m=e.to_mesh(); W=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',W); M=np.array(o.matrix_world); e.to_mesh_clear(); W=W.reshape(-1,3)[::max(1,len(W)//24000)]; return W@M[:3,:3].T+M[:3,3]
    def loin(W,a,c,r): d=c-a; k=np.clip((W-a)@d/(d@d),0,1.15); return np.linalg.norm(W-a-k[:,None]*d,axis=1)>r
    def creuse(p,D,ph):   # de combien avancer le bouclier pour que plus rien du corps ne le traverse (les avant-bras mis à part : l'un le porte, l'autre frappe)
        G.applique(arm,C,D,ph); T.tient(O,C,p,D,ph); bpy.context.view_layer.update(); P=C.place(D,ph); M=np.array(b.matrix_world); R,o0=M[:3,:3],M[:3,3]; pire=(0.,'')
        for o in tout:
            if o.name.startswith('poils'): continue
            W=points(o); W=W[loin(W,P['lowerarm_l'],P['hand_l'],.17 if nom[:3]=='orc' else .13)&loin(W,P['lowerarm_r'],P['hand_r'],.11)]; W=W[W[:,2]>.24]      # les pieds dépassent sous le bouclier, c'est naturel
            L=(W-o0)@R; ij=np.round((L[:,:2]-lo)/.01).astype(int); ok=((ij>=0)&(ij<(nx,ny))).all(1); L=L[ok]; ij=ij[ok]; d=L[:,2]-Z[ij[:,0],ij[:,1]]+.012; d=d[np.isfinite(d)&(d<.45)]      # .012 : ce qui affleure la face avant à un doigt près
            if len(d) and d.max()>pire[0]: pire=(float(d.max()),o.name)
        return pire
    def prise(p,D,ph):   # l'écart (mm) entre la main gauche et la poignée : le bras a sa longueur
        c,z,h=(np.array(q,float) for q in p['ecu']); g=c-G.nz(z)*.060; m=C.main['l']; q=C.place(D,ph)['hand_l']+D['hand_l']@(m['f']*m['L']*m['poigne'].k+m['n']*(m['poigne'].paume+p.get('rayon',C.rayon)-.0015)); return 1000*float(np.linalg.norm(q-g))
    R_={}; C.ecart=None
    for g_,g in T_['gestes'].items():
        if g_=='mort': continue
        n,bo=g['n'],g.get('boucle',True); t=[i/n if bo else i/(n-1) for i in range(n)]; F=[g['f'](C,x) for x in t]
        if 'ecu' not in F[0][0]: continue
        m=[creuse(*f) for f in F]; e=np.array([q[0] for q in m]); print('AVANT',nom,g_,[round(100*float(q),1) for q in e],'main',max(round(prise(*f)) for f in F),sorted({q[1] for q in m if q[0]>.005}),flush=True)
        if seul or e.max()<.004: continue
        s=e.copy()
        for tour in range(5):      # avancer le bouclier change le bras et l'épaule : on remesure, on rajoute ce qui manque, on lisse
            d=np.array([max(np.roll(s,k)[i] if bo else s[np.clip(i-k,0,n-1)] for k in(-1,0,1)) for i in range(n)]); q=np.pad(d,3,mode='wrap' if bo else 'edge'); w=np.array([.06,.12,.2,.24,.2,.12,.06]); l=np.maximum(np.convolve(q,w,'valid'),0)
            C.ecart=(l.tolist(),bo); FF=[(setattr(C,'instant',x),g['f'](C,x))[1] for x in t]; r=np.array([creuse(*f)[0] for f in FF]); main=[prise(p,D,ph) for p,D,ph in FF]
            print('TOUR',tour,nom,g_,'écart',[round(100*float(q),1) for q in l],'reste',[round(100*float(q),1) for q in r],'main hors de la poignée (mm)',[round(q) for q in main],flush=True)
            if r.max()<.006: break
            s=s+np.maximum(r,0)*1.05
        R_[g_]=[round(float(q),4) for q in l]; C.ecart=None
    if not seul:
        import fcntl; verrou=open('/tmp/bouclier.verrou','w'); fcntl.flock(verrou,fcntl.LOCK_EX)      # plusieurs troupes à la fois : chacune écrit à son tour
        J=json.load(open(_F)) if os.path.exists(_F) else {}; J[nom]=R_; json.dump(J,open(_F,'w'),indent=0); print('GARDE',nom,{k:max(q) for k,q in R_.items()})
