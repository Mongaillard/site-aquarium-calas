# oiseaux.py : la planche des petits oiseaux du décor (jeu/assets/oiseaux.webp) — 16 caps en colonnes ; pour chaque espèce, 11 rangées :
# 8 battements d'ailes, le vol plané, debout, le bec au sol. Trois espèces : moineau, hirondelle, mouette. Plume par plume.
#   oiseaux.py [echantillons]            tout, puis assemble la planche
#   oiseaux.py vue <sortie.png>          contrôle, en grand
from batis import *
from vivant import *
CAPS,RANGS=16,11; C=48; ENVERGURE=1/1.16
def m_plume(nom,a,b,r=.55):
    """une plume : le vexille strié, plus sombre vers le rachis"""
    return m_uni(nom,tuple((x+y)/2 for x,y in zip(a,b)),r,0,.28,38)
ESPECES=[
 dict(nom='moineau',long=.70,gros=.150,dos=(.170,.086,.040),ventre=(.470,.370,.260),tete=(.200,.120,.070),joue=(.600,.520,.420),aile=(.120,.062,.030),bout=(.040,.026,.019),couv=(.235,.115,.050),queue=(.110,.066,.042),bec=(.060,.045,.035),patte=(.330,.190,.130),fourche=0.,main=.52,lq=.20,fin=1.),
 dict(nom='hirondelle',long=.56,gros=.092,dos=(.016,.026,.060),ventre=(.720,.640,.540),tete=(.016,.026,.060),joue=(.330,.080,.035),aile=(.024,.026,.036),bout=(.012,.013,.018),couv=(.016,.028,.066),queue=(.014,.016,.026),bec=(.02,.02,.02),patte=(.05,.04,.035),fourche=1.,main=.64,lq=.25,fin=.72),
 dict(nom='mouette',long=.43,gros=.085,dos=(.430,.470,.510),ventre=(.900,.900,.880),tete=(.900,.900,.880),joue=(.900,.900,.880),aile=(.420,.460,.500),bout=(.025,.025,.028),couv=(.460,.500,.540),queue=(.880,.880,.860),bec=(.850,.480,.050),patte=(.780,.420,.200),fourche=0.,main=.60,lq=.13,fin=.62)]
def matieres(e): return {k:m_plume(f"{e['nom']}-{k}",tuple(x*.82 for x in e[k]),tuple(min(1,x*1.18) for x in e[k])) for k in('dos','ventre','tete','joue','aile','bout','couv','queue','bec','patte')}
def fuseau(nom,pts,mat,n=12):
    """un corps tourné : (y, z, demi-large, demi-haut) de l'avant vers l'arrière"""
    from scipy.interpolate import PchipInterpolator as Pc
    p=np.array(pts,float); t=np.linspace(0,1,len(p)); f=np.linspace(0,1,26); q=np.stack([Pc(t,p[:,i])(f) for i in range(4)],1); vs=[(a[2]*cos(tau*j/n),a[0],a[1]+a[3]*sin(tau*j/n)) for a in q for j in range(n)]; m=len(q)
    fs=[(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n) for i in range(m-1) for j in range(n)]+[tuple(range(n)),tuple(range((m-1)*n,m*n))[::-1]]; return objet(nom,vs,fs,mat,True)
def plume(o,d,h,l,w,mat,O):
    """une rémige : part de o, longue de l vers d, large de w ; h : le dessus"""
    o,d,h=(np.array(x,float) for x in(o,d,h)); d/=np.linalg.norm(d); c=np.cross(d,h); c/=max(1e-9,np.linalg.norm(c)); P=[(0,.35),(.25,.85),(.6,1.),(.86,.80),(1.,.18)]; vs=[]
    for t,k in P: vs+=[tuple(o+d*l*t+c*w*k*.5+h*(-.10*l*t*t)),tuple(o+d*l*t-c*w*k*.5+h*(-.10*l*t*t))]
    O.append(objet('plume',vs,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(P)-1)],mat,True))
def aile(s,e,M_,phi,phi2,deploie,O,epaule):
    """le bras, puis la main : chacun dans son plan ; `deploie` : 1 grande ouverte"""
    b=(1-e['main'])*.5*1.05; m_=e['main']*.5; S=np.array(epaule,float)*(s,1,1); r1=np.array([s*cos(phi),0,sin(phi)]); h1=np.array([-s*sin(phi),0,cos(phi)]); ar=np.array([0,1.,0]); fl=(1-deploie)*.9
    W=S+(r1*cos(.30+fl*.5)-ar*sin(.30+fl*.5)*(1-fl*.5))*b; r2=np.array([s*cos(phi2),0,sin(phi2)]); h2=np.array([-s*sin(phi2),0,cos(phi2)]); an=.34+fl*1.0; H=W+(r2*cos(an)+ar*sin(an))*m_*.42
    cor=.150*e['fin']; k=9
    for i in range(k):   # le bras : rémiges secondaires, tournées vers l'arrière
        t=i/(k-1); plume(S+(W-S)*t-ar*.0,ar+r1*(.10+.20*t),h1,cor*(1.02+.1*t),.046,M_['aile'],O)
    k=10
    for i in range(k):   # la main : rémiges primaires, en éventail jusqu'à la pointe
        t=i/(k-1); a=(1-t)*1.20+t*(.16+fl*.9)+an*.35; plume(W+(H-W)*t+h2*.001*i,r2*cos(a)+ar*sin(a),h2,cor*1.05+(m_*.80-cor*1.05)*t**.8,.040,M_['aile'] if t<.55 else M_['bout'],O)
    for i in range(8):   # les couvertures, par-dessus
        t=i/7; q=S+(W-S)*min(1,t*1.5) if t<.67 else W+(H-W)*(t-.67)/.33*.8; r=r1 if t<.67 else r2; h=h1 if t<.67 else h2; plume(q+h*.006-ar*.010,ar+r*(.15+.5*t),h,cor*.60,.056,M_['couv'],O)
    O.append(tube('bord',[tuple(S-ar*.006),tuple(S+(W-S)*.5-ar*.012),tuple(W-ar*.004),tuple(H)],lambda t:.015*e['gros']/.12*(1.1-.7*t),M_['couv'],res=2))
def oiseau(e,M_,rang):
    O=[]; L_=e['long']; g=e['gros']; pose=rang>=9; pic=rang==10; f=rang/8*tau; lq=e['lq']
    # couché dans l'air ; posé, il se redresse et le bec pointe
    corps_=[(-.50*L_,.012,.004,.004),(-.45*L_,.014,g*.30,g*.28),(-.36*L_,.016,g*.52,g*.50),(-.25*L_,.004,g*.58,g*.60),(-.10*L_,-.010,g*.82,g*.82),(.06*L_,-.012,g*.86,g*.80),(.24*L_,-.002,g*.60,g*.50),(.40*L_,.010,g*.26,g*.18),(.46*L_,.012,.006,.004)]
    o=fuseau('corps',corps_,M_['dos']); [o.data.materials.append(M_[k]) for k in('ventre','tete','joue')]
    for p in o.data.polygons:
        c=p.center; te=c.y<-.27*L_; p.material_index=(3 if c.z<.010 else 2) if te else 1 if p.normal.z<-.12 else 0
    O.append(o); O.append(fuseau('bec',[(-.585*L_,.004,.002,.002),(-.54*L_,.008,g*.09,g*.08),(-.47*L_,.013,g*.17,g*.15)],M_['bec'],6))
    for s in(-1,1): u=(s*g*.42,-.40*L_,.030 if g>.1 else .022); r=g*.085; O.append(objet('oeil',[(u[0]+r*a,u[1]+r*b,u[2]+r*c) for a,b,c in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))],[(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)],M_['bout'],True))
    n=7
    for i in range(n):
        q=i/(n-1)*2-1; ouvre=.34 if not pose else .10; plume((q*.012,.38*L_,.012+.002*(1-abs(q))),(q*ouvre,1,0),(0,0,1),lq*(1+.75*e['fourche']*(abs(q)**2.2)-.25*e['fourche']),.044 if not e['fourche'] else .030,M_['queue'],O)
    ep=(g*.42,-.17*L_,g*.38)
    if not pose:
        if rang==8: a,b,d=.16,.05,1.
        else: a=.15+.82*sin(f); b=.10+1.05*sin(f-.95); d=1-.34*max(0,cos(f-.35))
        for s in(-1,1): aile(s,e,M_,a,b,d,O,ep)
        dz=-.05*sin(f) if rang<8 else 0
    else:
        for s in(-1,1):   # l'aile pliée, à plat contre le flanc ; ses pointes se croisent sur la queue
            for i in range(9): t=i/8; plume((s*g*(.80-.10*t),-.19*L_+.16*L_*t,g*(.42-.42*t)),(-s*(.16+.05*t),1,.03+.10*t),(s*.85,0,.5),(.34-.05*t)*L_*1.25,.046,M_['couv'] if i<3 else M_['aile'] if i<7 else M_['bout'],O)
        for s in(-1,1): O.append(tube('patte',[(s*g*.30,.05*L_,-g*.60),(s*g*.34,.02*L_,-g*1.05),(s*g*.36,.05*L_,-g*1.55)],.0085,M_['patte'],res=2)); O.append(tube('doigts',[(s*g*.36,-.05*L_,-g*1.56),(s*g*.36,.09*L_,-g*1.56)],.007,M_['patte'],res=1))
        dz=0
    bpy.context.view_layer.update(); incl=0 if not pose else (.30 if not pic else -.50); T_=M.Rotation(-incl,4,'X')
    for q in O:
        fixe=q.name.startswith(('patte','doigts')); q.matrix_world=M.Translation((0,0,dz if not pose else g*1.56))@(M.Identity(4) if fixe else T_)@q.matrix_world
    return O
def scene(ech,c):
    matieres_batis(); matieres_vives(); sc=eclaire(ech,1); appoint(); sc.render.use_persistent_data=False; camera_jeu(sc,c,c,c/2,c/2,c*ENVERGURE); return sc
if __name__=='__main__':
    from PIL import Image; D=f'{S}/sortie/oiseaux'; os.makedirs(D,exist_ok=True); vue=len(sys.argv)>1 and sys.argv[1]=='vue'; c=C if not vue else 200; sc=scene(8 if vue else int(sys.argv[1]) if len(sys.argv)>1 else 20,c); P=[]
    for i,e in enumerate(ESPECES):
        M_=matieres(e)
        for r in((0,2,4,6,8,9,10) if vue else range(RANGS)):
            O=oiseau(e,M_,r); base=[o.matrix_world.copy() for o in O]
            for k in((2,) if vue else range(CAPS)):
                f=f'{D}/{"v" if vue else ""}{i}_{r:02d}_{k:02d}.png'
                if vue or not os.path.exists(f):
                    for o,b in zip(O,base): o.matrix_world=M.Rotation(tau*k/CAPS,4,'Z')@b
                    sc.render.filepath=f; bpy.ops.render.render(write_still=True)
                P.append(f)
            for o in O: bpy.data.objects.remove(o)
    if vue:
        q=Image.new('RGB',(7*c,3*c),(104,128,52)); [q.paste(Image.open(f),((j%7)*c,(j//7)*c),Image.open(f)) for j,f in enumerate(P)]; q.save(sys.argv[2])
    else:
        q=Image.new('RGBA',(CAPS*c,3*RANGS*c)); [q.paste(Image.open(f),((j%CAPS)*c,(j//CAPS)*c)) for j,f in enumerate(P)]; q.save(f'{D}/planche.png'); q.save(f'{S}/../jeu/assets/oiseaux.webp',quality=74,method=6,alpha_quality=80)
    print('FINI oiseaux',flush=True)
