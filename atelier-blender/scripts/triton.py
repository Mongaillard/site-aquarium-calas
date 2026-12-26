# triton.py : l'homme-poisson. Un corps d'athlète couvert d'écailles, une tête sculptée par calcul (volumes fondus, puis mis en facettes), des nageoires tendues sur leurs arêtes.
from arbaletrier import *; from tenues import _joint
def peau_ecailles(nom,dos=(.010,.150,.115),clair=(.030,.33,.235),ventre=(.50,.62,.43),taille=30):
    """des écailles mouillées : dos sombre, flancs turquoise, ventre pâle ; un liseré clair au bord de chacune"""
    m,t,p=nt(nom); s=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,repos_(t),s.inputs[0]); n=bruitr(t,5,4,rug=.6); k=ramp(t,n,[(.30,dos),(.52,tuple((a+b)/2 for a,b in zip(dos,clair))),(.74,clair)])
    av=mth(t,'MULTIPLY',plage(t,mth(t,'ADD',s.outputs[1],mth(t,'MULTIPLY',mth(t,'SUBTRACT',n,.5),.10)),-.105,-.035,1,0),plage(t,mth(t,'ABSOLUTE',s.outputs[0]),.085,.150,1,0)); k=mixc(t,mth(t,'MULTIPLY',av,plage(t,s.outputs[2],.92,1.02,0,.92)),k,ventre)
    ra=bruitr(t,7,2,(1,1,2.6)); k=mixc(t,mth(t,'MULTIPLY',plage(t,ra,.56,.62,0,.70),mth(t,'SUBTRACT',1.,av)),k,tuple(x*.40 for x in dos))
    v=t.nodes.new('ShaderNodeTexVoronoi'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,.72); L(t,repos_(t),mp.inputs[0]); L(t,mp.outputs[0],v.inputs['Vector']); v.inputs['Scale'].default_value=taille; v.inputs['Randomness'].default_value=.45; d=v.outputs['Distance']
    k=mixc(t,plage(t,d,.40,.62,0,.72),k,tuple(x*.22 for x in dos)); k=mixc(t,plage(t,d,.05,.30,.30,0),k,(.32,.70,.48)); k=dessus(t,k,(.10,.50,.34),.30); k=creuse(t,k,.16,.55,(.004,.050,.040)); L(t,creuse(t,k,.030,.80,(.002,.022,.018)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.30; p.inputs['Specular IOR Level'].default_value=.55; p.inputs['Coat Weight'].default_value=.25; p.inputs['Coat Roughness'].default_value=.18
    bosse(t,p,plage(t,d,.0,.65,1,0),.65,.007); return m
def membrane(nom,c=BLEU):
    """la peau d'une nageoire : fine, striée, plus claire vers le bord (attribut « bord »)"""
    m,t,p=nt(nom); a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='bord'; q=lambda f:tuple(min(1,x*f) for x in c); n=bruitr(t,20,3); k=ramp(t,a.outputs['Fac'],[(0,q(.40)),(.45,q(.95)),(.85,q(1.6)),(1,q(.75))]); k=mixc(t,plage(t,n,.4,.7,0,.35),k,q(.45)); L(t,k,p.inputs['Base Color']); p.inputs['Roughness'].default_value=.38; p.inputs['Subsurface Weight'].default_value=.15; p.inputs['Subsurface Radius'].default_value=(.004,.010,.03); bosse(t,p,n,.4,.004); return m
def nageoire(base,bouts,X,creux=.16,r=.0095,k=9,s=4):
    """base et bouts : les arêtes, pied et pointe ; entre deux arêtes la membrane se creuse au bord"""
    base,bouts=[np.array(b,float) for b in base],[np.array(b,float) for b in bouts]; n=len(base); G=[]; B_=[]
    for i in range((n-1)*s+1):
        u=min(i/s,n-1); j=min(int(u),n-2); f=u-j; a=base[j]*(1-f)+base[j+1]*f; b=bouts[j]*(1-f)+bouts[j+1]*f; b=b-(b-a)*creux*4*f*(1-f); G.append([a+(b-a)*w for w in np.linspace(0,1,k)]); B_.append(list(np.linspace(0,1,k)))
    o=grille('membrane',G,X.membrane,False); a=o.data.attributes.new('bord','FLOAT','POINT'); a.data.foreach_set('value',np.array(B_,dtype='f4').ravel()); m=o.modifiers.new('e','SOLIDIFY'); m.thickness=.007; m.offset=0; O=[maille(o)]
    return O+[tube('arete',[tuple(a+(b-a)*w*1.05) for w in np.linspace(0,1,5)],lambda u,r=r:r*(1.15-.85*u),X.arete,res=2) for a,b in zip(base,bouts)]
def tete_poisson(X,q):
    """la tête : crâne haut, arcades coléreuses, museau large, bouche tombante, ouïes ; rend les objets, tournés vers -Y, 0 entre les yeux"""
    from skimage.measure import marching_cubes; e=float(os.environ.get('PAS_TETE','.0042')); ax=[np.arange(a,b,e) for a,b in((-.16,.16),(-.21,.19),(-.27,.24))]; Xg,Yg,Zg=np.meshgrid(*ax,indexing='ij'); f=np.full(Xg.shape,9.); Q=(np.abs(Xg),-Yg,Zg)
    def ell(c,r,inc=0.,lac=0.):   # centre (dehors, devant, haut), rayons, penché (devant-haut), tourné (dehors-devant)
        a,b,z=Q[0]-c[0],Q[1]-c[1],Q[2]-c[2]; ci,si=cos(rad(inc)),sin(rad(inc)); b,z=b*ci+z*si,-b*si+z*ci; cl,sl=cos(rad(lac)),sin(rad(lac)); a,b=a*cl+b*sl,-a*sl+b*cl; k=np.sqrt((a/r[0])**2+(b/r[1])**2+(z/r[2])**2); return (k-1)*min(r)
    def plus(*a,k=.03,**o): nonlocal f; g=ell(*a,**o); h=np.maximum(k-np.abs(f-g),0)/k; f=np.minimum(f,g)-h*h*k*.25
    def moins(*a,k=.012,**o): nonlocal f; g=-ell(*a,**o); h=np.maximum(k-np.abs(f-g),0)/k; f=np.maximum(f,g)+h*h*k*.25
    plus((0,-.030,.042),(.093,.118,.108),k=.01); plus((0,-.050,.110),(.052,.090,.085),k=.06); plus((0,-.030,-.120),(.092,.086,.130),k=.06)      # crâne, arête du sommet, cou épais
    plus((0,.052,-.048),(.092,.080,.050),k=.05); plus((0,.052,-.096),(.080,.072,.036),k=.035); plus((.074,.012,-.052),(.036,.058,.048),k=.04)      # museau, mâchoire, joues
    plus((.046,.072,.030),(.050,.030,.017),inc=0,lac=-24,k=.024); plus((0,.092,.006),(.022,.034,.034),k=.03); plus((0,.118,-.030),(.030,.022,.020),k=.03)     # arcades, nez plat
    moins((.047,.106,.004),(.027,.030,.019),k=.014); moins((.013,.142,-.026),(.0060,.012,.0050),k=.006)                                                # orbites, narines
    f0=f.copy(); b=np.abs(Q[2]+.071+3.6*Q[0]**2)-.0052; g=np.maximum(b,-(Q[1]-.040)); h=np.maximum(.010-np.abs(f+g),0)/.010; f=np.maximum(f,-g)+h*h*.0025      # la fente de la bouche, commissures vers le bas
    b=np.abs(np.abs(Q[2]+.071+3.6*Q[0]**2)-.0135)-.0045; lv=np.maximum(b,np.abs(f0)-.007); lv=np.maximum(lv,-(Q[1]-.030)); h=np.maximum(.012-np.abs(f-lv),0)/.012; f=np.minimum(f,lv)-h*h*.003      # les lèvres
    for i in range(3): moins((.092,-.045-.026*i,-.105-.006*i),(.020,.0050,.040-.004*i),inc=-16,k=.010)                                                    # les ouïes
    vs,fs,_,_=marching_cubes(f,0,spacing=(e,)*3); vs=vs+[a[0] for a in ax]; o=objet('tete',[tuple(v) for v in vs],[tuple(int(i) for i in t[::-1]) for t in fs],X.ecaille); O=[o]; m=o.modifiers.new('l','SMOOTH'); m.factor=.5; m.iterations=3; O=[maille(o)]
    for s in(-1,1):
        O+=[boule_('oeil',(s*.047,-.088,.004),.0225,X.ambre,(1,1,.95),3),boule_('pupille',(s*.0485,-.1065,.004),.0088,X.noir_,(.55,.7,1.55),2),boule_('eclat',(s*.052,-.1115,.011),.0030,X.eclat_,n=1)]
        O.append(tube('croc',[(s*.040,-.108,-.080),(s*.043,-.121,-.064),(s*.041,-.120,-.038)],lambda u:.0078*(1.05-.98*u),X.ivoire,res=3))
        O+=[tube('dent',[(s*x,-(.128-1.1*x*x*4),-.078-3.6*x*x),(s*x,-(.131-1.1*x*x*4),-.066-3.6*x*x)],lambda u:.0042*(1.1-u),X.ivoire,res=2) for x in(.010,.024)]
        O+=nageoire([(s*.092,-.012+.020*w,.052-.140*w) for w in np.linspace(0,1,6)],[(s*(.135+.075*sin(pi*(.15+.75*w))),.060+.085*sin(pi*(.2+.6*w)),.150-.300*w) for w in np.linspace(0,1,6)],X,.20)      # la nageoire de l'oreille
    cr=[(-.076,.110),(-.052,.148),(-.012,.182),(.038,.192),(.084,.165),(.112,.110),(.118,.040)]; bo=[(-.105,.165),(-.082,.262),(-.012,.338),(.082,.352),(.176,.290),(.232,.190),(.238,.080)]
    O+=nageoire([(0,y,z-.012) for y,z in cr],[(0,y,z) for y,z in bo],X,.13,.0115)      # la crête
    return O
def coquille(X,mat,bord,r=.108,n=9):
    """une spallière en coquillage : des côtes qui rayonnent depuis le haut"""
    G=[]
    for i in range(9):
        t=i/8; l=[]
        for j in range(n*6+1): a=(j/(n*6)-.5)*rad(215); c=abs(sin(pi*n*(j/(n*6)))); R_=r*(.12+.98*t)*(1+.030*c*t+.050*(t>.99)*c); h=r*.92*cos(t*pi/2*.95)+.012*c*sin(pi*min(1,t*1.1)); l.append((R_*sin(a),-R_*cos(a)*.95,h))
        G.append(l)
    o=grille('coquille',G,mat,False); m=o.modifiers.new('e','SOLIDIFY'); m.thickness=.009; O=[maille(o),tube('bord',G[-1],.0068,bord,res=2),boule_('perle',(0,-.010,r*.96),.021,X.turquoise_)]; return _joint('coquille',O)
def trident_(X,l=2.02,metal=None,fer=None,gemme=None,r=.0175,e=1.):
    """0 au talon ; trois dents barbelées"""
    metal=metal or X.or_; fer=fer or X.lame; z0=l-.40*e; w=.108*e; O=[tube('hampe',[(0,0,z) for z in np.linspace(.04,z0,12)],r,metal,res=3),revolution('talon',[(.001,-.010),(.013,.02),(.026,.05),(.028,.066),(.018,.09)],metal,14),revolution('noeud',[(r,z0-.075),(r+.013,z0-.060),(r+.008,z0-.035),(r+.024*e,z0-.008),(r+.026*e,z0+.012),(r,z0+.036)],metal,16)]
    O+=[tube('poignee',[(0,0,z) for z in np.linspace(l*.46,l*.64,8)],lambda u:r+.0035+.002*math.sin(u*60),X.cuirn,res=3)]+[revolution('bague',[(r,z-.012),(r+.009,z),(r,z+.012)],metal,14) for z in(l*.455,l*.645,l*.24)]
    O.append(tube('arc',[(-w,0,z0+.150*e),(-w*.96,0,z0+.085*e),(-w*.62,0,z0+.035*e),(0,0,z0+.012*e),(w*.62,0,z0+.035*e),(w*.96,0,z0+.085*e),(w,0,z0+.150*e)],.0155*e,metal,res=3))
    for x,za,zb in((-w,z0+.13*e,l-.065*e),(0,z0+.02*e,l),(w,z0+.13*e,l-.065*e)):
        c=[(-.013,za),(-.012,zb-.110*e),(-.030*e,zb-.120*e),(-.006,zb-.030*e),(0,zb),(.006,zb-.030*e),(.030*e,zb-.120*e),(.012,zb-.110*e),(.013,za)]; n=len(c); vs=[(x+a,s*.011*max(.15,1-abs(a)/.034),z) for s in(-1,1) for a,z in c]; O.append(objet('dent',vs,[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],fer,False))
    if gemme: O.append(boule_('gemme',(0,-.012,z0+.004),.034*e,gemme,(1,.8,1.15),2))
    return _joint('trident',O)
def matieres_mer(X):
    X.ecaille=peau_ecailles('ecaille'); X.membrane=membrane('membrane'); X.arete=cuir_('arete',(.010,.080,.30),.4,.3,.3); X.ambre=m_uni('ambre',(.95,.42,.02),.10,0,.25,30); X.noir_=m_uni('noir',(.006,.005,.004),.12,0,.1); X.ivoire=m_uni('ivoire',(.80,.72,.54),.35,0,.12); X.eclat_=m_uni('eclat',(1,1,1),.1,0,0); X.turquoise_=m_uni('turq',(.02,.42,.36),.12,0,.25,20)
def pans_(A,X,bv,zc,bas=.455,l=.080):
    """deux longs pans d'étoffe, devant et derrière ; ils pendent du bassin et suivent un peu les deux cuisses à la fois"""
    O=[]; k_=lambda z:float(st(zc-z,.03,.34)); po=lambda p:{'pelvis':1-.90*k_(p[2]),'thigh_l':.45*k_(p[2]),'thigh_r':.45*k_(p[2])}
    for av in(-1,1):
        g=[]; y0=None
        for s in np.linspace(0,1,18):
            z=zc+.005-(zc-bas)*s; r=[]
            for u in np.linspace(-1,1,13):
                x=u*l*(1+.38*s); h=bv.ray_cast(V((x*.8,av*.9,max(z,.80))),V((0,-av,0)),.9); y=h[0].y if h[0] else av*.17; y=y*(1.03 if z<.80 else 1)+av*(.026+.030*s+.013*(.25+s)*math.sin(u*7.5+av)); r.append((x,y,z-.012*s*math.cos(u*3)))
            g.append(r)
        o=drape(A,'pan',g,X.bleu,po,.009); from cavaliers import borde; borde(o,18,13,[X.or_],lambda i,j:int(i>=16)); O.append(o)
    return O
def triton(X):
    from cavaliers import rosace; matieres_deux(X); matieres_mer(X); A=anatomie(1.,.64,.85); [grossir(A,'hand_'+c,1.26) for c in 'lr']; P=A['P']; W=A['W']; N=A['N']
    for c,s in(('l',1),('r',-1)):   # de grands pieds palmés, à plat
        a=np.array(A['B']['foot_'+c][0]); w=W[:,[N.index('foot_'+c),N.index('ball_'+c)]].sum(1); k=w*st(.12-P[:,2],-.02,.06); P[:,0]+=(P[:,0]-a[0])*.34*k*st(a[1]-.02-P[:,1],0,.12); P[:,1]+=(P[:,1]-a[1])*.14*k
    squelette(A); arm=A['arm']; B=A['B']; O=[]; zc=1.035; q=mesures_tete(A); hz=np.array([0,q['cy']-.006,q['yeux']+.012]); T0=lambda C,D:(tors_(D)>.45)&(C[:,2]>.98)
    O.append(peau(A,'peau',lambda C,D:(D['head']<.55),X.ecaille))
    t=_joint('tete',tete_poisson(X,q)); t.data.transform(M.Translation(V(hz))@M.Scale(1.07,4)); O.append(lie(t,arm,'head'))
    # nageoires : l'échine, les avant-bras, les mollets
    def dos(z): V_=P[A['I']['body']]; k=(np.abs(V_[:,0])<.02)&(np.abs(V_[:,2]-z)<.02); return V_[k,1].max()
    zs=np.linspace(1.44,1.14,6); O.append(lie(_joint('echine',nageoire([(0,dos(z)-.012,z) for z in zs],[(0,dos(z)+.10*sin(pi*(.22+.68*i/5))+.015,z-.035-.02*i) for i,z in enumerate(zs)],X,.16)),arm,'spine_02'))
    for c,s in(('l',1),('r',-1)):
        a,b=map(np.array,B['lowerarm_'+c][:2]); d=b-a; k=np.array([s*.35,.94,0]); k=k-d*(k@d)/(d@d); k/=np.linalg.norm(k); ws=np.linspace(.10,.88,5); O.append(lie(_joint('aileron',nageoire([a+d*w+k*.030 for w in ws],[a+d*(w-.24)+k*(.060+.105*sin(pi*(.92-.62*w))) for w in ws],X,.18,.0085)),arm,'lowerarm_'+c))
        a,b=map(np.array,(B['calf_'+c][0],B['foot_'+c][0])); d=b-a; ws=np.linspace(.18,.80,5); O.append(lie(_joint('aileron',nageoire([a+d*w+np.array([s*.012,.050-.024*w,0]) for w in ws],[a+d*(w+.13)+np.array([s*.030,.075+.085*sin(pi*(.15+.7*w)),0]) for w in ws],X,.18,.0085)),arm,'calf_'+c))
    # gorgerin d'or, spallières en coquillage, bracelets
    U=lambda z0,h=.095,l=.150:[((0,0,z0),(0,0,1))]+[((k*x,0,z0+h*(x/l)**2),(-k*2*h*x/l**2,0,1)) for k in(1,-1) for x in(.035,.07,.105,.14)]      # un col en U : une suite de plans tangents
    O.append(peau(A,'gorgerin',lambda C,D:(tors_(D)+D['upperarm_l']+D['upperarm_r']>.40)&(C[:,2]>1.26),X.or_,.020,1,.012,U(1.372)+[((0,0,1.500),(0,-.50,-1))],lisse=2,groupes=('helper-tights',)))
    O.append(peau(A,'gorgerin-haut',lambda C,D:(tors_(D)>.40)&(C[:,2]>1.26),X.bronze,.030,1,.012,U(1.418,.075)+[((0,0,1.505),(0,-.50,-1))],lisse=2,groupes=('helper-tights',)))
    yv=_devant(O[-2],1.408); O.append(lie(boule_('gemme',(0,yv-.012,1.408),.032,X.turquoise_,(.85,.55,1.25),3),arm,'spine_03')); O.append(lie(maille(tube('sertissure',[(.034*cos(a),yv-.012,1.408+.046*math.sin(a)) for a in np.linspace(0,2*pi,17)[:-1]],.0085,X.or_,ferme=True,res=2)),arm,'spine_03'))
    for c,s in(('l',1),('r',-1)): u=np.array(B['upperarm_'+c][0]); o=coquille(X,X.or_,X.bronze,.112); o.data.transform(M.Translation(V(u+[s*.026,-.002,.012]))@M.Rotation(s*rad(48),4,'Y')@M.Rotation(rad(-90)*s*-1,4,'Z')); O.append(lie(o,arm,'clavicle_'+c)); o.vertex_groups.new(name='upperarm_'+c).add(range(len(o.data.vertices)),.22,'REPLACE')
    for c in 'lr': g=bras_av(c); p,d,l=avantbras(A,c,.70,.98); O.append(bande(A,'bracelet',p,d,l,X.or_,.011,g,groupes=('body',),epais=.009)); O+=[bande(A,'filet',p+d*l*k,d,.014,X.bronze,.018,g,groupes=('body',),epais=.006) for k in(-.46,.46)]
    O+=[bande(A,'cheville',(0,0,.175),(0,0,1),.052,X.or_,.010,lambda C,D:pied_(C,D)&(C[:,2]<.30),groupes=('body',),epais=.009)]
    # ceinture d'or, pagne bleu à deux grands pans, tassettes de cuir sur les hanches
    O.append(peau(A,'pagne-dessous',lambda C,D:C[:,2]>.5,X.bleu,.006,1,.006,[((0,0,.735),(0,0,1)),((0,0,.97),(0,0,-1))],forme=jupe_(zc,.040,.05),groupes=('helper-skirt',))); O.append(peau(A,'lanieres',lambda C,D:(C[:,2]>.5)&(np.abs(C[:,0])>.052),X.lanieres,.016,1,.008,[((0,0,.770),(0,0,1)),((0,0,zc),(0,0,-1))],forme=jupe_(zc,.018,.07,11),groupes=('helper-skirt',)))
    bv=arbre(O[-1]); O+=pans_(A,X,bv,zc)
    cq=lambda C,D:(C[:,2]>.80)&(C[:,2]<1.28)&(np.abs(C[:,0])<.30); O.append(bande(A,'ceinture',(0,0,zc),(0,.10,1),.070,X.or_,.020,cq,groupes=('body',),epais=.016)); O+=[bande(A,'jonc',(0,0,zc+z),(0,.10,1),.012,X.bronze,.026,cq,groupes=('body',),epais=.014) for z in(-.031,.031)]
    y=_devant(O[-3],zc-.016); o=coquille(X,X.or_,X.bronze,.066,7); o.data.transform(M.Translation((0,y+.034,zc-.038))@M.Rotation(rad(90),4,'X')@M.Rotation(0,4,'Z')); O.append(lie(o,arm,'pelvis'))
    A['outils']={'trident':trident_(X,2.02,X.or_,X.lame,r=.0185,e=1.12)}; A['O']=O; return A
def _devant(o,z,x=0.,rayon=.03): V_=np.array([v.co for v in o.data.vertices]); k=(np.abs(V_[:,2]-z)<rayon)&(np.abs(V_[:,0]-x)<rayon*1.3); return float(V_[k,1].min()) if k.any() else float(V_[:,1].min())
