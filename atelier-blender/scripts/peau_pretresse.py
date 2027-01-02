# peau_pretresse.py : les peaux de la prêtresse au serpent et de la cueilleuse, tirées de celle de la chasseresse : le reste de bande verte effacé, le teint plus clair, les lèvres rouges, deux traits rouges sur chaque joue (posés au même point du visage sur la vue de face et sur le profil)
#   $PY peau_pretresse.py [pretresse|cueilleuse]        (Python de Blender) -> visages/jun-<nom>-peau.png et -relief.png
import sys,numpy as np
from PIL import Image,ImageDraw
from skimage import color
from scipy.ndimage import grey_closing,gaussian_filter as fl,median_filter
from jungle import *; import visages,shutil,poils_neufs as PN
D='../visages/'; DEC=567; NOM=next((a for a in sys.argv[1:] if a in('pretresse','cueilleuse')),'pretresse')
# les traits rouges d'une joue : (de, à, épaisseur), en points de l'image, comptés depuis le milieu du visage
TRAITS={'pretresse':(((74,389),(131,376),9.5),((82,409),(122,401),7.)),'cueilleuse':(((52,364),(154,348),24.),((88,364),(93,440),10.),((116,360),(120,428),10.))}[NOM]
im=np.asarray(Image.open(D+'jun-chasseresse-peau.png').convert('RGB'))/255.; H=im.shape[0]//3; a=im[2*H:].copy(); h,w=a.shape[:2]
def masque(P,bord): I=Image.new('L',(w,h),0); [ImageDraw.Draw(I).polygon([tuple(p) for p in p_],fill=255) for p_ in P]; return np.clip(fl(np.asarray(I)/255.,bord)*1.6-.3,0,1)
lab=color.rgb2lab(a); M=masque([[(134,322),(505,322),(505,402),(400,398),(322,392),(240,398),(134,384)],[(633,318),(900,318),(900,398),(720,402),(633,398)]],5)
pc=(1-M)*((lab[...,2]>15)&(lab[...,1]>7)&(lab[...,0]>34)&(np.mgrid[:h,:w][0]<520))+1e-6
for k in(1,2):      # la couleur : reprise du front et de la joue, sans marche
    c=lab[...,k]; n=fl(c*pc,24)/fl(pc,24); lab[...,k]=c*(1-M)+(n+(c-fl(c,3))*.35)*M
L_=lab[...,0]; cl=grey_closing(L_,(13,1)); bas=fl(cl,(3,2)); lab[...,0]=L_*(1-M)+(bas+np.clip(L_-fl(L_,2.5),-2.2,2.2))*M
a=np.clip(color.lab2rgb(lab),0,1)
# les traits : place mesurée sur la tête en volume
import tenues; tenues.DROIT=True; from troupe import vide,matieres_tenues; vide(); X=matieres_tenues(); matieres_jungle(X); A=corps_sam(X,.36,.28,'jun-chasseresse',sexe='female',tete=1.03,nue=True); bv=visages._peau_bvh(A); q=PN._lieu(A); p0,p1=np.array(q(0,380,1200)),np.array(q(0,380,1300))
def prof(dx,v): p=np.array(q(dx,v,1100)); h_=bv.ray_cast(V((p[0],p[1]-.2,p[2])),V((0,1,0)))[0]; return 1200+100*(h_.y-p0[1])/(p1[1]-p0[1]) if h_ else None
F=ImageDraw.Draw(F_:=Image.new('L',(w*3,h*3),0)); mi=319
for (x0,y0),(x1,y1),ep in TRAITS:
    s_=np.linspace(0,1,40); dx=x0+(x1-x0)*s_; v=y0+(y1-y0)*s_; e=ep*np.sqrt(np.clip(1-(2*s_-1)**(4 if ep<15 else 10),0,1))/2+(1 if ep<15 else 1.5); n=np.array([-(y1-y0),x1-x0],float); n/=np.linalg.norm(n)
    bo=[np.stack([dx+n[0]*e*k,v+n[1]*e*k],1) for k in(1,-1)]; P=np.concatenate([bo[0],bo[1][::-1]])
    for s in(1,-1): F.polygon([((mi+s*x)*3,y*3) for x,y in P],fill=255)
    Z=[(prof(x,y),y) for x,y in P]; print('trait :',[round(z,1) for z,_ in Z[::20] if z]); F.polygon([((z-DEC)*3,y*3) for z,y in Z if z is not None],fill=255)
tr=fl(np.asarray(F_.resize((w,h),1))/255.,.9); rg=np.random.default_rng(4); g=fl(rg.normal(0,1,(h,w)),1.6); g/=g.std(); tr=np.clip(tr*(.86+.13*g),0,1)[...,None]; lu=(a.mean(2)/np.maximum(fl(a.mean(2),14),.05))[...,None]; a=a*(1-tr*.88)+np.array([.50,.085,.055] if NOM=='pretresse' else [.34,.050,.034])*lu*tr*.88
# les lèvres : plus rouges, sans toucher au tour
hs=color.rgb2hsv(a); yy,xx=np.mgrid[:h,:w]
for cx,rx in((mi,70),(662,46)):
    e=np.clip(1.25-np.hypot((xx-cx)/rx,(yy-491)/31),0,.35)/.35; lb=color.rgb2lab(a); r=np.clip((lb[...,1]-fl(lb[...,1],30))/7.,0,1)*e; r=fl(r,1.2)[...,None]; a=a*(1-r*.62)+a*np.array([1.02,.60,.58])*r*.55 if NOM=='pretresse' else a
im=im.copy()
for k in range(3): im[k*H:(k+1)*H]=a
Image.fromarray((np.clip(im,0,1)*255).round().astype('u1')).save(D+f'jun-{NOM}-peau.png'); r=Image.open(D+'jun-chasseresse-relief.png'); R=np.asarray(r).copy(); HR=R.shape[0]//3; [R.__setitem__(slice(k*HR,(k+1)*HR),R[2*HR:3*HR]) for k in(0,1)]; Image.fromarray(R).save(D+f'jun-{NOM}-relief.png'); print('peau',im.shape,R.shape)
