# jaguar.py : le grand jaguar des Océlans : la robe à rosaces, les yeux d'or, les pattes énormes ; bandeau et collier de jade, soleil d'or, selle de cuir au tapis du camp.
# Sa sculpture est dans jaguar_corps.py ; il est cousu au squelette du cheval, dont il prend les allures. Sa tête sert aussi de casque au guerrier-jaguar.
from boreens_betes import *; from boreens_betes import _joint
import jaguar_corps as JC,jaguar_robe as JR,jaguar_harnais as JH
from jungle import matieres_jungle,plumes,masque_j,franges,bro_uv,image_,rgb_,mixc,plage,bruitr,creuse,relief,bro_
from fauves import disque_,au_poitrail,au_flanc
from samourais import corde,gland
from scipy.spatial import cKDTree; from montures_orques import cousu_; from harnais import borde as lisere_
MO.LUPINS.add('jaguar'); MO.OREILLE.update(jaguar=((.170,.18,.130),(.235,.18,.270))); MO.AVANCE['jaguar']=.24; MO.COUT.update(jaguar=((1.00,1.26),(1.02,1.26),(.66,.90))); MO.QUEUE.update(jaguar=lambda u:.052-.010*u)
RAY_J={'pelvis':.29,'bassin':.27,'rein':.28,'cou1':.29,'cou2':.28,'cou3':.25,'tete':.21}
def installe_j():
    f=f'{ICI}/perso/jaguar.npz'
    if not os.path.exists(f) or os.path.getmtime(f)<os.path.getmtime(JC.__file__): import subprocess; subprocess.check_call([sys.executable,JC.__file__])
    AL.XAV,AL.XAR=JC.XV,JC.XR; MO.installe('jaguar'); M3.RAY.update(RAY_J)
# ---- la robe vient de l'image (jaguar_robe.py) ; ici, le poil, les yeux, la truffe, les oreilles
FAUVE,CREME,NOIR_J=(np.array(c) for c in((.400,.205,.070),(.560,.500,.420),(.016,.011,.009)))
tau_=2*np.pi
def mel_(A,b,k): k=np.asarray(k)[:,None]; return A*(1-k)+np.asarray(b)*k
def clair_(C):
    """la robe lue sur l'image porte déjà l'ombre du studio, et le poil s'ombre lui-même : on l'éclaircit ; les brins mêlent les teintes : on creuse d'autant les taches"""
    l=C@np.array([.3,.55,.15]); return np.clip(C*(1.86*np.clip((l/.15)**.42,.25,1.06))[:,None]*np.array((.985,1.0,.90)),0,.92)
def poil_j(H,couvre):
    def f(P,n):
        x,s,z=P[:,0],-P[:,1],P[:,2]; ax=np.abs(x); un=np.ones(len(P)); o=0*un; te=st(s,1.04,1.14)*st(z,1.36,1.42); ja=1-st(z,.55,.90); ve=st(-n[:,2],.3,.8)*(1-ja); go=st(s,.70,.95)*(1-te)*st(-n[:,1]-.3*n[:,2],.0,.7); jo=te*(1-st(s,1.22,1.31))*(1-st(z,1.60,1.70))*st(ax,.12,.18); me=te*st(-n[:,2],-.1,.5)*st(s,1.20,1.32)
        lo=.0140+.004*st(s,.50,.80)+.010*ve+.010*go; lo=lo*(1-ja)+.0110*ja; fa=(.0034+.0070*(1-st(s,1.18,1.32)))*(1-.55*np.exp(-(((ax-.108)/.080)**2+((z-1.688)/.062)**2)**2)); lo=lo*(1-te)+(fa+.020*jo+.012*me)*te; pi_=1-st(z,.10,.22); lo=lo*(1-pi_)+.0070*pi_
        b=np.array(JC.BOUCHE); lv=np.interp(s,b[:,0],b[:,1]); li=te*np.exp(-((z-lv)/.0055)**2)*st(s,1.31,1.33); tr=te*np.exp(-(((z-1.538)/.042)**2+(ax/.066)**2)**3)*st(s,1.440,1.455); oe=te*np.exp(-(((ax-.108)/.050)**2+((z-1.686)/.038)**2)**4)*st(s,1.24,1.27)
        de=36000*(1+2.6*te)*(1+.45*ja)*(1-tr)*(1-.95*li)*(1-oe); de[z<.020]*=.1; re=.13+.14*jo+.10*ve+.08*go+.10*me; cv=couvre(P,n); lo=np.where(cv,np.minimum(lo,.010),lo); re=np.where(cv,.05,re); de=np.where(cv,de*.30,de)
        se=np.stack([o,un,-.34-.48*np.abs(n[:,0])],1); jb=np.stack([o,un*.18,-un],1); av=np.stack([np.sign(x)*.10,un*.30,-un],1); t_=np.stack([np.sign(x)*(.22+.30*jo),un*.85,.38*st(z,1.60,1.72)-.42*(1-st(z,1.50,1.66))-.3*jo],1); av_=st(-n[:,1],.25,.8)*(1-te)*(1-ja)
        for k,v in((ja,jb),(av_,av),(te,t_)): se=se*(1-k[:,None])+v*k[:,None]
        se=unit(se)
        for t in(.45,.8,1.1): k=~cv&couvre(P+se*(lo*t)[:,None]-n*.004,n); lo=np.where(k,np.minimum(lo,lo*t*.55+.005),lo)
        return de,lo,se,re
    return f
def truffe_j(pas=.0026):
    """la truffe en triangle : large en haut, les narines en virgule, le sillon ; elle sort du mufle"""
    v=CC.Volume(pas); v.x=np.arange(-.009,.092,pas); v.s=np.arange(1.40,1.53,pas); v.z=np.arange(1.46,1.61,pas); v.f=np.full((len(v.x),len(v.s),len(v.z)),1.,np.float32); v.SS,v.ZZ=np.meshgrid(v.s,v.z,indexing='ij'); v.juste=True; q,m=JC.outil_(v)
    q([(1.440,1.566),(1.466,1.558),(1.482,1.546)],[.012,.014,.014],[.030,.030,.026],[.058,.056,.046],cap=.010,pui=2.3,k=.010); q([(1.482,1.528),(1.476,1.506)],[.014,.010],[.030,.022],[.026,.011],cap=.008,k=.014); q([(1.484,1.538),(1.466,1.550)],[.012,.012],[.016,.014],[.013,.013],x0=[.032,.050],k=.010)
    m([(1.504,1.527),(1.499,1.541),(1.482,1.557)],.0065,.0075,.0085,x0=[.019,.028,.045],k=.004); m([(1.482,1.557),(1.462,1.548)],.0032,.0032,.0060,x0=[.048,.062],k=.003); m([(1.504,1.545),(1.500,1.525),(1.484,1.498)],.0030,.0030,.0020,k=.004); return CC.maille(v)
def nez_m():
    m,t,p=nt('nez-j'); a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='robe'; L(t,a.outputs['Color'],p.inputs['Base Color']); p.inputs['Roughness'].default_value=.56; p.inputs['Specular IOR Level'].default_value=.30; relief(t,p,(bruitr(t,190,3,rug=.6),.55,.0014)); return m
def iris_m():
    m,t,p=nt('oeil-j'); a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='robe'; L(t,a.outputs['Color'],p.inputs['Base Color']); p.inputs['Roughness'].default_value=.05; p.inputs['Specular IOR Level'].default_value=.60; L(t,a.outputs['Color'],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=.12; return m      # l'or de l'iris luit un peu, même dans l'ombre de l'arcade
OEIL=(.108,1.300,1.688,.0400)      # le globe : de côté, en avant, en haut, son rayon
REGARD=-.03; PAUP=(1.,1.)      # où porte le regard (en hauteur) ; l'ouverture des paupières, celle du haut, celle du bas
ELARGI=1.22      # le globe, plus large que haut : il garnit l'amande jusqu'au coin du nez
def yeux_j(H,mp):
    """le globe et son iris d'or, droit devant ; autour, les paupières : une nappe tendue du bord de l'amande à la peau, peinte d'après l'image"""
    x0,s0,z0,r=OEIL; O=[]; im=iris_m(); bv=H['bv']; f3=lambda P:clair_(JR.robe(P,np.tile((0,-1.,0),(len(P),1))))
    h0=[bv.ray_cast(V((x0+dx,-2.2,z0+dz)),V((0,1,0)))[0].y for dx in(-.012,0,.012) for dz in(-.008,0,.008)]; s0=-float(np.mean(h0))-r+.0085      # le globe affleure la peau : les paupières passent devant
    for k in(1,-1):
        c=P3(k*x0,-s0,z0); n,m=(64,112) if FIN else (30,56); g=np.r_[np.linspace(.01,.85,n-5),np.linspace(.92,1.6,5)]; h=np.linspace(0,2*pi,m+1)[:-1]; f=unit(np.array([k*.06,-1.,REGARD])); a=unit(np.cross(f,[0,0,1])); b=np.cross(a,f); V_=np.array([c+r*(f*cos(u)+(a*cos(w)*ELARGI+b*sin(w))*sin(u)) for u in g for w in h]+[c+r*f]); da_,db_=((V_-c)@a+k*(-.0045)*np.sign(a[0])*-1)/r,(V_-c)@b/r; U=np.hypot(da_,db_); W=np.arctan2(db_,da_)
        F_=[(i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j) for i in range(n-1) for j in range(m)]+[(n*m,(j+1)%m,j) for j in range(m)]; q=np.clip(U/.605,0,2.); st_=.5+.5*np.sin(W*23+3*np.sin(W*5)); qc=np.clip(q,0,1)[:,None]; C=np.array((.72,.395,.055))*(1-qc)+np.array((.46,.185,.018))*qc; C=C*((.74+.40*st_*st(q,.35,.8)+.20*(1-st(q,.35,.6)))*(1-.55*st(q*np.sin(W),.15,.95)))[:,None]
        C=C*(1-st(q,.80,.98))[:,None]+np.array((.012,.008,.006))*st(q,.80,.98)[:,None]; pu=(1-st(q,.31,.36))[:,None]; C=C*(1-pu)+np.array((.002,.002,.002))*pu; o=objet('oeil',[tuple(p) for p in V_],F_,im); [setattr(p_,'use_smooth',True) for p_ in o.data.polygons]; O.append(lie(peint(o,C),H['arm'],'tete'))
        th=np.linspace(0,2*pi,57)[:-1]; ce,se=np.cos(th),np.sin(th); px=np.where(ce>0,.0222,.0325)*ce; pz=np.where(se>0,.0168,.0215)*np.sign(se)*np.abs(se)**.92*(1-.42*np.clip(ce,0,1)**2)-.0095*ce-.004*np.clip(ce,0,1)**6; vs=[]; nv=15; co_=-.0095*ce-.004*np.clip(ce,0,1)**6; pzi=(pz-co_)*np.where(se>0,*PAUP)+co_      # +px : vers le nez ; pzi : la fente, plus ou moins ouverte
        for i in range(nv):
            v=i/(nv-1); e=1+.52*v; X_=c[0]-k*px*e; pv=pzi*(1-v)+pz*v; Z_=c[2]+pv*(1+.80*v); 
            for j in range(56):
                ded=np.array([X_[j],-s0-(max((r*1.045)**2-(px[j]*min(e,1.25)/ELARGI)**2-(pv[j]*min(1+.80*v,1.25))**2,1e-6))**.5,Z_[j]]); hit=bv.ray_cast(V((X_[j],-2.2,Z_[j])),V((0,1,0)))[0]; peau_=hit.y-.0016 if hit else ded[1]; w=st(np.array(v),.10,.80); gl=(r*1.05)**2-((X_[j]-c[0])/ELARGI)**2-(Z_[j]-c[2])**2; y=min(ded[1]*(1-w)+peau_*w,peau_,-s0-gl**.5-.0012 if gl>1e-6 else 9.)-.0040*sin(pi*min(1,v*2.2))*(1-v); vs.append((X_[j],y if i else max(ded[1],y)+.004,Z_[j]))
        A=np.array(vs); C=np.clip((JR.robe(A,np.tile((0,-1.,0),(len(A),1)))/.30)**1.25*.30*1.45,.008,.80); no=(1-st(np.repeat(np.linspace(0,1,nv),56),.24+.10*np.tile(np.clip(se,0,1),nv)+.12*np.tile(np.clip(ce,0,1)**4,nv),.44+.12*np.tile(np.clip(se,0,1),nv)+.16*np.tile(np.clip(ce,0,1)**4,nv)))[:,None]; C=C*(1-no)+np.array((.010,.007,.006))*no; o=objet('paupiere',[tuple(p) for p in A],[tuple(q if k>0 else q[::-1]) for q in((i*56+j,i*56+(j+1)%56,(i+1)*56+(j+1)%56,(i+1)*56+j) for i in range(nv-1) for j in range(56))],mp); [setattr(p_,'use_smooth',True) for p_ in o.data.polygons]; O.append(lie(peint(o,C*.9),H['arm'],'tete'))
        # le poil ras des paupières, couché vers la tempe : il fond la nappe dans la peau
        Fp=[tuple(p_.vertices) for p_ in o.data.polygons]; Fp=[q_ for f_ in Fp for q_ in((f_[0],f_[1],f_[2]),(f_[0],f_[2],f_[3]))]; av_=cKDTree(A); Vl=np.repeat(np.linspace(0,1,nv),56)
        def tp(P_,av_=av_,C=C): d_,j_=av_.query(P_,k=3); w_=1/(d_+1e-5); return (C[j_]*w_[...,None]).sum(1)/w_.sum(1)[:,None]
        def rp(P_,n_,av_=av_,k=k,c=c): v_=Vl[av_.query(P_)[1]]; m_=len(P_); return np.where(v_<.34,0.,190000.),.0022+.0030*st(v_,.35,1.),unit(np.stack([np.sign(P_[:,0]-c[0])*.55+0*v_,np.full(m_,.25),(P_[:,2]-c[2])*18.],1)),np.full(m_,.10)
        H['oreilles'].append((o,A,Fp,tp,rp))
    return O
def jaguar(X):
    """le jaguar nu : la peau, les yeux, la truffe, les oreilles rondes, les griffes, les moustaches, la queue"""
    installe_j(); nom='jaguar'; P,F,W,N=MO.corps_leger(nom,52000); P0=P.copy(); dn=OEIL[0]-np.abs(P[:,0]); q_=np.hypot(dn/np.where(dn>0,.0325,.041),(P[:,2]-OEIL[2])/.030); de=(-P[:,1]>1.20)*(1-st(q_,.92,1.14)); P[:,1]+=de*np.maximum(-1.282-P[:,1],.004)      # la peau s'efface derrière le globe ; les paupières la remplacent
    B=MO.os_monture(nom); H=dict(nom=nom,P=P.copy(),W=W,N=N,B={n:[a.copy(),b.copy(),p] for n,(a,b,p) in B.items()},Ft=F,F=[('body',tuple(map(int,f))) for f in F],I={'body':np.arange(len(P))}); arm=squelette(H); arm.name='squelette-'+nom
    m=MO.peau_bete(nom); o=peau(H,'robe',lambda C,D:np.ones(len(C),bool),m,0,0); o.modifiers['os'].use_deform_preserve_volume=False; nn=np.zeros_like(P); a,b,c=(P[F[:,i]] for i in range(3)); g=np.cross(b-a,c-a); [np.add.at(nn,F[:,i],g) for i in range(3)]; nn=unit(nn); sm=o.modifiers.new('lisse','CORRECTIVE_SMOOTH'); sm.factor=.5; sm.iterations=4; sm.rest_source='ORCO'
    from mathutils.bvhtree import BVHTree; H['bv']=BVHTree.FromPolygons([V(p) for p in P0],[list(map(int,f)) for f in F]); h=MC.tete_(JC.JAGUAR); _,_,d=tete_u(nom,P[:1]); ar=cKDTree(P)
    def normale(Q): d_,j=ar.query(Q,k=4); w=1/(d_+1e-4); return unit((nn[j]*w[...,None]).sum(1))
    ce_=lambda Q:clair_(JR.robe(np.asarray(Q,float),normale(Q)))
    H.update(arm=arm,robe=o,tete=h,d=d,n=np.array([-d[1],d[0]]),O=[o],teinte=ce_,m=m,harnais=[],sq=M3.SQ,oreilles=[]); peint(o,ce_(P)*.72); O=H['O']
    corne=cuir_('corne-m',(.060,.045,.034),.30,.5,.5); O+=yeux_j(H,m); Pt,Ft_=truffe_j(); tn=np.zeros_like(Pt); a,b,c=(Pt[Ft_[:,i]] for i in range(3)); g=np.cross(b-a,c-a); [np.add.at(tn,Ft_[:,i],g) for i in range(3)]; tn=unit(tn); tr=objet('truffe',[tuple(p) for p in Pt],[tuple(map(int,t)) for t in Ft_],nez_m()); [setattr(p_,'use_smooth',True) for p_ in tr.data.polygons]; O.append(lie(peint(tr,JR.robe(Pt,np.where(np.abs(tn[:,:1])>.92,tn,np.array([[0,-1.,0]])))),arm,'tete'))
    for c,k in(('l',1),('r',-1)):
        ax=unit(np.array([k*.52,-.10,.86])); fa=np.array([k*.30,-.94,.10]); fa=unit(fa-ax*(fa@ax)); lo=.136; la_,cr_=.054,.017; p0=P3(k*.174,-1.118,1.738); a1=lie(dresse(oreille_ronde(lo,la_,cr_,m,epais=.011,n=22,m=17),p0,ax,fa),arm,'oreille_'+c); q,f_=tri(a1); lat=np.cross(ax,fa)
        def devant_o(P_,p0=p0,ax=ax,fa=fa,lat=lat,lo=lo):      # la face creuse de l'oreille : devant la surface moyenne
            t=np.clip((P_-p0)@ax/lo,0,1); w=la_*np.where(t>.52,np.sqrt(np.clip(1-((t-.52)/.48)**2,0,1)),.82+.18*np.sin(pi/2*t/.52))+.0015; h_=np.clip(((P_-p0)@lat)/w,-1,1); return (P_-p0)@fa>-(cr_*(1-h_*h_)*(1-.35*t)-.012*t*t)
        def co(P_,p0=p0,ax=ax,fa=fa,lat=lat,lo=lo):
            t=np.clip((P_-p0)@ax/lo,0,1); l_=(P_-p0)@lat; ded=devant_o(P_)[:,None]; bord=np.maximum(st(np.abs(l_)/(la_*np.sqrt(np.clip(1-((t-.52)/.50)**2,.05,1))),.80,.97),st(t,.90,.98))[:,None]*st(t,.18,.42)[:,None]
            C=np.array((.500,.330,.200))*(1-st(t,.10,.60))[:,None]+np.array((.300,.170,.120))*st(t,.10,.60)[:,None]; g_=np.exp(-(((l_*-k-.010)/.030)**2+((t-.34)/.30)**2))[:,None]; C=C*(1-g_)+np.array((.92,.84,.73))*g_; C=C*(1-bord)+np.array((.075,.040,.026))*bord; bl=np.exp(-((l_/.022)**2+((t-.42)/.16)**2))[:,None]; D_=np.array((.030,.018,.013))*(1-bl)+CREME*.55*bl; ba=(1-st(t,.10,.34))[:,None]; D_=D_*(1-ba)+FAUVE*ba; return np.where(ded,C,D_)
        peint(a1,co(q)*.8); O.append(a1)
        def rg(P_,n_,p0=p0,ax=ax,fa=fa,lat=lat,lo=lo): t=np.clip((P_-p0)@ax/lo,0,1); ded=devant_o(P_+n_*.002); l_=np.abs((P_-p0)@lat); lg=ded&(l_<.040)&(t<.78); return np.where(ded,170000.,120000.),np.where(lg,.038,np.where(ded,.0060,.0080))*(1.1-.35*t),unit(np.tile(ax,(len(P_),1))-np.where(lg,1.,-.3)[:,None]*(P_-(p0+ax*(((P_-p0)@ax)[:,None])))*7.),np.where(lg,.35,.14)
        H['oreilles'].append((a1,q,f_,co,rg))
        for g_,x,s0,gr in(('av',.229,.955,1.),('ar',.204,-.485,.93)): O+=[lie(pointe(P3((x+e*gr)*k,-(s0+ds-.016),.066),(0,-1,-.50),.044,.0115,corne,-.62),arm,f'sabot_{g_}_{c}') for e,ds in JC.DOIGTS]
        R=np.random.default_rng(8); fil=m_uni('moustache',(.86,.83,.78),.45); L_=[]
        for i in range(14):
            rg_=i%4; z_=1.512-.020*rg_; x_=.062+.013*(i//4)+R.uniform(-.004,.004); hit=H['bv'].ray_cast(V((k*x_,-2.2,z_)),V((0,1,0)))[0]
            if hit is None: continue
            p=np.array(hit); v=unit(np.array([k*1.,.05+.30*R.random(),.10-.17*rg_+R.uniform(-.05,.05)])); l=R.uniform(.10,.19); L_.append(tube('m',[tuple(p+v*l*q+P3(0,.10,-.42)*l*q*q) for q in np.linspace(0,1,7)],lambda q:.00046*(1-.75*q),fil,res=1))
        O.append(lie(_joint('moustaches',L_),arm,'tete'))
    qo,Q,fq=MO.queue_(nom,m); cousu_(qo,arm); OO=JC.JAGUAR; q_=np.array([(OO[f'queue{i}'][0],OO[f'queue{i}'][1]) for i in range(1,6)]); Cq=np.stack([np.interp(np.linspace(0,4,80),range(5),q_[:,i]) for i in(0,1)],1)
    for _ in range(12): Cq[1:-1]=(Cq[:-2]+2*Cq[1:-1]+Cq[2:])/4
    aq=cKDTree(Cq); ou=lambda P_:aq.query(np.stack([-P_[:,1],P_[:,2]],1))[1]; tg=np.gradient(Cq,axis=0); tg/=np.linalg.norm(tg,axis=1,keepdims=True)
    Sq=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Cq,axis=0),axis=1))]; Rq=np.random.default_rng(23); An=[]; s_=.035      # les anneaux de la queue : des taches éclatées près de la croupe, de vrais anneaux fermés vers le bout
    while s_<Sq[-1]*.90: u_=s_/Sq[-1]; An.append((s_,.0085+.0085*u_,*Rq.uniform(0,tau_,3),u_)); s_+=.040+.010*u_+Rq.uniform(-.005,.005)
    def cq(P_):      # la queue : l'image n'en montre qu'un côté, et sur fond gris ; sa robe est peinte ici, comme sur les photos de jaguars
        P_=np.asarray(P_,float); i_=ou(P_); c_=Cq[i_]; g_=tg[i_]; r_=np.stack([-P_[:,1],P_[:,2]],1)-c_; dv=-(r_[:,0]*-g_[:,1]+r_[:,1]*g_[:,0]); a_=np.arctan2(dv,P_[:,0]); s=Sq[i_]+(r_*g_).sum(1); u=np.clip(s/Sq[-1],0,1); v=st(-np.sin(a_),.05,.85)
        C=mel_(np.tile([.50,.262,.088],(len(P_),1)),(.60,.52,.40),v*.92); C=mel_(C,(.60,.50,.38),.55*st(u,.55,.85)); n_=np.zeros(len(P_)); k_=np.zeros(len(P_))
        for s0,w,f1,f2,f3,q in An:
            d=np.abs(s-s0-.0085*np.sin(2*a_+f1)-.0040*np.sin(5*a_+f2)); e=1-st(d,w*.72,w*1.12); br=st(np.abs(np.sin(1.5*a_+f3)),.18,.42); br=br*(1-st(q,.42,.62))+st(q,.42,.62); n_=np.maximum(n_,e*br*(1-v*.80*(1-st(q,.50,.80)))); k_=np.maximum(k_,(1-st(d,w*.12,w*.42))*st(np.abs(np.sin(1.5*a_+f3)),.55,.85)*(1-st(q,.30,.45)))
        C=mel_(C,(.016,.012,.010),n_); C=mel_(C,(.27,.125,.040),.75*k_); return mel_(C,(.012,.010,.009),st(u,.905,.935))
    peint(qo,cq(Q)*.72); O.append(qo); H['queue']=(qo,Q,fq,cq,lambda P_,n_:(np.full(len(P_),52000.),.0150+.012*st(ou(P_)/79.,.85,1.),unit(P3_n(tg[ou(P_)])+n_*.10),np.full(len(P_),.14))); return H
def P3_n(t): return np.stack([0*t[:,0],-t[:,0],t[:,1]],1)
def nu(X,H=None,O=()):
    """le poil, une fois le harnais posé"""
    H=H or jaguar(X); cv=couvert_(H,list(O)) if O else (lambda P,n:np.zeros(len(P),bool)); H['O']+=list(O); regl=[(H['robe'],H['P'],[tuple(t) for t in H['Ft']],H['teinte'],poil_j(H,cv))]+H['oreilles']+[H['queue']]; pelage(H,X,regl,1.15,.00125,.07,touffes=(.030,.22)); print('poils :',H['soies'].n); return H

# ---- le harnais : le bandeau ici, le reste dans jaguar_harnais.py
def bandeau(H,X):
    """le bandeau du camp, brodé d'or, d'une tempe à l'autre ; le cabochon de jade au front"""
    PE=.407; Z=lambda s:1.655+(s-1.04)*PE; ray=lambda a,e=0.:(lambda d:(P3(0,-1.16,Z(1.16)+e)+d*.8,-d))(unit(np.array([sin(a),-cos(a),cos(a)*PE]))); A=np.linspace(-1.98,1.98,61); te=lambda q:{'tete':1.}; O=courroie(H,X,[ray(a) for a in A],.036,X.bleu_j,.010,.006,poids=te)
    for e in(-.019,.019): P,N=nappe(H,[[ray(a,e)] for a in A],.0135,0); O.append(coud(H,tube('jonc',[tuple(p) for p in P[:,0]],.0031,X.or_,res=2),te))
    P,N=nappe(H,[[ray(a,e) for a in np.linspace(-1.9,1.9,75)] for e in(-.010,.010)],.0155,0); z_=[(P[0 if (i//2)%2 else 1,i],N[0,i]) for i in range(75)]; O.append(coud(H,tube('fil',[tuple(p) for p,_ in z_],.0016,X.or_,res=1),te))      # le fil d'or en dents
    
    for k in(1,-1): p,q=sol_(H,*ray(k*1.90)); q=np.array(q); q=q if q[0]*k>0 else -q; p=np.array(p)+q*.030; O.append(coud(H,maille(tube('anneau',[tuple(p+P3(0,.024*cos(a),.024*sin(a))) for a in np.linspace(0,2*pi,19)[:-1]],.0058,X.or_,ferme=True,res=2)),te)); H.setdefault('mors',{})[k]=p+P3(0,.024,0)      # l'anneau d'où partent les rênes
    p,q=sol_(H,P3(0,-2.,1.783),P3(0,1.,-.0)); q=np.array(q); q=q if q[1]<0 else -q; b=_joint('cabochon',[boule_('jade',(0,0,0),.041,X.jade,(1.,.45,1.25),3),tube('chaton',[(.046*cos(a),0,.056*sin(a)) for a in np.linspace(0,2*pi,33)[:-1]],.0075,X.or_,ferme=True,res=2)]+[boule_('grain',(.059*cos(a),0,.069*sin(a)),.0066,X.or_,n=1) for a in np.linspace(0,2*pi,19)[:-1]]); y=-V(q); z=V((0,0,1)); z=(z-y*z.dot(y)).normalized(); x=y.cross(z); c=np.array(p)+q*.024; b.data.transform(M(((x[0],y[0],z[0],c[0]),(x[1],y[1],z[1],c[1]),(x[2],y[2],z[2],c[2]),(0,0,0,1)))); O.append(coud(H,b,te)); return O
def jaguar_harnache(X):
    matieres_monture(X); JH.matieres_harnais(X); H=jaguar(X); H['mors']={1:P3(.22,-1.10,1.62),-1:P3(-.22,-1.10,1.62)}; H['guide']=(.58,-.76,1.76)
    O=JH.etoffes_j(H,X)+JH.selle_j(H,X)+JH.collier_jade(H,X)+bandeau(H,X)+JH.cordes_j(H,X); return nu(X,H,O)
