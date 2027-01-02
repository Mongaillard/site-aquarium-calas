#!/bin/bash
# l.sh <nom> <sortie> : la loupe sur la tete
cd /content/depot/atelier-blender/scripts && python3 -u creature_loupe.py $1 /content/$2 2>&1 | tail -n 5
