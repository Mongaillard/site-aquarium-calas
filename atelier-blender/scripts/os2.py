# Nouveau squelette : positions relevées sur les coupes du corps (Z haut, face -Y, gauche +X)
import numpy as np
v=lambda *a:np.array(a,float)
B={'Root':(v(0,0,0),v(0,0,.1),None),'Hips':(v(0,-.075,.855),v(0,-.07,.95),'Root'),'Spine':(v(0,-.07,.95),v(0,-.06,1.08),'Hips'),'Chest':(v(0,-.06,1.08),v(0,-.05,1.36),'Spine'),'Neck':(v(0,-.055,1.36),v(0,-.07,1.42),'Chest'),'Head':(v(0,-.07,1.42),v(0,-.08,1.60),'Neck')}
G={'Shoulder':(v(.045,-.045,1.30),v(.215,-.035,1.285),'Chest'),'UpperArm':(v(.215,-.035,1.285),v(.385,-.04,1.07),'Shoulder'),'LowerArm':(v(.385,-.04,1.07),v(.565,-.12,.865),'UpperArm'),'Hand':(v(.565,-.12,.865),v(.62,-.145,.80),'LowerArm'),'Pauldron':(v(.215,-.035,1.286),v(.33,-.04,1.33),'Shoulder'),
 'UpperLeg':(v(.135,-.085,.83),v(.215,-.10,.485),'Hips'),'LowerLeg':(v(.215,-.10,.485),v(.272,-.045,.115),'UpperLeg'),'Foot':(v(.272,-.045,.115),v(.285,-.21,.035),'LowerLeg'),'Toes':(v(.285,-.21,.035),v(.285,-.32,.03),'Foot')}
for c,s in(('Left',1),('Right',-1)):
    for n,(a,b,p) in G.items(): B[c+n]=(a*[s,1,1],b*[s,1,1],p if p in('Chest','Hips') else c+p)
CAPE_Z=[1.30,1.17,1.04,.91,.77]; CAPE_Y=[.095,.13,.15,.175,.205]; CAPE_X=[.12,.17,.20,.225,.24]
for k,c in((-1,'d'),(0,'m'),(1,'g')):
    for i in range(4): B[f'Cape_{c}{i+1}']=(v(k*CAPE_X[i],CAPE_Y[i],CAPE_Z[i]),v(k*CAPE_X[i+1],CAPE_Y[i+1],CAPE_Z[i+1]),'Chest' if i==0 else f'Cape_{c}{i}')
for i,(a,b) in enumerate([((-.205,.77),(-.215,.63)),((-.215,.63),(-.217,.49)),((-.217,.49),(-.215,.335))]): B[f'TabF{i+1}']=(v(0,*a),v(0,*b),'Hips' if i==0 else f'TabF{i}')
for i,(a,b) in enumerate([((.035,.77),(.045,.63)),((.045,.63),(.045,.49)),((.045,.49),(.05,.345))]): B[f'TabB{i+1}']=(v(0,*a),v(0,*b),'Hips' if i==0 else f'TabB{i}')
def ordre():
    L=[]; 
    def f(n):
        if n in L: return
        if B[n][2]: f(B[n][2])
        L.append(n)
    for n in B: f(n)
    return L
ORDRE=ordre()
def st(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def poids(X,E):
    n=len(X); x,y,z=X.T; ax=np.abs(x); W={b:np.zeros(n) for b in B}; pris=np.zeros(n,bool); cote=np.where(x>0,'Left','Right')
    par=np.arange(n)
    def r(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    bas=z<.765
    for a,b in E:
        if bas[a] and bas[b]: par[r(a)]=r(b)
    rac=np.array([r(i) for i in range(n)]); genre=np.full(n,'',object)
    for q in np.unique(rac[bas]):
        m=(rac==q)&bas; c=X[m].mean(0)
        cape_=c[1]>.10; g='cape' if cape_ and c[2]>.7 else 'jambe' if abs(c[0])>.10 or X[m,2].min()<.2 else 'tabF' if c[1]<-.10 else 'tabB'
        if abs(c[0])>.45: g='bras'
        genre[m]=g; print('  morceau',g,m.sum(),c.round(2))
    seuil=np.interp(z,[.76,.86,.95,1.05,1.15,1.22,1.41],[.12,.10,.085,.075,.097,.085,.06]); cape=((y>seuil)&(z>.72)&(z<1.41)&(ax<np.where(z>1.2,.17,.33)))|(genre=='cape')
    def pose(m,b,w): W[b][m]+=w[m] if np.ndim(w) else w
    # cape : trois colonnes, quatre segments, fondu vers le buste en haut
    kx=np.interp(z,CAPE_Z[::-1],CAPE_X[::-1]); u=np.clip(x/kx,-1,1); cols={'d':np.clip(-u,0,1),'m':1-np.abs(u),'g':np.clip(u,0,1)}
    lim=CAPE_Z; seg=[]
    for i in range(4):
        w=1-st(z,lim[i]-.035,lim[i]+.035) if i>0 else np.ones(n)
        if i<3: w=w*st(z,lim[i+1]-.035,lim[i+1]+.035)
        seg.append(w)
    haut=st(z,1.24,1.33); pose(cape,'Chest',haut)
    for c in cols:
        for i in range(4): pose(cape,f'Cape_{c}{i+1}',cols[c]*seg[i]*(1-haut))
    pris|=cape
    # tabliers
    for g,nom,cond in(('tabF','TabF',(y<-.172)&(ax<.135)),('tabB','TabB',(y>.0)&(ax<.135))):
        m=((genre==g)|((z>=.765)&(z<.83)&cond))&~pris; h=st(z,.745,.815); s2=1-st(z,.595,.665); s3=1-st(z,.455,.525); pose(m,'Hips',h); pose(m,nom+'1',(1-h)*(1-s2)); pose(m,nom+'2',(1-h)*s2*(1-s3)); pose(m,nom+'3',(1-h)*s2*s3); pris|=m
    for c in('Left','Right'):
        k=cote==c
        m=(genre=='jambe')&k&~pris; m|=(z>=.765)&(z<.80)&k&(ax>.10)&(ax<.33)&~pris&(y<.06)
        h=st(z,.735,.83); g=1-st(z,.44,.535); f=1-st(z,.095,.165); o=(1-st(y,-.25,-.19))*(z<.12); pose(m,'Hips',h); pose(m,c+'UpperLeg',(1-h)*(1-g)); pose(m,c+'LowerLeg',g*(1-f)); pose(m,c+'Foot',g*f*(1-o)); pose(m,c+'Toes',g*f*o); pris|=m
        a,b=B[c+'LowerArm'][0],B[c+'LowerArm'][1]; d=(b-a)/np.linalg.norm(b-a); e=(X-a)@d
        m=k&~pris&((genre=='bras')|((z<1.185)&(ax>.21+(1.15-z)*.75)&(z>.7))); g=st(e,-.045,.035); pose(m,c+'UpperArm',1-g); pose(m,c+'LowerArm',g); pris|=m
        m=k&~pris&(z>1.165)&(ax>.125); g=st(ax,.125,.185); pose(m,'Chest',1-g); pose(m,c+'Pauldron',g); pris|=m
    m=~pris; tete=st(z,1.365,1.405)*(ax<.13); a=st(z,.86,.93); b=st(z,.97,1.05); pose(m,'Head',tete); pose(m,'Hips',(1-a)*(1-tete)); pose(m,'Spine',a*(1-b)*(1-tete)); pose(m,'Chest',a*b*(1-tete))
    N=list(B); M=np.stack([W[k] for k in N],1); M/=np.maximum(M.sum(1,keepdims=True),1e-9)
    a_=np.array(E); 
    for _ in range(2):
        S_=np.zeros_like(M); c_=np.zeros(n); np.add.at(S_,a_[:,0],M[a_[:,1]]); np.add.at(S_,a_[:,1],M[a_[:,0]]); np.add.at(c_,a_[:,0],1); np.add.at(c_,a_[:,1],1); M=.5*M+.5*np.where(c_[:,None]>0,S_/np.maximum(c_,1)[:,None],M)
    return N,M
