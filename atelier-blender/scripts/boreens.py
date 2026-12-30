# boreens.py : l'armée des Nordiques, d'après la planche des cinq tenues. Mailles, fourrures, laine du camp bordée d'entrelacs, cuir gravé, jambes bandées, givre sur les bottes.
# D'abord les matières et les pièces communes, puis chaque troupe à pied. Les entrelacs viennent de boreens_motifs.py, les cheveux de boreens_poils.py.
from soleil2 import *; from soleil import _devant,_joint,_poids; from tenues2 import _tour; from orques import fourrure_,pointe
import boreens_poils as BP
JAMBE=.514   # la hauteur du genou du guerrier : les autres corps s'y rapportent
FIN=bool(os.environ.get('PORTRAIT')); BLEU_N=(.0085,.041,.185) if FIN else (.011,.066,.330)   # le bleu du camp : une laine sombre de près, plus vive en jeu où l'on doit la reconnaître de loin
# ---- les matières
def image_(t,f,vec,repete=False,brut=False):
    i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(f'{BRO}/{f}.png',check_existing=True); i.extension='REPEAT' if repete else 'EXTEND'; i.interpolation='Cubic'; L(t,vec,i.inputs[0])
    if brut: i.image.colorspace_settings.name='Non-Color'
    return i.outputs[0]
def uv_(t,u,v): c=t.nodes.new('ShaderNodeCombineXYZ'); [L(t,x,c.inputs[k]) if not isinstance(x,(int,float)) else setattr(c.inputs[k],'default_value',x) for k,x in enumerate((u,v))]; return c.outputs[0]
def rgb_(t,s): n=t.nodes.new('ShaderNodeSeparateColor'); L(t,s,n.inputs[0]); return n.outputs
def bro_uv(t): a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='bro'; return a.outputs['Vector']
def mailles_n(nom='mailles',c=(.40,.41,.435),pas=None,manche=False):
    """la cotte de mailles : des rangs d'anneaux couchés tantôt à droite, tantôt à gauche, chacun pris dans ses voisins"""
    pas=pas or (.0185 if FIN else .036); m,t,p=nt(nom)
    if manche: s=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,bro_uv(t),s.inputs[0]); a,z=s.outputs[0],s.outputs[1]; u0=mth(t,'MULTIPLY',a,1/pas)
    else: a,z=_tour(t,-.01); u0=mth(t,'MULTIPLY',a,round(2*pi*.165/pas)/(2*pi))
    v0=mth(t,'MULTIPLY',z,1.55/pas); H=[]
    for k in(0,.5):
        v=mth(t,'ADD',v0,40.+k); r=mth(t,'FLOOR',v); y=mth(t,'SUBTRACT',mth(t,'FRACT',v),.5); pair=mth(t,'SUBTRACT',mth(t,'MULTIPLY',mth(t,'MODULO',r,2.),2.),1.); si=mth(t,'MULTIPLY',pair,1. if k==0 else -1.); u=mth(t,'ADD',mth(t,'ADD',u0,50.+k),mth(t,'MULTIPLY',mth(t,'MULTIPLY',y,si),.42)); x=mth(t,'SUBTRACT',mth(t,'FRACT',u),.5)
        d=mth(t,'SQRT',mth(t,'ADD',mth(t,'POWER',mth(t,'ABSOLUTE',mth(t,'DIVIDE',x,.36)),2.),mth(t,'POWER',mth(t,'ABSOLUTE',mth(t,'DIVIDE',y,.40)),2.))); h=mth(t,'SUBTRACT',1.,mth(t,'DIVIDE',mth(t,'ABSOLUTE',mth(t,'SUBTRACT',d,.92)),.40)); H.append(mth(t,'MULTIPLY',mth(t,'MAXIMUM',h,0.),1. if k==0 else .86))
    h=mth(t,'MAXIMUM',*H); q=lambda f:tuple(min(1,x*f) for x in c); k=ramp(t,h,[(.02,q(.05)),(.30,q(.34)),(.62,q(.95)),(.95,q(1.75))]); k=mixc(t,plage(t,bruitr(t,5,4),.40,.68,0,.55),k,(.10,.075,.055)); L(t,creuse(t,k,.05,.75,(.012,.012,.014)),p.inputs['Base Color']); p.inputs['Metallic'].default_value=.80; L(t,plage(t,bruitr(t,9,3),.3,.7,.52,.34),p.inputs['Roughness']); bosse(t,p,h,.85,pas*.42); return m
def grave_(nom,f,metal=1.,rug=.34,c=(1,1,1),prof=.0030,vieux=.6):
    """un métal ou un cuir gravé d'entrelacs : l'attribut « bro » dit la place dans le motif ; la crasse reste au fond"""
    m,t,p=nt(nom); v=bro_uv(t); k=mixc(t,1.,image_(t,f,v),c,'MULTIPLY'); r=rgb_(t,image_(t,f+'-rel',v,brut=True)); k=mixc(t,plage(t,bruitr(t,9,5,rug=.7),.45,.72,0,vieux*.6),k,tuple(x*.16 for x in c)); L(t,creuse(t,k,.03,.55,(.015,.014,.014)),p.inputs['Base Color']); p.inputs['Metallic'].default_value=metal; L(t,plage(t,r[0],.1,.9,rug*1.6,rug*.8),p.inputs['Roughness']); relief(t,p,(r[0],.9,prof),(bruitr(t,48,3),.25,.002)); return m
def feutre_(m,k=1.):
    """la grosse laine foulée, vue de près : la bouclette, les poils clairs qui dépassent, les creux du tissage (en jeu, on ne le verrait pas)"""
    if not FIN: return m
    t=m.node_tree; p=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED'); b=p.inputs['Base Color']; av=b.links[0].from_socket; g=mth(t,'ADD',mth(t,'MULTIPLY',bruitr(t,170,3,rug=.75),.62),mth(t,'MULTIPLY',bruitr(t,52,3,rug=.7),.38)); c=mixc(t,plage(t,g,.36,.50,.75*k,0),av,mixc(t,1.,av,(.34,.34,.38),'MULTIPLY')); c=mixc(t,plage(t,g,.56,.70,0,.55*k),c,mixc(t,1.,av,(2.3,2.1,1.9),'MULTIPLY')); L(t,c,b)
    n=t.nodes.new('ShaderNodeBump'); n.inputs['Strength'].default_value=.75*k; n.inputs['Distance'].default_value=.0022; L(t,g,n.inputs['Height']); i=p.inputs['Normal']
    if i.links: L(t,i.links[0].from_socket,n.inputs['Normal'])
    L(t,n.outputs[0],i); p.inputs['Sheen Weight'].default_value=.22; return m
def borde(m,z0,z1,n=3,f='nor-galon',centre=-.01):
    """tisse la bande d'entrelacs dans l'étoffe, entre deux hauteurs : elle tombe et plisse avec elle"""
    t=m.node_tree; p=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED'); a,z=_tour(t,centre); v=uv_(t,mth(t,'MULTIPLY',a,n/(2*pi)),mth(t,'DIVIDE',mth(t,'SUBTRACT',z,z0),z1-z0)); de=mth(t,'MULTIPLY',mth(t,'GREATER_THAN',z,z0),mth(t,'LESS_THAN',z,z1)); _brode(t,p,v,de,f); return m
def borde_uv(m,f='nor-galon'):
    """la même, posée par l'attribut « bro » : u le long du bord, v en travers (de 0 à 1 dans la bande)"""
    t=m.node_tree; p=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED'); v=bro_uv(t); s=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,v,s.inputs[0]); de=mth(t,'MULTIPLY',mth(t,'GREATER_THAN',s.outputs[1],0.),mth(t,'LESS_THAN',s.outputs[1],1.)); _brode(t,p,v,de,f); return m
def _brode(t,p,v,de,f):
    r=rgb_(t,image_(t,f+'-rel',v,True,True)); w=mth(t,'MULTIPLY',de,r[1]); b=p.inputs['Base Color']; av=b.links[0].from_socket; fil=mixc(t,1.,image_(t,f,v,True),(1.,.96,.90),'MULTIPLY'); L(t,mixc(t,w,av,creuse(t,fil,.03,.45,(.10,.06,.03))),b); n=t.nodes.new('ShaderNodeBump'); n.inputs['Strength'].default_value=.8; n.inputs['Distance'].default_value=.0030; L(t,mth(t,'MULTIPLY',de,r[0]),n.inputs['Height']); i=p.inputs['Normal']
    if i.links: L(t,i.links[0].from_socket,n.inputs['Normal'])
    L(t,n.outputs[0],i); return t
def givre_(m,z0=.02,z1=.17,k=.92,sur_=0.):
    """le givre : il prend au bas des bottes et sur ce qui regarde le ciel"""
    t=m.node_tree; p=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED'); b=p.inputs['Base Color']; av=b.links[0].from_socket; s=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,repos_(t),s.inputs[0]); g=t.nodes.new('ShaderNodeNewGeometry'); q=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,g.outputs['Normal'],q.inputs[0]); n=mth(t,'ADD',mth(t,'MULTIPLY',bruitr(t,30,5,rug=.75),.75),mth(t,'MULTIPLY',bruitr(t,140,3,rug=.7),.35)); bas=plage(t,s.outputs[2],z0,z1,.30,-.02); ciel=plage(t,q.outputs[2],-.2,.9,-.06,.17); w=plage(t,mth(t,'ADD',mth(t,'ADD',n,bas),mth(t,'ADD',ciel,sur_)),.70,.90,0,k); L(t,mixc(t,w,av,(.74,.79,.85)),b); r=p.inputs['Roughness']
    if r.links: L(t,mixc(t,w,r.links[0].from_socket,(.8,.8,.8)),r)
    return m
def planches_(nom='planches',r=.41):
    """le bois du bouclier : la peinture du camp s'écaille le long du fil, les deux croissants d'entrelacs par-dessus. Le haut du bouclier est vers +X"""
    m,t,p=nt(nom); s=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,repos_(t),s.inputs[0]); x,y=s.outputs[0],s.outputs[1]; fil=bruitr(t,34,5,(.10,1.,1.),.65); bo=ramp(t,fil,[(.30,(.060,.028,.012)),(.50,(.165,.080,.034)),(.72,(.30,.165,.075))]); c=BLEU_N; pe=ramp(t,bruitr(t,9,5,(.35,1,1),.65),[(.28,tuple(q*.42 for q in c)),(.52,c),(.76,tuple(min(1,q*1.6+.01) for q in c))])
    us=mth(t,'ADD',mth(t,'MULTIPLY',bruitr(t,13,6,(.16,1.,1.),.72),.72),mth(t,'MULTIPLY',fil,.28)); usee=plage(t,us,.525,.575,0,1); k=mixc(t,usee,pe,bo); v=uv_(t,mth(t,'SUBTRACT',.5,mth(t,'DIVIDE',y,2*r)),mth(t,'ADD',.5,mth(t,'DIVIDE',x,2*r))); rl=rgb_(t,image_(t,'nor-ecu-rel',v,brut=True)); w=mth(t,'MULTIPLY',rl[1],plage(t,us,.545,.590,1,.10)); k=mixc(t,w,k,mixc(t,1.,image_(t,'nor-ecu',v),(1.02,.98,.90),'MULTIPLY')); L(t,creuse(t,k,.03,.65,(.012,.010,.010)),p.inputs['Base Color']); L(t,plage(t,us,.45,.6,.52,.80),p.inputs['Roughness']); relief(t,p,(fil,.45,.0035),(usee,.35,-.0016),(rl[0],.35,.0016)); return m
FOURRURE=dict(gris=(.170,.160,.152),blanc=(.42,.405,.375),brun=(.095,.058,.034))
def toison_m(nom,c):
    """le poil d'hiver : du blanc au brun dans la même touffe, mat à la racine, soyeux à la pointe"""
    m,t,p=nt(nom); o=t.nodes.new('ShaderNodeAttribute'); o.attribute_name='teinte'; g=sum(c)/3; brun=(g*.62,g*.44,g*.30); L(t,mixc(t,plage(t,bruitr(t,6,3),.40,.66,0,.55),ramp(t,o.outputs['Fac'],[(0,tuple(x*.30 for x in c)),(.30,tuple(x*.75 for x in c)),(.62,tuple(x*1.45 for x in c)),(1,tuple(min(.8,x*2.6) for x in c))]),ramp(t,o.outputs['Fac'],[(0,tuple(x*.5 for x in brun)),(.5,brun),(1,tuple(x*2.4 for x in brun))])),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.55; return m
def matieres_boreens(X):
    matieres_soleil2(X); matieres_armes(X); q=lambda c,k:tuple(x*k for x in c)
    X.chair=chair('chair_n',(.46,.245,.160)); X.mailles=mailles_n(); X.mailles_m=mailles_n('mailles_m',manche=True); X.fer=metal_('fer_n',(.36,.37,.39),.36,.45,patine=(.070,.058,.050),martele=.40,vieux=1.1); X.ferg=metal_('ferg_n',(.150,.155,.165),.38,.50,patine=(.05,.042,.038),martele=.45,vieux=1.2); X.acier=metal_('acier_n',(.56,.58,.61),.27,.30,patine=(.12,.11,.105),martele=.16,vieux=.7); X.fil=metal_('fil_n',(.80,.82,.86),.20,.12,martele=.05,vieux=.2)
    X.cuir=cuir_('cuir_n',(.098,.045,.021),.50,.6); X.cuirn=cuir_('cuirn_n',(.062,.031,.017),.52,.5); X.cuirb=X.cuir; X.lien=cuir_('lien',(.125,.064,.032),.6,.5); X.botte=givre_(cuir_('botte_n',(.115,.062,.032),.6,.55),.0,.12,.70,-.150); X.semelle=givre_(cuir_('semelle_n',(.045,.028,.018),.8),.0,.05,.7,-.10); X.bande_=etoffe('bande_n',(.115,.072,.044),1.1,ombre=(.35,.33,.32),sale=(.20,(.055,.040,.030)),ech=12,rug=.92); X.braies=feutre_(etoffe('braies_n',(.105,.078,.056),1.1,ombre=(.38,.36,.36),ech=9)); X.lin2=etoffe('lin_n',(.42,.375,.30),1.05,ombre=(.42,.40,.40),ech=9)
    X.laine=feutre_(etoffe('laine_n',BLEU_N,1.25,ombre=(.28,.30,.42),ech=9,rug=.95)); X.laine_b=feutre_(etoffe('laine_b',BLEU_N,1.25,ombre=(.28,.30,.42),ech=9,rug=.95)); X.gris_l=feutre_(etoffe('gris_l',(.115,.110,.112),1.05,ombre=(.35,.35,.40),ech=9,rug=.95))
    for k,c in FOURRURE.items(): setattr(X,'p_'+k,toison_m('poil_'+k,c)); setattr(X,'f_'+k,etoffe('fondpoil_'+k,q(c,.85),.6,.95,ombre=(.55,.53,.50),ech=22)); getattr(X,'f_'+k).name='fondpoil'
    X.g_disque=grave_('g_disque','nor-disque',1.,.30); X.g_hache=grave_('g_hache','nor-hache',1.,.30); X.g_bras=grave_('g_bras','nor-brassard',0.,.50,prof=.0034); X.planches=planches_(); X.or_=X.acier; X.cornen=cuir_('corne_n',(.36,.27,.17),.40,.45); X.manche_h=bois_('manche_h',(.115,.058,.028),.55,.6)
    X.equipe=[X.laine,X.laine_b,X.planches,X.bleu]; return X
# ---- la fourrure : des touffes, pas des piquants. Les poils d'une même touffe se rejoignent vers la pointe ; dessous, le duvet clair, dessus, les longs poils foncés au bout
def toison(A,o,n,mat,long=.07,r=.0024,brins=26,sens=(0,0,-1),leve=.30,graine=3,zone=None,touffe=.016,gravite=.9,serre=.75):
    """n touffes sur le vêtement o ; de près chacune a ses vingt-six poils, en jeu quatre gros"""
    if not FIN: brins,r,n=4,r*2.6,int(n*.8)
    me=o.data; Q=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',Q); Q=Q.reshape(-1,3).astype(float); T_=[];
    for p in me.polygons:
        v=tuple(p.vertices); T_+=[(v[0],v[i],v[i+1]) for i in range(1,len(v)-1)]
    T_=np.array(T_); a,b,c=Q[T_[:,0]],Q[T_[:,1]],Q[T_[:,2]]; nn=np.cross(b-a,c-a); S_=np.linalg.norm(nn,axis=1); nn/=np.maximum(S_[:,None],1e-12); k=np.ones(len(T_),bool) if zone is None else zone((a+b+c)/3); S_=S_*k; R=np.random.default_rng(graine); cu=np.cumsum(S_)/S_.sum(); ix=np.minimum(np.searchsorted(cu,(np.arange(n)+R.uniform(0,1,n))/n),len(T_)-1); ix=R.permutation(ix); w=R.dirichlet((1,1,1),n); p0=(Q[T_[ix]]*w[:,:,None]).sum(1); N_=nn[ix]
    pro=T_[ix,w.argmax(1)]; un=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9); s0=np.array(sens,float); s1=s0-N_*(N_@s0)[:,None]; d0=un(N_*leve+un(s1)*(1-leve)+R.normal(0,.13,(n,3))); u=un(np.cross(N_,un(s1)+1e-6)); v_=np.cross(N_,u); lt=long*R.uniform(.70,1.25,n)
    e=R.normal(0,touffe*.5,(n,brins,2)); base=p0[:,None]+u[:,None]*e[...,:1]+v_[:,None]*e[...,1:]; ll=lt[:,None]*R.uniform(.62,1.08,(n,brins)); cour=R.normal(0,.10,(n,1,3))+R.normal(0,.035,(n,brins,3)); K,M_=(3,6); C=[]; q=base.copy(); d=np.repeat(d0[:,None],brins,1)+R.normal(0,.07,(n,brins,3)); d=un(d); axe=p0[:,None]+0*q; da=d0[:,None]+0*d
    for i in range(M_):
        t=i/(M_-1); C.append(q+(axe-q)*(serre*t**1.4)); g=np.array([0,0,-gravite*.16]); d=un(d+g+cour*.5); da=un(da+g+cour[:,:1]*0+R.normal(0,.0,(1,1,3))); q=q+d*(ll/(M_-1))[...,None]; axe=axe+da*(ll/(M_-1))[...,None]
    C=np.stack(C,2).reshape(-1,M_,3); m=len(C); T=np.empty_like(C); T[:,1:-1]=C[:,2:]-C[:,:-2]; T[:,0]=C[:,1]-C[:,0]; T[:,-1]=C[:,-1]-C[:,-2]; T=un(T); U=un(np.cross(T,np.array([.3,.2,1.]))); W=np.cross(T,U); s=np.linspace(0,1,M_); rr=r*(1-s**2.4*.92)*R.uniform(.8,1.2,(m,1)); V_=np.stack([C+(U*cos(2*pi*j/K)+W*sin(2*pi*j/K))*rr[...,None] for j in range(K)],2)
    clair=np.repeat(R.uniform(0,1,n),brins)[:,None]*.45+R.uniform(0,.35,(m,1)); te=np.clip(np.repeat((clair+.30-.55*s**2.2)[:,:,None],K,2),0,1); i0=(np.arange(m)*M_*K)[:,None,None]; ii=np.arange(M_-1)[None,:,None]*K; j=np.arange(K)[None,None,:]; F=np.stack([i0+ii+j,i0+ii+(j+1)%K,i0+ii+K+(j+1)%K,i0+ii+K+j],-1).reshape(-1,4)
    me2=bpy.data.meshes.new('poils'); vv=V_.reshape(-1,3).astype('f4'); me2.vertices.add(len(vv)); me2.vertices.foreach_set('co',vv.ravel()); me2.loops.add(len(F)*4); me2.loops.foreach_set('vertex_index',F.ravel().astype('i4')); me2.polygons.add(len(F)); me2.polygons.foreach_set('loop_start',np.arange(0,len(F)*4,4,dtype='i4')); me2.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); me2.update(); me2.validate(); at=me2.attributes.new('teinte','FLOAT','POINT'); at.data.foreach_set('value',te.astype('f4').ravel()); me2.materials.append(mat)
    ob=bpy.data.objects.new('poils',me2); bpy.context.scene.collection.objects.link(ob); lie(ob,A['arm'],'spine_03'); ob.vertex_groups.clear(); pas=brins*M_*K; B_={}
    for i,x in enumerate(pro):
        for g in me.vertices[int(x)].groups:
            if g.weight>.02: B_.setdefault(o.vertex_groups[g.group].name,{}).setdefault(round(g.weight,2),[]).extend(range(i*pas,(i+1)*pas))
    for b,d in B_.items():
        vg=ob.vertex_groups.new(name=b); [vg.add(l,w_,'REPLACE') for w_,l in d.items()]
    return ob
# ---- le corps
def corps_nor(X,muscle=.95,poids=.50,ref='nor-guerrier',sexe='male',tete=1.12,nue=False,**k):
    A=anatomie(muscle,poids,.72,sexe=sexe,**k); grossir(A,'head',tete); [grossir(A,'hand_'+c,1.20) for c in 'lr']; A['tete']=tete
    if visages.ACTIF: visages.prend(A,ref); A['vis']['nue']=nue; X.chair=visages.peau_ref(X.chair,A,nue)
    squelette(A); B=A['B']; A['mes']=dict(ep=B['upperarm_l'][0][2],zc=float(B['spine_01'][0][2])+.030,po=float(B['spine_03'][0][2])); A['dz']=float(B['upperarm_l'][0][2])-1.401; A['kx']=.55+.45*float(B['upperarm_l'][0][0])/.204; A['kz']=float(B['calf_l'][0][2])/JAMBE; return A
# ---- les pièces
def poser(o,T_): o.data.transform(T_); return o
def braies_n(A,X,mat=None,bas=.445,haut=None):
    """des braies de laine, bouffantes, serrées sous le genou"""
    bas=bas*A['kz']; k_=A['kz']; haut=(haut or 1.02)*k_; return [peau(A,'braies',lambda C,D:(jambe_(D)+D['pelvis']>.5)&(C[:,2]<haut)&(C[:,2]>bas-.10),mat or X.braies,lambda Q:.012+.024*st(Q[:,2],bas+.02,bas+.10)*(1-st(Q[:,2],.62*k_,.92*k_))+plis(Q,14,.012,(1,1,.55),3.),1,0,[((0,0,bas),(0,0,1))],groupes=('helper-tights',))]
def molletieres(A,X,poil='gris',haut=.440,n=1000,bandes=True):
    """les mollets bandés de laine, les lanières croisées, le revers de fourrure au genou, les bottines givrées"""
    haut=haut*A['kz']; q=lambda C,D:pied_(C,D)&(C[:,2]>.09)&(C[:,2]<haut+.12); O=[peau(A,'mollet',q,X.bande_,.010,1,.004,[((0,0,.12),(0,0,1)),((0,0,haut),(0,0,-1))],groupes=('helper-tights',))]
    if bandes: O+=[bande(A,'bandelette',(0,-.01,z),(.0,s*k,1),.056,X.bande_,d,q,epais=.007,lisse=1) for z,s,k,d in zip(np.linspace(.165,haut-.030,7),(1,-1,1,-1,1,-1,1),(.22,.30,.18,.28,.24,.30,.16),(.019,.024,.018,.025,.019,.024,.018))]
    O+=[bande(A,'lacet',(s_*.125,-.01,z),(0,s*.66,1),.0135,X.lien,.0325,(lambda s_:lambda C,D:q(C,D)&(C[:,0]*s_>0))(s_),epais=.008) for z in np.linspace(.185,haut-.060,4) for s in(1,-1) for s_ in(1,-1)]
    if not n: return O+bottines(A,X)
    r=peau(A,'guetre',lambda C,D:pied_(C,D)&(C[:,2]>haut-.12)&(C[:,2]<haut+.16),getattr(X,'f_'+poil),.030,1,.0,[((0,0,haut-.040),(0,0,1)),((0,0,haut+.026),(0,0,-1))],groupes=('helper-tights',)); O+=[r,toison(A,r,n,getattr(X,'p_'+poil),.056,.0021,20,leve=.42,touffe=.012),bande(A,'sangle-g',(0,0,haut+.022),(0,.06,1),.030,X.cuir,.040,lambda C,D:pied_(C,D)&(C[:,2]>haut-.14),epais=.010),bande(A,'lacet',(0,0,haut+.040),(0,-.10,1),.012,X.lien,.046,lambda C,D:pied_(C,D)&(C[:,2]>haut-.14),epais=.007)]
    return O+bottines(A,X)
def bottines(A,X):
    """des bottines de cuir gras, cousues sur le dessus, blanches de givre"""
    O=[peau(A,'bottes',lambda C,D:pied_(C,D)&(C[:,2]<.30),X.botte,lambda Q:.016+.010*st(Q[:,2],.10,.17)+plis(Q,24,.008,(1,1,1.6)),1,.006,[((0,0,.180),(0,0,-1))],forme=sol_,groupes=('helper-tights',)),bande(A,'semelle',(0,0,.010),(0,0,1),.038,X.semelle,.025,lambda C,D:C[:,2]<.10,epais=.0,forme=sol_)]
    return O+[bande(A,'bride',(0,y,z),n,.024,X.botte,.0245,lambda C,D:C[:,2]<.30,epais=.007) for y,z,n in((-.060,.070,(0,.75,.66)),(-.02,.130,(0,.25,1)))]
def tunique_n(A,X,mat=None,bas=.575,manches=.40,d=.020,haut_=True,evase=.12,amp=.040):
    """la tunique de laine : les manches longues, la jupe ample dont le bord est tissé d'entrelacs (borde)"""
    zc=A['mes']['zc']; mat=mat or X.laine_b; O=[peau(A,'jupe',lambda C,D:C[:,2]>.36,mat,d,1,.007,[((0,0,bas),(0,0,1)),((0,0,zc+.02),(0,0,-1))],lisse=3,forme=jupe_(zc,amp,evase,9),groupes=('helper-skirt',))]
    if manches: co={c:avantbras(A,c,manches,manches) for c in 'lr'}; O.append(peau(A,'manches',lambda C,D:(D['upperarm_l']+D['upperarm_r']+D['lowerarm_l']+D['lowerarm_r']+D['clavicle_l']+D['clavicle_r']+D['spine_03']>.5)&(C[:,2]>1.02+A['dz']),X.laine,lambda Q:.012+.012*st(np.abs(Q[:,0]),.20,.33)+plis(Q,17,.012,(1,1,.5)),1,.006,[(co[c][0],-co[c][1],(lambda s:lambda q:q.x*s>.24)(1 if c=='l' else -1)) for c in 'lr']+[((0,0,1.50+A['dz']),(0,-.35,-1))],groupes=('helper-tights',)))
    return O
def haubert(A,X,bas=.690,manche=.62,d=.024,fente=.86):
    """la cotte de mailles : le buste, les manches courtes, la jupe fendue devant"""
    zc=A['mes']['zc']; B=A['B']; O=[peau(A,'cotte',lambda C,D:(tors_(D)>.45)&(C[:,2]>.96+A['dz']),X.mailles,lambda Q:d+plis(Q,15,.006,(1,1,.6)),1,.007,[((k*.180*A['kx'],0,1.35+A['dz']),(-k,0,.14)) for k in(1,-1)]+[((0,0,1.500+A['dz']),(0,-.42,-1)),((0,0,zc-.02),(0,0,1))],lisse=2,groupes=('helper-tights',))]
    z_=lambda s:lambda q:(q.y<0)and(0<=q.x*s<.09)and(q.z<fente); F=[((0,0,fente),(s,0,.16),z_(s)) for s in(1,-1)]
    O.append(peau(A,'faude',lambda C,D:C[:,2]>.45,X.mailles,d+.016,1,.008,[((0,0,bas),(0,0,1)),((0,0,zc+.03),(0,0,-1))]+F,lisse=2,forme=jupe_(zc,.022,.12,7),groupes=('helper-skirt',)))
    for c in 'lr':
        a,b=np.array(B['upperarm_'+c][0]),np.array(B['upperarm_'+c][1]); l=np.linalg.norm(b-a); e=(b-a)/l; g=(lambda c:lambda C,D:D['upperarm_'+c]+D['clavicle_'+c]>.35)(c); h=nzv(P3(0,0,1)-e*e[2]); k_=np.cross(e,h); o=bande(A,'spalliere',a+e*l*(manche-.36)/2,e,l*(manche+.36),X.mailles_m,lambda Q,a=a,e=e,l=l:d+.004+.020*st((Q-a)@e,0,l*.6),g,groupes=('helper-tights',),epais=.009,lisse=3); Q=np.array([v.co for v in o.data.vertices])-a; bro_(o,np.stack([np.arctan2(Q@k_,Q@h)*.068,-(Q@e)],1)); O.append(o)
    return O
def col_n(A,X,poil='gris',n=3000,l=.082,larg=.300,bas=1.405,dos=1.330,ouvre=.060,d=.034):
    """la fourrure jetée sur les épaules, ouverte devant"""
    dz=A['dz']; larg*=A['kx']; bas+=dz; dos+=dz; ouvre*=A['kx']
    f=lambda C,D:(tors_(D)+D['upperarm_l']+D['upperarm_r']>.4)&(C[:,2]>1.18+dz)&(D['head']<.2)&~((C[:,1]<.02)&(np.abs(C[:,0])<ouvre))
    c=peau(A,'col',f,getattr(X,'f_'+poil),lambda Q:d+.012*st(np.abs(Q[:,0]),.10,.20)+plis(Q,17,.014,(1,1,1),7.),1,.010,[((0,0,bas),(0,-.30,1),lambda q:q.y<.02),((0,0,dos),(0,.25,1),lambda q:q.y>=.02),((0,0,1.515+dz),(0,-.55,-1))]+[((k*larg,0,1.40+dz),(-k,0,.42)) for k in(1,-1)],lisse=3,groupes=('helper-tights',)); return [c,toison(A,c,n,getattr(X,'p_'+poil),l,.0024,26,(0,-.12,-1),.42)]
def fibule(A,X,p,n=(0,-1,.15),r=.042,os_='spine_03'):
    """un disque de fer gravé d'une croix d'entrelacs"""
    m=28; G=[[(cos(a)*r*k,sin(a)*r*k,z) for a in np.linspace(0,2*pi,m+1)[:-1]] for k,z in((1.0,-.004),(1.03,.002),(.98,.0065),(.5,.0085),(.02,.0095))]; o=grille('fibule',G,X.g_disque); o=maille(o) if o.type!='MESH' else o; bro_(o,[(.5+.5*v.co.x/(r*1.03),.5+.5*v.co.y/(r*1.03)) for v in o.data.vertices]); R=V((0,0,1)).rotation_difference(V(n)).to_matrix().to_4x4(); return lie(poser(o,M.Translation(V(p))@R),A['arm'],os_)
def ceinture_n(A,X,B,d=.052,larg=.078,disque=.044,double_=True,angles=(-118,-64),long_=.24):
    """le ceinturon de cuir au disque gravé, le second passé de travers, les langues de cuir qui pendent"""
    zc=A['mes']['zc']; gd=lambda C,D:(C[:,2]>zc-.16)&(C[:,2]<zc+.16)&(np.abs(C[:,0])<.30); O=[bande(A,'ceinture',(0,0,zc+.018),(0,.06,1),larg,X.cuir,d,gd,epais=.012,lisse=1)]+[bande(A,'jonc',(0,0,zc+.018+z),(0,.06,1),.010,X.cuirn,d+.005,gd,epais=.008,lisse=1) for z in(-larg*.44,larg*.44)]
    O+=clous_(A,X,O[0],26,(.24,.76))
    if double_: c2=bande(A,'ceinture2',(0,0,zc-.026),(-.13,.05,1),.038,X.cuirn,d+.012,gd,epais=.010,lisse=1); O+=[c2]+clous_(A,X,c2,22,(.5,),.0065)
    y=_devant(O[0],zc+.014)
    if disque: O.append(fibule(A,X,(0,y-.012,zc+.016),(0,-1,0),disque,'pelvis'))
    if angles: O+=lambrequins(A,X,B+appui(O[:1]),angles,zh=zc-.010,long_=long_,dem=.020,mat=X.cuir,bord=X.cuirn,ec=.010)
    return O
def besace_n(A,X,x=-.215,y=.02,z=-.105,k=1.):
    zc=A['mes']['zc']; s=_joint('besace',[boite('sac',-.036,.036,-.066,.066,-.070,.052,X.cuir,.020),boite('rabat',-.044,.044,-.071,.071,-.010,.060,X.cuirn,.018),boule_('bouton',(-.047 if x<0 else .047,0,.004),.012,X.fer,(.6,1,1),2),tube('attache',[(0,0,.05),(0,0,.13)],.010,X.cuirn,res=2)]); return [lie(poser(s,M.Translation((x,y,zc+z))@M.Scale(k,4)),A['arm'],'pelvis')]
def brassards_n(A,X,k0=.30,k1=.93,poil='gris',n=420):
    """les canons d'avant-bras en cuir gravé, lacés, et leur revers de fourrure au coude"""
    O=[]
    for c in 'lr':
        g=bras_av(c); p,e,l=avantbras(A,c,k0,k1); s=1 if c=='l' else -1; de=nzv(P3(s,-.35,.35)-e*(P3(s,-.35,.35)@e)); k_=np.cross(e,de); f=lambda Q,p=p,e=e,l=l:.013+.007*st(-((Q-p)@e),0,l*.5); o=bande(A,'brassard',p,e,l,X.g_bras,f,g,groupes=('body',),epais=.007); Q=np.array([v.co for v in o.data.vertices])-p; bro_(o,np.stack([.5+np.arctan2(Q@k_,Q@de)/2.5,.5-(Q@e)/l],1)); O.append(o); O+=[bande(A,'filet',p+e*l*k,e,.016,X.cuirn,lambda Q,f=f:f(Q)+.005,g,groupes=('body',),epais=.006) for k in(-.46,.0,.46)]
        if poil: p,e,l=avantbras(A,c,k0-.16,k0+.02); r=bande(A,'manchon',p,e,l,getattr(X,'f_'+poil),.024,(lambda c:lambda C,D:D['lowerarm_'+c]+D['upperarm_'+c]>.5)(c),groupes=('body',),epais=.0); O+=[r,toison(A,r,n,getattr(X,'p_'+poil),.040,.0019,18,tuple(e),.45,touffe=.011,gravite=.5)]
    return O
def clous_(A,X,o,n=20,z=(.5,),r=.0055,mat=None,devant=True):
    """des clous de fer le long d'une sangle déjà posée : n par tour, aux hauteurs z (0 en bas, 1 en haut)"""
    bv=appui([o])[0]; Q=np.array([v.co for v in o.data.vertices]); c=(Q.min(0)+Q.max(0))/2; O=[]; h=Q[:,2].max()
    for i in range(n):
        a=2*pi*(i+.5)/n; d=np.array([sin(a),-cos(a),0]); 
        if devant and d[1]>.35: continue
        an=np.arctan2(Q[:,0]-c[0],-(Q[:,1]-c[1])); k=np.abs((an-a+pi)%(2*pi)-pi)<.14
        if not k.any(): continue
        lo,hi=Q[k,2].min(),Q[k,2].max()
        for q in z:
            zz=lo+(hi-lo)*q; f=bv.ray_cast(V((c[0]+d[0]*.8,c[1]+d[1]*.8,zz)),V(tuple(-d)))
            if f[0] is not None: O.append(coud_(A,o,boule_('clou',tuple(f[0]),r,mat or X.acier,(1,1,1),2)))
    return O
def coud_(A,o,q):
    """la petite pièce q suit le point le plus proche du vêtement o"""
    Q=np.array([v.co for v in o.data.vertices]); c=np.array([v.co for v in q.data.vertices]).mean(0); v=o.data.vertices[int(((Q-c)**2).sum(1).argmin())]; G={o.vertex_groups[g.group].name:g.weight for g in v.groups if g.weight>.02}; b=max(G,key=G.get); lie(q,A['arm'],b); q.vertex_groups.clear(); n=list(range(len(q.data.vertices))); [q.vertex_groups.new(name=k).add(n,w,'REPLACE') for k,w in G.items()]; return q
def baudrier_n(A,X,d=.034):
    o=bande(A,'bandouliere',(0,0,1.250+A['dz']),SANGLE,.044,X.cuir,d,lambda C,D:(tors_(D)>.5)&(C[:,2]>.99+A['dz'])&(C[:,2]<1.52+A['dz']),epais=.009,lisse=2); return [o]+[bande(A,'filet',tuple(np.array((0,0,1.250+A['dz']))+np.array(nzv(P3(*SANGLE)))*k),SANGLE,.006,X.cuirn,d+.006,lambda C,D:(tors_(D)>.5)&(C[:,2]>.99+A['dz'])&(C[:,2]<1.52+A['dz']),epais=.004,lisse=2) for k in(-.017,.017)]
# ---- les armes
def hache_n(X,l=.66,k=1.):
    """la hache barbue : le manche ligaturé, la joue gravée, le fil qui s'ouvre ; le tranchant vers +X"""
    z=l-.105; c=[(.012,z+.046),(.052,z+.054),(.098,z+.082),(.140,z+.128),(.165,z+.158),(.180,z+.088),(.186,z+.010),(.180,z-.072),(.162,z-.150),(.128,z-.104),(.090,z-.066),(.050,z-.048),(.012,z-.044)]; f=[(.128,z+.122),(.168,z+.166),(.192,z+.090),(.199,z+.010),(.192,z-.076),(.166,z-.160),(.128,z-.112),(.150,z-.060),(.158,z+.010),(.150,z+.080)]; O=[lame('fer',c,.024,X.fer,.40),lame('fil',f,.0075,X.fil,.12)]
    g=[(.026,z+.034),(.060,z+.040),(.100,z+.064),(.134,z+.100),(.146,z+.060),(.150,z+.010),(.146,z-.052),(.130,z-.090),(.096,z-.052),(.060,z-.034),(.026,z-.030)]
    for s in(-1,1): e=lambda x:.0128-(.0128-.0062)*((x-.012)/.174)**1.5; o=objet('joue',[(x,s*(e(x)+.0012),q) for x,q in g],[tuple(range(len(g)))[::-s]],X.g_hache,False); bro_(o,[((v.co.x-.018)/.150,.5+(v.co.z-z-.004)/.235) for v in o.data.vertices]); O.append(o)
    O+=[boite('douille',-.030,.030,-.021,.021,z-.052,z+.052,X.fer,.008),boite('talon',-.052,-.024,-.017,.017,z-.026,z+.026,X.fer,.007),tube('manche',[(0,0,q) for q in np.linspace(-.13,l+.010,9)],lambda u:.0150*(1.10-.14*u)+.0010*sin(u*5),X.manche_h,res=3),tube('poignee',[(0,0,q) for q in np.linspace(-.080,.080,24)],lambda u:.0186+.0009*sin(u*75),X.cuirn,res=2),revolution('virole',[(.014,z-.112),(.0215,z-.108),(.0215,z-.082),(.014,z-.078)],X.acier,16),revolution('pommeau',[(.001,-.146),(.019,-.142),(.022,-.128),(.015,-.114)],X.acier,16)]; o=_joint('epee',O)
    if k!=1.: o.data.transform(M.Scale(k,4))
    return o
def bouclier_n(X,r=.41):
    """le rond de planches peintes, cerclé de fer clouté, l'umbo, la traverse ferrée ; normale +Z, haut +X"""
    O=[]; n=9; R=random.Random(4); b=lambda x,y:.030*(1-(x*x+y*y)/r**2)
    for i in range(n):
        y0,y1=-r+2*r*i/n+.0016,-r+2*r*(i+1)/n-.0016; h=R.uniform(-.0016,.0016); f=lambda y:max(r*r*.985-y*y,0)**.5; g=[[(-f(y)+2*f(y)*t,y,b(-f(y)+2*f(y)*t,y)+.012+h) for t in np.linspace(0,1,13)] for y in np.linspace(y0,y1,4)]; o=grille('planche',g,X.planches,False); e=o.modifiers.new('e','SOLIDIFY'); e.thickness=.016; e.offset=-1; O.append(maille(o))
    O+=[revolution('cercle',[(r*.925,.013),(r*.935,.024),(r*1.00,.021),(r*1.022,.010),(r*1.022,-.012),(r*.99,-.018),(r*.94,-.012)],X.fer,72)]+[boule_('clou',(r*.968*cos(a),r*.968*sin(a),.022),.0088,X.acier,(1,1,.75),2) for a in np.linspace(0,2*pi,25)[:-1]]
    t=[[(s,y,b(0,y)+.0165+.0045*(abs(s)<.030)) for s in(-.036,-.034,.034,.036)] for y in np.linspace(-r*.93,r*.93,19)]; o=grille('traverse',t,X.cuirn,False); e=o.modifiers.new('e','SOLIDIFY'); e.thickness=.006; O.append(maille(o)); O+=[boule_('clou',(s,y,b(0,y)+.022),.0072,X.acier,(1,1,.7),2) for y in np.linspace(-r*.86,r*.86,9) if abs(y)>.12 for s in(-.024,.024)]
    O+=[revolution('umbo',[(.112,.040),(.113,.047),(.090,.050),(.082,.058),(.074,.082),(.054,.103),(.028,.114),(.001,.117)],X.acier,40)]+[boule_('clou',(.101*cos(a),.101*sin(a),.049),.0072,X.fer,(1,1,.7),1) for a in np.linspace(0,2*pi,9)[:-1]]
    O+=[tube('poignee',[(-.085,0,.006),(-.070,0,-.058),(.070,0,-.058),(.085,0,.006)],.014,X.cuirn,res=2),tube('enarme',[(-.060,.150,.006),(-.055,.150,-.075),(0,.150,-.100),(.055,.150,-.075),(.060,.150,.006)],.016,X.cuirn,res=2)]; return _joint('bouclier',O)
# ---- le guerrier : cotte de mailles, col de loup gris, hache barbue et rond de planches
def guerrier_nor(X):
    matieres_boreens(X); borde(X.laine_b,.590,.672,3); A=corps_nor(X,.96,.55,'nor-guerrier'); zc=A['mes']['zc']; O=peau_s(A,X,True)+braies_n(A,X)+molletieres(A,X); T=tunique_n(A,X); H=haubert(A,X); O+=T+H; B=appui([T[0],H[1]]); O+=baudrier_n(A,X)+ceinture_n(A,X,B)+besace_n(A,X)+brassards_n(A,X); c=col_n(A,X); O+=c; bv=appui(c[:1]); y=devant_(bv,.105,1.425,-.13)
    O.append(fibule(A,X,(.098,y-.058,1.412),(.22,-1,.22),.045)); O+=visage(A,X)+BP.chevelure(A,X); A['outils']={'epee':hache_n(X),'bouclier':bouclier_n(X)}; A['O']=O; return A
