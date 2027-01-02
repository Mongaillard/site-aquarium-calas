# garde, attaque, coup reçu : même position de pieds, tirée d'une vraie passe d'armes (02_09)
from mouv import *
from scipy.interpolate import PchipInterpolator as Pc
f='02_09'; A,Bf=500,800; cap=-90-4; c=transfert(f,cap,np.arange(A,Bf)); m=((c.ch['Left']+c.ch['Right'])/2).mean(0)*[1,1,0]; c.mh=c.mh-m; c.ch={k:v-m for k,v in c.ch.items()}
fps=24
def copie(o): r=Clip(); r.D={k:v.copy() for k,v in o.D.items()}; r.mh=o.mh.copy(); r.ch={k:v.copy() for k,v in o.ch.items()}; r.n=o.n; return r
def pieds_fixes(o):   # les deux pieds plantés, un peu plus écartés que l'acteur (carrure du personnage)
    for s,x in(('Left',.05),('Right',-.05)): o.ch[s][:]=np.median(c.ch[s],0)+[x,0,0]
def bras_garde(D,w,souffle=None):
    n=len(D['Chest']); pose_bras(D,'Left',(.40,-.42,-.81),(-.45,-.88,.14),(0,.05,1),1.0); pose_bras(D,'Right',(-.42,-.02,-.90),(.02,-.86,.18),(.05,.25,1),w,tilt=22)
def finir(nom,o,cyc=True):
    D=o.D; ph=hanches(D['Hips'],o.mh); inf=contact(D,o.ch,np.zeros(3),cyc=cyc); ph=pose_sol(D,ph,o.ch,inf,cyc=cyc); print(nom); controle(D,ph,np.zeros(3),inf,cyc=cyc); epaulieres(D); tissus(D,ph,fps,cyc=cyc,tours=3,vent=(.3,.5,0)); ecrit(nom,D,ph,fps); return ph
Rx=lambda d:Ro.from_euler('x',d,degrees=True).as_matrix()
i0=515-A
def base(n):
    o=echant(c,n,cyc=False,temps=np.full(n,float(i0))); pieds_fixes(o)
    for k in('Hips','Spine','Chest','Neck','Head'): 
        for t in range(n): o.D[k][t]=slp(o.D[k][t],np.eye(3),{'Hips':.35,'Spine':.35,'Chest':.45,'Neck':.7,'Head':.85}[k])
    return o
# garde : respiration
n=48; g=base(n); s=np.sin(2*np.pi*np.arange(n)/n); g.mh[:,2]+=.005*s-.02
for t in range(n):
    for k,a in(('Spine',.8),('Chest',1.6),('Neck',.6)): g.D[k][t]=Rx(-a*s[t])@g.D[k][t]
bras_garde(g.D,1.0); G0=copie(g); finir('garde',g)
# attaque : armer, trancher, revenir
T=1.25; n=30; tau=np.arange(n)*T/n; src=Pc([0,.40,.50,.60,.70,.80,T],[515,556,566,612,662,692,762])(tau)-A; a=echant(c,n,cyc=False,temps=src); pieds_fixes(a)
w=1-st_(tau,0,.20)+st_(tau,.88,T-.04); b=base(n); b.mh[:,2]-=.02; bras_garde(b.D,1.0); D=a.D
pose_bras(D,'Left',(.46,-.34,-.82),(-.30,-.94,.10),(0,.05,1),1.0)
for t in range(n):
    X=D['RightHand'][t]; ax=X@reste_bras('Right')[:,0]; D['RightHand'][t]=Ro.from_rotvec(ax*np.radians(35)).as_matrix()@X
    for k in('Neck','Head'): D[k][t]=slp(D[k][t],np.eye(3),.6)      # il regarde son adversaire
    for k in D: D[k][t]=slp(D[k][t],b.D[k][t],w[t])
a.mh=a.mh*(1-w[:,None])+b.mh*w[:,None]; z=np.r_[0,np.cumsum(np.ones(n-1))]/n; av=st_(tau,.42,.68)*(1-st_(tau,.80,1.2)); a.mh[:,1]-=.07*av; a.mh[:,2]-=.025*av
P=fk({k:v.copy() for k,v in D.items()},hanches(D['Hips'],a.mh)); finir('attaque',a)
q=P['RightHand']-P['RightUpperArm']; print('main : ',[(round(float(t),2),q_.round(2).tolist()) for t,q_ in zip(tau[::3],q[::3])])
# coup reçu : buste rejeté en arrière puis retour
n=12; r=base(n); k_=np.sin(np.pi*np.clip(np.arange(n)/(n-1),0,1)**.55); r.mh[:,1]+=.05*k_; r.mh[:,2]-=.02+.02*k_
for t in range(n):
    for k,x in(('Hips',5),('Spine',10),('Chest',17),('Neck',12),('Head',20)): r.D[k][t]=Rx(-x*k_[t])@Ro.from_euler('z',10*k_[t],degrees=True).as_matrix()@r.D[k][t]
bras_garde(r.D,1.0); finir('touche',r)
