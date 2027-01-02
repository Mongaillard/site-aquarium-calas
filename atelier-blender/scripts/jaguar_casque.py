# jaguar_casque.py : le casque du guerrier-jaguar. La tête de notre grand jaguar (jaguar_corps.py), sans sa mâchoire, relevée et creusée autour de la tête de l'homme ;
# ses côtés descendent en capuche jusqu'au lobe des oreilles, sa nuque jusqu'au cou. Même robe, mêmes yeux, même truffe, même poil que la bête.
#   jaguar_casque.py            resculpte la forme (perso/jaguar-casque.npz)
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cheval_corps as CC, jaguar_corps as JC
S0_,Z0_=1.07,1.66      # le milieu du crâne de la bête, dans son repère (s vers l'avant, z)
F0,ZC=.024,1.678       # sa place au-dessus de l'homme : en avant (f = -y), en hauteur, pour une tête posée comme celle du guerrier (sommet 1,734 ; yeux 1,6415)
KS,KX,KZ=.520,.560,.540; TH=np.radians(32.)      # le museau raccourci d'un dixième ; la tête relevée
C_,S_=np.cos(TH),np.sin(TH)
def vers_homme(P):
    """du repère du jaguar (x,-s,z) au repère du guerrier"""
    P=np.asarray(P,float); a,b=(-P[...,1]-S0_)*KS,(P[...,2]-Z0_)*KZ; return np.stack([P[...,0]*KX,-(F0+a*C_-b*S_),ZC+a*S_+b*C_],-1)
def vers_bete(P):
    P=np.asarray(P,float); f,z=-P[...,1]-F0,P[...,2]-ZC; return np.stack([P[...,0]/KX,-(S0_+(f*C_+z*S_)/KS),Z0_+(-f*S_+z*C_)/KZ],-1)
def dir_homme(D):
    D=np.asarray(D,float); a,b=-D[...,1]*KS,D[...,2]*KZ; q=np.stack([D[...,0]*KX,-(a*C_-b*S_),a*S_+b*C_],-1); return q/np.maximum(np.linalg.norm(q,axis=-1,keepdims=True),1e-9)
def dir_bete(D):
    """une normale de l'homme, lue dans le repère de la bête (assez juste : les trois échelles sont voisines)"""
    D=np.asarray(D,float); f,z=-D[...,1],D[...,2]; return np.stack([D[...,0],-(f*C_+z*S_),-f*S_+z*C_],-1)
st=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def LEVRE():
    """la ligne des lèvres vue par l'homme : (f, hauteur, demi-largeur)"""
    b=np.array(JC.BOUCHE); q=vers_homme(np.stack([0*b[:,0],-b[:,0],b[:,1]],1)); return -q[:,1],q[:,2],np.array([.116,.112,.092,.058,.030])*KX
def moins_(a,b,k):      # a privé de b (deux distances, négatives dedans)
    g=-b; h=np.maximum(k-np.abs(a-g),0)/k; return np.maximum(a,g)+h*h*k*.25
def union(a,b,k): h=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-h*h*k*.25
def sculpte(pas=.0052):
    v=CC.Volume(pas); v.x=np.arange(-.03,.36,pas); v.s=np.arange(.40,1.60,pas); v.z=np.arange(.84,2.00,pas); v.f=np.full((len(v.x),len(v.s),len(v.z)),1.,np.float32); v.SS,v.ZZ=np.meshgrid(v.s,v.z,indexing='ij'); v.juste=True; q,m=JC.outil_(v); JC.tete_jaguar(q,m,machoire=False)
    f_=(F0+(v.SS-S0_)*KS*C_-(v.ZZ-Z0_)*KZ*S_)[None]; z_=(ZC+(v.SS-S0_)*KS*S_+(v.ZZ-Z0_)*KZ*C_)[None]; x_=np.abs(v.x)[:,None,None]*KX; f=v.f*.61      # en mètres de l'homme
    # la capuche : un tour de peau qui descend du crâne, ouvert devant ; un peu plus étroit en bas
    w=np.interp(z_,[1.49,1.53,1.58,1.65,1.74],[.098,.114,.128,.134,.126]); cf=.026; d_=np.where(f_>cf,.080,np.interp(z_,[1.49,1.55,1.62,1.70],[.080,.092,.106,.110])); rho=(np.abs(x_/w)**2.15+np.abs((f_-cf)/d_)**2.15+(np.maximum(z_-1.655,0)/.118)**2.15)**(1/2.15); hood=(rho-1)*np.minimum(w,d_)
    bas=np.interp(f_,[-.10,-.045,.02,.10],[1.495,1.505,1.548,1.560]); hood=np.maximum(hood,bas-z_); f=union(f,hood,.045)
    plein=f.copy()
    # le creux : la tête de l'homme et ses cheveux ; puis l'ouverture du visage, sous le palais, entre les babines
    cx=np.interp(z_,[1.49,1.53,1.58,1.65],[.082,.094,.103,.107]); cf2=.040; rc=(np.abs(x_/cx)**2.5+np.abs((f_-cf2)/np.where(f_>cf2,.135,np.interp(z_,[1.49,1.55,1.62,1.70],[.072,.082,.094,.098])))**2.5+(np.maximum(z_-1.640,0)/.107)**2.5)**(1/2.5); f=moins_(f,(rc-1)*.098,.010)
    lf,lz,lw=LEVRE(); wf=np.interp(f_,np.r_[.09,.13,lf],np.r_[.104,.094,lw-.009]); zp=np.interp(f_,[.06,.12,.15,.19,lf[-1]],[1.746,1.734,1.718,1.706,lz[-1]-.002]); ouv=np.maximum(np.maximum(.05-f_,z_-zp),x_-wf); f=moins_(f,ouv,.012)
    # sous la ligne des babines, rien ; elle redescend en arche jusqu'au bas de la capuche
    zl=np.interp(f_,np.r_[.085,.100,.125,.150,lf],np.r_[1.40,1.556,1.590,1.622,lz]); sous=np.maximum(z_-zl,.085-f_)*np.ones_like(x_); f=moins_(f,sous,.008); v.f=(f/.61).astype(np.float32); v.plein=plein; return v
def forme(pas=.0052):
    from scipy.ndimage import map_coordinates
    CC.RELIEFS=[]; v=sculpte(pas); P,F=CC.maille(v); co=np.stack([(np.abs(P[:,0])-v.x[0])/pas,(-P[:,1]-v.s[0])/pas,(P[:,2]-v.z[0])/pas]); creux=st(-map_coordinates(v.plein,co,order=1,mode='nearest'),.0035,.0085); return P,F,creux
FICHIER=f'{CC.S}/perso/jaguar-casque.npz'
if __name__=='__main__':
    import time; t=time.time(); P,F,c=forme(); os.makedirs(f'{CC.S}/perso',exist_ok=True); np.savez_compressed(FICHIER,P=P.astype('f4'),F=F.astype('i4'),creux=c.astype('f4')); Q=vers_homme(P); print('casque',len(P),'sommets',len(F),'facettes',Q.min(0).round(3),Q.max(0).round(3),round(time.time()-t,1),'s',flush=True); sys.exit()
