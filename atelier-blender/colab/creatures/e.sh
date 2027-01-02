#!/bin/bash
# e.sh <troupe> <gestes> <sortie> : planche d'essai
cd /content/depot/atelier-blender/scripts && CREATURES=/content/modeles timeout ${DUREE:-95} /content/outils/bl/bin/python troupe.py $1 essai $2 $3 2>&1 | grep -v "^Fra\|^Saved\|^ *$" | tail -n 25
