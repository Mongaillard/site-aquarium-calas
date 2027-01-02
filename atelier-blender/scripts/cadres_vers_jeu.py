# cadres_vers_jeu.py : les seize anneaux de sortie/cadres -> jeu/assets/interface/cadres.webp (4 × 4 cases de 256 px, l'ordre de js/blason.js) ;
# et l'étoffe des bannières -> jeu/assets/interface/etoffe.webp (des plis en ombre et en lumière, transparents).   python cadres_vers_jeu.py
import os,re,numpy as np
from PIL import Image, ImageFilter, ImageChops
ICI=os.path.dirname(os.path.abspath(__file__)); SO=ICI+'/../sortie/cadres/'; JEU=ICI+'/../../jeu/'
ORDRE=re.findall(r"'([\w-]+)'",re.search(r"ANNEAUX = \[(.*?)\]",open(JEU+'js/blason.js',encoding='utf8').read())[1]); C=256
def cadre(nom):
    im=Image.open(f'{SO}{nom}.png').convert('RGBA'); a=np.asarray(im).astype('f4')/255; c,al=a[...,:3],a[...,3:]
    l=(c@np.array((.3,.59,.11),'f4'))[...,None]; m=float((l*al).sum()/al.sum()); c=(m+(c-m)*1.22)*min(1.,(.66 if nom=='froid' else .44)/m); l=(c@np.array((.3,.59,.11),'f4'))[...,None]; c=l+(c-l)*1.22   # le même fond de teint pour tous : plus dense, plus contrasté
    p=np.concatenate([c.clip(0,1)*al,al],-1); q=Image.merge('RGBA',[Image.fromarray(p[...,i],'F').resize((C,C),Image.LANCZOS).point(lambda v:v*255).convert('L') for i in range(4)])
    b=np.asarray(q).astype('f4'); b[...,:3]=np.where(b[...,3:]>0,b[...,:3]*255/np.maximum(b[...,3:],1),0); q=Image.fromarray(b.clip(0,255).astype('u1')); r,g,bl,A=q.split()
    n=Image.merge('RGB',(r,g,bl)).filter(ImageFilter.UnsharpMask(1.1,70,1)); return Image.merge('RGBA',(*n.split(),A))
def planche():
    P=Image.new('RGBA',(4*C,4*C))
    for i,n in enumerate(ORDRE):
        if os.path.exists(f'{SO}{n}.png'): P.paste(cadre(n),(i%4*C,i//4*C))
        else: print('MANQUE',n)
    f=JEU+'assets/interface/cadres.webp'; P.save(f,quality=88,method=6,alpha_quality=92); print(f,os.path.getsize(f)//1024,'Ko')
def etoffe(L=600,H=160):
    y,x=np.mgrid[0:H,0:L].astype('f4'); q=np.random.RandomState(5); u=x/L; v=y/H
    o=sum(a*np.sin(2*np.pi*(f*u+.10*np.sin(2.1*v+ph)+.05*f*v)+ph) for f,a,ph in((2.2,.55,.4),(4.7,.34,2.2),(8.3,.15,4.1)))   # de grands plis qui tombent, un peu de biais
    o=o/abs(o).max(); tr=(np.sin(x*2*np.pi/3.1)*.5+np.sin(y*2*np.pi/2.7)*.5)*.035+q.normal(0,.022,(H,L)); g=o*.62+tr-.10*(2*v-1)
    a=np.where(g>0,g*.36,-g*.66).clip(0,.62); bord=np.minimum(np.minimum(v,1-v)*H/9,1); a=np.where(g>0,a*bord,a+(1-bord)*.22)
    c=np.where(g[...,None]>0,np.array((255,236,196)),np.array((18,8,3))); f=JEU+'assets/interface/etoffe.webp'
    Image.fromarray(np.dstack([c,(a*255)]).clip(0,255).astype('u1')).save(f,quality=60,method=6,alpha_quality=60); print(f,os.path.getsize(f)//1024,'Ko')
planche(); etoffe()
