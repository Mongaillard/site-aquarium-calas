# cheval_corps.py : le cheval, sculpté muscle par muscle. Tout est décrit de profil (s vers l'avant, z vers le haut, en
# mètres, garrot à 1,60 m) : des tronçons dont on donne l'épaisseur devant, derrière, dehors, dedans, fondus les uns dans
# les autres. Le volume est ensuite mis en facettes et rangé dans perso/cheval.npz.
#   cheval_corps.py            refait le corps
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
S=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PAS=float(os.environ.get('PAS','.0085'))
# ---- le squelette, de profil : (s, z) ; x est la demi-largeur entre les membres
OS=dict(croupe=(-.46,1.42),rein=(-.20,1.42),dos=(.10,1.40),garrot=(.42,1.44),cou1=(.58,1.40),cou2=(.80,1.62),cou3=(.98,1.83),nuque=(1.09,1.99),nez=(1.445,1.50),
 queue1=(-.77,1.43),queue2=(-.90,1.28),queue3=(-.95,1.08),queue4=(-.96,.86),queue5=(-.95,.62),
 omoplate=(.42,1.50),epaule=(.72,1.14),coude=(.45,1.02),genou=(.465,.49),boulet_av=(.455,.175),couronne_av=(.52,.085),pince_av=(.575,0),
 hanche=(-.52,1.30),grasset=(-.33,1.02),jarret=(-.68,.60),boulet_ar=(-.695,.175),couronne_ar=(-.635,.085),pince_ar=(-.575,0))
XAV,XAR=.150,.165
class Volume:
    def __init__(v,pas=PAS):
        v.pas=pas; v.x=np.arange(-.03,.40,pas); v.s=np.arange(-1.02,1.56,pas); v.z=np.arange(.03,2.34,pas); v.f=np.full((len(v.x),len(v.s),len(v.z)),1.,np.float32); v.SS,v.ZZ=np.meshgrid(v.s,v.z,indexing='ij')
    def champ(v,P,av,ar,de,dd=None,x0=0.,eff=0.,cap=None,pui=2.,marge=.12):
        """distance (à peu près) à un tronçon : P les points de l'axe ; av, ar : épaisseurs du côté gauche et droit du trajet ; de, dd : largeurs dehors, dedans"""
        P=np.array(P,float); n=len(P); raf=6 if n>2 else 1; V=lambda q:np.full(n,float(q)) if np.isscalar(q) else np.array(q,float); av,ar,de=V(av),V(ar),V(de); dd=de if dd is None else V(dd); x0=V(x0); eff=V(eff); cap=V(np.minimum(np.minimum(av,ar),de) if cap is None else cap)
        if raf>1:   # courbes lisses entre les stations
            from scipy.interpolate import PchipInterpolator as Pc
            u=np.arange(n); w=np.linspace(0,n-1,(n-1)*raf+1); lis=lambda q:Pc(u,q)(w); P=np.stack([lis(P[:,0]),lis(P[:,1])],1); av,ar,de,dd,x0,eff,cap=[lis(q) for q in(av,ar,de,dd,x0,eff,cap)]; n=len(P)
        g=max(av.max(),ar.max(),cap.max())+marge; i0,i1=np.searchsorted(v.s,(P[:,0].min()-g,P[:,0].max()+g)); j0,j1=np.searchsorted(v.z,(P[:,1].min()-g,P[:,1].max()+g)); lx=np.abs(x0).max()+max(de.max(),dd.max())+marge; h1=np.searchsorted(v.x,lx); h0=max(0,np.searchsorted(v.x,(x0-dd).min()-marge))
        S_,Z=v.SS[i0:i1,j0:j1],v.ZZ[i0:i1,j0:j1]; meil=np.full(S_.shape,1e9); T=np.zeros(S_.shape); D=np.zeros(S_.shape); A=np.zeros(S_.shape)
        for k in range(max(1,n-1)):
            a=P[k]; b=P[min(k+1,n-1)]; d=b-a; L2=max(d@d,1e-12); t=((S_-a[0])*d[0]+(Z-a[1])*d[1])/L2; tc=np.clip(t,0,1); q0,q1=S_-(a[0]+d[0]*tc),Z-(a[1]+d[1]*tc); L=L2**.5; u=d/L if n>1 else np.array([1.,0]); r=q0*q0+q1*q1; m=r<meil; meil=np.where(m,r,meil); T=np.where(m,k+tc,T); D=np.where(m,-q0*u[1]+q1*u[0],D); A=np.where(m,q0*u[0]+q1*u[1],A)
        I=lambda w:np.interp(T,np.arange(n),w).astype(np.float32)
        ep=np.where(D>0,I(av),I(ar)); X=v.x[h0:h1][:,None,None]-I(x0)[None]; larg=np.where(X>0,I(de)[None],I(dd)[None]); h=np.clip(D/ep,0,1); larg=larg*(1-I(eff)*h**1.4)[None]; c=I(cap); e=(np.abs(D/ep)**pui+np.abs(A/c)**pui)[None]+np.abs(X/larg)**pui
        rho=e**(1/pui); r=np.minimum(ep[None],larg); r=r+(np.minimum(r,c[None])-r)*(np.abs(A/c)[None]/(rho+1e-6) if getattr(v,'juste',False) else 1.)      # juste : l'épaisseur du bout ne compte qu'au bout (sinon le champ s'étale et laisse des crêtes)
        return (slice(h0,h1),slice(i0,i1),slice(j0,j1)),((rho-1)*r).astype(np.float32)
    def plus(v,*a,k=.04,**o):
        a=list(a); zz=np.array(a[0],float)[:,1]
        if zz.max()<.70: a[1:]=[np.array(q,float)*1.10 for q in a[1:]]
        z,g=v.champ(*a,**o); f=v.f[z]; h=np.maximum(k-np.abs(f-g),0)/k; v.f[z]=np.minimum(f,g)-h*h*k*.25
    def moins(v,*a,k=.02,**o):
        z,g=v.champ(*a,**o); g=-g; f=v.f[z]; h=np.maximum(k-np.abs(f-g),0)/k; v.f[z]=np.maximum(f,g)+h*h*k*.25
def sculpte(pas=PAS):
    v=Volume(pas); q=v.plus; m=v.moins
    # le tronc, de la croupe au poitrail : dos creusé, garrot saillant, ventre qui remonte vers le flanc
    s=[-.74,-.62,-.46,-.30,-.12,.08,.28,.44,.60,.72]; ht=[1.41,1.505,1.555,1.535,1.505,1.510,1.560,1.585,1.52,1.40]; bas=[1.15,1.04,.985,.935,.880,.845,.828,.845,.915,1.02]; mi=[1.28,1.26,1.23,1.19,1.15,1.13,1.14,1.18,1.22,1.23]
    q([(a,b) for a,b in zip(s,mi)],[h-b for h,b in zip(ht,mi)],[b-c for b,c in zip(mi,bas)],[.12,.20,.245,.252,.275,.290,.272,.225,.200,.155],eff=[.1,.15,.22,.28,.28,.30,.42,.62,.50,.30],cap=.08,pui=2.1,k=.03)
    # la croupe : fessiers de part et d'autre d'un léger sillon, pointe de la hanche
    q([(-.70,1.36),(-.56,1.41),(-.40,1.42),(-.22,1.40)],[.090,.120,.115,.07],[.12,.17,.17,.11],[.090,.125,.118,.07],x0=[.085,.115,.128,.125],k=.09)
    q([(-.30,1.44),(-.25,1.37)],.045,.05,.038,x0=[.190,.200],k=.12)
    # l'encolure
    q([(.47,1.31),(.64,1.455),(.79,1.615),(.92,1.775),(1.02,1.905),(1.075,1.970)],[.150,.170,.176,.158,.132,.106],[.32,.300,.250,.195,.152,.120],[.185,.166,.138,.112,.094,.084],eff=[.50,.56,.60,.60,.50,.35],cap=.06,pui=2.35,k=.12)
    q([(.60,1.27),(.77,1.43),(.92,1.63),(1.035,1.83)],[.08,.07,.055,.04],[.085,.08,.06,.04],[.055,.048,.040,.032],x0=[.142,.112,.086,.068],k=.11)        # le muscle qui va de la mâchoire à l'épaule
    # la tête
    a,b=np.array(OS['nuque'])+(.0,-.005),np.array(OS['nez']); d=(b-a)/np.linalg.norm(b-a); n=np.array([-d[1],d[0]]); H=lambda t,e=0:tuple(a+(b-a)*t+n*e)
    q([H(t) for t in(0,.10,.22,.38,.55,.72,.88,.97)],[.082,.096,.102,.096,.087,.080,.074,.058],[.085,.130,.160,.158,.128,.096,.082,.066],[.074,.096,.106,.092,.072,.061,.064,.056],cap=.045,pui=2.3,k=.06)
    q([H(.17,-.070),H(.31,-.080)],.085,.080,.038,x0=[.072,.068],k=.045)       # la ganache
    q([H(.34,.022),H(.62,.012)],[.014,.010],[.014,.010],[.017,.010],x0=[.086,.062],k=.040)   # la crête sous l'œil
    q([H(.13,.066),H(.25,.058)],.022,.020,.022,x0=[.084,.095],k=.040)         # l'arcade
    q([H(.70,.050),H(.40,.066)],.020,.022,.030,k=.040)                        # le chanfrein
    q([H(.875,.030),H(.955,.020)],.030,.030,.022,x0=[.048,.044],k=.026); m([H(.915,.030),H(.955,.010)],.014,.014,.018,x0=[.072,.068],k=.016)   # le naseau
    q([H(.90,-.052),H(.975,-.040)],.028,.028,.040,k=.028); m([H(.82,-.036),H(.91,-.032),H(1.05,-.020)],.0050,.0050,.05,x0=[.058,.052,.0],k=.016)      # la lèvre, la bouche
    # l'épaule et l'avant-main
    q([(.45,1.42),(.52,1.33),(.62,1.23),(.70,1.145)],[.07,.110,.115,.090],[.09,.15,.16,.13],[.040,.060,.070,.064],x0=[.120,.168,.186,.182],k=.13)
    q([(.60,1.20),(.50,1.12),(.43,1.03)],[.095,.095,.060],[.095,.105,.070],[.068,.074,.052],x0=[.180,.188,.176],k=.065)                             # le triceps
    q([(.735,1.18),(.70,1.05),(.60,.95)],[.075,.085,.06],[.08,.08,.06],[.075,.080,.065],x0=[.085,.090,.095],k=.060)                                 # le poitrail
    q([(.445,1.06),(.445,.95),(.455,.82),(.462,.68),(.465,.575)],[.080,.080,.064,.046,.040],[.085,.082,.064,.045,.039],[.064,.070,.056,.041,.038],[.060,.056,.046,.037,.036],x0=[.170,.166,.158,.152,.150],k=.055)
    q([(.505,.93),(.498,.80)],[.028,.020],[.03,.02],[.042,.030],x0=[.170,.162],k=.045)                                                              # l'extenseur
    q([(.467,.535),(.469,.485),(.460,.445)],[.042,.046,.036],[.035,.041,.037],[.043,.046,.038],x0=.150,k=.026); q([(.430,.505)],.015,.015,.018,x0=.150,k=.025)   # le genou
    q([(.462,.44),(.460,.33),(.457,.235)],[.026,.0235,.027],[.028,.025,.030],[.0285,.0255,.030],x0=.150,k=.02); q([(.436,.45),(.432,.33),(.427,.22)],.013,.015,.014,x0=.150,k=.02)   # le canon, le tendon
    q([(.458,.200),(.460,.165)],[.035,.034],[.042,.042],[.038,.036],x0=.150,k=.025); q([(.470,.165),(.523,.092)],[.031,.036],[.031,.036],[.032,.040],x0=.150,k=.025)   # le boulet, le paturon
    # l'arrière-main
    q([(-.47,1.36),(-.44,1.21),(-.385,1.06),(-.345,.97)],[.17,.18,.130,.075],[.21,.21,.165,.095],[.085,.100,.084,.058],x0=[.140,.160,.168,.166],k=.095)
    q([(-.655,1.38),(-.710,1.25),(-.70,1.10),(-.640,.96),(-.585,.86)],[.10,.11,.11,.09,.05],[.070,.085,.080,.058,.035],[.078,.092,.084,.062,.036],x0=[.105,.130,.143,.156,.160],k=.080)   # la fesse
    q([(-.265,1.36),(-.30,1.22),(-.335,1.07)],[.07,.085,.07],[.10,.13,.12],[.055,.062,.056],x0=[.175,.182,.178],k=.13)                                       # le tenseur, de la hanche à la rotule
    q([(-.345,1.03),(-.32,.975)],.045,.045,.045,x0=.180,k=.055)                                                                                     # la rotule
    q([(-.375,1.00),(-.47,.86),(-.575,.73),(-.65,.645)],[.100,.082,.054,.042],[.125,.105,.072,.052],[.074,.066,.046,.037],[.064,.055,.042,.035],x0=[.168,.168,.166,.165],k=.055)
    q([(-.610,.90),(-.685,.77),(-.748,.668)],[.030,.024,.022],[.026,.017,.018],[.022,.016,.018],x0=.165,k=.045)                                     # la corde du jarret
    q([(-.662,.645),(-.685,.585),(-.688,.53)],[.047,.047,.038],[.057,.052,.040],[.042,.044,.037],x0=.165,k=.03); q([(-.750,.668),(-.742,.60)],.022,.022,.023,x0=.165,k=.04)   # le jarret
    q([(-.688,.53),(-.690,.38),(-.694,.235)],[.030,.0265,.029],[.031,.027,.031],[.032,.0275,.031],x0=.165,k=.02); q([(-.726,.56),(-.722,.38),(-.728,.22)],.014,.016,.015,x0=.165,k=.02)
    q([(-.695,.200),(-.693,.165)],[.036,.035],[.044,.044],[.039,.037],x0=.165,k=.025); q([(-.684,.165),(-.630,.092)],[.032,.037],[.032,.037],[.033,.041],x0=.165,k=.025)
    # le flanc creusé, le pli du grasset
    q([(-.30,1.05),(-.19,.955)],.04,.05,.032,x0=[.155,.13],k=.08)
    q([(-.72,1.40),(-.80,1.355),(-.86,1.27)],[.042,.036,.024],[.042,.036,.024],[.044,.036,.024],k=.06)                                               # la base de la queue
    return v
RELIEFS=[   # (tracé de profil, largeur, creux < 0 ou bosse > 0 en mètres) : posés sur les flancs du corps fini, éteints aux deux bouts
 ([(.70,1.24),(.80,1.38),(.93,1.57),(1.02,1.74)],.030,-.013),          # la gouttière de la jugulaire
 ([(.50,1.50),(.60,1.58),(.74,1.72),(.90,1.90)],.045,-.007),           # sous la crinière
 ([(.47,1.47),(.54,1.36),(.62,1.25),(.68,1.17)],.018,.006),            # l'épine de l'omoplate
 ([(.43,1.40),(.50,1.27),(.57,1.17)],.032,-.010),([(.55,1.42),(.63,1.30),(.70,1.21)],.026,-.008),   # de part et d'autre
 ([(.36,1.30),(.375,1.15),(.40,1.03)],.030,-.013),                     # derrière l'épaule
 ([(.62,1.10),(.54,1.03),(.47,.99)],.022,-.008),([(.50,1.13),(.44,1.08)],.020,-.006),               # les chefs du triceps
 ([(.462,.94),(.468,.80),(.468,.64)],.013,-.006),([(.425,.90),(.440,.74),(.445,.60)],.012,-.004),   # l'avant-bras
 ([(-.545,1.37),(-.600,1.24),(-.600,1.10),(-.545,.98)],.026,-.013),([(-.655,1.30),(-.665,1.15),(-.635,1.02)],.020,-.006),   # les muscles de la fesse
 ([(-.36,1.30),(-.40,1.17),(-.41,1.05)],.036,-.008),                   # la cuisse
 ([(-.19,1.31),(-.20,1.19),(-.23,1.07)],.060,-.022),                   # le creux du flanc
 ([(-.30,1.47),(-.42,1.50),(-.56,1.47)],.030,-.006),
 ([(-.44,.95),(-.53,.84),(-.61,.73)],.015,-.007),                      # la jambe
 ([(-.02,1.00),(.12,.955),(.28,.95)],.030,.006),                       # la veine de l'éperon
 *[([(t+.05,1.34),(t,1.20),(t-.005,1.08),(t+.04,.97)],.013,-.0035) for t in np.arange(-.10,.31,.062)],   # entre les côtes
 ([(1.125,1.79),(1.19,1.70),(1.275,1.62)],.020,-.010),                 # sous la ganache
 ([(1.205,1.835),(1.275,1.745),(1.335,1.665)],.012,.006),              # la crête de la joue
 ([(.452,.42),(.446,.33),(.442,.24)],.007,-.006),([(-.712,.52),(-.709,.38),(-.713,.25)],.007,-.006)]    # entre l'os et le tendon
def lisse(P,F,n,l=.5):
    from scipy.sparse import coo_matrix,diags
    e=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]); A=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(P),)*2).tocsr(); A=((A+A.T)>0).astype(float); A=diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
    for _ in range(n): P=P+l*(A@P-P); P=P-(l+.03)*(A@P-P)*.92   # aller-retour : les facettes s'effacent, le volume reste
    return P
def relief(P,F):
    from scipy.interpolate import PchipInterpolator as Pc
    n=np.zeros_like(P); a,b,c=(P[F[:,i]] for i in range(3)); g=np.cross(b-a,c-a)
    for i in range(3): np.add.at(n,F[:,i],g)
    n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12); s_,z=-P[:,1],P[:,2]; dep=np.zeros(len(P)); cote=np.clip((np.abs(n[:,0])-.15)/.5,0,1)*(n[:,0]*P[:,0]>0)
    for q,l,e in RELIEFS:
        q=np.array(q,float); u=np.arange(len(q)); w=np.linspace(0,len(q)-1,40); C=np.stack([Pc(u,q[:,0])(w),Pc(u,q[:,1])(w)],1); pr=(s_>C[:,0].min()-4*l)&(s_<C[:,0].max()+4*l)&(z>C[:,1].min()-4*l)&(z<C[:,1].max()+4*l); i=np.flatnonzero(pr)
        if not len(i): continue
        d=np.hypot(s_[i][:,None]-C[:,0],z[i][:,None]-C[:,1]); j=d.argmin(1); t=j/39; dep[i]+=e*np.exp(-(d[np.arange(len(i)),j]/l)**2)*np.sin(np.pi*np.clip(t*.88+.06,0,1))**.7*cote[i]
    return P+n*dep[:,None]
def maille(v):
    from skimage.measure import marching_cubes
    from scipy.ndimage import gaussian_filter
    f=v.f; i0=np.searchsorted(v.x,-1e-6); g=f[i0:]; f=np.concatenate([g[:0:-1],g],0); f=gaussian_filter(f,.75); V,F,_,_=marching_cubes(f,0.); x=(V[:,0]-(len(g)-1))*v.pas; s=v.s[0]+V[:,1]*v.pas; z=v.z[0]+V[:,2]*v.pas
    P=np.stack([x,-s,z],1); F=F[:,::-1]
    # on ne garde que le grand morceau
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    n=len(P); c,l=connected_components(coo_matrix((np.ones(len(F)*2),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),shape=(n,n)),False); b=np.bincount(l).argmax(); ok=l==b; idx=np.cumsum(ok)-1; P,F=P[ok],idx[F[ok[F].all(1)]]; P=lisse(P,F,4); return lisse(relief(P,F),F,1),F
if __name__=='__main__':
    import time; t=time.time(); P,F=maille(sculpte()); os.makedirs(f'{S}/perso',exist_ok=True); np.savez_compressed(f'{S}/perso/cheval.npz',P=P.astype('f4'),F=F.astype('i4')); print('corps',len(P),'sommets',len(F),'facettes',P.min(0).round(2),P.max(0).round(2),round(time.time()-t,1),'s')
