# troupe.py : une troupe du jeu, vue par la caméra des bâtiments (40°), sous la même lumière.
#   troupe.py <nom> essai <geste>[,<geste>] <sortie.png>      planche de contrôle d'un geste
#   troupe.py <nom> rendu <geste:direction>[;...]              les images définitives, dans sortie/troupes/<nom>
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
def cran(k): k=str(k); return int(k[0])+(.5 if k[-1]=='h' else 0)   # « 2h » : à mi-chemin entre les vues 2 et 3
from troupes_ligues import *; from orques2 import *; from mages2 import *; from montures_orques import pisteur,chevaucheur,cavalier_sanglier; from cavaliers_mages import messager,mage_monte,chevalier_etoiles; from soleil import *; from soleil2 import *; from fauves import mehariste,archer_blanc; from boreens import *; from boreens2 import *; from boreens_betes import cavalier_ours; from samourais import general; from samourais_betes import cavalier_s,archere_montee; from samourais3 import arquebusier,pavesier,pretresse_s,colosse,ninja; from samourais2 import samourai,lancier as lancier_sam,archere as archere_sam,paysanne; from jungle_gardien import gardien_j; from jungle_chasse import chasseresse_j; from jungle_lancier import lancier_j; from jungle_guerrier import guerrier_j; from jungle_pretresse import pretresse_j; from jungle_javelots import javelots_j; from jungle_pavois import pavois_j; from jungle_chaman import chaman_j; from jungle_montures import cavalier_j,tireuse_j; from jungle_ouvriers import cueilleuse_j; from jungle_colosse import colosse_j; from boreens3 import berserker_nor; from boreens4 import colon_nor,lance_haches,javelinier,mur_de_bois,brise_murs; from atlantes_mer import triton_a; from atlantide import villageois_a,milicien_a,archer_a,frondeur_a,arbaletrier_a,sapeur_a,champion_a,cavalier_a,eclaireur_a,archer_monte_a,lancier_a,pavoisier_a,pretresse_a; from boreens5 import archer_elan,eclaireuse_renne; from boreens6 import geant_givre; import gestes as G, mouvements5 as MV, peuples_gestes; from morts import squelette_nu; from morts2 import soldat_mort,lancier_mort,archer_mort; from morts3 import fossoyeur,arbaletrier_mort,porte_cercueil,revenant; from morts4 import necromancien,sorciere,spectre; from morts5 import cavalier_mort,archer_mort_monte,eclaireur_mort
ATLANTES=('villageois_a','milicien_a','archer_a','frondeur_a','arbaletrier_a','sapeur_a','lancier_a','pavoisier_a','pretresse_a','champion_a','cavalier_a','eclaireur_a','archer_monte_a','triton_a')      # les troupes du peuple de la mer cousues comme les autres (atlantide.py)
SUR=2; PX=PXM*2*SUR*float(os.environ.get('ZOOM','1'))          # deux pixels d'image par pixel monde, rendus deux fois plus fin
CADRE=(400,400,200,250)      # largeur, hauteur, et le pixel où tombe le point au sol entre les pieds
CADRES={'lancier':(600,440,300,270),'triton':(600,440,300,270),'pretresse':(600,440,300,270),'cavalier':(640,560,320,380),'archer-monte':(640,560,320,380),'eclaireur':(800,600,400,390)}   # une lance, un cheval : il faut de la place
def pose_au_sol(o):
    """une étoffe ne s'enfonce pas dans l'herbe : passé le sol, elle s'y étale"""
    t=bpy.data.node_groups.get('au sol')
    if not t:
        t=bpy.data.node_groups.new('au sol','GeometryNodeTree'); t.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry'); t.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry'); N=lambda k,**v:(lambda n:([setattr(n,a,b) for a,b in v.items()],n)[1])(t.nodes.new(k)); l=t.links.new
        e,s,p,x,c,m,k=N('NodeGroupInput'),N('NodeGroupOutput'),N('GeometryNodeInputPosition'),N('ShaderNodeSeparateXYZ'),N('ShaderNodeCombineXYZ'),N('ShaderNodeMapRange',clamp=False),N('ShaderNodeMath',operation='MAXIMUM'); q=N('GeometryNodeSetPosition')
        for n,v in(('From Min',-.4),('From Max',.022),('To Min',.002),('To Max',.022)): m.inputs[n].default_value=v
        l(p.outputs[0],x.inputs[0]); l(x.outputs[2],m.inputs['Value']); l(x.outputs[2],k.inputs[0]); l(m.outputs[0],k.inputs[1]); l(x.outputs[0],c.inputs[0]); l(x.outputs[1],c.inputs[1]); l(k.outputs[0],c.inputs[2]); l(e.outputs[0],q.inputs['Geometry']); l(c.outputs[0],q.inputs['Position']); l(q.outputs[0],s.inputs[0])
    o.modifiers.new('au sol','NODES').node_group=t
def manche_(o,z0=0.,defaut=.016):
    """l'épaisseur d'une poignée ou d'une hampe, mesurée là où la main se ferme (z0) : les doigts s'arrêtent dessus, sans y entrer"""
    if o is None or not getattr(o,'data',None) or not len(o.data.polygons): return defaut
    from mathutils.bvhtree import BVHTree; t=BVHTree.FromPolygons([v.co for v in o.data.vertices],[p.vertices for p in o.data.polygons]); r=[]
    for z in(-.035,-.018,0.,.018,.035):
        for q in range(12):
            a=math.pi*q/6; d=V((math.cos(a),math.sin(a),0)); h=t.ray_cast(d*.10+V((0,0,z0+z)),-d,.10)
            if h[0]: r.append(math.hypot(h[0].x,h[0].y))
    return float(np.clip(np.median(r),.013,.030)) if len(r)>20 else defaut
def monte(nom):
    if MV.TROUPES[nom].get('fauve'): import fauves; return fauves.monte(nom,MV.TROUPES[nom])
    if MV.TROUPES[nom].get('creature'): import creatures; return creatures.monte(nom,MV.TROUPES[nom])
    import tenues,couture,coiffes; vide(); tenues.DROIT=neuf=(nom[:4] in('orc-','mage','sol-','nor-','mor-','sam-','jun-') or MV.TROUPES[nom]['corps'] in ATLANTES) and nom not in('mage-golem','jun-gardien') and os.environ.get('COUTURE','1')!='0'; X=matieres_tenues(); T_=MV.TROUPES[nom]; nom0=nom; nom=T_.get('base',nom); A=globals()[T_['corps']](X)
    if neuf: couture.tout(A,X,nom0)
    coiffes.aplatit(A,A['O']); C=G.Corps(A); C.monture=A.get('monture'); C.cape_plus=A.get('cape_plus',0); C.epaulee=__import__('epaule').EPAULE.get(nom0); C.ecarts=__import__('bouclier').ECART.get(nom0,{}); O=outils(X) if T_.get('outils',1) else {}
    [bpy.data.objects.remove(O.pop(k)) for k in list(O) if k in A.get('outils',{}) and O[k] is not A['outils'][k]]      # un outil refait par la troupe remplace celui de base
    O.update(A.get('outils',{}))
    if nom!='villageois': [bpy.data.objects.remove(o) for k,o in list(O.items()) if k not in A.get('outils',{})]
    for o in (O if nom=='villageois' else A.get('outils',{})).values():   # les armes ont leur propre repère de matière (fil du bois, martelage)
        if 'repos' not in o.data.attributes: o.data.attributes.new('repos','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array([v.co for v in o.data.vertices],dtype='f4').ravel())
    if T_['corps'] in ATLANTES:
        vus=set(A['O'])|set(A.get('outils',{}).values()); perdus=[o for o in bpy.data.objects if o.type in('MESH','CURVES') and not o.hide_render and o not in vus and o.parent is None and not any(m.type=='ARMATURE' and m.object!=A['arm'] for m in o.modifiers)]
        if perdus: print('PIÈCES PERDUES',[o.name for o in perdus],flush=True)
    if nom in('triton','pretresse'): [pose_au_sol(o) for o in A['O'] if o.name.split('.')[0] in('pan','chale','robe','volant')]
    C.rayon=manche_(A.get('outils',{}).get('epee')); h_={}; C.hampe=lambda z:h_.setdefault(round(z,2),manche_(A.get('outils',{}).get('trident') or A.get('outils',{}).get('lance'),round(z,2),.0165))
    return X,A,C,O if nom=='villageois' else A.get('outils',{}),T_
def mat4(o,x,y,z): return M([[x[i],y[i],z[i],o[i]] for i in range(3)]+[[0,0,0,1]])
def tient(O,C,p,D,ph):
    """place les outils du geste, cache les autres ; dans le repère du porteur (matrix_basis) : ils grandissent avec lui"""
    if hasattr(C,'poils'): C.poils()      # une bête seule : son poil suit la peau
    P=C.place(D,ph); vus=p.get('montre',())
    if 'cheval' in p: H=C.monture; Dh,ph_=CH.pose_cheval(H,p['cheval']); H['renes'].tend(Dh,H['sq'].place(Dh,ph_),p['renes'])
    for n,o in O.items():
        o.hide_render=n not in vus
        if n not in vus: continue
        if n in('panier',):   # pend à la main gauche, droit
            m=C.main['l']; g=P['hand_l']+D['hand_l']@(m['f']*m['L']*.86+m['n']*.035); y=D['spine_03']@np.array([1.,0,0]); y[2]=0; y=G.nz(y); o.matrix_basis=mat4(g,y,G.nz(np.cross((0,0,1),y)),(0,0,1))
        elif n in p.get('pose_outils',{}):   # arc, corde, flèche : le geste donne tout le repère
            o.matrix_basis=mat4(*(np.array(q,float) for q in p['pose_outils'][n]))
            if o.data.shape_keys: o.data.shape_keys.key_blocks['bande'].value=p.get('bande',0)
        elif n in('bouclier','pavois'): c_,z,x=(np.array(q,float) for q in p['ecu']); z=G.nz(z); x=G.nz(x-z*(x@z)); o.matrix_basis=mat4(c_,x,np.cross(z,x),z)
        elif n=='fagot': u=G.nz(np.array(p['charge_a'],float)); x=G.nz(np.cross(u,(0,0,1))); o.matrix_basis=mat4(np.array(p['charge_p']),x,u,np.cross(x,u))
        elif 'outil' in p:
            g,h=p['outil']; h=G.nz(np.array(h,float)); t=np.array(p.get('tranchant',(0,-1,-.2)),float); x=G.nz(t-h*(t@h)); o.matrix_basis=mat4(g,x,np.cross(h,x),h)
def eclairage(ech):
    sc=eclaire(ech,int(os.environ.get('COEURS','1'))); appoint(); reflets(sc); sol_rebond(sc); sc.render.use_persistent_data=True; sc.render.film_transparent=True; sc.cycles.adaptive_threshold=.03; sc.cycles.max_bounces=3
    ga=bpy.data.objects.new('regie',None); sc.collection.objects.link(ga); return sc,ga
def camera_(sc,l,h,cx,cy,z=1.):   # cadre l x h pixels ; le point au sol (0,0,0) au pixel (cx, cy)
    return camera_jeu(sc,l,h,cx,cy,PX*z)
def geste(C,T_,nom):
    g=T_['gestes'][nom]; n=g['n']; b=g.get('boucle',True); t=[i/n if b else i/(n-1) for i in range(n)]; e=getattr(C,'ecarts',{}).get(nom); F=[(setattr(C,'ecart',(e,b) if e else None),setattr(C,'instant',x),g['f'](C,x))[2] for x in t]; C.ecart=None; return g,F
if __name__=='__main__':
    nom,mode=sys.argv[1:3]; X,A,C,O,T_=monte(nom); arm=A['arm']
    piv=bpy.data.objects.new('pivot',None); piv.scale=(T_.get('echelle',1),)*3; bpy.context.scene.collection.objects.link(piv); arm.parent=piv
    for o in A['O']+list(O.values()):
        if o.parent_type!='BONE': o.parent=piv   # les cheveux restent accrochés à la tête (elle suit le pivot avec le squelette)
    def met(p,D,ph,k):
        piv.rotation_euler=(0,0,0); bpy.context.view_layer.update(); G.applique(arm,C,D,ph); tient(O,C,p,D,ph); piv.rotation_euler=(0,0,cran(k)*pi/4); bpy.context.view_layer.update()
    if mode=='essai':
        from PIL import Image,ImageDraw; sc,_=eclairage(int(os.environ.get('ECH','10'))); sc.cycles.use_denoising=bool(int(os.environ.get('NET','1'))); out=sys.argv[4]; W,H=int(os.environ.get('L','230')),int(os.environ.get('HT','260')); global_px=PX; cam=camera_(sc,W,H,W//2,int(H*float(os.environ.get('BAS','.82'))),float(os.environ.get('ZOOM','1'))); L_=[]
        for g_ in sys.argv[3].split(','):
            g_,*dd=g_.split(':'); g,F=geste(C,T_,g_); print(g_,'écart pieds/mains (mm)',[round(G.verifie(C,p,D,ph)) for p,D,ph in F] if 'pied_l' in F[0][0] else '-',flush=True); pas=int(os.environ.get('PAS','1'))
            for k in (dd[0] if dd else '1').split('.'):
                r=[]
                for i,(p,D,ph) in list(enumerate(F))[::pas]: met(p,D,ph,k); sc.render.filepath=f'{out}_t.png'; bpy.ops.render.render(write_still=True); q=Image.open(f'{out}_t.png').convert('RGBA'); f=Image.new('RGBA',q.size,(100,128,58,255)); f.alpha_composite(q); r.append(f.convert('RGB').copy())
                L_.append((f'{g_} {k}',r))
        S_=Image.new('RGB',(W*max(len(r) for _,r in L_),H*len(L_)),(60,60,60)); d=ImageDraw.Draw(S_)
        for j,(t,r) in enumerate(L_): [S_.paste(q,(i*W,j*H)) for i,q in enumerate(r)]; d.text((6,j*H+4),t,fill='white')
        S_.save(out); os.remove(f'{out}_t.png'); print('FINI',S_.size)
    if mode=='rendu':
        # une image à la fois, cadrée large ; planches_troupes.py les assemble. Reprise : une image déjà faite n'est pas refaite.
        import time; sc,_=eclairage(int(os.environ.get('ECH','14'))); D_=f"{os.path.dirname(os.path.dirname(os.path.abspath(__file__)))}/sortie/troupes/{nom}"; os.makedirs(D_,exist_ok=True); camera_(sc,*T_.get('cadre',CADRES.get(T_.get('base',nom),CADRE))); t0=time.time(); lim=float(os.environ.get('LIMITE','1e9')); n=0; sc.cycles.use_denoising=bool(int(os.environ.get('NET','1')))
        # la pose ne se calcule qu'une fois : pour les autres vues, la caméra et les lumières tournent autour (le modèle reste en mémoire, trois fois moins de travail)
        for o in [o for o in sc.objects if o.type in('LIGHT','CAMERA')]: o.parent=_
        for b in sys.argv[3].split(';'):
            g_,ks=b.split(':'); g,F=geste(C,T_,g_)
            for i,(p,D,ph) in enumerate(F):
                R=[(k,f'{D_}/{g_}_{k}_{i:02d}.png') for k in ks.split('.')]; R=[(k,f) for k,f in R if not os.path.exists(f)]
                if not R: continue
                if time.time()-t0>lim: print('SUITE',n); sys.exit()
                met(p,D,ph,'0')
                for k,f in R: _.rotation_euler=(0,0,-cran(k)*pi/4); bpy.context.view_layer.update(); serre(sc); sc.render.filepath=f[:-4]+'.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(f[:-4]+'.tmp.png',f); n+=1
        print('FINI',n)
