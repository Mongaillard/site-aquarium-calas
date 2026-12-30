# branche_morts.py : déclare les Sans-Repos (les morts-vivants) dans le jeu. À lancer APRÈS branche_boreens.py, une fois toutes leurs images livrées ;
# s'arrête si une manque. (« essai » : dit ce qui manque et n'écrit rien ; « quand-meme » : écrit malgré tout — sur une copie, avec JEU=…/)
import re,os,sys
J=os.environ.get('JEU') or os.path.join(os.path.dirname(os.path.abspath(__file__)),'../jeu/'); S=os.path.join(os.path.dirname(os.path.abspath(__file__)),'mesures/')
U=dict(villager='fossoyeur',militia='soldat',spearman='lancier',archer='archer',crossbowman='arbaletrier',horseArcher='archer-monte',scout='eclaireur',knight='cavalier',champion='revenant',priest='necromancien',ram='belier',catapult='catapulte',pavoisier='cercueil',frondeur='sorciere',sapeur='spectre',hydra='dragon')
N=dict(bateauPeche='barque',trireme='galere',grandNavire='vaisseau'); T=U|N
B=dict(towncenter='centre-ville',barracks='caserne',archery='archerie',stable='ecurie',siege='atelier-siege',blacksmith='forge',temple='temple',house='maison',mill='moulin',lumbercamp='camp-bucherons',miningcamp='camp-mineurs',farm='ferme',tower='tour-guet',mur='mur',portail='portail',port='port',portSudEst='port-sud-est',portEst='port-est',portNordEst='port-nord-est',portNord='port-nord',portNordOuest='port-nord-ouest',portOuest='port-ouest',portSudOuest='port-sud-ouest',champ='champ',chantierGrand='chantier-grand',chantierPetit='chantier-petit')
essai='essai' in sys.argv
def lire(f): return open(J+f,encoding='utf8').read()
E={}
def change(f,a,b,n=1):
    s=E.get(f) or lire(f); assert s.count(a)>=1,(f,a[:90]); E[f]=s.replace(a,b,n)
def apres(f,a,b): change(f,a,a+b)
def ligne_apres(f,a,b):
    s=E.get(f) or lire(f); i=s.index(a); k=s.index('\n',i)+1; E[f]=s[:k]+b+s[k:]
mor=lambda t:'mor'+t[0].upper()+t[1:]
M={}
for f in('mesures-mor.txt','remp-mor-mesures.txt','port-mor-mesures.txt'):
    if os.path.exists(S+f):
        for m in re.finditer(r"bati\('assets/morts/([\w-]+)\.webp', [^)]*\)",open(S+f).read()): M[m[1]]=m[0]
manque=[t for t in T.values() if not os.path.exists(J+f'assets/troupes/mor-{t}.json')]+[f'portrait-mor-{t}' for t in T.values() if not os.path.exists(J+f'assets/portrait-mor-{t}.webp')]+[b for b in B.values() if b not in M]+[x for x in('assets/affiches/mort.webp','assets/affiches/mort-visage.webp','assets/troupes/attente-mort.webp','assets/hauteurs-morts.webp') if not os.path.exists(J+x)]
print('manque :',manque)
if 'boreen: \'boreens-\'' not in lire('js/vue360.js'): print("les Boréens ne sont pas encore déclarés : lancer d'abord branche_boreens.py"); sys.exit(2)
if manque and not essai and 'quand-meme' not in sys.argv: sys.exit(1)
L=[]
for c,n in B.items():
    b=M.get(n,f"bati('assets/morts/{n}.webp', 1, 1, 1, 0, 0)")
    L.append(f"      {c}: "+(f"{{ ...{b}, cases: 3 }}," if c.startswith(('champ','chantier')) else f"{{ ...{b}, surDemande: true }}," if c.startswith('port') and c not in('port','portail') else b+','))
    if c=='portail': L.append(f"      remparts: {{ ...{M.get('remparts','bati()')}, surDemande: true, planche: 'mort' }},")
u=[f"{t}: '{mor(t)}'" for t in T]; bloc="  mort: {\n    batiments: {\n"+'\n'.join(L)+"\n    },\n    unites: {\n"+'\n'.join('      '+', '.join(u[i:i+4])+',' for i in range(0,19,4))+"\n    },\n  },\n"
s=lire('js/sprites.js'); i=s.index('const IMAGES_CIV = {'); j=s.index('\n};',i)+1; E['js/sprites.js']=s[:j]+bloc+s[j:]
change('js/sprites.js',"boreen: (troupe) => txt`${troupe} boréen` }","boreen: (troupe) => txt`${troupe} boréen`, mort: (troupe) => txt`${troupe} des Sans-Repos` }")
apres('js/sprites.js',"  boreen: 'assets/troupes/attente-boreen.webp',\n","  mort: 'assets/troupes/attente-mort.webp',\n")
ligne_apres('js/langues/en/partie.js','"{0} boréen": ','  "{0} des Sans-Repos": "Restless {0}",\n'); ligne_apres('js/langues/es/partie.js','"{0} boréen": ','  "{0} des Sans-Repos": "{0} de los Sin Reposo",\n')
p=[f"{mor(t)}: 'mor-{n}'" for t,n in T.items()]; ligne_apres('js/modele3d.js',"norHydra: 'nor-geant'" if "norHydra: 'nor-geant'" in lire('js/modele3d.js') else 'norHydra:',''); s=E['js/modele3d.js']; i=s.index('const PLANCHES_DES_PEUPLES'); k=s.index('\n};',i)+1; E['js/modele3d.js']=s[:k]+'\n'.join('  '+', '.join(p[i:i+4])+',' for i in range(0,19,4))+'\n'+s[k:]
change('js/modele3d.js',"dragon.py) et les Boréens (boreens*.py, engins_nor.py) :","dragon.py), les Boréens (boreens*.py, engins_nor.py) et les Sans-Repos (morts*.py) :")
s=E.get('js/debords.js') or lire('js/debords.js'); s=s.replace("mort: 'atlantes'","mort: 'morts'"); E['js/debords.js']=re.sub(r"   // \(les Sans-Repos empruntent[^\n]*","",s)
change('js/devant.js','(solariens|orques|mages|boreens)','(solariens|orques|mages|boreens|morts)')
change('js/vue360.js',"boreen: 'boreens-' }","boreen: 'boreens-', mort: 'morts-' }")
change('js/blason.js',"'mage', 'boreen']","'mage', 'boreen', 'mort']")
change('js/config.js',"desc: 'Armée de morts-vivants', enPreparation: true,","desc: 'Armée de morts-vivants',")
s=E['js/config.js']; i=s.index("id: 'mort', name: 'Sans-Repos'"); a="    portraits: {},   // (à remplir une fois les fichiers livrés, et listés dans sw.js)\n"; k=s.index(a,i); E['js/config.js']=s[:k]+"    portraits: {\n"+''.join(f"      {t}: 'assets/portrait-mor-{n}.webp',\n" for t,n in T.items())+"    },\n"+s[k+len(a):]
ligne_apres('js/progression-config.js',"nom: 'Gagner avec les Boréens' }","      { id: 'gagnerMort', genre: 'gagner', civ: 'mort', nom: 'Gagner avec les Sans-Repos' },\n")
for l,x in dict(en='Win as the Restless',es='Ganar con los Sin Reposo').items(): ligne_apres(f'js/langues/{l}/progression.js','"Gagner avec les Boréens"',f'  "Gagner avec les Sans-Repos": "{x}",\n')
ligne_apres('index.html','data-civ="boreen" src="assets/affiches/boreen.webp"','      <img class="couvercle-capitale" data-civ="mort" src="assets/affiches/mort.webp" alt="" decoding="async">\n')
s=lire('css/jeu.css'); i=s.index('body[data-civ="boreen"], .portrait'); k=s.index('}\n',i)+2; E['css/jeu.css']=s[:k]+'body[data-civ="mort"], .portrait[data-civ="mort"] {\n  --fond-portrait: radial-gradient(circle at 50% 30%, #8f9c84, #2b3329);\n  --fond-vignette: radial-gradient(circle at 50% 40%, #7f8a70, #3a4337);\n}\n'+s[k:]
change('css/royaume.css','body[data-civ="boreen"] #start-screen .couvercle-capitale[data-civ="boreen"] {','body[data-civ="boreen"] #start-screen .couvercle-capitale[data-civ="boreen"],\nbody[data-civ="mort"] #start-screen .couvercle-capitale[data-civ="mort"] {')
ligne_apres('css/royaume.css','#start-screen .option.peuple[data-civ="boreen"]','#start-screen .option.peuple[data-civ="mort"] { --b-tuile: #56694a; }\n')
ligne_apres('sw.js',"'./assets/troupes/attente-boreen.webp'","  './assets/troupes/attente-mort.webp',\n")
ligne_apres('sw.js',"'./assets/portrait-nor-grand-drakkar.webp'",''.join(f"  './assets/portrait-mor-{n}.webp',\n" for n in T.values()))
ligne_apres('sw.js',"'./assets/affiches/boreen-visage.webp'","  './assets/affiches/mort.webp',\n  './assets/affiches/mort-visage.webp',\n")
s=E['sw.js']; q=[m for m in re.finditer(r"  '\./assets/boreens/[\w-]+\.webp',\n",s)]; k=q[-1].end(); E['sw.js']=s[:k]+''.join(m[0].replace('/boreens/','/morts/') for m in q)+s[k:]
s=E['sw.js']; q=[m for m in re.finditer(r"  '\./assets/teintures/\w+-boreen\.webp',\n",s)]; k=q[-1].end(); E['sw.js']=s[:k]+''.join(m[0].replace('-boreen.','-mort.') for m in q)+s[k:]   # les vignettes de teinture
ligne_apres('sw.js',"'./assets/hauteurs-boreens.webp'","  './assets/hauteurs-morts.webp',\n")
# leurs troupes, à la suite de celles des autres peuples : prises plus tard, le jeu ouvert (la page à partager suit la même liste)
def troupes_plus_tard(avant,apres):
    s=E['sw.js']; i=s.index('const PLUS_TARD = ['); k=[m.end() for m in re.finditer(rf"  '\./assets/troupes/{avant}-[\w-]+\.(?:json|webp)',\n",s) if m.start()>i][-1]
    l=sorted((f for f in os.listdir(J+'assets/troupes') if f.startswith(apres+'-')),key=lambda f:(not f.endswith('.json'),f)); noms=sorted((f[:-5] for f in l if f.endswith('.json')),key=len,reverse=True)
    de=lambda f:next(n for n in noms if f.startswith((n+'-',n+'.'))); l.sort(key=lambda f:(de(f),not f.endswith('.json'),f)); E['sw.js']=s[:k]+''.join(f"  './assets/troupes/{f}',\n" for f in l)+s[k:]
troupes_plus_tard('nor','mor')
change('sw.js','des Astréens et des Boréens et les paysages (PLUS_TARD, plus bas) : soixante-quatre troupes','des Astréens, des Boréens et des Sans-Repos et les paysages (PLUS_TARD, plus bas) : quatre-vingts troupes')
# la fiche du Dragon d'os, dans les trois langues
G=[("Un dragon mort qui se bat encore : il encaisse comme une escouade et crache son feu à 3 cases.","A dead dragon that still fights: it soaks up damage like a squad and breathes fire 3 tiles away.","Un dragón muerto que aún lucha: aguanta como un escuadrón y escupe fuego a 3 casillas."),
 ("L’infanterie serrée et les engins, qu’il brûle avant qu’ils n’arrivent au contact.","Tightly packed infantry and siege engines, which it burns before they reach it.","A la infantería apretada y a las máquinas de asedio, que quema antes de que lleguen al contacto."),
 ("Les {knight:p} qui lui foncent dessus, et les tireurs en nombre.","{knight:p} charging straight at it, and massed ranged troops.","A los {knight:p} que se le echan encima y a los tiradores en grupo."),
 ("Envoie-le au plus fort de la mêlée : même abattu, il laisse sortir quatre {militia:p}. Il occupe 3 places.","Send it into the thick of the fight: even when it falls, four {militia:p} climb out. It takes 3 population slots.","Mándalo a lo más duro de la pelea: aun abatido, deja salir cuatro {militia:p}. Ocupa 3 plazas de población.")]
s=E.get('js/fiches-troupes.js') or lire('js/fiches-troupes.js'); i=s.index("  boreen: {\n    hydra: {"); k=s.index("\n    },\n  },\n",i)+len("\n    },\n  },\n"); E['js/fiches-troupes.js']=s[:k]+"  mort: {\n    hydra: {\n"+''.join(f"      {c}: '{g[0]}',\n" for c,g in zip(('role','bat','craint','conseil'),G))+"    },\n  },\n"+s[k:]
for n,l in enumerate(('en','es')): ligne_apres(f'js/langues/{l}/fiches.js','"Fais-le marcher en tête, tes {champion:p}',''.join(f'  "{g[0]}": "{g[n+1]}",\n' for g in G))
change('js/fiches-troupes.js',"rend cassant ce qu'il frappe.\n","rend cassant ce qu'il frappe ; le Dragon d'os laisse sortir des squelettes.\n")
change('outils/artefact.mjs','l’un des cinq peuples','l’un des six peuples'); change('outils/artefact.mjs','mages|boreens','mages|boreens|morts',9)
change('outils/origines-teintures.py',"('boreen','nor-guerrier')","('boreen','nor-guerrier'),('mort','mor-soldat')"); change('outils/vignettes-teintures.py',"('boreen', 'norMilitia')","('boreen', 'norMilitia'), ('mort', 'morMilitia')")
# les teintures : leurs os ne changent pas ; c'est le fer noir et la maille
FER=['morMilitia','morSpearman','morCrossbowman','morChampion','morKnight','morPavoisier']
change('js/teintures.js',"  // Astréens : l'étoffe violette, avec l'or de leurs galons.\n","  // Sans-Repos : ni leurs os, ni leurs linceuls ; seul leur fer change (EN_FER).\n  ...Object.fromEntries(["+', '.join(f"'{mor(t)}'" for t in U)+"].map((m) => [m, []])),\n  // Astréens : l'étoffe violette, avec l'or de leurs galons.\n")
change('js/teintures.js',"'orcKnight', 'orcChampion', 'orcPavoisier'];","'orcKnight', 'orcChampion', 'orcPavoisier',\n  "+', '.join(f"'{x}'" for x in FER)+"];")
# la fiche App Store (4000 signes au plus) ; et le questionnaire d'âge : des squelettes et des spectres, c'est un peu d'épouvante, à déclarer
F='magasin/fiche/'
change(F+'fr.md','CINQ PEUPLES','SIX PEUPLES'); change(F+'fr.md','Cinq peuples, cinq façons de jouer','Six peuples, six façons de jouer')
apres(F+'fr.md',"ours de guerre et Géant de givre.\n","• Les Sans-Repos, armée des morts : squelettes par dizaines, spectres et Dragon d’os.\n")
apres(F+'fr.md',"votre armée la traverse à pied.\n","• La Levée des Sans-Repos : les morts sortent de terre où vous touchez.\n")
change(F+'fr.md',"• Des bâtiments et des soldats sculptés un par un.\n",""); change(F+'fr.md',"• La partie se garde toute seule : un appel, et vous la reprenez où vous l’aviez laissée.","• La partie se garde toute seule."); change(F+'fr.md',"dans la ligne, et tenez bon quand les béliers approchent.","dans la ligne.")
change(F+'en.md','FIVE PEOPLES','SIX PEOPLES'); change(F+'en.md','Five peoples, five ways to play','Six peoples, six ways to play')
apres(F+'en.md',"war bears and the Frost Giant.\n","• The Restless, army of the dead: skeletons by the dozen, specters and the Bone Dragon.\n")
apres(F+'en.md',"and your army walks across.\n","• The Rising of the Restless: the dead climb out of the ground where you tap.\n")
change(F+'es.md','CINCO PUEBLOS','SEIS PUEBLOS'); change(F+'es.md','Cinco pueblos, cinco formas de jugar','Seis pueblos, seis formas de jugar')
apres(F+'es.md',"el Gigante de escarcha.\n","• Los Sin Reposo, ejército de los muertos: esqueletos a docenas, espectros y el Dragón de hueso.\n")
apres(F+'es.md',"tu ejército la cruza a pie.\n","• El Alzamiento de los Sin Reposo: los muertos salen de la tierra donde tocas.\n")
change(F+'es.md',"esculpidos uno a uno, con sus sombras y sus armaduras.","esculpidos uno a uno."); change(F+'es.md',"en la línea y resiste cuando lleguen los arietes.","en la línea."); change(F+'es.md',"• Bosques, lagos y costas, manadas de ciervos que cazar,","• Ciervos que cazar,")
for l in('fr','en','es'): d=re.search(r'## Description.*?```\n(.*?)\n```',E[F+l+'.md'],re.S)[1]; print('fiche',l,len(d)); assert len(d)<=4000,l
change('outils/ios/fiche-appstore.mjs',"horrorOrFearThemes: 'NONE'","horrorOrFearThemes: 'INFREQUENT'")
change(F+'reponses.md',"| Grossièretés, horreur, alcool,","| Horreur ou épouvante | **Peu fréquente** — un des six peuples est une armée de squelettes et de spectres, sans sang ni blessure |\n| Grossièretés, alcool,")
change('README.md','**Cinq civilisations.** Les','**Six civilisations.** Les')
s=E['README.md']; i=s.index('et les **Boréens** ('); k=s.index(').',i); E['README.md']=s[:i]+s[i+3:k]+") et les **Sans-Repos** (une armée\nde squelettes que son nécromancien relève : cryptes, pierres tombales, feux verts)."+s[k+2:]
change('README.md',"Gorvaks, les Astréens et les Boréens ont tout à eux","Gorvaks, les Astréens, les Boréens et les Sans-Repos ont tout à eux"); change('README.md',"le **Géant de givre**)","le **Géant de givre**,\nle **Dragon d’os**)")
# les essais
TT="'mage', 'boreen']"; NT="'mage', 'boreen', 'mort']"
change('test/da-troupes.test.js',"Astréens et Boréens : seize","Astréens, Boréens et Sans-Repos : seize"); change('test/da-troupes.test.js',TT,NT,9); change('test/da-troupes.test.js','.size === 64','.size === 80'); change('test/da-troupes.test.js','des cinq peuples','des six peuples')
change('test/langues-fiches.test.js',"TROUPES.length + 4 && egal(Object.keys(FICHES_CIV), ['solarien', 'orque', 'mage', 'boreen'])","TROUPES.length + 5 && egal(Object.keys(FICHES_CIV), ['solarien', 'orque', 'mage', 'boreen', 'mort'])")
change('test/debords.test.js',TT,NT,9); change('test/debords.test.js',"les cinq peuples y sont","les six peuples y sont"); change('test/debords.test.js',"Object.keys(DEBORDS).length === 5","Object.keys(DEBORDS).length === 6")
change('test/devant.test.js','des cinq peuples','des six peuples'); change('test/da-desert.test.js','/orques|mages|boreens/','/orques|mages|boreens|morts/',9)
change('test/boreens.test.js',"'atlante,solarien,orque,mage,boreen'","'atlante,solarien,orque,mage,boreen,mort'")
s=lire('test/sansrepos.test.js'); i=s.index("  check('en préparation, l’accueil ne le propose pas"); k=s.index('\n',i)+1
E['test/sansrepos.test.js']=s[:i]+"""  const types = ['villager', 'militia', 'spearman', 'archer', 'crossbowman', 'horseArcher', 'scout', 'knight', 'priest', 'pavoisier', 'frondeur', 'sapeur', 'ram', 'catapult', 'hydra', 'champion', 'bateauPeche', 'trireme', 'grandNavire'];
  check('il se choisit à l’accueil ; ses troupes et ses navires ont leurs planches et leur portrait, là et gardés hors ligne', !M.enPreparation && peuplesOfferts().includes(M)
    && types.every((t) => /^mor/.test(ficheCiv(t, 'mort').modele) && /portrait-mor-/.test(portraitDe(t, 'mort')) && fs.existsSync(path.join(RACINE, portraitDe(t, 'mort'))) && lire('sw.js').includes(portraitDe(t, 'mort'))));
"""+s[k:]
change('test/sansrepos.test.js','nomDe, textesDesTables } from','nomDe, portraitDe, textesDesTables } from'); change('test/sansrepos.test.js',"import { World } from '../js/game.js';\n","import { World } from '../js/game.js';\nimport { ficheCiv } from '../js/sprites.js';\n")
change('test/da-desert.test.js','accord && lus === 65','accord && lus === 78')
change('test/simulation.test.js','faites.length === 90','faites.length === 109')
change('test/reglages-integration.test.js','les six planches d’attente','les sept planches d’attente'); change('test/reglages-integration.test.js','planches.length === 6 &&','planches.length === 7 &&')
change('test/tour.test.js',"'mages-remparts', 'boreens-remparts']","'mages-remparts', 'boreens-remparts', 'morts-remparts']"); change('test/tour.test.js','poids < 103e6','poids < 126e6')
print({f:len(s)-len(lire(f)) for f,s in E.items()})
if not essai:
    for f,s in E.items(): open(J+f,'w',encoding='utf8').write(s)
