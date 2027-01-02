# calcul.py : ce que fait la machine de Kaggle, d'un bout à l'autre et toute seule (envoyé par lance.py, qui remplit les mots entre @)
#   mode « formes » : les formes brutes sur les deux cartes graphiques ; mode « atelier » : des formes déjà faites (rangées par un calcul d'avant), puis Blender.  Dans les deux, recalage, peinture et loupe.
#   tout ce qui reste dans /kaggle/working revient ici
import subprocess,os,time,glob,shutil
MODE,CLE,LISTE,NOMS,B='@MODE@','@CLE@','@LISTE@'.split(),'@NOMS@'.split(),'claude/adoring-mccarthy-5d17i2'
os.environ.update(x.split('=') for x in '@REGLAGES@'.split())      # PAS, GRILLE, FIN_GRILLE : voir formes.py
W='/kaggle/working'; T0=time.time(); [os.makedirs(d,exist_ok=True) for d in('/content/images','/content/formes','/content/modeles',W+'/formes',W+'/modeles')]
def dit(*a): t=' '.join(str(x) for x in a); print(f'[{time.time()-T0:5.0f} s]',t,flush=True); open(W+'/journal.txt','a').write(f'[{time.time()-T0:5.0f} s] {t}\n')
def fait(c,**e):
    r=subprocess.run(c,shell=True,capture_output=True,text=True,env={**os.environ,**e}); dit('$',c[:90],'->',r.returncode,(r.stdout+r.stderr)[-700:].strip()); return r.returncode
fait('nvidia-smi -L; nproc; free -g | head -2; python3 -V')
fait(f'git clone -q --depth 1 --filter=blob:none --no-checkout -b {B} https://github.com/Mongaillard/site-aquarium-calas /content/depot && cd /content/depot && git sparse-checkout set atelier-blender jeu/assets/modeles jeu/js jeu/outils && git checkout -q')
open('/content/cle','w').write(CLE)
fait('curl -sL https://raw.githubusercontent.com/Mongaillard/site-aquarium-calas/04419ca/atelier-blender/colab/envoi.bin | openssl enc -d -aes-256-cbc -pbkdf2 -pass file:/content/cle | tar -x -C /content/images')
S='/content/depot/atelier-blender/scripts'; fait(f'cd {S} && python3 creature_tete.py croco crapaud hibou morse epouvantail kappa chauve; ls /content/images | wc -l')
if MODE=='formes':
    fait('git clone -q --depth 1 https://github.com/VAST-AI-Research/TripoSG /content/triposg'); fait('pip install -q diffusers transformers einops trimesh omegaconf jaxtyping typeguard peft pymeshlab scikit-image huggingface_hub accelerate 2>&1 | tail -n 3')
    fait("""python3 -c "from huggingface_hub import snapshot_download; snapshot_download('VAST-AI/TripoSG',local_dir='/content/poids/TripoSG')" 2>&1 | tail -n 2""")
    import torch; n=max(1,torch.cuda.device_count()); J=[]
    if not torch.cuda.is_available(): fait('''sed -i "s/device='cuda', dtype=torch.float16/device=edge_coords.device, dtype=torch.float32/; s/torch.float16/torch.float32/g; s/band_threshold = 1.0/band_threshold = .999/; s/if grid_size < 512:/if grid_size < 256:/" /content/triposg/triposg/inference_utils.py; grep -c float16 /content/triposg/triposg/inference_utils.py''')      # sans carte
    for g in range(n):      # une moitié de la liste par carte
        open(f'/content/liste{g}.txt','w').write(' '.join(LISTE[g::n])); J.append(subprocess.Popen(f'python3 -u {S}/../colab/creatures/formes.py 2>&1 | tee /content/formes{g}.log | stdbuf -oL tr "\\r" "\\n" | grep --line-buffered "FORME\\|ECHEC\\|Error\\|query num\\|[05]/[0-9]* \\["',shell=True,env={**os.environ,'CUDA_VISIBLE_DEVICES':str(g),'LISTE':f'/content/liste{g}.txt','FIN':'1'}))
    [j.wait() for j in J]
    for g in range(n): dit(f'carte {g} :',' | '.join(l.strip() for l in open(f'/content/formes{g}.log') if l.startswith(('FORME','ECHEC'))) or open(f'/content/formes{g}.log').read()[-1500:])
    for f in glob.glob('/content/formes/*.npz'): shutil.copy(f,W+'/formes/')
else:
    for f in glob.glob('/kaggle/input/**/formes/*.npz',recursive=True): shutil.copy(f,'/content/formes/')
    dit('formes reprises :',len(os.listdir('/content/formes')))
P=[(x,subprocess.Popen(f'cd {S} && python3 -u creature_forme.py {x} && python3 -u creature_loupe.py {x} {W}/loupe-{x}.jpg',shell=True,stdout=open(f'/content/peint-{x}.log','w'),stderr=subprocess.STDOUT)) for x in NOMS]
for x,p in P: p.wait(); dit('PEINT',x,p.returncode,open(f'/content/peint-{x}.log').read()[-500:].strip())
for f in glob.glob('/content/modeles/**/*',recursive=True):
    if os.path.isfile(f): q=f.replace('/content/modeles',W+'/modeles'); os.makedirs(os.path.dirname(q),exist_ok=True); shutil.copy(f,q)
if MODE=='atelier':      # les travaux de calcule.py (troupe:, portrait:…), un par carte graphique
    import torch; n=max(1,torch.cuda.device_count()); r=subprocess.run(['python3','-u','/content/depot/atelier-blender/colab/calcule.py',W+'/atelier',*LISTE],env={**os.environ,'CREATURES':'/content/modeles','CARTES':str(n),'FILS':str(n),'COEURS':'2'}); dit('ATELIER',r.returncode)
dit('FINI')
