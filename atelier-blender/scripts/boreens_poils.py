# boreens_poils.py : les nattes, les chevelures et la barbe des Nordiques, d'après leurs trois images de référence.
#   natte(A,nom,C,N,R,mat)      une vraie natte à trois brins le long d'une ligne : chaque brin est un faisceau de cheveux qui passe dessus, dessous
#   chevelure(A,X)              la coiffure entière de la tête portée par ce corps (nor-guerrier, nor-archere, nor-voyante)
# Les lignes des nattes sont relevées sur le profil de l'image (x, z en pixels, profil tourné vers la gauche) et posées sur le crâne sculpté.
from visages import *; from visages import _peau_bvh,_semis,_facettes,_dedans
ZZ={'nor-guerrier':((100,97),(205,202),(233,229),(333,327),(381,379),(475,473)),'nor-archere':((125,120),(288,285.3),(402,398),(452,453),(563,566)),'nor-voyante':((100,92),(138,137),(274,273.5),(400,399),(455,456),(566,573))}
ROUX,BLOND,ARGENT=(.250,.070,.018),(.330,.205,.092),(.360,.345,.335)
def _lieu(A):
    """(écart au milieu, hauteur sur le profil, x du profil) -> un point du corps"""
    I_=INFO[A['vis']['nom']]; z=np.array(ZZ[A['vis']['nom']],float); z=np.r_[[z[0]-400],z,[z[-1]+400]]; return lambda dx,v,p:place(A,I_['milieu']+dx,np.interp(v,z[:,0],z[:,1]),p)
def _ech(A): I_=INFO[A['vis']['nom']]; return I_['ech']*A.get('tete',I_['tete'])/I_['tete']
def lisse_(P,n):
    """une ligne souple par ces points, n points à pas égal"""
    from scipy.interpolate import CubicSpline as CS; P=np.asarray(P,float); t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; Q=CS(t/t[-1],P)(np.linspace(0,1,n*6)); t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; u=np.linspace(0,t[-1],n); return np.stack([np.interp(u,t,Q[:,i]) for i in range(3)],1)
def _nrm(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def ligne(A,bv,pts,cote=1,haut=.004,n=60,centre=None):
    """une ligne lue sur le profil, posée sur le crâne : [(x, z[, écart])] ; sans écart, on le trouve en visant le crâne de côté. Rend les points et leur normale"""
    q_=_lieu(A); P=[]; C0=q_(0,*(centre or (200,1880)))
    for a in pts:
        x,z=a[:2]; p=q_(0,z,x)
        if len(a)>2: w=p+P3(cote*a[2]*_ech(A),0,0); d=_nrm(w-C0); h=bv.ray_cast(V(C0+d*.03),V(d)); w=np.array(h[0]) if h[0] is not None and np.linalg.norm(np.array(h[0])-C0)<.14 else w
        else:
            h=bv.ray_cast(V((cote*.5,p[1],p[2])),V((-cote,0,0))); w=np.array(h[0]) if h[0] is not None and cote*h[0][0]>0 else p
        P.append(w)
    P=lisse_(P,n); N=[]; Q=[]
    for p in P: c,no,_,_=bv.find_nearest(V(p)); c,no=np.array(c),np.array(no); Q.append(c); N.append(no)
    N=np.array(N)
    for _ in range(6): N[1:-1]=(N[:-2]+2*N[1:-1]+N[2:])/4
    N=_nrm(N); Q=np.array(Q)
    for _ in range(4): Q[1:-1]=(Q[:-2]+2*Q[1:-1]+Q[2:])/4
    return Q+N*haut,N
def natte(A,nom,C,N,R,mat,pas=4.6,dens=1.,fous=.05,graine=1,os_='head',plate=.62,phase=0.,bout=.0):
    """C, N : la ligne et ses normales ; R(u) : demi-largeur. Trois brins qui se croisent, une âme sombre dans chacun, des cheveux autour"""
    R=R if callable(R) else (lambda r:lambda u:r)(R); L_=np.linalg.norm(np.diff(C,axis=0),axis=1).sum(); rm=np.mean([R(u) for u in np.linspace(0,1,9)]); tours=L_/(pas*rm); n=int(max(24,tours*(16 if FIN else 9))); C=lisse_(C,n); t0=np.linspace(0,1,len(N)); u=np.linspace(0,1,n); N=_nrm(np.stack([np.interp(u,t0,N[:,i]) for i in range(3)],1)); T=_nrm(np.gradient(C,axis=0)); N=_nrm(N-T*(N*T).sum(1)[:,None]); B=np.cross(T,N); r=np.array([R(x) for x in u]); G=np.random.default_rng(graine); O=[]; L=[]
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1)/(pas*np.maximum((r[1:]+r[:-1])/2,1e-4)))]*2*pi+phase; m,ra=(int(70*dens),.00036) if FIN else (max(7,int(12*dens)),.0014)
    for i in range(3):
        a=s+2*pi*i/3; x=.50*np.sin(a); z=plate*.42*np.sin(2*a); S=C+B*(x*r)[:,None]+N*(z*r)[:,None]; Ts=_nrm(np.gradient(S,axis=0)); E1=_nrm(N-Ts*(N*Ts).sum(1)[:,None]); E2=np.cross(Ts,E1); rs=.46*r*(.92+.08*np.cos(2*a)); fin=np.minimum(1,np.minimum(u*14,(1-u)*14+bout)); te=G.uniform(.25,.75)
        o=maille(tube(nom+'-ame',[tuple(p) for p in S],lambda v,rs=rs,fin=fin:float(np.interp(v,u,rs*fin))*.86+1e-5,mat,res=3 if FIN else 2)); O.append(lie(o,A['arm'],os_))
        for j in range(m):
            f=2*pi*(j+G.random())/m; k=G.uniform(.90,1.06); vr=G.normal(.25,.12); fo=G.random()<fous; bosse_=1+(G.uniform(.25,.8)*np.exp(-((u-G.random())/.03)**2) if fo else 0)+.03*np.sin(u*G.uniform(20,60)+f); g=f+vr*(s-s[0]); L.append((S+(E1*(np.cos(g)*rs*fin*k*bosse_*.86)[:,None]+E2*(np.sin(g)*rs*fin*k*bosse_)[:,None]),ra*G.uniform(.75,1.2),float(np.clip(te+.22*math.sin(f*5)+G.normal(0,.16),0,1))))
    O.append(brins(A,nom,L,mat,os_)); return O
def rang(A,bv,mat,nattes,zone,n,haut=.0035,avance=1.5,graine=3,portee=.045):
    """les cheveux entre les nattes : chacun part de sa racine et rejoint la natte la plus proche, un peu plus loin en arrière"""
    P,v,F,C,Q,Nq,Pq,Wq,ar=_facettes(A); R=np.random.default_rng(graine); I_=INFO[v['nom']]; U=[]; ar2=ar*(P[[f[0] for f in F],2]>v['e'][2]-.10)
    while len(U)<n: i,p,f_,q_=_semis(A,F,ar2,n*5,R); k=zone(f_,q_,np.abs(f_[:,0]-I_['milieu']),p); U+=list(p[k])
    U=np.array(U[:n]); T_=[(c,np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]) for c in nattes]; L=[]; ra=.00036 if FIN else .0014; k_=10 if FIN else 7
    for p in U:
        b=min(((np.linalg.norm(c-p,axis=1).min(),j) for j,(c,_) in enumerate(T_))); d,j=b
        if d>portee: continue
        c,s=T_[j]; i=int(np.argmin(np.linalg.norm(c-p,axis=1))); w=s[i]+d*avance+R.uniform(.004,.012); q=np.array([np.interp(w,s,c[:,a]) for a in range(3)]); m_=.5+.5*math.sin(w*900); G=[]; h=haut*R.uniform(.4,1.15)*(.7+.6*m_); cb=p+(q-p)*.5+(c[min(i+2,len(c)-1)]-c[i])*0
        for a in range(k_):
            t=a/(k_-1); x=(1-t)**2*p+2*t*(1-t)*(cb+(p-cb)*.15)+t*t*q; co,no,_,_=bv.find_nearest(V(x)); co,no=np.array(co),np.array(no); G.append(co+no*(-.0008 if a==0 else (.0010+h*float(st(t,0,.5)))) if t<.8 else (co+no*(.0010+h))*(1-(t-.8)*5)+q*(t-.8)*5)
        L.append((np.array(G),ra*R.uniform(.7,1.15),float(np.clip(.22+.45*m_+R.normal(0,.17),0,1))))
    return [brins(A,'rang',L,mat)]
def queue(A,bv,mat,nom,pts,R,recul=.004,**k):
    """une natte qui tombe : [(écart, z, x)] ; elle ne rentre jamais dans le cou ni le dos"""
    q_=_lieu(A); P=lisse_([q_(*a) for a in pts],50); u=np.linspace(0,1,50); r=np.array([R(x) if callable(R) else R for x in u])
    for i,p in enumerate(P):
        h=bv.ray_cast(V((p[0],p[1]+.5,p[2])),V((0,-1,0)))
        if h[0] is not None: P[i,1]=max(p[1],h[0][1]+r[i]*.62+recul)
    for _ in range(5): P[1:-1]=(P[:-2]+2*P[1:-1]+P[2:])/4
    N=np.tile(P3(0,1,.0),(50,1)); return natte(A,nom,P,N,R,mat,**k),P
def cordon(A,X,p,t,r,tours=4,h=.0032,mat=None,graine=1):
    """un lien de cuir enroulé : p le centre, t l'axe, r le rayon"""
    t=_nrm(np.array(t,float)); a=_nrm(np.cross(t,P3(1,0,.1))); b=np.cross(t,a); G=np.random.default_rng(graine); n=26*tours; o=maille(tube('lien',[tuple(p+t*((i/n-.5)*tours*h*2*.92+.0006*math.sin(i*.9))+(a*cos(2*pi*i/26)+b*sin(2*pi*i/26))*r*(1+.05*math.sin(i*.31+graine))) for i in range(n+1)],h,mat or X.cuirn,res=3)); return [lie(o,A['arm'],'head')]
def bague(A,X,p,t,r,h):
    """un anneau de fer gravé d'entrelacs"""
    t=_nrm(np.array(t,float)); prof=[(r*.80,-h),(r*1.02,-h),(r*1.10,-h*.90),(r*1.10,-h*.74),(r,-h*.66),(r,h*.66),(r*1.10,h*.74),(r*1.10,h*.90),(r*1.02,h),(r*.80,h)]; o=revolution('bague',prof,X.fer,40); O=[o]
    for s in(0,pi): O.append(maille(tube('entrelacs',[(cos(a)*r*1.02,sin(a)*r*1.02,h*.40*math.sin(a*5+s)) for a in np.linspace(0,2*pi,140)],r*.075,X.fer,res=2)))
    m=V((0,0,1)).rotation_difference(V(t)).to_matrix().to_4x4(); [x.data.transform(M.Translation(V(p))@m) for x in O]; return [lie(x,A['arm'],'head') for x in O]
# ---- la barbe du guerrier
B_LAR=((330,345,360,400,440,480,510,550,600,640,690,730),(150,160,170,184,186,177,163,140,106,80,56,40)); B_AV=((330,350,370,420,440,460,500,540,580,640,700),(1640,1637,1636,1645,1637,1629,1624,1621,1617,1616,1613)); B_AR=((300,340,360,400,440,480,520,540,590,640,690,730),(1862,1866,1880,1896,1892,1874,1842,1821,1771,1721,1681,1655))
def barbe(A,X,mat,long_=1.,tresse=True,moustache=True,graine=3):
    P,v,F,C,Q,Nq,Pq,Wq,ar=_facettes(A); I_=INFO[v['nom']]; s=_ech(A); R=np.random.default_rng(graine); q_=_lieu(A); m0=I_['milieu']; dx=np.abs(C[:,0]-m0); z=C[:,1]; ng,m,r=(620,30,.00036) if FIN else (150,7,.0015); n=26 if FIN else 14; O=[]; Lb=lambda h:430+(h-430)*long_ if h>430 else h; lar=lambda h:np.interp(h,*B_LAR); av=lambda h:np.interp(h,*B_AV); ar_=lambda h:np.interp(h,*B_AR)
    bord=np.interp(dx,[0,30,50,62,85,110,130,150],[408,404,392,372,388,372,345,262]); ix=np.nonzero((z>bord)&(z<600)&(Q[:,0]<np.interp(z,[260,340,400,470,600],[1868,1872,1880,1850,1790]))&(Wq>.25)&(Nq[:,1]<.9))[0]; G_=[]
    for i in R.choice(ix,ng,p=ar[ix]/ar[ix].sum()):
        p=_pt(P,F[i],R); nn=Nq[i]; h0=I_['oeil'][0]-(p[2]-v['e'][2])/s; x0=p[0]/s; p0=I_['oeil'][1]+(p[1]-v['e'][1])/s; u=np.clip(x0/lar(h0),-.97,.97); w=np.clip((p0-av(h0))/max(ar_(h0)-av(h0),1),0,1); wm=.5*(1-math.sqrt(1-u*u)); w=max(wm,min(1-wm*.5,wm+(w-wm)*R.uniform(.25,1.))); hf=np.clip(h0+R.uniform(150,330)*(1-.45*w)*(1-.35*abs(u)),470,700); f1=u*5+w*4+R.normal(0,.7); la=.040+R.normal(0,.004); am=R.uniform(.0012,.0034); g=[]
        for k in range(n):
            t=k/(n-1); h=h0+(hf-h0)*t; a=float(st(t,0,.30)); e_=q_(u*lar(h)*(1-.10*t),Lb(h),av(h)+(ar_(h)-av(h))*w); s0=p+nn*(-.002+.020*t); c=s0*(1-a)+e_*a; ph=(h-h0)*s/la*2*pi; o_=am*float(st(t,.05,.35))*(1+.8*t); g.append(c+np.array([math.sin(ph+f1)*o_,math.cos(ph*.93+f1+1.4)*o_*.6,0]))
        G_+=touffe(g,R,m,.0036,r,serre=.40,folie=.0011,fous=.10,long_=(.62,1.05))
    O.append(brins(A,'barbe',G_,mat))
    if moustache:
        G_=[]; ix=np.nonzero((z>326)&(z<368)&(dx<62)&(Nq[:,1]<-.1)&(Wq>.3))[0]
        for i in R.choice(ix,ng//3,p=ar[ix]/ar[ix].sum()):
            p=_pt(P,F[i],R); sg=np.sign(p[0]) or 1; x0=abs(p[0])/s; h0=I_['oeil'][0]-(p[2]-v['e'][2])/s; b=R.uniform(-9,9); fin_=R.uniform(.62,1.); X_=[x0,x0*.8+22,x0*.45+56,x0*.25+84,x0*.15+100]; H_=[h0,h0*.6+142+b*.4,h0*.35+243+b,h0*.2+330+b,h0*.1+405+b]; g=[]
            for k in range(n):
                t=k/(n-1)*fin_*4; xx=np.interp(t,range(5),X_); hh=np.interp(t,range(5),H_); pp=1640+(xx/100)**2*66; e_=q_(sg*xx,hh,pp+R.normal(0,.6)); a=float(st(t,0,1.)); g.append((p+Nq[i]*(.010*min(1,t)-.001))*(1-a)+e_*a)
            for _ in range(2): g=[g[0]]+[(g[k-1]+2*g[k]+g[k+1])/4 for k in range(1,n-1)]+[g[-1]]
            G_+=touffe(g,R,m,.0026,r*.95,serre=.35,long_=(.6,1.04),folie=.0008)
        O.append(brins(A,'moustache',G_,mat))
    if tresse:   # la tresse du menton, serrée dans deux bagues de fer
        y=lambda h:Lb(h); L=[(0,425,1640),(0,470,1628),(1,520,1623),(3,545,1627),(3,590,1618),(2,630,1621),(2,650,1622)]; pt=[q_(a,y(b),c-4) for a,b,c in L]; C_=lisse_(pt,60); N=np.tile(P3(0,-1,.12),(60,1)); O+=natte(A,'tresse',C_,N,lambda t:s*np.interp(t,[0,.25,.45,.56,.72,.92,1.],[34,31,22,20,26,19,18]),mat,pas=4.2,dens=.8,fous=.10,graine=9)
        for h,ry in((542,21.5),(646,19.5)): p=q_(2,y(h),np.interp(h,[542,646],[1626,1621])-4); O+=bague(A,X,p,q_(2,y(h-10),1622)-q_(2,y(h+10),1622),ry*s,14*s)
        G_=[]
        for _ in range(60 if FIN else 14):
            a=R.uniform(0,2*pi); b=math.sqrt(R.random()); fin=R.uniform(700,748); g=[q_(2+b*cos(a)*np.interp(t,[0,.3,1],[13,24,15+6*b]),y(655+(fin-655)*t),1618+b*math.sin(a)*np.interp(t,[0,.3,1],[13,24,12])) for t in np.linspace(0,1,12)]; G_+=touffe(g,R,16 if FIN else 6,.0020,r,serre=.2,folie=.0010,long_=(.6,1.05))
        O.append(brins(A,'pinceau',G_,mat))
    return O
def _pt(P,q,R): b=R.dirichlet(np.ones(len(q))); return (P[list(q)]*b[:,None]).sum(0)
# ---- les trois chevelures
def tetes(A,X,mat,court=False):
    nom=A['vis']['nom']; bv=_peau_bvh(A); s=_ech(A); O=[]; den=lambda a,b:int(a*DENSE) if FIN else b
    if nom=='nor-guerrier':   # les tempes rasées ; trois nattes du front à la nuque, réunies en une seule que tiennent deux liens de cuir
        c=(210,1870); mil=ligne(A,bv,[(1696,92,0),(1712,68,0),(1750,46,0),(1800,31,0),(1860,24,0),(1920,28,0),(1980,46,0),(2026,78,0),(2056,125,0),(2072,180,0),(2078,235,0),(2074,275,0)],1,.0060,centre=c); cot=[ligne(A,bv,[(1712,88,112),(1735,72),(1780,63),(1835,60),(1890,62),(1940,76),(1985,102),(2022,138),(2048,180),(2064,222,38),(2074,268,14)],k,.0055,centre=c) for k in(1,-1)]
        O+=natte(A,'natte',*mil,lambda u:s*np.interp(u,[0,.12,.6,1],[20,29,31,30]),mat,graine=1); [O.extend(natte(A,'natte',*q,lambda u:s*np.interp(u,[0,.12,.6,1],[16,25,28,26]),mat,graine=2+i,phase=1.+i)) for i,q in enumerate(cot)]
        zone=lambda f_,q_,dx,p:_dedans(q_,((1680,118),(1700,90),(1760,84),(1830,81),(1900,84),(1950,98),(2000,128),(2040,175),(2060,225),(2068,290),(2200,290),(2200,-90),(1600,-90)))&((f_[:,1]<np.interp(dx,[0,15,40,80,112,135],[102,94,82,86,94,100]))|(q_[:,0]>1760)); O+=rang(A,bv,mat,[mil[0],cot[0][0],cot[1][0]],zone,den(9000,900),haut=.0065)
        t,P=queue(A,bv,mat,'queue',[(0,262,2086),(0,300,2086),(0,360,2080),(0,430,2084),(0,490,2100),(0,560,2120),(0,600,2130)],lambda u:s*np.interp(u,[0,.10,.25,.45,.62,.85,1],[34,30,38,30,34,26,8]),graine=7,fous=.08); O+=t
        for h,r_,to in((302,30,4),(430,29,5)): i=int(np.argmin(np.abs(P[:,2]-_lieu(A)(0,h,2080)[2]))); O+=cordon(A,X,P[i],P[min(i+2,49)]-P[max(i-2,0)],r_*s,to,mat=getattr(X,'lien',None),graine=h)
    elif nom=='nor-archere':   # trois nattes plaquées de chaque côté, qui se rejoignent en une grosse natte dans le dos
        c=(230,1890); K=[]
        for k in(1,-1):
            for i,(L,r0,r1) in enumerate((([(1722,104,38),(1755,84,60),(1795,64,72),(1840,50),(1890,46),(1940,50),(1985,64),(2025,88),(2058,122),(2082,165),(2096,215,40),(2102,265,26),(2094,318,14)],13,23),([(1750,120),(1800,114),(1850,111),(1890,114),(1930,124),(1970,138),(2008,158),(2040,190),(2062,230),(2078,275,52),(2084,322,26)],10,19),([(1812,201),(1860,201),(1900,203),(1945,212),(1990,226),(2025,246),(2050,274),(2064,308,62),(2072,345,36)],9,17))): q=ligne(A,bv,L,k,.0035,centre=c); K.append(q[0]); O+=natte(A,'natte',*q,lambda u,r0=r0,r1=r1:s*np.interp(u,[0,.15,.6,1],[r0*.6,r0,(r0+r1)/2,r1]),mat,pas=4.4,dens=.75,graine=i*2+(k>0),phase=i+k)
        mil=ligne(A,bv,[(1690,106,0),(1716,70,0),(1775,36,0),(1870,20,0),(1970,34,0),(2050,85,0),(2100,165,0),(2110,255,0),(2094,320,0)],1,.004,centre=c)[0]
        zone=lambda f_,q_,dx,p:_dedans(q_,((1680,128),(1735,118),(1775,150),(1800,190),(1830,250),(1870,285),(1905,262),(1945,248),(1985,280),(1992,340),(2000,400),(2020,440),(2200,440),(2200,-90),(1600,-90)))&((f_[:,1]<np.interp(dx,[0,60,100,125,145,155],[119,121,136,172,225,300]))|(q_[:,0]>1800)); O+=rang(A,bv,mat,K+[mil],zone,den(12000,1100),haut=.0030)
        O+=queue(A,bv,mat,'queue',[(0,300,2106),(0,360,2096),(0,430,2084),(0,500,2082),(0,580,2090),(0,680,2110),(0,800,2125),(0,900,2125)] if not court else [(0,300,2106),(0,360,2096),(0,430,2084),(0,500,2082),(0,580,2090),(0,640,2100)],lambda u:s*np.interp(u,[0,.10,.25,.7,.92,1],[26,36,41,34,24,10]),recul=.010,graine=11)[0]
    else:   # la voyante : de lourdes mèches d'argent ramenées en arrière, deux longues nattes dans le dos, des mèches folles aux tempes
        c=(230,1850); K=[]
        for k in(1,-1):
            for i,(L,r0,r1) in enumerate((([(1722,52,48),(1770,34,64),(1820,36),(1870,50),(1915,68),(1960,92),(2000,122),(2040,160),(2070,205),(2086,255,70),(2084,310,74)],17,25),([(1840,166),(1890,160),(1940,148),(1990,152),(2030,170),(2062,202),(2080,245,94),(2078,300,96)],16,23),([(1905,258),(1955,262),(2000,262),(2040,276),(2062,305,112),(2060,345,110)],15,21))): q=ligne(A,bv,L,k,.0060,centre=c); K.append(q[0]); O+=natte(A,'natte',*q,lambda u,r0=r0,r1=r1:s*np.interp(u,[0,.15,.6,1],[r0*.6,r0,(r0+r1)/2,r1]),mat,pas=5.2,dens=.8,graine=i*2+(k>0),phase=i+k,fous=.10)
        mil=ligne(A,bv,[(1644,94,0),(1680,50,0),(1750,18,0),(1850,5,0),(1960,20,0),(2042,72,0),(2084,155,0),(2090,255,0),(2075,320,0)],1,.006,centre=c)[0]
        zone=lambda f_,q_,dx,p:_dedans(q_,((1630,104),(1690,96),(1730,150),(1770,220),(1810,275),(1850,300),(1885,268),(1920,255),(1955,280),(1965,340),(1960,400),(1985,460),(2200,460),(2200,-90),(1560,-90)))&((f_[:,1]<np.interp(dx,[0,60,100,130,148,160],[82,90,116,162,225,320]))|(q_[:,0]>1770)); O+=rang(A,bv,mat,K+[mil],zone,den(13000,1200),haut=.0085,avance=2.2)
        for k in(1,-1): O+=queue(A,bv,mat,'queue',[(k*78,300,2084),(k*112,360,2066),(k*140,430,2046),(k*156,510,2042),(k*162,600,2062),(k*160,700,2082),(k*150,840,2100),(k*140,940,2100)] if not court else [(k*78,300,2084),(k*112,360,2066),(k*140,430,2046),(k*156,510,2042),(k*162,600,2062)],lambda u:s*np.interp(u,[0,.10,.25,.7,.92,1],[28,40,48,40,26,10]),recul=.010,graine=11+k,fous=.12,pas=4.8)[0]
        R=np.random.default_rng(5); q_=_lieu(A); L=[]   # les mèches folles
        for k in(1,-1):
            for _ in range(9 if FIN else 5):
                x0,z0=R.uniform(1700,1790),0; z0=np.interp(x0,[1700,1790],[125,235]); e=R.uniform(-1,1); fin=R.uniform(360,600); g=[]
                for t in np.linspace(0,1,14): z=z0+(fin-z0)*t; w=q_(k*np.interp(t,[0,.25,1],[150,178+8*e,172+22*e]),z,np.interp(t,[0,.4,1],[x0,x0*.35+1182+14*e,1838+26*e])); g.append(w+P3(.003*math.sin(t*9+e*5),.003*math.cos(t*7+e*3),0))
                h=bv.ray_cast(V((k*.5,g[0][1],g[0][2])),V((-k,0,0))); g[0]=np.array(h[0]) if h[0] is not None else g[0]; L+=touffe(g,R,9 if FIN else 3,.0016,.00034 if FIN else .0011,serre=.3,folie=.0014,fous=.2)
        O.append(brins(A,'folles',L,mat))
    return O
COULEUR={'nor-guerrier':('roux',ROUX),'nor-archere':('blond',BLOND),'nor-voyante':('argent',ARGENT)}
def chevelure(A,X,mat=None,**k):
    nom=A['vis']['nom']; mat=mat or poil_(*COULEUR[nom]); return tetes(A,X,mat,**{a:b for a,b in k.items() if a=='court'})+(barbe(A,X,mat,**{a:b for a,b in k.items() if a!='court'}) if nom=='nor-guerrier' else [])
