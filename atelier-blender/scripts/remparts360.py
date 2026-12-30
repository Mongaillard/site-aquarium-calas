# remparts360.py : les pièces d'un rempart (remparts.py, les mêmes pour tout peuple de PEUPLES) pour la vue à 360°. Appelé par maquette.py :
#   python3 maquette.py remparts 2048 32 2        python3 maquette.py solariens/remparts 2048 32 2
# Toutes les pièces sont posées sur un damier, cuites ensemble, sur une seule image ; convertit.py en fait un seul fichier où chacune a sa plage de
# facettes. Une case de mur est faite de deux BRAS, du milieu au bord : un pan entier est cuit d'un bloc puis coupé en son milieu.
import json; from remparts import *; import remparts as R_
for q_ in(R_,*(sys.modules[q['porte'].__module__] for q in PEUPLES.values())): q_.VUE=1.0
MAILLE=12.0; COLS=8                       # ici le sol n'est pas écrasé : une case est carrée
LONG={'eo':T,'ns':T,'d1':T*math.sqrt(2),'d2':T*math.sqrt(2)}; ANGLE={'eo':0.0,'ns':-pi/2,'d1':-pi/4,'d2':pi/4}
BRAS={'eo':(2,6),'ns':(4,0),'d1':(3,7),'d2':(1,5)}    # la direction (DIRS du jeu : 0 nord, puis dans le sens de la montre) du bras où va l'axe, et de l'autre
VARIE={0:(0,1,3),1:(0,),2:(0,),3:(1,)}                # les pans retenus, par état
CASES=[]; GONDS={}; TEMOINS=[]                        # (nom, x, y, axe de coupe ou None, demi-longueur du pan ou 0)
def ou(): k=len(CASES); return ((k%COLS)-(COLS-1)/2)*MAILLE,(3.0-k//COLS)*MAILLE
def case(nom,O,coupe=None,pan=0): x,y=ou(); CASES.append((nom,x,y,coupe,pan)); return ici(O,(x,y,0))
def porte_nue(p,l,e):
    """le portail sans ses battants, et comment ils y pendent"""
    G=p['porte'].__globals__; vus=[]; vrai=G['battant']; G['battant']=lambda *a:(vus.append(a),[])[1]     # (là où ce peuple est écrit : remparts.py ou un fichier à lui)
    try: return p['porte'](l,0,e),vus
    finally: G['battant']=vrai
def piquets(): h=.62; r=.72; c=[(-r,-r),(r,-r),(r,r),(-r,r)]; return [tube('pq',[(x,y,0),(x*1.02,y*1.02,h)],.055,X.poutre,res=2) for x,y in c]+[tube('fic',[(x,y,h*.80) for x,y in c+c[:1]],.016,X.creme if hasattr(X,'creme') else X.blanc,res=2)]
def etale(nom,sc):
    d=nom[:-len('remparts')]; p=next(q for q in PEUPLES.values() if q['dossier']==d); p['matieres'](); soleil_de_face(sc); O=[]
    for o in ORI:
        l,a=LONG[o],ANGLE[o]
        for e in range(4):
            for i,v in enumerate(VARIE[e]): graine(500+v*31+e*7+len(o)*100); O+=case(f'{e}{i}-{o}',ici(p['module'](l,v,e),(0,0,0),a),a,l/2)
        for e in(0,2,3):
            graine(800+e); Q,vus=porte_nue(p,2*l,e); a_=a+(pi if o=='ns' else 0); O+=case(f'porte{e}-{o}',ici(Q,(0,0,0),a_))
            if e: continue
            x,y=ou(); Z=[]; R=M.Rotation(a_,4,'Z'); battant=p['porte'].__globals__['battant']   # (chaque peuple peut accrocher ses battants à sa façon)
            for f,b,h,s,_,E_ in vus:
                t=lambda k:R@battant(lambda l_,h_:[objet('temoin',[(0,0,0),(1,0,0),(0,1,0)],[(0,1,2)],X.mur,False)],b,h,s,k,E_)[0].matrix_basis; m0,m1=t(0),t(1); q=(m1@m0.inverted()).to_euler().z; GONDS[f'vantail-{o}-{"g" if s<0 else "d"}']=[round(k,4) for k in(m0.translation.x,-m0.translation.y,m1.translation.x-m0.translation.x,-(m1.translation.y-m0.translation.y),q)]; Z+=battant(f,b,h,s,0,E_)
            TEMOINS.append((p,l,a_,x,y)); O+=case(f'vantail-{o}',ici(Z,(0,0,0),a_),a_)
    for n,k in(('joint','joint'),('tourelle','tourelle'),('tourPorte','tour_porte')):
        for e in range(4): graine(700+e*3+len(k)); O+=case(f'{n}{e}',p[k](e))
    graine(640); O+=case('tour',p['tour']()); O+=case('piquets',piquets()); print(len(CASES),'cases'); return O
def contexte():
    """autour des battants, l'ombre de leur passage : le portail lui-même, qu'on ne cuit pas une seconde fois"""
    for p,l,a,x,y in TEMOINS: graine(800); ici(porte_nue(p,2*l,0)[0],(x,y,0),a)
def case_de(c): i=np.clip(np.round(c[:,0]/MAILLE+(COLS-1)/2),0,COLS-1).astype(int); j=np.round(3.0-c[:,1]/MAILLE).astype(int); return np.clip(j*COLS+i,0,len(CASES)-1)
def coupe(B):
    """coupe chaque pan en son milieu, et ôte ses deux tranches : le voisin les touche"""
    me=B.data; me.transform(B.matrix_world); B.matrix_world=M.Identity(4); bm=__import__('bmesh').new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); par={}
    for f in bm.faces: c=f.calc_center_median(); par.setdefault(int(case_de(np.array([[c.x,c.y]]))[0]),[]).append(f)
    mort=[]
    for k,F in par.items():   # le toit d'un portail en biais entre dans ses deux tours : ce qui passerait au milieu de leur terrasse s'en va
        nom,x,y,a,pan=CASES[k]
        if nom.startswith('porte0-'): l,q=LONG[nom[7:]],ANGLE[nom[7:]]; d=lambda p,s:max(abs(p.x-x-s*l*cos(q)),abs(p.y-y-s*l*sin(q))); mort+=[f for f in F for c in(f.calc_center_median(),) if any((k_:=max(d(w.co,s) for w in f.verts))<.98 or (k_<1.2 and c.z>4.4 and d(c,s)<1.02) for s in(-1,1))]
    for k,F in par.items():
        nom,x,y,a,pan=CASES[k]
        if not pan: continue
        if nom.startswith('00-'): continue   # (gardées une fois, à part : « bout-… », pour un mur dont le voisin n'est pas encore monté)
        u=V((cos(a),sin(a),0)); o=V((x,y,0)); mort+=[f for f in F if abs(f.normal.dot(u))>.99 and abs(abs((f.calc_center_median()-o).dot(u))-pan)<.012]
    __import__('bmesh').ops.delete(bm,geom=mort,context='FACES'); mort=set(mort)
    for k,F in par.items():
        nom,x,y,a,pan=CASES[k]
        if not pan: continue
        F=[f for f in F if f not in mort]; G=set(F); G.update(e for f in F for e in f.edges); G.update(w for f in F for w in f.verts); __import__('bmesh').ops.bisect_plane(bm,geom=list(G),dist=1e-4,plane_co=(x,y,0),plane_no=(cos(a),sin(a),0))
    bm.to_mesh(me); bm.free(); me.update()
def reperes(v,tri):
    """de chaque facette, sa pièce ; de chaque pièce, le milieu de sa case de jeu"""
    c=v[tri].mean(1); no=np.cross(v[tri[:,1]]-v[tri[:,0]],v[tri[:,2]]-v[tri[:,0]]); no/=np.maximum(np.linalg.norm(no,axis=1,keepdims=True),1e-12); k=case_de(c); noms=[]; P=np.zeros(len(tri),np.int32); O=[]
    for i,(nom,x,y,a,pan) in enumerate(CASES):
        ici_=k==i; s=(c[:,0]-x)*cos(a or 0)+(c[:,1]-y)*sin(a or 0)
        if pan:
            e,o=nom.split('-'); parts=[(f'bras{e}-{BRAS[o][0]}',ici_&(s>=0)),(f'bras{e}-{BRAS[o][1]}',ici_&(s<0))]
            if e=='00': q=(np.abs(no[:,0]*cos(a)+no[:,1]*sin(a))>.99)&(np.abs(np.abs(s)-pan)<.012); parts+=[(f'bout-{BRAS[o][0]}',ici_&q&(s>=0)),(f'bout-{BRAS[o][1]}',ici_&q&(s<0))]   # (les derniers nommés l'emportent)
        elif nom.startswith('vantail'): parts=((nom+'-g',ici_&(s<0)),(nom+'-d',ici_&(s>=0)))
        else: parts=((nom,ici_),)
        for n,m in parts: P[m]=len(noms); noms.append(n); O.append((x,y))
    return dict(piece=P,noms=np.array(noms),origines=np.array(O),gonds=np.array(json.dumps(GONDS)))
