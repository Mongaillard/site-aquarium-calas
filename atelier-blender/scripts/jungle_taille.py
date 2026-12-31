# jungle_taille.py : la pierre taillée, le jade en appareil irrégulier et l'or ciselé des Océlans : le dessin est dans la forme (une nappe de points), la couleur et la part de métal à chaque point.
from commun import *; from pieces import *; from tenues import *; from tenues2 import grille; from soleil import bro_
import numpy as np, bpy
from math import sin,cos,pi
from samourais import FIN,BLEU_S
st_=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def bruit2(U,V,e,graine=0,oct_=3):
    """un bruit doux sur une nappe, de -1 à 1 environ ; e : la taille du grain, dans l'unité de U et V"""
    from scipy.ndimage import map_coordinates; R=np.random.default_rng(graine); T=R.uniform(-1,1,(64,64)); o=0.; a=1.; s=0.
    for k in range(oct_): o=o+a*map_coordinates(T,[np.asarray(V)/e*2**k+7.3*k+20.,np.asarray(U)/e*2**k+3.1*k+20.],order=3,mode='grid-wrap'); s+=a; a*=.5
    return o/s*1.6
def sculpte_m(nom,metal=(.27,.36),pierre=.42,grain=.0012,coat=0.):
    """la matière des pièces sculptées : « robe » donne la couleur, « metal » la part d'or (0 à 1)"""
    m,t,p=nt(nom); a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='robe'; b=t.nodes.new('ShaderNodeAttribute'); b.attribute_name='metal'; k=a.outputs['Color']; g=t.nodes.new('ShaderNodeNewGeometry')
    k=mixc(t,plage(t,g.outputs['Pointiness'],.53,.60,0,.35),k,mixc(t,1.,k,(1.9,1.9,1.8),'MULTIPLY')); k=mixc(t,plage(t,bruitr(t,38,4,rug=.7),.46,.74,0,.45),k,mixc(t,1.,k,(.42,.40,.36),'MULTIPLY')); L(t,creuse(t,k,.012,.75,(.022,.017,.011)),p.inputs['Base Color'])
    me=plage(t,b.outputs['Fac'],.35,.65,0,1); L(t,me,p.inputs['Metallic']); r=t.nodes.new('ShaderNodeMix'); L(t,me,r.inputs[0]); L(t,plage(t,bruitr(t,30,3),.3,.7,pierre*1.35,pierre*.75),r.inputs[2]); L(t,plage(t,bruitr(t,22,4,rug=.7),.3,.75,metal[0],metal[0]+metal[1]*.7),r.inputs[3]); L(t,r.outputs[0],p.inputs['Roughness']); p.inputs['Specular IOR Level'].default_value=.45; p.inputs['Coat Weight'].default_value=coat
    relief(t,p,(bruitr(t,120,3),.45,grain),(bruitr(t,34,3),.35,grain*1.6)); return m
def attribut(o,nom,v): a=o.data.attributes.new(nom,'FLOAT','POINT'); a.data.foreach_set('value',np.asarray(v,'f4').ravel()); return o
def teinte_(o,C,M_):
    a=o.data.color_attributes.new('robe','FLOAT_COLOR','POINT'); C=np.asarray(C,float).reshape(-1,3); a.data.foreach_set('color',np.c_[C,np.ones(len(C))].astype('f4').ravel()); return attribut(o,'metal',M_)
JADE=np.array([(.030,.088,.044),(.044,.120,.064),(.062,.155,.088),(.090,.190,.110),(.036,.105,.066),(.120,.225,.135)]); OR_=np.array((.80,.50,.145)); OR_S=np.array((.20,.095,.028))
def appareil(U,V,rang=.034,long_=(.040,.092),graine=0,joint=.0030,creux=.0055,palette=JADE):
    """un mur de petites pierres taillées : la hauteur, la couleur ; U et V en mètres"""
    R=np.random.default_rng(graine); U0,V0=U,V; U=U0+bruit2(U0,V0,.06,graine+1)*.0055; V=V0+bruit2(U0,V0,.075,graine+2)*.0065; r=np.floor(V/rang).astype(int); lo,hi=r.min(),r.max(); u0=U.min()-.1; L_=U.max()+.1-u0; H=np.zeros(U.shape); C=np.zeros(U.shape+(3,)); fv=V/rang-r
    for k in range(lo,hi+1):
        q=r==k
        if not q.any(): continue
        b=np.cumsum(R.uniform(*long_,int(L_/long_[0])+4))-R.uniform(0,long_[1]); u=U[q]-u0; i=np.searchsorted(b,u); g=b[np.clip(i-1,0,len(b)-1)]; d=b[np.clip(i,0,len(b)-1)]; pen=R.uniform(-.16,.16,len(b)+1)[i]*(fv[q]-.5)*rang; e=np.minimum(np.minimum(u-g+pen,d-u-pen),np.minimum(fv[q],1-fv[q])*rang)
        n=len(b)+1; ha=R.uniform(.55,1.,n)[i]; tu=R.uniform(-.05,.05,n)[i]*(u-(g+d)/2)+R.uniform(-.05,.05,n)[i]*(fv[q]-.5)*rang; H[q]=creux*ha*np.sqrt(np.clip((e-joint*.35)/(joint*1.7),0,1))+tu*(e>joint*.5); c=palette[R.integers(0,len(palette),n)[i]]*R.uniform(.80,1.20,n)[i][:,None]; jo=st_(e,joint*.25,joint*1.1)[:,None]; C[q]=c*jo+np.array((.012,.014,.009))*(1-jo)
    v_=bruit2(U0,V0,.013,graine+5,4); C=C*(1+.42*v_[...,None])+np.clip(bruit2(U0,V0,.024,graine+6)-.42,0,1)[...,None]*np.array((.30,.36,.28))*(H>creux*.3)[...,None]; return H+.0007*v_,np.clip(C,.004,1)
def barre_(U,V,P,l):
    """la distance signée (négative dedans) à une barre brisée à angles droits, de largeur l, passant par les points P"""
    d=np.full(np.shape(U),9.)
    for (a,b),(c,e) in zip(P[:-1],P[1:]): d=np.minimum(d,np.maximum(np.abs(U-(a+c)/2)-abs(a-c)/2,np.abs(V-(b+e)/2)-abs(b-e)/2)-l/2)
    return d
def ciselee(d,l,h,gorge=True):
    """le relief d'une barre d'or : deux lèvres et une gorge au milieu"""
    t=np.clip(-d/(l*.16),0,1); H=h*np.sin(t*pi/2)**.8
    return H-(h*.34*st_(-d,l*.22,l*.34) if gorge else 0)
def or_teinte(H,h,U,V,graine=3):
    """l'or patiné : sombre dans les creux et à la base, clair sur les lèvres"""
    k=np.clip(H/h,0,1)[...,None]; b=bruit2(U,V,.022,graine,4)[...,None]; return np.clip(OR_S*(1-k**1.3)+OR_*(k**1.3)*(1+.22*b),.01,1)
def visage_calme(U,V):
    """la hauteur d'un visage de dieu solaire, serein ; U, V de -1 à 1"""
    x=np.abs(U); g=lambda a,s:np.exp(-(a/s)**2); h=.62*np.sqrt(np.clip(1-.72*(U*U+V*V),0,1)); h=h+.13*g(V-(.32+.13*x-.40*x*x),.050)*st_(x,.05,.13)*(1-st_(x,.60,.74))-.17*np.exp(-((x-.35)/.20)**2-((V-.14)/.12)**2); re=np.sqrt(((x-.35)/.165)**2+((V-.115)/.088)**2); h=h+.17*np.sqrt(np.clip(1-re**2,0,1))-.085*g(re-1.,.16)-.09*g(V-.105,.016)*(re<.92)
    ln=.060+.085*st_(.34-V,0,.52)**1.5; h=h+.30*st_(.36-V,.0,.50)*(1-st_(x/ln,.45,1.25))*(V>-.215)*(V<.38)+.10*g(np.hypot(x-.115,V+.165),.060)-.12*g(np.hypot(x-.062,(V+.215)*1.5),.034); h=h+.09*g(np.hypot(x-.46,V+.14),.17)
    li=(1-st_(x,.20,.30)); h=h+li*(.12*g(V+.435-.03*(x<.05),.042)+.13*g(V+.545,.050)-.16*g(V+.488+.05*x*x,.016))-.07*g(np.hypot(x-.29,V+.49),.05)-.05*g(V+.36,.035)*(x<.05)+.11*g(np.hypot(U*.8,V+.76),.13)
    r=np.hypot(U,V); h=h+.10*(g(V-.62+.18*x*x,.030)+g(V-.75+.20*x*x,.030))*(r<.93)+.05*(np.cos(x*34)>.2)*(np.abs(V-.685+.19*x*x)<.035); return h*(1-st_(r,.90,1.0))+.30*g(r-1.0,.055)+.12*st_(r,.90,1.)
def soleil_calme(X,r,nr=None,na=None,graine=4):
    """le médaillon d'or : le visage serein dans son anneau, une couronne de rayons inégaux ; tourné vers -Y, posé en y=0"""
    nr,na=(nr or(64 if FIN else 26)),(na or(150 if FIN else 64)); R=np.random.default_rng(graine); f=r*.565; T=np.linspace(0,1.10,nr); an=np.linspace(0,2*pi,na+1)[:-1]; U,V=np.outer(T,np.cos(an)),np.outer(T,np.sin(an)); H=visage_calme(U,V); H=np.where(T[:,None]>1.07,0,H); P=[[(float(u*f),-float(h*f*.62)-.006,float(v*f*1.04)) for u,v,h in zip(a,b,c)] for a,b,c in zip(U,V,H)]; P.append([(x*1.02,.004,z*1.02) for x,_,z in P[-1]]); vs=[p for l in P for p in l]; n=na
    fs=[(i*n+(j+1)%n,i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n) for i in range(len(P)-1) for j in range(n)]; o=objet('visage-soleil',vs,fs,X.sculpte); k=np.r_[H.ravel(),np.zeros(n)]; HH=np.clip((k-.05)/.62,0,1)[:,None]; teinte_(o,OR_S*(1-HH**.9)+OR_*HH**.9*1.05,np.ones(len(vs))); [setattr(p,'use_smooth',True) for p in o.data.polygons]; O=[o]
    m=36
    for i in range(m):
        a=2*pi*i/m+R.uniform(-.02,.02); l=f*(1.10+(.62 if i%3==0 else .40 if i%3==1 else .52)*R.uniform(.86,1.10)); w0=f*.066*(1.25 if i%3==0 else .95); w1=w0*(.95 if i%3 else .60); r0=f*1.04; c,s=cos(a),sin(a); q=lambda rr,w,y:(rr*c-w*s,y,(rr*s+w*c)*1.0); e=f*.15*R.uniform(.8,1.15); B=[]
        for rr,w in((r0,w0),(l-f*.10,w1),(l,w1*(.25 if i%3==0 else .8))): B+=[q(rr,-w,.002),q(rr,-w*.72,-e),q(rr,w*.72,-e),q(rr,w,.002)]
        o=objet('rayon-s',B,[(4*j+x,4*j+x+1,4*j+x+5,4*j+x+4) for j in(0,1) for x in(0,1,2)]+[(8,9,10,11)],X.sculpte,False); C=np.tile(OR_,(12,1)); C[[0,3,4,7,8,11]]=OR_S*1.4; teinte_(o,C,np.ones(12)); O.append(o)
    dep=bpy.context.view_layer; dep.update(); from boreens import _joint; return _joint('soleil',O)
