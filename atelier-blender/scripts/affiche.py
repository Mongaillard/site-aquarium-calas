# affiche.py fond <peuple> : la capitale du peuple, vue d'en bas (le modèle de la vue à 360°, déjà éclairé) -> sortie/affiches/<peuple>-fond.png
# affiche.py monte [<peuple>…] : l'affiche de l'accueil — ciel, capitale dans la brume, trois héros à contre-jour -> jeu/assets/affiches/<peuple>.webp,
#                               et le visage du héros pour la tuile du peuple -> <peuple>-visage.webp
# Les héros viennent de portrait.py (AFFICHE=1.35 TAILLE=900 portrait.py <nom> sortie/affiches 64).
import sys,os; ICI=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,ICI)
import numpy as np
from PIL import Image,ImageFilter,ImageEnhance,ImageChops
SORTIE=os.path.join(ICI,'..','sortie','affiches'); JEU=os.path.join(ICI,'..','..','jeu','assets','affiches'); L,H=1290,1290
# héros : (nom, taille, x, bas) en parts de l'affiche, du plus loin au plus proche ; ciel : haut, milieu, horizon, soleil ; vue de la capitale (azimut, hauteur), sa taille, sa place
PEUPLES={'atlante':dict(dossier='',heros=[('pretresse',1.00,.185,1.03),('triton',.84,.80,1.03),('champion',1.03,.505,1.07)],ciel=((38,62,104),(118,132,150),(246,196,126),(255,232,178)),brume=(236,190,132),vue=(28,9),cap=(1.02,.52,.70)),
 'solarien':dict(dossier='solariens/',heros=[('sol-archer',.80,.205,1.02),('sol-pretre',.82,.80,1.03),('sol-elite',.95,.505,1.05)],ciel=((94,74,86),(196,128,82),(255,196,104),(255,236,170)),brume=(240,178,104),vue=(28,9),cap=(1.05,.52,.70)),
 'orque':dict(dossier='orques/',heros=[('orc-gobelin',.72,.185,1.03),('orc-chamane',1.035,.815,1.05),('orc-gros-bouclier',.96,.547,1.07)],ciel=((38,44,42),(104,102,74),(214,166,92),(250,214,140)),brume=(176,152,98),vue=(28,9),cap=(1.05,.52,.72)),
 'mage':dict(dossier='mages/',heros=[('mage-guerisseuse',.82,.205,1.03),('mage-garde',.84,.80,1.04),('mage-mage',.95,.505,1.05)],ciel=((26,22,62),(92,66,128),(232,150,138),(255,212,176)),brume=(196,140,160),vue=(28,9),cap=(1.0,.52,.72)),
 'boreen':dict(dossier='boreens/',heros=[('nor-voyante',1.05,.345,1.00),('nor-berserker',1.03,.805,1.03),('nor-guerrier',.95,.5725,1.06)],tuile=(30,100,720),ciel=((24,40,62),(78,112,136),(176,196,200),(238,232,214)),brume=(168,188,200),vue=(28,9),cap=(1.05,.52,.72)),
 'mort':dict(dossier='morts/',heros=[('mor-necromancien',1.06,.855,1.08),('mor-soldat',.80,.085,1.07),('mor-revenant',1.10,.445,1.12)],tuile=(262,505,532),ciel=((16,22,30),(44,62,62),(108,138,104),(206,222,160)),brume=(98,122,104),vue=(28,9),cap=(1.05,.52,.74)),
 'samourai':dict(dossier='samourais/',heros=[('sam-archere',.98,.845,1.02),('sam-samourai',.96,.135,1.03),('sam-general',1.06,.53,1.07)],tuile=(281,118,390),ciel=((54,58,104),(188,120,142),(255,190,158),(255,234,204)),brume=(232,172,168),vue=(28,9),cap=(1.05,.52,.70)),
 'ocelan':dict(dossier='ocelans/',heros=[('jun-chasseresse',.98,.85,1.02),('jun-pretresse',1.045,.17,1.05),('jun-jaguar',1.084,.51,1.10)],tuile=(262,290,420),ciel=((22,62,66),(70,132,104),(214,204,120),(255,238,170)),brume=(150,184,136),vue=(28,9),cap=(1.05,.52,.72))}
def fond(p):
    import bpy,mathutils,math; P=PEUPLES[p]; b=os.path.join(ICI,'..','sortie','maquettes',P['dossier']+'centre-ville'); z=np.load(b+'.npz'); v,tri,uv=z['v'],z['tri'],z['uv']
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; me=bpy.data.meshes.new('c'); me.from_pydata(v.tolist(),[],tri.tolist()); u=me.uv_layers.new(); u.data.foreach_set('uv',uv.reshape(-1)); o=bpy.data.objects.new('c',me); sc.collection.objects.link(o)
    m=bpy.data.materials.new('m'); m.use_nodes=True; t=m.node_tree; im=t.nodes.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(os.path.abspath(b+'.png')); e=t.nodes.new('ShaderNodeEmission'); t.links.new(im.outputs[0],e.inputs[0]); t.links.new(e.outputs[0],[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0].inputs[0]); me.materials.append(m)
    az,el=(x*math.pi/180 for x in P['vue']); d=mathutils.Vector((math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el))); cd=bpy.data.cameras.new('c'); cd.lens=50; co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); co.location=mathutils.Vector((0,0,v[:,2].max()*.46))+d*30; co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); sc.camera=co
    sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=16; sc.cycles.use_denoising=False; sc.render.threads_mode='FIXED'; sc.render.threads=int(os.environ.get('COEURS','1')); sc.render.film_transparent=True; sc.view_settings.view_transform='Standard'; sc.render.resolution_x=sc.render.resolution_y=1300; sc.render.image_settings.color_mode='RGBA'; sc.render.filepath=os.path.abspath(f'{SORTIE}/{p}-fond.png'); bpy.ops.render.render(write_still=True); print('FINI',p)
def nuages(g,l,h,ech):
    q=np.random.default_rng(g); r=np.zeros((h,l)); a=1.
    for k in range(6): n=q.random((max(2,int(h/ech*2**k*1.9))+2,max(2,int(l/ech*2**k))+2)); r+=a*np.asarray(Image.fromarray((n*255).astype('u1')).resize((l,h),Image.BICUBIC),float)/255; a*=.55
    r-=r.min(); return r/r.max()
def ciel(P,g):
    y=np.linspace(0,1,H)[:,None,None]; a,b,c,s=(np.array(x,float)[None,None] for x in P['ciel']); k=np.where(y<.34,a+(b-a)*(y/.34),b+(c-b)*np.clip((y-.34)/.30,0,1)); k=np.repeat(k,L,1); xx,yy=np.meshgrid(np.linspace(0,1,L),np.linspace(0,1,H)); d=np.hypot(xx-.60,(yy-.44)); so=np.exp(-(d/.10)**2)[...,None]*.85+np.exp(-(d/.34)**1.6)[...,None]*.62
    n=nuages(g,L,H,520); n=np.clip((n-.50)/.26,0,1)[...,None]*np.clip(1.15-yy*1.3,0,1)[...,None]; k=k*(1-.40*n)+(c*.62+s*.38)*.40*n; k=k*(1-np.clip(so,0,1))+s*np.clip(so,0,1); return Image.fromarray(np.clip(k,0,255).astype('u1')).convert('RGBA')
def recadre(im): return im.crop(im.getchannel('A').getbbox())
def monte(p,g):
    P=PEUPLES[p]; A=ciel(P,g); br=np.array(P['brume'],float)
    # la capitale, mangée par la brume du fond
    c=recadre(Image.open(f'{SORTIE}/{p}-fond.png').convert('RGBA')); k,x,bas=P['cap']; w=int(L*k); c=c.resize((w,int(c.height*w/c.width)),Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.6)); q=np.asarray(c,float).copy(); yy=np.linspace(0,1,c.height)[:,None,None]; f=.30+.45*yy**1.3; q[...,:3]=q[...,:3]*(1-f)*.92+br*f; c=Image.fromarray(np.clip(q,0,255).astype('u1')); A.alpha_composite(c,(int(L*x-w/2),max(0,int(H*bas-c.height)))) if int(L*x-w/2)>=0 else A.alpha_composite(c.crop((-int(L*x-w/2),0,c.width,c.height)),(0,max(0,int(H*bas-c.height))))
    n=nuages(g+7,L,H,420); y=np.linspace(0,1,H)[:,None]; al=np.clip((y-.50)/.22,0,1)*(.55+.45*n); f=np.zeros((H,L,4)); f[...,:3]=br*.93; f[...,3]=al*235; A.alpha_composite(Image.fromarray(f.astype('u1')).filter(ImageFilter.GaussianBlur(6)))
    for i,(nom,t,x,bas) in enumerate(P['heros']):
        h=recadre(Image.open(f'{SORTIE}/portrait-{nom}.png').convert('RGBA')); u=int(H*t); h=h.resize((int(h.width*u/h.height),u),Image.LANCZOS); q=np.asarray(h,float).copy(); loin=i<len(P['heros'])-1
        if loin: q[...,:3]=q[...,:3]*.86+br*.07
        h=Image.fromarray(np.clip(q,0,255).astype('u1')); al=h.getchannel('A'); omb=Image.new('RGBA',h.size,(20,10,4,0)); omb.putalpha(al.point(lambda v:int(v*.55))); X0,Y0=int(L*x-h.width/2),int(H*bas-h.height); toile=Image.new('RGBA',(L,H)); toile.paste(omb,(X0,Y0+10)); A.alpha_composite(toile.filter(ImageFilter.GaussianBlur(20))); toile=Image.new('RGBA',(L,H)); toile.paste(h,(X0,Y0)); A.alpha_composite(toile)
    a=np.asarray(A.convert('RGB'),float); xx,yy=np.meshgrid(np.linspace(-1,1,L),np.linspace(0,1,H)); v=1-.38*np.clip(np.abs(xx)-.45,0,1)**1.4-.0*yy; a=a*v[...,None]; q=np.random.default_rng(3); r=Image.fromarray(np.clip(a,0,255).astype('u1')); r=ImageEnhance.Contrast(ImageEnhance.Color(r).enhance(1.10)).enhance(1.05); os.makedirs(JEU,exist_ok=True); r.save(f'{SORTIE}/{p}.png'); r.resize((1080,1080),Image.LANCZOS).save(f'{JEU}/{p}.webp',quality=82,method=6)
    # la tuile : le visage du héros
    h=Image.open(f'{SORTIE}/portrait-{P["heros"][-1][0]}.png').convert('RGBA'); x,y,w=P.get('tuile') or (*h.getchannel('A').getbbox()[:2],recadre(h).width); h=h.crop((x,y,x+w,min(h.height,y+int(w*1.15)))); h.thumbnail((216,248),Image.LANCZOS); t=Image.new('RGBA',(216,248)); t.paste(h,((216-h.width)//2,248-h.height)); t.save(f'{JEU}/{p}-visage.webp',quality=86,method=6)
    print(p,os.path.getsize(f'{JEU}/{p}.webp'),os.path.getsize(f'{JEU}/{p}-visage.webp'))
if __name__=='__main__':
    os.makedirs(SORTIE,exist_ok=True)
    if sys.argv[1]=='fond': fond(sys.argv[2])
    else: [monte(p,11+3*list(PEUPLES).index(p)) for p in(sys.argv[2:] or PEUPLES)]
