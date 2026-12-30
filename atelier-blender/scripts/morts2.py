# morts2.py : l'armée des Morts-vivants, habillée d'après la planche des cinq tenues : mailles et cuirs en lambeaux, bleu du camp brodé d'or fané, fer rouillé.
from morts import *; from boreens import _joint,_devant,_brode,_tour
from morts_matieres import dechire_,sale_,rouille_,dech_
from boreens2 import lez_,lisieres,mantelet_n,cape_n,au_flanc
from couture import distance,contours
from mages2 import bas_
BLEU_M=(.0088,.036,.160) if FIN else (.010,.060,.310)   # le bleu du camp, passé et sali
def drap_mort(nom,c=BLEU_M,galon=True,pan=False,l=.050,cote=.044,marge=.040,**k):
    """la laine bleue du camp, ourlée de ronces d'or, déchirée"""
    m=feutre_(etoffe(nom,c,1.25,ombre=(.26,.28,.40),ech=10,rug=.96),.7)
    if galon: lisieres(m,l=l,cote=cote,marge=marge,f='mor-galon')
    if pan: borde_uv(m,'mor-pan')
    return dechire_(sale_(m,.66,(.034,.026,.024)),**k)
def matieres_soldats(X):
    matieres_morts(X); X.rouille=rouille_('rouille'); X.rouille2=rouille_('rouille2',(.085,.078,.075),1.35); X.fern=rouille_('fern',(.16,.15,.145),.55); X.lamer=rouille_('lamer',(.24,.225,.215),1.05,rug=.42,martele=.12); X.bronze=metal_('bronze_m',(.36,.23,.095),.40,.5,patine=(.060,.040,.020),martele=.3,vieux=1.3)
    c=lambda n,k,**d:dechire_(sale_(cuir_(n,tuple(x*k for x in(.105,.056,.032)),.68,.75),.6),**d) if d else sale_(cuir_(n,tuple(x*k for x in(.105,.056,.032)),.68,.75),.6)
    X.cuir=c('cuir_m',1.); X.cuirn=c('cuirn_m',.55); X.cuirb=X.cuir; X.cuir_d=c('cuir_d',.85,prof=.050,bande_=.040,trous=.6,graine=2.,effile=.5); X.cuir_g=c('cuir_g',1.05,prof=.007,bande_=.030,trous=.0,graine=5.,effile=.25); X.bandage=dechire_(sale_(etoffe('bandage',(.098,.066,.044),1.2,ombre=(.35,.33,.32),ech=14,rug=.95),.7),prof=.005,bande_=.030,trous=.0,graine=8.,effile=.25)
    def ma(n,**d): m=mailles_n(n,(.215,.195,.180),pas=.0165 if FIN else .034,manche=True); t=m.node_tree; p=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED'); b=p.inputs['Base Color']; av=b.links[0].from_socket; r=plage(t,bruitr(t,11,6,rug=.72),.50,.66,0,.80); L(t,mixc(t,r,av,mixc(t,1.,av,(3.4,1.25,.55),'MULTIPLY')),b); L(t,plage(t,r,0,1,.80,.25),p.inputs['Metallic']); return dechire_(m,**d)
    X.maille_h=ma('maille_h',prof=.115,bande_=.062,trous=.9,graine=1.,effile=1.2); X.maille_b=ma('maille_b',prof=.150,bande_=.070,trous=1.,graine=3.,effile=1.2)
    X.boisu=bois_('boisu',(.085,.040,.022),.80,1.); X.equipe=[]; return X
# ---- outils de coupe
def corps_mur(A,X):
    """le corps (invisible) sur lequel les habits sont coupés"""
    o=peau(A,'gabarit',lambda C,D:(bras_(D)+mains_(D)<.3)&(C[:,2]>-1),X.os,0.,0); B=appui([o]); bpy.data.objects.remove(o); return B
def franc(o,libre,u=None):
    """mesure sur la pièce o la distance aux bords libres (ceux qui s'effilochent) et la range pour dechire_"""
    Q=np.array([v.co for v in o.data.vertices]); g=[i for c in contours(o) for i in c if libre(Q[i])]; d=distance(o.data,g)[0] if g else np.full(len(Q),9.); d=np.where(np.isfinite(d),d,9.); a=np.arctan2(Q[:,0],-Q[:,1]); return dech_(o,np.stack([(a*.24+Q[:,2]*.9 if u is None else u(Q))+5,d,np.full(len(Q),9.)],1))
def jupe_m(A,B,mat,bas,haut=None,ec=.020,evase=.10,amp=.018,np_=9,de=0.,a_=None,nom='jupe',n=15,m=84,retrait=lambda a:0.):
    """une jupe fermée (ou ouverte de a_ à a_) coupée en rond sur le corps ; retrait(angle) : de combien elle est raccourcie là"""
    zc=A['mes']['zc']; haut=haut or zc+.052; Z=np.linspace(haut,bas,n); ferme=a_ is None; an=np.linspace(0,2*pi,m+1)[:-1] if ferme else np.linspace(*a_,m); R0=np.array([[autour_(B,a-pi/2,z,(0,.0)) for a in an] for z in Z])
    if ferme: R0=(R0+np.roll(R0,1,1)+np.roll(R0,-1,1))/3
    R1=np.maximum.accumulate(np.where(Z[:,None]<zc+.03,R0,0),0); R1=np.where(Z[:,None]<zc+.03,R1,R0); G=[];Q=[];U=[]
    for i,z in enumerate(Z):
        k=max(0,(haut-z)/(haut-bas)); l=[]
        for j,a in enumerate(an): r=(R1[i,j]+ec)*(1-.16*float(st(z,zc+.022,zc+.055)))+k*(evase*.45+amp*sin(a*np_+de)+amp*.5*sin(a*(np_*1.7+.3)+1.3+de)); l.append((sin(a)*r,-cos(a)*r,z)); Q.append((a*.19,max(z-bas-retrait(a),-.2),9. if ferme else min(a-a_[0],a_[1]-a)*.19)); U.append((a*.17,z))
        G.append(l)
    b_=bas_(A); po=lambda q:b_(np.array([q[0]*.92,q[1]*.92,q[2]]))
    if ferme: from pretresse import drape_ferme; o=drape_ferme(A,nom,G,mat,po,.006)
    else: o=drape(A,nom,G,mat,po,.006)
    return bro_(dech_(o,Q),U)
def pan_mort(A,X,B,bas,mat,w=.082,x0=0.,ec=.040,**k):
    o=pan_brode(A,X,B,bas,mat,w,x0=x0,ec=ec,evase=.22,n=11,m=26,**k); zh=k.get('zh') or A['mes']['zc']-.002; n,m=11,26; return dech_(o,[(j/(n-1)*w*2+x0*3,(zh-bas)*(1-i/(m-1)),min(j,n-1-j)/(n-1)*w*2) for i in range(m) for j in range(n)])
def mante_mailles(A,X,mat,bas=1.215,dos=1.12,bras=.335,ouvre=(.045,.115),d=.026,nom='mantelet'):
    """les restes d'un haubert sur les épaules : ouverts devant sur les côtes, en lambeaux tout autour"""
    dz,kx=A['dz'],A['kx']; bas+=dz; dos+=dz; bras*=kx; C=[((0,0,bas),(0,-.14,1),lambda q:q.y<.02),((0,0,dos),(0,.10,1),lambda q:q.y>=.02),((0,0,1.505+dz),(0,-.48,-1))]+[((k*bras,0,1.36+dz),(-k,0,.55)) for k in(1,-1)]
    x0,x1=ouvre[0]*kx,ouvre[1]*kx; z1=1.46+dz
    for s in(1,-1): t=nzv(P3(s*(x1-x0),0,-(z1-bas))); C.append(((s*x0,0,z1),(s*abs(t[2]),0,abs(t[0])),(lambda s:lambda q:(q.y<.0)and(q.x*s>=-.002))(s)))
    o=peau(A,nom,lambda C_,D:(tors_(D)+D['upperarm_l']+D['upperarm_r']>.4)&(C_[:,2]>1.05+dz)&(D['head']<.2),mat,lambda Q:d+.014*st(np.abs(Q[:,0]),.09,.20)+.008*np.sin(np.arctan2(Q[:,0],-Q[:,1])*11),1,.006,C,lisse=4,groupes=('helper-tights',)); Q=np.array([v.co for v in o.data.vertices]); c=[l for l in contours(o)]
    cou=lambda q:q[2]>1.425+dz and abs(q[0])<.105*kx; franc(o,lambda q:not cou(q)); r=np.hypot(Q[:,0],Q[:,1]); a=np.arctan2(Q[:,0],-Q[:,1]); return bro_(o,np.stack([a*.20,Q[:,2]*.75-r*.85],1))
def epauliere(A,X,c='l',mat=None,k=1.,bord=True,pointe=0.):
    """trois lames de fer rouillé qui se recouvrent sur l'épaule, la première relevée au col"""
    mat=mat or X.rouille; p,q=[np.array(x,float) for x in A['B']['upperarm_'+c][:2]]; l=np.linalg.norm(q-p); e=(q-p)/l; s=1 if c=='l' else -1; h=nzv(P3(s*.55,-.10,.80)); h=nzv(h-e*(h@e)); w=np.cross(e,h); O=[]; dz=P3(0,0,.012)
    def lame_(s0,s1,r0,r1,ph,bomb,rel=0.,ondule=.0,g=0):
        G=[]
        for i in range(9):
            t=i/8; x=s0+(s1-s0)*t; r=r0+(r1-r0)*t+bomb*sin(pi*t)+rel*(1-t)**6; f=ph*(1-.10*(2*t-1)**2); G.append([tuple(p+dz+e*x*k+(h*cos(a)*1.06+w*sin(a)*1.0)*(r*k)*(1+.018*sin(a*3+g))) for a in np.radians(np.linspace(-f,f,29))])
        o=grille('plaque_e',G,mat,False); m=o.modifiers.new('e','SOLIDIFY'); m.thickness=.0045; m.offset=0; O.append(maille(o))
        for i in((0,8) if bord else(8,)): O.append(maille(tube('ourlet_e',G[i],.0046 if i else .0040,X.fern,res=2)))
        for a in(-ph*.86,-ph*.3,ph*.3,ph*.86): j=int(round((a+ph)/(2*ph)*28)); O.append(boule_('rivet',tuple(np.array(G[7][j])+(h*cos(rad(a))+w*sin(rad(a)))*.003),.0062*k,X.fern,(1,1,1),2))
    lame_(-.070,.062,.052,.092,88,.020,.026,g=1); lame_(.040,.108,.080,.089,80,.006,g=2); lame_(.088,.150,.076,.083,72,.006,g=3)
    o=_joint('epauliere',[x if x.type=='MESH' else maille(x) for x in O]); b=e@P3(0,0,1); f=lambda q:(lambda t:{'upperarm_'+c:.25+.75*t,'clavicle_'+c:.75*(1-t)})(float(st((np.array(q)-p)@e,-.03,.09))); return coud(o,A,f)
def canon_cuir(A,X,c='l',k0=.34,k1=.96,d=.008,nom='brassard'):
    """un canon d'avant-bras en vieux cuir, trois sangles, les bords mangés"""
    g=bras_av(c); p,e,l=avantbras(A,c,k0,k1); o=bande(A,nom,p,e,l,X.cuir_g,lambda Q:d+.010*st(-((Q-p)@e),0,l*.5)+plis(Q,30,.005),g,groupes=('body',),epais=.005); Q=np.array([v.co for v in o.data.vertices])-p; a=np.arctan2(Q@nzv(np.cross(e,P3(0,0,1))),Q@nzv(np.cross(e,np.cross(e,P3(0,0,1))))); x=np.abs(Q@e); dech_(o,np.stack([a*.045,l/2-x,np.full(len(Q),9.)],1)); return [o]+[bande(A,'sangle-b',p+e*l*k,nzv(e+P3(0,.12*s,.05)),.013,X.cuirn,lambda Q,k=k:d+.0065+.010*st(-((Q-p)@e),0,l*.5),g,groupes=('body',),epais=.005) for k,s in((-.30,1),(.02,-1),(.31,1))]
def bandages(A,X,zs,d=-.003,larg=.044,c=None,mat=None,graine=1):
    """des bandes de toile et de cuir enroulées de travers autour des tibias"""
    R=np.random.default_rng(graine); O=[]
    for i,z in enumerate(zs):
        z=z*A['kz']; s=(-1)**i; n=nzv(P3(s*R.uniform(.10,.62),R.uniform(-.30,.30),1)); dd=d+R.uniform(-.003,.008); w=larg*R.uniform(.7,1.3)
        for q in(c or 'lr'):
            x=np.array(A['B']['calf_'+q][0]); y=np.array(A['B']['calf_'+q][1]); t=(z-y[2])/(x[2]-y[2]); p=y+(x-y)*t; o=bande(A,'bandage',p,n,w,mat or(X.cuir_g if i%3==1 else X.bandage),dd,(lambda q:lambda C,D:D['calf_'+q]+D['foot_'+q]+D['thigh_'+q]>.5)(q),groupes=('body',),epais=.004); Q=np.array([v.co for v in o.data.vertices])-p; dech_(o,np.stack([np.arctan2(Q[:,0],Q[:,1])*.05+i,w/2-np.abs(Q@n),np.full(len(Q),9.)],1)); O.append(o)
    return O
def ceinture_m(A,X,B,d=.020,larg=.052,langues=((-28,.27),(16,.21),(-74,.24),(62,.20),(150,.23),(-140,.26))):
    """deux ceintures de cuir croisées, la boucle de fer, des langues inégales qui pendent"""
    zc=A['mes']['zc']; gd=lambda C,D:(C[:,2]>zc-.16)&(C[:,2]<zc+.16)&(np.abs(C[:,0])<.30); O=[bande(A,'ceinture',(0,0,zc+.012),(.05,.05,1),larg,X.cuir,d,gd,epais=.010,lisse=1),bande(A,'ceinture2',(0,0,zc-.022),(-.16,.05,1),.034,X.cuirn,d+.011,gd,epais=.008,lisse=1)]; O+=clous_(A,X,O[0],20,(.22,.78),.0050,X.fern)+clous_(A,X,O[1],14,(.5,),.0058,X.bronze); y=_devant(O[0],zc+.012)
    b=_joint('boucle',[maille(tube('b',[(x,0,z) for x,z in((-.026,-.022),(-.030,0),(-.026,.022),(0,.026),(.026,.022),(.030,0),(.026,-.022),(0,-.026))],.0052,X.fern,ferme=True,res=2)),maille(tube('b',[(-.028,-.004,0),(.020,-.007,0),(.034,-.002,0)],.0040,X.fern,res=2))]); O.append(lie(poser(b,M.Translation((.012,y-.010,zc+.012))),A['arm'],'pelvis')); Bc=B+appui(O[:1])
    for g,l in langues: O+=lambrequins(A,X,Bc,(g-90,),zh=zc-.008,long_=l,dem=.017,mat=X.cuir,bord=X.cuirn,ec=.012,clou=False)
    return O
# ---- armes
def lame_use(X,z0,z1,w0,w1,ep=.011,graine=3,entailles=9,mat=None,pointe=.10,n=64):
    """une lame à arête, mangée d'entailles sur ses deux fils"""
    R=np.random.default_rng(graine); Z=np.linspace(z0,z1,n); t=(Z-z0)/(z1-z0); W=(w0+(w1-w0)*t)*np.where(t>1-pointe,np.clip((1-t)/pointe,0,1)**.72,1); E=np.zeros((2,n))
    for s in(0,1):
        for c in R.uniform(.06,.96,entailles): E[s]=np.maximum(E[s],R.uniform(.05,.26)*np.clip(1-np.abs(t-c)/R.uniform(.008,.020),0,1))
        E[s]+=.035*np.abs(np.interp(np.arange(n),np.arange(0,n+4,4),R.normal(0,1,len(np.arange(0,n+4,4)))))
    vs=[];sec=((1,0,0),(.62,1,0),(.16,1.25,0),(0,.85,0),(-.16,1.25,0),(-.62,1,0),(-1,0,1),(-.62,-1,0),(-.16,-1.25,0),(0,-.85,0),(.16,-1.25,0),(.62,-1,0)); k=len(sec)
    for i,z in enumerate(Z):
        for x,y,_ in sec: q=1-E[0 if x>0 else 1,i]*min(1,abs(x)*1.2); vs.append((W[i]/2*x*q,ep/2*y*(.35+.65*min(1,W[i]/w0)),z))
    vs+=[(0,0,z0),(0,0,z1+.002)]; a,b=len(vs)-2,len(vs)-1; return objet('fer',vs,[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(n-1) for j in range(k)]+[(a,(j+1)%k,j) for j in range(k)]+[(b,(n-1)*k+j,(n-1)*k+(j+1)%k) for j in range(k)],mat or X.lamer,False)
def epee_rouillee(X,l=.82,w=.070):
    O=[lame_use(X,.062,l,w,w*.80,pointe=.13),tube('garde',[(-.112,0,.052),(-.095,0,.050),(0,0,.050),(.095,0,.050),(.112,0,.052)],lambda u:.0125+.0050*abs(2*u-1)**5,X.rouille2,res=3),boite('ecusson',-.024,.024,-.017,.017,.034,.074,X.rouille2,.007),tube('fusee',[(0,0,q) for q in np.linspace(-.070,.040,22)],lambda u:.0150+.0012*sin(u*70),X.cuirn,res=2),revolution('pommeau',[(.001,-.116),(.017,-.112),(.024,-.098),(.021,-.082),(.013,-.072)],X.rouille2,18)]; return _joint('epee',O)
def bouclier_fendu(X,r=.375):
    """le rond de vieilles planches : une grande fente, des bouts cassés, le cercle rouillé, ce qui reste de la peinture du camp ; normale +Z, haut +X"""
    O=[]; n=7; R=np.random.default_rng(11); b=lambda x,y:.026*(1-(x*x+y*y)/r**2); lim=[-r+2*r*i/n for i in range(n+1)]; dents=lambda x,g,a:a*(sin(x*61+g)+.7*sin(x*137+g*2.1)+.5*sin(x*289+g*3.3)); fente=lambda x:.0025+.016*max(0,1-((x+.02)/.27)**2)**1.5+.004*abs(sin(x*23))
    for i in range(n):
        h=R.uniform(-.003,.003); j=R.uniform(.0012,.0035); c0,c1=R.uniform(.90,1.,2); c1=.70 if i==2 else c1; c0=.78 if i==5 else c0; g=[]; nx=60
        for u in np.linspace(0,1,7):
            y=lim[i]+(lim[i+1]-lim[i])*u; f=max(r*r*.985-min(abs(lim[i]),abs(lim[i+1]),key=lambda q:-q)**2*.0-y*y,0)**.5; xs=np.linspace(-f*c0-dents(y,i,.006)*(c0<.9),f*c1+dents(y,i+4,.007)*(c1<.9),nx); l=[]
            for x in xs:
                yy=y+(j+dents(x,i*1.7,.0009))*(1 if u==0 else -1 if u==1 else 0)
                if i==3 and u==1: yy-=fente(x)*.9
                if i==4 and u==0: yy+=fente(x)*.5
                l.append((x,yy,b(x,y)+.010+h))
            g.append(l)
        if i in(3,4):   # la fente mord sur toute la planche : les rangs se resserrent
            G_=np.array(g); y0,y1=G_[0,:,1],G_[-1,:,1]; [G_.__setitem__((k_,slice(None),1),y0+(y1-y0)*k_/6) for k_ in range(7)]; g=[[tuple(p) for p in l] for l in G_]
        o=grille('planche',g,X.planchesm,False); e=o.modifiers.new('e','SOLIDIFY'); e.thickness=.015; e.offset=-1; O.append(maille(o))
    O+=[revolution('cercle',[(r*.915,.010),(r*.925,.022),(r*1.00,.020),(r*1.026,.009),(r*1.024,-.013),(r*.99,-.019),(r*.93,-.013)],X.rouille,72)]+[boule_('clou',(r*.965*cos(a),r*.965*sin(a),.021),.0082,X.fern,(1,1,.75),2) for a in np.linspace(0,2*pi,23)[:-1]]
    O+=[revolution('umbo',[(.100,.030),(.102,.040),(.082,.043),(.074,.052),(.066,.074),(.046,.093),(.020,.101),(.001,.103)],X.rouille2,36)]+[boule_('clou',(.091*cos(a),.091*sin(a),.043),.0066,X.fern,(1,1,.7),1) for a in np.linspace(0,2*pi,7)[:-1]]
    for x in(-.20,.20): t=[[(x+s,y,b(x,y)-.0135) for s in(-.022,.022)] for y in np.linspace(-(r*r*.86-x*x)**.5,(r*r*.86-x*x)**.5,9)]; o=grille('traverse',t,X.boisu,False); e=o.modifiers.new('e','SOLIDIFY'); e.thickness=.014; O.append(maille(o))     # les barres du dos : c'est elles qui tiennent les planches
    O+=[tube('poignee',[(-.085,0,.004),(-.070,0,-.058),(.070,0,-.058),(.085,0,.004)],.014,X.cuirn,res=2),tube('enarme',[(-.060,.150,.004),(-.055,.150,-.075),(0,.150,-.100),(.055,.150,-.075),(.060,.150,.004)],.016,X.cuirn,res=2)]; return _joint('bouclier',O)
def planches_mortes(nom='planchesm',c=BLEU_M):
    """du vieux chêne gris et noirci ; la peinture du camp n'y tient plus que par plaques"""
    m,t,p=nt(nom); fil=bruitr(t,30,6,(.09,1.,1.),.70); gros=bruitr(t,6.5,5,(.4,1,1),.65); bo=ramp(t,fil,[(.28,(.018,.010,.007)),(.46,(.072,.037,.022)),(.60,(.140,.076,.045)),(.76,(.235,.150,.100))]); bo=mixc(t,plage(t,gros,.46,.66,0,.65),bo,(.050,.034,.026)); us=math_(t,'ADD',math_(t,'MULTIPLY',bruitr(t,8.5,6,(.34,1.,1.),.72),.70),math_(t,'MULTIPLY',fil,.30)); pe=ramp(t,fil,[(.30,tuple(x*.28 for x in c)),(.60,tuple(x*.75 for x in c)),(.78,tuple(min(1,x*1.2+.006) for x in c))])
    k=mixc(t,plage(t,us,.445,.485,1.,0),bo,pe); L(t,creuse(t,k,.03,.8,(.010,.007,.005)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.88; relief(t,p,(fil,.95,.0050),(plage(t,us,.445,.485,1.,0),.5,.0012)); return m
# ---- le soldat : mailles sur les côtes, une épaulière, l'épée ébréchée, le rond fendu
def soldat_mort(X):
    matieres_soldats(X); X.planchesm=planches_mortes(); X.drapm=drap_mort('drapm',galon=False,pan=True,prof=.105,bande_=.050,trous=1.,cote=.020,graine=4.); X.equipe=[X.drapm,X.planchesm]
    A=corps_os(X); A['mes']['zc']-=.012; B=corps_mur(A,X); O=A['squel']+[mante_mailles(A,X,X.maille_h),epauliere(A,X,'l'),jupe_m(A,B,X.maille_b,.655,ec=.012,evase=.14,amp=.016,retrait=lambda a:.055+.05*sin(a*2.3+1)),pan_mort(A,X,B,.455,X.drapm,.074,x0=.018,ec=.018)]
    O+=ceinture_m(A,X,B)+[besace_n(A,X,x=-.185,y=.005,z=-.090,k=.80)[0]]+sum((canon_cuir(A,X,c) for c in 'lr'),[])+bandages(A,X,(.262,.286,.312,.334,.360,.386))+bandages(A,X,(.100,.122,.146),graine=4,larg=.030); A['outils']={'epee':epee_rouillee(X),'bouclier':bouclier_fendu(X)}; A['O']=O; return A
