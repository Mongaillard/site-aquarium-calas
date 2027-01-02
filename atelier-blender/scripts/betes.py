# betes.py : le gibier et le bétail finis. Le corps de betes_corps.py, cousu à un squelette de la même famille que celui du
# cheval (allures.py), avec sa robe, ses sabots fendus, ses yeux, ses oreilles, ses bois.
#   betes.py <cerf|biche|cochon> vues <geste> <instant> <sortie.png>     quatre vues de contrôle
#   betes.py <nom> essai <geste>[:direction.direction],… <sortie.png>    planche de contrôle d'un geste, sous la caméra du jeu
#   betes.py <nom> rendu <geste:direction.…>[;…]                         les images définitives, dans sortie/troupes/<nom>
from tenues import *; import allures as AL, gestes as G, cheval_corps as CC, betes_corps as BC, cheval as CH, porc as PO, cervides as CV
from math import pi,sin,cos
LEGER=False   # vrai : la même bête en peu de facettes, pour la vue à 360° (betes360.py)
ICI=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); st_=st
ECHELLE=dict(cerf=.80,biche=.70,cochon=.99)
PIVOTS=dict(cerf=((.08,1.28),(.08,1.34),(-.18,1.40)),cochon=((.05,.645),(.05,.715),(-.20,.785))); PIVOTS['biche']=PIVOTS['cerf']
ALLURES=dict(
 cerf={'pas':dict(foulee=1.42,appui=dict(av=.62,ar=.62),phase=dict(ar_l=0.,av_l=.25,ar_r=.50,av_r=.75),milieu=dict(av=.02,ar=.00),vol='pas'),
       'course':dict(foulee=2.75,appui=dict(av=.30,ar=.31),phase=dict(ar_l=0.,ar_r=.09,av_l=.40,av_r=.50),milieu=dict(av=.02,ar=.06),vol='galop')},
 cochon={'pas':dict(foulee=.75,appui=dict(av=.62,ar=.62),phase=dict(ar_l=0.,av_l=.24,ar_r=.50,av_r=.74),milieu=dict(av=.01,ar=.00),vol='pas')})
ALLURES['biche']=ALLURES['cerf']
AL.VOL_AV['pas']=[(.20,dict(om=3,bras=2,avbras=12,canon_av=34,paturon_av=30,sabot_av=14)),(.45,dict(om=-2,bras=8,avbras=-16,canon_av=54,paturon_av=30,sabot_av=10)),(.70,dict(om=-6,bras=5,avbras=-28,canon_av=32,paturon_av=14,sabot_av=5)),(.88,dict(om=-8,bras=-2,avbras=-24,canon_av=6,paturon_av=4,sabot_av=1))]
AL.VOL_AR['pas']=[(.22,dict(cuisse=4,jambe=26,canon_ar=-28,paturon_ar=32,sabot_ar=12)),(.45,dict(cuisse=-12,jambe=36,canon_ar=-38,paturon_ar=28,sabot_ar=10)),(.70,dict(cuisse=-22,jambe=24,canon_ar=-24,paturon_ar=12,sabot_ar=5)),(.88,dict(cuisse=-21,jambe=7,canon_ar=-7,paturon_ar=3,sabot_ar=1))]
_tronc_cheval=AL.tronc
def tronc(nom,t):
    if BETE is None: return _tronc_cheval(nom,t)      # (tant qu'aucune bête n'est installée, le cheval garde son trot et son galop : ce fichier peut n'être chargé que pour ses poils)
    w=2*pi*t; c=BETE=='cochon'
    if nom=='pas':
        if c: return dict(z=-.016+.008*cos(2*w),s=0.,tangage=1.0*sin(2*w+.4),roulis=2.6*sin(w+.3),lacet=1.2*sin(w),rein=0.,bassin=1.4*sin(2*w+1.6),cou=(5+1.5*cos(2*w-.9),2,0),tete=3+2.4*cos(2*w-1.3),tete_l=2.0*sin(w+.6),queue=(6*sin(2*w),0,0,0),queue_l=(16*sin(2*w),0,0,0),oreille=6*cos(2*w-1.5))
        return dict(z=-.030+.012*cos(2*w),s=0.,tangage=.8*sin(2*w+.4),roulis=1.4*sin(w+.3),lacet=.6*sin(w),rein=0.,bassin=1.0*sin(2*w+1.6),cou=(7+2.6*cos(2*w-.9),3+1.4*cos(2*w-1.1),1),tete=-4-3.4*cos(2*w-1.2),queue=(4*sin(2*w),0,0,0),queue_l=(6*sin(w),5*sin(w-.6),0,0),oreille=4*cos(2*w))
    a=2*pi*(t-.17); return dict(z=-.04+.115*cos(2*pi*(t-.86)),s=.02*sin(a),tangage=-6.5*cos(a+.35),roulis=0.,lacet=0.,rein=3*cos(2*pi*(t-.96)),bassin=9*cos(2*pi*(t-.96)),cou=(-1+5*cos(a+.2),-1+3*cos(a),-2+2*cos(a-.2)),tete=3+4*cos(a-.6),queue=(-58,-20,-8,0),queue_l=(5*sin(w),6*sin(w-.8),0,0),oreille=38.)
AL.tronc=tronc
def os_bete(nom):
    O=BC.OS[nom]; xav,xar=BC.ECARTS[nom]; p=lambda n,x=0:(x,-O[n][0],O[n][1]); P0,R0,B0=PIVOTS[nom]; q0=lambda a:(0,-a[0],a[1]); B={'Root':((0,0,0),(0,0,.2),None),'pelvis':(q0(P0),(0,-P0[0]-.36,P0[1]+.02),'Root'),'rein':(q0(R0),q0(B0),'pelvis'),'bassin':(q0(B0),(0,-O['queue1'][0],B0[1]-.04),'rein')}
    B.update({'cou1':(p('cou1'),p('cou2'),'pelvis'),'cou2':(p('cou2'),p('cou3'),'cou1'),'cou3':(p('cou3'),p('nuque'),'cou2'),'tete':(p('nuque'),p('nez'),'cou3')}); q=['queue%d'%i for i in range(1,6)]
    for i,(a,b) in enumerate(zip(q,q[1:])): B[a]=(p(a),p(b),'bassin' if i==0 else q[i-1])
    for c,k in(('l',1),('r',-1)):
        for x,L,par in((xav*k,[('omoplate','omoplate','epaule'),('bras','epaule','coude'),('avbras','coude','genou'),('canon_av','genou','boulet_av'),('paturon_av','boulet_av','couronne_av'),('sabot_av','couronne_av','pince_av')],'pelvis'),(xar*k,[('cuisse','hanche','grasset'),('jambe','grasset','jarret'),('canon_ar','jarret','boulet_ar'),('paturon_ar','boulet_ar','couronne_ar'),('sabot_ar','couronne_ar','pince_ar')],'bassin')):
            for n,a,b in L: B[f'{n}_{c}']=(p(a,x*(.75 if a in('omoplate','hanche') else 1)),p(b,x),par); par=f'{n}_{c}'
        h=BC.tete_(O); a,b=OREILLES[nom]; s,z=h(*a[1:]); s2,z2=h(*b[1:]); B['oreille_'+c]=((a[0]*k,-s,z),(b[0]*k,-s2,z2),'tete')
    return {n:(np.array(a,float),np.array(b,float),q) for n,(a,b,q) in B.items()}
OREILLES=dict(cerf=((.050,.075,.045),(.160,-.06,.13)),cochon=((.060,-.03,.03),(.21,-.17,.10))); OREILLES['biche']=OREILLES['cerf']
BETE=None
def installe(nom):
    """les allures parlent désormais de cette bête-là"""
    global BETE; BETE=nom; O=BC.OS[nom]; c=AL.c_; AL.OS=O; AL.XAV,AL.XAR=BC.ECARTS[nom]; AL.P0,AL.R0,AL.B0=(complex(*a) for a in PIVOTS[nom]); AL.os_du_cheval=lambda:os_bete(nom); AL._cache.clear(); AL.ALLURES=ALLURES[nom]
    AL.AV=dict(haut=c(O['omoplate']),epaule=c(O['epaule']),coude=c(O['coude']),genou=c(O['genou']),boulet=c(O['boulet_av']),couronne=c(O['couronne_av']),pince=c(O['pince_av'])); AL.AR=dict(hanche=c(O['hanche']),grasset=c(O['grasset']),jarret=c(O['jarret']),boulet=c(O['boulet_ar']),couronne=c(O['couronne_ar']),pince=c(O['pince_ar']))
# ---- la peau : le corps allégé, cousu aux os
COUTURE=dict(cerf=dict(cuisse=(1.16,1.38),bras=(1.10,1.27),tronc=(.76,.96)),cochon=dict(cuisse=(.53,.77),bras=(.47,.69),tronc=(.35,.49))); COUTURE['biche']=COUTURE['cerf']
def corps_leger(nom,n=26000):
    n=60000 if nom=='cochon' else 46000
    if LEGER: n=2900 if nom!='cochon' else 4200
    f=f'{ICI}/perso/{nom}-poids{"-360" if LEGER else ""}.npz'; src=f'{ICI}/perso/{nom}.npz'
    if not os.path.exists(src): import subprocess; subprocess.check_call([sys.executable,f'{ICI}/scripts/betes_corps.py',nom])
    if os.path.exists(f) and os.path.getmtime(f)>os.path.getmtime(src): d=np.load(f); return d['P'].astype(float),d['F'],d['W'].astype(float),[str(x) for x in d['N']]
    d=np.load(src); B=os_bete(nom); sc=bpy.context.scene; me=bpy.data.meshes.new('c'); me.from_pydata(d['P'].tolist(),[],d['F'].tolist()); o=bpy.data.objects.new('c',me); sc.collection.objects.link(o); m=o.modifiers.new('d','DECIMATE'); m.ratio=n/len(d['F']); m.use_symmetry=True; m.symmetry_axis='X'
    dg=bpy.context.evaluated_depsgraph_get(); m2=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=m2; ad=bpy.data.armatures.new('a'); arm=bpy.data.objects.new('a',ad); sc.collection.objects.link(arm); bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active=arm; bpy.ops.object.mode_set(mode='EDIT'); N=[b for b in CH.G_ordre(B) if not(b=='Root' or b.startswith(('oreille','sabot')) or b in('queue2','queue3','queue4'))]
    for b in N: e=ad.edit_bones.new(b); e.head,e.tail=V(B[b][0]),V(B[b][1])
    bpy.ops.object.mode_set(mode='OBJECT'); o.select_set(True); arm.select_set(True); bpy.context.view_layer.objects.active=arm; bpy.ops.object.parent_set(type='ARMATURE_AUTO'); P=np.array([v.co for v in m2.vertices]); F=np.array([tuple(p.vertices) for p in m2.polygons]); W=np.zeros((len(P),len(N))); g=[N.index(x.name) for x in o.vertex_groups]
    for i,v in enumerate(m2.vertices):
        for q in v.groups: W[i,g[q.group]]=q.weight
    vide_=W.sum(1)<1e-6; print('poids : sommets orphelins',int(vide_.sum()))
    if vide_.any(): from scipy.spatial import cKDTree; W[vide_]=W[~vide_][cKDTree(P[~vide_]).query(P[vide_])[1]]
    for c,k in(('l',1),('r',-1)): W[np.ix_(P[:,0]*k<-.02,[i for i,x in enumerate(N) if x.endswith('_'+c)])]=0
    from scipy.sparse import coo_matrix,diags; e=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]); A=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(P),)*2).tocsr(); A=((A+A.T)>0).astype(float); A=diags(1/np.asarray(A.sum(1)).ravel())@A; K=COUTURE[nom]
    for b in('cuisse','bras'): h=[i for i,x in enumerate(N) if x.startswith(b)]; W[:,h]*=(1-st_(P[:,2],*K[b]))[:,None]
    W/=np.maximum(W.sum(1,keepdims=True),1e-9); tr=st_(P[:,2],*K['tronc'])[:,None]
    for i in range(60): f_=.6 if i<6 else .6*tr; W=W*(1-f_)+(A@W)*f_
    s,z=-P[:,1],P[:,2]
    if nom!='cochon':   # l'encolure plie de partout, depuis le poitrail ; la tête est d'une pièce dès l'angle de la mâchoire
        a_=np.array(BC.CERF['cou1']); ax=np.array(BC.CERF['nuque'])-a_; lc=np.linalg.norm(ax); ax/=lc; q=(s-a_[0])*ax[0]+(z-a_[1])*ax[1]; r=(s-a_[0])*ax[1]-(z-a_[1])*ax[0]; q1=q+.73*r*(1-st_(q,.15,.60)); u,w,_=CV.reperes(P); c4=np.maximum(st_(q,.76,.90),st_(u,-.02,.14)*st_(w,-.24,-.13)*(z>1.6)); c=[np.ones(len(P)),st_(q1,-.06,.30),st_(q1,.22,.54),st_(q1,.46,.78),c4,np.zeros(len(P))]; c[3]=np.maximum(c[3],c4); c[2]=np.maximum(c[2],c[3]); c[1]=np.maximum(c[1],c[2])
        jb=[i for i,x in enumerate(N) if x.startswith(('omoplate','bras'))]; W[:,jb]*=(1-st_(q1,.06,.26))[:,None]; ch=[N.index(x) for x in('pelvis','cou1','cou2','cou3','tete')]; reste=1-W[:,[i for i in range(len(N)) if i not in ch]].sum(1); av=st_(s,.16,.30)
        for i,k in enumerate(ch): W[:,k]=W[:,k]*(1-av)+np.maximum(reste,0)*(c[i]-c[i+1])*av
    if nom=='cochon':   # une encolure courte et massive : chaque tranche suit son os, et la tête est d'une pièce dès l'angle de la mâchoire
        q=s-.27*(z-.72)*st_(s,.40,.62); jb=[i for i,x in enumerate(N) if x.startswith(('omoplate','bras'))]; W[:,jb]*=(1-st_(s,.48,.60))[:,None]; ch=[N.index(x) for x in('pelvis','cou1','cou2','cou3','tete')]; reste=1-W[:,[i for i in range(len(N)) if i not in ch]].sum(1); c=[np.ones(len(P)),st_(q,.32,.50),st_(q,.43,.60),st_(q,.52,.69),st_(q,.60,.75),np.zeros(len(P))]; av=st_(s,.26,.36)
        for i,k in enumerate(ch): W[:,k]=W[:,k]*(1-av)+np.maximum(reste,0)*(c[i]-c[i+1])*av
    W/=W.sum(1,keepdims=True); bpy.data.objects.remove(o); bpy.data.objects.remove(arm); np.savez_compressed(f,P=P.astype('f4'),F=F.astype('i4'),W=W.astype('f4'),N=np.array(N)); return P,F,W,N
def normales(P,F):
    n=np.zeros_like(P); a,b,c=(P[F[:,i]] for i in range(3)); g=np.cross(b-a,c-a); [np.add.at(n,F[:,i],g) for i in range(3)]; return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
def teinte_bete(nom,P,n):
    """la robe, point par point"""
    from mathutils import noise; b=lambda e,d=0.:np.array([noise.noise(V(p*e)+V((d,0,0))) for p in P]); g=b(9)*.045; x,s,z=P[:,0],-P[:,1],P[:,2]; ns,nz_=-n[:,1],n[:,2]; C=np.zeros((len(P),3)); O=BC.OS[nom]; so=st_; mel=lambda k,c:C.__setitem__(slice(None),C*(1-np.clip(k,0,1)[:,None])+np.array(c)*np.clip(k,0,1)[:,None])
    a_,b_=np.array(O['nuque']),np.array(O['nez']); d=(b_-a_)/np.linalg.norm(b_-a_); m=np.array([-d[1],d[0]]); u=((s-a_[0])*d[0]+(z-a_[1])*d[1])/np.linalg.norm(b_-a_); w=(s-a_[0])*m[0]+(z-a_[1])*m[1]
    f=nom=='biche'; roux=np.array((.265,.112,.040) if not f else (.285,.135,.056)); C[:]=roux; mel(so(b(3.1),-.3,.4)*.35,roux*.78)
    mel(so(nz_,.55,.95)*so(z,1.36,1.5)*(1-so(s,.40,.55))*.55,roux*.38)                                                                # la raie du dos
    mel(so(-nz_,.25,.85)*so(z,.70,.80)*(1-so(z,1.02,1.16))*(np.abs(s)<.62)*.85,(.46,.33,.205)); mel((1-so(np.abs(x),.045,.10))*(z>.62)*(z<1.12)*(np.abs(s)<.7)*.55,(.42,.30,.18))      # le ventre, le dedans des cuisses
    mel((1-so(z+g,.50,.86))*.62,(.150,.088,.050)); mel((1-so(z+g,.08,.20))*.6,(.075,.046,.030))                                       # le bas des membres
    fe=1-so(s,-.60,-.535); cu=so(-ns,.12,.45)*so(z,1.02,1.12)*(1-so(z,1.40,1.46))*fe; bord=so(-ns,-.02,.30)*so(z,.98,1.10)*(1-so(s,-.56,-.49)); mel(bord*.55,roux*.30); mel(cu,(.62,.47,.30))                      # le miroir : la tache claire de la croupe
    if not f: mel(so(s+z*.55,1.10,1.34)*(1-so(u,-.12,.10))*(z>1.05)*(s>.30)*.70,(.110,.052,.023))                                      # le cou du mâle, plus sombre
    te=(s>.66)&(z>1.62)&(u>-.15); mel(so(u,.05,.25)*te*.45,(.215,.125,.070)); mel(so(w,.018,.050)*so(u,.10,.35)*(1-so(u,.75,.86))*te*.55,roux*.42); mel(so(-w,.030,.075)*so(u,-.02,.14)*(1-so(np.abs(x),.030,.062)*(u<.40))*te*.70,(.50,.38,.26))           # la face, la gorge claire
    oe=np.exp(-(((u-.30)/.085)**2+((w-.020)/.034)**2))*(np.abs(x)>.035)*te; mel(np.clip(oe*1.1,0,.75),(.46,.33,.21)); mel(np.exp(-(((u-.43)/.05)**2+((w-.004)/.010)**2))*(np.abs(x)>.03)*te*.9,(.030,.018,.012))
    mel(so(u,.74,.80)*(1-so(u,.86,.90))*te*.75,(.48,.38,.28)); mel(so(u,.875,.915)*so(w,-.022,-.008)*te,(.018,.014,.013)); mel(so(u,.80,.88)*so(-w,.016,.030)*te*.9,(.60,.50,.39)); return C
# ---- les pièces
def lisse_maille(nom,anneaux,mat,ferme=True):
    """un manchon : une suite d'anneaux de points"""
    k=len(anneaux[0]); vs=[p for a in anneaux for p in a]; fs=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(len(anneaux)-1) for j in range(k)]
    if ferme: fs+=[tuple(range(k))[::-1],tuple(range((len(anneaux)-1)*k,len(anneaux)*k))]
    return objet(nom,vs,fs,mat)
def bois_de_cerf(k,mat):
    """une perche et ses andouillers : la base grenue, les pointes polies"""
    from scipy.interpolate import PchipInterpolator as Pc
    T=[([(.036,.770,1.995),(.062,.745,2.075),(.118,.700,2.18),(.185,.655,2.31),(.232,.640,2.45),(.246,.665,2.575),(.232,.710,2.68)],.0235,.0105),
       ([(.058,.750,2.065),(.074,.820,2.085),(.090,.895,2.125),(.092,.935,2.195)],.0150,.0028),([(.085,.728,2.120),(.112,.795,2.160),(.134,.852,2.225),(.136,.872,2.290)],.0135,.0028),
       ([(.208,.647,2.385),(.250,.715,2.425),(.272,.775,2.490),(.268,.795,2.555)],.0130,.0028),([(.236,.700,2.66),(.262,.715,2.735),(.266,.700,2.805)],.0110,.0025),([(.233,.708,2.67),(.212,.755,2.745),(.192,.770,2.815)],.0112,.0025),([(.244,.670,2.59),(.284,.640,2.665),(.300,.612,2.745)],.0105,.0025)]
    O=[]; R=random.Random(7)
    for j,(P,r0,r1) in enumerate(T):
        P=np.array(P); t=np.linspace(0,1,len(P)); m=(34 if j==0 else 18) if not LEGER else 11 if j==0 else 6; f=np.linspace(0,1,m); C=np.stack([Pc(t,P[:,i])(f) for i in range(3)],1); A=[]
        for i,c in enumerate(C):
            tg=C[min(i+1,m-1)]-C[max(i-1,0)]; tg/=np.linalg.norm(tg); a=np.cross(tg,(.2,1,.1)); a/=np.linalg.norm(a); b=np.cross(tg,a); q=f[i]; r=r0+(r1-r0)*q**(.85 if j==0 else .75); 
            if j==0 and i<3: r*=(1.42,1.30,1.05)[i]      # la meule, à la racine
            A.append([(k*(c[0]+(a[0]*cos(h)+b[0]*math.sin(h))*rr),-(c[1]+(a[1]*cos(h)+b[1]*math.sin(h))*rr),c[2]+(a[2]*cos(h)+b[2]*math.sin(h))*rr) for h in np.linspace(0,2*pi,11 if not LEGER else 6)[:-1] for rr in [r*(1+(.13*math.sin(h*3+i*.5)+R.uniform(-.05,.05))*(1-q)**.7)]])
        if k<0: A=[a[::-1] for a in A]
        O.append(lisse_maille('bois',A,mat))
    return O
def feuille(L_,l,creux,mat,base=.42,pointe=1.6,n=12,m=9,epais=.007,courbe=0.):
    if LEGER: n,m=6,5
    """une oreille : une feuille creuse, dressée le long de z, ouverte vers -y"""
    vs=[]
    for i in range(n):
        t=i/(n-1); w=l*(base+(1-base)*math.sin(pi*min(1,t*1.15+.02))**.9)*(1-t**pointe)**.75+.0015
        for j in range(m): h=(j/(m-1)*2-1); vs.append((h*w,-courbe*t*t+creux*(1-t*.75)*(1-h*h)-.002,L_*t))
    fs=[(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j) for i in range(n-1) for j in range(m-1)]; o=objet('oreille',vs,fs,mat); s=o.modifiers.new('e','SOLIDIFY'); s.thickness=epais; s.offset=0
    if not LEGER: u=o.modifiers.new('s','SUBSURF'); u.levels=u.render_levels=1
    return maille(o)
def dresse(o,p,axe,face):
    """pose un objet : son z le long de `axe`, son -y vers `face`"""
    z=V(axe).normalized(); y=-V(face); y=(y-z*y.dot(z)).normalized(); x=y.cross(z); o.data.transform(M(((x[0],y[0],z[0],p[0]),(x[1],y[1],z[1],p[1]),(x[2],y[2],z[2],p[2]),(0,0,0,1)))); return o
def onglons(x,s,mat,t=1.,gros=1.):
    """le sabot fendu : deux onglons pointus, plats dessous"""
    O=[]
    for e in(-1,1):
        n=14 if not LEGER else 7; pr=[(.0,1.0,1.0,.0),(.012,1.02,1.02,-.001),(.045*t,.98,.90,-.007*t),(.080*t,1.0,.80,-.012*t),(.112*t,1.0,.68,-.016*t),(.128*t,.70,.45,-.018*t)]; A=[]
        for z,rl,rs,dx in pr:
            A.append([(x+e*(.0150*gros+.002)+e*.0004+cos(a)*.0160*gros*rl,-(s-.050*t+dx+math.sin(a)*(.056 if math.sin(a)>0 else .040)*t*rs*(1.0 if math.sin(a)<=0 else 1.0-.22*abs(cos(a)))),z) for a in np.linspace(0,2*pi,n+1)[:-1]])
        O.append(lisse_maille('onglon',[a[::-1] for a in A],mat))
    return O
def oeil_(H,bv,arm,h,k,t,e,r,oeil,pau,d,n):
    s,z=h(t,e); q=bv.ray_cast(V((.4*k,-s,z)),V((-k,0,0))); ce=q[0]+V((-k*r*.45,0,0)); O=[lie(boule_('oeil',tuple(ce),r,oeil,(.9,1.15,.95),3 if not LEGER else 1),arm,'tete')]
    if LEGER: return O
    for h0 in(.55,-.70): pts=[tuple(ce+V((k*(r*.98-.35*abs(u)*r*1.35),-(d[0]*u*r*1.45),d[1]*u*r*1.45))+V((0,-m_*h0*r*.95*(1-u*u),mz*h0*r*.95*(1-u*u)))) for m_,mz in[(n[0],n[1])] for u in np.linspace(-1,1,9)]; O.append(lie(maille(tube('paupiere',pts,r*.22,pau,res=2)),arm,'tete'))
    return O
def touffes(nom,L_,mat,r,poids,arm,g):
    if LEGER: L_=[[q[0],q[2],q[5]] for q in L_]
    o=CH.fuseaux(nom,L_,mat,r,poids,arm,K=4 if not LEGER else 3,graine=g); o['meches']=1; return o
def bete(nom,X=None):
    installe(nom); P,F,W,N=corps_leger(nom); B=os_bete(nom); H=dict(P=P.copy(),W=W,N=N,B={n:[a.copy(),b.copy(),p] for n,(a,b,p) in B.items()},Ft=F,F=[('body',tuple(map(int,f))) for f in F],I={'body':np.arange(len(P))}); arm=squelette(H); arm.name='squelette-bete'; O=[]; coch=nom=='cochon'
    R=dict(poil=(.43,.195,.140) if coch else (.265,.112,.040)); m=CH.robe_(nom,R) if not coch else PO.peau_porc()
    if not coch: p=m.node_tree.nodes['Principled BSDF']; m.node_tree.links.remove(p.inputs['Roughness'].links[0]); p.inputs['Roughness'].default_value=.62; p.inputs['Sheen Weight'].default_value=.08; p.inputs['Specular IOR Level'].default_value=.28
    o=peau(H,'robe',lambda C,D:np.ones(len(C),bool),m,0,0); o.modifiers['os'].use_deform_preserve_volume=False; Q=np.array([v.co for v in o.data.vertices]); nn=normales(P,F); C,Sx=(CV.robe(nom,P,nn),)*2 if not coch else PO.robe(P,nn); a=o.data.color_attributes.new('robe','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[C,np.ones(len(C))].astype('f4').ravel()); sm=o.modifiers.new('lisse','CORRECTIVE_SMOOTH'); sm.factor=.5; sm.iterations=5; sm.rest_source='ORCO'; O.append(o); H['robe']=o
    from mathutils.bvhtree import BVHTree; bv=BVHTree.FromPolygons([V(p) for p in P],[list(map(int,f)) for f in F]); OO=BC.OS[nom]; h=BC.tete_(OO); a_,b_=np.array(OO['nuque']),np.array(OO['nez']); d=(b_-a_)/np.linalg.norm(b_-a_); n=np.array([-d[1],d[0]]); xav,xar=BC.ECARTS[nom]
    corne=cuir_('corne-bete',(.150,.095,.062) if coch else (.045,.032,.024),.45,.5,.4); oeil=m_uni('oeil-bete',(.012,.006,.004) if not coch else (.020,.010,.007),.05,0,.6); pau=m_uni('paupiere-bete',(.30,.135,.10) if coch else (.040,.022,.014),.5)
    ORE=[]
    for c,k in(('l',1),('r',-1)):
        for g,x,s in(('av',xav,OO['pince_av'][0]),('ar',xar,OO['pince_ar'][0])): O+=[lie(q,arm,f'sabot_{g}_{c}') for q in onglons(x*k,s,corne,.92 if not coch else .78,1. if not coch else 1.22)]
        O+=oeil_(H,bv,arm,h,k,.31,.018,.0205,oeil,pau,d,n) if not coch else [lie(q,arm,'tete') for q in PO.oeil(k,bv,LEGER)]
        (ox,ot,oe),(px,pt,pe)=OREILLES[nom]; s,z=h(ot,oe); s2,z2=h(pt,pe); p0=V((ox*k,-s,z)); ax=V((px*k,-s2,z2))-p0
        if coch:
            q=lie(PO.oreille(k,m,LEGER),arm,'oreille_'+c); O.append(q); ORE.append((q,k))
        else:
            ax=V((k*.60,.26,.76)); fa=(k*.85,-.62,.05)   # dressées, un peu en arrière, le cornet ouvert vers l'extérieur et l'avant : de tout côté, on voit une feuille
            mo=m_uni('oreille-cerf',(.170,.090,.048),.8,0,.25); mi=m_uni('oreille-dedans',(.36,.25,.18),.8,0,.2); q=lie(dresse(feuille(.225,.071,.048,mo,base=.46,pointe=2.1),tuple(p0),tuple(ax),fa),arm,'oreille_'+c); q2=lie(dresse(feuille(.204,.059,.042,mi,base=.46,pointe=2.1,epais=.003),tuple(p0+V(fa).normalized()*.0078+V((0,0,.004))),tuple(ax),fa),arm,'oreille_'+c); O+=[q,q2]; ORE+=[(q,(.205,.112,.060) if nom=='biche' else (.140,.076,.042),CV.regle_oreille(np.array(p0),False)),(q2,(.46,.37,.27),CV.regle_oreille(np.array(p0),True))]
    Rn=random.Random(4); rg=np.random.default_rng(5); poids_o=lambda i:{N[j]:float(W[i,j]) for j in np.argsort(-W[i])[:3] if W[i,j]>.05}
    def seme(sel,nb,lg,vers,r,mat,g,raide=.35):
        if LEGER: nb,r,lg=nb//(9 if lg>.025 else 60),r*2.3,lg*1.2   # (le poil ras du cochon : quelques brins seulement)
        i=rg.choice(np.flatnonzero(sel),nb); L_=[]; Wt=[]
        for j in i:
            p=P[j]+nn[j]*.002; di=nn[j]*raide+np.array(vers)+rg.normal(size=3)*.18; q=[p]; l=lg*Rn.uniform(.7,1.2)
            for kk in range(5): di=di+np.array([0,.02,-.16]); di/=np.linalg.norm(di); p=p+di*l/5; q.append(p)
            L_.append(q); Wt.append(poids_o(j))
        it=iter([w for w in Wt for _ in range(3 if LEGER else 6)]); pf=lambda p,u: next(it)   # les mèches sont lues dans l'ordre, six points chacune
        return touffes('toison',L_,mat,r,pf,arm,g)
    x_,s_,z_=P[:,0],-P[:,1],P[:,2]
    if coch:
        q0,bout=PO.queue(m,LEGER); O.append(lie(q0,arm,'queue1')); so_=poil_('soie',(.50,.36,.23)); tf=[]
        for i in range(26 if not LEGER else 6):
            p=np.array(bout); di=np.array([.5,.2,-.9])+rg.normal(size=3)*.30; q=[p]
            for kk in range(5): di=di+np.array([0,.02,-.25]); di/=np.linalg.norm(di); p=p+di*.011*Rn.uniform(.8,1.2); q.append(p)
            tf.append(q)
        O.append(touffes('bout',tf,so_,.0016 if not LEGER else .004,lambda p,u:{'queue1':1.},arm,9))
        if LEGER:   # de loin, quelques mèches dressées sur l'échine cassent le contour trop lisse
            e_=(nn[:,2]>.62)&(np.abs(x_)<.075)&(s_>-.50)&(s_<.62); no_=Sx.mean(1)<.16; O.append(seme(e_&~no_,1100,.030,(0,.9,-.10),.0019,so_,6,.16)); O.append(seme(e_&no_,500,.030,(0,.9,-.10),.0019,poil_('soie-sombre',(.062,.047,.038)),7,.16))
        if not LEGER:
            tri=lambda o:(np.array([v.co for v in o.data.vertices]),[tuple(f.vertices) for f in o.data.polygons]); L_=[(o,P,[tuple(f) for f in F],Sx,PO.regle_corps)]
            for q,k in ORE: a_,b_=tri(q); L_.append((q,a_,b_,np.tile(np.array((.60,.46,.31) if k<0 else (.10,.08,.065)),(len(a_),1)),PO.regle_oreille(q,k)))
            a_,b_=tri(q0); L_.append((q0,a_,b_,np.tile(np.array((.56,.42,.28)),(len(a_),1)),PO.regle_queue)); H['soies']=PO.Soies(L_,PO.matiere_soies()); O.append(H['soies'].ob); print('soies :',H['soies'].n)
    else:
        if nom=='cerf':
            bo=cuir_('bois-de-cerf',(.300,.190,.105),.55,.6,.7); [O.append(lie(q,arm,'tete')) for k in(1,-1) for q in bois_de_cerf(k,bo)]
            cr=poil_('criniere-cerf',(.088,.044,.023)); cou=(s_>.40)&(s_<.80)&(z_>1.08)&(z_<1.84)&(P@np.array([0,-1,0])*.9+(-P[:,2])*.5>-.42); LEGER and O.append(seme(cou&(nn@np.array([0,-1,-.35])>-.15),1300,.070,(0,.10,-.9),.0030,cr,6,.18))
        cl=poil_('queue-cerf',(.36,.215,.115)); Q=np.array([OO['queue%d'%i] for i in range(1,6)]); L_=[]
        for i in range(520 if not LEGER else 26):
            a=Rn.random()*.72; k4=a*4; j=min(3,int(k4)); b=Q[j]+(Q[j+1]-Q[j])*(k4-j); an=Rn.uniform(0,2*pi); w=.018*(1-a*.5); p=np.array([cos(an)*w*1.25,-b[0]+math.sin(an)*w,b[1]]); dd=Q[j+1]-Q[j]; dd=dd/np.linalg.norm(dd); di=np.array([cos(an)*.55,-dd[0]+math.sin(an)*.45,dd[1]]); q=[p]
            for kk in range(5): di=di*.75+np.array([0,-dd[0]*.4,dd[1]*.4]); di/=np.linalg.norm(di); p=p+di*.075*Rn.uniform(.8,1.2)/5*1.3; q.append(p)
            L_.append(q)
        def pq(p,u): k4=np.clip((OO['queue1'][1]-p[2])/(OO['queue1'][1]-OO['queue5'][1])*4,0,3.99); j=int(k4); return {f'queue{j+1}':1.}
        O.append(touffes('queue',L_,cl,.0026 if not LEGER else .016,pq,arm,9))
        if not LEGER:
            tri=lambda o:(np.array([v.co for v in o.data.vertices]),[tuple(f.vertices) for f in o.data.polygons]); L_=[(o,P,[tuple(f) for f in F],Sx,CV.regle(nom))]
            for q,te_,rg_ in ORE: a_,b_=tri(q); L_.append((q,a_,b_,np.tile(np.array(te_),(len(a_),1)),rg_))
            H['soies']=PO.Soies(L_,PO.matiere_soies()); O.append(H['soies'].ob); print('soies :',H['soies'].n)
    H['O']=O; H['sq']=AL.Squelette(); H['bv']=bv; H['arm']=arm; return H
def pose_bete(H,q):
    D,ph=H['sq'].pose(q); c=CH._C(); c.B=H['sq'].B; G.applique(H['arm'],c,D,ph); H['soies'].pose() if 'soies' in H else None; return D,ph
if __name__=='__main__':
    nom,mode=sys.argv[1:3]
    if mode in('essai','rendu','ombre'): import engins   # (en se chargeant, il vide la scène : avant de monter la bête)
    vide(); H=bete(nom)
    if mode=='vues':
        from PIL import Image; import betes_gestes as BG; ge,t,out=sys.argv[3],float(sys.argv[4]),sys.argv[5]; q=BG.pose(nom,ge,t); pose_bete(H,q); sc=eclaire(int(os.environ.get('ECH','16')),4,False); appoint(); reflets(sc); sc.cycles.use_denoising=True; s_=objet('sol',[(-6,-6,0),(6,-6,0),(6,6,0),(-6,6,0)],[(0,1,2,3)],m_uni('pre',(.115,.150,.040),.95),False); I_=[]; hc,la,ti=dict(cerf=(1.30,3.0,(.95,2.25,1.35)),biche=(1.1,2.6,(.95,1.85,1.0)),cochon=(.55,2.3,(.95,.70,.95)))[nom]
        for i,(an,el,z0,l_) in enumerate(((-90,6,hc,la),(-35,12,hc,la),(150,30,hc,la),(-58,8,ti[1],ti[2]),(-12,10,ti[1]-.08,ti[2]*.8),(180,14,hc+.1,la*.55))):
            if str(i) not in os.environ.get('VUES','0123'): continue
            a,e=map(math.radians,(an,el)); v=V((-math.sin(a)*cos(e),-cos(a)*cos(e),math.sin(e))); cd=bpy.data.cameras.new('c'); cd.type='ORTHO'; cd.ortho_scale=l_; co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); co.location=V((0,-.1 if i in(0,1,2,5) else -ti[0],z0))+v*12; co.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler(); sc.camera=co; sc.render.resolution_x=640; sc.render.resolution_y=600; f=f'{out}_{i}.png'; sc.render.filepath=f; bpy.ops.render.render(write_still=True); I_.append(Image.open(f).convert('RGB')); os.remove(f)
        q=Image.new('RGB',(640*min(2,len(I_)),600*((len(I_)+1)//2))); [q.paste(k,((i%2)*640,(i//2)*600)) for i,k in enumerate(I_)]; q.save(out); print('FINI')
    if mode=='bande':   # une allure vue de profil, à plusieurs instants : betes.py cerf bande <geste> <n> <sortie.png> [azimut]
        from PIL import Image; import betes_gestes as BG; ge,n_,out=sys.argv[3],int(sys.argv[4]),sys.argv[5]; az=float(sys.argv[6]) if len(sys.argv)>6 else -90; boucle=ge!='mort'
        sc=eclaire(6,4,False); appoint(); reflets(sc); sc.cycles.use_denoising=True; sc.render.use_persistent_data=True; objet('sol',[(-6,-6,0),(6,-6,0),(6,6,0),(-6,6,0)],[(0,1,2,3)],m_uni('pre',(.115,.150,.040),.95),False); la,hc=(3.1,1.15) if nom!='cochon' else (2.4,.55); a,e=math.radians(az),math.radians(5); v=V((-math.sin(a)*cos(e),-cos(a)*cos(e),math.sin(e))); cd=bpy.data.cameras.new('c'); cd.type='ORTHO'; cd.ortho_scale=la; co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); co.location=V((0,0,hc))+v*12; co.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler(); sc.camera=co; sc.render.resolution_x=320; sc.render.resolution_y=290 if nom!='cochon' else 190; I_=[]
        for i in range(n_): pose_bete(H,BG.pose(nom,ge,i/n_ if boucle else i/(n_-1))); f=f'{out}_{i}.png'; sc.render.filepath=f; bpy.ops.render.render(write_still=True); I_.append(Image.open(f).convert('RGB')); os.remove(f)
        c=min(n_,4); q=Image.new('RGB',(I_[0].width*c,I_[0].height*((n_+c-1)//c))); [q.paste(k,((i%c)*k.width,(i//c)*k.height)) for i,k in enumerate(I_)]; q.save(out); print('FINI')
    if mode in('essai','rendu','ombre'):
        import time,betes_gestes as BG; t0=time.time(); piv=bpy.data.objects.new('pivot',None); piv.scale=(ECHELLE[nom],)*3; bpy.context.scene.collection.objects.link(piv); H['arm'].parent=piv
        for o in H['O']: o.parent=piv
        if 'soies' in H: H['soies'].gros(float(os.environ.get('BRIN','.0011')))   # à la taille du jeu, un brin plus épais : la mèche se voit encore
        def met(g,i): pose_bete(H,BG.pose_image(nom,g,i)); bpy.context.view_layer.update()
        def tourne(k): piv.rotation_euler=(0,0,(int(k[:-1])+.5 if str(k).endswith('h') else int(k))*pi/4); bpy.context.view_layer.update()
    if mode in('essai','rendu'):
        from engins import terre; sc=eclaire(int(os.environ.get('ECH','14')),int(os.environ.get('COEURS','1'))); appoint(); reflets(sc); terre(); sc.render.use_persistent_data=True; sc.cycles.adaptive_threshold=.03; sc.cycles.max_bounces=4; sc.cycles.use_denoising=True; camera_jeu(sc,600,440,300,270,PXM*4)
    if mode=='essai':
        from PIL import Image; out=sys.argv[4]; r=[]
        for b in sys.argv[3].split(';'):
            g,ks=b.split(':'); g,_,i=g.partition('@'); met(g,int(i or 0))
            for k in ks.split('.'): tourne(k); sc.render.filepath=out+'_t.png'; bpy.ops.render.render(write_still=True); q=Image.open(out+'_t.png').convert('RGBA'); f=Image.new('RGBA',q.size,(104,128,52,255)); f.alpha_composite(q); r.append(f.convert('RGB').copy())
        S_=Image.new('RGB',(sum(q.width for q in r),r[0].height)); x=0
        for q in r: S_.paste(q,(x,0)); x+=q.width
        S_.save(out); os.remove(out+'_t.png'); print('FINI',S_.size,round(time.time()-t0),'s')
    if mode=='rendu':
        D_=f'{ICI}/sortie/troupes/{nom}'; os.makedirs(D_,exist_ok=True)
        for b in sys.argv[3].split(';'):
            g,ks=b.split(':')
            for i in range(BG.GESTES[nom][g]['n']):
                F=[(k,f'{D_}/{g}_{k}_{i:02d}.png') for k in ks.split('.')]; F=[q for q in F if not os.path.exists(q[1])]
                if not F: continue
                met(g,i)
                for k,f in F: tourne(k); sc.render.filepath=f[:-4]+'.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(f[:-4]+'.tmp.png',f)
        print('FINI',nom,sys.argv[3],round(time.time()-t0),'s')
    if mode=='ombre': from engins import ombres_portees; ombres_portees(nom,BG.GESTES[nom],lambda g,i:(tourne(0),met(g,i))); print('FINI ombre',nom)
