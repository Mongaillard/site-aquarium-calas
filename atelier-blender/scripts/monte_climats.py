# monte_climats.py [noms] : développe les sols des climats (climats.py) et les range dans jeu/assets/climats
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from couleurs import vif
S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); J = os.path.join(os.path.dirname(S), 'jeu')
REGLES = {   # famille de couleurs.py, ce qui change, qualité
    'desert': ('sable', dict(relief=1.10, pivot=.74, vie=.34, tons=[(75, 26, .16, -.028, -2)]), 78),
    'neige': ('', {}, 80), 'neige-rase': ('', {}, 76), 'toundra': ('terre', dict(vie=.10), 68), 'lande': ('terre', dict(vie=.10), 68),
    'reg': ('terre', dict(relief=1.08, vie=.24, tons=[(62, 26, .10, -.03, 0)]), 76),
}
os.makedirs(f'{J}/assets/climats', exist_ok=True)
for n in [a for a in sys.argv[1:] if a in REGLES] or (REGLES if len(sys.argv) < 2 else []):
    f, r, q = REGLES[n]; I = np.asarray(Image.open(f'{S}/sortie/sol-{n}.png').convert('RGB')) / 255; I = ((vif(I, f, **r) if f else I) * 255).round().astype(np.uint8)
    g = f'{J}/assets/climats/sol-{n}.webp'; Image.fromarray(I).save(g, quality=q, method=6); m = I.mean((0, 1)).round().astype(int); print('sol', n, I.shape[:2], os.path.getsize(g) // 1024, 'Ko', '#%02x%02x%02x' % tuple(m), tuple(int(v) for v in m))
# --- les arbres : une planche par climat, deux silhouettes par espèce (js/climats.js donne le même ordre)
ARBRES = {'tropiques': ('cocotier', 'palmier', 'bananier', 'flamboyant', 'chene'), 'desert': ('dattier', 'acacia', 'mort'), 'toundra': ('epicea', 'meleze', 'bouleau'), 'neige': ('sapin-neige', 'epicea-neige', 'mort-neige')}
if len(sys.argv) < 2 or 'arbres' in sys.argv[1:]:
    from rangees import *
    for e in {e for l in ARBRES.values() for e in l} - {'chene'}:
        for g in (0, 1): ANC[f'arbres/{e}-{g}'] = (122, 244)
    for climat, l in ARBRES.items(): print(climat, end=' : '); rangee([f'arbres/{e}-{g}' for g in (0, 1) for e in l], f'{J}/assets/climats/arbres-{climat}.webp', 86)
