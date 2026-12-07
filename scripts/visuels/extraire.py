"""Extrait les visuels des maquettes (12 pages JPEG) vers src/assets/img/visuels/.
Usage : python3 scripts/visuels/extraire.py <dossier des maquettes>
Les visuels sont agrandis (les maquettes font 1024 px de large) : à remplacer
par les photos haute définition dès qu'elles sont disponibles."""
import sys, os
from PIL import Image, ImageFilter

SRC = sys.argv[1]
OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'src', 'assets', 'img', 'visuels')
os.makedirs(OUT, exist_ok=True)
M = {  # maquettes
    'dec_p': '7a756b48', 'inst': '3f080feb', 'perso': 'c57c9aab', 'dec_e': '558082ca',
    'exp_p': 'aa130f54', 'acc_p': '726bbc60', 'dev_e': 'efa05a61', 'cont_e': '95bf9cee',
    'cont_p': 'c868db13', 'exp_e': 'e694ec40', 'dev_p': 'cf106184', 'opt': 'b66694e5',
}
def fichier(cle):
    return next(os.path.join(SRC, f) for f in os.listdir(SRC) if f.startswith(M[cle]))

DECOUPES = {
    # en-têtes (largeur cible 1400)
    'hero-p-accueil': ('acc_p', (430, 64, 1024, 455), 1400),
    'hero-p-experiences': ('exp_p', (575, 62, 880, 330), 1200),
    'hero-p-decors': ('dec_p', (430, 62, 850, 428), 1300),
    'hero-p-options': ('opt', (500, 62, 865, 414), 1300),
    'hero-p-devis': ('dev_p', (500, 62, 890, 455), 1300),
    'hero-p-contact': ('cont_p', (525, 62, 895, 455), 1300),
    'hero-instant': ('inst', (450, 62, 1024, 396), 1400),
    'hero-e-accueil': ('perso', (460, 62, 1024, 402), 1400),
    'hero-e-experiences': ('exp_e', (500, 62, 1024, 432), 1400),
    'hero-e-decors': ('dec_e', (450, 62, 1024, 430), 1400),
    'hero-e-devis': ('dev_e', (480, 62, 1024, 432), 1400),
    'hero-e-contact': ('cont_e', (540, 62, 1024, 428), 1400),
    # décors (640)
    'decor-ivoire': ('dec_p', (26, 595, 258, 772), 640),
    'decor-terracotta': ('dec_p', (273, 595, 505, 772), 640),
    'decor-olive': ('dec_p', (518, 595, 750, 772), 640),
    'decor-vieux-rose': ('dec_p', (763, 595, 996, 772), 640),
    'decor-noir-or': ('dec_p', (26, 835, 258, 1012), 640),
    'decor-marbre': ('dec_p', (273, 835, 505, 1012), 640),
    'decor-roses': ('dec_p', (518, 835, 750, 1012), 640),
    'decor-champagne': ('dec_p', (763, 835, 996, 1012), 640),
    'decor-bleu-nuit': ('dec_e', (274, 826, 507, 982), 640),
    'decor-bois': ('dec_e', (518, 826, 751, 982), 640),
    'decor-beton': ('dec_e', (763, 826, 996, 982), 640),
    # formules (800)
    'formule-essentiel': ('exp_p', (23, 348, 341, 563), 800),
    'formule-signature': ('exp_p', (361, 348, 664, 563), 800),
    'formule-prestige': ('exp_p', (683, 348, 1001, 563), 800),
    'formule-e-signature': ('exp_e', (40, 404, 499, 593), 900),
    'formule-e-prestige': ('exp_e', (526, 404, 985, 593), 900),
    # options (640)
    'option-videophone': ('opt', (29, 482, 262, 644), 640),
    'option-livre-or-photo': ('opt', (275, 482, 507, 644), 640),
    'option-livre-or-video': ('opt', (520, 482, 751, 644), 640),
    'option-accessoires': ('opt', (764, 482, 997, 644), 640),
    'option-mur-floral': ('opt', (29, 815, 262, 973), 640),
    'option-hote': ('opt', (275, 815, 507, 973), 640),
    'option-design': ('opt', (520, 815, 751, 973), 640),
    'option-livraison': ('opt', (764, 815, 997, 973), 640),
    'option-ecran-accueil': ('perso', (30, 583, 342, 744), 760),
    'option-cadre-photo': ('perso', (357, 583, 668, 744), 760),
    'option-fond-sur-mesure': ('perso', (683, 583, 995, 744), 760),
    'option-habillage': ('perso', (30, 868, 342, 1015), 760),
    'option-goodies': ('perso', (357, 868, 668, 1015), 760),
    'option-partage-digital': ('perso', (683, 868, 995, 1015), 760),
    # photos d’ambiance
    'ambiance-merci': ('exp_p', (0, 1227, 476, 1535), 1000),
    'ambiance-echantillons': ('dec_p', (505, 1085, 1024, 1325), 1000),
    'ambiance-echantillons-e': ('dec_e', (520, 1057, 1024, 1283), 1000),
    'ambiance-boite': ('opt', (0, 1145, 290, 1326), 800),
    'ambiance-logo': ('dev_e', (731, 577, 985, 709), 900),
    'ambiance-carnet': ('exp_e', (0, 1213, 466, 1473), 1000),
    'instant-bandelettes': ('inst', (45, 410, 232, 614), 600),
    'instant-carte': ('inst', (240, 410, 477, 614), 600),
    'instant-neon': ('inst', (45, 623, 477, 776), 1000),
    'equipe-mario': ('inst', (257, 1070, 393, 1208), 480),
    'equipe-constantin': ('inst', (444, 1070, 580, 1208), 480),
    'equipe-soeur': ('inst', (631, 1070, 767, 1208), 480),
}
# Textes des maquettes à effacer (zone à recouvrir, zone de fond à recopier)
RETOUCHES = {'acc_p': [((430, 388, 470, 408), (430, 366, 470, 386))]}
cache = {}
for nom, (cle, boite, largeur) in DECOUPES.items():
    if cle not in cache:
        cache[cle] = Image.open(fichier(cle)).convert('RGB')
        for cible, fond in RETOUCHES.get(cle, []):
            cache[cle].paste(cache[cle].crop(fond), cible[:2])
    im = cache[cle].crop(boite)
    h = round(im.height * largeur / im.width)
    im = im.resize((largeur, h), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.6, percent=70, threshold=2))
    im.save(os.path.join(OUT, nom + '.jpg'), 'JPEG', quality=84, optimize=True, progressive=True)
print(len(DECOUPES), 'visuels écrits dans', os.path.normpath(OUT))
