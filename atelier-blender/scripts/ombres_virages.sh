#!/bin/bash
# ombres_virages.sh : l'ombre au sol des vues à mi-chemin (voir rendu_virages.sh), et le reflet des navires. FILS calculs à la fois.
cd "$(dirname "$0")"; export PY=${PY:-python3} J=${JOURNAL:-/dev/null} VIRAGE=1 COEURS=1
{ echo "ombres.py villageois marche,porter"; for n in milicien lancier archer champion eclaireur cavalier archer-monte arbaletrier pavoisier frondeur sapeur triton pretresse; do echo "ombres.py $n marche"; done
  echo "engins.py belier ombre"; echo "engins.py catapulte ombre"; echo "hydre.py ombre"; for n in bateau-peche trireme grand-navire; do echo "navires.py $n ombre"; echo "navires.py $n reflet marche 1h.0h.2h.3h"; done
} | xargs -P "${FILS:-2}" -L 1 bash -c 'nice -n 9 $PY $0 $@ > ${TMPDIR:-/tmp}/ov-$$.log 2>&1 && echo "$0 $* : fait" >> $J || { echo "$0 $* : ERREUR $(tail -1 ${TMPDIR:-/tmp}/ov-$$.log)" >> $J; }; rm -f ${TMPDIR:-/tmp}/ov-$$.log'
echo TERMINE >> $J
