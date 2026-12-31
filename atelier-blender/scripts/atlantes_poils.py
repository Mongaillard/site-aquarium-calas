# atlantes_poils.py : les cheveux et la barbe des Atlantes, d'après leurs quatre images de référence.
#   chevelure(A,X)          la coiffure entière de la tête portée par ce corps : boucles brunes (atl-jeune), cheveux courts (atl-soldat), boucles et barbe grises (atl-veteran), tresses noires (atl-pretresse)
#   chevelure(A,X,casque=z) sous un casque ou un capuchon : rien au-dessus de la hauteur z (en mètres), pour que rien ne le traverse
# Les lisières sont relevées sur le profil de l'image (x, z en pixels, profil tourné vers la gauche) et de face (écart au milieu -> hauteur).
from visages import *; from visages import _peau_bvh,_semis,_facettes,_dedans; import boreens_poils as BN; from boreens_poils import _lieu,_ech,_nrm,lisse_,ligne,natte,rang,queue,cordon
BN.ZZ.update({'atl-jeune':((100,99),(293,292.2),(410,413),(468,470),(580,585)),'atl-soldat':((100,98),(291,290.3),(422,424),(484,486),(614,617)),'atl-veteran':((100,100),(271,273.9),(394,393),(453,455),(572,576)),'atl-pretresse':((100,100),(262,261.2),(381,383),(439,440),(549,549))})
LISIERE={'atl-jeune':(((1500,146),(1560,150),(1598,190),(1625,245),(1650,300),(1668,352),(1705,360),(1738,325),(1760,290),(1788,268),(1828,286),(1846,340),(1835,400),(1848,455),(1872,505),(1915,540),(2080,520),(2080,-90),(1440,-90)),([0,60,110,135,150,165,185],[138,140,150,185,240,310,520]),1740),
 'atl-soldat':(((1480,135),(1560,138),(1600,150),(1612,200),(1635,260),(1650,320),(1655,385),(1700,385),(1720,340),(1745,290),(1765,265),(1803,260),(1848,278),(1864,330),(1856,410),(1868,465),(1895,508),(1945,520),(2060,500),(2060,-90),(1440,-90)),([0,60,110,140,152,165,185],[126,128,134,165,250,330,540]),1760),
 'atl-veteran':(((1515,112),(1580,106),(1650,112),(1660,170),(1664,230),(1690,300),(1700,380),(1738,380),(1752,320),(1772,275),(1790,252),(1816,246),(1856,264),(1874,310),(1862,380),(1858,430),(1885,480),(1935,512),(2080,500),(2080,-90),(1460,-90)),([0,60,110,135,150,160,180],[104,108,118,150,220,300,520]),1765),
 'atl-pretresse':(((1462,98),(1520,104),(1562,160),(1600,225),(1640,280),(1680,292),(1705,262),(1743,238),(1785,262),(1792,330),(1785,390),(1810,440),(1835,478),(2000,480),(2000,-90),(1420,-90)),([0,50,90,115,135,150,162],[97,101,109,131,171,226,300]),1660)}
COULEUR={'atl-jeune':('chatain',(.092,.046,.022)),'atl-soldat':('brun',(.044,.029,.020)),'atl-veteran':('grison',(.110,.098,.088)),'atl-pretresse':('jais',(.018,.014,.014))}
def _zone(A):
    L_,(fx,fz),px=LISIERE[A['vis']['nom']]; return lambda f_,q_,dx,p:_dedans(q_,L_)&((f_[:,1]<np.interp(dx,fx,fz))|(q_[:,0]>px))
def _racines(A,zone,n,R,poids=None):
    """n racines dans la zone : (place, normale, face, profil)"""
    P,v,F,C,Q,Nq,Pq,Wq,ar=_facettes(A); I_=INFO[v['nom']]; ar2=ar*(P[[f[0] for f in F],2]>v['e'][2]-.17); U=[]; tours=0
    while len(U)<n and tours<60:
        i,p,f_,q_=_semis(A,F,ar2,n*5,R); k=zone(f_,q_,np.abs(f_[:,0]-I_['milieu']),p); k&=(R.random(len(k))<poids(f_,q_,p)) if poids else True; U+=[(a,Nq[b],c,d) for a,b,c,d in zip(p[k],i[k],f_[k],q_[k])]; tours+=1
    return U[:n]
def boucle(bv,p,d,l,h,r,tours,n,R,poids=.0,souple=.10):
    """une mèche bouclée : elle part de p dans le sens d, suit la peau à la hauteur h, et s'enroule (rayon r)"""
    q=np.array(p,float); d=_nrm(np.array(d,float)); G=[]; f0=R.uniform(0,2*pi); sens=R.choice([-1,1]); r_=lambda t:r*float(st(t,.02,.35))*(1+.25*math.sin(t*5+f0)); dv=R.normal(0,souple,3)
    for k in range(n):
        t=k/(n-1); c,no,_,_=bv.find_nearest(V(q)); c,no=np.array(c),np.array(no); d=d+dv*.18+np.array([0,0,-poids*.10]); d-=no*(d@no); d=_nrm(d); b=np.cross(no,d); a=f0+sens*2*pi*tours*t
        G.append(c+no*(-.0008 if k==0 else .0008+h*float(st(t,0,.30))+r_(t)*(1+math.sin(a)))+b*r_(t)*cos(a)+d*r_(t)*.35*math.sin(a+.8)); q=c+no*.001+d*l/(n-1)
    return np.array(G)
def _sous(L_,casque): return L_ if casque is None else [m for m in L_ if m[0][:,2].max()<casque]
def _tete(A): return _lieu(A)(0,60,{'atl-jeune':1800,'atl-soldat':1800,'atl-veteran':1800}.get(A['vis']['nom'],1700))
def courts(A,mat,casque=None,graine=4):
    """les cheveux courts du soldat : couchés vers l'avant sur le dessus, vers le bas aux tempes et sur la nuque, un peu hérissés"""
    R=np.random.default_rng(graine); bv=_peau_bvh(A); n,r=(int(15000*DENSE),.00040/DENSE**.6) if FIN else (1500,.0017); L_=[]
    for p,no,f_,q_ in _racines(A,_zone(A),n,R):
        hz=q_[1]; k=float(st(-hz,-215,-110)); m_=.5+.5*math.sin(p[0]*105+1.3*math.sin(p[1]*70))*math.cos(p[1]*64+p[0]*33); cote=np.sign(p[0]) or 1; ar=float(st(q_[0],1840,1960)); d=np.array([.22*cote*(1-k)+.60*(m_-.5)*k,-1.*k*(1-ar)+.25*(1-k),-.95*(1-k)-.9*ar*k+.08*k]); l=(.0055+.0175*k)*R.uniform(.7,1.15); leve=(.0020+.0085*k)*R.uniform(.35,1.1)*(.75+.5*m_)
        L_.append((couche_(bv,p,d,l,lambda t:leve*min(1,t*2.4)*(1+.35*t),8,R,.10),r*R.uniform(.7,1.2),float(np.clip(.22+.5*m_*k+R.normal(0,.20),0,1))))
    L_=_sous(L_,casque); return [brins(A,'cheveux',L_,mat)] if L_ else []
def boucles(A,mats,ng,m,l,h,r,tours,casque=None,graine=4,poids=.5,ecart=.0016,ray=.00040,front=.0,parts=(1.,)):
    """une tignasse bouclée : des mèches enroulées qui rayonnent depuis le sommet du crâne et retombent"""
    R=np.random.default_rng(graine); bv=_peau_bvh(A); K=_tete(A); s=_ech(A); S_=[[] for _ in mats]; n=26 if FIN else 14; e=A['vis']['e']; bas=[]
    for p,no,f_,q_ in _racines(A,_zone(A),ng,R):
        d=p-K; d-=no*(d@no); pr=1-float(st(np.linalg.norm(p-K),.030,.075)); d=_nrm(d)*(1-pr)+pr*np.array([np.sign(p[0])*.25,-1.,0])+R.normal(0,.38+.55*pr,3)+np.array([0,0,-.35]); haut=float(st(-q_[1],-330,-90)); ll=l*R.uniform(.70,1.20)*(.55+.45*haut)*(1-front*float(st(-q_[0],-1640,-1540))); hh=h*R.uniform(.25,1.10)*(.40+.60*haut); G=boucle(bv,p,d,ll,hh,r*R.uniform(.65,1.25),tours*R.uniform(.75,1.3)*ll/l,n,R,poids)
        if casque is not None and G[:,2].max()>casque: continue
        i=int(R.choice(len(mats),p=np.array(parts)/sum(parts))); S_[i]+=touffe(G,R,m,ecart,ray,serre=.35,folie=.0006,fous=.07,long_=(.75,1.05))
    return [brins(A,'boucles',L_,mt) for L_,mt in zip(S_,mats) if L_]
def barbe(A,mats,parts=(1.,),ng=None,graine=3,casque=None,dy=0,court=1.):
    """la barbe drue du vétéran : bouclée, plus longue au menton, la moustache tombe de part et d'autre de la bouche"""
    P,v,F,C,Q,Nq,Pq,Wq,ar=_facettes(A); I_=INFO[v['nom']]; R=np.random.default_rng(graine); bv=_peau_bvh(A); S_=[[] for _ in mats]; n=20 if FIN else 11; mm=16 if FIN else 5; ra=.00038 if FIN else .0014; ng=ng or (1500 if FIN else 260)
    haut=lambda dx:np.interp(dx,[0,30,62,80,100,120,140,158,175],[478,490,502,500,470,425,402,370,255]); mh=lambda dx:np.interp(dx,[0,40,70,105],[400,400,414,442]); mb=lambda dx:np.interp(dx,[0,20,50,80,108],[430,434,446,470,505])
    menton=lambda f_,q_,dx,p:(f_[:,1]>haut(dx))&(f_[:,1]<np.interp(dx,[0,80,120,170],[640,625,590,500]))&(q_[:,0]<np.interp(q_[:,1],[250,330,400,500,560,640],[1745,1745,1750,1752,1725,1640])); mous=lambda f_,q_,dx,p:(f_[:,1]>mh(dx))&(f_[:,1]<mb(dx))&(dx<108)
    for quoi,z,k in((0,menton,ng),(1,mous,ng//4)):
        for p,no,f_,q_ in _racines(A,lambda f_,q_,dx,p,z=z:z(f_-[0,dy],q_-[0,dy],dx,p),k,R):
            f_=f_-[0,dy]; q_=q_-[0,dy]; cote=np.sign(p[0]) or 1; dx=abs(f_[0]-I_['milieu'])
            if quoi: d=np.array([cote*(.35+dx/95),-.15,-.75]); ll=R.uniform(.012,.021); hh=R.uniform(.0015,.0050); rr=R.uniform(.0008,.0018); to=.7; G=boucle(bv,p,d,ll,hh,rr,to,n,R,.25,.05)
            else:   # elle quitte la peau : au menton elle avance et tombe, sur les joues elle descend en s'écartant
                g=float(st(f_[1],440,560))*(1-float(st(dx,60,150))*.6); ll=court*R.uniform(.60,1.10)*(.012+.019*g); av=no*(.62-.10*g)+np.array([cote*.10,-.12*g,-.50-.55*g]); av=_nrm(av); f0=R.uniform(0,6.3); sens=R.choice([-1,1]); rr=R.uniform(.0018,.0034); to=ll/.0155*R.uniform(.8,1.3); a1=_nrm(np.cross(av,P3(1,.2,.1))); a2=np.cross(av,a1); tomb=.25+.35*g
                G=np.array([p+no*(-.0008 if k_==0 else 0)+av*ll*t+np.array([0,0,-tomb*ll*t*t])*.6+(a1*cos(f0+sens*2*pi*to*t)+a2*math.sin(f0+sens*2*pi*to*t))*rr*float(st(t,.05,.5)) for k_,t in enumerate(np.linspace(0,1,n))])
            i=int(R.choice(len(mats),p=np.array(parts)/sum(parts))); S_[i]+=touffe(G,R,mm,.0013,ra,serre=.30,folie=.0006,fous=.10,long_=(.7,1.05))
    return [brins(A,'barbe',L_,mt) for L_,mt in zip(S_,mats) if L_]
def tresses(A,X,mat,court=False,graine=3):
    """la prêtresse : une raie au milieu ; de chaque côté les cheveux tirés vers une tresse en couronne ; les deux se rejoignent en une lourde natte dans le dos"""
    bv=_peau_bvh(A); s=_ech(A); c=(215,1690); O=[]; K=[]; den=lambda a,b:int(a*DENSE) if FIN else b
    for k in(1,-1):
        q=ligne(A,bv,[(1540,66,62),(1580,56),(1635,64),(1690,84),(1750,108),(1805,136),(1850,170),(1885,212,58),(1902,256,26),(1900,300,8)],k,.0060,centre=c); K.append(q[0]); O+=natte(A,'natte',*q,lambda u:s*np.interp(u,[0,.12,.55,1],[16,31,42,40]),mat,pas=4.6,dens=1.,graine=1+(k>0),phase=k*.8,fous=.08)
    zone=_zone(A); O+=rang(A,bv,mat,K,zone,den(15000,1300),haut=.0065,avance=1.2,portee=.095,graine=graine)
    pts=[(0,262,1922),(0,320,1926),(0,390,1908),(0,460,1896),(0,540,1902),(0,640,1922),(0,760,1938),(0,880,1940)]; O+=queue(A,bv,mat,'queue',pts[:6] if court else pts,lambda u:s*np.interp(u,[0,.10,.25,.7,.92,1],[36,50,58,50,36,14]),recul=.010,graine=11,fous=.08)[0]
    R=np.random.default_rng(6); L_=[]   # quelques mèches folles devant l'oreille et sur la nuque
    for p,no,f_,q_ in _racines(A,lambda f_,q_,dx,p:_dedans(q_,((1590,215),(1650,262),(1690,275),(1690,310),(1650,310),(1610,262))),90 if FIN else 14,R):
        L_.append((couche_(bv,p,np.array([0,.30+R.normal(0,.2),-1.]),R.uniform(.014,.040),lambda t:.0012+.0035*t*R.random(),10,R,.12),(.00034 if FIN else .0012)*.8,R.uniform(.2,.8)))
    O.append(brins(A,'folles',L_,mat)); return O
def chevelure(A,X,casque=None,court=False,barbe_=True,heros=False):
    nom=A['vis']['nom']
    if nom[:4] in('mag-','sam-','jun-'): import poils_neufs; return poils_neufs.chevelure(A,X,casque,barbe_)
    mat=poil_(*COULEUR[nom])
    if nom=='atl-soldat' and heros:      # le champion : les mêmes cheveux bruns, longs et ondulés, une barbe courte
        return boucles(A,[mat],*((680,22) if FIN else (210,6)),.068,.0130,.0052,1.3,casque,poids=.8,ray=.00038 if FIN else .0015,ecart=.0017 if FIN else .0024,front=.15)+barbe(A,[mat],(1.,),dy=31,court=.45)
    if nom=='atl-soldat': return courts(A,mat,casque)
    if nom=='atl-jeune': return boucles(A,[mat],*((640,22) if FIN else (190,6)),.054,.0125,.0050,1.6,casque,poids=.6,ray=.00038 if FIN else .0015,ecart=.0017 if FIN else .0024,front=.25)
    if nom=='atl-veteran':
        T_=[mat,poil_('argent_a',(.260,.245,.225)),poil_('charbon',(.034,.030,.027))]; pa=(.44,.22,.34); return boucles(A,T_,*((760,16) if FIN else (210,6)),.030,.0060,.0028,1.3,casque,poids=.4,ray=.00038 if FIN else .0015,ecart=.0014 if FIN else .0022,parts=pa)+(barbe(A,[T_[0],T_[1],T_[2]],(.40,.34,.26)) if barbe_ else [])
    return tresses(A,X,mat,court)
def tresse_devant(A,X,B,cote=-1,graine=5):
    """la longue tresse de la prêtresse, ramenée devant l'épaule et serrée d'anneaux d'or, et les mèches ondulées qui encadrent le visage. B : ce sur quoi elle repose"""
    from soleil import devant_; mat=bpy.data.materials.get('jais') or poil_(*COULEUR['atl-pretresse']); bv=_peau_bvh(A); e=A['vis']['e']; ep=A['mes']['ep']; k=cote; xs=[.062,.074,.088,.094,.094,.088,.080]; zs=[ep+.115,ep+.062,ep+.012,ep-.060,ep-.140,ep-.225,ep-.300]; ys=[e[1]+.118,e[1]+.108,None,None,None,None,None]; P=[]
    for x,z,y in zip(xs,zs,ys): P.append((k*x,devant_(B,k*x,z)-.017 if y is None else y,z))
    P=lisse_(np.array(P),60); u=np.linspace(0,1,60); r=np.interp(u,[0,.10,.55,.93,1],[.013,.0185,.0190,.0140,.0050])
    for i,p in enumerate(P):
        if u[i]>.30: P[i,1]=min(p[1],devant_(B,p[0],p[2])-r[i]*.55)
        else:
            c,no,_,_=bv.find_nearest(V(p)); d=(p-np.array(c))@np.array(no)
            if d<r[i]*.75: P[i]=np.array(c)+np.array(no)*r[i]*.75
    for _ in range(4): P[1:-1]=(P[:-2]+2*P[1:-1]+P[2:])/4
    N=np.tile(P3(k*.35,-1,.15),(60,1)); O=natte(A,'natte-devant',P,N,lambda t:float(np.interp(t,u,r)),mat,pas=4.6,dens=1.,graine=graine,os_='spine_03',fous=.07); T_=_nrm(np.gradient(P,axis=0))
    for t in(.34,.66,.935):
        i=int(t*59); a=r[i]*1.02; o=maille(tube('anneau-tresse',[(a*cos(w),a*.72*math.sin(w),0) for w in np.linspace(0,2*pi,25)[:-1]],.0042,X.or_,ferme=True,res=2)); y=_nrm(N[i]-T_[i]*(N[i]@T_[i])); x=np.cross(y,T_[i]); o.data.transform(M([[x[j],y[j],T_[i][j],P[i][j]] for j in range(3)]+[[0,0,0,1]])); O.append(lie(o,A['arm'],'spine_03'))
    # les mèches : elles partent des tempes, ondulent devant l'oreille et frôlent la mâchoire
    R=np.random.default_rng(graine); S_=[]; n=30 if FIN else 16; m,ra,ec=(34,.00036,.0030) if FIN else (9,.0014,.0036); I_=INFO[A['vis']['nom']]; Q_=_lieu(A)
    for c in(1,-1):
        for j in range(9):
            z0=e[2]+R.uniform(.018,.052); y0=e[1]+R.uniform(.030,.072); h=bv.ray_cast(V((c*.4,y0,z0)),V((-c,0,0)))
            if h[0] is None: continue
            p=np.array(h[0]); L_=R.uniform(.11,.20); f0=R.uniform(0,6.3); am=R.uniform(.004,.008); to=R.uniform(1.6,2.6); rec=R.uniform(-.004,.030); G=[]
            for i in range(n):
                t=i/(n-1); q=p+P3(c*(.010*math.sin(min(1,t*3)*pi/2)),rec*t,-L_*t); q=q+P3(c*am*cos(f0+2*pi*to*t),am*math.sin(f0+2*pi*to*t),0)*float(st(t,.05,.35)); g_,no,_,_=bv.find_nearest(V(q)); d=(q-np.array(g_))@np.array(no)
                if i and d<.0055: q=np.array(g_)+np.array(no)*.0055
                G.append(q if i else p-np.array(h[1])*.0008)
            S_+=touffe(np.array(G),R,m,ec,ra,serre=.45,folie=.0007,fous=.08,long_=(.75,1.05))
    return O+[brins(A,'folles-devant',S_,mat)]

