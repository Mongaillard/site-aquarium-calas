# poils_jungle.py : les coiffures et les bijoux des trois têtes des Océlans (visages_neufs.py), d'après leurs images.
#   jun-guerrier     frange droite, mèches devant l'oreille, queue basse liée de chanvre ; disques de jade aux lobes
#   jun-chasseresse  raie au milieu, deux tresses passées devant l'épaule, un bouquet de plumes vertes au bout
#   jun-chaman       longs cheveux gris rejetés en arrière, tombant dans le dos ; anneaux de jade
from poils_neufs import *; from poils_neufs import _zone,_semis,_facettes,_dedans,_lieu,_ech,_nrm,_racines; from betes import feuille
LISIERE.update({
 'jun-guerrier':(P_('1580,128 1602,128 1650,146 1688,186 1704,240 1711,290 1720,332 1735,362 1748,330 1758,290 1776,264 1815,246 1850,240 1884,262 1900,310 1895,360 1880,402 1880,440 1900,490 1930,530 1975,548 2300,548 2300,-150 1500,-150'),([0,60,110,140,160,172,180,195],[118,122,135,160,200,260,330,420]),1745),
 'jun-chasseresse':(P_('1279,140 1300,150 1325,185 1350,225 1375,255 1400,285 1415,310 1425,330 1450,345 1480,330 1500,305 1520,290 1545,284 1575,305 1590,345 1585,400 1590,450 1605,500 1650,540 1900,540 1900,-90 1200,-90'),([0,40,80,117,143,162,172,190],[132,137,152,187,234,284,330,470]),1440),
 'jun-chaman':(P_('1322,100 1345,108 1385,120 1400,150 1400,200 1412,240 1430,268 1448,298 1466,314 1490,318 1510,314 1535,308 1560,304 1600,320 1625,350 1622,400 1605,440 1600,480 1605,540 1620,580 1660,600 1900,600 1900,-90 1200,-90'),([0,40,80,115,140,155,166,176,190],[102,104,110,122,144,194,264,350,520]),1470)})
COULEUR.update({'jun-guerrier':('jais_j',(.013,.011,.011)),'jun-chasseresse':('jais_k',(.015,.012,.012)),'jun-chaman':('gris_j',(.520,.505,.480))})
def jade_():
    m,t,p=nt('jade'); n=bruitr(t,38,5,rug=.6); k=ramp(t,n,[(.28,(.008,.046,.026)),(.48,(.024,.125,.066)),(.66,(.070,.225,.120)),(.86,(.215,.350,.200))]); L(t,creuse(t,k,.010,.5,(.02,.04,.03)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.24; p.inputs['Subsurface Weight'].default_value=.15; p.inputs['Subsurface Radius'].default_value=(.004,.010,.006); p.inputs['Coat Weight'].default_value=.4; p.inputs['Coat Roughness'].default_value=.08; return m
def chanvre_():
    m,t,p=nt('chanvre'); n=bruitr(t,160,3,(1,1,.2)); L(t,creuse(t,ramp(t,n,[(.3,(.150,.100,.048)),(.55,(.330,.240,.130)),(.8,(.480,.370,.220))]),.004,.7,(.05,.03,.015)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.85; return m
def plume_v():
    m,t,p=nt('plume_verte'); n=bruitr(t,60,3,(1,1,.15)); L(t,ramp(t,n,[(.25,(.018,.045,.010)),(.5,(.045,.110,.020)),(.8,(.110,.190,.040))]),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.42; p.inputs['Sheen Weight'].default_value=.2; return m
def pose_(o,p,n,A,haut=(0,0,1)):
    """un bijou modelé autour de z : z prend le sens n"""
    n=_nrm(np.array(n,float)); x=_nrm(np.cross(np.array(haut,float),n)); y=np.cross(n,x); T=np.eye(4); T[:3,0],T[:3,1],T[:3,2],T[:3,3]=x,y,n,p; o.data.transform(M(T.tolist())); return lie(o,A['arm'],'head')
def disques(A,X):
    """deux disques de jade percés, pris dans les lobes"""
    q_=_lieu(A); s=_ech(A); ja=jade_(); O=[]
    for k in(1,-1):
        o=revolution('disque',[(11,-5),(13,-8),(42,-9),(50,-5),(52,0),(50,5),(42,9),(13,8),(11,5),(11,-5)],ja,48); o.data.transform(M.Scale(s,4)); O.append(pose_(o,q_(k*192,424,1808),(k*.88,-.46,.10),A))
        if A.get('toupet'): O.append(pose_(maille(tube('cercle',[(54*s*cos(a),54*s*math.sin(a),0) for a in np.linspace(0,2*pi,49)[:-1]],lambda u:9*s,X.or_,ferme=True,res=4)),q_(k*192,424,1808),(k*.88,-.46,.10),A))
        O.append(pose_(maille(tube('tige',[(0,0,-10*s),(0,0,10*s)],lambda u:10*s,ja,res=3)),q_(k*186,398,1816),(k*.88,-.46,.10),A))
    return O
def jade_pale():
    """le jade ancien des anneaux : vert d'olive pâle, marbré"""
    m,t,p=nt('jade_pale'); n=bruitr(t,52,6,rug=.65); k=ramp(t,n,[(.30,(.050,.085,.035)),(.46,(.120,.175,.075)),(.60,(.235,.295,.145)),(.78,(.420,.450,.270))]); L(t,creuse(t,k,.010,.45,(.03,.04,.02)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.30; p.inputs['Subsurface Weight'].default_value=.10; p.inputs['Subsurface Radius'].default_value=(.004,.006,.003); p.inputs['Coat Weight'].default_value=.3; p.inputs['Coat Roughness'].default_value=.12; return m
def anneaux(A,X):
    """deux gros anneaux de jade ouverts, passés dans les lobes étirés"""
    q_=_lieu(A); s=_ech(A); ja=jade_pale(); O=[]
    for k in(1,-1):
        a=np.linspace(math.radians(112),math.radians(112+322),46); r=lambda u:s*float(np.interp(u,[0,.04,.25,.55,.85,.97,1],[4,9,15,20,15,10,4])); o=maille(tube('anneau',[(math.cos(t)*33*s,math.sin(t)*40*s,0) for t in a],r,ja,res=6)); O.append(pose_(o,q_(k*180,527,1530),(k*.86,-.50,0),A))
    return O
def bouquet(A,X,p,sens,k):
    """au bout d'une tresse : un lien de chanvre et cinq plumes vertes serrées"""
    s=_ech(A); mt=plume_v(); O=list(cordon(A,X,p,sens,s*15,6,.0021,mat=chanvre_())); t=_nrm(np.array(sens,float)); a=_nrm(np.cross(t,P3(0,1,.1))); b=np.cross(t,a)
    for i in range(7):
        an=2*pi*i/7+.3*k; d=a*math.cos(an)+b*math.sin(an); o=feuille(s*(128-9*(i%3)),s*13,s*4,mt,base=.35,pointe=2.2,n=10,m=5,epais=.0008,courbe=s*10*(1 if i%2 else .4)); z=_nrm(t+d*(.07+.05*(i%2))); q=np.array(p)+t*s*4+d*s*5; f=d; y=_nrm(-f-z*(-f@z)); x=np.cross(y,z); T=np.eye(4); T[:3,0],T[:3,1],T[:3,2],T[:3,3]=x,y,z,q; o.data.transform(M(T.tolist())); O.append(lie(o,A['arm'],'head'))
    return O
def _arc(bv,C0,u,w1,N_,ep,ax_vag=None):
    """du sens u au sens w1 par le plus court chemin, à la hauteur ep(t) au-dessus du crâne"""
    a=math.acos(max(-1,min(1,u@w1))); G=[]
    for k in range(N_):
        t=k/(N_-1); w=(math.sin((1-t)*a)*u+math.sin(t*a)*w1)/max(math.sin(a),1e-6); h=bv.ray_cast(V(C0+w*.030),V(w)); q=np.array(h[0]) if h[0] is not None and np.linalg.norm(np.array(h[0])-C0)<.190 else C0+w*.100; G.append(q+w*ep(t))
    return np.array(G)
def frange(A,X,mat,casque=None):
    """le guerrier : la frange tombe droite sur le front, les mèches des tempes passent devant l'oreille, le reste est tiré en queue basse"""
    bv,E=crane_(A); q_=_lieu(A); s=_ech(A); C0=q_(0,190,1790); no_=q_(0,350,2028); yc=q_(0,0,1795)[1]; z0=_zone(A); az=lambda p:np.degrees(np.arctan2(np.abs(p[...,0]),-(p[...,1]-yc))); R0=np.random.default_rng(3)
    CA=[0,20,34,42,49,56,62,67,72,78,84,95]; CZ=[157,158,167,177,190,218,290,350,378,366,330,300]; av=lambda f_,q,dx,p:z0(f_,q,dx,p)&(az(p)<np.where(q[...,1]<120,82+26*(R0.random(len(dx))-.5),92))
    O=tire(A,bv,mat,lambda f_,q,dx,p:z0(f_,q,dx,p)&(az(p)>66),no_,C0,den(15000,1300),gonfle=1.5,oreille=E,casque=casque)
    R=np.random.default_rng(9); L_=[]; N_=26 if FIN else 14; r=.00037/DENSE**.6 if FIN else .0016
    for p,no,f_,q in _racines(A,av,den(15000,1300),R):
        u=_nrm(p-C0); c=np.sign(p[0]) or 1; a=float(az(p))*R.uniform(.92,1.0)+R.normal(0,1.6); a=abs(a); dent=6*math.sin(a*1.9+c)+4*math.sin(a*5.3); zc=np.interp(a,CA,CZ)+dent*(1 if a<55 else 2.2)+R.normal(0,2.2)-R.random()**6*40-R.random()**1.6*95*float(st(a,64,74)); b=q_(0,zc,1795); d=np.array([c*math.sin(math.radians(a)),-math.cos(math.radians(a)),0]); h=bv.ray_cast(V(P3(0,yc,b[2])+d*.03),V(d)); w=np.array(h[0]) if h[0] is not None else P3(0,yc,b[2])+d*.09
        pres=1-.72*float(st(az(p),52,88)); cp=R.uniform(.04,1)**.9*pres; mec=.5+.5*math.sin(a*1.1+c*2); f0=R.uniform(0,6.3); ep=lambda t:-.0008 if t==0 else (.0010+cp*(.0060+.0030*mec)*(1-.35*float(st(t,.75,1.))))*float(st(t,0,.10)); G=_arc(bv,C0,u,_nrm(w-C0),N_,ep); G=G+np.cross(_nrm(np.gradient(G,axis=0)),_nrm(G-C0))*(np.sin(np.linspace(0,1,N_)*7+f0)*.0007*np.linspace(0,1,N_))[:,None]
        if haut_(G,casque): continue
        L_.append((G,r*R.uniform(.7,1.15),float(np.clip(.16+.42*mec+R.normal(0,.16),0,1))))
    O.append(brins(A,'frange',L_,mat)); ax=_nrm(q_(0,366,2062)-no_); O+=cordon(A,X,no_+ax*s*14,ax,s*29,7,.0030,mat=chanvre_())
    C=horsdos(bv,[no_-ax*.006,no_+ax*s*30,q_(0,398,2084),q_(0,446,2096),q_(0,500,2090),q_(0,556,2078)],lambda u:.012+.018*u); r_=lambda u:s*float(np.interp(u,[0,.08,.25,.5,.8,1],[26,28,44,62,70,58])); O+=faisceau(A,[mat],C,r_,den(5200,420),graine=5,depart=(0,.05),long_=(.55,1.),nom='queue',vague=.0022,fous=.22); return O
def devant_(peau,G,marge,z):
    """ce qui tombe sur la poitrine reste devant elle, à `marge` de la peau (sous la hauteur z)"""
    G=np.array(G,float)
    for g in G:
        h=peau.ray_cast(V((g[0],g[1]-.4,g[2])),V((0,1,0)))
        if g[2]<z and h[0] is not None: g[1]=min(g[1],h[0][1]-marge)
    for _ in range(6): G[1:-1]=(G[:-2]+2*G[1:-1]+G[2:])/4
    return G
def tresses(A,X,mat,casque=None):
    """la chasseresse : raie au milieu, deux tresses nouées derrière l'oreille et ramenées devant l'épaule"""
    bv,E=crane_(A); peau_=nue_(A); q_=_lieu(A); s=_ech(A); z0=_zone(A); O=[]
    for k in(1,-1):
        no_=q_(k*150,398,1600); O+=tire(A,bv,mat,lambda f_,q,dx,p,k=k:z0(f_,q,dx,p)&(p[:,0]*k>.0006),no_,q_(0,250,1500),den(9000,800),gonfle=1.9,oreille=E,graine=5+k,casque=casque,fin_=.7)
        C=np.array([q_(k*a,b,c) for a,b,c in((150,392,1604),(163,430,1592),(172,480,1574),(176,545,1556),(177,620,1538),(175,690,1520),(170,760,1500),(164,850,1480),(156,960,1470))]); C=devant_(peau_,lisse_(C,40),s*50,q_(0,560,1500)[2]); C=devant_(A['bv_habit'],C,s*54,q_(0,600,1500)[2]) if A.get('bv_habit') else C; n_=int(40*.80); B_=C[n_:]; C=C[:n_+1]; N=np.tile(P3(k*.75,-.66,0),(len(C),1)); O+=natte(A,'tresse',C,N,lambda u:s*float(np.interp(u,[0,.08,.3,1],[34,50,48,36])),mat,pas=4.2,dens=1.0,graine=21+k,fous=.09); O+=bouquet(A,X,C[-1],B_[-1]-C[-1]+P3(0,-.004,0),k)
    R=np.random.default_rng(8); S_=[]; n=24 if FIN else 13
    for k in(1,-1):   # quelques cheveux fins échappés, devant la joue
        for j in range(5):
            zf=R.uniform(380,560); x0=R.uniform(118,140); G=[]
            for i in range(n):
                t=i/(n-1); v=205+(zf-205)*t; q=q_(k*(np.interp(v,[205,290,380,480,560],[x0,x0+24,x0+30,x0+24,x0+14])+4*math.sin(t*6+j)),v,np.interp(v,[205,290,380,480,560],[1330,1362,1390,1416,1430])); g,no2,_,_=bv.find_nearest(V(q)); d=(q-np.array(g))@np.array(no2); G.append(q+np.array(no2)*max(-.02,.0022-d if d<.0022 else min(0,.0040-d)))
            S_+=touffe(np.array(G),R,7 if FIN else 3,.0008,RAY()*.8,serre=.3,folie=.0008,fous=.12)
    return O+[brins(A,'devant',S_,mat)]
def criniere(A,X,mat,casque=None):
    """le vieux chaman : de longs cheveux gris rejetés en arrière, passés derrière l'oreille, qui tombent dans le dos et sur les épaules"""
    bv,E=crane_(A); peau_=nue_(A); q_=_lieu(A); s=_ech(A); C0=q_(0,250,1500); R=np.random.default_rng(6); R0_=.55; LM=np.array([q_(0,z,x)[1:] for x,z in LISIERE['jun-chaman'][0]]); visage_=lambda G:bool((~_dedans(G[1:,1:]+np.array([.014,.012]),LM)&(G[1:,1]<q_(0,0,1480)[1])).any()); T_=[mat,poil_('gris_k',(.200,.186,.168)),poil_('gris_l',(.720,.705,.675))]; S_=[[] for _ in T_]; n1,n2=(16,20) if FIN else (8,10); r=.00040 if FIN else .0017
    for p,no,f_,q in _racines(A,_zone(A),den(15000,1300),R):
        u=_nrm(p-C0); lx=float(np.clip(p[0]/.076,-1,1)); c=np.sign(p[0]) or 1; Lx=float(np.clip(lx*R.uniform(.80,1.05)+R.normal(0,.05),-1,1)); mec=math.sin(Lx*17+1.3*math.sin(q[1]*.03)); al=abs(Lx); b=q_(Lx*158,436,1694-62*al**2); w1=_nrm(b-C0); cp=R.uniform(.05,1)**1.1; haut=1-float(st(q[1],200,420)); vol=(.0030+.0120*haut+.0085*(mec*.5+.5))*cp+.0045*haut*max(0,mec); vol*=1-.50*float(st(abs(p[0]),.040,.070)); f0=R.uniform(0,6.3)
        G1=_arc(bv,C0,u,w1,n1,lambda t:-.0008 if t==0 else (.0010+vol+.0026*haut*math.sin(t*8+3*math.sin(Lx*9)))*float(st(t,0,.16)))
        t1=np.linspace(0,1,len(G1)); cote=_nrm(np.cross(w1-u,u)); G1=G1+cote*((.0030*np.sin(t1*10+5*math.sin(Lx*7))+.0016*np.sin(t1*19+f0)+R.normal(0,.0022)*t1)*np.clip(t1/.12,0,1))[:,None]      # il ondule, il n'est pas peigné
        if visage_(G1): continue   # un cheveu ne traverse pas le visage
        lon=R.uniform(.62,1.)*(1-.10*mec); fin_=436+lon*490; Lz=np.linspace(470,fin_,n2); ec=1+.62*st(Lz,470,680)+.10*mec*st(Lz,560,900); G2=np.array([q_(Lx*158*e+(6*math.sin(z*.021+f0)+13*math.sin(z*.024+4*math.sin(Lx*7)))*(z-470)/300,z,1700-62*al**2+22*float(st(z,470,700))+cp*30*(1-al*.4)-10+7*math.cos(z*.024+f0*.7)) for z,e in zip(Lz,ec)])
        for i,g in enumerate(G2):
            h=peau_.ray_cast(V((g[0],g[1]+.5,g[2])),V((0,-1,0)))
            if h[0] is not None: G2[i,1]=max(g[1],h[0][1]+.004+.016*cp)
        G=np.concatenate([G1,G2]); 
        for _ in range(5): G[2:-1]=(G[1:-2]+2*G[2:-1]+G[3:])/4
        G=contourne(G,E,1)
        if haut_(G[:n1],casque): continue
        i=int(R.choice(3,p=(.50,.22,.28))); S_[i].append((G,r*R.uniform(.7,1.2),float(np.clip(.30+.22*mec+R.normal(0,.20),0,1))))
    F_=[]
    for p,no,f_,q in _racines(A,_zone(A),900 if FIN else 60,np.random.default_rng(31)):
        if q[0]<1420 and abs(p[0])<.062: continue   # aucun ne tombe devant le visage
        u=_nrm(p-C0); w=_nrm(q_(np.sign(p[0])*R.uniform(90,190),R.uniform(380,520),R.uniform(1640,1720))-C0); a_=R.uniform(.35,.9); G=_arc(bv,C0,u,w,18,lambda t:.001+(.012+.026*a_)*math.sin(t*a_*2.2)*R0_+.0022*math.sin(t*13+a_*40)*t); 
        if not visage_(G): F_.append((contourne(G,E,1),r*.8,.7))
    return [brins(A,'criniere',L_,mt) for L_,mt in zip(S_+[F_],T_+[T_[2]]) if L_]+sourcils(A,poil_('sourcil_j',(.075,.060,.048)),((20,268),(45,258),(80,250),(115,250),(150,266)),8,den(520,80),(.006,.011))
def toupet(A,X,mat,casque=None):
    """le colosse : cheveux noirs tirés vers un toupet haut serré dans une bague d'or, le bas de la chevelure libre jusqu'aux épaules, de fines plumes sombres au nœud"""
    vieille=LISIERE['jun-guerrier']; LISIERE['jun-guerrier']=(P_('1574,96 1600,92 1650,100 1690,136 1712,190 1722,248 1726,300 1737,350 1748,330 1758,290 1776,264 1815,246 1850,240 1884,262 1900,310 1895,360 1880,402 1880,440 1900,490 1930,530 1975,548 2300,548 2300,-150 1500,-150'),([0,50,90,120,145,160,172,184,195],[88,92,101,116,142,170,208,268,360]),1745)
    try: return _toupet(A,X,mat)
    finally: LISIERE['jun-guerrier']=vieille
def _toupet(A,X,mat):
    bv,E=crane_(A); peau_=A.get('bv_dos') or nue_(A); q_=_lieu(A); s=_ech(A); C0=q_(0,190,1790); d=_nrm(P3(0,.34,1.)); h=bv.ray_cast(V(C0+d*.03),V(d)); no_=np.array(h[0])+d*.004; g_=_nrm(np.cross(d,P3(1,0,0))); R=np.random.default_rng(4); z0=_zone(A); n1,n2=(16,20) if FIN else (8,10); r=.00037/DENSE**.6 if FIN else .0016
    haut=lambda f_,q,dx,p:z0(f_,q,dx,p)&(q[...,1]<330); O=tire(A,bv,mat,haut,no_,C0,den(17000,1500),gonfle=1.5,oreille=E)
    or_=X.or_; o=revolution('bague',[(20,-6),(27,-6),(29,0),(27,7),(25,12),(27,20),(26,34),(27,46),(25,52),(28,58),(29,66),(26,72),(20,72)],or_,40); T_b=M.Diagonal((s*2.7,s*2.7,s*1.35,1.)); bas=no_-d*s*14; o.data.transform(T_b); O.append(pose_(o,bas,d,A,haut=P3(0,-1,0))); ja=jade_(); an=[2*pi*i/9 for i in range(9)]; b=[boule_('perle',(27*cos(a),27*math.sin(a),33),1,ja,(6,6,9),2) for a in an]; O+=[pose_((x_.data.transform(T_b),x_)[1],bas,d,A,haut=P3(0,-1,0)) for x_ in b]
    L_=[]; bo=bas+d*s*78; nm=13; ME=[]      # le toupet : de grosses mèches lisses qui montent de la bague, s'arquent et retombent tout autour, chacune finit en pointe
    for i in range(nm): ME.append((2*pi*i/nm+R.normal(0,.16),(1.,.55,.85,.30)[i%4]*R.uniform(.9,1.1),R.uniform(.86,1.16)))
    for i in range(den(8000,700)):
        a,k,l_=ME[i%nm]; e=P3(cos(a),0,0)+g_*math.sin(a); f=_nrm(np.cross(d,e)); rr=26*math.sqrt(R.random()); b=R.uniform(0,2*pi); o1,o2=rr*cos(b),rr*math.sin(b); fi=R.uniform(.84,1.); fou=R.random()<.03; G=[]
        for w in np.linspace(-.16,1,n2):
            u=max(w,0)*fi; q=(.62+.38*math.sin(pi*min(1,u*1.5)))*max(0.,1-u)**.75*(1+2.2*fou*u)+.05; ro=34*k+(148*k+10)*u**.95; z=l_*150*((3.1*u-(1.75+1.55*k)*u*u) if w>0 else w*1.6)
            G.append(bo+(d*z+e*(ro+o1*q)+f*(o2*q+9*math.sin(u*3+i%nm)*u))*s)
        L_.append((np.array(G),r*R.uniform(.8,1.2),float(np.clip(.22+.5*max(0,o1/26)+R.normal(0,.14),0,1))))
    O.append(brins(A,'toupet',L_,mat)); L_=[]
    for p,no,f_,q in _racines(A,lambda f_,q,dx,p:z0(f_,q,dx,p)&(q[...,1]>215),den(12000,1100),np.random.default_rng(6)):      # le bas : libre, derrière l'oreille, jusqu'aux épaules
        u=_nrm(p-C0); lx=float(np.clip(p[0]/.070,-1,1)); Lx=float(np.clip(lx*R.uniform(.85,1.08)+R.normal(0,.05),-1,1)); al=abs(Lx); mec=math.sin(Lx*15+1.3*math.sin(q[1]*.03)); cp=R.uniform(.05,1)**1.1; b=q_(Lx*168,440,1990-72*al**2); G1=_arc(bv,C0,u,_nrm(b-C0),n1,lambda t:-.0008 if t==0 else (.0010+(.0050+.0050*(mec*.5+.5))*cp)*float(st(t,0,.16))); f0=R.uniform(0,6.3); fin_=436+R.uniform(.62,1.)*(1-.12*mec)*350; Lz=np.linspace(462,fin_,n2); ec=1.12+1.25*st(Lz,440,620)+.12*mec*st(Lz,540,760)
        G2=np.array([q_(Lx*152*e+(6*math.sin(z*.021+f0)+10*math.sin(z*.024+4*math.sin(Lx*7)))*(z-462)/300,z,1996-(72+120*float(st(z,462,560)))*al**2+16*float(st(z,470,700))+cp*24*(1-al*.4)-8) for z,e in zip(Lz,ec)])
        for i,g in enumerate(G2):
            cote=float(st(al,.40,.62)); h=peau_.ray_cast(V((g[0],g[1]+.5,g[2])),V((0,-1,0)))
            if h[0] is not None: G2[i,1]=g[1]*cote+max(g[1],h[0][1]+.004+.046*float(st(i/len(G2),.02,.35))*(1-.45*float(st(i/len(G2),.55,.95)))+.016*cp)*(1-cote)
            if cote>0 and A.get('bv_buste'):      # sur les côtés, elle se couche sur l'épaule au lieu de passer derrière
                h=A['bv_buste'].ray_cast(V((g[0],g[1],g[2]+.25)),V((0,0,-1)))
                if h[0] is not None: G2[i,2]=g[2]*(1-cote)+max(g[2],h[0][2]+.008+.018*cp)*cote
        G=np.concatenate([G1,G2])
        for _ in range(5): G[2:-1]=(G[1:-2]+2*G[2:-1]+G[3:])/4
        L_.append((contourne(G,E,1),r*R.uniform(.7,1.2),float(np.clip(.25+.25*mec+R.normal(0,.18),0,1))))
    O.append(brins(A,'libres',L_,mat,'neck_01')); from scipy.interpolate import CubicSpline      # de part et d'autre du cou : la chevelure sort de derrière l'oreille et se couche sur l'épaule, comme sur l'image
    for nom_,os_,n_,etal,CH in(('pans','neck_01',den(7500,700),34,((132,300,1880),(176,392,1872),(214,480,1818),(240,565,1745),(236,665,1690))),('folles','neck_01',den(260,36),44,((136,300,1872),(188,400,1858),(234,490,1800),(268,580,1735),(262,690,1672)))):
        M_=[]; f_=CubicSpline(np.linspace(0,1,5),np.array(CH,float)); T=np.linspace(0,1,n1+n2)
        for i in range(n_):
            sx=1 if i%2 else -1; m_=int(R.integers(0,5)); cx,cz=R.normal(0,.42,2)+np.array([math.cos(m_*2.4),math.sin(m_*2.4)])*.62; fi=R.uniform(.72,1.); fou=R.normal(0,1)*(R.random()<.10); G=[]
            for t in T:
                x,y,z=f_(t*fi); e=etal*(.30+1.0*math.sin(pi*min(1,t*1.15))**.8)*(1-.55*t); o=7*math.sin(4.2*t+m_*1.7)*t; G.append(q_(sx*(x+cx*e+o+fou*16*t),y+6*m_*t,z+cz*e+o*.6))
            G=np.array(G); cp=R.random()
            for j in range(2,len(G)):
                l_,n__,_,di=peau_.find_nearest(V(G[j]))
                if l_ is not None: k=float((V(G[j])-l_)@n__) if 0 else (V(G[j])-l_).dot(n__); mi=.004+.010*cp; G[j]=np.array(l_+n__*mi) if k<mi else G[j]
            for _ in range(3): G[1:-1]=(G[:-2]+2*G[1:-1]+G[2:])/4
            M_.append((G,r*R.uniform(.75,1.15),float(np.clip(.30+.35*cp+R.normal(0,.15),0,1))))
        O.append(brins(A,nom_,M_,mat,os_))
    mt=poil_('plume_sombre',(.012,.032,.018))
    for i in range(6):      # de fines plumes sombres, piquées au pied de la bague
        z=_nrm(P3(.55+.16*(i%3),.55-.12*i,.52-.26*(i%2)-.05*i)); f=_nrm(np.cross(z,P3(0,1,0))); y=-f; x=np.cross(y,z); o=feuille(s*(215-22*(i%3)),s*10,s*3,mt,base=.35,pointe=2.4,n=14,m=5,epais=.0008,courbe=s*46); T=np.eye(4); T[:3,0],T[:3,1],T[:3,2],T[:3,3]=x,y,z,no_+d*s*4+z*s*24; o.data.transform(M(T.tolist())); O.append(lie(o,A['arm'],'head'))
    return O
SOURCIL_C=((11,235),(30,233),(60,226),(90,216),(115,211),(135,217),(152,228))
def sourcils_c(A):
    """les sourcils du colosse : épais, noirs, froncés jusqu'à la racine du nez"""
    return sourcils(A,poil_('sourcil_c',(.012,.009,.008)),SOURCIL_C,11,den(1000,160),(.005,.0085),pente=(.75,.75))
def chevelure(A,X,casque=None,barbe_=True):
    nom=A['vis']['nom']
    if A.get('toupet'): return toupet(A,X,poil_(*COULEUR[nom]),casque)
    return {'jun-guerrier':frange,'jun-chasseresse':tresses,'jun-chaman':criniere}[nom](A,X,poil_(*COULEUR[nom]),casque)
def boucles(A,X):
    """la chasseresse : un cabochon de jade bombé dans un jonc d'or, à chaque lobe"""
    q_=_lieu(A); s=_ech(A); ja=jade_(); O=[]
    for k in(1,-1):
        T=M.Diagonal((s*.86,s*1.12,s,1.)); p=q_(k*181,470,1488); n=(k*.72,-.68,.06)
        for o in(revolution('cabochon',[(.1,13),(16,11.5),(28,7),(35,0),(35,-6),(.1,-6)],ja,40),maille(tube('jonc',[(37*cos(a),37*math.sin(a),0) for a in np.linspace(0,2*pi,49)[:-1]],lambda u:7.5,X.or_,ferme=True,res=4)),maille(tube('attache',[(0,33,-2),(0,46,-4)],lambda u:5,X.or_,res=3))): o.data.transform(T); O.append(pose_(o,p,n,A,haut=P3(0,0,1)))
    return O
def bijoux(A,X): return {'jun-guerrier':disques,'jun-chasseresse':boucles,'jun-chaman':anneaux}.get(A['vis']['nom'],lambda A,X:[])(A,X)
