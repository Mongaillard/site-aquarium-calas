# accessoires3d.py <clé>[,<clé>…]|tout [px] : les douze coffres (quatre rangs, trois états) et le gantelet qui montre où toucher dans le guide.
# Même atelier que icones3d.py (matières, lumière). Un coffre garde la même place dans ses trois images : seul le couvercle bouge.
# Sorties : sortie/accessoires/<clé>.png ; puis « accessoires3d.py jeu » les range dans jeu/assets/coffres et jeu/assets/guide.
import icones3d as I; from icones3d import *; from objets3d import cristal_,souple,orichalque
RACINE=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SORTIE=os.path.join(RACINE,'sortie','accessoires'); JEU=os.path.join(RACINE,'..','jeu','assets')
RANGS=('bois','argent','or','legendaire'); ETATS=('ferme','entrouvert','ouvert'); CADRE=1.16
def laque(nom,c): return cuir_(nom,c,.24,.18,.12)
def _coffre(X,rang,etat):
    ais,metal,gemme,riche={'bois':(X.bois,X.fer,None,False),'argent':(laque('azur',(.012,.075,.26)),X.argent,X.saphir,False),'or':(laque('cramoisi',(.21,.010,.014)),X.or_,X.rubis,True),'legendaire':(orichalque(),X.or_,X.emeraude,True)}[rang]
    O=coffre(X,{'ferme':0,'entrouvert':17,'ouvert':102}[etat],ais,metal,gemme,riche); q=random.Random(11+RANGS.index(rang)); feu=lueur_('feu',(1.,.55,.10),2.2 if etat=='entrouvert' else 1.0)
    if rang!='bois':   # des coins et une moulure plus riches ; le plus beau porte des cristaux à ses angles
        O+=[boule_('coin',(s*.302,-.196,z),.026,metal,(1,1,1),3) for s in(-1,1) for z in(.018,.178)]+[tube('mou',[(x,-.204,.100+.014*math.sin(x*36)) for x in np.linspace(-.27,.27,60)],.0065,metal,res=2)]
    if rang=='legendaire': O+=[met(cristal_(X,.10,.026,X.emeraude),(s*.302,-.18,.205),(14,s*10,0)) for s in(-1,1)] if etat!='ferme' else [met(cristal_(X,.085,.024,X.emeraude),(s*.325,-.02,.30),(0,s*26,0)) for s in(-1,1)]
    if etat!='ferme':
        plein=.178 if etat=='ouvert' else .150; O.append(boite('or',-.28,.28,-.155,.155,.05,plein-.02,feu,0))
        for _ in range(150 if etat=='ouvert' else 70):
            x,y=q.uniform(-.265,.265),q.uniform(-.145,.145); z=plein+(.075 if etat=='ouvert' else .02)*max(0,1-(x/.30)**2-(y/.19)**2)*q.uniform(.35,1.05); O.append(monnaie(X,(x,y,z),(q.uniform(-38,38),q.uniform(-38,38),q.uniform(0,360)),q.uniform(.034,.043),.009))
        if etat=='ouvert':
            n={'bois':2,'argent':4,'or':5,'legendaire':6}[rang]; g=[X.saphir,X.saphir] if rang!='legendaire' else [X.emeraude,X.saphir]
            for k in range(n): x=(k-(n-1)/2)*.40/max(1,n-1); O.append(met(cristal_(X,q.uniform(.13,.19),.034,g[k%2]),(x,q.uniform(-.09,.04),plein+.02),(q.uniform(-6,26),q.uniform(-26,26)+x*60,q.uniform(0,60))))
    if etat=='ouvert':   # une lampe au-dessus de l'or, pour qu'il brille
        l=bpy.data.lights.new('or','POINT'); l.energy=11; l.color=(1,.80,.46); l.shadow_soft_size=.12; o=bpy.data.objects.new('lampe',l); bpy.context.collection.objects.link(o); o.location=(.02,-.10,.20)
    O=[p for o in O for p in(o if isinstance(o,list) else [o])]; return met(O,(0,0,-.40),(0,0,0),(1.0,1.14,1.24))
def _vers(o,p,d): m=V(d).normalized().to_track_quat('Z','Y').to_matrix().to_4x4(); o.matrix_world=M.Translation(V(p))@m@o.matrix_world; return o
def _doigt(X,P,r0,r1,plaques,bout=True):
    """un doigt d'armure : du cuir dessous, des plaques qui se recouvrent, une articulation de bronze à chaque pli"""
    P=np.array(P,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; L_=d[-1]; en=lambda s:np.array([np.interp(s,d,P[:,i]) for i in range(3)]); O=[tube('cuir',[tuple(p) for p in P],lambda u:(r0+(r1-r0)*u)*.86,X.cuirn,res=4)]
    for i in range(plaques):
        a,b=L_*i/plaques,L_*(i+1.22)/plaques; b=min(b,L_); r=r0+(r1-r0)*i/plaques; l=b-a; p,q=en(a),en(b)
        O.append(_vers(revolution('pl',[(r*.93,-.004),(r*1.07,.004),(r*1.06,l*.35),(r*.97,l*.80),(r*.90,l),(r*.84,l-.004)],X.acier,28),p,q-p))
        if i%2==0: O.append(_vers(revolution('jo',[(r*1.00,-.007),(r*1.13,.000),(r*1.00,.007)],X.or_,28),p,q-p))
    if bout: p,q=en(L_*.96),en(L_); O.append(_vers(revolution('bout',[(r1*.95,-.012),(r1*1.0,.0),(r1*.86,r1*.60),(r1*.45,r1*1.02),(.001,r1*1.16)],X.acier,28),p,q-p))
    return O
def gantelet(X):
    """la main droite, vue de dos, l'index tendu vers la gauche, les autres doigts repliés"""
    O=_doigt(X,souple([(.045,-.030,.062),(-.09,-.040,.072),(-.21,-.034,.064),(-.315,-.018,.048)],14),.053,.041,6)
    for i,(z,l) in enumerate(((.000,.100),(-.058,.090),(-.108,.072))): O+=_doigt(X,souple([(.045,-.030,z),(.045-l,-.048,z-.006),(.030-l,.030,z-.012),(.075-l*.6,.075,z-.016)],14),.047-.003*i,.036-.002*i,6)
    O+=_doigt(X,souple([(.175,.020,.085),(.085,.045,.128),(-.030,.050,.122)],12),.048,.037,5)
    # le dos de la main : trois lames qui glissent l'une sous l'autre, les jointures cloutées, l'écusson de bronze
    for k in range(4): x=.052+.052*k; O.append(met(boule_('dos',(0,0,0),.105,X.acier,(.46,.62-.03*k,1.10-.07*k),4),(x,-.004,-.020+.004*k)))
    O+=[boule_('jointure',(.036,-.066,z),.026,X.or_,(1,.6,1),3) for z in(.062,.000,-.058,-.106)]
    O+=[met(taille('ecu',[(-.050,.034),(0,.046),(.050,.034),(.044,-.012),(0,-.052),(-.044,-.012)],.02,.008,X.or_),(.130,-.082,-.012),(0,-90,0)),boule_('g',(.130,-.098,-.012),.020,X.saphir,(1,.6,1),3)]
    # le poignet et la manchette évasée, sa bordure d'or, puis la manche au bleu du camp
    man=[(.092,.205),(.096,.232),(.104,.268),(.132,.330),(.160,.392),(.167,.402),(.156,.404),(.124,.335),(.088,.268)]
    O+=[met(revolution('manchette',man,X.acier,56),r=(0,90,0),p=(0,0,-.012))]+[met(revolution('fil',[(r-.002,x-.012),(r+.010,x),(r-.002,x+.012)],X.or_,56),r=(0,90,0),p=(0,0,-.012)) for x,r in((.212,.096),(.274,.108),(.396,.165))]
    O+=[boule_('riv',(.334,-.134*cos(a),-.012+.134*math.sin(a)),.012,X.or_,n=2) for a in np.linspace(-1.1,1.1,5)]
    O+=[met(revolution('manche',[(.130,.36),(.136,.42),(.143,.455),(.135,.475),(.141,.505),(.001,.51)],etoffe('manche',(.020,.13,.56),1.),56),r=(0,90,0),p=(0,0,-.012))]; return O
for r in RANGS:
    for e in ETATS: ICI[f'coffre-{r}-{e}']=((lambda r,e:lambda X:_coffre(X,r,e))(r,e),f'coffre-{r}-{e}',dict(az=31,el=22,fixe=CADRE,expo=.72))
ICI['gantelet']=(gantelet,'gantelet',dict(az=0,el=0,expo=.72))
def jeu():
    from PIL import Image,ImageFilter,ImageChops
    for r in RANGS:
        for e in ETATS:
            im=Image.open(f'{SORTIE}/coffre-{r}-{e}.png').convert('RGBA').resize((360,360),Image.LANCZOS); t=Image.new('RGBA',(300,330)); t.paste(im,(-30,-26))
            if e!='ferme':   # l'or éclaire l'air au-dessus de lui
                import numpy as np; yy,xx=np.mgrid[0:330,0:300]; cx,cy,a,b=(150,168,120,70) if e=='entrouvert' else(150,150,130,105); h=np.exp(-(((xx-cx)/a)**2+((yy-cy)/b)**2)*2.2)*(.42 if e=='entrouvert' else .60); f=np.zeros((330,300,4)); f[...,:3]=(255,196,92); f[...,3]=h*255; f=Image.fromarray(f.astype('u1')); f.alpha_composite(t); t=f
            t.save(f'{JEU}/coffres/coffre-{r}-{e}.webp',quality=86,method=6)
    im=Image.open(f'{SORTIE}/gantelet.png').convert('RGBA'); im=im.crop(im.getchannel('A').getbbox()); im=im.resize((372,round(im.height*372/im.width)),Image.LANCZOS); im.save(f'{JEU}/guide/doigt.webp',quality=88,method=6); print('gantelet',im.size)
if __name__=='__main__':
    import traceback; os.makedirs(SORTIE,exist_ok=True); q=sys.argv[1]; px=int(sys.argv[2]) if len(sys.argv)>2 else 720
    if q=='jeu': jeu()
    else:
        for n in([k for k in ICI if k.startswith('coffre-') or k=='gantelet'] if q=='tout' else q.split(',')):
            try: rend(n,40,px,SORTIE); print('fait',n,flush=True)
            except Exception: print('RATÉ',n,traceback.format_exc()[-600:],flush=True)
