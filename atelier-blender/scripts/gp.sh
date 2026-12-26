cd "$(dirname "$0")/.." || exit 1; PY=${PY:-python3}; mkdir -p film
$PY scripts/filme.py marche trois 460 520 14 2 gpm 6000 1 0 > g1 2>&1 &
$PY scripts/filme.py marche trois 460 520 14 2 gpm 6000 1 1 > g2 2>&1 &
$PY scripts/filme.py attaque trois 460 520 14 2 gpa 6000 1 0 > g3 2>&1 &
$PY scripts/filme.py attaque trois 460 520 14 2 gpa 6000 1 1 > g4 2>&1 &
wait; ls film/gp* | wc -l
