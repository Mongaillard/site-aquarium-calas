# branche_creatures.py : met dans le jeu les sept créatures qui remplacent le Mercenaire atlante, une par peuple (atelier-blender/scripts/creatures.py).
# À lancer une fois leurs images livrées ; s'arrête si une manque. (« essai » : dit ce qui manque et n'écrit rien ; « quand-meme » : écrit malgré tout — sur une copie, avec JEU=…/)
# Rien ne change dans les règles : même prix, même force, même déblocage que l'Atlante ; seuls le corps, le nom et la description sont propres à chaque peuple.
import re,os,sys
ICI=os.path.dirname(os.path.abspath(__file__)); J=os.environ.get('JEU') or os.path.join(ICI,'../jeu/'); essai='essai' in sys.argv
# peuple : (préfixe de modèle, planche, nom, pluriel, description) puis (anglais : singulier, pluriel, description) et (espagnol)
T={'solarien':('sol','sol-croco','Gardien crocodile','Gardiens crocodiles','Homme-crocodile des temples du fleuve : robuste, et sa fourche de bronze tient la cavalerie à distance.',
   ('Crocodile Guardian','Crocodile Guardians','A crocodile-man from the river temples: sturdy, and his bronze fork keeps cavalry at bay.'),('Guardián cocodrilo','Guardianes cocodrilo','Hombre cocodrilo de los templos del río: robusto, y su horca de bronce mantiene a raya a la caballería.')),
 'orque':('orc','orc-crapaud','Crapaud de guerre','Crapauds de guerre','Un colosse des marais, un crâne de sanglier sur l’épaule : robuste, et sa pique barbelée tient la cavalerie à distance.',
   ('War Toad','War Toads','A brute from the swamps with a boar skull on his shoulder: sturdy, and his barbed pike keeps cavalry at bay.'),('Sapo de guerra','Sapos de guerra','Un coloso de los pantanos con un cráneo de jabalí al hombro: robusto, y su pica con púas mantiene a raya a la caballería.')),
 'mage':('mag','mage-hibou','Veilleur hibou','Veilleurs hiboux','Homme-hibou en cuirasse d’argent, drapé dans ses ailes : robuste, et sa hallebarde de lune tient la cavalerie à distance.',
   ('Owl Warden','Owl Wardens','An owl-man in a silver breastplate, cloaked in his own wings: sturdy, and his moon halberd keeps cavalry at bay.'),('Vigía búho','Vigías búho','Hombre búho con coraza de plata, envuelto en sus alas: robusto, y su alabarda lunar mantiene a raya a la caballería.')),
 'boreen':('nor','nor-morse','Harponneur morse','Harponneurs morses','Homme-morse venu de la banquise : robuste, et son harpon d’ivoire tient la cavalerie à distance.',
   ('Walrus Harpooner','Walrus Harpooners','A walrus-man from the pack ice: sturdy, and his ivory harpoon keeps cavalry at bay.'),('Arponero morsa','Arponeros morsa','Hombre morsa llegado de la banquisa: robusto, y su arpón de marfil mantiene a raya a la caballería.')),
 'mort':('mor','mor-epouvantail','Épouvantail','Épouvantails','Un épouvantail que les feux verts ont éveillé : robuste, et sa fourche rouillée tient la cavalerie à distance.',
   ('Scarecrow','Scarecrows','A scarecrow the green fires have awakened: sturdy, and his rusty pitchfork keeps cavalry at bay.'),('Espantapájaros','Espantapájaros','Un espantapájaros que los fuegos verdes han despertado: robusto, y su horca oxidada mantiene a raya a la caballería.')),
 'samourai':('sam','sam-kappa','Kappa','Kappas','Esprit des rivières à carapace de tortue : robuste, et sa lance à crochets tient la cavalerie à distance.',
   ('Kappa','Kappas','A river spirit with a turtle shell: sturdy, and his hooked spear keeps cavalry at bay.'),('Kappa','Kappas','Espíritu de los ríos con caparazón de tortuga: robusto, y su lanza de ganchos mantiene a raya a la caballería.')),
 'ocelan':('jun','jun-chauve','Guerrier chauve-souris','Guerriers chauves-souris','Homme chauve-souris des grottes sacrées : robuste, et sa lance d’obsidienne tient la cavalerie à distance.',
   ('Bat Warrior','Bat Warriors','A bat-man from the sacred caves: sturdy, and his obsidian spear keeps cavalry at bay.'),('Guerrero murciélago','Guerreros murciélago','Hombre murciélago de las cuevas sagradas: robusto, y su lanza de obsidiana mantiene a raya a la caballería.'))}
def lire(f): return open(J+f,encoding='utf8').read()
E={}
def change(f,a,b,n=1):
    s=E.get(f) or lire(f); assert s.count(a)>=1,(f,a[:90]); E[f]=s.replace(a,b,n)
def ligne_apres(f,a,b):
    s=E.get(f) or lire(f); assert a in s,(f,a[:90]); i=s.index(a); k=s.index('\n',i)+1; E[f]=s[:k]+b+s[k:]
la=lambda f:os.path.exists(J+f); G=('ombre','marche','marche-virage','repos','attaque','touche','mort')
manque=[f for t in T.values() for f in(f'assets/portrait-{t[1]}.webp',f'assets/troupes/{t[1]}.json',*(f'assets/troupes/{t[1]}-{g}.webp' for g in G),f'assets/vue360/{t[1]}.bin',f'assets/vue360/{t[1]}.webp',f'assets/vue360/{t[1]}-gestes.bin') if not la(f)]
print('manque :',manque)
if manque and not essai and 'quand-meme' not in sys.argv: sys.exit(1)
AV="      triton: { name: 'Mercenaire atlante', pluriel: 'Mercenaires atlantes' },\n"; s=lire('js/config.js'); assert s.count(AV)==7
for c,(p,n,nom,pl,d,en,es) in T.items():
    i=s.index(f"id: '{c}', name:"); k=s.index(AV,i); s=s[:k]+f"      triton: {{ name: '{nom}', pluriel: '{pl}', desc: '{d}' }},\n"+s[k+len(AV):]; m=re.compile(r"    portraits: \{\n").search(s,k); q=s.index("    },\n",m.end()); b=s[m.end():q]; h=b.index("      hydra: "); s=s[:m.end()+h]+f"      triton: 'assets/portrait-{n}.webp',\n"+s[m.end()+h:]
E['js/config.js']=s
s=lire('js/sprites.js')
for c,t in T.items(): i=s.index(f"\n  {c}: {{\n",s.index('const IMAGES_CIV = {')); k=s.index('    unites: {\n',i); m=re.compile(rf"hydra: '{t[0]}Hydra'").search(s,k); s=s[:m.start()]+f"triton: '{t[0]}Triton', "+s[m.start():]
E['js/sprites.js']=s
for c,t in T.items(): change('js/modele3d.js',f"{t[0]}Hydra: '",f"{t[0]}Triton: '{t[1]}', {t[0]}Hydra: '")
# leur or, leur laque et leur jade se teignent comme chez les autres troupes de leur peuple ; le fer du crapaud comme celui des Gorvaks ; l'épouvantail n'a rien à teindre
change('js/teintures.js',"  triton: [],\n","  triton: [],\n  norTriton: [], morTriton: [],   // (le morse : ni sa peau, ni son cuir ; l'épouvantail : de la paille et de la toile)\n")
change('js/teintures.js',"'orcPavoisier', 'orcFrondeur', 'orcSapeur', 'orcHydra'].map((m) => [m, CUIR])","'orcPavoisier', 'orcFrondeur', 'orcSapeur', 'orcTriton', 'orcHydra'].map((m) => [m, CUIR])")
change('js/teintures.js',"'samChampion', 'samPriest', 'samPavoisier', 'samFrondeur', 'samSapeur', 'samHydra']","'samChampion', 'samPriest', 'samPavoisier', 'samFrondeur', 'samSapeur', 'samTriton', 'samHydra']")
change('js/teintures.js',"'junChampion', 'junPriest', 'junPavoisier', 'junFrondeur', 'junSapeur', 'junHydra']","'junChampion', 'junPriest', 'junPavoisier', 'junFrondeur', 'junSapeur', 'junTriton', 'junHydra']")
change('js/teintures.js',"'magChampion', 'magPriest', 'magPavoisier', 'magFrondeur', 'magSapeur', 'magHydra']","'magChampion', 'magPriest', 'magPavoisier', 'magFrondeur', 'magSapeur', 'magTriton', 'magHydra']")
change('js/teintures.js',"  // Le Mercenaire atlante : des écailles","  // L'Atlante : des écailles")
# la fiche : chacun a son arme
R=('Un fantassin robuste au trident, entre les {militia:p} et les {champion:p}.','Un fantassin robuste à l’arme longue, entre les {militia:p} et les {champion:p}.'); change('js/fiches-troupes.js',R[0],R[1])
for l,x in dict(en=('with a trident','with a polearm'),es=('con tridente','con arma larga')).items():
    f=f'js/langues/{l}/fiches.js'; s=E.get(f) or lire(f); i=s.index(f'"{R[0]}"'); k=s.index('\n',i); a=s[i:k]; assert x[0] in a,a; E[f]=s[:i]+a.replace(R[0],R[1]).replace(x[0],x[1])+s[k:]
# les noms et les descriptions dans les deux langues
for n,l in enumerate(('en','es')):
    f=f'js/langues/{l}/reglages.js'; s=lire(f); L=''.join(f'  "{t[2]}": "{t[5+n][0]}",\n  "{t[3]}": "{t[5+n][1]}",\n  "{t[4]}": "{t[5+n][2]}",\n' for t in T.values()); i=s.index('  "Mercenaire atlante": '); k=s.index('\n',s.index('  "Mercenaires atlantes": ',i))+1; s=s[:i]+L+s[k:]
    M=''.join(f'  "{t[2]}|{t[3]}": {{ "one": "{t[5+n][0]}", "other": "{t[5+n][1]}" }},\n' for t in T.values()); i=s.index('  "Mercenaire atlante|Mercenaires atlantes": '); k=s.index('\n',i)+1; E[f]=s[:i]+M+s[k:]
# ce que l'application garde hors ligne
s=lire('sw.js')
for c,t in T.items():
    p=t[1].split('-')[0]; m=[m for m in re.finditer(rf"  '\./assets/portrait-{p}-[\w-]+\.webp',\n",s)][-1]; s=s[:m.end()]+f"  './assets/portrait-{t[1]}.webp',\n"+s[m.end():]; d=s.index('const PLUS_TARD = ['); m=[m for m in re.finditer(rf"  '\./assets/troupes/{p}-[\w-]+\.(?:json|webp)',\n",s) if m.start()>d][-1]
    s=s[:m.end()]+f"  './assets/troupes/{t[1]}.json',\n"+''.join(f"  './assets/troupes/{t[1]}-{g}.webp',\n" for g in G)+s[m.end():]
E['sw.js']=s
# les essais
change('test/da-accueil.test.js',"portraitDe('triton', 'solarien') === 'assets/portrait-triton.webp'","portraitDe('triton', 'solarien') === 'assets/portrait-sol-croco.webp' && portraitDe('triton', 'atlante') === 'assets/portrait-triton.webp'"); change('test/da-accueil.test.js','Depuis le portrait du Mercenaire atlante','Depuis le portrait de l’Atlante et des créatures')
change('test/simulation.test.js',"nomDe('triton', 'solarien', 2) === 'Mercenaires atlantes'","nomDe('triton', 'solarien', 2) === 'Gardiens crocodiles'")
change('test/boutique.test.js',"t.includes('Mercenaire atlante')","t.includes('Gardien crocodile')"); change('test/boutique.test.js','/Mercenaire atlante<','/Gardien crocodile<')
for f in('kazeens','ocelans'): change(f'test/{f}.test.js','.portraits).length === 19','.portraits).length === 20')
change('test/langues-es.test.js','Mercenarios atlantes','Guardianes cocodrilo'); change('test/langues-es.test.js','|Sphinx|Ninja|Dojo|','|Sphinx|Ninja|Dojo|Kappas?|'); change('test/langues.test.js','Atlantean Mercenaries','Crocodile Guardians'); change('test/langues-fiches.test.js','Atlantean Mercenaries (+6)','Crocodile Guardians (+6)')
print({f:len(s)-len(lire(f)) for f,s in E.items()})
if not essai:
    for f,s in E.items(): open(J+f,'w',encoding='utf8').write(s)
