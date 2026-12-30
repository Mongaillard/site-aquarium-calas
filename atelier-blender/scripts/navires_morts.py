# navires_morts.py : la flotte des Morts-vivants : la barque du passeur (pêche), la galère d'os, le vaisseau fantôme. Chargé par navires.py (mêmes commandes, mêmes noms de gestes).
#   navires.py mor-barque|mor-galere|mor-vaisseau essai|rendu|reflet|ombre …
# Repère de navires.py : la proue vers -Y, la flottaison à z=0, une unité par mètre. L'équipage vient de equipage_nor.py (squelettes figés).
from morts_port import *
from coques_nor import _bloc,_ruban
from navires_boreens import aviron,gouvernail_n,coffre,bastingage,leger
import navires_boreens as NB, bmesh
from coques_nor import membrure,courbe,fond_n,coque_nor,CoqueN
pont=NV.pont
def prepare():
    if getattr(X,'mor_flotte',False): return
    matieres_nav_m(); X.mor_flotte=True; X.fer=X.rouille
    X.trait=NV.m_toile('traitm',(.022,.020,.020),.3); X.peau_v=NV.m_toile('osvoile',(.50,.44,.33),.45)
# ---- les pièces
def crane_dragon(p,h,ouvre=.42,pen=0.):
    """le crâne d'un dragon mort, mâchoire ouverte ; h : sa longueur ; il regarde -Y"""
    D=MO_._OS.setdefault('D',{k:v for k,v in np.load(MO_.OS_BAT).items()})
    if 'drag_crane|P' not in D:
        q=np.load(f'{ICI}/../perso/os-dragon-jeu.npz')
        for n in('crane','mach'):
            for k in q.files:
                if k.startswith(n+'|'): D[f'drag_{k}']=q[k]
            for a in ATTRS: D.setdefault(f'drag_{n}|{a}',np.zeros(len(q[n+'|P']),'f4'))
    k=h/.66; O=[]
    for n,t in(('drag_crane',0.),('drag_mach',ouvre)): o=MO_._pose_os(n); o.matrix_basis=M.Translation(V(p))@M.Rotation(pen,4,'X')@M.Scale(k,4)@M.Translation(V((0,.10,-.03)))@M.Rotation(t,4,'X')@M.Translation(V((0,-.10,.03))); O.append(o)
    return O+spheres([V(p)+V((s*.085*k,-.02*k,.045*k)) for s in(-1,1)],.026*k,X.braise_v)
def mat_m(p,h,r=.05,casse=False):
    """un mât mort : bois fendu, cercles de rouille ; casse : rompu net, en échardes"""
    p=V(p); O=troncs_('mat',[(p,p+Z*h,r,r*.66)],X.pontb,None,11,.05)+[rond('cerc',p+Z*h*z,[(r*(1.05-.34*z),0),(r*(1.16-.34*z),.008),(r*(1.16-.34*z),.045),(r*(1.05-.34*z),.053)],X.rouille,14) for z in(.10,.38,.66,.92)]
    return O+([tube('echarde',[p+Z*(h-.05)+V((r*.4*cos(t),r*.4*sin(t),0)),p+Z*(h+U(.08,.24))+V((r*.6*cos(t),r*.6*sin(t),0))],lambda q:r*.26*(1-q)+.002,X.pontb,res=1) for t in np.linspace(0,tau,7)[:-1]] if casse else crane_b(p+Z*(h+.06),.20*r/.05,0,.05,petit=True))
def vergue_m(W,z1,y0,r,pen=0.): return troncs_('ver',[((-W/2-.12,y0,z1-pen),(0,y0,z1),r*.62,r),((0,y0,z1),(W/2+.12,y0,z1+pen),r,r*.62)],X.pontb,None,10,.05)
def crane_peint(f,W,Hv,e,vc=.45,ep=.010):
    """le crâne peint sur les deux faces de la voile f : e, sa hauteur ; des contours lisses, posés sur la courbure de la toile"""
    h=e/2; dedans=lambda x,y:(x/.72)**2+((y-.22)/.66)**2<1 or (abs(x)<.50-.10*max(0,-y) and -.46<=y<.1) or (abs(x)<.38-.05*max(0,-y-.5)/.4 and -.88<y<=-.40); O=[]
    def forme(C,ray,m,mat,d,n):   # une forme étoilée autour de C, en couronnes
        J=(0,.3,.6,.85,1.); O.append(objet('peint',[f((C[0]+r*ray(t)*cos(t))*h/(W/2),vc-(C[1]+r*ray(t)*sin(t))*h/Hv,d) for r in J for t in np.linspace(0,tau,m+1)[:-1]],[((k*m+i,k*m+(i+1)%m,(k+1)*m+(i+1)%m,(k+1)*m+i) if n>0 else (k*m+i,(k+1)*m+i,(k+1)*m+(i+1)%m,k*m+(i+1)%m)) for k in range(4) for i in range(m)],mat,True))
    def contour(t,c=(0,-.05)):
        a,b=0.,1.4
        for _ in range(16): q=(a+b)/2; a,b=(q,b) if dedans(c[0]+q*cos(t),c[1]+q*sin(t)) else (a,q)
        return a
    for d,n in((ep,-1),(-ep,1)):
        forme((0,-.05),contour,72,X.peau_v,d,n)
        for s_ in(-1,1): forme((s_*.29,.12),lambda t,s_=s_:.205*(1+.16*cos(2*t+s_*.5)),22,X.trait,d*1.7,n)
        forme((0,-.27),lambda t:.115*(1+.45*sin(t)) if sin(t)>0 else .075+.03*abs(cos(t)),16,X.trait,d*1.7,n)
        O.extend([tube('dents',[f(x*h/(W/2),vc-y*h/Hv,d*1.9) for y in(-.52,-.66,-.80)],.017*h,X.trait,res=1) for x in(-.25,-.125,0,.125,.25)]+[tube('dents',[f(x*h/(W/2),vc+.655*h/Hv,d*1.9) for x in np.linspace(-.33,.33,7)],.013*h,X.trait,res=1)])
    return O
def voile_d(W,Hv,z1,y0,creux,phase=0,raies=7,embleme=.86,nx=56,nz=44,flot=.02,g=0,trous=6,bas=.16,etroit=.94):
    """la grande voile en loques : raies du camp et toile d'os, le crâne au milieu, des trous, le bas en lanières ; elle bat d'un seul tenant d'une image à l'autre"""
    O,f=NV.voile(W,Hv,z1,y0,creux,'raies',phase,False,etroit,nx,nz,flot); o=O[0]; q=np.random.default_rng(6100+g); [bpy.data.objects.remove(x) for x in O[1:]]
    o.data.materials[0]=X.voile; o.data.materials[1]=X.voileb; o.data.materials[2]=X.peau_v; o.data.materials.append(X.trait)
    T=[]
    while len(T)<trous:
        x,y,r=float(q.uniform(-.88,.88)),float(q.uniform(.10,.82)),float(q.uniform(.030,.070))
        if not embleme or math.hypot(x*W/2,(y-.45)*Hv)>embleme*.56+r*W*.5: T.append((x,y,r,float(q.uniform(0,6))))
    D=[(float(q.uniform(-.97,.97)),float(q.uniform(.62,.86)),float(q.uniform(.020,.045))) for _ in range(8)]; ph=q.uniform(0,6,4); garde=set()
    for p in o.data.polygons:
        i,j=p.index%nx,p.index//nx; a,v=2*(i+.5)/nx-1,(j+.5)/nz; p.material_index=int((i+.5)/nx*raies)%2
        bord_=1-bas*(.5+.28*sin(a*9+ph[0])+.22*sin(a*23+ph[1])+.18*sin(a*47+ph[2]))
        if not(v>bord_ or any(math.hypot((a-x)*W/2,(v-y)*Hv)<r*W*.5*(1+.32*sin(5*math.atan2(v-y,a-x)+s)) for x,y,r,s in T) or any(v>y and abs(a-x)<r*(v-y)/(1-y) for x,y,r in D)): garde.add(p.index)
    bm=bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); bm.verts.ensure_lookup_table(); fixe={x.index for x in bm.verts if x.is_boundary and x.index//(nx+1)<nz}; bmesh.ops.delete(bm,geom=[x for x in bm.faces if x.index not in garde],context='FACES')
    B=[x for x in bm.verts if x.is_boundary and x.index not in fixe]   # les bords déchirés : on efface l'escalier des mailles
    for _ in range(5):
        N=[(x,[e.other_vert(x).co.copy() for e in x.link_edges if e.is_boundary]) for x in B]
        for x,k in N:
            if len(k)>1: x.co=x.co*.45+sum(k,V((0,0,0)))/len(k)*.55
    bm.to_mesh(o.data); bm.free()
    O=[o,tube('ral',[f(-1,j/8*.86) for j in range(9)],.012,X.cordage,res=1),tube('ral',[f(1,j/8*.80) for j in range(9)],.012,X.cordage,res=1)]+[tube('car',[f(a,v/9*.8,.012) for v in range(10)],.0055,X.cordage,res=1) for a in(-.62,.62)]+[tube('fil',[f(a,.86),f(a+.01,.94),f(a+.02,1.02)],.006,X.cordage,res=1) for a in np.linspace(-.9,.9,9)]
    return O+(crane_peint(f,W,Hv,embleme) if embleme else []),f
def plaie(c,t,u,s,r=.13,g=0):
    """une brèche dans la coque, d'où suinte la lueur verte"""
    q=np.random.default_rng(6300+g); n=c.n(t,u,s); p=c.p(t,u,s,.024); R=M.Translation(p)@n.to_track_quat('Z','Y').to_matrix().to_4x4(); m=11; P=[(r*1.15*float(q.uniform(.70,1.25))*cos(tau*i/m),r*.55*float(q.uniform(.65,1.3))*sin(tau*i/m)) for i in range(m)]
    B=[objet('plaie',[(x*1.30,y*1.36,.0) for x,y in P],[tuple(range(m))],X.nuit,False),objet('lueur',[(x*.92,y*.92,.004) for x,y in P],[tuple(range(m))],X.vertl,False)]; [setattr(o,'matrix_basis',R) for o in B]; return B
def cotes_c(c,T,u0=.16,r=.030,mat=None,saille=.10):
    """les côtes d'os plaquées sur le bordé, qui dépassent du plat-bord comme des griffes"""
    return [tube('cotel',[c.p(t,u,s,.018+.02*sin(pi*u)) for u in np.linspace(u0,1,7)]+[c.p(t,1,s,.01)+V((-s*saille*.25,0,saille)),c.p(t,1,s,-.02)+V((-s*saille*.75,0,saille*1.75))],lambda q:r*(1-.72*q**2.2)*(1+.10*sin(q*21)),mat or X.os,res=3) for t in T for s in(-1,1)]
def poupe(c,h=.62,r=.17,ep=.075,prof=.16):
    """l'étambot : il monte et s'enroule comme une queue, hérissé de vertèbres"""
    e=c.p(.002,1); y,z=e.y,e.z; m=26; cy,cz=y+.13-r*.92,z+h; S_=[V((0,cy+r*(1-.78*i/m)*cos(1.25*tau*i/m-.15),cz+r*(1-.78*i/m)*sin(1.25*tau*i/m-.15))) for i in range(m+1)]
    P=courbe([V((0,c.y(t),c.zk(t)-.012)) for t in(.20,.12,.06,.025)]+[V((0,y+.05,z*.98)),V((0,y+.12,z+h*.45))],7)+S_; n=len(P); O=membrure(P,lambda s:ep*(1.08-.45*s),lambda s:prof*(.55+.45*min(1,s*3))*(1-.62*max(0,(s-.45)/.55)),X.bord)
    return O+[tube('epine',[P[i],P[i]+V((0,(P[i+1]-P[i-1]).normalized().z,-(P[i+1]-P[i-1]).normalized().y))*prof*(1.05-.55*i/n)],lambda q:.022*(1-q)+.004,X.os,res=1) for i in range(int(n*.42),n-3,2)],P[-m-1]
def proue(c,h=.40,ep=.09,prof=.20,avance=.15):
    """l'étrave noire, cerclée de fer, prête à porter un crâne ; rend (objets, son sommet)"""
    b=c.p(.998,1); y,z=b.y,b.z; P=courbe([V((0,c.y(t),c.zk(t)-.012)) for t in(.80,.88,.94,.975)]+[V((0,y-.05,z*.98)),V((0,y-.13,z+h*.45)),V((0,y-avance,z+h))],7); n=len(P); O=membrure(P,lambda s:ep*(1+.25*s),lambda s:prof*(.55+.45*min(1,s*3)),X.bord)
    return O+[tube('collier',[P[i-1],P[i]],ep*.95,X.rouille,res=4) for i in(int(n*.62),int(n*.80))],P[-1]
def rameurs_m(c,S_,zport,pl,g,x,lg,ouv=.34,s_=.60,visibles=None,xh=.36,manque=()):
    """les squelettes rament sans jamais se fatiguer ; quelques bancs sont vides, l'aviron rompu"""
    O=[]; ph=x if g=='marche' else .76+.02*sin(tau*x); i_=int(round(ph*8))%8
    for i,t in enumerate(S_):
        for s in(-1,1):
            if (i,s) in manque: continue
            q=c.p(t,c.u_a(t,zport),s); O+=aviron((q.x+s*.02,q.y,zport),s,lg,ph,ouv=ouv)
            if visibles is None or i in visibles: O+=NV.homme(f'mor-rameur{i_}',(q.x-s*xh,q.y-.324*s_/.6,pl),pi,s_)
    return O
def haubans_m(c,zm,ym,Wv,z1,f,av,ar,T=(.42,.50,.58),r=.0085):
    top=V((0,ym,zm)); O=[NV.bout(top,av,r*1.15),NV.bout(top,ar,r*1.15)]
    for s in(-1,1): O+=[NV.bout(top-V((0,0,.12)),c.p(t,1,s),r) for t in T]+[NV.bout(f(s,0)+V((0,.02,.03)),c.p(.16,1,s),r*.85,.05),NV.bout(top-V((0,0,.05)),f(s*.55,0)+V((0,0,.03)),r*.8)]
    return O
def barreur_m(g,z,s): return NV.homme('mor-barreur',(g.x+.36*s,g.y+.24*s,z),0,s)   # le poing droit sur la barre
def pend(p,l,quoi): return [tube('fil',[p,(p[0],p[1],p[2]-l)],.006,X.rouille,res=1)]+ici(quoi,(p[0],p[1],p[2]-l))

# ============ LA BARQUE DU PASSEUR
def barque():
    prepare(); graine(501); random.seed(501); c=CoqueN(3.45,1.18,.40,.22,.46,.34,2.0,2.2,2.8,5); O=coque_nor(c,6,[X.brai,X.brai,X.clin],.017,34,9)+cotes_c(c,(.26,.36,.46,.56,.66,.76),.10,.024,None,.07)
    q,h_=proue(c,.46,.062,.13,.14); O+=q; q,hp=poupe(c,.24,.085,.058,.12); O+=q; b,e=c.p(.995,1),c.p(.005,1)
    # la crosse de l'étrave tient la lanterne verte
    O+=[tube('crosse',[h_-Z*.05,h_+V((0,-.02,.16)),h_+V((0,-.14,.28)),h_+V((0,-.28,.24)),h_+V((0,-.31,.16))],lambda u:.026-.012*u,X.rouille,res=2)]+lanterne_v(tuple(h_+V((0,-.31,.17))),1.05,9)+crane_b((0,b.y-.16,b.z+.20),.24,0,.10,petit=True)
    O+=fond_n(c,.035)+pont(c,.06,.13,.88,.095,.10)+pont(c,.36,.735,.935,.075,.045)+pont(c,.35,.07,.240,.075,.045)
    for t in(.33,.50,.69): w=c.large(t,.32)-.02; O+=madriers('banc',[((-w,c.y(t),.315),(w,c.y(t),.315),.16,.040)],X.pontb,.010)
    O+=NV.panier((-.27,c.y(.41),.075),.155,.16,0)+[o for i in range(6) for o in arete((-.33+.055*i,c.y(.41)+.03*(i%3-1),.24+.012*i),U(.24,.30),U(0,3),False)]+NV.panier((.27,c.y(.60),.075),.145,.15,0)+[o for i in range(5) for o in arete((.20+.05*i,c.y(.60)+.03*(i%3-1),.225+.012*i),U(.22,.28),U(0,3),False)]+NV.tas_filet((.14,c.y(.30),.10),.42)+NV.rouleau((-.10,c.y(.875),.385),.090,4)+ici(cercueil_b((0,0,0),0,.86,-G,X.mortbois),(-.12,c.y(.66),.20),.06)
    O+=[tube('avi',[c.p(.33,1,s,-.10)+V((0,.35,.050)),c.p(.75,1,s,-.10)+V((0,-.02,.030))],.016,X.pontb,res=2) for s in(-1,1)]; g_,m_=gouvernail_n(c,.17,-1,.82,.022,.355+.98*.82,.22); O+=g_   # (le barreur se tient là où la coque est assez large pour ses deux bottes)
    ym=c.y(.56); zm=2.20; O+=mat_m((0,ym,.05),zm,.044); z_=1.02
    # la perche aux morues sèches, du mât à une fourche plantée devant le barreur : plus loin, elle lui passerait dans le flanc
    A_,B_=V((-.13,c.y(.262),z_)),V((-.03,ym+.03,z_+.09)); O+=troncs_('perche',[(A_+(A_-B_).normalized()*.09,B_,.018,.016)],X.mortbois)+troncs_('fourche',[((A_.x+s*.10,A_.y+.015*s,.07),(A_.x-s*.018,A_.y+.015*s,z_+.06),.017,.014) for s in(-1,1)],X.mortbois)
    for i in range(6): q=A_.lerp(B_,.08+.148*i); O+=arete((q.x,q.y,q.z+.01),U(.30,.38),U(-.5,.5)+G)
    def anime(g,x):
        fe=g=='recolte'; W,H_,z1=1.72,1.05,2.02; Q=vergue_m(W,z1,ym-.06,.028,.05)
        if fe: Q+=NV.roulee(W,z1,ym-.06,X.voileb)
        else: q,f=voile_d(W,H_,z1,ym-.06,.32,x,5,.62,40,30,.02,1,4,.18); Q+=q+[NV.bout(f(s,.8),c.p(.292,1,s),.0085,.04) for s in(-1,1)]
        top=V((0,ym,zm+.03)); Q+=[NV.bout(top,tuple(h_),.009),*[NV.bout(top,c.p(.80 if fe and s>0 else .315,1,s),.009) for s in(-1,1)]]   # (deux pataras écartés : un étai jusqu'à l'étambot passerait dans la poitrine du barreur)
        Q+=[NV.bout(top-Z*.10,c.p(t+(.26 if fe and s>0 else 0),1,s),.0075) for t in(.42,.50) for s in(-1,1)]+NV.pennon((0,ym-.03,zm+.02),.46,.11,x,X.drap)
        if fe: Q+=NV.homme(f'mor-haleur{int(round(x*8))%8}',(.13,c.y(.44),.07),pi/2,.84)+NV.filet_pendu(c,.32,.66,1,x)+NV.homme('mor-pecheur-repos',(-.02,c.y(.14),.355),.5,.80)
        else: Q+=barreur_m(m_,.355,.82)+NV.homme('mor-pecheur-repos',(.21,c.y(.81),.365),-1.2,.80)   # (à côté de l'étai, non dessus)
        return Q
    return c,O,anime
# ============ LA GALÈRE D'OS
def galere():
    prepare(); graine(502); random.seed(502); c=CoqueN(5.9,1.44,.54,.26,.56,.62,2.2,2.4,3.4,6); O=coque_nor(c,8,[X.brai,X.brai,X.clin,X.brai],.017,46,13)+cotes_c(c,[.225+.072*i for i in range(9)],.08,.034,None,.12)
    q,h_=proue(c,.30,.090,.20,.12); O+=q; q,hp=poupe(c,.62,.19,.090,.20); O+=q; b,e=c.p(.995,1),c.p(.005,1); O+=crane_dragon((0,h_.y-.10,h_.z+.10),.98,.44,.10)
    # l'éperon : une défense de géant sous l'étrave
    O+=cote((0,c.y(.955),.16),(0,b.y-.66,.36),-.13,.080,(0,0,1),(),(.12,.34),X.os,.16,18)
    pl=.10; O+=fond_n(c,.05)+pont(c,pl,.05,.95)+pont(c,.37,.775,.95,.075,.04)+pont(c,.37,.055,.195,.075,.04)+madriers('front',[((-c.large(t,.3)+.05,c.y(t),.235),(c.large(t,.3)-.05,c.y(t),.235),.03,.27) for t in(.775,.195)],X.clin,.006)
    S_=[.255+.072*i for i in range(7)]; zp=.555
    for i,t in enumerate(S_):
        for s in(-1,1): q=c.p(t,1,s); O+=coffre((q.x-s*.36,q.y-.324,pl),.30,.21,i+s)
    for i,t in enumerate([.29+.072*i for i in range(7)]+[.815,.17]):   # les boucliers : des crânes et des rondaches rouillées, alternés
        for s in(-1,1):
            n=c.n(t,.93,s); a=math.atan2(n.y,n.x)+G; p=c.p(t,1,s,.05)
            if (i+(s>0))%2: O+=crane_b((p.x,p.y,c.zs(t)-.06),.23,a,.05,petit=True)
            else: o=rond('rondache',(0,0,0),[(.001,.055),(.040,.045),(.045,.022),(.125,.012),(.140,.018),(.145,-.010)],X.drap if i%4<2 else X.rouille,20); o.matrix_basis=M.Translation(V((p.x,p.y,c.zs(t)-.05)))@V((n.x,n.y,n.z*.25)).normalized().to_track_quat('Z','Y').to_matrix().to_4x4(); O+=[o,*spheres([V((p.x,p.y,c.zs(t)-.05))+n*.05],.030,X.rouille)]
    g_,m_=gouvernail_n(c,.11,-1,1.0,.026,.375+.98*.62); O+=g_; ym=c.y(.50); zm=3.00; O+=mat_m((0,ym,pl),zm-pl,.060)
    O+=ici(cercueil_b((0,0,0),0,.90,-G,X.mortbois),(.10,c.y(.235),pl+.10),.05)+NV.rouleau((.02,c.y(.745),pl),.10,4)+tas_cranes((-.02,c.y(.755),pl),.15,5,.17,501)+plaie(c,.40,.42,-1,.15,1)+plaie(c,.66,.38,1,.13,2)+plaie(c,.20,.50,1,.10,3)
    O+=barreur_m(m_,.375,.62)+NV.homme('mor-capitaine',(-.02,c.y(.872),.375),.0,.62)
    # deux potences à l'arrière, leurs lanternes vertes
    for s in(-1,1): q=c.p(.085,1,s,-.03); O+=[tube('croc',[q,q+Z*.62,q+V((s*.10,.02,.74)),q+V((s*.22,.03,.68))],.016,X.rouille,res=2)]+lanterne_v(tuple(q+V((s*.22,.03,.68))),.85,6 if s>0 else 0)
    vide_=((2,1),(5,-1))
    def anime(g,x):
        W,H_,z1=2.62,1.50,2.78; q,f=voile_d(W,H_,z1,ym-.075,.50 if g=='marche' else .38,x,7,1.02,60,44,.02,2,7,.17); Q=vergue_m(W,z1,ym-.075,.038,.06)+q+haubans_m(c,zm,ym,W,z1,f,tuple(h_+V((0,.10,.16))),tuple(hp),(.36,.42,.575,.635))
        Q+=rameurs_m(c,S_,zp,pl,g,x,1.46,manque=vide_)
        for k,(xx,t,r) in enumerate(((-.17,.818,.5),(.19,.805,-.4),(.13,.165,2.6))): Q+=NV.homme(f'mor-tir{int(round(x*6))%6}' if g=='attaque' else 'mor-archer-repos',(xx,c.y(t),.375),(0 if k<2 else .25) if g=='attaque' else r,.62)
        return Q+NV.pennon((0,ym+.02,zm-.02),.78,.16,x,X.drap)
    return c,O,anime
# ============ LE VAISSEAU FANTÔME
def vaisseau():
    prepare(); graine(503); random.seed(503); c=CoqueN(7.2,2.20,1.02,.36,.70,.86,2.4,2.6,3.6,6); O=coque_nor(c,11,[X.brai,X.brai,X.clin,X.brai],.019,48,15)+cotes_c(c,[.255+.066*i for i in range(9)],.10,.046,None,.16)
    q,h_=proue(c,.22,.115,.26,.10); O+=q; q,hp=poupe(c,.60,.22,.115,.26); O+=q; b,e=c.p(.995,1),c.p(.005,1); O+=NV.lisse_(c,.70,.026,X.pontb,.022)
    # la figure de proue : un crâne de géant, deux côtes en défenses
    F=[*crane_b((0,0,0),.84,0,-.10),*spheres([(s*.125,-.235,-.045) for s in(-1,1)],.052,X.vertl)]   # la face un peu relevée, un feu au fond des orbites
    O+=ici(F,(0,b.y-.30,b.z+.24))+[o for s in(-1,1) for o in cote((s*.22,b.y-.02,b.z+.02),(s*.42,b.y-.98,b.z+.52),.30,.060,(s*.95,0,-.30),(),(.10,.2),X.os,.18,20)]+[tube('sangle',[(.02+s*.02,b.y+.10,b.z-.06),(s*.24,b.y-.10,b.z+.06),(s*.30,b.y-.24,b.z+.26),(s*.20,b.y-.22,b.z+.56),(0,b.y-.20,b.z+.68)],.018,X.rouille,res=2) for s in(-1,1)]+feu_lueur((0,b.y-.62,b.z+.20),6,.08,(.16,1.,.34))
    pl=.30; z=1.10; O+=fond_n(c,pl-.05)+pont(c,pl,.22,.66)
    for t0,t1,tf in((.645,.955,.645),(.045,.235,.235)):
        w=c.large(tf,.9)-.03; O+=pont(c,z,t0,t1,.095,.004)+[objet('sous',[(s_*(c.large(t0+(t1-t0)*i/12,z)-.01),c.y(t0+(t1-t0)*i/12),z-.03) for i in range(13) for s_ in(-1,1)],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(12)],X.brai,False)]+madriers('front',[((x,c.y(tf),pl-.02),(x,c.y(tf),z),.115,.035,(0,1,0)) for x in np.arange(-w+.06,w-.03,.12)],X.clin,.008)+[boite('jour',-.15,.15,c.y(tf)-(.03 if tf<.5 else -.02),c.y(tf)+(-.02 if tf<.5 else .03),pl+.12,pl+.55,X.vertl,0)]
    O+=bastingage(c,.665,.90,.25,9,False)+bastingage(c,.075,.225,.25,6,False)
    for i,t in enumerate([.70+.045*k for k in range(5)]+[.095+.045*k for k in range(3)]+[.29,.36,.43,.50,.57]):
        for s in(-1,1): n=c.n(t,.93,s); p=c.p(t,1,s,.07); zz=c.zs(t)+(.12 if t>.66 or t<.23 else -.10); O+=crane_b((p.x,p.y,zz),.27,math.atan2(n.y,n.x)+G,.05,petit=True) if (i+(s>0))%2 else [o for o in ici(banniere_m(.25,.46,False,510+i,0,.03),(p.x,p.y,zz+.14),math.atan2(n.y,n.x)+G)]
    O+=plaie(c,.33,.50,-1,.20,4)+plaie(c,.60,.44,1,.22,5)+plaie(c,.78,.52,-1,.17,6)+plaie(c,.16,.52,1,.18,7)+plaie(c,.46,.40,1,.15,8)+feu_lueur((0,c.y(.45),.75),9,.25,(.16,1.,.34))
    S_=[.205+.0605*i for i in range(10)]; zp=.74; vis=(2,3,4,5,6)
    for t in S_:
        for s in(-1,1): u=c.u_a(t,zp); q=M.Translation(c.p(t,u,s,.024))@c.n(t,u,s).to_track_quat('Z','Y').to_matrix().to_4x4(); B=[rond('sab',(0,0,0),[(.066,0),(.066,.014),(.040,.016),(.038,.002)],X.rouille,12),rond('san',(0,0,0),[(.040,.003),(.001,.004)],X.nuit,12)]; [setattr(o,'matrix_basis',q) for o in B]; O+=B
    for i in vis:
        for s in(-1,1): q=c.p(S_[i],c.u_a(S_[i],zp),s); O+=coffre((q.x-s*.44,q.y-.324,pl),.32,.21,i+s)
    # le grand mât et sa voile, un second mât rompu à l'arrière avec un lambeau
    ym=c.y(.42); zm=4.20; O+=mat_m((0,ym,pl),zm-pl,.088); ya=c.y(.17); O+=mat_m((0,ya,z),1.75,.070,True)+vergue_m(1.45,z+1.42,ya-.08,.032,.20)+ici(banniere_m(1.10,1.02,False,520,5,.20),(0,ya-.10,z+1.40))
    O+=pend((-.62,ym-.10,3.66),.30,cage_m((0,0,0),.62,.17))
    # la hune aux archers : une cage thoracique de géant, sur ses poteaux
    ty=c.y(.585); hz=pl+1.52; T_=NB.tour_n(.92,.74,pl,1.50); E_=[o for o in T_ if o.name.startswith('ecu')]; T_=[o for o in T_ if o not in E_]; [bpy.data.objects.remove(o) for o in E_]
    O+=ici(T_+[o for a_,x_,y_ in((0,-.24,-.44),(0,.24,-.44),(pi,-.24,.44),(pi,.24,.44),(G,.53,0),(-G,-.53,0)) for o in crane_b((x_,y_,hz+.17),.21,a_,.05,petit=True)],(0,ty,0))
    for i in range(3):
        for s in(-1,1): O+=cote((s*.10,ty-.30+.30*i,pl+.30),(s*.56,ty-.30+.30*i,hz+.52),.34,.034,(s*.9,0,-.2),(),(),X.os,.30,14)
    H_=.52; g_,m_=gouvernail_n(c,.095,-1,1.55,.034,z+.98*H_); O+=g_
    O+=ici(cercueil_b((0,0,0),0,1.0,-G,X.mortbois),(.34,c.y(.265),pl+.10),.05)+ici(cercueil_b((0,0,0),0,1.0,-G,X.mortbois),(-.10,c.y(.262),pl+.10),-.05)+NV.rouleau((.45,c.y(.90),z),.11,4)+NV.ancre_((-.34,c.y(.905),z+.01),-.5,.72)+tas_cranes((-.46,c.y(.672),z),.17,6,.19,503)
    O+=NV.homme('mor-mage',(.27,c.y(.112),z),.0,H_*1.08)+barreur_m(m_,z,H_)+NV.homme('mor-lancier-repos',(.38,c.y(.862),z),-.2,H_)+NV.homme('mor-lancier-repos',(-.38,c.y(.862),z),.2,H_)+NV.homme('mor-pecheur-repos',(.46,c.y(.715),z),pi/2+.4,H_)+NV.homme('mor-garde',(-.50,c.y(.60),pl),-.6,H_)
    for s in(-1,1): q=c.p(.055,1,s,-.03); O+=[tube('croc',[q,q+Z*.95,q+V((s*.12,.04,1.10)),q+V((s*.28,.05,1.02))],.022,X.rouille,res=2)]+lanterne_v(tuple(q+V((s*.28,.05,1.02))),1.25,8 if s>0 else 0)
    def anime(g,x):
        W,Hv,z1=3.40,1.95,3.90; q,f=voile_d(W,Hv,z1,ym-.10,.60 if g=='marche' else .45,x,9,1.42,72,52,.02,3,9,.16); Q=vergue_m(W,z1,ym-.10,.055,.10)+q+haubans_m(c,zm,ym,W,z1,f,(0,b.y+.10,b.z+.30),tuple(hp),(.30,.345,.49,.535),.011)
        Q+=rameurs_m(c,S_,zp,pl,g,x,1.62,.30,.60,vis,.44,((1,1),(7,-1),(8,1)))
        at=g=='attaque'; br=.02 if not at else (.02+1.32*NV.lisse(0,.16,x) if x<.45 else 1.34-1.32*NV.lisse(.45,1,x)); Q+=NV.catapulte_nav((0,c.y(.755),z),br,.98)
        for k,(xx,yy) in enumerate(((-.26,-.16),(.26,-.16),(.02,.16))): Q+=NV.homme(f'mor-tir{int(x*6+k*2)%6}' if at else 'mor-archer-repos',(xx,ty+yy,hz),0 if at else(.3,-.4,2.2)[k],H_)
        return Q+NV.pennon((0,ym+.03,zm-.04),1.05,.22,x,X.drap)
    return c,O,anime
MORTS={'mor-barque':dict(f=barque,cadre=(560,560,280,370),roulis=(2.2,1.6,.014),gestes={'marche':dict(n=8,duree=1.6,foulee=1.6),'repos':dict(n=6,duree=2.6),'recolte':dict(n=8,duree=1.9)}),
 'mor-galere':dict(f=galere,cadre=(880,860,440,560),roulis=(1.1,.9,.014),gestes={'marche':dict(n=8,duree=1.5,foulee=1.9),'repos':dict(n=4,duree=2.4),'attaque':dict(n=6,duree=1.2,lacher=.60)}),
 'mor-vaisseau':dict(f=vaisseau,cadre=(1160,1160,580,790),roulis=(.7,.6,.012),gestes={'marche':dict(n=8,duree=2.0,foulee=2.1),'repos':dict(n=4,duree=2.8),'attaque':dict(n=8,duree=2.4,lacher=.30)})}
