# creatures360.py : l'hydre et les dragons pour releve360.py. Leurs scripts refont la bête à chaque image, d'un jet : une peau sculptée autour de chaînes de points (jamais
# deux fois les mêmes sommets), des vertèbres dont le nombre change avec la longueur du cou. Ici la peau de la première image est gardée et suit les chaînes ; les vertèbres gardent leur nombre ; les gueules, dans la pose de base, sont ouvertes.
import numpy as np, sys
NOMS=('hydre','mage-dragon','mor-dragon')
FEU=('halo','souffle','feu','jet','lgu','lgf')      # (le feu, c'est le jeu qui le peint ; une lueur n'a pas de peau. Mais les flammes qui couvent dans la cage du dragon d'os en sont : releve360.py)
class Suivi:
    """les chaînes de l'image courante, et la peau de la première accrochée à elles"""
    def __init__(s,vraie): s.vraie=vraie; s.base=None; s.reperes=None
    def __call__(s,L_,lo,hi,*a):
        s.L=L_
        if s.base is None:
            s.base=s.vraie(L_,lo,hi,*a); V=s.base[0]; Q=[c.champ(V) for c in L_]; f=np.stack([q[0] for q in Q]); w=np.clip(1-(f-f.min(0))/.075,0,1)**2; w/=w.sum(0); s.p=[]
            for c,q,k in zip(L_,Q,w):
                _,i,l,h=q; m=k>1e-4; i=i[m]; s.p.append((m,k[m],i/max(1,len(c.C)-1),l[m]/c.rs[i],h[m]/c.rh[i],((V[m]-c.C[i])*c.T[i]).sum(1)))
            return s.base
        V=np.zeros_like(s.base[0])
        for c,(m,k,u,l,h,t) in zip(L_,s.p):
            C,S,D,T,rs,rh=(au(q,u) for q in(c.C,c.S,c.D,c.T,c.rs,c.rh)); V[m]+=k[:,None]*(C+S*(l*rs)[:,None]+D*(h*rh)[:,None]+T*t[:,None])
        return (V,)+tuple(s.base[1:])
    def cadres(s,W):
        """des repères le long des chaînes, dans le monde : autant d'os possibles"""
        L=[]; W=np.array(W,float); r=np.cbrt(abs(np.linalg.det(W[:3,:3])))
        if s.reperes is None: s.reperes=[(.08,.36,.64,.92) if c.u[-1]>1. else (.15,.8) if c.u[-1]>.35 else (.5,) for c in s.L]      # (choisis une fois pour toutes : une patte pliée est plus courte, et garde ses os)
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
def monte(nom):
    """la bête prête à prendre ses poses : (elle, ses gestes, les matières du camp, son suivi)"""
    import hydre as H_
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
