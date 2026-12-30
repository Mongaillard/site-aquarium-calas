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
    matieres_bor(); matieres_nor(); X.nor_nav=True; NV.ALLEGEUR=NV.ALLEGEUR or assemble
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
def gouvernail_n(c,t=.075,s=-1,lg=1.0,r=.026):
    """la rame de gouverne, à tribord : large pale de chêne, estrope de cuir, barre vers l'intérieur"""
    p=c.p(t,1,s,.055); e=V((p.x+s*.05,p.y+.20*lg,-.34*lg)); a=p+(p-e).normalized()*.34*lg; d=(e-a).normalized(); L_=(e-a).length; w=V((s,0,0)); k=d.cross(w).normalized(); P=[(0,r,r),(.45,r*1.1,r*1.1),(.58,.060*lg,.020),(.80,.105*lg,.016),(.95,.095*lg,.010),(1.0,.060*lg,.006)]; vs=[];K=8
    for u,l,ep in P: vs+=[a+d*(L_*u)+k*(l*cos(tau*j/K))+w*(ep*sin(tau*j/K)) for j in range(K)]
    n=len(P); fs=[(K*i+j,K*i+(j+1)%K,K*i+K+(j+1)%K,K*i+K+j) for i in range(n-1) for j in range(K)]+[tuple(range(K-1,-1,-1)),tuple(K*(n-1)+j for j in range(K))]
    return [_bloc('gouv',vs,fs,[((v-a)@d*2,(v-a)@k*2,(v-a)@w*2) for v in vs],[X.pontb],lisse=True)]+liens(p-V((s*.01,0,.02)),.040,4,tuple(d),.011)+troncs_('barre',[(a+d*.05,a+d*.05+V((-s*.40*lg,-.04,.03)),.018,.015)],X.bord),a+d*.05+V((-s*.34*lg,-.034,.026))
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
    O+=fond_n(c,.035)+pont(c,.06,.13,.88,.095,.10)+pont(c,.36,.80,.935,.075,.045)+pont(c,.35,.07,.19,.075,.045)
    for t in(.33,.50,.69): w=c.large(t,.32)-.02; O+=madriers('banc',[((-w,c.y(t),.315),(w,c.y(t),.315),.16,.040)],X.pontb,.010)
    # à bord : la pêche en paniers, le filet, les lignes de fond, l'ancre, le fanal
    O+=NV.panier((-.27,c.y(.41),.075),.155,.16,13)+NV.panier((.27,c.y(.60),.075),.145,.15,11)+NV.panier((.15,c.y(.865),.38),.100,.11,8)+NV.tas_filet((.14,c.y(.25),.10),.42)+NV.rouleau((-.12,c.y(.86),.385),.095,4)+tonneau_b((-.30,c.y(.265),.07),.105,.25)+NV.ancre_((.02,c.y(.915),.40),.5,.50)
    O+=[tube('avi',[c.p(.33,1,s,-.10)+V((0,.35,.050)),c.p(.75,1,s,-.10)+V((0,-.02,.030))],.016,X.pontb,res=2) for s in(-1,1)]+NV.spheres([c.p(t,.80,s,.06) for t,s in((.30,1),(.36,1),(.62,-1),(.68,-1))],.050,X.liege)
    O+=pavois_n(c,(.16,.84),lambda t:c.zs(t)-.07,.115); g_,h_=gouvernail_n(c,.10,-1,.82,.022); O+=g_
    ym=c.y(.56); zm=2.25; O+=mat_n((0,ym,.05),zm,.044)
    # la perche aux morues, de l'étambot au mât
    z_=1.02; O+=troncs_('perche',[((.0,c.y(.03),z_),(.0,ym+.04,z_+.10),.018,.016)],X.pontb)+troncs_('fourche',[((s*.10,c.y(.045),.40),(0,c.y(.03),z_+.04),.017,.014) for s in(-1,1)],X.pontb)
    for i in range(6): y=c.y(.03)+(ym-c.y(.03))*(.30+.095*i); O+=ici(poisson_b((0,0,0),U(.24,.30),U(-.4,.4)),(0,y,z_+.05))
    O+=NV.fanal((0,c.y(.03)+.06,z_-.10),.9); b,e=c.p(.995,1),c.p(.006,1)
    def anime(g,x):
        fe=g=='recolte'; W,H_,z1=1.72,1.02,2.08; Q=vergue_n(W,z1,ym-.06,.028)
        if fe: Q+=NV.roulee(W,z1,ym-.06)
        else: q,f=voile_n(W,H_,z1,ym-.06,.34,x,6,.44,.02,24,16); Q+=q+[bout(f(s,1),c.p(.27,1,s),.0085,.04) for s in(-1,1)]
        top=V((0,ym,zm+.03)); Q+=[bout(top,(0,b.y-.05,b.z+.16),.009),bout(top,(0,e.y+.05,e.z+.14),.009)]+[bout(top-Z*.10,c.p(t,1,s),.0075) for t in(.42,.50) for s in(-1,1)]+NV.pennon((0,ym-.03,zm+.12),.42,.10,x)
        if fe: Q+=homme(f'nor-haleur{int(round(x*8))%8}',(.13,c.y(.44),.07),pi/2,.84)+NV.filet_pendu(c,.32,.66,1,x)+homme('nor-pecheur-repos',(-.02,c.y(.14),.355),.5,.80)
        else: Q+=homme('nor-barreur',(h_.x+.36*.82,h_.y+.24*.82,.355),0,.82)+homme('nor-pecheur-repos',(.02,c.y(.80),.365),-.5,.80)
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
    g_,h_=gouvernail_n(c,.085,-1,1.0); O+=g_; ym=c.y(.50); zm=3.02; O+=mat_n((0,ym,pl),zm-pl,.058)+madriers('etambrai',[((0,ym-.34,pl+.05),(0,ym+.34,pl+.05),.20,.12)],X.bord,.02)
    # à bord : barils, cordages, peaux roulées, ancre
    O+=tonneau_b((.12,c.y(.235),pl),.105,.26)+tonneau_b((-.13,c.y(.215),pl),.095,.22)+NV.rouleau((.02,c.y(.745),pl),.10,4)+NV.ancre_((.02,c.y(.925),.42),.5,.52)
    O+=homme('nor-barreur',(h_.x+.36*.62,h_.y+.24*.62,.375),0,.62)+homme('nor-garde',(-.02,c.y(.882),.375),.0,.62)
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
    O+=bastingage(c,.665,.90,.25,9)+bastingage(c,.075,.225,.25,6)+pavois_n(c,[.262+.0305*i for i in range(13)],lambda t:c.zs(t)-.050,.150)
    # les sabords de nage, sur toute la longueur
    S=[.205+.0605*i for i in range(10)]; zp=.72
    for t in S:
        for s in(-1,1): u=c.u_a(t,zp); q=M.Translation(c.p(t,u,s,.024))@c.n(t,u,s).to_track_quat('Z','Y').to_matrix().to_4x4(); B=[rond('sab',(0,0,0),[(.062,0),(.062,.012),(.040,.014),(.038,.002)],X.pontb,12),rond('san',(0,0,0),[(.040,.003),(.001,.004)],X.nuit,12)]; [setattr(o,'matrix_basis',q) for o in B]; O+=B
    vis=(2,3,4,5,6)
    for i in vis:
        for s in(-1,1): q=c.p(S[i],c.u_a(S[i],zp),s); O+=coffre((q.x-s*.44,q.y-.324,pl),.32,.21,i+s)
    ym=c.y(.42); zm=4.20; O+=mat_n((0,ym,pl),zm-pl,.085)+madriers('etambrai',[((0,ym-.42,pl+.06),(0,ym+.42,pl+.06),.28,.14)],X.bord,.02)+girouette((0,ym,zm+.05),.90)
    ty=c.y(.585); O+=ici(tour_n(.92,.74,pl,1.50),(0,ty,0)); hz=pl+1.50+.02
    O+=ici(tente_n(None,.95,.42,.70),(0,c.y(.155),z+.01))
    g_,h_=gouvernail_n(c,.095,-1,1.55,.034); O+=g_
    O+=tonneau_b((.30,c.y(.265),pl),.13,.32)+tonneau_b((-.02,c.y(.262),pl),.12,.30)+NV.rouleau((.45,c.y(.90),z),.11,4)+NV.ancre_((-.30,c.y(.905),z+.01),-.5,.72)+NV.rouleau((-.10,c.y(.655),z),.10,4)
    O+=blocs('boulet',[((-.52+.115*(i%3)-.05*(i//3%2),c.y(.670)+.105*(i//3)-.02,z+.055+(.075 if i>5 else 0)),(.055,.055,.050),i) for i in range(8)],X.moellon,.45,.10)
    H_=.52; O+=homme('nor-garde',(.44,c.y(.092),z),.2,H_)+homme('nor-barreur',(h_.x+.36*H_,h_.y+.24*H_,z),0,H_)+homme('nor-lancier-repos',(.36,c.y(.862),z),-.2,H_)+homme('nor-lancier-repos',(-.36,c.y(.862),z),.2,H_)+homme('nor-pecheur-repos',(.46,c.y(.715),z),pi/2+.4,H_)+homme('nor-porteur',(-.50,c.y(.60),pl),-.6,H_)
    O+=troncs_('hampe',[((.0,c.y(.040),z-.2),(.0,c.y(.040)+.05,z+1.72),.026,.020)],X.pontb)
    def anime(g,x):
        W,Hv,z1=3.40,1.92,3.92; q,f=voile_n(W,Hv,z1,ym-.10,.60 if g=='marche' else .45,x,10,.92,.02,40,26); Q=vergue_n(W,z1,ym-.10,.055)+q+greement(c,zm,ym,W,z1,f,tuple(ha+Z*.02),tuple(hp),(.30,.345,.49,.535),.011)
        Q+=rameurs(c,S,zp,pl,g,x,1.62,.30,.60,vis,.44)
        at=g=='attaque'; br=.02 if not at else (.02+1.32*lisse(0,.16,x) if x<.45 else 1.34-1.32*lisse(.45,1,x)); Q+=NV.catapulte_nav((0,c.y(.755),z),br,.98)
        for k,(xx,yy) in enumerate(((-.26,-.16),(.26,-.16),(.02,.16))): Q+=homme(f'nor-tir{int(x*6+k*2)%6}' if at else 'nor-archere-repos',(xx,ty+yy,hz),0 if at else(.3,-.4,2.2)[k],H_)
        return Q+NV.pennon((0,ym+.03,zm-.04),1.0,.17,x)+fanion_n((0,c.y(.040)+.05,z+1.68),.86,.44,x+.4)
    return c,O,anime
# ---- la vue à 360° : un équipage qu'on tourne sous tous les angles, mais de loin
def leger(Q,e=.085,touffes=60,g=4):
    """une figure d'équipage pour la vue à 360° : la menue quincaillerie s'en va, puis tout ce qu'on ne voit jamais (doublures, peau sous l'étoffe) ; ce qui reste
    tient en larges facettes, et la fourrure en quelques grosses touffes. Rend un seul objet"""
    import bmesh; from mathutils.bvhtree import BVHTree; R=[]; banc=Q[0].name.startswith('rameur'); e,touffes=(.112,42) if banc else (e,touffes); RIEN=('bandelette','lacet','clou','semelle','guetre','jonc','bague','oeil','bride','lien','filet')+(('besace','mollet') if banc else ())   # (un rameur est assis au fond : ses jambes ne se voient pas)
    rng=np.random.default_rng(g); lit=lambda q,ch,n,t=np.float32:(lambda a:(q.foreach_get(ch,a),a)[1])(np.empty(n,t)); S_=bpy.context.scene.collection
    G=[]; F=[]; vs=[]; n0=0
    for o in Q:
        me=o.data; c=lit(me.vertices,'co',len(me.vertices)*3).reshape(-1,3); n=o.name.split('-')[-1].split('.')[0]; roux=any(m and m.name.split('.')[0] in('roux','blond') for m in me.materials)
        if n in RIEN or np.linalg.norm(np.ptp(c,axis=0))<(.05 if roux else .10): continue
        if n=='poils':   # une mèche : quinze facettes, de la racine à la pointe -> un cône à trois pans
            k=len(me.vertices)//max(1,len(me.polygons)//15); m=len(c)//k; b=c.reshape(m,k,3); t=np.sort(rng.permutation(m)[:touffes]); a=b[t,:3]; p=b[t,-1]; o_=a.mean(1,keepdims=True); gros=min(3.6,(m/touffes)**.62); v=np.concatenate([o_+(a-o_)*gros,p[:,None]],1).reshape(-1,3)
            q=bpy.data.meshes.new('poils'); q.from_pydata([tuple(x) for x in v],[],[(4*i+j,4*i+(j+1)%3,4*i+3) for i in range(len(t)) for j in range(3)]); [q.materials.append(x) for x in me.materials]; ou=(t[:,None]*k+np.array([0,1,2,k-1])).reshape(-1)
            for at in me.attributes:
                if at.name in('teinte','repos') and at.domain=='POINT': d,ch={'FLOAT_VECTOR':(3,'vector'),'FLOAT_COLOR':(4,'color'),'BYTE_COLOR':(4,'color')}.get(at.data_type,(1,'value')); q.attributes.new(at.name,at.data_type,'POINT').data.foreach_set(ch,lit(at.data,ch,len(at.data)*d).reshape(-1,d)[ou].reshape(-1))
            bm=bmesh.new(); bm.from_mesh(q); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(q); bm.free(); R.append(bpy.data.objects.new('poils',q)); continue
        G.append((o,len(me.polygons))); vs+=[tuple(x) for x in c]; F+=[tuple(n0+i for i in p.vertices) for p in me.polygons]; n0+=len(c)
    arbre=BVHTree.FromPolygons(vs,F); D_=[V((cos(z)*cos(a),cos(z)*sin(a),sin(z))) for z,k in((.10,10),(.40,12),(.75,10),(1.1,6),(1.5,1)) for a in(tau*(i+.4*z)/k for i in range(k))]; D_=[D_[i] for i in rng.permutation(len(D_))]
    for o,_ in G:
        bm=bmesh.new(); bm.from_mesh(o.data); vus=set()
        for q in bm.faces:
            c0=q.calc_center_median(); n=q.normal
            if any(d.dot(n)>.05 and arbre.ray_cast(c0+n*.0015,d)[0] is None for d in D_): vus.add(q)
        for _ in range(3 if len(bm.faces)>4000 else 1): vus|={w for q in vus for v in q.verts for w in v.link_faces}   # une marge, pour qu'une ouverture ne se creuse pas en simplifiant
        if not vus: bm.free(); continue
        bmesh.ops.delete(bm,geom=[q for q in bm.faces if q not in vus],context='FACES'); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0006); aire=sum(q.calc_area() for q in bm.faces); natte=any(m and m.name.split('.')[0] in('roux','blond') for m in o.data.materials); k=max(26 if natte else 10,2*aire/e**2)/max(1,len(bm.faces))
        if natte: bm.normal_update(); [setattr(v,'co',v.co+v.normal*.0035) for v in bm.verts]
        q=bpy.data.meshes.new('eq'); [q.materials.append(x) for x in o.data.materials]; bm.to_mesh(q); bm.free(); r=bpy.data.objects.new('equipier',q)
        if k<.9:
            S_.objects.link(r); d=r.modifiers.new('d','DECIMATE'); d.ratio=k; bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); q=bpy.data.meshes.new_from_object(r.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); bpy.data.objects.remove(r); r=bpy.data.objects.new('equipier',q)
        R.append(r)
    nb=len(Q); r=assemble(R)[0]; r.name='equipier'; r.data.attributes.new('endroit','INT','FACE').data.foreach_set('value',[1]*len(r.data.polygons)); print('équipier',nb,'pièces ->',len(r.data.polygons),'facettes',flush=True); return [r]
NORD={'nor-barque':dict(f=barque,cadre=(560,560,280,370),roulis=(2.2,1.6,.014),gestes={'marche':dict(n=8,duree=1.6,foulee=1.6),'repos':dict(n=6,duree=2.6),'recolte':dict(n=8,duree=1.9)}),
 'nor-drakkar':dict(f=drakkar,cadre=(880,860,440,560),roulis=(1.1,.9,.014),gestes={'marche':dict(n=8,duree=1.5,foulee=1.9),'repos':dict(n=4,duree=2.4),'attaque':dict(n=6,duree=1.2,lacher=.60)}),
 'nor-grand-drakkar':dict(f=grand_drakkar,cadre=(1160,1160,580,790),roulis=(.7,.6,.012),gestes={'marche':dict(n=8,duree=2.0,foulee=2.1),'repos':dict(n=4,duree=2.8),'attaque':dict(n=8,duree=2.4,lacher=.30)})}
