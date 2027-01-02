# pierre_jaguar.py : la tête de jaguar sculptée dans la pierre, à la manière des temples : un relief (hauteur 0..1) dans un carré, la gueule vers x=1. Sert aux épaules du colosse, au gardien, au bélier.
import numpy as np
_st=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def _pave(x,y,cx,cy,a,b,r=.03): qx,qy=np.abs(x-cx)-(a-r),np.abs(y-cy)-(b-r); return np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-r
def _bosse(d,w=.022): return 1-_st(d,-w,w*.35)
def _spirale(x,y,cx,cy,r,tours=1.6,sens=1,a0=0.,l=.018):
    """la distance à une volute carrée-ronde"""
    t=np.linspace(0,1,70); a=a0+sens*t*tours*2*np.pi; q=r*(1-.86*t); P=np.stack([cx+q*np.cos(a),cy+q*np.sin(a)],1); d=np.full(x.shape,9.)
    for p in P: d=np.minimum(d,np.hypot(x-p[0],y-p[1]))
    return d-l
def bord(y):
    """jusqu'où va la pierre, à chaque hauteur : le mufle, la gueule ouverte, la mâchoire"""
    return np.interp(y,[0,.06,.13,.27,.30,.34,.43,.47,.50,.60,.74,.80,.90,1.],[.72,.86,.92,.94,.925,.87,.88,.955,.985,1.,1.,.94,.82,.70])
def relief_j(x,y):
    """la hauteur du relief : mufle à volute, crocs, œil sous l'arcade, joue en arcs, oreille enroulée, assises de pierre au cou"""
    h=np.full(x.shape,.42)
    # le cou : trois assises de blocs
    h=np.where(x<.27,.34,h); j=np.minimum(np.abs(np.mod(y*4.2,1)-.5),9); ligne=np.exp(-((np.abs(np.mod(y*4.2+.5,1)-.5))/.05)**2); dec=np.floor(y*4.2+.0); col=np.exp(-((np.abs(np.mod((x+.055*np.mod(dec,2))/.135+.5,1)-.5))/.055)**2); h=h-(x<.27)*.20*np.maximum(ligne,col)
    # le crâne, le mufle, la mâchoire : trois masses
    
    for d,a,w in((_pave(x,y,.53,.70,.27,.25,.12),.22,.05),(_pave(x,y,.66,.185,.27,.115,.06),.28,.035),(_pave(x,y,.83,.625,.19,.145,.06),.36,.04)): b=_bosse(d,w); h=np.where(b>.01,np.maximum(h,.36+a*b),h)
    # la gueule : un creux profond, cernée d'une lèvre
    g=_pave(x,y,.77,.385,.27,.085,.05); h=np.where(g<.05,np.maximum(h,.42+.30*_bosse(np.abs(g-.022)-.016,.012)),h); k=_bosse(g,.020); h=h*(1-k)+.06*k
    for cx,l,w in((.895,.150,.040),(.805,.080,.036),(.725,.085,.037),(.645,.080,.036),(.570,.060,.030)):      # en haut : le grand croc, puis les dents
        t=np.clip((.475-y)/l,0,1.02); h=np.maximum(h,.70*(_bosse(np.abs(x-cx-.02*t)-w*(1-t**1.6)+.002,.012))*((y<.48)&(y>.475-l)))
    for cx,l,w in((.850,.130,.036),(.760,.070,.034),(.680,.070,.034),(.605,.058,.030)):
        t=np.clip((y-.295)/l,0,1.02); h=np.maximum(h,.66*(_bosse(np.abs(x-cx+.02*t)-w*(1-t**1.6)+.002,.012))*((y>.29)&(y<.295+l)))
    # la narine en volute, les rides du mufle, l'œil sous son arcade
    v=_spirale(x,y,.895,.665,.062,1.35,1,-1.2,.0095); h=h-.24*_bosse(v,.008)
    for k in(.70,.745,.79): h=h-.14*np.exp(-((x-k-.10*(y-.55))/.0085)**2)*(np.abs(y-.625)<.09)
    o=np.hypot((x-.575)/1.15,y-.700); h=h+.20*_bosse(o-.088,.014)-.30*_bosse(o-.060,.012)+.34*np.sqrt(np.clip(1-(o/.050)**2,0,1))-.22*_bosse(o-.016,.008); ar=np.abs(y-(.825-.9*(x-.60)**2))-.030; h=np.maximum(h,(.42+.42*_bosse(ar,.018))*((x>.42)&(x<.74)))
    # la joue : trois arcs ; l'oreille enroulée ; les pastilles du pelage
    r=np.hypot(x-.60,y-.40); an=np.arctan2(y-.40,x-.60)
    for q in(.20,.255,.31): h=h+(.17*_bosse(np.abs(r-q)-.013,.010))*(x<.52)*(x>.265)*(y>.10)*(y<.62)
    e=_pave(x,y,.36,.80,.105,.125,.05); h=np.maximum(h,(.42+.36*_bosse(e,.026))*(e<.02)); h=h-.26*_bosse(_spirale(x,y,.362,.80,.072,1.7,-1,2.2,.0095),.008)
    for k in(.50,.60,.70): h=h-.20*np.exp(-((x-k)/.0085)**2)*(np.abs(y-.17)<.055)*(y<.24)
    m=_pave(x,y,.60,.185,.0,.0); return np.clip(h,0,1)
if __name__=='__main__':
    import sys; from PIL import Image; n=420; X,Y=np.meshgrid(np.linspace(0,1,n),np.linspace(1,0,n)); H=relief_j(X,Y); gy,gx=np.gradient(H*n*.10); L=np.clip(.55+.35*(-gx*.7+gy*.7)/np.sqrt(1+gx**2+gy**2)*1.3,0,1)*(.45+.55*H); L[X>bord(Y)]=1; Image.fromarray((L*255).astype('u1')).save(sys.argv[1])
