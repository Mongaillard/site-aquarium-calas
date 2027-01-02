# jungle_serpent.py : le Serpent à plumes des Océlans, d'après l'image de référence : un grand serpent vert aux écailles serties d'or, le ventre à plaques d'or, une tête de vipère aux longs crochets,
# une couronne de plumes vertes et rouges, deux ailes et un panache au bout de la queue. Les plumes turquoise de l'image sont au bleu du camp. Il se repose lové, il se déplace en volant. Il tient la place de l'Hydre.
#   jungle_serpent.py essai <geste@image:dir.dir;...> <sortie.png>      jungle_serpent.py rendu <geste:dir.dir;...>      jungle_serpent.py ombre      jungle_serpent.py motif
# Repère : l'avant vers -Y, le sol à z=0. Le fil du corps va de la nuque (0) au bout de la queue. Un pixel de l'image vaut 4 mm.
import hydre as H_
from hydre import *
from samourais_dragon import maille_q,Tubes,attr,mth,un
from dragon import lig
from tenues import metal_
from scipy.interpolate import CubicSpline,PchipInterpolator
BRO=f'{R_}/broderies'; NOM='jun-serpent'; CADRE=(1000,900,480,560); TAILLE=1.03; PRES='PORTRAIT' in os.environ or 'VUE' in os.environ; rad=math.radians; Z_=A_((0,0,1.)); X_=A_((1.,0,0)); DY=-.22
# ---- le fil, lové comme sur l'image : (x, y, z, demi-largeur, demi-épaisseur)
COL=[(0,-.200,2.72,.120,.112),(0,-.150,2.54,.122,.105),(0,-.255,2.36,.140,.115),(0,-.369,2.16,.178,.140),(0,-.486,1.96,.216,.170),(0,-.550,1.76,.236,.190),(0,-.552,1.56,.236,.200),(0,-.480,1.36,.226,.200),(0,-.310,1.16,.212,.195),(0,-.215,.96,.202,.190),(.01,-.268,.76,.200,.190),(.03,-.410,.56,.200,.190),(.035,-.520,.37,.200,.192),(-.03,-.560,.225,.198,.192)]
def _anneau():
    P=[]
    for t,r,z,q in((26,1.,.192,.194),(52,1.,.190,.193),(80,1.,.190,.193),(108,1.,.190,.192),(136,1.,.190,.190),(164,1.,.188,.188),(192,1.,.186,.186),(220,1.,.183,.183),(248,1.,.178,.178),(276,.985,.172,.172),(302,.93,.166,.166),(328,.81,.160,.160),(356,.63,.154,.154),(388,.50,.148,.148),(424,.44,.142,.142),(462,.42,.138,.136),(500,.44,.150,.128)): a=rad(t); P.append((-.80*r*math.sin(a),.32-.87*r*math.cos(a),z,q,q))
    return P+[(.02,.830,.235,.116,.116),(.215,.985,.430,.100,.100),(.345,1.130,.590,.080,.080),(.400,1.205,.760,.050,.050)]
_F=A_(COL+_anneau(),float); FIL=_F[:,:3]+A_((0,DY,0)); RS,RH=_F[:,3],_F[:,4]; N_=len(FIL); NC=len(COL); IDX=np.arange(float(N_)); IW=5.25      # IW : là où s'attachent les ailes
DOS_L=A_([(0,1.,0)]*(NC-3)+[(0,.95,.25),(0,.72,.62),(0,.35,.92)]+[(0,0,1.)]*(N_-NC),float)
LON=np.r_[0,np.cumsum(np.linalg.norm(np.diff(CubicSpline(IDX,FIL)(np.linspace(0,N_-1,(N_-1)*20+1)),axis=0),axis=1))][::20]
def reech(P,l):
    """la courbe P, prise aux distances l depuis son début"""
    P=A_(P,float); q=CubicSpline(np.arange(len(P)),P)(np.linspace(0,len(P)-1,len(P)*24)); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; return np.stack([np.interp(l,s,q[:,k]) for k in range(3)],1)
def fil_vol(w):
    """en vol : le cou en col de cygne, puis le corps qui nage dans l'air, l'onde court de la tête à la queue"""
    u=np.linspace(0,1,420); lon=LON*.60; L_=lon[-1]
    def courbe(e): y=-1.62+e*u; am=.74*lis_(.12,.45,u)*(1-.25*lis_(.70,1.,u)); x=am*np.sin(tau*(1.16*u-.10)-w); z=1.18+1.12*(1-lis_(.0,.24,u))+.13*np.sin(tau*(1.16*u)-w+1.1)*lis_(.12,.4,u)-.20*lis_(.3,.62,u)+.42*lis_(.80,1.,u); y=y-.0*u-.34*np.sin(pi*np.clip(u/.21,0,1))**1.; return np.stack([x,y,z],1)
    a,b=1.5,9.
    for _ in range(18):
        m=(a+b)/2; P=courbe(m); l=np.linalg.norm(np.diff(P,axis=0),axis=1).sum(); a,b=(m,b) if l<L_ else (a,m)
    P=courbe(a); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; return np.stack([np.interp(lon,s,P[:,k]) for k in range(3)],1)
def lis_(a,b,x): x=np.clip((x-a)/(b-a),0,1); return x*x*(3-2*x)
def _sol():
    """couché : le cou est tombé devant lui, de côté"""
    P=[(-.03,-.56,.21),(.22,-.86,.21),(.42,-1.22,.21),(.40,-1.62,.20),(.08,-1.94,.19),(-.36,-2.10,.16),(-.80,-2.18,.13),(-1.2,-2.36,.12),(-1.5,-2.6,.12)]; Q=reech(P,(LON[NC-1]-LON[:NC])[::-1])[::-1]; F=FIL.copy(); F[:NC]=Q+A_((0,DY,0)); F[NC:,2]=np.minimum(F[NC:,2],.19); F[-4:]+=A_([(0,0,.0),(0,0,.20),(0,.02,.16),(.0,.08,-.02)]); F[-1,2]=.12; return F
# ---- les motifs : une tuile d'écailles en losange, qui se recouvrent, la pointe vers la queue
def motif(n=768):
    from PIL import Image; f=f'{BRO}/jun-ecailles.png'; g=(np.arange(n)+.5)/n*2; u,s=np.meshgrid(g,g); H=np.zeros((n,n)); To=np.zeros((n,n)); Bo=np.ones((n,n)); pris=np.zeros((n,n),bool)
    w=lambda y:.60*np.where(y<.40,.92+.08*np.sin(np.clip(y/.40,0,1)*pi/2),np.clip(1-((y-.40)/.60),0,1)**.80)
    for j in range(-3,5):      # la rangée la plus proche de la tête passe au-dessus
        y=s-j*.5
        for i in range(-2,4):
            x=u-(i+.5*(j%2)); W=w(y); d=np.where((y>0)&(y<1),W-np.abs(x),-1.)
            m=(d>0)&~pris; e=np.minimum(d*.80,(1-y)*.75); H[m]=(.25+.55*y+.20*(1-np.abs(x)/np.maximum(W,1e-3)))[m]; To[m]=y[m]; Bo[m]=np.clip(1-e/.085,0,1)[m]; pris|=m
    Image.fromarray((np.stack([H,To,Bo],-1)*255).clip(0,255).astype('uint8')).save(f); return f
# ---- matières
def m_ecailles_j(nom='peau-j',rep=1.,rel=.030,tete=False):
    m,t,p=nt(nom); N=t.nodes.new; u=N('ShaderNodeSeparateXYZ'); L(t,attr(t,'uv'),u.inputs[0]); c=N('ShaderNodeCombineXYZ'); L(t,mth(t,'MULTIPLY',u.outputs[1],.5*rep),c.inputs[0]); L(t,mth(t,'MULTIPLY',u.outputs[0],-.5*rep),c.inputs[1])
    if not os.path.exists(f'{BRO}/jun-ecailles.png'): motif()
    i=N('ShaderNodeTexImage'); i.image=bpy.data.images.load(f'{BRO}/jun-ecailles.png',check_existing=True); i.image.colorspace_settings.name='Non-Color'; i.interpolation='Cubic'; L(t,c.outputs[0],i.inputs[0]); s=N('ShaderNodeSeparateColor'); L(t,i.outputs[0],s.inputs[0]); h,to,bo=s.outputs
    ch=attr(t,'chev','Fac'); ore=attr(t,'or','Fac'); n=bruit(t,2.6,4); n2=bruit(t,14,4)
    k=ramp(t,mth(t,'ADD',mth(t,'MULTIPLY',to,.55),mth(t,'MULTIPLY',n.outputs[0],.75)),[(.30,(.0030,.024,.013)),(.55,(.0090,.070,.032)),(.78,(.028,.140,.056)),(.98,(.105,.240,.080))]); k=mixc(t,plage(t,n.outputs[0],.50,.72,0,.60),k,(.010,.110,.080)); k=mixc(t,plage(t,n2.outputs[0],.52,.74,0,.45),k,mixc(t,1.,k,(.34,.36,.40),'MULTIPLY')); k=mixc(t,plage(t,h,.10,.36,.85,0),k,(.0014,.006,.004))
    o_=ramp(t,n2.outputs[0],[(.30,(.150,.082,.016)),(.55,(.420,.255,.055)),(.80,(.660,.450,.140))]); li=mth(t,'MULTIPLY',plage(t,bo,.22,.62,0,1),plage(t,to,.28,.50,0,.95)); k=mixc(t,li,k,o_)
    # le ventre : de larges plaques d'or en chevron
    f=mth(t,'FRACT',mth(t,'ADD',mth(t,'MULTIPLY',u.outputs[0],.80),mth(t,'MULTIPLY',ch,.95))) if not tete else mth(t,'ADD',mth(t,'MULTIPLY',n2.outputs[0],.55),.38); v=ramp(t,f,[(.0,(.030,.014,.003)),(.05,(.110,.058,.012)),(.40,(.270,.158,.040)),(.80,(.420,.265,.080)),(.94,(.600,.420,.165)),(1.,(.060,.030,.006))]); v=mixc(t,plage(t,n2.outputs[0],.45,.75,0,.40),v,mixc(t,1.,v,(.55,.48,.38),'MULTIPLY')); v=mixc(t,plage(t,n.outputs[0],.30,.55,.35,0),v,mixc(t,1.,v,(.62,.52,.38),'MULTIPLY')); e=plage(t,mth(t,'ADD',ch,mth(t,'MULTIPLY',f,-.09)),.62,.70,1,0); e=mth(t,'MAXIMUM',e,ore); k=mixc(t,e,k,v)
    L(t,creuse(t,k,.12,.60,(.006,.010,.006)),p.inputs['Base Color']); g=N('ShaderNodeMix'); L(t,e,g.inputs[0]); L(t,h,g.inputs[2]); L(t,ramp(t,f,[(0,(0,)*3),(.09,(.55,)*3),(.92,(1,)*3),(1,(0,)*3)]),g.inputs[3]); bosse(t,p,g.outputs[0],.95,rel)
    L(t,mth(t,'MAXIMUM',mth(t,'MULTIPLY',e,.26),mth(t,'MULTIPLY',li,.45)),p.inputs['Metallic']); L(t,plage(t,h,.2,.9,.62,.42),p.inputs['Roughness']); p.inputs['Coat Weight'].default_value=.05; p.inputs['Coat Roughness'].default_value=.30; p.inputs['Specular IOR Level'].default_value=.36; return m
def m_plume_j(nom,bas,mil,bout,bord=.75,tige=(.42,.36,.20)):
    """la plume : le pied sombre, les barbes en épi, la tige claire, le bord doré ; « bro » = (de -1 à 1 en travers, de 0 à 1 le long, le hasard de la plume)"""
    m,t,p=nt(nom); s=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,attr(t,'bro'),s.inputs[0]); x=mth(t,'ABSOLUTE',s.outputs[0]); y,r=s.outputs[1],s.outputs[2]; n=bruit(t,34,3); ob=mth(t,'SUBTRACT',y,mth(t,'MULTIPLY',x,.16)); b=mth(t,'SINE',mth(t,'ADD',mth(t,'MULTIPLY',ob,tau*(74 if PRES else 13)),mth(t,'MULTIPLY',n.outputs[0],4.)))
    k=ramp(t,mth(t,'ADD',y,mth(t,'MULTIPLY',mth(t,'SUBTRACT',r,.5),.30)),[(.05,bas),(.48,mil),(.95,bout)]); k=mixc(t,plage(t,r,.0,1.,.0,.42),k,mixc(t,1.,k,(.55,.60,.62),'MULTIPLY')); k=mixc(t,plage(t,b,-.8,.6,.30,0),k,mixc(t,1.,k,(.34,.36,.38),'MULTIPLY')); k=mixc(t,plage(t,n.outputs[0],.55,.80,0,.35),k,mixc(t,1.,k,(1.7,1.6,1.45),'MULTIPLY'))
    k=mixc(t,plage(t,x,.022,.055,.62,0),k,tige); fr=mth(t,'MULTIPLY',plage(t,x,.80,.93,0,bord),plage(t,y,.16,.42,0,1)) if bord else None
    if bord: k=mixc(t,fr,k,(.400,.275,.060))
    L(t,creuse(t,k,.035,.62,tuple(v*.22 for v in bas)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.46; p.inputs['Specular IOR Level'].default_value=.22; bosse(t,p,mth(t,'ADD',mth(t,'MULTIPLY',b,.30),plage(t,x,.03,.10,1,0)),.55,.0045); return m
def matieres_serpent():
    matieres_hydre(); X.peau_h=m_ecailles_j(); X.peau_t=m_ecailles_j('peau-tj',1.,.010,True); X.croc=m_uni('croc-j',(.70,.53,.29),.34,0,.14); X.gueule=m_uni('gueule-j',(.36,.035,.040),.35,0,.25); X.or_j=metal_('or-dj',(.74,.44,.115),.30,.30,patine=(.16,.070,.018),martele=.06,vieux=.6)
    X.pl_b=m_plume_j('plume-bj',(.0020,.016,.090),(.0055,.074,.330),(.0140,.140,.530),.70); X.pl_v=m_plume_j('plume-vj',(.0040,.030,.016),(.0220,.105,.030),(.1000,.200,.036),.80); X.pl_t=m_plume_j('plume-tj',(.0025,.020,.018),(.0080,.075,.045),(.0400,.165,.060),.80); X.pl_r=m_plume_j('plume-rj',(.050,.0025,.0040),(.260,.0085,.0150),(.420,.0200,.0240),0,(.50,.13,.11))
    X.oeil=m_uni('oeil-j',(.66,.200,.006),.10,0,.30); q=X.oeil.node_tree.nodes['Principled BSDF']; q.inputs['Emission Color'].default_value=(1.,.30,.01,1); q.inputs['Emission Strength'].default_value=.22; X.paup=m_uni('paup-j',(.0060,.020,.010),.55,0,.3); X.bras=m_uni('bras-j',(.010,.060,.026),.7,0,.35); X.langue=m_uni('langue-j',(.20,.010,.020),.4,0,.1); X.equipe=list(X.equipe)+[X.pl_b]; return X
# ---- les plumes : tout un plumage en quelques objets
_TT=np.array([0,.05,.14,.28,.48,.66,.80,.90,.965,1.]); _TW=PchipInterpolator(_TT,[.09,.13,.40,.74,.96,1.,.84,.55,.28,.02])
class Plumes:
    """chaque plume : le pied, le sens, la face (vers où elle se courbe), longueur, demi-largeur, la courbure (radians), le dévers dans son plan, le roulis"""
    def __init__(s): s.q={}
    def met(s,m,p,d,n,l,w,c=.3,b=0.,ro=0.): s.q.setdefault(m,[]).append((*p,*d,*n,l,w,c,b,ro,random.random(),random.random()))
    def fin(s,sol=0.):
        O=[]; m=15 if PRES else 10; U=A_([-1,-.66,-.30,0,.30,.66,1]) if PRES else A_([-1,-.5,0,.5,1.]); K=len(U); t=np.linspace(0,1,m)**.92; dt=np.diff(t)
        for mat,q in s.q.items():
            q=A_(q,float); n_=len(q); p,d,n=q[:,:3],unit(q[:,3:6]),q[:,6:9]; l,w,c,b,ro,r1,r2=q[:,9:].T; n=unit(n-d*(n*d).sum(1,keepdims=True)+1e-7); x=np.cross(d,n); a=c[:,None]*t**1.25; e=b[:,None]*t**1.3; D=(d[:,None]*np.cos(a)[...,None]+n[:,None]*np.sin(a)[...,None]); D=unit(D*np.cos(e)[...,None]+x[:,None]*np.sin(e)[...,None]); C=p[:,None]+np.concatenate([np.zeros((n_,1,3)),np.cumsum((D[:,1:]+D[:,:-1])/2*dt[None,:,None],1)],1)*l[:,None,None]
            Nn=unit(n[:,None]*np.cos(a)[...,None]-d[:,None]*np.sin(a)[...,None]); Xx=unit(np.cross(D,Nn)); cr,sr=np.cos(ro)[:,None,None],np.sin(ro)[:,None,None]; Xx,Nn=Xx*cr+Nn*sr,Nn*cr-Xx*sr; W=_TW(t)[None]*w[:,None]; R=np.random.default_rng(5); bo=1-.13*R.random((n_,m,2))**2*(t[None,:,None]>.25); f=np.ones((n_,m,K)); f[:,:,0]=bo[:,:,0]; f[:,:,-1]=bo[:,:,1]
            P=C[:,:,None]+Xx[:,:,None]*(W[:,:,None]*U*f)[...,None]+Nn[:,:,None]*(W[:,:,None]*(.26*np.abs(U)**1.5))[...,None]
            if sol>0: P[...,2]=np.maximum(P[...,2],.012+.030*r2[:,None,None]*sol)
            i=(np.arange(n_)[:,None,None]*m*K+np.arange(m-1)[None,:,None]*K+np.arange(K-1)[None,None]); F=np.stack([i,i+1,i+K+1,i+K],-1).reshape(-1,4); br=np.stack(np.broadcast_arrays(U[None,None],t[None,:,None],r1[:,None,None]),-1).reshape(-1,3); O.append(maille_q('plumes-'+mat,P.reshape(-1,3),F,getattr(X,mat),bro=br))
        return O
# ---- la tête, sculptée une fois : le museau vers -Y, la nuque à l'origine (mesures relevées sur l'image)
OEIL=A_((.106,-.272,.032)); TE={}
def sculpte_tete_j(pas=.0056):
    C_=lambda P,rs,rh,k=.022,v=False,e=.030:Chaine(P,rs,rh,(0,0,1),k,v,.006,e); m2=lambda k,P:[(k*x,y,z) for x,y,z in P]
    H=[C_([(0,.12,-.045),(0,.02,.000),(0,-.09,.028),(0,-.19,.040),(0,-.29,.030),(0,-.38,.004),(0,-.440,-.016),(0,-.478,-.028)],[.105,.142,.158,.146,.108,.080,.070,.046],[.105,.118,.108,.096,.080,.062,.050,.032],.03)]
    for k in(-1,1):
        H+=[C_(m2(k,[(.105,.055,-.025),(.140,-.040,-.012),(.142,-.140,-.010),(.110,-.240,-.022),(.078,-.335,-.034)]),[.048,.058,.054,.040,.024],[.050,.050,.042,.030,.020],.034)]      # la joue, large, qui s'affine vers le museau
        H+=[C_(m2(k,[(.046,-.392,.026),(.086,-.330,.043),(.130,-.262,.066),(.160,-.170,.098),(.174,-.080,.122),(.188,-.010,.156)]),[.010,.019,.029,.027,.018,.006],[.010,.017,.022,.020,.015,.006],.014)]      # l'arcade, qui finit en pointe
        H+=[C_(m2(k,[(.030,-.482,-.056),(.062,-.448,-.064),(.082,-.385,-.066),(.104,-.300,-.050),(.134,-.205,-.034),(.158,-.110,-.020),(.160,-.030,-.004)]),[.012,.016,.016,.016,.016,.015,.008],[.016,.018,.017,.015,.015,.013,.008],.010)]      # la lèvre
        H+=[C_(m2(k,[(.036,-.425,.014),(.046,-.460,.006),(.040,-.484,-.008)]),[.017,.019,.012],[.016,.019,.014],.012),C_(m2(k,[(.150,.010,.010),(.178,.075,.020),(.196,.145,.052)]),[.026,.020,.005],[.022,.016,.005],.014),C_(m2(k,[(.150,.020,-.060),(.176,.090,-.066),(.190,.150,-.060)]),[.024,.018,.005],[.022,.015,.005],.014)]
    H+=[C_([(0,-.395,.060),(0,-.28,.108),(0,-.15,.142),(0,-.03,.150),(0,.05,.190)],[.008,.012,.016,.018,.006],[.010,.012,.014,.016,.006],.018)]
    V_,F,U_,W,Ta=peau(H,(-.27,-.56,-.20),(.27,.26,.26),pas); n=np.zeros_like(V_); a,b,c=(V_[F[:,i]] for i in range(3)); fn=np.cross(b-a,c-a); [np.add.at(n,F[:,i],fn) for i in range(3)]; n=unit(n); n*=np.sign((n*(V_-V_.mean(0))).sum()); q=V_*A_((1,1,1)); q[:,0]=np.abs(q[:,0])
    d=np.linalg.norm((q-OEIL-A_((.020,0,0)))*A_((1,.86,1.12)),axis=1); V_=V_-n*(.030*np.exp(-(d/.037)**4))[:,None]      # l'orbite
    na=np.linalg.norm((q-A_((.060,-.470,.010)))*A_((1,1,.72)),axis=1); V_=V_-n*(.020*np.exp(-(na/.0110)**4))[:,None]+n*(.004*np.exp(-((na-.019)/.006)**2))[:,None]      # la narine et son bourrelet
    lz=np.interp(q[:,1],[-.50,-.448,-.385,-.300,-.205,-.110,-.030],[-.058,-.064,-.066,-.050,-.034,-.020,-.004]); lv=(q[:,2]<lz+.012)&(q[:,1]<.0)&(q[:,0]>.018); lv=lv|(q[:,2]<lz-.004); sc=np.abs(np.sin((q[:,1]+.0)*pi/.0210)); ore=np.where(lv,1.-.62*(1-sc)**2*(q[:,2]>lz-.012),0.); V_=V_+n*(np.where(lv&(np.abs(q[:,2]-lz)<.02),-.0055*(1-sc)**3,0))[:,None]
    az=np.interp(q[:,1],[-.392,-.330,-.262,-.170,-.080],[.026,.043,.066,.098,.122]); ax=np.interp(q[:,1],[-.392,-.330,-.262,-.170,-.080],[.050,.093,.142,.170,.180]); br=(np.abs(q[:,2]-az+.013)<.0105)&(q[:,0]>ax-.012)&(q[:,1]<-.085)&(q[:,1]>-.392); V_=V_+n*np.where(br,.0045*sc-.001,0)[:,None]; ore=np.maximum(ore,br*(1.-.5*(1-sc)**2)); ore=np.maximum(ore,np.exp(-((na-.018)/.006)**2)*.55)
    ore=np.maximum(ore,.30*np.clip((-.452-q[:,1])/.02,0,1)*(q[:,2]>-.045)); TE['haut']=(V_,F,U_,W,Ta,ore)
    B=[C_([(0,.070,-.105),(0,-.05,-.098),(0,-.17,-.092),(0,-.28,-.090),(0,-.38,-.096),(0,-.440,-.092)],[.130,.166,.156,.112,.070,.040],[.050,.044,.034,.028,.034,.020],.02,True)]+[C_(m2(k,[(.144,.020,-.066),(.152,-.09,-.054),(.128,-.20,-.060),(.090,-.300,-.074),(.056,-.385,-.082),(.024,-.440,-.080)]),[.022,.018,.016,.015,.015,.012],[.020,.018,.016,.016,.016,.012],.012) for k in(-1,1)]
    V_,F,U_,W,Ta=peau(B,(-.20,-.50,-.20),(.20,.17,.0),pas); sc=np.abs(np.sin(V_[:,1]*pi/.0210+.6)); hl=V_[:,2]>-.092; TE['bas']=(V_,F,U_,W,Ta,1.-.55*(1-sc)**2*hl)
def _tete_obj(k,nom): V_,F,U_,W,Ta,ore=TE[k]; o=maille_peau(V_,F,U_,W,Ta); o.name=nom; o.data.materials[0]=X.peau_t; [o.data.attributes.new(n,'FLOAT','POINT').data.foreach_set('value',np.asarray(v,'f4')) for n,v in(('or',ore),('chev',np.full(len(V_),3.)))]; return o
def tete_j(M0,ouvre,ferme=False):
    O=[_tete_obj('haut','tete')]; dt=Tubes(10); la=Tubes(6); of=Tubes(6)
    for k in(-1,1):
        if not ferme:
            c=(k*OEIL[0],OEIL[1],OEIL[2]); O+=spheres([c],.0330,X.oeil,3); r=.0337; u=un(A_((k*.86,-.50,.06))); s=un(np.cross(u,Z_)); q=np.cross(s,u); O.append(tube('pup',[tuple(A_(c)+r*(u*cos(a)+q*sin(a))) for a in np.linspace(-.62,.62,9)],lambda t:.0008+.0080*sin(pi*t)**1.1,X.nuit,res=2)); [O.append(tube('paup',[tuple(A_(c)+u*h_+ra*(s*cos(a)+q*sin(a)*.86)) for a in np.linspace(0,tau,25)],ep,X.paup,res=2)) for h_,ra,ep in((.0135,.0318,.0062),(.0030,.0375,.0075))]
        dt.met(lig([(k*.060,-.424,-.052),(k*.061,-.436,-.115),(k*.059,-.434,-.180),(k*.054,-.414,-.246),(k*.052,-.398,-.276)],22),lambda t:.0178*(1-t)**.62+.0010); [dt.met([(k*(.080+.006*i),-.360+.040*i,-.066+.005*i),(k*(.078+.006*i),-.356+.040*i,-.092+.005*i)],lambda t:.0062*(1-t)+.0006) for i in range(5)]
        la.met(lig([(k*.004,-.30,-.074),(k*.006,-.42,-.066),(k*.016,-.49,-.076),(k*.034,-.545,-.100)],16),lambda t:.0055*(1-t)**.5+.0008)
    Mj=M(M0)@M.Translation((0,-.010,-.060))@M.Rotation(ouvre,4,'X')@M.Translation((0,.010,.060)); O+=[dt.fin(X.croc,'crocs'),boite('pal',-.075,.075,-.42,.02,-.068,-.050,X.gueule,.012)]; B=[_tete_obj('bas','mach'),boite('lan',-.055,.055,-.38,.02,-.074,-.066,X.gueule,.006)]
    if ouvre>.28: B.append(la.fin(X.langue,'langue'))
    for o in O: o.matrix_basis=M(M0)@o.matrix_basis
    for o in B: o.matrix_basis=Mj@o.matrix_basis
    return O+B
def repere_t(o,v,up,k,roule=0.): y=-un(v); z=un(A_(up,float)-y*(A_(up,float)@y)); x=np.cross(y,z); c,s=cos(roule),sin(roule); x,z=x*c+z*s,z*c-x*s; R=np.eye(4); R[:3,0],R[:3,1],R[:3,2],R[:3,3]=x*k,y*k,z*k,o; return R
# ---- la couronne, le panache : posés sur la bête au repos, puis attachés à la tête, au cou, à la queue
KT=1.06; V0=A_((0,-1.,-.06)); T0_=FIL[0]+A_((0,-.030,.045))
def couronne():
    """(matière, pied, sens, face, longueur, demi-largeur, courbure, dévers, l'os : -1 la tête, sinon le point du fil)"""
    Q=[]; H=A_((0,-.235+DY,2.775)); G=[('pl_v',30,152,.150,.030,18,.285,.0320,.60),('pl_r',22,146,.145,.042,14,.180,.0215,.4),('pl_r',40,154,.150,.058,8,.500,.0430,.60),('pl_r',40,152,.135,.088,18,.580,.0460,.80),('pl_r',38,150,.120,.122,33,.620,.0480,1.0),('pl_b',34,151,.105,.155,45,.710,.0470,1.1),('pl_b',26,142,.085,.185,62,.690,.0470,1.0),('pl_t',18,120,.070,.200,72,.620,.0450,.80)]
    for j,(m,n,am,R,y,ph,l,w,c) in enumerate(G):
        for i in range(n):
            a=(i+(.0 if j%2 else .0))/(n-1)*2-1; a=rad(am)*(abs(a)**.90*(1 if a>0 else -1))+random.uniform(-.05,.05); g=abs(math.degrees(a)); ex=max(0.,(g-84)/62); f=rad(ph+random.uniform(-5,5)+8*ex+max(0,cos(a))**1.3*(38 if j else 20)); ra=A_((sin(a),0,cos(a))); y_=A_((0,1.,0)); d=ra*cos(f)+y_*sin(f)-Z_*.35*ex; nn=y_*cos(f)-ra*sin(f)-Z_*.45; p=H+ra*(R+random.uniform(-.022,.022))*A_((1.0,1,1.05))+y_*(y+random.uniform(-.012,.012))-Z_*.46*ex*(1 if j else .70)-y_*(.06*ex); os_=-1 if g<80 else .3+2.3*ex; Q.append((m,p,d,nn,l*random.uniform(.90,1.10)*(1-.16*ex)*(1.05 if g<40 and j>1 else 1),w*random.uniform(.9,1.1),c*random.uniform(.7,1.25),(1 if a>0 else -1)*random.uniform(-.05,.30),os_))
    for a,l,w,c,y in((0,.60,.036,.95,.02),(-17,.54,.034,.85,.03),(17,.54,.034,.85,.03),(-34,.44,.032,.75,.04),(34,.44,.032,.75,.04),(-8,.42,.030,.6,-.04),(8,.42,.030,.6,-.04)): a=rad(a); ra=A_((sin(a),0,cos(a))); d=ra*.80+A_((0,.60,0)); Q.append(('pl_b' if abs(a)<.5 else 'pl_t',H+ra*.135+A_((0,y,.0)),d,A_((0,.8,0))-ra*.6+X_*random.choice((-1.1,1.1)),l,w*1.15,c,0.,-1))
    for x,y,z,l,s in((0,-.03,.150,.150,0),(.050,-.045,.140,.120,.30),(-.050,-.045,.140,.120,-.30),(.105,-.030,.120,.125,.55),(-.105,-.030,.120,.125,-.55),(.165,-.030,.080,.110,.9),(-.165,-.030,.080,.110,-.9)): Q.append(('pl_t',T0_+A_((x,y,z))*KT,A_((s,.85,.75)),A_((0,.6,-.6)),l,.024,.1,0.,-1))      # les écailles dressées du front
    return Q
def panache():
    Q=[]; b=FIL[-1]; ps=rad(38); h=A_((sin(ps),cos(ps),0)); nf=np.cross(h,Z_)
    for m,n,am,r,l,w,dv,ns in(('pl_r',17,122,.05,.66,.0780,.75,0),('pl_v',14,116,.045,.45,.0620,.40,1),('pl_v',14,116,.045,.45,.0620,.40,-1),('pl_b',12,108,.04,.28,.0480,.30,2),('pl_b',12,108,.04,.28,.0480,.30,-2),('pl_r',11,112,.03,.150,.0270,.1,3),('pl_r',11,112,.03,.150,.0270,.1,-3)):
        for i in range(n): g=rad(34+am*(2*i/(n-1)-1)+random.uniform(-2.5,2.5)); d=Z_*cos(g)+h*sin(g); Q.append((m,b+d*r+nf*(.013*ns+random.uniform(-.004,.004)),d+nf*.05*ns,nf*(1 if ns>=0 else -1),l*random.uniform(.93,1.06)*(1+.14*cos(g)),w,.10,-dv*(1 if ns>=0 else -1) if ns else -dv,N_-1.))
    return Q
# ---- la pose
def dos_de(T): T=unit(T); a=unit(np.cross(np.broadcast_to(X_,T.shape),T)+1e-7); b=unit(Z_-T*T[:,2:3]+1e-7); w=lis_(.72,.94,np.abs(T[:,2]))[:,None]; return unit(a*w+b*(1-w))
def etat_j(g,x):
    w=tau*x; F=FIL.copy(); D=DOS_L.copy(); i=IDX; cou=np.interp(i,[0,1,2,3,4,5,6,7,8,9],[1,1,.97,.88,.74,.56,.38,.20,.08,0],right=0); s=dict(v=V0+A_((.09*sin(w+.5),0,.03*sin(w+1.4))),g=.03,o=.03+.03*sin(w),bat=0.,leve=0.,ph=w,mort=0.,roule=0.,her=.03*sin(w),sol=0.)
    if g=='repos': F+=cou[:,None]*A_((.035*sin(w),.022*sin(w+1.2),.020*sin(w+2.1))); F[4:7,1]-=.012*sin(w+1)
    if g=='marche':      # il vole : l'onde court le long du corps, les ailes, en flèche vers la queue, battent une fois par cycle (un peu plus repliées quand elles remontent)
        F=fil_vol(w)+A_((0,-.12,.10*cos(w+.5))); T=np.gradient(F,axis=0); D=dos_de(T); h=F[0]; s.update(gros=1.24,v=un(A_((.10*sin(w+.6),-1,-.10+.05*sin(w+1)))),o=1.,bat=-.06+.50*sin(w+.3),leve=-.05+.06*cos(w),vol=.90+.14*cos(w+.3+pi),g=.10+.05*sin(w),her=.10*sin(w+2))
    if g=='attaque':      # il se dresse, ailes ouvertes, puis il frappe, les crochets en avant
        ram=rampe(x,[(0,0),(.28,1),(.43,-1.),(.70,-.90),(1,0)]); r_,a_=max(ram,0),max(-ram,0); F+=cou[:,None]*(A_((0,.30,.20))*r_+A_((0,-1.42,-1.02))*a_); F[4:9]+=A_([.06,.16,.20,.12,.04])[:,None]*A_((0,-.4,.35))*r_+A_([.30,.34,.24,.12,.03])[:,None]*A_((0,-.75,.55))*a_
        s.update(v=un(V0+A_((0,0,.34*r_-.42*a_))),g=rampe(x,[(0,.03),(.22,.40),(.38,.95),(.52,.90),(.62,.12),(1,.03)]),o=rampe(x,[(0,.05),(.24,1.),(.74,.95),(1,.05)]),bat=-.35*r_+.55*a_,leve=.42*r_-.10*a_,her=.30*r_-.10*a_)
    if g=='touche': k=sin(pi*x)*(1-.4*x); F+=cou[:,None]*A_((.26,.30,-.06))*k; F[3:8,1]+=.07*k; s.update(v=un(V0+A_((.55,.10,.42))*k),g=.03+.75*k,o=.05+.55*k,bat=-.30*k,leve=.20*k,her=.25*k,roule=.20*k)
    if g=='mort':
        cri=lis(0,.16,x)*(1-lis(.24,.46,x)); F+=cou[:,None]*A_((.05,.20,.16))*cri; dep=np.interp(i,[0,6,13,20,N_-1],[.20,.17,.12,.10,.22]); e=A_([lis(a,a+.46,x)**1.25 for a in dep]); S_=_sol(); arc=np.sin(pi*np.clip(e,0,1))[:,None]*A_((.10,-.30,.10))*cou[:,None]; F=F*(1-e[:,None])+S_*e[:,None]+arc; reb=.05*sin(pi*min(1,max(0,(x-.72)/.14)))*(x>.72); F[:3,2]+=reb*A_([1,.8,.4]); D=unit(D*(1-e[:,None])+(Z_+A_((0,.10,0)))*e[:,None]); h=e[0]; h4=float(e[5])
        s.update(v=un((V0+A_((0,0,.6*cri)))*(1-h)+A_((-.92,-.42,-.03))*h),g=.03+.85*cri+.24*h,o=rampe(x,[(0,.05),(.14,.85),(.40,.95),(1,.80)]),bat=-.25*cri*(1-h4)+.16*h4,leve=.35*cri*(1-h4)-.10*h4,her=.2*cri-.15*h,roule=.42*h,mort=x,sol=h4)
    s['F'],s['D']=F,D; return s
def ailes(Pl,s,fr,rs):
    """les deux ailes : le bras, les grandes plumes, trois rangs de couvertures dessus, un rang dessous. Repère local : dehors, vers le dos, vers la queue"""
    o=s['o']; oe=lis(0,1,o); O_,S,D,T=fr; la=lambda a,b,q:a*(1-q)+b*q; arm=Tubes(10); pr=A_
    for c in(-1,1):
        A=la(pr((.80*rs,.060,.02)),pr((.78*rs,.085,.0)),oe); E=la(pr((.270,.000,.04)),pr((.560,.130,-.13)),oe); W=la(pr((.390,.120,-.440)),pr((1.060,.090,-.40)),oe); F_=la(pr((.690,.420,-.080)),pr((1.620,.030,-.340)),oe); sou=sin(pi*o); W=W+pr((.10,.0,-.10))*sou; F_=F_+pr((.05,0,-.35))*sou
        vo=s.get('vol',0.); E=la(E,pr((.520,.110,.07)),vo); W=la(W,pr((1.000,.090,.13)),vo); F_=la(F_,pr((1.470,.030,.66)),vo)      # en vol : la main part vers l'arrière
        # le battement tourne autour de l'axe du corps, l'élan lève l'aile vers la tête ; la main traîne derrière le bras
        def tourne(v,k=1.):
            b=(-s['bat'])*oe*k; l=s['leve']*oe*k; v=A_(v,float); x,d,t=v[...,0],v[...,1],v[...,2]; x,t=x*cos(l)+t*sin(l),t*cos(l)-x*sin(l); x,d=x*cos(b)-d*sin(b),d*cos(b)+x*sin(b); return np.stack([x,d,t],-1)
        W2=E+(tourne(W,1.)-tourne(E,1.))*0+(W-E); E_=A+tourne(E-A); W_=E_+tourne(W-E,1.12); Fm=W_+tourne(F_-W,1.30); mo=lambda v:(A_(v)[...,0:1]*S*c+A_(v)[...,1:2]*D+A_(v)[...,2:3]*T); w3=lambda v:O_+mo(v); P=[w3(q) for q in(A,E_,W_,Fm)]; P=[q.reshape(3) for q in P]
        arm.met(lig([tuple(P[0]),tuple((P[0]+P[1])/2),tuple(P[1])],10),lambda t:.095-.012*t); arm.met(lig([tuple(P[1]),tuple(P[1]*.5+P[2]*.5),tuple(P[2])],12),lambda t:.083+.006*t); arm.met(lig([tuple(P[2]),tuple(P[2]*.5+P[3]*.5),tuple(P[3])],12),lambda t:.072*(1-t)**.6+.017)
        n=25; J=[]
        for j in range(n):
            q=j/(n-1); r=la(E,W,q/.52) if q<.52 else la(W,F_,(q-.52)/.48); km=1.06 if q<.52 else 1.22; R=(E_+tourne(r-E,1.12)) if q<.52 else W_+tourne(r-W,1.30)
            d=la(A_((.10-.12*q,.16+.34*q,.98-.10*q)),A_((np.interp(q,[0,.25,.52,.75,1],[.10,.22,.46,.80,1.05]),0,np.interp(q,[0,.25,.52,.75,1],[1.,.98,.88,.56,.02]))),oe); d=la(un(d),un(A_((np.interp(q,[0,.25,.52,.75,1],[.05,.10,.20,.36,.55]),0,1.))),vo); d=un(d); nn=la(A_((.74,-.66,.12)),A_((.0,1.,.0)),oe); l=la(np.interp(q,[0,.3,.52,.8,1],[.52,.92,1.44,1.52,1.60]),np.interp(q,[0,.3,.52,.8,1],[.72,.86,.98,1.12,1.02]),oe); J.append((R,tourne(d,km),tourne(nn,km),l,q))
        for a,b,j in((0,1,0),(1,2,6),(2,3,18)): REPERES.append((P[a],P[b]-P[a],mo(J[j][2]).reshape(3)))
        for j in(0,5,10,13,17,21,24): REPERES.append((w3(J[j][0]).reshape(3),mo(J[j][1]).reshape(3),mo(J[j][2]).reshape(3)))
        for j,(R,d,nn,l,q) in enumerate(J):
            nn=un(nn-d*(nn@d)); st=.0035*(j if oe<.5 else n-j)*(1-.4*oe); w=la(.062,.074,oe)*(1.-.18*q); wv=lambda v:mo(v).reshape(3); p=w3(R-nn*.020+nn*st).reshape(3); f=lambda k:-wv(nn)*k
            Pl.met('pl_b',p,wv(d),f(1.),l*random.uniform(.97,1.03),w,la(.10,-.05,oe)+random.uniform(-.04,.04),c*la(-.05,.18,oe),c*-.16)
            for k,(m,e,lc,wc,h,cu) in enumerate((('pl_b' if j%3 else 'pl_t',.00,.56,.060,.018,.12),('pl_v',-.030,.36,.054,.034,.16),('pl_v' if j%2 else 'pl_t',-.055,.225,.044,.048,.22))): Pl.met(m,w3(R+d*e+nn*(h+st)).reshape(3),wv(d+A_((random.uniform(-.05,.05),0,0))),f(1.),l*lc*random.uniform(.90,1.08),wc*(1-.15*q),cu,c*random.uniform(-.06,.10),c*-.18)
            Pl.met('pl_t' if j%2 else 'pl_b',w3(R-nn*.045+d*-.02).reshape(3),wv(d),f(-1.),l*.40,.056,.10,0.,c*.16)
        # les petites plumes du bras, en tuiles, qui font le tour du bord d'attaque
        for a,b,ra0,ra1,km,ne,q0,q1 in((A,E,.095,.083,1.,5,0,.05),(E,W,.083,.089,1.12,10,0,.5),(W,F_,.089,.034,1.30,12,.5,1.)):
            ta=tourne(A_(b)-A_(a),km); ax=un(ta); d0=J[min(n-1,int(.5*(q0+q1)*(n-1)))][1]; e0=-d0-A_((0,.55,0)); e0=un(e0-ax*(e0@ax)); e1=np.cross(ax,e0)
            for i in range(-1,ne):
                t=(i+.35)/ne; r=la(a,b,t); q=la(q0,q1,t); R=(A+tourne(r-A)) if a is A else (E_+tourne(r-E,km) if a is E else W_+tourne(r-W,km)); d=J[min(n-1,int(q*(n-1)))][1]; ra=la(ra0,ra1,t)
                for z in range(11): th=(z+.5*(i%2))/11*tau; e=e0*cos(th)+e1*sin(th); e2=d-e*(d@e); e2=un(e2+e0*.02); Pl.met('pl_v' if (i+z)%3 else 'pl_t',w3(R+e*ra*.94).reshape(3),mo(un(e2+e*.16+A_((random.uniform(-.08,.08),0,0)))).reshape(3),-mo(e).reshape(3),random.uniform(.125,.165),.040,.35,0.,0.)
        for c_,ra,q in((A,.095,0.),(E_,.096,.05),(W_,.090,.5)):      # l'épaule et les deux coudes, couverts tout autour
            d=J[min(n-1,int(q*(n-1)))][1]
            for z in range(34):
                h_=1-2*(z+.5)/34; th=z*2.39996; e=A_(((1-h_*h_)**.5*cos(th),(1-h_*h_)**.5*sin(th),h_)); e2=d-e*(d@e); e2=un(e2+A_((.01,0,-.02))); Pl.met('pl_v' if z%3 else 'pl_t',w3(c_+e*ra*.95).reshape(3),mo(un(e2+e*.14)).reshape(3),-mo(e).reshape(3),random.uniform(.105,.140),.036,.35,0.,0.)
    return arm
REPERES=[]      # (les os des ailes à cette image, pour la version en volume : creatures360.py)
def monte_j(g,x):
    REPERES.clear(); s=etat_j(g,x); F=s['F']; O=[]; Pl=Plumes(); I=np.linspace(0,N_-1,150); C=CubicSpline(IDX,F)(I); Tn=unit(np.gradient(C,axis=0)); Dc=np.stack([np.interp(I,IDX,s['D'][:,k]) for k in range(3)],1); Dd=unit(Dc-Tn*(Dc*Tn).sum(1,keepdims=True)); ep=1+(s.get('gros',1.)-1)*lis_(2.,7.,I); rs=PchipInterpolator(IDX,RS)(I)*ep; rh=PchipInterpolator(IDX,RH)(I)*ep; C[:,2]=np.maximum(C[:,2],np.minimum(rs,rh)*.96)
    corps=Chaine(C,rs,rh,Dd,.05,ech=.092); rm=max(rs.max(),rh.max()); V_,Fa,U_,W,Ta=peau([corps],C.min(0)-rm-.05,C.max(0)+rm+.05,.013 if PRES else .019); _,ip=corps.arbre.query(V_); U_[:,0]=(corps.u[ip]+((V_-corps.C[ip])*corps.T[ip]).sum(1))/corps.ech; nb=max(6,round(tau*float(np.median(corps.rs))/corps.ech)); an=np.abs(U_[:,1]/nb*tau); chev=pi-np.minimum(pi,an); o=maille_peau(V_,Fa,U_,W,Ta); chev=chev*np.interp(ip/len(corps.C),[NC/N_*.92,NC/N_*1.12,.80,.95],[1.,.70,.70,1.]); [o.data.attributes.new(n,'FLOAT','POINT').data.foreach_set('value',v.astype('f4')) for n,v in(('chev',chev),('or',np.zeros(len(V_))))]; O.append(o)
    au=lambda i,A:A_([np.interp(i,I,A[:,k]) for k in range(3)])
    def rep(i,C=C,Tn=Tn,Dd=Dd): T=un(au(i,Tn)); D=au(i,Dd); D=un(D-T*(D@T)); return au(i,C),np.cross(T,D),D,T
    def dessus(i,a,e=0.): p,S,D,T=rep(i); u=S*sin(a)*np.interp(i,I,rs)+D*cos(a)*np.interp(i,I,rh); n=un(S*sin(a)/np.interp(i,I,rs)+D*cos(a)/np.interp(i,I,rh)); return p+u+n*e,n,T,D,S
    # la tête, puis tout ce qui est attaché : chaque plume garde sa place par rapport à son os
    Rm=repere_t(C[0]+(T0_-FIL[0]),un(s['v']),Z_,KT,s['roule']); O+=tete_j(M(Rm.tolist()),s['g'],s['mort']>.72); Q0=repere_t(T0_,un(V0),Z_,KT)
    if not REPOS:
        c_=CubicSpline(IDX,FIL)(I); t_=unit(np.gradient(c_,axis=0)); d_=np.stack([np.interp(I,IDX,DOS_L[:,k]) for k in range(3)],1); REPOS['f']=lambda i:rep(i,c_,t_,unit(d_-t_*(d_*t_).sum(1,keepdims=True)))
    h=s['her']; Mt=Rm@np.linalg.inv(Q0); e0=random.getstate(); random.seed(21); Q=couronne(); Qp=panache(); random.setstate(e0); cp,sp=np.cos(s['ph']),np.sin(s['ph'])
    for m,p,d,n,l,w,c,b,os_ in Q+Qp:
        if os_<0: R=Mt[:3,:3]/1.; p=R@p+Mt[:3,3]; d=R@d; n=R@n; k=h; d=un(d)-un(n)*k
        else:
            a,b_=REPOS['f'](os_),rep(os_); q=A_([(p-a[0])@v for v in a[1:]]); p=b_[0]+sum(v*z for v,z in zip(b_[1:],q)); d=sum(v*(d@z) for v,z in zip(b_[1:],a[1:])); n=sum(v*(n@z) for v,z in zip(b_[1:],a[1:]))
            d=un(d)-un(n)*(h if os_<N_-2 else 0)
        Pl.met(m,p,d,n,l,w,c+.05*sin(s['ph']+p[2]*3),b)
    if s['sol']>0: pass
    # le plumage du corps : les flancs du cou, la ligne du dos
    for r,i in enumerate(np.linspace(1.6,8.6,19)):
        for c in(-1,1):
            for z,a in enumerate((26,50,74,98,120)):
                if i<2.6 and a>100: continue
                p,n,T,D,S=dessus(i+random.uniform(-.06,.06),c*rad(a+(12 if r%2 else 0)+random.uniform(-3,3)),-.010); Pl.met(('pl_b','pl_t','pl_b','pl_v')[(r+2*z)%4] if i<7 else ('pl_t','pl_v')[(r+z)%2],p,T*.95+n*.26-S*c*.10*(a>90),-n,random.uniform(.19,.25)*np.interp(i,[1.6,3,7,8.6],[.75,1.,1.,.75]),.036,.22,c*random.uniform(-.08,.08))
    for i in np.linspace(9.0,N_-3.2,62):
        r=np.interp(i,I,rs)/.19; dd=1 if i>NC+8 else 0
        for a in((-30,0,30) if dd else (0,)): p,n,T,D,S=dessus(i+random.uniform(-.05,.05),rad(a+random.uniform(-6,6)),-.008); Pl.met('pl_b' if a==0 or dd else 'pl_t',p,T*.95+n*(.20 if a else .26)+S*sin(rad(a))*.15,-n,random.uniform(.20,.27)*(1.15 if dd else 1)*r**.5,.042*r**.5,.24,random.uniform(-.10,.10))
    fr=rep(IW)
    if s.get('vol'): T=un(A_((0,1.,-.10+.05*sin(s['ph'])))); D=un(Z_-T*T[2]); fr=(fr[0],np.cross(T,D),D,T)      # en vol, les ailes suivent la route et non le cou, qui plonge
    arm=ailes(Pl,s,fr,float(np.interp(IW,I,rs))); O.append(arm.fin(X.bras,'bras')); O+=Pl.fin(s['sol']); return O
REPOS={}
class Serpent(Hydre):
    def __init__(s): s.cap=bpy.data.objects.new('cap',None); bpy.context.scene.collection.objects.link(s.cap); s.cap.scale=(TAILLE,)*3; s.mob=[]; sculpte_tete_j(.0056 if PRES else .0080)
if __name__=='__main__':
    if sys.argv[1]=='motif': print(motif())
    else: H_.monte=monte_j; H_.principal(NOM,matieres_serpent,Serpent,CADRE)
