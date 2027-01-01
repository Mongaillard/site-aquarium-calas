# branche_samourais.py : déclare les Kazéens (les samouraïs) dans le jeu. À lancer une fois toutes leurs images livrées ; s'arrête si une manque.
# (« essai » : dit ce qui manque et n'écrit rien ; « quand-meme » : écrit malgré tout — sur une copie, avec JEU=…/)
# Leurs règles, leurs noms et leurs textes sont déjà dans le jeu (js/config.js, CIVILISATIONS.samourai) ; ici, leurs images, leur fiche, l'accueil et les essais.
import re,os,sys
ICI=os.path.dirname(os.path.abspath(__file__)); J=os.environ.get('JEU') or os.path.join(ICI,'../jeu/'); S=os.environ.get('MESURES') or os.path.join(ICI,'mesures/')
U=dict(villager='paysanne',militia='samourai',spearman='lancier',archer='archere',crossbowman='arquebusier',horseArcher='archere-montee',scout='renard',knight='cavalier',champion='general',priest='pretresse',ram='belier',catapult='catapulte',pavoisier='pavois',frondeur='ninja',sapeur='colosse',hydra='dragon')
N=dict(bateauPeche='barque',trireme='jonque',grandNavire='chateau-flottant'); T=U|N
B=dict(towncenter='centre-ville',barracks='caserne',archery='archerie',stable='ecurie',siege='atelier-siege',blacksmith='forge',temple='temple',house='maison',mill='moulin',lumbercamp='camp-bucherons',miningcamp='camp-mineurs',farm='ferme',tower='tour-guet',mur='mur',portail='portail',port='port',portSudEst='port-sud-est',portEst='port-est',portNordEst='port-nord-est',portNord='port-nord',portNordOuest='port-nord-ouest',portOuest='port-ouest',portSudOuest='port-sud-ouest',champ='champ',chantierGrand='chantier-grand',chantierPetit='chantier-petit')
essai='essai' in sys.argv
def lire(f): return open(J+f,encoding='utf8').read()
E={}
def change(f,a,b,n=1):
    s=E.get(f) or lire(f); assert s.count(a)>=1,(f,a[:90]); E[f]=s.replace(a,b,n)
def apres(f,a,b): change(f,a,a+b)
def ligne_apres(f,a,b):
    s=E.get(f) or lire(f); assert a in s,(f,a[:90]); i=s.index(a); k=s.index('\n',i)+1; E[f]=s[:k]+b+s[k:]
sam=lambda t:'sam'+t[0].upper()+t[1:]
M={}
for f in sorted(os.listdir(S)):
    if f.endswith('.txt'):
        for m in re.finditer(r"bati\('assets/samourais/([\w-]+)\.webp', [^)]*\)",open(S+f,encoding='utf8').read()): M[m[1]]=m[0]
la=lambda f:os.path.exists(J+f)
manque=[t for t in T.values() if not la(f'assets/troupes/sam-{t}.json')]+[f'portrait-sam-{t}' for t in T.values() if not la(f'assets/portrait-sam-{t}.webp')]+[b for b in B.values() if b not in M or not la(f'assets/samourais/{b}.webp')]
manque+=[x for x in('assets/affiches/samourai.webp','assets/affiches/samourai-visage.webp','assets/troupes/attente-samourai.webp','assets/hauteurs-samourais.webp','assets/samourais/remparts.webp') if not la(x)]+([] if 'remparts' in M else ['mesure des remparts'])
print('manque :',manque)
if manque and not essai and 'quand-meme' not in sys.argv: sys.exit(1)
# les images : bâtiments, troupes, silhouettes d'attente
L=[]
for c,n in B.items():
    b=M.get(n,f"bati('assets/samourais/{n}.webp', 1, 1, 1, 0, 0)")
    L.append(f"      {c}: "+(f"{{ ...{b}, cases: 3 }}," if c.startswith(('champ','chantier')) else f"{{ ...{b}, surDemande: true }}," if c.startswith('port') and c not in('port','portail') else b+','))
    if c=='portail': L.append(f"      remparts: {{ ...{M.get('remparts','bati()')}, surDemande: true, planche: 'samourai' }},")
u=[f"{t}: '{sam(t)}'" for t in T]; bloc="  samourai: {\n    // Leurs bannières ont le bleu profond de l’indigo : tourné tel quel, il donnait un bordeaux.\n    recolorage: { teinte: [200, 255], vers: 0, satMin: 0.32, saturer: 1.5 },\n    batiments: {\n"+'\n'.join(L)+"\n    },\n    unites: {\n"+'\n'.join('      '+', '.join(u[i:i+4])+',' for i in range(0,19,4))+"\n    },\n  },\n"
s=lire('js/sprites.js'); i=s.index('const IMAGES_CIV = {'); j=s.index('\n};',i)+1; E['js/sprites.js']=s[:j]+bloc+s[j:]
change('js/sprites.js',"mort: (troupe) => txt`${troupe} des Sans-Repos` }","mort: (troupe) => txt`${troupe} des Sans-Repos`, samourai: (troupe) => txt`${troupe} kazéen` }")
apres('js/sprites.js',"  mort: 'assets/troupes/attente-mort.webp',\n","  samourai: 'assets/troupes/attente-samourai.webp',\n")
ligne_apres('js/langues/en/partie.js','"{0} des Sans-Repos": ','  "{0} kazéen": "Kazean {0}",\n'); ligne_apres('js/langues/es/partie.js','"{0} des Sans-Repos": ','  "{0} kazéen": "{0} kaceano",\n')
p=[f"{sam(t)}: 'sam-{n}'" for t,n in T.items()]; ligne_apres('js/modele3d.js',"morGrandNavire: 'mor-vaisseau'",''.join('  '+', '.join(p[i:i+4])+',\n' for i in range(0,19,4)))
change('js/modele3d.js',"boreens*.py, engins_nor.py) et les Sans-Repos (morts*.py) :","boreens*.py, engins_nor.py), les Sans-Repos (morts*.py) et les Kazéens (samourais*.py) :")
s=lire('js/debords.js'); s=s.replace("samourai: 'atlantes'","samourai: 'samourais'"); E['js/debords.js']=re.sub(r" *// \(les Kazéens empruntent[^\n]*","",s)
change('js/devant.js','boreens|morts)','boreens|morts|samourais)')
change('js/vue360.js',"grandNavire: 'mor-vaisseau' }","grandNavire: 'mor-vaisseau' }, samourai: { bateauPeche: 'sam-barque', trireme: 'sam-jonque', grandNavire: 'sam-chateau-flottant' }")
if '\n  samourai: {' not in lire('js/remparts-planche.js') and os.path.exists(S+'remparts-planche-samourai.txt'): ligne_apres('js/remparts-planche.js','  mort: {',open(S+'remparts-planche-samourai.txt',encoding='utf8').read().rstrip().rstrip(',')+',\n')
change('js/blason.js',"'boreen', 'mort']","'boreen', 'mort', 'samourai']")
s=lire('js/config.js'); i=s.index("id: 'samourai', name: 'Kazéens'"); assert ', enPreparation: true,' in s[i:i+120]; s=s[:i]+s[i:].replace(', enPreparation: true,',',',1)
a="    portraits: {},   // (à remplir une fois les fichiers livrés, et listés dans sw.js)\n"; k=s.index(a,i); E['js/config.js']=s[:k]+"    portraits: {\n"+''.join(f"      {t}: 'assets/portrait-sam-{n}.webp',\n" for t,n in T.items())+"    },\n"+s[k+len(a):]
# l'accueil et les missions
ligne_apres('js/progression-config.js',"nom: 'Gagner avec les Sans-Repos' }","      { id: 'gagnerSamourai', genre: 'gagner', civ: 'samourai', nom: 'Gagner avec les Kazéens' },\n")
for l,x in dict(en='Win as the Kazeans',es='Ganar con los Kaceanos').items(): ligne_apres(f'js/langues/{l}/progression.js','"Gagner avec les Sans-Repos"',f'  "Gagner avec les Kazéens": "{x}",\n')
ligne_apres('index.html','data-civ="mort" src="assets/affiches/mort.webp"','      <img class="couvercle-capitale" data-civ="samourai" src="assets/affiches/samourai.webp" alt="" decoding="async">\n')
s=lire('css/jeu.css'); i=s.index('body[data-civ="mort"], .portrait'); k=s.index('}\n',i)+2; E['css/jeu.css']=s[:k]+'body[data-civ="samourai"], .portrait[data-civ="samourai"] {\n  --fond-portrait: radial-gradient(circle at 50% 30%, #e2aeb4, #5a2430);\n  --fond-vignette: radial-gradient(circle at 50% 40%, #d8b9b6, #7d5553);\n}\n'+s[k:]
change('css/royaume.css','body[data-civ="mort"] #start-screen .couvercle-capitale[data-civ="mort"] {','body[data-civ="mort"] #start-screen .couvercle-capitale[data-civ="mort"],\nbody[data-civ="samourai"] #start-screen .couvercle-capitale[data-civ="samourai"] {')
ligne_apres('css/royaume.css','#start-screen .option.peuple[data-civ="mort"]','#start-screen .option.peuple[data-civ="samourai"] { --b-tuile: #8e3a44; }\n')
# ce que l'application garde hors ligne : l'indispensable d'abord, les planches ensuite (PLUS_TARD), à la suite de celles des autres peuples
ligne_apres('sw.js',"'./assets/troupes/attente-mort.webp'","  './assets/troupes/attente-samourai.webp',\n")
ligne_apres('sw.js',"'./assets/portrait-mor-vaisseau.webp'",''.join(f"  './assets/portrait-sam-{n}.webp',\n" for n in T.values()))
ligne_apres('sw.js',"'./assets/affiches/mort-visage.webp'","  './assets/affiches/samourai.webp',\n  './assets/affiches/samourai-visage.webp',\n")
s=E['sw.js']; q=[m for m in re.finditer(r"  '\./assets/morts/[\w-]+\.webp',\n",s)]; k=q[-1].end(); E['sw.js']=s[:k]+''.join(m[0].replace('/morts/','/samourais/') for m in q)+s[k:]
s=E['sw.js']; q=[m for m in re.finditer(r"  '\./assets/teintures/\w+-mort\.webp',\n",s)]; k=q[-1].end(); E['sw.js']=s[:k]+''.join(m[0].replace('-mort.','-samourai.') for m in q)+s[k:]
ligne_apres('sw.js',"'./assets/hauteurs-morts.webp'","  './assets/hauteurs-samourais.webp',\n")
def troupes_plus_tard(avant,apres):
    s=E['sw.js']; i=s.index('const PLUS_TARD = ['); k=[m.end() for m in re.finditer(rf"  '\./assets/troupes/{avant}-[\w-]+\.(?:json|webp)',\n",s) if m.start()>i][-1]
    l=sorted((f for f in os.listdir(J+'assets/troupes') if f.startswith(apres+'-')),key=lambda f:(not f.endswith('.json'),f)); noms=sorted((f[:-5] for f in l if f.endswith('.json')),key=len,reverse=True)
    de=lambda f:next(n for n in noms if f.startswith((n+'-',n+'.'))); l.sort(key=lambda f:(de(f),not f.endswith('.json'),f)); E['sw.js']=s[:k]+''.join(f"  './assets/troupes/{f}',\n" for f in l)+s[k:]
troupes_plus_tard('mor','sam')
change('sw.js','des Boréens et des Sans-Repos et les paysages (PLUS_TARD, plus bas) : quatre-vingts troupes','des Boréens, des Sans-Repos et des Kazéens et les paysages (PLUS_TARD, plus bas) : quatre-vingt-seize troupes')
# la fiche du Dragon à la perle, dans les trois langues
G=[("Un long dragon qui encaisse comme une escouade ; son feu brûle tous les ennemis alignés devant lui, jusqu’à 4 cases.","A long dragon that soaks up damage like a squad; its fire burns every enemy lined up in front of it, up to 4 tiles away.","Un largo dragón que aguanta como un escuadrón; su fuego quema a todos los enemigos alineados frente a él, hasta 4 casillas."),
 ("Les colonnes qui arrivent de face, et les engins derrière leur escorte.","Columns coming head-on, and siege engines behind their escort.","A las columnas que llegan de frente y a las máquinas de asedio tras su escolta."),
 ("Les {knight:p} qui le prennent de côté, et les tireurs bien écartés les uns des autres.","{knight:p} that hit it from the side, and ranged troops spread well apart.","A los {knight:p} que lo atacan de lado y a los tiradores bien separados entre sí."),
 ("Garde-le un pas derrière tes {militia:p} : ils retiennent l’ennemi, il brûle toute sa ligne. Il occupe 3 places.","Keep it a step behind your {militia:p}: they hold the enemy, it burns the whole line. It takes 3 population slots.","Tenlo un paso detrás de tus {militia:p}: ellos frenan la línea y él la quema de un soplo. Ocupa 3 plazas de población.")]
s=lire('js/fiches-troupes.js'); i=s.index("  mort: {\n    hydra: {"); k=s.index("\n    },\n  },\n",i)+len("\n    },\n  },\n"); E['js/fiches-troupes.js']=s[:k]+"  samourai: {\n    hydra: {\n"+''.join(f"      {c}: '{g[0]}',\n" for c,g in zip(('role','bat','craint','conseil'),G))+"    },\n  },\n"+s[k:]
for n,l in enumerate(('en','es')): ligne_apres(f'js/langues/{l}/fiches.js','"Envoie-le au plus fort de la mêlée : même abattu',''.join(f'  "{g[0]}": "{g[n+1]}",\n' for g in G))
change('js/fiches-troupes.js',"laisse sortir des squelettes.\n","laisse sortir des squelettes ; le Dragon à la perle brûle toute une ligne.\n")
# la page à partager, les vignettes de teinture (leur fer noir et leur or changent comme chez les Atlantes)
change('outils/artefact.mjs','l’un des six peuples','l’un des sept peuples'); change('outils/artefact.mjs','boreens|morts','boreens|morts|samourais',9)
change('outils/origines-teintures.py',"('mort','mor-soldat')","('mort','mor-soldat'),('samourai','sam-samourai')"); change('outils/vignettes-teintures.py',"('mort', 'morMilitia')","('mort', 'morMilitia'), ('samourai', 'samMilitia')")
# la fiche App Store (4000 signes au plus)
F='magasin/fiche/'
change(F+'fr.md','SIX PEUPLES','SEPT PEUPLES'); change(F+'fr.md','Six peuples, six façons de jouer','Sept peuples, sept façons de jouer')
apres(F+'fr.md',"spectres et Dragon d’os.\n","• Les Kazéens, samouraïs des cerisiers : le premier coup de sabre décide, un long dragon le suit.\n")
apres(F+'fr.md',"les morts sortent de terre où vous touchez.\n","• Le Vent des pétales des Kazéens : des flèches s’y perdent, vos sabres y frappent plus fort.\n")
change(F+'en.md','SIX PEOPLES','SEVEN PEOPLES'); change(F+'en.md','Six peoples, six ways to play','Seven peoples, seven ways to play')
apres(F+'en.md',"specters and the Bone Dragon.\n","• The Kazeans, samurai of the cherry trees: the first strike decides, and a long dragon follows.\n")
apres(F+'en.md',"the dead climb out of the ground where you tap.\n","• The Petal Wind of the Kazeans: arrows get lost in it, and your swords strike harder.\n")
change(F+'es.md','SEIS PUEBLOS','SIETE PUEBLOS'); change(F+'es.md','Seis pueblos, seis formas de jugar','Siete pueblos, siete formas de jugar')
apres(F+'es.md',"espectros y el Dragón de hueso.\n","• Los Kaceanos, samuráis de los cerezos: el primer golpe decide, y un largo dragón lo sigue.\n")
apres(F+'es.md',"los muertos salen de la tierra donde tocas.\n","• El Viento de pétalos de los Kaceanos: las flechas se pierden en él y tus sables golpean más fuerte.\n")
COUPE=dict(fr=("• Dressez des tours de guet dans la ligne.\n","• Gardez vos armées en groupes et rappelez-les d’un toucher.\n","• Des collections, un blason à composer, des couleurs pour votre armée.\n"," : tous les âges ouverts, des réserves pleines"),
 en=(", and hold fast when the rams close in","• Collections, a coat of arms to design, colors for your army.\n"),
 es=("• Edificios y soldados esculpidos uno a uno.\n","• Levanta torres de vigilancia en la línea.\n","• Colecciones, un escudo que componer, colores para tu ejército.\n","• Guarda tus ejércitos en grupos y recupéralos con un toque.\n"))      # (la place de la septième ligne : ces détails-là se voient en jouant)
change(F+'en.md','• Forests, lakes and coasts, herds of deer to hunt','• Herds of deer to hunt')
for l,x in COUPE.items():
    for a in x: change(F+l+'.md',a,'')
trop=[]
for l in('fr','en','es'):
    d=re.search(r'## Description.*?```\n(.*?)\n```',E[F+l+'.md'],re.S)[1]; print('fiche',l,len(d)); len(d)>4000 and trop.append(l)
assert not trop or 'quand-meme' in sys.argv or essai,trop
change(F+'reponses.md','un des six peuples est','un des sept peuples est')
change('README.md','**Six civilisations.** Les','**Sept civilisations.** Les'); change('README.md','fourrures, drakkars) et les **Sans-Repos**','fourrures, drakkars), les **Sans-Repos**')
change('README.md','pierres tombales, feux verts). Une civilisation','pierres tombales, feux verts) et les **Kazéens** (des samouraïs : châteaux aux toits relevés,\ncerisiers, jonques, un long dragon à la perle). Une civilisation')
change('README.md','les Boréens et les Sans-Repos ont tout à eux','les Boréens, les Sans-Repos et les Kazéens ont tout à eux'); change('README.md','le **Dragon d’os**)','le **Dragon d’os**, le **Dragon à la perle**)')
# les essais
TT="'boreen', 'mort']"; NT="'boreen', 'mort', 'samourai']"
change('test/da-troupes.test.js',"Boréens et Sans-Repos : seize","Boréens, Sans-Repos et Kazéens : seize"); change('test/da-troupes.test.js',TT,NT,9); change('test/da-troupes.test.js','.size === 80','.size === 96'); change('test/da-troupes.test.js','des six peuples','des sept peuples')
change('test/langues-fiches.test.js',"TROUPES.length + 5","TROUPES.length + 6"); change('test/langues-fiches.test.js',TT,NT)
change('test/debords.test.js',TT,NT,9); change('test/debords.test.js',"les six peuples y sont","les sept peuples y sont")
change('test/devant.test.js','des six peuples','des sept peuples'); change('test/da-desert.test.js','/orques|mages|boreens/','/orques|mages|boreens|samourais/',9)
change('test/boreens.test.js',"'atlante,solarien,orque,mage,boreen,mort'","'atlante,solarien,orque,mage,boreen,mort,samourai'")
change('test/da-desert.test.js','accord && lus === 78','accord && lus === 91'); change('test/simulation.test.js','faites.length === 109','faites.length === 128')
change('test/reglages-integration.test.js','les sept planches d’attente','les huit planches d’attente'); change('test/reglages-integration.test.js','planches.length === 7 &&','planches.length === 8 &&')
change('test/tour.test.js',"'boreens-remparts', 'morts-remparts']","'boreens-remparts', 'morts-remparts', 'samourais-remparts']")
change('test/kazeens.test.js',"check('en préparation, l’accueil ne le propose pas ; une partie peut le jouer', K.enPreparation === true && !peuplesOfferts().includes(K));","check('l’accueil le propose, et chacune de ses troupes a son portrait', !K.enPreparation && peuplesOfferts().includes(K) && Object.keys(K.portraits).length === 19);")
print({f:len(s)-len(lire(f)) for f,s in E.items()})
if not essai:
    for f,s in E.items(): open(J+f,'w',encoding='utf8').write(s)
