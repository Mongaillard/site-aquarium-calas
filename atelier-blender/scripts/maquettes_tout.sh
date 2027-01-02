#!/bin/bash
# maquettes_tout.sh <file> : cuit l'une après l'autre les maquettes de la vue à 360° nommées dans <file>
# (« nom texture échantillons » par ligne) ; saute celles qui sont faites (REFAIRE=1 : les refait ; SI_PLIS=1 : seulement si une toile y était à l'envers). PY=python qui a bpy, FILS=fils de calcul.
cd "$(dirname "$0")" || exit 1; PY=${PY:-python3}
while read -r nom tex ech; do
  [ -z "$nom" ] && continue; [ -z "$REFAIRE" ] && [ -f "../sortie/maquettes/$nom.npz" ] && continue
  nice -n 6 "$PY" maquette.py "$nom" "$tex" "$ech" "${FILS:-2}" 2>&1 | grep --line-buffered "rror:\|toiles\|reste\|écrit\|FINI" | tr '\n' ' '; echo
done < "$1"
echo MAQUETTES
