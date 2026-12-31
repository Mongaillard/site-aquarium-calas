# jungle_gestes.py : les gestes propres aux Océlans : la sarbacane, portée droite au repos, amenée aux lèvres à deux mains, soufflée d'un coup.
from mouvements5 import *; from mouvements import *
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
