#!/bin/bash
# rendu_peuples.sh [peuples] : tous les bâtiments des orques et des mages en qualité finale, deux à la fois ; ce qui est déjà rendu dans sortie/finis n'est pas refait
cd "$(dirname "$0")" || exit 1; PY=${PY:-python3}; F=../sortie/finis; mkdir -p $F
B="centre-ville maison moulin camp-bucherons camp-mineurs ferme champ-0 champ-1 champ-2 tour-guet archerie ecurie atelier-siege caserne forge temple chantier-grand-0 chantier-grand-1 chantier-grand-2 chantier-petit-0 chantier-petit-1 chantier-petit-2 port port-sud-est port-est port-nord-est port-nord port-nord-ouest port-ouest port-sud-ouest"
for b in $B; do for p in ${@:-mages orques}; do echo $p/$b; done; done | xargs -P${COEURS:-2} -I{} sh -c 't=$(echo {} | tr / _); [ -f '$F'/$t ] || { nice -n 5 '$PY' batiments.py {} ${ECH:-32} 3 2 > '$F'/$t.txt 2>&1 && grep -q FINI '$F'/$t.txt && touch '$F'/$t; }'
echo TERMINE
