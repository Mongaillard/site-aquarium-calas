# icones_vers_jeu.py : les objets de sortie/icones réunis en une planche (assets/interface/icones.webp) et leur ordre écrit dans js/icones-objets.js.
# Chacun reçoit un fin contour d'ombre : il se lit sur le cuir comme sur le parchemin.
import os,re; from PIL import Image,ImageFilter,ImageEnhance,ImageChops
ICI=os.path.dirname(os.path.abspath(__file__)); D=os.path.join(ICI,'..','sortie','icones'); JEU=os.path.join(ICI,'..','..','jeu'); C=128; N=8
noms=[x for l in re.findall(r"^@icone\(([^)]*)\)",open(os.path.join(ICI,'icones3d.py')).read(),re.M) for x in re.findall(r"'([A-Za-z]+)'",l)]+['ligue%d'%i for i in range(1,11)]
def case(n):
    a=Image.open(f'{D}/{n}.png').convert('RGBA').resize((C-8,C-8),Image.LANCZOS); g=Image.new('RGBA',(C,C)); g.paste(a,(4,4)); al=g.getchannel('A'); r=ImageEnhance.Contrast(ImageEnhance.Color(g.convert('RGB')).enhance(1.18)).enhance(1.06); r.putalpha(al)
    bord=al.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.5)).point(lambda v:int(v*.80)); o=Image.new('RGBA',(C,C),(24,12,4,0)); o.putalpha(bord); return Image.alpha_composite(o,r)
G=['puits','ossements']   # (au bas de la planche, en 2 × 2 cases : ce qui se pose sur la carte, js/rendu-pouvoirs.js)
L=-(-len(noms)//N); im=Image.new('RGBA',(N*C,(L+2)*C))
for i,n in enumerate(G):
    a=Image.open(f'{D}/{n}.png').convert('RGBA').resize((2*C,2*C),Image.LANCZOS); al=a.getchannel('A'); r=ImageEnhance.Contrast(ImageEnhance.Color(a.convert('RGB')).enhance(1.12)).enhance(1.05); r.putalpha(al); im.paste(r,(2*C*i,L*C))
for i,n in enumerate(noms): im.paste(case(n),(i%N*C,i//N*C))
im.save(f'{JEU}/assets/interface/icones.webp',quality=88,method=6,alpha_quality=92)
lignes='\n'.join('  '+' '.join(f"'{n}'," for n in noms[i:i+N]) for i in range(0,len(noms),N))
open(f'{JEU}/js/icones-objets.js','w').write(f"""// Écrit par atelier-blender/scripts/icones_vers_jeu.py : les pictogrammes rendus en vrais objets, dans l'ordre
// de la planche assets/interface/icones.webp ({N} par ligne, cases de {C} pixels). Voir iconeSVG, js/icones.js.
export const PLANCHE_OBJETS = {{ image: 'assets/interface/icones.webp', case: {C}, colonnes: {N}, lignes: {L+2},
  grands: {{ {', '.join(f'{n}: [{2*C*i}, {L*C}, {2*C}, {2*C}]' for i,n in enumerate(G))} }} }};
export const OBJETS = [
{lignes}
];
"""); print(len(noms),L,os.path.getsize(f'{JEU}/assets/interface/icones.webp'))
