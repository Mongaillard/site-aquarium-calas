# filme.py nom vue largeur hauteur ech pas prefixe [poils] [threads]
import sys,os; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from perso2 import *
nom,vue,x,y,n,pas,pre=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:7]),sys.argv[7]; poils=int(sys.argv[8]) if len(sys.argv)>8 else 2000; th=int(sys.argv[9]) if len(sys.argv)>9 else 2
Z=np.load(f'{S}/mouvements/mouv_{nom}.npz'); ph=Z['ph']; D={k[2:]:Z[k] for k in Z.files if k.startswith('D_')}; T=len(ph)
arm,co=construire2(poils); c=V((0,-.05,.80)); so=studio(c,1.76); so.location.z=-.004; reglages(x,y,n); sc=bpy.context.scene; sc.render.use_persistent_data=True; sc.cycles.max_bounces=4; sc.render.threads_mode='FIXED'; sc.render.threads=th
VU={'face':((0,-2.5,.12),58),'trois':((-1.35,-2.1,.22),58),'profil':((-2.5,-.15,.10),58),'trois_g':((1.35,-2.1,.22),58),'dos':((1.2,2.2,.3),58),'large':((-1.35,-2.1,.25),46),'large_p':((-2.5,-.4,.12),46)}
VU['z']=((-2.5,-.25,.06),84); VU['z3']=((-1.5,-2.0,.16),84)
VU['buste']=((-.75,-1.35,.42),105)
p,l=VU[vue]; camera(c+V(p)*1.76,c+V((0,0,.02)),lens=l); os.makedirs(f'{S}/film',exist_ok=True)
if vue in('profil','large_p'): bpy.data.objects['_sol'].rotation_euler=(0,0,math.radians(-80)); bpy.data.objects['_sol'].location=(c.x,c.y,-.004)
DEB=int(sys.argv[10]) if len(sys.argv)>10 else 0
for i in range(DEB,T,pas):
    poser(arm,{k:v[i] for k,v in D.items()},ph[i]); bpy.context.view_layer.update(); sc.render.filepath=f'{S}/film/{pre}_{i:03d}.png'; bpy.ops.render.render(write_still=True)
