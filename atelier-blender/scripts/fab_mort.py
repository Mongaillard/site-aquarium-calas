# fab_mort.py : la chute du Champion sur le dos (capture CMU 90_18). Le corps ne traverse jamais le sol : on mesure sa vraie surface.
import sys; from mouv import *; import mouv as MO
from perso2 import *; import bpy
n=40; fps=n/1.2; ca=transfert('90_18',27,np.arange(66,196)); o=echant(ca,n,cyc=False,temps=np.linspace(0,ca.n-1,n)); D=o.D; ph=hanches(D['Hips'],o.mh); ph-=ph[0]*[1,1,0]-[0,-.075,0]; ph[:,1]-=.30*np.minimum(1,np.arange(n)/(n*.45))*(np.linalg.norm((ph-ph[0])[:,:2],axis=1)>0)
# au départ, il tient sa garde : la capture prend le relais en un quart de temps
G=np.load(f'{S}/mouvements/mouv_garde.npz')
for t in range(n):
    k=1-st_(t/(n-1),0,.24)
    for b in D: D[b][t]=slp(D[b][t],G['D_'+b][0],k)
    ph[t]=ph[t]*(1-k)+(G['ph'][0])*k
# à la fin, les deux bras retombent à plat : le bouclier face au ciel, l'épée dans l'herbe
P=fk({k:v.copy() for k,v in D.items()},ph)
for c,s in(('Left',1),('Right',-1)):
    C=D['Chest'][-1]; w=C@np.array([s,0,-.55 if s>0 else -.35]); w[2]=0; w=nz(w); w2=nz(w*.75+nz((C@np.array([0,0,-1.]))*[1,1,0])*.65) if s>0 else w
    for t in range(n):
        k=float(st_(t/(n-1),.52,.86))
        if k<=0: continue
        h=max(P[c+'UpperArm'][t][2]-(ph[t][2]-ph[-1][2])*0-.0,0); u=nz(w*.93+np.array([0,0,-.30])); up=np.cross([0,0,-1.],w2) if s>0 else np.cross(w2,[0,0,-1.])
        for b,X in((c+'UpperArm',minrot(dirr(c+'UpperArm'),u)),(c+'LowerArm',main_pour(c,w2,up)),(c+'Hand',main_pour(c,w2,up))): D[b][t]=slp(D[b][t],X,k)
epaulieres(D); [D.pop(k,None) for k in list(D) if k.startswith(('Cape','Tab'))]
# le sol : la vraie surface du corps, image par image
arm,co=construire2(50); [setattr(m,'show_viewport',False) for m in co.modifiers if m.type=='SUBSURF']; N=[g.name for g in co.vertex_groups]; ix={g.index for g in co.vertex_groups if g.name.startswith(('Cape','Tab'))}; ok=np.array([sum(g.weight for g in v.groups if g.group in ix)<.3 for v in co.data.vertices]); ph0=ph.copy()
for t in range(n):
    poser(arm,{k:v[t] for k,v in D.items()},ph[t]); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); e=co.evaluated_get(dg); m=e.to_mesh(); X=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',X); X=X.reshape(-1,3)@np.array(co.matrix_world.to_3x3()).T; z=X[ok[:len(X)] if len(X)==len(ok) else slice(None)][:,2].min(); e.to_mesh_clear(); ph[t,2]-=z-.0
print('sol : corrigé de',(ph-ph0)[:,2].min().round(3),'à',(ph-ph0)[:,2].max().round(3)); ph[:,2]=np.maximum(ph[:,2],lisse(ph[:,2:3],2,False)[:,0])
tissus(D,ph,fps,cyc=False,sol=.022,ss=10); ecrit('mort',D,ph,fps); print('écrit')
