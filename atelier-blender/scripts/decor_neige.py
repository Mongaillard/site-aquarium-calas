# decor_neige.py <k/n> [ech] : les rochers, galets et touffes du décor, sous la neige ; « monte » : jeu/assets/climats/decor-neige.webp,
# aux mêmes places que jeu/assets/decor.webp (js/decor-pieces.js sert aux deux). Les roseaux restent ceux du décor.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
CLASSES = ('roche', 'amas', 'galet', 'touffe')
if sys.argv[1] == 'monte':
    import re; from rangees import *; J = f'{S}/../jeu'
    D = Image.open(f'{J}/assets/decor.webp').convert('RGBA'); W = Image.new('RGBA', D.size)
    for nom, classe, *v in re.findall(r"nom: '([\w-]+)', classe: '(\w+)', x: (\d+), y: (\d+), w: (\d+), h: (\d+), ax: (\d+), ay: (\d+)", open(f'{J}/js/decor-pieces.js').read()):
        x, y, w, h, ax, ay = map(int, v)
        if classe == 'roseau': W.paste(D.crop((x, y, x + w, y + h)), (x, y))
        if classe in CLASSES: f = f'{S}/sortie/decor-neige/{nom}.png'; bx, by = ANC['decor/' + nom]; W.paste(ouvre(f).crop((bx - ax, by - ay, bx - ax + w, by - ay + h)), (x, y))
    f = f'{J}/assets/climats/decor-neige.webp'; W.save(f, quality=86, alpha_quality=90, method=6); print('decor-neige', W.size, os.path.getsize(f) // 1024, 'Ko'); sys.exit()
from climats_nature import *; import nature
def enneigee(m, bas=.42, haut=.66):
    """la neige tient sur ce qui regarde le ciel"""
    t = m.node_tree; p = t.nodes['Principled BSDF']; av = p.inputs['Base Color'].links[0].from_socket; g = t.nodes.new('ShaderNodeNewGeometry'); z = t.nodes.new('ShaderNodeSeparateXYZ'); L(t, g.outputs['Normal'], z.inputs[0]); a = t.nodes.new('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; L(t, bruit(t, 9, 4).outputs[0], a.inputs[0]); a.inputs[1].default_value = .5; a.inputs[2].default_value = -.25
    b_ = t.nodes.new('ShaderNodeMath'); b_.operation = 'ADD'; L(t, a.outputs[0], b_.inputs[0]); L(t, z.outputs[2], b_.inputs[1]); k = plage(t, b_.outputs[0], bas, haut, 0, 1); n = t.nodes.new('ShaderNodeRGB'); n.outputs[0].default_value = (.88, .91, .96, 1); L(t, mixc(t, k, av, n.outputs[0]), p.inputs['Base Color']); return m
X.roche = enneigee(m_roche('rocheneige', (.200, .195, .190), part=0)); X.nue = X.roche; X.brin = X.sec
k, n = map(int, sys.argv[1].split('/')); sc = eclaire(int(sys.argv[2]) if len(sys.argv) > 2 else 48, 1); os.makedirs(f'{S}/sortie/decor-neige', exist_ok=True); cap = capteur(sc); sc.cycles.use_denoising = False
for i, q_ in enumerate([q_ for q_ in LOTS['decor'] if q_[0] in CLASSES]):
    if i % n != k: continue
    avant = set(bpy.data.objects); piece(*q_); camera_jeu(sc, *{'amas': (260, 200, 110, 150)}.get(q_[0], (150, 110, 62, 84))); sc.render.filepath = f'{S}/sortie/decor-neige/{q_[0]}-{q_[1]}.png'; bpy.ops.render.render(write_still=True)
    for o in set(bpy.data.objects) - avant: bpy.data.objects.remove(o, do_unlink=True)
