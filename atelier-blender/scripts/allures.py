# allures.py : le squelette du cheval et ses allures (pas de Blender ici : que des angles et des positions).
# Repère du cheval : s vers l'avant (= -Y), z vers le haut, mètres. Un angle positif fait piquer du nez (l'avant descend) :
# pour un membre, son bout part donc vers l'arrière. Les sabots posés ne glissent jamais : la jambe se résout depuis le sol.
import numpy as np
from math import pi,sin,cos,radians,degrees
from gestes import rx,ry,rz
from cheval_corps import OS,XAV,XAR
P0,R0,B0=complex(.10,1.30),complex(.10,1.36),complex(-.20,1.42)   # le tronc, les reins, le bassin : là où ils pivotent (betes.py y met ceux d'une autre bête)
c_=lambda p:complex(*p); rot=lambda d:np.exp(-1j*radians(d)); ang=lambda a,b:-degrees(np.angle(b/a))
AV=dict(haut=c_(OS['omoplate']),epaule=c_(OS['epaule']),coude=c_(OS['coude']),genou=c_(OS['genou']),boulet=c_(OS['boulet_av']),couronne=c_(OS['couronne_av']),pince=c_(OS['pince_av']))
AR=dict(hanche=c_(OS['hanche']),grasset=c_(OS['grasset']),jarret=c_(OS['jarret']),boulet=c_(OS['boulet_ar']),couronne=c_(OS['couronne_ar']),pince=c_(OS['pince_ar']))
def os_du_cheval():
    p=lambda n,x=0:(x,-OS[n][0],OS[n][1]); B={'Root':((0,0,0),(0,0,.2),None),'pelvis':((0,-.10,1.30),(0,-.46,1.32),'Root'),'rein':((0,-.10,1.36),(0,.20,1.42),'pelvis'),'bassin':((0,.20,1.42),(0,.70,1.38),'rein'),
     'cou1':((0,-.52,1.36),(0,-.75,1.56),'pelvis'),'cou2':((0,-.75,1.56),(0,-.93,1.77),'cou1'),'cou3':((0,-.93,1.77),(0,-1.06,1.945),'cou2'),'tete':((0,-1.06,1.945),(0,-1.43,1.50),'cou3')}
    q=['queue%d'%i for i in range(1,6)]; [B.update({a:(p(a),p(b),'bassin' if i==0 else q[i-1])}) for i,(a,b) in enumerate(zip(q,q[1:]))]
    for i,(a,b) in enumerate((((-.62,1.60),(-.60,1.40)),((-.82,1.78),(-.78,1.55)),((-1.00,1.96),(-.95,1.74)))): B[f'crin{i+1}']=((0,*a),(0,*b),f'cou{i+1}')      # la crinière balance sur ces trois os
    for c,k in(('l',1),('r',-1)):
        x=XAV*k; L=[('omoplate','omoplate','epaule'),('bras','epaule','coude'),('avbras','coude','genou'),('canon_av','genou','boulet_av'),('paturon_av','boulet_av','couronne_av'),('sabot_av','couronne_av','pince_av')]; par='pelvis'
        for n,a,b in L: xa=x*(.75 if a=='omoplate' else 1); B[f'{n}_{c}']=(p(a,xa),p(b,x),par); par=f'{n}_{c}'
        x=XAR*k; L=[('cuisse','hanche','grasset'),('jambe','grasset','jarret'),('canon_ar','jarret','boulet_ar'),('paturon_ar','boulet_ar','couronne_ar'),('sabot_ar','couronne_ar','pince_ar')]; par='bassin'
        for n,a,b in L: xa=x*(.75 if a=='hanche' else 1); B[f'{n}_{c}']=(p(a,xa),p(b,x),par); par=f'{n}_{c}'
        B['oreille_'+c]=((.055*k,-1.08,1.985),(.075*k,-1.075,2.13),'tete')
    return {n:(np.array(a,float),np.array(b,float),q) for n,(a,b,q) in B.items()}
# ---- un membre posé : du sabot vers le corps. Tout est dit dans le repère du tronc.
def avant(T,h,pa,ka,om):
    """T : la pince ; h : talon levé ; pa : paturon ; ka : genou plié ; om : omoplate -> angles relatifs"""
    A=AV; C=T+rot(h)*(A['couronne']-A['pince']); F=C+rot(pa)*(A['boulet']-A['couronne']); S=A['haut']+rot(om)*(A['epaule']-A['haut']); f0=A['genou']+rot(ka)*(A['boulet']-A['genou'])-A['coude']; l1=abs(A['coude']-A['epaule']); l2=abs(f0); v=F-S; d=min(abs(v),(l1+l2)*.9995); x=(l1*l1-l2*l2+d*d)/(2*d); y=max(l1*l1-x*x,0)**.5; u=v/abs(v); E=S+u*x-1j*u*y*1; E2=S+u*x+1j*u*y; E=E if E.real<E2.real else E2
    hu=ang(A['coude']-A['epaule'],E-S); fo=ang(f0,F-E); return dict(omoplate=om,bras=hu-om,avbras=fo-hu,canon_av=ka,paturon_av=pa-fo-ka,sabot_av=h-pa,manque=max(0,abs(v)-(l1+l2)*.9995))
def arriere(T,h,pa,H=None,be=0.):
    """be : bascule du bassin ; H : où est la hanche"""
    A=AR; H=A['hanche'] if H is None else H; C=T+rot(h)*(A['couronne']-A['pince']); F=C+rot(pa)*(A['boulet']-A['couronne']); g,j,b=A['grasset']-A['hanche'],A['jarret']-A['grasset'],A['boulet']-A['jarret']; ch=lambda f:g+rot(f)*j+rot(f-1.0*f)*b; d=abs(F-H); a,z=-30.,95.
    for _ in range(40):
        m=(a+z)/2
        if abs(ch(m))>d: a=m
        else: z=m
    f=(a+z)/2; cu=ang(ch(f),F-H); return dict(cuisse=cu-be,jambe=f,canon_ar=-f,paturon_ar=pa-cu,sabot_ar=h-pa,manque=max(0,d-abs(ch(-30.))))
# ---- une allure : où et quand chaque sabot se pose
def cloche(u): return sin(pi*min(1,max(0,u)))
def lis(x,a,b): t=min(1,max(0,(x-a)/(b-a))); return t*t*(3-2*t)
# le membre en l'air : (instant 0..1 du soutien, {angle absolu, dans le tronc}) ; bras et avbras comptés depuis la verticale du repos
VOL_AV={'trot':[(.20,dict(om=3,bras=2,avbras=9,canon_av=52,paturon_av=42,sabot_av=16)),(.42,dict(om=-3,bras=12,avbras=-28,canon_av=88,paturon_av=48,sabot_av=18)),(.62,dict(om=-8,bras=10,avbras=-46,canon_av=66,paturon_av=34,sabot_av=12)),(.84,dict(om=-10,bras=-4,avbras=-40,canon_av=16,paturon_av=10,sabot_av=4))],
 'galop':[(.20,dict(om=4,bras=4,avbras=14,canon_av=62,paturon_av=46,sabot_av=16)),(.42,dict(om=-3,bras=16,avbras=-28,canon_av=100,paturon_av=52,sabot_av=20)),(.62,dict(om=-9,bras=12,avbras=-54,canon_av=78,paturon_av=36,sabot_av=12)),(.84,dict(om=-12,bras=-6,avbras=-50,canon_av=18,paturon_av=10,sabot_av=4))]}
VOL_AR={'trot':[(.22,dict(cuisse=2,jambe=38,canon_ar=-40,paturon_ar=44,sabot_ar=16)),(.45,dict(cuisse=-22,jambe=52,canon_ar=-54,paturon_ar=42,sabot_ar=14)),(.68,dict(cuisse=-34,jambe=36,canon_ar=-36,paturon_ar=22,sabot_ar=8)),(.88,dict(cuisse=-32,jambe=10,canon_ar=-10,paturon_ar=4,sabot_ar=2))],
 'galop':[(.22,dict(cuisse=6,jambe=44,canon_ar=-46,paturon_ar=48,sabot_ar=16)),(.45,dict(cuisse=-22,jambe=60,canon_ar=-62,paturon_ar=44,sabot_ar=14)),(.68,dict(cuisse=-40,jambe=42,canon_ar=-42,paturon_ar=22,sabot_ar=8)),(.88,dict(cuisse=-40,jambe=12,canon_ar=-12,paturon_ar=4,sabot_ar=2))]}
ALLURES={'trot':dict(foulee=2.45,appui=dict(av=.41,ar=.43),phase=dict(av_l=0.,ar_r=.0,av_r=.5,ar_l=.5),milieu=dict(av=.02,ar=-.05),vol='trot'),
 'galop':dict(foulee=3.05,appui=dict(av=.34,ar=.34),phase=dict(ar_l=0.,ar_r=.15,av_l=.24,av_r=.42),milieu=dict(av=.04,ar=.05),vol='galop')}
def tronc(nom,t):
    """le corps au fil de la foulée : position, tangage, reins, bassin, encolure"""
    w=2*pi*t
    if nom=='trot':
        b=cos(2*w-2*pi*.41); return dict(z=-.050-.030*b,s=0.,tangage=.9*sin(2*w+.6),roulis=1.4*sin(w-.8),lacet=0.,rein=0.,bassin=1.2*sin(2*w+1.9),cou=(-3+1.4*cos(2*w-1.2),-2+1.2*cos(2*w-1.4),1+1.*cos(2*w-1.6)),tete=4-2.6*cos(2*w-1.9),queue=(26+4*cos(2*w-2.4),2+6*cos(2*w-3.0),-10+7*cos(2*w-3.6),-12+8*cos(2*w-4.2)),queue_l=(5*sin(w),6*sin(w-.8),7*sin(w-1.5),8*sin(w-2.2)),crin=8+9*cos(2*w-2.6),oreille=8.)
    a=2*pi*(t-.17); return dict(z=-.055+.050*cos(2*pi*(t-.90)),s=.02*sin(a),tangage=-5.0*cos(a),roulis=1.2*sin(w),lacet=0.,rein=1.5*cos(2*pi*(t-.96)),bassin=5*cos(2*pi*(t-.96)),cou=(13+3.5*cos(a+.2),2+2.5*cos(a),-4+2.*cos(a-.2)),tete=-8+3.5*cos(a-.6),queue=(44+7*cos(a+2.6),8+9*cos(a+2.0),-8+10*cos(a+1.4),-16+11*cos(a+.8)),queue_l=(4*sin(w),6*sin(w-.8),7*sin(w-1.5),8*sin(w-2.2)),crin=24+14*cos(a+1.8),oreille=34.)
def repere_tronc(q):
    """passe d'un point du monde (s, z) au repère du tronc"""
    p0=P0; return lambda P:p0+(P-p0-complex(q['s'],q['z']))/rot(q['tangage'])
def hanche(q):
    r0,b0=R0,B0; b=r0+rot(q['rein'])*(b0-r0); be=q['rein']+q['bassin']; return b+rot(be)*(AR['hanche']-b0),be
CLES_AV=('om','bras','avbras','canon_av','paturon_av','sabot_av'); CLES_AR=('cuisse','jambe','canon_ar','paturon_ar','sabot_ar')
_cache={}
def membre(nom,m):
    """les angles d'un membre sur toute la foulée : l'appui vient du sol, le soutien de quelques poses clés, une courbe douce relie le tout"""
    if (nom,m) in _cache: return _cache[nom,m]
    from scipy.interpolate import PchipInterpolator
    A=ALLURES[nom]; g=m[:2]; d=A['appui'][g]; ph=A['phase'][m]; X=[];Y=[]; pire=0
    for u in np.linspace(0,1,11):
        t=ph+u*d; q=tronc(nom,t); V=repere_tronc(q); toe=(AV if g=='av' else AR)['pince']+complex(A['milieu'][g]+A['foulee']*d*(.5-u),0); h=-5*(1-lis(u,0,.10))+52*lis(u,.70,1.06)**1.35; pa=-22*cloche(u*1.12)**.9+h*.80*(u>.5); th=q['tangage']
        # le sabot pose le talon puis se relève sur la pince
        if h<0: toe+=(AV if g=='av' else AR)['pince']*0+complex(0,0)+(rot(0)-rot(h))*complex(-.11,0)
        if g=='av': om=9*(2*u-1)*1.; r=avant(V(toe),h-th,pa-th,0.,om); w=[om,r['bras']+om,r['avbras']+r['bras']+om,r['canon_av'],r['paturon_av'],r['sabot_av']]
        else: H,be=hanche(q); r=arriere(V(toe),h-th,pa-th,H,be); w=[r['cuisse']+be,r['jambe'],r['canon_ar'],r['paturon_ar'],r['sabot_ar']]
        pire=max(pire,r['manque']); X.append(ph+u*d); Y.append(w)
    for u,k in (VOL_AV if g=='av' else VOL_AR)[A['vol']]: X.append(ph+d+u*(1-d)); Y.append([k[c] for c in(CLES_AV if g=='av' else CLES_AR)])
    X=np.array(X);Y=np.array(Y); n=len(X); X3=np.concatenate([X-1,X,X+1]);Y3=np.concatenate([Y]*3); _cache[nom,m]=(PchipInterpolator(X3,Y3,axis=0),pire); return _cache[nom,m]
def pose_allure(nom,t):
    t%=1; q=tronc(nom,t); _,be=hanche(q); M={}
    for m in('av_l','av_r','ar_l','ar_r'):
        w=[float(x) for x in membre(nom,m)[0](t if t>=ALLURES[nom]['phase'][m]-1 else t)]; c=m[-1]
        if m[:2]=='av': om,br,fo,ka,pa,sa=w; M.update({f'omoplate_{c}':om,f'bras_{c}':br-om,f'avbras_{c}':fo-br,f'canon_av_{c}':ka,f'paturon_av_{c}':pa,f'sabot_av_{c}':sa})
        else: cu,ja,ca,pa,sa=w; M.update({f'cuisse_{c}':cu-be,f'jambe_{c}':ja,f'canon_ar_{c}':ca,f'paturon_ar_{c}':pa,f'sabot_ar_{c}':sa})
    q['membres']=M; return q
class Squelette:
    def __init__(s): s.B=os_du_cheval()
    def pose(s,q):
        """q -> (rotations du monde, position du tronc) : ce que gestes.applique attend"""
        B=s.B; D={'Root':np.eye(3)}; D['pelvis']=rz(q.get('lacet',0))@ry(q.get('roulis',0))@rx(q.get('tangage',0)); ph=B['pelvis'][0]+np.array([q.get('x',0),-q.get('s',0),q.get('z',0)]); R=lambda p,n,a,l=0,r=0:D.__setitem__(n,D[p]@rz(l)@rx(a)@ry(r))
        R('pelvis','rein',q.get('rein',0),q.get('rein_l',0)); R('rein','bassin',q.get('bassin',0),q.get('rein_l',0)); co=q.get('cou',(0,0,0)); cl=q.get('cou_l',(0,0,0)); p='pelvis'
        for i in range(3): R(p,f'cou{i+1}',co[i],cl[i]); p=f'cou{i+1}'; R(p,f'crin{i+1}',0,0,-q.get('crin',0)*(.8+.2*i)); 
        R('cou3','tete',q.get('tete',0),q.get('tete_l',0)); [R('tete','oreille_'+c,-q.get('oreille',0)*(1 if not isinstance(q.get('oreille',0),tuple) else 0) if not isinstance(q.get('oreille',0),tuple) else -q['oreille'][i]) for i,c in enumerate('lr')]
        p='bassin'; qa=q.get('queue',(0,)*4); ql=q.get('queue_l',(0,)*4)
        for i in range(4): R(p,f'queue{i+1}',qa[i],ql[i]); p=f'queue{i+1}'
        M=q.get('membres',{}); ec=q.get('ecart',{})
        for n in B:
            if n not in D: R(B[n][2],n,M.get(n,0),0,ec.get(n,0))
        return D,ph
    def place(s,D,ph):
        P={}
        def f(n):
            if n not in P: a,_,p=s.B[n]; P[n]=np.array(ph,float) if n=='pelvis' else a if not p else f(p)+D[p]@(a-s.B[p][0])
            return P[n]
        [f(n) for n in s.B]; return P
    def bout(s,D,P,n): return P[n]+D[n]@(s.B[n][1]-s.B[n][0])
if __name__=='__main__':   # planche de contrôle : le squelette en traits, sabots au sol, glissement mesuré
    import sys; from PIL import Image,ImageDraw
    Sq=Squelette(); n=12; E=170; W,H=400,400; im=Image.new('RGB',(W*6,H*2*2),'white'); d=ImageDraw.Draw(im)
    for a,nom in enumerate(('trot','galop')):
        print(nom,'jambe trop courte de (cm)',{m:round(membre(nom,m)[1]*100,1) for m in('av_l','av_r','ar_l','ar_r')}); A=ALLURES[nom]; gl=[];bas=[]
        for i in range(96):
            t=i/96; D,ph=Sq.pose(pose_allure(nom,t)); P=Sq.place(D,ph)
            for m in('av_l','av_r','ar_l','ar_r'):
                b=Sq.bout(D,P,f'sabot_{m}'); u=((t-A['phase'][m])%1)/A['appui'][m[:2]]
                if u<1: gl.append((abs(-b[1]-((AV if m[:2]=='av' else AR)['pince'].real+A['milieu'][m[:2]]+A['foulee']*A['appui'][m[:2]]*(.5-u))),abs(b[2]),m,round(u,2)))
                else: ta=P[f'sabot_{m}']+D[f'sabot_{m}']@(np.array([0,.09,-.085])); bas.append((min(b[2],ta[2]),m,round((u-1)*A['appui'][m[:2]]/(1-A['appui'][m[:2]]),2)))
        print('  glissement max (cm)',round(max(g[0] for g in gl)*100,1),max(gl)[2:],' hauteur max en appui (cm)',round(max(g[1] for g in gl)*100,1),' plus bas en l\'air (cm)',round(min(bas)[0]*100,1),min(bas)[1:])
        for i in range(n):
            D,ph=Sq.pose(pose_allure(nom,i/n)); P=Sq.place(D,ph); ox,oy=(i%6)*W+W//2-20,(a*2+i//6)*H+H-30; f=lambda p:(ox-p[1]*E,oy-p[2]*E); d.line([ox-190,oy,ox+190,oy],fill=(160,160,160))
            for b in Sq.B:
                if b in('Root',) or 'crin' in b: continue
                d.line([f(P[b]),f(Sq.bout(D,P,b))],fill=(200,60,40) if b.endswith('_l') else (40,80,200) if b.endswith('_r') else (0,0,0),width=4)
            d.text((ox-190,oy-H+40),f'{nom} {i}/{n}',fill='black')
    im.save(sys.argv[1])
