# mages2.py : le reste de l'armée des mages. Des pièces communes (robes, tuniques, pèlerines étoilées, runes qui luisent, capuches),
# puis chaque troupe : le novice, le garde runique, le hallebardier, l'arcaniste, la guérisseuse, le porte-égide, l'apprenti, l'alchimiste, le golem.
from troupes_ligues import *; from mages import *; from mages import nzv,lie_; from troupes_ligues import _devant,manches_; from tenues import _joint; from pretresse import robe_,_plus_proches,drape_ferme,tube_,levres
from math import sin,cos,pi
import visages
def matieres_mages2(X):
    matieres_mages(X); X.argent=metal_('argent',(.66,.68,.76),.24,.25,patine=(.20,.20,.32),martele=.12,vieux=.5); X.rune=m_uni('rune',(.10,.55,1.),.3,0,2.6); X.nuit=etoffe('nuit',(.030,.030,.085),1.,ombre=(.35,.35,.5),ech=9); X.violetc=cuir_('violetc',(.085,.040,.120),.55,.4); X.lame=X.argent; X.rune2=m_uni('ame',(.040,.24,.62),.5,0,.9); X.equipe=X.equipe+[X.crin,X.peint]; return X
T_ab2=lambda C,D:(tors_(D)>.45)&(C[:,2]>.98)
def bas_(A):
    """les poids d'une étoffe longue : elle suit les jambes de loin"""
    P=A['P']; pw=_plus_proches(A,'helper-skirt',6); z0=P[A['I']['helper-skirt'],2].min()+.01
    def f(q): w=pw(np.array([q[0]*.85,q[1]*.85,max(q[2],z0)])); w={b:x*(1-.35*(b[:5] in('calf_','foot_','ball_'))) for b,x in w.items()}; w['pelvis']=w.get('pelvis',0)+max(0,1-sum(w.values()))*.5; e=sum(w.values()); return {b:x/e for b,x in w.items()}
    return f
def cousu(o,A,w):
    """un petit objet rigide qui suit une étoffe : mêmes poids partout"""
    a=o.data.attributes.get('repos') or o.data.attributes.new('repos','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.array([v.co for v in o.data.vertices],dtype='f4').ravel()); o.vertex_groups.clear(); [o.vertex_groups.new(name=b).add(range(len(o.data.vertices)),x,'REPLACE') for b,x in w.items()]; m=o.modifiers.new('os','ARMATURE'); m.object=A['arm']; return o
def rune_(p,n,r,mat,genre=0,haut=(0,0,1)):
    """un signe qui luit : trois traits, posés à plat sur la surface au point p"""
    p,n=P3(*p),nzv(n); u=nzv(np.cross(haut,n)); v=np.cross(n,u); G=[[((0,-1),(0,1)),((0,.35),(.6,1)),((0,-.1),(.6,.5))],[((-.5,-1),(-.5,1)),((.5,-1),(.5,1)),((-.5,.3),(.5,-.3))],[((0,-1),(0,1)),((-.6,.2),(0,1)),((.6,.2),(0,1))],[((-.5,-.8),(.5,.8)),((.5,-.8),(-.5,.8)),((-.6,0),(.6,0))]][genre%4]
    return _joint('rune',[tube('t',[tuple(p+n*.004+(u*a[0]+v*a[1])*r),tuple(p+n*.004+(u*b[0]+v*b[1])*r)],r*.15,mat,res=2) for a,b in G])
def robe_longue(A,X,mat,bord,zc,z0=.050,plis_=16,amp=.042,evase=.30,d=.018,filet=True):
    o,G=robe_(A,mat,zc+.012,z0,plis_,amp,evase,d=d); bas=bas_(A); g=lambda k,zs:[[tuple(np.array(p)*[1,1,0]+np.array([p[0]*k,(p[1]+.012)*k,z])) for p in G[i]] for i,z in zs]; O=[o,drape_ferme(A,'galon-bas',g(.030,((-3,z0+.080),(-2,z0+.044),(-1,z0+.003))),bord,bas,.007)]
    if filet: O.append(drape_ferme(A,'filet-bas',g(.045,((-3,z0+.094),(-3,z0+.076))),X.or_,bas,.007))
    return O,G,bas
def corsage_(A,mat,zc,ep,d=.018,col=.075,larg=.33): return [peau(A,'corsage',lambda C,D:(tors_(D)+D['upperarm_l']+D['upperarm_r']>.40)&(C[:,2]>zc-.10),mat,lambda Q:d+plis(Q,18,.010,(1,1,.3)),1,.007,[((0,0,ep+col),(0,-.35,-1))]+[((k*larg,0,1.2),(-k,0,.0)) for k in(1,-1)],groupes=('helper-tights',))]
def pan_(A,X,G,bas,zc,mat,w=.075,z1=.26,etoile=True,bord=None):
    """un pan plat devant, bordé d'or"""
    yy=lambda t:min(p[1] for p in G[min(25,int(t*21))] if abs(p[0])<.12)-.022; pan=[[(x*(1+.30*t),yy(t)-.004*cos(x*60),zc+.015-(zc-z1)*t) for x in np.linspace(-w,w,9)] for t in np.linspace(0,1,16)]; O=[drape(A,'pan',pan,mat,bas,.009)]; b=bord or X.or_
    O.append(drape(A,'bord-pan',[[(x*1.02,y-.004,z+dz) for x,y,z in pan[-1]] for dz in(.030,-.006)],b,bas,.011))
    for k in(0,1): O.append(drape(A,'lisere',[[(l[-k][0]*1.0+(-1 if k==0 else 1)*e,l[-k][1]-.006,l[-k][2]) for e in(-.007,.007)] for l in pan],b,bas,.008))
    if etoile: l=pan[12]; O.append(cousu(etoile_((0,min(p[1] for p in l)-.014,l[0][2]),(0,-1,.1),.046,X.or_),A,bas(np.array([0,-.15,l[0][2]]))))
    return O
def ceinture_m(A,X,zc,d=.040,gemme=True,mat=None,bord=None):
    gd=lambda C,D:(C[:,2]>zc-.12)&(C[:,2]<zc+.14)&(np.abs(C[:,0])<.28); O=[bande(A,'ceinture',(0,0,zc+.022),(0,.06,1),.070,mat or X.cuir,d,gd,epais=.012,lisse=1)]; yb=_devant(O[0],zc+.018); O+=[bande(A,'jonc',(0,0,zc+.022+z),(0,.06,1),.011,bord or X.or_,d+.006,gd,epais=.010,lisse=1) for z in(-.032,.032)]
    if gemme: O+=[rosace(A,X,zc+.018,yb-.004,'pelvis',1.0),lie(boule_('gemme',(0,yb-.028,zc+.018),.021,X.cristal,(1,.6,1),3),A['arm'],'pelvis')]
    return O
def mantelet_(A,X,ep,mat=None,bord=None,bas=.150,etoiles=True,d=.040):
    f=lambda Q:(d-.012 if tenues.DROIT else d)+(.008 if tenues.DROIT else .045)*st(ep-.02-Q[:,2],0,.14)+plis(Q,15,.020,(1,1,.25),7.); pe=pelerine_(A,mat or X.manteau,ep,bas) if tenues.DROIT else peau(A,'mantelet',lambda C,D:(tors_(D)+D['upperarm_l']+D['upperarm_r']>.4)&(C[:,2]>ep-bas-.08)&(D['head']<.2),mat or X.manteau,f,1,.010,[((0,0,ep-bas),(0,0,1)),((0,0,ep+.088),(0,-.35,-1))]+[((k*.300,0,ep-.05),(-k,0,.35)) for k in(1,-1)],lisse=3,groupes=('helper-tights',)); O=[pe,bande(A,'ourlet-m',(0,0,ep-bas),(0,0,1),.024,bord or X.or_,lambda Q:.004+f(Q),lambda C,D:(tors_(D)+D['upperarm_l']+D['upperarm_r']>.4)&(C[:,2]>ep-bas-.15)&(np.abs(C[:,0])<.33),epais=.012,lisse=3)]
    if etoiles: O+=brode(A,pe,[(x,z,k) for x,z,k in (((-.105,ep-.055,1),(.105,ep-.055,1),(.195,ep-.030,.7),(-.195,ep-.030,.7),(-.05,ep-.080,.6),(.05,ep-.080,.6)) if tenues.DROIT else ((-.13,ep-.07,1),(.13,ep-.07,1),(-.06,ep-.115,.6),(.06,ep-.115,.6),(.205,ep-.055,.7),(-.205,ep-.055,.7)))],.024,X.or_)+brode(A,pe,[(-.14,ep-.05,1),(.0,ep-.03,1.5),(.14,ep-.05,1),(.07,ep-.11,.7),(-.07,ep-.11,.7)],.026,X.or_,vers=(0,-1,0))
    return O
def capuche_(A,X,mat,bord,camail=True,etoiles=False,ouvre=.86,leve=0.):      # (leve : le camail passe par-dessus une cuirasse)
    """la capuche de l'archer, dans l'étoffe voulue"""
    q=mesures_tete(A); zt,cy,yeux,x_=q['zt'],q['cy'],q['yeux'],q['x']; face=lambda C:(C[:,1]<cy-.020)&(np.abs(C[:,0])<x_*ouvre)&(C[:,2]<yeux+.062)&(C[:,2]>yeux-(.172 if 'vis' in A else .135))
    if 'vis' in A: ouvre=1.02; f0=face; face=lambda C:f0(C)|((np.abs(C[:,0])<.050)&(C[:,1]<cy+.050)&(C[:,2]<yeux-.030)&(C[:,2]>yeux-.125))   # et le dedans de la bouche
    def fo(p): k=float(st(p[1],cy-.02,cy+.10)*st(p[2],yeux-.06,yeux+.05)); av=float(st(cy-.02-p[1],0,.08)*st(p[2],yeux+.02,yeux+.08)); w=float(st(p[2],yeux-.095,yeux-.060)*(1-st(p[2],yeux+.015,yeux+.050))*st(abs(p[0]),x_*.55,x_*.85)); a=np.arctan2((p[1]-cy)/(q['ry']+.040),p[0]/(x_+.036)); p=np.array([p[0]*(1-w)+(x_+.036)*cos(a)*w,p[1]*(1-w)+(cy+(q['ry']+.040)*sin(a))*w,p[2]]); return P3(p[0]*(1-.18*k),p[1]+.070*k-.022*av,p[2]+.004+.010*k)
    c=peau(A,'capuche',lambda C,D:((D['head']+D['neck_01']>.5)&~face(C)|(tors_(D)>.5)&(C[:,2]>1.44)),mat,lambda Q:.040+.016*st(1.56-Q[:,2],0,.10)+plis(Q,13,.020,(1,1,.6)),1,.012,[((0,0,1.42),(0,-.15,1))],lisse=9,forme=fo); O=[c]+ourlet(A,c,lambda c:c[1]<cy and c[2]>yeux-.10,bord,.011)
    if camail: O.append(peau(A,'camail',lambda C,D:(tors_(D)+D['upperarm_l']+D['upperarm_r']>.40)&(C[:,2]>1.27),mat,lambda Q:.036+leve+plis(Q,12,.020,(1,1,.35),5.),1,.010,[((0,.02,1.350),(0,-.42,1),lambda q:q.y<.02),((0,.02,1.350),(0,.30,1),lambda q:q.y>=.02),((0,0,1.50+leve*1.4),(0,-.50,-1))]+[((k*.255,0,1.36),(-k,0,.55)) for k in(1,-1)],lisse=5,groupes=('helper-tights',))); O+=[bande(A,'galon-camail',(0,.02,1.356),(0,nn,1),.024,bord,.049+leve,(lambda f:lambda C,D:(tors_(D)>.5)&f(C[:,1])&(C[:,2]>1.22)&(C[:,2]<1.50)&(np.abs(C[:,0])<.23))(f),lisse=5,epais=.006) for nn,f in((-.42,lambda y:y<.03),(.30,lambda y:y>=.01))]
    return O
def plaques_m(A,X,metal=None,bord=None,bras=(.30,.94),spall=True):
    """épaulières arrondies et canons d'avant-bras"""
    metal,bord=metal or X.argent,bord or X.or_; B=A['B']; O=[]
    if spall:
        for c in 'lr':
            a,b=np.array(B['upperarm_'+c][0]),np.array(B['upperarm_'+c][1]); d=(b-a)/np.linalg.norm(b-a); l=np.linalg.norm(b-a); g=(lambda c:lambda C,D:D['upperarm_'+c]+D['clavicle_'+c]>.35)(c)
            for k0,k1,e in((-.26,.06,.064),(-.02,.26,.058),(.20,.44,.052)): O+=[bande(A,'spalliere',a+d*l*(k0+k1)/2,d,l*(k1-k0),metal,e,g,groupes=('helper-tights',),epais=.012,lisse=3),bande(A,'jonc',a+d*l*(k1-.02),d,.013,bord,e+.005,g,groupes=('helper-tights',),epais=.007,lisse=3)]
    return O+brassards(A,X,*bras,metal,.013,bord)
def cuirasse_m(A,X,metal=None,bord=None,signe=True,col=1.480):
    metal,bord=metal or X.argent,bord or X.or_; O=[peau(A,'cuirasse',lambda C,D:(tors_(D)>.45)&(C[:,2]>1.02),metal,lambda Q:.030+.014*st(-Q[:,1],.02,.12)*np.exp(-((Q[:,2]-1.28)/.12)**2),1,.012,[((k*.172,0,1.36),(-k,0,.12)) for k in(1,-1)]+[((0,0,col),(0,-.42,-1)),((0,0,1.060),(0,0,1))],lisse=5,groupes=('helper-tights',))]; O.append(bande(A,'filet-col',(0,-.02,col-.022),(0,-.42,-1),.024,bord,.045,lambda C,D:(tors_(D)>.4)&(C[:,2]>1.34)&(np.abs(C[:,0])<.19),epais=.008,lisse=4))
    if signe: bv=arbre(O[0]); h=bv.ray_cast(V((0,-1,1.275)),V((0,1,0))); n=np.array(h[1]); n=n if n[1]<0 else -n; O+=[lie(etoile_(np.array(h[0])+n*.006,n,.074,bord,8,ep=.008),A['arm'],'spine_02'),lie(boule_('coeur',tuple(np.array(h[0])+n*.016),.021,X.cristal,(1,.6,1),3),A['arm'],'spine_02')]
    return O
def cheveux_(A,X,mat,n=460,l=.125):
    if 'vis' in A: return visages.coiffure(A,mat,barbe=False) if A['vis']['nom']!='mage' else visages.cheveux_ref(A,mat,haut=False)
    q=mesures_tete(A); fin=4 if os.environ.get('PORTRAIT') else 1; z_=lambda C:((C[:,1]>q['cy']-.030)&(C[:,2]<q['yeux']+.05)&(C[:,2]>q['yeux']-.10)&~((np.abs(C[:,0])>q['x']*.9)&(C[:,1]<q['cy']+.02)&(C[:,2]<q['yeux']-.01))); p,nn=crane(A,n*fin,z_,2); return [meches(A,'cheveux',p-nn*.004,nn*.45+np.array([0,.25,-1.]),mat,l,.0085/fin**.45,gravite=.5,fou=.04,racine=.6)]
def heaume_m(A,X,metal=None,bord=None,croissant=True,crin=None,ailes=False):
    """un casque d'argent en pointe, bandeau d'or, un croissant de lune au front"""
    metal,bord=metal or X.argent,bord or X.or_; q=mesures_tete(A); Rx,Ry,cy=(Tour(A).lx+.014 if 'vis' in A else q['x']+.020),q['ry']+.016,q['cy']; zr=q['yeux']+.034; h=q['zt']-zr+.034; T0=M.Translation((0,cy,zr))@M.Rotation(rad(-5),4,'X'); cs=[revolution('timbre',[(1.0,.030),(1.0,.040),(.985,h*.35),(.90,h*.62),(.70,h*.88),(.42,h*1.12),(.18,h*1.42),(.05,h*1.70),(.001,h*1.74)],metal,44,(Rx,Ry)),revolution('bandeau',[(1.03,-.016),(1.07,.0),(1.05,.026),(1.005,.032)],bord,44,(Rx,Ry)),boule_('pomme',(0,0,h*1.74),.013,bord)]
    n=22   # la nuque et les joues : un couvre-nuque de lames
    g=[[(Rx*(1.02+.13*t)*cos(a),Ry*(1.02+.16*t)*sin(a),.0-.120*t) for a in np.linspace(-.35,pi+.35,n)] for t in np.linspace(0,1,5)]; o=grille('couvre-nuque',g,metal,False); m=o.modifiers.new('e','SOLIDIFY'); m.thickness=.008; cs.append(maille(o)); cs.append(tube('bord',g[-1],.0065,bord,res=2))
    if croissant:
        v=[]; k=15
        for i in range(k): a=pi*1.18*(i/(k-1))-pi*.59-pi/2; e=.020*sin(pi*i/(k-1))**.8+.001; v+=[(cos(a)*(.056+e),-Ry*1.075,.062+sin(a)*(.056+e)),(cos(a)*(.056-e),-Ry*1.075,.062+sin(a)*(.056-e))]
        o=objet('croissant',v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(k-1)],bord,False); m=o.modifiers.new('e','SOLIDIFY'); m.thickness=.012; cs+=[maille(o),boule_('gemme',(0,-Ry*1.08,.066),.015,X.cristal,(1,.6,1),3)]
    if ailes:
        for s in(1,-1):
            for i in range(5): t=i/4; cs.append(objet('plume',[(s*(Rx*1.06),-.030+.016*i,.020+.012*i),(s*(Rx*1.06+.012),-.012+.018*i,.022+.010*i),(s*(Rx*1.10+.030+.020*i),.050+.030*i,.150+.028*i-.02*i*i*.4),(s*(Rx*1.06+.004),.020+.024*i,.070+.018*i)],[(0,1,2,3)],bord if i%2==0 else X.perle,False)); m=cs[-1].modifiers.new('e','SOLIDIFY'); m.thickness=.006; cs[-1]=maille(cs[-1])
    c=_joint('heaume',cs); c.data.transform(T0); O=[lie(c,A['arm'],'head')]
    if crin: R=random.Random(6); O.append(meches(A,'plumet',[tuple(T0@V((R.gauss(0,.006),R.gauss(0,.006)+.004,h*1.70))) for _ in range(150)],[(R.gauss(0,.18),.75+R.gauss(0,.12),.55) for _ in range(150)],crin,.22,.0085,gravite=.75))
    return O
def cape_m(A,X,mat,bord,haut=1.460,bas=.42,etoile=True,w0=.175,w1=.31):
    O=cape_(A,X,mat,haut,bas,w0,w1,.108,.235,ourlet=bord)
    if etoile: O+=brode(A,O[0],[(0,1.12,2.4),(-.10,.88,1.),(.11,.84,1.),(.0,.70,1.2),(-.14,1.18,.8),(.14,1.20,.8)],.036,X.or_,vers=(0,-1,0))
    return O
def tunique_m(A,X,mat,zc,bord=None,k=.62,bas=.720,col=1.50):
    """tunique à manches courtes et jupe"""
    import tenues
    if tenues.DROIT:   # d'une seule pièce, manches comprises
        B=A['B']; ub={c:(np.array(B['upperarm_'+c][0]),np.array(B['upperarm_'+c][1])) for c in 'lr'}; bras=lambda D:D['upperarm_l']+D['upperarm_r']+D['clavicle_l']+D['clavicle_r']
        O=[peau(A,'tunique',lambda C,D:T_ab2(C,D)|((bras(D)>.4)&(C[:,2]>1.10)),mat,lambda Q:.014+.012*st(np.abs(Q[:,0]),.18,.30),1,.005,[(ub[c][0]*(1-k)+ub[c][1]*k,ub[c][0]-ub[c][1],(lambda s:lambda q:q.x*s>.17)(1 if c=='l' else -1)) for c in 'lr']+[((0,0,col),(0,-.35,-1))],lisse=2,groupes=('helper-tights',))]
        for c in 'lr': e=ub[c][1]-ub[c][0]; e/=np.linalg.norm(e); O.append(bande(A,'galon',ub[c][0]*(1.04-k)+ub[c][1]*(k-.04),e,.026,bord or X.or_,.030,(lambda c:lambda C,D:D['upperarm_'+c]>.5)(c),epais=.006))
        return O+[peau(A,'jupe',lambda C,D:C[:,2]>.45,mt,d,1,.005,[((0,0,z0),(0,0,1)),((0,0,z1),(0,0,-1))],forme=jupe_(zc,.018,.13,9),groupes=('helper-skirt',)) for z0,z1,mt,d in((bas,zc+.02,mat,.022),(bas-.024,bas+.008,bord or X.or_,.025))]
    return manches_(A,mat,k,.020,bord,col)+[peau(A,'tunique',T_ab2,mat,lambda Q:.016+plis(Q,16,.012,(1,1,.45)),1,.007,[((k_*.200,0,1.36),(-k_,0,.10)) for k_ in(1,-1)]+[((0,0,col),(0,-.35,-1))],groupes=('helper-tights',))]+[peau(A,'jupe',lambda C,D:C[:,2]>.45,mt,d,1,.007,[((0,0,z0),(0,0,1)),((0,0,z1),(0,0,-1))],forme=jupe_(zc,.050,.13,9),groupes=('helper-skirt',)) for z0,z1,mt,d in((bas,zc+.02,mat,.022),(bas-.024,bas+.008,bord or X.or_,.025))]
def braies_m(A,X,mat): return [peau(A,'braies',lambda C,D:(jambe_(D)+D['pelvis']>.5)&(C[:,2]<(.60 if tenues.DROIT and mat is X.mailles else .90))&(C[:,2]>.24),mat,lambda Q:.012+.024*st(Q[:,2],.40,.50)*(1-st(Q[:,2],.62,.92))+plis(Q,13,.014,(1,1,.55),3.),1,0,[((0,0,.34),(0,0,1))],groupes=('helper-tights',))]
def peau_m(A,X,jambes=False): return [peau(A,'peau',(lambda C,D:C[:,2]>-1) if jambes else (lambda C,D:(D['head']+D['neck_01']>.3)|(mains_(D)+bras_(D)>.3)),X.chair)]
def fiole_(X,p,mat,e=1.): o=revolution('fiole',[(.001,-.060*e),(.016*e,-.056*e),(.024*e,-.036*e),(.018*e,-.014*e),(.008*e,-.004*e),(.008*e,.012*e),(.011*e,.016*e)],mat,14); o.data.transform(M.Translation(p)); return o
def livre_(X,p,rz_=-62,e=1.): li=_joint('grimoire',[boite('pages',-.052,.052,-.018,.018,-.070,.070,X.perle,.004),boite('plat',-.060,.060,-.026,-.016,-.078,.078,X.cuir,.006),boite('plat2',-.060,.060,.016,.026,-.078,.078,X.cuir,.006),boite('dos',-.064,-.050,-.026,.026,-.078,.078,X.cuir,.006),boite('fermoir',.046,.066,-.030,.030,-.014,.014,X.or_,.004),etoile_((0,-.027,0),(0,-1,0),.030,X.or_)]); return pose_(li,M.Translation(p)@M.Rotation(rad(rz_),4,'Z')@M.Rotation(rad(8),4,'Y')@M.Scale(e,4))
def pose_(o,T_):
    o.data.transform(T_); a=o.data.attributes.get('repos')
    if a: a.data.foreach_set('vector',np.array([v.co for v in o.data.vertices],dtype='f4').ravel())
    return o
SOURCILS=((-.024,-.006),(-.010,-.001),(.008,.002),(.028,-.004))
# ---- l'ouvrier : un jeune novice en robe courte, manches retroussées, tablier et écharpe du camp
def novice(X):
    matieres_mages2(X); X.cheveux=poil_('chatain',(.115,.050,.022)); A=corps_mage(X,.45,.34,ref='soldat',nue=True); zc=A['mes']['zc']; ep=A['mes']['ep']; O=peau_m(A,X)+tunique_m(A,X,X.violet,zc,X.galon2,.55,.600)+braies_m(A,X,X.nuit)+bottes_(A,X,.36,X.cuir,X.cuirn)
    O.append(peau(A,'tablier',lambda C,D:(C[:,2]>.30)&(C[:,1]<-.010),X.ivoirine,.040,1,.010,[((0,0,.560),(0,0,1)),((0,0,zc+.02),(0,0,-1))]+[((k*.130,0,.8),(-k,0,-.06)) for k in(1,-1)],forme=jupe_(zc,.040,.13,9),groupes=('helper-skirt',))); O+=ceinture_m(A,X,zc,.052,False)
    c=peau(A,'echarpe',lambda C,D:(tors_(D)+D['upperarm_l']+D['upperarm_r']>.4)&(C[:,2]>1.28)&(D['head']<.2),X.manteau,lambda Q:.034+plis(Q,16,.022,(1,1,.8),7.),1,.012,[((0,0,1.375),(0,-.35,1),lambda q:q.y<.02),((0,0,1.330),(0,.25,1),lambda q:q.y>=.02),((0,0,1.505),(0,-.55,-1))]+[((k*.215,0,1.40),(-k,0,.30)) for k in(1,-1)],lisse=3,groupes=('helper-tights',)); O.append(c); O+=brode(A,c,[(0,1.415,1.3)],.028,X.or_)+brode(A,c,[(0,1.40,1.6),(-.10,1.40,.8),(.10,1.40,.8)],.028,X.or_,vers=(0,-1,0))
    O.append(lie_(livre_(X,(-.225,-.035,zc-.110)),A['arm'],'pelvis')); O.append(lie(boule_('bourse',(.205,-.070,zc-.090),.050,X.cuirn,(.9,.75,1.15)),A['arm'],'pelvis')); O+=brassards(A,X,.66,.93,X.cuir,.010,X.or_)+tignasse(A,X,520,.060)+visage(A,X)
    O+=bandeau_(A,X,X.bleu,[o for o in O if o.name.startswith('cheveux')]); A['O']=O; return A
# ---- les armes
def epee_runique(X,l=.74,w=.062):
    f=[(-w*.55,.10),(w*.55,.10),(w*.42,l*.60),(w*.52,l*.80),(0,l),(-w*.52,l*.80),(-w*.42,l*.60)]; return _joint('epee',[lame('fer',f,.020,X.argent,.45),tube('gorge',[(0,0,.13),(0,0,l*.74)],.0062,X.rune,res=2),tube('gorge',[(0,.004,.13),(0,.004,l*.74)],.0075,X.rune,res=2),tube('fusee',[(0,0,-.085),(0,0,.080)],lambda u:.0160+.002*sin(u*50),X.violetc,res=3),tube('garde',[(-.105,0,.128),(-.060,0,.098),(0,0,.092),(.060,0,.098),(.105,0,.128)],lambda u:.0130*(1-.35*abs(2*u-1)),X.or_,res=3),boule_('pommeau',(0,0,-.100),.024,X.or_),boule_('gemme',(0,-.016,.095),.015,X.cristal,n=2),boule_('gemme2',(0,.016,.095),.015,X.cristal,n=2)])
def ecu_lune(X,r=.33,nom='bouclier'):
    """un bouclier rond d'argent : bord d'or, une grande étoile à huit branches, un cristal au cœur, des runes autour ; normale +Z, haut +X"""
    b=lambda q:.060*(1-(q/r)**2); O=[revolution('disque',[(r*k,b(r*k)+.004) for k in(1.,.85,.68,.5,.3,.12,.001)],X.peint,48),revolution('dos',[(.001,-.012),(r*.99,-.012),(r,.004)],X.bois,48),revolution('cercle',[(r*.93,b(r*.93)+.004),(r*.95,.026),(r*1.03,.026),(r*1.05,.004),(r*1.02,-.016),(r*.95,-.016)],X.argent,48),tube('filet',[(r*.80*cos(a),r*.80*sin(a),b(r*.80)+.008) for a in np.linspace(0,2*pi,49)[:-1]],.0080,X.or_,ferme=True,res=2)]
    O+=[tube('poignee',[(-.085,0,-.010),(-.070,0,-.058),(.070,0,-.058),(.085,0,-.010)],.014,X.cuirn,res=2),tube('enarme',[(-.060,.150,-.010),(-.055,.150,-.075),(0,.150,-.100),(.055,.150,-.075),(.060,.150,-.010)],.016,X.cuirn,res=2)]     # la poignée, l'énarme
    c=[]; k=8
    for i in range(16): a=pi*i/8; q=r*((.70 if i%4==0 else .52) if i%2==0 else .20); c.append((q*cos(a),q*sin(a),b(q)+.010))
    O+=[objet('etoile',[(0,0,b(0)+.044)]+c,[(0,1+i,1+(i+1)%16) for i in range(16)],X.or_,False),boule_('coeur',(0,0,b(0)+.040),.038,X.cristal,(1,1,.7),3)]
    for i in range(8): a=pi/8+pi*i/4; O.append(rune_((r*.655*cos(a),r*.655*sin(a),b(r*.655)+.006),(0,0,1),.026,X.rune,i,haut=(sin(a),-cos(a),0)))
    return _joint(nom,O)
def hallebarde_(X,l=2.24):
    """hampe sombre, croissant de lune d'argent, pointe de cristal"""
    v=[];k=17
    for i in range(k): a=pi*1.24*(i/(k-1))-pi*.62; e=.052*sin(pi*i/(k-1))**.9+.002; v.append((.018+cos(a)*(.150+e)-.070,l-.330+sin(a)*(.170+e*.6)))
    w=[]
    for i in range(k): a=pi*1.24*(i/(k-1))-pi*.62; e=.052*sin(pi*i/(k-1))**.9+.002; w.append((.018+cos(a)*(.150-e*.7)-.070,l-.330+sin(a)*(.170-e*.4)))
    vs=[(x,s*.010*(j==1),z) for s in(-1,1) for j,L_ in enumerate((v,w)) for x,z in L_]; f=[]
    for o,s in((0,1),(2*k,-1)): f+=[((o+i,o+i+1,o+k+i+1,o+k+i) if s>0 else (o+i,o+k+i,o+k+i+1,o+i+1)) for i in range(k-1)]
    f+=[(k+i,k+i+1,3*k+i+1,3*k+i) for i in range(k-1)]; c=[]; kk=6; zs=((.0,l-.170),(.030,l-.100),(.0,l+.050)); cv=[(zs[1][0]*cos(2*pi*j/kk),zs[1][0]*sin(2*pi*j/kk)*.8,zs[1][1]) for j in range(kk)]+[(0,0,zs[0][1]),(0,0,zs[2][1])]
    O=[tube('hampe',[(0,0,z) for z in np.linspace(.10,l-.16,12)],.0170,X.boisclair,res=3),revolution('talon',[(.001,0),(.012,.05),(.020,.10),(.022,.115),(.017,.13)],X.or_,12),revolution('douille',[(.020,l-.52),(.028,l-.50),(.023,l-.44),(.023,l-.22),(.030,l-.20),(.018,l-.16)],X.or_,16),objet('croissant',vs,f,X.argent,False),objet('pointe',cv,[(j,(j+1)%kk,kk+1) for j in range(kk)]+[((j+1)%kk,j,kk) for j in range(kk)],X.cristal,False),tube('attache',[(0,0,l-.330),(.085,0,l-.330)],.012,X.or_,res=2),tube('poignee',[(0,0,z) for z in np.linspace(.90,1.18,8)],lambda u:.0205+.002*sin(u*60),X.violetc,res=3)]
    for a0,b_ in((.7,.40),(2.6,.34)):   # deux rubans du camp
        g=[[(.022*cos(a0)+(.045*t+.022*sin(t*6+a0))*cos(a0)+e*.020*sin(a0),.022*sin(a0)+(.045*t+.022*sin(t*6+a0))*sin(a0)-e*.020*cos(a0),l-.50-b_*t) for e in(-1,0,1)] for t in np.linspace(0,1,9)]; o=grille('ruban',g,X.bleu,False); m=o.modifiers.new('e','SOLIDIFY'); m.thickness=.005; O.append(maille(o))
    return _joint('lance',O)
def pavois_egide(X):
    """le grand pavois de lumière : cadre d'or, champ du camp, une vitre de cristal en losange, des runes"""
    b,h,w,r=PAV; f=lambda u,y,d=0.:((r+d)*sin(u*w/r),(r+d)*cos(u*w/r)-r); bord=lambda u,s:(b+.20*abs(u)**2.2) if s<0 else (h+.090*(1-abs(u))**1.2-.030); n,m=17,21; U=np.linspace(-1,1,m); G=lambda d,k=1.:[[(bord(u*k,-1)*(1-t)*k+bord(u*k,1)*t*k+(1-k)*(b+h)/2,*f(u*k,0,d)) for u in U] for t in np.linspace(0,1,n)]
    O=[grille('face',G(.012),X.peint,False),grille('dos',[l[::-1] for l in G(-.012)],X.bois,False)]; P=lambda g:[g[0][j] for j in range(m)]+[g[i][-1] for i in range(1,n)]+[g[-1][j] for j in range(m-2,-1,-1)]+[g[i][0] for i in range(n-2,0,-1)]; O+=[tube('cadre',P(G(0)),.0225,X.argent,ferme=True,res=3),tube('filet',P(G(.014,.86)),.0085,X.or_,ferme=True,res=2)]; s=lambda x,y,d=.026:(x,y,(r+d)*cos(y/r)-r); c=(b+h)/2+.02
    L_=[(c+.30,0),(c,.150),(c-.30,0),(c,-.150)]; O.append(objet('losange',[s(x,y,.016) for x,y in L_]+[s(c,0,.075)],[(i,(i+1)%4,4) for i in range(4)][::-1] and [((i+1)%4,i,4) for i in range(4)],X.cristal,False)); O.append(tube('serti',[s(*(np.array(L_[i])*(1-t)+np.array(L_[(i+1)%4])*t),.022) for i in range(4) for t in(0,.33,.66)],.0130,X.or_,ferme=True,res=2))
    for i,(x,y) in enumerate(((c+.33,.170),(c+.33,-.170),(c-.36,.165),(c-.36,-.165),(c+.02,.235),(c+.02,-.235))): p=s(x,y,.014); O.append(rune_(p,(0,sin(y/r),cos(y/r)),.044,X.rune,i,haut=(1,0,0)))
    for x in(c-.30,c+.24): O.append(tube('traverse',[(x,(r-.022)*sin(a),(r-.022)*cos(a)-r) for a in np.linspace(-w/r*.92,w/r*.92,9)],.016,X.cuirn,res=2))
    O.append(tube('poignee',[(-.085,0,-.020),(-.070,0,-.058),(.070,0,-.058),(.085,0,-.020)],.014,X.cuirn,res=2)); return _joint('pavois',O)
def baton_alchimiste(X,l=1.06):
    """un bâton court, une grosse fiole ventrue serrée de cuivre au bout : c'est elle qui explose"""
    O=[tube('manche',[(.010*sin(z*5),0,z) for z in np.linspace(-.03,l-.20,12)],.0200,X.boisclair,res=3),revolution('col',[(.022,l-.25),(.034,l-.235),(.028,l-.200),(.050,l-.180),(.030,l-.165)],X.bronze,18),boule_('fiole',(0,0,l-.080),.100,X.cristal,(1,1,1.05),3),revolution('goulot',[(.040,l+.010),(.034,l+.040),(.048,l+.050),(.040,l+.062),(.001,l+.062)],X.bronze,16)]+[tube('griffe',[(.034*cos(a),.034*sin(a),l-.190),(.098*cos(a),.098*sin(a),l-.130),(.108*cos(a),.108*sin(a),l-.070),(.076*cos(a),.076*sin(a),l+.000)],lambda u:.0100*(1.1-.6*u),X.bronze,res=2) for a in np.linspace(0,2*pi,7)[:-1]]+[tube('grip',[(.010*sin(z*5),0,z) for z in np.linspace(.02,.34,9)],lambda u:.0225+.002*sin(u*50),X.violetc,res=3)]; return _joint('pic',O)
def arc_astral(X):
    """un arc blanc aux pointes d'or, la corde et la flèche de lumière"""
    s=(X.if_,X.cordelette,X.fer,X.bois,X.plume); X.if_,X.cordelette,X.fer,X.plume=X.perle,X.rune,X.cristal,X.rune; O=arc_(X); X.if_,X.cordelette,X.fer,X.bois,X.plume=s; return O
def arbalete_astrale(X):
    s=(X.bois,X.lame,X.cordelette,X.fer); X.bois,X.lame,X.cordelette,X.fer=X.boisclair,X.argent,X.rune,X.cristal; O=arbalete_(X); X.bois,X.lame,X.cordelette,X.fer=s; return O
# ---- le garde runique : cuirasse d'argent, jupe de la robe fendue, épée et écu gravés de runes qui luisent
def garde_runique(X):
    matieres_mages2(X); A=corps_mage(X,.78,.46,ref='soldat'); zc=A['mes']['zc']; O=peau_m(A,X)+tunique_m(A,X,X.violet,zc,X.or_,.92,.640,1.50)+braies_m(A,X,X.nuit)+bottes_(A,X,.38,X.violetc,X.argent)+cuirasse_m(A,X); O+=[peau(A,'pagne',lambda C,D:(C[:,2]>.36)&(np.abs(C[:,0])<.110),X.manteau,.036,1,.008,[((0,0,.480),(0,0,1)),((0,0,zc+.01),(0,0,-1))],forme=jupe_(zc,.040,.13,7,.42),groupes=('helper-skirt',)),peau(A,'galon-pagne',lambda C,D:(C[:,2]>.36)&(np.abs(C[:,0])<.110),X.or_,.040,1,.008,[((0,0,.462),(0,0,1)),((0,0,.492),(0,0,-1))],forme=jupe_(zc,.040,.13,7,.42),groupes=('helper-skirt',))]
    O+=[peau(A,'tassette',lambda C,D:(C[:,2]>.5)&(np.abs(C[:,0])>.100),X.argent,.036,1,.010,[((0,0,.830),(0,0,1)),((0,0,zc+.01),(0,0,-1))],forme=jupe_(zc,.012,.12,7),groupes=('helper-skirt',))]+ceinture_m(A,X,zc,.056)+plaques_m(A,X)+cape_m(A,X,X.manteau,X.or_,bas=.50)+heaume_m(A,X,crin=X.crin)+visage(A,X,SOURCILS); A['outils']={'epee':epee_runique(X),'bouclier':ecu_lune(X)}; A['O']=O; return A
# ---- le hallebardier : longue robe serrée sous une cuirasse courte, capuche, croissant d'argent
def hallebardier(X):
    matieres_mages2(X); A=corps_mage(X,.70,.42,ref='soldat'); zc=A['mes']['zc']; ep=A['mes']['ep']; O=peau_m(A,X,True)+corsage_(A,X.manteau,zc,ep); r,G,bas=robe_longue(A,X,X.manteau,X.or_,zc,.110,14,.040,.20,filet=False); O+=r+pan_(A,X,G,bas,zc,X.ivoirine,.070,.30)+cuirasse_m(A,X,signe=True)+ceinture_m(A,X,zc,.050)+manches_(A,X.manteau,.95,.020,None,1.50)+plaques_m(A,X)+capuche_(A,X,X.violet,X.or_,leve=.016)+visage(A,X,SOURCILS)
    q=mesures_tete(A); d=_joint('diademe',[tube('d',[((q['x']+.010)*cos(a),(q['ry']+.012)*sin(a),0) for a in np.linspace(pi,2*pi,21)],.0085,X.argent,res=2),boule_('gemme',(0,-q['ry']-.018,.006),.017,X.cristal,(1,.6,1.2),3)]); d.data.transform(M.Translation((0,q['cy'],q['yeux']+.046))); O.append(lie(d,A['arm'],'head')); O+=barbe_(A,X,420,.034); O+=bottes_(A,X,.20,X.violetc); A['outils']={'lance':hallebarde_(X)}; A['O']=O; return A
# ---- l'arcaniste : arbalète de lumière, manteau long ouvert, tricorne pointu
def arcaniste(X):
    matieres_mages2(X); X.cheveux=poil_('roux',(.200,.062,.018)); A=corps_mage(X,.55,.40,ref='soldat',nue=True); zc=A['mes']['zc']; ep=A['mes']['ep']; O=peau_m(A,X)+tunique_m(A,X,X.violet,zc,X.or_,.95,.560)+braies_m(A,X,X.nuit)+bottes_(A,X,.40,X.cuirn,X.violetc)+[peau(A,'gilet',T_ab2,X.manteau,lambda Q:.030+plis(Q,14,.010,(1,1,.5)),1,.010,[((k*.180,0,1.36),(-k,0,.10)) for k in(1,-1)]+[((0,0,1.485),(0,-.55,-1))],lisse=1,groupes=('helper-tights',)),peau(A,'basque',lambda C,D:C[:,2]>.5,X.manteau,.034,1,.010,[((0,0,.700),(0,0,1)),((0,0,zc+.02),(0,0,-1)),],forme=jupe_(zc,.040,.15,8),groupes=('helper-skirt',)),peau(A,'galon',lambda C,D:C[:,2]>.5,X.or_,.038,1,.010,[((0,0,.684),(0,0,1)),((0,0,.712),(0,0,-1))],forme=jupe_(zc,.040,.15,8),groupes=('helper-skirt',))]
    O+=ceinture_m(A,X,zc,.056)+brassards(A,X,.36,.94,X.violetc,.013,X.or_)+[bande(A,'bandouliere',(0,0,1.235),(-.72,0,.69),.056,X.cuir,.048,lambda C,D:(tors_(D)>.5)&(C[:,2]>1.0)&(C[:,2]<1.40),epais=.010)]; bv=arbre(O[-1])
    for i in range(4): x=-.075+.050*i; p=np.array(sur(bv,[(x,0,1.235+x*1.04)],.016)[0]); O.append(lie(fiole_(X,tuple(p+P3(0,0,-.010)),(X.cristal,X.turquoise_)[i%2],.95),A['arm'],'spine_02'))
    O+=chapeau_(A,X,X.manteau,X.or_,.29,.215,.42)+cheveux_(A,X,X.cheveux,420,.090)+barbe_(A,X,420,.050)+visage(A,X,SOURCILS); A['outils']=arbalete_astrale(X); A['O']=O; return A
# ---- la guérisseuse : robe blanche et lumière
def guerisseuse(X):
    matieres_mages2(X); X.cheveux=poil_('argente',(.46,.43,.42)); X.chair=chair('chair_f',(.60,.345,.225)); A=corps_mage(X,.50,.40,'female',1.10,ref='magicienne'); vis='vis' in A; zc=A['mes']['zc']; ep=A['mes']['ep']; q=mesures_tete(A); P=A['P']; vis or levres(X.chair,(P[A['I']['helper-upper-teeth'],2].min()+P[A['I']['helper-lower-teeth'],2].max())/2)
    O=peau_m(A,X,True)+corsage_(A,X.ivoirine,zc,ep,.014,.050); r,G,bas=robe_longue(A,X,X.ivoirine,X.galon2,zc,.050,18,.044,.24,.014); O+=r+pan_(A,X,G,bas,zc,X.manteau,.062,.24)+ceinture_m(A,X,zc,.034)+manches_larges(A,X,X.ivoirine,X.or_,evase=.100)+mantelet_(A,X,ep,bas=.120)+cape_m(A,X,X.ivoirine,X.or_,ep+.02,.26,False,.150,.27)
    y,cy,zt=q['yeux'],q['cy'],q['zt']; f=4 if os.environ.get('PORTRAIT') else 1; z_=lambda C:(C[:,2]>y+.050)|((C[:,1]>cy-.030)&(C[:,2]>y-.055))|((C[:,1]>cy+.030)&(C[:,2]>y-.110))
    if vis: O+=visages.coiffure(A,poil_('jais',(.016,.013,.014)))+visages.lien_ref(A,X.or_)
    else: O.append(peau(A,'calotte',lambda C,D:(D['head']>.8)&z_(C),X.cheveux,.007,lisse=2)); O[-1].data.attributes.new('teinte','FLOAT','POINT').data.foreach_set('value',np.full(len(O[-1].data.vertices),.35,dtype='f4'))
    p,nn=crane(A,900*f if not vis else 1,z_,2); s=np.sign(p[:,0])+(p[:,0]==0); hx=np.abs(p[:,0])/q['x']; d=np.stack([s*(.95-.55*hx),.42+.35*(p[:,1]>cy),-.25-1.05*hx],1); d-=nn*(d*nn).sum(1,keepdims=True); d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-6)
    if not vis: O.append(meches(A,'cheveux',p+nn*.006,d+nn*.16,X.cheveux,.092,.0085/f**.45,gravite=.62,fou=.030,racine=.25)); R=random.Random(8); ra=[(max(-.095,min(.095,R.gauss(0,.052))),cy+q['ry']*(.78+.40*R.random()),y+.04-.13*R.random()) for _ in range(460*f)]; O.append(meches(A,'chute',ra,[(p_[0]*.6+R.gauss(0,.025),.42+R.gauss(0,.03),-1) for p_ in ra],X.cheveux,.40,.0098/f**.45,gravite=.30,graine=6,fou=.022,racine=.3))
    t,cs=cercle_or(A,X,X.or_,[o for o in O if o.name.startswith('cheveux')] if vis else None,z=.064,penche=-9,gemme=X.cristal)   # une couronne d'étoiles : elle se dresse derrière la tête
    for i,a in enumerate(np.linspace(.12,pi-.12,9)): k=1.22 if i==4 else 1.; r=t.rayon(a,.066,.005); p=P3(cos(a)*r,sin(a)*r,.066); d=nzv(P3(cos(a)*.95,.34,.30+.95*sin(a))); L_=.088*k+.030*sin(a); cs+=[tube('rayon',[tuple(p),tuple(p+d*L_*.55),tuple(p+d*L_)],lambda u:.0034*(1-.45*u),X.or_,res=2),etoile_(tuple(p+d*(L_+.014*k)),(0,-1,.25),.017*k,X.or_,ep=.005)]
    O+=[lie(o,A['arm'],'head') for o in t.pose([maille(o) for o in cs])]; O+=visage(A,X,((-.024,-.004),(-.010,.0035),(.008,.0065),(.030,-.004)),.0026,1.05); A['outils']={'trident':baton_cristal(X,1.90)}; A['O']=O; return A
# ---- le porte-égide : lourde armure d'argent, pavois de cristal
def porte_egide(X):
    matieres_mages2(X); A=corps_mage(X,.95,.60,ref='soldat',nue=True); zc=A['mes']['zc']; O=peau_m(A,X)+tunique_m(A,X,X.manteau,zc,X.or_,.92,.560)+braies_m(A,X,X.mailles)+cuirasse_m(A,X)+ceinture_m(A,X,zc,.066); O+=[peau(A,'faude',lambda C,D:C[:,2]>.5,X.argent,d,1,.010,[((0,0,z0),(0,0,1)),((0,0,z1),(0,0,-1))],forme=jupe_(zc,.0,.11),groupes=('helper-skirt',)) for z0,z1,d in((.930,1.030,.034),(.860,.950,.044),(.790,.880,.052))]
    O+=plaques_m(A,X); from cavaliers import plaques_jambes; ac=X.acier; X.acier=X.argent; O+=plaques_jambes(A,X); X.acier=ac; O+=heaume_m(A,X,ailes=True,croissant=True)+barbe_(A,X,420,.040)+visage(A,X,SOURCILS)+cape_m(A,X,X.violet,X.or_,bas=.46); A['outils']={'epee':epee_runique(X,.60,.074),'pavois':pavois_egide(X)}; A['O']=O; return A
# ---- l'apprenti : un gamin en robe trop grande, bonnet mou, il lance des boules d'étoile à la fronde
def apprenti(X):
    matieres_mages2(X); X.cheveux=poil_('blond',(.36,.20,.070)); X.chair=chair('chair_f',(.60,.345,.225)); A=corps_mage(X,.36,.28,'female',1.10,ref='magicienne'); zc=A['mes']['zc']; ep=A['mes']['ep']; O=peau_m(A,X)+tunique_m(A,X,X.manteau,zc,X.or_,.70,.560)+braies_m(A,X,X.ivoirine)+bottes_(A,X,.30,X.cuir)+ceinture_m(A,X,zc,.040,False)+[bande(A,'bandouliere',(0,0,1.300),(.80,0,.60),.046,X.cuir,.034,lambda C,D:(tors_(D)+D['upperarm_l']+D['upperarm_r']>.40)&(C[:,2]>.98)&(np.abs(C[:,0])<.21),epais=.010)]
    s=_joint('besace',[boule_('sac',(0,0,0),.100,X.violetc,(.62,1.05,1.0),3),boule_('rabat',(.010,.012,.030),.103,X.cuirn,(.62,.92,.66),3),etoile_((.074,0,-.020),(1,0,0),.034,X.or_)]+[boule_('orbe',(x,y,.084+z),.031,X.cristal,n=2) for x,y,z in((-.01,-.05,0),(.018,-.075,-.012),(-.02,-.02,.004))]); s.data.transform(M.Translation((.235,.005,zc-.125))); O.append(lie(s,A['arm'],'pelvis'))
    c=peau(A,'col',lambda C,D:(tors_(D)>.4)&(C[:,2]>1.30)&(D['head']<.2),X.violet,lambda Q:.032+plis(Q,16,.018,(1,1,.8),7.),1,.012,[((0,0,1.400),(0,-.35,1),lambda q:q.y<.02),((0,0,1.360),(0,.25,1),lambda q:q.y>=.02),((0,0,1.510),(0,-.55,-1))]+[((k*.180,0,1.40),(-k,0,.30)) for k in(1,-1)],lisse=3,groupes=('helper-tights',)); O.append(c)
    O+=brassards(A,X,.70,.94,X.violetc,.010,X.or_)+tignasse(A,X,420,.060,.05); O+=chapeau_(A,X,X.violet,X.or_,.34,.150,.95,-20)+visage(A,X); X.pierre_=X.cristal; A['outils']=fronde_(X); A['O']=O; return A
# ---- l'alchimiste : tablier de cuir, masque à bec et loupes, fioles partout ; sa grosse fiole explose contre les murs
def alchimiste(X):
    matieres_mages2(X); X.cheveux=X.gris; A=corps_mage(X,.62,.62,ref='mage'); zc=A['mes']['zc']; ep=A['mes']['ep']; q=mesures_tete(A); q['x']=.080 if 'vis' in A else q['x']; arm=A['arm']; O=peau_m(A,X)+tunique_m(A,X,X.violet,zc,X.galon2,.95,.600)+braies_m(A,X,X.nuit)+bottes_(A,X,.38,X.cuirn,X.cuir)
    O.append(peau(A,'bavette',lambda C,D:T_ab2(C,D)&(C[:,1]<.02),X.cuir,.036,1,.012,[((k*.150,0,1.2),(-k,0,-.16)) for k in(1,-1)]+[((0,0,1.385),(0,0,-1))],lisse=2,groupes=('helper-tights',))); O.append(peau(A,'tablier',lambda C,D:(C[:,2]>.30)&(C[:,1]<-.010),X.cuir,.044,1,.012,[((0,0,.520),(0,0,1)),((0,0,zc+.02),(0,0,-1))]+[((k*.145,0,.8),(-k,0,-.06)) for k in(1,-1)],forme=jupe_(zc,.040,.13,8),groupes=('helper-skirt',)))
    O+=ceinture_m(A,X,zc,.058,False)+mantelet_(A,X,ep,bas=.105); cz=(X.cristal,X.turquoise_,cristal_('ambre2',(.95,.45,.05),.8),cristal_('rouge',(.80,.06,.12),.8))
    for i,x in enumerate((-.215,-.165,-.110,.110,.165,.215)): y=_devant(O[-3] if 0 else [o for o in O if o.name.startswith('ceinture')][0],zc+.01,x,.05)-.022; O.append(lie(fiole_(X,(x,y,zc-.030),cz[i%4],1.35),arm,'pelvis'))
    # au dos, un alambic de cuivre et son ballon
    a=_joint('alambic',[revolution('cuve',[(.001,-.140),(.075,-.140),(.095,-.110),(.100,-.020),(.085,.040),(.040,.075),(.022,.095),(.001,.095)],X.bronze,24),boule_('ballon',(.105,-.010,.045),.055,cz[2],n=3),tube('serpentin',[(0,0,.090),(.020,0,.150),(.070,-.004,.165),(.105,-.010,.130),(.105,-.010,.095)],.0095,X.bronze,res=2)]+[revolution('cercle',[(r,z-.010),(r+.008,z),(r,z+.010)],X.or_,24) for r,z in((.096,-.095),(.100,-.030))]); a.data.transform(M.Translation((-.030,.225,1.225))@M.Rotation(rad(6),4,'X')); O.append(lie(a,arm,'spine_03')); O.append(peau(A,'gants',lambda C,D:mains_(D)>.30,X.cuirn,.0060,1)); O+=brassards(A,X,.40,.95,X.violetc,.014,X.bronze)
    O+=(visages.barbe_ref(A,X.gris,long_=.55) if 'vis' in A else barbe_longue(A,X,X.gris,.10,520))+cheveux_(A,X,X.gris,460,.090); bo=calotte_(A,X,X.manteau,.056,-15,bord=X.or_); O+=bo+lunettes_(A,X,X.cuirn,X.bronze,X.cristal,.060,-8,dessous=bo)
    O+=visage(A,X); A['outils']={'pic':baton_alchimiste(X)}; A['O']=O; return A
# ---- le golem : des blocs de pierre taillée que des runes tiennent ensemble
def golem(X):
    matieres_mages2(X); X.roc=pierre_golem(); A=anatomie(1.,1.,.2,details=[('torso/measure-shoulder-dist-incr',1.3),('torso/torso-scale-depth-incr',.8),('torso/torso-vshape-incr',1.)]); grossir(A,'head',1.0); [grossir(A,'hand_'+c,1.5) for c in 'lr']; squelette(A); B=A['B']; arm=A['arm']; O=[]; R=random.Random(12)
    O.append(peau(A,'ame',lambda C,D:D['head']<.30,X.rune2,-.004,1))      # sous la pierre, la lumière ; pas sous la tête : la bouche du modèle y dépassait
    def bloc(os_,c,t,rot_=(0,0,0),n=0,ta=.16,runes=()):
        """un bloc équarri aux arêtes cassées, centré en c, de taille t"""
        import bmesh; me=bpy.data.meshes.new('bloc'); bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1.); bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=3,use_grid_fill=True)
        for v in bm.verts:
            p=v.co; k=sum(abs(abs(x)-.5)<1e-4 for x in p); f=1-(.0 if k<2 else ta*.35 if k==2 else ta*.62); v.co=V((p.x*f*t[0]+R.uniform(-1,1)*.018*t[0],p.y*f*t[1]+R.uniform(-1,1)*.018*t[1],p.z*f*t[2]+R.uniform(-1,1)*.018*t[2]))
        bm.to_mesh(me); bm.free(); o=bpy.data.objects.new('bloc',me); bpy.context.scene.collection.objects.link(o); me.materials.append(X.roc); T_=M.Translation(tuple(c))@M(np.block([[np.array(rot_ if np.ndim(rot_)==2 else np.eye(3)),np.zeros((3,1))],[np.zeros((1,3)),np.ones((1,1))]]).tolist()); 
        b=o.modifiers.new('b','BEVEL'); b.width=min(t)*.05; b.segments=2; o=maille(o); L_=[o]
        for i,(p,nn,r) in enumerate(runes): L_.append(rune_(np.array(p)*np.array(t)*.5,nn,r,X.rune,i+n))
        o=_joint('bloc',L_); o.data.transform(T_); a=o.data.attributes.get('repos') or o.data.attributes.new('repos','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.array([v.co for v in o.data.vertices],dtype='f4').ravel()); O.append(lie_(o,arm,os_)); return o
    def os3(n):   # un repère le long de l'os : Z le long, X de côté
        a,b=np.array(B[n][0]),np.array(B[n][1]); z=nzv(b-a); x=nzv(P3(1,0,0)-z*z[0]) if abs(z[0])<.9 else nzv(P3(0,-1,0)-z*(-z[1])); y=np.cross(z,x); return a,b,np.stack([x,y,z],1),np.linalg.norm(b-a)
    J=lambda n:np.array(B[n][0]); sp1,sp2,sp3,ne,he=J('spine_01'),J('spine_02'),J('spine_03'),J('neck_01'),J('head'); f=(0,-1,0)
    bloc('pelvis',J('pelvis')+P3(0,.005,.015),(.40,.27,.20),runes=[((0,-1,0),f,.050)]); bloc('spine_01',(sp1+sp2)/2+P3(0,-.005,.0),(.36,.26,.17),n=1); bloc('spine_02',(sp2+sp3)/2+P3(0,-.010,.02),(.50,.32,.19),n=2)
    c3=(sp3+ne)/2+P3(0,-.010,-.005); bloc('spine_03',c3,(.66,.40,.31),ta=.24,runes=[((-.55,-1,.1),f,.055),((.55,-1,.1),f,.055),((-.5,1,.1),(0,1,0),.070),((.5,1,.1),(0,1,0),.070)]); O.append(lie(boule_('coeur',tuple(c3+P3(0,-.205,-.010)),.078,X.cristal,(1,.55,1),3),arm,'spine_03')); O.append(lie(maille(tube('serti',[tuple(c3+P3(.092*cos(a),-.208,-.010+.092*sin(a))) for a in np.linspace(0,2*pi,25)[:-1]],.0160,X.or_,ferme=True,res=2)),arm,'spine_03'))
    hc=he+P3(0,-.030,.105); bloc('head',hc,(.215,.235,.215),ta=.26); bloc('head',hc+P3(0,-.095,.045),(.225,.080,.058)); bloc('head',hc+P3(0,-.075,-.085),(.180,.140,.070)); [O.append(lie(boule_('oeil',tuple(hc+P3(s*.052,-.122,.002)),.0225,X.rune,(1.3,.6,.75),2),arm,'head')) for s in(-1,1)]; bloc('neck_01',ne+P3(0,-.005,.03),(.17,.17,.12))
    for c,s in(('l',1),('r',-1)):
        a,b,Rm,l=os3('upperarm_'+c); bloc('upperarm_'+c,a+(b-a)*.10+P3(s*.020,0,.035),(.27,.29,.25),Rm,ta=.30,n=s,runes=[((s,0,.0),(s,0,0),.050)] if 0 else []); bloc('upperarm_'+c,a+(b-a)*.66,(.165,.175,l*.52),Rm); a,b,Rm,l=os3('lowerarm_'+c); bloc('lowerarm_'+c,a+(b-a)*.30,(.190,.200,l*.42),Rm); o=bloc('lowerarm_'+c,a+(b-a)*.76,(.235,.245,l*.46),Rm,ta=.22)
        g=(lambda c:lambda C,D:D['lowerarm_'+c]+D['hand_'+c]>.5)(c); a2,b2,Rh,lh=os3('hand_'+c); bloc('hand_'+c,a2+(b2-a2)*.62,(.150,.085,lh*1.15),Rh,ta=.20)
        for d in('index','middle','ring','pinky','thumb'):
            for i in(1,2,3): a3,b3,Rd,ld=os3(f'{d}_0{i}_{c}'); bloc(f'{d}_0{i}_{c}',(a3+b3)/2,(.044,.044,ld*1.02),Rd,ta=.25)
        a,b,Rm,l=os3('thigh_'+c); bloc('thigh_'+c,a+(b-a)*.40,(.215,.235,l*.62),Rm,ta=.22); bloc('thigh_'+c,a+(b-a)*.86,(.180,.200,l*.22),Rm); a,b,Rm,l=os3('calf_'+c); bloc('calf_'+c,a+(b-a)*.03+P3(0,-.040,0),(.165,.110,.150),Rm); bloc('calf_'+c,a+(b-a)*.40,(.205,.225,l*.52),Rm,ta=.22); bloc('calf_'+c,a+(b-a)*.82,(.230,.250,l*.30),Rm); af=J('foot_'+c); bloc('foot_'+c,P3(af[0],af[1]-.060,.058),(.205,.330,.112),ta=.20)
    # le pagne du camp, noué sur la pierre ; les anneaux d'or aux poignets
    zc=float(sp1[2])+.010; O.append(peau(A,'pagne',lambda C,D:(C[:,2]>.36)&(np.abs(C[:,0])<.190),X.manteau,.085,1,.010,[((0,0,.470),(0,0,1)),((0,0,zc+.02),(0,0,-1)),((-.128,0,0),(1,0,0)),((.128,0,0),(-1,0,0))],forme=jupe_(zc,.040,.10,7,.42),groupes=('helper-skirt',))); O.append(peau(A,'galon-pagne',lambda C,D:(C[:,2]>.36)&(np.abs(C[:,0])<.190),X.or_,.089,1,.010,[((0,0,.448),(0,0,1)),((0,0,.485),(0,0,-1)),((-.131,0,0),(1,0,0)),((.131,0,0),(-1,0,0))],forme=jupe_(zc,.040,.10,7,.42),groupes=('helper-skirt',)))
    ce=[tube('ceinture',[(.226*cos(a),.004+.176*sin(a),zc+.012) for a in np.linspace(0,2*pi,41)[:-1]],.030,X.bleu,ferme=True,res=2),tube('filet',[(.240*cos(a),.004+.190*sin(a),zc+.012) for a in np.linspace(0,2*pi,41)[:-1]],.0095,X.or_,ferme=True,res=2)]; O.append(lie(_joint('ceinture',ce),arm,'pelvis')); A['outils']={'epee':marteau_astral(X)}; A['O']=O; return A
def pierre_golem():
    """une pierre claire et bleutée, mouchetée, les arêtes usées plus pâles, du lichen doré dans les creux"""
    m,t,p=nt('roc'); n=bruitr(t,5,5,rug=.65); k=ramp(t,n,[(.28,(.120,.125,.165)),(.50,(.250,.255,.305)),(.75,(.400,.400,.440))]); k=mixc(t,plage(t,bruitr(t,60,3),.45,.70,0,.45),k,(.10,.10,.14)); k=usure(t,k,(.62,.62,.66),.75); k=mixc(t,plage(t,bruitr(t,3.4,3),.56,.70,0,.55),k,(.23,.19,.070)); k=dessus(t,k,(.50,.50,.54),.35); L(t,creuse(t,k,.05,.85,(.020,.022,.045)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.78; relief(t,p,(n,.45,.010),(bruitr(t,38,4),.40,.004),(plage(t,cellules(t,9,'DISTANCE_TO_EDGE'),0,.035,0,1),.35,.004)); return m
def marteau_astral(X,l=1.00):
    """un maillet de pierre cerclé d'or, un cristal pris dedans"""
    O=[tube('manche',[(0,0,z) for z in np.linspace(-.16,l-.05,8)],.030,X.boisclair,res=4),boite('masse',-.190,.190,-.130,.130,l-.16,l+.13,X.roc,.035),boite('frette',-.200,-.150,-.140,.140,l-.17,l+.14,X.or_,.015),boite('frette',.150,.200,-.140,.140,l-.17,l+.14,X.or_,.015),boule_('pommeau',(0,0,-.18),.045,X.or_),boule_('coeur',(0,-.120,l-.015),.075,X.cristal,(1,.55,1),3),boule_('coeur',(0,.120,l-.015),.075,X.cristal,(1,.55,1),3),tube('grip',[(0,0,z) for z in np.linspace(-.10,.20,8)],.034,X.violetc,res=3)]; return _joint('epee',O)
