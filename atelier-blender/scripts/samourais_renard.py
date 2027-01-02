# samourais_renard.py : l'éclaireur des Samouraïs, un esprit renard blanc à neuf queues. Un collier de corde rouge, un grelot d'or, des papiers pliés ; des signes rouges peints sur le poil.
# Le corps a les membres articulés comme le cheval (fauves_corps.py) : il prend ses allures. Les neuf queues ont chacune deux os et se posent en éventail.
#   samourais_renard.py corps      refait le corps (perso/renard.npz)
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, fauves_corps as FC, cheval_corps as CC, montures_corps as MC
from montures_corps import volume,outil_,tete_
from math import sin,cos,pi
RENARD={**CC.OS,'cou1':(.46,1.33),'cou2':(.60,1.52),'cou3':(.72,1.70),'nuque':(.815,1.845),'nez':(1.215,1.700),'queue1':(-.700,1.37),'queue2':(-.80,1.37),'queue3':(-.90,1.37),'queue4':(-1.0,1.37),'queue5':(-1.1,1.37)}
FC.OS['renard']=RENARD; FC.ECARTS['renard']=(.118,.128); MC.OS['renard']=RENARD
def sculpte_renard(pas=.0074):
    """haut sur pattes, fin, le museau court et pointu, le crâne large, l'encolure dressée"""
    v=volume(pas); q,m=outil_(v); H=tete_(RENARD)
    s=[-.73,-.62,-.46,-.30,-.12,.08,.28,.44,.58,.67]; ht=[1.33,1.430,1.462,1.450,1.438,1.445,1.480,1.500,1.480,1.40]; bas=[1.18,1.130,1.110,1.07,1.000,.905,.840,.820,.860,.97]; mi=[1.26,1.30,1.31,1.29,1.26,1.21,1.20,1.20,1.21,1.21]
    q([(a,b) for a,b in zip(s,mi)],[h-b for h,b in zip(ht,mi)],[b-c for b,c in zip(mi,bas)],[.085,.128,.150,.146,.156,.176,.184,.168,.144,.105],eff=[.1,.15,.2,.25,.28,.30,.34,.36,.32,.25],cap=[.07]+[.12]*9,pui=2.1,k=.03)
    q([(-.64,1.33),(-.48,1.385),(-.32,1.38),(-.20,1.36)],[.055,.070,.068,.05],[.08,.12,.12,.08],[.060,.078,.074,.048],x0=[.058,.070,.074,.072],k=.06)
    q([(.26,1.20),(.39,1.31),(.50,1.44),(.61,1.575),(.70,1.700),(.775,1.790),(.825,1.835)],[.175,.195,.196,.184,.160,.130,.092],[.24,.300,.310,.275,.215,.155,.100],[.145,.180,.190,.184,.166,.140,.104],eff=[.2,.30,.30,.30,.28,.24,.2],cap=.12,pui=2.1,k=.07)
    # la tête : crâne rond et large, joues pleines, front marqué, puis le museau court qui se pince ; g : la grosseur
    g=1.20; G=lambda l:[x*g for x in l]; E=lambda t,e=0.:H(t,e*g)
    q([E(t) for t in(-.04,.08,.20,.33,.43,.53,.68,.84,.94,.99)],G([.068,.090,.100,.092,.066,.050,.040,.034,.031,.023]),G([.086,.106,.108,.096,.078,.060,.046,.038,.033,.023]),G([.094,.128,.138,.122,.086,.058,.042,.034,.031,.023]),cap=.030,pui=2.25,k=.035)
    q([E(.12,-.040),E(.27,-.046),E(.39,-.038)],G([.056,.060,.038]),G([.062,.062,.038]),G([.046,.050,.030]),x0=G([.086,.086,.058]),k=.045)
    q([E(.34,.060),E(.43,.046)],G([.0175,.0140]),.022,G([.023,.019]),x0=G([.056,.058]),k=.032); m([E(.445,.022)],.0125,.0130,.0145,x0=.0980,k=.020)
    q([E(.56,.022),E(.92,.015)],.0150,.0150,G([.018,.015]),k=.020); q([E(.965,.011),E(1.010,.004)],G([.0165,.0155]),.021,G([.021,.016]),k=.010); m([E(1.004,.010)],.0066,.0072,.0070,x0=.0195,k=.005)
    q([E(.53,-.024),E(.74,-.023),E(.92,-.017)],.016,G([.016,.014,.011]),.0125,x0=G([.040,.031,.024]),k=.016)
    q([E(.22,-.064),E(.42,-.060),E(.60,-.0520),E(.78,-.0440),E(.900,-.0385)],G([.036,.030,.022,.0185,.015]),G([.042,.032,.022,.0175,.014]),G([.066,.048,.031,.0235,.018]),cap=.014,pui=2.4,k=.012); m([E(.50,-.0410),E(.64,-.0415),E(.80,-.0370),E(1.02,-.0305)],.0030,.0030,.05,x0=G([.048,.033,.026,.0]),k=.006)
    FC.fauve(v,.80,.80,*FC.ECARTS['renard'],.86); q([(-.66,1.34),(-.72,1.35),(-.76,1.35)],[.060,.060,.045],[.060,.060,.045],[.066,.064,.045],k=.05); return v
def corps():
    CC.RELIEFS=FC._f([x for x in MC.RELIEFS_LOUP],.70); pas=float(os.environ.get('PAS_CORPS','0')); return CC.maille(sculpte_renard(pas) if pas else sculpte_renard())
if __name__=='__main__':
    import time; t=time.time(); P,F=corps(); os.makedirs(f'{CC.S}/perso',exist_ok=True); np.savez_compressed(f'{CC.S}/perso/renard.npz',P=P.astype('f4'),F=F.astype('i4')); print('renard',len(P),'sommets',len(F),'facettes',P.min(0).round(2),P.max(0).round(2),round(time.time()-t,1),'s',flush=True); sys.exit()
import fauves as FA; from fauves import *; import samourais as SA; from samourais import matieres_samourais,corde,gland; from soleil import _joint; from allures import rx,ry,rz
MO.LUPINS.add('renard'); MO.COUT.update(renard=((1.14,1.38),(1.10,1.30),(.82,1.04))); MO.QUEUE.update(renard=lambda u:.03); MO.OREILLE.update(renard=((.080,.060,.092),(.140,-.010,.350)))
FA.RAYONS['renard']={'pelvis':.20,'bassin':.18,'rein':.20,'cou1':.17,'cou2':.16,'cou3':.13,'tete':.11}
# ---- les neuf queues : une au milieu, quatre de chaque côté, en éventail derrière la croupe
ANGLES=[0,28,-28,55,-55,82,-82,108,-108]; BASE=np.array([0,.735,1.375])      # la croupe (avant = -y)
def axe_queue(a): r=math.radians(a); v=np.array([sin(r),.16+.62*(abs(a)/108)**1.1,cos(r)]); return v/np.linalg.norm(v)
def courbe_queue(i,n=26):
    """le fil d'une queue : elle part de la croupe, s'écarte, et sa pointe se retourne vers le haut et vers l'avant"""
    a=ANGLES[i]; d=axe_queue(a); l=[1.18,1.16,1.16,1.12,1.12,1.06,1.06,.98,.98][i]; k=np.sign(a); r=math.radians(a); u=np.linspace(0,1,n); tan=np.array([k*cos(r),-.10,-k*sin(r)*1.]) if a else np.array([.0,-1.,.1]); cr=-tan*(.40 if a else .26); b0=BASE+np.array([sin(r)*.050,.0,cos(r)*.050]); g=np.array([0,.0,-.05])
    return np.array([b0+d*l*x+cr*(x**3.8-.34*sin(pi*x))+g*sin(pi*x)*.5 for x in u])
def rayon_queue(u): return .024+.112*np.sin(pi*np.clip(u*1.0,0,1)**1.25)**1.15*(1-.55*st(u,.70,1.))
def queue9(i,mat):
    C=courbe_queue(i); m,K=len(C),12; u=np.linspace(0,1,m); tg=np.gradient(C,axis=0); tg/=np.linalg.norm(tg,axis=1,keepdims=True); r=rayon_queue(u); r[-1]*=.35; v=np.cross(tg[0],(1,0,0) if abs(tg[0][0])<.8 else (0,1,0)); v/=np.linalg.norm(v); vs=[]
    for c,t,q in zip(C,tg,r):
        v=v-t*(v@t); v/=np.linalg.norm(v); w=np.cross(t,v); vs+=[tuple(c+q*(cos(a)*v+sin(a)*w)) for a in np.linspace(0,2*pi,K+1)[:-1]]
    fs=[(j*K+a,j*K+(a+1)%K,(j+1)*K+(a+1)%K,(j+1)*K+a) for j in range(m-1) for a in range(K)]+[tuple(range((m-1)*K,m*K))]; return objet(f'queue9_{i}',vs,fs,mat),C,np.repeat(u,K),np.repeat(tg,K,0)
def os_renard():
    B=MO.os_monture('renard')
    for i in range(9): C=courbe_queue(i); j=11; B[f'qa_{i}']=(C[0],C[j],'bassin'); B[f'qb_{i}']=(C[j],C[-1],f'qa_{i}')
    return B
# ---- les signes rouges, tracés dans le repère de la tête : t le long de la tête (0 la nuque, 1 le nez), x de côté, w au-dessus de l'axe
def trait(P,pts,l):
    """la distance d'un point à une ligne brisée, en fraction de l'épaisseur l : 1 au milieu, 0 au bord ; le trait s'affine au bout"""
    r=np.full(len(P),0.); pts=np.array(pts,float); n=len(pts)-1
    for i,(a,b) in enumerate(zip(pts,pts[1:])): d=b-a; t=np.clip(((P-a)@d)/(d@d),0,1); g=(i+t)/n; r=np.maximum(r,1-np.linalg.norm(P-(a+t[:,None]*d),axis=1)/(l*(.35+.65*np.sin(pi*np.clip(g*.86+.14,0,1))**.7)))
    return st(r,.0,.35)
def signes(P):
    t,w,_=tete_u('renard',P); x=np.abs(P[:,0]); L_=np.hypot(RENARD['nez'][0]-RENARD['nuque'][0],RENARD['nez'][1]-RENARD['nuque'][1]); te=est_tete('renard',P); h=np.c_[x,t*L_]; c=np.c_[w,t*L_]; hau=st(w,.030,.050); cot=st(x,.030,.045); m=0*t
    y=lambda v:v*L_
    m=np.maximum(m,trait(h,[(0,y(.05)),(.015,y(.13)),(.030,y(.20)),(.020,y(.28)),(0,y(.345))],.0074)*hau); m=np.maximum(m,trait(h,[(0,y(.155)),(.013,y(.215)),(0,y(.270)),(0,y(.155))],.0050)*hau); m=np.maximum(m,trait(h,[(0,y(.36)),(0,y(.49))],.0062)*hau)
    m=np.maximum(m,trait(h,[(.050,y(.430)),(.066,y(.350)),(.090,y(.285)),(.106,y(.262))],.0088)*st(w,.040,.060))
    for w0,t0,t1,dw in((-.006,.395,.215,.016),(-.028,.425,.235,.009),(-.050,.450,.285,.004)): m=np.maximum(m,trait(c,[(w0,y(t0)),(w0-.009,y(t0*.6+t1*.4)),(w0+dw,y(t1))],.0082)*cot)
    return m*te
BLANC=np.array((.800,.785,.760)); BLEUQ=np.array((.012,.150,.830))
def poil(P,n=None):
    x,s,z=P[:,0],-P[:,1],P[:,2]; t,w,_=tete_u('renard',P); te=est_tete('renard',P); g=bosses(P,7)*.5+bosses(P,17,3.)*.35; C=np.tile(BLANC,(len(P),1))
    def mel(k,c): k=np.clip(k,0,1)[:,None]; C[:]=C*(1-k)+np.array(c)*k
    mel(st(g,-.1,.6)*.16,(.690,.680,.690)); mel((1-st(z+.06*g,.10,.45))*.25,(.62,.59,.56)); oe=te*np.exp(-(((t-.452)/.062)**2+((w-.026)/.022)**2))*(np.abs(x)>.05); mel(oe*1.1,(.035,.030,.035)); mel(te*st(t,.955,.985)*st(w,-.018,-.004),(.010,.009,.010)); mel(signes(P),(.560,.012,.012)); return C
def regle_renard(P,n):
    x,s,z=P[:,0],-P[:,1],P[:,2]; t,w,d=tete_u('renard',P); te=est_tete('renard',P); un=np.ones(len(P)); o=0*un; ja=1-st(z,.66,.98); pat=1-st(z,.14,.30); cu=st(-s,.36,.60)*st(z,.66,.92)*st(n[:,1],.0,.6); av=st(s,.40,.62)*(1-te)*st(z,.92,1.10); po=av*st(-n[:,1],-.1,.6); ve=st(-n[:,2],.3,.8)*(1-ja)*(1-te); co=st(s,.34,.56)*(1-te)*st(z,1.30,1.48); jo=te*(1-st(t,.20,.36))*st(np.abs(x),.070,.110)*(1-st(w,.030,.070)); ar=ja*st(n[:,1],.1,.7)*(1-pat); cl=st(s,.44,.58)*(1-te)*st(z,1.18,1.34)
    ga=te*(1-st(t,.34,.52)); lo=.064+.020*st(n[:,2],.3,.8); lo=lo*(1-ja)+.032*ja; lo=lo+.070*av+.060*po+.044*cu+.040*ve+.050*co+.050*ar+.050*cl; lo=lo*(1-pat)+.0165*pat; lo=lo*(1-te)+(.0150+.066*jo+.050*(1-st(t,-.02,.09))+.007*ga)*te; lo=lo*(1-te*st(t,.52,.66)*.36)
    de=24000*(1+2.0*te)*(1+.8*pat)*(1-.25*po); de=de*(1-te*st(t,.945,.975)*st(w,-.022,-.006)); de[z<.030]*=.1; re=.24+.10*av+.10*cu-.10*te+.14*jo+.16*cl; re=re*(1-.60*po*(1-st(z,1.12,1.30)))
    se=np.stack([o,un,-.45-.45*np.abs(n[:,0])],1); jb=np.stack([o,un*.35,-un],1); pv=np.stack([np.sign(x)*.14*un,un*.10,-un],1); tt=np.stack([np.sign(x)*(.16*st(np.abs(x),.02,.06)+.30*jo),-d[0]*un*-1,-d[1]*un-.75*jo],1)
    for k,v in((ja,jb),(np.maximum(po,av*.6),pv),(te,tt)): se=se*(1-k[:,None])+v*k[:,None]
    return de,lo,unit(se),re
class Soies(PO.Soies): VAR=.40; RACINE=.66; TOUFFES=(.030,.40); CHROMA=.02; ETAL=(.88,1.10)      # un blanc presque uni, en mèches
def pointe_bleue(u,P): return st(u+.055*bosses(P,16,2.),.56,.86)
def bete(X,dru=1.):
    nom='renard'; f=f'{ICI}/perso/renard.npz'
    if not os.path.exists(f) or os.path.getmtime(f)<os.path.getmtime(FC.__file__): import subprocess; subprocess.check_call([sys.executable,__file__,'corps'])
    AL.XAV,AL.XAR=FC.ECARTS[nom]; MO.installe(nom); M3.RAY.update(FA.RAYONS[nom]); P,F,W,N=MO.corps_leger(nom); B=os_renard(); H=dict(P=P.copy(),W=W,N=N,B={n:[np.array(a),np.array(b),p] for n,(a,b,p) in B.items()},Ft=F,F=[('body',tuple(map(int,f))) for f in F],I={'body':np.arange(len(P))}); arm=squelette(H); arm.name='squelette-renard'; O=[]
    m=MO.peau_bete(nom); o=peau(H,'robe',lambda C,D:np.ones(len(C),bool),m,0,0); o.modifiers['os'].use_deform_preserve_volume=False; nn=np.zeros_like(P); a,b,c=(P[F[:,i]] for i in range(3)); g=np.cross(b-a,c-a); [np.add.at(nn,F[:,i],g) for i in range(3)]; nn=unit(nn); C=poil(P); C=C*.62; te=est_tete(nom,P); t,w,_=tete_u(nom,P); k=(te*st(t,.945,.975)*st(w,-.022,-.006))[:,None]; C=C*(1-k)+np.array((.010,.009,.011))*k; peint(o,C); sm=o.modifiers.new('lisse','CORRECTIVE_SMOOTH'); sm.factor=.5; sm.iterations=6; sm.rest_source='ORCO'; O.append(o); H['robe']=o
    from mathutils.bvhtree import BVHTree; H['bv']=BVHTree.FromPolygons([V(p) for p in P],[list(map(int,f)) for f in F]); H['arm']=arm; h=MC.tete_(RENARD); _,_,d=tete_u(nom,P[:1]); n=np.array([-d[1],d[0]]); H['tete']=h; T=lambda x,t,e:P3(*q3(*h(t,e),x)); tri=lambda q:(np.array([v.co for v in q.data.vertices]),[tuple(f.vertices) for f in q.data.polygons])
    noir=m_uni('pupille-m',(.004,.003,.003),.08,0,.5); pau=m_uni('paupiere-m',(.012,.009,.011),.45); corne=cuir_('corne-m',(.060,.050,.045),.40,.5,.5); regl=[(o,P,[tuple(f) for f in F],poil,regle_renard)]; O+=yeux_(H,h,d,n,.448,.0265,.0235,m_uni('iris-renard',(.035,.340,.950),.10,0,.5),noir,pau,.36); (x0,t0,e0),_=MO.OREILLE[nom]
    for c,k in(('l',1),('r',-1)):
        p0=T(x0*k,t0,e0); ax=unit(np.array([k*.24,.16,.95])); fa=unit(np.array([k*.50,-.86,.05])); fa=unit(fa-ax*(fa@ax)); lo,la=.290,.104; a1=lie(dresse(feuille(lo,la,.046,m,.66,1.55),p0-ax*.040,ax,fa),arm,'oreille_'+c); q,f_=tri(a1); O.append(a1)
        def ce_(P_,p0=p0,ax=ax,fa=fa,lo=lo): t=np.clip((P_-p0)@ax/lo,0,1); k_=st(t+.06*bosses(P_,30,2.),.30,.66)[:,None]; return np.tile(BLANC*.95,(len(P_),1))*(1-k_)+BLEUQ*k_
        def rg(P_,n_,p0=p0,ax=ax,fa=fa,lo=lo): t=np.clip((P_-p0)@ax/lo,0,1); ded=(n_@fa)>.25; return np.where(ded,42000.,150000.),np.where(ded,.050*(1-.8*t),.0150)*(1.1-.4*t),unit(np.tile(ax,(len(P_),1))+(P_-(p0+ax*(((P_-p0)@ax)[:,None])))*1.5),np.where(ded,.45,.16)
        peint(a1,ce_(q)*.75); regl.append((a1,q,f_,ce_,rg))
    for i in range(9):
        qo,Cq,uq,tq=queue9(i,m); cousu_(qo,arm); Q,fq=tri(qo); peint(qo,np.where((uq>.74)[:,None],BLEUQ*.6,BLANC*.6)); wb=st(uq,.28,.62)
        for nm,w_ in((f'qa_{i}',1-wb),(f'qb_{i}',wb)):
            gp=qo.vertex_groups.new(name=nm); [gp.add([int(j)],float(v),'REPLACE') for j,v in enumerate(w_) if v>.004]
        O.append(qo); from scipy.spatial import cKDTree; ar=cKDTree(Cq); tg=np.gradient(Cq,axis=0); tg/=np.linalg.norm(tg,axis=1,keepdims=True)
        def cq(P_,ar=ar): u=ar.query(P_)[1]/25.; k_=pointe_bleue(u,P_)[:,None]; g_=(st(bosses(P_,9,3.),-.1,.6)*.35)[:,None]; b_=(BLANC*(1-g_)+np.array((.62,.62,.65))*g_); q_=BLEUQ*(1-.0*k_)+np.array((.045,.170,.060))*st(u,.92,.62)[:,None]; return b_*(1-k_)+q_*k_
        def rq(P_,n_,ar=ar,tg=tg): j=ar.query(P_)[1]; u=j/25.; return 19000*(1+.8*st(u,.75,1.))*(.45+.55*st(u,.02,.12)),.060+.100*np.sin(pi*np.clip(u*.92+.06,0,1))**.8+.035*st(u,.80,1.),unit(tg[j]+n_*.04),.20+.06*np.sin(pi*u)-.17*st(u,.62,.95)
        regl.append((qo,Q,fq,cq,rq))
    XV,XR=FC.ECARTS[nom]
    for c,k in(('l',1),('r',-1)):
        for g_,x,s,gr in(('av',XV,.578,.84),('ar',XR,-.572,.82)):
            for e,ds in((-.054,-.030),(-.019,.006),(.019,.006),(.054,-.030)): O.append(lie(pointe(P3(x*k+e*gr*k,-(s+ds+.030),.022),(0,-1,-.38),.030,.0070,corne,-.25),arm,f'sabot_{g_}_{c}'))
    pres='PORTRAIT' in os.environ; H['soies']=Soies(regl,PO.matiere_soies(),dru=dru*float(os.environ.get('DRU','2.6' if pres else '1'))); H['soies'].gros(float(os.environ.get('BRIN','.00085' if pres else '.0014'))); O.append(H['soies'].ob); print('poils :',H['soies'].n); H['O']=O; H['sq']=M3.SQ; return H
# ---- le collier : trois torons rouges tressés, le grelot d'or devant, les papiers pliés et les glands
def collier(H,X,c0=(.600,1.365),n0=(.66,.75),dec=.078):
    nn=np.array(n0)/np.hypot(*n0); d=np.array([nn[1],-nn[0]]); L_=[]      # n0 : la normale du plan (le long de l'encolure) ; d : vers le poitrail
    for a in np.linspace(0,2*pi,41)[:-1]:
        u=P3(sin(a),-cos(a)*d[0],cos(a)*d[1]); c=P3(0,-c0[0],c0[1]); h=H['bv'].ray_cast(V(c+u*.7),V(-u),.7); L_.append((.7-h[3]) if h[0] is not None else .15)
    r=np.array(L_)
    for _ in range(3): r=(np.roll(r,1)+2*r+np.roll(r,-1))/4
    an=np.linspace(0,2*pi,41)[:-1]; pt=lambda a,e=0.,b=0.:P3(0,-c0[0],c0[1])+P3(sin(a),-cos(a)*d[0],cos(a)*d[1])*(np.interp(a%(2*pi),np.r_[an,2*pi],np.r_[r,r[:1]])+dec+e)+P3(0,-nn[0],nn[1])*b
    tr=[tube('corde',[tuple(pt(a,.0115*cos(20*a+2*pi*j/3),.0115*sin(20*a+2*pi*j/3))) for a in np.linspace(0,2*pi,241)[:-1]],.0145,X.rouge,ferme=True,res=2) for j in range(3)]; O=[_joint('collier',tr)]
    def pose_(p,dy=.060):
        """ce qui pend repose sur la fourrure du poitrail : la peau juste derrière, plus l'épaisseur du poil"""
        h=H['bv'].ray_cast(V((p[0],-3.,p[2])),V((0,1.,0)),6.); return np.array([p[0],min(h[0].y,-c0[0]+.16)-dy if h[0] is not None else p[1],p[2]])
    b=pt(0.)+P3(0,-.040,-.072); R=.050; pf=[(.001,-R)]+[(R*sin(q),-R*cos(q)) for q in np.linspace(.25,pi-.25,16)]+[(.001,R)]; g=[revolution('grelot',pf,X.or_,40),revolution('jonc',[(R*1.0,-.006),(R*1.10,-.004),(R*1.10,.004),(R*1.0,.006)],X.or_,40),boule_('trou',(0,-R*.80,-R*.42),R*.20,X.laque,(1,.6,1),2),objet('fente',[(-.004,-R*.72,-R*.70),(.004,-R*.72,-R*.70),(.004,-R*.92,-R*.40),(-.004,-R*.92,-R*.40)],[(0,1,2,3)],X.laque,False),tube('anneau',[(.012*cos(q),0,R+.010+.012*sin(q)) for q in np.linspace(0,2*pi,17)[:-1]],.0042,X.or_,ferme=True,res=2)]
    G=_joint('grelot',g); G.data.transform(M.Translation(V(b))); O.append(G); X.papier=etoffe('papier',(.80,.78,.72),.4,ech=16)
    for a in(.42,.82):
        for s in(1,-1):
            p=pt(s*a,.020)+P3(0,-.030,-.004); e=nz(np.array([p[0]*.8,p[1]+c0[0]-.25,0])); lat=np.cross((0,0,1),e); hs=.064; w=.076; q=[]
            for j in range(4): x=(.019 if j%2 else -.019); e_=.006*j; z=-.012-hs*j*.88; c_=pose_(p+P3(0,0,z-hs/2)); c_[1]=min(c_[1],p[1]+.02*(j+1)); q.append(objet('papier',[tuple(P3(p[0],c_[1],p[2])+lat*(x+dx)+e*.006*(-1)**j+P3(0,0,z+dz)) for dx,dz in((-w/2,.012),(w/2,-.004),(w/2,-hs-.004),(-w/2,-hs+.012))],[(0,1,2,3)],X.papier,False)); m=q[-1].modifiers.new('e','SOLIDIFY'); m.thickness=.002; q[-1]=maille(q[-1])
            O.append(_joint('papier',q))
    for s in(1,-1): p=pt(s*.62,.022)+P3(0,-.026,-.010); p1,p2=(pose_(p+P3(s*.003,0,-z),.075) for z in(.045,.090)); p1[1]=min(p1[1],p[1]+.02); p2[1]=min(p2[1],p[1]+.04); O+=[corde('corde',[tuple(p),tuple(p1),tuple(p2)],.0055,X.rouge,2),gland(X,p2,(0,0,-1),.092,.021,X.rouge)]
    return [coud(H,o) for o in O]
nz=lambda v:np.asarray(v,float)/max(np.linalg.norm(v),1e-9)
def renard(X):
    matieres_samourais(X); matieres_monture(X); H=bete(X); H['O']+=collier(H,X); return H
# ---- les gestes : ceux du chacal, plus les neuf queues
def tourne_vers(a,b):
    """la plus petite rotation qui mène la direction a sur b"""
    a,b=nz(a),nz(b); v=np.cross(a,b); c=a@b; K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+max(c,-.999))
class Renard(FA.Seule):
    def __init__(s,H): s.B=H['B']; s.H=H; s.ray={**M3.RAY,**FA.RAYONS['renard']}
    def pose(s,q):
        """eventail=(repli, montée, ampleur, phase) : 0 l'éventail ouvert, 1 toutes les queues filent derrière ; la vague passe d'une queue à l'autre"""
        D,ph=super().pose(q); rep,mont,amp,w=q.get('eventail',(0.,0.,1.,0.)); Pw=s.place(D,ph); Db=D['bassin']; arr=nz([0,1.,mont])
        for i,a in enumerate(ANGLES):
            v=s.B[f'qa_{i}'][1]-s.B[f'qa_{i}'][0]; l=np.linalg.norm(v); d=v/l; r=math.radians(a); b=nz(d*(1-rep)+(arr+np.array([sin(r)*.42,0,cos(r)*.20]))*rep); f=w-abs(a)*.016+(.5 if a>0 else 0); o1=amp*.075*sin(f); o2=amp*.055*cos(f+.6); lat=np.array([cos(r),0,-sin(r)]); b=nz(b+lat*o1+np.array([0,1.,0])*o2); R=tourne_vers(d,b); A=Db@R; p=Pw[f'qa_{i}']; A=s.releve(p,A,v,.10); D[f'qa_{i}']=A
            v2=s.B[f'qb_{i}'][1]-s.B[f'qb_{i}'][0]; e=amp*.16*sin(f-.9); ax=np.cross(b,lat); c_=tourne_vers(nz(v2),nz(nz(v2)+R.T@lat*e+R.T@arr*rep*.10)); A2=A@c_; D[f'qb_{i}']=s.releve(p+A@v,A2,v2,.09)
        return D,ph
    def releve(s,p,A,v,r):
        """aucune queue ne passe sous la terre : elle s'y couche"""
        w=A@v; z=p[2]+w[2]
        if z>=r: return A
        l=np.linalg.norm(w); nz_=max(r-p[2],-l*.98); h=np.array([w[0],w[1],0.]); k=np.linalg.norm(h); h=h/k if k>1e-6 else np.array([0,1.,0]); return tourne_vers(w,h*math.sqrt(max(l*l-nz_*nz_,1e-6))+np.array([0,0,nz_]))@A
def monte(T_): vide(); X=matieres_tenues(); H=renard(X); return X,dict(O=H['O'],arm=H['arm']),Renard(H),{},T_
