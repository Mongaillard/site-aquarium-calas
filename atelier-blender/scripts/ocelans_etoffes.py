# ocelans_etoffes.py : les étoffes des bâtiments océlans, d'après l'image de référence : la bannière au soleil carré, la tenture à glyphes, le tapis à filets d'or, la draperie de la forge.
# Écrit broderies/oce-*.png et leur relief (-rel). À relancer si l'on change un dessin : python ocelans_etoffes.py
import os,numpy as np
from PIL import Image,ImageDraw,ImageFilter
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','broderies'); BLEU=np.array((14,31,118.)); OR=np.array((226,158,58.))
def ecrit(nom,w,h,dessin,use=.10,g=1):
    """dessin(d, e) trace l'or en blanc sur un masque ; la trame, l'usure et les ombres du tissu viennent ensuite"""
    k=2; m=Image.new('L',(w*k,h*k),0); dessin(ImageDraw.Draw(m),k); m=np.asarray(m.resize((w,h),Image.LANCZOS),float)/255; R=np.random.default_rng(g); f=lambda s:np.asarray(Image.fromarray((R.random((max(2,h//s),max(2,w//s)))*255).astype('u1')).resize((w,h),Image.BICUBIC),float)/255
    n=.5*f(90)+.3*f(24)+.2*f(6); y,x=np.mgrid[:h,:w]; tr=.5+.25*np.sin(x*pi_/1.6)+.25*np.sin(y*pi_/1.6); us=np.clip((f(14)*.6+f(4)*.4-(1-use*1.9))/.10,0,1); m=m*(1-us*.85); C=BLEU*(.72+.56*n)[...,None]*(1-m[...,None])+OR*(.70+.50*f(9))[...,None]*m[...,None]; C*=(.86+.20*tr)[...,None]
    Image.fromarray(np.clip(C,0,255).astype('u1')).save(f'{D}/oce-{nom}.png'); r=Image.fromarray(np.clip(95+110*m+34*(tr-.5),0,255).astype('u1')).filter(ImageFilter.GaussianBlur(.8)); r.save(f'{D}/oce-{nom}-rel.png')
pi_=np.pi
def soleil(d,k,cx,cy,u):
    """le soleil carré : la cour, l'enceinte, quatre tours, des rayons brisés"""
    B=lambda x0,y0,x1,y1,c=255:d.rectangle([(cx+x0*u)*k,(cy+y0*u)*k,(cx+x1*u)*k,(cy+y1*u)*k],fill=c)
    B(-4.2,-5.0,4.2,5.0); B(-2.9,-3.6,2.9,3.6,0); B(-2.0,-2.7,2.0,2.7); B(-.75,-1.25,.75,1.25,0)
    for s in(-1,1):
        B(-1.35,s*7 -2.6,1.35,s*7+2.6); B(-.45,s*7.2-1.5,.45,s*7.2+1.5,0); B(*(sorted((s*4.2,s*7.1))[0],-1.5,sorted((s*4.2,s*7.1))[1],1.5)); a,b=sorted((s*6.4,s*7.6)); B(a,-2.1,b,2.1); a,b=sorted((s*5.4,s*6.6)); B(a,-.5,b,.5,0)
        for q in(-1,1): a,b=sorted((q*3.1,q*5.1)); c,e=sorted((s*4.4,s*6.0)); B(a,c,b,e); a,b=sorted((q*3.7,q*4.5)); c,e=sorted((s*4.7,s*5.3)); B(a,c,b,e,0); a,b=sorted((q*5.2,q*6.2)); c,e=sorted((s*2.9,s*4.0)); B(a,c,b,e); a,b=sorted((q*2.0,q*2.9)); c,e=sorted((s*6.2,s*8.2)); B(a,c,b,e)
def banniere(d,k): d.rectangle([0,0,400*k,1060*k],fill=255); d.rectangle([30*k,0,370*k,1026*k],fill=0); soleil(d,k,200,490,19)
def clef(d,k,x,y,w,h,e,s=1):
    P=[(0,h),(0,0),(w,0),(w,h*.72),(w*.42,h*.72),(w*.42,h*.38)]; P=[((x+(p if s>0 else w-p))*k,(y+q)*k) for p,q in P]; d.line(P,fill=255,width=int(e*k),joint='curve')
def tenture(d,k):
    w=480
    for y,h in((250,9),(292,7),(505,9),(560,7),(640,7)): d.rectangle([0,y*k,w*k,(y+h)*k],fill=255)
    for i in range(16): d.rectangle([(8+i*30)*k,268*k,(22+i*30)*k,284*k],fill=255)
    x=14
    for i in range(4):
        if i%2==0: clef(d,k,x+8,325,82,155,15,1 if i else -1)
        else: d.rectangle([(x+10)*k,322*k,(x+96)*k,488*k],fill=255); d.rectangle([(x+26)*k,340*k,(x+80)*k,470*k],fill=0); d.rectangle([(x+40)*k,360*k,(x+66)*k,450*k],fill=255)
        x+=116
    for i in range(14): d.rectangle([(6+i*34)*k,580*k,(24+i*34)*k,632*k],fill=255)
def tapis(d,k):
    w=480
    for x,l in((26,7),(110,4),(128,4),(348,4),(366,4),(447,7)): d.rectangle([x*k,0,(x+l)*k,900*k],fill=255)
    for y,h in((120,7),(140,4),(300,4),(470,7),(490,4),(660,4),(790,9),(812,5),(850,9)): d.rectangle([0,y*k,w*k,(y+h)*k],fill=255)
    for i in range(12): d.rectangle([(8+i*40)*k,826*k,(26+i*40)*k,842*k],fill=255)
def draperie(d,k):
    w=1200; d.rectangle([0,0,w*k,16*k],fill=255); d.rectangle([0,238*k,w*k,260*k],fill=255)
    for i in range(12): clef(d,k,18+i*100,70,60,112,10,1 if i%2 else -1)
    d.rectangle([0,34*k,w*k,40*k],fill=255); d.rectangle([0,212*k,w*k,218*k],fill=255)
def uni(d,k): d.rectangle([0,600*k,400*k,640*k],fill=255)
if __name__=='__main__': ecrit('uni',400,660,uni,.06,5); ecrit('soleil',400,1060,banniere,.09,1); ecrit('tenture',480,760,tenture,.12,2); ecrit('tapis',480,900,tapis,.10,3); ecrit('draperie',1200,260,draperie,.10,4)
