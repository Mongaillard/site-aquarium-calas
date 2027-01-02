# portrait.py : le buste d'une troupe pour le panneau de sélection.   portrait.py <nom> [dossier de sortie] [échantillons] ; AFFICHE=1.4 : le même, cadré plus large et à contre-jour (LARGE=.4 HAUT=.2 : tant de largeur et de hauteur en plus)
import sys,os; os.environ['PORTRAIT']='1'; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from troupe import *
POSES={'villageois':(dict(bassin_r=(0,0,-4),dos=(2,0,0),regard=(-2,2,-12),main_l=('pend',16,-4,14),main_r=('pend',16,-4,14),epaule=0),(1.50,.60,18,8)),
 'milicien':(dict(bassin_r=(0,0,-10),dos=(2,0,0),regard=(-2,0,-8),outil_p=(-.36,-.24,1.12),outil_a=(74,-60),prise_r=0.,ecu=((.33,-.24,1.02),(.55,-1,.05),(0,.05,1)),montre=('epee','bouclier')),(1.555,.70,16,8)),
 'lancier':(dict(bassin_r=(0,0,-10),dos=(2,0,0),regard=(-2,0,-10),main=(-.34,-.24,1.24),hampe=(86,-60),prise_r=1.24,main_l=('pend',16,-4,30)),(1.57,.74,16,8)),
 'archer':(dict(bassin_r=(2,0,-30),dos=(3,0,-10),regard=(-2,0,8),G=(.20,-.46,1.34),vise=(-10,10),penche=-24.,tire=.150,wd=(-.27,-.06,.99),fd=(.18,-.42,-.95),nd=(1,.1,0)),(1.54,.72,16,8)),
 'arbaletrier':(dict(bassin_r=(2,0,-24),dos=(-1,0,-6),regard=(-4,2,2),G=(-.130,-.250,1.20),vise=(-15,27)),(1.53,.82,14,2)),
 'cavalier':(('repos',.30),(2.02,1.58,-36,8,-.58)),'eclaireur':(('repos',.20),(1.95,1.40,-34,8,-.58)),'archer-monte':(('repos',.30),(1.98,1.42,-34,8,-.58)),
 'pavoisier':(dict(bassin=(0,.02,-.02),bassin_r=(1,0,-12),dos=(1,0,-2),regard=(-3,0,-2),ecu=((.27,-.37,.80),(.40,-1,.05),(0,.05,1)),outil_p=(-.36,-.24,1.10),outil_a=(74,-50)),(1.535,.72,16,8)),
 'frondeur':(dict(bassin_r=(0,0,-6),dos=(0,0,0),regard=(-4,2,-10),s=(0,0,-1)),(1.48,.62,18,8)),
 'sapeur':(dict(bassin=(0,.01,0),dos=(0,0,-2),regard=(-6,0,-8)),(1.50,.80,18,8)),
 'triton':(dict(bassin=(0,.02,-.03),bassin_r=(4,0,-12),dos=(6,0,-4),regard=(-6,0,-6),main=(-.40,-.25,1.10),hampe=(87,-60),prise_r=1.10,main_l=('pend',18,10,30)),(1.58,.84,20,8)),
 'pretresse':(dict(MV._R0,dos=(-1,0,-2),regard=(-4,2,-8),main_l=('pend',14,4,16)),(1.42,.66,16,8))}   # à cheval : une pose du geste, et le recul vers l'avant du cheval
POSES.update({'sam-renard':(('repos',.30),(0,1.20,-44,8)),'jun-eclaireur':(('repos',.30),(0,1.12,-60,8)),'sol-chacal':(('repos',.30),(0,1.12,-64,8)),'sol-sphinx':(('repos',.30),(0,1.30,-34,8))})      # une bête seule : le cadre vise sa tête
PORTE={'champion':.33,'nor-berserker':.33,'sol-sapeur':.32,'sapeur':.27,'orc-artificier':.28,'nor-masse':.28}      # de près, l'arme sur l'épaule est tenue un peu plus haut : son fer reste dans le cadre
POSES['nor-berserker']=(POSES['sapeur'][0],(1.50,.96,18,8))
POSES['orc-briseur']=(POSES['sapeur'][0],(1.61,1.02,18,8))
POSES['mor-spectre']=(dict(bassin=(0,.01,0),dos=(0,0,-2),regard=(-6,0,-8),main=(-.37,-.30,1.22),hampe=(84,-40),prise_r=1.36),(1.50,1.0,18,8))      # la faux dressée, sa lame au-dessus du capuchon
def tenue_(nom,C,p):
    if nom in PORTE and getattr(C,'epaulee',None): C.epaulee={**C.epaulee,'prise':float(os.environ.get('PRISE',PORTE[nom]))}
    nom=MV.TROUPES[nom].get('base',nom)
    if nom=='arbaletrier': return MV.arbalete(C,{**__import__('mouvements4')._B0,**p})
    if nom=='pavoisier' and p.get('montre')==('pavois',): p={**{k:v for k,v in MV._P0.items() if k[:5]!='outil'},**p}; return (p,*C.pose(p))      # (la main droite libre, l'arme rangée)
    if nom in('pavoisier','frondeur'): return (MV._pav if nom=='pavoisier' else MV.fronde)(C,{**(MV._P0 if nom=='pavoisier' else MV._F0),**p})
    if nom=='sapeur' and 'hampe' in p: r=MV.baton(C,{**MV._R0,**p,'main_l':('pend',16,2,16)}); return r
    if nom=='sapeur': p=dict(p); m_,a_,q_=p.pop('pic',((-.245,-.255,1.185),(41,186),.20)); return MV._pic(C,{**MV._S0,**p},m_,a_,q_,main_l=('pend',16,2,16))
    if 'hampe' in p: r=MV.lance(C,p); return MV._tri(r) if nom in('triton','pretresse') else r
    if 'vise' in p: return MV.archer_(C,p)
    return (p,*C.pose(p))
if __name__=='__main__':
    nom=sys.argv[1]; X,A,C,O,T_=monte(nom); arm=A['arm']; os.environ.get('MAINS')=='0' or 'creature' in T_ or __import__('mains_fines').mains_fines(A,nom); ba=T_.get('base',nom); p,vue=T_['portrait'] if 'portrait' in T_ else POSES.get(nom) or POSES[ba]; v_=(*map(float,os.environ['VUE'].split(',')),) if 'VUE' in os.environ else vue; z,larg,an,el,y0=v_+(0,)*(4==len(v_)); p,D,ph=T_['gestes'][p[0]]['f'](C,p[1]) if isinstance(p,tuple) else tenue_(nom,C,{**MV.APLOMB,**p} if ba in('pavoisier','frondeur','sapeur') else G.manche({**MV.APLOMB,**p})); p.setdefault('montre',()); G.applique(arm,C,D,ph); tient(O,C,p,D,ph); bpy.context.view_layer.update()
    sc,_=eclairage(int(sys.argv[3]) if len(sys.argv)>3 else 96); cd=bpy.data.cameras.new('p'); cd.type='ORTHO'; cd.ortho_scale=larg*1.2; co=bpy.data.objects.new('p',cd); sc.collection.objects.link(co); sc.camera=co; a,e=math.radians(an),math.radians(el); d=V((-math.sin(a)*cos(e),-cos(a)*cos(e),math.sin(e))); co.location=V((0,y0,z))+d*10; co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    if 'fauve' in T_:
        q=arm.pose.bones['tete']; m=arm.matrix_world@((q.head*.35+q.tail*.65)); co.location+=m-V((0,y0,z))-V((0,0,cd.ortho_scale*(.10 if nom=='sol-chacal' else .17))); print('cadre',m[:])
    elif nom[:4] in('sol-','nor-','mor-','sam-','jun-') and 'VUE' not in os.environ:      # le cadre suit la tête : les Solariens n'ont pas tous la taille de leurs modèles atlantes
        t=arm.matrix_world@arm.pose.bones['head'].tail; marge={'sam-general':.30,'sam-colosse':.26,'sam-cavalier':.26,'sam-samourai':.15,'sam-lancier':.27,'sam-pretresse':.27,'sol-elite':.262,'sol-mehariste':.20,'sol-archer-monte':.20,'nor-berserker':.25}.get(nom,.105); co.location.z+=t.z+marge-cd.ortho_scale/2-z; co.location.x+=t.x*.6; print('cadre',round(t.x,3),round(t.z,3),'au lieu de',z)
    if 'AFFICHE' in os.environ:   # pour une affiche (affiche.py) : le cadre s'élargit vers le bas, le soleil se couche derrière les épaules
        q=float(os.environ['AFFICHE']); co.location.z-=cd.ortho_scale*(q-1)/2-cd.ortho_scale*.04; cd.ortho_scale*=q; dr=V((cos(a),-math.sin(a),0))
        for n_,vers,en,te,an_ in(('dos',d*1.+dr*-.9+V((0,0,-.35)),4.6,(1,.66,.30),.12),('dos2',d*1.+dr*1.1+V((0,0,-.2)),2.6,(1,.76,.48),.2)): q_=bpy.data.lights.new(n_,'SUN'); q_.energy=en; q_.angle=an_; q_.color=te; w_=bpy.data.objects.new(n_,q_); sc.collection.objects.link(w_); w_.rotation_euler=vers.to_track_quat('-Z','Y').to_euler()
    l=bpy.data.lights.new('face','SUN'); l.energy=1.6; l.angle=.6; o=bpy.data.objects.new('face',l); sc.collection.objects.link(o); o.rotation_euler=V((.35,1,-.25)).to_track_quat('-Z','Y').to_euler()
    k=int(os.environ.get('TAILLE','720')); la,ha=(float(os.environ.get(x,'0')) for x in('LARGE','HAUT')); cd.sensor_fit='VERTICAL'; co.location.z+=cd.ortho_scale*ha/2; cd.ortho_scale*=1+ha; sc.render.resolution_x,sc.render.resolution_y=int(k*(1+la)),int(k*6//5*(1+ha)); sc.cycles.use_denoising=True; f=f"{sys.argv[2] if len(sys.argv)>2 else '.'}/portrait-{nom}.png"; sc.render.filepath=f; bpy.ops.render.render(write_still=True); print('FINI',f)
