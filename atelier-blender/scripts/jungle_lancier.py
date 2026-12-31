# jungle_lancier.py : le lancier aux plumes, d'après tenues.png. La cuirasse de coton : de vrais coussins cousus (la place de chacun suit le tour du corps), épaulettes, tablier ; les étoffes calquées sur l'image (jungle_motifs.py).
from jungle import *; from jungle import _tour,_axe,_joint
COTON=(.385,.312,.218)
def _table(Q,yc,z0,z1,pas=.02,n=73):
    """le tour du corps à chaque hauteur : la longueur de tissu depuis le milieu de la poitrine, pour un angle compté de l'avant"""
    Z=np.arange(z0,z1+pas,pas); an=np.linspace(0,pi,n); a=np.abs(np.arctan2(Q[:,0],-(Q[:,1]-yc))); r=np.hypot(Q[:,0],Q[:,1]-yc); S_=[]
    for z in Z:
        k=np.abs(Q[:,2]-z)<pas*1.3; b=np.round(a[k]/pi*(n-1)).astype(int); w=np.bincount(b,minlength=n); m=np.bincount(b,r[k],minlength=n); i=w>0; q=np.interp(np.arange(n),np.flatnonzero(i),m[i]/w[i]); q=np.convolve(np.pad(q,2,mode='reflect'),np.ones(5)/5,'valid'); x,y=q*np.sin(an),q*np.cos(an); S_.append(np.r_[0,np.cumsum(np.hypot(np.diff(x),np.diff(y)))])
    S_=np.array(S_); 
    for _ in range(4): S_[1:-1]=(S_[:-2]+2*S_[1:-1]+S_[2:])/4
    return Z,an,S_
def place_tronc(o,zh=1.27,yc=.0):
    """pour chaque point de la cuirasse : la longueur de tissu depuis le milieu (du devant, ou du dos) et la hauteur le long de l'étoffe"""
    from scipy.interpolate import RegularGridInterpolator as RG
    Q=np.array([v.co for v in o.data.vertices]); z0=Q[:,2].min()+.01; Z,an,S_=_table(Q,yc,z0,zh); f=RG((Z,an),S_,bounds_error=False,fill_value=None); a=np.abs(np.arctan2(Q[:,0],-(Q[:,1]-yc))); zc=np.clip(Q[:,2],Z[0],Z[-1]); s=f(np.c_[zc,a]); tot=f(np.c_[zc,np.full(len(a),pi)]); dos=a>pi/2
    # au-dessus des aisselles : tout droit vers l'épaule, d'après la largeur
    i=len(Z)-1; q=np.abs(np.array([np.interp(an,an,S_[i])])[0]); k=np.abs(Q[:,2]-Z[i])<.02; P=Q[k]; av=P[P[:,1]<yc]; ar=P[P[:,1]>=yc]
    y_=lambda K,x:np.interp(np.abs(x),np.sort(np.abs(K[:,0])),K[np.argsort(np.abs(K[:,0])),1]); x=Q[:,0]; Y0=np.where(dos,y_(ar,x),y_(av,x)); r=np.hypot(x,Y0-yc); sx=f(np.c_[np.full(len(x),Z[-1]),np.arctan2(np.abs(x),-(Y0-yc))]); w=np.clip((Q[:,2]-(zh-.05))/.05,0,1); s=np.where(dos,tot-s,s); sx=np.where(dos,S_[i][-1]-sx,sx); s=(s*(1-w)+sx*w)*np.sign(np.where(x==0,1,x)); v=np.where(Q[:,2]>zh,zh+np.hypot(Q[:,2]-zh,Q[:,1]-Y0),Q[:,2]); return s,v
def matelasse(o,s,v,bord):
    """note, pour la matière, la place de chaque point sur l'étoffe : le long du corps, en hauteur, et ce qui le sépare du bord"""
    a=o.data.attributes.new('couture','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.c_[s,v,bord].astype('f4').ravel()); return o
def piquee_(X,nom='piquee',c=COTON,pas=.043,galon=None,large=.015):
    """le coton piqué : chaque coussin a sa teinte et son usure, le fil tire au fond des coutures ; au bord, le galon du camp ; sur les côtés, une bande tissée"""
    from morts_matieres import attr_
    m=coton_(nom,c); t=m.node_tree; p=principe(m); q=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,attr_(t,'couture','Vector'),q.inputs[0]); s,v,b=q.outputs; M_=lambda op,a,b_=None:mth(t,op,a,b_); w=bruitr(t,16,2); fl=lambda x,d:M_('ADD',M_('MULTIPLY',x,1/pas),M_('MULTIPLY',M_('SUBTRACT',w,.5),d))
    u_=M_('ADD',fl(s,.16),.5); v_=fl(v,-.16); g=lambda x:M_('SUBTRACT',1.,M_('POWER',M_('ABSOLUTE',M_('SUBTRACT',M_('MULTIPLY',M_('FRACT',x),2.),1.)),4.)); h=M_('POWER',M_('MAXIMUM',M_('MULTIPLY',g(u_),g(v_)),.0001),.5)
    no=t.nodes.new('ShaderNodeTexWhiteNoise'); no.noise_dimensions='2D'; L(t,uv_(t,M_('FLOOR',u_),M_('FLOOR',v_)),no.inputs[0]); r=no.outputs['Value']; bc=p.inputs['Base Color']; k=bc.links[0].from_socket
    k=mixc(t,plage(t,r,0,.55,.42,0),k,tuple(x*y for x,y in zip(c,(.66,.60,.52)))); k=mixc(t,plage(t,r,.6,1.,0,.38),k,tuple(min(1,x*1.32) for x in c)); k=mixc(t,plage(t,bruitr(t,26,5,rug=.72),.50,.72,0,.42),k,tuple(x*y for x,y in zip(c,(.46,.40,.33)))); k=mixc(t,plage(t,h,.10,.62,.90,0),k,(c[0]*.17,c[1]*.13,c[2]*.10)); k=mixc(t,plage(t,h,.80,1.,0,.26),k,tuple(min(1,x*1.22) for x in c))
    fil=M_('MULTIPLY',plage(t,h,.05,.22,1,0),M_('GREATER_THAN',M_('FRACT',M_('MULTIPLY',M_('ADD',s,v),1/.0085)),.45)); k=mixc(t,M_('MULTIPLY',fil,.75),k,tuple(min(1,x*1.05) for x in c))
    if galon:
        cote,ec=galon; d=M_('ABSOLUTE',M_('SUBTRACT',M_('ABSOLUTE',s),cote)); z=plage(t,d,ec-.0015,ec,1,0); al=M_('FRACT',M_('MULTIPLY',v,1/.092)); ra=mixc(t,M_('GREATER_THAN',al,.52),(.26,.016,.014),BLEU_S); ra=mixc(t,plage(t,bruitr(t,34,3),.45,.75,0,.55),ra,(.05,.03,.03)); k=mixc(t,z,k,ra); h=mixc(t,z,h,M_('POWER',plage(t,d,0,ec,1,.05),.6))
    e=M_('MULTIPLY',plage(t,b,large-.001,large+.0005,1,0),1.); bl=mixc(t,plage(t,bruitr(t,20,4,rug=.7),.40,.72,0,.55),tuple(x*1.02 for x in BLEU_S),tuple(x*.42 for x in BLEU_S)); bl=mixc(t,plage(t,b,large*.72,large,0,.85),bl,tuple(x*.20 for x in BLEU_S)); k=mixc(t,e,k,bl); rb=M_('POWER',M_('MAXIMUM',plage(t,M_('ABSOLUTE',M_('SUBTRACT',b,large*.45)),0,large*.55,1,0),.001),.5); h=mixc(t,e,h,rb)
    L(t,k,bc); n=t.nodes.new('ShaderNodeBump'); n.inputs['Strength'].default_value=1.; n.inputs['Distance'].default_value=.0055; L(t,h,n.inputs['Height']); i=p.inputs['Normal']; L(t,i.links[0].from_socket,n.inputs['Normal']); L(t,n.outputs[0],i)
    r=t.nodes.new('ShaderNodeDisplacement'); r.inputs['Midlevel'].default_value=.45; r.inputs['Scale'].default_value=.0075; L(t,h,r.inputs['Height']); L(t,r.outputs[0],next(x for x in t.nodes if x.type=='OUTPUT_MATERIAL').inputs['Displacement']); m.displacement_method='DISPLACEMENT'; return m      # le coussin est poussé pour de vrai au moment du calcul : la couture des pièces garde un maillage léger
def _plans(Q,L_): return np.min([((Q-np.array(c,float))@nzv(np.array(n,float))) for c,n in L_],0)
def cuirasse_l(A,X):
    """la cuirasse piquée, ses deux épaulettes et le tablier sous la ceinture"""
    dz,zc,kx=A['dz'],A['mes']['zc'],A['kx']; d=.022; q=lambda C,D:(tors_(D)+D['upperarm_l']+D['upperarm_r']>.45)&(C[:,2]>zc-.06); n2=3 if FIN else 1
    P=[((k*.168*kx,0,1.35+dz),(-k,0,.10)) for k in(1,-1)]+[((0,0,1.470+dz),(0,.18,-1))]; g=peau(A,'cuirasse',q,X.piquee,d,n2,.010,P+[((0,0,zc-.03),(0,0,1))],lisse=3,groupes=('helper-tights',)); s,v=place_tronc(g); Q=np.array([o.co for o in g.data.vertices]); matelasse(g,s,v,_plans(Q,P)); O=[g]
    for k,c in((1,'l'),(-1,'r')):
        P=[((k*.108*kx,0,1.35+dz),(k,0,-.10)),((k*.236*kx,0,1.40+dz),(-k,0,.42)),((0,0,1.345+dz),(0,0,1))]; e=peau(A,'epaulette',(lambda c:lambda C,D:(tors_(D)+D['upperarm_'+c]+D['clavicle_'+c]>.4)&(C[:,2]>1.26+dz))(c),X.piquee2,d+.021,n2,.012,P,lisse=6,groupes=('helper-tights',)); 
        Q=np.array([o.co for o in e.data.vertices]); yc,z0=Q[:,1].mean(),1.375+dz; th=np.arctan2(Q[:,1]-yc,Q[:,2]-z0); matelasse(e,(np.abs(Q[:,0])-.108*kx-.036)/.95,th*.088+.0215*2,_plans(Q,P)); O.append(e)
    return O
def tablier_l(A,X,B,l=.118,bas=-.158):
    """le carré de coton piqué qui pend sous la ceinture, galonné du camp"""
    zc=A['mes']['zc']; n,m=(21,17) if FIN else(11,9); o=pan_brode(A,X,B,zc+bas,X.piquee3,l,ec=.022,zh=zc+.004,evase=.05,n=n,m=m); s=np.array([(j/(n-1)*2-1)*l for i in range(m) for j in range(n)]); v=np.array([-i/(m-1)*(.004-bas) for i in range(m) for j in range(n)]); o['posee']=1; return matelasse(o,s,v,np.minimum(l-np.abs(s),v+.004-bas-.004))
def au_bras(A,X,o,k=.50,ec=.098,cote=(.86,.44),c='l'):
    """un bouclier passé au bras : la normale (+Z) regarde le dehors de l'avant-bras, le haut (+X) vers le coude"""
    a,de,hb,co,L_=axe_bras(A,c,'lowerarm_'); sg=1 if c=='l' else -1; n=nzv(co*sg*cote[0]+hb*cote[1]); n=nzv(n-de*(n@de)); u=-de; w=np.cross(n,u); p=a+de*L_*k+n*ec; T=np.eye(4); T[:3,0],T[:3,1],T[:3,2],T[:3,3]=u,w,n,p; o.data.transform(M(T.tolist())); return lie(o,A['arm'],'lowerarm_'+c)
def lame_obs(l,w,e,mat,z0=0.,graine=5,nom='fer'):
    """la feuille d'obsidienne : une nervure, des éclats en chevrons qui descendent vers le tranchant, le bord dentelé"""
    R=np.random.default_rng(graine); n=73 if FIN else 29; U=np.array([-1,-.90,-.76,-.60,-.44,-.28,-.12,0,.12,.28,.44,.60,.76,.90,1.]); T=np.linspace(0,1,n); W=np.interp(T,[0,.04,.09,.16,.27,.40,.60,.80,.93,1.],[.34,.36,.50,.84,1.,.97,.76,.44,.17,.0]); vs=[]; m=len(U); ph=R.uniform(0,1,2); lo=R.uniform(.8,1.25,(40,2))
    G=[(R.uniform(0,1,(54,2)),R.uniform(-1,1,(54,3))) for _ in range(4)]
    def eclat(t,x,f):
        g,r=G[(f>0)*2+(x>0)]; b=abs(x); d=((b-g[:,0])*.55)**2+((t-g[:,1]+.10*(b-g[:,0]))*2.6)**2; k=int(d.argmin()); return .10*r[k,0]+(b-g[k,0])*.55*r[k,1]+(t-g[k,1])*4.*r[k,2]      # l'éclat le plus proche : sa hauteur et sa pente
    F=[]
    for f in(-1,1):
        for t,q in zip(T,W):
            for x in U: c=eclat(t,x,f); b=abs(x); g=x*(1-(.10*abs(math.sin(t*46+x))+.05*c if b>.9 else 0)); y=(1-b**1.35)*(1+.42*c*(.03<b<.95))+.02; vs.append((w*q*g,f*e*max(q,.02)**.75*(max(y,.02) if b<1 else 0),z0+l*t))
        o=len(vs)-n*m; F+=[(o+i*m+j,o+i*m+j+1,o+(i+1)*m+j+1,o+(i+1)*m+j)[::-f] for i in range(n-1) for j in range(m-1)]
    b=n*m; F+=[(j,b+j,b+j+1,j+1) for j in range(m-1)]; return objet(nom,vs,F,mat,False)
def lance_l(X,l=2.00):
    """la lance de l'image : la feuille d'obsidienne, la virole d'or ciselée, les ligatures bleues, rouges, de chanvre, la hampe de bois sombre"""
    O=[lame_obs(.345,.046,.0125,X.obsid,l-.345),tube('hampe',[(0,0,z) for z in np.linspace(.02,l-.320,14)],lambda u:.0165-.0015*u,X.bois_j,res=3)]; O+=[revolution('virole',[(.014,l-.405),(.0225,l-.402),(.0200,l-.392),(.0200,l-.372),(.0232,l-.366),(.0232,l-.356),(.0205,l-.350),(.0215,l-.325),(.012,l-.312)],X.or_,24),revolution('talon',[(.001,-.002),(.013,.002),(.018,.02),(.0185,.050),(.0165,.055)],X.bois_j,16)]
    for z,h,m in((l-.420,.022,X.chanvre),(l-.520,.018,X.rouge_j),(l-.555,.048,X.bleu_j),(l-.590,.016,X.rouge_j),(l-.735,.044,X.chanvre),(.640,.022,X.rouge_j),(.600,.018,X.or_),(.560,.036,X.bleu_j),(.440,.085,X.chanvre)): O.append(tours_(.0170,z,h,m))
    O.append(tube('poignee',[(0,0,z) for z in np.linspace(.86,1.21,60)],lambda u:.0178+.0012*sin(u*180),X.cuirn,res=2)); return _joint('lance',O)
def aigrette_l(A,X):
    """la queue de plumes : deux viroles d'or au sommet du crâne, les plumes rouges partent en gerbe vers l'arrière et le côté"""
    q_=PN._lieu(A); p=np.array(q_(0,128,1868),float); R=np.random.default_rng(12); L_=[]; Lv=[]; fa=lambda a:nzv(P3_(-.25,-1,.30+.25*a))
    for i in range(9): a=(i-4)/4; th=rad(44+36*a); z=nzv(P3_(math.sin(th),.30,cos(th))); L_.append((p+z*.020+P3_(0,.004*(i%2),0),z,fa(a),.255*(1-.16*a*a)*R.uniform(.90,1.08),.0190,-.34))
    for i in range(4): a=(i-1.5)/1.5; th=rad(44+40*a); z=nzv(P3_(math.sin(th),.22,cos(th))); Lv.append((p+z*.016-P3_(0,.006,0),z,fa(a),.115,.0165,-.22))
    O=[plumes('aigrette',L_,plume_m('plume_r2',tuple(x*.95 for x in ROUGE_P)),5,A=A,os_='head'),plumes('aigrette',Lv,X.pl_v,6,A=A,os_='head')]; z=nzv(P3_(.40,.60,.90)); x=nzv(np.cross(P3_(0,1,0),z)); y=np.cross(z,x)
    for s_,h in((-.004,1.),(.018,.86)): b=revolution('douille',[(.013*h,-.012),(.0200*h,-.010),(.0175*h,-.004),(.0175*h,.004),(.0200*h,.010),(.013*h,.012)],X.or_,24); T=np.eye(4); T[:3,0],T[:3,1],T[:3,2],T[:3,3]=x,y,z,p+z*s_; b.data.transform(M(T.tolist())); O.append(lie(b,A['arm'],'head'))
    return O
def lacets_j(A,X,haut=.215):
    """les sandales de l'image : la semelle et ses brides, un seul croisé à la cheville, deux tours au-dessus ; la jambe reste nue"""
    q=lambda C,D:pied_(C,D)&(C[:,2]>.10)&(C[:,2]<.40); b=lambda z,n,l,d,s_=0:bande(A,'lacet',(s_*.125,-.01,z),n,l,X.cuirn,d,(lambda s_:lambda C,D:q(C,D)&((C[:,0]*s_>0) if s_ else True))(s_),groupes=('body',),epais=.006)
    return sandales(A,X,False,X.cuirn)+[b(.150,(0,s*.62,1),.014,.0075,s_) for s in(1,-1) for s_ in(1,-1)]+[b(z,(0,0,1),.013,.0085) for z in(haut,haut-.024)]
def lancier_j(X):
    """le lancier aux plumes : cuirasse et épaulettes de coton piqué, plastron de jade, ceinture à grecques, tablier, pagne du camp, bouclier rond au bras, lance d'obsidienne"""
    matieres_jungle(X); A=corps_sam(X,.96,.40,'jun-guerrier',tete=1.03); zc,dz,kz=A['mes']['zc'],A['dz'],A['kz']; X.piquee=piquee_(X,galon=(.150,.0095)); X.piquee2=piquee_(X,'piquee2',large=.0135); X.piquee3=piquee_(X,'piquee3',large=.0125)
    X.jupe_g=bande_m(coton_('jupe_g',COTON),lambda t:_tour(t),3,.205,'jun-jupe-l',.622); X.b_pagne=tisse_('b_pagne_j','jun-pagne-l',rug=.92,prof=.0030); X.equipe=[X.bleu_j,X.b_pagne,X.b_cleb,X.pl_b,X.piquee,X.piquee2,X.piquee3]
    X.guetre=bande_m(coton_('guetre_j',(.30,.020,.018)),lambda t:_axe(t,*jambe_(A)),1.,-.105*kz,'jun-grecque-c',float(jambe_(A)[0][2]-.295*kz)); X.bras_g=bande_m(coton_('bras_j',(.30,.020,.018)),lambda t:_axe(t,*manche_(A)),1.,.040,'jun-grecque-c',float(axe_bras(A,'l')[4]*.60-.020))
    O=[peau(A,'peau',lambda C,D:~((tors_(D)>.70)&(C[:,2]>1.02)&(C[:,2]<1.34+dz)&(np.abs(C[:,0])<.150)),X.chair)]; J=jupe_j(A,X,X.jupe_g,.610,d=.012); O+=J; G=cuirasse_l(A,X); O+=G; Ta=Taille([G[0],J[0]],zc-.14,zc+.14); A['tronc_bas']=Ta
    O+=obi(A,X,Ta,zc+.052,.046,X.bleu_j,ec=.022)+[ceinture_j(A,Ta,zc-.010,.078,X.b_cle,.016,n=2.)]+[ceinture_j(A,Ta,zc-.010+k*.042,.010,X.cuirn,.020,ep=.010) for k in(1,-1)]
    P=pan_brode(A,X,appui(J[:1]),.440,X.b_pagne,.080,ec=.010,zh=zc-.130); O+=[P,frange_pan(A,P,.082,X.frange),tablier_l(A,X,appui([J[0],P]))]; D_=pan_s(A,X,180,.088,.455,ec=.030,zh=zc-.030,mat=X.b_pagne,uv=(0,1,0,1),evase=.12); D_['posee']=2; O+=[D_,frange_pan(A,D_,.070,X.frange)]      # le pan de derrière : le camp se voit aussi de dos
    [O.extend(touffe_hanche(A,X,Ta,a,zc-.045,l_,n=n,graine=i,ec=.034,w=.025)) for i,(a,n,l_) in enumerate(((56,7,.31),(-56,7,.31),(112,6,.28),(-112,6,.28)))]
    B=[gonfle(G[0],.014)]+appui([O[0]]); Co=collier_j(A,X,B,.084,.112,.080,.0090,.0135,leve=.003,haut=.035); O+=Co; O.append(pendentif(A,X,B,masque_j(X,.043,.046,.018,X.jade),sous_collier(Co,.036),.010)); O+=bracelet_j(A,X,.60,.040,X.bras_g)+jambiere_j(A,X,X.guetre,.400,.295)+lacets_j(A,X)
    O+=visage(A,X)+cheveux_s(A,X)+bijoux(A,X)+aigrette_l(A,X); O.append(au_bras(A,X,ecu_j(X,.290))); A['outils']={'lance':lance_l(X)}; A['O']=O; return A
