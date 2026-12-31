# pierres_jungle.py : les pierres sculptées des engins océlans, taillées en volume (numpy seul) d'après l'image : la tête de jaguar rugissante du bélier et le bloc à visage de la catapulte.
# Repère : x sur le côté (la forme est symétrique), f vers l'avant, z en hauteur ; en mètres. On garde le résultat dans perso/ tant que ce fichier ne change pas.
import os,sys,hashlib,numpy as np
import gardien_forme as GF
from gardien_forme import Vol,ell,cap,loc,bloc,rx,ry,rz,st,bruit
ICI=os.path.dirname(os.path.abspath(__file__))
COTE=np.array([[0,0,1],[1,0,0],[0,1,0]],float)      # une dalle de côté : u = f, v = z, l'épaisseur vers x
def _tuyau(v,P,r,k=.012,n=26,**o):
    """un boudin qui suit une ligne ; r : un rayon ou une fonction de u (0 à 1)"""
    from scipy.interpolate import PchipInterpolator as Pc
    P=np.array(P,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; T=np.linspace(0,1,n); Q=Pc(s/s[-1],P)(T); r=r if callable(r) else (lambda u,a=r:a); R=np.array([r(t) for t in T]); lo,hi=Q.min(0)-R.max()-.02,Q.max(0)+R.max()+.02
    def e(p):
        d=None
        for i in range(n-1): q=cap(p,Q[i],Q[i+1],R[i],R[i+1]); d=q if d is None else np.minimum(d,q)
        return d
    creux=o.pop('creux',False); return v.moins(e,lo,hi,k) if creux else v.plus(e,lo,hi,k=k,**o)
def _creuse(v,c,r,k=.008): c,r=np.array(c,float),np.array(r,float); return v.moins(lambda p:ell(p,c,r),c-r-.02,c+r+.02,k)
def _dent(v,a,b,r,k=.004,**o):
    """une dent : un cône un peu courbe, la pointe émoussée"""
    a,b=np.array(a,float),np.array(b,float); m=(a+b)/2+np.array([0,.10,0])*np.linalg.norm(b-a); return _tuyau(v,[a,m,b],lambda u:r*(1-.80*u**1.5),k=k,n=9,**o)
def jaguar(pas=.0085):
    """la tête : le collier carré gravé de glyphes, le crâne, les arcades, le mufle, la gueule ouverte et ses crocs, la langue"""
    v=Vol((0,-.22,-.47),(.42,.64,.52),pas,True); B=v.boule; G=lambda *a,**k:v.boite(*a,**k)
    G((0,.150,.165),(.250,.185,.205),.105,k=.05); B((0,.10,.255),(.235,.215,.145),k=.05)                   # le crâne
    G((0,.120,-.170),(.243,.150,.225),.075,k=.05)                                                          # les joues, l'attache de la mâchoire
    G((0,.325,.105),(.175,.170,.095),.060,k=.035); B((.088,.432,.082),(.112,.100,.080),k=.028)          # le mufle, les babines gonflées
    v.boite((0,.360,.205),(.078,.170,.040),.026,rx(17),k=.022)                                              # l'arête du nez
    B((.170,.255,.120),(.085,.100,.075),k=.03)                                                              # la pommette
    v.moins(lambda p:bloc(loc(p,(0,.390,-.138),np.eye(3)),(.158,.285,.128),.070),(-.03,.05,-.32),(.20,.72,.02),.016)      # la gueule
    v.moins(lambda p:ell(p,(.0,.30,-.14),(.255,.150,.128)),(-.03,.12,-.30),(.30,.48,.02),.02)                          # les coins, fendus vers l'arrière
    G((0,.315,-.345),(.163,.180,.058),.042,k=.030); _tuyau(v,[(0,.492,-.298),(.090,.480,-.296),(.150,.420,-.290),(.176,.320,-.278),(.198,.215,-.245)],.024,k=.012)      # la mâchoire du bas, sa lèvre
    _tuyau(v,[(.165,.440,.012),(.196,.350,.012),(.226,.262,-.018),(.246,.190,-.085),(.243,.165,-.165),(.224,.205,-.238),(.192,.262,-.285)],.027,k=.012,g=2)      # la lèvre fait le tour du coin
    _tuyau(v,[(.200,.352,.108),(.246,.270,.098),(.274,.170,.040),(.280,.120,-.050),(.272,.108,-.140)],lambda u:.031-.010*u,k=.010,g=3)                          # le pli de la joue
    for d,r in((.052,.013),(.090,.0085)): _tuyau(v,[(.236+d*.15,.262-d*.6,.030-d*.1),(.266,.176-d*.55,-.030),(.268,.140-d*.5,-.110),(.262,.140-d*.4,-.170)],r,k=.004,creux=True)      # deux sillons
    # le nez : large, carré, deux narines profondes, le sillon jusqu'à la lèvre
    G((0,.512,.168),(.070,.036,.044),.024,k=.014,g=4); B((.052,.515,.150),(.036,.036,.034),k=.012,g=4); _creuse(v,(.036,.556,.150),(.019,.026,.022),.006); _creuse(v,(.066,.545,.140),(.012,.024,.013),.006)
    v.moins(lambda p:bloc(loc(p,(0,.560,.060),np.eye(3)),(.0045,.055,.075),.003),(-.02,.48,-.03),(.03,.64,.15),.010)
    for z,x0,x1 in((.100,.075,.172),(.072,.070,.182),(.044,.080,.180)): _tuyau(v,[(x0,.545-(x0*1.9)**4*.5,z),((x0+x1)/2,.528,z+.004),(x1,.455,z+.002)],.0062,k=.004,creux=True)      # les rangs de moustaches
    # l'œil : l'orbite creuse, l'anneau, la bille de jade ; l'arcade lourde par-dessus
    o=np.array((.145,.330,.206)); d=GF.nz((.42,.90,.05)); _creuse(v,o+d*.018,(.060,.060,.054),.012); a=np.cross((0,0,1.),d); a/=np.linalg.norm(a); b=np.cross(d,a); an=[o+d*.012+(a*np.cos(t)*.052+b*np.sin(t)*.047) for t in np.linspace(0,2*np.pi,17)]; _tuyau(v,an,.0125,k=.006,n=34,g=5); B(o-d*.006,(.040,.040,.040),k=.002,j=1.,g=6)
    _tuyau(v,[(.052,.418,.262),(.085,.412,.296),(.150,.368,.306),(.210,.290,.292),(.246,.205,.258)],lambda u:.036+.012*np.sin(np.pi*u),k=.012,g=7)
    _tuyau(v,[(.050,.385,.318),(.120,.350,.358),(.200,.250,.352)],.007,k=.005,creux=True)
    for x in(.0,.070): _tuyau(v,[(x,.40,.285),(x*1.2,.28,.375),(x*1.5,.12,.408),(x*1.7,-.02,.40)],.0055,k=.004,creux=True)      # les joints du front
    for f in(.10,.30): _tuyau(v,[(0,f,.42-.30*max(0,f-.12)),(.10,f,.405-.30*max(0,f-.12)),(.20,f-.02,.34-.2*max(0,f-.12))],.0055,k=.004,creux=True)
    # l'oreille : ronde, épaisse, creusée vers l'avant
    v.boite((.222,.070,.372),(.074,.040,.088),.036,ry(24)@rz(-18),k=.018,g=8); _creuse(v,(.232,.122,.378),(.046,.052,.056),.010)
    # le collier : une dalle épaisse, le cadre en clé, la barre, la volute
    G((0,-.070,.000),(.288,.128,.372),.060,k=.012,g=9); C=lambda f,z,a,b,e=.018,**k:v.boite((.290,f,z),(e+.010,a,b),.010,k=.004,**({} if 'creux' in k else dict(g=10)),**k)
    C(-.058,.185,.112,.128); C(-.052,.185,.060,.074,.020,creux=True); v.boite((.284,-.052,.176),(.014,.026,.040),.008,k=.004,g=10); v.boite((.300,.030,.185),(.022,.030,.024),.006,k=.004,creux=True)
    C(-.060,.012,.112,.030); C(-.108,-.190,.066,.128); C(-.108,-.190,.028,.080,.020,creux=True); v.boite((.284,-.108,-.190),(.014,.012,.048),.006,k=.004,g=10)
    c=np.array((.296,.020,-.185)); v.plus(lambda p:bloc([p[0]-c[0],np.hypot(p[1]-c[1],p[2]-c[2])-.0,0*p[2]],(.026,.088,1.),.012),c-[.05,.11,.11],c+[.05,.11,.11],k=.006,g=11); T=np.linspace(0,1,44); _tuyau(v,[(.326,c[1]+(.064-.052*t)*np.cos(2.2-11.5*t),c[2]+(.064-.052*t)*np.sin(2.2-11.5*t)) for t in T],.0090,k=.004,n=60,creux=True)
    # les crocs, les dents, la langue
    D=lambda a,b,r,g=12:_dent(v,a,b,r,g=g)
    D((.122,.468,.012),(.112,.490,-.205),.0385); D((.120,.440,-.292),(.116,.452,-.150),.0340)
    for x in(.022,.066): D((x,.500,.004),(x,.505,-.052),.0195); D((x*1.02,.478,-.288),(x*1.02,.482,-.232),.0175)
    for i,(f,z) in enumerate(((.385,-.045),(.325,-.050),(.268,-.060))): D((.158+.012*i,f,.004-.012*i),(.150+.012*i,f,z),.0185); D((.148+.012*i,f,-.280+.012*i),(.146+.012*i,f,-.232+.014*i),.0170)
    B((0,.300,-.262),(.092,.165,.045),k=.012,g=13); _tuyau(v,[(0,.445,-.232),(0,.33,-.216),(0,.20,-.235)],.007,k=.006,creux=True)
    P,F,j,g=v.peau(200); return P,F,j,g
def serpent(pas=.0085):
    """la tête de serpent à plumes qui garde les escaliers et les proues : long museau plat, gueule en auge, le pli de la joue, le sourcil, trois bandes sur le front, et derrière les deux volutes de la crête"""
    v=Vol((0,-.52,-.40),(.36,.86,.50),pas,True); B=v.boule; G=lambda *a,**k:v.boite(*a,**k); T=lambda P,r,**o:_tuyau(v,P,r,**{**dict(k=.010),**o})
    G((0,.130,.130),(.210,.215,.132),.080,k=.05); G((0,.045,-.110),(.232,.150,.215),.075,k=.05)          # le crâne, la joue
    v.boite((0,.460,.095),(.150,.290,.050),.045,rx(-4),k=.04); v.boite((0,.400,.150),(.085,.230,.040),.035,rx(9),k=.03)      # le museau, son arête
    B((.082,.672,.138),(.078,.085,.048),k=.030); B((0,.690,.120),(.090,.070,.040),k=.03)                    # le bout du nez, relevé, deux bosses
    v.moins(lambda p:bloc(loc(p,(0,.520,-.082),np.eye(3)),(.148,.380,.108),.050),(-.03,.10,-.24),(.20,.88,.06),.014)      # la gueule
    v.moins(lambda p:ell(p,(.0,.30,-.080),(.225,.130,.088)),(-.03,.14,-.20),(.26,.46,.04),.016)
    G((0,.440,-.256),(.166,.306,.058),.034,k=.022)
    T([(0,.752,-.214),(.105,.748,-.214),(.150,.722,-.214),(.172,.640,-.214),(.180,.450,-.218),(.192,.290,-.228),(.212,.190,-.245)],.0255,k=.016)      # la lèvre du bas, presque carrée devant
    T([(0,.768,.058),(.090,.762,.056),(.142,.728,.050),(.166,.650,.040),(.176,.500,.034),(.194,.350,.036),(.222,.240,.010),(.236,.170,-.070),(.234,.150,-.150),(.216,.190,-.235)],lambda u:.0265+.008*u,k=.014,g=2)      # la lèvre du haut tourne le coin et descend
    T([(.176,.440,.082),(.218,.300,.092),(.256,.180,.062),(.274,.090,-.030),(.274,.062,-.140),(.244,.110,-.255),(.170,.180,-.312)],lambda u:.034+.008*np.sin(np.pi*u),k=.014,g=3)      # le grand pli de la joue
    T([(.246,.160,.118),(.282,.050,.060),(.290,-.010,-.060),(.274,.000,-.200),(.190,.050,-.318)],.031,k=.014,g=3)
    for d in(0,1): T([(.200+.034*d,.330-.13*d,.064+.040*d),(.246+.022*d,.200-.11*d,.036+.045*d),(.262+.018*d,.118-.085*d,-.060+.02*d),(.258+.014*d,.106-.07*d,-.150),(.234+.012*d,.150-.075*d,-.248)],.0095,k=.004,creux=True)
    # le nez : deux narines profondes sur le dessus, le sillon du milieu
    _creuse(v,(.084,.728,.168),(.034,.030,.020),.012); T([(0,.79,.06),(0,.765,.13),(0,.68,.180),(0,.50,.205),(0,.32,.255)],.0052,k=.004,creux=True)
    for z in(.098,.076): T([(.060,.775,z),(.120,.752,z-.004),(.170,.670,z-.012)],.0050,k=.004,creux=True)
    # l'œil sous son sourcil
    o=np.array((.172,.315,.150)); d=GF.nz((.80,.55,.12)); _creuse(v,o+d*.020,(.052,.062,.044),.012); B(o-d*.004,(.036,.040,.036),k=.002,g=6); a=np.cross((0,0,1.),d); a/=np.linalg.norm(a); b=np.cross(d,a); T([o+d*.010+(a*np.cos(t)*.056+b*np.sin(t)*.038) for t in np.linspace(0,2*np.pi,17)],.0105,k=.006,n=34,g=5)
    T([(.066,.520,.176),(.104,.470,.212),(.152,.390,.234),(.196,.280,.232),(.222,.180,.200),(.226,.120,.150)],lambda u:.032+.022*np.sin(np.pi*u),k=.026,g=7); T([(.080,.500,.214),(.140,.400,.262),(.205,.260,.262),(.238,.160,.215)],.0058,k=.004,creux=True)
    # les trois bandes du front, le petit enroulement derrière l'œil
    for i,f in enumerate((.225,.110,-.005)): T([(0,f+.018,.262+.018*i),(.090,f+.010,.255+.018*i),(.165,f-.010,.215+.018*i),(.208,f-.030,.150+.014*i)],.046,k=.007,g=8+i%2)
    c=np.array((.228,.045,.170)); v.plus(lambda p:bloc([p[0]-c[0],np.hypot(p[1]-c[1],p[2]-c[2]),0*p[2]],(.050,.082,1.),.016),c-[.08,.12,.12],c+[.08,.12,.12],k=.010,g=10)
    T([(.279,c[1]+(.064-.054*t)*np.cos(.4+8.6*t),c[2]+(.064-.054*t)*np.sin(.4+8.6*t)) for t in np.linspace(0,1,30)],.0105,k=.004,n=44,creux=True)
    # la crête : deux rouleaux dont on voit la spirale de côté ; une bande peinte court sur leur dos
    for (cf,cz,r,w),g_ in(((-.235,.205,.225,.205),11),((-.300,-.175,.150,.190),12)):
        c=np.array((0,cf,cz)); v.plus(lambda p,c=c,r=r,w=w:bloc([p[0],np.hypot(p[1]-c[1],p[2]-c[2]),0*p[2]],(w,r,1.),.022),c-[.03,r+.03,r+.03],c+[w+.03,r+.03,r+.03],k=.010,g=g_)
        v.moins(lambda p,c=c,r=r,w=w:np.maximum(np.abs(p[0])-w*.70,np.abs(np.hypot(p[1]-c[1],p[2]-c[2])-r-.006)-.016),c-[.03,r+.04,r+.04],c+[w,r+.04,r+.04],.006)      # la gorge du dos
        T([(w+.004,c[1]+(r*.80-r*.72*t)*np.cos(1.9-12.2*t),c[2]+(r*.80-r*.72*t)*np.sin(1.9-12.2*t)) for t in np.linspace(0,1,60)],lambda u,r=r:.075*r*(1-.35*u),k=.005,n=84,creux=True)
    G((0,-.150,-.030),(.165,.200,.250),.050,k=.02)      # la nuque, un bloc : elle entre dans l'escalier ou dans la proue
    # les dents
    D=lambda a,b,r,g=13:_dent(v,a,b,r,g=g)
    D((.118,.676,.046),(.112,.690,-.120),.0370); D((.124,.612,-.215),(.120,.618,-.068),.0350)
    for x in(.022,.062): D((x,.742,.040),(x,.746,-.018),.0165); D((x,.728,-.214),(x,.732,-.166),.0160)
    for i in range(5): f=.560-.062*i; D((.146+.008*i,f,.030),(.140+.008*i,f+.004,-.024),.0165); (i>0) and D((.142+.010*i,f-.01,-.214),(.138+.010*i,f-.006,-.164),.0160)
    B((0,.440,-.206),(.095,.250,.030),k=.010,g=14); T([(0,.650,-.180),(0,.45,-.174),(0,.26,-.190)],.0065,k=.005,creux=True)
    P,F,j,g=v.peau(200); return P,F,j,g
def visage(pas=.0065,h=.200):
    """le contrepoids : un cube de pierre, un masque sculpté devant : sourcils, yeux ronds cerclés, nez large, bouche carrée, crocs en crochet"""
    v=Vol((0,-h-.05,-h-.05),(h+.05,h+.09,h+.05),pas,True); G=lambda *a,**k:v.boite(*a,**k); f=h
    G((0,0,0),(h,h,h*.98),.040); T=lambda P,r,**o:_tuyau(v,P,r,**{**dict(k=.007,n=30),**o})
    for z in(.055,-.062): T([(h+.002,-h,z),(h+.002,0,z+.012),(h+.002,h*.8,z-.006)],.0055,k=.004,creux=True)
    T([(h+.002,.03,.055),(h+.002,.02,.13),(h+.002,.035,h)],.0055,k=.004,creux=True); T([(0,-.02,h),(.10,-.03,h),(h,-.02,h)],.0055,k=.004,creux=True)
    c=np.array((.092,f+.004,.098)); v.boule(c,(.046,.020,.046),k=.004,g=2); T([c+[.052*np.cos(t),.004,.052*np.sin(t)] for t in np.linspace(0,2*np.pi,17)],.0125,n=34,g=3); T([c+[.052*np.cos(t)*.62,.020,.052*np.sin(t)*.62] for t in np.linspace(0,2*np.pi,17)],.0035,k=.003,creux=True)
    T([(.034,f,.158),(.060,f+.006,.172),(.112,f+.006,.172),(.150,f,.150),(.158,f-.004,.118)],.0165,g=4)      # le sourcil
    v.boule((0,f+.014,.052),(.040,.045,.042),k=.014,g=5); v.boule((.034,f+.006,.036),(.028,.032,.026),k=.012,g=5); _creuse(v,(.028,f+.040,.026),(.013,.018,.012),.005)
    v.moins(lambda p:bloc(loc(p,(0,f+.01,-.088),np.eye(3)),(.098,.046,.044),.016),(-.02,f-.06,-.16),(.13,f+.08,-.02),.006)
    T([(0,f+.012,-.020),(.070,f+.012,-.020),(.118,f+.006,-.040),(.130,f+.004,-.090)],.0200,g=6); T([(.130,f+.004,-.085),(.134,f+.008,-.135),(.105,f+.012,-.152),(.088,f+.012,-.128)],lambda u:.0175-.007*u,g=6)
    T([(0,f+.006,-.142),(.075,f+.006,-.142)],.0120,g=7); T([(0,f+.028,-.012),(0,f+.030,-.034)],.004,k=.003,creux=True)
    for i in range(3): v.boite((.017+.033*i,f-.004,-.062),(.0135,.022,.020),.007,k=.003,g=8); v.boite((.017+.033*i,f-.004,-.118),(.0135,.022,.014),.006,k=.003,g=8)
    for a in(0,1): T([(.165,f-.002,.075-.10*a),(.150,f+.004,.050-.10*a),(.168,f+.002,.020-.10*a)],.0085,g=9)
    return v.peau(100)
def creux(P,F):
    """1 au fond d'un sillon, 0 ailleurs : la surface y est plus basse que sa moyenne d'alentour"""
    from scipy.sparse import coo_matrix,diags
    n=len(P); a=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]); W=coo_matrix((np.ones(2*len(a)),(np.r_[a[:,0],a[:,1]],np.r_[a[:,1],a[:,0]])),shape=(n,n)).tocsr(); W=diags(1/np.maximum(np.asarray(W.sum(1)).ravel(),1))@W; Q=P.copy()
    for _ in range(14): Q=W@Q
    return st(((Q-P)*GF.normales(P,F)).sum(1),.0008,.0055)
GRIS=dict(PIERRE=(.345,.300,.232),PALE=(.500,.445,.350),SOMBRE=(.150,.128,.098))
def pose(nom,pas=None):
    """la pierre prête à poser : points, faces, couleur, jade, mousse"""
    pas=pas or(.0065 if nom=='visage' else .0085); k=hashlib.md5((open(ICI+'/pierres_jungle.py').read()+nom+str(pas)).encode()).hexdigest()[:10]; f=f'{ICI}/../perso/pierre-{nom}-{k}.npz'
    if os.path.exists(f): Z=np.load(f); return {n:Z[n] for n in Z.files}
    P,F,j,g=globals()[nom](pas); av={n:getattr(GF,n) for n in GRIS}; [setattr(GF,n,np.array(c)) for n,c in GRIS.items()]
    try: T=GF.taille(P,F,j,np.where(g>0,1,0)*0+3,77 if nom=='visage' else 41,s=(.60,.5,.5) if nom=='visage' else (.34,.30,.27),f=.30,vert=.30)
    finally: [setattr(GF,n,c) for n,c in av.items()]
    C=T['C']; m=C.mean(0); v=(T['jade']<.4)[:,None]; C[:]=np.where(v,m+(C-m)*.62,np.minimum(C*(1.3,2.6,1.5),(.10,.42,.20)))      # une seule pierre, à peine marbrée
    cr=creux(P,F); C*=(1-.62*cr)[:,None]      # la poussière sombre dans les sillons
    if nom=='jaguar':
        x,q,z=P.T; C[g==12]=C[g==12]*.55+np.array((.46,.41,.31))*.55; C[g==13]*=(.62,.44,.36); dedans=(z<.005)&(z>-.30)&(np.abs(x)<.17)&(g!=12); C=C*(1-.72*st(.36-q,0,.16)*dedans)[:,None]
    if nom=='serpent':
        x,q,z=np.abs(P[:,0]),P[:,1],P[:,2]; us=.66+.34*st(bruit(P,.035,3,3),-.45,.05)-.30*st(bruit(P,.016,9,2),.35,.70); R=np.zeros(len(P))      # la peinture rouge, usée par la pluie
        for cf,cz,r,w in((-.235,.205,.225,.205),(-.300,-.175,.150,.190)): d=np.hypot(q-cf,z-cz); R=np.maximum(R,(np.abs(d-r)<.030)*(x<w*.74)*(q<.10)*(z>-.10))
        fr=(z>.215)&(q>-.03)&(q<.24)&(g<8); R=np.maximum(R,fr*1.); R=np.maximum(R,(x<.040)*(z>.12)*(q>.22)*(q<.76)*.80); C=C*(1-(R*us)[:,None])+np.array((.200,.018,.014))*(.65+.5*(C.mean(1)/C.mean()))[:,None]*(R*us)[:,None]
        ge=(g!=13)&(z<.030)&(z>-.236)&(x<.146+.03*(q<.4))&(q<.745)&(q>.10); prof=st(.62-q,0,.40); C=np.where(ge[:,None],np.array((.260,.030,.024))*(1-.80*prof)[:,None],C); C[g==13]=C[g==13]*.45+np.array((.52,.46,.35))*.62; C[g==6]=np.array((.62,.60,.54)); o=np.array((.172,.315,.150)); d=GF.nz((.80,.55,.12)); pu=((np.c_[x,q,z]-o)@d>.012)&(np.linalg.norm(np.c_[x,q,z]-o-((np.c_[x,q,z]-o)@d)[:,None]*d,axis=1)<.013)&(g==6); C[pu]=(.02,.018,.016); C*=(1-.45*cr*(~ge))[:,None]
    T['C']=np.clip(C,.003,.9); os.makedirs(os.path.dirname(f),exist_ok=True); np.savez(f,**{n:np.asarray(a) for n,a in T.items()}); return T
if __name__=='__main__':
    import time
    for n in sys.argv[1:] or('jaguar','visage','serpent'): t=time.time(); T=pose(n); print(n,len(T['P']),len(T['F']),round(time.time()-t),'s',T['P'].min(0).round(3),T['P'].max(0).round(3))
