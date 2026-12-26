# champion.py : le Champion (perso2.py) sous la caméra et la lumière des bâtiments. Mêmes images que troupe.py.
#   champion.py essai "<geste:0.1;...>" <sortie.png>   |   champion.py rendu "<geste:0.1.2.3.4;...>"
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
def cran(k): k=str(k); return int(k[0])+(.5 if k[-1]=='h' else 0)   # « 2h » : à mi-chemin entre les vues 2 et 3
from perso2 import *; import studio as ST
TAILLE=1.13; SUR=2; PX=ST.PXM*2*SUR; CADRE=(400,400,200,250)
IM={'marche':(16,1),'repos':(12,1),'attaque':(16,0),'touche':(5,0),'mort':(13,0)}
def eclaircit():
    """à quarante pixels, le bleu nuit du panache et des tabliers passait pour du noir : on l'éclaire"""
    r=bpy.data.materials['poil'].node_tree; r=[n for n in r.nodes if n.type=='VALTORGB'][0].color_ramp; r.elements[0].color=(.005,.030,.20,1); r.elements[1].color=(.020,.125,.66,1)
    t=bpy.data.materials['email'].node_tree; m=[n for n in t.nodes if n.type=='MIX'][0]; m.inputs[6].default_value=(.009,.055,.36,1); m.inputs[7].default_value=(.018,.115,.60,1)
    m,=[x for x in bpy.data.materials if x.name=='champion_pbr']; t=m.node_tree; p=t.nodes['Principled BSDF']; so=p.inputs['Base Color'].links[0].from_socket; k=[n for n in t.nodes if n.type=='TEX_IMAGE' and 'masques' in n.image.name][0]; sk=[l.to_node for l in k.outputs[0].links if l.to_node.type=='SEPARATE_COLOR'][0]; x=t.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; L(t,sk.outputs[2],x.inputs[0]); L(t,so,x.inputs[6]); x.inputs[7].default_value=(1.9,1.9,1.7,1); c=x.outputs[2]
    # et l'acier est vieilli : voile sombre par plaques, rayures, ombre large sous les plaques d'armure
    from pieces import mixc; q=p.inputs['Metallic'].links[0].from_socket
    def fois(a,b): m_=t.nodes.new('ShaderNodeMath'); m_.operation='MULTIPLY'; L(t,a,m_.inputs[0]); L(t,b,m_.inputs[1]); return m_.outputs[0]
    c=mixc(t,fois(q,plage(t,bruit(t,13,6,'Generated').outputs[0],.47,.68,0,.62)),c,(.085,.083,.085)); r=bruit(t,34,3,'Generated'); v=t.nodes.new('ShaderNodeVectorMath'); v.operation='MULTIPLY'; g=t.nodes.new('ShaderNodeTexCoord'); L(t,g.outputs['Generated'],v.inputs[0]); v.inputs[1].default_value=(1,1,.10); L(t,v.outputs[0],r.inputs['Vector']); c=mixc(t,fois(q,plage(t,r.outputs[0],.58,.66,0,.45)),c,(.05,.05,.055))
    a=t.nodes.new('ShaderNodeAmbientOcclusion'); a.samples=6; a.inputs['Distance'].default_value=.17; c=mixc(t,plage(t,a.outputs['AO'],.30,.85,.62,0),c,(.022,.020,.024)); L(t,c,p.inputs['Base Color'])
def images(g):
    Z=np.load(f"{S}/mouvements/mouv_{'garde' if g=='repos' else g}.npz"); ph=Z['ph']; D={k[2:]:Z[k] for k in Z.files if k.startswith('D_')}; n,b=IM[g]; T=len(ph); idx=[round(i*T/n) for i in range(n)] if b else [round(i*(T-1)/(n-1)) for i in range(n)]
    c=np.array([0,-.075,0]) if g!='marche' else np.array([0,ph[:,1].mean()+.0,0]); return [({k:v[j] for k,v in D.items()},ph[j]-[0,c[1]+.075,0]) for j in idx]
if __name__=='__main__':
    mode=sys.argv[1]; arm,co=construire2(int(os.environ.get('POILS','4000')))
    for m in co.modifiers:
        if m.type=='SUBSURF': m.levels=m.render_levels=1
    eclaircit()
    sc=ST.eclaire(int(os.environ.get('ECH','10' if mode=='essai' else '16')),1); ST.appoint(); ST.reflets(sc,(.030,.031,.032),1.45); ST.sol_rebond(sc); sc.render.use_persistent_data=True; sc.cycles.adaptive_threshold=.03; sc.cycles.max_bounces=3; sc.cycles.use_denoising=True; arm.scale=(TAILLE,)*3
    def met(D,ph,k): arm.rotation_euler=(0,0,cran(k)*pi/4); poser(arm,D,ph); bpy.context.view_layer.update()
    if mode=='portrait':   # champion.py portrait <sortie.png>
        D,ph=images('repos')[0]; met(D,ph,0); bpy.data.objects.remove(sc.camera) if sc.camera else None; larg,an,el=.80,20*pi/180,8*pi/180; te=arm.matrix_world@arm.pose.bones['Head'].head; cd=bpy.data.cameras.new('p'); cd.type='ORTHO'; cd.ortho_scale=larg*1.2; c=bpy.data.objects.new('p',cd); sc.collection.objects.link(c); sc.camera=c; d=V((-math.sin(an)*cos(el),-cos(an)*cos(el),math.sin(el))); c.location=V((te.x,te.y,te.z+float(os.environ.get('HAUT','.10'))))+d*10; c.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
        l=bpy.data.lights.new('face','SUN'); l.energy=1.6; l.angle=.6; o=bpy.data.objects.new('face',l); sc.collection.objects.link(o); o.rotation_euler=V((.35,1,-.25)).to_track_quat('-Z','Y').to_euler(); sc.render.resolution_x,sc.render.resolution_y=720,864; sc.render.filepath=sys.argv[2]; bpy.ops.render.render(write_still=True); print('FINI portrait'); sys.exit()
    if mode=='essai':
        from PIL import Image,ImageDraw; out=sys.argv[3]; W,H=int(os.environ.get('L','230')),270; ST.camera_jeu(sc,W,H,W//2,int(H*.82),PX); L_=[]; pas=int(os.environ.get('PAS','1'))
        for b in sys.argv[2].split(';'):
            g,ks=b.split(':'); F=images(g)
            for k in ks.split('.'):
                r=[]
                for D,ph in F[::pas]: met(D,ph,k); sc.render.filepath=out+'_t.png'; bpy.ops.render.render(write_still=True); q=Image.open(out+'_t.png').convert('RGBA'); f=Image.new('RGBA',q.size,(100,128,58,255)); f.alpha_composite(q); r.append(f.convert('RGB').copy())
                L_.append((f'{g} {k}',r))
        S_=Image.new('RGB',(W*max(len(r) for _,r in L_),H*len(L_)),(60,60,60)); d=ImageDraw.Draw(S_)
        for j,(t,r) in enumerate(L_): [S_.paste(q,(i*W,j*H)) for i,q in enumerate(r)]; d.text((6,j*H+4),t,fill='white')
        S_.save(out); os.remove(out+'_t.png'); print('FINI',S_.size)
    else:
        import time; D_=f'{S}/sortie/troupes/champion'; os.makedirs(D_,exist_ok=True); ST.camera_jeu(sc,*CADRE,PX); t0=time.time(); lim=float(os.environ.get('LIMITE','1e9')); n=0
        for b in sys.argv[2].split(';'):
            g,ks=b.split(':'); F=images(g)
            for k in ks.split('.'):
                for i,(D,ph) in enumerate(F):
                    f=f'{D_}/{g}_{k}_{i:02d}.png'
                    if os.path.exists(f): continue
                    if time.time()-t0>lim: print('SUITE',n); sys.exit()
                    met(D,ph,k); sc.render.filepath=f[:-4]+'.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(f[:-4]+'.tmp.png',f); n+=1
        print('FINI',n)
