#!/bin/bash
# v.sh <troupe> <gestes:vues[,...]> <nom> [zoom] : un essai cadre de pres, et son image
cd /content/depot; CARTE=1 DUREE=${DUREE:-300} PAS=${PAS:-12} ECH=${ECH:-14} L=${L:-460} HT=${HT:-600} ZOOM=${4:-1.7} BAS=.90 bash /content/e.sh $1 $2 /content/$3.png
L=${L:-460} HT=${HT:-600} python3 - /content/$3 ${COLS:-4} <<'PY'
import sys,os
from PIL import Image
n,c=sys.argv[1],int(sys.argv[2]); im=Image.open(n+'.png').convert('RGB'); L,H=int(os.environ['L']),int(os.environ['HT']); q=[im.crop((i*L,j*H,i*L+L,j*H+H)) for j in range(im.height//H) for i in range(im.width//L)]; c=min(c,len(q)); W=Image.new('RGB',(c*L,-(-len(q)//c)*H))
for i,x in enumerate(q): W.paste(x,(i%c*L,i//c*H))
W.save(n+'.jpg',quality=88)
PY
