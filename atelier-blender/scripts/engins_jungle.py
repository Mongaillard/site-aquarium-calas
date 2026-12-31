# engins_jungle.py : les engins des Océlans, d'après l'image de référence. Le bélier : une hutte de palmes sur quatre roues pleines, des nattes tressées aux flancs, et au bout du tronc une tête de jaguar en pierre.
# La catapulte : un chevalet de bambous liés de cordes, un bras de trois bambous, une corbeille d'osier, et le bloc de pierre à visage qui pend du bras. Gestes d'engins.py.
import os,sys,numpy as np
import engins as E
from engins import *
from engins_gestes import GESTES
import tenues as TN,engins_samourais as ES
from engins_samourais import grille,bambous,ligature,nz,A3,exp_,remplace_
FIN=os.environ.get('PORTRAIT')=='1'; rad=math.radians
# ---- matières
def bambou_j():
    """le bambou : miel doré, verdi par endroits, un anneau clair sous chaque nœud sombre, des fibres en long"""
    from morts_matieres import math_
    m,t,p=nt('bambou-j'); N=t.nodes.new; a=N('ShaderNodeAttribute'); a.attribute_name='noeud'; f=math_(t,'FRACT',a.outputs['Fac']); n=bruit(t,5.,5); k=ramp(t,n.outputs[0],[(.28,(.150,.082,.013)),(.50,(.315,.178,.032)),(.74,(.440,.270,.062))]); k=mixc(t,plage(t,bruit(t,1.7,3).outputs[0],.52,.72,0,.55),k,(.150,.150,.022)); k=mixc(t,ramp(t,f,[(0,(.85,)*3),(.035,(.8,)*3),(.06,(0,)*3),(.93,(0,)*3),(1.,(.7,)*3)]),k,(.060,.030,.010)); k=mixc(t,ramp(t,f,[(0,(0,)*3),(.05,(0,)*3),(.09,(.55,)*3),(.15,(0,)*3)]),k,(.46,.32,.11)); k=mixc(t,plage(t,bruit(t,34.,4).outputs[0],.56,.72,0,.45),k,(.120,.065,.018)); L(t,creuse(t,k,.05,.65,(.05,.024,.010)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.44; p.inputs['Coat Weight'].default_value=.08; return m
def mat_jungle():
    matieres_engins(); av=TN.repos_
    def objet_coord(t):      # le grain suit la pièce ; chaque pièce a le sien
        c=t.nodes.new('ShaderNodeTexCoord'); i=t.nodes.new('ShaderNodeObjectInfo'); v=t.nodes.new('ShaderNodeVectorMath'); v.operation='SCALE'; v.inputs[0].default_value=(7.3,4.1,2.7); L(t,i.outputs['Random'],v.inputs['Scale']); a=t.nodes.new('ShaderNodeVectorMath'); a.operation='ADD'; L(t,c.outputs['Object'],a.inputs[0]); L(t,v.outputs[0],a.inputs[1]); return a.outputs[0]
    import jungle as J,poils_jungle as PJ,samourais as SA,jungle_ouvriers as JO,jungle_gardien as JG
    L_=[J,PJ,SA,JO,JG]; av_=[(m,m.repos_) for m in L_ if hasattr(m,'repos_')]
    def tisse(nom,f,r,sale): return J.tisse_(nom,f,r,.86,.0050,sale)
    X.natte=tisse('natte-e','jun-natte-e',True,.25); X.tenture=tisse('tenture-e','jun-tenture-e',False,.22); X.tenture_s=tisse('tenture-s','jun-tenture-s',False,.22); X.frise=tisse('frise-e','jun-frise-e',True,.22)
    B=SA.BLEU_S if not FIN else(.0095,.030,.20)
    X.palmes=[JO.feuille_m('palme_%d'%i,c,d) for i,(c,d) in enumerate((((.100,.145,.020),(.170,.185,.050)),((.180,.205,.036),(.240,.230,.075)),((.050,.092,.013),(.100,.125,.028)),((.265,.225,.060),(.300,.245,.095))))]; X.feu_=JO.feuille_m('liane_f',(.060,.150,.020),(.075,.150,.030)); X.pl_r=J.plume_m('plume_re',(.36,.012,.018)); X.pl_v=J.plume_m('plume_ve',(.010,.085,.030)); X.pl_b=J.plume_m('plume_be',tuple(x*1.25 for x in B)); X.ruine=JG.ruine('ruine-e')
    TN.repos_=objet_coord; [setattr(m,'repos_',objet_coord) for m,_ in av_]
    try:
        X.bj=TN.bois_('bois-je',(.175,.078,.034),.78,.55); X.bjs=TN.bois_('bois-js',(.098,.044,.020),.80,.55); X.bjc=TN.bois_('bois-jc',(.255,.128,.056),.74,.50); X.tronc=TN.bois_('tronc-je',(.150,.070,.032),.82,.60); X.corde_=SA.fil_('corde_je',(.400,.200,.050)); X.cordn=SA.fil_('corde_jn',(.200,.105,.034)); X.jade=PJ.jade_(); X.bleu_=SA.fil_('cordon_je',tuple(x*1.5 for x in B)); X.frg=SA.fil_('frange_je',(.62,.46,.22)); X.osier=TN.cuir_('osier_je',(.200,.092,.032),.72,.55)
    finally: TN.repos_=av; [setattr(m,'repos_',f) for m,f in av_]
    X.bamb=bambou_j(); X.cordage=X.corde_; X.chene_=X.bj; X.sombre=X.bjs; X.clair_=X.bjc; X.equipe=list(X.equipe)+[X.tenture,X.frise,X.pl_b,X.bleu_]
# ---- petites pièces
def repere(a,b):
    """le repère d'une poutre, comme engins.poutre : le sens, la largeur, la hauteur"""
    a,b=A3(*a),A3(*b); z=nz(b-a); u=A3(0,0,1) if abs(z[2])<.95 else A3(0,1,0); x=nz(np.cross(u,z)) if abs(z[2])<.95 else A3(1,0,0); return z,x,np.cross(z,x)
def lien(a,b,t,lx,ly=None,l=.12,e=.0135,mat=None,g=None):
    """une corde serrée en tours autour d'une pièce équarrie (demi-largeur lx, demi-hauteur ly), à la fraction t"""
    ly=ly or lx; z,x,y=repere(a,b); c=A3(*a)+(A3(*b)-A3(*a))*t; n=max(2,int(l/(e*1.72))); m=16; P=[]; R=np.random.default_rng(int(abs(c@[131,71,37])*100)%9999 if g is None else g); w=R.normal(0,.10,n+1)
    for i in range(n*m+1): q=tau*i/m; k=i/m; co,si=cos(q),sin(q); f=(abs(co)**5+abs(si)**5)**(-.2); f=min(f,1.27); P.append(tuple(c+z*(-l/2+l*k/n+.35*e*w[int(k)]*sin(q))+x*co*f*(lx+e*.55)+y*si*f*(ly+e*.55)))
    return [tube('lie',P,e,mat or X.corde_,res=2)]
def pilier(a,b,l,mat=None,graine_=1,h=None):
    """une pièce de bois à peine équarrie : elle ondule, ses arêtes sont usées, des fentes la barrent"""
    z,x,y=repere(a,b); a=A3(*a); H=float(np.linalg.norm(A3(*b)-a)); h=h or l; R=np.random.default_rng(graine_); n=max(4,int(H/.075)); m=16; K=np.linspace(0,1,n+1); ox=np.interp(K,np.linspace(0,1,5),R.normal(0,l*.05,5)); oy=np.interp(K,np.linspace(0,1,5),R.normal(0,l*.05,5)); gr=1+R.normal(0,.028,n+1); vs=[]
    for i in range(n+1):
        for j in range(m): q=tau*(j+.5)/m; co,si=cos(q),sin(q); f=(abs(co)**7+abs(si)**7)**(-1/7); vs.append((ox[i]+co*f*l*gr[i],oy[i]+si*f*h*gr[i],K[i]*H))
    fs=[(i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j) for i in range(n) for j in range(m)]+[tuple(range(m))[::-1],tuple(n*m+j for j in range(m))]; o=objet('pil',vs,fs,mat or X.bj); o.data.shade_auto_smooth(angle=.62) if hasattr(o.data,'shade_auto_smooth') else None
    o.matrix_basis=M(((x[0],y[0],z[0],a[0]),(x[1],y[1],z[1],a[1]),(x[2],y[2],z[2],a[2]),(0,0,0,1))); return o
def roue_j(r,g,cote,l=.078):
    """une roue pleine : cinq planches côte à côte, deux clefs de bois qui les tiennent, un gros moyeu"""
    O=[]; n=5; w=2*r/n
    for k in range(n):
        y0,y1=-r+k*w+.0045,-r+(k+1)*w-.0045; m=9; P=[(y,(max(r*r-y*y,0))**.5) for y in np.linspace(y0,y1,m)]; C=[(y,max(z,.012)) for y,z in P]+[(y,-max(z,.012)) for y,z in P[::-1]]; q=len(C); e=l*(1-.05*(k%2)); vs=[(-e,y,z) for y,z in C]+[(e,y,z) for y,z in C]
        O.append(biseaute('pla',vs,[tuple(range(q))[::-1],tuple(range(q,2*q))]+[(i,(i+1)%q,q+(i+1)%q,q+i) for i in range(q)],X.bjs if k%2 else X.bj,.007))
    for s in(-1,1): O.append(boite('cle',cote*l-.014,cote*l+.014,-r*.80,r*.80,s*r*.46-r*.075,s*r*.46+r*.075,X.bjs,.008))
    mo=[rond('moy',(0,0,0),[(.001,-l*1.2),(r*.30,-l*1.2),(r*.31,l*1.05),(r*.285,l*1.28),(r*.18,l*1.32),(r*.175,l*2.3),(r*.155,l*2.55),(.001,l*2.6)],X.bjc,20)]
    for o in mo: o.matrix_basis=M.Rotation(cote*pi/2,4,'Y')@o.matrix_basis
    O+=mo
    for o in O: o.matrix_basis=M.Rotation(g,4,'X')@o.matrix_basis
    return O
def essieux_j(L_,xr,r,g): return remplace_(lambda:essieux(L_,xr,r,g),roue_=roue_j)
def pierre_(nom,pas=None):
    """une pierre sculptée (pierres_jungle.py) : l'avant vers -Y, l'origine au milieu"""
    import pierres_jungle as PJ; from jungle_taille import attribut
    q=PJ.pose(nom,pas); P=q['P']*[1,-1,1]; o=objet('roc',P.tolist(),[tuple(int(i) for i in f[::-1]) for f in q['F']],X.ruine); o.data.attributes.new('repos','FLOAT_VECTOR','POINT').data.foreach_set('vector',P.astype('f4').ravel()); c=o.data.color_attributes.new('robe','FLOAT_COLOR','POINT'); c.data.foreach_set('color',np.c_[q['C'],np.ones(len(P))].astype('f4').ravel()); attribut(o,'jade',q['jade']); attribut(o,'mousse',q['mousse']); return o
def frange_e(P,l,mat=None,e=.0085,graine_=1):
    """des mèches qui pendent d'une ligne de points"""
    P=np.array(P,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=max(4,int(s[-1]/(e*1.75))); Q=np.stack([np.interp(np.linspace(0,s[-1],n),s,P[:,k]) for k in range(3)],1); R=np.random.default_rng(graine_); vs=[];fs=[]
    for p in Q:
        h=l*R.uniform(.82,1.10); d=R.normal(0,.010,2); b=len(vs)
        for t,w in((0,1),(.35,1.15),(.8,1.05),(1,.35)): vs+=[tuple(p+[d[0]*t*t+e*.62*w*cos(a),d[1]*t*t+e*.62*w*sin(a),.004-h*t]) for a in(0,tau/4,tau/2,3*tau/4)]
        fs+=[(b+4*i+j,b+4*i+(j+1)%4,b+4*i+4+(j+1)%4,b+4*i+4+j) for i in range(3) for j in range(4)]+[(b+15,b+14,b+13,b+12)]
    return objet('frg',vs,fs,mat or X.frg)
def tapis_(p,larg,l0,l1,r,a,g=1):
    """la tenture jetée sur une poutre : elle passe par-dessus (rayon r), pend devant de l0 et derrière de l1 ; a : son cap"""
    Lg=l0+pi*r+l1; R=np.random.default_rng(g); ph=R.uniform(0,6)
    def f(u,v):
        s=v*Lg; x=(u-.5)*larg
        if s<l1: y,z=r,-(l1-s)
        elif s<l1+pi*r: q=(s-l1)/r; y,z=r*cos(q),r*sin(q)
        else: y,z=-r,-(s-l1-pi*r)
        k=max(0,-z)/max(l0,.01); return A3(x*(1+.02*k),y+(-1 if y<0 else 1)*(.012*k+.010*k*sin(u*9+ph)),z+.010*k*sin(u*5+ph))
    va=(l1+pi*r*.5)/Lg; o=grille('tap',f,22,34,X.tenture,lambda u,v:(u,1-(v-va)/(1-va)*.995 if v>va else 1-(va-v)/(va)*.6),ep=.016); return ici([o,frange_e([tuple(f(i/20,1)) for i in range(21)],.085,graine_=g)],tuple(p),a)
def touffe(p,k=1.,g=1,n=3):
    """un gland de plumes : le nœud rouge, les barbes bleues du camp, les longues pointes rouges"""
    import jungle as J; R=np.random.default_rng(g); O=[tube('tcl',[(0,0,.055),(0,0,-.02)],.0075,X.cordn,res=1),*spheres([(0,0,-.018)],.018*k,X.pl_r,2)]; B_,V_,R_=[],[],[]
    for i in range(n):
        q=tau*i/n+R.uniform(0,1); d=A3(cos(q)*.13,sin(q)*.13,-1); fa=A3(cos(q),sin(q),.1); R_.append(((0,0,-.090*k),d*[1.2,1.2,1],fa,.205*k*R.uniform(.9,1.1),.026*k,.03)); B_.append(((0,0,-.022*k),d,fa,.155*k*R.uniform(.9,1.1),.027*k,.03))
    return ici(O+[J.plumes('tfr',R_,X.pl_r,g,pointue=True),J.plumes('tfb',B_,X.pl_b,g+1,pointue=True)],tuple(p))
def disque(c,n,r,e=.030):
    """un disque de jade gravé : le jonc, la gorge, les perles, le bouton"""
    q=[rond('jad',(0,0,0),[(.001,-e),(r,-e),(r,0),(r*.96,.012),(r*.84,.014),(r*.78,.002),(r*.56,.002),(r*.52,.012),(r*.40,.013),(r*.35,.003),(r*.22,.004),(r*.17,.016),(.001,.021)],X.jade,30)]+perle(spheres([(r*.67*cos(tau*i/10),r*.67*sin(tau*i/10),.004) for i in range(10)],r*.075,X.jade,2)); T=M.Translation(V(tuple(c)))@V((0,0,1)).rotation_difference(V(tuple(n))).to_matrix().to_4x4()
    for o in q: o.matrix_basis=T@o.matrix_basis
    return q
def tour_corde(c,r,e,n,axe,y0=0.,mat=None):
    """des tours de grosse corde côte à côte autour d'un cylindre d'axe donné"""
    z=nz(axe); u=nz(np.cross(z,(1.,0,0) if abs(z[0])<.8 else(0,1.,0))); w=np.cross(z,u); c=A3(*c); return tube('tco',[tuple(c+z*(y0+e*1.80*i/20)+(u*cos(tau*i/20)+w*sin(tau*i/20))*(r+e*.7+.004*sin(i*.7))) for i in range(20*n+1)],e,mat or X.corde_,res=3)
# ---- le bélier
QX,EZ,FZ,YE=.95,1.92,2.64,1.52
def toit_j(s,y,t,d=0.):
    """un point de la hutte : s le côté, y le long du faîte, t de l'égout (0) au faîte (1)"""
    k=max(t,-.3); z=EZ+(FZ-EZ)*(1.06*k-.06*k*k if k>0 else k*1.5)-.055*(1-(y/YE)**2)*max(0,k)+.03*sin(y*2.3); return A3(s*QX*(1-t),y,z)+nz((s*(FZ-EZ),0,QX))*d
def palmes(L_,g):
    """les palmes, chacune de l'un des quatre verts"""
    import jungle as J; R=np.random.default_rng(g); q=R.choice(4,len(L_),p=(.40,.32,.18,.10)); O=[J.plumes('plm',[p for p,k in zip(L_,q) if k==i],X.palmes[i],g+i,pointue='feuille') for i in range(4) if (q==i).any()]
    for o in O: o['calme']=1
    return O
def toit_palmes():
    R=np.random.default_rng(8); O=[]
    for s in(-1,1):
        so=[grille('chm',lambda u,v:toit_j(s,(u*2-1)*(YE-.10)*s,v,-.02),20,8,X.palmes[2]),grille('chd',lambda u,v:toit_j(s,(u*2-1)*(YE-.10),v,-.05),20,8,X.palmes[3])]; L_=[]
        for k in range(11):
            t=.035+.092*k; n=int(2*YE/.082)
            for i in range(n):
                y=-YE+.03+(2*YE-.06)*(i+R.uniform(.1,.9))/n; tt=t+R.uniform(-.035,.035); p=toit_j(s,y,tt,.014+.0022*k+R.uniform(0,.012)); a=nz(toit_j(s,y,tt-.12)-toit_j(s,y,tt)); no=nz((s*(FZ-EZ),0,QX)); w=max(0,(abs(y)-YE+.52)/.52)**1.5; sg=1 if y>0 else -1; d=nz(a+A3(0,1,0)*(sg*w*1.05+R.normal(0,.20))+no*R.uniform(.05,.20)); L_.append((tuple(p),tuple(d),tuple(no),(R.uniform(.44,.62) if k>1 else R.uniform(.34,.46))*(1-.10*w),R.uniform(.027,.039),(-.14-R.uniform(0,.14)-(.10 if k<2 else 0),R.normal(0,.09))))
        O+=lot(so+palmes(L_,20+s))
    for k in(-1,1):      # les croupes : les palmes du bout du faîte retombent en éventail sur le pignon
        L_=[]
        for r in range(4):
            for i in range(17):
                q=(i+.5)/17*2-1; x=q*(.10+.17*r)*1.35; t=1-abs(x)/QX; p=toit_j(1 if x>0 else -1,k*(YE-.10+.02*r),t,.03)+A3(0,0,.015*(3-r)); d=nz((q*1.15+R.normal(0,.09),k*(.95-.10*r),-.62-.14*r)); L_.append((tuple(p),tuple(d),(0,k*.55,.85),R.uniform(.40,.54)-.045*r,R.uniform(.027,.038),(-.22-R.uniform(0,.14),R.normal(0,.05))))
        O+=lot(palmes(L_,40+k))
    # le faîte : l'étoffe du camp posée dessus, sa corde, les plumes aux deux bouts
    import jungle as J
    def f(u,v): y=(u*2-1)*(YE-.30); w=(v*2-1); s=1 if w>0 else -1; q=toit_j(s,y,1-abs(w)*.235); return q+A3(0,0,.085-.050*(1-min(1,abs(w)*4))**2)+nz((s*(FZ-EZ),0,QX))*(.012*sin(y*9+s))
    fa=[grille('fai',f,60,16,X.frise,lambda u,v:(u*4.2,v*2%1.0 if v<.5 else(1-v)*2%1.0),ep=.016)]+[frange_e([tuple(f(i/60,v)) for i in range(61)],.075,graine_=5+v) for v in(0,1)]+[tube('fac',[tuple(f(i/40,.5)+A3(0,0,.028)) for i in range(41)],.030,X.corde_,res=3)]+[tube('fat',[tuple(f(u,j/16)+A3(0,0,.016)) for j in range(17)],.017,X.corde_,res=2) for u in(.03,.35,.65,.97)]
    for o in fa: o['calme']=1
    O+=lot(fa)
    for k in(-1,1):
        B_,R_,V_=[],[],[]; c=A3(0,k*(YE-.26),FZ+.05)
        for i in range(13): q=rad(-74+148*i/12); d=nz((sin(q),k*.42,cos(q))); B_.append((tuple(c+d*.03),tuple(d),(0,k,-.2),.46*(1-.16*abs(sin(q))),.040,(-.10,-.18*sin(q))))
        for i in range(10): q=rad(-66+132*i/9); d=nz((sin(q),k*.62,cos(q))); R_.append((tuple(c+A3(0,k*.02,0)+d*.02),tuple(d),(0,k,-.2),.27,.031,(-.08,-.12*sin(q))))
        for i in range(8): q=rad(-60+120*i/7); d=nz((sin(q),k*.80,cos(q))); V_.append((tuple(c+A3(0,k*.035,0)+d*.01),tuple(d),(0,k,-.2),.165,.026,(-.06,0)))
        O+=lot([J.plumes('crb',B_,X.pl_b,60+k,pointue=True),J.plumes('crr',R_,X.pl_r,62+k,pointue=True),J.plumes('crv',V_,X.pl_v,64+k,pointue=True)]+disque(c+A3(0,k*.075,.0),(0,k,.15),.085,.05))
    return O
def flanc(s,y0,y1,z0,z1,g):
    """un flanc entre deux piliers : la barre, la natte dorée au disque de jade, la bande bleue de chaque côté, les glands de plumes"""
    x=s*.735; l=y1-y0; b=.215; O=[]; cy=(y0+y1)/2
    def pan(ya,yb,za,zb,mat,bro,dx,ph): return grille('nat',lambda u,v:A3(x+s*(dx+.006*sin(v*5+ph)+.005*sin(u*7+ph)),(ya+(yb-ya)*(u if s>0 else 1-u)),za+(zb-za)*v),14,16,mat,bro,ep=.018)
    na=pan(y0+b-.03,y1-b+.03,z0+.02,z1,X.natte,lambda u,v:(u*(l-2*b)/1.30,v*(z1-z0)/1.30),.0,g); P=[na]
    for e,(ya,yb) in enumerate(((y0+.02,y0+b),(y1-b,y1-.02))): P+=[pan(ya,yb,z0+.055,z1,X.frise,lambda u,v:(v*1.02,u),.016,g+e),frange_e([(x+s*.016,ya+(yb-ya)*i/8,z0+.058) for i in range(9)],.075,X.bleu_,graine_=g+e)]
    for y in(y0+b-.012,y1-b+.012): P.append(tube('brd',[(x+s*.020,y,z0+.02),(x+s*.020,y,z1)],.016,X.frg,res=2))
    P+=[frange_e([(x+s*.004,y0+b+(l-2*b)*i/12,z0+.022) for i in range(13)],.060,graine_=g+7)]+disque((x+s*.030,cy,(z0+z1)/2+.01),(s,0,0),.098)
    for i,y in enumerate((y0+.075,y0+b-.045,y1-b+.045,y1-.075)): P+=touffe((x+s*.052,y,z1-.10-.06*(i%2)),1.0,g*7+i)
    a,c=(s*.725,y0+.02,z1+.03),(s*.725,y1-.02,z1+.03); P+=bambous(a,c,.036,1,.26)+[q for t in(.10,.30,.50,.70,.90) for q in ligature(a,c,t,.040,.060,X.corde_,.0115)]; return lot(P)
def belier_jaguar():
    graine(71); random.seed(71); O=[]; xs=.64; Y=(-1.20,0.,1.20); zb=.52; zt=1.66
    for s in(-1,1):      # les longerons, et les barres du haut
        a,b=(s*xs,Y[0]-.26,zb),(s*xs,Y[2]+.26,zb); O+=[pilier(a,b,.088,X.bj,3+s,.105)]+[q for t in(.045,.13,.87,.955) for q in lien(a,b,t,.088,.105,.085)]
        a,b=(s*xs,Y[0]-.30,zt),(s*xs,Y[2]+.30,zt); O+=[pilier(a,b,.062,X.bj,13+s)]+[q for y in Y for q in lien(a,b,(y-Y[0]+.30)/(Y[2]-Y[0]+.60),.062,.070,.20,.0145)]
        a,b=(s*(xs-.005),Y[0]-.05,.93),(s*(xs-.005),Y[2]+.05,.93); O+=[pilier(a,b,.052,X.bjs,23+s)]
    for i,y in enumerate(Y):
        w=.17 if y else -.02; a,b=(-xs-w,y,zb-.03),(xs+w,y,zb-.03); O+=[pilier(a,b,.070,X.bjs,30+i,.085)]
        for s in(-1,1):      # les piliers, leurs colliers de corde
            a,b=(s*xs,y,zb+.04),(s*(xs-.01),y,zt+.05); O+=[pilier(a,b,.083,X.bj,40+i*3+s)]+lien(a,b,.10,.083,l=.10)+lien(a,b,.385,.086,l=.13,e=.0145)+lien(a,b,.775,.084,l=.19,e=.0150)
            if y: g=1 if y>0 else -1; O+=[pilier((s*xs,y-.05*g,zt-.40),(s*xs,y-.42*g,zt-.03),.036,X.bjs,50+i*3+s)]
            O+=[pilier((s*(xs-.06),y,zt-.36),(s*.26,y,zt+.05),.036,X.bjs,56+i*3+s)]
        a,b=(-xs-.24,y,zt+.10),(xs+.24,y,zt+.10); O+=[pilier(a,b,.066,X.bj,60+i)]+[q for t in(.13,.30,.70,.87) for q in lien(a,b,t,.066,l=.13,e=.0145)]
        O+=[pilier((0,y,zt+.12),(0,y,FZ-.06),.055,X.bj,64+i)]+lien((0,y,zt+.12),(0,y,FZ-.06),.10,.058,l=.12)+[pilier((s*(QX-.10),y,EZ+.05),(s*.02,y,FZ-.07),.040,X.bjs,67+i*3+s) for s in(-1,1)]
    O+=[pilier((0,-YE+.14,FZ-.07),(0,YE-.14,FZ-.07),.052,X.bj,80)]+[pilier((s*QX*(1-t),-YE+.12,EZ+(FZ-EZ)*t-.06),(s*QX*(1-t),YE-.12,EZ+(FZ-EZ)*t-.06),.028,X.bjs,82+s) for s in(-1,1) for t in(.10,.52)]
    O+=[amas('pla',[((s*(.36+.12*j),0,zb+.095),(.052,1.30,.016),0) for s in(-1,1) for j in range(2)],X.bjs,.006)]
    O+=toit_palmes()
    for s in(-1,1):
        for j,(y0,y1) in enumerate(((Y[0]+.075,Y[1]-.075),(Y[1]+.075,Y[2]-.075))): O+=flanc(s,y0,y1,.76,1.36,3+j+s*2)
        for i,y in enumerate((-1.30,-1.10,-.12,.12,1.10,1.30)): O+=lot(touffe((s*(xs+.10),y,zt-.10),1.12,90+i+s))
        O+=lot(tapis_((s*(xs+.0),0,zb+.112),.54,.34,.06,.098,s*pi/2,5+s))
    for k,y in((-1,Y[0]-.26),(1,Y[2]+.26)): a,b=(-xs-.10,y,zb+.02),(xs+.10,y,zb+.02); O+=[pilier(a,b,.078,X.bj,90+k,.090)]+lien(a,b,.10,.078,.090,.12)+lien(a,b,.90,.078,.090,.12)+lot(tapis_((0,y,zb+.108),.66,.36,.10,.086,0 if k<0 else pi,8+k))
    for s in(-1,1): O+=[tube('bra',[(s*xs,Y[2]+.24,zb+.06),(s*xs,Y[2]+.56,zb+.20),(s*xs,Y[2]+.76,zb+.34)],.040,X.bj,res=4)]
    O+=[tube('brt',[(-xs-.10,Y[2]+.72,zb+.31),(xs+.10,Y[2]+.72,zb+.31)],.036,X.bjc,res=4)]+[q for s in(-1,1) for q in ligature((s*(xs-.07),Y[2]+.72,zb+.31),(s*(xs+.07),Y[2]+.72,zb+.31),.5,.044,.12,None,.012)]
    def anime(g,x,m):
        P=essieux_j((-.94,.94),xs+.285,.415,m['roule']*4); d=m['elan']; L_=.66; zp=zt+.10; a=asin_(d/L_/1.0 if abs(d)<L_ else 1.); h=zp-L_*cos(a)*1.0+.02; c=V((0,d,h)); r=.255; R=np.random.default_rng(4); n=40; m_=30; vs=[]
        for j in range(n+1):
            u=j/n; y=-1.64+2.94*u
            for i in range(m_): q=tau*i/m_; e=r*(1.03-.07*u)*(1+.018*sin(3*q+u*4)+.010*sin(7*q-u*9)); vs.append((c.x+e*cos(q),c.y+y,c.z+e*sin(q)))
        O2=[objet('trc',vs,[(j*m_+i,j*m_+(i+1)%m_,(j+1)*m_+(i+1)%m_,(j+1)*m_+i) for j in range(n) for i in range(m_)]+[tuple(range(m_)),tuple(n*m_+i for i in range(m_))[::-1]],X.tronc_y,True)]; hasattr(O2[0].data,'shade_auto_smooth') and O2[0].data.shade_auto_smooth(angle=.7)
        O2+=[tour_corde(c+V((0,y0,0)),r*1.0,.027,k,(0,1.,0)) for y0,k in((-1.40,4),(-.42,2),(.55,2),(1.02,3))]+[tube('sgl',[tuple(c+V((r*1.05*cos(q),-1.12,r*1.05*sin(q)))) for q in np.linspace(0,tau,25)],.030,X.bleu_,res=3)]
        t=pierre_('jaguar',None if FIN else .0110); t.matrix_basis=M.Translation(c+V((0,-1.70,-.01)))@M.Scale(1.04,4); O2.append(t); O2=lot(O2)
        for y in(-1.0,-.90,.90,1.0):
            for s in(-1,1): O2+=[cordes((s*.20,Y[0]*(1 if y<0 else -1),zp-.02),c+V((s*r*1.02,y,.03)),.022,mat=X.corde_)]
            O2+=[tube('lia',[tuple(c+V((r*1.07*cos(tau*i/16),y,r*1.07*sin(tau*i/16)))) for i in range(17)],.024,X.corde_,res=2)]
        return P+O2
    return O,anime
# ---- la catapulte
def liane(P,r,g,feuilles=9):
    """une liane qui grimpe en hélice le long d'une ligne, et ses feuilles"""
    import jungle as J; P=np.array(P,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=int(s[-1]/.03)+2; Q=np.stack([np.interp(np.linspace(0,s[-1],n),s,P[:,k]) for k in range(3)],1); z=nz(P[-1]-P[0]); u=nz(np.cross(z,(1.,0,0) if abs(z[0])<.8 else(0,1.,0))); w=np.cross(z,u); R=np.random.default_rng(g); ph=R.uniform(0,6); T=np.linspace(0,1,n); K=[q+(u*cos(ph+7.5*t*s[-1])+w*sin(ph+7.5*t*s[-1]))*(r+.010+.012*sin(t*19+g)) for q,t in zip(Q,T)]; F=[]
    for i in range(feuilles*2):
        k=int(R.uniform(.04,.98)*(n-1)); q=K[k]; o=nz(q-Q[k]); d=nz(o+z*R.uniform(-.8,.2)+np.cross(z,o)*R.normal(0,.6)+A3(0,0,-.25)); F.append((tuple(q),tuple(d),tuple(nz(o*.5+A3(0,0,1))),R.uniform(.105,.165),R.uniform(.036,.052),(-.12,R.normal(0,.08))))
    return lot([tube('lia',[tuple(q) for q in K],lambda t:.0105*(1-.4*t),X.lianeb,res=2),J.plumes('lif',F,X.feu_,g,pointue='feuille')])
def caillou(L_,r,n=3,g=1):
    """des boulets de pierre taillée : la même pierre que les sculptures"""
    from jungle_taille import attribut
    O=spheres(L_,r,X.ruine,n)
    for o in O:
        P=np.array([v.co[:] for v in o.data.vertices]); k=1+.035*np.sin(P[:,0]*31+g)*np.sin(P[:,1]*27+2*g)*np.sin(P[:,2]*29); m=P.mean(0) if len(L_)==1 else 0; Q=m+(P-m)*k[:,None] if len(L_)==1 else P; o.data.vertices.foreach_set('co',Q.astype('f4').ravel()); o.data.attributes.new('repos','FLOAT_VECTOR','POINT').data.foreach_set('vector',P.astype('f4').ravel()); c=o.data.color_attributes.new('robe','FLOAT_COLOR','POINT'); c.data.foreach_set('color',np.tile([.33,.285,.22,1.],(len(P),1)).astype('f4').ravel()); attribut(o,'jade',np.zeros(len(P))); attribut(o,'mousse',np.zeros(len(P)))
    return O
def corbeille(r=.225,h=.20):
    """la corbeille d'osier du bras : tressée, son bourrelet, ses côtes"""
    pr=lambda t:(r*(sin(t*pi/2)**.72*.98+.02*t),h*(1-cos(t*pi/2))**1.0); f=lambda k:lambda u,v:(lambda q,z:A3(q*cos(u*tau)*k,q*sin(u*tau)*k,z+(1-k)*.12))(*pr(v)); O=[grille('cor',f(1.),40,12,X.natte,lambda u,v:(u*4,v*1.0),ep=.0),grille('coi',f(.94),40,12,X.natte_s,lambda u,v:(u*4,v*1.0),ep=.0)]
    O+=[tube('cob',[tuple(f(1.0)(i/28,1)+A3(0,0,.012*z)) for i in range(29)],.022,X.osier,res=3) for z in(0,)]+[tube('cot',[tuple(f(1.012)(i/160,1)+A3(cos(tau*i/160)*.018*cos(i*.62),sin(tau*i/160)*.018*cos(i*.62),.018*sin(i*.62)+.002)) for i in range(161)],.0095,X.corde_,res=1)]
    O+=[tube('coc',[tuple(f(1.02)(k/10,t)) for t in np.linspace(.02,1,10)],.0105,X.osier,res=2) for k in range(10)]+[tube('cor2',[tuple(f(1.015)(i/28,t)) for i in range(29)],.0085,X.osier,res=1) for t in(.42,.72)]; return O
def catapulte_jungle():
    graine(72); random.seed(72); O=[]; xs=.60; Y0,Y1=-.90,.94; zb=.44; zh=.90; yp=.04; zt=2.34; C=[(s,y) for s in(-1,1) for y in(Y0,Y1)]; bb=lambda a,b,r=.040,e=.25:bambous(a,b,r,1,e)
    for s in(-1,1): a,b=(s*xs,Y0-.22,zb),(s*xs,Y1+.22,zb); O+=[pilier(a,b,.080,X.bj,3+s,.092)]+[q for t in(.085,.915) for q in lien(a,b,t,.080,.092,.10)]
    for k,y in enumerate((Y0,Y1)): a,b=(-xs-.16,y,zb),(xs+.16,y,zb); O+=[pilier(a,b,.074,X.bjs,8+k,.080)]
    for k,(s,y) in enumerate(C): a,b=(s*xs,y,zb+.04),(s*xs,y,zh+.10); O+=[pilier(a,b,.080,X.bj,20+k)]+lien(a,b,.24,.080,l=.11)+lien(a,b,.80,.082,l=.13,e=.0145)
    for z,r in((.655,.038),(zh+.02,.041)):      # les deux ceintures de bambou
        for s in(-1,1): a,b=(s*(xs+.075),Y0-.17,z),(s*(xs+.075),Y1+.17,z); O+=bb(a,b,r)+[q for t in(.10,.36,.64,.90) for q in ligature(a,b,t,r*1.12,.07 if .2<t<.8 else .12,None,.012)]
        for y,g in((Y0-.075,-1),(Y1+.075,1)): a,b=(-xs-.17,y,z+.02),(xs+.17,y,z+.02); O+=bb(a,b,r)+[q for t in(.13,.5,.87) for q in ligature(a,b,t,r*1.12,.10,None,.012)]
    zz=lambda P,Q,n,r=.026:[q for i in range(n) for q in bb(tuple(A3(*P)+(A3(*Q)-A3(*P))*(i+.08)/n+A3(0,0,(0 if i%2 else 1)*.26)),tuple(A3(*P)+(A3(*Q)-A3(*P))*(i+.92)/n+A3(0,0,(1 if i%2 else 0)*.26)),r,.19)]
    for s in(-1,1): O+=zz((s*(xs+.02),Y0+.10,.655),(s*(xs+.02),Y1-.10,.655),6)
    for y in(Y0,Y1): O+=zz((-xs+.09,y,.655),(xs-.09,y,.655),4)
    xh=.20; H=A3(0,yp,zt)      # le chevalet : quatre grands bambous qui se croisent sous l'axe
    for k,(s,y) in enumerate(C):
        p=A3(s*(xs-.015),y-(.05 if y<0 else -.05)*0,zh+.02); T=A3(s*xh,yp+(-.075 if y<0 else .075),zt); q=T+(T-p)*(.17 if y<0 else .07); O+=bambous(tuple(p),tuple(q),.060,1,.27)+[o for t in(.05,.30,.55,.78) for o in ligature(tuple(p),tuple(q),t,.066,.085 if t<.1 else .060,None,.0125)]
        if (s,y) in((-1,Y0),(-1,Y1),(1,Y1)): O+=liane([tuple(p+(T-p)*t) for t in np.linspace(-.05,.86 if y>0 else .62,12)],.060,11+k,24 if y>0 else 18)
    for s in(-1,1):
        T=A3(s*xh,yp,zt); a,b=T+A3(0,-.10,-.085),T+A3(0,.10,.075); O+=ligature(tuple(a),tuple(b),.5,.115,.17,None,.0165)+ligature(tuple(T+A3(0,-.13,.02)),tuple(T+A3(0,.13,-.02)),.5,.105,.14,None,.0150)
        O+=[pilier(tuple(T+A3(s*.055,0,-.16)),tuple(T+A3(s*.055,0,.20)),.062,X.bjs,30+s)]+lien(tuple(T+A3(s*.055,0,-.16)),tuple(T+A3(s*.055,0,.20)),.86,.062,l=.05)
        for t,z in((.58,0),): a=A3(s*(xs-.015),Y0,zh+.02); b=A3(s*(xs-.015),Y1,zh+.02); a,b=a+(T-a)*t,b+(T-b)*t; O+=bb(tuple(a+A3(s*.05,-.13,0)),tuple(b+A3(s*.05,.13,0)),.040)+[o for q in(.13,.87) for o in ligature(tuple(a+A3(s*.05,-.13,0)),tuple(b+A3(s*.05,.13,0)),q,.046,.12,None,.013)]
    for y in(Y0,Y1): p=A3(xs-.015,y,zh+.02); q=p+(A3(xh,yp,zt)-p)*.62; e=-.06 if y<0 else .06; a,b=(-q[0]-.16,q[1]+e,q[2]),(q[0]+.16,q[1]+e,q[2]); O+=bb(a,b,.042)+[o for t in(.17,.83) for o in ligature(a,b,t,.048,.12,None,.013)]+[o for i,u in enumerate((.32,.50,.68)) for o in lot(touffe((a[0]+(b[0]-a[0])*u,q[1]+e*1.75,q[2]-.03),1.05,70+i))]
    O+=[tube('axe',[(-xh-.17,yp,zt+.02),(xh+.17,yp,zt+.02)],.046,X.bjc,res=5)]
    # les tentures du camp, les disques de jade
    for s in(-1,1): O+=lot(tapis_((s*(xs+.075),.02,.655+.036),.62,.44,.06,.046,s*pi/2,5+s))
    for k,y in((-1,Y0-.075),(1,Y1+.075)): O+=lot(tapis_((0,y,.675+.036),.66,.44,.06,.046,0 if k<0 else pi,8+k))+[o for s in(-1,1) for o in disque((s*xs,y+k*.045,zh+.03),(0,k,0),.125,.05)]
    # le plancher, les pierres de réserve, la corde lovée
    O+=[amas('pla',[((-.42+.120*i,.55,zb+.105),(.052,.44,.015),0) for i in range(8)],X.bjs,.006)]+caillou([(-.26,.44,zb+.235),(-.02,.56,zb+.235),(-.22,.72,zb+.235),(-.16,.58,zb+.40)],.112,2)+[corde((.30,.62,zb+.15+.030*i),.12-.004*i,.018) for i in range(4)]
    yt,zu=-.42,1.16
    for s in(-1,1):
        for e in(-.20,.20): O+=bb((s*(xs-.10),yt+e,zh-.04),(s*(xs-.12),yt+e*.12,zu+.12),.034,.18)
        O+=ligature((s*(xs-.12)-.06,yt,zu),(s*(xs-.12)+.06,yt,zu),.5,.115,.09,None,.0145)
    def anime(g,x,m):
        P=essieux_j((-.74,.78),xs+.245,.345,m['roule']*4); u=(m['bras']-.17)/1.43; th=rad(49)+rad(84)*max(0,u)-rad(36)*(rampe(x,[(0,0),(.075,1),(.13,.0),(1,0)]) if g=='attaque' else 0); c=A3(0,yp,zt+.03); d=A3(0,cos(th),sin(th)); n=A3(0,-sin(th),cos(th)); a,b=c-d*.56,c+d*1.46
        Q=bambous(tuple(a),tuple(b),.050,3,.30)+bambous(tuple(c+d*1.05),tuple(b+d*.10),.046,1,.24)+[o for t in(.05,.215,.42,.60,.76,.832,.90) for o in ligature(tuple(a),tuple(b),t,.108,.13 if t==.76 else .075,None,.0150)]
        k=corbeille(); e=b+d*.20; ax=nz(n*.92+d*.38); xx=A3(1,0,0); yy=np.cross(ax,xx); W=M(((xx[0],yy[0],ax[0],e[0]-ax[0]*.045),(xx[1],yy[1],ax[1],e[1]-ax[1]*.045),(xx[2],yy[2],ax[2],e[2]-ax[2]*.045),(0,0,0,1)))
        for o in k: o.matrix_basis=W@o.matrix_basis
        Q+=k; Q+=[tube('cog',[tuple(b-d*.10+A3(s*.05,0,0)),tuple(e+A3(s*.21,0,0)+ax*.12-d*.03)],.013,X.corde_,res=2) for s in(-1,1)]
        import jungle as J; q_=b-d*.02; B_=[(tuple(q_-n*.05),tuple(nz(A3(sin(rad(v)),0,0)*.9-n*cos(rad(v))-d*.45)),tuple(-d),.34,.033,(-.08,0)) for v in np.linspace(-80,80,11)]; R_=[(tuple(q_-n*.05-d*.012),tuple(nz(A3(sin(rad(v)),0,0)*.9-n*cos(rad(v))-d*.65)),tuple(-d),.20,.026,(-.06,0)) for v in np.linspace(-70,70,8)]; Q+=[J.plumes('bpb',B_,X.pl_b,3,pointue=True),J.plumes('bpr',R_,X.pl_r,4,pointue=True)]; Q=lot(Q)
        if m['boulet']: Q+=caillou([tuple(e+ax*.105)],.150)
        # le bloc à visage : il pend, puis traîne derrière le bras qui part
        v=A3(0,0,-1.)
        if g=='attaque': w=rampe(x,[(0,0),(.075,0),(.115,1),(.20,.8),(.34,0),(1,0)]); v=nz(v*(1-w)+(-d*.35-n*.95)*w); v=nz(v+A3(0,.50*sin((x-.2)*40)*exp_(-(x-.2)*9) if x>.2 else 0,0))
        if g=='marche': v=nz(v+A3(0,.06*sin(tau*x),0))
        if g=='touche': v=nz(v+A3(0,.22*sin(pi*x),0))
        t=c+d*1.12-n*.09; up=-v; yy=nz(np.cross(up,A3(1,0,0))); ba=t+v*.40; ce=ba+v*.265; F=pierre_('visage',None if FIN else .0085); T_=M(((1,yy[0],up[0],ce[0]),(0,yy[1],up[1],ce[1]),(0,yy[2],up[2],ce[2]),(0,0,0,1)))@M.Scale(.94,4); F.matrix_basis=T_@M.Rotation(rad(24),4,'Z'); r_=.188*.94+.012; N_=[F,tube('bar',[tuple(ba-A3(.17,0,0)),tuple(ba+A3(.17,0,0))],.026,X.bjs,res=3)]
        for s in(-1,1): N_+=[cordes(tuple(t+n*.085+A3(s*.112,0,0)),tuple(ba+A3(s*.115,0,0)),.0145,mat=X.corde_)]+ligature(tuple(ba+A3(s*.115-.03,0,0)),tuple(ba+A3(s*.115+.03,0,0)),.5,.034,.06,None,.011)
        for s in(-1,1):      # deux cordes ceinturent le bloc
            L_=[(s*.10,-.215,0),(s*.10,-.215,-.215),(s*.10,.215,-.215),(s*.10,.215,.0),(s*.10,.205,.19),(s*.10,.0,.262),(s*.10,-.205,.19)]; o=tube('cei',[(p[0]*1.25,p[1],p[2]) for p in L_],.0145,X.corde_,True,2); o.matrix_basis=T_@M.Rotation(rad(24)*0,4,'Z')@M.Scale(1/.94,4); N_.append(o) if 0 else bpy.data.objects.remove(o)
            q=[ce+up*.196+A3(s*.10,0,0),ce+up*.196+A3(s*.10,0,0)+yy*.12]; N_+=[cordes(tuple(ba+A3(s*.115,0,0)),tuple(ce+up*.18+A3(s*.12,0,0)+yy*e_),.0130,mat=X.corde_) for e_ in(-.10,.10)]
        Q+=lot(N_)
        k=A3(0,yt,zu); Q+=[cordes(tuple(a+A3(s*.07,0,0)-n*.10),tuple(k+A3(s*.10,0,.14)),.018,m['mou']*.6,mat=X.corde_) for s in(-1,1)]
        T_=[rond('tam',(0,0,0),[(.001,-xs-.10),(.066,-xs-.10),(.072,-xs+.02),(.128,-xs+.05),(.134,0),(.128,xs-.05),(.072,xs-.02),(.066,xs+.10),(.001,xs+.10)],X.bj,20)]+[]
        for o in T_: o.matrix_basis=M.Rotation(pi/2,4,'Y')@o.matrix_basis
        T_+=[tour_corde((0,0,0),.134,.0195,16,(1.,0,0),-.29)]+[tour_corde((0,0,0),.137,.0185,3,(1.,0,0),y_) for y_ in(-.50,.40)]
        T_+=[tube('lev',[(s*(xs+.075),-.26*cos(h),-.26*sin(h)),(s*(xs+.075),.26*cos(h),.26*sin(h))],lambda u:.021-.005*abs(2*u-1),X.bjc,res=4) for s in(-1,1) for h in(.4,.4+pi/2)]
        for o in T_: o.matrix_basis=M.Rotation(m['treuil'],4,'X')@o.matrix_basis
        return P+Q+lot(ici(T_,tuple(k)))
    return O,anime
def mat_():
    mat_jungle(); av=TN.repos_
    def le_long_y(t):      # le tronc est couché : son fil suit Y
        c=t.nodes.new('ShaderNodeTexCoord'); s=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,c.outputs['Object'],s.inputs[0]); v=t.nodes.new('ShaderNodeCombineXYZ'); L(t,s.outputs[0],v.inputs[0]); L(t,s.outputs[2],v.inputs[1]); L(t,s.outputs[1],v.inputs[2]); return v.outputs[0]
    import jungle as J,samourais as SA; TN.repos_=le_long_y
    try: X.tronc_y=TN.bois_('tronc-jy',(.165,.076,.034),.82,.62)
    finally: TN.repos_=av
    X.lianeb=m_uni('liane-b',(.075,.090,.022),.8); X.natte_s=J.tisse_('natte-s','jun-natte-e',True,.9,.0050,.55)
POUR={'jun-belier':dict(f=belier_jaguar,base='belier',ech=.90,cadre=(800,720,400,460),gestes=GESTES['jun-belier'],mat=mat_),'jun-catapulte':dict(f=catapulte_jungle,base='catapulte',cadre=(660,780,330,530),gestes=GESTES['jun-catapulte'],mat=mat_)}
