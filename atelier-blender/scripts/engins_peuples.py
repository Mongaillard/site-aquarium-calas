# engins_peuples.py : les engins des orques (bélier à cornes, lance-rocs) et des mages (bélier runique, canon astral). Mêmes gestes, même repère et mêmes ordres que engins.py.
import engins as E
from engins import *
from engins_gestes import GESTES
def bagues(a,b,T,r,e=.028,l=.05,mat=None,n=22):
    """des cercles de métal autour d'un rondin, aux fractions T"""
    a,b=V(a),V(b); u=(b-a).normalized(); z=V((0,0,1)).rotation_difference(u).to_matrix().to_4x4(); O=[]
    for t in T: q=anneau('bag',(0,0,-l/2),r*.9,r+e,l,mat or X.ferb,n); q.matrix_basis=M.Translation(a.lerp(b,t))@z@q.matrix_basis; O.append(q)
    return O
def rivets(P,r=.020,mat=None): return perle(spheres([tuple(p) for p in P],r,mat or X.ferb,1))
def vise(O,p,d,h=(0,0,1)):
    """tourne des objets faits le long de +Z vers la direction d, puis les pose en p"""
    q=M.Translation(p)@V((0,0,1)).rotation_difference(V(d).normalized()).to_matrix().to_4x4()
    for o in O: o.matrix_basis=q@o.matrix_basis
    return O
# ---- chez les orques
def mat_orq():
    import orques_bat as OB; matieres_engins(); OB.matieres_orq(); X.ferb=X.ferbrut; X.chene_=X.pieu; X.clair_=X.boisc2; X.sombre=X.poutre; X.cordage=X.corde if hasattr(X,'corde') else X.cordage; X.pierre_e=X.roche; X.peinte=OB.m_peau('peinte-e',(.33,.200,.105),1.3,(.010,.075,.42),(.345,.365,0)); X.coussin=X.peinte; X.equipe=list(X.equipe)+[X.peinte]   # la peinture s'écaille net : un bleu à demi usé resterait bleu chez l'ennemi
def roue_o(r,g,cote,l=.075):
    """une roue pleine : trois madriers côte à côte, deux traverses, un bandage de fer à pointes, une tête de clou de moyeu"""
    O=[]; n=9; y=[-r+2*r*(i+.5)/5 for i in range(5)]; d=r*.95
    for i,c in enumerate(y):   # les madriers, taillés au rond
        a,b=max(-d,c-r/5+.006),min(d,c+r/5-.006); P=[(q,(d*d-q*q)**.5) for q in np.linspace(a,b,n)]; pts=P+[(q,-h) for q,h in P[::-1]]; m=len(pts); O.append(biseaute('mad',[(q,h,z) for z in(-l*.75,l*.75) for q,h in pts],[tuple(range(m))[::-1],tuple(range(m,2*m))]+[(j,(j+1)%m,m+(j+1)%m,m+j) for j in range(m)],X.planche if i%2 else X.chene_,.008))
    O+=[boite('trv',-d*.93,d*.93,s*r*.42-.045,s*r*.42+.045,l*.70,l*1.10,X.clair_,.008) for s in(-1,1)]+[anneau('ban',(0,0,-l),r*.935,r,l*2,X.ferb,40),rond('moy',(0,0,l*.7),[(r*.24,0),(r*.24,.05),(r*.15,.09),(r*.10,.17),(.001,.21)],X.ferb,16)]
    O+=rivets([(r*.968*cos(tau*i/14),r*.968*sin(tau*i/14),l) for i in range(14)],r*.040)+rivets([(x*d*.8,s*r*.42,l*1.12) for x in(-1,-.33,.33,1) for s in(-1,1)],.016)+[tube('pic',[(r*.98*cos(a),r*.98*sin(a),0),(r*1.13*cos(a),r*1.13*sin(a),0)],lambda u:.030*(1.02-u),X.ferb,res=2) for a in(tau*(i+.5)/8 for i in range(8))][:0]
    for o in O: o.matrix_basis=M.Rotation(g,4,'X')@M.Rotation(cote*pi/2,4,'Y')@o.matrix_basis
    return O
def essieux_o(L,xr,r,g):
    O=[]
    for y in L:
        O+=rondin((-xr+.02,y,r),(xr-.02,y,r),.070)
        for s in(-1,1): O+=lot(ici(roue_o(r,g+(.5 if y>0 else 0)+(.27 if s>0 else 0),s),(s*xr,y,r)))
    return O
def nouage(p,r,axe='Z',n=5):
    """un tour de corde à la croisée de deux rondins"""
    O=[tube('nou',[(r*cos(tau*i/14)*(1+.05*(k%2)),r*sin(tau*i/14)*(1+.05*(k%2)),.042*(k-(n-1)/2)+.02*sin(tau*i/14+k)) for i in range(15)],.024,X.corde,res=2) for k in range(n)]; R=dict(Z=M.Identity(4),X=M.Rotation(pi/2,4,'Y'),Y=M.Rotation(pi/2,4,'X'))[axe]
    for o in O: o.matrix_basis=M.Translation(p)@R@o.matrix_basis
    return O
def griffes_p(p,l,a=0):
    """les trois griffures du clan, en os, sur une toile"""
    return ici([tube('gri',[(x-.12*l,-.012,l*.42),(x+.02*l,-.022,0),(x+.12*l,-.012,-l*.42)],lambda u:l*.055*sin(pi*(.10+.82*u)),X.osse,res=2) for x in(-.26*l,0,.26*l)],p,a)
def belier_orque():
    from orques_bat import crane_g,defense_,grande_halle,toile_peau,bouclier_o,etendard_o
    graine(81); random.seed(81); O=[]; xs=.62; Y0,Y1=-1.50,1.50; zb=.54; zt=1.62
    for s in(-1,1): a,b=(s*xs,Y0-.26,zb),(s*xs,Y1+.20,zb); O+=rondin(a,b,.125)+bagues(a,b,(.04,.34,.66,.96),.125)
    for y in(Y0,-.55,.55,Y1): O+=rondin((-xs-.24,y,zb+.15),(xs+.24,y,zb+.15),.080)+[o for s in(-1,1) for o in nouage((s*xs,y,zb+.05),.150,'Z',4)]
    for y in(-1.28,0,1.28):   # des perches croisées, liées au faîte
        O+=[tube('per',[(s*(xs-.02),y,zb+.10),(s*.30,y+.02,zt-.10),(-s*.17,y,zt+.86)],lambda u:.066*(1.08-.35*u),X.chene_,res=3) for s in(-1,1)]+nouage((0,y,zt+.60),.110,'X',4)+rondin((-xs-.04,y,zt-.16),(xs+.04,y,zt-.16),.058)
    # le toit : une carène de peaux cousues sur des côtes de géant, deux bandes peintes aux couleurs du camp
    O+=ici(grande_halle(-1.98,1.98,-3.30,3.30,0,2.42,6,None,(1,3)),(0,0,1.10),0,.5)
    for s in(-1,1):   # les flancs : pavois de planches, crocs qui débordent
        O+=[tube('lis',[(s*(xs+.30),Y0+.04,1.14),(s*(xs+.33),0,1.10),(s*(xs+.30),Y1-.04,1.14)],.042,X.chene_,res=3)]+[o for y in(-1.06,-.36,.36,1.06) for o in lot(bouclier_o((s*(xs+.30),y,.98),.26,s*pi/2))]
        O+=[defense_((s*(xs+.02),Y0-.06,zb+.10),(s*(xs+.30),Y0-.98,zb+.86),(s*.10,-.16,-.22),.105,X.osse),defense_((s*(xs-.05),Y0+.02,zt-.05),(s*(xs+.12),Y0-.62,zt+.42),(s*.06,-.10,-.10),.060,X.osse)]+nouage((s*xs,Y0-.10,zb+.10),.160,'Y',4)
        O+=[tube('bra',[(s*xs,Y1+.05,zb+.05),(s*xs,Y1+.42,zb+.24),(s*xs,Y1+.70,zb+.36)],.050,X.clair_,res=4)]
    O+=lot(crane_g((0,Y0-.34,zt+.56),.46,0,1.25,True))+rondin((-xs-.06,Y1+.62,zb+.33),(xs+.06,Y1+.62,zb+.33),.042)+lot(etendard_o((-.40,Y1+.12,zb+.18),2.15,.12,.56))+lot(etendard_o((.42,Y1+.10,zb+.18),1.95,-.10,.50))
    O+=lot(ici(crane_g((0,0,0),.22,0,0,dents=False)+crane_g((.22,.02,-.02),.19,.4,0,dents=False),(-xs-.10,Y1+.22,zb+.34),pi+.3))
    def anime(g,x,m):
        P=essieux_o((-1.02,1.02),xs+.30,.44,m['roule']*.42/.44); d=m['elan']; L_=1.05; zp=zt-.18; a=asin_(d/L_); h=zp-L_*cos(a)+.22; c=V((0,d,h)); r=.165
        O2=rondin(c+V((0,-1.62,0)),c+V((0,1.66,0)),r)+[tube('noe',[c+V((r*.95*cos(b),y,r*.95*sin(b))),c+V((r*1.25*cos(b),y-.05,r*1.25*sin(b)))],.045,X.tronc,res=3) for b,y in((.6,-.2),(2.4,.5),(1.2,1.1))]+bagues(c+V((0,-1.62,0)),c+V((0,1.66,0)),(.02,.12,.36,.62,.95),r,.030,.075)+rivets([c+V((r*1.20*cos(tau*i/9),y,r*1.20*sin(tau*i/9))) for i in range(9) for y in(-1.555,-1.227)],.019)
        O2+=ici(crane_g((0,0,0),.86,0,1.22,True,0.,True),c+V((0,-1.88,-.27)))+[tube('mrs',[c+V((k*.40,-1.98,.30)),c+V((k*.47,-1.72,.10)),c+V((k*r*1.05,-1.30,0))],.030,X.ferb,res=2) for k in(-1,1)]
        O2+=[rond('pla',(0,0,0),[(.20,-.02),(.215,.02),(.15,.055),(.07,.13),(.001,.26)],X.ferb,16)]; O2[-1].matrix_basis=M.Translation(c+V((0,-2.28,.24)))@M.Rotation(pi/2-.35,4,'X')
        O2=lot(O2)
        for y in(-1.02,-.90,.90,1.02):
            for s in(-1,1): O2+=[cordes((s*.40,y,zp),c+V((s*r*1.05,y,.02)),.021)]
            O2+=[tube('lia',[c+V((r*1.14*cos(tau*i/12),y,r*1.14*sin(tau*i/12))) for i in range(13)],.026,X.cordage,res=2)]
        return P+O2
    return O,anime
def lance_rocs():
    from orques_bat import crane_g,defense_,toile_peau,bouclier_o,etendard_o
    graine(82); random.seed(82); O=[]; xs=.54; Y0,Y1=-1.34,1.44; zb=.56; yp=-.42; zt=1.70; ze=zb+.18
    for s in(-1,1): a,b=(s*xs,Y0-.20,zb),(s*xs,Y1+.20,zb); O+=rondin(a,b,.130)+bagues(a,b,(.05,.32,.66,.95),.130)
    for y in(Y0,.66,Y1): O+=rondin((-xs-.22,y,zb+.14),(xs+.22,y,zb+.14),.080)+[o for s in(-1,1) for o in nouage((s*xs,y,zb+.05),.155,'Z',4)]
    # le portique : deux troncs, deux défenses de géant qui les serrent, la traverse garnie de peaux
    for s in(-1,1):
        a,b=(s*xs,yp,zb+.06),(s*(xs-.03),yp,zt+.12); O+=rondin(a,b,.112)+bagues(a,b,(.30,.90),.112)+[tube('jam',[(s*xs,yp+1.02,zb+.10),(s*xs,yp+.08,zt-.32)],.066,X.chene_,res=3),tube('jam',[(s*xs,Y0+.06,zb+.10),(s*xs,yp-.10,zt-.30)],.060,X.chene_,res=3)]+nouage((s*xs,yp,zt-.28),.150,'Z',4)
        O+=[defense_((s*(xs+.10),yp-.10,zt-.12),(s*(xs+.18),yp-.62,zt+.86),(s*.34,-.10,.02),.105,X.osse),defense_((s*(xs+.05),Y0-.14,zb+.06),(s*(xs+.26),Y0-.86,zb+.66),(s*.08,-.12,-.18),.090,X.osse)]+lot(bouclier_o((s*(xs+.17),yp+.36,.98),.27,s*pi/2))
    a,b=(-xs-.20,yp,zt-.10),(xs+.20,yp,zt-.10); O+=rondin(a,b,.110)+[tube('cou',[(-.36,yp+.10,zt-.10),(-.18,yp+.135,zt-.10),(0,yp+.14,zt-.10),(.18,yp+.135,zt-.10),(.36,yp+.10,zt-.10)],lambda s:.120-.030*abs(2*s-1)**3,X.peinte,res=7)]+[tube('sag',[(x+.125*0,yp+.14+.130*sin(q),zt-.10+.130*cos(q)) for q in np.linspace(0,tau,15)],.018,X.corde,res=2) for x in(-.28,-.14,0,.14,.28)]
    O+=lot(crane_g((0,yp-.20,zt-.02),.46,0,1.15,True))+toile_peau((.36,yp-.16,zt-.86),(-.36,yp-.16,zt-.86),(-.36,yp-.12,zt-.16),(.36,yp-.12,zt-.16),.02,X.peinte,10,7)+griffes_p((0,yp-.19,zt-.60),.42)
    for s in(-1,1):   # l'écheveau et ses tourniquets de fer
        q=[rond('bar',(0,0,0),[(.001,0),(.165,0),(.165,.10),(.120,.13),(.105,.17),(.001,.17)],X.ferb,18)]+rivets([(.142*cos(tau*i/8),.142*sin(tau*i/8),.105) for i in range(8)],.018,X.osse)
        for o in q: o.matrix_basis=M.Translation((s*(xs+.10),yp+.02,ze))@M.Rotation(s*pi/2,4,'Y')@o.matrix_basis
        O+=lot(q)+[tube('lvr',[(s*(xs+.27),yp-.22,ze-.13),(s*(xs+.27),yp+.26,ze+.13)],.022,X.osse,res=3)]
    O+=torsade((-xs+.11,yp+.02,ze),(-.085,yp+.02,ze),.092,6,2.2,.033)+torsade((.085,yp+.02,ze),(xs-.11,yp+.02,ze),.092,6,2.2,.033); yt,zu=1.12,zb+.36
    for s in(-1,1): O+=rondin((s*xs,yt,zb+.06),(s*xs,yt,zu+.18),.080)
    O+=[amas('pla',[((-.40+.115*i,.90+U(-.03,.03),zb+.235),(.050,.44,.016),0) for i in range(8)],X.planche,.006)]+[roc(p,(d,d*.92,d*.88),8200+i,X.pierre_e) for i,(p,d) in enumerate((((-.31,.72,zb+.34),.105),((-.10,.78,zb+.34),.112),((-.22,.94,zb+.335),.098),((-.20,.80,zb+.50),.100),((.31,.78,zb+.335),.098)))]
    O+=lot(etendard_o((.40,Y1+.16,zb+.18),2.05,-.10,.54))+[tube('pch',[(-xs-.02,Y1+.10,zb+.05),(-xs-.02,Y1+.66,zb+.36)],.046,X.clair_,res=3),tube('pch',[(xs+.02,Y1+.10,zb+.05),(xs+.02,Y1+.66,zb+.36)],.046,X.clair_,res=3)]
    def anime(g,x,m):
        P=essieux_o((-.98,1.02),xs+.31,.46,m['roule']*.45/.46); br=m['bras']; a=V((0,yp+.02,ze)); d=V((0,cos(br),sin(br))); n=V((0,-sin(br),cos(br))); lb=1.60; e=a+d*lb
        Q=[tube('fut',[a-d*.14,a+d*lb*.30+n*.012,a+d*lb*.62-n*.010,a+d*(lb-.10)],lambda u:.108*(1.08-.42*u),X.tronc,res=6)]+[tube('noe',[a+d*q+n*.05*k,a+d*(q+.05)+n*.13*k],.036,X.tronc,res=3) for q,k in((.42,1),(.86,-1))]
        for t in(.16,.34,.56,.80): Q+=[tube('cer',[a+d*(lb*t+.030*k)+(V((1,0,0))*cos(tau*i/12)+n*sin(tau*i/12))*(.112*(1.06-.42*t)+.010) for i in range(13)],.020,X.corde if t in(.34,.80) else X.ferb,res=2) for k in(-1,0,1)]
        # la cuiller : une calotte de crâne, serrée dans des côtes
        k=n; c=e+n*.02; cu=[rond('cal',(0,0,0),[(.001,-.080),(.110,-.066),(.190,-.010),(.226,.070),(.232,.105),(.205,.100),(.165,.020),(.090,-.035),(.001,-.048)],X.osse,24)]+[tube('cot',[(.10*cos(b),.10*sin(b),-.085),(.225*cos(b),.225*sin(b),.0),(.262*cos(b),.262*sin(b),.12),(.205*cos(b),.205*sin(b),.22)],lambda u:.026*(1.05-.8*u),X.osse,res=3) for b in(tau*(i+.5)/6 for i in range(6))]+[tube('jnt',[(.236*cos(tau*i/20),.236*sin(tau*i/20),.075) for i in range(21)],.020,X.corde,res=2)]
        q=M.Translation(c)@M(((1,0,0,0),(0,d.y,n.y,0),(0,d.z,n.z,0),(0,0,0,1)))
        for o in cu: o.matrix_basis=q@o.matrix_basis
        Q=lot(Q+cu)
        if m['boulet']: Q+=[roc(tuple(e+n*.155),(.165,.150,.145),8260,X.pierre_e)]
        t=m['treuil']; k=V((0,yt,zu)); at=a+d*lb*.74; Q+=[cordes(at-n*.09+V((s*.045,0,0)),k+V((s*.10,0,.055)),.019,m['mou']) for s in(-1,1)]
        T_=[rond('tam',(0,0,0),[(.001,-xs-.20),(.070,-xs-.20),(.078,-xs+.06),(.086,0),(.078,xs-.06),(.070,xs+.20),(.001,xs+.20)],X.tronc,16)]+[anneau('enr',(0,0,-.17+.040*i),.080,.106,.038,X.corde,16) for i in range(9)]
        for o in T_: o.matrix_basis=M.Rotation(pi/2,4,'Y')@o.matrix_basis
        T_+=[tube('lev',[(s*(xs+.17),-.38*cos(b),-.38*sin(b)),(s*(xs+.17),.38*cos(b),.38*sin(b))],lambda u:.030-.012*abs(2*u-1),X.osse,res=4) for s in(-1,1) for b in(0,pi/2)]
        for o in T_: o.matrix_basis=M.Rotation(t,4,'X')@o.matrix_basis
        return P+Q+lot(ici(T_,tuple(k)))
    return O,anime
# ---- chez les mages
def mat_mag():
    import mages_bat as MB; matieres_engins(); MB.matieres_mag(); X.chene_=varie(m_bois('boisb',(.50,.375,.270)),.20,.01,.10); X.clair_=varie(m_bois('boisbc',(.62,.505,.395)),.16,.01,.10); X.sombre=varie(m_bois('boisv',(.185,.095,.170)),.20); X.ardoise=varie(m_uni('ardoise-e',(.150,.030,.280),.38,0,.30,3.5),.40,.012,.14); X.ferb=X.argt=m_uni('argt',(.60,.62,.70),.26,1,.2,5); X.bronze=X.dore; X.cordage=m_uni('corde-m',(.66,.58,.44),.85,0,.3,30); X.equipe=list(X.equipe)+[X.coussin]
def ecu_m(p,r,a,pen=0):
    """un bouclier rond du camp, une étoile d'or et un cristal au milieu"""
    from mages_bat import etoile_plate
    O=[rond('ecb',(0,0,0),[(r,0),(r*.97,.030),(r*.55,.062),(.001,.080)],X.drap,28),rond('ecr',(0,0,0),[(r*.90,.010),(r*1.06,.0),(r*1.07,.030),(r*.93,.046)],X.dore,28)]+etoile_plate((0,0,.066),r*.74,0,X.dore,8,.034)+spheres([(0,0,.100)],r*.17,X.gemme,2)
    for o in O: o.matrix_basis=M.Rotation(a,4,'Z')@M.Rotation(pi/2+pen,4,'X')@o.matrix_basis
    return lot(ici(O,p))
_ban=E.banniere_
def ban_m(p,l,h,a=0,vent=0.,phase=0.):
    from mages_bat import etoile_plate
    O=[o for o in _ban((0,0,0),l,h,0,vent,phase) if not o.name.startswith('bnt')]; e=etoile_plate((0,0,0),l*.36,0,X.dore,8,.03)
    for o in e: o.matrix_basis=M.Translation((0,-.050,-h*.46))@M.Rotation(pi/2,4,'X')@o.matrix_basis
    return lot(ici(O+e,p,a))
def tete_cristal(s=1.):
    """la tête du bélier : un grand cristal taillé, tenu par quatre griffes d'or"""
    from mages_bat import gemme_
    O=[rond('col',(0,0,0),[(.16,-.08),(.225,-.06),(.240,.0),(.225,.06),(.250,.10),(.255,.16),(.215,.20),(.10,.20)],X.dore,24),rond('col2',(0,0,.02),[(.236,0),(.262,.01),(.262,.05),(.236,.06)],X.argt,24)]+gemme_((0,0,.04),.80,X.gemme,.285,6,.3)
    for i in range(4): b=tau*(i+.5)/4; O+=[tube('gri',[(.20*cos(b),.20*sin(b),.12),(.315*cos(b),.315*sin(b),.30),(.285*cos(b),.285*sin(b),.50),(.150*cos(b),.150*sin(b),.68)],lambda u:.048*(1.05-.85*u),X.dore,res=4)]+spheres([(.318*cos(b),.318*sin(b),.31)],.042,X.gemmev,2)
    for o in O: o.matrix_basis=M.Rotation(pi/2,4,'X')@o.matrix_basis
    return ici(O,(0,0,0),0,s)
def belier_runique():
    """la charpente du bélier atlante en bois pâle, toit d'ardoise violette ; flèche au faîte, cristaux aux quatre coins, runes le long de la poutre"""
    from mages_bat import fleche_toit,gemme_,etoile3
    old=E.ecu,E.banniere_,E.tete_belier; E.ecu,E.banniere_,E.tete_belier=ecu_m,ban_m,tete_cristal; O,an=E.belier(); f=1.68+.78
    O+=lot(fleche_toit((0,0,f-.10),.30,.92,None,.20,-pi/2,.24,True))
    for y in(-1.77,1.77): O+=lot(gemme_((0,y,f+.36),.30,X.gemme,.30,6,.2))
    for sx in(-1,1):
        for y in(-1.52,1.52): O+=lot([rond('sup',(sx*.75,y,.60),[(.075,0),(.095,.03),(.060,.09),(.085,.15),(.050,.16)],X.dore,14)]+gemme_((sx*.75,y,.72),.34,X.gemme,.28,6,.5*sx))
    def anime(g,x,m):
        E.tete_belier=tete_cristal; L_=an(g,x,m); d=m['elan']; a=asin_(d/1.05); h=1.66-1.05*cos(a)+.10
        R=[tube('run',[(k*.160,d+y,h+.02+dz),(k*.166,d+y+.05,h+.075+dz),(k*.160,d+y+.10,h+.02+dz)],.012,X.runes,res=2) for k in(-1,1) for y in(-1.70,-1.18,-.80,.55,.80) for dz in(-.05,)]+[tube('run',[(k*.163,d+y+.05,h-.055),(k*.163,d+y+.05,h+.085)],.012,X.runes,res=2) for k in(-1,1) for y in(-1.70,-1.18,-.80,.55,.80)]
        return L_+R
    E.ecu,E.banniere_=old[:2]; return O,anime
def canon_astral():
    """le canon des étoiles : un tube de nuit cerclé d'or sur un affût pâle ; un cristal au bout, tenu par trois griffes ; un anneau d'étoiles tourne autour de la bouche"""
    from mages_bat import gemme_,etoile_plate,etoile3
    graine(84); random.seed(84); O=[]; xs=.56; Y0,Y1=-1.16,1.42; zb=.54; zp=1.52; yo=.06; KT=1.36
    for s in(-1,1):
        a,b=(s*xs,Y0-.10,zb),(s*xs,Y1+.10,zb); O+=[poutre(a,b,.085,.120,X.chene_)]+[f for t in(.04,.34,.66,.96) for f in frette(a,b,t,.085,.120,.012,.03,X.dore)]+[rond('vol',(0,0,-.08),[(.001,0),(.17,0),(.17,.16),(.001,.16)],X.chene_,24)]; O[-1].matrix_basis=M.Translation((s*xs,Y0-.16,zb+.05))@M.Rotation(pi/2,4,'Y')
        O+=[tube('vod',[(s*(xs+.085),Y0-.16+q*cos(b_),zb+.05+q*sin(b_)) for q,b_ in((.15*(1-t*.8),t*11) for t in np.linspace(0,1,26))],.014,X.dore,res=2)]
        # le chevalet du tube : un flanc galbé, ajouré, bordé d'or
        P=[(-.70,.62),(-.48,.90),(-.24,1.24),(-.22,1.54),(-.11,1.70),(.06,1.74),(.23,1.70),(.34,1.54),(.36,1.24),(.62,.90),(.90,.62)]; n=len(P); O+=[biseaute('fla',[(s*(xs-.02)+dx,y,z) for dx in(-.060,.060) for y,z in P],[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)],X.clair_,.014,True)]+[tube('fil',[(s*(xs-.02)+s*.066,y,z) for y,z in P],.017,X.dore,res=3)]
        O+=ecu_m((s*(xs+.052),yo,1.00),.25,s*pi/2)+[rond('pal',(0,0,0),[(.001,0),(.165,0),(.170,.03),(.145,.060),(.065,.085),(.001,.105)],X.dore,24)]; O[-1].matrix_basis=M.Translation((s*(xs+.045),yo,zp))@M.Rotation(s*pi/2,4,'Y')
        O+=spheres([(s*(xs+.150),yo,zp)],.055,X.gemme,2)
    for y in(Y0+.06,Y1): a,b=(-xs-.10,y,zb),(xs+.10,y,zb); O+=[poutre(a,b,.070,.085,X.sombre)]+frette(a,b,.03,.070,.085,.010,.022,X.dore)+frette(a,b,.97,.070,.085,.010,.022,X.dore)
    O+=[amas('pla',[((-.40+.115*i,.98,zb+.095),(.050,.42,.016),0) for i in range(8)],X.clair_,.006)]+ban_m((0,Y0-.05,zb+.28),.58,.50,0)+[o for s in(-1,1) for o in lot([rond('sup',(s*xs,Y1+.04,zb+.12),[(.075,0),(.095,.03),(.060,.09),(.085,.15),(.050,.16)],X.dore,14)]+gemme_((s*xs,Y1+.04,zb+.24),.36,X.gemme,.28,6,.5*s))]
    O+=[boite('cof',-.34,-.02,.80,1.18,zb+.11,zb+.33,X.sombre,.015),boite('cob',-.355,-.005,.785,1.195,zb+.30,zb+.345,X.dore,.008)]+[o for x,y,h,k in((-.26,.90,.26,X.gemme),(-.12,.94,.30,X.gemmev),(-.20,1.08,.28,X.gemme),(-.08,1.09,.22,X.gemme)) for o in gemme_((x,y,zb+.28),h,k,.26)]+spheres([(.22,.90,zb+.20),(.24,1.12,zb+.20)],.090,X.nuit,3)+[tube('fio',[(.22+.093*cos(q),.90+.093*sin(q),zb+.20) for q in np.linspace(0,tau,17)],.010,X.dore,res=2),tube('fio',[(.24+.093*cos(q),1.12+.093*sin(q),zb+.20) for q in np.linspace(0,tau,17)],.010,X.dore,res=2)]
    for s in(-1,1): O+=[tube('tim',[(s*xs,Y1+.08,zb+.02),(s*xs,Y1+.46,zb+.20),(s*xs*.86,Y1+.74,zb+.34)],.034,X.clair_,res=4),*spheres([(s*xs*.86,Y1+.76,zb+.35)],.046,X.dore,2)]
    def anime(g,x,m):
        P=E.essieux((-.86,1.02),xs+.27,.45,m['roule']); tir=0.; rec=0.; ecl=0.
        if g=='attaque': tir=rampe(x,[(0,0),(.10,0),(.15,1),(.34,1),(.95,0),(1,0)]); rec=rampe(x,[(0,0),(.10,-.02),(.17,.24),(.42,.03),(.60,0),(1,0)]); ecl=rampe(x,[(0,0),(.06,.25),(.13,1),(.24,.15),(.30,0),(1,0)])
        el=.60-.05*rec; d=V((0,-cos(el),sin(el))); c=V((0,yo,zp))-d*rec; to=(m['treuil'] if g=='attaque' else x*tau/8 if g=='marche' else .0)
        Q=[rond('tub',(0,0,-.72),[(.001,.0),(.10,.0),(.215,.07),(.250,.22),(.215,.32),(.195,.80),(.190,1.30),(.225,1.40),(.262,1.62),(.225,1.62),(.165,1.36),(.001,1.30)],X.nuit,30)]+[anneau('cer',(0,0,z),r_-.03,r_+.030,l,X.dore,36) for z,r_,l in((-.56,.240,.09),(-.36,.205,.06),(-.06,.200,.12),(.34,.192,.06),(.66,.215,.09),(.855,.252,.07))]+[cyl('fnd',(0,0,.60),.150,.150,.012,X.runes,24)]+[o for i in range(6) for o in spheres([(.232*cos(tau*i/6),.232*sin(tau*i/6),0)],.030,X.gemmev,2)]+[rond('cul',(0,0,-.72),[(.001,-.20),(.045,-.19),(.060,-.15),(.040,-.10),(.10,-.05),(.13,.02)],X.dore,20)]
        Q+=[tube('run',[(.203*cos(b)*k_,.203*sin(b)*k_,z) for b,z,k_ in P_],.012,X.runes,res=2) for i in range(8) for a_ in(tau*i/8,) for P_ in([(a_,.10,1),(a_,.28,.985)],[(a_-.16,.14,1),(a_,.21,.99),(a_+.16,.14,1)])]+etoile_plate((0,0,0),.001)[:0]
        Q+=[tube('gri',[(.235*cos(b),.235*sin(b),.80),(.360*cos(b),.360*sin(b),1.06),(.320*cos(b),.320*sin(b),1.28),(.205*cos(b),.205*sin(b),1.44)],lambda u:.040*(1.06-.85*u),X.dore,res=4) for b in(pi/2,pi/2+tau/3,pi/2+2*tau/3)]
        t_=1-.62*tir; Q+=gemme_((0,0,.94-.02*t_),.62*t_,X.gemme,.275,6,.2+to*.3)
        N_=[tube('ann',[(.46*cos(q),.46*sin(q),0) for q in np.linspace(0,tau,41)],.018,X.dore,res=3)]+[o for i in range(6) for o in etoile3((0,0,0),.070,0)]; k=0
        for o in N_[1:]: b=tau*k/6; k+=1; o.matrix_basis=M.Rotation(b,4,'Z')@M.Translation((.46,0,0))@M.Rotation(pi/2,4,'X')@M.Rotation(pi/2,4,'Y')@o.matrix_basis
        for o in N_: o.matrix_basis=M.Translation((0,0,1.10))@M.Rotation(.16,4,'X')@M.Rotation(to*.7,4,'Z')@o.matrix_basis
        Q+=N_
        if ecl>.02:   # l'éclair du départ
            e_=etoile_plate((0,0,1.62),.62*ecl,.2,X.runes,8,.10*ecl)+spheres([(0,0,1.58)],.165*ecl,X.runes,3)+[tube('ray',[(.10*cos(b),.10*sin(b),1.62),(.46*ecl*cos(b),.46*ecl*sin(b),1.72+.42*ecl)],lambda u:.026*(1.02-u),X.runes,res=2) for b in(tau*i/7+.3 for i in range(7))]; Q+=e_
        q=M.Translation(c)@M(((1,0,0,0),(0,sin(el),-cos(el),0),(0,cos(el),sin(el),0),(0,0,0,1)))@M.Scale(KT,4)
        for o in Q: o.matrix_basis=q@o.matrix_basis
        return P+lot(Q)
    return O,anime
ENGINS.update({'orc-belier':dict(f=belier_orque,base='belier',ech=.90,cadre=(780,600,390,350),gestes=GESTES['belier'],mat=mat_orq),'mage-belier':dict(f=belier_runique,base='belier',ech=.90,cadre=(780,640,390,390),gestes=GESTES['belier'],mat=mat_mag),
 'orc-lance-rocs':dict(f=lance_rocs,base='catapulte',cadre=(620,640,310,410),gestes=GESTES['catapulte'],mat=mat_orq),'mage-canon':dict(f=canon_astral,base='catapulte',cadre=(620,640,310,410),gestes=GESTES['catapulte'],mat=mat_mag)})
from engins_soleil import POUR as DU_SOLEIL
ENGINS.update(DU_SOLEIL)
if sys.argv[1:2] and sys.argv[1].startswith('nor-'): from engins_nor import POUR as DU_NORD; ENGINS.update(DU_NORD)
if sys.argv[1:2] and sys.argv[1].startswith('mor-'): from engins_morts import POUR as DES_MORTS; ENGINS.update(DES_MORTS)
if sys.argv[1:2] and sys.argv[1].startswith('sam-'): from engins_samourais import POUR as DES_SAMOURAIS; ENGINS.update(DES_SAMOURAIS)
if sys.argv[1:2] and sys.argv[1].startswith('jun-'): from engins_jungle import POUR as DE_LA_JUNGLE; ENGINS.update(DE_LA_JUNGLE)
if __name__=='__main__': principal()
