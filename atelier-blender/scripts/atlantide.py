# atlantide.py : l'armée du peuple de la mer, d'après les deux planches de tenues (cinq tenues légères, cinq tenues de combat). Lin bordé de vagues bleues, draps du camp bordés d'or, bronze ancien, cuir, sandales lacées.
# Les motifs viennent de atlantes_motifs.py, les têtes de visages.py (atl-jeune, atl-soldat, atl-veteran, atl-pretresse), les cheveux de atlantes_poils.py.
from boreens2 import *; from boreens import _brode,_joint,_devant,_tour; from soleil import drape,_poids; import atlantes_poils as AP, couture
from tenues2 import mesures_tete,arc_; from cavaliers import carquois_; from troupes_ligues import fronde_,pic_; from arbaletrier import arbalete_; from mages2 import capuche_
BLEU_A=(.0078,.0270,.0980) if FIN else (.012,.064,.320)      # le bleu du camp : profond de près, plus vif en jeu où l'on doit le reconnaître de loin
# ---- les matières
def fils_(m,k=1.):
    """la grosse toile : des fils inégaux, plus gros par endroits, dans les deux sens"""
    t=m.node_tree; p=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED'); b=p.inputs['Base Color']; av=b.links[0].from_socket; g=mth(t,'MAXIMUM',bruitr(t,46,2,(1,1,.035)),bruitr(t,52,2,(.045,.045,1))); L(t,mixc(t,plage(t,g,.52,.72,0,.50*k),av,mixc(t,1.,av,(.62,.56,.48),'MULTIPLY')),b); return m
def lin_(nom,c=(.560,.490,.375)): return fils_(etoffe(nom,c,1.15,ombre=(.42,.37,.33),sale=(.66,(.30,.225,.140)),ech=9,rug=.90))
def drap_a(nom,k=1.): return feutre_(etoffe(nom,tuple(x*k for x in BLEU_A),1.2,ombre=(.26,.30,.44),ech=10,rug=.92),.6)
def bronze_grave(nom,f,prof=.0040,vieux=.8,c=(1.,1.,1.)):
    """le bronze ancien au décor en relief ; l'émail des eaux (bleu du relief) y est lisse et brillant"""
    m,t,p=nt(nom); v=bro_uv(t); r=rgb_(t,image_(t,f+'-rel',v,brut=True)); k=mixc(t,1.,image_(t,f,v),c,'MULTIPLY'); k=mixc(t,r[2],k,mixc(t,1.,k,(.42,.40,.44),'MULTIPLY')); us=plage(t,bruitr(t,9,5,rug=.7),.45,.74,0,.5*vieux); k=mixc(t,us,k,(.035,.028,.020)); L(t,creuse(t,k,.03,.55,(.012,.010,.008)),p.inputs['Base Color']); L(t,plage(t,r[2],.2,.8,.94,.0),p.inputs['Metallic']); L(t,mixc(t,r[2],plage(t,r[0],.05,.9,.50,.30),(.16,.16,.16)),p.inputs['Roughness']); L(t,plage(t,r[2],.2,.8,0,.6),p.inputs['Coat Weight']); relief(t,p,(r[0],.9,prof),(bruitr(t,38,4,rug=.6),.30,.0030)); return m
def broche_(nom,f,fond=None):
    """une étoffe du camp brodée d'or sur toute sa pièce : l'attribut « bro » (u, v de 0 à 1) dit où l'on est dans le motif"""
    m=fond or drap_a(nom); t=m.node_tree; p=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED'); v=bro_uv(t); s=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,v,s.inputs[0]); de=mth(t,'MULTIPLY',mth(t,'GREATER_THAN',s.outputs[1],.0015),mth(t,'LESS_THAN',s.outputs[1],.9985)); _brode(t,p,v,de,f); return m
def matieres_atl(X):
    matieres_boreens(X); X.chair=chair('chair_a',(.47,.255,.165)); X.lin2=lin_('lin_a'); X.lin_t=borde_uv(lin_('lin_t'),'atl-vague'); X.bleu=drap_a('bleu_a'); X.bleu_v=borde_uv(drap_a('bleu_v'),'atl-vague-or'); X.bleu_c=lisieres(drap_a('bleu_c'),l=.062,cote=.044,f='atl-cle-or'); X.bleu_c0=lisieres(drap_a('bleu_c0'),l=0.,cote=.030,f='atl-cle-or'); X.bleu_l=lisieres(drap_a('bleu_l'),l=.066,cote=.046,f='atl-vague-or')
    X.or_=metal_('or_a',(.70,.405,.120),.27,.34,patine=(.13,.080,.035),vieux=.9); X.bronze=metal_('bronze_a',(.400,.225,.090),.33,.50,patine=(.075,.060,.036),martele=.38,vieux=1.2); X.acier=metal_('acier_a',(.50,.51,.53),.28,.32,patine=(.10,.090,.080),martele=.18,vieux=.8); X.lame=metal_('lame_a',(.74,.76,.79),.21,.12,martele=.06,vieux=.25); X.fil=X.or_
    X.cuir=cuir_('cuir_a',(.105,.048,.024),.48,.6); X.cuirn=cuir_('cuirn_a',(.058,.027,.015),.50,.55); X.cuirb=X.cuir; X.semelle=cuir_('semelle_a',(.060,.034,.019),.75); X.turquoise=m_uni('turquoise_a',(.012,.265,.290),.13,0,.10); X.turquoise_=X.turquoise; X.cristal=X.turquoise; X.crin=poil_('crin_a',(.010,.045,.235) if FIN else (.014,.080,.420))
    X.g_fibule=bronze_grave('g_fibule','atl-fibule',.0030,.5,(1.35,1.30,1.15)); X.g_disque=X.g_fibule; X.g_ecu=bronze_grave('g_ecu','atl-ecu'); X.g_pavois=bronze_grave('g_pavois','atl-pavois'); X.g_canonb=bronze_grave('g_canonb','atl-volutes',.0035,.7,(.42,.26,.13)); X.g_greve=bronze_grave('g_greve','atl-greve',.0045); X.g_bras=grave_('g_bras_a','atl-volutes',0.,.52,(.150,.066,.032),.0030,.9); X.equipe=[X.bleu,X.bleu_v,X.bleu_c,X.bleu_c0,X.bleu_l,X.crin]; return X
def mur_(L_):
    """ces pièces rigides portent l'étoffe qu'on pose dessus"""
    for o in L_: o['mur']=6
    return L_
def equipe_(X,*m): X.equipe+=list(m); return m[0]
# ---- le corps
def corps_atl(X,muscle=.80,poids=.42,ref='atl-jeune',sexe='male',tete=1.12,nue=True,**k):
    A=anatomie(muscle,poids,.80,sexe=sexe,**k); grossir(A,'head',tete); [grossir(A,'hand_'+c,1.20) for c in 'lr']; A['tete']=tete
    if visages.ACTIF: visages.prend(A,ref); A['vis']['nue']=nue; X.chair=visages.peau_ref(X.chair,A,nue)
    squelette(A); B=A['B']; A['mes']=dict(ep=B['upperarm_l'][0][2],zc=float(B['spine_01'][0][2])+.030,po=float(B['spine_03'][0][2])); A['dz']=float(B['upperarm_l'][0][2])-1.401; A['kx']=.55+.45*float(B['upperarm_l'][0][0])/.204; A['kz']=float(B['calf_l'][0][2])/JAMBE; return A
# ---- les étoffes
def tunique_a(A,X,mat=None,k=.62,col=1.492,larg=(.046,.044),bord=True,ec=.011):
    """la tunique d'une pièce, manches courtes comprises ; la frise de vagues suit l'encolure et le bas des manches"""
    B=A['B']; ub={c:(np.array(B['upperarm_'+c][0]),np.array(B['upperarm_'+c][1])) for c in 'lr'}; bras=lambda D:D['upperarm_l']+D['upperarm_r']+D['clavicle_l']+D['clavicle_r']; col+=A['dz']
    o=peau(A,'tunique',lambda C,D:T_ab2(C,D)|((bras(D)>.4)&(C[:,2]>1.10+A['dz'])),mat or X.lin_t,lambda Q:ec+.007*st(np.abs(Q[:,0]),.18,.30),1,.005,[(ub[c][0]*(1-k)+ub[c][1]*k,ub[c][0]-ub[c][1],(lambda s:lambda q:q.x*s>.17)(1 if c=='l' else -1)) for c in 'lr']+[((0,0,col),(0,-.35,-1))],lisse=2,groupes=('helper-tights',))
    if not bord: return [o]
    Q=np.array([v.co for v in o.data.vertices]); V_=np.full(len(Q),9.); U=np.zeros(len(Q))
    for c in couture.contours(o):
        c=c[:-1] if c[0]==c[-1] else c
        if len(c)<8: continue
        P=Q[c]; m=P.mean(0); cote=abs(m[0])>.17
        if not cote and m[2]<1.3+A['dz']: continue      # le bas, sous la ceinture
        w=larg[1 if cote else 0]; d,_=couture.distance(o.data,c); e=np.cross(P-m,np.roll(P,-1,0)-m).sum(0); e/=np.linalg.norm(e); a=np.cross(e,(0,0,1.) if cote else (0,1.,0)); a/=np.linalg.norm(a); b=np.cross(e,a); tour=np.linalg.norm(np.diff(P,axis=0),axis=1).sum(); n=max(1,round(tour/(w*5.42))); an=np.arctan2((Q-m)@b,(Q-m)@a)/(2*pi); k_=d/w<V_; V_=np.where(k_,d/w,V_); U=np.where(k_,an*n,U)
    bro_(o,np.stack([U,V_*.94+.03],1)); return [o]
def jupe_a(A,X,bas=.600,mat=None,evase=.13,amp=.050,d=.020,bande_=.060,n=4,f='atl-vague',nom='jupe',plis_=9):
    """la jupe de la tunique, froncée à la ceinture, la frise tissée au bas"""
    zc=A['mes']['zc']; mat=mat or lin_('lin_j')
    if bande_: borde(mat,bas+.010,bas+.010+bande_,n,f)
    return [peau(A,nom,lambda C,D:C[:,2]>.36,mat,d,1,.006,[((0,0,bas),(0,0,1)),((0,0,zc+.02),(0,0,-1))],lisse=3,forme=jupe_(zc,amp,evase,plis_),groupes=('helper-skirt',))]
def echarpe_a(A,X,mat=None,larg=.250,c=(0,0,1.262),n=(-.70,0,.71),d=.036):
    """le drap bleu jeté en travers du buste, de la hanche droite à l'épaule gauche, plissé dans sa longueur"""
    c=(c[0],c[1],c[2]+A['dz']); o=drape_epaule(A,X,mat or X.bleu_l,larg,c,n,d); Q=np.array([v.co for v in o.data.vertices]); n=nzv(P3(*n)); q=(Q-np.array(c))@n; e=np.cross(n,(0,-1.,0)); return lez_(o,np.stack([(Q-np.array(c))@e+5,q+larg/2,np.full(len(Q),9.)],1))
def cape_a(A,X,mat,haut=1.418,bas=.42,x0=0.,l0=.225,l1=.36,y0=.115,y1=.250,frange=False,creux_=.110,nom='grandcape',panneau=False):
    """la cape : du haut du dos aux mollets ; les frises suivent ses bords (lisieres) ou la couvrent d'un seul motif (panneau)"""
    haut+=A['dz']; l0*=A['kx']; l1*=A['kx']; n,m=18,23; g=[]; Z=[]; W=[]
    for i in range(n+1):
        s=i/n; w=l0+(l1-l0)*s**.8; z=haut-(haut-bas)*s; q=[]
        for j in range(m): u=2*j/(m-1)-1; q.append((x0+u*w,y0+(y1-y0)*s**.6-creux_*(abs(u+x0*1.2)**2.2)*(1-.40*s)+.022*(.3+s)*sin(u*11+s*1.2),z-.030*(1-s)*abs(u)**2-.010*s*cos(u*9))); Z.append((u*w+5,(haut-bas)*(1-s),(1-abs(u))*w)); W.append((.5+.5*u,(1-s)*(haut-bas)/(2*l1)*1.4))
        g.append(q)
    po=lambda q:{'spine_03':1-float(st(haut-q[2],.10,.42)),'spine_01':float(st(haut-q[2],.10,.42))*(1-.55*float(st(haut-q[2],.36,.60))),'pelvis':.55*float(st(haut-q[2],.10,.42))*float(st(haut-q[2],.36,.60))}
    o=lez_(drape(A,nom,g,mat,po,.009),Z)
    if panneau: bro_(o,W)
    return [o]+([frange_n(A,X,o,g[-1],X.bleu,long=.042)] if frange else [])
def epaule_a(A,X,mat,s=1,bas=1.190,x0=.052,d=.034,larg=.335):
    """le pan de la cape ramené sur une seule épaule, sa frise au bord"""
    dz=A['dz']; larg*=A['kx']; n0=nzv(P3(0,-.12,1)); o=peau(A,'manteau',lambda C_,D:(tors_(D)+D['upperarm_l']+D['upperarm_r']>.4)&(C_[:,2]>1.08+dz)&(D['head']<.2)&(C_[:,0]*s>-.02),mat,lambda Q:d+.006*st(np.abs(Q[:,0]),.10,.22)+.011*np.sin(np.arctan2(Q[:,1],Q[:,0]*s-.10)*10)*st(1.44+dz-Q[:,2],0,.14),1,.008,[((0,0,bas+dz),tuple(n0)),((0,0,1.520+dz),(0,-.50,-1)),((s*x0,0,1.440+dz),(s,0,.42),lambda q:q.y<.02),((s*.012,0,0),(s,0,0)),((s*larg,0,1.33+dz),(-s,0,.55))],lisse=4,groupes=('helper-tights',)); Q=np.array([v.co for v in o.data.vertices]); return lez_(o,np.stack([np.arctan2(Q[:,1],Q[:,0]*s-.08)*.20+5,(Q-np.array([0,0,bas+dz]))@n0,np.where(Q[:,1]<.02,(Q[:,0]*s-x0+(Q[:,2]-1.440-dz)*.42)/1.085,9.)],1))
def broche(A,X,B,x,z,r=.040,ec=.014): y=devant_(B,x,z+A['dz']); return fibule(A,X,(x,y-ec,z+A['dz']),(x*1.2,-1,.28),r)
# ---- le cuir et le bronze
def ceinturon_a(A,X,d=.046,larg=.058,x=.0,bout=.20,tours=1,d2=.012):
    """le ceinturon de cuir à boucle de bronze, dont le bout pend"""
    zc=A['mes']['zc']; gd=lambda C,D:(C[:,2]>zc-.16)&(C[:,2]<zc+.16)&(np.abs(C[:,0])<.30); O=[]
    for i in range(tours):
        dz,pe=((0.,0.),(-.030,-.15))[i]; b=bande(A,'ceinture' if i==0 else 'ceinture2',(0,0,zc+.018+dz),(pe,.06,1),larg if i==0 else larg*.62,X.cuir if i==0 else X.cuirn,d+d2*i,gd,epais=.011,lisse=1); O.append(b)
        if i==0: O+=[bande(A,'jonc',(0,0,zc+.018+z),(0,.06,1),.008,X.cuirn,d+.0045,gd,epais=.007,lisse=1) for z in(-larg*.44,larg*.44)]
    y=_devant(O[0],zc+.016); r=larg*.54; B=[tube('cadre',[(x+r*1.05*sx,y-.013,zc+.018+r*sz) for sx,sz in((-1,-.72),(-.72,-1),(.72,-1),(1,-.72),(1,.72),(.72,1),(-.72,1),(-1,.72))],.0062,X.or_,ferme=True,res=2),tube('ardillon',[(x-r*.95,y-.014,zc+.018),(x,y-.021,zc+.018),(x+r*1.05,y-.017,zc+.018)],.0046,X.or_,res=2),boite('passant',x+r*1.35,x+r*1.75,y-.016,y+.004,zc+.018-larg*.60,zc+.018+larg*.60,X.cuirn,.004)]
    O.append(lie(_joint('boucle',B),A['arm'],'pelvis')); return O
def bout_pendu(A,X,B,x=.075,l=.20,w=.0165,ec=.012):
    """le bout du ceinturon, passé par-dessus et qui pend, un petit ferret d'or au bout"""
    zc=A['mes']['zc']; o=pan_brode(A,X,B,zc-l,X.cuir,w,x0=x,ec=ec,evase=.02,n=5,m=14,nom='sangle'); P=np.array([v.co for v in o.data.vertices])[-5:]; m=P.mean(0); return [o,coud(boite('ferret',m[0]-w*1.15,m[0]+w*1.15,m[1]-.006,m[1]+.006,m[2]-.016,m[2]+.010,X.or_,.004),A,(lambda f:lambda q:f(np.array([q[0]*.30,q[1],q[2]])))(bas_(A)))]
def poignets(A,X,k0=.76,k1=.93):
    O=[]
    for c in 'lr': g=bras_av(c); p,e,l=avantbras(A,c,k0,k1); O.append(bande(A,'bracelet',p,e,l,X.bronze,.0085,g,groupes=('body',),epais=.006)); O+=[bande(A,'filet',p+e*l*k,e,.008,X.or_,.0135,g,groupes=('body',),epais=.004) for k in(-.40,.40)]; O.append(bande(A,'filet',p,e,.012,X.turquoise,.0125,g,groupes=('body',),epais=.004))
    return O
def brassards_a(A,X,k0=.34,k1=.94,mat=None,bord=None):
    """les canons de cuir gravé de volutes, bordés de bronze"""
    O=[]; mat=mat or X.g_bras; bord=bord or X.bronze
    for c in 'lr':
        g=bras_av(c); p,e,l=avantbras(A,c,k0,k1); s=1 if c=='l' else -1; de=nzv(P3(s,-.35,.35)-e*(P3(s,-.35,.35)@e)); k_=np.cross(e,de); f=lambda Q,p=p,e=e,l=l:.012+.008*st(-((Q-p)@e),0,l*.5); o=bande(A,'brassard',p,e,l,mat,f,g,groupes=('body',),epais=.007); Q=np.array([v.co for v in o.data.vertices])-p; bro_(o,np.stack([.5+np.arctan2(Q@k_,Q@de)/2.5,.5-(Q@e)/l],1)); O.append(o); O+=[bande(A,'filet',p+e*l*k,e,.013,bord,lambda Q,f=f:f(Q)+.005,g,groupes=('body',),epais=.006) for k in(-.47,.47)]
    return O
def greves(A,X,haut=.492,mat=None):
    """les jambières de bronze : la coquille sous le genou, les volutes sur le tibia, deux sangles au mollet"""
    haut*=A['kz']; bas=.120; O=[]
    for s in(1,-1):
        o=peau(A,'jambiere',lambda C,D:pied_(C,D)&(C[:,2]>.08)&(C[:,0]*s>0),mat or X.g_greve,lambda Q:.013+.008*st(-Q[:,1],.0,.05),1,.007,[((0,0,bas),(0,-.20,1)),((0,0,haut),(0,.35,-1)),((0,.034,0),(0,-1,0))],lisse=3,groupes=('body',)); Q=np.array([v.co for v in o.data.vertices]); cx=np.array([np.interp(z,(.10,.30,.48),[Q[np.abs(Q[:,2]-h)<.03,0].mean() for h in(.14,.30,.44)]) for z in Q[:,2]]); a=np.arctan2(Q[:,0]-cx,-(Q[:,1]-.030)); bro_(o,np.stack([.5+a/2.9,(Q[:,2]-bas)/(haut-bas)*.97+.01],1)); O.append(o)
    q=lambda C,D:pied_(C,D)&(C[:,2]>.07)&(C[:,2]<.62); return O+[bande(A,'filet',(0,0,z),n,.013,X.or_,.0215,(lambda C,D:q(C,D)&(C[:,1]<.034)),groupes=('body',),epais=.005) for z,n in((haut-.010,(0,-.35,1)),(bas+.010,(0,-.20,1)))]+[bande(A,'bride',(0,0,z),(0,0,1),.018,X.cuirn,.0105,lambda C,D:q(C,D)&(C[:,1]>-.01),groupes=('body',),epais=.005) for z in(.215,.345)]
def besace_a(A,X,B=None,x=-.135,z=-.100,k=1.,cote=-1):
    """la besace de cuir au rabat arrondi, sa petite boucle, pendue devant la hanche"""
    zc=A['mes']['zc']; a=.62*np.sign(x); O=[boite('sac',-.062,.062,-.030,.030,-.082,.040,X.cuir,.026),boite('rabat',-.067,.067,-.037,.034,-.022,.052,X.cuirn,.020),boite('soufflet',-.050,.050,-.041,-.020,-.066,-.030,X.cuir,.010)]+[tube('patte',[(q,-.036,.040),(q,-.043,-.020),(q,-.040,-.046)],.0062,X.cuir,res=2) for q in(-.030,.030)]+[boite('boucle',q-.0085,q+.0085,-.051,-.041,-.034,-.020,X.or_,.003) for q in(-.030,.030)]+[tube('attache',[(q,0,.04),(q,.004,.115)],.0085,X.cuirn,res=2) for q in(-.040,.040)]; s=_joint('besace',O); y=-.150-.03*A['kx']+abs(x)*.42; return [lie(poser(s,M.Translation((x,y,zc+z))@M.Rotation(a,4,'Z')@M.Scale(k,4)),A['arm'],'pelvis')]
# ---- les armes
def lisse_uv(o,f): o=maille(o) if o.type!='MESH' else o; return bro_(o,[f(v.co) for v in o.data.vertices])
def releve(o,f,k,ax=2,s=1.):
    """pousse les sommets d'après la hauteur du motif : le relief existe pour de bon, il accroche la lumière et fait de l'ombre"""
    i=bpy.data.images.load(f'{BRO}/{f}-rel.png',check_existing=True); W,H=i.size; a=np.empty(W*H*4,'f4'); i.pixels.foreach_get(a); a=a.reshape(H,W,4)[...,0]; b=np.empty(len(o.data.vertices)*3,'f4'); o.data.attributes['bro'].data.foreach_get('vector',b); b=b.reshape(-1,3); h=a[np.clip(b[:,1]*H,0,H-1).astype(int),np.clip(b[:,0]*W,0,W-1).astype(int)]
    Q=np.empty(len(o.data.vertices)*3,'f4'); o.data.vertices.foreach_get('co',Q); Q=Q.reshape(-1,3); Q[:,ax]+=h*k*s; o.data.vertices.foreach_set('co',Q.ravel()); o.data.update(); return o
def ecu_a(X,r=.405,bombe_=.062):
    """le rond de bronze : la frise, le trident, la mer d'émail, la coquille ; normale +Z, haut +X"""
    b=lambda q:bombe_*(1-(q/r)**2)**.8 if q<r else 0.; nr,na=(150,420) if FIN else (44,120); G=[[(r*.985*q*cos(a),r*.985*q*sin(a),b(r*.985*q)) for a in np.linspace(0,2*pi,na+1)[:-1]] for q in np.linspace(.004,1,nr)]; o=lisse_uv(grille('face',[l[::-1] for l in G],X.g_ecu),lambda c:(.5-c.y/(2*r),.5+c.x/(2*r))); releve(o,'atl-ecu',.0050)
    O=[o,revolution('dos',[(.001,bombe_-.022),(r*.5,b(r*.5)-.020),(r*.98,-.012)],X.cuirn,48),revolution('cercle',[(r*.965,b(r*.965)-.002),(r*.972,b(r*.965)+.010),(r*1.000,.016),(r*1.026,.004),(r*1.022,-.014),(r*.985,-.020)],X.bronze,96)]+[boule_('clou',(r*.995*cos(a),r*.995*sin(a),.013),.0068,X.or_,(1,1,.7),1) for a in np.linspace(0,2*pi,33)[:-1]]
    O+=[tube('poignee',[(-.085,0,.040),(-.070,0,-.058),(.070,0,-.058),(.085,0,.040)],.014,X.cuirn,res=2),tube('enarme',[(-.060,.150,.030),(-.055,.150,-.075),(0,.150,-.100),(.055,.150,-.075),(.060,.150,.030)],.016,X.cuirn,res=2)]; return _joint('bouclier',O)
def glaive(X,l=.70,k=1.):
    """l'épée du soldat de la mer : la lame en feuille à gouttière, la garde d'or recourbée, le pommeau à la coquille"""
    zs=[.052,.085,.16,.30,.42,.52,.60,.66,l]; ws=[.029,.028,.0255,.0250,.0275,.0290,.0245,.0140,.0006]; sec=[(1,0),(.62,.62),(.22,.40),(0,.34),(-.22,.40),(-.62,.62),(-1,0),(-.62,-.62),(-.22,-.40),(0,-.34),(.22,-.40),(.62,-.62)]; n=len(sec); e=[.0066]*6+[.0056,.0040,.0008]; vs=[(a*w,b*q,z) for z,w,q in zip(zs,ws,e) for a,b in sec]; O=[objet('lame',vs,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(zs)-1) for j in range(n)],X.lame,False)]
    O+=[tube('garde',[(s*x,0,z) for x,z in((0,.046),(.030,.047),(.060,.040),(.080,.052),(.084,.066),(.074,.070))],lambda u:.0125*(1.1-.45*u),X.or_,res=3) for s in(1,-1)]+[tube('fusee',[(0,0,z) for z in np.linspace(-.066,.042,26)],lambda u:.0152+.0016*sin(u*62)+.0018*sin(pi*u),X.cuirn,res=3),revolution('virole',[(.012,.028),(.0205,.030),(.0205,.040),(.012,.042)],X.or_,16),revolution('virole',[(.012,-.064),(.0195,-.062),(.0195,-.053),(.012,-.051)],X.or_,16),boule_('pommeau',(0,0,-.086),.0245,X.or_,(1.12,.72,.92),3)]+[tube('cote',[(.004*q,sg*.016,-.070),(.0095*q,sg*.0195,-.086),(.0105*q,sg*.013,-.102)],.0028,X.bronze,res=1) for q in(-2,-1,0,1,2) for sg in(1,-1)]+[boule_('gemme',(0,s*.0125,.047),.0080,X.turquoise,(1,.7,1),2) for s in(1,-1)]
    o=_joint('epee',O)
    if k!=1.: o.data.transform(M.Scale(k,4))
    return o
# ---- le villageois : tunique de lin bordée de vagues, drap bleu jeté sur l'épaule gauche, ceinturon et besace, sandales lacées
def villageois_a(X):
    matieres_atl(X); A=corps_atl(X,.72,.42,'atl-jeune'); zc=A['mes']['zc']; dz=A['dz']; O=peau_s(A,X,True); T=tunique_a(A,X); J=jupe_a(A,X,.585); O+=T+J; e=echarpe_a(A,X); m=epaule_a(A,X,X.bleu_l); O+=[e,m]+cape_a(A,X,X.bleu_l,bas=.46,x0=.135,l0=.110,l1=.150,y0=.100,frange=True)
    B=appui(J); O+=ceinturon_a(A,X)+bout_pendu(A,X,B,.082,.27)+besace_a(A,X)+poignets(A,X)+lacees(A,X,.360*A['kz'])+[broche(A,X,appui([e,m]),.078,1.418,.036)]+visage(A,X)+AP.chevelure(A,X); A['O']=O; return A
# ---- le milicien : cotte de mailles, tabard bleu au trident, grande cape, écu de bronze, glaive
def tabard_(A,X,mat,demi=.122,d=.036,bas=.98):
    """le haut du tabard, devant et derrière, le trident sur la poitrine"""
    dz=A['dz']; z0,z1=bas+dz,1.455+dz; demi*=A['kx']; o=peau(A,'tabard',lambda C,D:(tors_(D)>.45)&(C[:,2]>.93+dz)&(np.abs(C[:,0])<demi+.05),mat,lambda Q:d+plis(Q,13,.007,(1,1,.4)),1,.007,[((k*demi,0,0),(-k,0,0)) for k in(1,-1)]+[((0,0,1.492+dz),(0,-.42,-1)),((0,0,bas-.02+dz),(0,0,1))],lisse=3,groupes=('helper-tights',)); Q=np.array([v.co for v in o.data.vertices]); return bro_(o,np.stack([.5+Q[:,0]/(2*demi),np.where(Q[:,1]<.01,(Q[:,2]-z0)/(z1-z0),2.)],1))
def milicien_a(X):
    matieres_atl(X); X.b_tabard=equipe_(X,broche_('b_tabard','atl-tabard')); X.b_poitrine=equipe_(X,broche_('b_poitrine','atl-poitrine'))
    A=corps_atl(X,.90,.46,'atl-soldat'); zc=A['mes']['zc']; O=peau_s(A,X,True); H=mur_(haubert(A,X,.560,.70,fente=.10,d=.018)); O+=H; O.append(peau(A,'chausses',lambda C,D:(jambe_(D)+D['pelvis']>.5)&(C[:,2]<.86)&(C[:,2]>.40),X.mailles,.016,1,.006,[((0,0,.515*A['kz']),(0,0,1))],groupes=('helper-tights',)))
    ta=tabard_(A,X,X.b_poitrine); O.append(ta); B=appui([H[1]]); O.append(pan_brode(A,X,B,.445,X.b_tabard,.112,ec=.026)); O+=ceinturon_a(A,X,.062,.056,tours=2)+bout_pendu(A,X,appui([H[1],O[-1]]),-.060,.17,ec=.026)+brassards_a(A,X)+lacees(A,X,.170)[:4]+greves(A,X)
    m=mantelet_n(A,X,X.bleu_c0,bas=1.215,noeud=(-.080,1.432),pentes=((-.90,-.36),(.80,-.46)),d=.064); O+=[m]+cape_a(A,X,X.bleu_c,bas=.30,l0=.250,l1=.375,y0=.125,y1=.275); O.append(broche(A,X,appui([m,ta]),-.075,1.418,.036)); O+=visage(A,X)+AP.chevelure(A,X); A['outils']={'epee':glaive(X),'bouclier':ecu_a(X)}; A['O']=O; return A
# ---- d'autres pièces
def rebro(o,uv):
    """remplace la place dans le motif, quand la pièce en avait déjà une"""
    a=o.data.attributes.get('bro'); a and o.data.attributes.remove(a); return bro_(o,uv)
def lez_bord(o,choix,ray=.17,centre=(0,0),vertical=True):
    """la distance au bord choisi, le long de l'étoffe : de quoi y tisser une frise (lisieres), même autour d'un visage"""
    Q=np.array([v.co for v in o.data.vertices]); C=[c for c in couture.contours(o) if len(c)>8 and choix(Q[c])]; d=couture.distance(o.data,sorted({i for c in C for i in c}))[0] if C else np.full(len(Q),9.); a=np.arctan2(Q[:,0]-centre[0],-(Q[:,1]-centre[1])) if vertical else np.arctan2(Q[:,0]-centre[0],Q[:,2]-centre[1]); return lez_(o,np.stack([a*ray+5,np.minimum(d,9.),np.full(len(Q),9.)],1))
def capuche_a(A,X):
    """la capuche et son camail : des vagues d'or autour du visage et tout le long du bord"""
    q=mesures_tete(A); X.bleu_t=equipe_(X,lisieres(drap_a('bleu_t'),l=.034,cote=0.,marge=.006,f='atl-vague-or')); O=capuche_(A,X,X.bleu_t,X.bleu,True); O=[o for o in O if 'galon' not in o.name]
    for o in O:
        if 'capuche' in o.name: lez_bord(o,lambda P:P[:,1].mean()<q['cy'] and P[:,2].mean()>q['yeux']-.12,.115,(0,q['yeux']-.02),False)
        elif 'camail' in o.name: o.data.materials[0]=X.bleu_l; lez_bord(o,lambda P:P[:,2].mean()<1.42+A['dz'],.215)
    return O
def genouilleres(A,X,mat,z0=.375,z1=.560,large=1.15,ec=.020):
    """la plaque gravée du trident qui couvre le genou et le haut du tibia, sa bride derrière"""
    kz=A['kz']; z0*=kz; z1*=kz; O=[]; j_=lambda C,D:D['calf_l']+D['calf_r']+D['thigh_l']+D['thigh_r']+D['foot_l']+D['foot_r']>.5
    for s in(1,-1):
        o=peau(A,'genouillere',lambda C,D:j_(C,D)&(C[:,2]>z0-.06)&(C[:,2]<z1+.06)&(C[:,0]*s>0),mat,lambda Q:ec+.010*np.exp(-((Q[:,2]-JAMBE*kz)/.045)**2),1,.008,[((0,0,z0),(0,0,1)),((0,0,z1),(0,0,-1)),((0,.012,0),(0,-1,0))],lisse=4,groupes=('body',)); Q=np.array([v.co for v in o.data.vertices]); cx=Q[:,0].mean(); a=np.arctan2(Q[:,0]-cx,-(Q[:,1]-.045)); bro_(o,np.stack([.5+a/(2*large),(Q[:,2]-z0)/(z1-z0)],1)); O.append(o)
    return O+[bande(A,'filet',(0,0,z),(0,0,1),.011,X.or_,ec+.008,lambda C,D:j_(C,D)&(C[:,1]<.028),groupes=('body',),epais=.005) for z in(z0+.004,z1-.004)]+[bande(A,'bride',(0,0,(z0+z1)/2-.03),(0,0,1),.020,X.cuirn,.011,lambda C,D:j_(C,D)&(C[:,1]>-.03),groupes=('body',),epais=.005)]
def bandeau_a(A,X,z=.042,h=.029):
    """le bandeau du camp, brodé de vagues claires, noué derrière"""
    q=mesures_tete(A); Rx,Ry,cy=q['x']+.009,q['ry']+.010,q['cy']; X.b_bandeau=equipe_(X,borde_uv(drap_a('b_bandeau'),'atl-vague-or')); T=np.linspace(0,2*pi,73); g=[[(Rx*(1+e*.02)*sin(a),cy-Ry*(1+e*.02)*cos(a),q['yeux']+z+h*(k/3-.5)+.010*cos(a)*-1) for a in T] for k,e in((0,0),(1,1),(2,1),(3,0))]; o=maille(grille('bandeau',g,X.b_bandeau)); bro_(o,[(a/(2*pi)*4,k/3*.96+.02) for k in range(4) for a in T]); m=o.modifiers.new('e','SOLIDIFY'); m.thickness=.004; m.offset=1; O=[maille(o)]
    for s in(-1,1): P=[(s*(.006+.026*t),cy+Ry*1.04+.018*sin(t*3),q['yeux']+z-.015-.115*t) for t in np.linspace(0,1,8)]; O.append(objet('noeud',[(x+d,y,zz) for x,y,zz in P for d in(-.009,.009)],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(7)],X.bleu,True))
    return [lie(_joint('bandeau',O),A['arm'],'head')]
def pan_frise(A,X,B,bas,w,x0=0.,zh=None,ec=.022,h=.062,nom='pan',**k):
    X.b_pan=getattr(X,'b_pan',None) or equipe_(X,borde_uv(drap_a('b_pan'),'atl-vague-or')); o=pan_brode(A,X,B,bas,X.b_pan,w,x0=x0,zh=zh,ec=ec,nom=nom,**k); Q=np.array([v.co for v in o.data.vertices]); return rebro(o,np.stack([(Q[:,0]-x0)/(h*5.2)+.5,(Q[:,2]-Q[:,2].min()-.010)/h],1))
def trident_mur(A,X,B,z0,z1,w=.060,mat=None,r=.0068,os_='spine_02',ec=.004):
    """un trident de métal posé sur le cuir ou la cuirasse"""
    h=z1-z0; f=lambda P,rr:lie(maille(tube('trident',[(x,devant_(B,x,z)-ec,z) for x,z in P],rr,mat or X.or_,res=2)),A['arm'],os_); O=[f([(0,z) for z in np.linspace(z0,z1-.02*h,9)],lambda u:r*(1.25-.35*u)),f([(w*sin(t)*1.02,z0+h*(.50-.10*cos(t)+max(0,abs(t)-1.45)*.55)) for t in np.linspace(-2.02,2.02,23)],lambda u:r*(1.15-.35*abs(2*u-1)))]
    for x,z in((0,z1),(-w*.92,z1-h*.085),(w*.92,z1-h*.085)): y=devant_(B,x,z)-ec; O.append(lie(objet('pointe',[(x-.017,y,z-.020),(x,y-.002,z+.038),(x+.017,y,z-.020),(x,y-.012,z-.006),(x,y+.004,z-.012)],[(0,3,1),(1,3,2),(0,2,3),(0,1,4),(1,2,4),(2,0,4)],mat or X.or_,False),A['arm'],os_))
    return O
def filet_pierres(A,X,x=-.175,z=-.155):
    """le filet de cordelette plein de pierres, pendu au baudrier"""
    zc=A['mes']['zc']; R=random.Random(5); O=[]; r_=lambda t:.012+.060*sin(pi*min(1,.10+t*.86))**.75
    for i in range(13): t=.40+.55*(i/12); a=i*2.4; r=max(0,r_(t)-.030)*R.uniform(.7,1.); O.append(boule_('pierre',(r*cos(a),r*sin(a)*.72,.085-.205*t),R.uniform(.026,.031),X.pierre_,(1.08,.94,.92),2))
    for s in(1,-1):
        for k in range(9): O.append(tube('maille',[((r_(t)+.0035)*cos(2*pi*k/9+s*t*3.6),(r_(t)+.0035)*sin(2*pi*k/9+s*t*3.6)*.74,.100-.215*t) for t in np.linspace(0,1,15)],.0026,X.corde,res=1))
    O+=[tube('col',[(.017*cos(a),.014*sin(a),.092) for a in np.linspace(0,2*pi,13)[:-1]],.0060,X.corde,ferme=True,res=2),tube('attache',[(0,0,.09),(.01,.004,.150)],.0070,X.cuirn,res=2)]; o=_joint('filet-pierres',O); return [lie(poser(o,M.Translation((x,-.135,zc+z+.030))@M.Rotation(-.45,4,'Z')),A['arm'],'pelvis')]
def corde_lovee(A,X,x=.225,z=-.110,r=.072):
    """la corde lovée au ceinturon"""
    zc=A['mes']['zc']; O=[]
    for i in range(6): e=(i-2.5)*.0105; O.append(tube('tour',[(r*(.62+.05*sin(i*2.1))*cos(a),e+.004*sin(3*a+i),(r*1.55+.012*cos(i*1.7))*sin(a)-.012*(i%3)) for a in np.linspace(0,2*pi,29)[:-1]],.0082,X.corde,ferme=True,res=2))
    O+=[tube('lien',[(.030*cos(a),.040*sin(a),.108) for a in np.linspace(0,2*pi,15)[:-1]],.0085,X.corde,ferme=True,res=2),tube('bout',[(.02,-.03,.10),(.035,-.040,-.05),(.030,-.036,-.19)],.0080,X.corde,res=2),tube('patte',[(0,0,.10),(0,-.004,.155)],.013,X.cuirn,res=2)]; o=_joint('corde',O); return [lie(poser(o,M.Translation((x,-.060,zc+z))@M.Rotation(-.85 if x<0 else 1.15,4,'Z')),A['arm'],'pelvis')]
def brassards_t(A,X,k0=.42,k1=.94):
    """les canons de bronze gravé, un cabochon de turquoise"""
    O=brassards_a(A,X,k0,k1,X.g_canon,X.or_); B=appui([o for o in O if 'brassard' in o.name])
    for c,b in zip('lr',B):
        p,e,l=avantbras(A,c,k0,k1); s=1 if c=='l' else -1; de=nzv(P3(s,-.35,.35)-e*(P3(s,-.35,.35)@e))
        for k in(-.22,.22): q=p+e*l*k; h=b.ray_cast(V(tuple(q+de*.3)),V(tuple(-de)))[0]; O.append(lie(boule_('gemme',tuple(h) if h else tuple(q+de*.05),.0115,X.turquoise,(1,1,1),2),A['arm'],'lowerarm_'+c))
    return O
def flanc_cuir(A,X,d=.030,bas=1.045):
    """la cuirasse de cuir de l'éclaireur : le corps moulé, des bandes rivetées, les courroies croisées"""
    dz=A['dz']; T0=lambda C,D:(tors_(D)>.45)&(C[:,2]>.96+dz); O=[peau(A,'cuirasse',T0,X.cuir,lambda Q:d+.003*np.sin(Q[:,2]*66),1,.010,[((k*.158*A['kx'],0,1.36+dz),(-k,0,.12)) for k in(1,-1)]+[((0,0,1.468+dz),(0,-.42,-1)),((0,0,bas+dz),(0,0,1))],lisse=2,groupes=('helper-tights',))]; mur_(O)
    O+=[bande(A,'sanglon',(0,0,z+dz),(0,0,1),.040,X.cuirn,d+.007,lambda C,D:(tors_(D)>.5)&(np.abs(C[:,0])<.22),epais=.009,lisse=2) for z in(1.082,1.142)]+[bande(A,'baudrier',(0,0,1.262+dz),(k*.70,0,.71),.034,X.cuirn,d+.012+.004*(k>0),lambda C,D:(tors_(D)>.5)&(C[:,2]>1.05+dz)&(C[:,2]<1.47+dz),epais=.008) for k in(1,-1)]
    B=appui(O[-2:]); y=devant_(B,0,1.262+dz); O.append(lie(poser(_joint('anneau',[revolution('a',[(.018,-.003),(.030,-.003),(.031,.004),(.024,.009),(.017,.004)],X.bronze,24)]),M.Translation((0,y-.004,1.262+dz))@M.Rotation(pi/2,4,'X')),A['arm'],'spine_02')); return O
# ---- l'archer : capuche et cape au bord de vagues d'or, cuirasse de cuir croisée, tunique de lin et pan bleu, gemme au ceinturon, genouillères de cuir au trident
def matieres_archer(X):
    matieres_atl(X); X.g_genou=grave_('g_genou_c','atl-fibule',0.,.50,(.30,.150,.075),.0035,.8); X.if_=bois_('acajou',(.105,.036,.014),.42,.40); X.plume=getattr(X,'plume',X.lin2)
def archer_a(X):
    matieres_archer(X); A=corps_atl(X,.84,.42,'atl-soldat'); zc=A['mes']['zc']; q=mesures_tete(A); O=peau_s(A,X,True); T=tunique_a(A,X,k=.50); J=jupe_a(A,X,.640); O+=T+J
    X.bleu_j=equipe_(X,borde(drap_a('bleu_j'),.610,.672,4,'atl-vague-or')); O.append(peau(A,'pagne',lambda C,D:C[:,2]>.36,X.bleu_j,.034,1,.006,[((0,0,.600),(0,0,1)),((0,0,zc+.01),(0,0,-1)),((.018,0,0),(1,0,.10))],lisse=3,forme=jupe_(zc,.050,.15,9),groupes=('helper-skirt',))); J2=O[-1]
    O+=flanc_cuir(A,X)+ceinturon_a(A,X,.050,.054,tours=2); B=appui(J+[J2]); O+=besace_a(A,X,x=-.150)+bout_pendu(A,X,B,-.040,.21,w=.034,ec=.020); y=devant_(appui([o for o in O if 'ceinture' in o.name]),.085,zc-.010); O.append(lie(poser(_joint('gemme',[revolution('d',[(.001,.0),(.034,.0),(.037,.007),(.030,.013),(.026,.010)],X.or_,28),boule_('t',(0,0,.009),.0245,X.turquoise,(1,1,.55),3)]),M.Translation((.085,y-.004,zc-.012))@M.Rotation(.35,4,'Z')@M.Rotation(pi/2,4,'X')),A['arm'],'pelvis'))
    H=capuche_a(A,X); O+=brassards_a(A,X)+lacees(A,X,.345*A['kz'])+genouilleres(A,X,X.g_genou)+cape_a(A,X,X.bleu_l,bas=.30,l0=.235,l1=.36,y0=.120,y1=.255)+H+[broche(A,X,appui([o for o in H if 'camail' in o.name]),.085,1.402,.032),carquois_(A,X)]+visage(A,X)+AP.chevelure(A,X,casque=q['yeux']+.045); A['outils']=arc_(X); A['O']=O; return A
# ---- le frondeur : tunique sans manches, drap bleu en travers, filet de pierres, bandeau, canons de bronze à turquoises
def frondeur_a(X):
    matieres_atl(X); X.g_canon=bronze_grave('g_canon','atl-volutes',.0035,.7,(.42,.26,.13)); X.pierre_=m_uni('pierre_f',(.30,.28,.26),.85); X.corde=m_uni('corde_f',(.26,.175,.095),.9)
    A=corps_atl(X,.88,.42,'atl-jeune'); zc=A['mes']['zc']; O=peau_s(A,X,True); T=tunique_a(A,X,k=.16); J=jupe_a(A,X,.655); O+=T+J; e=echarpe_a(A,X,larg=.215); O.append(e); B=appui(J); O+=[pan_frise(A,X,B,.700,.070,x0=.045,ec=.020)]+ceinturon_a(A,X); O.append(bande(A,'bandouliere',(0,0,1.235+A['dz']),(-.74,0,.67),.026,X.cuirn,.052,lambda C,D:(tors_(D)>.5)&(C[:,2]>1.0+A['dz']),epais=.007)); O+=bout_pendu(A,X,B,.150,.26)+filet_pierres(A,X)+brassards_t(A,X)+lacees(A,X,.355*A['kz'])+[broche(A,X,appui([e]),.092,1.395,.036)]+visage(A,X)+AP.chevelure(A,X)+bandeau_a(A,X); A['outils']=fronde_(X); A['O']=O; return A
# ---- l'arbalétrier : chapeau de fer, gambison de lin piqué de turquoises, tunique bleue bordée d'or, genouillères de bronze, hautes bottes lacées
def pique_(nom,c,pas=.066):
    """le gambison piqué en losanges : chaque carreau gonfle, la couture serre"""
    m,t,p=nt(nom); a,z=_tour(t); q=lambda k:tuple(min(1,x*k) for x in c); n=round(2*pi*.17/pas); u=mth(t,'MULTIPLY',a,n/(2*pi)); v=mth(t,'MULTIPLY',z,1/(pas*1.12)); D=[mth(t,'ABSOLUTE',mth(t,'SUBTRACT',mth(t,'FRACT',mth(t,'ADD',mth(t,'ADD',u,mth(t,'MULTIPLY',v,s)),40.)),.5)) for s in(1.,-1.)]; e=mth(t,'SUBTRACT',.5,mth(t,'MAXIMUM',*D)); fr=bruitr(t,11,3); s=mth(t,'ADD',e,mth(t,'MULTIPLY',mth(t,'SUBTRACT',fr,.5),.07)); co=ramp(t,s,[(0,q(.14)),(.030,q(.36)),(.11,q(.86)),(.30,q(1.05)),(.5,q(1.15))]); co=mixc(t,plage(t,bruitr(t,4.5,3),.38,.66,.35,0),co,q(.52)); L(t,creuse(t,co,.06,.8,q(.12)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.88; p.inputs['Specular IOR Level'].default_value=.18; p.inputs['Sheen Weight'].default_value=.10; bosse(t,p,plage(t,s,0,.34,0,1),.85,.013); return fils_(m)
def chapeau_a(A,X):
    """le chapeau de fer d'acier bruni : la calotte à arête de bronze, le large bord qui tombe, le trident au front ; il descend jusqu'aux sourcils"""
    q=mesures_tete(A); Rx,Ry,cy=q['x']+.022,q['ry']+.024,q['cy']; zr=q['yeux']+.030; h=q['zt']-zr+.034; n=64; prof=[(-.052,1.62),(-.050,1.60),(-.030,1.42),(-.012,1.20),(.002,1.05),(.012,1.005),(h*.34,.985),(h*.60,.895),(h*.80,.71),(h*.93,.46),(h*1.00,.20),(h*1.03,.004)]; T0=M.Translation((0,cy,zr))@M.Rotation(rad(-2),4,'X')
    vs=[(Rx*r*cos(a),Ry*r*sin(a)*(1+.03*(r>1.1)),z) for z,r in prof for a in(2*pi*j/n for j in range(n))]; co=objet('coque',vs,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(prof)-1) for j in range(n)],X.acier); m=co.modifiers.new('e','SOLIDIFY'); m.thickness=.006; m.offset=-1; cs=[maille(co),tube('bord',[(Rx*1.615*cos(a),Ry*1.615*1.03*sin(a),-.0505) for a in np.linspace(0,2*pi,73)[:-1]],.0062,X.or_,ferme=True,res=2),revolution('bandeau',[(1.035,.004),(1.055,.007),(1.050,.030),(1.020,.033)],X.or_,56,(Rx,Ry))]
    d=lambda b,e:P3(0,-(Ry+e)*cos(b),.012+(h*1.03-.012+e)*sin(b)); g=[[tuple(d(b,e)+P3(w,0,0)) for w,e in((-.019,-.001),(-.017,.006),(0,.010),(.017,.006),(.019,-.001))] for b in np.linspace(.04*pi,.96*pi,31)]; cs+=[maille(grille('arete',g,X.or_)),boule_('pointe',(0,0,h*1.03+.012),.011,X.or_,(1,1,1.7),2)]+[boule_('clou',(Rx*1.05*cos(a),Ry*1.05*sin(a),.018),.0055,X.bronze,(1,1,1),2) for a in np.linspace(0,2*pi,17)[:-1]+.1]
    cq=_joint('chapeau',cs); cq.data.transform(T0); return [lie(cq,A['arm'],'head'),fibule(A,X,tuple(T0@V((0,-Ry*1.05-.004,.040))),(0,-1,.18),.030,'head')]
def carreaux_(A,X,x=-.205,y=-.040,z=-.150):
    """l'étui de carreaux, à la hanche"""
    zc=A['mes']['zc']; cs=[revolution('etui',[(.001,-.19),(1.0,-.19),(1.04,-.17),(1.22,.10),(1.28,.115),(1.05,.115),(1.0,.02),(.001,.02)],X.cuir,24,(.034,.052))]+[revolution('cercle',[(r,q-.010),(r+.10,q-.007),(r+.10,q+.007),(r,q+.010)],X.cuirn,24,(.034,.052)) for r,q in((1.02,-.165),(1.12,-.030),(1.24,.100))]; R=random.Random(4)
    for i in range(9): u,v=(R.uniform(-.020,.020),-.040+.0100*i); hh=.150+.026*R.random(); cs.append(tube('fut',[(u,v,.0),(u*1.2,v*1.2,hh)],.0056,X.bois,res=2)); cs+=[objet('aileron',[(u*1.2,v*1.2,hh-.070),(u*1.2+s*.017,v*1.2,hh-.066),(u*1.2+s*.017,v*1.2,hh-.015),(u*1.2,v*1.2,hh)],[(0,1,2,3)],X.bleu if i%2 else X.lin2,False) for s in(-1,1)]
    cq=_joint('carquois',cs); return [lie(poser(cq,M.Translation((x,y,zc+z))@M.Rotation(.55,4,'Z')@M.Rotation(rad(10),4,'X')@M.Rotation(rad(7),4,'Y')),A['arm'],'pelvis')]
def bottes_a(A,X,haut=.470):
    """les hautes bottes de cuir, lacées devant"""
    haut*=A['kz']; O=[peau(A,'bottes',lambda C,D:pied_(C,D)&(C[:,2]<haut+.10),X.cuir,lambda Q:.012+.008*st(Q[:,2],.22,.42)+plis(Q,24,.0055,(1,1,1.6)),1,.006,[((0,0,haut),(0,0,-1))],forme=sol_,lisse=1,groupes=('helper-tights',)),bande(A,'revers-botte',(0,0,haut-.014),(0,0,1),.030,X.cuirn,.026,lambda C,D:pied_(C,D)&(C[:,2]<haut+.12),epais=.009),bande(A,'semelle',(0,0,.008),(0,0,1),.032,X.semelle,.019,lambda C,D:C[:,2]<.10,epais=.0,forme=sol_)]; B=appui([O[0]])
    for s in(1,-1):
        z=np.linspace(.125,haut-.045,9); Q=np.array([v.co for v in O[0].data.vertices]); c=lambda q:Q[(np.abs(Q[:,2]-q)<.02)&(Q[:,0]*s>0),0].mean(); p=lambda q,e:(c(q)+e,devant_(B,c(q)+e,q)-.0035,q)
        for a,b in zip(z,z[1:]):
            for k in(1,-1): O.append(lie(maille(tube('lacet',[p(a+(b-a)*u,k*.020*(1-2*u)) for u in(0,.25,.5,.75,1)],.0030,X.cuirn,res=2)),A['arm'],'calf_'+('l' if s>0 else 'r')))
        O+=[lie(boule_('oeillet',p(q,k*.021),.0048,X.bronze,(1,.6,1),1),A['arm'],'calf_'+('l' if s>0 else 'r')) for q in z for k in(1,-1)]
    return O
def arbaletrier_a(X):
    matieres_atl(X); X.gambison=pique_('gambison_a',(.560,.490,.375)); X.g_genou=bronze_grave('g_genou_b','atl-fibule',.0035,.6,(.80,.70,.58)); X.braies_=drap_a('braies_a',.42); X.or_t=etoffe('galon_or',(.42,.235,.070),.9)
    A=corps_atl(X,.84,.50,'atl-soldat'); zc=A['mes']['zc']; dz=A['dz']; kx=A['kx']; q=mesures_tete(A); O=peau_s(A,X,True); X.lin_m=lin_('lin_m'); T=lambda C,D:D['upperarm_l']+D['upperarm_r']+D['lowerarm_l']+D['lowerarm_r']>.45; la={c:(np.array(A['B']['lowerarm_'+c][0]),np.array(A['B']['lowerarm_'+c][1])) for c in 'lr'}
    O.append(peau(A,'manches',T,X.lin_m,lambda Q:.016+plis(Q,17,.010,(1,1,.5)),1,.004,[(la[c][0]*.40+la[c][1]*.60,la[c][0]-la[c][1],(lambda s:lambda p:p.x*s>.2)(1 if c=='l' else -1)) for c in 'lr'],groupes=('helper-tights',))); O+=tunique_a(A,X,X.bleu_v,k=.86,larg=(.044,.054),ec=.024); X.bleu_j=equipe_(X,drap_a('bleu_j')); O+=jupe_a(A,X,.545,X.bleu_j,.17,.045,.022,.066,4,'atl-vague-or')
    G=peau(A,'gambison',lambda C,D:(tors_(D)+D['upperarm_l']*.6+D['upperarm_r']*.6>.45)&(C[:,2]>.98),X.gambison,lambda Q:.044+.008*st(Q[:,2],1.15,1.32),1,.012,[((k*.232*kx,0,1.36+dz),(-k,0,-.12)) for k in(1,-1)]+[((0,0,1.490+dz),(0,-.38,-1))],lisse=2,groupes=('helper-tights',)); F=[((0,0,zc-.12),(s,0,.10),(lambda s:lambda p:(p.y<0)and(0<=p.x*s<.12)and(p.z<zc-.10))(s)) for s in(1,-1)]; J=peau(A,'basque',lambda C,D:C[:,2]>.45,X.gambison,.046,1,.011,[((0,0,.690),(0,0,1)),((0,0,zc+.02),(0,0,-1))]+F,lisse=2,forme=jupe_(zc,.022,.13,8),groupes=('helper-skirt',)); O+=[G,J]; Bg,Bj=appui([G]),appui([J])
    O+=[bande(A,'emmanchure',(k*.236*kx,0,1.36+dz),(k,0,.12),.018,X.lin2,.057,(lambda k:lambda C,D:(tors_(D)+D['upperarm_l']+D['upperarm_r']>.4)&(C[:,2]>1.18+dz)&(C[:,0]*k>.10))(k),epais=.007,lisse=2) for k in(1,-1)]+[peau(A,'col',lambda C,D:(D['neck_01']+D['spine_03']>.45)&(C[:,2]<q['yeux']-.09),X.bleu,.020,1,.007,[((0,0,1.468+dz),(0,-.38,1)),((0,0,1.522+dz),(0,-.30,-1))],lisse=3,groupes=('helper-tights',)),bande(A,'lisere',(0,0,1.519+dz),(0,-.30,1),.010,X.or_t,.024,lambda C,D:(D['neck_01']+D['spine_03']>.45)&(C[:,2]<q['yeux']-.07),epais=.005,lisse=3)]
    pas=.066; n=round(2*pi*.17/pas)      # une turquoise à chaque croisée des piqûres
    for B,z0,z1,os_ in((Bg,1.115+dz,1.440+dz,None),(Bj,.720,zc-.05,'pelvis')):
        for i in range(int(z0/(pas*1.12)*2),int(z1/(pas*1.12)*2)+1):
            z=(i+1)*pas*1.12/2
            for j in range(-n//2,n//2+1):
                a=(j+.5*((i+1)%2)+.0)*2*pi/n
                if abs(a)>1.45 or abs(a)<.13 or not z0<z<z1: continue
                h=B[0].ray_cast(V((1.0*sin(a),-.01-1.0*cos(a),z)),V((-sin(a),cos(a),0)))[0]
                if h and abs(h.x)<.19: o=boule_('turquoise',tuple(h),.0062,X.turquoise,(1,1,1),1); O.append(lie(o,A['arm'],os_ or ('spine_02' if z<1.28+dz else 'spine_03')) if os_!='pelvis' else coud(o,A,bas_(A)))
    for z in np.linspace(1.425,1.150,5)+dz:      # les brandebourgs de cuir
        y=devant_(Bg,0,z); P=[(x,devant_(Bg,x,z)-.005,z) for x in np.linspace(-.044,.044,7)]; O+=[lie(o,A['arm'],'spine_02' if z<1.28+dz else 'spine_03') for o in(maille(tube('brandebourg',P,.0068,X.cuirn,res=2)),boite('boucle',.004,.024,y-.016,y-.006,z-.0095,z+.0095,X.or_,.004),boule_('clou',(-.044,devant_(Bg,-.044,z)-.006,z),.0062,X.bronze,(1,.6,1),2))]
    O+=ceinturon_a(A,X,.060,.100,tours=1)+[bande(A,'ceinture2',(0,0,zc-.045),(.10,.05,1),.032,X.cuirn,.066,lambda C,D:(C[:,2]>zc-.2)&(C[:,2]<zc+.1)&(np.abs(C[:,0])<.30),epais=.009,lisse=1)]+carreaux_(A,X)+brassards_a(A,X); O.append(peau(A,'braies',lambda C,D:(jambe_(D)+D['pelvis']>.5)&(C[:,2]<.86)&(C[:,2]>.30),X.braies_,.014,1,.005,[((0,0,.40*A['kz']),(0,0,1))],groupes=('helper-tights',)))
    O+=bottes_a(A,X)+genouilleres(A,X,X.g_genou,.400,.585,1.25,.028)+visage(A,X)+AP.chevelure(A,X,casque=q['yeux']+.028)+chapeau_a(A,X); X.bleu_=X.bleu; A['outils']=arbalete_(X); A['O']=O; return A
# ---- le sapeur : colosse barbu, tunique sans manches, grand tablier de cuir au trident d'or, outils, corde lovée, pioche
def sapeur_a(X):
    matieres_atl(X); X.g_canon=bronze_grave('g_canon','atl-volutes',.0035,.7,(.42,.26,.13)); X.cuir_t=cuir_('cuir_t',(.095,.040,.021),.52,1.1); X.corde=m_uni('corde_s',(.33,.235,.125),.9); X.pierre_=m_uni('pierre_s',(.30,.28,.26),.85)
    A=corps_atl(X,1.,.62,'atl-veteran',tete=1.10); zc=A['mes']['zc']; dz=A['dz']; kx=A['kx']; O=peau_s(A,X,True); T=tunique_a(A,X,k=.14); J=jupe_a(A,X,.520,evase=.16); O+=T+J
    bv=peau(A,'cuirasse',lambda C,D:(tors_(D)>.45)&(C[:,2]>.98)&(C[:,1]<.06),X.cuir_t,lambda Q:.034+Q[:,0]*0,1,.010,[((0,0,1.375+dz),(0,-.10,-1)),((0,0,1.02+dz),(0,0,1)),((0,.02,0),(0,-1,0))]+[((k*.128*kx,0,1.375+dz),(-k,0,.34)) for k in(1,-1)],lisse=3,groupes=('helper-tights',)); ta=peau(A,'tablier',lambda C,D:C[:,2]>.36,X.cuir_t,.040,1,.010,[((0,0,.600),(0,0,1)),((0,0,zc+.02),(0,0,-1)),((0,.050,0),(0,-1,0))],lisse=3,forme=jupe_(zc,.020,.16,5),groupes=('helper-skirt',)); O+=[bv,ta]; Bv,Bt=appui([bv]),appui([ta])
    O+=trident_mur(A,X,Bv,1.165+dz,1.325+dz,.050)
    for k in(1,-1): O+=[bande(A,'bretelle',(k*.092*kx,0,1.40+dz),(1,0,-k*.10),.028,X.cuirn,.038,(lambda k:lambda C,D:(tors_(D)>.4)&(C[:,2]>1.10+dz)&(C[:,0]*k>.02)&((C[:,1]>-.02)|(C[:,2]>1.33+dz)))(k),epais=.008,lisse=2)]; y=devant_(Bv,k*.090*kx,1.352+dz); O.append(lie(boite('boucle',k*.090*kx-.015,k*.090*kx+.015,y-.016,y-.004,1.332+dz,1.368+dz,X.or_,.004),A['arm'],'spine_03'))
    O+=[coud(boule_('rivet',(x,devant_(Bt,x,.622)-.002,.622),.0066,X.or_,(1,.6,1),2),A,bas_(A)) for x in np.linspace(-.17,.17,9)]+ceinturon_a(A,X,.056,.060); x0=-.120; y=devant_(Bt,x0,zc-.12)
    po=[boite('poche',-.050,.050,-.022,.016,-.075,.045,X.cuir_t,.012),boite('bord',-.052,.052,-.025,.017,.028,.046,X.cuirn,.005)]+[revolution('manche',[(.001,.0),(.0085,.0),(.0085,.075),(.0060,.090),(.001,.092)],m,12) for m in(X.acier,X.bronze,X.acier)]+[boule_('rivet',(q,-.026,.037),.0045,X.or_,(1,.6,1),1) for q in(-.040,.040)]
    for i,o in enumerate(po[2:5]): o.data.transform(M.Translation((-.028+.028*i,-.004,.012+.008*(i%2)))@M.Rotation(.10*(i-1),4,'Y'))
    O.append(coud(poser(_joint('poche',po),M.Translation((x0,y-.012,zc-.120))@M.Rotation(-.42,4,'Z')),A,bas_(A))); O+=corde_lovee(A,X,x=.190,z=-.150)+brassards_t(A,X)+lacees(A,X,.350*A['kz'])+visage(A,X)+AP.chevelure(A,X)+bandeau_a(A,X); X.lame_=X.lame; A['outils']={'pic':pic_(X)}; A['O']=O; return A
# ---- les casques et les plaques de bronze
def casque_a(A,X,metal=None,crete=.150,n=1500):
    """le casque de bronze à haute crête : une seule tôle qui descend jusqu'aux mâchoires, l'ouverture en T, le nasal, l'arc d'or des sourcils ; la crête bleue plantée du front à la nuque"""
    metal=metal or X.bronze; q=mesures_tete(A); Rx,Ry,cy=q['x']+.017,q['ry']+.020,q['cy']; zr=q['yeux']; h=q['zt']-zr+.030; xe=abs(np.array(A['P'][A['I']['helper-l-eye']]).mean(0)[0]); T0=M.Translation((0,cy,zr)); PR=[(-.200,1.02),(-.165,.985),(-.120,.965),(-.070,.985),(-.030,1.01),(.0,1.02),(.040,1.02),(h*.45,.985),(h*.66,.885),(h*.83,.70),(h*.94,.45),(h*1.0,.18),(h*1.01,.003)]
    def P_(a,z,e=0.): r=np.interp(z,[p[0] for p in PR],[p[1] for p in PR]); c=max(0,cos(a)); k=1+.05*c*float(st(-z,.02,.10)); return ((Rx*r+e)*sin(a),-(Ry*r*k+e)*cos(a),z-.030*float(st(-z,.05,.12))*max(0,-cos(a)))
    zs=.036; O=[grille('timbre',[[P_(a,z) for a in np.linspace(0,2*pi,73)] for z in np.r_[np.linspace(zs,h*.9,14),np.linspace(h*.93,h*1.01,6)]],metal,True)]      # la calotte, au-dessus des sourcils
    ai=lambda z:float(np.interp(z,[-.200,-.172,-.140,-.105,-.080,-.056,-.030,-.018,.006,.020,.030,zs],[.050,.030,.024,.023,.027,.034,xe+.026,xe+.033,xe+.031,xe+.016,xe*.55,.0]))/Rx      # le bord intérieur : joue, dessous de l'œil, tempe, sourcil
    ba=lambda a:-.178+.070*float(st(a,.85,1.55))-.028*float(st(a,2.0,2.7))+.012*(1-float(st(a,.10,.45)))
    for s in(1,-1):
        g=[]
        for u in np.linspace(0,1,34):
            l=[]
            for w in np.linspace(0,1,30)**1.25:
                z=zs+(ba(min(pi,ai(zs-(zs+.178)*u)+w*(pi-ai(zs-(zs+.178)*u))))-zs)*u; a0=ai(z); a=a0+w*(pi-a0); l.append(P_(s*a,z,.0045*(1-w)**6))
            g.append(l)
        O.append(grille('joue',g if s>0 else [l[::-1] for l in g],metal,True)); O.append(tube('jonc',[g[i][0] for i in range(34)],.0043,X.or_,res=2)); O.append(tube('jonc',g[-1],.0043,X.or_,res=2)); O.append(tube('sourcil',[P_(s*x/Rx,z,.009) for x,z in((.0,.030),(xe*.5,.038),(xe*1.0,.040),(xe*1.5,.032),(xe*1.95,.016),(xe*2.2,.024),(xe*2.35,.036))],lambda u:.0062*(1.15-.7*u),X.or_,res=2)); O+=[boule_('rivet',P_(s*a,z,.003),.0050,X.or_,(1,1,1),2) for a,z in((1.02,-.030),(1.02,-.085),(.62,-.130),(1.75,-.050),(2.5,-.075))]
    na=[[P_(e*w/Rx,z,.012+.010*(1-abs(e))+.006*float(st(-z,.0,.05))) for e in(-1,-.5,0,.5,1)] for z,w in zip(np.linspace(zs-.002,-.060,12),np.interp(np.linspace(0,1,12),[0,.25,.5,.85,1],[.016,.0095,.0105,.0150,.0110]))]; O.append(grille('nasal',na,metal,True)); O.append(tube('jonc',[l[0] for l in na]+[na[-1][2]]+[l[-1] for l in na[::-1]],.0034,X.or_,res=2))
    for o in list(O):
        if o.name.split('.')[0] in('timbre','joue','nasal'): m=o.modifiers.new('e','SOLIDIFY'); m.thickness=.0055; m.offset=-1
    O.append(tube('bandeau',[P_(a,zs+.006,.003) for a in np.linspace(.62,2*pi-.62,49)],.0050,X.or_,res=2)); d=lambda b,e:P3(0,-(Ry+e)*cos(b),zs+(h*1.01-zs+e)*sin(b)); B0,B1=.18*pi,1.02*pi
    g=[[tuple(d(b,e)+P3(w,0,0)) for w,e in((-.017,-.002),(-.014,.017),(-.011,.021),(.011,.021),(.014,.017),(.017,-.002))] for b in np.linspace(B0,B1,33)]; O+=[grille('porte-cimier',g,X.or_)]+[boule_('rivet',tuple(d(b,.010)+P3(k*.0155,0,0)),.0038,metal,(1,1,1),1) for b in np.linspace(B0+.05,B1-.05,13) for k in(1,-1)]+[boite('embout',-.016,.016,-.012,.012,-.006,.020,X.or_,.004)]; p=d(B0,.006); O[-1].data.transform(M.Translation(tuple(p))@M.Rotation(-(pi/2-B0)*-.2,4,'X'))
    cq=_joint('casque',[maille(o) if o.type!='MESH' or o.modifiers else o for o in O]); cq.data.transform(T0); L_=[lie(cq,A['arm'],'head')]; R=random.Random(9); ra=[];di=[]; n=n if FIN else n//3
    for i in range(n): b=R.uniform(B0+.02,B1+.10); ra.append(tuple(T0@V(tuple(d(b,.017)+P3(R.gauss(0,.0065),0,0))))); di.append((R.gauss(0,.055),-cos(b)*.95+.16+R.gauss(0,.04),sin(b)*1.0+R.gauss(0,.03)))
    L_.append(meches(A,'cimier',ra,di,X.crin,crete,.0046 if FIN else .0085,gravite=.10)); return L_
def spallieres(A,X,mat=None,rangs=((-.22,.10,.060),(.02,.32,.054),(.24,.50,.049)),gemme=True):
    """les épaulières de bronze : des lames courbes qui se recouvrent, un médaillon au sommet"""
    mat=mat or X.bronze; B=A['B']; O=[]
    for c,s in(('l',1),('r',-1)):
        a,b=np.array(B['upperarm_'+c][0]),np.array(B['upperarm_'+c][1]); l=np.linalg.norm(b-a); d=(b-a)/l; g=(lambda c:lambda C,D:D['upperarm_'+c]+D['clavicle_'+c]>.35)(c)
        for k0,k1,e in rangs[::-1]: O+=[bande(A,'spalliere',a+d*l*(k0+k1)/2,d,l*(k1-k0),mat,e,g,groupes=('helper-tights',),epais=.010,lisse=3),bande(A,'jonc',a+d*l*(k1-.02),d,.011,X.or_,e+.005,g,groupes=('helper-tights',),epais=.007,lisse=3)]
        if gemme:
            z=float(a[2])+.030; bv=appui([O[-2]])[0]; x=s*(abs(float(a[0]))-.045); h=bv.ray_cast(V((x,-1,z)),V((0,1,0)))[0]
            if h: O.append(fibule(A,X,(h.x,h.y-.004,h.z),(s*.35,-1,.25),.030,'clavicle_'+c))
    return O
def pteruges(A,X,B,n=13,long_=.185,zh=None,mat=None,dem=.036):
    """les languettes de cuir bordées d'or, tout autour des cuisses"""
    return lambrequins(A,X,B,[-90+360*(i+.5)/n for i in range(n)],zh=zh,long_=long_,dem=dem,mat=mat or X.cuir,bord=X.or_)
def lance_a(X,l=2.22):
    """la lance du peuple de la mer : hampe sombre, viroles d'or, bague de turquoise, long fer de bronze à nervure"""
    f=[(-.012,l-.37),(-.026,l-.335),(-.045,l-.262),(-.039,l-.17),(-.020,l-.060),(0,l),(.020,l-.060),(.039,l-.17),(.045,l-.262),(.026,l-.335),(.012,l-.37)]; n=len(f); vs=[(x,0,z) for x,z in f]+[(0,s*e,z) for s in(-1,1) for z,e in((l-.37,.013),(l-.262,.015),(l-.12,.011))]; fa=[]
    for s in(0,1):
        a=n+3*s; q=[(0,1,a+1,a),(1,2,a+1),(2,3,a+2,a+1),(3,4,a+2),(4,5,a+2),(6,a+2,5),(7,a+2,6),(8,a+1,a+2,7),(9,a+1,8),(10,a,a+1,9),(0,a,10)]; fa+=q if s==0 else [t[::-1] for t in q]
    O=[objet('fer',vs,fa,X.or_,False),tube('hampe',[(0,0,z) for z in np.linspace(.10,l-.44,14)],.0165,X.bois,res=3),revolution('talon',[(.001,-.005),(.010,.03),(.021,.085),(.024,.10),(.019,.12),(.020,.20),(.025,.21),(.018,.222)],X.or_,16),revolution('douille',[(.018,l-.60),(.026,l-.592),(.026,l-.575),(.020,l-.565),(.021,l-.47),(.029,l-.455),(.029,l-.435),(.020,l-.42),(.013,l-.36)],X.or_,18),revolution('bague',[(.0205,l-.560),(.0235,l-.552),(.0235,l-.482),(.0205,l-.474)],X.turquoise,18)]
    return _joint('lance',O+[tube('poignee',[(0,0,z) for z in np.linspace(.94,1.20,24)],lambda u:.0190+.0016*sin(u*75),X.cuirn,res=3)]+[revolution('virole',[(.0165,z-.012),(.0225,z-.008),(.0225,z+.008),(.0165,z+.012)],X.or_,16) for z in(.93,1.21,.62)])
# ---- le lancier : longue cuirasse d'écailles dorées, languettes à coquilles, jupe bleue à la clé d'or, cape, casque à crête, grande lance
def lancier_a(X):
    matieres_atl(X); X.ecailles=ecailles_('ecailles_a',(.62,.37,.115)); X.crin=X.crin
    A=corps_atl(X,.90,.45,'atl-soldat',tete=1.06); zc=A['mes']['zc']; dz=A['dz']; q=mesures_tete(A); O=peau_s(A,X,True); O+=tunique_a(A,X,X.bleu,k=.34,bord=False); X.bleu_j=equipe_(X,drap_a('bleu_j')); J=jupe_a(A,X,.615,X.bleu_j,.13,.045,.018,.058,4,'atl-cle-or'); O+=J; Bj=appui(J); O+=pteruges(A,X,Bj,13,.250,zc-.060)
    C=mur_(corselet(A,X,X.ecailles,X.cuirn,.760,.030)); O+=C; Bc=appui(C); O+=ceinturon_a(A,X,.056,.056,tours=2)+bout_pendu(A,X,Bc,-.050,.24,ec=.020)+[bande(A,'baudrier',(0,0,1.250+dz),(.70,0,.71),.036,X.cuirn,.050,lambda C,D:(tors_(D)>.5)&(C[:,2]>1.05+dz)&(C[:,2]<1.47+dz),epais=.008)]+spallieres(A,X,rangs=((-.20,.14,.054),(.06,.34,.047)),gemme=False)
    m=mantelet_n(A,X,X.bleu_c0,bas=1.290,noeud=(-.070,1.432),pentes=((-.90,-.28),(.80,-.36)),d=.070); O+=[m]+cape_a(A,X,X.bleu_c,bas=.28,l0=.250,l1=.375,y0=.130,y1=.275)+[broche(A,X,appui([m]),-.070,1.420,.036)]+brassards_a(A,X,.34,.94,X.g_canonb)+lacees(A,X,.170)[:4]+greves(A,X)+visage(A,X)+AP.chevelure(A,X,casque=q['yeux']-.060)+casque_a(A,X); A['outils']={'lance':lance_a(X)}; A['O']=O; return A
# ---- le pavoisier : cuirasse de bronze moulée sur les muscles, ceinture à la coquille, casque à crête, le grand pavois à la mer d'émail
def pavois_a(X):
    """le grand bouclier : X vers le haut, Z vers l'ennemi, 0 à la poignée ; le décor entier est gravé dans le bronze"""
    from troupes_ligues import PAV; b,h,w,r=PAV; n,m=(300,140) if FIN else (90,45); f=lambda u,d=0.:((r+d)*sin(u*w/r),(r+d)*cos(u*w/r)-r); hb=lambda u:.030*abs(u)**3.2
    G=[[(-b+hb(u)+(b+h-2*hb(u))*t,*f(u)) for u in np.linspace(-1,1,m)] for t in np.linspace(0,1,n)]; o=maille(grille('face',G,X.g_pavois)); bro_(o,[(1-(j/(m-1)),i/(n-1)) for i in range(n) for j in range(m)]); releve(o,'atl-pavois',.0060); O=[o]; o=maille(grille('dos',[l[::-1] for l in [[(x,y,z-.022) for x,y,z in l] for l in G[::6]]],X.cuirn)); O.append(o)
    P=[G[0][j] for j in range(0,m,3)]+[G[i][-1] for i in range(0,n,5)]+[G[-1][j] for j in range(m-1,-1,-3)]+[G[i][0] for i in range(n-1,-1,-5)]; O.append(tube('cadre',[(x,y,z-.008) for x,y,z in P],.0165,X.bronze,ferme=True,res=3)); O+=[boule_('clou',(P[i][0],P[i][1],P[i][2]+.006),.0080,X.or_,(1,1,.7),1) for i in range(0,len(P),7)]
    O+=[tube('poignee',[(-.085,0,-.018),(-.070,0,-.066),(.070,0,-.066),(.085,0,-.018)],.015,X.cuirn,res=2)]; return _joint('pavois',O)
def pavoisier_a(X):
    matieres_atl(X); A=corps_atl(X,1.,.58,'atl-veteran',tete=1.04); zc=A['mes']['zc']; dz=A['dz']; kx=A['kx']; q=mesures_tete(A); O=peau_s(A,X,True); X.brun_j=lin_('brun_j',(.075,.042,.026)); J=jupe_a(A,X,.625,X.brun_j,.13,.040,.018,.060,4,'atl-cle-or'); O+=J; Bj=appui(J); O+=pteruges(A,X,Bj,14,.265,zc-.010)
    cu=mur_([peau(A,'cuirasse',lambda C,D:(tors_(D)>.45)&(C[:,2]>.96+dz),X.bronze,lambda Q:.022+.006*st(Q[:,2],1.15+dz,1.30+dz),1,.012,[((k*.176*kx,0,1.36+dz),(-k,0,.12)) for k in(1,-1)]+[((0,0,1.470+dz),(0,-.42,-1)),((0,0,zc-.03),(0,0,1))],lisse=1,groupes=('body',))]); O+=cu; Bc=appui(cu)
    O+=[bande(A,'filet-col',(0,-.02,1.458+dz),(0,-.42,-1),.016,X.or_,.034,lambda C,D:(tors_(D)>.4)&(C[:,2]>1.30+dz)&(np.abs(C[:,0])<.19),epais=.008,lisse=4)]+[bande(A,'filet-bras',(k*.172*kx,0,1.36+dz),(k,0,-.12),.014,X.or_,.030,(lambda k:lambda C,D:(tors_(D)+D['upperarm_l']+D['upperarm_r']>.4)&(C[:,2]>1.18+dz)&(C[:,0]*k>.08))(k),epais=.008,lisse=2) for k in(1,-1)]+[peau(A,'col',lambda C,D:(D['neck_01']+D['spine_03']>.45)&(C[:,2]<q['yeux']-.09),X.bleu,.026,1,.007,[((0,0,1.462+dz),(0,-.38,1)),((0,0,1.512+dz),(0,-.30,-1))],lisse=3,groupes=('helper-tights',))]
    O+=[bande(A,'ceinture',(0,0,zc+.012),(0,.06,1),.066,X.bronze,.044,lambda C,D:(C[:,2]>zc-.16)&(C[:,2]<zc+.16)&(np.abs(C[:,0])<.30),epais=.011,lisse=1)]+[bande(A,'jonc',(0,0,zc+.012+z),(0,.06,1),.010,X.or_,.050,lambda C,D:(C[:,2]>zc-.16)&(C[:,2]<zc+.16)&(np.abs(C[:,0])<.30),epais=.008,lisse=1) for z in(-.030,.030)]; y=_devant([o for o in O if o.name.startswith('ceinture')][-1],zc+.012); g0=X.g_disque; X.g_disque=bronze_grave('g_coquille','atl-coquille',.0040,.4,(1.35,1.30,1.15)); O.append(fibule(A,X,(0,y-.012,zc+.010),(0,-1,0),.050,'pelvis')); X.g_disque=g0
    O.append(pan_frise(A,X,Bj,.560,.062,x0=.125,ec=.030)); O+=spallieres(A,X)+cape_a(A,X,X.bleu_c,bas=.26,l0=.235,l1=.370,y0=.135,y1=.280)+brassards_a(A,X,.34,.94,X.g_canonb)+lacees(A,X,.170)[:4]+greves(A,X)+visage(A,X)+AP.chevelure(A,X,casque=q['yeux']-.060)+casque_a(A,X); A['outils']={'epee':glaive(X,.62),'pavois':pavois_a(X)}; A['O']=O; return A
