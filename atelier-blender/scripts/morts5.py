# morts5.py : la cavalerie des morts — un cheval d'os (cheval_os.py) vêtu de cuir pourri, son harnais, et ses trois cavaliers.
from morts3 import *; from morts2 import *; from harnais import *; from harnais import _joint; from cavaliers import monte_,flamme_; from boreens_betes import plaque,courroie,autour_c,tapis_n,ceint
import cheval as CH, cheval_corps as CC, cheval_os as CO, allures as AL, morts as MO
from morts_matieres import plage as _pl
FIN=os.environ.get('PORTRAIT')=='1'
def peau_morte(nom='peau_morte',seche=(.080,.040,.023)):
    """ce qui reste de la peau : un cuir brun, tendu, troué, effiloché dans le sens du poil ; l'attribut « reste » dit combien il en reste (0 à 1)"""
    m,t,p=nt(nom); n=bruitr(t,9,5,(1.25,1.,.42),rug=.62); f=bruitr(t,46,4,(1.3,1.1,.16),rug=.7); h=math_(t,'ADD',math_(t,'MULTIPLY',n,.80),math_(t,'MULTIPLY',f,.20)); r=attr_(t,'reste'); d=math_(t,'SUBTRACT',r,h)
    L(t,plage(t,d,-.004,.006,0,1),p.inputs['Alpha']); q=lambda k:tuple(x*k for x in seche); k=ramp(t,f,[(.32,q(.42)),(.52,q(1.)),(.72,q(1.9))]); k=mixc(t,plage(t,bruitr(t,5,4),.45,.68,0,.7),k,(.040,.018,.011)); k=mixc(t,plage(t,d,.0,.05,.85,0),k,(.020,.009,.006)); L(t,creuse(t,k,.03,.7,(.012,.006,.004)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.74; p.inputs['Specular IOR Level'].default_value=.35; relief(t,p,(f,.7,.006),(n,.5,.012)); return m
def matieres_cheval(X):
    g={k:v for k,v in vars(X).items()}; matieres_monture(X); [setattr(X,k,v) for k,v in g.items()]; c=lambda n,k:sale_(cuir_(n,tuple(x*k for x in(.105,.050,.027)),.62,.7),.6); X.selle=c('selle_m',.42); X.bride=c('bride_m',.36); X.siege_m=c('siege_m',.60); X.peaum=peau_morte(); X.crinm=poil_('crin_m',(.0105,.0090,.0085)); X.corne_m=cuir_('corne_m',(.026,.020,.017),.48,.6,.4); X.housse_m=drap_mort('housse_m',l=.056,cote=.052,marge=.036,prof=.100,bande_=.055,trous=.55,graine=41.,effile=1.); X.toile_m=dechire_(sale_(feutre_(etoffe('toile_m',(.090,.066,.048),1.2,ombre=(.34,.32,.32),ech=11,rug=.97),.6),.6),prof=.140,bande_=.050,trous=.9,graine=43.,effile=1.2,large=.06); X.equipe+=[X.housse_m]; X.oeilletf=X.rouille2; return X
def os_cheval(H,X):
    """les os sculptés, chacun cousu à son articulation"""
    f=f'{CO.OS_.SORTIE}/os-cheval{"" if FIN else "-jeu"}.npz'; f if os.path.exists(f) else CO.sculpte(FIN); D=np.load(f); N=sorted({k.split('|')[0] for k in D.files}); P=[];F=[];K={k:[] for k in MO.ATTRS}; W={}; n0=0
    def doux(s,L_):      # L_ : (nom, début) de l'avant vers l'arrière
        R={}
        for i,(n,a) in enumerate(L_): b=L_[i+1][1] if i+1<len(L_) else -9.; w=(st(a+.03-s,0,.06) if i else np.ones(len(s)))*(1-st(b+.03-s,0,.06)); R[n]=w
        t=sum(R.values()); return {n:w/np.maximum(t,1e-6) for n,w in R.items()}
    for n in N:
        p=D[n+'|P'].astype(float); s=-p[:,1]; o=str(D[n+'|os']); P.append(p); F.append(D[n+'|F']+n0); [K[k].append(D[f'{n}|{k}'] if f'{n}|{k}' in D.files else np.zeros(len(p),'f4')) for k in MO.ATTRS]
        w={o:np.ones(len(p))} if o and n!='cotes' else {'cou1':1-st(s,.68,.80),'cou2':st(s,.68,.80)*(1-st(s,.88,.98)),'cou3':st(s,.88,.98)} if n=='cou' else doux(s,(('pelvis',9.),('rein',.06),('bassin',-.22),('queue1',-.79))) if n=='dos' else doux(s,(('pelvis',9.),('rein',.02)))
        for g,q in w.items(): W.setdefault(g,[]).append((n0,q))
        n0+=len(p)
    P=np.concatenate(P); F=np.concatenate(F); me=bpy.data.meshes.new('os-cheval'); me.from_pydata(P.tolist(),[],F.tolist()); me.update(); [me.attributes.new(k,'FLOAT','POINT').data.foreach_set('value',np.concatenate(K[k]).astype('f4')) for k in MO.ATTRS]; o=bpy.data.objects.new('os-cheval',me); bpy.context.scene.collection.objects.link(o)
    for g,l in W.items():
        vg=o.vertex_groups.new(name=g)
        for a,q in l:
            if (q>.999).all(): vg.add(list(range(a,a+len(q))),1.,'REPLACE')
            else: [vg.add([a+int(i)],float(q[i]),'REPLACE') for i in np.nonzero(q>.004)[0]]
    return habille(o,H['arm'],X.os,0,0)
def reste_(P):
    """où la peau tient encore : l'encolure par nappes, le poitrail, le flanc, la croupe ; presque rien sur les côtes, rien aux jambes ni à la tête"""
    s,z=-P[:,1],P[:,2]; r=np.zeros(len(P)); g=lambda a,b,c,d,e,f,v:np.maximum(r,v*st(s,a,b)*(1-st(s,c,d))*st(z,e,f)); r=g(.44,.56,1.00,1.08,1.02,1.12,.525); r=g(.44,.54,.74,.84,.98,1.08,.500); r=g(-.42,-.32,-.16,-.06,.92,1.02,.515); r=g(-.80,-.70,-.36,-.26,.92,1.10,.510); r=g(-.30,-.20,.34,.44,1.30,1.42,.500); r=np.maximum(r,.485*(1-st(z,.93,1.02))*st(z,.84,.86)*st(s,-.20,-.10)*(1-st(s,.34,.44))); return np.where(z<.93,r*st(z,.84,.92),np.maximum(r,.375*st(z,.93,.99)*(s<.95)))
def pans_peau(H,X):
    """les lanières de peau qui pendent : sous la gorge, au poitrail, sous le ventre, aux cuisses"""
    R=np.random.default_rng(12); G=[]
    def pose(s,z,k,l,w,g): q=H['bv'].ray_cast(V((k*.8,-s,z)),V((-k,0,0))); p=np.array(q[0]) if q[0] is not None else P3(0,-s,z); G.append(maille(lambeau_m('pan-peau',p-np.array((k*.014,0,0)),(k*.06,R.uniform(-.1,.25),-1),l,w,g,X.peaul)))
    for i,(s,z) in enumerate(((.98,1.74),(.92,1.62),(.86,1.52),(.80,1.42),(.76,1.32),(.94,1.68),(.72,1.20),(.62,1.06),(.52,.99))): pose(s,z,1 if i%2 else -1,R.uniform(.16,.30),R.uniform(.016,.034),i); pose(s-.03,z-.01,-1 if i%2 else 1,R.uniform(.12,.24),R.uniform(.014,.028),i+40)
    for i in range(9): s=.34-.075*i+R.uniform(-.02,.02); pose(s,.925+R.uniform(0,.04)+(.05 if i>6 else 0),1 if i%2 else -1,R.uniform(.10,.24),R.uniform(.014,.032),i+80)
    for i in range(7):
        for k in(1,-1): s=-.30-.065*i+R.uniform(-.02,.02); pose(s,1.12+R.uniform(-.05,.10),k,R.uniform(.16,.34),R.uniform(.018,.036),i+120+(k>0)*20)
    return [coud(H,_joint('pans-peau',G),lambda p,f=voisins(H):f(np.array((p[0],p[1],max(p[2],1.05)))))]
def lambeau_m(o,p,d,l,w,graine,mat):
    from morts4 import lambeau_; return lambeau_(o,p,d,l,w,graine,mat,(0,.10,-.15),.030,5,16)
def cheval_mort(X,crin=1.,oreilles=True):
    P,F,W,N=CH.corps_leger(); B=AL.os_du_cheval(); H=dict(P=P.copy(),W=W,N=N,B={n:[a.copy(),b.copy(),p] for n,(a,b,p) in B.items()},Ft=F,F=[('body',tuple(map(int,f))) for f in F],I={'body':np.arange(len(P))}); arm=squelette(H); arm.name='squelette-cheval'
    from mathutils.bvhtree import BVHTree; bv=BVHTree.FromPolygons([V(p) for p in P],[list(map(int,f)) for f in F]); H['bv']=bv; a_,b_=np.array(CC.OS['nuque']),np.array(CC.OS['nez']); d=(b_-a_)/np.linalg.norm(b_-a_); n=np.array([-d[1],d[0]]); hh=lambda t,e:a_+(b_-a_)*t+n*e; H['tete']=hh; H['d'],H['n']=d,n
    O=[os_cheval(H,X)]; o=peau(H,'peau-morte',lambda C,D:(C[:,2]>.80)&(D['tete']<.35),X.peaum,-.010,0); Q=np.array([v.co for v in o.data.vertices]); o.data.attributes.new('reste','FLOAT','POINT').data.foreach_set('value',reste_(Q).astype('f4')); o.modifiers['os'].use_deform_preserve_volume=False; O.append(o); H['robe']=o
    X.peaul=dechire_(sale_(cuir_('peaul',(.070,.034,.020),.72,.7),.5),prof=.060,bande_=.045,trous=.5,graine=45.,effile=1.3,cote=.010); O+=pans_peau(H,X)
    for c,k in(('l',1),('r',-1)):
        for g,x,s in(('av',AL.XAV,CC.OS['pince_av'][0]),('ar',AL.XAR,CC.OS['pince_ar'][0])): O.append(lie(CH.sabot(x*k,s,None,X.corne_m),arm,f'sabot_{g}_{c}'))
        s,z=hh(.255,.034); O+=[lie(boule_('oeil',(k*.072,-s,z),.0062,X.braise,(1,1,1),3),arm,'tete'),lie(boule_('halo',(k*.076,-s,z),.026,X.halo,(1,1,1),4),arm,'tete')]
        if oreilles: mo=X.oreil=getattr(X,'oreil',None) or CH.poil_ras('oreille-m',(.075,.044,.028),(.020,.012,.009)); O.append(lie(CH.oreille(k,mo,mo),arm,'oreille_'+c))
    H['crin']=X.crinm; O+=CH.crins(H,X,X.crinm,-1,1.15*crin,.62); H['O']=O; H['sq']=AL.Squelette(); return H
def jarretieres(H,X,haut=((.365,),(.400,))):
    """des sangles bouclées autour des canons"""
    O=[]
    for c,k in(('l',1),('r',-1)):
        for g,x,s,z in(('av',AL.XAV,.458,.350),('ar',AL.XAR,-.690,.400)):
            o=[revolution('sangle_c',[(.034,z-.020),(.038,z-.017),(.038,z+.017),(.034,z+.020)],X.bride,24,(1.,1.18))]+[tube('boucle',[(k*.0405+0,.016*cos(a),z+.019*sin(a)) for a in np.linspace(0,2*pi,17)[:-1]],.0036,X.rouille2,ferme=True,res=1),boule_('clou',(k*.040,-.024,z),.0045,X.rouille2,(1,1,1),1),boule_('clou',(k*.040,.026,z),.0045,X.rouille2,(1,1,1),1)]; o=_joint('jarretiere',o); o.data.transform(M.Translation((k*x,-s+.006,0))); O.append(lie(o,H['arm'],f'canon_{g}_{c}'))
    return O
def plastron_m(H,X,acier=None,bord=None):
    """la pièce de poitrail en fer gravé de ronces, en pointe, tenue par deux courroies cloutées"""
    r=autour_c(H,.42); G=[]
    for i,t in enumerate(np.linspace(0,1,13)):
        w=np.interp(t,[0,.25,.55,.85,1],[50,52,36,13,2]); G.append([r(np.radians(w*u),1.330+.035*abs(u)**2*(1-t)-.350*t+.05*abs(u)**1.5*(1-t)) for u in np.linspace(-1,1,25)])
    O=plaque(H,X,G,acier or X.grave_c,.026,.010,.010,bord or X.rouille2,rivets=22,r=.0075,poids=lambda p:{'pelvis':1.},nom='poitrail')
    for k in(1,-1): O+=courroie(H,X,[(P3(k*1.2,-(.64-.62*t),1.335-.02*t+.03*sin(pi*t)),P3(-k,0,0)) for t in np.linspace(0,1,18)],.050,X.bride,.036,clous=6,boucle=.35,nom='bricole')
    return O
def harnache_m(H,X,chanfrein=True,plastron=True,housse=.62,haut=.62,etoffe_=None):
    X.fil=X.rouille2; X.laiton=X.rouille2; m=etoffe_ or X.housse_m; s=(X.or_,X.cuirn); X.or_=X.rouille2; O=[]
    for k in(1,-1): O+=[use_lez(o) for o in tapis_n(H,X,-.44,.33,.02,housse,m,.018,k,n=34,m=28)]; O+=[use_lez(o) for o in tapis_n(H,X,-.50,.36,.02,housse+.10,X.toile_m,.006,k,n=34,m=28)]
    O+=selle(H,X,X.selle,X.rouille2,haut=haut,siege=X.siege_m,dec=.036)+sangles(H,X,X.bride,X.rouille2,poitrail=not plastron,avaloire=True,dec=.026 if plastron else .004)+bridon(H,X,X.bride,X.rouille2)+jarretieres(H,X)
    if chanfrein: O+=barde(H,X,X.grave_c,X.rouille2,oeil=(.255,.036),trou=.050,bas=.006)
    if plastron: O+=plastron_m(H,X)
    X.or_,X.cuirn=s; H['O']+=O; return H
def cavalier_mort(X):
    """le chevalier revenant, en harnois noir, sur son cheval d'os bardé"""
    matieres_revenant(X); matieres_cheval(X); X.grave_c=acier_ronces('grave_c',ech=.40); A=corps_revenant(X,1.0,.52); B=corps_mur(A,X); O=armure_noire(A,X); B2=B+appui([o for o in O if o.name.startswith(('faude','cuissot'))])
    for c in 'lr': O+=tassette(A,X,B2,c,X.grave,X.argentn,a0=-60,a1=58,bas=.300,ec=.030,n=15,lames=2,pointe=.050)
    O+=ceinture_m(A,X,B2,d=.050,langues=())+boucle_crane(A,X,B2,.066,mat=X.osacier)+manteau_mort(A,X,cape=False,bas=1.20)+heaume_roi(A,X)+[longs(A,X,X.cheveuxg,long=.24,zone=lambda a,e:(e<12)&(np.abs(a)>58)&(e>-32),n=700 if FIN else 170,front=74,fin_=-30,dehors=.050,onde=.012,ecart=.012,monte=.004)]
    ep=epee_revenant(X,1.24); ep.data.transform(M.Translation((0,0,-.27))); ep.name='epee'; A['outils']={'epee':ep}; H=harnache_m(cheval_mort(X),X); return monte_(A,H,X,O)
def archer_mort_monte(X):
    A=archer_mort(X); matieres_cheval(X); X.grave_c=acier_ronces('grave_c',ech=.40); H=harnache_m(cheval_mort(X,.9),X,chanfrein=False,plastron=False,housse=.56,haut=.40); return monte_(A,H,X,A['O'])
def eclaireur_mort(X):
    A=lancier_mort(X); matieres_cheval(X); X.grave_c=acier_ronces('grave_c',ech=.40); H=harnache_m(cheval_mort(X,1.1),X,chanfrein=False,plastron=False,housse=.50,haut=.34); b,g=X.bleu,X.galon; X.bleu=X.galon=sale_(etoffe('flamme_m',BLEU_M,1.2,ombre=(.26,.28,.40),ech=10,rug=.96),.7,(.034,.026,.024)); X.equipe.append(X.bleu); A['outils']['flamme']=flamme_(X); X.bleu,X.galon=b,g; return monte_(A,H,X,A['O'])
