# harnais.py : tout ce que porte la monture. Tapis et caparaçon taillés sur le corps même du cheval, selle, sangles, brides, étriers, plaques.
from tenues2 import *; from tenues import _joint; import cheval as CH, cheval_corps as CC
ETRIER=np.array([.372,-.30,.835])      # la semelle de l'étrier gauche, cheval au repos
SIEGE=np.array([0,-.150,1.590])        # le creux de la selle
def drap_(nom,c,plis=.35,ech=4.5,semis=None,pas=.150,reserve=((.47,1.33,.200),(-.60,1.32,.145))):
    """un drap épais, tendu sur le corps du cheval : peu de plis, une trame, l'usure du soleil sur le dessus"""
    m,t,p=nt(nom); q=lambda f:tuple(min(1,x*f) for x in c); n=bruitr(t,ech,2.5,(1,1,.55)); k=ramp(t,n,[(.30,q(.70)),(.52,c),(.74,q(1.25))]); k=mixc(t,plage(t,bruitr(t,13,4,rug=.7),.60,.78,0,.16),k,q(.62)); k=dessus(t,k,tuple(min(1,x*1.22+.008) for x in c),.25); 
    if semis:   # un semis de losanges d'or, brodé en quinconce sur les flancs
        z_=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,repos_(t),z_.inputs[0]); a,b=mth(t,'MULTIPLY',z_.outputs[1],1/pas),mth(t,'MULTIPLY',z_.outputs[2],1/pas); f=lambda x:mth(t,'ABSOLUTE',mth(t,'SUBTRACT',mth(t,'FRACT',x),.5)); u,v=f(mth(t,'ADD',a,mth(t,'MULTIPLY',b,.62))),f(mth(t,'SUBTRACT',mth(t,'MULTIPLY',b,.62),a)); flanc=mth(t,'MULTIPLY',plage(t,mth(t,'ABSOLUTE',z_.outputs[0]),.050,.085,0,1),mth(t,'MAXIMUM',mth(t,'LESS_THAN',z_.outputs[1],-.52),mth(t,'LESS_THAN',z_.outputs[2],1.455))); d=mth(t,'MAXIMUM',u,v); r2=lambda c:mth(t,'ADD',mth(t,'POWER',mth(t,'SUBTRACT',z_.outputs[1],c[0]),2.),mth(t,'POWER',mth(t,'SUBTRACT',z_.outputs[2],c[1]),2.)); libre=mth(t,'MULTIPLY',*(mth(t,'GREATER_THAN',r2(c),c[2]**2) for c in reserve)); o=mth(t,'MULTIPLY',mth(t,'MULTIPLY',mth(t,'LESS_THAN',d,.125),libre),flanc); k=mixc(t,o,k,semis); L(t,mth(t,'MULTIPLY',o,.55),p.inputs['Metallic'])
    k=creuse(t,k,.24,.62,q(.26)); L(t,creuse(t,k,.05,.8,q(.10)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.80; p.inputs['Specular IOR Level'].default_value=.22; p.inputs['Sheen Weight'].default_value=.12; relief(t,p,(n,plis,.045),(trame_(t,.006),.30,.0016)); return m
def matieres_monture(X):
    if not hasattr(X,'bronze'): matieres_deux(X)
    X.galon=etoffe('galon',(.66,.40,.085),.7,.55,ombre=(.42,.36,.30),ech=16); p=X.galon.node_tree.nodes['Principled BSDF']; p.inputs['Metallic'].default_value=.35; X.housse=drap_('housse',BLEU); X.blason=drap_('blason',BLEU,.55,6.,(.80,.50,.13)); X.laine=etoffe('laine',(.74,.70,.61),1.1,ombre=(.50,.50,.54),ech=12); X.selle=cuir_('selle',(.120,.046,.016),.40,.45); X.bride=cuir_('bride',(.085,.036,.016),.42,.35); X.feutre=etoffe('feutre',(.30,.045,.030),.8,ombre=(.35,.32,.34)); return X
class Coupe:
    """le profil du dos à chaque longueur s : de l'échine vers le flanc, puis à la verticale (une étoffe pend, elle ne rentre pas sous le ventre)"""
    def __init__(k,H): k.bv=H['bv']; k.c={}
    def ligne(k,s):
        s=round(float(s),3)
        if s not in k.c:
            top=k.bv.ray_cast(V((0,-s,2.4)),V((0,0,-1)))[0].z; L_=[(0,top)]
            for z in np.linspace(top-.004,.60,90): h=k.bv.ray_cast(V((.8,-s,z)),V((-1,0,0)),.8) if z>.98 else (None,); L_.append((max(L_[-1][0]*(1. if h[0] is None else .999),h[0].x if h[0] else 0),z))
            q=np.array(L_); k.c[s]=(q,np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))])
        return k.c[s]
    def point(k,s,l,d=0.):
        """l : le long de l'étoffe depuis l'échine (négatif : à droite) ; d : épaisseur"""
        q,a=k.ligne(s); g=1 if l>=0 else -1; l=abs(l); x,z=np.interp(l,a,q[:,0]),np.interp(l,a,q[:,1]); e=.012; t=np.array([np.interp(l+e,a,q[:,0])-np.interp(max(0,l-e),a,q[:,0]),np.interp(l+e,a,q[:,1])-np.interp(max(0,l-e),a,q[:,1])]); t/=np.linalg.norm(t); return np.array([g*(x-t[1]*d),-s,z+t[0]*d])
def voisins(H,k=6):
    from scipy.spatial import cKDTree
    if 'arbre' not in H: H['arbre']=cKDTree(H['P'])
    def f(p): d,i=H['arbre'].query(p,k); w=1/(d+.004)**2; w/=w.sum(); W=(H['W'][i]*w[:,None]).sum(0); return {H['N'][j]:float(W[j]) for j in np.nonzero(W>.01)[0]}
    return f
def coud(H,o,poids=None):
    """coud un objet au cheval : chaque point suit la peau la plus proche"""
    o=maille(o) if o.type=='CURVE' else o; f=poids or voisins(H); G_={}
    for i,v in enumerate(o.data.vertices):
        for b,w in f(np.array(v.co)).items(): G_.setdefault(b,[]).append((i,w))
    for b,l in G_.items():
        g=o.vertex_groups.new(name=b); [g.add([i],w,'REPLACE') for i,w in l]
    if 'repos' not in o.data.attributes: o.data.attributes.new('repos','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array([v.co for v in o.data.vertices],dtype='f4').ravel())
    m=o.modifiers.new('os','ARMATURE'); m.object=H['arm']; return o
def borde(o,n,m,mats,ou):
    """les bords d'une grille prennent une autre matière : ou(i,j) -> numéro"""
    [o.data.materials.append(x) for x in mats]; [setattr(f,'material_index',ou(k//(m-1),k%(m-1))) for k,f in enumerate(o.data.polygons)]
def tapis(H,X,s0,s1,long_,mat,bord,d=.014,ondes=.008,n=26,m=41,larg=2,pointe=0.,nom='tapis'):
    """le tapis de selle : une étoffe posée sur le dos, bordée, qui ondule un peu en bas"""
    k=H.setdefault('coupe',Coupe(H)); g=[]
    for i in range(n):
        u=i/(n-1); s=s0+(s1-s0)*u; L_=long_(u) if callable(long_) else long_; l=[]
        for j in range(m): v=2*j/(m-1)-1; b=abs(v)**1.0; l.append(k.point(s,v*L_,d+ondes*b**3*(1+math.sin(u*17+3*np.sign(v)))*(.25+1.5*abs(u-.62))+.008*b**4))
        g.append(l)
    f=voisins(H); o=drape(H,nom,g,mat,f,.010); borde(o,n,m,[bord],lambda i,j:int(i<larg or i>=n-1-larg or j<larg or j>=m-1-larg)); return o
def tete_uw(H):
    a,b=np.array(CC.OS['nuque']),np.array(CC.OS['nez']); l=np.linalg.norm(b-a); d=(b-a)/l; n=np.array([-d[1],d[0]]); return (lambda C:((-C[:,1]-a[0])*d[0]+(C[:,2]-a[1])*d[1])/l),(lambda C:(-C[:,1]-a[0])*n[0]+(C[:,2]-a[1])*n[1]),H['tete'],d,n
def bridon(H,X,cuir=None,metal=None,larg=.022,pompon=None):
    """muserolle, frontal, têtière, montants, sous-gorge, mors et ses anneaux"""
    cuir=cuir or X.bride; metal=metal or X.or_; u,w,hh,d,n=tete_uw(H); t=lambda C:(C[:,1]<-1.0)&(C[:,2]>1.40); O=[]; b=lambda nom,p,nn,l,q,mt=cuir,dec=.007:O.append(bande(H,nom,(0,-p[0],p[1]),(0,-nn[0],nn[1]),l,mt,dec,q,groupes=('body',),epais=.006))
    b('muserolle',hh(.64,0),d,larg*1.25,lambda C,D:t(C)&(u(C)>.5)&(u(C)<.8)&(D['tete']>.5)); inc=np.array(hh(.86,-.03))-np.array(hh(.10,-.012)); inc/=np.linalg.norm(inc); pn=np.array([-inc[1],inc[0]]); b('montant',hh(.10,-.012),pn,larg,lambda C,D:t(C)&(u(C)>.02)&(u(C)<.85)&(np.abs(C[:,0])>.025)&(D['tete']>.4)); b('frontal',hh(.105,.05),d,larg*1.1,lambda C,D:t(C)&(u(C)<.25)&(w(C)>.0),metal if pompon else cuir,.009)
    q=np.array(hh(.075,-.02)); g=np.array(hh(.34,-.150))-q; g/=np.linalg.norm(g); b('sous-gorge',q,np.array([-g[1],g[0]]),larg*.8,lambda C,D:t(C)&(u(C)>-.06)&(u(C)<.42)&(w(C)<-.01)&(D['tete']>.4))
    for k in(1,-1):
        s,z=hh(.865,-.030); h=H['bv'].ray_cast(V((.4*k,-s,z)),V((-k,0,0)))[0]; x=h.x+k*.008; O.append(lie(maille(tube('anneau',[(x,-s+.024*cos(a),z-.012+.024*math.sin(a)) for a in np.linspace(0,2*pi,15)[:-1]],.0052,metal,ferme=True,res=2)),H['arm'],'tete')); H.setdefault('mors',{})[k]=np.array([x,-s,z-.030])
        for tt,ee in((.105,.030),(.64,-.012)): s,z=hh(tt,ee); h=H['bv'].ray_cast(V((.4*k,-s,z)),V((-k,0,0)))[0]; O.append(lie(boule_('rosette',(h.x+k*.008,-s,z),.015,metal,(.45,1,1),1),H['arm'],'tete'))
    s,z=hh(.93,-.030); O.append(lie(maille(tube('mors',[H['mors'][-1]*P3(1,1,1)+P3(0,0,.03),(0,-s+.02,z-.006),H['mors'][1]+P3(0,0,.03)],.006,X.fer,res=2)),H['arm'],'tete')); return O
def sangles(H,X,cuir=None,metal=None,poitrail=True,avaloire=False,pampilles=0,dec=.026):
    """la sangle sous le ventre, la bricole au poitrail, l'avaloire derrière la croupe, leurs médaillons"""
    cuir=cuir or X.bride; metal=metal or X.or_; O=[bande(H,'sangle',(0,-.17,1.),(0,1,.05),.070,cuir,dec,lambda C,D:(np.abs(-C[:,1]-.17)<.12)&(C[:,2]<1.30),groupes=('body',),epais=.008)]
    def biais(a,b,q,l,nom):
        a,b=np.array(a),np.array(b); g=(b-a)/np.linalg.norm(b-a); n=np.array([-g[1],g[0]]); O.append(bande(H,nom,(0,-a[0],a[1]),(0,-n[0],n[1]),l,cuir,dec if nom=='bricole' else .012,q,groupes=('body',),epais=.008)); c=a+(b-a)*.96; m=[a+(b-a)*t for t in np.linspace(.18,1.02,max(pampilles,2))]
        for i,p in enumerate(m):
            for k in(1,-1):
                h=H['bv'].ray_cast(V((.7*k,-p[0],p[1])),V((-k,0,0)))
                if h[0] is None: continue
                e=h[0]+h[1]*((dec if nom=='bricole' else .012)+.010); O.append(coud(H,boule_('medaillon',tuple(e),.021,metal,(.6,1,1),1)))
                if pampilles: O.append(coud(H,boule_('pampille',tuple(e+V((k*.006,0,-.045))),.013,metal,(.8,.8,1.9),1)))
    if poitrail: biais((.30,1.36),(.80,1.15),lambda C,D:(-C[:,1]>.30)&(C[:,2]<1.42)&(C[:,2]>1.02),.046,'bricole')
    if avaloire: biais((-.12,1.40),(-.80,1.20),lambda C,D:(-C[:,1]<-.12)&(C[:,2]>1.02),.036,'avaloire')
    return O
def selle(H,X,cuir=None,metal=None,haut=1.,siege=None,dec=.022,etriers=True,quartier=.36):
    """la selle : arçon, pommeau et troussequin relevés, quartiers, étrivières et étriers"""
    cuir=cuir or X.selle; metal=metal or X.or_; k=H.setdefault('coupe',Coupe(H)); O=[]; n,m=17,21; g=[]
    for i in range(n):
        u=i/(n-1); s=-.115+.52*u; L_=.36-.10*(2*u-1)**2; av,ar=float(st(u,.74,1.)),float(st(1-u,.76,1.)); l=[]
        for j in range(m): v=2*j/(m-1)-1; c=(1-min(1,abs(v)*1.9)**2); c=max(c,0); p=k.point(s,v*L_,dec+.012+.020*c); p[2]+=c*(.020+.120*haut*av**1.4+.115*haut*ar**1.4)-(1-c)*.0; p[1]+=-.030*av*c+.045*ar*c; l.append(p)
        g.append(l)
    tr=lambda p:{'pelvis':1.}; o=drape(H,'selle',g,cuir,tr,.020); O.append(o)
    for i in(0,n-1): O.append(coud(H,tube('jonc',[tuple(g[i][j]+P3(0,(.004 if i==0 else -.004),.004)) for j in range(4,m-4)],.0105,metal,res=2),tr))
    if siege: O.append(drape(H,'siege',[[g[i][j]+P3(0,0,.012) for j in range(5,m-5)] for i in range(2,n-2)],siege,tr,.018))
    for q in(1,-1):   # quartier : une pièce de cuir sous la jambe
        qg=[[k.point(.02+.33*b+.05*a,q*(.28+quartier*a),dec+(.046 if quartier>.3 else .020)-.004*a) for b in np.linspace(0,1,8)] for a in np.linspace(0,1,8)]; O.append(drape(H,'quartier',qg,cuir,tr,.010)); O.append(coud(H,tube('passepoil',[tuple(p) for p in [l[0] for l in qg]+qg[-1][1:]+[l[-1] for l in qg[::-1]][1:]],.0050,metal,res=2),tr))
        if etriers:
            E=ETRIER*P3(q,1,1); h=k.point(.20,q*.30,dec+.060); y=E+P3(0,0,.155); O.append(coud(H,tube('etriviere',[tuple(h),tuple(k.point(.215,q*.46,dec+.066)),tuple(y*.35+k.point(.23,q*.62,dec+.062)*.65),tuple(y)],.0095,X.bride,res=2),tr))
            O.append(coud(H,_joint('etrier',[tube('arc',[tuple(E+P3(.062*cos(a),0,.008+.135*max(0,math.sin(a))**.8)) for a in np.linspace(0,pi,13)],.0085,metal,res=3),boite('semelle',E[0]-.066,E[0]+.066,E[1]-.028,E[1]+.028,E[2]-.012,E[2]+.004,metal,.006)]),tr))
    return O
def caparacon(H,X,mat,bord,bas=.60,haut_cou=.98,ampl=.024):
    """la housse d'un destrier : elle moule l'encolure, le poitrail et la croupe, puis tombe en plis jusqu'aux genoux"""
    zc=1.06; r=lambda Q:.024+plis(Q,9,.014,(.6,1,.35),3.)*(1-st(Q[:,2],1.45,1.6)); qu=np.array([0,-CC.OS['queue1'][0]+.045,CC.OS['queue1'][1]-.03]); a,b=np.array([.56,1.36]),np.array([1.06,1.93]); g=(b-a)/np.linalg.norm(b-a); long_=np.linalg.norm(b-a)*haut_cou; O=[]
    from scipy.spatial import ConvexHull; Q=H['P'][np.abs(H['P'][:,2]-zc)<.05][:,:2]; hu=Q[ConvexHull(Q).vertices]; c=hu.mean(0); m=132; an=np.linspace(0,2*pi,m,endpoint=False); R_=[]
    for t in an:   # le tour du corps à cette hauteur
        d=np.array([cos(t),math.sin(t)]); rr=1e9
        for i in range(len(hu)):
            p,q=hu[i],hu[(i+1)%len(hu)]; e=q-p; de=d[0]*(-e[1])+d[1]*e[0]
            if abs(de)<1e-9: continue
            w=p-c; x=(w[0]*(-e[1])+w[1]*e[0])/de; y=(d[0]*w[1]-d[1]*w[0])/de
            if x>0 and -1e-6<=y<=1+1e-6: rr=min(rr,x)
        R_.append(rr)
    R_=np.array(R_); R_=np.convolve(np.r_[R_[-3:],R_,R_[:3]],np.ones(7)/7,'valid'); s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.stack([R_*np.cos(an),R_*np.sin(an)],1),axis=0),axis=1))]
    def rayon(x,y): return float(np.interp(np.arctan2(y-c[1],x-c[0])%(2*pi),np.r_[an,2*pi],np.r_[R_,R_[0]]))
    def tombe(q):   # en approchant de la jupe, l'étoffe quitte le corps et rejoint son tour
        k=1-float(st(q[2],zc,zc+.22)); d=q[:2]-c; l=np.linalg.norm(d); f=max(l,l*(1-k)+(rayon(q[0],q[1])+.027)*k); return P3(*(c+d/l*f),q[2])
    co_=np.array([0,-(a[0]+g[0]*long_),a[1]+g[1]*long_]); gorge=lambda q:-q.y>.80 and q.z>1.25
    O.append(peau(H,'caparacon',lambda C,D:(C[:,2]>zc-.05)&(np.linalg.norm(C-qu,axis=1)>.085)&(D['tete']<.80)&~((C[:,1]<-1.16)),mat,r,0,.009,[((0,0,zc),(0,0,1)),(tuple(co_),(0,g[0],-g[1]),gorge)],lisse=6,forme=tombe))
    n=13; G_=[]
    for i in range(n+1):
        v=i/n; l=[]
        for t,rr,ss in zip(an,R_,s_): f=math.sin(ss*2*pi/.185+.7*math.sin(ss*5)); ar=float(st(c[1]+rr*math.sin(t),.52,.80)); e=rr+.0265+(.030+.075*ar)*v+ampl*v**.8*f*1.35; l.append((c[0]+e*cos(t),c[1]+e*math.sin(t),zc+.010-(zc+.010-bas-.24*ar)*v-.010*v*f))
        G_.append(l)
    f=voisins(H)
    def po(p):
        w=dict(f(P3(p[0],p[1],max(p[2],zc)))); h=float(st(zc-p[2],.02,.42))*.80; s=-p[1]; c_='l' if p[0]>0 else 'r'; la=float(st(abs(p[0]),.0,.10)); q={}; av,ar=float(st(s,.22,.40)),float(st(-s,.30,.50))
        for k,x in(('avbras_',av),('cuisse_',ar*.45),('jambe_',ar*.55)): q[k+c_]=q.get(k+c_,0)+x*(.5+.5*la); q[k+('r' if c_=='l' else 'l')]=q.get(k+('r' if c_=='l' else 'l'),0)+x*(.5-.5*la)
        q['pelvis' if s>-.1 else 'bassin']=q.get('pelvis' if s>-.1 else 'bassin',0)+1-av-ar; r={k:v*(1-h) for k,v in w.items()}
        for k,v in q.items(): r[k]=r.get(k,0)+v*h
        return r
    o=grille('jupon',G_,mat); G2={}
    for i,v in enumerate(o.data.vertices):
        for b_,w in po(np.array(v.co)).items():
            if w>.01: G2.setdefault(b_,[]).append((i,w))
    for b_,l in G2.items(): gg=o.vertex_groups.new(name=b_); [gg.add([i],float(w),'REPLACE') for i,w in l]
    habille(o,H['arm'],mat,1,.008); o.data.materials.append(bord); [setattr(p,'material_index',int(k//m>=n-1)) for k,p in enumerate(o.data.polygons)]; o.modifiers['os'].use_deform_preserve_volume=False; O.append(o); H['jupon']=o; O[0].modifiers['os'].use_deform_preserve_volume=False
    k_=coud(H,tube('galon-tour',[(c[0]+(rr+.030)*cos(t),c[1]+(rr+.030)*math.sin(t),zc) for t,rr in zip(an[::2],R_[::2])],.0085,X.or_,ferme=True,res=2),po); O.append(k_)
    # le galon de l'encolure
    e=a+g*np.linalg.norm(b-a)*haut_cou; O.append(bande(H,'galon-cou',(0,-e[0]+g[0]*.012,e[1]-g[1]*.012),(0,-g[0],g[1]),.034,bord,.034,lambda C,D:(-C[:,1]>.8)&(-C[:,1]<1.17)&(np.abs((-C[:,1]-e[0])*g[0]+(C[:,2]-e[1])*g[1])<.10)&(D['tete']<.80),groupes=('body',),epais=.008)); return O
def brode(H,X,objets,pts,r,mat,k,d=.034):
    """un trait brodé sur la housse, de profil (s, z), du côté k"""
    L_=[]
    for s,z in pts: h=H['bv'].ray_cast(V((.8*k,-s,z)),V((-k,0,0))); L_.append(tuple(h[0]+h[1]*d+V((k*.004,0,0))))
    return coud(H,tube('broderie',L_,r,mat,res=2))
def trident(H,X,s,z,e,mat,d=.036):
    O=[]
    for k in(1,-1):
        F=lambda P,r:O.append(brode(H,X,O,[(s+x*e,z+y*e) for x,y in P],r,mat,k,d)); F([(0,-.13),(0,-.05),(0,.04),(0,.115)],.0085); F([(-.070,.105),(-.066,.045),(-.034,.008),(0,0),(.034,.008),(.066,.045),(.070,.105)],.0080); [F([(x,.09),(x,.118)],.0125) for x in(-.070,.070)]; F([(0,.105),(0,.135)],.013)
    return O
def barde(H,X,acier=None,bord=None,plumet=None,oeil=(.195,.040),trou=.040,bas=-.022):
    """chanfrein et lames d'encolure du destrier"""
    acier=acier or X.acier; bord=bord or X.or_; u,w,hh,d,n=tete_uw(H); O=[]; oe=np.array(hh(*oeil)); t=lambda C:(C[:,1]<-1.0)&(C[:,2]>1.40); loin=lambda C,r:np.hypot(-C[:,1]-oe[0],C[:,2]-oe[1])>r
    O.append(peau(H,'chanfrein',lambda C,D:t(C)&(w(C)>-.05)&(u(C)>-.02)&(u(C)<.90)&(loin(C,trou)|(np.abs(C[:,0])<.05)),acier,.011,1,.008,[((0,-hh(.045,0)[0],hh(.045,0)[1]),(0,-d[0],d[1])),((0,-hh(.815,0)[0],hh(.815,0)[1]),(0,d[0],-d[1])),((0,-hh(.4,bas)[0],hh(.4,bas)[1]),(0,-n[0],n[1]))],lisse=1)); O.append(coud(H,tube('arete',[tuple(H['bv'].ray_cast(V((0,-hh(x,.4)[0],hh(x,.4)[1])),V((0,n[0],-n[1])))[0]+V((0,-n[0]*.022,n[1]*.022))) for x in np.linspace(.07,.82,9)],.0095,bord,res=2),lambda p:{'tete':1.}))
    for x in(.05,.82): O.append(bande(H,'filet-chanfrein',(0,-hh(x,0)[0],hh(x,0)[1]),(0,-d[0],d[1]),.018,bord,.021,lambda C,D:t(C)&(w(C)>-.035)&(np.abs(u(C)-x)<.06),groupes=('body',),epais=.005))
    for k in(1,-1) if trou<=.04 else():
        ce=H['bv'].ray_cast(V((.4*k,-oe[0],oe[1])),V((-k,0,0)))[0]; O.append(coud(H,tube('oeillere',[tuple(ce+V((k*(.012+.012*abs(cos(a))),-(d[0]*cos(a)*.046*trou/.040+n[0]*math.sin(a)*.036*trou/.040),d[1]*cos(a)*.046*trou/.040+n[1]*math.sin(a)*.036*trou/.040))) for a in np.linspace(0,2*pi,17)[:-1]],.0075,bord,ferme=True,res=2),lambda p:{'tete':1.}))
    p=np.array(hh(.17,.0)); q=H['bv'].ray_cast(V((0,-hh(.17,.4)[0],hh(.17,.4)[1])),V((0,n[0],-n[1])))[0]; c=q+V((0,-n[0]*.024,n[1]*.024)); O.append(coud(H,boule_('ecusson',tuple(c),.030,bord,(1,.6,1)),lambda p:{'tete':1.}))
    if plumet:
        R=random.Random(8); o=c+V((0,.045,.060)); O.append(coud(H,revolution('douille',[(.016,0),(.018,.02),(.013,.05)],bord,12),lambda p:{'tete':1.})); O[-1].data.transform(M.Translation(tuple(o-V((0,0,.02))))); ra=[tuple(o+V((R.gauss(0,.006),R.gauss(0,.006),.03))) for _ in range(150)]; di=[(R.gauss(0,.17),.40+R.gauss(0,.18),1.) for _ in range(170)]; O.append(meches(H,'plumet',ra,di,plumet,.25,.0100,os_='tete',gravite=.85))
    return O
class Renes:
    """les rênes, retendues à chaque image des anneaux du mors jusqu'à la main"""
    N=13; K=5
    def __init__(r,H,mat,ray=.0062):
        r.H=H; r.ray=ray; vs=[(0,0,i*.05) for q in(0,1) for i in range(r.N) for _ in range(r.K)]; fs=[(q*r.N*r.K+i*r.K+j,q*r.N*r.K+i*r.K+(j+1)%r.K,q*r.N*r.K+(i+1)*r.K+(j+1)%r.K,q*r.N*r.K+(i+1)*r.K+j) for q in(0,1) for i in range(r.N-1) for j in range(r.K)]; r.o=objet('renes',vs,fs,mat); r.o.data.attributes.new('repos','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array(vs,dtype='f4').ravel())
    def tend(r,D,P,main):
        """main : le point (du monde) où les deux rênes se rejoignent"""
        B=r.H['B']; W=[]
        for k in(1,-1):
            a=P['tete']+D['tete']@(r.H['mors'][k]-np.array(B['tete'][0])); c=P['cou1']+D['cou1']@(np.array([k,1,1])*r.H.get('guide',(.40,-.72,1.56))-np.array(B['cou1'][0])); b=np.array(main,float); t=np.linspace(0,1,r.N)[:,None]; fl=np.array([0,0,-.06]); m=c+fl*0; q=(1-t)**2*a+2*t*(1-t)*(m*1.0)+t*t*b; q[:,2]-=.075*np.sin(np.pi*t[:,0]); tg=np.gradient(q,axis=0); tg/=np.linalg.norm(tg,axis=1,keepdims=True); u=np.cross(tg,[0,0,1.]); u/=np.maximum(np.linalg.norm(u,axis=1,keepdims=True),1e-6); w=np.cross(tg,u)
            W.append(np.stack([q+(u*cos(2*pi*j/r.K)*.55+w*math.sin(2*pi*j/r.K)*1.7)*r.ray for j in range(r.K)],1).reshape(-1,3))
        r.o.data.vertices.foreach_set('co',np.concatenate(W).astype('f4').ravel()); r.o.data.update()
