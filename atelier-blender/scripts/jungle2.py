# jungle2.py : la suite de l'armée des Océlans : le colosse à la masse de pierre, torse nu et peint, deux têtes de jaguar en pierre aux épaules.
from jungle import *; from jungle import _joint,_poids,_brode,_bro,_tour,_axe,_sep,_g
import os; import pierre_jaguar as PJ
from boreens3 import muscles_,sculpte_torse,normales_
from samourais import pan_s; from visages import place,INFO
def pochoir_(m,poses,f='jun-tatouage',force=.90,co=(.010,.008,.008)):
    """des motifs peints, posés sur le corps au repos : [(centre, normale, haut, demi-largeur, demi-hauteur, (u0,u1,v0,v1))] ; chacun n'imprime que la peau qui le regarde"""
    t=m.node_tree; p=principe(m); b=p.inputs['Base Color']; k=b.links[0].from_socket; use=plage(t,bruitr(t,34,4,rug=.75),.30,.52,.55,1.); g=t.nodes.new('ShaderNodeAttribute'); g.attribute_name='nrepos'; r=repos_(t)
    def vec(op,a,q):
        n=t.nodes.new('ShaderNodeVectorMath'); n.operation=op; L(t,a,n.inputs[0]); n.inputs[1].default_value=tuple(q); return n.outputs['Value'] if op=='DOT_PRODUCT' else n.outputs[0]
    for c,n,h,lx,ly,(u0,u1,v0,v1) in poses:
        n=nzv(np.array(n,float)); h=np.array(h,float); h=nzv(h-n*(h@n)); d=np.cross(h,n); q=vec('SUBTRACT',r,c); x=mth(t,'ADD',mth(t,'MULTIPLY',vec('DOT_PRODUCT',q,d),.5/lx),.5); y=mth(t,'ADD',mth(t,'MULTIPLY',vec('DOT_PRODUCT',q,h),.5/ly),.5)
        de=mth(t,'MULTIPLY',mth(t,'MULTIPLY',mth(t,'GREATER_THAN',x,0.),mth(t,'LESS_THAN',x,1.)),mth(t,'MULTIPLY',mth(t,'GREATER_THAN',y,0.),mth(t,'LESS_THAN',y,1.))); de=mth(t,'MULTIPLY',de,mth(t,'LESS_THAN',mth(t,'ABSOLUTE',vec('DOT_PRODUCT',q,n)),.13)); fa=plage(t,vec('DOT_PRODUCT',g.outputs['Vector'],n),.05,.25,0,1)
        v=uv_(t,mth(t,'ADD',mth(t,'MULTIPLY',x,u1-u0),u0),mth(t,'ADD',mth(t,'MULTIPLY',y,v1-v0),v0)); w=mth(t,'MULTIPLY',mth(t,'MULTIPLY',rgb_(t,image_(t,f+'-rel',v,True,True))[1],de),mth(t,'MULTIPLY',fa,mth(t,'MULTIPLY',use,force))); k=mixc(t,w,k,co)
    L(t,k,b); return m
def peinte_(m,co,n,larg,dec,f='jun-tatouage',force=.90,c_=(.010,.008,.008)):
    """la même peinture, enroulée autour d'un membre"""
    t=m.node_tree; p=principe(m); b=p.inputs['Base Color']; a,z=co(t); y=mth(t,'DIVIDE',mth(t,'SUBTRACT',z,dec),larg); v=uv_(t,mth(t,'MULTIPLY',a,n/(2*pi)),y); de=mth(t,'MULTIPLY',mth(t,'GREATER_THAN',y,0.),mth(t,'LESS_THAN',y,1.)); use=plage(t,bruitr(t,34,4,rug=.75),.30,.52,.55,1.)
    L(t,mixc(t,mth(t,'MULTIPLY',mth(t,'MULTIPLY',rgb_(t,image_(t,f+'-rel',v,True,True))[1],de),mth(t,'MULTIPLY',use,force)),b.links[0].from_socket,c_),b); return m
def tete_pierre(X,larg,haut,ep,prof=.034,rond=.62,n=None,nom='pierre'):
    """un bloc de pierre taillé en tête de jaguar, posé à cheval : deux joues (devant, derrière) et le dos qui les relie ; x : la gueule (de 0 à larg), y : devant (-) et derrière (+), z : de -haut à 0"""
    n=n or(96 if FIN else 44); m=int(n*2.3); G=[]; W=np.linspace(-1,1,m); s=np.linspace(0,1,n); dos=ep*.5
    # le profil d'un tour : la joue de devant monte, passe sur le dos, redescend derrière
    L_=haut-dos*rond; arc=pi*dos; T_=2*L_+arc
    for w in W:
        u=(w+1)/2*T_
        if u<L_: q=(-dos,-haut+u); no=(-1.,0.); y=u/(haut)
        elif u>L_+arc: q=(dos,-haut+(T_-u)); no=(1.,0.); y=(T_-u)/haut
        else: a=pi*(u-L_)/arc; q=(-dos*cos(a),-dos*rond+dos*rond*math.sin(a)); no=nzv(np.array([-cos(a)*rond,math.sin(a)])); y=(L_+(haut-L_)*math.sin(a)**.8)/haut
        y=float(np.clip(y,0,1)); yy=np.full(n,y*.97+.01); h=PJ.relief_j(s,yy); av=1.-.75*float(st(y,.93,1.)); sm=float(PJ.bord(y)); fin_=1-.30*s**3; r=(h-.42)*prof*av
        G.append([(x*larg*sm if x>.6 else x*larg*(1+(sm-1)*max(0,(x-.0)/.6)**2) ,q[0]*f+no[0]*e,q[1]+no[1]*e) for x,e,f in zip(s,r,fin_)])
    vs=[p for l in G for p in l]; fs=[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(m-1) for j in range(n-1)]; b=len(vs); k=m//2      # les deux bouts et le dessous : on ferme
    for j in(0,n-1):      # des points à eux : l'arête reste vive
        b=len(vs); vs+=[vs[i*n+j] for i in range(m)]
        for i in range(k): f=(b+i,b+i+1,b+m-2-i,b+m-1-i); len(set(f))==4 and fs.append(f if j else f[::-1])
    o=objet(nom,vs,fs,X.pierre); o.data.update(); return o
def epaules_pierre(A,X,objs,larg=.235,haut=.215,ep=.225,p0=-.045,leve=.020):
    """les deux têtes de jaguar, à cheval sur les épaules, la gueule vers le dehors ; un lit de cuir dessous"""
    O=[]; B=appui(objs)
    for c,s in(('l',1),('r',-1)):
        a,d,h,k,l=axe_bras(A,c); pente=.42; dx=nzv(np.array([s*cos(pente),0,-math.sin(pente)])); hz=nzv(np.array([s*math.sin(pente),0,cos(pente)])); p=a+dx*p0; z=max([q[0].z for q in(b.ray_cast(V((a[0]+s*e,a[1],2.3)),V((0,0,-1)),3.) for b in B for e in(-.03,0,.03)) if q[0] is not None],default=a[2]+.06); p=p+hz*((z-a[2])+leve+.030)
        o=tete_pierre(X,larg,haut,ep); y=np.cross(hz,dx); T=np.eye(4); T[:3,0],T[:3,1],T[:3,2],T[:3,3]=dx,y,hz,p; o.data.transform(M(T.tolist()))
        if np.linalg.det(T[:3,:3])<0: o.data.flip_normals()
        w={'clavicle_'+c:.62,'upperarm_'+c:.28,'spine_03':.10}; O.append(coud(o,A,lambda q,w=w:w))
        cu=boite('lit',.004,larg*.62,-ep*.40,ep*.40,-.052,-.030,X.cuirn,.012); cu.data.transform(M(T.tolist())); O.append(coud(cu,A,lambda q,w=w:w))
    return O
def masse_j(X,r=.158,z=.80):
    """la masse : un boulet de pierre sculpté de glyphes et de deux visages, son col, le manche gainé de cuir et de chanvre ; la main à 0"""
    n,m=(150,76) if FIN else (60,30); from PIL import Image; im=np.asarray(Image.open(f'{os.path.dirname(os.path.dirname(os.path.abspath(__file__)))}/broderies/jun-glyphes-rel.png').convert('RGB'),float)[:,:,0]/255; hh,ww=im.shape; G=[]
    for i in range(m):
        t=pi*(i+.0)/(m-1); y=-cos(t); l=[]
        for j in range(n):
            a=2*pi*j/n; u=(a/(2*pi)*3)%1; v=(t/pi*1.5)%1; g=im[int(v*(hh-1)),int(u*(ww-1))]; 
            for a0 in(-pi/2,pi/2):      # les deux visages
                U=((a-a0+pi)%(2*pi)-pi)*math.sin(t)/.62; Vv_=(t-pi/2)/.62; d=max(abs(U),abs(Vv_))
                if d<1.12: w=1-float(st(d,.94,1.06)); g=g*(1-w)+w*(.55+.60*float(face_h(np.array(U),np.array(-Vv_)))) if d>0 else g
            q=r*(1+.105*(g-.55)*math.sin(t)**.5); l.append((q*math.sin(t)*cos(a),q*math.sin(t)*math.sin(a),z+q*y))
        G.append(l)
    O=[grille('boulet',G,X.pierre)]; b=z-r; ro=masque_j(X,.078,.078,.034,X.pierre,True); ro.data.transform(M(((1,0,0,0),(0,0,1,0),(0,-1,0,z+r*.93),(0,0,0,1)))); O.append(ro)
    O+=[revolution('col',[(.030,b-.120),(.050,b-.112),(.056,b-.070),(.066,b-.020),(.088,b+.018),(.090,b+.035),(.060,b+.040)],X.pierre,18)]
    for s in(1,-1): O.append(tube('anse',[(s*(.050+.034*math.sin(q)),0,b-.050-.040*cos(q)) for q in np.linspace(.15,pi-.15,9)],.017,X.pierre,res=2))
    O+=[tube('manche',[(0,0,q) for q in np.linspace(-.36,b-.05,12)],.0215,X.bois_j,res=3),tube('gaine',[(0,0,q) for q in np.linspace(-.24,.30,90)],lambda u:.0232+.0016*math.sin(u*170),X.cuirn,res=2)]+[tours_(.0235,q,h,mt,.0055) for q,h,mt in((-.270,.050,X.chanvre),(.325,.050,X.chanvre),(b-.140,.055,X.chanvre),(-.315,.030,X.bleu_j))]+[revolution('pommeau',[(.001,-.392),(.024,-.388),(.032,-.372),(.032,-.350),(.022,-.340)],X.jade,18)]; return _joint('pic',O)
def colosse_j(X):
    """le colosse : torse nu et peint de clés noires, épaules de pierre en têtes de jaguar, grand masque de jade à la ceinture, pagne du camp, la masse de pierre"""
    matieres_jungle(X); X.guetre_n=None; A=corps_sam(X,1.26,.72,'jun-guerrier',nue=True); zc,dz,kz,ep,kx=A['mes']['zc'],A['dz'],A['kz'],A['mes']['ep'],A['kx']; B_=A['B']; muscles_(X.chair)
    cu=(np.array(B_['thigh_l'][0]),np.array(B_['thigh_l'][1])); lc=float(np.linalg.norm(cu[1]-cu[0])); lb=float(np.linalg.norm(manche_(A)[1])); loin=lambda t,z,op,x:mth(t,'ADD',z,mth(t,'MULTIPLY',mth(t,op,mth(t,'ABSOLUTE',_sep(t).outputs[0]),x),9.))
    peinte_(X.chair,lambda t:(lambda q:(q[0],loin(t,q[1],'LESS_THAN',.215*kx)))(_axe(t,*manche_(A))),1.,-.150,lb*.98); peinte_(X.chair,lambda t:(lambda q:(q[0],mth(t,'ADD',q[1],mth(t,'MULTIPLY',mth(t,'GREATER_THAN',_sep(t).outputs[2],zc-.06),9.))))(_axe(t,cu[0],cu[1]-cu[0],P3_(0,-1,0))),1.,-.215,lc*.93)
    H=[]
    for s in(1,-1): H+=[((s*.092*kx,-.12,ep-.115),(s*.22,-1,.18),(0,0,1),s*.050,.036,(.0,.25,.40,.86)),((s*.128*kx,-.09,zc+.150),(s*.75,-1,.0),(s*1.,0,.0),.074,.034,(.0,.5,.42,.84))]
    q=lambda u,v:tuple(place(A,INFO['jun-guerrier']['milieu']+u,INFO['jun-guerrier']['oeil'][0]+v)); H+=[(q(s*62,34),(s*.45,-1,0),(s*.25,0,1),s*.017,.0060,(.20,.36,.13,.165)) for s in(1,-1)]+[(q(s*66,52),(s*.45,-1,0),(s*.25,0,1),s*.017,.0060,(.20,.36,.13,.165)) for s in(1,-1)]
    pochoir_(X.chair,H); X.guetre_n=bande_m(coton_('guetre_n'),lambda t:_axe(t,*jambe_(A)),1.,-.105*kz,'jun-grecque-n',float(jambe_(A)[0][2]-.315*kz))
    O=[normales_(sculpte_torse(A,peau(A,'peau',lambda C,D:C[:,2]>-1,X.chair)))]; J=jupe_j(A,X,X.cuirn,.775,d=.014,frange=0,evase=.05,amp=.012); O+=J; tr_=peau(A,'tronc',lambda C,D:tors_(D)+D['thigh_l']+D['thigh_r']>.60,X.chair); Ta=Taille([J[0],tr_],zc-.14,zc+.14); jette([tr_]); A['tronc_bas']=Ta
    O+=[pan_s(A,X,a,w,b,ec=.018,mat=mt,uv=u,evase=.12) for a,w,b,mt,u in((180,.125,.470,X.b_cadre,(0,1,0,1)),(34,.046,.660,X.b_natte,(0,.4,.3,.6)),(-34,.046,.660,X.b_natte,(.5,.9,.3,.6)))]; P=pan_brode(A,X,appui(J[:1]),.430,X.b_cadre,.108,ec=.030,zh=zc-.020); O+=[P,frange_pan(A,P,.085,X.frange,pas=.0065)]
    for i,a in enumerate((66,-66,112,-112)): O.extend(touffe_hanche(A,X,Ta,a,zc-.020,.34,n=5,graine=i,ec=.024,w=.026,ouvre=22.))
    O+=obi(A,X,Ta,zc+.040,.064,X.bleu_j,ec=.012)+[ceinture_j(A,Ta,zc+.000,.066,X.cuir,.021,ep=.012)]+[ceinture_j(A,Ta,zc+k*.034,.010,X.cuirn,.026,ep=.010) for k in(1,-1)]
    def pose_c(o,a,z,ec): return pose_taille(A,o,Ta,a,z,ec)
    O.append(pose_c(masque_j(X,.098,.086,.046,X.jade),0,zc+.004,.036)); O+=[pose_c(o,a,zc+.002,.031) for a in(47,-47,96,-96) for o in(masque_j(X,.037,.037,.014,X.or_,True),)]
    B=appui([O[0]]); Co=collier_j(A,X,B,.098,.132,.086,.0125,.0200,leve=.004); O+=Co; O.append(pendentif(A,X,B,masque_j(X,.050,.050,.018,X.or_,True),sous_collier(Co,.052),.010))
    for s in(1,-1): x=s*.066; z=sous_collier(Co,.0)+.026; b=boite('plaque',-.021,.021,-.013,0,-.026,.026,X.jade,.005); O.append(pendentif(A,X,B,b,z,.012,x))
    O+=epaules_pierre(A,X,[O[0]]); g=lambda c:(lambda C,D:D['lowerarm_'+c]+D['hand_'+c]>.5)
    for c in 'lr': O+=[bande(A,'brassard',*avantbras(A,c,.36,.94),X.cuirn,.012,g(c),groupes=('body',),epais=.008)]+[bande(A,'pierre-bras',avantbras(A,c,k,k)[0],avantbras(A,c,k,k)[1],.040,X.pierre,.022,g(c),groupes=('body',),epais=.016,lisse=2) for k in(.42,.88)]+[bande(A,'jonc',avantbras(A,c,k,k)[0],avantbras(A,c,k,k)[1],.012,X.chanvre,.020,g(c),groupes=('body',),epais=.008) for k in(.55,.75)]+plaque_jade(A,X,c,.65,.022,.030,.014)
    O+=jambiere_j(A,X,X.guetre_n,.425,.315,d=.016,frange=0)+[bande(A,'tour',(0,0,z*kz),(sg*.10,.12*(-1)**i,1),.024,X.chanvre,.015,(lambda sg:lambda C,D:pied_(C,D)&(C[:,0]*sg>0)&(C[:,2]<.60))(sg),groupes=('body',),epais=.010,lisse=2) for i,z in enumerate((.215,.240,.265,.290)) for sg in(1,-1)]+lacees(A,X,.190)
    O+=visage(A,X)+cheveux_s(A,X)+bijoux(A,X)+plumet(A,X,(14,150,1880),(.62,.62,.72),(0,1,-.6),5,.19,ouvre=.42,w=.017,mats=(X.pl_v,X.pl_r)); A['outils']={'pic':masse_j(X)}; A['O']=O; return A
