# morts2.py : l'armée des Morts-vivants, habillée d'après la planche des cinq tenues : mailles et cuirs en lambeaux, bleu du camp brodé d'or fané, fer rouillé.
from morts import *; from boreens import _joint,_devant,_brode,_tour
from morts_matieres import dechire_,sale_,rouille_,dech_,feu_,fumee_
from boreens2 import lez_,lisieres,mantelet_n,cape_n,au_flanc
from couture import distance,contours
from mages2 import bas_,capuche_
from cavaliers import carquois_
from tenues2 import arc_
BLEU_M=(.0066,.0235,.098) if FIN else (.010,.060,.310)   # le bleu du camp, passé et sali
def drap_mort(nom,c=BLEU_M,galon=True,pan=False,l=.050,cote=.044,marge=.040,**k):
    """la laine bleue du camp, ourlée de ronces d'or, déchirée"""
    m=feutre_(etoffe(nom,c,1.25,ombre=(.26,.28,.40),ech=10,rug=.96),.7)
    if galon: lisieres(m,l=l,cote=cote,marge=marge,f='mor-galon')
    if pan: borde_uv(m,'mor-pan')
    return dechire_(sale_(m,.66,(.034,.026,.024)),**k)
def matieres_soldats(X):
    matieres_morts(X); X.rouille=rouille_('rouille'); X.rouille2=rouille_('rouille2',(.085,.078,.075),1.35); X.fern=rouille_('fern',(.16,.15,.145),.55); X.lamer=rouille_('lamer',(.24,.225,.215),1.05,rug=.42,martele=.12); X.ferc=rouille_('ferc',(.105,.100,.096),.42); X.bronze=metal_('bronze_m',(.36,.23,.095),.40,.5,patine=(.060,.040,.020),martele=.3,vieux=1.3)
    c=lambda n,k,**d:dechire_(sale_(cuir_(n,tuple(x*k for x in(.105,.056,.032)),.68,.75),.6),**d) if d else sale_(cuir_(n,tuple(x*k for x in(.105,.056,.032)),.68,.75),.6)
    X.cuir=c('cuir_m',1.); X.cuirn=c('cuirn_m',.55); X.cuirb=X.cuir; X.cuir_d=c('cuir_d',.85,prof=.050,bande_=.040,trous=.6,graine=2.,effile=.5); X.cuir_g=c('cuir_g',1.05,prof=.007,bande_=.030,trous=.0,graine=5.,effile=.08); X.bandage=dechire_(sale_(etoffe('bandage',(.098,.066,.044),1.2,ombre=(.35,.33,.32),ech=14,rug=.95),.7),prof=.005,bande_=.030,trous=.0,graine=8.,effile=.08)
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
def jupe_m(A,B,mat,bas,haut=None,ec=.020,evase=.10,amp=.018,np_=9,de=0.,a_=None,nom='jupe',n=12,m=60,retrait=lambda a:0.):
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
def epauliere(A,X,c='l',mat=None,k=1.,bord=True,pointe=0.,mb=None,dome=False):
    """trois lames de fer rouillé qui se recouvrent sur l'épaule, la première relevée au col"""
    mat=mat or X.rouille; mb=mb or X.fern; p,q=[np.array(x,float) for x in A['B']['upperarm_'+c][:2]]; l=np.linalg.norm(q-p); e=(q-p)/l; s=1 if c=='l' else -1; h=nzv(P3(s*.55,-.10,.80)); h=nzv(h-e*(h@e)); w=np.cross(e,h); O=[]; dz=P3(0,0,.012)
    def lame_(s0,s1,r0,r1,ph,bomb,rel=0.,ondule=.0,g=0):
        G=[]
        for i in range(9):
            t=i/8; x=s0+(s1-s0)*t; r=r0+(r1-r0)*t+bomb*sin(pi*t)+rel*(1-t)**6; f=ph*(1-.10*(2*t-1)**2); G.append([tuple(p+dz+e*x*k+(h*cos(a)*1.06+w*sin(a)*1.0)*(r*k)*(1+.018*sin(a*3+g))) for a in np.radians(np.linspace(-f,f,29))])
        o=grille('plaque_e',G,mat,False); m=o.modifiers.new('e','SOLIDIFY'); m.thickness=.0045; m.offset=0; O.append(maille(o))
        for i in((0,8) if bord else(8,)): O.append(maille(tube('ourlet_e',G[i],.0046 if i else .0040,mb,res=2)))
        for a in(-ph*.86,-ph*.3,ph*.3,ph*.86): j=int(round((a+ph)/(2*ph)*28)); O.append(boule_('rivet',tuple(np.array(G[7][j])+(h*cos(rad(a))+w*sin(rad(a)))*.003),.0062*k,mb,(1,1,1),2))
    (lame_(-.105,.060,.030,.094,98,.034,.006,g=1) if dome else lame_(-.070,.062,.052,.092,88,.020,.026,g=1)); lame_(.040,.108,.080,.089,80,.006,g=2); lame_(.088,.150,.076,.083,72,.006,g=3)
    if pointe:
        for x,a,l_ in((.030,0,1.),(.062,-38,.62),(.062,38,.62),(.120,0,.55)): b_=p+dz+e*x*k+(h*cos(rad(a))+w*sin(rad(a)))*.086*k; d_=nzv(h*cos(rad(a))+w*sin(rad(a))+e*.55); O.append(maille(tube('pointe_e',[tuple(b_+d_*t*pointe*l_+h*.012*t*t) for t in np.linspace(0,1,7)],lambda u:.0125*(1-u)**.8+.0006,mb,res=3)))
    o=_joint('epauliere',[x if x.type=='MESH' else maille(x) for x in O]); b=e@P3(0,0,1); f=lambda q:(lambda t:{'upperarm_'+c:.25+.75*t,'clavicle_'+c:.75*(1-t)})(float(st((np.array(q)-p)@e,-.03,.09))); return coud(o,A,f)
def canon_cuir(A,X,c='l',k0=.34,k1=.96,d=.008,nom='brassard'):
    """un canon d'avant-bras en vieux cuir, trois sangles, les bords mangés"""
    g=bras_av(c); p,e,l=avantbras(A,c,k0,k1); o=bande(A,nom,p,e,l,X.cuir_g,lambda Q:d+.010*st(-((Q-p)@e),0,l*.5)+plis(Q,30,.005),g,groupes=('body',),epais=.005); Q=np.array([v.co for v in o.data.vertices])-p; a=np.arctan2(Q@nzv(np.cross(e,P3(0,0,1))),Q@nzv(np.cross(e,np.cross(e,P3(0,0,1))))); x=np.abs(Q@e); dech_(o,np.stack([a*.045,l/2-x,np.full(len(Q),9.)],1)); return [o]+[bande(A,'sangle-b',p+e*l*k,nzv(e+P3(0,.12*s,.05)),.013,X.cuirn,lambda Q,k=k:d+.0065+.010*st(-((Q-p)@e),0,l*.5),g,groupes=('body',),epais=.005) for k,s in((-.30,1),(.02,-1),(.31,1))]
def bandages(A,X,zs,d=-.011,larg=.044,c=None,mat=None,graine=1):
    """des bandes de toile et de cuir enroulées de travers autour des tibias"""
    R=np.random.default_rng(graine); O=[]
    for i,z in enumerate(zs):
        z=z*A['kz']; s=(-1)**i; n=nzv(P3(s*R.uniform(.10,.62),R.uniform(-.30,.30),1)); dd=d+R.uniform(-.003,.008); w=larg*R.uniform(.7,1.3)
        for q in(c or 'lr'):
            x=np.array(A['B']['calf_'+q][0]); y=np.array(A['B']['calf_'+q][1]); t=(z-y[2])/(x[2]-y[2]); p=y+(x-y)*t; o=bande(A,'bandage',p,n,w,mat or(X.cuir_g if i%3==1 else X.bandage),dd,(lambda q:lambda C,D:D['calf_'+q]+D['foot_'+q]+D['thigh_'+q]>.5)(q),groupes=('body',),epais=.004); Q=np.array([v.co for v in o.data.vertices])-p; dech_(o,np.stack([np.arctan2(Q[:,0],Q[:,1])*.05+i,w/2-np.abs(Q@n),np.full(len(Q),9.)],1)); O.append(o)
    return O
def bandes_jambe(A,X,plages=((.03,.44,5),(.76,.95,3)),graine=1,pieds=False,c=None):
    """des bandes de cuir et de toile serrées autour du tibia, l'une mordant sur l'autre ; plages : (haut, bas, nombre) en part du tibia"""
    R=np.random.default_rng(graine); O=[]
    for q in(c or 'lr'):
        k,f=(np.array(A['B'][n+q][0],float) for n in('calf_','foot_')); e=nzv(f-k); l=np.linalg.norm(f-k); av=nzv(P3(0,-1,0)-e*(P3(0,-1,0)@e)); co=np.cross(e,av); r=lambda t:.041-.013*t+.007*max(0,1-t*5); L_=[]
        for t0,t1,n in plages:
            for i in range(n):
                t=t0+(t1-t0)*(i+.5)/n; w=l*(t1-t0)/n*R.uniform(1.25,1.95); inc=(-1)**i*R.uniform(.18,.80); ph=R.uniform(-.9,.9); d=.0025*(i%2)+R.uniform(0,.002); f1,f2=R.uniform(0,6.3,2); G=[]
                for s in np.linspace(-1,1,7): G.append([tuple(k+e*(l*t+s*w/2+inc*.045*cos(a-ph)+.004*sin(3*a+f1)*s)+(av*cos(a)*1.10+co*sin(a))*(r(t+s*w/2/l)+d+.0022*sin(5*a+f2)+.0016*sin(9*a+f1+s*2)-.0035*s**4)+av*.004) for a in np.linspace(0,2*pi,41)])
                o=grille('bande_j',G,X.cuir_g if R.random()<.55 else X.bandage,False); a_=np.tile(np.linspace(0,2*pi,41)*.05+i+graine,7); s_=np.repeat(np.linspace(-1,1,7),41); dech_(o,np.stack([a_,w/2*(1-np.abs(s_)),np.full(len(a_),9.)],1)); m=o.modifiers.new('e','SOLIDIFY'); m.thickness=.0026; m.offset=0; L_.append(maille(o))
        O.append(lie(_joint('bandes_j',L_),A['arm'],'calf_'+q))
        if pieds:
            b=np.array(A['B']['foot_'+q][1],float); a0=np.array(A['B']['foot_'+q][0],float); d_=nzv(b-a0); la=nzv(np.cross(d_,P3(0,0,1))); ha=np.cross(la,d_); L_=[]
            for i,t in enumerate((.18,.42,.66,.88)):
                p=a0+(b-a0)*t; w=.034; G=[]
                for s in np.linspace(-1,1,5): G.append([(lambda v:(v[0],v[1],max(v[2],.004)))(p+d_*(s*w/2+.010*(-1)**i*sin(a))+la*cos(a)*(.030+.008*t)+ha*sin(a)*(.034-.010*t)+ha*(-.004)) for a in np.linspace(0,2*pi,31)])
                o=grille('bande_p',G,X.bandage if i%2 else X.cuir_g,False); a_=np.tile(np.linspace(0,2*pi,31)*.05+i,5); s_=np.repeat(np.linspace(-1,1,5),31); dech_(o,np.stack([a_,w/2*(1-np.abs(s_)),np.full(len(a_),9.)],1)); m=o.modifiers.new('e','SOLIDIFY'); m.thickness=.0026; m.offset=0; L_.append(maille(o))
            O.append(lie(_joint('bandes_p',L_),A['arm'],'foot_'+q))
    return O
def ceinture_m(A,X,B,d=.020,larg=.052,langues=((-28,.27),(16,.21),(-74,.24),(62,.20),(150,.23),(-140,.26))):
    """deux ceintures de cuir croisées, la boucle de fer, des langues inégales qui pendent"""
    zc=A['mes']['zc']; gd=lambda C,D:(C[:,2]>zc-.16)&(C[:,2]<zc+.16)&(np.abs(C[:,0])<.30); O=[bande(A,'ceinture',(0,0,zc+.012),(.05,.05,1),larg,X.cuir,d,gd,epais=.010,lisse=1),bande(A,'ceinture2',(0,0,zc-.022),(-.16,.05,1),.034,X.cuirn,d+.011,gd,epais=.008,lisse=1)]; O+=clous_(A,X,O[0],20,(.22,.78),.0050,X.fern)+clous_(A,X,O[1],14,(.5,),.0058,X.bronze); y=_devant(O[0],zc+.012)
    b=_joint('boucle',[maille(tube('b',[(x,0,z) for x,z in((-.026,-.022),(-.030,0),(-.026,.022),(0,.026),(.026,.022),(.030,0),(.026,-.022),(0,-.026))],.0052,X.fern,ferme=True,res=2)),maille(tube('b',[(-.028,-.004,0),(.020,-.007,0),(.034,-.002,0)],.0040,X.fern,res=2))]); O.append(lie(poser(b,M.Translation((.012,y-.010,zc+.012))),A['arm'],'pelvis')); Bc=B+appui(O[:1])
    for g,l in langues: O+=lambrequins(A,X,Bc,(g-90,),zh=zc-.008,long_=l,dem=.017,mat=X.cuir,bord=X.cuirn,ec=.012,clou=False)
    return O
# ---- armes
def lame_use(X,z0,z1,w0,w1,ep=.011,graine=3,entailles=9,mat=None,pointe=.10,n=64,creux=1.):
    """une lame à arête, mangée d'entailles sur ses deux fils"""
    R=np.random.default_rng(graine); Z=np.linspace(z0,z1,n); t=(Z-z0)/(z1-z0); W=(w0+(w1-w0)*t)*np.where(t>1-pointe,np.clip((1-t)/pointe,0,1)**.72,1); E=np.zeros((2,n))
    for s in(0,1):
        for c in R.uniform(.06,.96,entailles): E[s]=np.maximum(E[s],creux*R.uniform(.05,.26)*np.clip(1-np.abs(t-c)/R.uniform(.008,.020),0,1))
        E[s]+=.035*creux*np.abs(np.interp(np.arange(n),np.arange(0,n+4,4),R.normal(0,1,len(np.arange(0,n+4,4)))))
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
def planches_mortes(nom='planchesm',c=BLEU_M,f=1.):
    """du vieux chêne gris et noirci ; la peinture du camp n'y tient plus que par plaques"""
    m,t,p=nt(nom); fil=bruitr(t,30,6,(.09,1.,1.),.70); gros=bruitr(t,6.5,5,(.4,1,1),.65); bo=ramp(t,fil,[(.28,(.018*f,.010*f,.007*f)),(.46,(.072*f,.037*f,.022*f)),(.60,(.140*f,.076*f,.045*f)),(.76,(.235*f,.150*f,.100*f))]); bo=mixc(t,plage(t,gros,.46,.66,0,.65),bo,(.050*f,.034*f,.026*f)); us=math_(t,'ADD',math_(t,'MULTIPLY',bruitr(t,8.5,6,(.34,1.,1.),.72),.70),math_(t,'MULTIPLY',fil,.30)); pe=ramp(t,fil,[(.30,tuple(x*.28 for x in c)),(.60,tuple(x*.75 for x in c)),(.78,tuple(min(1,x*1.2+.006) for x in c))])
    k=mixc(t,plage(t,us,.445,.485,1.,0),bo,pe); L(t,creuse(t,k,.03,.8,(.010,.007,.005)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.88; relief(t,p,(fil,.95,.0050),(plage(t,us,.445,.485,1.,0),.5,.0012)); return m
# ---- le soldat : mailles sur les côtes, une épaulière, l'épée ébréchée, le rond fendu
def soldat_mort(X):
    matieres_soldats(X); X.planchesm=planches_mortes(); X.drapm=drap_mort('drapm',galon=False,pan=True,prof=.105,bande_=.050,trous=1.,cote=.020,graine=4.); X.equipe=[X.drapm,X.planchesm]
    A=corps_os(X); A['mes']['zc']-=.012; B=corps_mur(A,X); O=A['squel']+[mante_mailles(A,X,X.maille_h),epauliere(A,X,'l'),jupe_m(A,B,X.maille_b,.655,ec=.012,evase=.14,amp=.016,retrait=lambda a:.055+.05*sin(a*2.3+1)),pan_mort(A,X,B,.455,X.drapm,.074,x0=.018,ec=.018)]
    O+=ceinture_m(A,X,B)+[besace_n(A,X,x=-.185,y=.005,z=-.090,k=.80)[0]]+sum((canon_cuir(A,X,c) for c in 'lr'),[])+bandes_jambe(A,X,graine=1); A['outils']={'epee':epee_rouillee(X),'bouclier':bouclier_fendu(X)}; A['O']=O; return A
# ---- le lancier : casque à nasal et camail, long manteau en loques, pique rouillée
def garde_robe(X):
    """les étoffes communes : la grosse toile grise du dessous, les laines bleues du manteau"""
    X.toile=dechire_(sale_(feutre_(etoffe('toile',(.066,.052,.042),1.3,ombre=(.34,.32,.32),ech=11,rug=.97),.6),.7),prof=.170,bande_=.055,trous=1.1,graine=6.,effile=1.1,large=.10); X.toile2=dechire_(sale_(feutre_(etoffe('toile2',(.105,.078,.056),1.3,ombre=(.34,.32,.32),ech=13,rug=.97),.6),.7),prof=.150,bande_=.050,trous=1.1,graine=12.,effile=1.1)
    X.drapc=drap_mort('drapc',prof=.170,bande_=.085,trous=1.25,cote=.040,graine=2.,marge=.095,large=.230); X.drapt=drap_mort('drapt',l=.036,cote=.036,marge=.030,prof=.115,bande_=.055,trous=1.1,graine=7.,large=.070); X.drapp=drap_mort('drapp',galon=False,pan=True,prof=.125,bande_=.050,trous=1.1,cote=.018,graine=9.); X.equipe=[X.drapc,X.drapt,X.drapp]
def use_lez(o):
    """le bord tissé et le bord déchiré sont le même : on recopie sa mesure"""
    a=o.data.attributes['lez']; Q=np.empty(len(a.data)*3,'f4'); a.data.foreach_get('vector',Q); return dech_(o,Q.reshape(-1,3))
def rosace_m(A,X,p,n=(0,-1,.2),r=.034,mat=None):
    """la broche ronde du manteau : un jonc, une spirale, un cabochon"""
    m=mat or X.bronze; R=V((0,0,1)).rotation_difference(V(n)).to_matrix().to_4x4(); O=[revolution('b',[(r,-.004),(r*1.06,.002),(r,.008),(r*.86,.006),(r*.80,.004),(r*.40,.006),(r*.34,.011),(.001,.014)],m,28),maille(tube('b',[(cos(a)*r*(.42+.050*a/2),sin(a)*r*(.42+.050*a/2),.007) for a in np.linspace(0,4*pi*.62,40)],.0022,m,res=2))]+[boule_('b',(cos(a)*r*.93,sin(a)*r*.93,.008),.0030,m,(1,1,.8),1) for a in np.linspace(0,2*pi,13)[:-1]]; o=_joint('fibule',O); return lie(poser(o,M.Translation(V(p))@R),A['arm'],'spine_03')
def manteau_mort(A,X,cape=True,**k):
    """le pan d'épaules tenu par sa broche, et la longue cape en loques"""
    m=mantelet_n(A,X,X.drapt,**{**dict(bas=1.165),**k}); a=m.data.attributes['lez']; Q=np.empty(len(a.data)*3,'f4'); a.data.foreach_get('vector',Q); Q=Q.reshape(-1,3); P=np.array([v.co for v in m.data.vertices]); lo=Q[:,2]; g=[i for c in contours(m) for i in c if lo[i]>.03 and not(P[i,2]>1.42+A['dz'] and abs(P[i,0])<.13*A['kx'] or P[i,2]>1.46+A['dz'] and abs(P[i,0])<.23*A['kx'])]; d=distance(m.data,g)[0]; d=d*(1+1.5*st(np.abs(P[:,0])/A['kx'],.13,.21)); Q[:,1]=np.where(np.isfinite(d),d,9.); a.data.foreach_set('vector',Q.astype('f4').ravel()); use_lez(m); O=[m]     # le bord qui s'effiloche fait tout le tour, par-dessus les bras aussi
    if cape: O+=[use_lez(cape_n(A,X,X.drapc,bas=.150,l1=.47,y1=.300,frange=False)[0])]
    bv=appui([m]); O.append(rosace_m(A,X,(.020,min(devant_(bv,x,1.452+A['dz'],0.) for x in(-.05,.0,.07))-.034,1.443+A['dz']),(.03,-1,.34))); return O
def casque_nasal(A,X):
    """un casque conique cabossé, croisé de bandes rivetées, le nasal, et son rideau de mailles"""
    q=mesures_tete(A); Rx,Ry,cy=q['x']+.012,q['ry']+.014,q['cy']; zr=q['yeux']+.044; h=q['zt']-zr+.046; R_=lambda a,z,e=0.:((Rx*1.04+e)*sin(a),-(Ry*1.04+e)*cos(a),z); prof=[(1.03,-.006),(1.0,.030),(.975,h*.30),(.90,h*.54),(.74,h*.77),(.47,h*.94),(.18,h*1.05),(.001,h*1.10)]
    pr=lambda z:float(np.interp(z,[p[1] for p in prof],[p[0] for p in prof])); cs=[revolution('timbre',prof,X.ferc,48,(Rx,Ry)),revolution('bandeau',[(1.035,-.016),(1.068,-.012),(1.068,.020),(1.030,.026)],X.rouille,48,(Rx,Ry))]
    for a in(0,pi/2,pi,-pi/2):
        g=[]
        for z in np.linspace(.015,h*1.085,14): r=pr(z); w=.0125*(1-.35*z/h); u=np.array([Rx*r*sin(a),-Ry*r*cos(a),z]); t=np.array([cos(a),sin(a),0]); n=np.array([sin(a),-cos(a),.25+.9*z/h]); n/=np.linalg.norm(n); g.append([tuple(u+t*w*s+n*(.0048 if abs(s)<1 else .0005)) for s in(-1,-.88,0,.88,1)])
        cs.append(grille('bande',g,X.rouille,False)); cs+=[boule_('rivet',tuple(np.array(g[i][j])+np.array([sin(a),-cos(a),.4])*.001),.0046,X.fern,(1,1,1),2) for i in(1,4,7,10) for j in(1,3)]
    cs+=[boule_('rivet',R_(a,.004,.009),.0050,X.fern,(1,1,1),2) for a in np.linspace(0,2*pi,19)[:-1]]+[boule_('b',(0,0,h*1.10),.0090,X.rouille,(1,1,1.2),2)]
    nz_=lame('nasal',[(-.0125,.024),(.0125,.024),(.0110,-.020),(.0145,-.055),(.0100,-.072),(-.0100,-.072),(-.0145,-.055),(-.0110,-.020)],.0060,X.rouille,1.); nz_.data.transform(M.Translation((0,-(Ry*1.04+.011),0))@M.Rotation(.10,4,'X')); cs+=[nz_,tube('sourcil',[R_(a,-.004-.012*cos(a*5.2)*(abs(a)<.62),.010) for a in np.linspace(-.62,.62,25)],.0052,X.rouille,res=2)]; c=_joint('casque',cs); c.data.transform(M.Translation((0,cy,zr))); O=[lie(c,A['arm'],'head')]
    n,m=12,44; an=np.linspace(.74,2*pi-.74,m); G=[];Q=[];U=[]; bas=.172
    for i in range(n):
        s=i/(n-1); l=[]
        for a in an: e=.004+.030*s**1.4*(1+.35*sin(a*7)); x,y,z=R_(a,-.004-bas*s,e); l.append((x,cy+y+.018*s*(cos(a)<0),zr+z)); Q.append((a*.10,bas*(1-s),min(a-an[0],an[-1]-a)*.10+.02)); U.append((a*(Rx+.010),bas*(1-s)))
        G.append(l)
    po=lambda q:(lambda t:{'head':1-.75*t,'neck_01':.45*t,'spine_03':.30*t})(float(st(zr-q[2],.05,.17))); o=drape(A,'camail',G,X.maille_c,po,.005); return O+[bro_(dech_(o,Q),U)]
def pique_rouillee(X,l=2.16):
    """la pique : une hampe grise fendillée, un long fer en feuille mangé de rouille"""
    O=[lame_use(X,l-.355,l,.040,.074,ep=.012,graine=8,entailles=6,mat=X.lamer,pointe=.72,n=56),revolution('col',[(.012,l-.375),(.020,l-.365),(.026,l-.350),(.016,l-.335),(.012,l-.320)],X.rouille2,14)]+[tube('hampe',[(.005*sin(z*4),.003*sin(z*7),z) for z in np.linspace(.05,l-.44,18)],lambda u:.0158+.0006*sin(u*90),X.boisu,res=3),revolution('talon',[(.001,0),(.009,.03),(.017,.08),(.0190,.12),(.016,.13)],X.rouille,14),revolution('douille',[(.018,l-.545),(.0225,l-.540),(.0210,l-.46),(.0165,l-.40),(.0140,l-.36)],X.rouille,16)]
    O+=[tube('lien',[(cos(a)*.0200,sin(a)*.0200,l-.66+a*.0019) for a in np.linspace(0,2*pi*8,110)],.0040,X.cuirn,res=1),tube('poignee',[(.005*sin(z*4),.003*sin(z*7),z) for z in np.linspace(.88,1.20,40)],lambda u:.0182+.0010*sin(u*140),X.cuirn,res=2)]; return _joint('lance',O)
def lancier_mort(X):
    matieres_soldats(X); garde_robe(X); t=X.maille_h; X.maille_c=t
    A=corps_os(X); A['mes']['zc']-=.012; B=corps_mur(A,X); O=A['squel']+[jupe_m(A,B,X.toile,.590,ec=.010,evase=.13,amp=.018,retrait=lambda a:.03+.05*sin(a*1.7)),jupe_m(A,B,X.toile2,.690,ec=.018,evase=.13,amp=.020,de=2.,nom='basque',retrait=lambda a:.04+.04*sin(a*2.6+2)),pan_mort(A,X,B,.430,X.drapp,.078,x0=.012,ec=.026)]
    O+=ceinture_m(A,X,B,d=.028)+[besace_n(A,X,x=-.185,y=.005,z=-.090,k=.80)[0]]+sum((canon_cuir(A,X,c) for c in 'lr'),[])+bandes_jambe(A,X,graine=3)+manteau_mort(A,X)+casque_nasal(A,X); A['outils']={'lance':pique_rouillee(X)}; A['O']=O; return A
# ---- l'archer : la capuche et le pan bleus, le baudrier sur les côtes, l'arc fait de deux os hérissés d'épines
def arc_os(X):
    """l'arc : des os longs liés bout à bout, un pommeau à chaque jointure, des épines dehors ; la même clé de forme que les autres le bande"""
    from scipy.interpolate import PchipInterpolator as Pc; from tenues2 import ARC; N=121; K=12; noeuds=(.12,.27,.40,.60,.73,.88); R=np.random.default_rng(5)
    def ligne(k): P=np.array(ARC[k],float); f=Pc(np.linspace(0,1,len(P)),P); h=f(np.linspace(0,1,(N+1)//2)); return np.array([(x,0,-z) for x,z in h[:0:-1]]+[(x,0,z) for x,z in h])
    u=np.linspace(0,1,N); ray=.0165*(1-.45*abs(2*u-1)**2)+sum(.0085*np.exp(-((u-c)/.012)**2)+.0045*np.exp(-((u-c+.030*np.sign(c-.5))/.018)**2) for c in noeuds); ray=np.where(abs(2*u-1)>.94,ray*(1-(abs(2*u-1)-.94)/.06*.72),ray); bos=1+.10*np.sin(np.arange(K)[None]*1.7+u[:,None]*31)*np.sin(u[:,None]*77)
    def anneaux(C,r,mat,nom,b=None):
        T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; Y=np.array([0,1.,0]); E=np.cross(Y,T); a=np.linspace(0,2*pi,K+1)[:-1]; P=C[:,None]+(E[:,None]*np.cos(a)[None,:,None]+Y[None,None]*np.sin(a)[None,:,None]*.88)*(r[:,None]*(1 if b is None else b))[...,None]; n=len(C); vs=np.concatenate([P.reshape(-1,3),C[:1],C[-1:]]); return objet(nom,[tuple(p) for p in vs],[(i*K+j,i*K+(j+1)%K,(i+1)*K+(j+1)%K,(i+1)*K+j) for i in range(n-1) for j in range(K)]+[(n*K,(j+1)%K,j) for j in range(K)]+[(n*K+1,(n-1)*K+j,(n-1)*K+(j+1)%K) for j in range(K)],mat)
    def mk(k):
        C=ligne(k); T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; O=[anneaux(C,ray,X.os,'arc',bos)]
        for c in(.185,.335,.665,.815): i=slice(int((c-.030)*N),int((c+.030)*N)); q=C[i]; O.append(anneaux(q,ray[i]+.0028+.0012*np.sin(np.arange(len(q))*2.4),X.cuirn,'lien'))
        for c,s,l in((.135,1,.034),(.215,1,.026),(.285,1,.038),(.385,1,.030),(.615,1,.030),(.715,1,.038),(.785,1,.026),(.865,1,.034),(.265,-1,.018),(.735,-1,.018)):
            i=int(c*N); d=np.cross([0,1.,0],T[i])*(1 if np.cross([0,1.,0],T[i])[0]>0 else -1)*s; d=nzv(d+T[i]*.25*np.sign(c-.5)); e=np.linspace(0,1,7); L_=C[i]+d*(ray[i]*.6)+np.outer(e,d*(l+ray[i]*.4)); O.append(anneaux(L_,.0085*(1-e)**.8+.0008,X.os,'epine'))
        return _joint('arc',O)
    a,b=mk('repos'),mk('bande'); a.shape_key_add(name='base'); k=a.shape_key_add(name='bande'); co=np.empty(len(b.data.vertices)*3,dtype='f4'); b.data.vertices.foreach_get('co',co); k.data.foreach_set('co',co); (a.data.attributes.get('repos') or a.data.attributes.new('repos','FLOAT_VECTOR','POINT')).data.foreach_set('vector',np.array([v.co for v in a.data.vertices],dtype='f4').ravel()); bpy.data.objects.remove(b)
    s=(X.if_,X.plume,X.bleu,X.fer,X.or_,X.bois) if hasattr(X,'if_') else None; X.plume=X.plumem; X.bleu=X.plumem; X.fer=X.rouille; X.or_=X.rouille2; X.bois=X.boisu; O=arc_(X); X.if_,X.plume,X.bleu,X.fer,X.or_,X.bois=s; bpy.data.objects.remove(O['arc']); O['arc']=a; co=etoffe('cordem',(.080,.056,.036),.5); [setattr(q.material_slots[i],'material',co) for n,q in O.items() if 'cord' in n for i in range(len(q.material_slots))]; return O
def archer_mort(X):
    matieres_soldats(X); garde_robe(X); X.plumem=etoffe('plumem',(.090,.062,.044),.6,ombre=(.4,.4,.4),ech=26); X.ourl=sale_(etoffe('ourl',(.225,.140,.055),.8,ombre=(.35,.33,.32),ech=20),.8)
    A=corps_os(X); A['mes']['zc']-=.012; B=corps_mur(A,X); O=A['squel']+[jupe_m(A,B,X.toile,.470,ec=.010,evase=.15,amp=.018,retrait=lambda a:.03+.07*sin(a*1.7)),jupe_m(A,B,X.toile2,.600,ec=.018,evase=.14,amp=.022,de=2.,nom='basque',retrait=lambda a:.04+.05*sin(a*2.6+2)),pan_mort(A,X,B,.420,X.drapp,.070,x0=-.006,ec=.026)]
    O+=ceinture_m(A,X,B,d=.028,langues=((-74,.24),(58,.22),(150,.23)))+baudrier_n(A,X,.016)+[besace_n(A,X,x=-.150,y=-.075,z=-.085,k=.95)[0]]+sum((canon_cuir(A,X,c) for c in 'lr'),[])+bandes_jambe(A,X,graine=5)
    s=(X.or_,X.bleu,X.plume,X.bois); X.or_,X.bleu,X.plume,X.bois=X.rouille2,X.plumem,X.plumem,X.boisu; O.append(carquois_(A,X)); X.or_,X.bleu,X.plume,X.bois=s; X.capm=sale_(feutre_(etoffe('capm',BLEU_M,1.25,ombre=(.26,.28,.40),ech=10,rug=.96),.7),.6,(.034,.026,.024)); X.equipe.append(X.capm); O+=manteau_mort(A,X,cape=False,bas=1.205,pentes=((-.62,-.78),(.62,-.78)),noeud=(.012,1.452),larg=.272); c=capuche_(A,X,X.capm,X.ourl,camail=False); O+=c; A['outils']=arc_os(X); A['O']=O; return A
