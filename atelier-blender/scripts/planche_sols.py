from PIL import Image; import sys,os; S=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); L=[n for n in('herbe','herbe-sombre','terre','sable','eau') if os.path.exists(f'{S}/sortie/sol-{n}.png')]
W=Image.new('RGB',(415*len(L),1030))
for k,n in enumerate(L):
    I=Image.open(f'{S}/sortie/sol-{n}.png').convert('RGB'); T=Image.new('RGB',(1024,1024)); [T.paste(I,(x,y)) for x in range(0,1024,I.width) for y in range(0,1024,I.height)]; W.paste(T.crop((0,0,410,1024)),(k*415,0))
W.save(sys.argv[1])
