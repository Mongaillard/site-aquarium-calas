# ombres.py : l'ombre portée au sol de chaque pose, calculée sur la vraie forme (corps, étoffes, armes), sous le soleil des bâtiments.
#   ombres.py <nom> [geste,geste]   ->   sortie/ombres/<nom>-<geste>.npz   (8 directions : le soleil ne tourne pas avec la troupe)
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import numpy as np
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PXM=25.65; EL=40*np.pi/180; SOL=(.50,-.06); D=2; F=4        # D pixels par pixel monde ; F : finesse du semis
W,H=170,110; AX,AY=70,62; GRANDE=(300,220,140,120)          # la case de travail, en pixels monde, et le point au sol
R_=np.random.default_rng(3)
VIRAGE=bool(os.environ.get('VIRAGE')); VUES=[k+(.5 if VIRAGE else 0) for k in range(8)]; SUITE='-virage' if VIRAGE else ''   # VIRAGE=1 : les vues à mi-chemin, dans <nom>-<geste>-virage.npz
def semis(V,T,pas=.0042):
    """des points sur toute la surface, un tous les 4 mm environ"""
    a,b,c=(V[T[:,i]] for i in range(3)); s=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2; n=np.minimum(np.ceil(s/pas**2).astype(int),4000)+1; i=np.repeat(np.arange(len(T)),n); u,v=R_.random((2,len(i))); k=u+v>1; u[k],v[k]=1-u[k],1-v[k]; return a[i]+(b[i]-a[i])*u[:,None]+(c[i]-a[i])*v[:,None]
def flou(a,s):
    from scipy.ndimage import gaussian_filter; return gaussian_filter(a,s)
def ombre(P,k):
    """(ombre du soleil, contact) entre 0 et 1, à D pixels par pixel monde"""
    # (Le jeu retourne en miroir les vues 1 à 3 pour faire 7 à 5 : l'ombre est donc celle du corps retourné.)
    a=min(k,8-k)*np.pi/4; x=P[:,0]*np.cos(a)-P[:,1]*np.sin(a); y=P[:,0]*np.sin(a)+P[:,1]*np.cos(a); x=-x if k>4 else x; z=np.maximum(P[:,2],0); e=PXM*D*F/2
    def pose(x,y,p=None):
        i=np.round(AX*D*F/2+x*e).astype(int); j=np.round(AY*D*F/2-y*np.sin(EL)*e).astype(int); g=np.zeros((H*D*F//2,W*D*F//2)); ok=(i>=0)&(j>=0)&(i<g.shape[1])&(j<g.shape[0]); assert not len(ok) or ok.mean()>.999,'case trop petite'; 
        if p is None: g[j[ok],i[ok]]=1
        else: q=np.argsort(p[ok],kind='stable'); g[j[ok][q],i[ok][q]]=p[ok][q]   # le plus fort reste : même résultat que maximum.at, bien plus vite
        return g
    f=F//2; red=lambda g:g.reshape(H*D,f,W*D,f).mean((1,3)); s=red(pose(x+SOL[0]*z,y+SOL[1]*z)); b=z<.22; c=red(pose(x[b],y[b],(1-z[b]/.22)**1.5)); return flou(s,.55),flou(c,1.7*D/2)
if __name__=='__main__':
    import bpy; nom=sys.argv[1]; qui=sys.argv[2].split(',') if len(sys.argv)>2 else None; os.makedirs(f'{R}/sortie/ombres',exist_ok=True)
    if nom=='champion':
        from champion import *; arm,co=construire2(2500); arm.scale=(TAILLE,)*3; GG={g:images(g) for g in IM}; poser_=lambda f:(poser(arm,*f))
    else:
        import troupe as TR; X,A,C,O,T_=TR.monte(nom); W,H,AX,AY=GRANDE if T_.get('base',nom) in('eclaireur','cavalier','archer-monte','triton','pretresse') or T_.get('grande') or T_.get('echelle',1)>=1.2 else (W,H,AX,AY); ECHELLE=T_.get('echelle',1); GG={g:TR.geste(C,T_,g)[1] for g in T_['gestes'] if not qui or g in qui}
        def poser_(f): p,d,ph=f; TR.G.applique(A['arm'],C,d,ph); TR.tient(O,C,p,d,ph)
    for o in bpy.data.objects:
        for m in o.modifiers:
            if m.type=='SUBSURF': m.levels=0
    def points():
        bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); L=[]
        for o in bpy.context.scene.objects:
            if o.type=='CURVES':   # le panache : des crins, pas une surface
                e=o.evaluated_get(dg); v=np.empty(len(e.data.points)*3); e.data.points.foreach_get('position',v); M_=np.array(e.matrix_world); v=v.reshape(-1,3); v=np.concatenate([v[1:]*u+v[:-1]*(1-u) for u in(0,.33,.67)]) if len(v) else v; ln=np.tile(np.linalg.norm(np.diff(v[:len(v)//3],axis=0,append=v[:1]),axis=1),3)[:len(v)]; L.append((v[ln<.08])@M_[:3,:3].T+M_[:3,3])
            if o.type!='MESH' or o.hide_render: continue
            e=o.evaluated_get(dg); m=e.to_mesh(); m.calc_loop_triangles(); v=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',v); t=np.empty(len(m.loop_triangles)*3,int); m.loop_triangles.foreach_get('vertices',t); M_=np.array(e.matrix_world); v=v.reshape(-1,3)@M_[:3,:3].T+M_[:3,3]; e.to_mesh_clear()
            if len(t): L.append(semis(v,t.reshape(-1,3)))
        return np.concatenate(L)*(ECHELLE if nom!='champion' else 1)
    for g,F_ in GG.items():
        if qui and g not in qui: continue
        S=[]
        for f in F_: poser_(f); P=points(); S.append([ombre(P,k) for k in VUES])
        S=np.array(S); np.savez_compressed(f'{R}/sortie/ombres/{nom}-{g}{SUITE}.npz',s=(S*255).round().astype(np.uint8)); print(g,S.shape,flush=True)
    print('FINI')
