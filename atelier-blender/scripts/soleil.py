# soleil.py : l'armée des Solariens. Lin plissé, bronze doré, faïence bleue : le némès rayé, le large collier de perles, le pagne à devanteau, l'épée courbe.
# D'abord les pièces communes, puis chaque troupe à pied (les montures : soleil_montures.py, les engins : engins_peuples.py).
from troupes_ligues import *; from mages import *; from mages import nzv,lie_; from mages2 import ceinture_m,cousu,cape_m,mantelet_,robe_longue,corsage_,pan_,pose_,T_ab2,bas_; from troupes_ligues import _devant; from tenues import _joint; from pretresse import robe_,_plus_proches,drape_ferme
from math import sin,cos,pi
import visages,tenues
from coiffes import Tour,bandeau_,cercle_or,calotte_,pelerine_
# raies du némès par mètre : fines comme sur l'image de référence pour un portrait (RAIES_FINES=1) ; deux fois plus larges sur le terrain,
# où un homme fait quatre-vingt-dix points de haut : fines, elles s'y fondaient en gris et le bleu du camp avec elles
FINES=os.environ.get('RAIES_FINES')=='1'; RAIES,RONDS,PART=(21,3.25,.5) if FINES else (10,2.25,.62)
BRO=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'broderies')
PEAU=(.315,.130,.062)      # une peau cuivrée par le soleil
# ---- les matières
def attr(t,nom): a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name=nom; return a.outputs['Fac']
def raye_(nom,c1,c2,n=1.,part=.5,metal=False):
    """une étoffe rayée : l'attribut « raie » compte les raies (une bande de chaque couleur par unité), les liserés sont tissés un peu en creux"""
    m,t,p=nt(nom); q=lambda c,f:tuple(min(1,x*f) for x in c); x=mth(t,'FRACT',mth(t,'MULTIPLY',mth(t,'ADD',attr(t,'raie'),50.),n)); u=bruitr(t,5,4,rug=.6); k1=ramp(t,u,[(.30,q(c1,.72)),(.52,c1),(.76,q(c1,1.25))]); k2=ramp(t,u,[(.30,q(c2,.70)),(.52,c2),(.76,q(c2,1.22))])
    d=mth(t,'ABSOLUTE',mth(t,'SUBTRACT',x,part/2)); w=plage(t,d,part/2-.02,part/2+.02,0,1); k=mixc(t,w,k1,k2); bord=mth(t,'ABSOLUTE',mth(t,'SUBTRACT',d,part/2)); k=mixc(t,plage(t,bord,.0,.055,.55,0),k,q(c1,.25)); fil=trame_(t,.0026); k=mixc(t,plage(t,fil,-.6,.6,.15,0),k,q(c1,.5)); g=t.nodes.new('ShaderNodeNewGeometry'); k=mixc(t,plage(t,g.outputs['Pointiness'],.44,.495,.5,0),k,q(c1,.3)); k=dessus(t,k,tuple(min(1,x*1.15+.02) for x in c2),.10 if FINES else .015)
    L(t,creuse(t,k,.05,.60,q(c1,.18)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.90; p.inputs['Specular IOR Level'].default_value=.10   # mate : plus lustrée, le soleil la délavait
    if metal: L(t,mth(t,'MULTIPLY',mth(t,'SUBTRACT',1.,w),.0),p.inputs['Metallic'])
    relief(t,p,(plage(t,bord,0,.09,0,1),.55,.0026),(bruitr(t,30,3,(1,1,.6)),.25,.003),(fil,.15,.0005)); return m
def perles_(nom='perles',n=62,cy=.02):
    """le large collier : des rangs de perles de faïence et d'or ; l'attribut « raie » (0 au cou, 1 au bord) dit le rang, le tour se compte autour du cou"""
    m,t,p=nt(nom); a,_=_tour_(t,cy); s=attr(t,'raie'); R=7; v=mth(t,'MULTIPLY',s,float(R)); r=mth(t,'FLOOR',v); fv=mth(t,'FRACT',v); fu=mth(t,'FRACT',mth(t,'ADD',mth(t,'MULTIPLY',a,n/(2*pi)),mth(t,'MULTIPLY',mth(t,'MODULO',r,2.),.5)))
    OR,BL,TU,RO=(.86,.52,.16),(.012,.080,.46),(.020,.36,.40),(.46,.040,.020); co=t.nodes.new('ShaderNodeValToRGB'); e=co.color_ramp; e.interpolation='CONSTANT'; L(t,mth(t,'DIVIDE',mth(t,'ADD',r,.5),float(R)),co.inputs[0]); cs=[OR,BL,OR,TU,BL,OR,OR]
    while len(e.elements)<R: e.elements.new(.5)
    for i,c in enumerate(cs): e.elements[i].position=i/R; e.elements[i].color=(*c,1)
    x=mth(t,'MULTIPLY',mth(t,'SUBTRACT',fu,.5),2.); y=mth(t,'MULTIPLY',mth(t,'SUBTRACT',fv,.5),2.); d=mth(t,'ADD',mth(t,'POWER',mth(t,'ABSOLUTE',x),2.6),mth(t,'POWER',mth(t,'ABSOLUTE',y),3.4)); k=mixc(t,plage(t,d,.55,.95,0,1),co.outputs[0],(.030,.016,.010)); k=mixc(t,plage(t,bruitr(t,40,3),.40,.70,0,.35),k,(.10,.07,.05))
    L(t,creuse(t,k,.03,.5,(.02,.012,.01)),p.inputs['Base Color']); est=mth(t,'ADD',mth(t,'LESS_THAN',r,.5),mth(t,'ADD',mth(t,'COMPARE',r,3.),mth(t,'GREATER_THAN',r,5.5))); [n_ for n_ in t.nodes if n_.type=='MATH' and n_.operation=='COMPARE'][-1].inputs[2].default_value=.1; L(t,est,p.inputs['Metallic']); p.inputs['Roughness'].default_value=.24; p.inputs['Coat Weight'].default_value=.35; p.inputs['Coat Roughness'].default_value=.08; relief(t,p,(plage(t,d,.0,.95,1,0),.85,.0055)); return m
def _tour_(t,cy):
    s=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,repos_(t),s.inputs[0]); return mth(t,'ARCTAN2',mth(t,'SUBTRACT',s.outputs[1],cy),s.outputs[0]),s.outputs[2]
def lin_plisse(nom='plisse',c=(.78,.735,.64),n=74,sale=(.62,(.40,.31,.20))):
    """le lin blanc à petits plis repassés, comptés autour du corps ; ils s'écrasent un peu, jamais tout droits"""
    m,t,p=nt(nom); q=lambda f:tuple(min(1,x*f) for x in c); a,z=_tour_(t,-.01); w=mth(t,'MULTIPLY',mth(t,'SUBTRACT',bruitr(t,3.5,2,(1,1,.8)),.5),.55); f=mth(t,'FRACT',mth(t,'ADD',mth(t,'MULTIPLY',a,n/(2*pi)),w)); u=bruitr(t,4,4,rug=.6); k=ramp(t,u,[(.30,q(.82)),(.52,c),(.76,q(1.12))]); k=mixc(t,plage(t,f,.0,.22,.80,0),k,(c[0]*.34,c[1]*.30,c[2]*.30)); k=mixc(t,plage(t,f,.70,.98,0,.45),k,q(1.18))
    g=t.nodes.new('ShaderNodeNewGeometry'); k=mixc(t,plage(t,g.outputs['Pointiness'],.44,.495,.55,0),k,(c[0]*.38,c[1]*.34,c[2]*.35))
    if sale: s_=t.nodes.new('ShaderNodeMath'); s_.operation='MULTIPLY'; L(t,plage(t,z,sale[0]-.10,sale[0]+.12,1,0),s_.inputs[0]); L(t,plage(t,bruitr(t,14,3),.35,.6,.15,.80),s_.inputs[1]); k=mixc(t,s_.outputs[0],k,sale[1])
    L(t,creuse(t,k,.055,.55,(c[0]*.25,c[1]*.21,c[2]*.20)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.86; p.inputs['Specular IOR Level'].default_value=.20; p.inputs['Subsurface Weight'].default_value=.05; relief(t,p,(f,.75,.0060),(trame_(t,.0026),.16,.0005)); return m
def vache_(nom='vache'):
    """la peau de bœuf tachée des boucliers : poil court, taches brunes au bord net"""
    m,t,p=nt(nom); n=bruitr(t,5.5,3,rug=.45); k=mixc(t,plage(t,n,.505,.525,0,1),(.62,.55,.44),(.105,.040,.018)); po=bruitr(t,95,3,(1,1,.18)); k=mixc(t,plage(t,po,.35,.70,.40,0),k,(.16,.10,.06)); L(t,creuse(t,k,.05,.6,(.05,.03,.02)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.75; relief(t,p,(po,.45,.0025),(bruitr(t,14,3),.3,.004)); return m
def broderie_(nom,f,trame=True,vieux=1.):
    """une étoffe brodée d'or, relevée sur l'image des tenues (soleil_broderies.py) ; l'attribut « bro » (u, v) dit où l'on est dans le motif"""
    m,t,p=nt(nom); a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='bro'; I=[]
    for k in('','-rel'):
        i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(f'{BRO}/{f}{k}.png',check_existing=True); i.extension='EXTEND'; i.interpolation='Cubic'; L(t,a.outputs['Vector'],i.inputs[0]); I.append(i)
        if k: i.image.colorspace_settings.name='Non-Color'
    s=t.nodes.new('ShaderNodeSeparateColor'); L(t,I[1].outputs[0],s.inputs[0]); k=mixc(t,plage(t,bruitr(t,6,4),.40,.75,0,.22*vieux),I[0].outputs[0],(.03,.03,.06)); L(t,creuse(t,k,.05,.55,(.02,.015,.02)),p.inputs['Base Color']); L(t,plage(t,s.outputs[1],.2,.8,0,.72),p.inputs['Metallic']); L(t,plage(t,s.outputs[1],.2,.8,.80 if trame else .48,.36),p.inputs['Roughness']); h=[(s.outputs[0],.75,.0050)]
    if trame: h.append((trame_(t,.0026),.16,.0005))
    relief(t,p,*h); return m
def veine_(nom='veine',c=(.020,.018,.019),o_=(.86,.54,.17)):
    """une laque noire que des fêlures d'or parcourent"""
    m,t,p=nt(nom); v=t.nodes.new('ShaderNodeTexVoronoi'); v.feature='DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value=9.; w=t.nodes.new('ShaderNodeVectorMath'); w.operation='ADD'; n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=16; L(t,repos_(t),n.inputs['Vector']); q=t.nodes.new('ShaderNodeVectorMath'); q.operation='SCALE'; q.inputs[3].default_value=.05; L(t,n.outputs['Color'],q.inputs[0]); L(t,repos_(t),w.inputs[0]); L(t,q.outputs[0],w.inputs[1]); L(t,w.outputs[0],v.inputs['Vector'])
    k=mth(t,'MULTIPLY',plage(t,v.outputs['Distance'],.018,.040,1,0),plage(t,bruitr(t,5,3),.50,.60,0,1)); u=bruitr(t,9,4); b=ramp(t,u,[(.28,tuple(x*.5 for x in c)),(.52,c),(.76,tuple(x*2.4 for x in c))]); b=usure(t,b,tuple(x*3.5+.02 for x in c),.7); L(t,creuse(t,mixc(t,k,b,o_),.05,.6,(.004,.004,.004)),p.inputs['Base Color']); L(t,k,p.inputs['Metallic']); p.inputs['Roughness'].default_value=.34; p.inputs['Coat Weight'].default_value=.25; relief(t,p,(k,.6,.0030),(bruitr(t,30,3),.25,.003)); return m
def ecailles_u(nom,c):
    """des écailles rangées selon l'attribut « bro » (rang en travers, rang en long) : pour les manches"""
    m,t,p=nt(nom); a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='bro'; s=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,a.outputs['Vector'],s.inputs[0]); u,v=s.outputs[0],s.outputs[1]; r=mth(t,'FLOOR',v); fv=mth(t,'FRACT',v); fu=mth(t,'ABSOLUTE',mth(t,'SUBTRACT',mth(t,'FRACT',mth(t,'ADD',u,mth(t,'MULTIPLY',mth(t,'MODULO',r,2.),.5))),.5)); k=mth(t,'SUBTRACT',fv,mth(t,'MULTIPLY',mth(t,'POWER',mth(t,'MULTIPLY',fu,2.),2.5),.45))
    q=lambda f:tuple(min(1,x*f) for x in c); co=ramp(t,k,[(0,q(.08)),(.06,q(.10)),(.14,q(1.25)),(.45,q(.95)),(.95,q(.35))]); co=mixc(t,plage(t,bruitr(t,6,3),.35,.65,.35,0),co,q(.45)); L(t,creuse(t,co,.05,.8,q(.08)),p.inputs['Base Color']); p.inputs['Metallic'].default_value=.9; p.inputs['Roughness'].default_value=.34; bosse(t,p,plage(t,k,0,.5,0,1),.9,.010); return m
def matieres_soleil(X):
    matieres_mages(X); X.chair=chair('chair_s',PEAU); X.or_=metal_('or_s',(.90,.555,.165),.22,.30,vieux=.7); X.bronze=metal_('bronze_s',(.74,.42,.13),.26,.38,patine=(.12,.115,.055)); X.ecailles=ecailles_('ecailles_s',(.74,.43,.13),.050); X.ecailles_m=ecailles_u('ecailles_m',(.74,.43,.13)); X.veine=veine_(); X.b_pagne=broderie_('b_pagne','pagne'); X.b_etole=broderie_('b_etole','etole'); X.b_ecu=broderie_('b_ecu','ecu',False); X.cuirn=cuir_('cuirn_s',(.040,.018,.010),.48,.5,.7)
    X.cristal=m_uni('faience',(.018,.36,.44),.10,0,.10); X.rouge_=m_uni('cornaline',(.42,.030,.014),.14,0,.10); X.noir_=cuir_('noir_l',(.010,.009,.010),.30,.5,.3)
    X.plisse=lin_plisse(); X.nemes=raye_('nemes',BLEU,(.86,.53,.15),part=PART); X.perles=perles_(); X.vache=vache_(); X.lin2=etoffe('lin2',(.74,.69,.58),1.,sale=(.55,(.38,.30,.19))); X.bordeaux=etoffe('bordeaux',(.21,.022,.018),1.); X.brulure=X.or_
    X.cheveux=poil_('jais',(.014,.010,.010)); X.equipe=[X.bleu,X.manteau,X.nemes,X.b_pagne,X.b_etole,X.b_ecu]; return X
# ---- le corps
def corps_sol(X,muscle=.80,poids=.40,ref='soldat',sexe='male',tete=1.12,nue=True,gain=(.60,.46,.36),**k):
    """un corps cuivré ; la tête vient de l'image de référence, ramenée à la même peau"""
    A=anatomie(muscle,poids,.75,sexe=sexe,**k); grossir(A,'head',tete); [grossir(A,'hand_'+c,1.20) for c in 'lr']; A['tete']=tete
    if ref and visages.ACTIF: visages.prend(A,ref); A['vis']['nue']=nue; X.chair=visages.peau_ref(X.chair,A,nue,gain=None if ref.startswith('sol') else gain)
    squelette(A); B=A['B']; A['mes']=dict(ep=B['upperarm_l'][0][2],zc=float(B['spine_01'][0][2])+.030,po=float(B['spine_03'][0][2])); return A
def peau_s(A,X,tunique=False):
    """la peau ; sous une tunique, sans le dos ni la poitrine : le bras en travers, une omoplate perçait le lin"""
    return [peau(A,'peau',lambda C,D:~((tors_(D)>.70)&(C[:,2]>1.02)&(C[:,2]<1.40)&(np.abs(C[:,0])<.165)) if tunique else C[:,2]>-1,X.chair)]
SANGLE=(.87,0,.49)     # l'inclinaison d'une bandoulière : au ras du cou ; plus couchée, elle passait sur le bras et s'étirait avec lui
def raies(o,v): o.data.attributes.new('raie','FLOAT','POINT').data.foreach_set('value',np.asarray(v,'f4').ravel()); return o
def _poids(o,f):
    """les poids d'une pièce souple, point par point : f(point) -> {os: part}"""
    G={}
    for i,v in enumerate(o.data.vertices):
        for b,w in f(np.array(v.co)).items():
            if w>.01: G.setdefault(b,o.vertex_groups.get(b) or o.vertex_groups.new(name=b)).add([i],float(w),'REPLACE')
    return o
# ---- la coiffe rayée du pharaon
def nemes_(A,X,mat=None,uraeus=True,bord=None,long_=.215,d=.010,natte=True,penche=-6,zf=.052,flanc=.205,pans=True,av=0.,sur=()):
    """le némès : la calotte serrée sur le crâne, les ailes qui s'évasent derrière les oreilles, les deux pans rayés sur la poitrine, la natte dans le dos"""
    mat=mat or X.nemes; bord=bord or X.or_; arm=A['arm']; t=Tour(A,penche); m=72; an=np.linspace(0,2*pi,m+1)[:-1]; G=[]; ra=[]; n=16; H=t.zt-.001-zf
    for i in range(n):
        s=i/(n-1); h=zf+H*sin(s*pi/2); r=np.array([t.peau(a,min(h,t.zt-.0015)) for a in an])
        for _ in range(3): r=.25*np.roll(r,1)+.5*r+.25*np.roll(r,-1)
        if s<=.67: haut=r/cos(s*pi/2)
        else: r=haut*cos(s*pi/2)*1.01+.0004   # au sommet, un dôme régulier : la mesure du crâne y est trop irrégulière, l'étoffe se repliait
        r=r+d*cos(s*pi/2); G.append([(cos(a)*k,sin(a)*k,h+(d+.005)*sin(s*pi/2)) for a,k in zip(an,r)]); ra.append([(RONDS*min(1.,sin(s*pi/2)/.975)+.8*max(0,sin(a))**2*(1-s)*min(1.,(1-s)/.35)) for a in an])
    c=raies(grille('nemes-calotte',G,mat),ra); O=[c]
    # le voile : du bandeau aux épaules, ouvert devant ; u fait le tour par derrière, v descend
    nu,nv=49,26; zb=-.200; ep=float(A['mes']['ep']-t.c.z); G=[]; ra=[]; yr=t.q['ry']
    for j in range(nv):
        v=j/(nv-1); z=zf+(zb-zf)*v; a0=rad(np.interp(z,(-.20,-.13,-.075,-.045,.030,zf),(-34,-30,2,17,21,6))); l=[]; q=[]
        w=np.interp(z,(-.20,-.165,-.110,-.050,.010,zf),(flanc*.95,flanc,flanc*.93,flanc*.72+.018,t.lx+.040,t.lx+d)); yb=np.interp(z,(-.20,-.10,0,zf),(.128,.124,yr+.026,t.peau(pi/2,zf)+d))
        for i in range(nu):
            u=i/(nu-1); a=a0+(pi-2*a0)*u; ex=abs(cos(a))**.80*(1 if cos(a)>0 else -1); x=w*ex; y=yb*(max(0,sin(a))**.85 if sin(a)>0 else -abs(sin(a))**1.0*.9); k=float(st(zf-z,0,.030)); r0=t.peau(a,max(z,.045))+d; p=np.array([cos(a)*r0,sin(a)*r0])*(1-k)+np.array([x,y])*k; r1=np.hypot(*p); rmin=(t.peau(a,z)+.010) if z>-.11 else 0
            if r1<rmin: p*=rmin/r1
            l.append((p[0],p[1],z-.010*k*abs(cos(a))**3)); q.append(-(zf-z)*RAIES+1.2*abs(cos(a))**2*k)
        G.append(l); ra.append(q)
    o=raies(grille('nemes-voile',G,mat,False),ra); O.append(o); bords=[[G[j][i] for j in range(nv)] for i in(0,nu-1)]
    # les deux pans, posés sur la poitrine
    t.pose(O); B=[[tuple(t.T@V(p)) for p in l] for l in bords]; P=A['P']; bv=BVH_(A); L_=[]; bs=appui(sur)
    for s,b in((1,B[0]),(-1,B[1])) if pans else ():
        hx,hy,hz=b[-7]; z1=float(t.c.z)-.115; G=[]; ra=[]; k_=20
        for j in range(k_):
            v=j/(k_-1); z=z1-long_*v; xc=s*(.112-.020*v); w_=.034+.008*v; l=[]
            for i in range(9):
                e=i/4-1; x=xc+e*w_; h=bv.ray_cast(V((x,-.9,z)),V((0,1,0))); y=(h[0][1] if h[0] is not None else -.05)-.030-av-.004*(1-e*e); y=min(y,devant_(bs,x,z,0.)-.011) if bs else y; f=float(st(v,0,.30)); l.append((x*(1) if v>.0 else x,y*f+(min(hy,-.02)-.012+.010*e*s)*(1-f)+.0,z))
            G.append(l); ra.append([v*long_*RAIES+.10*abs(i/4-1) for i in range(9)])
        for _ in range(3):   # pas de marche d'un rang à l'autre
            Y=np.array([[p[1] for p in l] for l in G]); Y[1:-1]=np.minimum(Y[1:-1],(Y[:-2]+Y[2:])/2); G=[[(p[0],y,p[2]) for p,y in zip(l,ys)] for l,ys in zip(G,Y)]
        L_.append(raies(grille('nemes-pan',G if s>0 else [l[::-1] for l in G],mat,False),ra if s>0 else [l[::-1] for l in ra])); L_.append(maille(tube('bord-pan',[G[-1][i] for i in range(9)],.0046,bord,res=2)))
    if natte:
        zt=float(t.c.z)-.175; y0=float(t.c.y)+.112; G=[]; ra=[]
        for j in range(16):
            v=j/15; z=zt-.27*v; r=(.044-.010*v)*(1+.05*sin(v*70)); h=bv.ray_cast(V((0,.9,z)),V((0,-1,0))); y=max((h[0][1] if h[0] is not None else .08)+.036,y0-.02*v); G.append([(cos(a)*r*1.15,y+sin(a)*r*.62,z) for a in np.linspace(0,2*pi,19)[:-1]]); ra.append([v*.27*RAIES]*18)
        L_.append(raies(grille('nemes-natte',G,mat),ra)); L_.append(maille(tube('noue-natte',G[-1],.0050,bord,ferme=True,res=2)))
    zc_=float(t.c.z); po=lambda q:(lambda k:{'head':1-k,'spine_03':k})(float(st(zc_-.045-q[2],0,.13)))
    o.modifiers.new('e','SOLIDIFY').thickness=.006; o.modifiers['e'].offset=0; out=[lie(c,arm,'head')]
    for x in [o]+L_:
        if 'pan' in x.name.split('.')[0] or 'natte' in x.name:
            if x.name.startswith('nemes'): e=x.modifiers.new('e','SOLIDIFY'); e.thickness=.007; e.offset=0
        a=x.data.attributes.get('repos') or x.data.attributes.new('repos','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.array([v.co for v in x.data.vertices],'f4').ravel()); _poids(x,po); md=x.modifiers.new('os','ARMATURE'); md.object=arm; md.use_deform_preserve_volume=True
        if x.name.startswith('nemes'): x.modifiers.move(x.modifiers.find('os'),0)
        [setattr(f,'use_smooth',True) for f in x.data.polygons]; out.append(x)
    # le bandeau d'or et le cobra dressé
    n_=64; an,r,_=t.cercle(zf,d+.001,n_); cs=[grille('bandeau-or',[[(cos(a)*(k+e),sin(a)*(k+e),zf+h) for a,k in zip(an,r)] for h,e in((-.0135,.0),(-.0130,.0040),(.0060,.0045),(.0065,.0))],bord)]
    if uraeus: y=-float(r[48])-.004; cs+=[tube('cobra',[(0,y+.030,zf+.080),(0,y+.004,zf+.055),(.004,y-.004,zf+.034),(-.003,y-.007,zf+.016),(0,y-.013,zf+.036),(0,y-.020,zf+.058),(0,y-.034,zf+.064)],lambda u:.0055+.0030*sin(pi*u)-.002*u,bord,res=2),boule_('capuchon',(0,y-.014,zf+.036),.0165,bord,(1.05,.34,1.45),3),boule_('ecu',(0,y-.0195,zf+.036),.0095,X.cristal,(.9,.35,1.4),2)]
    out+=[lie(o_,arm,'head') for o_ in t.pose([maille(x) if x.type!='MESH' else x for x in cs])]; A['coiffe']=(t,zf); return out
def BVH_(A):
    from mathutils.bvhtree import BVHTree; return BVHTree.FromPolygons([V(p) for p in A['P']],[f for g,f in A['F'] if g=='body'])
def collier_(A,X,bas=.082,d=.012,mat=None):
    """le large collier de perles, posé sur les épaules"""
    m=88; n=20; o=pelerine_(A,mat or X.perles,A['mes']['ep'],bas,d,n,m,'ousekh',.105); raies(o,np.repeat(np.linspace(0,.999,n),m)); return [o]
# ---- le corps vêtu
def plastron_(A,X,mat=None,bord=None,col=1.480,bas=1.03,d=.030):
    mat=mat or X.ecailles; bord=bord or X.or_; O=[peau(A,'cuirasse',lambda C,D:(tors_(D)>.45)&(C[:,2]>.98),mat,lambda Q:d+.006*st(Q[:,2],1.15,1.30),1,.010,[((k*.172,0,1.36),(-k,0,.12)) for k in(1,-1)]+[((0,0,col),(0,-.42,-1)),((0,0,bas),(0,0,1))],lisse=2,groupes=('helper-tights',))]
    return O
def tunique_s(A,X,mat=None,zc=None,bord=None,k=.42,bas=.70,col=1.49):
    from mages2 import tunique_m; return tunique_m(A,X,mat or X.lin2,zc or A['mes']['zc'],bord,k,bas,col)
def shendyt(A,X,zc=None,bas=.660,mat=None,bord=None,evase=.10,amp=.055,d=.020,croise=True):
    """le pagne de lin plissé : un tour complet, un second pan croisé plus court par-dessus"""
    zc=zc or A['mes']['zc']; mat=mat or X.plisse; q=lambda C,D:C[:,2]>.40; O=[]
    J=lambda z0,mt,d_,cut=():peau(A,'jupe',q,mt,d_,1,.006,[((0,0,z0),(0,0,1)),((0,0,zc+.02),(0,0,-1))]+list(cut),lisse=3,forme=jupe_(zc,amp,evase,9),groupes=('helper-skirt',)); O.append(J(bas,mat,d))
    if croise: O.append(peau(A,'basque',q,mat,d+.012,1,.006,[((0,0,bas+.105),(.42,0,1)),((0,0,zc+.02),(0,0,-1))],lisse=3,forme=jupe_(zc,amp,evase+.03,9),groupes=('helper-skirt',)))
    if bord and bord is not mat: O.append(peau(A,'jupe',q,bord,d+.003,1,.006,[((0,0,bas-.022),(0,0,1)),((0,0,bas+.008),(0,0,-1))],lisse=3,forme=jupe_(zc,amp,evase,9),groupes=('helper-skirt',)))
    return O
def devanteau(A,X,zc=None,bas=.600,mat=None,bord=None,demi=.075,d=.046,motif=True):
    """le pan de devant, en trapèze, du bleu du camp, bordé d'or, un soleil dessus"""
    zc=zc or A['mes']['zc']; mat=mat or X.manteau; bord=bord or X.or_; f=lambda k,e:lambda C,D:(C[:,2]>.36)&(C[:,1]<0)&(np.abs(C[:,0])<.24); ci=lambda w:[((k*w,0,zc),(-k,0,-.13)) for k in(1,-1)]; fo=jupe_(zc,.030,.12,7,.42); O=[]
    O.append(peau(A,'pagne',f(0,0),mat,d,1,.008,[((0,0,bas),(0,0,1)),((0,0,zc+.01),(0,0,-1))]+ci(demi),lisse=4,forme=fo,groupes=('helper-skirt',)))
    O.append(peau(A,'galon-pagne',f(0,0),bord,d+.004,1,.008,[((0,0,bas-.020),(0,0,1)),((0,0,bas+.012),(0,0,-1))]+ci(demi),lisse=4,forme=fo,groupes=('helper-skirt',)))
    if motif:
        bv=arbre(O[0]); z=bas+.115; h=bv.ray_cast(V((0,-1,z)),V((0,1,0)))
        if h[0] is not None: n=np.array(h[1]); n=n if n[1]<0 else -n; w=bas_(A)(np.array([0,-.15,z])); O.append(cousu(soleil_(np.array(h[0])+n*.006,n,.040,bord,X.rouge_),A,w))
    return O
def soleil_(p,n,r,mat,coeur=None,rayons=12):
    """un disque d'or et ses rayons, à plat sur une surface ; « etoile » pour qu'il suive son étoffe"""
    p,n=P3(*p),nzv(n); u=nzv(np.cross((0,0,1),n)) if abs(n[2])<.95 else P3(1,0,0); v=np.cross(n,u); O=[objet('t',[tuple(p+n*.010)]+[tuple(p+(u*cos(a)+v*sin(a))*r*(1. if i%2==0 else .62)+n*.003) for i,a in enumerate(np.linspace(0,2*pi,rayons*2+1)[:-1])],[(0,1+i,1+(i+1)%(rayons*2)) for i in range(rayons*2)],mat,False)]
    c=boule_('c',(0,0,0),r*.46,coeur or mat,(1,1,.32),3); T_=np.eye(4); T_[:3,0],T_[:3,1],T_[:3,2],T_[:3,3]=u,v,n,p+n*.008; c.data.transform(M(T_.tolist())); return _joint('etoile',O+[c])
def ceinture_s(A,X,zc=None,d=.050,mat=None,larg=.066,boucle=True):
    zc=zc or A['mes']['zc']; gd=lambda C,D:(C[:,2]>zc-.12)&(C[:,2]<zc+.14)&(np.abs(C[:,0])<.28); O=[bande(A,'ceinture',(0,0,zc+.018),(0,.06,1),larg,mat or X.bleu,d,gd,epais=.010,lisse=1)]; yb=_devant(O[0],zc+.014); O+=[bande(A,'jonc',(0,0,zc+.018+z),(0,.06,1),.013,X.or_,(lambda Q:d(Q)+.005) if callable(d) else d+.005,gd,epais=.009,lisse=1) for z in(-larg*.46,larg*.46)]
    if boucle: # un scarabée ailé, d'or et de faïence
        c=[boule_('rosace',(0,yb-.012,zc+.012),.030,X.or_,(1.05,.45,1.25),3),boule_('gemme',(0,yb-.022,zc+.008),.021,X.cristal,(1,.55,1.25),3)]+[objet('aile',[(s*.020,yb-.010,zc+.030),(s*.085,yb-.004,zc+.044),(s*.092,yb-.002,zc+.022),(s*.020,yb-.010,zc-.006)],[(0,1,2,3)],X.or_,False) for s in(1,-1)]
        for o in c[2:]: o.modifiers.new('e','SOLIDIFY').thickness=.007
        O+=[lie(maille(o),A['arm'],'pelvis') for o in c]
    return O
def anneaux(A,X,bras=True,poignets=True,mat=None):
    """bracelets d'or et de faïence, au bras et au poignet"""
    B=A['B']; O=[]; mat=mat or X.or_
    for c in 'lr':
        if bras: a,b=np.array(B['upperarm_'+c][0]),np.array(B['upperarm_'+c][1]); g=(lambda c:lambda C,D:D['upperarm_'+c]>.5)(c); O+=[bande(A,'bracelet',a*(1-k)+b*k,b-a,l,mt,d,g,groupes=('body',),epais=.006) for k,l,mt,d in((.50,.044,mat,.008),(.50,.018,X.cristal,.0115))]
        if poignets: g=bras_av(c); p,e,l=avantbras(A,c,.70,.95); O.append(bande(A,'brassard',p,e,l,mat,.008,g,groupes=('body',),epais=.006)); O+=[bande(A,'filet',p+e*l*k,e,.013,mt,.0125,g,groupes=('body',),epais=.004) for k,mt in((-.28,X.cristal),(.0,X.rouge_),(.28,X.cristal))]
    return O
def sandales(A,X,lacets=False,mat=None):
    mat=mat or X.cuir; O=[bande(A,'semelle',(0,0,.008),(0,0,1),.036,X.semelle,.014,lambda C,D:C[:,2]<.10,groupes=('body',),epais=.0,forme=sol_)]+[bande(A,'bride',(0,y,z),nn,.022,mat,.007,lambda C,D:C[:,2]<.16,groupes=('body',),epais=.006) for y,z,nn in((-.075,.070,(0,.75,.66)),(-.035,.095,(0,.5,.86)),(.015,.105,(0,.12,1)))]
    if lacets: O+=[bande(A,'lacet',(0,-.01,z),(0,s*.42,1),.017,mat,.0065,lambda C,D:pied_(C,D)&(C[:,2]>.10),groupes=('body',),epais=.006) for z in(.175,.250,.325) for s in(1,-1)]+[bande(A,'jarretiere',(0,0,.390),(0,0,1),.026,X.or_,.008,lambda C,D:pied_(C,D)&(C[:,2]>.28),groupes=('body',),epais=.006)]
    return O
def jambieres(A,X,mat=None,haut=.485):
    """des jambières de bronze doré, une nervure devant, attachées de cuir"""
    mat=mat or X.bronze; O=[peau(A,'jambiere',lambda C,D:pied_(C,D)&(C[:,2]>.08),mat,lambda Q:.013+.007*st(-Q[:,1],.0,.05),1,.007,[((0,0,.115),(0,-.20,1)),((0,0,haut),(0,.35,-1)),((0,.030,0),(0,-1,0))],lisse=3,groupes=('body',))]
    return O+[bande(A,'filet',(0,0,z),n,.016,X.or_,.0185,lambda C,D:pied_(C,D)&(C[:,2]>.07)&(C[:,2]<.62),groupes=('body',),epais=.005) for z,n in((haut-.012,(0,-.35,1)),(.128,(0,-.20,1)))]+[bande(A,'bride',(0,0,z),(0,0,1),.020,X.cuirn,.010,lambda C,D:pied_(C,D)&(C[:,2]>.15)&(C[:,2]<.50),groupes=('body',),epais=.005) for z in(.215,.355)]
def epaulieres(A,X,mat=None,bord=None):
    from mages2 import plaques_m
    T=plaques_m(A,X,mat or X.ecailles,bord or X.or_); G=[o for o in T if o.name.split('.')[0] in('spalliere','jonc')]; jette([o for o in T if o not in G]); return G   # ses brassards ne servent pas : oubliés dans la scène, ils flottaient à côté du soldat
# ---- les armes
KH=[(47,455),(33,490),(23,530),(17.5,570),(20,612),(31,648),(49,681),(75,705)],[(75,705),(66,668),(62,640),(52,612),(43,576),(42,540),(50,505),(61,478),(62,458)]      # le dos rond, puis le creux, en points de la planche
def khepesh(X,k=.00285,lame_=None):
    """l'épée courbe des gardes : une large faucille de bronze, le tranchant au dehors (+X), poignée de cuir et pommeau d'or"""
    from scipy.interpolate import splprep,splev; g=np.array([58,446.]); z=np.array([-17,57.]); z/=np.linalg.norm(z); x=np.array([-z[1],z[0]]); lo=lambda P:[((np.array(p)-g)@x*k,(np.array(p)-g)@z*k+.050) for p in P]
    def fin(P,n): P=np.array(lo(P)); t,_=splprep(P.T,s=0,k=3); return np.stack(splev(np.linspace(0,1,n),t),1)
    n=26; d,c=fin(KH[0],n),fin(KH[1][::-1],n); m=(d+c)/2; ln=np.linspace(0,1,n); vs=[]; q=8
    for i in range(n):
        e=.0105*(1-.45*ln[i])*(1 if i<n-1 else .2); r=lambda f:d[i]*(1-f)+c[i]*f; vs+=[(*r(0.)[:1],0,r(0.)[1])]+[(r(f)[0],h*e,r(f)[1]) for f,h in((.22,.62),(.62,1.),(.92,.9))]+[(r(1.)[0],0,r(1.)[1])]+[(r(f)[0],-h*e,r(f)[1]) for f,h in((.92,.9),(.62,1.),(.22,.62))]
    fs=[(i*q+j,i*q+(j+1)%q,(i+1)*q+(j+1)%q,(i+1)*q+j) for i in range(n-1) for j in range(q)]+[tuple(range(q))]; lm=objet('lame',vs,fs,lame_ or X.lame_or,False); O=[lm]
    for s in(1,-1): O.append(tube('gorge',[(d[i][0]*.42+c[i][0]*.58,s*.0085*(1-.45*ln[i]),d[i][1]*.42+c[i][1]*.58) for i in range(2,n-4)],lambda u:.0042*(1.1-u),X.cuirn,res=2))
    return _joint('epee',O+[revolution('garde',[(.012,.038),(.026,.044),(.030,.054),(.026,.066),(.012,.074)],X.or_,18),tube('fusee',[(0,0,-.075),(0,0,.045)],lambda u:.0170+.0022*sin(u*40),X.cuirn,res=3),revolution('virole',[(.016,-.082),(.024,-.076),(.016,-.068)],X.or_,16),tube('pommeau',[(0,0,-.080),(-.004,0,-.108),(-.018,0,-.128),(-.040,0,-.132)],lambda u:.0165*(1.1-.25*u),X.or_,res=3)])
def ecu_soleil(X,h=.98,w=.47,nom='bouclier',champ=None,noir=False,rond=0):
    """le grand bouclier à tête ronde : bas droit, bord d'or riveté, champ du camp où rayonne un soleil ; normale +Z, haut +X"""
    m,n=21,27; r=w/2; hx=h/2; b=lambda y:.050*(1-(y/r)**2); haut=lambda y:(hx-r)+r*np.sqrt(max(0,1-(y/r)**2)); Y=np.sin(np.linspace(-pi/2,pi/2,m))*.9995
    def G(dz,k=0.): R=(r-k)/r; return [[((-hx+k)*(1-t)+((hx-r)+(r-k)*np.sqrt(max(0,1-y*y)))*t,y*(r-k),b(y*(r-k))+dz) for y in Y] for t in np.linspace(0,1,n)]
    g=G(.010); f=grille('face',g,champ or X.b_ecu,False); f.data.attributes.new('bro','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array([(.5-p[1]/w,(p[0]+hx)/h,0) for l in g for p in l],'f4').ravel())
    per=lambda g:[g[0][j] for j in range(m)]+[g[i][-1] for i in range(1,n)]+[g[-1][j] for j in range(m-2,-1,-1)]+[g[i][0] for i in range(n-2,0,-1)]; O=[f,grille('dos',[l[::-1] for l in G(-.012)],X.bois,False)]
    p0,p1,p2=per(G(.015)),per(G(.021,.020)),per(G(.013,.044)); O+=[grille('jante',[p0,p1,p2],X.or_),tube('cadre',per(G(.0)),.0150,X.or_,ferme=True,res=3),tube('filet',p2,.0050,X.or_,ferme=True,res=2)]
    q=np.array(per(G(.024,.022))); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[q,q[:1]],axis=0),axis=1))]; N=26; O+=[boule_('rivet',tuple(np.array([np.interp(x,d,np.r_[q[:,i],q[:1,i]]) for i in range(3)])),.0105,X.bronze,(1,1,.75),2) for x in np.linspace(0,d[-1],N+1)[:-1]]
    c=(hx-h*.474,0,b(0)+.010); O.append(revolution('astre',[(.084,.0),(.090,.006),(.086,.013),(.078,.012),(.060,.021),(.030,.028),(.001,.030)],X.or_,40)); O[-1].data.transform(M.Translation(c))
    if rond:     # un disque à la couleur du camp derrière le soleil : de face, le grand bouclier cache tout le reste
        D=lambda R,dz:[(c[0]+R*cos(a),R*sin(a),b(R*sin(a))+dz) for a in np.linspace(0,2*pi,49)[:-1]]; O+=[grille('rond',[D(rond*k/8+.001,.0112) for k in range(8,-1,-1)][::-1],X.bleu),tube('cercle',D(rond,.0115),.0070,X.or_,ferme=True,res=2)]
    if champ or noir:
        for i in range(16): a=2*pi*i/16; l=.20 if i%4==0 else .155 if i%2==0 else .115; l=min(l,(r-.050)/max(abs(sin(a)),1e-3)-.004); e=P3(cos(a),sin(a),0); u=P3(-sin(a),cos(a),0); z=lambda y:P3(0,0,b(y)+.012); K=6; q=[(.094+(l-.094)*k/K,.0125*(1-k/K)+.0004) for k in range(K+1)]; vs=[tuple(v+z(v[1])+P3(0,0,h)) for x,y_ in q for v,h in((P3(c[0],0,0)+e*x-u*y_,0),(P3(c[0],0,0)+e*x,.006*(y_/.0125)),(P3(c[0],0,0)+e*x+u*y_,0))]; O.append(objet('rayon',vs,[(k*3+j,(k+1)*3+j,(k+1)*3+j+1,k*3+j+1) for k in range(K) for j in(0,1)],X.or_,False))
    O+=[tube('poignee',[(-.085,0,b(0)-.016),(-.070,0,-.058),(.070,0,-.058),(.085,0,b(0)-.016)],.014,X.cuirn,res=2),tube('enarme',[(-.060,.150,b(.15)-.010),(-.055,.150,-.075),(0,.150,-.100),(.055,.150,-.075),(.060,.150,b(.15)-.010)],.016,X.cuirn,res=2)]; return _joint(nom,O)
def pose_x(o,dx): o=maille(o) if o.type!='MESH' else o; o.data.transform(M.Translation((dx,0,0))); return o
def armes(X): X.lame_or=metal_('lame_or',(.80,.60,.30),.18,.25,martele=.10,vieux=.4); return X
# ---- ce qui pend, ce qui brille : pans brodés, lambrequins, médaillon, astre
def jette(O): [bpy.data.objects.remove(o) for o in O]
def appui(objs): return [arbre(o) for o in objs]
def devant_(B,x,z,defaut=-.12): h=[h[0].y for h in(b.ray_cast(V((x,-1.2,z)),V((0,1,0)),1.4) for b in B) if h[0]]; return min(h) if h else defaut
def autour_(B,a,z,c=(0,0),defaut=.16):
    u=V((cos(a),sin(a),0)); r=[(V(h[0])-V((c[0],c[1],z))).dot(u) for h in(b.ray_cast(V((c[0],c[1],z))+u*.9,-u,.9) for b in B) if h[0]]; return max(r) if r else defaut
def bro_(o,uv): o.data.attributes.new('bro','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array([(u,v,0) for u,v in uv],'f4').ravel()); return o
def coud(o,A,f):
    """accroche une pièce toute faite au squelette, poids point par point"""
    o=maille(o) if o.type!='MESH' else o; a=o.data.attributes.get('repos') or o.data.attributes.new('repos','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.array([v.co for v in o.data.vertices],'f4').ravel()); _poids(o,f); m=o.modifiers.new('os','ARMATURE'); m.object=A['arm']; m.use_deform_preserve_volume=True; o.modifiers.move(o.modifiers.find('os'),0); return o
def pan_brode(A,X,B,bas,mat,w=.078,x0=0.,zh=None,ec=.016,uv=(0.,1.),evase=.10,n=9,m=22,nom='pan'):
    """un pan brodé qui tombe droit de la ceinture ; uv : la part du motif qu'on y voit (du bas vers le haut)"""
    zh=zh or A['mes']['zc']-.002; b_=bas_(A); T=np.linspace(0,1,m); X_=np.array([[x0+e*w*(1+evase*t) for e in np.linspace(-1,1,n)] for t in T]); Y=np.array([[devant_(B,x,zh+(bas-zh)*t) for x in l] for l,t in zip(X_,T)]); Y=np.minimum.accumulate(Y,0)-ec
    for _ in range(3): Y=np.minimum(Y,(np.roll(Y,1,1)+np.roll(Y,-1,1))/2) if 0 else np.c_[Y[:,:1],(Y[:,:-2]+2*Y[:,1:-1]+Y[:,2:])/4,Y[:,-1:]]
    o=drape(A,nom,[[(X_[i,j],Y[i,j],zh+(bas-zh)*T[i]) for j in range(n)] for i in range(m)],mat,lambda q:b_(np.array([q[0]*.30,q[1],q[2]])),.007); return bro_(o,[(j/(n-1),uv[1]+(uv[0]-uv[1])*T[i]) for i in range(m) for j in range(n)])
def lambrequins(A,X,B,angles,zh=None,long_=.20,dem=.047,mat=None,bord=None,ec=.012,clou=True):
    """des languettes de cuir bordées d'or, en pointe, sous la ceinture"""
    zh=zh or A['mes']['zc']-.012; O=[]; f=bas_(A); mat=mat or X.cuirn; bord=bord or X.or_; n,m=7,8
    for g in angles:
        a0=rad(g); r0=max(autour_(B,a0,zh-long_*t) for t in(0,.3,.6)); G=[]; r=0
        for i in range(m):
            t=i/(m-1); l=[]
            for j in range(n): e=j/(n-1)*2-1; a=a0+e*dem*(1+.12*t)/r0; z=zh-long_*t*(1+.16*(1-abs(e))); l.append((a,z))
            r=max(r,max(autour_(B,a,z) for a,z in l)+ec); G.append([(cos(a)*r,sin(a)*r,z) for a,z in l])
        o=grille('lambrequin',G,mat,False); e=o.modifiers.new('e','SOLIDIFY'); e.thickness=.009; e.offset=0; O.append(coud(maille(o),A,f)); O.append(coud(tube('bord-l',[G[i][0] for i in range(m)]+list(G[-1][1:-1])+[G[i][-1] for i in range(m-1,-1,-1)],.0068,bord,res=2),A,f))
        if clou: p=G[-2][n//2]; O.append(coud(boule_('clou',(p[0]*1.05,p[1]*1.05,p[2]),.0135,bord,(1,1,1),2),A,f))
    return O
def medaillon(A,X,z,y,r=.050,os_='pelvis'):
    """le disque d'or au soleil gravé, sur la boucle"""
    o=_joint('rosace',[revolution('d',[(r*1.0,0),(r*1.06,.006),(r*.98,.013),(r*.86,.010),(r*.42,.009),(r*.40,.016),(r*.22,.021),(.001,.022)],X.or_,28)]+[tube('ray',[(cos(a)*r*.48,sin(a)*r*.48,.011),(cos(a)*r*.80,sin(a)*r*.80,.0115)],lambda u:.0050*(1.1-.7*u),X.or_,res=1) for a in np.linspace(0,2*pi,13)[:-1]]); o.data.transform(M.Translation((0,y,z))@M.Rotation(pi/2,4,'X')); return lie(o,A['arm'],os_)
serre_=lambda A,d,h=.014:(lambda Q:h+(d-h)*(1-st(Q[:,2],A['mes']['zc']+.004,A['mes']['zc']+.048)))      # serrée sur la peau en haut, par-dessus le pagne en bas
def ceinture_b(A,X,zc=None,d=.050,mat=None,larg=.070,disque=.050,clous=0):
    zc=zc or A['mes']['zc']; O=ceinture_s(A,X,zc,d,mat,larg,False); y=_devant(O[0],zc+.014)
    if disque: O.append(medaillon(A,X,zc+.016,y-.012,disque))
    if clous: bv=arbre(O[0]); O+=[lie(boule_('gemme',(cos(a)*(q:=autour_([bv],a,zc+.018)+.004),sin(a)*q,zc+.018),.0095,X.or_,(1,1,1),2),A['arm'],'pelvis') for a in np.linspace(0,2*pi,clous+1)[:-1] if abs(((a-1.5*pi)+pi)%(2*pi)-pi)>.42]
    return O
def fronton(B,p): return [(x,devant_(B,x,z)-.0,z) for x,z in p]
def oiseau_(A,X,B,z=1.30,l=.165,os_='spine_03'):
    """le faucon d'or, ailes ouvertes, sur la poitrine"""
    O=[]; y=lambda x,z_,d:devant_(B,x,z_)-d
    for s in(1,-1):
        for rg,(l0,n_,dz) in enumerate(((1.,8,.0),(.62,6,.012))):
            for i in range(n_):
                t=i/(n_-1); x0=s*(.018+.050*t*l0); z0=z+.030+.035*t-dz; a=rad(74-92*t) if 0 else rad(-78+92*t); L_=l*l0*(.55+.45*t); u=np.array([s*cos(a),sin(a)*.9]); v=np.array([-u[1],u[0]])*.0115; P=[np.array([x0,z0])+v,np.array([x0,z0])+u*L_+v*.5,np.array([x0,z0])+u*L_*1.04-v*.2,np.array([x0,z0])-v]; q=objet('plume',[(p[0],y(p[0],p[1],.006+.005*rg+.001*i),p[1]) for p in P],[(0,1,2,3)[::s]],X.or_,False); q.modifiers.new('e','SOLIDIFY').thickness=.006; O.append(maille(q))
    yy=y(0,z,.008); O+=[boule_('corps',(0,yy-.004,z-.004),.024,X.or_,(.80,.55,1.9),3),boule_('tete',(0,yy-.012,z+.052),.0165,X.or_,(1,.9,1),3),tube('bec',[(0,yy-.024,z+.052),(0,yy-.036,z+.046)],lambda u:.0055*(1.1-u),X.or_,res=1),boule_('astre',(0,yy-.010,z+.084),.0165,X.rouge_,(1,.6,1),3)]+[objet('queue',[(x-.007,y(x,z-.045,.006),z-.040),(x+.007,y(x,z-.045,.006),z-.040),(x*2.0+.009,y(x*2,z-.105,.006),z-.105),(x*2.0-.009,y(x*2,z-.105,.006),z-.105)],[(0,1,2,3)],X.or_,False) for x in(-.018,0,.018)]
    return [lie(_joint('oiseau',O),A['arm'],os_)]
def manches_ecailles(A,X,mat=None,bord=None,rangs=((-.24,.10,.074),(.02,.34,.066)),ec=.030):
    """des manches courtes en deux volants d'écailles, bordées de cuir clouté"""
    O=[]; B=A['B']; mat=mat or X.ecailles_m; bord=bord or X.cuirn
    for c in 'lr':
        a,b=np.array(B['upperarm_'+c][0]),np.array(B['upperarm_'+c][1]); d=(b-a)/np.linalg.norm(b-a); l=np.linalg.norm(b-a); g=(lambda c:lambda C,D:D['upperarm_'+c]+D['clavicle_'+c]>.35)(c); h=nzv(P3(0,0,1)-d*d[2]); k_=np.cross(d,h)
        for k0,k1,e in rangs:
            f=(lambda k0,k1,e:lambda Q:e*.55+.030*st((Q-a)@d,k0*l,k1*l))(k0,k1,e); o=bande(A,'spalliere',a+d*l*(k0+k1)/2,d,l*(k1-k0),mat,f,g,groupes=('helper-tights',),epais=.010,lisse=4); Q=np.array([v.co for v in o.data.vertices])-a; t=np.arctan2(Q@k_,Q@h); bro_(o,np.stack([t*1.75,-(Q@d)/.044+.5],1)); O.append(o); O.append(bande(A,'jonc',a+d*l*(k1-.015),d,.020,bord,lambda Q,f=f:f(Q)+.004,g,groupes=('helper-tights',),epais=.009,lisse=4))
    return O
def lacees(A,X,haut=.400):
    """des sandales de cuir sombre, lacées en croix jusqu'au mollet"""
    O=sandales(A,X,False,X.cuirn); q=lambda C,D:pied_(C,D)&(C[:,2]>.10)&(C[:,2]<.56); z=np.linspace(.135,haut-.055,4); O+=[bande(A,'lacet',(s_*.125,-.01,z_),(0,s*.62,1),.017,X.cuirn,.0075,(lambda s_:lambda C,D:q(C,D)&(C[:,0]*s_>0))(s_),groupes=('body',),epais=.006) for z_ in z for s in(1,-1) for s_ in(1,-1)]
    return O+[bande(A,'jarretiere',(0,0,h),(0,0,1),.021,X.cuirn,.0085,q,groupes=('body',),epais=.007) for h in(haut,haut-.034)]
def canon(A,X,mat=None,bord=None,k0=.42,k1=.95,d=.010):
    """le canon d'avant-bras, évasé vers le coude, deux joncs"""
    from mages2 import brassards; return brassards(A,X,k0,k1,mat or X.or_,d,bord or X.or_)
def bracelets(A,X,k=.42): B=A['B']; O=[]; [O.extend([bande(A,'bracelet',a*(1-k)+b*k,b-a,.050,X.or_,.008,g,groupes=('body',),epais=.007),bande(A,'filet',a*(1-k)+b*k,b-a,.014,X.cuirn,.0125,g,groupes=('body',),epais=.003)]) for c in 'lr' for a,b,g in((np.array(B['upperarm_'+c][0]),np.array(B['upperarm_'+c][1]),(lambda c:lambda C,D:D['upperarm_'+c]>.5)(c)),)]; return O
# ---- le garde : némès, torse nu, large collier, pagne de lin, devanteau brodé, épée courbe et grand bouclier au soleil
def garde_soleil(X):
    armes(matieres_soleil(X)); A=corps_sol(X,.98,.40,'sol-soldat'); zc=A['mes']['zc']; O=peau_s(A,X); J=shendyt(A,X,bas=.590,bord=None); B=appui(J); O+=J+lambrequins(A,X,B,(-140,-40),long_=.19)+[pan_brode(A,X,B,.500,X.b_pagne,.074)]+ceinture_b(A,X)+collier_(A,X,.110)+bracelets(A,X)+canon(A,X,k0=.62)+lacees(A,X)+nemes_(A,X)+visage(A,X); A['outils']={'epee':khepesh(X),'bouclier':ecu_soleil(X)}; A['O']=O; return A
# ---- le lancier : crâne rasé, cuirasse et jupe d'écailles, manches d'écailles, baudrier clouté, lance de bronze
def corselet(A,X,mat=None,cuir=None,bas=.790,d=.026):
    """la longue cuirasse d'écailles : le buste, la jupe jusqu'aux cuisses, col et ourlets de cuir"""
    zc=A['mes']['zc']; mat=mat or X.ecailles; cuir=cuir or X.cuirn; O=plastron_(A,X,mat,cuir,1.488,zc-.02,d); O.append(peau(A,'faude',lambda C,D:C[:,2]>.5,mat,d+.004,1,.010,[((0,0,bas),(0,0,1)),((0,0,zc+.03),(0,0,-1))],lisse=2,forme=jupe_(zc,.0,.13),groupes=('helper-skirt',))); O.append(peau(A,'faude',lambda C,D:C[:,2]>.5,cuir,d+.008,1,.010,[((0,0,bas-.020),(0,0,1)),((0,0,bas+.012),(0,0,-1))],lisse=2,forme=jupe_(zc,.0,.13),groupes=('helper-skirt',)))
    O.append(bande(A,'filet-col',(0,-.02,1.462),(0,-.42,-1),.046,cuir,d+.012,lambda C,D:(tors_(D)>.4)&(C[:,2]>1.30)&(np.abs(C[:,0])<.19),epais=.010,lisse=4)); return O
def houppe_(X,z,l=.235,r=.052):
    """la houppe d'étoffe du camp, nouée sous le fer : la même de tous les côtés, elle se voit quand la lance est couchée"""
    m=36; T=np.linspace(0,1,9); G=[[(cos(a)*k,sin(a)*k,z-l*t*(1+.10*sin(a*6+1))) for a in np.linspace(0,2*pi,m+1)[:-1] for k in[(.021+(r-.021)*min(1,t*1.9)**.7*(1-.16*max(0,t-.6)/.4))*(1+.20*t*sin(a*9))]] for t in T]
    o=grille('houppe',G,X.bleu); e=o.modifiers.new('e','SOLIDIFY'); e.thickness=.006; e.offset=0; return _joint('houppe',[maille(o),tube('lien',[(cos(a)*.024,sin(a)*.024,z-.012) for a in np.linspace(0,2*pi,17)[:-1]],.0075,X.or_,ferme=True,res=2)])
def lance_soleil(X,l=2.20):
    """hampe sombre, viroles d'or, un long fer de bronze en feuille à nervure"""
    f=[(-.012,l-.36),(-.030,l-.31),(-.046,l-.235),(-.038,l-.13),(-.018,l-.045),(0,l),(.018,l-.045),(.038,l-.13),(.046,l-.235),(.030,l-.31),(.012,l-.36)]; n=len(f); vs=[(x,0,z) for x,z in f]+[(0,s*e,z) for s in(-1,1) for z,e in((l-.36,.013),(l-.235,.015),(l-.10,.010))]; O=[]
    for s,b in((-1,n),(1,n+3)): L_=[(0,1,b),(1,2,b+1,b),(2,3,b+1),(3,4,b+2,b+1),(4,5,b+2)]; R_=[(10,9,b),(9,8,b+1,b),(8,7,b+1),(7,6,b+2,b+1),(6,5,b+2)]; O.append(objet('fer',vs,[x[::s] for x in L_]+[x[::-s] for x in R_],X.bronze,False))
    O+=[tube('hampe',[(0,0,z) for z in np.linspace(.06,l-.40,12)],.0165,X.bois,res=3),revolution('talon',[(.001,-.004),(.014,.0),(.021,.03),(.024,.12),(.022,.17),(.017,.18)],X.or_,16),revolution('douille',[(.019,l-.52),(.027,l-.505),(.022,l-.49),(.022,l-.46),(.028,l-.445),(.022,l-.43),(.018,l-.36),(.012,l-.33)],X.or_,16),tube('poignee',[(0,0,z) for z in np.linspace(.86,1.22,9)],lambda u:.0195+.002*sin(u*70),X.cuirn,res=3),houppe_(X,l-.515)]; return _joint('lance',O)
def baudrier_clous(A,X,B,bas=.60,w=.052,mat=None):
    """le pan de cuir clouté qui pend devant"""
    p=pan_brode(A,X,B,bas,mat or X.cuirn,w,ec=.014,evase=.12,nom='sangle'); f=bas_(A); G=[tuple(v.co) for v in p.data.vertices]; n=9; m=22; g=lambda q:f(np.array([q[0]*.30,q[1],q[2]])); O=[p,coud(tube('bord-s',[G[i*n] for i in range(m)]+G[(m-1)*n+1:m*n-1]+[G[i*n+n-1] for i in range(m-1,-1,-1)],.0058,X.or_,res=2),A,g)]
    return O+[coud(boule_('clou',(G[i*n+j][0],G[i*n+j][1]-.006,G[i*n+j][2]),.0115,X.or_,(1,.7,1),2),A,g) for i in(3,7,11,15,19) for j in(2,6)]
def lancier_soleil(X):
    armes(matieres_soleil(X)); A=corps_sol(X,.90,.42,'sol-soldat'); zc=A['mes']['zc']; O=peau_s(A,X); J=shendyt(A,X,bas=.560,croise=False); J.append(peau(A,'jupe',lambda C,D:C[:,2]>.40,X.bleu,.0245,1,.007,[((0,0,.536),(0,0,1)),((0,0,.612),(0,0,-1))],lisse=3,forme=jupe_(zc,.055,.10,9),groupes=('helper-skirt',))); C_=corselet(A,X)
    e_=ceinture_b(A,X,d=.054,mat=X.bleu,larg=.150,disque=0); jette(e_[1:]); C_.append(e_[0])   # le bleu du camp, que l'image de référence n'a pas : l'écharpe sous le ceinturon, le liseré du pagne, la houppe de la lance
    B=appui(J+[o for o in C_ if o.name.startswith('faude')]); O+=J+C_+manches_ecailles(A,X)+baudrier_clous(A,X,B,.600)+ceinture_b(A,X,d=.062,mat=X.cuirn,larg=.076,clous=12)+canon(A,X,X.bronze,X.cuirn,k0=.50)+lacees(A,X)+visage(A,X); A['outils']={'lance':lance_soleil(X)}; A['O']=O; return A
# ---- l'archère : tunique de lin drapée sur l'épaule, écharpe bleue nouée, carquois, brassards lacés, arc à double courbure
def drape_epaule(A,X,mat=None,larg=.215,c=(0,0,1.262),n=(-.70,0,.71),d=.034,pas=.040):
    """un pan de lin en travers du buste, plis serrés dans le sens du drapé"""
    n=np.array(n)/np.linalg.norm(n); c=np.array(c); f=lambda Q:d+.0095*np.sin(((Q-c)@n)*2*pi/pas+1.6*np.sin(Q[:,0]*9)+.8*np.sin(Q[:,2]*13))*(1-.4*np.abs((Q-c)@n)/(larg/2)); return bande(A,'drape',c,n,larg,mat or X.lin2,f,lambda C,D:(tors_(D)+D['upperarm_l']+D['upperarm_r']>.40)&(C[:,2]>.98)&(np.abs(C[:,0])<.235),epais=.010,sub=2,lisse=2)
def arc_soleil(X):
    s=(X.if_,X.plume); X.if_=bois_('acajou',(.105,.036,.014),.42,.40); O=arc_(X); X.if_,X.plume=s; a=O['arc']; return O
def brassard_lace(A,X):
    O=canon(A,X,X.cuirn,X.cuirn,k0=.40,k1=.93,d=.012); B=A['B']
    for c in 'lr':
        p,e,l=avantbras(A,c,.44,.90); g=bras_av(c); O+=[bande(A,'lacet',p+e*l*k,e+np.cross(e,(0,0,1))*s*.55,.010,X.cuir,.0215,g,groupes=('body',),epais=.004) for k in(-.28,0,.28) for s in(1,-1)]
    return O
def archere_soleil(X):
    armes(matieres_soleil(X)); X.lin3=etoffe('lin3',(.70,.65,.54),1.05,ombre=(.52,.48,.46),sale=(.60,(.40,.32,.21)),ech=9); A=corps_sol(X,.50,.40,'sol-archere','female',1.10); zc=A['mes']['zc']; O=peau_s(A,X,True); T=tunique_s(A,X,X.lin3,zc,X.or_,.16,.640,1.470); jette([o for o in T if o.name.split('.')[0] in('galon','jupe')]); O.append(T[0]); J=shendyt(A,X,bas=.610,mat=X.lin3,d=.026,amp=.060); O+=J; dr=drape_epaule(A,X,X.lin3); O.append(dr)
    ce=ceinture_b(A,X,d=.044,mat=X.bleu,larg=.090,disque=0); jette(ce[1:]); O.append(ce[0]); B=appui(J+[ce[0]]); y=devant_(B,.060,zc+.010); O+=[pan_brode(A,X,B,.620,X.b_pagne,.050,x0=.085,uv=(0.,.42),ec=.012),pan_brode(A,X,B,.700,X.bleu,.034,x0=.035,ec=.020),lie(boule_('gemme',(.060,y-.016,zc+.014),.030,X.bleu,(1.15,.75,1.05),3),A['arm'],'pelvis'),lie(boule_('gemme',(.060,y-.034,zc+.014),.0125,X.or_,(1,.6,1),2),A['arm'],'pelvis')]
    O+=[bande(A,'bandouliere',(0,0,1.262),SANGLE,.040,X.cuirn,.050,lambda C,D:(tors_(D)>.5)&(C[:,2]>1.0)&(C[:,2]<1.52),epais=.010),carquois_(A,X)]+brassard_lace(A,X)+bracelets(A,X,.40)[:4]+lacees(A,X)+visages.coiffure(A,X.cheveux)+visage(A,X); A['outils']=arc_soleil(X); A['O']=O; return A
# ---- le champion : masque de chacal noir et or, cuirasse de laque noire fêlée d'or, jupe de lames, devanteau brodé
def chacal_(X,A,ech=1.12):
    """la tête du chacal : museau fin, arcades marquées, yeux cernés d'or, longues oreilles dorées au dedans"""
    from skimage.measure import marching_cubes; q=mesures_tete(A); e=float(os.environ.get('PAS_TETE','.0048')); ax=[np.arange(a,b,e) for a,b in((-.14,.14),(-.32,.13),(-.17,.17))]; Xg,Yg,Zg=np.meshgrid(*ax,indexing='ij'); f=np.full(Xg.shape,9.); Q=(np.abs(Xg),-Yg,Zg)
    def ell(c,r,inc=0.,lac=0.):
        a,b,z=Q[0]-c[0],Q[1]-c[1],Q[2]-c[2]; ci,si=cos(rad(inc)),sin(rad(inc)); b,z=b*ci+z*si,-b*si+z*ci; cl,sl=cos(rad(lac)),sin(rad(lac)); a,b=a*cl+b*sl,-a*sl+b*cl; k=np.sqrt((a/r[0])**2+(b/r[1])**2+(z/r[2])**2); return (k-1)*min(r)
    def plus(*a,k=.03,**o): nonlocal f; g=ell(*a,**o); h=np.maximum(k-np.abs(f-g),0)/k; f=np.minimum(f,g)-h*h*k*.25
    def moins(*a,k=.012,**o): nonlocal f; g=-ell(*a,**o); h=np.maximum(k-np.abs(f-g),0)/k; f=np.maximum(f,g)+h*h*k*.25
    plus((0,.010,.030),(.086,.105,.088),k=.01); plus((0,-.010,-.085),(.070,.075,.090),k=.05)      # le crâne, le cou
    plus((0,.120,-.012),(.046,.110,.040),inc=-16,k=.05); plus((0,.205,-.046),(.032,.070,.030),inc=-14,k=.03); plus((0,.150,-.062),(.032,.092,.022),inc=-10,k=.02)      # le chanfrein, le bout du museau, la mâchoire
    plus((.046,.062,.052),(.034,.042,.014),inc=-14,lac=22,k=.022); plus((.062,.020,-.030),(.032,.050,.046),k=.04); plus((0,.266,-.050),(.019,.017,.015),k=.012)      # arcades, joues, truffe
    moins((.053,.098,.030),(.022,.030,.013),inc=-22,lac=30,k=.012); moins((.013,.283,-.052),(.0055,.010,.0050),k=.005)      # orbites, narines
    b=np.abs(Q[2]+.0585+.18*(Q[1]-.15))-.0036; g=np.maximum(b,-(Q[1]-.070)); h=np.maximum(.008-np.abs(f+g),0)/.008; f=np.maximum(f,-g)+h*h*.002      # la gueule fermée
    vs,fs,_,_=marching_cubes(f,0,spacing=(e,)*3); vs=vs+[a[0] for a in ax]; o=objet('masque',[tuple(v) for v in vs],[tuple(int(i) for i in t[::-1]) for t in fs],X.laque); m=o.modifiers.new('l','SMOOTH'); m.factor=.5; m.iterations=4; O=[maille(o)]
    for s in(1,-1):
        O+=[boule_('oeil',(s*.050,-.099,.028),.0165,X.or_,(.9,.9,.72),3),boule_('pupille',(s*.055,-.112,.028),.0062,X.noir_,(.8,.8,1.1),2)]; P=[(s*.030,-.128,.020),(s*.042,-.121,.040),(s*.062,-.104,.043),(s*.078,-.080,.034),(s*.090,-.045,.030)]; O.append(tube('fard',P,lambda u:.0046*(1.15-.6*u),X.or_,res=2)); P=[(s*.030,-.128,.018),(s*.045,-.121,.012),(s*.062,-.104,.012),(s*.080,-.076,.018)]; O.append(tube('fard',P,.0036,X.or_,res=2)); O.append(tube('fard',[(s*.024,-.150,.018),(s*.026,-.200,-.004),(s*.022,-.250,-.022)],lambda u:.0034*(1.1-.7*u),X.or_,res=2))
        # l'oreille : une feuille creuse, haute, un peu tournée dehors
        n,m_=12,11; H=.290
        for dd,mt,kk in((0,X.laque,1.),(-.006,X.or_,.74)):
            G=[]
            for i in range(n):
                t=i/(n-1); w=.044*kk*(sin(pi*min(1,(.20+.80*t)))**.75)*(1-t*.25)+.001; z=.085+H*(t if kk==1 else .06+.86*t); c=np.array([s*(.058+.034*t),.030-.030*t,z]); l=[]
                for j in range(m_): u=j/(m_-1)*2-1; l.append(tuple(c+np.array([s*w*u*.92,-abs(u)**2*.022*(1-t)+dd-(.004 if kk<1 else 0),0])))
                G.append(l if s>0 else l[::-1])
            o=grille('oreille',G,mt,False); k_=o.modifiers.new('e','SOLIDIFY'); k_.thickness=.010 if kk==1 else .004; O.append(maille(o))
        O.append(tube('bord-o',[(s*(.058+.034*t)+s*sg*(.044*(sin(pi*min(1,(.20+.80*t)))**.75)*(1-t*.25))*.92,.030-.030*t-.020*(1-t),.085+H*t) for sg,T in((-1,np.linspace(0,1,10)),(1,np.linspace(1,0,10))) for t in T],.0036,X.or_,res=1))
    o=_joint('masque',O); o.data.transform(M.Translation((0,q['cy']-.012,q['yeux']-.012))@M.Scale(ech,4)); return lie(o,A['arm'],'head')
def lames_jupe(A,X,mat=None,bord=None):
    """la jupe du champion : deux rangs de lames taillées en biais, bordées d'or, ouvertes devant"""
    zc=A['mes']['zc']; mat=mat or X.veine; bord=bord or X.or_; O=[]; q=lambda C,D:C[:,2]>.45
    for i,(z0,z1,d) in enumerate(((.660,.900,.024),(.800,zc+.02,.038))):
        for s in(1,-1):
            coupe=lambda e:[((s*.040,0,z0+.10),(s*.92,0,.38)),((0,0,z1),(0,0,-1)),((s*.30,0,z0-e),(-s*.16,0,1)),((s*.012,0,.8),(s,0,0))]; O.append(peau(A,'tassette',q,bord,d,1,.010,coupe(.012),lisse=2,forme=jupe_(zc,.0,.17),groupes=('helper-skirt',))); c=coupe(-.012); c[0]=((s*.062,0,z0+.10),(s*.92,0,.38)); O.append(peau(A,'tassette',q,mat,d+.007,1,.010,c,lisse=2,forme=jupe_(zc,.0,.17),groupes=('helper-skirt',)))
    return O
def elite_soleil(X):
    armes(matieres_soleil(X)); X.laque=metal_('laque',(.026,.023,.026),.30,.35,patine=(.008,.008,.010),martele=.12,vieux=.4); A=corps_sol(X,.98,.44,'sol-soldat'); zc=A['mes']['zc']; O=[peau(A,'peau',lambda C,D:D['head']<.45,X.chair)]; J=shendyt(A,X,bas=.560,croise=False); L_=lames_jupe(A,X); B=appui(J+L_); cu=plastron_(A,X,X.veine,X.or_,1.488,1.03,.030); O+=J+L_+cu+[pan_brode(A,X,B,.480,X.b_pagne,.074,ec=.018)]+ceinture_b(A,X,d=.062,mat=X.veine,larg=.082,disque=.056)
    co=collier_(A,X,.105,d=.048); O+=epaulieres(A,X,X.veine,X.or_)+canon(A,X,k0=.46)+[o for o in jambieres(A,X,X.or_)]+sandales(A,X,False,X.cuirn)+nemes_(A,X,uraeus=False,natte=False,sur=cu+co)+[chacal_(X,A)]+co+oiseau_(A,X,appui(cu),1.215); A['outils']={'epee':khepesh(X,.0031),'bouclier':ecu_soleil(X,champ=X.veine)}; A['O']=O; return A
# ---- le prêtre : grande robe plissée, manches drapées, étole bleue brodée de lotus, soleil d'or sur la poitrine, bâton-soleil
def etoles(A,X,B,bas=.330,mat=None,w=.050,x0=.100,dos=.95):
    """l'étole : deux longues bandes brodées qui passent sur les épaules"""
    O=[]; mat=mat or X.b_etole; b_=bas_(A); ep=A['mes']['ep']; BV=B
    haut=lambda x,y:max([h[0].z for h in(b.ray_cast(V((x,y,1.9)),V((0,0,-1)),.6) for b in BV) if h[0]] or [ep+.03]); 
    def poids(q): k=float(st(q[2],A['mes']['zc']-.05,A['mes']['zc']+.22)); r={b:x*(1-k) for b,x in b_(np.array([q[0]*.7,q[1],q[2]])).items()}; r['spine_03']=r.get('spine_03',0)+k*float(st(q[2],1.15,1.30)); r['spine_02']=r.get('spine_02',0)+k*(1-float(st(q[2],1.15,1.30))); return r
    from scipy.ndimage import gaussian_filter1d
    def trajet(x):      # la bande tendue par-dessus l'épaule : elle va de bosse en bosse sans entrer dans les creux (ni entre les plaques du collier), puis pend
        zm=ep-.13; Q=[]
        for a in np.linspace(0,pi,61):
            d=np.array([0,-cos(a),sin(a)]); h=[h_[0] for h_ in(b.ray_cast(V((x,.02-cos(a)*.8,zm+sin(a)*.8)),V((0,cos(a),-sin(a))),.8) for b in BV) if h_[0]]
            if h: q=max(h,key=lambda p:(p.y-.02)*d[1]+(p.z-zm)*d[2]); Q.append((q.y,q.z))
        Q=np.array(Q); H=ConvexHull(Q); Q=Q[H.vertices]; c=Q.mean(0); k=int(np.argmax(Q[:,1])); Q=np.roll(Q,-k,0); return Q,c      # la crête d'abord
    from scipy.spatial import ConvexHull
    def bande_(s,av,zb):
        n,m=7,30; C=[]
        for j in range(n):
            e=j/(n-1)*2-1; x=s*x0+e*w; Q,c=trajet(x); sens=1 if (Q[1,0]<Q[0,0])==(av>0) else -1; T=[Q[0]]      # de la crête vers ce côté-ci, jusqu'au point le plus en avant
            for i in range(1,len(Q)):
                q=Q[(sens*i)%len(Q)]
                if q[1]>T[-1][1] or (q[0]-T[-1][0])*av>0: break
                T.append(q)
            T=np.array(T); y=T[-1][0]; z=T[-1][1]; B_=[]
            for zz in np.linspace(z-.02,zb,24):
                h=[h_[0].y for h_ in(b.ray_cast(V((x,-av*1.2,zz)),V((0,av,0)),1.4) for b in BV) if h_[0]]; y=(min if av>0 else max)([y]+h); B_.append((y,zz))
            T=np.vstack([T,B_]); t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(T,axis=0),axis=1))]; u=np.linspace(0,t[-1],160); T=np.c_[np.interp(u,t,T[:,0]),np.interp(u,t,T[:,1])]
            T=np.c_[[gaussian_filter1d(np.r_[np.repeat(T[0,k],40),T[:,k]],3)[40:] for k in(0,1)]].T
            g=np.gradient(T,axis=0); g/=np.linalg.norm(g,axis=1)[:,None]+1e-9; N=np.c_[g[:,1],-g[:,0]]; N*=np.sign((N*(T-c)).sum(1))[:,None]+0; T=T+N*.021; i_=np.linspace(0,1,m)**1.15*159
            C.append([(s*x0+s*.012*i/(m-1)+e*w*(1+.10*i/(m-1)),float(np.interp(i_[i],range(160),T[:,0])),float(np.interp(i_[i],range(160),T[:,1]))) for i in range(m)])
        G=np.array(C).transpose(1,0,2); G[...,1:]=gaussian_filter1d(G[...,1:],1.,axis=1,mode='nearest'); return G
    for s in(1,-1):
        av_,ar_=bande_(s,1,bas),bande_(s,-1,dos); cr=(av_[0]+ar_[0])/2; av_[0]=ar_[0]=cr; av_=np.vstack([ar_[3:0:-1]+[0,0,.004],av_])      # une seule bande : les deux moitiés se rejoignent sur l'épaule
        for av,G in((1,av_),(-1,ar_)):
            m,n=G.shape[:2]; G=[[tuple(map(float,p)) for p in l] for l in G]; G=[l if av>0 else l[::-1] for l in G]
            o=drape(A,'etole',G,mat,poids,.008); o['posee']=1; L_=np.r_[0,np.cumsum([np.linalg.norm(np.array(G[i+1][3])-np.array(G[i][3])) for i in range(m-1)])]; L_/=L_[-1]; bro_(o,[(j/(n-1),1-L_[i]) if av>0 else (j/(n-1),.62*(1-L_[i])+.38) for i in range(m) for j in range(n)]); O.append(o)
    return O
def astre_(X,r=.105,rayons=16,ond=True):
    """le soleil d'or : un disque bombé, des rayons droits et des rayons en flamme ; face à -Y"""
    O=[]
    for s in(1,-1): O.append(revolution('disque',[(.001,.036),(r*.45,.033),(r*.80,.020),(r*.93,.014),(r*.96,.020),(r*1.04,.016),(r*1.06,.0)],X.or_,40)); O[-1].data.transform(M.Rotation(s*pi/2,4,'X'))
    for i in range(rayons):
        a=2*pi*i/rayons; lg=r*(.95 if i%2==0 else .72); n=9; vs=[]; e=P3(cos(a),0,sin(a)); u=P3(-sin(a),0,cos(a))
        for k in range(n): t=k/(n-1); w=r*.125*(1-t)**.8+.0006; c=e*(r*.98+lg*t)+u*(.10*r*sin(t*2*pi)*t**.5 if ond and i%2 else 0); vs+=[tuple(c-u*w),tuple(c+P3(0,-.009*(1-t)-.001,0)),tuple(c+u*w),tuple(c+P3(0,.009*(1-t)+.001,0))]
        O.append(objet('rayon',vs,[(k*4+j,k*4+(j+1)%4,(k+1)*4+(j+1)%4,(k+1)*4+j) for k in range(n-1) for j in range(4)],X.or_,False))
    return O
def baton_soleil(X,l=1.92,r=.105):
    """la longue hampe dorée, baguée d'émail bleu, le soleil au sommet"""
    z0=l-r*2.0-.02; h=[tube('hampe',[(0,0,z) for z in np.linspace(.02,z0,14)],.0150,X.or_,res=4),revolution('talon',[(.001,-.004),(.018,.0),(.024,.03),(.021,.07),(.016,.09)],X.or_,16)]+[revolution('bague',[(.015,z-.020),(.024,z-.012),(.019,z),(.024,z+.012),(.015,z+.020)],X.or_,16) for z in(.42,l*.42,l*.66,z0-.12)]+[revolution('email',[(.0165,z-.028),(.0205,z-.022),(.0205,z+.022),(.0165,z+.028)],X.bleu_e,16) for z in(.48,l*.42+.06,z0-.17)]+[tube('poignee',[(0,0,z) for z in np.linspace(l*.46,l*.62,8)],lambda u:.0175+.0016*sin(u*70),X.cuirn,res=3)]
    a=_joint('astre',astre_(X,r)); a.data.transform(M.Translation((0,0,l-.02))); return _joint('trident',h+[a])
def pretre_soleil(X):      # pas de jambe sous la robe, le pied seul : à chaque pas, le mollet perçait l'étoffe
    armes(matieres_soleil(X)); X.bleu_e=m_uni('email',BLEU,.14,0,.12); X.lin3=lin_plisse('plisse3',(.76,.71,.615),46,(.30,(.42,.33,.22))); A=corps_sol(X,.48,.44,'sol-pretre'); zc=A['mes']['zc']; ep=A['mes']['ep']; O=[peau(A,'peau',lambda C,D:(C[:,2]>zc-.05)|(C[:,2]<.125)|(mains_(D)>.30),X.chair)]+corsage_(A,X.lin2,zc,ep,.016,.060); r,G,bas=robe_longue(A,X,X.lin3,X.or_,zc,.055,20,.046,.24,.014,filet=False); jette(r[1:]); O+=[r[0]]+ceinture_m(A,X,zc,.034,False,X.cuirn)
    ma=manches_larges(A,X,X.lin2,X.or_,evase=.120); O+=ma; c=collier_(A,X,.080,d=.040); O+=c; B=appui([o for o in O if o.name.split('.')[0] in('corsage','robe','ousekh')]); O+=etoles(A,X,B,x0=.128,w=.047); y=devant_(appui(c+[o for o in O if o.name.startswith('corsage')]),0,1.285); a=_joint('pectoral',astre_(X,.048,20,False)); a.data.transform(M.Translation((0,y-.018,1.285))); O.append(lie(a,A['arm'],'spine_03')); O.append(lie(tube_('chaine',[(-.060,devant_(B,-.06,1.38)-.022,1.385),(-.030,y-.020,1.335),(0,y-.020,1.322),(.030,y-.020,1.335),(.060,devant_(B,.06,1.38)-.022,1.385)],.0050,X.or_,res=1),A['arm'],'spine_03'))
    O+=canon(A,X,k0=.66)+sandales(A,X,False,X.cuirn)+visage(A,X); A['outils']={'trident':baton_soleil(X)}; A['O']=O; return A
