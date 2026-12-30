# branche.py : déclare les Boréens dans le jeu (images, noms, couleurs). À lancer une fois toutes leurs images livrées ; s'arrête si une manque.
import re,os,sys
J='/home/user/site-aquarium-calas/jeu/'; S='/tmp/claude-0/s/956083284058/scratchpad/nor/'
U=dict(villager='colon',militia='guerrier',spearman='lancier',archer='archere',crossbowman='haches',horseArcher='elan',scout='renne',knight='ours',champion='berserker',priest='voyante',ram='belier',catapult='catapulte',pavoisier='mur',frondeur='javelots',sapeur='masse',hydra='geant')
B=dict(towncenter='centre-ville',barracks='caserne',archery='archerie',stable='ecurie',siege='atelier-siege',blacksmith='forge',temple='temple',house='maison',mill='moulin',lumbercamp='camp-bucherons',miningcamp='camp-mineurs',farm='ferme',tower='tour-guet',mur='mur',portail='portail',port='port',portSudEst='port-sud-est',portEst='port-est',portNordEst='port-nord-est',portNord='port-nord',portNordOuest='port-nord-ouest',portOuest='port-ouest',portSudOuest='port-sud-ouest',champ='champ',chantierGrand='chantier-grand',chantierPetit='chantier-petit')
essai='essai' in sys.argv
def lire(f): return open(J+f,encoding='utf8').read()
E={}
def change(f,a,b,n=1):
    s=E.get(f) or lire(f); assert s.count(a)>=1,(f,a[:90]); E[f]=s.replace(a,b,n)
def apres(f,a,b): change(f,a,a+b)
nor=lambda t:'nor'+t[0].upper()+t[1:]
M={}
for f in('bat-mesures.txt','remp.txt','port-mesures.txt'):
    if os.path.exists(S+f):
        for m in re.finditer(r"bati\('assets/boreens/([\w-]+)\.webp', [^)]*\)",open(S+f).read()): M[m[1]]=m[0]
manque=[t for t in U.values() if not os.path.exists(J+f'assets/troupes/nor-{t}.json')]+[f'portrait-nor-{t}' for t in U.values() if not os.path.exists(J+f'assets/portrait-nor-{t}.webp')]+[b for b in B.values() if b not in M]+[x for x in('assets/affiches/boreen.webp','assets/affiches/boreen-visage.webp','assets/troupes/attente-boreen.webp','assets/hauteurs-boreens.webp') if not os.path.exists(J+x)]
print('manque :',manque)
if manque and not essai: sys.exit(1)
L=[]
for c,n in B.items():
    b=M.get(n,f"bati('assets/boreens/{n}.webp', 1, 1, 1, 0, 0)")
    L.append(f"      {c}: "+(f"{{ ...{b}, cases: 3 }}," if c.startswith(('champ','chantier')) else f"{{ ...{b}, surDemande: true }}," if c.startswith('port') and c not in('port','portail') else b+','))
    if c=='portail': L.append(f"      remparts: {{ ...{M.get('remparts','bati()')}, surDemande: true, planche: 'boreen' }},")
u=[f"{t}: '{nor(t)}'" for t in U]; bloc="  boreen: {\n    batiments: {\n"+'\n'.join(L)+"\n    },\n    unites: {\n"+'\n'.join('      '+', '.join(u[i:i+4])+',' for i in range(0,16,4))+"\n    },\n  },\n"
s=lire('js/sprites.js'); i=s.index('const IMAGES_CIV = {'); j=s.index('\n};',i)+1; E['js/sprites.js']=s[:j]+bloc+s[j:]
change('js/sprites.js',"mage: (troupe) => txt`${troupe} astréen` }","mage: (troupe) => txt`${troupe} astréen`, boreen: (troupe) => txt`${troupe} boréen` }")
change('js/sprites.js',"  mage: 'assets/troupes/attente-mage.webp',\n","  mage: 'assets/troupes/attente-mage.webp',\n  boreen: 'assets/troupes/attente-boreen.webp',\n")
for l,(a,b) in dict(en=('"{0} astréen": ','  "{0} boréen": "Borean {0}",\n'),es=('"{0} astréen": ','  "{0} boréen": "{0} boreano",\n')).items():
    f=f'js/langues/{l}/partie.js'; s=lire(f); i=s.index(a); k=s.index('\n',i)+1; E[f]=s[:k]+b+s[k:]
p=[f"{nor(t)}: 'nor-{n}'" for t,n in U.items()]; change('js/modele3d.js',"magHydra: 'mage-dragon',\n","magHydra: 'mage-dragon',\n"+'\n'.join('  '+', '.join(p[i:i+4])+',' for i in range(0,16,4))+'\n')
change('js/modele3d.js',"et les Astréens (mages*.py, cavaliers_mages.py, dragon.py) :","les Astréens (mages*.py, cavaliers_mages.py, dragon.py) et les Boréens (boreens*.py, engins_nor.py) :")
change('js/debords.js',"boreen: 'atlantes' };","boreen: 'boreens' };")
s=E['js/debords.js']; E['js/debords.js']=re.sub(r"   // \(les Boréens empruntent[^\n]*","",s)
change('js/devant.js','(solariens|orques|mages)','(solariens|orques|mages|boreens)')
change('js/vue360.js',"mage: 'mages-' }","mage: 'mages-', boreen: 'boreens-' }")
change('js/blason.js',"['atlante', 'solarien', 'orque', 'mage']","['atlante', 'solarien', 'orque', 'mage', 'boreen']")
change('js/config.js',"desc: 'Peuple du grand Nord', enPreparation: true,","desc: 'Peuple du grand Nord',")
change('js/config.js',"    portraits: {},   // (à remplir une fois les fichiers livrés, et listés dans sw.js)\n","    portraits: {\n"+''.join(f"      {t}: 'assets/portrait-nor-{n}.webp',\n" for t,n in U.items())+"    },\n")
change('js/config.js',"  // Les Nordiques. (Nom et images : atelier-blender/boreens-consignes.md. Les noms des navires et des bâtiments sont à confirmer.)\n","  // Les Nordiques. (Leur nom et leurs images : atelier-blender/boreens-consignes.md.)\n")
apres('js/progression-config.js',"nom: 'Gagner avec les Astréens' },\n","      { id: 'gagnerBoreen', genre: 'gagner', civ: 'boreen', nom: 'Gagner avec les Boréens' },\n")
apres('index.html','''<img class="couvercle-capitale" data-civ="mage" src="assets/affiches/mage.webp" alt="" decoding="async">\n''','''      <img class="couvercle-capitale" data-civ="boreen" src="assets/affiches/boreen.webp" alt="" decoding="async">\n''')
apres('css/jeu.css','''  --fond-portrait: radial-gradient(circle at 50% 30%, #a08fc6, #3d2f66);\n  --fond-vignette: radial-gradient(circle at 50% 40%, #8c9a5e, #4d5a33);\n}\n''','''body[data-civ="boreen"], .portrait[data-civ="boreen"] {\n  --fond-portrait: radial-gradient(circle at 50% 30%, #a9c0cc, #3b5264);\n  --fond-vignette: radial-gradient(circle at 50% 40%, #a3b1a8, #566660);\n}\n''')
change('css/royaume.css','body[data-civ="mage"] #start-screen .couvercle-capitale[data-civ="mage"] {','body[data-civ="mage"] #start-screen .couvercle-capitale[data-civ="mage"],\nbody[data-civ="boreen"] #start-screen .couvercle-capitale[data-civ="boreen"] {')
apres('css/royaume.css','#start-screen .option.peuple[data-civ="mage"] { --b-tuile: #60479e; }\n','#start-screen .option.peuple[data-civ="boreen"] { --b-tuile: #4a7f93; }\n')
add=lambda a,b:change('sw.js',a,a+b)
add("  './assets/troupes/attente-mage.webp',\n","  './assets/troupes/attente-boreen.webp',\n")
add("  './assets/portrait-sol-sphinx.webp',\n",''.join(f"  './assets/portrait-nor-{n}.webp',\n" for n in U.values()))
add("  './assets/affiches/solarien-visage.webp',\n","  './assets/affiches/boreen.webp',\n  './assets/affiches/boreen-visage.webp',\n")
for l,x in dict(en='Win as the Boreans',es='Ganar con los Boreanos').items(): f=f'js/langues/{l}/progression.js'; s=lire(f); i=s.index('"Gagner avec les Astréens"'); k=s.index('\n',i)+1; E[f]=s[:k]+f'  "Gagner avec les Boréens": "{x}",\n'+s[k:]
s=E['sw.js']; q=[m for m in re.finditer(r"  '\./assets/mages/[\w-]+\.webp',\n",s)]; k=q[-1].end(); E['sw.js']=s[:k]+''.join(m[0].replace('/mages/','/boreens/') for m in q)+s[k:]
q=re.search(r"  '\./assets/hauteurs-mages\.webp',\n",E['sw.js'])
if q: change('sw.js',q[0],q[0]+q[0].replace('mages','boreens'))
print({f:len(s)-len(lire(f)) for f,s in E.items()})
if not essai:
    for f,s in E.items(): open(J+f,'w',encoding='utf8').write(s)
