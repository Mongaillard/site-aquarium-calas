# soleil.py : l'armée des Solariens. Lin plissé, bronze doré, faïence bleue : le némès rayé, le large collier de perles, le pagne à devanteau, l'épée courbe.
# D'abord les pièces communes, puis chaque troupe à pied (les montures : soleil_montures.py, les engins : engins_peuples.py).
from troupes_ligues import *; from mages import *; from mages import nzv,lie_; from mages2 import ceinture_m,cousu,cape_m,mantelet_,robe_longue,corsage_,pan_,pose_,T_ab2,bas_; from troupes_ligues import _devant; from tenues import _joint; from pretresse import robe_,_plus_proches,drape_ferme
from math import sin,cos,pi
import visages,tenues
from coiffes import Tour,bandeau_,cercle_or,calotte_,pelerine_
RAIES=21       # raies du némès par mètre
PEAU=(.315,.130,.062)      # une peau cuivrée par le soleil
# ---- les matières
def attr(t,nom): a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name=nom; return a.outputs['Fac']
def raye_(nom,c1,c2,n=1.,part=.5,metal=False):
    """une étoffe rayée : l'attribut « raie » compte les raies (une bande de chaque couleur par unité), les liserés sont tissés un peu en creux"""
    m,t,p=nt(nom); q=lambda c,f:tuple(min(1,x*f) for x in c); x=mth(t,'FRACT',mth(t,'MULTIPLY',mth(t,'ADD',attr(t,'raie'),50.),n)); u=bruitr(t,5,4,rug=.6); k1=ramp(t,u,[(.30,q(c1,.72)),(.52,c1),(.76,q(c1,1.25))]); k2=ramp(t,u,[(.30,q(c2,.70)),(.52,c2),(.76,q(c2,1.22))])
    d=mth(t,'ABSOLUTE',mth(t,'SUBTRACT',x,part/2)); w=plage(t,d,part/2-.02,part/2+.02,0,1); k=mixc(t,w,k1,k2); bord=mth(t,'ABSOLUTE',mth(t,'SUBTRACT',d,part/2)); k=mixc(t,plage(t,bord,.0,.055,.55,0),k,q(c1,.25)); fil=trame_(t,.0026); k=mixc(t,plage(t,fil,-.6,.6,.15,0),k,q(c1,.5)); g=t.nodes.new('ShaderNodeNewGeometry'); k=mixc(t,plage(t,g.outputs['Pointiness'],.44,.495,.5,0),k,q(c1,.3)); k=dessus(t,k,tuple(min(1,x*1.15+.02) for x in c2),.10)
    L(t,creuse(t,k,.05,.60,q(c1,.18)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.62; p.inputs['Specular IOR Level'].default_value=.30
    if metal: L(t,mth(t,'MULTIPLY',mth(t,'SUBTRACT',1.,w),.0),p.inputs['Metallic'])
    relief(t,p,(plage(t,bord,0,.09,0,1),.55,.0026),(bruitr(t,30,3,(1,1,.6)),.25,.003),(fil,.15,.0005)); return m
def perles_(nom='perles',n=62,cy=.02):
    """le large collier : des rangs de perles de faïence et d'or ; l'attribut « raie » (0 au cou, 1 au bord) dit le rang, le tour se compte autour du cou"""
    m,t,p=nt(nom); a,_=_tour_(t,cy); s=attr(t,'raie'); R=7; v=mth(t,'MULTIPLY',s,float(R)); r=mth(t,'FLOOR',v); fv=mth(t,'FRACT',v); fu=mth(t,'FRACT',mth(t,'ADD',mth(t,'MULTIPLY',a,n/(2*pi)),mth(t,'MULTIPLY',mth(t,'MODULO',r,2.),.5)))
    OR,BL,TU,RO=(.86,.52,.16),(.012,.080,.46),(.020,.36,.40),(.46,.040,.020); co=t.nodes.new('ShaderNodeValToRGB'); e=co.color_ramp; e.interpolation='CONSTANT'; L(t,mth(t,'DIVIDE',mth(t,'ADD',r,.5),float(R)),co.inputs[0]); cs=[OR,BL,RO,OR,TU,BL,OR]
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
def matieres_soleil(X):
    matieres_mages(X); X.chair=chair('chair_s',PEAU); X.or_=metal_('or_s',(.90,.555,.165),.22,.30,vieux=.7); X.bronze=metal_('bronze_s',(.74,.42,.13),.26,.38,patine=(.12,.115,.055)); X.ecailles=ecailles_('ecailles_s',(.80,.47,.14),.036); X.ecailles_b=ecailles_('ecailles_b',(.50,.235,.080),.036)
    X.cristal=m_uni('faience',(.018,.36,.44),.10,0,.10); X.rouge_=m_uni('cornaline',(.42,.030,.014),.14,0,.10); X.noir_=cuir_('noir_l',(.010,.009,.010),.30,.5,.3)
    X.plisse=lin_plisse(); X.nemes=raye_('nemes',BLEU,(.86,.53,.15)); X.perles=perles_(); X.vache=vache_(); X.lin2=etoffe('lin2',(.74,.69,.58),1.,sale=(.55,(.38,.30,.19))); X.bordeaux=etoffe('bordeaux',(.21,.022,.018),1.); X.brulure=X.or_
    X.cheveux=poil_('jais',(.014,.010,.010)); X.equipe=[X.bleu,X.manteau,X.nemes]; return X
# ---- le corps
def corps_sol(X,muscle=.80,poids=.40,ref='soldat',sexe='male',tete=1.12,nue=True,gain=(.60,.46,.36),**k):
    """un corps cuivré ; la tête vient de l'image de référence, ramenée à la même peau"""
    A=anatomie(muscle,poids,.75,sexe=sexe,**k); grossir(A,'head',tete); [grossir(A,'hand_'+c,1.20) for c in 'lr']; A['tete']=tete
    if ref and visages.ACTIF: visages.prend(A,ref); A['vis']['nue']=nue; X.chair=visages.peau_ref(X.chair,A,nue,gain=None if ref.startswith('sol') else gain)
    squelette(A); B=A['B']; A['mes']=dict(ep=B['upperarm_l'][0][2],zc=float(B['spine_01'][0][2])+.030,po=float(B['spine_03'][0][2])); return A
def peau_s(A,X): return [peau(A,'peau',lambda C,D:C[:,2]>-1,X.chair)]
def raies(o,v): o.data.attributes.new('raie','FLOAT','POINT').data.foreach_set('value',np.asarray(v,'f4').ravel()); return o
def _poids(o,f):
    """les poids d'une pièce souple, point par point : f(point) -> {os: part}"""
    G={}
    for i,v in enumerate(o.data.vertices):
        for b,w in f(np.array(v.co)).items():
            if w>.01: G.setdefault(b,o.vertex_groups.get(b) or o.vertex_groups.new(name=b)).add([i],float(w),'REPLACE')
    return o
# ---- la coiffe rayée du pharaon
def nemes_(A,X,mat=None,uraeus=True,bord=None,long_=.215,d=.010,natte=True,penche=-6,zf=.052,flanc=.158):
    """le némès : la calotte serrée sur le crâne, les ailes qui s'évasent derrière les oreilles, les deux pans rayés sur la poitrine, la natte dans le dos"""
    mat=mat or X.nemes; bord=bord or X.or_; arm=A['arm']; t=Tour(A,penche); m=72; an=np.linspace(0,2*pi,m+1)[:-1]; G=[]; ra=[]; n=16; H=t.zt+.012-zf
    for i in range(n):
        s=i/(n-1); h=zf+H*sin(s*pi/2); r=np.array([t.peau(a,min(h,t.zt-.003)) for a in an])
        for _ in range(3): r=.25*np.roll(r,1)+.5*r+.25*np.roll(r,-1)
        r=(r+d)*(1 if s<.93 else max(.02,((1-s)/.07)**.5)); G.append([(cos(a)*k,sin(a)*k,h) for a,k in zip(an,r)]); ra.append([(3.5*sin(s*pi/2)+.8*max(0,sin(a))**2*(1-s)) for a in an])
    c=raies(grille('nemes-calotte',G,mat),ra); O=[c]
    # le voile : du bandeau aux épaules, ouvert devant ; u fait le tour par derrière, v descend
    nu,nv=49,26; zb=-.200; ep=float(A['mes']['ep']-t.c.z); G=[]; ra=[]; yr=t.q['ry']
    for j in range(nv):
        v=j/(nv-1); z=zf+(zb-zf)*v; a0=rad(np.interp(z,(-.20,-.13,-.075,-.045,.030,zf),(-34,-30,2,17,21,6))); l=[]; q=[]
        w=np.interp(z,(-.20,-.125,-.080,-.02,zf),(flanc*.90,flanc,flanc*.985,t.lx+.034,t.lx+d)); yb=np.interp(z,(-.20,-.10,0,zf),(.118,.118,yr+.022,t.peau(pi/2,zf)+d))
        for i in range(nu):
            u=i/(nu-1); a=a0+(pi-2*a0)*u; ex=abs(cos(a))**.80*(1 if cos(a)>0 else -1); x=w*ex; y=yb*(max(0,sin(a))**.85 if sin(a)>0 else -abs(sin(a))**1.0*.9); k=float(st(zf-z,0,.030)); r0=t.peau(a,max(z,.045))+d; p=np.array([cos(a)*r0,sin(a)*r0])*(1-k)+np.array([x,y])*k; r1=np.hypot(*p); rmin=(t.peau(a,z)+.010) if z>-.11 else 0
            if r1<rmin: p*=rmin/r1
            l.append((p[0],p[1],z-.010*k*abs(cos(a))**3)); q.append(-(zf-z)*RAIES+1.2*abs(cos(a))**2*k)
        G.append(l); ra.append(q)
    o=raies(grille('nemes-voile',G,mat,False),ra); O.append(o); bords=[[G[j][i] for j in range(nv)] for i in(0,nu-1)]
    # les deux pans, posés sur la poitrine
    t.pose(O); B=[[tuple(t.T@V(p)) for p in l] for l in bords]; P=A['P']; bv=BVH_(A); L_=[]
    for s,b in((1,B[0]),(-1,B[1])):
        hx,hy,hz=b[-7]; z1=float(t.c.z)-.115; G=[]; ra=[]; k_=20
        for j in range(k_):
            v=j/(k_-1); z=z1-long_*v; xc=s*(.112-.020*v); w_=.034+.008*v; l=[]
            for i in range(9):
                e=i/4-1; x=xc+e*w_; h=bv.ray_cast(V((x,-.9,z)),V((0,1,0))); y=(h[0][1] if h[0] is not None else -.05)-.030-.004*(1-e*e); f=float(st(v,0,.30)); l.append((x*(1) if v>.0 else x,y*f+(min(hy,-.02)-.012+.010*e*s)*(1-f)+.0,z))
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
    m=88; n=20; o=pelerine_(A,mat or X.perles,A['mes']['ep'],bas,d,n,m,'ousekh'); raies(o,np.repeat(np.linspace(0,.999,n),m)); return [o]
# ---- le corps vêtu
def plastron_(A,X,mat=None,bord=None,col=1.480,bas=1.03,d=.030):
    mat=mat or X.ecailles; bord=bord or X.or_; O=[peau(A,'cuirasse',lambda C,D:(tors_(D)>.45)&(C[:,2]>.98),mat,lambda Q:d+.006*st(Q[:,2],1.15,1.30),1,.010,[((k*.172,0,1.36),(-k,0,.12)) for k in(1,-1)]+[((0,0,col),(0,-.42,-1)),((0,0,bas),(0,0,1))],lisse=2,groupes=('helper-tights',))]
    return O
def tunique_s(A,X,mat=None,zc=None,bord=None,k=.42,bas=.70,col=1.49):
    from mages2 import tunique_m; return tunique_m(A,X,mat or X.lin2,zc or A['mes']['zc'],bord,k,bas,col)
def shendyt(A,X,zc=None,bas=.660,mat=None,bord=None,evase=.10,amp=.055,d=.020,croise=True):
    """le pagne de lin plissé : un tour complet, un second pan croisé plus court par-dessus"""
    zc=zc or A['mes']['zc']; mat=mat or X.plisse; bord=bord or X.bleu; q=lambda C,D:C[:,2]>.40; O=[]
    J=lambda z0,mt,d_,cut=():peau(A,'jupe',q,mt,d_,1,.006,[((0,0,z0),(0,0,1)),((0,0,zc+.02),(0,0,-1))]+list(cut),lisse=3,forme=jupe_(zc,amp,evase,9),groupes=('helper-skirt',)); O.append(J(bas,mat,d))
    if croise: O.append(peau(A,'basque',q,mat,d+.012,1,.006,[((0,0,bas+.105),(.42,0,1)),((0,0,zc+.02),(0,0,-1))],lisse=3,forme=jupe_(zc,amp,evase+.03,9),groupes=('helper-skirt',)))
    if bord: O.append(peau(A,'jupe',q,bord,d+.003,1,.006,[((0,0,bas-.022),(0,0,1)),((0,0,bas+.008),(0,0,-1))],lisse=3,forme=jupe_(zc,amp,evase,9),groupes=('helper-skirt',)))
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
    zc=zc or A['mes']['zc']; gd=lambda C,D:(C[:,2]>zc-.12)&(C[:,2]<zc+.14)&(np.abs(C[:,0])<.28); O=[bande(A,'ceinture',(0,0,zc+.018),(0,.06,1),larg,mat or X.bleu,d,gd,epais=.010,lisse=1)]; yb=_devant(O[0],zc+.014); O+=[bande(A,'jonc',(0,0,zc+.018+z),(0,.06,1),.013,X.or_,d+.005,gd,epais=.009,lisse=1) for z in(-larg*.46,larg*.46)]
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
    return [o for o in plaques_m(A,X,mat or X.ecailles,bord or X.or_) if o.name.split('.')[0] in('spalliere','jonc')]
# ---- les armes
def khepesh(X,l=.80,r=.052):
    """l'épée courbe : droite au départ, puis une faucille qui s'ouvre, la pointe relevée ; le tranchant est au dehors (+X)"""
    n=30; P=np.array([(0,.075),(0,.20),(0,.315),(-.030,.385),(.010,.455),(.085,.520),(.118,.605),(.098,.695),(.040,.765),(-.015,.795)])*[1,l/.80]; s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    from scipy.interpolate import CubicSpline; c_=[CubicSpline(s_,P[:,i],bc_type='natural') for i in(0,1)]; q=np.linspace(0,s_[-1],n+1); ax=np.stack([c_[0](q),c_[1](q)],1); ax[q<s_[2]*.9,0]=0
    T_=np.gradient(ax,axis=0); T_/=np.linalg.norm(T_,axis=1,keepdims=True); N_=np.stack([T_[:,1],-T_[:,0]],1); u=np.linspace(0,1,n+1); w=np.interp(u,(0,.26,.36,.55,.80,.92,1),(.016,.017,.022,.036,.036,.024,.003)); d=ax+N_*w[:,None]; g=ax-N_*(w*np.interp(u,(0,.30,.5,1),(1,1,.55,.45)))[:,None]
    vs=[]; k=6
    for i in range(n+1): e=.0085*(1-.55*u[i]); vs+=[(d[i][0],0,d[i][1]),(ax[i][0]*.5+d[i][0]*.5,e*.62,ax[i][1]*.5+d[i][1]*.5),(g[i][0]*.8+ax[i][0]*.2,e,g[i][1]*.8+ax[i][1]*.2),(g[i][0],0,g[i][1]),(g[i][0]*.8+ax[i][0]*.2,-e,g[i][1]*.8+ax[i][1]*.2),(ax[i][0]*.5+d[i][0]*.5,-e*.62,ax[i][1]*.5+d[i][1]*.5)]
    fs=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(n) for j in range(k)]; lm=objet('lame',vs,fs,X.lame_or,False)
    return _joint('epee',[lm,tube('nervure',[(x*.75+y*.25,0,z*.75+t*.25) for (x,z),(y,t) in zip(ax[2:-4],d[2:-4])],.0058,X.or_,res=2),tube('garde',[(-.038,0,.070),(0,0,.060),(.044,0,.070)],.0150,X.or_,res=3),tube('fusee',[(0,0,-.070),(0,0,.050)],lambda q:.0170+.0022*sin(q*34),X.cuirn,res=3),boule_('pommeau',(0,0,-.090),.027,X.or_,(1,.8,.9)),boule_('gemme',(0,-.020,-.090),.012,X.cristal,(1,.5,1))])
def ecu_soleil(X,h=.92,w=.50,nom='bouclier',peau_b=False):
    """le grand bouclier à tête ronde : bas droit, cerclé de bronze, champ du camp, un soleil ailé ; normale +Z, haut +X"""
    m,n=17,23; b=lambda x,y:.045*(1-(2*y/w)**2)-.0; hx=h/2; r=w/2; bord=lambda y:(hx-r)+r*np.sqrt(max(0,1-(y/r)**2)); Y=np.linspace(-1,1,m); G=lambda dz,k=1.:[[((-hx*k)*(1-t)+(bord(y*r*.999)*k)*t,y*r*k,b(0,y*r*k)+dz) for y in Y] for t in np.linspace(0,1,n)]
    champ=X.vache if peau_b else X.peint; O=[grille('face',G(.010),champ,False),grille('dos',[l[::-1] for l in G(-.010)],X.bois,False)]; per=lambda g:[g[0][j] for j in range(m)]+[g[i][-1] for i in range(1,n)]+[g[-1][j] for j in range(m-2,-1,-1)]+[g[i][0] for i in range(n-2,0,-1)]
    O+=[tube('cadre',per(G(0)),.0185,X.bronze,ferme=True,res=3),tube('filet',per(G(.012,.87)),.0065,X.or_,ferme=True,res=2)]; c=.100; z0=b(0,0)+.012; O.append(soleil_((c,0,z0),(0,0,1),.112,X.or_,X.rouge_,14))
    for s in(1,-1):   # les ailes, plume à plume, sur deux rangs
        for rg,(l0,n_) in enumerate(((.200,7),(.125,5))):
            for i in range(n_): a=rad(6+13*i-(6 if rg else 0)); e=s*(.055+.004*i); y1=s*min(r*.80,abs(e)+l0*cos(a)*(1-.03*i)); x0=c+.030-.010*i-(.004 if rg else 0); x1=x0-l0*sin(a)*.95; zz=lambda y:b(0,y)+.014+.004*rg; q=.0125; O.append(objet('plume',[(x0+q,e,zz(e)),(x1+q,y1,zz(y1)),(x1-q*.6,y1*1.03,zz(y1)-.002),(x0-q,e,zz(e)-.001)],[(0,1,2,3)] if s<0 else [(3,2,1,0)],X.or_ if (i+rg)%2==0 else X.cristal,False)); O[-1].modifiers.new('e','SOLIDIFY').thickness=.004; O[-1]=maille(O[-1])
    for i in range(3): x=-hx*.80+.075*i; O.append(tube('raie',[(x,y,b(0,y)+.012) for y in np.linspace(-r*.80,r*.80,9)],.0058,X.or_ if i!=1 else X.cristal,res=2))
    if nom=='pavois':
        O=[pose_x(o,-.10) for o in O]
    O+=[tube('poignee',[(-.085,0,-.010),(-.070,0,-.058),(.070,0,-.058),(.085,0,-.010)],.014,X.cuirn,res=2),tube('enarme',[(-.060,.150,-.010),(-.055,.150,-.075),(0,.150,-.100),(.055,.150,-.075),(.060,.150,-.010)],.016,X.cuirn,res=2)]; return _joint(nom,O)
def pose_x(o,dx): o=maille(o) if o.type!='MESH' else o; o.data.transform(M.Translation((dx,0,0))); return o
def armes(X): X.lame_or=metal_('lame_or',(.80,.60,.30),.18,.25,martele=.10,vieux=.4); return X
# ---- le garde : némès, collier, plastron d'écailles, épée courbe et grand bouclier
def garde_soleil(X):
    armes(matieres_soleil(X)); A=corps_sol(X,.92,.42); zc=A['mes']['zc']; O=peau_s(A,X)+shendyt(A,X)+plastron_(A,X)+devanteau(A,X)+ceinture_s(A,X)+collier_(A,X)+anneaux(A,X)+sandales(A,X,True)+nemes_(A,X)+visage(A,X); A['outils']={'epee':khepesh(X),'bouclier':ecu_soleil(X)}; A['O']=O; return A
