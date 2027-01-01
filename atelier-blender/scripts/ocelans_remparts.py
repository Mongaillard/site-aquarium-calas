# ocelans_remparts.py : les murs, portails et tours des Océlans : pierre moussue en talus, bandeau rouge aux clés claires, créneaux de grosses pierres, tentures au soleil ;
# tours d'angle sous leur toit de palmes, nœuds où brûle un feu, portail de rondins liés gardé par deux serpents. remparts.py l'ajoute à ses PEUPLES : `ocelans_remparts.ajoute(globals())`.
# Mêmes pièces, même repère (voir son en-tête).
import ocelans_bat as OB   # d'abord lui : il charge ocelans_bat2 à sa fin
from ocelans_bat2 import *
HAUT=3.20; EP=.46; N_=.98; VUE=sin(ELEV)
ZB=1.78; ZC=2.42; ZT=2.60          # le haut du talus, celui du bandeau rouge, le chemin de ronde
def ajoute(g):
    globals().update(battant=g['battant'],deux=g['deux'],quatre=g['quatre'])
    g['PEUPLES'].update(ocelan=dict(dossier='ocelans/',matieres=matieres_oce,module=oce_module,joint=oce_joint,tourelle=oce_tourelle,tour_porte=oce_tour_porte,porte=oce_porte,vantail=oce_vantail,tour=oce_tour))
def parois(x0,x1,y0,y1,z0,z1,rangs=4,lb=.58,ep=.34,g=1,saute=None):
    """les deux faces d'un mur, du bas (à y0 du milieu) au haut (à y1) : des rangs aux joints décalés, les bouts droits"""
    R=R_(g); B=[]
    for s in(-1,1):
        Z=rangs_(z0,z1,rangs,R)
        for r in range(rangs):
            n=max(1,round((x1-x0)/(lb*R.uniform(.85,1.2)))); X_=np.linspace(x0,x1,n+1); X_[1:-1]+=R.uniform(-.22,.22,n-1)*(x1-x0)/n; ya,yb=[y0+(y1-y0)*(z-z0)/(z1-z0) for z in(Z[r],Z[r+1])]
            for i in range(n):
                q=np.array([(X_[i],-ya,Z[r]),(X_[i+1],-ya,Z[r]),(X_[i+1],-ya+ep,Z[r]),(X_[i],-ya+ep,Z[r]),(X_[i],-yb,Z[r+1]),(X_[i+1],-yb,Z[r+1]),(X_[i+1],-yb+ep,Z[r+1]),(X_[i],-yb+ep,Z[r+1])]); q=q if s<0 else (q*(-1,-1,1)+(x0+x1,0,0))
                if not(saute and saute(q.mean(0))): B.append(q)
    return B
def rouge_(x0,x1,g):
    """le bandeau peint aux clés claires, sa corniche, le chemin de ronde et ses créneaux"""
    l=x1-x0; m=(x0+x1)/2; O=blocs_o(parois(x0,x1,.445,.425,ZB+.10,ZC,1,.95,.30,g),g,.022,ROUGE_P,.13,mousse=.10,peint=.98,joint=.006)+blocs_o(parois(x0,x1,.525,.525,ZB-.04,ZB+.11,1,.62,.34,g+1)+parois(x0,x1,.54,.54,ZC,ZT,1,.66,.40,g+2),g+1,.030,DALLE*1.06,mousse=.44)
    n=max(1,round(l/.68)); O+=[q for a in(0,pi) for q in ici(grecque_o(l-.12,.36,n,.05,X.stuc),(m,-.435 if a==0 else .435,ZB+.155),a)] if l>.4 else []
    O+=blocs_o(dalles_o(x0+.01,x1-.01,-.24,.24,ZT-.03,.10,.46,g+3),g+3,.025,DALLE*.9,mousse=.5); k=max(1,round(l/.54)); B=[]
    for s in(-1,1):
        for i in range(k): u=x0+l*(i+.5)/k; h=(.60,.40)[(i+(s>0))%2]; a=(.215,.155)[(i+(s>0))%2]; y=s*.42; B.append([(u-a,y-.12,ZT-.01),(u+a,y-.12,ZT-.01),(u+a,y+.12,ZT-.01),(u-a,y+.12,ZT-.01),(u-a*.78,y-.095,ZT+h),(u+a*.78,y-.095,ZT+h),(u+a*.78,y+.095,ZT+h),(u-a*.78,y+.095,ZT+h)])
    return O+blocs_o(B,g+4,.042,DALLE,mousse=.45)
def oce_corps(x0,x1,g=1): return [boite('ame',x0,x1,-.34,.34,0,ZT-.06,X.joint,0)]+blocs_o(parois(x0,x1,.62,.46,0,ZB-.02,4,.60,.34,g),g,.045,PIERRE*.92,mousse=lambda c:.88-.26*c[2])+rouge_(x0,x1,g+5)
def bout_(x,s,g):
    """le bout d'un pan (s : de quel côté il regarde) : l'âme fermée de moellons"""
    return blocs_o([pv(*sorted((x-s*.32,x+s*.055)),y0,y1,z0,z1) for k,(z0,z1) in enumerate(zip((0,.46,.92,1.36,1.78,2.12),(.46,.92,1.36,1.78,2.12,ZT-.05))) for y0,y1 in((-.36,(-.05,.10)[k%2]),((-.05,.10)[k%2],.36))],g,.04,PIERRE*.92,mousse=lambda c:.85-.25*c[2])
def oce_montant(x,g=1):
    """tous les pans : un contrefort de grosses pierres et son masque sculpté, un créneau plus haut"""
    def f():
        B=[]; Z=[0,.62,1.18,1.70,2.12,2.46]
        for i in range(5): a,b=[.86-.20*z/2.46 for z in(Z[i],Z[i+1])]; w=.25-.02*i; B.append([(-w,-a,Z[i]),(w,-a,Z[i]),(w,-.30,Z[i]),(-w,-.30,Z[i]),(-w+.012,-b,Z[i+1]),(w-.012,-b,Z[i+1]),(w-.012,-.30,Z[i+1]),(-w+.012,-.30,Z[i+1])])
        v=pierre_('visage',.0140); eclaircit(v,(1.12,1.05,.97)); return blocs_o(B,g,.045,DALLE*.95,mousse=lambda c:.80-.25*c[2])+blocs_o([pv(-.30,.30,-.74,-.28,2.46,2.62),[(-.23,-.68,2.62),(.23,-.68,2.62),(.23,-.26,2.62),(-.23,-.26,2.62),(-.16,-.62,3.32),(.16,-.62,3.32),(.16,-.32,3.32),(-.16,-.32,3.32)]],g+1,.045,DALLE*1.05,mousse=.45)+ici([v],(0,-.77,1.92),0,1.10)
    return ici(deux(f),(x,0,0))
def oce_ban(x,l=.62,h=1.30,g=0): return ici(penche(tenture_o(l,h,.15,True,g+3,.025,.17,r=.036,bout=.12),(0,0,0),'X',-.075),(x,-.60,ZC-.02))
def oce_fente(x,z=1.18,g=1):
    """une meurtrière en T, comme aux palais de la jungle"""
    y=-.46-.16*(1-z/ZB); return ici(blocs_o([pv(-.30,-.10,-.05,.10,-.40,.12),pv(.10,.30,-.05,.10,-.40,.12),pv(-.34,.34,-.07,.10,.30,.48),pv(-.34,-.20,-.05,.10,.12,.30),pv(.20,.34,-.05,.10,.12,.30)],g,.025,DALLE*1.08,mousse=.35)+[boite('fenteo',-.11,.11,-.012,.05,-.40,.14,X.noir,0),boite('fenteo',-.21,.21,-.012,.05,.12,.31,X.noir,0)],(x,y-.01,z))
def eboulis(c,w,y,n,g):
    R=R_(g); B=[]
    for i in range(n): a=R.uniform(0,pi); s=R.uniform(.11,.22,3); p=(c+R.uniform(-w,w),y+R.uniform(-.28,.28),0); B+=tourne_([pv(-s[0],s[0],-s[1],s[1],-.03,s[2]*1.3)],a,p)
    return blocs_o(B,g,.05,mousse=.45)
def oce_module(l,v,e):
    a,b=-l/2,l/2; g=int(v*13+l*7)+500
    if e==2:   # les premiers rangs, le cordeau, les réserves
        c=l*(.12 if v%2 else -.10); O=blocs_o(parois(a,b,.62,.58,0,.46,1,.60,.34,g)+parois(a,b,.58,.555,.46,.84,1,.55,.34,g+1,lambda q:(q[0]>c) if v%2 else (q[0]<c)),g,.045,mousse=.25)+[boite('ame',a,b,-.32,.32,0,.40,X.sol_nu,0)]+[q for s in(-1,1) for q in perche((a+.12,s*.80,0),(a+.12,s*.80,1.15),.045,X.boisb_)]+[tube('cord',[(a,s*.80,.98),(0,s*.80,.94),(b,s*.80,.98)],.016,X.corde,res=2) for s in(-1,1)]
        return O+(tas_bambous((.05,-1.22,0),0.,min(1.7,l*.6),4,g) if v%2 else tas_pierres((.02,-1.26,0),.05,5,.72,g))
    if e==3:   # le talus monté, l'échafaud de bambou
        O=[boite('ame',a,b,-.32,.32,0,ZB-.12,X.sol_nu,0)]+blocs_o(parois(a,b,.62,.46,0,ZB-.02,4,.60,.34,g,lambda q:q[2]>1.45 and abs(q[0]-l*(.18 if v%2 else -.18))<l*.20),g,.045,PIERRE*.95,mousse=.22)+echafaud_o(-l*.32,l*.32,-.62,1.55,2,-1,g)
        return O+[q for x in(-l*.30,l*.30) for q in bambou((x,.80,0),(x+.02,.80,2.35),.042,.45)]+[q for z in(1.2,2.05) for q in bambou((a+.10,.80,z),(b-.10,.80,z),.036,.45)]
    if e==1:   # la brèche : le mur tombé en escalier, le blocage de terre et de moellons à nu
        c=l*(.05 if v%2 else -.04); w=l*.25; H=lambda x:.62+(ZT-.62)*min(1,max(0,(abs(x-c)-w*.30)/(w*.85)))**1.15; O=oce_corps(a,c-w*1.05,g)+oce_corps(c+w*1.05,b,g+9)+oce_montant(a,g)+bout_(c-w*1.05,1,g+21)+bout_(c+w*1.05,-1,g+22)
        O+=blocs_o(parois(c-w*1.05,c+w*1.05,.62,.46,0,ZB-.02,5,.42,.30,g+3,lambda q:q[2]>H(q[0])),g+3,.045,PIERRE*.92,mousse=.55); R=R_(g+4); B=[]
        for i in range(int(2.1*w/.24)+1):
            for j in range(3):
                for k in range(9):
                    x,y,z=c-w*1.05+.12+.24*i,(j-1)*.24,.24*k; q=R.normal(0,.03,3)
                    if x<c+w*1.05 and z+.16<H(x)+.08: s=R.uniform(.09,.145,3); B+=tourne_([pv(-s[0],s[0],-s[1],s[1],-s[2],s[2])],R.uniform(0,pi),(x+q[0],y+q[1],z+.12))
        O+=blocs_o(B,g+5,.05,PIERRE*.80,.25,mousse=.25)+eboulis(c,w*1.15,-1.05,11,g+6)+eboulis(c,w*1.1,1.05,7,g+7)+lierre_o([((c-w*1.0,-.52,ZB-.1),(0,-1,0),.8,.35),((c+w*1.0,-.52,ZB+.2),(0,-1,0),.6,.3)],g)
        return O+(oce_ban(a+(c-w-a)*.56,.44,1.05,g) if l>3.4 or v%2==0 else [])
    O=oce_corps(a,b,g)+oce_montant(a,g)
    if l<2.4: O+=bout_(b,1,g+20)   # un demi-pan montre son bout : on le ferme
    if v==0: O+=deux(lambda:oce_ban(0,.74,1.42,g))
    elif v==1: O+=deux(lambda:oce_fente(-.40,1.16,g)+oce_ban(.42,.58,1.25,g+1))
    elif v==2: O+=deux(lambda:oce_ban(-.42,.58,1.25,g)+ici(bouclier_o(.30,g),(.44,-.64,1.30)))
    else: O+=deux(lambda:oce_ban(.05,.74,1.42,g+1))
    if l>3.4: O+=deux(lambda:[o for s in(-1,1) for o in(oce_fente(s*l*.33,1.16,g+s) if v%2==0 else oce_ban(s*l*.33,.50,1.15,g+2+s))])
    R=R_(g+8); O+=lierre_o([((x,s*.55,z),(0,s,0),h,q) for s in(-1,1) for x,z,h,q in((a+.42,ZB-.06,R.uniform(.5,1.1),.35),(b-.36,ZB-.06,R.uniform(.35,.9),.30),(b-.62,ZT-.02,R.uniform(.3,.6),.25))],g)+mousse_bord([(a,-.58,ZT-.01),(b,-.58,ZT-.01)],g,.17,.45,(.5,1.0))+mousse_bord([(b,.58,ZT-.01),(a,.58,ZT-.01)],g+1,.17,.45,(.5,1.0))+mousse_bord([(a,-.68,0),(b,-.68,0)],g+2,.13,.75,(.7,1.6))+mousse_bord([(b,.68,0),(a,.68,0)],g+3,.13,.75,(.7,1.6))
    return O
# ======== les nœuds
def oce_brut(a,h,e,g=1):
    """un nœud en chantier : les premiers rangs, puis le fût et son échafaud de bambou"""
    hs=min(h,.80 if e==2 else 1.95); O=blocs_o(assises_o(a+.04,a+.04,0,hs,.10,2 if e==2 else 5,.50,.32,g,saute=(lambda q:q[2]>.42 and q[0]>.1) if e==2 else (lambda q:q[2]>1.5 and q[1]<0 and q[0]<.1)),g,.045,mousse=.22)+[boite('rem',-a+.25,a-.25,-a+.25,a-.25,0,hs-.35,X.sol_nu,0)]
    if e==3: O+=echafaud_o(-a*.8,a*.8,-a-.10,min(h*.60,1.65),2,-1,g)+[q for x in(-1,1) for y in(-1,1) for q in poteau_o((x*(a-.30),y*(a-.30),hs-.4),h-hs+.4,.085,X.brun,(.9,),g=int(x+y*2))]+sabliere(a-.30,a-.30,h,(0,0),.065)
    else: O+=tas_pierres((0,-a-.62,0),.05,4,.66,g)+[q for x in(-1,1) for q in perche((x*(a+.12),-a-.12,0),(x*(a+.12),-a-.12,1.1),.042,X.boisb_)]
    return O
def oce_joint(e):
    """le coude : une tour ronde trapue, son bandeau rouge, le feu qui brûle au sommet"""
    if e>1: return oce_brut(.86,(1.05,2.45)[e-2],e,31)
    Z=[0,.46,.90,1.32,1.72,2.10]; B=[]
    for i in range(5): k=[1.06-.12*z/2.1 for z in(Z[i],Z[i+1])]; q=couronne_blocs(.62,1.,Z[i],Z[i+1],12,40+i,.26*i); q=np.array(q); s=np.where(q[...,2:]<Z[i]+.01,k[0],k[1]); q[...,:2]*=s; B+=[p for p in q if not(e and p.mean(0)[2]>1.4 and p.mean(0)[0]>.1 and p.mean(0)[1]<.3)]
    O=[prisme('coeur',(0,0,0),.80,.80,2.0 if not e else 1.35,X.joint,12,0)]+blocs_o(B,41,.045,PIERRE*.94,mousse=lambda c:.85-.24*c[2])
    if e: return O+blocage(.86,lambda x,y:(1.52+.55*max(0,-.1-x-.4*y)) if x*x+y*y<.46 else 0,43)+blocs_o(couronne_blocs(.55,.92,2.10,2.46,12,46)[4:9],46,.022,ROUGE_P,.13,mousse=.10,peint=.55 if LEGER else .98)+eboulis(.35,.8,-1.35,10,47)+eboulis(1.2,.35,-.2,5,48)+lierre_o([((-.6,-.8,2.0),(-.6,-.8,0),.9,.5)],5)+quatre(lambda:[])
    O+=blocs_o(couronne_blocs(.55,1.03,2.08,2.20,14,45,.1)+couronne_blocs(.55,1.06,2.54,2.72,14,47,.2),45,.030,DALLE*1.06,mousse=.44)+blocs_o(couronne_blocs(.55,.93,2.20,2.54,12,46),46,.022,ROUGE_P,.13,mousse=.10,peint=.98,joint=.006)+[prisme('coeur',(0,0,0),.90,.90,2.66,X.joint,12,0)]
    O+=[q for k in range(8) for q in ici(grecque_o(.52,.21,1,.05,X.stuc),(.925*sin(tau*k/8),-.925*cos(tau*k/8),2.265),tau*k/8)]+blocs_o([q for r0,r1,n in((.38,.70,9),(.02,.38,5)) for q in couronne_blocs(r0,r1,2.60,2.70,n,50+n)],49,.03,DALLE*.92,mousse=.5)
    B=[]; 
    for i in range(12): h=(.52,.34)[i%2]; u=(.150,.105)[i%2]; B+=tourne_([[(-u,-1.00,2.71),(u,-1.00,2.71),(u,-.76,2.71),(-u,-.76,2.71),(-u*.78,-.97,2.71+h),(u*.78,-.97,2.71+h),(u*.78,-.79,2.71+h),(-u*.78,-.79,2.71+h)]],tau*i/12)
    O+=blocs_o(B,51,.042,DALLE,mousse=.45)+brasero_o((0,0,2.68),1.35,.42,.30,52,12)
    return O+[q for k in range(4) for q in ici(oce_ban(0,.52,1.20,60+k),(0,0,0),k*G+pi/4)[:0]+ici(penche(tenture_o(.54,1.22,.14,True,60+k,.025,.16,r=.034),(0,0,0),'X',-.05),(1.06*sin(k*G),-1.06*cos(k*G),2.42),k*G)]+lierre_o([((.99*sin(q),-.99*cos(q),2.05),(sin(q),-cos(q),0),h,.4) for q,h in((.8,1.0),(-.75,.7),(2.3,.8),(3.9,.9))],6)
def pavillon(w,z,hp,H,deb,g,rangs=3):
    """le pavillon de palmes au sommet d'une tour : quatre poteaux liés, le toit en pointe"""
    q=w+deb; zt=z+hp-.04; O=[k for x in(-1,1) for y in(-1,1) for k in poteau_o((x*w,y*w,z-.02),hp,.080,X.boisb_,(.88,),g=int(x+2*y)+g)]+sabliere(w,w,z+hp-.02,(0,0),.065,.14)+toit_maison(q,q,zt,H,.03,(0,0),rangs,g,vert=.10,noeuds=0,recouvre=1.22); zf=zt+H+.12
    return O+perche((-.32,-.08,zf-.02),(.32,.08,zf+.08),.055,X.boisb_)+perche((-.08,.28,zf+.01),(.08,-.30,zf+.11),.052,X.boisb_)+perche((0,0,zf-.35),(0,0,zf+.26),.055,X.boisb_)+croise((0,0,zf+.06),(1,0,0),(0,1,0),.066,.020)
def oce_fut(a,h,g,masque=False):
    """le fût carré d'une tour : le talus moussu, le bandeau rouge, la corniche et ses créneaux d'angle"""
    zb=h-.62; O=coeur(a+.05,a+.05,0,h-.05,.10,.14)+blocs_o(assises_o(a+.07,a+.07,0,zb,.12,max(5,round(zb/.42)),.50,.34,g),g,.045,PIERRE*.93,mousse=lambda c:.85-.22*c[2])+blocs_o(assises_o(a+.03,a+.03,zb,zb+.12,0,1,.6,.34,g+1),g+1,.030,DALLE*1.06,mousse=.4)+blocs_o(assises_o(a-.06,a-.06,zb+.12,h-.17,.02,1,.9,.3,g+2),g+2,.022,ROUGE_P,.13,mousse=.10,peint=.98,joint=.006)+blocs_o(assises_o(a+.06,a+.06,h-.17,h,0,1,.62,.40,g+3)+dalles_o(-a+.3,a-.3,-a+.3,a-.3,h-.02,.10,.5,g+4),g+3,.032,DALLE*1.06,mousse=.45)
    O+=[q for k in range(4) for q in ici(grecque_o(2*a-.40,.22,3,.05,X.stuc),((a-.055)*sin(k*G),-(a-.055)*cos(k*G),zb+.165),k*G)]
    if masque: O+=quatre(lambda:ici([eclaircit(pierre_('visage',.0110),(1.15,1.07,.98))],(0,-a-.05,h-.36),0,1.45))
    return O+merlons(a+.04,a+.04,h-.01,(0,0),g+5,2,2,.72)
def blocage(a,H,g):
    """le ventre d'une tour éventrée : la terre et les moellons, en pente vers la brèche"""
    R=R_(g); B=[]; n=int(2*(a-.22)/.25)+1
    for x in np.linspace(-a+.24,a-.24,n):
        for y in np.linspace(-a+.24,a-.24,n):
            h=H(x,y)-.10+R.normal(0,.05)
            for z in np.arange(max(.95,h-.62),h-.04,.21): s=R.uniform(.11,.165,3); B+=tourne_([pv(-s[0],s[0],-s[1],s[1],-s[2],s[2])],R.uniform(0,pi),(x+R.normal(0,.03),y+R.normal(0,.03),z))
    return blocs_o(B,g,.05,PIERRE*.82,.24,mousse=.30)
def oce_tourelle(e):
    """la tour d'angle : le fût de pierre, une bannière par face, le pavillon de palmes"""
    if e>1: return oce_brut(N_,(1.05,2.9)[e-2],e,71)
    a=N_; h=3.55
    if e: return coeur(a+.05,a+.05,0,1.05,.04,.14)+blocage(a,lambda x,y:1.30+1.5*max(0,.55-x-.4*y),78)+blocs_o(assises_o(a+.07,a+.07,0,h-.62,.12,7,.50,.34,72,saute=lambda q:q[2]>1.35+1.5*max(0,.55-q[0]-.4*q[1])),72,.045,PIERRE*.93,mousse=.5)+eboulis(.5,.8,-1.45,13,73)+eboulis(1.35,.3,-.2,6,74)+[q for p,d in(((-.45,-.1,1.9),(.80,-.35,2.35)),((.1,.55,1.5),(.30,-.62,2.45))) for q in perche(p,d,.07,X.boisb_)]+lierre_o([((-.6,-1.02,2.4),(0,-1,0),1.1,.5)],7)+ici(tenture_o(.56,1.35,.14,True,75,.03,.16,r=.034),(-.42,-1.10,2.55))
    return oce_fut(a,h,71)+pavillon(.70,h,1.18,1.02,.52,76)+quatre(lambda:ici(penche(tenture_o(.66,1.55,.15,True,77,.025,.18,r=.038,bout=.12),(0,0,0),'X',-.035),(0,-a-.10,h-.66)))+lierre_o([((x,-1.03,2.6),(0,-1,0),h_,.35) for x,h_ in((-.78,1.3),(.74,.9))]+[((1.03,y,2.6),(1,0,0),h_,.35) for y,h_ in((-.7,1.0),(.75,1.4))]+[((-1.03,.6,2.6),(-1,0,0),1.1,.4),((.5,1.03,2.6),(0,1,0),1.1,.4)],7)+mousse_bord(couronne_o(a+.12,a+.12,0),7,.13,.8,(.7,1.6))
def oce_tour_porte(e):
    """la tour du portail : plus haute, un masque sculpté par face, le pavillon plus grand"""
    a=1.02
    if e>1: return oce_brut(a,(1.1,3.2)[e-2],e,81)
    h=4.05
    if e: return coeur(a+.05,a+.05,0,1.25,.04,.14)+blocage(a,lambda x,y:1.50+1.7*max(0,.55-x-.4*y),88)+blocs_o(assises_o(a+.07,a+.07,0,h-.62,.12,8,.50,.34,82,saute=lambda q:q[2]>1.55+1.7*max(0,.55-q[0]-.4*q[1])),82,.045,PIERRE*.93,mousse=.5)+eboulis(.5,.8,-1.5,14,83)+eboulis(1.4,.3,-.2,6,84)+[q for p,d in(((-.45,-.1,2.2),(.80,-.35,2.65)),((.1,.55,1.7),(.30,-.62,2.75))) for q in perche(p,d,.075,X.boisb_)]+ici(tenture_o(.60,1.50,.14,True,85,.03,.17,r=.034),(-.42,-1.14,2.9))
    return oce_fut(a,h,81,True)+pavillon(.76,h,1.22,1.16,.56,86)+quatre(lambda:ici(penche(tenture_o(.74,1.80,.15,True,87,.025,.19,r=.040,bout=.12),(0,0,0),'X',-.03),(0,-a-.12,h-.98)))+[q for k in range(4) for q in ici(gerbe_plumes((0,0,0),0,.62,5,60,.1,88+k),((a-.02)*(1,1,-1,-1)[k],(a-.02)*(-1,1,1,-1)[k],h+.30),k*G+pi/4)]+lierre_o([((x,-1.07,2.9),(0,-1,0),h_,.35) for x,h_ in((-.80,1.4),(.78,1.0))]+[((1.07,y,2.9),(1,0,0),h_,.35) for y,h_ in((-.7,1.1),(.75,1.5))],8)+mousse_bord(couronne_o(a+.12,a+.12,0),8,.13,.8,(.7,1.6))
# ======== le portail
def oce_vantail(l,h):
    """un battant de rondins debout, liés à trois traverses, le soleil sculpté au milieu"""
    n=max(4,int(l/.165)); O=[q for i in range(n) for q in perche(((i+.5)*l/n,0,.03),((i+.5)*l/n,0,h-.04+.05*(i%2)),l/n*.50,(X.brun,X.boisb_)[(i*5)%3==0],.05)]
    for s in(-1,1): O+=[q for z in(.10,.40,.90) for q in perche((.02,s*.105,h*z),(l-.03,s*.105,h*z),.050,X.boisb_)]+[q for z in(.10,.40,.90) for x in(.14,l*.5,l-.14) for q in tours((x,s*.075,h*z),(1,0,0),.075,.10,.016)]
    return O+[o for s in(0,1) for o in ici(soleil_o(min(l*.30,.27),3),(l*.5,-.125 if s==0 else .125,h*.66),s*pi)]
def oce_porte(l,o,e):
    """le portail : deux piles de pierre, le grand linteau rouge aux clés claires et son masque, les créneaux, les serpents au pied"""
    w=l-2*1.0; b=min(2.05,w-.42); h=2.72; E_=.60; j=(w-b)/2; g=90
    if e>1:
        hz=(.75,1.95)[e-2]; O=[q for s in(-1,1) for q in blocs_o(assises_o(j/2,E_*.9,0,hz,.04,2 if e==2 else 5,.44,.30,g+s,centre=(s*(b/2+j/2),0))+[pv(*sorted((s*(b/2+.02),s*(b/2+j-.02))),-E_*.6,E_*.6,0,hz-.2)],g+s,.045,mousse=.22)]
        return O+(tas_pierres((0,-1.35,0),.08,7,.72,g) if e==2 else [q for s in(-1,1) for y in(-E_*.7,E_*.7) for q in poteau_o((s*(b/2+.14),y,0),2.95,.105,X.brun,(.90,),g=int(s+y*9))]+[q for y in(-E_*.7,E_*.7) for q in perche((-b/2-.45,y,2.98),(b/2+.45,y,2.98),.10,X.boisb_)]+[q for x in(-b*.35,0,b*.35) for q in perche((x,-E_-.05,3.12),(x,E_+.05,3.12),.07,X.boisb_)]+echafaud_o(-b*.42,b*.42,-E_-.05,1.7,2,-1,g))
    O=[]
    for s in(-1,1):   # les piles
        c=(s*(b/2+j/2),0); O+=coeur(j/2,E_,0,h+.35,.03,.10,c)+blocs_o(assises_o(j/2,E_+.04,0,h+.02,.06,6,.50,.30,g+s,centre=c),g+s,.045,PIERRE*.94,mousse=lambda q:.80-.22*q[2])
    zl=h+.02; zr=zl+.36; zc=zr+.48; O+=[q for y in(-1,1) for q in perche((-b/2-.25,y*(E_-.10),h-.09),(b/2+.25,y*(E_-.10),h-.09),.105,X.boisb_)]+[boite('nuit',-b/2,b/2,-E_+.15,E_-.15,h-.02,zc,X.joint,0)]
    n=max(3,round(w/.85)); X_=np.linspace(-w/2,w/2,n+1); O+=blocs_o([pv(X_[i],X_[i+1],*sorted((s*(E_+.10),s*.05)),zl,zr) for i in range(n) for s in(-1,1)],g+3,.045,DALLE*1.02,mousse=.42)+blocs_o(parois(-w/2,w/2,E_+.02,E_,zr,zc,1,1.0,.30,g+4),g+4,.022,ROUGE_P,.13,mousse=.10,peint=.98,joint=.006)+blocs_o(parois(-w/2,w/2,E_+.14,E_+.14,zc,zc+.18,1,.66,.60,g+5)+dalles_o(-w/2+.01,w/2-.01,-.30,.30,zc+.16,.10,.5,g+6),g+5,.032,DALLE*1.06,mousse=.45)
    O+=deux(lambda:[q for s in(-1,1) for q in ici(grecque_o((w-.62)/2,.30,max(1,round((w-.62)/2/.52)),.05,X.stuc),(s*((w-.62)/4+.31),-E_-.015,zr+.09))]+ici([eclaircit(pierre_('visage',.0110),(1.16,1.08,.98))],(0,-E_-.08,zr+.16),0,1.85)+gerbe_plumes((0,-E_-.02,zc+.16),0,.95,9,82,.05,g))
    k=max(3,round(w/.48)); B=[]
    for s in(-1,1):
        for i in range(k): u=-w/2+w*(i+.5)/k; hh=(.60,.40)[(i+(s>0))%2]; a=(.175,.125)[(i+(s>0))%2]; y=s*(E_-.02); B.append([(u-a,y-.13,zc+.17),(u+a,y-.13,zc+.17),(u+a,y+.13,zc+.17),(u-a,y+.13,zc+.17),(u-a*.78,y-.10,zc+.17+hh),(u+a*.78,y-.10,zc+.17+hh),(u+a*.78,y+.10,zc+.17+hh),(u-a*.78,y+.10,zc+.17+hh)])
    O+=blocs_o(B,g+7,.042,DALLE,mousse=.45)+deux(lambda:ici(guirlande((-b/2+.02,0,0),(b/2-.02,0,0),.16,.40,g),(0,-E_-.16,h+.02))+([q for s in(-1,1) for q in ici(tenture_o(min(.66,j*.60),1.55,.14,True,g+s,.03,.17,r=.038),(s*(b/2+j*.56),-E_-.14,h-.02))] if j>.62 else []))
    # les serpents gardent le dehors
    q=.86 if j<.62 else 1.05; O+=[k_ for s in(-1,1) for k_ in serpent_o((s*(b/2+min(.38,j*.6)),-E_-.44*q,0),0.,q,.30,g+20+s)]+lierre_o([((-w/2+.25,-E_-.05,h),(0,-1,0),1.2,.3),((w/2-.2,-E_-.05,h-.2),(0,-1,0),.9,.3),((w/2-.3,E_+.05,h),(0,1,0),1.1,.3)],g)
    return O+[x for s in(-1,1) for x in battant(oce_vantail,b,h-.10,s,o,E_)]+blocs_o(dalles_o(-b/2,b/2,-E_-.25,E_+.25,.05,.10,.46,g+8),g+8,.03,DALLE*.95,mousse=.35)
# ======== la tour de guet prise dans la ligne
def oce_tour():
    a=30/MONDE; b=30/VUE/MONDE; h=2.62; g=130; O=coeur(a,b,0,h-.06,.16,.16)+blocs_o(assises_o(a,b,0,h-.62,.14,5,.56,.36,g),g,.045,PIERRE*.93,mousse=lambda c:.85-.24*c[2])+blocs_o(assises_o(a-.08,b-.08,h-.62,h-.50,0,1,.6,.34,g+1),g+1,.030,DALLE*1.06,mousse=.4)+blocs_o(assises_o(a-.16,b-.16,h-.50,h-.17,.02,1,.9,.3,g+2),g+2,.022,ROUGE_P,.13,mousse=.10,peint=.98,joint=.006)+blocs_o(assises_o(a-.05,b-.05,h-.17,h,0,1,.66,.44,g+3)+dalles_o(-a+.4,a-.4,-b+.4,b-.4,h-.02,.10,.52,g+4),g+3,.032,DALLE*1.04,mousse=.45)
    O+=[q for k in range(4) for q in ici(grecque_o(2*((a,b)[k%2]-.34),.24,(7,11)[k%2],.05,X.stuc),((a-.155)*sin(k*G),-(b-.155)*cos(k*G),h-.455),k*G)]+merlons(a-.06,b-.06,h-.01,(0,0),g+5,6,9,.80)
    for q in(0,pi): O+=ici([o for s in(-1,1) for o in ici(penche(tenture_o(.80,1.75,.15,True,g+s,.025,.19,r=.042,bout=.12),(0,0,0),'X',-.06),(s*a*.56,-b-.02,h-.64))]+ici([eclaircit(pierre_('visage',.0110),(1.15,1.07,.98))],(0,-b-.02,h-.55),0,1.9),(0,0,0),q)
    O+=[o for s in(-1,1) for o in brasero_o((s*1.50,-2.62,h-.02),1.05,.30,.26,g+7+s,12)]+panier_o((1.35,2.50,h),.24,.28,'obs',g)+jarre_o((1.72,2.05,h),.17,.40,0)+lierre_o([((x,-b-.0,h-.62),(0,-1,0),q,.45) for x,q in((-2.0,1.3),(0.35,.8),(1.95,1.1))]+[((a,y,h-.62),(1,0,0),q,.45) for y,q in((-2.4,1.1),(-.4,.8),(1.6,1.3))],g)+mousse_bord(couronne_o(a+.04,b+.04,0),g,.13,.85,(.8,1.8))
    return O+ici(OB.tour_guet(avec_sol=False),(0,.10,1.00),TOUR,.80)
