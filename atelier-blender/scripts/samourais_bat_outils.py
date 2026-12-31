# samourais_bat_outils.py : la boîte à outils des bâtiments des Samouraïs (toits de tuiles aux coins relevés, chaume, murs blancs à barreaux,
# socles de grosses pierres en pente, charpente apparente, cloisons de papier, balcons, lanternes, cerisiers, pont rouge, bannières à la fleur d'or),
# d'après l'image de référence de l'auteur (samourais-consignes.md). Mêmes conventions que batis.py : sol à z=0, façade vers -Y, 13 pixels monde
# par unité ; chaque outil rend une liste d'objets.
from boreens_outils import *
from boreens_outils import _bruit,_fil,_calc,_arete,_haut,_bloc,_repere
from boreens_bat import tabouret,outils_b
from morts_outils import au_dos,table_b,mur_perce
from scipy.spatial import Voronoi
# ======== les matières
def m_tuile_s(nom,c,val=.34):
    """tuile de terre cuite enfumée : gris d'ardoise, chacune sa nuance, un reflet d'argent sur les arêtes, un rien de mousse"""
    m,t,p=nt(nom); f=lambda k:tuple(min(1,x*k) for x in c); r=ile(t); n=bruit(t,6,5).outputs[0]; k=ramp(t,n,[(.28,f(.55)),(.50,c),(.74,f(1.7))]); h=t.nodes.new('ShaderNodeHueSaturation'); L(t,k,h.inputs['Color']); L(t,plage(t,r,0,1,1-val,1+val),h.inputs['Value']); k=h.outputs[0]
    k=mixc(t,_calc(t,'MULTIPLY',plage(t,_haut(t),.55,.98,0,1),plage(t,n,.38,.64,.10,.55)),k,f(2.5)); k=mixc(t,plage(t,bruit(t,1.3,6).outputs[0],.60,.72,0,.30),k,(.085,.092,.052)); L(t,creuse(t,k,.13,.72,f(.16)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.44; p.inputs['Specular IOR Level'].default_value=.55; bosse(t,p,n,.45,.02); return m
def m_chaux(nom,c):
    """enduit de chaux : presque blanc, fendillé, taché, des coulures grises sous les toits et au pied"""
    m,t,p=nt(nom); f=lambda k:tuple(min(1,x*k) for x in c); n=bruit(t,2.1,7).outputs[0]; n2=bruit(t,13,5).outputs[0]; k=ramp(t,n,[(.26,f(.74)),(.46,c),(.70,f(1.12))]); k=mixc(t,plage(t,n2,.60,.70,0,.30),k,(c[0]*.62,c[1]*.60,c[2]*.55)); k=mixc(t,plage(t,_bruit(t,_etire(t,(4.2,4.2,.45)),1.7,5),.54,.76,0,.42),k,(c[0]*.52,c[1]*.50,c[2]*.47))
    L(t,creuse(t,k,.34,.62,(c[0]*.34,c[1]*.33,c[2]*.35)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.90; p.inputs['Specular IOR Level'].default_value=.2; bosse(t,p,_calc(t,'ADD',n2,_calc(t,'MULTIPLY',n,.6)),.40,.03); return m
def _etire(t,ech): mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=ech; L(t,t.nodes.new('ShaderNodeTexCoord').outputs['Object'],mp.inputs[0]); return mp.outputs[0]
def m_laque(nom,c,rug=.34):
    """bois laqué : couleur pleine, arêtes un peu écaillées, creux sombres"""
    m,t,p=nt(nom); f=lambda k:tuple(min(1,x*k) for x in c); n=bruit(t,3.2,6).outputs[0]; k=ramp(t,n,[(.28,f(.62)),(.50,c),(.74,f(1.35))]); r=ile(t); h=t.nodes.new('ShaderNodeHueSaturation'); L(t,k,h.inputs['Color']); L(t,plage(t,r,0,1,.84,1.14),h.inputs['Value']); k=mixc(t,_calc(t,'MULTIPLY',_arete(t,.030),plage(t,bruit(t,16,4).outputs[0],.48,.62,.0,.75)),h.outputs[0],(min(1,c[0]*1.5+.05),c[1]*3+.03,c[2]*2.6+.02)); L(t,creuse(t,k,.16,.65,f(.18)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=rug; p.inputs['Specular IOR Level'].default_value=.5; bosse(t,p,n,.25,.02); return m
def m_or_s(nom,c=(.88,.545,.125),rug=.33):
    """or des toits : patiné dans les creux, poli sur les bosses ; pas tout à fait métal, pour rester doré à l'ombre"""
    m,t,p=nt(nom); n=bruit(t,7,5).outputs[0]; f=lambda k:tuple(min(1,x*k) for x in c); k=ramp(t,n,[(.28,f(.55)),(.50,c),(.74,f(1.25))]); L(t,creuse(t,k,.10,.80,(.14,.062,.012)),p.inputs['Base Color']); p.inputs['Metallic'].default_value=.62; p.inputs['Roughness'].default_value=rug; bosse(t,p,n,.30,.02); p.inputs['Emission Color'].default_value=(.90,.46,.09,1); p.inputs['Emission Strength'].default_value=.055; return m
def m_papier(nom,c,lueur,coul=(1.,.66,.30)):
    """papier de riz : fibres claires ; la lumière du dedans le traverse un peu"""
    m,t,p=nt(nom); n=bruit(t,5,6).outputs[0]; k=ramp(t,n,[(.30,tuple(x*.82 for x in c)),(.55,c),(.75,tuple(min(1,x*1.08) for x in c))]); L(t,creuse(t,k,.10,.45,tuple(x*.45 for x in c)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.85; q=ramp(t,n,[(.30,tuple(x*.75 for x in coul)),(.70,coul)]); L(t,q,p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=lueur; return m
def m_sol_s():
    """le sol des jardins : mousse, terre brune, gravier fin"""
    m,t,p=nt('sol_sam'); n=bruit(t,1.5,6).outputs[0]; n2=bruit(t,9,5).outputs[0]; k=ramp(t,n,[(.34,(.150,.108,.062)),(.46,(.125,.118,.044)),(.58,(.092,.120,.026)),(.74,(.135,.165,.040))]); k=mixc(t,plage(t,n2,.50,.66,0,.55),k,(.060,.070,.022)); k=mixc(t,plage(t,bruit(t,26,2).outputs[0],.62,.70,0,.5),k,(.30,.27,.20)); L(t,creuse(t,k,.30,.6,(.03,.03,.012)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.95; p.inputs['Specular IOR Level'].default_value=.15; bosse(t,p,n2,.8,.05); return m
def m_petale(nom,a,b,c): m=m_feuille(nom,a,b,c); translucide(m,.35,1.2,(1.,.82,.95)); return clair(m,.14)
def matieres_samb():
    if getattr(X,'samourai',False): return X
    matieres_bor(); X.boreal=False; X.samourai=True
    X.tuile=m_tuile_s('tuile_s',(.038,.046,.064)); X.tuile2=m_tuile_s('tuile_s2',(.024,.029,.041)); X.faite=X.tuile; X.sous_t=m_uni('sous_ts',(.030,.034,.044),.8,0,.3,5)
    X.chaux=m_chaux('chaux_s',(.93,.850,.705)); q_=X.chaux.node_tree.nodes['Principled BSDF']; q_.inputs['Emission Color'].default_value=(1.,.80,.56,1); q_.inputs['Emission Strength'].default_value=.055; X.cloche_=m_or_s('cloche_s',(.56,.375,.135),.34); X.or_s=m_or_s('or_s'); X.dore=X.or_s; X.or_fil=m_or_s('or_fil',(.80,.50,.135),.55); X.or_fil.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.15
    X.boiss=m_vieux('bois_s',(.225,.136,.068),.26,.55,0,.10); X.boisf=m_vieux('boisf_s',(.125,.074,.040),.26,.45,0,.08); X.boisb=m_vieux('boisb_s',(.330,.205,.112),.24,.45,0,.08); X.brun=X.poutre=X.boiss; X.planche=X.boisf; X.boisc2=X.boisb; X.mortbois=X.boisf; X.tronc=X.pieu=m_vieux('tronc_s',(.180,.108,.062),.30,.5); X.sombre_=X.boisf
    X.bardeau_s=m_vieux('bardeau_s',(.235,.185,.140),.34,.50,0,.12); X.or_dr=m_or_s('or_dr',(.60,.345,.085),.44); X.rouille=X.fer; X.laquer=m_laque('laquer_s',(.400,.026,.017)); X.laquen=m_laque('laquen_s',(.036,.027,.027),.28); X.bambou=m_vieux('bambou_s',(.420,.315,.120),.24,.3,0,.0,4); X.bambouv=m_vieux('bambouv_s',(.230,.270,.090),.24,.3,0,.0,4)
    X.pierre=m_roc_gris('pierre_s',(.190,.186,.182),.32,.36); X.taillee=m_roc_gris('taillee_s',(.250,.226,.186),.16,.36); X.dalle=m_roc_gris('dalle_s',(.262,.238,.200),.30,.26); X.roche=m_roc_gris('roche_s',(.150,.146,.142),.16,.60); X.moellon=X.pierre; X.mur=X.mur2=X.pierre; X.pave=X.pave2=X.dalle; X.joint=m_uni('joint_s',(.060,.054,.046),.95)
    X.papier=m_papier('papier_s',(.70,.655,.555),.10); X.papierl=m_papier('papierl_s',(.62,.46,.24),.95,(1.,.60,.215)); X.ambre=X.papierl; X.lueur_=m_papier('lueur_s',(.42,.25,.10),.42,(1.,.52,.16))
    X.chaume=m_vieux('chaume_s',(.285,.182,.082),.42,.0,0,.10,3.2,None,.55,.35); X.chaume2=m_vieux('chaume_s2',(.165,.103,.048),.36,.0,0,.10,3.2,None,.7,.35); X.tatami=m_vieux('tatami_s',(.52,.42,.17),.12,.2,0,0,14,None,.5,.2); X.natte=X.chaume
    X.drap=m_etoffe('drap_sb',(.012,.055,.245)); X.bleui=X.drap; X.cordr=m_uni('cordr_s',(.42,.035,.025),.8,0,.25,14); X.chanvre=m_uni('chanvre_s',(.43,.315,.165),.9,0,.30,14); X.corde=X.chanvre; X.fondm=X.noir
    X.bronze=m_uni('bronze_s',(.185,.135,.055),.42,.75,.45,6); X.eau_s=m_nappe('eau_sb',(.020,.068,.072)); X.acier=X.ferclair
    X.petale=m_petale('petale_s',(.60,.20,.33),(.84,.42,.54),(.95,.70,.77)); X.petale2=m_petale('petale_s2',(.46,.08,.19),(.68,.20,.33),(.85,.42,.53)); X.ecorce=m_vieux('ecorce_s',(.115,.072,.054),.18,.4,0,.15,5)
    X.feuil=clair(F('feuil_s',(.040,.095,.014),(.092,.180,.028),(.200,.300,.060)),.22); X.feuil2=clair(F('feuil_s2',(.030,.070,.018),(.062,.125,.032),(.130,.205,.060)),.18); X.fougs=clair(F('feuil_f',(.050,.120,.016),(.110,.210,.032),(.23,.34,.065)),.32); X.brin=clair(F('brin_s',(.075,.120,.020),(.145,.205,.036),(.27,.33,.080)),.42); X.pin_s=clair(F('feuil_p',(.016,.050,.018),(.038,.098,.036),(.090,.180,.062)),.2)
    X.mousse=m_sol_s(); X.gel=X.sable=X.mousse; X.houille=m_uni('houille_s',(.045,.042,.042),.55,0,.4,9)
    for m in {v for v in vars(X).values() if isinstance(v,bpy.types.Material) and v.node_tree and v.node_tree.nodes.get('Principled BSDF')}: veille(m)
    X.fond=X.drap; X.equipe=(X.drap,); return X
def avec(f,**k): return lambda:(matieres_samb(),f(**k))[1]
# ======== les outils de maillage
def boules(P,mat,n=2,nom='boules'):
    """des boules dans un seul maillage : (centre, rayon)"""
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=n,radius=1); v=np.array([q.co[:] for q in bm.verts]); f=np.array([[q.index for q in t.verts] for t in bm.faces]); bm.free(); vs=np.concatenate([v*r+np.array(tuple(p)) for p,r in P]); fs=np.concatenate([f+i*len(v) for i in range(len(P))]); return [_bloc(nom,vs,fs.tolist(),None,[mat],lisse=True)]
def balaye(nom,P,sec,mat,ferme=False,lisse=False,haut=None):
    """une section (de côté, en haut) promenée le long d'un chemin, toujours d'aplomb ; haut : le « haut » de la section"""
    P=[V(p) for p in P]; n=len(P); k=len(sec); vs=[];fl=[];d=0
    for i,p in enumerate(P):
        a=P[(i-1)%n] if ferme or i else p; b=P[(i+1)%n] if ferme or i<n-1 else p; u=(b-a).normalized(); h_=V(haut) if haut else Z; w=u.cross(h_).normalized(); h=w.cross(u); d+=(p-P[i-1]).length if i else 0
        vs+=[p+w*x+h*y for x,y in sec]; fl+=[(d,x,y) for x,y in sec]
    fs=[(i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+(j+1)%k,i*k+(j+1)%k) for i in range(n if ferme else n-1) for j in range(k)]
    if not ferme: fs+=[tuple(range(k)),tuple((n-1)*k+j for j in range(k-1,-1,-1))]
    o=_bloc(nom,vs,fs,fl,[mat],lisse=lisse); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def sec_(l,h,b=.0): return [(-l/2,-h/2),(l/2,-h/2),(l/2,h/2),(-l/2,h/2)] if not b else [(-l/2+b,-h/2),(l/2-b,-h/2),(l/2,-h/2+b),(l/2,h/2-b),(l/2-b,h/2),(-l/2+b,h/2),(-l/2,h/2-b),(-l/2,-h/2+b)]
def decoupe_(nom,P,ep,mat,b=.012):
    """une plaque découpée dans le plan (x,z), d'épaisseur ep, centrée en y=0"""
    n=len(P); return [biseaute(nom,[(x,y,z) for y in(-ep/2,ep/2) for x,z in P],[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],mat,b)]
def vers(O,p,d):
    """tourne vers la direction horizontale d (l'axe X de la pièce), puis pose en p"""
    return ici(O,p,math.atan2(d[1],d[0]))
def _cellules(S_,H_,pas,g,serre=.78):
    """des cellules irrégulières qui couvrent exactement un rectangle"""
    nx,ny=max(1,round(S_/pas)),max(1,round(H_/(pas*.86))); P=np.array([((i+.5+.25*(-1)**j+g.uniform(-.5,.5)*serre)*S_/nx,(j+.5+g.uniform(-.5,.5)*serre)*H_/ny) for j in range(ny) for i in range(nx)]); P[:,0]=np.clip(P[:,0],.12*pas,S_-.12*pas); P[:,1]=np.clip(P[:,1],.12*pas,H_-.12*pas); n=len(P)
    Q=np.concatenate([P,P*(-1,1),P*(1,-1),P*(-1,1)+(2*S_,0),P*(1,-1)+(0,2*H_)]); v=Voronoi(Q); return [v.vertices[v.regions[v.point_region[i]]] for i in range(n)]
def _galets(nom,C,fn,mat,ep=.06,joint=.012,rond_=.17,g=None,var=.02):
    """des pierres ajustées : chaque cellule, coins mangés, bombée ; fn(s,t,e) : la place dans l'espace d'un point du plan, sorti de e"""
    g=g or hasard(); vs=[];fs=[]
    for q in C:
        c=q.mean(0); r=np.min(np.linalg.norm(q-c,axis=1)); k=1-min(.3,joint/max(r,.02)); n=len(q); a=[]
        for i in range(n):   # le coin mangé : trois points
            p,m,s=q[i-1],q[i],q[(i+1)%n]; e=rond_; a+=[m+(p-m)*e,m*.86+(p+s)*.07,m+(s-m)*e]
        a=(np.array(a)-c)*k; m=len(a); e=ep*g.uniform(.75,1.25); d=g.uniform(-var,var); b0=len(vs)
        for f,h in((1.,-.05),(1.,e*.35),(.93,e*.78),(.70,e)):
            for x in a: vs.append(fn(c[0]+x[0]*f,c[1]+x[1]*f,h+d*(h>0)+g.normal()*.004))
        vs.append(fn(c[0],c[1],e*1.06+d)); fs+=[(b0+j*m+i,b0+j*m+(i+1)%m,b0+(j+1)*m+(i+1)%m,b0+(j+1)*m+i) for j in range(3) for i in range(m)]+[(b0+3*m+i,b0+3*m+(i+1)%m,b0+4*m) for i in range(m)]
    o=_bloc(nom,vs,fs,None,[mat],lisse=True); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); return [o]
# ======== la pierre
def socle_pente(x0,x1,y0,y1,h,fruit=.45,pas=.46,mat=None,z0=0.,faces='fdgr',dessus=True,creux_=1.7):
    """un socle de grosses pierres ajustées, dont les murs s'évasent vers le pied (x0..y1 : le dessus) ; faces : façade, droite, gauche, arrière"""
    g=hasard(); O=[]; d=lambda z:fruit*(1-min(1,max(0,z/h)))**creux_; Q=[]
    for c,(ax,ay),(bx,by),(nx,ny) in(('f',(x0,y0),(x1,y0),(0,-1)),('d',(x1,y0),(x1,y1),(1,0)),('r',(x1,y1),(x0,y1),(0,1)),('g',(x0,y1),(x0,y0),(-1,0))):
        if c not in faces: continue
        l=math.hypot(bx-ax,by-ay); ux,uy=(bx-ax)/l,(by-ay)/l
        def fn(s,z,e,ax=ax,ay=ay,ux=ux,uy=uy,nx=nx,ny=ny,l=l): q=d(z); t=-q+s/l*(l+2*q); return (ax+ux*t+nx*(q+e),ay+uy*t+ny*(q+e),z0+z)
        O+=_galets('appareil',_cellules(l,h,pas,g),fn,mat or X.pierre,.065,.012,g=g)
    for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1)):   # les pierres d'angle, longues et courtes tour à tour
        z=0;j=int(g.integers(0,2)); cx,cy=(x0 if sx<0 else x1),(y0 if sy<0 else y1)
        while z<h-.04:
            k=min(h-z,.30*float(g.uniform(.85,1.15))); k=h-z if h-z-k<.13 else k; q=d(z+k*.45); a,b=(.30,.18) if j%2 else (.18,.30); Q.append(((cx+sx*(q+.045-a),cy+sy*(q+.045-b),z0+z+k/2),(a,b,k/2-.004),0)); z+=k; j+=1
    O+=blocs('angle',Q,mat or X.pierre,.22,.08,3,.008); m=8; vs=[];fs=[]
    for i in range(m+1): z=h*i/m; q=d(z)-.03; vs+=[(x0-q,y0-q,z0+z),(x1+q,y0-q,z0+z),(x1+q,y1+q,z0+z),(x0-q,y1+q,z0+z)]
    fs=[(4*i+j,4*i+(j+1)%4,4*i+4+(j+1)%4,4*i+4+j) for i in range(m) for j in range(4)]+[(4*m,4*m+1,4*m+2,4*m+3)]; O.append(objet('coeur',vs,fs,X.joint,False))
    if dessus: O+=blocs('margelle',[(((x0+(x1-x0)*(i+.5)/n),y,z0+h+.03),((x1-x0)/n/2-.006,.12,.05),0) for n in(max(2,round((x1-x0)/.55)),) for i in range(n) for y in(y0+.05,y1-.05)]+[((x,(y0+(y1-y0)*(i+.5)/n),z0+h+.03),(.12,(y1-y0)/n/2-.006,.05),0) for n in(max(2,round((y1-y0)/.55)),) for i in range(n) for x in(x0+.05,x1-.05)],X.taillee,.3,.05,3,.005)
    return O
def pave_s(dedans,x0,x1,y0,y1,pas=.40,z=.05,mat=None):
    """un pavage de pierres plates aux formes libres ; dedans(x,y) : la chance qu'une pierre soit là"""
    g=hasard(); C=[q+np.array((x0,y0)) for q in _cellules(x1-x0,y1-y0,pas,g,.9)]; C=[q for q in C if g.uniform()<dedans(*q.mean(0))]
    return _galets('pave',C,lambda s,t,e:(s,t,e+z*.2),mat or X.dalle,z,.020,.20,g,.010) if C else []
def pas_japonais(P,r=.24):
    """quelques pierres plates à fleur de mousse : (x, y[, taille])"""
    g=hasard(); C=[]
    for q in P: s=(q[2] if len(q)>2 else 1)*r; a0=g.uniform(0,tau); C.append(np.array([(q[0]+s*(1.15 if k else 1)*g.uniform(.86,1.1)*cos(a0+tau*i/7)*1.18,q[1]+s*g.uniform(.86,1.1)*sin(a0+tau*i/7)*.86) for i in range(7) for k in(0,)]))
    return _galets('pave',C,lambda s,t,e:(s,t,e+.015),X.dalle,.075,.004,.22,g,.008)
def marches_s(l,n,h,p_,joues=True,mat=None,k=2):
    """un escalier de pierre qui descend vers -Y depuis y=0, z=h : chaque marche en deux ou trois blocs, deux rampes inclinées"""
    g=hasard(); B=[]
    for i in range(n):
        z=h*(n-i)/n; m=k+(i%2); X_=[-l/2]+[-l/2+l*(j+g.uniform(-.12,.12))/m for j in range(1,m)]+[l/2]; B+=[(((a+b)/2,-(i+.5)*p_,z/2),((b-a)/2-.005,p_/2+.02,z/2),0) for a,b in zip(X_,X_[1:])]
    O=[amas('marche',B,mat or X.taillee,.022)]
    if joues:
        for s in(-1,1): q=s*(l/2+.13); O+=[biseaute('joue',[(q+a,y,z) for a in(-.13,.13) for y,z in((.06,0),(-n*p_-.22,0),(-n*p_-.22,.16),(.06,h+.14))],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],X.taillee,.022)]
    return O
def lanterne_p(p,s=1.,allume=True,a=0.):
    """la lanterne de pierre : socle, fût, plateau, chambre du feu à quatre fenêtres, chapeau aux coins relevés, bouton"""
    m=X.taillee; O=blocs('lanp',[((0,0,.07),(.27,.27,.08),0),((0,0,.19),(.20,.20,.055),0)],m,.3,.03)+[prisme('lanp',(0,0,.22),.185,.125,.50,m,4,.018,pi/4)]+blocs('lanp',[((0,0,.77),(.215,.215,.065),0),((0,0,.70),(.15,.15,.03),0)],m,.3,.03)
    O+=[boite('lanp',x-.035,x+.035,y-.035,y+.035,.83,1.10,m,.008) for x in(-.125,.125) for y in(-.125,.125)]+[boite('lanp',-.155,.155,-.155,.155,z,z+.045,m,.010) for z in(.82,1.075)]+[boite('lueurp',-.10,.10,-.10,.10,.85,1.08,X.lueur_ if allume else X.noir,0)]
    vs=[];fs=[]; K=16   # le chapeau : quatre pans creusés
    for q,z,rel in((.10,.0,0),(.270,-.005,.040),(.282,.055,.050),(.20,.140,.02),(.11,.215,0),(.075,.25,0)):
        for i in range(K): t=tau*i/K; e=max(abs(cos(t)),abs(sin(t))); c=1/e; vs.append((q*cos(t)*c,q*sin(t)*c,1.115+z+rel*(c-1)/.414))
    fs=[(j*K+i,j*K+(i+1)%K,(j+1)*K+(i+1)%K,(j+1)*K+i) for j in range(5) for i in range(K)]+[tuple(range(K-1,-1,-1)),tuple(range(5*K,6*K))]; O.append(objet('lanp',vs,fs,m,False)); O.append(rond('lanp',(0,0,1.355),[(.075,0),(.085,.02),(.045,.05),(.072,.09),(.076,.13),(.045,.175),(.001,.215)],m,12))
    return ici(O,p,a,s)
# ======== les toits de tuiles
DROIT=lambda t:t
CREUX=lambda t:.66*t+.34*t*t            # la pente se redresse vers le faîte
CREUX2=lambda t:.52*t+.48*t*t
KARA=lambda t:(.5-.5*cos(pi*min(1,max(0,t))))*.94+.06*t   # le pignon ondulé
class Pan:
    """un versant : (O, ex, ey) le coin et les sens (le long de l'égout, vers le dedans) ; W : la longueur de l'égout ; D : la profondeur où l'on monte de H ;
    kl, kr : de combien l'arêtier rentre par unité de profondeur ; yg : jusqu'où ; fin : où le pan s'arrête ; rel : de combien les coins se relèvent"""
    def __init__(s,O,ex,ey,W,D,z,H,kl,kr,yg,fin,rel,f,R): s.O,s.ex,s.ey=V(O),V(ex),V(ey); s.W,s.D,s.z,s.H,s.kl,s.kr,s.yg,s.fin,s.rel,s.f,s.R=W,D,z,H,kl,kr,yg,fin,rel,f,R
    def xl(s,y): return min(max(y,0),s.yg)*s.kl
    def xr(s,y): return s.W-min(max(y,0),s.yg)*s.kr
    def pt(s,x,y):
        t=y/s.D; a=max(0,min(x-s.xl(y),s.xr(y)-x)); h=s.H*(s.f(t) if t>=0 else s.f(.02)/.02*t); q=s.O+s.ex*x+s.ey*y; return V((q.x,q.y,s.z+h+s.rel*max(0,1-max(0,t))**2*max(0,1-a/s.R)**2.3))
    def rep(s,x,y):
        """le point, la montée, la normale"""
        e=.02; p=s.pt(x,y); u=(s.pt(x,y+e)-s.pt(x,y-e)).normalized(); w=(s.pt(x+e,y)-s.pt(x-e,y)).normalized(); n=w.cross(u).normalized(); return p,u,w,n
    def yh(s,x):
        """jusqu'où monte la file de tuiles posée en x"""
        q=s.fin
        if s.kl>1e-6 and x<s.kl*s.yg: q=min(q,x/s.kl)
        if s.kr>1e-6 and s.W-x<s.kr*s.yg: q=min(q,(s.W-x)/s.kr)
        return q
def couvre(P,pas=.20,rang=.30,mat=None,disque=None,dessous=None,ep=.07,rive=None,chev=None,chevp=.26,bout=None,long_=.55):
    """couvre un versant : les files de tuiles rondes et, entre elles, les tuiles plates en escalier ; un disque au bout de chaque file ; la rive, les chevrons"""
    mat=mat or X.tuile; O=[]; n=max(2,round(P.W/pas)); pw=P.W/n; r=pw*.30; vt=[];ft=[];vc=[];fc=[];vd=[];fd=[]; r_=hasard()
    for i in range(n):
        x=(i+.5)*pw; h=P.yh(x)
        if h<.05: continue
        y=0.; pr=P.rep(x,0)[1]; k=0
        while y<h-.03:
            _,u,w,nn=P.rep(x,min(h,y+.05)); c=max(.35,math.sqrt(max(.01,1-u.z*u.z))); y1=min(h,y+rang*c)
            if h-y1<rang*c*.35: y1=h
            j=len(vt); jx=float(r_.normal())*.006; jz=float(r_.uniform(0,.010))
            for yy,rr,l_ in((y-(.035 if k==0 else .0),r*1.06,.030+jz),(y1+.03*c*(y1<h),r*.86,.006)):
                p,u,w,nn=P.rep(x+jx,min(yy,h))
                for q in range(6): a=pi*q/5; vt.append(p+w*(rr*cos(a))+nn*(rr*1.05*sin(a)+l_))
            ft+=[(j+q,j+q+1,j+7+q,j+6+q) for q in range(5)]+[tuple(range(j+5,j-1,-1))]
            if k==0 and disque:   # le disque d'égout
                p,u,w,nn=P.rep(x+jx,-.05); b=len(vd); c0=p+nn*(r*.55+.02)-u*.012; vd+=[c0-u*.022]+[c0+w*(r*1.12*cos(tau*q/10))+nn*(r*1.12*sin(tau*q/10)) for q in range(10)]+[c0+u*.03+w*(r*1.12*cos(tau*q/10))+nn*(r*1.12*sin(tau*q/10)) for q in range(10)]; fd+=[(b,b+1+(q+1)%10,b+1+q) for q in range(10)]+[(b+1+q,b+1+(q+1)%10,b+11+(q+1)%10,b+11+q) for q in range(10)]
            y=y1; k+=1
    for i in range(n+1):   # les tuiles plates, entre deux files
        x=i*pw; xa,xb=max(0,x-pw*.5),min(P.W,x+pw*.5); xm=(xa+xb)/2; h=P.yh(xm)
        if h<.05: continue
        y=0.; k=0
        while y<h-.03:
            _,u,w,nn=P.rep(xm,min(h,y+.05)); c=max(.35,math.sqrt(max(.01,1-u.z*u.z))); y1=min(h,y+rang*c); y1=h if h-y1<rang*c*.35 else y1; b=len(vc)
            for yy,l_ in((y-(.03 if k==0 else 0),.044),(y1,.012)):
                for xx,cr in((xa,.0),(xm,-.016),(xb,.0)): xx=min(max(xx,P.xl(yy)-.01),P.xr(yy)+.01); p,u,w,nn=P.rep(xx,yy); vc.append(p+nn*(l_+cr))
            p=[vc[b+q]-P.rep(xm,y)[3]*.045 for q in range(3)]; vc+=p; fc+=[(b,b+1,b+4,b+3),(b+1,b+2,b+5,b+4),(b+6,b+7,b+1,b),(b+7,b+8,b+2,b+1)]; y=y1; k+=1
    O.append(objet('tuiles',vt,ft,mat,False)); O.append(objet('canal',vc,fc,X.tuile2 if mat is X.tuile else mat,False))
    if vd: O.append(objet('disque',vd,fd,disque,False))
    # le dessous : la couche de terre et les voliges, puis la rive et les chevrons
    nx,ny=max(8,round(P.W/.28)),6; g_=lambda e:[P.rep(P.xl(y)+(P.xr(y)-P.xl(y))*i/nx,y) for y in np.linspace(0,P.fin,ny+1) for i in range(nx+1)]; R_=g_(0); vs=[q[0] for q in R_]; fs=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]; O.append(objet('sous',vs,fs,X.sous_t,True)); O.append(objet('sousb',[q[0]-V((0,0,ep)) for q in R_],[f[::-1] for f in fs],dessous or X.boisf,True))
    if rive: O.append(balaye('rive',[P.pt(x,-.012)-V((0,0,ep*.55)) for x in np.linspace(0,P.W,nx+1)],sec_(.05,ep*1.25),rive))
    if chev:
        m=max(2,round(P.W/chevp)); B=[];C=[]
        for i in range(m):
            x=(i+.5)*P.W/m; h=min(P.yh(x),long_)
            if h<.10: continue
            a,b=P.pt(x,.03)-Z*(ep+.045),P.pt(x,h)-Z*(ep+.045); B.append((a,b,.062,.078)); C.append((a-(b-a).normalized()*.022,a+(b-a).normalized()*.02,.074,.090))
        O+=madriers('chevron',B,chev,.008,.003,9)
        if bout: O+=madriers('boutc',C,bout,.010,0,9)
    return O
def arete(pts,l=.17,h=.13,mat=None,r=None,or_=None):
    """une arête : des tuiles plates empilées, une file de tuiles rondes par-dessus ; or_ : un filet doré à mi-hauteur"""
    mat=mat or X.tuile; r=r or l*.42; P=[V(p) for p in pts]; O=[balaye('arete',[p+Z*(h/2-.05) for p in P],sec_(l,h+.10),mat),balaye('arete',[p+Z*(h*.42) for p in P],sec_(l+.055,.028),or_ or X.tuile2),balaye('arete',[p+Z*(h*.86) for p in P],sec_(l+.040,.026),mat)]
    D=[0]; [D.append(D[-1]+(b-a).length) for a,b in zip(P,P[1:])]; L_=D[-1]; n=max(1,round(L_/.27)); at=lambda s:V([float(np.interp(s,D,[p[k] for p in P])) for k in range(3)]); vs=[];fs=[]
    for i in range(n):
        a,b=at(L_*i/n),at(min(L_,L_*(i+1)/n+.025)); u=(b-a).normalized(); w=u.cross(Z).normalized(); t=w.cross(u); j=len(vs)
        for p,rr in((a,r*1.05),(b,r*.90)): vs+=[p+Z*(h-.01)+w*(rr*cos(pi*q/5))+t*(rr*1.1*sin(pi*q/5)) for q in range(6)]
        fs+=[(j+q,j+q+1,j+7+q,j+6+q) for q in range(5)]+[tuple(range(j+5,j-1,-1)),tuple(range(j+6,j+12))]
    return O+[objet('fait',vs,fs,mat,False)]
_VOLUTE=[(-.20,-.055),(-.02,-.07),(.13,-.035),(.245,.045),(.325,.165),(.350,.31),(.315,.45),(.290,.345),(.245,.265),(.175,.215),(.195,.300),(.165,.375),(.130,.285),(.085,.215),(.02,.190),(.045,.265),(.005,.300),(-.035,.215),(-.10,.150),(-.20,.115)]
def volute(p,d,s=1.,mat=None,ep=.085):
    """l'ornement des coins de toit : une flamme d'or qui se recourbe vers le ciel ; d : vers où elle regarde"""
    O=decoupe_('volute',[(x*s,z*s) for x,z in _VOLUTE],ep*s,mat or X.or_s,.014*s); O+=[rond('voluteb',(0,0,0),[(.075*s,-.04*s),(.105*s,0),(.075*s,.035*s),(.0,.05*s)],mat or X.or_s,10)]; O[-1].matrix_basis=M.Translation((-.03*s,0,.07*s)); return vers(O,p,d)
def poisson(p,d,s=1.,mat=None):
    """le grand poisson d'or des faîtes : la gueule sur la tuile, le corps cabré, la queue en éventail ; d : vers le dehors"""
    m=mat or X.or_s; C=[(-.10,.02),(.05,.13),(.17,.27),(.215,.44),(.17,.60),(.07,.73),(-.02,.82)]; C=[(x*s,0,z*s) for x,z in C]; O=[tube('poisson',C,lambda q:s*(.165*(1-.66*q)*(1.08 if q<.25 else 1)),m,res=4)]
    ec=[]; n=13   # les écailles du dos et des flancs, en rangs
    for i in range(1,n):
        q=i/n; k=q*(len(C)-1); j=min(len(C)-2,int(k)); f=k-j; a=V(C[j]).lerp(V(C[j+1]),f); u=(V(C[j+1])-V(C[j])).normalized(); w=V((0,1,0)); t=u.cross(w); r=s*(.168*(1-.66*q)); ec+=[(a+w*(r*cos(b))+t*(r*sin(b)),r*.34) for b in np.linspace(-.5+(i%2)*.35,pi+.5,6)]
    O+=boules([(tuple(q),r) for q,r in ec],m,1)
    q=[(-.06,.74),(-.24,.86),(-.36,1.08),(-.20,1.02),(-.15,1.22),(-.02,1.06),(.07,1.26),(.13,1.03),(.30,1.10),(.22,.88),(.08,.72)]; O+=decoupe_('queue',[(x*s,z*s) for x,z in q],.11*s,m,.012*s)
    na=[(.22,.20),(.42,.26),(.50,.40),(.40,.39),(.44,.54),(.33,.50),(.28,.62),(.20,.50)]; O+=decoupe_('nageoire',[(x*s,z*s) for x,z in na],.08*s,m,.010*s)
    for k in(-1,1): O+=penche(decoupe_('nageoire',[(x*s,z*s) for x,z in((.03,.20),(.18,.34),(.10,.40),(.02,.36),(-.05,.28))],.035*s,m,.008*s),(0,k*.150*s,0),'X',-k*.55)
    O+=[rond('gueule',(0,0,0),[(.13*s,-.10*s),(.185*s,-.02*s),(.14*s,.09*s),(.0,.13*s)],m,12)]; return vers(O,p,d)
def epi_or(p,s=1.,mat=None): return [rond('epi_s',p,[(.13*s,0),(.15*s,.03*s),(.10*s,.07*s),(.085*s,.13*s),(.15*s,.17*s),(.16*s,.20*s),(.09*s,.24*s),(.14*s,.31*s),(.155*s,.38*s),(.13*s,.46*s),(.05*s,.54*s),(.001,.62*s)],mat or X.or_s,18)]
def medaillon(p,r,a=0.,mat=None):
    """la fleur d'or dans son cercle, contre un mur (y=0 vers -Y)"""
    return ici([anneau_f(r,r*.12,mat or X.or_s)]+fleur_or(r*.80,.02,mat),p,a)
def anneau_f(r,e,mat): return tube('cercle_f',[(r*cos(tau*i/28),-.02,r*sin(tau*i/28)) for i in range(28)],e,mat,True,2)
def fleur_or(r,ep=.025,mat=None,y=None,z0=0.):
    """l'emblème : cinq pétales échancrés, bombés, et le cœur ; dans le plan (x,z) ; y(x,z) : l'étoffe qui le porte"""
    y=y or (lambda x,z:0.); vs=[];fs=[]; C=[(.17,-.07),(.32,-.21),(.52,-.345),(.74,-.40),(.93,-.29),(1.0,-.13),(.90,0),(1.0,.13),(.93,.29),(.74,.40),(.52,.345),(.32,.21),(.17,.07)]; n=len(C)
    for k in range(5):
        b=pi/2+tau*k/5; b0=len(vs); T=lambda u,v:(r*(u*cos(b)-v*sin(b)),r*(u*sin(b)+v*cos(b)))
        for f,h in((1.,.004),(.97,ep*.6),(.72,ep)):
            for u,v in C: q=T(.60+(u-.60)*f,v*f); vs.append((q[0],y(q[0],z0+q[1])-h,z0+q[1]))
        q=T(.62,0); vs.append((q[0],y(q[0],z0+q[1])-ep*.55,z0+q[1])); fs+=[(b0+j*n+i,b0+j*n+(i+1)%n,b0+(j+1)*n+(i+1)%n,b0+(j+1)*n+i) for j in range(2) for i in range(n)]+[(b0+2*n+i,b0+2*n+(i+1)%n,b0+3*n) for i in range(n)]
    b0=len(vs); m=10
    for q,h in((.15,.004),(.14,ep*1.1),(.07,ep*1.3)): vs+=[(r*q*cos(tau*i/m),y(r*q*cos(tau*i/m),z0+r*q*sin(tau*i/m))-h,z0+r*q*sin(tau*i/m)) for i in range(m)]
    fs+=[(b0+j*m+i,b0+j*m+(i+1)%m,b0+(j+1)*m+(i+1)%m,b0+(j+1)*m+i) for j in range(2) for i in range(m)]+[tuple(b0+2*m+i for i in range(m))]
    return [objet('fleur_or',vs,fs,mat or X.or_fil,False)]
def style(**k):
    """le jeu de matières d'un toit"""
    return dict(dict(mat=X.tuile,disque=X.tuile2,rive=X.or_s,dessous=X.boisf,chev=X.boiss,bout=X.or_s,coin=X.or_s,pignon=X.chaux,hafu=X.or_s,hafuh=.17,pas=.20,rang=.30,ep=.07,larg=.17,haut_=.13,filet=None,chevp=.26,long_=.55),**k)
def toit_s(x0,x1,y0,y1,z,H,genre='croupe',haut=None,dx=None,tg=.45,rel=.22,f=CREUX,R=None,st=None,volutes=.9,faite=True,pignon=None,av=.0,poissons=0.,boule=0.,debp=.16):
    """un toit japonais, faîte le long de X. genre : 'etage' (autour du corps `haut`=(X0,X1,Y0,Y1) de l'étage du dessus), 'croupe', 'pyramide', 'irimoya' (croupe en bas,
    pignon en haut, à partir de la part tg de la montée), 'pignon' (deux pans). z : l'égout ; H : la montée ; rel : le relevé des coins ; pignon(l,h) : ce qui garnit le pignon"""
    st=st or style(); O=[]; W,Dp=x1-x0,y1-y0; R=R or min(1.6,min(W,Dp)*.42); kw={k:st[k] for k in('mat','disque','rive','dessous','chev','bout','pas','rang','ep','chevp','long_')}
    if genre=='etage': X0,X1,Y0,Y1=haut; dy,ddy=Y0-y0,y1-Y1; ddx,dg=x1-X1,X0-x0; Q=[Pan((x0,y0,0),(1,0,0),(0,1,0),W,dy,z,H,dg/dy,ddx/dy,dy,dy,rel,f,R),Pan((x1,y0,0),(0,1,0),(-1,0,0),Dp,ddx,z,H,dy/ddx,ddy/ddx,ddx,ddx,rel,f,R),Pan((x1,y1,0),(-1,0,0),(0,-1,0),W,ddy,z,H,ddx/ddy,dg/ddy,ddy,ddy,rel,f,R),Pan((x0,y1,0),(0,-1,0),(1,0,0),Dp,dg,z,H,ddy/dg,dy/dg,dg,dg,rel,f,R)]
    else:
        D=Dp/2; dx=0 if genre=='pignon' else W/2 if genre=='pyramide' else (D if dx is None else dx); k=dx/D; yg=D*tg if genre=='irimoya' else D; fin2=k*yg; Q=[Pan((x0,y0,0),(1,0,0),(0,1,0),W,D,z,H,k,k,yg,D,rel,f,R)]
        if k: Q.append(Pan((x1,y0,0),(0,1,0),(-1,0,0),Dp,dx,z,H,1/k,1/k,fin2,fin2,rel,f,R))
        Q.append(Pan((x1,y1,0),(-1,0,0),(0,-1,0),W,D,z,H,k,k,yg,D,rel,f,R))
        if k: Q.append(Pan((x0,y1,0),(0,-1,0),(1,0,0),Dp,dx,z,H,1/k,1/k,fin2,fin2,rel,f,R))
    for P in Q: O+=couvre(P,**kw)
    l,h=st['larg'],st['haut_']
    if genre!='pignon':   # les arêtiers, leur flamme d'or au bout
        for P in Q[::1] if genre=='etage' else (Q[0],Q[2]):
            for c in(0,) if genre=='etage' else (0,1):
                yy=np.linspace(-.03,min(P.yg,P.fin),9); pts=[P.pt(P.xl(y) if c==0 else P.xr(y),y) for y in yy]; e=pts[0]-pts[1]; e.z=0; e.normalize(); pts[0]=pts[0]+e*.03; O+=arete([p+Z*.035 for p in pts],l*.92,h,st['mat'],or_=st['filet'])
                if volutes: O+=volute(pts[0]+e*.02+Z*(h*.55),e,volutes,st['coin'])
    if genre in('irimoya','pignon'):
        P,B=Q[0],Q[2 if genre=='irimoya' else 1]; hf=st['hafuh']; ya=yg if genre=='irimoya' else -.02
        for s in(-1,1):   # les rives du pignon : une planche courbe sous le bord, un cordon de tuiles dessus, un pendentif d'or à la pointe
            ed=lambda K,y,s=s:K.pt((K.xl(y) if (s<0)==(K is P) else K.xr(y)),y); ys=np.linspace(ya,D,12); L1=[ed(P,y) for y in ys]; L2=[ed(B,y) for y in ys]; bord_=L1+L2[-2::-1]; out=V((s,0,0))
            O+=[balaye('hafu',[p+out*.02-Z*(.03+hf/2) for p in bord_],sec_(.060,hf),st['hafub'] if 'hafub' in st else st['pignon']),balaye('hafu',[p+out*.045-Z*(.02+hf*.14) for p in bord_],sec_(.050,.045),st['hafu']),balaye('hafu',[p+out*.045-Z*(.025+hf) for p in bord_],sec_(.045,.032),st['hafu'])]
            for q in(L1,L2): O+=arete([p-out*.075+Z*.03 for p in q[:-1]],l*.62,h*.55,st['mat'])
            c=bord_[len(bord_)//2]; O+=ici([o for o in decoupe_('gegyo',[(x*hf*5,z*hf*5) for x,z in((-.05,.05),(.05,.05),(.10,-.02),(.16,-.05),(.13,-.12),(.07,-.13),(.04,-.20),(0,-.27),(-.04,-.20),(-.07,-.13),(-.13,-.12),(-.16,-.05),(-.10,-.02))],.05,st['hafu'],.008)],c+out*.06-Z*hf,s*G)
            if genre=='irimoya' or pignon is not None:
                xg=c.x-s*debp; T1=[V((xg,p.y,p.z-.05)) for p in bord_]; base=min(p.z for p in(L1[0],L2[0]))-.25; vs=T1+[V((xg,T1[-1].y,base)),V((xg,T1[0].y,base))]; O.append(objet('pignon',vs,[tuple(range(len(vs)))[::-s]],st['pignon'],False)); wl=abs(T1[0].y-T1[-1].y); hh=c.z-L1[0].z
                if pignon: O+=ici(pignon(wl,hh),(xg+s*.01,(T1[0].y+T1[-1].y)/2,L1[0].z),s*G)
    if faite and genre not in('etage',):
        c=(y0+y1)/2; a=V((x0+(k*yg if genre!='pignon' else 0)-(.06 if genre in('irimoya','pignon') else 0),c,z+H)); b=V((x1-(k*yg if genre!='pignon' else 0)+(.06 if genre in('irimoya','pignon') else 0),c,z+H))
        if (b-a).length>.3:
            O+=arete([a.lerp(b,i/8)+Z*(.03+.05*rel*abs(i/4-1)**2.5) for i in range(9)],l*1.25,h*1.75,st['mat'],or_=st['filet'])
            for q,s in((a,-1),(b,1)):
                O+=ici(blocs('onigawara',[((0,0,.10),(.045,l*.95,h*1.35),0),((0,0,.10+h*1.3),(.040,l*.55,h*.55),0)],st['coin'],.5,.05),q+V((s*.02,0,.02)))
                if poissons: O+=poisson(q+V((-s*.20*poissons,0,h*1.75+.05)),(s,0,0),poissons)
        elif boule: O+=blocs('socleb',[((a.x*.5+b.x*.5,c,z+H+.03),(.17,.17,.09),0)],st['mat'],.3,.03)+epi_or(((a.x+b.x)/2,c,z+H+.11),boule)
    return O
def lucarne(l,h,p,st=None,garni=None,f=CREUX,rel=.10,vol=.7,deb=.0):
    """un grand pignon triangulaire posé sur un toit : la face en y=0 vers -Y, le faîte s'enfonce de p dans le toit ; garni(l,h) : fenêtres et médaillon"""
    st=st or style(); O=toit_s(-p,0,-l/2,l/2,0,h,'pignon',rel=rel,f=f,st=dict(st,chev=None,hafuh=.055+.028*l),pignon=garni or (lambda a,b:[]),R=l*.3,debp=.10)
    q=V((0,0,h)); return ici(O+(volute((.0,0,h+st['haut_']*1.7),(1,0),vol,st['coin']) if vol else []),(0,0,0),-G)
# ======== le chaume
def chaume(P,ep=.40,dens=300,long_=.42,mat=None):
    """un versant de chaume : l'épaisseur (comptée d'aplomb, pour que deux versants se rejoignent à l'arête), la tranche coupée net à l'égout, des milliers de brins couchés dans la pente, en couches"""
    mat=mat or X.chaume; r=hasard(); nx,ny=max(10,round(P.W/.16)),max(8,round(P.fin/.14)); vs=[];fl=[]; bos=lambda q:.045*perlin.noise(q*1.3)+.025*perlin.noise(q*4.1)
    def haut_(p,y): c=(y/P.D*8)%1; return ep+bos(p)+.050*(1-c)      # huit couches, à peine marquées
    for j in range(ny+1):
        y=P.fin*j/ny
        for i in range(nx+1): x=P.xl(y)+(P.xr(y)-P.xl(y))*i/nx; p,u,w,n=P.rep(x,y); vs.append(p+Z*haut_(p,y)); fl.append((-y*3,x*2,0))
    fs=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]; k=len(vs)
    for i in range(nx+1): x=P.W*i/nx; p,u,w,n=P.rep(x,0); q=P.pt(min(max(x,P.xl(.5)),P.xr(.5)),min(.5,P.fin)); vs+=[p+Z*ep*.52-P.ey*.06,p+Z*ep*.06+P.ey*.02,q-Z*.04]; fl+=[(0,i*.3,.1),(0,i*.3,.3),(1.,i*.3,.3)]
    for i in range(nx): fs+=[(k+3*i,k+3*i+3,i+1,i),(k+3*i+1,k+3*i+4,k+3*i+3,k+3*i),(k+3*i+2,k+3*i+5,k+3*i+4,k+3*i+1)]
    O=[_bloc('chaume',vs,fs,fl,[X.chaume2],lisse=True)]; m=int(P.W*P.fin*math.hypot(1,P.H/P.D)*dens); vb=[];fb=[];ff=[]
    for _ in range(m):
        y=float(r.uniform(-.02,P.fin)); x=float(r.uniform(0,P.W))
        if not P.xl(y)-.03<x<P.xr(y)+.03: continue
        p,u,w,n=P.rep(x,y); l=long_*float(r.uniform(.5,1.2)); d=(-u+w*float(r.normal())*.13+n*float(r.uniform(-.01,.10))).normalized(); s=.013*float(r.uniform(.7,1.6)); q=p+Z*haut_(p,y)+n*.008; l=min(l,.05+y*1.5); e=q+d*l; b=len(vb); vb+=[q-w*s,q+w*s,e+w*s*.5,e-w*s*.5]; fb.append((b,b+1,b+2,b+3)); o_=float(r.uniform(3,60)); ff+=[(o_,0,0),(o_,s,0),(o_+l,s,0),(o_+l,0,0)]
    for _ in range(int(P.W*230)):   # la tranche : des bouts de paille
        x=float(r.uniform(0,P.W)); p,u,w,n=P.rep(x,0); t=float(r.uniform(0,1)); q=p+Z*ep*(.08+.95*(1-t))-P.ey*(.06-.05*t+float(r.uniform(-.01,.03))); d=(-P.ey*.65-Z*.75+w*float(r.normal())*.25).normalized(); l=float(r.uniform(.05,.12)); s=.012; b=len(vb); vb+=[q-w*s,q+w*s,q+w*s+d*l,q-w*s+d*l]; fb.append((b,b+1,b+2,b+3)); o_=float(r.uniform(3,60)); ff+=[(o_,0,0),(o_,s,0),(o_+l,s,0),(o_+l,0,0)]
    O.append(_bloc('chaume_b',vb,fb,ff,[mat])); return O
def toit_planches(x0,x1,y0,y1,z,H,rangs=4,ep=.05,rel=.0,mat=None,pierres=True,rives=True,f=None):
    """le toit de bardeaux longs des villages (deux versants, faîte le long de X) : planches grises qui se recouvrent par rangs, tenues par des perches de bambou et de grosses pierres"""
    f=f or (lambda t:.92*t+.08*t*t); D=(y1-y0)/2; W=x1-x0; O=[]; r=hasard(); m=mat or X.bardeau_s; B=[];K=[];S_=[]
    for P in(Pan((x0,y0,0),(1,0,0),(0,1,0),W,D,z,H,0,0,D,D,rel,f,1.2),Pan((x1,y1,0),(-1,0,0),(0,-1,0),W,D,z,H,0,0,D,D,rel,f,1.2)):
        O.append(objet('fond_p',[P.pt(x,y)-Z*.02 for y in(0,D/2,D) for x in(0,W)],[(0,1,3,2),(2,3,5,4)],X.boisf,False))
        for k in range(rangs):
            a=D*k/rangs-(.10 if k==0 else .06); b=min(D,D*(k+1)/rangs+.10); x=0
            while x<W-.02:
                w=min(W-x,.24*float(r.uniform(.75,1.3))); w=W-x if W-x-w<.09 else w; c=x+w/2; x+=w; e=.055+float(r.uniform(-.008,.012)); p=P.pt(c,a+float(r.uniform(-.045,.02)))+Z*(e+.045); q=P.pt(c,b)+Z*.035; B.append((p,q,w-.012,ep,tuple(P.rep(c,(a+b)/2)[3])))
        for k in range(1,rangs+1):
            y=D*(k-.55)/rangs; K.append((P.pt(-.12,y)+Z*.135,P.pt(W+.12,y)+Z*.135,.036,.032))
            if pierres: n=max(2,round(W/1.55)); S_+=[P.pt(W*(i+.5+float(r.uniform(-.25,.25)))/n,y+.05)+Z*.19 for i in range(n)]
    O+=madriers('bardeau',B,m,.007,.004,.9)+troncs_('perche_t',K,X.bambou,X.bambouv,8,.03)
    if S_: O+=blocs('pierre_t',[((p.x,p.y,p.z),(float(r.uniform(.10,.16)),float(r.uniform(.08,.12)),float(r.uniform(.055,.085))),float(r.uniform(0,3))) for p in S_],X.roche,.7,.16,3,.008)
    c=(y0+y1)/2; O+=madriers('faite_p',[((x0-.10,c+s*.10,z+H+.07),(x1+.10,c+s*.10,z+H+.07),.24,.05,(0,s*.55,1)) for s in(-1,1)],X.boisf,.010)+troncs_('faite_p',[((x0-.18,c,z+H+.15),(x1+.18,c,z+H+.15),.055,.050)],X.bambou,X.bambouv,9,.02)+[x for i in range(max(2,round(W/.8))+1) for x in liens((x0+W*i/max(2,round(W/.8)),c,z+H+.12),.085,2,(1,0,0),.016)]
    if rives:
        for x in(x0,x1): O+=[balaye('rive_p',[(x,y0+(y1-y0)*t,z-.02+H*(f(2*t) if t<=.5 else f(2-2*t))) for t in np.linspace(0,1,13)],sec_(.06,.16),X.boiss)]
    return O
# ======== les murs, les fenêtres, la charpente
def fentes(l,h,n=None):
    """une fenêtre de château : des fentes sombres entre des barreaux enduits de blanc (milieu du bas en 0, contre y=0)"""
    n=n or max(2,round(l/.110)); return [boite('noirf',-l/2,l/2,-.010,.02,0,h,X.noir,0),amas('barreau',[((-l/2+l*i/n,-.028,h/2),(l/n*.17,.024,h/2+.01),0) for i in range(n+1)]+[((0,-.024,z),(l/2+.03,.030,.022),0) for z in(-.02,h+.02)],X.chaux,.004)]
def barreaux(l,h,n=None,mat=None,cadre=True,fond=None):
    """une fenêtre à barreaux debout (milieu du bas en 0, contre y=0)"""
    n=n or max(2,round(l/.105)); m=mat or X.boisf; O=[boite('noirf',-l/2,l/2,-.012,.02,0,h,fond or X.noir,0),amas('barreau',[((-l/2+l*(i+.5)/n,-.030,h/2),(l/n*.24,.022,h/2),0) for i in range(n)],m,.005)]
    if cadre: O.append(amas('cadre',[((0,-.035,z),(l/2+.055,.045,.030),0) for z in(-.02,h+.02)]+[((s*(l/2+.025),-.030,h/2),(.030,.040,h/2+.02),0) for s in(-1,1)],m,.007))
    return O
def corps_s(x0,x1,y0,y1,z0,z1,bois=None,b=.03,mat=None,filets=True):
    """un étage : l'enduit blanc, une lisse de bois sombre au pied et sous le toit"""
    O=[boite('chaux',x0,x1,y0,y1,z0,z1,mat or X.chaux,b)]; w=bois or X.boisf
    if filets: O+=[boite('lisse',x0-e,x1+e,y0-e,y1+e,z,z+k,w,.012) for z,k,e in((z0-.02,.09,.035),(z1-.12,.09,.03))]
    return O
def pans_bois(l,h,n=3,mat=None,plein=None,traverses=(.0,.5,1.),e=.075,ep=.07):
    """un pan de charpente contre y=0 : poteaux, traverses ; plein : ce qui remplit"""
    m=mat or X.boiss; B=[((-l/2+l*i/n,-ep/2,0),(-l/2+l*i/n,-ep/2,h),e*1.25,ep,(0,1,0)) for i in range(n+1)]+[((-l/2,-ep/2-.006,h*t),(l/2,-ep/2-.006,h*t),e,ep,(0,1,0)) for t in traverses]
    return ([boite('plein',-l/2,l/2,-.012,.03,0,h,plein,0)] if plein else [])+madriers('charpente',B,m,.010,.004)
def shoji(l,h,bas=.24,nx=None,nz=None,lum=False,mat=None):
    """une cloison coulissante : papier, petits bois en damier, un panneau de bois au pied (milieu du bas en 0, contre y=0)"""
    m=mat or X.boiss; hp=h*bas; nx=nx or max(2,round(l/.19)); nz=nz or max(2,round((h-hp)/.20)); O=[boite('papier',-l/2,l/2,-.015,.015,hp,h,X.papierl if lum else X.papier,0),amas('petitbois',[((-l/2+l*i/nx,-.026,(h+hp)/2),(.010,.012,(h-hp)/2),0) for i in range(1,nx)]+[((0,-.024,hp+(h-hp)*i/nz),(l/2,.012,.010),0) for i in range(1,nz)],m,0)]
    O.append(amas('cadre',[((s*(l/2-.025),-.028,h/2),(.030,.026,h/2),0) for s in(-1,1)]+[((0,-.028,z),(l/2,.024,.030),0) for z in(.03,h-.03,hp)],m,.006))
    if bas: O+=bardage(-l/2+.05,l/2-.05,.05,hp-.02,-.014,.16,X.boisf,.022)
    return O
def garde_corps(P,h=.42,mat=None,ferme=False,pas=.55,e=.055,boules_=None):
    """une balustrade : poteaux, main courante, deux lisses ; P : les coins (x,y,z)"""
    m=mat or X.boiss; B=[]; Q=[V(p) for p in P]; Q=Q+[Q[0]] if ferme else Q; S_=[]
    for a,b in zip(Q,Q[1:]):
        n=max(1,round((b-a).length/pas)); u=(b-a).normalized(); B+=[(a.lerp(b,i/n),a.lerp(b,i/n)+Z*h*(1 if 0<i<n else 1.18),e*(1 if 0<i<n else 1.45),e*(1 if 0<i<n else 1.45)) for i in range(n+1)]; B+=[(a-u*.10+Z*h,b+u*.10+Z*h,e*1.15,e)]+[(a+Z*h*k,b+Z*h*k,e*.72,e*.8) for k in(.28,.64)]; S_+=[a+Z*h*1.22,b+Z*h*1.22]
    return madriers('balustre',B,m,.010,.003,9)+(boules([(q,e) for q in S_],boules_) if boules_ else [])
def plancher_s(x0,x1,y0,y1,z,ep=.07,l=.20,mat=None,sens='x'):
    """un plancher de madriers"""
    r=hasard(); B=[]; a,b=(y0,y1) if sens=='x' else (x0,x1); t=a
    while t<b-.03: w=min(b-t,l*float(r.uniform(.8,1.2))); w=b-t if b-t-w<.06 else w; c=t+w/2; t+=w; B.append(((x0,c,z-ep/2),(x1,c,z-ep/2),w-.010,ep) if sens=='x' else ((c,y0,z-ep/2),(c,y1,z-ep/2),w-.010,ep))
    return madriers('plancher',B,mat or X.boisb,.010,.004,.9)
def consoles(P,d,s=1.,mat=None):
    """les corbeaux empilés sous un avant-toit ou un balcon (d : vers le dehors)"""
    m=mat or X.boiss; d=V((*d,0)).normalized(); w=V((-d.y,d.x,0)); B=[]
    for p in P: p=V(p); B+=[(p-d*.05,p+d*.34*s,.085*s,.085*s),(p-d*.05-Z*.10*s,p+d*.20*s-Z*.10*s,.085*s,.09*s),(p+d*.24*s+Z*.075*s-w*.15*s,p+d*.24*s+Z*.075*s+w*.15*s,.075*s,.07*s)]
    return madriers('console',B,m,.010,.003,9)
def ferrure(P,r,mat=None): return boules([(p,r) for p in P],mat or X.or_s,2)
def porte_s(l,h,mat=None,heurt=True):
    """la grande porte à deux battants : panneaux sombres, traverses, ferrures et heurtoirs d'or (seuil en 0, contre y=0)"""
    k_=min(1,l/1.14); O=bardage(-l/2,l/2,0,h,-.03,.17,mat or X.boisf,.06)+[boite('fente',-.012,.012,-.075,0,0,h,X.noir,0)]; B=[]
    for s in(-1,1): B+=[((s*.03,-.075,h*k),(s*(l/2-.02),-.075,h*k),.085*k_,.045,(0,1,0)) for k in(.06,.50,.94)]+[((s*x,-.078,.02),(s*x,-.078,h-.02),.085*k_,.045,(0,1,0)) for x in(.06*k_,l/2-.05*k_)]
    O+=madriers('battant',B,X.boiss,.010,.003)+[amas('ferrure',[((s*x,-.108,h*k),(.036*k_*k_,.010,.028*k_*k_),0) for s in(-1,1) for x in(.065*k_,l/2-.055*k_) for k in(.06,.50,.94)],X.or_s,.004)]
    if heurt: O+=[tube('heurtoir',[(s*.13*k_+.062*k_*cos(tau*i/12),-.135,h*.43+.070*k_*sin(tau*i/12)) for i in range(12)],.012*k_,X.or_s,True,2) for s in(-1,1)]+[o for s in(-1,1) for o in medaillon((s*l*.25,-.075,h*.73),l*.078*k_)]
    return O
# ======== les lumières
def lanterne_c(p,s=1.,corde_=.18,lueur=0.,a=0.,pendu=True):
    """la lanterne de papier suspendue : cage noire, papier allumé, petit toit, gland (p : le crochet)"""
    h=.36; l=.15; O=[boite('papierc',-l*.86,l*.86,-l*.86,l*.86,-h+.02,-.02,X.papierl,.01)]+[amas('cage',[((x*l,y*l,-h/2),(.016,.016,h/2),0) for x in(-1,1) for y in(-1,1)]+[((0,y*l*.96,z),(l,.012,.012),0) for y in(-1,1) for z in(-h*.36,-h*.68)]+[((x*l*.96,0,z),(.012,l,.012),0) for x in(-1,1) for z in(-h*.36,-h*.68)]+[((0,y*l*.96,-h/2),(.010,.011,h/2),0) for y in(-1,1)]+[((x*l*.96,0,-h/2),(.011,.010,h/2),0) for x in(-1,1)]+[((0,0,z),(l*1.10,l*1.10,.022),0) for z in(-h,-.01)],X.laquen,.004),prisme('chapeauc',(0,0,.01),l*1.75,l*.45,.10,X.laquen,4,.008,pi/4),cyl('boutonc',(0,0,.10),.028,.018,.05,X.or_s,8)]+([tube('cordc',[(0,0,.12),(0,0,.12+corde_)],.012,X.chanvre,res=2),tube('glandc',[(0,0,-h),(0,0,-h-.10),(0,0,-h-.22)],lambda q:.010+.020*(q>.4),X.cordr,res=2)] if pendu else [])
    for o in O: o.location.z-=.12+corde_/s
    return ici(O+(feu_lueur((0,0,-.35-corde_),lueur,.10,(1.,.62,.26)) if lueur else []),p,a,s)
def lanterne_m(p,s=1.,h=1.25,lueur=0.):
    """la lanterne sur son poteau : montant noir, cage de papier, chapeau à quatre pans"""
    O=blocs('pied',[((0,0,.05),(.14,.14,.07),0)],X.taillee,.3,.04)+madriers('poteaul',[((0,0,0),(0,0,h),.075,.075)],X.laquen,.010,.002)+lanterne_c((0,0,h+.62),1.05,.02,pendu=False); return ici(O+(feu_lueur((0,-.2,h+.4),lueur,.10,(1.,.62,.26)) if lueur else []),p,0,s)
# ======== les étoffes
def oriflamme(l,h,fourche=.10,emblem=True,g=0.,n=3,barre=True,r=None,zc=.34,plis=.035,dos=False):
    """un pan d'étoffe du camp suspendu à une barre par des attaches d'or ; la fleur d'or ; le bas en queue d'aronde (accroché en z=0, contre y=0)"""
    f0=U(0,6)+g; Y=lambda x,z:-.075-plis*(sin(x*9/max(.4,l)+z*2.1+f0)*min(1,-z*1.6)+.4*sin(x*21/max(.4,l)+f0*2)*min(1,-z*3)); P=lambda u,v:((u-.5)*l,Y((u-.5)*l,-v*h),-v*(h-fourche*h*(1-abs(2*u-1)))); O=[etoffe('pan_s',P,14,max(10,int(h*11)),X.drap,.018)]
    if emblem: r=r or min(l*.42,h*.26); O+=fleur_or(r,.022,None,lambda x,z:Y(x,z)-.012,-h*zc)
    if dos: O+=ici(fleur_or(r,.022,None,lambda x,z:-Y(-x,z)-.030,-h*zc),(0,0,0),pi)   # (une bannière libre : la fleur sur ses deux faces)
    if barre: O+=madriers('barre',[((-l/2-.10,-.06,.075),(l/2+.10,-.06,.075),.045,.045)],X.boiss,.010,.002)+[boite('attache',x-.035,x+.035,-.105,-.025,-.055,.115,X.or_s,.010) for x in np.linspace(-l/2+.06,l/2-.06,n)]+ferrure([(s*(l/2+.12),-.06,.075) for s in(-1,1)],.040)
    return O
def nobori(p,h=2.9,l=.52,L_=1.75,a=0.,cote=1,g=0.,socle=True):
    """la bannière debout : un mât, sa traverse, l'étoffe attachée d'un côté"""
    O=troncs_('mats',[((0,0,-.05),(0,0,h),.050,.040)],X.boiss)+madriers('trav',[((-cote*.10,0,h-.16),(cote*(l+.20),0,h-.16),.045,.045)],X.boiss,.010,.002)+boules([((0,0,h+.03),.062),((cote*(l+.22),0,h-.16),.038)],X.or_s)+liens((0,0,h-.16),.058,3,e=.015)
    q=oriflamme(l,L_,.09,True,g,3,False,dos=True); O+=ici(q,(cote*(l/2+.09),.075,h-.24))+[boite('attache',cote*(l/2+.09)+x-.03,cote*(l/2+.09)+x+.03,-.035,.035,h-.30,h-.12,X.or_s,.010) for x in(-l*.40,0,l*.40)]
    if socle: O+=blocs('cales',[((.13*cos(t),.13*sin(t),.05),(.10,.08,.09),t) for t in(.4,1.7,2.9,4.1,5.4)],X.pierre,.4,.16)
    return ici(O,p,a)
def rideau(l,h,n=5,emblem=True,a=0.):
    """le rideau court à l'entrée : n pans fendus, la fleur au milieu (accroché en z=0, contre y=0)"""
    f0=U(0,6); w=l/n; O=[]; Y=lambda x,z:-.045-.030*sin(x*5+f0)*min(1,-z*2.5)-.012*sin(x*17+f0)
    for i in range(n): x0=-l/2+i*w; hh=h*(1+.03*sin(i*2.1+f0)); O.append(etoffe('pan_s',lambda u,v,x0=x0,hh=hh:(x0+.008+(w-.016)*u,Y(x0+w*u,-v*hh)-.02*sin(pi*u)*v,-v*hh),7,8,X.drap,.016))
    if emblem: O+=fleur_or(min(h*.40,w*.95),.020,None,lambda x,z:Y(x,z)-.030,-h*.50)
    return O+troncs_('barrer',[((-l/2-.10,-.04,.03),(l/2+.10,-.04,.03),.032,.030)],X.boiss)+[boite('attache',x-.028,x+.028,-.085,.0,-.035,.07,X.or_s,.008) for x in np.linspace(-l/2+.05,l/2-.05,n+1)]
# ======== le jardin
def cerisier(p,h=3.3,g=0,large=1.,dens=1.,penche_=0.,a=0.,nb=44):
    """le cerisier en fleur : tronc noueux, maîtresses branches tordues, rameaux, et des grappes de fleurs roses qui laissent voir le bois"""
    r=np.random.default_rng(7000+g); s=h/3.3; O=[]; T=[(0,0,-.05),(.07*s,-.04*s,.35*s),(-.05*s+penche_*.4,.05*s,.75*s),(.05*s+penche_*.8,.02*s,1.15*s)]; T=[V(q) for q in T]
    def courbe(a,b,n=7,am=.10,c=None): m=(a+b)/2+V(r.normal(size=3)*am*(b-a).length)+(c or V((0,0,0))); return [a*(1-t)**2+m*2*t*(1-t)+b*t*t for t in np.linspace(0,1,n)]
    O.append(tube('tronc_c',courbe(T[0],T[1],4,.02)+courbe(T[1],T[2],4,.04)[1:]+courbe(T[2],T[3],4,.04)[1:],lambda q:s*(.150-.062*q+.09*max(0,1-q/.10)**2),X.ecorce,res=4)); O+=[tube('rac',[V((.05*cos(t),.05*sin(t),.24))*s,V((.17*cos(t),.17*sin(t),.07))*s,V((.36*cos(t+.2),.36*sin(t+.2),-.04))*s],lambda q:s*.062*(1-q*.7),X.ecorce,res=3) for t in [tau*i/5+r.uniform(-.3,.3) for i in range(5)]]
    N_=[]; n=5; a0=r.uniform(0,tau)   # les maîtresses branches
    for i in range(n):
        t=a0+tau*i/n+r.uniform(-.25,.25); k=r.uniform(.55,.95); b=V((cos(t)*.98*large*k*s+penche_,sin(t)*.98*large*k*s,(1.55+r.uniform(.1,.75)+(1-k)*.9)*s)); a1=T[2].lerp(T[3],float(r.uniform(.1,1))); C=courbe(a1,b,9,.10,V((0,0,-.12*s))); O.append(tube('br_c',C,lambda q:s*(.075-.050*q),X.ecorce,res=3)); N_+=[(q,.03*s) for q in C[3:]]
    c=[];ray=[];RA=[]
    for i in range(nb):   # les rameaux : chacun va d'une branche vers la couronne
        z=.93-(i+.5)/nb*1.28; t=i*2.39996+r.uniform(-.3,.3); q=math.sqrt(max(0,1-z*z)); e=r.uniform(.78,1.06); b=V((cos(t)*q*1.38*large*e*s+penche_,sin(t)*q*1.38*large*e*s,(2.18+z*.98*e)*s)); a1=min(N_,key=lambda x:(x[0]-b).length*(1+.35*max(0,(x[0].z-b.z)/s)))[0]; C=courbe(a1,b,6,.12); RA.append(C); N_+=[(C[3],.02)]
        c+=[tuple(b),tuple(C[4]+V(r.normal(size=3)*.10*s)),tuple(b+V(r.normal(size=3)*.17*s))]; ray+=[s*r.uniform(.15,.24),s*r.uniform(.10,.17),s*r.uniform(.10,.16)]
    # une grappe seule en l'air semblerait flotter : on ne garde que celles qui touchent la couronne
    K_=np.array(c); q_=np.array(ray); T_=np.linalg.norm(K_[:,None]-K_[None],axis=2)<(q_[:,None]+q_[None])*1.15; e_=np.arange(len(c))
    while True:
        n_=np.array([e_[T_[i]].min() for i in range(len(c))])
        if (n_==e_).all(): break
        e_=n_
    ok=[bool((e_==e_[3*i]).sum()>=7 or (e_==e_[3*i+1]).sum()>=7) for i in range(nb)]; c=[q for i,q in enumerate(c) if ok[i//3]]; ray=[q for i,q in enumerate(ray) if ok[i//3]]; O+=[tube('ram_c',C,lambda q:s*(.026-.017*q),X.ecorce,res=2) for C,k in zip(RA,ok) if k]
    O.append(houppe(c,ray,X.petale,.050*max(.8,s),3900*dens/s**1.2,.85,.9,.30)); O.append(houppe([q for q in c[::2]],[q*.96 for q in ray[::2]],X.petale2,.036*max(.8,s),900*dens/s**1.2,.80,.8,.25)); return ici(O,p,a)
def petales(P,n=60,mat=None):
    """les pétales tombés : P, des (x, y, rayon)"""
    vs=[];fs=[]
    for x,y,R in P:
        for _ in range(int(n*R)): t=U(0,tau); q=R*U(0,1)**.5; a=U(0,tau); e=U(.022,.040); z=.030+U(0,.012); c=V((x+q*cos(t),y+q*sin(t),z)); d=V((cos(a),sin(a),U(-.25,.35)))*e; w=V((-sin(a),cos(a),U(-.25,.25)))*e*.62; k=len(vs); vs+=[c-d,c+w,c+d,c-w]; fs.append((k,k+1,k+2,k+3))
    return [objet('petales_s',vs,fs,mat or X.petale,False)] if fs else []
def buisson_s(p,l=.5,mat=None,h=.8,dens=1.):
    c=[(0,0,l*.42*h)]+[(l*.52*cos(tau*i/6+.4)*U(.7,1.1),l*.46*sin(tau*i/6+.4),l*.30*h*U(.8,1.3)) for i in range(6)]; r=[l*.40]+[l*U(.25,.34) for _ in range(6)]; return ici([houppe(c,r,mat or X.feuil,.046,2300*dens,.85,.95,.45)],p)
def fougere(p,s=.55,n=11,mat=None):
    """une touffe de fougères : des palmes arquées, folioles de part et d'autre"""
    vs=[];fs=[]
    for i in range(n):
        a=tau*i/n+U(-.25,.25); d=V((cos(a),sin(a),0)); w=V((-d.y,d.x,0)); H=s*U(.75,1.15); inc=U(.75,1.15)
        for j in range(1,13):
            t=j/12; q=d*(H*t*.95)+V((0,0,H*inc*(1.15*t-1.05*t*t)+.04)); e=.20*H*sin(pi*min(1,.18+t*.86))+.010
            for k_ in(-1,1): k=len(vs); vs+=[q-d*.018,q+d*.022,q+w*k_*e+d*.07*s-Z*(.10*e)]; fs.append((k,k+1,k+2))
    return ici([objet('foug_s',vs,fs,mat or X.fougs,False)],p)
def rochers_s(P,g=0,foug=.5,haut=1.,seuls=False):
    """des rochers taillés de pans vifs, fendus, moussus : (x, y, taille) ; un ou deux plus petits à leur pied, une fougère de temps en temps"""
    O=[]; r=np.random.default_rng(500+g); Q=[]
    for x,y,s in P:
        Q.append((x,y,s))
        if not seuls and s>.22:
            t=r.uniform(0,tau)
            for k in range(int(r.integers(1,3))): t+=r.uniform(1.0,2.2); f=r.uniform(.38,.62); Q.append((x+s*(.72+f*.5)*cos(t),y+s*(.72+f*.5)*sin(t),s*f))
        if r.uniform()<foug: t=r.uniform(0,tau); O+=fougere((x+s*1.05*cos(t),y+s*1.05*sin(t),0),float(r.uniform(.34,.52)),9)
    for i,(x,y,s) in enumerate(Q):
        q=np.random.default_rng(5200+g*37+i); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=5 if s>.2 else 4,radius=1); p=np.array([v.co[:] for v in bm.verts]); fs=[tuple(v.index for v in f.verts) for f in bm.faces]; bm.free(); a=q.uniform(0,tau); o_=float(q.uniform(0,90))
        D=q.normal(size=(20,3))*(1,1,.70); D/=np.linalg.norm(D,axis=1,keepdims=True); k=q.uniform(.56,.84,20); d=np.maximum(p@D.T,.05); m=-np.log(np.exp(-90*np.concatenate([k/d,np.ones((len(p),1))],1)).sum(1))/90; H=float(q.uniform(.82,1.18))*haut; vs=[]
        for v,e in zip(p,m): t=perlin.noise(V((v[0]*3.4+o_,v[1]*3.4,v[2]*.9))); e=e*(1+.030*perlin.noise(V(v*2.4)+V((o_,0,0)))-.13*max(0,.12-abs(t))/.12*.55+.014*perlin.noise(V(v*13))); w=v*e*np.array((1.08,.86,H))*s*1.12; vs.append((x+w[0]*cos(a)-w[1]*sin(a),y+w[0]*sin(a)+w[1]*cos(a),s*H*.36+w[2]))
        O.append(objet('roc',vs,fs,X.roche,True))
    return O
def arbuste(p,h=1.3,g=0,mat=None):
    """un petit érable vert, taillé en nuages"""
    r=np.random.default_rng(300+g); s=h/1.3; O=[tube('tronc_c',[(0,0,-.03),(.05*s,.02,.25*s),(-.03*s,0,.55*s),(.04*s,0,.8*s)],lambda q:s*(.055-.028*q),X.ecorce,res=3)]; c=[];R=[]
    for i in range(9): t=i*2.4+r.uniform(-.2,.2); q=.42*s*math.sqrt((i+.4)/9); b=(q*cos(t),q*sin(t),(1.10-.42*(i/9)+r.uniform(-.05,.05))*s); O.append(tube('ram_c',[(.0,0,.5*s),((b[0]*.5),b[1]*.5,.72*s),b],lambda u:s*(.022-.012*u),X.ecorce,res=2)); c+=[b,tuple(V(b)+V(r.normal(size=3)*.10*s))]; R+=[s*r.uniform(.17,.23),s*r.uniform(.12,.17)]
    return ici(O+[houppe(c,R,mat or X.feuil,.048,2100/s,.72,.95,.4)],p)
def bambous(p,n=7,h=2.6,g=0,r_=.30):
    """un bouquet de bambous verts : cannes à nœuds, feuilles en éventail"""
    r=np.random.default_rng(800+g); O=[];c=[];R=[]
    for i in range(n):
        t=r.uniform(0,tau); q=r_*r.uniform(0,1)**.5; H=h*r.uniform(.72,1.1); d=V((cos(t),sin(t),0))*H*r.uniform(.03,.10); b=V((q*cos(t),q*sin(t),0)); pts=[b+d*(k/8)**2+Z*H*k/8 for k in range(9)]; O.append(tube('canne',pts,lambda u:.034*(1-.45*u),X.bambouv,res=2)); O+=[tube('noeudc',[x-Z*.012,x+Z*.012],.040*(1-.05*k),X.bambou,res=2) for k,x in enumerate(pts[1:-1])]
        for k in range(4,9): c.append(tuple(pts[k]+V(r.normal(size=3)*.12))); R.append(r.uniform(.15,.24))
    return ici(O+[houppe(c,R,X.feuil,.075,950,.9,.6,.3)],p)
def palissade(P,h=.55,pas=.16):
    """une clôture de bambou : cannes fendues, deux lisses liées de corde"""
    r=hasard(); O=[]; B=[]; Q=[V((*q,0)) for q in P]
    for a,b in zip(Q,Q[1:]):
        n=max(2,round((b-a).length/pas)); u=(b-a).normalized(); w=V((u.y,-u.x,0)); B+=[(a.lerp(b,i/n)+w*.03*(-1)**i,a.lerp(b,i/n)+w*.03*(-1)**i+Z*h*float(r.uniform(.88,1.12)),.026,.024) for i in range(n+1)]+[(a-u*.08+Z*h*k,b+u*.08+Z*h*k,.026,.024) for k in(.34,.76)]+[(q,q+Z*h*1.15,.042,.040) for q in(a,b)]
        O+=[x for i in range(0,n+1,2) for k in(.34,.76) for x in liens(a.lerp(b,i/n)+Z*h*k,.048,1,tuple(u),.011)]
    return troncs_('cannes',B,X.bambou,X.bambou,8,.04)+O
def bassin_s(p,r=.36,a=0.):
    """la vasque de pierre et son filet d'eau dans un tuyau de bambou"""
    O=[rond('vasque_s',(0,0,0),[(r*.86,0),(r*1.02,.10),(r*1.05,.26),(r*.98,.38),(r*.80,.39),(r*.76,.30)],X.pierre,18),cyl('eau',(0,0,.325),r*.80,r*.80,.006,X.eau_s,20)]+troncs_('tuyau',[((r*1.25,.12,0),(r*1.25,.12,.74),.040,.036),((r*1.45,.14,.66),(r*.18,.02,.54),.030,.026)],X.bambou,X.bambouv,9)+[tube('filet',[(r*.17,.02,.53),(r*.08,.01,.46),(r*.05,.0,.33)],.012,X.eau,res=2)]+liens((r*1.25,.12,.64),.045,3)
    return ici(O,p,a)
def baquet(p,r=.30,h=.42,eau=True):
    """un baquet cerclé de bambou, plein d'eau"""
    T_=tonneau_b((0,0,0),r,h); O=T_[:1]; [bpy.data.objects.remove(o) for o in T_[1:]]; [o.data.materials.clear() or o.data.materials.append(X.boisb) for o in O]
    return ici(O+[rond('cerclb',(0,0,h*z),[(r*k,0),(r*k+.024,.01),(r*k+.024,.035),(r*k,.045)],X.bambou,24) for z,k in((.16,.955),(.70,.985))]+[cyl('eau',(0,0,h*.86),r*.82,r*.82,.006,X.eau_s if eau else X.boisf,20)],p)
def tonnelet(p,r=.20,h=.40,a=0.):
    """un tonnelet de saké emmailloté de paille et cordé"""
    return ici([rond('tonnelet',(0,0,0),[(r*.72,0),(r*.98,h*.22),(r,h*.5),(r*.98,h*.78),(r*.72,h),(.0,h*1.01)],X.chaume,18)]+[tube('cordt',[(r*k*cos(tau*i/18),r*k*sin(tau*i/18),h*z) for i in range(18)],.016,X.chanvre,True,2) for z,k in((.24,1.),(.52,1.03),(.78,1.))]+penche(fleur_or(r*.52,.015),(0,-r*1.01,h*.52),'X',0),p,a)
def pont_rouge(l=2.4,w=.85,fl=.42,n=13):
    """le pont en dos d'âne, le long de X : tablier de madriers, deux arcs laqués, garde-corps rouge à boules d'or"""
    f=lambda x:fl*(1-(2*x/l)**2)+.10; O=[]; B=[]
    for i in range(n*2): x=-l/2+l*(i+.5)/(n*2); s=l/(n*2); u=V((s,0,f(x+s/2)-f(x-s/2))).normalized(); c=V((x,0,f(x))); B.append((c-V((0,w/2,0)),c+V((0,w/2,0)),s*.90,.055,tuple(V((-u.z,0,u.x)))))
    O+=madriers('tablier',B,X.boisb,.010,.004,9); xs=np.linspace(-l/2-.04,l/2+.04,17)
    for s in(-1,1):
        y=s*w/2; O+=[balaye('arcp',[(x,y,f(x)-.045) for x in xs],sec_(.085,.17,.012),X.laquer),balaye('mainc',[(x,y,f(x)+.42) for x in np.linspace(-l/2-.10,l/2+.10,17)],sec_(.075,.060,.014),X.laquer),balaye('lissep',[(x,y,f(x)+.26) for x in xs],sec_(.045,.040,.008),X.laquer)]
        X_=np.linspace(-l/2+.03,l/2-.03,7); O+=madriers('poteaup',[((x,y,f(x)-.06),(x,y,f(x)+(.50 if i in(0,6) else .42)),(.095 if i in(0,6) else .058),(.095 if i in(0,6) else .058)) for i,x in enumerate(X_)],X.laquer,.010,.002,9)
        for x in(X_[0],X_[-1]): O+=[rond('bouton_p',(x,y,f(x)+.50),[(.055,0),(.060,.025),(.034,.045),(.056,.085),(.052,.12),(.001,.165)],X.or_s,12)]
    return O
def ruisseau(P,l=.85,g=0):
    """un bout de ruisseau entre deux rives de galets, qui se perd sous les pierres à ses deux bouts : P, l'axe (x,y)"""
    P=np.array(P,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=24; from scipy.interpolate import CubicSpline as CS; Q=[V((*q,0)) for q in CS(d,P)(np.linspace(0,d[-1],n))]; vs=[];fs=[]; r=np.random.default_rng(60+g); B=[]
    for i,p in enumerate(Q):
        u=(Q[min(n-1,i+1)]-Q[max(0,i-1)]).normalized(); w=V((-u.y,u.x,0)); t=i/(n-1); k=l/2*(1+.16*sin(i*.55+g)+.08*sin(i*1.3))*max(.12,min(1,sin(pi*min(1,max(0,t)))*2.2))**.6; vs+=[p-w*k+Z*.020,p-w*k*.3+Z*.022,p+w*k*.3+Z*.022,p+w*k+Z*.020]
        for s in(-1,1):
            for _ in range(int(r.integers(1,4))): e=float(abs(r.normal()))*.09; q=p+w*(s*(k+.02+e))+u*float(r.uniform(-.09,.09)); z=float(r.choice([.05,.07,.09,.13,.17],p=[.25,.3,.25,.14,.06])); B.append(((q.x,q.y,z*.25),(z*1.15,z*.85,z*.62),float(r.uniform(0,3))))
    fs=[(4*i+j,4*i+j+1,4*i+5+j,4*i+4+j) for i in range(n-1) for j in range(3)]; O=[objet('eau',vs,fs,X.eau_s,True)]
    for i in(0,n-1): B+=[((Q[i].x+float(r.normal())*.10,Q[i].y+float(r.normal())*.10,.05),(float(r.uniform(.12,.22)),float(r.uniform(.10,.17)),float(r.uniform(.09,.16))),float(r.uniform(0,3))) for _ in range(5)]
    return O+blocs('galets',B,X.roche,.7,.14,3,.008)
def sol_s(r,g=0,bord_=.84,chemin=lambda x,y:False,n=46,petal=()):
    """le jardin : mousse et terre, touffes d'herbe au bord, pétales tombés"""
    r2=r if isinstance(r,tuple) else (r,r); return terre_battue(autour(*r2,.45,g),bord_,X.mousse)+verdure(bord(r2[0]*.97,r2[1]*.97,n,.82,1.03,chemin,g+3),.08,.20)+petales(petal)
def muret_s(a,b,hp=.55,hb=.62,e=.17,meurt=True,fruit=.16):
    """un mur d'enceinte : soubassement de pierres ajustées, enduit blanc à meurtrières, chaperon de tuiles (dehors à droite de la marche)"""
    a,b=V((*a,0)),V((*b,0)); L_=(b-a).length; an=math.atan2((b-a).y,(b-a).x); m=(a+b)/2; O=socle_pente(-L_/2,L_/2,-e-.05,e+.05,hp,fruit,.34,dessus=False)+[boite('chaux',-L_/2,L_/2,-e,e,hp-.02,hp+hb,X.chaux,.015),boite('lisse',-L_/2-.01,L_/2+.01,-e-.03,e+.03,hp-.01,hp+.06,X.boisf,.010)]
    if meurt: n=max(1,round(L_/.62)); O+=[amas('meurtriere',[((-L_/2+L_*(i+.5)/n,s*(e+.002),hp+hb*.52),(.040,.012,.105 if i%2 else .050),0) for i in range(n) for s in(-1,1)],X.noir,0)]
    O+=toit_s(-L_/2-.04,L_/2+.04,-e-.12,e+.12,hp+hb-.03,.17,'pignon',rel=.02,f=DROIT,st=style(pas=.17,rang=.24,chev=None,larg=.12,haut_=.07,rive=X.boisf,hafu=X.boisf),volutes=0)
    return ici(O,tuple(m),an)
def toit_chaume(x0,x1,y0,y1,z,H,tg=.52,dx=None,ep=.40,st=None,garni=None,f=None,dens=300,pointe_=.30):
    """le grand toit de chaume : croupe en bas, petit pignon à claire-voie en haut, le faîte de rondins liés et ses croix de bois"""
    f=f or (lambda t:.86*t+.14*t*t); W,Dp=x1-x0,y1-y0; D=Dp/2; dx=D if dx is None else dx; k=dx/D; yg=D*tg; O=[]; Q=[Pan((x0,y0,0),(1,0,0),(0,1,0),W,D,z,H,k,k,yg,D,.0,f,1.),Pan((x1,y0,0),(0,1,0),(-1,0,0),Dp,dx,z,H,1/k,1/k,k*yg,k*yg,.0,f,1.),Pan((x1,y1,0),(-1,0,0),(0,-1,0),W,D,z,H,k,k,yg,D,.0,f,1.),Pan((x0,y1,0),(0,-1,0),(1,0,0),Dp,dx,z,H,1/k,1/k,k*yg,k*yg,.0,f,1.)]
    for P in Q: O+=chaume(P,ep,dens)
    c=(y0+y1)/2; xa,xb=x0+k*yg,x1-k*yg; zt=z+H+ep*.92; zg=z+H*f(tg); r=hasard()
    for s,x in((-1,xa),(1,xb)):   # le pignon : planches, claire-voie, une bouche de chaume tout autour
        w=D*(1-tg); xg=x-s*.26; O+=[objet('fondg',[(xg,c-w,zg-.1),(xg,c+w,zg-.1),(xg,c,z+H)],[(0,1,2)],X.boisf,False)]+madriers('clairev',[((xg+s*.03,c+u*w,zg-.05),(xg+s*.03,c+u*w,zg+(1-abs(u))*(z+H-zg)-.02),.05,.05) for u in(-.6,-.3,0,.3,.6)]+[((xg+s*.05,c-w*(1-t),zg+t*(z+H-zg)),(xg+s*.05,c+w*(1-t),zg+t*(z+H-zg)),.06,.05) for t in(.06,.42)],X.boiss,.008,.003)
        P=Q[0]; B=Q[2]
        for K,sg in((P,1),(B,-1)):   # la tranche du chaume sur les rampants du pignon
            pts=[K.pt(k*yg if (s<0)==(sg>0) else W-k*yg,y) for y in np.linspace(yg*.92,D,9)]; O.append(balaye('chaume',[p+Z*ep*.50+V((s*.015,0,0)) for p in pts],sec_(.10,ep*.98,.03),X.chaume)); vb=[];fb=[];ff=[]
            for _ in range(int(150*D*(1-tg))): t=float(r.uniform(0,len(pts)-1.001)); j=int(t); p=pts[j].lerp(pts[j+1],t-j)+Z*float(r.uniform(-.02,ep*.95)); q=V((s*float(r.uniform(.015,.05)),float(r.normal())*.03,-float(r.uniform(.08,.17)))); p=p+V((s*.055,0,0)); b=len(vb); w_=V((0,-s*.012,0)); vb+=[p-w_,p+w_,p+q+w_,p+q-w_]; fb.append((b,b+1,b+2,b+3)); o_=float(r.uniform(3,60)); ff+=[(o_,0,0),(o_,.01,0),(o_+.1,.01,0),(o_+.1,0,0)]
            O.append(_bloc('chaume_b',vb,fb,ff,[X.chaume]))
    # le faîte : un bourrelet de chaume, trois rondins, des chevalets croisés liés de corde
    O+=[tube('chaume',[(x,c,zt-.06) for x in np.linspace(xa-.10,xb+.10,7)],.17,X.chaume,res=3)]; e=.24
    O+=troncs_('faite_b',[((xa-.34,c,zt+.16),(xb+.34,c,zt+.16),.062,.056)]+[((xa-.18,c+s*e,zt-.10),(xb+.18,c+s*e,zt-.10),.042,.040) for s in(-1,1)],X.boiss); n=max(3,round((xb-xa)/.62))
    for i in range(n+1):
        x=xa-.06+(xb-xa+.12)*i/n; O+=troncs_('chevalet',[((x,c+s*(e+.13),zt-.26),(x+.0,c-s*pointe_*.55,zt+.16+pointe_*.75),.046,.040) for s in(-1,1)],X.boiss)+liens((x,c,zt+.17),.085,3,(1,0,0),.018)+[y for s in(-1,1) for y in liens((x,c+s*e,zt-.10),.062,2,(1,0,0),.015)]
    return O
