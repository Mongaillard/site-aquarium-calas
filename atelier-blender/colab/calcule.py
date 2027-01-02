#!/usr/bin/env python3
"""calcule.py : les longs calculs de l'atelier, sur une machine de Google Colab (ou toute machine Linux neuve).

    python3 calcule.py [dossier de sortie] [travail ...]

Prépare la machine (Blender en module Python, corps humain CC0, os sculptés), puis fait un à un les travaux de travaux.txt,
FILS à la fois, sur la carte graphique s'il y en a une. Chaque travail fini est rangé dans <sortie>/<travail>.tgz (chemins depuis la
racine du dépôt) : relancé, il reprend où il s'était arrêté. <sortie>/journal.txt dit où il en est.

Travaux : troupe:<nom>  portrait:<nom>  batiment:<peuple>/<nom>  remparts:<peuple>  maquette:<peuple>/<nom>[:texture[:rayons]]  navire:<nom>:<geste propre>  tour:<nom>[:<vues par tour>[:<rayons>]]
"""
import glob, os, shutil, subprocess as sp, sys, tarfile, time
from concurrent.futures import ThreadPoolExecutor
from threading import Lock
from queue import Queue
ICI = os.path.dirname(os.path.abspath(__file__)); ATELIER = os.path.dirname(ICI); DEPOT = os.path.dirname(ATELIER); SCRIPTS = f'{ATELIER}/scripts'
OUTILS = os.environ.get('OUTILS', '/content/outils'); FILS = int(os.environ.get('FILS', '2'))
SORTIE = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '/content/sortie'); os.makedirs(SORTIE, exist_ok=True)
verrou = Lock(); debut = time.time()
cartes = Queue(); [cartes.put(i % int(os.environ.get('CARTES', '1'))) for i in range(FILS)]      # plusieurs cartes graphiques : chaque travail en prend une

def dit(*a):
    l = f"{time.strftime('%H:%M:%S')} " + ' '.join(map(str, a))
    with verrou:
        print(l, flush=True); open(f'{SORTIE}/journal.txt', 'a').write(l + '\n')

def sh(c, dossier=SCRIPTS, journal=None, **env):
    j = open(journal, 'a') if journal else sp.DEVNULL
    return sp.run(['bash', '-c', c], cwd=dossier, stdout=j, stderr=sp.STDOUT, env={**os.environ, **{k: str(v) for k, v in env.items()}}).returncode

def python():
    """le Python qui a Blender (bpy veut 3.13) : PY s'il est donné, sinon un environnement à part"""
    if os.environ.get('PY'): return os.environ['PY']
    py = f'{OUTILS}/bl/bin/python'
    if not os.path.exists(f'{OUTILS}/pret'):
        os.makedirs(OUTILS, exist_ok=True); j = f'{OUTILS}/installation.txt'; dit('installation de Blender…')
        sh('apt-get -qq update; apt-get -qq install -y libxi6 libxxf86vm1 libxfixes3 libxrender1 libsm6 libice6 libxkbcommon0 libgl1 libegl1 webp ffmpeg', OUTILS, j)
        if sh(f'(command -v uv || pip install -q uv) && uv venv -q --python 3.13 bl && uv pip install -q --python bl/bin/python bpy==5.3.1 pillow numpy scipy scikit-image', OUTILS, j):
            print(open(j).read()[-3000:]); sys.exit('Blender ne s\'installe pas')
        open(f'{OUTILS}/pret', 'w').close()
    return py

def prepare():
    """ce que le dépôt ne garde pas, parce que cela se télécharge ou se recalcule"""
    os.makedirs(f'{DEPOT}/jeu/assets/troupes', exist_ok=True)
    if not os.path.exists(f'{ATELIER}/src/mpfb2/3dobjs/base.obj'):
        dit('corps humain (MakeHuman, CC0)…'); os.makedirs(f'{ATELIER}/src', exist_ok=True); t = f'{ATELIER}/src/anny'
        sh(f'{sys.executable} -m pip download -q anny==0.6.2 --no-deps -d {t} && cd {t} && for f in *.whl *.tar.gz *.zip; do [ -e "$f" ] && {sys.executable} -c "import shutil,sys; shutil.unpack_archive(sys.argv[1],\'.\',\'zip\' if sys.argv[1].endswith((\'whl\',\'zip\')) else None)" "$f"; done')
        d = next((x for x in glob.glob(f'{t}/**/data/mpfb2', recursive=True)), None)
        if not d: sys.exit('mpfb2 introuvable dans anny')
        shutil.move(d, f'{ATELIER}/src/mpfb2'); shutil.rmtree(t, ignore_errors=True)
    P = f'{ATELIER}/perso'; os.makedirs(P, exist_ok=True)
    for f, c in (('cheval.npz', 'cheval_corps.py'), ('os-crane.npz', 'ossements.py crane'), ('os-corps-jeu.npz', 'morts.py jeu'), ('os-corps.npz', 'morts.py portrait'), ('os-cheval-jeu.npz', 'cheval_os.py jeu'), ('os-cheval.npz', 'cheval_os.py portrait'),
                 ('os-bat.npz', 'morts_outils.py os'), ('os-bat2.npz', 'morts_bat2.py os')):
        if not os.path.exists(f'{P}/{f}'):
            t = time.time(); r = sh(f'{PY} {c}', journal=f'{SORTIE}/preparation.txt'); dit('os', f, 'ÉCHEC' if r or not os.path.exists(f'{P}/{f}') else 'fait', round(time.time() - t), 's')

def travail(q):
    """(commandes, fichiers à garder)"""
    g, _, n = q.partition(':'); A = 'atelier-blender'
    if g == 'troupe': return [f'bash rendu_peuples.sh {n}', f'bash monte_peuples.sh {n}', f'test -e ../sortie/finis/troupe-{n}'], [f'jeu/assets/troupes/{n}.json', f'jeu/assets/troupes/{n}-*.webp', f'{A}/sortie/troupes/{n}/repos_[01]_00.png']
    if g == 'portrait': return [f'{PY} portrait.py {n} ../sortie/portraits/{n.split("-")[0]} 64'], [f'{A}/sortie/portraits/*/portrait-{n}.png']
    if g == 'affiche': return [f'AFFICHE=1.35 TAILLE=900 {PY} portrait.py {n} ../sortie/affiches 64'], [f'{A}/sortie/affiches/portrait-{n}*.png']
    if g == 'tour':      # le personnage photographié tout autour (tournette.py) ; un seul Blender par personnage : la scène ne se monte qu'une fois
        n, *r = n.split(':'); v, e = (r + ['48', '96'][len(r):])[:2]
        return [f'N={v} ECH={e} TAILLE=1000 FILS=2 {PY} tournette.py {n} ../sortie/tours toutes'], [f'{A}/sortie/tours/{n}-??.png']
    if g == 'batiment': return [f'NET=1 {PY} batiments.py {n} 96 3 2'], [f'{A}/sortie/batiments/{n}.png', f'{A}/sortie/batiments/{n}-equipe.png', f'{A}/sortie/batiments/plans.json']
    if g == 'remparts': return [f'{PY} remparts.py {n} 2 64'], [f'{A}/sortie/remparts/*/*']
    if g == 'navire':
        n, x = n.split(':'); v = '0.1.2.3.4'; h = '0h.1h.2h.3h'; k = f'{PY} navires.py {n}'
        return [f'ECH=14 {k} rendu "marche:{v};repos:{v};{x}:{v}"', f'ECH=14 {k} rendu "marche:{h}"', f'{k} reflet marche {v}', f'{k} reflet marche {h}', f'{k} ombre', f'VIRAGE=1 {k} ombre'], [f'{A}/sortie/troupes/{n}/*', f'{A}/sortie/ombres/{n}*']
    if g == 'maquette':
        n, *r = n.split(':'); t, e = (r + ['1536', '16'][len(r):])[:2]
        return [f'{PY} maquette.py {n} {t} {e} 2'], [f'{A}/sortie/maquettes/{n}.npz', f'{A}/sortie/maquettes/{n}.png', f'{A}/sortie/maquettes/{n}-ombre.png']
    raise ValueError(q)

def fait(q):
    nom = q.replace(':', '-').replace('/', '-'); f = f'{SORTIE}/{nom}.tgz'
    if os.path.exists(f): return
    t = time.time(); j = f'{SORTIE}/{nom}.txt'; open(j, 'w').close(); g = cartes.get(); e = {'CUDA_VISIBLE_DEVICES': g} if os.environ.get('CARTES') else {}
    try:
        C, G = travail(q)
        for c in C:
            if sh(c, journal=j, **e): raise RuntimeError(c)
        L = sorted({x for g in G for x in glob.glob(f'{DEPOT}/{g}')})
        if not L: raise RuntimeError('aucun fichier')
        with tarfile.open(f + '.tmp', 'w:gz') as a: [a.add(x, os.path.relpath(x, DEPOT)) for x in L]
        os.replace(f + '.tmp', f); os.remove(j); dit('FINI', q, round(time.time() - t), 's', round(os.path.getsize(f) / 1e6, 1), 'Mo')
    except Exception as x: dit('ÉCHEC', q, x, '|', open(j).read()[-300:].replace('\n', ' '))
    finally: cartes.put(g)

if __name__ == '__main__':
    PY = python(); os.environ.update(PY=PY, JOURNAL=f'{SORTIE}/troupes.txt', COEURS=os.environ.get('COEURS', '1'))
    if sp.run('nvidia-smi', shell=True, stdout=sp.DEVNULL, stderr=sp.DEVNULL).returncode == 0: os.environ['CARTE'] = '1'
    dit('carte graphique' if os.environ.get('CARTE') == '1' else 'pas de carte graphique', '·', os.cpu_count(), 'cœurs')
    prepare(); L = sys.argv[2:] or [l.split('#')[0].strip() for l in open(f'{ICI}/travaux.txt')]; L = [l for l in L if l]; dit(len(L), 'travaux')
    with ThreadPoolExecutor(FILS) as e: list(e.map(fait, L))
    dit('TERMINÉ en', round((time.time() - debut) / 60), 'min')
