# montures_orques.py : le loup géant et le sanglier de guerre, finis. Le corps de montures_corps.py, cousu au squelette du cheval (mêmes noms
# d'os, mêmes articulations aux membres) : les allures et les gestes à cheval leur vont tels quels. Pelage vrai, yeux, crocs, défenses, griffes ;
# puis leur harnachement, et les trois cavaliers orques.
from orques2 import *; import allures as AL, cheval as CH, cheval_corps as CC, montures_corps as MC, porc as PO, mouvements3 as M3
from harnais import tapis,selle,sangles,coud,voisins,drape,borde,Coupe,Renes,ETRIER,matieres_monture
from cavaliers import monte_; from tenues import _joint; from orques2 import _devant
from math import pi,sin,cos
unit=PO.unit; bosses=PO.bosses; ICI=CC.S; q3=lambda s,z,x=0.:(x,-s,z)
LUPINS={'loup','chacal'}      # ceux dont la tête suit l'encolure comme chez le loup ; les bêtes de fauves.py s'inscrivent dans ces tables
AVANCE={}      # de combien (m) les pattes de devant d'une bête sont plus en avant que celles du cheval
COUT=dict(loup=((1.12,1.36),(1.06,1.26),(.78,.98)),sanglier=((.92,1.22),(.86,1.12),(.66,.90))); QUEUE=dict(loup=lambda u:.034+.040*sin(pi*min(1,u*1.05)))
OREILLE=dict(loup=((.078,-.030,.105),(.112,-.16,.255)),sanglier=((.105,-.02,.110),(.185,-.16,.225)))
def os_monture(nom):
    O=MC.OS[nom]; B=AL_OS(); p=lambda n,x=0:(x,-O[n][0],O[n][1])
    B={k:v for k,v in B.items() if not k.startswith(('cou','crin','tete','oreille'))}
    for a,b,par in(('cou1','cou2','pelvis'),('cou2','cou3','cou1'),('cou3','nuque','cou2')): B[a]=(np.array(p(a)),np.array(p(b)),par)
    B['tete']=(np.array(p('nuque')),np.array(p('nez')),'cou3'); q=['queue%d'%i for i in range(1,6)]
    for i,(a,b) in enumerate(zip(q,q[1:])): B[a]=(np.array(p(a)),np.array(p(b)),'bassin' if i==0 else q[i-1])
    for i in range(3): a=B[f'cou{i+1}'][0]; B[f'crin{i+1}']=(a+P3(0,0,.2),a+P3(0,.02,.02),f'cou{i+1}')
    H=MC.tete_(O); (x,t,e),(x2,t2,e2)=OREILLE[nom]
    for c,k in(('l',1),('r',-1)): B['oreille_'+c]=(np.array(q3(*H(t,e),x*k)),np.array(q3(*H(t2,e2),x2*k)),'tete')
    return {n:(np.array(a,float),np.array(b,float),r) for n,(a,b,r) in B.items()}
AL_OS=AL.os_du_cheval
class SqueletteLoup(AL.Squelette):
    """un loup porte la tête basse, à la hauteur du dos, et la queue un peu décollée : sans quoi, de loin, on voit un cheval"""
    def pose(s,q):
        c=q.get('cou',(0,0,0)); k=1-min(1.,max(0.,sum(c)/40.)); qa=q.get('queue',(0,)*4)      # (déjà penché, il ne s'enfonce pas davantage)
        return super().pose({**q,'cou':(c[0]+17*k,c[1]+7*k,c[2]+3*k),'tete':q.get('tete',0)-22*k,'queue':(qa[0]+9*k,qa[1]+2*k,qa[2]-3*k,qa[3]-5*k)})
def installe(nom):
    """les allures et le harnais parlent désormais de cette monture-là"""
    O=MC.OS[nom]; CC.OS=O; AL.OS=O; c=AL.c_; AL.AV=dict(haut=c(O['omoplate']),epaule=c(O['epaule']),coude=c(O['coude']),genou=c(O['genou']),boulet=c(O['boulet_av']),couronne=c(O['couronne_av']),pince=c(O['pince_av'])); AL.AR=dict(hanche=c(O['hanche']),grasset=c(O['grasset']),jarret=c(O['jarret']),boulet=c(O['boulet_ar']),couronne=c(O['couronne_ar']),pince=c(O['pince_ar']))
    AL.os_du_cheval=lambda:os_monture(nom); AL._cache.clear(); M3.SQ=(SqueletteLoup if nom=='loup' else AL.Squelette)()
# ---- le corps allégé et ses poids par os (perso/<nom>-poids.npz)
def corps_leger(nom,n=36000):
    f=f'{ICI}/perso/{nom}-poids.npz'; src=f'{ICI}/perso/{nom}.npz'
    if not os.path.exists(src) or os.path.getmtime(src)<os.path.getmtime(MC.__file__): import subprocess; subprocess.check_call([sys.executable,MC.__file__,nom])
    if os.path.exists(f) and os.path.getmtime(f)>max(os.path.getmtime(src),os.path.getmtime(AL.__file__)): d=np.load(f); return d['P'].astype(float),d['F'],d['W'].astype(float),[str(x) for x in d['N']]
    d=np.load(src); B=os_monture(nom); sc=bpy.context.scene; me=bpy.data.meshes.new('c'); me.from_pydata(d['P'].tolist(),[],d['F'].tolist()); o=bpy.data.objects.new('c',me); sc.collection.objects.link(o); m=o.modifiers.new('d','DECIMATE'); m.ratio=n/len(d['F']); m.use_symmetry=True; m.symmetry_axis='X'
    dg=bpy.context.evaluated_depsgraph_get(); m2=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=m2; ad=bpy.data.armatures.new('a'); arm=bpy.data.objects.new('a',ad); sc.collection.objects.link(arm); bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active=arm; bpy.ops.object.mode_set(mode='EDIT'); N=[b for b in CH.G_ordre(B) if not(b=='Root' or b.startswith(('crin','oreille','sabot')) or b in('queue2','queue3','queue4'))]
    for b in N: e=ad.edit_bones.new(b); e.head,e.tail=V(B[b][0]),V(B[b][1])
    bpy.ops.object.mode_set(mode='OBJECT'); o.select_set(True); arm.select_set(True); bpy.context.view_layer.objects.active=arm; bpy.ops.object.parent_set(type='ARMATURE_AUTO'); P=np.array([v.co for v in m2.vertices]); F=np.array([tuple(p.vertices) for p in m2.polygons]); W=np.zeros((len(P),len(N))); g=[N.index(x.name) for x in o.vertex_groups]
    for i,v in enumerate(m2.vertices):
        for q in v.groups: W[i,g[q.group]]=q.weight
    vide_=W.sum(1)<1e-6; print('poids : sommets orphelins',int(vide_.sum()))
    if vide_.any(): from scipy.spatial import cKDTree; W[vide_]=W[~vide_][cKDTree(P[~vide_]).query(P[vide_])[1]]
    for c,k in(('l',1),('r',-1)): W[np.ix_(P[:,0]*k<-.02,[i for i,x in enumerate(N) if x.endswith('_'+c)])]=0
    from scipy.sparse import coo_matrix,diags; e=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]); A=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(P),)*2).tocsr(); A=((A+A.T)>0).astype(float); A=diags(1/np.asarray(A.sum(1)).ravel())@A
    K=COUT[nom]
    for b,(z0,z1) in zip(('cuisse','bras'),K): h=[i for i,x in enumerate(N) if x.startswith(b)]; W[:,h]*=(1-st(P[:,2],z0,z1))[:,None]
    W/=np.maximum(W.sum(1,keepdims=True),1e-9); tr=st(P[:,2],*K[2])[:,None]
    for i in range(70): f_=.6 if i<8 else .6*tr; W=W*(1-f_)+(A@W)*f_
    # l'encolure plie de partout, du garrot à la mâchoire ; la tête est d'une pièce
    s,z=-P[:,1],P[:,2]; O=MC.OS[nom]; a_=np.array(O['cou1']); ax=np.array(O['nuque'])-a_; lc=np.linalg.norm(ax); ax/=lc; q=((s-a_[0])*ax[0]+(z-a_[1])*ax[1])/lc; r=((s-a_[0])*ax[1]-(z-a_[1])*ax[0])/lc; q=q+(.55 if nom in LUPINS else .10)*r*(1-st(q,.5,1.)); c=[np.ones(len(P)),st(q,-.10,.45),st(q,.25,.80),st(q,.60,1.05),st(q,.88,1.18),np.zeros(len(P))]
    if nom in LUPINS: u=tete_u(nom,P)[0]; c[4]=np.maximum(c[4],st(u,.02,.16)*st(s,.95,1.05))
    for i in(3,2,1): c[i]=np.maximum(c[i],c[i+1])
    jb=[i for i,x in enumerate(N) if x.startswith(('omoplate','bras'))]; dv=AVANCE.get(nom,0.); W[:,jb]*=(1-st(s-dv,.62,.80))[:,None]; ch=[N.index(x) for x in('pelvis','cou1','cou2','cou3','tete')]; reste=np.maximum(1-W[:,[i for i in range(len(N)) if i not in ch]].sum(1),0); av=st(s-dv*.6,.26,.42)
    for i,k in enumerate(ch): W[:,k]=W[:,k]*(1-av)+reste*(c[i]-c[i+1])*av
    W=np.maximum(W,0); W/=W.sum(1,keepdims=True); bpy.data.objects.remove(o); bpy.data.objects.remove(arm); np.savez_compressed(f,P=P.astype('f4'),F=F.astype('i4'),W=W.astype('f4'),N=np.array(N)); return P,F,W,N
def tete_u(nom,P):
    O=MC.OS[nom]; a,b=np.array(O['nuque']),np.array(O['nez']); L_=np.linalg.norm(b-a); d=(b-a)/L_; m=np.array([-d[1],d[0]]); s,z=-P[:,1],P[:,2]; return ((s-a[0])*d[0]+(z-a[1])*d[1])/L_,(s-a[0])*m[0]+(z-a[1])*m[1],d
def est_tete(nom,P): u,w,d=tete_u(nom,P); return st(u,-.02,.20)*((-P[:,1])>.80)
# ---- la peau et le poil
def robe(nom,P,n):
    """point par point : la peau, et le poil qui y pousse"""
    x,s,z=P[:,0],-P[:,1],P[:,2]; u,w,_=tete_u(nom,P); te=est_tete(nom,P); nz=n[:,2]; g=bosses(P,7)*.5+bosses(P,17,3.)*.35; k1=len(P)
    def mel(A,k,c): k=np.clip(k,0,1)[:,None]; A[:]=A*(1-k)+np.array(c)*k
    if nom=='loup':
        C=np.tile(np.array((.055,.045,.038)),(k1,1)); S_=np.tile(np.array((.300,.268,.232)),(k1,1)); H=MC.tete_(MC.LOUP)
        mel(S_,st(g,-.25,.45)*.55,(.370,.300,.225)); dos=st(nz+.35*g,.42,.92)*st(z,1.22,1.42)*(1-te); mel(S_,dos*.88,(.060,.054,.050)); mel(S_,st(s,.30,.42)*(1-st(s,.52,.66))*(1-te)*st(z+.10*g,1.16,1.40)*.55,(.075,.066,.060)); mel(S_,st(s,.60,.76)*(1-te)*st(nz+.25*g,-.35,.55)*.45,(.420,.375,.320))       # le manteau noir du dos et du garrot
        cl=np.maximum.reduce([st(-nz+.3*g,.15,.75)*(z>.70),(1-st(z+.06*g,.62,.98))*.85,st(-n[:,1],.35,.85)*0+st(s,.60,.80)*(1-st(z,1.02,1.24))*(1-te)*.8]); mel(S_,cl*.92,(.620,.545,.440))                             # le ventre, les pattes, le poitrail
        mel(S_,(1-st(z+.05*g,.05,.16))*.35,(.330,.275,.215))
        mel(S_,te*st(u,.02,.22)*.75,(.330,.285,.235)); mel(S_,te*st(w,.035,.075)*st(u,.06,.24)*(1-st(u,.74,.9))*.72,(.110,.094,.082)); mel(S_,te*st(-w,.000,.040)*st(u,.06,.20)*.92,(.700,.625,.520))                    # le front sombre, les joues claires
        oe=np.exp(-(((u-.345)/.060)**2+((w-.020)/.022)**2))*(np.abs(x)>.05)*te; mel(S_,oe*1.1,(.018,.014,.012)); mel(C,oe*1.2,(.010,.008,.007)); mel(S_,np.exp(-(((u-.31)/.05)**2+((w-.078)/.018)**2))*te*.8,(.36,.30,.22))
        # la truffe, les babines, la gueule
        mel(C,te*st(u,.915,.945)*st(w,-.012,.004),(.010,.009,.010)); li=te*st(u,.30,.40)*np.exp(-((w+.052)/.016)**2); mel(C,li,(.014,.010,.010)); mel(S_,li*.7,(.03,.025,.022))
        gu=te*st(u,.37,.43)*(((w<-.052)&(nz<-.10)&(w>-.115)&(np.abs(x)<.080))|((w<-.085)&(nz>.20)&(np.abs(x)<.066))); mel(C,gu*1.,(.260,.050,.050)); return C,S_,gu
    C=np.tile(np.array((.040,.031,.026)),(k1,1)); S_=np.tile(np.array((.125,.085,.056)),(k1,1)); mel(S_,st(g,-.2,.5)*.65,(.205,.142,.092)); mel(S_,st(nz+.3*g,.30,.85)*st(z,1.2,1.4)*(1-te)*.80,(.030,.023,.019)); mel(S_,st(-nz,.2,.8)*.5,(.19,.14,.095))
    mel(S_,(1-st(z+.06*g,.36,.66))*.8,(.022,.018,.016)); mel(S_,te*st(u,.05,.30)*.55,(.150,.112,.080)); mel(S_,te*np.exp(-((w+.060)/.050)**2)*st(u,.25,.4)*(1-st(u,.70,.80))*.75,(.270,.225,.170)); mel(S_,st(bosses(P,11,9.),.05,.4)*te*.45,(.210,.175,.135))      # la moustache claire, le poil grisonnant
    mel(C,te*st(u,.80,.95),(.115,.070,.058)); mel(C,te*st(u,.955,.98),(.090,.052,.045)); oe=np.exp(-(((u-.345)/.050)**2+((w-.030)/.022)**2))*(np.abs(x)>.06)*te; mel(S_,oe,(.016,.012,.010)); mel(C,oe,(.014,.010,.009))
    q=MC.tete_(MC.SANGLIER)(1.0,.030); [mel(C,np.exp(-(((np.abs(x)-.029)/.014)**2+((s-q[0])/.036)**2+((z-q[1])/.020)**2)**1.5)*te*1.3,(.012,.007,.006))]
    bo=te*np.exp(-((w+.072)/.012)**2)*st(u,.48,.52); mel(C,bo,(.10,.030,.028)); boue=(1-st(z+.12*g,.16,.42)); mel(C,boue*.6,(.075,.050,.034)); mel(S_,boue*.55,(.085,.060,.040)); return C,S_,bo*.7
def regle(nom,gu):
    """la densité, la longueur, le sens et le relèvement du poil"""
    from scipy.spatial import cKDTree; ar,va=gu; loup=nom=='loup'
    def f(P,n):
        x,s,z=P[:,0],-P[:,1],P[:,2]; u,w,d=tete_u(nom,P); te=est_tete(nom,P); un=np.ones(len(P)); o=0*un; ja=(1-st(z,.66,.96)) if loup else (1-st(z,.48,.74)); nu=va[ar.query(P)[1]]; ec=st(n[:,2],.35,.85)*(1-te)
        if loup:
            cou=st(s,.36,.66)*(1-te)*st(z,.92,1.10); lo=.052+.012*ec; lo=lo*(1-ja)+.028*ja; lo=lo+cou*(.062+.040*st(-n[:,1],-.2,.6)); cu=st(-s,.34,.58)*st(z,.66,.92); lo=lo+.040*cu*(1-ja*.4); lo=lo+.030*st(n[:,1],.25,.8)*ja*st(z,.30,.50); jo=te*st(-u,-.26,-.06)*st(-w,-.06,.05); lo=lo*(1-te)+(.022-.011*st(u,.26,.60))*te+.040*jo; de=30000*(1+.8*te)*(1+.4*ja)*(1-.25*cou)
            de=de*(1-te*st(u,.905,.935)*st(w,-.030,-.010))*(1-np.clip(nu*1.4,0,1)); de[z<.030]*=.1; re=.32+.18*cou+.10*cu-.17*te-.06*ja
        else:
            cr=st(n[:,2],.55,.95)*(1-st(np.abs(x),.06,.12))*st(s,-.45,.10); cou=st(s,.30,.55)*(1-te); lo=.040+.016*ec; lo=lo*(1-ja)+.020*ja-.010*(1-st(z,.10,.24)); lo=lo+.018*cou+cr*(.050+.055*st(s,.15,.50))*(1-te*.6); lo=lo*(1-te)+(.030-.018*st(u,.30,.70))*te+cr*.040*te; de=24000*(1+.6*te)*(1+.3*ja)*(1-te*st(u,.80,.90))*(1-np.clip(nu*1.4,0,1))*(1+1.2*cr); de[z<.085]*=.1; re=.34+.75*cr-.10*te
        se=np.stack([o,un,-.34-.42*np.abs(n[:,0])],1); jb=np.stack([o,un*.22,-un],1); av=np.stack([np.sign(x)*.10,un*.30,-un],1); t_=np.stack([np.sign(x)*.14,-d[0]*un,d[1]*un],1); cv=st(-n[:,1],.25,.8)*(1-te)*(1-ja)
        for k,v in((ja,jb),(cv,av),(te,t_)): se=se*(1-k[:,None])+v*k[:,None]
        return de,lo,unit(se),re
    return f
def peau_bete(nom):
    m,t,p=nt('peau-'+nom); a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='robe'; k=a.outputs['Color']; n1,n2=bruitr(t,18,4),bruitr(t,80,3); k=mixc(t,plage(t,n1,.30,.70,.0,1.),mixc(t,1.0,k,(.74,.72,.72),'MULTIPLY'),mixc(t,1.0,k,(1.18,1.16,1.14),'MULTIPLY')); L(t,creuse(t,k,.05,.7,(.01,.007,.006)),p.inputs['Base Color']); L(t,plage(t,n2,.3,.7,.50,.30),p.inputs['Roughness']); relief(t,p,(n1,.25,.008),(n2,.35,.0035)); return m
def feuille(L_,l,creux,mat,base=.50,pointe=1.6,n=14,m=9,epais=.008,courbe=0.):
    vs=[]
    for i in range(n):
        t=i/(n-1); w=l*(base+(1-base)*sin(pi*min(1,t*1.15+.02))**.9)*(1-t**pointe)**.75+.0015
        for j in range(m): h=j/(m-1)*2-1; vs.append((h*w,-courbe*t*t+creux*(1-t*.75)*(1-h*h)-.002,L_*t))
    o=objet('oreille',vs,[(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j) for i in range(n-1) for j in range(m-1)],mat); s=o.modifiers.new('e','SOLIDIFY'); s.thickness=epais; s.offset=0; return maille(o)
def dresse(o,p,axe,face):
    z=V(axe).normalized(); y=-V(face); y=(y-z*y.dot(z)).normalized(); x=y.cross(z); o.data.transform(M(((x[0],y[0],z[0],p[0]),(x[1],y[1],z[1],p[1]),(x[2],y[2],z[2],p[2]),(0,0,0,1)))); return o
def onglons(x,s,mat,t=1.,gros=1.):
    O=[]
    for e in(-1,1):
        n=16; pr=[(.0,1.0,1.0,.0),(.012,1.02,1.02,-.001),(.045*t,.98,.90,-.007*t),(.080*t,1.0,.80,-.012*t),(.112*t,1.0,.68,-.016*t),(.128*t,.70,.45,-.018*t)]; k=n; vs=[]
        for z,rl,rs,dx in pr: vs+=[(x+e*(.0150*gros+.002)+cos(a)*.0160*gros*rl,-(s-.050*t+dx+sin(a)*(.056 if sin(a)>0 else .040)*t*rs*(1. if sin(a)<=0 else 1.-.22*abs(cos(a)))),z) for a in np.linspace(0,2*pi,n+1)[:-1]]
        fs=[(i*k+j,(i+1)*k+j,(i+1)*k+(j+1)%k,i*k+(j+1)%k) for i in range(len(pr)-1) for j in range(k)]+[tuple(range(k)),tuple(range((len(pr)-1)*k,len(pr)*k))[::-1]]; O.append(objet('onglon',vs,fs,mat))
    return O
def yeux_(H,h,d,n,t,e,r,iris,pupille,pau,creux=.42):
    O=[]
    for k in(1,-1):
        s,z=h(t,e); q=H['bv'].ray_cast(V((.5*k,-s,z)),V((-k,0,0)))[0]; ce=q+V((-k*r*creux,0,0)); O.append(lie(boule_('oeil',tuple(ce),r,iris,(.92,1.12,.98),3),H['arm'],'tete')); av=unit(np.array([k*1.,-.62,.10])); O.append(lie(boule_('pupille',tuple(np.array(ce)+av*r*.66),r*.46,pupille,(1,1,1.1),2),H['arm'],'tete'))
        for h0,rr in((.62,.30),(-.70,.22)): pts=[tuple(ce+V((k*(r*.95-.30*abs(u)*r*1.4),-(d[0]*u*r*1.55),d[1]*u*r*1.55))+V((0,-n[0]*h0*r*(1-u*u),n[1]*h0*r*(1-u*u)))) for u in np.linspace(-1,1,9)]; O.append(lie(maille(tube('paupiere',pts,r*rr,pau,res=2)),H['arm'],'tete'))
    return O
def queue_(nom,mat):
    """la queue : un fuseau de peau que le poil couvrira"""
    O=MC.OS[nom]; Q=np.array([(O[f'queue{i}'][0],O[f'queue{i}'][1]) for i in range(1,6)]); m=22; f=np.linspace(0,4,m); C=np.stack([np.interp(f,range(5),Q[:,i]) for i in(0,1)],1)
    for _ in range(3): C[1:-1]=(C[:-2]+2*C[1:-1]+C[2:])/4
    r=QUEUE.get(nom,lambda u:.020*(1-.55*u)); K=12; vs=[]; tg=np.gradient(C,axis=0); tg/=np.linalg.norm(tg,axis=1,keepdims=True)
    for i,(c,t) in enumerate(zip(C,tg)):
        nn=np.array([-t[1],t[0]]); rr=r(i/(m-1))*(.35 if i==m-1 else 1); vs+=[(rr*cos(a),-(c[0]+nn[0]*rr*sin(a)),c[1]+nn[1]*rr*sin(a)) for a in np.linspace(0,2*pi,K+1)[:-1]]
    fs=[(i*K+j,i*K+(j+1)%K,(i+1)*K+(j+1)%K,(i+1)*K+j) for i in range(m-1) for j in range(K)]+[tuple(range((m-1)*K,m*K))]; V_=np.array(vs); ce=V_.reshape(m,K,3).mean(1); f0=fs[0]; nf=np.cross(V_[f0[1]]-V_[f0[0]],V_[f0[2]]-V_[f0[0]])
    if nf@(V_[f0[0]]-ce[0])<0: fs=[q[::-1] for q in fs]
    o=objet('queue',vs,fs,mat)
    for i in range(4): o.vertex_groups.new(name=f'queue{i+1}')
    for i in range(m):
        q=min(3.999,f[i]); j=int(q); e=q-j; w={j:1.}
        if e>.6 and j<3: w={j:1.6-e,j+1:e-.6}
        [o.vertex_groups[f'queue{a+1}'].add(list(range(i*K,(i+1)*K)),b,'REPLACE') for a,b in w.items()]
    o.data.attributes.new('repos','FLOAT_VECTOR','POINT').data.foreach_set('vector',V_.astype('f4').ravel()); return o,V_,fs
def cousu_(o,arm): m=o.modifiers.new('os','ARMATURE'); m.object=arm; return o
def peint(o,C): a=o.data.color_attributes.new('robe','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[C,np.ones(len(C))].astype('f4').ravel()); return o
def monture(nom,X,dru=1.):
    installe(nom); P,F,W,N=corps_leger(nom); B=os_monture(nom); H=dict(P=P.copy(),W=W,N=N,B={n:[a.copy(),b.copy(),p] for n,(a,b,p) in B.items()},Ft=F,F=[('body',tuple(map(int,f))) for f in F],I={'body':np.arange(len(P))}); arm=squelette(H); arm.name='squelette-'+nom; O=[]; loup=nom=='loup'
    m=peau_bete(nom); o=peau(H,'robe',lambda C,D:np.ones(len(C),bool),m,0,0); o.modifiers['os'].use_deform_preserve_volume=False; nn=np.zeros_like(P); a,b,c=(P[F[:,i]] for i in range(3)); g=np.cross(b-a,c-a); [np.add.at(nn,F[:,i],g) for i in range(3)]; nn=unit(nn); C,S_,gu=robe(nom,P,nn); peint(o,C); sm=o.modifiers.new('lisse','CORRECTIVE_SMOOTH'); sm.factor=.5; sm.iterations=6; sm.rest_source='ORCO'; O.append(o); H['robe']=o
    from mathutils.bvhtree import BVHTree; from scipy.spatial import cKDTree; bv=BVHTree.FromPolygons([V(p) for p in P],[list(map(int,f)) for f in F]); H['bv']=bv; H['arm']=arm; OO=MC.OS[nom]; h=MC.tete_(OO); _,_,d=tete_u(nom,P[:1]); n=np.array([-d[1],d[0]]); H['tete']=h; T=lambda x,t,e:P3(*q3(*h(t,e),x)); dt=lambda x,a,b:np.array([x,-(d[0]*a+n[0]*b),d[1]*a+n[1]*b])      # un point, un sens dans le repère de la tête
    noir=m_uni('pupille-m',(.004,.003,.003),.08,0,.5); pau=m_uni('paupiere-m',(.016,.012,.011),.45); corne=cuir_('corne-m',(.040,.030,.024),.40,.5,.5); regl=[(o,P,[tuple(f) for f in F],S_,regle(nom,(cKDTree(P),gu)))]; tri=lambda q:(np.array([v.co for v in q.data.vertices]),[tuple(f.vertices) for f in q.data.polygons])
    O+=yeux_(H,h,d,n,.345,.024 if loup else .034,.0215 if loup else .0185,m_uni('iris-loup',(.85,.27,.018),.10,0,.55) if loup else m_uni('iris-sanglier',(.42,.075,.020),.12,0,.25),noir,pau,.40)
    (x0,t0,e0),_=OREILLE[nom]
    for c,k in(('l',1),('r',-1)):
        p0=T(x0*k,t0,e0); ax=np.array([k*.34,.30,.90]) if loup else np.array([k*.62,.42,.62]); fa=np.array([k*.50,-.85,.05]) if loup else np.array([k*.70,-.70,.0]); lo,la=(.205,.066) if loup else (.185,.066); ax=unit(ax); fa=unit(fa-ax*(fa@ax))
        a1=lie(peint(dresse(feuille(lo,la,.040,m,.62,1.7),p0-ax*.030,ax,fa),np.tile((.045,.036,.031),(126*2,1)) if 0 else np.zeros((0,3))) if 0 else dresse(feuille(lo,la,.040,m,.62,1.7),p0-ax*.030,ax,fa),arm,'oreille_'+c); q,f_=tri(a1); peint(a1,np.tile(np.array((.050,.036,.032)),(len(q),1))); O.append(a1); ce=p0+ax*lo*.4
        def rg(P_,n_,p0=p0,ax=ax,fa=fa,lo=lo):
            t=np.clip((P_-p0)@ax/lo,0,1); ded=(n_@fa)>.25; return np.where(ded,16000.,60000.),np.where(ded,.034,.018)*(1.1-.5*t),unit(np.tile(ax,(len(P_),1))+(P_-(p0+ax*(((P_-p0)@ax)[:,None])))*(-2. if 0 else 1.5)),np.where(ded,.55,.24)
        regl.append((a1,q,f_,np.tile(np.array((.160,.135,.112) if loup else (.040,.030,.024)),(len(q),1)),rg))
    qo,Q,fq=queue_(nom,m); cousu_(qo,arm); peint(qo,np.tile(np.array((.045,.037,.032)),(len(Q),1))); O.append(qo); q1=np.array(q3(*OO['queue1'])); lq=OO['queue1'][1]-OO['queue5'][1]; uq=np.clip((q1[2]-Q[:,2])/lq,0,1)
    if loup:
        Sq=np.tile(np.array((.330,.290,.245)),(len(Q),1)); k=st(uq,.72,.92)[:,None]; Sq=Sq*(1-k)+np.array((.028,.024,.022))*k; k=(st(Q[:,1]-(-np.interp(Q[:,2],[OO[f'queue{i}'][1] for i in(5,4,3,2,1)],[OO[f'queue{i}'][0] for i in(5,4,3,2,1)])),-.0,.03)*.60)[:,None]; Sq=Sq*(1-k)+np.array((.085,.075,.068))*k
        regl.append((qo,Q,fq,Sq,lambda P_,n_:(np.full(len(P_),42000.),.078+.062*np.sin(pi*np.clip((q1[2]-P_[:,2])/lq*1.0+.12,0,1)),unit(np.array([0,.20,-1.])+n_*.35),np.full(len(P_),.62))))
    else: regl.append((qo,Q,fq,np.tile(np.array((.030,.023,.019)),(len(Q),1)),lambda P_,n_:(np.full(len(P_),26000.),.020+.090*st((q1[2]-P_[:,2])/lq,.72,.95),np.tile(unit(np.array([0,.10,-1.])),(len(P_),1)),np.full(len(P_),.25))))
    cr=lambda p,d_,l,r,mt,co=.0,ob='tete':O.append(lie(pointe(p,d_,l,r,mt,co),arm,ob)); os_=ivoire_('croc',(.78,.70,.54)); O_=MC.OS[nom]
    if loup:
        for k in(1,-1):
            pt=lambda t,e,x:T(k*x,t,e)
            cr(pt(.900,-.040,.036),dt(k*.06,-.10,-1),.066,.0125,os_,.10); cr(pt(.840,-.158,.034),dt(k*.10,.16,1),.058,.0115,os_,-.10)      # les crocs
            for t,l,x in((.800,.020,.044),(.740,.024,.050),(.670,.030,.056),(.590,.034,.062),(.520,.026,.066)): cr(pt(t,-.046,x),dt(0,-.10,-1),l,.0085,os_)
            for t,l,x in((.780,.018,.036),(.700,.022,.042),(.620,.026,.047),(.540,.026,.052)): cr(pt(t,-.135-.0*t,x),dt(0,-.05,1),l,.0080,os_)
            for i in range(3): cr(pt(.955-.004*i,-.040,.008+.010*i),dt(0,.05,-1),.017,.0050,os_)
            for i in range(2): cr(pt(.880,-.150,.007+.011*i),dt(0,.05,1),.015,.0050,os_)
        lg=m_uni('langue',(.42,.070,.070),.28,0,.4); L0=[T(0,t,e) for t,e in((.34,-.090),(.50,-.112),(.66,-.128),(.80,-.140),(.90,-.146),(.955,-.170))]; g=[]
        for i,p in enumerate(L0): w=(.030,.036,.036,.034,.030,.016)[i]; g.append([p+P3(x*w,0,-.010*(1-abs(x))) for x in np.linspace(-1,1,7)])
        la_=grille('langue',g,lg); mm=la_.modifiers.new('e','SOLIDIFY'); mm.thickness=.012; mm.offset=0; su=la_.modifiers.new('s','SUBSURF'); su.levels=su.render_levels=1; O.append(lie(maille(la_),arm,'tete'))
        for c,k in(('l',1),('r',-1)):
            for g_,x,s,gr in(('av',AL.XAV,.580,1.14),('ar',AL.XAR,-.570,1.10)):
                for e,ds in((-.054,-.030),(-.019,.006),(.019,.006),(.054,-.030)): cr(P3(x*k+e*gr*(k if 0 else 1),-(s+ds+.044),.030),(0,-1,-.38),.052,.0105,corne,-.25,f'sabot_{g_}_{c}')
    else:
        for k in(1,-1):   # les défenses : celles du bas sortent, s'écartent et remontent ; celles du haut les aiguisent
            D=[(.660,-.085,.040),(.715,-.072,.074),(.752,-.036,.104),(.752,.026,.122),(.712,.088,.116)]; O.append(lie(maille(tube('defense',[tuple(T(k*x,t,e)) for t,e,x in D],lambda u:.0205*(1.04-.98*u**1.6),os_,res=5)),arm,'tete'))
            D=[(.610,-.050,.056),(.640,-.046,.088),(.645,-.016,.108),(.622,.018,.110)]; O.append(lie(maille(tube('defense',[tuple(T(k*x,t,e)) for t,e,x in D],lambda u:.0165*(1.04-.90*u**1.6),os_,res=4)),arm,'tete'))
        for c,k in(('l',1),('r',-1)):
            for g_,x,s in(('av',AL.XAV,O_['pince_av'][0]),('ar',AL.XAR,O_['pince_ar'][0])): O+=[lie(q,arm,f'sabot_{g_}_{c}') for q in onglons(x*k,s+.012,corne,1.16,2.15)]
    if dru: H['soies']=PO.Soies(regl,PO.matiere_soies(),dru=dru*float(os.environ.get('DRU','1'))); H['soies'].gros(float(os.environ.get('BRIN','.0014'))); O.append(H['soies'].ob); print('poils :',H['soies'].n)
    H['O']=O; H['sq']=M3.SQ; return H
# ---- le harnachement
def licol(H,X,nom,cuir=None,metal=None):
    """une muserolle, une têtière, les anneaux où s'attachent les rênes"""
    cuir=cuir or X.cuirn; metal=metal or X.ferbrut; h=H['tete']; arm=H['arm']; O=[]; _,_,d=tete_u(nom,H['P'][:1]); loup=nom=='loup'; te=lambda C:(-C[:,1]>.86); u=lambda C:tete_u(nom,C)[0]
    t1,t2=(.52,.10) if loup else (.50,.12); b=lambda n_,p,nn,l,q,dec:O.append(bande(H,n_,(0,-p[0],p[1]),(0,-nn[0],nn[1]),l,cuir,dec,q,groupes=('body',),epais=.008))
    haut=(lambda C:tete_u(nom,C)[1]>-.085) if loup else (lambda C:np.ones(len(C),bool)); b('muserolle',h(t1,0),d,.030,lambda C,D:te(C)&(u(C)>t1-.15)&(u(C)<t1+.15)&haut(C),.012); H['mors']={}
    for k in(1,-1):
        s,z=h(t1,-.030); q=H['bv'].ray_cast(V((.5*k,-s,z)),V((-k,0,0)))[0]; x=q.x+k*.020; O.append(lie(maille(tube('anneau',[(x,-s+.026*cos(a),z-.006+.026*sin(a)) for a in np.linspace(0,2*pi,15)[:-1]],.0062,metal,ferme=True,res=2)),arm,'tete')); H['mors'][k]=np.array([x,-s,z-.028])
        # le montant : de l'anneau à la nuque, posé sur la joue
        pts=[]
        for t in np.linspace(0,1,9): tt,ee=t1+(t2-.02-t1)*t,-.030+(.030 if loup else .060)*t; s2,z2=h(tt,ee); r=H['bv'].ray_cast(V((.5*k,-s2,z2)),V((-k,0,0)))[0]; pts.append((r.x+k*.016,-s2,z2))
        O.append(lie(maille(tube('montant',pts,.0115,cuir,res=2)),arm,'tete'))
    return O
def collier_clous(H,X,nom,s0,z0,pente,r=.0,n=11,larg=.075,l=.085):
    """un collier de cuir épais, hérissé de pointes de fer"""
    nn=np.array(pente,float); nn/=np.linalg.norm(nn); q=lambda C,D:(np.abs((-C[:,1]-s0)*nn[0]+(C[:,2]-z0)*nn[1])<.10); O=[bande(H,'collier',(0,-s0,z0),(0,-nn[0],nn[1]),larg,X.cuirn,.050,q,groupes=('body',),epais=.018)]; tg=np.array([-nn[1],nn[0]])
    for a in np.linspace(0,2*pi,n+1)[:-1]:
        dv=V((sin(a),-tg[0]*cos(a),tg[1]*cos(a))); h=H['bv'].ray_cast(V((0,-s0,z0))+dv*1.2,-dv)
        if h[0] is None: continue
        p=h[0]+dv*.058; O.append(coud(H,pointe(tuple(p),tuple(dv),l,.019,X.fil)))
    return O
def frange_(H,X,s0,s1,long_,mat,dents=5,d=.020,nom='pan'):
    """un drap jeté sur le dos, au bord déchiré en pointes"""
    k=H.setdefault('coupe',Coupe(H)); R=random.Random(8); n,m=30,41; g=[]; bord=[R.uniform(.80,1.0) for _ in range(dents*4+2)]
    for i in range(n):
        u=i/(n-1); s=s0+(s1-s0)*u; e=u*dents*2; de=.80+.20*abs((e%2)-1)**.8*1.0; j=int(e*2); de*=bord[j]*.5+.5; l=[]
        for j in range(m): v=2*j/(m-1)-1; b=abs(v); l.append(k.point(s,v*long_*(1-(1-de)*b**3),d+.010*b**3*(1+sin(u*21+3*np.sign(v)))+.008*b**4))
        g.append(l)
    return [drape(H,nom,g,mat,voisins(H),.010)]
def peau_jetee(H,X,s0,s1,long_,poil,n=2600,l=.060,d=.030):
    """une toison sous la selle : le cuir et ses mèches"""
    o=frange_(H,X,s0,s1,long_,poil,3,d,'toison')[0]; me=o.data; return [o,meches_sur(H,o,n,poil,l)]
def meches_sur(H,o,n,mat,l,r=.0085,graine=6):
    dg=bpy.context.evaluated_depsgraph_get(); Q=np.array([v.co for v in o.data.vertices]); F=[tuple(p.vertices) for p in o.data.polygons]; Nf=np.array([p.normal for p in o.data.polygons]); C=Q[[f[0] for f in F]]; ex=(Nf*(C*np.array([1,0,1])-np.array([0,0,1.1]))).sum(1); Nf=Nf if (ex>0).any() else -Nf; ex=ex>0 if (ex>0).any() else ex<0; ar=np.array([p.area for p in o.data.polygons])*ex; R=np.random.default_rng(graine); fin=5 if os.environ.get('PORTRAIT') else 1; n*=fin; ix=R.choice(len(F),n,p=ar/ar.sum()); f=voisins(H); pts=[];di=[]
    for j in ix: w=R.dirichlet(np.ones(len(F[j]))); pts.append((Q[list(F[j])]*w[:,None]).sum(0)); g_=np.array([np.sign(C[j][0])*.35,.55,-.75]); g_=g_-Nf[j]*(g_@Nf[j]); di.append(Nf[j]*.42+g_/np.linalg.norm(g_)*.62+R.normal(0,.12,3))
    T_=[]
    for p,d_ in zip(pts,di):
        d_=d_/np.linalg.norm(d_); ll=l*R.uniform(.7,1.3); q=[p]
        for _ in range(5): d_=d_+np.array([0,0,-.07]); d_/=np.linalg.norm(d_); p=p+d_*ll/5; q.append(p)
        T_.append(q)
    W_=[{b:w for b,w in f(q[0]).items() if w>.05} for q in T_]; it=iter([w for w in W_ for _ in range(6)]); return CH.fuseaux('toison',T_,mat,r/fin**.5,lambda p,u:next(it),H['arm'],K=4,graine=graine)
def pend(H,X,o,s,k,z,dec=.03):
    """un objet accroché au flanc"""
    h=H['bv'].ray_cast(V((.8*k,-s,z)),V((-k,0,0))); p=h[0]+V((k*dec,0,0)); pose_(o,M.Translation(p)@M.Rotation(k*pi/2,4,'Z')); return coud(H,o)
def _un(L_): return _joint('sac',L_)
def harnache_loup(H,X,lourd=False):
    O=peau_jetee(H,X,-.36,.42,.40,X.fourrure,3400)+frange_(H,X,-.50,.38,.92,X.teint,4,.024)+selle(H,X,X.cuirn,X.ferbrut,haut=.50,siege=X.peaubete,dec=.044)+sangles(H,X,X.cuirn,X.fil)+licol(H,X,'loup')+collier_clous(H,X,'loup',.80,1.53,(.68,.73),n=12)
    for k in(1,-1): O.append(pend(H,X,_un(crane_(X,1.15)),.52,k,1.28,.055))
    return O
def harnache_sanglier(H,X):
    O=peau_jetee(H,X,-.38,.42,.46,X.fourrure,3600)+frange_(H,X,-.52,.40,1.02,X.teint,5,.024)+selle(H,X,X.cuirn,X.ferbrut,haut=.60,siege=X.peaubete,dec=.046)+sangles(H,X,X.cuirn,X.fil)+licol(H,X,'sanglier')
    h=H['tete']; arm=H['arm']; g=[]   # le frontal de fer : une plaque sur le chanfrein, une pointe au milieu
    for t in np.linspace(.04,.70,12):
        w=.105*(1-.55*st(t,.10,.70)); l=[]
        for a in np.linspace(-1,1,11): s,z=h(t,.35); q=H['bv'].ray_cast(V((a*w,-s,z)),V((0,(h(t,0)[0]-s)*-1,h(t,0)[1]-z)).normalized())[0]; _,_,d=tete_u('sanglier',H['P'][:1]); l.append(q+V((0,d[1]*.016,d[0]*.016)))
        g.append(l)
    f=grille('frontal',[[tuple(p) for p in l] for l in g],X.ferbrut); m=f.modifiers.new('e','SOLIDIFY'); m.thickness=.014; m.offset=1; O.append(lie(maille(f),arm,'tete')); _,_,d=tete_u('sanglier',H['P'][:1]); up=np.array([0,d[1],d[0]]); 
    for t,l in((.12,.16),(.27,.12),(.42,.085)): s,z=h(t,.4); q=H['bv'].ray_cast(V((0,-s,z)),V((0,-d[1],-d[0])))[0]; O.append(lie(pointe(tuple(np.array(q)+up*.014),tuple(up*1.+np.array([0,-d[0],d[1]])*.25),l,.030-.004*t,X.fil,-.15),arm,'tete'))
    [O.append(lie(boule_('rivet',tuple(np.array(g[i][j])+up*.012),.0105,X.fil,(1,1,.8),1),arm,'tete')) for i in(1,4,7,10) for j in(2,8)]
    # les plaques de l'épaule, cloutées
    for s0,z0,l,w in((.66,1.34,.30,.30),(.70,1.06,.24,.26)):
        for k in(1,-1):
            g=[]
            for a in np.linspace(-1,1,8): g.append([])
            for i,a in enumerate(np.linspace(-1,1,8)):
                for b in np.linspace(-1,1,8): r=H['bv'].ray_cast(V((.9*k,-(s0+a*w/2),z0+b*l/2*(1-.25*a*a))),V((-k,0,0))); g[i].append(tuple(r[0]+V((k*.034+k*.012*(1-b),0,0))))
            q=grille('barde',g,X.ferbrut); mm=q.modifiers.new('e','SOLIDIFY'); mm.thickness=.012; O.append(coud(H,maille(q))); [O.append(coud(H,boule_('clou',tuple(V(g[i][j])+V((k*.010,0,0))),.0125,X.fil,(.7,1,1),1))) for i in(1,6) for j in(1,6)]
            c=g[4][4]; O.append(coud(H,pointe(tuple(V(c)+V((k*.006,0,0))),(k,-.25,.12),.100,.024,X.fil)))
    return O
# ---- les cavaliers
def pisteur(X):
    """l'éclaireur : un orque maigre et rapide, torse de cuir, cape de loup, lance à flamme ; sur un loup"""
    matieres_orques(X); matieres_monture(X); X.or_=X.ivoire; X.corne=ivoire_('corne',(.10,.075,.050)); A=corps_orque(X,.70,.40,.62); peinture_(A,X); arm=A['arm']; zc=1.000; q=mesures_tete(A); O=peau_o(A,X)+visage_orque(A,X,.9)+jambes_o(A,X,X.cuir,poil=X.loup,n=1800)
    O+=gilet_o(A,X,X.cuir,.020,.97,larg=.165,col=1.45)+pagne_o(A,X,zc,bas=.640)+hanches_o(A,X,zc,X.loup,.810,2200)+ceinture_o(A,X,zc,.0,.075)+col_o(A,X,X.loup,3000,.062,larg=.205)+griffes_o(A,X,X.cuir,pics=False)+bandes_bras(A,X,'l',.60,X.cuirn)+bandes_bras(A,X,'r',.60,X.cuirn)+crete_o(A,X,X.noirci,460,.12); y,cy,Ry,Rx=q['yeux'],q['cy'],q['ry'],q['x']
    O+=plumes_o(A,X,[((Rx*.70,cy+Ry*.75,y+.075),(.30,.75,.9)),((Rx*.50,cy+Ry*.86,y+.085),(.10,.85,.95))],l=.21); from cavaliers import flamme_; A['outils']={'lance':lance_orque(X),'flamme':flamme_(X)}
    H=monture('loup',X); H['O']+=harnache_loup(H,X); return monte_(A,H,X,O)
def chevaucheur(X):
    """l'archer monté : la gueule d'un loup en capuche, carquois, arc de corne ; sur un loup"""
    matieres_orques(X); matieres_monture(X); X.corne=ivoire_('corne',(.13,.090,.055)); A=corps_orque(X,.76,.46,.70); peinture_(A,X); arm=A['arm']; zc=1.000; q=mesures_tete(A); O=peau_o(A,X)+visage_orque(A,X)+jambes_o(A,X,X.peaubete,poil=X.fourrure,n=1800)
    O+=gilet_o(A,X,X.teint,.018,.97,larg=.150,col=1.455)+pagne_o(A,X,zc,bas=.640)+hanches_o(A,X,zc,X.fourrure,.810,2200)+ceinture_o(A,X,zc,1.,.085)+col_o(A,X,X.fourrure,3000,.062,larg=.205)+griffes_o(A,X,X.cuir)+coiffe_crane(A,X,.95)+criniere_(A,X,X.noirci,.22); O.append(bande(A,'baudrier',(0,0,1.235),(.72,0,.69),.050,X.cuirn,.036,lambda C,D:(tors_(D)>.5)&(C[:,2]>1.0)&(C[:,2]<1.40),epais=.010))
    from cavaliers import carquois_; X.or_=X.ivoire; O.append(carquois_(A,X)); A['outils']=arc_orque(X); H=monture('loup',X); H['O']+=harnache_loup(H,X); return monte_(A,H,X,O)
def cavalier_sanglier(X):
    """le cavalier lourd : cuirasse de fer noir, casque à cornes, grand fendoir ; sur un sanglier de guerre"""
    matieres_orques(X); matieres_monture(X); A=corps_orque(X,1.0,.70,.95); peinture_(A,X); arm=A['arm']; B=A['B']; zc=1.000; q=mesures_tete(A); O=peau_o(A,X)+visage_orque(A,X,1.1)+manches_(A,X.mailles,.80,.020,None,1.52)+jambes_o(A,X,X.cuirn,False,.40)+pagne_o(A,X,zc,X.teint,.135,.640,.036)+hanches_o(A,X,zc,X.noirci,.800)+ceinture_o(A,X,zc,1.15,.095,.058)
    O.append(peau(A,'plastron',lambda C,D:(tors_(D)>.45)&(C[:,2]>1.03),X.ferbrut,lambda Q:.034+.016*st(-Q[:,1],.02,.12)*np.exp(-((Q[:,2]-1.26)/.12)**2),1,.014,[((k*.200,0,1.36),(-k,0,.12)) for k in(1,-1)]+[((0,0,1.460),(0,-.42,-1))],lisse=6,groupes=('helper-tights',)))
    O+=spalle_o(A,X,'l',pointes=5)+spalle_o(A,X,'r',pointes=3)+griffes_o(A,X,X.ferbrut,.24,.94,X.fil)+col_o(A,X,X.noirci,2600,.055)+coiffe_crane(A,X,1.05,cornes=dict(l=.30,r=.032)); O.append(peau(A,'greves',lambda C,D:pied_(C,D)&(C[:,2]<.60)&(C[:,2]>.08),X.ferbrut,.030,1,.010,[((0,0,.130),(0,.25,1)),((0,0,.480),(0,0,-1))],lisse=1,groupes=('helper-tights',)))
    A['outils']={'epee':fendoir_(X,.86)}; H=monture('sanglier',X); H['O']+=harnache_sanglier(H,X); return monte_(A,H,X,O)
if __name__=='__main__':   # montures_orques.py <loup|sanglier> <allure|repos> <instant> <sortie.png> [nu] : quatre vues de la bête seule
    from PIL import Image; nom,al,t,out=sys.argv[1:5]; vide(); X=matieres_tenues(); matieres_orques(X); matieres_monture(X); H=monture(nom,X)
    if 'nu' not in sys.argv: H['O']+=dict(loup=harnache_loup,sanglier=harnache_sanglier)[nom](H,X)
    q=AL.pose_allure(al,float(t)) if al!='repos' else dict(oreille=4,crin=0,queue=(9,-1,-3,-2)); CH.pose_cheval(H,q); H['soies'].gros(.0009); sc=eclaire(int(os.environ.get('ECH','10')),4,False); appoint(); reflets(sc); sc.cycles.use_denoising=True; sc.render.threads_mode='FIXED'; sc.render.threads=int(os.environ.get('COEURS','2')); s_=objet('sol',[(-6,-6,0),(6,-6,0),(6,6,0),(-6,6,0)],[(0,1,2,3)],m_uni('pre',(.115,.150,.040),.95),False); I_=[]; hz=1.60 if nom=='loup' else 1.10
    for i,(an,el,cy,z0,la) in enumerate(((-90,6,-.28,.95,2.9),(-38,14,-.28,.95,2.9),(150,34,-.1,.95,2.9),(-58,8,-1.20,hz,1.05))):
        if str(i) not in os.environ.get('VUES','0123'): continue
        a,e=map(math.radians,(an,el)); v=V((-math.sin(a)*cos(e),-cos(a)*cos(e),math.sin(e))); cd=bpy.data.cameras.new('c'); cd.type='ORTHO'; cd.ortho_scale=la; co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); co.location=V((0,cy,z0))+v*12; co.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler(); sc.camera=co; sc.render.resolution_x=780; sc.render.resolution_y=700; f=f'{out}_{i}.png'; sc.render.filepath=f; bpy.ops.render.render(write_still=True); I_.append(Image.open(f).convert('RGB')); os.remove(f)
    k=len(I_); q=Image.new('RGB',(780*min(2,k),700*((k+1)//2))); [q.paste(a,((i%2)*780,(i//2)*700)) for i,a in enumerate(I_)]; q.save(out); print('FINI')
