# creature_tete.py <nom>… : la tête seule, découpée sur les vues de la planche, pour en calculer la forme à part (bien plus fine que dans le corps entier).
#   sortie : <IMAGES>/<nom>T-{face,profil}.webp, 1024 x 1024 sur fond blanc.  Les contours sont en centièmes de la hauteur de la silhouette : (écart au bord gauche du cadre, descente depuis le sommet)
import sys; import numpy as np
from PIL import Image,ImageDraw
CONTOURS={'morse':{
 'face':[(33.1,2.6),(32.4,6.4),(29,9.4),(26.4,12.8),(26.1,17.7),(26.7,20),(29,23.8),(33.5,25.8),(34.2,29),(37,29),(37.7,26.2),(40.7,26.2),(41.5,29),(44.3,29),(45,25.8),(49,23.8),(50.7,20),(50.7,13.2),(49,9.4),(45.2,6),(44.5,2.6),(42.2,-1),(36.1,-1)],
 'profil':[(11.2,8.5),(13.9,5.3),(17.7,1.5),(22.2,-1),(28.2,-1),(33.6,2.5),(34.7,6.4),(38.4,11),(37.2,15),(40,29),(36.5,29),(32.1,21.6),(32.1,23),(29,21.6),(27.9,19.6),(23.7,14.7),(19.2,11),(15.1,9)]}}
def polygone(nom,v,cadre,forme):
    """le contour, en pixels de l'image, et l'intérieur"""
    h=(cadre[3]-cadre[2])/100; Q=[(cadre[0]+x*h,cadre[2]+y*h) for x,y in CONTOURS[nom][v]]; m=Image.new('L',(forme[1],forme[0])); ImageDraw.Draw(m).polygon(Q,fill=255); return np.asarray(m)>0
if __name__=='__main__':
    import creature_forme as CF
    for nom in sys.argv[1:]:
        for v in CONTOURS[nom]:
            a,m,c=CF.vue(nom,v); k=m&polygone(nom,v,c,m.shape); y=np.flatnonzero(k.any(1)); x=np.flatnonzero(k.any(0)); b=np.where(k[...,None],a,1.)[y[0]:y[-1]+1,x[0]:x[-1]+1]; n=int(max(b.shape[:2])*1.16); f=np.ones((n,n,3)); i,j=(n-b.shape[0])//2,(n-b.shape[1])//2; f[i:i+b.shape[0],j:j+b.shape[1]]=b
            Image.fromarray((f*255).astype('uint8')).resize((1024,1024),Image.LANCZOS).save(f'{CF.IMAGES}/{nom}T-{v}.webp',quality=95); print(nom,v,b.shape,flush=True)
