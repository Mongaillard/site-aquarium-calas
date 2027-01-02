import sys,glob; from PIL import Image
S=__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))); out=sys.argv[1]; R=[sorted(glob.glob(f'{S}/film/{p}_*.png')) for p in sys.argv[2:]]; w,h=Image.open(R[0][0]).size; W=Image.new('RGB',(w*max(map(len,R)),h*len(R)))
for r,L in enumerate(R):
    for i,f in enumerate(L): W.paste(Image.open(f).convert('RGB'),(i*w,r*h))
W.save(f'{S}/rendus/{out}.png'); print(W.size)
