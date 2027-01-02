# morts.py : les Morts-vivants, d'après les images de référence de l'auteur (atelier-blender/morts-vivants-consignes.md).
# Leur corps est un squelette sculpté (ossements.py) cousu aux mêmes articulations que tous les autres : ils prennent les mêmes gestes, les mêmes habits.
from boreens import *
import ossements as OS_, morts_matieres as MM
from morts_matieres import os_,lueur_,halo_,attr_,math_
FIN=os.environ.get('PORTRAIT')=='1'
def anatomie_os():
    A=anatomie(.45,.30,.72,sexe='male'); grossir(A,'head',1.12); [grossir(A,'hand_'+c,1.20) for c in 'lr']; return A
def sculpte_os(fin=None):
    """refait et range tous les os (une fois pour toutes : perso/os-corps*.npz)"""
    OS_.FIN=1. if (FIN if fin is None else fin) else 1.55; R=OS_.tout(anatomie_os()['B']); D={}
    P,F,A=OS_.crane().maille(); R['crane']=(OS_.pose_crane(P),F,A,'head'); P,F,A=OS_.crane(peau=0.,machoire=0.).maille(); R['crane_nu']=(OS_.pose_crane(P),F,A,'head')
    for n,(P,F,A,o) in R.items(): D[n+'|P']=P.astype('f4'); D[n+'|F']=F.astype('i4'); D[n+'|os']=np.array(o or ''); D.update({f'{n}|{k}':v.astype('f4') for k,v in A.items()})
    os.makedirs(OS_.SORTIE,exist_ok=True); f=f'{OS_.SORTIE}/os-corps{"" if OS_.FIN==1. else "-jeu"}.npz'; np.savez_compressed(f+'.tmp.npz',**D); os.replace(f+'.tmp.npz',f); print('os',len(R),'pièces',sum(len(r[0]) for r in R.values()),'sommets',flush=True); return f
_LU={}
def lit_os():
    f=f'{OS_.SORTIE}/os-corps{"" if FIN else "-jeu"}.npz'
    if not os.path.exists(f): sculpte_os()
    if f not in _LU: d=np.load(f); _LU[f]={k:d[k] for k in d.files}
    return _LU[f]
ATTRS=('creux','creux2','dent','peau','fente')
def poids_dos(z,B):
    """le poids d'un point de la colonne, d'une articulation à l'autre"""
    N=('pelvis','spine_01','spine_02','spine_03','neck_01','head'); h=[-9.]+[float(B[n][0][2]) for n in N[1:]]+[9.]; W={}
    for i,n in enumerate(N): W[n]=np.clip((z-h[i])/.020+.5,0,1)*(1-np.clip((z-h[i+1])/.020+.5,0,1))
    s=sum(W.values()); return {n:w/np.maximum(s,1e-6) for n,w in W.items()}
def objet_os(A,X,noms,nom='os',mat=None):
    """réunit ces pièces d'os en un seul objet, chacune cousue à son articulation"""
    D=lit_os(); P=[];F=[];K={k:[] for k in ATTRS}; W={}; n0=0
    for n in noms:
        p=D[n+'|P']; P.append(p); F.append(D[n+'|F']+n0); [K[k].append(D[f'{n}|{k}'] if f'{n}|{k}' in D else np.zeros(len(p),'f4')) for k in ATTRS]; o=str(D[n+'|os'])
        for g,w in ({o:np.ones(len(p))} if o else poids_dos(p[:,2],A['B'])).items(): W.setdefault(g,[]).append((np.arange(n0,n0+len(p)),w))
        n0+=len(p)
    P=np.concatenate(P).astype('f4'); F=np.concatenate(F); me=bpy.data.meshes.new(nom); me.vertices.add(len(P)); me.vertices.foreach_set('co',P.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,3)); me.polygons.foreach_set('loop_total',np.full(len(F),3)); me.update(calc_edges=True)
    for k in ATTRS: me.attributes.new(k,'FLOAT','POINT').data.foreach_set('value',np.concatenate(K[k]).astype('f4'))
    o=bpy.data.objects.new(nom,me); bpy.context.scene.collection.objects.link(o)
    for g,L_ in W.items():
        vg=o.vertex_groups.new(name=g)
        for I,w in L_:
            if (w>.999).all(): vg.add(I.tolist(),1.,'REPLACE')
            else: [vg.add([int(i)],float(q),'REPLACE') for i,q in zip(I,w) if q>.004]
    return habille(o,A['arm'],mat or X.os,0,0)
MEMBRES=['humerus','avant_bras','main_','femur','jambe','pied','orteils','epaule']+[f'{d}{i}' for d in ('index','middle','ring','pinky','thumb') for i in(1,2,3)]
TRONC=['bassin','cage','colonne']
def yeux_os(A,X,c=(.0348,-.116,1.663),r=.0026,h=.0150,f=1.):
    """deux braises vertes au fond des orbites"""
    O=[]
    for s in(-1,1): O+=[lie(boule_('oeil',(s*c[0],c[1],c[2]),r,X.braise,(1,1,1),3),A['arm'],'head'),lie(boule_('halo',(s*c[0],c[1],c[2]),h*f,X.halo,(1,1,1),4),A['arm'],'head')]
    return O
def matieres_morts(X):
    matieres_boreens(X); X.os=os_('os'); X.braise=lueur_('braise',(.45,1.,.50),5. if FIN else 9.); X.halo=halo_('halo',f=.16 if FIN else .9,dur=3.4 if FIN else 2.)
def corps_os(X,tete='crane',membres=MEMBRES,tronc=TRONC,yeux=True):
    A=anatomie_os(); A['tete']=1.12; squelette(A); B=A['B']; A['mes']=dict(ep=B['upperarm_l'][0][2],zc=float(B['spine_01'][0][2])+.030,po=float(B['spine_03'][0][2])); A['dz']=float(B['upperarm_l'][0][2])-1.401; A['kx']=.55+.45*float(B['upperarm_l'][0][0])/.204; A['kz']=float(B['calf_l'][0][2])/JAMBE
    A['squel']=[objet_os(A,X,[n+d for n in membres for d in('','_d')]+list(tronc)+['tendons']+([tete] if tete else []))]+(yeux_os(A,X) if yeux else []); return A
# ---- les troupes
def squelette_nu(X):
    matieres_morts(X); A=corps_os(X); A['outils']={'epee':hache_n(X),'bouclier':bouclier_n(X)}; A['O']=A['squel']; return A
if __name__=='__main__': [sculpte_os(q=='portrait') for q in sys.argv[1:] or('jeu','portrait')]
