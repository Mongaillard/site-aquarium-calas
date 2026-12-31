#!/bin/bash
# monte_peuples.sh <nom ...> : une troupe des orques, des mages ou des Solariens dont toutes les images sont faites passe dans le jeu — ses ombres, ses planches, son portrait.
# Reprend là où il s'était arrêté : sortie/finis/troupe-<nom> dit qu'elle est montée. FILS troupes à la fois.
cd "$(dirname "$0")"; export PY=${PY:-python3} J=${JOURNAL:-/dev/null} COEURS=1; mkdir -p ../sortie/finis
une(){ n=$1; m=../sortie/finis/troupe-$n; [ -e "$m" ] && return; v=marche; case $n in villageois|orc-gobelin|mage-novice|sol-fellah|nor-colon|mor-fossoyeur|sam-paysanne|jun-cueilleuse) v=marche,porter;; esac
  case $n in mage-dragon) o="dragon.py ombre";; mor-dragon) o="dragon_os.py ombre";; sam-dragon) o="samourais_dragon.py ombre";; jun-serpent) o="jungle_serpent.py ombre";; orc-belier|orc-lance-rocs|mage-belier|mage-canon|sol-belier|sol-catapulte|nor-belier|nor-catapulte|mor-belier|mor-catapulte|sam-belier|sam-catapulte|jun-belier|jun-catapulte) o="engins_peuples.py $n ombre";; *) o="ombres.py $n";; esac
  $PY $o && { [ "$o" = "ombres.py $n" ] && VIRAGE=1 $PY $o $v || VIRAGE=1 $PY $o; } && $PY planches_troupes.py $n && $PY planches_ombres.py $n && touch "$m"; }
export -f une
printf '%s\n' "$@" | xargs -P "${FILS:-1}" -I{} bash -c 'une {} 2>&1 | grep -E "Mo$|Error|error|assert" | sed "s/^/{} : /"' >> "$J"
