# monte_climats.py [noms] : développe les sols des climats (climats.py) et les range dans jeu/assets/climats
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from couleurs import vif
S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); J = os.path.join(os.path.dirname(S), 'jeu')
REGLES = {   # famille de couleurs.py, ce qui change, qualité
    'desert': ('sable', dict(relief=1.10, pivot=.74, vie=.34, tons=[(75, 26, .16, -.028, -2)]), 78),
    'reg': ('terre', dict(relief=1.08, vie=.24, tons=[(62, 26, .10, -.03, 0)]), 76),
}
os.makedirs(f'{J}/assets/climats', exist_ok=True)
for n in sys.argv[1:] or REGLES:
    f, r, q = REGLES[n]; I = np.asarray(Image.open(f'{S}/sortie/sol-{n}.png').convert('RGB')) / 255; I = (vif(I, f, **r) * 255).round().astype(np.uint8)
    g = f'{J}/assets/climats/sol-{n}.webp'; Image.fromarray(I).save(g, quality=q, method=6); m = I.mean((0, 1)).round().astype(int); print('sol', n, I.shape[:2], os.path.getsize(g) // 1024, 'Ko', '#%02x%02x%02x' % tuple(m), tuple(int(v) for v in m))
