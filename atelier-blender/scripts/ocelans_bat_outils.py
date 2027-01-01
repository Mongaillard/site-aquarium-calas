# ocelans_bat_outils.py : la boîte à outils des bâtiments océlans (pierre moussue, rouge écaillé, palmes sèches en rangs, bambous ligaturés, tentures au soleil, braseros, plantes de la jungle)
# Mêmes conventions que batis.py : sol à z=0, façade vers -Y, 13 pixels monde par unité ; chaque outil rend une liste d'objets.
# Les étoffes, les plumes et les têtes de serpent viennent des troupes (engins_jungle.py, pierres_jungle.py). Les pierres, les palmes, les feuilles sont faites par paquets, dans un seul maillage : « robe » porte la couleur de chaque morceau.
import sys
from boreens_outils import *
from boreens_outils import _bruit,_calc,_haut,_fil,_bloc
import engins_jungle as EJ, jungle as J
from engins_jungle import A3,nz,pierre_
from morts_outils import au_dos
def pierre_(nom,pas=None):
    """une pierre sculptée des troupes ; sur une maquette, elle s'allège comme une statue"""
    o=EJ.pierre_(nom,max(pas or .011,.016) if LEGER else pas); o.name='m-pierre' if LEGER else o.name; return o
def R_(g): return np.random.default_rng(int(g) if g==int(g) else int(abs(g)*977))
def nz_(a): return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
def ar(*p): return np.array(p,float)
# La maquette de la vue à 360° (maquette.py) se tient plus loin de l'œil et doit rester légère : moins de lames, plus larges ; des pierres à six faces ; des cordes en simples anneaux
LEGER='maquette' in sys.argv[0]; GARDE={'palmes':.42,'sous':.12,'gerbe':.50,'faite':.50,'plante':.50,'tige':.5,'mousse':.10,'frange':.30,'lierre':.26,'fleur':.6,'botte':.4,'mais':.55,'fcourge':.6,'poisson':1.,'pale':1.}
# ======== les matières
def _attr(t,n,s='Fac'): a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name=n; return a.outputs[s]
def _mul(t,k,c): return mixc(t,1.,k,c,'MULTIPLY')
def _coord(t):
    """les coordonnées de l'objet, décalées d'un morceau à l'autre : le grain ne traverse pas les joints"""
    r=ile(t); o=t.nodes.new('ShaderNodeTexCoord'); d=t.nodes.new('ShaderNodeCombineXYZ'); [L(t,plage(t,r,0,1,0,k),d.inputs[i]) for i,k in enumerate((23,17,9))]; a=t.nodes.new('ShaderNodeVectorMath'); a.operation='ADD'; L(t,o.outputs['Object'],a.inputs[0]); L(t,d.outputs[0],a.inputs[1]); return a.outputs[0],o.outputs['Object']
def _ao(t,d,n=6,dedans=False): a=t.nodes.new('ShaderNodeAmbientOcclusion'); a.samples=2 if LEGER else n; a.inside=dedans; a.inputs['Distance'].default_value=d; return a.outputs['AO']
def m_pierre_o(nom='pierre_o'):
    """la pierre taillée des Océlans : « robe » sa couleur, « arete » les bords usés, « mousse » ce que la mousse a pris, « peint » l'enduit rouge qui s'écaille"""
    m,t,p=nt(nom); v,w=_coord(t); k=_attr(t,'robe','Color'); n1=_bruit(t,v,2.4,7,.66,.4); n2=_bruit(t,v,10.,6,.68); n3=_bruit(t,v,30.,3,.6)
    k=mixc(t,1.,k,ramp(t,n1,[(.26,(.50,.49,.50)),(.44,(.88,.87,.86)),(.58,(1.10,1.08,1.03)),(.76,(1.50,1.44,1.32))]),'MULTIPLY'); k=mixc(t,plage(t,n2,.54,.68,0,.60),k,_mul(t,k,(.42,.40,.39))); k=mixc(t,plage(t,n3,.56,.70,0,.40),k,_mul(t,k,(1.65,1.60,1.50)))
    pe=_attr(t,'peint'); q=_calc(t,'ADD',plage(t,_bruit(t,w,2.1,7,.70),.30,.70,0,1),plage(t,_attr(t,'arete'),0,1,0,-.17)); q=_calc(t,'MULTIPLY',plage(t,q,.17,.27,0,1),pe); rg=ramp(t,_bruit(t,w,3.1,6,.66),[(.28,(.150,.014,.013)),(.48,(.275,.024,.021)),(.66,(.365,.042,.033)),(.80,(.46,.080,.058))]); rg=mixc(t,plage(t,n2,.56,.72,0,.5),rg,(.095,.012,.012)); k=mixc(t,q,k,rg)
    k=mixc(t,_calc(t,'MULTIPLY',plage(t,_attr(t,'arete'),.35,1.,0,1),plage(t,n2,.34,.60,.10,.70)),k,mixc(t,1.,k,(.075,.068,.056),'ADD'))
    if LEGER:
        co,de=[t.nodes.new('ShaderNodeSeparateXYZ') for _ in(0,1)]; L(t,_attr(t,'coin','Vector'),co.inputs[0]); L(t,_attr(t,'demi','Vector'),de.inputs[0]); bd=t.nodes.new('ShaderNodeSeparateColor'); L(t,_attr(t,'bords','Color'),bd.inputs[0]); al=_attr(t,'bords','Alpha'); trem=plage(t,n2,.3,.7,-.014,.014); J=U=None
        for x_,sg,fl in((0,'SUBTRACT',bd.outputs[0]),(0,'ADD',bd.outputs[1]),(1,'SUBTRACT',bd.outputs[2]),(1,'ADD',al)):
            d_=_calc(t,'ADD',_calc(t,sg,de.outputs[x_],co.outputs[x_]),trem); j_=_calc(t,'MULTIPLY',plage(t,d_,.006,.026,1,0),fl); u_=_calc(t,'MULTIPLY',plage(t,d_,.012,.050,1,0),plage(t,fl,0,1,1,.30)); J=j_ if J is None else _calc(t,'MAXIMUM',J,j_); U=u_ if U is None else _calc(t,'MAXIMUM',U,u_)
        J=_calc(t,'MULTIPLY',J,de.outputs[2]); U=_calc(t,'MULTIPLY',U,de.outputs[2]); k=mixc(t,_calc(t,'MULTIPLY',U,plage(t,n2,.34,.60,.15,.75)),k,mixc(t,1.,k,(.075,.068,.056),'ADD')); k=mixc(t,_calc(t,'MULTIPLY',J,.88),k,_mul(t,k,(.16,.145,.13)))
    ao=_ao(t,.16); mo=_calc(t,'ADD',_calc(t,'ADD',_calc(t,'MULTIPLY',_attr(t,'mousse'),.52),plage(t,_bruit(t,w,1.5,7,.68),.25,.75,0,.62)),_calc(t,'ADD',plage(t,_haut(t),.2,.95,0,.15),plage(t,ao,.35,.85,.20,0))); mo=plage(t,mo,.70,.82,0,.93); ve=ramp(t,_bruit(t,w,9.,5,.7),[(.30,(.040,.058,.008)),(.50,(.105,.128,.014)),(.68,(.200,.215,.030)),(.82,(.300,.290,.060))])
    k=mixc(t,plage(t,ao,.10,.72,.88,0),k,_mul(t,k,(.16,.145,.13))); k=mixc(t,mo,k,ve); L(t,k,p.inputs['Base Color']); p.inputs['Roughness'].default_value=.88; p.inputs['Specular IOR Level'].default_value=.25
    bosse(t,p,_calc(t,'ADD',_calc(t,'ADD',_calc(t,'MULTIPLY',n1,.9),_calc(t,'MULTIPLY',n2,.55)),_calc(t,'MULTIPLY',mo,.4)),1.,.085); return m
def m_lame_o(nom='lame_o',rug=.78,fibre=.55,ombre=.12,spec=.18):
    """palmes, feuilles, franges : « robe » donne la couleur, « bro » la place en travers et en long ; des fibres dans la longueur"""
    m,t,p=nt(nom); k=_attr(t,'robe','Color'); s=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,_attr(t,'bro','Vector'),s.inputs[0]); r=ile(t); c=t.nodes.new('ShaderNodeCombineXYZ'); L(t,_calc(t,'MULTIPLY',s.outputs[0],3.2),c.inputs[0]); L(t,_calc(t,'MULTIPLY',s.outputs[1],2.2),c.inputs[1]); L(t,plage(t,r,0,1,0,57),c.inputs[2]); n=_bruit(t,c.outputs[0],1.,4,.7)
    k=mixc(t,plage(t,n,.38,.62,fibre,0),k,_mul(t,k,(.40,.37,.33))); k=mixc(t,plage(t,n,.54,.74,0,fibre),k,_mul(t,k,(1.5,1.45,1.35))); a=t.nodes.new('ShaderNodeMath'); a.operation='ABSOLUTE'; L(t,s.outputs[0],a.inputs[0]); k=mixc(t,plage(t,a.outputs[0],.04,.22,.45,0),k,_mul(t,k,(1.5,1.45,1.3)))
    k=mixc(t,plage(t,_ao(t,ombre),.08,.80,.88,0),k,_mul(t,k,(.17,.13,.09))); L(t,k,p.inputs['Base Color']); p.inputs['Roughness'].default_value=rug; p.inputs['Specular IOR Level'].default_value=spec; bosse(t,p,n,.4,.010); return m
def m_bambou_o(nom,c,c2,vert=.35):
    """le bambou mûr : miel et brun, un anneau clair sous le nœud sombre, des fibres en long, du vert qui reste"""
    m,t,p=nt(nom); f=t.nodes.new('ShaderNodeMath'); f.operation='FRACT'; L(t,_attr(t,'noeud'),f.inputs[0]); f=f.outputs[0]; v=_fil(t,(1.2,9.,9.)); n=_bruit(t,v,1.,6,.66,.3); n2=_bruit(t,_fil(t,(.6,30,30)),1.,3); k=ramp(t,n,[(.26,tuple(x*.42 for x in c)),(.46,c),(.62,c2),(.80,tuple(min(1,x*1.35) for x in c2))]); r=ile(t); h=t.nodes.new('ShaderNodeHueSaturation'); L(t,k,h.inputs['Color']); L(t,plage(t,r,0,1,.72,1.22),h.inputs['Value']); k=h.outputs[0]
    if vert: k=mixc(t,plage(t,bruit(t,1.3,3).outputs[0],.52,.72,0,vert),k,(.165,.170,.032))
    k=mixc(t,plage(t,n2,.55,.72,0,.5),k,_mul(t,k,(.40,.34,.28))); k=mixc(t,ramp(t,f,[(0,(.9,)*3),(.030,(.85,)*3),(.06,(0,)*3),(.94,(0,)*3),(1.,(.8,)*3)]),k,(.055,.028,.012)); k=mixc(t,ramp(t,f,[(0,(0,)*3),(.06,(0,)*3),(.10,(.6,)*3),(.17,(0,)*3)]),k,(.60,.44,.20)); k=mixc(t,plage(t,_ao(t,.14),.10,.80,.85,0),k,_mul(t,k,(.16,.12,.09))); L(t,k,p.inputs['Base Color']); p.inputs['Roughness'].default_value=.55; p.inputs['Specular IOR Level'].default_value=.30; bosse(t,p,n,.45,.02); return m
def m_corde_o(nom,c):
    m,t,p=nt(nom); w=t.nodes.new('ShaderNodeTexWave'); w.wave_type='BANDS'; w.bands_direction='DIAGONAL'; w.inputs['Scale'].default_value=13; w.inputs['Distortion'].default_value=2.; o=t.nodes.new('ShaderNodeTexCoord'); L(t,o.outputs['Object'],w.inputs['Vector']); n=bruit(t,9,4).outputs[0]; k=ramp(t,n,[(.28,tuple(x*.55 for x in c)),(.50,c),(.74,tuple(min(1,x*1.5) for x in c))]); k=mixc(t,plage(t,w.outputs['Fac'],.0,.55,.55,0),k,tuple(x*.32 for x in c)); k=mixc(t,plage(t,_ao(t,.07),.10,.75,.85,0),k,tuple(x*.13 for x in c)); L(t,k,p.inputs['Base Color']); p.inputs['Roughness'].default_value=.9; bosse(t,p,w.outputs['Fac'],.5,.012); return m
def m_enduit_o(nom,c):
    """l'enduit de terre : ocre, taché, fendu, sali au pied"""
    m,t,p=nt(nom); n=bruit(t,1.6,7).outputs[0]; n2=bruit(t,8.,6).outputs[0]; f=lambda k:tuple(min(1,x*k) for x in c); k=ramp(t,n,[(.28,f(.62)),(.46,f(.92)),(.60,f(1.10)),(.76,f(1.42))]); k=mixc(t,plage(t,n2,.55,.72,0,.45),k,f(.55)); o=t.nodes.new('ShaderNodeTexCoord'); vo=t.nodes.new('ShaderNodeTexVoronoi'); vo.feature='DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value=1.7; ad=t.nodes.new('ShaderNodeVectorMath'); ad.operation='ADD'; L(t,o.outputs['Object'],ad.inputs[0]); nn=t.nodes.new('ShaderNodeTexNoise'); nn.inputs['Scale'].default_value=3.; nn.inputs['Detail'].default_value=5; q=t.nodes.new('ShaderNodeVectorMath'); q.operation='SCALE'; q.inputs['Scale'].default_value=.45; L(t,nn.outputs['Color'],q.inputs[0]); L(t,q.outputs[0],ad.inputs[1]); L(t,ad.outputs[0],vo.inputs['Vector'])
    fe=_calc(t,'MULTIPLY',plage(t,vo.outputs['Distance'],.0,.020,1,0),plage(t,n,.44,.58,0,.85)); k=mixc(t,fe,k,f(.22)); s=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,o.outputs['Object'],s.inputs[0]); k=mixc(t,plage(t,_ao(t,.45,8),.25,.95,.80,0),k,f(.17)); L(t,k,p.inputs['Base Color']); p.inputs['Roughness'].default_value=.95; p.inputs['Specular IOR Level'].default_value=.15; bosse(t,p,_calc(t,'ADD',_calc(t,'MULTIPLY',n2,.6),plage(t,fe,0,1,.5,0)),.8,.05); return m
def m_peint_o(nom,c,dessous,ecaille=.45,ech=4.):
    """une peinture passée sur l'enduit ou la pierre, et ce qu'on voit dessous là où elle est tombée"""
    m,t,p=nt(nom); n=bruit(t,ech,7).outputs[0]; n2=bruit(t,2.6,5).outputs[0]; f=lambda k:tuple(min(1,x*k) for x in c); k=ramp(t,n2,[(.28,f(.60)),(.50,c),(.74,f(1.35))]); k=mixc(t,plage(t,n,.62-.22*ecaille,.67-.22*ecaille,0,.92),k,dessous); k=mixc(t,plage(t,_ao(t,.22),.15,.85,.75,0),k,f(.16)); L(t,k,p.inputs['Base Color']); p.inputs['Roughness'].default_value=.9; p.inputs['Specular IOR Level'].default_value=.15; bosse(t,p,n,.35,.02); return m
def m_terre_o(nom='terre_o',nu=False):
    """le sol de la jungle : terre brune, mousse par plaques, feuilles mortes"""
    m,t,p=nt(nom); n=bruit(t,1.25,7).outputs[0]; n2=bruit(t,7.,6).outputs[0]; n3=bruit(t,22.,3).outputs[0]; k=ramp(t,n2,[(.28,(.040,.028,.016)),(.50,(.088,.062,.036)),(.72,(.160,.118,.070))]); ve=ramp(t,n2,[(.28,(.024,.038,.007)),(.48,(.060,.084,.014)),(.64,(.112,.136,.024)),(.80,(.180,.186,.042))]); k=mixc(t,1.,k,(1.75,1.62,1.45),'MULTIPLY') if nu else k; k=mixc(t,plage(t,n,.62,.74,0,.7) if nu else plage(t,n,.40,.52,0,1),k,ve); k=mixc(t,plage(t,n3,.62,.70,0,.6),k,(.230,.150,.060)); L(t,k,p.inputs['Base Color']); p.inputs['Roughness'].default_value=.95; p.inputs['Specular IOR Level'].default_value=.12; bosse(t,p,_calc(t,'ADD',_calc(t,'MULTIPLY',n2,.7),_calc(t,'MULTIPLY',n3,.3)),.9,.06); return m
def m_verre_o(nom='obsidienne_o'):
    """l'obsidienne : un verre noir taillé, des reflets francs, un éclat brun au bord mince"""
    m,t,p=nt(nom); n=bruit(t,1.8,4).outputs[0]; k=ramp(t,n,[(.30,(.004,.004,.006)),(.55,(.010,.010,.014)),(.72,(.030,.028,.036)),(.86,(.085,.030,.016))]); k=mixc(t,1.,k,ramp(t,ile(t),[(.50,(0,0,0)),(.66,(.022,.022,.026)),(.80,(.075,.075,.082)),(.93,(.21,.21,.22))]),'ADD'); L(t,k,p.inputs['Base Color']); p.inputs['Roughness'].default_value=.17; p.inputs['Specular IOR Level'].default_value=.55; p.inputs['Coat Weight'].default_value=.30; p.inputs['Coat Roughness'].default_value=.04; bosse(t,p,bruit(t,5.,3).outputs[0],.14,.03); return m
def m_robe_o(nom='conque_o'):
    """une matière lisse qui prend sa couleur aux points (la conque)"""
    m,t,p=nt(nom); n=bruit(t,9.,4).outputs[0]; k=mixc(t,plage(t,n,.35,.75,0,.35),_attr(t,'robe','Color'),(.36,.20,.11)); L(t,k,p.inputs['Base Color']); p.inputs['Roughness'].default_value=.45; p.inputs['Specular IOR Level'].default_value=.4; bosse(t,p,n,.15,.02); return m
def matieres_oce():
    if getattr(X,'ocelan',False): return X
    matieres_bor(); EJ.X=X; EJ.ES.X=X; EJ.mat_(); X.boreal=False; X.ocelan=True
    X.pierre=m_pierre_o(); X.lame=m_lame_o(); X.feuille=m_lame_o('feuille_o',.46,.30,.16,.35); X.mousse_=m_lame_o('mousse_o',.90,.30,.07,.10); X.bamb=m_bambou_o('bambou_o',(.285,.150,.050),(.460,.280,.105)); X.bambf=m_bambou_o('bambouf_o',(.170,.086,.034),(.300,.170,.066),.2)
    X.brun=m_vieux('brun_o',(.175,.095,.046),.24,.50,0,.08,9,(.46,.29,.145)); X.sombre_=m_vieux('sombre_o',(.098,.056,.032),.24,.45,0,.08); X.boisc2=m_vieux('boisc_o',(.265,.158,.082),.24,.5,0,.10); X.planche=X.sombre_; X.poutre=X.brun; X.pieu=X.tronc=X.brun; X.bout=m_bout('bout_o',(.50,.31,.145)); X.aubier=X.bout; X.bardeau=X.sombre_
    X.corde=X.corde_=X.cordage=m_corde_o('corde_o',(.470,.300,.130)); X.osier=m_corde_o('osier_o',(.420,.245,.085)); X.enduit=m_enduit_o('enduit_o',(.520,.330,.155)); X.rouge_=m_peint_o('rouge_o',(.270,.024,.021),(.40,.25,.125),.30); X.creme=m_peint_o('creme_o',(.620,.500,.320),(.270,.030,.024),.42,7.); X.stuc=m_peint_o('stuc_o',(.560,.470,.330),(.25,.20,.14),.20)
    X.terre_o=m_terre_o(); X.sol_nu=m_terre_o("sol_nu",True); X.gel=X.sable=X.mousse=X.terre_o; X.noir=m_uni('noir_o',(.030,.023,.018),.95); X.vasque=m_roc_gris('vasque_o',(.070,.060,.054),.10); X.cuite=m_peint_o('cuite_o',(.300,.085,.036),(.42,.20,.09),.15); X.cuitc=m_peint_o('cuitc_o',(.480,.330,.185),(.26,.13,.06),.25); X.obs=m_verre_o(); X.conque=m_robe_o()
    X.roche=m_roc_gris('roche_o',(.225,.180,.136),.14,.85); X.moellon=X.mur=X.mur2=X.pave=X.pave2=X.dalle=X.roche; X.brin=clair(F('brin_o',(.055,.105,.012),(.120,.185,.026),(.230,.290,.060)),.40); X.joint=m_uni('joint_o',(.045,.038,.030),.95); X.houille=X.obs; X.eau_o=m_nappe('eau_o',(.026,.125,.105)); X.mais=m_uni('mais_o',(.78,.46,.055),.55,0,.35,16); X.fer=m_uni('fer_o',(.085,.080,.080),.55,.4,.35,7); X.boisb_=m_vieux('boisb_o',(.350,.190,.074),.22,.45,0,.03,9,(.66,.42,.18)); X.braise_o=m_cristal('braise_o',(1.,.26,.035),.9); X.bleu_uni=X.bleui_o=J.tisse_('bleu_o','oce-uni',False,.88,.004,.20)
    for m in {v for v in vars(X).values() if isinstance(v,bpy.types.Material) and v.node_tree}: veille(m)
    for k,f in(('tenture','oce-tenture'),('tenture_s','oce-soleil'),('tapis_','oce-tapis'),('draperie','oce-draperie')): setattr(X,k,J.tisse_(f,f,k=='draperie',.88,.004,.20)); veille(getattr(X,k))
    X.equipe=(X.tenture,X.tenture_s,X.tapis_,X.draperie,X.bleu_uni,X.frise,X.pl_b,X.bleu_); X.drap=X.bleui=X.tenture; X.fond=X.bleu_; return X
# ======== les pierres : chacune par ses huit coins (bas 0-3, haut 4-7, en tournant)
def _gabarit():
    S_=[(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]; ix={s:i for i,s in enumerate(S_)}; vo=np.array([[ix[tuple(-v if k==a else v for k,v in enumerate(s))] for a in range(3)] for s in S_]); D_=lambda i,a:3*i+a; I_=lambda i,a:24+3*i+a; F=[]; P=np.array(S_,float)
    for a in range(3):
        u,w=[k for k in range(3) if k!=a]
        for s in(-1,1):
            q=[]
            for x,y in((-1,-1),(1,-1),(1,1),(-1,1)): t=[0,0,0]; t[a]=s; t[u]=x; t[w]=y; q.append(ix[tuple(t)])
            F.append([I_(i,a) for i in q]); F+=[[D_(q[j],a),D_(q[(j+1)%4],a),I_(q[(j+1)%4],a),I_(q[j],a)] for j in range(4)]
    for a in range(3):
        u,w=[k for k in range(3) if k!=a]
        for x in(-1,1):
            for y in(-1,1): t=[0,0,0]; t[u]=x; t[w]=y; t[a]=-1; i=ix[tuple(t)]; t[a]=1; j=ix[tuple(t)]; F.append([D_(i,u),D_(j,u),D_(j,w),D_(i,w)])
    F+=[[D_(i,0),D_(i,1),D_(i,2)] for i in range(8)]
    pt=lambda k:np.array([[sum((P[vo[i][q]]-P[i])*k for q in range(3) if q!=a)+P[i] for a in range(3)] for i in range(8)]).reshape(-1,3); D=np.r_[pt(.1),pt(.2)]
    for q in F:
        n=np.cross(D[q[1]]-D[q[0]],D[q[2]]-D[q[0]])
        if n@D[q].mean(0)<0: q.reverse()
    q4=np.array([f for f in F if len(f)==4]); q3=np.array([f for f in F if len(f)==3]); return vo,q4,q3
_GAB=None; PIERRE=ar(.234,.183,.131); DALLE=ar(.276,.217,.158); ROUGE_P=ar(.31,.27,.22)
def blocs_o(L_,g=1,b=.035,coul=PIERRE,var=.17,mousse=.45,peint=0.,joint=.012,bombe=.014,nom='pierres',use=.020):
    """des pierres taillées à la main, en un seul maillage : coins tirés, arêtes mangées, faces à peine bombées ; mousse et peint : un nombre, ou une fonction du centre"""
    global _GAB
    if not L_: return []
    if LEGER:
        # six faces par pierre ; les joints et les arêtes usées sont peints : chaque coin sait où il est dans sa face (« coin », « demi »), chaque bord s'il touche une autre pierre (« bords »)
        Q=np.asarray(L_,float); n=len(Q); R=R_(g); c=Q.mean(1); C=np.asarray(coul,float)[None]*np.clip(1+R.normal(0,var,(n,1)),.45,1.7)*(1+R.normal(0,.030,(n,3))); fn=lambda f:np.array([float(f(q)) for q in c]) if callable(f) else np.full(n,float(f))
        V_=Q[:,np.array([(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])]; eu=(V_[:,:,1]-V_[:,:,0]+V_[:,:,2]-V_[:,:,3])/2; ev=(V_[:,:,3]-V_[:,:,0]+V_[:,:,2]-V_[:,:,1])/2; hu,hv=np.linalg.norm(eu,axis=2)/2,np.linalg.norm(ev,axis=2)/2; no=nz_(np.cross(eu,ev)); mi=V_.mean(2); no=no*np.sign(((mi-c[:,None])*no).sum(2)+1e-12)[...,None]
        pt=np.stack([(V_[:,:,1]+V_[:,:,2])/2+nz_(eu)*.05,(V_[:,:,0]+V_[:,:,3])/2-nz_(eu)*.05,(V_[:,:,2]+V_[:,:,3])/2+nz_(ev)*.05,(V_[:,:,0]+V_[:,:,1])/2-nz_(ev)*.05],2)-no[:,:,None]*.05; pt=pt.reshape(-1,3); of=(no*mi).sum(2); bo=np.concatenate([((np.einsum('pk,nfk->pnf',pt[s:s+1500],no)-of[None]).max(2).min(1)<.006) for s in range(0,len(pt),1500)]).reshape(n,6,4).astype('f4')
        ob=objet('equipier',V_.reshape(-1,3).tolist(),np.arange(n*24).reshape(-1,4).tolist(),X.pierre,False); A=ob.data.attributes; A.new('robe','FLOAT_COLOR','POINT').data.foreach_set('color',np.repeat(np.c_[np.clip(C,.004,.95),np.ones(n)],24,0).astype('f4').ravel())
        for k,v in(('arete',np.full(n,.0)),('mousse',fn(mousse)),('peint',fn(peint))): A.new(k,'FLOAT','POINT').data.foreach_set('value',np.repeat(v,24).astype('f4'))
        sg=np.array([(-1,-1),(1,-1),(1,1),(-1,1)]); de=np.stack([hu,hv],2)[:,:,None]; A.new('coin','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.concatenate([de*sg,np.ones((n,6,4,1))],3).astype('f4').ravel()); A.new('demi','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.repeat(np.concatenate([de,np.ones((n,6,1,1))],3),4,2).astype('f4').ravel()); A.new('bords','FLOAT_COLOR','POINT').data.foreach_set('color',np.repeat(bo[:,:,None],4,2).ravel())
        return [ob]
    _GAB=_GAB or _gabarit(); vo,q4,q3=_GAB; R=R_(g); Q=np.asarray(L_,float); n=len(Q); c=Q.mean(1,keepdims=True); dg=np.linalg.norm(Q[:,0]-Q[:,6],axis=1)[:,None,None]; Q=Q+(c-Q)*np.minimum(joint/np.maximum(dg*.5,.02),.25)+R.normal(0,use*.5,(n,8,3))*np.minimum(1,dg)
    E_=Q[:,vo]-Q[:,:,None]; ln=np.linalg.norm(E_,axis=3,keepdims=True); U_=E_/np.maximum(ln,1e-6); ch=b*R.uniform(.55,1.35,(n,8,1,1))*(1+1.7*(R.uniform(0,1,(n,8,1,1))>.86)); e1=U_*np.minimum(ch,ln*.32); e2=U_*np.minimum(ch+.045,ln*.42); som=lambda e:Q[:,:,None]+e.sum(2,keepdims=True)-e
    D=som(e1); I=som(e2); N=nz_(I-c[:,:,None]) ; ax=-U_; I=I+ax*bombe*R.uniform(-.55,1.5,(n,8,3,1)); P=np.concatenate([D.reshape(n,24,3),I.reshape(n,24,3)],1); P=P.reshape(-1,3); o=(np.arange(n)*48)[:,None,None]; fs=(q4[None]+o).reshape(-1,4).tolist()+(q3[None]+o).reshape(-1,3).tolist()
    C=np.asarray(coul,float); C=C[None]*np.clip(1+R.normal(0,var,(n,1)),.45,1.7)*(1+R.normal(0,.030,(n,3))); fn=lambda f:np.array([float(f(q)) for q in c[:,0]]) if callable(f) else np.full(n,float(f)); ob=objet(nom,P.tolist(),fs,X.pierre,False); A=ob.data.attributes
    A.new('robe','FLOAT_COLOR','POINT').data.foreach_set('color',np.repeat(np.c_[np.clip(C,.004,.95),np.ones(n)],48,0).astype('f4').ravel())
    for k,v in(('arete',np.tile(np.r_[np.ones(24),np.zeros(24)],n)),('mousse',np.repeat(fn(mousse),48)),('peint',np.repeat(fn(peint),48))): A.new(k,'FLOAT','POINT').data.foreach_set('value',v.astype('f4'))
    return [ob]
def pv(x0,x1,y0,y1,z0,z1): return [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
def tourne_(L_,a,p=(0,0,0)): c,s=cos(a),sin(a); Q=np.asarray(L_,float).reshape(-1,8,3); return list(np.stack([Q[...,0]*c-Q[...,1]*s+p[0],Q[...,0]*s+Q[...,1]*c+p[1],Q[...,2]+p[2]],-1))
def rangs_(z0,z1,n,R,var=.16): h=1+R.uniform(-var,var,n); return np.r_[z0,z0+(z1-z0)*np.cumsum(h)/h.sum()]
def assises_o(hx,hy,z0,z1,talus=0.,rangs=3,lb=.42,ep=.30,g=1,trous=(),saute=None,centre=(0,0),cotes=(0,1,2,3),zr=None):
    """une ceinture de murs en talus, rang par rang, les angles croisés ; trous : (côté, x0, x1, z0, z1) ; côté 0 la façade (-Y), 1 le flanc (+X), 2 le dos, 3 l'autre flanc"""
    ep=min(ep,.8*min(hx,hy)); R=R_(g); L_=[]; Zr=np.array(zr) if zr is not None else rangs_(z0,z1,rangs,R)
    for r in range(len(Zr)-1):
        za,zb=Zr[r],Zr[r+1]; ea,eb=[talus*(z-z0)/(z1-z0) for z in(za,zb)]
        for k,(l,h) in enumerate(((hx,hy),(hy,hx),(hx,hy),(hy,hx))):
            if k not in cotes: continue
            re_=0 if (r+k)%2==0 else ep; n=max(1,int(round(2*(l-ea-re_)/(lb*R.uniform(.85,1.15))))); X_=np.linspace(-1,1,n+1); X_[1:-1]+=R.uniform(-.24,.24,n-1)*2/n; la=l-ea-re_; T_=[(a,b) for q,a,b,c,d in trous if q==k and c<(za+zb)/2<d]; X_=X_*la
            for a,b in T_: X_=np.r_[[x for x in X_ if not(a-.10<x<b+.10)],a,b]; X_=np.sort(X_)
            for i in range(len(X_)-1):
                xa,xb=X_[i],X_[i+1]
                if any(a-1e-4<=(xa+xb)/2<=b for a,b in T_): continue
                f=(l-eb-re_)/la; xc,xd=(xa*f if i==0 else xa),(xb*f if i==len(X_)-2 else xb); q=[(xa,-(h-ea),za),(xb,-(h-ea),za),(xb,-(h-ea)+ep,za),(xa,-(h-ea)+ep,za),(xc,-(h-eb),zb),(xd,-(h-eb),zb),(xd,-(h-eb)+ep,zb),(xc,-(h-eb)+ep,zb)]; q=np.array([{0:(x,y),1:(-y,x),2:(-x,-y),3:(y,-x)}[k]+(z,) for x,y,z in q])+(*centre,0); m=q.mean(0)
                if not(saute and saute(m)): L_.append(q)
    return L_
def dalles_o(x0,x1,y0,y1,z,ep=.10,l=.46,g=1,saute=None,var=.012):
    """un dallage : des rangs de largeurs inégales, les joints décalés"""
    R=R_(g); L_=[]; ny=max(1,round((y1-y0)/l)); Y=rangs_(y0,y1,ny,R,.18)
    for j in range(ny):
        nx=max(1,round((x1-x0)/(l*R.uniform(.9,1.3)))); X_=rangs_(x0,x1,nx,R,.28)
        for i in range(nx):
            if saute and saute(((X_[i]+X_[i+1])/2,(Y[j]+Y[j+1])/2,z)): continue
            L_.append(pv(X_[i],X_[i+1],Y[j],Y[j+1],z-ep,z+R.uniform(-var,var)))
    return L_
def coeur(hx,hy,z0,z1,talus=0.,e=.10,centre=(0,0)):
    """la masse sombre derrière les pierres : aucun jour entre les joints"""
    a,b=hx-e,hy-e; c,d=a-talus,b-talus; return [objet('coeur',[(x+centre[0],y+centre[1],z0) for x,y in((-a,-b),(a,-b),(a,b),(-a,b))]+[(x+centre[0],y+centre[1],z1) for x,y in((-c,-d),(c,-d),(c,d),(-c,d))],[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)],X.joint,False)]
def marches_o(l,n,h,run,g=1,lb=.55,z0=0.,ep=.30):
    """les marches d'un escalier qui descend vers -Y depuis y=0, z=h : (les contremarches, les dalles qui débordent)"""
    R=R_(g); B=[]; C=[]; pz=(h-z0)/n; e=min(.075,pz*.42)
    for i in range(n):
        y0=-run*(n-i); z=z0+pz*(i+1)
        for L_,(a,b,c,d),k in((B,(y0+.014,y0+run+ep,z-pz-.03,z-e),max(1,round(l/(lb*R.uniform(.8,1.1))))),(C,(y0-.006,y0+run+ep*.8,z-e,z),max(1,round(l/(lb*R.uniform(1.0,1.5)))))):
            X_=rangs_(-l/2,l/2,k,R,.22); L_+=[pv(X_[j],X_[j+1],a+R.uniform(-.010,.010),b,c,d+(R.uniform(-.006,.006) if L_ is C else 0)) for j in range(k)]
    return B,C
def rampe_o(x0,x1,h,L_,g=1,saillie=.22,ep=.17,n=8,z0=0.,rang=.42,fond=.0,pied=0.):
    """l'échiffre d'un escalier (le haut en y=0, z=h ; le pied en y=-L_) : des rangs de pierres coupés par la pente, et la grande bande de dalles posée dessus"""
    R=R_(g); B=[]; C=[]; s=(h-z0)/L_; u=math.hypot(1,s); zp=lambda y:h+s*y+saillie; yp=lambda z:(z-h-saillie)/s; nr=max(1,round((h-z0)/rang)); Z_=rangs_(z0,h+saillie-ep*u,nr,R,.12)
    for r in range(nr):
        za,zb=Z_[r],Z_[r+1]; ya,yb=[max(yp(q+ep*u),-L_-pied) for q in(za,zb)]; m=max(1,round((fond-yb)/.52)); Y=np.linspace(0,1,m+1); Y[1:-1]+=R.uniform(-.2,.2,m-1)/m
        for i in range(m): a0,a1=ya+(fond-ya)*Y[i],ya+(fond-ya)*Y[i+1]; b0,b1=yb+(fond-yb)*Y[i],yb+(fond-yb)*Y[i+1]; a0,b0=(a0,b0) if i==0 else (b0,b0); a1,b1=(b1,b1); B.append([(x0+.02,a0,za),(x1-.02,a0,za),(x1-.02,a1,za),(x0+.02,a1,za),(x0+.02,b0,zb),(x1-.02,b0,zb),(x1-.02,b1,zb),(x0+.02,b1,zb)])
    T=rangs_(-L_-pied,0,n,R,.10)
    for i in range(n): a,b=T[i],T[i+1]; za,zb=zp(a),zp(b); e=ep*u; C.append([(x0,a,za-e),(x1,a,za-e),(x1,b,zb-e),(x0,b,zb-e),(x0,a,za),(x1,a,za),(x1,b,zb),(x0,b,zb)])
    return B,C
def rochers_o(P,g=0):
    """des rochers arrondis, fendus, moussus : (x, y, taille)"""
    O=[]
    for i,(x,y,s) in enumerate(P):
        q=R_(5200+g*37+i); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=(3 if s>.16 else 2) if LEGER else 4 if s>.2 else 3,radius=1); p=np.array([v.co[:] for v in bm.verts]); fs=[tuple(v.index for v in f.verts) for f in bm.faces]; bm.free(); a=q.uniform(0,tau); o_=float(q.uniform(0,90)); D=nz_(q.normal(size=(16,3))*(1,1,.8)); k=q.uniform(.68,.90,16); d=np.maximum(p@D.T,.05); m=-np.log(np.exp(-40*np.concatenate([k/d,np.ones((len(p),1))],1)).sum(1))/40; H=float(q.uniform(.80,1.05)); vs=[]
        for v,e in zip(p,m): e=e*(1+.05*perlin.noise(V(v*2.0)+V((o_,0,0)))+.022*perlin.noise(V(v*7))); w=v*e*np.array((1.10,.88,H))*s*1.1; vs.append((x+w[0]*cos(a)-w[1]*sin(a),y+w[0]*sin(a)+w[1]*cos(a),s*H*.40+w[2]))
        O.append(en_pierre(objet('roc',vs,fs,X.pierre,True),PIERRE*q.uniform(.85,1.25),q.uniform(.35,.72)))
    return O
def en_pierre(o,coul=PIERRE,mousse=.4,peint=0.,arete=.25):
    """donne à un maillage quelconque la pierre des Océlans"""
    n=len(o.data.vertices); A=o.data.attributes; A.new('robe','FLOAT_COLOR','POINT').data.foreach_set('color',np.tile([*coul,1.],n).astype('f4'))
    for k,v in(('arete',arete),('mousse',mousse),('peint',peint)): A.new(k,'FLOAT','POINT').data.foreach_set('value',np.full(n,v,'f4'))
    o.data.materials.clear(); o.data.materials.append(X.pierre); return o
# ======== les lames : palmes, feuilles, franges, mousse, dans un seul maillage
def lames(nom,P,D,N,L_,W,C,courbe=0.,vrille=0.,mat=None,n=7,profil=None,pli=.25,pied=.60,bout=1.10,C2=None,ombre=(0.,.45)):
    """des lames : pied P, sens D, face N, longueur, demi-largeur, couleur ; courbe : la retombée vers le dos, vrille : le fléchissement de côté ; pied, bout : la valeur de la couleur au pied et à la pointe"""
    P,D,N=[np.asarray(a,float).reshape(-1,3) for a in(P,D,N)]; k=len(P)
    if not k: return []
    if LEGER:
        q=min(1.,GARDE.get(nom,.5)*(.80+220./k if nom=='palmes' else 1.)) if k>12 else 1.; m=max(8,int(k*q)) if k>12 else k; ix=np.minimum(((np.arange(m)+R_(k).uniform(0,1,m))*k/m).astype(int),k-1); s_=lambda a:np.asarray(a,float)[ix] if np.ndim(a) and len(np.asarray(a))==k and m<k else a; P,D,N=[a_[ix] if len(a_)==k else a_ for a_ in(P,D,N)]; L_,W,C,courbe,vrille,C2=s_(L_),s_(W),s_(C),s_(courbe),s_(vrille),(None if C2 is None else s_(C2)); W=np.asarray(W,float)*(k/m)**.62; k=m; n=3 if n<9 else 4; nom='brins'
    f=lambda a:np.broadcast_to(np.asarray(a,float).reshape(-1,1,1) if np.ndim(a) else np.full((1,1,1),float(a)),(k,1,1)); d=nz_(D); N=nz_(N-d*(N*d).sum(1,keepdims=True)); X_=np.cross(N,d); T=np.linspace(0,1,n); pr=profil or (lambda t:np.where(t<.35,.50+.50*np.sin(np.clip(t/.35,0,1)*pi/2),np.cos(np.clip((t-.35)/.65,0,1)**1.5*pi/2)**.80)); w=np.maximum(pr(T),.04)[None,:,None]; t=T[None,:,None]
    S_=P[:,None]+d[:,None]*f(L_)*(t-.12*f(courbe)**2*t**3)-N[:,None]*f(L_)*f(courbe)*t**2+X_[:,None]*f(L_)*f(vrille)*t**2; W_=f(W)*w; G_=S_-X_[:,None]*W_-N[:,None]*W_*pli; H_=S_+X_[:,None]*W_-N[:,None]*W_*pli; vs=np.stack([G_,S_,H_],2).reshape(-1,3); o=(np.arange(k)*3*n)[:,None,None]; i=np.arange(n-1)[None,:,None]*3+o; q=np.concatenate([i,i+1,i+4,i+3],2).reshape(-1,4); q2=q+1; fs=np.concatenate([q,q2]).tolist()
    C=np.asarray(C,float); C=np.broadcast_to(C,(k,3))[:,None]*(pied+(1-pied)*np.clip((T-ombre[0])/(ombre[1]-ombre[0]),0,1)+(bout-1)*np.clip((T-.55)/.45,0,1))[None,:,None]
    if C2 is not None: q_=np.clip((T-.55)/.45,0,1)[None,:,None]**1.5*.8; C=C*(1-q_)+np.asarray(C2,float).reshape(-1,1,3)*q_
    if LEGER:
        F_=np.asarray(fs); nf=np.cross(vs[F_[:,1]]-vs[F_[:,0]],vs[F_[:,2]]-vs[F_[:,0]]); la=F_[:,0]//(3*n); so=np.bincount(la,(nf*np.broadcast_to(N,(k,3))[la]).sum(1),minlength=k); F_[so[la]<0]=F_[so[la]<0][:,::-1]; fs=F_.tolist()
    ob=objet(nom,vs.tolist(),fs,mat or X.lame,True); A=ob.data.attributes; A.new('robe','FLOAT_COLOR','POINT').data.foreach_set('color',np.repeat(np.concatenate([np.clip(C,.002,.95),np.ones((k,n,1))],2),3,1).astype('f4').ravel()); br=np.zeros((k,n,3,3),'f4'); br[...,0]=(-1,0,1); br[...,1]=T[None,:,None]; A.new('bro','FLOAT_VECTOR','POINT').data.foreach_set('vector',br.ravel()); return [ob]
PAILLE=ar((.400,.262,.098),(.300,.188,.066),(.210,.126,.046),(.330,.250,.130),(.140,.084,.034)); PAILLE_V=ar((.190,.180,.042),(.115,.135,.022),(.240,.210,.058)); VERTS=ar((.050,.140,.014),(.085,.190,.020),(.145,.250,.034),(.030,.090,.012)); MOUSSE=ar((.110,.150,.016),(.180,.210,.026),(.260,.265,.045),(.070,.105,.012))
def teintes_p(P,R,vert=.10,g=0):
    """la couleur de chaque palme sèche : dorée, brune, grise ; verte ou moussue par plaques"""
    k=len(P); C=PAILLE[R.choice(5,k,p=(.34,.27,.13,.16,.10))]*R.uniform(.78,1.18,(k,1)); b=np.array([perlin.noise(V((p[0]*1.1+g,p[1]*1.1,p[2]*1.1))) for p in P]); v=R.uniform(0,1,k)<np.clip(vert+(b-.10)*2.0*(vert>0),0,.75); C[v]=PAILLE_V[R.choice(3,v.sum())]*R.uniform(.7,1.15,(v.sum(),1)); return C
def versant(A,B,C_,D_,rangs=4,g=1,dens=.035,larg=.026,vert=.09,ep=.05,fond=True,dessous=False,liens_=True,recouvre=1.34,retombe=.34,leve=.25,touffe=.23):
    """un versant de toit en palmes : A, B l'égout (de gauche à droite, vu du dehors), C_, D_ le faîte (au-dessus de B et de A) ; des rangs de touffes nouées, qui se décollent et se recouvrent, l'égout en franges"""
    A,B,C_,D_=[ar(*p) for p in(A,B,C_,D_)]; R=R_(g); u=nz_(B-A); m=(C_+D_)/2-(A+B)/2; n=nz_(np.cross(u,m)); s=nz_(np.cross(n,u)); H=float((C_-A)@s); la=float((B-A)@u); ug,ud=float((D_-A)@u),float((C_-A)@u); lar=lambda h:(ug*h/H,la+(ud-la)*h/H); O=[]; pas=H/rangs; Ps,Ds,Ns,Ls,Ws,Cb,Vr,To=[[] for _ in range(8)]
    for r in range(rangs+1):
        h0=min(pas*r+(pas*.90 if r<rangs else pas*.45),H-.02); a,b=lar(h0); lg=b-a
        if lg<.10: continue
        nc=max(1,int(round(lg/touffe)))
        for c in range(nc):      # une touffe : une palme pliée, ses lanières serrées au nœud, ouvertes à la pointe
            x0=a+lg*(c+.5+R.uniform(-.22,.22))/nc; k=max(4,int(round(touffe*1.55/dens))); an=R.normal(0,.07); hh=h0+R.uniform(-.06,.06)*pas; lon=pas*(recouvre if r else recouvre*.98)*R.uniform(.90,1.14); to=R.uniform(.78,1.20); le=leve+R.uniform(-.05,.06)
            for i in range(k):
                q=(i+.5)/k*2-1; x=min(max(x0+q*touffe*.42+R.normal(0,.010),a-.03),b+.03); phi=an+q*.20+R.normal(0,.045); d=-s*cos(phi)+u*sin(phi); pl=R.uniform(0,1)
                Ps.append(A+u*x+s*(hh+R.uniform(-.03,.03))+n*(ep*.55+.014*pl)); Ds.append(d+n*(le+R.uniform(-.05,.07)-.05*abs(q))); Ns.append(n); Ls.append(lon*R.uniform(.74,1.10)*(1-.10*abs(q))); Ws.append(larg*R.uniform(.70,1.30)); Cb.append((retombe if r==0 else .17)*R.uniform(.6,1.5)); Vr.append(R.normal(0,.07)); To.append(to)
        if liens_ and r<rangs: a_,b_=lar(h0-.02); O.append(tube('noue',[tuple(A+u*(a_+(b_-a_)*t)+s*(h0-.045+.014*sin(t*31+r))+n*(ep*.55+.030+.012*sin(t*17+r*2))) for t in np.linspace(0,1,max(3,int((b_-a_)/.25)))],.013,X.corde,res=1))
    Ps=np.array(Ps); O+=lames('palmes',Ps,Ds,Ns,Ls,Ws,teintes_p(Ps,R,vert,g)*np.array(To)[:,None],np.array(Cb),np.array(Vr),pied=.20,bout=1.30,ombre=(.14,.72))
    if fond:
        q=[tuple(p+n*(ep*.40)) for p in(A,B,C_,D_)]+[tuple(p-n*(ep*.55)) for p in(A,B,C_,D_)]; O.append(_fond(q))
    if dessous:      # vu d'en bas : les palmes pendent entre les chevrons
        k=int(la*H/.030/.5); h=R.uniform(.0,H,k); a=ug*h/H; b=la+(ud-la)*h/H; x=a+(b-a)*R.uniform(0,1,k); Pd=A+u*x[:,None]+s*h[:,None]-n*(ep*.55+R.uniform(0,.04,k)[:,None]); O+=lames('sous',Pd,-s+u*R.normal(0,.12,k)[:,None]-n*R.uniform(.0,.09,k)[:,None],np.broadcast_to(-n,(k,3)),R.uniform(.40,.75,k),R.uniform(.024,.042,k),teintes_p(Pd,R,.05,g)*.62,.05,R.normal(0,.05,k),n=5)
    return O
def _fond(q):
    k=len(q)//2; return _bloc('sousp',q,[tuple(range(k)),tuple(range(2*k-1,k-1,-1))]+[(i,i+k,(i+1)%k+k,(i+1)%k) for i in range(k)],None,[X.sombre_])
def aretier(a,b,g=1,rangs=5,ouv=.95,n=20,vert=.12,dir_=None):
    """les gerbes qui couvrent l'arête entre deux versants, de l'égout a au faîte b"""
    a,b=ar(*a),ar(*b); R=R_(g); s=nz_(b-a); H=float(np.linalg.norm(b-a)); h_=ar(s[0],s[1],0); u=nz_(np.cross(s,ar(0,0,1))); nn=nz_(np.cross(u,s)); nn=nn if nn[2]>0 else -nn; P,D,N,L_,W,Cb=[[] for _ in range(6)]; pas=H/rangs
    for r in range(rangs+1):
        h=min(pas*r+pas*.88,H-.03)
        for i in range(n): q=(i+.5)/n*2-1; ph=q*ouv+R.normal(0,.05); d=-s*cos(ph)+u*sin(ph)-nn*(.32*abs(q)); P.append(a+s*(h+R.uniform(-.04,.04))+u*q*.05+nn*(.060+.018*(1-abs(q))+.014*r)); D.append(d+nn*.17); N.append(nn+u*q*.7); L_.append(pas*(1.36-.30*abs(q))*R.uniform(.82,1.1)*(1 if r else .82)); W.append(.028*R.uniform(.75,1.3)); Cb.append(R.uniform(.12,.24)+(.05 if r==0 else 0))
    P=np.array(P); return lames('gerbe',P,D,N,L_,W,teintes_p(P,R,vert,g),np.array(Cb),R.normal(0,.05,len(P)),pied=.24,bout=1.28,ombre=(.10,.66))
def faitage(a,b,g=1,noeuds=4,r=.075,dep=.35,bois=None,haut=.10,dens=26):
    """le faîte : les dernières palmes pliées par-dessus, la perche et ses gros nœuds de corde"""
    a,b=ar(*a),ar(*b); R=R_(g); u=nz_(b-a); l=float(np.linalg.norm(b-a)); w=nz_(np.cross(u,ar(0,0,1))); k=int(l*dens); t=R.uniform(0,1,k); s=np.where(np.arange(k)%2,1.,-1.)[:,None]; P=a+u*(t*l)[:,None]+ar(0,0,1)*(.045+R.uniform(0,.03,k))[:,None]; D=w*s*1.0+u*R.normal(0,.16,k)[:,None]-ar(0,0,1)*R.uniform(.35,.70,k)[:,None]; O=lames('faite',P,D,ar(0,0,1)+w*s*.6,R.uniform(.34,.52,k),R.uniform(.026,.044,k),teintes_p(P,R,.10,g),R.uniform(.15,.35,k),R.normal(0,.05,k))
    p,q=a-u*dep+ar(0,0,haut+.02),b+u*dep+ar(0,0,haut); O+=perche(p,q,r,bois); L_=float(np.linalg.norm(q-p))
    for i in range(noeuds): O+=noeud_o(p+(q-p)*((dep+l*(i+.5)/noeuds)/L_+R.uniform(-.01,.01)),u,r,g+i,w)
    return O
# ======== les bois liés
def perche(a,b,r=.07,mat=None,irr=.07):
    """un rondin d'écorce lisse, à peine droit, ses bouts sciés"""
    if LEGER: return bambou(a,b,r,9.,mat or X.brun)
    return troncs_('perche',[(tuple(a),tuple(b),r,r*.92)],mat or X.brun,X.bout,12,irr)
def bambou(a,b,r=.05,entre=.42,mat=None,K=12):
    """un gros bambou : renflé aux nœuds, coupé net ; « noeud » et « fil » portent son grain"""
    K=7 if LEGER else K; a,b=ar(*a),ar(*b); L_=float(np.linalg.norm(b-a)); d=(b-a)/L_; u=nz_(np.cross(d,ar(1,0,0) if abs(d[0])<.8 else ar(0,1,0))); w=np.cross(d,u); g=hasard(); ph=float(g.uniform(.15,.85)); d0=float(g.uniform(3,40)); T=[0.,min(.02,L_*.1)]; k=0; Rr=[r*.90,r]
    while True:
        z=(k+ph)*entre; k+=1
        if z>L_-.05: break
        if z<.05: continue
        for dz,e in(((-.03,1.),(0,1.13),(.03,1.)) if LEGER else ((-.055,1.),(-.018,1.12),(-.004,1.13),(.010,1.05),(.045,.985))):
            if T[-1]<z+dz*1.0<L_-.021: T.append(z+dz); Rr.append(r*e)
    T+=[L_-.02,L_]; Rr+=[r,r*.90]
    if LEGER and (entre>5 or r<.06): T,Rr=[0.,L_],[r,r]
    cb=g.normal(size=(2,2))*L_*.004; vs=[];fl=[];no=[]
    for t,e in zip(T,Rr):
        q=sin(pi*t/L_); c=a+d*t+u*cb[0,0]*q+w*cb[0,1]*q
        for j in range(K): th=tau*j/K; vs.append(c+(u*cos(th)+w*sin(th))*e); fl.append((t+d0,e*cos(th),e*sin(th))); no.append(t/entre-ph+20)
    n=len(T); fs=[(i*K+j,i*K+(j+1)%K,(i+1)*K+(j+1)%K,(i+1)*K+j) for i in range(n-1) for j in range(K)]; mi=[0]*len(fs)+[1,1]; fs+=[tuple(range(K-1,-1,-1)),tuple((n-1)*K+j for j in range(K))]; o=_bloc('bambou',vs,fs,fl,[mat or X.bamb,X.bout],mi); [setattr(f,'use_smooth',len(f.vertices)==4) for f in o.data.polygons]; o.data.attributes.new('noeud','FLOAT','POINT').data.foreach_set('value',np.array(no,'f4')); return [o]
def anneau_(c,d,u,w,r,h,mat=None,K=7): vs=[tuple(c+d*s*z+(u*cos(tau*i/K)+w*sin(tau*i/K))*r*q) for s,z,q in((-1,h,.90),(-1,h*.6,1.),(1,h*.6,1.),(1,h,.90)) for i in range(K)]; return [objet('liens',vs,[(k*K+i,k*K+(i+1)%K,(k+1)*K+(i+1)%K,(k+1)*K+i) for k in range(3) for i in range(K)],mat or X.corde,True)]
def tours(c,axe,r,l=.12,e=.020,mat=None,g=0):
    """des tours de corde serrés autour d'une pièce ronde"""
    c,d=ar(*c),nz_(ar(*axe)); u=nz_(np.cross(d,ar(1,0,0) if abs(d[0])<.8 else ar(0,1,0))); w=np.cross(d,u); n=max(2,int(round(l/(e*1.75))))
    if LEGER: return anneau_(c,d,u,w,r+e*1.1,l*.5,mat)
    R=R_(int(abs(c@ar(131,71,37))*100)%9999+g); j=R.normal(0,.35*e,n+1); return [tube('tours',[tuple(c+d*(-l/2+l*i/(n*12)+j[i//12]*sin(i*.5))+(u*cos(tau*i/12)+w*sin(tau*i/12))*(r+e*.55)) for i in range(n*12+1)],e,mat or X.corde,res=2)]
def noeud_o(c,axe,r,g=0,dehors=None,e=.026):
    """le gros nœud du faîte : des tours croisés qui embrassent la perche et le toit, deux bouts qui pendent"""
    c,d=ar(*c),nz_(ar(*axe)); w=nz_(ar(*dehors)) if dehors is not None else nz_(np.cross(d,ar(0,0,1))); z=np.cross(w,d); z=z if z[2]>0 else -z
    if LEGER: return anneau_(c-z*r*.3,d,w,z,r*1.7+e,.15)
    O=[]; R=R_(900+g)
    for k in range(4): s=(-1,1)[k%2]*(.16+.05*(k//2)); O.append(tube('noeud',[tuple(c-z*r*.55+d*(s*sin(q)*1.0+(k-1.5)*.012)+w*(r*1.55+e)*cos(q)+z*((r*1.55+e)*sin(q)*(1.15 if sin(q)>0 else .9))) for q in np.linspace(0,tau,19)],e,X.corde,True,res=2))
    for s in(-1,1): O+=tours(c+d*s*.055,d,r*1.02,.09,e*.85,g=g)
    for s in(-1,1): t=R.uniform(.05,.12); O.append(tube('bout',[tuple(c+w*s*(r*1.5)+d*t*s-z*.03),tuple(c+w*s*(r*2.6)+d*t*1.6*s-z*(.17)),tuple(c+w*s*(r*2.9)+d*(t*2.1)*s-z*(.30))],e*.75,X.corde,res=2))
    return O
def croise(c,d1,d2,r,e=.020,n=3):
    """la ligature en croix de deux pièces qui se touchent : des boucles d'une diagonale et de l'autre"""
    c,d1,d2=ar(*c),nz_(ar(*d1)),nz_(ar(*d2)); f=nz_(np.cross(d1,d2)); O=[]
    if LEGER: return anneau_(c,d1,d2,f,r*1.6,r*.8)
    for s in(-1,1):
        a=nz_(d1+d2*s); 
        for k in range(n): o=nz_(np.cross(f,a))*(k-(n-1)/2)*e*1.9; O.append(tube('croix',[tuple(c+o+a*(r*1.55)*cos(q)+f*(r*2.05)*sin(q)) for q in np.linspace(0,tau,15)],e,X.corde,True,res=2))
    return O
def poteau_o(p,h,r=.095,mat=None,liens_=(.90,),pied=True,g=0):
    """un poteau de bois rond, ses colliers de corde ; liens_ : à quelles hauteurs (part)"""
    x,y,z=p; O=perche((x,y,z),(x,y,z+h),r,mat,.09)
    for t in liens_: O+=tours((x,y,z+h*t),(0,0,1),r,.15,.021,g=g)
    return O
# ======== les étoffes du camp
def tenture_o(l,h,pointe=0.,barre=True,g=1,vent=.03,frange=.13,mat=None,plat=False,r=.030,bout=.10):
    """une bannière au soleil d'or, pendue à sa barre de bois ; elle descend depuis (0,0,0), dans le plan XZ, la face vers -Y ; pointe : le bas en pointe (part de la hauteur)"""
    R=R_(g); a=R.uniform(0,6,3); bas=lambda u:h*(1-pointe*abs(2*u-1)); f=lambda u,v:A3((u-.5)*l*(1+.015*sin(v*5+a[0])),-r-.012-vent*v*(.6+.8*sin(u*7+a[1]+v*2)*(0 if plat else 1)+.5*sin(v*4+a[2])),-bas(u)*v); O=[EJ.grille('tenture',f,*((4,7) if LEGER else (14,22)),mat or X.tenture_s,lambda u,v:(u,1-v),ep=.016)]
    if frange: O+=frange_o([f(i/24,1) for i in range(25)],frange,g)
    if barre: O+=perche((-l/2-bout,0,0),(l/2+bout,0,0),r,X.boisc2,.05)+[q for s in(-1,1) for q in tours((s*(l/2-.05),0,0),(1,0,0),r,.07,.016,g=g)]
    return O
def frange_o(P,l,g=1,C=(.62,.44,.18),dehors=(0,0,0),pas=.026):
    """les mèches d'or au bas d'une étoffe"""
    P=np.array(P,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=max(3,int(s[-1]/pas)); q=np.linspace(0,s[-1],n); Q=np.stack([np.interp(q,s,P[:,k]) for k in range(3)],1); R=R_(g); t=nz_(P[-1]-P[0]); D=np.tile([0,0,-1.],(n,1))+t*R.normal(0,.05,n)[:,None]+ar(*dehors); return lames('frange',Q+ar(0,0,.012),D,np.tile(np.cross(t,ar(0,0,1)),(n,1)),l*R.uniform(.80,1.12,n),pas*.62,ar(*C)*R.uniform(.65,1.25,(n,1)),0.,R.normal(0,.05,n),n=4,profil=lambda t:np.where(t<.8,1.,.6),pli=.5,pied=.8,bout=.9)
def tapis_o(l,y0,z0,devant,chute,g=1,mat=None):
    """un tapis posé à plat jusqu'au bord (y=0, z=0), qui retombe devant ; il vient de y0 en arrière ; la frange au bout"""
    R=R_(g); a=R.uniform(0,6,2); Lg=y0+chute; r=.05
    def f(u,v):
        s=v*Lg; x=(u-.5)*l*(1+.02*sin(v*6+a[0]))
        if s<y0-r: y,z=y0-s,.022
        elif s<y0+r*.6: q=(s-(y0-r))/(1.6*r)*pi/2; y,z=r*cos(q)-devant,-r+r*sin(pi/2-q)*1.0+.022
        else: y,z=-devant-.012*(1+sin(u*8+a[1]))*min(1,(s-y0)/.2),-(s-y0)-r*.4
        return A3(x,y,z+z0)
    O=[EJ.grille('tapis',f,*((4,12) if LEGER else (16,30)),mat or X.tapis_,lambda u,v:(u,1-v),ep=.022)]; return O+frange_o([f(i/20,1) for i in range(21)],.12,g)
def gerbe_plumes(p,a=0.,s=1.,n=7,ouv=70,bas=0.,g=3):
    """la gerbe de grandes plumes : bleues du camp, le pied rouge"""
    r=math.radians; B_=[];C_=[]
    for i in range(n): q=r(-ouv+2*ouv*i/(n-1)); d=nz((sin(q),-.16,cos(q)+bas)); lo=(.98-.30*abs(sin(q)))*s; B_.append((tuple(d*lo*.26),tuple(d),(0,-1,.1),lo*.80,.085*s,(-.06,-.05*sin(q)))); C_.append((tuple(d*.02+A3(0,-.012,0)),tuple(d),(0,-1,.1),lo*.46,.068*s,(-.03,0)))
    return ici([J.plumes('plb',B_,X.pl_b,g,pointue=True),J.plumes('plr',C_,X.pl_r,g+1,pointue=True)],p,a)
# ======== le feu
def brasero_o(p,s=1.,socle=.55,l=.30,g=1,lueur=16,talus=.05):
    """un pilier de pierres et sa vasque noire où brûle le feu ; socle : la hauteur du pilier (0 : la vasque seule)"""
    O=[]; z=0
    if socle: n=max(1,round(socle/.27)); O+=blocs_o(assises_o(l,l,0,socle-.12,talus,n,.34,l,g)+dalles_o(-l-.03,l+.03,-l-.03,l+.03,socle,.13,.60,g+1),g,.030,mousse=lambda c:.75-.5*c[2]/socle)+coeur(l,l,0,socle-.05,talus,.05); z=socle
    q=.30*s; prof=[(q*.42,.075*s),(q*.62,.085*s),(q*.88,.155*s),(q*1.0,.235*s),(q*1.03,.250*s),(q*1.02,.285*s),(q*.90,.285*s),(q*.80,.215*s),(.001,.20*s)]; F=[rond('vasque',(0,0,z),prof,X.vasque,22),rond('vpied',(0,0,z),[(q*.55,.0),(q*.58,.03*s),(q*.40,.05*s),(q*.44,.085*s)],X.vasque,16)]+[boite('vp',*( (a-.035*s,a+.035*s)),*((b-.035*s,b+.035*s)),z,z+.10*s,X.vasque,.01) for a,b in((q*.52,q*.52),(-q*.52,q*.52),(q*.52,-q*.52),(-q*.52,-q*.52))]
    return ici(O+F+braises((0,0,z+.235*s),q*.74,14,.050*s)+flammes((0,0,z+.215*s),q*.62,.58*s,10)+(feu_lueur((0,-.05,z+.62*s),lueur*s) if lueur else []),p)
# ======== la verdure
def palme_plante(P0,az,el,L_,R,larg=.25,n=18,chute=1.15,C=None):
    """les folioles d'une grande palme : (pied, sens, face, longueur, demi-largeur, couleur)"""
    d=ar(cos(az),sin(az),0); up=ar(0,0,1); w=np.cross(up,d); Q=[]; T=np.linspace(0,1,24); p=ar(*P0); E=[p]; a=el
    for i in range(23): a_=el-chute*(1.25*(i/23)**1.3); p=p+(d*cos(a_)+up*sin(a_))*L_/23; E.append(p)
    E=np.array(E); dq=nz_(np.gradient(E,axis=0)); nn=nz_(np.cross(np.tile(w,(24,1)),dq)*-1); nn=np.where(nn[:,2:]<0,-nn,nn); out=[]
    for i in range(n):
        t=.14+.86*(i/(n-1))**.95; j=min(23,int(t*23)); lo=L_*larg*(.30+1.05*sin(pi*min(1,.10+.80*t))**.9)*(1 if i<n-1 else .75)
        for s in((-1,1) if i<n-1 else (0,)): f=(.42+.55*t); v=dq[j]*f+w*s*(1-.35*t)-up*R.uniform(.02,.14); out.append((E[j],v,nn[j]+dq[j]*-.1,lo*R.uniform(.88,1.1),L_*.030*(1.20-.40*t),C*R.uniform(.72,1.22)))
    return E,out
def plante(p,r=.6,n=11,g=1,el=(.60,1.40),a=0.,ouv=tau,vif=1.,larg=.25):
    """un pied de grandes feuilles découpées, vert vif au cœur"""
    R=R_(g); F=[]; O=[]
    for i in range(n):
        az=a+ouv*(i+R.uniform(.15,.85))/n-ouv/2; e=R.uniform(*el); L_=r*R.uniform(.82,1.18)*(1 if i%3 else .8); C=VERTS[R.choice(4,p=(.36,.34,.16,.14))]*vif; E,q=palme_plante((.02*cos(az),.02*sin(az),0),az,e,L_,R,larg,C=C); F+=q; O.append(E)
    o=lames('plante',*[np.array([q[k] for q in F]) for k in range(6)],courbe=.22,vrille=R.normal(0,.05,len(F)),mat=X.feuille,n=5,pied=.50,bout=1.30,profil=lambda t:np.maximum(.35+.65*np.sin(np.clip(t/.42,0,1)*pi/2),0)*np.cos(np.clip((t-.42)/.58,0,1)*pi/2)**.75); ti=np.concatenate([E[:-1] for E in O]); dt=np.concatenate([np.diff(E,axis=0) for E in O]); o+=lames('tige',ti,dt,np.tile([0,0,1.],(len(ti),1)),np.linalg.norm(dt,axis=1)*1.15,r*.020,ar(.200,.290,.060),mat=X.feuille,n=2,profil=lambda t:np.ones_like(t),pli=-.6,pied=1.,bout=1.); return ici(o,p)
def fleur(p,h=.6,g=1,s=1.):
    """la fleur rouge de la jungle : une hampe, un épi de bractées"""
    R=R_(g); q=R.normal(0,.10,2); top=ar(q[0]*h,q[1]*h,h); n=34; t=np.linspace(0,1,n); a=np.arange(n)*2.4; hh=.34*s; ax=nz_(top); P=top*(1-hh*.55/h)+ax*(t*hh)[:,None]; D=np.stack([np.cos(a),np.sin(a),np.zeros(n)],1)*(.75-.55*t)[:,None]+ax*(.62+.6*t)[:,None]; C=np.array((.62,.016,.022))*R.uniform(.6,1.25,(n,1)); return ici([tube('hampe',[(0,0,0),tuple(top*.6+ar(.01,0,0)),tuple(top)],.016*s,X.brin,res=2)]+lames('fleur',P,D,ax+D*-.3,(.135-.055*t)*s,(.042-.018*t)*s,C,-.25,0.,mat=X.feuille,n=5,pied=.6,bout=1.3,pli=.15),p)
def massif(p,r=.6,g=1,fl=1,n=11,**k):
    """un pied de feuillage et ses fleurs rouges"""
    R=R_(g+70); O=plante(p,r,n,g,**k)
    for i in range(fl): a=R.uniform(-2.6,-.4); O+=fleur((p[0]+r*.32*cos(a),p[1]+r*.32*sin(a),p[2]),r*R.uniform(.95,1.25),g*3+i,.85+.5*r)
    return O
def lierre_o(L_,g=1,dens=1.,ech=1.):
    """des lianes feuillues qui pendent : (point, dehors, longueur, largeur)"""
    R=R_(g); P,D,N,l,W,C=[[] for _ in range(6)]; T=[]
    for p,n,h,w in L_:
        p,n=ar(*p),nz_(ar(*n)); t=nz_(np.cross(n,ar(0,0,1)))
        for b in range(max(1,int(round(w/.11)))):
            x=R.uniform(-.5,.5)*w; hh=h*R.uniform(.45,1.05)*(1-.5*abs(x)/max(w,.01)); m=max(2,int(hh/.042*dens)); a=R.uniform(0,6); q=[p+t*(x+.04*sin(a+z*7))+n*(.035+.015*sin(z*9+a))-ar(0,0,z) for z in np.linspace(0,hh,m)]; T.append(q)
            for i,c in enumerate(q):
                for s in(-1,1):
                    if R.uniform()<.18: continue
                    P.append(c+n*R.uniform(0,.03)); D.append(t*s*R.uniform(.5,1.1)+n*R.uniform(.1,.8)-ar(0,0,R.uniform(.25,1.0))); N.append(n+ar(0,0,.55)+t*R.normal(0,.3)); l.append(R.uniform(.065,.115)*ech); W.append(R.uniform(.021,.034)*ech); C.append(ar(.075,.160,.018)*R.uniform(.5,1.5) if R.uniform()<.72 else ar(.180,.230,.036)*R.uniform(.7,1.2))
    if not P: return []
    return lames('lierre',P,D,N,l,W,C,.25,0.,mat=X.feuille,n=4,pied=.75,bout=1.15,profil=lambda t:np.sin(np.clip(.10+t*.90,0,1)*pi)**.7)
def touffes_m(P,g=1,n=26,r=.10,h=.075):
    """des coussins de mousse : (x, y, z[, taille])"""
    R=R_(g); q=[]; 
    for p in P: s=p[3] if len(p)>3 else 1.; k=int(n*s*s); a=R.uniform(0,tau,k); d=r*s*R.uniform(0,1,k)**.6; q.append(np.c_[p[0]+d*np.cos(a),p[1]+d*np.sin(a),p[2]+(1-(d/(r*s))**2)*h*s*.5,np.cos(a)*d/(r*s),np.sin(a)*d/(r*s),np.full(k,s)])
    if not q: return []
    q=np.concatenate(q); k=len(q); D=np.c_[q[:,3]*.9,q[:,4]*.9,np.full(k,.9)]+R.normal(0,.35,(k,3)); return lames('mousse',q[:,:3]-ar(0,0,.01),D,np.c_[q[:,3],q[:,4],np.full(k,.6)],h*R.uniform(.7,1.4,k)*q[:,5],.020*q[:,5]**.5,MOUSSE[R.choice(4,k,p=(.36,.30,.14,.20))]*R.uniform(.7,1.25,(k,1)),.3,0.,mat=X.mousse_,n=3,pied=.55,bout=1.3,profil=lambda t:1-.8*t**2)
def mousse_bord(P,g=1,pas=.13,part=.65,s=(.6,1.3)):
    """de la mousse le long d'une ligne brisée"""
    R=R_(g); Q=[]
    for a,b in zip(P,P[1:]): a,b=ar(*a),ar(*b); n=max(1,int(np.linalg.norm(b-a)/pas)); Q+=[(*(a+(b-a)*(i+R.uniform())/n),R.uniform(*s)) for i in range(n) if R.uniform()<part*(1+.8*perlin.noise(V(a+(b-a)*i/n)*1.3))]
    return touffes_m(Q,g)
def sol_o(r,g=0,bord_=.86,chemin=lambda x,y:False,n=46,mousses=34):
    """le sol de la jungle au pied du bâtiment : terre et mousse, herbes au bord, cailloux moussus"""
    r2=r if isinstance(r,tuple) else (r,r); R=R_(g+11); f=autour(*r2,.45,g); Q=[]
    for i in range(mousses): a=R.uniform(0,tau); q=f(a)*R.uniform(.70,.98); x,y=q*cos(a),q*sin(a); chemin(x,y) or Q.append((x,y,0,R.uniform(.8,1.9)))
    P=[(q[0],q[1],R.uniform(.06,.13)) for q in Q if R.uniform()<.35]; return terre_battue(f,bord_,X.terre_o)+[brins(int(U(5,9)),.07,U(.08,.20)*1.5,.8,X.brin,.018,p=(x,y,0)) for x,y in bord(r2[0]*.97,r2[1]*.97,n,.82,1.02,chemin,g+3)]+touffes_m(Q,g+5,30)+rochers_o(P,g+9)
# ======== les objets
def jarre_o(p,r=.20,h=.44,genre=0):
    """une jarre peinte : rouge ou claire, ses bandes, ses chevrons"""
    m=(X.cuite,X.cuitc,X.cuitc)[genre%3]; b=(X.cuitc,X.cuite,X.cuite)[genre%3]; pr=lambda z:r*(.55+.45*sin(pi*min(1,z*1.02+.06))**.75) if z<.84 else r*(.66+1.1*(z-.84)); O=[rond('jarre',p,[(.001,0)]+[(pr(z),h*z) for z in np.linspace(.0,1,14)]+[(r*.72,h*1.02),(r*.60,h*.96),(.001,h*.84)],m,20)]
    for a,c in((.62,.66),(.30,.34)): O.append(rond('jb',p,[(pr(z)+.004,h*z) for z in np.linspace(a,c,3)],b,20))
    k=9; B=[]
    for i in range(k):
        for s in(-1,1): q=tau*(i+.25*s)/k; z=.48; B.append((V(p)+V((pr(z)*cos(q),pr(z)*sin(q),h*z)),V(p)+V((pr(z+.0)*cos(q-s*.20),pr(z)*sin(q-s*.20),h*(z+.10*s*(1 if i%2 else -1))))))
    return O+[tube('jm',[a,b_],.011*r/.2,b,res=1) for a,b_ in B]+tours((p[0],p[1],p[2]+h*.86),(0,0,1),pr(.86)*1.0,.04,.013)
def panier_o(p,r=.24,h=.26,plein='mais',g=1):
    """une corbeille d'osier tressée, pleine"""
    R=R_(g); P=[]; m=9; n=26; O=[]
    for j in range(m):
        t=j/(m-1); q=r*(.78+.26*t**.8); O.append(tube('os',[(p[0]+(q+.010*(-1)**(i+j))*cos(tau*i/n),p[1]+(q+.010*(-1)**(i+j))*sin(tau*i/n),p[2]+.02+h*.96*t) for i in range(n)],h/m*.62,X.osier,True,res=1))
    O+=[tube('bo',[(p[0]+r*1.06*cos(tau*i/20),p[1]+r*1.06*sin(tau*i/20),p[2]+h) for i in range(20)],.026,X.osier,True,res=2),rond('dp',p,[(r*.76,.01),(r*.98,h*.8),(.001,h*.86)],X.noir,18)]; k=9 if plein in('mais','courge') else 16
    if plein=='mais':
        for i in range(11): a=R.uniform(0,tau); d=r*.62*R.uniform(0,1)**.5; e=nz_(ar(R.normal(0,.6),R.normal(0,.6),.9)); c=ar(p[0]+d*cos(a),p[1]+d*sin(a),p[2]+h*.86); O+=epi_o(c,e,.24,.036,g+i)
    elif plein=='obs': O+=eclats([(p[0]+r*.60*R.uniform(0,1)**.5*cos(a),p[1]+r*.60*R.uniform(0,1)**.5*sin(a),p[2]+h*(.84+.18*R.uniform())) for a in R.uniform(0,tau,17)],.085,g)
    elif plein=='courge': O+=[q for i in range(5) for a in(R.uniform(0,tau),) for q in courge((p[0]+r*.45*cos(a+i*1.3),p[1]+r*.45*sin(a+i*1.3),p[2]+h*.80),.10,i)]
    elif plein=='feuilles': O+=plante((p[0],p[1],p[2]+h*.7),r*1.1,7,g)
    return O
def epi_o(c,d,l=.22,r=.034,g=1,spathe=True):
    """un épi de maïs : les grains d'or, deux spathes ouvertes au pied"""
    c,d=ar(*c),nz_(ar(*d)); u=nz_(np.cross(d,ar(0,0,1) if abs(d[2])<.9 else ar(1,0,0))); w=np.cross(d,u); O=[tube('epi',[tuple(c+d*l*t) for t in(0,.15,.5,.85,1.)],lambda t:r*(.75+.5*sin(pi*min(1,t*.8+.15))-.65*max(0,t-.8)*3),X.mais,res=4)]; R=R_(g)
    if spathe: k=5; a=R.uniform(0,tau)+tau*np.arange(k)/k; O+=lames('spathe',np.tile(c-d*.02,(k,1)),d*.95+(u*np.cos(a)[:,None]+w*np.sin(a)[:,None])*.42,(u*np.cos(a)[:,None]+w*np.sin(a)[:,None]),l*R.uniform(.55,.85,k),r*.95,PAILLE_V[2]*R.uniform(.8,1.3,(k,1)),.35,0.,n=5)
    return O
def courge(p,r=.13,g=0):
    """une courge côtelée, orange ou verte"""
    C=((.52,.165,.020),(.50,.28,.045),(.120,.170,.030),(.42,.120,.018))[g%4]; n=30; k=9; m=8; H=.74; vs=[];fs=[]
    for j in range(m):
        t=j/(m-1); a=-pi/2+pi*t
        for i in range(n): q=tau*i/n; e=r*max(.02,cos(a))**.8*(1-.10*abs(cos(q*k/2))**6*1.0)*(.94+.06*abs(sin(q*k/2))); vs.append((e*cos(q),e*sin(q),r*H*(1+sin(a)*(1-.16*(abs(cos(a))<.35 and t>.5))))) 
    fs=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(m-1) for i in range(n)]; key='courge%d'%(g%4)
    if not hasattr(X,key): setattr(X,key,m_uni(key,C,.5,0,.35,6)); veille(getattr(X,key))
    return ici([objet('courge',vs,fs,getattr(X,key),True),tube('queue',[(0,0,r*H*1.75),(.01,0,r*H*2.1),(.04,.01,r*H*2.4)],r*.13,X.brin,res=2)],p,g*1.3)
def eclats(P,s=.10,g=1,mat=None):
    """des éclats d'obsidienne : des lames de verre noir, jetées en tas"""
    O=[]
    for i,p in enumerate(P): R=R_(g*97+i); O.append(roc(p,(s*R.uniform(.7,1.4),s*R.uniform(.45,.8),s*R.uniform(.30,.55)),g*97+i,mat or X.obs,None,.02))
    return O
def lame_obs(p,l=.42,w=.085,e=.030,a=0.,pen=0.,g=1):
    """une pointe d'obsidienne taillée à petits coups : une feuille de laurier, l'arête au milieu, des éclats sur les bords"""
    R=R_(g); n=13; T=np.linspace(0,1,n); f=np.sin(pi*T**.80)**.75*w+.004; j=1+R.uniform(-.13,.10,(n,2)); vs=[]; 
    for t,q,k in zip(T,f,j): y=(t-.5)*l; vs+=[(-q*k[0],y,0),(-q*.45,y+R.normal(0,.006),e*.75*q/w+.002),(R.normal(0,.10)*q,y,e*q/w*R.uniform(.85,1.1)+.003),(q*.45,y+R.normal(0,.006),e*.75*q/w+.002),(q*k[1],y,0),(0,y,-e*.8*q/w)]
    fs=[(i*6+k,i*6+(k+1)%6,(i+1)*6+(k+1)%6,(i+1)*6+k) for i in range(n-1) for k in range(6)]+[tuple(range(5,-1,-1)),tuple((n-1)*6+k for k in range(6))]; o=objet('lameo',vs,fs,X.obs,False); return ici(penche([o],(0,0,0),'X',pen),p,a)
def grecque_o(l,h,n,ep=.03,mat=None,e=None):
    """la frise à clés carrées, contre y=0 vers -Y, du bas z=0 au haut z=h"""
    e=e or h*.17; B=[]; w=l/n; a=ep/2
    for i in range(n):
        x=-l/2+w*(i+.5); g=w*.44
        for (x0,x1,z0,z1) in((x-g,x+g,h-e,h),(x-g,x-g+e,0,h),(x-g,x+g*.86,0,e),(x+g*.86-e,x+g*.86,0,h*.62),(x-g*.30,x+g*.86,h*.62-e,h*.62)): B.append((((x0+x1)/2,-a,(z0+z1)/2),((x1-x0)/2,a,(z1-z0)/2),0))
    return [amas('grecque',B,mat or X.creme,.006)]
def couronne_o(hx,hy,z,centre=(0,0)): x,y=centre; return [(x-hx,y-hy,z),(x+hx,y-hy,z),(x+hx,y+hy,z),(x-hx,y+hy,z),(x-hx,y-hy,z)]
