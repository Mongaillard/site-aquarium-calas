#!/bin/bash
# f.sh <nom>... : la forme recalee et peinte
cd /content/depot/atelier-blender/scripts && python3 -u creature_forme.py "$@" 2>&1 | tail -n 25
