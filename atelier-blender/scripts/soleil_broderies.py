# soleil_broderies.py <planche des tenues> : les broderies d'or des Solariens (pan du pagne, étole, champ du bouclier), relevées sur la planche des cinq tenues.
# Écrit broderies/<nom>.png (la couleur : le bleu du camp franc, l'or clair) et <nom>-rel.png (rouge : la hauteur ; vert : où c'est de l'or). (Python avec opencv, hors de Blender.)
import sys,os,numpy as np,cv2
D=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'broderies'); I=cv2.imread(sys.argv[1]); BLEU=np.array([.012,.095,.52])**(1/2.2)
#        les quatre coins sur la planche (haut gauche, haut droit, bas droit, bas gauche), et la taille de l'image rendue
QUAD={'pagne':(((1313,343),(1361,343),(1374,645),(1306,645)),(192,768)),'etole':(((1617.5,204),(1664,204),(1669,598),(1613.5,598)),(144,1008))}
def finit(nom,J):
    F=J[...,::-1].astype(np.float32)/255; r,g,b=F[...,0],F[...,1],F[...,2]; l=F.mean(-1); bleu=np.clip((b-r*1.02)/(.22*l+.012),0,1); bleu=cv2.GaussianBlur(bleu,(0,0),1.2); m=(l*bleu).sum()/bleu.sum(); B=np.clip(BLEU[None,None]*np.clip(l/m,.35,1.9)[...,None]**.75,0,1); O=np.clip(F*np.array([1.30,1.24,1.02]),0,1); C=O*(1-bleu[...,None])+B*bleu[...,None]
    cv2.imwrite(f'{D}/{nom}.png',(C[...,::-1]*255).astype(np.uint8)); or_=(1-bleu)*np.clip((l-.22)/.22,0,1); h=cv2.GaussianBlur((1-bleu),(0,0),1.6)*.65+np.clip(.5+(cv2.GaussianBlur(l,(0,0),.8)-cv2.GaussianBlur(l,(0,0),9))*1.6,0,1)*.35; cv2.imwrite(f'{D}/{nom}-rel.png',(np.stack([0*h,or_,np.clip(h,0,1)],-1)*255).astype(np.uint8)); print(nom,C.shape,'bleu',round(float(bleu.mean()),2))
for n,(q,(w,h)) in QUAD.items(): finit(n,cv2.warpPerspective(I,cv2.getPerspectiveTransform(np.float32(q),np.float32([(0,0),(w,0),(w,h),(0,h)])),(w,h),flags=cv2.INTER_CUBIC))
# le bouclier : u de bord à bord, v du haut en bas ; en haut, les bords suivent l'arrondi
w,h=512,1152; v=np.linspace(217.5,628,h); c=347.; ray=80.; g=np.where(v<297,c-ray*np.sqrt(np.clip(1-((297-v)/ray)**2,0,1)),np.interp(v,(297,628),(267,281.5))); d=np.where(v<297,c+ray*np.sqrt(np.clip(1-((297-v)/ray)**2,0,1)),np.interp(v,(297,628),(427,419.5))); x0=np.interp(v,(217,297,628),(267,267,281.5)); x1=np.interp(v,(217,297,628),(427,427,419.5))
u=np.linspace(0,1,w); X=(x0[:,None]*(1-u)+x1[:,None]*u); X=np.clip(X,g[:,None]+1.5,d[:,None]-1.5).astype(np.float32); Y=np.repeat(v[:,None],w,1).astype(np.float32); finit('ecu',cv2.remap(I,X,Y,cv2.INTER_CUBIC))
