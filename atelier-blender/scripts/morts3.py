# morts3.py : le reste de l'armée des Morts-vivants : fossoyeur, arbalétrier, porte-cercueil, chevalier revenant.
from morts2 import *; from boreens import _joint,_devant,_tour; import morts as MO,visages
from arbaletrier import arbalete_; from cavaliers import plaques_jambes; from boreens2 import longs
# ---- petits objets communs
def crane_objet(X,p,h=.06,n=(0,-1,0),haut=(0,0,1),mat=None,nu=True,yeux=0.):
    """le même crâne sculpté, en petit : h sa hauteur, n où il regarde"""
    D=lit_os(); k='crane_nu' if nu else 'crane'; P=D[k+'|P'].astype(float); c=(P.min(0)+P.max(0))/2; e=h/np.ptp(P[:,2]); y=-nzv(n); z=np.array(haut,float); z=nzv(z-y*(z@y)); x=np.cross(y,z); Q=np.array(p)+((P-c)*e)@np.stack([x,y,z]); F=D[k+'|F']; me=bpy.data.meshes.new('crane'); me.vertices.add(len(Q)); me.vertices.foreach_set('co',Q.astype('f4').ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,3)); me.polygons.foreach_set('loop_total',np.full(len(F),3)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
    for a in ATTRS: me.attributes.new(a,'FLOAT','POINT').data.foreach_set('value',(D[f'{k}|{a}'] if f'{k}|{a}' in D else np.zeros(len(P))).astype('f4'))
    me.materials.append(mat or X.os); o=bpy.data.objects.new('crane',me); bpy.context.scene.collection.objects.link(o); m=o.modifiers.new('d','DECIMATE'); m.ratio=min(1,(26000 if FIN else 5000)*min(1,(h/.10)**.7)/len(F)); o=maille(o); O=[o]
    if yeux: O+=[boule_('oeil',tuple(np.array(p)+(np.array([s*.0348,-.112,1.663])-c)*e@np.stack([x,y,z])),h*.030*yeux,X.braise,(1,1,1),2) for s in(-1,1)]
    return O
def chaine(P,mat,l=.030,r=.0042):
    """une chaîne le long des points P : un maillon à plat, un maillon debout"""
    P=np.array(P,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=max(2,int(d[-1]/(l*.72))); O=[]
    for i in range(n):
        s=(i+.5)/n*d[-1]; c=np.array([np.interp(s,d,P[:,k]) for k in range(3)]); a=np.array([np.interp(min(s+l*.4,d[-1]),d,P[:,k])-np.interp(max(s-l*.4,0),d,P[:,k]) for k in range(3)]); a=nzv(a); u=nzv(np.cross(a,P3(.31,.2,1.) if abs(a[2])<.9 else P3(1,.1,.1))); u=np.cross(a,u) if i%2 else u; O.append(tube('maillon',[tuple(c+a*l*.5*cos(t)*(1.) +u*l*.30*sin(t)) for t in np.linspace(0,2*pi,13)[:-1]],r,mat,ferme=True,res=1))
    return O
def lanterne(X,h=.135):
    """la lanterne : une cage de fer, un feu vert dedans ; 0 à l'anneau"""
    r=h*.30; z0,z1=-h*1.12,-h*.36; O=[revolution('fond',[(.001,z0-.012),(r*1.15,z0-.010),(r*1.18,z0+.004),(r*.95,z0+.010),(.001,z0+.010)],X.rouille2,14),revolution('toit',[(r*1.16,z1-.006),(r*1.20,z1+.004),(r*.70,z1+h*.17),(r*.22,z1+h*.25),(.001,z1+h*.27)],X.rouille2,14),boule_('feu',(0,0,(z0+z1)/2),r*.72,X.braise_v,(1,1,1.35),3)]
    O+=[tube('barreau',[(cos(a)*r*1.02,sin(a)*r*1.02,z) for z in(z0,(z0+z1)/2,z1)],h*.030,X.rouille2,res=1) for a in np.linspace(0,2*pi,7)[:-1]]+[tube('cercle',[(cos(a)*r*1.05,sin(a)*r*1.05,(z0+z1)/2) for a in np.linspace(0,2*pi,17)[:-1]],h*.026,X.rouille,ferme=True,res=1),tube('anneau',[(cos(a)*h*.13,0,-h*.02+sin(a)*h*.13) for a in np.linspace(0,2*pi,13)[:-1]],h*.030,X.rouille2,ferme=True,res=1)]; return O
def feu_cage(A,X,f=1.):
    """la lueur verte qui couve entre les côtes"""
    p=np.array(A['B']['spine_03'][0],float); return [lie(boule_('halo',(0,p[1]-.030,p[2]+.075),.088,X.halo_c,(.85,.70,1.25),4),A['arm'],'spine_03')]
def matieres_morts3(X):
    matieres_soldats(X); garde_robe(X); X.braise_v=lueur_('braise_v',(.16,1.,.34),2.2 if FIN else 3.); X.halo_c=halo_('halo_c',f=.15 if FIN else .42,dur=2.4); X.maille_c=X.maille_h; X.capm=sale_(feutre_(etoffe('capm',BLEU_M,1.25,ombre=(.26,.28,.40),ech=10,rug=.96),.7),.6,(.034,.026,.024)); X.ourl=sale_(etoffe('ourl',(.225,.140,.055),.8,ombre=(.35,.33,.32),ech=20),.8); X.equipe.append(X.capm); X.ferplaque=rouille_('ferplaque',(.078,.071,.067),.22); X.fer3=rouille_('fer3',(.105,.095,.088),.55); X.foulm=dechire_(sale_(feutre_(etoffe('foulm',BLEU_M,1.25,ombre=(.26,.28,.40),ech=10,rug=.96),.7),.6,(.034,.026,.024)),prof=.034,bande_=.040,trous=.45,graine=15.); X.equipe.append(X.foulm); return X
def echarpe_m(A,X,B=None):
    """une loque bleue nouée autour du cou, qui retombe sur la poitrine et dans le dos"""
    dz=A['dz']; o=peau(A,'echarpe',lambda C,D:(tors_(D)>.40)&(C[:,2]>1.28+dz)&(D['head']<.3),X.drapt,lambda Q:.024+plis(Q,16,.016,(1,1,.4)),1,.007,[((0,0,1.365+dz),(0,-.62,1),lambda q:q.y<.02),((0,0,1.350+dz),(0,.45,1),lambda q:q.y>=.02),((0,0,1.520+dz),(0,-.45,-1))]+[((k*.128*A['kx'],0,1.36+dz),(-k,0,.12)) for k in(1,-1)],lisse=5,groupes=('helper-tights',)); Q=np.array([v.co for v in o.data.vertices]); franc(o,lambda q:not(q[2]>1.425+dz and abs(q[0])<.105*A['kx'])); a=o.data.attributes['dech']; q=np.empty(len(a.data)*3,'f4'); a.data.foreach_get('vector',q); lez_(o,q.reshape(-1,3)); return o
def jupe_loques(A,X,B,bas=.520,bas2=.640,pan=.430,graine=0.,pan_x=.012,**k):
    """les deux épaisseurs de toile grise et le pan bleu"""
    return [jupe_m(A,B,X.toile,bas,ec=.010,evase=.13,amp=.018,de=graine,retrait=lambda a:.03+.06*sin(a*1.7+graine)),jupe_m(A,B,X.toile2,bas2,ec=.018,evase=.13,amp=.020,de=2.+graine,nom='basque',retrait=lambda a:.04+.05*sin(a*2.6+2+graine))]+([pan_mort(A,X,B,pan,X.drapp,.074,x0=pan_x,ec=.026)] if pan else [])
def jambes_m(A,X,g=3): return bandes_jambe(A,X,((.02,.95,9),),g,True)
def foulard_m(A,X,B,devant=.060,graine=0.):
    """l'écharpe roulée autour du cou : des plis tordus qui reposent sur les clavicules, le bord en loques"""
    p=np.array(A['B']['neck_01'][0],float); G=[]; n,m=30,97; an=np.linspace(0,2*pi,m); H=[]
    for s in np.linspace(0,1,n):
        l=[]
        for a in an:
            f=max(0,cos(a)); r=.062+.112*s**.85; x,y=sin(a)*r*1.26*A['kx']**.5,-cos(a)*r*(1.02 if cos(a)>0 else .92)+p[1]+.004; q=(2.55*s+.20*sin(a+.7+graine)+.09*sin(2*a+2.1+graine)+.04*sin(5*a))%1; b=(1-abs(2*q-1)**2.4); z=p[2]+.052-.030*s-.085*s**2.1-f**1.5*devant*(.25+.75*s)+.017*b+.004*sin(7*a+s*9)*s
            h=[v[0].z for v in(k.ray_cast(V((x,y,p[2]+.045)),V((0,0,-1)),.5) for k in B) if v[0]]; z=max(z,(max(h) if h else -9)+.007+.013*b); u=.013*b*(1-s*.5); l.append((x+sin(a)*u,y-cos(a)*u,z))
        G.append(l)
    for l in G: l[-1]=l[0]
    o=grille('foulard',G,X.foulm,False); Q=np.array(G); d=np.linalg.norm(np.diff(Q,axis=0),axis=2); bas=np.concatenate([np.cumsum(d[::-1],0)[::-1],np.zeros((1,m))]); dech_(o,np.stack([np.tile(an*.15+graine,n),bas.ravel(),np.full(n*m,9.)],1)); e=o.modifiers.new('e','SOLIDIFY'); e.thickness=.004; e.offset=-1; return coud(maille(o),A,lambda q:(lambda t:{'spine_03':t,'neck_01':1-t})(float(st(np.hypot(q[0],q[1]-p[1]),.075,.120))))
def boucle_crane(A,X,B,h=.056,mat=None):
    zc=A['mes']['zc']; y=devant_(B,.0,zc+.010); return [lie(o,A['arm'],'pelvis') for o in crane_objet(X,(0,y-.020,zc+.006),h,(0,-1,.05),mat=mat or X.os)]
# ---- le fossoyeur : capuche en loques, sac, lanterne verte, pic rouillé
def fossoyeur(X):
    matieres_morts3(X); X.bois=X.boisu; X.fer=X.rouille; X.cuirn2=X.cuirn
    A=corps_os(X); A['mes']['zc']-=.012; zc=A['mes']['zc']; B=corps_mur(A,X); O=A['squel']+feu_cage(A,X)+jupe_loques(A,X,B,bas=.560,bas2=.690,pan=.400,graine=1.,pan_x=.055)+ceinture_m(A,X,B,d=.028,langues=((150,.22),(-74,.20)))+sum((canon_cuir(A,X,c,k0=.50) for c in 'lr'),[])+jambes_m(A,X,11)+manteau_mort(A,X,cape=False,bas=1.255,pentes=((-.62,-.78),(.62,-.78)),noeud=(.0,1.440))+capuche_(A,X,X.capm,X.capm,camail=False)
    O=[o for o in O if not o.name.startswith('fibule')]
    s=_joint('besace',[boule_('sac',(0,0,-.105),.102,X.cuir,(.62,.95,1.10),3),boule_('col',(0,0,-.020),.044,X.cuirn,(.8,1.,.8),2)]+[tube('lien',[(cos(a)*.040,sin(a)*.046,-.028) for a in np.linspace(0,2*pi,13)[:-1]],.007,X.cuirn,ferme=True,res=1),tube('attache',[(0,0,-.01),(.006,0,.05)],.009,X.cuirn,res=1)]); O.append(lie(poser(s,M.Translation((-.205,.060,zc-.015))),A['arm'],'pelvis'))
    ch=_joint('lanterne',chaine([(0,0,.0),(0,0,-.055)],X.rouille2,.022,.0030)+[maille(o) if o.type!='MESH' else o for o in (poser(maille(q) if q.type!='MESH' else q,M.Translation((0,0,-.060))) for q in lanterne(X,.150))]); O.append(lie(poser(ch,M.Translation((-.165,-.120,zc-.015))),A['arm'],'pelvis')); A['O']=O; return A
# ---- l'arbalétrier : épaulières de fer, écharpe, jupe à plaques, carquois à la hanche
def plaques_jupe(A,X,B,rangs=((.0,.125,-162,162,9),(-.085,.120,-158,158,8)),mat=None,ec=.036,ouvre=26):
    """des rangs de plaques de cuir bouilli, rivetées, sous la ceinture"""
    zc=A['mes']['zc']; O=[]
    for k,(dz,l,a0,a1,n) in enumerate(rangs):
        for i in range(n):
            a=a0+(a1-a0)*(i+.5)/n
            if abs(a)<ouvre: continue
            O+=lambrequins(A,X,B,(a-90,),zh=zc-.006+dz,long_=l,dem=.052,mat=mat or X.cuir,bord=X.cuirn,ec=ec-.010*k,clou=False)
    return O
def arbaletrier_mort(X):
    matieres_morts3(X); A=corps_os(X); A['mes']['zc']-=.012; zc=A['mes']['zc']; B=corps_mur(A,X); J=jupe_loques(A,X,B,bas=.560,bas2=.690,pan=.440,graine=2.); O=A['squel']+feu_cage(A,X)+J+manteau_mort(A,X,cape=False,bas=1.275,pentes=((-.62,-.78),(.62,-.78)),noeud=(.0,1.440))[:1]+[foulard_m(A,X,B)]+[epauliere(A,X,c,X.ferplaque,k=1.02,mb=X.fer3,dome=True) for c in 'lr']; O+=plaques_jupe(A,X,B)+ceinture_m(A,X,B,d=.046,langues=())+boucle_crane(A,X,B+appui([o for o in O if o.name.startswith('pan')]))+sum((canon_cuir(A,X,c,k0=.20) for c in 'lr'),[])+jambes_m(A,X,21)
    cq=_joint('carquois',[revolution('etui',[(.001,-.150),(.040,-.150),(.044,-.135),(.050,.060),(.054,.075),(.044,.075),(.040,0),(.001,0)],X.cuirn,16)]+[revolution('cercle',[(r,z-.010),(r+.007,z-.008),(r+.007,z+.008),(r,z+.010)],X.rouille,16) for r,z in((.0435,-.120),(.0465,-.030),(.050,.055))]+[tube('trait',[(x,y,-.05),(x*1.25,y*1.25,.155+.02*sin(i*2.1))],.0050,X.boisu,res=1) for i,(x,y) in enumerate([(0,0)]+[(cos(a)*.026,sin(a)*.026) for a in np.linspace(0,2*pi,7)[:-1]])]+[boule_('plume',(x*1.25,y*1.25,.135+.02*sin(i*2.1)),.0105,X.plumem,(.9,.9,2.),1) for i,(x,y) in enumerate([(0,0)]+[(cos(a)*.026,sin(a)*.026) for a in np.linspace(0,2*pi,7)[:-1]])]) if (setattr(X,'plumem',etoffe('plumem',(.050,.040,.034),.6,ombre=(.4,.4,.4),ech=26)) or 1) else 0
    O.append(lie(poser(cq,M.Translation((-.222,.030,zc-.060))@M.Rotation(rad(12),4,'X')@M.Rotation(rad(-8),4,'Y')),A['arm'],'pelvis')); s=(X.bois,X.lame,X.or_,X.fer,getattr(X,'bronze',None)); X.bois,X.lame,X.or_,X.fer=X.boisu,X.rouille,X.rouille2,X.rouille2; A['outils']=arbalete_(X); X.bois,X.lame,X.or_,X.fer=s[:4]; A['O']=O; return A
# ---- le porte-cercueil : un couvercle de cercueil ferré au bras, la lueur entre les planches
def cercueil(X,b=-.86,h=.64):
    """le cercueil : X vers le haut, Z vers l'ennemi, 0 à la poignée ; un hexagone de vieilles planches, cadre de fer cloué, croix fleuronnée, crâne et chaînes"""
    L_=h-b; ct=[(b,.185),(b+L_*.70,.330),(h,.190)]; w=lambda x:float(np.interp(x,[c[0] for c in ct],[c[1] for c in ct])); zd,zf=-.012,.118; O=[]; dents=lambda x,g:.0016*(sin(x*61+g)+.7*sin(x*137+g*2.1)); n=7; W=.330
    for i in range(n):     # la face : des planches debout, disjointes
        y0,y1=-W+2*W*i/n+.0035,-W+2*W*(i+1)/n-.0035; g=[]
        for x in np.linspace(b+.012,h-.012,46):
            q=w(x)-.012; l=[]
            for v in np.linspace(0,1,5): y=y0+(y1-y0)*v; y+=(.0085*max(0,sin(x*7.3+i*2.1))**2+.004*max(0,sin(x*19+i))**2)*(1 if v==0 else -1 if v==1 else 0); l.append((x,float(np.clip(y+dents(x,i*1.7)*(v in(0,1)),-q,q)),zf+.004*(1-(2*v-1)**2)+.002*sin(i*2.3)))
            g.append(l)
        o=grille('planche',g,X.planchesk,False); e=o.modifiers.new('e','SOLIDIFY'); e.thickness=.016; e.offset=-1; O.append(maille(o))
    O.append(objet('lueur',[(b+.03,-.150,zf-.024),(b+L_*.70,-.300,zf-.024),(h-.03,-.160,zf-.024),(h-.03,.160,zf-.024),(b+L_*.70,.300,zf-.024),(b+.03,.150,zf-.024)],[(0,1,2,3,4,5)],X.braise_v,False))
    B_=[(b,-.185),(b+L_*.70,-.330),(h,-.190),(h,.190),(b+L_*.70,.330),(b,.185)]
    for i in range(6):     # les flancs et le cadre ferré
        (x0,y0),(x1,y1)=B_[i],B_[(i+1)%6]; g=[[(x0+(x1-x0)*t,y0+(y1-y0)*t,zd+(zf-zd)*s) for s in np.linspace(0,1,5)] for t in np.linspace(0,1,13)]; o=grille('flanc',g,X.planchesk,False); e=o.modifiers.new('e','SOLIDIFY'); e.thickness=.018; e.offset=0; O.append(maille(o)); t_=nzv((x1-x0,y1-y0,0)); m_=np.array([-t_[1],t_[0],0]); m_=m_ if m_@np.array([(b+h)/2-(x0+x1)/2,-(y0+y1)/2,0])>0 else -m_
        for z,ds in((zf+.013,.046),(zd-.004,.034)): g=[[tuple(np.array((x0,y0,z))+np.array((x1-x0,y1-y0,0))*t+m_*s+P3(0,0,c)) for s,c in((-.013,-.030*(z>.02)),(-.013,.0),(ds,.0),(ds,-.010*(z>.02)))] for t in np.linspace(0,1,9)]; o=grille('ferrure',g,X.ferplaque,False); e=o.modifiers.new('e','SOLIDIFY'); e.thickness=.007; e.offset=0; O.append(maille(o))
        l=np.hypot(x1-x0,y1-y0); O+=[boule_('clou',tuple(np.array((x0,y0,zf+.018))+np.array((x1-x0,y1-y0,0))*t+m_*.012),.0090,X.fern,(1,1,.75),1) for t in(np.arange(int(l/.085))+.5)/int(l/.085)]
    c=b+L_*.66; z=zf+.018     # la croix aux bouts en fer de lance
    def bras(p,q,l0): p,q=np.array(p),np.array(q); d=q-p; L__=np.linalg.norm(d); d/=L__; m=np.array([-d[1],d[0]]); pr=[(0,.024),(.55,.020),(.70,.026),(.76,.052),(.84,.036),(.92,.018),(1,.001)]; g=[[(*(p+d*L__*t+m*k*s),z+.012*(1-abs(s))) for s in(-1,-.5,0,.5,1)] for t,k in pr]; o=grille('croix',g,X.fer3,False); e=o.modifiers.new('e','SOLIDIFY'); e.thickness=.010; O.append(maille(o))
    bras((c,0),(c+.340,0),.34); bras((c,0),(c-.520,0),.52); bras((c,0),(c,.235),.23); bras((c,0),(c,-.235),.23); O+=crane_objet(X,(c+.012,0,z+.026),.112,(0,0,1),(1,0,0))
    for s in(-1,1): O+=chaine([(b+L_*(.44-.13*s*u)+.018*sin((u+1)*pi/2)*0-.030*(1-u*u),.300*u*(1-.10*abs(u)),zf+.024) for u in np.linspace(-1,1,25)],X.rouille2,.046,.0062); O+=[tube('anneau',[(b+L_*.62+cos(a)*.046,s*(.330+.020)+sin(a)*.010*s,.050+sin(a)*.046) for a in np.linspace(0,2*pi,21)[:-1]],.0085,X.rouille2,ferme=True,res=2)]
    for x in(-.42,.30): o=boite('barre',x-.028,x+.028,-w(x)+.02,w(x)-.02,zd-.012,zd+.010,X.boisu,.004); O.append(o)
    O.append(boite('dos',b+.03,h-.03,-.17,.17,zd-.004,zd+.004,X.planchesk,.002)); O+=[tube('poignee',[(-.085,0,-.018),(-.070,0,-.070),(.070,0,-.070),(.085,0,-.018)],.015,X.cuirn,res=2)]; return _joint('pavois',O)
def greve_m(A,X,c,mat=None,mb=None,d=.004):
    """une grève de fer mangée : elle ne couvre que le devant du tibia ; deux sangles"""
    mat=mat or X.ferplaque; mb=mb or X.fer3; k,f=(np.array(A['B'][n+c][0],float) for n in('calf_','foot_')); e=nzv(f-k); l=np.linalg.norm(f-k); av=nzv(P3(0,-1,0)-e*(P3(0,-1,0)@e)); co=np.cross(e,av); r=lambda t:.050-.012*t+.006*sin(pi*min(1,t*1.6)); G=[[tuple(k+e*l*t+(av*cos(a)*1.08+co*sin(a))*(r(t)+d+.010*max(0,cos(a))**6)+av*.010) for a in np.radians(np.linspace(-98,98,21))] for t in np.linspace(.10,.88,14)]; o=grille('greve',G,mat,False); m=o.modifiers.new('e','SOLIDIFY'); m.thickness=.005; O=[maille(o)]+[maille(tube('ourlet',G[i],.0042,mb,res=2)) for i in(0,-1)]
    g=[[tuple(k+e*l*(.02+.035*sin(b)*1.6)+(av*cos(a)*cos(b)+co*sin(a)*cos(b)*.92-e*sin(b)*.0)*.062+av*.016) for a in np.radians(np.linspace(-78,78,15))] for b in np.radians(np.linspace(-62,62,9))]; o=grille('genou',g,mat,False); m=o.modifiers.new('e','SOLIDIFY'); m.thickness=.005; O.append(maille(o)); O+=[maille(tube('sangle',[tuple(k+e*l*t+(av*cos(a)+co*sin(a))*(r(t)+d+.004)+av*.010) for a in np.linspace(0,2*pi,21)[:-1]],.0055,X.cuirn,ferme=True,res=1)) for t in(.30,.66)]; return lie(_joint('greve',O),A['arm'],'calf_'+c)
def tassette(A,X,B,c,mat=None,mb=None,a0=-64,a1=44,bas=.250,ec=.040,n=11,lames=3,pointe=.0):
    """les lames de fer qui couvrent la hanche et le haut de la cuisse"""
    mat=mat or X.ferplaque; mb=mb or X.fer3; s=1 if c=='l' else -1; zc=A['mes']['zc']; O=[]; T_=A['B']['thigh_'+c]; f=lambda q:(lambda t:{'pelvis':1-.62*t,'thigh_'+c:.62*t})(float(st(zc-q[2],.03,.20)))
    for i in range(lames):
        z0=zc-.012-bas*i/lames*.96; z1=z0-bas/lames*1.28; an=np.radians(np.linspace(a0,a1,n)); R=[max(autour_(B,(a if s>0 else pi-a),z) for z in(z0,z1,zc-.10)) for a in an]; R=np.convolve(np.r_[R[0],R,R[-1]],[.25,.5,.25],'valid'); G=[]
        for t in np.linspace(0,1,5): e=.05*0+ec+.010*i+(.022+.010*i)*t; G.append([(cos(a if s>0 else pi-a)*(r+e),sin(a if s>0 else pi-a)*(r+e),z0+(z1-z0)*t-pointe*(i==lames-1)*t*(1-abs(2*(j/(n-1))-1))) for j,(a,r) in enumerate(zip(an,R))])
        o=grille('tassette',G,mat,False); m=o.modifiers.new('e','SOLIDIFY'); m.thickness=.006; m.offset=0; q=[maille(o),maille(tube('ourlet',[g[0] for g in G]+list(G[-1])+[g[-1] for g in G[::-1]],.0048,mb,res=2))]+[boule_('rivet',tuple(np.array(G[1][j])*[1.02,1.02,1]),.0060,mb,(1,1,1),1) for j in(1,n//2,n-2)]; O.append(coud(_joint('tassette',q),A,f))
    return O
def porte_cercueil(X):
    matieres_morts3(X); X.planchesk=planches_mortes('planchesk',(.014,.012,.012),.42); A=corps_os(X); A['mes']['zc']-=.012; B=corps_mur(A,X); O=A['squel']+feu_cage(A,X)+[mante_mailles(A,X,X.maille_h,bas=1.18),jupe_m(A,B,X.maille_b,.620,ec=.012,evase=.14,amp=.016,retrait=lambda a:.05+.05*sin(a*2.3+1)),pan_mort(A,X,B,.390,X.drapp,.078,x0=.010,ec=.022),echarpe_m(A,X),foulard_m(A,X,B,graine=1.)]+[epauliere(A,X,c,X.ferplaque,k=1.12,mb=X.fer3,dome=True,pointe=.045) for c in 'lr']
    O+=ceinture_m(A,X,B,langues=((62,.20),(150,.22)))+tassette(A,X,B,'l')+tassette(A,X,B,'r')+sum((canon_cuir(A,X,c,k0=.24) for c in 'lr'),[])+[greve_m(A,X,c) for c in 'lr']+[use_lez(cape_n(A,X,X.drapc,bas=.300,l0=.20,l1=.36,frange=False)[0])]; A['outils']={'epee':epee_rouillee(X,.74,.066),'pavois':cercueil(X)}; A['O']=O; return A
# ---- le chevalier revenant : tout d'acier noir gravé de ronces, le heaume couronné, l'épée à deux mains
def acier_ronces(nom,c=(.026,.0245,.0265),fil=(.185,.170,.155),ech=.46,force=.8,rouille=.42):
    """un acier noirci où courent des ronces d'argent en relief, projetées sur les trois faces"""
    m,t,p=nt(nom); im=bpy.data.images.load(f'{S}/broderies/mor-ronces-rel.png',check_existing=True); im.colorspace_settings.name='Non-Color'; v=t.nodes.new('ShaderNodeMapping'); v.inputs['Scale'].default_value=(1/ech,)*3; L(t,repos_(t),v.inputs[0]); i=t.nodes.new('ShaderNodeTexImage'); i.image=im; i.projection='BOX'; i.projection_blend=.25; L(t,v.outputs[0],i.inputs[0]); s=t.nodes.new('ShaderNodeSeparateColor'); L(t,i.outputs[0],s.inputs[0]); h,g=s.outputs[0],s.outputs[1]
    n=bruitr(t,9,6,rug=.68); k=ramp(t,n,[(.28,tuple(x*.45 for x in c)),(.52,c),(.76,tuple(x*1.7 for x in c))]); w=plage(t,bruitr(t,17,6,rug=.74),.58,.74,0,rouille); k=mixc(t,w,k,(.150,.050,.018)); k=usure(t,k,(.30,.275,.25),.60,.512,.56); k=mixc(t,math_(t,'MULTIPLY',g,plage(t,bruitr(t,13,4,rug=.7),.30,.55,.30,.95*force)),k,fil); L(t,creuse(t,k,.030,.8,(.008,.007,.007)),p.inputs['Base Color'])
    L(t,plage(t,w,0,.4,.94,.35),p.inputs['Metallic']); L(t,plage(t,n,.3,.7,.52,.34),p.inputs['Roughness']); relief(t,p,(cellules(t,24,'SMOOTH_F1'),.28,.006),(h,.95*force,.0045)); return m
def heaume_roi(A,X):
    """le heaume : calotte à côtes, bandeau et couronne d'épines, nasal, deux joues qui ne laissent voir que les yeux et les dents"""
    q=mesures_tete(A); Rx,Ry,cy,ye=q['x']+.016,q['ry']+.018,q['cy'],q['yeux']; zb=ye+.030; h=q['zt']-zb+.030; O=[]
    def R_(a,z,e=0.): k=1-.13*float(st(ye-z,.02,.16))*max(0,cos(a)); kx=1-.17*float(st(ye-z,.03,.17)); return np.array([(Rx*kx+e)*sin(a),cy-(Ry*k+e)*cos(a),z])
    G=[]
    for b in np.linspace(0,pi/2,15): G.append([tuple(P3((Rx+.002)*cos(b)**.85*sin(a)*(1+.030*abs(sin(a*4))**8*0),cy-(Ry+.002)*cos(b)**.85*cos(a),zb+h*sin(b)**1.05)+0) for a in np.linspace(0,2*pi,65)])
    O.append(grille('timbre',G,X.grave,False))
    for a0 in np.radians((0,45,90,135,180,225,270,315)): O.append(tube('cote',[(( Rx+.004)*cos(b)**.85*sin(a0),cy-(Ry+.004)*cos(b)**.85*cos(a0),zb+h*sin(b)**1.05+.002) for b in np.linspace(.03,pi/2-.02,14)],lambda u:.0058*(1-.35*u),X.argentn,res=2))
    O.append(tube('cimier',[(0,cy,zb+h-.012),(0,cy,zb+h+.010),(0,cy+.001,zb+h+.060),(0,cy+.004,zb+h+.155)],lambda u:.0155*(1-u)**.85+.0006,X.argentn,res=3)); O.append(poser(revolution('collet',[(.001,-.004),(.026,-.004),(.028,.004),(.018,.012),(.001,.014)],X.argentn,18),M.Translation((0,cy,zb+h-.004))))
    for z0,z1,e,mt in((-.012,.030,.0065,X.grave),(-.0165,-.0105,.0095,X.argentn),(.0285,.0345,.0095,X.argentn)): O.append(grille('bandeau',[[tuple(R_(a,zb+z,e+de)) for a in np.linspace(0,2*pi,65)] for z,de in((z0,-.006),(z0,0),((z0+z1)/2,.0012),(z1,0),(z1,-.006))],mt,False))
    for i,a in enumerate(np.linspace(0,2*pi,11)[:-1]):     # les fleurons : une grande pointe, une petite
        H=.066 if i%2==0 else .040; w=.019 if i%2==0 else .014; prof=[(0,.75),(.18,1.),(.32,.62),(.44,.80),(.62,.46),(1.,.02)]; g=[]
        for t,k in prof: c=R_(a,zb+.030+H*t,.010+.020*t*t); d=P3(cos(a),sin(a),0); g.append([tuple(c+d*w*k*s+P3(sin(a),-cos(a),0)*.0035*(1-abs(s))) for s in(-1,-.5,0,.5,1)])
        o=grille('fleuron',g,X.argentn,False); e=o.modifiers.new('e','SOLIDIFY'); e.thickness=.0045; O.append(maille(o))
    # les joues : le bord de devant laisse l'œil, passe sous la pommette, puis une fente jusqu'au menton
    af=lambda z:float(np.interp(ye-z,[-.040,-.004,.012,.021,.030,.042,.075,.120,.160],[np.radians(x) for x in(57,58,54,40,22,15,14,18,25)])); zl=lambda u:ye-.158+.075*float(st(u,.12,.42))
    for s in(1,-1):
        G=[]
        for t in np.linspace(0,1,46)**1.15:
            l=[]
            for u in np.linspace(0,1,36): z=(zb+.004)+(zl(u)-(zb+.004))*t; a=af(z)+(pi-af(z))*u; l.append(tuple(R_(a,z,.0025+.004*(1-u)**3)*np.array([s,1,1])))
            G.append(l[::s])
        o=grille('joue',G,X.grave,False); e=o.modifiers.new('e','SOLIDIFY'); e.thickness=.005; e.offset=-1; O.append(maille(o)); b_=[l[0 if s>0 else -1] for l in G]+[G[-1][k] for k in (range(1,36) if s>0 else range(34,-1,-1))]; O.append(tube('ourlet_h',b_,.0042,X.argentn,res=2))
        O+=[boule_('rivet',tuple(R_(af(ye-.10)+x,ye-z,.0075)*np.array([s,1,1])),.0048,X.argentn,(1,1,1),1) for x,z in((.22,.055),(.24,.085),(.26,.115),(.75,.040),(1.2,.045))]
    G=[]
    for t in np.linspace(0,1,13): z=zb-.004-t*.078; w=np.interp(t,[0,.35,.75,.92,1],[.0165,.0105,.0150,.0110,.002]); c=R_(0,z,.0075+.011*sin(pi*min(1,t*1.1))**1.2); G.append([(c[0]+w*x,c[1]+.0095*abs(x)**1.4,z) for x in(-1,-.5,0,.5,1)])
    o=grille('nasal',G,X.grave,False); e=o.modifiers.new('e','SOLIDIFY'); e.thickness=.005; e.offset=-1; O.append(maille(o)); O.append(tube('arete',[(g[2][0],g[2][1]-.001,g[2][2]) for g in G],.0032,X.argentn,res=2))
    for s in(1,-1): O.append(tube('sourcil',[tuple(R_(s*a,zb-.012-.012*(1-a/1.0)**2+.004*sin(a*3),.0065)) for a in np.linspace(.06,1.0,9)],lambda u:.0062*(1-.4*u),X.argentn,res=2))
    O=[o if o.type=='MESH' else maille(o) for o in O]; cr=crane_objet(X,(0,cy-.006,ye-.030),.225,yeux=1.25); return [lie(_joint('casque',O),A['arm'],'head')]+[lie(o,A['arm'],'head') for o in cr]
def epee_revenant(X,l=1.42):
    """la grande épée : pommeau ciselé, fusée de deux mains, garde d'os et d'acier à tête de mort, large lame rongée ; 0 au bas de la fusée, Z vers la pointe"""
    zg=.40; O=[lame_use(X,zg+.03,l,.150,.098,ep=.0125,entailles=13,mat=X.lamev,pointe=.13,n=96,creux=.45)]; O+=[tube('gouttiere',[(s*.012,-.0125*k,zg+.10),(s*.010,-.0130*k,zg+.45),(0,-.0128*k,zg+.72)],.0026,X.argentn,res=1) for s in(-1,1) for k in(-1,1)]
    O+=[tube('fusee',[(0,0,q) for q in np.linspace(-.060,zg-.02,70)],lambda u:.0168+.0016*sin(u*150)+.0020*sin(pi*u),X.cuirn,res=2),revolution('pommeau',[(.001,-.150),(.018,-.147),(.034,-.128),(.037,-.108),(.030,-.086),(.020,-.074),(.026,-.066),(.024,-.056),(.016,-.052)],X.grave,26),revolution('virole',[(.020,zg-.036),(.027,zg-.030),(.028,zg-.012),(.022,zg-.004)],X.argentn,20)]
    for s in(-1,1): O+=[tube('bras_g',[(0,0,zg+.012),(s*.055,0,zg+.004),(s*.120,0,zg-.010),(s*.185,0,zg-.006),(s*.235,0,zg+.030)],lambda u:.0215*(1-.55*u)+.0045*sin(u*22)**2,X.fer3,res=3),boule_('bout_g',(s*.238,0,zg+.036),.019,X.fer3,(1.1,.8,1.2),2),tube('ergot',[(s*.105,0,zg+.004),(s*.118,0,zg+.052),(s*.098,0,zg+.102)],lambda u:.0120*(1-u)+.0008,X.fer3,res=2),tube('ergot2',[(s*.055,0,zg+.010),(s*.074,0,zg+.075),(s*.052,0,zg+.140)],lambda u:.0130*(1-u)+.0008,X.argentn,res=2)]
    for k in(-1,1): O+=crane_objet(X,(0,.020*k,zg+.026),.098,(0,k,0),(0,0,-1),mat=X.osacier)
    return _joint('pic',O)
def plaque_membre(A,X,c,os,k0,k1,r0,r1,d,mat,mb,groupes=None,nom='plaque_m',arete=.0,n=9,ph=180,bomb=.0,pointe=0.):
    """un canon d'acier autour d'un os (de k0 à k1 de sa longueur), arête devant, ourlets clairs"""
    p,q=(np.array(x,float) for x in A['B'][os+c][:2]); e=nzv(q-p); l=np.linalg.norm(q-p); av=nzv(P3(0,-1,0)-e*(P3(0,-1,0)@e)); co=np.cross(e,av); G=[]
    for t in np.linspace(0,1,n): r=r0+(r1-r0)*t+bomb*sin(pi*t)+d; G.append([tuple(p+e*l*(k0+(k1-k0)*t)-e*pointe*max(0,cos(a))**3*(1-t)+(av*cos(a)+co*sin(a))*(r+arete*max(0,cos(a))**14)) for a in np.radians(np.linspace(-ph,ph,49))])
    o=grille(nom,G,mat,False); m=o.modifiers.new('e','SOLIDIFY'); m.thickness=.005; m.offset=0; O=[maille(o)]+[maille(tube('ourlet_m',G[i],.0046,mb,res=2)) for i in(0,-1)]; return lie(_joint(nom,O),A['arm'],os+c)
def matieres_revenant(X):
    matieres_morts3(X); X.grave=acier_ronces('grave'); X.gravel=acier_ronces('gravel',ech=.30); X.argentn=metal_('argent_m',(.42,.395,.365),.36,.45,patine=(.055,.045,.040),martele=.25,vieux=1.4); X.osacier=metal_('os_acier',(.50,.40,.30),.40,.45,patine=(.080,.045,.025),martele=.25,vieux=1.3); X.lamev=rouille_('lamev',(.140,.132,.125),.62,rug=.42,martele=.12,use=.10); X.maille_n=mailles_n('maille_n',(.105,.098,.094),pas=.0150 if FIN else .032,manche=True); X.cheveuxg=poil_('cheveux_g',(.42,.40,.37)); return X
def armure_noire(A,X,tassettes=True):
    """le harnois complet : haubert, cuirasse à arête, gorgerin, épaulières à lames et à pointes, bras, gantelets, cuissots, genouillères, grèves, solerets"""
    B_=A['B']; dz=A['dz']; zc=A['mes']['zc']; arm=A['arm']; O=[peau(A,'mailles',lambda C,D:(tors_(D)+bras_(D)+jambe_(D)>.55)&(C[:,2]>.20)&(D['head']<.4),X.maille_n,.010,1,.0,[((0,0,1.555+dz),(0,-.35,-1))],groupes=('helper-tights',))]
    c=peau(A,'cuirasse',lambda C,D:(tors_(D)>.45)&(C[:,2]>1.02+dz),X.grave,lambda Q:.030+.022*st(-Q[:,1],.02,.12)*np.exp(-((Q[:,2]-1.26-dz)/.12)**2)+.016*np.exp(-(Q[:,0]/.016)**2)*st(-Q[:,1],.02,.10),1,.012,[((k*.186*A['kx'],0,1.36+dz),(-k,0,.12)) for k in(1,-1)]+[((0,0,1.488+dz),(0,-.42,-1)),((0,0,1.045+dz),(0,0,1))],lisse=5,groupes=('helper-tights',)); O.append(c); bv=arbre(c)
    O+=[bande(A,'filet-col',(0,-.02,1.468+dz),(0,-.42,-1),.020,X.argentn,.050,lambda C,D:(tors_(D)>.4)&(C[:,2]>1.34+dz)&(np.abs(C[:,0])<.19),epais=.008,lisse=4),bande(A,'gorgerin',(0,0,1.535+dz),(0,-.30,1),.070,X.gravel,.018,lambda C,D:(D['neck_01']+D['head']+D['spine_03']>.5)&(C[:,2]>1.42+dz)&(np.abs(C[:,0])<.13),epais=.008,lisse=6)]
    for s in(1,-1): O.append(lie(maille(tube('nervure',sur(bv,[(s*.018,0,1.120+dz),(s*.060,0,1.220+dz),(s*.120,0,1.300+dz),(s*.158,0,1.395+dz)],.004),lambda u:.0062*(1-.3*u),X.argentn,res=2)),arm,'spine_03'))
    O.append(lie(maille(tube('arete_c',sur(bv,[(0,0,z+dz) for z in np.linspace(1.065,1.440,9)],.002),.0056,X.argentn,res=2)),arm,'spine_03'))
    for i,(z,e) in enumerate(((1.015,.034),(.975,.038))): O.append(peau(A,'faude',lambda C,D:C[:,2]>.5,X.grave,e,1,.008,[((0,0,z-.030+dz*.5),(0,0,1)),((0,0,z+.034+dz*.5),(0,0,-1))],forme=jupe_(zc,.0,.10),groupes=('helper-skirt',)))
    for c_ in 'lr':
        O.append(epauliere(A,X,c_,X.grave,k=1.52,mb=X.argentn,dome=True,pointe=.085)); O+=[plaque_membre(A,X,c_,'upperarm_',.52,.86,.056,.052,.006,X.gravel,X.argentn,nom='brassal'),plaque_membre(A,X,c_,'lowerarm_',.10,.92,.056,.040,.006,X.gravel,X.argentn,nom='avantbras_f',arete=.006,bomb=.006)]
        p=np.array(B_['lowerarm_'+c_][0],float); e=nzv(np.array(B_['lowerarm_'+c_][1],float)-p); O.append(lie(boule_('cubitiere',tuple(p+P3(0,.012,0)),.066,X.gravel,(.95,1.,.95),4),arm,'lowerarm_'+c_)); O.append(lie(maille(tube('pointe_c',[tuple(p+P3(0,.060,0)),tuple(p+P3(0,.105,.012)),tuple(p+P3(0,.150,.034))],lambda u:.0150*(1-u)+.0008,X.argentn,res=2)),arm,'lowerarm_'+c_))
        O+=[plaque_membre(A,X,c_,'thigh_',.30,.84,.100,.078,.006,X.grave,X.argentn,nom='cuissot',arete=.007),plaque_membre(A,X,c_,'calf_',.12,.92,.074,.052,.004,X.grave,X.argentn,nom='greve_r',arete=.010,bomb=.008)]
        k=np.array(B_['calf_'+c_][0],float); g=[]     # la genouillère : un bouclier en losange, relevé d'une arête, un petit aileron dehors
        for t in np.linspace(0,1,15): z=.118*(1-t)-.100*t; w=np.interp(t,[0,.12,.42,.62,1],[.10,.50,1.,.92,.12]); g.append([tuple(k+P3(sin(a*w*1.25)*.082,-.012-cos(a*w*1.25)*(.080+.014*sin(pi*t))-.016*max(0,cos(a*2.2))**10*sin(pi*t),z)) for a in np.linspace(-1.35,1.35,25)])
        o=grille('genou_r',g,X.gravel,False); m=o.modifiers.new('e','SOLIDIFY'); m.thickness=.006; O.append(lie(_joint('genou_r',[maille(o),maille(tube('ourlet_g',[l[0] for l in g]+list(g[-1])+[l[-1] for l in g[::-1]]+list(g[0][::-1]),.0050,X.argentn,ferme=True,res=2)),maille(tube('arete_g',[(l[12][0],l[12][1]-.002,l[12][2]) for l in g],.0050,X.argentn,res=2)),maille(tube('pointe_g',[tuple(k+P3(0,-.100,.010)),tuple(k+P3(0,-.124,.014)),tuple(k+P3(0,-.150,.026))],lambda u:.0125*(1-u)+.0008,X.argentn,res=2))]),arm,'calf_'+c_))
    O+=[peau(A,'gantelets',lambda C,D:mains_(D)>.30,X.gravel,.0055,1,.004,groupes=('body',)),peau(A,'solerets',lambda C,D:(D['foot_l']+D['foot_r']+D['ball_l']+D['ball_r']>.5)&(C[:,2]<.14),X.grave,.016,1,.0,forme=sol_,groupes=('helper-tights',))]
    for y,z,n in((-.030,.098,(0,.62,.78)),(-.062,.082,(0,.72,.69)),(-.096,.066,(0,.80,.60)),(-.130,.054,(0,.85,.52)),(-.162,.044,(0,.88,.47))): O.append(bande(A,'lame-pied',(0,y,z),n,.013,X.argentn,.021,lambda C,D:C[:,2]<.18,groupes=('helper-tights',),epais=.005))
    O.append(bande(A,'semelle',(0,0,.008),(0,0,1),.034,X.semelle,.018,lambda C,D:C[:,2]<.10,epais=.0,forme=sol_)); return O
def corps_revenant(X,m=1.10,p=.62):
    A=anatomie(m,p,.72,sexe='male'); grossir(A,'head',1.10); [grossir(A,'hand_'+c,1.22) for c in 'lr']; A['tete']=1.10; visages.prend(A,'nor-guerrier'); A['vis']['nue']=False; squelette(A); B=A['B']; A['mes']=dict(ep=B['upperarm_l'][0][2],zc=float(B['spine_01'][0][2])+.030,po=float(B['spine_03'][0][2])); A['dz']=float(B['upperarm_l'][0][2])-1.401; A['kx']=.55+.45*float(B['upperarm_l'][0][0])/.204; A['kz']=float(B['calf_l'][0][2])/JAMBE; return A
def revenant(X):
    matieres_revenant(X); A=corps_revenant(X); B=corps_mur(A,X); O=armure_noire(A,X); B2=B+appui([o for o in O if o.name.startswith(('faude','cuissot'))]); J=[jupe_m(A,B,X.maille_b,.640,ec=.016,evase=.12,amp=.014,retrait=lambda a:.04+.04*sin(a*2.3+1))]; O+=J+[pan_mort(A,X,B2,.360,X.drapp,.082,x0=.0,ec=.030)]
    for c in 'lr': O+=tassette(A,X,B2,c,X.grave,X.argentn,a0=-70,a1=58,bas=.340,ec=.030,n=17,lames=2,pointe=.060)
    O+=ceinture_m(A,X,B2,d=.050,langues=())+boucle_crane(A,X,B2,.070,mat=X.osacier)+[use_lez(cape_n(A,X,X.drapc,bas=.170,l0=.225,l1=.46,y1=.300,frange=False)[0])]+heaume_roi(A,X)
    O+=[longs(A,X,X.cheveuxg,long=.27,zone=lambda a,e:(e<12)&(np.abs(a)>58)&(e>-32),n=900 if FIN else 190,front=74,fin_=-30,dehors=.050,onde=.012,ecart=.012,monte=.004)]; A['outils']={'pic':epee_revenant(X)}; A['O']=O; return A
