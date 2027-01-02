# modele.py : relit un modèle de la vue à 360° (jeu/assets/vue360/<nom>.bin) — ses triangles, en mètres (x : l'est, y : le haut, z : le sud). JEU=<dossier> : une copie du jeu.
import json,os,zlib,numpy as np
J=os.environ.get('JEU','').rstrip('/') or os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),'jeu'); V=J+'/assets/vue360/'; R=json.load(open(V+'modeles.json'))
BATI=13   # un bâtiment : treize pixels monde par mètre
def lit(nom):
    r=R[nom]; b=np.frombuffer(zlib.decompress(open(f'{V}{nom}.bin','rb').read()),np.uint8); n,i=r['n'],r['i']; e=np.zeros((n,5),np.int64)
    for c in range(5): e[:,c]=b[2*c*n:2*c*n+n].astype(np.int64)+(b[2*c*n+n:2*c*n+2*n].astype(np.int64)<<8)
    k=np.cumsum(np.where(e&1,-(e+1)//2,e//2),axis=0)%65536; t=b[10*n:].astype(np.int64); d=t[:i]+(t[i:2*i]<<8)+(t[2*i:3*i]<<16)
    x=np.empty(i,np.int64); haut=0
    for q,v in enumerate(d.tolist()): x[q]=haut-v; haut=max(haut,x[q]+1)
    lo,hi=np.array(r['min']),np.array(r['max']); return (k[:,:3]/8191*(hi-lo)+lo)[x].reshape(-1,3,3)
