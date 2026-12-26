import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from forge import *
an,n=sys.argv[1],int(sys.argv[2]); arm,co=construire(True,an,0,poils=9000); act=arm.animation_data.action; a,b=act.frame_range; print('IMAGES',an,a,b,bpy.context.scene.render.fps)
c=V((0,-.15,.85)); studio(c,1.76); reglages(540,600,14); sc=bpy.context.scene; sc.render.use_persistent_data=True; camera(c+V((-.75,-2.3,.18))*1.76,c+V((-.03,-.1,-.02)),lens=56)
for i in range(n):
    f=a+(b-a)*i/(n-1); sc.frame_set(int(f),subframe=f-int(f)); sc.render.filepath=f'{S}/film/{an}_{i:03d}.png'; bpy.ops.render.render(write_still=True)
