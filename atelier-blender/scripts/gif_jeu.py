from PIL import Image,ImageDraw,ImageFont; import glob,os
S=__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))+'/'; os.makedirs(S+'gj',exist_ok=True); A,B=(sorted(glob.glob(f'{S}cap_{d}/*.png')) for d in('avant','apres'))
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',24)
for i in range(min(len(A),len(B))):
    W=Image.new('RGB',(560,684),(20,24,30))
    for r,(F,t) in enumerate(((A,'Avant'),(B,'Après'))):
        W.paste(Image.open(F[i]).convert('RGB').crop((60,214,620,554)),(0,r*344)); d=ImageDraw.Draw(W); w=d.textlength(t,font=f); d.rounded_rectangle([10,r*344+10,30+w,r*344+46],8,fill=(15,18,24)); d.text((20,r*344+13),t,font=f,fill=(255,255,255))
    W.save(f'{S}gj/{i:03d}.png')
