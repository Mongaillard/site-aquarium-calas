import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from bvh import *; from PIL import Image,ImageDraw; S=__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
def planche(f,a,b,pas,out,cols=16,Hh=150):
    N,pa,P,G,dt=lire(f'{S}/mocap/{f}.bvh'); ix={n:i for i,n in enumerate(N)}; h=P[0].max(0)[2]-P[0].min(0)[2]; L=list(range(a,min(b,len(P)),pas)); rows=(len(L)+cols-1)//cols; W=Image.new('RGB',(cols*110,rows*Hh*2+rows*6),(250,250,250)); d=ImageDraw.Draw(W); sol=P[1:,:,2].min()
    for q,i in enumerate(L):
        hp=P[i,ix['LeftUpLeg']]-P[i,ix['RightUpLeg']]; cx,cy=q%cols*110+55,(q//cols)*(Hh*2+6)
        for vue in(0,1):
            for k,p in enumerate(pa):
                if p<0 or 'LHip' in N[k] or 'RHip' in N[k]: continue
                def pr(z): u=z-P[i,0]; return (cx+(u[0] if vue==0 else u[1])*120/h, cy+Hh*vue+Hh-8-(z[2]-sol)*120/h)
                c=(200,40,40) if N[k].startswith('Right') or 'RThumb' in N[k] else (40,80,200) if N[k].startswith('Left') else (40,40,40); d.line([pr(P[i,p]),pr(P[i,k])],fill=c,width=2)
        d.text((cx-50,cy+2),str(i),fill=(0,0,0))
    W.save(out)
if __name__=='__main__': planche(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5])
