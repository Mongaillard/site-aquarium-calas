# bouts.py <nom ...> : où est le bout de l'arme (cristal du bâton, poche de la fronde, corde de l'arc) à chaque image de l'attaque — le jeu y allume la magie.
# Écrit une ligne par troupe : nom, lâcher, puis [droite, avant, haut] en centimètres, image par image ; le personnage regarde vers -Y.
import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); os.environ['COUTURE']='0'
from troupe import *
for nom in sys.argv[1:]:
    X,A,C,O,T_=monte(nom); g,F=geste(C,T_,'attaque'); e=T_.get('echelle',1); L=[]
    for p,D,ph in F:
        tient(O,C,p,D,ph); vus=[o for n,o in O.items() if n in p.get('montre',())]; bpy.context.view_layer.update(); m=None
        for o in vus:
            q=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',q); q=q.reshape(-1,3); M_=np.array(o.matrix_basis); q=q@M_[:3,:3].T+M_[:3,3]
            mats=[s.name.split('.')[0] if s else '' for s in o.data.materials]; lum=[i for i,n in enumerate(mats) if n.startswith(('cristal','feu','pierre_','orbe','ame'))]
            if lum: ix=np.unique([v for f in o.data.polygons if f.material_index in lum for v in f.vertices]); c=q[ix].mean(0)
            else: c=q[np.argsort(-q[:,2])[:20]].mean(0) if 'arc' not in o.name else q.mean(0)
            if m is None or lum: m=(c,bool(lum))
        c=m[0]*e*100 if m else np.zeros(3); L.append([round(float(-c[0])),round(float(-c[1])),round(float(c[2]))])
    print('BOUT',json.dumps({nom:dict(n=g['n'],duree=g['duree'],lacher=g.get('lacher'),pts=L)}),flush=True)
