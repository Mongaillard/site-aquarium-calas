# branche.py : déclare les Boréens dans le jeu (images, noms, couleurs). À lancer une fois toutes leurs images livrées ; s'arrête si une manque.
import re,os,sys
J=os.environ.get('JEU') or os.path.join(os.path.dirname(os.path.abspath(__file__)),'../jeu/'); S=os.path.join(os.path.dirname(os.path.abspath(__file__)),'mesures/')
U=dict(villager='colon',militia='guerrier',spearman='lancier',archer='archere',crossbowman='haches',horseArcher='elan',scout='renne',knight='ours',champion='berserker',priest='voyante',ram='belier',catapult='catapulte',pavoisier='mur',frondeur='javelots',sapeur='masse',hydra='geant')
N=dict(bateauPeche='barque',trireme='drakkar',grandNavire='grand-drakkar'); T=U|N   # leur flotte : les mêmes trois rôles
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
manque=[t for t in T.values() if not os.path.exists(J+f'assets/troupes/nor-{t}.json')]+[f'portrait-nor-{t}' for t in T.values() if not os.path.exists(J+f'assets/portrait-nor-{t}.webp')]+[b for b in B.values() if b not in M]+[x for x in('assets/affiches/boreen.webp','assets/affiches/boreen-visage.webp','assets/troupes/attente-boreen.webp','assets/hauteurs-boreens.webp') if not os.path.exists(J+x)]
print('manque :',manque)
if manque and not essai and 'quand-meme' not in sys.argv: sys.exit(1)
L=[]
for c,n in B.items():
    b=M.get(n,f"bati('assets/boreens/{n}.webp', 1, 1, 1, 0, 0)")
    L.append(f"      {c}: "+(f"{{ ...{b}, cases: 3 }}," if c.startswith(('champ','chantier')) else f"{{ ...{b}, surDemande: true }}," if c.startswith('port') and c not in('port','portail') else b+','))
    if c=='portail': L.append(f"      remparts: {{ ...{M.get('remparts','bati()')}, surDemande: true, planche: 'boreen' }},")
u=[f"{t}: '{nor(t)}'" for t in T]; bloc="  boreen: {\n    batiments: {\n"+'\n'.join(L)+"\n    },\n    unites: {\n"+'\n'.join('      '+', '.join(u[i:i+4])+',' for i in range(0,19,4))+"\n    },\n  },\n"
s=lire('js/sprites.js'); i=s.index('const IMAGES_CIV = {'); j=s.index('\n};',i)+1; E['js/sprites.js']=s[:j]+bloc+s[j:]
change('js/sprites.js',"mage: (troupe) => txt`${troupe} astréen` }","mage: (troupe) => txt`${troupe} astréen`, boreen: (troupe) => txt`${troupe} boréen` }")
change('js/sprites.js',"  mage: 'assets/troupes/attente-mage.webp',\n","  mage: 'assets/troupes/attente-mage.webp',\n  boreen: 'assets/troupes/attente-boreen.webp',\n")
for l,(a,b) in dict(en=('"{0} astréen": ','  "{0} boréen": "Borean {0}",\n'),es=('"{0} astréen": ','  "{0} boréen": "{0} boreano",\n')).items():
    f=f'js/langues/{l}/partie.js'; s=lire(f); i=s.index(a); k=s.index('\n',i)+1; E[f]=s[:k]+b+s[k:]
p=[f"{nor(t)}: 'nor-{n}'" for t,n in T.items()]; change('js/modele3d.js',"magHydra: 'mage-dragon',\n","magHydra: 'mage-dragon',\n"+'\n'.join('  '+', '.join(p[i:i+4])+',' for i in range(0,19,4))+'\n')
change('js/modele3d.js',"et les Astréens (mages*.py, cavaliers_mages.py, dragon.py) :","les Astréens (mages*.py, cavaliers_mages.py, dragon.py) et les Boréens (boreens*.py, engins_nor.py) :")
change('js/debords.js',"boreen: 'atlantes',","boreen: 'boreens',"); change('js/debords.js',"(les Boréens empruntent","(les Sans-Repos empruntent")
s=E['js/debords.js']; E['js/debords.js']=re.sub(r"   // \(les Boréens empruntent[^\n]*","",s)
change('js/devant.js','(solariens|orques|mages)','(solariens|orques|mages|boreens)')
change('js/vue360.js',"mage: 'mages-' }","mage: 'mages-', boreen: 'boreens-' }")
change('js/blason.js',"['atlante', 'solarien', 'orque', 'mage']","['atlante', 'solarien', 'orque', 'mage', 'boreen']")
change('js/config.js',"desc: 'Peuple du grand Nord', enPreparation: true,","desc: 'Peuple du grand Nord',")
change('js/config.js',"    portraits: {},   // (à remplir une fois les fichiers livrés, et listés dans sw.js)\n","    portraits: {\n"+''.join(f"      {t}: 'assets/portrait-nor-{n}.webp',\n" for t,n in T.items())+"    },\n")
change('js/config.js',"  // Les Nordiques. (Nom et images : atelier-blender/boreens-consignes.md. Les noms des navires et des bâtiments sont à confirmer.)\n","  // Les Nordiques. (Leur nom et leurs images : atelier-blender/boreens-consignes.md.)\n")
apres('js/progression-config.js',"nom: 'Gagner avec les Astréens' },\n","      { id: 'gagnerBoreen', genre: 'gagner', civ: 'boreen', nom: 'Gagner avec les Boréens' },\n")
apres('index.html','''<img class="couvercle-capitale" data-civ="mage" src="assets/affiches/mage.webp" alt="" decoding="async">\n''','''      <img class="couvercle-capitale" data-civ="boreen" src="assets/affiches/boreen.webp" alt="" decoding="async">\n''')
apres('css/jeu.css','''  --fond-portrait: radial-gradient(circle at 50% 30%, #a08fc6, #3d2f66);\n  --fond-vignette: radial-gradient(circle at 50% 40%, #8c9a5e, #4d5a33);\n}\n''','''body[data-civ="boreen"], .portrait[data-civ="boreen"] {\n  --fond-portrait: radial-gradient(circle at 50% 30%, #a9c0cc, #3b5264);\n  --fond-vignette: radial-gradient(circle at 50% 40%, #a3b1a8, #566660);\n}\n''')
change('css/royaume.css','body[data-civ="mage"] #start-screen .couvercle-capitale[data-civ="mage"] {','body[data-civ="mage"] #start-screen .couvercle-capitale[data-civ="mage"],\nbody[data-civ="boreen"] #start-screen .couvercle-capitale[data-civ="boreen"] {')
apres('css/royaume.css','#start-screen .option.peuple[data-civ="mage"] { --b-tuile: #60479e; }\n','#start-screen .option.peuple[data-civ="boreen"] { --b-tuile: #4a7f93; }\n')
add=lambda a,b:change('sw.js',a,a+b)
add("  './assets/troupes/attente-mage.webp',\n","  './assets/troupes/attente-boreen.webp',\n")
add("  './assets/portrait-sol-sphinx.webp',\n",''.join(f"  './assets/portrait-nor-{n}.webp',\n" for n in T.values()))
add("  './assets/affiches/solarien-visage.webp',\n","  './assets/affiches/boreen.webp',\n  './assets/affiches/boreen-visage.webp',\n")
for l,x in dict(en='Win as the Boreans',es='Ganar con los Boreanos').items(): f=f'js/langues/{l}/progression.js'; s=lire(f); i=s.index('"Gagner avec les Astréens"'); k=s.index('\n',i)+1; E[f]=s[:k]+f'  "Gagner avec les Boréens": "{x}",\n'+s[k:]
s=E['sw.js']; q=[m for m in re.finditer(r"  '\./assets/mages/[\w-]+\.webp',\n",s)]; k=q[-1].end(); E['sw.js']=s[:k]+''.join(m[0].replace('/mages/','/boreens/') for m in q)+s[k:]
s=E['sw.js']; q=[m for m in re.finditer(r"  '\./assets/teintures/\w+-orque\.webp',\n",s)]; k=q[-1].end(); E['sw.js']=s[:k]+''.join(m[0].replace('-orque.','-boreen.') for m in q)+s[k:]   # les vignettes de teinture
q=re.search(r"  '\./assets/hauteurs-mages\.webp',\n",E['sw.js'])
if q: change('sw.js',q[0],q[0]+q[0].replace('mages','boreens'))
# leurs troupes, à la suite de celles des autres peuples : prises plus tard, le jeu ouvert (la page à partager suit la même liste)
def troupes_plus_tard(avant,apres):
    s=E['sw.js']; i=s.index('const PLUS_TARD = ['); k=[m.end() for m in re.finditer(rf"  '\./assets/troupes/{avant}-[\w-]+\.(?:json|webp)',\n",s) if m.start()>i][-1]
    l=sorted((f for f in os.listdir(J+'assets/troupes') if f.startswith(apres+'-')),key=lambda f:(not f.endswith('.json'),f)); noms=sorted((f[:-5] for f in l if f.endswith('.json')),key=len,reverse=True)
    de=lambda f:next(n for n in noms if f.startswith((n+'-',n+'.'))); l.sort(key=lambda f:(de(f),not f.endswith('.json'),f)); E['sw.js']=s[:k]+''.join(f"  './assets/troupes/{f}',\n" for f in l)+s[k:]
troupes_plus_tard('mage','nor')
change('sw.js','des Solariens, des Gorvaks et des Astréens et les paysages (PLUS_TARD, plus bas) : quarante-huit troupes','des Solariens, des Gorvaks, des Astréens et des Boréens et les paysages (PLUS_TARD, plus bas) : soixante-quatre troupes')
# la fiche du Géant, dans les trois langues ; les outils et les textes qui comptaient quatre peuples
G=[("Un géant de glace qui encaisse comme deux escouades : son coup laisse l’ennemi cassant pendant 3 secondes.","A giant of ice that soaks up damage like two squads: its blow leaves the enemy brittle for 3 seconds.","Un gigante de hielo que aguanta como dos escuadrones: su golpe deja al enemigo quebradizo durante 3 segundos."),
 ("Les {champion:p}, les {knight:p} et les bâtiments (+9), quand le reste de l’armée achève ce qu’il a rendu cassant.","{champion:p}, {knight:p} and buildings (+9), while the rest of the army finishes off whatever it has made brittle.","A los {champion:p}, a los {knight:p} y a los edificios (+9), mientras el resto del ejército remata lo que ha vuelto quebradizo."),
 ("Les tireurs en nombre et tout ce qui court : il est le plus lent de tous, et ne se soigne pas seul.","Massed ranged troops and anything fast: it is the slowest of all, and does not heal on its own.","A los tiradores en grupo y a todo lo que corre: es el más lento de todos y no se cura solo."),
 ("Fais-le marcher en tête, tes {champion:p} sur ses talons : ce qu’il frappe se brise sous leurs coups. Il occupe 3 places.","Send it in front, with your {champion:p} on its heels: whatever it strikes shatters under their blows. It takes 3 population slots.","Ponlo en cabeza, con tus {champion:p} pisándole los talones: lo que golpea se rompe bajo sus golpes. Ocupa 3 plazas.")]
apres('js/fiches-troupes.js',"      conseil: 'Garde-le derrière tes {champion:p} : il frappe par-dessus leurs têtes. Il occupe 3 places.',\n    },\n  },\n","  boreen: {\n    hydra: {\n"+''.join(f"      {k}: '{g[0]}',\n" for k,g in zip(('role','bat','craint','conseil'),G))+"    },\n  },\n")
for n,l in enumerate(('en','es')): f=f'js/langues/{l}/fiches.js'; s=lire(f); i=s.index('"Garde-le derrière tes {champion:p}'); k=s.index('\n',i)+1; E[f]=s[:k]+''.join(f'  "{g[0]}": "{g[n+1]}",\n' for g in G)+s[k:]
change('js/fiches-troupes.js',"tire de loin.\n","tire de loin ; le Géant des Boréens rend cassant ce qu'il frappe.\n")
for f in('js/ui.js','js/langues/en/ecran.js','js/langues/es/ecran.js'): change(f,'des quatre peuples — modelés','de tous les peuples — modelés')
change('js/langues/en/ecran.js','of the four peoples — modelled','of all the peoples — modelled'); change('js/langues/es/ecran.js','de los cuatro pueblos — modelados','de todos los pueblos — modelados')
change('outils/artefact.mjs','l’un des quatre peuples','l’un des cinq peuples'); change('outils/artefact.mjs','solariens|orques|mages','solariens|orques|mages|boreens',9)
change('outils/origines-teintures.py',"('mage','mage-garde')","('mage','mage-garde'),('boreen','nor-guerrier')"); change('outils/vignettes-teintures.py',"('mage', 'magMilitia')","('mage', 'magMilitia'), ('boreen', 'norMilitia')")
# les teintures : chez les Boréens, la fourrure grise et le fer prennent la matière ; sur l'élan, les bois ; sur l'ours, le harnais
change('js/teintures.js',"  orcRam: [], orcCatapult: [], magRam: [], magCatapult: [],\n","  orcRam: [], orcCatapult: [], magRam: [], magCatapult: [],\n  // Boréens : ni leur peau, ni leur barbe, ni leur cuir. L'élan a ses bois ; l'ours, le fer de son harnais (FER_DE_L_OURS) ; à pied, la fourrure\n  // grise et le fer (EN_FOURRURE). Le renne garde sa robe : rien n'y distingue la fourrure du cavalier du poitrail de la bête.\n  norHorseArcher: [{ teinte: [24, 38], satMin: 0.3, lumMin: 0.6, lumMax: 0.97, fondu: 0 }],\n  norScout: [], norRam: [], norCatapult: [], norHydra: [], norKnight: [],\n  ...Object.fromEntries(EN_FOURRURE.map((m) => [m, []])),\n")
change('js/teintures.js',"const FENETRES = {\n","// La fourrure grise, la maille et les casques des Boréens : tout ce qui est gris, comme l'acier des autres, d'une couleur un peu moins vive.\nconst FOURRURE = { satMax: 0.12, fondu: 0.05, lumMin: 0.26, lumMax: 0.92, doux: 0.85 };\nconst EN_FOURRURE = ['norVillager', 'norMilitia', 'norSpearman', 'norArcher', 'norCrossbowman', 'norChampion', 'norPriest', 'norPavoisier', 'norFrondeur', 'norSapeur'];\n// Le fer du cavalier et le masque de l'ours : le gris tout à fait neutre, sans quoi l'ombre de la fourrure blanche prendrait la couleur.\nconst FER_DE_L_OURS = { satMax: 0.035, fondu: 0.02, lumMin: 0.22, lumMax: 0.86 };\nconst FENETRES = {\n")
change('js/teintures.js',"EN_LIN.includes(modele) ? LIN : modele","EN_LIN.includes(modele) ? LIN : EN_FOURRURE.includes(modele) ? FOURRURE : modele === 'norKnight' ? FER_DE_L_OURS : modele")
# la fiche App Store, dans les trois langues (4000 signes au plus : le français abrège quatre lignes pour faire la place)
F='magasin/fiche/'
change(F+'fr.md','QUATRE PEUPLES','CINQ PEUPLES'); change(F+'fr.md','Quatre peuples, quatre façons de jouer','Cinq peuples, cinq façons de jouer')
apres(F+'fr.md',"éclairs et Dragon.\n","• Les Boréens, guerriers du grand Nord : longues halles, drakkars, ours de guerre et Géant de givre.\n")
apres(F+'fr.md',"portail d’un bout à l’autre de la carte.\n","• Le Grand Gel des Boréens : l’eau devient glace, et votre armée la traverse à pied.\n")
change(F+'fr.md',"• Des forêts, des lacs et des côtes, des hardes de cerfs à chasser","• Des cerfs à chasser"); change(F+'fr.md',"sculptés un par un, avec leurs ombres et leurs armures.","sculptés un par un.")
change(F+'fr.md',"tous les âges ouverts, des réserves pleines, personne en face.","tous les âges ouverts, des réserves pleines."); change(F+'fr.md',"les bêtes, la place des deux camps.","les bêtes, les camps.")
change(F+'en.md','FOUR PEOPLES','FIVE PEOPLES'); change(F+'en.md','Four peoples, four ways to play','Five peoples, five ways to play')
apres(F+'en.md',"lightning and the Dragon.\n","• The Boreans, warriors of the far North: longhouses, longships, war bears and the Frost Giant.\n")
apres(F+'en.md',"from one end of the map to the other.\n","• The Great Freeze of the Boreans: water turns to ice, and your army walks across.\n")
change(F+'es.md','CUATRO PUEBLOS','CINCO PUEBLOS'); change(F+'es.md','Cuatro pueblos, cuatro formas de jugar','Cinco pueblos, cinco formas de jugar')
apres(F+'es.md',"relámpagos y el Dragón.\n","• Los boreanos, guerreros del gran Norte: casas largas, drakares, osos de guerra y el Gigante de escarcha.\n")
apres(F+'es.md',"portal de una punta a otra del mapa.\n","• La Gran Helada de los boreanos: el agua se vuelve hielo y tu ejército la cruza a pie.\n")
change(F+'fr.md',"un appel, un arrêt de métro, et vous","un appel, et vous")
change('README.md','**Quatre civilisations.** Les','**Cinq civilisations.** Les'); change('README.md',"bêtes et rondins) et les **Astréens** (des mages, peuple des étoiles : tours blanches, toits\nviolets, cristaux).","bêtes et rondins), les **Astréens** (des mages, peuple des étoiles : tours blanches, toits\nviolets, cristaux) et les **Boréens** (peuple du grand Nord : longues halles, dragons sculptés,\nfourrures, drakkars).")
change('README.md',"Les Solariens, les\nGorvaks et les Astréens ont tout à eux","Les Solariens, les\nGorvaks, les Astréens et les Boréens ont tout à eux"); change('README.md',"le\n**Dragon des étoiles**)","le\n**Dragon des étoiles**, le **Géant de givre**)")
for l in('fr','en','es'): d=re.search(r'## Description.*?```\n(.*?)\n```',E[F+l+'.md'],re.S)[1]; print('fiche',l,len(d)); assert len(d)<=4000,l
# les essais : ce qui disait « quatre »
change('test/da-troupes.test.js',"check('Solariens, Gorvaks et Astréens : seize","check('Solariens, Gorvaks, Astréens et Boréens : seize"); change('test/da-troupes.test.js',"['solarien', 'orque', 'mage']","['solarien', 'orque', 'mage', 'boreen']",9); change('test/da-troupes.test.js','.size === 48','.size === 64'); change('test/da-troupes.test.js','des quatre peuples','des cinq peuples')
change('test/langues-fiches.test.js',"TROUPES.length + 3 && egal(Object.keys(FICHES_CIV), ['solarien', 'orque', 'mage'])","TROUPES.length + 4 && egal(Object.keys(FICHES_CIV), ['solarien', 'orque', 'mage', 'boreen'])")
change('test/debords.test.js',"['atlante', 'solarien', 'orque', 'mage']","['atlante', 'solarien', 'orque', 'mage', 'boreen']",9); change('test/debords.test.js',"les quatre peuples y sont","les cinq peuples y sont"); change('test/debords.test.js',"Object.keys(DEBORDS).length === 4","Object.keys(DEBORDS).length === 5")
change('test/devant.test.js','des quatre peuples','des cinq peuples'); change('test/da-desert.test.js','/orques|mages/','/orques|mages|boreens/',9)
s=lire('test/boreens.test.js'); i=s.index("console.log('--- Un peuple caché"); j=s.index("// --- Le Grand Gel ---",i)
E['test/boreens.test.js']=s[:i]+"""console.log('--- Un peuple comme les autres ---');
{
  check('il se choisit à l’accueil, après les quatre premiers', !B.enPreparation && peuplesOfferts().map((c) => c.id).join() === 'atlante,solarien,orque,mage,boreen');
  check('son id est connu d’une partie et d’une sauvegarde', civDe('boreen') === 'boreen' && partie().players[0].civ === 'boreen');
  // Aucun fichier du jeu ne parcourt les peuples pour les proposer sans passer par `peuplesOfferts` : ceux qui restent sont les
  // tables de config.js, qui se traduisent.
  const parcourent = fs.readdirSync(path.join(RACINE, 'js')).filter((f) => f.endsWith('.js') && /Object\\.(keys|values|entries)\\(CIVILISATIONS\\)/.test(lire(`js/${f}`)));
  check('aucun écran, aucune liste ne parcourt tous les peuples', parcourent.join() === 'config.js', parcourent.join());
  const types = ['villager', 'militia', 'spearman', 'archer', 'crossbowman', 'horseArcher', 'scout', 'knight', 'priest', 'pavoisier', 'frondeur', 'sapeur', 'ram', 'catapult', 'hydra', 'champion'];
  check('ses seize troupes ont leurs planches et leur portrait, qu’aucun autre peuple ne montre', types.every((t) => /^nor/.test(ficheCiv(t, 'boreen').modele) && /portrait-nor-/.test(portraitDe(t, 'boreen')))
    && new Set(types.map((t) => portraitDe(t, 'boreen'))).size === 16);
  check('… et chaque image est là, gardée pour jouer hors ligne', types.every((t) => fs.existsSync(path.join(RACINE, portraitDe(t, 'boreen'))) && lire('sw.js').includes(portraitDe(t, 'boreen'))));
  check('le Géant a sa fiche', /cassant/.test(FICHES_CIV.boreen.hydra.role));
}

""".replace('\\\\','\\')+s[j:]
change('test/da-desert.test.js','accord && lus === 52','accord && lus === 65')
change('test/simulation.test.js','(?:sol|orc|mag)([A-Z])','(?:sol|orc|mag|nor|mor)([A-Z])'); change('test/simulation.test.js','!!UNIT_TYPES[cle]?.naval','!!UNIT_TYPES[role]?.naval',9); change('test/simulation.test.js','faites.length === 71','faites.length === 90')
change('test/reglages-integration.test.js','les cinq planches d’attente','les six planches d’attente'); change('test/reglages-integration.test.js','planches.length === 5 &&','planches.length === 6 &&')
change('test/tour.test.js',"'orques-remparts', 'mages-remparts']","'orques-remparts', 'mages-remparts', 'boreens-remparts']"); change('test/tour.test.js','kit < 3.3e6 && poids < 79.4e6','kit < 4.3e6 && poids < 103e6')
print({f:len(s)-len(lire(f)) for f,s in E.items()})
if not essai:
    for f,s in E.items(): open(J+f,'w',encoding='utf8').write(s)
