# cavaliers_mages.py : les trois cavaliers des mages, sur des chevaux blancs. Le messager (éclaireur), le mage monté (archer monté), le chevalier des étoiles (cavalier).
from mages2 import *; from mages2 import _joint,_devant; import cheval as CH
from harnais import tapis,selle,sangles,bridon,caparacon,barde,coud,drap_,matieres_monture,tete_uw
from cavaliers import monte_,os_cape,grande_cape,flamme_,plaques_jambes,carquois_
import visages
CH.ROBES['blanc']=dict(poil=(.76,.74,.71),noir=(.42,.38,.37),crin=(.84,.81,.76),chaussettes=(),liste=0.,mufle=(.34,.24,.225))
CH.ROBES['perle']=dict(poil=(.66,.655,.67),noir=(.30,.29,.32),crin=(.80,.78,.80),chaussettes=(),liste=0.,mufle=(.20,.16,.17),pommele=(.46,.46,.50))
def corps_cavalier(X,muscle,poids,sexe='male',cape=False,ref=None,nue=False):
    A=anatomie(muscle,poids,.75,sexe=sexe); grossir(A,'head',1.10); [grossir(A,'hand_'+c,1.18) for c in 'lr']; A['tete']=1.10; visages.pose_humaine(A,X,ref,nue); os_cape(A) if cape else None; squelette(A); B=A['B']; A['dz']=float(B['upperarm_l'][0][2])-1.401; A['kx']=.55+.45*float(B['upperarm_l'][0][0])/.204; A['mes']=dict(ep=B['upperarm_l'][0][2],zc=float(B['spine_01'][0][2])+.030,po=float(B['spine_03'][0][2])); return A
def etoiles_h(H,X,L_,mat=None,d=.030):
    """des étoiles cousues sur les deux flancs de la housse : (longueur, hauteur, rayon, branches)"""
    O=[]
    for k in(1,-1):
        for s,z,r,b in L_:
            h=H['bv'].ray_cast(V((.8*k,-s,z)),V((-k,0,0)))
            if h[0] is None: continue
            n=np.array(h[1]); n=n if n[0]*k>0 else -n; O.append(coud(H,etoile_(np.array(h[0])+n*d,n,r,mat or X.or_,b,ep=.006)))
    return O
def corne_(H,X,l=.24,mat=None):
    """la corne torsadée du chanfrein, plantée au front"""
    u,w,hh,d,n=tete_uw(H); q=H['bv'].ray_cast(V((0,-hh(.17,.4)[0],hh(.17,.4)[1])),V((0,n[0],-n[1])))[0]; de=np.array([0,-n[0],n[1]]); nez=np.array([0,-d[0],d[1]]); a=nzv(de*.95-nez*.28); p=np.array(q)+de*.018; e1=np.array([1.,0,0]); e2=np.cross(a,e1)
    ax=lambda t:p+a*l*t; O=[tube('corne',[tuple(ax(t)) for t in np.linspace(0,1,14)],lambda t:.0175*(1-t)**.85+.0012,mat or X.perle,res=4)]+[tube('fil',[tuple(ax(t)+(e1*cos(t*22+f)+e2*sin(t*22+f))*(.0165*(1-t)**.85+.0012)) for t in np.linspace(0,.94,60)],lambda t:.0036*(1-.7*t),X.or_,res=2) for f in(0,pi)]
    O.append(tube('bague',[tuple(ax(.02)+(e1*cos(f)+e2*sin(f))*.021) for f in np.linspace(0,2*pi,17)[:-1]],.0060,X.or_,ferme=True,res=2)); return [coud(H,_joint('corne',O),lambda p:{'tete':1.})]
def frontal_(H,X):
    """un croissant et une goutte de cristal au milieu du front, pendus à la bride"""
    u,w,hh,d,n=tete_uw(H); q=H['bv'].ray_cast(V((0,-hh(.17,.4)[0],hh(.17,.4)[1])),V((0,n[0],-n[1])))[0]; de=np.array([0,-n[0],n[1]]); p=np.array(q)+de*.014
    return [coud(H,_joint('frontal',[etoile_(p,de,.042,X.or_,8,ep=.006,haut=(0,d[0],-d[1])),boule_('gemme',tuple(p+de*.012),.0145,X.cristal,(1,1,1),3)]),lambda p:{'tete':1.})]
def matieres_cm(X):
    matieres_mages2(X); matieres_monture(X); X.siege_v=etoffe('siege-v',(.085,.024,.150),.8,ombre=(.35,.32,.45)); X.housse_v=drap_('housse-v',(.115,.032,.190)); X.sellev=cuir_('sellev',(.070,.040,.105),.40,.45); X.selle=X.sellev; X.bride=cuir_('bridev',(.060,.032,.085),.42,.35); X.or_t=X.galon=etoffe('galon_orm',(.42,.235,.070),.9)
    from atlantide import drap_a; from boreens2 import lisieres; X.tap_m=lisieres(drap_a('tap_m'),l=.088,cote=.066,f='mag-frise'); X.housse=drap_a('housse_m'); X.hous_b=lisieres(drap_a('hous_b'),l=.105,cote=0.,f='mag-frise'); X.equipe=X.equipe+[X.housse,X.tap_m,X.hous_b,X.blason]; return X
def tapis_m(H,X,s0,s1,long_):
    """le tapis de selle bordé de la frise aux lunes"""
    from atlantide import lez_grille; t=tapis(H,X,s0,s1,long_,X.tap_m,X.tap_m,larg=0); return lez_grille(t,26,41,'cotes')
def housse_m(H,X,bas):
    """la grande housse du destrier : la frise fait le tour du bas"""
    from atlantide import lez_grille; K=caparacon(H,X,X.housse,X.hous_b,bas=bas); ju=H['jupon']; ju.data.materials[0]=X.hous_b; ju.data.materials[1]=X.hous_b; lez_grille(ju,14,len(ju.data.vertices)//14,'tour'); return K
# ---- le messager : une jeune cavalière légère, tunique violette, cape du camp au vent, bandeau, lance à flamme
def messager(X):
    matieres_cm(X); X.cheveux=poil_('blondm',(.42,.235,.085)); X.chair=chair('chair_t',(.47,.215,.105)); A=corps_cavalier(X,.52,.36,'female',True,'mag-messagere'); vis='vis' in A; arm=A['arm']; zc=A['mes']['zc']; ep=A['mes']['ep']; q=mesures_tete(A); P=A['P']; vis or levres(X.chair,(P[A['I']['helper-upper-teeth'],2].min()+P[A['I']['helper-lower-teeth'],2].max())/2)
    O=peau_m(A,X)+tunique_m(A,X,X.violet,zc,X.or_,.92,.700,ep+.075)+braies_m(A,X,X.ivoirine)+bottes_(A,X,.42,X.violetc,X.or_)+brassards(A,X,.40,.94,X.violetc,.012,X.or_)+ceinture_m(A,X,zc,.050)
    O.append(peau(A,'corselet',lambda C,D:(tors_(D)>.45)&(C[:,2]>zc-.02),X.violetc,.030,1,.010,[((k*.150,0,ep-.03),(-k,0,.12)) for k in(1,-1)]+[((0,0,ep-.122),(0,-.30,-1)),((0,0,zc+.02),(0,0,1))],lisse=4,groupes=('helper-tights',)))
    O+=grande_cape(A,X,X.manteau,haut=ep+.045,bas=.70,ourlet=X.or_)+mantelet_(A,X,ep,bas=.085,etoiles=False); bv=arbre(O[-2]); O.append(lie(etoile_(tuple(np.array(sur(bv,[(0,0,ep-.045)],.012)[0])),(0,-1,.15),.034,X.or_,8,ep=.008),arm,'spine_03'))
    y,cy,zt=q['yeux'],q['cy'],q['zt']; z_=lambda C:(C[:,2]>y+.046)|((C[:,1]>cy-.030)&(C[:,2]>y-.055))|((C[:,1]>cy+.030)&(C[:,2]>y-.110))
    if vis: O+=__import__('poils_neufs').chevelure(A,X)
    else: O.append(peau(A,'calotte',lambda C,D:(D['head']>.8)&z_(C),X.cheveux,.006,lisse=2)); f=4 if os.environ.get('PORTRAIT') else 1
    f=4 if os.environ.get('PORTRAIT') else 1; p,nn=crane(A,900*f if not vis else 1,z_,2); d=np.stack([-p[:,0]*1.5,.95+0*p[:,0],.10-.75*(p[:,1]>cy+.03)],1); d-=nn*(d*nn).sum(1,keepdims=True); d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-6)
    if not vis: O.append(meches(A,'cheveux',p+nn*.005,d+nn*.13,X.cheveux,.085,.0085/f**.45,gravite=.25,fou=.025,racine=.3))
    R=random.Random(8); nq=(0,cy+q['ry']*1.02,y+.030)
    if not vis: O.append(meches(A,'queue',[(R.gauss(0,.013),nq[1]+R.gauss(0,.010),nq[2]+R.gauss(0,.013)) for _ in range(320*f)],[(R.gauss(0,.12),1.+R.gauss(0,.10),.10+R.gauss(0,.14)) for _ in range(320*f)],X.cheveux,.30,.0085/f**.45,gravite=1.0,graine=6,fou=.02,racine=.2))
    t,cs=cercle_or(A,X,X.or_,[o for o in O if o.name.startswith(('rang','natte'))] if vis else None,z=.060,penche=-8,gemme=X.cristal); O+=[lie(o,arm,'head') for o in t.pose([maille(o) for o in cs])]
    O+=visage(A,X,((-.024,-.004),(-.010,.0035),(.008,.0065),(.030,-.004)),.0026,1.05); s=(X.bois,X.lame); X.bois,X.lame=X.boisclair,X.argent; from cavaliers import lance_; A['outils']={'lance':lance_(X,2.25),'flamme':flamme_(X)}; X.bois,X.lame=s
    H=CH.cheval(X,'perle',long=1.15); H['O']+=[tapis_m(H,X,-.36,.40,.62)]+selle(H,X,haut=.45,siege=X.siege_v)+sangles(H,X)+bridon(H,X)+frontal_(H,X)+etoiles_h(H,X,[(-.26,1.10,.050,5)],d=.030); return monte_(A,H,X,O)
# ---- le mage monté : robe courte, chapeau pointu, barbe au vent, arc de lumière
def mage_monte(X):
    matieres_cm(X); X.cheveux=poil_('sel',(.115,.100,.092)); A=corps_cavalier(X,.55,.42,ref='soldat',nue=True); arm=A['arm']; zc=A['mes']['zc']; ep=A['mes']['ep']
    O=peau_m(A,X)+tunique_m(A,X,X.violet,zc,X.galon2,.95,.660,1.50)+braies_m(A,X,X.nuit)+bottes_(A,X,.42,X.cuirn,X.or_)+brassards(A,X,.36,.94,X.violetc,.013,X.or_)+ceinture_m(A,X,zc,.052)+mantelet_(A,X,ep,bas=.130)
    O+=[lie_(livre_(X,(-.225,-.020,zc-.090)),arm,'pelvis')]+chapeau_(A,X,X.manteau,X.or_,.33,.200,.62)+cheveux_(A,X,X.cheveux,460,.105)+barbe_(A,X,520,.075)+visage(A,X,SOURCILS); s=(X.bleu,X.plume,X.cuirn); X.cuirn=X.violetc; X.plume=X.rune; O.append(carquois_(A,X)); X.bleu,X.plume,X.cuirn=s; A['outils']=arc_astral(X)
    H=CH.cheval(X,'blanc',long=1.2); H['O']+=[tapis_m(H,X,-.42,.42,lambda u:.76-.14*u)]+selle(H,X,haut=.62,siege=X.siege_v)+sangles(H,X,avaloire=True,pampilles=4)+bridon(H,X)+frontal_(H,X)+etoiles_h(H,X,[(-.30,1.08,.062,8),(-.13,1.02,.034,5),(-.30,1.27,.034,5)],d=.030); return monte_(A,H,X,O)
# ---- le chevalier des étoiles : plates d'argent, heaume ailé, cheval blanc en housse du camp semée d'étoiles, chanfrein à corne
def chevalier_etoiles(X):
    matieres_cm(X); A=corps_cavalier(X,.88,.52,ref='atl-veteran',nue=True); arm=A['arm']; zc=A['mes']['zc']
    O=[peau(A,'mailles',lambda C,D:(tors_(D)+bras_(D)+jambe_(D)>.55)&(C[:,2]>.20),X.mailles,.010,1,.0,[((0,0,1.53),(0,-.35,-1))],groupes=('helper-tights',)),peau(A,'peau',lambda C,D:(D['head']+D['neck_01']>.3)|(mains_(D)>.3),X.chair)]+cuirasse_m(A,X)
    O+=[peau(A,'faude',lambda C,D:C[:,2]>.5,X.plate,d,1,.010,[((0,0,z0),(0,0,1)),((0,0,z1),(0,0,-1))],forme=jupe_(zc,.0,.11),groupes=('helper-skirt',)) for z0,z1,d in((.960,1.060,.034),(.900,.985,.044))]+[peau(A,'pan',lambda C,D:C[:,2]>.5,m,d,1,.007,[((0,0,z0),(0,0,1)),((0,0,z1),(0,0,-1))],forme=jupe_(zc,.030,.12,9),groupes=('helper-skirt',)) for z0,z1,m,d in((.790,.930,X.violet,.030),(.772,.802,X.or_,.033))]
    ac=X.acier; X.acier=X.plate; O+=plaques_m(A,X)+plaques_jambes(A,X); grave(A,X,O); O+=ceinture_m(A,X,zc,.060)+heaume_m(A,X,ailes=True,croissant=True,crin=X.crin)+poils_m(A,X,True)+visage(A,X,SOURCILS); A['outils']={'epee':epee_runique(X,.80,.066)}
    H=CH.cheval(X,'blanc',dru=.9); H['O']+=housse_m(H,X,.62)+barde(H,X,X.plate,X.or_)+corne_(H,X)+bridon(H,X)+selle(H,X,siege=X.siege_v,dec=.036)+etoiles_h(H,X,[(-.47,1.32,.115,8),(.60,1.32,.080,8),(-.22,1.18,.040,5),(-.66,1.16,.040,5),(-.36,1.12,.030,5),(.43,1.20,.034,5),(.70,1.50,.034,5),(.82,1.62,.028,5)],d=.040); X.acier=ac; return monte_(A,H,X,O)
