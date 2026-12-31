# gestes.py : poser le corps de humain.py. Une pose se dit en mots simples (bassin, dos, pieds, outil) ; les jambes et les
# bras se résolvent seuls : pieds plantés au sol, paumes refermées sur le manche, coudes et genoux du bon côté.
# Repère : face -Y, gauche +X, Z haut ; mètres et degrés. Rotations « repos -> pose » en matrices du monde.
import numpy as np
from math import sin,cos,pi,radians,degrees
from poigne import Main
Vv=lambda *a:np.array(a,float); nz=lambda v:v/max(np.linalg.norm(v),1e-9)
def rx(d): c,s=cos(radians(d)),sin(radians(d)); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(d): c,s=cos(radians(d)),sin(radians(d)); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(d): c,s=cos(radians(d)),sin(radians(d)); return np.array([[c,-s,0],[s,c,0],[0,0,1.]])
def autour(u,d): u=nz(u); a=radians(d); K=np.array([[0,-u[2],u[1]],[u[2],0,-u[0]],[-u[1],u[0],0]]); return np.eye(3)+sin(a)*K+(1-cos(a))*K@K
def minrot(a,b):
    a,b=nz(a),nz(b); v=np.cross(a,b); s=np.linalg.norm(v); c=a@b
    return np.eye(3) if s<1e-8 else autour(v,degrees(np.arctan2(s,c)))
def rotv(R): a=np.arccos(np.clip((np.trace(R)-1)/2,-1,1)); return np.zeros(3) if a<1e-7 else a/(2*sin(a))*Vv(R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1])
def expv(w): n=np.linalg.norm(w); return np.eye(3) if n<1e-9 else autour(w,degrees(n))
def slp(A_,B_,t): return A_@expv(rotv(A_.T@B_)*t)
def euler(p): return rz(p[2])@rx(p[0])@ry(p[1])      # (penché en avant, penché à gauche, tourné vers sa gauche)
def repere(d,h): d=nz(d); h=nz(h-d*(h@d)); return np.stack([d,h,np.cross(d,h)],1)
DOIGTS=('index','middle','ring','pinky')
class Corps:
    hampe=staticmethod(lambda z:.0165)
    rayon=.016      # l'épaisseur du manche tenu, quand le geste n'en dit rien ; troupe.py la mesure sur l'arme
    def __init__(s,A):
        s.B={n:(np.array(a,float),np.array(b,float),p) for n,(a,b,p) in A['B'].items()}; B=s.B; s.sol={}
        s.d={n:nz(b-a) for n,(a,b,p) in B.items()}; s.main={}; s.jambe={}
        for c,sg in(('l',1),('r',-1)):
            w=B['hand_'+c][0]; k=(B['index_01_'+c][0]+B['pinky_01_'+c][0])/2; f=nz(k-w); a=B['index_01_'+c][0]-B['pinky_01_'+c][0]; a=nz(a-f*(a@f)); n=np.cross(f,a)*sg; s.main[c]=dict(f=f,a=a,n=n,L=np.linalg.norm(k-w)); s.main[c]['poigne']=Main(A,s.B,s.main[c],c)
    # ---- squelette direct
    def place(s,D,ph):
        """positions des têtes d'os pour des rotations D et un bassin en ph"""
        P={}
        def f(n):
            if n in P: return P[n]
            a,_,p=s.B[n]; P[n]=np.array(ph) if n=='pelvis' else a if not p else f(p)+D.get(p,np.eye(3))@(a-s.B[p][0]); return P[n]
        for n in s.B: f(n)
        return P
    def deux_os(s,D,P,a,b,but,pole,etend=.998):
        """hanche-genou-cheville ou épaule-coude-poignet : le milieu va du côté du pôle"""
        o=P[a]; l1=np.linalg.norm(s.B[b][0]-s.B[a][0]); fin={'calf':'foot','lowerarm':'hand'}[b[:-2]]+b[-2:]; l2=np.linalg.norm(s.B[fin][0]-s.B[b][0]); v=but-o; L_=np.linalg.norm(v); u=v/max(L_,1e-9); L_=min(L_,(l1+l2)*etend); L_=max(L_,abs(l1-l2)*1.05); x=(l1*l1-l2*l2+L_*L_)/(2*L_); h=max(l1*l1-x*x,0)**.5; q=pole-u*(pole@u); q=nz(q) if np.linalg.norm(q)>1e-6 else nz(np.cross(u,Vv(1,0,0)))
        m=o+u*x+q*h; e=o+u*L_; d1,d2=nz(m-o),nz(e-m); r1,r2=s.d[a],s.d[b]; ax0=nz(np.cross(r1,r2)); ax=np.cross(u,q)*np.sign((np.cross(d1,d2)@np.cross(u,q)) or 1); D[a]=repere(d1,ax)@repere(r1,ax0).T; D[b]=repere(d2,ax)@repere(r2,ax0).T; P[b]=m; P[fin]=e; return e
    def pose(s,p):
        """p : dictionnaire (voir gestes en bas) ; rend (D, position du bassin)"""
        if 'ecu' in p and getattr(s,'ecart',None) and not p.get('ecarte'): __import__('bouclier').ecarte(p,s.ecart[0],s.instant,s.ecart[1]); p['ecarte']=True      # le bouclier avancé juste assez pour que le corps ne le traverse pas (bouclier.py)
        B=s.B; D={'Root':np.eye(3)}; ph=B['pelvis'][0]+Vv(*p.get('bassin',(0,0,0))); Rb=euler(p.get('bassin_r',(0,0,0))); D['pelvis']=Rb; dos=np.array(p.get('dos',(0,0,0)),float); R=Rb
        for n,k in(('spine_01',.28),('spine_02',.34),('spine_03',.38)): R=R@euler(dos*k); D[n]=R
        t=np.array(p.get('tete',(0,0,0)),float)
        if 'regard' in p: # la tête garde le regard : penchée / tournée dans l'absolu
            G=euler(p['regard']); D['neck_01']=slp(R,G,.45); D['head']=slp(R,G,.92)
        else: D['neck_01']=R@euler(t*.4); D['head']=D['neck_01']@euler(t*.6)
        if 'cou' in p: v,k=np.array(p['cou'][:3],float),p['cou'][3]; a=.5*(degrees(np.arctan2(R[1,0],R[0,0]))+p.get('regard',(0,0,0))[2]); Y=rz(a); D['neck_01']=slp(D['neck_01'],minrot(Y@s.d['neck_01'],v)@Y,k)      # le cou couché dans une direction : la joue va à la crosse
        P=s.place(D,ph)
        for c,sg in(('l',1),('r',-1)):   # jambes
            q=p.get('pied_'+c,(0,0,0,0,0)); s.pied(D,P,c,q,p.get('genou_'+c))
        for c,sg in(('l',1),('r',-1)): s.bras(D,P,c,sg,p)
        return D,ph
    def pied(s,D,P,c,q,pole=None):
        """q : (dx, dy, dz, tourné, talon levé) ; talon levé > 0 : les orteils restent au sol ; < 0 : on pose le talon"""
        B=s.B; dx,dy,dz,ya,pi_=q; pv=B['ball_'+c][0]*[1,1,0] if pi_>=0 else B['foot_'+c][0]*[1,1,0]+Vv(0,.045,0); R=rz(ya)@rx(pi_); ch=pv+Vv(dx,dy,dz)+R@(B['foot_'+c][0]-pv); D['foot_'+c]=R; D['ball_'+c]=rz(ya) if pi_>0 else R
        s.deux_os(D,P,'thigh_'+c,'calf_'+c,ch,rz(ya)@Vv(.10*(1 if c=='l' else -1),-1,0) if pole is None else np.array(pole,float))
    def saisie(s,c,g,h,e,r=.016,biais=22,paume=None):
        """la main c fermée sur un manche : g le point tenu, h l'axe (vers le pouce), e la direction de l'avant-bras ; paume : (où elle regarde, avec quelle force 0..1), si on veut en décider"""
        m=s.main[c]; h=nz(h); u=e-h*(e@h); u=nz(u) if np.linalg.norm(u)>1e-3 else nz(np.cross(h,Vv(0,0,1))); u=u if paume is None else nz(u*(1-paume[1])+nz(np.cross(np.array(paume[0],float),h))*(1 if c=='r' else -1)*paume[1]); b=radians(biais); f=cos(b)*u+sin(b)*h; a=cos(b)*h-sin(b)*u; n=np.cross(f,a)*(1 if c=='l' else -1); R=np.stack([f,a,n],1)@np.stack([m['f'],m['a'],m['n']],1).T
        o=m['poigne']; return R,g-f*m['L']*o.k-n*(o.paume+r-.0015)
    def bras(s,D,P,c,sg,p):
        B=s.B; ch=D['spine_03']; ep='clavicle_'+c; ua,la,ha='upperarm_'+c,'lowerarm_'+c,'hand_'+c; q=p.get('main_'+c); a_,b_=p.get('hausse_'+c,(0.,0.)); D[ep]=ch@rz(-sg*b_)@ry(-sg*a_); E0=D[ep]@ch.T; P[ua]=P[ep]+D[ep]@(B[ua][0]-B[ep][0])      # hausse : l'épaule levée de tant, avancée de tant (degrés)
        coude=np.array(p.get('coude_'+c,(.55*sg,.45,-.75)),float); coude=ch@coude if not p.get('coude_monde') else coude
        if 'outil' in p and ('prise_'+c) in p:   # tenir l'outil
            g0,h=np.array(p['outil'][0],float),nz(np.array(p['outil'][1],float)); g=g0+h*p['prise_'+c]; q=('tient',g,h)
        def epaule(but):
            v=but-P[ep]; k=p.get('epaule',.22); D[ep]=slp(np.eye(3),minrot(ch@(B[ua][0]-B[ep][0]),v),k)@E0@ch; P[ua]=P[ep]+D[ep]@(B[ua][0]-B[ep][0])
        if c=='l' and 'ecu' in p: g0,nn,hh=(np.array(x,float) for x in p['ecu']); nn=nz(nn); q=('tient',g0-nn*.060,nz(hh-nn*(hh@nn)))   # la poignée derrière le bouclier
        if q is None: q=('pend',8,14,12)
        if q[0]=='tient':
            _,g,h=q; epaule(g); e=nz(g-P[ua]); bi=p.get('biais_'+c,p.get('biais',22))
            for _ in range(6):
                R,w=s.saisie(c,g,h,e,p.get('rayon',s.rayon),bi,p.get('paume_'+c)); fin=s.deux_os(D,P,ua,la,w,coude); e=nz(P[ha]-P[la])
            D[ha]=R; ferme=('manche',p.get('rayon',s.rayon),bi); s.torsion(D,c)
        elif q[0]=='va':   # le poignet va à un point ; doigts selon f (direction) et n (paume)
            _,w,f,n=q[:4]; epaule(np.array(w,float)); s.deux_os(D,P,ua,la,np.array(w,float),coude); f=nz(np.array(f,float)); n=np.array(n,float); n=nz(n-f*(n@f)); a=np.cross(n,f)*(1 if c=='l' else -1); m=s.main[c]; D[ha]=np.stack([f,a,n],1)@np.stack([m['f'],m['a'],m['n']],1).T; ferme=q[4] if len(q)>4 else (22,28,18); s.torsion(D,c)
        else:   # pend : (écarté, en avant, coude plié[, tourné]) le long du corps
            _,ec,av,co=q[:4]; u=ch@rx(-av)@ry(-ec*sg)@Vv(0,0,-1); ax=nz(ch@Vv(1,0,0)); v=autour(ax,-co)@u; D[ua]=repere(u,-ax)@repere(s.d[ua],nz(np.cross(s.d[ua],s.d[la]))).T if 0 else minrot(s.d[ua],u); D[la]=minrot(D[ua]@s.d[la],v)@D[ua]; P[la]=P[ua]+D[ua]@(B[la][0]-B[ua][0])
            f=v; n=nz(ch@Vv(-sg,.15,0)); n=nz(n-f*(n@f)); a=np.cross(n,f)*(1 if c=='l' else -1); m=s.main[c]; D[ha]=np.stack([f,a,n],1)@np.stack([m['f'],m['a'],m['n']],1).T; ferme=(24,30,20); s.torsion(D,c)
        s.doigts(D,c,p.get('doigts_'+c,ferme))
    def torsion(s,D,c):
        """l'avant-bras partage la rotation du poignet : la peau ne s'étrangle pas"""
        la,ha='lowerarm_'+c,'hand_'+c; u=D[la]@s.d[la]; R=D[ha]@D[la].T; w=rotv(R); D[la]=autour(u,degrees((w@u)*.55))@D[la]
    def doigts(s,D,c,f):
        m=s.main[c]; H=D['hand_'+c]
        if f[0]=='manche': [D.__setitem__(b,H@R) for b,R in m['poigne'].serre(*f[1:]).items()]; return      # chaque phalange touche le manche (poigne.py)
        for j,q in enumerate(DOIGTS):
            R=H; u0=nz(np.cross(s.d[f'{q}_01_{c}'],m['n']))
            for i in(1,2,3): R=R@autour(u0,f[i-1]*(1+.06*j)); D[f'{q}_0{i}_{c}']=R
        k=min(1,f[0]/58); sg=1 if c=='l' else -1; R=H@autour(m['f'],-sg*38*k)@autour(np.cross(m['a'],m['n']),0)
        for i,g in((1,18),(2,34),(3,38)): t=s.d[f'thumb_0{i}_{c}']; R=R@autour(np.cross(t,nz(m['n']*.55-m['a']*.85)),g*k); D[f'thumb_0{i}_{c}']=R
def en_main(C,D,ph,c,biais=22,r=.016):
    """le manche tel que la main c le tient : (point, axe)"""
    P=C.place(D,ph); m=C.main[c]; b=radians(biais); H=D['hand_'+c]; o=m['poigne']; return P['hand_'+c]+H@(m['f']*m['L']*o.k+m['n']*(o.paume+r-.0015)),H@(m['a']*cos(b)+m['f']*sin(b))
# ---- du mouvement : des poses clés, puis des courbes
def _plat(p):
    v=[];k=[]
    for n in sorted(p):
        x=p[n]
        if isinstance(x,(int,float)): v.append(float(x)); k.append((n,None))
        elif isinstance(x,tuple) and not any(isinstance(y,(str,tuple)) for y in x): v+=list(map(float,x)); k.append((n,len(x)))
        else: k.append((n,'fixe',x))
    return np.array(v),k
def _releve(v,k):
    p={};i=0
    for q in k:
        if len(q)==3: p[q[0]]=q[2]
        elif q[1] is None: p[q[0]]=v[i]; i+=1
        else: p[q[0]]=tuple(v[i:i+q[1]]); i+=q[1]
    return p
def courbe(cles,boucle=True):
    """cles : [(instant 0..1, pose)] ; rend la fonction instant -> pose (courbes monotones : pas de dépassement)"""
    from scipy.interpolate import PchipInterpolator
    base=dict(cles[0][1]); L_=[]
    for t,p in cles: base={**base,**p}; L_.append((t,dict(base)))
    V_=[_plat(p) for _,p in L_]; k=V_[0][1]; X=np.array([t for t,_ in L_]); Y=np.stack([v for v,_ in V_])
    if boucle: n=len(X); X=np.concatenate([X-1,X,X+1]); Y=np.concatenate([Y,Y,Y])
    f=PchipInterpolator(X,Y,axis=0); return lambda t:_releve(f(t%1 if boucle else t),k)
def manche(p):
    """outil dit en angles : outil_p (le point), outil_a (élévation, azimut) -> outil ; azimut 0 : devant (-Y), 90 : à gauche"""
    p=dict(p)
    if 'outil_p' in p: e,a=map(radians,p['outil_a']); p['outil']=(p['outil_p'],(cos(e)*sin(a),-cos(e)*cos(a),sin(e)))
    return p
# ---- la marche : courbes mesurées sur une vraie marche (capture CMU 104_02), appui exact : le pied posé ne glisse jamais
_T=np.arange(17)/16
_PIQUE=np.array([-19,-9,-2,0,0,0,1,3,7,15,30,50,56,37,9,-10,-19.])     # talon levé (+), pointe levée (-)
_LEVE=np.array([0,0,0,0,0,0,0,0,0,0,.006,.045,.085,.080,.048,.016,0])   # hauteur du pivot en l'air
_BAS=np.array([-.011,-.018,-.014,-.001,.009,.010,.005,-.002,-.011,-.018,-.014,-.001,.009,.010,.005,-.002,-.011])
def _c(y,t):
    from scipy.interpolate import CubicSpline
    return float(CubicSpline(_T,y,bc_type='periodic')(t%1))
APPUI=.60
def pas(t,foulee,ecart=.05,ouvert=7,ampl=1.,haut=1.):
    """le pied droit à l'instant t du pas (0 : il se pose devant) ; le corps avance de `foulee` mètres par cycle"""
    t%=1; milieu=.27; a0,a1=-milieu*foulee,(APPUI-milieu)*foulee
    if t<=APPUI: y=a0+foulee*t; z=0.
    else: u=(t-APPUI)/(1-APPUI); m=foulee*(1-APPUI); y=(2*u**3-3*u*u+1)*a1+(u**3-2*u*u+u)*m+(-2*u**3+3*u*u)*a0+(u**3-u*u)*m; z=max(0,_c(_LEVE,t))*haut
    return (0.,y,z,0.,_c(_PIQUE,t)*ampl)
def marche(C,t,foulee=1.30,vif=1.,ecart=.075,ouvert=7,ampl=1.):
    """la pose de marche à l'instant t ; vif : balancement du haut du corps"""
    c=cos(2*pi*t); s=sin(2*pi*t); xl=C.B['foot_l'][0][0]; r=pas(t,foulee,ampl=ampl); l=pas(t+.5,foulee,ampl=ampl)
    return dict(bassin=(-.020*sin(2*pi*(t-.05)),0,-.040+_c(_BAS,t)*1.25),bassin_r=(3,3.2*sin(2*pi*(t-.06)),6.5*c),dos=(5,-4.0*sin(2*pi*(t-.06)),-14*c*vif),regard=(6,0,1.5*c),
        pied_r=(xl-ecart,r[1],r[2],-ouvert,r[4]),pied_l=(ecart-xl,l[1],l[2],ouvert,l[4]),
        main_r=('pend',11,-2-22*cos(2*pi*(t-.03))*vif,16+10*(1-cos(2*pi*(t-.08)))*vif),main_l=('pend',11,-2+22*cos(2*pi*(t-.03))*vif,16+10*(1+cos(2*pi*(t-.08)))*vif),epaule=0)
# ---- une capture entière, reportée os par os (chutes)
def capture(C,fichier,a,b,n,cap=0,bras=True):
    from bvh import lire
    N,_,P,G_,dt=lire(fichier); ix={k:i for i,k in enumerate(N)}; Y=rz(cap); d0=lambda x,y:nz(P[0,ix[y]]-P[0,ix[x]]); e=(np.linalg.norm(C.B['calf_l'][0]-C.B['thigh_l'][0])+np.linalg.norm(C.B['foot_l'][0]-C.B['calf_l'][0]))/(np.linalg.norm(P[0,ix['LeftLeg']]-P[0,ix['LeftUpLeg']])+np.linalg.norm(P[0,ix['LeftFoot']]-P[0,ix['LeftLeg']])); L_=[]
    for q in np.linspace(a,b,n):
        i=int(round(q)); r=lambda k:Y@G_[i,ix[k]]@G_[0,ix[k]].T; D={'Root':np.eye(3),'pelvis':r('Hips'),'spine_01':slp(r('Hips'),r('Spine1'),.4),'spine_02':slp(r('Hips'),r('Spine1'),.75),'spine_03':r('Spine1'),'neck_01':slp(r('Spine1'),r('Head'),.5),'head':r('Head')}
        for c,S_,sg in(('l','Left',1),('r','Right',-1)):
            D['clavicle_'+c]=D['spine_03']
            for o,x,y in(('upperarm',S_+'Arm',S_+'ForeArm'),('lowerarm',S_+'ForeArm',S_+'Hand'),('thigh',S_+'UpLeg',S_+'Leg'),('calf',S_+'Leg',S_+'Foot')): D[f'{o}_{c}']=r(x)@minrot(C.d[f'{o}_{c}'],d0(x,y))
            D['hand_'+c]=D['lowerarm_'+c]; D['foot_'+c]=r(S_+'Foot'); D['ball_'+c]=D['foot_'+c]; C.doigts(D,c,(26,32,20))
        h=(P[i,ix['LeftUpLeg']]+P[i,ix['RightUpLeg']])/2*e@Y.T; L_.append((D,h-D['pelvis']@((C.B['thigh_l'][0]+C.B['thigh_r'][0])/2-C.B['pelvis'][0])))
    return L_
RAYONS={'head':.13,'spine_03':.125,'spine_02':.115,'spine_01':.11,'pelvis':.105,'lowerarm_l':.055,'lowerarm_r':.055,'hand_l':.040,'hand_r':.040,'calf_l':.07,'calf_r':.07,'foot_l':.085,'foot_r':.085,'ball_l':.03,'ball_r':.03,'middle_03_l':.02,'middle_03_r':.02}
def au_sol(C,L_,supp={}):
    """toujours un point du corps au ras du sol, jamais dessous"""
    dz=[]
    for D,ph in L_:
        P=C.place(D,ph); Z=[P[k][2]-r for k,r in {**RAYONS,**supp}.items()]+[(P['foot_'+c]+D['foot_'+c]@Vv(0,.055,-.075))[2] for c in 'lr']+[(P['head']+D['head']@Vv(0,.06,.14))[2]-.10]; dz.append(min(Z))
    return [(D,ph-[0,0,z]) for (D,ph),z in zip(L_,dz)]
def verifie(C,p,D,ph):
    """écart (mm) entre les pieds et leur but, et le point le plus bas : 0 attendu"""
    P=C.place(D,ph); e=0
    for c in 'lr':
        dx,dy,dz,ya,pi_=p['pied_'+c]; pv=C.B['ball_'+c][0]*[1,1,0] if pi_>=0 else C.B['foot_'+c][0]*[1,1,0]+Vv(0,.045,0); e=max(e,np.linalg.norm(P['foot_'+c]-(pv+Vv(dx,dy,dz)+rz(ya)@rx(pi_)@(C.B['foot_'+c][0]-pv))))
        if 'outil' in p and ('prise_'+c) in p: g=np.array(p['outil'][0])+nz(np.array(p['outil'][1]))*p['prise_'+c]; m=C.main[c]; q=P['hand_'+c]+D['hand_'+c]@(m['f']*m['L']*m['poigne'].k+m['n']*(m['poigne'].paume+p.get('rayon',C.rayon)-.0015)); e=max(e,np.linalg.norm(q-g))
    return e*1000
# ---- sur le squelette de Blender
def applique(arm,C,D,ph):
    from mathutils import Matrix as M, Vector as V
    from humain import ordre
    pose={}
    for n in ordre(C.B):
        pb=arm.pose.bones[n]; rest=pb.bone.matrix_local; par=C.B[n][2]; h=V(C.B[n][0]) if not par else V(ph) if n=='pelvis' else pose[par]@pb.parent.bone.matrix_local.inverted()@V(C.B[n][0])
        T=(M([list(map(float,r)) for r in D.get(n,np.eye(3))])@rest.to_3x3()).to_4x4(); T.translation=h; pose[n]=T; bs=rest.inverted()@T if not par else rest.inverted()@pb.parent.bone.matrix_local@pose[par].inverted()@T; pb.rotation_mode='QUATERNION'; l,q,_=bs.decompose(); pb.location=l; pb.rotation_quaternion=q
    return pose
