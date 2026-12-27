#!/bin/bash
# rendu_troupes.sh [nom ...] : toutes les images définitives des troupes, quatre calculs à la fois (FILS pour changer) (reprend là où il s'était arrêté)
cd "$(dirname "$0")"; PY=${PY:-python3}; J=${JOURNAL:-/dev/null}; D=0.1.2.3.4; V=.0h.1h.2h.3h   # V : les vues à mi-chemin, pour la marche des nouveaux peuples (les Atlantes ont rendu_virages.sh)
{ for n in ${@:-lancier archer champion milicien villageois}; do
    g="marche attaque mort repos touche"; [ $n = villageois ] && g="$g bois or construire cueillir porter viande"
    for x in $g; do v=; case $n-$x in orc-*-marche|mage-*-marche|orc-*-porter|mage-*-porter) v=$V;; esac; echo $n $x $D$v; done; done; } | xargs -P ${FILS:-4} -L 1 bash -c 'if [ $0 = champion ]; then ECH=24 '"$PY"' champion.py rendu $1:$2; else '"$PY"' troupe.py $0 rendu $1:$2; fi 2>&1 | grep -E "FINI|Error|error" | sed "s/^/$0 $1 /"' >> $J
echo TERMINE >> $J
