# tournette_monte.py <nom> <dossier des vues> [hauteur] [qualité] : réunit les vues de tournette.py en un seul fichier, jeu/assets/tours/<nom>.json
# (en JSON, comme tout ce que la page partagée doit pouvoir donner à ses visiteurs ; chaque vue y est un webp qu'on développe à part)
import sys,os,io,json,base64,glob; from PIL import Image
nom,ou=sys.argv[1:3]; H=int(sys.argv[3]) if len(sys.argv)>3 else 800; q=int(sys.argv[4]) if len(sys.argv)>4 else 80; F=sorted(glob.glob(f'{ou}/{nom}-??.png')); I=[]; JEU=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','jeu','assets','tours')
for f in F:
    im=Image.open(f).convert('RGBA'); L=round(im.width*H/im.height); p=im.convert('RGBa').resize((L,H),Image.LANCZOS).convert('RGBA'); b=io.BytesIO(); p.save(b,'WEBP',quality=q,alpha_quality=85,method=6); I.append(base64.b64encode(b.getvalue()).decode())
os.makedirs(JEU,exist_ok=True); s=os.environ.get('SORTIE') or f'{JEU}/{nom}.json'; json.dump(dict(largeur=L,hauteur=H,images=I),open(s,'w'),separators=(',',':')); print(nom,len(I),'vues',L,H,os.path.getsize(s)//1024,'Ko')
