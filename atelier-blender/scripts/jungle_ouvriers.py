# jungle_ouvriers.py : la cueilleuse de maïs, d'après ouvriers-engins.png. Tunique écrue à grecque bleue, écharpe du camp, hotte d'osier pleine d'épis, houe d'obsidienne, chignon noué de rouge.
from jungle import *; from jungle import _tour,_axe,_joint,_sep,_brode
import visages
from jungle_lancier import lacets_j
from jungle_chasse import borde,galonne
from jungle_colosse import matieres_colosse
from jungle_pretresse import crepe,pose_o
from poils_neufs import tire,_zone,den,poil_,crane_,_lieu,_ech,faisceau,cordon,_nrm,brins
from boreens2 import longs
LIN_U=(.405,.292,.182)
def echancre(o,av=1.362,ar=1.452,x0=.098,dz=0.):
    """taille l'encolure ronde : on redresse la courbe du col en un plan, un coup de ciseaux, puis on la remet en place"""
    me=o.data; P=np.array([v.co for v in me.vertices]); g=lambda P:np.where(P[:,1]<-.02,av,av+(ar-av)*np.clip((P[:,1]+.02)/.055,0,1))+dz+.105*(np.abs(P[:,0])/x0)**3.2
    bm=bmesh.new(); bm.from_mesh(me)
    for v,d in zip(bm.verts,g(P)): v.co.z-=d
    bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,0),plane_no=(0,0,1),dist=1e-5,clear_outer=True)
    Q=np.array([v.co for v in bm.verts])
    for v,d in zip(bm.verts,g(Q)): v.co.z+=d
    bm.to_mesh(me); bm.free(); a=me.attributes.get('repos')
    if a: a.data.foreach_set('vector',np.array([v.co for v in me.vertices],'f4').ravel())
    return o
def tunique_u(A,X,mat,K=.50):
    """le haut de la tunique : encolure ronde, manches courtes ; le lin blouse un peu au-dessus de l'écharpe"""
    from samourais2 import uv_manches
    dz,zc=A['dz'],A['mes']['zc']; C_=[]
    for c,s in(('l',1),('r',-1)): a,e,h,k_,l=axe_bras(A,c,'upperarm_'); C_.append((a+e*l*K,-e,(lambda s:lambda q:q.x*s>.17)(s)))
    o=peau(A,'corsage',lambda C,D:(tors_(D)+bras_(D)>.45)&(C[:,2]>zc-.10),mat,lambda Q:.011+.008*st(np.abs(Q[:,0]),.20,.36)+.012*np.exp(-((Q[:,2]-zc-.135)/.035)**2)+plis(Q,16,.013,(1,1,.30)),1,.006,C_,groupes=('helper-tights',)); return [uv_manches(A,echancre(o,dz=dz))]
def coeur_u(A,X,T,z,a):
    """le nœud simple de l'écharpe : le cœur serré, sans coques"""
    N=noeud_obi(A,X,T,z,a,X.bleu_j,(.1,.1),.020,1.15,ec=.020,bouts=False); [bpy.data.objects.remove(o) for o in N[1:]]; return N[:1]
def feuille_m(nom,c,c2):
    """la spathe du maïs : des nervures serrées dans la longueur, le pied plus pâle, la pointe séchée"""
    m,t,p=nt(nom); s=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,bro_uv(t),s.inputs[0]); x,y=s.outputs[0],s.outputs[1]; b=mth(t,'SINE',mth(t,'ADD',mth(t,'MULTIPLY',x,34.),mth(t,'MULTIPLY',bruitr(t,20,2),2.))); k=ramp(t,bruitr(t,22,4,(1,1,.4),.6),[(.28,tuple(v*.62 for v in c)),(.52,c),(.76,tuple(min(1,v*1.45) for v in c))])
    k=mixc(t,plage(t,b,-.8,.4,.50,0),k,tuple(v*.45 for v in c)); k=mixc(t,plage(t,y,.0,.34,.85,0),k,c2); k=mixc(t,plage(t,y,.86,1.,0,.7),k,(.30,.21,.075)); k=mixc(t,plage(t,mth(t,'ABSOLUTE',x),.05,.09,.6,0),k,tuple(min(1,v*1.7) for v in c)); L(t,creuse(t,k,.03,.55,tuple(v*.2 for v in c)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.55; p.inputs['Specular IOR Level'].default_value=.22; relief(t,p,(plage(t,b,-1,1,0,1),.6,.0012)); return m
def epi(X,l=.205,r=.0285,graine=1):
    """l'épi : des grains bombés, en rangs droits, serrés ; le pied à l'origine, la pointe vers +Z"""
    R=np.random.default_rng(graine); nr,nk=14,30; a_,b_=(7,5) if FIN else(3,3); na,nl=nr*a_,nk*b_; U=np.arange(na)/na*nr; V_=np.linspace(0,nk,nl+1); u,v=np.meshgrid(U,V_); i=np.floor(u).astype(int)%nr; g=np.minimum(np.floor(v+.5*(i%2)),nk).astype(int); fu,fv=u-np.floor(u),(v+.5*(i%2))%1.; bo=np.clip((1-np.abs(2*fu-1)**3.2)*(1-np.abs(2*fv-1)**3.0),0,1)**.55
    t=v/nk; pr=r*np.interp(t,[0,.06,.25,.6,.85,.96,1.],[.72,.92,1.,.95,.76,.50,.12]); te=R.uniform(.80,1.12,(nr,nk+1))[i,g]; ro=pr+.0052*bo*(.6+.4*np.sin(np.clip(t,0,1)*pi)); an=2*pi*u/nr+.10*np.sin(t*5+graine); P=np.stack([ro*np.cos(an),ro*np.sin(an),t*l],-1); C=np.array([.84,.44,.034])[None,None]*(te*(.34+.66*bo))[...,None]; C[...,2]*=1+.8*bo*np.clip(te-1,0,1)*4; C=np.where((bo<.22)[...,None],np.array([.30,.125,.014]),C)
    n=na; k=len(V_); o=objet('epi',[tuple(q) for l_ in P for q in l_]+[(0,0,l)],[(a*n+b,a*n+(b+1)%n,(a+1)*n+(b+1)%n,(a+1)*n+b) for a in range(k-1) for b in range(n)]+[((k-1)*n+b,(k-1)*n+(b+1)%n,k*n) for b in range(n)],X.grain); at=o.data.attributes.new('col','FLOAT_COLOR','POINT'); at.data.foreach_set('color',np.clip(np.r_[np.c_[C.reshape(-1,3),np.ones(k*n)],[[.5,.3,.05,1]]],0,1).astype('f4').ravel()); return o
def grain_m():
    """la peau des grains : la couleur vient du dessin de l'épi, un reflet de cire"""
    m,t,p=nt('grain'); a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='col'; L(t,a.outputs['Color'],p.inputs['Base Color']); p.inputs['Roughness'].default_value=.34; p.inputs['Specular IOR Level'].default_value=.45; p.inputs['Subsurface Weight'].default_value=.10; p.inputs['Subsurface Radius'].default_value=(.006,.003,.001); return m
def mais(X,l=.205,r=.0285,graine=1,n=8):
    """un épi dans ses feuilles ouvertes"""
    R=np.random.default_rng(graine+50); F_=[]
    for i in range(n):
        a=2*pi*(i+R.uniform(-.25,.25))/n; u=P3_(cos(a),math.sin(a),0); k=R.uniform(.70,1.22); F_.append((u*r*.80+P3_(0,0,-.012),u*R.uniform(.14,.42)+P3_(0,0,1),u,l*k,R.uniform(.026,.036),(R.uniform(.05,.45),R.uniform(-.12,.12))))
    return _joint('mais',[epi(X,l,r,graine)]+[plumes('spathe',F_[j::2],X.spathe if j else X.spathe2,graine+j,pointue='feuille') for j in(0,1)])
def hotte(X,R=.168,r=.088,H=.565,k=.80,pas=.0150):
    """la grande hotte : montants d'osier, brins épais tressés en quinconce, un gros bourrelet au bord, deux cercles tordus"""
    nm=26; N_=int(H/pas); f=lambda v:r+(R-r)*v**.85; q=np.linspace(0,2*pi,(nm*6 if FIN else nm*4)+1)[:-1]; cs=[]; rg=np.random.default_rng(7)
    for i in range(N_):
        v=(i+.5)/N_; e=.0062; w=rg.uniform(-.0012,.0012,3); g=lambda a:f(v)+e*cos(nm/2*a+pi*i)+w[0]*cos(3*a+i)+w[1]*cos(5*a+2*i); cs.append(tube('brin',[(g(a)*cos(a),g(a)*math.sin(a)*k,H*v+w[2]+.0018*math.sin(7*a+i*1.7)) for a in q],pas*.60*rg.uniform(.88,1.08),X.osiers[int(rg.integers(3))],ferme=True,res=2))
    cs+=[tube('montant',[(f(v)*cos(a),f(v)*math.sin(a)*k,H*v) for v in np.linspace(0,1,7)],.0062,X.osiers[1],res=2) for a in np.linspace(0,2*pi,nm+1)[:-1]]; an=np.linspace(0,2*pi,73)[:-1]
    cs+=[corde('bord',[(f(1)*1.02*cos(a),f(1)*1.02*math.sin(a)*k,H+.010) for a in an],.0225,X.osiers[0],3,ferme=True,pas=.11),corde('cercle',[(f(.86)*1.05*cos(a),f(.86)*1.05*math.sin(a)*k,H*.86) for a in an],.0085,X.osiers[2],3,ferme=True),corde('cercle',[(f(.0)*1.05*cos(a),f(.0)*1.05*math.sin(a)*k,.010) for a in an],.0130,X.osiers[0],3,ferme=True)]
    cs.append(grille('fond',[[(f(0)*s*cos(a),f(0)*s*math.sin(a)*k,.006) for a in q[::4]] for s in(.02,1.)],X.osiers[1])); return cs
def recolte(X,R,k,z):
    """les épis debout dans la hotte, qui s'ouvrent vers le dehors"""
    rg=np.random.default_rng(12); O=[]
    for i,(x,y,h,pe) in enumerate(((-.70,.10,.030,.34),(-.30,-.35,.055,.12),(.12,-.10,.085,.05),(.52,-.25,.050,.20),(.78,.22,.020,.36),(-.42,.62,.045,.30),(.05,.66,.060,.26),(.46,.60,.035,.32))):
        p=P3_(x*R,y*R*k,z+h-.075); u=nzv(P3_(x*pe*1.6+rg.uniform(-.06,.06),y*pe*1.4+rg.uniform(-.05,.05),1)); q=V((0,0,1)).rotation_difference(V(tuple(u))).to_matrix().to_4x4(); m=mais(X,rg.uniform(.195,.225),rg.uniform(.0315,.0350),i+1,8 if i<5 else 6); m.data.transform(M.Translation(tuple(p))@q@M.Rotation(rg.uniform(0,6.3),4,'Z')); O.append(m)
    for i in range(10):      # des feuilles couchées entre les épis, qui débordent
        a=2*pi*(i+rg.uniform(-.3,.3))/10; u=P3_(cos(a),math.sin(a)*k,0); O.append(plumes('spathe',[(u*R*.72+P3_(0,0,z-.02),u*rg.uniform(.35,.75)+P3_(0,0,1),u,rg.uniform(.13,.18),rg.uniform(.027,.034),(rg.uniform(.15,.6),rg.uniform(-.2,.2)))],X.spathe if i%2 else X.spathe2,i,pointue='feuille'))
    return O
def rang_j(A,X,B,p,d,os_,r=.0088,mat=None,ec=.001,e=(1.,1.,1.15),nom='perles'):
    """un rang de grosses perles serrées autour d'un poignet ou d'une cheville"""
    d=nzv(d); h=nzv(np.cross(d,(0,1,.3))); k=np.cross(d,h); P=[]
    for a in np.linspace(0,2*pi,73)[:-1]: u=h*cos(a)+k*math.sin(a); q=[b.ray_cast(V(tuple(p+u*.16)),V(tuple(-u)),.16)[0] for b in B]; q=[np.array(x) for x in q if x is not None]; P.append(max(q,key=lambda x:(x-p)@u)+u*(r*.72+ec) if q else p+u*.04)
    P=np.array(P); P=(np.roll(P,1,0)+2*P+np.roll(P,-1,0))/4; s=np.r_[0,np.cumsum(np.linalg.norm(np.roll(P,-1,0)-P,axis=1))]; n=max(8,int(round(s[-1]/(r*1.92)))); Q=np.r_[P,P[:1]]; O=[]; rg=np.random.default_rng(int(abs(p[0])*1e4)+int(p[2]*1e3)); z=V((0,0,1)).rotation_difference(V(tuple(d))).to_matrix().to_4x4()
    for i in range(n): c=np.array([np.interp((i+.5)/n*s[-1],s,Q[:,j]) for j in range(3)]); b=boule_('perle',(0,0,0),r*rg.uniform(.93,1.05),(mat or(X.jade,))[int(rg.integers(len(mat or(X.jade,))))],e,2); b.data.transform(M.Translation(tuple(c))@z); O.append(b)
    return lie(_joint(nom,O),A['arm'],os_)
def anneaux_u(A,X,s,c):
    """le grand anneau de jade de l'oreille : un disque épais, percé"""
    o=revolution('anneau',[(.0088,.0035),(.0110,.0052),(.0165,.0060),(.0208,.0044),(.0222,.0),(.0208,-.0044),(.0165,-.0060),(.0110,-.0052),(.0088,-.0035),(.0088,.0035)],X.jade,48,(1.,1.14)); o.data.transform(M.Rotation(pi/2,4,'X')); f=maille(tube('fil',[(.0215*cos(a),0,.0246*math.sin(a)) for a in np.linspace(0,2*pi,41)[:-1]],.0012,X.or_,ferme=True,res=2)); q=_joint('boucle',[o,f]); pose_o(q,c,s*.55); return lie(q,A['arm'],'head')
def coiffure_u(A,X):
    """la raie au milieu, les cheveux ramenés sur le haut des oreilles, le gros chignon relevé, son cordon rouge à deux bouts, la nuque libre"""
    mat=poil_('jais_u',(.022,.0150,.0115)); bv,E=crane_(A); q_=_lieu(A); s=_ech(A); z0=_zone(A); O=[]; no_=P3_(0,-.040,1.738+A['dz'])
    h=bv.ray_cast(V((0,-.045,2.2)),V((0,0,-1)))[0]; no_=np.array(h)+P3_(0,0,.004) if h else no_; av=lambda p:p[:,1]<-.092
    for k in(1,-1): O+=tire(A,bv,mat,lambda f_,q,dx,p,k=k:z0(f_,q,dx,p)&(p[:,0]*k>.0006)&av(p),q_(k*146,410,1620),q_(0,250,1500),den(8000,700),gonfle=2.2,oreille=E,graine=5+k,fin_=1.2)
    O+=tire(A,bv,mat,lambda f_,q,dx,p:z0(f_,q,dx,p)&~av(p),no_,q_(0,330,1500),den(11000,1000),gonfle=1.5,oreille=E,graine=9)
    O+=cordon(A,X,no_+P3_(0,0,.001),P3_(0,.12,1),.0385,3,.0050,mat=X.lien_u); c=no_+P3_(0,.004,.004)
    # le chignon : trois coques qui s'enroulent, une petite boucle qui s'échappe au-dessus
    r=lambda k:(lambda u:k*float(np.interp(u,[0,.15,.5,.85,1],[.45,.85,1.,.85,.40]))); T=lambda P:np.array([c+P3_(*p) for p in P])
    rg=np.random.default_rng(31); B_=[(-62,.050,.074,.0190),(-28,.034,.088,.0180),(8,.028,.092,.0175),(44,.040,.084,.0185),(74,.052,.068,.0190),(-150,.040,.070,.0185),(-110,.044,.060,.0170),(112,.046,.064,.0175),(150,.038,.076,.0185),(186,.034,.066,.0170)]
    for i,(an,l_,h_,k) in enumerate(B_):      # une dizaine de coques qui partent du lien, montent, se replient vers le milieu
        u=P3_(math.sin(rad(an)),-cos(rad(an)),0); w=P3_(u[1],-u[0],0)*rg.uniform(-.012,.012); P=[u*.008+P3_(0,0,-.004),u*l_*.62+w*.4+P3_(0,0,h_*.26),u*l_*1.02+w+P3_(0,0,h_*.62),u*l_*.70+w*1.2+P3_(0,0,h_*.97),u*l_*.16+w*.6+P3_(0,0,h_*.94),-u*.008+P3_(0,0,h_*.60),-u*.004+P3_(0,0,h_*.2)]
        n=2300; O+=faisceau(A,[mat],T(P),r(k),den(n,n//10),graine=20+i,depart=(0,.06),long_=(.74,1.),nom='chignon',vague=.0022,suit=True,fous=.10)
    # les deux bouts du cordon
    R=np.array([(-.034,.006,.002),(-.052,.0,.003),(-.070,-.008,-.003),(-.082,-.012,-.013)]); O+=[lie(ruban('bout-cordon',T(R*[k,1,1]),np.tile(P3_(.001,-.002,.0078),(4,1)),X.lien_u,.0022,.001),A['arm'],'head') for k in(1,-1)]
    # la nuque et deux mèches devant l'oreille
    O.append(longs(A,X,mat,zone=lambda a,e:(np.abs(a)>124)&(e<0)&(e>-34),n=420 if FIN else 110,long=.120,front=122,fin_=-30,dehors=.010,onde=.016,monte=.005,graine=7)); O.append(longs(A,X,mat,nom='meches',zone=lambda a,e:(np.abs(a)>84)&(np.abs(a)<99)&(e>-4)&(e<16),n=34 if FIN else 14,graine=9,long=.090,front=97,fin_=-30,dehors=.010,onde=.018,monte=.006)); return O
def houe(X,l=.80,nom='hache'):
    """la houe : un manche de bois poli, la lame d'obsidienne prise dans des liens croisés"""
    from tenues import manche_ as mn; R=np.random.default_rng(6); C=np.array([(-.066,.806),(-.080,.756),(-.066,.704),(-.012,.690),(.050,.694),(.110,.710),(.176,.742),(.158,.766),(.100,.788),(.030,.806)]); c=np.array([.028,.750]); ne=120 if FIN else 40; nr=22 if FIN else 8
    from scipy.interpolate import CubicSpline as CS; s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[C,C[:1]],axis=0),axis=1))]; E=CS(s_/s_[-1],np.r_[C,C[:1]],bc_type='periodic')(np.arange(ne)/ne); E+=(E-c)*(.030*np.abs(np.sin(np.arange(ne)*pi*9/ne*2+R.uniform(0,3)))-.02)[:,None]; vs=[];fs=[]; K=1-np.linspace(0,1,nr+1)**1.15
    for sg in(1,-1):
        A_=[(E[int(i*ne/26+R.integers(0,3))%ne],R.uniform(.022,.040),R.uniform(.0035,.0070)) for i in range(26)]+[(c+(E[int(R.integers(ne))]-c)*R.uniform(.35,.8),R.uniform(.018,.034),R.uniform(.002,.004)) for _ in range(16)]; b=len(vs)
        for k in K[:-1]:
            Q=c+(E-c)*k; e=.0165*(1-k**2.6)**.75
            for a_,r_,p_ in A_: d_=np.linalg.norm(Q-a_,axis=1)/r_; e=e-p_*np.clip(1-d_**2,0,1)*(1-k**8)      # chaque éclat laisse son creux
            vs+=[(q[0],sg*max(.0004,h),q[1]) for q,h in zip(Q,e)]
        vs.append((c[0],sg*.0165,c[1])); fs+=[((b+i*ne+j,b+i*ne+(j+1)%ne,b+(i+1)*ne+(j+1)%ne,b+(i+1)*ne+j)[::sg]) for i in range(nr-1) for j in range(ne)]+[((b+(nr-1)*ne+j,b+(nr-1)*ne+(j+1)%ne,b+nr*ne)[::sg]) for j in range(ne)]
    la=objet('fer',vs,fs,X.obsid,False); O=[mn(l+.004,.0182,X.bois_u),la]
    O+=[corde('lien',[(.0225*cos(a),.0225*math.sin(a),z+.004*a/pi) for a in np.linspace(0,2*pi*n,int(24*n))],.0048,X.chanvre,2) for z,n in((.610,2),(.655,2.5),(.808,1.5))]
    O+=[corde('lien',[(.0240*cos(a+p),.0240*math.sin(a+p)*1.05,.615+.052*a/pi) for a in np.linspace(0,pi*1.0,16)],.0048,X.chanvre,2) for p in(0,pi/2,pi,3*pi/2)]+[corde('lien',[(s*.026*q,-.030*sg*(1-.3*abs(q)),.752+.050*q) for q in np.linspace(-1,1,12)],.0052,X.chanvre,2) for s in(1,-1) for sg in(1,-1)]
    return _joint(nom,O)
def pic(X):
    """le pic à deux pointes d'obsidienne, pour la pierre et l'or"""
    from tenues import manche_ as mn; O=[mn(.84,.0190,X.bois_u)]
    for s in(1,-1): q=pointe_obs(.20,.030,.019,X.obsid,graine=4+s); q.data.transform(M.Translation((s*.030,0,.765))@M.Rotation(s*rad(104),4,'Y')); O.append(q)
    O+=[corde('lien',[(.0235*cos(a),.0235*math.sin(a),z+.004*a/pi) for a in np.linspace(0,2*pi*n,int(24*n))],.0050,X.chanvre,2) for z,n in((.690,2.5),(.800,2))]+[corde('lien',[(s*.036*q,-.030*sg*(1-.3*abs(q)),.765+.040*q) for q in np.linspace(-1,1,12)],.0055,X.chanvre,2) for s in(1,-1) for sg in(1,-1)]; return _joint('pioche',O)
def matieres_u(X):
    matieres_jungle(X); matieres_colosse(X); X.lin_u=crepe(coton_('lin_u',LIN_U),.75); X.haut_u=crepe(coton_('haut_u',LIN_U),.75); X.jupe_u=crepe(coton_('jupe_u',LIN_U),.75); X.semelle=cuir_('semelle_u',(.105,.052,.024),.62,.5); X.cuirn=cuir_('bride_u',(.085,.040,.020),.55,.5); X.echarpe=tisse_('echarpe_u','jun-echarpe-u',rug=.9,prof=.0030,sale=.10); X.grain=grain_m(); X.spathe=feuille_m('spathe',(.150,.225,.048),(.42,.44,.18)); X.spathe2=feuille_m('spathe2',(.255,.285,.080),(.50,.48,.22))
    X.osiers=[cuir_('osier_%d'%i,c,.72,.55) for i,c in enumerate(((.165,.070,.024),(.115,.047,.016),(.225,.105,.036)))]; X.sangle_u=tresse_u(); X.bois_u=bois_('bois_u',(.150,.066,.022),.46,.55); X.lien_u=etoffe('lien_u',(.300,.016,.014),.6,ech=26); X.equipe=list(X.equipe)+[X.haut_u,X.jupe_u,X.echarpe]; return X
def tresse_u():
    """la bretelle : une tresse de fibres brunes, large, à chevrons"""
    m,t,p=nt('sangle_u'); s=_sep(t); y=mth(t,'ADD',s.outputs[2],mth(t,'MULTIPLY',mth(t,'ABSOLUTE',mth(t,'SUBTRACT',mth(t,'ABSOLUTE',s.outputs[0]),.115)),.8)); b=mth(t,'SINE',mth(t,'MULTIPLY',y,2*pi/.0062)); k=ramp(t,bruitr(t,40,3),[(.3,(.150,.075,.030)),(.55,(.265,.145,.060)),(.78,(.40,.245,.110))]); k=mixc(t,plage(t,b,-.9,.2,.70,0),k,(.085,.040,.017)); L(t,creuse(t,k,.03,.5,(.03,.014,.006)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.80; p.inputs['Specular IOR Level'].default_value=.18; relief(t,p,(plage(t,b,-1,1,0,1),.9,.0030),(bruitr(t,150,2),.35,.0008)); return m
def cueilleuse_j(X):
    """la cueilleuse de maïs"""
    matieres_u(X); im=visages._image; ga=visages.INFO['jun-chasseresse']['gain']; visages.INFO['jun-chasseresse']['gain']=(1.72,1.56,1.42); visages._image=lambda n,b=False:im(n.replace('jun-chasseresse','jun-cueilleuse'),b)
    try: A=corps_sam(X,.40,.32,'jun-chasseresse',sexe='female',tete=1.06,nue=True); A['eclat']=.04; O=visage(A,X)
    finally: visages._image=im; visages.INFO['jun-chasseresse']['gain']=ga
    zc,dz,kz=A['mes']['zc'],A['dz'],A['kz']; a_,d_,_=manche_(A); lb=float(np.linalg.norm(d_)); K=.50; hors=lambda t,z,op,x:mth(t,'ADD',z,mth(t,'MULTIPLY',mth(t,op,mth(t,'ABSOLUTE',_sep(t).outputs[0]),x*A['kx']),9.))
    bande_m(X.haut_u,lambda t:(lambda q:(q[0],hors(t,mth(t,'SUBTRACT',lb*K,q[1]),'LESS_THAN',.175)))(_axe(t,*manche_(A))),1.,.040,'jun-manche-u',0.); bande_m(X.jupe_u,lambda t:_tour(t),3.,.120,'jun-jupe-u',.700)
    Pe=peau(A,'peau',lambda C,D:~((tors_(D)>.70)&(C[:,2]>1.02)&(C[:,2]<1.30+dz)&(np.abs(C[:,0])<.150)),X.chair); O.append(Pe); J=jupe_j(A,X,X.jupe_u,.700,d=.016,frange=.052,evase=.150); O+=J
    H=tunique_u(A,X,X.haut_u,K); borde(H[0]); galonne(X.haut_u,((-1,.0165,BLEU_S),(.0165,.0185,tuple(x*.4 for x in BLEU_S)))); O+=H
    Ta=Taille(H+J[:1],zc-.14,zc+.14); A['tronc_bas']=Ta; O+=obi(A,X,Ta,zc+.045,.092,X.bleu_j,ec=.012,tours=4)
    B1=appui([o for o in O if o.name.split('.')[0] in('jupe','corsage','ceinture','obi')]+O[-1:]); P1=pan_brode(A,X,B1,.600,X.echarpe,.040,x0=.012,ec=.010,zh=zc+.060,evase=.30); P1['posee']=1; P2=pan_brode(A,X,appui([P1]+J[:1]+O[-2:-1]),.745,X.echarpe,.032,x0=.001,ec=.010,zh=zc+.070,evase=.32); P2['posee']=1; O+=[P1,frange_pan(A,P1,.070,X.frange,pas=.0050),P2]+coeur_u(A,X,Ta,zc+.052,2)
    for g,b_,n_ in((171,.585,'pan'),(190,.640,'pan')): D_=pan_s(A,X,g,.050,b_*kz,zh=zc+.050,ec=.026,mat=X.echarpe,evase=.35,nom=n_); D_['posee']=2; O+=[D_,frange_pan(A,D_,.055,X.frange,pas=.0050)]      # les bouts de la ceinture, noués dans le dos
    # la hotte et ses bretelles
    bv=appui(H)[0]; R,k_,H_=.168,.80,.565; h=bv.ray_cast(V((0,.6,1.20+dz)),V((0,-1,0)))[0]; y=(h.y if h is not None else .12); T=M.Translation((-.070,y+R*k_*.80,.945+dz))@M.Rotation(rad(-4),4,'Y')@M.Rotation(rad(-5),4,'X'); pa=hotte(X,R,.088,H_,k_)+recolte(X,R*.86,k_,H_)
    pa=_joint('hotte',[maille(o) if o.type=='CURVE' else o for o in pa]); pa.data.transform(T); O.append(lie(pa,A['arm'],'spine_03')); O+=laniere(A,X,H,.100,.124,X.sangle_u,.044,zc+.100,d=.009)
    # jade : le collier, le masque, les poignets, les chevilles
    BP=appui([Pe]); B=appui(H+[Pe]); Co=collier_j(A,X,B,.078,.102,.066,.0095,.0145,leve=.002,haut=.030); O+=Co; O.append(pendentif(A,X,B,masque_j(X,.034,.050,.016,X.jade),sous_collier(Co,.050),.009))
    for c in 'lr':
        a,d,hb,co,L_=axe_bras(A,c,'lowerarm_'); g=(lambda c:lambda C,D:D['lowerarm_'+c]+D['hand_'+c]>.5)(c); O.append(rang_j(A,X,BP,a+d*L_*.86,d,'lowerarm_'+c,.0105)); O+=[bande(A,'jonc',a+d*L_*q,d,.010,m,e,g,groupes=('body',),epais=.007) for q,m,e in((.80,X.or_,.0070),(.925,X.osiers[2],.0085),(.965,X.or_,.0060))]
        s=1 if c=='l' else -1; b0,b1=np.array(A['B']['calf_'+c][0],float),np.array(A['B']['calf_'+c][1],float); q=lambda z:b1+(b0-b1)*(z-b1[2])/(b0[2]-b1[2]); g=lambda C,D:pied_(C,D)&(C[:,2]>.08)&(C[:,2]<.32); O.append(rang_j(A,X,BP,q(.168*kz),b0-b1,'calf_'+c,.0100))
    O+=[bande(A,'jonc',(0,-.01,z*kz),(0,0,1),l,m,e,lambda C,D:pied_(C,D)&(C[:,2]>.08)&(C[:,2]<.32),groupes=('body',),epais=.007) for z,l,m,e in((.193,.013,X.chanvre,.0085),(.140,.012,X.cuirn,.0070),(.124,.010,X.osiers[2],.0060))]+sandales(A,X,False,X.cuirn)
    q_=_lieu(A); A['bv_habit']=B[0]; O+=coiffure_u(A,X)+[anneaux_u(A,X,s,np.array(q_(s*196,478,1420),float)+P3_(0,-.010,0)) for s in(1,-1)]; A['outils']={'hache':houe(X),'pioche':pic(X)}; A['O']=O; return A
