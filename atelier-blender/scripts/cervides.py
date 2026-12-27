# cervides.py : le pelage du cerf et de la biche, brin à brin (les soies de porc.py) : ras sur la face et les canons, dense et mat sur
# le corps, long et sombre à l'encolure du mâle. Observé sur des photos. Appelé par betes.py.
from tenues import *; import betes_corps as BC, porc as PO
from porc import unit,bosses
from math import pi,sin,cos
def reperes(P):
    O=BC.CERF; a,b=np.array(O['nuque']),np.array(O['nez']); L_=np.linalg.norm(b-a); d=(b-a)/L_; m=np.array([-d[1],d[0]]); s,z=-P[:,1],P[:,2]; return ((s-a[0])*d[0]+(z-a[1])*d[1])/L_,(s-a[0])*m[0]+(z-a[1])*m[1],d
def est_tete(P,u): w=reperes(P)[1]; return st(u,-.08,.12)*st(w,-.21,-.10)*((P[:,2]>1.50)&(-P[:,1]>.60))
def cou_(P,u):
    s,z=-P[:,1],P[:,2]; return st(s+z*.55,1.02,1.26)*(1-est_tete(P,u))*st(z,1.02,1.18)*st(s,.24,.42)
def robe(nom,P,n):
    male=nom=='cerf'; x,s,z=P[:,0],-P[:,1],P[:,2]; nz,ns=n[:,2],-n[:,1]; u,w,_=reperes(P); te=est_tete(P,u); C=np.tile(np.array((.490,.280,.145) if male else (.510,.285,.132)),(len(P),1)); g=bosses(P,3.0); g2=bosses(P,8.,4.); g3=bosses(P,22.,9.)
    def mel(k,c): k=np.clip(k,0,1)[:,None]; C[:]=C*(1-k)+np.array(c)*k
    mel(st(g+.4*g2,-.25,.45)*.50,(.330,.165,.076)); mel(st(-g+.5*g3,.05,.55)*.45,(.520,.330,.185))
    mel(st(nz,.55,.98)*st(z,1.34,1.48)*(1-st(s,.55,.70))*.65,(.190,.100,.052))                                                                     # le dos, plus sombre
    mel(st(-nz,.20,.85)*st(z,.70,.82)*(1-st(z,1.02,1.18))*(np.abs(s)<.62)*(.55 if male else .80),(.50,.38,.25) if not male else (.24,.150,.090))    # le ventre
    ja=1-st(z+g2*.12,.62,1.02); mel(ja*(.88 if male else .50),(.125,.074,.047) if male else (.260,.150,.085)); mel((1-st(z+g2*.05,.10,.26))*.55,(.085,.054,.037)); mel(ja*(1-st(np.abs(x),.085,.115))*.30,(.30,.21,.14))
    if male: c=cou_(P,u); mel(c*(.80+.35*g2),(.135,.070,.038)); mel(c*st(nz,.35,.9)*.45,(.230,.125,.066))
    else: mel(st(s+z*.55,1.15,1.34)*(1-st(u,-.14,.06))*(z>1.05)*(s>.32)*.35,(.250,.135,.068))
    fe=1-st(s,-.60,-.535); cu=st(-ns,.10,.50)*st(z,1.00,1.14)*(1-st(z,1.39,1.46))*fe; bord=st(-ns,-.05,.30)*st(z,.96,1.10)*(1-st(s,-.55,-.47)); mel(bord*.60*(1+g3),(.105,.055,.030)); mel(cu*.92,(.640,.480,.300))      # le miroir, crème et ocre
    # la face : front sombre, joues grises, tour de l'œil et menton clairs, mufle noir
    mel(te*.60,(.290,.180,.110)); mel(st(w,.015,.055)*st(u,.02,.30)*(1-st(u,.80,.92))*te*.65,(.165,.092,.054)); mel(st(-w,.02,.07)*st(u,-.05,.10)*(1-st(u,.42,.60))*te*.55,(.42,.30,.20))
    mel(np.clip(np.exp(-(((u-.30)/.080)**2+((w-.022)/.030)**2))*(np.abs(x)>.035)*te*.95,0,.70),(.350,.240,.150)); mel(np.exp(-(((u-.44)/.055)**2+((w-.004)/.010)**2))*(np.abs(x)>.03)*te*.85,(.030,.018,.012))
    mel(st(u,.58,.86)*te*.70,(.105,.064,.043)); mel(st(u,.78,.88)*st(-w,.012,.030)*te*.55,(.400,.320,.240)); mel(st(u,.925,.960)*st(w,-.016,-.004)*te,(.020,.015,.013)); return C
def regle(nom):
    male=nom=='cerf'
    def f(P,n):
        x,s,z=P[:,0],-P[:,1],P[:,2]; u,w,d=reperes(P); te=est_tete(P,u); c=cou_(P,u); ja=(1-st(z,.72,1.06)); ve=st(-n[:,2],.3,.85)*(1-ja)*(1-te); av=st(-n[:,1],-.45,.55); un=np.ones(len(P)); o=np.zeros(len(P))
        lo=.017+.006*ve; lo=lo*(1-ja)+(.009+.003*st(z,.5,.9))*ja; lo=lo*(1-te)+(.0085-.0035*st(u,.4,.8))*te; lo=lo+c*(1-te)*((.034+.066*av) if male else .006*un)
        de=56000*(1-.35*c*(1 if male else 0))*(1+.35*te)*(1+.25*ja)*(1-st(u,.925,.95)*te); de[z<.17]*=.25
        se=np.stack([o,un,-.26-.40*np.abs(n[:,0])],1); jb=np.stack([o,un*.12,-un],1); ec=np.stack([o,un*.45-.55*av,-un],1); t_=np.stack([np.sign(x)*.10,-d[0]*un,d[1]*un],1)
        for k,v in((ja,jb),(c*(1-te),ec),(te,t_)): se=se*(1-k[:,None])+v*k[:,None]
        return de,lo,unit(se),.26*un-.12*te+.24*c*(1 if male else .2)*(1-.8*st(n[:,2],.3,.8))
    return f
def regle_oreille(p0,dedans):
    def f(P,n): d=P-p0; t=np.linalg.norm(d,axis=1)/.24; return np.full(len(P),70000. if not dedans else 26000.),np.full(len(P),.012 if not dedans else .026)*(1.1-.5*np.clip(t,0,1)),unit(d),np.full(len(P),.22 if not dedans else .5)
    return f
