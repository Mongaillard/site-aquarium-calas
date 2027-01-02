from PIL import Image; import glob,os
S=__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))+'/'; os.makedirs(S+'gg',exist_ok=True); [os.remove(f) for f in glob.glob(S+'gg/*')]
M=sorted(glob.glob(S+'film/gpm_*.png')); A=sorted(glob.glob(S+'film/gpa_*.png')); print(len(M),len(A)); n=0
# marche : 32 images pour 1,08 s ; attaque : 30 images pour 1,25 s ; lecture à 25 images/s, attaque puis courte garde
for i in range(96):
    W=Image.new('RGB',(920,520)); W.paste(Image.open(M[i%len(M)]).convert('RGB'),(0,0)); j=i%48; W.paste(Image.open(A[j if j<len(A) else len(A)-1]).convert('RGB'),(460,0)); W.save(f'{S}gg/{n:03d}.png'); n+=1
