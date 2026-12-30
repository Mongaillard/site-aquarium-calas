#!/bin/bash
# rendu_peuples.sh <nom ...> : toutes les images des troupes des Gorvaks et des Astréens, une troupe par calcul (le personnage n'est monté qu'une fois). FILS troupes à la fois ; reprend là où il s'était arrêté.
cd "$(dirname "$0")"; export PY=${PY:-python3} J=${JOURNAL:-/dev/null} COEURS=1; D=0.1.2.3.4; M=$D.0h.1h.2h.3h; export G="marche:$M;attaque:$D;mort:$D;repos:$D;touche:$D" GV="bois:$D;or:$D;construire:$D;cueillir:$D;porter:$M;viande:$D"
une(){ n=$1; g=$G; p=troupe.py; case $n in villageois|orc-gobelin|mage-novice|sol-fellah|nor-colon|mor-fossoyeur) g="$G;$GV";; orc-belier|orc-lance-rocs|mage-belier|mage-canon|sol-belier|sol-catapulte|nor-belier|nor-catapulte|mor-belier|mor-catapulte) p=engins_peuples.py;; mage-dragon) p=dragon.py;; mor-dragon) p=dragon_os.py;; esac; q=$n; case $n in mage-dragon|mor-dragon) q=;; esac   # (les dragons se nomment tout seuls)
  r=$($PY $p $q rendu "$g" 2>&1 | grep -E "FINI|Error|error" | tail -2); case $r in *FINI*) for x in ${g//;/ }; do echo "$n ${x%%:*} FINI" >> "$J"; done;; *) echo "$n ECHEC $r" >> "$J";; esac; }
export -f une; printf '%s\n' "$@" | xargs -P "${FILS:-2}" -I{} bash -c 'une {}'; echo TERMINE >> "$J"
