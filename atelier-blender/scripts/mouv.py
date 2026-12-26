# Transfert capture -> nouveau squelette, pieds au sol, bras armés, tissus
import numpy as np
from scipy.spatial.transform import Rotation as Ro, Slerp
from bvh import lire
from os2 import B,ORDRE
S=__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
nz=lambda a:a/np.linalg.norm(a,axis=-1,keepdims=True)
def minrot(a,b):
    a,b=nz(np.asarray(a,float)),nz(np.asarray(b,float)); c=np.cross(a,b); d=float(a@b)
    if d<-.9999: return Ro.from_rotvec(np.pi*nz(np.cross(a,[0,0,1.]) if abs(a[2])<.9 else np.cross(a,[1.,0,0]))).as_matrix()
    K=np.array([[0,-c[2],c[1]],[c[2],0,-c[0]],[-c[1],c[0],0]]); return np.eye(3)+K+K@K/(1+d)
def slp(A,Bm,t): 
    q=Ro.from_matrix(A).inv()*Ro.from_matrix(Bm); return (Ro.from_matrix(A)*Ro.from_rotvec(q.as_rotvec()*t)).as_matrix()
def Rz(d): return Ro.from_euler('z',d,degrees=True).as_matrix()
def tete(b): return B[b][0]
def dirr(b): return nz(B[b][1]-B[b][0])
SRC={'Hips':('Hips',None),'Spine':('Spine',None),'Chest':('Spine1',None),'Neck':('Neck1',None),'Head':('Head',None)}
for c in('Left','Right'): SRC.update({c+'Shoulder':(c+'Shoulder',c+'Arm'),c+'UpperArm':(c+'Arm',c+'ForeArm'),c+'LowerArm':(c+'ForeArm',c+'Hand'),c+'Hand':(c+'Hand',c+'Hand'),c+'UpperLeg':(c+'UpLeg',c+'Leg'),c+'LowerLeg':(c+'Leg',c+'Foot'),c+'Foot':(c+'Foot',None),c+'Toes':(c+'ToeBase',None)})
LC=np.linalg.norm(B['LeftUpperLeg'][1]-B['LeftUpperLeg'][0]); LT=np.linalg.norm(B['LeftLowerLeg'][1]-B['LeftLowerLeg'][0]); ZA=.115
class Clip: pass
def transfert(f,cap=0,imgs=None):
    N,pa,P,G,dt=lire(f'{S}/mocap/{f}.bvh'); ix={n:i for i,n in enumerate(N)}; Y=Rz(cap); T=len(P) if imgs is None else len(imgs); I=np.arange(1,len(P)) if imgs is None else np.asarray(imgs)
    c=Clip(); c.dt=dt; c.n=len(I); c.D={}
    for b,(s,ch) in SRC.items():
        d=G[I,ix[s]]@G[0,ix[s]].T; d=Y@d@Y.T if False else Y@d
        A=np.eye(3) if ch is None else (minrot(dirr(b),P[0,ix[ch]]-P[0,ix[s]]) if ch!=s else None)
        if A is None: A=minrot(dirr(b[:-4]+'LowerArm'),P[0,ix[b[:-4]+'Hand']]-P[0,ix[b[:-4]+'ForeArm']])
        c.D[b]=d@A
    ls=np.linalg.norm(P[0,ix['LeftLeg']]-P[0,ix['LeftUpLeg']])+np.linalg.norm(P[0,ix['LeftFoot']]-P[0,ix['LeftLeg']]); s=(LC+LT)/ls; c.s=s
    R=P@Y.T; sol=np.percentile(np.r_[R[1:,ix['LeftFoot'],2],R[1:,ix['RightFoot'],2]],3)
    c.mh=(R[I,ix['LeftUpLeg']]+R[I,ix['RightUpLeg']])/2*s; c.mh[:,2]+=ZA-sol*s
    c.ch={k:R[I,ix[k+'Foot']]*s+[0,0,ZA-sol*s] for k in('Left','Right')}
    return c
def hanches(D,mh): return mh-np.einsum('fij,j->fi',D,(tete('LeftUpperLeg')+tete('RightUpperLeg'))/2-tete('Hips'))
def fk(D,ph):
    """positions des têtes d'os"""
    P={}
    for b in ORDRE:
        p=B[b][2]
        if b=='Hips': P[b]=ph
        elif p is None: P[b]=np.zeros_like(ph)
        else: 
            if b not in D: D[b]=D.get(p,np.broadcast_to(np.eye(3),(len(ph),3,3)))
            P[b]=P[p]+np.einsum('fij,j->fi',D[p] if p in D else np.broadcast_to(np.eye(3),(len(ph),3,3)),tete(b)-tete(p))
    return P
def jambes(D,ph,ank,souple=.004):
    """2 os par jambe : cheville exactement où elle doit être, genou dans la direction de la capture"""
    P=fk({k:v for k,v in D.items()},ph)
    for c in('Left','Right'):
        U,Lw=c+'UpperLeg',c+'LowerLeg'; H=P[U]; 
        for t in range(len(ph)):
            du=D[U][t]@dirr(U); dl=D[Lw][t]@dirr(Lw); K0=H[t]+du*LC; a=ank[c][t]-H[t]; r=np.linalg.norm(a); mx=(LC+LT)*.997
            if r>mx: a=a/r*mx; r=mx
            ax=a/r; pole=K0-H[t]; pole=pole-ax*(pole@ax); av=D['Hips'][t]@np.array([0,-1.,0]); av=av-ax*(av@ax); pole=nz(pole+ (.05*nz(av)))
            x=(LC*LC-LT*LT+r*r)/(2*r); h=np.sqrt(max(LC*LC-x*x,0)); K=H[t]+ax*x+pole*h; A=H[t]+a
            D[U][t]=minrot(du,K-H[t])@D[U][t]; D[Lw][t]=minrot(dl,A-K)@D[Lw][t]
def cadre_bras(c,f,up):
    f=nz(np.asarray(f,float)); up=np.asarray(up,float); up=nz(up-f*(up@f)); n=np.cross(up,f) if c=='Right' else np.cross(f,up); return np.stack([n,-f,up],1)
def reste_bras(c): return cadre_bras(c,dirr(c+'LowerArm'),[0,-1,0])
def main_pour(c,f,up,tilt=0):
    """rotation monde d'un avant-bras / d'une main : direction f, pouce vers up ; tilt : lame inclinée vers l'avant"""
    M=cadre_bras(c,f,up); 
    if tilt: M=Ro.from_rotvec(M[:,0]*np.radians(tilt)*(1 if c=='Right' else -1)).as_matrix()@M
    return M@reste_bras(c).T
def pose_bras(D,c,u,f,up,w,tilt=0,rep='Chest'):
    """mélange une pose voulue (repère du buste) avec la capture ; w=1 : pose voulue"""
    n=len(D['Chest']); w=np.broadcast_to(w,(n,))
    for t in range(n):
        C=D[rep][t]; U=minrot(dirr(c+'UpperArm'),u); F=main_pour(c,f,up); Hh=main_pour(c,f,up,tilt)
        for b,X in((c+'Shoulder',np.eye(3)),(c+'UpperArm',U),(c+'LowerArm',F),(c+'Hand',Hh)): D[b][t]=slp(D[b][t],C@X,w[t])
def epaulieres(D,k=.42,mx=40):
    for c in('Left','Right'):
        A=minrot(dirr(c+'UpperArm'),dirr(c+'UpperArm')); D[c+'Pauldron']=np.stack([slp(D[c+'Shoulder'][t],D[c+'UpperArm'][t],k) for t in range(len(D['Chest']))])
def boucle(c,a,b):
    """rend [a,b] cyclique : l'écart entre les deux bouts est réparti sur tout le cycle"""
    n=b-a; t=np.arange(n)/n; o=Clip(); o.dt=c.dt; o.n=n; o.s=c.s; o.D={}
    for k,X in c.D.items():
        q=(Ro.from_matrix(X[b].T@X[a])).as_rotvec(); o.D[k]=X[a:b]@Ro.from_rotvec(q[None]*t[:,None]).as_matrix()
    vit=(c.mh[b]-c.mh[a])/n; o.vit=vit
    def f(P): 
        d=P[b]-P[a]-vit*n; d_=np.where([1,1,1],d,0); return P[a:b]-vit*np.arange(n)[:,None]*[1,1,0]-d_*t[:,None]-np.array([0,0,vit[2]])*np.arange(n)[:,None]
    m0=c.mh[a:b].mean(0)*[1,1,0]; o.mh=f(c.mh)-m0; o.ch={k:f(v)-m0 for k,v in c.ch.items()}; 
    return o
def echant(o,n,cyc=True,temps=None):
    """rééchantillonne sur n images (temps : positions sources facultatives)"""
    m=o.n; t=np.arange(n)*m/n if temps is None else np.asarray(temps,float); r=Clip(); r.n=n; r.s=o.s; ext=lambda X:np.concatenate([X,X[:1]]) if cyc else X; k=np.arange(m+1 if cyc else m)
    t=np.clip(t,0,k[-1]); r.D={b:Slerp(k,Ro.from_matrix(ext(X)))(t).as_matrix() for b,X in o.D.items()}; g=lambda X:np.stack([np.interp(t,k,ext(X)[:,i]) for i in range(3)],1); r.mh=g(o.mh); r.ch={c:g(X) for c,X in o.ch.items()}; r.vit=getattr(o,'vit',np.zeros(3))*m/n; return r
# ---- tissus : chaînes de points, gravité, vent, collisions avec les jambes
def tissus(D,ph,fps,vent=(0,0,0),cyc=True,tours=4,ss=8,sol=None):
    n=len(ph); P=fk(D,ph); ch={}
    for c in('d','m','g'): ch['Cape_'+c]=(4,'Chest')
    ch['TabF']=(3,'Hips'); ch['TabB']=(3,'Hips')
    dt=1/(fps*ss); g=np.array([0,0,-9.8*.55]); vent=np.array(vent,float); et={}; res={k+str(i+1):np.zeros((n,3,3)) for k,(m,_) in ch.items() for i in range(m)}
    def at(X,t): i=int(np.floor(t)); a=t-i; j=(i+1)%n if cyc else min(i+1,n-1); i=i%n if cyc else min(i,n-1); return X[i]*(1-a)+X[j]*a
    def atR(X,t): i=int(np.floor(t)); a=t-i; j=(i+1)%n if cyc else min(i+1,n-1); i=i%n if cyc else min(i,n-1); return slp(X[i],X[j],a)
    R0={k:np.array([tete(k+str(i+1)) for i in range(m)]+[B[k+str(m)][1]]) for k,(m,_) in ch.items()}
    for tour in range(tours if cyc else 1):
        for fr in range(n):
            for q in range(ss):
                t=fr+q/ss; Hr=atR(D['Hips'],t); Hp=at(P['Hips'],t); jb=[]
                for c in('Left','Right'):
                    h,k,a=(Hr.T@(at(P[c+b],t)-Hp) for b in('UpperLeg','LowerLeg','Foot')); jb.append((h,k,a))
                def ax(z,c):   # y de l'axe de la jambe à la hauteur z, repère du bassin
                    h,k,a=jb[c]; 
                    if z>=k[2]: s=np.clip((h[2]-z)/max(h[2]-k[2],1e-3),0,1); return (h+(k-h)*s)[1]
                    s=np.clip((k[2]-z)/max(k[2]-a[2],1e-3),0,1); return (k+(a-k)*s)[1]
                for K,(m,par) in ch.items():
                    Rp=atR(D[par],t); Pp=at(P[par],t); cible=(R0[K]-tete(par))@Rp.T+Pp
                    if K not in et: et[K]=[cible.copy(),cible.copy()]
                    x,xo=et[K]; am=.985 if K[0]=='C' else .975; nx=x+(x-xo)*am+(g+vent*(1 if K[0]=='C' else .25))*dt*dt; nx[0]=cible[0]; raid=.010 if K[0]=='C' else .012
                    L=np.linalg.norm(np.diff(R0[K],axis=0),axis=1)
                    for i in range(1,m+1): nx[i]+=(cible[i]-nx[i])*raid*(1.6 if i==1 else 1)
                    for _ in range(3):
                        for i in range(1,m+1):
                            l=Hr.T@(nx[i]-Hp)
                            if K=='TabF': l[1]=min(l[1],min(ax(l[2],0),ax(l[2],1))-.112); l[0]*=.9
                            elif K=='TabB': l[1]=max(l[1],max(ax(l[2],0),ax(l[2],1))+.125); l[0]*=.9
                            else:
                                l[1]=max(l[1],.165+.10*max(0,-l[2]-.0)); 
                                if l[2]<-.02: l[1]=max(l[1],max(ax(l[2],0),ax(l[2],1))+.17)
                            nx[i]=Hr@l+Hp
                            if K[0]=='C': 
                                Cr=atR(D['Chest'],t); Cp=at(P['Chest'],t); l=Cr.T@(nx[i]-Cp); 
                                if l[2]>-.25: l[1]=max(l[1],.15); nx[i]=Cr@l+Cp
                            d=nx[i]-nx[i-1]; nx[i]=nx[i-1]+d/np.linalg.norm(d)*L[i-1]
                            if sol is not None and nx[i][2]<sol:   # posé par terre : il s'étale, il ne traverse pas
                                h=nx[i-1][2]-sol; d=(nx[i]-nx[i-1])*[1,1,0]; nx[i]=nx[i-1]+nz(d)*max(L[i-1]**2-h*h,1e-6)**.5+[0,0,-h] if np.linalg.norm(d)>1e-6 else nx[i]*[1,1,0]+[0,0,sol]
                    et[K]=[nx,x]
                    if q==0:
                        for i in range(m): res[K+str(i+1)][fr]=minrot(Rp@nz(R0[K][i+1]-R0[K][i]),nx[i+1]-nx[i])@Rp
    D.update(res)
def ecrit(nom,D,ph,fps): np.savez(f'{S}/mouvements/mouv_{nom}.npz',ph=ph,fps=fps,**{'D_'+k:v for k,v in D.items() if k in B})
# ---- semelles : points réels du dessous des pieds, pour que le pied touche vraiment le sol
_X=np.load(f'{S}/tex/X.npy')
def _semelle(s):
    m=(_X[:,0]*s>.12)&(_X[:,2]<.075); Q=_X[m]; out=[]
    for y0 in np.linspace(Q[:,1].min(),Q[:,1].max(),9)[:-1]:
        k=(Q[:,1]>=y0)&(Q[:,1]<y0+(np.ptp(Q[:,1])/8)+1e-6)
        if k.any(): out.append(Q[k][Q[k][:,2].argmin()])
    return np.array(out)
SEM={'Left':_semelle(1),'Right':_semelle(-1)}
def semelle(D,ank,c):
    """points de semelle dans le monde (n,k,3) ; l'avant du pied suit l'os des orteils"""
    F,T=D[c+'Foot'],D[c+'Toes']; a=tete(c+'Foot'); b=tete(c+'Toes'); Q=SEM[c]; av=Q[:,1]<b[1]
    r=ank[:,None]+np.einsum('fij,kj->fki',F,Q-a); pb=ank+np.einsum('fij,j->fi',F,b-a); r2=pb[:,None]+np.einsum('fij,kj->fki',T,Q-b); return np.where(av[None,:,None],r2,r)
def boule(D,ank,c): return ank+np.einsum('fij,j->fi',D[c+'Foot'],tete(c+'Toes')-tete(c+'Foot'))
def contact(D,ank,vit,cyc=True,haut=.03,redresse=.85):
    """pieds plantés : immobiles par rapport au sol pendant l'appui, semelle posée à z=0"""
    n=len(ank['Left']); inf={}
    for c in('Left','Right'):
        z=semelle(D,ank[c],c)[:,:,2].min(1); b=boule(D,ank[c],c); d=(np.roll(b,-1,0)-np.roll(b,1,0))/2 if cyc else np.gradient(b,axis=0)
        lent=np.linalg.norm((d-vit)[:,:2],axis=1)<max(.38*np.linalg.norm(vit),.012); z=z-(np.median(z[lent]) if lent.any() else 0); ap=lent&(z<haut+.03)
        # pied à plat au milieu de l'appui
        w=ap.astype(float); 
        for _ in range(2): w=(np.roll(w,1)+2*w+np.roll(w,-1))/4 if cyc else np.convolve(np.r_[w[0],w,w[-1]],[.25,.5,.25],'valid')
        for t in range(n):
            y=D[c+'Foot'][t]@np.array([0,-1.,0]); y[2]=0; plat=minrot([0,-1,0],y); inc=np.degrees(np.arccos(np.clip((D[c+'Foot'][t]@[0,0,1.])[2],-1,1))); k=w[t]*redresse*(1-st_(inc,18,38))
            D[c+'Foot'][t]=slp(D[c+'Foot'][t],plat,k); D[c+'Toes'][t]=slp(D[c+'Toes'][t],plat,w[t]*.95)
        b=boule(D,ank[c],c); corr=np.zeros((n,3)); lab=[]
        # segments d'appui
        idx=np.nonzero(ap)[0]; segs=[]
        for i in idx:
            if segs and i==segs[-1][-1]+1: segs[-1].append(i)
            else: segs.append([i])
        if cyc and len(segs)>1 and segs[0][0]==0 and segs[-1][-1]==n-1: segs[0]=[i-n for i in segs.pop()]+segs[0]
        pts=[]
        for s in segs:
            if len(s)<3: continue
            s=np.array(s); L=np.stack([b[i%n]-vit*i for i in s]); m=np.median(L,0)
            for i,l in zip(s,L): pts.append((i,m-l))
        if pts:
            k=np.array([p[0] for p in pts]); v_=np.array([p[1] for p in pts]); 
            if cyc: k=np.r_[k-n,k,k+n]; v_=np.concatenate([v_]*3)
            o=np.argsort(k); 
            for j in(0,1): corr[:,j]=np.interp(np.arange(n),k[o],v_[o,j])
        ank[c]=ank[c]+corr; zz=semelle(D,ank[c],c)[:,:,2].min(1); cible=np.maximum(z,0)*(1-w); ank[c][:,2]+=cible-zz; inf[c]=(ap,w)
    return inf
def st_(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def controle(D,ph,vit,inf,cyc=True):
    P=fk(D,ph); n=len(ph)
    for c in('Left','Right'):
        A=P[c+'Foot']; q=semelle(D,A,c); z=q[:,:,2].min(1); b=boule(D,A,c); d=(np.roll(b,-1,0)-b)-vit; ap,w=inf[c]; ok=ap&np.roll(ap,-1)
        if not cyc: ok[-1]=False
        gen=[float(np.degrees(np.arccos(np.clip((D[c+'UpperLeg'][t]@dirr(c+'UpperLeg'))@(D[c+'LowerLeg'][t]@dirr(c+'LowerLeg')),-1,1)))) for t in range(n)]
        print(c,'appui',''.join('#' if a else '.' for a in ap),'| semelle min z %.3f, en appui max %.3f'%(z.min(),z[ap].max() if ap.any() else 9),'| glisse max %.4f /img'%(np.linalg.norm(d[ok][:,:2],axis=1).max() if ok.any() else 0),'| genou',round(min(gen)),'->',round(max(gen)))
# ---- vraie surface des pieds (points et poids du modèle)
_PI=np.load(f'{S}/tex/pieds.npz')
def dessous(D,ank,c):
    X,W=_PI[c+'X'],_PI[c+'W']; W=W/W.sum(1,keepdims=True); a,b=tete(c+'Foot'),tete(c+'Toes'); pb=boule(D,ank,c)
    z=lambda R,o,O:(O[:,None]+np.einsum('fij,kj->fki',R,X-o))[:,:,2]
    return (W[:,0]*z(D[c+'LowerLeg'],a,ank)+W[:,1]*z(D[c+'Foot'],a,ank)+W[:,2]*z(D[c+'Toes'],b,pb)).min(1)
def lisse(x,k,cyc):
    for _ in range(k): x=(np.roll(x,1,0)+2*x+np.roll(x,-1,0))/4 if cyc else np.concatenate([x[:1]*.75+x[1:2]*.25,(x[:-2]+2*x[1:-1]+x[2:])/4,x[-1:]*.75+x[-2:-1]*.25])
    return x
REBOND=.7; LEVE=.014
def bassin(D,ph,ank,cyc=True,part=.985):
    """abaisse le bassin là où une jambe serait trop courte pour toucher le sol"""
    P=fk(dict(D),ph); L=(LC+LT)*part; b=np.zeros(len(ph))
    for c in('Left','Right'):
        d=P[c+'UpperLeg']-ank[c]; h=np.sqrt(np.maximum(L*L-(d[:,:2]**2).sum(1),1e-6)); b=np.maximum(b,d[:,2]-h)
    m=b.copy(); 
    for _ in range(2): m=np.maximum(m,np.maximum(np.roll(m,1),np.roll(m,-1))) if cyc else np.maximum(m,np.maximum(np.r_[m[0],m[:-1]],np.r_[m[1:],m[-1]]))
    m=np.maximum(lisse(m,3,cyc),b); m=np.maximum(m.max()*(1-REBOND)+m*REBOND,b); print('  bassin abaissé de %.1f à %.1f cm'%(m.min()*100,m.max()*100)); ph=ph.copy(); ph[:,2]-=m; return ph
def pose_sol(D,ph,ank,inf,cyc=True,tours=4):
    """itère : jambes -> hauteur réelle de la surface -> correction des chevilles"""
    base={k:D[k].copy() for c in('Left','Right') for k in(c+'UpperLeg',c+'LowerLeg')}
    vis0={}
    for i in range(tours):
        D.update({k:v.copy() for k,v in base.items()}); p2=bassin(D,ph,ank,cyc) if i==tours-1 else bassin(D,ph,ank,cyc); jambes(D,p2,ank)
        if i==tours-1: break
        for c in('Left','Right'):
            ap,w=inf[c]; z=dessous(D,ank[c],c); vise=(np.maximum(z,0) if i else np.maximum(z,0)+LEVE)*(1-w) if i==0 else np.maximum(vis0[c],0); vis0[c]=vise; ank[c][:,2]+=lisse(vise-z,0,cyc)
    for c in('Left','Right'): 
        P=fk(D,p2); z=dessous(D,P[c+'Foot'],c)*100; ap=inf[c][0]; print('  %s : surface en appui %.1f à %.1f cm, en vol %.1f à %.1f cm'%(c,z[ap].min(),z[ap].max(),*((z[~ap].min(),z[~ap].max()) if (~ap).any() else (0,0))))
    return p2
