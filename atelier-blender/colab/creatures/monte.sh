#!/bin/bash
# monte.sh : remonte la machine des creatures (voir LISEZMOI.md) ; /content/cle contient la cle du paquet d'images
cd /content; B=claude/adoring-mccarthy-5d17i2; D=https://github.com/Mongaillard/site-aquarium-calas
[ -d depot ] || { git clone -q --depth 1 --filter=blob:none --no-checkout -b $B $D depot; (cd depot && git sparse-checkout set atelier-blender jeu/assets/modeles jeu/js jeu/outils && git checkout -q); }
cp depot/atelier-blender/colab/creatures/*.{sh,py} /content/; mkdir -p images formes modeles garde sortie travaux faits
[ -e images/morse-face.webp ] || curl -sL https://raw.githubusercontent.com/Mongaillard/site-aquarium-calas/04419ca/atelier-blender/colab/envoi.bin | openssl enc -d -aes-256-cbc -pbkdf2 -pass file:/content/cle | tar -x -C images
(cd depot/atelier-blender/scripts && python3 creature_tete.py croco crapaud hibou morse epouvantail kappa chauve); echo "IMAGES $(ls images | wc -l)"
setsid nohup bash /content/file.sh > /dev/null 2>&1 &
(cd depot && FILS=1 setsid nohup python3 -u atelier-blender/colab/calcule.py /content/sortie portrait:triton > /content/atelier.log 2>&1; echo ATELIER_FINI >> /content/atelier.log) &
[ -d triposg ] || git clone -q --depth 1 https://github.com/VAST-AI-Research/TripoSG triposg
pip install -q diffusers transformers einops trimesh omegaconf jaxtyping typeguard peft pymeshlab scikit-image huggingface_hub accelerate 2>&1 | tail -n 2
python3 -c "from huggingface_hub import snapshot_download; snapshot_download('VAST-AI/TripoSG',local_dir='/content/poids/TripoSG')"
echo "POSE_FINIE $(date +%T)"
[ -e liste.txt ] || echo morse-face-2 morseT-face-1 croco-face-1 croco-profil-1 crocoT-profil-1 hibou-face-1 hibouT-face-1 crapaud-face-2 crapaudT-face-1 kappa-face-1 kappa-profil-1 kappaT-profil-1 chauve-face-1 chauveT-face-1 epouvantail-face-1 epouvantailT-face-1 > liste.txt
cd /content && setsid nohup python3 -u formes.py >> /content/formes.log 2>&1 &
wait
