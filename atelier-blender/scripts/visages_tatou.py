# visages_tatou.py <nom> : après visages_peau.py. Sous la lumière du jeu, le vert des tatouages pâlit : on le fonce, et l'on retire de la peau le bout de boucle d'oreille que l'image y avait laissé. À ne lancer qu'une fois par peau
import sys,cv2,numpy as np; nom=sys.argv[1]; f=f'../visages/{nom}-peau.png'; I=cv2.imread(f); h,w=I.shape[:2]; h//=3; force=.60
for k in range(3):
    J=I[k*h:(k+1)*h]; F=cv2.GaussianBlur(J,(0,0),.8).astype(np.float32); v=F[...,1]/(F[...,2]+1); y,x=np.mgrid[:h,:w]
    vert=((F[...,1]>F[...,2]*1.01)&(F[...,1]>95)&(x>w*.75)&(x<w*.82)&(y>h*.50)&(y<h*.63)).astype(np.uint8); vert=cv2.dilate(vert,np.ones((25,25),np.uint8)); J=cv2.inpaint(J,vert,9,cv2.INPAINT_TELEA)
    m=np.clip((v-.84)/.10,0,1); yeux=(y>h*.32)&(y<h*.365)&(x<w*.36)&(x>w*.13); m[yeux]=0; m=np.where(F.mean(-1)<128,m,m*.35); m=cv2.GaussianBlur(m.astype(np.float32),(0,0),.7)[...,None]; I[k*h:(k+1)*h]=np.clip(J*(1-m*(1-force)),0,255).astype(np.uint8)
cv2.imwrite(f,I)
