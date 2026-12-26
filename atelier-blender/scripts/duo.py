import sys
from PIL import Image,ImageDraw,ImageFont
S=__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))); v=sys.argv[1]
a,b=[Image.open(f'{S}/rendus/{k}_{v}.png').convert('RGB') for k in('avant','apres')]
W=Image.new('RGB',(a.width*2+12,a.height),(255,255,255)); W.paste(a,(0,0)); W.paste(b,(a.width+12,0)); d=ImageDraw.Draw(W)
import glob
f=[p for p in glob.glob('/usr/share/fonts/truetype/**/*Bold.ttf',recursive=True) if 'Sans' in p]; F=ImageFont.truetype(sorted(f)[0],40) if f else ImageFont.load_default(40)
d.text((32,28),"Aujourd'hui dans le jeu",font=F,fill='white'); d.text((a.width+44,28),"Essai Blender",font=F,fill='white'); W.save(f'{S}/rendus/avant_apres_{v}.png')
