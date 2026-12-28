# monte_troncs.py : les souches et les troncs couchés (troncs.py) sur une seule planche, chacun rogné -> jeu/assets/troncs.webp et jeu/js/troncs-planche.js
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rangees as R; from rangees import *
J = os.path.join(os.path.dirname(S), 'jeu'); D = f'{S}/sortie/troncs'; L = 1024; vrai = R.vif; R.vif = lambda c, f: vrai(c, 'arbre')   # (l'écorce : développée comme celle des arbres)
P = []
for f in sorted(os.listdir(D)):
    if f.endswith('-90.png'): continue   # (voir COTES, jeu/js/abattage.js)
    i = ouvre(f'{D}/{f}'); a = i.split()[3].point(lambda v: 255 if v > 6 else 0).getbbox(); ax, ay = (52, 52) if 'souche' in f else (200, 160); P.append((f[:-4], i.crop(a), ax - a[0], ay - a[1]))
P.sort(key=lambda p: -p[1].height); x = y = h = 0; W = Image.new('RGBA', (L, 4096)); T = {}
for n, i, ax, ay in P:
    if x + i.width + 2 > L: x = 0; y += h; h = 0
    W.paste(i, (x + 1, y + 1)); T[n] = [x + 1, y + 1, i.width, i.height, ax, ay]; x += i.width + 2; h = max(h, i.height + 2)
W = W.crop((0, 0, L, y + h)); W.save(f'{J}/assets/troncs.webp', quality=86, alpha_quality=90, method=6)
open(f'{J}/js/troncs-planche.js', 'w', encoding='utf8').write('// Écrit par atelier-blender/scripts/monte_troncs.py : où est chaque souche et chaque tronc couché sur assets/troncs.webp.\n// « écorce-long|court-côté » (degrés, voir COTES dans abattage.js) : [x, y, largeur, hauteur, x et y du milieu de la souche].\nexport const TRONCS = {\n' + ''.join(f"  '{n}': {json.dumps(T[n])},\n" for n in sorted(T)) + '};\n')
print(len(T), 'pièces', W.size, os.path.getsize(f'{J}/assets/troncs.webp') // 1024, 'Ko')
