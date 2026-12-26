# atlas.py dossier "clip:k,k;clip:k" [test] : images au cadrage exact de la cuisson du jeu (CADRE 4.2 x 4.2 m, 22 degrés)
import sys,os; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from perso2 import *
dos=f'{S}/{sys.argv[1]}'; os.makedirs(dos,exist_ok=True); taches=[t.split(':') for t in sys.argv[2].split(';')]; test=len(sys.argv)>3
IM={'marche':(16,1),'garde':(12,1),'attaque':(16,0),'touche':(5,0)}
e=math.radians(22); X0=np.load(f'{S}/tex/X.npy'); h=X0[:,2]*cos(e)+X0[:,1]*sin(e); PPM=46*2/(h.max()-h.min()); SUR=2
arm,co=construire2(4000)
for m in co.modifiers:
    if m.type=='SUBSURF': m.levels=m.render_levels=1
sc=bpy.context.scene; ECH=int(os.environ.get('ECH','40')); w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; t=w.node_tree; bg=t.nodes['Background']; tc=t.nodes.new('ShaderNodeTexCoord'); se=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,tc.outputs['Generated'],se.inputs[0]); r=t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.36; r.color_ramp.elements[0].color=(.045,.045,.05,1); r.color_ramp.elements[1].position=.72; r.color_ramp.elements[1].color=(.80,.84,.92,1); mr=t.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=-1; L(t,se.outputs[2],mr.inputs[0]); L(t,mr.outputs[0],r.inputs[0]); L(t,r.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=1.0
vc=V((0,-cos(e),sin(e))); hc=V((0,sin(e),cos(e))); dl=V((1,0,0))*-.55+hc*.75+vc*.45
l=bpy.data.lights.new('s','SUN'); l.energy=5.0; l.angle=.05; lo=bpy.data.objects.new('s',l); bpy.context.collection.objects.link(lo); lo.rotation_mode='QUATERNION'; lo.rotation_quaternion=dl.to_track_quat('Z','Y')
LX,HY,BY=1.5,2.45,-.75; W_=round(2*LX*PPM); H_=round((HY-BY)*PPM); reglages(W_*SUR,H_*SUR,ECH); sc.cycles.use_denoising=False; sc.cycles.adaptive_threshold=.02; sc.cycles.sample_clamp_indirect=3; sc.render.film_transparent=True; sc.render.resolution_percentage=100; sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'; sc.view_settings.exposure=0; sc.render.use_persistent_data=True; sc.cycles.max_bounces=3; sc.render.threads_mode='FIXED'; sc.render.threads=1; sc.render.image_settings.color_mode='RGBA'
c=hc*((HY+BY)/2); cam=camera(c+vc*8,c); cam.data.type='ORTHO'; cam.data.sensor_fit='VERTICAL'; cam.data.ortho_scale=H_/PPM
open(f'{dos}/infos.txt','w').write(f'{PPM} {W_} {H_} {LX} {HY}\n')
for clip,ks in taches:
    Z=np.load(f'{S}/mouvements/mouv_{clip}.npz'); ph=Z['ph']; D={k[2:]:Z[k] for k in Z.files if k.startswith('D_')}; n,b=IM[clip]; T=len(ph); idx=[round(i*T/n) for i in range(n)] if b else [round(i*(T-1)/(n-1)) for i in range(n)]
    if test: idx=idx[::4][:3]
    for k in map(int,ks.split(',')):
        arm.rotation_euler=(0,0,k*pi/4)
        for i,j in enumerate(idx):
            p=f'{dos}/{clip}_{k}_{i:02d}.png'
            if os.path.exists(p): continue
            poser(arm,{q:v[j] for q,v in D.items()},ph[j]); bpy.context.view_layer.update(); sc.render.filepath=p; bpy.ops.render.render(write_still=True)
