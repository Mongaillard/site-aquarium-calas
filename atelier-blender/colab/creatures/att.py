import time,os
from PIL import Image
def att(fs,t=90,l=2200):
    """attend que les images soient finies et stables, les empile dans gros.jpg"""
    fs=['/content/'+f for f in fs]; d=time.time(); ok=lambda f:os.path.exists(f) and time.time()-os.path.getmtime(f)>1.5
    while time.time()-d<t and not all(map(ok,fs)): time.sleep(1)
    L=[Image.open(f).convert('RGB') for f in fs if ok(f)]; print('pret',[f for f in fs if ok(f)])
    if not L: return
    L=[a.resize((l,int(a.height*l/a.width))) for a in L]; W=Image.new('RGB',(l,sum(a.height for a in L))); y=0
    for a in L: W.paste(a,(0,y)); y+=a.height
    W.save('/content/gros.jpg',quality=86)
