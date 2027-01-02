# jungle_gestes.py : les gestes propres aux Océlans : la sarbacane, portée droite au repos, amenée aux lèvres à deux mains, soufflée d'un coup.
from mouvements5 import *; from mouvements5 import _P0,_suite,_pav,_pavois_tombe,_G; from mouvements import *; from mouvements2 import _lance_tombee
LONG_S=1.46      # de l'embouchure (z=0) à la bouche du tube
LEVRES=(.0,-.112,-.034)      # les lèvres, vues de l'articulation de la tête (à l'échelle d'une tête de .172)
def sarbacane(C,p,dard=0):
    """vise : où va le tube ; bec 1 : l'embouchure aux lèvres, 0 : le tube est tenu par G, le point que serre la main droite ; rec_r, rec_l : les mains le long du tube, comptées de l'embouchure ; tient_x 1 sur le tube, 0 à sa place libre (w, f, n) ; dard 1 : une fléchette entre les doigts de la main droite"""
    p=dict(p); d=dir_(*p.pop('vise')); kb=p.pop('bec'); G=np.array(p.pop('G'),float); rr,rl=p.pop('rec_r'),p.pop('rec_l'); o=G-d*rr
    if kb>0:
        D,ph=C.pose({k:p[k] for k in('bassin','bassin_r','dos','regard') if k in p}); P=C.place(D,ph); k=np.linalg.norm(C.B['head'][1]-C.B['head'][0])/.172; b=P['head']+euler(p['regard'])@(Vv(*LEVRES)*k); o=o*(1-kb)+b*kb
    for c,s in(('r',rr),('l',rl)):
        g=o+d*s; ax=-d; k=p.pop('tient_'+c); w,f,n=(np.array(p.pop(q+c),float) for q in('w','f','n')); fer=p.pop('ferme_'+c); f,n=nz(f),nz(n)
        if k>.999: p['main_'+c]=('tient',tuple(g),tuple(ax)); continue
        if k<.001 and 'main_'+c in p: continue      # la main tient déjà les rênes
        R,w1=C.saisie(c,g,ax,nz(g-w+Vv(0,-.05,0)),.017,14); m=C.main[c]; w=w*(1-k)+w1*k; f=nz(f*(1-k)+R@m['f']*k); n=nz(n*(1-k)+R@m['n']*k); fer=fer*(1-k)+58*k; p['main_'+c]=('va',w,f,n,(fer,fer*1.2,fer*.8))
    x=Vv(0,0,1) if abs(d[2])<.7 else Vv(0,-1,0); x=nz(x-d*(x@d)); p['rayon'],p['biais']=.017,14; p['outil']=(tuple(o),tuple(d)); q={'lance':(o,x,np.cross(d,x),d)}; r=C.pose(p)
    if dard: P=C.place(*r); H=r[0]['hand_r']; m=C.main['r']; g=P['hand_r']+H@(m['f']*m['L']*1.06+m['n']*.026); u=nz(H@m['f']); q['dard']=(g-u*.02,nz(np.cross(u,Vv(.1,1,.2))),nz(np.cross(u,np.cross(u,Vv(.1,1,.2)))),u)
    p['pose_outils']=q; p['montre']=tuple(q); return (p,*r)
_S0=dict(wr=(-.33,-.05,1.00),fr=(.18,-.42,-.95),nr=(1,.1,0),wl=(.285,-.045,.985),fl=(-.10,-.30,-.95),nl=(-1,.1,0),bassin=(0,0,-.012),bassin_r=(0,0,-8),dos=(1,0,-3),regard=(4,0,4),pied_l=(.040,-.06,0,8,0),pied_r=(-.035,.06,0,-18,0),G=(-.315,-.235,1.105),vise=(-86,-20),bec=0.,rec_r=.720,rec_l=.420,tient_r=1.,tient_l=0.,ferme_r=30.,ferme_l=26.,coude_r=(-.55,.35,-.75),coude_l=(.55,.30,-.75),epaule=.12)
SOUFFLE=[(0,{}),
 (.10,dict(bassin=(0,.01,-.03),bassin_r=(2,0,-16),dos=(6,0,-2),regard=(17,0,10),pied_l=(.03,-.12,0,4,0),pied_r=(-.04,.11,0,-34,0),G=(-.105,-.360,1.110),vise=(-34,14),rec_r=.300,rec_l=.430,tient_l=1.,coude_l=(.60,.15,-.75))),
 (.19,dict(tient_r=0.,rec_r=.30,wr=(.020,-.255,1.020),fr=(.72,-.10,-.68),nr=(.1,.95,-.2),ferme_r=48.,regard=(26,0,18),dos=(9,0,4),coude_r=(-.70,-.30,-.60))),
 (.25,dict(wr=(.045,-.235,.985),ferme_r=58.)),
 (.36,dict(wr=(-.170,-.300,1.235),fr=(.78,-.34,.30),nr=(-.25,.10,-.95),regard=(16,0,8),dos=(4,0,-2),vise=(-22,10),G=(-.085,-.340,1.185),coude_r=(-.80,.20,-.55))),
 (.43,dict(wr=(-.120,-.290,1.250),tient_r=.55,rec_r=.10,vise=(-14,8))),
 (.50,dict(bassin=(0,-.005,-.045),bassin_r=(1,0,-20),dos=(2,0,-6),regard=(2,0,2),pied_l=(.02,-.20,0,-2,0),pied_r=(-.05,.17,0,-46,0),vise=(3,2),bec=1.,tient_r=1.,rec_r=.085,rec_l=.265,coude_r=(-.72,.05,-.68),coude_l=(.72,-.05,-.68),epaule=.18)),
 (.60,dict(bassin=(0,.025,-.045),bassin_r=(-2,0,-20),dos=(-6,0,-6),regard=(-2,0,1),vise=(5,1))),
 (.655,dict(bassin=(0,-.035,-.055),bassin_r=(6,0,-18),dos=(9,0,-5),regard=(4,0,1),vise=(2,1))),
 (.74,dict(bassin=(0,-.020,-.050),bassin_r=(3,0,-18),dos=(5,0,-5),regard=(1,0,1),vise=(2.5,1))),
 (.88,dict(bec=0.,vise=(-46,4),G=(-.255,-.330,1.170),rec_r=.45,tient_l=.15,bassin=(0,0,-.03),bassin_r=(1,0,-12),dos=(3,0,-3),regard=(5,0,4),pied_l=(.035,-.11,0,4,0),pied_r=(-.04,.10,0,-28,0),coude_r=(-.60,.25,-.75)))]
_souf=courbe([(a,{**_S0,**p}) if a==0 else (a,p) for a,p in SOUFFLE])
def souffler(C,t): p=_souf(t); [p.__setitem__(k,float(np.clip(p[k],0,1))) for k in('bec','tient_r','tient_l')]; return sarbacane(C,p,int(.235<t<.45))
def garde_sarb(C,t):
    s=sin(2*pi*t); c=cos(2*pi*t); return sarbacane(C,{**_S0,'bassin':(.012*sin(2*pi*t+.6),0,-.012-.004*s),'bassin_r':(0,1.*s,-8),'dos':(1+1.5*s,-1.*s,-3),'regard':(4+c,2*s,4+6*sin(2*pi*t+1)),'G':(-.315,-.235,1.105+.004*s),'wl':(.285,-.045+.008*c,.985+.004*s)})
def marche_sarb(C,t):
    """elle court le tube à la main, l'embouchure devant, la bouche du tube qui traîne derrière"""
    p=marche(C,t,1.30,.68); c=cos(2*pi*t); s2=sin(4*pi*t); z=p['bassin'][2]; p.pop('main_r',None); g=Vv(-.335,-.070+.075*c,.965+z+.010*s2); m=p.pop('main_l',('pend',8,14,12)); q={**_S0,**p,'G':g,'vise':(-15+3*c,176),'rec_r':.62,'coude_r':(-.55,.65,-.55),'epaule':.14}
    r=sarbacane(C,q); u=r[0]; u['main_l']=m; X_={a:u.pop(a) for a in('pose_outils','montre')}; u.pop('coude_l',None); w=C.pose(u); u.update(X_); return (u,*w)
def touche_sarb(C,t,f=courbe([(0,_S0),(.28,dict(bassin=(.02,.09,-.08),bassin_r=(-8,4,4),dos=(-14,5,8),regard=(-9,7,20),G=(-.370,-.140,1.080),vise=(-66,-70),wl=(.34,-.24,1.14),fl=(-.2,-.75,.45),nl=(-.7,.2,-.3))),(.6,dict(bassin=(.01,.04,-.06),bassin_r=(5,1,-6),dos=(11,2,0),regard=(13,2,8),G=(-.330,-.215,1.065),vise=(-80,-30),wl=(.30,-.10,1.0),fl=(-.10,-.35,-.9),nl=(-1,.1,0))),(1,_S0)],False)): return sarbacane(C,f(t))
def _sarb_tombe(C,t,D,ph,g,h,n,prise):
    """lâchée, elle bascule autour de la bouche du tube, posée à terre"""
    p,D,ph=_lance_tombee(C,t,D,ph,g,h,n,prise); o,d=(np.array(v,float) for v in p.pop('outil')); d=nz(d); o=o+d*LONG_S; d=-d; x=nz(np.cross(d,Vv(0,.3,1))); p['outil']=(tuple(o),tuple(d)); p['pose_outils']={'lance':(o,x,np.cross(d,x),d)}; p['montre']=('lance',); return p,D,ph
GESTES_SARB={'marche':dict(n=16,duree=.95,f=marche_sarb,foulee=1.30),'repos':dict(n=12,duree=2.6,f=garde_sarb),'attaque':dict(n=20,duree=1.50,f=souffler,lacher=.96),'touche':dict(n=5,duree=.4,f=touche_sarb,boucle=False),'mort':dict(n=13,duree=1.2,f=mourir_long(_sarb_tombe,'r',0.,.8),boucle=False)}
# ---- le lanceur de javelots : trois javelots dans la main gauche, le propulseur dans la droite ; le javelot, calé contre le crochet, part quand le bois passe à la verticale
from boreens_gestes import _plein,_G0 as _GJ,_J as _JJ
from mouvements import _cles,deplie,marche,mourir
from gestes import courbe,manche as _manche_g
CROCHET_L,PIED_L=.455,.640      # du poing au crochet ; de la main au pied du javelot (jungle_javelots.py)
def _dir(e,a): e,a=radians(e),radians(a); return Vv(cos(e)*sin(a),-cos(e)*cos(a),sin(e))
def _l(C,p,charge=False):
    p=_manche_g(p); p.setdefault('prise_r',0.); p['rayon']=.0185; h=nz(np.array(p['outil'][1],float)); t=np.cross(Vv(1,0,0),h); p.setdefault('tranchant',tuple(nz(t) if np.linalg.norm(t)>.05 else Vv(0,-1,0))); p['montre']=('epee','bouclier')+(('trait',) if charge else ()); v=p.pop('vise_t',(6,0)); r=C.pose(p)
    if charge: d=_dir(*v); x=nz(np.array(p['tranchant'],float)); b=np.array(p['outil'][0],float)+h*CROCHET_L+x*.020; y=nz(np.cross(d,x)); p['pose_outils']={'trait':(b+d*PIED_L,nz(np.cross(y,d)),y,d)}
    return (p,*r)
_B0=((.235,-.330,1.090),(.05,-1,.02),(.05,-.10,1))      # la botte de javelots : la main, le devant, l'axe
def garde_lan(C,t):
    s=sin(2*pi*t); c=cos(2*pi*t); return _l(C,dict(_GJ,bassin=(.010*sin(2*pi*t+.6),.01,-.04-.006*s),bassin_r=(3,.6*s,-12),dos=(4+1.8*s,0,-4),regard=(4+c,0,4+6*sin(2*pi*t+1)),outil_p=(-.345,-.255,1.075+.010*s),outil_a=(98-1.2*c,-194),ecu=((.235,-.330,1.090+.010*s),_B0[1],_B0[2])))
def marche_lan(C,t):
    p=marche(C,t,1.28,.60); c=cos(2*pi*t); s2=sin(4*pi*t); z=p['bassin'][2]; p.update(outil_p=(-.315,-.13+.095*c,.985+z+.008*s2),outil_a=(118+8*c,-186),ecu=((.292,-.250-.040*c,1.055+z+.008*s2),(.20,-1,.02),(.02,-.26-.02*c,.96)),epaule=.12); return _l(C,p)
LAN=[(0,dict(bassin=(0,.01,-.05),bassin_r=(3,0,-12),dos=(4,0,-4),outil_p=(-.345,-.255,1.075),outil_a=(98,-194),vise_t=(4,34),ecu=_B0)),
 (.12,dict(bassin=(.01,.02,-.06),bassin_r=(4,0,8),dos=(9,0,14),outil_p=(-.060,-.440,1.230),outil_a=(34,-128),vise_t=(4,34),ecu=((.200,-.350,1.080),(-.05,-1,.02),(.04,-.06,1)))),
 (.27,dict(bassin=(-.03,.10,-.07),bassin_r=(-6,0,-34),dos=(-11,0,-30),outil_p=(-.375,.170,1.560),outil_a=(10,-176),vise_t=(8,1),ecu=((.140,-.500,1.240),(-.10,-1,.10),(.06,-.12,1)))),
 (.36,dict(bassin=(.0,-.03,-.09),bassin_r=(5,0,-10),dos=(3,0,-6),outil_p=(-.300,-.170,1.690),outil_a=(26,-178),vise_t=(6,0),ecu=((.235,-.340,1.130),(.30,-1,.10),(.04,-.10,1)))),
 (.43,dict(bassin=(.02,-.10,-.11),bassin_r=(11,0,12),dos=(17,0,16),outil_p=(-.170,-.520,1.600),outil_a=(94,-178),vise_t=(3,0),ecu=((.300,-.170,1.060),(.70,-1,.10),(.0,-.14,1)))),
 (.56,dict(bassin=(.03,-.13,-.13),bassin_r=(14,0,16),dos=(26,0,24),outil_p=(.030,-.560,1.000),outil_a=(196,-190),vise_t=(3,0),ecu=((.325,-.110,1.030),(.75,-1,.10),(.0,-.16,1)))),
 (.77,dict(bassin=(.01,-.02,-.08),bassin_r=(5,0,-4),dos=(8,0,-4),outil_p=(-.270,-.300,1.020),outil_a=(138,-192),vise_t=(4,34),ecu=((.265,-.270,1.070),(.35,-1,.06),(.03,-.12,1))))]
def lancer_l(C,t,f=courbe(_cles([(a,{**_JJ,**p}) for a,p in _plein(LAN)]))): return _l(C,deplie(f(t)),.115<=t<.42)
_TL=[(0,{**_GJ,**LAN[0][1]}),(.28,dict(bassin=(.02,.10,-.10),bassin_r=(-9,3,-6),dos=(-16,5,-2),regard=(-10,6,18),outil_p=(-.41,-.08,1.04),outil_a=(108,-200),vise_t=(4,34),ecu=((.255,-.200,1.220),(.25,-1,.20),(.10,.05,1)))),(.6,dict(bassin=(.01,.06,-.09),bassin_r=(5,1,-12),dos=(12,2,-4),regard=(14,2,8),outil_p=(-.335,-.220,1.010),outil_a=(102,-196),vise_t=(4,34),ecu=((.215,-.330,1.080),(.10,-1,.02),(.05,-.08,1)))),(1,{**_GJ,**LAN[0][1]})]
def touche_lan(C,t,f=courbe(_cles(_TL),False)): return _l(C,deplie(f(t)))
GESTES_LAN={'marche':dict(n=16,duree=1.0,f=marche_lan,foulee=1.28),'repos':dict(n=12,duree=2.4,f=garde_lan),'attaque':dict(n=16,duree=1.35,f=lancer_l,lacher=.54),'touche':dict(n=5,duree=.4,f=touche_lan,boucle=False),'mort':dict(n=13,duree=1.2,f=mourir(('epee','bouclier')),boucle=False)}
# ---- le porte-pavois : comme les autres derrière son mur ; à l'attaque il écarte le pavois, lève la hache par-dessus l'épaule et l'abat
_PV={**_P0,'pied_l':(.03,-.26,0,8,0),'pied_r':(-.06,.22,0,-38,8),'tranchant':(.15,-.62,-.62)}
_HV=[(0,{**_PV,'regard':(6,0,0),'outil_p':(-.355,-.225,1.045),'outil_a':(62,-16)}),
 (.26,dict(bassin=(-.015,.07,-.085),bassin_r=(-2,0,-26),dos=(-7,0,-20),regard=(8,0,14),outil_p=(-.365,.060,1.475),outil_a=(118,-14),tranchant=(.10,-.95,.30),ecu=((.13,-.42,.955),(.06,-1,.05),(0,.05,1)))),
 (.38,dict(bassin=(.005,-.04,-.105),bassin_r=(9,0,-6),dos=(13,0,-2),regard=(6,0,2),outil_p=(-.300,-.340,1.455),outil_a=(66,2),tranchant=(.06,-.80,-.60),ecu=((.21,-.40,.955),(.36,-1,.05),(0,.05,1)))),
 (.46,dict(bassin=(.02,-.10,-.125),bassin_r=(13,0,6),dos=(23,0,14),regard=(4,0,-8),outil_p=(-.165,-.570,1.075),outil_a=(-8,6),tranchant=(.05,-.12,-1),ecu=((.27,-.34,.95),(.60,-1,.05),(0,.05,1)))),
 (.56,dict(bassin=(.02,-.105,-.13),dos=(25,0,15),outil_p=(-.150,-.565,.990),outil_a=(-22,8),tranchant=(.05,-.35,-.94))),
 (.80,dict(bassin=(.01,-.02,-.10),bassin_r=(7,0,-10),dos=(11,0,2),regard=(5,0,-2),outil_p=(-.300,-.350,1.030),outil_a=(40,-8),tranchant=(.15,-.62,-.62),ecu=((.18,-.39,.91),(.24,-1,.05),(0,.05,1))))]
_HV.append((1,dict(_HV[0][1])))
def hache_pavois(C,t,f=courbe(_suite(_HV),False)): return _pav(C,deplie(f(t)))
GESTES_PVJ=_G(dict(f=marche_pavois,foulee=1.16),garde_pavois,dict(n=14,duree=1.05,f=hache_pavois,lacher=.46,garde=True),touche_pavois,_pavois_tombe())
# ---- la sarbacane en selle : dressée contre la cuisse en marche, amenée aux lèvres par-dessus l'encolure
import mouvements3 as M3
_SC=dict(wr=(-.33,-.05,1.00),fr=(.18,-.42,-.95),nr=(1,.1,0),wl=(.12,-.33,1.06),fl=(-.10,-.80,-.55),nl=(-.8,.1,-.5),bassin_r=(2,0,0),dos=(3,0,-3),regard=(4,0,2),G=(-.300,-.270,1.140),vise=(80,-14),bec=0.,rec_r=.300,rec_l=.420,tient_r=1.,tient_l=0.,ferme_r=30.,ferme_l=40.,coude_r=(-.60,.45,-.65),coude_l=(.62,.35,-.75),epaule=.12)
SOUFFLE_C=[(0,{}),
 (.11,dict(dos=(5,0,-6),regard=(16,0,8),G=(-.090,-.360,1.200),vise=(12,20),rec_l=.440,tient_l=1.,coude_l=(.60,.15,-.75))),
 (.19,dict(tient_r=0.,wr=(-.060,-.255,1.060),fr=(.62,-.10,-.76),nr=(.1,.95,-.2),ferme_r=48.,regard=(24,0,14),dos=(8,0,2),coude_r=(-.75,.10,-.60))),
 (.25,dict(wr=(-.040,-.240,1.020),ferme_r=58.)),
 (.36,dict(wr=(-.170,-.300,1.260),fr=(.78,-.34,.30),nr=(-.25,.10,-.95),regard=(14,0,8),dos=(3,0,-3),vise=(6,12),G=(-.085,-.350,1.235),coude_r=(-.80,.20,-.55))),
 (.43,dict(wr=(-.120,-.290,1.290),tient_r=.55,rec_r=.10,vise=(2,8))),
 (.50,dict(dos=(1,0,-10),regard=(2,0,2),vise=(-1,2),bec=1.,tient_r=1.,rec_r=.085,rec_l=.265,coude_r=(-.72,.05,-.68),coude_l=(.72,-.05,-.68),epaule=.18)),
 (.60,dict(dos=(-6,0,-10),regard=(-3,0,1),vise=(2,1))),
 (.655,dict(dos=(9,0,-9),regard=(4,0,1),vise=(-2,1))),
 (.74,dict(dos=(5,0,-9),regard=(1,0,1),vise=(-1,1))),
 (.88,dict(bec=0.,vise=(52,-4),G=(-.235,-.330,1.185),rec_r=.300,tient_l=0.,wl=(.12,-.33,1.06),dos=(3,0,-4),regard=(5,0,4)))]
_soufc=courbe([(a,{**_SC,**p}) if a==0 else (a,p) for a,p in SOUFFLE_C])
def souffler_selle(C,t):
    e=_soufc(t); [e.__setitem__(k,float(np.clip(e[k],0,1))) for k in('bec','tient_r','tient_l')]; w=2*pi*t; q=M3.debout(dict(z=-.016-.010*sin(w),tangage=.6*sin(w),cou=(12+3*sin(w-.4),8+2*sin(w-.6),3.),cou_l=(-3.,-3.,-3.),tete=-4.,oreille=16.+14*lisse_(t,.3,.5)*(1-lisse_(t,.75,.95)),queue=(10+5*sin(w),0,-3,-3),queue_l=(9*sin(w),12*sin(w-.5),15*sin(w-1.),17*sin(w-1.5)),crin=0.),dict(av_l=.05,av_r=-.04,ar_l=-.09,ar_r=.06))
    return M3.porte(C,q,lambda p:sarbacane(C,{**p,**e},int(.235<t<.45)),leve=.04*lisse_(t,.05,.45)*(1-lisse_(t,.74,.98)),renes=False)
def repos_sarb_c(C,t):
    s=sin(2*pi*t); c=cos(2*pi*t); return M3.porte(C,M3.souffle(t),lambda p:sarbacane(C,{**{k:v for k,v in _SC.items() if k not in('wl','fl','nl','coude_l')},'wl':_SC['wl'],'fl':_SC['fl'],'nl':_SC['nl'],**p,'dos':(2+1.5*s,.5*c,-4),'regard':(3,0,14*sin(2*pi*t+.8)),'G':(-.300,-.270,1.140+.004*s),'vise':(80+.8*s,-14)}),main_l=M3.RENE(),coude_l=(.62,.35,-.75))
def trot_sarb(C,t):
    w=2*pi*t; e=max(0,sin(w+.35))**1.3
    return M3.trot_(C,t,lambda p:sarbacane(C,{**{k:v for k,v in _SC.items() if k not in('bassin_r','dos','regard')},**p,'G':(-.300,-.270+.010*cos(2*w),1.140+.012*sin(2*w)-.02*e),'vise':(77+3*sin(2*w-.5),-14)}))
def _sarb_c_touche(C,p,t): k=float(np.exp(-((t-.32)/.2)**2)); return sarbacane(C,{**{a:b for a,b in _SC.items() if a not in('bassin_r','dos','regard')},**p,'G':(-.300-.07*k,-.270+.10*k,1.140+.03*k),'vise':(80-20*k,-14-40*k)})
def _sarb_c_tombee(C,t,D,ph,g,h,n,prise):
    k=lisse_(t,.40,.66); d=nz(h*(1-k)+Vv(-.42,-.90,.012)*k); o=(g-h*prise)*(1-k)+Vv(-.45,.55,.030)*k; o[2]=max(o[2],.03-min(0,d[2]*1.46)); x=nz(np.cross(d,Vv(.3,.2,1) if abs(d[2])<.9 else Vv(0,1,0))); return dict(montre=('lance',),pose_outils={'lance':(o,x,np.cross(d,x),d)}),D,ph
GESTES_SARB_C={'marche':dict(n=16,duree=.80,f=trot_sarb,foulee=M3.ft*M3.ECHELLE),'repos':dict(n=12,duree=2.6,f=repos_sarb_c),'attaque':dict(n=16,duree=1.25,f=souffler_selle,lacher=.655),'touche':dict(n=5,duree=.4,f=M3.touche_cheval(_sarb_c_touche),boucle=False),'mort':dict(n=13,duree=1.35,f=M3.mourir_cheval(_sarb_c_tombee,'r',.30),boucle=False)}

# ---- le gardien de pierre : les poings nus ; il marche en roulant des épaules, lève les deux poings joints et les abat
_POING=(60,74,50)
def _gd(C,p): p.setdefault('doigts_l',_POING); p.setdefault('doigts_r',_POING); p['montre']=(); return (p,*C.pose(p))
def garde_gd(C,t):
    s=sin(2*pi*t); c=cos(2*pi*t); return _gd(C,dict(bassin=(.012*sin(2*pi*t+.6),.01,-.050-.008*s),bassin_r=(5,.8*s,-6),dos=(8+2.2*s,-.6*s,-3),regard=(-6+1.5*c,0,7*sin(2*pi*t+1)),pied_l=(.045,-.09,0,14,0),pied_r=(-.050,.09,0,-24,0),main_l=('pend',17+1.5*s,8,24+3*s),main_r=('pend',17-1.5*s,4,26+3*s),epaule=0))
def marche_gd(C,t):
    p=marche(C,t,1.10,.62); c=cos(2*pi*t); s=sin(2*pi*t); s2=sin(4*pi*t); z=p['bassin'][2]-.035; p['bassin']=(p['bassin'][0]*1.6,0,z); p['bassin_r']=(6,p['bassin_r'][1]*1.7,p['bassin_r'][2]); p['dos']=(11+1.5*s2,p['dos'][1]+3.5*s,p['dos'][2]*1.4); p['regard']=(-7,0,p['regard'][2]); p.update(main_l=('pend',18,4+19*c,28+9*c),main_r=('pend',18,4-19*c,28-9*c),epaule=0); return _gd(C,p)
_G1=dict(bassin=(0,.01,-.055),bassin_r=(5,0,-6),dos=(9,0,-3),regard=(-6,0,2),pied_l=(.05,-.15,0,12,0),pied_r=(-.06,.13,0,-26,0),wl=(.500,-.150,.800),wr=(-.500,-.110,.800),fl=(.05,-.35,-.94),fr=(-.05,-.30,-.94),nl=(-1,.1,0),nr=(1,.1,0),coude_l=(.70,.45,-.55),coude_r=(-.70,.45,-.55),epaule=.10)
SMASH=[(0,{}),
 (.14,dict(bassin=(0,.03,-.10),bassin_r=(10,0,-4),dos=(16,0,-2),wl=(.420,-.420,.880),wr=(-.420,-.400,.880),fl=(-.25,-.80,-.55),fr=(.25,-.80,-.55))),
 (.34,dict(bassin=(0,.09,-.035),bassin_r=(-7,0,-2),dos=(-15,0,0),regard=(6,0,0),wl=(.150,-.330,1.740),wr=(-.150,-.330,1.740),fl=(-.28,.10,1),fr=(.28,.10,1),epaule=.55,coude_l=(1,-.15,.10),coude_r=(-1,-.15,.10))),
 (.44,dict(bassin=(0,.07,-.030),bassin_r=(-9,0,0),dos=(-18,0,0),regard=(8,0,0),wl=(.140,-.250,1.790),wr=(-.140,-.250,1.790),fl=(-.28,.45,1),fr=(.28,.45,1))),
 (.53,dict(bassin=(0,-.13,-.150),bassin_r=(17,0,0),dos=(35,0,0),regard=(-16,0,0),wl=(.125,-.790,.560),wr=(-.125,-.790,.560),fl=(-.20,-.50,-.85),fr=(.20,-.50,-.85),coude_l=(1,.2,-.1),coude_r=(-1,.2,-.1))),
 (.63,dict(bassin=(0,-.14,-.165),bassin_r=(18,0,0),dos=(37,0,0),wl=(.125,-.785,.520),wr=(-.125,-.785,.520))),
 (.82,dict(bassin=(0,-.03,-.110),bassin_r=(11,0,-3),dos=(22,0,-1),regard=(-10,0,0),wl=(.400,-.440,.760),wr=(-.400,-.420,.760),fl=(-.05,-.70,-.70),fr=(.05,-.70,-.70),epaule=.25))]
def _va(p):
    for c in 'lr': p['main_'+c]=('va',p.pop('w'+c),p.pop('f'+c),p.pop('n'+c),_POING)
    return p
def smash(C,t,f=courbe([(a,{**_G1,**p}) if a==0 else (a,p) for a,p in SMASH])): return _gd(C,_va(f(t)))
def touche_gd(C,t,f=courbe([(0,_G1),(.30,dict(bassin=(.02,.07,-.07),bassin_r=(-4,2,4),dos=(-6,4,8),regard=(-8,5,14),wl=(.540,-.230,.880),wr=(-.530,-.060,.840))),(.6,dict(bassin=(.01,.03,-.08),bassin_r=(8,1,-4),dos=(15,1,0),regard=(2,2,6))),(1,_G1)],False)): return _gd(C,_va(f(t)))
def mort_gd(C,t,f=mourir(())):
    """la chute d'un homme, mais d'un corps deux fois plus épais : il repose sur sa pierre (et non dedans), le menton rentré pour que la coiffe ne s'enterre pas, les poings posés sur l'herbe"""
    p,D,ph=f(C,t); D=dict(D); L=lambda a,b:(lambda u:u*u*(3-2*u))(min(1,max(0,(t-a)/(b-a)))); h=np.array(ph,float)+[0,0,.080*L(.30,.62)]; a=np.radians(34*L(.42,.70)); R=np.asarray(D['spine_03']); x=R@np.array([1.,0,0]); x=x/np.linalg.norm(x)
    r=lambda q:(lambda K:np.eye(3)+np.sin(q)*K+(1-np.cos(q))*K@K)(np.array([[0,-x[2],x[1]],[x[2],0,-x[0]],[-x[1],x[0],0]]))
    for b,k in(('neck_01',.45),('head',1.)): D[b]=r(a*k)@np.asarray(D[b])
    Q=C.place(D,h); k=L(.60,.92)
    for c in 'lr':
        A_,B_,E_=(np.array(Q[x+c],float) for x in('thigh_','calf_','foot_')); b=.080*L(.34,.74); E_[2]-=b; pl=B_-(A_+E_)/2; pi_=D['foot_'+c]   # les jambes restent couchées au sol, le genou du même côté
        if b>0: C.deux_os(D,Q,'thigh_'+c,'calf_'+c,E_,pl/max(np.linalg.norm(pl),1e-6)); D['foot_'+c]=pi_
        m=np.array(Q['hand_'+c],float); b=.205-m[2]
        if b>0 and k>0: C.deux_os(D,Q,'upperarm_'+c,'lowerarm_'+c,m+[0,0,b*k],np.array([0,0,.6])+R@np.array([0,0,-1.])); D['hand_'+c]=D['lowerarm_'+c]
        C.doigts(D,c,_POING)
    return p,D,h
GESTES_GARDIEN={'marche':dict(n=16,duree=1.30,f=marche_gd,foulee=1.10),'repos':dict(n=12,duree=2.6,f=garde_gd),'attaque':dict(n=18,duree=1.55,f=smash,lacher=.53),'touche':dict(n=5,duree=.4,f=touche_gd,boucle=False),'mort':dict(n=13,duree=1.4,f=mort_gd,boucle=False)}
