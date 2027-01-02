# ocelans_bat.py : les quatre bâtiments de l'image de référence (centre-ville, maison, tour de guet, forge). L'image est vue de l'autre côté : ici la façade regarde en bas à gauche, du côté du soleil, comme chez les autres peuples.
from ocelans_bat_outils import *
from math import exp
def avec(f,**k): return lambda:(matieres_oce(),f(**k))[1]
def socle_o(hx,hy,h,centre=(0,0),rangs=4,lb=.46,g=1,talus=.06,mousse=.62,saute=None,dalle=.52,coul=PIERRE):
    """un socle de pierres : ses rangs, sa rive de grosses dalles, son dallage, la mousse au bord"""
    cx,cy=centre; O=coeur(hx,hy,0,h-.06,talus,.10,centre); O+=blocs_o(assises_o(hx,hy,0,h-.13,talus,rangs,lb,.32,g,centre=centre,saute=saute),g+1,.040,coul,mousse=lambda c:mousse+.30*max(0,1-c[2]/h*1.6)); a,b=hx-talus+.05,hy-talus+.05
    O+=blocs_o(assises_o(a,b,h-.13,h,0,1,lb*1.25,.42,g+2,centre=centre),g+3,.034,DALLE,mousse=mousse*.62)+blocs_o(dalles_o(cx-a+.40,cx+a-.40,cy-b+.40,cy+b-.40,h-.012,.10,dalle,g+4),g+5,.026,DALLE*.92,.13,mousse=mousse*.42); return O
def escalier_o(l,n,h,run,g=1,larg=.30,saillie=.16,ep=.15,mousse=.42,lb=.55,k=5,z0=0.,rang=.30,court=0.):
    """un escalier entre ses deux échiffres ; le haut en y=0, il descend vers -Y"""
    B,C=marches_o(l+.10,n,h,run,g,lb,z0); O=blocs_o(B,g,.018,PIERRE*.95,.10,mousse=mousse+.10,joint=.008,use=.008,bombe=.006)+blocs_o(C,g+1,.016,DALLE*1.12,.07,mousse=mousse*.8,joint=.007,use=.008,bombe=.005); L_=n*run
    for s in(-1,1): x0,x1=sorted((s*l/2,s*(l/2+larg))); B,C=rampe_o(x0,x1,h,L_,g+5+s,saillie,ep,k,z0,rang,pied=-court); O+=blocs_o(B,g+7+s,.030,mousse=mousse+.20)+blocs_o(C,g+9+s,.024,DALLE*1.10,.10,mousse=mousse*.8,joint=.007,use=.008,bombe=.006)
    return O
def toit_maison(hx,hy,z,H,fx,centre=(0,0),rangs=4,g=1,vert=.09,dens=.035,noeuds=4,dessous=False,**k):
    """le toit à quatre pans : l'égout à hx, hy ; le faîte de -fx à fx"""
    cx,cy=centre; P=[(cx-hx,cy-hy,z),(cx+hx,cy-hy,z),(cx+hx,cy+hy,z),(cx-hx,cy+hy,z)]; F0,F1=(cx-fx,cy,z+H),(cx+fx,cy,z+H); O=versant(P[0],P[1],F1,F0,rangs,g,dens,vert=vert,dessous=dessous,**k)+versant(P[1],P[2],F1,F1,rangs,g+1,dens,vert=vert,dessous=dessous,**k)
    O+=au_dos(g+50,lambda:versant(P[2],P[3],F0,F1,rangs,g+2,dens*1.15,vert=vert,dessous=dessous,**k)+versant(P[3],P[0],F0,F0,rangs,g+3,dens*1.1,vert=vert,dessous=dessous,**k)); O+=[q for i,(p,f) in enumerate(((P[0],F0),(P[1],F1),(P[2],F1),(P[3],F0))) for q in aretier(p,f,g+5+i,rangs,vert=vert)]
    return O+(faitage(F0,F1,g+9,noeuds) if noeuds else [])
def sabliere(hx,hy,z,centre=(0,0),r=.075,dep=.22):
    """les quatre perches qui portent l'égout"""
    x,y=centre; return perche((x-hx-dep,y-hy,z),(x+hx+dep,y-hy,z),r)+perche((x-hx-dep,y+hy,z),(x+hx+dep,y+hy,z),r)+perche((x-hx,y-hy-dep,z-.10),(x-hx,y+hy+dep,z-.10),r)+perche((x+hx,y-hy-dep,z-.10),(x+hx,y+hy+dep,z-.10),r)
def mur_enduit(a,b,z0,h,ep=.14,trou=None,bande=(.16,.62),n=7,dehors=True):
    """un mur d'enduit ocre de a vers b (dehors à droite de la marche), sa plinthe de pierre, sa bande rouge à clés blanches ; trou : (s0, s1, hauteur) d'une porte"""
    a,b=V((*a,0)),V((*b,0)); L_=(b-a).length; an=math.atan2((b-a).y,(b-a).x); M_=[(0,L_)] if not trou else [(0,trou[0]),(trou[1],L_)]; O=[]
    for s0,s1 in M_:
        if s1-s0<.05: continue
        O+=[boite('enduit',s0,s1,0,ep,z0,z0+h,X.enduit,.02)]+blocs_o([pv(s0+(s1-s0)*i/k,s0+(s1-s0)*(i+1)/k,-.05,.06,z0-.02,z0+bande[0]) for k in(max(1,round((s1-s0)/.42)),) for i in range(k)],int(L_*7+s0*3),.025,mousse=.35)
        if bande[1]: m=max(1,round((s1-s0)/L_*n)); O+=[boite('bande',s0+.005,s1-.005,-.018,.02,z0+bande[0],z0+bande[1],X.rouge_,.006)]+ici(grecque_o(s1-s0-.06,(bande[1]-bande[0])*.60,m,.022),((s0+s1)/2,-.018,z0+bande[0]+(bande[1]-bande[0])*.20))
    if trou: O.append(boite('enduit',trou[0],trou[1],0,ep,z0+trou[2],z0+h,X.enduit,.02))
    return ici(O,tuple(a),an)
def porte_o(l,h,g=1,rideau=True,prof=.9):
    """l'huisserie de bois : deux poteaux carrés, un linteau qui dépasse, le noir du dedans, la tenture du camp à demi tirée"""
    O=madriers('jambage',[((s*(l/2+.07),-.04,0),(s*(l/2+.07),-.04,h),.17,.20,(0,1,0)) for s in(-1,1)],X.brun,.025,.014)+madriers('linteau',[((-l/2-.30,-.06,h+.09),(l/2+.30,-.06,h+.09),.25,.20,(0,0,1))],X.brun,.03,.016)+[boite('dedans',-l/2-.02,l/2+.02,.06,prof,0,h+.02,X.noir,0)]; O+=[q for s in(-1,1) for q in tours((s*(l/2+.07),-.04,h-.08),(0,0,1),.125,.10,.018)]
    if rideau: R=R_(g); w=l*.42; f=lambda u,v:A3(l/2-w*(1-.12*v)*(1-u)-.02,.02+.035*sin(u*13)*(.4+.6*v),h-.03-(h-.42)*v); O+=[EJ.grille('rideau',f,18,16,X.tenture,lambda u,v:(u,1-v),ep=.014)]+frange_o([f(i/16,1) for i in range(17)],.10,g)
    return O
# ============ LA MAISON
def maison_(g=310):
    graine(g); random.seed(g); O=[]; H=.84; cy=.42; hx,hy=3.02,1.92; c=(0,cy); y0=cy-hy; xe=-.10
    O+=socle_o(hx,hy,H,c,3,.48,g,.05)+ici(escalier_o(1.10,5,H,.27,g+20,.27,.12,.13,k=4,lb=.62),(xe,y0+.04,0))
    # les murs : la pièce occupe les deux tiers, l'auvent le reste
    hm=2.02; zt=H+hm; xa,xb=-1.02,2.42; ya,yb=y0+.50,cy+hy-.40; O+=mur_enduit((xa,ya),(xb,ya),H,hm,trou=(1.30,2.26,1.46),n=7,bande=(.16,.66))+mur_enduit((xb,ya),(xb,yb),H,hm,n=5,bande=(.16,.66))+ici(porte_o(.96,1.44,g+3),(xa+1.78,ya,H))+au_dos(g+31,lambda:mur_enduit((xb,yb),(xa,yb),H,hm,n=7,bande=(.16,.66))+mur_enduit((xa,yb),(xa,ya),H,hm,n=5,bande=(.16,.66)))
    # les poteaux et leurs cordes, les perches de l'égout
    px,py=2.68,hy-.26; P=[(px,cy-py),(xa-.02,cy-py),(-px,cy-py),(px,cy+py),(px,cy+.10),(-px,cy+py),(-px,cy+.10)]
    for i,(x,y) in enumerate(P): O+=poteau_o((x,y,H-.02),hm+.02,.105,X.brun,(.74,) if i else (.72,.08),g=i)
    O+=sabliere(px,py,zt,c)+perche((-px-.06,cy-py-.02,H+1.10),(xa+.06,cy-py-.02,H+1.10),.05)+[q for x in(-px,xa) for q in tours((x,cy-py,H+1.10),(0,0,1),.112,.16,.021)]
    # le grand toit
    O+=toit_maison(3.00,2.00,H+hm-.02,1.52,1.62,c,4,g+40,vert=.10)
    # la tenture du flanc sur sa perche, le tapis bleu du socle
    zb=H+1.50; O+=perche((px+.10,cy-py-.32,zb),(px+.10,cy+.36,zb),.048)+[q for y in(cy-py,cy+.10) for q in tours((px,y,zb),(0,0,1),.112,.15,.021)]+ici(tenture_o(.80,1.26,barre=False,g=5,mat=X.tenture,frange=.14,r=.045),(px+.11,cy-.78,zb+.05),G)
    O+=ici(tapis_o(.90,.80,0,0.,.74,6),(1.98,y0-.045,H+.006))
    # l'étendard du camp devant le socle, un autre derrière
    from ocelans_bat2 import banniere_o; O+=banniere_o((2.92,y0-.62,0),3.05,.70,1.75,.05,g+1)+au_dos(g+35,lambda:banniere_o((-2.3,cy+hy+.32,0),2.35,.66,1.45,pi,g+2,False))
    # les jarres, les paniers
    O+=panier_o((px-.28,y0+.26,H),.24,.30,'mais',3)+jarre_o((1.38,y0+.24,H),.23,.52,1)+jarre_o((-1.36,y0+.28,H),.17,.42,2)+jarre_o((-1.86,y0+.98,H),.25,.66,0)+jarre_o((-1.74,y0+.58,H),.21,.54,0)+panier_o((-2.24,y0+.92,H),.21,.52,'feuilles',5)
    # le brasero sur son pilier, au bout de la façade
    O+=brasero_o((-hx-.22,y0-.02,0),1.05,.92,.40,g+7)
    # la verdure : au pied du socle, contre l'escalier, au coin du flanc
    O+=massif((-1.42,y0-.36,0),.70,g+1,1)+massif((1.02,y0-.26,0),.50,g+2,0)+massif((hx+.36,cy+.55,0),.80,g+3,2)+massif((hx+.18,cy+1.52,.30),1.12,g+4,0,10)+massif((-hx-.34,cy+1.2,0),.66,g+5,1)+massif((-2.40,y0-.30,0),.42,g+6,0)+au_dos(g+33,lambda:massif((-1.6,cy+hy+.3,0),.8,g+7,1)+massif((1.4,cy+hy+.35,0),.9,g+8,1))
    O+=rochers_o([(hx+.30,cy-.50,.21),(hx+.42,cy-1.0,.13),(-2.86,y0-.52,.12),(2.45,y0-.30,.13),(-.98,y0-1.18,.10),(hx+.5,cy+2.0,.24)],g)
    O+=mousse_bord(couronne_o(hx+.03,hy+.03,.0,c),g+1,.12,.75,(.9,1.9))+mousse_bord(couronne_o(hx-.02,hy-.02,H-.02,c),g+2,.16,.42,(.6,1.1))+lierre_o([((-2.1,y0,H-.02),(0,-1,0),.50,.34),((2.75,y0,H-.02),(0,-1,0),.42,.26),((hx,cy-1.4,H-.02),(1,0,0),.40,.30),((hx,cy+.9,H-.02),(1,0,0),.62,.40)],g+3)
    return O+sol_o((3.62,3.30),g,.87,lambda x,y:abs(x-xe)<.75 and y<y0-1.0,44,30)
def maison(): return maison_()
# ============ LA TOUR DE GUET
def conque(p=(0,0,0),s=1.,a=0.,pen=0.):
    """la grande conque : une spire de six tours autour de l'axe X, sutures creuses, côtes et nœuds sur l'épaule, le canal effilé ; chaque point porte sa couleur"""
    n=230; m=18; vs=[];C=[]; tr=6.0; base,ro,cr=ar(.560,.395,.265),ar(.440,.185,.105),ar(.640,.520,.390)
    for i in range(n+1):
        q=i/n; th=tau*tr*q; k=exp(-2.55*(1-q)); R=.235*k; r=.300*k; x=-.86+1.08*k
        for j in range(m):
            f=tau*j/m; no=max(0,cos(f+.75))**7*max(0,sin(th*4.5))**2; e=r*(1+.30*no+.030*sin(f*8)); d=R*.72+e*cos(f)*.98; vs.append((x+e*(1.02 if sin(f)<0 else 1.25)*sin(f),d*cos(th),d*sin(th))); g=.5+.5*sin(f*8+.6); c=base*(1-.45*g)+ro*.45*g; c=c*(1-.55*no)+cr*.55*no; C.append(c*(.38+.62*min(1,max(0,(cos(f)+.55)/.9))))
    fs=[(i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j) for i in range(n) for j in range(m)]+[tuple(range(m-1,-1,-1)),tuple(n*m+j for j in range(m))]; nc=len(vs); N2=26; M2=20      # le canal : il prolonge le dernier tour et s'effile
    for i in range(N2+1):
        u=i/N2; rr=.40*(1-u)**.85*(1-.25*sin(pi*u))+.018
        for j in range(M2): f=tau*j/M2; g=.5+.5*sin(f*9); vs.append((.10+.92*u,rr*cos(f)*(1+.03*sin(f*9)),rr*sin(f)*(1+.03*sin(f*9))-.05*sin(pi*u))); C.append((base*(1-.4*g)+ro*.4*g)*(.80+.2*u))
    fs+=[(nc+i*M2+j,nc+i*M2+(j+1)%M2,nc+(i+1)*M2+(j+1)%M2,nc+(i+1)*M2+j) for i in range(N2) for j in range(M2)]+[tuple(nc+N2*M2+j for j in range(M2))]; o=objet('conque',vs,fs,X.conque,True); o.data.attributes.new('robe','FLOAT_COLOR','POINT').data.foreach_set('color',np.c_[np.array(C),np.ones(len(C))].astype('f4').ravel()); return ici(penche([o],(0,0,0),'Y',pen),p,a,s)
def boules_o(P,mat,n=2,nom='boules'): return [o for q in sorted({r for _,r in P}) for o in spheres([tuple(p) for p,r in P if abs(r-q)<1e-6],q,mat,n)]
def fanion_o(p,h=2.2,a=0.,s=1,g=1):
    """un petit mât de bois, sa traverse, un carré d'étoffe du camp"""
    O=perche((0,0,0),(0,0,h),.050,X.boisc2,.06)+[rond('fer',(0,0,h-.02),[(.052,0),(.062,.05),(.045,.14),(.001,.26)],X.boisc2,10)]+perche((-.20,-.05,h-.16),(.62,-.05,h-.06),.030,X.boisc2,.05)+croise((0,-.03,h-.14),(1,0,.1),(0,0,1),.042,.016); O+=ici(tenture_o(.42,.62,barre=False,g=g,mat=X.bleu_uni,frange=.15,r=.030,vent=.10),(.34,-.05,h-.09)); return ici(O,p,a) if s>0 else ici([o for o in O],p,a)
def plateforme(z,w,h,g=1,garde=True,milieu=True):
    """la plate-forme de bambou : les poutres croisées aux bouts sciés, le plancher, les poteaux, la double lisse et ses balustres, tout lié de corde ; w : la demi-largeur des poteaux, h : leur hauteur"""
    O=[]; d=.30
    for s in(-1,1): O+=perche((-w-d,s*w,z+.02),(w+d,s*w,z+.02),.115,X.boisb_)+perche((s*w,-w-d,z+.17),(s*w,w+d,z+.17),.115,X.boisb_)
    for x in np.linspace(-w*.55,w*.55,3): O+=perche((x,-w-.16,z+.16),(x,w+.16,z+.16),.075,X.boisb_)
    O+=madriers('plancher',[((-w-.05,y,z+.27),(w+.05,y,z+.27),2*w/11-.012,.05) for y in np.linspace(-w+.10,w-.10,11)],X.boisb_,.010); C=[(x,y) for x in(-w,w) for y in(-w,w)]
    for i,(x,y) in enumerate(C): O+=bambou((x,y,z-.06),(x,y,z+h),.105,.62)+tours((x,y,z+.42),(0,0,1),.108,.15,.022,g=i)+tours((x,y,z+h-.14),(0,0,1),.108,.14,.022,g=i)+croise((x,y-.02,z+.12),(1,0,0),(0,0,1),.10,.022,2)
    if garde:
        for z1,r in((z+.44,.062),(z+1.12,.068)):
            for s in(-1,1): O+=bambou((-w-.12,s*(w+.03),z1),(w+.12,s*(w+.03),z1),r,.55)+bambou((s*(w+.03),-w-.12,z1+.05),(s*(w+.03),w+.12,z1+.05),r,.55)
            for i,(x,y) in enumerate(C): O+=tours((x,y,z1+.02),(0,0,1),.150,.17,.023,g=i+7)
        for s in(-1,1):
            for q in np.linspace(-w,w,8)[1:-1]: O+=bambou((q,s*(w+.03),z+.42),(q,s*(w+.03),z+1.10),.040,.30)+bambou((s*(w+.03),q,z+.42),(s*(w+.03),q,z+1.14),.040,.30)
    if milieu:
        for s in(-1,1): O+=bambou((s*w,0,z),(s*w,0,z+h),.075,.55)+tours((s*w,0,z+1.14),(0,0,1),.10,.13,.02)
    return O
def tour_guet(g=320,avec_sol=True):
    graine(g); random.seed(g); O=[]; b,t,H=1.72,1.12,3.55; cy=.10; ta=b-t; zp=H; fa=lambda z:b-ta*z/H; C0=(0,cy); y=lambda z:cy-fa(z); xd=-.62; zd=.44
    # le corps de pierre, sa porte, sa meurtrière
    Zr=[0,.44,.80,1.14,1.46,1.80,2.14,2.46,2.78,3.10,3.34,H]; Tr=[(0,xd-.27,xd+.27,zd,1.44),(1,-.14,.12,2.14,2.78),(3,-.14,.12,2.14,2.78),(0,.42,.62,2.46,2.76)]
    O+=coeur(b,b,0,H-.03,ta,.29,C0)+blocs_o(assises_o(b,b,0,H,ta,11,.42,.34,g,Tr,None,C0,zr=Zr),g+1,.040,mousse=lambda c:.36+.45*max(0,1-c[2]/1.3)+.22*(c[0]>.4)*(c[1]<0))+[boite('noird',xd-.26,xd+.26,y(zd)+.20,y(zd)+.7,zd,1.44,X.noir,0),boite('noirm',.6,fa(2.4)-.18,cy-.13,cy+.11,2.14,2.78,X.noir,0)]
    O+=blocs_o([pv(xd-.42,xd+.42,y(1.5)-.075,y(1.5)+.28,1.43,1.66)],g+2,.035,DALLE,mousse=.5); B,C=marches_o(1.12,4,zd,.235,g+4,.5); O+=ici(blocs_o(B,g+5,.018,PIERRE*.72,mousse=.34,joint=.008,use=.008)+blocs_o(C,g+6,.018,DALLE*1.1,.08,mousse=.22,joint=.008,use=.010),(xd,y(0)+.06,0)); O+=blocs_o([pv(xd+s*.72-.17,xd+s*.72+.17,y(0)-.62,y(0)+.05,0,.42) for s in(-1,1)],g+7,.05,mousse=.36)
    # la plate-forme et son toit
    w=1.36; hp=2.72; q_=1.66; O+=ici(plateforme(zp,w,hp,g),(*C0,0))+sabliere(w,w,zp+hp-.02,C0,.075,.14); zt=zp+hp-.06; hr=1.24; O+=toit_maison(q_,q_,zt,hr,.03,C0,3,g+30,vert=.08,noeuds=0,recouvre=1.22); zf=zt+hr+.14
    O+=perche((-.42,cy-.10,zf-.02),(.42,cy+.10,zf+.10),.070,X.boisb_)+perche((-.10,cy+.36,zf+.02),(.10,cy-.40,zf+.14),.066,X.boisb_)+perche((0,cy,zf-.4),(0,cy,zf+.32),.070,X.boisb_)+croise((0,cy,zf+.08),(1,0,0),(0,1,0),.085,.024)+tours((0,cy,zf+.02),(0,0,1),.10,.16,.024)
    for sx in(-1,1):
        for sy in(-1,1): e=ar(sx*q_,sy*q_,0); O+=perche(tuple(ar(0,cy,zt+hr+.13)+e*.03),tuple(ar(0,cy,zt+hr*.52+.15)+e*.50),.050,X.boisb_)+tours(tuple(ar(0,cy,zt+hr*.60+.15)+e*.42),(sx,sy,-.7),.055,.10,.018)
    # la conque et ses plumes, la longue bannière
    O+=ici(conque((0,0,0),.86,.36,-.22),(.14,cy-w-.42,zp+1.00))+gerbe_plumes((.14,cy-w-.22,zp+1.18),0,1.30,9,80,.05)+ici(penche(tenture_o(.86,2.02,barre=False,g=g+3,frange=.24,r=.07,vent=.02),(0,0,0),'X',-math.atan2(ta,H)*.86),(.26,cy-w-.03,zp+.50))
    O+=au_dos(g+40,lambda:ici(penche(tenture_o(.80,1.9,barre=False,g=g+4,frange=.22,r=.07,vent=.02),(0,0,0),'X',-math.atan2(ta,H)*.86),(0,cy+w+.03,zp+.50),pi))+ici(penche(tenture_o(.62,1.25,barre=False,g=g+5,frange=.18,r=.07,vent=.02),(0,0,0),'X',-math.atan2(ta,H)*.86),(w+.03,cy-.62,zp+.55),G)
    # les lianes, les braseros sur leurs piliers, les fanions
    O+=lierre_o([((fa(z)-.04,cy-fa(z)+.04,z),(.7,-.7,0),l,.50) for z,l in((3.52,.9),(2.85,1.0),(2.1,.95),(1.4,.9),(.8,.6))]+[((-fa(1.6)+.1,y(1.6),1.6),(0,-1,0),1.1,.35),((-fa(.8)+.12,y(.8),.8),(0,-1,0),.6,.45),((fa(1.2),cy+.9,1.2),(1,0,0),.8,.5),((.75,y(1.1),1.05),(0,-1,0),.6,.4)],g+8,1.25,1.1)
    if not avec_sol: return O
    O+=brasero_o((2.32,cy-1.46,0),1.10,1.12,.42,g+9,talus=.10)+brasero_o((-2.05,y(0)-.12,0),1.05,.86,.38,g+11,talus=.08)+fanion_o((2.42,cy-.86,0),2.75,G*.15,1,g+12)+fanion_o((-2.42,cy-1.00,0),2.45,.0,1,g+13)
    O+=massif((1.42,y(0)-.62,0),.86,g+1,2)+massif((2.45,cy+.35,0),.95,g+2,1)+massif((-1.38,y(0)-.62,0),.60,g+3,1)+massif((-2.45,cy+.2,0),.62,g+4,1)+massif((.62,y(0)-.86,0),.42,g+5,0)+au_dos(g+41,lambda:massif((-1.2,cy+2.1,0),.8,g+6,1)+massif((1.5,cy+2.15,0),.9,g+7,1))
    O+=rochers_o([(.72,y(0)-.38,.40),(1.62,y(0)-1.02,.22),(2.62,cy-2.05,.18),(2.82,cy+1.0,.32),(-2.56,cy-2.02,.20),(-2.7,cy+.9,.26),(-1.55,y(0)-1.0,.16),(1.0,y(0)-1.16,.12)],g)+mousse_bord(couronne_o(b+.02,b+.02,0,C0),g+1,.12,.85,(1.,2.2))
    return O+sol_o((3.05,3.00),g,.86,lambda x,q:abs(x-xd)<.55 and q<y(0)-.8,40,30)
# ============ LA FORGE D'OBSIDIENNE
def obsidienne(p,s=(.62,.50,.56),g=1,n=30):
    """un gros bloc d'obsidienne : de grandes cassures nettes, des vagues de verre dans les creux"""
    q=R_(g); bm=bmesh.new(); 
    for _ in range(n): v=q.normal(size=3); v/=np.linalg.norm(v); v*=q.uniform(.84,1.); bm.verts.new((v[0]*s[0],v[1]*s[1],max(v[2],-.55)*s[2]))
    r=bmesh.ops.convex_hull(bm,input=bm.verts[:]); bmesh.ops.delete(bm,geom=[e for e in r['geom_interior'] if isinstance(e,bmesh.types.BMVert)],context='VERTS'); bmesh.ops.dissolve_limit(bm,angle_limit=.11,verts=bm.verts[:],edges=bm.edges[:]); bmesh.ops.split_edges(bm,edges=bm.edges[:]); me=bpy.data.meshes.new('obs'); bm.to_mesh(me); bm.free(); me.materials.append(X.obs); o=bpy.data.objects.new('obs',me); bpy.context.collection.objects.link(o); z=min(v.co.z for v in me.vertices); return ici([o],(p[0],p[1],p[2]-z-.02))
def table_o(p,l,d,h,a=0.,g=1,ep=.17):
    """une table de pierre : la dalle épaisse, deux jambages"""
    return ici(blocs_o([pv(-l/2,l/2,-d/2,d/2,h-ep,h)],g,.045,DALLE,mousse=.38,use=.05)+blocs_o([pv(s*l*.33-.13,s*l*.33+.13,-d*.36,d*.36,0,h-ep+.02) for s in(-1,1)],g+1,.04,mousse=.55),p,a)
def four_o(p,g=1,haut=2.3):
    """le four : un âtre de grosses pierres, la voûte rougie, la souche qui monte sous le toit"""
    O=[]; w,d,h0=1.18,.86,.62; O+=coeur(w,d,0,h0,0,.12)+blocs_o(assises_o(w,d,0,h0-.16,.03,2,.46,.30,g),g,.04,PIERRE*.92,mousse=.42)+blocs_o(dalles_o(-w-.05,w+.05,-d-.06,d,h0,.17,.52,g+1),g+1,.035,DALLE*.96,mousse=.3); a=.46; hb=1.32; yf=-.42; W=.96
    tr=[(0,-a-.17,a+.17,h0,h0+.95)]; O+=[boite('fond',-W+.12,W-.12,yf+.72,d-.08,h0,h0+hb,X.joint,0)]+blocs_o(assises_o(W,.66,h0,h0+hb,.30,4,.42,.34,g+2,tr,centre=(0,.24)),g+3,.05,PIERRE*.80,mousse=.30); K=9
    r0,r1=a,a+.24; zc=h0+.30; P=lambda r,q:(r*cos(q),zc+r*sin(q)); V_=[]
    for i in range(K): q0,q1=pi*i/K,pi*(i+1)/K; (x0,z0),(x1,z1),(x2,z2),(x3,z3)=P(r0,q1),P(r0,q0),P(r1,q1),P(r1,q0); V_.append([(x0,yf-.10,z0),(x1,yf-.10,z1),(x1,yf+.34,z1),(x0,yf+.34,z0),(x2,yf-.10,z2),(x3,yf-.10,z3),(x3,yf+.34,z3),(x2,yf+.34,z2)])
    V_+=[pv(*sorted((s*r0,s*r1)),yf-.10,yf+.34,h0,zc) for s in(-1,1)]; O+=blocs_o(V_,g+4,.03,PIERRE*.95,mousse=.15)
    vs=[];fs=[]; m=12      # l'intérieur de la voûte, rougi
    for y in(yf+.05,yf+.72): vs+=[(r0*1.02*cos(pi*i/m),y,zc+r0*1.02*sin(pi*i/m)) for i in range(m+1)]+[(-r0,y,h0),(r0,y,h0)]
    k=m+3; fs=[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]+[tuple(range(k,2*k))]; O.append(objet('voute',vs,fs,X.braise_o,False))
    O+=[rond('cendre',(0,yf+.18,h0),[(.44,0),(.36,.05),(.001,.09)],X.noir,16)]+braises((0,yf+.14,h0+.07),.34,26,.065)+flammes((-.05,yf+.22,h0+.05),.27,.60,11)+feu_lueur((0,yf-.12,h0+.42),60,.20,(1.,.40,.08)); z=h0+hb; c=(0,.24)
    O+=blocs_o(assises_o(.60,.42,z-.02,z+haut-1.94,.05,max(1,round((haut-1.94)/.30)),.40,.26,g+6,centre=c)+dalles_o(-.68,.68,-.24,.72,z+.02,.12,.5,g+7),g+7,.045,PIERRE*.78,mousse=.35)+coeur(.60,.42,z-.05,z+haut-1.96,.05,.12,c); return ici(O,p)
def rive_palmes(a,b,dehors,g=1,k=46,vert=.08):
    """la frange de palmes au bord d'un pignon, de l'égout a au faîte b"""
    a,b=ar(*a),ar(*b); R=R_(g); s=nz_(b-a); d=ar(*dehors); t=(np.arange(k)+R.uniform(0,1,k))/k; P=a+(b-a)*t[:,None]+ar(0,0,1)*R.uniform(.02,.09,k)[:,None]-d*R.uniform(.02,.16,k)[:,None]; D=d*R.uniform(.55,1.,k)[:,None]-s*R.uniform(.55,1.1,k)[:,None]-ar(0,0,1)*R.uniform(.10,.45,k)[:,None]; n=nz_(np.cross(s,d)); n=n if n[2]>0 else -n; return lames('rive',P,D,n+d*.4,R.uniform(.38,.62,k),R.uniform(.022,.036,k),teintes_p(P,R,vert,g),R.uniform(.15,.4,k),R.normal(0,.08,k),pied=.45,bout=1.25)
def halle_toit(hx,y0,y1,z,H,g=1,rangs=4,vert=.09,pannes=(.52,),noeuds=4,bois=None):
    """un toit à deux pans, le faîte le long de Y, le pignon vers nous : palmes dessus et dessous, rives en frange, perches liées par-dessus"""
    F0,F1=(0,y0,z+H),(0,y1,z+H); O=versant((hx,y0,z),(hx,y1,z),F1,F0,rangs,g,vert=vert,dessous=True)+versant((-hx,y1,z),(-hx,y0,z),F0,F1,rangs,g+1,vert=vert,dessous=True); O+=[q for s in(-1,1) for q in rive_palmes((s*hx,y0,z),F0,(0,-1,0),g+3+s)+rive_palmes((s*hx,y1,z),F1,(0,1,0),g+7+s)]
    O+=faitage(F0,F1,g+9,noeuds,.090,.42,bois or X.bamb if False else bois,.12); n=nz_(ar(H,0,hx))
    for t in pannes:
        for s in(-1,1): e=ar(s*hx*(1-t),0,z+H*t)+ar(s*n[0],0,n[2])*.20; a,b=e+ar(0,y0-.22,0),e+ar(0,y1+.22,0); O+=perche(tuple(a),tuple(b),.066,X.boisb_)+[q for i in range(3) for q in noeud_o(tuple(a+(b-a)*(.10+.40*i)),(0,1,0),.062,g+i+20*t+s,(s*n[2],0,-n[0]),.021)]
    return O
def guirlande(a,b,fleche,l=.42,g=1,mat=None):
    """une draperie du camp, pendue entre deux points : ses filets d'or, ses plis"""
    a,b=ar(*a),ar(*b); L_=float(np.linalg.norm(b-a)); d=nz_(b-a); w=nz_(np.cross(d,ar(0,0,1))); f=lambda u,v:a+(b-a)*u-ar(0,0,1)*(fleche*4*u*(1-u)*(1+.25*v)+v*l*(.42+.58*sin(pi*min(1,max(0,u)))**.6))+w*(.05*sin(v*9+u*3)*(.3+sin(pi*u))+.05*v); return [EJ.grille('drape',f,*((14,4) if LEGER else (40,12)),mat or X.draperie,lambda u,v:(u*L_/(l*4.6),1-v),ep=.014)]+frange_o([f(i/50,1) for i in range(51)],.075,g,pas=.022)
def forge_(g=330):
    graine(g); random.seed(g); O=[]; H=.32; hx,hy=3.72,2.86; cy=.30; c=(0,cy); y0,y1=cy-hy,cy+hy
    O+=socle_o(hx,hy,H,c,1,.52,g,.03,.62,None,.62); px=2.95; py0,py1=y0+1.22,y1-.50; ym=(py0+py1)/2+.1; ze=H+2.92; ht=1.80
    # le mur bas du flanc, le pilier d'angle
    O+=coeur(.36,1.15,H-.1,H+.62,0,.09,(hx-.34,cy-.30))+blocs_o(assises_o(.38,1.20,H-.02,H+.52,.03,2,.44,.30,g+3,centre=(hx-.34,cy-.30)),g+3,.045,mousse=.72)+blocs_o(dalles_o(hx-.76,hx+.08,cy-1.54,cy+.92,H+.66,.15,.55,g+4),g+4,.04,DALLE,mousse=.62)
    # la charpente : deux rangs de trois poteaux, les sablières, les arbalétriers, le poinçon pendu
    for s in(-1,1):
        for i,y in enumerate((py0,ym,py1)): O+=bambou((s*px,y,H-.02),(s*px,y,ze-.02),.112 if i==0 else .095,.60)+tours((s*px,y,ze-.42),(0,0,1),.115,.26,.023,g=i)+tours((s*px,y,H+.42 if i==0 else H+.9),(0,0,1),.115,.10,.021,g=i+3)+croise((s*px,y,ze-.02),(0,1,0),(0,0,1),.105,.022,2)
        O+=perche((s*px,py0-.62,ze+.04),(s*px,py1+.55,ze+.04),.115,X.boisb_)+[q for y in(py0+.62,) for q in perche((s*px,y+.06,ze-.10),(s*px,py0+.02,ze-.92),.045,X.boisb_)]
    pe=lambda x:ze+.10+ht*(1-abs(x)/(px+.0)); 
    for i,y in enumerate((py0-.10,ym,py1+.05)):
        for s in(-1,1): O+=bambou((s*(px+.42),y,pe(px+.42)-.02),(s*-.10,y,pe(0)-.05),.088 if i==0 else .07,.60)
        O+=croise((0,y,pe(0)-.10),(1,0,.6),(-1,0,.6),.10,.024,3); 
        if i: O+=bambou((-px-.18,y,ze+.12),(px+.18,y,ze+.12),.085,.60)
    for s in(-1,1): O+=perche((s*(px-.05),py0-.06,ze-.95),(s*(px-.92),py0-.08,pe(px-.92)-.05),.048,X.boisb_)
    yk=py0-.16; O+=bambou((0,yk,pe(0)-1.40),(0,yk,pe(0)+.05),.105,.50)+tours((0,yk,pe(0)-.32),(0,0,1),.11,.20,.024)+tours((0,yk,pe(0)-.86),(0,0,1),.11,.18,.024)
    for t in(.30,.66): 
        for s in(-1,1): O+=perche((s*px*(1-t),py0-.42,pe(px*(1-t))+.07),(s*px*(1-t),py1+.4,pe(px*(1-t))+.07),.05,X.boisb_)
    O+=halle_toit(px+.66,py0-.40,py1+.46,ze-.20,ht+.55,g+50,5,.06)
    # les draperies du pignon, les bannières des poteaux
    for s in(-1,1): O+=guirlande((s*.08,yk-.06,pe(0)-.80),(s*(px-.70),py0-.20,pe(px-.70)-.06),.22,.42,g+5+s)
    for s in(-1,1): xb=s*(px+.06); yb=py0-.18; O+=perche((xb-.50,yb,H+2.10),(xb+.50,yb,H+2.10),.036,X.boisc2)+croise((xb,yb+.02,H+2.10),(1,0,0),(0,0,1),.07,.018,2)+ici(tenture_o(.84,1.66,.16,False,g+8+s,.03,.19,r=.036),(xb,yb,H+2.14))
    O+=ici(tenture_o(.80,1.50,.16,True,g+11,.03,.17,r=.036),(px+.14,ym+.1,H+2.12),G)+ici(tenture_o(.80,1.50,.16,True,g+12,.03,.17,r=.036),(-px-.14,ym+.1,H+2.12),-G)+au_dos(g+60,lambda:ici(tenture_o(.80,1.50,.16,True,g+13,.03,.17,r=.036),(1.6,py1+.16,H+2.12),pi))
    # le four, l'établi, l'étagère
    O+=four_o((-.20,cy+1.02,H),g+20,3.35)+ici(etagere_o(g+21),(-2.0,cy+1.95,H),.12)+ici(etabli_o(g+22),(px-.42,cy+.95,H),G)
    # le bloc d'obsidienne sur ses pierres, la table et ses lames, le banc, la corbeille
    xo,yo=1.86,y0+.84; O+=blocs_o([pv(xo-.78,xo-.02,yo-.56,yo+.02,H,H+.62),pv(xo-.02,xo+.76,yo-.56,yo+.08,H,H+.60),pv(xo-.78,xo+.10,yo+.02,yo+.62,H,H+.61),pv(xo+.10,xo+.76,yo+.08,yo+.62,H,H+.62)],g+23,.05,mousse=.60)+obsidienne((xo+.06,yo+.06,H+.60),(.76,.56,.68),g+4,30)+eclats([(xo-.52,yo-.34,H+.65),(xo+.50,yo-.36,H+.65),(xo-.60,yo+.1,H+.66),(xo+.62,yo+.3,H+.66)],.10,g)
    xt,yt=-.45,y0+1.05; O+=table_o((xt,yt,H),2.05,1.10,.78,.06,g+24)+ici(natte_o(1.36,.78,g+25),(xt,yt,H+.785),.06)+[q for i in range(4) for q in ici(lame_obs((0,0,0),.60,.092,.045,g=g+i),(xt-.45+.30*i,yt+.02*(-1)**i,H+.83),.24+.06*i+.06)]+eclats([(xt+.86,yt-.3,H+.81),(xt+.84,yt+.22,H+.81),(xt-.88,yt+.28,H+.81)],.055,g+5)
    O+=table_o((-2.12,cy+.30,H),1.35,.72,.66,.10,g+26,.15)+ici([roc((0,0,.10),(.30,.13,.10),g+27,X.stuc,0.,.5)]+ici(lame_obs((0,0,0),.40,.075,.04,g=g+9),(.44,.05,.04),.5)+eclats([(-.45,.1,.04),(-.52,-.12,.04),(.52,-.18,.04)],.075,g+6),(-2.12,cy+.30,H+.66),.10)+panier_o((-2.30,y0+.72,H),.34,.36,'obs',g+28)+eclats([(xt-.35+.62*u,y0+.42+.26*v,H+.03+.05*(1-abs(2*u-1))) for u,v in R_(g).uniform(0,1,(15,2))],.095,g+7)
    # la perche aux lames, sur le côté ouvert
    zr=H+1.78; xr=-px+.02; O+=bambou((xr,py0+.55,zr),(xr,ym+.35,zr),.060,.5)+perche((xr,py0+.60,H+.36),(xr,ym+.30,H+.36),.06,X.boisb_)
    for i,y in enumerate(np.linspace(py0+.85,ym-.10,5)): l=(.62,.92,.72,.98,.80)[i]; O+=tours((xr,y,zr),(0,1,0),.062,.05,.014)+[tube('fil',[(xr,y,zr-.05),(xr,y,zr-.22)],.012,X.corde,res=1)]+ici(penche(lame_obs((0,0,0),l,.115,.05,g=g+30+i),(0,0,0),'X',G),(xr,y,zr-.20-l/2),pi/2+.35)
    # les braseros des deux coins, la verdure
    O+=brasero_o((hx-.02,y0+.02,0),1.15,1.02,.46,g+31)+brasero_o((-hx+.02,y0+.05,0),1.15,.86,.44,g+33)+massif((hx+.30,cy+1.15,0),1.05,g+1,2)+massif((hx+.32,cy-1.35,0),.62,g+2,0)+massif((2.70,y0-.26,0),.60,g+3,1)+massif((-2.65,y0+.42,H),.50,g+4,1)+massif((-.9,y0-.16,0),.36,g+5,0)+massif((.85,y0+1.1,H),.30,g+6,0)+massif((-hx-.3,cy+.9,0),.75,g+7,1)+au_dos(g+61,lambda:massif((2.,y1+.3,0),1.0,g+8,1)+massif((-1.5,y1+.3,0),.9,g+9,1))
    O+=rochers_o([(3.05,y0-.46,.26),(hx+.42,cy-.45,.22),(1.55,y0-.30,.12),(-3.15,y0-.36,.15),(hx+.35,cy+2.1,.26),(-.2,y0-.28,.10)],g)+mousse_bord(couronne_o(hx+.03,hy+.03,0,c),g+1,.12,.85,(.9,2.))+mousse_bord(couronne_o(hx-.05,hy-.05,H-.01,c),g+2,.15,.5,(.6,1.2))+lierre_o([((hx+.05,cy+.2,H+.6),(1,0,0),.7,.5),((hx+.05,cy-.9,H+.6),(1,0,0),.6,.4),((hx-.1,y0-.40,.95),(0,-1,0),.5,.3)],g+3)
    from ocelans_bat2 import banniere_o; O+=banniere_o((3.78,cy+hy-.10,0),3.75,.74,1.9,-19*pi/180,g+16)+au_dos(g+62,lambda:banniere_o((-2.9,cy+hy+.28,0),2.65,.70,1.6,pi,g+17,False))
    return O+sol_o((4.25,3.88),g,.87,lambda x,y:False,50,34)
def natte_o(l,d,g=1):
    f=lambda u,v:A3((u-.5)*l*(1+.02*sin(v*7)),(v-.5)*d,.010+.006*sin(u*9+v*5)); O=[EJ.grille('natte',f,20,12,X.natte,lambda u,v:(u*l/1.3,v*d/1.3),ep=.018)]
    for s in(-1,1): O+=[EJ.grille('galon',lambda u,v:A3(s*l*(.5-.09*v),(u-.5)*d*(1 if s>0 else -1),.026+.006*sin(u*9)),12,3,X.tapis_,lambda u,v:(v*.35,u),ep=.012)]
    for s in(-1,1): O+=frange_o([tuple(f(u,.5+.5*s)) for u in np.linspace(0,1,12)],.06,g,dehors=(0,s*1.4,.9))
    return O
def etagere_o(g=1):
    """une étagère de rondins : trois tablettes, des corbeilles d'éclats"""
    O=[]; w,d=.92,.30
    for x in(-w,w):
        for y in(-d,d): O+=perche((x,y,0),(x,y,1.42),.055,X.boisb_)
    for z in(.42,1.02): O+=madriers('tabl',[((-w-.12,y,z),(w+.12,y,z),.17,.05) for y in(-.20,0,.20)],X.boisb_,.012)+[q for x in(-w,w) for q in tours((x,-d,z),(0,0,1),.062,.10,.018)]
    return O+panier_o((-.45,-.02,1.05),.27,.22,'obs',g)+panier_o((.42,-.02,1.05),.27,.22,'obs',g+1)+panier_o((-.2,-.02,.45),.28,.26,'obs',g+2)+jarre_o((.55,0,.45),.18,.40,0)
def etabli_o(g=1):
    """l'établi de bois : les maillets, les bois de cerf, une pierre à moudre"""
    O=table_b_(1.9,.62,.84); return O+[en_pierre(roc((-.55,0,.94),(.24,.18,.12),g,X.roche))]+[tube('manche',[(.05,-.16,.90),(.50,.10,.92)],.026,X.boisc2,res=2),tube('tete',[(.42,.18,.94),(.58,.02,.94)],.075,X.roche,res=3)]+eclats([(-.12,.12,.90),(.72,-.12,.90),(.78,.10,.90),(-.8,-.18,.90)],.07,g)+jarre_o((.78,.12,.87),.13,.30,0)
def table_b_(l,d,h): return madriers('table',[((-l/2,y,h),(l/2,y,h),d/3-.012,.07) for y in(-d/3,0,d/3)],X.boisb_,.014)+[q for x in(-1,1) for y in(-1,1) for q in perche((x*(l/2-.12),y*(d/2-.08),0),(x*(l/2-.14),y*(d/2-.10),h-.03),.05,X.boisb_)]+[q for y in(-1,1) for q in perche((-l/2+.1,y*(d/2-.09),h*.40),(l/2-.1,y*(d/2-.09),h*.40),.036,X.boisb_)]
def forge(): return ici(forge_(),(0,0,0),19*pi/180)
# ============ LE CENTRE-VILLE : LA PYRAMIDE AU TEMPLE ROUGE
def merlons(hx,hy,z,centre=(0,0),g=1,n=4,m=4,s=1.):
    """la couronne de créneaux : de grosses pierres effilées, une sur deux plus haute"""
    R=R_(g); L_=[]
    for k,(l,h,c) in enumerate(((hx,hy,n),(hy,hx,m),(hx,hy,n),(hy,hx,m))):
        for i in range(c+1 if k%2==0 else c-1):
            q=(i/c if k%2==0 else (i+1)/c); gros=(q in(0.,1.)) or (i%2==0); u=(q*2-1)*(l-.14*s); a=(.205 if gros else .135)*s*R.uniform(.92,1.1); hh=(.64 if gros else .45)*s*R.uniform(.92,1.08); d=.15*s; P=[(u-a,-h,z),(u+a,-h,z),(u+a,-h+2*d,z),(u-a,-h+2*d,z),(u-a*.80,-h+.03,z+hh),(u+a*.80,-h+.03,z+hh),(u+a*.80,-h+2*d-.03,z+hh),(u-a*.80,-h+2*d-.03,z+hh)]; L_+=tourne_([P],k*G,(*centre,0))
    return blocs_o(L_,g,.045,DALLE,mousse=.45)
def temple_rouge(tx,ty,z,h,centre=(0,0),g=1,porte=(.62,1.02),hf=.56,cote=True,creneaux=True):
    """le temple peint : murs rouges écaillés, porte à linteau de pierre, corniche, attique penché à clés claires, créneaux"""
    cx,cy=centre; y0=cy-ty; pl,ph=porte; O=coeur(tx,ty,z,z+h+hf+.2,.05,.20,centre); Tr=[(0,-pl/2-.12,pl/2+.12,z,z+ph+.02)]; Zr=[z,z+ph*.36,z+ph*.70,z+ph,z+h] if h-ph>.10 else None
    O+=blocs_o(assises_o(tx,ty,z,z+h,.05,4,.52,.28,g,Tr,None,centre,zr=Zr),g+1,.030,ROUGE_P,.16,mousse=.10,peint=.97,joint=.007)+blocs_o([pv(cx+s*(pl/2+.09)-.10,cx+s*(pl/2+.09)+.10,y0-.10,y0+.24,z,z+ph) for s in(-1,1)]+[pv(cx-pl/2-.36,cx+pl/2+.36,y0-.14,y0+.24,z+ph,z+ph+.19)],g+2,.030,DALLE*1.18,mousse=.22)+[boite('noirt',cx-pl/2,cx+pl/2,y0+.16,y0+.30,z,z+ph,X.noir,0)]+madriers('huis',[((cx+s*pl*.36,y0+.14,z),(cx+s*pl*.36,y0+.14,z+ph),pl*.24,.05,(0,1,0)) for s in(1,)],X.sombre_)
    z1=z+h; O+=blocs_o(assises_o(tx+.10,ty+.10,z1,z1+.17,0,1,.52,.34,g+3,centre=centre),g+3,.032,DALLE*1.08,mousse=.42); z2=z1+.17; zf=z2+hf; O+=blocs_o(assises_o(tx+.05,ty+.05,z2,zf,.17,1,.95,.30,g+4,centre=centre),g+4,.026,ROUGE_P,.12,mousse=.12,peint=.98,joint=.006); an=math.atan2(.17,hf)
    for k,(l,q) in enumerate(((tx,ty),(ty,tx),(tx,ty),(ty,tx))): O+=ici(ici(penche(grecque_o(2*l-.44,hf*.62,4 if l>1.2 else 3,.055,X.stuc),(0,0,0),'X',-an),(0,-(q+.05-.17*.19-.010),z2+hf*.17)),(cx,cy,0),k*G)
    O+=blocs_o(assises_o(tx+.03,ty+.03,zf,zf+.17,0,1,.56,.34,g+5,centre=centre)+dalles_o(cx-tx+.2,cx+tx-.2,cy-ty+.2,cy+ty-.2,zf+.14,.1,.5,g+6),g+6,.034,DALLE*1.08,mousse=.50)+(merlons(tx-.02,ty-.02,zf+.16,centre,g+7,4,4) if creneaux else [])
    for k in(range(4) if cote else ()):      # les pilastres d'angle sous la corniche
        l,q=((tx,ty),(ty,tx))[k%2]; O+=ici(blocs_o([pv(s*(l-.26)-.17,s*(l-.26)+.17,-q-.055,-q+.1,z1-.20,z1+.01) for s in(-1,1)],g+8+k,.022,DALLE,mousse=.25),(cx,cy,0),k*G)
    return O
def serpent_o(p,a=0.,s=1.5,socle=.42,g=1):
    """la tête de serpent au pied de la rampe, sur son bloc"""
    t=pierre_('serpent',.0110); eclaircit(t,(1.02,.98,.94)); O=ici([t],(0,0,socle+.33*s),0,s); return ici(O+blocs_o([pv(-.36*s,.36*s,-.62*s,.06*s,0,socle),pv(-.36*s,.0,.06*s,.50*s,0,socle),pv(0,.36*s,.06*s,.50*s,0,socle)],g,.045,DALLE*.95,mousse=.60),p,a)
def eclaircit(o,f):
    c=o.data.color_attributes['robe'].data; v=np.empty(len(c)*4,'f4'); c.foreach_get('color',v); v=v.reshape(-1,4); v[:,:3]*=np.asarray(f,'f4'); c.foreach_set('color',np.clip(v,0,1).ravel()); return o
def degre(hx,hy,z0,h,centre,g,talus=.17,cap=.20,saute=None,rangs=2,lb=.88,mousse=.46,suivant=None,peint=0.):
    """un degré de la pyramide : le mur en talus, la grosse dalle de rive qui déborde, la terrasse"""
    cx,cy=centre; O=coeur(hx,hy,z0-.05,z0+h-.03,talus,.16,centre)+blocs_o(assises_o(hx,hy,z0,z0+h-cap,talus,rangs,lb,.34,g,saute=saute,centre=centre),g,.045,PIERRE*.86,.13,mousse=lambda c:mousse+.18*perlin.noise(V(c)*.9),peint=peint); a,b=hx-talus+.07,hy-talus+.07; O+=blocs_o(assises_o(a,b,z0+h-cap,z0+h,.03,1,.74,.50,g+1,saute=saute,centre=centre),g+1,.040,DALLE*1.10,.12,mousse=mousse*.80,peint=peint)
    nx,ny=suivant or (0,0); O+=blocs_o(dalles_o(cx-a+.46,cx+a-.46,cy-b+.46,cy+b-.46,z0+h-.015,.10,.60,g+2,lambda q:abs(q[0]-cx)<nx-.45 and abs(q[1]-cy)<ny-.45),g+2,.030,DALLE*.9,mousse=mousse*.8); return O
def centre_ville(g=300):
    graine(g); random.seed(g); O=[]; cy=.62; c=(0,cy); h=.80; n=5; hx=[4.12-.53*i for i in range(n)]; hy=[3.98-.53*i for i in range(n)]; z=.10; L_=.0
    sw,sr=1.90,.42; fx,fr=1.02,.32; yf=cy+.86; xs=.0      # l'escalier de façade, celui du flanc
    O+=blocs_o(assises_o(hx[0]+.16,hy[0]+.16,0,z+.02,0,1,.7,.5,g+90,centre=c),g+90,.04,mousse=.8)
    for i in range(n):
        def saute(q,i=i): return (abs(q[0]-xs)<sw/2+sr-.42 and q[1]<cy-1) or (abs(q[1]-yf)<fx/2+fr-.38 and q[0]>1)
        O+=degre(hx[i],hy[i],z+i*h,h,c,g+3*i,saute=saute,suivant=(hx[i+1],hy[i+1]) if i<n-1 else (1.6,1.5))
    zt=z+n*h; tx,ty=1.46,1.30; ct=(0,cy+.10); O+=degre(1.74,1.62,zt,.36,ct,g+20,.05,.14,lambda q:abs(q[0])<sw/2+.1 and q[1]<cy-1,1,.62,.30,(1.2,1.1),peint=lambda q:.62); zz=zt+.36
    ht=1.52; O+=temple_rouge(tx,ty,zz,ht,ct,g+30,(.74,1.24),.60)
    # le grand escalier de façade et ses serpents
    y0=ct[1]-1.62+.05; run=3.42/24; O+=ici(escalier_o(sw,24,zz,run,g+40,sr,.20,.17,mousse=.34,lb=.72,k=10,rang=.40,court=1.15),(xs,y0,0)); yp=y0-24*run
    for s in(-1,1): O+=serpent_o((xs+s*(sw/2+sr/2+.12),yp+.36,0),0.,1.72,.42,g+45+s)
    # l'escalier du flanc
    x0=hx[4]-.17+.02; O+=ici(escalier_o(fx,21,zt,3.0/21,g+50,fr,.18,.15,mousse=.44,lb=.62,k=9,rang=.40),(x0,yf,0),G)
    # les tentures : deux grandes sur les degrés de façade, une sur le flanc, une au dos ; les petites aux coins du temple
    pen=-math.atan2(.53,h); zb=z+4*h-.10; def_=lambda l,H,k:penche(tenture_o(l,H,barre=True,g=g+k,frange=.26,r=.045,vent=.02,plat=True),(0,0,0),'X',pen*.92)
    yb=cy-hy[3]+.10; O+=ici(def_(.92,2.10,1),(2.02,yb-.10,zb))+ici(def_(.92,2.10,2),(-2.02,yb-.10,zb)); xb=hx[3]-.10; O+=ici(def_(.86,2.0,3),(xb+.10,cy-1.16,zb),G)
    O+=au_dos(g+80,lambda:ici(def_(.92,2.1,4),(-1.3,cy+hy[3]-.0,zb),pi)+ici(def_(.92,2.1,5),(1.3,cy+hy[3]-.0,zb),pi)+ici(def_(.86,2.0,6),(-xb-.10,cy,zb),-G)); zc=zz+ht+.06
    for x,y,a in((tx-.02,ct[1]-ty-.20,0),(-tx+.02,ct[1]-ty-.20,0),(tx+.20,ct[1]-ty+.42,G),(tx+.20,ct[1]+ty-.36,G),(-tx-.20,ct[1],-G)): O+=ici(tenture_o(.58,1.40,.14,True,g+60+int(x*9+y*5),.03,.18,r=.038,bout=.14),(x,y,zc),a)+ici(perche((0,.24,.0),(0,-.06,.02),.030,X.boisc2),(x,y,zc),a)
    # le feu : deux vasques devant la porte, trois piliers au pied
    for s in(-1,1): O+=blocs_o([pv(s*(sw/2+sr*.5)-.26,s*(sw/2+sr*.5)+.26,y0-.26,y0+.22,zt-.02,zz+.02)],g+61+s,.04,DALLE,mousse=.4)+brasero_o((xs+s*(sw/2+sr*.5),y0-.02,zz+.02),.98,0,.3,g+62,14)
    yp0=cy-hy[0]; O+=brasero_o((hx[0]-.25,yp0-.42,0),1.30,1.02,.47,g+64)+brasero_o((-hx[0]+.05,yp0-.40,0),1.25,.98,.44,g+66)+brasero_o((hx[0]+.50,yf+1.24,0),1.2,.98,.42,g+68)
    # la jungle qui reprend : pieds de palmes aux angles des terrasses, fleurs rouges, lianes, mousse
    T=lambda i:z+(i+1)*h; O+=massif((hx[1]-.10,cy+hy[1]-.2,T(0)),.92,g+1,1)+massif((hx[2]-.05,cy+hy[2]-.35,T(1)),.80,g+2,0)+massif((hx[3]+.05,cy+hy[3]-.3,T(2)),.80,g+3,0)+massif((-hx[3]-.05,cy-hy[3]+.3,T(2)),.70,g+4,0)+massif((-hx[4]-.05,cy-hy[4]+.45,T(3)),.72,g+5,0)+massif((-hx[2]-.0,cy-hy[2]+.5,T(1)),.62,g+6,0)+massif((tx+.24,ct[1]+ty+.1,zz-.1),.72,g+7,0)
    O+=massif((2.55,yp0-.42,0),.86,g+8,2)+massif((1.72,yp0-.62,0),.52,g+9,1)+massif((-2.30,yp0-.40,0),.70,g+10,1)+massif((hx[0]+.42,cy-1.85,0),1.02,g+11,2)+massif((hx[0]+.36,cy-.35,0),.62,g+12,1)+massif((hx[0]+.35,cy+3.1,0),.80,g+13,1)+massif((-hx[0]-.3,cy-1.6,0),.80,g+14,1)+au_dos(g+81,lambda:massif((-2.2,cy+hy[0]+.3,0),1.0,g+15,1)+massif((1.4,cy+hy[0]+.3,0),1.1,g+16,1)+massif((-hx[0]-.3,cy+1.4,0),1.0,g+17,1))
    Li=[]; R=R_(g+7)
    for i in range(n):
        zc_=T(i)-.06; a,b=hx[i]-.17+.09,hy[i]-.17+.09
        for q in R.uniform(-.92,.92,7):
            if abs(q*a)>sw/2+sr+.10: Li.append(((q*a,cy-b,zc_),(0,-1,0),R.uniform(.30,.85),R.uniform(.18,.55)))
        for q in R.uniform(-.95,.95,10):
            if abs(cy+q*b-yf)>fx/2+fr+.08: Li.append(((a,cy+q*b,zc_),(1,0,0),R.uniform(.35,1.05),R.uniform(.20,.60)))
        for q in R.uniform(-.9,.9,3): Li+=[((-a,cy+q*b,zc_),(-1,0,0),.6,.4),((q*a,cy+b,zc_),(0,1,0),.6,.4)]
        O+=mousse_bord(couronne_o(a-.10,b-.10,T(i)-.01,c),g+30+i,.15,.55,(.7,1.4))
    ht_=zz+ht+.17+.60+.17; Li+=[((tx-.1,ct[1]-ty-.05,ht_),(0,-1,0),.45,.3),((tx+.07,ct[1]-.4,ht_),(1,0,0),.75,.45),((tx+.07,ct[1]+.6,ht_),(1,0,0),.55,.5),((-tx+.1,ct[1]-ty-.05,ht_-.7),(0,-1,0),.6,.22)]; O+=lierre_o(Li,g+8,1.,1.1)
    O+=mousse_bord(couronne_o(hx[0]+.20,hy[0]+.20,0,c),g+40,.12,.9,(1.1,2.3))+rochers_o([(3.1,yp0-.86,.16),(1.35,yp0-1.05,.13),(hx[0]+.62,cy-1.05,.24),(-3.2,yp0-.78,.17),(-hx[0]-.4,yp0+.4,.22),(hx[0]+.55,cy+2.2,.20)],g)
    O+=blocs_o([pv(x-.28,x+.28,y-.20,y+.20,-.05,.07) for x,y in((2.05,yp0-1.0),(2.75,yp0-1.02),(-2.0,yp0-.95),(-2.75,yp0-.92),(hx[0]+.62,cy+.1),(3.5,yp0-1.0))],g+91,.05,DALLE*.8,mousse=.72); return O+sol_o((5.30,5.10),g,.88,lambda x,y:abs(x)<1.2 and y<yp-.3,64,46)
P2=(12.2,12.6,5.4,8.7); P3=(17.0,15.4,7.2,9.8)
PLANS_OCE={'maison':(avec(maison),*P2),'tour-guet':(avec(tour_guet),13.6,14.8,5.4,11.0),'forge':(avec(forge),*P3),'centre-ville':(avec(centre_ville),17.4,17.0,8.2,10.9)}

if __name__!='__main__':
    import ocelans_bat2, ocelans_port
    PLANS_OCE|=ocelans_bat2.PLANS2|ocelans_port.PLANS_PO
