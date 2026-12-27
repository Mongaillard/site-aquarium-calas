# mages.py : le peuple des mages. Longues robes violettes, manteaux du camp, étoiles brodées d'or, chapeaux et capuches, bâtons à cristal.
from pretresse import *; from tenues import _joint; from pretresse import _plus_proches; from troupes_ligues import _devant
from math import sin,cos,pi
import visages
def cristal_(nom='cristal',c=(.035,.30,.95),force=1.05):
    """un cristal qui luit : cœur clair, arêtes profondes"""
    m,t,p=nt(nom); n=bruitr(t,18,3); f=t.nodes.new('ShaderNodeLayerWeight'); f.inputs[0].default_value=.45; k=ramp(t,f.outputs['Facing'],[(.05,tuple(min(1,x*1.1+.22) for x in c)),(.45,c),(.95,tuple(x*.35 for x in c))]); k=mixc(t,plage(t,n,.45,.7,0,.45),k,tuple(min(1,x*.8+.18) for x in c)); L(t,k,p.inputs['Base Color']); L(t,k,p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=force; p.inputs['Roughness'].default_value=.10; p.inputs['Coat Weight'].default_value=.6; return m
def matieres_mages(X):
    matieres_deux(X); X.turquoise_=m_uni('turq',(.030,.40,.52),.18,0,.12); X.perle=m_uni('perle',(.82,.79,.72),.18,0,.08); X.cristal=cristal_(); X.violet=etoffe('violet',(.120,.030,.200),1.,ombre=(.45,.35,.55),sale=(.09,(.16,.10,.14)),ech=8,etire=(1,1,.16)); X.prune=etoffe('prune',(.062,.016,.105),1.,ombre=(.4,.35,.5),ech=9); X.ivoirine=etoffe('ivoirine',(.74,.69,.60),.9,ombre=(.55,.50,.60),sale=(.10,(.45,.38,.28)),ech=9,etire=(1,1,.16)); X.manteau=etoffe('manteau',BLEU,1.,ombre=(.30,.32,.44),ech=8); X.galon2=etoffe('galon2',BLEU,.5,ombre=(.3,.32,.42),ech=14)
    X.blanc=poil_('blanc',(.42,.40,.37)); X.gris=poil_('gris',(.20,.185,.17)); X.boisclair=bois_('boisclair',(.36,.215,.105),.5,.45); X.equipe=[X.bleu,X.manteau,X.galon2,X.cristal]; return X
def etoile_(p,n,r,mat,branches=5,ep=.005,haut=(0,0,1)):
    """une étoile brodée : au point p, tournée vers n"""
    p,n=P3(*p),np.array(n,float); n/=np.linalg.norm(n); u=np.cross(haut,n); u/=max(np.linalg.norm(u),1e-6); v=np.cross(n,u); c=[]
    for i in range(branches*2): a=pi/2+pi*i/branches; q=r*(1 if i%2==0 else .42); c.append(p+u*q*cos(a)+v*q*sin(a))
    k=len(c); return objet('etoile',[tuple(p+n*ep*2.0)]+[tuple(x+n*ep*.3) for x in c],[(0,1+i,1+(i+1)%k) for i in range(k)],mat,False)
def brode(A,o,pts,r,mat,branches=5,vers=(0,1,0)):
    """des étoiles d'or posées sur un vêtement cousu, chacune suit l'étoffe"""
    me=o.data; Q=np.array([v.co for v in me.vertices]); from scipy.spatial import cKDTree; T=cKDTree(Q); bv=arbre(o); O=[]
    for i,(x,z,k) in enumerate(pts):
        s=np.array(vers,float); org=np.array([x,0,z])-s*1.2; h=bv.ray_cast(V(org),V(s))
        if not h[0]: continue
        n=np.array(h[1]); n=n if n@s<0 else -n; e=etoile_(np.array(h[0])+n*.007,n,r*k,mat,branches); j=T.query(np.array(h[0]))[1]; w={o.vertex_groups[g.group].name:g.weight for g in me.vertices[j].groups}; at=e.data.attributes.new('repos','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',np.array([v.co for v in e.data.vertices],dtype='f4').ravel())
        for b,x_ in w.items(): e.vertex_groups.new(name=b).add(range(len(e.data.vertices)),x_,'REPLACE')
        m=e.modifiers.new('os','ARMATURE'); m.object=A['arm']; m.use_deform_preserve_volume=True; O.append(e)
    return O
def manches_larges(A,X,mat,bord,k0=-.55,evase=.088,n=14,m=28,doublure=None):
    """de longues manches qui s'ouvrent au poignet et pendent sous l'avant-bras"""
    O=[]; B=A['B']
    for c,s in(('l',1),('r',-1)):
        a,b,h=(np.array(B[k+c][0]) for k in('upperarm_','lowerarm_','hand_')); d1=nzv(b-a); d2=nzv(h-b); l1,l2=np.linalg.norm(b-a),np.linalg.norm(h-b); G=[]
        for i in range(n):
            t=i/(n-1); u=t*(l1*.92+l2*.98); q=b+d1*(u-l1*.92) if u<l1*.92 else b+d2*(u-l1*.92); q=q if u>0 else a; d=nzv(d1*(1-st(u,l1*.70,l1*1.10))+d2*st(u,l1*.70,l1*1.10)); bas=nzv(P3(0,.25,-1)-d*(P3(0,.25,-1)@d)); cote=np.cross(d,bas); k=float(st(t,.35,1)); r=.074+.012*t+evase*.55*k; l=[]
            for j in range(m): x=2*pi*j/m; y=cos(x); ex=r*(1+.05*sin(5*x+t*4))+evase*1.5*k*max(0,y)**1.5; l.append(tuple(q+bas*y*ex+cote*sin(x)*r*(1+.05*sin(5*x+t*4))-d*0))
            G.append(l)
        def poids(p,a=a,b=b,d2=d2,l2=l2,c=c,s=s): t=float(st((p-b)@d2,-.07,.07)); r=float(st(np.linalg.norm(p-a),.02,.10)); return {'upperarm_'+c:(1-t)*(.55+.45*r),'clavicle_'+c:(1-t)*.45*(1-r),'lowerarm_'+c:t}
        O.append(drape_ferme(A,'manche',G,mat,poids,.008))
        for (i0,f0),(i1,f1) in(((n-2,1.03),(n-1,1.03)),): O.append(drape_ferme(A,'galon-manche',[[tuple(np.array(G[i][j])+(np.array(G[i][j])-np.mean(G[i],0))*(f-1)+d2*dz) for j in range(m)] for i,f,dz in((i0,f0,.012),(i1,f1,.006))],bord,poids,.010))
    return O
def nzv(v): v=np.asarray(v,float); return v/max(np.linalg.norm(v),1e-9)
def chapeau_(A,X,mat,bord,h=.36,larg=.205,plie=.55,penche=-13):
    """le chapeau de mage : larges bords un peu tombants, cône froissé dont la pointe casse vers l'arrière, ruban et étoile"""
    q=mesures_tete(A); cy,zr=q['cy'],q['yeux']+.060; Rx,Ry=q['x']+.020,q['ry']+.022; G=[]; m=48; n=18; R=random.Random(4)
    for i in range(7):   # le bord, de l'extérieur vers la tête
        t=i/6; k=1-t; l=[(cos(a)*(Rx+(larg-Rx)*k),sin(a)*(Ry+(larg*1.04-Ry)*k),-.050*k**1.6+.016*k*sin(3*a+.6)-.012*k*(abs(cos(a))**3)) for a in np.linspace(0,2*pi,m+1)[:-1]]; G.append(l)
    for i in range(1,n+1):
        t=i/n; r=(1-t)**.92*(1+.10*sin(t*15)*(t*(1-t)*3)); th=plie*pi*max(0,t-.38)**1.35*1.5; zz=0; yy=0
        for j in range(20): u=t*(j+.5)/20; a=plie*pi*max(0,u-.38)**1.35*1.5; zz+=h*t/20*cos(a); yy+=h*t/20*sin(a)
        l=[]
        for a in np.linspace(0,2*pi,m+1)[:-1]: x=cos(a)*Rx*max(r,.015); y=sin(a)*Ry*max(r,.015); f=1+.05*sin(4*a+t*9)*sin(pi*t); l.append((x*f,yy+y*f*cos(th),zz-y*f*sin(th)+.0))
        G.append(l)
    o=grille('chapeau',[[(x,y+cy,z+zr) for x,y,z in l] for l in G],mat); md=o.modifiers.new('e','SOLIDIFY'); md.thickness=.010; md.offset=1; sb=o.modifiers.new('s','SUBSURF'); sb.levels=sb.render_levels=1; o=maille(o); O=[lie(o,A['arm'],'head')]
    ru=lambda k,z,d:[(cos(a)*(Rx*k+d),cy+sin(a)*(Ry*k+d),zr+z) for a in np.linspace(0,2*pi,49)[:-1]]; r=grille('ruban',[ru(1.0,.006,.013),ru(.95,.034,.013),ru(.93,.046,.011)],bord); O.append(lie(r,A['arm'],'head')); O.append(lie(maille(tube('ourlet',[(x*1.0,y,z) for x,y,z in [(p[0],p[1]+cy,p[2]+zr) for p in G[0]]],.0075,bord,ferme=True,res=2)),A['arm'],'head'))
    O.append(lie(etoile_((0,cy-Ry*.97-.022,zr+.028),(0,-1,.25),.034,X.or_,ep=.008),A['arm'],'head'))
    c=V((0,cy+Ry*.6,zr)); R_=M.Translation(c)@M.Rotation(rad(penche),4,'X')@M.Translation(-c)   # rejeté en arrière : on voit les yeux
    for o in O: o.data.transform(R_)
    return O
def baton_cristal(X,l=1.86,bois=None,r=.0165):
    """0 au talon ; bois noueux, griffe d'or, cristal qui luit"""
    bois=bois or X.boisclair; z0=l-.30; O=[tube('hampe',[(.010*sin(z*5.1),.008*sin(z*4.3+1),z) for z in np.linspace(.03,z0,18)],lambda u:r*(1.0+.12*sin(u*34)*.5+.18*u),bois,res=3),revolution('talon',[(.001,-.008),(.012,.02),(.024,.05),(.026,.075),(.017,.095)],X.or_,14),revolution('noeud',[(r,z0-.060),(r+.016,z0-.045),(r+.012,z0-.020),(r+.026,z0+.004),(r+.020,z0+.022),(r*.8,z0+.034)],X.or_,18)]
    O+=[tube('griffe',[(x*cos(a),x*sin(a),z0+z) for x,z in((.018,.0),(.066,.045),(.082,.110),(.062,.170),(.046,.192))],lambda u:.0125*(1.1-.75*u),X.or_,res=3) for a in(pi/4,3*pi/4,5*pi/4,7*pi/4)]
    c=[]; k=6; zs=((0,.02),(.040,.085),(.044,.150),(0,.262)); vs=[(rr*cos(2*pi*j/k),rr*sin(2*pi*j/k),z0+z) for rr,z in zs[1:3] for j in range(k)]+[(0,0,z0+zs[0][1]),(0,0,z0+zs[3][1])]; O.append(objet('cristal',vs,[(j,(j+1)%k,k+(j+1)%k,k+j) for j in range(k)]+[((j+1)%k,j,2*k) for j in range(k)]+[(k+j,k+(j+1)%k,2*k+1) for j in range(k)],X.cristal,False))
    O+=[revolution('bague',[(r,z-.012),(r+.009,z),(r,z+.012)],X.or_,14) for z in(l*.44,l*.62)]+[tube('cuir',[(0,0,z) for z in np.linspace(l*.45,l*.61,8)],lambda u:r+.0045+.002*sin(u*60),X.cuirn,res=3)]
    return _joint('trident',O)
def corps_mage(X,muscle=.45,poids=.42,sexe='male',tete=1.12,details=(),ref=None):
    A=anatomie(muscle,poids,.75,sexe=sexe,details=details); grossir(A,'head',tete); [grossir(A,'hand_'+c,1.20) for c in 'lr']; A['tete']=tete; ref and visages.ACTIF and visages.prend(A,ref); squelette(A); B=A['B']; A['mes']=dict(ep=B['upperarm_l'][0][2],zc=float(B['spine_01'][0][2])+.030,po=float(B['spine_03'][0][2])); return A
def barbe_longue(A,X,mat,long_=.17,n=900):
    q=mesures_tete(A); y,cy=q['yeux'],q['cy']; f=4 if os.environ.get('PORTRAIT') else 1; z_=lambda C:(C[:,2]>y-.150)&(C[:,2]<y-.062)&(C[:,1]<cy+.008)&~((np.abs(C[:,0])<.020)&(C[:,2]>y-.090)&(C[:,2]<y-.070)); p,n_=crane(A,n*f,z_,5); ce=np.stack([-p[:,0]*3.2,0*p[:,0]-.30,0*p[:,0]-1.05],1)
    O=[meches(A,'barbe',p-n_*.004,n_*.40+ce,mat,long_,.0080/f**.45,gravite=.40,fou=.045,racine=.6)]; z_=lambda C:(C[:,2]>y-.070)&(C[:,2]<y-.050)&(C[:,1]<cy-.05)&(np.abs(C[:,0])<.038); p,n_=crane(A,110*f,z_,6); O.append(meches(A,'moustache',p-n_*.002,n_*.40+np.stack([np.sign(p[:,0])*.95,0*p[:,0]-.1,0*p[:,0]-.75],1),mat,.075,.0060/f**.45,gravite=.55,fou=.04)); return O
# ---- le mage : robe violette galonnée, mantelet et chapeau du camp, longue barbe grise, bâton à cristal
def mage(X):
    matieres_mages(X); A=corps_mage(X,ref='mage'); arm=A['arm']; B=A['B']; P=A['P']; O=[]; ep,zc=A['mes']['ep'],A['mes']['zc']; vis='vis' in A
    if vis: X.chair=visages.peau_ref(X.chair,A); X.barbe=poil_('barbe',(.33,.305,.278))
    O.append(peau(A,'peau',lambda C,D:(D['head']+D['neck_01']>.3)|(mains_(D)+D['lowerarm_l']+D['lowerarm_r']>.3)|(C[:,2]<.16),X.chair))
    O.append(peau(A,'corsage',lambda C,D:(tors_(D)+D['upperarm_l']+D['upperarm_r']>.40)&(C[:,2]>zc-.10),X.violet,lambda Q:.018+plis(Q,18,.010,(1,1,.3)),1,.007,[((0,0,ep+.075),(0,-.35,-1))]+[((k*.33,0,1.2),(-k,0,.0)) for k in(1,-1)],groupes=('helper-tights',)))
    o,G=robe_(A,X.violet,zc+.012,.045,16,.044,.34,d=.018); O.append(o); pw=_plus_proches(A,'helper-skirt',6)
    def bas(q): w=pw(np.array([q[0]*.85,q[1]*.85,max(q[2],P[A['I']['helper-skirt'],2].min()+.01)])); w={b:x*(1-.35*(b[:5] in('calf_','foot_','ball_'))) for b,x in w.items()}; w['pelvis']=w.get('pelvis',0)+max(0,1-sum(w.values()))*.5; e=sum(w.values()); return {b:x/e for b,x in w.items()}
    g=lambda k,zs:[[tuple(np.array(p)*[1,1,0]+np.array([p[0]*k,(p[1]+.012)*k,z])) for p in G[i]] for i,z in zs]; O.append(drape_ferme(A,'galon-bas',g(.030,((-3,.128),(-2,.090),(-1,.048))),X.galon2,bas,.007)); O.append(drape_ferme(A,'filet-bas',g(.045,((-3,.142),(-3,.122))),X.or_,bas,.007))
    # l'étole : deux pans devant, galonnés d'or, une étoile au bout
    for s in(1,-1):
        pan=[[(s*(.030+.052*(j/6))*(1+.35*t),min(p[1] for p in G[min(25,int(t*21))] if abs(p[0])<.13)-.020-.004*cos(j*1.6),zc+.02-(zc-.26)*t) for j in range(7)] for t in np.linspace(0,1,16)]; O.append(drape(A,'etole',pan if s>0 else [l[::-1] for l in pan],X.manteau,bas,.008)); O.append(drape(A,'bord-etole',[[(x*1.01,y-.004,z+dz) for x,y,z in (pan if s>0 else [l[::-1] for l in pan])[-1]] for dz in(.034,-.006)],X.or_,bas,.010))
        x=s*.082; e=etoile_((x,min(p[1] for p in pan[12])-.012,pan[12][0][2]),(0,-1,.1),.030,X.or_); 
        at=e.data.attributes.new('repos','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',np.array([v.co for v in e.data.vertices],dtype='f4').ravel()); [e.vertex_groups.new(name=b).add(range(len(e.data.vertices)),w,'REPLACE') for b,w in bas(np.array([x,-.15,pan[12][0][2]])).items()]; m=e.modifiers.new('os','ARMATURE'); m.object=arm; O.append(e)
    gd=lambda C,D:(C[:,2]>zc-.12)&(C[:,2]<zc+.14)&(np.abs(C[:,0])<.28); O.append(bande(A,'ceinture',(0,0,zc+.022),(0,.06,1),.070,X.cuir,.040,gd,epais=.012,lisse=1)); yb=_devant(O[-1],zc+.018); O+=[bande(A,'jonc',(0,0,zc+.022+z),(0,.06,1),.011,X.or_,.046,gd,epais=.010,lisse=1) for z in(-.032,.032)]; O.append(rosace(A,X,zc+.018,yb-.004,'pelvis',1.0)); O.append(lie(boule_('gemme',(0,yb-.028,zc+.018),.021,X.cristal,(1,.6,1),3),arm,'pelvis'))
    # grimoire et fioles à la ceinture
    li=_joint('grimoire',[boite('pages',-.052,.052,-.018,.018,-.070,.070,X.perle,.004),boite('plat',-.060,.060,-.026,-.016,-.078,.078,X.cuir,.006),boite('plat2',-.060,.060,.016,.026,-.078,.078,X.cuir,.006),boite('dos',-.064,-.050,-.026,.026,-.078,.078,X.cuir,.006),boite('fermoir',.046,.066,-.030,.030,-.014,.014,X.or_,.004),etoile_((0,-.027,0),(0,-1,0),.030,X.or_)]); li.data.transform(M.Translation((-.215,-.045,zc-.105))@M.Rotation(rad(-62),4,'Z')@M.Rotation(rad(8),4,'Y')); a=li.data.attributes['repos']; a.data.foreach_set('vector',np.array([v.co for v in li.data.vertices],dtype='f4').ravel()); O.append(lie_(li,arm,'pelvis'))
    for i,(x,y) in enumerate(((.185,-.105),(.215,-.060))): O.append(lie(revolution('fiole',[(.001,-.060),(.016,-.056),(.021,-.036),(.016,-.014),(.008,-.004),(.008,.012),(.011,.016)],X.cristal if i else X.turquoise_,14),arm,'pelvis')); O[-1].data.transform(M.Translation((x,y,zc-.050)))
    O+=manches_larges(A,X,X.violet,X.or_)
    # mantelet du camp : une pèlerine courte, ourlée d'or, semée d'étoiles
    pe=peau(A,'mantelet',lambda C,D:(tors_(D)+D['upperarm_l']+D['upperarm_r']>.4)&(C[:,2]>ep-.23)&(D['head']<.2),X.manteau,lambda Q:.040+.045*st(ep-.02-Q[:,2],0,.14)+plis(Q,15,.020,(1,1,.25),7.),1,.010,[((0,0,ep-.150),(0,0,1)),((0,0,ep+.088),(0,-.35,-1))]+[((k*.300,0,ep-.05),(-k,0,.35)) for k in(1,-1)],lisse=3,groupes=('helper-tights',)); O.append(pe); O.append(bande(A,'ourlet-m',(0,0,ep-.150),(0,0,1),.024,X.or_,lambda Q:.044+.045*st(ep-.02-Q[:,2],0,.14)+plis(Q,15,.020,(1,1,.25),7.),lambda C,D:(tors_(D)+D['upperarm_l']+D['upperarm_r']>.4)&(C[:,2]>ep-.30)&(np.abs(C[:,0])<.33),epais=.012,lisse=3))
    O+=brode(A,pe,[(x,z,k) for x,z,k in((-.13,ep-.07,1),(.13,ep-.07,1),(-.06,ep-.115,.6),(.06,ep-.115,.6),(.205,ep-.055,.7),(-.205,ep-.055,.7))],.024,X.or_); O+=brode(A,pe,[(-.14,ep-.05,1),(.0,ep-.03,1.5),(.14,ep-.05,1),(.07,ep-.11,.7),(-.07,ep-.11,.7)],.026,X.or_,vers=(0,-1,0))
    O+=visages.barbe_ref(A,X.barbe) if vis else barbe_longue(A,X,X.gris); q=mesures_tete(A); X.cheveux=X.gris; fin=4 if os.environ.get('PORTRAIT') else 1; z_=lambda C:((C[:,1]>q['cy']-.030)&(C[:,2]<q['yeux']+.05)&(C[:,2]>q['yeux']-.10)&~((np.abs(C[:,0])>q['x']*.9)&(C[:,1]<q['cy']+.02)&(C[:,2]<q['yeux']-.01))); p,nn=crane(A,460*fin,z_,2)
    if vis: O+=visages.cheveux_ref(A,X.barbe,haut=False)+visages.sourcils_ref(A,X.barbe)
    else: O.append(meches(A,'cheveux',p-nn*.004,nn*.45+np.array([0,.25,-1.]),X.gris,.125,.0085/fin**.45,gravite=.5,fou=.04,racine=.6))
    O+=visages.yeux_ref(A,X) if vis else visage(A,X,((-.026,-.010),(-.010,-.002),(.010,.002),(.030,-.006)),.0058)
    O+=chapeau_(A,X,X.manteau,X.or_); A['outils']={'trident':baton_cristal(X)}; A['O']=O; return A
def lie_(o,arm,os_):
    """comme lie, pour un objet qui a déjà son repère de matière"""
    o.vertex_groups.clear(); o.vertex_groups.new(name=os_).add(range(len(o.data.vertices)),1,'REPLACE'); m=o.modifiers.new('os','ARMATURE'); m.object=arm; return o
