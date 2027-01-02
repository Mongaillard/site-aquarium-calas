# foyer.py <eteint|allume> [ech] [fils] : le foyer sacré d'un peuple (missions d'histoire) — une aire de pierre ronde, huit bornes coiffées de
# bronze (une par peuple), une vasque de bronze sur son tambour. Éteint : bûches noires et cendre froide. Allumé : les braises et leur lueur ;
# les flammes, elles, sont celles du jeu (js/sorts.js), pour qu'elles bougent.  Sortie : sortie/foyer/<état>.png, puis  foyer.py assemble  les pose côte à côte dans jeu/assets/foyer.webp
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
if sys.argv[1]=='assemble':
    from PIL import Image
    d=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'sortie','foyer'); I=[Image.open(f'{d}/{e}.png').convert('RGBA') for e in('eteint','allume')]; w,h=I[0].size
    P=Image.new('RGBA',(2*w,h)); [P.paste(i,(k*w,0)) for k,i in enumerate(I)]; f=d+'/../../../jeu/assets/foyer.webp'; P.save(f,quality=88,method=6); print(P.size,os.path.getsize(f)//1024,'Ko'); sys.exit()
from vivant import *
from studio import *
etat=sys.argv[1]; ech=int(sys.argv[2]) if len(sys.argv)>2 else 48; fils=int(sys.argv[3]) if len(sys.argv)>3 else 2
K=3; L_,H_=96*K,84*K                     # trois cases de large ; le centre du foyer au milieu, à 62 % de la hauteur
vide(); sc=bpy.context.scene; matieres_batis(); matieres_vives()
import batis; U=batis.U
O=[]
# l'aire : deux anneaux de dalles usées autour d'un disque
O+=[rond('aire',(0,0,0),[(1.26,0),(1.26,.035),(1.22,.055),(.001,.055)],X.mur2,48)]
for r0,r1,n,z in((.64,.92,11,.075),(.94,1.22,16,.070)):
    for i in range(n):
        a0=tau*i/n+.02+(.1 if n==11 else 0); a1=tau*(i+1)/n-.02+(.1 if n==11 else 0); h=z+U(-.012,.012); m=6; q=[a0+(a1-a0)*j/m for j in range(m+1)]
        b=[(r0*cos(a),r0*sin(a)) for a in q]+[(r1*cos(a),r1*sin(a)) for a in reversed(q)]; k=len(b)
        vs=[(x,y,.03) for x,y in b]+[(x,y,h) for x,y in b]; o=objet('dalle',vs,[tuple(range(k,2*k))]+[(j,(j+1)%k,(j+1)%k+k,j+k) for j in range(k)],X.mur if (i*7+n)%3 else X.mur2,False)
        m_=o.modifiers.new('b','BEVEL'); m_.width=.014; m_.segments=2; O.append(o)
# les huit bornes, une par peuple
for i in range(8):
    a=tau*(i+.5)/8; x,y=1.08*cos(a),1.08*sin(a); h=.46+U(-.03,.03)
    O+=ici([boite('borne',-.085,.085,-.075,.075,0,h,X.mur,.022),boite('coiffe',-.10,.10,-.088,.088,h-.01,h+.045,X.bronze,.012),rond('bouton',(0,0,h+.04),[(.04,0),(.052,.025),(.03,.055),(.001,.062)],X.bronze,12)],(x,y,.05),a+pi/2)
# le tambour et la vasque
O+=[rond('tambour',(0,0,.05),[(.40,0),(.40,.05),(.33,.08),(.30,.28),(.34,.33),(.34,.36),(.001,.36)],X.mur,28)]
O+=[rond('vasque',(0,0,.40),[(.14,0),(.20,.02),(.42,.13),(.52,.24),(.555,.245),(.56,.285),(.52,.29),(.47,.235),(.30,.15),(.001,.13)],X.bronze,40)]
for i in range(8):
    a=tau*i/8; O+=ici([rond('clou',(0,0,0),[(.030,0),(.026,.018),(.001,.026)],X.bronze,10)],(.50*cos(a),.50*sin(a),.60),0)
# ce qui brûle, ou ce qu'il en reste
def noir(nom,c,r=.95):
    m,t,p=nt(nom); n=bruit(t,7,5); L(t,ramp(t,n.outputs[0],[(.35,tuple(x*.45 for x in c)),(.65,tuple(min(1,x*1.7) for x in c))]),p.inputs['Base Color']); p.inputs['Roughness'].default_value=r; bosse(t,p,n.outputs[0],.6,.02); return m
CENDRE=noir('cendre',(.24,.225,.21)); BRULE=noir('brule',(.030,.026,.024),.8)
lit=rond('lit',(0,0,.55),[(.455,0),(.38,.045),(.20,.075),(.001,.085)],CENDRE,36); O.append(lit)
for i,(a,d,l,z) in enumerate(((.3,.04,.33,.66),(1.5,-.05,.30,.69),(2.6,.07,.28,.73),(-.5,.10,.24,.77))):
    c,s=cos(a),sin(a); O.append(tube('buche',[(-l*c-d*s,-l*s+d*c,z-.03),(-d*s,d*c,z+.01),(l*c-d*s,l*s+d*c,z+.02)],lambda t,l=l:.052*(1-.25*abs(2*t-1)),BRULE,res=5))
if etat=='allume':
    O+=braises((0,0,.63),.36,46,.055)+braises((0,0,.70),.22,20,.05)
    for r,z,f in((.10,1.00,34),(.05,.74,10)):
        l=bpy.data.lights.new('feu','POINT'); l.energy=f; l.color=(1.0,.46,.12); l.shadow_soft_size=r; o=bpy.data.objects.new('feu',l); sc.collection.objects.link(o); o.location=(0,-.05,z)
else: O+=braises((0,0,.62),.34,0)+[roc((.34*cos(q),.34*sin(q),.62),(.05,.04,.03),1700+i,BRULE) for i,q in enumerate((.2,1.1,2.4,3.3,4.6,5.5))]
# quelques touffes d'herbe au bord : l'aire est posée dans le pré depuis mille ans
eclaire(ech,fils); appoint(.5); capteur(sc,4); pxm=PXM*K; camera_jeu(sc,L_,H_,L_*.5,H_*.62,pxm)
d=f'{S}/sortie/foyer'; os.makedirs(d,exist_ok=True); sc.render.filepath=f'{d}/{etat}.png'; bpy.ops.render.render(write_still=True); print('fini',etat)
