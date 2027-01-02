import sys,time; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from forge import *
apres=sys.argv[1]=='apres'; vue=sys.argv[2]; x,y,n=map(int,sys.argv[3:6]); t0=time.time()
arm,co=construire(apres); print('construit',round(time.time()-t0,1))
c=V((-.05,-.18,.87)); h=1.76; studio(c,h); reglages(x,y,n)
VUES={'main':((-.20,-.86,.10),(-.283,-.075,-.005),100),'hero':((.62,-2.35,.10),(.0,0,.0),68),'buste':((.55,-1.55,.42),(.02,.05,.305),105),'dos':((-1.05,2.1,.28),(0,.03,.02),66),'profil':((2.3,-.3,.15),(0,.0,.0),64)}
p,t,l=VUES[vue]; cam=camera(c+V(p)*h,c+V(t)*h,lens=l)
bpy.context.scene.render.filepath=f'{S}/rendus/{sys.argv[1]}_{vue}.png'; bpy.ops.render.render(write_still=True); print('rendu',round(time.time()-t0,1))
