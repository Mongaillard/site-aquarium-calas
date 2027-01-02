# boreens3.py : la suite de l'armée des Nordiques : le berserker à la peau d'ours, torse nu et tatoué, sa grande hache à deux mains.
from boreens2 import *; from boreens import _joint,_devant; import boreens_corps as BK; import cheval_corps as CC; from montures_orques import dresse,peint
from orques import pointe; from visages import place,INFO
# ---- la peau tatouée : des motifs posés sur le corps au repos, comme au pochoir
def tatoue(m,poses,f='nor-tatouages',force=.86):
    """poses : [(centre, normale, haut, demi-largeur, demi-hauteur, case (0 à 3), couleur)] ; chaque motif vise la peau de face et n'imprime que ce qui le regarde"""
    t=m.node_tree; p=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED'); b=p.inputs['Base Color']; k=b.links[0].from_socket; use=plage(t,bruitr(t,38,4,rug=.75),.34,.56,.45,1.); g=t.nodes.new('ShaderNodeAttribute'); g.attribute_name='nrepos'; r=repos_(t)
    def vec(op,a,q):
        n=t.nodes.new('ShaderNodeVectorMath'); n.operation=op; L(t,a,n.inputs[0]); n.inputs[1].default_value=tuple(q); return n.outputs['Value'] if op=='DOT_PRODUCT' else n.outputs[0]
    for c,n,h,lx,ly,case,co,*f_ in poses:
        n=np.array(nzv(P3(*n))); h=np.array(h,float); h=h-n*(h@n); h/=np.linalg.norm(h); d=np.cross(h,n); q=vec('SUBTRACT',r,c); x=mth(t,'ADD',mth(t,'MULTIPLY',vec('DOT_PRODUCT',q,d),.5/lx),.5); y=mth(t,'ADD',mth(t,'MULTIPLY',vec('DOT_PRODUCT',q,h),.5/ly),.5); z=mth(t,'ABSOLUTE',vec('DOT_PRODUCT',q,n))
        de=mth(t,'MULTIPLY',mth(t,'MULTIPLY',mth(t,'GREATER_THAN',x,.004),mth(t,'LESS_THAN',x,.996)),mth(t,'MULTIPLY',mth(t,'GREATER_THAN',y,.004),mth(t,'LESS_THAN',y,.996))); de=mth(t,'MULTIPLY',de,mth(t,'LESS_THAN',z,.13)); fa=plage(t,vec('DOT_PRODUCT',g.outputs['Vector'],n),.10,.32,0,1)
        v=uv_(t,mth(t,'ADD',mth(t,'MULTIPLY',x,.5),.5*(case%2)),mth(t,'ADD',mth(t,'MULTIPLY',y,.5),.5*(1-case//2))); w=mth(t,'MULTIPLY',mth(t,'MULTIPLY',rgb_(t,image_(t,f,v,brut=True))[0],de),mth(t,'MULTIPLY',fa,mth(t,'MULTIPLY',use,(f_ or [force])[0]))); k=mixc(t,w,k,co)
    L(t,k,b); return m
def normales_(o):
    """la normale au repos, gardée sur chaque point : le pochoir doit savoir ce qui le regarde"""
    me=o.data; n=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('normal',n); me.attributes.new('nrepos','FLOAT_VECTOR','POINT').data.foreach_set('vector',n); return o
ENCRE,GUEDE,SANG=(.012,.036,.098),(.010,.050,.165),(.120,.012,.008)
def muscles_(m,force=1.):
    """le corps sec d'un homme du froid : les fibres sous la peau, les veines, la crasse dans les creux, les pores"""
    t=m.node_tree; p=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED'); b=p.inputs['Base Color']; k=b.links[0].from_socket; k=creuse(t,k,.11,.62*force,(.110,.040,.022)); k=creuse(t,k,.035,.60*force,(.070,.022,.012)); c_=t.nodes.new('ShaderNodeAttribute'); c_.attribute_name='creux'; k=mixc(t,mth(t,'MULTIPLY',c_.outputs['Fac'],.80*force),k,mixc(t,1.,k,(.30,.17,.13),'MULTIPLY')); k=mixc(t,plage(t,bruitr(t,11,5,rug=.7),.46,.70,0,.42),k,mixc(t,1.,k,(.60,.44,.36),'MULTIPLY')); L(t,k,b); relief(t,p,(bruitr(t,26,3,(2.6,1.,.7),.6),.40*force,.0060),(bruitr(t,130,3,rug=.7),.30*force,.0016)); return m
def sculpte_torse(A,o,force=1.):
    """les muscles d'un homme sec, taillés dans la peau : pectoraux, tablettes, dentelés, épaules et biceps ; l'attribut « creux » dit où l'ombre se loge"""
    import bmesh; ep,zc=A['mes']['ep'],A['mes']['zc']; k_=A['kx']; bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); lo,hi=zc-.12,ep+.055
    for _ in range(2 if FIN else 1): bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if all(lo<v.co.z<hi+.02 for v in e.verts)],cuts=1,use_grid_fill=True)
    bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if lo+.03<v.co.z<hi-.02 and not v.is_boundary],factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True); bm.normal_update(); Q=np.array([v.co for v in bm.verts]); N=np.array([v.normal for v in bm.verts]); g=lambda u,w:np.exp(-(u/w)**2)
    x,z=np.abs(Q[:,0])/k_,Q[:,2]; av=st(-N[:,1],.05,.45)*st(z,zc-.10,zc-.05)*(1-st(z,ep-.01,ep+.03))*(1-st(x,.165,.19)); zp=ep-.158+.034*np.clip((x-.080)/.075,-1.2,1.3)**2; bas=1-st(z,zp-.006,zp+.004)
    sous=g(z-zp,.0065)*st(x,.010,.030)*(1-st(x,.140,.160)); st_=g(x,.0065)*st(z,zc-.09,zc-.04)*(1-st(z,ep-.03,ep+.0)); xs=.071-.012*np.clip((z-zc)/.18,0,1); semi=.75*g(x-xs,.0070)*bas; rg=np.zeros(len(x))
    for q in(.212,.268,.326,.384): rg=np.maximum(rg,g(z-(ep-q)-.35*np.clip(x-.02,0,1),.0050)*(1-st(x,xs-.012,xs)))
    rg*=.85*bas; dn=(z+.75*(x-.10)-(ep-.300))/.034; de=.65*np.clip(np.cos(2*pi*dn),0,1)**3*st(x,xs+.012,xs+.035)*(1-st(z,zp-.030,zp-.012))*st(z,zc-.01,zc+.04); cr=np.maximum.reduce([sous,st_*.8,semi,rg,de])*av
    d=.0115*g(x-.085,.058)*g(z-(ep-.108),.042)*(1-bas)*av+.0052*bas*st(xs-x,.004,.018)*st(x,.004,.018)*av-.0068*cr
    for c,s_ in(('l',1),('r',-1)):
        a,b=(np.array(A['B']['upperarm_'+c][j]) for j in(0,1)); e=(b-a)/np.linalg.norm(b-a); q=Q-a; t=q@e/np.linalg.norm(b-a); fr=np.array([0,-1.,0]); fr-=e*(fr@e); fr/=np.linalg.norm(fr); la=np.cross(e,fr)*s_; la*=np.sign(la[0]*s_); w=q-np.outer(q@e,e); th=np.arctan2(w@la,w@fr); br=st(t,.16,.30)*(1-st(t,1.0,1.10))*(1-st(np.linalg.norm(w,axis=1),.095,.135))*(Q[:,0]*s_>.13)
        v_=.80*g(t-(.50-.20*np.abs(th-1.15)),.030)*g(th-1.15,1.0); lo_=.70*(g(th-1.35,.13)+g(th+1.0,.15))*st(t,.42,.55); c_=np.maximum(v_,lo_)*br; d+=(.0085*g(th-.25,.75)*g(t-.66,.17)+.0070*g(th-1.15,.8)*g(t-.26,.16))*br-.0060*c_; cr=np.maximum(cr,c_)
    d*=force
    for v,n,h in zip(bm.verts,N,d):
        if h: v.co+=V(tuple(n*h))
    bm.to_mesh(o.data); bm.free(); o.data.attributes.new('creux','FLOAT','POINT').data.foreach_set('value',cr.astype('f4')); [setattr(p,'use_smooth',True) for p in o.data.polygons]; return o
# ---- la dépouille : une tête d'ours brun, gueule ouverte, jetée sur l'épaule gauche
def depouille(A,X,p,cap=52.,pique=8.,roule=-6.,k=.62,poil='ours'):
    """la tête d'ours et son cou ; p : où tombe sa nuque ; cap : vers où elle regarde (0 devant, 90 à sa gauche)"""
    f=f'{CC.S}/perso/gueule.npz'
    if not os.path.exists(f) or os.path.getmtime(f)<os.path.getmtime(BK.__file__): import subprocess; subprocess.check_call([sys.executable,BK.__file__,'gueule'])
    d=np.load(f); P,F,g=d['P'].astype(float),d['F'],d['g']; H=BK.tete_(BK.OURS); J=BK.ouvre_; h3=lambda q,x=0.:P3(x,-q[0],q[1]); n0=h3(H(0,-.02)); ax=h3(H(1.))-h3(H(0.)); pente=math.degrees(math.atan2(-ax[2],-ax[1]))
    T=M.Translation(V(p))@M.Rotation(rad(cap),4,'Z')@M.Rotation(rad(pente-pique),4,'X').inverted()@M.Rotation(rad(roule),4,'Y')@M.Scale(k,4)@M.Translation(V(tuple(-n0))); R=np.array(T.to_3x3()); W=lambda q,x=0.:tuple(T@V(tuple(h3(q,x)))); D=lambda v:nzv(R@np.array(v,float)); O=[]
    Q=(np.c_[P,np.ones(len(P))]@np.array(T).T)[:,:3]; gf=g[F].mean(1); fo,ch=getattr(X,'f_'+poil),X.gueule
    peau_=objet('fondpoil',[tuple(q) for q in Q],[tuple(map(int,t)) for t,a in zip(F,gf) if a>.0075],fo); O.append(peau_); O.append(objet('gueule',[tuple(q) for q in Q],[tuple(map(int,t)) for t,a in zip(F,gf) if a<=.0085],ch))
    ar=nzv(R@np.array([0,1.,.20])); u=(-P[:,1]-H(0)[0])*(H(1)[0]-H(0)[0])/.27+0; ax_=(np.array(H(1))-np.array(H(0))); L2=ax_@ax_; tu=(np.stack([-P[:,1],P[:,2]],1)-np.array(H(0)))@ax_/L2; me=peau_.data; ce=np.array([P[list(f.vertices)].mean(0) for f in me.polygons]); tc=(np.stack([-ce[:,1],ce[:,2]],1)-np.array(H(0)))@ax_/L2; Ti=np.linalg.inv(np.array(T)); t_=lambda C:(lambda c:(np.stack([-c[:,1],c[:,2]],1)-np.array(H(0)))@ax_/L2)((np.c_[C,np.ones(len(C))]@Ti.T)[:,:3])
    lie(peau_,A['arm'],'spine_03'); m=getattr(X,'p_'+poil)
    for a,b,n,l,le,to in((-2,.10,2600,.088,.34,.016),(.02,.42,1700,.042,.30,.010),(.36,.62,1500,.019,.22,.0045),(.56,.95,2600,.0088,.16,.0022)): q=toison(A,peau_,n,m,l,.0021 if l>.03 else .0013,22,tuple(ar),le,touffe=to,gravite=.55 if l>.05 else .12,graine=int(n),zone=lambda C,a=a,b=b:(t_(C)>a)&(t_(C)<b)); O.append(q)
    tp,tf=BK.truffe_ours(); O.append(objet('truffe',[tuple(T@V(tuple(q))) for q in tp],[tuple(map(int,t)) for t in tf],X.truffe))
    pt=lambda q,v,l,r,cx,x=0.:O.append(pointe(P3(*W(q,x)),D(v),l*k,r*k,X.dent,cx))
    for s in(1,-1):
        O+=[boule_('oeil',W(H(.476,.032),s*.1235),.0190*k,X.oeil_b,(1,1,1),3)]
        for h_,e in((.020,1),(-.016,-1)): O.append(maille(tube('paupiere',[W(H(.476+.040*a,.032+h_*(1-a*a)-.006*a),s*(.1300+.006*(1-a*a)-.022*max(a,0))) for a in np.linspace(-1,1,9)],lambda u:.0085*k*(.5+sin(pi*u)),X.truffe,res=2)))
        c0=np.array(H(.10,.150)); axe=D((s*.62,.10,.78)); o=dresse(oreille_n(.150*k,.066*k,.034*k,fo,.015*k),P3(*W(tuple(c0),s*.135))-axe*.030,axe,D((s*.30,-.92,.10))); o=lie(o,A['arm'],'spine_03'); o.name='fondpoil'; O.append(o); O.append(toison(A,o,260,m,.024,.0016,18,tuple(axe),.40,touffe=.007,gravite=.1))
        for q,v,l,r in((H(.900,-.078),(s*.05,-.10,-1),.098,.0175),(H(.965,-.066),(0,-.12,-1),.040,.0100),(H(.985,-.064),(0,-.12,-1),.034,.0095)): x=s*(.046 if l>.09 else .028 if q[0]<H(.98,-.066)[0] else .0105); pt(q,v,l,r,.08,x)
        for t in(.56,.64,.72,.79): pt(H(t,-.084+.012*(t-.56)),(0,-.05,-1),.034,.0150,0.,s*(.080-.08*(t-.56)))
        jd=np.array(J((.60,.4)))-np.array(J((.60,0.))); jd/=np.linalg.norm(jd); hd=(0,-jd[0],jd[1])
        for t,l,r,x in((.885,.086,.0165,.040),(.925,.036,.0095,.024),(.935,.032,.0090,.009),(.52,.032,.0140,.066),(.60,.032,.0140,.062),(.68,.030,.0130,.057),(.75,.026,.0110,.052)): pt(J((t,-.108+.030*(t-.5))),(s*.03,hd[1],hd[2]),l,r,.10 if l>.08 else 0.,s*x)
    la=[]; [la.append([W(J((t,-.100+.055*sin((t-.30)*3.6)-.018*abs(a)**2)),a*.044*(1-max(0,(t-.72)/.16)**2*.75)) for a in np.linspace(-1,1,9)]) for t in np.linspace(.30,.87,14)]; q=grille('langue',la,X.langue); e=q.modifiers.new('e','SOLIDIFY'); e.thickness=.020*k; e.offset=0; O.append(maille(q))
    return [o if o.vertex_groups else lie(o,A['arm'],'spine_03') for o in O]
def oreille_n(l,w,creux,mat,ep,n=13,m=9):
    vs=[]
    for i in range(n):
        t=i/(n-1); r=w*(max(0,1-((t-.52)/.48)**2)**.5 if t>.52 else .82+.18*sin(pi/2*t/.52))+.001
        for j in range(m): h=j/(m-1)*2-1; vs.append((h*r,creux*(1-h*h)*(1-.35*t),l*t))
    o=objet('oreille',vs,[(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j) for i in range(n-1) for j in range(m-1)],mat); s=o.modifiers.new('e','SOLIDIFY'); s.thickness=ep; s.offset=0; return maille(o)
# ---- les fourrures portées
def cape_peau(A,X,poil='ours',haut=1.43,bas=.34,l0=.25,l1=.40,y0=.120,y1=.250,n=4200,long=.085):
    """la peau de bête qui pend dans le dos, son bas en lanières"""
    haut+=A['dz']; l0*=A['kx']; l1*=A['kx']; R=np.random.default_rng(8); N_,m=20,25; g=[]; de=np.interp(np.arange(m),np.arange(0,m+2,2),R.uniform(-.13,.05,len(np.arange(0,m+2,2))))
    for i in range(N_+1):
        s=i/N_; w=l0+(l1-l0)*s**.8; q=[]
        for j in range(m): u=2*j/(m-1)-1; z=haut-(haut-bas+de[j]-.10*abs(u)**3)*s; q.append((u*w,y0+(y1-y0)*s**.6-.120*(abs(u)**2.2)*(1-.40*s)+.020*(.3+s)*sin(u*9+s*1.2),z-.030*(1-s)*abs(u)**2))
        g.append(q)
    po=lambda q:{'spine_03':1-float(st(haut-q[2],.10,.42)),'spine_01':float(st(haut-q[2],.10,.42))*(1-.55*float(st(haut-q[2],.36,.60))),'pelvis':.55*float(st(haut-q[2],.10,.42))*float(st(haut-q[2],.36,.60))}
    o=drape(A,'grandcape',g,getattr(X,'f_'+poil),po,.010); o.name='fondpoil'; return [o,toison(A,o,n,getattr(X,'p_'+poil),long,.0024,26,(0,.10,-1),.24,touffe=.017,gravite=.8)]
def kilt_(A,X,poil='ours',bas=.690,n=3000,long=.120,d=.046,ouvre=.075):
    """le pagne de fourrure, en longues mèches, ouvert devant sur les pans"""
    zc=A['mes']['zc']; r=peau(A,'basque',lambda C,D:(C[:,2]>.40)&~((C[:,1]<0)&(np.abs(C[:,0])<ouvre)),getattr(X,'f_'+poil),d,1,.010,[((0,0,bas),(0,0,1)),((0,0,zc+.030),(0,0,-1))],lisse=3,forme=jupe_(zc,.020,.15,8),groupes=('helper-skirt',)); r.name='fondpoil'; O=[r,toison(A,r,n,getattr(X,'p_'+poil),long,.0025,26,(0,0,-1),.26,touffe=.018)]
    c=bande(A,'fondpoil',(0,0,zc+.050),(0,.06,1),.052,getattr(X,'f_'+poil),d-.004,lambda C,D:(C[:,2]>zc-.12)&(C[:,2]<zc+.20)&(np.abs(C[:,0])<.30),epais=.010,lisse=1); return O+[c,toison(A,c,900,getattr(X,'p_'+poil),.046,.0022,22,(0,0,-1),.62,touffe=.012,gravite=.7,graine=9)]
# ---- la grande hache
def grande_hache(X,l=1.12):
    """la hache à deux mains : un fer large comme une épaule, gravé, qui descend en barbe ; le manche ligaturé de cuir gravé ; le tranchant, blanc de givre"""
    c=[(.016,l-.002),(.10,l+.0),(.19,l+.002),(.270,l+.008),(.318,l+.030),(.322,l-.05),(.308,l-.135),(.272,l-.235),(.212,l-.325),(.204,l-.265),(.166,l-.175),(.112,l-.108),(.06,l-.082),(.016,l-.078)]; f=[(.262,l+.010),(.330,l+.036),(.342,l-.05),(.328,l-.142),(.290,l-.248),(.205,l-.350),(.206,l-.300),(.250,l-.222),(.284,l-.130),(.297,l-.050)]; O=[lame('fer',c,.030,X.fer,.42),lame('fil',f,.0095,X.fil_g,.16)]
    g=[(.030,l-.014),(.10,l-.012),(.19,l-.010),(.262,l-.006),(.284,l-.055),(.270,l-.128),(.236,l-.212),(.206,l-.246),(.176,l-.166),(.118,l-.094),(.062,l-.068),(.030,l-.064)]
    for s in(-1,1): e=lambda x:.0158-.0085*(x/.30)**1.5; o=objet('joue',[(x,s*(e(x)+.0014),q) for x,q in g],[tuple(range(len(g)))[::-s]],X.g_hache,False); bro_(o,[((v.co.x-.02)/.275,(v.co.z-l+.255)/.262) for v in o.data.vertices]); O.append(o)
    O+=[boite('douille',-.036,.032,-.026,.026,l-.088,l+.004,X.fer,.009),boite('talon',-.060,-.030,-.020,.020,l-.066,l-.018,X.fer,.008),tube('manche',[(.004*sin(z*5),0,z) for z in np.linspace(-.06,l+.030,16)],lambda u:.0205*(1.05-.10*u),X.manche_h,res=3),revolution('pommeau',[(.001,-.092),(.024,-.086),(.028,-.066),(.022,-.050)],X.acier,18),revolution('bout',[(.020,l+.004),(.026,l+.010),(.025,l+.034),(.012,l+.044),(.001,l+.046)],X.acier,18)]
    O+=[tube('gaine',[(.004*sin(z*5),0,z) for z in np.linspace(a,b,int((b-a)*150))],lambda u,q=(b-a):.0232+.0013*sin(u*q*330),X.cuirn,res=2) for a,b in((-.02,.40),(.52,.86))]
    O+=[tube('lacet',[(cos(k*2*pi*(z-a)*8+pi*j)*.0252,sin(k*2*pi*(z-a)*8+pi*j)*.0252,z) for z in np.linspace(a,b,60)],.0030,X.lien,res=1) for a,b in((.54,.84),) for k in(1,-1) for j in(0,1)]+[revolution('virole',[(.018,z-.012),(.0275,z-.008),(.0275,z+.008),(.018,z+.012)],X.acier,18) for z in(.41,.51,.87,l-.105)]
    return _joint('pic',O)
# ---- le berserker
def berserker_nor(X):
    matieres_boreens(X); cl=1. if FIN else 1.75; X.f_ours=etoffe('fondpoil_ours',(.060*cl,.044*cl,.034*cl),.6,.95,ombre=(.55,.53,.50),ech=22); X.f_ours.name='fondpoil'; X.p_ours=toison_m('poil_ours',(.092*cl,.070*cl,.054*cl)); X.gueule=m_uni('gueule-n',(.165,.030,.028),.30,0,.35,9); X.langue=m_uni('langue-n',(.30,.075,.070),.28,0,.25,12); X.truffe=m_uni('truffe-n',(.014,.012,.012),.34); X.dent=cuir_('dent-n',(.62,.50,.33),.30,.35,.4); X.oeil_b=m_uni('oeil-b',(.022,.012,.006),.05,0,.3)
    X.fil_g=givre_(metal_('fil_gn',(.72,.76,.80),.24,.15,martele=.08,vieux=.3),-1.,-.9,.80,.02); X.cuir2=cuir_('cuir2_n',(.072,.033,.016),.52,.6); X.gris_l=feutre_(etoffe('gris_l',(.052,.050,.054),1.3,ombre=(.35,.35,.40),ech=9,rug=.95)); X.laine_p=feutre_(etoffe('laine_p',BLEU_N,1.2,ombre=(.28,.30,.42),ech=9,rug=.95)); X.laine_g=borde_uv(feutre_(etoffe('laine_g',BLEU_N,1.,ombre=(.28,.30,.42),ech=9))); X.equipe+=[X.laine_p,X.laine_g]; chat=poil_('chatain-b',(.150,.088,.046))
    A=corps_nor(X,1.22,.44,'nor-guerrier'); A['mes']['zc']-=.066; zc,ep=A['mes']['zc'],A['mes']['ep']; B_=A['B']; dz=A['dz']; H=[]
    for c,k in(('l',1),('r',-1)): a,b=np.array(B_['upperarm_'+c][0]),np.array(B_['upperarm_'+c][1]); e=nzv(a-b); H.append((tuple(a+(b-a)*.62),(k*.45,-.85,.30),tuple(e),.064,.082,1 if k>0 else 0,ENCRE)); a,b=np.array(B_['lowerarm_'+c][0]),np.array(B_['lowerarm_'+c][1]); e=nzv(a-b); H.append((tuple(a+(b-a)*.16),(k*.45,-.85,.30),tuple(e),.055,.036,2,ENCRE))
    q=place(A,INFO['nor-guerrier']['milieu'],INFO['nor-guerrier']['oeil'][0]); H+=[((.092,-.12,ep-.105),(.25,-1,.18),(0,0,1),.066,.066,0,ENCRE),((-.090,-.12,ep-.100),(-.25,-1,.18),(0,0,1),.052,.052,0,ENCRE),((.088,-.10,zc+.150),(.40,-1,.0),(.12,0,1),.066,.120,1,ENCRE),(tuple(q),(0,-1,.05),(0,0,1),.084,.084,3,GUEDE,.62)]
    X.chair=tatoue(muscles_(X.chair),H); O=[normales_(sculpte_torse(A,peau(A,'peau',lambda C,D:C[:,2]>-1,X.chair)))]
    O+=molletieres(A,X,'gris',.425,1300)
    for c_,k in(('l',1),('r',-1)): yt=(B_['calf_'+c_][0][1]+B_['foot_'+c_][0][1])/2; r_=bande(A,'fondpoil',(k*abs(B_['foot_'+c_][0][0]),yt,.150),(0,.30,1),.085,X.f_gris,.034,(lambda k:lambda C,D:pied_(C,D)&(C[:,0]*k>0)&(C[:,2]<.36))(k),epais=.008,lisse=2); O+=[r_,toison(A,r_,520,X.p_gris,.066,.0021,20,(0,-.15,-1),.36,touffe=.012,graine=5+k)]
    X.laine_c=feutre_(etoffe('laine_c',BLEU_N,1.25,ombre=(.28,.30,.42),ech=11,rug=.96)); X.equipe.append(X.laine_c); T=tunique_n(A,X,X.laine_c,bas=.572,manches=None,d=.022,evase=.16,amp=.045); O+=T; B=appui([T[0]]); K=kilt_(A,X); O+=K; Bk=B+appui([K[0]])
    O+=[pan_brode(A,X,Bk,.455,X.laine_p,.062,x0=.020,ec=.020,evase=.18),galon_pend(A,X,Bk,.420,.024,-.012,ec=.034)]+lambrequins(A,X,Bk,(-76,-66,-54,-128,-140),zh=zc-.006,long_=.34,dem=.022,mat=X.cuir2,bord=X.cuir,ec=.020,clou=False)
    O+=ceinture_n(A,X,Bk,angles=(-104,-60),long_=.19,disque=.064,d=.066,larg=.070)+brassards_n(A,X,poil='ours',k0=.30,n=520)
    c=col_n(A,X,'ours',10,.105,.345,1.330,1.200,ouvre=.128,d=.040); jette(c[1:]); O+=[c[0],toison(A,c[0],3900,X.p_ours,.105,.0024,26,(0,-.12,-1),.42,zone=lambda C:~((C[:,0]>.09)&(C[:,2]>ep-.12)&(C[:,1]<.06))),toison(A,c[0],1500,X.p_ours,.052,.0021,24,(.2,.25,-1),.40,graine=3,zone=lambda C:(C[:,0]>.0)&(C[:,2]>ep-.10))]+cape_peau(A,X)+depouille(A,X,(.090,.070,ep+.172),cap=60.,pique=1.,k=.72)
    O+=visage(A,X)+BP.barbe(A,X,chat,1.05,tresse=True)+[longs(A,X,chat,long=.21,front=78,n=900 if FIN else 190,fin_=-20,dehors=.046,onde=.018,monte=.016,ecart=.013)]; q_=BP._lieu(A); s=BP._ech(A)
    for k in(1,-1): P_=BP.lisse_([q_(k*a,z,p) for a,z,p in((92,365,1722),(104,440,1690),(100,530,1662),(92,640,1640),(88,740,1632))],50); O+=BP.natte(A,'tresse',P_,np.tile(P3(0,-1,.1),(50,1)),lambda u:s*np.interp(u,[0,.2,.8,1],[12,16,14,7]),chat,pas=4.2,dens=.6,graine=20+k,fous=.12); O+=[x for i in(20,42) for x in BP.bague(A,X,P_[i],P_[i-1]-P_[i+1],15.5*s,9*s)]
    A['outils']={'pic':grande_hache(X)}; A['O']=O; return A
