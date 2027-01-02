# navires_boreens.py : les navires des Boréens : la barque de pêche, le drakkar, le grand drakkar. Chargé par navires.py (mêmes commandes, mêmes noms de gestes).
#   navires.py nor-barque|nor-drakkar|nor-grand-drakkar essai|rendu|reflet|ombre …
# Repère de navires.py : la proue vers -Y, la flottaison à z=0, une unité par mètre. L'équipage vient de equipage_nor.py.
from coques_nor import *
from coques_nor import _bloc,_ruban
from boreens_bat2 import poisson_b,acier
import random
voile_,vergue,greement,bout,lisse,pont,homme=NV.voile,NV.vergue,NV.greement,NV.bout,NV.lisse,NV.pont,NV.homme
def prepare():
    """les matières du Nord, posées à la place de celles de navires.py"""
    if getattr(X,'nor_nav',False): return
    matieres_bor(); matieres_nor(); X.nor_nav=True; X.nor_leger=NV.ALLEGEUR is leger; NV.ALLEGEUR=NV.ALLEGEUR or assemble
def assemble(R):
    """les pièces d'une figure (cent quarante !) en un seul objet : elles ont toutes le même repère, et les matières gardent leurs coordonnées"""
    S_=bpy.context.scene.collection
    for r in R: S_.objects.link(r)
    with bpy.context.temp_override(active_object=R[0],object=R[0],selected_objects=R,selected_editable_objects=R): bpy.ops.object.join()
    r=R[0]; [c_.objects.unlink(r) for c_ in list(r.users_collection)]; return [r]
# ---- le gréement
def voile_n(W,Hv,z1,y0,creux,phase=0,raies=8,noeud_=.62,flot=.02,nx=32,nz=22):
    """la grande voile de laine, à raies verticales du camp ; au milieu, un nœud d'entrelacs brodé sur les deux faces"""
    O,f=voile_(W,Hv,z1,y0,creux,'raies',phase,False,.94,nx,nz,flot); o=O[0]; o.data.materials[2]=X.brode
    for q in o.data.polygons: i=q.index%nx; q.material_index=int((i+.5)/nx*raies)%2
    if noeud_:
        a_,v_=noeud_/W,noeud_/2/Hv; T_=np.linspace(0,tau,90,False); m=36; J=(0,.25,.5,.75,1.)
        for d,n in((.010,-1),(-.010,1)):
            P=lambda x,y,z:f(a_*x*.98,.47-v_*y*.98,d*(1.9+.6*z)); O.append(_ruban('noeud',[([P((sin(t)+2*sin(2*t))/2.75,(cos(t)-2*cos(2*t))/2.75,-sin(3*t)) for t in T_],True),([P(.60*sin(t),.60*cos(t),sin(6*t)) for t in T_],True)],noeud_*.082,.008,X.bleui,(0,n,0)))
            O.append(objet('fond_n',[f(a_*1.24*r*cos(tau*i/m),.47-v_*1.24*r*sin(tau*i/m),d) for r in J for i in range(m)],[(k*m+i,k*m+(i+1)%m,(k+1)*m+(i+1)%m,(k+1)*m+i) for k in range(4) for i in range(m)],X.voile,True)); O.append(tube('cercle_n',[f(a_*1.24*cos(t),.47-v_*1.24*sin(t),d*1.2) for t in np.linspace(0,tau,37)],.016,X.bleui,res=1))
    return O,f
def mat_n(p,h,r=.05):
    """le mât : pin écorcé, colliers de corde, girouette de laiton"""
    p=V(p); return troncs_('mat',[(p,p+Z*h,r,r*.62)],X.pontb,None,12,.02)+[q for z in(.12,.36,.93) for q in liens(p+Z*h*z,r*(1.12-.35*z),4,e=.009)]+[tube('pt',[p+Z*h,p+Z*(h+.10)],.012,X.fer,res=2)]
def vergue_n(W,z1,y0,r): return troncs_('ver',[((-W/2-.12,y0,z1),(0,y0,z1),r*.62,r),((0,y0,z1),(W/2+.12,y0,z1),r,r*.62)],X.pontb,None,10,.02)
# ---- les avirons et leurs hommes
def aviron(p,s,lg,phase,plonge=.10,leve=.24,ouv=.34,rr=.018,dedans_=.44):
    """un aviron : la poignée dans les mains du rameur assis à .36 du plat-bord ; dans l'eau pendant la première moitié du geste"""
    a=phase%1; dans=a<.52; q=a/.52 if dans else (a-.52)/.48; b=ouv*(cos(pi*q) if dans else -cos(pi*q)); h=-plonge*sin(pi*min(1,max(0,q)))**.5 if dans else leve*sin(pi*q); p=V(p); e=V((p.x+s*lg*cos(b),p.y-lg*sin(b),h)); d=(e-p).normalized(); dans and NV.TRACES.append((round(e.x,3),round(e.y,3)))
    w=d.cross(Z).normalized() if dans else (d.cross(Z).normalized()*.35+Z).normalized(); w=(w-d*(w@d)).normalized(); k=d.cross(w); O=troncs_('rame',[(p-d*dedans_,e-d*.30,rr*.92,rr)],X.pontb,None,8,.02)
    B=[(-.44,.020,.018),(-.34,.046,.012),(-.10,.060,.009),(0,.052,.006)]; n=len(B); u=k if dans else w; n_=w if dans else k; vs=[]
    for t,l,ep in B: c=e+d*t; vs+=[c-u*l-n_*ep*.4,c+n_*(-ep),c+u*l-n_*ep*.4,c+n_*ep]
    fs=[(4*i+j,4*i+(j+1)%4,4*i+4+(j+1)%4,4*i+4+j) for i in range(n-1) for j in range(4)]+[(3,2,1,0),(4*n-4,4*n-3,4*n-2,4*n-1)]; return O+[_bloc('pelle',vs,fs,[tuple(v*2) for v in vs],[X.bord])]
def coffre(p,l=.32,h=.22,g=0): x,y,z=p; return madriers('coffre',[((x-l/2,y,z+h/2),(x+l/2,y,z+h/2),.22,h)],[X.clin,X.bord,X.pontb][g%3],.012,.004)+madriers('coffre_c',[((x-l/2-.01,y,z+h+.012),(x+l/2+.01,y,z+h+.012),.24,.03)],X.bord,.008,.004)+[boite('ferr',x+k*l*.32-.012,x+k*l*.32+.012,y-.117,y+.117,z+.02,z+h+.030,X.fer,.002) for k in(-1,1)]
def rameurs(c,S,zport,pl,g,x,lg,ouv=.34,s_=.60,visibles=None,xh=.36,copies=1):
    """les avirons d'un pont ; visibles : les bancs où l'on voit les hommes ; hors marche, les avirons sont levés, les hommes attendent"""
    O=[]; ph=x if g=='marche' else .76+.02*sin(tau*x); i_=int(round(ph*8))%8
    for i,t in enumerate(S):
        for s in(-1,1):
            q=c.p(t,c.u_a(t,zport),s); O+=aviron((q.x+s*.02,q.y,zport),s,lg,ph,ouv=ouv)
            if visibles is None or i in visibles: O+=homme(f'rameur{i_}',(q.x-s*xh,q.y-.324*s_/.6,pl),pi,s_)
    return O
def gouvernail_n(c,t=.075,s=-1,lg=1.0,r=.026,poing=None,bras=.30):
    """la rame de gouverne, à tribord : large pale de chêne, estrope de cuir, barre vers l'intérieur. poing : la hauteur où la main du barreur la tient ; elle rend ce point-là
    (la barre suit la main fermée : equipage_nor.barrer la tient le long de -.9, -.42, .05)"""
    p=c.p(t,1,s,.055); e=V((p.x+s*.05,p.y+.20*lg,-.34*lg)); h=(p-e).normalized(); a=p+h*(.34*lg if poing is None else (poing+.05*bras-p.z)/h.z+.05); b_=V((-s*.40*lg,-.04,.03)) if poing is None else V((-s*.905,.422,-.050))*(bras+.05); d=(e-a).normalized(); L_=(e-a).length; w=V((s,0,0)); k=d.cross(w).normalized(); P=[(0,r,r),(.45,r*1.1,r*1.1),(.58,.060*lg,.020),(.80,.105*lg,.016),(.95,.095*lg,.010),(1.0,.060*lg,.006)]; vs=[];K=8
    for u,l,ep in P: vs+=[a+d*(L_*u)+k*(l*cos(tau*j/K))+w*(ep*sin(tau*j/K)) for j in range(K)]
    n=len(P); fs=[(K*i+j,K*i+(j+1)%K,K*i+K+(j+1)%K,K*i+K+j) for i in range(n-1) for j in range(K)]+[tuple(range(K-1,-1,-1)),tuple(K*(n-1)+j for j in range(K))]
    return [_bloc('gouv',vs,fs,[((v-a)@d*2,(v-a)@k*2,(v-a)@w*2) for v in vs],[X.pontb],lisse=True)]+liens(p-V((s*.01,0,.02)),.040,4,tuple(d),.011)+troncs_('barre',[(a+d*.05,a+d*.05+b_,.018,.014)],X.bord),a+d*.05+(b_*.85 if poing is None else b_*(bras/(bras+.05)))
def barreur(g,z,s): return homme('nor-barreur',(g.x+.36*s,g.y+.24*s,z),0,s)   # le poing droit sur la barre
def rivets(c,U_,k=34,r=.011,t0=.07,t1=.93): return spheres([c.p(t0+(t1-t0)*i/(k-1),u,s,.020) for u in U_ for i in range(k) for s in(-1,1)],r,X.ferclair)
def fanion_n(p,l=.8,h=.34,phase=0.):
    """la bannière en quart de cercle des gens du Nord : laine du camp, bord brodé, franges au vent (vers l'arrière)"""
    f=lambda u,v,d=0:V((p[0]+.10*u*sin(5.5*u-phase*tau+v)+d,p[1]+l*u,p[2]-h*v*(1-.80*u**1.6)-.06*u+.02*sin(6*u-phase*tau))); nx,nz=14,6
    o=objet('fanion',[f(i/nx,j/nz) for j in range(nz+1) for i in range(nx+1)],[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(nz) for i in range(nx)],X.drap,True); o.modifiers.new('e','SOLIDIFY').thickness=.008
    return [o]+[tube('ourlet',[f(i/nx,.97,d) for i in range(nx+1)],.011,X.brode,res=1) for d in(0,)]+[tube('frange',[f((i+.5)/7,1),f((i+.5)/7,1)+V((0,.05,-.05))],.007,X.brode,res=1) for i in range(7)]
# ============ LA BARQUE DE PÊCHE
def barque():
    prepare(); graine(401); random.seed(401); c=CoqueN(3.45,1.22,.40,.22,.36,.32,2.0,2.2,2.8,5); O=coque_nor(c,6,[X.brai,X.brai,X.clin,X.bord,X.clin,X.bord],.017,34,9)+rivets(c,(.50,.68,.84),22,.010)
    # deux étraves sans monstre : une crosse sculptée devant, une courte derrière
    for sg,(t_,h,r) in((1,((.80,.88,.94,.975),.34,.105)),(-1,((.20,.12,.06,.025),.20,.075))):
        b=c.p(.998 if sg>0 else .002,1); f=[V((0,c.y(t),c.zk(t)-.010)) for t in t_]; m=22; cy,cz=b.y-sg*.10+sg*r*.95,b.z+h; S=[V((0,cy-sg*r*(1-.76*i/m)*cos(1.2*tau*i/m-.1),cz+r*(1-.76*i/m)*sin(1.2*tau*i/m-.1))) for i in range(m+1)]
        P=courbe(f+[V((0,b.y-sg*.045,b.z*.98)),V((0,b.y-sg*.095,b.z+h*.5))],6)+S; O+=membrure(P,lambda s:.062*(1.08-.40*s),lambda s:.13*(.55+.45*min(1,s*3))*(1-.60*max(0,(s-.45)/.55)),X.bord); n=len(P); sg>0 and O.extend(tresse_c(P[int(n*.40):int(n*.62)],lambda t:.030,lambda t:.105,pas=.20))
    O+=fond_n(c,.035)+pont(c,.06,.13,.88,.095,.10)+pont(c,.36,.735,.935,.075,.045)+pont(c,.35,.07,.240,.075,.045)
    for t in(.33,.50,.69): w=c.large(t,.32)-.02; O+=madriers('banc',[((-w,c.y(t),.315),(w,c.y(t),.315),.16,.040)],X.pontb,.010)
    # à bord : la pêche en paniers, le filet, les lignes de fond, l'ancre, le fanal
    O+=NV.panier((-.27,c.y(.41),.075),.155,.16,13)+NV.panier((.27,c.y(.60),.075),.145,.15,11)+NV.panier((-.20,c.y(.815),.38),.100,.11,8)+NV.tas_filet((.14,c.y(.30),.10),.42)+NV.rouleau((-.03,c.y(.885),.385),.090,4)+tonneau_b((-.30,c.y(.265),.07),.105,.25)+NV.ancre_((.02,c.y(.925),.40),.5,.46)
    O+=[tube('avi',[c.p(.33,1,s,-.10)+V((0,.35,.050)),c.p(.75,1,s,-.10)+V((0,-.02,.030))],.016,X.pontb,res=2) for s in(-1,1)]+NV.spheres([c.p(t,.80,s,.06) for t,s in((.30,1),(.36,1),(.62,-1),(.68,-1))],.050,X.liege)
    O+=pavois_n(c,(.238,.84),lambda t:c.zs(t)-.07,.115); g_,h_=gouvernail_n(c,.17,-1,.82,.022,.355+.98*.82,.22)   # (le barreur se tient là où la coque est assez large pour ses deux bottes)
    O+=g_
    ym=c.y(.56); zm=2.25; O+=mat_n((0,ym,.05),zm,.044)
    # la perche aux morues, du mât à une fourche plantée devant le barreur : plus loin, elle lui passerait dans le flanc
    z_=1.02; A_,B_=V((-.13,c.y(.262),z_)),V((-.03,ym+.03,z_+.09)); O+=troncs_('perche',[(A_+(A_-B_).normalized()*.09,B_,.018,.016)],X.pontb)+troncs_('fourche',[((A_.x+s*.10,A_.y+.015*s,.07),(A_.x-s*.018,A_.y+.015*s,z_+.06),.017,.014) for s in(-1,1)]+[((0,c.y(.045),.38),(0,c.y(.030),z_-.24),.020,.016)],X.pontb)+liens(A_,.026,3,tuple((A_-B_).normalized()),.008)
    for i in range(6): q=A_.lerp(B_,.08+.148*i); O+=ici(poisson_b((0,0,0),U(.24,.30),U(-.4,.4)),(q.x,q.y,q.z+.01))
    O+=NV.fanal((0,c.y(.030),z_-.10),.9); b,e=c.p(.995,1),c.p(.006,1)
    def anime(g,x):
        fe=g=='recolte'; W,H_,z1=1.72,1.02,2.08; Q=vergue_n(W,z1,ym-.06,.028)
        if fe: Q+=NV.roulee(W,z1,ym-.06)
        else: q,f=voile_n(W,H_,z1,ym-.06,.34,x,6,.44,.02,24,16); Q+=q+[bout(f(s,1),c.p(.292,1,s),.0085,.04) for s in(-1,1)]
        top=V((0,ym,zm+.03)); Q+=[bout(top,(0,b.y-.05,b.z+.16),.009),*[bout(top,c.p(.80 if fe and s>0 else .315,1,s),.009) for s in(-1,1)]]   # (deux pataras écartés : un étai jusqu'à l'étambot passerait dans la poitrine du barreur)
        Q+=[bout(top-Z*.10,c.p(t+(.26 if fe and s>0 else 0),1,s),.0075) for t in(.42,.50) for s in(-1,1)]   # (du bord où l'on hale, les haubans passent devant : la place est au pêcheur)
        Q+=NV.pennon((0,ym-.03,zm+.12),.42,.10,x)
        if fe: Q+=homme(f'nor-haleur{int(round(x*8))%8}',(.13,c.y(.44),.07),pi/2,.84)+NV.filet_pendu(c,.32,.66,1,x)+homme('nor-pecheur-repos',(-.02,c.y(.14),.355),.5,.80)
        else: Q+=barreur(h_,.355,.82)+homme('nor-pecheur-repos',(.21,c.y(.81),.365),-1.2,.80)   # (à côté de l'étai, non dessus)
        return Q
    return c,O,anime
# ============ LE DRAKKAR
def drakkar():
    prepare(); graine(402); random.seed(402); c=CoqueN(5.9,1.44,.52,.26,.62,.58,2.2,2.4,3.4,6); O=coque_nor(c,8,[X.brai,X.brai,X.clin,X.bord,X.clin,X.bord,X.clin,X.bord],.017,46,13)+rivets(c,(.46,.58,.70,.82),38)
    E_,ha,hp=etraves(c,.50,.58,.090,.20,.52,.19); O+=E_; b,e=c.p(.995,1),c.p(.005,1)
    pl=.10; O+=fond_n(c,.05)+pont(c,pl,.05,.95)+pont(c,.37,.775,.95,.075,.04)+pont(c,.37,.055,.195,.075,.04)+madriers('front',[((-c.large(t,.3)+.05,c.y(t),.235),(c.large(t,.3)-.05,c.y(t),.235),.03,.27) for t in(.775,.195)],X.clin,.006)
    S=[.255+.072*i for i in range(7)]; zp=.545
    for i,t in enumerate(S):
        for s in(-1,1): q=c.p(t,1,s); O+=coffre((q.x-s*.36,q.y-.324,pl),.30,.21,i+s)+madriers('tolet',[(V((q.x,q.y+.035,q.z-.02)),V((q.x+s*.004,q.y+.030,q.z+.075)),.030,.030)],X.bord,.006)
    O+=pavois_n(c,[.262+.036*i for i in range(14)]+[.80,.845],lambda t:c.zs(t)-.050,.145)
    g_,h_=gouvernail_n(c,.11,-1,1.0,.026,.375+.98*.62); O+=g_; ym=c.y(.50); zm=3.02; O+=mat_n((0,ym,pl),zm-pl,.058)+madriers('etambrai',[((0,ym-.34,pl+.05),(0,ym+.34,pl+.05),.20,.12)],X.bord,.02)
    # à bord : barils, cordages, peaux roulées, ancre
    O+=tonneau_b((.12,c.y(.235),pl),.105,.26)+tonneau_b((-.13,c.y(.215),pl),.095,.22)+NV.rouleau((.02,c.y(.745),pl),.10,4)+NV.ancre_((.02,c.y(.925),.42),.5,.52)
    O+=barreur(h_,.375,.62)+homme('nor-garde',(-.02,c.y(.882),.375),.0,.62)
    O+=girouette((0,ym,zm+.05),.62)
    def anime(g,x):
        W,H_,z1=2.62,1.46,2.80; q,f=voile_n(W,H_,z1,ym-.075,.50 if g=='marche' else .38,x); Q=vergue_n(W,z1,ym-.075,.038)+q+greement(c,zm,ym,W,z1,f,tuple(ha+Z*.02),tuple(hp),(.36,.42,.575,.635))
        Q+=rameurs(c,S,zp,pl,g,x,1.46)
        A=((-.17,.832,.5),(.17,.815,-.4),(.13,.165,2.6))
        for k,(xx,t,r) in enumerate(A): Q+=homme(f'nor-tir{int(round(x*6))%6}' if g=='attaque' else 'nor-archere-repos',(xx,c.y(t),.375),(0 if k<2 else .25) if g=='attaque' else r,.62)
        return Q+NV.pennon((0,ym+.02,zm-.02),.72,.13,x)
    return c,O,anime
# ============ LE GRAND DRAKKAR
def bastingage(c,t0,t1,h=.26,k=8,ecus=True,z0=None):
    """le rempart de planches des châteaux, posé sur le plat-bord, et son rang d'écus"""
    O=[]; T_=[t0+(t1-t0)*i/k for i in range(k+1)]
    for s in(-1,1):
        P=[c.p(t,1,s,-.02) for t in T_]; O+=madriers('potelet',[(p-Z*.06,p+Z*(h+.05),.050,.050) for p in P],X.bord,.008)
        for j in range(3): O+=madriers('garde',[(a+Z*h*(.18+.32*j)+V((s*.03,0,0)),d+Z*h*(.18+.32*j)+V((s*.03,0,0)),.022,h*.31,(0,0,1)) for a,d in zip(P,P[1:])],[X.clin,X.bord,X.clin][j],.006,.004)
        O+=[tube('main',[p+Z*(h+.05) for p in P],.022,X.pontb,res=2)]
    return O+(pavois_n(c,[t0+(t1-t0)*(i+.5)/(k*1.0) for i in range(k)],lambda t:c.zs(t)+h*.52,.135,off=.060) if ecus else [])
def tente_n(p,l=1.15,w=.46,h=.72,raies=8):
    """la tente du jarl : toile rayée sur deux fermes croisées, dont les têtes s'enroulent en dragon"""
    vs=[];fs=[];mi=[]; n=raies*2; k=8
    for s in(-1,1):
        b=len(vs)
        for i in range(n+1):
            for j in range(k+1): u=j/k; vs.append((s*w*(1-u)+s*.0,-l/2+l*i/n,h*u-.045*sin(pi*u)*(1 if i%2 else .55)))
        for i in range(n): fs+=[(b+i*(k+1)+j,b+(i+1)*(k+1)+j,b+(i+1)*(k+1)+j+1,b+i*(k+1)+j+1) for j in range(k)]; mi+=[(i//2)%2]*k
    o=_bloc('tente',vs,fs,None,[X.voile,X.voileb],mi,True); o.modifiers.new('e','SOLIDIFY').thickness=.012; O=[o]+troncs_('faite',[((0,-l/2-.12,h+.01),(0,l/2+.12,h+.01),.024,.022)],X.pontb)
    for y in(-l/2-.03,l/2+.03):
        for s in(-1,1):
            u=V((-s*w,0,h)).normalized(); a=V((s*(w+.02),y+s*.018,0)); q=V((0,y+s*.018,h)); r=.055; e=q+u*.20; n_=V((u.z*-s,0,-u.x*-s)); P=[a.lerp(e,i/8) for i in range(9)]+[e+V((-s*r*(1-cos(t)*(1-.10*t)),0,r*sin(t)*(1-.10*t))) for t in np.linspace(.5,5.2,14)]
            O.append(tube('ferme',P,lambda v:.026*(1-.45*v),X.bord,res=3))
    return O+[objet('fondt',[(-w*.93,y,.01),(w*.93,y,.01),(0,y,h*.96)],[(0,1,2)],X.voile,False) for y in(l/2-.03,)]
    
def tour_n(l,p,z0,h):
    """le nid des archères : quatre poteaux croisés, un plancher, un rempart de planches et d'écus"""
    a,b=l/2,p/2; H=z0+h; O=troncs_('pied',[((sx*a*.92,sy*b*.92,z0),(sx*a,sy*b,H+.36),.042,.036) for sx in(-1,1) for sy in(-1,1)],X.bord)+madriers('croix',[((-a*.92,sy*(b+.01),z0+.10),(a*.98,sy*(b+.01),H-.10),.055,.030,(0,1,0)) for sy in(-1,1)]+[((a*.92,sy*(b+.03),z0+.10),(-a*.98,sy*(b+.03),H-.10),.055,.030,(0,1,0)) for sy in(-1,1)]+[((sx*(a+.01),-b*.92,z0+.10),(sx*(a+.01),b*.98,H-.10),.055,.030,(1,0,0)) for sx in(-1,1)],X.clin,.008)
    O+=madriers('plancher',[((-a-.05,-b+.05+(p-.1)*i/7,H),(a+.05,-b+.05+(p-.1)*i/7,H),p/8,.035) for i in range(8)],X.pontb,.008)
    for sy in(-1,1): O+=madriers('garde',[((-a+.045+l*i/9.6,sy*(b+.03),H+.02),(-a+.045+l*i/9.6,sy*(b+.03),H+.31+.03*(i%2)),l/9.6-.008,.026,(0,1,0)) for i in range(10)],X.bord,.008)
    for sx in(-1,1): O+=madriers('garde',[((sx*(a+.03),-b+.045+p*i/7.6,H+.02),(sx*(a+.03),-b+.045+p*i/7.6,H+.31+.03*(i%2)),p/7.6-.008,.026,(1,0,0)) for i in range(8)],X.bord,.008)
    for sy,k,sx in((-1,.22,0),(1,.22,0),(0,.0,1),(0,.0,-1)):
        for d in((-k,k) if sy else (-.18,.18)): o=ecu_l(.125,int(d*9)%3); q=V((d,sy*(b+.06),H+.17)) if sy else V((sx*(a+.06),d,H+.17)); o.matrix_basis=M.Translation(q)@V((sx,sy,0)).to_track_quat('Z','Y').to_matrix().to_4x4(); O.append(o)
    return O+[tube('barreau',[(-a-.06,k*.12,z0),(-a-.05,k*.12,H+.10)],.016,X.pontb,res=2) for k in(-1,1)]+[tube('barreau',[(-a-.055,-.12,z0+h*i/6),(-a-.055,.12,z0+h*i/6)],.012,X.pontb,res=1) for i in range(1,6)]
def grand_drakkar():
    prepare(); graine(403); random.seed(403); c=CoqueN(7.2,2.20,.98,.36,.72,.74,2.4,2.6,3.6,6); O=coque_nor(c,11,[X.brai,X.brai,X.brai,X.clin,X.bord,X.clin,X.bord,X.clin,X.bord,X.clin,X.bord],.019,48,15)+rivets(c,(.40,.49,.58,.66,.75,.84),44,.013)
    E_,ha,hp=etraves(c,.52,.62,.115,.26,.64,.24); O+=E_; b,e=c.p(.995,1),c.p(.005,1); O+=NV.lisse_(c,.70,.026,X.pontb,.022)
    pl=.30; z=1.06; O+=fond_n(c,pl-.05)+pont(c,pl,.22,.66)
    # les deux châteaux, leurs fronts de planches, leurs remparts d'écus
    for t0,t1,tf in((.645,.955,.645),(.045,.235,.235)):
        w=c.large(tf,.9)-.03; O+=pont(c,z,t0,t1,.095,.004)+[objet('sous',[(s_*(c.large(t0+(t1-t0)*i/12,z)-.01),c.y(t0+(t1-t0)*i/12),z-.03) for i in range(13) for s_ in(-1,1)],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(12)],X.brai,False)]+madriers('front',[((x,c.y(tf),pl-.02),(x,c.y(tf),z),.115,.035,(0,1,0)) for x in np.arange(-w+.06,w-.04,.122)],X.clin,.008)+madriers('sommier',[((-w,c.y(tf),z-.02),(w,c.y(tf),z-.02),.07,.09)],X.bord,.012)
    O+=bastingage(c,.665,.90,.25,9)+bastingage(c,.122,.225,.25,4)+pavois_n(c,[.262+.0305*i for i in range(13)],lambda t:c.zs(t)-.050,.150)
    # les sabords de nage, sur toute la longueur
    S=[.205+.0605*i for i in range(10)]; zp=.72
    for t in S:
        for s in(-1,1): u=c.u_a(t,zp); q=M.Translation(c.p(t,u,s,.024))@c.n(t,u,s).to_track_quat('Z','Y').to_matrix().to_4x4(); B=[rond('sab',(0,0,0),[(.062,0),(.062,.012),(.040,.014),(.038,.002)],X.pontb,12),rond('san',(0,0,0),[(.040,.003),(.001,.004)],X.nuit,12)]; [setattr(o,'matrix_basis',q) for o in B]; O+=B
    vis=(2,3,4,5,6)
    for i in vis:
        for s in(-1,1): q=c.p(S[i],c.u_a(S[i],zp),s); O+=coffre((q.x-s*.44,q.y-.324,pl),.32,.21,i+s)
    ym=c.y(.42); zm=4.20; O+=mat_n((0,ym,pl),zm-pl,.085)+madriers('etambrai',[((0,ym-.42,pl+.06),(0,ym+.42,pl+.06),.28,.14)],X.bord,.02)+girouette((0,ym,zm+.05),.90)
    ty=c.y(.585); O+=ici(tour_n(.92,.74,pl,1.50),(0,ty,0)); hz=pl+1.50+.02
    O+=ici(tente_n(None,.80,.42,.70),(0,c.y(.170),z+.01))   # (la poupe reste libre : le barreur, sa barre et le garde y tiennent sans rien toucher)
    H_=.52; g_,h_=gouvernail_n(c,.095,-1,1.55,.034,z+.98*H_); O+=g_
    O+=tonneau_b((.30,c.y(.265),pl),.13,.32)+tonneau_b((-.02,c.y(.262),pl),.12,.30)+NV.rouleau((.45,c.y(.90),z),.11,4)+NV.ancre_((-.30,c.y(.905),z+.01),-.5,.72)+NV.rouleau((-.10,c.y(.655),z),.10,4)
    O+=blocs('boulet',[((-.52+.115*(i%3)-.05*(i//3%2),c.y(.670)+.105*(i//3)-.02,z+.055+(.075 if i>5 else 0)),(.055,.055,.050),i) for i in range(8)],X.moellon,.45,.10)
    H_=.52; O+=homme('nor-garde',(.30,3.06,z),-.5,H_)+barreur(h_,z,H_)+homme('nor-lancier-repos',(.36,c.y(.862),z),-.2,H_)+homme('nor-lancier-repos',(-.36,c.y(.862),z),.2,H_)+homme('nor-pecheur-repos',(.46,c.y(.715),z),pi/2+.4,H_)+homme('nor-porteur',(-.50,c.y(.60),pl),-.6,H_)
    O+=troncs_('hampe',[((.0,c.y(.040),z-.2),(.0,c.y(.040)+.05,z+1.72),.026,.020)],X.pontb)
    def anime(g,x):
        W,Hv,z1=3.40,1.92,3.92; q,f=voile_n(W,Hv,z1,ym-.10,.60 if g=='marche' else .45,x,10,.92,.02,40,26); Q=vergue_n(W,z1,ym-.10,.055)+q+greement(c,zm,ym,W,z1,f,tuple(ha+Z*.02),tuple(hp),(.30,.345,.49,.535),.011)
        Q+=rameurs(c,S,zp,pl,g,x,1.62,.30,.60,vis,.44)
        at=g=='attaque'; br=.02 if not at else (.02+1.32*lisse(0,.16,x) if x<.45 else 1.34-1.32*lisse(.45,1,x)); Q+=NV.catapulte_nav((0,c.y(.755),z),br,.98)
        for k,(xx,yy) in enumerate(((-.26,-.16),(.26,-.16),(.02,.16))): Q+=homme(f'nor-tir{int(x*6+k*2)%6}' if at else 'nor-archere-repos',(xx,ty+yy,hz),0 if at else(.3,-.4,2.2)[k],H_)
        return Q+NV.pennon((0,ym+.03,zm-.04),1.0,.17,x)+fanion_n((0,c.y(.040)+.05,z+1.68),.86,.44,x+.4)
    return c,O,anime
# ---- la vue à 360° : un équipage qu'on tourne sous tous les angles, mais de loin
def _copie(me,q,ou):
    """les attributs de point de `me` (teinte, position au repos…) donnés à `q` : le point i de q prend ceux du point ou[i]"""
    for at in me.attributes:
        if at.domain!='POINT' or at.name[0]=='.' or at.name=='position' or at.data_type not in('FLOAT_VECTOR','FLOAT_COLOR','BYTE_COLOR','FLOAT'): continue
        d,ch={'FLOAT_VECTOR':(3,'vector'),'FLOAT_COLOR':(4,'color'),'BYTE_COLOR':(4,'color'),'FLOAT':(1,'value')}[at.data_type]; a=np.empty(len(at.data)*d,np.float32); at.data.foreach_get(ch,a); q.attributes.new(at.name,at.data_type,'POINT').data.foreach_set(ch,a.reshape(-1,d)[ou].reshape(-1))
def _mat_toison(m):
    """la matière du poil, mouchetée de mèches d'ombre et de lumière : l'enveloppe n'a plus de brins pour en faire"""
    n=m.name.split('.')[0]+'_toison'
    if n in bpy.data.materials: return bpy.data.materials[n]
    m=m.copy(); m.name=n; t=m.node_tree; b=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED'); e=b.inputs['Base Color']; L=t.links; at=t.nodes.new('ShaderNodeAttribute'); at.attribute_name='meche'; mu=t.nodes.new('ShaderNodeMix'); mu.data_type='RGBA'; mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=1
    v=t.nodes.new('ShaderNodeMapping'); v.inputs['Scale'].default_value=(34,34,11); z=t.nodes.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=1; z.inputs['Detail'].default_value=2; c=t.nodes.new('ShaderNodeValToRGB'); c.color_ramp.elements[0].position=.36; c.color_ramp.elements[0].color=(.52,.51,.50,1); c.color_ramp.elements[1].position=.60; c.color_ramp.elements[1].color=(1.12,1.11,1.09,1)
    L.new(at.outputs['Vector'],v.inputs['Vector']); L.new(v.outputs['Vector'],z.inputs['Vector']); L.new(z.outputs[0],c.inputs[0])
    if e.is_linked: L.new(e.links[0].from_socket,mu.inputs[6])
    else: mu.inputs[6].default_value=e.default_value
    L.new(c.outputs[0],mu.inputs[7]); L.new(mu.outputs[2],e); return m
def _pelages(P):
    """les mèches de toutes les fourrures d'une figure : racines, élans, et de quoi leur emprunter leur couleur"""
    from scipy.spatial import cKDTree
    A=[];L=[];Q=[]
    for w,me in enumerate(P):
        m=len(me.polygons)//15; k=len(me.vertices)//m; c=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',c); b=c.reshape(m,k,3); r=b[:,:3].mean(1); A.append(r); L.append(b[:,-1]-r); Q+=[(w,i*k) for i in range(m)]
    A=np.concatenate(A); return A,np.concatenate(L),np.array(Q),cKDTree(A)
def _toison(o,bm,faces,pel,P,maille,rng,mini=24):
    """la fourrure de la vue à 360° : le vêtement qui la porte, gonflé dans le sens du poil, bosselé, au bord déchiqueté — une seule enveloppe, sans mèche qui dépasse. Les facettes de l'étoffe qu'elle cache s'en vont"""
    import bmesh; A,L,Q,arbre=pel; b2=bm.copy(); b2.faces.ensure_lookup_table(); ids={q.index for q in faces}; bmesh.ops.delete(b2,geom=[q for q in b2.faces if q.index not in ids],context='FACES'); bmesh.ops.remove_doubles(b2,verts=b2.verts,dist=.0008); b2.normal_update()
    S_=bpy.context.scene.collection; q=bpy.data.meshes.new('toison'); b2.to_mesh(q); b2.free(); [q.attributes.remove(q.attributes[a]) for a in [a.name for a in q.attributes] if a in q.attributes and a not in('position',) and a[0]!='.' and not q.attributes[a].is_required]; aire=sum(p.area for p in q.polygons); k=max(mini,2*aire/maille**2)/max(1,len(q.polygons))
    if k<.9: r=bpy.data.objects.new('t',q); S_.objects.link(r); d=r.modifiers.new('d','DECIMATE'); d.ratio=k; bpy.context.view_layer.update(); q=bpy.data.meshes.new_from_object(r.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(r)
    bm=bmesh.new(); bm.from_mesh(q); bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=9); bmesh.ops.triangulate(bm,faces=bm.faces); [bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if v.is_boundary],factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True) for _ in range(2)]; bm.normal_update(); C=np.array([v.co[:] for v in bm.verts]); d_,i_=arbre.query(C,k=6); w=1/(d_+.004); w/=w.sum(1)[:,None]; E=(L[i_]*w[...,None]).sum(1)
    if sum(v.normal.dot(V(e)) for v,e in zip(bm.verts,E))<0: bmesh.ops.reverse_faces(bm,faces=bm.faces); bm.normal_update()
    lib=[v.is_boundary for v in bm.verts]; pos=[]
    for v,e,f in zip(bm.verts,E,lib):
        n=v.normal; e=V(e); h=max(0,e.dot(n)); t=e-n*h; de=sum((w.other_vert(v).co-v.co for w in v.link_edges if not w.is_boundary),V((0,0,0))) if f else None; t=t*-.25 if f and de.dot(t)>0 else t   # (là où le poil part vers le dedans, le bord ne recule pas : il découvrirait la couture)
        pos.append(v.co+n*min(.024,max(.010,h*.75))*(.35 if f else 1)*U(.8,1.25)+t*((U(.55,1.0)) if f else U(.30,.50)))
    for v,p in zip(bm.verts,pos): v.co=p
    bm.to_mesh(q); bm.free(); pr=Q[i_[:,0]]; W=int(np.bincount(pr[:,0]).argmax()); me=P[W]; q.materials.clear(); q.materials.append(_mat_toison(me.materials[0])); ou=np.where(pr[:,0]==W,pr[:,1],Q[Q[:,0]==W][0,1]) ; _copie(me,q,ou+rng.integers(6,13,len(ou))); q.attributes.new('meche','FLOAT_VECTOR','POINT').data.foreach_set('vector',C.astype(np.float32).reshape(-1)); return bpy.data.objects.new('toison',q)
def _calotte(N,tours=(0,20,40,58,76,94,110),k=14):
    """la chevelure nattée : une calotte pleine, moulée sur les nattes (sans elle, une fois simplifiées, on voit le jour entre elles) ; rend aussi le centre du crâne"""
    P=np.concatenate([np.array([v.co[:] for v in o.data.vertices]) for o in N]); z=P[P[:,2]>P[:,2].max()-.13]; w=np.linalg.lstsq(np.c_[2*z,np.ones(len(z))],(z**2).sum(1),rcond=None)[0]; c0=w[:3]; U=P-c0; r=np.linalg.norm(U,axis=1); U/=r[:,None]; ax=V(U.mean(0)).normalized(); a=ax.orthogonal().normalized(); b=ax.cross(a); vs=[];ok=[];ou=[]
    for t in tours:
        for i in range(k):
            f=tau*i/k; d=np.array(ax*cos(math.radians(t))+(a*cos(f)+b*sin(f))*sin(math.radians(t))); g=U@d; v=g>cos(math.radians(17)); ok.append(v.sum()>=6); e=np.argmax(g); vs.append(tuple(c0+d*(np.percentile(r[v],80) if ok[-1] else .1))); ou.append(int(e))
    F=[f for j in range(len(tours)-1) for i in range(k) for f in((j*k+i,(j+1)*k+i,(j+1)*k+(i+1)%k),(j*k+i,(j+1)*k+(i+1)%k,j*k+(i+1)%k)) if all(ok[z] for z in f) and not(j==0 and f[2]==(i+1)%k)]
    F=[f if (V(vs[f[1]])-V(vs[f[0]])).cross(V(vs[f[2]])-V(vs[f[0]])).dot(V(vs[f[0]])-V(c0))>0 else f[::-1] for f in F]; tout=np.concatenate([[len(o.data.vertices)] for o in N]).cumsum(); q=bpy.data.meshes.new('calotte'); q.from_pydata(vs,[],F); q.materials.append(N[0].data.materials[0])
    m0=N[0].data; n0=len(m0.vertices); P0=P[:n0]; _copie(m0,q,np.array([int(np.argmin(((P0-np.array(v))**2).sum(1))) for v in vs])); return q,V(c0)
def _rivets(bm,petit=.030):
    """les têtes de clous d'une pièce s'en vont : simplifiées avec elle, elles mangeaient toute la part du dôme"""
    import bmesh; faits=set(); mort=[]
    for q0 in bm.faces:
        if q0 in faits: continue
        pile=[q0]; lot=[]; faits.add(q0)
        while pile: q=pile.pop(); lot.append(q); [(faits.add(w),pile.append(w)) for v in q.verts for w in v.link_faces if w not in faits]
        P=np.array([v.co[:] for q in lot for v in q.verts])
        if np.linalg.norm(np.ptp(P,axis=0))<petit: mort+=lot
    bmesh.ops.delete(bm,geom=mort,context='FACES')
def _cote_ouvert(me,D_):
    """le jeu montre chaque facette des deux côtés avec une seule couleur : on la tourne vers le côté d'où on la voit le plus (l'intérieur d'un col, le revers d'un pan), sinon c'est son dos à l'ombre qui se cuit, noir"""
    import bmesh; from mathutils.bvhtree import BVHTree; bm=bmesh.new(); bm.from_mesh(me); bm.normal_update(); T_=BVHTree.FromBMesh(bm); dos=set()
    for q in bm.faces:
        n_=q.normal; c0=q.calc_center_median(); P_=[c0]+[c0.lerp(v.co,.6) for v in q.verts]; s=0
        for d in D_:
            k=d.dot(n_)
            if abs(k)>.05: s+=k*sum(T_.ray_cast(p+n_*(.0015 if k>0 else -.0015),d)[0] is None for p in P_)
        if s<-.02: dos.add(q)
    bmesh.ops.split_edges(bm,edges=[e_ for e_ in bm.edges if len({q in dos for q in e_.link_faces})==2]); [q.normal_flip() for q in dos if q.is_valid]; print('  facettes tournées vers le jour :',len(dos),'sur',len(bm.faces)); bm.to_mesh(me); bm.free(); me.update()
def _os_leger(o,tete,e,fin):
    """(les Sans-Repos) un squelette sculpté par calcul : ses facettes regardent dedans, on les prenait toutes pour cachées ; retourné, puis allégé d'un bloc, le crâne (fin) à part du reste (e),
    avant qu'on ne trie ce qui se voit : un os déjà ouvert se broie en simplifiant"""
    import bmesh; me=o.data; me.calc_loop_triangles(); c=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',c); c=c.reshape(-1,3); t=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',t); t=t.reshape(-1,3)
    if (c[t[:,0]]*np.cross(c[t[:,1]],c[t[:,2]])).sum()<0: me.flip_normals()
    b0=bmesh.new(); b0.from_mesh(me); L_=[]; pres=lambda q:tete is not None and (q.calc_center_median()-tete).length<.150
    for haut in(True,False):
        b=b0.copy(); bmesh.ops.delete(b,geom=[q for q in b.faces if pres(q)!=haut],context='FACES')
        if len(b.faces):
            k=2*sum(q.calc_area() for q in b.faces)/(fin if haut else e)**2/len(b.faces); m=bpy.data.meshes.new('os'); [m.materials.append(x) for x in me.materials]; b.to_mesh(m); q=bpy.data.objects.new('t',m); bpy.context.scene.collection.objects.link(q)
            if k<1: d=q.modifiers.new('d','DECIMATE'); d.ratio=k; bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); m=bpy.data.meshes.new_from_object(q.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)
            bpy.data.objects.remove(q); L_.append(m)
        b.free()
    b0.clear(); [b0.from_mesh(m) for m in L_]; b0.to_mesh(me); b0.free(); me.update()
def _vannerie(o,n):
    """un chapeau, un panier tressés : mille brins qui s'effilochent en s'allégeant ; une enveloppe les remplace (le panier garde sa bouche ouverte)"""
    import bmesh; bm=bmesh.new(); bm.from_mesh(o.data); i_=max(range(len(o.data.materials)),key=lambda i:sum(q.material_index==i for q in bm.faces)) if len(o.data.materials) else 0
    bmesh.ops.convex_hull(bm,input=bm.verts); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bm2=bmesh.new(); c=[v.co.copy() for v in bm.verts]; bm.free(); [bm2.verts.new(x) for x in c]; h=bmesh.ops.convex_hull(bm2,input=bm2.verts); bmesh.ops.delete(bm2,geom=list({*h['geom_interior'],*h['geom_unused']}),context='VERTS') if h['geom_interior'] or h['geom_unused'] else None; bmesh.ops.recalc_face_normals(bm2,faces=bm2.faces)
    if n=='panier':
        haut=[q for q in bm2.faces if q.normal.z>.80]
        if haut: r=bmesh.ops.inset_region(bm2,faces=haut,thickness=.012,use_even_offset=True); [setattr(v,'co',v.co-V((0,0,.07))) for v in {v for q in haut if q.is_valid for v in q.verts}]
    for q in bm2.faces: q.material_index=i_; q.smooth=n!='panier'
    me=bpy.data.meshes.new(o.data.name); [me.materials.append(x) for x in o.data.materials]; bm2.to_mesh(me); bm2.free(); o.data=me
def leger(Q,e=.085,g=4):
    """une figure d'équipage pour la vue à 360° : la menue quincaillerie s'en va, puis tout ce qu'on ne voit jamais (doublures, peau sous l'étoffe) ; ce qui reste
    tient en larges facettes, la tête en plus fines, et la fourrure en une enveloppe (_toison). Rend un seul objet"""
    import bmesh; from mathutils.bvhtree import BVHTree; R=[]; orient=Q[0].name.startswith(('sam-','jun-')); banc=Q[0].name.startswith(('rameur','mor-rameur','sam-rameur','jun-pagayeuse')); e=.130 if banc else e; RIEN=('bandelette','lacet','clou','semelle','guetre','jonc','bague','oeil','bride','lien','filet','entrelacs')+(('besace','mollet') if banc else ())+(('halo','bandes_j','bandes_p','l') if banc else ('halo',))+(('corde','cordon','gland','coque','point','perle-c','disque','lisiere','pendant','grelot')+(('jupe','tassette','jambiere','genouillere','mollet','besace') if banc else ()) if orient else ())   # (un rameur est assis au fond : ses jambes ne se voient pas)
    rng=np.random.default_rng(g); lit=lambda q,ch,n,t=np.float32:(lambda a:(q.foreach_get(ch,a),a)[1])(np.empty(n,t)); S_=bpy.context.scene.collection; sorte=lambda o:next((k for k in('natte','queue','tresse','poils','peau','carquois') if '-'+k in o.name),o.name.split('-')[-1].split('.')[0])
    if orient: [_vannerie(o,sorte(o)) for o in Q if sorte(o) in('chapeau','panier','gourde')]
    yeux=[o for o in Q if sorte(o)=='oeil']; tete=None
    if yeux: tete=sum((v.co for o in yeux for v in o.data.vertices),V((0,0,0)))/sum(len(o.data.vertices) for o in yeux)+V((0,.05,0)); [_os_leger(o,tete,.031 if banc else .025,.024 if banc else .019) for o in Q if sorte(o)=='os']   # (un squelette : son crâne est derrière ses braises)
    for o in Q:   # une bande fermée dont les faces regardent dedans (celle d'un bonnet) : on la retourne d'abord
        if '-poils' in o.name or 'natte' in o.name or sorte(o)=='os': continue
        bm=bmesh.new(); bm.from_mesh(o.data)
        if all(len(e_.link_faces)==2 for e_ in bm.edges): bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data)
        bm.free()
    G=[]; F=[]; vs=[]; n0=0; poils=[]; N=[o for o in Q if sorte(o)=='natte']
    if N: q,tete=_calotte(N); R.append(bpy.data.objects.new('calotte',q))
    for o in Q:
        me=o.data; c=lit(me.vertices,'co',len(me.vertices)*3).reshape(-1,3); n=sorte(o); roux=n in('natte','queue','tresse') or any(m and m.name.split('.')[0] in('roux','blond') for m in me.materials)
        if n in RIEN or np.linalg.norm(np.ptp(c,axis=0))<(.05 if roux else .10): continue
        if n=='natte' and N.index(o)%3: continue   # (un brin sur trois : la calotte fait le reste)
        if n=='poils': poils.append(me); continue
        G.append((o,n,roux)); vs+=[tuple(x) for x in c]; F+=[tuple(n0+i for i in p.vertices) for p in me.polygons]; n0+=len(c)
    arbre=BVHTree.FromPolygons(vs,F); D_=[V((cos(z)*cos(a),cos(z)*sin(a),sin(z))) for z,k in((.10,10),(.40,12),(.75,10),(1.1,6),(1.5,1)) for a in(tau*(i+.4*z)/k for i in range(k))]; D_=[D_[i] for i in rng.permutation(len(D_))]
    cou=max([v.co.z for o,n,_ in G if n=='peau' for v in o.data.vertices],default=9)-.27; pel=_pelages(poils) if poils else None; hote={}
    if pel:   # ce qui porte chaque fourrure : la pièce où sont plantées ses mèches, pas celle du dessous
        for o,n,_ in G:
            if n in('peau','carquois','tresse','queue','natte'): continue
            b_=BVHTree.FromPolygons([v.co[:] for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons]); pr=np.array([b_.find_nearest(V(a),.005)[0] is not None for a in pel[0]]); part=[pr[pel[2][:,0]==w].mean() for w in range(len(poils))]
            dessous=any(m and m.name.startswith('fondpoil') for m in o.data.materials)   # (le fond noir d'une fourrure : tout entier sous l'enveloppe)
            if max(part)>.12 or dessous: hote[o]=[w for w,x in enumerate(part) if x>.12 or dessous]
    def pose_(o,bm,mailles,mini):
        aire=sum(q.calc_area() for q in bm.faces); k=max(mini,2*aire/mailles**2)/max(1,len(bm.faces)); q=bpy.data.meshes.new('eq'); [q.materials.append(x) for x in o.data.materials]; bm.to_mesh(q); r=bpy.data.objects.new('equipier',q)
        if k<.9:
            S_.objects.link(r); d=r.modifiers.new('d','DECIMATE'); d.ratio=k; bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); q=bpy.data.meshes.new_from_object(r.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); bpy.data.objects.remove(r); r=bpy.data.objects.new('equipier',q)
        R.append(r)
    for o,n,natte in G:
        bm=bmesh.new(); bm.from_mesh(o.data); vus=set(); FIN={'casque':.028,'bouclier':.055,'carquois':.050,'lance':.045,'epee':.045,'hache':.045,'capuche':.055,'mitre':.045,'faux':.045,'bandes_j':.040,'bandes_p':.035,'brassard':.045}|({'jupe':.060,'basque':.060,'manteau':.060} if yeux and not banc else {})|({'kabuto':.040,'masque':.040} if banc else {'corsage':.065,'robe':.065,'pan':.060,'kabuto':.034,'masque':.032,'chapeau':.05,'panier':.05} if orient else {})
        if n in('casque','bouclier','ceinture','bandouliere'): _rivets(bm)
        for q in bm.faces:
            c0=q.calc_center_median(); no=q.normal; P_=[c0]+([c0.lerp(v.co,.7) for v in q.verts] if len(q.verts)>4 or n=='os' else [])   # (un grand polygone peut avoir le milieu caché : le plat d'un fer de lance, sous sa nervure)
            if any(d.dot(no)>.05 and arbre.ray_cast(p+no*.0015,d)[0] is None for p in P_ for d in D_): vus.add(q)
        if n=='os':   # (déjà allégé : ce qui se voit, rien de plus)
            bmesh.ops.delete(bm,geom=[q for q in bm.faces if q not in vus],context='FACES'); q=bpy.data.meshes.new('eq'); [q.materials.append(x) for x in o.data.materials]; bm.to_mesh(q); len(bm.faces) and R.append(bpy.data.objects.new('equipier',q)); bm.free(); continue
        if n in('manches','braies','jupe','gilet','manteau','cotte','grandcape')+(('corsage','robe','manche','pan','mantelet') if orient else ()):   # la doublure entrevue par un col ou une manche : elle regarde le corps, tout près ; l'étoffe elle-même, vue des deux côtés, la remplace
            def doublure(q): h=arbre.ray_cast(q.calc_center_median()+q.normal*.002,q.normal,.09); return h[0] is not None and h[1].dot(q.normal)<-.2
            vus={q for q in vus if not doublure(q)}
        if o in hote:
            l_=list(vus); poil=set(); tout=any(m and m.name.startswith('fondpoil') for m in o.data.materials)
            if l_: dd,ii=pel[3].query(np.array([q.calc_center_median()[:] for q in l_])); poil={q for q,x,i in zip(l_,dd,ii) if x<(.2 if tout else .026) and pel[2][i,0] in hote[o]}; voisins=lambda q:{w for e_ in q.edges for w in e_.link_faces if w is not q}
            for _ in range(4): poil|={w for q in poil for w in voisins(q) if w not in poil and w.normal.dot(q.normal)>.5 and sum(z in poil for z in voisins(w))>=2}   # les petits jours se referment
            if sum(q.calc_area() for q in poil)>.004:
                bm.faces.index_update(); R.append(_toison(o,bm,poil,pel,poils,.068 if banc else .048,rng)); fond=poil if tout else {q for q in poil if all(w in poil for v in q.verts for w in v.link_faces if w in vus)}; vus-=fond
            else: fond=set(poil) if tout else set(); vus-=fond
        else: fond=set()
        if o in hote and tout: bm.free(); continue   # (le fond noir ne sert plus à rien sous l'enveloppe)
        net=set(vus); lb=[e_.calc_length() for e_ in list(bm.edges)[::7]]; tours_=min(14,max(1,round(.05/max(.002,sum(lb)/max(1,len(lb))))))
        for _ in range(tours_): vus|={w for q in vus for v in q.verts for w in v.link_faces if w not in fond and w.normal.dot(q.normal)>.35}   # une marge, pour qu'une ouverture ne se creuse pas en simplifiant ; sans passer l'ourlet : une doublure contre l'étoffe perce au travers, noire
        if n in('peau','manches','braies','jupe','gilet')+(('corsage','robe') if orient else ()): [setattr(v,'co',p) for v,p in [(v,v.co-v.normal*.020) for v in bm.verts if (n!='peau' or v.co.z<cou) and not any(q in net for q in v.link_faces)]]   # la marge passe dessous pour de bon : la peau ne perce plus la manche
        if n in('manteau','grandcape') or n=='capuche' and yeux: [setattr(v,'co',p) for v,p in [(v,v.co+v.normal*(.013 if n=='capuche' else .010)) for v in bm.verts]]
        if n=='carquois': vus=set(bm.faces)
        if not vus: bm.free(); continue
        bmesh.ops.delete(bm,geom=[q for q in bm.faces if q not in vus],context='FACES'); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0006)
        if natte: bm.normal_update(); [setattr(v,'co',v.co+v.normal*.004) for v in bm.verts]
        if n=='peau' and tete is not None:   # la tête à part, en facettes trois fois plus fines : c'est elle qu'on regarde
            b2=bm.copy(); pres=lambda q:(q.calc_center_median()-tete).length<.145
            bmesh.ops.delete(b2,geom=[q for q in b2.faces if not pres(q)],context='FACES'); len(b2.faces) and pose_(o,b2,(.038 if banc else .030),30); b2.free(); bmesh.ops.delete(bm,geom=[q for q in bm.faces if pres(q)],context='FACES')
        if len(bm.faces): pose_(o,bm,FIN.get(n,e),26 if natte else 10)
        bm.free()
    nb=len(Q); r=assemble(R)[0]; r.name='equipier'; _cote_ouvert(r.data,D_); r.data.attributes.new('endroit','INT','FACE').data.foreach_set('value',[1]*len(r.data.polygons)); print('équipier',[o.name.split('-')[-1] for o in hote],nb,'pièces ->',len(r.data.polygons),'facettes',flush=True); return [r]
NORD={'nor-barque':dict(f=barque,cadre=(560,560,280,370),roulis=(2.2,1.6,.014),gestes={'marche':dict(n=8,duree=1.6,foulee=1.6),'repos':dict(n=6,duree=2.6),'recolte':dict(n=8,duree=1.9)}),
 'nor-drakkar':dict(f=drakkar,cadre=(880,860,440,560),roulis=(1.1,.9,.014),gestes={'marche':dict(n=8,duree=1.5,foulee=1.9),'repos':dict(n=4,duree=2.4),'attaque':dict(n=6,duree=1.2,lacher=.60)}),
 'nor-grand-drakkar':dict(f=grand_drakkar,cadre=(1160,1160,580,790),roulis=(.7,.6,.012),gestes={'marche':dict(n=8,duree=2.0,foulee=2.1),'repos':dict(n=4,duree=2.8),'attaque':dict(n=8,duree=2.4,lacher=.30)})}
