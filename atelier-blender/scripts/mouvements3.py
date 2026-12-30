# mouvements3.py : les gestes à cheval. Le cavalier garde les poses des fantassins, dites comme s'il était debout ; `porte` l'assied :
# le creux de la selle sous le bassin, les pieds dans les étriers, les rênes dans la main gauche, et son dos absorbe le mouvement du cheval.
from mouvements2 import *; from mouvements import _chute; import allures as AL
SQ=AL.Squelette(); SIEGE=Vv(0,-.150,1.590); ETRIER=Vv(.372,-.300,.843); GARROT=Vv(0,-.50,1.74); ECHELLE=.95
def porte(C,q,geste,absorbe=.65,leve=0.,recul=0.,renes=True,cape=(6,10,12),**kw):
    """q : pose du cheval ; geste(p) -> (p, D, ph) : la pose du cavalier, à qui l'on donne les étriers"""
    Dh,ph=SQ.pose(q); Rt=Dh['pelvis']; o=SQ.B['pelvis'][0]; monde=lambda x:ph+Rt@(np.array(x,float)-o); B=C.B; ta,ro=q.get('tangage',0),q.get('roulis',0); R=rz(q.get('lacet',0))@ry(ro*(1-absorbe))@rx(ta*(1-absorbe)); fourche=B['thigh_l'][0][2]-.070
    T=monde(SIEGE)-R@Vv(0,(B['thigh_l'][0][1])*1.-recul,fourche-leve); p=dict(kw)
    for c,sg in(('l',1),('r',-1)):
        S_=R.T@(monde(ETRIER*[sg,1,1])-T); b=B['ball_'+c][0]; p['pied_'+c]=(S_[0]-b[0],S_[1]-b[1],S_[2]+.006,14*sg,0); p['genou_'+c]=(.62*sg,-1,.30)
    p,D,h=geste(p); P0=C.place(D,h); W=lambda x:T+R@np.array(x,float); rot_=lambda x:tuple(R@np.array(x,float))
    main=C.place(D,h)['hand_l']+D['hand_l']@(C.main['l']['f']*C.main['l']['L']*.8); p=dict(p); p['renes']=W(main) if renes else monde(GARROT)
    D={k:R@v for k,v in D.items()}; h=W(h)
    if 'outil' in p: p['outil']=(tuple(W(p['outil'][0])),rot_(p['outil'][1]))
    if 'tranchant' in p: p['tranchant']=rot_(p['tranchant'])
    if 'pose_outils' in p: p['pose_outils']={k:(W(v[0]),*(R@np.array(x,float) for x in v[1:])) for k,v in p['pose_outils'].items()}
    if 'cape1' in B:
        s=D['spine_03']; y=degrees(np.arctan2(s[1,0],s[0,0])); a=0
        for i in range(3): a=cape[i]+getattr(C,'cape_plus',0)*(cape[i]<40); D[f'cape{i+1}']=rz(y*.8)@rx(a)
    p['cheval']=q; return p,D,h
# ---- le cheval arrêté : les sabots restent plantés, le corps vit au-dessus
POSE_SABOTS=dict(av_l=.05,av_r=-.04,ar_l=-.10,ar_r=.07)
def debout(q,places=POSE_SABOTS,leve={}):
    """leve : {membre: (avancé, haut, talon, genou plié)} pour un sabot en l'air"""
    q={'z':0.,'s':0.,'tangage':0.,'rein':0.,'bassin':0.,**q}; V_=AL.repere_tronc(q); M={}; th=q['tangage']
    for m,dx in places.items():
        g,c=m[:2],m[-1]; A=AL.AV if g=='av' else AL.AR; ds,dz,h,ka=leve.get(m,(0,0,0,0)); toe=A['pince']+complex(dx+ds,dz)
        if g=='av': r=AL.avant(V_(toe),h-th,h*.6-th,ka,-28*(dx+ds)); M.update({f'{k}_{c}':r[k] for k in('omoplate','bras','avbras','canon_av','paturon_av','sabot_av')})
        else: H,be=AL.hanche(q); r=AL.arriere(V_(toe),h-th,h*.6-th,H,be); M.update({f'{k}_{c}':r[k] for k in('cuisse','jambe','canon_ar','paturon_ar','sabot_ar')})
    q['membres']=M; return q
def souffle(t,amp=1.,tete=0.):
    """au repos : la respiration, le chanfrein qui oscille, une oreille qui tourne, la queue qui chasse les mouches"""
    s,c=sin(2*pi*t),cos(2*pi*t); k=lisse_(t,.52,.60)*(1-lisse_(t,.72,.84)); f=lambda d:sin(2*pi*(t-d))
    return debout(dict(z=-.012+.004*s,tangage=.3*s,roulis=.5*c,cou=(6+1.5*s+tete,3+1.5*f(.05),-1+1.5*f(.1)),cou_l=(1.5*c,2*f(.2),2*f(.3)),tete=2+3*f(.18)-6*k,tete_l=4*f(.3),oreille=(2+3*s-26*k*0,4+30*lisse_(t,.18,.26)*(1-lisse_(t,.36,.46))),queue=(9,-1,-3,-2),queue_l=(9*f(.0)*amp,11*f(.09)*amp,14*f(.18)*amp,16*f(.27)*amp),crin=2+2*f(.1)))
# ---- les assiettes
RENE=lambda dz=0.,dy=0.,dx=0.:('va',Vv(.055+dx,-.235+dy,1.085+dz),(-.30,-.92,-.25),(-.80,.30,-.45),(56,74,50))      # le poing gauche sur les rênes, au-dessus du pommeau
def trot_(C,t,geste,**k):
    """trot enlevé : le bassin quitte la selle un temps sur deux"""
    w=2*pi*t; q=AL.pose_allure('trot',t); e=max(0,sin(w+.35))**1.3; return porte(C,q,geste,absorbe=.8,leve=.055*e,recul=-.025*e,bassin_r=(7+4*e,.6*sin(w),0),dos=(3+2*sin(w+.9),-.6*sin(w),0),regard=(5,0,0),coude_l=(.62,.35,-.75),main_l=RENE(.012*sin(2*w)-.03*e,-.02*cos(2*w)),**k)
def galop_(C,t,geste,**k):
    """galop : le cavalier est en suspension, penché sur l'encolure, les mains suivent la bouche"""
    a=2*pi*(t-.17); q=AL.pose_allure('galop',t); return porte(C,q,geste,absorbe=.85,leve=.075+.022*cos(a+2.2),recul=.05,cape=(58+7*sin(a+1.),72+10*sin(a+.2),80+13*sin(a-.6)),bassin_r=(23+3*cos(a),0,0),dos=(14-3*cos(a),0,0),regard=(6,0,0),coude_l=(.60,.40,-.70),main_l=RENE(-.05+.03*cos(a),-.13-.035*cos(a)),**k)
# ---- le cavalier lourd
EPEE_HAUT=dict(outil_p=(-.300,-.215,1.130),outil_a=(78,-20),prise_r=0.,tranchant=(0,-1,-.3),montre=('epee',),coude_r=(-.55,.50,-.65))
def _ep(p,**k): p={**p,**EPEE_HAUT,**k}; p['montre']=('epee',); return G_manche(p)
from gestes import manche as G_manche
def _pose(C): return lambda p:(p,*C.pose(p))
def trot_epee(C,t):
    w=2*pi*t; return trot_(C,t,lambda p:(lambda p:(p,*C.pose(p)))(_ep(p,outil_p=(-.300,-.225+.012*sin(2*w),1.120+.012*cos(2*w)),outil_a=(74+4*sin(2*w-.8),-18))))
def repos_epee(C,t):
    s=sin(2*pi*t); c=cos(2*pi*t); return porte(C,souffle(t),lambda p:(lambda p:(p,*C.pose(p)))(_ep(p,outil_p=(-.310,-.205,1.118+.004*s),outil_a=(80+1.2*s,-26))),bassin_r=(2,0,0),dos=(1+1.5*s,.5*c,-4),regard=(3,0,8*sin(2*pi*t+1)),main_l=RENE(),coude_l=(.62,.35,-.75))
COUP=[(0,dict(outil_p=(-.300,-.215,1.130),outil_a=(78,-20),dos=(1,0,-6),bassin_r=(2,0,0))),
 (.24,dict(outil_p=(-.300,.080,1.640),outil_a=(52,150),dos=(-10,-3,-26),bassin_r=(-3,0,-3),coude_r=(-.85,.15,.45),tranchant=(0,-.6,1))),
 (.34,dict(outil_p=(-.300,-.150,1.700),outil_a=(74,60),dos=(-2,-1,-16),coude_r=(-.85,.05,.45),tranchant=(0,-1,.2))),
 (.45,dict(outil_p=(-.245,-.560,1.240),outil_a=(6,-2),dos=(18,-6,10),bassin_r=(9,-2,3),coude_r=(-.80,.30,-.20),tranchant=(0,-.2,-1))),
 (.54,dict(outil_p=(-.255,-.500,.985),outil_a=(-38,-6),dos=(23,-9,14),bassin_r=(11,-3,3),coude_r=(-.75,.40,-.40),tranchant=(0,-.4,-1))),
 (.76,dict(outil_p=(-.350,-.330,1.020),outil_a=(28,-34),dos=(9,-3,-2),bassin_r=(5,0,0),coude_r=(-.6,.5,-.6),tranchant=(0,-1,-.3)))]
def _cheval_charge(t,f=courbe([(0,dict(z=-.012,s=0.,tangage=0.,cou=(5.,2.,0.),tete=0.,oreille=6.,crin=3.)),(.24,dict(z=-.030,s=-.050,tangage=-2.6,cou=(-5.,-3.,0.),tete=12.,oreille=22.,crin=10.)),(.46,dict(z=-.055,s=.070,tangage=2.6,cou=(11.,5.,1.),tete=-6.,oreille=34.,crin=22.)),(.60,dict(z=-.045,s=.062,tangage=2.0,cou=(8.,4.,0.),tete=2.,oreille=30.,crin=6.)),(.80,dict(z=-.020,s=.015,tangage=.5,cou=(5.,2.,0.),tete=4.,oreille=14.,crin=0.))])):
    q=f(t); w=2*pi*t; q.update(queue=(16+8*sin(w-.6),2+8*sin(w-1.2),-4+8*sin(w-1.8),-4+8*sin(w-2.4)),queue_l=(8*sin(w),9*sin(w-.5),10*sin(w-1.),11*sin(w-1.5))); u=lisse_(t,.12,.24)*(1-lisse_(t,.36,.45)); return debout(q,dict(av_l=.08,av_r=-.02,ar_l=-.12,ar_r=.06),{'av_l':(.10*u,.17*u,34*u,70*u)} if u>.01 else {})
def coup_cheval(C,t,f=courbe([(a,{**EPEE_HAUT,'montre':0.,'regard':(8,0,0),**p}) for a,p in COUP])):
    e=f(t); e.pop('montre'); return porte(C,_cheval_charge(t),lambda p:(lambda p:(p,*C.pose(p)))(G_manche({**p,**e,'montre':('epee',)})),leve=.05*float(np.exp(-((t-.42)/.12)**2)),main_l=RENE(.02,-.03*sin(2*pi*t)),coude_l=(.62,.35,-.75))
def _cheval_touche(t,f=courbe([(0,dict(z=-.012,s=0.,tangage=0.,cou=(6.,3.,0.),tete=0.,oreille=4.,crin=2.)),(.28,dict(z=-.060,s=-.075,tangage=-3.2,cou=(-13.,-7.,-4.),tete=22.,oreille=40.,crin=20.)),(.60,dict(z=-.030,s=-.020,tangage=1.2,cou=(7.,4.,2.),tete=-4.,oreille=20.,crin=-6.)),(1,dict(z=-.012,s=0.,tangage=0.,cou=(6.,3.,0.),tete=0.,oreille=4.,crin=2.))],False)):
    q=f(t); k=float(np.exp(-((t-.35)/.22)**2)); q.update(queue=(9+22*k,-1+8*k,-3,-2),queue_l=(12*k,14*k,10*k,8*k),cou_l=(5*k,4*k,3*k)); return debout(q)
RECUL=[(0,dict(bassin_r=(2,0,0),dos=(1,0,-4),regard=(3,0,3))),(.28,dict(bassin_r=(-7,3,4),dos=(-17,7,12),regard=(-9,7,20))),(.6,dict(bassin_r=(5,1,0),dos=(12,2,2),regard=(13,2,8))),(1,dict(bassin_r=(2,0,0),dos=(1,0,-4),regard=(3,0,3)))]
def touche_cheval(outil):
    f=courbe(RECUL,False)
    def g(C,t): return porte(C,_cheval_touche(t),lambda p:outil(C,p,t),main_l=RENE(),coude_l=(.62,.35,-.75),**f(t))
    return g
def _ep_touche(C,p,t): k=float(np.exp(-((t-.32)/.2)**2)); p=_ep(p,outil_p=(-.310-.10*k,-.205+.13*k,1.118+.02*k),outil_a=(80-26*k,-26-30*k)); return (p,*C.pose(p))
# ---- la chute : le cheval plie les antérieurs, s'agenouille, se couche sur le flanc ; le cavalier est jeté de côté
RAY={'pelvis':.30,'bassin':.27,'rein':.29,'cou1':.17,'cou2':.12,'cou3':.10,'tete':.085}
CHUTE=[(0,dict(z=-.012,s=0.,tangage=0.,roulis=0.,cou=(5.,2.,0.),tete=0.,rein=0.,bassin=0.,cou_l=(0.,0.,0.))),
 (.14,dict(z=-.05,s=-.03,tangage=-5.,roulis=-2.,cou=(-16.,-9.,-5.),tete=24.,rein=0.,bassin=4.)),
 (.34,dict(z=-.42,s=.12,tangage=13.,roulis=10.,cou=(-6.,-6.,-4.),tete=14.,rein=2.,bassin=2.)),
 (.52,dict(z=-.72,s=.22,tangage=7.,roulis=42.,cou=(4.,-2.,-2.),tete=6.,rein=2.,bassin=2.,cou_l=(-4.,-4.,-4.))),
 (.70,dict(z=-.96,s=.26,tangage=2.,roulis=82.,cou=(8.,4.,2.),tete=2.,rein=0.,bassin=0.,cou_l=(4.,5.,5.))),
 (.80,dict(roulis=86.,cou=(10.,5.,3.),tete=4.,cou_l=(-3.,-5.,-5.))),
 (1,dict(z=-.98,s=.27,tangage=1.,roulis=88.,cou=(12.,7.,4.),tete=8.,rein=0.,bassin=0.,cou_l=(3.,4.,5.)))]
PLIE=[(0,(0,0,0,0,0, 0,0,0,0)),(.14,(-2,0,-4,14,6, -4,10,-10,6)),(.34,(-6,14,-48,118,40, -26,58,-52,24)),(.52,(-4,10,-40,96,40, -20,50,-46,30)),(.70,(0,2,-14,40,30, -4,22,-20,26)),(.80,(2,0,-4,24,26, 4,12,-10,24)),(1,(3,0,0,18,26, 8,8,-6,24))]
def _cheval_tombe(t):
    if not hasattr(_cheval_tombe,'f'): _cheval_tombe.f=courbe(CHUTE,False); _cheval_tombe.m=courbe([(a,dict(v=tuple(map(float,b)))) for a,b in PLIE],False)
    q=_cheval_tombe.f(t); M={}
    for c,d in(('l',-.03),('r',.03)):
        v=_cheval_tombe.m(min(1,max(0,t+d*sin(pi*t))))['v']; k=1 if c=='l' else .82; M.update({n+c:x*k for n,x in zip(('omoplate_','bras_','avbras_','canon_av_','paturon_av_','cuisse_','jambe_','canon_ar_','paturon_ar_'),v)}); M['sabot_av_'+c]=M['sabot_ar_'+c]=8*lisse_(t,.1,.4)
    e=lisse_(t,.45,.75); q['ecart']={'bras_r':-13*e,'cuisse_r':-15*e,'bras_l':-4*e,'cuisse_l':-5*e}
    q.update(membres=M,oreille=10+24*lisse_(t,0,.2),crin=30*e,queue=(9+16*sin(pi*min(1,t*1.4)),-1,-3,-2),queue_l=(-10*e,-12*e,-12*e,-10*e)); D,ph=SQ.pose(q); P=SQ.place(D,ph); z=[P[n][2]-r for n,r in RAY.items()]+[(P[n]+D[n]@(SQ.B[n][1]-SQ.B[n][0]))[2]-(.004 if n.startswith('sabot') else .05) for n in SQ.B if n.startswith(('sabot','canon','avbras','jambe','tete'))]; q['z']-=min(z) if t>.1 else max(0,min(z))*0+min(0,min(z)); return q
def mourir_cheval(quoi,c='r',prise=0.,demi=.6):
    """le cavalier quitte la selle vers la gauche du cheval, roule et reste au sol ; l'arme lui échappe"""
    M_={}
    def g(C,t):
        if id(C) not in M_:
            L_=_chute(C,13); [C.doigts(D,c,(58,78,52)) for D,_ in L_]; M_[id(C)]=L_
        q=_cheval_tombe(t); a=lisse_(t,.20,.62); p,D0,h0=porte(C,q,_pose(C),bassin_r=(4+10*t,8*lisse_(t,0,.3),0),dos=(-8*lisse_(t,0,.15)+22*lisse_(t,.12,.4),6*a,8*a),regard=(14,6,8),main_l=RENE(),main_r=('pend',30,20,60)); D1,h1=M_[id(C)][min(12,int(round(lisse_(t,.05,1.)*12)))]; Y=rz(62); D1={k:Y@v for k,v in D1.items()}; h1=Y@np.array(h1)+Vv(.98,-.42,0)
        D={k:slp(D0.get(k,np.eye(3)),D1.get(k,np.eye(3)),a) if a<1 else D1.get(k,np.eye(3)) for k in set(D0)|set(D1)}; h=h0*(1-a)+h1*a+Vv(0,0,.16*sin(pi*a)); 
        if a>.3: L2=G_au_sol(C,[(D,h)])[0]; h=np.array([h[0],h[1],max(h[2]*(1-a)+L2[1][2]*a,L2[1][2])])
        for i in(1,2,3):
            if f'cape{i}' in C.B: D[f'cape{i}']=D['spine_03']@rx(14-6*i) if a>.5 else slp(D0[f'cape{i}'],D['spine_03'],a)
        g_,hh=en_main(C,D,h,c); r=quoi(C,t,D,h,g_,nz(np.array(hh,float)),D['hand_'+c]@C.main[c]['n'],prise)[0]; r=dict(r); r['cheval']=q; Dh,phh=SQ.pose(q); r['renes']=phh+Dh['pelvis']@(GARROT-[0,0,.10]-SQ.B['pelvis'][0]); return r,D,h
    return g
from gestes import au_sol as G_au_sol
def couchee(p,q,n,long_=0.):
    """une arme lâchée : elle suit la main, puis se couche dans l'herbe"""
    return p
def _epee_tombee(C,t,D,ph,g,h,n,prise):
    k=lisse_(t,.45,.66); o=g*(1-k)+Vv(1.05,-1.10,.030)*k; d=nz(h*(1-k)+Vv(.75,-.62,.015)*k); return dict(montre=('epee',),outil=(tuple(o),tuple(d)),tranchant=(.2,.3,1) if k>.5 else (0,-1,-.3)),D,ph
def _lance_ch_tombee(C,t,D,ph,g,h,n,prise):
    k=lisse_(t,.40,.66); d=nz(h*(1-k)+Vv(-.42,-.90,.012)*k); o=(g-h*prise)*(1-k)+Vv(-.45,.55,.030)*k; o[2]=max(o[2],.03-min(0,d[2]*2.2)); return dict(montre=('lance','flamme'),outil=(tuple(o),tuple(d)),tranchant=(0,0,1),bande=.5),D,ph
def _arc_ch_tombe(C,t,D,ph,g,h,n,prise):
    p={}; k=lisse_(t,.42,.66); g=np.array(g)*(1-k)+Vv(1.15,-1.05,.030)*k; h=nz(h*(1-k)+nz(Vv(.7,-.7,0))*k); return tenir_arc(p,g,h,nz(Vv(0,-.3,-1)*(1-k)+Vv(-.7,-.7,.02)*k)),D,ph
# ---- l'éclaireur
def _la(C,p,t,main,hampe,prise=.98): p=dict(p); p.update(main=main,hampe=hampe,prise_r=prise,epaule=.15,coude_r=p.get('coude_r',(-.60,.50,-.60))); r=lance(C,p); r[0]['montre']=('lance','flamme'); r[0]['bande']=.5+.5*sin(2*pi*t*2); return r
def galop_lance(C,t): a=2*pi*(t-.17); return galop_(C,t,lambda p:_la(C,p,t,(-.330,-.140+.03*cos(a),1.02+.018*sin(a+.6)),(17+3.5*sin(a),-3.,),.92))
def repos_lance(C,t):
    s=sin(2*pi*t); c=cos(2*pi*t); return porte(C,souffle(t),lambda p:_la(C,p,t,(-.345,-.235,1.13+.004*s),(84+.8*s,-10),.98),cape=(7+2*s,10+3*sin(2*pi*t-.8),12+4*sin(2*pi*t-1.6)),bassin_r=(2,0,0),dos=(1+1.5*s,.5*c,-3),regard=(1,0,16*sin(2*pi*t+.8)),main_l=RENE(),coude_l=(.62,.35,-.75))
PIQUE_C=[(0,dict(main=(-.335,-.150,1.090),hampe=(16.,-3.),bassin_r=(4,0,0),dos=(3,0,-8),prise_r=.92)),
 (.26,dict(main=(-.360,.230,1.240),hampe=(-2.,-2.),bassin_r=(-3,0,-2),dos=(-6,-2,-26),coude_r=(-.70,.70,.05))),
 (.44,dict(main=(-.235,-.520,1.180),hampe=(-17.,1.),bassin_r=(12,-2,3),dos=(20,-5,14),coude_r=(-.80,.25,-.10))),
 (.55,dict(main=(-.225,-.545,1.150),hampe=(-19.,1.),bassin_r=(13,-2,3),dos=(22,-6,15),coude_r=(-.80,.25,-.15))),
 (.78,dict(main=(-.330,-.210,1.080),hampe=(6.,-3.),bassin_r=(6,0,0),dos=(7,0,-4),coude_r=(-.60,.50,-.60)))]
def piquer_cheval(C,t,f=courbe([(a,{'regard':(9,0,0),'coude_r':(-.60,.50,-.60),**p}) for a,p in PIQUE_C])):
    e=f(t); m,h,pr=e.pop('main'),e.pop('hampe'),e.pop('prise_r'); w=2*pi*t; return porte(C,_cheval_charge(t),lambda p:_la(C,{**p,**e},t,m,h,pr),leve=.05*float(np.exp(-((t-.44)/.14)**2)),cape=(16+12*sin(w-1.4),22+16*sin(w-2.),26+18*sin(w-2.6)),main_l=RENE(.02,-.03*sin(w)),coude_l=(.62,.35,-.75))
def _la_touche(C,p,t): k=float(np.exp(-((t-.32)/.2)**2)); return _la(C,p,t,(-.345-.07*k,-.235+.10*k,1.13+.03*k),(84-22*k,-10-40*k),.98)
# ---- l'archer monté : l'arc dans la main gauche avec les rênes ; il tire debout sur les étriers, l'arc incliné par-dessus l'encolure
_AC=dict(bassin_r=(2,0,0),dos=(3,0,-6),regard=(4,0,2),G=(.150,-.330,1.130),vise=(-26,8),penche=-46.,tire=.150,wd=(-.30,-.10,1.00),fd=(.18,-.62,-.78),nd=(1,.1,0),ferme=26.,coude_r=(-.6,.55,-.6),coude_l=(.70,.30,-.60),epaule=.18)
TIR_C=[(0,{}),
 (.13,dict(dos=(-1,2,-20),G=(.13,-.44,1.22),vise=(-14,7),penche=-36.,wd=(-.235,.115,1.60),fd=(.30,.55,-.55),nd=(.55,.10,.75),ferme=22.,coude_r=(-.85,-.10,.55))),
 (.20,dict(wd=(-.235,.10,1.66),ferme=58.)),
 (.34,dict(dos=(2,0,-34),G=(.13,-.52,1.36),vise=(-3,8),penche=-30.,wd=(-.05,-.30,1.36),fd=(.15,-1,.0),nd=(1,.15,0),ferme=60.,coude_r=(-.75,.55,.15))),
 (.42,dict(dos=(1,0,-42),G=(.12,-.55,1.44),vise=(1,8),penche=-28.)),
 (.58,dict(bassin_r=(0,0,-6),dos=(-1,0,-56),regard=(1,0,4),G=(.11,-.585,1.475),vise=(4,8),penche=-28.,tire=PLEIN,coude_r=(-.70,.55,.45))),
 (.675,dict(tire=PLEIN+.005)),
 (.70,dict(tire=.150,wd=(-.215,.115,1.53),fd=(-.25,-.75,.35),nd=(1,-.2,0),ferme=20.)),
 (.78,dict(wd=(-.255,.155,1.52),dos=(-2,0,-54))),
 (.90,dict(bassin_r=(1,0,-2),dos=(1,0,-24),regard=(3,0,2),G=(.14,-.44,1.28),vise=(-14,8),penche=-38.,wd=(-.30,.02,1.18),fd=(.05,-.6,-.75)))]
_tirc=courbe([(a,{**_AC,**p}) if a==0 else (a,p) for a,p in TIR_C])
def tirer_cheval(C,t):
    e=_tirc(t); w=2*pi*t; q=debout(dict(z=-.016-.010*sin(w),tangage=.6*sin(w),cou=(10+3*sin(w-.4),6+2*sin(w-.6),2.),cou_l=(-3.,-3.,-3.),tete=2.,oreille=16.+14*lisse_(t,.3,.5)*(1-lisse_(t,.75,.95)),queue=(10+5*sin(w),0,-3,-3),queue_l=(7*sin(w),9*sin(w-.5),11*sin(w-1.),12*sin(w-1.5)),crin=4*sin(w)),dict(av_l=.05,av_r=-.04,ar_l=-.09,ar_r=.06)); q['roulis']=0.
    return porte(C,q,lambda p:archer_(C,{**p,**e},0 if t<.24 or t>.676 else lisse_(t,.24,.345),0 if t<.17 or t>.676 else 2 if t<.335 else 1),leve=.05*lisse_(t,.05,.45)*(1-lisse_(t,.74,.98)),renes=False)
def repos_arc(C,t): s=sin(2*pi*t); c=cos(2*pi*t); return porte(C,souffle(t),lambda p:archer_(C,{**p,**_AC,'dos':(2+1.5*s,.5*c,-6),'regard':(3,0,14*sin(2*pi*t+.8)),'G':(.150,-.330,1.130+.005*s),'wd':(-.29,-.13,.965+.004*s)}))
def trot_arc(C,t):
    w=2*pi*t; e=max(0,sin(w+.35))**1.3
    def g(p): p={**{k:v for k,v in p.items() if k not in('main_l','coude_l')},**{k:v for k,v in _AC.items() if k not in('bassin_r','dos','regard')},'G':(.135,-.330-.012*cos(2*w),1.115+.012*sin(2*w)-.02*e),'wd':(-.285,-.12+.03*sin(w),.985-.03*e+.012*sin(2*w))}; return archer_(C,p)
    return trot_(C,t,g)
def _arc_touche(C,p,t): k=float(np.exp(-((t-.32)/.2)**2)); p={a:b for a,b in p.items() if a not in('main_l','coude_l')}; return archer_(C,{**{a:b for a,b in _AC.items() if a not in('bassin_r','dos','regard')},**p,'G':(.150+.10*k,-.330+.06*k,1.130+.08*k),'wd':(-.29-.12*k,-.13,.985+.10*k)})
E_=ECHELLE; ft,fg=AL.ALLURES['trot']['foulee'],AL.ALLURES['galop']['foulee']
TROUPES.update({'eclaireur':dict(corps='eclaireur_a',echelle=E_,gestes={'marche':dict(n=16,duree=.75,f=galop_lance,foulee=fg*E_),'repos':dict(n=12,duree=2.6,f=repos_lance),'attaque':dict(n=12,duree=1.05,f=piquer_cheval,lacher=.44),'touche':dict(n=5,duree=.4,f=touche_cheval(_la_touche),boucle=False),'mort':dict(n=13,duree=1.35,f=mourir_cheval(_lance_ch_tombee,'r',.98),boucle=False)}),
 'cavalier':dict(corps='cavalier_a',echelle=E_,gestes={'marche':dict(n=16,duree=.80,f=trot_epee,foulee=ft*E_),'repos':dict(n=12,duree=2.6,f=repos_epee),'attaque':dict(n=14,duree=1.10,f=coup_cheval,lacher=.47),'touche':dict(n=5,duree=.4,f=touche_cheval(_ep_touche),boucle=False),'mort':dict(n=13,duree=1.35,f=mourir_cheval(_epee_tombee,'r',0.),boucle=False)}),
 'archer-monte':dict(corps='archer_monte_a',echelle=E_,gestes={'marche':dict(n=16,duree=.80,f=trot_arc,foulee=ft*E_),'repos':dict(n=12,duree=2.6,f=repos_arc),'attaque':dict(n=16,duree=1.18,f=tirer_cheval,lacher=.80),'touche':dict(n=5,duree=.4,f=touche_cheval(_arc_touche),boucle=False),'mort':dict(n=13,duree=1.35,f=mourir_cheval(_arc_ch_tombe,'l',0.,.62),boucle=False)})})
