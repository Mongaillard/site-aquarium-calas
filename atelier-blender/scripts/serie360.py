# serie360.py [nom nom…] : les troupes en vraie 3D, l'une après l'autre (sans nom : toutes celles que l'atelier sait monter et que le jeu connaît). On peut l'arrêter et la relancer : ce qui est fait n'est pas refait.
#   QUOI=jeu (défaut : la version légère), conserve (le .glb), tout (les deux, avec un seul relevé) ; REFAIRE=1 : même ce qui est fait ; LIMITE=<secondes> : ne commence plus de troupe après ce délai ; ATTENTE=3600 : au-delà, une étape est abandonnée
#   DOSSIER (jeu/assets/vue360) SORTIE (modeles) JOURNAL (serie360/) : <JOURNAL>/journal.txt (une ligne par troupe : temps, poids, facettes, os, écart), <nom>-jeu.txt, <nom>-conserve.txt, et <nom>.png, le contrôle à l'œil contre les planches
#   Après chaque troupe, sa version pour le lointain (vue-360/allege.mjs : `loin` au registre) — MESHOPT=<dossier de meshoptimizer> ; et à la fin du lot les essais du jeu (test/troupes360.test.js, et .mjs si NODE_PATH mène à playwright) — JEU=<dossier jeu où ils sont>
#   Les réglages d'anime360.py et de conserve360.py passent tels quels (FILS, ECH, FACETTES, TEX…). FILS=1 et deux séries sur deux listes vont plus vite que FILS=2 et une seule.
import shutil,sys,os,json,subprocess,time,re,fcntl
ICI=os.path.dirname(os.path.abspath(__file__)); RAC=os.path.dirname(os.path.dirname(ICI)); D=os.path.abspath(os.environ.get('DOSSIER') or f'{RAC}/jeu/assets/vue360'); S=os.path.abspath(os.environ.get('SORTIE') or f'{RAC}/modeles'); J=os.path.abspath(os.environ.get('JOURNAL') or f'{RAC}/serie360'); QUOI=os.environ.get('QUOI','jeu'); REF=bool(int(os.environ.get('REFAIRE','0')))
def toutes():
    """les noms que l'atelier sait monter et dont les planches existent"""
    a_part={'biche','cerf','cochon'}      # (les bêtes : betes360.py)
    r=subprocess.run([sys.executable,'-c',"import sys; sys.path.insert(0,sys.argv[1]); sys.argv=['x']; import mouvements5 as MV, peuples_gestes; print('\\nNOMS '+' '.join(MV.TROUPES))",ICI],capture_output=True,text=True,cwd=ICI); l=re.search(r'^NOMS (.*)$',r.stdout,re.M); assert l,r.stderr[-800:]; p=f'{RAC}/jeu/assets/troupes'; m=[n for n in l[1].split() if os.path.exists(f'{p}/{n}.json')]; return m+sorted({x[:-5] for x in os.listdir(p) if x.endswith('.json')}-set(m)-a_part)
def fait(n,q):
    if q=='conserve': return os.path.exists(f'{S}/{n}.glb')
    try: r=json.load(open(f'{D}/modeles.json')).get(n)
    except Exception: r=None
    return bool(r and r.get('troupe') and 'poids' in r and all(os.path.exists(f'{D}/{n}{x}') for x in('.bin','-gestes.bin','.webp')))
def lointain(n):
    """la version légère pour le lointain. Le registre est réécrit : sous le même verrou qu'anime360.py, que deux séries de front ne s'effacent pas"""
    m=os.environ.get('MESHOPT') or f'{RAC}/node_modules/meshoptimizer'
    if not os.path.exists(f'{m}/index.js'): return note('      pas de version lointaine :',m,"n'existe pas (MESHOPT)")
    with open(f'{D}/.verrou','w') as v: fcntl.flock(v,fcntl.LOCK_EX); c=subprocess.run(['node',f'{RAC}/atelier-blender/vue-360/allege.mjs',D,n],capture_output=True,text=True,env=dict(os.environ,MESHOPT=m))
    note('      loin :',(c.stdout.strip().splitlines() or [c.stderr.strip()[-200:] or 'rien'])[-1])
def controles():
    """les essais du jeu sur ce que la série vient d'écrire"""
    t=os.environ.get('JEU') or f'{RAC}/jeu'
    for f in('troupes360.test.js','troupes360.test.mjs'):
        if not os.path.exists(f'{t}/test/{f}') or f.endswith('mjs') and not os.environ.get('NODE_PATH'): note('essai',f,': pas lancé (JEU, NODE_PATH)'); continue
        c=subprocess.run(['node',f'test/{f}'],capture_output=True,text=True,cwd=t,env=dict(os.environ,MODELES=D)); open(f'{J}/{f}.txt','w').write(c.stdout+c.stderr); note('essai',f,':','réussi' if c.returncode==0 else 'ÉCHEC',*[l.strip()[:300] for l in c.stdout.splitlines() if 'FAIL' in l][:8])
def relit(n):
    """le .glb rouvert dans un Blender vide, comme chez n'importe qui, et photographié ; illisible, il est mis de côté pour que la série le refasse"""
    f=f'{S}/{n}.glb'; c=subprocess.run([sys.executable,f'{ICI}/verifie_glb.py',f,f'{J}/{n}-glb.png'],capture_output=True,text=True,cwd=ICI); ok=c.returncode==0 and 'FINI' in c.stdout
    if not ok: os.replace(f,f+'-illisible')
    note('      relu :' if ok else 'RATÉ   relecture',n,*([l[4:].strip()[:260] for l in c.stdout.splitlines() if l.startswith('GLB')] if ok else [c.stderr.strip()[-200:]])); return ok
def note(*a): t=time.strftime('%H:%M:%S ')+' '.join(map(str,a)); print(t,flush=True); open(f'{J}/journal.txt','a').write(t+'\n')
def lance(n,q,releve):
    t=time.time(); f=f'{J}/{n}-{q}.txt'; env=dict(os.environ,RELEVE=releve,DOSSIER=D,SORTIE=S); env.setdefault('OMP_NUM_THREADS',env.get('FILS','2'))
    try: c=subprocess.run([sys.executable,f'{ICI}/{dict(jeu="anime360",conserve="conserve360")[q]}.py',n],stdout=open(f,'w'),stderr=subprocess.STDOUT,env=env,cwd=ICI,timeout=int(os.environ.get('ATTENTE','3600'))).returncode
    except subprocess.TimeoutExpired: c='trop long'
    x=open(f,errors='replace').read(); l=re.findall(r'^360 +\d+s ((?:ÉCRIT|FINI|CONSERVÉ|écart moyen).*)$',x,re.M); ok=fait(n,q) and c==0; note('fait ' if ok else 'RATÉ ',q,n,f'{time.time()-t:.0f} s',' | '.join(l) if ok else (re.findall(r'^\w*(?:Error|Exception)\b.*$',x,re.M) or [f'code {c}'])[-1][:200]); return ok
if __name__=='__main__':
    os.makedirs(J,exist_ok=True); noms=sys.argv[1:] or toutes(); Q=['jeu','conserve'] if QUOI=='tout' else [QUOI]; t0=time.time(); bilan=[0,0]; note('--- série',QUOI,len(noms),'troupes')
    for n in noms:
        a=[q for q in Q if REF or not fait(n,q)]
        if not a: continue
        if time.time()-t0>float(os.environ.get('LIMITE','1e9')): note('--- le temps est écoulé'); break
        r=f'{J}/releve-{n}'
        for q in a: ok=lance(n,q,r); ok=ok and (q!='conserve' or relit(n)); bilan[not ok]+=1
        [os.remove(r+x) for x in('.pkl','.blend','.blend1') if os.path.exists(r+x)]      # (un relevé pèse 100 à 300 Mo)
        if 'jeu' in a and fait(n,'jeu'):
            os.makedirs(f'{J}/brut',exist_ok=True); shutil.copy(f'{D}/{n}.webp',f'{J}/brut/{n}.webp')      # (la peinture telle qu'elle sort de la cuisson : une retouche se reprend d'elle, jamais d'une image déjà retouchée)
            c=subprocess.run([sys.executable,f'{ICI}/couleurs360.py',n],capture_output=True,text=True,env=dict(os.environ,DOSSIER=D),cwd=ICI); note('      couleurs des planches :',c.stdout.strip() or c.stderr.strip()[-200:])      # (le bronze, l'acier, le cuir, délavés par la cuisson, reprennent ceux du jeu)
            lointain(n)
            c=subprocess.run([sys.executable,f'{ICI}/compare360.py',n,'',f'{J}/{n}.png'],capture_output=True,text=True,env={'ZOOM':'2',**os.environ,'DOSSIER':D},cwd=ICI); note('     ',c.stdout.strip() or c.stderr.strip()[-200:])
    if QUOI!='conserve': controles()
    note('--- fini :',bilan[0],'réussies,',bilan[1],'ratées, en',round((time.time()-t0)/60),'min')
