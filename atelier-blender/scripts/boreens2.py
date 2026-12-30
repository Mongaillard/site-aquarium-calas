# boreens2.py : la suite de l'armée des Nordiques : le lancier au manteau frangé, l'archère des neiges, la voyante.
from boreens import *; from boreens import _brode,_joint,_devant,_tour; from visages import touffe,brins,_facettes,_dedans,_peau_bvh; from cavaliers import carquois_; from mages import manches_larges; from soleil import drape
# ---- les étoffes à lisières : l'attribut « lez » porte (place le long du bord d'en bas, distance à ce bord, distance au bord de côté)
def lez_(o,Q): o.data.attributes.new('lez','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.asarray(Q,'f4').ravel()); return o
def lisieres(m,l=.066,cote=.058,marge=.012,f='nor-galon'):
    """les entrelacs tissés le long des bords de l'étoffe"""
    t=m.node_tree; p=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED'); a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='lez'; s=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,a.outputs['Vector'],s.inputs[0]); x,b,c=s.outputs
    for u,d,w in((x,b,l),(b,c,cote)):
        if not w: continue
        v=mth(t,'DIVIDE',mth(t,'SUBTRACT',d,marge),w); de=mth(t,'MULTIPLY',mth(t,'GREATER_THAN',v,0.),mth(t,'LESS_THAN',v,1.)); de=mth(t,'MULTIPLY',de,mth(t,'GREATER_THAN',b,marge+l if d is c else marge)); _brode(t,p,uv_(t,mth(t,'DIVIDE',u,w*5.33),v),de,f)
    return m
def laine_epaisse(nom,c=BLEU_N,**k):
    """la grosse laine foulée du camp, bordée d'entrelacs"""
    return lisieres(feutre_(etoffe(nom,c,1.35,ombre=(.28,.30,.42),ech=11,rug=.96)),**k)
def franges(o,bord,mat,long=.055,n=None,r=.0022,graine=2,R_=None):
    """des franges au bord d'une étoffe (bord : les points de sa lisière) ; elles la suivent quand elle tombe"""
    B=np.array(bord,float); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(B,axis=0),axis=1))]; n=n or int(l[-1]/(.0065 if FIN else .016)); r=r if FIN else r*2.1; R=np.random.default_rng(graine); vs=[];fs=[]; K,M_=4,5
    for i in range(n):
        s=(i+R.uniform(.2,.8))/n*l[-1]; p=np.array([np.interp(s,l,B[:,k]) for k in range(3)]); L_=long*R.uniform(.65,1.2); d=P3(R.normal(0,.12),R.normal(0,.12),-1.); w=R.normal(0,.006,3); b=len(vs)
        for j in range(M_): t=j/(M_-1); c=p+P3(0,0,.004)+d*L_*t+w*sin(t*3); rr=r*(1.15-.55*t); vs+=[tuple(c+P3(cos(2*pi*q/K)*rr,sin(2*pi*q/K)*rr,0)) for q in range(K)]
        fs+=[(b+j*K+q,b+j*K+(q+1)%K,b+(j+1)*K+(q+1)%K,b+(j+1)*K+q) for j in range(M_-1) for q in range(K)]
    f=objet('frange',vs,fs,mat); f['brin'],f['tour']=K*M_,K; me=o.data; Q=np.array([v.co for v in me.vertices]); from scipy.spatial import cKDTree; _,ix=cKDTree(Q).query(np.array(vs)); G={}
    for i,x in enumerate(ix):
        for g in me.vertices[int(x)].groups: G.setdefault(o.vertex_groups[g.group].name,{}).setdefault(round(g.weight,2),[]).append(i)
    return f,G
def frange_n(A,X,o,bord,mat=None,**k):
    f,G=franges(o,bord,mat or X.laine,**k); t_=(f['brin'],f['tour']); f=lie(f,A['arm'],'spine_03'); f['brin'],f['tour']=t_; f['sur']=o.name; f.vertex_groups.clear()
    for b,d in G.items(): vg=f.vertex_groups.new(name=b); [vg.add(l,w,'REPLACE') for w,l in d.items() if w>0]
    return f
def cape_n(A,X,mat,haut=1.405,bas=.36,l0=.262,l1=.43,y0=.112,y1=.265,frange=True):
    """le long manteau de laine : lisières d'entrelacs sur trois côtés, franges en bas"""
    haut+=A['dz']; l0*=A['kx']; l1*=A['kx']
    n,m=18,21; g=[]; Z=[]
    for i in range(n+1):
        s=i/n; w=l0+(l1-l0)*s**.8; z=haut-(haut-bas)*s; q=[]
        for j in range(m): u=2*j/(m-1)-1; q.append((u*w,y0+(y1-y0)*s**.6-.110*(abs(u)**2.2)*(1-.40*s)+.022*(.3+s)*sin(u*11+s*1.2),z-.030*(1-s)*abs(u)**2-.010*s*cos(u*9))); Z.append((u*w+5,(haut-bas)*(1-s),(1-abs(u))*w))
        g.append(q)
    po=lambda q:{'spine_03':1-float(st(haut-q[2],.10,.42)),'spine_01':float(st(haut-q[2],.10,.42))*(1-.55*float(st(haut-q[2],.36,.60))),'pelvis':.55*float(st(haut-q[2],.10,.42))*float(st(haut-q[2],.36,.60))}
    o=lez_(drape(A,'grandcape',g,mat,po,.009),Z); return [o]+([frange_n(A,X,o,g[-1])] if frange else [])
def mantelet_n(A,X,mat,bas=1.150,noeud=(.020,1.445),pentes=((-.90,-.42),(.62,-.80)),d=.040,larg=.345):
    """le pan jeté sur les épaules, ouvert devant sous la broche ; ses bords sont tissés d'entrelacs"""
    dz=A['dz']; bas+=dz; noeud=(noeud[0],noeud[1]+dz); larg*=A['kx']
    nx,nz_=noeud; C=[((0,0,bas),(0,-.20,1)),((0,0,1.520+dz),(0,-.50,-1))]+[((k*larg,0,1.36+dz),(-k,0,.55)) for k in(1,-1)]; E=[]
    for (dx,dz),s in zip(pentes,(-1,1)):
        n=P3(-dz*np.sign(dx),0,abs(dx)); n=n/np.linalg.norm(n); n=n if n[2]>0 else -n; E.append((P3(nx,0,nz_),n,s)); C.append(((nx,0,nz_),tuple(n),(lambda s:lambda q:(q.y<.0)and((q.x-nx)*s>=-.002))(s)))
    o=peau(A,'manteau',lambda C_,D:(tors_(D)+D['upperarm_l']+D['upperarm_r']>.4)&(C_[:,2]>1.08+dz)&(D['head']<.2),mat,lambda Q:d+.018*st(np.abs(Q[:,0]),.10,.22)+.012*np.sin(np.arctan2(Q[:,0],-Q[:,1])*13)*st(1.42+dz-Q[:,2],0,.16),1,.008,C,lisse=4,groupes=('helper-tights',)); Q=np.array([v.co for v in o.data.vertices]); a=np.arctan2(Q[:,0],-Q[:,1]); lo=np.full(len(Q),9.)
    for p,n,s in E: k=(Q[:,1]<.02)&((Q[:,0]-nx)*s>=-.01); lo[k]=np.minimum(lo[k],((Q-p)@n)[k])
    le=np.where(lo<8,np.linalg.norm((Q-E[0][0])*[1,0,1],axis=1),0); db=(Q-np.array([0,0,bas]))@nzv(P3(0,-.20,1)); db=np.minimum(db,9); lez_(o,np.stack([a*.24+5,np.where(lo<.08,le+.2,db),lo],1)); return o
def houppelande(A,X,B,mat,bas=.055,ec=.020,ouvre=(.078,.100,.205),evase=.115,frange=True):
    """le grand manteau ouvert : ses deux bords descendent des épaules au sol, par-dessus la ceinture ; il tourne sous les bras et se ferme derrière"""
    ep,zc=A['mes']['ep'],A['mes']['zc']; b_=bas_(A); O=[]; n,m=30,22; Z=np.linspace(ep+.050,bas,n); cy=.012
    x0=np.interp(-Z,[-(ep+.05),-zc,-bas],ouvre); am=np.radians(np.interp(Z,[ep-.300,ep-.170],[178,58])); R_=np.array([[autour_(B,a-pi/2,z,(0,cy)) for a in np.radians(np.linspace(0,180,37))] for z in Z])
    def poids(q): k=float(st(q[2],zc-.05,zc+.20)); t=float(st(q[2],ep-.14,ep)); r={b:x*(1-k) for b,x in b_(np.array(q)).items()}; r['spine_03']=r.get('spine_03',0)+k*t; r['spine_02']=r.get('spine_02',0)+k*(1-t); return r
    for s in(1,-1):
        G=np.zeros((n,m,3))
        for i,z in enumerate(Z):
            f=np.arcsin(min(.95,x0[i]/max(.10,float(np.interp(20,np.linspace(0,180,37),R_[i]))+ec)))
            for j in range(m):
                a=f+(am[i]-f)*(j/(m-1))**(.85 if z>ep-.2 else 1.); q=float(np.interp(np.degrees(a),np.linspace(0,180,37),R_[i])); q=max(q,.10)+ec; G[i,j]=(a,q,z)
        G[:,:,1]=np.maximum.accumulate(np.where(G[:,:,2]<zc+.03,G[:,:,1],0),0)*(G[:,:,2]<zc+.03)+G[:,:,1]*(G[:,:,2]>=zc+.03)
        for _ in range(3): G[1:-1,:,1]=(G[:-2,:,1]+2*G[1:-1,:,1]+G[2:,:,1])/4; G[:,1:-1,1]=(G[:,:-2,1]+2*G[:,1:-1,1]+G[:,2:,1])/4
        t=np.clip((zc+.02-Z)/(zc+.02-bas),0,1)[:,None]; r_=G[:,:,1]+evase*t**1.1+.026*t**.7*np.sin(G[:,:,0]*9+s)*st(np.arange(m),1,5); a=G[:,:,0]; g=np.stack([s*r_*np.sin(a),cy-r_*np.cos(a),G[:,:,2]],-1); lg=np.concatenate([np.zeros((n,1)),np.cumsum(np.linalg.norm(np.diff(g,axis=1),axis=2),1)],1)
        o=drape(A,'houppelande',[[tuple(p) for p in l] for l in (g if s>0 else g)],mat,poids,.008); lez_(o,np.stack([np.where(lg<.12,g[:,:,2]*1.,s*lg)+5,g[:,:,2]-bas,lg],-1).reshape(-1,3)); O.append(o)
        if frange: O.append(frange_n(A,X,o,g[-1],long=.034,graine=4+s))
    return O
def longs(A,X,mat,nom='meches',long=.30,front=78,zone=None,n=None,part=.0,ecart=.009,monte=.004,graine=5,fin_=-24,onde=.006,dehors=.0,vers_av=0.,peigne=False,boucle=1.):
    """des cheveux longs et libres : ils partent de la racine, suivent le crâne vers l'arrière, passent derrière l'oreille et tombent ; peigne : tirés du front vers la nuque par le plus court chemin, les oreilles dégagées"""
    P,v,F,C,Q,Nq,Pq,Wq,ar=_facettes(A); bv=_peau_bvh(A); q=mesures_tete(A); c=np.array([0,q['cy'],q['yeux']+.030]); R=np.random.default_rng(graine); U=Pq-c; az=np.degrees(np.arctan2(U[:,0],-U[:,1])); el=np.degrees(np.arctan2(U[:,2],np.hypot(U[:,0],U[:,1]))); hd=np.array([A['W'][list(f)][:,A['N'].index('head')].mean() for f in F])>.8
    zone=zone or (lambda a,e:e>np.interp(np.abs(a),[0,30,60,80,100,180],[34,33,22,4,-12,-28])); ok=np.nonzero(zone(az,el)&hd)[0]; n=n or (520 if FIN else 130); AZ=np.linspace(-180,180,49); EL=np.linspace(-30,90,17); G_=np.zeros((49,17)); d_=lambda a,e:np.array([sin(rad(a))*cos(rad(e)),-cos(rad(a))*cos(rad(e)),sin(rad(e))])
    for i,a in enumerate(AZ):
        for j,e in enumerate(EL): u=d_(a,max(e,-6)); h=bv.ray_cast(V(tuple(c+u*.4)),V(tuple(-u))); G_[i,j]=np.linalg.norm(np.array(h[0])-c) if h[0] is not None else .11
    from scipy.interpolate import RegularGridInterpolator as RG; ray=RG((AZ,EL),G_,bounds_error=False,fill_value=None); B=[]; k_=16
    for i in R.choice(ok,n,p=ar[ok]/ar[ok].sum()):
        p=(P[list(F[i])]*R.dirichlet(np.ones(len(F[i])))[:,None]).sum(0); u=p-c; a0=np.degrees(np.arctan2(u[0],-u[1])); e0=np.degrees(np.arctan2(u[2],np.hypot(u[0],u[1]))); s=1. if u[0]>part else -1.; a0=a0 if a0*s>=0 else a0; a1=s*min(178,max(abs(a0)+8,front+R.normal(0,6)+(abs(a0)-front>0)*0)); L_=long*R.uniform(.72,1.08); g=[]; f1,f2=R.uniform(0,6.3,2); arc=rad(abs(e0-fin_)+abs(a1-a0)*.55)*.105; ha=monte*R.uniform(.5,1.6)
        if peigne: a1=s*(float(np.interp(abs(a0),[0,40,85,130,180],[172,160,146,158,178]))+R.normal(0,4)); u0,u1=d_(a0,e0),d_(a1,fin_); om=float(np.arccos(np.clip(u0@u1,-1,1))); arc=om*.110
        for t in np.linspace(0,1,k_):
            z=t*(arc+L_); w=min(1,z/max(arc,1e-4)); ws=w*w*(3-2*w); a=a0+(a1-a0)*min(1,w*1.25)**.8; e=e0+(fin_-e0)*(w**1.25); 
            if peigne: q_=(u0*sin((1-w)*om)+u1*sin(w*om))/max(sin(om),1e-4); a,e=np.degrees(np.arctan2(q_[0],-q_[1])),np.degrees(np.arctan2(q_[2],np.hypot(q_[0],q_[1])))
            r=float(ray((a,np.clip(e,-30,90))))+ha*min(1,w*4)+.007*ws; b=c+d_(a,e)*r; tb=max(0,z-arc)/max(L_,1e-6)
            if tb>0: b=c+d_(a1,fin_)*(float(ray((a1,fin_)))+ha+.007); h_=np.array([sin(rad(a1)),-cos(rad(a1)),0]); b=b+P3(0,0,-1)*(tb*L_)+h_*(dehors*min(1,tb*2.2))+P3(0,-vers_av*tb,0)
            b=b+P3(sin(f1+t*7*boucle)*onde*t,cos(f2+t*6*boucle)*onde*t,0); g.append(b)
        g[0]=p-nzv(u)*.002; g=[g[0]]+[(g[j-1]+2*g[j]+g[j+1])/4 for j in range(1,k_-1)]+[g[-1]]; B+=touffe(g,R,24 if FIN else 6,ecart*.35,.00040 if FIN else .0016,serre=.35,folie=.0014,fous=.10)
    return brins(A,nom,B,mat)
# ---- le lancier du fjord : casque à lunettes, grand manteau bleu, longue pique
def casque_n(A,X):
    """le casque à lunettes : une coiffe de fer nervurée, deux orbites cerclées, un nez de métal"""
    q=mesures_tete(A); Rx,Ry,cy=q['x']+.013,q['ry']+.015,q['cy']; zr=q['yeux']+.034; h=q['zt']-zr+.046; T0=M.Translation((0,cy,zr)); y_=q['yeux']-zr-.002; xe=abs(np.array(A['P'][A['I']['helper-l-eye']]).mean(0)[0]); R_=lambda a,z,e=0.:((Rx*1.05+e)*sin(a),-(Ry*1.05+e)*cos(a),z)
    cs=[revolution('timbre',[(1.03,-.004),(1.0,.030),(.985,h*.30),(.915,h*.55),(.77,h*.78),(.50,h*.94),(.20,h*1.025),(.001,h*1.05)],X.ferg,48,(Rx,Ry)),revolution('bandeau',[(1.045,-.014),(1.070,-.010),(1.070,.024),(1.035,.028)],X.fer,48,(Rx,Ry)),tube('filet',[R_(a,.030,.004) for a in np.linspace(0,2*pi,49)[:-1]],.0040,X.acier,ferme=True,res=2),tube('filet',[R_(a,-.014,.004) for a in np.linspace(0,2*pi,49)[:-1]],.0040,X.acier,ferme=True,res=2)]
    dome=lambda a,b,e=.004:((Rx+e)*cos(b)*sin(a),-(Ry+e)*cos(b)*cos(a),.026+(h*1.03-.020+e)*sin(b))
    for a,w in((0,.020),(pi/2,.014)): N_=17; g=[]; [g.append([tuple(np.array(dome(a,b,.0055 if abs(s)<1 else .001))+np.array([cos(a)*s*w,sin(a)*s*w,0])) for s in(-1,-.9,0,.9,1)]) for b in np.linspace(0,pi,N_)]; cs.append(grille('nervure',g,X.fer,False))
    cs+=[boule_('rivet',tuple(np.array(dome(a+s*.13,b,.004))),.0050,X.fil,(1,1,1),2) for a in(0,pi/2,pi,-pi/2) for s in(-1,1) for b in np.linspace(.12,1.15,5)]+[boule_('rivet',R_(a,.007,.010),.0052,X.fil,(1,1,1),2) for a in np.linspace(0,2*pi,21)[:-1]]
    ax=xe/(Rx*1.05); rx,rz=.0285,.0185; f=lambda a,z:min((((a-s*ax)*Rx/rx)**2+((z-y_)/rz)**2)**.5 for s in(-1,1)); g=[]; NA,NZ=73,25   # le masque : une tôle courbe percée de deux orbites
    A_=np.linspace(-.66,.66,NA); Z_=np.linspace(-.066,.0,NZ); vs=[];fs=[]
    bas=lambda a:min(y_-rz*1.62*max(0,1-((a-s*ax)*Rx/(rx*1.50))**2)**.5 if abs((a-s*ax)*Rx)<rx*1.50 else 0. for s in(-1,1)); nez=lambda a:-.078*max(0,1-(abs(a)*Rx/.0135))**.45 if abs(a)*Rx<.0135 else 0.
    for a in A_:
        lo=min(bas(a),nez(a),-.010)
        for t in np.linspace(0,1,NZ): z=-.006+(lo+.006)*t; vs.append(R_(a,z,.006+.010*max(0,1-abs(a)*Rx/.016)*(1 if z<0 else 0)))
    for i in range(NA-1):
        for j in range(NZ-1):
            am=(A_[i]+A_[i+1])/2; zm=np.mean([vs[i*NZ+j][2],vs[(i+1)*NZ+j+1][2]])
            if f(am,zm)>1.: fs.append((i*NZ+j,i*NZ+j+1,(i+1)*NZ+j+1,(i+1)*NZ+j))
    ms=objet('masque',vs,fs,X.fer); e=ms.modifiers.new('e','SOLIDIFY'); e.thickness=.004; e.offset=0; cs.append(maille(ms)); el=lambda s,k:[R_(s*ax+cos(b)*rx*k/Rx,y_+sin(b)*rz*k*(1.08 if k>1.2 else 1),.0085) for b in np.linspace(0,2*pi,33)[:-1]]
    for s in(-1,1): cs+=[tube('orbite',el(s,1.02),.0040,X.acier,ferme=True,res=2),tube('orbite2',[R_(a,min(bas(a),-.012),.007) for a in np.linspace(s*ax-1.45*rx/Rx,s*ax+1.45*rx/Rx,21)],.0036,X.acier,res=2)]
    cs.append(tube('nez',[R_(0,z,.0175) for z in np.linspace(.0,-.076,7)],lambda u:.0050+.0030*u,X.acier,res=2)); cq=_joint('casque',cs); cq.data.transform(T0); return [lie(cq,A['arm'],'head')]
def lance_n(X,l=2.16):
    """la pique du fjord : hampe de frêne, douille gravée, long fer à arête"""
    c=[(.010,l-.40),(.016,l-.365),(.046,l-.325),(.050,l-.285),(.036,l-.17),(.016,l-.06),(0,l)]; f=c+[(-x,z) for x,z in c[-2::-1]]; ar=[(0,s*.011,z) for s in(-1,1) for z in(l-.375,l-.285,l-.06)]; n=len(f); O=[lame('fer',f,.010,X.fil,.30),tube('arete',[(0,0,l-.42),(0,0,l-.30),(0,0,l-.04)],lambda u:.0115*(1-.85*u),X.acier,res=2)]
    O+=[tube('hampe',[(.004*sin(z*4),0,z) for z in np.linspace(.08,l-.44,14)],.0158,X.manche_h,res=3),revolution('talon',[(.001,0),(.010,.03),(.018,.08),(.0195,.13),(.016,.14)],X.fer,14),revolution('douille',[(.018,l-.60),(.0225,l-.595),(.0215,l-.50),(.017,l-.43),(.013,l-.39)],X.acier,18)]+[revolution('bague',[(.017,z-.012),(.0245,z-.008),(.0245,z+.008),(.017,z+.012)],X.fil,18) for z in(l-.585,l-.50,l-.44)]
    O+=[tube('lien',[(cos(a)*.0195,sin(a)*.0195,l-.70+a*.0021) for a in np.linspace(0,2*pi*7,90)],.0034,X.cuirn,res=1),tube('poignee',[(.004*sin(z*4),0,z) for z in np.linspace(.88,1.20,40)],lambda u:.0182+.0010*sin(u*140),X.cuirn,res=2)]; return _joint('lance',O)
def galon_pend(A,X,B,bas,w=.030,x0=.09,zh=None,mat=None,ec=.022):
    """une longue bande d'entrelacs qui pend de la ceinture"""
    o=pan_brode(A,X,B,bas,mat or X.laine_g,w,x0=x0,ec=ec,evase=.05,zh=zh); zh=zh or A['mes']['zc']; o.data.attributes.remove(o.data.attributes['bro']); n,m=9,22; return bro_(o,[((zh-bas)*i/(m-1)/(w*2*5.0),-.10+1.20*j/(n-1)) for i in range(m) for j in range(n)])
def dague_n(A,X,x=.13,z=-.03):
    zc=A['mes']['zc']; o=_joint('dague',[revolution('gaine',[(.001,-.215),(.010,-.205),(.017,-.16),(.020,.0),(.014,.004)],X.cuirn,12,(1,.6)),revolution('bout',[(.001,-.222),(.013,-.208),(.0195,-.165),(.017,-.160)],X.acier,12,(1,.62)),boite('garde',-.026,.026,-.010,.010,.0,.012,X.acier,.004),tube('fusee',[(0,0,.010),(0,0,.095)],lambda u:.0115+.0012*sin(u*50),X.cornen,res=2),boule_('pommeau',(0,0,.104),.0165,X.acier,(1,.7,.8),2)]); return o,(x,z)
def au_flanc(A,o,B,x,z,os_='pelvis',penche=0.,ec=.020,k=1.):
    y=devant_(B,x,z); return lie(poser(o,M.Translation((x,y-ec,z))@M.Rotation(rad(penche),4,'Y')@M.Scale(k,4)),A['arm'],os_)
def lancier_nor(X):
    matieres_boreens(X); X.gris_l=feutre_(etoffe('gris_l',(.098,.086,.076),1.2,ombre=(.35,.35,.40),ech=12,rug=.95)); X.laine_m=laine_epaisse('laine_m'); X.laine_mt=laine_epaisse('laine_mt',l=0.,cote=.050); X.laine_g=borde_uv(feutre_(etoffe('laine_g',BLEU_N,1.,ombre=(.28,.30,.42),ech=9))); borde(X.gris_l,.560,.640,3); X.equipe+=[X.laine_m,X.laine_mt,X.laine_g]; chat=poil_('chatain',(.085,.046,.022))
    A=corps_nor(X,.92,.48,'nor-guerrier'); zc=A['mes']['zc']; O=peau_s(A,X,True)+braies_n(A,X)+molletieres(A,X,n=0); s=X.laine; X.laine=X.gris_l; T=tunique_n(A,X,X.gris_l,bas=.545); X.laine=s; O+=T; B=appui([T[0]])
    O+=[peau(A,'gilet',lambda C,D:(tors_(D)>.45)&(C[:,2]>.96+A['dz']),X.cuirn,.026,1,.008,[((k*.165,0,1.35),(-k,0,.10)) for k in(1,-1)]+[((0,0,1.500),(0,-.42,-1)),((0,0,zc-.02),(0,0,1))],lisse=2,groupes=('helper-tights',))]+baudrier_n(A,X,.040)+ceinture_n(A,X,B,angles=(-112,),long_=.26)+besace_n(A,X)+brassards_n(A,X,poil=None,k0=.42)
    O.append(galon_pend(A,X,B,.450,.031,.120)); d_,(x,z)=dague_n(A,X); O.append(au_flanc(A,d_,B,.185,zc-.055,ec=.040,penche=-6)); m=mantelet_n(A,X,X.laine_mt); O+=[m]+cape_n(A,X,X.laine_m); bv=appui([m]); O.append(fibule(A,X,(.020,min(devant_(bv,x,1.455+A['dz'],0.) for x in(-.05,.07))-.026,1.446+A['dz']),(.03,-1,.34),.046))
    O+=casque_n(A,X)+visage(A,X)+BP.barbe(A,X,chat,.42,tresse=False)+[longs(A,X,chat,long=.15,zone=lambda a,e:(e<16)&(np.abs(a)>72)&(e>-30),n=240 if FIN else 80,front=88,fin_=-26,dehors=.020)]; A['outils']={'lance':lance_n(X)}; A['O']=O; return A
# ---- l'archère des neiges : cuirasse de cuir à lames, manteau de fourrure blanche, corne au côté, arc à double courbure gravé
def lames_cuir(A,X,z0=1.055,z1=1.330,n=6,d=.017):
    """le corselet de lames de cuir, bouclé devant"""
    dz=A['dz']; kx=A['kx']; z0+=dz; z1+=dz
    O=[peau(A,'cotte',lambda C,D:(tors_(D)>.45)&(C[:,2]>.98+dz),X.cuirn,d,1,.007,[((k*.160*kx,0,1.35+dz),(-k,0,.14)) for k in(1,-1)]+[((0,0,1.445+dz),(0,-.62,-1)),((0,0,1.03+dz),(0,0,1))],lisse=2,groupes=('helper-tights',))]; h=(z1-z0)/n
    for i in range(n): z=z0+h*(i+.5); O.append(bande(A,'lame-cuir',(0,0,z),(0,.10,1),h*1.16,X.cuir if i%2 else X.cuir2,d+.008+.003*(n-i)/n,lambda C,D:(tors_(D)>.5)&(np.abs(C[:,0])<.20),epais=.008,lisse=2))
    bv=appui([o for o in O if o.name.startswith('lame-cuir')])
    for i in range(n): z=z0+h*(i+.5); y=devant_(bv,0,z); b=_joint('boucle',[tube('b',[(cos(a)*(.021 if i%2 else .017),0,sin(a)*.015) for a in np.linspace(0,2*pi,17)[:-1]],.0036,X.acier,ferme=True,res=2),tube('ardillon',[(-.019,-.002,0),(.018,-.004,0)],.0026,X.fil,res=1),boite('patte',-.050,-.012,-.001,.004,-.0095,.0095,X.cuirn,.003)]); b.data.transform(M.Translation((0,y-.006,z))); O.append(lie(b,A['arm'],'spine_02' if z<1.22+dz else 'spine_03'))
    return O
def corne_n(A,X,B,x=-.165):
    """la corne à boire, cerclée d'argent et d'un anneau bleu"""
    zc=A['mes']['zc']; p=[(-.012*0,0,.0),(-.006,0,-.055),(-.024,0,-.110),(-.060,0,-.155),(-.104,0,-.172)]; o=_joint('corne',[tube('corne',p,lambda u:.031*(1-u)**.75+.0035,X.cornen,res=4),revolution('col',[(.030,-.012),(.036,-.008),(.036,.010),(.032,.016),(.026,.016)],X.acier,20),revolution('email',[(.0305,-.040),(.0340,-.036),(.0345,-.014),(.031,-.012)],X.laine,20),revolution('filet',[(.029,-.048),(.0335,-.045),(.0335,-.038),(.030,-.036)],X.fil,20),revolution('bouchon',[(.027,.014),(.020,.026),(.001,.030)],X.cuirn,16),tube('attache',[(.0,.0,.026),(0,.006,.075)],.006,X.cuirn,res=1)]); return au_flanc(A,o,B,x,zc-.055,ec=.045,k=.92)
def arc_n(X):
    """l'arc de l'archère : bois sombre gravé, empennes blanches et bleues"""
    s=(X.if_,X.plume,X.bleu); X.if_,X.plume,X.bleu=X.bois_g,X.p_blanc,X.laine; O=arc_(X); X.if_,X.plume,X.bleu=s; return O
def archere_nor(X):
    matieres_boreens(X); X.cuir2=cuir_('cuir2_n',(.072,.033,.016),.52,.6); X.bois_g=bois_('bois_g',(.150,.066,.026),.45,.5); X.laine_g=borde_uv(feutre_(etoffe('laine_g',BLEU_N,1.,ombre=(.28,.30,.42),ech=9))); borde(X.laine_b,.488,.556,3); X.equipe+=[X.laine_g]; X.peau_c=cuir_('peau_c',(.105,.055,.030),.70,.55)
    A=corps_nor(X,.52,.30,'nor-archere','female',1.12); zc=A['mes']['zc']; O=peau_s(A,X,True)+braies_n(A,X,X.peau_c,haut=.535); mo=molletieres(A,X,'blanc',.455,900); O+=mo; s=X.laine; X.laine=X.lin2; T=tunique_n(A,X,X.laine_b,bas=.470,manches=.30,d=.020,evase=.13); X.laine=s; O+=T; F=peau(A,'basque',lambda C,D:(C[:,2]>.40)&(C[:,1]>-.06),X.f_blanc,.036,1,.010,[((0,0,.525),(0,0,1)),((0,0,zc-.02),(0,0,-1)),((0,-.030,0),(0,1,0))],lisse=3,forme=jupe_(zc,.02,.16,7),groupes=('helper-skirt',)); O+=[F,toison(A,F,1500,X.p_blanc,.070,.0023,22,leve=.36,touffe=.014)]
    B=appui([T[0],F]); O+=lames_cuir(A,X)+lambrequins(A,X,B,(-164,-142,-120,-60,-38,-16,6,30,56,124,150,174),zh=zc-.004,long_=.25,dem=.032,mat=X.cuir2,bord=X.cuir,ec=.008,clou=False)+[galon_pend(A,X,B,.490,.028,-.005,ec=.022)]+ceinture_n(A,X,B,angles=(),disque=.034,d=.046,larg=.054)+baudrier_n(A,X,.036)+brassards_n(A,X,poil='blanc',k0=.26,n=360)
    s=X.or_; X.or_=X.cuir; O+=[corne_n(A,X,B),carquois_(A,X)]; X.or_=s; c=col_n(A,X,'blanc',2600,.078,.300,1.375,1.250,ouvre=.050); O+=c; zf=1.418+A['dz']; bv=appui(c[:1]); y=min(devant_(bv,k*.066,zf,-.11) for k in(1,-1))-.056; O+=[fibule(A,X,(k*.066,y,zf),(k*.25,-1,.3),.029) for k in(1,-1)]+[lie(tube('chaine',[(x,y-.004-.010*(1-(x/.07)**2),zf-.004-.020*(1-(x/.07)**2)) for x in np.linspace(-.066,.066,11)],.0042,X.fil,res=2),A['arm'],'spine_03')]
    O+=visage(A,X)+BP.chevelure(A,X); A['outils']=arc_n(X); A['O']=O; return A
# ---- la voyante : robe et manteau bordés d'entrelacs, col de fourrure, bâton de racines tressées
def baton_nor(X,l=1.96):
    """le bâton : des racines tressées qui s'ouvrent en anneau, deux plumes nouées dessous"""
    O=[]; z1=l-.27
    for k in range(3): O.append(tube('racine',[(cos(z*9+k*2.094)*(.0135+.003*sin(z*5)),sin(z*9+k*2.094)*(.0135+.003*sin(z*5)),z) for z in np.linspace(0.,z1,70)],lambda u:.0125+.0016*sin(u*31+k),X.racine,res=2))
    for s in(-1,1): O.append(tube('anneau',[(s*(.010+.084*sin(t*2.80)**.85),.007*s*cos(t*9),z1-.03+.225*(1-cos(t*2.80))/1.94) for t in np.linspace(.02,1,40)],lambda u,s=s:.0215*(1-.40*u)+.0060*max(0,sin(u*17+s))**2+.0020*sin(u*47),X.racine,res=3))
    O+=[boule_('noeud',(s*x,-.004,z1+z),q,X.racine,(1,.9,1.15),2) for s,x,z,q in((1,.088,.062,.019),(-1,.093,.085,.020),(1,.066,.150,.017),(-1,.055,.158,.016))]
    O+=[tube('lien',[(cos(a)*.0290,sin(a)*.0290,z0+a*.0016) for a in np.linspace(0,2*pi*6,90)],.0040,X.cuirn,res=1) for z0 in(z1-.075,z1*.80,z1*.40)]+[tube('poignee',[(0,0,z) for z in np.linspace(z1*.55,z1*.69,30)],lambda u:.0275+.0012*sin(u*110),X.cuirn,res=2)]
    for s,h in((-1,.20),(1,.26)):
        x=s*.045; O+=[tube('fil',[(s*.030,0,z1-.02),(x*1.2,-.006,z1-.06),(x*1.3,-.008,z1-.02-h*.55)],.0022,X.cuirn,res=1),boule_('perle',(x*1.3,-.008,z1-.02-h*.55),.009,X.acier,n=2)]; z0=z1-.03-h*.55; O.append(objet('plume',[(x*1.3+e*w,-.008+abs(e)*.004,z0-q) for q,w in((0,.004),(.04,.017),(.10,.021),(.15,.014),(.185,.001)) for e in(-1,0,1)],[(i*3+j,i*3+j+1,i*3+j+4,i*3+j+3) for i in range(4) for j in(0,1)],X.plume_n,False))
    return _joint('trident',O)
def voyante_nor(X):
    matieres_boreens(X); X.laine_m=laine_epaisse('laine_m',cote=.075,l=.080); X.laine_r=feutre_(etoffe('laine_r',BLEU_N,1.2,ombre=(.28,.30,.42),ech=10,rug=.95)); X.laine_p=feutre_(etoffe('laine_p',BLEU_N,1.,ombre=(.28,.30,.42),ech=9)); borde_uv(X.laine_p); X.equipe+=[X.laine_m,X.laine_r,X.laine_p]; X.racine=bois_('racine',(.155,.080,.036),.7,.7); X.plume_n=cuir_('plume_n',(.115,.085,.060),.85,.6); X.lin_r=feutre_(etoffe('lin_r',(.33,.29,.23),1.25,ombre=(.42,.40,.40),ech=10),.8)
    X.dragon=feutre_(etoffe('dragon',BLEU_N,1.,ombre=(.28,.30,.42),ech=9)); borde_uv(X.dragon,'nor-dragon'); X.laine_v=laine_epaisse('laine_v',cote=0,l=.066); X.equipe+=[X.dragon,X.laine_v]
    A=corps_nor(X,.46,.34,'nor-voyante','female',1.12); zc=A['mes']['zc']; ep=A['mes']['ep']; O=[peau(A,'peau',lambda C,D:(C[:,2]>zc-.05)|(mains_(D)>.30),X.chair)]+bottines(A,X); zv=ep-.085; co=peau(A,'corsage',lambda C,D:(tors_(D)+D['upperarm_l']+D['upperarm_r']>.40)&(C[:,2]>zc-.10),X.laine_r,lambda Q:.016+plis(Q,18,.010,(1,1,.3)),1,.007,[((0,0,ep+.030),(0,-.35,-1))]+[((k*.33,0,1.2),(-k,0,.0)) for k in(1,-1)]+[((0,0,zv),tuple(nzv(P3(k*.13,0,-.062))),(lambda k:lambda q:(q.y<.0)and(q.x*k>=-.001))(k)) for k in(1,-1)],groupes=('helper-tights',)); O.append(co); r,G,bas=robe_longue(A,X,X.lin_r,X.or_,zc,.062,18,.044,.17,.014,filet=False); jette(r[1:]); O.append(r[0])
    ma=manches_larges(A,X,X.laine_v,X.laine_v,evase=.165,n=16); g_=[o for o in ma if o.name.startswith('galon')]; ma=[o for o in ma if o not in g_]; jette(g_)
    for o in ma: Q=np.array([v.co for v in o.data.vertices]).reshape(-1,28,3); l=np.linalg.norm(np.diff(Q,axis=0),axis=2); lb=np.concatenate([np.cumsum(l[::-1],0)[::-1],np.zeros((1,28))]); c=np.linalg.norm(np.diff(np.concatenate([Q,Q[:,:1]],1),axis=1),axis=2)[-1]; tr=np.r_[0,np.cumsum(c)[:-1]]; lez_(o,np.stack([np.tile(tr,(len(Q),1))+5,lb,np.full(lb.shape,9.)],-1).reshape(-1,3)); O+=[o,frange_n(A,X,o,Q[-1][list(range(28))+[0]],long=.040)]
    B=appui([o for o in O if o.name.split('.')[0] in('corsage','robe')]); p=pan_brode(A,X,B,.175,X.dragon,.080,ec=.022,uv=(0.,1.02)); O.append(p); Bp=B+appui([p])
    ce=ceinture_n(A,X,Bp,angles=(),disque=.034,d=.046,larg=.056)+[fibule(A,X,(0,devant_(B,0,zc+.105)-.052,zc+.108),(0,-1,.1),.030),lie(maille(tube('hausse',[(1.0*(autour_(B,a,zc+.108,(0,.01))+.016)*cos(a),.01+(autour_(B,a,zc+.108,(0,.01))+.016)*sin(a),zc+.108) for a in np.linspace(0,2*pi,33)[:-1]],.021,X.cuirn,ferme=True,res=3)),A['arm'],'spine_01')]; O+=ce; Bc=Bp+appui([o for o in ce if o.name.split('.')[0] in('ceinture','hausse')])
    O+=houppelande(A,X,Bc,X.laine_m)
    d_,_=dague_n(A,X); O.append(au_flanc(A,d_,B,.058,zc-.03,ec=.052,penche=-2)); an=_joint('anneau',[tube('corne',[(cos(a)*.036,0,sin(a)*.036-.150) for a in np.linspace(-1.1,4.0,22)],lambda u:.0115*(1-.75*u)+.002,X.cornen,res=3),tube('fil',[(-.012,0,.0),(-.004,0,-.118)],.0028,X.cuirn,res=1),tube('fil',[(.012,0,.0),(.004,0,-.118)],.0028,X.cuirn,res=1)]+[boule_('perle',(-.010+.006*(i/3),-.002,-.03-.028*i),.0062,X.acier if i%2 else X.cornen,n=2) for i in range(4)]); O.append(au_flanc(A,an,B,-.012,zc-.022,ec=.048))
    c=col_n(A,X,'gris',2400,.070,.290,1.400,1.270,ouvre=.075,d=.052); O+=c; bv=appui(c[:1]); zf=1.415+A['dz']
    O+=[fibule(A,X,(k*.090,devant_(bv,k*.090,zf,-.12)-.040,zf),(k*.35,-1,.30),.038) for k in(1,-1)]
    for i,(w,h) in enumerate(((.060,.045),(.085,.095),(.100,.150))): Z=lambda x:1.440+A['dz']-h*(1-(x/w)**2); X_=np.linspace(-w,w,15+4*i); P_=[(x,devant_(B+bv,x,Z(x),-.12)-.010,Z(x)) for x in X_]; O.append(lie(_joint('collier',[tube('fil',P_,.0026,X.cuirn,res=1)]+[boule_('perle',q,.0068 if j%3 else .0088,(X.cornen,X.acier,X.laine)[j%3],n=2) for j,q in enumerate(P_)]),A['arm'],'spine_03'))
    O+=visage(A,X)+BP.chevelure(A,X); A['outils']={'trident':baton_nor(X)}; A['O']=O; return A
