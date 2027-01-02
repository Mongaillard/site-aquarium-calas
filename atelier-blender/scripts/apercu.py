from PIL import Image; import glob
S=__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))+'/'; W=Image.new('RGB',(2500,680))
for r,d in enumerate(('avant','apres')):
    F=sorted(glob.glob(f'{S}cap_{d}/*.png'))
    for q,i in enumerate((60,120,130,140,160)):
        if i<len(F): W.paste(Image.open(F[i]).convert('RGB').crop((110,210,610,550)),(q*500,r*340))
W.save(S+'rendus/cap.png')
