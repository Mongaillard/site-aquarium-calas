# vivant.py : ce qui fait vrai de près — bêtes et statues tirées des modèles du jeu (modeles.py), eau, feu, paille
# Chargé par batis.py : tout ce qui est ici s'emploie comme le reste de la boîte à outils.
import batis as B
from batis import *
MOD={}
def lum(t,img):
    b=t.nodes.new('ShaderNodeRGBToBW'); L(t,img,b.inputs[0]); return b.outputs[0]
STATUES={'marbre':([(.02,(.300,.245,.180)),(.18,(.540,.470,.370)),(.55,(.790,.720,.610))],.62,0),'bronze':([(.0,(.045,.105,.080)),(.10,(.150,.115,.045)),(.32,(.400,.235,.075)),(.75,(.700,.450,.160))],.46,.62),
 'or':([(.0,(.200,.080,.012)),(.14,(.500,.255,.040)),(.45,(.800,.460,.095)),(.9,(1.0,.690,.230))],.38,.66),'granit':([(.0,(.016,.015,.016)),(.25,(.050,.046,.044)),(.7,(.170,.150,.130))],.36,0),'gres':([(.0,(.150,.075,.026)),(.14,(.360,.200,.075)),(.42,(.620,.400,.175)),(.9,(.800,.580,.300))],.78,0)}
def m_statue(genre,img):
    """le modèle taillé dans une seule matière : sa texture ne donne plus que le relief (creux sombres, arêtes claires)"""
    pts,rug,met=STATUES[genre]; m,t,p=nt(f'st-{genre}-{img.name}'); i=t.nodes.new('ShaderNodeTexImage'); i.image=img; g=plage(t,lum(t,i.outputs[0]),0,.75,.10 if met else .04,.70); n=bruit(t,7,5); a=t.nodes.new('ShaderNodeMath'); a.operation='MULTIPLY'; L(t,g,a.inputs[0]); L(t,plage(t,n.outputs[0],.3,.7,.72,1.22),a.inputs[1])
    coul=ramp(t,a.outputs[0],pts)
    if genre=='bronze':   # le bleu peint devient vert-de-gris, le reste bronze poli
        h=t.nodes.new('ShaderNodeSeparateColor'); h.mode='HSV'; L(t,i.outputs[0],h.inputs[0]); k=t.nodes.new('ShaderNodeMath'); k.operation='MULTIPLY'; L(t,plage(t,h.outputs[0],.42,.47,0,1),k.inputs[0]); L(t,plage(t,h.outputs[1],.22,.40,0,1),k.inputs[1]); coul=mixc(t,k.outputs[0],coul,ramp(t,a.outputs[0],[(.02,(.010,.075,.050)),(.22,(.045,.270,.190)),(.62,(.230,.560,.420))])); L(t,plage(t,k.outputs[0],0,1,met,.10),p.inputs['Metallic'])
    L(t,creuse(t,coul,.10,.70,tuple(x*.35 for x in pts[0][1])),p.inputs['Base Color']); p.inputs['Roughness'].default_value=rug
    if genre!='bronze': p.inputs['Metallic'].default_value=met
    bosse(t,p,g,.18 if met else .45,.02); return m
def modele(nom,p,a=0,s=1.0,mat=None):
    """une bête ou un personnage du jeu, figé (modeles.py), tourné vers -Y ; mat : marbre, bronze, or, granit, grès"""
    if nom not in MOD:
        f=f'{S}/perso/m-{nom}.blend'
        if not os.path.exists(f): import subprocess; subprocess.run([sys.executable,f'{S}/scripts/modeles.py',nom],check=True,stdout=subprocess.DEVNULL)
        with bpy.data.libraries.load(f) as (de,vers): vers.collections=de.collections
        MOD[nom]=list(vers.collections[0].objects)
        for o in MOD[nom]:
            for k,m in enumerate(o.data.materials):
                b=m.name.split('.')[0]
                if b in('tapis','galon','cuir'): o.data.materials[k]={'tapis':X.drap,'galon':X.dore,'cuir':X.cuir}[b]
                elif b.startswith('poil'): c=tuple(m.diffuse_color[:3]); o.data.materials[k]=m_uni('pelage-'+nom,c,.62,0,.12,6)
                elif not m.name.startswith('mod-'):
                    m.name='mod-'+nom; t=m.node_tree; i=[q for q in t.nodes if q.type=='TEX_IMAGE']
                    if nom.startswith('cheval') and i:   # l'ancien tapis, peint sur la croupe, redevient du poil
                        c=[w.diffuse_color[:3] for u in MOD[nom] for w in u.data.materials if w and w.name.startswith('poil')]; c=c[0] if c else (.3,.2,.12); hsv=t.nodes.new('ShaderNodeSeparateColor'); hsv.mode='HSV'; L(t,i[0].outputs[0],hsv.inputs[0]); h=t.nodes.new('ShaderNodeMath'); h.operation='MULTIPLY'; L(t,plage(t,hsv.outputs[0],.50,.56,0,1),h.inputs[0]); L(t,plage(t,hsv.outputs[1],.18,.32,0,1),h.inputs[1]); b_=t.nodes.get('Principled BSDF'); L(t,mixc(t,h.outputs[0],i[0].outputs[0],tuple(c)),b_.inputs['Base Color'])
                    q=m.node_tree.nodes.get('Principled BSDF')
                    if q: q.inputs['Roughness'].default_value=max(.42,q.inputs['Roughness'].default_value) if not q.inputs['Roughness'].links else .5
    O=[]
    for o in MOD[nom]:
        n=o.copy(); bpy.context.collection.objects.link(n)
        if mat:
            n.data=o.data.copy()
            for k,m in enumerate(n.data.materials):
                i=[q.image for q in m.node_tree.nodes if q.type=='TEX_IMAGE' and q.image] if m.node_tree else []
                cle=f'st-{mat}-'+(i[0].name if i else 'uni'); n.data.materials[k]=bpy.data.materials.get(cle) or (m_statue(mat,i[0]) if i else m_uni(cle,STATUES[mat][0][-2][1],STATUES[mat][1],STATUES[mat][2],.2))
        O.append(n)
    return ici(O,p,a,s)
# ---- les bêtes
def cheval(p,a=0,s=1.15,robe=0,selle=True,pose=None): return modele(pose or ('cheval-bai','cheval-blanc','cheval-bai')[robe],p,a+pi/2,s*1.10)
def tete_cheval(p,a=0,robe=0): return modele(('cheval-bai','cheval-blanc','cheval-bai')[robe],(p[0],p[1]+.62,p[2]),a,1.20)
# ---- les statues
def socle_statue(l,h,mat=None,bande=True): return [boite('gs',-l,l,-l,l,0,h,mat or X.mur,.03),boite('gsb',-l-.06,l+.06,-l-.06,l+.06,0,.10,X.mur2,.02),boite('gt',-l-.05,l+.05,-l-.05,l+.05,h-.03,h+.07,X.blanc,.02)]+([boite('gf',-l-.012,l+.012,-l-.012,l+.012,h-.16,h-.07,X.drap,0)] if bande else [])
def garde(p,a=0,h=1.25,qui='hoplite',mat='marbre'): k=h/1.25; return ici(socle_statue(.30,.38)+modele(qui,(0,0,.45),0,.66,mat),p,a,k)
# ---- l'eau
def m_onde(nom,teinte=(.62,.92,.93),rides=.8):
    """une eau claire : on voit la mosaïque au fond, le ciel s'y reflète"""
    m,t,p=nt(nom); o=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0]; n=bruit(t,2.6,1.5); n2=bruit(t,6,1); a=t.nodes.new('ShaderNodeMath'); a.operation='ADD'; L(t,n.outputs[0],a.inputs[0]); L(t,plage(t,n2.outputs[0],0,1,0,.35),a.inputs[1]); b=t.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=rides; b.inputs['Distance'].default_value=.06; L(t,a.outputs[0],b.inputs['Height'])
    tr=t.nodes.new('ShaderNodeBsdfTransparent'); L(t,mixc(t,plage(t,n.outputs[0],.35,.65,0,1),tuple(x*.80 for x in teinte),teinte),tr.inputs[0]); gl=t.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.16; L(t,b.outputs[0],gl.inputs['Normal']); f=t.nodes.new('ShaderNodeFresnel'); f.inputs[0].default_value=1.45; L(t,b.outputs[0],f.inputs['Normal'])
    mx=t.nodes.new('ShaderNodeMixShader'); L(t,f.outputs[0],mx.inputs[0]); L(t,tr.outputs[0],mx.inputs[1]); L(t,gl.outputs[0],mx.inputs[2]); d=t.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(.045,.56,.60,1); m2=t.nodes.new('ShaderNodeMixShader'); m2.inputs[0].default_value=.34; L(t,mx.outputs[0],m2.inputs[1]); L(t,d.outputs[0],m2.inputs[2]); L(t,m2.outputs[0],o.inputs[0]); return m
def m_nappe(nom,c):
    """une eau profonde (puits, auges, cuves) : sombre, avec les reflets du ciel"""
    m,t,p=nt(nom); n=bruit(t,6,3); L(t,ramp(t,n.outputs[0],[(.35,tuple(x*.55 for x in c)),(.65,tuple(x*1.5 for x in c))]),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.05; p.inputs['IOR'].default_value=1.6; bosse(t,p,n.outputs[0],.6,.05); return m
def m_jet():
    m,t,p=nt('jet'); o=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0]; p.inputs['Base Color'].default_value=(.86,.97,1,1); p.inputs['Roughness'].default_value=.15; tr=t.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(.80,.96,1,1); mx=t.nodes.new('ShaderNodeMixShader'); n=bruit(t,30,2); L(t,plage(t,n.outputs[0],.35,.65,.30,.80),mx.inputs[0]); L(t,tr.outputs[0],mx.inputs[1]); L(t,p.outputs[0],mx.inputs[2]); L(t,mx.outputs[0],o.inputs[0]); return m
def m_mosaique(nom,a,b,joint=(.35,.42,.40),ech=9):
    m,t,p=nt(nom); o=t.nodes.new('ShaderNodeTexCoord'); v=t.nodes.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=ech; L(t,o.outputs['Object'],v.inputs[0]); s=t.nodes.new('ShaderNodeSeparateColor'); L(t,v.outputs['Color'],s.inputs[0]); d=t.nodes.new('ShaderNodeTexVoronoi'); d.feature='DISTANCE_TO_EDGE'; d.inputs['Scale'].default_value=ech; L(t,o.outputs['Object'],d.inputs[0])
    L(t,mixc(t,plage(t,d.outputs['Distance'],.02,.07,1,0),mixc(t,s.outputs[0],a,b),joint),p.inputs['Base Color']); p.inputs['Roughness'].default_value=.4; return m
def gouttes(P,r0,r1,mat):
    """une gerbe de gouttelettes, dans un seul maillage"""
    bm=bmesh.new()
    for q in P:
        k=bmesh.ops.create_icosphere(bm,subdivisions=1,radius=U(r0,r1))['verts']
        for v in k: v.co+=V(q)
    me=bpy.data.meshes.new('gou'); bm.to_mesh(me); bm.free(); me.materials.append(mat); [setattr(f,'use_smooth',True) for f in me.polygons]; o=bpy.data.objects.new('gou',me); bpy.context.collection.objects.link(o); return o
def jet(a,b,haut_=.25,r=.024,n=26,gerbe=1.0):
    """un filet d'eau en cloche, de a vers b : lisse au départ, il se défait en gouttes et éclabousse à l'arrivée"""
    a,b=V(a),V(b); P=[a.lerp(b,k/12)+V((0,0,4*haut_*(k/12)*(1-k/12))) for k in range(13)]; Q=[]
    for i in range(n): s=U(.35,1)**.8; k=min(11,int(s*12)); q=P[k].lerp(P[k+1],s*12-k); e=.012+.045*s; Q.append(q+V((U(-e,e),U(-e,e),U(-e,e))))
    for i in range(int(16*gerbe)): w=U(0,tau); d=U(.02,.15); Q.append(b+V((d*cos(w),d*sin(w),U(0,.10)*(1-d/.16))))
    return [tube('jet',P,lambda s:r*(1.0-.55*s)*(1+.22*sin(s*31)),X.jet,res=2),gouttes(Q,.008,.017,X.ecume),rond('rem',tuple(b+V((0,0,.003))),[(.050+r,0),(.030+r*.5,.008),(.001,.010)],X.jet,12)]
def eau_ronde(p,r,z,fond=.26,mat=None): return [cyl('fond',(p[0],p[1],p[2]+z-fond),r,r,.01,mat or X.mosaique,36),cyl('onde',(p[0],p[1],p[2]+z),r,r,.002,X.onde,36)]
def bassin_rond(r,h=.44,n=40):
    """margelle moulurée : plinthe, gorge, tore et larmier, mosaïque au fond"""
    O=[rond('mar',(0,0,0),[(r*1.20,0),(r*1.20,.06),(r*1.15,.08),(r*1.12,.10),(r*1.07,.13),(r*1.055,h*.52),(r*1.09,h*.66),(r*1.15,h*.74),(r*1.17,h*.82),(r*1.17,h*.94),(r*1.14,h),(r*1.00,h),(r*.97,h*.95),(r*.96,.10)],X.blanc,n)]+eau_ronde((0,0,0),r*.965,h*.80,h*.55)
    k=max(10,int(r*17)); return O+[ici([boite('god',-.032,.032,-.018,.018,.15,h*.60,X.drap if i%2 else X.claveau,.012)],(r*1.062*cos(tau*i/k),r*1.062*sin(tau*i/k),0),tau*i/k+pi/2)[0] for i in range(k)]
def vasque_godrons(r,h,n=14,mat=None):
    """une coupe à godrons, comme un coquillage ouvert"""
    vs=[];fs=[]; k=n*6; prof=[(.16,0,0),(.26,.10,.2),(.62,.42,.8),(.92,.80,1),(1.0,.97,1),(.97,1.0,1),(.86,.93,.6),(.10,.80,0)]
    for u,z,g in prof: vs+=[(r*u*(1+.055*g*cos(n*tau*i/k))*cos(tau*i/k),r*u*(1+.055*g*cos(n*tau*i/k))*sin(tau*i/k),h*z) for i in range(k)]
    fs=[(j*k+i,j*k+(i+1)%k,(j+1)*k+(i+1)%k,(j+1)*k+i) for j in range(len(prof)-1) for i in range(k)]; fs.append(tuple(range((len(prof)-1)*k,len(prof)*k))); return objet('god',vs,fs,mat or X.blanc)
def fontaine(p,r=.85,qui='triton',mat='bronze'):
    """bassin rond, coupe à godrons et triton de bronze : l'eau déborde de la coupe"""
    O=bassin_rond(r)+[rond('pied',(0,0,.10),[(.27,0),(.27,.08),(.20,.13),(.13,.22),(.115,.40),(.16,.50),(.22,.54)],X.blanc,24)]+ici([vasque_godrons(.46,.24)],(0,0,.60))+[cyl('ond2',(0,0,.815),.40,.40,.002,X.onde,28),rond('ped',(0,0,.78),[(.18,0),(.18,.10),(.14,.13),(.14,.16)],X.blanc,18)]
    O+=modele(qui,(0,0,.93),0,.50,mat)
    for i in range(12): a=tau*(i+.5)/12; q=r*.66; O+=jet((.455*cos(a),.455*sin(a),.835),(q*cos(a),q*sin(a),.355),.055,.017,9,.55)
    return ici(O,p)
def cascade(p,a=0,l=.62,h=1.35):
    """une niche à mufle de lion d'où l'eau tombe dans une coupe, contre un mur (y=0)"""
    v=contour(0,.34,l*.74,h-.34); O=[objet('nic',[(x,-.02,z) for x,z in v],[tuple(range(len(v)))],X.mosaique,False)]+arc_claveaux(0,.34,l*.74,h-.34,0,.13,.10,7); r=l*.62
    O+=[rond('muf',(0,0,0),[(.13,0),(.12,.05),(.07,.10),(.001,.115)],X.dore,14)]; penche(O[-1:],(0,-.02,h*.80),'X',pi/2)
    O+=[o for x in(-.05,.05) for o in jet((x,-.12,h*.78),(x*1.8,-.36,.39),.03,.026,12,.7)]
    return ici(O+ici([vasque_godrons(r*1.06,.40,11)]+[cyl('vao',(0,0,.375),r*.90,r*.90,.002,X.onde,24)],(0,-.28,0)),p,a)
# ---- le feu
def m_feu(nom='feu',C=((1.0,.62,.060),(1.0,.36,.010),(.95,.140,.002),(.50,.022,.000))):
    """flamme : jaune au cœur, orange, rouge et transparente au bout"""
    m,t,p=nt(nom); o=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0]; a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='feu'; s=a.outputs['Fac']; e=t.nodes.new('ShaderNodeEmission'); L(t,ramp(t,s,list(zip((.0,.22,.52,1),C))),e.inputs[0]); L(t,plage(t,s,0,.7,1.55,.95),e.inputs[1])
    tr=t.nodes.new('ShaderNodeBsdfTransparent'); w=t.nodes.new('ShaderNodeLayerWeight'); w.inputs[0].default_value=.35; q=t.nodes.new('ShaderNodeMath'); q.operation='MULTIPLY'; L(t,plage(t,s,.45,1.0,1,.12),q.inputs[0]); L(t,plage(t,w.outputs['Facing'],.25,.95,1,.10),q.inputs[1]); mx=t.nodes.new('ShaderNodeMixShader'); L(t,q.outputs[0],mx.inputs[0]); L(t,tr.outputs[0],mx.inputs[1]); L(t,e.outputs[0],mx.inputs[2]); L(t,mx.outputs[0],o.inputs[0]); return m
def m_charbon():
    m,t,p=nt('charbon'); n=bruit(t,9,4); p.inputs['Base Color'].default_value=(.018,.014,.012,1); p.inputs['Roughness'].default_value=.9; L(t,ramp(t,n.outputs[0],[(.40,(.9,.16,.010)),(.55,(.55,.035,.002))]),p.inputs['Emission Color']); L(t,plage(t,n.outputs[0],.42,.56,2.2,0),p.inputs['Emission Strength']); return m
def flammes(p,r=.14,h=.42,n=9,mat=None):
    """un bouquet de langues de feu : renflées en bas, effilées et tordues en haut"""
    vs=[];fs=[];w=[]; m=8; k=11
    for i in range(n):
        a=tau*i*.382; d=r*.72*(i/max(1,n-1))**.6; H=h*(1.05-.60*d/max(r,.001))*U(.78,1.15); R=r*U(.34,.50); tx,ty=U(0,tau),U(0,tau); b=len(vs)
        for j in range(k):
            s=j/(k-1); e=R*(.55+.9*s)*(1-s)**.85*1.35 if s<1 else .001; cx=d*cos(a)*(1-.55*s)+R*.85*s*sin(tx+s*4.2); cy=d*sin(a)*(1-.55*s)+R*.85*s*sin(ty+s*4.2)
            for q in range(m): vs.append((cx+e*cos(tau*q/m+s*1.3),cy+e*.8*sin(tau*q/m+s*1.3),H*s)); w.append(min(1,s*H/h))
        fs+=[(b+j*m+q,b+j*m+(q+1)%m,b+(j+1)*m+(q+1)%m,b+(j+1)*m+q) for j in range(k-1) for q in range(m)]
    o=objet('feu',vs,fs,mat or X.feu); t=o.data.attributes.new('feu','FLOAT','POINT'); t.data.foreach_set('value',w); return ici([o],p)
def braises(p,r,n=14,t=.055): return [roc((p[0]+r*U(0,1)**.5*cos(q),p[1]+r*U(0,1)**.5*sin(q),p[2]+U(-.01,.03)),(t*U(.8,1.3),t,t*.8),1500+i,X.charbon) for i,q in enumerate(U(0,tau) for _ in range(n))]
def brasero(p,h=.75):
    """coupe de bronze sur trépied, braises et flammes"""
    O=[rond('bra',(0,0,h),[(.05,0),(.09,.02),(.20,.11),(.235,.19),(.255,.20),(.255,.225),(.20,.225),(.17,.15)],X.bronze,22)]+[tube('bp',[(.10*cos(a),.10*sin(a),h+.03),(.13*cos(a),.13*sin(a),h*.55),(.22*cos(a),.22*sin(a),.02),(.26*cos(a),.26*sin(a),0)],.022,X.bronze,res=3) for a in(.3,.3+tau/3,.3+2*tau/3)]+[rond('ba',(0,0,h*.42),[(.145,0),(.16,.012),(.145,.024)],X.bronze,18)]
    return ici(O+braises((0,0,h+.19),.15,9,.05)+flammes((0,0,h+.17),.17,.52,10),p)
# ---- la paille et l'exercice
def corde(p,r,e=.014,a=0): return tube('crd',[(p[0]+r*cos(tau*i/16),p[1]+r*sin(tau*i/16),p[2]+a*sin(tau*i/16)) for i in range(17)],e,X.corde,res=2)
def mannequin(p,a=0):
    """un homme de paille : toile de sac ficelée sur une croix, paille qui dépasse, bouclier cabossé"""
    O=[tube('mp',[(0,0,0),(0,.01,1.0)],.040,X.poutre,res=2),tube('mb',[(-.40,0,.86),(.40,0,.84)],.032,X.poutre,res=2)]
    O+=[tube('mc',[(0,0,.40),(.005,0,.50),(0,0,.66),(0,0,.82),(0,0,.95)],lambda s:(.125,.165,.150,.185,.085)[min(4,int(s*4.99))]*1.0,X.jute,res=5),tube('mbr',[(-.33,0,.86),(0,0,.87),(.33,0,.845)],lambda s:.075+.035*sin(pi*s),X.jute,res=4),*spheres([(0,-.01,1.10)],.125,X.jute,2)]
    O+=[corde((0,0,.52),.170),corde((0,0,.70),.160,.014,.02),corde((0,0,.985),.080),brins(16,.10,.20,1.3,X.ble,.012,.9,(0,0,.98)),brins(18,.11,.16,1.4,X.ble,.012,.6,(0,0,.33))]+[brins(9,.03,.15,1.4,X.ble,.011,.7,(s*.36,0,.83)) for s in(-1,1)]
    O+=[tube('cou',[(-.12,-.135,.90),(.02,-.175,.70),(.14,-.13,.52)],.012,X.poutre,res=2)]   # une estafilade
    return ici(O+bouclier_mur((-.36,-.07,.84),.19),p,a)
def armure(p,a=0): return ici([tube('ap',[(0,0,0),(0,0,.95)],.035,X.poutre,res=2),tube('ab',[(-.24,0,.92),(.24,0,.92)],.028,X.poutre,res=2)]+[tube('aq',[(0,0,.10),(.24*cos(q),.24*sin(q),0)],.030,X.poutre,res=2) for q in(.4,2.0,3.6,5.2)]+modele('armure',(0,0,-.30),0,.98),p,a)
def matieres_vives():
    X.onde=m_onde('onde'); X.jet=m_jet(); X.mosaique=m_mosaique('mosaique',(.060,.46,.54),(.18,.70,.70),(.42,.62,.58),2.6); X.feu=m_feu(); X.feu2=m_feu('feu2',((.55,1.0,.80),(.14,.95,.78),(.020,.60,.56),(.005,.25,.27))); X.eau=m_nappe('eau_',(.012,.150,.165)); X.charbon=m_charbon(); X.cuir=m_uni('cuir',(.130,.050,.020),.55,0,.35,5); X.corde=m_uni('corde',(.40,.28,.13),.9,0,.2,12); X.jute=m_uni('jute',(.42,.300,.150),.92,0,.30,7)
    m,t,p=nt('bronze'); n=bruit(t,5,5); L(t,creuse(t,ramp(t,n.outputs[0],[(.30,(.10,.11,.055)),(.45,(.42,.235,.070)),(.72,(.78,.49,.17))]),.08,.6,(.02,.05,.035)),p.inputs['Base Color']); p.inputs['Metallic'].default_value=.9; p.inputs['Roughness'].default_value=.38; X.bronze=m
