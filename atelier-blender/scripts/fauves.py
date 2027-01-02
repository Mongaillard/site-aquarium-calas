# fauves.py : les bêtes des Solariens, finies. Le chacal dressé et le sphinx, qui se battent seuls ; le dromadaire et le cheval blanc, avec leurs cavaliers.
# Les corps viennent de fauves_corps.py, cousus au squelette du cheval par montures_orques.py ; les gestes, de fauves_gestes.py.
from soleil2 import *; from soleil import _joint,_devant
import montures_orques as MO, montures_corps as MC, fauves_corps as FC, allures as AL, cheval as CH, cheval_corps as CC, porc as PO, mouvements3 as M3, harnais as HA
from montures_orques import tete_u,est_tete,q3,yeux_,feuille,dresse,queue_,cousu_,peint,onglons
from harnais import tapis,selle,sangles,bridon,coud,drap_,matieres_monture,tete_uw,Coupe,voisins,drape,borde
from cavaliers import monte_,carquois_; import cavaliers_mages; from orques import pointe
unit=PO.unit; bosses=PO.bosses; ICI=CC.S
MO.LUPINS.add('chacal'); MO.COUT.update(chacal=((1.14,1.38),(1.10,1.30),(.82,1.04)),lion=((1.10,1.36),(1.04,1.26),(.76,.98)),dromadaire=((1.12,1.36),(1.08,1.30),(.84,1.04)))
MO.QUEUE.update(chacal=lambda u:.024+.024*sin(pi*min(1,u*1.05)),lion=lambda u:.030*(1-.42*u),dromadaire=lambda u:.024*(1-.45*u))
MO.OREILLE.update(chacal=((.058,-.020,.078),(.100,-.085,.340)),lion=((.10,.1,.1),(.12,.1,.2)),dromadaire=((.062,-.005,.052),(.135,-.10,.130)))
def installe(nom):
    f=f'{ICI}/perso/{nom}.npz'; neuf=max(os.path.getmtime(m.__file__) for m in(FC,MC))
    if not os.path.exists(f) or os.path.getmtime(f)<neuf: import subprocess; subprocess.check_call([sys.executable,FC.__file__,nom])
    AL.XAV,AL.XAR=FC.ECARTS[nom]; MO.installe(nom); M3.RAY.update(RAYONS.get(nom,{}))
RAYONS=dict(chacal={'pelvis':.17,'bassin':.15,'rein':.17,'cou1':.12,'cou2':.10,'cou3':.09,'tete':.10},lion={'pelvis':.25,'bassin':.23,'rein':.24,'cou1':.22,'cou2':.20,'cou3':.20,'tete':.24},dromadaire={'cou1':.13,'cou2':.10,'cou3':.09,'tete':.08})
def robe(nom,P,n):
    x,s,z=P[:,0],-P[:,1],P[:,2]; u,w,_=tete_u(nom,P); te=est_tete(nom,P)*(nom!='lion'); nz=n[:,2]; g=bosses(P,7)*.5+bosses(P,17,3.)*.35; k1=len(P); T=lambda c:np.tile(np.array(c,float),(k1,1))
    def mel(A,k,c): k=np.clip(k,0,1)[:,None]; A[:]=A*(1-k)+np.array(c)*k
    if nom=='chacal':   # noir de nuit, le poil fauve dessous : le ventre, le dedans des membres, les sourcils et le bout du poitrail
        C=T((.030,.024,.021)); S_=T((.046,.037,.034)); mel(S_,st(g,-.2,.5)*.55,(.074,.056,.046)); mel(S_,st(nz+.3*g,.35,.9)*(1-te)*.55,(.024,.021,.022)); fe=np.maximum.reduce([st(-nz+.25*g,.25,.85)*(z>.8),(1-st(np.abs(x)-.02*g,.06,.12))*(1-st(z,.95,1.12))*(z>.25)*.9,(1-st(z+.05*g,.16,.42))*.85,st(s,.62,.72)*(1-st(z,1.12,1.30))*(1-te)*.9]); mel(S_,fe*.85,(.300,.165,.070))
        mel(S_,te*st(-w,.020,.055)*st(u,.02,.15)*.80,(.290,.170,.080)); mel(S_,te*np.exp(-(((u-.285)/.045)**2+((w-.058)/.014)**2))*(np.abs(x)>.03),(.330,.190,.085)); oe=np.exp(-(((u-.335)/.055)**2+((w-.018)/.018)**2))*(np.abs(x)>.045)*te; mel(S_,oe*1.1,(.010,.008,.008)); mel(C,oe*1.2,(.006,.005,.005)); mel(C,te*st(u,.925,.955)*st(w,-.012,.002),(.008,.007,.008)); return C,S_,te*np.exp(-((w+.045)/.006)**2)*st(u,.42,.48)*.6
    if nom=='lion':   # fauve doré, le dos plus chaud, le dessous de crème
        C=T((.33,.20,.10)); S_=T((.545,.335,.150)); mel(S_,st(g,-.25,.5)*.5,(.640,.420,.205)); mel(S_,st(nz+.25*g,.35,.9)*.60,(.400,.215,.080)); mel(S_,st(-nz+.25*g,.10,.75)*.85,(.760,.590,.380)); mel(S_,(1-st(z+.05*g,.10,.42))*.55,(.720,.530,.310)); cr=criniere(P); mel(S_,cr,(.235,.115,.045)); mel(S_,cr*st(g,-.1,.5)*.6,(.360,.185,.070)); mel(C,cr,(.12,.065,.03)); mel(C,sous_collier(P),(.165,.072,.040)); return C,S_,0*z
    C=T((.30,.19,.11)); S_=T((.690,.480,.265)); mel(S_,st(g,-.25,.5)*.50,(.780,.570,.340)); bo=st(z+.05*g,1.50,1.72); mel(S_,bo*.65,(.430,.250,.115)); mel(S_,st(s,.30,.52)*st(z,1.02,1.22)*(1-te)*(1-st(s,.80,.95))*.45,(.400,.240,.120)); mel(S_,(1-te)*st(s,.55,.75)*st(-n[:,1]*0-nz,.0,.7)*.65,(.310,.180,.085)); mel(S_,(1-st(z+.06*g,.50,.95))*.70,(.690,.515,.320)); mel(S_,st(-nz,.35,.9)*(1-te)*(s<.5)*.5,(.700,.540,.350))
    for zz,ss in((.50,.468),(.80,.50),(.61,-.68)): ca=np.exp(-(((z-zz)/.045)**2+((s-ss)/.075)**2)**2)*(-n[:,1]>.25 if ss>0 else n[:,1]>.2); mel(S_,ca*.9,(.300,.215,.155)); mel(C,ca,(.270,.200,.150))
    mel(S_,te*st(-w,.02,.06)*.5,(.700,.550,.370)); oe=np.exp(-(((u-.275)/.065)**2+((w-.022)/.022)**2))*(np.abs(x)>.045)*te; mel(S_,oe*1.1,(.060,.036,.022)); mel(C,oe*1.2,(.030,.018,.012)); mel(C,te*st(u,.80,.95),(.300,.205,.150)); mel(S_,te*st(u,.82,.97)*.8,(.480,.345,.235)); na=te*np.exp(-(((u-.922)/.030)**2+((w-.023)/.010)**2))*(np.abs(x)>.018); mel(C,na*1.4,(.030,.018,.015)); mel(S_,na*1.4,(.030,.018,.015)); gu=te*np.exp(-((w+.067)/.009)**2)*st(u,.55,.62); mel(C,gu,(.060,.032,.026)); mel(S_,gu*.8,(.10,.055,.040)); return C,S_,gu*.8
def criniere(P):
    """du collier au poitrail et aux épaules : la crinière du sphinx, sous son collier d'or"""
    x,s,z=P[:,0],-P[:,1],P[:,2]; t=(s-.60)*.42+(z-1.735)*.91; g=bosses(P,9,2.)*.05; return st(t+g,-.66,-.52)*st(s+.35*(z-1.2)+g,.20,.36)*st(z+g,.84,1.00)
def sous_collier(P): s,z=-P[:,1],P[:,2]; return st((s-.60)*.42+(z-1.735)*.91,-.365,-.335)*st(s,.10,.16)
def regle(nom,gu,couvert=lambda P:0.):
    from scipy.spatial import cKDTree; ar,va=gu
    def f(P,n):
        x,s,z=P[:,0],-P[:,1],P[:,2]; u,w,d=tete_u(nom,P); te=est_tete(nom,P)*(nom!='lion'); un=np.ones(len(P)); o=0*un; ja=1-st(z,.70,1.0); nu=va[ar.query(P)[1]]; cu=st(-s,.36,.60)*st(z,.70,.96)*st(n[:,1],.0,.6)
        if nom=='chacal': cou=st(s,.34,.62)*(1-te)*st(z,1.10,1.24); lo=.022+.012*st(n[:,2],.3,.8)*(1-te); lo=lo*(1-ja)+.0085*ja+.012*cou+.016*cu; lo=lo*(1-te)+.0125*te; de=36000*(1+.8*te)*(1+.4*ja); de=de*(1-te*st(u,.92,.95)*st(w,-.02,-.004)); re=.22-.08*te+.08*cou
        elif nom=='lion': cr=criniere(P); lo=(.0125+.008*st(-n[:,2],.3,.8)*(1-ja)+.010*cu)*(1-cr)+(.115+.045*st(-n[:,1],.2,.9))*cr; de=36000*(1+.35*ja)*(1-.35*cr)*(1-sous_collier(P)); re=.15+.35*cr
        else:
            bo=st(z,1.54,1.76); go=(1-te)*st(s,.50,.78)*st(-n[:,2],.0,.6); lo=.017*(1-ja)+.0065*ja+.034*bo+.046*go+.020*st(s,.40,.60)*st(z,.98,1.08)*(1-st(z,1.12,1.22))*(np.abs(n[:,0])>.4); lo=lo*(1-te)+(.0125+.022*st(-u,-.10,.05))*te; de=30000*(1+.6*te)*(1+.35*ja)*(1-te*st(u,.88,.97)*.7); re=.20+.45*bo+.20*go
        de=de*(1-np.clip(nu*1.5,0,1)); de[z<.030]*=.1; de=de*(1-couvert(P)); se=np.stack([o,un,-.30-.45*np.abs(n[:,0])],1); jb=np.stack([o,un*.20,-un],1); av=np.stack([np.sign(x)*.10,un*.30,-un],1); t_=np.stack([np.sign(x)*.14,-d[0]*un,d[1]*un],1); cv=st(-n[:,1],.25,.8)*(1-te)*(1-ja)
        for k,v in((ja,jb),(cv,av),(te,t_)): se=se*(1-k[:,None])+v*k[:,None]
        return de,lo,unit(se),re
    return f
def bete(nom,X,dru=1.,housse=None):
    """la bête finie, comme montures_orques.monture : la peau, les yeux, les oreilles, la queue, les griffes, le poil"""
    installe(nom); P,F,W,N=MO.corps_leger(nom); B=MO.os_monture(nom); H=dict(P=P.copy(),W=W,N=N,B={n:[a.copy(),b.copy(),p] for n,(a,b,p) in B.items()},Ft=F,F=[('body',tuple(map(int,f))) for f in F],I={'body':np.arange(len(P))}); arm=squelette(H); arm.name='squelette-'+nom; O=[]
    m=MO.peau_bete(nom); o=peau(H,'robe',lambda C,D:np.ones(len(C),bool),m,0,0); o.modifiers['os'].use_deform_preserve_volume=False; nn=np.zeros_like(P); a,b,c=(P[F[:,i]] for i in range(3)); g=np.cross(b-a,c-a); [np.add.at(nn,F[:,i],g) for i in range(3)]; nn=unit(nn); C,S_,gu=robe(nom,P,nn); peint(o,C); sm=o.modifiers.new('lisse','CORRECTIVE_SMOOTH'); sm.factor=.5; sm.iterations=6; sm.rest_source='ORCO'; O.append(o); H['robe']=o
    from mathutils.bvhtree import BVHTree; from scipy.spatial import cKDTree; H['bv']=BVHTree.FromPolygons([V(p) for p in P],[list(map(int,f)) for f in F]); H['arm']=arm; OO=MC.OS[nom]; h=MC.tete_(OO); _,_,d=tete_u(nom,P[:1]); n=np.array([-d[1],d[0]]); H['tete']=h; T=lambda x,t,e:P3(*q3(*h(t,e),x))
    noir=m_uni('pupille-m',(.004,.003,.003),.08,0,.5); pau=m_uni('paupiere-m',(.010,.008,.008) if nom=='chacal' else (.110,.065,.040),.45); corne=cuir_('corne-m',(.035,.028,.024) if nom=='chacal' else (.20,.14,.095),.40,.5,.5); sous=lambda P_:0.
    if housse:   # sous la housse, pas de poil : rien ne perce l'étoffe
        s0,s1,lo=housse; H['coupe']=k_=Coupe(H); us=np.linspace(0,1,9); zb=[min(k_.point(s0+(s1-s0)*u,k*lo(u)*.93,0.)[2] for k in(1,-1)) for u in us]; sous=lambda P_:(-P_[:,1]>s0+.022)&(-P_[:,1]<s1-.022)&(P_[:,2]>np.interp((-P_[:,1]-s0)/(s1-s0),us,zb))
    regl=[(o,P,[tuple(f) for f in F],S_,regle(nom,(cKDTree(P),gu),sous))]; tri=lambda q:(np.array([v.co for v in q.data.vertices]),[tuple(f.vertices) for f in q.data.polygons])
    if nom!='lion':
        ch=nom=='chacal'; O+=yeux_(H,h,d,n,.333,.018,.0178,m_uni('iris-chacal',(.80,.34,.025),.10,0,.5),noir,pau,.36) if ch else yeux_(H,h,d,n,.275,.022,.0185,m_uni('iris-drom',(.055,.026,.012),.06,0,.3),noir,pau,.34); (x0,t0,e0),_=MO.OREILLE[nom]
        for c,k in(('l',1),('r',-1)):
            p0=T(x0*k,t0,e0); ax=unit(np.array([k*.20,.20,.95]) if ch else np.array([k*.62,.35,.62])); fa=np.array([k*.74,-.66,.05] if ch else [k*.55,-.70,.35]); fa=unit(fa-ax*(fa@ax)); lo,la=(.268,.080) if ch else (.115,.040); a1=lie(dresse(feuille(lo,la,.040 if ch else .026,m,.62,1.55),p0-ax*.030,ax,fa),arm,'oreille_'+c); q,f_=tri(a1); peint(a1,np.tile(np.array((.055,.036,.028) if ch else (.30,.20,.13)),(len(q),1))); O.append(a1)
            def rg(P_,n_,p0=p0,ax=ax,fa=fa,lo=lo): t=np.clip((P_-p0)@ax/lo,0,1); ded=(n_@fa)>.25; return np.where(ded,12000.,60000.),np.where(ded,.024,.013)*(1.1-.5*t),unit(np.tile(ax,(len(P_),1))+(P_-(p0+ax*(((P_-p0)@ax)[:,None])))*1.5),np.where(ded,.45,.16)
            regl.append((a1,q,f_,np.tile(np.array((.120,.072,.040) if ch else (.52,.36,.21)),(len(q),1)),rg))
    qo,Q,fq=queue_(nom,m); cousu_(qo,arm); peint(qo,np.tile(np.array(dict(chacal=(.03,.024,.022),lion=(.33,.20,.10),dromadaire=(.30,.19,.11))[nom]),(len(Q),1))); O.append(qo); q1=np.array(q3(*OO['queue1'])); lq=OO['queue1'][1]-OO['queue5'][1]; uq=np.clip((q1[2]-Q[:,2])/lq,0,1); de,l0,l1,bout,cb,cq=dict(chacal=(44000.,.044,.044,.55,(.018,.016,.017),(.075,.054,.042)),lion=(30000.,.016,.125,.80,(.050,.028,.018),(.545,.335,.150)),dromadaire=(28000.,.016,.110,.62,(.12,.070,.036),(.52,.35,.19)))[nom]; k=st(uq,bout,bout+.14)[:,None]; Sq=np.tile(np.array(cq,float),(len(Q),1))*(1-k)+np.array(cb)*k
    regl.append((qo,Q,fq,Sq,lambda P_,n_:(np.full(len(P_),de),l0+l1*(np.sin(pi*np.clip((q1[2]-P_[:,2])/lq+.10,0,1)) if nom=='chacal' else st((q1[2]-P_[:,2])/lq,bout-.04,bout+.12)),unit(np.array([0,.14,-1.])+n_*(.35 if nom=='chacal' else .16)),np.full(len(P_),.42))))
    XV,XR=FC.ECARTS[nom]
    if nom=='chacal':
        for c,k in(('l',1),('r',-1)):
            for g_,x,s,gr in(('av',XV,.580,.90),('ar',XR,-.570,.88)):
                for e,ds in((-.054,-.030),(-.019,.006),(.019,.006),(.054,-.030)): O.append(lie(pointe(P3(x*k+e*gr*k,-(s+ds+.036),.024),(0,-1,-.38),.036,.0080,corne,-.25),arm,f'sabot_{g_}_{c}'))
    if nom=='dromadaire':
        for c,k in(('l',1),('r',-1)):
            for g_,x,s in(('av',XV,.592),('ar',XR,-.560)): O+=[lie(pointe(P3((x+e)*k,-s,.036),(0,-1,-.30),.040,.0165,corne,-.15),arm,f'sabot_{g_}_{c}') for e in(-.028,.028)]
    H['soies']=PO.Soies(regl,PO.matiere_soies(),dru=dru*float(os.environ.get('DRU','1'))); H['soies'].gros(float(os.environ.get('BRIN','.0013'))); O.append(H['soies'].ob); print('poils :',H['soies'].n); H['O']=O; H['sq']=M3.SQ; return H
# ---- l'orfèvrerie des bêtes
def dos_(H):
    """la même bête, mais ses étoffes ne suivent que le tronc : la housse ne s'étire pas quand la patte se lève"""
    if 'dos' not in H:
        W=H['W'].copy(); N=list(H['N'])
        for j,b in enumerate(N):
            v='pelvis' if b.startswith(('omoplate','bras','avbras','canon_av')) else 'bassin' if b.startswith(('cuisse','jambe','canon_ar')) else None
            if v: W[:,N.index(v)]+=W[:,j]; W[:,j]=0
        H.setdefault('coupe',Coupe(H)); H['dos']={**H,'W':W}
    return H['dos']
def housse_(H,X,*a,**k): return tapis(dos_(H),X,*a,**k)
def collier_b(H,X,s0,z0,pente,rangs,dec=.040,larg=.048,q_=.16):
    """un large collier : des rangs d'or, de lapis et de turquoise autour de l'encolure"""
    nn=np.array(pente,float); nn/=np.linalg.norm(nn); O=[]
    for i,(m,l) in enumerate(rangs): t=i*larg; c=np.array([s0,z0])-nn*t; O.append(bande(H,'collier',(0,-c[0],c[1]),(0,-nn[0],nn[1]),l,m,dec-.0015*i,lambda C,D,c=c:(np.abs((-C[:,1]-c[0])*nn[0]+(C[:,2]-c[1])*nn[1])<q_)&(-C[:,1]>.10)&(C[:,2]>.92),groupes=('body',),epais=.012))
    return O
def disque_(X,r,pl=.35):
    """un petit soleil : un dôme d'or cerné de rayons, face à -Y"""
    O=[boule_('dome',(0,0,0),r*.52,X.or_,(1,pl,1),3)]+[objet('rayon',[(cos(a-w)*r*.55,.004,sin(a-w)*r*.55),(cos(a)*r*l,.0,sin(a)*r*l),(cos(a+w)*r*.55,.004,sin(a+w)*r*.55),(cos(a)*r*.58,-r*.10,sin(a)*r*.58)],[(0,1,3),(1,2,3),(0,3,2),(0,2,1)],X.or_,False) for i in range(16) for a,w,l in((2*pi*i/16,.17,1.05 if i%2 else .82),)]; return _joint('soleil',O)
def au_poitrail(H,X,o,s,z,dec): h=H['bv'].ray_cast(V((0,-s-.9,z)),V((0,1,0))); n=np.array(h[1]); n=n if n[1]<0 else -n; p=np.array(h[0])+n*dec; y=-V(n); z_=V((0,0,1)); z_=(z_-y*z_.dot(y)).normalized(); x=y.cross(z_); o.data.transform(M(((x[0],y[0],z_[0],p[0]),(x[1],y[1],z_[1],p[1]),(x[2],y[2],z_[2],p[2]),(0,0,0,1)))); return coud(H,o)
def au_flanc(H,X,o,k,s,z,dec):
    h=H['bv'].ray_cast(V((.9*k,-s,z)),V((-k,0,0))); n=np.array(h[1]); n=n if n[0]*k>0 else -n; p=np.array(h[0])+n*dec; y=-V(n); z_=V((0,0,1)); z_=(z_-y*z_.dot(y)).normalized(); x=y.cross(z_); o.data.transform(M(((x[0],y[0],z_[0],p[0]),(x[1],y[1],z_[1],p[1]),(x[2],y[2],z_[2],p[2]),(0,0,0,1)))); return coud(H,o)
def glands(H,X,t,long_,n=13,l=.085,mat=None,k_=(1,-1),s=None):
    """des glands de laine au bord du tapis"""
    O=[]; c=H.setdefault('coupe',Coupe(H)); s0,s1=s or t
    for k in k_:
        for i in range(n): u=(i+.5)/n; p=c.point(s0+(s1-s0)*u,k*(long_(u) if callable(long_) else long_),.018); O.append(tube('gland',[tuple(p),tuple(p+P3(k*.004,0,-l*.30)),tuple(p+P3(k*.003,0,-l))],lambda v:.0075+.0095*min(1,v*2.2),(mat or X.galon) if i%2 else X.or_,res=2))
    return [coud(H,_joint('glands',O))]
# ---- le chacal dressé : un large collier d'or et de lapis, une housse au bleu du camp, des anneaux aux pattes
def chacal(X):
    matieres_soleil2(X); matieres_monture(X); lo=lambda u:.40-.05*abs(2*u-1)**3; H=bete('chacal',X,housse=(-.36,.30,lo)); arm=H['arm']
    H['O']+=[housse_(H,X,-.36,.30,lo,X.housse,X.galon,d=.030,larg=2)]+glands(dos_(H),X,(-.36,.30),lo,11,.060)+sangles(H,X,X.cuirn,X.or_,poitrail=False,dec=.036)+collier_b(H,X,.660,1.560,(.62,.78),[(X.or_,.044),(X.bleu,.052),(X.or_,.022),(X.turquoise if hasattr(X,'turquoise') else X.cristal,.040),(X.or_,.040)],.034,.040)+[au_poitrail(H,X,disque_(X,.085),.70,1.26,.034)]+[au_flanc(dos_(H),X,disque_(X,.105),k,-.03,1.30,.052) for k in(1,-1)]
    for c in 'lr':
        for g,x,s in(('avbras',AL.XAV,.4645),('canon_ar',AL.XAR,-.689)): k=1 if c=='l' else -1; z=.62 if g=='avbras' else .44; O_=[tube('bague',[(x*k+cos(a)*r*1.0,-s+sin(a)*r,z+dz) for a in np.linspace(0,2*pi,21)[:-1]],e,m,ferme=True,res=2) for dz,r,e,m in((.018,.050,.010,X.or_),(0.,.050,.012,X.bleu),(-.018,.050,.010,X.or_))]; H['O'].append(coud(H,_joint('bracelet',O_)))
    return H
# ---- le sphinx : un lion au collier de pharaon ; la tête est celle du soldat, coiffée du némès, plus grande que nature
def tete_royale(H,X,ech=2.05,cou=(.805,1.830),z0=1.500,penche=0.):
    A=corps_sol(X,.70,.45,'sol-soldat'); avant=set(bpy.context.scene.objects); O=[peau(A,'peau-royale',lambda C,D:(D['head']+D['neck_01']>.25)&(C[:,2]>z0-.03),X.chair)]+list(nemes_(A,X,natte=True,flanc=.170,pans=False))+visage(A,X); q=mesures_tete(A)
    P=A['P']; me=P[np.abs(P[:,0])<.02]; me=me[me[:,2]<q['yeux']-.09]; me=me[me[:,2]>q['yeux']-.135]; y0=me[:,1].min(); zm=float(me[me[:,1].argmin(),2])-.012; O.append(tube('postiche',[(0,y0+.012,zm),(0,y0+.006,zm-.040),(0,y0-.002,zm-.090),(0,y0-.016,zm-.118)],lambda u:.0135+.0045*u-.010*max(0,u-.88)/.12,X.bleu,res=5)); O+=[tube('anneau',[(cos(a)*.0165,y0+.008-.09*0+sin(a)*.0165,zm-dz) for a in np.linspace(0,2*pi,17)[:-1]],.0032,X.or_,ferme=True,res=2) for dz in(.030,.055,.080)]
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); R_=[]; yc=float(q['cy']); T_=M.Translation((0,-cou[0],cou[1]))@M.Rotation(rad(penche),4,'X')@M.Scale(ech,4)@M.Translation((0,-yc,-z0))
    for o in O:
        if o.type not in('MESH','CURVE'): continue
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); me.transform(o.matrix_world); at=me.attributes.get('repos')
        if at is None: at=me.attributes.new('repos','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',np.array([v.co for v in me.vertices],dtype='f4').ravel())
        me.transform(T_); r=bpy.data.objects.new('royal-'+o.name.split('.')[0],me); bpy.context.scene.collection.objects.link(r); [setattr(f,'use_smooth',True) for f in me.polygons]; R_.append(lie(r,H['arm'],'tete'))
    v=next(r for r in R_ if r.name.startswith('royal-nemes-voile')); nu,nv=49,26; Q=np.array([p.co for p in v.data.vertices])[:nu*nv].reshape(nv,nu,3); ra=np.empty(len(v.data.vertices),'f4'); v.data.attributes['raie'].data.foreach_get('value',ra); ra=ra[:nu*nv].reshape(nv,nu)
    for bord in(slice(0,10),slice(nu-10,nu)):   # les deux pans : l'aile qui descend sur le collier, d'une seule étoffe
        G=[[tuple(p) for p in Q[-1,bord]]]; rr=[list(ra[-1,bord])]; k_=16; lo_=.36; xm=float(np.mean([p[0] for p in G[0]]))
        for j in range(1,k_):
            t=j/(k_-1); l=[]
            for p in G[0]: x=p[0]*(1-.10*t)+(xm-p[0])*.10*t; z=p[2]-lo_*t; h=H['bv'].ray_cast(V((x,-2.,z)),V((0,1,0)))[0]; y=min(p[1]-.02*t,(h[1] if h is not None else p[1])-.075); f=float(st(t,0,.45)); l.append((x,p[1]*(1-f)+y*f,z))
            G.append(l); rr.append([w-lo_*t/ech*RAIES for w in rr[0]])
        n0=len(G[0]); o=raies(grille('nemes-pan',G,X.nemes,False),rr); o.modifiers.new('e','SOLIDIFY').thickness=.010; R_+=[lie(o,H['arm'],'tete')]+[lie(maille(tube('bord-pan',b,.0085,X.or_,res=2)),H['arm'],'tete') for b in(G[-1],[l[0] for l in G],[l[-1] for l in G])]
    for o in O+[A['arm']]:
        try: bpy.data.objects.remove(o)
        except ReferenceError: pass
    return R_
def sphinx(X):
    matieres_soleil2(X); matieres_monture(X); lo=lambda u:.66-.10*abs(2*u-1)**3; H=bete('lion',X,housse=(-.50,.20,lo)); H['O']+=tete_royale(H,X); tq=X.turquoise if hasattr(X,'turquoise') else X.cristal
    H['O']+=collier_b(H,X,.60,1.735,(.42,.91),[(X.or_,.050),(X.bleu,.060),(X.or_,.026),(tq,.052),(X.or_,.026),(X.bleu,.060),(X.or_,.056)],.040,.050,.2)+[housse_(H,X,-.50,.20,lo,X.housse,X.galon,d=.026,larg=2,n=30,m=51)]+glands(dos_(H),X,(-.50,.20),lo,15,.080)+[au_flanc(dos_(H),X,disque_(X,.150),k,-.15,1.24,.045) for k in(1,-1)]
    for c in 'lr':
        k=1 if c=='l' else -1; x=AL.XAV*k; H['O'].append(coud(H,_joint('bracelet',[tube('bague',[(x+cos(a)*.073,-.462+sin(a)*.070,.345+dz) for a in np.linspace(0,2*pi,25)[:-1]],e,m,ferme=True,res=2) for dz,e,m in((.040,.012,X.or_),(.014,.014,X.bleu),(-.014,.014,X.bleu),(-.040,.012,X.or_))])))
    return H
# ---- le méhariste : corselet d'écailles, voile de lin, khépesh ; un dromadaire harnaché de bleu et d'or
def harnache_dromadaire(H,X):
    s=(M3.SIEGE,M3.ETRIER,M3.GARROT); M3.SIEGE=Vv_(0,-.185,1.640); M3.ETRIER=Vv_(.355,-.330,.900); M3.GARROT=Vv_(0,-.52,1.72); HA.ETRIER=M3.ETRIER; lo=lambda u:.62-.05*abs(2*u-1)**3
    O=[housse_(H,X,-.10,.47,lo,X.housse,X.galon,d=.018,larg=2,n=26)]+glands(dos_(H),X,(-.10,.47),lo,13,.095)+selle(H,X,X.cuirb,X.or_,haut=.75,siege=X.bleu,dec=.040,quartier=.20)+sangles(H,X,X.cuirn,X.or_,avaloire=False,pampilles=0,dec=.030)+MO.licol(H,X,'dromadaire',X.cuirb,X.or_)+collier_b(H,X,.985,1.215,(.42,.91),[(X.or_,.026),(X.bleu,.052),(X.or_,.026)],.022,.038,.12)+[au_flanc(dos_(H),X,disque_(X,.095),k,.36,1.20,.050) for k in(1,-1)]
    h=H['tete']; g=[]      # les glands du licol, et une boule d'or au front
    for k in(1,-1):
        for t,e in((.50,-.055),(.16,-.055)): s_,z=h(t,e); q=H['bv'].ray_cast(V((.5*k,-s_,z)),V((-k,0,0)))[0]; p=np.array(q)+P3(k*.016,0,0); g.append(tube('gland',[tuple(p),tuple(p+P3(k*.004,0,-.03)),tuple(p+P3(k*.004,0,-.115))],lambda v:.0085+.0125*min(1,v*2.2),X.bleu,res=2)); g.append(boule_('perle',tuple(p),.0165,X.or_,n=2))
    O.append(coud(H,_joint('glands',g),lambda p:{'tete':1.})); return O
def Vv_(*a): return np.array(a,float)
def mehariste(X):
    matieres_soleil2(X); matieres_monture(X); X.nemesb=raye_('nemesb',(.70,.65,.54),(.62,.40,.10)) if 0 else X.lin3; A=corps_sol(X,.84,.48,'sol-soldat'); zc=A['mes']['zc']; O=peau_s(A,X); J=shendyt(A,X,bas=.715,croise=False,evase=.02,amp=.026,d=.026); C_=corselet(A,X,X.ecailles,X.cuirn,.860); O+=J+C_+ceinture_b(A,X,d=.058,mat=X.bleu,larg=.080)+manches_ecailles(A,X,X.ecailles_m)+canon(A,X,X.or_,k0=.48)+jambieres(A,X,X.bronze)+sandales(A,X,False,X.cuirn)+nemes_(A,X,av=.034)+visage(A,X); A['outils']={'epee':khepesh(X)}
    H=bete('dromadaire',X,housse=(-.10,.47,lambda u:.62-.05*abs(2*u-1)**3)); H['O']+=harnache_dromadaire(H,X); return monte_(A,H,X,O)
# ---- l'archer monté : l'archère sur un cheval blanc, tapis bleu, panache et poitrail d'or
def panache_(H,X,n=7,l=.27):
    """un bouquet de plumes d'autruche au sommet de la tête, dans une douille d'or"""
    u,w,hh,d,nn=tete_uw(H); s,z=hh(.03,.085); p=np.array([0,-s,z]); O=[revolution('douille',[(.010,-.035),(.024,-.020),(.018,.012),(.030,.040),(.012,.044)],X.or_,16)]; O[0].data.transform(M.Translation(V(p)))
    for i in range(n):
        a=(i-(n-1)/2)*.30; m=X.bleu if i%2 else X.plume_b; e=np.array([sin(a),.10,cos(a)]); L_=l*(1-.18*abs(a)); g=[]
        for j in range(12): v=j/11; c=p+P3(0,0,.03)+e*L_*v+P3(0,.075*v*v,-.03*v*v*abs(a)); wd=.034*sin(pi*min(1,.10+v*.95))**.8+.002; sd=np.cross(e,[0,1,0]); sd/=np.linalg.norm(sd); g.append([tuple(c+sd*wd*q+P3(0,.010*abs(q)+.004*sin(q*9+j),0)) for q in np.linspace(-1,1,7)])
        f=grille('plume',g,m); f.modifiers.new('e','SOLIDIFY').thickness=.004; O.append(maille(f))
    return [coud(H,_joint('panache',O),lambda p:{'tete':1.})]
def archer_blanc(X):
    matieres_soleil2(X); matieres_monture(X); X.plume_b=etoffe('plume-b',(.82,.80,.74),.7,ombre=(.6,.6,.64)); A=corps_sol(X,.50,.40,'sol-archere','female',1.10); zc=A['mes']['zc']; O=peau_s(A,X,True); T=tunique_s(A,X,X.lin3,zc,X.or_,.16,.640,1.470); jette([o for o in T if o.name.split('.')[0] in('galon','jupe')]); O.append(T[0]); J=shendyt(A,X,bas=.660,mat=X.lin3,d=.026,amp=.050); O+=J+[drape_epaule(A,X,X.lin3)]; ce=ceinture_b(A,X,d=serre_(A,.044),mat=X.bleu,larg=.090,disque=0); jette(ce[1:]); O.append(ce[0])
    O+=[bande(A,'bandouliere',(0,0,1.262),SANGLE,.040,X.cuirn,.050,lambda C,D:(tors_(D)>.5)&(C[:,2]>1.0)&(C[:,2]<1.52),epais=.010),carquois_(A,X)]+brassard_lace(A,X)+bracelets(A,X,.40)[:4]+lacees(A,X); c=visages.coiffure(A,X.cheveux); O+=c+bandeau_(A,X,X.or_,[o for o in c if o.name.startswith('cheveux')],noeud=False,larg=.020)+visage(A,X); A['outils']=arc_soleil(X)
    H=CH.cheval(X,'blanc',long=.95); lo=lambda u:.70-.06*abs(2*u-1)**3; H['O']+=[housse_(H,X,-.40,.42,lo,X.housse,X.galon,larg=2)]+glands(dos_(H),X,(-.40,.42),lo,15,.085)+selle(H,X,X.cuirb,X.or_,haut=.50,siege=X.bleu,quartier=.13)+sangles(H,X,X.cuirn,X.or_,avaloire=True,pampilles=4)+bridon(H,X,X.cuirn,X.or_)+collier_b(H,X,.690,1.430,(.62,.78),[(X.or_,.034),(X.bleu,.052),(X.or_,.024),(X.turquoise if hasattr(X,'turquoise') else X.cristal,.036),(X.or_,.034)],.024,.038)+panache_(H,X)+[au_flanc(dos_(H),X,disque_(X,.110),k,-.24,1.18,.040) for k in(1,-1)]; return monte_(A,H,X,O)
# ---- une bête seule, comme une troupe : troupe.py et ombres.py la montent d'ici
class Seule(AL.Squelette):
    ecarts={}      # (une bête seule ne tient pas de bouclier : troupe.geste n'a rien à écarter)
    def __init__(s,H,nom): s.B=H['sq'].B; s.H=H; s.ray={**M3.RAY,**RAYONS.get(nom,{})}
    def poils(s): s.H['soies'].pose()
CORPS=dict(chacal=chacal,lion=sphinx)
def monte(nom,T_):
    if nom=='sam-renard': import samourais_renard; return samourais_renard.monte(T_)
    from commun import vide as v_; import commun; vide(); X=matieres_tenues()
    if T_['fauve']=='jaguar': import jungle_montures as JM; CORPS['jaguar']=JM.eclaireur_jaguar
    H=CORPS[T_['fauve']](X); return X,dict(O=H['O'],arm=H['arm']),Seule(H,T_['fauve']),{},T_
