# ocelans_port.py : le port des Océlans : la halle aux pirogues sous ses palmes, l'autel du feu qui guide les barques, le quai de pierre moussue, les pontons de bois lié.
# Même emprise, même ligne de quai et mêmes pontons que port.py (l'eau est vers -Y).
from ocelans_bat2 import *
import navires_jungle as NJ
def matieres_port_o():
    """les bois des pirogues, les poissons, le filet"""
    matieres_oce()
    if getattr(X,'oce_port',False): return X
    X.oce_port=True; X.coque_=EJ.TN.bois_('coque-o',(.215,.098,.040),.74,.80); X.coquei=EJ.TN.bois_('coque-oi',(.120,.055,.024),.86,.70); X.planche_o=EJ.TN.bois_('planche-o',(.260,.140,.066),.80,.60); X.filet=m_uni('filet_o',(.330,.255,.130),.95,0,.4,18); X.algue_o=m_uni('algue_o',(.060,.085,.022),.9,0,.5,14)
    for m in(X.filet,X.algue_o): veille(m)
    return X
def poissons_o(P,D,l=.34,g=1):
    """des poissons entiers : le dos sombre, le ventre d'argent, la queue fourchue"""
    R=R_(g); n=len(P); D=np.array(D,float); N=np.cross(D,R.normal(0,1,(n,3))); C=ar(.33,.35,.33)*R.uniform(.65,1.25,(n,1))+R.uniform(0,.06,(n,1))*ar(1,.5,.1); f=lambda t:np.interp(t,[0,.10,.32,.62,.80,.86,1.],[.10,.62,1.,.62,.20,.26,.85]); L_=l*R.uniform(.8,1.2,n); M_=np.cross(D,N)
    return lames('poisson',P,D,N,L_,L_*.15,C,.05,0.,mat=X.feuille,n=8,profil=f)+lames('poisson',P,D,M_,L_,L_*.085,C*.7,.05,0.,mat=X.feuille,n=8,profil=f)
def pilot_o(x,y,h,r=.11,g=1,coiffe=False):
    """un pieu de bois battu dans la vase, sa ligne d'algues, ses tours de corde"""
    O=perche((x,y,-.02),(x+.01,y,h),r,X.brun,.08)+[rond('algue',(x,y,-.01),[(r*1.16,0),(r*1.15,.10),(r*1.06,.20)],X.algue_o,12)]+tours((x,y,h-.16),(0,0,1),r*1.03,.12,.020)
    return O+([rond('capuche',(x,y,h-.03),[(r*1.25,0),(r*1.30,.05),(r*.9,.12),(.001,.20)],X.osier,14)] if coiffe else [])
def jetee_o(x0,x1,y0,y1,z,g=0,cote=0):
    """un ponton de planches inégales, liées sur deux longues perches ; cote : le bord qui porte une main courante"""
    q=R_(5300+g); n=max(2,round((y0-y1)/.235)); p=(y0-y1)/n; O=madriers('pla',[((x0-q.uniform(.02,.12),y1+(i+.5)*p,z+q.uniform(-.010,.010)),(x1+q.uniform(.02,.12),y1+(i+.5)*p,z+q.uniform(-.010,.010)),p-.016,.06) for i in range(n)],X.boisb_,.014,.008)+[k for x in(x0+.14,x1-.14) for k in perche((x,y1-.08,z-.11),(x,y0,z-.11),.080,X.brun)]
    m=max(1,round((y0-y1)/1.10))
    for i in range(m+1):
        y=y1+.10+(y0-y1-.22)*i/m
        for s,x in((-1,x0-.08),(1,x1+.08)): h=z+(.60 if cote==s else (.40 if i%2==0 else .07)); O+=pilot_o(x,y,h,.105,g+i,cote==s or i%2==0)
    if cote: x=x1+.08 if cote>0 else x0-.08; O+=bambou((x,y1-.06,z+.46),(x,y0-.06,z+.46),.045,.5)+[tube('main',[(x,y1+.10+(y0-y1-.22)*(i+u)/m,z+.30-.10*sin(pi*u)) for i in range(m) for u in np.linspace(0,1,7)[:-1]]+[(x,y0-.12,z+.30)],.024,X.corde,res=2)]
    return O
def pirogue_o(L_=2.9,B=.80,g=1,frise=True,av=.30,ar_=.26,charge=()):
    """une pirogue taillée dans un seul tronc, sa bande peinte, ses bancs liés"""
    pl=X.planche; X.planche=X.planche_o; c=NJ.Monoxyle(L_,B,.34,.13,av,ar_,.24,3.,4.,5.); O=NJ.creusee(c,.055,.05,(.085,.080),44,g); O+=(NJ.bande_c(c,.66,.94,X.frise,.10,.90,3.) if frise else [])+NJ.lie_lisse(c,(.22,.40,.60,.78),e=.015)
    for t in(.24,.42,.62,.79): O+=NJ.banc(c,t,.27,.15,.04)
    X.planche=pl; return c,O+list(charge)
def pagaie_o(p,d,l=1.35):
    """une pagaie : la hampe, la pale en feuille"""
    a=ar(*p); d=nz_(ar(*d)); return perche(tuple(a),tuple(a+d*l*.72),.024,X.boisb_)+lames('pale',[a+d*l*.66],[d],[nz_(np.cross(d,(.3,.2,1.)))],l*.38,.085,ar(.32,.16,.07),0.,mat=X.lame,n=8,pli=0.,profil=lambda t:np.sin(np.clip(.08+t*.86,0,1)*pi)**.6)
def sechoir_o(p,a=0.,l=1.8,h=1.35,g=1):
    """le séchoir : le filet étendu d'un côté, les poissons pendus de l'autre"""
    O=[k for s in(-1,1) for q in(-1,1) for k in perche((s*l/2,q*.26,0),(s*l/2,-q*.06,h+.16),.040,X.boisb_)]+perche((-l/2-.22,0,h),(l/2+.22,0,h),.040,X.boisb_)+perche((-l/2-.14,-.12,h*.58),(l/2+.14,-.12,h*.58),.032,X.boisb_)+[k for s in(-1,1) for k in tours((s*l/2,0,h-.01),(1,0,.6),.062,.12,.018)]
    f=lambda u,v:(-.02+l*.47*u,.06*sin(u*9)*v+.06,h-.02-h*.76*v-.10*sin(pi*u*2)*v*.5); n,m=11,9; O+=[tube('fi',[f(i/n,j/m),f((i+1)/n,(j+1)/m)] if (i+j)%2 else [f((i+1)/n,j/m),f(i/n,(j+1)/m)],.012,X.filet,res=1) for i in range(n) for j in range(m)]
    P=[(-l*.46+i*l*.088,-.01,h-.05) for i in range(5)]+[(-l*.44+i*l*.105,-.13,h*.58-.05) for i in range(8)]; return ici(O+poissons_o(P,[(0,0,-1)]*len(P),.34,g),p,a)
def panier_poissons(p,r=.28,h=.30,g=1): R=R_(g); O=panier_o(p,r,h,'feuilles',g); a=R.uniform(0,tau,11); q=R.uniform(0,r*.6,11); return O+poissons_o(np.c_[p[0]+q*np.cos(a)-.12*np.cos(a*3),p[1]+q*np.sin(a)-.12*np.sin(a*3),p[2]+h+R.uniform(.0,.07,11)],np.c_[np.cos(a*3),np.sin(a*3),R.uniform(-.05,.30,11)],.32,g)
def autel_feu(p,g=1):
    """l'autel du feu : trois degrés de pierre, le bandeau rouge aux clés, la vasque qui guide les barques"""
    O=degre(1.12,1.12,0,.72,(0,0),g,.12,.18,None,2,.55,.55,(.9,.9))+degre(.86,.86,.72,.66,(0,0),g+3,.10,.16,None,2,.50,.40,(.7,.7)); z=1.38; w=.62
    O+=blocs_o(assises_o(w,w,z,z+.62,.05,2,.42,.24,g+6)+dalles_o(-w+.2,w-.2,-w+.2,w-.2,z+.60,.1,.4,g),g+6,.028,ROUGE_P,.14,mousse=.10,peint=.97,joint=.007)+coeur(w,w,z,z+.6,.05,.15)+[q for k in range(4) for q in ici(grecque_o(2*w-.24,.30,3,.05,X.stuc),(w*sin(k*G)*.985,-w*cos(k*G)*.985,z+.16),k*G)]+blocs_o(assises_o(w+.12,w+.12,z+.62,z+.80,0,1,.5,.36,g+7)+dalles_o(-w+.2,w-.2,-w+.2,w-.2,z+.79,.1,.5,g+8),g+7,.034,DALLE*1.08,mousse=.45)+merlons(w+.10,w+.10,z+.80,(0,0),g+9,2,2,.62)
    O+=brasero_o((0,0,z+.80),1.55,0,.34,g+10,26); O+=[q for k in range(4) for q in ici(tenture_o(.52,1.10,.13,True,g+20+k,.02,.16,r=.034),(.95*sin(k*G),-.95*cos(k*G),1.46),k*G)]
    return ici(O+lierre_o([((-.9,-.98,.70),(0,-1,0),.5,.3),((.98,.55,.72),(1,0,0),.5,.4),((.62,-.72,1.36),(0,-1,0),.5,.3)],g+3),p)
def quai_o(x0,x1,y0,y1,h,g=1):
    """le quai : de grosses pierres moussues, la rive de dalles usées, un pavage inégal"""
    hx,hy=(x1-x0)/2,(y1-y0)/2; c=((x0+x1)/2,(y0+y1)/2); return coeur(hx,hy,0,h-.05,.05,.12,c)+blocs_o(assises_o(hx,hy,-.02,h-.12,.05,2,.58,.36,g,centre=c),g,.050,PIERRE*.92,mousse=lambda q:.95-.6*q[2]/h)+blocs_o(assises_o(hx-.01,hy-.01,h-.12,h+.01,.02,1,.72,.46,g+1,centre=c),g+1,.036,DALLE,mousse=.40)+blocs_o(dalles_o(x0+.42,x1-.42,y0+.42,y1-.42,h-.012,.10,.54,g+2),g+2,.028,DALLE*.94,.14,mousse=.34)
def port_o(vent=0.,g=440):
    matieres_port_o(); graine(1777); random.seed(1777); H=.52; O=[]; B_=[]
    r=autour(4.75,5.0,.36,5); O+=terre_battue(lambda a:min(r(a),.55/max(.001,-sin(a))) if sin(a)<0 else r(a),.80,X.terre_o)
    O+=quai_o(-3.75,3.75,-1.55,3.45,H,g)+jetee_o(-2.95,-1.75,-1.62,-4.75,H-.06,1,-1)+jetee_o(1.75,2.95,-1.62,-4.75,H-.06,2,1)+jetee_o(-1.75,1.75,-1.62,-2.35,H-.06,3)
    # la halle aux pirogues : le pignon regarde l'eau
    m=-1.22; w=1.62; y0,y1=.42,2.95; ze=H+1.92; T_=[]
    for y in(y0,(y0+y1)/2,y1): T_+=[q for s in(-1,1) for q in poteau_o((s*w,y,H-.02),1.98,.125,X.brun,(.90,),g=int(y*7)+s)]+perche((-w-.30,y,ze-.02),(w+.30,y,ze-.02),.085,X.boisb_)+[q for s in(-1,1) for q in perche((s*w,y,ze-.55),(s*(w-.55),y,ze-.04),.055,X.boisb_)]
    T_+=[q for s in(-1,1) for q in perche((s*w,y0-.30,ze+.06),(s*w,y1+.30,ze+.06),.080,X.boisb_)]+perche((0,y0,ze),(0,y0,ze+1.55),.080,X.boisb_)+perche((0,y1,ze),(0,y1,ze+1.55),.080,X.boisb_)
    T_+=halle_toit(w+.58,y0-.62,y1+.50,ze-.10,1.92,g+3,4,.09,(.50,),5)
    # le mur du fond à claire-voie, les murets des flancs
    T_+=[q for i in range(15) for q in bambou((-w+.12+(2*w-.24)*i/14,y1-.04,H),(-w+.12+(2*w-.24)*i/14,y1-.04,ze),.055,.5)]+[boite('ombrep',-w+.10,w-.10,y1-.02,y1+.02,H,ze,X.noir,0)]+[q for s in(-1,1) for q in blocs_o(assises_o(.17,(y1-y0)/2-.15,H-.02,H+.62,.02,2,.46,.24,g+5+s,centre=(s*w,(y0+y1)/2))+dalles_o(s*w-.22,s*w+.22,y0+.12,y1-.12,H+.72,.12,.5,g+6+s),g+5+s,.04,mousse=.55)]
    T_+=ici(guirlande((-w+.05,0,0),(w-.05,0,0),.20,.52,g),(0,y0-.12,ze-.04))+[q for s in(-1,1) for q in ici(tenture_o(.58,1.30,.14,True,g+6+s,.03,.17,r=.036),(s*(w+.17),y0+1.05,ze-.10),s*G)]+[q for s in(-1,1) for q in ici(tenture_o(.46,1.25,.14,True,g+8+s,.03,.16,r=.034),(s*(w-.02),y0-.18,ze-.14))]+ici(bouclier_o(.44,g),(0,y0-.34,ze+.62))+feu_lueur((0,y0+1.0,H+1.3),14,.16,(1.,.62,.26))
    # le dehors du mur du fond : les bambous serrés, ligotés sur trois lisses
    T_+=au_dos(g+31,lambda:[q for i in range(22) for q in bambou((-w+.12+(2*w-.24)*i/21,y1+.055,H),(-w+.12+(2*w-.24)*i/21,y1+.055,ze+.02),.066,.5)]+[q for z in(H+.28,H+1.0,ze-.16) for q in perche((-w,y1+.125,z),(w,y1+.125,z),.034,X.boisb_)])
    T_+=au_dos(g+30,lambda:[q for s in(-1,1) for q in ici(tenture_o(.66,1.40,.14,True,g+13+s,.03,.18,r=.036),(s*.80,y1+.16,ze-.10),pi)]); O+=ici(T_,(m,0,0))
    # la pirogue de guerre, tirée sur ses rondins, sa tête de jaguar vers l'eau
    c,D=pirogue_o(3.5,.92,g,True,.34,.30); b=c.p(.975,1); t=pierre_('jaguar',.0110); eclaircit(t,(1.0,.96,.92)); D+=ici([t],(0,b.y+.03,b.z+.20),0,.62)+gerbe_plumes((0,b.y+.20,b.z+.40),0,.80,7,80,.05,g)+[tube('col',[(.215*cos(q),b.y+.14,b.z+.14+.24*sin(q)) for q in np.linspace(0,tau*2.98,60)],.018,X.corde,res=2)]; O+=ici(D,(m,.05,H+.33))+[q for y in(-1.0,-.35,.35,1.05,1.7) for q in perche((m-.72,y,H+.10),(m+.72,y,H+.10),.090,X.boisb_)]+[q for s in(-1,1) for y in(-.60,.85) for q in perche((m+s*.52,y,H+.05),(m+s*.40,y,H+.52),.050,X.brun)]
    O+=pagaie_o((m+1.22,.35,H+.02),(.08,.35,1.),1.45)+pagaie_o((m+1.36,.55,H+.02),(.05,.30,1.),1.45)
    # l'autel du feu, la vie du quai
    O+=autel_feu((2.42,2.02,H-.02),g+50)+sechoir_o((2.62,-.32,H),.14,1.70,1.32,g)+panier_poissons((2.30,-1.02,H),.29,.32,g)+panier_poissons((1.66,-1.08,H),.26,.28,g+1)+jarre_o((.92,.75,H),.21,.50,0)+jarre_o((1.22,.42,H),.17,.40,1)+panier_o((.82,.25,H),.23,.26,'mais',g)+jarre_o((-3.34,-.55,H),.22,.52,1)+panier_o((-3.36,.05,H),.24,.28,'feuilles',g+1)+corde_lovee((-2.20,-1.95,H-.02),.22,g)+corde_lovee((1.25,-1.98,H-.02),.20,g)+panier_poissons((2.35,-3.05,H-.03),.26,.28,g+2)+jarre_o((2.60,-3.50,H-.03),.16,.38,0)+grume_o((-3.20,-1.22,H+.16),(-2.35,-1.30,H+.16),.15,g)
    for s in(-1,1): O+=banniere_o((s*2.95+s*.12,-4.60,H-.05),2.75,.56,1.65,0,g+s)+brasero_o((s*1.62,-2.27+.02,H-.02),.90,.30,.20,g+20+s,9)
    # deux étendards tournés vers chaque flanc : de l'est et de l'ouest, ceux des jetées se présentent par la tranche
    O+=au_dos(g+36,lambda:[q for s in(-1,1) for i,(y,h) in enumerate(((-1.28,2.75),(.42,2.55))) for q in banniere_o((s*3.58,y,H-.03),h,.58,1.62,s*G,g+40+i+s)])
    # les pirogues amarrées
    c,D=pirogue_o(2.85,.80,g+2,True,.30,.26); B_+=ici(D+[q for q in pagaie_o((.05,.9,.33),(.10,-1.,.02),1.3)]+panier_o((0,-.15,.10),.20,.22,'mais',g+4),(.10,-3.55,.02),.20,1.12)+[tube('am',[(-.25,-2.35,H+.02),(-.10,-2.44,.38),(-.18,-2.62,.52)],.022,X.corde,res=2)]
    # la jungle au bord
    O+=bananier((-4.10,1.35,0),2.5,g+9)+bananier((-3.95,2.75,0),2.1,g+10)+au_dos(g+92,lambda:bananier((3.45,4.20,0),2.4,g+11)+ici(pirogue_o(2.4,.72,g+3,False)[1]+[q for y in(-.6,.6) for q in perche((-.5,y,-.05),(.5,y,-.05),.08,X.brun)],(.75,4.20,.24),G-.10)+tas_bambous((-1.6,4.05,0),.05,1.9,5,g)+massif((-3.2,4.05,0),.8,g+12,1)+massif((-.55,4.35,0),.55,g+13,1)+massif((2.35,4.45,0),.6,g+14,1)+banniere_o((-2.55,3.85,0),2.9,.60,1.75,pi,g+15)+rochers_o([(-1.0,4.45,.30),(1.95,4.65,.24),(-3.8,3.7,.34)],g+1))
    O+=massif((4.35,2.35,0),.85,g+1,2)+massif((4.30,.45,0),.70,g+2,1)+massif((-4.35,.30,0),.75,g+3,1)+massif((-4.40,2.10,0),.60,g+4,1)+massif((4.15,3.45,0),.70,g+5,0)+rochers_o([(-4.30,-.45,.30),(-4.45,1.15,.28),(4.45,1.45,.34),(4.30,-.45,.30),(-4.05,-1.15,.26),(4.05,-1.20,.28),(-3.95,-1.85,.18),(3.95,-1.80,.20)],g)+mousse_bord([(-3.75,-1.52,H),(3.75,-1.52,H)],g,.16,.55,(.6,1.2))+mousse_bord([(3.72,-1.5,H),(3.72,3.4,H),(-3.72,3.4,H),(-3.72,-1.5,H)],g+1,.16,.6,(.7,1.3))
    return O+B_+lierre_o([((x,-1.56,H-.02),(0,-1,0),.40,.35) for x in(-3.4,.4,3.35)]+[((3.77,1.2,H),(1,0,0),.45,.5),((3.77,-.7,H),(1,0,0),.45,.4)],g)
def _port_o(phi,x,y):
    a=phi*pi/180; t=M.Rotation(-TOUR,4,'Z')@V((x,y,0)); return lambda:(matieres_port_o(),ici(port_o(.1-a),tuple(t),a-TOUR))[1]
PLANS_PO={k:(_port_o(*q),17.4,15.6,8.7,9.0) for k,q in {'port':(10,0,.2),'port-sud-est':(50,-.67,1.04),'port-est':(80,-.75,0),'port-nord-est':(130,-.67,-1.04),'port-nord':(170,0,-.2),'port-nord-ouest':(-130,.67,-1.04),'port-ouest':(-80,.75,0),'port-sud-ouest':(-50,.67,1.04)}.items()}
