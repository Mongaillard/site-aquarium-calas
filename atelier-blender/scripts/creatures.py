# creatures.py : les sept créatures qui remplacent le Mercenaire atlante, une par peuple, d'après leurs planches. Le corps vêtu vient de creature_forme.py (une forme recalée et peinte sur les trois vues) ;
# ici il reçoit notre squelette (les mêmes os que les autres troupes : tous les gestes lui vont), de vraies mains griffues à la place des siennes, et son arme, taillée d'après son image.
from studio import *; from humain import *; import humain
from tenues import *; from tenues import _joint
from tenues2 import mth
import numpy as np, math, os
from math import pi,sin,cos,atan2
FIN=bool(os.environ.get('PORTRAIT')); LEGER=bool(os.environ.get('LEGER')) and not FIN;      # LEGER=1 : les images du jeu se contentent du modèle léger
rad=math.radians; A_=lambda *v:np.array(v,float)
DOSSIER=os.environ.get('CREATURES') or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'creatures')
nzv=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
st=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
BLEU_C=(.0085,.041,.185) if FIN else (.011,.066,.330)
# ---- les mesures, lues sur la planche, en centièmes de la taille : (écart au milieu, hauteur) de chaque articulation ; cx : le milieu du corps dans l'image
#   main : la main vraie, grossie de tant ; jupe : (haut, bas, le sol compris ou non) ; arme : sa longueur en mètres
FICHES={
 'croco':dict(peuple='sol',cx=0.,epaule=(14,80),coude=(19.5,67),poignet=(23.6,54.6),hanche=(7,51),genou=(9.5,29),cheville=(11.5,7),cou=86,tete=90,main=1.34,jupe=(57,27),arme=2.06,peau=((.060,.062,.022),(.150,.140,.060),(.016,.018,.007)),mode='ecailles',gros=(1.02,.14),griffe=.031,os_de={1:'pelvis'},greffe=2),
 'crapaud':dict(greffe=1,peuple='orc',cx=1.5,epaule=(19,80),coude=(25,63),poignet=(31,50),hanche=(11,41),genou=(14.5,27),cheville=(17.5,9),cou=83,tete=87,main=1.85,jupe=(53,16),pan=(5,13),paume=.085,arme=2.05,peau=((.115,.100,.030),(.235,.150,.085),(.035,.032,.010)),mode='verrues',ton=.80,gros=(1.34,.12),griffe=0),
 'hibou':dict(greffe=1,peuple='mage',cx=.8,epaule=(10.5,80),coude=(17.5,66),poignet=(21.8,55.5),hanche=(5,50),genou=(6.5,30),cheville=(8.5,8),cou=85.5,tete=88,main=1.10,jupe=(62,4.5),pan=(4.2,11),guetre=17,robe=32,cape=lambda x,y,z:(z>29)&(z<83)&(y>np.interp(z,[30,45,62,72,83],[10,7,5.5,5,5.5])),arme=2.14,peau=((.150,.140,.150),(.300,.285,.290),(.045,.042,.050)),mode='serres',gros=(.82,.24),griffe=.041,courbe=1.15),
 'morse':dict(peuple='nor',cx=0.,greffe=1,avant=-13.5,epaule=(17,79),coude=(26,63),poignet=(31.5,50.5),hanche=(9,42),genou=(11.5,22),cheville=(13,9),cou=78,tete=83,main=1.72,jupe=(54,21),cape=lambda x,y,z:(z>13)&(z<74)&(y>np.interp(z,[14,40,60,74],[7.5,8,8,10])),arme=2.02,peau=((.205,.105,.070),(.330,.190,.140),(.070,.034,.024)),mode='rides',ton=.72,gros=(1.42,),givre=.55,griffe=0),
 'epouvantail':dict(greffe=1,peuple='mor',cx=-.2,epaule=(9,74),coude=(14.5,63),poignet=(19.6,54.5),hanche=(4.5,50),genou=(6,29),cheville=(7.5,7.5),cou=78,tete=82,main=1.16,jupe=(60,17),arme=2.08,peau=((.150,.088,.042),(.270,.180,.095),(.045,.025,.012)),mode='bois',ton=.85,gros=(.62,.42),griffe=0),
 'kappa':dict(peuple='sam',cx=0.,epaule=(12.5,79),coude=(18.5,66),poignet=(23.6,54),hanche=(7,47),genou=(10.5,27),cheville=(11.5,8),cou=83,tete=86,main=1.30,jupe=(61,23),os_de={1:'spine_03'},greffe=2,arme=2.08,peau=((.120,.215,.115),(.440,.400,.210),(.030,.085,.055)),mode='ecailles',gros=(1.08,.12),griffe=.033,creux=((.50,.37,.16),.85)),
 'chauve':dict(greffe=1,peuple='jun',cx=0.,epaule=(13,72),coude=(17,60),poignet=(20.6,50),hanche=(7,47),genou=(8.5,27),cheville=(11,9),cou=76.5,tete=80,main=1.28,jupe=(56,25),pan=(6.2,10.5),largeur_tete=17,cape=lambda x,y,z:(z>14)&(z<77)&((y>5)|((np.abs(x)>12.5)&(z<42)&(y>-.5))),arme=2.06,peau=((.095,.040,.026),(.170,.080,.055),(.030,.012,.009)),mode='rides',gros=(.86,.20),griffe=.038,griffe_r=.56,corne=[(0,(.070,.042,.027)),(.25,(.045,.027,.018)),(.60,(.075,.050,.033)),(1,(.030,.021,.016))])}
def charge(nom,fin=None):
    f=f"{DOSSIER}/{nom}{'' if (FIN if fin is None else fin) else '-jeu'}.npz"; q=np.load(f); return dict(P=q['P'].astype(float),F=q['F'].astype(int),C=q['C'].astype(float)/255,camp=q['camp'].astype(bool),piece=q['piece'].astype(int) if 'piece' in q else np.zeros(len(q['P']),int))
def graphe(P,F):
    from scipy import sparse as sp; i=F.ravel(); j=F[:,[1,2,0]].ravel(); A=sp.csr_matrix((np.ones(2*len(i)),(np.r_[i,j],np.r_[j,i])),shape=(len(P),)*2); A.data[:]=1; return A
def arbre(P,F):
    from mathutils.bvhtree import BVHTree; return BVHTree.FromPolygons([V(p) for p in P],[tuple(map(int,f)) for f in F])
def tranches(b,o,d,l=3.):
    """ce qu'un rayon traverse de plein : [(entrée, sortie)]"""
    d=V(d).normalized(); o=V(o); t=0; H=[]
    while t<l:
        h=b.ray_cast(o+d*t,d,l-t)
        if h[0] is None: break
        t=(h[0]-o).dot(d)+1e-4; H.append((t,h[1].dot(d)))
    L_=[]; e=None
    for t,s in H:
        if s<0: e=t if e is None else e
        elif e is not None: L_.append((e,t)); e=None
    return L_
def milieu(b,x,z):
    """le milieu de la partie la plus épaisse, à cet endroit de la vue de face : le membre, pas l'étoffe devant ni l'aile derrière ; et sa demi-épaisseur"""
    R=[]
    for dx in(-.018,0,.018):
        for dz in(-.018,0,.018):
            T=tranches(b,(x+dx,-1.5,z+dz),(0,1,0))
            if T: R.append(max(T,key=lambda q:q[1]-q[0]))
    if not R: return 0.,.05
    R=np.array(R)-1.5; return float(np.median(R.mean(1))),float(np.median(R[:,1]-R[:,0])/2)
def articulations(fi,D):
    """les articulations dans le modèle : {nom: point} et les demi-épaisseurs ; le côté droit est le reflet du gauche, sauf en profondeur"""
    H=fi['H']; b=arbre(D['P'],D['F']); J={}; R={}
    for n in('epaule','coude','poignet','hanche','genou','cheville'):
        for c,sg in(('l',1),('r',-1)): x,z=fi[n][0]*H/100*sg,fi[n][1]*H/100; y,r=milieu(b,x,z); J[n+'_'+c]=A_(x,y,z); R[n+'_'+c]=r
    for n in('epaule','coude','poignet','hanche','genou','cheville'):
        y=(J[n+'_l'][1]+J[n+'_r'][1])/2; J[n+'_l'][1]=J[n+'_r'][1]=y
    for c in 'lr':      # le genou plie droit devant, le coude vers l'arrière : mesurés un peu de travers, ils feraient tourner tout le membre sur lui-même, et la robe avec
        for m_,h_,p_,s_ in(('genou','hanche','cheville',-1),('coude','epaule','poignet',1)):
            h_,p_,q=J[f'{h_}_{c}'],J[f'{p_}_{c}'],J[f'{m_}_{c}']; l=h_+(p_-h_)*(q[2]-h_[2])/(p_[2]-h_[2]); q[1]=s_*max(s_*q[1],s_*l[1]+.016*H); q[0]=l[0] if m_=='genou' else q[0]
    for c,sg in(('l',1),('r',-1)):   # le pied : sa pointe, son pivot
        P=D['P']; k=(P[:,0]*sg>.02)&(P[:,2]<.045*H)&(P[:,2]>.004); Q=P[k]; a=J['cheville_'+c]; y0=np.quantile(Q[:,1],.01); w=Q[Q[:,1]<y0+.35*(a[1]-y0)]; t=A_(w[:,0].mean(),y0,.018*H); J['pointe_'+c]=t; J['pivot_'+c]=A_(*(a[:2]*.36+t[:2]*.64),.016*H)
    for n in('cou','tete'): z=fi[n]*H/100; y,r=milieu(b,0,z); J[n]=A_(0,y,z); R[n]=r
    z=(fi['hanche'][1]+4)*H/100; J['bassin']=A_(0,milieu(b,0.,z)[0],z); J['haut']=A_(0,J['tete'][1],H*.995); J['R']=R; return J
def gros_doigts(P,W,N,B,c,g,nd=0.):
    """des doigts épais : chaque point s'écarte de l'axe de son doigt, de plus en plus en s'éloignant de la paume (g < 1 : des doigts décharnés) ; nd : des jointures noueuses"""
    for d in('thumb','index','middle','ring','pinky'):
        L_=[f'{d}_0{j}_{c}' for j in(1,2,3)]; w=W[:,[N.index(n) for n in L_]].sum(1); k=np.flatnonzero(w>.02); Q=P[k]; best=np.full(len(k),9.); o=np.zeros((len(k),3))
        for n in L_:
            a,b=(np.asarray(x,float) for x in B[n][:2]); t=np.clip((Q-a)@(b-a)/((b-a)@(b-a)),0,1); q=a+np.outer(t,b-a); r=np.linalg.norm(Q-q,axis=1); m=r<best; best[m]=r[m]; o[m]=q[m]
        J_=[np.asarray(B[L_[0]][0],float)]+[np.asarray(B[n][1],float) for n in L_[:2]]; l=np.linalg.norm(J_[1]-J_[0]); u=sum(np.exp(-(np.linalg.norm(o-q,axis=1)/(.22*l))**2) for q in J_); P[k]=Q+(Q-o)*((g-1+nd*u)*np.clip(w[k],0,1))[:,None]
def ossature(A,J,fi):
    """pose les os du corps humain sur les articulations de la créature ; ses mains à lui, à leur taille, au bout de ses bras à elle"""
    import gestes as G; B,P,W,N=A['B'],A['P'],A['W'],A['N']; B0={n:(np.array(b[0],float),np.array(b[1],float)) for n,b in B.items()}; h0=B0['thigh_l'][0][2]; zs=[B0['pelvis'][0][2],B0['neck_01'][0][2],B0['head'][0][2],B0['head'][1][2]]; zd=[J['bassin'][2],J['cou'][2],J['tete'][2],J['haut'][2]]
    Z=lambda z:float(np.interp(z,zs,zd)); Yc=lambda z:float(np.interp(z,zd,[J['bassin'][1],J['cou'][1],J['tete'][1],J['haut'][1]]))
    for n in('pelvis','spine_01','spine_02','spine_03','neck_01','head'):
        for j in(0,1): z=Z(B0[n][j][2]); B[n][j]=A_(0,Yc(z),z)
    for c,sg in(('l',1),('r',-1)):
        e,k,p=J['epaule_'+c],J['coude_'+c],J['poignet_'+c]; B['clavicle_'+c][0]=A_(sg*.02,e[1]*.5+J['cou'][1]*.5,e[2]+.01*fi['H']); B['clavicle_'+c][1]=e.copy(); B['upperarm_'+c][:2]=[e.copy(),k.copy()]; B['lowerarm_'+c][:2]=[k.copy(),p.copy()]
        for n,a,b in(('thigh','hanche','genou'),('calf','genou','cheville'),('foot','cheville','pivot'),('ball','pivot','pointe')): B[f'{n}_{c}'][:2]=[J[f'{a}_{c}'].copy(),J[f'{b}_{c}'].copy()]
        fam=[n for n in N if n=='hand_'+c or (n.endswith('_'+c) and n.startswith(('thumb','index','middle','ring','pinky')))]; w0=B0['hand_'+c][0]; R_=G.minrot(B0['lowerarm_'+c][1]-B0['lowerarm_'+c][0],p-k); g=fi['main']; T=lambda q:p+(np.asarray(q,float)-w0)@R_.T*g
        for n in fam: B[n][0],B[n][1]=T(B0[n][0]),T(B0[n][1])
        cote=(P[:,0]*sg>0)&(W[:,[N.index(n) for n in fam+['lowerarm_'+c]]].sum(1)>.02); P[cote]=T(P[cote])
        if 'gros' in fi: gros_doigts(P,W,N,B,c,*fi['gros'])
        if fi.get('griffe'): A.setdefault('racines',{})[c]=racines(A,c,fi)
    if 'Root' in B: B['Root'][:2]=[A_(0,0,0),A_(0,0,.1)]
    return A
# ---- les poids : quels os chaque point suit
def segments(J,fi):
    H=fi['H']; L_={}
    for c in 'lr':
        for n,a,b in(('upperarm','epaule','coude'),('lowerarm','coude','poignet'),('thigh','hanche','genou'),('calf','genou','cheville')): L_[f'{n}_{c}']=(J[f'{a}_{c}'],J[f'{b}_{c}'])
    return L_
def le_long(P,a,b): d=b-a; l=np.linalg.norm(d); d=d/l; t=(P-a)@d/l; q=P-a-np.outer(np.clip(t,0,1)*l,d); return t,np.linalg.norm(q,axis=1)
def poids(D,J,fi,N):
    """des points sûrs au milieu de chaque os, puis entre eux un partage qui glisse de l'un à l'autre le long de la peau (comme la chaleur) ; l'étoffe de la jupe, elle, suit les deux jambes à la fois"""
    from scipy import sparse as sp; from scipy.sparse.linalg import splu
    P=D['P']; H=fi['H']; z=P[:,2]/H*100; x=P[:,0]/H*100; A=graphe(P,D['F']); S=segments(J,fi); gr=np.full(len(P),-1); ix={n:i for i,n in enumerate(N)}; R=J['R']; cape=fi['cape'](*(P/H*100).T)&~pres_des_jambes(P,J,1.12) if 'cape' in fi else np.zeros(len(P),bool); jup=etoffe_de_jupe(D,J,fi,cape) if fi.get('jupe') else np.zeros(len(P),bool)
    def seme(n,k): gr[k&(gr==-1)&~jup&~cape]=ix[n]
    y_=P[:,1]/H*100
    for n,(a,b) in S.items():
        c=n[-1]; sg=1 if c=='l' else -1; t,d=le_long(P,a,b); r=1.30*max(R[{'upperarm':'epaule','lowerarm':'coude','thigh':'hanche','calf':'genou'}[n[:-2]]+'_'+c],R[{'upperarm':'coude','lowerarm':'poignet','thigh':'genou','calf':'cheville'}[n[:-2]]+'_'+c]); r=min(r,.085*H); u,v={'upperarm':(.42,.72),'lowerarm':(.22,.95),'thigh':(.42,.72),'calf':(.25,.85)}[n[:-2]]; seme(n,(t>u)&(t<v)&(d<r)&(P[:,0]*sg>0))
        if n[:-2]=='lowerarm': seme('hand_'+c,(t>1.02)&(P[:,0]*sg>0)&(d<.16*H))
        if n[:-2]=='calf':
            a_,p_=J['cheville_'+c],J['pivot_'+c]; k=(P[:,0]*sg>0)&(P[:,2]<a_[2]*.72); u_=(P-p_)@nzv((a_-p_)*[1,1,0]); seme('foot_'+c,k&(u_>.02*H)); seme('ball_'+c,k&(u_<-.006*H))
    ex=fi['epaule'][0]; zc,zt=fi['cou'],fi['tete']; ze,zh=fi['epaule'][1],fi['hanche'][1]; zb=(fi['hanche'][1]+4); pas=(zc-zb)/3.
    if 'greffe' in fi:      # la tête calculée à part : les bords de la couture tiennent aux points les plus proches, le reste va avec la tête
        from scipy.spatial import cKDTree; F=D['F']; gq=D['piece']==fi['greffe']; u=np.sort(np.r_[F[:,:2],F[:,1:],F[:,[2,0]]],1); u,n_=np.unique(u,axis=0,return_counts=True); a=np.unique(u[n_==1]); d,k=cKDTree(P).query(P[a],k=5); i=np.repeat(a,4); k=k[:,1:].ravel(); d=d[:,1:].ravel(); g=d<.012*H; i,k=i[g],k[g]; print('couture',len(a),'points'); pres=np.zeros(len(P),bool); t=np.flatnonzero(gq); pres[t]=cKDTree(P[~gq]).query(P[t])[0]<.035*H; A=A+sp.csr_matrix((np.ones(2*len(i)),(np.r_[i,k],np.r_[k,i])),shape=A.shape); A.data[:]=np.minimum(A.data,1); seme('head',gq&(((z>zt+2)&~pres)|(y_<fi.get('avant',-99)))); gr[gq&(gr!=ix['head'])]=-2
    for k_,n in fi.get('os_de',{}).items(): gr[D['piece']==k_]=ix[n]      # une pièce rapportée : la tête, la queue
    for n,f in fi.get('a_part',()): gr[f(P/H*100)]=ix[n]      # ce qui suit un os précis, quoi qu'il touche (des défenses, une lanterne…)
    if 'greffe' not in fi: seme('head',(z>zt+2)&(np.abs(x)<fi.get('largeur_tete',ex)))
    tr=np.abs(x)<ex*.55; seme('spine_03',tr&(z>zb+2.25*pas)&(z<min(zc-2.5,ze))); seme('spine_02',tr&(np.abs(z-(zb+1.6*pas))<.28*pas)); seme('spine_01',tr&(np.abs(z-(zb+.8*pas))<.24*pas)); seme('pelvis',tr&(z<zb+.25*pas)&(z>zh-2))
    gr[gr==-2]=-1
    from scipy.sparse.csgraph import connected_components; l=connected_components(A,directed=False)[1]; sur=np.zeros(l.max()+1,bool); sur[l[gr>=0]]=True
    for q in np.flatnonzero(~sur):      # un morceau à part : il suit le point sûr le plus proche
        from scipy.spatial import cKDTree; k=np.flatnonzero(l==q); g=np.flatnonzero(gr>=0); j=cKDTree(P[g]).query(P[k])[1]; gr[k]=np.bincount(gr[g][j]).argmax()
    lib=np.flatnonzero(gr<0); fx=np.flatnonzero(gr>=0); W=np.zeros((len(P),len(N))); W[fx,gr[fx]]=1; de=np.asarray(A.sum(1)).ravel(); lu=splu((sp.diags(de[lib]+1e-6)-A[lib][:,lib]).tocsc()); W[lib]=lu.solve(np.asarray(A[lib][:,fx]@W[fx])); W=np.clip(W,0,None); W/=np.maximum(W.sum(1,keepdims=True),1e-9)
    if jup.any():
        h0,h1=fi['jupe'][:2]; gen=fi['genou'][1]; k=.92*st(h0-z,2,min(20,h0-gen)); k=k*(1-.5*(1-st(np.abs(x),*fi['pan']))*(x>-99)) if 'pan' in fi else k;      # un pan central pend du bassin plus qu'il ne suit les jambes
        g=.5+.5*np.sign(x)*st(np.abs(x),*fi['pan']) if 'pan' in fi else st(x,-4.5,4.5); q=.55*st(gen-z,2,16); Wj=np.zeros_like(W); Wj[:,ix['pelvis']]=1-k
        for c,f in(('l',g),('r',1-g)): Wj[:,ix['thigh_'+c]]=k*(1-q)*f; Wj[:,ix['calf_'+c]]=k*q*f
        m=lisse(A,np.maximum(de,1),jup.astype(float),tours(P,D['F'])); m=np.clip(m*1.5-.25,0,1)*st(h0+1.5-z,0,2.5); W=W*(1-m[:,None])+Wj*m[:,None]
    if cape.any():      # la cape, les ailes repliées : le dos, puis le bassin en descendant
        m=lisse(A,np.maximum(de,1),cape.astype(float),tours(P,D['F'],10)); u=st(zb+10-z,0,34); Wc=np.zeros_like(W); Wc[:,ix['spine_03']]=1-u; Wc[:,ix['spine_01']]=u*.45; Wc[:,ix['pelvis']]=u*.55; W=W*(1-m[:,None])+Wc*m[:,None]
    W=lisse(A,np.maximum(de,1)[:,None],W,tours(P,D['F'],3))
    W[W<.01]=0; return W/np.maximum(W.sum(1,keepdims=True),1e-9),gr,jup
def pres_des_jambes(P,J,q): return np.any([le_long(P,J[f'{a}_{c}'],J[f'{b}_{c}'])[1]<max(J['R'][f'{a}_{c}'],J['R'][f'{b}_{c}'])*q if a=='genou' else le_long(P,J[f'{a}_{c}'],J[f'{b}_{c}'])[1]<J['R'][f'genou_{c}']*q for c in 'lr' for a,b in(('hanche','genou'),('genou','cheville'))],0)
def lisse(A,de,v,n):
    for _ in range(n): v=.5*v+.5*(A@v)/de
    return v
def tours(P,F,n=6,e=.013): l=np.median(np.linalg.norm(P[F[:,0]]-P[F[:,1]],axis=1)); return int(np.clip(round(n*(e/l)**2),n,60))      # le même lissage, quelle que soit la finesse du maillage
def etoffe_de_jupe(D,J,fi,cape=None):
    """les points de la jupe, de la robe, des pans : tout ce qui se voit d'un côté ou de l'autre entre la ceinture et l'ourlet, sauf la jambe qu'on aperçoit par la fente"""
    P,F=D['P'],D['F']; H=fi['H']; z=P[:,2]/H*100; h0,h1=fi['jupe'][:2]; zone=(z<h0)&(z>h1); n=400; vu=np.zeros(len(P),bool); cape=np.zeros(len(P),bool) if cape is None else cape; bras=np.zeros(len(P),bool)
    for c_ in 'lr': t,d=le_long(P,J['coude_'+c_],J['poignet_'+c_]+(J['poignet_'+c_]-J['coude_'+c_])*1.1); bras|=d<.062*H
    c=P[F[~(cape|bras)[F].any(1)]].mean(1); Q=np.r_[P,c]; cache=np.r_[cape|bras,np.zeros(len(c),bool)]      # ni les ailes ni les bras ne cachent la robe
    for a in np.linspace(0,2*pi,12,endpoint=False):
        d=A_(sin(a),-cos(a),0); r=A_(cos(a),sin(a),0); i=np.clip((Q[:,2]/H*n).astype(int),0,n); j=np.clip(((Q@r)/H*n+n/2).astype(int),0,n); pr=Q@d; zb=np.full((n+1,n+1),-9.); np.maximum.at(zb,(i[~cache],j[~cache]),pr[~cache]); vu|=pr[:len(P)]>zb[i[:len(P)],j[:len(P)]]-.022*H/1.9
    k=zone&vu
    for c_ in 'lr':      # la jambe : près de son os, et de la couleur de la peau
        for a,b in(('hanche','genou'),('genou','cheville')): t,d=le_long(P,J[f'{a}_{c_}'],J[f'{b}_{c_}']); k&=~((d<J['R'][f'genou_{c_}']*1.45)&(chair_(D,fi)|(z<fi.get('guetre',0)))&(z<h1+fi.get('fente',12)))
    if 'guetre' in fi:
        for c_ in 'lr': k&=~((le_long(P,J['cheville_'+c_],J['pointe_'+c_])[1]<.055*H)&(z<9))
    k&=~bras&~cape; r=np.flatnonzero(zone&~k&~bras&~cape&~pres_des_jambes(P,J,1.10))      # l'envers de l'étoffe suit son endroit
    if len(r) and k.any(): from scipy.spatial import cKDTree; d=cKDTree(P[k]).query(P[r])[0]; k[r[d<.016*H]]=True
    if 'robe' in fi: k|=zone&(z>fi['robe'])&~bras&~cape      # au-dessus de cette hauteur, on ne voit plus que l'étoffe
    A=graphe(P,F); return (lisse(A,np.maximum(np.asarray(A.sum(1)).ravel(),1),k.astype(float),2*tours(P,F))>.5)&~bras&~cape
def chair_(D,fi):
    c=np.maximum(D['C'],1e-3); p=np.array(fi['peau'][0])**(1/2.2); q=np.array(fi['peau'][1])**(1/2.2); n=lambda v:v/np.linalg.norm(v,axis=-1,keepdims=True); return ((n(c)@n(p)>.975)|(n(c)@n(q)>.985))&~D['camp']
# ---- les matières
def vive(c,q=1.34):
    """des couleurs un peu plus vives : au soleil du jeu, la peinture de la planche pâlit"""
    l=c@A_(.3,.59,.11); return np.clip(l[...,None]+(c-l[...,None])*q,0,1)
def lin(c): c=np.asarray(c,float); return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def peinte(nom,camp=False):
    """la peinture de la planche, posée point par point (attribut « teinte ») ; l'or et l'acier y brillent (attribut « metal »), les creux du dessin marquent un vrai relief"""
    m,t,p=nt(nom); a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='teinte'; b=t.nodes.new('ShaderNodeAttribute'); b.attribute_name='metal'; k=a.outputs['Color']; L(t,k,p.inputs['Base Color']); L(t,mth(t,'MULTIPLY',b.outputs['Fac'],.72),p.inputs['Metallic']); L(t,plage(t,b.outputs['Fac'],0,1,.88 if camp else .62,.36),p.inputs['Roughness']); p.inputs['Specular IOR Level'].default_value=.12 if camp else .32
    g=t.nodes.new('ShaderNodeAttribute'); g.attribute_name='creux'; relief(t,p,(g.outputs['Fac'],.55,.006)); return m
def metal_de(C):
    """ce que la planche peint en or : jaune-brun saturé"""
    mx,mn=C.max(1),C.min(1); d=np.maximum(mx-mn,1e-6); s=d/np.maximum(mx,1e-6); r,g,b=C.T; h=np.where(mx==r,((g-b)/d)%6,9)*60; return np.clip((s-.46)/.12,0,1)*np.clip((mx-.34)/.12,0,1)*np.clip((h-29)/4,0,1)*np.clip((50-h)/4,0,1)
VIF={'crapaud':1.08}      # (sa peau est déjà très colorée)
def maille_peinte(nom,P,F,C,camp,mats,A_g=None,metal=None,nom_=None):
    """un maillage et ses deux matières : la peinture, et l'étoffe du camp qui change de couleur"""
    me=bpy.data.meshes.new(nom); me.vertices.add(len(P)); me.vertices.foreach_set('co',P.astype('f4').ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,3,dtype=np.int32)); [me.materials.append(m) for m in mats]; me.polygons.foreach_set('material_index',(camp[F].sum(1)>=2).astype(np.int32)); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); me.update(calc_edges=True); me.validate()
    o=bpy.data.objects.new(nom,me); bpy.context.scene.collection.objects.link(o); G_=A_g if A_g is not None else graphe(P,F); de=np.maximum(np.asarray(G_.sum(1)).ravel(),1); l=C@A_(.3,.59,.11); f=l.copy()
    for _ in range(5): f=.4*f+.6*(G_@f)/de
    c=vive(lin(C),VIF.get(nom_,1.3)); k=camp; cb=np.array(BLEU_C); lu=lin(l[:,None])[:,0]; ref=np.median(lu[k]) if k.any() else 1.; c=np.where(k[:,None],cb*np.clip(lu/max(ref,1e-4),.25,2.6)[:,None],c)
    a=me.color_attributes.new('teinte','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[c,np.ones(len(c))].astype('f4').ravel())
    for n,v in(('metal',metal_de(C)*~k if metal is None else metal),('creux',np.clip(.5+(l-f)*4,0,1))): me.attributes.new(n,'FLOAT','POINT').data.foreach_set('value',np.asarray(v,'f4'))
    return o
def fibres(t,angle):
    """un bruit étiré dans le sens de l'avant-bras au repos (le même des deux côtés du corps)"""
    q=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,repos_(t),q.inputs[0]); x=mth(t,'ABSOLUTE',q.outputs[0]); z=q.outputs[2]; c,s=cos(angle),sin(angle); k=t.nodes.new('ShaderNodeCombineXYZ')
    L(t,mth(t,'ADD',mth(t,'MULTIPLY',x,c),mth(t,'MULTIPLY',z,s)),k.inputs[0]); L(t,q.outputs[1],k.inputs[1]); L(t,mth(t,'SUBTRACT',mth(t,'MULTIPLY',z,c),mth(t,'MULTIPLY',x,s)),k.inputs[2])
    def g(e,etire): m=t.nodes.new('ShaderNodeMapping'); m.inputs['Scale'].default_value=(1,1,etire); L(t,k.outputs[0],m.inputs[0]); n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=e; n.inputs['Detail'].default_value=4; L(t,m.outputs[0],n.inputs['Vector']); return n.outputs[0]
    return g
def plis(t,ech,onde=.6,etire=(1,1,1)):
    """la distance au pli le plus proche, sur une peau craquelée ; les lignes ondulent au lieu d'être droites"""
    n=t.nodes.new('ShaderNodeTexNoise'); L(t,repos_(t),n.inputs['Vector']); n.inputs['Scale'].default_value=ech*.8; n.inputs['Detail'].default_value=3; d=t.nodes.new('ShaderNodeVectorMath'); d.operation='MULTIPLY_ADD'; L(t,n.outputs['Color'],d.inputs[0]); d.inputs[1].default_value=(onde/ech,)*3; L(t,repos_(t),d.inputs[2]); v=t.nodes.new('ShaderNodeTexVoronoi'); v.feature='DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value=ech; q=t.nodes.new('ShaderNodeMapping'); q.inputs['Scale'].default_value=etire; L(t,d.outputs[0],q.inputs[0]); L(t,q.outputs[0],v.inputs['Vector']); return v.outputs['Distance']
DOIGTS5=('thumb','index','middle','ring','pinky')
def vers_paume(B,c,d='index'):
    """de quel côté regarde la paume (pour le pouce : vers les autres doigts)"""
    w=np.array(B['hand_'+c][0]); i1,p1=np.array(B['index_01_'+c][0]),np.array(B['pinky_01_'+c][0]); a=nzv(i1-p1); n=nzv(np.cross(nzv((i1+p1)/2-w),a))*(1 if c=='l' else -1); return n if d!='thumb' else nzv(n*.55-a*.85)
def grain_doigts(B,me,g,cotes='lr'):
    """ce que la peau doit savoir de la main : dos ou paume (« dos », 1 à -1), où l'on est le long du doigt (« rang ») et à quelle distance d'une jointure (« pli », en largeurs de pli)"""
    P=np.zeros(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',P); P=P.reshape(-1,3).astype(float); n=len(P); dos,rang,pli,pres=np.zeros(n),np.zeros(n),np.full(n,3.),np.full(n,9.)
    for c in cotes:
        w=np.array(B['hand_'+c][0]); q=(P-w)@-vers_paume(B,c); m=np.linalg.norm(P-w,axis=1)<.25*g; dos[m]=np.clip(q/(.010*g),-1,1)[m]
        for d in DOIGTS5:
            pal=vers_paume(B,c,d); l0=0.; J_=[0.]; X_=[]
            for i in(1,2,3): o,e=(np.array(B[f'{d}_0{i}_{c}'][k]) for k in(0,1)); l=np.linalg.norm(e-o); u=(e-o)/l; t=(P-o)@u; v=P-o-np.outer(t,u); r=np.linalg.norm(P-o-np.outer(np.clip(t,0,l),u),axis=1); X_.append((l0+t,v,r,u)); l0+=l; J_.append(l0)
            for i,(x,v,r,u) in enumerate(X_):
                k=(r<pres)&(r<.016*g)&((x>0)|(i>0)); p=nzv(pal-u*(pal@u)); pres[k]=r[k]; rang[k]=x[k]/g; pli[k]=np.min([np.abs(x[k]-j_) for j_ in J_[:3]],0)/(.011*g); dos[k]=-(v[k]@p)/np.maximum(np.linalg.norm(v[k],axis=1),1e-6)
    pli=np.maximum(pli,np.interp(pres,[.0105*g,.0135*g],[0,3]))      # entre deux doigts, plus de plis : le rang y saute d'un doigt à l'autre
    for a,b in(('dos',dos),('rang',rang),('pli',pli)): me.attributes.new(a,'FLOAT','POINT').data.foreach_set('value',b.astype('f4'))
def doux(t,sock,a,b,c,d): r=plage(t,sock,a,b,c,d); r.node.interpolation_type='SMOOTHSTEP'; return r
def attr(t,n): a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name=n; return a.outputs['Fac']
def jointures(t,k,H_,fonce,pas,partout,h,f=.42):
    """les plis en travers des doigts : serrés aux jointures, et tout le long quand la planche les montre (les serres du hibou)"""
    x=mth(t,'ADD',mth(t,'MULTIPLY',attr(t,'rang'),2*pi/pas),mth(t,'MULTIPLY',bruitr(t,70,2),5.)); o=plage(t,mth(t,'SINE',x),-1,1,0,1); w=mth(t,'MULTIPLY',mth(t,'MAXIMUM',doux(t,attr(t,'pli'),.35,1.15,1,0),doux(t,attr(t,'pli'),2.4,2.9,partout,0)),doux(t,attr(t,'dos'),-.35,.25,.25,1)); k=fonce(k,mth(t,'MULTIPLY',doux(t,o,0,.5,f,0),w),.55); H_.append((mth(t,'MULTIPLY',doux(t,o,0,1,-1,0),w),.55,h)); return k
def peau_main(nom,fi):
    """la peau des mains : les couleurs de celles de la planche (attribut « teinte »), et son grain — écailles, verrues, rides, bois, serres"""
    b,c,s=fi['peau']; m,t,p=nt(nom); a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='teinte'; k=a.outputs['Color']; mode=fi['mode']; H_=[]; fonce=lambda k,f,q=.55: mixc(t,f,k,mixc(t,1.,k,(q,q,q),'MULTIPLY')); g_=fi['main']
    if 'creux' in fi: k=mixc(t,mth(t,'MULTIPLY',doux(t,attr(t,'dos'),-.75,.20,fi['creux'][1],0),plage(t,bruitr(t,40,3),.25,.6,.9,1)),k,fi['creux'][0])      # le dedans de la main, plus clair
    if mode in('ecailles','serres'):      # des plaques arrondies, bord à bord, plus petites vers les doigts ; le joint à peine plus sombre
        for e_,f_,h_ in((95.,.60,.0022),(210.,.28,.0008)): v=plis(t,e_*1.3/g_,.35,(1,1,1.5) if mode=='serres' else (1,1,1)); k=fonce(k,doux(t,v,.0,.16,f_,0),.45); H_.append((doux(t,v,0,.22,0,1),.6,h_))
        k=fonce(k,plage(t,bruitr(t,34,3),.38,.62,.40,0),.58); k=jointures(t,k,H_,fonce,.0050,.75 if mode=='serres' else .25,.0020)
    if mode=='verrues':      # une peau mouillée, marbrée de brun, couverte de bosses de deux tailles
        k=mixc(t,plage(t,bruitr(t,22,4),.38,.58,.15,.85),k,(.135,.072,.022)); v=cellules(t,46); w=cellules(t,120); k=mixc(t,plage(t,w,.10,.50,.18,0),k,(.26,.20,.07)); k=mixc(t,plage(t,v,.10,.24,.7,0),k,(.190,.070,.030)); H_+=[(plage(t,v,.02,.32,1,0),.8,.0060),(plage(t,w,.0,.5,1,0),.7,.0022)]
    if mode=='rides':      # un cuir épais : de grands plis, des petits entre eux, et le givre de la planche
        for e_,l_,f_,h_ in((52.,.13,.42,.0020),(130.,.20,.30,.0010)): v=plis(t,e_*1.5/g_); k=fonce(k,doux(t,v,0,l_,f_,0),.52); H_.append((doux(t,v,0,l_*1.8,0,1),.55,h_))
        k=jointures(t,k,H_,fonce,.0052,.15,.0022)
        if 'givre' in fi: k=mixc(t,mth(t,'MULTIPLY',plage(t,bruitr(t,150,4),.54,.66,0,1),plage(t,bruitr(t,16,3),.48,.62,0,fi['givre'])),k,(.52,.47,.44))
    if mode=='bois':      # du bois sec : des fibres creusées dans le sens du doigt
        g=fibres(t,atan2(fi['poignet'][0]-fi['coude'][0],fi['coude'][1]-fi['poignet'][1]))
        for e_,z_,f_,h_ in((62.,.06,.95,.0060),(150.,.04,.55,.0022)): n=g(e_,z_); k=fonce(k,plage(t,n,.38,.55,f_,0),.22); H_.append((plage(t,n,.34,.60,0,1),.9,h_))
    L(t,creuse(t,k,.012,.45,s),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.70 if mode!='verrues' else .42; p.inputs['Specular IOR Level'].default_value=.35; relief(t,p,*H_); return m
def teint_mains(A,o):
    """chaque point de la main prend la couleur de la main peinte sur la planche, là où il se trouve au repos ; la paume reste claire, le dos écaillé"""
    from scipy.spatial import cKDTree; Q,C=A['mains_peintes']; me=o.data; P=np.zeros(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',P); P=P.reshape(-1,3); d,i=cKDTree(Q).query(P,k=40); w=np.exp(-(d/(d[:,:1]+.010))**2); w/=w.sum(1,keepdims=True); c=(C[i]*w[...,None]).sum(1); me.update(calc_edges=True); E=np.zeros(len(me.edges)*2,np.int32); me.edges.foreach_get('vertices',E); E=E.reshape(-1,2); n=np.bincount(E.ravel(),minlength=len(P))[:,None]
    grain_doigts(A['B'],me,A['fi_main']); l=c@A_(.3,.6,.1); cl=np.median(C@A_(.3,.6,.1)); c*=np.clip(np.maximum(l,cl*.75)/np.maximum(l,1e-4),1,3)[:,None]      # les griffes et les ombres de la planche n'y font pas de taches noires
    for _ in range(3): a=np.zeros_like(c); np.add.at(a,E[:,0],c[E[:,1]]); np.add.at(a,E[:,1],c[E[:,0]]); c=.5*c+.5*a/np.maximum(n,1)
    a=me.color_attributes.new('teinte','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[c*A['fi_ton'],np.ones(len(c))].astype('f4').ravel())
def racines(A,c,fi):
    """le vrai bout de chaque doigt, mesuré sur la peau (l'os, lui, passe à côté) : il s'affine et se referme en bourrelet autour de la griffe, qui en sort dans son axe ; rend, par doigt, (base, axe, côté du dos, rayon)"""
    P,W,N,B=A['P'],A['W'],A['N'],A['B']; us=np.zeros(len(P),bool); us[sorted({i for g,f in A['F'] if g=='body' for i in f})]=True; R={}
    for d in('thumb','index','middle','ring','pinky'):
        b=f'{d}_03_{c}'; o,e=np.array(B[b][0]),np.array(B[b][1]); u=nzv(e-o); k=np.flatnonzero(us&(W[:,N.index(b)]>.45)); Q=P[k]
        for _ in range(3):      # l'axe du doigt : par le milieu de deux tranches
            s=(Q-o)@u; L_=s.max(); T=[]
            for x0,x1 in((.30,.58),(.62,.90)): m=(s>L_*x0)&(s<L_*x1); q=Q[m]-np.outer((Q[m]-o)@u,u); q2=.5*(q.min(0)+q.max(0)); T.append(.5*q.mean(0)+.5*q2+u*(o@u*0+L_*(x0+x1)/2))
            u=nzv(.55*u+.45*nzv(T[1]-T[0])); o=T[1]-u*((T[1]-o)@u)
        s=(Q-o)@u; L_=s.max(); v=Q-o-np.outer(s,u); r=np.linalg.norm(v,axis=1); R0=float(np.quantile(r[(s>.40*L_)&(s<.66*L_)],.6)); rg=R0*fi.get('griffe_r',.62); sb=L_-.55*R0
        pal=vers_paume(B,c,d); pal=nzv(pal-u*(pal@u)); w=(v@pal)/np.maximum(r,1e-6); w=np.clip((w+.15)/.75,0,1); w=w*w*(3-2*w)      # 0 sur le dos, 1 côté pulpe
        g=np.interp(s,[.45*L_,sb-.15*R0,sb+.05*R0],[9.,1.45*rg,1.25*rg]); r2=np.minimum(r,np.where(s>sb,rg*np.interp(s,[sb,L_],[1.25,.45]),np.where(s<.45*L_,9.,g))); s2=np.where(s>sb,sb+(s-sb)*.16,s); r2=r2*(1-w)+r*w; s2=s2*(1-w)+np.where(s>sb,sb+(s-sb)*.80,s)*w      # le dos se referme sur la griffe, la pulpe dépasse dessous
        P[k]=o+np.outer(s2,u)+v*(r2/np.maximum(r,1e-6))[:,None]; R[d]=(o+u*(sb-.10*R0)-pal*(.34*R0),u,-pal,rg)
    return R
def griffes(A,X,fi):
    """une griffe au bout de chaque doigt : sa racine est prise dans la chair, elle sort dans l'axe du doigt puis se courbe vers la paume, en s'effilant"""
    O=[]; l=fi['griffe']*fi['main']/1.3
    if not l: return O
    m,t,p=nt('griffe'); a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='long'; k=ramp(t,a.outputs['Fac'],fi.get('corne',[(0,(.050,.039,.029)),(.18,(.026,.021,.017)),(.55,(.013,.011,.010)),(1,(.010,.009,.009))])); L(t,k,p.inputs['Base Color']); p.inputs['Roughness'].default_value=.30
    nv,na=(22,18) if FIN else (12,10)
    for c in 'lr':
        for d,(q,u,dos,r) in A['racines'][c].items():
            lg=l*(1.12 if d in('thumb','middle') else .86 if d=='pinky' else 1.); cote=np.cross(u,dos); V=[]; T=[]; x=q-u*1.1*r; th=0.; pas=(lg+1.1*r)/(nv-1)
            for i in range(nv):
                z=(i*pas-1.1*r)/lg; h=max(z,0); ry=r*(1-h**1.55)**.9*(1 if z>0 else 1+.34*z*lg/(1.1*r)) if h<1 else 0; ax=u*cos(th)-dos*sin(th); up=dos*cos(th)+u*sin(th)
                for j in range(na): f_=2*pi*j/na; V.append(x+cote*cos(f_)*max(ry,r*.03)*.86+up*(sin(f_)*max(ry,r*.03)*(1.06 if sin(f_)>0 else .88))); T.append(h)
                x=x+ax*pas; th+=(fi.get('courbe',.95)*pas/lg if z>-.05 else 0)
            F=[(i*na+j,i*na+(j+1)%na,(i+1)*na+(j+1)%na,(i+1)*na+j) for i in range(nv-1) for j in range(na)]+[tuple(range(na))[::-1],tuple((nv-1)*na+j for j in range(na))]
            me=bpy.data.meshes.new('griffe'); me.from_pydata([tuple(map(float,v)) for v in V],[],F); me.update(); me.attributes.new('long','FLOAT','POINT').data.foreach_set('value',np.array(T,'f4')); [setattr(f_,'use_smooth',True) for f_ in me.polygons]; me.materials.append(m); o=bpy.data.objects.new('griffe',me); bpy.context.scene.collection.objects.link(o); O.append(lie(o,A['arm'],f'{d}_03_{c}'))
    return O
def reporte(J0,W0,P):
    """chaque point de P prend les poids du point le plus proche de la surface légère (jamais ceux d'une étoffe voisine)"""
    b=arbre(J0['P'],J0['F']); T=J0['P'][J0['F']]; i=np.empty(len(P),int); q=np.empty((len(P),3)); f=b.find_nearest
    for j,p in enumerate(P.tolist()): h=f(p); i[j]=h[2]; q[j]=h[0]
    a,u,v=T[i,0],T[i,1]-T[i,0],T[i,2]-T[i,0]; w=q-a; s=lambda x,y:(x*y).sum(1); uu,uv,vv,wu,wv=s(u,u),s(u,v),s(v,v),s(w,u),s(w,v); d=np.maximum(uu*vv-uv*uv,1e-18); B=(vv*wu-uv*wv)/d; C=(uu*wv-uv*wu)/d; k=np.clip(np.stack([1-B-C,B,C],1),0,1); k/=k.sum(1,keepdims=True); return (W0[J0['F'][i]]*k[...,None]).sum(1)
# ---- le corps entier
def cree(nom,X):
    fi=dict(FICHES[nom]); A=anatomie(.75,.45,.6); A['pouce_enroule']=True; D=charge(nom,not LEGER); fi['H']=H=float(D['P'][:,2].max()); D['P'][:,0]-=fi['cx']*H/100; J0=charge(nom,False); J0['P'][:,0]-=fi['cx']*H/100
    J=articulations(fi,J0); ossature(A,J,fi); squelette(A); W0,gr,jup=poids(J0,J,fi,A['N'])
    W=W0 if LEGER else reporte(J0,W0,D['P'])      # les poids se calculent sur le modèle léger ; le fin les prend au plus proche de sa surface
    P,F=D['P'],D['F']; N=A['N']; mains=np.zeros(len(P),bool)
    for c,sg in(('l',1),('r',-1)):      # ses mains à elle s'arrêtent au poignet
        a,b=J['coude_'+c],J['poignet_'+c]; u=nzv(b-a); t,d=le_long(P,b,b+u*.16*H); loin=(P-b)@u; mains|=(loin>.004)&(((np.linalg.norm(P-b,axis=1)<.24*H)&(W[:,[N.index('hand_'+c),N.index('lowerarm_'+c)]].sum(1)>.35))|((d<fi.get('paume',.052)*H)&(loin<.2*H)))
    from scipy.sparse.csgraph import connected_components as cc; G_=graphe(P,F); l=cc(G_[~mains][:,~mains],directed=False)[1]; n=np.bincount(l); r=np.flatnonzero(~mains); pr=np.min([np.linalg.norm(P[r]-J['poignet_'+c],axis=1) for c in 'lr'],0); pm=np.full(len(n),9.); np.minimum.at(pm,l,pr); mains[r[(n[l]<.012*len(P))&(pm[l]<.24*H)]]=True      # les bouts de doigts restés seuls
    h_=D['C'][mains]; bleu=(h_[:,2]>h_[:,:2].max(1)*1.02)|D['camp'][mains]; A['mains_peintes']=(P[mains][~bleu],vive(lin(h_[~bleu]))); c=A['mains_peintes'][1]; q=np.argsort(c@A_(.3,.6,.1)); fi['peau']=tuple(tuple(np.median(c[q[int(a*len(q)):int(b*len(q))]],0)) for a,b in((.45,.75),(.85,.97),(.06,.18))); print('peau des mains',np.round(fi['peau'],3).tolist(),flush=True)
    k=~mains[F].all(1); ix=np.zeros(len(P),int); ok=np.unique(F[k]); ix[ok]=np.arange(len(ok)); Fk=ix[F[k]]; m0,m1=peinte('peinte_'+nom),peinte('camp_'+nom,True); X.equipe=[m1]; o=maille_peinte('corps',P[ok],Fk,D['C'][ok],D['camp'][ok],[m0,m1],nom_=nom); Wk=W[ok]
    for j,n in enumerate(N):
        q=np.flatnonzero(Wk[:,j]>.004)
        if len(q):
            g=o.vertex_groups.new(name=n); v=np.round(Wk[q,j],3)
            for u in np.unique(v): g.add(q[v==u].tolist(),float(u),'REPLACE')
    a=o.data.attributes.new('repos','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',P[ok].astype('f4').ravel()); md=o.modifiers.new('os','ARMATURE'); md.object=A['arm']; md.use_deform_preserve_volume=True; O=[o]
    X.main_c=peau_main('main_'+nom,fi); A['fi_ton']=fi.get('ton',1.15); A['fi_main']=fi['main']; la=[(J['poignet_'+c],nzv(J['poignet_'+c]-J['coude_'+c])) for c in 'lr']
    def garde(C,Dn): h=sum(Dn[n] for n in N if n.startswith(('hand','thumb','index','middle','ring','pinky'))); return (h+Dn['lowerarm_l']+Dn['lowerarm_r']>.6)&np.any([(np.abs((C-p)@u+.0)<.5)&((C-p)@u>-.030*fi['main'])&(np.linalg.norm(C-p,axis=1)<.35) for p,u in la],0)
    m_=peau(A,'main',garde,X.main_c,0,1 if not FIN else 2); O.append(m_); teint_mains(A,m_); O+=griffes(A,X,fi); A['O']=O; A['J']=J; A['fi']=fi; A['outils']={'trident':arme(nom,X,fi)}; A['gr']=gr; A['jup']=jup; return A
# ---- l'arme : la silhouette de l'image, gonflée (ronde pour la hampe, en lame pour le fer), peinte des deux côtés
PLAT={'croco':(.72,.62),'crapaud':(.74,.34),'hibou':(.70,.30),'morse':(.74,.50),'epouvantail':(.72,.62),'kappa':(.70,.34),'chauve':(.50,.34)}      # (au-dessus de cette hauteur, le fer : épais de tant par rapport à un rond)
def arme(nom,X,fi):
    """talon en 0, la hampe le long de Z, le fer en haut dans le plan XZ"""
    from scipy import ndimage as nd; from PIL import Image
    im=Image.open(f'{DOSSIER}/{nom}-arme.png').convert('RGBA'); pas=1 if FIN else 2; a=np.asarray(im).astype(float)/255; al=a[...,3]>.5; l,n=nd.label(al,np.ones((3,3))); t=nd.sum(al,l,range(1,n+1)); al=l==1+int(np.argmax(t)); y=np.flatnonzero(al.any(1)); x=np.flatnonzero(al.any(0)); a=a[y[0]:y[-1]+1,x[0]:x[-1]+1]; al=al[y[0]:y[-1]+1,x[0]:x[-1]+1]; h,w=al.shape; e=fi['arme']/h
    D=nd.distance_transform_edt(np.pad(al,3))[3:-3,3:-3]; c=np.array([D[i].argmax() if al[i].any() else -1 for i in range(h)],float); r=D.max(1); hz=1-np.arange(h)/h; f0,pl=PLAT[nom]; bas=hz<f0-.06; cm=np.median(c[bas]); k=np.abs(c-cm)<.05*h; c=np.interp(np.arange(h),np.flatnonzero(k&bas),c[k&bas]); c=nd.gaussian_filter1d(nd.median_filter(c,9),6); hb=int((1-(f0-.06))*h); c[:hb]=c[hb]
    Ro=nd.maximum_filter(D,footprint=np.ones((3,int(2*np.median(r[bas])+3)))); Ro=nd.gaussian_filter(np.maximum(Ro,D),2); Ro=np.maximum(Ro,D); ep=np.sqrt(np.clip(2*Ro*D-D*D,0,None)); m=st(hz,f0-.02,f0+.02)[:,None]; ep=ep*(1-m*(1-pl)); ep=nd.gaussian_filter(ep,.8)*al
    Y,Xx=np.mgrid[0:h:pas,0:w:pas]; q=al[::pas,::pas]; g=-np.ones(q.shape,int); g[q]=np.arange(q.sum()); xs=((Xx-c[Y[:,0]][:,None])*e)[q]; zs=((h-1-Y)*e)[q]; es=(ep[::pas,::pas]*e)[q]; n=len(xs); P=np.r_[np.c_[xs,-es,zs],np.c_[xs,es,zs]]; v=[g[:-1,:-1],g[:-1,1:],g[1:,1:],g[1:,:-1]]; k=np.all([u>=0 for u in v],0); v=[u[k] for u in v]; F1=np.r_[np.c_[v[0],v[3],v[2]],np.c_[v[0],v[2],v[1]]]; F=np.r_[F1,F1[:,::-1]+n]
    bord=q&~nd.binary_erosion(q,np.ones((3,3))); col=a[...,:3]
    if nom in('crapaud','epouvantail'): j=nd.distance_transform_edt((col.min(2)>.72)|~al,return_distances=False,return_indices=True); col=col[j[0],j[1]]      # le fond blanc vu entre les liens
    i2=nd.distance_transform_edt(~nd.binary_erosion(al,iterations=2),return_distances=False,return_indices=True); col=col[i2[0],i2[1]]; C=col[::pas,::pas][q]; C=np.r_[C,C]
    B_=np.flatnonzero(bord[q]); ix=np.arange(2*n); ix[B_+n]=B_; F=ix[F]; F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]; P[B_,1]=0; ok=np.unique(F); re=np.zeros(2*n,int); re[ok]=np.arange(len(ok)); P,F,C=P[ok],re[F],C[ok]
    mx,mn=C.max(1),C.min(1); d=np.maximum(mx-mn,1e-6); rr,gg,bb=C.T; hu=np.where(mx==rr,((gg-bb)/d)%6,np.where(mx==gg,(bb-rr)/d+2,(rr-gg)/d+4))*60; camp=(hu>212)&(hu<246)&(d/np.maximum(mx,1e-6)>.42) if nom in('crapaud','hibou') else np.zeros(len(P),bool); gris=(d/np.maximum(mx,1e-6)<.20)&(P[:,2]>fi['arme']*f0) if nom in('hibou','kappa') else np.zeros(len(P),bool)
    return maille_peinte('trident',P,F,C,camp,[peinte('arme_'+nom),next((m for m in X.equipe),None) or peinte('camp_a',True)],metal=np.maximum(metal_de(C)*~camp,gris*.9))
def monte(nom,T_):
    """ce qu'attend troupe.py : (X, A, C, outils, fiche)"""
    import gestes as G,troupe as TR; from commun import vide as _v; vide(); X=matieres_tenues(); X.equipe=[]; A=cree(T_['creature'],X); C=G.Corps(A); C.monture=None; C.cape_plus=0; C.epaulee=None; C.ecarts={}; O=A['outils']
    for o in O.values(): o.data.attributes.new('repos','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array([v.co for v in o.data.vertices],dtype='f4').ravel())
    h_={}; C.rayon=.02; C.hampe=lambda z:h_.setdefault(round(z,2),TR.manche_(O['trident'],round(z,2),.02)); C.gabarit=gabarit(A); return X,A,C,O,T_
def gabarit(A):
    """les gestes sont écrits pour un corps d'homme : les points où vont les mains suivent ici la carrure de la créature"""
    J=A['J']; kz=J['epaule_l'][2]/1.42; kx=J['epaule_l'][0]/.190; b=(np.linalg.norm(J['coude_l']-J['epaule_l'])+np.linalg.norm(J['poignet_l']-J['coude_l']))/.52
    def f(p):
        p=dict(p); q=lambda v:A_(v[0]*(.45+.55*kx),v[1]*(.5+.5*b)+J['epaule_l'][1]*.5,v[2]*kz)
        if 'main' in p: p['main']=tuple(q(p['main']))
        for c in 'lr':
            m=p.get('main_'+c)
            if m is not None and m[0]=='va': p['main_'+c]=(m[0],q(m[1]),*m[2:])
            if 'prise_'+c in p: p['prise_'+c]=p['prise_'+c]*kz
        return p
    return f
