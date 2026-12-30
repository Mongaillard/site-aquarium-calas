# boreens_corps.py : les bêtes des Nordiques, sculptées comme le loup et le lion (montures_corps.py, fauves_corps.py) : l'ours blanc de guerre, l'élan
# et le renne. Leurs membres sont articulés aux mêmes points que ceux du cheval : ils prennent ses allures, et leurs cavaliers s'y tiennent comme en selle.
#   boreens_corps.py ours|elan|renne      refait le corps (perso/<nom>.npz)
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cheval_corps as CC, montures_corps as MC
from montures_corps import outil_,tete_
OURS={**CC.OS,'cou1':(.46,1.30),'cou2':(.64,1.34),'cou3':(.78,1.39),'nuque':(.90,1.435),'nez':(1.375,1.225),'queue1':(-.88,1.26),'queue2':(-.92,1.20),'queue3':(-.945,1.14),'queue4':(-.955,1.08),'queue5':(-.96,1.02)}
OS=dict(ours=OURS); ECARTS=dict(ours=(.265,.270)); MC.OS.update(OS)
def volume(pas,x=.56,s0=-1.10,s1=1.62,z1=2.10):
    v=CC.Volume(pas); v.x=np.arange(-.03,x,pas); v.s=np.arange(s0,s1,pas); v.z=np.arange(-.05,z1,pas); v.f=np.full((len(v.x),len(v.s),len(v.z)),1.,np.float32); v.SS,v.ZZ=np.meshgrid(v.s,v.z,indexing='ij'); return v
def pied_ours(q,x,s0,talon):
    """la patte d'un ours : large, posée à plat ; cinq doigts ronds, bien séparés, d'où sortent les griffes"""
    q([(talon+.02,.090),((talon+s0-.12)/2,.110),(s0-.16,.098),(s0-.085,.072)],[.076,.112,.090,.058],[.088,.108,.096,.068],[.112,.134,.140,.130],x0=x,k=.045)
    for e,ds in DOIGTS: q([(s0+ds-.115,.078),(s0+ds-.050,.066),(s0+ds+.004,.048),(s0+ds+.030,.034)],[.038,.042,.034,.018],[.050,.058,.044,.028],[.027,.0320,.0300,.020],x0=x+e,k=.0075)
DOIGTS=((-.112,-.064),(-.059,-.028),(.0,-.016),(.059,-.028),(.112,-.064))
BOUCHE=((.640,-.120),(.710,-.134),(.800,-.128),(.900,-.106),(1.020,-.078))      # la ligne des lèvres, du coin au nez
def sculpte_ours(pas=.0098):
    """l'ours blanc : le corps en tonneau, le ventre bas, la bosse des épaules, l'encolure épaisse portée en avant, la tête longue au front plat"""
    v=volume(pas,x=.62); q,m=outil_(v); H=tete_(OURS); XV,XR=ECARTS['ours']
    s=[-.80,-.70,-.56,-.40,-.22,0,.20,.36,.50,.62]; ht=[1.33,1.45,1.535,1.560,1.550,1.545,1.580,1.615,1.600,1.50]; bas=[.74,.66,.60,.585,.575,.565,.565,.58,.64,.78]; mi=[1.04,1.06,1.08,1.09,1.09,1.08,1.08,1.10,1.14,1.16]
    q([(a,b) for a,b in zip(s,mi)],[h-b for h,b in zip(ht,mi)],[b-c for b,c in zip(mi,bas)],[.24,.305,.345,.360,.365,.372,.378,.370,.335,.27],eff=[.1,.14,.18,.20,.20,.22,.26,.30,.28,.2],cap=[.17]+[.22]*9,pui=2.15,k=.03)
    q([(-.72,1.18),(-.60,1.30),(-.44,1.35),(-.28,1.35)],[.12,.15,.14,.10],[.20,.24,.22,.16],[.13,.165,.160,.12],x0=[.120,.150,.160,.155],k=.10)                 # la croupe ronde
    q([(.10,1.13),(.28,1.17),(.44,1.205),(.58,1.260),(.72,1.325),(.84,1.385),(.93,1.420)],[.39,.420,.412,.362,.290,.215,.170],[.38,.42,.44,.43,.395,.330,.26],[.30,.365,.370,.335,.290,.245,.205],eff=[.2,.30,.30,.30,.28,.24,.2],cap=.20,pui=2.15,k=.09)      # l'encolure, une masse
    q([H(t) for t in(-.08,.06,.20,.34,.42,.50,.58,.71,.84,.945)],[.140,.150,.150,.138,.120,.096,.078,.064,.056,.050],[.225,.235,.235,.228,.222,.214,.200,.160,.128,.100],[.212,.224,.226,.202,.172,.130,.106,.094,.089,.080],cap=.045,pui=2.35,k=.034)
    q([H(.06,-.08),H(.20,-.110),H(.34,-.120)],[.090,.090,.060],[.090,.085,.055],[.070,.076,.050],x0=[.140,.138,.112],k=.06)                                      # les joues
    q([H(.350,.106),H(.430,.090),H(.495,.062)],[.024,.022,.014],.024,[.040,.034,.018],x0=[.098,.112,.098],k=.034); m([H(.480,.036)],.0150,.0150,.0180,x0=.138,k=.024)                         # l'arcade, l'orbite
    q([H(.62,.048),H(.90,.030)],.016,.018,[.044,.040],k=.030); q([H(.925,.012),H(1.004,-.004)],[.028,.024],[.044,.036],[.052,.046],cap=.010,pui=2.5,k=.012)   # le chanfrein, l'assise de la truffe
    q([H(.72,-.086),H(.90,-.066)],.028,[.034,.030],.026,x0=[.074,.060],k=.024)                                                                                  # les babines
    q([H(.28,-.170),H(.50,-.162),H(.72,-.134),H(.900,-.102)],[.050,.040,.030,.020],[.052,.040,.030,.022],[.108,.088,.066,.048],cap=.020,pui=2.4,k=.018); m([H(*p) for p in BOUCHE],.0055,.0055,.050,x0=[.104,.096,.086,.064,.0],k=.007)
    # les membres : des colonnes, l'épaule et la cuisse fondues dans le corps
    q([(.42,1.36),(.52,1.20),(.60,1.04),(.58,.90)],[.10,.15,.15,.11],[.16,.24,.22,.15],[.075,.105,.110,.090],x0=[.215,.255,.260,.255],k=.14)
    q([(.45,1.10),(.440,.94),(.440,.76),(.446,.58),(.454,.40),(.462,.24),(.480,.13)],[.215,.212,.198,.176,.156,.144,.138],[.250,.262,.256,.224,.186,.158,.140],[.135,.150,.158,.152,.140,.131,.128],[.130,.140,.144,.138,.130,.124,.122],x0=[.235,.246,.254,XV,XV,XV,XV],k=.08)
    q([(-.54,1.22),(-.54,1.04),(-.56,.88),(-.61,.72),(-.665,.56),(-.690,.40),(-.690,.24),(-.665,.13)],[.20,.258,.270,.242,.200,.168,.152,.140],[.26,.302,.302,.268,.224,.190,.168,.146],[.120,.160,.178,.174,.158,.140,.130,.126],[.12,.148,.160,.156,.144,.132,.124,.120],x0=[.190,.228,.244,.254,XR,XR,XR,XR],k=.08)
    pied_ours(q,XV,.715,.330); pied_ours(q,XR,-.425,-.800)
    q([(-.34,.90),(-.22,.84)],.06,.05,.03,x0=[.26,.24],k=.12); q([(-.90,1.20),(-.945,1.13)],[.045,.034],[.045,.034],[.042,.032],k=.05); return v
def truffe_ours(pas=.0030):
    """la truffe à part, sculptée bien plus fin que le corps : les narines en virgule, le sillon, le dessus plat et grenu"""
    v=CC.Volume(pas); H=tete_(OURS); v.x=np.arange(-.009,.105,pas); v.s=np.arange(1.27,1.46,pas); v.z=np.arange(1.10,1.34,pas); v.f=np.full((len(v.x),len(v.s),len(v.z)),1.,np.float32); v.SS,v.ZZ=np.meshgrid(v.s,v.z,indexing='ij'); q,m=outil_(v)
    q([H(.930,.012),H(.985,.008),H(1.016,.002)],[.034,.036,.030],[.040,.044,.036],[.058,.060,.050],cap=.012,pui=2.5,k=.010); q([H(.998,-.034),H(.988,-.064)],[.018,.012],[.016,.010],[.026,.012],cap=.008,k=.018)
    q([H(1.022,-.010),H(1.012,-.022)],[.018,.014],[.014,.012],[.011,.010],x0=[.045,.052],k=.010)                      # l'aile de la narine
    m([H(1.046,-.002),H(1.028,.000),H(1.000,.000)],.0105,.0125,.0105,x0=[.0250,.0275,.0300],k=.004); m([H(1.034,-.006),H(1.012,-.012),H(.985,-.016)],.0040,.0042,.0050,x0=[.0390,.0520,.0620],k=.003)
    m([H(1.052,.012),H(1.050,-.030),H(1.030,-.090)],.0040,.0040,.0022,k=.005); return CC.maille(v)
def ouvre_(P,phi=31.,c=(.330,-.120)):
    """un point de la mâchoire, abaissée d'un angle phi autour de sa charnière"""
    H=tete_(OURS); o=np.array(H(*c)); a=np.radians(phi); p=np.array(H(*P))-o; return tuple(o+np.array([p[0]*np.cos(a)+p[1]*np.sin(a),-p[0]*np.sin(a)+p[1]*np.cos(a)]))
def gueule_ours(pas=.0060):
    """la dépouille : la même tête, la gueule grande ouverte ; le cou s'arrête où commence la peau jetée sur l'épaule. Rend (champ, champ du creux)"""
    v=CC.Volume(pas); H=tete_(OURS); v.x=np.arange(-.03,.36,pas); v.s=np.arange(.70,1.47,pas); v.z=np.arange(.86,1.76,pas); v.f=np.full((len(v.x),len(v.s),len(v.z)),1.,np.float32); v.SS,v.ZZ=np.meshgrid(v.s,v.z,indexing='ij'); q,m=outil_(v); J=ouvre_
    q([(.58,1.260),(.72,1.325),(.84,1.385),(.93,1.420)],[.30,.270,.210,.170],[.30,.300,.270,.23],[.270,.255,.232,.205],cap=.20,pui=2.15,k=.05)
    q([H(t) for t in(-.08,.06,.20,.34,.42,.50,.58,.71,.84,.945)],[.140,.150,.150,.138,.120,.096,.078,.064,.056,.050],[.220,.225,.215,.170,.134,.108,.096,.086,.080,.066],[.212,.224,.226,.202,.172,.130,.106,.094,.089,.078],cap=.045,pui=2.35,k=.034)
    q([H(.06,-.08),H(.20,-.105),H(.32,-.105)],[.090,.090,.060],[.085,.080,.050],[.070,.076,.050],x0=[.140,.138,.112],k=.06)
    q([H(.350,.110),H(.430,.094),H(.495,.064)],[.026,.024,.014],.024,[.040,.034,.018],x0=[.098,.112,.098],k=.030); m([H(.480,.036)],.0150,.0150,.0180,x0=.138,k=.024)
    q([H(.62,.048),H(.90,.030)],.016,.018,[.044,.040],k=.030); q([H(.925,.012),H(1.004,-.004)],[.028,.024],[.044,.036],[.052,.046],cap=.010,pui=2.5,k=.012)
    for i in range(4): q([H(.60+.055*i,.034-.004*i),H(.585+.055*i,-.030)],.0085,.0085,.0100,x0=[.074,.096-.004*i],k=.010)       # le museau se plisse
    q([H(.40,-.095),H(.56,-.082),H(.74,-.068),H(.92,-.056)],[.030,.030,.032,.030],[.022,.026,.034,.030],[.024,.024,.025,.025],x0=[.118,.098,.080,.064],k=.022)                                       # la babine du haut, retroussée
    q([J((.24,-.170)),J((.44,-.172)),J((.68,-.148)),J((.90,-.118))],[.056,.046,.040,.036],[.062,.056,.050,.044],[.108,.096,.082,.068],cap=.022,pui=2.6,k=.022)                                   # la mâchoire du bas
    q([J((.46,-.142)),J((.66,-.126)),J((.84,-.100))],.014,.020,[.016,.016,.014],x0=[.082,.066,.046],k=.014)
    w=CC.Volume(pas); w.x,w.s,w.z,w.SS,w.ZZ=v.x,v.s,v.z,v.SS,v.ZZ; w.f=np.full(v.f.shape,1.,np.float32); c,_=outil_(w)       # le creux : le palais, le plancher, le gosier, la commissure
    c([H(.26,-.130),H(.42,-.118),H(.62,-.098),H(.82,-.080),H(.955,-.070)],[.030,.034,.030,.026,.018],[.050,.060,.060,.050,.030],[.070,.080,.070,.060,.044],cap=.012,pui=2.5,k=.010)
    c([J((.30,-.120)),J((.50,-.112)),J((.70,-.096)),J((.88,-.078))],[.055,.055,.050,.040],[.026,.028,.024,.016],[.064,.066,.056,.040],cap=.010,pui=2.5,k=.010)
    I=lambda r:J((.330+r/.519,-.116),15.5); c([I(.03),I(.10),I(.20),I(.34)],[.010,.022,.046,.080],[.010,.022,.046,.080],[.120,.130,.140,.150],cap=.02,k=.008)
    k=.006; f,g=v.f,-w.f; h=np.maximum(k-np.abs(f-g),0)/k; v.f=np.maximum(f,g)+h*h*k*.25; return v,w
def ecrit_gueule():
    """la dépouille, avec pour chaque sommet la distance au creux de la gueule (la chair commence là)"""
    from scipy.interpolate import RegularGridInterpolator as RG
    CC.RELIEFS=[]; v,w=gueule_ours(); P,F=CC.maille(v); g=RG((w.x,w.s,w.z),w.f,bounds_error=False,fill_value=1.)(np.stack([np.abs(P[:,0]),-P[:,1],P[:,2]],1)); return P,F,g
RELIEFS=dict(ours=[])
def corps(nom): CC.RELIEFS=RELIEFS[nom]; pas=float(os.environ.get('PAS_CORPS','0')); f=dict(ours=sculpte_ours)[nom]; return CC.maille(f(pas) if pas else f())
if __name__=='__main__':
    import time
    for nom in sys.argv[1:] or OS:
        t=time.time()
        if nom=='gueule': P,F,g=ecrit_gueule(); os.makedirs(f'{CC.S}/perso',exist_ok=True); np.savez_compressed(f'{CC.S}/perso/gueule.npz',P=P.astype('f4'),F=F.astype('i4'),g=g.astype('f4')); print(nom,len(P),len(F),round(time.time()-t,1),'s',flush=True); continue
        P,F=corps(nom); os.makedirs(f'{CC.S}/perso',exist_ok=True); np.savez_compressed(f'{CC.S}/perso/{nom}.npz',P=P.astype('f4'),F=F.astype('i4')); print(nom,len(P),'sommets',len(F),'facettes',P.min(0).round(2),P.max(0).round(2),round(time.time()-t,1),'s',flush=True)
