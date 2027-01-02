from mouv import *
f='104_02'; N,pa,P,G,dt=lire(f'{S}/mocap/{f}.bvh'); ix={n:i for i,n in enumerate(N)}; h=P[:,ix['Hips']]; 
# partie rectiligne : cap
d=h[-200]-h[200]; cap=np.degrees(np.arctan2(-1,0)-np.arctan2(d[1],d[0])); print('cap',cap%360,'vitesse',np.linalg.norm(d)/((len(P)-400)*dt))
c=transfert(f,cap); rel=c.ch['Right'][:,1]-c.mh[:,1]; ap=[i for i in range(25,len(rel)-25) if rel[i]==rel[i-25:i+26].min() and rel[i]<-.1]; print('poses du talon droit',ap,'durées',np.diff(ap)*dt)
best=min(((np.sum([np.linalg.norm(Ro.from_matrix(c.D[k][a].T@c.D[k][b]).as_rotvec()) for k in c.D]),a,b) for a,b in zip(ap[:-1],ap[1:])),key=lambda t:t[0]); print('cycle',best); o=boucle(c,best[1],best[2]); n=32; o=echant(o,n); fps=n/(26/24)
D=o.D; D={k:v.copy() for k,v in D.items()}
# cap moyen du bassin ramené face caméra, démarche de soldat en armure : buste stable, jambes un peu écartées
for k,a in(('Head',.6),('Neck',.5),('Chest',.35),('Spine',.25)): 
    m=Ro.from_matrix(D[k]).mean().as_matrix(); D[k]=np.stack([slp(x,np.eye(3),a) for x in D[k]])
for s,x in(('Left',.050),('Right',-.050)): o.ch[s]=o.ch[s]+[x,0,0]
o.mh[:,2]+=0; ph=hanches(D['Hips'],o.mh)
pose_bras(D,'Left',(.42,-.22,-.88),(-.42,-.88,-.02),(0,.05,1),1.0)
C0=D['Chest'].copy(); sw=(o.ch['Left'][:,1]-o.ch['Right'][:,1]); sw=sw/np.abs(sw).max()   # bras droit opposé à la jambe droite
for t in range(n):
    a=np.radians(17*-sw[t]); u=Ro.from_euler('x',a).as_matrix()@nz(np.array([-.36,.10,-.93])); fo=Ro.from_euler('x',a*1.25).as_matrix()@nz(np.array([-.10,-.80,-.42])); 
    for b,X in(('RightShoulder',np.eye(3)),('RightUpperArm',minrot(dirr('RightUpperArm'),u)),('RightLowerArm',main_pour('Right',fo,(0.10,-.2,1))),('RightHand',main_pour('Right',fo,(.10,-.2,1),18))): D[b][t]=C0[t]@X
    b=np.radians(5*sw[t]); Rl=Ro.from_euler('x',b).as_matrix()
    for k in('LeftUpperArm','LeftLowerArm','LeftHand'): D[k][t]=C0[t]@Rl@C0[t].T@D[k][t]
FOULEE=.92
for s_ in o.ch: o.ch[s_][:,1]=ph[:,1].mean()+(o.ch[s_][:,1]-ph[:,1].mean())*FOULEE
o.vit=o.vit*FOULEE
inf=contact(D,o.ch,-o.vit); ph=pose_sol(D,ph,o.ch,inf); controle(D,ph,-o.vit,inf); epaulieres(D); tissus(D,ph,fps,vent=(0,2.2,0)); ecrit('marche',D,ph,fps); print('avance par image',o.vit, 'foulée',abs(o.vit[1])*n)
