# regarde360.py <nom> <sortie.png> [geste,geste…] : relit les fichiers d'une troupe comme le ferait le jeu (js/modele360.js) et la dessine en mouvement.
#   DOSSIER ; AZ=20,110,200,290 (les côtés) EL=35 (hauteur du regard) PXM=110 (pixels par mètre) IMAGES=4 (par geste) COTE=230x260 ; BASE=1 : la pose de base ; CAMP=200,40,30 : reteint l'étoffe
import sys,os,json,zlib; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import numpy as np; from PIL import Image; from dessin360 import *
def lit(nom,D):
    r=json.load(open(f'{D}/modeles.json'))[nom]; o=np.frombuffer(zlib.decompress(open(f'{D}/{nom}.bin','rb').read()),np.uint8).astype(np.int64); n,m,os_=r['n'],r['i'],r['os']; lo_=r.get('loin',0); assert len(o)==21*n+3*m+3*lo_; C=[]
    for c in range(5): e=o[2*c*n:2*c*n+n]|(o[2*c*n+n:2*c*n+2*n]<<8); C.append(np.cumsum(np.where(e&1,-((e+1)>>1),e>>1)))
    lo,hi=np.array(r['min']),np.array(r['max']); P=np.stack(C[:3],1)/8191*(hi-lo)+lo; uv=np.stack(C[3:],1)/4095; d=10*n; e=o[d:d+m]|(o[d+m:d+2*m]<<8)|(o[d+2*m:d+3*m]<<16); T=np.empty(m,np.int64); h=0
    for i,x in enumerate(e.tolist()):
        T[i]=h-x
        if x==0: h+=1
    s=o[d+3*m:d+3*m+11*n].reshape(11,n); at=s[:4].T; pa=s[4:8].T/255; no=np.where(s[8:]>127,s[8:]-256,s[8:]).T/127
    if lo_ and os.environ.get('LOIN'): q=o[-3*lo_:]; z=q[:lo_]|(q[lo_:2*lo_]<<8)|(q[2*lo_:]<<16); T=np.cumsum(np.where(z&1,-((z+1)>>1),z>>1))      # (LOIN=1 : la version du lointain, ajoutée par vue-360/allege.mjs)
    g=np.frombuffer(zlib.decompress(open(f'{D}/{nom}-gestes.bin','rb').read()),np.uint8).astype(np.int64); N=len(g)//2; e=g[:N]|(g[N:]<<8); e=np.where(e&1,-((e+1)>>1),e>>1).reshape(-1,os_*12); Z=((np.cumsum(e,0)+32768)%65536-32768)/32767; Z=Z.reshape(-1,os_,3,4).copy(); Z[...,3]*=r['portee']; return dict(r=r,P=P,uv=uv,T=T.reshape(-1,3),at=at,pa=pa,no=no,G=Z,image=np.asarray(Image.open(f'{D}/{r["image"]}.webp').convert('RGBA')))
def pose(m,geste,image):
    """les sommets à l'image (à virgule) d'un geste : les os glissent de l'une à l'autre, comme sur le téléphone"""
    d,n,_,bo,_=m['r']['gestes'][geste]; i=int(np.floor(image)); q=image-i; k=(lambda x:x%n) if bo else (lambda x:min(max(x,0),n-1)); B=m['G'][d+k(i)]*(1-q)+m['G'][d+k(i+1)]*q; b=B[m['at']]; w=m['pa'][...,None]
    return ((np.einsum('nkij,nj->nki',b[...,:3],m['P'])+b[...,3])*w).sum(1),(np.einsum('nkij,nj->nki',b[...,:3],m['no'])*w).sum(1)
if __name__=='__main__':
    nom,out=sys.argv[1:3]; D=os.environ.get('DOSSIER') or f'{os.path.dirname(os.path.dirname(os.path.abspath(__file__)))}/../jeu/assets/vue360'; m=lit(nom,D); AZ=[float(x) for x in os.environ.get('AZ','20,110,200,290').split(',')]; EL=float(os.environ.get('EL','35')); PX=float(os.environ.get('PXM','110')); K=int(os.environ.get('IMAGES','4')); L,H=map(int,os.environ.get('COTE','230x260').split('x')); camp=tuple(map(float,os.environ['CAMP'].split(','))) if 'CAMP' in os.environ else None; I=[];N=[]
    if os.environ.get('BASE'): suites=[('base',[None])]; K=1
    else: G=sys.argv[3].split(',') if len(sys.argv)>3 else list(m['r']['gestes']); suites=[(g,[i*m['r']['gestes'][g][1]/K if m['r']['gestes'][g][3] else i*(m['r']['gestes'][g][1]-1)/(K-1) for i in range(K)]) for g in G]
    for g,l in suites:
        for az in AZ:
            for i in l: P,no=(m['P'],m['no']) if i is None else pose(m,g,i); I.append(vue(P,no,m['T'],az,EL,L,H,PX,float(os.environ.get('PIED','.84')),m['uv'],m['image'],camp=camp)); N.append(f'{g} {az:.0f}°' if i in(None,l[0]) else '')
    planche(I,K*len(AZ),N).save(out); print(nom,{k:v for k,v in m['r'].items() if k!='gestes'},'triangles',len(m['T']))
