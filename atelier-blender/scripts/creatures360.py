# creatures360.py : l'hydre et les dragons pour releve360.py. Leurs scripts refont la bête à chaque image, d'un jet : une peau sculptée autour de chaînes de points (jamais
# deux fois les mêmes sommets), des vertèbres dont le nombre change avec la longueur du cou. Ici la peau de la première image est gardée et suit les chaînes ; les vertèbres gardent leur nombre ; les gueules, dans la pose de base, sont ouvertes.
import numpy as np, sys
NOMS=('hydre','mage-dragon','mor-dragon','sam-dragon','jun-serpent')
BASE={'jun-serpent':('marche',3)}      # (la pose de base, quand ce n'est pas le repos : enroulé, le serpent à plumes avait ses anneaux soudés l'un à l'autre, et sa peau s'étirait d'un anneau à l'autre dès qu'il prenait son vol. En plein vol il est déroulé, ailes ouvertes)
FEU=('halo','souffle','feu','jet','lgu','lgf')      # (le feu, c'est le jeu qui le peint ; une lueur n'a pas de peau. Mais les flammes qui couvent dans la cage du dragon d'os en sont : releve360.py)
class Suivi:
    """les chaînes de l'image courante, et la peau de la première accrochée à elles"""
    def __init__(s,vraie,long=0): s.vraie=vraie; s.base=None; s.reperes=None; s.long=long      # (long : autant de repères sur une chaîne de plus de cinq mètres, un corps de serpent)
    def __call__(s,L_,lo,hi,*a):
        s.L=L_
        if s.base is None:
            s.base=s.vraie(L_,lo,hi,*a); s.quoi=getattr(s.vraie,'quoi',None); s.p=s.accroche(s.base[0]); return s.base
        return (s.suit(s.p,len(s.base[0])),)+tuple(s.base[1:])
    def accroche(s,V):
        """où sont ces points, le long et autour des chaînes de l'image courante"""
        Q=[c.champ(V) for c in s.L]; f=np.stack([q[0] for q in Q]); w=np.clip(1-(f-f.min(0))/.075,0,1)**2; w/=w.sum(0); p=[]
        for c,q,k in zip(s.L,Q,w):
            _,i,l,h=q; m=k>1e-4; i=i[m]; p.append((m,k[m],i/max(1,len(c.C)-1),l[m]/c.rs[i],h[m]/c.rh[i],((V[m]-c.C[i])*c.T[i]).sum(1)))
        return p
    def suit(s,p,n):
        V=np.zeros((n,3)); assert len(s.L)==len(p),(len(s.L),len(p))
        for c,(m,k,u,l,h,t) in zip(s.L,p):
            C,S,D,T,rs,rh=(au(q,u) for q in(c.C,c.S,c.D,c.T,c.rs,c.rh)); V[m]+=k[:,None]*(C+S*(l*rs)[:,None]+D*(h*rh)[:,None]+T*t[:,None])
        return V
    def cadres(s,W):
        """des repères le long des chaînes, dans le monde : autant d'os possibles"""
        L=[]; W=np.array(W,float); r=np.cbrt(abs(np.linalg.det(W[:3,:3])))
        if s.reperes is None: s.reperes=[tuple(np.linspace(.03,.97,s.long)) if c.u[-1]>5. and s.long else (.08,.36,.64,.92) if c.u[-1]>1. else (.15,.8) if c.u[-1]>.35 else (.5,) for c in s.L]      # (choisis une fois pour toutes : une patte pliée est plus courte, et garde ses os)
        assert len(s.L)==len(s.reperes)
        for c,us in zip(s.L,s.reperes):
            for u in us:
                S,T,D,C=(au(q,np.array([u]))[0] for q in(c.S,c.T,c.D,c.C)); T=T/np.linalg.norm(T); S=S-T*(S@T); S/=np.linalg.norm(S); m=np.eye(4); m[:3,0]=S; m[:3,1]=T; m[:3,2]=np.cross(S,T); m[:3,3]=C; m=W@m; m[:3,:3]/=r; L.append(m)
        return L
def au(q,u): x=np.clip(u,0,1)*(len(q)-1); i=np.minimum(x.astype(int),len(q)-2); f=x-i; f=f[:,None] if q.ndim>1 else f; return q[i]*(1-f)+q[i+1]*f
def vertebres(O_):
    """dragon_os.file_, à nombre constant : chaque vertèbre garde sa part de la chaîne"""
    garde={}; nz=O_.nz
    def file_(c,genre,u0,u1,larg,pas,sens=1):
        l=c.u; me=O_.piece(genre); O=[]
        if genre not in garde:
            s=u0*l[-1]; U=[]
            while s<u1*l[-1]: e=larg(np.interp(s,l,c.rs))*pas; U.append((s/l[-1],e/l[-1])); s+=e*.96
            garde[genre]=U
        for p_,e_ in garde[genre]:
            s_=p_*l[-1]; e=e_*l[-1]; at=lambda q:np.array([np.interp(s_,l,q[:,k]) for k in range(3)]); w=larg(np.interp(s_,l,c.rs)); T=nz(at(c.T))*sens; D=at(c.D); D=nz(D-T*(D@T)); O.append(O_._pose(me,O_._axes(np.cross(T,D),T,D,at(c.C),(w,e,w)),'vert'))
        return O
    return file_
BAILLE=[None]      # (l'angle des mâchoires dans la pose de base : grandes ouvertes, que la peau descende au fond des gueules et que la lumière y entre ; fermées, elles se cousaient l'une à l'autre, et l'on étirait un voile rose entre les crocs)
def langues(H_,t):
    """la tête de l'hydre, sa langue toujours là : tirée quand la gueule s'ouvre, rentrée dans le cou quand elle se ferme (l'atelier, lui, l'ôte). Une pièce par tête, qui bouge d'un bloc"""
    rang=[0]
    def f(M0,o,_=False):
        o=BAILLE[0] or o; O=[]; j=rang[0]%7; rang[0]+=1
        for x in t(M0,o,False):
            if x.name.startswith(('lgu','lgf')): H_.bpy.data.objects.remove(x)
            else: O.append(x)
        q=M0@H_.M.Translation((0,.045,-.048))@H_.M.Rotation(o,4,'X')@H_.M.Translation((0,-.045+.36*(1-H_.lis(.08,.30,o)),.048))
        L=[H_.tube(f'langue{j}',[(0,-.12,-.034),(0,-.26,-.022),(0,-.36,-.040),(0,-.43,-.030)],lambda u:.013*(1-u*.6),H_.X.gueule,res=2)]+[H_.tube(f'langue{j}',[(0,-.425,-.031),(k*.022,-.475,-.022),(k*.034,-.515,-.032)],lambda u:.007*(1-u)+.001,H_.X.gueule,res=1) for k in(-1,1)]
        for x in L: x.matrix_basis=q@x.matrix_basis
        return O+L
    return f
def dragon_perle(SD):
    """le dragon des Samouraïs : une ondulation de vingt points, une main qui tient la perle ou se pose au sol. La main garde ici les mêmes doigts dans les deux cas, et les volutes d'or suivent la peau au lieu d'être retracées à chaque image"""
    e,t,pa,fin=SD.etat_s,SD.tete_s,SD.patte_s,SD.Tubes.fin; sv=SD.peau=Suivi(SD.peau,14); or_={}; A_,Ch,lig=np.array,SD.Chaine,SD.lig
    def etat(g,x): s={**e(g,x),'feu':0.}; s.update(dict(g=BAILLE[0],perle='vole') if BAILLE[0] else {}); return s      # (dans la pose de base, la perle flotte loin de lui : elle a sa peau à elle, et la paume se voit)
    def patte(po,f,Rp,c,L_,gr,ec=1.):
        if len(L_)!=4: return pa(po,f,Rp,c,L_,gr,ec)      # (le corps, puis trois os de la patte : la première, celle de la perle)
        for a in(.66,.22,-.22,-.66):
            u=Rp((np.sin(a)+c*.06,-np.cos(a),0)); p0=f+Rp((0,-.03,.052))+u*.03; p1=f+Rp((0,-.04,.066))+u*.14; p2=f+Rp((0,-.04,.036))+u*.215; L_.append(Ch([p0,p1,p2],[.046,.046,.034],[.048,.046,.034],(0,0,1),.025,False,ech=.034)); gr.met(lig([p2-u*.012+A_((0,0,.010)),p2+u*.075+A_((0,0,.034)),p2+u*.165-A_((0,0,.026))],12),lambda t:.034*(1-t)**.65+.002)
        L_.append(Ch([po+Rp((0,.01,.0)),po+Rp((0,.06,-.02)),po+Rp((0,.11,-.03))],[.040,.034,.022],[.040,.034,.022],(0,0,1),.02,False,ech=.030)); gr.met(lig([po+Rp((0,.09,-.02)),po+Rp((0,.15,-.04)),po+Rp((0,.19,-.100))],10),lambda t:.024*(1-t)**.65+.002)
    def main(po,O,R,L_,gr):
        b=O-A_((0,-.01,R+.030)); L_.append(Ch([po,(po+b)/2+A_((0,.01,.000)),b+A_((0,-.02,-.006))],[.066,.068,.060],[.062,.050,.034],(0,0,1),.035,False,ech=.036))
        for n_,a in enumerate((8,66,116,174,262)):
            a=np.radians(a); h=A_((np.cos(a),-np.sin(a),0)); q=lambda th,e:O+(h*np.cos(np.radians(th))+A_((0,0,1))*np.sin(np.radians(th)))*(R+e); L_.append(Ch([q(-84,.028),q(-58,.046),q(-30,.040),q(-10,.026)],[.030,.036,.032,.026],[.028,.034,.030,.026],h,.008,False,ech=.026)); gr.met(lig([q(-15+z*13,.026-.004*z) for z in range(5)],10 if n_==4 else 12),lambda t:.026*(1-t)**.7+.002)
    def fin_(s,mat,nom='tubes',M0=None):
        if nom!='filigrane': return fin(s,mat,nom,M0)
        if not or_:
            o=fin(s,mat,nom,M0); n=len(o.data.vertices); V=np.empty(n*3,'f4'); o.data.vertices.foreach_get('co',V); V=V.reshape(-1,3).astype(float); or_.update(V=V,F=np.concatenate(s.F),p=sv.accroche(V)); return o
        o=SD.maille_q(nom,sv.suit(or_['p'],len(or_['V'])),or_['F'],mat); o.data.attributes['repos'].data.foreach_set('vector',or_['V'].astype('f4').ravel()); return o
    SD.etat_s=etat; SD.patte_s=patte; SD.main_perle=main; SD.Tubes.fin=fin_; SD.tete_s=lambda M0,o,ph,v,ferme=False,tombe=0.: t(M0,o,ph,v,False,tombe); return sv
def serpent_plumes(JS):
    """le serpent à plumes des Océlans : un seul corps, des plumes en nombre constant ; sa langue reste là (fermée, elle rentre), ses paupières ne se ferment pas"""
    import random; t,m=JS.tete_j,JS.monte_j; sv=JS.peau=Suivi(JS.peau,14); JS.tete_j=lambda M0,o,ferme=False:t(M0,BAILLE[0] or o,False)
    def monte_(g,x): random.seed(4); return m(g,x)      # (chaque plume garde son grain de hasard d'une image à l'autre)
    corps=sv.cadres
    def cadres(W):
        """le corps, puis chaque aile : ses trois os, et sept rangs de ses grandes plumes qui s'ouvrent en éventail"""
        L=corps(W); W=np.array(W,float); r=np.cbrt(abs(np.linalg.det(W[:3,:3])))
        for c,t_,n in JS.REPERES: T=t_/np.linalg.norm(t_); D=n-T*(n@T); D/=np.linalg.norm(D); q=np.eye(4); q[:3,0]=np.cross(T,D); q[:3,1]=T; q[:3,2]=D; q[:3,3]=c; q=W@q; q[:3,:3]/=r; L.append(q)
        return L
    sv.cadres=cadres; return monte_,sv
def monte(nom):
    """la bête prête à prendre ses poses : (elle, ses gestes, les matières du camp, son suivi)"""
    import hydre as H_
    if nom=='sam-dragon': import samourais_dragon as SD; SD.matieres_dragon_s(); N=SD.DragonS(); H_.monte=SD.monte_s; return N,H_.GESTES[nom],list(getattr(H_.X,'equipe',())),dragon_perle(SD)
    if nom=='jun-serpent': import jungle_serpent as JS; JS.matieres_serpent(); N=JS.Serpent(); H_.monte,sv=serpent_plumes(JS); return N,H_.GESTES[nom],list(getattr(H_.X,'equipe',())),sv
    if nom=='hydre': H_.matieres_hydre(); N=H_.Hydre(); mod=H_
    elif nom=='mage-dragon': import dragon as mod; mod.matieres_dragon(); H_.monte=mod.monte_d; N=mod.Dragon()
    else: import dragon_os as mod; mod.matieres_os_d(); mod.file_=vertebres(mod); H_.monte=lambda g,x:list(mod.attr_reste(mod.monte_o(g,x))); N=mod.DragonOs()
    # toujours les mêmes pièces dans le même ordre : ni souffle, ni paupières closes
    if nom=='hydre': H_.tete=langues(H_,H_.tete)
    else:
        e=mod.etat_d; mod.etat_d=lambda g,x:{**e(g,x),'feu':0.}
        if nom=='mage-dragon': t=mod.tete_d; mod.tete_d=lambda m,o,f=False:t(m,BAILLE[0] or o,False)
        else: t=mod.tete_o; mod.tete_o=lambda m,o,f=0:t(m,BAILLE[0] or o,0.)
    s=None
    if nom!='mor-dragon': s=mod.peau=Suivi(mod.peau)      # (après la montée : les têtes se sculptent avec la vraie)
    return N,H_.GESTES[nom],list(getattr(H_.X,'equipe',())),s
