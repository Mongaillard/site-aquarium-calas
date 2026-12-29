# objets3d.py <clé>[,<clé>…]|cadres|objets [px] : les seize cadres de blason et les objets des vignettes de l'album.
# Même atelier que icones3d.py (matières, lumière, caméra). Sorties : sortie/cadres/<clé>.png, sortie/objets/<clé>.png
# Un cadre est un anneau tourné vers nous : tout se dessine dans le plan (x, z), -y vient vers l'œil ; l'ouverture a un rayon de TROU.
import icones3d as I; from icones3d import *; from icones3d import _crane,_epee
RACINE=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); TROU=.365; CADRES=[]; OBJETS=[]
def cadre(nom): return lambda f:(CADRES.append(nom),ICI.__setitem__(nom,(f,nom,dict(az=0,el=0,fixe=1.28,expo=.58))),f)[-1]
def objet3(nom,**k): return lambda f:(OBJETS.append(nom),ICI.__setitem__(nom,(f,nom,dict(expo=.66,**k))),f)[-1]
def anneau(nom,prof,mat,n=96): return met(revolution(nom,prof,mat,n),r=(90,0,0))
def jonc(X,mat,r0=TROU,r1=.50,h=.045,b=.014):   # un anneau plein, un peu bombé, deux filets
    m=(r0+r1)/2; return anneau('jonc',[(r0,-h),(r0,h*.75),(r0+b,h),(r0+2*b,h*.72),(m,h*.95),(r1-2*b,h*.72),(r1-b,h),(r1,h*.70),(r1+.004,-h),(r0,-h)],mat)
def filet(R,e,mat,y=-.040): return tube('f',[(R*cos(a),y,R*sin(a)) for a in np.linspace(0,2*pi,97)[:-1]],e,mat,ferme=True,res=3)
def autour(f,n,R,a0=0,y=0,a1=360,ferme=True):
    O=[]
    for i in range(n): o=f(i); o=met(o,(0,y,R)); O+= (lambda q:q if isinstance(q,list) else [q])(met(o,r=(0,a0+(a1-a0)*i/(n if ferme else n-1),0)))
    return O
def cab(p,r,mat,ech=(1,1,1),n=2): return boule_('g',p,r,mat,ech,n)
def cristal_(X,l,w,mat): vs=[(0,0,l),(0,0,-.02)]+[(w*cos(pi*i/3),w*.8*sin(pi*i/3),z) for z in(l*.62,.0) for i in range(6)]; return objet('cr',vs,[(0,2+i,2+(i+1)%6) for i in range(6)]+[(2+i,8+i,8+(i+1)%6,2+(i+1)%6) for i in range(6)]+[(1,8+(i+1)%6,8+i) for i in range(6)],mat,False)
def corne(l,r,mat,courbe=.4,cote=1): return tube('corne',[(cote*courbe*l*u*u,-.03*math.sin(pi*u),l*u) for u in np.linspace(0,1,9)],lambda u:r*(1-u)**.8+.002,mat,res=4)
def noeud(a,R,mat,X): return None
def souple(P,n=24):   # une courbe douce qui passe par tous ses points
    from scipy.interpolate import CubicSpline; P=np.array(P,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; return [tuple(p) for p in CubicSpline(d,P)(np.linspace(0,d[-1],n))]
def orichalque(): return metal_('orichalque',(.030,.62,.46),.24,.35,patine=(.004,.16,.13))
def email(nom,c): return cuir_(nom,c,.22,.25,.1)
# ---- les cadres
@cadre('depart')
def _(X):   # bois et cordage
    O=[jonc(X,X.bois,TROU,.51,.040)]
    for k in range(3): O.append(tube('corde',[((.455+.017*cos(38*a+k*2.094))*cos(a),-.050-.017*math.sin(38*a+k*2.094),(.455+.017*cos(38*a+k*2.094))*math.sin(a)) for a in np.linspace(0,2*pi,460)[:-1]],.0115,X.lin if hasattr(X,'lin') else X.parch,ferme=True,res=2))
    return O+autour(lambda i:[boite('br',-.032,.032,-.075,.03,-.075,.040,X.bronze,.010),cab((0,-.080,-.018),.014,X.acier)],4,.475,45)
@cadre('bassecour')
def _(X):   # les grands bois : écorce, feuilles de chêne, bois de cerf
    v=[metal_('f%d'%i,c,.34,.4,patine=(.03,.05,.01)) for i,c in enumerate(((.20,.34,.07),(.42,.40,.07),(.62,.30,.05)))]; O=[jonc(X,X.ecorce_,TROU,.49,.05),filet(TROU+.012,.012,X.or_)]
    def f(i): c=[(0,0),(.018,.02),(.045,.025),(.032,.055),(.058,.075),(.036,.100),(.044,.128),(.018,.135),(0,.165)]; return met(taille('ch',c+[(-x,z) for x,z in c[1:-1]][::-1],.008,.004,v[i%3],.02),r=(10*(-1)**i,0,14*(-1)**(i//2)),s=1.25)
    for i in range(20): O.append(met(met(f(i),r=(0,(70 if i%2 else 118),0)),(0,-.052-.012*(i%3),.448))); met(O[-1],r=(0,18*i,0))
    for s in(-1,1):
        t=[(s*.02,-.06,.45),(s*.10,-.075,.52),(s*.19,-.07,.545),(s*.27,-.05,.515)]; O+=[tube('bois',t,lambda u:.021-.014*u,X.os,res=4)]+[tube('b',[p,(p[0]+s*d,p[1],p[2]+h)],lambda u:.013*(1-u)+.002,X.os,res=3) for p,d,h in((t[1],-.01,.085),((s*.15,-.073,.536),.02,.080),(t[2],.05,.062))]
    return O+[cab((0,-.075,.455),.036,X.emeraude,(1,.6,1),3)]
@cadre('maree')
def _(X):   # les Atlantes : or, laque bleue, vagues, trident
    O=[anneau('mer',[(TROU,-.04),(TROU,.030),(.50,.030),(.50,-.04)],X.bleu_),filet(TROU+.004,.016,X.or_),filet(.50,.018,X.or_)]
    O+=autour(lambda i:tube('v',[(.066*math.sin(t)*(1-t/9)-.014,-.044,-.046+.062*(1-cos(t))*(1-t/9)) for t in np.linspace(0,5.2,16)],lambda u:.012*(1-.5*u),X.or_,res=3),16,.436)
    O+=[met(J('tri',[tube('t',[(0,0,-.02),(0,0,.115)],.013,X.or_,res=3),tube('t',[(-.060,0,.10),(-.050,0,.045),(0,0,.030),(.050,0,.045),(.060,0,.10)],.012,X.or_,res=3)]+[lame('p',[(x-.018,.095),(x,.150),(x+.018,.095)],.018,X.or_,.3) for x in(-.060,0,.060)]),(0,-.055,.478))]
    return O+autour(lambda i:cab((0,-.045,0),.026,X.saphir,(1,.6,1),3),3,.50,90)
@cadre('sables')
def _(X):   # les Solariens : le disque du soleil
    g=[email('em%d'%i,c) for i,c in enumerate(((.010,.075,.42),(.44,.012,.008),(.008,.20,.075)))]
    O=autour(lambda i:met(taille('r',[(-.040,0),(0,.125 if i%2==0 else .085),(.040,0)],.020,.006,X.or_ if i%2==0 else X.bronze),(0,.012,-.015)),24,.50)+[jonc(X,X.or_,TROU,.515,.045)]
    return O+autour(lambda i:boite('l',-.022,.022,-.050,-.030,-.036,.036,g[i%3],.006),32,.4375)
@cadre('chantier')
def _(X):   # la pierre taillée et ses crampons de fer
    q=random.Random(4)
    def b(i): R0,R1,h=TROU,.525+(.035 if i%2==0 else 0),pi/18-.012; vs=[(R*math.sin(a),y,R*cos(a)-.46) for y in(-.050-q.uniform(0,.012),.03) for R,a in((R0,-h),(R1,-h),(R1,0),(R1,h),(R0,h),(R0,0))]; o=objet('bl',vs,[tuple(range(6))[::-1],tuple(range(6,12))]+[(i_,(i_+1)%6,(i_+1)%6+6,i_+6) for i_ in range(6)],X.pierre,False); m=o.modifiers.new('b','BEVEL'); m.width=.012; m.segments=3; bpy.context.view_layer.update(); return maille(o)
    O=autour(b,18,.46)+[filet(TROU+.002,.012,X.fer)]; return O+autour(lambda i:[boite('cr',-.075,.075,-.078,-.050,-.016,.016,X.fer,.006)]+[cab((s*.058,-.080,0),.012,X.acier) for s in(-1,1)],6,.465,10)
@cadre('gaffes')
def _(X):   # les Gorvaks : fer noir, défenses
    O=[jonc(X,X.fer,TROU,.50,.045)]+autour(lambda i:met(corne(.15 if i%2==0 else .10,.030,X.os,.35,1 if i<8 else -1),(0,-.01,0)),16,.475,11.25)+autour(lambda i:cab((0,-.050,0),.017,X.acier),16,.45)
    O+=[met(J('c',_crane(X,(0,0,0),.62)),(0,-.07,.50))]; return O+[tube('lien',[((.45+.052*cos(t))*cos(a0+.035*math.sin(t*.5)),-.052*math.sin(t),(.45+.052*cos(t))*math.sin(a0+.035*math.sin(t*.5))) for t in np.linspace(0,8*pi,90)],.009,X.cuirn,res=2) for a0 in(-.3,pi+.3)]
@cadre('monstres')
def _(X):   # écailles de dragon et griffes
    m=metal_('ecv',(.050,.30,.16),.26,.5,patine=(.004,.045,.040)); O=[jonc(X,X.bronze,TROU,.47,.030)]
    for j,(R,n) in enumerate(((.500,30),(.462,28),(.426,26))): O+=autour(lambda i:met(objet('e',[(x*.052,-.010-.030*(1-x*x)*(z+1)*.5,z*.034) for z in np.linspace(-1,1,6) for x in np.linspace(-1,1,7)*math.sqrt(max(.02,1-max(0,z)**2.2))],[(a*7+b,a*7+b+1,(a+1)*7+b+1,(a+1)*7+b) for a in range(5) for b in range(6)],m),r=(-16,0,0)),n,R,180/n*(j%2),-.030-.012*j)
    O+=[filet(TROU+.004,.013,X.or_)]+autour(lambda i:met(corne(.145,.026,X.noir_corne if hasattr(X,'noir_corne') else X.os,.45,(-1)**i),(0,-.03,0)),8,.485,22.5); return O+[cab((0,-.07,.475),.040,X.emeraude,(.72,.6,1.1),3),filet(.0001,.0001,X.or_)][:1]
@cadre('banquet')
def _(X):   # les Astréens : laque violette, étoiles, cristaux
    c=pierre_precieuse('cri',(.10,.45,.95),.45); O=[anneau('v',[(TROU,-.04),(TROU,.030),(.50,.030),(.50,-.04)],email('viol',(.17,.030,.48))),filet(TROU+.004,.015,X.or_),filet(.50,.015,X.or_)]
    O+=autour(lambda i:met(etoile_(X,X.or_,.034 if i%2==0 else .020,.014 if i%2==0 else .008,.020),(0,-.036,0)),24,.450)
    return O+autour(lambda i:[met(cristal_(X,l,w,c),(x,-.02,-.012),(0,g,0)) for l,w,x,g in((.140,.026,0,0),(.085,.019,-.036,-22),(.085,.019,.036,22))]+[boite('s',-.050,.050,-.055,.0,-.020,.010,X.or_,.010)],4,.505)
@cadre('cour')
def _(X):   # la cour : or, velours, couronne
    O=[anneau('vel',[(TROU,-.04),(TROU,.028),(.45,.042),(.50,.028),(.50,-.04)],X.rouge_),filet(TROU+.004,.020,X.or_),filet(.50,.020,X.or_)]+autour(lambda i:cab((0,-.052,0),.013,X.nacre if hasattr(X,'nacre') else X.argent,(1,1,1),2),32,.450)
    O+=[met(J('cour',[taille('c',[(-.115,-.050),(.115,-.050),(.150,.085),(.066,.022),(0,.110),(-.066,.022),(-.150,.085)],.045,.012,X.or_)]+[cab((x,-.03,z),.024,X.rubis if x==0 else X.or_,(1,1,1),3) for x,z in((-.150,.10),(0,.130),(.150,.10))]+[cab((x,-.045,-.022),.017,X.saphir,(1,.6,1),2) for x in(-.065,0,.065)]),(0,-.045,.510))]; return O+autour(lambda i:cab((0,-.055,0),.030,(X.rubis,X.saphir,X.rubis)[i],(1,.6,1),3),3,.475,90)
@cadre('citrouilles')
def _(X):   # fer forgé, ronces, braises
    br=lueur_('braise',(1.,.36,.02),1.7); O=[jonc(X,X.fer,TROU,.475,.034)]
    for k in(0,1): O.append(tube('ronce',[((.478+.030*cos(9*a+k*pi))*cos(a),-.035-.026*math.sin(9*a+k*pi),(.478+.030*cos(9*a+k*pi))*math.sin(a)) for a in np.linspace(0,2*pi,260)[:-1]],.0135,X.noir if k else X.fer,ferme=True,res=3))
    return O+autour(lambda i:met(corne(.062,.013,X.fer,.5,(-1)**i),(0,-.02,.012)),27,.495)+autour(lambda i:[cab((0,-.050,0),.024,br,(1,.6,1),3),tube('g',[(.032*cos(a),-.044,.032*math.sin(a)) for a in np.linspace(0,2*pi,17)[:-1]],.008,X.bronze,ferme=True,res=2)],9,.4375,20)
@cadre('tournoi')
def _(X):   # laque rouge, lauriers, écus
    O=[anneau('r',[(TROU,-.04),(TROU,.030),(.48,.030),(.48,-.04)],email('rge',(.46,.012,.010))),filet(TROU+.004,.016,X.or_),filet(.48,.014,X.or_)]+[met(o,(0,-.052,0)) for o in laurier(X.or_,.478,13,30,.13)]
    P=[(-.050,.050),(0,.062),(.050,.050),(.046,-.010),(0,-.075),(-.046,-.010)]; return O+[met(J('e',[taille('a',[(x*1.35,z*1.35) for x,z in P],.03,.010,X.or_),met(taille('b',P,.03,.006,X.bleu_),(0,-.020,0)),met(_epee(X),(-.0,-.045,-.055),(0,0,0),.22)]),(0,-.06,.485))]
@cadre('froid')
def _(X):   # argent et glace
    g=pierre_precieuse('glace',(.30,.62,.90),.30); q=random.Random(2); O=[jonc(X,X.argent,TROU,.485,.036),filet(TROU+.004,.012,X.argent)]
    O+=autour(lambda i:[met(cristal_(X,l*q.uniform(.8,1.15),.020*l/.1,g),(x,-.012,-.015),(q.uniform(-14,14),a+q.uniform(-6,6),0)) for l,x,a in((.135,0,0),(.090,-.030,-26),(.080,.030,26))],14,.485)
    return O+autour(lambda i:[tube('b',[(0,-.045,0),(.030*math.sin(k*pi/3),-.045,.030*cos(k*pi/3))],.0045,g,res=2) for k in range(6)],12,.4425,15)
@cadre('or')
def _(X): return [jonc(X,X.or_,TROU,.475,.042)]+[met(o,(0,-.050,0)) for o in laurier(X.or_,.470,14,20,.155)]+[met(etoile_(X,X.or_,.075,.031,.045),(0,-.055,.480)),cab((0,-.060,-.475),.036,X.rubis,(1,.6,1),3)]
@cadre('orichalque')
def _(X):   # le métal d'Atlantide : roue dentée, rivets d'or
    o=orichalque(); O=[jonc(X,o,TROU,.50,.045)]+autour(lambda i:boite('d',-.036,.036,-.035,.035,-.02,.060,o,.012),14,.495)+autour(lambda i:cab((0,-.048,0),.016,X.or_),14,.450,360/28)
    return O+[filet(TROU+.004,.014,X.or_),filet(.495,.010,X.or_)]
@cadre('legendes')
def _(X):   # violet, rayons, joyaux
    O=autour(lambda i:met(taille('r',[(-.034,0),(0,.135 if i%3==0 else .080),(.034,0)],.020,.006,X.or_),(0,.014,-.012)),30,.495)+[anneau('v',[(TROU,-.04),(TROU,.034),(.50,.034),(.50,-.04)],email('viol2',(.13,.016,.40))),filet(TROU+.004,.018,X.or_),filet(.50,.018,X.or_)]
    return O+autour(lambda i:[cab((0,-.050,0),.032 if i%2==0 else .018,(X.rubis,X.saphir)[i//2%2] if i%2==0 else X.or_,(.8,.6,1.1) if i%2==0 else (1,1,1),3)],20,.4525)
@cadre('pionnier')
def _(X):   # la rose des vents
    O=[jonc(X,X.bronze,TROU,.50,.040),anneau('b',[(.425,.030),(.425,.046),(.475,.046),(.475,.030)],email('mar',(.012,.075,.20)))]+autour(lambda i:boite('g',-.0035,.0035,-.052,-.044,-.018 if i%4 else -.024,.018,X.or_,0),48,.450)
    for i in range(8):
        l=.150 if i%2==0 else .095; w=.052 if i%2==0 else .036; O+=[met(met(objet('p',[(0,-.030,0),(s*w,0,0),(0,0,l),(0,.02,0)],[(0,1,2)[::s],(3,2,1)[::s]],X.or_ if s>0 else X.acier,False),(0,-.01,.488)),r=(0,45*i,0)) for s in(-1,1)]
    return O+[filet(TROU+.004,.013,X.or_),filet(.497,.013,X.or_)]
# ---- les objets des vignettes
def citrouille(X,visage=True,s=1.):
    m,t,p=nt('courge'); n=bruitr(t,10,5,(1,1,.35),.6); L(t,ramp(t,n,[(.28,(.26,.036,.003)),(.50,(.60,.105,.004)),(.75,(.78,.20,.010))]),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.36; p.inputs['Coat Weight'].default_value=.25; p.inputs['Subsurface Weight'].default_value=.08; relief(t,p,(bruitr(t,40,4),.3,.006))
    N,K=180,80; vs=[]
    for j in range(K):
        f=pi*(j+.5)/K
        for i in range(N): a=2*pi*i/N; c=.90+.10*abs(math.sin(a*5+.9))**.55; r=.30*math.sin(f)**.78*c; vs.append((r*cos(a),r*math.sin(a),.225*cos(f)*(1-.22*math.exp(-(math.sin(f)/.32)**2))))
    o=objet('cour',vs,[(j*N+i,(j+1)*N+i,(j+1)*N+(i+1)%N,j*N+(i+1)%N) for j in range(K-1) for i in range(N)]+[tuple(range(N))[::-1],tuple((K-1)*N+i for i in range(N))],m); bpy.context.view_layer.update(); o=maille(o)
    if visage:   # taillé au couteau : deux yeux, le nez, une bouche dentée
        b=[(-.200,-.030),(-.150,-.062),(-.110,-.078),(-.108,-.048),(-.066,-.055),(-.064,-.090),(-.010,-.100),(.030,-.098),(.032,-.064),(.074,-.058),(.078,-.086),(.140,-.066),(.200,-.028),(.165,-.108),(.108,-.142),(.104,-.112),(.060,-.122),(.056,-.158),(0,-.166),(-.060,-.158),(-.108,-.142),(-.165,-.105)]
        F=[[(-.165,.028),(-.045,.018),(-.088,.112)],[(.165,.028),(.045,.018),(.088,.112)][::-1],[(-.026,-.028),(.026,-.028),(0,.016)],b]
        for q in F:
            c=met(taille('lame',q,.34,.001,m),(0,-.34,0)); d=o.modifiers.new('d','BOOLEAN'); d.operation='DIFFERENCE'; d.solver='EXACT'; d.object=c; bpy.context.view_layer.update(); o=maille(o); bpy.data.objects.remove(c)
    O=[o]+([met(taille('braise',q,.02,.001,lueur_('feu',(1.,.47,.02),1.25)),(0,-.168,0)) for q in F] if visage else [])+[tube('queue',[(0,0,.16),(.005,0,.215),(.030,-.01,.255),(.070,-.02,.275)],lambda u:.032-.010*u+.012*(u>.9),X.olive,res=4)]
    return met(O,s=s)
@objet3('citrouille',az=-8,el=10)
def _(X): return citrouille(X)
@objet3('citrouille-casquee',az=-20,el=6)
def _(X): X.crin_=etoffe('crin_',(.016,.12,.60),1.); return citrouille(X)[:-1]+met(casque(X,38),(0,.0,.085),(0,0,0),(1.72,1.50,1.02))
@objet3('lanternes',az=6,el=12)
def _(X): return citrouille(X)+met(citrouille(X,True,.62),(-.40,-.12,-.085),(0,0,-22))+met(citrouille(X,False,.52),(.37,-.10,-.11),(0,0,14))
@objet3('coupe',az=14,el=12)
def _(X):   # la coupe d'orichalque
    o=orichalque(); O=[revolution('vase',[(.001,-.36),(.150,-.36),(.155,-.33),(.120,-.305),(.045,-.27),(.032,-.20),(.050,-.165),(.032,-.135),(.080,-.085),(.170,-.010),(.205,.100),(.215,.215),(.235,.250),(.215,.250),(.190,.100),(.150,.010),(.001,-.04)],o,64)]+[tube('or',[(R*cos(a),R*math.sin(a),z) for a in np.linspace(0,2*pi,49)[:-1]],e,X.or_,ferme=True,res=3) for R,z,e in((.232,.250,.014),(.210,.120,.011),(.128,-.040,.010),(.052,-.166,.012),(.150,-.345,.013))]
    for s in(-1,1): O.append(tube('anse',souple([(s*.205,0,.17),(s*.300,0,.215),(s*.340,0,.130),(s*.290,0,.020),(s*.175,0,-.015)]),.018,X.or_,res=4)); O.append(boule_('v',(s*.305,0,.215),.026,X.or_,n=2))
    O+=[met(o_,(0,-.205,.045),(-6,0,0),.34) for o_ in laurier(X.or_,.30,8,28,.17)]+[boule_('g',(0,-.222,.045),.040,X.rubis,(1,.5,1),3)]; return O
@objet3('sceptre',az=0,el=4)
def _(X): return [met(J('sc',[tube('m',[(0,0,-.46),(0,0,.24)],.026,X.or_,res=4)]+[revolution('n%d'%i,[(.001,z-.022),(.040,z-.016),(.052,z),(.040,z+.016),(.001,z+.022)],X.or_,24) for i,z in enumerate((-.45,-.20,.0,.20))]+[boule_('v',(0,0,z),.030,X.bleu_,(1,1,3.0),2) for z in(-.10,.10)]+[tube('g',souple([(.030*cos(a),.030*math.sin(a),.23),(.105*cos(a),.105*math.sin(a),.31),(.085*cos(a),.085*math.sin(a),.42)],14),lambda u:.016-.009*u,X.or_,res=3) for a in np.linspace(0,2*pi,6)[:-1]]+[boule_('j',(0,0,.345),.085,X.rubis,(1,1,1.1),3)]),r=(0,38,0))]
@objet3('chaudron',az=-16,el=20)
def _(X):
    v=lueur_('poti',(.16,.62,.03),.8); q=random.Random(5); O=[revolution('c',[(.001,-.22),(.13,-.21),(.235,-.13),(.275,-.01),(.255,.10),(.225,.145),(.265,.175),(.262,.195),(.215,.180),(.205,.13),(.001,.12)],X.fer,56),revolution('p',[(.001,.150),(.215,.150)],v,40)]+[boule_('b',(.17*q.random()**.5*cos(a),.17*q.random()**.5*math.sin(a),.150),q.uniform(.016,.042),v,(1,1,.7),2) for a in np.linspace(0,6,13)]
    O+=[tube('pied',[(.17*cos(a),.17*math.sin(a),-.17),(.225*cos(a),.225*math.sin(a),-.30)],lambda u:.034-.010*u,X.fer,res=3) for a in(.5,2.6,4.7)]+[tube('anse',souple([(s*.262,0,.10),(s*.340,0,.085),(s*.352,0,.02),(s*.335,0,-.035),(s*.265,0,-.055)]),.014,X.fer,res=4) for s in(-1,1)]+[tube('os',[(.05,-.05,.10),(.18,-.16,.33)],.022,X.os,res=3),boule_('o',(.165,-.155,.335),.030,X.os,n=2),boule_('o',(.200,-.165,.325),.030,X.os,n=2)]; return O+[met(o,(-.075,.045,.235),(-16,14,-14),.86) for o in _crane(X,(0,0,0),1.)]
@objet3('tresor',az=-18,el=16)
def _(X):   # le coffre ouvert, l'or qui déborde, la couronne posée
    q=random.Random(8); O=coffre(X,62,gemme=X.rubis,riche=True); O+=[monnaie(X,(q.uniform(-.24,.24),q.uniform(-.13,.13),.17+q.uniform(0,.09)),(q.uniform(-40,40),q.uniform(-40,40),q.uniform(0,360)),.062,.012) for _ in range(46)]
    O+=[monnaie(X,(x,y,-.012+.010*k),(q.uniform(-8,8),q.uniform(-8,8),q.uniform(0,360)),.062,.012) for x,y,k in((-.33,-.30,1),(-.24,-.34,1),(-.29,-.31,3),(.10,-.32,1),(.24,-.30,1),(.18,-.34,3),(.32,-.36,1),(-.04,-.37,1))]
    c=[o for o in ICI['couronne'][0](X)]; O+=met(c,(.02,-.02,.325),(-12,8,0),.62)
    return O+[met(boule_('g',(0,0,0),.036,m,(1,1,.7),1),(x,y,z)) for m,x,y,z in((X.saphir,-.15,-.31,.012),(X.emeraude,.30,-.27,.03),(X.rubis,.02,-.30,.012),(X.saphir,.19,-.09,.27),(X.emeraude,-.18,-.10,.27))]
if __name__=='__main__':
    import traceback; q=sys.argv[1]; px=int(sys.argv[2]) if len(sys.argv)>2 else 0
    for n in(CADRES if q=='cadres' else OBJETS if q=='objets' else q.split(',')):
        d=os.path.join(RACINE,'sortie','cadres' if n in CADRES else 'objets'); os.makedirs(d,exist_ok=True)
        try: rend(n,48,px or (320 if n in CADRES else 480),d); print('fait',n,flush=True)
        except Exception: print('RATÉ',n,traceback.format_exc()[-700:],flush=True)
