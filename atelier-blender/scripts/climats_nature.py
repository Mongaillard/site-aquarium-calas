# climats_nature.py <k/n> [ech] [espèces] : les arbres des climats (sortie/arbres/<espèce>-0|1.png), mêmes cadre et lumière que nature.py
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from nature import *; import nature
def tronc_palme(nom,c,ec):
    """un stipe : des anneaux serrés, la cicatrice de chaque palme tombée"""
    m,t,p=nt(nom); k=ramp(t,bruit(t,5,5).outputs[0],[(.28,tuple(x*.55 for x in c)),(.52,c),(.76,tuple(min(1,x*1.5) for x in c))]); w=t.nodes.new('ShaderNodeTexWave'); w.bands_direction='Z'; w.inputs['Scale'].default_value=ec; w.inputs['Distortion'].default_value=1.6; w.inputs['Detail'].default_value=2; tc=t.nodes.new('ShaderNodeTexCoord'); L(t,tc.outputs['Object'],w.inputs['Vector'])
    L(t,mixc(t,.55,k,ramp(t,w.outputs[0],[(0,(.30,.28,.26)),(.35,(1,1,1)),(1,(1,1,1))]),'MULTIPLY'),p.inputs['Base Color']); b=t.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.8; b.inputs['Distance'].default_value=.03; L(t,w.outputs[0],b.inputs['Height']); L(t,b.outputs[0],p.inputs['Normal']); p.inputs['Roughness'].default_value=.9; return m
def ecorce(nom,c,raies=None):
    """écorce ; `raies` : les entailles sombres du bouleau"""
    m,t,p=nt(nom); k=ramp(t,bruit(t,6,6).outputs[0],[(.30,tuple(x*.55 for x in c)),(.55,c),(.78,tuple(min(1,x*1.35) for x in c))]); 
    if raies: n=bruit(t,1,3); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(5,5,26); tc=t.nodes.new('ShaderNodeTexCoord'); L(t,tc.outputs['Object'],mp.inputs[0]); L(t,mp.outputs[0],n.inputs['Vector']); k=mixc(t,plage(t,n.outputs[0],.60,.68,0,1),k,raies_c(t,raies))
    L(t,k,p.inputs['Base Color']); p.inputs['Roughness'].default_value=.92; return m
def raies_c(t,c): n=t.nodes.new('ShaderNodeRGB'); n.outputs[0].default_value=(*c,1); return n.outputs[0]
def m_neige():
    m,t,p=nt('neige'); L(t,ramp(t,bruit(t,7,4).outputs[0],[(.3,(.72,.78,.88)),(.6,(.90,.92,.96))]),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.62; p.inputs['Subsurface Weight'].default_value=.25; p.inputs['Subsurface Radius'].default_value=(.05,.07,.10); b=t.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.35; b.inputs['Distance'].default_value=.03; L(t,bruit(t,16,4).outputs[0],b.inputs['Height']); L(t,b.outputs[0],p.inputs['Normal']); return m
X.coco=F('coco',(.040,.095,.010),(.105,.200,.024),(.26,.36,.06),.34); X.datte=F('datte',(.040,.080,.026),(.110,.170,.058),(.25,.31,.12),.28); X.palmseche=F('palmseche',(.16,.10,.035),(.33,.21,.08),(.52,.37,.16),.2); X.banane=F('banane',(.045,.130,.014),(.115,.245,.030),(.28,.42,.07),.45); X.flam=F('flam',(.028,.085,.012),(.075,.165,.028),(.17,.28,.05)); X.acac=F('acac',(.040,.062,.016),(.100,.130,.034),(.21,.23,.07)); X.epi_=F('epicea',(.012,.040,.030),(.034,.085,.058),(.090,.165,.100)); X.or1=F('bouleaudor',(.30,.130,.012),(.60,.33,.030),(.86,.58,.10)); X.or2=F('meleze',(.24,.105,.014),(.50,.26,.032),(.76,.47,.09))
X.stipe=tronc_palme('stipe',(.30,.235,.165),9.0); X.ecaille=tronc_palme('ecaille',(.20,.135,.080),13.0); X.blanc=ecorce('bouleau',(.68,.65,.58),(.035,.028,.024)); X.gris=ecorce('boismort',(.30,.255,.205)); X.rouge=ecorce('acaciat',(.17,.105,.065)); X.neige=m_neige(); X.fleurf=m_uni('fleurf',(.86,.10,.012),.6,0,.30); X.noix=m_uni('noix',(.16,.115,.035),.55,0,.4); X.regime=m_uni('regime',(.60,.26,.035),.6,0,.4); X.tige=m_uni('tigeb',(.20,.24,.06),.6,0,.4)
def palmes(o,L_,n,mat,inc,chute,larg=.32,pas=46,fol=.030,vrille=.35):
    """une couronne : chaque palme est une côte arquée et deux rangs de folioles ; quatre sommets par foliole. inc(i)->élévation au départ"""
    vs=[];fs=[];C=[]
    for i in range(n):
        a=tau*i*.382+U(-.12,.12); d=V((cos(a),sin(a),0)); w=V((-d.y,d.x,0)); e=inc(i/n)+U(-.08,.08); l=L_*U(.88,1.08); P=[]; q=V(o)+d*.04; th=e; m=14
        for j in range(m+1): P.append(q.copy()); q=q+(d*cos(th)+V((0,0,sin(th))))*(l/m); th-=chute*(1+1.3*j/m)/m*U(.9,1.1)
        C.append(P)
        for j in range(pas):
            s=.10+.90*(j/(pas-1)); u=s*m; k=min(m-1,int(u)); p=P[k].lerp(P[k+1],u-k); dr=(P[k+1]-P[k]).normalized(); up=w.cross(dr).normalized(); lg=larg*L_*(.34+.66*sin(pi*min(1,.12+.95*s))**.8)*(1-.35*s)*U(.82,1.12)
            for c in(-1,1):
                v=(w*c*.92+dr*(.42+.5*s)-up*(-.10+vrille*U(.5,1.4))).normalized(); t=dr*fol*(1.1-.5*s); g=V((0,0,-.16*lg)); b=len(vs); z=w*c*.004; vs+=[p-t+z,p+v*lg*.55-t*.7+g*.35,p+v*lg+g,p+v*lg*.5+t]; fs.append((b,b+1,b+2,b+3))
    O=[objet('palmes',vs,fs,mat,False)]; O+=[tube('cote',P,lambda s:.020*(1-.8*s),X.tige if mat is not X.palmseche else X.palmseche,res=1) for P in C]; return O
LEGER=False   # vrai pour la vue à 360° (maquette.py) : la même neige, en quatre fois moins de facettes
def nappe(c,r,plat=.5):
    """la neige posée sur les branches : une calotte par touffe, qui se fond dans sa voisine"""
    vs=[];fs=[]; R,N=(2,5) if LEGER else (5,9)
    if LEGER and len(c)>9: c=c[::2]; r=[x*1.25 for x in r[::2]]
    for p,q in zip(c,r):
        q=q*U(.80,1.0); k=len(vs); vs.append(V((p[0],p[1],p[2]+q*plat*1.05)))
        for i in range(1,R+1):
            f=i/R*1.45
            for j in range(N): a=tau*j/N; e=q*sin(f)*U(.88,1.14); vs.append(V((p[0]+e*cos(a),p[1]+e*sin(a),p[2]+q*plat*(cos(f)*1.05)+U(-.012,.012)-(.03 if i==R else 0))))
        fs+=[(k,k+1+j,k+1+(j+1)%N) for j in range(N)]+[(k+1+(i-1)*N+j,k+1+i*N+j,k+1+i*N+(j+1)%N,k+1+(i-1)*N+(j+1)%N) for i in range(1,R) for j in range(N)]
    return objet('nappe',vs,fs,X.neige,True)
def manteau(P):
    """la neige d'une branche : un bourrelet qui suit sa courbe, épais au milieu, effilé au bout. P : [(point, demi-largeur)]"""
    if LEGER: P=P[::2]
    vs=[];fs=[]; n=len(P); N=5 if LEGER else 7
    for i,(p,l) in enumerate(P):
        d=(V(P[min(n-1,i+1)][0])-V(P[max(0,i-1)][0])).normalized(); w=V((-d.y,d.x,0)).normalized(); e=l*U(.82,1.16)
        for j in range(N): a=pi*(j/(N-1)); vs.append(V(p)+w*cos(a)*e+V((0,0,.62*e*sin(a)-(.05 if j in(0,N-1) else 0)))+V((U(-.008,.008),U(-.008,.008),U(-.008,.008))))
    fs=[(i*N+j,i*N+j+1,(i+1)*N+j+1,(i+1)*N+j) for i in range(n-1) for j in range(N-1)]+[tuple(range(N))[::-1],tuple((n-1)*N+j for j in range(N))]; return objet('nappe',vs,fs,X.neige,True)
def conifere(h,R0,E_,mat,neige=False,serre_=1.0,dens=2600):
    O=[tube('t',[(0,0,0),(0,0,h*.97)],lambda s:.13*(1-.93*s),X.ecorce,res=3)]; c=[];r=[]; M_=[]
    for j in range(E_):
        s=j/(E_-1); z=h*(.14+.82*s); R=R0*(1-s)**.90+.06; m=max(3,int((11*(1-s)+3)*serre_))
        for i in range(m):
            a=tau*i/m+j*.9+U(-.25,.25); lg=R*U(.74,1.14)
            if neige and U(0,1)<.93: M_.append(manteau([((lg*w*cos(a+.05*sin(w*5)),lg*w*sin(a+.05*sin(w*5)),z-.42*lg*w*w+.10*(1-s)+.035),(.050+.118*(1-s))*sin(pi*(.10+.80*w))**.7*(1.05-.30*w)) for w in(.10,.28,.46,.64,.80,.93,1.0)]))
            for w in(.30,.58,.86): c.append((lg*w*cos(a),lg*w*sin(a),z-(.42 if neige else .32)*lg*w*w)); r.append((.23-.10*w)*(.48+.62*(1-s))*(1.08 if neige else 1))
    c.append((0,0,h*.985)); r.append(.07); O.append(houppe(c,r,mat,.042,dens,.55,.7))
    if neige: O+=M_+[nappe([(0,0,h*.985)],[.085],1.1)]
    return O
def rameaux(a,d,l,r,n,mat,O,F_,ouv=.55,neige=None):
    """une charpente nue : chaque branche se divise, plus fine à chaque fois"""
    b=V(a)+V(d).normalized()*l; m=(V(a)+b)/2+V((U(-1,1),U(-1,1),U(-.3,.6)))*l*.08; O.append(tube('br',[V(a),m,b],lambda s:r*(1-.42*s),mat,res=2 if r>.03 else 1))
    if neige is not None and r<.09: neige+=[(tuple(V(a).lerp(b,q)+V((0,0,r*.75))),max(.035,r*1.15)) for q in np.linspace(.08,.98,max(3,int(l/.07)))]
    if n==0: F_.append(tuple(b)); return
    k=3 if n>2 else 2
    for i in range(k):
        w=V((U(-1,1),U(-1,1),U(-.35,.75))).normalized(); e=(V(d).normalized()+w*ouv*U(.8,1.3)); rameaux(tuple(b),e,l*U(.62,.82),r*.60,n-1,mat,O,F_,ouv,neige)
def arbre4(genre,g):
    graine(g*37+hash_(genre)%997); O=[]; pr=.36; herbes=True
    if genre=='cocotier':   # penché, haut, la couronne ouverte
        h=U(4.0,4.4) if g==0 else U(3.3,3.7); lx=(-.85,.62)[g]; T=[(lx*s**1.7,-.12*s,h*s) for s in np.linspace(0,1,12)]; O=[tube('t',T,lambda s:.135*(1-.42*s)+.10*max(0,1-s*9)**2,X.stipe,res=4)]; o=T[-1]
        O+=palmes(o,1.72,19,X.coco,lambda s:1.05-1.55*s,1.35)+palmes((o[0],o[1],o[2]-.05),1.25,3,X.palmseche,lambda s:-1.05,.35); O+=spheres([(o[0]+.15*cos(a),o[1]+.15*sin(a)-.03,o[2]-.13+U(-.04,.04)) for a in np.linspace(.3,tau,7)[:-1]],.092,X.noix,2); pr=.32
    elif genre=='palmier':   # palmier royal : droit, lisse, un manchon vert, la couronne en boule
        h=U(3.5,3.9); T=[(.05*sin(s*3),0,h*s) for s in np.linspace(0,1,12)]; O=[tube('t',T,lambda s:.115+.035*sin(pi*min(1,s*1.6))-.03*s+.05*max(0,1-s*8)**2,X.stipe,res=4),tube('manchon',[(T[-1][0],0,h-.03),(T[-1][0],0,h+.42)],lambda s:.088*(1-.35*s),X.tige,res=4)]
        O+=palmes((T[-1][0],0,h+.36),1.45,17,X.coco,lambda s:1.25-1.45*s,1.70,.36,46,.034,.75); pr=.32
    elif genre=='dattier':   # l'oasis : stipe écailleux, couronne dense et raide, régimes orangés
        h=U(2.9,3.3); T=[((.10,-.14)[g]*sin(s*2.2),0,h*s) for s in np.linspace(0,1,14)]; O=[tube('t',T,lambda s:.165-.02*s+.012*(int(s*13)%2)+.05*max(0,1-s*7)**2,X.ecaille,res=4)]; o=T[-1]
        O+=palmes(o,1.62,30,X.datte,lambda s:1.28-1.65*s,.95,.26,44,.024,.16)+palmes((o[0],o[1],o[2]-.10),1.05,9,X.palmseche,lambda s:-.55-.6*s,.55,.24,26,.022,.3)
        for a in np.linspace(.4,tau,5)[:-1]: b=V((o[0]+.38*cos(a),o[1]+.38*sin(a),o[2]-.22)); O.append(tube('regime',[V(o),V((o[0]+.26*cos(a),o[1]+.26*sin(a),o[2]+.02)),b],.014,X.regime,res=1)); O+=spheres([tuple(b+V((U(-.10,.10),U(-.10,.10),U(-.26,.03)))) for _ in range(26)],.030,X.regime)
        pr=.34
    elif genre=='bananier':
        O=[]
        for k,(x,y,H) in enumerate([(0,.10,1.55),(.42,-.16,1.10),(-.44,-.10,1.25)][:3 if g==0 else 2]):
            T=[(x+.05*s,y,H*s) for s in np.linspace(0,1,5)]; O.append(tube('t',T,lambda s:.11*(1-.45*s),X.tige,res=4)); vs=[];fs=[]; o=V(T[-1]); n=9
            for i in range(n):
                a=tau*i*.382+k+U(-.15,.15); d=V((cos(a),sin(a),0)); w=V((-d.y,d.x,0)); th=1.25-1.0*i/n; l=U(1.25,1.60)*(H/1.55)**.5; q=o.copy(); m=18; P=[q.copy()]
                for j in range(m): q=q+(d*cos(th)+V((0,0,sin(th))))*(l/m); th-=1.55*(.4+1.5*j/m)/m; P.append(q.copy())
                for j in range(3,m):   # le limbe, fendu par le vent en lanières
                    s=(j+.5)/m; e=.24*(H/1.55)**.5*sin(pi*min(1,(s-.12)*1.12))**.55; dr=(P[j+1]-P[j]); ch=U(-.10,.02)-.06
                    for c in(-1,1): b=len(vs); f=U(.80,1.04); vs+=[P[j],P[j]+w*c*e*f+dr*.55+V((0,0,ch)),P[j+1]+w*c*e*f*.98+dr*.42+V((0,0,ch)),P[j+1]]; fs.append((b,b+1,b+2,b+3))
                O.append(tube('cote',P,lambda s:.022*(1-.8*s),X.tige,res=1))
            O.append(objet('limbes',vs,fs,X.banane,False))
        pr=.40
    elif genre=='flamboyant':   # large ombrelle, piquée de fleurs rouge orangé
        h=1.75; O=[tube('t',[(0,0,0),(-.08,.03,.7),(.04,0,h)],lambda s:.24*(1-.4*s),X.gris,res=4)]+racines(X,.24); c=[];r=[]
        for i in range(17): a=tau*i*.382; R=1.55*((i+.6)/17)**.55; c.append((R*cos(a),R*sin(a),h+1.10-.55*(R/1.55)**2+U(-.10,.10))); r.append(U(.44,.60))
        O+=[branche((0,0,h*.80),(q[0]*.8,q[1]*.8,q[2]-.18),.07) for q in c[4:14]]; O.append(houppe(c,r,X.flam,.050,1700,.55,1.1)); O.append(houppe([(x,y,z+q*.20) for (x,y,z),q in zip(c,r)][3::2],[q*.92 for q in r][3::2],X.fleurf,.046,520,.52,1.3,.95)); pr=.46
    elif genre=='acacia':   # la savane : une table très plate sur des branches en éventail
        h=2.15; F_=[]; O=[tube('t',[(0,0,0),(.07,.02,.45),(.02,0,.95)],lambda s:.17*(1-.35*s),X.rouge,res=4)]+racines(X,.16,4); c=[];r=[]
        for i in range(17): a=tau*i*.382; R=1.52*((i+.5)/17)**.52; c.append((R*cos(a)*1.06+(.10,-.12)[g],R*sin(a)*1.06,h+.55+U(-.05,.10))); r.append(U(.40,.54))
        for q in c[3:]: m_=V((q[0]*.42,q[1]*.42,h*.74)); O.append(tube('br',[V((.02,0,.88)),m_,V((q[0]*.92,q[1]*.92,q[2]-.06))],lambda s:.055*(1-.65*s),X.rouge,res=2))
        O.append(houppe(c,r,X.acac,.044,3300,.20,1.0)); herbes=False; pr=.4
    elif genre in('mort','mort-neige'):
        F_=[]; N=[] if genre=='mort-neige' else None; O=[tube('t',[(0,0,0),(.05,.02,.55),(-.03,0,1.15)],lambda s:.17*(1-.35*s),X.gris if N is None else X.ecorce,res=4)]+[o for o in racines(X,.17,5)]
        for o in O[1:]: o.data.materials.clear(); o.data.materials.append(X.gris if N is None else X.ecorce)
        for i in range(4): a=tau*i/4+g+U(-.3,.3); rameaux((-.03,0,1.05),(cos(a)*.75,sin(a)*.75,.95),.72,.085,3,X.gris if N is None else X.ecorce,O,F_,.62,N)
        if N: O.append(nappe([p for p,_ in N],[q for _,q in N],.75))
        herbes=N is None; pr=.34
    elif genre=='epicea': O=conifere(U(4.5,5.0),.78,11,X.epi_,False,.80,2500); pr=.32
    elif genre=='meleze': O=conifere(U(4.2,4.7),.95,9,X.or2,False,.85,1500); pr=.36
    elif genre=='sapin-neige': O=conifere(U(4.8,5.3),1.22,9,X.epi_,True); pr=.40; herbes=False
    elif genre=='epicea-neige': O=conifere(U(4.2,4.7),.80,10,X.epi_,True,.85); pr=.34; herbes=False
    else:   # bouleau d'automne : trois fûts blancs, un feuillage d'or léger
        O=[];c=[];r=[]
        for k,(x,y,H) in enumerate([(0,.05,3.9),(.24,-.08,3.3),(-.22,-.04,2.9)][:3 if g==0 else 2]):
            T=[(x*(1+1.4*s),y*(1+1.4*s),H*.90*s) for s in np.linspace(0,1,6)]; O.append(tube('t',T,lambda s:.080*(1-.70*s),X.blanc,res=3))
            for i in range(13): s=.40+.60*i/12; a=tau*i*.382+k; R=.62*(1-abs(s-.62)*1.25)*U(.75,1.1); q=(x*(1+1.4*s)+R*cos(a),y*(1+1.4*s)+R*sin(a),H*s+.05); c.append(q); r.append(U(.25,.36)*(1.05-.35*s)); O.append(tube('br',[V((x*(1+1.4*s),y*(1+1.4*s),H*s*.90)),V(q)],lambda s:.018*(1-.6*s),X.blanc,res=1))
        O.append(houppe(c,r,X.or1,.046,2900,.95,.8)); pr=.36
    if genre.endswith('neige'): return O
    return O+(pied(X,pr) if herbes and genre not in('dattier','mort') else [pierre((pr*.95*cos(a),pr*.95*sin(a),0),U(.05,.10),int(U(0,99)),False) for a in(.7,3.6,5.1)]+[brins(9,.05,U(.14,.24),.9,X.sec,.012,p=(pr*cos(a),pr*sin(a),0)) for a in np.linspace(0,tau,6)[:-1]])
ESPECES=('cocotier','palmier','bananier','flamboyant','dattier','acacia','mort','epicea','meleze','bouleau','sapin-neige','epicea-neige','mort-neige')
CADRE=(340,310,122,244)
if __name__=='__main__':
    k,n=map(int,sys.argv[1].split('/')); ECH=int(sys.argv[2]) if len(sys.argv)>2 else 48; seul=sys.argv[3].split(',') if len(sys.argv)>3 else ESPECES
    sc=eclaire(ECH,int(os.environ.get('FILS',1))); os.makedirs(f'{S}/sortie/arbres',exist_ok=True); cap=capteur(sc); sc.cycles.use_denoising=False
    for i,(g,e) in enumerate([(g,e) for g in range(2) for e in seul]):
        if i%n!=k: continue
        avant=set(bpy.data.objects); O=arbre4(e,g)
        if g:
            T_=M.Rotation(2.2,4,'Z')@M.Diagonal((1.07,1.07,.92,1))
            for o in O: o.matrix_world=T_@o.matrix_world
        cam=camera_jeu(sc,*CADRE); sc.render.filepath=f'{S}/sortie/arbres/{e}-{g}.png'; bpy.ops.render.render(write_still=True); print('ARBRE',e,g,flush=True)
        for o in set(bpy.data.objects)-avant: bpy.data.objects.remove(o,do_unlink=True)
