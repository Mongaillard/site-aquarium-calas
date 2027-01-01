# ocelans_jaguars.py : les jaguars de l'enclos et des camps : le grand jaguar de jaguar.py, sans poil (il ne se voit plus à cette taille), figé dans une pose et rangé dans sortie/jaguars/<pose>.npz.
#   ocelans_jaguars.py [poses]          refait les jaguars       ocelans_jaguars.py essai <image> [poses] : leurs silhouettes de profil et de dessus, sans calcul d'image
import sys,os; ICI_=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); DOS=f'{ICI_}/sortie/jaguars'
TAILLE=.62
_q=(0,)*4
POSES={'debout':dict(oreille=4,cou=(8,6,4),tete=4,cou_l=(4,6,8),tete_l=16,queue=(10,14,-20,-34)),
 'marche':dict(oreille=2,cou=(16,10,4),tete=-4,cou_l=(2,3,4),tete_l=6,queue=(6,12,-26,-38),membres=dict(bras_l=-26,avbras_l=4,sabot_av_l=16,bras_r=22,avbras_r=6,sabot_av_r=-20,cuisse_l=20,jambe_l=-4,sabot_ar_l=-14,cuisse_r=-20,jambe_r=2,sabot_ar_r=16)),
 'rode':dict(oreille=-8,cou=(30,16,4),tete=-22,cou_l=(-4,-6,-8),tete_l=-10,queue=(16,10,-20,-30),membres=dict(bras_r=-26,avbras_r=4,sabot_av_r=16,bras_l=22,avbras_l=6,sabot_av_l=-20,cuisse_r=20,jambe_r=-4,sabot_ar_r=-14,cuisse_l=-20,jambe_l=2,sabot_ar_l=16)),
 'couche':dict(oreille=2,cou=(-2,2,2),tete=8,cou_l=(8,8,8),tete_l=10,queue=(44,26,8,2),membres={f'{k}_{c}':v for c in 'lr' for k,v in dict(bras=42,avbras=-112,canon_av=0,paturon_av=0,sabot_av=48,cuisse=-62,jambe=118,canon_ar=-112,sabot_ar=52).items()})}
def fige(nom):
    from commun import vide; import numpy as np,bpy; vide(); from engins_jungle import mat_jungle; import engins_jungle as EJ,cheval as CH,jaguar as JG,jungle_montures as JM
    from jungle import matieres_jungle; from harnais import matieres_tenues; X=matieres_tenues(); 
    from boreens_betes import matieres_monture; matieres_jungle(X); matieres_monture(X); H=JG.jaguar(X); import jaguar_harnais as JH; JH.matieres_harnais(X); col=JH.collier_jade(H,X)+JG.bandeau(H,X)
    H['soies']=type('S',(),{'pose':lambda s:None})(); q=POSES[nom]; import allures as AL; q={**AL.pose_allure(q[0],q[1]),**q[2]} if isinstance(q,tuple) else q; CH.pose_cheval(H,q); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); P=[];C=[];F=[];n0=0
    for o in H['O']+col:
        if o.type!='MESH' or o.name.startswith('moustache'): continue
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); me.transform(o.matrix_world); k=len(me.vertices)
        if not k: continue
        v=np.empty(k*3,'f4'); me.vertices.foreach_get('co',v); a=me.color_attributes.get('robe'); m=(me.materials[0].name if me.materials else '')
        if a and len(a.data)==k: c=np.empty(k*4,'f4'); a.data.foreach_get('color',c); c=c.reshape(-1,4)[:,:3]
        else: c=np.tile({'b':(-1,0,0)}.get('b') if 'bleu' in m else (.42,.25,.05) if m.startswith('or') else (.05,.24,.14) if 'jade' in m else (.03,.022,.016),(k,1)).astype('f4')
        me.calc_loop_triangles(); t=np.empty(len(me.loop_triangles)*3,'i4'); me.loop_triangles.foreach_get('vertices',t); P.append(v.reshape(-1,3)); C.append(c); F.append(t.reshape(-1,3)+n0); n0+=k; print(o.name,m,k)
    P,C,F=np.concatenate(P),np.concatenate(C),np.concatenate(F); P[:,2]-=np.percentile(P[:,2],4. if nom=='couche' else .2); P*=TAILLE; os.makedirs(DOS,exist_ok=True); np.savez_compressed(f'{DOS}/{nom}.npz',P=P,C=C,F=F.astype('i4')); print('FIGE',nom,len(P),P.min(0).round(2),P.max(0).round(2),flush=True)
def essai(out,noms):
    import numpy as np; from PIL import Image; W=Image.new('RGB',(900,320*len(noms)),(120,120,118))
    for i,n in enumerate(noms):
        d=np.load(f'{DOS}/{n}.npz'); P,C=d['P'],np.abs(d['C']); k=150; im=np.full((320,900,3),120,'u1')
        for j,(a,b,cx,s) in enumerate(((1,2,220,0),(0,1,480,2),(0,2,760,1))): z=(P[:,0] if s==0 else -P[:,1] if s==1 else P[:,2]); o=np.argsort(z); u=(cx+P[o,a]*k).astype(int); v=((290 if b==2 else 160)-P[o,b]*k).astype(int); ok=(u>=0)&(u<900)&(v>=0)&(v<320); im[v[ok],u[ok]]=(np.clip(C[o][ok]*1.6,0,1)**(1/2.2)*255).astype('u1')
        W.paste(Image.fromarray(im),(0,320*i))
    W.save(out)
def charge(nom):
    """(P, couleurs, facettes) d'une pose ; refaite au besoin"""
    import numpy as np; f=f'{DOS}/{nom}.npz'
    if not os.path.exists(f): import subprocess; subprocess.check_call([sys.executable,os.path.abspath(__file__),nom])
    d=np.load(f); return d['P'],d['C'],d['F']
if __name__=='__main__':
    sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); a=sys.argv[1:]
    if a[:1]==['essai']: essai(a[1],a[2:] or list(POSES))
    else: [fige(n) for n in (a or POSES)]
