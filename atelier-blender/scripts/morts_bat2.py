# morts_bat2.py : les autres bâtiments des Morts-vivants : caserne, archerie, écurie, atelier de siège, autel noir, moulin, camps, ferme et champs, chantiers.
# Même vocabulaire que morts_bat.py (l'image de référence de l'auteur) ; l'attirail (armes, râteliers, cibles, treuil, sacs) vient de boreens_bat2.py
#   python morts_bat2.py os   refait le cheval d'os allégé (perso/os-bat2.npz, une fois pour toutes)
import morts_bat as MB, morts_outils as MO_
from morts_bat import *
import boreens_bat2 as B2
from boreens_bat2 import loc_,epee_b,ratelier_b,fleche_b,carquois_b,cible_b,arc_b,banc_b,foin_b,treuil_b,roue_b,treteau_b,pile_troncs,pile_planches_b,sacs_b,toile_,rocher_mine,lanterne_b,pioche_b,pepite_,hache_b,orge_b,cultures,echelle_b,copeaux
OS_BAT2=f'{ICI}/../perso/os-bat2.npz'
def refait_cheval():
    """le cheval d'os et son crâne, allégés, tournés vers -Y"""
    D=np.load(f'{ICI}/../perso/os-cheval-jeu.npz'); N=sorted({k.split('|')[0] for k in D.files}); R={}
    def allege(L,n,nom,centre=False):
        P=[];F=[];K={k:[] for k in ATTRS}; n0=0
        for q in L: p=D[q+'|P'].astype(float); P.append(p); F.append(D[q+'|F']+n0); n0+=len(p); [K[k].append(D[f'{q}|{k}'] if f'{q}|{k}' in D.files else np.zeros(len(p))) for k in ATTRS]
        P=np.concatenate(P); F=np.concatenate(F); P=P-(P.min(0)+P.max(0))/2 if centre else P-np.array((0,0,P[:,2].min())); me=bpy.data.meshes.new('q'); me.from_pydata(P.tolist(),[],F.tolist()); [me.attributes.new(k,'FLOAT','POINT').data.foreach_set('value',np.concatenate(v).astype('f4')) for k,v in K.items()]; o=bpy.data.objects.new('q',me); bpy.context.collection.objects.link(o); m=o.modifiers.new('d','DECIMATE'); m.ratio=n/len(F)
        e=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); e.calc_loop_triangles(); v=np.empty(3*len(e.vertices),'f4'); e.vertices.foreach_get('co',v); f=np.empty(3*len(e.loop_triangles),'i4'); e.loop_triangles.foreach_get('vertices',f); R[nom+'|P']=v.reshape(-1,3); R[nom+'|F']=f.reshape(-1,3); print(nom,len(R[nom+'|F']),np.ptp(R[nom+'|P'],0),flush=True)
        for k in ATTRS: q=np.empty(len(e.vertices),'f4'); e.attributes[k].data.foreach_get('value',q); R[f'{nom}|{k}']=q
    allege(N,46000,'cheval'); allege(['tete'],7000,'tete_ch',True); np.savez_compressed(OS_BAT2+'.tmp.npz',**R); os.replace(OS_BAT2+'.tmp.npz',OS_BAT2)
def _os2():
    if 'cheval|P' not in MO_._OS.setdefault('D',{k:v for k,v in np.load(MO_.OS_BAT).items()}): MO_._OS['D'].update({k:v for k,v in np.load(OS_BAT2).items()})
def cheval_b(p,a=0.,s=1.): _os2(); o=MO_._pose_os('cheval'); o.matrix_basis=M.Translation(V(p))@M.Rotation(a,4,'Z')@M.Scale(s,4); return [o]
def tete_ch(p,s=1.,a=0.,pen=0.): _os2(); o=MO_._pose_os('tete_ch'); o.matrix_basis=M.Translation(V(p))@M.Rotation(a,4,'Z')@M.Rotation(pen,4,'X')@M.Scale(s,4); return [o]
# ======== les communs
def salle_m(w,y0,y1,h,f,z0=.30,e=.36,td=(),tg=(),devant=(),flanc_d=(),flanc_g=(),g=1,contre=(),contre_g=(),mat=None,crete=True,fleuron='urne'):
    """une salle de pierre, faîte le long de Y, pignon vers -Y ; td, tg : les trous du toit ; devant, flanc_d, flanc_g : les baies laissées dans les murs (de gauche à droite, vues du dehors) ; contre : les contreforts"""
    m=mat or X.grise; H=z0+h; O=[boite('coeur',-w,w,y0,y1,0,z0,X.joint,0),boite('coeur',-w+.10,w-.10,y0+.35,y1-.1,z0,H,X.joint,0)]; q=.15
    for a,b in(((-w-q,y0-q),(w+q,y0-q)),((w+q,y0-q),(w+q,y1+q)),((w+q,y1+q),(-w-q,y1+q)),((-w-q,y1+q),(-w-q,y0-q))): O+=mur_pierre(a,b,z0,.26,.62,max(.2,z0*.98))
    for a,b,T in(((-w,y0),(w,y0),devant),((w,y0),(w,y1),flanc_d),((w,y1),(-w,y1),()),((-w,y1),(-w,y0),flanc_g)): O+=mur_pierre(a,b,h,.17,.50,.33,z0,m,trous=T)
    for x,y in((-w,y0),(w,y0),(w,y1),(-w,y1)): O+=pile_pierre((x,y,0),.56,H+.02,.48,.36,False,X.taillee)
    O+=corniche(-w,w,y0,y1,H-.02,.14,.12)+pignon_m(-w,w,H+.08,f,y0,mat=m)+au_dos(20+g,lambda:ici(pignon_m(-w,w,H+.08,f,0,mat=m),(0,y1,0),pi)+(baie(.42,1.04,p=(0,y1+.17,z0+max(.30,(h-1.3)*.55)),a=pi) if h>1.5 and w>1.1 else [])+(crane_b((0,y1+.16,H+f*.40),.42,pi,.10) if f>1.2 else [])+[o for s_,T_,K_ in((1,flanc_d,contre),(-1,flanc_g,contre_g)) if not T_ and h>1.5 for y in np.linspace(y0+.9,y1-.9,max(2,int((y1-y0)/1.6))) if all(abs(y-k_)>.55 for k_ in K_) for o in baie(.36,1.0,p=(s_*(w+.17),float(y),z0+.60),a=s_*G)])
    ya,yb=y0-.02,y1+.28; zb,zt=H,H+f+.16; O+=ardoises((w+e,ya,zb),(w+e,yb,zb),(0,yb,zt),(0,ya,zt),td,g=g)+ardoises((-w-e,yb,zb),(-w-e,ya,zb),(0,ya,zt),(0,yb,zt),tg,g=g+1)
    O+=rampant(-w-.28,w+.28,H-.08,f+.34,y0+.10,.20,.40)+rampant(-w-.28,w+.28,H-.08,f+.34,yb+.10,.18,.24,clef=False)+blocs('faitiere',[((0,ya+.24+i*.46,zt+.03),(.14,.225,.085),0) for i in range(int((yb-ya-.2)/.46))],X.taillee,.4,.07)
    if crete: O+=crete_fer((0,ya+.45),(0,yb-.35),zt+.09,.34)
    for y,s in[(y,1) for y in contre]+[(y,-1) for y in contre_g]: O+=ici(pile_pierre((0,0,0),.52,h*.62,.40,.33,False,X.grise)+blocs('talus',[((0,.06,h*.62+.10),(.24,.24,.12),0)],X.taillee,.45,.08),(s*(w+.30),y,z0*.4))
    if fleuron=='urne': O+=[o for s in(-1,1) for o in blocs('de',[((s*w,y0-.02,H+.22),(.27,.27,.13),0)],X.taillee,.3,.05)+urne((s*w,y0-.02,H+.34),.85)]
    return O
def finit_m(O,r,g,nu=lambda x,y:False,bord_=.80): return O+sol_mort(r,g,bord_,nu,int(r*13))
def gonfalon(p,a=0.,H=2.9,l=.70,h=1.85,g=0):
    """une hampe de fer rouillé, sa traverse, sa longue bannière en loques"""
    return ici([tube('hampe',[(0,0,-.02),(.02,0,H)],.045,X.rouille,res=2),rond('pointe',(.02,0,H-.02),[(.05,0),(.085,.05),(.04,.12),(.07,.17),(.001,.48)],X.rouille,8)]+ici(banniere_m(l,h,True,g),(0,-.07,H-.32)),p,a)
def braises_v(p,r,n=20):
    q=hasard(); return spheres([(p[0]+r*float(q.uniform(-1,1))*.8,p[1]+r*float(q.uniform(-1,1))*.8,p[2]+float(q.uniform(0,.05))) for _ in range(n)],.060,X.braise_v)
def torchere(p,h=1.25,g=1,lueur=16): return ici([tube('pt',[(.30*cos(t),.30*sin(t),0),(.07*cos(t),.07*sin(t),h*.55),(.14*cos(t),.14*sin(t),h)],.030,X.rouille,res=1) for t in(.4,2.5,4.6)]+vasque_m((0,0,h-.10),.72,lueur,True,g),p)
def fosse(p,a=0.,g=0,pose='pend',mort_=True):
    """une tombe qui s'ouvre : le trou, la terre rejetée, le mort qui en sort à mi-corps, sa stèle"""
    q=np.random.default_rng(3300+g); O=[biseaute('trou',[(x*.42,y*.82,z) for z in(.010,.028) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))],[(0,3,2,1),(4,5,6,7)],X.noir,.002)]+blocs('margelle',[((s*.52,-.62+.41*i,.06),(.10,.19,.075),float(q.normal())*.12) for s in(-1,1) for i in range(4)]+[((x,s*.92,.06),(.24,.10,.075),float(q.normal())*.1) for s in(-1,1) for x in(-.28,.28)],X.grise,.4,.14)
    O+=[rond('motte',(float(q.normal())*.12+s*(.78+.10*k),-.4+.42*k,-.02),[(.30,0),(.24,.10),(.12,.19),(.001,.22)],X.terrem,12) for s in(-1,1) for k in range(3) if s*(k+g)%2 or s>0]+tombe((0,1.12,0),float(q.normal())*.12,.92,('ogive','ronde','croix')[g%3],-.10)
    return ici(O+(gisant((0,.10,-.72),1.66,float(q.normal())*.25,pose) if mort_ else [])+feu_lueur((0,0,.30),3,.14,(.16,1.,.34)),p,a)
def echine(a,b,n,s=1.):
    """une colonne vertébrale de géant posée le long d'un faîte : corps des vertèbres, apophyses"""
    a,b=V(a),V(b); u=(b-a).normalized(); w=u.cross(Z).normalized(); pas=(b-a).length/n; O=[]
    for i in range(n):
        c=a.lerp(b,(i+.5)/n)+Z*.10*sin(pi*(i+.5)/n); r=.22*s*U(.92,1.08); O+=[tube('vertebre',[c-u*pas*.40,c-u*pas*.30,c,c+u*pas*.30,c+u*pas*.40],lambda q:r*(1.12-.34*sin(pi*q)),X.os,res=4),tube('epineuse',[c+Z*r*.5,c+Z*r*1.7+u*pas*.10,c+Z*r*2.9+u*pas*.22],lambda q:r*(.42-.26*q),X.os,res=3)]+[tube('transverse',[c+w*k*r*.5,c+w*k*r*1.8+Z*r*.25],lambda q:r*(.34-.18*q),X.os,res=3) for k in(-1,1)]
    return O
def cloture_os(P,h=.72,pas=1.0):
    """une clôture d'os : fémurs plantés, tibias pour lisses, liés de cuir"""
    O=[]; q=hasard()
    for (ax,ay),(bx,by) in zip(P[:-1],P[1:]):
        L_=math.hypot(bx-ax,by-ay); n=max(1,round(L_/pas))
        for i in range(n+1): t=i/n; x,y=ax+(bx-ax)*t,ay+(by-ay)*t; O+=os_long((x,y,-.05),(x+float(q.normal())*.03,y+float(q.normal())*.03,h*float(q.uniform(.95,1.15))),1.25,'femur',float(q.uniform(0,6)))
        for i in range(n): f=lambda t,z:V((ax+(bx-ax)*t,ay+(by-ay)*t,z)); O+=[o for z in(h*.40,h*.76) for o in os_long(f((i-.06)/n,z+float(q.normal())*.02),f((i+1.06)/n,z+float(q.normal())*.02),1.0,('humerus','jambe')[i%2],float(q.uniform(0,6)))]
    return O
def arbre_mort(p,h=3.,g=0,e=.17): return ronces(p,h,2,g,.16,e)+ronces((p[0],p[1],p[2]+h*.30),h*.55,3,g+1,.75,e*.42)
def tas_os(p,a=0,l=1.7,n=4,r=.12):
    """de grands os empilés comme des grumes, calés de piquets"""
    O=[]; q=hasard()
    for z in range(n):
        for i in range(n-z): x=(i-(n-z-1)/2)*r*2.3; O+=os_long((x,-l/2+float(q.uniform(-.1,.1)),r+z*r*1.8),(x+float(q.normal())*.03,l/2+float(q.uniform(-.1,.1)),r+z*r*1.8),1.15,('femur','jambe','humerus')[(i+z)%3],float(q.uniform(0,6)))
    return ici(O+troncs_('piquet',[((k*(n*r+.16),y,0),(k*(n*r+.18),y,r*3.8),.05,.04) for k in(-1,1) for y in(-l*.3,l*.3)],X.mortbois,None,8,.05,.12),p,a)
# ======== la caserne : le géant couché
def caserne_():
    """la salle des ossements, prise sous la cage thoracique d'un géant mort ; devant, les tombes qui s'ouvrent"""
    O=[]; cy=1.85; w=1.62; x0,x1=-3.45,3.05; z0,h,f=.30,2.05,1.72; zt=z0+h+f+.16
    O+=ici(salle_m(w,-x1,-x0,h,f,z0,td=(),tg=((.30,.45,.55,.50),(.80,.70,.50,.36)),flanc_g=((.42,.86,.55,1.55),(1.55,1.99,.55,1.55),(4.75,5.19,.55,1.55),(5.75,6.19,.55,1.55)),g=21,crete=False,contre=()),(0,cy,0),G); f0=cy-w
    O+=[o for x in(-2.81,-1.68,1.52,2.52) for o in baie(.40,1.05,p=(x,f0-.17,z0+.52))]
    # le géant : l'échine sur le faîte, les côtes qui descendent jusqu'au sol, le crâne au pignon du soleil
    O+=echine((x0-.35,cy,zt+.24),(x1+.25,cy,zt+.24),11,1.05)
    for i,x in enumerate((-3.15,-2.22,-1.29,1.05,1.98,2.80)): O+=cote((x,cy-.12,zt+.30),(x+U(-.08,.08),f0-.62-.10*(i%2),.02 if i not in(2,) else .9),1.42,.125,(0,-.62,.60),(.02,.30),(),X.os,.42)+cote((x,cy+.12,zt+.30),(x,cy+w+.62,.8),1.2,.115,(0,.62,.60),(.02,.3),(),X.os,.42,22)
    O+=crane_b((x1+.86,cy-.04,zt-.42),1.62,G,.16)+[o for k in(-1,1) for o in cote((x1+.42,cy+k*.2,zt-.2),(x1+.50,cy+k*1.55,1.25),.42,.09,(.45,k*.6,.4),(.02,),(),X.os,.5,18)]
    O+=ici(banniere_m(.62,1.75,True,51),(x1+.24,cy-1.05,2.25),G)+ici(banniere_m(.62,1.75,True,52),(x1+.24,cy+1.05,2.25),G)
    # le porche : l'ogive verte, les épées croisées, deux piles et leurs feux
    px=-.12; O+=portail_(1.12,1.98,3,'vert',False,p=(px,f0-.34,z0-.05),ep=.16)+[boite('fondp',px-1.0,px+1.0,f0-.30,f0,0,2.4,X.joint,0)]+pignon_m(px-1.18,px+1.18,2.36,.86,f0-.36,.16)+rampant(px-1.36,px+1.36,2.34,1.02,f0-.30,.19,.36)
    for s in(-1,1): O+=pile_pierre((px+s*1.14,f0-.28,0),.54,2.36,.44,.35,False,X.taillee)+urne((px+s*1.14,f0-.28,2.36),.80)+ici(penche(ici(epee_b(1.),(0,0,-.95),0,2.5),(0,0,0),'Y',s*.72),(px,f0-.72-.07*(s>0),2.62))
    O+=crane_b((px,f0-.86,2.62),.52,0,.1)+blocs('marche',[((px+x,f0-.68-.36*j,.12-.05*j),(.42,.19,.10),0) for j in range(3) for x in(-.44,.44)],X.dalle,.25,.07)+feu_lueur((px,f0-.95,1.25),14,.12,(.16,1.,.34))
    return O
def caserne(a=-6*pi/180):
    graine(751); B2.acier(); r=5.75; p=(-.05,.45,0); O=ici(caserne_(),p,a); L=loc_(p,a); A_=[]
    for i,(x,y,t,q) in enumerate(((-3.05,-2.15,.10,'pend'),(-1.55,-2.65,-.06,'pend'),(1.85,-2.45,.05,'pend'),(3.35,-1.75,.22,'croise'))): A_+=fosse((x,y,0),t,i,q)
    A_+=ici(ratelier_b(1.7,'eeeee'),(-4.15,-.75,0),.30)+ici(ratelier_b(1.6,'lllll'),(4.35,-.45,0),.75)+torchere((-1.18,-.78,0),1.05,3)+torchere((1.02,-.78,0),1.05,4)+gonfalon((-2.32,-3.75,0),-.05,2.75,.74,1.75,53)+gonfalon((2.75,-3.75,0),.08,2.75,.74,1.75,54)
    A_+=tas_cranes((.52,-3.55,0),.34,6,.34,51)+tas_cranes((-4.65,.95,0),.36,6,.34,52)+[o for x,y,t in((-.55,-3.75,.3),(4.55,-2.75,-.2)) for o in ici(penche(ici(epee_b(1.),(0,0,1.0),0,1.),(0,0,1.0),'Y',pi),(x,y,.0),t)]
    A_+=rochers([(-4.95,-2.0,.36),(-5.05,2.35,.40),(4.95,1.15,.36),(4.75,3.35,.42),(-2.9,4.45,.42),(1.6,4.6,.40),(-3.6,-3.55,.24),(4.1,-3.4,.28)],51)+ronces((-4.95,-.35,0),1.7,4,51)+ronces((4.95,2.35,0),1.9,5,52)+ronces((-4.35,3.55,0),1.8,4,53)
    A_+=dalles_(lambda x,y:.92 if abs(x+.12)<.62+.1*sin(y*2) else .3 if abs(x+.12)<1.0 else 0,-1.3,1.1,-4.4,-1.22,.52,.055)+ossements_sol([(-.9,-1.55),(.65,-1.75),(2.65,-3.05),(-3.85,-3.0),(-2.35,-1.15),(1.35,-4.35)],51)+mousse_([(-2.4,.2,1.9,.16),(1.95,.1,2.0,.16),(3.35,.6,1.2,.2)])
    O+=ici(A_,p,a); return finit_m(O,r,151,lambda x,y:abs(L(x,y).x+.12)<.9 and y<0)
# ======== le champ de tir
def arc_os(h=2.9,e=1.7):
    """l'arc géant : deux côtes liées à la poignée par un crâne, la corde"""
    P=lambda s:[(x*h/1.75-.05,0,h*(.5+s*z)) for x,z in((.265,.02),(.285,.10),(.265,.20),(.205,.32),(.10,.44),(.02,.50))]
    return [tube('corne',P(s),lambda q:e*(.052-.034*q),X.os,res=4) for s in(-1,1)]+[tube('corde',[(-.03,0,.02),(-.03,0,h-.02)],.016,X.lin,res=1)]+[tube('lien',[(.235*h/1.75,0,h*(.5+k)) for k in(-.06,-.03,0,.03,.06)],e*.066,X.rouille,res=3)]
def archerie_():
    O=[]; x0,x1,yf,yb=-4.55,.80,2.05,3.75; zs=1.42; m=X.grise
    # le cloître en ruine : quatre ogives, le mur du fond, le toit crevé
    g=ogive(.94,.98); C=[x0+.67+1.34*i for i in range(4)]; O+=[boite('sol',x0-.2,x1+.2,yf-.3,yb+.2,0,.13,X.dalle,.03)]+mur_perce(x0,x1,zs+.02,lambda x:2.70,[(c,zs,g) for c in C],yf,.18,mat=m)+[o for c in C for o in ici(voussoirs(g,.17,.44,X.taillee,.23,.20),(c,yf,zs))]
    for i in range(5): x=x0+1.34*i; O+=pile_pierre((x,yf,.1),.44,zs-.30,.40,.32,False,m)+blocs('chap',[((x,yf,zs-.13),(.25,.27,.065),0),((x,yf,zs-.02),(.29,.31,.055),0)],X.taillee,.35,.05)
    O+=mur_pierre((x1,yb),(x0,yb),3.7,.2,.55,.35,.1)+mur_pierre((x1,yf),(x1,yb),2.9,.18,.5,.33,.1)+mur_pierre((x0,yb),(x0,yf),2.9,.18,.5,.33,.1)+[boite('nuit',x0+.2,x1-.2,yb-.5,yb-.45,.1,2.8,X.creux,0)]
    O+=ardoises((x0-.25,yf-.45,2.62),(x1+.25,yf-.45,2.62),(x1+.25,yb+.1,4.05),(x0-.25,yb+.1,4.05),((.24,.55,.62,.46),(.66,.20,.46,.26),(.90,.75,.40,.40)),g=31)+blocs('arase',[((x0+.1+i*.5,yb+.1,4.10+U(-.05,.05)),(.24,.24,.12),0) for i in range(12) if i not in(3,8)],X.taillee,.35,.1)
    # la loge : le pignon à l'arc géant
    O+=ici(salle_m(1.24,-.55,3.35,2.30,1.95,.30,td=((.58,.55,.50,.44),),devant=((.80,1.68,-.1,1.75),),flanc_d=((.75,1.15,.55,1.5),(2.55,2.95,.55,1.5)),g=33,contre=(1.10,)),(3.05,0,0)); zg=2.60
    O+=portail_(.84,1.72,2,'noir',True,p=(3.05,-.72,.26),ep=.14)+[o for y in(.40,2.20) for o in baie(.38,1.0,p=(3.05+1.24+.17,y,.82),a=G)]+blocs('marche',[((3.05+x,-1.02-.30*j,.10-.05*j),(.30,.16,.09),0) for j in range(2) for x in(-.31,.31)],X.dalle,.25,.07)
    O+=ici(penche(ici(arc_os(3.0,1.75),(0,0,-1.5)),(0,0,0),'Y',-G),(3.05,-1.02,2.98))+fleche_b((3.05,-1.06,4.65),(3.05,-1.06,2.30))+crane_b((3.05,-1.12,3.42),.46,0,.08)
    O+=[o for s,k in((-1,56),(1,57)) for o in ici(banniere_m(.46,1.45,True,k),(3.05+s*.86,-.80,2.42))]
    # le dos du cloître, qu'on voit en tournant autour
    O+=au_dos(3,lambda:[o for i in range(4) for o in baie(.44,1.42,p=(x0+.67+1.34*i,yb+.20,1.10),a=pi)]+[o for i,g in((0,84),(1,85),(2,86)) for o in ici(banniere_m(.46,1.45,True,g),(x0+1.34*(i+1),yb+.30,3.05),pi)]+baie(.40,1.10,p=(x0-.18,(yf+yb)/2,.95),a=-G))
    return O
def archerie(a=-6*pi/180):
    graine(752); B2.acier(); toile_(); r=5.75; p=(.05,.25,0); O=ici(archerie_(),p,a); L=loc_(p,a); A_=cible_b((-3.75,.85,0),.72,-.04,4)+cible_b((.05,.90,0),.68,.05,3)
    # le condamné : un squelette cloué de flèches à sa planche
    A_+=ici(madriers('planche',[((x,0,0),(x,.10,2.25),.21,.07,(0,1,0)) for x in(-.33,-.11,.11,.33)]+[((-.52,.06,z),(.52,.06,z),.13,.08,(0,1,0)) for z in(.55,1.85)],X.planche,.012)+gisant((0,-.17,.14),1.72,0,'pend')+[o for x,z,t in((-.10,1.32,.1),(.09,1.10,-.15),(.02,1.62,.05),(.26,.80,.2)) for o in fleche_b((x,-.10,z),(x+t*.3,-.78,z+.10))]+[tube('cordage',[(-.42,-.02,z),(-.2,-.30,z),(.2,-.30,z),(.42,-.02,z)],.018,X.corde,res=2) for z in(1.02,.55)],(-1.85,.95,0),.0)
    A_+=blocs('ligne',[((-4.55+.52*i,-2.65,.05),(.24,.14,.07),float(U(-.1,.1))) for i in range(11)],X.dalle,.35,.12)+[o for x in(-3.75,-1.85) for o in carquois_b((x,-3.05,0),8)]+[o for P,Q in(((-3.3,-.75,.02),(-3.2,-1.25,.42)),((-1.0,-.35,.02),(-1.1,-.88,.40)),((-.2,-1.45,.02),(-.1,-1.98,.44))) for o in fleche_b(P,Q)]
    q=(2.95,-3.05); A_+=[o for k in(-1,1) for o in os_long((q[0]+k*1.32,q[1],-.05),(q[0]+k*1.28,q[1],2.02),1.25,'femur',k)]+os_long((q[0]-1.55,q[1],1.94),(q[0]+1.55,q[1],1.98),.80,'jambe',.4)
    for i in range(4): x=q[0]-.85+.56*i; A_+=ici(penche(arc_os(1.5,.8),(0,0,0),'Y',U(-.05,.05)),(x,q[1]-.02,.36),U(-.25,.25))
    A_+=carquois_b((q[0]+1.05,q[1]-.55,0),9)+tonneau_b((1.35,-1.35,0),.24,.60)+[o for i in range(9) for o in fleche_b((1.35+.05*cos(i*2.1),-1.35+.05*sin(i*2.1),.1),(1.35+.16*cos(i*2.1),-1.35+.16*sin(i*2.1),1.12+.05*(i%3)))]+gonfalon((-4.65,-3.05,0),-.06,2.7,.72,1.7,58)+gonfalon((.95,-3.55,0),.06,2.7,.72,1.7,59)
    A_+=rochers([(-5.05,-1.9,.32),(-5.15,2.75,.40),(4.95,-1.55,.32),(4.85,1.95,.38),(-2.6,4.45,.42),(2.6,4.35,.40),(-.8,-4.3,.26)],53)+ronces((-5.1,.55,0),1.8,5,54)+ronces((4.85,.55,0),1.7,4,55)+tas_cranes((-2.75,-4.05,0),.28,5,.32,53)+tombe((4.75,-2.65,0),.2,.82,'ogive',-.12)+tombe((4.25,-3.55,0),-.1,.68,'ronde',.1)+ossements_sol([(-4.2,-.75),(-2.8,-1.6),(.55,-2.35),(4.2,-1.05),(-1.2,-4.4)],53)
    A_+=dalles_(lambda x,y:.85 if abs(x-3.05)<.62 else 0,2.2,3.9,-2.45,-1.4,.44)+mousse_([(-3.2,1.85,2.8,.18),(-.6,1.85,2.75,.16),(4.4,.2,2.4,.18)])
    O+=ici(A_,p,a); return finit_m(O,r,152,lambda x,y:False)
# ======== l'écurie
def ecurie_():
    O=[]; cy=2.05; w=1.55; x0,x1=-3.85,3.25; z0,h,f=.20,2.45,1.62; f0=cy-w; S_=(-2.55,-.35,1.85); g=ogive(1.42,2.10); T=[(x-x0-.71,x-x0+.71,-.1,2.05) for x in S_]
    O+=ici(salle_m(w,-x1,-x0,h,f,z0,td=(),tg=((.22,.62,.62,.52),(.66,.40,.52,.42)),flanc_g=T,g=41,contre_g=()),(0,cy,0),G)+[boite('nuit',x-.70,x+.70,f0+.28,f0+.36,.1,2.3,X.creux,0) for x in S_]
    for i,x in enumerate(S_): O+=ici(voussoirs(g,.20,.46,X.taillee,.26,.20),(x,f0,z0))
    for x in(-3.62,-1.45,.75,2.98): O+=pile_pierre((x,f0-.22,0),.54,2.55,.44,.35,False,X.grise)+blocs('chap',[((x,f0-.22,2.60),(.28,.28,.07),0)],X.taillee,.35,.05)+crane_b((x,f0-.50,2.12),.42,0,.08)
    # les bêtes : une dehors, une qui passe la tête ; le crâne de cheval au pignon
    O+=cheval_b((-2.50,f0-.10,.18),.06,.98)+cheval_b((1.90,f0+.22,.18),-.05,.98)
    O+=tete_ch((x1+.62,cy,3.30),2.75,G,-.50)+os_long((x1+.26,cy-.95,2.72),(x1+.26,cy+.95,4.02),1.3,'femur')+os_long((x1+.30,cy+.95,2.72),(x1+.30,cy-.95,4.02),1.3,'femur')+[o for y in(-.86,.86) for o in ici(banniere_m(.58,1.65,True,60+int(y>0)),(x1+.24,cy+y,2.35),G)]+baie(.40,1.0,p=(x1+.17,cy,.95),a=G)
    # les mangeoires de pierre
    for x in(-.35,): O+=blocs('auge',[((x+s*.62,f0-.62,.26),(.09,.24,.26),0) for s in(-1,1)]+[((x,f0-.62+s*.21,.26),(.60,.065,.24),0) for s in(-1,1)],X.taillee,.25,.08)+[boite('eaum',x-.55,x+.55,f0-.78,f0-.46,.30,.36,X.vertf,0)]+feu_lueur((x,f0-.62,.75),2.5,.10,(.16,1.,.34))
    return O
def ecurie(a=-6*pi/180):
    graine(753); toile_(); r=5.75; p=(.05,.25,0); O=ici(ecurie_(),p,a); L=loc_(p,a); A_=[]
    A_+=cloture_os([(-.95,-.75),(-.95,-3.35),(4.35,-3.35),(4.35,.35)],.86,1.02)+cheval_b((1.45,-2.05,.02),G+.35,1.0)
    A_+=foin_b((3.45,-.85,0),.55,.62)+foin_b((3.75,-1.55,0),.40,.42)+blocs('auge',[((-.20,-1.35+s*.62,.24),(.24,.09,.25),0) for s in(-1,1)]+[((-.20+s*.21,-1.35,.24),(.065,.60,.23),0) for s in(-1,1)],X.taillee,.25,.08)+[boite('foinm',-.36,-.04,-1.88,-.82,.28,.40,X.paille_,.03)]
    A_+=ici(troncs_('poteau',[((0,0,0),(0,0,1.45),.10,.085)],X.mortbois)+[tube('anneau',[(.11*cos(t),-.11,1.10+.11*sin(t)) for t in np.linspace(0,tau,12)[:-1]],.02,X.rouille,True,1)]+chaine_m((0,-.12,1.02),(.85,-.25,1.35),.35),(.05,-2.45,0))
    A_+=torchere((-1.55,-.95,0),1.05,5)+torchere((-3.75,-.95,0),1.05,6)+gonfalon((-4.45,-2.15,0),-.08,2.8,.76,1.8,62)+gonfalon((-1.75,-3.45,0),.05,2.7,.72,1.7,63)
    A_+=tombe((-3.55,-2.55,0),.15,.92,'ogive',-.10)+tombe((-2.75,-3.05,0),-.10,.70,'croix',.06)+tas_cranes((-4.35,-.05,0),.30,5,.32,54)+rochers([(-5.0,.95,.38),(-4.85,3.05,.42),(4.95,1.55,.36),(4.85,3.35,.40),(-2.4,4.55,.40),(2.1,4.55,.42),(-3.7,-3.75,.26),(5.0,-1.9,.28)],54)+ronces((-5.05,-1.05,0),1.7,4,56)+ronces((5.0,2.55,0),1.9,5,57)
    A_+=dalles_(lambda x,y:.75 if abs(x+2.55)<.65 else 0,-3.4,-1.8,-3.2,-.35,.50,.05)+ossements_sol([(.65,-.95),(2.85,-2.85),(-1.45,-2.35),(2.65,-4.15),(-.25,-4.25)],54)+mousse_([(-1.45,.15,2.3,.16),(2.98,.1,2.4,.16),(3.45,1.0,1.0,.2)])
    O+=ici(A_,p,a); return finit_m(O,r,153,lambda x,y:False)
# ======== l'atelier de siège
def atelier_():
    """le hangar aux côtes : cinq arches d'os, un toit crevé et des toiles ; dessous, le bélier à tête de mort"""
    O=[]; cy=1.45; w=1.95; X_=[-4.15,-2.95,-1.75,-.55,.65]; zt=3.95; O+=[boite('sol',-4.5,1.0,cy-w-.1,cy+w+.1,0,.10,X.dalle,.03)]
    for i,x in enumerate(X_):
        for s in(-1,1): O+=cote((x,cy+s*w,.02),(x,cy+s*.10,zt),.62,.15,(0,s*.80,.35),(.03,.5),(.12,.70),X.os,.62)+blocs('socle',[((x,cy+s*w,.18),(.27,.27,.19),0)],X.taillee,.3,.08)
        O+=[tube('collier',[(x+.13*cos(t),cy+.24*sin(t),zt-.02) for t in np.linspace(0,tau,13)[:-1]],.045,X.rouille,True,2)]
    pt=lambda s,q:(cy+s*(w+(.10-w)*q+.80*.62*(1-abs(2*q-1)**2.3)),.02+(zt-.02)*q+.35*.62*(1-abs(2*q-1)**2.3)+.15)      # un point du dos d'une arche
    a,b,c=pt(-1,.40),pt(-1,.97),pt(1,.40); co=lambda q:(a[0]+(b[0]-a[0])*q,a[1]+(b[1]-a[1])*q)       # la corde du pan : pannes et ardoises passent sous le dos des arches
    O+=madriers('panne',[((X_[0]-.35,co(q)[0],co(q)[1]-.06),(X_[-1]+.35,co(q)[0],co(q)[1]-.06),.13,.13) for q in(.04,.46,.90)]+[((X_[0]-.35,2*cy-co(q)[0],co(q)[1]-.06),(X_[-1]+.35,2*cy-co(q)[0],co(q)[1]-.06),.13,.13) for q in(.04,.46,.90)],X.mortbois,.02)+troncs_('faite',[((X_[0]-.55,cy,zt+.16),(X_[-1]+.55,cy,zt+.16),.10,.09)],X.mortbois)
    xm=X_[1]+.35; O+=ardoises((X_[0]-.3,a[0]-.05,a[1]+.06),(xm,a[0]-.05,a[1]+.06),(xm+.25,b[0],b[1]+.16),(X_[0]-.3,b[0],b[1]+.16),((.96,.30,.36,.42),(.92,.75,.28,.30)),g=45,fond=False)+ardoises((xm+.3,*co(.72)),(X_[-1]+.3,*co(.72)),(X_[-1]+.3,b[0],b[1]+.16),(xm+.3,b[0],b[1]+.16),((.42,.2,.16,.6),(.8,.1,.12,.5)),g=47,fond=False)+ardoises((X_[-1]+.3,c[0]+.05,c[1]+.06),(X_[0]-.3,c[0]+.05,c[1]+.06),(X_[0]-.3,cy+.1,zt+.2),(X_[-1]+.3,cy+.1,zt+.2),((.5,.5,.4,.34),),g=46)
    pe=math.atan2(b[1]-a[1],b[0]-a[0]); O+=voile_m((-1.15,b[0]-.05,b[1]+.24),0,pe,1.10,2.0,66)+feu_lueur((-1.2,cy-.5,2.6),14,.5,(1.,.93,.80))+crane_b((X_[-1]+.42,cy,zt-.02),.92,G,.10)
    # le bélier
    y=cy-.15; O+=troncs_('fut',[((-3.75,y,1.18),(1.95,y,1.18),.29,.26)],X.tronc,X.bout,16)+crane_b((2.28,y,1.12),1.35,G,.05)+[o for x in(-3.0,-1.6,-.2) for o in chaine_m((x,y,2.95),(x,y,1.46),0)+[tube('cercle',[(x,y+.28*cos(t),1.18+.28*sin(t)) for t in np.linspace(0,tau,15)[:-1]],.045,X.rouille,True,2)]]
    O+=madriers('longeron',[((-3.6,y+s*.66,.62),(.55,y+s*.66,.62),.17,.19) for s in(-1,1)]+[((x,y-.78,.62),(x,y+.78,.62),.15,.15) for x in(-3.2,-1.5,.2)],X.mortbois,.02)+[o for x in(-2.95,-.05) for o in roue_b((x,y-.92,-.02),.50)+roue_b((x,y+.92,-.02),.50)]
    return O
def atelier_siege(a=-6*pi/180):
    graine(754); B2.acier(); r=5.75; p=(.0,.35,0); O=ici(atelier_(),p,a); L=loc_(p,a); A_=[]
    # la chèvre : trois mâts, la chaîne, un crâne de géant qu'on hisse
    q=(3.75,2.35); A_+=troncs_('mat',[((q[0]+1.35*cos(t),q[1]+1.35*sin(t),0),(q[0]+.06*cos(t),q[1]+.06*sin(t),4.55),.115,.085) for t in(-.6,1.6,3.8)],X.mortbois)+liens((q[0],q[1],4.38),.15,4,e=.032)+chaine_m((q[0],q[1],4.30),(q[0],q[1],2.62),0,.15,.024)+crane_b((q[0],q[1],2.02),1.18,.35,.10)+[tube('cercle',[(q[0]+.10*cos(t),q[1],2.62+.12*sin(t)) for t in np.linspace(0,tau,12)[:-1]],.03,X.rouille,True,1)]
    A_+=treuil_b((3.35,-.95,0),.12)+tas_os((-3.55,-2.35,0),.10,1.75,4,.125)+pile_planches_b((-1.35,-2.55,0),.05,1.9)+roue_b((.45,-1.15,-.02),.62,.12,-.22)+roue_b((.95,-1.35,-.02),.50,.2,-.30)
    A_+=treteau_b((1.85,-2.75,0),G,.8,.66)+treteau_b((3.15,-2.75,0),G,.8,.66)+os_long((1.25,-2.75,.88),(3.95,-2.75,.88),1.05,'femur',.4)+[tube('cercle',[(x,-2.75+.13*cos(t),.88+.13*sin(t)) for t in np.linspace(0,tau,12)[:-1]],.035,X.rouille,True,1) for x in(2.1,2.9)]+ici(penche(hache_b(.95),(0,0,0),'X',-.35),(2.55,-2.35,.05),.4)
    A_+=torchere((-.35,-3.35,0),1.10,7)+gonfalon((-4.75,-1.55,0),-.10,2.8,.76,1.8,67)+gonfalon((4.55,-3.05,0),.10,2.7,.72,1.7,68)+ici(enclume_b((0,0,0),.4,.75),(.95,-3.75,0))
    A_+=rochers([(-5.1,.65,.38),(-4.9,3.0,.42),(5.0,.15,.32),(4.75,3.0,.42),(-1.8,4.6,.40),(1.6,4.5,.42),(-2.6,-4.15,.26)],55)+ronces((-5.15,1.95,0),1.8,4,58)+ronces((4.95,1.75,0),1.9,5,59)+tas_cranes((-4.65,-3.05,0),.28,4,.32,55)+copeaux(1.2,3.8,-3.3,-2.2,26)+ossements_sol([(-2.55,-1.35),(-.15,-2.15),(4.25,-1.85),(-3.2,-3.95),(2.45,-4.15)],55)
    O+=ici(A_,p,a); return finit_m(O,r,154,lambda x,y:False)
# ======== l'autel noir (le temple)
def autel_():
    """l'autel noir : l'emmarchement à huit pans, le cercle des morts qui luit, l'autel et son grand feu, cinq griffes d'os, le chevet d'une église ruinée"""
    O=[]; c=(0,.35); R_=((4.15,0,.34),(3.45,.34,.34),(2.80,.68,.34))
    def anneau8(r,z,h,m):
        B=[]
        for k in range(8):
            t0,t1=pi/8+k*pi/4,pi/8+(k+1)*pi/4; a,b=V((r*cos(t0),r*sin(t0),0)),V((r*cos(t1),r*sin(t1),0)); n=max(3,round((b-a).length/.62)); an=math.atan2(b.y-a.y,b.x-a.x)
            for i in range(n): p=a.lerp(b,(i+.5)/n)*(1-.27/r); B.append(((c[0]+p.x,c[1]+p.y,z+h/2),((b-a).length/n/2-.006,.27,h/2),an))
        return blocs('degre',B,m,.20,.07)+[prisme('coeur',(c[0],c[1],z),r-.10,r-.10,h-.03,X.joint,8,.01)]
    for r,z,h in R_: O+=anneau8(r,z,h,X.noire2)
    zf=1.02; O+=ici(dalles_(lambda x,y:1 if max(abs(x),abs(y),(abs(x)+abs(y))*.7071)<2.45 else 0,-2.6,2.6,-2.6,2.6,.62,.05,X.noire2),(c[0],c[1],zf-.03))
    # le cercle des morts
    O+=[tube('cercle',[(c[0]+r*cos(t),c[1]+r*sin(t),zf+.05) for t in np.linspace(0,tau,61)[:-1]],.032,X.vertl,True,1) for r in(2.25,1.72)]+[tube('trait',[(c[0]+1.72*cos(t),c[1]+1.72*sin(t),zf+.05),(c[0]+1.72*cos(t+tau*2/5),c[1]+1.72*sin(t+tau*2/5),zf+.05)],.026,X.vertl,res=1) for t in np.linspace(0,tau,6)[:-1]-G]
    O+=[o for i in range(12) for o in ici([tube('rune',[(-.07,-.09,0),(0,.10,0),(.08,-.06,0)] if i%3 else [(-.06,.09,0),(-.06,-.09,0),(.07,.0,0),(-.06,.05,0)],.018,X.vertl,res=1)],(c[0]+1.98*cos(tau*i/12),c[1]+1.98*sin(tau*i/12),zf+.055),tau*i/12+G)]
    # l'autel
    O+=blocs('autel',[((c[0]+x,c[1]+y,zf+.30),(.33,.34,.31),0) for x in(-.66,0,.66) for y in(-.33,.33)],X.noire,.18,.05)+blocs('table',[((c[0]+x,c[1],zf+.71),(.56,.84,.105),0) for x in(-.57,.57)],X.taillee,.2,.05)+crane_b((c[0],c[1]-.80,zf+.40),.62,0,.10)+[o for s in(-1,1) for o in crane_b((c[0]+s*.78,c[1]-.72,zf+.30),.36,s*.15,.1)]+vasque_m((c[0],c[1],zf+.80),1.45,70)
    O+=[o for s in(-1,1) for o in [tube('cierge',[(c[0]+s*(.80+.13*k),c[1]-.45+.3*k,zf+.81),(c[0]+s*(.80+.13*k),c[1]-.45+.3*k,zf+1.0+.1*(k%2))],.045,X.os2,res=2) for k in range(3)]+spheres([(c[0]+s*(.80+.13*k),c[1]-.45+.3*k,zf+1.06+.1*(k%2)) for k in range(3)],.045,X.vertl)]
    # les griffes : cinq grandes côtes qui se referment ; rien devant le feu, vu du jeu
    for i,t in enumerate((-G-.80,.06,pi+.16,G-.60,G+.60)): d=V((cos(t),sin(t),0)); o_=V((*c,0)); O+=cote(o_+d*3.35+Z*.34,o_+d*1.10+Z*(4.45 if i else 4.0),1.20,.235,tuple(d*.85+Z*.35),(.03,.36,.66),(.14,),X.os,.16)+blocs('socle',[((o_.x+d.x*3.35,o_.y+d.y*3.35,.56),(.36,.36,.26),t)],X.noire,.25,.08)
    # le chevet en ruine : la grande verrière verte, ses contreforts, ses flèches
    yb=3.75; G1=ogive(1.75,3.35); G2=ogive(.62,2.0); zb=1.15; O+=mur_perce(-2.75,2.75,0,lambda x:float(np.interp(abs(x),(0,1.0,1.75,2.3,2.8),(5.75,4.95,4.05,3.55,2.75)))+.25*sin(x*7),((0,zb,G1),(-1.86,zb+.1,G2),(1.86,zb+.1,G2)),yb,.22,.56,.37,X.noire)
    O+=ici(voussoirs(G1,.24,.56,X.noire2,.32,.24)+_verriere(1.75,3.35),(0,yb,zb))+[o for s in(-1,1) for o in ici(voussoirs(G2,.16,.50,X.noire2,.26,.22)+[objet('plaq',[(x,.02,z) for x,z in G2],[tuple(range(len(G2)))],X.vertl,False)]+[boite('men',-.025,.025,-.04,0,0,1.5,X.noire2,.006)],(s*1.86,yb,zb+.1))]
    for x,h,fl,l in((-2.95,3.35,1.75,.72),(2.95,3.35,1.75,.72),(-1.32,4.55,1.65,.56),(1.32,4.55,1.65,.56)): O+=pinacle((x,yb,0),l,h,fl,lum=l>.6,l2=l*1.15)
    O+=[o for s,k in((-1,71),(1,72)) for o in ici(banniere_m(.62,2.45,True,k),(s*1.32,yb-.42,4.35))]+feu_lueur((0,yb-.95,2.9),18,.3,(.16,1.,.34))
    # l'escalier, les orants, les feux
    y0=c[1]-3.80; O+=blocs('marche',[((x,y0-.36*j+.36,.51-.17*j if j<3 else .08),(.42,.20,.52-.17*j if j<3 else .09),0) for j in range(4) for x in(-.42,.42)],X.dalle,.2,.06)
    O+=[o for s in(-1,1) for o in blocs('de',[((s*1.12,y0+.02,.36),(.24,.38,.37),0)],X.noire,.25,.08)+vasque_m((s*1.12,y0+.02,.72),.66,9,True,int(4+s))]+[o for t,q in((-G-.36,'prie'),(-G+.36,'prie'),(-.62,'croise'),(pi+.62,'croise')) for o in gisant((c[0]+2.42*cos(t),c[1]+2.42*sin(t),zf),1.42,t+G+pi if q=='prie' else t+G,q)]
    return O
def _verriere(l,h):
    """les meneaux et la rose d'une grande verrière"""
    C=ogive(l,h); O=[objet('plaq',[(x,.04,z) for x,z in C],[tuple(range(len(C)))],X.vertl,False)]; z=h-l*.78; O+=[boite('men',x-.035,x+.035,-.09,.02,0,z+(.18 if x else .0),X.noire2,.008) for x in(-l/4,0,l/4)]+[boite('trv',-l/2,l/2,-.08,.02,q-.03,q+.03,X.noire2,.008) for q in(z*.36,z*.72)]
    O+=[tube('rem',[(x+l*.125*cos(t),-.05,z+l*.125*sin(t)) for t in np.linspace(0,pi,9)],.034,X.noire2,res=1) for x in(-l*.375,-l*.125,l*.125,l*.375)]+[MO_.anneau_v(0,z+l*.40,l*.21,.040,X.noire2,-.05)]+[tube('rais',[(0,-.05,z+l*.40),(l*.21*cos(t),-.05,z+l*.40+l*.21*sin(t))],.022,X.noire2,res=1) for t in np.linspace(0,tau,7)[:-1]]
    return O
def temple(a=-6*pi/180):
    graine(755); r=5.60; p=(0,.10,0); O=ici(autel_(),p,a); L=loc_(p,a)
    A_=rochers([(-4.75,-1.45,.42),(-4.85,1.15,.46),(4.75,-1.55,.42),(4.85,1.35,.44),(-4.35,3.55,.50),(4.35,3.65,.48),(-2.95,-3.75,.34),(3.15,-3.65,.36)],56)+ronces((-4.75,2.35,0),1.9,5,61)+ronces((4.85,2.55,0),1.8,5,62)+ronces((-3.95,-2.95,0),1.3,4,63)+tombe((-3.35,-3.05,0),.25,.95,'ogive',-.12)+tombe((3.55,-2.85,0),-.20,.90,'croix',.08,.58)+tombe((4.35,-2.35,0),-.3,.72,'ronde',.10)+tombe((-4.25,-2.15,0),.3,.75,'ronde',-.06)
    A_+=tas_cranes((-1.95,-4.05,0),.40,8,.34,56)+tas_cranes((2.05,-4.05,0),.40,8,.34,57)+gonfalon((-1.65,-4.75,0),-.06,2.5,.66,1.5,73)+gonfalon((1.65,-4.75,0),.06,2.5,.66,1.5,74)+dalles_(lambda x,y:.94 if abs(x)<.72 else .35 if abs(x)<1.05 else 0,-1.2,1.2,-5.4,-4.3,.52,.055)+ossements_sol([(-3.05,-4.45),(3.05,-4.35),(5.05,-.35),(-5.1,-.35),(-.95,-5.35)],56)+mousse_([(-3.9,-.9,.35,.18),(3.95,-.55,.36,.18),(-2.2,-2.7,.7,.14)])
    O+=ici(A_,p,a); return finit_m(O,r,155,lambda x,y:abs(L(x,y).x)<1.1 and y<-3.5,.82)
# ======== le moulin
def aile_os(L_=2.35,g=0):
    """une aile : un grand os, ses barreaux, sa toile bleue en lambeaux"""
    O=os_long((0,0,.10),(0,0,L_),.62,'jambe',g*1.3)+madriers('barreau',[((-.10,-.03,z),(.62,-.03,z),.045,.045) for z in np.linspace(.62,L_-.08,7)]+[((.60,-.03,.55),(.60,-.03,L_-.02),.05,.05)],X.mortbois,.008)
    return O+ici(banniere_m(.60,L_-.62,False,80+g,3,.03),(.32,-.05,L_-.05))
def moulin(a=-6*pi/180):
    graine(756); toile_(); r=3.95; p=(.10,.35,0); L=loc_(p,a); O=[]; c=V((.30,1.05,0)); H=3.55; r0,r1=1.48,1.10
    O+=ici(fut_pierre(r0,r1,H,0,.36,.48,X.grise,galbe=.9)+corniche_r(r1+.10,H-.05),c)
    # la coiffe d'ardoises, à huit pans, sa flèche
    n=8; re=r1+.40; zt=H+2.05
    for k in range(n): t0,t1=pi/n+tau*k/n,pi/n+tau*(k+1)/n; q=lambda r_,t,z:(c.x+r_*cos(t),c.y+r_*sin(t),z); O+=ardoises(q(re,t0,H-.02),q(re,t1,H-.02),q(.05,t1,zt),q(.05,t0,zt),((.5,.36,.42,.40),) if k==6 else (),g=100+k,pas=.26,rang=.33,fond=False)
    O+=ici([rond('coiffe',(0,0,H-.05),[(re-.1,0),(.02,zt-H)],X.creux,24)],c)+fleche_m((c.x,c.y,zt-.12),.30,.85,X.taillee,False)
    # la porte, la fenêtre, l'arbre des ailes et le crâne au moyeu
    f=c.y-r0; O+=portail_(.78,1.55,2,'noir',True,p=(c.x,f-.10,.10),ep=.14)+blocs('marche',[((c.x+x,f-.42-.28*j,.07-.03*j),(.27,.15,.08),0) for j in range(2) for x in(-.28,.28)],X.dalle,.25,.07)
    for t,z in((.05,.95),(-.45,2.35),(.42,2.55)): R=r0+(r1-r0)*(z/H)**.9; O+=ici(baie(.32,.78,p=(0,-R+.02,z)),c,G+t)
    zh=3.02; hub=V((c.x,c.y-r1-.66,zh)); O+=troncs_('arbre',[((c.x,c.y,zh+.05),tuple(hub+V((0,.10,0))),.17,.15)],X.mortbois)+[o for k in range(4) for o in ici(penche(aile_os(2.62,k),(0,0,0),'Y',.42+k*G),tuple(hub))]+crane_b(tuple(hub+V((0,-.16,0))),.58,0,.05)
    # le décor : sacs, meules, tombes
    O+=sacs_b([(1.72,-.62,0,.52),(2.12,-.30,0,.56),(2.28,-.88,0,.46)])+ici([o for i,(q,z) in enumerate(((.56,0),(.52,.22))) for o in [rond('meuleb',(.05*i,0,z),[(.07,0),(q,0),(q+.02,.03),(q+.02,.17),(q,.20),(.07,.20)],X.dalle,30)]],(2.35,-2.05,0))+tonneau_b((-1.35,-.25,0),.22,.56)
    O+=tombe((-2.45,-1.55,0),.15,.88,'ogive',-.12)+tombe((-3.05,-.55,0),.3,.66,'ronde',.08)+cloture_os([(-3.25,.45),(-2.35,2.35)],.70,1.0)+cloture_os([(2.75,.55),(2.35,2.55)],.70,1.0)+gonfalon((2.95,-1.05,0),.12,2.2,.58,1.35,85)+tas_cranes((-1.95,-2.45,0),.26,4,.30,58)
    O=ici(O,p,a); A_=rochers([(-3.15,1.55,.32),(-1.35,2.95,.34),(1.55,3.05,.32),(3.35,1.25,.28),(1.05,-3.05,.20),(-.45,2.9,.3)],57)+ronces((-2.85,2.15,0),1.4,4,64)+ronces((3.05,2.05,0),1.4,4,65)+racines_mur(1.1,2.2,3,66,p=(c.x+r0*.92,c.y-.45,0),a=G-.35)+dalles_(lambda x,y:.9 if abs(x-.3)<.50 else 0,-.4,1.0,-3.4,-1.1,.44)+ossements_sol([(-.85,-1.55),(1.45,-1.75),(2.55,-2.95),(-2.75,-2.85)],57)
    O+=ici(A_,p,a); return finit_m(O,r,156,lambda x,y:abs(L(x,y).x-.3)<.6 and y<0)
def corniche_r(r,z):
    n=max(9,round(tau*r/.42)); return blocs('corniche',[((r*cos(tau*i/n),r*sin(tau*i/n),z+.07),(.14,pi*r/n-.006,.08),tau*i/n) for i in range(n)],X.taillee,.34,.06)
# ======== les camps
def appentis(x0,x1,y0,y1,h,f,td,g=1):
    """un abri : mur du fond en ruine, poteaux morts, un pan d'ardoises"""
    O=mur_pierre((x1,y1),(x0,y1),h+f-.1,.19,.5,.33)+mur_pierre((x0,y1),(x0,y0+.5),h*.72,.18,.5,.33)+[boite('nuit',x0+.1,x1-.1,y1-.26,y1-.2,0,h+f-.4,X.creux,0)]
    O+=[o for x in(x0+.1,(x0+x1)/2,x1-.1) for o in blocs('de',[((x,y0+.1,.12),(.19,.19,.14),0)],X.taillee,.3,.1)+troncs_('poteau',[((x,y0+.1,.2),(x+U(-.03,.03),y0+.1,h),.10,.09)],X.mortbois)]+madriers('sabliere',[((x0-.2,y0+.1,h),(x1+.2,y0+.1,h),.16,.16)],X.mortbois,.02)
    return O+ardoises((x0-.25,y0-.25,h-.06),(x1+.25,y0-.25,h-.06),(x1+.25,y1+.12,h+f),(x0-.25,y1+.12,h+f),td,g=g,fond=False)+blocs('arase',[((x0+.1+i*.46,y1+.08,h+f+.04+U(-.04,.05)),(.22,.22,.11),0) for i in range(int((x1-x0)/.46)) if i!=3],X.taillee,.35,.1)
def camp_bucherons(a=-6*pi/180):
    graine(757); B2.acier(); r=3.95; p=(0,.15,0); O=appentis(-2.45,.55,.95,2.75,2.05,1.05,((.32,.55,.52,.44),(.82,.30,.36,.34)),71); L=loc_(p,a)
    O+=[o for x in(-1.95,-1.25,-.55,.05) for z in range(4) for o in troncs_('buche',[((x,1.9,.13+.23*z),(x+.02,2.45,.13+.23*z),.115,.105),((x+.32,1.9,.13+.23*z),(x+.30,2.45,.13+.23*z),.115,.105)],X.tronc,X.bout,9)]
    O+=pile_troncs((2.10,1.00,0),.03,2.4,4,.225)+arbre_mort((-2.75,.15,0),3.0,71,.15)+lanterne_b((-2.30,-.35,1.55),1.0)+[tube('corde',[(-2.30,-.35,1.98),(-2.32,-.33,2.45)],.012,X.corde,res=1)]
    O+=ici([o for k in(-1,1) for o in madriers('chevalet',[((k*.62,-.38,0),(k*.62,.30,1.02),.11,.10),((k*.62,.38,0),(k*.62,-.30,1.02),.11,.10)],X.mortbois,.014)]+troncs_('grume',[((-1.20,0,.86),(1.10,0,.86),.215,.195)],X.tronc,X.bout,14),(-1.30,-1.05,0),.12)
    O+=troncs_('billot',[((.62,-1.62,0),(.62,-1.62,.52),.34,.31)],X.tronc,X.bout,16)+ici(penche(ici(hache_b(1.15,1.1),(0,0,-1.02)),(0,0,0),'Y',2.05),(.62,-1.62,.70),.6)+[o for x,y,t in((1.25,-1.25,.3),(1.30,-1.85,1.2),(.25,-2.15,2.2),(.92,-2.25,2.9)) for o in troncs_('buche',[((x-.22*cos(t),y-.22*sin(t),.095),(x+.22*cos(t),y+.22*sin(t),.095),.10,.095)],X.tronc,X.bout,8)]
    O+=gonfalon((2.95,-1.05,0),.15,2.5,.66,1.55,86)+ici(banniere_m(.50,1.15,False,87),(-.95,.80,1.98))+crane_b((.55,.92,2.12),.42,0,.1)+gisant((1.05,2.0,0),1.6,-.1,'assis')
    O=ici(O,p,a); A_=copeaux(-2.1,1.5,-2.1,-.6,40)+troncs_('souche',[((2.35,-2.05,0),(2.35,-2.05,.36),.30,.26)],X.tronc,X.bout,13)+troncs_('souche',[((-2.65,-2.05,0),(-2.65,-2.05,.30),.26,.23)],X.tronc,X.bout,13)+tombe((-2.85,1.75,0),.2,.80,'ogive',-.1)+rochers([(-3.2,.95,.28),(3.25,-.05,.24),(-2.3,3.0,.30),(1.7,-3.05,.22),(3.1,2.6,.30)],58)+ronces((3.2,1.6,0),1.4,4,67)+ronces((-1.2,3.1,0),1.2,3,68)+ossements_sol([(-.75,-2.65),(1.95,-.75),(-2.05,-2.95),(2.9,-2.6)],58)+tas_cranes((-3.05,-1.05,0),.24,4,.30,59)
    O+=ici(A_,p,a); return finit_m(O,r,157)
def wagon_b(p,a=0.,charge=()):
    """un wagonnet de planches ferrées, sur quatre petites roues"""
    O=madriers('caisse',[((s*.40,-.58,.42+.17*k),(s*(.40+.035*k),.58,.42+.17*k),.06,.16,(1,0,0)) for s in(-1,1) for k in range(3)]+[((-.42,s*.58,.42+.17*k),(.42,s*(.58+.03*k),.42+.17*k),.06,.16,(0,1,0)) for s in(-1,1) for k in range(3)],X.planche,.01)+[boite('fondw',-.40,.40,-.56,.56,.33,.40,X.brun,0)]+[tube('cercle',[(-.47,s*.60,.38),(-.50,s*.62,.90)],.03,X.rouille,res=1) for s in(-1,1)]+[tube('cercle',[(.47,s*.60,.38),(.50,s*.62,.90)],.03,X.rouille,res=1) for s in(-1,1)]
    return ici(O+[o for x in(-.36,.36) for y in(-.36,.36) for o in ici(roue_b((0,0,0),.17),(x,y,-.02),G)]+list(charge),p,a)
def camp_mineurs(a=-6*pi/180):
    """la mine du crâne : la galerie s'ouvre dans le rocher, sous le crâne d'un géant"""
    graine(758); B2.acier(); r=3.95; p=(0,.10,0); L=loc_(p,a); O=rocher_mine([(.95,2.15,1.55,1.0,2.35),(-1.05,2.35,1.30,.55,2.05),(2.45,1.75,1.15,.55,1.75),(.10,2.55,1.35,1.5,2.95),(1.75,2.75,1.15,1.25,2.55),(-2.05,1.55,.80,.25,1.10),(2.75,.55,.75,.25,1.00),(-1.35,1.05,.62,.30,1.35),(1.95,.70,.70,.35,1.45),(.30,1.34,1.05,1.55,.95),(-.86,.98,.56,.85,1.25),(1.46,.98,.56,.85,1.25)],7)   # (les trois derniers couvrent la galerie : de dos, à 360°, on voyait sa caisse)
    c=.30; yf=-.02; O+=[boite('nuit',c-.75,c+.75,yf+.30,yf+.38,0,1.9,X.creux,0),boite('masse',c-1.04,c+1.04,yf+.38,yf+1.4,0,2.02,X.joint,0)]+[o for q in(((c+1.02,yf+.34),(c+1.02,yf+1.9)),((c-1.02,yf+1.9),(c-1.02,yf+.34))) for o in mur_pierre(*q,2.08,.13,.46,.34,0,X.grise)]+blocs('dalle',[((c+(i-1)*.74+U(-.02,.02),yf+.62+j*.56,2.10+U(-.02,.03)),(.36,.27,.09),U(-.03,.03)) for i in range(3) for j in range(3)],X.grise,.4,.07)+portail_(1.12,1.72,2,'vert',False,X.taillee,(c,yf,.02),0,.18)+[o for s in(-1,1) for o in pile_pierre((c+s*1.10,yf-.02,0),.56,1.75,.46,.34,False,X.grise)+blocs('chap',[((c+s*1.10,yf-.04,1.80),(.29,.29,.08),0)],X.taillee,.35,.05)]
    O+=crane_b((c,yf-.10,2.72),1.95,0,.16)+[o for s in(-1,1) for o in vasque_m((c+s*1.10,yf-.06,1.86),.56,10,True,int(6+s))]+feu_lueur((c,yf-.55,1.0),10,.12,(.16,1.,.34))+[o for s,xe in((-1,-1.75),(1,2.35)) for o in cote((c+s*.55,yf+.25,3.05),(xe,yf-.05,1.0),.55,.10,(s*.5,-.35,.65),(.02,),(),X.os,.30)]
    O+=[tube('railm',[(c+k*.30,yf+.35,.09),(c+k*.30-.03,-1.0,.09),(c+k*.30-.25,-2.55,.09)],.030,X.rouille,res=2) for k in(-1,1)]+madriers('traverse',[((c-.52-.07*i,yf+.1-.40*i,.035),(c+.52-.07*i,yf+.1-.40*i,.035),.14,.06) for i in range(7)],X.mortbois,.012)
    mi=[pierre((U(-.28,.28),U(-.42,.42),.62+U(0,.12)),U(.14,.20),800+i,False) for i in range(12)]+[pepite_((U(-.30,.30),U(-.42,.42),.86+U(0,.10)),i) for i in range(26)]; O+=wagon_b((.10,-1.75,.05),-.10,mi)
    O+=[pierre((-1.95+U(-.5,.5),-1.05+U(-.4,.4),0),U(.20,.32),820+i,False) for i in range(9)]+[pierre((-1.95+U(-.28,.28),-1.05+U(-.22,.22),.26),U(.18,.26),840+i,False) for i in range(5)]+[pepite_((-1.95+U(-.38,.38),-1.05+U(-.30,.30),U(.34,.50)),40+i) for i in range(22)]
    O+=[o for x,y,t,q in((1.95,-.42,.1,-.20),(2.28,-.40,-.2,-.24)) for o in ici(penche(pioche_b(1.35),(0,0,0),'X',q),(x,y,.0),t)]+tonneau_b((2.55,-1.05,0),.25,.62)+gonfalon((-2.75,-.15,0),-.12,2.5,.66,1.55,88)+gonfalon((3.15,-1.55,0),.15,2.2,.60,1.35,89)+gisant((1.75,-1.75,0),1.6,.45,'assis')+tas_cranes((-1.05,-2.55,0),.28,5,.30,60)
    O=ici(O,p,a); A_=rochers([(-3.2,-.95,.26),(3.3,-.45,.26),(1.35,-2.95,.22),(-2.8,2.4,.36)],59)+ronces((-2.85,.85,0),1.3,4,69)+ronces((3.2,.55,0),1.2,3,70)+tombe((2.75,-2.35,0),-.2,.70,'croix',.1)+ossements_sol([(-2.65,-2.05),(.95,-2.75),(2.05,-.95),(-.75,-.75)],59)
    O+=ici(A_,p,a); return finit_m(O,r,158)
# ======== la ferme : blé noir et champignons blêmes
def champi_b(p,s=.2,g=0):
    """un bouquet de champignons blêmes au dessous qui luit"""
    q=hasard(); O=[]
    for i in range(3 if s>.1 else 2):
        t=tau*i/3+float(q.uniform(0,2)); d=s*(.62 if i else 0); k=s*float(q.uniform(.62,1.)) if i else s*1.15; c=(p[0]+d*cos(t),p[1]+d*sin(t),p[2]); h=k*float(q.uniform(1.0,1.5)); O+=[tube('pied',[c,(c[0]+.1*k*cos(t),c[1]+.1*k*sin(t),c[2]+h)],lambda u:k*(.26-.08*u),X.os2,res=2),rond('chapeauc',(c[0]+.1*k*cos(t),c[1]+.1*k*sin(t),c[2]+h-.12*k),[(k*.22,.0),(k*.80,-.02*k),(k*.84,.10*k),(k*.70,.36*k),(k*.38,.58*k),(.001,.66*k)],X.champi,14),cyl('lamelle',(c[0]+.1*k*cos(t),c[1]+.1*k*sin(t),c[2]+h-.15*k),k*.72,k*.72,.02*k,X.vertl,12)]
    return O
def ferme(etape=3):
    """la ferme des morts : blé noir d'un côté, champignons blêmes de l'autre, clôture d'os, l'épouvantail est un pendu ; etape 0 à 2 : le champ qui pousse"""
    graine(759); cultures(); toile_(); s=2.62; r=3.95; O=[boite('lab',-s,s,-s,s,-.02,.04,X.terreb,0)]; al=-.35
    if not hasattr(X,'champi'): X.champi=m_uni('champim',(.33,.345,.245),.55,0,.30,9); X.blenoir=clair(F('blenoirm',(.050,.040,.030),(.125,.095,.055),(.27,.205,.105)),.30); X.blevert=clair(F('blevertm',(.030,.042,.020),(.075,.095,.040),(.16,.18,.085)),.30); [veille(m) for m in(X.champi,X.blenoir,X.blevert)]
    B=[(-s+.10,al-.30,y,y+.78) for y in np.arange(-s+.10,s-.6,.87)]+[(al+.30,s-.10,y,y+.78) for y in np.arange(-s+.10,.2,.87)]; g=hasard()
    for x0,x1,y0,y1 in B:
        nx,ny=max(4,int((x1-x0)/.10)),8; vs=[]
        for j in range(ny+1):
            for i in range(nx+1): u,v=i/nx,j/ny; b=min(1,min(u,1-u)*(x1-x0)/.10,min(v,1-v)*.78/.10); vs.append((x0+(x1-x0)*u,y0+.78*v,.03+.13*b**.5+.022*float(g.normal())+.030*b*cos(v*tau*(3 if x0<al else 2))))
        O.append(objet('planchet',vs,[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)],X.terreb,True))
        if etape: n=max(2,round((x1-x0)/.62)); O+=blocs('bordure',[((x0+(x1-x0)*(i+.5)/n,y,.07),((x1-x0)/n/2-.02,.055,.075),float(g.normal())*.05) for y in(y0-.035,y1+.035) for i in range(n)],X.grise,.4,.16)
        if etape and x0<al: O+=orge_b([(float(x)+U(-.03,.03),y0+.13+.26*q,.13) for x in np.arange(x0+.10,x1-.05,.115) for q in range(3)],{1:.16,2:.42,3:.66}[etape],X.blevert if etape<3 else X.blenoir,etape==3,{1:5,2:8,3:9}[etape])
        elif etape: O+=[o for q in(0,1) for x in np.arange(x0+.20+.17*q,x1-.12,.40) for o in champi_b((float(x)+U(-.03,.03),y0+.20+.38*q,.12),{1:.070,2:.125,3:.175}[etape]*U(.88,1.12))]
    if etape==0: O+=[x for x in __import__('chantier').piquets([(-s*.98,-s*.98),(s*.98,-s*.98),(s*.98,s*.98),(-s*.98,s*.98)])]
    q=s+.17; O+=cloture_os([(al-.55,-q),(-q,-q),(-q,q),(-.95,q)],.52,.95)+cloture_os([(al+.55,-q),(q,-q),(q,.65)],.52,.95)
    for k in(-1,1): O+=pile_pierre((al+k*.52,-q-.02,0),.36,.95,.30,.28,False,X.taillee)+crane_b((al+k*.52,-q-.02,1.10),.32,k*.12,.0,petit=True)
    if etape: O+=dalles_(lambda x,y:.95 if abs(x-al)<.22 else 0,al-.22,al+.22,-3.3,.95,.40)
    if etape:
        O+=ici(salle_m(.78,-1.42,1.42,1.32,1.02,.16,.26,tg=((.34,.52,.46,.40),),flanc_g=((.55,2.25,-.1,1.05),),g=91,crete=False,fleuron=''),(1.12,1.98,0),G)+[boite('nuit',.25,1.98,1.24,1.30,0,1.25,X.creux,0)]+ici(voussoirs([(-.80,0),(-.80,.85),(-.4,1.18),(.4,1.18),(.80,.85),(.80,0)],.13,.34,X.taillee,.24,.12),(1.12,1.20,.10))
        O+=foin_b((.70,1.02,0),.34,.42)+tonneau_b((1.78,.98,0),.19,.48)
        # l'épouvantail : un pendu en cape bleue
        O+=ici(troncs_('pieu',[((0,.12,0),(0,.12,2.05),.065,.055),((-.55,.10,1.52),(.55,.10,1.56),.045,.04)],X.mortbois)+gisant((0,0,.30),1.55,0,'pend')+ici(banniere_m(.72,1.15,False,92),(0,.13,1.62))+ici(banniere_m(.42,.80,False,93),(.0,-.10,1.40)),(1.30,-1.05,.10),.18)+ici(banniere_m(.50,.95,True,94),(2.72,1.98,1.45),G)
        if etape==3: O+=ici(wagon_b((0,0,0),0,[o for i in range(10) for o in champi_b((U(-.28,.28),U(-.42,.42),.74+.05*(i%3)),.15)]),(1.70,-3.25,0),G-.05)+sacs_b([(-1.55,-3.18,0,.40),(-1.98,-3.22,0,.36)])
    if etape==3: O+=gonfalon((-s-.10,s-.15,0),0,2.6,.62,1.5,95)+arbre_mort((-3.05,-.3,0),1.9,95,.09)
    O+=rochers([(-3.3,1.2,.20),(3.25,-.8,.17),(-1.2,-3.45,.15),(3.1,2.4,.22)],60)+ronces((3.25,.9,0),.9,3,96,e=.022)+ossements_sol([(-3.25,-1.5),(3.2,-1.9),(.35,-3.45),(-2.3,3.2)],60)
    return finit_m(O,r,159)
# ======== les chantiers
def chantier_m(c,etape):
    """les morts bâtissent en pierre : la fouille et ses piquets ; les murs à mi-hauteur sous l'échafaud ; le pignon monté, les fermes levées, l'ardoise qui monte"""
    from chantier import piquets
    graine(771+etape+int(c*10)); g=c>3; a=c; k=c/3.55; w,L_,cy=(1.85,3.05,.95) if g else (1.18,1.95,.55); h,f=(2.35,1.85) if g else (1.75,1.25); O=[]; so=.30; y0=cy-w; hm={0:0,1:.55,2:1.}[etape]*h
    O+=[boite('fouille',-L_-.35,L_+.35,cy-w-.35,cy+w+.35,-.02,.035,X.terrem,0)]; C=[(-L_,cy-w),(L_,cy-w),(L_,cy+w),(-L_,cy+w)]
    for i in range(4):
        A,B=C[i],C[(i+1)%4]; q=1. if etape or i in(1,2) else .55; B=(A[0]+(B[0]-A[0])*q,A[1]+(B[1]-A[1])*q); O+=mur_pierre(A,B,so,.25,.58,.30)
    if etape:
        dx=-L_*.28; lp,hp=(1.05,1.75) if g else (.78,1.30); og=ogive(lp,hp); hd=lambda x:so+hm*(1. if etape==2 else 1.0+.22*sin(x*1.9+1)-.16*(x>L_*.35))
        O+=mur_perce(-L_,L_,so,hd,((dx,so,og),),y0,.18)+ici(voussoirs(og,.18,.46,X.taillee,.25,.22),(dx,y0,so))+[o for x in((L_*.42,L_*.72) if g else (L_*.45,)) if etape==2 for o in baie(.36,.90,False,p=(x,y0-.18,so+.62))]
        O+=mur_pierre((L_,cy-w),(L_,cy+w),hm*(1 if etape==2 else .82),.18,.5,.33,so)+mur_pierre((L_,cy+w),(-L_,cy+w),hm*1.08 if etape<2 else hm,.18,.5,.33,so)+mur_pierre((-L_,cy+w),(-L_,cy-w),hm*(1 if etape==2 else .9),.18,.5,.33,so)
        for x,y in C: O+=pile_pierre((x,y,0),.56,so+hm*(1.05 if etape<2 else 1.02),.48,.35,False,X.taillee)
    if etape==2:
        zt=so+h; zf=zt+f; O+=ici(pignon_m(-w,w,zt+.05,f,-L_)+rampant(-w-.25,w+.25,zt-.08,f+.30,-L_+.10,.20,.38),(0,cy,0),G); n=6 if g else 4; e=.32; kz=f/w
        O+=madriers('chevron',[((x,cy+s*(w+e),zt-e*kz+.10),(x,cy,zf+.02),.12,.14,(0,s*kz,1)) for i in range(n+1) for x in[-L_+.15+(2*L_-.5)*i/n] for s in(-1,1)]+[((-L_-.1,cy+s*w*q,zf-(zf-zt)*q+.13),(L_-.1,cy+s*w*q,zf-(zf-zt)*q+.13),.11,.11) for s in(-1,1) for q in(.42,.80)]+[((-L_-.15,cy,zf+.08),(L_-.1,cy,zf+.08),.14,.15)],X.mortbois,.014)
        zb=zt-e*kz+.22; P=lambda s,x,q:(x,cy+s*(w+e)*(1-q),zb+(zf+.24-zb)*q); O+=ardoises(P(-1,-L_-.2,0),P(-1,L_*.18,0),P(-1,-L_*.28,.62),P(-1,-L_-.2,.62),g=61,dessous=False)+ardoises(P(-1,L_*.18,0),P(-1,L_-.05,0),P(-1,L_-.05,.26),P(-1,L_*.10,.26),g=62,dessous=False)+ardoises(P(1,L_-.05,0),P(1,-L_-.2,0),P(1,-L_-.2,1),P(1,L_-.05,1),g=63)
    if etape:   # l'échafaud d'os et de perches, l'échelle
        x0,x1=(L_*.12,L_*.98) if etape==2 else (L_*.05,L_*.95); hz=h*.62; X_=np.linspace(x0,x1,3 if g else 2); O+=[o for x in X_ for o in os_long((x,y0-1.0,-.05),(x+U(-.04,.04),y0-.98,hz+U(.65,.95)),.85,'femur',x)]+troncs_('perche',[((x,y0-1.16,hz),(x,y0+.02,hz),.045,.042) for x in X_]+[((x0-.18,y0-1.03,hz+.58),(x1+.18,y0-1.03,hz+.56),.040,.036)],X.mortbois)
        O+=madriers('plk',[((x0-.24+U(-.08,.08),y0-.88+.21*i,hz+.07),(x1+.22+U(-.08,.08),y0-.88+.21*i,hz+.07),.19,.05) for i in range(3)],X.boisc2,.008)+[o for x in X_ for o in liens((x,y0-1.0,hz),.075,3)]+echelle_b((x0+(x1-x0)*.36,y0-1.80,0),(x0+(x1-x0)*.36,y0-1.08,hz+.42),.40)
    # les réserves : blocs taillés, planches, os, terre remuée
    O+=blocs('reserve',[((-a*.80+.46*(i%4)*k+(.2 if z else 0),-a*1.02-.40*(i//4)*k,.15+.28*z),(.21*k,.18*k,.14),U(-.12,.12)) for z,m in enumerate(((8,7,5)[etape],(5,3,2)[etape])) for i in range(m)],X.taillee,.22,.10)+pile_planches_b((a*.42,-a*1.18,0),.06,1.7*k+.15)+(tas_os((a*1.08,-a*.38,0),.05,1.35*k+.2,3,.115) if etape<2 or g else [])
    O+=[rond('motte',(x*a,y*a,-.03),[(.62*k,0),(.50*k,.16*k),(.26*k,.32*k),(.001,.38*k)],X.terrem,14) for x,y in(((-1.05,-.35),(-1.12,.15),(1.12,.42)) if etape==0 else ((-1.14,.05),))]+(fosse((a*.55,-a*.55,0),.1,3) if etape==0 and g else [])
    r=5.30 if g else 3.62; O+=gonfalon((-a*1.05,-a*1.0,0),-.1,2.3 if g else 1.9,.56,1.35 if g else 1.05,97+etape)+rochers([(r*.88*cos(t),r*.88*sin(t),.17+.06*q) for q,t in enumerate((-1.60,-.12,2.95,1.2))],61+etape)+tombe((r*.80*cos(.25),r*.80*sin(.25),0),-.2,.70,'ogive',-.1)+ronces((r*.84*cos(2.4),r*.84*sin(2.4),0),1.3*k+.3,4,98+etape)+ossements_sol([(r*.72*cos(t),r*.72*sin(t)) for t in(-2.3,-1.05,-.45)],61+etape)
    if etape==0: O+=piquets([(-a*.98,-a*.55),(a*.98,-a*.55),(a*.98,a*.98),(-a*.98,a*.98)])
    return finit_m(O,r,160+etape+(0 if g else 5))
MB.PLANS_MORTS|={'caserne':(avec(caserne),17.0,16.0,7.2,10.4),'archerie':(avec(archerie),17.0,15.4,7.2,9.8),'ecurie':(avec(ecurie),17.0,15.4,7.2,9.8),'atelier-siege':(avec(atelier_siege),17.0,16.0,7.2,10.4),'temple':(avec(temple),17.4,16.2,7.4,10.6),
 'moulin':(avec(moulin),*P2),'camp-bucherons':(avec(camp_bucherons),*P2),'camp-mineurs':(avec(camp_mineurs),*P2),'ferme':(avec(ferme),*P2),**{f'chantier-grand-{e}':(avec(chantier_m,c=3.55,etape=e),15.4,11.6,7.2,6.2) for e in range(3)},**{f'chantier-petit-{e}':(avec(chantier_m,c=2.25,etape=e),11.0,9.4,5.2,5.0) for e in range(3)},
 **{f'champ-{e}':(avec(ferme,etape=e),*P2) for e in range(3)}}
if __name__=='__main__' and sys.argv[1:]==['os']: refait_cheval()
