# boreens_betes.py : les bêtes de guerre des Nordiques et leurs cavaliers : l'ours blanc cuirassé, l'élan, le renne.
# Les corps viennent de boreens_corps.py, cousus au squelette du cheval par montures_orques.py ; le harnais d'abord, le poil ensuite : il s'arrête sous le cuir et l'acier.
from boreens2 import *; from boreens import _joint; import boreens_corps as BK
import montures_orques as MO, montures_corps as MC, allures as AL, cheval as CH, cheval_corps as CC, porc as PO, mouvements3 as M3, harnais as HA
from montures_orques import tete_u,est_tete,q3,yeux_,feuille,dresse,peint
from harnais import selle,coud,matieres_monture,Coupe,voisins,Renes
from cavaliers import monte_; from orques import pointe
from fauves import dos_
from scipy.interpolate import PchipInterpolator as PCH
unit=PO.unit; bosses=PO.bosses; ICI=CC.S
MO.LUPINS.add('ours'); MO.OREILLE.update(ours=((.150,.075,.075),(.205,.060,.165))); MO.COUT.update(ours=((.98,1.26),(.90,1.14),(.66,.90)))
RAYONS=dict(ours={'pelvis':.40,'bassin':.37,'rein':.39,'cou1':.34,'cou2':.30,'cou3':.26,'tete':.17})
SELLES=dict(ours=dict(siege=(0,-.150,1.690),etrier=(.485,-.320,.930),garrot=(0,-.50,1.80)))
def installe(nom):
    f=f'{ICI}/perso/{nom}.npz'; neuf=max(os.path.getmtime(m.__file__) for m in(BK,MC))
    if not os.path.exists(f) or os.path.getmtime(f)<neuf: import subprocess; subprocess.check_call([sys.executable,BK.__file__,nom])
    AL.XAV,AL.XAR=BK.ECARTS[nom]; MO.installe(nom); M3.RAY.update(RAYONS.get(nom,{})); s=SELLES[nom]; M3.SIEGE,M3.ETRIER,M3.GARROT=(np.array(s[k],float) for k in('siege','etrier','garrot')); HA.ETRIER=M3.ETRIER
# ---- le corps nu, prêt à être harnaché
def bete_n(nom,X,robe):
    installe(nom); P,F,W,N=MO.corps_leger(nom); B=MO.os_monture(nom); H=dict(nom=nom,P=P.copy(),W=W,N=N,B={n:[a.copy(),b.copy(),p] for n,(a,b,p) in B.items()},Ft=F,F=[('body',tuple(map(int,f))) for f in F],I={'body':np.arange(len(P))}); arm=squelette(H); arm.name='squelette-'+nom
    m=MO.peau_bete(nom); o=peau(H,'robe',lambda C,D:np.ones(len(C),bool),m,0,0); o.modifiers['os'].use_deform_preserve_volume=False; nn=np.zeros_like(P); a,b,c=(P[F[:,i]] for i in range(3)); g=np.cross(b-a,c-a); [np.add.at(nn,F[:,i],g) for i in range(3)]; nn=unit(nn); C,S_=robe(P,nn); peint(o,C); sm=o.modifiers.new('lisse','CORRECTIVE_SMOOTH'); sm.factor=.5; sm.iterations=6; sm.rest_source='ORCO'
    from mathutils.bvhtree import BVHTree; H['bv']=BVHTree.FromPolygons([V(p) for p in P],[list(map(int,f)) for f in F]); OO=MC.OS[nom]; h=MC.tete_(OO); _,_,d=tete_u(nom,P[:1]); H.update(arm=arm,robe=o,tete=h,d=d,n=np.array([-d[1],d[0]]),O=[o],teinte=S_,m=m,harnais=[],sq=M3.SQ); return H
def T_(H,x,t,e): return P3(*q3(*H['tete'](t,e),x))
def tri(q): return np.array([v.co for v in q.data.vertices]),[tuple(f.vertices) for f in q.data.polygons]
# ---- poser une plaque ou une courroie sur la bête : des points de la peau, visés de l'extérieur vers un axe
def autour_c(H,s0): return lambda a,z:(P3(sin(a)*1.6,-(s0+cos(a)*1.6),z),P3(-sin(a),cos(a),0))         # autour de la verticale (s0) : a = 0 devant, + à gauche
def autour_t(H):      # autour de la tête : t le long du crâne, a = 0 au-dessus
    d,n=H['d'],H['n']
    def f(a,t): s,z=H['tete'](t,0.); u=P3(sin(a),-n[0]*cos(a),n[1]*cos(a)); return P3(0,-s,z)+u*.7,-u
    return f
def sol_(H,o,d):
    h=H['bv'].ray_cast(V(o),V(d))
    if h[0] is None: h=H['bv'].find_nearest(V(np.array(o)+np.array(d)*1.2))
    n=np.array(h[1]); return np.array(h[0]),(n if n@np.array(d)<0 else -n)
def nappe(H,G,dec,lisse=4,bombe=0.):
    """G[i][j] : les rayons ; rend les points à la hauteur dec au-dessus de la peau, adoucis, et leurs normales"""
    Q=np.array([[sol_(H,*r) for r in l] for l in G]); P,Nn=Q[:,:,0],Q[:,:,1]
    for _ in range(3): Nn[1:-1]=(Nn[:-2]+2*Nn[1:-1]+Nn[2:])/4; Nn[:,1:-1]=(Nn[:,:-2]+2*Nn[:,1:-1]+Nn[:,2:])/4
    Nn=unit(Nn.reshape(-1,3)).reshape(P.shape); P=P+Nn*dec
    for _ in range(lisse): P[1:-1]=(P[:-2]+2*P[1:-1]+P[2:])/4; P[:,1:-1]=(P[:,:-2]+2*P[:,1:-1]+P[:,2:])/4
    if bombe: n,m=P.shape[:2]; u,v=np.meshgrid(np.linspace(-1,1,m),np.linspace(-1,1,n)); P=P+Nn*(bombe*(1-u**2)*(1-v**2))[...,None]
    return P,Nn
def plaque(H,X,G,mat,dec=.034,ep=.012,bombe=.012,bord=None,rivets=0,r=.0085,poids=None,nom='plaque',lisse=5):
    """une plaque de fer gravée, son jonc, ses rivets"""
    P,Nn=nappe(H,G,dec,lisse,bombe); n,m=P.shape[:2]; o=grille(nom,[[tuple(p) for p in l] for l in P],mat); bro_(o,[(j/(m-1),1-i/(n-1)) for i in range(n) for j in range(m)]); e=o.modifiers.new('e','SOLIDIFY'); e.thickness=ep; e.offset=0; o=maille(o); T=np.concatenate([P[0],P[1:,-1],P[-1,::-1][1:],P[::-1,0][1:-1]]); NT=np.concatenate([Nn[0],Nn[1:,-1],Nn[-1,::-1][1:],Nn[::-1,0][1:-1]]); O=[o,tube('jonc',[tuple(p+q*ep*.4) for p,q in zip(T,NT)],r,bord or X.fer,ferme=True,res=2)]
    if rivets:
        l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(T,axis=0),axis=1))]; ce=P.reshape(-1,3).mean(0)
        for s in np.linspace(0,l[-1],rivets+1)[:-1]: i=int(np.searchsorted(l,s)); q=T[i]+(ce-T[i])/np.linalg.norm(ce-T[i])*.024; O.append(boule_('rivet',tuple(q+NT[i]*(ep*.6+bombe*.4)),.0085,X.fil,(1,1,1),1))
    f=poids or voisins(H); return [coud(H,_joint(nom,O),f)]
def courroie(H,X,R_,larg,mat=None,dec=.030,ep=.009,poids=None,boucle=None,clous=0,nom='courroie'):
    """une courroie de cuir le long des rayons R_ ; boucle : sa place, de 0 à 1"""
    P,Nn=nappe(H,[[r] for r in R_],dec,0); P,Nn=P[:,0],Nn[:,0]
    for _ in range(4): P[1:-1]=(P[:-2]+2*P[1:-1]+P[2:])/4
    tg=unit(np.gradient(P,axis=0)); co=unit(np.cross(tg,Nn)); U=np.linspace(-1,1,7); g=[[tuple(p+c*larg/2*u+q*(.004*(1-u*u)-.0016*(abs(abs(u)-.66)<.02))) for u in U] for p,q,c in zip(P,Nn,co)]; o=grille(nom,g,mat or X.cuirn); e=o.modifiers.new('e','SOLIDIFY'); e.thickness=ep; e.offset=0; O=[maille(o)]; l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    def ou(s): f=lambda A:np.array([np.interp(s*l[-1],l,A[:,k]) for k in range(3)]); return f(P),unit(f(tg)[None])[0],unit(f(Nn)[None])[0]
    for i in range(clous): p,_,q=ou((i+.5)/clous); O.append(boule_('clou',tuple(p+q*.007),.0085,X.laiton,(1,1,1),1))
    if boucle is not None:
        p,t_,q=ou(boucle); c=np.cross(t_,q); b=[tuple(p+q*.012+t_*larg*.62*np.sign(cos(a))*abs(cos(a))**.6+c*larg*.72*np.sign(sin(a))*abs(sin(a))**.6) for a in np.linspace(0,2*pi,25)[:-1]]; O+=[tube('boucle',b,larg*.085,X.laiton,ferme=True,res=2),tube('ardillon',[tuple(p+q*.016-t_*larg*.60),tuple(p+q*.017+t_*larg*.66)],larg*.055,X.laiton,res=2)]
        g=[[tuple(p+q*.011+t_*(larg*(.95+.22*j))+c*larg*.56*u) for u in(-1,0,1)] for j in(0,1)]; w=grille('passant',g,mat or X.cuirn); e=w.modifiers.new('e','SOLIDIFY'); e.thickness=.008; O.append(maille(w))
    return [coud(H,_joint(nom,O),poids or voisins(H))]
def ceint(H,s,z0=.30,z1=1.9,n=60,incl=0.):
    """les rayons d'une sangle qui fait le tour du tronc, à la longueur s"""
    return [(P3(cos(a)*1.4,-(s+incl*sin(a)),1.08+sin(a)*1.4),P3(-cos(a),0,-sin(a))) for a in np.linspace(z0,z1,n)]
# ---- les étoffes du dos
def tapis_n(H,X,s0,s1,l0,l1,mat,d,k,frange=None,n=22,m=20):
    """un pan de laine qui pend au flanc k, de l0 à l1 le long du corps ; ses lisières sont tissées"""
    c=dos_(H).setdefault('coupe',Coupe(H)); g=[[c.point(s0+(s1-s0)*i/(n-1),k*(l0+(l1-l0)*j/(m-1)),d+.007*(j/(m-1))**2*(1+sin(i*.9))) for i in range(n)] for j in range(m)]; o=drape(H,'tapis',g,mat,voisins(dos_(H)),.010); lez_(o,[((i/(n-1))*(s1-s0)*1.+5,(l1-l0)*(1-j/(m-1)),min(i,n-1-i)/(n-1)*(s1-s0)) for j in range(m) for i in range(n)]); return [o]
def toison_dos(H,X,s0,s1,long_,d=.026,n=30,m=49):
    """la peau de bête sous la selle, ses bords déchiquetés"""
    c=dos_(H).setdefault('coupe',Coupe(H)); R=np.random.default_rng(5); de=.86+.14*np.interp(np.arange(n),np.arange(0,n+3,3),R.random(len(np.arange(0,n+3,3)))); g=[[c.point(s0+(s1-s0)*i/(n-1),v*long_*(1-(1-de[i])*abs(v)**3)*(1-.22*abs(2*i/(n-1)-1)**4),d) for v in np.linspace(-1,1,m)] for i in range(n)]; return drape(H,'fondpoil',g,X.f_brun,voisins(dos_(H)),.012)
# ---- le poil : plus court sous le cuir, en touffes
def couvert_(H,O,l=.085):
    from mathutils.bvhtree import BVHTree; vs=[];fs=[]; dg=bpy.context.evaluated_depsgraph_get()
    for o in O: q,f=tri(o); b=len(vs); vs+=[V(p) for p in q]; fs+=[tuple(i+b for i in t) for t in f]
    bv=BVHTree.FromPolygons(vs,fs); return lambda P,n:np.array([bv.ray_cast(V(p),V(q),l)[0] is not None for p,q in zip(P,n)])
def pelage(H,X,regl,dru=1.,brin=.0013,var=.22,touffes=(.034,.84)):
    PO.Soies.CHROMA,PO.Soies.ETAL=.015,(.84,1.16); PO.Soies.VAR,PO.Soies.RACINE,PO.Soies.TOUFFES=var,.58,touffes; H['soies']=PO.Soies(regl,PO.matiere_soies(),dru=dru*float(os.environ.get('DRU','1'))*(2.8 if FIN else 1.)); mm=H['soies'].cu.materials[0].node_tree; [setattr(n_.inputs[0],'default_value',.36) for n_ in mm.nodes if n_.type=='MIX_SHADER']; H['soies'].gros(float(os.environ.get('BRIN',brin*(.58 if FIN else 1.)))); H['O'].append(H['soies'].ob); PO.Soies.VAR,PO.Soies.RACINE,PO.Soies.TOUFFES,PO.Soies.CHROMA,PO.Soies.ETAL=1.,.72,None,.05,(.70,1.28); print('poils :',H['soies'].n)
# ---- l'ours blanc
def oreille_ronde(L_,l,creux,mat,n=15,m=11,epais=.012):
    """une petite oreille ronde, creuse devant : un disque sur un pied"""
    vs=[]
    for i in range(n):
        t=i/(n-1); w=l*(max(0,1-((t-.52)/.48)**2)**.5 if t>.52 else .82+.18*sin(pi/2*t/.52))+.0015
        for j in range(m): h=j/(m-1)*2-1; vs.append((h*w,creux*(1-h*h)*(1-.35*t)-.012*t*t,L_*t))
    o=objet('oreille',vs,[(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j) for i in range(n-1) for j in range(m-1)],mat); s=o.modifiers.new('e','SOLIDIFY'); s.thickness=epais; s.offset=0; return maille(o)
def robe_ours(P,n):
    x,s,z=P[:,0],-P[:,1],P[:,2]; u,w,_=tete_u('ours',P); te=est_tete('ours',P); g=bosses(P,7)*.5+bosses(P,17,3.)*.35; k1=len(P); T=lambda c:np.tile(np.array(c,float),(k1,1))
    def mel(A,k,c): k=np.clip(k,0,1)[:,None]; A[:]=A*(1-k)+np.array(c)*k
    C=T((.74,.59,.43)); mel(C,te,(.74,.60,.45)); S_=T((.985,.785,.610)); mel(S_,st(g,-.2,.5)*.40*(1-te),(.985,.815,.655)); mel(S_,st(n[:,2]+.3*g,.35,.9)*(1-te)*.55,(.990,.820,.670)); mel(S_,st(-n[:,2]+.25*g,.10,.8)*.55,(.930,.715,.520)); mel(S_,(1-st(z+.08*g,.10,.62))*.30,(.930,.730,.540)); mel(S_,(1-st(z+.03*g,.02,.09))*.35,(.700,.540,.390)); mel(S_,te*.7,(.985,.815,.665))
    ax=np.abs(x); oe=np.exp(-(((u-.484)/.050)**2+((w-.036)/.0175)**2)**1.6)*(ax>.070)*te; mel(S_,oe*1.1,(.045,.034,.028)); mel(C,oe*1.2,(.018,.014,.012)); mel(S_,te*st(u,.70,.90)*.50,(.600,.510,.420)); mel(C,te*st(u,.70,.90)*.5,(.34,.29,.24)); tr=te*st(u,.915,.935)*st(w,-.056,-.044)*(1-st(ax,.056,.062)); mel(C,tr,(.011,.010,.010)); mel(S_,tr,(.015,.013,.012)); b=np.array(BK.BOUCHE); lw=np.interp(u,b[:,0],b[:,1]); li=te*np.exp(-((w-lw+.002)/.0095)**2)*st(u,.625,.665); mel(C,li*1.2,(.022,.016,.015)); mel(S_,li*1.1,(.045,.034,.028)); si=te*st(u,.95,.98)*(1-st(ax,.006,.012))*(w<-.03); mel(C,si,(.02,.015,.014)); return C,S_
def poil_ours(H,cou_):
    def f(P,n):
        x,s,z=P[:,0],-P[:,1],P[:,2]; u,w,d=tete_u('ours',P); te=est_tete('ours',P); un=np.ones(len(P)); o=0*un; ja=1-st(z,.42,.80); cu=st(-s,.40,.70)*st(z,.40,.80); cou=st(s,.30,.60)*(1-te); go=cou*st(-n[:,2]-.4*n[:,1],.1,.8); ve=st(-n[:,2],.3,.8)*(1-ja)
        lo=.074+.022*cou+.036*go+.030*ve+.022*cu; lo=lo*(1-ja)+(.070+.040*st(n[:,1],.1,.8)*st(z,.22,.42))*ja; pi_=st(-n[:,1]+.4*n[:,2],.1,.7); lo=np.where(z<.24,lo*st(z,.09+.03*pi_,.20+.02*pi_)+.018,lo); jo=te*st(-u,-.42,-.16); lo=lo*(1-te)+(.0085+.0115*st(-u,-.74,-.44)+.036*jo)*te; de=30000*(1+1.2*te)*(1+.25*ja)*(1-te*st(u,.915,.930)*st(w,-.060,-.046)*(1-st(np.abs(x),.056,.062)))*(1-.9*te*np.exp(-((w-np.interp(u,*np.array(BK.BOUCHE).T)+.002)/.007)**2)*st(u,.625,.665)); lo=lo*(.22+.78*st(np.min([np.linalg.norm(P-p-[0,.03,0],axis=1) for p in H['oreilles_p']],0),.055,.135)); de[z<.012]*=.05; re=.52+.14*cou+.12*go-.32*te-.02*ja
        cv=cou_(P,n); lo=np.where(cv,np.minimum(lo,.020),lo); re=np.where(cv,.10,re); de=np.where(cv,de*.45,de)
        se=np.stack([o,un,-.42-.50*np.abs(n[:,0])],1); jb=np.stack([o,un*.25,-un],1); av=np.stack([np.sign(x)*.10,un*.35,-un],1); t_=np.stack([np.sign(x)*.20,-d[0]*un,d[1]*un-.25],1); av_=st(-n[:,1],.25,.8)*(1-te)*(1-ja)
        for k,v in((ja,jb),(av_,av),(te,t_)): se=se*(1-k[:,None])+v*k[:,None]
        se=unit(se)
        for t in(.45,.8,1.1):
            k=~cv&cou_(P+se*(lo*t)[:,None]-n*.006,n); lo=np.where(k,np.minimum(lo,lo*t*.55+.008),lo); re=np.where(k,re*.5,re)
        doigt=st(-n[:,1]+.5*n[:,2],.0,.5)*(1-st(z,.085,.125)); lo=lo*(1-doigt)+.011*doigt; return de,lo,se,re
    return f
def truffe_m():
    m,t,p=nt('truffe-m'); p.inputs['Base Color'].default_value=(.013,.011,.011,1); p.inputs['Roughness'].default_value=.40; p.inputs['Specular IOR Level'].default_value=.55; relief(t,p,(bruitr(t,150,3,rug=.6),.55,.0020)); return m
def yeux_ours(H,iris,noir,pau,t=.482,e=.036,x=.112,r=.0205,regard=(.66,-.74,.10)):
    """l'œil en amande, tourné vers l'avant : le globe, la pupille, les paupières posées sur le globe, leur bord sombre"""
    O=[]
    for k in(1,-1):
        f=unit(np.array([k*regard[0],regard[1],regard[2]])); a=unit(np.array([-k*regard[1],regard[0],-regard[2]])); b=np.cross(a,f)*(1 if np.cross(a,f)[2]>0 else -1); p,_=sol_(H,T_(H,k*x,t,e)+f*.4,-f); c=p-f*r*.50; q=lambda az,el,R=1.:tuple(c+R*r*(f*cos(el)*cos(az)+a*cos(el)*sin(az)+b*sin(el)))
        O+=[lie(boule_('oeil',tuple(c),r,iris,(1,1,1),4),H['arm'],'tete')]; pu=[tuple(c+r*1.004*(f*cos(g)+(a*cos(h)+b*sin(h))*sin(g))) for g in np.linspace(.001,rad(25),4) for h in np.linspace(0,2*pi,21)[:-1]]; O.append(lie(objet('pupille',pu,[(i*20+j,i*20+(j+1)%20,(i+1)*20+(j+1)%20,(i+1)*20+j) for i in range(3) for j in range(20)],noir),H['arm'],'tete'))
        for sg,h in((1,.50),(-1,.42)):
            U=np.linspace(-1,1,17); bd=lambda u:sg*h*(1-abs(u)**2.2)+.10*(-u); g=[[q(u*1.08,bd(u)+(sg*1.35-bd(u))*v,1.07+.10*sin(pi*min(v*2.5,1))*(1-v)) for u in U] for v in np.linspace(0,1,7)]; O.append(lie(maille(grille('paupiere',g if sg>0 else g[::-1],pau)),H['arm'],'tete')); O.append(lie(maille(tube('cil',[q(u*1.08,bd(u),1.08) for u in U],lambda u:r*(.075+.055*sin(pi*u)),pau,res=2)),H['arm'],'tete'))
    return O
def ours(X):
    """l'ours de guerre nu : la peau, les yeux, les oreilles rondes, les griffes noires"""
    H=bete_n('ours',X,robe_ours); arm=H['arm']; O=H['O']; h,d,n=H['tete'],H['d'],H['n']; noir=m_uni('pupille-m',(.003,.0025,.0025),.06,0,.5); pau=m_uni('paupiere-m',(.020,.016,.014),.45); corne=cuir_('corne-m',(.030,.025,.022),.34,.5,.5); O+=yeux_ours(H,m_uni('iris-ours',(.260,.105,.032),.05,0,.4),noir,pau); H['oreilles']=[]; H['oreilles_p']=[]
    P,F=BK.truffe_ours(); tru=truffe_m(); O.append(lie(objet('truffe',[tuple(p) for p in P],[tuple(map(int,t)) for t in F],tru),arm,'tete'))
    for c,k in(('l',1),('r',-1)):
        p0,_=sol_(H,*autour_t(H)(k*1.22,-.085)); H['oreilles_p'].append(p0); ax=unit(np.array([k*.66,.10,.74])); fa=np.array([k*.34,-.92,.05]); fa=unit(fa-ax*(fa@ax)); lo=.158; a1=lie(dresse(oreille_ronde(lo,.066,.040,m_uni('oreille-m',(.50,.34,.26),.62),epais=.016),p0-ax*.040,ax,fa),arm,'oreille_'+c); q,f_=tri(a1); peint(a1,np.tile(np.array((.34,.25,.19)),(len(q),1))); O.append(a1)
        def rg(P_,n_,p0=p0,ax=ax,fa=fa,lo=lo): t=np.clip((P_-p0)@ax/lo,0,1); ded=(n_@fa)>.25; return np.where(ded,120000.,130000.),np.where(ded,.015,.020)*(1.1-.30*t)*np.where(ded,1.,1.),unit(np.tile(ax,(len(P_),1))+(P_-(p0+ax*(((P_-p0)@ax)[:,None])))*(6.)),np.where(ded,.30,.34)
        H['oreilles'].append((a1,q,f_,np.tile(np.array((.97,.80,.60)),(len(q),1)),rg))
    XV,XR=BK.ECARTS['ours']
    for c,k in(('l',1),('r',-1)):
        for g_,x,s in(('av',XV,.715),('ar',XR,-.425)):
            for e,ds in BK.DOIGTS: O.append(lie(pointe(P3((x+e)*k,-(s+ds+.004),.050),(0,-1,.02),.090,.0170,corne,-.62),arm,f'sabot_{g_}_{c}'))
    return H
def armure_ours(H,X):
    """le frontal, les trois plaques du poitrail, les courroies, la peau et les pans de laine, la selle à anneau"""
    X.g_plaque,X.g_masque,X.g_poitrail=(grave_('g_'+k,'nor-'+k,.72,.42,c=(.86,.86,.88),prof=.0048,vieux=.9) for k in('plaque','masque','poitrail')); X.laiton=metal_('laiton',(.60,.42,.18),.32,.45,patine=(.10,.06,.03),martele=.15,vieux=.9); X.jonc=metal_('jonc-n',(.46,.46,.48),.34,.55,patine=(.05,.045,.04),martele=.3,vieux=.95); X.laine_h=laine_epaisse('laine_h',cote=.070,l=.080); X.equipe+=[X.laine_h]; X.bride=X.cuirn; tete=lambda p:{'tete':1.}; O=[]; at=autour_t(H); ac=autour_c(H,.34); ligne=lambda f,A,B,n=16:[f(a,b) for a,b in zip(np.linspace(*A,n) if np.ndim(A[0])==0 and len(A)==2 else A,np.linspace(*B,n) if len(B)==2 else B)]
    # le frontal : d'une oreille à l'autre, en pointe entre les yeux
    G=[]; m=41; c0=PCH([0,.45,.72,1.0,1.3,1.62],[-.200,-.185,-.075,.000,.035,.060]); c1=PCH([0,.10,.24,.42,.66,.90,1.10,1.36,1.62],[.735,.690,.560,.462,.408,.392,.372,.290,.200])
    for i in range(24):
        v=i/23; l=[]
        for u in np.linspace(-1,1,m): b=abs(u)*1.62; l.append(at(u*1.62,float(c0(b)+(c1(b)-c0(b))*v)))
        G.append(l)
    de_=np.full((24,m,1),.017); de_[:,:,0]-=.011*np.linspace(0,1,24)[:,None]**2*np.exp(-(np.linspace(-1.62,1.62,m)/.30)**2)[None]; O+=plaque(H,X,G,X.g_masque,de_,.010,.0,bord=X.jonc,rivets=0,r=.0068,poids=tete,nom='frontal',lisse=2)
    for k in(1,-1): O+=courroie(H,X,[at(k*a,t) for a,t in zip(np.linspace(1.50,3.14,24),np.linspace(.105,.345,24))],.042,dec=.024,poids=tete,boucle=.46)+courroie(H,X,[at(k*a,t) for a,t in zip(np.linspace(1.74,2.30,10),np.linspace(.150,.070,10))],.038,dec=.034,poids=tete,boucle=.22)
    # le poitrail
    def pec(a0,a1,haut,bas,n=16,m=25): return [[ac(a0+(a1-a0)*(j/(m-1)),haut(a0+(a1-a0)*(j/(m-1)))+(bas(a0+(a1-a0)*(j/(m-1)))-haut(a0+(a1-a0)*(j/(m-1))))*i/(n-1)) for j in range(m)] for i in range(n)]
    hc=lambda a:.900+.115*(abs(a)/.66)**1.5; bc=lambda a:.575+.270*(abs(a)/.66)**.95; O+=plaque(H,X,pec(-.66,.66,hc,bc),X.g_poitrail,.056,.013,.014,bord=X.jonc,rivets=12)
    for k in(1,-1):
        hs=lambda a:1.045+.225*st(abs(a),.72,1.04)-.120*st(abs(a),1.10,1.46); bs=lambda a:.845-.015*st(abs(a),.72,1.0)+.165*st(abs(a),1.02,1.46); O+=plaque(H,X,pec(k*.72,k*1.46,hs,bs,16,18),X.g_plaque,.052,.013,.012,bord=X.jonc,rivets=8)
        O+=courroie(H,X,[ac(k*a,z) for a,z in zip(np.linspace(.58,.84,6),np.linspace(.925,.950,6))],.060,dec=.046)+courroie(H,X,[ac(k*a,z) for a,z in zip(np.linspace(1.40,1.98,12),np.linspace(1.075,1.020,12))],.056,dec=.040)+courroie(H,X,[ac(k*a,z) for a,z in zip(np.linspace(1.10,1.60,14),np.linspace(1.22,1.60,14))],.050,dec=.040)
    # les étoffes et la selle
    f=toison_dos(H,X,-.40,.40,.60,.030); O.append(f); H['peau_j']=f
    for k in(1,-1): O+=tapis_n(H,X,-.27,.27,.36,1.02,X.laine_h,.044,k)
    d_=dos_(H); se=selle(d_,X,X.selle,X.cuirn,haut=.62,dec=.060,quartier=.22); O+=se
    c=H['coupe'].point(.40,0,.0); O.append(coud(H,_joint('pommeau',[tube('anneau',[(cos(a)*.062,c[1]+.012*sin(a),c[2]+.205+.058*sin(a)) for a in np.linspace(0,2*pi,29)[:-1]],.0145,X.selle,ferme=True,res=3),tube('pied',[(0,c[1],c[2]+.06),(0,c[1],c[2]+.150)],.022,X.selle,res=3)]),lambda p:{'pelvis':1.}))
    from mathutils.bvhtree import BVHTree; q0,F0=H['P'],[tuple(map(int,t)) for t in H['Ft']]
    for o in O:
        if o.name.startswith(('tapis','quartier')): q,F_=tri(o); F0=F0+[tuple(i+len(q0) for i in t) for t in F_]; q0=np.concatenate([q0,q])
    d_=dict(d_,bv=BVHTree.FromPolygons([V(p) for p in q0],F0))
    for s,b in((.205,.42),(-.115,.42)):
        for k in(1,-1): O+=courroie(d_,X,[(P3(k*cos(a)*1.4,-s,1.10+sin(a)*1.4),P3(-k*cos(a),0,-sin(a))) for a in np.linspace(.42,-1.62,44)],.052,dec=.022,boucle=b)
    # derrière : la plaque de croupe et l'avaloire
    for k in(1,-1):
        R_=lambda s,l:(lambda p:(P3(k*1.5*sin(l)*1.,-s,1.15+1.5*cos(l)),P3(-k*sin(l),0,-cos(l))))(0); O+=plaque(H,X,[[R_(-.40-.21*i/9+.05*v*(1 if i<5 else -1)*0,.62+(.40-.10*(i/9))*(v+1)/2) for v in np.linspace(-1,1,12)] for i in range(10)],X.g_plaque,.046,.012,.010,bord=X.jonc,rivets=6,poids=voisins(d_)); O+=courroie(H,X,[R_(s,l) for s,l in zip(np.linspace(-.28,-.90,20),np.linspace(.78,1.52,20))],.050,dec=.038,boucle=.62,poids=voisins(d_))
    # l'attache des rênes, au bout des montants
    H['mors']={}; 
    for k in(1,-1): p,q=sol_(H,*at(k*1.98,.190)); p=p+q*.036; O.append(lie(maille(tube('anneau',[tuple(p+P3(0,.022*cos(a),.022*sin(a))) for a in np.linspace(0,2*pi,17)[:-1]],.0055,X.laiton,ferme=True,res=2)),H['arm'],'tete')); H['mors'][k]=p-P3(0,0,.022)
    return O
def dehors(q,F,c=1.1): return [t if (np.cross(q[t[1]]-q[t[0]],q[t[2]]-q[t[0]])@(q[list(t)].mean(0)*[1,0,1]-np.array([0,0,c])))>0 else t[::-1] for t in F]
def ours_de_guerre(X):
    H=ours(X); O=armure_ours(H,X); H['O']+=O; f=H['peau_j']; q,F=tri(f); F=dehors(q,F); P,Ft=H['P'],[tuple(t) for t in H['Ft']]; cv=couvert_(H,O)
    def rg(P_,n_): v=np.abs(P_[:,0]); lo=np.where(np.abs(P_[:,0])<.13,.022,.052); de=np.full(len(P_),26000.); se=np.stack([np.sign(P_[:,0])*.25,.25+0*v,-1+0*v],1); return de,lo,unit(se),np.full(len(P_),.46)
    pelage(H,X,[(H['robe'],P,Ft,H['teinte'],poil_ours(H,cv))]+H['oreilles']+[(f,q,F,np.tile(np.array((.225,.150,.095)),(len(q),1)),rg)],1.,.0015); return H
# ---- les cavaliers
def cavalier_ours(X):
    """le cavalier lourd : cotte de mailles, casque à lunettes, col d'ours brun, grande hache gravée ; sur l'ours de guerre"""
    matieres_boreens(X); lai=X.laine; matieres_monture(X); X.laine=lai; X.or_=X.acier; X.selle=cuir_('selle_n',(.052,.025,.013),.45,.5); borde(X.laine_b,.705,.770,3); blond=poil_('blond-n',(.30,.175,.075)); A=corps_nor(X,1.0,.62,'nor-guerrier'); zc=A['mes']['zc']; O=peau_s(A,X,True)+braies_n(A,X)+molletieres(A,X,'brun'); T=tunique_n(A,X,bas=.690); H_=haubert(A,X,bas=.790); O+=T+H_; B=appui([T[0],H_[1]]); O+=baudrier_n(A,X)+ceinture_n(A,X,B,long_=.16)+brassards_n(A,X,poil='brun')
    c=col_n(A,X,'brun',ouvre=.055); O+=c; bv=appui(c[:1]); zf=1.412+A['dz']; O+=[fibule(A,X,(k*.082,devant_(bv,k*.082,zf,-.12)-.050,zf),(k*.30,-1,.25),.036) for k in(1,-1)]+[lie(tube('chaine',[(x,min(devant_(bv,k*.082,zf,-.12) for k in(1,-1))-.056,zf-.006-.024*(1-(x/.082)**2)) for x in np.linspace(-.082,.082,13)],.0046,X.fil,res=2),A['arm'],'spine_03')]
    O+=casque_n(A,X)+visage(A,X)+BP.barbe(A,X,blond,.75,tresse=True)+[longs(A,X,blond,long=.17,zone=lambda a,e:(e<16)&(np.abs(a)>72)&(e>-30),n=240 if FIN else 80,front=88,fin_=-26,dehors=.020)]; A['outils']={'epee':hache_n(X,.80,1.12)}; H=ours_de_guerre(X); return monte_(A,H,X,O)
