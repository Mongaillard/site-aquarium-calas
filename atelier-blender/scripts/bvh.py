import numpy as np
def rot(ax,d):
    a=np.radians(d); c,s=np.cos(a),np.sin(a); o,z=np.ones_like(a),np.zeros_like(a)
    return np.stack({'X':[o,z,z,z,c,-s,z,s,c],'Y':[c,z,s,z,o,z,-s,z,c],'Z':[c,-s,z,s,c,z,z,z,o]}[ax],-1).reshape(*a.shape,3,3)
def lire(p):
    T=open(p).read().split('\n'); J=[];st=[];i=0;ch=0
    while 'MOTION' not in T[i]:
        w=T[i].split()
        if w and w[0] in('ROOT','JOINT'): J.append(dict(n=w[1],p=st[-1] if st else -1,c=[])); st.append(len(J)-1)
        elif w and w[0]=='End': J.append(dict(n=J[st[-1]]['n']+'_fin',p=st[-1],c=[])); st.append(len(J)-1)
        elif w and w[0]=='OFFSET': J[st[-1]]['o']=np.array(list(map(float,w[1:4])))
        elif w and w[0]=='CHANNELS': k=int(w[1]); J[st[-1]]['c']=[(a,ch+q) for q,a in enumerate(w[2:2+k])]; ch+=k
        elif w and w[0]=='}': st.pop()
        i+=1
    dt=float(T[i+2].split()[-1]); D=np.array([list(map(float,l.split())) for l in T[i+3:] if l.strip()]); F=len(D); G=np.zeros((F,len(J),3,3)); P=np.zeros((F,len(J),3))
    for k,j in enumerate(J):
        R=np.broadcast_to(np.eye(3),(F,3,3)); t=np.broadcast_to(j['o'],(F,3)).copy()
        for a,c in j['c']:
            if a.endswith('rotation'): R=R@rot(a[0],D[:,c])
            else: t[:,'XYZ'.index(a[0])]=D[:,c]
        if j['p']<0: G[:,k]=R; P[:,k]=t
        else: q=j['p']; G[:,k]=G[:,q]@R; P[:,k]=P[:,q]+np.einsum('fij,fj->fi',G[:,q],t)
    # Y haut, face +Z  ->  Z haut, face -Y  : (x,y,z)->(x,-z,y)
    C=np.array([[1,0,0],[0,0,-1],[0,1,0.]]); P=P@C.T; G=C@G@C.T
    return [j['n'] for j in J],[j['p'] for j in J],P,G,dt
