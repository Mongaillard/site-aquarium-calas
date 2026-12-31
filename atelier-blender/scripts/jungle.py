# jungle.py : l'armée des Océlans, le peuple de la jungle. Les matières (coton matelassé, grecques tissées, peau de jaguar, jade, obsidienne, plumes), les pièces communes, puis le lancier aux plumes.
# D'après les images : tenues.png, ouvriers-engins.png. Les motifs viennent de jungle_motifs.py, les têtes de visages_neufs.py et poils_jungle.py.
from samourais3 import *; from samourais import _joint,_poids,_brode,_bro,_tour
from poils_jungle import jade_,chanvre_,bijoux
from soleil import lacees,sandales,pan_brode
ROUGE_P=(.118,.0050,.0095); VERT_P=(.008,.050,.017); CREME_J=(.60,.525,.395)
# ---- les matières
def _axe(t,c,d,h):
    """autour d'un membre, dans la pose de repos (le droit est le reflet du gauche) : l'angle, compté depuis h, et la distance le long de l'axe d"""
    s=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,repos_(t),s.inputs[0]); v=t.nodes.new('ShaderNodeCombineXYZ'); L(t,mth(t,'ABSOLUTE',s.outputs[0]),v.inputs[0]); L(t,s.outputs[1],v.inputs[1]); L(t,s.outputs[2],v.inputs[2]); w=t.nodes.new('ShaderNodeVectorMath'); w.operation='SUBTRACT'; L(t,v.outputs[0],w.inputs[0]); w.inputs[1].default_value=tuple(c)
    d=nzv(np.array(d,float)); h=np.array(h,float); h=nzv(h-d*(h@d)); k=np.cross(d,h); r=[]
    for e in(d,h,k): q=t.nodes.new('ShaderNodeVectorMath'); q.operation='DOT_PRODUCT'; L(t,w.outputs[0],q.inputs[0]); q.inputs[1].default_value=tuple(e); r.append(q.outputs['Value'])
    return mth(t,'ARCTAN2',r[2],r[1]),r[0]
def _sep(t): s=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,repos_(t),s.inputs[0]); return s
def jambe_(A): B=A['B']; a,b=np.array(B['calf_l'][0]),np.array(B['calf_l'][1]); return a,b-a,P3_(0,-1,0)
def manche_(A): B=A['B']; a,b=np.array(B['upperarm_l'][0]),np.array(B['upperarm_l'][1]); return a,b-a,P3_(0,0,1)
def avant_(A): B=A['B']; a,b=np.array(B['lowerarm_l'][0]),np.array(B['lowerarm_l'][1]); return a,b-a,P3_(0,0,1)
def coton_(nom,c=CREME_J,**k): return etoffe(nom,c,.95,ombre=(.44,.40,.40),ech=11,rug=.93,**k)
def tisse_(nom,f,repete=False,rug=.86,prof=.0040,sale=.40):
    """une étoffe dont tout le dessin est tissé : « bro » dit la place dans le motif"""
    m,t,p=nt(nom); v=bro_uv(t); k=image_(t,f,v,repete); r=rgb_(t,image_(t,f+'-rel',v,repete,True)); k=mixc(t,plage(t,bruitr(t,7,4,rug=.65),.42,.76,0,sale),k,mixc(t,1.,k,(.42,.38,.38),'MULTIPLY')); k=mixc(t,plage(t,trame_(t,.0030),-.6,.6,min(.22,.06+.4*sale),0),k,mixc(t,1.,k,(.45,.42,.42),'MULTIPLY')); k=k if sale>=.2 else mixc(t,1.,k,(1.16,1.15,1.14),'MULTIPLY'); L(t,creuse(t,k,.03,.55 if sale>=.2 else .20,(.03,.02,.02)),p.inputs['Base Color'])
    p.inputs['Roughness'].default_value=rug; p.inputs['Specular IOR Level'].default_value=.2; p.inputs['Sheen Weight'].default_value=.10; relief(t,p,(r[0],.75,prof),(trame_(t,.0030),.30,.0006),(bruitr(t,9,3,(1,1,.3)),.35,.006*min(1.,sale/.4))); return m
def bande_m(m,co,n,larg,f,dec=0.):
    """tisse la bande du motif autour d'un membre ou du tronc ; co=(angle, hauteur) déjà branchés"""
    t=m.node_tree; p=principe(m); a,z=co(t); v=uv_(t,mth(t,'MULTIPLY',a,n/(2*pi)),mth(t,'DIVIDE',mth(t,'SUBTRACT',z,dec),larg)); de=mth(t,'MULTIPLY',mth(t,'GREATER_THAN',v.node.inputs[1].links[0].from_socket,0.),mth(t,'LESS_THAN',v.node.inputs[1].links[0].from_socket,1.)); _brode(t,p,v,de,f); return m
def lisere_col(m,c,n,larg,col):
    """le galon du col : peint le long de la coupe (le plan c, n), sur la largeur larg"""
    t=m.node_tree; p=principe(m); n=nzv(np.array(n,float)); w=t.nodes.new('ShaderNodeVectorMath'); w.operation='SUBTRACT'; L(t,repos_(t),w.inputs[0]); w.inputs[1].default_value=tuple(c); q=t.nodes.new('ShaderNodeVectorMath'); q.operation='DOT_PRODUCT'; L(t,w.outputs[0],q.inputs[0]); q.inputs[1].default_value=tuple(n); d=q.outputs['Value']; b=p.inputs['Base Color']; g=t.nodes.new('ShaderNodeNewGeometry'); q2=t.nodes.new('ShaderNodeVectorMath'); q2.operation='DOT_PRODUCT'; L(t,g.outputs['True Normal'],q2.inputs[0]); q2.inputs[1].default_value=tuple(n); f_=mth(t,'MAXIMUM',mth(t,'SQRT',mth(t,'MAXIMUM',mth(t,'SUBTRACT',1.,mth(t,'POWER',q2.outputs['Value'],2.)),0.)),.22); d=mth(t,'DIVIDE',d,f_)      # la même largeur sur le plat de l'épaule que sur la poitrine
    k=mixc(t,mth(t,'LESS_THAN',d,larg),b.links[0].from_socket,mixc(t,plage(t,trame_(t,.0030),-.6,.6,.5,0),tuple(col),tuple(x*.55 for x in col))); k=mixc(t,mth(t,'LESS_THAN',mth(t,'ABSOLUTE',mth(t,'SUBTRACT',d,larg+.0045)),.0022),k,(.42,.030,.022)); L(t,k,b); return m
def matelas_(nom='matelas',c=CREME_J,pas=.041,n=25,co=None):
    """le coton piqué des cuirasses : des coussins carrés, la couture au fond, le fil qui tire"""
    m=coton_(nom,c); t=m.node_tree; p=principe(m); a,z=(co or _tour)(t); u=mth(t,'MULTIPLY',a,n/(2*pi)); v=mth(t,'MULTIPLY',z,1/pas); g=lambda x:mth(t,'ABSOLUTE',mth(t,'SINE',mth(t,'MULTIPLY',mth(t,'ADD',x,mth(t,'MULTIPLY',bruitr(t,9,2),.16)),pi))); h=mth(t,'POWER',mth(t,'MULTIPLY',g(u),g(v)),.42); b=p.inputs['Base Color']; k=mixc(t,plage(t,h,.10,.55,.92,0),b.links[0].from_socket,tuple(x*.20 for x in c)); L(t,mixc(t,plage(t,h,.75,1.,0,.30),k,tuple(min(1,x*1.35) for x in c)),b)
    b=t.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=1.; b.inputs['Distance'].default_value=.0105; L(t,h,b.inputs['Height']); i=p.inputs['Normal']
    if i.links: L(t,i.links[0].from_socket,b.inputs['Normal'])
    L(t,b.outputs[0],i); return m
def pelage_(nom,co,n,taille):
    """la peau de jaguar : les rosettes de l'image tournent autour du corps ou du membre, le poil court dessus"""
    m,t,p=nt(nom); a,z=co(t); v=uv_(t,mth(t,'MULTIPLY',a,n/(2*pi)),mth(t,'DIVIDE',z,taille)); k=image_(t,'jun-jaguar',v,True); k=mixc(t,plage(t,bruitr(t,120,3,(1,1,.25),.7),.35,.68,.55,0),k,mixc(t,1.,k,(.34,.28,.24),'MULTIPLY')); k=mixc(t,plage(t,bruitr(t,150,2,(1,1,.25)),.58,.74,0,.35),k,mixc(t,1.,k,(1.9,1.8,1.6),'MULTIPLY')); L(t,creuse(t,k,.05,.6,(.05,.025,.012)),p.inputs['Base Color'])
    p.inputs['Roughness'].default_value=.72; p.inputs['Sheen Weight'].default_value=.25; p.inputs['Sheen Roughness'].default_value=.4; relief(t,p,(bruitr(t,150,3,(1,1,.22),.7),.55,.0022),(bruitr(t,10,3,(1,1,.4)),.5,.008)); return m
def plume_m(nom,c,bout=None):
    """la plume : barbes en épi de part et d'autre de la tige, reflet soyeux ; « bro » = (de -1 à 1 en travers, de 0 à 1 le long)"""
    m,t,p=nt(nom); s=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,bro_uv(t),s.inputs[0]); x=mth(t,'ABSOLUTE',s.outputs[0]); y=s.outputs[1]; b=mth(t,'SINE',mth(t,'ADD',mth(t,'MULTIPLY',mth(t,'SUBTRACT',y,mth(t,'MULTIPLY',x,.17)),2*pi*(44 if FIN else 12)),mth(t,'MULTIPLY',bruitr(t,16,2),3.))); q=lambda f:tuple(min(1,v*f) for v in c)
    k=ramp(t,bruitr(t,26,4,(1,1,.4),.65),[(.28,q(.55)),(.50,c),(.74,tuple(min(1,v*1.55+.002) for v in c))]); k=mixc(t,plage(t,b,-.9,.5,.62,0),k,q(.30)); 
    if bout: k=mixc(t,plage(t,y,.70,.86,0,1),k,bout)
    k=mixc(t,plage(t,y,.0,.30,.55,0),k,q(.35)); k=mixc(t,plage(t,x,.040,.065,.70,0),k,tuple(min(1,v*1.35+.012) for v in c)); L(t,creuse(t,k,.03,.6,q(.18)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.50; p.inputs['Specular IOR Level'].default_value=.13; p.inputs['Sheen Weight'].default_value=0; relief(t,p,(plage(t,b,-1,1,0,1),.55,.0011),(plage(t,x,.03,.09,1,0),.6,.0016)); return m
def obsidienne_():
    m,t,p=nt('obsidienne'); L(t,ramp(t,bruitr(t,14,4),[(.3,(.005,.005,.007)),(.7,(.020,.021,.028))]),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.13; p.inputs['Specular IOR Level'].default_value=.75; p.inputs['Coat Weight'].default_value=.6; p.inputs['Coat Roughness'].default_value=.05; relief(t,p,(bruitr(t,60,2,(1,1,3)),.30,.0016)); return m
def pierre_j(nom='pierre_j',glyphes=False):
    """la pierre des temples : grise, piquée, un peu de mousse au creux"""
    m,t,p=nt(nom); k=ramp(t,bruitr(t,11,6,rug=.68),[(.26,(.072,.067,.055)),(.50,(.152,.142,.121)),(.76,(.255,.240,.207))]); k=mixc(t,plage(t,bruitr(t,70,3),.60,.72,0,.65),k,(.060,.056,.050)); g=t.nodes.new('ShaderNodeNewGeometry'); k=mixc(t,plage(t,g.outputs['Pointiness'],.42,.49,.85,0),k,(.040,.044,.028)); k=mixc(t,plage(t,g.outputs['Pointiness'],.52,.58,0,.45),k,(.52,.49,.43)); k=mixc(t,plage(t,bruitr(t,7,4,rug=.7),.56,.70,0,.45),k,(.080,.105,.042)); H=[(bruitr(t,34,5,rug=.75),.70,.0050),(bruitr(t,130,2),.40,.0014)]
    if glyphes: v=bro_uv(t); r=rgb_(t,image_(t,'jun-glyphes-rel',v,True,True)); k=mixc(t,plage(t,r[0],.25,.75,.90,0),k,(.034,.032,.026)); H.insert(0,(r[0],1.,.016))
    L(t,creuse(t,k,.04,.7,(.028,.028,.018)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.88; relief(t,p,*H); return m
def matieres_jungle(X):
    matieres_samourais(X); matieres_legeres(X); X.chair=chair('chair_j',(.245,.112,.060)); X.jade=jade_(); X.chanvre=chanvre_(); X.or_=metal_('or_j',(.80,.47,.125),.27,.36,patine=(.13,.055,.016),martele=.22,vieux=.9); X.or_c=X.or_; X.obsid=obsidienne_(); X.pierre=pierre_j(); X.glyphes=pierre_j('glyphes_j',True)
    X.coton=coton_('coton_j'); X.frange=coton_('frange_j',(.68,.565,.395)); X.bleu_j=etoffe('bleu_j',BLEU_S,1.05,ombre=(.30,.32,.42),ech=9,rug=.9); X.rouge_j=etoffe('rouge_j',(.27,.014,.014),1.,ombre=(.35,.32,.35),ech=9,rug=.9); X.cuir=cuir_('cuir_j',(.105,.046,.023),.50,.5); X.cuirn=cuir_('cuirn_j',(.058,.027,.016),.52,.5); X.cuir2=X.cuir
    X.pl_r=plume_m('plume_r',ROUGE_P); X.pl_v=plume_m('plume_v',VERT_P); X.pl_b=plume_m('plume_b',tuple(x*1.15 for x in BLEU_S)); X.pl_e=plume_m('plume_e',(.58,.51,.40),(.055,.030,.016))
    X.b_pagne=tisse_('b_pagne_j','jun-pagne'); X.b_cadre=tisse_('b_cadre_j','jun-cadre'); X.b_cle=tisse_('b_cle_j','jun-grecque-c',True); X.b_cleb=tisse_('b_cleb_j','jun-grecque-b',True); X.b_natte=tisse_('b_natte_j','jun-natte',True); X.bois_j=bois_('bois_j',(.080,.036,.018),.42,.55); X.equipe=[X.bleu_j,X.b_pagne,X.b_cadre,X.b_cleb,X.pl_b]; return X
# ---- les plumes, les franges, les perles
def plumes(nom,L_,mat,graine=1,poids=None,A=None,os_=None,pointue=False):
    """des plumes d'une seule pièce : (pied, sens, face, longueur, demi-largeur, courbure vers la face ou (courbure, retombée dans son plan))"""
    n,m=(15,7) if FIN else(6,3); R=np.random.default_rng(graine); vs=[];fs=[];br=[]; T=np.linspace(0,1,n); U=np.linspace(-1,1,m); w_=np.where(T<.10,.10+.35*(T/.10),0)+np.where(T>=.10,.45+.55*np.sin(np.clip((T-.10)/.62,0,1)*pi/2),0); w_=w_*np.where(T>.62,np.sqrt(np.clip(1-((T-.62)/.385)**2,.0,1)),1)
    if pointue=='feuille': w_=np.where(T<.05,.10,np.sin(np.clip((T-.05)/.95,0,1)**1.08*pi)**.82*.97+.05)*np.where(T>.985,.25,1.)      # la longue feuille : large jusqu'aux trois quarts, la pointe fine
    elif pointue: w_=np.where(T<.10,.07,0)+np.where(T>=.10,np.sin(np.clip((T-.10)/.90,0,1)**.62*pi)**.80+.05,0)*np.where(T>.985,.25,1.); w_=np.where(T<.10,.07,w_)
    for p,d,f,l,w,c in L_:
        arc=c[2] if isinstance(c,tuple) and len(c)>2 else 0.; c,pl=c[:2] if isinstance(c,tuple) else (c,0.); z=nzv(np.array(d,float)); f=np.array(f,float); f=nzv(f-z*(f@z)); x=np.cross(f,z); b=len(vs); de=1-.16*R.random((n,2))*(T[:,None]>.2)*(1 if FIN else 0); v_=R.uniform(-.06,.06)+pl
        for i,t in enumerate(T):
            if arc:      # la plume se recourbe en arc de cercle dans son plan, d'un angle « arc » du pied à la pointe
                g=arc*t; a_=nzv(z*np.cos(g)+x*np.sin(g)); l_=x*np.cos(g)-z*np.sin(g); q_=np.array(p)+z*l*np.sin(g)/arc+x*l*(1-np.cos(g))/arc
                for u in U: vs.append(tuple(q_+f*(c*l*t*t-.16*w*abs(u)*w_[i])+l_*(u*w*w_[i]*de[i,int(u>0)]))); br.append((u,t))
                continue
            for u in U: vs.append(tuple(np.array(p)+z*l*(t-.10*c*c*t**3)+f*(c*l*t*t-.16*w*abs(u)*w_[i])+x*(u*w*w_[i]*de[i,int(u>0)]+v_*l*t*t))); br.append((u,t))
        fs+=[(b+i*m+j,b+i*m+j+1,b+(i+1)*m+j+1,b+(i+1)*m+j) for i in range(n-1) for j in range(m-1)]
    o=bro_(objet(nom,vs,fs,mat),br)
    if poids: return coud(o,A,poids)
    return lie(o,A['arm'],os_) if os_ else o
def franges(A,P,l,mat,poids=None,r=.0030,graine=2,var=.16,nom='frange',dehors=(0,0,0)):
    """des brins serrés qui pendent des points P"""
    R=np.random.default_rng(graine); vs=[];fs=[]; r=r*(1 if FIN else 1.7); P=np.array(P,float)[::1 if FIN else 2]
    for p in P:
        k=l*R.uniform(1-var,1+var*.5); e=R.normal(0,.10*l,2); b=len(vs)
        for i,t in enumerate((0,.35,.75,1.)): q=p+P3_(e[0]*t*t,e[1]*t*t*.5,-k*t)+np.array(dehors)*t*l; rr=r*(1,1.08,.95,.45)[i]; vs+=[tuple(q+P3_(rr*cos(a),rr*math.sin(a),0)) for a in(0,pi/2,pi,3*pi/2)]
        fs+=[(b+4*i+j,b+4*i+(j+1)%4,b+4*i+4+(j+1)%4,b+4*i+4+j) for i in range(3) for j in range(4)]+[(b+12,b+13,b+14,b+15)]
    return coud(objet(nom,vs,fs,mat),A,poids or bas_(A))
def bord_bas(o,z,pas=.0062,tol=.004):
    """les points de l'ourlet d'une jupe, à pas égal"""
    Q=np.array([v.co for v in o.data.vertices]); Q=Q[np.abs(Q[:,2]-z)<tol]; a=np.arctan2(Q[:,1]+.01,Q[:,0]); i=np.argsort(a); Q=Q[i]; a=a[i]; an=np.linspace(-pi,pi,721)[:-1]; G=np.stack([np.interp(an,a,Q[:,k],period=2*pi) for k in(0,1,2)],1); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[G,G[:1]],axis=0),axis=1))]; n=int(s[-1]/pas); G=np.r_[G,G[:1]]; return np.stack([np.interp(np.linspace(0,s[-1],n+1)[:-1],s,G[:,k]) for k in(0,1,2)],1)
def frange_pan(A,p,l,mat,n=9,pas=.0055,bas_x=.30):
    """la frange au bas d'un pan (pan_brode) : elle suit les mêmes jambes que lui"""
    Q=np.array([v.co for v in p.data.vertices])[-n:]+[0,.005,.020]; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; k=int(s[-1]/pas); P=np.stack([np.interp(np.linspace(0,s[-1],k),s,Q[:,j]) for j in(0,1,2)],1); f=bas_(A); return franges(A,P,l,mat,lambda q:f(np.array([q[0]*bas_x,q[1],q[2]])))
def ceinture_j(A,T,z,larg,mat,ec=.010,n=3.,ep=.009,nom='ceinture'):
    """une bande à plat autour de la taille, son motif sans couture visible (elle est dans le dos)"""
    an=np.linspace(-180,180,121 if FIN else 61); K=(0,.08,.5,.92,1); G=[T.p(an,z+(k-.5)*larg,ec-(.003 if k in(0,1) else 0)) for k in K]; o=grille(nom,[[tuple(p) for p in l] for l in G],mat); bro_(o,[(n*a/360.,k) for k in K for a in an]); m=o.modifiers.new('e','SOLIDIFY'); m.thickness=ep; m.offset=-1; return coud(maille(o),A,poids_taille(A,z))
def gonfle(o,e):
    """la surface d'une pièce, grossie de e : ce qu'on voit une fois l'étoffe épaissie et ses coussins poussés"""
    from mathutils.bvhtree import BVHTree
    return BVHTree.FromPolygons([v.co+v.normal*e for v in o.data.vertices],[tuple(f.vertices) for f in o.data.polygons])
def collier_j(A,X,B,rx=.090,av=.128,ar=.074,r0=.0085,r1=.0135,mats=None,dos=168,pend=0.,cy=-.004,leve=.010,haut=0.):
    """un rang de perles autour du cou, qui repose sur l'habit : un ovale vu d'en haut (rx de côté, av devant, ar derrière), chaque perle descend jusqu'à toucher ; pend : le devant tombe d'autant sur la poitrine"""
    mats=mats or(X.jade,); dz=A['dz']; kx=A['kx']; S={}; ry=lambda a,i:(r0+(r1-r0)*math.cos(rad(a/2))**3)*(1. if i%2==0 or len(mats)<2 else .62)
    Z={}
    def sol(a):
        a=round(a*2)/2
        if a not in Z: c,s=cos(rad(a)),math.sin(rad(a)); h=[t.ray_cast(V((rx*kx*s,cy-(av if c>0 else ar)*c,1.475+dz+haut*(1-float(st(c,.75,.91)))+.03*(c<0))),V((0,0,-1)),.40)[0] for t in B]; Z[a]=max([q.z for q in h if q is not None] or [1.42+dz])
        return Z[a]
    def pos(a,rr):
        c,s=cos(rad(a)),math.sin(rad(a)); x=rx*kx*s; y=cy-(av if c>0 else ar)*c; z=max(sol(a+k)-.0034*abs(k) for k in range(-26,27,2))+rr*.6+leve      # le fil franchit la marche du col sans se casser : il redescend en pente douce
        if pend and c>0: z1=z-pend*c**3; y=min(y,devant_(B,x,z1)-rr*.7-leve); z=z1
        return P3_(x,y,z)
    for s in(1,-1):
        a=0.; i=0; L_=[(pos(0,ry(0,0)),ry(0,0),0)]
        while a<dos:
            i+=1; r_=L_[-1][1]; b=a
            while b<dos+6 and np.linalg.norm(pos(s*b,ry(b,i))-L_[-1][0])<r_+ry(b,i)+.0006: b+=.5
            a=b
            if a<dos: L_.append((pos(s*a,ry(a,i)),ry(a,i),i))
        for p,rr,i in(L_ if s>0 else L_[1:]): S.setdefault(i%len(mats),[]).append(boule_('perle',tuple(p),rr,mats[i%len(mats)],(1,1,.92),3 if FIN else 2))
    return [coud(_joint('perles',v),A,poids_buste(A)) for v in S.values()]
# ---- les visages sculptés : jade, or, pierre
def _g(d,w): return np.exp(-(d/w)**2)
def face_h(U,V_,colere=1.):
    """la hauteur d'un visage de dieu : arcades froncées, yeux ronds percés, nez large, bouche carrée aux dents serrées, disques aux oreilles"""
    x=np.abs(U); h=.0*U; arc=.36-.20*(1-x)*colere+.10*x; h=h+.42*_g(V_-arc-.02,.085)*st(x,.05,.16)*(1-st(x,.74,.86)); h=h-.30*np.exp(-((x-.40)/.23)**4-((V_-.16)/.15)**4); re=np.hypot((x-.40)/1.15,V_-.15); h=h+.34*np.sqrt(np.clip(1-(re/.155)**2,0,1))-.32*np.exp(-(re/.055)**4)
    ln=.075+.17*np.clip((.34-V_)/.50,0,1)**1.4; h=h+.62*np.clip((.42-V_)/.52,0.,1)**.7*(1-st(x/ln,.55,1.15))*(V_>-.165)*(V_<.42); h=h+.26*np.exp(-(np.hypot(x-.185,V_+.085)/.095)**4)-.30*np.exp(-(np.hypot(x-.13,V_+.115)/.042)**4)
    h=h+.20*_g(np.hypot(x-.58,V_+.20),.17); m=np.maximum(x/.56,np.abs(V_+.50)/.235); h=h+.30*np.exp(-((m-1.)/.20)**4)-.34*(1-st(m,.74,.88)); den_=(m<.80)*(np.abs(V_+.50)>.026)*(np.abs(np.modf(x*6.2+.5)[0]-.5)<.40); h=h+.44*den_; croc=(np.abs(x-.33)<.060)*(V_<-.40+.0)*(V_>-.70); h=h+.14*croc*(m<.84); h=h+.10*_g(V_+.86,.09)*(x<.45)
    h=h+.24*(V_>.60)*(.62+.38*(np.abs(np.modf((U+1.03)*4.6)[0]-.5)<.40)); o=np.hypot(x-.90,V_+.02); return h+.30*np.exp(-(o/.16)**6)-.26*np.exp(-(o/.065)**4)
def masque_j(X,l,h,e,mat,rond=False,nom='masque',colere=1.):
    """le visage sculpté : l, h demi-côtés ; e l'épaisseur ; tourné vers -Y, posé en y=0"""
    n=84 if FIN else 30; u=np.linspace(-1.04,1.04,n); U,V_=np.meshgrid(u,u); d=np.hypot(U,V_) if rond else (np.abs(U)**4.5+np.abs(V_)**5)**(1/5.); F=(d<=1.0); B=.50*(1-np.clip(d,0,1)**3); s=1.30 if rond else 1.; H=np.maximum(e*(.30+B+.55*face_h(U*s,V_*s,colere)*(1-st(d,.78,.92) if rond else 1)+(.26*np.exp(-((d-.90)/.07)**4) if rond else 0)),.10*e)
    I=-np.ones(U.shape,int); K=np.argwhere(F); I[F]=np.arange(len(K)); vs=[(U[i,j]*l,-H[i,j],V_[i,j]*h) for i,j in K]; b=len(vs); vs+=[(U[i,j]*l,.002,V_[i,j]*h) for i,j in K]; fs=[]; bo={}
    for i in range(n-1):
        for j in range(n-1):
            q=(I[i,j],I[i,j+1],I[i+1,j+1],I[i+1,j]); q=tuple(int(a) for a in q if a>=0)
            if len(q)>2:
                fs.append(q); fs.append(tuple(a+b for a in q[::-1]))
                for a,c in zip(q,q[1:]+q[:1]): bo[(a,c)]=1
    fs+=[(c,a,a+b,c+b) for a,c in bo if(c,a) not in bo]; return objet(nom,vs,fs,mat)
def sous_collier(O,h): return min(v.co.z for o in O if o.name.startswith('perles') for v in o.data.vertices if abs(v.co.x)<.03 and v.co.y<0)-h*.82
def pendentif(A,X,B,o,z,ec=.004,x=0.):
    """accroche un bijou plat au milieu de la poitrine"""
    y=devant_(B,x,z); n=(devant_(B,x,z+.03)-devant_(B,x,z-.03))/.06; o.data.transform(M.Translation((x,y-ec,z))@M.Rotation(-math.atan(n),4,'X')); return coud(o,A,(lambda w:lambda q:w)(poids_buste(A)(np.array([x,y,z]))))
# ---- les pièces du costume
def ganse(A,X,c,n,mat,d,qui,larg=.020,ep=.010): return bande(A,'ganse',c,n,larg,mat,d,qui,epais=ep,lisse=2)
def gambison(A,X,bas=.845,manche=.172):
    """la cuirasse de coton piqué, ganse du camp aux emmanchures, à l'encolure et au bas"""
    dz,zc,kx=A['dz'],A['mes']['zc'],A['kx']; q=lambda C,D:(tors_(D)+D['upperarm_l']+D['upperarm_r']>.45)&(C[:,2]>zc-.06); d=.026; O=[peau(A,'gilet',q,X.matelas,d,1,.012,[((k*manche*kx,0,1.35+dz),(-k,0,.10)) for k in(1,-1)]+[((0,0,1.462+dz),(0,-.62,-1)),((0,0,zc-.03),(0,0,1))],lisse=2,groupes=('helper-tights',))]
    O+=[ganse(A,X,(k*manche*kx,0,1.35+dz),(k,0,-.10),X.bleu_j,d+.008,(lambda k:lambda C,D:(tors_(D)+D['upperarm_l']+D['upperarm_r']>.4)&(C[:,2]>1.12+dz)&(C[:,0]*k>.08))(k),.034,.013) for k in(1,-1)]+[ganse(A,X,(0,0,1.466+dz),(0,-.62,-1),X.bleu_j,d+.008,lambda C,D:(tors_(D)>.4)&(C[:,2]>1.30+dz)&(np.abs(C[:,0])<.17),.026,.013)]
    f=jupe_(zc,.0,.12); O.append(peau(A,'faude',lambda C,D:C[:,2]>.5,X.matelas,d+.002,1,.012,[((0,0,bas),(0,0,1)),((0,0,zc+.012),(0,0,-1))],lisse=2,forme=f,groupes=('helper-skirt',))); O.append(peau(A,'ganse',lambda C,D:C[:,2]>.5,X.bleu_j,d+.006,1,.012,[((0,0,bas-.012),(0,0,1)),((0,0,bas+.018),(0,0,-1))],lisse=2,forme=f,groupes=('helper-skirt',))); return O
def jupe_j(A,X,mat,bas,d=.018,frange=.060,evase=.13,amp=.030):
    """la jupe de coton, sa bande tissée au bas, sa frange"""
    zc=A['mes']['zc']; J=peau(A,'jupe',lambda C,D:C[:,2]>.36,mat,d,1,.007,[((0,0,bas),(0,0,1)),((0,0,zc+.02),(0,0,-1))],lisse=3,forme=jupe_(zc,amp,evase,9),groupes=('helper-skirt',)); return [J]+([franges(A,bord_bas(J,bas)+P3_(0,0,.004),frange,X.frange)] if frange else [])
def touffe_hanche(A,X,T,a0,z,l=.26,ouvre=17.,n=4,ec=.012,mats=None,graine=1,w=.021):
    """le bouquet de plumes qui pend à la ceinture : les rouges dessus, les vertes plus longues dessous"""
    f=bas_(A); O=[]
    for r,(mt,k,e) in enumerate(zip(mats or(X.pl_v,X.pl_r),(1.,.66),(0.,.009))):
        L_=[]
        for i in range(n+1-r): b=(i-(n-r)/2)/max(1,(n-r)/2); a=a0+b*ouvre*.55; p=T.p(a,z,ec+e)[0]; de=nzv(P3_(p[0]-T.c[0],p[1]-T.c[1],0)); la=P3_(-de[1],de[0],0); L_.append((p,P3_(0,0,-1)+la*b*.30+de*.16,de,l*k*(1-.16*abs(b)),w*(1 if FIN else 1.25),-.10))
        O.append(plumes('plumes-hanche',L_,mt,graine+r,lambda q:f(np.array([q[0],q[1],q[2]])),A))
    return O
def bracelet_j(A,X,k,larg,mat,d=.010,ep=.008,ganse_=None,frange=None):
    """au-dessus du coude : la bande tissée du bras, deux ganses"""
    O=[]
    for c in 'lr':
        a,de,h,k_,l=axe_bras(A,c); g=(lambda c:lambda C,D:D['upperarm_'+c]>.5)(c); O.append(bande(A,'bracelet',a+de*l*k,de,larg,mat,d,g,groupes=('body',),epais=ep,lisse=3)); O+=[bande(A,'jonc',a+de*l*k+de*s*larg*.5,de,.008,ganse_ or X.chanvre,d+.003,g,groupes=('body',),epais=ep,lisse=3) for s in(-1,1)]
    return O
def jambiere_j(A,X,mat,haut,bas,d=.014,frange=.045,lien=None):
    """la bande tissée du mollet et sa frange"""
    kz=A['kz']; q=lambda C,D:pied_(C,D)&(C[:,2]>.10)&(C[:,2]<.62); g=peau(A,'guetre',q,mat,d,1,.007,[((0,0,bas*kz),(0,0,1)),((0,0,haut*kz),(0,0,-1))],groupes=('body',),lisse=3); O=[g]+[bande(A,'jonc',(0,0,z*kz),(0,0,1),.012,lien or X.chanvre,d+.004,q,groupes=('body',),epais=.008,lisse=3) for z in(haut-.004,bas+.006)]
    if frange:
        Q=np.array([v.co for v in g.data.vertices]); w=_poids(g) if 0 else None; P=[]
        for s in(1,-1):
            K=Q[(np.abs(Q[:,2]-bas*kz)<.004)&(Q[:,0]*s>0)]; c=K.mean(0); a=np.arctan2(K[:,1]-c[1],K[:,0]-c[0]); i=np.argsort(a); an=np.linspace(-pi,pi,57 if FIN else 41)[:-1]; P+=[np.array([np.interp(t,a[i],K[i,j],period=2*pi) for j in(0,1,2)])+P3_(cos(t),math.sin(t),0)*.004 for t in an]
        O.append(franges(A,P,frange,X.frange,lambda q:{('calf_l' if q[0]>0 else 'calf_r'):1.}))
    return O
def plumet(A,X,p,sens,face,n=5,l=.17,mat=None,ouvre=.55,w=.017,courbe=.30,graine=4,mats=None):
    """l'aigrette piquée dans les cheveux : des plumes en éventail, un anneau d'or au pied"""
    q_=PN._lieu(A); p=np.array(q_(*p),float); z=nzv(np.array(sens,float)); f=np.array(face,float); f=nzv(f-z*(f@z)); x=np.cross(f,z); O=[]; S={}
    for i in range(n): b=(i-(n-1)/2)/max(1,(n-1)/2); S.setdefault(i%len(mats) if mats else 0,[]).append((p+x*b*.006,z+x*b*ouvre,f,l*(1-.20*b*b),w,courbe))
    for k,L_ in S.items(): O.append(plumes('aigrette',L_,mats[k] if mats else (mat or X.pl_r),graine+k,A=A,os_='head'))
    b=revolution('douille',[(.0085,-.014),(.0125,-.012),(.0105,-.004),(.0105,.006),(.0130,.012),(.0085,.014)],X.or_,20); T=np.eye(4); T[:3,0],T[:3,1],T[:3,2],T[:3,3]=x,f,z,p; b.data.transform(M(T.tolist())); return O+[lie(b,A['arm'],'head')]
# ---- les armes
def pointe_obs(l,w,e,mat,z0=0.,graine=5,nom='fer'):
    """une pointe d'obsidienne taillée à éclats : une arête au milieu, de longues écailles qui montent vers elle, le tranchant dentelé"""
    R=np.random.default_rng(graine); n=19; T=np.linspace(0,1,n); W=np.interp(T,[0,.05,.12,.24,.36,.6,.85,1.],[.30,.33,.72,1.,.98,.74,.34,.0]); vs=[]; K=[(1,0),(.62,.62),(.16,1.),(-.20,.96),(-.62,.58),(-1,0),(-.62,-.62),(-.16,-1.),(.20,-.96),(.62,-.58)]; k=len(K)
    for i,(t,q) in enumerate(zip(T,W)):
        for j,(x,y) in enumerate(K): c=(i%2)*2-1; g=1+(.070*c+R.uniform(-.05,.05) if abs(x)==1 else R.uniform(-.10,.10)); h=1+(.17*c*(1 if j in(1,3,6,8) else -1)*(.3<abs(x)<.9 or abs(x)<.21)+R.uniform(-.10,.10)); vs.append((w*q*x*g,e*max(q,.02)**.8*y*h,z0+l*t+(l/n*(.55*(1-abs(x))-.2)+R.uniform(-.003,.003) if 0<i<n-1 else 0)))
    return objet(nom,vs,[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(n-1) for j in range(k)]+[tuple(range(k))[::-1]],mat,False)
def tours_(r,z,h,mat,ep=.0042,nom='lien'):
    """des tours de fil serrés autour d'une hampe"""
    n=max(2,int(round(h/(ep*1.7)))); return tube(nom,[(r*cos(a),r*math.sin(a),z-h/2+h*a/(2*pi*n)) for a in np.linspace(0,2*pi*n,10*n+1)],ep,mat,res=1)
def lance_j(X,l=2.20):
    """la lance : la grande feuille d'obsidienne, la virole d'or, les ligatures rouges, bleues et de chanvre, trois plumes"""
    O=[pointe_obs(.330,.044,.0130,X.obsid,l-.330),tube('hampe',[(0,0,z) for z in np.linspace(.02,l-.300,14)],lambda u:.0165-.0015*u,X.bois_j,res=3)]; O+=[revolution('virole',[(.014,l-.395),(.0225,l-.392),(.0205,l-.375),(.0205,l-.335),(.0240,l-.325),(.0240,l-.312),(.012,l-.300)],X.or_,20),revolution('talon',[(.001,-.002),(.013,.002),(.019,.03),(.0195,.085),(.0165,.092)],X.or_,16)]
    for z,h,m in((l-.445,.060,X.bleu_j),(l-.520,.020,X.or_),(l-.570,.050,X.rouge_j),(.66,.040,X.rouge_j),(.615,.030,X.bleu_j),(.560,.055,X.chanvre),(1.42,.030,X.or_)): O.append(tours_(.0170,z,h,m))
    O.append(tube('poignee',[(0,0,z) for z in np.linspace(.86,1.21,60)],lambda u:.0178+.0012*sin(u*180),X.cuirn,res=2)); o=_joint('lance',O)
    P=[(P3_(.018*cos(a),.018*math.sin(a),l-.585),P3_(cos(a)*.30,math.sin(a)*.30,-1),P3_(cos(a),math.sin(a),0),.150,.0145,-.05) for a in(.3,2.4,4.5)]; return _joint('lance',[o,plumes('plume',P[:2],X.pl_r,3),plumes('plume',P[2:],X.pl_v,4)])
def ecu_j(X,r=.335,nom='bouclier'):
    """le bouclier rond de l'image : cuir noir-vert, une étoile de larges plumes rouges, le visage de jade dans son soleil d'or clouté, la ganse du camp, le bord bandé de chanvre, dessous la frange et deux rangs de plumes ; normale +Z, haut +X"""
    b=lambda q:.046*(1-(q/r)**2); Z_=P3_(0,0,1); R_=lambda a:P3_(cos(a),math.sin(a),0); fond=cuir_('fond_ecu',(.012,.017,.013),.55)
    O=[revolution('disque',[(r*k,b(r*k)) for k in(1.,.85,.68,.5,.3,.12,.001)],fond,48),revolution('dos',[(.001,-.014),(r*.99,-.014),(r,.0)],X.bois_j,48),revolution('bord-cuir',[(r*.86,b(r*.86)-.002),(r*.865,b(r*.865)+.006),(r*.93,b(r*.93)+.007),(r*.97,b(r*.97)+.004)],X.cuir,64),revolution('ganse',[(r*.845,b(r*.845)-.002),(r*.848,b(r*.848)+.008),(r*.862,b(r*.862)+.010),(r*.876,b(r*.876)+.007)],X.bleu_j,64)]
    n,m,tr=(289,11,36) if FIN else (97,7,24); G=[]      # le bord : des bandes de chanvre enroulées
    for a in np.linspace(0,2*pi,n):
        q=.0185*(1+.15*abs(math.sin(a*tr/2+.6*math.sin(3*a)))**.55); G.append([tuple(R_(a)*(r*.995+q*cos(e))+Z_*(q*math.sin(e)*1.05+.002)) for e in np.linspace(0,2*pi,m)])
    O.append(grille('ourlet',G,X.chanvre))
    mq=masque_j(X,.060,.070,.028,X.jade,True); mq.data.transform(M(((0,0,1,0),(1,0,0,0),(0,-1,0,b(0)+.010),(0,0,0,1)))); h=b(.07); O+=[mq,revolution('anneau',[(.066,h),(.068,h+.020),(.074,h+.025),(.080,h+.018),(.098,h+.014),(.104,h+.019),(.109,h+.013),(.110,h-.004)],X.or_,48)]
    O+=[boule_('clou',tuple(R_(a)*.089+Z_*(h+.017)),.0052,X.or_,(1,1,.75),2) for a in np.linspace(0,2*pi,17)[:-1]]
    O+=[tube('poignee',[(-.085,0,-.010),(-.070,0,-.058),(.070,0,-.058),(.085,0,-.010)],.014,X.cuirn,res=2),tube('enarme',[(-.060,.150,-.010),(-.055,.150,-.075),(0,.150,-.100),(.055,.150,-.075),(.060,.150,-.010)],.016,X.cuirn,res=2)]
    al=np.random.default_rng(21); L_=(r*.835-.098); et=[(R_(a)*(.096 if i%2 else .104)+Z_*(b(.10)+(.011 if i%2 else .005)),R_(a+al.uniform(-.05,.05))-Z_*(.10+.09*L_/r),Z_,L_*(1.02 if i%2 else .90)*al.uniform(.94,1.04),.0265 if i%2 else .0225,-.03) for i,a in enumerate(np.linspace(0,2*pi,31)[:-1])]
    A_=lambda n_,o_:np.linspace(pi-o_,pi+o_,n_); de=lambda a,i,k:P3_(-1,k*math.sin(a)*1.+.05*(i%3-1),-.04)
    vert=[(R_(a)*r*.97-Z_*.006,de(a,i,.34),Z_,.235*al.uniform(.88,1.06)*(1-.20*((a-pi)/1.2)**2),.0245,0.) for i,a in enumerate(A_(15,1.22))]; roug=[(R_(a)*r*.98+Z_*.002,de(a,i,.30),Z_,.150*al.uniform(.88,1.08),.0215,0.) for i,a in enumerate(A_(16,1.26))]
    fr=[(R_(a)*r*1.02+Z_*.010,P3_(-1,.22*math.sin(a)+al.uniform(-.10,.10),-.10),Z_,.056*al.uniform(.85,1.12),.0062,0.) for a in A_(46,1.30)]
    return _joint(nom,O+[plumes('plume',et,X.pl_r,6,pointue=True),plumes('plume',vert,X.pl_v,7),plumes('plume',roug,X.pl_r,8,pointue=True),plumes('plume',fr,X.frange,9)])
def au_dos(A,X,o,objs,z=1.20,penche=0.,ec=.030):
    """un bouclier porté dans le dos (normale +Z, haut +X) : retenu par une bandoulière"""
    dz=A['dz']; h=appui(objs)[0].ray_cast(V((0,.7,z+dz)),V((0,-1,0)))[0]; y=(h.y if h is not None else .14)+ec; o.data.transform(M.Translation((0,y,z+dz))@M.Rotation(rad(penche),4,'Y')@M(((0,1,0,0),(0,0,1,0),(1,0,0,0),(0,0,0,1)))); return lie(o,A['arm'],'spine_03')
# ---- les troupes
def lancier_j(X):
    """le lancier aux plumes : cuirasse de coton piqué, ceinture à grecques, pagne du camp, plumes aux hanches, bouclier rond au dos, lance d'obsidienne"""
    matieres_jungle(X); A=corps_sam(X,.90,.42,'jun-guerrier'); zc,dz,kz=A['mes']['zc'],A['dz'],A['kz']; X.matelas=matelas_(); X.jupe_g=bande_m(coton_('jupe_g'),lambda t:_tour(t),4,.092,'jun-grecque',.612); X.guetre=bande_m(coton_('guetre_j',(.40,.030,.026)),lambda t:_axe(t,*jambe_(A)),1.,-.105*kz,'jun-grecque-c',float(jambe_(A)[0][2]-.295*kz)); X.bras_g=bande_m(coton_('bras_j',(.40,.030,.026)),lambda t:_axe(t,*manche_(A)),1.,.040,'jun-grecque-c',float(axe_bras(A,'l')[4]*.60-.020))
    O=[peau(A,'peau',lambda C,D:~((tors_(D)>.70)&(C[:,2]>1.02)&(C[:,2]<1.34+dz)&(np.abs(C[:,0])<.150)),X.chair)]; J=jupe_j(A,X,X.jupe_g,.610); O+=J; G=gambison(A,X); O+=G; Ta=Taille(G+J[:1],zc-.14,zc+.14); A['tronc_bas']=Ta
    O+=obi(A,X,Ta,zc+.056,.056,X.bleu_j,ec=.028)+[ceinture_j(A,Ta,zc-.008,.066,X.b_cle,.014)]+[ceinture_j(A,Ta,zc-.008+k*.036,.010,X.cuirn,.018,ep=.010) for k in(1,-1)]
    P=pan_brode(A,X,appui(G+J[:1]),.500,X.b_pagne,.082,ec=.024,zh=zc-.040); O+=[P,frange_pan(A,P,.078,X.frange)]; [O.extend(touffe_hanche(A,X,Ta,a,zc-.050,.27,n=4,graine=i,ec=.030)) for i,a in enumerate((58,-58,104,-104))]
    B=appui(G[:1]+[O[0]]); Co=collier_j(A,X,B); O+=Co; O.append(pendentif(A,X,B,masque_j(X,.036,.040,.016,X.jade),sous_collier(Co,.040),.014)); O+=bracelet_j(A,X,.60,.040,X.bras_g)+jambiere_j(A,X,X.guetre,.400,.295)+lacees(A,X,.235)
    O+=visage(A,X)+cheveux_s(A,X)+bijoux(A,X)+plumet(A,X,(0,62,1890),(.12,.30,.95),(0,1,-.3),7,.24,ouvre=.75,w=.020,mats=(X.pl_r,X.pl_r,X.pl_v)); O.append(au_dos(A,X,ecu_j(X),G,1.17,-8)); A['outils']={'lance':lance_j(X)}; A['O']=O; return A
def sarbacane_j(X,l=1.46):
    """la sarbacane : un long tube de bois noir, l'embouchure évasée, six viroles d'or, la prise gainée de cuir ; z=0 à l'embouchure"""
    O=[revolution('tube',[(.0075,.05),(.0075,.004),(.0150,.0),(.0195,.010),(.0165,.035),(.0140,.070),(.0135,l*.5),(.0125,l-.004),(.0085,l),(.0080,l-.05)],X.bois_j,20)]
    O+=[revolution('virole',[(.0125,z-h/2-.004),(.0178,z-h/2),(.0166,z-h/2+.006),(.0166,z+h/2-.006),(.0178,z+h/2),(.0125,z+h/2+.004)],X.or_,20) for z,h in((.110,.030),(.205,.012),(.530,.046),(.905,.046),(1.180,.012),(l-.045,.050))]
    O+=[tours_(.0145,z,h,m,.0032) for z,h,m in((.230,.034,X.rouge_j),(.575,.028,X.rouge_j),(1.155,.028,X.bleu_j))]+[tube('poignee',[(0,0,z) for z in np.linspace(.610,.835,40)],lambda u:.0150+.0010*sin(u*150),X.cuirn,res=2)]; return _joint('lance',O)
def dard_j(X,l=.20):
    """la fléchette : une épine, son bourrelet de coton blanc"""
    return _joint('dard',[tube('epine',[(0,0,-l*.35),(0,0,l*.65)],lambda u:.0022*(1-.8*u)+.0003,X.bois_j,res=1),tube('ouate',[(0,0,-l*.42),(0,0,-l*.36),(0,0,-l*.18),(0,0,-l*.08)],lambda u:.0085*math.sin(math.pi*min(1,u*.9+.08))+.0004,X.plume_b,res=2)])
def carquois_j(X,h=.31,r=.050):
    """le carquois peint, pendu à la hanche : glyphes sur fond rouge, cercles de cuir, les fléchettes au coton blanc ; plumes au bas"""
    n=49; Z_=np.linspace(-h,0,9); g=grille('etui',[[((r+.006*(z+h)/h)*cos(a),(r+.006*(z+h)/h)*math.sin(a),z) for a in np.linspace(0,2*pi,n)] for z in Z_],X.b_carq,False); bro_(g,[(a/(2*pi),(z+h)/h) for z in Z_ for a in np.linspace(0,2*pi,n)])
    O=[g,revolution('fond',[(.001,-h-.004),(r*.9,-h-.004),(r*1.02,-h+.004)],X.cuirn,24),revolution('dedans',[(.001,-.05),(r+.001,-.05),(r+.003,.002)],X.cuirn,24)]+[revolution('cercle',[(q,z-.013),(q+.0065,z-.010),(q+.0065,z+.010),(q,z+.013)],X.cuirn,28) for q,z in((r-.001,-h+.012),(r+.0055,-.010))]+[tube('jonc',[((q+.007)*cos(a),(q+.007)*math.sin(a),z) for a in np.linspace(0,2*pi,41)[:-1]],.0030,X.chanvre,ferme=True,res=1) for q,z in((r-.001,-h+.027),(r+.005,-.026))]; R=random.Random(3)
    for i in range(13):
        a=2.4*i; q=.040*math.sqrt(i/13); x,y=q*cos(a),q*math.sin(a); hh=.050+.028*R.random(); d=dard_j(X,.17); d.data.transform(M.Translation((x,y,hh-.02))@M.Rotation(.14*R.uniform(-1,1),4,'X')@M.Rotation(math.pi+.14*R.uniform(-1,1),4,'Y')); O.append(d)
    o=_joint('carquois',O); P=[(P3_(.030*cos(a),.030*math.sin(a),-h),P3_(cos(a)*.22,math.sin(a)*.22,-1),P3_(cos(a),math.sin(a),0),l_,.015,-.05) for a,l_ in((-1.2,.17),(-2.2,.20),(.2,.15))]; return _joint('carquois',[o,plumes('plume',P[:1]+P[2:],X.pl_r,5),plumes('plume',P[1:2],X.pl_v,6)])
def plaque_jade(A,X,c,k,l,h,d=.016):
    """la plaque de jade au dos de l'avant-bras, sertie d'or"""
    a,de,hb,co,L_=axe_bras(A,c,'lowerarm_'); n=nzv(co*(1 if co[0]*(1 if c=='l' else -1)>0 else -1)*.75+hb*.66); n=nzv(n-de*(n@de)); u=np.cross(de,n); p=a+de*L_*k+n*(.040+d); T=np.eye(4); T[:3,0],T[:3,1],T[:3,2],T[:3,3]=u,-n,de,p; O=[]
    for w,q,e,m in((l*1.22,h*1.16,.006,X.or_),(l,h,.011,X.jade)): b=boite('plaque',-w,w,-e,.012,-q,q,m,.004); b.data.transform(M(T.tolist())); O.append(lie(b,A['arm'],'lowerarm_'+c))
    return O
def chasseresse_j(X):
    """la chasseresse à la sarbacane : robe de coton brodée, écharpe du camp, carquois peint en bandoulière, plumes à la hanche et derrière l'oreille"""
    matieres_jungle(X); X.plume_b=etoffe('ouate',(.70,.67,.60),.6,ech=30); X.b_carq=tisse_('b_carq_j','jun-carquois',True); X.b_tun=tisse_('b_tun_j','jun-tunique'); A=corps_sam(X,.44,.30,'jun-chasseresse',sexe='female',tete=1.10); zc,dz,kz=A['mes']['zc'],A['dz'],A['kz']
    a_,d_,_=manche_(A); lb=float(np.linalg.norm(d_)); hors=lambda t,z,op='GREATER_THAN',x=.165:mth(t,'ADD',z,mth(t,'MULTIPLY',mth(t,op,mth(t,'ABSOLUTE',_sep(t).outputs[0]),x*A['kx']),9.)); X.haut_c=bande_m(coton_('haut_c'),lambda t:(lambda q:(q[0],hors(t,q[1],'LESS_THAN',.205)))(_axe(t,*manche_(A))),2.,-.062,'jun-degres',lb*.53); bande_m(X.haut_c,lambda t:(lambda q:(q[0],hors(t,q[1])))(_tour(t)),4.,.070,'jun-degres',1.262+dz); lisere_col(X.haut_c,(0,0,1.470+dz),(0,.10,-1),.017,(.012,.050,.330)); X.jupe_c=bande_m(coton_('jupe_c'),lambda t:_tour(t),5.,.075,'jun-degres',.592)
    O=[peau(A,'peau',lambda C,D:~((tors_(D)>.70)&(C[:,2]>1.02)&(C[:,2]<1.34+dz)&(np.abs(C[:,0])<.150)),X.chair)]; J=jupe_j(A,X,X.jupe_c,.590,d=.016,frange=.058,evase=.16); O+=J; H=haut_s(A,X,X.haut_c,-.48,d=.015,ouvre=False,col=(1.470,.10)); O+=H
    P=pan_brode(A,X,appui(J[:1]),.505,X.b_tun,.106,ec=.014,zh=zc-.010,evase=.16); O+=[P,frange_pan(A,P,.080,X.frange,pas=.0050)]
    Ta=Taille(H+J[:1]+[P],zc-.14,zc+.14); A['tronc_bas']=Ta; O+=obi(A,X,Ta,zc+.040,.092,X.bleu_j,ec=.022,tours=4)+noeud_obi(A,X,Ta,zc+.038,-74,X.bleu_j,(.15,.21),.023,.85,ec=.020); [O.extend(touffe_hanche(A,X,Ta,a,zc+.004,l_,n=n,graine=i,ec=.022)) for i,(a,n,l_) in enumerate(((-56,3,.30),(100,2,.20)))]
    O+=[bande(A,'bandouliere',(0,0,1.235+dz),(.88,0,.47),.036,X.cuir,.030,lambda C,D:(tors_(D)+D['clavicle_r']+D['upperarm_r']>.5)&(C[:,2]>zc+.045)&(C[:,2]<1.52+dz),epais=.008,lisse=2)]; O.append(pose_taille(A,carquois_j(X),Ta,52,zc-.045,.078,-9))
    B=appui(H+O[:1]); Co=collier_j(A,X,B,.082,.112,.068,.0070,.0112); O+=Co; O.append(pendentif(A,X,B,masque_j(X,.029,.032,.013,X.jade),sous_collier(Co,.032),.012)); O+=collier_j(A,X,B,.094,.120,.078,.0036,.0042,(X.or_,),pend=.075,dos=112)
    O+=[bande(A,'brassard',*avantbras(A,c,.52,.94),X.cuir,.0085,(lambda c:lambda C,D:D['lowerarm_'+c]+D['hand_'+c]>.5)(c),groupes=('body',),epais=.006) for c in 'lr']+[bande(A,'lien-r',avantbras(A,c,k,k)[0],avantbras(A,c,k,k)[1],.011,X.or_ if k>.9 else X.cuirn,.0135,(lambda c:lambda C,D:D['lowerarm_'+c]+D['hand_'+c]>.5)(c),groupes=('body',),epais=.005) for c in 'lr' for k in(.55,.91)]+[o for c in 'lr' for o in plaque_jade(A,X,c,.73,.019,.034,.004)]
    O+=jambiere_j(A,X,X.frange,.395,.345,frange=.100,lien=X.rouge_j)+lacees(A,X,.235); O+=visage(A,X)+cheveux_s(A,X)+bijoux(A,X)+[o for sx,gr in((1,4),) for o in plumet(A,X,(sx*138,330,1640),(sx*.95,.35,.55),(0,-1,.1),6,.20,ouvre=.60,w=.017,graine=gr,mats=(X.pl_r,X.pl_v,X.pl_r))]
    A['outils']={'lance':sarbacane_j(X),'dard':dard_j(X)}; A['O']=O; return A
