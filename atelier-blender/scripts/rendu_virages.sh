#!/bin/bash
# rendu_virages.sh : les vues intermédiaires de la marche (0h, 1h, 2h, 3h : à mi-chemin entre deux vues), pour que les
# troupes tournent en seize crans et non en huit. Reprend là où il s'était arrêté. FILS calculs à la fois.
cd "$(dirname "$0")"; export PY=${PY:-python3} J=${JOURNAL:-/dev/null} K=1h.0h.2h.3h
{ echo "troupe villageois marche:$K;porter:$K"; for n in milicien lancier archer; do echo "troupe $n marche:$K"; done; echo "champion champion marche:$K"
  for n in eclaireur cavalier archer-monte arbaletrier pavoisier frondeur sapeur triton pretresse; do echo "troupe $n marche:$K"; done
  echo "engins belier marche:$K"; echo "engins catapulte marche:$K"; echo "hydre hydre marche:$K"; for n in bateau-peche trireme grand-navire; do echo "navires $n marche:$K"; done
} | xargs -P "${FILS:-4}" -L 1 bash -c 'case $0 in champion|hydre) a="rendu $2";; *) a="$1 rendu $2";; esac; case $0 in champion) e=24;; engins|hydre) e=18;; *) e=${ECH:-14};; esac
  ECH=$e COEURS=1 nice -n 8 $PY $0.py $a 2>&1 | grep -E "FINI|Error|error" | sed "s/^/$1 /" >> $J'
echo TERMINE >> $J
