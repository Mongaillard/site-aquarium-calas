# couleurs.py : le « développement » des images, le même pour tout le jeu, juste avant de les ranger dans jeu/assets.
# Blender rend comme une pellicule : les couleurs vives y perdent leur éclat. On le leur rend ici, dans un espace où
# teinte, clarté et vivacité se règlent à part (Oklab), sans jamais dépasser ce qu'un écran sait montrer.
#   vif(c, 'famille')    c : couleurs de 0 à 1 (…,3), non prémultipliées
import numpy as np
M1=np.array([[.4122214708,.5363325363,.0514459929],[.2119034982,.6806995451,.1073969566],[.0883024619,.2817188376,.6299787005]]); M2=np.array([[.2104542553,.7936177850,-.0040720468],[1.9779984951,-2.4285922050,.4505937099],[.0259040371,.7827717662,-.8086757660]]); N1,N2=np.linalg.inv(M1),np.linalg.inv(M2)
def lin(c): return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def srgb(c): c=np.maximum(c,0); return np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055)
def oklab(c): return np.cbrt(lin(np.clip(c,0,1))@M1.T)@M2.T
def rvb(o): return ((o@N2.T)**3)@N1.T
# gamma > 1 éclaircit les tons moyens ; relief : contraste autour de `pivot` ; vie : vivacité en plus ; tons : (teinte, largeur, vivacité, clarté, rotation) en degrés Oklab
#   repères : rouge 29, orange 55, sable 75, or 85, herbe 125, sapin 150, turquoise 200, azur 245, bleu roi 262
R=dict(
 troupe =dict(gamma=1.31,relief=1.19,pivot=.56,vie=.42,tons=[(262,26,.22,.015,0),(72,24,.12,.01,0),(30,20,.10,0,0)]),
 navire =dict(gamma=1.14,relief=1.16,pivot=.58,vie=.34,tons=[(262,26,.22,.01,0),(72,26,.18,0,-2),(30,20,.10,0,0)]),
 bati   =dict(gamma=1.04,relief=1.14,pivot=.62,vie=.24,tons=[(258,26,.26,-.005,4),(72,26,.22,0,-3),(130,30,.20,.01,0),(28,18,.12,0,0)]),
 arbre  =dict(gamma=1.12,relief=1.10,pivot=.50,vie=.28,tons=[(125,32,.18,.01,2)]),
 decor  =dict(gamma=1.04,relief=1.10,pivot=.58,vie=.22,tons=[(75,24,.18,0,-2),(125,30,.14,0,0)]),
 filon  =dict(gamma=1.04,relief=1.12,pivot=.60,vie=.22,tons=[(82,22,.16,.01,0),(25,20,.20,0,0)]),
 herbe  =dict(gamma=1.03,relief=1.10,pivot=.58,vie=.06,tons=[]),
 terre  =dict(gamma=1.00,relief=1.12,pivot=.60,vie=.26,tons=[(62,26,.16,-.01,-3)]),
 sable  =dict(gamma=1.00,relief=1.16,pivot=.76,vie=.46,tons=[(75,26,.26,-.026,2)]),
 eau    =dict(gamma=1.00,relief=1.08,pivot=.60,vie=.16,tons=[(235,40,.10,-.012,7)]),
)
def vif(c,famille,**autres):
    r={**R[famille],**autres}; f=np.asarray(c,float); L,a,b=np.moveaxis(oklab(f),-1,0); C=np.hypot(a,b); H=np.degrees(np.arctan2(b,a))%360
    L=np.clip(L,0,1)**(1/r['gamma']); p=r['pivot']; k=r['relief']; L=np.where(L<p,p*(L/p)**k,1-(1-p)*((1-L)/(1-p))**k)
    g=np.clip((C-.012)/.035,0,1); g=g*g*(3-2*g)                                    # l'acier, le marbre, le lin restent neutres
    q=1+r['vie']*g
    for h0,w,dc,dl,dh in r['tons']: d=(H-h0+180)%360-180; t=np.exp(-(d/w)**2)*g; q=q+dc*t; L=L+dl*t; H=H+dh*t
    C2=C*q; C2=np.where(C2>.20,.20+(C2-.20)*.5,C2); C2=np.maximum(C2,np.minimum(C,C2)); h=np.radians(H); u=np.stack([np.zeros_like(h),np.cos(h),np.sin(h)],-1); L=np.clip(L,0,1); G=np.stack([L,0*L,0*L],-1)
    dans=lambda x:((x>=-1e-4)&(x<=1.0001)).all(-1); x=rvb(G+u*C2[...,None]); n=~dans(x)      # hors de l'écran : on baisse la vivacité, jamais la teinte
    if n.any():
        g_,v=G[n],u[n]*C2[n][:,None]; bas,haut=np.zeros(len(g_)),np.ones(len(g_))
        for _ in range(9): m=(bas+haut)/2; ok=dans(rvb(g_+v*m[:,None])); bas=np.where(ok,m,bas); haut=np.where(ok,haut,m)
        x[n]=rvb(g_+v*bas[:,None])
    return np.clip(srgb(x),0,1)
