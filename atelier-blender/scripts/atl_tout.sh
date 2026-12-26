cd "$(dirname "$0")/.." || exit 1; PY=${PY:-python3}; mkdir -p film
$PY scripts/atlas2.py atl "marche:0,1,2;garde:0" > a1 2>&1 &
$PY scripts/atlas2.py atl "marche:3,4;garde:1,2" > a2 2>&1 &
$PY scripts/atlas2.py atl "attaque:0,1,2;touche:0,1" > a3 2>&1 &
$PY scripts/atlas2.py atl "attaque:3,4;garde:3,4;touche:2,3,4" > a4 2>&1 &
wait; ls atl/*.png | wc -l; grep -hE 'Error|line [0-9]' a1 a2 a3 a4
true
