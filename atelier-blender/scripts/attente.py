# attente.py : les planches d'attente du jeu (jeu/assets/troupes/attente-<peuple>.webp et jeu/js/attente-planche.js).
# Une seule image au repos par troupe et par direction, prise dans sa propre planche : c'est elle qu'on voit le temps que
# la planche complète arrive ou revienne du cache. À relancer dès qu'une planche « repos » change.
#   python3 attente.py [peuples à laisser de côté, tant qu'ils ne sont pas branchés dans le jeu : « mort »…]
import json, os, sys
from PIL import Image

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../jeu/assets/troupes')
COMMUN = ['cerf', 'biche', 'cochon', 'bateau-peche', 'trireme', 'grand-navire']
noms = sorted(f[:-5] for f in os.listdir(D) if f.endswith('.json'))
groupes = {
    'commun': COMMUN,
    'atlante': [n for n in noms if n not in COMMUN and not n.startswith(('sol-', 'orc-', 'mage-', 'nor-', 'mor-', 'sam-', 'jun-'))],
    'solarien': [n for n in noms if n.startswith('sol-')],
    'orque': [n for n in noms if n.startswith('orc-')],
    'mage': [n for n in noms if n.startswith('mage-')],
    'boreen': [n for n in noms if n.startswith('nor-')],
    'mort': [n for n in noms if n.startswith('mor-')],
    'samourai': [n for n in noms if n.startswith('sam-')],
    'ocelan': [n for n in noms if n.startswith('jun-')],
}
LARGE = 1024
fiches = {}
for groupe, liste in groupes.items():
    if not liste or groupe in sys.argv[1:]: continue
    pieces = []
    for n in liste:
        with open(f'{D}/{n}.json') as f: fiche = json.load(f)
        c = fiche['clips']['repos']
        im = Image.open(f'{D}/{n}-repos.webp').convert('RGBA')
        l = max(k['x'] + k['l'] for k in c['colonnes'])
        pieces.append((n, im.crop((0, 0, l, c['cellH'])), c))
    # Rangées, les plus hautes d'abord. (Un navire dans ses cinq directions passe les 1024 points : la planche s'élargit pour lui, sinon il y est coupé.)
    large = max([LARGE] + [p[1].width for p in pieces])
    pieces.sort(key=lambda p: -p[1].height)
    x = y = h = 0; places = []
    for n, im, c in pieces:
        if x + im.width > large: x, y, h = 0, y + h, 0
        places.append((x, y)); x += im.width; h = max(h, im.height)
    W = Image.new('RGBA', (large, y + h))
    for (n, im, c), (px, py) in zip(pieces, places):
        W.paste(im, (px, py))
        fiches[n] = {'groupe': groupe, 'x': px, 'y': py, 'l': im.width, 'cellW': c['cellW'], 'cellH': c['cellH'], 'ancreY': c['ancreY'],
                     'hauteurMonde': c['hauteurMonde'], 'directions': c.get('directions', 8), 'colonnes': c['colonnes']}
    f = f'{D}/attente-{groupe}.webp'
    # (alpha_quality 100 : l'opacité dit quels pixels portent la couleur du camp, elle ne souffre aucune perte.)
    W.save(f, quality=86, alpha_quality=100, method=6)
    print(groupe, len(liste), W.size, os.path.getsize(f) // 1024, 'Ko')
lignes = []
for n, v in sorted(fiches.items()):
    cols = ', '.join(f"[{k['x']}, {k['l']}, {k['ancre']}]" for k in v['colonnes'])
    lignes.append(f"  '{n}': ['{v['groupe']}', {v['x']}, {v['y']}, {v['l']}, {v['cellW']}, {v['cellH']}, {v['ancreY']}, {v['hauteurMonde']:g}, [{cols}]],")
with open(f'{D}/../../js/attente-planche.js', 'w') as f:
    f.write("// Écrit par atelier-blender/scripts/attente.py : où est chaque troupe sur les planches d'attente (assets/troupes/attente-….webp).\n"
            "// nom : [planche, x, y, largeur, largeur d'une case, hauteur, ligne des pieds, hauteur dans le monde, [x, largeur, ancre] par direction].\n"
            "export const ATTENTE = {\n" + '\n'.join(lignes) + '\n};\n')
