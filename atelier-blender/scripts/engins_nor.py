# engins_nor.py : les engins des Nordiques. Le bélier à tête de loup (gueule ouverte au bout du tronc, toit de bardeaux sous la neige, têtes de dragon aux pignons)
# et la catapulte de givre (bras lié de cordes, bloc de glace dans la cuillère). Les charpentes et les gestes sont ceux d'engins.py ; bois, boucliers, bannières et neige, ceux du village (boreens_outils.py).
import engins as E, os, sys, subprocess, numpy as np
from engins import *
from engins_gestes import GESTES
from engins_soleil import remplace
import boreens_outils as BO, boreens_corps as BK
def mat_nor():
    matieres_engins(); av={k:v for k,v in vars(X).items()}; BO.matieres_bor(); X.chene_=X.brun; X.sombre=X.sombre_; X.clair_=X.boisc2; X.bronze=X.fer; X.ferb=X.fer; X.dore=X.ferclair; X.cordage=m_uni('cordage-n',(.20,.135,.075),.9,0,.35,30); X.cuir_e=av['cuir_e']; X.pierre_e=X.glace_e=glace_e(); X.coussin=varie(m_uni('coussin-n',(.013,.052,.255),.9,0,.3,9),.12); X.nuit=av['nuit']; X.cuir=X.cuir_e; X.equipe=[X.drap,X.bleui,X.coussin]
    X.ferloup=m_uni('ferloup',(.085,.088,.100),.40,1,.45,9); X.oeilfeu=m_uni('oeilfeu',(1.,.42,.04),.3,0,.1); q=X.oeilfeu.node_tree.nodes['Principled BSDF']; q.inputs['Emission Color'].default_value=(1.,.36,.03,1); q.inputs['Emission Strength'].default_value=1.6
def glace_e(c=(.130,.330,.470)):
    """un bloc de glace : bleu au cœur, fissuré, les arêtes givrées"""
    m,t,p=nt('glace-e'); q=lambda f:tuple(min(1,x*f) for x in c); n=bruit(t,4,5).outputs[0]; k=ramp(t,n,[(.28,q(.52)),(.48,c),(.66,q(1.4)),(.84,(.52,.70,.80))]); k=mixc(t,BO._calc(t,'MULTIPLY',BO._arete(t,.030),plage(t,n,.3,.6,.5,1)),k,(.62,.80,.90)); k=mixc(t,plage(t,BO._haut(t),.45,1.,0,.45),k,(.50,.60,.68)); L(t,k,p.inputs['Base Color']); p.inputs['Roughness'].default_value=.28; L(t,k,p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=.04; bosse(t,p,n,.5,.03); return m
def ecu_n(p,r,a,pen=0): return lot(BO.bouclier_b(p,r*1.12,a,-pen,int(abs(p[1])*10)%2))
def ban_n(p,l,h,a=0,vent=0.,phase=0.): return lot(ici(BO.banniere_b(l*1.10,h,True,1),p,a))
def epi_n(p,h=.42): return []
def toit_n(A,B,C,D,*_a,**_k): return BO.bardeaux(A,B,C,D,.165,.255,ep=.045)+BO.neige_pan(A,B,C,D,.26,.075,int(abs(A[0])*7+(A[0]>0)*5),.045,.085)
def loup_():
    """la tête : celle de la dépouille d'ours, affinée, le museau allongé, le front bas"""
    f=f'{BK.CC.S}/perso/gueule.npz'
    if not os.path.exists(f): subprocess.check_call([sys.executable,BK.__file__,'gueule'])
    return np.load(f)
def tete_loup(s=1.):
    """la tête de loup au bout de la poutre, gueule ouverte, vers -Y : fer noir martelé, crocs, yeux de braise, crinière de lames"""
    d=loup_(); P,F,g=d['P'].astype(float),d['F'],d['g']; H=BK.tete_(BK.OURS); J=BK.ouvre_; h0,h1=np.array(H(0.)),np.array(H(1.)); ax=(h1-h0)/np.linalg.norm(h1-h0); up=np.array([-ax[1],ax[0]]); up=up if up[1]>0 else -up; L_=np.linalg.norm(h1-h0); k=1.36
    def W(x,s_,z):   # (écart, avant, hauteur) de l'ours -> la poutre
        q=np.stack([np.asarray(s_)-h0[0],np.asarray(z)-h0[1]],-1); u,v=q@ax,q@up; t=u/L_; fin=1-.30*np.clip((t-.30)/.35,0,1); lon=np.where(t>.42,(t-.42)*.26*L_,0); v=np.where(v>0,v*(1-.16*np.clip((t-.05)/.4,0,1)),v*.96)
        return np.stack([np.asarray(x)*.80*fin*k,-(u+lon)*k,(v+.02)*k],-1)
    Q=W(P[:,0],-P[:,1],P[:,2]); gf=g[F].mean(1); t_=((np.stack([-P[:,1],P[:,2]],1)-h0)@ax)/L_; keep=t_[F].mean(1)>-.10; O=[]
    w=lambda q,x=0.:V(tuple(W(x,q[0],q[1]))); objs=[('tetl',keep&(gf>.0075),X.ferloup),('gul',keep&(gf<=.0085),m_('gueule-f',(.050,.012,.010),.5))]
    for n,ok,m in objs: o=objet(n,[tuple(q) for q in Q],[tuple(map(int,f)) for f in F[ok]],m); BO._net(o); O.append(o)
    cone=lambda p,v,l,r,m=X.osse:tube('croc',[p-v*l*.10,p+v*l*.5,p+v*l],lambda u:r*(1-u)**.75+.001,m,res=3)
    dn=V((0,-.10,-1)).normalized(); hu=V((0,-.45,.90)).normalized()
    for c in(-1,1):
        O+=[cone(w(H(.900,-.078),c*.046),dn,.150,.026),cone(w(H(.975,-.066),c*.026),dn,.060,.014),cone(w(H(.985,-.064),c*.009),dn,.052,.013)]+[cone(w(H(t,-.080),c*(.080-.08*(t-.56))),dn,.052,.021) for t in(.56,.64,.72,.79)]
        O+=[cone(w(J((.885,-.092)),c*.040),hu,.120,.022),cone(w(J((.935,-.088)),c*.018),hu,.050,.013)]+[cone(w(J((t,-.104)),c*x),hu,.046,.019) for t,x in((.52,.066),(.60,.062),(.68,.057),(.75,.052))]
        e=w(H(.476,.036),c*.122); O+=spheres([tuple(e)],.034,X.oeilfeu,3)+[tube('arc',[w(H(.476+.075*a,.036+.052-.030*max(a,0)),c*(.128-.030*max(a,0))) for a in np.linspace(-1,1.3,9)],lambda u:.024*sin(pi*min(1,.1+.9*u))**.6+.004,X.ferloup,res=3)]
        b=w(H(.10,.150),c*.100); v=V((c*.24,.30,1)).normalized(); f_=V((c*.55,-.80,.1)).normalized(); f_=(f_-v*f_.dot(v)).normalized(); x_=v.cross(f_); n=9; vs=[];fs=[]   # l'oreille dressée, creuse
        for i in range(n+1):
            u=i/n; r=.105*(1-u)**.80+.004
            for j in range(9): a=-1.9+3.8*j/8; vs.append(tuple(b-v*.05+v*.34*u-f_*(r*cos(a)*.62)+x_*(r*sin(a))))
        fs=[(i*9+j,i*9+j+1,i*9+j+10,i*9+j+9) for i in range(n) for j in range(8)]; o=objet('orl',vs,fs,X.ferloup); q=o.modifiers.new('e','SOLIDIFY'); q.thickness=.022; O.append(o)
    # la crinière : des lames de fer couchées vers l'arrière, trois rangs qui se recouvrent, et le collier qui serre la poutre
    c0=w(H(.02),0.)
    for r_,(y,ra,nb,lo) in enumerate(((.05,.290,15,.30),(-.10,.262,13,.30),(-.21,.235,9,.24))):
        for i in range(nb):
            a=(-2.30+4.60*(i+.5*(r_%2)*0+.5)/nb); u=V((sin(a),0,cos(a))); p=V((0,y,.02))+V((u.x*ra*.92,0,u.z*ra)); v=(V((0,1,0))+u*.34).normalized(); s_=v.cross(u).normalized(); la=.062; vs=[]
            for t,h in((0,.55),(.30,1.),(.65,.72),(1.,.02)): q=p+v*lo*t+u*(.05*sin(pi*t)); vs+=[tuple(q-s_*la*h),tuple(q+u*.020*h),tuple(q+s_*la*h),tuple(q-u*.012)]
            O.append(objet('lam',vs,[(4*j+k_,4*j+(k_+1)%4,4*j+4+(k_+1)%4,4*j+4+k_) for j in range(3) for k_ in range(4)]+[(3,2,1,0),(12,13,14,15)],X.ferloup if i%2 else X.ferclair,False))
    q=[rond('col',(0,0,0),[(.150,0),(.285,.004),(.300,.030),(.300,.115),(.285,.140),(.150,.145)],X.sculpte,32)]; q[0].matrix_basis=M.Translation((0,.085,.012))@M.Rotation(-pi/2,4,'X')@q[0].matrix_basis; O+=q+[tube('enl',[V((.306*cos(a),.157+.034*sin(6*a+f),.012+.306*sin(a))) for a in np.linspace(0,tau,120)],.0115,X.taille,res=2) for f in(0,pi)]
    return ici(O,(0,-.06,-.02),0,s*.86)
_M={}
def m_(nom,c,r=.6):
    if nom not in _M: _M[nom]=m_uni(nom,c,r,0,.3,9)
    return _M[nom]
def tresse_long(x,y0,y1,z,s): return BO.tresse((x,y0,z),(x,y1,z),(s,0,0),.115,3,.42)
def belier_loup():
    O,an=remplace(E.belier,ecu=ecu_n,banniere_=ban_n,tete_belier=tete_loup,pan_tuiles=toit_n,epi=epi_n); xs,Y0,Y1,zb,zt=.62,-1.50,1.50,.52,1.68; f=zt+.78; q=xs+.34; e=zt-.015
    # les rives croisées au pignon, coiffées de têtes de dragon ; la neige sur le faîte ; des tresses sculptées sur les longerons et les sablières
    for y,a in((Y0-.30,0),(Y1+.30,pi)):
        n=(0,-1,0) if a==0 else (0,1,0)
        for s in(-1,1): O+=lot(BO.planche_sculptee((s*(q+.10),y,e-.09),(-s*.10,y+s*.012,f+.13),.170,.060,n,2,.36,.10))
        O+=lot(BO.dragon((0,y+(.10 if a==0 else -.10),f+.02),.52,a,True,0.,False))
    O+=BO.neige_fil([(0,Y0+.10,f+.075),(0,0,f+.075),(0,Y1-.10,f+.075)],.17,.055,.75,4)
    for s in(-1,1): O+=tresse_long(s*(xs+.098),Y0+.02,Y1-.02,zb,s)
    # des peaux jetées sur les flancs, entre les boucliers
    def anime(g,x,m): return remplace(lambda:an(g,x,m),tete_belier=tete_loup)
    return O,anime
def bloc_glace(p,r,g=0):
    """un bloc de glace taillé à la hache, hérissé de deux éclats"""
    rnd=random.Random(g); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=r)
    for v in bm.verts: v.co*=1+rnd.uniform(-.16,.13); v.co=V([round(c/(r*.62))*r*.62*.35+c*.65 for c in v.co])
    me=bpy.data.meshes.new('blg'); bm.to_mesh(me); bm.free(); me.materials.append(X.glace_e); o=bpy.data.objects.new('blg',me); bpy.context.collection.objects.link(o); O=[o]
    for i in range(6):
        d=V((rnd.uniform(-1,1),rnd.uniform(-1,1),rnd.uniform(-.1,1))).normalized(); x=d.orthogonal().normalized(); y=d.cross(x); l=r*rnd.uniform(1.25,1.75); w=r*rnd.uniform(.20,.32); vs=[tuple(d*r*.5+x*w*cos(tau*j/5)+y*w*sin(tau*j/5)) for j in range(5)]+[tuple(d*(r*.5+(l-r*.5)*.55)+x*w*.8*cos(tau*j/5)+y*w*.8*sin(tau*j/5)) for j in range(5)]+[tuple(d*l)]; O.append(objet('ecl',vs,[(j,(j+1)%5,5+(j+1)%5,5+j) for j in range(5)]+[(5+j,5+(j+1)%5,10) for j in range(5)],X.glace_e,False))
    return ici(O,tuple(p))
def catapulte_givre():
    sp=E.spheres
    def boules(P,r,m=None,n=2):   # chaque boulet devient un bloc de glace
        if m is X.pierre_e: return [o for i,p in enumerate(P) for o in lot(bloc_glace(p,r*1.02,i+3))]
        return sp(P,r,m,n)
    O,an=remplace(E.catapulte,ecu=ecu_n,banniere_=ban_n,epi=epi_n,spheres=boules); xs,Y0,Y1,zb,yp,zt=.52,-1.30,1.42,.56,-.42,1.72
    for s in(-1,1):
        O+=lot(BO.dragon((s*xs,yp+.02,zt+.05),.42,0,True,0.,False))+tresse_long(s*(xs+.098),Y0+.02,Y1-.02,zb,s)
        O+=BO.glacons([((s*xs+U(-.10,.10),yp+U(-.10,.10),zt-.26),U(.08,.17)) for _ in range(4)])+BO.glacons([(((i-4)*.11,yp-.10,zt-.25),U(.06,.16)) for i in range(9)] if s>0 else [])
        O+=BO.neige_fil([(s*xs,Y0-.06,zb+.135),(s*xs,yp-.20,zb+.135)],.17,.045,.6,3+s)+BO.neige_fil([(s*xs,.10,zb+.135),(s*xs,Y1,zb+.135)],.17,.045,.6,7+s)
    O+=BO.neige_fil([(-xs+.10,yp-.02,zt-.012),(0,yp-.02,zt-.012),(xs-.10,yp-.02,zt-.012)],.17,.055,.8,2)
    # le bras : des cordes le serrent, le froid l'a pris
    def anime(g,x,m):
        A=remplace(lambda:an(g,x,m),spheres=boules); br=m['bras']; a=V((0,yp+.02,zb+.16)); d=V((0,cos(br),sin(br))); n=V((0,-sin(br),cos(br))); Q=[]
        for t0 in(.36,.95,1.22): w=.072-.010*t0; h=.104-.030*t0; Q.append(tube('lbr',[a+d*(t0+.16*i/40)+V((1,0,0))*w*cos(tau*i/8)*1.15+n*h*sin(tau*i/8)*1.12 for i in range(41)],.0125,X.cordage,res=2))
        return A+Q
    return O,anime
POUR=dict([('nor-belier',dict(f=belier_loup,base='belier',ech=.90,cadre=(780,680,390,430),gestes=GESTES['belier'],mat=mat_nor)),('nor-catapulte',dict(f=catapulte_givre,base='catapulte',cadre=(620,660,310,430),gestes=GESTES['catapulte'],mat=mat_nor))])
