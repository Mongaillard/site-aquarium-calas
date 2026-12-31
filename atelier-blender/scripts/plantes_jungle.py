# plantes_jungle.py <k/n> [ech] [noms] : les plantes du pouvoir des Océlans, « la Jungle avance » (sortie/jungle/<nom>.png), même lumière et même vue que nature.py ;
# « tapis » : les lianes qui courent au sol, vues de tout en haut. Puis monte_plantes.py les range dans jeu/assets/jungle.webp.
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from climats_nature import *
import climats_nature as CN
X.fgeante=F('fgeante',(.018,.070,.012),(.060,.165,.022),(.17,.30,.045),.40); X.large=F('large',(.012,.060,.016),(.030,.120,.026),(.075,.215,.050),.30); X.oreille=F('oreille',(.030,.105,.018),(.080,.215,.032),(.21,.36,.070),.42)
X.canne=F('canne',(.10,.17,.030),(.20,.29,.060),(.36,.42,.12),.10); X.bfeuil=F('bfeuil',(.055,.130,.022),(.130,.235,.040),(.27,.38,.085),.45); X.bractee=m_uni('bractee',(.70,.035,.018),.42,0,.12); X.bractee2=m_uni('bractee2',(.88,.42,.03),.42,0,.12); X.orchis=m_uni('orchis',(.72,.10,.42),.5,0,.12)
X.liane=ecorce('liane',(.115,.085,.045)); X.liane2=F('liane2',(.045,.085,.020),(.090,.140,.030),(.16,.22,.06),.05)
def lame(P,W,e,mat_faces,plis=0.,fente=None,g=0,ch=0.):
    """un limbe le long de la nervure P (points), demi-largeur e(s), de travers W ; `fente(i)` : jusqu'où cette lanière reste ouverte (0 à 1), None = entière"""
    vs,fs=mat_faces; n=len(P)-1
    for c in(-1,1):
        for j in range(n):
            s0,s1=j/n,(j+1)/n; dr=(P[j+1]-P[j]); up=W.cross(dr).normalized()
            for a0,a1 in((0.,.5),(.5,1.)):
                k=1. if fente is None or a1<=.5 else fente(j)
                if k<=0: continue
                def q(s,p,a,m): return p+W*c*e(s)*a+dr*(.75*a*a)*n*.10+up*(plis*sin(a*pi)*e(s)-.35*a*a*e(s)*(.6+.8*s))+V((0,0,ch*a))+dr*(1-k)*.5*(1 if m else -1)*(-1)*a
                b=len(vs); vs+=[q(s0,P[j],a0,0),q(s0,P[j],a1,0),q(s1,P[j+1],a1,1),q(s1,P[j+1],a0,1)]; fs.append((b,b+1,b+2,b+3))
def arc_(o,d,l,th,chute,m=14):
    P=[V(o)]; q=V(o)
    for j in range(m): q=q+(d*cos(th)+V((0,0,sin(th))))*(l/m); th-=chute*(.4+1.3*j/m)/m; P.append(q.copy())
    return P
def grandes(o,n,h,l,larg,mat,inc=(1.35,.75),coeur=False,troues=False,tige=.018,tour=.382):
    """de grandes feuilles au bout de leur tige ; `coeur` : en oreille d'éléphant ; `troues` : fendues comme celles du monstera"""
    O=[];vs=[];fs=[]
    for i in range(n):
        a=tau*i*tour+U(-.2,.2); d=V((cos(a),sin(a),0)); w=V((-d.y,d.x,0)); th=inc[0]+(inc[1]-inc[0])*i/max(1,n-1)+U(-.10,.10); H=h*U(.72,1.12)*(1-.30*i/n); T=arc_(o,d,H,th,.55,8); O.append(tube('tg',T,lambda s:tige*(1-.45*s),X.tige,res=1))
        L_=l*U(.82,1.12); P=arc_(tuple(T[-1]),d,L_,th-.95 if coeur else th-.45,1.10 if coeur else 1.25,12)
        if coeur: P=[P[0]-(P[1]-P[0])*2.2,P[0]-(P[1]-P[0])*1.1]+P
        e=(lambda s,L_=L_:larg*L_*max(.02,(sin(pi*min(1,s**.62*.97+.02)))**.75)) if coeur else (lambda s,L_=L_:larg*L_*sin(pi*min(1,.06+.93*s))**.65)
        r=[U(0,1) for _ in range(20)]; lame(P,w,e,(vs,fs),.10,(lambda j,r=r:0. if j%3==2 and 1<j<11 else 1.) if troues else None)
        O.append(tube('nv',P,lambda s:tige*.62*(1-.8*s),X.tige,res=1))
    return O+[objet('limbes',vs,fs,mat,True)]
def bambou_t(n,h,R,g):
    O=[];c=[];r=[]
    for i in range(n):
        a=tau*i*.382+g; q=R*((i+.4)/n)**.5; x,y=q*cos(a),q*sin(a); H=h*U(.72,1.08); pen=.16*H; T=[(x+pen*cos(a)*s**2,y+pen*sin(a)*s**2,H*s) for s in np.linspace(0,1,15)]
        O.append(tube('canne',T,lambda s:.034*(1-.45*s)*(1.16 if int(round(s*14))%2==0 else 1.),X.canne,res=2))
        for s in(.45,.6,.72,.84,.95):
            for _ in range(2): b=U(0,tau); e=U(.18,.34); p=(x+pen*cos(a)*s*s+e*cos(b),y+pen*sin(a)*s*s+e*sin(b),H*s+U(.0,.12)); O.append(tube('rm',[V((x+pen*cos(a)*s*s,y+pen*sin(a)*s*s,H*s)),V(p)],lambda s:.006,X.canne,res=1)); c.append(p); r.append(U(.13,.20))
    vs=[];fs=[]
    for p,q in zip(c,r):   # des feuilles en lancettes, pendantes
        for _ in range(17):
            b=U(0,tau); d=V((cos(b),sin(b),U(-.95,.15))).normalized(); w=V((-d.y,d.x,0)).normalized(); l=U(.15,.27); k=len(vs); o=V(p)+V((U(-1,1),U(-1,1),U(-.7,.7)))*q*.55; vs+=[o,o+d*l*.42+w*.018,o+d*l,o+d*l*.42-w*.018]; fs.append((k,k+1,k+2,k+3))
    return O+[objet('lancettes',vs,fs,X.bfeuil,False)]
def epis(P,h,g):
    """l'héliconia : ses bractées rouges bordées d'or, l'une à gauche, l'autre à droite"""
    O=[]
    for k,(x,y) in enumerate(P):
        H=h*U(.85,1.1); a=U(0,tau); d=V((cos(a),sin(a),0)); T=[V((x,y,0))+d*(.10*s*s)+V((0,0,H*s)) for s in np.linspace(0,1,9)]; O.append(tube('hampe',T,lambda s:.016,X.tige,res=1)); w=V((-d.y,d.x,0)); vs=[];fs=[];v2=[];f2=[]
        for i in range(7):
            s=.60+.40*i/6; p=V((x,y,0))+d*(.10*s*s)+V((0,0,H*s)); c=1 if i%2 else -1; l=.24*(1-.07*i); q=p+(w*c*.80+V((0,0,.60)))*l; m=p+(w*c*.42+V((0,0,.12)))*l
            for z in(-1,1): b=len(vs); vs+=[p-V((0,0,.035)),m+d*z*.030,q,p+V((0,0,.040))]; fs.append((b,b+1,b+2,b+3)); b=len(v2); v2+=[p+V((0,0,.040)),m+d*z*.020+V((0,0,.055)),q,q-V((0,0,.012))]; f2.append((b,b+1,b+2,b+3))
        O+=[objet('bractees',vs,fs,X.bractee,False),objet('bractees2',v2,f2,X.bractee2,False)]
    return O
def plante(nom):
    graine(sum(map(ord,nom))*7+3); f=X.fgeante
    if nom=='fougere-0': return palmes((0,0,.10),1.35,17,f,lambda s:1.30-1.05*s,1.75,.30,44,.030,.22)+pied(X,.26,10)
    if nom=='fougere-1': return palmes((0,0,.08),1.02,14,f,lambda s:1.15-.95*s,1.60,.32,38,.030,.22)+palmes((.34,-.22,.05),.62,10,f,lambda s:1.0-.8*s,1.5,.34,30,.026,.2)+pied(X,.30,10)
    if nom=='bananier-0': return arbre4('bananier',0)
    if nom=='bananier-1': return arbre4('bananier',1)
    if nom=='monstera-0': return grandes((0,0,0),11,.95,.66,.44,X.large,(1.45,.55),True,True)+pied(X,.28,8)
    if nom=='monstera-1': return grandes((0,0,0),8,.62,.52,.45,X.large,(1.40,.45),True,True)+palmes((-.32,.10,.04),.60,9,f,lambda s:1.0-.8*s,1.5,.34,30,.026,.2)+pied(X,.28,8)
    if nom=='oreilles': return grandes((0,0,0),10,.70,.70,.46,X.oreille,(1.42,.50),True)+pied(X,.26,8)
    if nom=='heliconia': return grandes((0,0,0),9,.55,1.10,.17,X.oreille,(1.48,1.0))+epis([(.20,-.16),(-.18,-.12),(.02,.20)],1.35,1)+pied(X,.28,8)
    if nom=='bambou': return bambou_t(13,2.45,.42,1)+pied(X,.34,10)
    if nom=='basse-0': return palmes((0,0,.04),.70,13,f,lambda s:.95-.75*s,1.35,.34,32,.026,.2)+palmes((.42,.12,.03),.46,9,f,lambda s:.9-.7*s,1.3,.36,24,.024,.2)+pied(X,.36,8)
    if nom=='basse-1': return grandes((0,0,0),8,.34,.42,.46,X.oreille,(1.30,.35),True)+palmes((.36,-.12,.03),.46,9,f,lambda s:.9-.7*s,1.3,.36,24,.024,.2)+pied(X,.34,8)
    if nom=='basse-2': return palmes((0,0,.04),.56,11,f,lambda s:.95-.75*s,1.35,.34,28,.024,.2)+fleurs(9,[(.30*cos(a),.30*sin(a)-.08,U(.22,.40)) for a in np.linspace(0,tau,5)[:-1]],.13,X.orchis,.055)+pied(X,.32,10)
    raise SystemExit(nom)
def tapis():
    """des lianes qui partent du milieu et serpentent jusqu'au bord, leurs feuilles en cœur, des fougères rases entre elles : un rond de 11 m"""
    graine(909); O=[]; R=5.35; vs=[];fs=[]; v2=[];f2=[]
    for i in range(30):
        a=tau*i/30+U(-.12,.12); r0=U(.1,2.6); L_=U(.62,1.0)*R; m=46; P=[]; q=V((r0*cos(a),r0*sin(a),0)); t=a+U(-.6,.6); f_=U(1.0,2.2); g_=U(0,tau)
        while q.length<L_ and len(P)<90:
            P.append(V((q.x,q.y,.03+.045*abs(sin(len(P)*.33+g_))))); t=math.atan2(q.y,q.x)*.0+a+.95*sin(len(P)*.16*f_+g_)+.25*sin(len(P)*.41+i); q=q+V((cos(t),sin(t),0))*.105
        if len(P)<6: continue
        e=U(.022,.048); O.append(tube('li',P,lambda s:e*(1-.72*s),X.liane if i%3 else X.liane2,res=2))
        for j in range(2,len(P)-1):
            if U(0,1)<.20: continue
            d=(P[j+1]-P[j]).normalized(); w=V((-d.y,d.x,0)); c=1 if j%2 else -1; u=(w*c*U(.6,1.)+d*U(.1,.9)).normalized(); x_=V((-u.y,u.x,0)); l=U(.13,.25); o=P[j]+u*.05+V((0,0,U(.02,.07))); z=V((0,0,1)); A,B=(vs,fs) if U(0,1)<.6 else (v2,f2); b=len(A)
            A+=[o,o-u*l*.10+x_*l*.34+z*.02,o+u*l*.42+x_*l*.40+z*.035,o+u*l+z*U(-.02,.05),o+u*l*.42-x_*l*.40+z*.035,o-u*l*.10-x_*l*.34+z*.02,o+u*l*.42+z*.005]; B+=[(b,b+1,b+2,b+6),(b+6,b+2,b+3),(b+6,b+3,b+4),(b,b+6,b+4,b+5)]
    O+=[objet('fl1',vs,fs,X.oreille,True),objet('fl2',v2,f2,X.large,True)]
    for i in range(46):
        a=i*2.39996; r=R*.94*((i+.5)/46)**.5; k=U(.22,.44); O+=ici_(palmes((0,0,.02),k,8,X.fgeante,lambda s:.55-.45*s,.8,.38,18,.022,.1),(r*cos(a)+U(-.2,.2),r*sin(a)+U(-.2,.2),0))
    c=[];q_=[]
    for i in range(150): a=U(0,tau); r=R*.97*U(0,1)**.5; c.append((r*cos(a),r*sin(a),.0)); q_.append(U(.14,.34))
    O.append(houppe(c,q_,X.fgeante,.040,520,.18,1.0)); return O
def ici_(O,p):
    for o in O: o.matrix_world=M.Translation(p)@o.matrix_world
    return O
NOMS=('fougere-0','fougere-1','bananier-0','bananier-1','monstera-0','monstera-1','oreilles','heliconia','bambou','basse-0','basse-1','basse-2','tapis')
if __name__=='__main__':
    k,n=map(int,sys.argv[1].split('/')); ECH=int(sys.argv[2]) if len(sys.argv)>2 else 48; seul=sys.argv[3].split(',') if len(sys.argv)>3 else NOMS
    sc=eclaire(ECH,int(os.environ.get('FILS',1))); D=f'{S}/sortie/jungle'; os.makedirs(D,exist_ok=True); cap=capteur(sc); sc.cycles.use_denoising=False
    for i,nom in enumerate(seul):
        if i%n!=k: continue
        avant=set(bpy.data.objects); O=tapis() if nom=='tapis' else plante(nom)
        if nom=='tapis':
            cd=bpy.data.cameras.new('haut'); cd.type='ORTHO'; cd.ortho_scale=11.4; cam=bpy.data.objects.new('haut',cd); bpy.context.collection.objects.link(cam); cam.location=(0,0,20); sc.camera=cam; sc.render.resolution_x=sc.render.resolution_y=640
        else: cam=camera_jeu(sc,*CADRE)
        sc.render.filepath=f'{D}/{nom}.png'; bpy.ops.render.render(write_still=True); print('PLANTE',nom,flush=True)
        for o in set(bpy.data.objects)-avant: bpy.data.objects.remove(o,do_unlink=True)
