# planches_navires.py <nom> [gestes] : comme planches_troupes.py, pour ce qui flotte. Sous le navire, on peint l'eau qu'il dérange :
# son reflet qui ondule, le liseré d'écume à la flottaison, la moustache de l'étrave, le remous de la poupe et les éclaboussures des rames.
import sys,os,json,glob; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import numpy as np; from PIL import Image,ImageFilter
from planches_troupes import lit,palette,net,du_camp,franc,JEU,R,K,MARGE,PXM; from couleurs import vif
S2=np.sin(np.radians(40)); PX=2*PXM; ECUME=np.array([.93,.975,.985]); TEINTE=np.array([.10,.33,.40])
N={'bateau-peche':dict(cadre=(280,280,140,185),fort=.8),'trireme':dict(cadre=(440,430,220,280),fort=1.0),'grand-navire':dict(cadre=(580,580,290,395),fort=1.15)}
G={'bateau-peche':dict(marche=dict(n=8,foulee=1.6,duree=1.6),repos=dict(n=6,duree=2.6),recolte=dict(n=8,duree=1.9)),
   'trireme':dict(marche=dict(n=8,foulee=1.9,duree=1.5),repos=dict(n=4,duree=2.4),attaque=dict(n=6,duree=1.2,lacher=.60,boucle=False)),
   'grand-navire':dict(marche=dict(n=8,foulee=2.1,duree=2.0),repos=dict(n=4,duree=2.8),attaque=dict(n=8,duree=2.4,lacher=.30,boucle=False))}
for a_,b_ in(('nor-barque','bateau-peche'),('nor-drakkar','trireme'),('nor-grand-drakkar','grand-navire'),('mor-barque','bateau-peche'),('mor-galere','trireme'),('mor-vaisseau','grand-navire'),('sam-barque','bateau-peche'),('sam-jonque','trireme'),('sam-chateau-flottant','grand-navire'),('jun-barque','bateau-peche'),('jun-pirogue','trireme'),('jun-temple','grand-navire')): N[a_]=N[b_]; G[a_]=G[b_]   # la flotte des Boréens : mêmes cadres, mêmes gestes
rng=np.random.default_rng(5); T_=rng.random((64,64))
def cran(k): k=str(k); return int(k[0])+(.5 if k[-1]=='h' else 0)   # « 2h » : à mi-chemin entre les vues 2 et 3
def bruit(x,y,py):
    """bruit lisse, périodique en y tous les `py` pas : l'eau glisse le long du bord et la boucle se referme"""
    x0,y0=np.floor(x).astype(int),np.floor(y).astype(int); u,v=x-x0,y-y0; u,v=u*u*(3-2*u),v*v*(3-2*v); g=lambda i,j:T_[(i%64),(j%py)%64]; return (g(x0,y0)*(1-u)+g(x0+1,y0)*u)*(1-v)+(g(x0,y0+1)*(1-u)+g(x0+1,y0+1)*u)*v
def fbm(x,y,py): return .55*bruit(x,y,py)+.30*bruit(x*2+7,y*2,py*2)+.15*bruit(x*4+3,y*4,py*4)
def sous(nom,geste,k,i,n,J,W,H,ax,ay):
    """l'eau autour du navire : couleur et opacité, dans le cadre de l'image"""
    f=N[nom]['fort']; Y,X=np.mgrid[0:H,0:W]; wx=(X+.5-ax)/PX; wy=-(Y+.5-ay)/PX/S2; a=-cran(k)*np.pi/4; x=wx*np.cos(a)-wy*np.sin(a); y=wx*np.sin(a)+wy*np.cos(a)   # repère du navire : l'étrave en -y
    F=np.array(sorted(J['flottaison'])); av,ar=F[0,0],F[-1,0]; b=np.interp(y,F[:,0],F[:,1],left=0,right=0); d=np.where((y>av)&(y<ar),np.abs(x)-b,np.hypot(x,np.where(y<=av,av-y,y-ar))); marche=geste=='marche'; q=i/n; cyc=G[nom]['marche']['foulee']; pas=.36; py=max(2,round(cyc/pas)); pas=cyc/py
    glisse=q*cyc if marche else .10*np.sin(2*np.pi*q); br=fbm(x/pas+11,(y-glisse)/pas,py); br2=fbm(x/(pas*.5)+3,(y-glisse)/(pas*.5),py*2)
    e=np.zeros((H,W)); lis=(.17 if marche else .065)*f; e=np.maximum(e,np.clip(1-np.abs(d-.015)/lis,0,1)**1.1*np.clip((br-.20)*(3.4 if marche else 2.6),0,1)*(1.0 if marche else .68))
    if not marche:   # deux ronds qui s'éloignent de la coque, très doux
        for z in(0,.5): t=(q+z)%1; e=np.maximum(e,np.clip(1-np.abs(d-.05-.42*f*t)/.035,0,1)*.30*(1-t)*np.clip((br2-.25)*2.5,0,1))
    else:
        r=y-av; L=ar-av; ouv=.05+.30*np.clip(r+.05,0,None)**.86*f**.4; larg=.09+.11*np.clip(r,0,None)*f; m=np.clip(1-np.abs(np.abs(x)-ouv)/larg,0,1)*np.clip((r+.10)/.12,0,1)*np.clip(1-r/(L*.62),0,1)**.7*np.clip((br-.16)*3.2,0,1); e=np.maximum(e,m)               # la moustache
        e=np.maximum(e,np.clip(1-np.hypot(x,(y-av)*1.0)/(.30*f),0,1)**.6*np.clip((br2-.15)*3,0,1))                                                                                                                                                                                      # l'étrave fend l'eau
        t=(y-ar)/(1.15*f); e=np.maximum(e,np.clip((y-ar+.18)/.2,0,1)*np.clip(1-t,0,1)*np.clip(1-np.abs(x)/((.20+.26*np.clip(t,0,1))*f),0,1)**.6*np.clip((br-.30+.18*(1-np.clip(t,0,1)))*3.2,0,1)*.9)                                                                                     # le remous de la poupe
    for z,fr in((0,1.0),(1,.55),(2,.28)):   # les rames : l'éclaboussure, puis ce qu'il en reste aux images suivantes
        for rx,ry in J['rames'].get(geste,[[]]*n)[(i-z)%n] if (marche or i>=z) else []: rr=(.085+.045*z)*f**.5; e=np.maximum(e,np.clip(1-np.hypot(x-rx,y-ry-(z*cyc/n if marche else 0))/rr,0,1)**.8*fr*np.clip((br2-.10)*2.2,0,1))
    e=np.clip(e,0,1)*.92
    # le reflet : l'image vue de sous la surface, retournée, ridée par la houle, qui s'efface en s'éloignant
    I=Image.open(f'{R}/sortie/troupes/{nom}/reflet-marche_{k}.png').convert('RGBA'); A=np.asarray(I.transpose(Image.FLIP_TOP_BOTTOM).filter(ImageFilter.GaussianBlur(.8)),float)/255; assert A.shape[:2]==(H,W),(A.shape,H,W)
    ph=2*np.pi*q; ys=(Y+.5-ay)/PX; dx=(1.7*np.sin(ys*17-ph)+1.0*np.sin(ys*39+2*ph+1))*np.clip(ys*.9+.35,.2,1.5); Xs=np.clip(np.round(X+dx).astype(int),0,W-1); q_=A[Y,Xs]; rc=q_[...,:3]*.62*(1-.42)+TEINTE*.42; ra=q_[...,3]*.40*np.clip(1.10-np.clip(ys,0,None)/(2.0*f+.3),0,1)*(.80+.20*np.sin(ys*26-ph+3*np.sin(X/23.)))
    bord=np.clip(np.minimum(np.minimum(X,W-1-X),np.minimum(Y,H-1-Y))/16,0,1); e=e*bord; ra=ra*bord; al=e+(1-e)*ra; c=(ECUME*e[...,None]+rc*((1-e)*ra)[...,None])/np.maximum(al,1e-4)[...,None]; return c,al
def image(nom,geste,k,i,n,J):
    W,H,ax,ay=N[nom]['cadre']; c,al=lit(f'{R}/sortie/troupes/{nom}/{geste}_{k}_{i:02d}.png'); eq=net(du_camp(c)&(al>.12)); m=al>.004; c=np.clip(c,0,1); c[m]=vif(c[m],'navire')
    v=lambda x:sum(np.roll(np.roll(x,a,0),b,1) for a in(-1,0,1) for b in(-1,0,1)); l=(c*[.299,.587,.114]).sum(-1)*al; c=franc(np.clip(c+((l/np.maximum(al,1e-3)-v(l)/np.maximum(v(al),1e-3))*.42*(al>.5))[...,None],0,1),eq)
    sc,sa=sous(nom,geste,k,i,n,J,W,H,ax,ay); A=al+(1-al)*sa; C=(c*al[...,None]+sc*((1-al)*sa)[...,None])/np.maximum(A,1e-3)[...,None]; camp=eq&(al>.5); C=franc(C,camp)
    a=np.round(np.round(A*16)/16*127).astype(int)*2; a=np.where(A<.05,0,np.where(camp,np.clip(a,2,254),np.clip(a+1,1,255))); r=np.zeros((H,W,4),np.uint8); r[...,:3]=np.round(np.clip(C,0,1)*255); r[...,3]=a; return r
def planche(a):
    # « marche-virage » : les vues à mi-chemin, dans leur planche à part ; une image sur deux pour les deux grands, si larges
    nom,nom_g=a; geste,_,demi=nom_g.partition('-'); VK=[f'{k}h' for k in range(K-1)] if demi else [str(k) for k in range(K)]; saut=2 if demi and nom not in('bateau-peche','nor-barque','mor-barque','sam-barque','jun-barque') else 1; q=G[nom]['gestes'][geste] if 'gestes' in G[nom] else G[nom][geste]; n=q['n']; J=json.load(open(f'{R}/sortie/troupes/{nom}/eau.json')); W,H,ax,ay=N[nom]['cadre']; I=[[image(nom,geste,k,i,n,J) for i in range(0,n,saut)] for k in VK]; n=n//saut
    A=[np.stack([o[...,3] for o in l]).max(0)>0 for l in I]; ys=np.where(np.any(A,axis=(0,2)))[0]; y0,y1=max(0,ys.min()-MARGE),min(H,ys.max()+1+MARGE); bords=(ys.min(),H-1-ys.max()); col=[];X=0;xs=[]
    for k in range(len(VK)): p=np.where(A[k].any(0))[0]; g,d=min(ax,ax-min(p.min(),ax)+MARGE),min(W-ax,max(p.max()+1,ax)-ax+MARGE); bords+=(p.min(),W-1-p.max()); xs.append((ax-g,ax+d)); col.append(dict(x=int(X),l=int(g+d),ancre=int(g))); X+=int(g+d)
    h=int(y1-y0); P=np.zeros((h*n,X,4),np.uint8)
    for k in range(len(VK)):
        for i in range(n): P[i*h:(i+1)*h,col[k]['x']:col[k]['x']+col[k]['l']]=I[k][i][y0:y1,xs[k][0]:xs[k][1]]
    f=f'{JEU}/assets/troupes/{nom}-{nom_g}.webp'; Image.fromarray(P,'RGBA').save(f,quality=90,alpha_quality=100,method=5); d=dict(images=n,duree=q['duree'],boucle=q.get('boucle',True),**({'lacher':q['lacher']} if 'lacher' in q else {}),**({'cycle':round(q['foulee']*PXM,1)} if 'foulee' in q else {}))
    print(nom_g,P.shape,'bords',min(bords),os.path.getsize(f)//1024,'ko',flush=True); return nom_g,{**d,'colonnes':col,'cellW':max(c['l'] for c in col),'cellH':h,'ancreY':int(ay-y0),'hauteurMonde':h/2,'directions':len(VK)}
if __name__=='__main__':
    from multiprocessing import Pool; nom=sys.argv[1]; GN=list(G[nom])+(['marche-virage'] if len(glob.glob(f'{R}/sortie/troupes/{nom}/marche_*h_??.png')) in(32,16) and len(glob.glob(f'{R}/sortie/troupes/{nom}/reflet-marche_?h.png'))==4 else []); L=[(nom,g) for g in GN if len(sys.argv)<3 or g in sys.argv[2].split(',')]
    with Pool(int(os.environ.get('PARTS','3'))) as p: F=p.map(planche,L,chunksize=1)
    f=f'{JEU}/assets/troupes/{nom}.json'; J=json.load(open(f)) if os.path.exists(f) else dict(clips={}); J['clips'].update(dict(F)); J['clips']={g:J['clips'][g] for g in GN if g in J['clips']}
    if 'marche' in J['clips']: J=dict(cycle=J['clips']['marche']['cycle'],fondu=True,clips=J['clips'],**({'ombre':J['ombre']} if 'ombre' in J else {}))
    json.dump(J,open(f,'w'),separators=(',',':')); print('en mémoire',round(sum(sum(c['l'] for c in q['colonnes'])*q['cellH']*q['images']*4 for q in J['clips'].values())/1048576,1),'Mo')
