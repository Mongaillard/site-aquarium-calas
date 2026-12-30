# dragon_os.py : le dragon d'os des Morts-vivants, d'après l'image de référence : vertèbres hérissées, cage de côtes où couve un feu vert, omoplates, grandes ailes en loques,
# crâne cornu, griffes. Il prend les poses du Dragon des étoiles (dragon.py : etat_d) ; ici chaque os est une pièce sculptée une fois, puis posée.
#   dragon_os.py essai <geste@image:dir.dir;...> <sortie.png>      dragon_os.py rendu <geste:dir.dir;...>      dragon_os.py ombre
import dragon as D_; import hydre as H_
from dragon import *
import engins_morts as EM; from engins_morts import _maillage,_pose,_axes,os_attr,corne,nz,reduit,halo,feu,FIN,ATTRS,MM,MO,OS_,TN,M2
from ossements import Champ
from hydre import GESTES
NOM='mor-dragon'; CADRE=(900,820,450,510); TAILLE=1.0
def matieres_os_d():
    EM.mat_mort(); X.os=MM.os_('os_d',c=tuple(q*1.42 for q in MM.OS_C)); X.corne_d=MM.os_('corne_d',c=(.105,.070,.048)); X.griffe=MM.os_('griffe_d',c=(.060,.040,.030)); X.croc=MM.os_('croc_d',c=(.62,.50,.33),sale=.5); X.feu_e=X.feu_v=MM.feu_('feu_d',c=(.015,.72,.12),coeur=(.16,1.,.26),f=1.0,dur=1.6,plein=.80); X.bras_d=X.os; X.os_h=X.os; X.gemme=X.os; X.or_d=X.rouille
    B=tuple(x*(.95 if FIN else .55) for x in M2.BLEU_M); m=TN.etoffe('aile_m',B,1.2,ombre=(.30,.30,.42),ech=2.4,rug=.80); t=m.node_tree; p=next(q for q in t.nodes if q.type=='BSDF_PRINCIPLED'); b=p.inputs['Base Color']; av=b.links[0].from_socket      # la voilure : une peau tannée au bleu du camp, brunie le long des doigts, veinée
    a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='doigt'; n=TN.bruitr(t,3.2,5,(1.,1.,1.),.65); w=MM.math_(t,'ADD',a.outputs['Fac'],MM.math_(t,'MULTIPLY',MM.math_(t,'SUBTRACT',n,.5),.9)); L(t,mixc(t,plage(t,w,.05,.55,.92,0),av,(.070,.050,.036)),b); t2=MM.sale_(m,.55,(.050,.036,.026)); X.aile=MM.dechire_(m,prof=.52,bande_=.20,trous=1.7,graine=71.,effile=2.4,large=.42); X.equipe=[X.aile]
# ---- les os sculptés
PAS=.0032 if FIN else .0050
def _crane_d():
    """le crâne : long museau, orbites profondes, arcades en visière, joues ajourées, pointes ; même repère que la tête du Dragon des étoiles"""
    v=Champ((-.21,-.50,-.13),(.21,.21,.20),PAS); x1=(1.,0,0)
    v.oeuf((0,.045,.030),(.062,.078,.056),.02); v.chaine([(0,-.02,.052),(0,-.10,.050),(0,-.20,.034),(0,-.31,.014),(0,-.40,-.002),(0,-.446,-.018)],[.050,.047,.040,.032,.027,.016],.02)
    for k in(1,-1):
        v.chaine([(k*.062,-.05,-.012),(k*.054,-.17,-.020),(k*.044,-.29,-.026),(k*.028,-.40,-.030),(k*.010,-.442,-.032)],[.022,.022,.020,.017,.014],.016); v.chaine([(k*.026,-.20,.044),(k*.054,-.125,.070),(k*.080,-.045,.088),(k*.094,.030,.088),(k*.086,.085,.072)],[.008,.015,.020,.019,.012],.012)
        v.chaine([(k*.060,-.125,-.010),(k*.092,-.055,-.022),(k*.106,.025,-.020),(k*.092,.090,.000)],[.014,.016,.019,.014],.012); v.chaine([(k*.092,.004,.086),(k*.106,.014,.034),(k*.104,.024,-.012)],[.014,.0125,.015],.010); v.chaine([(k*.050,.085,.040),(k*.078,.115,.010),(k*.082,.085,-.036)],[.022,.018,.014],.014)
        v.oeuf((k*.090,-.046,.032),(.042,.042,.034),.008,-1); v.oeuf((k*.052,-.040,.032),(.026,.034,.028),.012,-1); v.oeuf((k*.070,-.148,.016),(.024,.036,.017),.008,-1); v.oeuf((k*.030,-.398,.014),(.015,.026,.012),.006,-1); v.oeuf((k*.100,.062,.036),(.030,.028,.026),.010,-1)
        for a,b,r in(((.094,.075,-.004),(.185,.165,-.030),.021),((.090,.095,.030),(.170,.205,.045),.019),((.080,.100,-.030),(.135,.185,-.085),.017),((.088,.02,.095),(.128,.085,.150),.015),((.052,-.125,.072),(.075,-.085,.112),.010)): a,b=np.array(a)*(k,1,1),np.array(b)*(k,1,1); m=(a+b)/2+np.array((k*.006,-.004,.004)); v.chaine([a,m,b],[r,r*.62,.0022],.008)
    for y,h,r in((-.36,.030,.008),(-.29,.036,.010),(-.21,.044,.012),(-.13,.050,.013),(-.05,.054,.014),(.03,.058,.015)): z=float(np.interp(y,[-.44,-.31,-.10,.05],[.004,.040,.094,.082])); v.chaine([(0,y,z-.008),(0,y+.012,z+h*.55),(0,y+.034,z+h)],[r,r*.6,.0018],.006,plat=(x1,.6))
    v.use(.0016,.0008,graine=3); v.pique(70,.0016,.0034,graine=5); return v.maille()
def _machoire_d():
    v=Champ((-.13,-.46,-.17),(.13,.15,.01),PAS); x1=(1.,0,0)
    for k in(1,-1): v.chaine([(k*.084,.085,-.030),(k*.082,.030,-.060),(k*.070,-.060,-.080),(k*.052,-.180,-.080),(k*.036,-.300,-.074),(k*.016,-.392,-.066)],[.017,.022,.023,.018,.0155,.016],.012,plat=(x1,.72)); v.chaine([(k*.080,.045,-.080),(k*.092,.100,-.118),(k*.094,.150,-.136)],[.016,.009,.002],.010); v.oeuf((k*.080,-.01,-.062),(.02,.030,.010),.006,-1)
    v.oeuf((0,-.398,-.068),(.024,.024,.018),.014); v.chaine([(0,-.390,-.078),(0,-.385,-.115),(0,-.350,-.148)],[.013,.008,.0018],.008); v.use(.0014,.0007,graine=6); v.pique(30,.0014,.0030,graine=8); return v.maille()
def _vertebre(genre):
    """x de côté, y vers l'arrière de la bête, z vers le dos ; une unité = l'écart entre deux vertèbres"""
    v=Champ((-1.25,-.85,-1.0),(1.25,1.45,1.95),.020 if FIN else .034); x1=(1.,0,0); g=dict(cou=(1.25,.75,.95,.60),dos=(1.05,.40,.62,.0),queue=(1.02,.62,.55,.34))[genre]
    v.chaine([(0,-.47,0),(0,-.30,0),(0,0,0),(0,.30,0),(0,.47,0)],[.42,.38,.29,.38,.43],.06); v.oeuf((0,0,.36),(.25,.36,.22),.10)
    v.chaine([(0,-.08,.38),(0,.05,.38+g[0]*.42),(0,.05+g[1]*.45,.38+g[0]*.80),(0,.10+g[1],.42+g[0])],[.23,.19,.115,.018],.10,plat=(x1,.52))
    for s in(1,-1):
        v.chaine([(s*.22,.0,.10),(s*(.25+g[2]*.42),.12,.06),(s*(.25+g[2]*.75),.32,-.02),(s*(.25+g[2]),.62,-.12)],[.19,.15,.10,.018],.10,plat=((0,0,1.),.75)); v.chaine([(s*.20,-.30,.30),(s*.24,-.56,.34)],[.13,.09],.06); v.chaine([(s*.20,.28,.32),(s*.24,.58,.40)],[.13,.08],.06)
        if genre=='cou': v.chaine([(s*.16,.0,.40),(s*.36,.22,.80),(s*.44,.62,1.12)],[.15,.09,.014],.08)
    if g[3]: v.chaine([(0,-.10,-.30),(0,.06,-.34-g[3]*.55),(0,.36,-.36-g[3])],[.17,.11,.016],.10,plat=(x1,.6))
    v.use(.012,.007,graine=11); P,F,A=v.maille(lissage=.6,rayon=.045); return P,F,A
def pieces():
    f=f'{OS_.SORTIE}/os-dragon{"" if FIN else "-jeu"}.npz'
    if not os.path.exists(f):
        D={}
        for n,q in(('crane',_crane_d()),('mach',_machoire_d()),*((g,_vertebre(g)) for g in('cou','dos','queue'))): P,F,A=q; D[n+'|P']=P.astype('f4'); D[n+'|F']=F.astype('i4'); D.update({f'{n}|{k}':np.asarray(a,'f4') for k,a in A.items()}); print(n,len(P),flush=True)
        np.savez_compressed(f+'.tmp.npz',**D); os.replace(f+'.tmp.npz',f)
    return np.load(f)
_D={}
def piece(n,mat=None):
    def fait(): D=_D.setdefault('d',pieces()); return D[n+'|P'].astype(float),D[n+'|F'],{k:D[f'{n}|{k}'] for k in ATTRS if f'{n}|{k}' in D}
    me=_maillage('dragon-'+n,fait); return me
def os_bete(bas,haut,avant,nom,ep=1.,c=1):
    """un os du cheval (cheval_os.py) posé de bas en haut, son avant tourné vers « avant » ; c : 1 à gauche de la bête, -1 à droite (son miroir)"""
    def fait():
        f=f'{OS_.SORTIE}/os-cheval{"" if FIN else "-jeu"}.npz'; f if os.path.exists(f) else EM.CO.sculpte(FIN); D=np.load(f); k=nom+('' if c>0 else '_d'); P=D[k+'|P'].astype(float); A={q:D[f'{k}|{q}'] for q in ATTRS if f'{k}|{q}' in D}; U=np.linalg.svd(P-P.mean(0),full_matrices=False)[2][0]; U=U if U[2]>0 else -U; y=np.array((0,-1.,0)); y=nz(y-U*(y@U)); x=np.cross(y,U); Q=(P-P.mean(0))@np.stack([x,y,U],1); lo,hi=Q.min(0),Q.max(0); Q-=(lo+hi)/2; return reduit(Q/(hi-lo)[2],D[k+'|F'],A,26000 if FIN else 6000)
    me=_maillage(f'bete-{nom}-{c}',fait); a,b=np.array(bas,float),np.array(haut,float); l=np.linalg.norm(b-a); z=nz(b-a); y=np.array(avant,float); y=nz(y-z*(y@z)); x=np.cross(y,z); return _pose(me,_axes(x,y,z,(a+b)/2,(l*ep,l*ep,l)),'osb')
def noeud_(p,r,axe=(1.,0,0)):
    """une jointure : deux condyles côte à côte, bosselés, pas une bille"""
    def fait():
        v=Champ((-1.5,-1.2,-1.2),(1.5,1.2,1.2),.05 if FIN else .075); [v.oeuf((k*.52,.06*k,.05*k),(.62,.80,.84),.22) for k in(1,-1)]; v.oeuf((0,-.55,.10),(.40,.34,.40),.20); v.use(.050,.028,graine=21); return v.maille(lissage=.6,rayon=.14)
    me=_maillage('dragon-noeud',fait); x=nz(axe); z=nz(np.array((0,0,1.))-x*x[2]) if abs(x[2])<.95 else np.array((0,1.,0)); return _pose(me,_axes(x,np.cross(z,x),z,np.array(p,float),(r,r,r)),'noeud')
# ---- les pièces en place
def file_(c,genre,u0,u1,larg,pas,sens=1):
    """des vertèbres le long de la chaîne c, de u0 à u1 ; larg(r) : leur grosseur, pas : leur écart en part de leur grosseur ; sens : 1 si la chaîne va vers la queue"""
    O=[]; l=c.u; s=u0*l[-1]; me=piece(genre)
    while s<u1*l[-1]:
        at=lambda q,s_=s:np.array([np.interp(s_,l,q[:,k]) for k in range(3)]); w=larg(np.interp(s,l,c.rs)); e=w*pas; p=at(c.C); T=nz(at(c.T))*sens; D=at(c.D); D=nz(D-T*(D@T)); O.append(_pose(me,_axes(np.cross(T,D),T,D,p,(w,e,w)),'vert')); s+=e*.96
    return O
def cotes_(tr,n=11):
    """les côtes, larges devant, courtes derrière, et le bréchet hérissé qui les ferme"""
    O=[]; l=tr.u; L_=l[-1]
    P=lambda s,a,k,m=1.:(lambda C,S,D,T,rs,rh:C+S*k*sin(a)*rs*m+D*cos(a)*rh*m)(*[np.array([np.interp(s,l,q[:,j]) for j in range(3)]) for q in(tr.C,tr.S,tr.D,tr.T)],np.interp(s,l,tr.rs),np.interp(s,l,tr.rh))
    for i in range(n):
        t=i/(n-1); s0=(.13+.60*t)*L_; fin=np.interp(t,[0,.55,1],[2.92,2.78,1.95]); rec=.10+.12*t
        for k in(1,-1): Q=[P(s0+rec*L_*sin(a/3.2*pi*.5)**2*.55,a,k,.98 if a>.4 else .80+.45*a) for a in np.linspace(.10,fin,22)]; O.append(tube('cote',[tuple(q) for q in Q],lambda u:.043*(1-.42*u)*(1+.25*(u<.06))*(1. if t<.6 else .86),X.os,res=3))
    for i in range(7):       # le bréchet : des plaques en pointe, l'une sous l'autre, de la gorge au ventre
        s=(.03+.080*i)*L_; p=P(s,pi,1,1.0); T=np.array([np.interp(s,l,tr.T[:,j]) for j in range(3)]); D=np.array([np.interp(s,l,tr.D[:,j]) for j in range(3)]); O+=[tube('brechet',[tuple(p+D*.05-T*.02),tuple(p-D*.02+T*.06),tuple(p-D*.075+T*.17)],lambda u:.050*(1-u)**.7+.002,X.os,res=3)]
        S_=np.array([np.interp(s,l,tr.S[:,j]) for j in range(3)])
        for k in(1,-1): O.append(tube('brechet',[tuple(p+S_*k*.03+D*.06),tuple(p+S_*k*.085+D*.05+T*.05),tuple(p+S_*k*.15+D*.04+T*.15)],lambda u:.030*(1-u)**.7+.002,X.os,res=2))
    return O
def tete_o(Rm,ouvre,mort):
    O=[_pose(piece('crane'),M.Identity(4),'crane')]; B=[_pose(piece('mach'),M.Identity(4),'mach')]
    for k in(-1,1):
        co=lig([(k*.052,.045,.080),(k*.092,.130,.150),(k*.118,.250,.215),(k*.122,.385,.225),(k*.100,.500,.275),(k*.078,.560,.375)],40); O.append(tube('corne',[tuple(q) for q in co],lambda t:.041*(1-t)**.62*(1+.11*abs(sin(t*34))**3)+.002,X.corne_d,res=5))       # les grandes cornes annelées, la pointe relevée
        for f_,h in((.22,.06),(.36,.055),(.50,.045),(.64,.035)): i=int(f_*39); O.append(tube('ergot',[tuple(co[i]),tuple(co[i]+np.array((k*.02,.02,h*.7))),tuple(co[i]+np.array((k*.03,.055,h)))],lambda t:.013*(1-t)+.001,X.corne_d,res=2))
        O.append(tube('corne',lig([(k*.082,.075,.030),(k*.150,.170,.060),(k*.190,.290,.100)],14),lambda t:.022*(1-t)**.7+.0015,X.corne_d,res=3))
        for i in range(12): f_=i/11; x=.050-.036*f_; g=i in(2,5,9); O.append(tube('dent',[(k*(x+.004),-.150-.026*i,-.040),(k*(x+.002),-.153-.026*i,-.050-(.032 if g else .013)),(k*x,-.150-.026*i,-.056-(.058 if g else .026))],lambda t:.0095*(1-t)**.8+.0008,X.croc,res=2))
        for i in range(10): f_=i/9; x=.044-.032*f_; g=i in(1,6,9); B.append(tube('dent',[(k*(x+.002),-.160-.025*i,-.062),(k*x,-.162-.025*i,-.050+(.020 if g else .008)),(k*x,-.160-.025*i,-.046+(.046 if g else .020))],lambda t:.0085*(1-t)**.8+.0008,X.croc,res=2))
        if mort<.75: O+=spheres([(k*.066,-.048,.034)],.0165,X.braise,2)+[M2.boule_('halo',(k*.080,-.055,.034),.046,X.halo,(1,1,1),4)]
    q=M.Translation((0,.060,-.045))@M.Rotation(ouvre,4,'X')@M.Translation((0,-.060,.045))
    for o in B: o.matrix_basis=q@o.matrix_basis
    O=list(os_attr(O+B))
    for o in O: o.matrix_basis=Rm@o.matrix_basis
    return O
AILE=1.20
def os_aile(c,s,B0):
    """l'aile : la voilure de dragon.py, rongée ; les os du bras sculptés, les doigts noueux, une griffe au poignet"""
    s=dict(s,o=min(1.,s['o']+.20)); S_o=A_(OUV['S']); B=lambda p:B0((A_(p,float)-S_o*A_((np.sign(p[0]) or 1,1,1)))*AILE+S_o*A_((np.sign(p[0]) or 1,1,1)))
    g=D_.gemme_; D_.gemme_=lambda *a,**k:[]
    try: O,_=aile(c,s['o'],s['bat'],B,s['ph'])
    finally: D_.gemme_=g
    v=O[0]; uv=np.empty(len(v.data.vertices)*3,'f4'); v.data.attributes['uv'].data.foreach_get('vector',uv); uv=uv.reshape(-1,3); jf,t=uv[:,0]/3.1,uv[:,1]/6.5; fr=np.abs((jf+.5)%1-.5)*2; v.data.attributes.new('dech','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.stack([jf*.95+(c>0)*7,(1-t)*1.35+.16*(1-fr)**3,jf*0+1],1).astype('f4').ravel()); v.data.attributes.new('doigt','FLOAT','POINT').data.foreach_set('value',(fr*.9+t*.25).astype('f4')); P=np.empty(len(uv)*3,'f4'); v.data.vertices.foreach_get('co',P); v.data.attributes.new('repos','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.stack([jf*.9,t*1.6,jf*0],1).astype('f4').ravel())
    R_=[v]
    for o in O[1:]:
        if o.name.startswith('ourl'): bpy.data.objects.remove(o); continue
        if o.name.startswith('doi'):       # un doigt : trois phalanges, un nœud à chaque jointure
            q=o.data.splines[0]; n=len(q.points)
            for i in range(n): t=i/(n-1); q.points[i].radius=.040*(1-t)**.55*(1+.75*np.exp(-((t-.33)/.040)**2)+.70*np.exp(-((t-.66)/.036)**2)+.45*np.exp(-(t/.04)**2))+.009
        R_.append(o)
    mel=lambda a,b:A_(a)*s['o']+A_(b)*(1-s['o']); S0=A_(OUV['S']); ro=lambda p:S0+A_(((p-S0)[0]*cos(s['bat'])-(p-S0)[2]*sin(s['bat']),(p-S0)[1],(p-S0)[0]*sin(s['bat'])+(p-S0)[2]*cos(s['bat']))); po=lambda p:B(A_(p)*(c,1,1)); E,W=(ro(mel(OUV[k],PLI[k])) for k in 'EW'); S,E,W=po(S0),po(E),po(W); dv=A_(B((0,1,0)))-A_(B((0,0,0)))
    R_+=[os_bete(E,S,-dv,'femur',1.18,c),os_bete(W,E,-dv,'tibia',1.15,c)]; R_+=[noeud_(W,.074,dv),noeud_(E,.084,dv)]
    return R_,S
def monte_o(g,x):
    s=etat_d(g,x); c0=(0,0,1.05); B=lambda p:rot(p,s['tangue'],s['roule'],c0)+s['corps']; Bv=lambda v:rot(A_(v,float)+A_(c0),s['tangue'],s['roule'],c0)-A_(c0); O=[]; mo=s['mort']; pl=lis(.12,.6,mo); dos_=Bv((0,0,1)); ap=1-.12*pl; av_=Bv((0,-1,0))
    tr=Chaine([B(p) for p in((0,-.86,1.04),(0,-.56,1.10),(0,-.16,1.08),(0,.26,1.02),(0,.60,1.00),(0,.84,.97))],[.19,.335,.350,.285,.200,.13],[A_(.22)*ap,.400*ap,.400*ap,.310*ap,.220*ap,.13],dos_,.12,ech=.062)
    ech=[B(p) for p in((0,-.80,1.40),(0,-.52,1.455),(0,-.12,1.435),(0,.26,1.345),(0,.56,1.255),(0,.84,1.120))]; sp=Chaine(ech,[.10]*6,[.10]*6,dos_,.1); O+=file_(sp,'dos',.02,.98,lambda r:.190,.78)
    O+=cotes_(tr)
    q0=ech[-1]; zq=lambda z:z*(1-pl)+.10*pl; Q=[q0,q0+A_((.10*s['queue'],.34,-.24*(1-pl*.6))),A_((.06+.35*s['queue'],1.56,max(.13,zq(.52)))),A_((.26+.5*s['q2'],2.02,max(.10,zq(.26)))),A_((.66+.45*s['q2'],2.30,.14*(1-pl)+.07*pl)),A_((1.06+.35*s['queue'],2.26,.15*(1-pl)+.06*pl)),A_((1.36+.30*s['queue'],2.00,.24*(1-pl)+.06*pl))]
    qu=Chaine(Q,[.160,.150,.118,.092,.066,.044,.022],[.160,.150,.118,.092,.066,.044,.022],(0,0,1),.12,ech=.055); O+=file_(qu,'queue',.02,.985,lambda r:r*1.24,1.02); T_=qu.T[-1]; O.append(tube('dard',[tuple(qu.C[-1]-T_*.05),tuple(qu.C[-1]+T_*.08+A_((0,0,.03))),tuple(qu.C[-1]+T_*.24+A_((0,0,.10)))],lambda u:.034*(1-u)**.7*(1+.8*sin(pi*min(1,u*1.6)))+.0015,X.corne_d,res=3))
    # le bassin, les omoplates, les pattes
    for k,(c,y) in enumerate(PATTES):
        av=y<0; h=B((c*(.30 if av else .26),y,.98 if av else .96)); f=A_((c*(.47 if av else .44),y+(-.08 if av else .06),0))+s['pieds'][k]; po=f+A_((0,.08 if av else .16,(.17 if av else .24)*(1-.55*pl))); m=(h+po)/2; l=np.linalg.norm(h-po); fl=max(0,1.02-l)**.5*.44; ge=m+A_((c*(.12+.02*pl),(.50 if av else -.60)*fl*(1-pl)+(.05 if av else -.09)*(1-pl),.05+.08*pl*(1-pl))); ge[2]=max(ge[2],.12); h,po,ge,Rp=H_.patte(s,k,h,f,(0,.08 if av else .16,(.17 if av else .24)*(1-.55*pl)),ge,.495)
        gch=-c      # la gauche de la bête est du côté des x positifs du cheval ; ici aussi l'avant est vers -Y
        if av: O+=[os_bete(h+av_*.05,B((c*.20,y+.34,1.60)),av_+dos_*.15,'omoplate',1.75,c),os_bete(ge,h,av_,'humerus',2.05,c),os_bete(po,ge+dos_*.05,av_,'radius',1.75,c)]
        else: O+=[os_bete(ge,h+dos_*.03,av_,'femur',1.65,c),os_bete(po,ge,av_,'tibia',1.60,c)]+[tube('ilion',[tuple(B((c*.05,.40,1.32))),tuple(B((c*.17,.36,1.25))),tuple(h+dos_*.05),tuple(B((c*.16,.74,.98))),tuple(B((c*.05,.80,1.00)))],lambda u:.052-.020*sin(pi*u)+.030*(1-abs(2*u-1))**6,X.os,res=3),tube('pubis',[tuple(h),tuple(B((c*.14,.50,.82))),tuple(B((0,.56,.78)))],lambda u:.040-.012*u,X.os,res=3)]
        tr_=np.cross(av_,dos_); O+=[noeud_(ge,.088 if av else .098,tr_),noeud_(po,.074,tr_)]+([] if av else [tube('rotule',[tuple(ge+av_*.085+dos_*.04),tuple(ge+av_*.105),tuple(ge+av_*.080-dos_*.05)],lambda t:.052*sin(pi*(.12+.76*t)),X.os,res=3)])
        for i,a in enumerate((-.78,-.27,.27,.78)):
            u=Rp((sin(a)+c*.06,-cos(a),0)); p0=f+Rp((0,-.02,.062))+u*.055; p1=f+Rp((0,-.03,.074))+u*.185; p2=f+Rp((0,-.03,.046))+u*.275; b_=po+A_((sin(a)*.045,-.01,-.03)); O+=[tube('orteil',[tuple(b_),tuple(b_*.4+p0*.6+A_((0,0,.012))),tuple(p0)],lambda t:.036*(1+.42*abs(2*t-1)**3),X.os,res=3),tube('orteil',[tuple(p0),tuple(p1)],lambda t:.035*(1+.45*abs(2*t-1)**3),X.os,res=3),tube('orteil',[tuple(p1),tuple(p2)],lambda t:.031*(1+.40*abs(2*t-1)**3),X.os,res=3)]+spheres([tuple(p0),tuple(p1)],.046,X.os,2)+[tube('gri',[tuple(p2-u*.02+A_((0,0,.010))),tuple(p2+u*.095+A_((0,0,.032))),tuple(p2+u*.200-A_((0,0,.032)))],lambda t:.041*(1-t)**.7+.002,X.griffe,res=3)]
        O.append(tube('gri',[tuple(po+A_((0,.03,-.03))),tuple(po+A_((0,.13,-.04))),tuple(po+A_((0,.18,-.10)))],lambda t:.026*(1-t)**.7+.002,X.griffe,res=2))
    # le cou, la tête
    b,e,h,v=COU; r=.158; b=B((0,-.72,1.40)); e=Bv(e); u=lis(.10,.55,mo) if mo else 0; e=e*(1-u)+A_((.3,-1,.10))*u; T0=A_(h)+s['d']+s['corps']*(.6,.6,.6*(1-u)); T0[2]=max(T0[2],.16); vi=unit(A_(v)+s['v']); d=np.linalg.norm(T0-b); C=bezier(b,e,T0,vi,.70*d*(1-.40*u),.50*d*(1-.25*u)); ra=np.interp(np.linspace(0,1,26),[0,.14,.45,.86,1],[1.10,1.05,.95,.80,.74])*r; C[:,2]=np.maximum(C[:,2],ra*.92); Dd=unit(A_([(0,1,1)]*26)*(1-u)+A_([(0,.05,1)]*26)*u)
    c=Chaine(C,ra,ra,Dd,.10,ech=.046); O+=file_(c,'cou',.0,.97,lambda r_:r_*1.30,.92,-1); i=len(c.C)-1; T_,D,S=c.T[i],c.D[i],c.S[i]; k=1.30*r/.10; Rm=M(((-S[0]*k,-T_[0]*k,D[0]*k,T0[0]),(-S[1]*k,-T_[1]*k,D[1]*k,T0[1]),(-S[2]*k,-T_[2]*k,D[2]*k,T0[2]),(0,0,0,1))); O+=tete_o(Rm,s['g'],mo)
    if s['feu']>.03:
        q=s['feu']; Fe=[]
        for j in range(16): a=tau*j*.382; e_=(j/15)**.6; l=q*(1.0-.30*e_)*U(.86,1.08); t1=U(0,tau); Fe.append(tube('flamme',[(.115*e_*w**.85*cos(a)+.030*w*sin(t1+w*7),-l*w,.115*e_*w**.85*sin(a)+.030*w*cos(t1+w*6)) for w in np.linspace(0,1,14)],lambda w,e_=e_:.052*(1-.35*e_)*(w+.10)**.62*(1-w)**.75*1.7+.001,X.feu_v,res=4))
        for o in Fe: o.matrix_basis=Rm@M.Translation((0,-.19,-.050))@M.Rotation(.10,4,'X')@o.matrix_basis
        O+=Fe+[(lambda o:(setattr(o,'matrix_basis',Rm@o.matrix_basis),o)[1])(M2.boule_('halo',(0,-.50,-.08),.30*q,X.halo,(1,1.6,1),4))]
    # le feu dans la cage
    if mo<.8:
        f_=1-mo; p=B((0,-.36,.98)); O+=spheres([tuple(p+A_((0,.04,-.04)))],.135*f_,X.gorge,3)+feu(tuple(p-A_((0,0,.14))),.56*f_,9,int(x*8)%5+1,1.6)+[M2.boule_('halo',tuple(p),.36*f_,X.halo,(1,1.25,1),4)]
    for c_ in(-1,1): o_,S_=os_aile(c_,s,B); O+=o_; O.append(tube('coracoide',[tuple(S_),tuple(B((c_*.17,-.26,1.45))),tuple(B((c_*.06,-.20,1.47)))],lambda u:.075-.022*u,X.os,res=3)); O.append(noeud_(S_,.096))
    O=list(os_attr(O))
    return O
def attr_reste(O):
    """les tubes des matières d'os sombres : mêmes attributs que les os sculptés"""
    for o in O:
        if o.type=='CURVE' and o.data.materials and o.data.materials[0] in(X.corne_d,X.griffe,X.croc):
            dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); q=bpy.data.objects.new(o.name,me); bpy.context.collection.objects.link(q); q.matrix_basis=o.matrix_basis.copy(); bpy.data.objects.remove(o); me.attributes.new('repos','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array([v.co for v in me.vertices],'f4').ravel()); o=q
        yield o
class DragonOs(Hydre):
    def __init__(s): s.cap=bpy.data.objects.new('cap',None); bpy.context.scene.collection.objects.link(s.cap); s.cap.scale=(TAILLE,)*3; s.mob=[]; pieces()
if __name__=='__main__': H_.monte=lambda g,x:list(attr_reste(monte_o(g,x))); H_.principal(NOM,matieres_os_d,DragonOs,CADRE)
