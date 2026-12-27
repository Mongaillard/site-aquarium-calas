# dragon.py : le Dragon des étoiles des mages. La peau est un volume fondu, comme celle de l'Hydre (hydre.py) ; ailes de voile
# au bleu du camp semées d'étoiles, cornes d'or, épines de cristal, collier à l'étoile.
#   dragon.py essai <geste@image:dir.dir;...> <sortie.png>      dragon.py rendu <geste:dir.dir;...>      dragon.py ombre
# Repère : l'avant vers -Y, le sol à z=0 ; une unité vaut un mètre (25,65 pixels monde).
import hydre as H_
from hydre import *
from mages_bat import etoile_plate,m_gemme,gemme_
NOM='mage-dragon'; CADRE=(860,800,430,500); TAILLE=1.0
def m_aile():
    """la voilure : nuit bleue à l'attache, bleu du camp au bord, des étoiles pâles, des veines sombres le long des doigts"""
    m,t,p=nt('aile-d'); N=t.nodes.new; at=lambda n:(lambda q:(setattr(q,'attribute_name',n),q)[1])(N('ShaderNodeAttribute')); a=at('bord'); u=at('uv'); c=ramp(t,a.outputs['Fac'],[(.0,(.006,.035,.26)),(.45,(.008,.090,.58)),(1.,(.016,.19,.90))]); n=bruit(t,3.2,5); c=mixc(t,plage(t,n.outputs[0],.40,.75,0,.55),c,(.004,.045,.34))
    v=N('ShaderNodeTexVoronoi'); v.voronoi_dimensions='2D'; v.inputs['Scale'].default_value=1.; L(t,u.outputs['Vector'],v.inputs['Vector']); s=N('ShaderNodeSeparateColor'); L(t,v.outputs['Color'],s.inputs[0]); mu=N('ShaderNodeMath'); mu.operation='MULTIPLY'; L(t,plage(t,s.outputs[0],.50,.54,0,1),mu.inputs[0]); L(t,plage(t,v.outputs['Distance'],.030,.085,1,0),mu.inputs[1])
    c=mixc(t,mu.outputs[0],c,(.80,.88,1.)); L(t,c,p.inputs['Base Color']); L(t,c,p.inputs['Emission Color']); fo=N('ShaderNodeMath'); fo.operation='MULTIPLY_ADD'; fo.inputs[1].default_value=1.3; fo.inputs[2].default_value=.05; L(t,mu.outputs[0],fo.inputs[0]); L(t,fo.outputs[0],p.inputs['Emission Strength']); p.inputs['Roughness'].default_value=.60; p.inputs['Specular IOR Level'].default_value=.18; bosse(t,p,plage(t,n.outputs[0],.3,.7,0,1),.25,.02); return m
def matieres_dragon():
    matieres_hydre(); X.peau_h=m_peau('peau-d',((.72,.42,.82),(.42,.095,.54),(.225,.032,.33),(.090,.011,.150),(.034,.005,.066)),(.60,.22,.72),(.034,.005,.052),((.20,.13,.17),(.66,.58,.60),(.86,.80,.78),(.52,.43,.50)),(.030,.005,.042),(1.0,.93,.78))
    X.or_d=X.or_h; X.dore=X.or_h; X.ivoire=X.os_h; X.os_h=varie(m_uni('os-d',(.80,.58,.22),.30,.75,.22,6),.10); X.griffe=m_uni('griffe-d',(.62,.44,.16),.30,.7,.2,6); X.gemme=m_gemme('gemme-d',(.050,.46,.95),1.0); X.aile=m_aile(); X.bras_d=m_uni('bras-d',(.20,.028,.28),.45,0,.35,9)
    X.oeil=m_uni('oeil-d',(.35,.90,1.0),.15,0,.02); q=X.oeil.node_tree.nodes['Principled BSDF']; q.inputs['Emission Color'].default_value=(.30,.85,1.,1); q.inputs['Emission Strength'].default_value=1.6; X.feu_e=m_feu('feu-e',((1.,1.,1.),(.62,1.,.96),(1.,.42,1.),(.60,.05,.80))); X.equipe=list(X.equipe)+[X.aile]; return X
def lig(P,n=24):
    """une courbe lisse par les points P"""
    from scipy.interpolate import CubicSpline; P=A_(P,float); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; return CubicSpline(l,P)(np.linspace(0,l[-1],n))
# ---- la tête
def sculpte_tete_d(pas=.0062):
    """museau plus long et plus haut que celui des serpents de l'Hydre, arcades en visière, joues osseuses, menton pointu"""
    C_=lambda P,rs,rh,k=.025,v=False:Chaine(P,rs,rh,(0,0,1),k,v,.006,.028)
    H=[C_([(0,.09,.0),(0,-.03,.022),(0,-.15,.016),(0,-.29,-.002),(0,-.400,-.014),(0,-.440,-.026)],[.080,.106,.074,.054,.046,.026],[.084,.090,.064,.046,.040,.024],.03)]
    for k in(-1,1): H+=[C_([(k*.046,.05,.078),(k*.072,-.045,.092),(k*.074,-.110,.074),(k*.050,-.185,.048)],[.018,.028,.022,.010],[.018,.022,.018,.010],.018),C_([(k*.066,.07,-.026),(k*.092,-.02,-.026),(k*.070,-.12,-.020),(k*.050,-.24,-.026)],[.036,.040,.026,.014],[.046,.046,.026,.014],.03),C_([(k*.030,-.375,.016),(k*.026,-.415,.014)],[.022,.018],[.020,.016],.016),C_([(k*.046,-.18,-.026),(k*.044,-.30,-.032),(k*.022,-.430,-.044)],[.018,.017,.013],[.013,.013,.012],.016)]
    H+=[C_([(0,-.02,.100),(0,-.14,.070),(0,-.30,.040)],[.012,.013,.008],[.014,.013,.008],.018)]
    B=[C_([(0,.075,-.054),(0,-.05,-.074),(0,-.20,-.072),(0,-.345,-.066),(0,-.395,-.060)],[.066,.070,.046,.034,.020],[.032,.028,.021,.019,.013],.02,True)]
    TETE['haut']=peau(H,(-.17,-.50,-.14),(.17,.20,.18),pas); TETE['bas']=peau(B,(-.13,-.45,-.15),(.13,.16,.02),pas)
def tete_d(M0,ouvre,ferme=False):
    O=[maille_peau(*TETE['haut'])]; O[0].name='tete'
    for k in(-1,1):
        co=lig([(k*.054,.035,.082),(k*.090,.140,.150),(k*.128,.285,.178),(k*.140,.430,.150),(k*.122,.545,.165)],22); O+=[tube('cor',co,lambda t:.034*(1-t)**.72*(1+.05*sin(t*70))+.003,X.os_h,res=4),tube('co2',lig([(k*.090,.050,.020),(k*.142,.150,.050),(k*.176,.260,.048)],12),lambda t:.021*(1-t)**.75+.002,X.os_h,res=3),tube('co3',lig([(k*.088,.055,-.045),(k*.130,.140,-.060),(k*.150,.215,-.050)],12),lambda t:.017*(1-t)**.75+.002,X.os_h,res=3)]
        O+=[anneau_h(co,.10,.036)]
        if not ferme: O+=spheres([(k*.088,-.105,.046)],.0215,X.oeil,2)+[tube('pup',[(k*.1075,-.108,.060),(k*.1095,-.110,.046),(k*.1075,-.108,.032)],.0048,X.nuit,res=1)]
        O+=spheres([(k*.034,-.435,.008)],.0095,X.nuit,1)
        E=[(k*.215,.150,.120),(k*.268,.205,.010),(k*.205,.215,-.105)]; b=[(k*.082,.045,.045),(k*.092,.055,.000),(k*.078,.060,-.045)]; O+=[voile(b,E,.026)]+[tube('epi',[p,A_(p)*.5+A_(q)*.5+A_((0,.004,.008)),q],lambda t:.0095*(1-t)+.002,X.os_h,res=1) for p,q in zip(b,E)]
        O+=[tube('dh',[(k*(.050-.026*i/8+.004),-.165-.032*i,-.042),(k*(.048-.026*i/8),-.168-.032*i,-.042-(.050 if i in(2,7) else .026))],lambda t:.0085*(1-t)+.001,X.ivoire,res=1) for i in range(9)]
        O+=[tube('mou',lig([(k*.030,-.425,-.012),(k*.105,-.450,-.060),(k*.165,-.385,-.050),(k*.205,-.300,-.085)],14),lambda t:.0085*(1-t)+.0015,X.os_h,res=2)]
    O+=gemme_((0,-.045,.095),.075,X.gemme,.34,6,.4)
    B=[maille_peau(*TETE['bas'])]+[tube('db',[(k*(.044-.026*i/8),-.160-.029*i,-.046),(k*(.042-.026*i/8),-.163-.029*i,-.046+(.044 if i in(5,7) else .022))],lambda t:.0075*(1-t)+.001,X.ivoire,res=1) for k in(-1,1) for i in range(8)]+[tube('bar',[(x,-.33-.03*j,-.075),(x*1.2,-.35-.03*j,-.115-.03*(x==0)),(x*1.3,-.31-.02*j,-.150-.05*(x==0))],lambda t:.011*(1-t)+.001,X.os_h,res=2) for x,j in((0,1),(-.022,0),(.022,0))]; B[0].name='mach'
    pal=[boite('pal',-.052,.052,-.24,.05,-.052,-.036,X.gueule,.012)]; lg=[boite('lan',-.040,.040,-.30,.04,-.056,-.046,X.gueule,.008)]
    q=M.Translation((0,.050,-.050))@M.Rotation(ouvre,4,'X')@M.Translation((0,-.050,.050))
    for o in B+lg: o.matrix_basis=q@o.matrix_basis
    O+=B+lg+pal
    for o in O: o.matrix_basis=M0@o.matrix_basis
    return O
def anneau_h(P,f,r):
    """un anneau d'or au pied de la corne"""
    i=int(f*(len(P)-1)); o=anneau('ann',(0,0,-.010),r*.72,r*1.18,.022,X.or_d,16); o.matrix_basis=M.Translation(P[i])@V((0,0,1)).rotation_difference(V(P[i+1]-P[i])).to_matrix().to_4x4()@o.matrix_basis; return o
# ---- les ailes
#    pour l'aile droite : épaule, coude, poignet, quatre doigts, attache au flanc ; grande ouverte, puis repliée
OUV=dict(S=(.24,-.30,1.42),E=(.84,-.02,1.96),W=(1.34,-.40,2.36),T=((2.16,.04,2.62),(2.30,.62,2.10),(1.98,1.10,1.56),(1.34,1.34,1.22)),B=(.22,.66,1.24))
PLI=dict(S=(.24,-.30,1.42),E=(.56,.16,1.98),W=(.70,-.40,2.30),T=((1.12,.98,2.50),(1.06,1.22,2.02),(.90,1.30,1.60),(.62,1.18,1.30)),B=(.20,.62,1.24))
def aile(c,o,bat,B_,ph=0.):
    """l'aile du côté c, ouverte de o (0 à 1), relevée de l'angle bat autour de l'épaule ; B_ la pose sur le corps"""
    mel=lambda a,b:A_(a)*o+A_(b)*(1-o); S=A_(OUV['S']); ro=lambda p:S+A_(((p-S)[0]*cos(bat)-(p-S)[2]*sin(bat),(p-S)[1],(p-S)[0]*sin(bat)+(p-S)[2]*cos(bat))); po=lambda p:B_(A_(p)*(c,1,1))
    E,W=[ro(mel(OUV[k],PLI[k])) for k in 'EW']; Ts=[ro(mel(a,b)) for a,b in zip(OUV['T'],PLI['T'])]; At=mel(OUV['B'],PLI['B']); n=18
    def doigt(a,b,cr,up): m_=(a+b)/2; d=b-a; l=np.linalg.norm(d); w=np.cross(d/l,A_((0,1,0))); return lig([a,a+d*.33+A_((0,-.10,.22))*l*cr+A_((0,0,up)),a+d*.70+A_((0,-.05,.14))*l*cr,b],n)
    F=[doigt(W,Ts[0],.55,.0),doigt(W,Ts[1],.50,.0),doigt(W,Ts[2],.42,.0),doigt(E,Ts[3],.30,.0),lig([S+A_((-.06,.06,-.02)),(S+At)/2+A_((-.05,.0,.05)),At],n)]
    vs=[];fs=[];bo=[];uv=[]; K=9; m=len(F)
    for j in range(m-1):
        for q in range(K+(j==m-2)):
            f=q/K; L_=F[j]*(1-f)+F[j+1]*f; cr=4*f*(1-f)
            for i in range(n):
                t=i/(n-1); p=L_[i]-(L_[i]-L_[0])*cr*(.17 if j<m-2 else .30)*t; p=p+A_((0,.10,-.13))*cr*sin(pi*min(1,t*.86))*(1+.25*sin(ph+j)); vs.append(tuple(po(p))); bo.append(t); uv.append(((j+f)*3.1,t*6.5,0))
    N_=(m-1)*K+1; fs=[(i*n+k,i*n+k+1,(i+1)*n+k+1,(i+1)*n+k) for i in range(N_-1) for k in range(n-1)]; v=objet('aile',vs,fs,X.aile); a=v.data.attributes.new('bord','FLOAT','POINT'); a.data.foreach_set('value',A_(bo,'f4')); a=v.data.attributes.new('uv','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',A_(uv,'f4').ravel()); so=v.modifiers.new('ep','SOLIDIFY'); so.thickness=.012; so.offset=0; O=[v]
    for j in range(4): O.append(tube('doi',[po(p+A_((0,0,.010))) for p in F[j]],lambda t:.040*(1-t)**.8*(1+.35*np.exp(-((t-.36)/.05)**2)+.25*np.exp(-((t-.70)/.04)**2))+.008,X.bras_d,res=3)); q=F[j][-1]-F[j][-2]; q=q/np.linalg.norm(q); O.append(tube('gdo',[po(F[j][-1]-q*.03),po(F[j][-1]+q*.13)],lambda t:.017*(1-t)+.001,X.os_h,res=2))
    O.append(tube('ourl',[vs[i*n+n-1] for i in range(N_)],.011,X.os_h,res=2)); u=(W-E)/np.linalg.norm(W-E); O.append(tube('pou',lig([po(W-u*.03),po(W+A_((.02,-.14,.10))),po(W+A_((.05,-.20,-.02)))],10),lambda t:.036*(1-t)**.7+.002,X.os_h,res=3)); O+=gemme_(tuple(po(W+A_((0,.02,.02)))),.17,X.gemme,.30,6,.3)
    dv=A_(B_((0,1,0)))-A_(B_((0,0,0))); C_=[Chaine([po(S+A_((-.12,.04,-.10))),po(S),po((S+E)/2+A_((0,.03,.02))),po(E)],[.15,.135,.098,.076],[.17,.150,.105,.078],dv,.10,False,ech=.05),Chaine([po(E),po((E+W)/2+A_((0,.02,.03))),po(W)],[.076,.062,.050],[.080,.066,.052],dv,.04,False,ech=.045)]
    return O,C_
def epines(c,a,b,h,n,mat=None):
    """des épines de cristal le long du dos de la chaîne c"""
    N_=len(c.C); O=[]
    for i in range(n):
        q=i/(n-1); k=int((a+(b-a)*q)*(N_-1)); l=h(q); p=c.C[k]+c.D[k]*c.rh[k]*.86; d=c.D[k]-c.T[k]*c.sens*.55; d=d/np.linalg.norm(d); s=c.S[k]; t=np.cross(s,d); w=l*.20
        P=[p-t*w*1.3,p+s*w*.55,p+t*w*1.3,p-s*w*.55,p+d*l*.42-t*w*1.15,p+d*l*.42+s*w*.50,p+d*l*.42+t*w*1.0,p+d*l*.42-s*w*.50,p+d*l]; O.append(biseaute('epc',[tuple(v) for v in P],[(3,2,1,0)]+[(j,(j+1)%4,4+(j+1)%4,4+j) for j in range(4)]+[(4+j,4+(j+1)%4,8) for j in range(4)],mat or X.gemme,.004))
    return O
def souffle(q):
    """le feu d'étoiles : des langues nées au fond de la gueule, qui s'élargissent puis s'effilent ; le long de -Y"""
    vs=[];fs=[];w=[]; m=8; k=16
    for i in range(12):
        a=tau*i*.382; e=(i/11)**.6; l=q*(.98-.34*e)*U(.86,1.08); R=.092*U(.75,1.1)*(1-.35*e); t1,t2=U(0,tau),U(0,tau); b=len(vs)
        for j in range(k):
            s=j/(k-1); rr=R*(s+.10)**.62*(1-s)**.75*1.7+.002; c=.115*e*s**.85
            for z in range(m): g=tau*z/m; vs.append((c*cos(a)+.030*s*sin(t1+s*7)+rr*cos(g),-l*s,c*sin(a)+.030*s*sin(t2+s*7)+rr*sin(g))); w.append(s)
        fs+=[(b+j*m+z,b+j*m+(z+1)%m,b+(j+1)*m+(z+1)%m,b+(j+1)*m+z) for j in range(k-1) for z in range(m)]
    o=objet('feu',vs,fs,X.feu_e); t=o.data.attributes.new('feu','FLOAT','POINT'); t.data.foreach_set('value',w); O=[o]
    for j in range(10): y=-q*(.45+.075*j); e=etoile_plate((0,0,0),.024+.010*(j%3),0,X.gemme,4,.02); f=M.Translation((U(-.11,.11),y,U(-.11,.11)))@M.Rotation(pi/2+U(-.5,.5),4,'X')@M.Rotation(U(0,3),4,'Z'); [setattr(z,'matrix_basis',f@z.matrix_basis) for z in e]; O+=e
    return O
# ---- la pose
PATTES=[(-1,-.50),(1,-.50),(-1,.52),(1,.52)]
def etat_d(g,x):
    w=tau*x; s=dict(corps=A_((0.,0,0)),tangue=0.,roule=0.,pieds=[A_((0.,0,0)) for _ in range(4)],d=A_((.05*sin(w),.03*sin(w+1),.035*sin(w+2))),v=A_((.10*sin(w+.6),0,.05*sin(w+1.7))),g=.06+.05*max(0,sin(w)),o=.52+.03*sin(w),bat=.05*sin(w+.5),queue=.22*sin(w),q2=.22*cos(w),mort=0.,feu=0.,ph=w)
    s['corps'][2]=.012*sin(w)
    if g=='marche':
        for k,ph in enumerate((0,.5,.75,.25)):
            f=(x+ph)%1; leve=.36; y=(-.25+.50*(f/(1-leve))) if f<1-leve else (.25-.50*lis(0,1,(f-(1-leve))/leve)); s['pieds'][k]+=A_((0,y,.18*sin(pi*(f-(1-leve))/leve) if f>1-leve else 0))
        s['corps']+=A_((.025*sin(w),0,.024*sin(2*w))); s['roule']=.040*sin(w+.5); s['tangue']=.018*sin(2*w+.8); s['d']+=A_((0,-.06+.05*sin(2*w),.03*sin(2*w+.8))); s['o']=.42+.03*sin(2*w); s['bat']=.045*sin(2*w+.4)
    if g=='attaque':   # il se ramasse, les ailes s'ouvrent, la tête recule ; puis il se fend et souffle
        ram=rampe(x,[(0,0),(.26,1),(.42,-.70),(.72,-.60),(1,0)]); r_,a_=max(ram,0),max(-ram,0); s['corps']+=A_((0,.12*r_-.10*a_,-.05*r_)); s['tangue']=-.13*r_+.05*a_; s['o']=rampe(x,[(0,.52),(.26,.98),(.72,.90),(1,.52)]); s['bat']=rampe(x,[(0,0),(.26,.30),(.42,-.24),(.60,-.10),(1,0)])
        s['d']=s['d']*(1-a_)+A_((0,.55,.10))*r_+A_((0,-.52,-.62))*a_/.70; s['v']+=A_((0,0,.22*r_-.26*a_)); s['g']=rampe(x,[(0,.08),(.22,.30),(.36,.70),(.70,.66),(.84,.10),(1,.06)]); s['feu']=rampe(x,[(0,0),(.35,0),(.43,1),(.62,.95),(.76,0),(1,0)]); s['queue']=.45*sin(w)
    if g=='touche':
        k=sin(pi*x)*(1-.4*x); s['corps']+=A_((0,.09*k,-.04*k)); s['tangue']=-.10*k; s['d']+=A_((.14,.30,.10))*k; s['v']+=A_((.4,0,.30))*k; s['g']=.06+.60*k; s['o']=.52+.28*k; s['bat']=.18*k
    if g=='mort':
        s['mort']=x; d=lis(.12,.62,x); cri=lis(0,.16,x)*(1-lis(.22,.46,x)); e=lis(.18,.62,x)**1.4; s['corps']+=A_((.04*d,.05*d,-.70*d)); s['roule']=.30*lis(.2,.7,x); s['tangue']=.03*d
        for k,(c,y) in enumerate(PATTES): s['pieds'][k]+=A_((c*(.50 if y<0 else .52),(-.26 if y<0 else .14),0))*lis(.12,.60,x)
        reb=.05*sin(pi*min(1,max(0,(x-.62)/.14)))*(x>.62); s['d']=s['d']*(1-e)+A_((0,.20,.22))*cri+(A_((.46,-1.98,.16+reb))-A_(COU[2]))*e; s['v']=s['v']*(1-e)+A_((.45*e,0,.45*cri+.20*e)); s['g']=.08+.80*cri+.20*e; s['o']=.52+.44*cri*(1-e)+.40*e; s['bat']=.35*cri-.96*e; s['queue']=.25*(1-d); s['q2']=.2*(1-d)
    return s
COU=((0,-.62,1.22),(0,-.42,1),(0,-1.30,2.44),(0,-1,-.30))
def monte_d(g,x):
    s=etat_d(g,x); c0=(0,0,1.05); B=lambda p:rot(p,s['tangue'],s['roule'],c0)+s['corps']; Bv=lambda v:rot(A_(v,float)+A_(c0),s['tangue'],s['roule'],c0)-A_(c0); L_=[]; O=[]; mo=s['mort']; pl=lis(.12,.6,mo); dos_=Bv((0,0,1)); ap=1-.12*pl
    tr=Chaine([B(p) for p in((0,-.84,1.02),(0,-.56,1.10),(0,-.16,1.08),(0,.26,1.01),(0,.60,.98),(0,.84,.95))],[.24,.385,.375,.300,.300,.17],[A_(.26)*ap,.440*ap,.400*ap,.310*ap,.300*ap,.17],dos_,.12,ech=.062); tr.poitrail=True; L_.append(tr)
    q0=B((0,.78,.95)); zq=lambda z:z*(1-pl)+.10*pl; Q=[q0,q0+A_((.10*s['queue'],.36,-.17*(1-pl*.6))),A_((.06+.35*s['queue'],1.58,max(.13,zq(.50)))),A_((.26+.5*s['q2'],2.02,max(.10,zq(.26)))),A_((.66+.45*s['q2'],2.30,.14*(1-pl)+.07*pl)),A_((1.06+.35*s['queue'],2.26,.15*(1-pl)+.06*pl)),A_((1.36+.30*s['queue'],2.00,.24*(1-pl)+.06*pl))]
    qu=Chaine(Q,[.225,.185,.140,.104,.074,.050,.024],[.225,.185,.136,.100,.070,.048,.022],(0,0,1),.12,ech=.055); L_.append(qu)
    for k,(c,y) in enumerate(PATTES):
        av=y<0; h=B((c*(.30 if av else .27),y,.98 if av else .94)); f=A_((c*(.47 if av else .44),y+(-.08 if av else .06),0))+s['pieds'][k]; po=f+A_((0,.08 if av else .16,(.17 if av else .24)*(1-.55*pl))); m=(h+po)/2; l=np.linalg.norm(h-po); fl=max(0,1.02-l)**.5*.44; ge=m+A_((c*(.12+.02*pl),(.50 if av else -.60)*fl*(1-pl)+(.05 if av else -.09)*(1-pl),.05+.08*pl*(1-pl))); ge[2]=max(ge[2],.12)
        L_+=[Chaine([h,h*.45+ge*.55+A_((c*.02,0,.02)),ge],[.200,.175,.108],[.255 if av else .300,.205 if av else .245,.114],(0,-1 if av else 1,.2),.11,False,ech=.052),Chaine([ge,ge*.55+po*.45,po],[.110,.104,.074],[.116,.118,.078],(0,-1,.2),.06,False,ech=.046),Chaine([po,f+A_((0,.03,.080)),f+A_((0,-.09,.050))],[.078,.092,.100],[.078,.080,.055],(0,0,1),.05,False,ech=.042)]
        for i,a in enumerate((-.60,-.20,.20,.60)):
            u=A_((sin(a)+c*.06,-cos(a),0)); p0=f+A_((0,-.04,.046))+u*.03; p1=f+A_((0,-.04,.056))+u*.14; p2=f+A_((0,-.04,.032))+u*.205; L_.append(Chaine([p0,p1,p2],[.044,.042,.032],[.044,.042,.032],(0,0,1),.025,False,ech=.036)); O.append(tube('gri',[p2-u*.01+A_((0,0,.012)),p2+u*.075+A_((0,0,.024)),p2+u*.150-A_((0,0,.022))],lambda t:.031*(1-t)**.7+.002,X.griffe,res=3))
        O.append(tube('erg',[po+A_((0,.03,-.02)),po+A_((0,.12,-.03)),po+A_((0,.16,-.085))],lambda t:.020*(1-t)**.7+.002,X.griffe,res=2))
        if av: O+=[z for z in epaul(ge,po,c)]
    # le cou, la tête
    b,e,h,v=COU; r=.158; b=B(b); e=Bv(e); u=lis(.10,.55,mo) if mo else 0; e=e*(1-u)+A_((.3,-1,.10))*u; T0=A_(h)+s['d']+s['corps']*(.6,.6,.6*(1-u)); T0[2]=max(T0[2],.16); vi=unit(A_(v)+s['v']); d=np.linalg.norm(T0-b); C=bezier(b,e,T0,vi,.70*d*(1-.40*u),.50*d*(1-.25*u)); ra=np.interp(np.linspace(0,1,26),[0,.14,.45,.86,1],[2.05,1.52,1.10,.84,.80])*r; C[:,2]=np.maximum(C[:,2],ra*.92); D_=unit(A_([(0,1,1)]*26)*(1-u)+A_([(0,.05,1)]*26)*u)
    c=Chaine(C,ra*.94,ra*1.04,D_,.10,ech=.046); L_.append(c); O+=epines(c,.10,.93,lambda q:.17+.10*sin(pi*q),10)+collier(c,.60,.060)
    i=int(.60*(len(c.C)-1)); R3=M(((c.S[i][0],c.D[i][0],c.T[i][0],c.C[i][0]),(c.S[i][1],c.D[i][1],c.T[i][1],c.C[i][1]),(c.S[i][2],c.D[i][2],c.T[i][2],c.C[i][2]),(0,0,0,1))); et=etoile_plate((0,0,0),.125,pi/8,X.or_d,8,.026)
    for o in et: o.matrix_basis=R3@M.Translation((0,-(max(c.rs[i],c.rh[i])*1.02+.030),0))@M.Rotation(pi/2,4,'X')@o.matrix_basis
    O+=et; i=len(c.C)-1; T_,D,S=c.T[i],c.D[i],c.S[i]; k=1.24*r/.10; Rm=M(((-S[0]*k,-T_[0]*k,D[0]*k,T0[0]),(-S[1]*k,-T_[1]*k,D[1]*k,T0[1]),(-S[2]*k,-T_[2]*k,D[2]*k,T0[2]),(0,0,0,1))); O+=tete_d(Rm,s['g'],mo>.75)
    if s['feu']>.03:   # le souffle : un cône de feu d'étoiles, des éclats qui filent
        F=souffle(s['feu'])
        for o in F: o.matrix_basis=Rm@M.Translation((0,-.19,-.058))@M.Rotation(.10,4,'X')@o.matrix_basis
        O+=F
    for c_ in(-1,1): o_,ch=aile(c_,s['o'],s['bat'],B,s['ph']); O+=o_; L_+=ch
    lo=np.min([c.C.min(0)-max(c.rs.max(),c.rh.max()) for c in L_],0)-.05; hi=np.max([c.C.max(0)+max(c.rs.max(),c.rh.max()) for c in L_],0)+.05; O.append(maille_peau(*peau(L_,lo,hi)))
    O+=epines(tr,.16,.95,lambda q:.23+.06*sin(pi*q),6)+epines(qu,.04,.84,lambda q:.21*(1-q)+.07,11)
    i=len(qu.C)-1; p,T_,D=qu.C[i],qu.T[i],qu.D[i]; S=np.cross(T_,D); P=[p-T_*.10+S*q*.02 for q in(-1,-.5,0,.5,1)]; Q_=[p+T_*l+S*w_+D*.03 for l,w_ in((.02,-.22),(.24,-.20),(.40,0),(.24,.20),(.02,.22))]; O+=[voile(P,Q_,.05)]+[tube('ept',[a,(a+b)/2+D*.012,b],lambda t:.013*(1-t)+.002,X.os_h,res=1) for a,b in zip(P,Q_)]
    return O
def epaul(ge,po,c):
    """un brassard d'or au-dessus du poignet"""
    p=ge*.42+po*.58; d=V(po-ge).normalized(); o=anneau('brs',(0,0,-.045),.098,.128,.090,X.or_d,20); q=M.Translation(p)@V((0,0,1)).rotation_difference(d).to_matrix().to_4x4(); o.matrix_basis=q@o.matrix_basis; g=spheres([tuple(p+A_((c*.128,0,0)))],.030,X.saphir,2); return [o]+g
class Dragon(Hydre):
    def __init__(s): s.cap=bpy.data.objects.new('cap',None); bpy.context.scene.collection.objects.link(s.cap); s.cap.scale=(TAILLE,)*3; s.mob=[]; sculpte_tete_d()
if __name__=='__main__': H_.monte=monte_d; H_.principal(NOM,matieres_dragon,Dragon,CADRE)
