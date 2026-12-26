# fab_attaque.py capture debut fin nom images
import sys; from mouv import *
f,a,b,nom,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4],int(sys.argv[5]); fps=24; tilt=float(sys.argv[6]) if len(sys.argv)>6 else 30; dcap=float(sys.argv[7]) if len(sys.argv)>7 else 0
N,pa,P,G,dt=lire(f'{S}/mocap/{f}.bvh'); ix={k:i for i,k in enumerate(N)}
# cap : direction moyenne visée par le bassin et le regard
h=P[a:b,ix['LeftUpLeg']]-P[a:b,ix['RightUpLeg']]; av=np.cross(h,[0,0,1.]).mean(0)*1.0; av=-av if (av@(P[a:b,ix['LeftToeBase']]-P[a:b,ix['LeftFoot']]).mean(0))<0 else av
cap=np.degrees(np.arctan2(-1,0)-np.arctan2(av[1],av[0]))+dcap; c=transfert(f,cap,np.arange(a,b)); m=c.mh[0]*[1,1,0]; c.mh=c.mh-m; c.ch={k:v-m for k,v in c.ch.items()}; o=echant(c,n,cyc=False,temps=np.linspace(0,b-a-1,n)); D=o.D
main=c.D['RightLowerArm']@dirr('RightLowerArm'); ph=hanches(D['Hips'],o.mh)
pose_bras(D,'Left',(.40,-.30,-.86),(-.38,-.92,.10),(0,.05,1),.85)
if tilt:
    for t in range(n):
        X=D['RightHand'][t]; ax=X@reste_bras('Right')[:,0]; D['RightHand'][t]=Ro.from_rotvec(ax*np.radians(tilt)).as_matrix()@X
vit=np.zeros(3); inf=contact(D,o.ch,vit,cyc=False); ph=pose_sol(D,ph,o.ch,inf,cyc=False); controle(D,ph,vit,inf,cyc=False); epaulieres(D); tissus(D,ph,fps,cyc=False); ecrit(nom,D,ph,fps); print('cap',round(cap%360),'déplacement bassin',(ph.max(0)-ph.min(0)).round(2))
