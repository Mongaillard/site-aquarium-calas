# navires_samourais.py : la flotte des Samouraïs : la barque de la pêcheuse, la jonque de guerre, le château flottant. Chargé par navires.py (mêmes commandes, mêmes noms de gestes).
#   navires.py sam-barque|sam-jonque|sam-chateau-flottant essai|rendu|reflet|ombre …
# Repère de navires.py : la proue vers -Y, la flottaison à z=0, une unité par mètre. Les pièces des bâtiments (toits, cloisons, lanternes) sont dessinées deux fois plus grandes : ici(…,s=.5).
# L'équipage vient de equipage_nor.py : sam-rameur0..7, sam-barreur, sam-barreuse, sam-haleur0..7, sam-pecheur-repos, sam-tir0..5, sam-archer-repos, sam-lancier-repos, sam-capitaine.
from samourais_port import *
from navires_boreens import aviron,gouvernail_n,coffre
import engins_samourais as ES
pont=NV.pont; Z_=Z*1.
def prepare():
    if getattr(X,'sam_flotte',False): return
    matieres_nav_s(); X.sam_flotte=True; ES.X=X; X.br=X.or_dr; X.or_=X.or_s; X.lr=X.laquer; X.ln=X.laquen
    X.voile=NV.m_toile('voiles',(.74,.64,.46),.42); X.voileb=NV.m_toile('voilebs',(.012,.055,.245),.30); X.equipe=(X.drap,X.voileb)
B_=.5                       # l'échelle des pièces de bâtiment à bord
def bati(O,p,a=0.): return ici(O,p,a,B_)
# ---- la voile à lattes
def voile_l(W,Hv,z0,y0,creux,phase=0,n=6,bandes=(1,0,0,0,0,1),cap=.42,fleur=.36,flot=.016,mat_x=0.):
    """la grande voile de jonque : des laizes tendues entre des lattes de bambou en éventail, la fleur d'or sur ses deux faces. Le mât passe derrière, au quart de la voile ; cap : l'angle dont elle tourne autour de lui.
    Rend (objets, point(a,v)) : a de 0 (près du mât) à 1 (la chute), v de 0 (la bôme) à 1 (le pic)"""
    xl=lambda v:-W*(.27-.05*v); xr=lambda v:W*(.73-.30*max(0,v)**2.4); C_,S_=cos(cap),sin(cap)
    def plan(a,v): return xl(v)+(xr(v)-xl(v))*a,Hv*v*(.80+.20*a)+.05*Hv*a*(1-v)
    def creuse_(a,v): f=(v*n)%1; a=min(1,max(0,a)); return creux*sin(pi*a**.85)**.9*(.40+.60*sin(pi*(.12+.76*v)))+.030*W*sin(pi*f)*(.35+.65*sin(pi*a))+flot*sin(a*6+v*5-phase*tau)*a
    def pose_(x,y,z): return V((mat_x+x*C_-y*S_,y0+x*S_+y*C_,z0+z))
    def f(a,v,d=0.):
        x,z=plan(a,v); q=(v*n)%1; x-=.018*W*sin(pi*q)*a**6; return pose_(x,-creuse_(a,v)-d-.045,z)
    nx,k=26,7; O=[]
    for j in range(n):   # une laize par intervalle, un cheveu de jour contre les lattes
        vs=[f(i/nx,(j+.015+.97*r/k)/n) for r in range(k+1) for i in range(nx+1)]; o=objet('voile',vs,[(r*(nx+1)+i,r*(nx+1)+i+1,(r+1)*(nx+1)+i+1,(r+1)*(nx+1)+i) for r in range(k) for i in range(nx)],X.voileb if bandes[j] else X.voile); O.append(o)
    for j in range(n+1): r=.022 if 0<j<n else .036; O.append(tube('latte',[f(a,j/n,.0) for a in np.linspace(-.02,1.02,12)],r*(W/2.5)**.5,X.laquer if j in(0,n) else X.bambou,res=2))
    O+=spheres([f(a,j/n) for j in(0,n) for a in(-.03,1.03)],.034*(W/2.5)**.5,X.or_s)+[tube('ral',[f(1.,v) for v in np.linspace(0,1,6*n+1)],.0085,X.cordage,res=1),tube('ral',[f(0.,v) for v in np.linspace(0,1,13)],.0085,X.cordage,res=1)]
    if fleur:   # la fleur, dessinée dans le plan de la voile puis posée sur sa courbure, des deux côtés
        r=fleur*Hv/2; vc=.52; x0_,zc=plan(.47,vc)
        def inv(x,z):
            a,v=.5,z/Hv
            for _ in range(6): v=(z/Hv-.05*a)/max(.2,(.80+.20*a)-.05*a); a=(x-xl(v))/(xr(v)-xl(v))
            return a,v
        for sg in(1,-1):
            for o in fleur_or(r,.020)+[tube('cercle_f',[(r*1.20*cos(tau*i/36),0,r*1.20*sin(tau*i/36)) for i in range(36)],r*.045,X.or_fil,True,2)]:
                if o.type=='CURVE': bpy.context.view_layer.update(); m=bpy.data.meshes.new_from_object(o); q=bpy.data.objects.new('cercle_f',m); bpy.context.collection.objects.link(q); bpy.data.objects.remove(o); o=q; o.data.materials.clear(); o.data.materials.append(X.or_fil)
                for v_ in o.data.vertices:
                    x,h,z=v_.co; a,v=inv(x0_+x,zc+z); v_.co=pose_(x0_+x,-creuse_(a,v)-.045+sg*(h-.010),zc+z)
                O.append(o)
    return O,f
def ferlee(W,n,z0,y0,cap=.42,bandes=(1,0,0,0,0,1),mat_x=0.):
    """la voile amenée : les lattes empilées sur la bôme, la toile pliée entre elles"""
    C_,S_=cos(cap),sin(cap); O=[]
    for j in range(n):
        for q in range(2): O.append(tube('pli',[V((mat_x+W*(-.27+a)*C_+S_*.05,y0+W*(-.27+a)*S_-.05*C_+.008*sin(a*31+j*2),z0+.030+.052*j+.024*q+.008*sin(a*23+j))) for a in np.linspace(.02,.98-.03*j,14)],lambda s:.030*(.7+.3*sin(pi*s))*(1+.16*sin(s*37+j)),X.voileb if bandes[j] else X.voile,res=2))
    return O+[tube('latte',[V((mat_x+W*(-.28)*C_+S_*.05,y0+W*(-.28)*S_-.05*C_,z0)),V((mat_x+W*.75*C_+S_*.05,y0+W*.75*S_-.05*C_,z0))],.030,X.laquer,res=2)]+[tube('gar',[V((mat_x+W*(-.27+a)*C_+S_*.05+.075*cos(t)*S_,y0+W*(-.27+a)*S_-.05*C_-.075*cos(t)*C_,z0+.14+.185*sin(t))) for t in np.linspace(0,tau,11)],.009,X.cordage,res=1) for a in(.12,.36,.60,.84)]
def ecoutes(f,n,nœud,r=.0065): return [NV.bout(f(1.,j/n),nœud,r,.02) for j in range(n)]
def mat_s(p,h,r=.05,pen=0.):
    """un mât laqué, cerclé d'or, une boule dorée au sommet"""
    p=V(p); u=V((0,pen,1)); return troncs_('mat',[(p,p+u*h,r,r*.70)],X.laquen,None,12,.0)+[rond('cerc',p+u*h*z,[(r*(1.06-.32*z),0),(r*(1.20-.32*z),.008),(r*(1.20-.32*z),.040),(r*(1.06-.32*z),.048)],X.or_s,16) for z in(.06,.34,.62,.90)]+[rond('pomme',p+u*h,[(r*.75,0),(r*1.1,.02),(r*1.1,.035),(r*.5,.055),(r*.85,.09),(r*.75,.13),(.001,.17)],X.or_s,14)]
# ---- la coque
def etraves_s(c,h_av=.30,h_ar=.20,ep=.075,prof=.17,av=.10):
    """l'étrave et l'étambot laqués de noir, ferrés d'or. Rend (objets, sommet avant, sommet arrière)"""
    O=[]; T_=[]
    for sg,h in((1,h_av),(-1,h_ar)):
        b=c.p(.998 if sg>0 else .002,1); P=courbe([V((0,c.y(.5+sg*t),c.zk(.5+sg*t)-.012)) for t in(.30,.38,.44,.475)]+[V((0,b.y-sg*.04,b.z*.98)),V((0,b.y-sg*(.04+av*.5),b.z+h*.5)),V((0,b.y-sg*(.04+av),b.z+h))],7); n=len(P); O+=membrure(P,lambda s:ep*(1+.15*s),lambda s:prof*(.55+.45*min(1,s*3)),X.laquen)
        for i in(int(n*.62),int(n*.80)): u=(P[i+1]-P[i-1]).normalized(); O+=membrure([P[i]-u*.028,P[i]+u*.028],lambda s:ep*1.42,lambda s:prof*1.12,X.or_s,'collier')
        u=(P[-1]-P[-2]).normalized(); O+=membrure([P[-1]-u*.030,P[-1]+u*.035],lambda s:ep*1.55-.02*s,lambda s:prof*1.16-.02*s,X.or_s,'coiffe'); T_.append(P[-1]+u*.03)
    return O,T_[0],T_[1]
def lisses_or(c,U_,r=.012,off=.020): return [o for u in U_ for o in NV.lisse_(c,u,r,X.or_s,off)]
def rameurs_s(c,S_,zport,pl,g,x,lg,ouv=.34,s_=.60,visibles=None,xh=.36):
    """les avirons d'un pont, les hommes au chapeau conique assis sur leurs coffres"""
    O=[]; ph=x if g=='marche' else .76+.02*sin(tau*x); i_=int(round(ph*8))%8
    for i,t in enumerate(S_):
        for s in(-1,1):
            q=c.p(t,c.u_a(t,zport),s); O+=aviron((q.x+s*.02,q.y,zport),s,lg,ph,ouv=ouv)
            if visibles is None or i in visibles: O+=NV.homme(f'sam-rameur{i_}',(q.x-s*xh,q.y-.324*s_/.6,pl),pi,s_)
    return O
def barreur_s(g,z,s,nom='sam-barreur'): return NV.homme(nom,(g.x+.36*s,g.y+.24*s,z),0,s)
def pavois_s(l=.56,h=.62,genre=0,mat=None):
    """un grand bouclier de planches, debout : cadre laqué, la fleur d'or, une fente de tir ; à l'échelle des bâtiments, contre y=0, vers -Y"""
    m=mat or (X.drap,X.laquen,X.laquer)[genre%3]; O=[amas('planches',[((-l/2+l*(i+.5)/4,-.02,h/2),(l/8-.004,.020,h/2),0) for i in range(4)],m,.006),amas('cadre',[((s*(l/2-.022),-.045,h/2),(.026,.014,h/2),0) for s in(-1,1)]+[((0,-.045,z),(l/2,.014,.026),0) for z in(.026,h-.026)],X.laquen if genre%3!=1 else X.laquer,.005)]
    return O+(ici(fleur_or(min(l,h)*.30,.020),(0,-.045,h*.52)) if genre%3!=2 else [boite('fente',-l*.22,l*.22,-.05,-.02,h*.60,h*.68,X.nuit,0)])
def rang_pavois(c,ts,z,l=.56,h=.62,off=.03,g=0):
    """le rang de boucliers à cheval sur le plat-bord"""
    O=[]
    for i,t in enumerate(ts):
        for s in(-1,1): n=c.n(t,.93,s); p=c.p(t,1,s,off); O+=bati(pavois_s(l,h,(0,2)[(i+g)%2]),(p.x,p.y,z(t) if callable(z) else z),math.atan2(n.y,n.x)+G)
    return O
def tonneau(p,r=.10,h=.20): return [rond('fut',p,[(.001,0),(r*.86,0),(r*.98,h*.5),(r*.88,h),(r*.78,h),(r*.78,h*.88),(.001,h*.88)],X.boisb,18)]+[rond('cercle',(p[0],p[1],p[2]+h*z),[(r*.96,-.010),(r*1.03,0),(r*.96,.010)],X.bambouv,18) for z in(.20,.78)]

# ============ LA BARQUE DE LA PÊCHEUSE
def barque():
    prepare(); graine(601); random.seed(601); c=CoqueN(3.45,1.18,.40,.22,.44,.34,2.0,2.2,2.8,5); O=coque_nor(c,6,[X.brai,X.clin,X.clin,X.clin,X.clin,X.laquen],.017,34,9)+lisses_or(c,(.84,),.0085,.022)
    q,h_,hp=etraves_s(c,.30,.17,.060,.13,.10); O+=q; b=c.p(.995,1)
    # au bout d'un bambou, la lanterne de papier ; dessous, la corbeille de fer où l'on fait le feu qui attire le poisson
    O+=[tube('gaule',[h_-Z*.10+V((0,.05,0)),h_+V((0,-.10,.20)),h_+V((0,-.30,.30)),h_+V((0,-.44,.27))],lambda u:.017-.007*u,X.bambou,res=2)]+bati(lanterne_c((0,0,0),1.15,.10,4),tuple(h_+V((0,-.43,.27))))
    O+=fond_n(c,.035)+pont(c,.06,.13,.88,.095,.10)+pont(c,.36,.735,.935,.075,.045)+pont(c,.35,.07,.240,.075,.045)
    for t in(.33,.50): w=c.large(t,.32)-.02; O+=madriers('banc',[((-w,c.y(t),.315),(w,c.y(t),.315),.16,.040)],X.pontb,.010)
    # le taud de paille tressée sur ses cerceaux de bambou, entre le mât et la plage avant
    y0,y1=c.y(.735),c.y(.605); w=.50; zb=.38; hh=.50; m=14; F_=lambda a,y,d=0:(((w+d)*cos(a)),y,zb+(hh+d)*sin(a)**.8 if sin(a)>1e-6 else zb); vs=[F_(pi*i/m,y0+(y1-y0)*j/5) for j in range(6) for i in range(m+1)]; o=objet('taud',vs,[(j*(m+1)+i,j*(m+1)+i+1,(j+1)*(m+1)+i+1,(j+1)*(m+1)+i) for j in range(5) for i in range(m)],X.tatami,True); e=o.modifiers.new('e','SOLIDIFY'); e.thickness=.022
    O+=[o]+[tube('cerce',[F_(pi*i/14,y,.014) for i in range(15)],.012,X.bambou,res=2) for y in(y0+.01,(y0*2+y1)/3,(y0+y1*2)/3,y1-.01)]+[tube('cerce',[F_(a,y0-.02,.014),F_(a,y1+.02,.014)],.009,X.bambou,res=1) for a in np.linspace(.30,pi-.30,6)]
    O+=NV.panier((-.27,c.y(.41),.075),.155,.16,13)+NV.panier((.28,c.y(.42),.075),.13,.14,9)+NV.tas_filet((.14,c.y(.29),.10),.42)+NV.rouleau((-.13,c.y(.865),.385),.090,4)+tonneau((.17,c.y(.80),.385),.085,.17)+tonneau((-.26,c.y(.785),.385),.075,.15)
    O+=[tube('avi',[c.p(.33,1,s,-.10)+V((0,.35,.050)),c.p(.58,1,s,-.10)+V((0,-.02,.030))],.016,X.pontb,res=2) for s in(-1,1)]; g_,m_=gouvernail_n(c,.17,-1,.82,.022,.355+.98*.82,.22); O+=g_
    ym=c.y(.565); zm=2.42; O+=mat_s((0,ym,.05),zm-.05,.040)
    def anime(g,x):
        fe=g=='recolte'; Bd=(1,0,0,0,1); top=V((0,ym,zm+.02)); Q=[NV.bout(top,tuple(h_),.0085)]+[NV.bout(top-Z*.10,c.p(t,1,s),.0070) for t in(.44,.52) for s in(-1,1)]
        if fe: Q+=ferlee(1.42,5,1.02,ym-.03,.30,Bd)+[NV.bout(top-Z*.05,(1.42*.40,ym+.08,1.22),.006)]+NV.homme(f'sam-haleur{int(round(x*8))%8}',(.13,c.y(.44),.07),pi/2,.84)+NV.filet_pendu(c,.32,.60,1,x)+NV.homme('sam-barreuse',(m_.x+.36*.82,m_.y+.24*.82,.355),0,.82)
        else:
            q,f=voile_l(1.42,1.42,.92,ym-.03,.20,x,5,Bd,.26,.40,.014); Q+=q+ecoutes(f,5,f(1.,.2)+V((.10,.46,-.22)))+[NV.bout(f(1.,.2)+V((.10,.46,-.22)),c.p(.24,1,1),.0085,.03)]
            Q+=barreur_s(m_,.355,.82,'sam-barreuse')+NV.homme('sam-pecheur-repos',(-.20,c.y(.455),.07),.5,.80)
        return Q+NV.pennon((0,ym-.02,zm-.02),.44,.10,x,X.drap)
    return c,O,anime
# ============ LA JONQUE DE GUERRE
def jonque():
    prepare(); graine(602); random.seed(602); c=CoqueN(5.9,1.44,.54,.26,.50,.70,2.2,2.4,3.2,6); O=coque_nor(c,8,[X.brai,X.brai,X.laquen,X.clin,X.clin,X.clin,X.laquen,X.laquer],.017,46,13)+lisses_or(c,(.63,.885),.011)+NV.clous(c,.94,33,.0125,X.or_s)
    q,h_,hp=etraves_s(c,.40,.24,.095,.21,.14); O+=q; b,e=c.p(.995,1),c.p(.005,1)
    # la flamme d'or de l'étrave et son collier de soie rouge
    O+=bati(volute((0,0,0),(0,-1,0),1.55,X.or_s),tuple(h_+V((0,-.02,-.02))))+[tube('soie',[h_+V((.075*cos(t),.10*sin(t)+.03,-.16+.02*sin(2*t))) for t in np.linspace(0,tau,13)],.024,X.cordr,res=2)]+[o for s in(-1,1) for o in[tube('gl',[h_+V((s*.075,.03,-.16)),h_+V((s*.095,.02,-.30)),h_+V((s*.098,.02,-.47))],lambda u:.010+.020*(u>.35),X.cordr,res=2)]]
    pl=.10; O+=fond_n(c,.05)+pont(c,pl,.05,.95)+pont(c,.37,.775,.95,.075,.04)+pont(c,.37,.040,.205,.075,.04)+madriers('front',[((-c.large(t,.3)+.05,c.y(t),.235),(c.large(t,.3)-.05,c.y(t),.235),.03,.27) for t in(.775,.205)],X.laquen,.006)
    S_=[.255+.072*i for i in range(7)]; zp=.555
    for i,t in enumerate(S_):
        for s in(-1,1): q=c.p(t,1,s); O+=coffre((q.x-s*.36,q.y-.324,pl),.30,.21,i+s)
    O+=rang_pavois(c,[.291+.072*i for i in range(7)],lambda t:c.zs(t)-.10,.50,.56,.035)+rang_pavois(c,[.80,.85,.90],lambda t:c.zs(t)-.02,.50,.58,-.01,1)
    # le toit de tuiles du château arrière, sur ses quatre poteaux laqués ; le barreur se tient dessous
    yt=c.y(.140); zt=1.74; st=style(pas=.17,rang=.26,larg=.14,haut_=.10,chevp=.24,hafuh=.13,ep=.06); O+=bati(faite_y(-1.04,1.04,-1.16,1.16,0,.74,'irimoya',tg=.50,rel=.20,st=st,volutes=.55,poissons=.34),(0,yt,zt))
    xp={-1:.40,1:c.large(.140-.42/c.L,.40)-.075}; P=[(s*xp[k],yt+k*.42) for s in(-1,1) for k in(-1,1)]; O+=madriers('poteau',[((x,y,.37),(x,y,zt+.04),.052,.052) for x,y in P]+[((s*(xp[-1]+.10*(xp[-1]-xp[1])),yt-.50,zt-.01),(s*(xp[1]-.10*(xp[-1]-xp[1])),yt+.50,zt-.01),.045,.065) for s in(-1,1)]+[((-xp[k]-.08,yt+k*.42,zt-.01),(xp[k]+.08,yt+k*.42,zt-.01),.045,.065) for k in(-1,1)],X.laquer,.006)+boules([((x,y,zt-.085),.030) for x,y in P],X.or_s)
    O+=bati(rideau(1.50,.40,5),(0,yt-.44,zt-.03))+[o for s in(-1,1) for o in bati(lanterne_c((0,0,0),.86,.06,5),(s*.50,yt-.56,zt-.02))]
    g_,m_=gouvernail_n(c,.11,-1,1.0,.026,.375+.98*.62); O+=g_
    ym=c.y(.50); zm=3.50; O+=mat_s((0,ym,pl),zm-pl,.058); ya=c.y(.865); za=2.15; O+=mat_s((0,ya,.37),za-.37,.038,-.10)
    O+=NV.rouleau((.02,c.y(.745),pl),.10,4)+tonneau((.16,c.y(.235),pl),.10,.20)+tonneau((-.10,c.y(.232),pl),.09,.18)+ici(NV.ancre_((0,0,0),0,.60),(-.17,c.y(.935),.38),.4)+barreur_s(m_,.375,.62)+NV.homme('sam-capitaine',(.02,c.y(.225)+.22,.375),.0,.62)
    def anime(g,x):
        W,Hv=2.55,2.42; q,f=voile_l(W,Hv,.98,ym-.05,.36 if g=='marche' else .26,x,6,(1,0,0,0,0,1),.26,.36); Q=q; k=f(1.,.17)+V((.04,.62,-.16)); Q+=ecoutes(f,6,k)+[NV.bout(k,c.p(.24,1,1),.0095,.03)]
        u=V((0,-.10*(za-.37),0)); q,f2=voile_l(1.18,1.22,.98,ya-.10,.17,x+.3,4,(1,0,0,1),.30,.0,.012); Q+=q; k2=f2(1.,.25)+V((.05,.34,-.12)); Q+=ecoutes(f2,4,k2,.0055)+[NV.bout(k2,c.p(.72,1,1),.007,.02)]
        top=V((0,ym,zm)); t2=V((0,ya,za))+u; Q+=[NV.bout(top,t2,.0085),NV.bout(t2,tuple(h_),.0085),NV.bout(top,(0,yt-.40,zt+.42),.0085)]+[NV.bout(top-Z*.14,c.p(t,1,s),.0085) for t in(.425,.575) for s in(-1,1)]
        Q+=rameurs_s(c,S_,zp,pl,g,x,1.46)
        for i,(xx,t,r) in enumerate(((-.20,.795,.5),(.21,.80,-.4),(.0,.915,.1))): Q+=NV.homme(f'sam-tir{int(round(x*6))%6}' if g=='attaque' else 'sam-archer-repos',(xx,c.y(t),.375),0 if g=='attaque' else r,.62)
        return Q+NV.pennon((0,ym+.02,zm-.04),.78,.16,x,X.drap)+NV.pennon((0,ya+u.y,za-.04),.40,.09,x+.4,X.drap)
    return c,O,anime
# ============ LE CHÂTEAU FLOTTANT
def fenetres_s(l,h,n): return [o for i in range(n) for o in ici(fentes(.34,.42),(-l/2+l*(i+.5)/n,-.01,h))]
def chateau_flottant():
    prepare(); graine(603); random.seed(603); c=CoqueN(7.2,2.20,1.02,.36,.62,.62,2.4,2.6,3.4,6); O=coque_nor(c,11,[X.brai,X.brai,X.laquen,X.laquen,X.clin,X.clin,X.laquen,X.laquen,X.laquen,X.laquer],.019,48,15)+lisses_or(c,(.545,.905),.014)+NV.clous(c,.955,39,.017,X.or_s)
    q,h_,hp=etraves_s(c,.16,.34,.13,.28,.10); O+=q; b,e=c.p(.995,1),c.p(.005,1); z=1.10
    # la tête de dragon de bronze à la proue
    D_=ES.tete_dragon(1.55,.42); O+=ici(D_,(0,b.y+.02,b.z+.16))
    pl=.30; O+=fond_n(c,pl-.05)
    for t0,t1 in((.030,.965),): O+=pont(c,z,t0,t1,.095,.004)
    # le grand pont en encorbellement : une plate-forme plus large que la coque, ses têtes de poutre dorées, son rempart de boucliers
    xb,ya,yb=1.20,-1.12,2.62; zb=z+.10; O+=[amas('plateforme',[((0,ya+(yb-ya)*(i+.5)/26,zb-.018),(xb,(yb-ya)/52-.004,.020),0) for i in range(26)],X.pontb,.004)]+madriers('longrine',[((s*(xb-.03),ya-.02,zb-.07),(s*(xb-.03),yb+.02,zb-.07),.075,.11) for s in(-1,1)]+[((-xb-.02,y,zb-.07),(xb+.02,y,zb-.07),.075,.11) for y in(ya+.02,yb-.02)],X.laquer,.010)
    Y_=np.linspace(ya+.16,yb-.16,9); O+=madriers('tete_p',[((s*(xb-.55),y,zb-.16),(s*(xb+.09),y,zb-.16),.070,.085) for s in(-1,1) for y in Y_]+[((s*(xb-.60),y,zb-.25),(s*(xb-.10),y,zb-.25),.060,.070) for s in(-1,1) for y in Y_],X.laquen,.008)+madriers('about',[((s*(xb+.075),y,zb-.16),(s*(xb+.112),y,zb-.16),.078,.093) for s in(-1,1) for y in Y_],X.or_s,.008)
    R=[]      # (en unités de bâtiment, autour du centre de la plate-forme)
    yc=(ya+yb)/2; X2,Y2=xb/B_-.05,(yb-ya)/2/B_-.05
    for s in(-1,1):
        n=11; R+=[o for i in range(n) for o in ici(pavois_s(2*Y2/n-.03,.92,(0,2,1,2)[i%4]),(s*X2,-Y2+2*Y2*(i+.5)/n,0),s*G)]
    for k,a in((-1,0),(1,pi)):
        n=7; R+=[o for i in range(n) if not(k<0 and i==3) for o in ici(pavois_s(2*X2/n-.03,.92,(0,2)[i%2]),((-X2+2*X2*(i+.5)/n),k*Y2,0),a)]
    R+=madriers('main',[((s*X2,-Y2-.08,.96),(s*X2,Y2+.08,.96),.09,.07) for s in(-1,1)]+[((-X2-.08,k*Y2,.96),(X2+.08,k*Y2,.96),.09,.07) for k in(-1,1)],X.laquer,.010)+boules([((sx*X2,sy*Y2,1.06),.085) for sx in(-1,1) for sy in(-1,1)],X.or_s); O+=bati(R,(0,yc,zb))
    # le donjon : un étage blanc à fentes de tir, sa jupe de tuiles, la galerie rouge, l'étage aux cloisons de papier, le grand toit aux poissons d'or
    a0,a1,b0,b1=-1.52,1.52,-2.10,2.30; h1=1.55; T=corps_s(a0,a1,b0,b1,0,h1); nb=.62      # le bas du mur est bardé de noir
    T+=[boite('bardage',a0-.03,a1+.03,b0-.03,b1+.03,.0,nb,X.laquen,.02)]+madriers('couvre_j',[((x,b0-.045,.0),(x,b0-.045,nb),.045,.035) for x in np.linspace(a0+.05,a1-.05,9)]+[((x,b1+.045,.0),(x,b1+.045,nb),.045,.035) for x in np.linspace(a0+.05,a1-.05,9)]+[((s*(a1+.045),y,.0),(s*(a1+.045),y,nb),.045,.035,(1,0,0)) for s in(-1,1) for y in np.linspace(b0+.05,b1-.05,12)],X.laquen,.006)
    T+=ici(fenetres_s(3.0,.84,2)[:0]+[o for s in(-1,1) for o in ici(fentes(.52,.44),(s*1.02,0,.82))]+porte_s(1.02,1.18,X.boisf),(0,b0-.03,.02))+ici(fenetres_s(2.6,.84,3),(0,b1+.03,0),pi)+[o for s in(-1,1) for o in ici(fenetres_s(3.9,.84,5),(s*(a1+.03),.10,0),s*G)]
    st=style(pas=.20,rang=.30,larg=.15,haut_=.11,chevp=.28); c0,c1,d0,d1=-1.02,1.02,-1.36,1.62; dv=.52; T+=toit_s(a0-dv,a1+dv,b0-dv,b1+dv,h1-.02,.62,'etage',(c0,c1,d0,d1),rel=.22,st=st,volutes=.72)
    zg=h1+.60; gx,g0,g1=1.40,-2.06,1.96; T+=plancher_s(-gx,gx,g0,g1,zg,.07,.20)+madriers('ceinture',[((-gx-.04,y,zg-.08),(gx+.04,y,zg-.08),.09,.12) for y in(g0,g1)]+[((s*gx,g0,zg-.08),(s*gx,g1,zg-.08),.09,.12) for s in(-1,1)]+[((sx*(gx-.08),y,zg-.62),(sx*(gx-.08),y,zg-.06),.09,.09) for sx in(-1,1) for y in(g0+.10,-.9)],X.laquer,.010)+garde_corps([(-gx+.05,g0+.05,zg),(gx-.05,g0+.05,zg),(gx-.05,g1-.05,zg),(-gx+.05,g1-.05,zg)],.40,X.laquer,True,.55,boules_=X.or_s)
    h2=1.42; T+=[boite('dedans',c0+.03,c1-.03,d0+.03,d1-.03,zg,zg+h2,X.papierl,0)]+madriers('poteau',[((x,y,zg),(x,y,zg+h2),.11,.11) for x in(c0,c1) for y in(d0,(d0+d1)/2,d1)]+[((x,y,zg),(x,y,zg+h2),.09,.09) for x in(-.34,.34) for y in(d0,d1)]+[((c0-.08,y,zg+h2-.05),(c1+.08,y,zg+h2-.05),.10,.12) for y in(d0,d1)]+[((x,d0-.08,zg+h2-.05),(x,d1+.08,zg+h2-.05),.10,.12) for x in(c0,c1)],X.laquer,.012)
    T+=[o for k,yy,a in((-1,d0,0),(1,d1,pi)) for x in(-.68,0,.68) for o in ici(shoji(.60,h2-.12,.26,3,5,abs(x)<.1),(x,yy,zg+.01),a)]+[o for s in(-1,1) for y in(d0+.40,d0+1.10,d0+1.88,d0+2.58) for o in ici(shoji(.66,h2-.12,.26,3,5),(s*c1,y,zg+.01),s*G)]
    T+=faite_y(c0-.62,c1+.62,d0-.62,d1+.62,zg+h2+.02,1.22,'irimoya',tg=.46,rel=.30,st=style(pas=.20,rang=.30,larg=.17,haut_=.13,hafuh=.19),volutes=.95,poissons=.62,pignon=lambda l,h:medaillon((0,-.02,h*.34),min(l*.16,h*.24)))
    T+=[o for s in(-1,1) for o in ici(rideau(.92,.44,3,True),(s*.95,b0-.03,h1-.10))]+[o for s in(-1,1) for o in lanterne_c((s*.66,b0-.30,h1-.06),1.15,.08,6)]; O+=bati(T,(0,.98,zb))
    # les bannières debout, deux devant, deux derrière ; les pièces du pont
    for s in(-1,1): O+=ici(nobori((0,0,0),3.1,.60,1.95,0,s,603+s,False),(s*(xb-.10),yb-.12,zb),0,.60)+ici(nobori((0,0,0),2.7,.56,1.70,0,s,605+s,False),(s*(c.large(.665,z)-.09),c.y(.668),z),0,.56)
    O+=NV.garde_corps(c,.675,.955,c.zs(.66)-.0,.20,14,-.03)[:0]+rang_pavois(c,[.695,.74,.785,.83,.875],lambda t:c.zs(t)-.05,.58,.62,-.01)
    S_=[.205+.0605*i for i in range(10)]; zp=.62
    for t in S_:
        for s in(-1,1): u=c.u_a(t,zp); q=M.Translation(c.p(t,u,s,.024))@c.n(t,u,s).to_track_quat('Z','Y').to_matrix().to_4x4(); B=[rond('sab',(0,0,0),[(.070,0),(.070,.014),(.044,.016),(.042,.002)],X.or_s,14),rond('san',(0,0,0),[(.044,.003),(.001,.004)],X.nuit,14)]; [setattr(o,'matrix_basis',q) for o in B]; O+=B
    H_=.52; g_,m_=gouvernail_n(c,.055,-1,1.45,.034,z+.98*H_); O+=g_
    O+=NV.rouleau((.42,c.y(.905),z),.11,4)+NV.ancre_((-.30,c.y(.91),z+.01),-.5,.72)+tonneau((.62,-1.36,z),.12,.24)+tonneau((.70,-1.62,z),.10,.20)
    O+=barreur_s(m_,z,H_)+NV.homme('sam-capitaine',(-.42,-.62,zb),.2,H_*1.12)+NV.homme('sam-lancier-repos',(.38,c.y(.865),z),-.2,H_)+NV.homme('sam-lancier-repos',(-.38,c.y(.865),z),.2,H_)+NV.homme('sam-lancier-repos',(.92,-.70,zb),-.5,H_)+NV.homme('sam-lancier-repos',(-.95,2.30,zb),2.6,H_)
    for s in(-1,1): q=c.p(.030,1,s,-.03); O+=[tube('croc',[q,q+Z*.80,q+V((s*.12,.04,.95)),q+V((s*.26,.05,.90))],.020,X.laquen,res=2)]+bati(lanterne_c((0,0,0),1.25,.06,7),tuple(q+V((s*.26,.05,.91))))
    zt=zb+zg*B_; O+=mat_s((0,.98+d1*B_+.62,zb),3.62,.045)
    def anime(g,x):
        at=g=='attaque'; br=.02 if not at else (.02+1.32*NV.lisse(0,.16,x) if x<.45 else 1.34-1.32*NV.lisse(.45,1,x)); p_=X.poutre,X.bord,X.fer; X.poutre,X.bord,X.fer=X.laquer,X.laquen,X.or_dr; Q=NV.catapulte_nav((0,c.y(.768),z),br,.98); X.poutre,X.bord,X.fer=p_
        ph=x if g=='marche' else .76+.02*sin(tau*x)
        for i,t in enumerate(S_):
            for s in(-1,1): q=c.p(t,c.u_a(t,zp),s); Q+=aviron((q.x+s*.02,q.y,zp),s,1.55,ph+.012*i,ouv=.30)
        for k,xx in enumerate((-.44,0,.44)): Q+=NV.homme(f'sam-tir{int(x*6+k*2)%6}' if at else 'sam-archer-repos',(xx,.98+(g0+.40)*B_,zt),0 if at else(.3,-.1,-.4)[k],H_)
        top=V((0,.98+d1*B_+.62,zb+3.62)); return Q+NV.pennon((0,top.y-.02,top.z-.06),1.05,.24,x,X.drap)
    return c,O,anime
SAM={'sam-barque':dict(f=barque,cadre=(560,560,280,370),roulis=(2.2,1.6,.014),gestes={'marche':dict(n=8,duree=1.6,foulee=1.6),'repos':dict(n=6,duree=2.6),'recolte':dict(n=8,duree=1.9)}),
 'sam-jonque':dict(f=jonque,cadre=(880,860,440,560),roulis=(1.1,.9,.014),gestes={'marche':dict(n=8,duree=1.5,foulee=1.9),'repos':dict(n=4,duree=2.4),'attaque':dict(n=6,duree=1.2,lacher=.60)}),
 'sam-chateau-flottant':dict(f=chateau_flottant,cadre=(1160,1160,580,790),roulis=(.7,.6,.012),gestes={'marche':dict(n=8,duree=2.0,foulee=2.1),'repos':dict(n=4,duree=2.8),'attaque':dict(n=8,duree=2.4,lacher=.30)})}
