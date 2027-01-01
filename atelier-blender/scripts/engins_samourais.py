# engins_samourais.py : les engins des Samouraïs, d'après l'image de référence. Le bélier : un petit temple roulant, laque rouge et noire, ferrures d'or, toit de tuiles sombres aux bouts dorés, tentures au dragon,
# et une tête de dragon de bronze au bout du tronc. La catapulte : un chevalet laqué, un bras de bambous liés, un treuil, et la pierre pendue dans son filet.
# Les gestes sont ceux d'engins.py ; les roues tournent, le tronc cogne, le bras se couche puis fouette l'air.
import os,sys,numpy as np
import engins as E
from engins import *
from engins_gestes import GESTES
import tenues as TN
FIN=os.environ.get('PORTRAIT')=='1'; rad=math.radians
def nz(v): v=np.array(v,float); return v/max(np.linalg.norm(v),1e-9)
def A3(*v): return np.array(v,float)
# ---- matières
def laque_e(nom,mode,lim=.27):
    """la laque des pièces de bois : rouge, noire, ou les deux — la pièce est rouge à ses bouts et noire au milieu, un filet d'or entre elles. Elle est usée et laisse voir le bois"""
    m,t,p=nt(nom); N=t.nodes.new; c=N('ShaderNodeTexCoord'); o=N('ShaderNodeObjectInfo'); mp=N('ShaderNodeMapping'); L(t,c.outputs['Object'],mp.inputs[0]); mp.inputs['Scale'].default_value=(14,14,2.2); fi=N('ShaderNodeTexNoise'); fi.inputs['Scale'].default_value=1.6; fi.inputs['Detail'].default_value=5; L(t,mp.outputs[0],fi.inputs['Vector']); n=bruit(t,5.,5)
    M_=lambda op,a,b=None: TN.math_(t,op,a,b) if hasattr(TN,'math_') else None
    ro=ramp(t,fi.outputs[0],[(.30,(.130,.0040,.0030)),(.52,(.270,.0085,.0060)),(.74,(.390,.0170,.0100))]); no=ramp(t,fi.outputs[0],[(.30,(.0030,.0025,.0028)),(.55,(.0065,.0052,.0054)),(.78,(.016,.012,.011))])
    if mode=='rouge': k=ro
    elif mode=='noir': k=no
    else:
        s=N('ShaderNodeSeparateXYZ'); L(t,c.outputs['Generated'],s.inputs[0]); from morts_matieres import math_; d=math_(t,'ABSOLUTE',math_(t,'SUBTRACT',s.outputs[2],.5)); k=mixc(t,math_(t,'GREATER_THAN',d,.5-lim),no,ro); k=mixc(t,math_(t,'LESS_THAN',math_(t,'ABSOLUTE',math_(t,'SUBTRACT',d,.5-lim)),.010),k,(.60,.36,.11))
    g=N('ShaderNodeNewGeometry'); k=mixc(t,plage(t,g.outputs['Pointiness'],.515,.60,0,.55),k,(.20,.105,.050)); k=mixc(t,plage(t,n.outputs[0],.64,.76,0,.40),k,(.050,.026,.014)); k=creuse(t,k,.10,.55,(.012,.005,.004)); L(t,creuse(t,k,.022,.8,(.004,.002,.002)),p.inputs['Base Color'])
    L(t,plage(t,n.outputs[0],.35,.70,.34,.62),p.inputs['Roughness']); p.inputs['Specular IOR Level'].default_value=.30; p.inputs['Coat Weight'].default_value=.10; p.inputs['Coat Roughness'].default_value=.16; bosse(t,p,fi.outputs[0],.22,.006); return m
def m_bambou():
    """le bambou : doré, un anneau clair et un creux sombre à chaque nœud, le long de l'axe z de la pièce"""
    from morts_matieres import math_
    m,t,p=nt('bambou'); N=t.nodes.new; a=N('ShaderNodeAttribute'); a.attribute_name='noeud'; f=math_(t,'FRACT',a.outputs['Fac']); n=bruit(t,7.,4); k=ramp(t,n.outputs[0],[(.28,(.30,.165,.045)),(.50,(.47,.295,.095)),(.74,(.60,.42,.165))]); k=mixc(t,ramp(t,f,[(0,(.8,)*3),(.035,(.75,)*3),(.06,(0,)*3),(.93,(0,)*3),(1.,(.6,)*3)]),k,(.10,.050,.018)); k=mixc(t,ramp(t,f,[(0,(0,)*3),(.05,(0,)*3),(.09,(.7,)*3),(.16,(0,)*3)]),k,(.72,.58,.33)); L(t,creuse(t,k,.05,.6,(.05,.024,.010)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.38; p.inputs['Coat Weight'].default_value=.12; return m
def m_tuile():
    m,t,p=nt('tuile-s'); n=bruit(t,4.,5); f=bruit(t,42.,3); k=ramp(t,n.outputs[0],[(.28,(.012,.014,.021)),(.50,(.027,.031,.043)),(.74,(.062,.068,.085))]); k=dessus_(t,k); L(t,creuse(t,k,.09,.62,(.006,.006,.008)),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.46; p.inputs['Specular IOR Level'].default_value=.45; bosse(t,p,f.outputs[0],.25,.004); return m
def dessus_(t,k): g=t.nodes.new('ShaderNodeNewGeometry'); z=t.nodes.new('ShaderNodeSeparateXYZ'); L(t,g.outputs['Normal'],z.inputs[0]); return mixc(t,plage(t,z.outputs[2],.45,1.,0,.22),k,(.12,.125,.145))
def mat_sam():
    matieres_engins(); av=TN.repos_
    def objet_coord(t): c=t.nodes.new('ShaderNodeTexCoord'); return c.outputs['Object']      # une pièce d'engin n'a pas de peau : son grain suit l'objet
    import samourais as SA; TN.repos_=objet_coord
    try:
        X.or_=TN.metal_('or_e',(.72,.43,.125),.27,.45,patine=(.105,.045,.014),martele=.18,vieux=1.); X.br=TN.metal_('bronze_s',(.56,.35,.125),.32,.55,patine=(.060,.034,.014),martele=.35,vieux=1.2); X.ferb=TN.metal_('fer_s',(.16,.145,.14),.42,.5,patine=(.040,.030,.026),martele=.4); X.g_or=SA.grave_('g_or_e','sam-or',1.,.28,prof=.006); [setattr(n,'extension','REPEAT') for n in X.g_or.node_tree.nodes if n.type=='TEX_IMAGE']
        B=SA.BLEU_S if not FIN else (.0095,.030,.20); X.tenture=SA.soie_('tenture',B); SA.borde_uv(X.tenture,'sam-tenture'); X.soie_b=SA.soie_('soie_be',B); X.rouge=SA.fil_('rouge_e',(.42,.024,.018)); X.cordb=SA.fil_('cordon_be',tuple(x*1.5 for x in B)); X.corde_=SA.fil_('corde_e',(.42,.29,.150))
    finally: TN.repos_=av
    X.lr=laque_e('laque-re','rouge'); X.ln=laque_e('laque-ne','noir'); X.lb=laque_e('laque-be','bi'); X.lb2=laque_e('laque-be2','bi',.18); X.bamb=m_bambou(); X.tuile_=m_tuile(); X.tronc=varie(m_bois('tronc-s',(.115,.062,.034)),.3,.02,.1); X.chene_=X.ln; X.sombre=X.lr; X.clair_=varie(m_bois('clair-s',(.13,.072,.040)),.3,.02,.1); X.bronze=X.or_; X.dore=X.or_; X.cordage=X.corde_
    X.equipe=list(X.equipe)+[X.tenture,X.soie_b,X.cordb]
# ---- petites pièces
def grille(nom,f,nx,ny,mat,bro=None,ep=0.):
    P=[tuple(f(i/nx,j/ny)) for j in range(ny+1) for i in range(nx+1)]; o=objet(nom,P,[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)],mat); o.data.attributes.new('repos','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array(P,'f4').ravel()); bro=bro or(lambda u,v:(u,v)); o.data.attributes.new('bro','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array([(*bro(i/nx,j/ny),0) for j in range(ny+1) for i in range(nx+1)],'f4').ravel())
    if ep: s=o.modifiers.new('e','SOLIDIFY'); s.thickness=ep; s.offset=0
    return o
def plaque_g(c,x,z,l,h,e=.012):
    """une plaque d'or gravée de rinceaux : centre c, sens de la longueur x, de la hauteur z"""
    c,x,z=A3(*c),nz(x),nz(z); n=np.cross(x,z); F=lambda u,v:c+x*(u-.5)*l+z*(v-.5)*h+n*e; O=[grille('plg',F,8,2,X.g_or,lambda u,v:(u*l/h*.156*1.0,v)),poutre(tuple(c-x*l/2),tuple(c+x*l/2),h/2 if abs(z[2])<.5 else e*.9,e*.9 if abs(z[2])<.5 else h/2,X.or_,.004)]; return O+clous_([tuple(c+x*(l/2-.022)*a+z*(h/2-.02)*b+n*(e+.002)) for a in(-1,1) for b in(-1,1)],.0095,X.or_)
def rondelle(c,n,r,e=.03,mat=None,coul=True):
    """un bout de tuile ou de moyeu : un disque d'or, son jonc, son bouton"""
    c,n=A3(*c),nz(n); q=[rond('rdl',(0,0,0),[(r,-e),(r,0),(r*.93,.012),(r*.80,.012),(r*.74,.003),(r*.40,.004),(r*.34,.016),(.001,.020)],mat or X.or_,20)]; T=M.Translation(V(tuple(c)))@V((0,0,1)).rotation_difference(V(tuple(n))).to_matrix().to_4x4()
    for o in q: o.matrix_basis=T@o.matrix_basis
    return q
def bague_p(a,b,t,l,h=None,mat=None,ep=.030): return frette(a,b,t,l,h or l,.009,ep,mat or X.or_)
def roue_s(r,g,cote,l=.066):
    """une roue pleine : des secteurs de laque rouge et noire, une bande de fer cloutée, un gros moyeu de bronze"""
    O=[]; ri=r*.80
    for k in range(8):
        a0,a1=tau*k/8+.010,tau*(k+1)/8-.010; vs=[]; m=5
        for i in range(m+1): a=a0+(a1-a0)*i/m; vs+=[(x,q*cos(a),q*sin(a)) for q,x in((r*.16,-l*.78),(ri,-l*.78),(ri,l*.78),(r*.16,l*.78))]
        fs=[(4*i+j,4*i+(j+1)%4,4*i+4+(j+1)%4,4*i+4+j) for i in range(m) for j in range(4)]+[(3,2,1,0),(4*m,4*m+1,4*m+2,4*m+3)]; O.append(biseaute('sec',vs,fs,X.lr if k%2 else X.ln,.008))
    n=40; pr=[(ri-.004,-l),(r*.985,-l),(r,-l*.80),(r,l*.80),(r*.985,l),(ri-.004,l)]; vs=[(x,q*cos(tau*i/n),q*sin(tau*i/n)) for i in range(n) for q,x in pr]; k=len(pr); O.append(objet('ban',vs,[(i*k+j,i*k+(j+1)%k,((i+1)%n)*k+(j+1)%k,((i+1)%n)*k+j) for i in range(n) for j in range(k)],X.ferb,True)); O[-1].data.shade_auto_smooth(angle=.6) if hasattr(O[-1].data,'shade_auto_smooth') else None
    O+=clous_([(cote*(l+.002),(ri+r)/2*cos(tau*(i+.5)/16),(ri+r)/2*sin(tau*(i+.5)/16)) for i in range(16)],r*.032,X.br)
    mo=[rond('moy',(0,0,0),[(.001,-l*1.3),(r*.20,-l*1.3),(r*.26,-l*.9),(r*.27,l*.9),(r*.235,l*1.25),(r*.20,l*1.35),(r*.19,l*1.9),(r*.15,l*2.15),(r*.13,l*2.5),(.001,l*2.62)],X.br,24),rond('mog',(0,0,l*1.02),[(r*.30,-.012),(r*.315,0),(r*.30,.014),(r*.25,.016)],X.or_,24)]
    for o in mo: o.matrix_basis=M.Rotation(cote*pi/2,4,'Y')@o.matrix_basis
    O+=mo
    for o in O: o.matrix_basis=M.Rotation(g,4,'X')@o.matrix_basis
    return O
def essieux_s(L_,xr,r,g): return remplace_(lambda:essieux(L_,xr,r,g),roue_=roue_s)
def remplace_(f,**k):
    a={n:getattr(E,n) for n in k}; [setattr(E,n,v) for n,v in k.items()]
    try: return f()
    finally: [setattr(E,n,v) for n,v in a.items()]
def gland_e(p,l=.17,r=.036,mat=None):
    import samourais as SA; o=SA.gland(X,tuple(p),(0,0,-1),l,r,mat or X.rouge); return [o]
def console(p,s,ax='x'):
    """les bras de console empilés sous l'égout"""
    x,y,z=p; O=[]
    for i,(l,h) in enumerate(((.10,.0),(.17,.062),(.24,.124))): O.append(boite('cns',*( (x-.034,x+.034) if ax=='y' else (x-(l if s<0 else .03),x+(l if s>0 else .03))),*((y-l,y+l) if ax=='y' else (y-.034,y+.034)),z+h,z+h+.045,X.lr if i%2 else X.lb2,.008))
    return O
# ---- le bélier
QX,EZ,FZ,YE=.98,1.86,2.62,1.72
def toit_p(s,y,t,d=0.):
    """un point du toit : s le côté, y le long du faîte, t de l'égout (0) au faîte (1), d au-dessus"""
    z=EZ+(FZ-EZ)*(.62*t+.38*max(t,0)**2.3)+.15*(abs(y)/YE)**4*max(0,1-t)**1.3; dz=(FZ-EZ)*(.62+.38*2.3*max(t,.001)**1.3); n=nz((s*dz,0,QX)); return A3(s*QX*(1-t),y,z)+n*d
def toit_s():
    O=[]
    for s in(-1,1):
        L_=[]; m=60      # les tuiles plates, en gradins
        L_.append(grille('tup',lambda u,v:toit_p(s,(u*2-1)*YE*s,v,.020*(1-(v*11)%1)),28,88,X.tuile_)); L_.append(grille('sou',lambda u,v:toit_p(s,(u*2-1)*YE,v*.99,-.045),14,14,X.lr)); nt_=19
        for i in range(nt_):      # les tuiles rondes, bout à bout, et leur médaillon d'or à l'égout
            y=-YE+.055+(2*YE-.11)*i/(nt_-1); P=[tuple(toit_p(s,y,.985*j/m-.012,.026)) for j in range(m+1)]; L_.append(tube('tur',P,lambda u:.047+.0085*(1-(u*8)%1),X.tuile_,res=3)); a,b=toit_p(s,y,-.012,.030),toit_p(s,y,.05,.030); L_+=rondelle(a+nz(a-b)*.012,a-b,.060)
        L_.append(grille('rvg',lambda u,v:toit_p(s,(u*2-1)*(YE-.02),0,-.012-.075*v)+A3(s*.012,0,0),24,1,X.lr,ep=.03)); L_.append(tube('rvo',[tuple(toit_p(s,(i/20*2-1)*(YE-.02),0,-.095)+A3(s*.014,0,0)) for i in range(21)],.014,X.or_,res=2)); O+=lot(L_)
    for k in(-1,1):      # les rives : une planche rouge qui suit la courbe, un jonc d'or, des tuiles rondes par-dessus
        y=k*(YE+.012); K=[]
        for s in(-1,1):
            vs=[];n=22
            for i in range(n+1): t=i/n*1.0-.03*(1-i/n); a,b=toit_p(s,k*YE,max(0,t),-.015),toit_p(s,k*YE,max(0,t),-.175-.045*(1-t)); vs+=[(a[0],y-.026,a[2]),(a[0],y+.026,a[2]),(b[0],y+.026,b[2]),(b[0],y-.026,b[2])]
            fs=[(4*i+j,4*i+(j+1)%4,4*i+4+(j+1)%4,4*i+4+j) for i in range(n) for j in range(4)]+[(3,2,1,0),(4*n,4*n+1,4*n+2,4*n+3)]; K.append(biseaute('riv',vs,fs,X.lr,.006)); K.append(tube('rij',[tuple(toit_p(s,k*YE,i/20,-.185-.045*(1-i/20))+A3(0,k*.040,0)) for i in range(20)],.0125,X.or_,res=2)); K+=[tube('rit',[tuple(toit_p(s,k*(YE-.01),.99*j/40-.01,.040)) for j in range(41)],lambda u:.055+.009*(1-(u*7)%1),X.tuile_,res=3)]
            for t in(.0,.17,.34,.51,.68,.85): c=toit_p(s,k*YE,t,.020); K+=rondelle(c+A3(0,k*.052,0),(0,k,0),.057)
            a=toit_p(s,k*YE,.05,-.115); K+=plaque_g(a+A3(0,k*.030,0),nz(toit_p(s,k*YE,.12)-toit_p(s,k*YE,.0))*(-s*k),np.cross((0,-k,0),nz(toit_p(s,k*YE,.12)-toit_p(s,k*YE,.0))*(-s*k)) if False else (0,0,1),.17,.13)
        # la larme sculptée au sommet
        K+=[grille('lar',lambda u,v:A3((u-.5)*.26*sin(pi*min(1,.18+.82*(1-v)))**.8,y+k*.045,FZ-.13-.30*v),10,10,X.or_,ep=.030)]+rondelle((0,y+k*.050,FZ-.22),(0,k,0),.052,mat=X.br); O+=lot(K)
    # le faîte : une poutre rouge, son dos de tuile, une tête d'or à chaque bout
    f=[boite('fai',-.075,.075,-YE-.06,YE+.06,FZ-.01,FZ+.115,X.lr,.012),tube('fat',[(0,-YE-.08,FZ+.135),(0,YE+.08,FZ+.135)],.082,X.tuile_,res=4)]+[tube('faj',[(x,-YE-.06,z),(x,YE+.06,z)],.011,X.or_,res=1) for x in(-.080,.080) for z in(FZ+.02,FZ+.09)]
    for k in(-1,1):
        y=k*(YE+.10); f+=rondelle((0,y,FZ+.10),(0,k,0),.150,.05)+[tube('fvo',[(e*(.05+.155*a_*cos(3.9*a_)),y-k*.02,FZ+.14+.20*a_*(1.05-.35*a_)+.10*a_*sin(3.9*a_)) for a_ in np.linspace(0,1,16)],lambda u:.046*(1-u)**.6+.010,X.or_,res=4) for e in(-1,1)]+[tube('fpt',[(0,y-k*.02,FZ+.20),(0,y+k*.03,FZ+.32),(0,y+k*.10,FZ+.39)],lambda u:.050*(1-u)**.7+.006,X.or_,res=4)]
    O+=lot(f)
    for o in O: o['calme']=1
    return O
def tenture_(p,l,h,a,ph=0.,vent=0.):
    """une tenture au dragon, pendue à sa barre par des passants"""
    f=lambda u,v:A3((u-.5)*l,-.020-(.020+.030*v)*sin(u*2*pi*2.0+ph)-.030*v*v*vent,-.03-v*h+.012*sin(u*pi*4+ph)*v)
    O=[grille('ten',f,30,16,X.tenture,lambda u,v:(u,1-v))]+[tube('tps',[(x,-.030,-.05),(x,-.012,.022),(x,.022,.018),(x,.014,-.04)],.013,X.soie_b,res=2) for x in np.linspace(-l/2+.03,l/2-.03,5)]+[tube('tbo',[(-l/2-.05,0,0),(l/2+.05,0,0)],.013,X.or_,res=2)]; return lot(ici(O,tuple(p),a))
def oriflamme(p,s,h=1.42,l=.36,hb=.86,ph=0.):
    """la longue bannière de bataille : une hampe de bambou, sa traverse, l'étoffe du camp tenue le long des deux, qui pend vers le côté s"""
    p=A3(*p); z=h-.06; u0=.030
    f=lambda u,v:A3(s*(u0+u*l),(.016+.026*v)*sin(v*5.2+u*3.1+ph)*(.25+.75*u)+.030*u*u*sin(v*3.3+ph*1.7),z-.02-v*hb-.05*u*v)
    O=[grille('ori',f,14,34,X.tenture,lambda u,v:(.16+.68*(u if s>0 else 1-u),1-v)),tube('hmp',[(0,0,0),(0,0,h*.5),(0,0,h)],lambda t:.021-.005*t,X.bamb,res=5),tube('trv',[(-s*.03,0,z),(s*(l+.06),0,z+.012)],.011,X.ln,res=3)]+spheres([(0,0,h+.018)],.030,X.or_,2)+spheres([(s*(l+.07),0,z+.013)],.016,X.or_,1)
    O+=[tube('atc',[(s*.032,-.004,w-.012),(0,-.026,w),(-s*.026,0,w),(0,.026,w),(s*.032,.004,w-.012)],.0065,X.soie_b,res=1) for w in np.linspace(z-.05,z-hb+.05,6)]+[tube('ath',[(s*w,-.014,z-.030),(s*w,0,z+.020),(s*w,.014,z-.030)],.0065,X.soie_b,res=1) for w in(.10,.22,.34)]
    for o in O: o.matrix_basis=M.Translation(tuple(p))@o.matrix_basis
    return lot(O)
TD={}
def tete_dragon(s=1.28,ouvre=.52):
    """la tête du grand dragon, coulée en bronze : cornes, crinière de flammes, crocs ; le museau vers -Y"""
    import samourais_dragon as SD
    if not TD: SD.sculpte_tete_s(.0085 if not FIN else .0055)
    T0=M.Translation((0,-.10,.02))@M.Rotation(rad(-3),4,'X')@M.Scale(s,4); gr=lambda q,nom:objet(nom,q[0],[tuple(map(int,f)) for f in q[1]],X.br); O=[gr(SD.TETE['haut'],'tdh')]; dt=SD.Tubes(6); or_=SD.Tubes(8); me=SD.Meches(); random.seed(5); Y_=[]
    for k in(-1,1):
        Y_+=spheres([(k*.089,-.122,.058)],.0255,X.or_,2)+spheres([(k*.104,-.139,.060)],.011,X.nuit,2)+spheres([(k*.036,-.474,.020)],.0105,X.nuit,1); or_.met(SD.lig([(k*.070,-.205,.054),(k*.108,-.140,.086),(k*.110,-.055,.114),(k*.084,.040,.128)],18),lambda t:.0045+.0120*sin(pi*t)); or_.met(SD.lig([(k*.104,.060,-.055),(k*.112,-.040,-.050),(k*.088,-.140,-.046),(k*.066,-.260,-.046),(k*.056,-.380,-.048)],24),lambda t:.0110*(1-t*.5))
        dt.met([(k*.030,-.450,-.040),(k*.031,-.462,-.080),(k*.027,-.456,-.116)],lambda t:.0135*(1-t)+.001); [dt.met([(k*(.055-.0015*i),-.17-.040*i,-.040),(k*(.054-.0015*i),-.172-.040*i,-.070-.010*(i%2))],lambda t:.0105*(1-t)+.001) for i in range(7)]
        for i in range(11): a=i/10; me.met((k*(.100-.020*a),.02+.05*a,.060-.150*a),(k*.85,.75,.30-.95*a),(k*.2,.2,1.),.55,.20+.05*(i%2),.034,.30,.55,.9)
        for i in range(4): me.met((k*(.030+.018*i),.0+.02*i,.100),(k*.35,.75,.75),(0,1,.3),.4,.20+.04*(i%2),.030,.30,.55,.8)
        for i in range(3): me.met((k*(.055+.012*i),-.300+.05*i,-.050),(k*.75,.30,-.55),(0,.6,.8),.6,.085,.018,.2,.55)
    co=SD.Tubes(12); [co.met(SD.lig([(k*x,y,z) for x,y,z in P],26),r) for k in(-1,1) for P,r in(([(.052,.010,.085),(.092,.090,.160),(.125,.200,.205),(.120,.300,.275)],lambda t:.0300*(1-t)**.62+.003),([(.112,.150,.190),(.165,.190,.250),(.175,.215,.320)],lambda t:.0150*(1-t)**.6+.002))]
    B=[gr(SD.TETE['bas'],'tdb')]; db=SD.Tubes(6); [db.met([(k*(.050-.0028*i),-.16-.036*i,-.050),(k*(.049-.0028*i),-.163-.036*i,-.022+(.030 if i==6 else 0))],lambda t:.0100*(1-t)+.001) for k in(-1,1) for i in range(7)]; B+=[db.fin(X.or_,'dts'),boite('lan',-.036,.036,-.36,.04,-.060,-.042,X.lr,.008)]; ba=SD.Meches(); [ba.met(((i-3)*.012,-.380+.05*(i%2),-.078),((i-3)*.05,.25,-1),(0,.7,.3),.5,.12,.020,.3,.55) for i in range(7)]; B.append(ba.fin(X.br,nom='brb'))
    q=M.Translation((0,.050,-.050))@M.Rotation(ouvre,4,'X')@M.Translation((0,-.050,.050))
    for o in B: o.matrix_basis=q@o.matrix_basis
    O+=B+Y_+[dt.fin(X.or_,'crc'),or_.fin(X.or_,'jon'),co.fin(X.or_,'crn'),me.fin(X.br,nom='crs'),boite('pal',-.052,.052,-.40,.05,-.052,-.036,X.nuit,.012)]; TD[1]=1
    for o in O: o.matrix_basis=T0@o.matrix_basis
    return O
def belier_dragon():
    graine(71); random.seed(71); O=[]; xs=.62; Y0,Y1=-1.50,1.50; zb=.52; zt=1.74
    for s in(-1,1):      # les longerons, leurs plaques gravées, les bouts ferrés
        a,b=(s*xs,Y0-.12,zb),(s*xs,Y1+.12,zb); O+=[poutre(a,b,.095,.120,X.lb2)]+[f for t in(.02,.50,.98) for f in bague_p(a,b,t,.095,.120,ep=.045)]
        for y in(-.98,-.42,.42,.98): O+=plaque_g((s*(xs+.097),y,zb),(0,s,0),(0,0,1),.34,.125)
    for y in(Y0,-.52,.52,Y1): a,b=(-xs-.14,y,zb+.02),(xs+.14,y,zb+.02); O+=[poutre(a,b,.075,.085,X.lb)]+bague_p(a,b,.025,.075,.085)+bague_p(a,b,.975,.075,.085)
    for k,y in((-1,Y0-.08),(1,Y1+.08)): O+=plaque_g((0,y,zb+.02),(-k,0,0),(0,0,1),.46,.12)
    O+=[amas('pla',[((s*(.36+.12*j),0,zb+.115),(.052,1.45,.016),0) for s in(-1,1) for j in range(2)],X.clair_,.006)]
    for y in(-1.30,0,1.30):
        for s in(-1,1):
            a,b=(s*xs,y,zb+.10),(s*xs,y,zt); O+=[poutre(a,b,.075,.075,X.lb)]+bague_p(a,b,.05,.075,ep=.055)+bague_p(a,b,.93,.075,ep=.030)
            if y: g=1 if y>0 else -1; O+=[poutre((s*xs,y-.62*g,zb+.12),(s*xs,y-.05*g,zt-.62),.040,.045,X.lr)]
            O+=console((s*(xs+.02),y,zt-.02),s)
        O+=[poutre((-xs-.26,y,zt+.13),(xs+.26,y,zt+.13),.062,.075,X.lb2)]+[f for t in(.03,.97) for f in bague_p((-xs-.26,y,zt+.13),(xs+.26,y,zt+.13),t,.062,.075)]
    for s in(-1,1): a,b=(s*xs,Y0-.16,zt+.02),(s*xs,Y1+.16,zt+.02); O+=[poutre(a,b,.060,.080,X.lr)]+bague_p(a,b,.02,.060,.080)+bague_p(a,b,.98,.060,.080)+[poutre((s*xs,Y0,zb+.42),(s*xs,Y1,zb+.42),.032,.040,X.lb)]
    for k,y in((-1,Y0-.06),(1,Y1+.06)):      # les pignons : une planche noire, des lattes rouges, un ornement d'or
        q=QX-.20; O+=[objet('pig',[(-q,y,zt+.20),(q,y,zt+.20),(.0,y,FZ-.10)],[(0,1,2)[::-k]],X.ln,False),poutre((-q-.02,y+k*.03,zt+.18),(q+.02,y+k*.03,zt+.18),.040,.060,X.lr),poutre((0,y+k*.02,zt+.22),(0,y+k*.02,FZ-.14),.035,.020,X.lr)]+[poutre((e*.36,y+k*.015,zt+.22),(e*.36,y+k*.015,zt+.52),.022,.014,X.lr) for e in(-1,1)]+plaque_g((0,y+k*.095,zt+.18),(-k,0,0),(0,0,1),.40,.095)
    O+=toit_s()
    for s in(-1,1):      # les tentures et les glands rouges
        for i,y in enumerate((-.98,-.335,.335,.98)): O+=tenture_((s*(xs+.115),y,zt-.06),.54,.82,s*pi/2,i*1.7+s,.6)
        for y in(-1.40,-.655,.0,.655,1.40): O+=gland_e((s*(xs+.15),y,zt-.02),.20,.040)
        for y in(Y0-.20,Y1+.20): O+=[tube('cgl',[(s*.80,y,EZ-.02),(s*.80,y,EZ-.12)],.008,X.rouge,res=1)]+gland_e((s*.80,y,EZ-.12),.22,.044)
    for s in(-1,1): O+=[tube('bra',[(s*xs,Y1+.08,zb+.06),(s*xs,Y1+.42,zb+.20),(s*xs,Y1+.62,zb+.34)],.040,X.lr,res=4),*spheres([(s*xs,Y1+.64,zb+.355)],.052,X.or_,2)]
    O+=[tube('brt',[(-xs-.02,Y1+.56,zb+.30),(xs+.02,Y1+.56,zb+.30)],.034,X.lr,res=4)]
    def anime(g,x,m):
        import samourais as SA; P=essieux_s((-1.02,1.02),xs+.27,.42,m['roule']); d=m['elan']; L_=1.05; zp=zt+.08; a=asin_(d/L_); h=zp-L_*cos(a)+.10; c=V((0,d,h)); r=.165; O2=[tube('trc',[c+V((0,-1.98,0)),c+V((0,-.6,.006)),c+V((0,.7,-.006)),c+V((0,1.58,0))],lambda s:r*(1.02-.10*s),X.tronc,res=8),tube('aub',[c+V((0,1.56,0)),c+V((0,1.62,0))],r*.86,X.clair_,res=8)]
        for y,e,mt in((-1.90,.060,X.or_),(-1.72,.030,X.br),(-.62,.030,X.ferb),(.62,.030,X.ferb),(1.48,.045,X.or_)): o=rond('cel',(0,0,0),[(r*1.00,-e),(r*1.18,-e),(r*1.18,e),(r*1.00,e)],mt,24); o.matrix_basis=M.Translation(c+V((0,y,0)))@M.Rotation(pi/2,4,'X'); O2.append(o)
        n=26; vs=[(c.x+r*1.10*cos(tau*i/n),c.y+y,c.z+r*1.10*sin(tau*i/n)) for y in(-1.86,-1.58) for i in range(n+1)]; o=objet('gra',vs,[(i,i+1,n+2+i,n+1+i) for i in range(n)],X.g_or); o.data.attributes.new('bro','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array([(i/n*.62,v,0) for v in(0,1) for i in range(n+1)],'f4').ravel()); O2.append(o)
        for y0 in(-1.50,1.18): O2+=[tube('cbl',[c+V((r*1.13*cos(tau*i/14),y0+.26*i/98,r*1.13*sin(tau*i/14))) for i in range(99)],.0205,X.cordb,res=2)]      # le gros cordon bleu enroulé
        t=tete_dragon(1.42,.50)
        for o in t: o.matrix_basis=M.Translation(c+V((0,-1.92,0)))@o.matrix_basis
        O2=lot(O2+t)
        for y in(-1.06,-.90,.90,1.06):
            for s in(-1,1): O2+=[cordes((s*.34,y,zp),c+V((s*r*1.05,y,.02)),.021)]
            O2+=[tube('lia',[c+V((r*1.14*cos(tau*i/12),y,r*1.14*sin(tau*i/12))) for i in range(13)],.026,X.cordage,res=2)]
        return P+O2
    return O,anime
# ---- la catapulte
def bambous(a,b,r=.036,n=3,noeud=.30,ec=.98):
    """un faisceau de bambous de a vers b, les nœuds décalés"""
    a,b=A3(*a),A3(*b); d=nz(b-a); l=np.linalg.norm(b-a); u=nz(np.cross(d,(1.,0,0) if abs(d[0])<.8 else (0,1.,0))); w=np.cross(d,u); O=[]; K=12
    for i in range(n):
        c=(u*cos(tau*i/n+.5)+w*sin(tau*i/n+.5))*(r*ec*(1/ math.sin(pi/n) if n>1 else 0)); m=int(l/.022); T=np.linspace(0,1,m+1); ph=i*.37; P=[]; Q=[]
        for t in T: f=(t*l/noeud+ph)%1; e=1+.16*exp_(-((f-.0)/.045)**2)+.16*exp_(-((f-1.)/.045)**2); P+=[tuple(a+d*l*t+c+(u*cos(tau*k/K)+w*sin(tau*k/K))*r*e) for k in range(K)]; Q+=[t*l/noeud+ph]*K
        F=[(j*K+k,j*K+(k+1)%K,(j+1)*K+(k+1)%K,(j+1)*K+k) for j in range(m) for k in range(K)]+[tuple(range(K))[::-1],tuple(m*K+k for k in range(K))]; o=objet('bmb',P,F,X.bamb); o.data.attributes.new('noeud','FLOAT','POINT').data.foreach_set('value',np.array(Q,'f4')); O.append(o)
    return O
def exp_(x): return math.exp(x) if x>-40 else 0.
def ligature(a,b,t,r,l=.10,mat=None,e=.012):
    """un lien serré en hélice autour d'une pièce, à la fraction t"""
    a,b=A3(*a),A3(*b); d=nz(b-a); u=nz(np.cross(d,(1.,0,0) if abs(d[0])<.8 else (0,1.,0))); w=np.cross(d,u); c=a+(b-a)*t; n=max(3,int(l/(e*1.9))); return [tube('lig',[tuple(c+d*(-l/2+l*i/(n*12))+(u*cos(tau*i/12)+w*sin(tau*i/12))*r) for i in range(n*12+1)],e,mat or X.cordage,res=2)]
def filet(c,r,haut,pierre=True,mou=0.):
    """la pierre dans son filet de corde ; haut : le point où pendent les quatre brins"""
    c,h=A3(*c),A3(*haut); z=nz(h-c); x=nz(np.cross(z,(0,1.,0)) if abs(z[1])<.9 else np.cross(z,(1.,0,0))); y=np.cross(z,x); O=[]; e=.0135; k=1.05 if pierre else .55; HB=2.25 if pierre else 1.85
    if pierre: o=spheres([(0,0,0)],r*.985,X.pierre_e,4)[0]; R=np.random.default_rng(4); q=np.array([v.co for v in o.data.vertices]); D_=nz_(R.normal(0,1,(26,3))); f=np.min(1.0-np.clip((q/np.linalg.norm(q,axis=1,keepdims=True))@D_.T-.72,0,1)*.55,1); [setattr(v,'co',V(tuple(p*g))) for v,p,g in zip(o.data.vertices,q,f)]; o.matrix_basis=M.Translation(tuple(c)); O.append(o)
    P=lambda a,b:c+(x*cos(a)*sin(b)+y*sin(a)*sin(b)-z*cos(b))*r*k*(1 if pierre else (.55+.45*sin(b)))
    for i in range(8): O.append(tube('fil',[tuple(P(tau*i/8+.18*sin(j*pi/4)*(1 if i%2 else -1),b)) for j,b in enumerate(np.linspace(.12,HB,13))],e*.8,X.cordage,res=1))
    for b in(.50,.95,1.40,1.85): O.append(tube('fic',[tuple(P(tau*i/24,b)) for i in range(25)],e*.8,X.cordage,res=1))
    O.append(tube('fih',[tuple(P(tau*i/24,HB)) for i in range(25)],e*1.25,X.cordage,res=2)); O+=[tube('fib',[tuple(P(tau*i/4,HB)),tuple(h*.55+P(tau*i/4,HB)*.45),tuple(h)],e*1.05,X.cordage,res=1) for i in range(4)]; return O
def nz_(a): return a/np.linalg.norm(a,axis=1,keepdims=True)
def catapulte_bambou():
    graine(72); random.seed(72); O=[]; xs=.54; Y0,Y1=-1.22,1.28; zb=.50; yp=.06; zt=1.86
    for s in(-1,1):
        a,b=(s*xs,Y0-.14,zb),(s*xs,Y1+.14,zb); O+=[poutre(a,b,.090,.125,X.lb2)]+[f for t in(.025,.50,.975) for f in bague_p(a,b,t,.090,.125,ep=.045)]
        for y in(-.60,.62): O+=plaque_g((s*(xs+.092),y,zb),(0,s,0),(0,0,1),.40,.13)
    for y in(Y0,.04,Y1): a,b=(-xs-.13,y,zb),(xs+.13,y,zb); O+=[poutre(a,b,.075,.095,X.lb)]+bague_p(a,b,.025,.075,.095)+bague_p(a,b,.975,.075,.095)
    for k,y in((-1,Y0-.077),(1,Y1+.077)): O+=[o for e in(-.25,.25) for o in plaque_g((e,y,zb),(-k,0,0),(0,0,1),.34,.115)]
    # le chevalet : deux A de laque doublés de bambous, qui se rejoignent sous l'axe
    xh=.27
    for s in(-1,1):
        T=A3(s*xh,yp,zt); av,ar=A3(s*xs,Y0+.34,zb+.10),A3(s*xs,Y1-.30,zb+.10)
        for p in(av,ar): O+=[poutre(tuple(p),tuple(T),.062,.070,X.lb)]+bague_p(tuple(p),tuple(T),.05,.062,.070,ep=.05)
        for p,g in((av,-1),(ar,1)): a,b=p+A3(s*.02,g*.20,.0),T+A3(s*.015,g*.13,-.10); O+=bambous(a,b,.030,2,.27)+[o for t in(.10,.52,.90) for o in ligature(a,b,t,.066,.085,X.rouge if t==.52 else None)]
        O+=[poutre(tuple(T+A3(0,-.17,-.02)),tuple(T+A3(0,.17,-.02)),.085,.095,X.lr)]+bague_p(tuple(T+A3(0,-.17,-.02)),tuple(T+A3(0,.17,-.02)),.10,.085,.095)+bague_p(tuple(T+A3(0,-.17,-.02)),tuple(T+A3(0,.17,-.02)),.90,.085,.095)+rondelle(T+A3(s*.090,0,0),(s,0,0),.060,.02,X.br)
        q=.46; a,b=av+(T-av)*q,ar+(T-ar)*q; O+=[poutre(tuple(a+A3(0,-.16,0)),tuple(b+A3(0,.16,0)),.045,.055,X.lb2)]+bague_p(tuple(a+A3(0,-.16,0)),tuple(b+A3(0,.16,0)),.03,.045,.055)+bague_p(tuple(a+A3(0,-.16,0)),tuple(b+A3(0,.16,0)),.97,.045,.055)
        # les couleurs du camp : deux tentures au dragon sous la traverse de chaque flanc, une longue bannière à chaque coin arrière
        for k in(-1,1): O+=tenture_((s*(abs(a[0])+.062),(a[1]+b[1])/2+k*.215,a[2]-.050),.37,.47,s*pi/2,k*1.3+s,.25)
        O+=[poutre((s*(xs+.02),Y1+.045,zb+.06),(s*(xs+.02),Y1+.045,zb+.34),.042,.042,X.lr)]+bague_p((s*(xs+.02),Y1+.045,zb+.06),(s*(xs+.02),Y1+.045,zb+.34),.93,.042,.042)+oriflamme((s*(xs+.02),Y1+.045,zb+.30),s,ph=s*.9+.4)
        O+=gland_e(tuple(b+A3(s*.05,.17,-.02)),.20,.042,X.cordb)+gland_e(tuple(a+A3(s*.05,-.17,-.02)),.20,.042,X.cordb)
    for t,g in((.46,-1),(.46,1),(.80,1)): p=(A3(xs,Y0+.34 if g<0 else Y1-.30,zb+.10)); q=p+(A3(xh,yp,zt)-p)*t; a,b=(-q[0]-.15,q[1],q[2]),(q[0]+.15,q[1],q[2]); O+=[poutre(a,b,.048,.058,X.lr)]+bague_p(a,b,.03,.048,.058)+bague_p(a,b,.97,.048,.058)
    a,b=(-xh-.10,yp,zt),(xh+.10,yp,zt); O+=[tube('axe',[a,b],.046,X.br,res=5)]
    # les pierres de réserve et la corde lovée
    O+=[amas('pla',[((-.40+.115*i,.70,zb+.108),(.050,.52,.016),0) for i in range(8)],X.clair_,.006)]+spheres([(-.26,.60,zb+.235),(-.02,.72,zb+.235),(-.22,.86,zb+.235),(-.16,.72,zb+.40)],.112,X.pierre_e,2)+[corde((.30,.98,zb+.15+.030*i),.11-.004*i,.017) for i in range(4)]
    yt,zu=Y0+.12,zb+.42      # le treuil, à l'avant
    for s in(-1,1): O+=[poutre((s*(xs-.02),yt,zb+.10),(s*(xs-.02),yt,zu+.14),.055,.080,X.lb)]+bague_p((s*(xs-.02),yt,zb+.10),(s*(xs-.02),yt,zu+.14),.93,.055,.080)
    def anime(g,x,m):
        P=essieux_s((-.90,.94),xs+.27,.40,m['roule']); u=(m['bras']-.17)/1.43; th=rad(47)+rad(88)*max(0,u)-rad(34)*(rampe(x,[(0,0),(.075,1),(.13,.0),(1,0)]) if g=='attaque' else 0); c=A3(0,yp,zt); d=A3(0,cos(th),sin(th)); n=A3(0,-sin(th),cos(th)); a,b=c-d*.62,c+d*1.62; mi=c+d*1.02
        Q=bambous(a,c+d*1.30,.046,3,.33)+[o for t in(.05,.24,.42,.60,.78,.94) for o in ligature(a,c+d*1.30,t,.098,.10,X.rouge if t in(.24,.60) else None,.013)]+[poutre(tuple(mi),tuple(b),.055,.060,X.lr)]+[f for t in(.06,.5,.94) for f in bague_p(tuple(mi),tuple(b),t,.055,.060,ep=.022)]+[tube('crc',[tuple(b-d*.03),tuple(b+d*.06+n*.02),tuple(b+d*.08-n*.05)],.022,X.br,res=3)]
        Q+=[poutre(tuple(a-A3(.13,0,0)),tuple(a+A3(.13,0,0)),.060,.070,X.lb2)]+bague_p(tuple(a-A3(.13,0,0)),tuple(a+A3(.13,0,0)),.06,.060,.070)+bague_p(tuple(a-A3(.13,0,0)),tuple(a+A3(.13,0,0)),.94,.060,.070); Q=lot(Q)
        # le filet : il pend, puis traîne derrière le bras qui part, et lâche la pierre
        v=A3(0,0,-1.)
        if g=='attaque': w=rampe(x,[(0,0),(.075,0),(.115,1),(.20,.8),(.34,0),(1,0)]); v=nz(v*(1-w)+(d*.55-n*.85)*w); v=nz(v+A3(0,.55*sin((x-.2)*40)*exp_(-(x-.2)*9) if x>.2 else 0,0))
        if g=='marche': v=nz(v+A3(0,.07*sin(tau*x),0))
        if g=='touche': v=nz(v+A3(0,.25*sin(pi*x),0))
        t=b+d*.05-n*.03; Q+=lot(filet(t+v*(.42 if m['boulet'] else .38),.190,t,m['boulet']))
        k=A3(0,yt,zu); Q+=[cordes(tuple(a+A3(s*.10,0,0)),tuple(k+A3(s*.10,0,.09)),.018,m['mou']*.6) for s in(-1,1)]
        T_=[rond('tam',(0,0,0),[(.001,-xs-.20),(.045,-xs-.20),(.045,-xs-.02),(.040,-xs-.02),(.040,-.34),(.085,-.33),(.085,.33),(.040,.34),(.040,xs+.02),(.045,xs+.02),(.045,xs+.20),(.001,xs+.20)],X.lr,18)]+[anneau('enr',(0,0,-.250+.036*i),.082,.112,.034,X.cordage,16) for i in range(14)]+[rond('trd',(0,0,z),[(.04,-.022),(.165,-.022),(.175,-.012),(.175,.012),(.165,.022),(.04,.022)],mt,26) for z,mt in((-.36,X.lr),(-.30,X.ln),(.30,X.ln),(.36,X.lr))]
        for o in T_: o.matrix_basis=M.Rotation(pi/2,4,'Y')@o.matrix_basis
        T_+=[tube('lev',[(s*(xs+.17),-.30*cos(e),-.30*sin(e)),(s*(xs+.17),.30*cos(e),.30*sin(e))],lambda u:.022-.005*abs(2*u-1),X.lr,res=4) for s in(-1,1) for e in(.4,.4+pi/2)]
        for o in T_: o.matrix_basis=M.Rotation(m['treuil'],4,'X')@o.matrix_basis
        return P+Q+lot(ici(T_,tuple(k)))
    return O,anime
POUR={'sam-belier':dict(f=belier_dragon,base='belier',ech=.90,cadre=(800,720,400,460),gestes=GESTES['belier'],mat=mat_sam),'sam-catapulte':dict(f=catapulte_bambou,base='catapulte',cadre=(660,740,330,490),gestes=GESTES['catapulte'],mat=mat_sam)}
