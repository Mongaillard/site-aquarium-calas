#!/bin/bash
# file.sh : fait les travaux de /content/travaux/ dans l'ordre de leurs noms, l'un apres l'autre
mkdir -p /content/travaux /content/faits; while true; do f=$(ls /content/travaux/*.sh 2>/dev/null | head -1); [ -z "$f" ] && { sleep 1; continue; }; b=$(basename $f .sh); mv $f /content/faits/$b.encours; bash /content/faits/$b.encours > /content/faits/$b.log 2>&1; echo FINI_$b $(date +%T) >> /content/faits/$b.log; mv /content/faits/$b.encours /content/faits/$b.fait; done
