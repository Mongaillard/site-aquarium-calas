# modeles.py [noms] : les modèles 3D du jeu (jeu/assets/modeles) figés dans une pose, sans leur cavalier s'il le faut,
# pour peupler les bâtiments de bêtes et de statues ; rangés dans perso/m-<nom>.blend
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from commun import *
import numpy as np
from mathutils import Matrix, Vector as V
CAVALIER=('torse_cavalier','tete_cavalier','Right','Left')
# nom : modèle, animation, instant, réglages (os tournés en degrés autour de l'axe de tangage, 'nu' : sans cavalier)
FIGES={'cheval-bai':('eclaireur','repos',.2,dict(nu=1,os={'Head':-6})),'cheval-blanc':('archer-monte','repos',.6,dict(nu=1)),
 'cheval-boit':('archer-monte','repos',.4,dict(nu=1,os={'Neck':78,'Head':10})),'cheval-broute':('eclaireur','repos',.5,dict(nu=1,os={'Neck':92,'Head':6})),
 'cabre':('archer-monte','repos',.6,dict(nu=1,selle=0,os={'Hips':-46,'cuisse_ar_g':30,'cuisse_ar_d':40,'bras_av_g':-34,'avant_bras_av_g':78,'bras_av_d':-8,'avant_bras_av_d':70,'Neck':10,'Head':22})),
 'dromadaire':('sol-mehariste','repos',.3,dict(nu=1)),'dromadaire-boit':('sol-mehariste','repos',.6,dict(nu=1,os={'Neck':42,'Head':6})),
 'equestre':('cavalier','attaque_cavalier',.30,{}),'eclaireur':('eclaireur','course',.35,{}),'hydre':('hydre','repos',.35,{}),
 'triton':('atlante','garde_trident',.3,{}),'hoplite':('lancier','garde_lance',.3,{}),'champion':('champion','garde',.3,{}),'armure':('champion','garde',.3,dict(garde=('Hips','Spine','Chest','UpperChest','Neck','Head','LeftShoulder','RightShoulder','LeftUpperArm','RightUpperArm'))),
 'anubis':('sol-elite','garde',.3,{}),'gardien':('sol-garde','garde',.3,{}),'archer-sol':('sol-archer','tir_arc',.55,{}),'archer':('archer','tir_arc',.55,{}),'lancier-sol':('sol-lancier','garde_lance',.3,{}),
 'colosse':('sol-garde','garde',.3,dict(garde=('',),vise=[(a+b,a+c,d) for a,k in(('Left',1),('Right',-1)) for b,c,d in(('UpperLeg','LowerLeg',(k*.10,-1,.02)),('LowerLeg','Foot',(0,.02,-1)),('Foot','Toes',(0,-1,-.25)),('UpperArm','LowerArm',(k*.12,-.10,-1)),('LowerArm','Hand',(-k*.10,-1,-.12)))])),
 **{n:(m,'repos',.2,dict(vise=[(a+q,b+q,d) for q in('_g','_d') for a,b,d in(('bras_av','avant_bras_av',(0,.25,-1)),('avant_bras_av','canon_av',(0,-1,-.06)),('canon_av','pied_av',(0,-1,-.03)),('cuisse_ar','jambe_ar',(0,-1,-.35)),('jambe_ar','canon_ar',(0,1,-.42)),('canon_ar','pied_ar',(0,-1,-.03)))],os={p+q:88 for p in('pied_av','pied_ar') for q in('_g','_d')})) for n,m in(('sphinx-couche','sol-sphinx'),('chacal-couche','sol-chacal'))},
 'sphinx':('sol-sphinx','repos',.2,{}),'chacal':('sol-chacal','repos',.2,{}),'onagre-sol':('sol-catapulte','repos',0,{}),'belier-sol':('sol-belier','repos',0,{})}
def pelage(o,groupes):
    """la couleur du poil : la médiane de la texture sur les cuisses et les épaules"""
    im=[i for i in bpy.data.images if i.size[0]>8][0]; w,h=im.size; px=np.array(im.pixels[:]).reshape(h,w,4); G=[g.name for g in o.vertex_groups]; ok={v.index for v in o.data.vertices if v.groups and G[max(v.groups,key=lambda q:q.weight).group] in groupes}
    uv=o.data.uv_layers.active.data; q=np.array([px[int(uv[l.index].uv[1]*(h-1))%h,int(uv[l.index].uv[0]*(w-1))%w,:3] for l in o.data.loops if l.vertex_index in ok]); c=np.median(q[q.sum(1)>=np.percentile(q.sum(1),45)],0); return tuple(float(((x+.055)/1.055)**2.4 if x>.04 else x/12.92) for x in c)
def refait_dos(nom,o,C,suit=Matrix(),selle=1):
    """le corps refermé là où était le cavalier : tonneau de la bête, tapis de selle bordé, selle ou bât"""
    cham=nom.startswith('drom'); c=pelage(o,('bras_av_g','bras_av_d','cuisse_ar_g','cuisse_ar_d')); print('poil',nom,[round(x,3) for x in c])
    cz=lambda y:(.86 if cham else .855)+.03*(y+.05); fin=lambda y:1-.16*min(1,max(0,(abs(y-.03)-.16)/.17))**1.5; rx=lambda y:((.205 if cham else .200)+.012*math.cos((y-.05)*5))*fin(y); rz=lambda y:(.25 if cham else .205)*fin(y); bosse=lambda y,a:(.26*math.exp(-((y-.02)/.17)**2)*max(0,math.sin(a))**2.2 if cham else 0)
    def nappe(n_,y0,y1,a0,a1,gr,mat,ny=16,na=28,pli=0):
        vs=[];fs=[]
        for j in range(ny+1):
            y=y0+(y1-y0)*j/ny
            for i in range(na+1):
                a=a0+(a1-a0)*i/na; ca,sa=math.cos(a),math.sin(a); g=gr+pli*math.sin(j*1.9+i*.8)*(abs(ca)**2); X_=(rx(y)+g)*ca; Z=cz(y)+(rz(y)+g)*sa+bosse(y,a)
                if pli and sa<.15: Z=cz(y)+(rz(y)+g)*.15+(sa-.15)*.36; X_=(rx(y)+g+.006*math.sin(j*1.7))*math.copysign(1,ca)*.985   # la toile pend droit
                vs.append((X_,y,Z))
        w=na+1; fs=[(j*w+i,j*w+i+1,(j+1)*w+i+1,(j+1)*w+i) for j in range(ny) for i in range(na)]; me=bpy.data.meshes.new(n_); me.from_pydata([tuple(suit@V(v)) for v in vs],[],fs); [setattr(f,'use_smooth',True) for f in me.polygons]; q=bpy.data.objects.new(n_,me); m=bpy.data.materials.new(mat) if mat not in bpy.data.materials else bpy.data.materials[mat]; me.materials.append(m); m.diffuse_color=(*c,1); C.objects.link(q); return q
    pi=math.pi; nappe('m-corps',-.30,.34,0,2*pi,0,'poil-'+nom)
    if not selle: return
    y0,y1=(-.19,.25) if not cham else (-.22,.29); b=.022; nappe('m-tapis',y0,y1,-.42,pi+.42,.014,'tapis',pli=.004)
    for u,v in((y0-.004,y0+b),(y1-b,y1+.004)): nappe('m-galon',u,v,-.44,pi+.44,.020,'galon',2,28,.004)
    for u,v in((-.46,-.36),(pi+.36,pi+.46)): nappe('m-galon',y0,y1,u,v,.020,'galon',16,2,.004)
    if not cham:   # la selle : siège creusé, pommeau et troussequin, sangle
        q=nappe('m-selle',-.09,.15,.62,pi-.62,.045,'cuir',12,16)
        inv=suit.inverted()
        for v in q.data.vertices: w=inv@v.co; t=(w.y-.03)/.12; w.z+=.045*abs(t)**2.6-.012; v.co=suit@w
        nappe('m-sangle',-.06,-.02,-.5*pi,1.5*pi,.024,'cuir',2,40)
    else:   # le bât : arçon de bois et ballots
        nappe('m-selle',-.11,.13,.35,pi-.35,.035,'cuir',10,16); nappe('m-sangle',-.05,-.01,-.5*pi,1.5*pi,.026,'cuir',2,40)
def fige(nom):
    m,act,t,r=FIGES[nom]; vide(); arm,_=charge(m,act,t)
    for o in list(bpy.data.objects):
        if 'cosphere' in o.name.lower(): bpy.data.objects.remove(o)
    if r.get('vise'):   # on oriente un os vers son suivant : asseoir, coucher
        B={b.name:b.matrix_basis.copy() for b in arm.pose.bones}; arm.animation_data_clear()
        for b in arm.pose.bones: b.matrix_basis=B[b.name]
        bpy.context.view_layer.update(); w=arm.matrix_world
        for n,n2,d in r['vise']:
            b=arm.pose.bones[n]; p=w@b.head; q=(w@arm.pose.bones[n2].head-p).rotation_difference(V(d)); b.matrix=w.inverted()@Matrix.Translation(p)@q.to_matrix().to_4x4()@Matrix.Translation(-p)@w@b.matrix; bpy.context.view_layer.update()
    m0=arm.matrix_world@arm.pose.bones['Spine'].matrix if 'Spine' in arm.pose.bones else Matrix(); m1=m0.copy()
    if r.get('os'):   # on garde la pose, sans l'animation, puis on tourne quelques os
        B={b.name:b.matrix_basis.copy() for b in arm.pose.bones}; arm.animation_data_clear()
        for b in arm.pose.bones: b.matrix_basis=B[b.name]
        bpy.context.view_layer.update()
        for n,a in r['os'].items():
            b=arm.pose.bones[n]; w=arm.matrix_world; p=w@b.head; b.matrix=w.inverted()@Matrix.Translation(p)@Matrix.Rotation(math.radians(a),4,'X')@Matrix.Translation(-p)@w@b.matrix; bpy.context.view_layer.update()
        m1=arm.matrix_world@arm.pose.bones['Spine'].matrix
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); C=bpy.data.collections.new('m-'+nom); P=[]
    for o in list(bpy.data.objects):
        if o.type!='MESH': continue
        if (r.get('nu') or r.get('garde')) and 'accessoire' in o.name: continue
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); me.transform(o.matrix_world)
        if r.get('nu'):
            import bmesh; G=[g.name for g in o.vertex_groups]; k=[i for i,g in enumerate(G) if g.startswith(CAVALIER)]; dos=[i for i,g in enumerate(G) if g in('Spine','Chest','epaule_av_g','epaule_av_d','cuisse_ar_g','cuisse_ar_d','bras_av_g','bras_av_d')]
            bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); X_=[]
            for v,w in zip(bm.verts,o.data.vertices):
                g=sorted(w.groups,key=lambda q:-q.weight); p=w.co   # dans la pose de repos du modèle
                if not g: continue
                if g[0].group in k or (g[0].group in dos and abs(p.x)>r.get('large',.175) and -.24<p.y<.24 and p.z>.60): X_.append(v)
            bmesh.ops.delete(bm,geom=X_,context='VERTS'); pere={}   # les lambeaux isolés partent aussi (sommets confondus = même morceau : la texture dédouble les coutures)
            def tete(q):
                while pere[q]!=q: pere[q]=pere[pere[q]]; q=pere[q]
                return q
            cle={v:tuple(round(c*2000) for c in v.co) for v in bm.verts}
            for q in cle.values(): pere.setdefault(q,q)
            for e in bm.edges: a,b=tete(cle[e.verts[0]]),tete(cle[e.verts[1]]); pere[a]=b
            n_={}
            for v in bm.verts: h=tete(cle[v]); n_[h]=n_.get(h,0)+1
            petits=[v for v in bm.verts if n_[tete(cle[v])]<160]
            print('lambeaux',len(petits)); bmesh.ops.delete(bm,geom=petits,context='VERTS'); bm.to_mesh(me); bm.free()
        n=bpy.data.objects.new('m-'+nom,me); C.objects.link(n); P.append(np.array([v.co for v in me.vertices]))
        if r.get('nu'): refait_dos(nom,o,C,m1@m0.inverted(),r.get('selle',1))
        if r.get('garde'):
            import bmesh; G=[g.name for g in o.vertex_groups]; bm=bmesh.new(); bm.from_mesh(me); X_=[v for v,w in zip(list(bm.verts),o.data.vertices) if w.groups and not G[max(w.groups,key=lambda q:q.weight).group].startswith(tuple(r['garde']))]
            bmesh.ops.delete(bm,geom=X_,context='VERTS'); bm.to_mesh(me); bm.free()
    if r.get('vise'):   # reposé au sol
        z=min(v.co.z for q in C.objects for v in q.data.vertices)
        for q in C.objects: q.data.transform(Matrix.Translation((0,0,-z)))
    A=np.concatenate(P); print('FIGE',nom,'sommets',len(A),'min',A.min(0).round(2),'max',A.max(0).round(2),flush=True)
    for i in bpy.data.images: 
        if not i.packed_file: i.pack()
    bpy.data.libraries.write(f'{S}/perso/m-{nom}.blend',{C},path_remap='ABSOLUTE')
if __name__=='__main__':
    for n in sys.argv[1:] or FIGES: fige(n)
