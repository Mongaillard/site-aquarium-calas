# boreens5.py : l'élan et le renne de monte, et leurs cavaliers : l'archer des bois, l'éclaireuse.
# Les corps sont sculptés dans boreens_corps.py ; ici la robe, le poil, la ramure, les sabots, le harnais, puis qui les monte.
from boreens_betes import *; from boreens4 import _etoffes,gilet_poil,gilet_cuir,calotte_n,tetes_n,capuche_,BLOND,ROUX,CENDRE,BRUN,GRIS
from boreens2 import arc_n,lance_n; from cavaliers import carquois_,flamme_; from boreens_betes import _joint
MO.LUPINS.update(('elan','renne')); MO.OREILLE.update(elan=((.088,-.045,.055),(.250,-.150,.115)),renne=((.070,-.035,.048),(.190,-.125,.095))); MO.COUT.update({k:((1.12,1.36),(1.06,1.26),(.78,.98)) for k in('elan','renne')})
RAYONS.update(elan={'pelvis':.31,'bassin':.27,'rein':.30,'cou1':.24,'cou2':.20,'cou3':.17,'tete':.11},renne={'pelvis':.31,'bassin':.28,'rein':.30,'cou1':.22,'cou2':.17,'cou3':.14,'tete':.09})
SELLES.update(elan=dict(siege=(0,-.140,1.690),etrier=(.385,-.300,.900),garrot=(0,-.50,1.88)),renne=dict(siege=(0,-.150,1.590),etrier=(.385,-.300,.843),garrot=(0,-.50,1.74)))
# ---- les robes
def tete_c(nom,P):
    """la part de la tête : la gorge et le fanon, dessous, restent à l'encolure"""
    w=tete_u(nom,P)[1]; return est_tete(nom,P)*(st(w,-.240,-.180) if nom=='elan' else st(w,-.195,-.145))
def fond_(C,S_,te,k=.62):
    """la peau sous le poil : de sa couleur, en plus sombre, sauf où elle est nue"""
    m=np.where(C.sum(1,keepdims=True)<.10,0.,1.); return C*(1-m)+S_*k*m
def robe_elan(P,n):
    """brun presque noir au ventre et aux flancs, plus clair sur la bosse, les membres gris pâle, le mufle gris-brun"""
    x,s,z=P[:,0],-P[:,1],P[:,2]; ax=np.abs(x); u,w,_=tete_u('elan',P); te=tete_c('elan',P); g=bosses(P,6)*.5+bosses(P,17,3.)*.35; k1=len(P); T=lambda c:np.tile(np.array(c,float),(k1,1))
    def mel(A,k,c): k=np.clip(k,0,1)[:,None]; A[:]=A*(1-k)+np.array(c)*k
    C=T((.200,.140,.100)); S_=T((.215,.128,.074)); mel(S_,st(g,-.25,.45)*.50,(.120,.068,.040)); mel(S_,st(n[:,2]+.3*g,.30,.95)*st(z,1.35,1.55)*(1-te)*.70,(.330,.215,.130)); mel(S_,st(-n[:,2]+.25*g,.10,.8)*(z>.80)*(1-te)*.80,(.075,.044,.028)); mel(S_,st(s,.62,.86)*(1-te)*.45,(.105,.062,.038)); ja=1-st(z+.10*g,.66,.96); mel(S_,ja*.92,(.520,.420,.315)); mel(S_,(1-st(z+.05*g,.10,.20))*.7,(.200,.145,.100))
    mel(S_,te*.70,(.230,.142,.088)); mel(S_,te*st(w,.03,.08)*st(u,.02,.22)*(1-st(u,.55,.8))*.55,(.125,.076,.048)); mel(S_,te*st(u,.58,.80)*.85,(.300,.215,.150)); mel(S_,te*st(-w,.05,.09)*st(u,.50,.70)*.55,(.42,.33,.25)); oe=np.exp(-(((u-.305)/.055)**2+((w-.036)/.022)**2)**1.4)*(ax>.05)*te; mel(S_,oe*.9,(.050,.032,.024)); mel(C,oe,(.016,.012,.010))
    na=te*np.exp(-(((u-.945)/.050)**2+((w+.005)/.050)**2)**1.5)*(ax>.060); mel(S_,na,(.030,.022,.019)); mel(C,na,(.014,.011,.010)); tr=te*st(u,.985,1.01)*(1-st(ax,.030,.045))*st(w,-.10,-.06); mel(C,tr,(.022,.017,.015)); mel(S_,tr,(.05,.036,.030)); li=te*np.exp(-((w-np.interp(u,[.66,.78,.90,1.03],[-.084,-.094,-.106,-.124]))/.011)**2)*st(u,.63,.68); mel(C,li,(.018,.013,.012)); mel(S_,li,(.045,.030,.024)); return fond_(C,S_,te),S_
def robe_renne(P,n):
    """gris-brun sur le dos, l'encolure et le jabot crème, les flancs barrés de clair, les membres sombres chaussés de blanc"""
    x,s,z=P[:,0],-P[:,1],P[:,2]; ax=np.abs(x); u,w,_=tete_u('renne',P); te=tete_c('renne',P); g=bosses(P,6)*.5+bosses(P,17,3.)*.35; k1=len(P); T=lambda c:np.tile(np.array(c,float),(k1,1))
    def mel(A,k,c): k=np.clip(k,0,1)[:,None]; A[:]=A*(1-k)+np.array(c)*k
    C=T((.16,.125,.10)); S_=T((.430,.320,.230)); mel(S_,st(g,-.25,.45)*.45,(.300,.215,.150)); mel(S_,st(n[:,2]+.3*g,.35,.95)*(z>1.2)*(1-te)*.60,(.250,.175,.120)); mel(S_,np.exp(-((z+.05*g-1.00)/.075)**2)*(1-st(s,.30,.5))*st(s,-.40,-.25)*.65,(.700,.590,.470)); mel(S_,st(-n[:,2]+.2*g,.25,.8)*(z>.75)*(1-te)*.75,(.740,.640,.520))
    co=st(s+.35*(1.35-z)+.05*g,.46,.66)*(1-te); mel(S_,co*st(z,.94,1.10)*.94,(.930,.835,.715)); fe=1-st(s,-.72,-.62); mel(S_,fe*st(z,1.0,1.14)*.92,(.930,.850,.740)); ja=1-st(z+.08*g,.62,.92); mel(S_,ja*.90,(.180,.120,.080)); mel(S_,np.exp(-((z-.155)/.040)**2)*.85,(.800,.710,.600)); mel(S_,(1-st(z,.085,.115))*.8,(.12,.085,.06))
    mel(S_,te*.85,(.235,.165,.115)); mel(S_,te*st(w,.02,.06)*(1-st(u,.60,.80))*.5,(.150,.100,.070)); mel(S_,te*st(u,.72,.84)*.92,(.850,.760,.650)); mel(S_,te*st(-w,.045,.08)*.60,(.720,.620,.510)); oe=np.exp(-(((u-.315)/.050)**2+((w-.030)/.018)**2)**1.4)*(ax>.045)*te; mel(S_,np.exp(-(((u-.315)/.085)**2+((w-.030)/.036)**2)**2)*(ax>.045)*te*.6,(.55,.45,.36)); mel(S_,oe,(.050,.034,.026)); mel(C,oe,(.016,.012,.010))
    na=te*np.exp(-(((u-.940)/.035)**2+((w-.006)/.024)**2)**1.5)*(ax>.036); mel(S_,na,(.045,.032,.026)); mel(C,na,(.018,.014,.012)); li=te*np.exp(-((w+.043)/.008)**2)*st(u,.72,.77); mel(C,li,(.03,.022,.019)); mel(S_,li,(.10,.072,.056)); return fond_(C,S_,te),S_
def poil_c(nom,H,cou_):
    """densité, longueur, sens, redressement : ras aux membres et à la tête, long à la bosse, au jabot, au fanon"""
    el=nom=='elan'
    def f(P,n):
        x,s,z=P[:,0],-P[:,1],P[:,2]; u,w,d=tete_u(nom,P); te=tete_c(nom,P); un=np.ones(len(P)); o=0*un; ja=1-st(z,.66,1.0); cou=st(s,.46,.70)*(1-te)*(1-ja); des=st(-n[:,2]-.55*n[:,1],-.15,.65); go=cou*des; bo=st(n[:,2],.25,.8)*st(s,.12,.34)*(1-te); ve=st(-n[:,2],.3,.8)*(1-ja)*(1-te)
        lo=.024+.012*ve; lo=lo+((.020*cou+.030*bo+.034*go) if el else (.022*cou+.088*go)); lo=lo*(1-ja)+(.0105+.012*st(z,.5,.95))*ja; fa=(1-te)*st(s,1.0,1.03)*(1-st(z,1.50,1.60)) if el else o; lo=np.maximum(lo,.115*fa); lo=lo*(1-te)+(.0125-.0050*st(u,.35,.8)+.010*st(-u,-.14,.02))*te
        de=48000*(1+.45*te)*(1+.45*ja)*(1-.15*go); de=de*(1-te*st(u,.985,1.01)*(1-st(np.abs(x),.030,.045))); de[z<.075]*=.02; re=.30+(.14 if el else .26)*go-.14*te-.06*ja; cv=cou_(P,n); lo=np.where(cv,np.minimum(lo,.013),lo); re=np.where(cv,.08,re); de=np.where(cv,de*.45,de)
        se=np.stack([o,un,-.34-.45*np.abs(n[:,0])],1); jb=np.stack([o,un*.15,-un],1); av=np.stack([np.sign(x)*.10,un*.50,-un],1); t_=np.stack([np.sign(x)*.12,d[0]*un,-d[1]*un-.10],1)
        for k,v in((ja,jb),(cou,av),(te,t_)): se=se*(1-k[:,None])+v*k[:,None]
        se=unit(se)
        for t in(.5,1.):
            k=~cv&cou_(P+se*(lo*t)[:,None]-n*.005,n); lo=np.where(k,np.minimum(lo,lo*t*.55+.006),lo); re=np.where(k,re*.5,re)
        return de,lo,se,re
    return f
# ---- les ramures
def bois_m(nom,c):
    """le bois d'une ramure : grenu, veiné en long, ses creux sombres, ses pointes usées et claires (attribut « use »)"""
    m,t,p=nt(nom); a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='use'; n1,n2=bruitr(t,14,4),bruitr(t,95,4,rug=.6); k=mixc(t,plage(t,n1,.30,.72,0.,1.),tuple(q*.55 for q in c),tuple(min(1,q*1.25) for q in c)); k=mixc(t,plage(t,n2,.50,.72,0.,.55),k,tuple(q*.34 for q in c)); k=mixc(t,a.outputs['Fac'],k,(.72,.61,.46)); L(t,creuse(t,k,.05,.6,(.02,.013,.009)),p.inputs['Base Color']); L(t,plage(t,n2,.3,.7,.62,.42),p.inputs['Roughness']); relief(t,p,(n1,.30,.010),(n2,.60,.0045)); return m
def use_(o,v): a=o.data.attributes.new('use','FLOAT','POINT'); a.data.foreach_set('value',np.asarray(v,'f4')); return o
def palette_elan(k,mat,g=1.,graine=3):
    """une palette : dessinée à plat (a vers le dehors, b vers l'arrière), épaissie, puis cintrée vers le haut"""
    from skimage.measure import marching_cubes; R=random.Random(graine); T=[([(0,0),(.10,-.012),(.20,.006)],(.031,.034,.042)),([(.20,.006),(.34,.05),(.47,.13),(.55,.22)],(.045,.085,.118,.100)),([(.33,.07),(.40,.20),(.44,.31)],(.075,.090,.062)),([(.17,-.005),(.25,-.10),(.31,-.205)],(.034,.046,.026)),([(.27,-.13),(.37,-.185),(.43,-.215)],(.028,.017,.005)),([(.30,-.19),(.315,-.29),(.345,-.355)],(.024,.015,.005)),([(.22,-.08),(.225,-.17),(.215,-.225)],(.024,.013,.004))]
    c0=np.array((.47,.14))
    for an,l in((-46,.275),(-24,.300),(-3,.325),(17,.340),(37,.345),(57,.335),(79,.330),(101,.300),(124,.255)): e=an+R.uniform(-4,4); l*=R.uniform(.92,1.08); f=lambda r,q=0.:tuple(c0+r*np.array((cos(rad(e+q)),sin(rad(e+q))))); T.append(([f(.07),f(.62*l,1.),f(l,5.)],(.046,.022,.0045)))
    p=.0060 if FIN else .0085; A=np.arange(-.05,.90,p); B=np.arange(-.44,.56,p); C=np.arange(-.054,.055,p); a,b=np.meshgrid(A,B,indexing='ij'); D=np.full(a.shape,9.)
    for P_,r in T:
        for (p0,p1),(r0,r1) in zip(zip(P_,P_[1:]),zip(r,r[1:])): v=np.array(p1)-p0; t=np.clip(((a-p0[0])*v[0]+(b-p0[1])*v[1])/(v@v),0,1); q=np.hypot(a-p0[0]-t*v[0],b-p0[1]-t*v[1])-(r0+(r1-r0)*t); h=np.maximum(.022-np.abs(D-q),0)/.022; D=np.minimum(D,q)-h*h*.022*.25
    h=.0290*(1-st(a,.10,.32))+.0125+.006*np.exp(-((b-.02-.35*(a-.2))/.05)**2)*st(a,.1,.3); F=np.sqrt(np.maximum(D+h,0)**2+(C[None,None,:]*np.ones(D.shape+(1,))).transpose(2,0,1)**2)-h; F=np.where(F.min(0)[None]<9,F,F).transpose(1,2,0); V_,Fa,_,_=marching_cubes(F,0.,spacing=(p,)*3); V_=V_+[A[0],B[0],C[0]]
    aa,bb,cc=V_.T; bord=np.array([D[min(int((x-A[0])/p),D.shape[0]-1),min(int((y-B[0])/p),D.shape[1]-1)] for x,y in zip(aa,bb)]); use=st(np.hypot(aa-c0[0],bb-c0[1]),.20,.34)*.85*(aa>.25); use=np.maximum(use,st(-bb,.20,.34)*.85); cc=cc+.42*np.maximum(np.abs(bb-.05)-.02,0)**2*st(aa,.1,.35)+.005*np.sin(aa*31+bb*17)
    t=np.linspace(0,1.0,200); th=rad(-4)+rad(60)*np.clip(t/.72,0,1)**1.25; X_=np.r_[0,np.cumsum(np.cos(th))[:-1]*(t[1]-t[0])]; Z_=np.r_[0,np.cumsum(np.sin(th))[:-1]*(t[1]-t[0])]; q=np.maximum(aa,0); tt=np.interp(q,t,th); x=np.interp(q,t,X_)+np.minimum(aa,0)-cc*np.sin(tt); z=np.interp(q,t,Z_)+cc*np.cos(tt); ti=rad(24); y=bb*cos(ti)+.10*q; z=z+bb*sin(ti)*st(aa,.05,.3); Q=np.stack([k*x*g,y*g,z*g],1); Fa=Fa if k<0 else Fa[:,::-1]
    o=objet('bois',Q.tolist(),Fa.tolist(),mat); return use_(o,use)
def ramure_elan(H,X):
    m=bois_m('bois-elan',(.285,.185,.105)); O=[]; at=autour_t(H)
    for k,gr in((1,3),(-1,8)):
        p,nn=sol_(H,*at(k*.72,.030)); o=palette_elan(k,m,1.06,gr); p=p-nn*.034-P3(k*.030,0,0); o.data.transform(M.Translation(V(p))); O.append(lie(o,H['arm'],'tete')); r=.040; e=unit(np.array([k*1.,0,.05])); b=np.cross(e,[0,1.,0]); O.append(lie(use_(q:=maille(tube('meule',[tuple(p+nn*.034+e*.034+(P3(0,1,0)*cos(a)+b*sin(a))*r*(1+.05*sin(a*7))) for a in np.linspace(0,2*pi,29)[:-1]],.0125,m,ferme=True,res=2)),np.zeros(len(q.data.vertices))),H['arm'],'tete'))
    return O
def ramure_renne(H,X):
    """de longues perches en C, un andouiller en pelle au-dessus du front, la fourche du second, les pointes du haut"""
    m=bois_m('bois-renne',(.330,.225,.135)); O=[]; from scipy.interpolate import PchipInterpolator as Pc
    G=[([(.045,1.000,1.690),(.105,.925,1.785),(.190,.800,1.895),(.262,.690,2.030),(.300,.665,2.185),(.285,.745,2.330),(.235,.870,2.420),(.200,.965,2.450)],.0235,.0085),([(.075,.965,1.745),(.120,1.055,1.795),(.150,1.150,1.880),(.150,1.200,1.965)],.0170,.0032),([(.140,1.110,1.845),(.185,1.165,1.850),(.205,1.225,1.905)],.0135,.0028),([(.149,1.165,1.905),(.120,1.225,1.945),(.105,1.265,2.000)],.0120,.0028),([(.300,.668,2.140),(.335,.590,2.190),(.340,.540,2.260)],.0135,.0028),([(.292,.720,2.295),(.335,.705,2.395),(.340,.745,2.490)],.0130,.0028),([(.262,.810,2.380),(.290,.835,2.490),(.278,.890,2.570)],.0130,.0028),([(.225,.895,2.430),(.230,.955,2.525),(.210,1.010,2.585)],.0120,.0028)]
    for k in(1,-1):
        f=1. if k>0 else .62; pe=[([(.050,.995,1.715),(.045,1.095,1.765),(.030,1.095+.105*f,1.800)],.0165,.0150),([(.034,1.09+.10*f,1.800),(.030,1.10+.17*f,1.850),(.026,1.10+.20*f,1.900)],.0145,.003),([(.034,1.09+.09*f,1.795),(.028,1.10+.20*f,1.795),(.024,1.10+.27*f,1.825)],.0145,.003),([(.034,1.09+.09*f,1.790),(.026,1.10+.17*f,1.752),(.022,1.10+.24*f,1.738)],.0130,.003)]
        for P_,r0,r1 in G+pe:
            P_=np.array(P_); t=np.linspace(0,1,len(P_)); j=len(P_)*(6 if FIN else 3); C=np.stack([Pc(t,P_[:,i])(np.linspace(0,1,j)) for i in range(3)],1); o=maille(tube('bois',[(k*c[0],-c[1],c[2]) for c in C],lambda u,r0=r0,r1=r1:(r0+(r1-r0)*u**.85)*(1+.05*sin(u*23)),m,res=4 if FIN else 2)); q=np.array([v.co for v in o.data.vertices])*[k,-1,1]; d=np.linalg.norm(q[:,None]-C[None],axis=2).argmin(1)/(j-1); O.append(lie(use_(o,st(d,.55,1.)*.85*(1 if len(P_)<8 else .3)),H['arm'],'tete'))
        O.append(lie(use_(q:=maille(tube('meule',[(k*(.052+.034*cos(a)*.8),-(.992-.034*cos(a)*.55),1.700+.034*sin(a)*.2+.034*cos(a)*.35*0-.0+.030*sin(a)) for a in np.linspace(0,2*pi,21)[:-1]],.0085,m,ferme=True,res=2)),np.zeros(len(q.data.vertices))),H['arm'],'tete'))
    return O
# ---- les bêtes nues
def sabot_fendu(x,s0,mat,w,l,h):
    """deux onglons en amande, la pince pointue tournée vers l'autre, la muraille qui descend en pente et ses stries"""
    O=[]; n=26; pr=[(.0,.95),(.006,1.),(.22,.97),(.50,.88),(.78,.78),(.95,.70),(1.,.62)]
    for e in(-1,1):
        vs=[]
        for t,q in pr:
            for a in np.linspace(0,2*pi,n+1)[:-1]:
                f=max(sin(a),0); av=l*(.60 if sin(a)>0 else .40)*sin(a)*q-.034*t; la=w*cos(a)*q*(1-.42*f**2.2)*(1+.012*sin(t*40)); vs.append((x+e*(w*.98+.003-.013*f**2)+la,-(s0-.60*l+av),h*t))
        fs=[(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n) for i in range(len(pr)-1) for j in range(n)]+[tuple(range(n)),tuple(range((len(pr)-1)*n,len(pr)*n))[::-1]]; O.append(objet('onglon',vs,fs,mat))
    return O
def cervide(nom,X):
    el=nom=='elan'; H=bete_n(nom,X,robe_elan if el else robe_renne); arm=H['arm']; O=H['O']; noir=m_uni('pupille-m',(.003,.0025,.0025),.06,0,.5); pau=m_uni('paupiere-m',(.020,.015,.012),.45); corne=cuir_('corne-m',(.036,.028,.023),.36,.5,.5); H['oreilles']=[]
    O+=yeux_ours(H,m_uni('iris-c',(.095,.042,.018),.05,0,.5),noir,pau,**(dict(t=.300,e=.036,x=.100,r=.0250) if el else dict(t=.310,e=.030,x=.082,r=.0235)),regard=(.90,-.40,.12)); at=autour_t(H)
    for c,k in(('l',1),('r',-1)):
        p0,_=sol_(H,*at(k*1.12,-.050 if el else -.040)); lo,la=(.235,.066) if el else (.165,.050); ax=unit(np.array([k*.80,.42,.34])); fa=np.array([k*.30,-.80,.10]); fa=unit(fa-ax*(fa@ax)); a1=lie(dresse(feuille(lo,la,.036,m_uni('oreille-m',(.15,.10,.075) if el else (.40,.30,.23),.65),.55,1.8),p0-ax*.028,ax,fa),arm,'oreille_'+c); q,f_=tri(a1); peint(a1,np.tile(np.array((.09,.06,.045) if el else (.26,.19,.14)),(len(q),1))); O.append(a1)
        def rg(P_,n_,p0=p0,ax=ax,fa=fa,lo=lo): t=np.clip((P_-p0)@ax/lo,0,1); ded=(n_@fa)>.25; return np.where(ded,26000.,70000.),np.where(ded,.030,.014)*(1.1-.45*t),unit(np.tile(ax,(len(P_),1))+(P_-(p0+ax*(((P_-p0)@ax)[:,None])))*1.5),np.where(ded,.45,.22)
        H['oreilles'].append((a1,q,f_,np.tile(np.array((.170,.108,.068) if el else (.560,.450,.350)),(len(q),1)),rg))
        for g_,x,s in(('av',AL.XAV,MC.OS[nom]['pince_av'][0]),('ar',AL.XAR,MC.OS[nom]['pince_ar'][0])): O+=[lie(q,arm,f'sabot_{g_}_{c}') for q in sabot_fendu(x*k,s+.020,corne,*((.036,.158,.104) if el else (.046,.150,.098)))]
    O+=ramure_elan(H,X) if el else ramure_renne(H,X); return H
# ---- le harnais
def mats_harnais(X):
    X.g_plaque,X.g_masque,X.g_poitrail=(grave_('g_'+k,'nor-'+k,.72,.42,c=(.86,.86,.88),prof=.0048,vieux=.9) for k in('plaque','masque','poitrail')); X.laiton=metal_('laiton',(.60,.42,.18),.32,.45,patine=(.10,.06,.03),martele=.15,vieux=.9); X.jonc=metal_('jonc-n',(.46,.46,.48),.34,.55,patine=(.05,.045,.04),martele=.3,vieux=.95); X.laine_h=laine_epaisse('laine_h',cote=.070,l=.080); X.equipe+=[X.laine_h]; X.bride=X.cuirn; X.or_=X.acier; X.selle=cuir_('selle_n',(.052,.025,.013),.45,.5)
def etoffe_c(H,X,G,mat,dec=.030,bas=None,nom='tapis'):
    """une étoffe posée sur la bête d'après une grille de rayons ; la lisière tissée suit le bord du bas"""
    P,Nn=nappe(H,G,dec,3); n,m=P.shape[:2]; o=drape(H,nom,[[tuple(p) for p in l] for l in P],mat,voisins(dos_(H)),.010); lu=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[-1],axis=0),axis=1))]; lv=np.linalg.norm(np.diff(P,axis=0),axis=2); hv=np.concatenate([np.cumsum(lv[::-1],0)[::-1],np.zeros((1,m))]); lez_(o,np.stack([np.tile(lu,(n,1))+5,hv,np.tile(np.minimum(lu,lu[-1]-lu),(n,1))+.2],-1).reshape(-1,3)); return o
def licol_n(H,X,nez=.56,sangle=.036):
    """la bride : muserolle, montants, têtière derrière les oreilles, frontal clouté, sous-gorge"""
    at=autour_t(H); t_=lambda p:{'tete':1.}; O=[]; te=-.070; f=lambda a:te+(nez-te)*st(abs(a),.78,1.86)
    O+=courroie(H,X,[at(a,nez) for a in np.linspace(-pi,pi,48)],sangle*1.1,dec=.018,poids=t_,clous=8); O+=courroie(H,X,[at(a,f(a)) for a in np.linspace(-1.88,1.88,60)],sangle,dec=.019,poids=t_,boucle=.80); O+=courroie(H,X,[at(a,.145-.05*st(abs(a),1.0,1.5)) for a in np.linspace(-1.56,1.56,34)],sangle*1.1,dec=.018,poids=t_,clous=9); O+=courroie(H,X,[at(a,.170) for a in np.linspace(1.42,2*pi-1.42,34)],sangle*.9,dec=.018,poids=t_)
    H['mors']={}
    for k in(1,-1):
        p,q=sol_(H,*at(k*1.86,nez)); p=p+q*.032; O.append(lie(maille(tube('anneau',[tuple(p+P3(0,.021*cos(a),.021*sin(a))) for a in np.linspace(0,2*pi,17)[:-1]],.0052,X.laiton,ferme=True,res=2)),H['arm'],'tete')); H['mors'][k]=p-P3(0,0,.021)
        p,q=sol_(H,*at(k*1.52,.100)); p=p+q*.036; O.append(lie(_joint('houppe',[boule_('noeud',tuple(p),.017,X.laiton,n=2),tube('houppe',[tuple(p-P3(0,0,.012)),tuple(p-P3(0,-.006,.060)),tuple(p-P3(0,-.010,.125))],lambda u:.0130+.0150*u**.6-.012*st(u,.9,1.),X.laine,res=3)]),H['arm'],'tete'))
    return O
def harnais_c(H,X,l1=1.02,poil='brun',pan=(-.30,.28),plastron=(.62,1.06),sac=False,haut=.16):
    """la housse du camp, la peau, la selle, le poitrail de laine et son disque, les sangles, l'avaloire"""
    O=[]; at=autour_t(H); ac=autour_c(H,.30); s_=X.f_brun; X.f_brun=getattr(X,'f_'+poil); f=toison_dos(H,X,-.42,.36,.52,.028); X.f_brun=s_; O.append(f); H['peau_j']=f
    for k in(1,-1): O+=tapis_n(H,X,pan[0],pan[1],.26,l1,X.laine_h,.036,k)
    d_=dos_(H); O+=selle(d_,X,X.selle,X.cuirn,haut=haut,dec=.054,quartier=.22)
    from mathutils.bvhtree import BVHTree; q0,F0=H['P'],[tuple(map(int,t)) for t in H['Ft']]
    for o in O:
        if o.name.startswith(('tapis','quartier')): q,F_=tri(o); F0=F0+[tuple(i+len(q0) for i in t) for t in F_]; q0=np.concatenate([q0,q])
    dd=dict(d_,bv=BVHTree.FromPolygons([V(p) for p in q0],F0))
    for s,b in((.200,.42),(-.110,.42)):
        for k in(1,-1): O+=courroie(dd,X,[(P3(k*cos(a)*1.4,-s,1.10+sin(a)*1.4),P3(-k*cos(a),0,-sin(a))) for a in np.linspace(.42,-1.62,44)],.044,dec=.020,boucle=b)
    # le poitrail : une bavette de laine en pointe, la courroie cloutée par-dessus, le disque gravé
    z0,z1=plastron; am=1.18; ht=lambda a:z1+.085*(abs(a)/am)**1.6; ba=lambda a:z0+(z1-.03-z0)*(abs(a)/am)**.85; O.append(etoffe_c(H,X,[[ac(a,ht(a)+(ba(a)-ht(a))*v) for a in np.linspace(-am,am,41)] for v in np.linspace(0,1,14)],X.laine_h,.030))
    O+=courroie(H,X,[ac(a,z1-.012+.085*(abs(a)/am)**1.6 if abs(a)<am else z1+.073+.04*(abs(a)-am)) for a in np.linspace(-1.92,1.92,64)],.052,dec=.046,clous=17)
    p,q=sol_(H,*ac(0,z1-.05)); p=p+q*.062; e1=P3(1,0,0); e2=unit(np.cross(q,e1)); r=.086; g=[[tuple(p+(e1*cos(a)+e2*sin(a))*r*v+q*(.022*(1-v*v))) for a in np.linspace(0,2*pi,33)] for v in np.linspace(.02,1,7)]; o=grille('disque',g,X.g_disque); bro_(o,[(.5+.49*v*cos(a),.5+.49*v*sin(a)) for v in np.linspace(.02,1,7) for a in np.linspace(0,2*pi,33)]); O.append(coud(H,_joint('disque',[o,tube('jonc',[tuple(p+(e1*cos(a)+e2*sin(a))*r) for a in np.linspace(0,2*pi,33)[:-1]],.0085,X.jonc,ferme=True,res=2),boule_('cabochon',tuple(p+q*.022),.017,X.laine,(1,.7,1),2)]),voisins(H)))
    for k in(1,-1):
        R_=lambda s,l:(P3(k*1.5*sin(l),-s,1.12+1.5*cos(l)),P3(-k*sin(l),0,-cos(l))); O+=courroie(H,X,[R_(s,l) for s,l in zip(np.linspace(-.26,-.88,20),np.linspace(.70,1.50,20))],.044,dec=.034,boucle=.55,poids=voisins(d_)); O+=courroie(H,X,[R_(s,l) for s,l in zip(np.linspace(-.26,-.62,14),np.linspace(.42,.10,14))],.036,dec=.034,poids=voisins(d_))
    if sac:   # le couchage roulé derrière la selle
        c=H['coupe'].point(-.235,0,.0); g=lambda x:float(H['coupe'].point(-.235,x,.0)[2]); rl=[(x,c[1]+.004*sin(x*9),g(x)+.098-.02*(abs(x)/.3)**2) for x in np.linspace(-.27,.27,15)]; O.append(coud(H,_joint('rouleau',[tube('rouleau',rl,lambda u:.066-.010*abs(2*u-1)**6,X.brun_l,res=5)]+[tube('lien',[(x+.0*a,c[1]+.071*cos(a),g(x)+.098-.02*(abs(x)/.3)**2+.071*sin(a)) for a in np.linspace(0,2*pi,19)[:-1]],.0085,X.cuirn,ferme=True,res=2) for x in(-.16,.16)]),lambda p:{'pelvis':1.}))
    return O
def habille(nom,X,**k):
    H=cervide(nom,X); O=harnais_c(H,X,**k)+licol_n(H,X,.56 if nom=='elan' else .60,.036 if nom=='elan' else .030); H['O']+=O; f=H['peau_j']; q,F=tri(f); F=dehors(q,F); P,Ft=H['P'],[tuple(t) for t in H['Ft']]; cv=couvert_(H,O); c_=dict(brun=(.225,.150,.095),gris=(.34,.31,.28),blanc=(.90,.82,.72))[k.get('poil','brun')]
    def rg(P_,n_): v=np.abs(P_[:,0]); return np.full(len(P_),30000.),np.where(v<.13,.020,.044),unit(np.stack([np.sign(P_[:,0])*.25,.25+0*v,-1+0*v],1)),np.full(len(P_),.46)
    pelage(H,X,[(H['robe'],P,Ft,H['teinte'],poil_c(nom,H,cv))]+H['oreilles']+[(f,q,F,np.tile(np.array(c_),(len(q),1)),rg)],1.,.0012,.30); return H
def elan_nu(X): _etoffes(X); mats_harnais(X); return habille('elan',X)
def renne_nu(X): _etoffes(X); mats_harnais(X); return habille('renne',X,l1=.88,poil='gris',plastron=(.66,1.02),sac=True,haut=.34)
def garde_(X,f):
    """les matières de monte s'ajoutent sans remplacer celles des Nordiques"""
    av=dict(vars(X)); f(X); [setattr(X,k,v) for k,v in av.items() if k!='equipe']
# ---- l'archer sur élan : toque de fourrure, gilet de peau, brigandine de cuir, carquois
def archer_elan(X):
    _etoffes(X); garde_(X,matieres_monture); mats_harnais(X); X.bois_g=bois_('bois_g',(.150,.066,.026),.45,.5); borde(X.laine_b,.650,.730,3); A=corps_nor(X,.86,.46,'nor-guerrier'); zc,dz=A['mes']['zc'],A['dz']; O=peau_s(A,X,True)+braies_n(A,X)+molletieres(A,X,'brun'); T=tunique_n(A,X,X.laine_b,bas=.640,manches=.80); O+=T; g=gilet_cuir(A,X,X.cuir2); O.append(g); B=appui([T[0],g]); O+=lames_cuir(A,X)[1:]+ceinture_n(A,X,B,d=.050,larg=.060,disque=.032,double_=False,angles=(-110,),long_=.16)+baudrier_n(A,X,.040)+brassards_n(A,X,poil='brun',k0=.40,n=300)
    c=col_n(A,X,'brun',2600,.070,.290,1.390,1.290,ouvre=.055); O+=c; zf=1.408+dz; bv=appui(c[:1]); O.append(fibule(A,X,(0,devant_(bv,0,zf,-.12)-.050,zf),(0,-1,.25),.036)); s=X.or_; X.or_=X.cuir; O.append(carquois_(A,X)); X.or_=s
    O+=calotte_n(A,X,X.laine_c,'brun')+visage(A,X)+BP.barbe(A,X,poil_('barbe-n',BRUN),.62,tresse=False)+[longs(A,X,poil_('cheveux-n',BRUN),long=.12,zone=lambda a,e:(e<14)&(np.abs(a)>74)&(e>-30),n=260 if FIN else 84,front=90,fin_=-26,dehors=.016)]
    A['outils']=arc_n(X); H=habille('elan',X); return monte_(A,H,X,O)
# ---- l'éclaireuse sur renne : capuche de laine bordée de poil, gilet de cuir, lance à flamme
def eclaireuse_renne(X):
    _etoffes(X); garde_(X,matieres_monture); mats_harnais(X); X.peau_c=cuir_('peau_c',(.105,.055,.030),.70,.55); borde(X.gris_l,.620,.690,3); A=corps_nor(X,.60,.34,'nor-archere','female',1.12); zc,dz=A['mes']['zc'],A['dz']; O=peau_s(A,X,True)+braies_n(A,X,X.peau_c,haut=.535)+molletieres(A,X,'gris',.45,600); s=X.laine; X.laine=X.lin2; T=tunique_n(A,X,X.gris_l,bas=.605,manches=.34,d=.020,evase=.13); X.laine=s; O+=T; g=gilet_cuir(A,X,X.cuir2,.022,.150); O.append(g); B=appui([T[0],g]); O+=ceinture_n(A,X,B,angles=(-112,),disque=.032,d=.046,larg=.052)+brassards_n(A,X,poil='gris',k0=.30,n=300)
    cp=capuche_(A,X,X.laine_c,X.cuirn); O+=cp; cap=cp[0]; m=next(o for o in cp if o.name.startswith('camail')); O+=[toison(A,cap,1100,X.p_blanc,.034,.0019,20,(0,-.5,.2),.70,touffe=.009,gravite=.35,zone=lambda C:C[:,1]<np.quantile(C[:,1],.16)),toison(A,m,900,X.p_blanc,.040,.0020,20,(0,0,-1),.36,touffe=.010,graine=6,zone=lambda C:C[:,2]<np.quantile(C[:,2],.20))]
    O+=visage(A,X)+[longs(A,X,poil_('cheveux-n',ROUX),long=.16,zone=lambda a,e:(np.abs(a)>40)&(np.abs(a)<88)&(e<34)&(e>-20),front=62,n=150 if FIN else 50,fin_=-34,dehors=.006,vers_av=.05)]
    b=X.bleu; X.bleu=X.laine_c; A['outils']={'lance':lance_n(X,2.22),'flamme':flamme_(X)}; X.bleu=b; H=habille('renne',X,l1=.88,poil='gris',plastron=(.66,1.02),sac=True,haut=.34); return monte_(A,H,X,O)
