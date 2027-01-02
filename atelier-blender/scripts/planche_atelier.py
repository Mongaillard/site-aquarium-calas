"""La planche des outils de l'atelier de cartes (jeu/js/atelier.js) et la tuile de l'accueil, montées d'après les
images du jeu : rien n'est rendu ici.

  python planche_atelier.py jeu/assets

outils.webp : six colonnes de 112 px ; une rangée par climat (herbe, broussaille, terre, sable, eau, arbre), puis la
rangée commune (or, baies, poissons, cerf, cochon, vide).
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

A = sys.argv[1]
K = 112
ouvrir = lambda n: Image.open(os.path.join(A, n)).convert('RGBA')

SOLS = {
    'grass': ('sol-herbe.webp', None), 'grassDark': ('sol-herbe-sombre.webp', None), 'dirt': ('sol-terre.webp', None),
    'sand': ('sol-sable.webp', None), 'water': ('sol-eau.webp', None),
    'desert': ('climats/sol-desert.webp', None), 'reg': ('climats/sol-reg.webp', None), 'toundra': ('climats/sol-toundra.webp', None),
    'lande': ('climats/sol-lande.webp', None), 'neige': ('climats/sol-neige.webp', None), 'neigeRase': ('climats/sol-neige-rase.webp', None),
    'plage': ('sol-sable.webp', ((236, 214, 168), .62)), 'greve': ('sol-sable.webp', ((150, 138, 120), .9)),
    'greveFroide': ('sol-sable.webp', ((146, 141, 138), .9)),
    'jungle': ('sol-herbe.webp', ((92, 138, 38), .95)), 'jungleSombre': ('sol-herbe-sombre.webp', ((70, 112, 26), .95)),
}
CLIMATS = [
    ('prairie', ['grass', 'grassDark', 'dirt', 'sand'], (20, 150, 190), 'arbres.webp', 266, [54, 4, 175, 231], 5, [4, 46, 228, 227]),
    ('tropiques', ['jungle', 'jungleSombre', 'dirt', 'plage'], (64, 214, 208), 'climats/arbres-tropiques.webp', 291, None, 0, [1, 0, 266, 285]),
    ('desert', ['desert', 'reg', 'reg', 'desert'], (30, 160, 190), 'climats/arbres-desert.webp', 289, None, 0, [37, 0, 248, 248]),
    ('toundra', ['toundra', 'lande', 'dirt', 'greve'], (28, 110, 140), 'climats/arbres-toundra.webp', 204, None, 0, [16, 0, 170, 210]),
    ('neige', ['neige', 'neigeRase', 'neigeRase', 'greveFroide'], (40, 120, 160), 'climats/arbres-neige.webp', 216, None, 0, [0, 1, 212, 244]),
]

def carre(nom, teinte=None):
    src, vers = SOLS[nom]
    im = ouvrir(src).convert('RGB')
    # (Un carré de sol assez grand pour qu'on y lise la matière, réduit à la case.)
    c = min(im.size); d = min(c, 300)
    a = np.asarray(im.crop((20, 20, 20 + d - 20, 20 + d - 20)).resize((K, K), Image.LANCZOS)).astype(float)
    if vers:
        m = a.reshape(-1, 3).mean(0); a = (a - m) * vers[1] + np.array(vers[0])
    if teinte is not None:
        m = a.reshape(-1, 3).mean(0); a = (a - m) * 1.5 + np.array(teinte) * .8 + m * .2
    return Image.fromarray(np.clip(a, 0, 255).astype('uint8')).convert('RGBA')

def poser(planche, im, col, lig, marge=6):
    im = im.crop(im.getbbox())
    k = (K - 2 * marge) / max(im.size)
    im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
    planche.alpha_composite(im, (col * K + (K - im.width) // 2, lig * K + (K - im.height) // 2))

p = Image.new('RGBA', (6 * K, 6 * K), (0, 0, 0, 0))
for l, (nom, sols, eau, arbres, cw, _, case, cadre) in enumerate(CLIMATS):
    for c, s in enumerate(sols): p.paste(carre(s), (c * K, l * K))
    p.paste(carre('water', eau), (4 * K, l * K))
    x, y, w, h = cadre
    poser(p, ouvrir(arbres).crop((case * cw + x, y, case * cw + x + w, y + h)), 5, l, 3)

poser(p, ouvrir('or.webp').crop((0, 0, 106, 62)), 0, 5)
poser(p, ouvrir('baies.webp').crop((0, 0, 94, 75)), 1, 5)
bancs = ouvrir('poissons.webp')
b = Image.new('RGBA', (120, 120), (0, 0, 0, 0))
for (cap, lig, x, y) in [(3, 0, 6, 4), (5, 1, 52, 26), (2, 2, 14, 52)]:
    b.alpha_composite(bancs.crop((cap * 64, lig * 64, cap * 64 + 64, lig * 64 + 64)), (x, y))
poser(p, b, 2, 5, 10)
for col, nom in ((3, 'cerf'), (4, 'cochon')):
    d = json.load(open(os.path.join(A, 'troupes', nom + '.json')))['clips']
    clip = 'repos' if 'repos' in d else 'marche'
    q = d[clip]; co = q['colonnes'][2]
    poser(p, ouvrir(f'troupes/{nom}-{clip}.webp').crop((co['x'], 0, co['x'] + co['l'], q['cellH'])), col, 5)
os.makedirs(os.path.join(A, 'atelier'), exist_ok=True)
p.save(os.path.join(A, 'atelier', 'outils.webp'), quality=88, method=6)

# --- La tuile de l'accueil : les cinq paysages en bandes penchées, comme un jeu de cartes qu'on étale.
W, H = 1080, 288
t = Image.new('RGB', (W, H), (23, 18, 14))
noms = ['tropiques', 'prairie', 'desert', 'toundra', 'neige']
pas, biais, filet = W / 5, 70, 8
for i, n in enumerate(noms):
    v = ouvrir(f'climats/vignette-{n}.webp').convert('RGB')
    larg = int(pas + 2 * biais); k = max(larg / v.width, H / v.height)
    v = v.resize((round(v.width * k), round(v.height * k)), Image.LANCZOS)
    x0 = (v.width - larg) // 2; y0 = (v.height - H) // 2
    v = v.crop((x0, y0, x0 + larg, y0 + H))
    g, d = i * pas, (i + 1) * pas
    m = Image.new('L', (W * 2, H * 2), 0)
    gg = -999 if i == 0 else g + filet / 2; dd = W + 999 if i == 4 else d - filet / 2
    ImageDraw.Draw(m).polygon([(2 * (gg + biais / 2), 0), (2 * (dd + biais / 2), 0), (2 * (dd - biais / 2), 2 * H), (2 * (gg - biais / 2), 2 * H)], fill=255)
    calque = Image.new('RGB', (W, H)); calque.paste(v, (int(g - biais + pas / 2 - (larg - 2 * biais) / 2), 0))
    t.paste(calque, (0, 0), m.resize((W, H), Image.LANCZOS))
t.save(os.path.join(A, 'atelier', 'tuile.webp'), quality=84, method=6)
