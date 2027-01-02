# poigne.py : la main qui tient pour de bon. Le manche se pose dans la paume ; chaque phalange se plie jusqu'à le toucher, l'une après l'autre ; le pouce passe par-dessus, à côté de l'index.
# Tout se calcule dans la pose de repos, une fois par main et par grosseur de manche ; gestes.py n'a plus qu'à appliquer les angles.
import numpy as np
from math import cos,sin,radians,degrees,pi
nz=lambda v:v/max(np.linalg.norm(v),1e-12)
def autour(u,a):
    u=nz(np.asarray(u,float)); a=radians(a); K=np.array([[0,-u[2],u[1]],[u[2],0,-u[0]],[-u[1],u[0],0]]); return np.eye(3)+sin(a)*K+(1-cos(a))*K@K
def seg_droite(a,b,p,h):
    """la plus petite distance entre un segment et une droite, et où le long de la droite"""
    T=np.linspace(0,1,9)[:,None]; Q=a+(b-a)*T-p; s=Q@h; d=np.linalg.norm(Q-s[:,None]*h,axis=1); i=int(d.argmin()); return d[i],s[i],d
DOIGTS=('index','middle','ring','pinky')
class Main:
    """les mesures d'une main au repos : où est la paume, combien les phalanges sont épaisses"""
    def __init__(s,A,B,m,c):
        s.B,s.m,s.c=B,m,c; P,W,N=np.asarray(A['P'],float),A['W'],list(A['N']); I=np.asarray(A['I']['body']); P,W=P[I],W[I]; w=B['hand_'+c][0]; s.w=w; f,a,n,l=m['f'],m['a'],m['n'],m['L']; k=W[:,N.index('hand_'+c)]>.45; Q=P[k]-w; s.k=.80; pres=(np.abs(Q@f-s.k*l)<.16*l)&(np.abs(Q@a)<.40*l); v=(Q@n)[pres]; s.paume=float(np.quantile(v,.90)) if len(v)>3 else .019; s.ep={}
        for q in DOIGTS+('thumb',):
            for i in(1,2,3):
                b=f'{q}_0{i}_{c}'; o,t=B[b][0],B[b][1]; u=nz(t-o); g=W[:,N.index(b)]>.6; R=P[g]-o; x=R@u; r=np.linalg.norm(R-x[:,None]*u,axis=1); j=(x>.2*np.linalg.norm(t-o))&(x<.9*np.linalg.norm(t-o)); s.ep[b]=float(np.quantile(r[j],.5)) if j.sum()>3 else .008
        s.memo={}; s.enroule=bool(A.get('pouce_enroule'))      # le pouce replié en travers du manche plutôt qu'allongé le long (les mains des créatures)
    def manche(s,r,biais): m=s.m; b=radians(biais); return s.w+m['f']*m['L']*s.k+m['n']*(s.paume+r-.0015),nz(m['a']*cos(b)+m['f']*sin(b))
    def serre(s,r=.016,biais=22):
        cle=(round(r,4),biais)
        if cle in s.memo: return s.memo[cle]
        p,h=s.manche(r,biais); c,B,m=s.c,s.B,s.m; R_={}; ax={}; MAX=(98,112,80)
        for q in DOIGTS:
            o=B[f'{q}_01_{c}'][0]; R=np.eye(3); u0=nz(np.cross(nz(B[f'{q}_01_{c}'][1]-o),m['n'])); an=[]
            for i in(1,2,3):
                b=f'{q}_0{i}_{c}'; v=B[b][1]-B[b][0]; but=r+s.ep[b]*.90; bon=MAX[i-1]
                for g in np.arange(0 if i>1 else 20,MAX[i-1]+1,2.):
                    e=o+R@autour(u0,g)@v; d,_,dd=seg_droite(o,e,p,h); pl=(e-s.w)@m['n']-s.paume*.80
                    if dd[(0 if i==1 else 4):].min()<but or (i>1 and pl<s.ep[b]*.75 and g>20): bon=g; break
                R=R@autour(u0,bon); R_[b]=R; o=o+R@v; an.append(bon)
            ax[q]=an
        # le pouce : la base s'oppose, les deux phalanges s'enroulent ; il se pose sur le manche juste au-dessus de l'index
        from scipy.optimize import minimize
        T=[f'thumb_0{i}_{c}' for i in(1,2,3)]; o0=B[T[0]][0]; V_=[B[t][1]-B[t][0] for t in T]; pad=nz(m['n']*.55-m['a']*.85); b=f'index_02_{c}'; oi=B[f'index_01_{c}'][0]; oi=oi+R_[f'index_01_{c}']@(B[f'index_01_{c}'][1]-oi); si=(oi+R_[b]@(B[b][1]-B[b][0])*.5-p)@h; cote=1. if m['a']@h>0 else -1.; e1=np.cross(V_[1],pad); e2=np.cross(V_[2],pad)
        def suite(x):
            from scipy.spatial.transform import Rotation as Ro
            Ra=Ro.from_rotvec(x[:3]).as_matrix(); Rb=Ra@autour(e1,degrees(x[3])); Rc=Rb@autour(e2,degrees(x[4])); o1=o0+Ra@V_[0]; o2=o1+Rb@V_[1]; return (Ra,Rb,Rc),(o0,o1,o2,o2+Rc@V_[2])
        def cout(x):
            (Ra,Rb,Rc),(q0,q1,q2,q3)=suite(x); e=0.
            for t,(u,v,R,k) in enumerate(((q1,q2,Rb,1.),(q2,q3,Rc,2.))):
                d,_,dd=seg_droite(u,v,p,h); w=r+s.ep[T[t+1]]*.92; e+=k*((d-w)/.004)**2+30*max(0,(w-d)/.004)**2
            mil=(q2+q3)/2-p; sx=mil@h; but=si+cote*(s.ep[b]+s.ep[T[2]])*.95; e+=2*((sx-but)/.007)**2; rad_=nz(mil-sx*h); e+=3*max(0,1-rad_@nz(m['n']*.92+m['f']*.38))*6; e+=3*(1+(Rc@pad)@rad_); e+=2.*(1-nz(q3-q2)@nz(m['f']*.9-m['n']*.25))+(26. if s.enroule else 7.)*(nz(q3-q1)@h)**2+(14*(max(0,.45-x[3])**2+max(0,.45-x[4])**2) if s.enroule else 0); e+=.9*(x[:3]@x[:3])+3*max(0,np.linalg.norm(x[:3])-1.05)**2*10+40*(min(0,x[3])**2+min(0,x[4])**2+max(0,x[3]-1.05)**2+max(0,x[4]-1.25)**2); return e
        mieux=min((minimize(cout,np.array(x0),method='Nelder-Mead',options=dict(maxiter=900,xatol=1e-3,fatol=1e-3)) for x0 in((*(m['f']*(-.6 if c=='l' else .6)),.4,.5),(*(m['f']*(.6 if c=='l' else -.6)),.4,.5),(*(m['a']*.4),.5,.6))),key=lambda q:q.fun); RR,_=suite(mieux.x); R_.update(zip(T,RR)); s.memo[cle]=R_; s.dit=dict(angles=ax,pouce=[round(float(v),2) for v in mieux.x],cout=round(float(mieux.fun),1),paume=round(s.paume,4),ep={k:round(v,4) for k,v in s.ep.items()}); return R_
