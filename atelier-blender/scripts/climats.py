# climats.py <nom> [côté] [ech] [fils] : les sols des climats (desert…), en vrai relief, raccordés bord à bord.
# Le vent dessine ses rides par le calcul : un bruit d'une seule longueur d'onde donne une phase ; les crêtes suivent
# cette phase, et là où elle se perd deux rides se rejoignent en fourche, comme dans le vrai sable.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from studio import *; import pieces
nom = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 1024; ECH = int(sys.argv[3]) if len(sys.argv) > 3 else 64; FILS = int(sys.argv[4]) if len(sys.argv) > 4 else 4
W = 1024 / X2; D = W / sin(ELEV)   # côté du motif en mètres : largeur, profondeur
q = np.random.default_rng({'desert': 71, 'reg': 83}[nom]); n = 1536
fx = np.fft.fftfreq(n) * n / W; fy = np.fft.fftfreq(n) * n / D; A_, B_ = np.meshgrid(fx, fy); FR = np.hypot(A_, B_)
def b(cycles, larg=.5):   # bruit périodique autour d'une fréquence (cycles par mètre)
    f = np.exp(-.5 * ((np.log(np.maximum(FR, 1e-6) / cycles)) / larg) ** 2); f[0, 0] = 0
    z = np.fft.ifft2(np.fft.fft2(q.normal(size=(n, n))) * f).real; return z / z.std()
def rase(hauteur, force):
    """le même soleil, plus bas (degrés) : il court sur le sol et en montre chaque bosse"""
    s_ = bpy.data.objects['soleil']; a = hauteur * pi / 180; d = V((SOLEIL.x, SOLEIL.y, 0)).normalized() * cos(a); s_.rotation_euler = V((d.x, d.y, -sin(a))).to_track_quat('-Z', 'Y').to_euler(); s_.data.energy = force
def lisse(z, a, c): t = np.clip((z - a) / (c - a), 0, 1); return t * t * (3 - 2 * t)
def mel(a, c, t): return np.asarray(a) * (1 - t[..., None]) + np.asarray(c) * t[..., None]
def rides(onde, angle, ecart=.16, eventail=.20, biais=.5):
    """des rides de vent : (relief de -1 à 1, force locale) ; `angle` : d'où vient le vent ; versant doux au vent, raide derrière"""
    k0 = 1 / onde; K = np.maximum(FR, 1e-6); an = np.arctan2(B_, A_) - angle; an = np.arctan2(np.sin(an), np.cos(an))
    f = np.exp(-.5 * ((K - k0) / (ecart * k0)) ** 2 - .5 * (an / eventail) ** 2); f[0, 0] = 0
    z = np.fft.ifft2(np.fft.fft2(q.normal(size=(n, n)) + 1j * q.normal(size=(n, n))) * f); p = np.angle(z); a = np.abs(z); a /= a.mean()
    return np.sin(p + biais * np.sin(p)), np.clip(a * 1.7, 0, 1.1), p
OND, HAUT = float(os.environ.get('OND', .62)), float(os.environ.get('HAUT', .037))
grand, moyen, fin, grain = b(.13, .35), b(.45, .45), b(2.2, .5), b(24, .45)
if nom == 'desert':
    r1, a1, p1 = rides(OND, .24, .13, .13, .6); r2, a2, p2 = rides(OND * .42, .05, .2, .3)
    calme = lisse(moyen * .8 + grand, .25, 1.7)                        # quelques plages lisses entre les rides
    f1 = a1 * (1 - .9 * calme); h = HAUT * r1 * f1 + HAUT * .05 * r2 * np.minimum(a2, .8) + .06 * grand + .014 * moyen + .0018 * fin + .0010 * grain
    c = mel((.560, .325, .108), (.625, .380, .142), lisse(moyen * .35 + grand * .6 + .35 * fin, -1.9, 1.9))
    c *= (1 + .10 * r1 * f1 + .03 * fin + .11 * grain)[..., None]   # le grain clair roule sur les crêtes, le sombre reste au creux
    POSE = [(18, (.46, .30, .16), .025, .060)]
elif nom == 'reg':   # le désert de pierres : terre tassée, craquelée par endroits, semée de cailloux
    dur = lisse(moyen + .6 * grand, -1.2, 1.4); h = .030 * grand + .016 * moyen + .0065 * b(1.1, .4) + .0036 * fin + .0024 * b(6, .5) + .0014 * grain
    c = mel((.455, .262, .118), (.520, .312, .145), lisse(moyen + .7 * grand + .5 * fin, -2, 2)); c *= (1 + .05 * fin + .06 * b(6, .5) + .11 * grain)[..., None]
    POSE = [(1500, (.40, .27, .16), .022, .055), (900, (.33, .20, .115), .025, .075), (420, (.58, .44, .30), .022, .060), (60, (.37, .24, .15), .09, .20)]
vide(); sc = eclaire(ECH, FILS, False); rase(float(os.environ.get('RASE', 38)), 6.2)
co = np.ones((n, n, 4), np.float32); co[..., :3] = np.clip(c, 0, 1)
im = bpy.data.images.new('coul', n, n, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(co.reshape(-1)); im.pack()
m, t, p = nt('sol'); tc = t.nodes.new('ShaderNodeTexCoord'); it = t.nodes.new('ShaderNodeTexImage'); it.image = im; it.interpolation = 'Cubic'; L(t, tc.outputs['UV'], it.inputs[0]); L(t, it.outputs[0], p.inputs['Base Color'])
p.inputs['Roughness'].default_value = .92; p.inputs['Specular IOR Level'].default_value = .18
# la nappe : une période et un bord de chaque côté, en vraies bosses (les ombres sont de vraies ombres)
B = 96; i = np.arange(-B, n + B); X, Y = np.meshgrid(i, i); H = h[Y % n, X % n]; k = len(i)
P = np.stack([X * W / n, Y * D / n, H], -1).astype(np.float32).reshape(-1, 3); g = (np.arange(k - 1)[:, None] * k + np.arange(k - 1)[None]).reshape(-1); F = np.stack([g, g + 1, g + k + 1, g + k], 1)
me = bpy.data.meshes.new('nappe'); me.vertices.add(len(P)); me.vertices.foreach_set('co', P.reshape(-1)); me.loops.add(4 * len(F)); me.loops.foreach_set('vertex_index', F.reshape(-1).astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', (4 * np.arange(len(F))).astype(np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool))
uv = me.uv_layers.new(name='uv'); UV = np.stack([X / n, Y / n], -1).reshape(-1, 2).astype(np.float32)[F.reshape(-1)]; uv.data.foreach_set('uv', UV.reshape(-1)); me.update(); me.materials.append(m); o = bpy.data.objects.new('nappe', me); sc.collection.objects.link(o)
# les cailloux, chacun à demi enfoui, recopiés de l'autre côté des bords
def periodique(P, E, A):
    Q = [(P, E, A)]
    for i_ in (-1, 0, 1):
        for j in (-1, 0, 1):
            if i_ or j: K = P + [i_ * W, j * D, 0]; ok = (K[:, 0] > -1.2) & (K[:, 0] < W + 1.2) & (K[:, 1] > -1.8) & (K[:, 1] < D + 1.8); Q.append((K[ok], E[ok], A[ok]))
    return [np.concatenate(z) for z in zip(*Q)]
X = matieres_decor(); pieces.X = X; pieces.rng = q
for j, (nb, coul, t0, t1) in enumerate(POSE):
    X.roche = m_uni(f'caillou{j}', coul, .92, 0, .35, 9)
    for g_ in range(4):
        r = rocher(80 + 10 * j + g_, X, 1.0); K = max(1, nb // 4); U = q.uniform(size=(K, 2)); iu = (U * n).astype(int); t_ = t0 * (t1 / t0) ** (q.uniform(size=K) ** 1.6)
        seme([r], *periodique(np.stack([U[:, 0] * W, U[:, 1] * D, h[iu[:, 1], iu[:, 0]] - .12 * t_], -1), t_, q.uniform(0, tau, K)), f'cailloux{j}{g_}')
camera_jeu(sc, N, N, 0, N, N / W); f = os.environ.get('SORTIE') or f'{S}/sortie/sol-{nom}.png'; os.makedirs(os.path.dirname(f), exist_ok=True); sc.render.image_settings.color_mode = 'RGB'; sc.render.filepath = f; bpy.ops.render.render(write_still=True)
from PIL import Image; I = np.asarray(Image.open(f).convert('RGB')).astype(float); print('NAPPE', nom, I.shape, 'moyenne', I.mean((0, 1)).round().astype(int), 'écart', I.std().round(1), 'couture h', np.abs(I[:, 0] - I[:, -1]).mean().round(1), '/', np.abs(I[:, 1] - I[:, 0]).mean().round(1), 'couture v', np.abs(I[0] - I[-1]).mean().round(1), '/', np.abs(I[1] - I[0]).mean().round(1))
