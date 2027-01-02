# planches360.py <sortie/vue-360/t> : la marche des quatre troupes de la scène, en neuf vues (de face à de dos), à partir des planches du jeu.
import sys,os,json; import numpy as np; from PIL import Image
J=os.environ.get('JEU','../../jeu')+'/assets/troupes/'; S=sys.argv[1]; R={}
for nom in('champion','villageois','cavalier','lancier'):
    f=json.load(open(f'{J}{nom}.json')); C=f['clips']; L=[C['marche'],C['marche-virage']]; P=[np.array(Image.open(f'{J}{nom}-{g}.webp').convert('RGBA')) for g in('marche','marche-virage')]; n=L[0]['images']; ay=max(c['ancreY'] for c in L); H=ay+max(c['cellH']-c['ancreY'] for c in L)
    vues=[(k%2,k//2) for k in range(9)]; W=sum(L[g]['colonnes'][k]['l'] for g,k in vues); A=np.zeros((H*n,W,4),np.uint8); X=0; cols=[]
    for g,k in vues:
        c=L[g]; q=c['colonnes'][k]; h=c['cellH']; d=ay-c['ancreY']
        for i in range(n): A[i*H+d:i*H+d+h,X:X+q['l']]=P[g][i*h:(i+1)*h,q['x']:q['x']+q['l']]
        cols.append([X,q['l'],q['ancre']]); X+=q['l']
    Image.fromarray(A,'RGBA').save(f'{S}/{nom}-marche.webp',quality=92,alpha_quality=100,method=6); R[nom]=dict(cycle=f['cycle'],images=n,H=H,ay=ay,cols=cols,taille=[W,H*n]); print(nom,W,H*n)
json.dump(R,open(f'{S}/troupes.json','w'))
