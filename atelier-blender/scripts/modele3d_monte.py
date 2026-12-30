# modele3d_monte.py : serre le modèle 3D d'une troupe pour le téléphone.
#   modele3d_monte.py <nom> <dossier de modele3d.py> <dossier d'arrivée> [côté des images 2048]
# Donne : <nom>.json (formes et poils, serrés) et <nom>-couleur.webp, <nom>-relief.webp, <nom>-matiere.webp
import sys,os,json,base64,zlib; import numpy as np; from PIL import Image
def oc(s,t): return np.frombuffer(base64.b64decode(s),t)
def paquet(a):
    """des entiers voisins se ressemblent : on garde leurs écarts, octets de même rang ensemble"""
    n=a.shape[0]; a=a.reshape(n,-1); t=a.dtype.itemsize*8; d=np.diff(a.astype(np.int64),axis=0,prepend=np.zeros((1,a.shape[1]),np.int64)); d=((d+(1<<(t-1)))%(1<<t))-(1<<(t-1)); z=np.where(d>=0,d*2,-d*2-1).astype(f'<u{t//8}'); return z.T.copy().view('u1').reshape(a.shape[1],n,t//8).transpose(0,2,1).tobytes()
if __name__=='__main__':
    nom,de,ou=sys.argv[1:4]; cote=int(sys.argv[4]) if len(sys.argv)>4 else 2048; os.makedirs(ou,exist_ok=True); d=json.load(open(f'{de}/{nom}.json')); blocs=[]; v=oc(d['v'],'<u2').reshape(-1,5); ix=oc(d['i'],'<u4').astype(np.int64)
    # les facettes : le numéro d'un sommet, compté à rebours du plus haut déjà vu (ils sont rangés par ordre d'arrivée)
    haut=np.maximum.accumulate(np.r_[-1,ix])[:-1]+1; r=(haut-ix).astype('<u4'); blocs+=[paquet(v),np.frombuffer(r.tobytes(),'u1').reshape(-1,4)[:,:3].T.tobytes()]
    nb=d['brins']; pas=0
    if nb:
        p=oc(d['bp'],'<u2').reshape(nb,4,3).astype(np.int64); n=oc(d['bn'],'i1').reshape(nb,3); c=oc(d['bc'],'u1').reshape(nb,6); e=oc(d['be'],'u1').reshape(nb,1); q=p[:,0]>>8; o=np.lexsort((q[:,0],q[:,1],q[:,2])); m=np.zeros(nb,np.int64)
        for b in range(8):
            for a in range(3): m|=((q[:,a]>>b)&1)<<(3*b+a)
        g=np.argsort(e[:,0].astype(np.int64)*(1<<25)+m,kind='stable'); p,n,c,e=p[g],(np.round(n[g]/16)*15).astype('i1'),(c[g]&0xF0)|8,e[g];      # (une teinte au seizième, un sens à quelques degrés : sur un poil, l'œil n'en voit rien)
        s=np.diff(p,axis=1); pas=max(1,int(np.ceil(np.percentile(np.abs(s),99.9)/63))); s=np.clip(np.round(s/pas),-127,127).astype('i1')
        # (le dessin prend un brin sur tant pour les ombres : ils sont rangés par voisinage, tout le monde y est)
        blocs+=[paquet(p[:,0].astype('<u2')),s.reshape(nb,9).T.tobytes(),paquet(n.view('u1')),paquet(c),e.T.tobytes()]
    brut=b''.join(blocs); z=zlib.compress(brut,9); json.dump(dict(nom=nom,bas=d['bas'],cote=d['cote'],sommets=len(v),triangles=len(ix)//3,brins=nb,pas=pas,f=base64.b64encode(z).decode()),open(f'{ou}/{nom}.json','w'),separators=(',',':')); po=[os.path.getsize(f'{ou}/{nom}.json')]
    for f,k,ql in(('couleur',1,80),('relief',1,80),('matiere',2,76)):
        im=Image.open(f'{de}/{nom}-{f}.png').convert('RGB'); c=min(cote//k,im.width); im=im.resize((c,c),Image.LANCZOS) if im.width!=c else im; im.save(f'{ou}/{nom}-{f}.webp',quality=ql,method=6); po.append(os.path.getsize(f'{ou}/{nom}-{f}.webp'))
    print(nom,[x//1024 for x in po],'Ko, en tout',sum(po)//1024,'Ko (blocs',[len(zlib.compress(b,9))//1024 for b in blocs],')')
