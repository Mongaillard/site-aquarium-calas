# betes_gestes.py : ce que font les bêtes. Le cerf et la biche marchent, galopent, broutent la tête au sol, tombent ; le cochon marche, fouille du groin, tombe.
import numpy as np, allures as AL, betes as BT
from math import pi,sin,cos
def plante(q,pieds={},leve={}):
    """les quatre sabots restent où ils sont (déplacés de `pieds`), quel que soit le tronc"""
    V=AL.repere_tronc(q); th=q.get('tangage',0); M={}; q.setdefault('rein',0); q.setdefault('bassin',0); H,be=AL.hanche(q)
    for m in('av_l','av_r','ar_l','ar_r'):
        g,c=m[:2],m[-1]; toe=(AL.AV if g=='av' else AL.AR)['pince']+complex(*pieds.get(m,(0,0)))
        if g=='av': om=q.get('om_'+c,0); r=AL.avant(V(toe),-th,-th,0.,om); M.update({f'omoplate_{c}':om,f'bras_{c}':r['bras'],f'avbras_{c}':r['avbras'],f'canon_av_{c}':0,f'paturon_av_{c}':r['paturon_av'],f'sabot_av_{c}':r['sabot_av']})
        else: r=AL.arriere(V(toe),-th,-th,H,be); M.update({f'cuisse_{c}':r['cuisse'],f'jambe_{c}':r['jambe'],f'canon_ar_{c}':r['canon_ar'],f'paturon_ar_{c}':r['paturon_ar'],f'sabot_ar_{c}':r['sabot_ar']})
    q['membres']={**M,**q.get('membres',{})}; return q
BASE=lambda **k:{**dict(z=0.,s=0.,tangage=0.,roulis=0.,lacet=0.,rein=0.,bassin=0.,cou=(0,0,0),tete=0,queue=(0,)*4,oreille=0.),**k}
def museau(q):
    D,ph=SQ().pose(q); P=SQ().place(D,ph); return SQ().bout(D,P,'tete')
_sq={}
def SQ():
    if BT.BETE not in _sq: _sq[BT.BETE]=AL.Squelette()
    return _sq[BT.BETE]
def descend(q,haut,part,tete):
    """plie l'encolure jusqu'à ce que le museau soit à `haut` du sol, la tête penchée de `tete` degrés de plus qu'au repos"""
    a,b=0.,125.
    for _ in range(22):
        m=(a+b)/2; q['cou']=tuple(m*p for p in part); q['tete']=tete-m*sum(part)-q['tangage']
        if museau(q)[2]>haut: a=m
        else: b=m
    return q
lis=AL.lis
def melange(a,b,k):
    f=lambda x,y:tuple(f(i,j) for i,j in zip(x,y)) if isinstance(x,tuple) else x+(y-x)*k
    return {c:f(a[c],b[c]) if c!='membres' else {n:a[c].get(n,0)*(1-k)+b[c].get(n,0)*k for n in {**a[c],**b[c]}} for c in a if c in b}
_g={}
def broute(nom,t):
    """la tête au sol, il arrache l'herbe par petits coups ; au milieu, il relève la tête, écoute, et s'y remet"""
    if nom not in _g:
        if nom=='cochon': b=plante(BASE(tangage=7.,z=-.050),{'av_l':(.09,0),'av_r':(-.03,0),'ar_l':(-.05,0),'ar_r':(.04,0)}); descend(b,.022,(.8,.7,.5),20.); h=plante(BASE(cou=(4,2,0)),{'av_l':(.05,0),'av_r':(-.05,0),'ar_l':(-.04,0),'ar_r':(.03,0)}); h['tete']=4
        else: P={'av_l':(.20,0),'av_r':(-.10,0),'ar_l':(-.05,0),'ar_r':(.08,0)}; b=plante(BASE(tangage=8.,z=-.060),P); descend(b,.050,(1.,.16,.02),43.); h=plante(BASE(z=-.012,cou=(-4,-2,0),tete=3),P)
        b['oreille']=8. if nom!='cochon' else 0.; b.setdefault('tete_l',0); h.setdefault('tete_l',0); b['cou_l']=(0,0,0); h['cou_l']=(0,0,0); _g[nom]=(b,h)
    b,h=_g[nom]; w=2*pi*t
    if nom=='cochon': q=melange(b,h,.9*lis(t,.62,.70)*(1-lis(t,.86,.95))); k=1-lis(t,.60,.68)*(1-lis(t,.88,.96)); q['cou']=tuple(x+k*y for x,y in zip(q['cou'],(2.2*sin(5*w),1.4*sin(5*w+.5),0))); q['tete']+=k*3.5*sin(5*w+1.); q['tete_l']=k*5*sin(2*w); q['cou_l']=(0,k*3*sin(2*w-.4),0); q['queue_l']=(18*sin(4*w),0,0,0); q['oreille']=6*sin(5*w); return q
    k=lis(t,.52,.64)*(1-lis(t,.86,.98)); q=melange(b,h,k); m=1-k; q['cou']=tuple(x+m*y for x,y in zip(q['cou'],(1.2*sin(4*w),1.6*sin(4*w+.4),0))); q['tete']+=m*5.*sin(4*w+.9)+k*1.5*sin(6*w+1); q['cou_l']=(m*3*sin(w),k*8*sin(2*w+.5),k*10*sin(2*w+.5)); q['tete_l']=k*12*sin(2*w+.5)+m*4*sin(w); q['queue']=(-14*max(0,sin(6*w))**3,0,0,0); q['queue_l']=(12*sin(6*w)*max(0,sin(w)),0,0,0); q['oreille']=6*m+k*8*sin(6*w); return q
def tombe(nom,t):
    """les genoux cèdent, il verse sur le flanc, la tête touche en dernier"""
    c=nom=='cochon'; P0=AL.P0.imag; flanc=(.205 if not c else .262); a=lis(t,0,.34); v=lis(t,.16,.70); v=v*v*(1.6-.6*v); fin=lis(t,.60,1.)
    q=plante(BASE(z=-.30*a*P0*(.8 if c else 1.),tangage=5*a*(1-v),s=.03*a),{'av_l':(.03*a,0),'av_r':(-.03*a,0)}); r=92*v; q['roulis']=-r; q['z']=(-.24*a*(1-v)-0)*P0*(.8 if c else 1.)+(flanc-P0)*v; q['x']=(.55 if not c else .30)*v
    if c: L=dict(omoplate_l=0,bras_l=-8,avbras_l=6,canon_av_l=12,paturon_av_l=16,omoplate_r=0,bras_r=6,avbras_r=-10,canon_av_r=16,paturon_av_r=14,cuisse_l=8,jambe_l=2,canon_ar_l=6,paturon_ar_l=10,cuisse_r=-6,jambe_r=8,canon_ar_r=-6,paturon_ar_r=12)
    else: L=dict(omoplate_l=-4,bras_l=-10,avbras_l=-14,canon_av_l=34,paturon_av_l=26,omoplate_r=0,bras_r=8,avbras_r=-16,canon_av_r=22,paturon_av_r=20,cuisse_l=10,jambe_l=4,canon_ar_l=2,paturon_ar_l=20,cuisse_r=-12,jambe_r=20,canon_ar_r=-18,paturon_ar_r=18)
    q['membres']={n:q['membres'].get(n,0)*(1-v)+L.get(n,0)*v for n in {**q['membres'],**L}}; e=v*(1-.4*fin); q['ecart']={'cuisse_l':-9*v,'omoplate_l':-6*v,'cuisse_r':5*v,'omoplate_r':3*v} if 0 else {}
    q['cou']=(10*a*(1-v)-8*v,4*a-10*v,-8*v) if not c else (4*a-2*v,0,0); q['tete']=(8*a-6*v)*(1 if not c else .4); s_=1-lis(t,.70,.98); q['cou_l']=(-s_*v*14,-s_*v*12,-s_*v*8) if not c else tuple(fin*x for x in(7,6,5)); q['tete_l']=0 if not c else 3*fin; q['oreille']=20*a if not c else 8*a; q['queue_l']=(0,)*4; return q
def pose(nom,geste,t):
    if BT.BETE!=nom: BT.installe(nom)
    if geste=='debout': return plante(BASE())
    if geste=='marche': return AL.pose_allure('pas',t)
    if geste=='course': return AL.pose_allure('course',t)
    return dict(repos=broute,mort=tombe)[geste](nom,t)
# ---- ce que le jeu joue : combien d'images, en combien de temps ; `foulee` en mètres, à la taille du jeu
_e=lambda n,a:round(BT.ALLURES[n][a]['foulee']*BT.ECHELLE[n],3)
GESTES={n:{'marche':dict(n=16,duree=1.,foulee=_e(n,'pas')),**({'course':dict(n=12,duree=.8,foulee=_e(n,'course'))} if n!='cochon' else {}),'repos':dict(n=24,duree=5.2 if n!='cochon' else 4.8),'mort':dict(n=12,duree=1.15,boucle=False)} for n in('cerf','biche','cochon')}
def pose_image(nom,g,i): q=GESTES[nom][g]; return pose(nom,g,i/q['n'] if q.get('boucle',True) else i/(q['n']-1))
