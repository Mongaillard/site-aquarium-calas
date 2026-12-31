# jaguar.py : le grand jaguar des Océlans : la robe à rosaces, les yeux d'or, les pattes énormes ; bandeau et collier de jade, soleil d'or, selle de cuir au tapis du camp.
# Sa sculpture est dans jaguar_corps.py ; il est cousu au squelette du cheval, dont il prend les allures. Sa tête sert aussi de casque au guerrier-jaguar.
from boreens_betes import *; from boreens_betes import _joint
import jaguar_corps as JC
from jungle import matieres_jungle,plumes,masque_j,franges,bro_uv,image_,rgb_,mixc,plage,bruitr,creuse,relief,bro_
from fauves import disque_,au_poitrail,au_flanc
from samourais import corde,gland
from scipy.spatial import cKDTree; from montures_orques import cousu_; from harnais import borde as lisere_
MO.LUPINS.add('jaguar'); MO.OREILLE.update(jaguar=((.118,.16,.170),(.180,.12,.300))); MO.COUT.update(jaguar=((1.06,1.32),(.98,1.22),(.70,.94))); MO.QUEUE.update(jaguar=lambda u:.044-.010*u)
RAY_J={'pelvis':.29,'bassin':.27,'rein':.28,'cou1':.27,'cou2':.24,'cou3':.21,'tete':.18}; G_=1.13      # G_ : la grosseur de la tête (jaguar_corps.tete_jaguar)
def installe_j():
    f=f'{ICI}/perso/jaguar.npz'
    if not os.path.exists(f) or os.path.getmtime(f)<os.path.getmtime(JC.__file__): import subprocess; subprocess.check_call([sys.executable,JC.__file__])
    AL.XAV,AL.XAR=JC.XV,JC.XR; MO.installe('jaguar'); M3.RAY.update(RAY_J)
# ---- la robe : des rosaces brisées sur les flancs, un point dedans parfois ; des taches pleines aux membres, au ventre et à la tête
class Rosaces:
    """des graines semées à distance réglée sur la peau, chacune avec sa forme ; rend (le noir, le cœur plus fauve) en tout point"""
    def __init__(s,P,N,pas,plein,graine=3):
        R=np.random.default_rng(graine); r=pas(P); o=R.permutation(len(P)); Q=np.empty((0,3)); q=[]; rq=[]; ar=None; att=[]
        for i in o:      # du plus gros échantillon au plus petit : on refuse ce qui est trop près
            p=P[i]
            if ar is not None:
                d,j=ar.query(p,k=min(4,ar.n)); d,j=np.atleast_1d(d),np.atleast_1d(j)
                if (d<.5*(r[i]+np.array(rq)[j])).any(): continue
            if any(np.linalg.norm(p-P[k])<.5*(r[i]+r[k]) for k in att): continue
            att.append(i); q.append(i); rq.append(r[i])
            if len(att)>40: ar=cKDTree(P[q]); att=[]
        s.i=np.array(q); s.P=P[s.i]; s.N=unit(N[s.i]); s.r=r[s.i]; n=len(q); s.pl=plein(P)[s.i]>R.random(n); s.f=R.uniform(0,2*pi,(n,5)); s.k=R.integers(3,6,n); s.a=R.uniform(.80,1.12,n); s.pt=R.random(n)<.45; s.ar=cKDTree(s.P)
        u=np.cross(s.N,[0,1,0]); u=np.where(np.linalg.norm(u,axis=1,keepdims=True)<.2,np.cross(s.N,[0,0,1]),u); s.U=unit(u); s.V=np.cross(s.N,s.U)
    def __call__(s,Q):
        noir=np.zeros(len(Q)); coeur=np.zeros(len(Q)); _,J=s.ar.query(Q,k=3)
        for c in range(3):
            j=J[:,c]; e=Q-s.P[j]; x,y=(e*s.U[j]).sum(1)/s.r[j],(e*s.V[j]).sum(1)/s.r[j]; h=np.abs((e*s.N[j]).sum(1))/s.r[j]; d=np.hypot(x,y*1.0); a=np.arctan2(y,x); f=s.f[j]; w=1+.16*np.sin(2*a+f[:,0])+.10*np.sin(3*a+f[:,1])+.06*np.sin(5*a+f[:,2]); d=d/(w*s.a[j]); pres=1-st(h,.55,.85)
            tr=st(np.cos(s.k[j]*a+f[:,3])+.35*np.sin(2*a+f[:,4]),-.86,-.52); an=(1-st(np.abs(d-.350),.080,.115))*tr; pt=(1-st(np.hypot(x-.07*np.cos(f[:,1]),y-.07*np.sin(f[:,1])),.045,.075))*s.pt[j]; pl=1-st(d,.255,.305)
            noir=np.maximum(noir,np.where(s.pl[j],pl,np.maximum(an,pt))*pres); coeur=np.maximum(coeur,np.where(s.pl[j],0,1-st(d,.28,.38))*pres)
        return noir,coeur
FAUVE,ROUX,SABLE,CREME,NOIR_J,COEUR=(np.array(c) for c in((.520,.285,.105),(.400,.190,.058),(.610,.395,.190),(.830,.765,.660),(.016,.011,.009),(.330,.155,.050)))
def moust(P):
    """les coussins des babines : blancs, à rangs de points noirs"""
    u,w,_=tete_u('jaguar',P); w=w/G_; return est_tete('jaguar',P)*np.maximum(np.exp(-(((u-.875)/.115)**2+((w+.060)/.054)**2)**2),st(u,.90,.95))*(1-st(w,-.020,.004))
def robe_j(rosaces,ar,Nn):
    def f(P):
        n=Nn[ar.query(P)[1]]; x,s,z=P[:,0],-P[:,1],P[:,2]; ax=np.abs(x); u,w,_=tete_u('jaguar',P); w=w/G_; te=est_tete('jaguar',P); g=bosses(P,7)*.5+bosses(P,17,3.)*.35; C=np.tile(FAUVE,(len(P),1))
        def mel(k,c): k=np.clip(k,0,1)[:,None]; C[:]=C*(1-k)+np.array(c)*k
        mel(st(n[:,2]+.3*g,.25,.95)*(1-te)*.85,ROUX); mel(st(g,-.2,.5)*.35,SABLE); mel((1-st(z+.1*g,.55,1.05))*(1-te)*.55,SABLE)
        ve=np.maximum.reduce([st(-n[:,2]+.25*g,.18,.70)*(z>.35),(1-st(ax-.03*g,.09,.165))*(1-st(z,.80,1.02))*(z>.10)*.85,(1-st(z+.05*g,.05,.24))*.60,st(s,.66,.80)*(1-st(z+.12*g,.95,1.25))*(1-te)*.75*st(-n[:,1],.45,.85)]); mel(ve*(1-te),CREME)
        mel(te*st(-w,.085,.125),CREME); mel(te*st(-w,.02,.09)*st(ax,.09,.17)*(1-st(u,.50,.66))*.65,CREME); mel(te*st(u,.55,.80)*st(w,-.02,.03)*(1-st(ax,.05,.085))*.55,(.60,.27,.090)); mo=moust(P); mel(mo*1.25,(.87,.82,.73)); mel(te*st(u,.80,.92)*st(-w,.098,.115),(.88,.83,.74))
        sou=te*np.exp(-(((u-.545)/.055)**2+((w-.098)/.018)**2))*st(ax,.055,.09); mel(sou*1.1,(.86,.78,.66)); so=te*np.exp(-(((u-.625)/.060)**2+((w-.022)/.016)**2))*st(ax,.07,.11); mel(so*1.1,(.86,.78,.66))
        no,co=rosaces(P); fa=te*(st(u,.60,.70)*(ax<.115)+mo*1.2+np.exp(-(((u-.60)/.070)**2+((w-.050)/.046)**2)**2)*st(ax,.06,.10)*1.2); mel(co*(1-ve)*(1-te)*.80,COEUR); mel(no*(1-np.clip(fa,0,1))*(1-.55*(1-st(z,.10,.16))),NOIR_J)
        for q in range(4):      # les rangs de points d'où sortent les moustaches
            lw=-.030-.018*q; mel(1.2*mo*np.exp(-((w-lw)/.0042)**2)*st(np.cos((u+.012*q)*2*pi/.034),.25,.75)*st(ax,.030,.045),NOIR_J)
        oe=te*np.exp(-(((u-.606)/.062)**2+((w-.050-.10*(ax-.115))/.0225)**2)**1.5)*(ax>.06); mel(oe*1.2,NOIR_J); la=te*np.exp(-(((ax-.070-.32*(u-.66))/.0085)**2))*st(u,.60,.64)*(1-st(u,.70,.78))*st(w,-.03,.0)*(1-st(w,.035,.060)); mel(la*.95,NOIR_J)      # l'œil cerné, la larme vers le mufle
        b=np.array(JC.BOUCHE); lw=np.interp(u,b[:,0],b[:,1]); mel(te*np.exp(-((w-lw)/.0085)**2)*st(u,.60,.66)*1.2,NOIR_J); mel(te*st(u,.945,.965)*st(w,-.030,-.018)*(1-st(ax,.040,.048)),(.150,.060,.045)); return np.clip(C,0,1)
    return f
def poil_j(H,couvre):
    def f(P,n):
        x,s,z=P[:,0],-P[:,1],P[:,2]; ax=np.abs(x); u,w,d=tete_u('jaguar',P); w=w/G_; te=est_tete('jaguar',P); un=np.ones(len(P)); o=0*un; ja=1-st(z,.60,.95); ve=st(-n[:,2],.3,.8)*(1-ja); go=st(s,.42,.66)*(1-te)*st(-n[:,1]-.3*n[:,2],.0,.7); jo=te*(1-st(u,.22,.44))*st(ax,.10,.17)*(1-st(w,.04,.10))
        lo=.0135+.004*st(s,.30,.50)+.008*ve+.010*go; lo=lo*(1-ja)+.0105*ja; lo=lo*(1-te)+(.0095+.022*jo+.012*(1-st(u,-.02,.12)))*te; pi_=1-st(z,.10,.20); lo=lo*(1-pi_)+.0062*pi_; tr=te*st(u,.942,.958)*st(w,-.034,-.022)*(1-st(ax,.040,.048)); b=np.array(JC.BOUCHE); li=te*np.exp(-((w-np.interp(u,b[:,0],b[:,1]))/.0050)**2)*st(u,.61,.65)
        de=34000*(1+1.5*te)*(1+.45*ja)*(1-tr)*(1-.9*li); de[z<.022]*=.1; re=.13+.14*jo+.10*ve+.08*go; cv=couvre(P,n); lo=np.where(cv,np.minimum(lo,.012),lo); re=np.where(cv,.06,re); de=np.where(cv,de*.35,de)
        se=np.stack([o,un,-.34-.48*np.abs(n[:,0])],1); jb=np.stack([o,un*.18,-un],1); av=np.stack([np.sign(x)*.10,un*.30,-un],1); t_=np.stack([np.sign(x)*(.18+.30*jo),-d[0]*un*-1,-d[1]*un-.55*jo],1); av_=st(-n[:,1],.25,.8)*(1-te)*(1-ja)
        for k,v in((ja,jb),(av_,av),(te,t_)): se=se*(1-k[:,None])+v*k[:,None]
        se=unit(se)
        for t in(.45,.8,1.1): k=~cv&couvre(P+se*(lo*t)[:,None]-n*.004,n); lo=np.where(k,np.minimum(lo,lo*t*.55+.006),lo)
        return de,lo,se,re
    return f
def truffe_j(pas=.0028):
    """la truffe en triangle : large en haut, les narines en virgule, le sillon"""
    v=CC.Volume(pas); H0=MC.tete_(JC.JAGUAR); H=lambda t,e=0.:H0(t,e*G_); v.x=np.arange(-.009,.085,pas); v.s=np.arange(1.10,1.27,pas); v.z=np.arange(1.38,1.58,pas); v.f=np.full((len(v.x),len(v.s),len(v.z)),1.,np.float32); v.SS,v.ZZ=np.meshgrid(v.s,v.z,indexing='ij'); q,m=JC.outil_(v)
    q([H(.930,.016),H(.985,.012),H(1.020,.004)],[.022,.022,.018],[.028,.030,.026],[.036,.040,.034],cap=.010,pui=2.3,k=.010); q([H(1.004,-.024),H(.998,-.046)],[.016,.010],[.014,.009],[.022,.009],cap=.008,k=.016); q([H(1.020,-.004),H(1.006,-.016)],[.015,.012],[.012,.011],[.010,.009],x0=[.028,.034],k=.010)
    m([H(1.040,-.002),H(1.022,-.002),H(.996,-.006)],.0080,.0100,.0085,x0=[.0170,.0195,.0210],k=.004); m([H(1.030,-.008),H(1.004,-.014),H(.982,-.012)],.0034,.0036,.0045,x0=[.0260,.0360,.0430],k=.003); m([H(1.044,.000),H(1.040,-.024),H(1.018,-.056)],.0030,.0030,.0018,k=.004); return CC.maille(v)
def nez_m():
    m,t,p=nt('nez-j'); p.inputs['Base Color'].default_value=(.110,.048,.038,1); p.inputs['Roughness'].default_value=.42; p.inputs['Specular IOR Level'].default_value=.5; relief(t,p,(bruitr(t,170,3,rug=.6),.55,.0016)); return m
def jaguar(X):
    """le jaguar nu : la peau, les yeux, la truffe, les oreilles rondes, les griffes, les moustaches, la queue"""
    installe_j(); nom='jaguar'; P,F,W,N=MO.corps_leger(nom); B=MO.os_monture(nom); H=dict(nom=nom,P=P.copy(),W=W,N=N,B={n:[a.copy(),b.copy(),p] for n,(a,b,p) in B.items()},Ft=F,F=[('body',tuple(map(int,f))) for f in F],I={'body':np.arange(len(P))}); arm=squelette(H); arm.name='squelette-'+nom
    m=MO.peau_bete(nom); o=peau(H,'robe',lambda C,D:np.ones(len(C),bool),m,0,0); o.modifiers['os'].use_deform_preserve_volume=False; nn=np.zeros_like(P); a,b,c=(P[F[:,i]] for i in range(3)); g=np.cross(b-a,c-a); [np.add.at(nn,F[:,i],g) for i in range(3)]; nn=unit(nn); sm=o.modifiers.new('lisse','CORRECTIVE_SMOOTH'); sm.factor=.5; sm.iterations=6; sm.rest_source='ORCO'
    from mathutils.bvhtree import BVHTree; H['bv']=BVHTree.FromPolygons([V(p) for p in P],[list(map(int,f)) for f in F]); h=MC.tete_(JC.JAGUAR); _,_,d=tete_u(nom,P[:1])
    te=lambda Q:est_tete(nom,Q); pas=lambda Q:(lambda z,t,s:np.where(t>.5,.041,(.058+.046*st(z,.55,1.00))*(1-.22*st(s,.40,.66))*np.where(z<.17,.85,1.)))(Q[:,2],te(Q),-Q[:,1]); pl=lambda Q:np.maximum.reduce([te(Q)*1.1,1-st(Q[:,2],.48,.90),st(-nn[cKDTree(P).query(Q)[1]][:,2],.2,.6)]); ro=Rosaces(P,nn,pas,pl); ce_=robe_j(ro,cKDTree(P),nn)
    H.update(arm=arm,robe=o,tete=h,d=d,n=np.array([-d[1],d[0]]),O=[o],teinte=ce_,m=m,harnais=[],sq=M3.SQ,oreilles=[]); peint(o,ce_(P)*.72); O=H['O']
    noir=m_uni('pupille-m',(.003,.0025,.0025),.06,0,.5); pau=m_uni('paupiere-m',(.014,.011,.010),.45); corne=cuir_('corne-m',(.080,.066,.052),.34,.5,.5); O+=yeux_ours(H,m_uni('iris-j',(.560,.330,.035),.05,0,.4),noir,pau,.606,.050*G_,.113*G_,.0325,(.34,-.92,.18)); Pt,Ft_=truffe_j(); O.append(lie(objet('truffe',[tuple(p) for p in Pt],[tuple(map(int,t)) for t in Ft_],nez_m()),arm,'tete'))
    for c,k in(('l',1),('r',-1)):
        p0,_=sol_(H,*autour_t(H)(k*.86,.150)); ax=unit(np.array([k*.52,.06,.85])); fa=np.array([k*.38,-.90,.05]); fa=unit(fa-ax*(fa@ax)); lo=.126; a1=lie(dresse(oreille_ronde(lo,.058,.030,m_uni('oreille-j',(.42,.26,.18),.62),epais=.014),p0-ax*.034,ax,fa),arm,'oreille_'+c); q,f_=tri(a1); peint(a1,np.tile(np.array((.32,.20,.13)),(len(q),1))); O.append(a1)
        def co(P_,p0=p0,ax=ax,fa=fa,lo=lo): t=np.clip((P_-p0)@ax/lo,0,1); c_=p0+ax*lo*.42; ded=((P_-c_)@fa>-.004)[:,None]; bl=np.exp(-(((P_-c_)@np.cross(ax,fa)/.034)**2+((t-.40)/.20)**2))[:,None]; do=NOIR_J*(1-bl)+CREME*.9*bl; bo=np.exp(-((((P_-c_)@np.cross(ax,fa))**2/.044**2+(t-.40)**2/.42**2)))[:,None]; return np.where(ded,SABLE*.62*bo+CREME*.80*(1-bo),do)
        def rg(P_,n_,p0=p0,ax=ax,fa=fa,lo=lo): t=np.clip((P_-p0)@ax/lo,0,1); ded=(n_@fa)>.25; return np.where(ded,70000.,130000.),np.where(ded,.020,.010)*(1.1-.40*t),unit(np.tile(ax,(len(P_),1))+(P_-(p0+ax*(((P_-p0)@ax)[:,None])))*5.),np.where(ded,.30,.20)
        H['oreilles'].append((a1,q,f_,co,rg))
        for g_,x,s0,gr in(('av',JC.XV,.655,1.),('ar',JC.XR,-.505,.97)): O+=[lie(pointe(P3((x+e*gr)*k,-(s0+ds+.030),.046),(0,-1,-.30),.046,.0088,corne,-.55),arm,f'sabot_{g_}_{c}') for e,ds in((-.092,-.036),(-.032,.004),(.032,.004),(.092,-.036))]
        R=np.random.default_rng(8); fil=m_uni('moustache',(.86,.83,.78),.45); L_=[]
        for i in range(11): t=.80+.030*(i%4)+R.uniform(-.01,.01); e=(-.034-.018*(i//4))*G_; p,_=sol_(H,P3(k*.6,*T_(H,0,t,e)[1:]),P3(-k,0,0)); v=unit(np.array([k*1.,.42+.25*R.random(),.05-.16*(i//4)])); l=R.uniform(.13,.21); L_.append(tube('m',[tuple(p+v*l*q+P3(0,.05,-.10)*l*q*q) for q in np.linspace(0,1,7)],lambda q:.0013*(1-.75*q),fil,res=1))
        O.append(lie(_joint('moustaches',L_),arm,'tete'))
    qo,Q,fq=MO.queue_(nom,m); cousu_(qo,arm); OO=JC.JAGUAR; q_=np.array([(OO[f'queue{i}'][0],OO[f'queue{i}'][1]) for i in range(1,6)]); Cq=np.stack([np.interp(np.linspace(0,4,80),range(5),q_[:,i]) for i in(0,1)],1); aq=cKDTree(Cq); lon=lambda P_:aq.query(np.stack([-P_[:,1],P_[:,2]],1))[1]/79.; tg=np.gradient(Cq,axis=0); tg/=np.linalg.norm(tg,axis=1,keepdims=True)
    nq=Q-np.stack([0*Q[:,0],-Cq[aq.query(np.stack([-Q[:,1],Q[:,2]],1))[1]][:,0],Cq[aq.query(np.stack([-Q[:,1],Q[:,2]],1))[1]][:,1]],1); rq=Rosaces(Q,unit(nq),lambda A_:np.full(len(A_),.068),lambda A_:np.full(len(A_),.55),7)
    def cq(P_): u=lon(P_); g=bosses(P_,14,2.)*.02; C=FAUVE*(1-.0)+(SABLE-FAUVE)*.4*st(-P_[:,2],-1.,-.5)[:,None]; an=np.maximum(st(u+g,.885,.905),np.maximum.reduce([np.exp(-((u+g-c)/.017)**4) for c in(.60,.675,.745,.815)])); no=np.maximum(rq(P_)[0]*(1-st(u,.55,.60)),an)[:,None]; return C*(1-no)+NOIR_J*no
    peint(qo,cq(Q)*.72); O.append(qo); H['queue']=(qo,Q,fq,cq,lambda P_,n_:(np.full(len(P_),52000.),.0165+.010*st(lon(P_),.85,1.),unit(P3_n(tg[aq.query(np.stack([-P_[:,1],P_[:,2]],1))[1]])+n_*.10),np.full(len(P_),.14))); return H
def P3_n(t): return np.stack([0*t[:,0],-t[:,0],t[:,1]],1)
def nu(X,H=None,O=()):
    """le poil, une fois le harnais posé"""
    H=H or jaguar(X); cv=couvert_(H,list(O)) if O else (lambda P,n:np.zeros(len(P),bool)); H['O']+=list(O); regl=[(H['robe'],H['P'],[tuple(t) for t in H['Ft']],H['teinte'],poil_j(H,cv))]+H['oreilles']+[H['queue']]; pelage(H,X,regl,1.15,.00125,.07,touffes=(.030,.22)); print('poils :',H['soies'].n); return H

# ---- le harnais : d'après l'image
def mosaique_():
    """le plastron de jade : de petites plaques taillées, jointes d'or"""
    m,t,p=nt('jade-mosaique'); v=bro_uv(t); g=t.nodes.new('ShaderNodeRGBToBW'); L(t,image_(t,'jun-mosaique',v,True),g.inputs[0]); k=ramp(t,g.outputs[0],[(.0,(.004,.020,.012)),(.10,(.020,.115,.062)),(.22,(.055,.235,.135)),(.45,(.150,.400,.260))]); r=rgb_(t,image_(t,'jun-mosaique-rel',v,True,True)); k=mixc(t,plage(t,bruitr(t,14,4,rug=.7),.35,.72,.45,0),k,mixc(t,1.,k,(.45,.55,.50),'MULTIPLY')); L(t,creuse(t,k,.03,.6,(.02,.035,.028)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.30; p.inputs['Specular IOR Level'].default_value=.55; relief(t,p,(r[0],.8,.0045),(bruitr(t,40,3),.25,.0010)); return m
def rang_(H,s0,z0,pente,l0,l1,dec,n=97,m=9):
    """la nappe d'un plastron : autour de l'encolure, du bord haut l0 au bord bas l1 (le long de la pente), en (angle, travers)"""
    nn=np.array(pente,float); nn/=np.linalg.norm(nn); an=np.linspace(-pi,pi,n); G=[]
    for j in range(m):
        t=l0+(l1-l0)*j/(m-1); L_=[]
        for a in an:
            c=np.array([s0,z0])-nn*(t if np.isscalar(t) else t); d=np.array([sin(a),0,0])+np.array([0,-nn[1],-nn[0]])*cos(a)*1.; o=P3(0,-c[0],c[1])+d*1.2; h=H['bv'].ray_cast(V(o),V(-d)); q=np.array(h[0]) if h[0] is not None else o-d*.95; nv=np.array(h[1]) if h[0] is not None else d; nv=nv if nv@d>0 else -nv; L_.append((q,nv))
        G.append(L_)
    P=np.array([[q for q,_ in l] for l in G]); N=np.array([[v for _,v in l] for l in G])
    for _ in range(5): P[:,1:-1]=(P[:,:-2]+2*P[:,1:-1]+P[:,2:])/4; N[:,1:-1]=(N[:,:-2]+2*N[:,1:-1]+N[:,2:])/4
    N/=np.linalg.norm(N,axis=2,keepdims=True); return P+N*(dec if np.isscalar(dec) else np.array(dec)[:,None,None]),N,an
def plastron(H,X):
    """le grand collier : le jade entre deux joncs d'or, des clefs d'or aux quarts, le soleil devant, cinq plumes et leurs perles"""
    D=dos_(H); P,N,an=rang_(H,.600,1.485,(.70,.71),0.,.185,.030); m=P.shape[0]; o=grille('plastron',[[tuple(p) for p in l] for l in P],mosaique_()); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[m//2],axis=0),axis=1))]; bro_(o,[(x/.40,1-j/(m-1)) for j in range(m) for x in l]); e=o.modifiers.new('e','SOLIDIFY'); e.thickness=.012; e.offset=0; O=[coud(H,maille(o))]
    for j,r_ in((0,.0105),(m-1,.0120)): O.append(coud(H,tube('jonc',[tuple(p+q*.005) for p,q in zip(P[j],N[j])],r_,X.or_,res=2)))
    def pt(a,v,d=.010): i=np.interp(a,an,range(len(an))); i0=int(min(i,len(an)-2)); f=i-i0; g=lambda A,j:A[j,i0]*(1-f)+A[j,i0+1]*f; j=v*(m-1); j0=int(min(j,m-2)); k=j-j0; p=g(P,j0)*(1-k)+g(P,j0+1)*k; q=g(N,j0)*(1-k)+g(N,j0+1)*k; return p+q/np.linalg.norm(q)*d
    cle=[(0,0),(0,.62),(.62,.62),(.62,.22),(.30,.22),(.30,.42)]; C=[]
    for a0 in(-.62,.62,-1.42,1.42):
        g=1 if a0>0 else -1
        for bas in(0,1): C.append(tube('clef',[tuple(pt(a0+g*(u-.3)*.34,(v if bas==0 else 1-v),.013)) for u,v in cle],.0078,X.or_,res=2))
    O.append(coud(H,_joint('clefs',C)))
    p=pt(0,.62,.020); so=[disque_(X,.098,.30),masque_j(X,.056,.056,.020,X.or_,True)]; so[1].location.y=-.018; bpy.context.view_layer.update(); so[1].data.transform(so[1].matrix_world); so[1].location=(0,0,0); med=_joint('soleil',so); n=N[int(.62*(m-1)),len(an)//2]; y=-V(n); z=V((0,0,1)); z=(z-y*z.dot(y)).normalized(); x=y.cross(z); med.data.transform(M(((x[0],y[0],z[0],p[0]),(x[1],y[1],z[1],p[1]),(x[2],y[2],z[2],p[2]),(0,0,0,1)))); O.append(coud(H,med)); L_={0:[],1:[]}; Q=[]
    for i,a in enumerate((-.36,-.18,0,.18,.36)):
        q=pt(a,1.,.022)+P3(0,0,-.012); h=H['bv'].ray_cast(V((q[0],-1.6,q[2]-.13)),V((0,1,0)))[0]; lo=.215-.040*abs(i-2); d=unit(np.array([0,(h.y-.030-q[1]) if h else 0,-.13])); Q+=[boule_('perle',tuple(q+d*.010),.0125,X.or_,n=2),boule_('perle',tuple(q+d*.032),.0105,X.jade,n=2)]; L_[i%2].append((q+d*.040,d,(0,-1,.1),lo,.021,.06))
    f=voisins(D); O+=[coud(D,_joint('perles',Q))]+[plumes('plumes-c',L_[k],(X.pl_b,X.pl_e)[k],3+k,poids=f,A=D) for k in(0,1)]; return O
def bandeau(H,X):
    """le bandeau du camp, le cabochon de jade au front"""
    A_=autour_t(H); R=[A_(a,.330-.10*(1-cos(a))*.5) for a in np.linspace(-2.05,2.05,45)]; te=lambda q:{'tete':1.}; O=courroie(H,X,R,.040,X.bleu_j,.016,.008,poids=te)
    for e in(-.022,.022): P,N=nappe(H,[[A_(a,.330-.10*(1-cos(a))*.5+e*.98)] for a in np.linspace(-2.05,2.05,45)],.021,0); O.append(coud(H,tube('jonc',[tuple(p) for p in P[:,0]],.0042,X.or_,res=2),te))
    p,q=sol_(H,*A_(0,.345)); q=np.array(q); q=q if q[2]>0 else -q; b=_joint('cabochon',[boule_('jade',(0,0,0),.030,X.jade,(1.,.42,1.25),3),tube('chaton',[(.034*cos(a),0,.042*sin(a)) for a in np.linspace(0,2*pi,33)[:-1]],.0072,X.or_,ferme=True,res=2)]+[boule_('grain',(.045*cos(a),0,.053*sin(a)),.0052,X.or_,n=1) for a in np.linspace(0,2*pi,17)[:-1]]); y=-V(q); z=V((0,0,1)); z=(z-y*z.dot(y)).normalized(); x=y.cross(z); c=np.array(p)+q*.026; b.data.transform(M(((x[0],y[0],z[0],c[0]),(x[1],y[1],z[1],c[1]),(x[2],y[2],z[2],c[2]),(0,0,0,1)))); O.append(coud(H,b,te)); return O
def etoffes(H,X):
    """le tapis du camp, bordé de clefs, sa frange ; la housse sous la selle"""
    D=dos_(H); c=D['coupe']; f=voisins(D); O=[]
    g=[[c.point(-.13+.43*i/21,v*.47,.018) for v in np.linspace(-1,1,41)] for i in range(22)]; o=drape(H,'housse',g,X.bleu_j,f,.010); lisere_(o,22,41,[X.or_],lambda i,j:int(i<1 or i>=20 or j<1 or j>=39)); O.append(o)
    for k in(1,-1):
        n,m=22,26; s0,s1,l1=-.40,-.055,.66; G=[[c.point(s0+(s1-s0)*i/(n-1),k*l1*j/(m-1),.026+.006*(j/(m-1))**2*(1+sin(i*.8))) for i in range(n)] for j in range(m)]; o=drape(H,'tapis',G,X.b_cadre,f,.010); bro_(o,[(i/(n-1),1-(j/(m-1))**1.) for j in range(m) for i in range(n)]); O.append(o); B=np.array(G[-1]); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(B,axis=0),axis=1))]; e=np.linspace(0,s[-1],int(s[-1]/.0062)); O.append(franges(D,np.stack([np.interp(e,s,B[:,q]) for q in range(3)],1)+[0,0,.014],.085,X.frange,poids=f,graine=4+k))
    return O
def cordages(H,X):
    """la corde qui court de la selle à la croupe, son nœud, ses glands et ses bouquets de plumes"""
    D=dos_(H); c=D['coupe']; f=voisins(D); O=[]
    for k in(1,-1):
        P=[c.point(s,k*l,.046) for s,l in((.300,.13),(.285,.25),(.262,.36),(.225,.42),(.10,.47),(-.06,.475),(-.22,.42),(-.36,.30),(-.445,.17))]; O.append(coud(D,corde('corde',P,.0125,X.chanvre),f)); q=np.array(P[2]); O.append(coud(D,_joint('noeud',[corde('n',[tuple(q+P3(k*.022*(1.+.5*sin(2*a)),.034*cos(a+w),.030*sin(a))) for a in np.linspace(0,2*pi,17)[:-1]],.0115,X.chanvre,ferme=True) for w in(0,1.1)]),f)); e=np.array(P[-2]); O.append(coud(D,_joint('noeud',[corde('n',[tuple(e+P3(k*.016*(1.+.5*sin(2*a)),.030*cos(a+w),.028*sin(a))) for a in np.linspace(0,2*pi,17)[:-1]],.0110,X.chanvre,ferme=True) for w in(0,1.1)]),f))
        def bas(q,l): h=H['bv'].ray_cast(V((k*.9,q[1],q[2]-l)),V((-k,0,0)))[0]; return unit(np.array([(h.x+k*.034-q[0]) if h else 0,0,-l]))
        for i,(b,mt,lo) in enumerate(((-.055,X.pl_b,.255),(.0,X.pl_e,.235),(.055,X.pl_b,.265))): d=bas(e,.16); O.append(plumes('plumes-h',[(e+P3(k*.008,b*.45,-.034),d+P3(0,b*2.6,0),(k,0,.1),lo,.026,.05)],mt,11+i,poids=f,A=D))
        for i,b in enumerate((-.030,.012)): d=bas(q,.14); O.append(coud(D,_joint('gl',gland(X,(0,0,0),l=.105,r=.017,mat=(X.bleu_j,X.pl_b)[0])),f)) if False else None
        d=bas(q,.15); O.append(plumes('plumes-n',[(q+P3(k*.006,b,-.030),d+P3(0,b*1.6,0),(k,0,.1),.200,.020,.05) for b in(-.022,.020)],X.pl_b,21,poids=f,A=D))
    return O
def jaguar_harnache(X):
    matieres_monture(X); H=jaguar(X); H['mors']={1:P3(.13,-1.10,1.42),-1:P3(-.13,-1.10,1.42)}
    O=etoffes(H,X)+selle(H,X,X.cuirn,X.or_,siege=X.bleu_j,dec=.030,haut=.72)+sangles(H,X,X.cuirn,X.or_,poitrail=False,dec=.030)+plastron(H,X)+bandeau(H,X)+cordages(H,X); return nu(X,H,O)
