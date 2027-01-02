# pretresse.py : la prêtresse. Corps de femme, robe blanche à fins plis, long châle bleu, ceinture et bijoux d'or, diadème, longs cheveux noirs, bâton-trident à gemme.
from triton import *; from triton import _devant; from tenues import _joint
def _plus_proches(A,groupe,k=4):
    """les poids d'un point pris sur les sommets voisins d'un groupe du corps"""
    from scipy.spatial import cKDTree; I=A['I'][groupe]; T=cKDTree(A['P'][I])
    def f(p): d,i=T.query(p,k=k); w=1/(d+1e-3)**2; w/=w.sum(); q=(A['W'][I[i]]*w[:,None]).sum(0); return {A['N'][j]:float(q[j]) for j in np.nonzero(q>.01)[0]}
    return f
def robe_(A,mat,z1,z0,plis_=18,amp=.040,evase=.16,serre=0.,n=26,m=108,d=.012,nom='robe',traine=0.,retard=.35):
    """une longue jupe à plis tuyautés, de la taille (z1) aux chevilles (z0) ; elle suit les jambes sans se coller à elles"""
    from mathutils.bvhtree import BVHTree; P=A['P']; F=[f for g,f in A['F'] if g=='helper-skirt']; bv=BVHTree.FromPolygons([V(p) for p in P],F); po=_plus_proches(A,'helper-skirt',6); G=[]; c=np.array([0,-.012]); R0=None; R=random.Random(7); ph=[R.uniform(-.5,.5) for _ in range(plis_+1)]
    zmin=P[A['I']['helper-skirt'],2].min()+.01; zmax=P[A['I']['helper-skirt'],2].max()-.01
    for i in range(n):
        s=i/(n-1); z=z1+(z0-z1)*s; l=[]
        for j in range(m):
            a=2*pi*j/m; u=V((cos(a),math.sin(a),0)); h=bv.ray_cast(V((c[0],c[1],min(zmax,max(zmin,z))))+u*.9,-u,.9); r=(np.linalg.norm(np.array(h[0])[:2]-c) if h[0] else .16)+d; r*=1+evase*s**1.2; k=a*plis_/(2*pi); v=abs(((k+.18*ph[int(k)%plis_]*s)%1)-.5)*2; r+=amp*(.18+.82*s**.8)*(v**1.5-.45)*(1+.25*ph[int(k)%plis_]); l.append((c[0]+r*cos(a),c[1]+r*math.sin(a)*(1+traine*s*max(0,math.sin(a))),z+(.012*v*s if i==n-1 else 0)))
        G.append(l)
    G=np.array(G)
    for i in range(3): G[i,:,:2]=c+(G[i,:,:2]-c)*(.84,.91,.97)[i]   # le haut rentre sous la ceinture
    for _ in range(3): G[1:-1]=(G[:-2]+2*G[1:-1]+G[2:])/4
    def poids(q):   # vers le bas, une part des jambes passe au bassin : l'étoffe traîne au lieu de coller
        w=po(np.array([q[0],q[1],min(zmax,max(zmin,q[2]))])); k=retard; w={b:x*(1-k*(b[:5] in('calf_','foot_','ball_'))) for b,x in w.items()}; g=1-sum(w.values()); w['pelvis']=w.get('pelvis',0)+max(0,g)*.5; e=sum(w.values()); return {b:x/e for b,x in w.items()}
    return drape_ferme(A,nom,G,mat,poids,.007),G
def drape_ferme(A,nom,G,mat,poids,epais=.007,sub=1):
    o=grille(nom,[[tuple(p) for p in l] for l in G],mat); g={}
    for i,v in enumerate(o.data.vertices):
        for b,w in poids(np.array(v.co)).items(): g.setdefault(b,o.vertex_groups[b] if b in o.vertex_groups else o.vertex_groups.new(name=b)).add([i],float(w),'REPLACE')
    return habille(o,A['arm'],mat,sub,epais)
def levres(m,z,c=(.46,.105,.085),l=.0235,h=.0088):
    """les lèvres, peintes sur la peau : une amande plus haute au milieu"""
    t=m.node_tree; p=t.nodes['Principled BSDF']; av=p.inputs['Base Color'].links[0].from_socket; s=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,repos_(t),s.inputs[0]); x=mth(t,'MULTIPLY',s.outputs[0],1/l); v=mth(t,'MULTIPLY',mth(t,'SUBTRACT',s.outputs[2],z),1/h); d=mth(t,'ADD',mth(t,'MULTIPLY',x,x),mth(t,'ABSOLUTE',v)); k=mth(t,'MULTIPLY',plage(t,d,.80,1.05,.85,0),mth(t,'LESS_THAN',s.outputs[1],-.03)); L(t,mixc(t,k,av,c),p.inputs['Base Color'])
def pretresse(X):
    matieres_deux(X); matieres_mer(X); X.cheveux=poil_('noir',(.030,.014,.010)); X.chair=chair('chair_f',(.60,.345,.225)); X.perle=m_uni('perle',(.82,.79,.72),.18,0,.08); X.levre=m_uni('levre',(.42,.085,.070),.35,0,.15); X.robe=etoffe('robe',(.84,.81,.74),.8,ombre=(.52,.53,.60),sale=(.10,(.50,.43,.32)),ech=9,etire=(1,1,.14)); X.galon2=etoffe('galon2',BLEU,.5,ombre=(.3,.32,.42),ech=14)
    A=anatomie(.52,.42,1.,sexe='female'); grossir(A,'head',1.10); [grossir(A,'hand_'+c,1.16) for c in 'lr']; squelette(A); arm=A['arm']; B=A['B']; P=A['P']; O=[]; q=mesures_tete(A); levres(X.chair,(P[A['I']['helper-upper-teeth'],2].min()+P[A['I']['helper-lower-teeth'],2].max())/2); ep=B['upperarm_l'][0][2]; zc=float(B['spine_01'][0][2])+.045; po=float(B['spine_03'][0][2]); A['mes']=dict(ep=ep,zc=zc,po=po)
    T0=lambda C,D:(tors_(D)>.40)&(C[:,2]>zc-.10); O.append(peau(A,'peau',lambda C,D:C[:,2]>-1,X.chair))
    # la robe : corsage croisé en V, jupe à fins plis, volant bleu galonné d'or
    O.append(peau(A,'corsage',T0,X.robe,lambda Q:.011+plis(Q,22,.010,(1,1,.25)),1,.007,[((k*.120,0,ep+.010),(-k,0,-.42)) for k in(1,-1)]+[((k*.004,0,ep-.074),(k*.62,0,-.60),(lambda k:lambda p:p.x*k>0 and p.y<.0 and p.z>ep-.09)(k)) for k in(1,-1)]+[((0,0,ep+.012),(0,.30,-1),lambda p:p.y>=0)],groupes=('helper-tights',)))
    o,G=robe_(A,X.robe,zc+.012,.052); O.append(o); g=[[tuple(np.array(p)*[1,1,0]+np.array([p[0]*.035,(p[1]+.012)*.035,z])) for p in G[i]] for i,z in((-3,.112),(-2,.082),(-1,.046))]; pw=_plus_proches(A,'helper-skirt',6)
    def bas(q): w=pw(np.array([q[0],q[1],max(q[2],P[A['I']['helper-skirt'],2].min()+.01)])); k=.35; w={b:x*(1-k*(b[:5] in('calf_','foot_','ball_'))) for b,x in w.items()}; w['pelvis']=w.get('pelvis',0)+max(0,1-sum(w.values()))*.5; e=sum(w.values()); return {b:x/e for b,x in w.items()}
    O.append(drape_ferme(A,'volant',g,X.galon2,bas,.007)); O.append(drape_ferme(A,'galon',[[tuple(np.array(p)*[1,1,0]+np.array([p[0]*.045,(p[1]+.012)*.045,z])) for p in G[-3]] for z in(.126,.110)],X.or_,bas,.006))
    # le pan de devant, bleu et or, qui tombe de la ceinture
    y0=min(p[1] for p in G[2]); pan=[[(x*(1+.45*s),min(p[1] for p in G[min(25,int(s*20))] if abs(p[0])<.06)-.022-.006*cos(x*70),zc-.005-(zc-.30)*s) for x in np.linspace(-.052,.052,9)] for s in np.linspace(0,1,16)]; o=drape(A,'pan',pan,X.bleu,bas,.008); O.append(o); O.append(drape(A,'bord-pan',[[(x*1.02,y-.004,z+dz) for x,y,z in pan[-1]] for dz in(.030,-.006)],X.or_,bas,.010))
    # ceinture haute, bijoux
    gd=lambda C,D:(C[:,2]>zc-.12)&(C[:,2]<zc+.14)&(np.abs(C[:,0])<.26); O.append(bande(A,'ceinture',(0,0,zc+.022),(0,.06,1),.062,X.or_,.027,gd,epais=.012,lisse=1)); O+=[bande(A,'jonc',(0,0,zc+.022+z),(0,.06,1),.011,X.bronze,.033,gd,epais=.010,lisse=1) for z in(-.028,.028)]; yb=_devant(O[-3],zc+.018); O.append(rosace(A,X,zc+.018,yb-.002,'pelvis',.92)); O.append(lie(boule_('gemme',(0,yb-.024,zc+.018),.019,X.turquoise_,(1,.6,1),3),arm,'pelvis'))
    U=lambda z0,h,l=.10:[((0,0,z0),(0,0,1))]+[((k*x,0,z0+h*(x/l)**2),(-k*2*h*x/l**2,0,1)) for k in(1,-1) for x in(.025,.05,.075,.095)]
    O.append(peau(A,'collier',lambda C,D:(tors_(D)>.4)&(C[:,2]>ep-.12),X.or_,.007,1,.006,U(ep-.026,.075)+[((0,0,ep+.030),(0,-.62,-1))],lisse=1)); O.append(peau(A,'collier-bas',lambda C,D:(tors_(D)>.4)&(C[:,2]>ep-.14),X.turquoise_,.005,1,.006,U(ep-.040,.080)+[((0,0,ep+.0),(0,-.62,-1))],lisse=1)); yv=_devant(O[-2],ep-.030); O.append(lie(boule_('pendentif',(0,yv-.010,ep-.062),.019,X.turquoise_,(.8,.55,1.3),3),arm,'spine_03')); O.append(lie(maille(tube('sertissure',[(.018*cos(a),yv-.008,ep-.062+.028*math.sin(a)) for a in np.linspace(0,2*pi,17)[:-1]],.0055,X.or_,ferme=True,res=2)),arm,'spine_03'))
    for c in 'lr':
        a,b=map(np.array,B['upperarm_'+c][:2]); d=(b-a)/np.linalg.norm(b-a); l=np.linalg.norm(b-a); g_=(lambda c:lambda C,D:D['upperarm_'+c]>.5)(c); O.append(bande(A,'bracelet-haut',a+d*l*.62,d,.036,X.or_,.008,g_,groupes=('body',),epais=.008)); O.append(lie(boule_('gemme',tuple(a+d*l*.62+np.array([(1 if c=='l' else -1)*.036,-.022,.0])),.013,X.turquoise_),arm,'upperarm_'+c)); p,e,l=avantbras(A,c,.74,.96); O.append(bande(A,'bracelet',p,e,l,X.or_,.008,bras_av(c),groupes=('body',),epais=.008)); O+=[bande(A,'filet',p+e*l*k,e,.010,X.bronze,.014,bras_av(c),groupes=('body',),epais=.005) for k in(-.42,.42)]
        s=1 if c=='l' else -1; O.append(lie(boule_('fibule',(s*.108,-.030,ep+.026),.026,X.or_,(1,1,.8)),arm,'clavicle_'+c))
    O.append(bande(A,'semelle',(0,0,.008),(0,0,1),.034,X.cuirn,.012,lambda C,D:C[:,2]<.10,groupes=('body',),epais=.0,forme=sol_)); O+=[bande(A,'bride',(0,yy,zz),nn,.020,X.or_,.006,lambda C,D:C[:,2]<.15,groupes=('body',),epais=.005) for yy,zz,nn in((-.070,.062,(0,.75,.66)),(-.120,.044,(0,.80,.60)))]
    # le châle bleu : drapé derrière les bras, long dans le dos
    n,m=22,25; ht=ep+.030; bs=.20; g=[]
    for i in range(n+1): s=i/n; w=.150+.115*s**.7; g.append([(u*w,.062+.150*s**.5-.085*(abs(u)**2.6)*(1-.6*s)+.026*(.2+s)*math.sin(u*10+s*1.3)+.010*s*math.sin(u*21),ht-(ht-bs)*s-.030*(1-s)*abs(u)**2-.010*s*math.cos(u*10)) for u in np.linspace(-1,1,m)])
    bv=[arbre(o) for o in O if o.name.split('.')[0] in('corsage','robe')]; g=[[(x,max([y]+[h[0].y+.045 for h in(b.ray_cast(V((x,.8,z)),V((0,-1,0)),.8) for b in bv) if h[0]]),z) for x,y,z in l] for l in g]   # jamais dans la robe
    pc=lambda p:(lambda k:{'spine_03':1-float(st(k,.08,.36)),'spine_01':float(st(k,.08,.36))*(1-float(st(k,.34,.56))),'pelvis':float(st(k,.34,.56))})(ht-p[2])
    def suit(p):   # sous les hanches, le châle accompagne la robe : une jambe en arrière le pousse au lieu de le percer
        b=pc(p); k=float(st(.98-p[2],0,.30)); w={x:v*(.65 if x[:5] in('calf_','foot_','ball_') else 1) for x,v in pw(np.array([p[0]*.9,p[1],p[2]])).items()}; w['pelvis']=w.get('pelvis',0)+max(0,1-sum(w.values()))*.5; e=sum(w.values()); r={x:v*(1-k) for x,v in b.items()}
        for x,v in w.items(): r[x]=r.get(x,0)+k*v/e
        return r
    o=drape(A,'chale',g,X.bleu,suit,.008); from cavaliers import borde; borde(o,n+1,m,[X.or_],lambda i,j:int(i>=n-1 or j<1 or j>=m-2)); O.append(o)
    # cheveux noirs : raie au milieu, longue chute dans le dos, deux mèches devant ; diadème
    y,cy,zt=q['yeux'],q['cy'],q['zt']; fin=bool(os.environ.get('PORTRAIT')); f=4 if fin else 1; z_=lambda C:(C[:,2]>y+.050)|((C[:,1]>cy-.030)&(C[:,2]>y-.055))|((C[:,1]>cy+.030)&(C[:,2]>y-.110)); O.append(peau(A,'calotte',lambda C,D:(D['head']>.8)&z_(C),X.cheveux,.007,lisse=2)); O[-1].data.attributes.new('teinte','FLOAT','POINT').data.foreach_set('value',np.full(len(O[-1].data.vertices),.30,dtype='f4'))
    p,nn=crane(A,900*f,z_,2); s=np.sign(p[:,0])+(p[:,0]==0); hx=np.abs(p[:,0])/q['x']; d=np.stack([s*(.95-.55*hx),.42+.35*(p[:,1]>cy),-.25-1.05*hx],1); d-=nn*(d*nn).sum(1,keepdims=True); d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-6); O.append(meches(A,'cheveux',p+nn*.006,d+nn*.16,X.cheveux,.092,.0085/f**.45,gravite=.62,fou=.030,racine=.25))
    R=random.Random(8); k=460*f; ra=[(max(-.095,min(.095,R.gauss(0,.052))),cy+q['ry']*(.72+.35*R.random()),y+.04-.13*R.random()) for _ in range(k)]; O.append(meches(A,'chute',ra,[(p[0]*.6+R.gauss(0,.025),.30+R.gauss(0,.03),-1) for p in ra],X.cheveux,.33,.0098/f**.45,gravite=.30,graine=6,fou=.022,racine=.3))
    tp=lambda C:(C[:,1]<cy-.012)&(C[:,1]>cy-.075)&(C[:,2]>y+.012)&(C[:,2]<y+.085)&(np.abs(C[:,0])>q['x']*.72); p,nn=crane(A,150*f,tp,9); O.append(meches(A,'meche',p+nn*.004,np.stack([np.sign(p[:,0])*(.20+.10*np.random.default_rng(1).random(len(p))),-.06+0*p[:,0],-1+0*p[:,0]],1),X.cheveux,.235,.0074/f**.45,gravite=.22,graine=3,fou=.018,racine=.2))
    for s in(1,-1): O.append(lie(tube_('boucle-oreille',[(s*(q['x']+.012),cy-.018,y-.050),(s*(q['x']+.014),cy-.020,y-.085)],.0065,X.or_),arm,'head')); O.append(lie(boule_('perle',(s*(q['x']+.014),cy-.020,y-.094),.0125,X.turquoise_),arm,'head'))
    Rx,Ry=q['x']+.018,q['ry']+.013; cs=[tube('diademe',[(Rx*cos(a),Ry*math.sin(a),-.028*math.sin(a)) for a in np.linspace(0,2*pi,49)[:-1]],.0085,X.or_,ferme=True,res=2)]
    for i,a in enumerate(np.linspace(-pi/2-1.15,-pi/2+1.15,11)):   # des feuilles d'or dressées, une perle entre deux
        h=.030*cos((a+pi/2)*1.05)+.010; e=P3(Rx*cos(a),Ry*math.sin(a),-.028*math.sin(a)); u=P3(-math.sin(a),cos(a),0)*.0125; w=P3(cos(a),math.sin(a),0)*.0045; cs.append(objet('feuille',[tuple(e-u*.6),tuple(e+u*.6),tuple(e+u+P3(0,0,h*.45)),tuple(e+P3(0,0,h)),tuple(e-u+P3(0,0,h*.45)),tuple(e+w*2+P3(0,0,h*.42)),tuple(e-w+P3(0,0,h*.42))],[(0,1,5),(1,2,5),(2,3,5),(3,4,5),(4,0,5),(1,0,6),(2,1,6),(3,2,6),(4,3,6),(0,4,6)],X.or_,False)); cs.append(boule_('perle',tuple(P3(Rx*1.05*cos(a+.105),Ry*1.05*math.sin(a+.105),-.028*math.sin(a+.105)+.003)),.0070,X.perle))
    cs.append(boule_('gemme',(0,-Ry-.006,.036),.0165,X.turquoise_,(1,.6,1.35),3)); o=_joint('diademe',cs); o.data.transform(M.Translation((0,cy,y+.062))); O.append(lie(o,arm,'head'))
    # visage : regard, sourcils fins, lèvres
    O+=visage(A,X,((-.024,-.004),(-.010,.0035),(.008,.0065),(.030,-.004)),.0026,1.05)
    for c,s in(('l',1),('r',-1)):   # un trait de khôl au bord des cils
        e=P[A['I'][f'helper-{c}-eye']]; m=e.mean(0); rr=(e.max(0)-e.min(0))[2]/2; O.append(lie(tube_('khol',[m+P3(s*x,-math.sqrt(max(0,(rr*1.17)**2-x*x*.7)),z) for x,z in((-.0135,.0005),(-.006,.0068),(.004,.0078),(.012,.0040),(.0185,.0005))],.0018,X.cheveux,res=2),arm,'head'))
    A['outils']={'trident':trident_(X,1.86,X.or_,X.or_,X.turquoise_,r=.0140,e=.95)}; A['O']=O; return A
def tube_(*a,**k): return maille(tube(*a,**k))
