# engins_morts.py : les engins des Morts-vivants, d'après les images de référence. Le bélier : un crâne de géant cerclé de fer au bout d'un tronc, gueule ouverte sur un feu vert,
# sous une charpente noire couverte de toile en loques, hérissée de cornes. La catapulte : une charpente de bois mort et de grands os liés de cordes, une cage de côtes où brûle le feu vert.
# Les gestes et l'essentiel des charpentes sont ceux d'engins.py.
import os,sys,numpy as np
import engins as E
from engins import *
from engins_gestes import GESTES
from engins_soleil import remplace
import tenues as TN, morts_matieres as MM, morts2 as M2, morts3 as M3, ossements as OS_, cheval_os as CO, morts as MO
from mathutils.bvhtree import BVHTree
FIN=os.environ.get('PORTRAIT')=='1'
R=np.random.default_rng
def nz(v): v=np.array(v,float); return v/max(np.linalg.norm(v),1e-9)
def mat_mort():
    matieres_engins(); av=TN.repos_; TN.DROIT=True
    def objet_coord(t): c=t.nodes.new('ShaderNodeTexCoord'); return c.outputs['Object']      # une pièce d'engin n'a pas de peau : son grain suit l'objet
    TN.repos_=objet_coord
    try:
        X.rouille=MM.rouille_('rouille_e',(.080,.072,.068),.62,martele=.4); X.rouille2=MM.rouille_('rouille2_e',(.070,.064,.061),1.05); X.fil_m=MM.rouille_('fil_m',(.20,.185,.17),.45,use=.3)
    finally: TN.repos_=av
    X.ferb=X.rouille; X.bronze=X.rouille2; X.dore=X.rouille2; X.fer=X.rouille
    b=lambda n,c,k=.34:varie(m_bois(n,c),k,.02,.10); X.chene_=b('chene-m',(.062,.043,.031)); X.sombre=b('sombre-m',(.036,.026,.021)); X.clair_=b('clair-m',(.098,.068,.047)); X.tronc=b('tronc-m',(.075,.048,.032)); X.aubier=b('aubier-m',(.17,.115,.070)); [coulures(m,.35,(.020,.016,.013)) for m in(X.chene_,X.sombre,X.clair_)]
    X.cordage=m_uni('cordage-m',(.150,.100,.055),.92,0,.45,30); X.cuir_e=varie(m_uni('cuir-m',(.050,.028,.018),.70,0,.4,9),.2); X.nuit=m_uni('nuit-m',(.008,.008,.009),.6,0,.1)
    X.os=MM.os_('os_e'); X.braise=MM.lueur_('braise_e',(.45,1.,.50),5. if FIN else 9.); X.braise_v=MM.lueur_('braise_ve',(.10,1.,.26),2.4 if FIN else 3.4); X.halo=MM.halo_('halo_e',f=.16 if FIN else .20,dur=3.2); X.feu_v=MM.feu_('feu_e',(.05,.85,.20),(.55,1.,.60),1.7,1.2,.85); X.gorge=MM.lueur_('gorge',(.030,.42,.095),1.0)
    B=tuple(x*(1. if FIN else .48) for x in M2.BLEU_M); g=lambda n,**k:MM.dechire_(MM.sale_(TN.etoffe(n,B,1.25,ombre=(.26,.28,.40),ech=3.,rug=.96),.66,(.034,.026,.024)),**k)
    X.toile=g('toile_e',prof=.24,bande_=.13,trous=.62,graine=61.,effile=1.6,cote=.13,large=.24); X.fanion=M2.borde_uv(MM.sale_(TN.etoffe('fanion',B,1.25,ombre=(.26,.28,.40),ech=5.,rug=.96),.6,(.034,.026,.024)),'mor-pan'); X.fanion=MM.dechire_(X.fanion,prof=.15,bande_=.075,trous=.45,graine=63.,effile=1.2,cote=.018)
    X.loque=MM.dechire_(MM.sale_(TN.etoffe('loque',(.085,.064,.048),1.2,ombre=(.34,.32,.32),ech=4,rug=.97),.6),prof=.20,bande_=.09,trous=.9,graine=65.,effile=1.4,cote=.03,large=.08); X.drap=X.toile; X.coussin=X.cuir_e; X.equipe=[X.toile,X.fanion]
# ---- les os
_C={}
ATTRS=MO.ATTRS
def _maillage(cle,fait):
    """un maillage d'os gardé d'une image à l'autre"""
    if cle not in _C:
        P,F,A=fait(); me=bpy.data.meshes.new(cle); P=np.asarray(P,'f4'); me.from_pydata(P.tolist(),[],np.asarray(F).tolist()); [me.attributes.new(k,'FLOAT','POINT').data.foreach_set('value',np.asarray(A.get(k,np.zeros(len(P))),'f4')) for k in ATTRS]; me.attributes.new('repos','FLOAT_VECTOR','POINT').data.foreach_set('vector',P.ravel()); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); me.materials.append(X.os); me.use_fake_user=True; me.update(); _C[cle]=me
    return _C[cle]
def _pose(me,T,nom='os'): o=bpy.data.objects.new(nom,me); bpy.context.collection.objects.link(o); o.matrix_basis=T; return o
def _axes(x,y,z,p,s=(1,1,1)): return M(((x[0]*s[0],y[0]*s[1],z[0]*s[2],p[0]),(x[1]*s[0],y[1]*s[1],z[1]*s[2],p[1]),(x[2]*s[0],y[2]*s[1],z[2]*s[2],p[2]),(0,0,0,1)))
def reduit(P,F,A,n):
    """allège un os pour les petites pièces"""
    if len(F)<=n: return P,F,A
    me=bpy.data.meshes.new('r'); me.from_pydata(np.asarray(P).tolist(),[],np.asarray(F).tolist()); o=bpy.data.objects.new('r',me); bpy.context.collection.objects.link(o); d=o.modifiers.new('d','DECIMATE'); d.ratio=n/len(F); dg=bpy.context.evaluated_depsgraph_get(); q=o.evaluated_get(dg).to_mesh(); q.calc_loop_triangles(); p=np.array([v.co for v in q.vertices]); f=np.array([t.vertices for t in q.loop_triangles]); bpy.data.objects.remove(o)
    from scipy.spatial import cKDTree; i=cKDTree(P).query(p)[1]; return p,f,{k:np.asarray(v)[i] for k,v in A.items()}
def os_long(a,b,nom='femur',ep=1.,tour=0.,n=5200):
    """un grand os de a vers b : fémur, humérus… ; ep : sa grosseur (1 = sa vraie proportion)"""
    def fait():
        D=MO.lit_os(); P=D[nom+'|P'].astype(float); F=D[nom+'|F']; A={k:D[f'{nom}|{k}'] for k in ATTRS if f'{nom}|{k}' in D}; c=P.mean(0); U=np.linalg.svd(P-c,full_matrices=False)[2]; z=U[0]*(1 if U[0][2]>0 else -1); x=U[1]; y=np.cross(z,x); Q=(P-c)@np.stack([x,y,z],1); lo,hi=Q[:,2].min(),Q[:,2].max(); Q[:,2]-=(lo+hi)/2; Q[:,:2]-=(Q[:,:2].min(0)+Q[:,:2].max(0))/2; return reduit(Q/(hi-lo),F,A,20000 if FIN else n)
    me=_maillage('os-'+nom,fait); a,b=np.array(a,float),np.array(b,float); l=np.linalg.norm(b-a); z=nz(b-a); x=nz(np.cross((0,0,1.) if abs(z[2])<.9 else (0,1.,0),z)); y=np.cross(z,x); x,y=x*cos(tour)+y*sin(tour),y*cos(tour)-x*sin(tour); return _pose(me,_axes(x,y,z,(a+b)/2,(l*ep,l*ep,l)),'grandos')
def crane_p(p,h=.16,n=(0,-1,0),haut=(0,0,1),yeux=1.,nu=True):
    """un crâne d'homme, h sa hauteur ; ses braises au fond des yeux"""
    k='crane_nu' if nu else 'crane'
    def fait(): D=MO.lit_os(); P=D[k+'|P'].astype(float); return reduit(P-(P.min(0)+P.max(0))/2,D[k+'|F'],{q:D[f'{k}|{q}'] for q in ATTRS if f'{k}|{q}' in D},16000 if FIN else 4200)
    me=_maillage(k,fait); e=h/me['h'] if 'h' in me else None
    if e is None: P=np.array([v.co for v in me.vertices]); me['h']=float(np.ptp(P[:,2])); e=h/me['h']
    y=-nz(n); z=np.array(haut,float); z=nz(z-y*(z@y)); x=np.cross(y,z); O=[_pose(me,_axes(x,y,z,p,(e,)*3),'crane')]
    if yeux: c=np.array(p,float); O+=spheres([tuple(c+(x*s*.0348-y*.075+z*.004)*e) for s in(-1,1)],h*.045*yeux,X.braise_v,2)
    return lot(O)
def corne(p,d,l,r,c=(0,0,.4),mat=None):
    """une corne ou un croc : part de p dans la direction d, se courbe vers c"""
    p,d,c=np.array(p,float),nz(d),np.array(c,float); return tube('corne',[tuple(p+d*l*t+c*l*t*t*.55) for t in np.linspace(0,1,12)],lambda u:r*(1-u)**.72+.0015,mat or X.os,res=4)
def os_attr(O):
    """les cornes sont des tubes : ils deviennent des maillages, avec les attributs de l'os"""
    for o in O:
        if o.type=='CURVE' and o.data.materials and o.data.materials[0] is X.os:
            dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); n=o.name; T=o.matrix_basis.copy(); l=o.get('lot'); q=bpy.data.objects.new(n,me); bpy.context.collection.objects.link(q); q.matrix_basis=T; bpy.data.objects.remove(o)
            if l: q['lot']=l
            [me.attributes.new(k,'FLOAT','POINT') for k in ATTRS if k not in me.attributes]; me.attributes.new('repos','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array([v.co for v in me.vertices],'f4').ravel()); o=q
        yield o
def maillons(P,l=.075,r=.011): return lot(M3.chaine(P,X.rouille,l,r))
def pendue(a,b,mou,l=.075,r=.011,n=16): a,b=np.array(a,float),np.array(b,float); return maillons([tuple(a+(b-a)*t-np.array((0,0,mou*4*t*(1-t)))) for t in np.linspace(0,1,n)],l,r)
def lanterne_e(p,h=.26): O=M3.lanterne(X,h); O=[o for o in O]; return lot(ici(O,tuple(p)))+halo((p[0],p[1],p[2]-h*.75),h*.55)
def halo(p,r): return [M2.boule_('halo',tuple(p),r,X.halo,(1,1,1),4)]
def feu(p,h,n=7,g=1,r0=.6):
    from morts4 import flamme_; return flamme_(X,p,h,n,g,X.feu_v,r0)
# ---- les étoffes : une grille, et la place de chaque point le long des bords (« dech »)
def voile(nom,f,nx,ny,mat,larg,haut,bro=None):
    """f(u,v) : le point ; u de gauche à droite, v de haut en bas ; larg, haut : la taille de l'étoffe en mètres"""
    P=[tuple(f(i/nx,j/ny)) for j in range(ny+1) for i in range(nx+1)]; o=objet(nom,P,[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)],mat); q=np.array([(i/nx*larg+(P[0][1]+P[0][0])*1.7+5,(1-j/ny)*haut,min(i,nx-i)/nx*larg) for j in range(ny+1) for i in range(nx+1)],'f4')
    o.data.attributes.new('dech','FLOAT_VECTOR','POINT').data.foreach_set('vector',q.ravel()); o.data.attributes.new('repos','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array(P,'f4').ravel())
    if bro: o.data.attributes.new('bro','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array([(*bro(i/nx,j/ny),0) for j in range(ny+1) for i in range(nx+1)],'f4').ravel())
    return o
def ban_m(p,l,h,a=0,vent=0.,phase=0.):
    """un fanion bleu brodé, déchiré en pointe, pendu à une barre de fer"""
    h=h*1.10; f=lambda u,v:((u-.5)*l*(1-.42*v**2.2),-.020-.034*sin(5.2*u+4*v+phase*tau+l*9)*v*(1+vent)-vent*.10*v*v,-v*h*(1-.18*abs(2*u-1)*v)); O=[voile('fanion',f,16,24,X.fanion,l,h,lambda u,v:(u,1-v))]
    O+=[tube('bnp',[(-l*.60,0,.012),(l*.60,0,.012)],.016,X.rouille,res=2)]; return lot(ici(O,p,a))
def ecu_m(p,r,a,pen=0):
    """à la place des boucliers : un crâne, ou deux os croisés"""
    return []
def toit_m(A,B,C,D,*_a,**_k):
    """des chevrons noirs, des lattes manquantes, et par-dessus la toile bleue en loques qui déborde de l'égout"""
    A,B,C,D=(np.array(q,float) for q in(A,B,C,D)); s=1 if A[0]>0 else -1; g=R(3+(s>0)); O=[]; L=np.linalg.norm(B-A); q=lambda u,v:A+(B-A)*u+(D-A)*v       # u le long du faîte, v de l'égout (0) au faîte (1)
    n=nz(np.cross(B-A,D-A)); n=n if n[2]>0 else -n; P=lambda u,v,d=0.:q(u,v)+n*d
    for i in range(9): u=(i+.5)/9; O.append(poutre(P(u,-.06,.02),P(u,1.0,.02),.030,.028,X.sombre,.006))
    for v,u0,u1 in((.10,0,1),(.34,0,.62),(.34,.70,1),(.58,0,1),(.80,0,.45),(.80,.55,1)): O.append(poutre(P(u0,v,.055),P(u1,v+g.uniform(-.02,.02),.055),.042,.014,X.clair_,.004))
    for k,(u0,u1,de,ph) in enumerate(((.015,.345,.20,0.),(.375,.640,.66,1.3),(.672,.985,.24,2.4))):
        l=(u1-u0)*L; H_=np.linalg.norm(D-A); de=de*(1.15 if s>0 else .9)
        def f(u,v,u0=u0,u1=u1,de=de,ph=ph,k=k):
            w=v*(H_+de); x=u0+(u1-u0)*(1-u if s>0 else u); b=.022*sin(x*L*7+ph)+.018*sin(w*6+ph*2+x*4); creux=-.045*abs(sin(x*9*pi))**1.5
            if w<H_*.985: return tuple(P(x,1-w/H_,.085+.020*(k==1)+b+creux*sin(pi*min(1,w/H_*1.1))))
            t=w-H_*.985; p=P(x,.015,.085+.020*(k==1)+b); return (p[0]+s*(.03*min(1,t*8)+.030*sin(x*L*8+ph)*min(1,t*4)),p[1]+.02*sin(t*9+ph)*t,p[2]-t)
        O.append(voile('toile',f,40,34,X.toile,l,H_+de))
    # une loque brune dessous, qui dépasse
    f=lambda u,v:tuple(P(.04+.92*u,.05-v*.02,.01)+np.array((s*(.02+.02*sin(u*40)),0,-v*.46))); O.append(voile('loque',f,60,10,X.loque,L*.92,.46))
    # les pointes : cornes et fers le long de l'égout et du faîte
    for i in range(7): u=(i+.35)/7; O.append(corne(P(u,.03,.06),n*.35+np.array((s*1.,g.uniform(-.3,.3),.05)),g.uniform(.20,.30),.036,(0,0,.45)))
    return list(os_attr(O))
def epi_m(p,h=.42): p=np.array(p,float); s=-1 if p[1]<0 else 1; return list(os_attr([corne(p-np.array((0,0,.06)),(0,s*.45,1.),.52,.070,(0,-s*.45,.25)),corne(p+np.array((.05,0,-.08)),(.8,s*.3,.7),.30,.042,(0,0,.5)),corne(p+np.array((-.05,0,-.08)),(-.8,s*.3,.7),.30,.042,(0,0,.5))]))
def amas_m(nom,boites,mat,b=.02):
    """les claies des flancs : il en manque, elles sont cassées de travers"""
    if nom=='cla': g=R(int(abs(boites[0][0][0])*100)+(boites[0][0][0]>0)); boites=[((x,y,z-.36+h*.98+.0),(a,b_,h),r) for (x,y,z),(a,b_,c),r in boites if g.uniform()>.45 for h in(g.uniform(.10,.24),)]
    return E_amas(nom,boites,mat,b)
E_amas=E.amas
# ---- le crâne du géant
def _geant():
    f=f'{OS_.SORTIE}/os-crane-geant{"" if FIN else "-jeu"}.npz'
    if not os.path.exists(f): P,F,A=OS_.crane(pas=.0015 if FIN else .0026,machoire=27.,sans=(('h',1,2),('b',-1,3)),peau=.35).maille(); np.savez_compressed(f+'.tmp.npz',P=P.astype('f4'),F=F.astype('i4'),**A); os.replace(f+'.tmp.npz',f)
    d=np.load(f); return d['P'].astype(float),d['F'],{k:d[k] for k in ATTRS if k in d}
def tete_crane(s=1.):
    """le crâne du géant, au bout du tronc (qui arrive de +Y) : cerclé de fer, la gueule ouverte sur le feu"""
    k=3.95*s/1.16; P,F,A=_geant() if 'geant-pf' not in _C else _C['geant-pf']; _C['geant-pf']=(P,F,A); c=np.array((0,.030,.128)); me=_maillage('geant',lambda:(P,F,A)); T=M.Translation((0,-.16,0))@M.Scale(k,4)@M.Rotation(.05,4,'X')@M.Translation(tuple(-c)); O=[_pose(me,T,'geant')]
    if 'geant-bv' not in _C: _C['geant-bv']=BVHTree.FromPolygons([V(p) for p in P],F.tolist())
    bv=_C['geant-bv']; W=lambda p:T@V(tuple(p))
    def pose(o,d,h=.0):      # du centre vers dehors : le point sur l'os et sa normale, dans le monde
        d=V(tuple(nz(d))); q=bv.ray_cast(V(tuple(o))+d*.4,-d); p,n=(q[0],q[1]) if q[0] is not None else (V(tuple(o))+d*.07,d); n=n if n.dot(d)>0 else -n; return T@(p+n*h),(T.to_3x3()@n).normalized()
    def sangle(L_,larg,ep,axe,rv=9,ferme=False,mat=None):
        """un cerclage plat qui épouse l'os : L_ : (origine, direction)"""
        Q=[pose(*q) for q in L_]; m=len(Q); p=np.array([q[0] for q in Q]); w=[1,2,1]; r=np.array([np.mean([p[(i+j)%m if ferme else min(max(i+j,0),m-1)] for j in(-2,-1,0,1,2)],0) for i in range(m)]); vs=[]
        for i in range(m): n=nz(sum(np.array(Q[(i+j)%m if ferme else min(max(i+j,0),m-1)][1]) for j in range(-4,5))); a=np.array(axe,float); a=nz(a-n*(a@n)); n=nz(np.cross(a,nz(r[(i+1)%m if ferme else min(i+1,m-1)]-r[i-1 if ferme or i else 0]))); n=n if n@np.array(Q[i][1])>0 else -n; vs+=[tuple(r[i]+a*larg*e+n*h) for e,h in((-1,-.02),(-1,ep),(1,ep),(1,-.02))]
        fs=[(4*i+j,4*i+(j+1)%4,4*((i+1)%m)+(j+1)%4,4*((i+1)%m)+j) for i in range(m if ferme else m-1) for j in range(4)]; O_=[objet('cerclage',vs,fs,mat or X.rouille,False)]; pas=max(1,m//rv); return O_+perle(spheres([tuple((np.array(vs[4*i+1])+np.array(vs[4*i+2]))/2) for i in range(pas//2,m,pas)],.026*s,X.rouille2,1))
    for y,z,l in((.068,.150,.050),(-.004,.158,.046)): O+=sangle([((0,y,z),(sin(a),0,cos(a))) for a in np.linspace(-pi*(1 if y>.05 else .62),pi*(1 if y>.05 else .62),72)],l*s,.020*s,(0,1,0),14,False)
    O+=sangle([((0,.030,.150),(0,-sin(a),cos(a))) for a in np.linspace(-1.30,.46,36)],.046*s,.026*s,(1,0,0),7)
    for e in(-1,1):       # la ferrure de la tempe, son anneau et sa chaîne ; la patte qui tient la mâchoire
        p,n=pose((0,-.004,.118),(e,0,0)); p=np.array(p); O+=[boite('patte',-.035*s,.035*s,-.090*s,.090*s,-.075*s,.075*s,X.rouille2,.010)]; O[-1].matrix_basis=M.Translation(tuple(p+np.array((e*.010,0,0)))); O+=[tube('anneau',[tuple(p+np.array((e*.070*s,.070*s*cos(a),-.010+.070*s*sin(a)))) for a in np.linspace(0,tau,18)[:-1]],.016*s,X.rouille,ferme=True,res=2)]+perle(spheres([tuple(p+np.array((e*.050,y*s,z*s))) for y in(-.06,.06) for z in(-.05,.05)],.020*s,X.rouille2,1))
        q=p+np.array((e*.075*s,.05,-.05)); O+=pendue(q,(e*.165,1.10,.05),.07,.085,.0125)+pendue(q+np.array((0,0,-.05)),q+np.array((e*.01,.03,-.42)),.0,.075,.0115)
    # le feu : au fond des orbites, dans la gueule
    for e in(-1,1): c_=W((e*.0350,-.052,.116)); O+=spheres([tuple(c_)],.046*s,X.braise_v,3)+halo(tuple(W((e*.0350,-.072,.116))),.095*s)
    b=W((0,-.040,.040)); O+=spheres([tuple(W((0,-.020,.044)))],.115*s,X.gorge,3)+halo(tuple(W((0,-.060,.034))),.20*s)+feu(tuple(W((0,-.046,.010))),.20*s,6,4,1.1); return lot(O)
def epave(xs,Y0,Y1,zb,zt):
    """ce que les deux engins ont en commun : liens de cuir, loques et chaînes le long des longerons"""
    O=[]
    for s in(-1,1): O+=pendue((s*(xs+.13),Y0+.12,zb+.02),(s*(xs+.13),-.12,zb+.02),.16,.080,.012)+pendue((s*(xs+.13),.12,zb+.02),(s*(xs+.13),Y1-.12,zb+.02),.14,.080,.012)
    return O
def belier_crane():
    O,an=remplace(E.belier,ecu=ecu_m,banniere_=ban_m,tete_belier=tete_crane,pan_tuiles=toit_m,epi=epi_m,amas=amas_m,faitiere=lambda a,b,r=.1,mat=None:[poutre(a,b,.050,.050,X.sombre,.010)]+[f for t in(.06,.28,.5,.72,.94) for f in frette(a,b,t,.050,.050,.010,.03)]); xs,Y0,Y1,zb,zt=.62,-1.50,1.50,.52,1.68; f=zt+.78; q=xs+.34; e=zt-.015; g=R(9); K=[]
    for y in(-1.28,0,1.28):       # les grands os liés aux poteaux, leurs crânes, les lanternes
        for s in(-1,1):
            K+=[os_long((s*(xs+.115),y+.05,zb+.02),(s*(xs+.105),y-.02,1.50),'femur' if y else 'humerus',.92,s*.6+y)]+[tube('lien',[(s*(xs+.05)+.135*cos(a),y+.02+.105*sin(a),z+.010*a/tau) for a in np.linspace(0,tau*2.6,40)],.0135,X.cordage,res=2) for z in(.80,1.27)]
            K+=crane_p((s*(xs+.20),y-.01,1.40),.235,(s*1.,-.28,-.10))
    for s in(-1,1): K+=lanterne_e((s*(xs+.27),-.66,zt-.06),.30)+lanterne_e((s*(xs+.27),.66,zt-.06),.30)+[tube('crochet',[(s*(xs+.27),y,zt+.06),(s*(xs+.27),y,zt-.05)],.010,X.rouille,res=1) for y in(-.66,.66)]
    for k,y in((-1,Y0-.18),(1,Y1+.18)):       # les pignons : un crâne au sommet, des cornes au bout des rives, des crocs pendus
        K+=crane_p((0,y+k*.07,f-.16),.30,(0,k,-.15))+[corne((s*(q-.02),y,e+.02),(s*1.,k*.45,.25),.36,.052,(0,0,.55)) for s in(-1,1)]+[corne((x_,y+k*.02,e+.08+(f-e)*(1-abs(x_)/q)-.10),(0,k*.12,-1),.26-.10*abs(x_)/.6,.034,(0,k*.10,0)) for x_ in(-.62,-.36,.36,.62)]
    for i in range(5): y=Y0+.25+.62*i; K+=[corne((0,y,f+.05),(0,(-1)**i*.35,1),.30+.08*(i%2),.045,(0,(-1)**i*-.3,.2))]
    for s in(-1,1): K+=pendue((s*.44,Y0-.12,1.66),(s*.445,Y0-.13,1.18),.0,.080,.012)+pendue((s*.44,Y1+.12,1.66),(s*.445,Y1+.13,1.24),.0,.080,.012)
    O+=list(os_attr(K))+epave(xs,Y0,Y1,zb,zt)
    for o in O:
        if o.name.startswith('pig'): o.data.materials[0]=X.sombre
    def anime(g_,x,m): return remplace(lambda:an(g_,x,m),tete_belier=tete_crane)
    return O,anime
# ---- la catapulte
def cage_feu(e,d,n):
    """la cuillère : une coupe de fer, des côtes qui se referment dessus, le feu vert dedans ; d le long du bras, n vers le haut"""
    e,d,n=(np.array(q,float) for q in(e,d,n)); x=np.array((1.,0,0)); P=lambda a,r,z:e+(x*cos(a)+d*sin(a))*r+n*z; O=[]
    for i in range(9):
        a=tau*i/9+.18; h=.34+.08*sin(i*2.4); O.append(tube('cote',[tuple(P(a,r,z)) for r,z in((.06,-.075),(.17,-.035),(.255,.06),(.285,.16),(.262,.16+h*.45),(.20,.16+h*.82))],lambda u:.042*(1-.50*u)+.004,X.os,res=4))
    O+=[tube('cerce',[tuple(P(a,.262,.10)) for a in np.linspace(0,tau,30)[:-1]],.017,X.rouille,ferme=True,res=2)]; return list(os_attr(O))
def catapulte_os():
    sp=E.spheres; FEU=[None]
    def boules(P,r,m=None,n=2):
        if m is X.pierre_e:       # les munitions : des crânes ; dans la cuillère, le feu
            if len(P)==1: FEU[0]=P[0]; return crane_p(tuple(V(P[0])+V((0,0,-.02))),.26,(0,-1,.2))
            return [o for i,p in enumerate(P) for o in crane_p(tuple(p),r*2.0,(sin(i*2.1),-abs(cos(i*2.1))-.2,.1),yeux=.8)]
        return sp(P,r,m,n)
    O,an=remplace(E.catapulte,ecu=ecu_m,banniere_=lambda *a,**k:[],epi=lambda p,h=.4:[],spheres=boules); xs,Y0,Y1,zb,yp,zt=.52,-1.30,1.42,.56,-.42,1.72; K=[]; li=lambda c,ax,r,n=3.2,h=.10:tube('lien',[tuple(np.array(c)+np.array(ax[0])*r[0]*cos(a)+np.array(ax[1])*r[1]*sin(a)+np.array(ax[2])*h*(a/(tau*n)-.5)) for a in np.linspace(0,tau*n,int(18*n))],.0165,X.cordage,res=2)
    for s in(-1,1):       # deux grands fémurs montent en A contre le portique et se croisent au sommet ; un troisième court sur le longeron
        a,b=np.array((s*(xs+.17),yp-.74,zb+.16)),np.array((s*(xs+.05),yp-.05,zt+.42)); a2,b2=np.array((s*(xs+.17),yp+.80,zb+.16)),np.array((s*(xs+.15),yp+.03,zt+.22)); K+=[os_long(a,b,'femur',1.02,s*.4),os_long(a2,b2,'femur',.95,s*1.2),os_long((s*(xs+.17),yp+.62,zb+.15),(s*(xs+.17),Y1+.10,zb+.13),'humerus',1.05,.4)]
        for p,q,t in((a,b,.74),(a,b,.18),(a2,b2,.70),(a2,b2,.20)): d=nz(q-p); u=nz(np.cross(d,(1.,0,0))); K.append(li(p+(q-p)*t,((1.,0,0),u,d),(.115,.120),3.4,.13))
        K+=pendue((s*(xs+.12),yp-.70,zb+.02),(s*(xs+.12),yp+.62,zb+.02),.13,.080,.012)
        K+=ban_m((s*.42,Y0-.215,zb+.06),.36,.50,0,0,s*.3)+ban_m((s*(xs+.27),yp-.02,zt+.06),.62,1.02,s*pi/2,0,.35*s)      # et un grand fanion en loques à chaque flanc du portique
    K+=[os_long((-xs-.22,Y0-.20,zb+.10),(-.10,Y0-.22,zb+.02),'humerus',1.02,.3),os_long((xs+.22,Y0-.20,zb+.10),(.10,Y0-.22,zb+.02),'humerus',1.02,2.8)]+crane_p((0,Y0-.27,zb+.10),.36,(0,-1,-.12),nu=False)+[os_long((-xs-.16,yp-.05,zt+.10),(xs+.16,yp-.05,zt+.10),'femur',.95,.2)]       # la tête de proue, l'os du linteau
    K+=[li((x,yp-.03,zt-.02),((0,1.,0),(0,0,1.),(1.,0,0)),(.155,.215),4.2,.16) for x in(-.40,.40)]+pendue((-.42,yp-.14,zt-.02),(.42,yp-.14,zt-.02),.20,.080,.012)
    for i,(x,z) in enumerate(((-.30,.10),(-.10,.14),(.12,.10),(.31,.14))): K+=[voile('loque',lambda u,v,x=x,i=i:(x+(u-.5)*.20,Y0-.12+.02*sin(u*6+i),zb-.08-v*(.30+z)),8,10,X.loque,.20,.30+z)]
    K+=voile_cote(xs,yp,zb); O+=list(os_attr(K))
    def anime(g,x,m):
        FEU[0]=None; A=remplace(lambda:an(g,x,m),spheres=boules); br=m['bras']; a=V((0,yp+.02,zb+.16)); d=V((0,cos(br),sin(br))); n=V((0,-sin(br),cos(br))); e=a+d*1.62; Q=[]
        for t0 in(.40,1.02,1.34): w=.072-.010*t0; h=.104-.030*t0; Q.append(tube('lbr',[a+d*(t0+.15*i/44)+V((1,0,0))*w*cos(tau*i/8)*1.18+n*h*sin(tau*i/8)*1.14 for i in range(45)],.0145,X.cordage,res=2))
        Q+=cage_feu(e+n*.035,d,n)
        if m['boulet']: p=e+n*.12; Q+=feu(tuple(p),.50,8,int(x*8)%5+2,.95)+halo(tuple(e+n*.26),.34)+spheres([tuple(e+n*.10)],.12,X.gorge,2)
        l=next((o.get('lot') for o in A if o.name.startswith('cui')),None)
        for o in Q: o['lot']=l or 0
        return A+Q
    return O,anime
def voile_cote(xs,yp,zb): return [o for s in(-1,1) for o in ban_m((s*(xs+.125),yp+1.34,zb+.08),.24,.40,s*pi/2,0,.2*s)]
POUR={'mor-belier':dict(f=belier_crane,base='belier',ech=.90,cadre=(800,700,400,440),gestes=GESTES['belier'],mat=mat_mort),'mor-catapulte':dict(f=catapulte_os,base='catapulte',cadre=(640,680,320,440),gestes=GESTES['catapulte'],mat=mat_mort)}
