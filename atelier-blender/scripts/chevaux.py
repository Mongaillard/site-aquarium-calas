# chevaux.py [noms] : le nouveau cheval (cheval.py), sans cavalier, figé pour peupler les écuries ; rangé dans perso/m-<nom>.blend
# comme les autres bêtes de modeles.py ; de même le dromadaire du méhariste (fauves.py), tout harnaché, pour les bâtiments solariens. « essai <image> » : une planche des poses.
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from harnais import *
from commun import *
import numpy as np, math
from mathutils import Matrix, Vector as V
TAILLE=.735   # même hauteur au garrot que les anciennes bêtes : les décors ne bougent pas
debout=dict(oreille=4,cou=(4,3,2),tete=2,queue=(0,)*4)
POSES={'cheval-bai':('bai',{**debout,'tete_l':14,'cou_l':(3,5,8)},'selle'),
 'cheval-blanc':('gris',{**debout,'cou':(7,4,2),'tete':0,'cou_l':(1,2,3),'tete_l':5},'selle'),
 'cheval-boit':('gris',dict(oreille=-6,cou=(60,14,0),tete=-46,rein=3,membres=dict(bras_l=-13,avbras_l=0,sabot_av_l=13,bras_r=8,avbras_r=0,sabot_av_r=-8),queue=(0,)*4),'selle'),
 'cheval-broute':('bai',dict(oreille=-6,cou=(74,20,2),tete=-66,rein=3,membres=dict(bras_l=-20,avbras_l=0,sabot_av_l=20,bras_r=10,sabot_av_r=-10),queue=(0,)*4),'selle'),
 'cabre':('bai',dict(tangage=-46,cou=(16,12,10),tete=20,oreille=6,queue=(62,-6,-14,-10),crin=14,membres=dict(cuisse_l=30,jambe_l=14,canon_ar_l=0,sabot_ar_l=2,cuisse_r=38,jambe_r=8,canon_ar_r=2,omoplate_l=-14,bras_l=-34,avbras_l=-4,canon_av_l=84,paturon_av_l=30,omoplate_r=-6,bras_r=-10,avbras_r=-22,canon_av_r=74,paturon_av_r=34)),None),
 'dromadaire':('dromadaire',{**debout,'cou':(2,2,2),'tete':4,'cou_l':(3,5,7),'tete_l':8},'mehari'),
 'dromadaire-boit':('dromadaire',dict(oreille=-6,cou=(58,26,6),tete=-44,rein=2,membres=dict(bras_l=-12,avbras_l=0,sabot_av_l=12,bras_r=4,avbras_r=0,sabot_av_r=-4),queue=(0,)*4),'mehari')}
def fabrique(nom):
    robe,q,tenue=POSES[nom]; X=matieres_tenues(); matieres_monture(X)
    if tenue=='mehari': H=dromadaire(X); CH.pose_cheval(H,q); bpy.context.view_layer.update(); return X,H,H['O']
    H=CH.cheval(X,robe); O=H['O']
    if tenue=='selle': O+=[tapis(H,X,-.34,.40,.66,X.housse,X.galon)]+selle(H,X,haut=.45,siege=X.laine)+sangles(H,X)
    if tenue: O+=bridon(H,X)
    CH.pose_cheval(H,q); bpy.context.view_layer.update(); return X,H,O
def dromadaire(X):
    """celui du méhariste, sans son cavalier ; à cette taille son poil ne se voit plus : la peau prend la couleur du pelage"""
    import fauves as F; F.matieres_soleil2(X); H=F.bete('dromadaire',X,dru=.02,housse=(-.10,.47,lambda u:.62-.05*abs(2*u-1)**3)); H['O']+=F.harnache_dromadaire(H,X)
    o=next(o for o in H['O'] if o.name.split('.')[0]=='robe'); n=np.array([v.normal for v in o.data.vertices]); c=F.robe('dromadaire',H['P'],n)[1]*(.95,.77,.58); o.data.color_attributes['robe'].data.foreach_set('color',np.c_[c,np.ones(len(c))].astype('f4').ravel()); return H
def range_(nom):
    vide(); X,H,O=fabrique(nom); dg=bpy.context.evaluated_depsgraph_get(); C=bpy.data.collections.new('m-'+nom); P=[]; t_=.70 if nom.startswith('drom') else TAILLE; ech=Matrix.Scale(t_,4)
    for o in O:
        if o.type!='MESH': continue
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); me.transform(o.matrix_world)
        if len(me.vertices): P.append(np.array([v.co for v in me.vertices]))
        n=bpy.data.objects.new('m-'+nom,me); C.objects.link(n)
        for m in me.materials:
            if m and not m.name.startswith(('tapis','galon','vif-')): m.name={'housse':'tapis','bleu':'tapis','galon':'galon'}.get(m.name.split('.')[0],'vif-'+m.name)
    z=min(p[:,2].min() for p in P)
    for me in {o.data for o in C.objects}: me.transform(ech@Matrix.Translation((0,0,-z)))
    A=np.concatenate(P)*t_; print('FIGE',nom,'sommets',len(A),'min',A.min(0).round(2),'max',A.max(0).round(2),flush=True)
    bpy.data.libraries.write(f'{S}/perso/m-{nom}.blend',{C},path_remap='ABSOLUTE')
def essai(nom,out):
    from PIL import Image; import os; vide(); X,H,O=fabrique(nom); sc=eclaire(12,2,False); appoint(); reflets(sc); sc.cycles.use_denoising=True; objet('sol',[(-6,-6,0),(6,-6,0),(6,6,0),(-6,6,0)],[(0,1,2,3)],m_uni('pre',(.115,.150,.040),.95),False); I_=[]
    for an,el in((-90,4),(-35,30)):
        a,e=map(math.radians,(an,el)); v=V((-math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e))); cd=bpy.data.cameras.new('c'); cd.type='ORTHO'; cd.ortho_scale=3.3; co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); co.location=V((0,-.1,1.15))+v*12; co.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler(); sc.camera=co; sc.render.resolution_x=sc.render.resolution_y=420; f=f'{out}-{an}.png'; sc.render.filepath=f; bpy.ops.render.render(write_still=True); I_.append(Image.open(f).convert('RGB')); os.remove(f)
    q=Image.new('RGB',(840,420)); [q.paste(k,(i*420,0)) for i,k in enumerate(I_)]; q.save(f'{out}-{nom}.png'); print('FINI',nom,flush=True)
if __name__=='__main__':
    if sys.argv[1:2]==['essai']: [essai(n,sys.argv[2]) for n in sys.argv[3:]]
    else: [range_(n) for n in sys.argv[1:] or POSES]
