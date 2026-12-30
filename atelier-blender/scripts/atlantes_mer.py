# atlantes_mer.py : l'homme-poisson des Atlantes. Le visage sculpté du soldat, devenu créature des mers : peau d'écailles qui se recouvrent, yeux d'ambre fendus, ouïes au cou, nageoires fines tendues sur leurs arêtes ;
# gorgerin et coquilles d'or gravés, jupe et pan du camp à la clé d'or, ceinture à la coquille, grand trident.
from atlantide import *; from atlantide import _devant,_joint; from boreens6 import ajoute_relief
from mathutils.bvhtree import BVHTree
SOMBRE,FLANC,VENTRE=(.0075,.040,.044),(.018,.115,.108),(.205,.275,.205)
def trois_faces(t,f,pas):
    """l'image posée de face, de côté et du dessus, fondue selon l'orientation de la peau AU REPOS : pas de couture, et le motif ne glisse pas quand le corps bouge"""
    s=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,repos_(t),s.inputs[0]); a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='repos_n'; w=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,a.outputs['Vector'],w.inputs[0]); x,y,z=s.outputs; C=[]; W=[]
    for (u,v),k in zip(((y,z),(x,z),(x,y)),range(3)):
        c=t.nodes.new('ShaderNodeCombineXYZ'); L(t,mth(t,'DIVIDE',u,pas),c.inputs[0]); L(t,mth(t,'DIVIDE',v,pas),c.inputs[1]); C.append(rgb_(t,image_(t,f,c.outputs[0],repete=True,brut=True))); W.append(mth(t,'POWER',mth(t,'ABSOLUTE',w.outputs[k]),7.))
    S_=mth(t,'ADD',mth(t,'ADD',W[0],W[1]),mth(t,'ADD',W[2],.0001)); return [mth(t,'DIVIDE',mth(t,'ADD',mth(t,'ADD',mth(t,'MULTIPLY',C[0][i],W[0]),mth(t,'MULTIPLY',C[1][i],W[1])),mth(t,'MULTIPLY',C[2][i],W[2])),S_) for i in range(3)]
def peau_mer(nom,pas=.082):
    """dos sombre, flancs d'eau profonde, ventre pâle ; des marbrures ; chaque écaille a sa teinte, son bord accroche la lumière et l'ombre se tient dessous"""
    m,t,p=nt(nom); s=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,repos_(t),s.inputs[0]); n=bruitr(t,6,4,rug=.62); k=ramp(t,n,[(.30,SOMBRE),(.55,tuple((a+b)/2 for a,b in zip(SOMBRE,FLANC))),(.78,FLANC)])
    av=mth(t,'MULTIPLY',plage(t,mth(t,'ADD',s.outputs[1],mth(t,'MULTIPLY',mth(t,'SUBTRACT',n,.5),.12)),-.115,-.030,1,0),plage(t,mth(t,'ABSOLUTE',s.outputs[0]),.060,.165,1,0)); k=mixc(t,mth(t,'MULTIPLY',av,plage(t,s.outputs[2],.92,1.05,0,.88)),k,VENTRE)
    ra=bruitr(t,8,2,(1,1,3.2)); k=mixc(t,mth(t,'MULTIPLY',plage(t,ra,.56,.63,0,.78),mth(t,'SUBTRACT',1.,mth(t,'MULTIPLY',av,.8))),k,tuple(x*.45 for x in SOMBRE)); E=trois_faces(t,'atl-ecailles',pas)
    k=mixc(t,plage(t,E[1],.15,.85,.55,0),k,mixc(t,1.,k,(.42,.52,.58),'MULTIPLY')); k=mixc(t,mth(t,'MULTIPLY',E[2],.42),k,mixc(t,1.,k,(2.4,2.3,1.9),'MULTIPLY')); k=mixc(t,plage(t,E[0],.42,.66,.86,0),k,(.0025,.0070,.0080)); L(t,creuse(t,k,.045,.62,(.002,.009,.010)),p.inputs['Base Color'])
    L(t,plage(t,E[0],.4,.95,.62,.30),p.inputs['Roughness']); p.inputs['Specular IOR Level'].default_value=.50; p.inputs['Coat Weight'].default_value=.22; p.inputs['Coat Roughness'].default_value=.22; bosse(t,p,E[0],.85,.0042); return m
def oeil_mer(nom='oeil_mer'):
    """le globe : l'iris d'ambre rayonné, cerné de noir, la fente droite de la pupille, le blanc verdi (attribut « oe » : où l'on est sur le globe, vu de face)"""
    m,t,p=nt(nom); a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='oe'; s=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,a.outputs['Vector'],s.inputs[0]); x,z=s.outputs[0],s.outputs[1]; r=mth(t,'SQRT',mth(t,'ADD',mth(t,'MULTIPLY',x,x),mth(t,'MULTIPLY',z,z)))
    an=mth(t,'ARCTAN2',z,x); c=t.nodes.new('ShaderNodeCombineXYZ'); L(t,mth(t,'MULTIPLY',an,5.),c.inputs[0]); L(t,mth(t,'MULTIPLY',r,1.5),c.inputs[1]); f=t.nodes.new('ShaderNodeTexNoise'); f.inputs['Scale'].default_value=2.2; f.inputs['Detail'].default_value=4; L(t,c.outputs[0],f.inputs['Vector'])
    k=ramp(t,mth(t,'ADD',r,mth(t,'MULTIPLY',mth(t,'SUBTRACT',f.outputs[0],.5),.16)),[(.10,(.95,.60,.10)),(.34,(.80,.27,.018)),(.50,(.26,.055,.006)),(.565,(.010,.007,.005)),(.60,(.030,.036,.026)),(.95,(.11,.125,.085))]); fe=mth(t,'ADD',mth(t,'POWER',mth(t,'DIVIDE',x,.105),2.),mth(t,'POWER',mth(t,'DIVIDE',z,.47),2.)); k=mixc(t,plage(t,fe,.75,1.15,1,0),k,(.0015,.0012,.001))
    L(t,k,p.inputs['Base Color']); L(t,k,p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=.22; p.inputs['Roughness'].default_value=.22; p.inputs['Coat Weight'].default_value=.8; p.inputs['Coat Roughness'].default_value=.02; return m
def voile_(nom='voile_mer'):
    """la peau d'une nageoire : sombre et charnue au pied, bleu profond au milieu, plus claire et presque transparente au bord ; des taches entre les arêtes (attribut « bord »)"""
    m,t,p=nt(nom); a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='bord'; b=a.outputs['Fac']; n=bruitr(t,26,3,rug=.6); k=ramp(t,mth(t,'ADD',b,mth(t,'MULTIPLY',mth(t,'SUBTRACT',n,.5),.22)),[(0,(.008,.040,.046)),(.30,(.005,.028,.082)),(.62,(.006,.048,.180)),(.86,(.014,.115,.270)),(1,(.080,.300,.360))]); k=mixc(t,plage(t,bruitr(t,17,2),.57,.64,0,.72),k,(.004,.018,.060))
    L(t,k,p.inputs['Base Color']); p.inputs['Roughness'].default_value=.36; p.inputs['Coat Weight'].default_value=.25; p.inputs['Coat Roughness'].default_value=.2; p.inputs['Subsurface Weight'].default_value=.35; p.inputs['Subsurface Radius'].default_value=(.004,.012,.020); p.inputs['Subsurface Scale'].default_value=.6; bosse(t,p,n,.35,.0022); return m
def nageoire_(base,bouts,X,plie=None,creux=.20,r=.0062,k=13,s=6,onde=.006,nom='nageoire'):
    """des arêtes courbes (pied, pointe, et de combien elles plient) ; entre elles la membrane se creuse au bord et ondule"""
    base,bouts=[np.array(b,float) for b in base],[np.array(b,float) for b in bouts]; n=len(base); plie=[np.zeros(3)]*n if plie is None else [np.array(q,float) for q in plie]; ar=lambda i,t:base[i]*(1-t)**2+2*t*(1-t)*((base[i]+bouts[i])/2+plie[i])+bouts[i]*t*t; G=[]; B_=[]
    for i in range((n-1)*s+1):
        u=min(i/s,n-1); j=min(int(u),n-2); f=u-j; m_=1-creux*4*f*(1-f); l=[]
        for w in np.linspace(0,1,k): a,b=ar(j,w*m_),ar(j+1,w*m_); no=nzv(np.cross(bouts[j]-base[j],base[j+1]-base[j]+1e-6)); l.append(a*(1-f)+b*f+no*onde*(4*f*(1-f))*(w**.7)*(1 if j%2 else -1))
        G.append(l); B_.append(list(np.linspace(0,1,k)))
    o=grille('membrane',G,X.voile_m,False); a=o.data.attributes.new('bord','FLOAT','POINT'); a.data.foreach_set('value',np.array(B_,dtype='f4').ravel()); m=o.modifiers.new('e','SOLIDIFY'); m.thickness=.0035; m.offset=0; O=[maille(o)]
    return _joint(nom,O+[maille(tube('arete',[tuple(ar(i,w)) for w in np.linspace(0,1.0,9)],lambda u,r=r:r*(1.20-1.08*u),X.arete_m,res=3)) for i in range(n)])
def coquille_ep(X,A,B,c,mat,bord,n=11):
    """une épaulière en coquille Saint-Jacques : la charnière contre le cou, les côtes en éventail sur l'épaule, le bord festonné"""
    s=1 if c=='l' else -1; e=np.array(A['B']['upperarm_'+c][0]); C_=e+P3(-s*.020,.002,-.028); h=nzv(P3(-s*.30,-.06,.95)); o_=nzv(P3(s,-.06,-.10)-h*(P3(s,-.06,-.10)@h)); w=np.cross(h,o_); m=n*10; k=15; G=[]; U=[]
    for i in range(k):
        t=i/(k-1); l=[]
        for j in range(m+1):
            f=(j/m-.5)*2; ph=f*rad(104); co=abs(sin(pi*n*(j/m))); th=rad(7)+t*(rad(100)-rad(26)*abs(f)**2.2)*(1+.045*co*(t**2)); d=h*cos(th)+(o_*cos(ph)+w*sin(ph))*sin(th); z=B.ray_cast(V(C_),V(d),.16)[0]; r=min(np.linalg.norm(np.array(z)-C_),.104) if z else .078; l.append((r,co,d,t,j/m))
        G.append(l)
    Rr=np.array([[q[0] for q in l] for l in G]); from scipy.ndimage import gaussian_filter as fl; Rr=np.maximum(fl(Rr,(2.2,7.)),.070); P=[[tuple(C_+q[2]*(Rr[i,j]+.016+.010*sin(pi*min(1,q[3]*1.2))+.0075*q[1]*st(q[3],.05,.5))) for j,q in enumerate(l)] for i,l in enumerate(G)]
    o=grille('coquille',P,mat,False); bro_(o,[(q[4]*3,q[3]*1.2) for l in G for q in l]); e_=o.modifiers.new('e','SOLIDIFY'); e_.thickness=.007; e_.offset=-1; O=[maille(o),maille(tube('bord',P[-1],.0050,bord,res=2)),maille(tube('flanc',[l[0] for l in P],.0044,bord,res=2)),maille(tube('flanc',[l[-1] for l in P],.0044,bord,res=2))]
    c0=np.array(P[0]).mean(0); O.append(boule_('perle',tuple(c0+h*.004),.0165,X.turquoise,(1,1,.8),3)); O.append(maille(tube('charniere',[tuple(c0+(o_*cos(a)+w*sin(a))*.021+h*.001) for a in np.linspace(0,2*pi,21)[:-1]],.0052,bord,ferme=True,res=2))); q=_joint('coquille-ep',O); lie(q,A['arm'],'clavicle_'+c); q.vertex_groups.new(name='upperarm_'+c).add(range(len(q.data.vertices)),.45,'REPLACE'); return q
def triton_a(X):
    matieres_atl(X); X.chair=peau_mer('peau_mer'); X.voile_m=voile_(); X.arete_m=cuir_('arete_m',(.030,.105,.120),.34,.3,.4); X.fente_=m_uni('fente',(.030,.0045,.006),.45,0,.3); X.equipe+=[X.voile_m]
    A=anatomie(1.,.54,.85); grossir(A,'head',1.06); [grossir(A,'hand_'+c,1.26) for c in 'lr']; A['tete']=1.06; visages.prend(A,'atl-soldat'); A['vis']['nue']=True; P=A['P']; W=A['W']; N=A['N']; I_=A['I']; e=A['vis']['e']; ez=float(e[2]); ih=N.index('head'); K=np.array(sorted(I_['body'])); K=K[W[K,ih]>.5]
    # le visage : arcades et pommettes plus fortes, nez écrasé, mâchoire large, oreilles fondues dans la tête
    q=mesures_tete(A); X_,Y_,Z_=P[:,0].copy(),P[:,1].copy(),P[:,2].copy(); tet=W[:,ih]*(Y_<q['cy']+.02); g=lambda x,z,rx,rz:np.exp(-((np.abs(X_)-x)/rx)**2-((Z_-ez-z)/rz)**2)*tet
    P[:,1]+=.0135*np.exp(-(X_/.017)**2-((Z_-ez+.036)/.017)**2)*tet; P[:,0]+=np.sign(X_)*.0060*np.exp(-((np.abs(X_)-.014)/.010)**2-((Z_-ez+.040)/.012)**2)*tet; P[:,1]-=.0075*g(.030,.021,.020,.0090); P[:,0]+=np.sign(X_)*(.0055*g(.058,-.030,.018,.022)+.0080*g(.050,-.085,.022,.026)); P[:,1]-=.0040*g(.0,-.108,.022,.014)
    Kz=P[K,2]; lar=float(np.abs(P[K[(Kz>ez+.050)&(Kz<ez+.080)],0]).max()); J=K[(np.abs(P[K,0])>lar-.006)&(P[K,1]>q['cy']-.035)&(P[K,2]>ez-.070)&(P[K,2]<ez+.050)]; P[J,0]=np.sign(P[J,0])*(lar-.006+.12*(np.abs(P[J,0])-lar+.006))
    for c in 'lr':      # de grands pieds palmés, à plat
        a=np.array(A['B']['foot_'+c][0]) if 'foot_'+c in A.get('B',{}) else None
        if a is None: continue
        w=W[:,[N.index('foot_'+c),N.index('ball_'+c)]].sum(1); k=w*st(.12-P[:,2],-.02,.06); P[:,0]+=(P[:,0]-a[0])*.30*k*st(a[1]-.02-P[:,1],0,.12); P[:,1]+=(P[:,1]-a[1])*.12*k
    A['vis']['w']=A['vis']['w']*(1-st(P[:,2]-ez,.034,.060))*(1-st(np.abs(P[:,0]),.066,.082))      # au-dessus du front et aux tempes, l'écaille reprend
    X.chair=visages.peau_ref(X.chair,A,True,gain=(.155,.62,.60),gris=1.,relief_=1.,prof=.0030)
    ajoute_relief(X.chair,lambda t:(trois_faces(t,'atl-ecailles',.052)[0],.55,.0016)); squelette(A); B=A['B']; arm=A['arm']; A['mes']=dict(ep=B['upperarm_l'][0][2],zc=float(B['spine_01'][0][2])+.020,po=float(B['spine_03'][0][2])); A['dz']=dz=float(B['upperarm_l'][0][2])-1.401; A['kx']=.55+.45*float(B['upperarm_l'][0][0])/.204; A['kz']=float(B['calf_l'][0][2])/JAMBE; zc=A['mes']['zc']; q=mesures_tete(A)
    pe=peau(A,'peau',lambda C,D:C[:,2]>-1,X.chair); O=[pe]; me=pe.data; nv=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('normal',nv); me.attributes.new('repos_n','FLOAT_VECTOR','POINT').data.foreach_set('vector',nv); Bp=appui([pe])[0]; Q=np.array([v.co for v in me.vertices])
    # les yeux
    I0=visages.INFO['atl-soldat']; k_=I0['ech']*A['tete']/I0['tete']; mo=oeil_mer()
    for c in 'lr':
        ir=I0['iris'][c]; r=I0['rayon']*k_; o0=visages.place(A,*ir,I0['cornee']+I0['rayon']); b=maille(boule_('oeil',tuple(o0),r*1.01,mo,n=4)); d=np.array([v.co for v in b.data.vertices])-o0; b.data.attributes.new('oe','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.c_[d[:,0]/r,d[:,2]/r,0*d[:,0]].astype('f4').ravel()); O.append(lie(b,arm,'head'))
    # la crête, du front à la nuque ; les nageoires des oreilles ; l'échine, les avant-bras, les mollets
    ce=P3(0,q['cy'],q['yeux']+.022); ba=[]; bo=[]; pl=[]; na=11
    for i in range(na):
        u=i/(na-1); an=rad(-46+172*u); d=P3(0,sin(an),cos(an)); h=Bp.ray_cast(V(ce+d*.4),V(-d),.5)[0]; p_=np.array(h)-d*.006 if h else ce+d*.10; l=.058+.115*sin(pi*(.14+.72*u))**1.2; di=nzv(d+P3(0,.62,-.06)); ba.append(p_); bo.append(p_+di*l); pl.append(d*l*.17)
    O.append(lie(nageoire_(ba,bo,X,pl,.17,.0060,nom='crete'),arm,'head'))
    for s in(1,-1):
        ba=[]; bo=[]; pl=[]
        for i,(z,a,l) in enumerate(((.040,52,.082),(.022,30,.122),(.000,8,.140),(-.022,-14,.128),(-.042,-36,.098),(-.058,-58,.062))):
            h=Bp.ray_cast(V((s*.4,q['cy']-.006+.05*z,q['yeux']+z)),V((-s,0,0)),.6)[0]; p_=np.array(h)-P3(s*.005,0,0); di=nzv(P3(s*.62*cos(rad(a)),.74*cos(rad(a)),sin(rad(a)))); ba.append(p_); bo.append(p_+di*l); pl.append(P3(s*.16*l,-.05*l,0))
        O.append(lie(nageoire_(ba,bo,X,pl,.22,.0052,onde=.005,nom='ouie'),arm,'head'))
        for i in range(3):      # les ouïes : trois fentes sur le cou, chacune sous sa lèvre de peau
            L_=[]
            for u in np.linspace(0,1,11): z=q['yeux']-.100-.052*u-.004*i; a=rad(56+15*i+10*sin(pi*u)); d=P3(s*sin(a),-cos(a),0); o_=P3(0,q['cy']+.004,z); h=Bp.ray_cast(V(o_+d*.3),V(-d),.4); L_.append((np.array(h[0]),d) if h[0] else None)
            L_=[x for x in L_ if x]
            if len(L_)>5: O.append(coud(tube('fente',[tuple(p_-d*.0006) for p_,d in L_],lambda u:.0036*sin(pi*(.08+.84*u))+.0004,X.fente_,res=2),A,lambda P_:{'neck_01':.75,'head':.25})); O.append(coud(tube('levre',[tuple(p_+d*.0010+P3(s*.0012,-.0040,0)) for p_,d in L_],lambda u:.0040*sin(pi*(.08+.84*u))+.0004,X.arete_m,res=3),A,lambda P_:{'neck_01':.75,'head':.25}))
    dos=lambda z:np.array(Bp.ray_cast(V((0,.6,z)),V((0,-1,0)),.8)[0] or (0,.1,z)); zs=np.linspace(1.40,1.10,8)+dz; O.append(lie(nageoire_([dos(z)-P3(0,.008,0) for z in zs],[dos(z)+P3(0,.030+.090*sin(pi*(.18+.70*i/7)),-.045-.012*i) for i,z in enumerate(zs)],X,[P3(0,.014,.010)]*8,.18,.0060,nom='echine'),arm,'spine_02'))
    for c,s in(('l',1),('r',-1)):
        a,b=map(np.array,B['lowerarm_'+c][:2]); d=b-a; k=np.array([s*.45,.89,0]); k=nzv(k-d*(k@d)/(d@d)); ws=np.linspace(.02,.60,6); O.append(lie(nageoire_([a+d*w+k*.026 for w in ws],[a+d*(w-.22)+k*(.052+.080*sin(pi*(.92-.66*j/5))) for j,w in enumerate(ws)],X,[k*.010+d*.03]*6,.20,.0050,nom='aileron'),arm,'lowerarm_'+c))
        a,b=map(np.array,(B['calf_'+c][0],B['foot_'+c][0])); d=b-a; ws=np.linspace(.16,.78,6); O.append(lie(nageoire_([a+d*w+np.array([s*.012,.046-.024*w,0]) for w in ws],[a+d*(w+.14)+np.array([s*.026,.066+.076*sin(pi*(.15+.7*w)),0]) for w in ws],X,[P3(0,.012,.012)]*6,.20,.0050,nom='aileron'),arm,'calf_'+c))
    # l'or : le gorgerin gravé, les deux coquilles, les bracelets, les anneaux de cheville
    X.g_or=bronze_grave('g_or','atl-rinceaux',.0036,.65,(.80,.46,.155)); [setattr(n_,'extension','MIRROR') for n_ in X.g_or.node_tree.nodes if n_.type=='TEX_IMAGE']; Tg=lambda C,D:(tors_(D)+D['upperarm_l']+D['upperarm_r']>.40)&(C[:,2]>1.22+dz)
    U=lambda z0,h=.105,l=.150:[((0,0,z0),(0,0,1))]+[((k*x,0,z0+h*(x/l)**2),(-k*2*h*x/l**2,0,1)) for k in(1,-1) for x in(.035,.07,.105,.14)]
    go=peau(A,'gorgerin',Tg,X.g_or,.018,1,.009,U(1.330+dz)+[((0,0,1.486+dz),(0,-.50,-1))],lisse=4,groupes=('helper-tights',)); V_=np.array([v.co for v in go.data.vertices]); an=np.arctan2(V_[:,0],-(V_[:,1]-.01)); rr=np.hypot(V_[:,0],V_[:,1]-.01); bas_z=1.330+dz+.105*np.minimum(1,(V_[:,0]/.150)**2); bro_(go,np.stack([an*.16/.24+.5,(V_[:,2]-bas_z)/.24+.10],1)); O.append(go); bg=appui([go])
    F=[c for c in couture.contours(go) if len(c)>8]; O+=[lie(maille(tube('filet',[tuple(V_[i]) for i in(c[:-1] if c[0]==c[-1] else c)][::2],.0052,X.or_,ferme=True,res=2)),arm,'spine_03') for c in F]
    yv=devant_(bg,0,1.372+dz); O.append(lie(boule_('gemme',(0,yv-.006,1.372+dz),.0225,X.turquoise,(.85,.50,1.2),3),arm,'spine_03')); O.append(lie(maille(tube('sertissure',[(.0225*cos(a),yv-.004,1.372+dz+.030*math.sin(a)) for a in np.linspace(0,2*pi,25)[:-1]],.0050,X.or_,ferme=True,res=2)),arm,'spine_03'))
    X.g_coq=metal_('or_coq',(.60,.355,.115),.30,.40,patine=(.050,.030,.012),martele=.22,vieux=1.0); O+=[coquille_ep(X,A,Bp,c,X.g_coq,X.or_) for c in 'lr']+brassards_a(A,X,.64,.95,X.g_canonb)
    O+=[bande(A,'cheville',(0,0,z*A['kz']),(0,0,1),.030,X.or_,.009,lambda C,D:pied_(C,D)&(C[:,2]<.30),groupes=('body',),epais=.007) for z in(.150,.196)]
    # la jupe et le pan du camp, les languettes de cuir, la ceinture à la coquille
    X.bleu_j=equipe_(X,drap_a('bleu_j')); J_=jupe_a(A,X,.600,X.bleu_j,.13,.045,.018,.060,4,'atl-cle-or'); O+=J_; Bj=appui(J_); O+=lambrequins(A,X,Bj,[-90+32+296*(i+.5)/11 for i in range(11)],zh=zc-.012,long_=.225,dem=.040,mat=X.cuir,bord=X.or_)      # aucune languette sous le pan : en marche elle le perçait
    O+=[bande(A,'ceinture',(0,0,zc+.012),(0,.06,1),.064,X.cuir,.034,lambda C,D:(C[:,2]>zc-.16)&(C[:,2]<zc+.16)&(np.abs(C[:,0])<.30),epais=.011,lisse=2)]+[bande(A,'jonc',(0,0,zc+.012+z),(0,.06,1),.011,X.or_,.040,lambda C,D:(C[:,2]>zc-.16)&(C[:,2]<zc+.16)&(np.abs(C[:,0])<.30),epais=.008,lisse=2) for z in(-.030,.030)]; y=_devant([o for o in O if o.name.startswith('ceinture')][-1],zc+.012); g0=X.g_disque; X.g_disque=bronze_grave('g_coquille','atl-coquille',.0040,.4,(1.45,1.38,1.18)); O.append(fibule(A,X,(0,y-.012,zc+.010),(0,-1,0),.056,'pelvis')); X.g_disque=g0
    O.append(pan_frise(A,X,Bj,.430,.094,ec=.026,zh=zc-.010)); A['outils']={'trident':trident_a(X)}; A['O']=O; return A
