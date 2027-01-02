# formes.py : les formes brutes, une par image (TripoSG) ; les noms viennent de /content/liste.txt, qu'on peut allonger pendant le calcul
import sys,os,time,glob,shutil,torch,numpy as np
sys.path.insert(0,'/content/triposg')
from PIL import Image
import triposg.schedulers.scheduling_rectified_flow,triposg.models.transformers.triposg_transformer,triposg.models.autoencoders.autoencoder_kl_triposg
from triposg.pipelines.pipeline_triposg import TripoSGPipeline
import pymeshlab
D,G='/content/formes','/content/garde'; LISTE,FIN=os.environ.get('LISTE','/content/liste.txt'),os.environ.get('FIN')      # FIN=1 : s'arrête quand la liste est finie
[os.makedirs(d,exist_ok=True) for d in(D,G)]; rates=set()
CARTE=torch.cuda.is_available()      # sans carte : environ deux heures par forme, le même tirage que sur une T4, un peu moins de pas, et la grille commence plus grosse
pipe=TripoSGPipeline.from_pretrained('/content/poids/TripoSG').to(*(('cuda',torch.float16) if CARTE else ('cpu',torch.float32)))
if CARTE: sorte=lambda g:dict(generator=torch.Generator(device='cuda').manual_seed(g),num_inference_steps=50)
else: import alea_carte; sorte=lambda g:dict(latents=torch.from_numpy(alea_carte.tirage(g,2048*64)).view(1,2048,64),num_inference_steps=int(os.environ.get('PAS','36')),dense_octree_depth=int(os.environ.get('GRILLE','7')),hierarchical_octree_depth=int(os.environ.get('FIN_GRILLE','9')))
def suivantes():
    while True:
        r=[x for x in open(LISTE).read().split() if not os.path.exists(f'{D}/{x}.npz') and x not in rates]
        if not r and FIN: return
        if not r: time.sleep(5); continue
        yield r[0]
def range_(nom,V,F):
    """en place, et un double numéroté pour le rapatriement (écrit sous un autre nom, puis renommé : jamais à moitié)"""
    np.savez_compressed(f'{D}/x{os.getpid()}.tmp.npz',V=V,F=F); os.rename(f'{D}/x{os.getpid()}.tmp.npz',f'{D}/{nom}.npz')
    if FIN: return
    n=len(glob.glob(f'{G}/*.npz'))+1; np.savez_compressed(f'{G}/x.tmp',V=V,F=F,nom=nom); os.rename(f'{G}/x.tmp.npz',f'{G}/{n:02d}.npz')
for x in suivantes():
    n,v,g=x.split('-'); t=time.time();
    try:
        im=Image.open(f'/content/images/{n}-{v}.webp').convert('RGB'); s=pipe(image=im,guidance_scale=7.0,**sorte(41+int(g))).samples[0]
        V=np.asarray(s[0],np.float32); F=np.ascontiguousarray(s[1]).astype(np.int32); brut=len(F); ms=pymeshlab.MeshSet(); ms.add_mesh(pymeshlab.Mesh(V,F)); ms.meshing_merge_close_vertices(); ms.meshing_decimation_quadric_edge_collapse(targetfacenum=500000); m=ms.current_mesh(); range_(x,m.vertex_matrix().astype(np.float32),m.face_matrix().astype(np.int32)); print('FORME',x,brut,round(time.time()-t),'s',time.strftime('%T'),flush=True)
    except Exception as e: rates.add(x); print('ECHEC',x,repr(e)[:300],flush=True); torch.cuda.empty_cache()
