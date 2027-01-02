# icone.py <sortie.png> [côté] [échantillons] : le champion pour l'icône de l'application — casque et panache, pris d'un peu plus bas, un soleil couchant dans le dos. Fond transparent ; le ciel se pose après (icone_fond.py).
from champion import *
if __name__=='__main__':
    arm,co=construire2(int(os.environ.get('POILS','9000')))
    for m in co.modifiers:
        if m.type=='SUBSURF': m.levels=m.render_levels=2
    eclaircit(); sc=ST.eclaire(int(sys.argv[3]) if len(sys.argv)>3 else 64,int(os.environ.get('COEURS','2'))); ST.appoint(); ST.reflets(sc,(.030,.027,.026),float(os.environ.get('REFLETS','.75'))); ST.sol_rebond(sc); sc.cycles.max_bounces=5; sc.cycles.use_denoising=True; arm.scale=(TAILLE,)*3
    D,ph=images('repos')[0]; arm.rotation_euler=(0,0,0); poser(arm,D,ph); bpy.context.view_layer.update()
    if sc.camera: bpy.data.objects.remove(sc.camera)
    AN,EL,LARG,HAUT,COTE=[float(x) for x in os.environ.get('CADRE','30,-3,.62,.155,.0').split(',')]; an,el=AN*pi/180,EL*pi/180; te=arm.matrix_world@arm.pose.bones['Head'].head
    d=V((-math.sin(an)*cos(el),-cos(an)*cos(el),math.sin(el))); droite=V((cos(an),-math.sin(an),0)); cd=bpy.data.cameras.new('p'); cd.lens=85; cd.sensor_width=36; dist=LARG*85/36; c=bpy.data.objects.new('p',cd); sc.collection.objects.link(c); sc.camera=c; c.location=V((te.x,te.y,te.z+HAUT))+droite*COTE+d*dist; c.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    def lampe(nom,vers,force,teinte,angle): l=bpy.data.lights.new(nom,'SUN'); l.energy=force; l.angle=angle; l.color=teinte; o=bpy.data.objects.new(nom,l); sc.collection.objects.link(o); o.rotation_euler=V(vers).to_track_quat('-Z','Y').to_euler()
    lampe('face',(.35,1,-.30),float(os.environ.get('FACE','.9')),(1,.95,.88),.6); lampe('dos',d*1.+droite*-.9+V((0,0,-.35)),4.2,(1,.66,.30),.12); lampe('dos2',d*1.+droite*1.1+V((0,0,-.2)),2.,(1,.76,.48),.2)
    for o in bpy.data.objects:   # SANS=<début de nom>,… : ces pièces ne se montrent pas (de près, l'épée, « e_ », passe devant le casque)
        if any(m and o.name.startswith(m) for m in os.environ.get('SANS','').split(',')): o.hide_render=True; print('sans',o.name)
    k=int(sys.argv[2]) if len(sys.argv)>2 else 1024; sc.render.resolution_x=sc.render.resolution_y=k; sc.render.film_transparent=True; sc.render.image_settings.color_mode='RGBA'; sc.render.filepath=os.path.abspath(sys.argv[1]); bpy.ops.render.render(write_still=True); print('FINI',sys.argv[1])
