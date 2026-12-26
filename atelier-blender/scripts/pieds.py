import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from perso2 import *
arm,co=construire2(50); X=np.array([v.co for v in co.data.vertices]); nm=[g.name for g in co.vertex_groups]; W=np.zeros((len(X),len(nm)))
for v in co.data.vertices:
    for g in v.groups: W[v.index,g.group]=g.weight
W/=W.sum(1,keepdims=True); r={}
for c,s in(('Left',1),('Right',-1)):
    m=(X[:,2]<.17)&(X[:,0]*s>.1); r[c+'X']=X[m]; r[c+'W']=np.stack([W[m][:,nm.index(c+b)] for b in('LowerLeg','Foot','Toes')],1); print(c,m.sum(),r[c+'W'].sum(1).min())
np.savez(f'{S}/tex/pieds.npz',**r)
