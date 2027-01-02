# interface_vers_jeu.py : les pièces de interface.py, prêtes pour la page (jeu/assets/interface/*.webp).
import os; from PIL import Image
ICI=os.path.dirname(os.path.abspath(__file__)); D=os.path.join(ICI,'..','sortie','interface'); J=os.path.join(ICI,'..','..','jeu','assets','interface'); os.makedirs(J,exist_ok=True)
for n in ('cadre','filet','barre','anneau','bouton-or','bouton-fer','bouton-rouge','cuir','parchemin'):
    p=os.path.join(D,n+'.png')
    if not os.path.exists(p): continue
    i=Image.open(p)
    if n=='barre': c=i.crop((i.width//2,0,i.width//2+1,i.height)); i=c.resize((24,i.height),Image.NEAREST)   # (elle se répète : sans ses bouts)
    t=n in('cuir','parchemin'); i=i.convert('RGB') if t else i; s=os.path.join(J,n+'.webp'); i.save(s,quality=80 if t else 90,method=6); print(n,i.size,os.path.getsize(s))
