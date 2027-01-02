#!/bin/bash
# rendu_betes.sh : toutes les images du cerf, de la biche et du cochon, puis leurs ombres. Reprend là où il s'était arrêté.
cd "$(dirname "$0")"; export PY=${PY:-python3} J=${JOURNAL:-/dev/null}; D=0.1.2.3.4; V=0h.1h.2h.3h
{ for n in cerf biche; do for g in marche:$D marche:$V course:$D course:$V repos:$D mort:$D; do echo $n rendu $g; done; done
  for g in marche:$D marche:$V repos:$D mort:$D; do echo cochon rendu $g; done; for n in cerf biche cochon; do echo $n ombre; echo $n ombre VIRAGE; done
} | xargs -P "${FILS:-4}" -L 1 bash -c '[ "$2" = VIRAGE ] && export VIRAGE=1; ECH=${ECH:-14} COEURS=1 nice -n 8 $PY betes.py $0 $1 $2 2>&1 | grep -E "FINI|Error|error" | sed "s/^/$0 $1 $2 /" >> $J'
echo TERMINE >> $J
