# samourais2.py : la suite de l'armée des Samouraïs. Les pièces légères (chapeaux, ceintures de soie nouées, kimono, bourses, fleurs), puis le samouraï au sabre, le lancier, l'archère et la paysanne.
from samourais import *; from samourais import _joint,_poids,_brode,_bro,_tour
from boreens2 import longs
from tenues2 import arc_
import tenues2
# ---- les étoffes
def ivoire_(nom,c=(.60,.545,.455)): return soie_(nom,c)
def matieres_legeres(X):
    X.creme=ivoire_('creme',(.46,.40,.315)); X.blanc_s=ivoire_('blanc_s',(.66,.63,.57)); X.rouge_s=soie_('rouge_so',(.20,.014,.016)); X.petale=m_uni('petale',(.74,.225,.255),.55,0,.12); X.coeur=m_uni('coeur',(.62,.055,.060),.5,0,.1); X.kaki=soie_('kaki',(.085,.080,.078)); X.brun_s=etoffe('brun_s',(.052,.034,.024),1.05,ombre=(.35,.33,.36),ech=9,rug=.88)
    X.cuir2=cuir_('cuir2_s',(.092,.036,.016),.44,.40,.22); X.osier=cuir_('osier',(.36,.225,.100),.75,.5); X.cale=cuir_('cale',(.34,.150,.045),.34,.35); X.equipe=[m for m in X.equipe]; return X
def ruban(nom,C,W,mat,ep=.004,bombe=.0,n=5):
    """un ruban : la ligne du milieu, la demi-largeur en chaque point (un vecteur), un léger bombé"""
    C=np.array(C,float); W=np.array(W,float); T=np.gradient(C,axis=0); N=np.cross(T,W); N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9); G=[[tuple(c+w*q+k*bombe*(1-q*q)) for q in np.linspace(-1,1,n)] for c,w,k in zip(C,W,N)]
    o=grille(nom,G,mat,False); m=o.modifiers.new('e','SOLIDIFY'); m.thickness=ep; m.offset=0; return maille(o)
def lisse_p(P,n):
    from scipy.interpolate import CubicSpline as CS; P=np.array(P,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; return CS(s/s[-1],P)(np.linspace(0,1,n))
def poids_taille(A,zc,bouts=False):
    b_=bas_(A)
    def f(q):
        h=float(st(q[2],zc-.01,zc+.09))*.75; e={'pelvis':1-h,'spine_01':h}
        if not bouts: return e
        k=float(st(-q[2],-(zc-.03),-(zc-.20)))*.75; g=b_(q); return {b:e.get(b,0)*(1-k)+g.get(b,0)*k for b in set(e)|set(g)}
    return f
class Taille:
    """le tour de taille habillé, lissé : r(angle en degrés compté de face, hauteur), p(angle, hauteur, en avant)"""
    def __init__(s,objs,z0,z1,c=(0.,0.),flou=(1.2,4.)):
        from scipy.interpolate import RectBivariateSpline as RB; from scipy.ndimage import gaussian_filter; B=appui(objs); s.c=c; s.an=np.linspace(-180,180,73)[:-1]; s.zs=np.linspace(z0,z1,22); R=np.array([[autour_(B,rad_(a)-pi/2,z,c,0.) for a in s.an] for z in s.zs])
        for l in R: q=np.nonzero(l>.02)[0]; l[:]=np.interp(np.arange(len(l)),q,l[q],period=len(l)) if len(q) else .16
        R=np.maximum(gaussian_filter(R,flou,mode=('nearest','wrap')),gaussian_filter(R,(.6,1.2),mode=('nearest','wrap'))-.002); s.R=RB(s.zs,np.r_[s.an-360,s.an,s.an+360],np.c_[R,R,R],kx=2,ky=3,s=0)
    def r(s,a,z): return s.R.ev(np.clip(z,s.zs[0],s.zs[-1]),np.asarray(a,float))
    def p(s,a,z,d=0.): a=np.atleast_1d(np.asarray(a,float)); z=np.broadcast_to(np.asarray(z,float),a.shape); r=s.r(a,z)+d; b=rad_(a)-pi/2; return np.stack([s.c[0]+r*np.cos(b),s.c[1]+r*np.sin(b),z],-1)
def obi(A,X,T,zc,larg,mat,ec=.006,tours=3,ep=.006,penche=0.,nom='obi'):
    """la ceinture de soie : plusieurs tours serrés, le bord de chacun passe sur le précédent"""
    an=np.linspace(-180,180,97)[:-1]; G=[]; n=5*tours+1
    for i in range(n): v=i/(n-1); k=(v*tours)%1. if i<n-1 else 1.; z=zc-larg/2+larg*v; G.append(T.p(an,z+penche*np.sin(rad_(an))+.0035*np.sin(rad_(an)*3+i*.7),ec+.0065*k+.0022*np.sin(rad_(an)*7+i*1.9)*np.sin(v*9)))
    G=[[tuple(p) for p in l] for l in G]; o=grille(nom,G,mat); m=o.modifiers.new('e','SOLIDIFY'); m.thickness=ep; m.offset=-1; return [coud(maille(o),A,poids_taille(A,zc))]
def noeud_obi(A,X,T,zc,a0,mat,longs_=(.20,.30),w=.026,k=1.,ec=.016,frange=None,bouts=True,ecarts=(-.016,.020)):
    """le nœud de la ceinture : deux coques, le cœur serré, deux bouts qui pendent"""
    def pt(x,z,e): a=a0+math.degrees(x/max(float(T.r(a0,zc)),.1)); q=T.p(a,zc+z,0.)[0]; m=nzv(np.array([q[0]-T.c[0],q[1]-T.c[1],0])); return q+m*(e*k+ec)
    up=np.array([0,0,1.]); O=[]; f=poids_taille(A,zc,True)
    for s in(1,-1):
        P=lisse_p([pt(s*x*k,z*k,e) for x,z,e in((.004,.000,.022),(.040,.016,.034),(.078,.010,.034),(.094,-.006,.022),(.078,-.010,.010),(.040,.002,.006),(.004,-.002,.008))],30); u=np.linspace(0,1,30); W=np.array([up*w*k*(.42+.62*math.sin(pi*q)**.7) for q in u]); O.append(ruban('coque',P,W,mat,.0042,.004))
    O.append(coud(boule_('coeur-noeud',tuple(pt(0,.0,.022)),.021*k,mat,(1.0,.80,1.15),3),A,f)); g=O.pop()
    if bouts:
        for (x1,lo,x0) in((ecarts[0],longs_[0],-.004),(ecarts[1],longs_[1],.006)):
            m=22; t=np.linspace(0,1,m); P=[]; r=None
            for q in t: x=x0+(x1*2.0-x0)*st(q,0,.35)+.004*math.sin(q*7+lo*20); p=pt(x,-.004-lo*q,.014-.010*q); e=np.linalg.norm(p[:2]); r=e if r is None else max(e,r-.0012); p[:2]*=r/e; P.append(p)
            P=np.array(P); n_=np.array([nzv(np.array([p[0],p[1],0])) for p in P]); W=np.cross(n_,up); W/=np.linalg.norm(W,axis=1,keepdims=True); W*=(w*.92*(.45+.55*st(t,0,.22)))[:,None]; O.append(ruban('bout-noeud',P,W,mat,.0040,.0035*np.sin(1.)))
            if frange: O.append(gland(X,P[-1],(0,0,-1),.075,.016,frange,False))
    return [g]+[coud(o,A,f) for o in O]
# ---- le haut du kimono et ses manches
def haut_s(A,X,mat,k=-.45,d=.016,amp=.012,ouvre=True,bas=-.10,creux=1.330,larg=.80,col=(1.50,-.35)):
    """le buste du kimono, croisé en V, et le départ des manches ; k : où s'arrête la manche (négatif : sur le haut du bras)"""
    dz=A['dz']; zc=A['mes']['zc']; V_=[((0,-.1,creux+dz),(s*larg,0,-.50),(lambda s:lambda q:(q.y<-.01)and(q.x*s>=-.0005)and(q.x*s<.11)and(q.z>creux-.05+dz))(s)) for s in(1,-1)] if ouvre else []; C_=[]
    for c,s in(('l',1),('r',-1)): a,e,h,k_,l=axe_bras(A,c,'upperarm_' if k<0 else 'lowerarm_'); C_.append((a+e*l*(1+k if k<0 else k),-e,(lambda s:lambda q:q.x*s>.17)(s)))
    o=peau(A,'corsage',lambda C,D:(tors_(D)+bras_(D)>.45)&(C[:,2]>zc+bas),mat,lambda Q:d+amp*st(np.abs(Q[:,0]),.20,.36)+plis(Q,18,.010,(1,1,.35)),1,.006,C_+[((0,0,col[0]+dz),(0,col[1],-1))]+V_,groupes=('helper-tights',)); return [uv_manches(A,o)]
def double_(o,mat):
    """la doublure : l'envers de l'étoffe prend une autre matière, et bouge avec elle"""
    o.data.materials.append(mat); o['double']=1
    for m in o.modifiers:
        if m.type=='SOLIDIFY': m.material_offset=1
    return o
def manches_k(A,X,mat,fin=.60,r0=.070,evase=.040,tombe=.10,n=18,m=36,doublure=None,haut=.13,ech=2.4,tours=2):
    """les larges manches du kimono : elles s'ouvrent vers le bout et pendent sous l'avant-bras ; fin : la part de l'avant-bras couverte ; la bande brodée suit le bord"""
    O=[]
    for c,s in(('l',1),('r',-1)):
        a,d1,h,k,l1=axe_bras(A,c); b,d2,_,_,l2=axe_bras(A,c,'lowerarm_'); L_=l1+l2*fin; G=[];U=[];E=[]
        for i in range(n):
            t=i/(n-1); u=-.035+(L_+.035)*t; q=a+d1*u if u<l1 else b+d2*(u-l1); d=nzv(d1*(1-st(u,l1*.70,l1*1.25))+d2*st(u,l1*.70,l1*1.25)); ba=nzv(P3(0,.10,-1)-d*(P3(0,.10,-1)@d)); co=np.cross(d,ba); v=float(st(t,.20,1)); r=r0+evase*v-.010*float(st(-t,-.12,0)); g=[]
            for j in range(m): x=2*pi*j/m; y=cos(x); w=1+.045*sin(5*x+t*4)*float(st(t,.1,.6)); g.append(tuple(q+ba*(y*r*w+tombe*v*max(0,y)**1.6)+co*sin(x)*r*w*(1-.22*v))); U.append((x*.085*ech,-u*ech)); E.append((x/(2*pi)*tours,(L_-u)/haut,0))
            G.append(g)
        def poids(p,a=a,b=b,d2=d2,c=c): t=float(st((p-b)@d2,-.06,.08)); r=float(st(np.linalg.norm(p-a),.02,.11)); return {'upperarm_'+c:(1-t)*(.55+.45*r),'clavicle_'+c:(1-t)*.45*(1-r),'lowerarm_'+c:t}
        o=drape_ferme(A,'manche',G,mat,poids,.0055); bro_(o,U); o.data.attributes.new('cuf','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array(E,'f4').ravel()); O.append(o)
        if doublure: double_(o,doublure)
    return O
def revers_s(A,X,mat,k=-.42,larg=.055,d=.034):
    """les manches courtes retroussées : un revers clair"""
    O=[]
    for c in 'lr': a,e,h,k_,l=axe_bras(A,c); p=a+e*l*(1+k); O.append(bande(A,'revers-manche',p-e*larg*.35,e,larg,mat,lambda Q,d=d:d+plis(Q,30,.010,(1,1,1)),(lambda c:lambda C,D:D['upperarm_'+c]>.5)(c),epais=.012,lisse=2))
    return O
def kimono_jupe(A,X,mat,bas=.50,d=.020,evase=.16,fente=True):
    """le bas du kimono : il croise devant, un pan passe sur l'autre"""
    O=jupe_s(A,X,bas,mat,d,evase); zc=A['mes']['zc']
    if fente:
        T=Taille(O,bas-.01,zc); m=26; t=np.linspace(0,1,m); P=np.array([T.p(18-26*q,zc-.01+(bas+.006-zc+.01)*q,.0045)[0] for q in t]); W=np.array([np.cross(nzv(np.array([p[0],p[1],0])),(0,0,1)) for p in P])*.016; O.append(coud(ruban('lisiere',P,W,X.soie_b,.0055,.002),A,bas_(A)))
    return O
def hakama_s(A,X,mat,bas=.115,amp=.060,serre=False):
    """le large pantalon plissé, jusqu'à la cheville"""
    kz=A['kz']; bas=bas*kz; B=A['B']; ax={c:(np.array(B['thigh_'+c][0]),np.array(B['calf_'+c][1])) for c in 'lr'}
    def f(Q):
        z=Q[:,2]; c=np.where(Q[:,0]>0,1,-1); cx=np.array([np.interp(q,[ax['l'][1][2],ax['l'][0][2]],[ax['l'][1][0],ax['l'][0][0]]) for q in z])*c; a=np.arctan2(Q[:,1],Q[:,0]-cx); ou=1-st(z,.50*kz,.92*kz); return .014+amp*ou+(.012*np.abs(np.sin(a*4.5))-.004)*st(-z,-.95*kz,-.75*kz)
    return [peau(A,'braies',lambda C,D:(jambe_(D)+D['pelvis']+D['foot_l']+D['foot_r']>.5)&(C[:,2]<1.02*kz)&(C[:,2]>bas-.05),mat,f,1,.006,[((0,0,bas),(0,0,1))],groupes=('helper-tights',),lisse=2)]
# ---- les chapeaux
def chapeau_s(A,X,R=.225,H=.185,z=.022,penche=-5,paille=False,fleurs=None,bord=None,bombe=.014,lien=None,mat=None,cotes=0,ov=1.0,ors=()):
    """le chapeau conique, posé bas sur le front : laqué et peint d'une branche de cerisier, ou de paille tressée ; dessous, les baguettes de bambou"""
    q=mesures_tete(A); zr=q['yeux']+z; T0=M.Translation((0,q['cy'],zr))@M.Rotation(rad(penche),4,'X'); cs=[]; n=128; V_=np.r_[0.,.02,.05,.10,np.linspace(.18,1,13)]; f=lambda v:H*(1-v)+bombe*math.sin(pi*v)
    def pt(v,a,d=0.): r=R*v; k=1+(.012*abs(cos(a*cotes/2))**6 if cotes else 0); return (r*cos(a)*k+d*.6*cos(a),r*sin(a)*k*ov+d*.6*sin(a),f(v)+d*.8)
    if not paille:
        o=grille('chapeau',[[pt(v,a) for a in np.linspace(0,2*pi,n+1)[:-1]] for v in V_],mat or (X.g_laque if fleurs else X.laque))
        if fleurs: x0,y0,w,an=fleurs; P=np.array([v.co for v in o.data.vertices]); c,s=cos(rad(an)),sin(rad(an)); x,y=P[:,0]-x0,-(P[:,1])-y0; bro_(o,np.stack([.5+(x*c+y*s)/w,.5-(y*c-x*s)/w],1))
        cs.append(o); cs.append(revolution('cimier',[(.030,H-.030),(.034,H-.018),(.016,H+.006),(.018,H+.020),(.010,H+.036),(.001,H+.042)],X.or_,20))
        cs.append(tube('jonc',[pt(1.0,a) for a in np.linspace(0,2*pi,n+1)[:-1]],.0052,bord or X.laquer,ferme=True,res=3))
        for a0,v0,rr in ors:      # des fleurs d'or posées sur la laque
            b=rad(a0)-pi/2; p,pa,pv=(np.array(q) for q in(pt(v0,b,.0012),pt(v0,b+.05,.0012),pt(v0+.05,b,.0012))); nn=nzv(np.cross(pa-p,pv-p)); nn=nn*(1 if nn[2]>0 else -1); w=fleur(X,rr,X.or_,(0,0,1),(0,0,0),a0); w.data.transform(M.Diagonal((1,1,.25,1))); w.data.transform(V((0,0,1)).rotation_difference(V(tuple(nn))).to_matrix().to_4x4()); w.data.transform(M.Translation(V(tuple(p)))); cs.append(w)
        if cotes: cs+=[tube('cote',[pt(v,2*pi*i/cotes,.0008) for v in np.linspace(.12,.985,10)],.0022,X.laque,res=1) for i in range(cotes)]
        cs.append(grille('dessous',[[pt(v,a,-.006) for a in np.linspace(0,2*pi,n+1)[:-1]][::-1] for v in V_],X.osier))
    else:
        r=np.random.default_rng(3); N_=34 if FIN else 24
        for i in range(N_): v=.03+.97*(i+.5)/N_; e=R/N_*.62; cs.append(tube('tresse',[np.array(pt(v+.004*sin(a*9+i),a,.0016*cos(a*46+pi*i))) for a in np.linspace(0,2*pi,97)[:-1]],e,X.paille,ferme=True,res=2))
        cs+=[tube('nervure',[pt(v,a,.0055) for v in np.linspace(.06,1.0,10)],.0020,X.osier,res=1) for a in np.linspace(0,2*pi,25)[:-1]]+[tube('bord',[pt(1.0,a) for a in np.linspace(0,2*pi,97)[:-1]],.0072,X.paille,ferme=True,res=3),revolution('bouton',[(.026,H-.012),(.024,H+.004),(.012,H+.014),(.001,H+.016)],X.paille,16)]
    cs+=[tube('baguette',[pt(v,a,-.010) for v in np.linspace(.15,.98,8)],.0024,X.bois_s,res=1) for a in np.linspace(0,2*pi,17)[:-1]]
    o=_joint('chapeau',cs); o.data.transform(T0); O=[lie(o,A['arm'],'head')]
    return O+(jugulaire(A,X,None,0,0,True,lien,.0042) if lien else [])
# ---- les petites choses pendues à la ceinture
def prends(O,*noms): return [o for o in O if o.name.split('.')[0] in noms]
def pose_taille(A,o,T,a,z,ec=.012,penche=0.,os_='pelvis'):
    """pose un objet (X à droite, -Y dehors, Z en haut) contre les hanches, à l'angle a"""
    p=np.array(T.p(np.array([float(a)]),z,ec)[0],float); o.data.transform(M.Translation(V(p))@M.Rotation(rad_(a),4,'Z')@M.Rotation(rad(penche),4,'Y')); return lie(o,A['arm'],os_)
def poche_s(X,l=.085,h=.080,e=.036,mat=None):
    m=mat or X.cuir; return _joint('poche',[boite('sac',-l/2,l/2,-e,0,-h,0,m,.012),boite('rabat',-l/2-.004,l/2+.004,-e-.005,.002,-h*.52,.006,m,.010),tube('couture',[(-l/2+.002,-e-.0065,-h*.10),(-l/2+.004,-e-.0065,-h*.40),(-l/2+.018,-e-.0065,-h*.47),(l/2-.018,-e-.0065,-h*.47),(l/2-.004,-e-.0065,-h*.40),(l/2-.002,-e-.0065,-h*.10)],.0014,X.chanvre,res=1),boule_('bouton',(0,-e-.007,-h*.40),.0085,X.or_,(1,.6,1),2),boite('passant',-.014,.014,-.006,.002,-.010,.052,m,.004)])
def calebasse(X,k=1.):
    """la gourde : une calebasse, son cordon noué à la taille du fruit"""
    pr=[(.001,-.128),(.026,-.124),(.044,-.104),(.050,-.082),(.044,-.058),(.026,-.040),(.020,-.032),(.027,-.018),(.029,-.006),(.022,.008),(.010,.016),(.008,.026)]; return poser(_joint('gourde',[revolution('fruit',pr,X.cale,28),revolution('bouchon',[(.0085,.024),(.0105,.028),(.0095,.042),(.001,.045)],X.bois_s,12),corde('corde',[(.022*cos(a),.022*sin(a),-.034+.0016*a) for a in np.linspace(0,4*pi,40)],.0036,X.chanvre,2),corde('corde',[(.020,-.004,-.032),(.026,-.004,.010),(.012,0,.050),(0,0,.085)],.0034,X.chanvre,2)]),M.Scale(k,4))
def boucle_or(X,l=.034,h=.030): return [tube('boucle',[(x,-.004,z) for x,z in((-l/2,-h/2),(l/2,-h/2),(l/2,h/2),(-l/2,h/2))],.0036,X.or_,ferme=True,res=2),tube('ardillon',[(-l/2,-.004,0),(l/2,-.007,0)],.0026,X.or_,res=1)]
def fleur(X,r=.030,mat=None,vers=(0,-1,0),p=(0,0,0),tourne=0.):
    """une fleur de cerisier : cinq pétales échancrés, un peu creusés, le cœur et ses étamines"""
    O=[]; m=mat or X.petale
    for i in range(5):
        a0=2*pi*i/5; G=[]
        for u in np.linspace(.12,1,7):
            l=[]
            for v in np.linspace(-1,1,7): w=min(.64,.54*math.sin(pi*(u*.72+.06))**.6/u); q=u*(1-.15*max(0,1-abs(v)*2.6)*st(u,.75,1.)); a=a0+v*w; l.append((r*q*cos(a),r*q*sin(a),r*(.05+.26*u**2-.12*v*v*u+.05*v*u)))
            G.append(l)
        O.append(grille('petale',G,m,False)); e=O[-1].modifiers.new('e','SOLIDIFY'); e.thickness=r*.045; O[-1]=maille(O[-1])
    O.append(boule_('coeur',(0,0,r*.10),r*.17,X.coeur,(1,1,.6),2)); O+=[tube('etamine',[(0,0,r*.10),(r*.20*cos(a),r*.20*sin(a),r*.24),(r*.34*cos(a),r*.34*sin(a),r*.34)],r*.018,X.or_,res=1) for a in np.linspace(0,2*pi,9)[:-1]]
    o=_joint('fleur',O); d=V(nzv(np.array(vers,float))); o.data.transform(M.Translation(V(p))@V((0,0,1)).rotation_difference(d).to_matrix().to_4x4()@M.Rotation(tourne,4,'Z')); return o
def guetres_s(A,X,haut=.40,mat=None,lien=None,bas=.10):
    """les bandes de jambe : l'étoffe serrée du pied au mollet, trois liens"""
    kz=A['kz']; haut=haut*kz; q=lambda C,D:pied_(C,D)&(C[:,2]>bas-.04)&(C[:,2]<haut+.05); m=mat or X.tabi; return [peau(A,'guetre',q,m,lambda Q:.013+.0035*np.sin(Q[:,2]*170+np.arctan2(Q[:,1],np.abs(Q[:,0])-.1)*1.),1,.005,[((0,0,bas),(0,0,1)),((0,0,haut),(0,0,-1))],groupes=('helper-tights',))]+[bande(A,'lien-r',(0,0,z),(0,.05,1),.019,lien or X.cordb,.0225,q,epais=.008,lisse=2) for z in(haut-.030,haut-.062,.150)]
# ---- la cuirasse laquée d'une pièce, peinte d'une branche de cerisier
def plastron_s(A,X,d=.026,peint=True):
    """le plastron : la plaque de devant peinte, la plaque du dos, les flancs lacés, les bretelles et leurs nœuds rouges"""
    dz=A['dz']; zc=A['mes']['zc']; f=poids_buste(A); b=moule(A,lambda C,D:(tors_(D)>.62)&(C[:,2]>zc-.12)&(C[:,2]<1.47+dz)); T=Tronc(b,zc-.08,1.43+dz,d,(2.5,4.)); A['tronc']=T; c=np.array([0,0,1.25+dz]); O=[]; zb=zc-.004
    for s,zh,dem in((0,1.392,(45.,74.)),(180,1.415,(44.,72.))):
        G=[]
        for v in np.linspace(0,1,18):
            zz=zh+dz+(zb-zh-dz)*v; e=dem[0]+(dem[1]-dem[0])*float(st(v,.22,.52)); u=np.linspace(-1,1,33); k=.030*(1-np.abs(u)**2.2)*(1-v)**2*(1. if s==0 else .5); G.append(T.p(s+u*e,zz-k,.007*math.sin(pi*min(1,v*1.1))))
        O+=[plaque_('plastron',G,c,0,1,X.g_laque if peint and s==0 else X.laque,.004,.006,(1.,0,1),18)]
        if peint and s==0: o=O[-1]; P=np.array([v.co for v in o.data.vertices]); zm=(zh+dz+zb)/2-.020; bro_(o,np.stack([.5+(P[:,0]-.010)/.34,.5+(P[:,2]-zm)/.34],1))
        O+=bord_('jonc',G,c,0,1,X.rouge,.0055,.0062)
        for z in(zb+.055,): O.append(tube('filet',T.p(s+np.linspace(-1,1,33)*(dem[1]-1.),z,.0125),.0026,X.or_,res=2))
    for s in(1,-1):      # les flancs : laqués, lacés de rouge ; la bretelle et son nœud
        G=[T.p(s*np.linspace(66,112,13),z,-.0035) for z in np.linspace(1.215+dz,zb,8)]; O+=[plaque_('flanc',G,c,0,1,X.laque,.002,.005)]
        for z in np.linspace(1.18+dz,zb+.05,4): O.append(corde('corde',T.p(s*np.linspace(68,80,6),z+np.array([0,.010,-.004,.012,-.004,.008]),.0125),.0042,X.rouge,2))
        O.append(bande(A,'bretelle',(s*.108*A['kx'],0,1.40+dz),(s,0,.10),.050,X.laque,d+.010,lambda C,D:(D['spine_03']+D['clavicle_l']+D['clavicle_r']+D['neck_01']>.4)&(C[:,2]>1.355+dz),epais=.008,lisse=3))
        for e in(-1,1): O.append(bande(A,'jonc',(s*(.108*A['kx']+e*.025),0,1.40+dz),(s,0,.10),.008,X.rouge,d+.0125,lambda C,D:(D['spine_03']+D['clavicle_l']+D['clavicle_r']+D['neck_01']>.4)&(C[:,2]>1.355+dz),epais=.009,lisse=3))
        for z,w in((1.372,1.),(1.330,.8)): q=T.p(np.array([s*38.]),z+dz,.022)[0]; O+=[coud(boule_('noeud',tuple(q),.0115,X.rouge,(1.2,.8,1.),2),A,f)]
        q=T.p(np.array([s*38.]),1.372+dz,.022)[0]; g=lambda x,z,e:q+np.array([x,-e,z]); O+=[corde('corde',[g(0,0,0),g(e*.016,.012,.006),g(e*.032,.004,.005),g(e*.030,-.012,.005),g(0,-.002,.006)],.0040,X.rouge,2) for e in(1,-1)]+[gland(X,g(e*.010,-.030,.006),(e*.06,-.08,-1),.050,.0095,X.rouge,False) for e in(1,-1)]
    P_=[o for o in O if any(m.type=='ARMATURE' for m in o.modifiers)]; return P_+[coud(o,A,f) for o in O if o not in P_]
# ---- les armes
def lance_s(X,l=2.16):
    """la lance : hampe laquée de rouge sombre, bagues d'or, un cordon du camp et son gland, le long fer à arête"""
    c=[(.009,l-.37),(.012,l-.345),(.030,l-.310),(.034,l-.270),(.026,l-.15),(.013,l-.05),(0,l)]; pr=[]; F=[]; Z=[l-.37,l-.345,l-.310,l-.270,l-.21,l-.15,l-.09,l-.05,l-.02,l]; w=np.interp(Z,[p[1] for p in c],[p[0] for p in c]); P=[]
    for z,a in zip(Z,w): e=max(.0006,.0085*min(1,(l-z)/.10)); P+=[(a,0,z),(a*.45,e*.55,z),(0,e,z),(-a*.45,e*.55,z),(-a,0,z),(-a*.45,-e*.55,z),(0,-e,z),(a*.45,-e*.55,z)]
    k=8; fer=objet('fer',P,[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(len(Z)-1) for j in range(k)],X.lame_s,False); bro_(fer,[(z,q) for z in Z for q in(0,.6,1,.6,0,.6,1,.6)]); O=[fer]
    O+=[tube('hampe',[(0,0,z) for z in np.linspace(.05,l-.40,14)],.0152,X.laquer,res=3),revolution('talon',[(.001,0),(.011,.004),(.017,.03),(.0190,.075),(.0165,.085)],X.or_,16),revolution('douille',[(.0155,l-.475),(.0205,l-.470),(.0190,l-.455),(.0170,l-.415),(.0215,l-.405),(.0215,l-.392),(.0130,l-.380),(.0105,l-.352),(.001,l-.350)],X.or_,20)]
    for z,h in((.30,.040),(.62,.012),(.80,.040),(1.26,.040),(1.50,.012)): O.append(revolution('bague',[(.0150,z-h/2),(.0185,z-h/2+.002),(.0172,z-h/2+.006),(.0172,z+h/2-.006),(.0185,z+h/2-.002),(.0150,z+h/2)],X.or_,18))
    O+=[corde('corde',[(.0188*cos(a),.0188*sin(a),l-.60+.0105*a) for a in np.linspace(0,2*pi*2.2,60)],.0058,X.cordb,2),corde('corde',[(.018,0,l-.59),(.034,.004,l-.60),(.040,.004,l-.640)],.0050,X.cordb,2),gland(X,(.040,.004,l-.640),(.05,0,-1),.120,.0205,X.cordb,True)]
    O.append(tube('poignee',[(0,0,z) for z in np.linspace(.86,1.21,60)],lambda u:.0172+.0011*sin(u*180),X.cuirn,res=2)); return _joint('lance',O)
def arc_s(X):
    """le grand arc laqué : rotin rouge serré, fleurs d'or, flèches empennées de blanc et de bleu"""
    s=(X.if_,X.plume,X.bleu); X.if_,X.plume,X.bleu=X.laque_a,X.plume_b,X.cordb; O=arc_(X); X.if_,X.plume,X.bleu=s; return O
def laque_arc(nom='laque_a'):
    """la laque brune de l'arc, semée de feuilles d'or et de rotin rouge"""
    m=laque_(nom,(.045,.0085,.0060),.18,vieux=.4); t=m.node_tree; p=principe(m); s=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,repos_(t),s.inputs[0]); z=mth(t,'ABSOLUTE',s.outputs[2]); on=mth(t,'SINE',mth(t,'MULTIPLY',z,520.)); w=mth(t,'MULTIPLY',mth(t,'GREATER_THAN',mth(t,'SINE',mth(t,'MULTIPLY',z,26.)),.55),plage(t,on,-.5,.2,.25,1)); b=p.inputs['Base Color']; k=mixc(t,w,b.links[0].from_socket,(.30,.020,.014)); g=mth(t,'MULTIPLY',mth(t,'GREATER_THAN',bruitr(t,60,2),.63),mth(t,'LESS_THAN',mth(t,'SINE',mth(t,'MULTIPLY',z,26.)),.2)); L(t,mixc(t,g,k,(.72,.42,.11)),b); return m
def carquois_s(A,X,ec=.02,p=(-.040,None,1.235),n=9):
    """le carquois laqué dans le dos, ses flèches à plumes blanches et rouges"""
    cs=[revolution('etui',[(.001,-.30),(.046,-.30),(.050,-.28),(.057,.20),(.061,.215),(.050,.215),(.046,.10),(.001,.10)],X.cuir2,20)]+[revolution('cercle',[(r,z-.014),(r+.007,z-.010),(r+.007,z+.010),(r,z+.014)],X.or_,20) for r,z in((.0485,-.270),(.0535,-.03),(.0570,.190))]; R=random.Random(4)
    for i in range(n):
        a=2*pi*i/(n-1); r=.034*(i>0); x,y=r*cos(a),r*sin(a); hh=.35+.05*R.random(); cs.append(tube('fut',[(x,y,.05),(x*1.35,y*1.35,hh)],.0050,X.bois_s,res=2)); mt=X.rouge_s if i%3==0 else X.plume_b
        for k in range(3): b=2*pi*k/3+i; d=P3(cos(b),sin(b),0)*.024; o=P3(x*1.35,y*1.35,0); cs.append(objet('plume',[tuple(o+P3(0,0,hh-.125)),tuple(o+d+P3(0,0,hh-.100)),tuple(o+d*1.05+P3(0,0,hh-.014)),tuple(o+P3(0,0,hh-.004))],[(0,1,2,3)],mt,False))
    y=p[1] if p[1] is not None else .19; cq=_joint('carquois',cs); cq.data.transform(M.Translation((p[0],y,p[2]+A['dz']))@M.Rotation(-.50,4,'Y')@M.Rotation(.10,4,'X')); return lie(cq,A['arm'],'spine_03')
def panier(X,R=.105,H=.34):
    """la hotte d'osier : des brins tressés passent devant puis derrière les montants"""
    cs=[]; N_=30 if FIN else 20; f=lambda v:R*(.80+.24*v); n=20; q=np.linspace(0,2*pi,121)[:-1]
    for i in range(N_): v=(i+.5)/N_; cs.append(tube('brin',[((f(v)+.0042*cos(n/2*a+pi*i))*cos(a)*1.12,(f(v)+.0042*cos(n/2*a+pi*i))*sin(a)*.86,H*v) for a in q],H/N_*.60,X.osier,ferme=True,res=2))
    cs+=[tube('montant',[(f(v)*cos(a)*1.12,f(v)*sin(a)*.86,H*v) for v in(0,.5,1)],.0045,X.paille,res=1) for a in np.linspace(0,2*pi,n+1)[:-1]]+[corde('corde',[(f(1.03)*cos(a)*1.12,f(1.03)*sin(a)*.86,H*1.01) for a in np.linspace(0,2*pi,49)[:-1]],.0125,X.osier,3,ferme=True),grille('fond',[[(f(0)*k*cos(a)*1.12,f(0)*k*sin(a)*.86,.004) for a in q[::4]] for k in(.02,1.)],X.osier)]
    return _joint('panier',cs)
# ---- les troupes
def samourai(X):
    """le samouraï : tête nue au chignon, cuirasse lacée, petites épaules, large pantalon de soie ; le sabre en main, le fourreau au côté"""
    matieres_samourais(X); matieres_legeres(X); A=corps_sam(X,.82,.42); zc=A['mes']['zc']; X.haka=soie_('haka',(.030,.028,.036)); borde(X.haka,.130*A['kz'],.235*A['kz'],3,'sam-galon'); O=peau_m(A,X)+hakama_s(A,X,X.haka)+manches_s(A,X)+col_s(A,X); X._sans_bretelles=0; del X._sans_bretelles; Cu=cuirasse_s(A,X,glands=False); O+=Cu; T=A['tronc']; J=jupe_s(A,X,.640,d=.030,evase=.16); O+=J
    O+=tassettes_s(A,X,((0,.074),(72,.080),(-72,.080),(144,.078),(-144,.078)),.215,4,sur=J[0])+epaules_s(A,X,.190,.190,4,.086)+canons_s(A,X)+sandales_s(A,X); Ta=Taille(prends(Cu,'lamelles')+J,zc-.10,zc+.10); O+=obi(A,X,Ta,zc+.008,.058,X.soie_b,ec=.012)+noeud_obi(A,X,Ta,zc+.008,-34,X.soie_b,(.17,.25),.021)
    q=Ta.p(52.,zc+.008,.034)[0]; O.append(au_cote(A,X,q,(.34,.66,-.58),(0,0,1),fourreau_(X,.74,poignee=False))); q=Ta.p(38.,zc+.002,.030)[0]; O.append(au_cote(A,X,q,(.44,.60,-.62),(0,0,1),fourreau_(X,.42,X.laquer,lo=.17)))
    O+=visage(A,X)+cheveux_s(A,X); A['outils']={'epee':sabre(X,.76,.034,.27,.085,'epee')}; A['O']=O; return A
def lancier(X):
    """le fantassin : chapeau conique laqué, plastron peint d'une branche de cerisier, chemise claire aux manches brodées de vagues, culotte bouffante"""
    matieres_samourais(X); matieres_legeres(X); A=corps_sam(X,.80,.42); zc=A['mes']['zc']; X.lin_m=borde_attr(ivoire_('lin_m',(.40,.345,.265))); Br=braies_s(A,X,.452,X.brun_s,.062); O=peau_m(A,X)+Br; m=manches_s(A,X,.30,X.lin_m,.030,True,True,.15); O+=m+col_s(A,X); P=plastron_s(A,X); O+=P; T=A['tronc']
    O+=tassettes_s(A,X,((0,.080),(74,.090),(-74,.090),(146,.082),(-146,.082)),.245,5,sur=Br[0]); Ta=Taille(prends(P,'plastron','flanc'),zc-.05,zc+.10); O+=obi(A,X,Ta,zc+.020,.078,X.soie_b,ec=.008)+ceinture_corde(A,X,Ta,zc+.050,.0085,1,(180,0),(.05,.08),d=.016)+noeud_obi(A,X,Ta,zc+.012,16,X.soie_b,(.26,.36),.030,1.15,frange=X.cordb)
    Tb=A['tronc_bas']; O+=[pose_taille(A,poche_s(X,.098,.092,.044),Tb,-58.,zc-.045,.040,2),pose_taille(A,poche_s(X,.082,.082,.040),Tb,66.,zc-.045,.040,-3),pose_taille(A,calebasse(X,1.0),Tb,-84.,zc-.075,.088,6)]
    O+=canons_s(A,X,.40,.93)+guetres_s(A,X,.475)+sandales_s(A,X)+visage(A,X)+cheveux_s(A,X,True)+chapeau_s(A,X,.225,.190,fleurs=(.075,.060,.20,-14),lien=X.cordb,cotes=12); A['outils']={'lance':lance_s(X)}; A['O']=O; return A
def corselet_s(A,X,d=.022):
    """le corselet de cuir de l'archère : cousu au milieu, deux sangles bouclées, les bretelles et la sangle du carquois"""
    dz,zc,kx=A['dz'],A['mes']['zc'],A['kx']; q=lambda C,D:(tors_(D)>.45)&(C[:,2]>.94+dz); O=[peau(A,'corselet',q,X.cuir2,d,1,.008,[((k*.150*kx,0,1.35+dz),(-k,0,.16)) for k in(1,-1)]+[((0,0,1.405+dz),(0,-.55,-1)),((0,0,zc-.02),(0,0,1))],lisse=2,groupes=('helper-tights',))]
    O+=[bande(A,'sangle',(0,0,z),(0,.06,1),.034,X.cuirn,d+.008,lambda C,D:tors_(D)>.5,epais=.008,lisse=2) for z in(zc+.105,zc+.170)]+[bande(A,'filet',(0,0,z),(0,.06,1),.007,X.or_,d+.0105,lambda C,D:tors_(D)>.5,epais=.005,lisse=2) for z in(zc+.105,zc+.170)]
    O+=[bande(A,'bretelle',(k*.100*kx,0,1.35+dz),(k,0,-.30),.036,X.cuir2,d+.008,lambda C,D:(D['spine_03']+D['clavicle_l']+D['clavicle_r']+D['neck_01']>.4)&(C[:,2]>1.32+dz),epais=.008,lisse=2) for k in(1,-1)]+[bande(A,'bandouliere',(0,0,1.250+dz),(-.80,0,.60),.036,X.cuirn,d+.013,lambda C,D:(tors_(D)>.5)&(C[:,2]>1.0+dz)&(C[:,2]<1.50+dz),epais=.008,lisse=2)]
    bv=appui(O[:1]); B=appui(O)
    for z in(zc+.105,zc+.170): y=devant_(B,0,z); b=_joint('boucle',boucle_or(X)); b.data.transform(M.Translation((0,y-.004,z))); O.append(lie(b,A['arm'],'spine_02'))
    for k in(1,-1): z=1.345+dz; x=k*.098*kx; y=devant_(B,x,z); b=_joint('boucle',boucle_or(X,.026,.030)); b.data.transform(M.Translation((x,y-.004,z))); O.append(lie(b,A['arm'],'spine_03'))
    L_=[(0,devant_(bv,0,z)-.0015,z) for z in np.linspace(zc+.02,1.325+dz,16)]; O.append(coud(tube('couture',L_,.0030,X.cuirn,res=2),A,poids_buste(A))); return O
def archere(X):
    """l'archère : kimono aux larges manches fleuries, corselet de cuir, jupe plissée rouge et bleue, pan brodé, fleurs de cerisier dans les cheveux"""
    matieres_samourais(X); matieres_legeres(X); X.laque_a=laque_arc(); X.plume_b=etoffe('plume_b',(.66,.62,.55),.6,ech=20); A=corps_sam(X,.44,.30,'sam-archere',sexe='female',tete=1.12); zc,dz=A['mes']['zc'],A['dz']; X.soie_m=borde_attr(seme_(soie_('soie_m',BLEU_S))); X.rouge_j=borde(soie_('rouge_j',(.17,.011,.014)),.335,.470,3,'sam-galon'); X.equipe+=[X.soie_m]
    O=[peau(A,'peau',lambda C,D:(C[:,2]>zc-.05)&~((tors_(D)>.70)&(C[:,2]<1.36+dz)&(np.abs(C[:,0])<.15))|(mains_(D)>.30),X.chair)]+guetres_s(A,X,.42,X.cuirn,X.rouge)+sandales_s(A,X,X.rouge)+haut_s(A,X,X.soie,-.50)+manches_k(A,X,X.soie_m,.62,.050,.030,.040,doublure=X.rouge_s)+col_s(A,X,((X.blanc_s,.000,-.0190),(X.rouge_s,.0035,-.0040),(X.soie_b,.0070,.0120)),1.300,.0165)
    r,G,b=robe_longue(A,X,X.rouge_j,X.or_,zc,.335,20,.034,.22,.014,filet=False); jette(r[1:]); R=r[0]; O.append(R); Tj=Taille([R],.34,zc,c=(0.,-.012),flou=(1.,5.)); A['tronc_bas']=Tj; O+=[pan_s(A,X,a,w,.325,ec=.014,uv=u) for a,w,u in((24,.098,(0,1,0,1)),(112,.105,(0,1,0,1)),(-118,.105,(1,0,0,1)),(178,.092,(0,1,0,1)))]
    C=corselet_s(A,X); O+=C; Ta=Taille(C[:1]+[R],zc-.12,zc+.12); O+=obi(A,X,Ta,zc+.018,.072,X.soie_b,ec=.012)+noeud_obi(A,X,Ta,zc+.018,30,X.soie_b,(.22,.31),.026,1.05,frange=X.cordb)
    La=lambrequins(A,X,appui([R]+[o for o in O if o.name.startswith('pan')]),(-28,-62,-96,4,150,-150),zh=zc-.012,long_=.17,dem=.048,mat=X.cuir2,bord=X.or_,ec=.024,clou=False); O+=La+[pose_taille(A,poche_s(X,.074,.070,.034),Ta,-40.,zc-.020,.044,3)]
    bv=appui(C[:1])[0]; h=bv.ray_cast(V((-.03,.6,1.25+dz)),V((0,-1,0)))[0]; O+=[carquois_s(A,X,p=(-.035,(h.y if h is not None else .12)+.070,1.235))]
    # l'avant-bras lacé de cuir
    O+=[bande(A,'brassard',*avantbras(A,c,.58,.95),X.cuir2,.0085,(lambda c:lambda C,D:D['lowerarm_'+c]+D['hand_'+c]>.5)(c),groupes=('body',),epais=.006) for c in 'lr']+[bande(A,'lien-r',avantbras(A,c,k,k)[0],avantbras(A,c,k,k)[1],.010,X.rouge,.0145,(lambda c:lambda C,D:D['lowerarm_'+c]+D['hand_'+c]>.5)(c),groupes=('body',),epais=.005) for c in 'lr' for k in(.66,.88)]
    O+=visage(A,X)+cheveux_s(A,X)+fleurs_cheveux(A,X); A['outils']=arc_s(X); A['O']=O; return A
def laniere(A,X,objs,x0,x1,mat,w=.026,z0=None,d=.004,dos=1.10,nom='bretelle',cotes=(1,-1)):
    """une bretelle posée sur l'habit : de la ceinture à l'épaule, puis dans le dos ; elle s'écarte du cou en montant"""
    dz,zc=A['dz'],A['mes']['zc']; B=appui(objs); O=[]; ce=1.235+dz; w_=poids_buste(A)
    for k in cotes:
        P=[]
        for a in np.linspace(-62,232,46):
            t=math.sin(rad(max(0,min(180,a)))) if 0<=a<=180 else 0.; x=k*(x0+(x1-x0)*t); u=np.array([0,-cos(rad(a)),sin(rad(a))]); o=np.array([x,0,ce])+u*.5; h=[b.ray_cast(V(o),V(-u))[0] for b in B]; h=[np.array(q) for q in h if q is not None]
            if h: p=min(h,key=lambda q:np.linalg.norm(q-o)); P.append(p+u*d)
        P=np.array(P); P=P[(P[:,1]<0)&(P[:,2]>(z0 or zc+.05))|(P[:,1]>=0)&(P[:,2]>dos+dz)]
        for _ in range(3): P[1:-1]=(P[:-2]+2*P[1:-1]+P[2:])/4
        O.append(coud(ruban(nom,P,[(w/2,0,-.18*w/2*k*(1 if p[2]>1.36+dz else 0)) for p in P],mat,.006,.0010),A,w_))
    return O
def fleurs_cheveux(A,X,p=(-64,150,1566)):
    """le bouquet de fleurs de cerisier piqué au bord de la queue, deux chaînettes d'or, la longue épingle"""
    q=PN._lieu(A); s=PN._ech(A); O=[]; n0=nzv(P3(-.75,-.62,.28)); w=np.cross(n0,(0,0,1)); w/=np.linalg.norm(w); h=np.cross(w,n0); bv=PN.crane_(A)[0]; c=q(p[0],p[1],p[2]); g=bv.find_nearest(V(c)); c=np.array(g[0])+n0*.012
    for x,z,r,e,t in((0,0,.026,.010,.2),(.030,.016,.021,.004,1.),(-.022,.026,.020,.004,2.),(.010,-.027,.018,.004,.6),(.026,-.020,.014,.0,1.6)): O.append(fleur(X,r,vers=nzv(n0+w*x*6+h*z*6),p=c+w*x+h*z+n0*e,tourne=t))
    for x,l in((-.012,.085),(.004,.105)): a=c+w*x-h*.030+n0*.010; O+=[tube('chainette',[a,a+P3(0,0,-l*.5),a+P3(0,0,-l)],.0016,X.or_,res=1)]+[boule_('perle',tuple(a+P3(0,0,-l*t)),.0036,X.or_,n=1) for t in(.3,.6,.9)]+[revolution('pendeloque',[(.0045,0),(.0055,-.020),(.001,-.024)],X.or_,10)]; O[-1].data.transform(M.Translation(V(tuple(a+P3(0,0,-l)))))
    k=q(0,84,1560); d=nzv(P3(1,-.10,.18)); O+=[tube('epingle',[tuple(k-d*.085),tuple(k),tuple(k+d*.105)],lambda u:.0030+.0010*u,X.laquer,res=2),boule_('perle',tuple(k+d*.108),.0085,X.or_,n=2)]
    o=_joint('fleurs',O); return [lie(o,A['arm'],'head')]
def paysanne(X):
    """la paysanne : grand chapeau de paille, kimono court retroussé, ceinture rouge nouée, hotte et besace d'osier, guêtres de chanvre"""
    matieres_samourais(X); matieres_legeres(X); X.peau_n=X.chair; A=corps_sam(X,.40,.34,'sam-archere',sexe='female',tete=1.12,nue=True); zc,dz=A['mes']['zc'],A['dz']; X.lin_g=etoffe('lin_g',(.34,.285,.205),1.2,ombre=(.42,.40,.42),ech=13,rug=.95); X.soie_k=borde(seme_(soie_('soie_k',BLEU_S),tours=3),.505,.655,3,'sam-galon'); X.equipe+=[X.soie_k]
    O=[peau(A,'peau',lambda C,D:~((tors_(D)>.70)&(C[:,2]>1.02)&(C[:,2]<1.34+dz)&(np.abs(C[:,0])<.150)),X.chair)]+haut_s(A,X,X.soie,-.34,.017,.030,creux=1.300)+revers_s(A,X,X.lin2,-.36)+col_s(A,X,((X.lin2,.000,-.0140),(X.soie_b,.0040,.0060)),1.285,.0200); J=kimono_jupe(A,X,X.soie_k,.505); O+=J
    Ta=Taille(O[1:2]+J[:1],zc-.14,zc+.14); O+=obi(A,X,Ta,zc+.034,.092,X.rouge_s,ec=.008,tours=4)+ceinture_corde(A,X,Ta,zc+.034,.0055,1,(180,0),(.03,.03),d=.016)+noeud_obi(A,X,Ta,zc+.034,-6,X.rouge_s,(.22,.27),.020,.95)
    O+=[pose_taille(A,calebasse(X,1.12),Ta,-32.,zc-.035,.078,-4),pose_taille(A,poche_s(X,.080,.074,.034,X.cuirn),Ta,34.,zc-.015,.030,-3)]
    be=_joint('besace',[poser(panier(X,.070,.135),M.Translation((0,0,-.135)))]); O.append(pose_taille(A,be,Ta,-78.,zc-.085,.105,4)); O.append(coud(corde('corde',[Ta.p(-60.,zc-.02,.040)[0],Ta.p(-66.,zc-.05,.070)[0],Ta.p(-72.,zc-.09,.090)[0]],.0055,X.chanvre,2),A,lambda q:{'pelvis':1.}))
    bv=appui(O[1:2])[0]; h=bv.ray_cast(V((0,.6,1.20+dz)),V((0,-1,0)))[0]; y=(h.y if h is not None else .12)
    pa=poser(panier(X,.112,.36),M.Translation((0,y+.112,1.030+dz))@M.Rotation(rad(-6),4,'X')); O.append(lie(pa,A['arm'],'spine_03')); O+=laniere(A,X,[o for o in O if o.name.split('.')[0] in('corsage','haut','col-croise')],.092,.128,X.paille,.027,zc+.055)
    O+=guetres_s(A,X,.395,X.lin_g,X.cordb,.115)+[bande(A,'semelle',(0,0,.012),(0,0,1),.034,X.paille,.022,lambda C,D:C[:,2]<.10,epais=.0,forme=sol_)]+[bande(A,'bride',(0,y_,z),n,.016,X.chanvre,.010,lambda C,D:C[:,2]<.20,groupes=('body',),epais=.008) for y_,z,n in((-.085,.050,(0,.80,.60)),(-.035,.078,(0,.35,.94)),(.035,.090,(0,-.35,.94)))]
    O+=visage(A,X)+cheveux_s(A,X,True)+chapeau_s(A,X,.250,.150,.030,paille=True,bombe=.030,lien=X.cuirn); A['O']=O; return A
