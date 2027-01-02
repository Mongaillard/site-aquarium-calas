# tout_nature.sh : tous les sols, l'eau, les arbres et le décor, en qualité finale (PY=chemin du Python qui a bpy)
cd "$(dirname "$0")/.." || exit 1; PY=${PY:-python3}; mkdir -p sortie/journaux; J=sortie/journaux
($PY scripts/sols.py herbe 40 1 > $J/s1 2>&1; $PY scripts/nature.py filons 0/2 96 > $J/f0 2>&1; $PY scripts/nature.py decor 0/4 72 > $J/d0 2>&1; $PY scripts/nature.py arbres 0/4 80 > $J/a0 2>&1) &
($PY scripts/sols.py herbe-sombre 40 1 > $J/s2 2>&1; $PY scripts/nature.py filons 1/2 96 > $J/f1 2>&1; $PY scripts/nature.py decor 1/4 72 > $J/d1 2>&1; $PY scripts/nature.py arbres 1/4 80 > $J/a1 2>&1) &
($PY scripts/sols.py terre 48 1 > $J/s3 2>&1; $PY scripts/sols.py sable 48 1 > $J/s4 2>&1; $PY scripts/nature.py decor 2/4 72 > $J/d2 2>&1; $PY scripts/nature.py arbres 2/4 80 > $J/a2 2>&1) &
($PY scripts/sols.py eau 48 1 > $J/s5 2>&1; $PY scripts/nature.py decor 3/4 72 > $J/d3 2>&1; $PY scripts/nature.py arbres 3/4 80 > $J/a3 2>&1) &
wait; $PY scripts/monte.py > $J/monte 2>&1; grep -hE "Error|line [0-9]" $J/*; cat $J/monte; echo FINI
