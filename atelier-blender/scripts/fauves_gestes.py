# fauves_gestes.py : ce que font les bêtes qui se battent seules chez les Solariens : le chacal dressé (l'éclaireur) et le sphinx (l'hydre des autres).
# Les allures du cheval (allures.py), plus un pas de lion ; une morsure en bond, un coup de patte. Une fonction rend (p, D, ph), comme pour les cavaliers.
import allures as AL, mouvements3 as M3
from mouvements3 import *
if 'pas' not in AL.ALLURES:
    AL.VOL_AV['pas']=[(.20,dict(om=3,bras=2,avbras=12,canon_av=34,paturon_av=30,sabot_av=14)),(.45,dict(om=-2,bras=8,avbras=-16,canon_av=54,paturon_av=30,sabot_av=10)),(.70,dict(om=-6,bras=5,avbras=-28,canon_av=32,paturon_av=14,sabot_av=5)),(.88,dict(om=-8,bras=-2,avbras=-24,canon_av=6,paturon_av=4,sabot_av=1))]
    AL.VOL_AR['pas']=[(.22,dict(cuisse=4,jambe=26,canon_ar=-28,paturon_ar=32,sabot_ar=12)),(.45,dict(cuisse=-12,jambe=36,canon_ar=-38,paturon_ar=28,sabot_ar=10)),(.70,dict(cuisse=-22,jambe=24,canon_ar=-24,paturon_ar=12,sabot_ar=5)),(.88,dict(cuisse=-21,jambe=7,canon_ar=-7,paturon_ar=3,sabot_ar=1))]
    AL.ALLURES['pas']=dict(foulee=1.42,appui=dict(av=.62,ar=.62),phase=dict(ar_l=0.,av_l=.22,ar_r=.50,av_r=.72),milieu=dict(av=.02,ar=.00),vol='pas')
    _tronc=AL.tronc
    def tronc(nom,t):
        if nom!='pas': return _tronc(nom,t)
        w=2*pi*t; return dict(z=-.050+.016*cos(2*w),s=0.,tangage=1.2*sin(2*w+.4),roulis=3.2*sin(w+.3),lacet=2.2*sin(w),rein=0.,bassin=1.6*sin(2*w+1.6),cou=(2+1.6*cos(2*w-.9),1.,0.),cou_l=(-2.2*sin(w),0.,0.),tete=-1.5-1.6*cos(2*w-1.2),queue=(8+3*sin(2*w),4*sin(2*w-.8),4*sin(2*w-1.4),6*sin(2*w-2.)),queue_l=(14*sin(w),16*sin(w-.7),18*sin(w-1.4),20*sin(w-2.1)),crin=0.,oreille=0.)
    AL.tronc=tronc
def _(q): return lambda C,t:({},*C.pose(q(C,t)))
# ---- le chacal
def court(C,t):
    q=AL.pose_allure('galop',t); c=q['cou']; q['cou']=(c[0]+6,c[1]+4,c[2]+2); q['tete']-=8; return q
def guette(C,t):
    """assis sur ses gardes : il écoute, une oreille puis l'autre, la tête tourne d'un coup"""
    s,c=sin(2*pi*t),cos(2*pi*t); g=lisse_(t,.12,.20)*(1-lisse_(t,.48,.56)); d=lisse_(t,.58,.66)*(1-lisse_(t,.90,.98)); return debout(dict(z=-.014+.005*s,tangage=.4*s,roulis=.4*c,cou=(1+1.5*s,1.,-1.),cou_l=(7*(g-d),10*(g-d),9*(g-d)),tete=1+2*s,tete_l=8*(g-d),oreille=(3+26*lisse_(t,.24,.30)*(1-lisse_(t,.36,.44)),3+26*lisse_(t,.70,.76)*(1-lisse_(t,.82,.90))),queue=(10+3*s,2.,-2.,-4.),queue_l=(16*sin(4*pi*t),18*sin(4*pi*t-.6),18*sin(4*pi*t-1.2),16*sin(4*pi*t-1.8)),crin=0.))
_mord=courbe([(0,dict(z=-.014,s=0.,tangage=0.,cou=(2.,1.,0.),tete=0.,oreille=6.,u=0.)),(.24,dict(z=-.20,s=-.12,tangage=2.5,cou=(16.,6.,0.),tete=-14.,oreille=34.,u=0.)),(.42,dict(z=.02,s=.34,tangage=-8.,cou=(24.,12.,6.),tete=-26.,oreille=42.,u=1.)),(.52,dict(z=-.07,s=.40,tangage=1.5,cou=(30.,14.,8.),tete=-4.,oreille=42.,u=.55)),(.64,dict(z=-.09,s=.30,tangage=1.,cou=(22.,10.,4.),tete=2.,oreille=36.,u=0.)),(.84,dict(z=-.04,s=.07,tangage=.5,cou=(8.,4.,0.),tete=0.,oreille=16.,u=0.))])
def mord(C,t):
    q=_mord(t); u=q.pop('u'); w=2*pi*t; k=float(np.exp(-((t-.55)/.07)**2)); q.update(cou_l=(0.,0.,10*sin(9*w)*k),tete_l=12*sin(9*w+.6)*k,queue=(20+8*sin(w-.6),4.,-4.,-6.),queue_l=(8*sin(w),9*sin(w-.5),10*sin(w-1.),11*sin(w-1.5)),crin=0.); a=.34*lisse_(t,.30,.44)*(1-lisse_(t,.68,.90))
    return debout(q,dict(av_l=.05+a,av_r=-.04+a,ar_l=-.12,ar_r=.05),{'av_l':(.10*u,.26*u,26*u,58*u),'av_r':(.02*u,.20*u,30*u,66*u)} if u>.01 else {})
def _ray(C): M3.RAY=C.ray
def touche_f(C,t): q=M3._cheval_touche(t); q['oreille']=10+30*sin(pi*min(1,t*1.4)); return q
def tombe_f(C,t): _ray(C); M3.SQ=C; return M3._cheval_tombe(t)
# ---- le sphinx
def pas(C,t): return AL.pose_allure('pas',t)
def veille(C,t):
    s,c=sin(2*pi*t),cos(2*pi*t); return debout(dict(z=-.020+.006*s,tangage=.4*s,roulis=.4*c,cou=(1+1.2*s,.5,0.),cou_l=(4*sin(2*pi*t+.6),3*sin(2*pi*t+.4),3*sin(2*pi*t)),tete=-1+1.2*sin(2*pi*t-.6),tete_l=4*sin(2*pi*t),oreille=0.,queue=(10.,2.,0.,4*s),queue_l=(16*s,20*sin(2*pi*(t-.10)),24*sin(2*pi*(t-.2)),28*sin(2*pi*(t-.3))),crin=0.))
_griffe=courbe([(0,dict(z=-.020,s=0.,tangage=0.,lacet=0.,cou=(1.,.5,0.),tete=-1.,u=0.,f=0.)),(.26,dict(z=.02,s=-.12,tangage=-10.,lacet=-5.,cou=(5.,3.,2.),tete=6.,u=1.,f=0.)),(.40,dict(z=-.03,s=.12,tangage=-3.,lacet=4.,cou=(8.,4.,2.),tete=0.,u=.75,f=.75)),(.48,dict(z=-.10,s=.20,tangage=4.,lacet=7.,cou=(9.,4.,2.),tete=-5.,u=.10,f=1.)),(.60,dict(z=-.10,s=.19,tangage=4.,lacet=7.,cou=(9.,4.,2.),tete=-5.,u=0.,f=1.)),(.84,dict(z=-.04,s=.05,tangage=.5,lacet=1.,cou=(3.,1.,0.),tete=-1.,u=0.,f=.2))])
def griffe(C,t):
    """il se dresse, la patte droite haute, et l'abat"""
    q=_griffe(t); u,f=q.pop('u'),q.pop('f'); w=2*pi*t; q.update(queue=(18+8*sin(w-.6),4.,-2.,-4.),queue_l=(26*sin(w),30*sin(w-.5),30*sin(w-1.),30*sin(w-1.5)),oreille=0.,crin=0.); return debout(q,dict(av_l=.06,av_r=-.02+.40*f,ar_l=-.12,ar_r=.08),{'av_r':(.12*u,.66*u,20*u,62*u)} if u>.01 else {})
FAUVES={'sol-chacal':dict(fauve='chacal',echelle=.60,cadre=(400,440,200,290),gestes={'marche':dict(n=16,duree=.62,f=_(court),foulee=AL.ALLURES['galop']['foulee']),'repos':dict(n=12,duree=2.6,f=_(guette)),'attaque':dict(n=12,duree=.95,f=_(mord),lacher=.46),'touche':dict(n=5,duree=.4,f=_(touche_f),boucle=False),'mort':dict(n=13,duree=1.2,f=_(tombe_f),boucle=False)}),
 'sol-sphinx':dict(fauve='lion',echelle=1.25,cadre=(860,800,430,500),grande=True,gestes={'marche':dict(n=16,duree=1.3,f=_(pas),foulee=AL.ALLURES['pas']['foulee']),'repos':dict(n=16,duree=3.2,f=_(veille)),'attaque':dict(n=14,duree=1.3,f=_(griffe),lacher=.48),'touche':dict(n=5,duree=.4,f=_(touche_f),boucle=False),'mort':dict(n=13,duree=1.5,f=_(tombe_f),boucle=False)})}
