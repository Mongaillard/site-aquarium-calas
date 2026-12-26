# portrait.py : le buste d'une troupe pour le panneau de sélection.   portrait.py <nom> [dossier de sortie] [échantillons]
import sys,os; os.environ['PORTRAIT']='1'; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from troupe import *
POSES={'villageois':(dict(bassin_r=(0,0,-4),dos=(2,0,0),regard=(-2,2,-12),main_l=('pend',16,-4,14),main_r=('pend',16,-4,14),epaule=0),(1.50,.60,18,8)),
 'milicien':(dict(bassin_r=(0,0,-10),dos=(2,0,0),regard=(-2,0,-8),outil_p=(-.36,-.24,1.12),outil_a=(74,-60),prise_r=0.,ecu=((.33,-.24,1.02),(.55,-1,.05),(0,.05,1)),montre=('epee','bouclier')),(1.555,.70,16,8)),
 'lancier':(dict(bassin_r=(0,0,-10),dos=(2,0,0),regard=(-2,0,-10),main=(-.34,-.24,1.24),hampe=(86,-60),prise_r=1.24,main_l=('pend',16,-4,30)),(1.57,.74,16,8)),
 'archer':(dict(bassin_r=(2,0,-30),dos=(3,0,-10),regard=(-2,0,8),G=(.20,-.46,1.34),vise=(-10,10),penche=-24.,tire=.150,wd=(-.27,-.06,.99),fd=(.18,-.42,-.95),nd=(1,.1,0)),(1.54,.72,16,8)),
 'arbaletrier':(dict(bassin_r=(2,0,-24),dos=(-3,0,-6),regard=(-9,3,4),G=(-.130,-.250,1.20),vise=(20,34)),(1.53,.80,14,2)),
 'cavalier':(('repos',.30),(2.02,1.58,-36,8,-.58)),'eclaireur':(('repos',.20),(1.95,1.40,-34,8,-.58)),'archer-monte':(('repos',.30),(1.98,1.42,-34,8,-.58))}   # à cheval : une pose du geste, et le recul vers l'avant du cheval
def tenue_(nom,C,p):
    if nom=='arbaletrier': return MV.arbalete(C,{**MV._B0,**p})
    if 'hampe' in p: return MV.lance(C,p)
    if 'vise' in p: return MV.archer_(C,p)
    return (p,*C.pose(p))
if __name__=='__main__':
    nom=sys.argv[1]; X,A,C,O,T_=monte(nom); arm=A['arm']; p,vue=POSES[nom]; z,larg,an,el,y0=((*map(float,os.environ['VUE'].split(',')),) if 'VUE' in os.environ else vue)+(0,)*(4==len(vue)); p,D,ph=T_['gestes'][p[0]]['f'](C,p[1]) if isinstance(p,tuple) else tenue_(nom,C,G.manche({**MV.APLOMB,**p})); p.setdefault('montre',()); G.applique(arm,C,D,ph); tient(O,C,p,D,ph); bpy.context.view_layer.update()
    sc,_=eclairage(int(sys.argv[3]) if len(sys.argv)>3 else 96); cd=bpy.data.cameras.new('p'); cd.type='ORTHO'; cd.ortho_scale=larg*1.2; co=bpy.data.objects.new('p',cd); sc.collection.objects.link(co); sc.camera=co; a,e=math.radians(an),math.radians(el); d=V((-math.sin(a)*cos(e),-cos(a)*cos(e),math.sin(e))); co.location=V((0,y0,z))+d*10; co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    l=bpy.data.lights.new('face','SUN'); l.energy=1.6; l.angle=.6; o=bpy.data.objects.new('face',l); sc.collection.objects.link(o); o.rotation_euler=V((.35,1,-.25)).to_track_quat('-Z','Y').to_euler()
    k=int(os.environ.get('TAILLE','720')); sc.render.resolution_x,sc.render.resolution_y=k,k*6//5; sc.cycles.use_denoising=True; f=f"{sys.argv[2] if len(sys.argv)>2 else '.'}/portrait-{nom}.png"; sc.render.filepath=f; bpy.ops.render.render(write_still=True); print('FINI',f)
