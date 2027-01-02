# polices.py <dossier des .ttf d'origine> : les deux caractères du jeu, réduits au latin, en woff2 (assets/polices).
#   Cinzel (titres), graisse 700, sans ses chiffres : son 1 se lit « I ». Les chiffres d'un titre viennent du texte.
#   Alegreya Sans (texte), graisses 500, 700 et 800 : chiffres alignés d'office, et 9 % plus grande — sa petite
#   taille d'œil se lirait mal à 12 points. Les deux sont sous licence SIL OFL, sans nom réservé.
# Demande : pip install fonttools brotli. Les .ttf : github.com/google/fonts, ofl/cinzel et ofl/alegreyasans.
import os, sys
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
ICI = os.path.dirname(os.path.abspath(__file__)); SORTIE = os.path.join(ICI, '..', 'assets', 'polices'); D = sys.argv[1]
LATIN = [*range(0x20, 0x7f), *range(0xa0, 0x100), 0x131, 0x152, 0x153, 0x178, 0x2c6, 0x2da, 0x2dc, *range(0x2010, 0x2015), 0x2018, 0x2019, 0x201a, 0x201c, 0x201d, 0x201e, 0x2022, 0x2026, 0x202f, 0x2039, 0x203a, 0x20ac, 0x2122, 0x2191, 0x2193, 0x2212, 0xd7]

def reduit(f, sortie, codes, traits):
    o = subset.Options(); o.layout_features = traits; o.flavor = 'woff2'; o.hinting = False; o.name_IDs = [0, 1, 2, 3, 4, 5, 6, 13, 14]; o.notdef_outline = True
    s = subset.Subsetter(o); s.populate(unicodes=codes); s.subset(f); f.flavor = 'woff2'; f.save(sortie); print(os.path.basename(sortie), os.path.getsize(sortie))

def chiffres_alignes(f):
    """les chiffres du texte deviennent ceux du trait « lnum » (et « tnum » : tous de la même largeur, un compteur ne danse pas)"""
    g = f['GSUB'].table; noms = {c: n for c, n in f.getBestCmap().items() if 0x30 <= c <= 0x39}
    for trait in ('lnum', 'tnum'):
        for r in g.FeatureList.FeatureRecord:
            if r.FeatureTag != trait: continue
            for i in r.Feature.LookupListIndex:
                for st in g.LookupList.Lookup[i].SubTable:
                    st = getattr(st, 'ExtSubTable', st); m = getattr(st, 'mapping', None)
                    if m: noms = {c: m.get(n, n) for c, n in noms.items()}
            break
    for t in f['cmap'].tables:
        for c, n in noms.items():
            if c in t.cmap: t.cmap[c] = n
    print('chiffres', noms[0x31], noms[0x33])

c = instancer.instantiateVariableFont(TTFont(os.path.join(D, 'Cinzel[wght].ttf')), {'wght': 700})
reduit(c, os.path.join(SORTIE, 'cinzel-700.woff2'), [x for x in LATIN if not 0x30 <= x <= 0x39], ['kern', 'liga', 'mark', 'ccmp'])
for nom, g in (('Medium', 500), ('Bold', 700), ('ExtraBold', 800)):
    f = TTFont(os.path.join(D, f'AlegreyaSans-{nom}.ttf')); chiffres_alignes(f); f['head'].unitsPerEm = round(f['head'].unitsPerEm / 1.09)
    reduit(f, os.path.join(SORTIE, f'alegreya-sans-{g}.woff2'), LATIN, ['kern', 'liga', 'mark', 'ccmp'])
