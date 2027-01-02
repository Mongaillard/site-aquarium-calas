import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from commun import *; import numpy as np
from PIL import Image,ImageDraw
vide(); arm,_=charge('champion','garde',0.0); co=bpy.data.objects['personnage_corps']; X=np.array([arm.matrix_world@v.co for v in co.data.vertices]); E=[(e.vertices[0],e.vertices[1]) for e in co.data.edges]
np.save(f'{S}/tex/X.npy',X)
W=Image.new('RGB',(1800,1180),'white'); d=ImageDraw.Draw(W)
Z=[.30,.40,.50,.60,.70,.78,.86,.95,1.05,1.15,1.28,1.40]
for q,z in enumerate(Z):
    ox,oy=q%6*300+150,q//6*300+150
    for a,b in E:
        za,zb=X[a,2]-z,X[b,2]-z
        if za*zb<0: t=za/(za-zb); p=X[a]*(1-t)+X[b]*t; d.ellipse([ox+p[0]*190-1.5,oy+p[1]*190*1.5-1.5,ox+p[0]*190+1.5,oy+p[1]*190*1.5+1.5],fill=(0,0,0))
    d.text((ox-145,oy-145),f'z={z}',fill='red'); d.line([(ox-150,oy),(ox+150,oy)],fill=(220,220,220)); d.line([(ox,oy-150),(ox,oy+150)],fill=(220,220,220))
    for k in(-.6,-.4,-.2,.2,.4,.6): d.line([(ox+k*190,oy-4),(ox+k*190,oy+4)],fill=(0,0,255))
    for k in(-.2,.2): d.line([(ox-4,oy+k*285),(ox+4,oy+k*285)],fill=(0,0,255))
# silhouettes filaires : face (x,z) et profil (y,z) avec ancien squelette
def pf(p): return (300+p[0]*400*.8, 1170-p[2]*320)
H={b.name:(arm.matrix_world@b.head_local) for b in arm.data.bones}
for (ox,ax) in ((300,0),(900,1)):
    for a,b in E: d.line([(ox+X[a,ax]*320,1170-X[a,2]*320),(ox+X[b,ax]*320,1170-X[b,2]*320)],fill=(190,190,190))
    for a,b in (('Hips','Spine'),('Spine','Chest'),('Chest','Neck'),('Neck','Head'),('Hips','LeftUpperLeg'),('LeftUpperLeg','LeftLowerLeg'),('LeftLowerLeg','LeftFoot'),('Hips','RightUpperLeg'),('RightUpperLeg','RightLowerLeg'),('RightLowerLeg','RightFoot'),('LeftUpperArm','LeftLowerArm'),('LeftLowerArm','LeftHand'),('RightUpperArm','RightLowerArm'),('RightLowerArm','RightHand')):
        d.line([(ox+H[a][ax]*320,1170-H[a][2]*320),(ox+H[b][ax]*320,1170-H[b][2]*320)],fill='red',width=4)
W.save(f'{S}/rendus/coupes.png')
