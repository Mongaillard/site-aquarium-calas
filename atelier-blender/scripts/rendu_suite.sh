#!/bin/bash
# rendu_suite.sh : les images définitives des créatures, des engins, des cavaliers et des travaux des villageois des orques et des mages (reprend là où il s'était arrêté ; une image déjà faite ne se refait pas)
cd "$(dirname "$0")"; PY=${PY:-python3}; J=${JOURNAL:-/dev/null}; D=0.1.2.3.4; M=$D.0h.1h.2h.3h   # M : la marche, avec les vues à mi-chemin
{ for g in marche:$M attaque:$D repos:$D mort:$D touche:$D; do echo "dragon.py rendu $g"; done
  for n in orc-belier orc-lance-rocs mage-belier mage-canon; do echo "engins_peuples.py $n rendu marche:$M;attaque:$D;repos:$D;mort:$D;touche:$D"; done
  for n in orc-pisteur mage-messager orc-chevaucheur mage-monte orc-sanglier mage-chevalier; do for g in marche:$M attaque:$D repos:$D mort:$D touche:$D; do echo "troupe.py $n rendu $g"; done; done
  for g in bois:$D or:$D construire:$D cueillir:$D porter:$M viande:$D; do for n in orc-gobelin mage-novice; do echo "troupe.py $n rendu $g"; done; done
} | xargs -P "${FILS:-1}" -d '\n' -I{} bash -c 'a=($1); '"$PY"' "${a[@]}" 2>&1 | grep -E "FINI|Error|error" | sed "s/^/$1 : /"' _ {} >> "$J"
echo TERMINE >> "$J"
