# pierre_colosse.py : la tête de jaguar en blocs de pierre assemblés (épaules du colosse, gardien, bélier) et le visage de la masse : des blocs à arêtes vives, chacun sa hauteur, relevés sur l'image. Les cartes sont calculées une fois et gardées en mémoire.
import numpy as np
from scipy.ndimage import map_coordinates,gaussian_filter
_st=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def _pts(s): return np.array([tuple(map(float,p.split(','))) for p in s.split()])
def poly(X,Y,P):
    """la distance signée à un contour fermé, négative dedans"""
    P=np.asarray(P,float); d=np.full(X.shape,1e9); s=np.zeros(X.shape,bool)
    for a,b in zip(P,np.roll(P,-1,0)):
        e=b-a; wx,wy=X-a[0],Y-a[1]; t=np.clip((wx*e[0]+wy*e[1])/(e@e),0,1); d=np.minimum(d,np.hypot(wx-t*e[0],wy-t*e[1])); c=(a[1]>Y)!=(b[1]>Y); s^=c&(X<(b[0]-a[0])*(Y-a[1])/((b[1]-a[1]) or 1e-9)+a[0])
    return np.where(s,-d,d)
def ligne(X,Y,P):
    P=np.asarray(P,float); d=np.full(X.shape,1e9)
    for a,b in zip(P[:-1],P[1:]): e=b-a; wx,wy=X-a[0],Y-a[1]; t=np.clip((wx*e[0]+wy*e[1])/max(e@e,1e-9),0,1); d=np.minimum(d,np.hypot(wx-t*e[0],wy-t*e[1]))
    return d
def _bruit(n,s,g,oc=4):
    R=np.random.default_rng(g); o=np.zeros(n); a=1.; t=0.
    for k in range(oc): q=max(s/2**k,.6); b=gaussian_filter(R.normal(size=n),q); o+=a*b/b.std(); t+=a; a*=.55
    return o/t
def _assemble(B,X,Y,use=2.2,rond=11.,graine=1,gonfle=0.):
    """les blocs, du plus bas au plus haut : (contour, hauteur, bombé) ; rend la hauteur, le numéro du bloc et la distance à son bord"""
    H=np.zeros(X.shape); N=np.zeros(X.shape,int); E=np.zeros(X.shape); R=np.random.default_rng(graine); ux,uy=_bruit(X.shape,16,graine)*use,_bruit(X.shape,16,graine+1)*use
    for i,(P,h,bo) in enumerate(B,1):
        d=poly(X+ux,Y+uy,P)-gonfle; t=np.clip(-d/rond,0,1); q=h*(1-(1-t)**2.4*.62)+bo*np.sqrt(np.clip(-d/34.,0,1))+R.uniform(-.02,.02)+((X-P[:,0].mean())*R.uniform(-1,1)+(Y-P[:,1].mean())*R.uniform(-1,1))*.0006; m=(d<0)&(q>H); H=np.where(m,q,H); N=np.where(m,i,N); E=np.where(m,-d,E)
    return H,N,E
_T={}
def tete():
    """(relief, couleur, contour) de la tête de profil, gueule vers la gauche de l'image ; cadre : x 278..700, y 256..624"""
    if 't' in _T: return _T['t']
    x0,x1,y0,y1=278,700,256,624; X,Y=np.meshgrid(np.arange(x0,x1+1,1.),np.arange(y0,y1+1,1.)); B=[]; b=lambda s,h,bo=.05:B.append((_pts(s),h,bo))
    b('340,300 420,262 560,258 640,268 690,320 698,400 660,520 610,560 560,560 470,580 380,618 290,612 300,540 330,480 330,380',.26,0)      # le fond
    # la collerette du cou : cinq blocs en arc, et la bande qui la double
    for s in('612,276 656,284 684,318 646,340 622,318','648,344 686,322 698,372 652,382','652,386 698,376 694,432 642,428','640,432 692,437 674,492 622,476','620,480 672,496 650,546 632,560 600,554 578,540'): b(s,.60,.08)
    for s in('574,366 612,372 610,420 578,418','578,422 610,424 598,470 570,462','568,466 596,474 580,520 540,520 540,498'): b(s,.44,.05)
    b('492,502 536,488 578,494 574,540 500,552',.52,.06)
    # le bas de la mâchoire : trois gros blocs, le carré gravé d'une grecque
    for s in('284,536 334,524 338,606 306,618 282,604','338,522 392,520 392,600 342,606','396,524 494,522 498,560 470,598 400,602'): b(s,.62,.10)
    # le crâne : le grand bloc du front, le petit bloc du dessus, l'arcade
    b('354,270 382,262 440,266 490,274 498,300 470,304 440,318 424,330 366,328 352,300',.66,.08); b('498,268 520,257 552,258 574,276 566,292 520,296 500,288',.84,.10); b('410,330 444,306 490,300 526,310 532,350 520,380 440,380 412,362',.52,.05)
    b('334,344 352,334 392,332 410,346 408,364 372,372 336,376',.72,.12)      # le nez
    b('536,286 552,274 616,276 632,292 632,352 616,366 552,366 536,352',.86,.04)      # l'oreille en volute carrée
    # la lèvre : un gros cadre qui fait le tour de la gueule
    b('322,384 348,366 430,362 520,372 552,384 560,412 554,456 536,494 500,512 404,516 306,520 304,494 326,482 486,474 506,456 514,428 506,408 470,398 340,404 322,410',.92,.06)
    H,N,E=_assemble(B,X,Y); 
    # la gueule creuse, ses dents
    g=poly(X,Y,_pts('316,412 342,405 470,400 504,410 511,430 503,454 484,472 326,480 318,470')); k=_st(-g,0,5); H=H*(1-k)+.03*k; N=np.where(g<-2,0,N)
    def croc(cx,y,l,w,h=.62):      # l>0 : vers le bas
        t=(Y-y)/l; r=w*np.clip(1-np.clip(t,0,1)**1.7,0,1); q=np.sqrt(np.clip(1-((X-cx-3*t)/np.maximum(r,.1))**2,0,1))*((t>-.12)&(t<1)); return h*.45+h*.55*q,q>.02
    for c in((378,402,66,14,.86),(404,404,28,9,.6),(428,403,30,10,.6),(452,402,28,10,.58),(476,403,24,9,.55),(344,406,34,10,.62),(326,410,22,7,.55),(352,476,-40,10,.62),(334,478,-26,8,.55),(376,476,-24,9,.55),(400,474,-22,9,.55),(424,473,-24,10,.55),(448,471,-22,9,.55),(470,470,-18,8,.5)): q,m=croc(*c); m&=(g<3)&(q>H); H=np.where(m,q,H); N=np.where(m,40,N); E=np.where(m,6,E)
    grave=lambda P,l,p:_st(l-ligne(X,Y,_pts(P)),-1.2,2.)*p
    # les gravures : volute de l'oreille, grecque du bas, narine, plis de la babine, joints du cadre
    H-=grave('566,340 566,302 604,302 604,336 586,336 586,322',6.4,.46)*(H>.5); H-=grave('424,578 424,546 468,546 468,574 448,574',5.6,.36)*(H>.4)
    n_=np.hypot((X-352)/1.25,Y-353); H-=.30*_st(9-n_,-2,3); H-=.10*_st(3-np.abs(n_-15),-2,2)*(H>.5)
    oe=np.hypot((X-466)/1.18,Y-340); H=np.maximum(H,(.86*_st(31-oe,0,6))*(oe>18)); H=np.where(oe<=18,.42+.40*np.sqrt(np.clip(1-(oe/14.5)**2,0,1)),H); H-=.22*_st(5-oe,-2,2)
    H-=grave('424,320 446,298 500,296 528,304',3.,.16)
    for P in('430,364 426,398','520,372 508,404','560,430 512,432','498,512 488,474','404,516 402,476','350,366 346,403'): H-=grave(P,1.6,.16)*(H>.55)
    for P in('430,268 436,316','392,264 388,296 420,300'): H-=grave(P,1.8,.14)*(H>.45)
    H-=grave('300,560 330,560',2.,.12)+grave('306,584 332,582',2.,.12)+grave('350,560 384,558',2.,.12)
    # l'usure : le grain, les éclats sur les arêtes, quelques fentes
    b1,b2=_bruit(X.shape,2.2,11,3),_bruit(X.shape,14,12,3); H+=.014*b1+.024*b2; H-=.10*_st(b2+.6*b1,1.25,2.2)*np.exp(-E/7)*(H>.3); f=np.abs(_bruit(X.shape,26,13,4)); H-=.05*np.exp(-(f/.028)**2)*(H>.35)*(_bruit(X.shape,40,14,2)>.2)
    H=np.clip(H,0,1.15); flou=gaussian_filter(H,9)
    # la couleur : une pierre grise, chaque bloc son ton, sombre et moussue dans les creux, claire sur les arêtes
    R=np.random.default_rng(5); T_=R.uniform(.82,1.18,60); C=np.array((.188,.162,.122))*T_[N][...,None]; C=C*(1+.11*_bruit(X.shape,3,21,3)+.12*_bruit(X.shape,30,22,3))[...,None]; cr=_st(flou-H,.02,.22)[...,None]; C=C*(1-.72*cr)+np.array((.050,.042,.030))*.72*cr
    mo=(_st(flou-H,-.02,.12)*_st(_bruit(X.shape,20,23,3),.1,1.1))[...,None]; C=C*(1-.62*mo)+np.array((.115,.120,.040))*.62*mo; ar=_st(H-flou,.03,.20)[...,None]; C=C*(1+.42*ar); C=np.where((N==40)[...,None],C*1.75,C)
    # le contour : jusqu'où va la pierre vers la gueule, à chaque hauteur (0 : le haut de l'image)
    s=(poly(X,Y,B[0][0])<0)|(H>.36); bd=np.array([np.argmax(l) if l.any() else np.nan for l in s],float); v=np.isfinite(bd); bd=np.interp(np.arange(len(bd)),np.flatnonzero(v),bd[v]); _T['t']=(H,np.clip(C,.006,.9),gaussian_filter(bd,2.)/(x1-x0)); return _T['t']
def masque():
    """(relief 0..1, couleur, dedans) du grand masque de jade : front plissé, yeux ronds sous l'arcade, nez large, gueule ouverte aux dents carrées, le tout dans son cadre de blocs ; cadre : x 783..1047, y 858..1104"""
    if 'm' in _T: return _T['m']
    k_=2; X,Y=np.meshgrid(np.arange(783,1047.1,1/k_),np.arange(858,1104.1,1/k_)); U=X-915; u=np.abs(U); g=lambda a,s:np.exp(-(a/s)**2); bn=lambda s,h,oc=3:_bruit(X.shape,s*k_,h,oc)
    pave=lambda cx,cy,a,b,r:np.hypot(np.maximum(np.abs(X-cx)-(a-r),0),np.maximum(np.abs(Y-cy)-(b-r),0))+np.minimum(np.maximum(np.abs(X-cx)-(a-r),np.abs(Y-cy)-(b-r)),0)-r
    d0=pave(915,982,113,117,40); or_=np.minimum(pave(796,978,15,40,9),pave(1034,978,15,40,9)); de=np.minimum(d0,or_); H=np.zeros(X.shape)
    f=pave(915,985,86,91,34); H=np.where(f<0,.30+.34*np.sqrt(np.clip(1-(u/98)**2-((Y-985)/110)**2,0,1)),H)      # le visage bombé
    b=_st(-d0,0,7)*_st(f,-1,6); H=np.maximum(H,.66*b); H=np.maximum(H,.50*_st(-or_,0,6)*(1-.55*_st(-or_-9,0,2)))      # le cadre, les tampons d'oreille
    for a in(0,38,72,104,142,180,218,256,288,322): c,s=np.cos(np.radians(a-90)),np.sin(np.radians(a-90)); q=np.abs(U*s-(Y-982)*c); H-=.34*g(q,2.0)*((U*c+(Y-982)*s)>0)*(b>.25)      # les joints
    for cy in(964,992): H-=.14*g(Y-cy,2.)*(or_<-2)
    li=lambda P,l:ligne(u,Y,_pts(P))-l
    H+=.30*_st(-li('9,946 30,932 58,922 78,930',9),-6,5)*(f<0)      # l'arcade qui se fronce vers le nez
    for P,p in(('6,938 10,916',.16),('17,930 24,908 34,900',.13),('40,918 52,902',.10),('0,902 0,916',.08)): H-=p*g(np.maximum(li(P,0),0),2.6)*(f<0)      # les plis du front
    e=np.hypot((u-48)/1.32,Y-954); H-=.20*_st(20-e,0,5); H=np.maximum(H,(.50+.30*np.sqrt(np.clip(1-(e/14.5)**2,0,1)))*(e<14.5)); H+=.13*g(np.abs(e-18),3.2); H-=.16*_st(5.5-np.hypot((u-46),Y-954),-1,2)*(e<14)      # l'oeil, son bourrelet, la pupille
    n_=g(u/(9+11*np.clip((Y-930)/62,0,1)**1.6),1.)*_st(Y,924,952)*(1-_st(Y,1000,1010)); H+=.52*n_*(.50+.50*_st(Y,935,995)); H+=.36*g(np.hypot(u-23,(Y-995)*1.15),11.)-.34*g(np.hypot(u-15,(Y-1003)*1.3),5.)      # le nez, ses ailes, ses narines
    H-=.22*g(np.maximum(li('34,986 50,1002 62,1032',0),0),4.6)*(f<0); H+=.20*g(np.maximum(li('44,978 64,994 78,1024',0),0),9.)*(f<0); H+=.16*g(np.maximum(li('0,1016 34,1016 54,1030 54,1050 30,1062 0,1062',0),0),12)*(f<0)
    m=pave(915,1035,51,19,8); H=np.where(m<9,np.maximum(H,.50+.34*_st(9-m,0,5)),H); H=np.where(m<0,.06,H)      # la lèvre, la gueule
    for cx,w in((0,8),(17,7.5),(33,7),(46,5)):
        for y0,h in((1018,14),(1053,-12)): q=np.maximum(np.abs(u-cx)-w,np.abs(Y-(y0+h/2))-abs(h)/2-2); H=np.where((q<0)&(m<0),np.maximum(H,.30+.24*_st(-q,0,3.5)),H)
    H+=.14*g(np.hypot(U*.72,Y-1076),16)*(f<0); H-=.10*g(np.maximum(li('0,1062 34,1062 52,1054',0),0),2.5); H*=_st(-de,-.5,2.5)
    H=np.clip(gaussian_filter(H,.8*k_)+.006*bn(3,3)+.012*bn(14,4),0,1.2); fl=gaussian_filter(H,7*k_); v_=bn(26,6,4); C=np.array((.050,.150,.084))*(1+.30*v_+.10*bn(4,7))[...,None]; C+=np.array((.10,.15,.10))*(_st(np.abs(bn(20,9)),-.05,.12)<.5)[...,None]*.10
    cr=_st(fl-H,.0,.16)[...,None]; ar=_st(H-fl,.03,.20)[...,None]; C=C*(1-.80*cr)*(1+.75*ar)+ar*.018; _T['m']=(H,np.clip(C,.004,.9),de); return _T['m']
def boulet():
    """(relief, couleur) du boulet de la masse, vu de face : un visage de blocs entouré de glyphes ; cadre : x 22..542, y 684..1200 de l'image du bas ; hors du disque, la carte n'a pas de sens"""
    if 'b' in _T: return _T['b']
    X,Y=np.meshgrid(np.arange(22,543,1.),np.arange(684,1201,1.)); B=[]; b=lambda s,h=.62,bo=.10:B.append((_pts(s),h,bo))
    for s in('140,748 246,724 344,718 344,782 330,776 250,778 176,790 138,776','348,742 414,738 474,772 462,800 428,784 400,776 348,782'): b(s,.78)      # les sourcils
    b('286,784 344,784 350,816 380,826 392,860 386,896 344,904 258,900 242,880 246,840 266,822 284,816',.92,.14)      # le nez
    for s in('118,798 188,794 194,868 160,874 122,866','436,806 480,812 494,886 456,888'): b(s,.70)      # les joues gravées
    for s in('122,886 200,886 252,906 250,940 126,922','376,904 488,892 490,938 376,942','250,908 306,904 304,1020 250,1024','322,916 374,906 376,1020 326,1030'): b(s,.80)      # la bouche en T
    for s in('24,890 96,892 100,940 74,944 72,986 28,960','34,1006 184,1046 190,1080 70,1062 44,1046','136,956 208,952 210,980 188,986 186,1032 126,1014 124,996 150,992','214,960 242,958 244,1036 214,1034','210,1064 396,1062 392,1104 214,1108','232,1112 332,1110 332,1176 280,1180 234,1160','340,1112 420,1108 412,1150 352,1172','418,986 500,976 498,1010 450,1016 448,1052 410,1048','400,956 494,950 492,970 402,974','424,1062 486,1040 462,1102 430,1116','112,1072 200,1084 204,1140 160,1124 118,1096','498,850 534,880 538,960 504,966','60,800 108,790 112,874 62,880','96,748 134,752 132,786 82,792','170,720 236,700 238,720 150,742','244,690 330,686 334,712 246,716','344,688 420,700 470,738 440,744 412,728 346,730'): b(s)
    H,N,E=_assemble(B,X,Y,2.4,10.,1,5.); R=np.random.default_rng(17); rg=33.; ro=np.floor((Y-684+4*np.sin(X/60))/rg).astype(int); fv=(Y-684+4*np.sin(X/60))-ro*rg; F=np.zeros(X.shape); nb=np.zeros(X.shape,int)      # entre les grands blocs, un remplissage de petites pierres
    for k in range(ro.min(),ro.max()+1):
        q=ro==k; bo=np.cumsum(R.uniform(30,74,24))-R.uniform(0,60); i=np.searchsorted(bo,X[q]-22); e=np.minimum(np.minimum(X[q]-22-bo[np.clip(i-1,0,23)],bo[np.clip(i,0,23)]-X[q]+22),np.minimum(fv[q],rg-fv[q])); F[q]=.20+(.24+R.uniform(0,.12,25)[i])*(1-(1-np.clip((e-1.5)/8,0,1))**2.2); nb[q]=(i+7*k)%50+1
    m=(N==0)|(H<.30); H=np.where(m,F,H); N=np.where(m,nb,N); E=np.where(m,5.,E)
    gr=lambda P,l,p:_st(l-ligne(X,Y,_pts(P)),-1.2,2.)*p
    for cx,cy in((218,780),(414,788)): o=np.hypot(X-cx,Y-cy); H=np.where(o<27,.30+.55*np.sqrt(np.clip(1-(o/27)**2,0,1))-.20*_st(2.2-np.abs(o-14),-1,2)-.24*_st(4.5-o,-1,2),H)      # les yeux en volute
    for cx in(282,350): H-=.50*_st(12-np.hypot((X-cx)/1.15,Y-846),-3,4)
    H-=gr('256,872 384,868',2.4,.22)+gr('140,816 170,814 172,850 144,850 142,832 158,832',3.4,.30)+gr('454,826 478,830 480,868 460,868',3.2,.28)+gr('266,926 266,1006 290,1006',2.6,.22)+gr('340,928 340,1008 360,1008',2.6,.22)+gr('230,1084 380,1082',2.,.18)+gr('44,912 84,910 82,930',2.8,.24)+gr('60,1030 170,1062',2.,.18)+gr('252,1130 312,1128 312,1158',2.8,.24)+gr('240,742 244,776',1.8,.2)
    b1,b2=_bruit(X.shape,2.2,31,3),_bruit(X.shape,14,32,3); H+=.016*b1+.030*b2; H-=.10*_st(b2+.6*b1,1.2,2.2)*np.exp(-E/7)*(H>.3); H=np.clip(H,0,1.15); fl=gaussian_filter(H,9)
    R=np.random.default_rng(6); T_=R.uniform(.84,1.16,60); C=np.array((.164,.142,.106))*T_[N][...,None]; C=C*(1+.12*_bruit(X.shape,3,41,3)+.13*_bruit(X.shape,30,42,3))[...,None]; cr=_st(fl-H,.0,.20)[...,None]; C=C*(1-.74*cr)+np.array((.050,.046,.026))*.74*cr; C=C*(1+.42*_st(H-fl,.03,.20)[...,None]); _T['b']=(H,np.clip(C,.006,.9)); return _T['b']
def lis(M,x,y):
    """lit une carte : x, 0 au cou et 1 à la gueule ; y, 0 en bas et 1 en haut"""
    h,w=M.shape[:2]; c=[(1-np.asarray(y,float))*(h-1),(1-np.asarray(x,float))*(w-1)]
    return map_coordinates(M,c,order=1,mode='nearest') if M.ndim==2 else np.stack([map_coordinates(M[...,k],c,order=1,mode='nearest') for k in range(M.shape[2])],-1)
def bord(y): b=tete()[2]; return 1-np.interp((1-np.asarray(y,float))*(len(b)-1),np.arange(len(b)),b)
def front_nu():
    """la peau du visage, tirée de celle du guerrier : la frange s'en va, le front est découvert jusqu'à la lisière haute du colosse ; écrit visages/jun-colosse-peau.png et -relief.png"""
    import os; from PIL import Image,ImageDraw; D=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'visages'); K=724; y0=2*K; R=np.random.default_rng(4)
    I=np.asarray(Image.open(f'{D}/jun-guerrier-peau.png').convert('RGB')).astype(float).copy(); G=np.asarray(Image.open(f'{D}/jun-guerrier-relief.png').convert('L')).astype(float).copy(); H,W=G.shape; n=gaussian_filter(R.normal(0,1,(K,W)),1.1); n/=n.std(); n2=gaussian_filter(R.normal(0,1,(K,W)),9); n2/=n2.std(); X,Z=np.meshgrid(np.arange(W),np.arange(K))
    face=[(356-164,186),(356-150,150),(356-118,108),(356-64,82),(356,76),(356+64,82),(356+118,108),(356+150,150),(356+164,186),(356+140,182),(356+96,178),(356+40,184),(356,186),(356-40,184),(356-96,178),(356-140,182)]; p=lambda x:x-1452+620; prof=[(p(1500),60),(p(1590),70),(p(1650),82),(p(1704),122),(p(1728),180),(p(1734),240),(p(1716),262),(p(1690),214),(p(1668),188),(p(1620),182),(p(1560),182),(p(1500),190)]
    m=Image.new('L',(W,K),0); d=ImageDraw.Draw(m); [d.polygon(q,fill=255) for q in(face,prof)]; m=np.asarray(m)/255.; m=np.clip(gaussian_filter(m,5)*1.02,0,1)
    a=I[y0:y0+K].copy()
    for x0,x1,ex,z0,z1 in((184,314,272,232,372),(400,532,442,232,372),(742,884,775,232,372)):      # l'ancien bandeau de peinture a laissé des bords : la clarté est ramenée à une pente douce, l'oeil à part
        q=a[z0:z1,x0:x1]; l=gaussian_filter(q.mean(2),(5,9)); v=np.linspace(0,1,z1-z0)[:,None]; but=l[:4].mean(0)*(1-v)+l[-4:].mean(0)*v; but=gaussian_filter(but,(0,12)); g=np.clip(but/np.maximum(l,8),.72,1.45); xx,zz=X[z0:z1,x0:x1],Z[z0:z1,x0:x1]; k=1-np.exp(-(((xx-ex)/50.)**2+((zz-262)/21.)**2)**2); b_=np.clip(np.minimum(np.minimum(xx-x0,x1-1-xx)/10.,1),0,1); a[z0:z1,x0:x1]=q*(1+(g-1)*(k*b_*.85))[...,None]
    src=np.concatenate([a[188:202,222:300],a[188:202,412:490]],1).reshape(-1,3); src=src[src.mean(1)>np.percentile(src.mean(1),50)]; ton=np.median(src,0)*1.04; om=1-.10*np.clip((120-Z)/50,0,1)+.05*np.exp(-((X-356)/70.)**2); pl=.05*np.exp(-((Z-142-4*np.sin(X/40))/2.6)**2)+.04*np.exp(-((Z-118-3*np.sin(X/33+1))/2.4)**2); N=ton*(om*(1+.035*n+.030*n2-pl))[...,None]; I[y0:y0+K]=a*(1-m[...,None])+N*m[...,None]; b=G[y0:y0+K]; g0=np.median(b[186:204,300:412]); G[y0:y0+K]=b*(1-m)+(g0+4*n+3*n2-90*pl*2)*m
    q=Image.new('L',(W,K),0); d=ImageDraw.Draw(q); d.polygon([(1130,300),(1339,300),(1339,723),(1262,723),(1180,580),(1130,545),(1085,520),(1090,420)],fill=255); q=np.clip(gaussian_filter(np.asarray(q)/255.,6),0,1)[...,None]; to=np.median(I[y0+560:y0+620,1000:1060].reshape(-1,3),0); I[y0:y0+K]=I[y0:y0+K]*(1-q)+(to*(1+.03*n+.03*n2)[...,None])*q; G[y0:y0+K]=G[y0:y0+K]*(1-q[...,0])+(np.median(G[y0+560:y0+620,1000:1060])+3*n)*q[...,0]      # la queue liée du guerrier ne doit pas rester peinte dans le dos
    Image.fromarray(I.clip(0,255).astype('u1')).save(f'{D}/jun-colosse-peau.png'); Image.fromarray(G.clip(0,255).astype('u1')).save(f'{D}/jun-colosse-relief.png'); print('front découvert',ton.round())
if __name__=='__main__':
    import sys; from PIL import Image; q=sys.argv[2] if len(sys.argv)>2 else 'tete'; H,C=globals()[q]()[:2]; gy,gx=np.gradient(H*{'tete':34,'masque':60,'boulet':34}[q]); n=np.sqrt(1+gx**2+gy**2); l=np.clip((.45*gx+.55*gy+.70)/n,0,1); I=np.clip((C*(l*1.5+.12)[...,None])**(1/2.2)*255,0,255).astype('u1'); Image.fromarray(I).resize((I.shape[1]*2//(2 if q=='masque' else 1),I.shape[0]*2//(2 if q=='masque' else 1)),3).save(sys.argv[1])
