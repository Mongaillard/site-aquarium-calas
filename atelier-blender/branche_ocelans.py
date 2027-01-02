# branche_ocelans.py : déclare les Océlans (le peuple de la jungle) dans le jeu. À lancer APRÈS branche_samourais.py, une fois toutes leurs images livrées ; s'arrête si une manque.
# (« essai » : dit ce qui manque et n'écrit rien ; « quand-meme » : écrit malgré tout — sur une copie, avec JEU=…/)
# Leurs règles, leurs noms et leurs textes sont déjà dans le jeu (js/config.js, CIVILISATIONS.ocelan) ; ici, leurs images, leur fiche, l'accueil et les essais.
import re,os,sys
ICI=os.path.dirname(os.path.abspath(__file__)); J=os.environ.get('JEU') or os.path.join(ICI,'../jeu/'); S=os.environ.get('MESURES') or os.path.join(ICI,'mesures/')
U=dict(villager='cueilleuse',militia='jaguar',spearman='lancier',archer='chasseresse',crossbowman='javelots',horseArcher='tireuse',scout='eclaireur',knight='cavalier',champion='colosse',priest='pretresse',ram='belier',catapult='catapulte',pavoisier='pavois',frondeur='chaman',sapeur='gardien',hydra='serpent')
N=dict(bateauPeche='barque',trireme='pirogue',grandNavire='temple'); T=U|N
B=dict(towncenter='centre-ville',barracks='caserne',archery='archerie',stable='ecurie',siege='atelier-siege',blacksmith='forge',temple='temple',house='maison',mill='moulin',lumbercamp='camp-bucherons',miningcamp='camp-mineurs',farm='ferme',tower='tour-guet',mur='mur',portail='portail',port='port',portSudEst='port-sud-est',portEst='port-est',portNordEst='port-nord-est',portNord='port-nord',portNordOuest='port-nord-ouest',portOuest='port-ouest',portSudOuest='port-sud-ouest',champ='champ',chantierGrand='chantier-grand',chantierPetit='chantier-petit')
essai='essai' in sys.argv
def lire(f): return open(J+f,encoding='utf8').read()
E={}
def change(f,a,b,n=1):
    s=E.get(f) or lire(f); assert s.count(a)>=1,(f,a[:90]); E[f]=s.replace(a,b,n)
def apres(f,a,b): change(f,a,a+b)
def ligne_apres(f,a,b):
    s=E.get(f) or lire(f); assert a in s,(f,a[:90]); i=s.index(a); k=s.index('\n',i)+1; E[f]=s[:k]+b+s[k:]
jun=lambda t:'jun'+t[0].upper()+t[1:]
M={}
for f in sorted(os.listdir(S)):
    if f.endswith('.txt'):
        for m in re.finditer(r"bati\('assets/ocelans/([\w-]+)\.webp', [^)]*\)",open(S+f,encoding='utf8').read()): M[m[1]]=m[0]
la=lambda f:os.path.exists(J+f)
manque=[t for t in T.values() if not la(f'assets/troupes/jun-{t}.json')]+[f'portrait-jun-{t}' for t in T.values() if not la(f'assets/portrait-jun-{t}.webp')]+[b for b in B.values() if b not in M or not la(f'assets/ocelans/{b}.webp')]
manque+=[x for x in('assets/affiches/ocelan.webp','assets/affiches/ocelan-visage.webp','assets/troupes/attente-ocelan.webp','assets/hauteurs-ocelans.webp','assets/ocelans/remparts.webp') if not la(x)]+([] if 'remparts' in M else ['mesure des remparts'])
print('manque :',manque)
if manque and not essai and 'quand-meme' not in sys.argv: sys.exit(1)
# les images : bâtiments, troupes, silhouettes d'attente
L=[]
for c,n in B.items():
    b=M.get(n,f"bati('assets/ocelans/{n}.webp', 1, 1, 1, 0, 0)")
    L.append(f"      {c}: "+(f"{{ ...{b}, cases: 3 }}," if c.startswith(('champ','chantier')) else f"{{ ...{b}, surDemande: true }}," if c.startswith('port') and c not in('port','portail') else b+','))
    if c=='portail': L.append(f"      remparts: {{ ...{M.get('remparts','bati()')}, surDemande: true, planche: 'ocelan' }},")
u=[f"{t}: '{jun(t)}'" for t in T]; bloc="  ocelan: {\n    // Leurs bannières ont un bleu profond : tourné tel quel, il donnait un bordeaux.\n    recolorage: { teinte: [200, 255], vers: 0, satMin: 0.32, saturer: 1.5 },\n    batiments: {\n"+'\n'.join(L)+"\n    },\n    unites: {\n"+'\n'.join('      '+', '.join(u[i:i+4])+',' for i in range(0,19,4))+"\n    },\n  },\n"
s=lire('js/sprites.js'); i=s.index('const IMAGES_CIV = {'); j=s.index('\n};',i)+1; E['js/sprites.js']=s[:j]+bloc+s[j:]
change('js/sprites.js',"samourai: (troupe) => txt`${troupe} kazéen` }","samourai: (troupe) => txt`${troupe} kazéen`, ocelan: (troupe) => txt`${troupe} océlan` }")
apres('js/sprites.js',"  samourai: 'assets/troupes/attente-samourai.webp',\n","  ocelan: 'assets/troupes/attente-ocelan.webp',\n")
ligne_apres('js/langues/en/partie.js','"{0} kazéen": ','  "{0} océlan": "Ocelan {0}",\n'); ligne_apres('js/langues/es/partie.js','"{0} kazéen": ','  "{0} océlan": "{0} ocelano",\n')
p=[f"{jun(t)}: 'jun-{n}'" for t,n in T.items()]; ligne_apres('js/modele3d.js',"samGrandNavire: 'sam-chateau-flottant'",''.join('  '+', '.join(p[i:i+4])+',\n' for i in range(0,19,4)))
change('js/modele3d.js',"et les Kazéens (samourais*.py) :","les Kazéens (samourais*.py) et les Océlans (jungle*.py) :")
change('js/debords.js',"ocelan: 'atlantes'","ocelan: 'ocelans'")
change('js/devant.js','morts|samourais)','morts|samourais|ocelans)')
change('js/vue360.js',"grandNavire: 'sam-chateau-flottant' }","grandNavire: 'sam-chateau-flottant' }, ocelan: { bateauPeche: 'jun-barque', trireme: 'jun-pirogue', grandNavire: 'jun-temple' }")
if "ocelan: 'ocelans-'" not in lire('js/vue360.js'): change('js/vue360.js',"samourai: 'samourais-' }","samourai: 'samourais-', ocelan: 'ocelans-' }")
if '\n  ocelan: {' not in lire('js/remparts-planche.js') and os.path.exists(S+'remparts-planche-ocelan.txt'): ligne_apres('js/remparts-planche.js','  samourai: {',open(S+'remparts-planche-ocelan.txt',encoding='utf8').read().rstrip().rstrip(',')+',\n')
change('js/blason.js',"'mort', 'samourai']","'mort', 'samourai', 'ocelan']")
s=lire('js/config.js'); i=s.index("id: 'ocelan', name: 'Océlans'"); assert ', enPreparation: true,' in s[i:i+120]; s=s[:i]+s[i:].replace(', enPreparation: true,',',',1)
a="    portraits: {},   // (à remplir une fois les fichiers livrés, et listés dans sw.js)\n"; k=s.index(a,i); E['js/config.js']=s[:k]+"    portraits: {\n"+''.join(f"      {t}: 'assets/portrait-jun-{n}.webp',\n" for t,n in T.items())+"    },\n"+s[k+len(a):]
# l'accueil et les missions
ligne_apres('js/progression-config.js',"nom: 'Gagner avec les Kazéens' }","      { id: 'gagnerOcelan', genre: 'gagner', civ: 'ocelan', nom: 'Gagner avec les Océlans' },\n")
for l,x in dict(en='Win as the Ocelans',es='Ganar con los Ocelanos').items(): ligne_apres(f'js/langues/{l}/progression.js','"Gagner avec les Kazéens"',f'  "Gagner avec les Océlans": "{x}",\n')
ligne_apres('index.html','data-civ="samourai" src="assets/affiches/samourai.webp"','      <img class="couvercle-capitale" data-civ="ocelan" src="assets/affiches/ocelan.webp" alt="" decoding="async">\n')
s=lire('css/jeu.css'); i=s.index('body[data-civ="samourai"], .portrait'); k=s.index('}\n',i)+2; E['css/jeu.css']=s[:k]+'body[data-civ="ocelan"], .portrait[data-civ="ocelan"] {\n  --fond-portrait: radial-gradient(circle at 50% 30%, #a8cbb0, #1d4438);\n  --fond-vignette: radial-gradient(circle at 50% 40%, #b4cdb4, #4d7263);\n}\n'+s[k:]
change('css/royaume.css','body[data-civ="samourai"] #start-screen .couvercle-capitale[data-civ="samourai"] {','body[data-civ="samourai"] #start-screen .couvercle-capitale[data-civ="samourai"],\nbody[data-civ="ocelan"] #start-screen .couvercle-capitale[data-civ="ocelan"] {')
ligne_apres('css/royaume.css','#start-screen .option.peuple[data-civ="samourai"]','#start-screen .option.peuple[data-civ="ocelan"] { --b-tuile: #1f7a63; }\n')
# ce que l'application garde hors ligne : l'indispensable d'abord, les planches ensuite (PLUS_TARD), à la suite de celles des autres peuples
ligne_apres('sw.js',"'./assets/troupes/attente-samourai.webp'","  './assets/troupes/attente-ocelan.webp',\n")
ligne_apres('sw.js',"'./assets/portrait-sam-chateau-flottant.webp'",''.join(f"  './assets/portrait-jun-{n}.webp',\n" for n in T.values()))
ligne_apres('sw.js',"'./assets/affiches/samourai-visage.webp'","  './assets/affiches/ocelan.webp',\n  './assets/affiches/ocelan-visage.webp',\n")
s=E['sw.js']; q=[m for m in re.finditer(r"  '\./assets/samourais/[\w-]+\.webp',\n",s)]; k=q[-1].end(); E['sw.js']=s[:k]+''.join(m[0].replace('/samourais/','/ocelans/') for m in q)+s[k:]
s=E['sw.js']; q=[m for m in re.finditer(r"  '\./assets/teintures/\w+-samourai\.webp',\n",s)]; k=q[-1].end(); E['sw.js']=s[:k]+''.join(m[0].replace('-samourai.','-ocelan.') for m in q)+s[k:]
ligne_apres('sw.js',"'./assets/hauteurs-samourais.webp'","  './assets/hauteurs-ocelans.webp',\n")
def troupes_plus_tard(avant,apres):
    s=E['sw.js']; i=s.index('const PLUS_TARD = ['); k=[m.end() for m in re.finditer(rf"  '\./assets/troupes/{avant}-[\w-]+\.(?:json|webp)',\n",s) if m.start()>i][-1]
    l=sorted((f for f in os.listdir(J+'assets/troupes') if f.startswith(apres+'-')),key=lambda f:(not f.endswith('.json'),f)); noms=sorted((f[:-5] for f in l if f.endswith('.json')),key=len,reverse=True)
    de=lambda f:next(n for n in noms if f.startswith((n+'-',n+'.'))); l.sort(key=lambda f:(de(f),not f.endswith('.json'),f)); E['sw.js']=s[:k]+''.join(f"  './assets/troupes/{f}',\n" for f in l)+s[k:]
troupes_plus_tard('sam','jun')
change('sw.js','des Sans-Repos et des Kazéens et les paysages (PLUS_TARD, plus bas) : quatre-vingt-seize troupes','des Sans-Repos, des Kazéens et des Océlans et les paysages (PLUS_TARD, plus bas) : cent douze troupes')

# la fiche du Serpent à plumes, dans les trois langues
G=[("Un serpent géant qui vole par-dessus les murs, les bois et les rivières, et encaisse comme une escouade.","A giant serpent that flies over walls, woods and rivers, and soaks up damage like a squad.","Una serpiente gigante que vuela sobre muros, bosques y ríos, y aguanta como un escuadrón."),
 ("Les tireurs et les engins mal gardés, et les bâtiments (+12) que l’ennemi croit à l’abri derrière ses murs.","Poorly guarded ranged troops and siege engines, and buildings (+12) the enemy thinks are safe behind its walls.","A los tiradores y las máquinas mal protegidos, y a los edificios (+12) que el enemigo cree a salvo tras sus muros."),
 ("Les tireurs en nombre qui le visent ensemble, et la foule : il ne mord qu’un ennemi à la fois.","Large groups of ranged troops aiming at it together, and crowds: it bites only one enemy at a time.","A muchos tiradores apuntándole a la vez, y a la multitud: solo muerde a un enemigo por golpe."),
 ("Passe là où il n’y a pas de chemin et frappe l’arrière de la cité, tes {militia:p} à la porte. Il occupe 3 places.","Go where there is no path and hit the back of the city, your {militia:p} at the gate. It takes 3 population slots.","Pasa por donde no hay camino y golpea la retaguardia, con tus {militia:p} en la puerta. Ocupa 3 plazas de población.")]
s=lire('js/fiches-troupes.js'); i=s.index("  samourai: {\n    hydra: {"); k=s.index("\n    },\n  },\n",i)+len("\n    },\n  },\n"); E['js/fiches-troupes.js']=s[:k]+"  ocelan: {\n    hydra: {\n"+''.join(f"      {c}: '{g[0]}',\n" for c,g in zip(('role','bat','craint','conseil'),G))+"    },\n  },\n"+s[k:]
for n,l in enumerate(('en','es')): ligne_apres(f'js/langues/{l}/fiches.js','"Garde-le un pas derrière tes {militia:p}',''.join(f'  "{g[0]}": "{g[n+1]}",\n' for g in G))
change('js/fiches-troupes.js',"brûle toute une ligne.\n","brûle toute une ligne ; le Serpent à plumes vole par-dessus les murs.\n")
# la page à partager, les vignettes de teinture (leur or et leur jade changent comme chez les Atlantes)
# (La page à partager, pleine, garde ses six peuples : outils/artefact.mjs, HORS_PAGE.)
change('outils/origines-teintures.py',"('samourai','sam-samourai')","('samourai','sam-samourai'),('ocelan','jun-jaguar')"); change('outils/vignettes-teintures.py',"('samourai', 'samMilitia')","('samourai', 'samMilitia'), ('ocelan', 'junMilitia')")
# la fiche App Store (4000 signes au plus)
F='magasin/fiche/'
change(F+'fr.md','SEPT PEUPLES','HUIT PEUPLES'); change(F+'fr.md','Sept peuples, sept façons de jouer','Huit peuples, huit façons de jouer')
apres(F+'fr.md',"un long dragon le suit.\n","• Les Océlans, peuple de la jungle : guerriers-jaguars, poison et Serpent à plumes qui vole.\n")
apres(F+'fr.md',"vos sabres y frappent plus fort.\n","• La Jungle des Océlans : elle pousse où vous touchez, et cache votre armée.\n")
change(F+'en.md','SEVEN PEOPLES','EIGHT PEOPLES'); change(F+'en.md','Seven peoples, seven ways to play','Eight peoples, eight ways to play')
apres(F+'en.md',"a long dragon follows.\n","• The Ocelans, people of the jungle: jaguar warriors, poisoned darts and a feathered serpent that flies.\n")
apres(F+'en.md',"your swords strike harder.\n","• The Jungle of the Ocelans: it grows where you tap, and hides your army.\n")
change(F+'es.md','SIETE PUEBLOS','OCHO PUEBLOS'); change(F+'es.md','Siete pueblos, siete formas de jugar','Ocho pueblos, ocho formas de jugar')
apres(F+'es.md',"un largo dragón lo sigue.\n","• Los Ocelanos, pueblo de la selva: guerreros jaguar, dardos envenenados y una Serpiente emplumada que vuela.\n")
apres(F+'es.md',"tus sables golpean más fuerte.\n","• La Selva de los Ocelanos: crece donde tocas y esconde a tu ejército.\n")
COUPE=dict(fr=("• Vos soldats laissent leurs pas dans le sable et dans la neige.\n","Chacun a ses bâtiments, ses troupes et sa façon de jouer.\n","• La partie se garde toute seule.\n"),
 en=("• Your soldiers leave their footprints in the sand and in the snow.\n","• Buildings and soldiers sculpted one by one, shadows and armor included.\n","• Raise watchtowers along the line.\n"),
 es=("• Tus soldados dejan sus huellas en la arena y en la nieve.\n","Cada uno tiene sus edificios, sus tropas y su forma de jugar.\n",": atiende una llamada, cambia de tren y sigue donde la dejaste"))      # (la place de la huitième ligne : ces détails-là se voient en jouant)
for l,x in COUPE.items():
    for a in x: change(F+l+'.md',a,'')
trop=[]
for l in('fr','en','es'):
    d=re.search(r'## Description.*?```\n(.*?)\n```',E[F+l+'.md'],re.S)[1]; print('fiche',l,len(d)); len(d)>4000 and trop.append(l)
assert not trop or 'quand-meme' in sys.argv or essai,trop
change(F+'reponses.md','un des sept peuples est','un des huit peuples est')
change('README.md','**Sept civilisations.** Les','**Huit civilisations.** Les'); change('README.md','feux verts) et les **Kazéens**','feux verts), les **Kazéens**')
change('README.md','un long dragon à la perle). Une civilisation','un long dragon à la perle) et les **Océlans** (un peuple de la jungle :\npyramides, guerriers-jaguars, sarbacanes, un serpent à plumes). Une civilisation')
change('README.md','les Sans-Repos et les Kazéens ont tout à eux','les Sans-Repos, les Kazéens et les Océlans ont tout à eux'); change('README.md','le **Dragon à la perle**)','le **Dragon à la perle**, le **Serpent à plumes**)')
# les essais
TT="'boreen', 'mort', 'samourai']"; NT="'boreen', 'mort', 'samourai', 'ocelan']"
change('test/da-troupes.test.js',"Boréens, Sans-Repos et Kazéens : seize","Boréens, Sans-Repos, Kazéens et Océlans : seize"); change('test/da-troupes.test.js',TT,NT,9); change('test/da-troupes.test.js','.size === 96','.size === 112'); change('test/da-troupes.test.js','des sept peuples','des huit peuples')
change('test/langues-fiches.test.js',"TROUPES.length + 6","TROUPES.length + 7"); change('test/langues-fiches.test.js',TT,NT)
change('test/magasin.test.js','r.octets < 480 * 1048576','r.octets < 560 * 1048576'); change('test/debords.test.js',TT,NT,9); change('test/debords.test.js',"les sept peuples y sont","les huit peuples y sont"); change('test/debords.test.js','Object.keys(DEBORDS).length === 7','Object.keys(DEBORDS).length === 8')
change('test/devant.test.js','des sept peuples','des huit peuples'); change('test/da-desert.test.js',"/orques|mages|boreens/.test(image) ? -5 : 0;","image.includes('/ocelans/') ? { towncenter: -14, blacksmith: -11.5, tower: -9.5 }[type] ?? -5 : /orques|mages|boreens/.test(image) ? -5 : 0;")
change('test/da-desert.test.js',"la marge y est large, jamais courte.)\n","la marge y est large, jamais courte.)\n    // (Les Océlans de même : pyramide, forge et tour vont en se resserrant.)\n")
change('test/boreens.test.js',"'atlante,solarien,orque,mage,boreen,mort,samourai'","'atlante,solarien,orque,mage,boreen,mort,samourai,ocelan'")
change('test/da-desert.test.js','accord && lus === 91','accord && lus === 104'); change('test/simulation.test.js','faites.length === 128','faites.length === 147')
change('test/reglages-integration.test.js','les huit planches d’attente','les neuf planches d’attente'); change('test/reglages-integration.test.js','planches.length === 8 &&','planches.length === 9 &&')
s=lire('test/ocelans.test.js'); m=re.search(r"  check\('[^\n]*enPreparation === true[^\n]*\n",s); E['test/ocelans.test.js']=s[:m.start()]+"  check('l’accueil le propose, et chacune de ses troupes a son portrait', !O_.enPreparation && peuplesOfferts().includes(O_) && Object.keys(O_.portraits).length === 19);\n"+s[m.end():]
print({f:len(s)-len(lire(f)) for f,s in E.items()})
if not essai:
    for f,s in E.items(): open(J+f,'w',encoding='utf8').write(s)
