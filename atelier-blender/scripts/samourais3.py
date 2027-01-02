# samourais3.py : l'arquebusier au chapeau rond, le porteur du grand pavois, la prêtresse au bâton d'anneaux, le colosse au masque de démon, l'homme de l'ombre.
from samourais2 import *; from samourais import _joint,_poids,_brode,_bro,_tour
from troupes_ligues import PAV; from boreens3 import muscles_,sculpte_torse,normales_; from coiffes import bandeau_
from tenues import poil_; from soleil import lambrequins
P3_=lambda *a:np.array(a,float)
# ---- l'arquebuse : comme l'arbalète, 0 à la main de tir, Z vers la cible, X vers le haut, Y à droite
BOUCHE=.800
def arquebuse_(X):
    """le long canon de fer aux nuages d'or, le fût de bois rouge, la crosse courte des tireurs ; le serpentin (une clé de forme) lâche la mèche dans le bassinet"""
    k=14; rg=lambda z,l,h,x0,e=.7:[(x0+h/2*np.sign(cos(a))*abs(cos(a))**e,l/2*np.sign(sin(a))*abs(sin(a))**e,z) for a in(2*pi*j/k for j in range(k))]
    fut=[(-.262,.026,.060,-.062),(-.255,.034,.072,-.060),(-.215,.036,.070,-.050),(-.160,.033,.052,-.032),(-.095,.030,.040,-.012),(-.040,.031,.040,-.002),(.010,.036,.048,.0),(.070,.038,.050,.0),(.160,.036,.044,.0),(.400,.032,.036,.002),(.640,.028,.030,.004),(.690,.024,.024,.004)]; G=[rg(*f) for f in fut]
    O=[objet('fut',[p for l in G for p in l],[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(len(G)-1) for j in range(k)]+[tuple(range(k))[::-1],tuple((len(G)-1)*k+j for j in range(k))],X.bois_r)]
    n=8; pr=[(-.030,.0165),(.10,.0165),(.45,.0140),(.745,.0128),(.752,.0168),(.790,.0172),(BOUCHE,.0160)]; xc=.0265; C=[[(xc+r*cos(a+pi/8),r*sin(a+pi/8),z) for a in np.linspace(0,2*pi,n,endpoint=False)] for z,r in pr]; C.append([(xc+.0080*cos(a+pi/8),.0080*sin(a+pi/8),BOUCHE) for a in np.linspace(0,2*pi,n,endpoint=False)]); C.append([(xc+.0075*cos(a+pi/8),.0075*sin(a+pi/8),BOUCHE-.05) for a in np.linspace(0,2*pi,n,endpoint=False)])
    O.append(objet('canon',[p for l in C for p in l],[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(C)-1) for j in range(n)]+[tuple((len(C)-1)*n+j for j in range(n)),tuple(range(n))[::-1]],X.fer_n,False))
    for z,w in((.150,.016),(.330,.012),(.520,.012),(.665,.016)): q=np.interp(z,[p[0] for p in pr],[p[1] for p in pr]); O.append(tube('frette',[(.011+(.017+q)*cos(a),(.0215 if z<.3 else .0190)*sin(a),z+e) for e in(-w/2,0,w/2) for a in np.linspace(0,2*pi,17)],.0032,X.or_,res=1))
    for z,s in((.235,1.),(.430,.8)): O.append(tube('incruste',[(xc+.0152+.0006*s,.0085*s*sin(t*3.1),z+t*.030) for t in np.linspace(-1,1,17)],.0019,X.or_,res=1))
    O+=[boite('visee',xc+.014,xc+.026,-.004,.004,.020,.034,X.or_,.001),boule_('guidon',(xc+.018,0,.775),.0042,X.or_,(1.4,.8,1),1),tube('sous-garde',[(-.024,0,.055),(-.046,0,.040),(-.050,0,.005),(-.030,0,-.022)],.0036,X.or_,res=2),tube('detente',[(-.022,0,.012),(-.040,0,.004)],.0032,X.or_,res=1)]
    O+=[grille('platine',[[(-.010+.024*u*(1-.3*abs(v)),.0195+.0010*(1-v*v),.020+.075*v) for u in(-1,-.6,0,.6,1)] for v in np.linspace(-1,1,9)],X.or_,False),revolution('bassinet',[(.001,0),(.010,.001),(.0115,.010),(.0085,.010),(.0075,.004),(.001,.004)],X.or_,14)]; O[-1].data.transform(M.Translation((xc-.004,.0225,.052))@M.Rotation(pi/2,4,'Y'))
    O+=[corde('meche',[(-.012,.024,.000),(-.030,.034,.030),(-.040,.028,.085),(-.030,.022,.150),(-.034,.016,.215),(-.026,.020,.235),(-.018,.0225,.21),(-.026,.026,.17)],.0042,X.chanvre,2)]
    base=_joint('arbalete',O); rep=lambda o:o.data.attributes.new('repos','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array([v.co for v in o.data.vertices],dtype='f4').ravel()); rep(base)
    def chien(b):
        a0=rad(62 if b else 10); p=P3_(-.004,.0245,.000); d=P3_(sin(a0),0,cos(a0)); q=P3_(cos(a0),0,-sin(a0)); c=[p,p+d*.016-q*.004,p+d*.034+q*.004,p+d*.046+q*.0,p+d*.056-q*.010,p+d*.052-q*.018]; return _joint('arc',[boule_('axe',tuple(p),.0075,X.or_,(1,.6,1),2),tube('serpentin',[tuple(x) for x in c],lambda u:.0042*(1-.3*u),X.or_,res=2),tube('bout-meche',[tuple(c[-1]+d*.004),tuple(c[-1]-q*.012-d*.004)],.0038,X.chanvre,res=1),boule_('braise',tuple(c[-1]-q*.014-d*.005),.0042,X.braise,n=1)])
    a,b=chien(0),chien(1); a.shape_key_add(name='base'); kb=a.shape_key_add(name='bande'); co=np.empty(len(b.data.vertices)*3,dtype='f4'); b.data.vertices.foreach_get('co',co); kb.data.foreach_set('co',co); rep(a); bpy.data.objects.remove(b)
    g=_joint('carreau',[tube('baguette',[(0,0,z) for z in np.linspace(0,.60,6)],.0052,X.bois_s,res=2),revolution('refouloir',[(.001,-.002),(.0085,0),(.0085,.020),(.0052,.030)],X.or_,12),revolution('bague',[(.0052,.580),(.0072,.582),(.0072,.602),(.001,.604)],X.or_,12)]); return {'arbalete':base,'arc':a,'carreau':g}
def cartouches(A,X,T,z,a0=-62,a1=62,n=7):
    """les douze apôtres : des étuis de bambou bouchés, pendus à la ceinture, chacun contient une charge"""
    O=[]
    for i,a in enumerate(np.linspace(a0,a1,n)):
        o=_joint('cartouche',[revolution('etui',[(.001,-.082),(.0125,-.080),(.0140,-.070),(.0140,-.012),(.0125,-.008),(.001,-.008)],X.bambou,14),revolution('bouchon',[(.0100,-.010),(.0112,.004),(.0085,.010),(.001,.012)],X.bois_s,12),revolution('ligature',[(.0140,-.048),(.0158,-.045),(.0158,-.038),(.0140,-.035)],X.rouge,14),tube('anse',[(-.007,0,.002),(-.008,0,.030),(0,0,.040),(.008,0,.030),(.007,0,.002)],.0022,X.rouge,res=1)]); O.append(pose_taille(A,o,T,a,z,.020,(-1)**i*3.))
    return O
def arquebusier(X):
    """l'arquebusier : chapeau rond laqué aux fleurs d'or, cuirasse lacée, culotte de soie du camp, les charges de bambou à la ceinture"""
    matieres_samourais(X); matieres_legeres(X); X.bois_r=bois_('bois_r',(.120,.036,.016),.28,.5); X.fer_n=metal_('fer_n',(.150,.150,.158),.30,.35,patine=(.050,.040,.036),martele=.10,vieux=.7); X.braise=m_uni('braise',(1.,.16,.02),.6,0,.2); principe(X.braise).inputs['Emission Color'].default_value=(1.,.20,.03,1); principe(X.braise).inputs['Emission Strength'].default_value=3.; X.bambou=bois_('bambou',(.36,.235,.095),.42,.35)
    A=corps_sam(X,.78,.42); zc=A['mes']['zc']; X.soie_p=soie_('soie_p',tuple(x*.8 for x in BLEU_S)); X.equipe+=[X.soie_p]; O=peau_m(A,X)+braies_s(A,X,.452,X.soie_p,.066)+manches_s(A,X)+col_s(A,X); Cu=cuirasse_s(A,X,glands=False,nl=56); O+=Cu; J=jupe_s(A,X,.665,d=.030,evase=.15); O+=J
    O+=tassettes_s(A,X,((0,.074),(74,.082),(-74,.082),(148,.078),(-148,.078)),.170,3,sur=J[0])+epaules_s(A,X,.165,.185,3,.084)+canons_s(A,X)+guetres_s(A,X,.475,X.cuirn,X.rouge)+sandales_s(A,X)
    Ta=Taille(prends(Cu,'lamelles')+J,zc-.12,zc+.12); O+=obi(A,X,Ta,zc+.016,.052,X.rouge_s,ec=.010)+noeud_obi(A,X,Ta,zc+.016,-86,X.rouge_s,(.14,.20),.020,.9)+cartouches(A,X,Ta,zc+.004)+[pose_taille(A,poche_s(X,.092,.092,.046,X.cuirn),Ta,96.,zc-.030,.040,-4),pose_taille(A,poche_s(X,.070,.070,.036),Ta,-112.,zc-.030,.036,4)]
    O+=visage(A,X)+cheveux_s(A,X,True)+chapeau_s(A,X,.196,.098,.026,-4,bord=X.laquer,bombe=.046,lien=X.rouge,mat=X.laque,cotes=8,ors=((-22,.60,.030),(35,.62,.026),(100,.60,.028),(180,.60,.030),(-100,.60,.028))); A['outils']=arquebuse_(X); A['O']=O; return A
# ---- le grand pavois
def lion(X,k=1.):
    """le mufle de lion en bronze doré, un anneau dans la gueule ; il regarde vers +Z, le haut vers +X"""
    b=lambda x,y,z,r,e=(1,1,1),n=2:boule_('lion',(x*k,y*k,z*k),r*k,X.or_,e,n); O=[b(0,0,.004,.062,(1.05,1.,.45),3),b(-.012,0,.030,.036,(.95,1.05,.75),3),b(-.004,0,.054,.0135,(1.,1.35,.8)),b(.018,0,.044,.013,(2.1,.75,.7))]
    for s in(1,-1):
        O+=[b(-.016,s*.015,.052,.016,(.85,1.,.7)),b(.024,s*.022,.038,.0175,(.55,1.2,.6)),b(.012,s*.022,.043,.0080),b(.052,s*.044,.012,.0150,(1.1,.9,.6)),b(-.004,s*.040,.026,.020,(1.2,.8,.7))]; O[-3].data.materials.clear(); O[-3].data.materials.append(X.laque)
        O+=[tube('croc',[(-.030*k,s*.017*k,.046*k),(-.042*k,s*.018*k,.052*k)],lambda u:.0038*k*(1-.85*u),X.or_,res=1)]
    R=np.random.default_rng(3)
    for r,n,z,q in((.066,13,.004,.0165),(.050,10,.020,.0120)):
        for i in range(n):
            a=2*pi*i/n+(.24 if r<.06 else 0); 
            if r<.06 and cos(a)<-.35: continue
            c=P3_(cos(a),sin(a),0)*r*k; t=np.linspace(0,1.45*2*pi,20); O.append(tube('boucle',[tuple(c+P3_(cos(a),sin(a),0)*q*k*(1-.72*u/t[-1])*math.cos(u)+P3_(-sin(a),cos(a),0)*q*k*(1-.72*u/t[-1])*math.sin(u)*(1 if i%2 else -1)+P3_(0,0,(z+.010*u/t[-1])*k)) for u in t],lambda u:.0062*k*(1-.35*u),X.or_,res=1))
    O.append(tube('anneau',[((-.074+.042*cos(a))*k,.040*sin(a)*k,(.046-.022*(1-cos(a))*.5)*k) for a in np.linspace(0,2*pi,33)[:-1]],.0062*k,X.or_,ferme=True,res=2)); return _joint('lion',O)
def pavois_s(X):
    """le grand bouclier : des planches cintrées, laquées de rouge et de noir, les nuages au pied, les coins ferrés d'or, le mufle de lion au milieu"""
    b,h,w,r=PAV; b-=.02; h+=.12; f=lambda u,d=0.:((r+d)*sin(u*w/r),(r+d)*cos(u*w/r)-r); hb=lambda u:h+.030*(1-u*u); n,m=(8*8+1,60) if FIN else (8*4+1,24); U=np.linspace(-1,1,n); rn=lambda u:.0035*(1-abs(((u+1)*4)%1*2-1)**8)
    P=[[(b+(hb(u)-b)*t,*f(u,.020+rn(u))) for u in U] for t in np.linspace(0,1,m)]; o=grille('face',P,X.g_pavois,False); bro_(o,[((u+1)/2,t) for t in np.linspace(0,1,m) for u in U]); O=[o]
    D=[[(b+(hb(u)-b)*t,*f(u,-.016)) for u in U[::-1][::2]] for t in np.linspace(0,1,9)]; O.append(grille('dos',D,X.bois_s,False)); c=[(b+(hb(u)-b)*t,u) for t,u in [(0,u) for u in U[::2]]+[(t,1) for t in np.linspace(0,1,16)[1:-1]]+[(1,u) for u in U[::-1][::2]]+[(t,-1) for t in np.linspace(1,0,16)[1:-1]]]
    O.append(grille('chant',[[(x,*f(u*(1+.012*(e not in(0,3))),d)) for x,u in c+c[:1]] for e,d in enumerate((-.018,-.018,.026,.026))],X.laque,False)); O.append(tube('jonc',[(x,*f(u,.026)) for x,u in c],.0065,X.or_,ferme=True,res=2))
    def tole(x0,x1,u0,u1,d=.0275,uv=(1.,1.)):
        A_,B_=np.linspace(0,1,9),np.linspace(0,1,11); g=grille('tole',[[(x0+(x1-x0)*a,*f(u0+(u1-u0)*v,d+(.0035 if .02<a<.98 and .02<v<.98 else 0))) for v in B_] for a in A_],X.g_or,False); bro_(g,[(v*uv[0],a*uv[1]) for a in A_ for v in B_]); O.append(g)
        for a in(.16,.84):
            for v in(.14,.86): O.append(boule_('clou',(x0+(x1-x0)*a,*f(u0+(u1-u0)*v,d+.0045)),.0080,X.or_,(1,1,.8),2))
    for s in(1,-1):
        u=lambda a:s*a
        for x0,x1,l in((b+.004,b+.125,.30),(h-.105,h+.010,.30)): tole(x0,x1,*sorted((u(1.),u(1-l))),uv=(.6,1.))
        for x in(b+.33,b+.60,b+.87): tole(x-.042,x+.042,*sorted((u(1.),u(.83))),uv=(.35,1.))
    li=lion(X,1.35); cx=b+.70; li.data.transform(M.Translation((cx,*f(0,.026)))); O.append(li)
    for x in(b+.18,b+.55,b+.95): O.append(grille('traverse',[[(x+e,*f(u,-.018-k)) for u in U[::-1][::4]] for e,k in((-.026,0),(-.026,.018),(.026,.018),(.026,0))],X.bois_s,False))
    O+=[tube('poignee',[(-.085,0,-.016),(-.070,0,-.070),(.070,0,-.070),(.085,0,-.016)],.015,X.cuirn,res=2)]; return _joint('pavois',O)
def pavesier(X):
    """le porteur du grand pavois : bandeau noué, chignon, cuirasse lacée, kimono à vagues, ceinture rouge ; un sabre court"""
    matieres_samourais(X); matieres_legeres(X); X.g_pavois=grave_('g_pavois','sam-pavois',0.,.34,prof=.0035,vieux=.5); principe(X.g_pavois).inputs['Coat Weight'].default_value=.18; X.bandeau=soie_('bandeau',BLEU_S); X.equipe+=[X.bandeau]
    A=corps_sam(X,.92,.52); zc=A['mes']['zc']; O=peau_m(A,X)+braies_s(A,X,.452,X.noir,.040)+manches_s(A,X,.34)+col_s(A,X); Cu=cuirasse_s(A,X,nl=58); O+=Cu; J=jupe_s(A,X,.560,d=.030,evase=.15); O+=J
    O+=tassettes_s(A,X,((0,.070),(68,.080),(-68,.080),(140,.080),(-140,.080)),.200,4,sur=J[0])+epaules_s(A,X,.205,.200,4,.090)+canons_s(A,X)+jambieres_s(A,X,.455,False)+sandales_s(A,X,X.rouge); Ta=Taille(prends(Cu,'lamelles')+J,zc-.10,zc+.10)
    O+=obi(A,X,Ta,zc+.010,.062,X.rouge_s,ec=.012)+noeud_obi(A,X,Ta,zc+.010,-20,X.rouge_s,(.24,.33),.024,1.1); q=Ta.p(56.,zc+.004,.034)[0]; O.append(au_cote(A,X,q,(.40,.62,-.60),(0,0,1),fourreau_(X,.56,poignee=False)))
    H=cheveux_s(A,X); O+=visage(A,X)+H+bandeau_(A,X,X.bandeau,[o for o in H if o.name.split('.')[0]=='cheveux'] or None,z=.050,larg=.036); A['outils']={'epee':sabre(X,.58,.036,.24,.080,'epee'),'pavois':pavois_s(X)}; A['O']=O; return A
# ---- la prêtresse
def baton_s(X,l=2.02):
    """le bâton d'anneaux : une grande boucle d'or, des volutes, une fleur, quatre anneaux qui tintent et les papiers blancs pliés en éclair"""
    zc=l-.155; R=.115; c=lambda r,a,x=0,z=0:(x+r*sin(a),0,zc+z+r*cos(a)); O=[tube('hampe',[(0,0,z) for z in np.linspace(.06,l-.33,16)],.0135,X.laquer,res=3),revolution('talon',[(.001,0),(.012,.004),(.0175,.03),(.0165,.10),(.0190,.11),(.0150,.125)],X.or_,18),revolution('douille',[(.0138,l-.42),(.0190,l-.415),(.0170,l-.395),(.0165,l-.35),(.0215,l-.34),(.0215,l-.325),(.0140,l-.312),(.0110,l-.285),(.0070,l-.27)],X.or_,20)]
    O+=[revolution('bague',[(.0134,z-.02),(.0172,z-.016),(.0160,z-.010),(.0160,z+.010),(.0172,z+.016),(.0134,z+.02)],X.or_,18) for z in(.40,.90,1.32)]; O.append(tube('grand-anneau',[c(R*(1+.0*a),a) for a in np.linspace(-pi*.90,pi*.90,53)],lambda u:.0082*(1-.25*abs(2*u-1)**4),X.or_,res=3))
    for s in(1,-1):
        O.append(tube('volute',[c(R,s*pi*.90),(s*.020,0,zc-R*1.02),(s*.004,0,zc-R*1.12)],.0070,X.or_,res=2)); t=np.linspace(0,1.55*2*pi,34); O.append(tube('volute',[(s*(.058+.034*(1-.60*q/t[-1])*math.cos(pi*.9-q)),0,zc-.040+.034*(1-.60*q/t[-1])*math.sin(pi*.9-q)) for q in t],lambda u:.0056*(1-.45*u),X.or_,res=2)); O.append(tube('volute',[(s*(.056+.030*(1-.60*q/t[-1])*math.cos(-pi*.9+q)),0,zc+.036+.030*(1-.60*q/t[-1])*math.sin(-pi*.9+q)) for q in t],lambda u:.0050*(1-.45*u),X.or_,res=2))
        for a in(1.55,2.25): p=np.array(c(R,s*a)); O.append(tube('anneau',[tuple(p+P3_(.024*math.sin(b)*s,.012*math.sin(b),-.020+.024*cos(b))) for b in np.linspace(0,2*pi,21)[:-1]],.0040,X.or_,ferme=True,res=2))
        for i,(a,y) in enumerate(((1.55,.010),(2.25,-.010))):      # le papier plié : quatre feuillets en éclair
            p=np.array(c(R,s*a))+P3_(s*.003,y,-.043); w=.030; hs=.052; G=[]; O.append(tube('fil',[tuple(p+P3_(0,0,.004)),tuple(p+P3_(0,0,-.010))],.0018,X.rouge,res=1))
            for j in range(4): x=p[0]+s*(.012*j-.004)*(1 if j%2 else .35); y0=p[1]+.004*(-1)**j; z=p[2]-.008-hs*j*.86; k=.012; G.append(objet('papier',[(x-w/2,y0,z),(x+w/2,y0,z+k*s),(x+w/2+s*.010,y0+.003,z-hs+k*s),(x-w/2+s*.010,y0+.003,z-hs)],[(0,1,2,3)],X.papier,False)); m=G[-1].modifiers.new('e','SOLIDIFY'); m.thickness=.0014; G[-1]=maille(G[-1])
            O+=G
    fl=fleur(X,.036,X.or_,(0,-1,0),(0,-.006,zc),0.); f2=fleur(X,.036,X.or_,(0,1,0),(0,.006,zc),0.); O+=[fl,f2,tube('axe',[(0,0,zc-R*1.05),(0,0,zc+R)],.0050,X.or_,res=2),revolution('fleuron',[(.0085,l-.044),(.0125,l-.036),(.0070,l-.026),(.0100,l-.016),(.0045,l-.004),(.001,l+.012)],X.or_,14)]; return _joint('trident',O)
def couronne_s(A,X,H=None):
    """le diadème : un bandeau d'or, sa grande fleur, des rameaux dorés, des bouquets de cerisier aux tempes et leurs pendeloques, les rubans bleus"""
    t=Tour(A,-9,H); an,r,_=t.cercle(.066,.004,72); O=[]; bv=PN.crane_(A)[0]; q=mesures_tete(A); zq=q['yeux']+.074; pt=lambda a,z,e:(lambda u:(lambda h:np.array(h[0])+u*e if h[0] else np.array([0,q['cy'],z])+u*(q['x']+e))(bv.ray_cast(V(np.array([0,q['cy'],z])+u*.4),V(-u),.4)))(np.array([math.sin(rad(a)),-math.cos(rad(a)),0.]))
    w=[pt(a,zq+.010*abs(math.sin(rad(a)))**2,.009) for a in np.linspace(-180,180,73)[:-1]]; O+=[tube('bandeau',[tuple(p+P3_(0,0,e)) for p in w],.0042,X.or_,ferme=True,res=2) for e in(-.007,.007)]+[tube('perles',[tuple(p) for p in w],.0055,X.or_,ferme=True,res=1)]
    def fl(a,z,r,mat,e=.018,t_=0.): p=pt(a,z,e); n=nzv(np.array([math.sin(rad(a)),-math.cos(rad(a)),.18])); O.append(fleur(X,r,mat,tuple(n),tuple(p),t_))
    fl(0,zq+.024,.034,X.or_,.016,.0); fl(-21,zq+.018,.020,X.or_,.013,.4); fl(21,zq+.018,.020,X.or_,.013,.4)
    for a,h,l in((0,.082,0.),(-13,.066,-.012),(13,.066,.012),(-26,.050,-.018),(26,.050,.018)): p=pt(a,zq+.010,.010); O.append(tube('rameau',[tuple(p),tuple(p+P3_(l*.4,.002,h*.55)),tuple(p+P3_(l,.006,h))],lambda u:.0034*(1-.5*u),X.or_,res=1)); O+=[boule_('bouton',tuple(p+P3_(l,.006,h+.004)),.0072,X.or_,(1,.7,1.2),2)]+[boule_('feuille',tuple(p+P3_(l*.6+s*.008,.003,h*.66)),.0060,X.or_,(1.3,.35,.9),1) for s in(1,-1)]
    for s in(1,-1):
        for a,z,rr,t_ in((58,zq+.006,.029,.2),(74,zq+.020,.024,.9),(70,zq-.018,.021,1.7)): fl(s*a,z,rr,None,.017,t_)
        for a,l in((62,.075),(80,.085)):
            p=pt(s*a,zq-.024,.020); O+=[tube('chainette',[tuple(p),tuple(p+P3_(0,0,-l))],.0016,X.or_,res=1)]+[boule_('perle',tuple(p+P3_(0,0,-l*k)),.0038,X.or_,n=1) for k in(.35,.7)]; g=revolution('pendeloque',[(.0050,0),(.0070,-.022),(.0060,-.034),(.001,-.038)],X.or_,10); g.data.transform(M.Translation(V(tuple(p+P3_(0,0,-l))))); O.append(g)
        p=pt(s*92,zq-.010,.012); O.append(ruban('ruban',lisse_p([p,p+P3_(s*.016,.012,-.10),p+P3_(s*.020,.006,-.20),p+P3_(s*.014,-.002,-.30)],16),[(0,.008,0)]*16,X.soie_b,.0018,0.))
    return [lie(_joint('diademe',O),A['arm'],'head')]
def pretresse_s(X):
    """la prêtresse : robe de soie ivoire brodée de vagues d'or, longues manches doublées de rouge, ceinture du camp et ses fleurs d'or, diadème fleuri, cheveux dénoués"""
    matieres_samourais(X); matieres_legeres(X); A=corps_sam(X,.36,.28,'sam-archere',sexe='female',tete=1.12,nue=True); zc,dz=A['mes']['zc'],A['dz']; X.papier=etoffe('papier',(.80,.78,.72),.4,ech=16); iv=(.62,.560,.460)
    def ivoire(nom): m=etoffe(nom,iv,.55,var=.05,ombre=(.92,.86,.80),ech=9,rug=.50); p=principe(m); p.inputs['Sheen Weight'].default_value=.18; p.inputs['Specular IOR Level'].default_value=.38; return m
    X.ivoire_r=borde(ivoire('ivoire_r'),.052,.440,3,'sam-robe'); X.ivoire_b=ivoire('ivoire_b'); X.ivoire_m=borde_attr(seme_(ivoire('ivoire_m'),ech=1.9,force=.0),'sam-robe'); X.or_soie=soie_('or_soie',(.46,.27,.085))
    O=[peau(A,'peau',lambda C,D:(C[:,2]>1.40+dz)|(mains_(D)+D['lowerarm_l']+D['lowerarm_r']>.55),X.chair)]+(Ha:=haut_s(A,X,X.ivoire_b,-.50,.018))+manches_k(A,X,X.ivoire_m,.72,.074,.066,.205,doublure=X.rouge_s,haut=.30,tours=1)+col_s(A,X,((X.blanc_s,.000,-.0230),(X.rouge_s,.0035,-.0080),(X.ivoire_b,.0070,.0100),(X.rouge_s,.0100,.0300)),1.300,.0165,sur=Ha)
    r,G,b=robe_longue(A,X,X.ivoire_r,X.or_soie,zc,.050,22,.036,.27,.016,filet=False); jette(r[1:]); R=r[0]; O.append(R); Ta=Taille([o for o in O if o.name.split('.')[0]=='corsage']+[R],zc-.14,zc+.20); A['tronc_bas']=Taille([R],.10,zc,c=(0.,-.012),flou=(1.,5.))
    O+=obi(A,X,Ta,zc+.045,.130,X.soie_b,ec=.006,tours=4)+obi(A,X,Ta,zc+.045,.022,X.rouge_s,ec=.018,tours=1)+noeud_obi(A,X,Ta,zc+.010,0,X.soie_b,(.40,.52),.018,.8,frange=X.cordb,ecarts=(-.012,.014)); f=poids_taille(A,zc)
    for z,rr in((zc+.118,.050),(zc+.036,.046)):
        for k,(q,e) in enumerate(((1.,.022),(.62,.034))): p=Ta.p(0.,z,e)[0]; O.append(coud(fleur(X,rr*q,X.or_,(0,-1,.05),tuple(p),.63*k),A,f))
    for s in(1,-1):
        a=Ta.p(s*34.,zc-.020,.016)[0]; g=[Ta.p(s*34.,zc-.020-.0*q,.016)[0]*(1,1,0)+P3_(0,-.004*q,zc-.02-.20*q) for q in np.linspace(0,1,8)]; T2=A['tronc_bas']; g=[T2.p(s*34.,zc-.02-.20*q,.014)[0] for q in np.linspace(0,1,8)]; O+=[coud(corde('corde',g,.0042,X.rouge,2),A,bas_(A)),coud(gland(X,g[-1],(0,-.05,-1),.085,.015,X.rouge),A,bas_(A))]
    H=cheveux_s(A,X,True); m=X.cheveux if hasattr(X,'cheveux') else poil_('cheveux_p',(.012,.010,.011)); O+=visage(A,X)+H+[longs(A,X,m,long=.50,front=74,fin_=-30,dehors=.082,onde=.003,n=1000 if FIN else 260),longs(A,X,m,nom='meches',long=.36,zone=lambda a,e:(np.abs(a)>52)&(np.abs(a)<80)&(e>2)&(e<34),front=50,n=170 if FIN else 50,fin_=-50,vers_av=.05,graine=8)]+couronne_s(A,X)
    O+=[bande(A,'semelle',(0,0,.012),(0,0,1),.034,X.laquer,.022,lambda C,D:C[:,2]<.10,epais=.0,forme=sol_),peau(A,'tabi',lambda C,D:pied_(C,D)&(C[:,2]<.24),X.blanc_s,.009,1,.004,[((0,0,.20),(0,0,-1))],forme=sol_,groupes=('helper-tights',))]; A['outils']={'trident':baton_s(X)}; A['O']=O; return A
# ---- le colosse
def massue_s(X):
    """la massue de fer cloutée d'or, son grand anneau au bout du manche ; la main à 0, la tête vers +Z"""
    O=[tube('manche',[(0,0,z) for z in np.linspace(-.34,.42,12)],.0225,X.fer_n,res=3)]+[tube('gaine',[((.0232)*cos(a),(.0232)*sin(a),-.26+.0088*a) for a in np.linspace(0,2*pi*11,260)],.0060,X.cuirn,res=1),tube('anneau',[(.062*cos(a),0,-.415+.062*sin(a)) for a in np.linspace(0,2*pi,33)[:-1]],.0165,X.or_,ferme=True,res=3)]
    O+=[revolution('bague',[(.022,z-h/2),(.030,z-h/2+.004),(.027,z-h/2+.012),(.027,z+h/2-.012),(.030,z+h/2-.004),(.022,z+h/2)],X.or_,20) for z,h in((-.325,.045),(-.268,.028),(.345,.028))]; f=lambda z:float(np.interp(z,[.36,.40,.50,.80,1.06,1.14,1.18],[.030,.046,.056,.071,.080,.070,.030])); Z=np.r_[np.linspace(.36,1.10,20),1.14,1.165,1.18]; n=48 if FIN else 24
    P=[[(f(z)*(1+.030*cos(8*a))*cos(a),f(z)*(1+.030*cos(8*a))*sin(a),z) for a in np.linspace(0,2*pi,n+1)] for z in Z]; O.append(grille('tete',P,X.fer_n)); O.append(revolution('bout',[(.030,1.18),(.016,1.188),(.001,1.190)],X.fer_n,20)); O.append(revolution('collet',[(.033,.372),(.050,.380),(.056,.395),(.060,.455),(.066,.465),(.066,.480),(.054,.486)],X.g_or if False else X.or_c,28))
    for i,z in enumerate(np.linspace(.555,1.095,6)):
        for j in range(8): a=2*pi*(j+.5*(i%2))/8; r=f(z)*1.0; o=revolution('clou',[(.0165,.0),(.0165,.004),(.0125,.009),(.0065,.017),(.001,.021)],X.or_,12); o.data.transform(M.Translation((r*cos(a),r*sin(a),z))@M.Rotation(a,4,'Z')@M.Rotation(pi/2,4,'Y')); O.append(o)
    return _joint('pic',O)
def masque_o(A,X):
    """le masque du démon : une peau de laque rouge moulée sur le visage, les arcades froncées cernées d'or, la gueule ouverte, les défenses qui remontent, les cornes en lyre"""
    q=mesures_tete(A); ye,cy=q['yeux'],q['cy']; P,I=A['P'],A['I']; xe=abs(P[I['helper-l-eye']].mean(0)[0]); K=np.array([P[i] for i in I['body'] if abs(P[i][0])<.006 and P[i][1]<cy and ye-.16<P[i][2]<ye+.03]); s=xe/.0335; g=lambda u,w:np.exp(-(u/w)**2)
    men=K[np.argmin(K[:,2]+K[:,1]*.5)]; H_=ye-men[2]; zb=ye-.66*H_; yb=K[np.argmin(abs(K[:,2]-zb))][1]      # la bouche
    arc=lambda x:.0135+.34*(x-.012)-1.6*np.clip(x-.050,0,1)**1.2; pli=lambda x,z,a,b,w:g(np.hypot(x-(a[0]+(b[0]-a[0])*np.clip(((x-a[0])*(b[0]-a[0])+(z-a[1])*(b[1]-a[1]))/((b[0]-a[0])**2+(b[1]-a[1])**2),0,1)),z-(a[1]+(b[1]-a[1])*np.clip(((x-a[0])*(b[0]-a[0])+(z-a[1])*(b[1]-a[1]))/((b[0]-a[0])**2+(b[1]-a[1])**2),0,1))),w)
    def sculpte(Q):
        x=np.abs(Q[:,0])/s; z=(Q[:,2]-ye)/s; d=.0085+0*x
        d=d+.0165*g(z-arc(x),.0070)*st(x,.002,.012)*(1-st(x,.060,.074))            # les arcades, qui plongent vers le nez et remontent aux tempes
        d=d+.0065*pli(x,z,(.007,.026),(.040,.050),.0042)+.0055*pli(x,z,(.006,.042),(.030,.066),.0042)-.0050*g(x,.0030)*st(z,.010,.024)            # les plis du front, en flammes
        d=d+.0110*g(z+.022-.12*(x-.045),.0095)*g(x-.046,.015)            # les pommettes
        d=d+.0050*g(z+.037,.0075)*g(x-.0175,.0060)+.0026*np.cos(z*2*pi/.0078)*g(z-.001,.0125)*g(x,.0125)            # les narines, les rides du nez
        d=d+.0075*pli(x,z,(.023,-.032),(.046,-.066),.0050)            # le pli de la joue
        mo=np.sqrt((x/.044)**2+((Q[:,2]-zb)/s/.0185)**2); d=d+.0085*g(mo-1.20,.17)-.0045*(1-st(mo,.6,1.)); d=d+.0100*g((Q[:,2]-men[2]-.012)/s,.011)*g(x,.020); return d-.0055*(1-st(np.hypot((x-.0335)/.020,(z+.001)/.0115),.75,1.25))
    zone=lambda C,D:(D['head']>.6)&(C[:,1]<cy-.004)&(C[:,2]<ye+.100*s)&(C[:,2]>men[2]-.030)&(np.abs(C[:,0])<.090*s)&~((np.abs(np.abs(C[:,0])-xe)<.0150*s)&(np.abs(C[:,2]-ye)<.0062*s))&~((np.abs(C[:,0])<.034*s)&(np.abs(C[:,2]-zb)<.0105*s))
    m=peau(A,'masque',zone,X.laque_m,sculpte,2,.004,[((0,0,ye+.082*s),(0,-.25,-1)),((0,0,men[2]-.004),(0,-.55,1))]+[((k*.071*s,0,0),(-k,0,0)) for k in(1,-1)],groupes=('body',)); O=[m]; bv=appui([m])[0]; su=lambda x,z,e=0.:(lambda h:np.array(h[0]) if h[0] else P3_(x,men[1],z))(bv.ray_cast(V((x,-1.2,z)),V((0,1,0)),1.4))+P3_(0,-e,0); B=[]
    B.append(grille('gueule',[[(x_*.040*s,yb-.0045+.024*x_**2,zb+z_*.0150*s*math.sqrt(max(0,1-.75*x_**2))) for x_ in np.linspace(-1,1,17)] for z_ in(-1,-.5,0,.5,1)],X.noir_g))
    for sg in(1,-1):      # les dents, deux rangs, les crocs du haut, les défenses du bas
        for x_ in np.linspace(-.029,.029,9): B.append(boule_('dent',(x_*s,yb-.0085+.55*x_**2/.036,zb+sg*.0100*s),.0047*s,X.croc,(.80,.8,1.25),2))
        a=P3_(sg*.0265*s,yb-.0100,zb+.0100*s); B.append(tube('croc',[tuple(a),tuple(a+P3_(sg*.002,-.006,-.010*s)),tuple(a+P3_(sg*.001,-.004,-.0215*s))],lambda u:.0056*s*(1-.93*u**1.4),X.croc,res=3))
        B.append(tube('defense',[tuple(P3_(sg*x*s,yb+y,zb+z*s)) for x,y,z in((.034,.004,-.004),(.043,-.012,-.010),(.0530,-.014,-.002),(.0575,-.010,.018),(.0555,-.004,.040),(.0500,-.001,.054))],lambda u:.0088*s*(1-.95*max(0,u)**1.7),X.croc,res=4))
        B.append(tube('orbite',[tuple(su(sg*xe+.0190*s*cos(a),ye+.0085*s*math.sin(a)+.0035*s*cos(a),.0015)) for a in np.linspace(0,2*pi,29)[:-1]],.0022,X.or_,ferme=True,res=2))
        B.append(tube('liseré',[tuple(su(sg*x_*s,ye+(float(arc(x_))+.0062)*s,.0005)) for x_ in np.linspace(.007,.066,18)],lambda u:.0023*(1-.45*abs(2*u-1)**3),X.or_,res=2))
        w=su(sg*.048*s,ye+.060*s,-.012); T_=np.linspace(0,1,19); cr=[tuple(w+P3_(sg*.062*math.sin(pi*.70*t),.010*t,.170*t**1.06)) for t in T_]; rc=lambda t:.0190*(1-t)**.70+.0010; B.append(tube('corne',cr,rc,X.or_c,res=4)); B+=[tube('strie',[tuple(np.array(cr[i])+(rc(T_[i])+.0004)*(P3_(cos(a),math.sin(a),-sg*cos(a)*.55*math.cos(pi*.70*T_[i])))) for a in np.linspace(0,2*pi,17)[:-1]],.0019,X.or_,ferme=True,res=1) for i in range(1,8)]
        B.append(tube('collet',[tuple(np.array(cr[0])+.0205*P3_(cos(a),math.sin(a)*.9,-sg*cos(a)*.5)+P3_(0,0,.004)) for a in np.linspace(0,2*pi,21)[:-1]],.0040,X.or_,ferme=True,res=2))
    p=su(0,ye+.060*s,.003); B+=[boule_('joyau',tuple(p),.0085,X.or_,(.8,.5,1.6),2)]+[boule_('joyau',tuple(p+P3_(k*.010,.001,-.004)),.0055,X.or_,(.7,.5,1.5),2) for k in(1,-1)]; o=_joint('masque-or',B); A['menton']=men; return O+[lie(o,A['arm'],'head')]
def collier_p(A,X,B):
    """le collier de grosses perles d'or et de bois, serrées l'une contre l'autre, posé sur la poitrine"""
    dz=A['dz']; O=[]; c=(0.,.004); ry=lambda a,i:(.0205+.0170*math.cos(rad(a/2))**3)*(1. if i%2==0 else .62)
    def pos(a,rr): k=math.cos(rad(a/2))**1.5; z=1.487+dz-.150*k; g=rad(a)-pi/2; h=autour_(B,g,z,c,.12); return P3_(c[0]+cos(g)*(h+rr*.62),c[1]+math.sin(g)*(h+rr*.62),z)
    for s in(1,-1):
        a=0.; i=0; p=pos(0,ry(0,0)); L_=[(p,ry(0,0),0)]
        while a<174:
            i+=1; r0=L_[-1][1]; b=a
            while b<176 and np.linalg.norm(pos(s*b,ry(b,i))-L_[-1][0])<r0+ry(b,i)+.0015: b+=.75
            a=b
            if a<174: L_.append((pos(s*a,ry(a,i)),ry(a,i),i))
        O+=[boule_('perle',tuple(p),rr,X.or_c if i%2==0 else X.bois_v,(1,1,1),3) for p,rr,i in(L_ if s>0 else L_[1:])]
    return [coud(o,A,poids_buste(A)) for o in O]
def colosse(X):
    """le colosse : masque de démon aux cornes d'or, crinière noire, bras nus, une seule épaule d'armure, l'énorme corde rouge nouée à la taille"""
    matieres_samourais(X); matieres_legeres(X); X.fer_n=metal_('fer_n',(.085,.080,.080),.36,.40,patine=(.045,.028,.020),martele=.40,vieux=1.1); X.laque_m=laque_('laque_m',(.30,.0135,.0100),.17,use=(.16,.050,.024),vieux=.8); X.noir_g=m_uni('noir_g',(.012,.004,.004),.6); X.croc=cuir_('croc',(.60,.385,.135),.24,.30,.3); X.poil_m=m_uni('poil_m',(.014,.011,.010),.55); X.bois_v=bois_('bois_v',(.155,.060,.028),.25,.5); X.brule=etoffe('brule',(.030,.022,.022),1.2,ombre=(.35,.32,.35),ech=9,rug=.95,sale=(.45,(.090,.055,.034)))
    A=corps_sam(X,1.24,.74,'sam-samourai'); zc,dz,ep=A['mes']['zc'],A['dz'],A['mes']['ep']; X.chair_c=muscles_(chair('chair_c',(.46,.235,.145))); X.chair=X.chair_c
    O=[normales_(sculpte_torse(A,peau(A,'peau',lambda C,D:(C[:,2]>.98)|(np.abs(C[:,0])>.27),X.chair)))]+braies_s(A,X,.452,X.brule,.050); ve=peau(A,'gilet',lambda C,D:(tors_(D)>.45)&(C[:,2]>.94+dz),X.noir,lambda Q:.018+plis(Q,16,.008,(1,1,.4)),1,.008,[((k*.158*A['kx'],0,1.35+dz),(-k,0,.10)) for k in(1,-1)]+[((0,0,1.470+dz),(0,-.62,-1)),((0,0,zc-.03),(0,0,1))],lisse=2,groupes=('helper-tights',)); O.append(ve)
    O+=[bande(A,'emmanchure',(k*.158*A['kx'],0,1.35+dz),(k,0,-.10),.018,X.rouge_s,.023,(lambda k:lambda C,D:(tors_(D)+D['upperarm_l']+D['upperarm_r']>.4)&(C[:,2]>1.12+dz)&(C[:,0]*k>.08))(k),epais=.007,lisse=2) for k in(1,-1)]; P=plastron_s(A,X,.030,peint=False); O+=P; J=jupe_s(A,X,.470,X.brule,.024,.17); O+=J
    T=A['tronc']; O+=tassettes_s(A,X,((78,.092),(-78,.092),(136,.080),(-136,.080)),.330,5,sur=J[0],ec=.018); ea=epaules_s(A,X,.250,.236,5,.098); m_=len(ea)//2; O+=ea[:m_-1]; jette(ea[m_-1:]); a_,d_,h_,k_,_l=axe_bras(A,'l'); bs=appui([ve]+P)      # un seul volet : deux cordons le tiennent à la bretelle
    for e in(-.034,.034): p0=a_-d_*.050+h_*.094+k_*e; q0=min((h for h in(b.ray_cast(V((.108*A['kx'],e*.8,2.2)),V((0,0,-1)),2.)[0] for b in bs) if h is not None),key=lambda h:-h.z); q0=np.array(q0)+P3_(0,0,.004); O.append(coud(corde('corde',lisse_p([p0-d_*-.012,p0,(p0+q0)/2+P3_(0,0,.018),q0,q0-P3_(.016,0,.004)],16),.0056,X.rouge,3),A,lambda q:{'clavicle_l':.7,'spine_03':.3}))
    Tb=A['tronc_bas']; O+=[pan_s(A,X,0,.105,.400,ec=.026,evase=.16)]
    Ta=Taille(prends(P,'plastron','flanc')+J,zc-.08,zc+.10); O+=ceinture_corde(A,X,Ta,zc+.012,.0245,2,(4,0),(.24,.34),X.rouge,d=.012)+ceinture_corde(A,X,Ta,zc+.074,.0125,1,(180,0),(.05,.08),X.chanvre,d=.010); O+=collier_p(A,X,appui([ve]+P+[O[0]]))
    # les bras : à droite la corde et le cuir, à gauche le canon laqué ; les jambes : cuir et cordages
    ca=canons_s(A,X,.36,.93); O+=ca; g=lambda c:(lambda C,D:D['lowerarm_'+c]+D['hand_'+c]>.5); O+=[bande(A,'tour',avantbras(A,'r',k,k)[0],avantbras(A,'r',k,k)[1],.018,X.chanvre if i%3 else X.rouge,.030-.010*k,g('r'),groupes=('body',),epais=.014,lisse=3) for i,k in enumerate((.52,.60,.68,.82))]+[bande(A,'tour',avantbras(A,'l',k,k)[0],avantbras(A,'l',k,k)[1],.018,X.chanvre,.030-.010*k,g('l'),groupes=('body',),epais=.014,lisse=3) for k in(.44,.52)]
    for c in 'lr': a,d,h,k_,l=axe_bras(A,c); O.append(bande(A,'bracelet',a+d*l*.66,d,.022,X.rouge,.013,(lambda c:lambda C,D:D['upperarm_'+c]>.5)(c),groupes=('body',),epais=.014,lisse=4))
    kz=A['kz']; O+=guetres_s(A,X,.475,X.cuirn,X.rouge)+[bande(A,'tour',(0,0,z*kz),(sg*.10,.12,1),.026,X.chanvre,.026,(lambda sg:lambda C,D:pied_(C,D)&(C[:,0]*sg>0)&(C[:,2]<.60))(sg),epais=.013,lisse=2) for z in(.225,.265,.385,.420) for sg in(1,-1)]+sandales_s(A,X)
    m=X.poil_c=poil_('criniere',(.016,.012,.011)); O+=visage(A,X)+masque_o(A,X); me=A['menton']; O+=[longs(A,X,m,long=.20,zone=lambda a,e:(e>np.interp(np.abs(a),[0,30,60,80],[36,35,24,6]))&(np.abs(a)<95),n=900 if FIN else 260,peigne=True,monte=.030,dehors=.045,onde=.020,ecart=.016,boucle=1.5),longs(A,X,m,long=.27,zone=lambda a,e:(np.abs(a)>70)&(e>np.interp(np.abs(a),[70,90,110,180],[20,10,-12,-28])),front=124,n=1000 if FIN else 280,fin_=-22,monte=.022,dehors=.062,onde=.026,ecart=.016,boucle=1.4,graine=8)]+PN.faisceau(A,[m],[me+P3_(0,.004,.004),me+P3_(0,-.004,-.018),me+P3_(0,.000,-.040),me+P3_(0,.010,-.058)],lambda u:float(np.interp(u,[0,.3,1],[.024,.020,.003])),1100 if FIN else 260,graine=3,depart=(0,.25),long_=(.55,1.),nom='barbiche',ray=.0004 if FIN else .0014,vague=.0015); A['outils']={'pic':massue_s(X)}; A['O']=O; return A
# ---- l'homme de l'ombre
def etoile_s(X,r=.074):
    """l'étoile de jet : quatre pointes d'acier affûtées, un trou au milieu ; tenue entre les doigts, elle dépasse de la main"""
    P=[];n=4; e=.0045
    for i in range(n*2): a=pi*i/n; q=r if i%2==0 else r*.36; P.append((q*cos(a),q*sin(a)))
    c=[(.013*cos(2*pi*i/(n*2)),.013*sin(2*pi*i/(n*2))) for i in range(n*2)]; m=n*2; V_=[(x,-.0008,z) for x,z in P]+[(x*.9,-e,z*.9) for x,z in c]+[(x*.9,e,z*.9) for x,z in c]+[(x,.0008,z) for x,z in P]; F=[(i,(i+1)%m,m+(i+1)%m,m+i) for i in range(m)]+[(m+i,m+(i+1)%m,2*m+(i+1)%m,2*m+i) for i in range(m)]+[(2*m+i,2*m+(i+1)%m,3*m+(i+1)%m,3*m+i) for i in range(m)]+[(3*m+i,3*m+(i+1)%m,(i+1)%m,i) for i in range(m)]
    o=objet('etoile',V_,F,X.lame_s,False); bro_(o,[(0,0)]*m+[(0,.8)]*(2*m)+[(0,0)]*m); o.data.transform(M.Translation((0,0,.050))); return _joint('epee',[o])
def cagoule_(A,X,mat,fe,nz=58,na=112):
    """la cagoule : une toile tendue d'une bosse à l'autre de la tête (jamais moulée sur le nez ni les oreilles), qui tombe du menton au cou et plisse d'une oreille à l'autre ; fe : l'ouverture des yeux"""
    from scipy.spatial import ConvexHull; from scipy.ndimage import gaussian_filter as gf_; dz=A['dz']; q=mesures_tete(A); ye,cy=q['yeux'],q['cy']; b=moule(A,lambda C,D:(D['head']+D['neck_01']+D['spine_03']>.5)&(C[:,2]>1.36+dz)); P=np.array([v[:] for v in A['P']]); P=P[(P[:,2]>ye-.112)&(P[:,2]<ye+.30)&(np.abs(P[:,0])<.12)&(np.abs(P[:,1]-cy)<.14)]; e=ConvexHull(P).equations
    zb,zh=1.425+dz,ye+.030; nb=round(nz*.68); az=np.linspace(-pi,pi,na,endpoint=False); O_,U=[],[]      # des tranches jusqu'au-dessus des yeux, puis une coupole
    for i in range(nz):
        if i<nb: z=zb+(zh-zb)*i/(nb-1); O_.append((0,cy,z)); U.append(np.stack([np.sin(az),-np.cos(az),0*az],-1))
        else: h=(i-nb+1)/(nz-nb)*pi/2*.985; O_.append((0,cy,zh)); U.append(np.stack([np.sin(az)*cos(h),-np.cos(az)*cos(h),0*az+math.sin(h)],-1))
    O_=np.array(O_); U=np.array(U); n=U@e[:,:3].T; k=-(O_@e[:,:3].T+e[:,3])[:,None,:]; t=np.where(n>1e-6,k/np.maximum(n,1e-6),9.).min(2); t=np.where((k>=0).all(2),t,0.)
    co=np.array([[(lambda h:(np.array(h[0])-o)@u if h[0] is not None else 0.)(b.ray_cast(V(o+u*.5),V(-u),.5)) for u in l] for o,l in zip(O_,U)])
    z=O_[:,None,2]+U[:,:,2]*np.maximum(t,co)-ye; x=U[:,:,0]*np.maximum(t,co); av=U[:,:,1]<-.2; oe=np.where(av,((np.abs(x)/.051)**4+(np.abs(z-.003)/.0255)**4)**.25,9.)
    a=np.degrees(np.arctan2(U[:,:,0],-U[:,:,1])); nuque=st(np.abs(a),95,140)*(1-st(z,-.085,-.030)); r=np.maximum(co+(np.maximum(t,co)-co)*(1-.85*nuque),co)
    for i in range(nb-2,-1,-1): r[i]=np.maximum(r[i],r[i+1]-.0068)      # la toile ne rentre pas d'un coup sous le menton
    r=np.pad(r,((0,0),(12,12)),mode='wrap'); r=np.maximum(gf_(r,(1.3,1.6)),r-.0012)[:,12:-12]; w=(1-st(oe,1.02,1.7))*(.15+.85*st(z,-.034,-.008)); r=r*(1-w)+np.maximum(co,r-.012)*w; po=st(np.arange(nz),nz-9,nz-2)[:,None]; r=r*(1-po)+gf_(np.pad(r,((0,0),(28,28)),mode='wrap'),(1.,14.))[:,28:-28]*po; cote=st(np.abs(a),10,46)*(1-st(np.abs(a),120,160))
    voile=np.sin((z+.050*np.cos(np.radians(a)*1.15))*2*pi/.0215+1.1*np.sin(a/19.))*cote*(1-st(z,-.036,-.014))*st(z,-.175,-.130); tete=np.sin(np.radians(a)*8+2.4*np.sin(z*44)+a/35)*st(z,.070,.090)*(1-st(z,.100,.122))
    r=r+.0072+(.0021*voile+.0010*tete)*st(oe,1.1,1.6); Q=O_[:,None,:]+U*r[:,:,None]; som=Q[-1].mean(0)+(0,0,.0012); S_=[tuple(p) for l in Q for p in l]+[tuple(som)]; F=[]
    for i in range(nz-1):
        for j in range(na):
            f=(i*na+j,i*na+(j+1)%na,(i+1)*na+(j+1)%na,(i+1)*na+j)
            if not fe(np.mean([S_[k] for k in f],0)[None])[0]: F.append(f)
    F+=[((nz-1)*na+j,(nz-1)*na+(j+1)%na,len(S_)-1) for j in range(na)]; o=objet('cagoule',S_,F,mat); [setattr(p,'use_smooth',True) for p in o.data.polygons]; h0=float(A['B']['head'][0][2]); coud(o,A,lambda q:(lambda f:(lambda t:{'head':t,'neck_01':1-t})(float(f*st(q[2]-ye,-.158,-.112)+(1-f)*st(q[2],h0-.015,h0+.045))))(float(st(cy-q[1],-.015,.045)))); m=o.modifiers.new('ep','SOLIDIFY'); m.thickness=.004; m.offset=-1; m=o.modifiers.new('sub','SUBSURF'); m.levels=m.render_levels=1; return o
def bandeau_nuit(A,X,mat,sur,z=.054,larg=.034,penche=.024):
    """le bandeau serré sur la cagoule, plus bas sur la nuque, son nœud et ses deux bouts"""
    q=mesures_tete(A); ye,cy=q['yeux'],q['cy']; b=appui(sur); G=[]; zb=lambda t,h:ye+z-penche*(.5-.5*np.cos(t))+h*larg
    for h,e in((-.5,.0002),(-.47,.0030),(-.25,.0044),(0,.0050),(.25,.0044),(.47,.0030),(.5,.0002)): G.append([(lambda r,zz:(sin(t)*r,cy-cos(t)*r,zz))(autour_(b,t-pi/2,zb(t,h),(0,cy),.10)+e+.0008*math.sin(t*9+h*5),zb(t,h)) for t in np.linspace(-pi,pi,81)[:-1]])
    n=G[3][0]; O=[grille('bandeau',G,mat),boule_('noeud',(0,n[1]+.007,n[2]),.0120,mat,(1.15,.8,1.),3)]
    for s,l in((1,.150),(-1,.120)):
        g=[]
        for i in range(12): u=i/11; w=.010+.009*u; c=np.array((s*(.006+.034*u+.006*sin(u*5)),n[1]+.010+.026*sin(u*2.4)-.004*u,n[2]-.004-l*u)); g.append([tuple(c+(-w*s,0,-.003)),tuple(c+(0,.003*sin(u*9),0)),tuple(c+(w*s,.002,.003))])
        p=grille('noue',g,mat,False); m=p.modifiers.new('e','SOLIDIFY'); m.thickness=.002; O.append(p)
    return [lie(o,A['arm'],'head') for o in O]
def plaque_front(A,X,sur):
    """la plaque de fer du bandeau, sa fleur d'or"""
    q=mesures_tete(A); ye=q['yeux']; b=appui(sur); G=[[(x,devant_(b,x,ye+z)-.0065-.0016*(1-(x/.040)**2),ye+z) for x in np.linspace(-.040,.040,13)] for z in np.linspace(.0400,.0680,6)]; o=grille('plaque-front',G,X.fer_n,False); epaissi_(o,.0030,np.array((0,-1,0))); F=[tuple(G[i][j]) for i,j in [(0,j) for j in range(13)]+[(i,12) for i in range(1,6)]+[(5,j) for j in range(11,-1,-1)]+[(i,0) for i in range(4,0,-1)]]
    p=G[2][6]; return [lie(x,A['arm'],'head') for x in(o,tube('jonc',[(x,y-.0008,z) for x,y,z in F],.0016,X.or_,ferme=True,res=2),fleur(X,.0115,X.or_,(0,-1,.05),(0,p[1]-.0030,ye+.0540)))]
def ninja(X):
    """l'homme de l'ombre : tout de nuit vêtu, le visage voilé, l'écharpe du camp au vent, le sabre droit dans le dos"""
    matieres_samourais(X); matieres_legeres(X); X.nuit=etoffe('nuit',(.0165,.0175,.026),1.15,ombre=(.35,.35,.45),ech=10,rug=.92,sale=(.20,(.050,.046,.044))); A=corps_sam(X,.70,.34); zc,dz=A['mes']['zc'],A['dz']; q=mesures_tete(A); ye,cy=q['yeux'],q['cy']
    O=[peau(A,'peau',lambda C,D:((D['head']>.5)&(np.abs(C[:,2]-ye)<.056)&(np.abs(C[:,0])<.074)&(C[:,1]<cy-.01))|(mains_(D)>.30),X.chair)]+braies_s(A,X,.452,X.nuit,.034)+haut_s(A,X,X.nuit,.62,.015,.012)+col_s(A,X,((X.nuit,.000,-.0140),(X.soie_b,.0040,.0060)),1.320,.0180); J=[peau(A,'jupe',lambda C,D:C[:,2]>.36,X.nuit,.022,1,.007,[((0,0,.700),(0,0,1)),((0,0,zc+.02),(0,0,-1))],lisse=3,forme=jupe_(zc,.030,.13,9),groupes=('helper-skirt',))]; O+=J
    X._sans_bretelles=1; Cu=cuirasse_s(A,X,glands=False,d=.026); del X._sans_bretelles; O+=Cu; Ta=Taille(prends(Cu,'lamelles')+J,zc-.10,zc+.10); O+=obi(A,X,Ta,zc+.004,.060,X.soie_b,ec=.010)+noeud_obi(A,X,Ta,zc+.004,158,X.soie_b,(.22,.30),.022)+[pose_taille(A,poche_s(X,.074,.070,.034,X.cuirn),Ta,46.,zc-.020,.034,-3),pose_taille(A,poche_s(X,.066,.066,.032,X.cuirn),Ta,-52.,zc-.020,.034,3)]
    # la cagoule et le voile : seuls les yeux paraissent
    fe=lambda C:(C[:,1]<cy-.02)&((np.abs(C[:,0])/.051)**4+(np.abs(C[:,2]-ye-.003)/.0255)**4<1); O.append(cagoule_(A,X,X.nuit,fe)); m_=O[-1].data; Pc=np.array([v.co[:] for v in m_.vertices]); nb={}      # l'ourlet suit le bord même de l'ouverture
    for p in m_.polygons:
        for e in p.edge_keys: nb[e]=nb.get(e,0)+1
    bo=np.array([(Pc[a]+Pc[b])/2 for(a,b),q in nb.items() if q==1]); bo=bo[(bo[:,1]<cy-.02)&(np.abs(bo[:,0])<.078)&(np.abs(bo[:,2]-ye-.003)<.045)]; an=np.arctan2((bo[:,2]-ye-.003)*2,bo[:,0]); ra=np.hypot(bo[:,0]/2,bo[:,2]-ye-.003); ou=[]
    for t in np.linspace(-pi,pi,49)[:-1]:
        k=np.abs((an-t+pi)%(2*pi)-pi)<.16
        if k.any(): q=np.where(k)[0]; q=q[ra[q]>ra[q].max()*.90]; ou.append(bo[q].mean(0))
    ou=np.array(ou)
    for _ in range(3): ou=(np.roll(ou,1,0)+2*ou+np.roll(ou,-1,0))/4
    O.append(lie(tube('ourlet',[tuple(p) for p in ou+(0,-.002,0)],.0050,X.nuit,ferme=True,res=3),A['arm'],'head'))
    X.fer_n=metal_('fer_n',(.150,.150,.158),.30,.35,patine=(.050,.040,.036),martele=.10,vieux=.7); X.toile2=etoffe('toile2',(.034,.036,.052),1.0,ombre=(.35,.35,.45),ech=12,rug=.90); ba=bandeau_nuit(A,X,X.toile2,prends(O,'cagoule')); ba+=plaque_front(A,X,ba[:1]); O+=ba
    ca=[]; n=64
    for i,t in enumerate(np.linspace(0,2*pi,n,endpoint=False)): ca.append((.092*cos(t)*(1+.03*sin(t*5)),-.006+.092*sin(t)-.020*max(0,-sin(t)),1.475+dz-.030*max(0,-sin(t))+.012*sin(t*3+1)))
    O.append(coud(tube('echarpe-col',ca,lambda u:.030*(1+.16*sin(u*2*pi*4)+.10*sin(u*2*pi*9+1)),X.soie_b,ferme=True,res=3),A,poids_buste(A))); from mages2 import robe_longue as _r
    for s,l in((1,.52),(-1,.44)): G=[[(s*.030+x*(1+.6*t)+.03*s*t,.120+.045*sin(t*2.2)+.006*sin(x*90),1.480+dz-l*t) for x in np.linspace(-.036,.036,7)] for t in np.linspace(0,1,16)]; O.append(drape(A,'pan',G,X.soie_b,poids_buste(A),.004))
    O+=guetres_s(A,X,.475,X.nuit,X.cordb)+sandales_s(A,X)+canons_s(A,X,.66,.96); O+=visage(A,X); bv=appui(prends(Cu,'lamelles'))[0]; h=bv.ray_cast(V((0,.6,1.22+dz)),V((0,-1,0)))[0]; yb=(h.y if h is not None else .13)+.034
    f_=_joint('fourreau',fourreau_(X,.62,X.laque,lo=.22)); f_.data.transform(M.Translation((-.150,yb,1.500+dz))@M.Rotation(rad(-38),4,'Y')@M.Rotation(pi/2,4,'Z')); O.append(lie(f_,A['arm'],'spine_03')); O+=laniere(A,X,[o for o in O if o not in ba and o.name.split('.')[0] not in('peau','cagoule','ourlet','echarpe-col','pan','fourreau','oeil','visage')],-.105,.105,X.cuir2,.028,zc+.018,cotes=(-1,))
    A['outils']={'epee':etoile_s(X)}; A['O']=O; return A
