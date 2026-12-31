# visages_points.py <soldat|magicienne|gobelin|sol-soldat|sol-pretre|sol-archere> <image à trois vues> <dossier> : les 478 points de FaceMesh, de face (<nom>-f.npy), et leur profondeur en pixels du profil (<nom>-d.npy).
# La vue de trois quarts donne la profondeur : x3 = a·x + b·profondeur + c, a, b et c étant réglés sur des points connus dans les trois vues. (Python avec mediapipe et opencv, hors de Blender.)
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import mediapipe as mp,cv2,numpy as np,itertools,sys
VUES={'atl-jeune':dict(face=((90,620),(0,40,90),(620,670,720)),trois=((720,1290),(0,40,90),(620,670,720))),'atl-soldat':dict(face=((90,615),(0,40,90),(650,690,720)),trois=((740,1290),(0,40,90),(650,690,720))),'atl-veteran':dict(face=((90,610),(0,40,90),(650,690,720)),trois=((730,1290),(0,40,90),(650,690,720))),'atl-pretresse':dict(face=((100,640),(0,40,90),(580,630,700)),trois=((720,1300),(0,40,90),(580,630,700))),
 'mor-necro':dict(face=((130,610),(0,40,80),(600,650,710)),trois=((800,1330),(0,40,80),(600,650,710))),'nor-guerrier':dict(face=((130,590),(0,40,80),(560,620,700)),trois=((830,1300),(0,40,80),(560,620,700))),'nor-archere':dict(face=((150,640),(0,40,90),(590,640,700)),trois=((820,1330),(0,40,90),(590,640,700))),'nor-voyante':dict(face=((100,620),(0,40,90),(590,640,700)),trois=((780,1350),(0,40,90),(590,640,700))),
 'soldat':dict(face=((100,580),(10,60,100),(640,700,750)),trois=((720,1260),(10,60,100),(640,700,750))),'magicienne':dict(face=((110,560),(10,60,120),(600,660,740)),trois=((690,1260),(10,60,120),(600,660,740))),'sol-soldat':dict(face=((50,545),(0,40,90),(640,690,740)),trois=((610,1210),(0,40,90),(640,690,740))),'sol-pretre':dict(face=((60,550),(0,40,90),(630,680,740)),trois=((610,1210),(0,40,90),(630,680,740))),'sol-archere':dict(face=((55,555),(0,60,120),(680,730,780)),trois=((610,1210),(0,60,120),(680,730,780))),
 'gobelin':dict(face=((130,590),(80,150,180),(570,620,690)),trois=((790,1300),(20,80,150),(570,620,690)))}
# points lus à l'oeil : (x de face, x de trois quarts, x de profil)
SURS={'gobelin':((495,1050,1683),(396,873,1512),(459,1045,1713),(500,1110,1797),(458,1008,1648),(437,980,1632))}
from visages_mesures import PROFIL,DROITE,redresse; import visages_neufs as _n; VUES.update(_n.VUES)
if __name__=='__main__':
    nom,f,ou=sys.argv[1:4]; R=redresse(nom,cv2.imread(f)); sg=-1 if nom in DROITE else 1; fm=mp.solutions.face_mesh.FaceMesh(static_image_mode=True,refine_landmarks=True,min_detection_confidence=.03,max_num_faces=1); T={}
    for v,((x0,x1),Y0,Y1) in VUES[nom].items():
        B=[]
        for y0,y1,m,sy in itertools.product(Y0,Y1,(40,140,260),(1.,.85)):
            I=cv2.copyMakeBorder(cv2.resize(R[y0:y1,x0:x1],None,fx=1,fy=sy,interpolation=cv2.INTER_AREA),m,m,m,m,cv2.BORDER_CONSTANT,value=(112,112,112)); r=fm.process(cv2.cvtColor(I,cv2.COLOR_BGR2RGB)); h,w=I.shape[:2]
            if r.multi_face_landmarks: B.append(np.array([(p.x*w+x0-m,p.y*h/sy+y0-m/sy,p.z*w) for p in r.multi_face_landmarks[0].landmark]))
        T[v]=np.median(B,0)
    q,t=T['face'],T['trois']
    if nom in SURS: K=np.array(SURS[nom],float)
    else: mil=[151,9,8,168,6,197,195,5,4,1,164,0,17,18,200,199]; pr=np.array(PROFIL[nom],float); K=np.c_[q[mil,0],t[mil,0],np.interp(q[mil,1],pr[:,1],pr[:,0])]
    an=np.linspace(.4,1.,241); e=[(np.abs((K[:,1]-np.cos(a)*K[:,0]-sg*np.sin(a)*K[:,2])-np.mean(K[:,1]-np.cos(a)*K[:,0]-sg*np.sin(a)*K[:,2])).mean(),a) for a in an]; r,a=min(e); c=np.mean(K[:,1]-np.cos(a)*K[:,0]-sg*np.sin(a)*K[:,2]); D=(t[:,0]-c-np.cos(a)*q[:,0])/(sg*np.sin(a))
    if nom in DROITE:   # c'est la joue droite qu'on voit de trois quarts : chaque point prend la profondeur de son jumeau
        from scipy.optimize import linear_sum_assignment as paire; m=np.median(q[[9,8,168,6,197,195,5,4,1,2,0,17,152],0]); D=D[paire(np.hypot(2*m-q[:,None,0]-q[None,:,0],q[:,None,1]-q[None,:,1]))[1]]
    print(nom,'angle',round(np.degrees(a),1),'écart (px)',round(r,1),{j:(*q[j,:2].round().astype(int).tolist(),int(D[j])) for j in(473,263,362,330,280,425,411,352,358,291,334,300,336,397,365,379,400,377,284,297)}); np.save(f'{ou}/{nom}-f.npy',q); np.save(f'{ou}/{nom}-d.npy',D)
