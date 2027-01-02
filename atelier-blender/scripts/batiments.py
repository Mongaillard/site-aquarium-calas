# batiments.py <nom> [ech] [px par pixel monde] [fils] : un bâtiment, son ombre, et le masque de ses couleurs d'équipe
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from batis import *
from vivant import *
# ============ ATLANTES
def centre_ville():
    graine(11); O=[]; H=1.0
    O+=terre_battue(autour(6.5,6.5,.45,3),.72); O+=socle(-4.2,4.2,-2.9,3.9,H)
    # le grand corps carré et sa coupole
    h=4.25; O+=[boite('corps',-2.15,2.15,-1.5,2.7,H,h,X.mur,.04)]+bandeau(-2.15,2.15,-1.5,2.7,h)+[boite('acro',-2.05,2.05,-1.4,2.6,h+.3,h+.55,X.mur,.03)]
    for x in(-2.15,2.15):
        for y in(-1.5,2.7): O+=cristal((x*.94,y-.06*np.sign(y),h+.5),.42)
    O+=[prisme('tamb',(0,.6,h+.3),1.72,1.72,1.15,X.mur,8,.04),prisme('tc',(0,.6,h+1.42),1.86,2.0,.14,X.blanc,8,.03),prisme('tf',(0,.6,h+1.24),1.76,1.76,.20,X.drap,8,0),prisme('tg',(0,.6,h+1.20),1.79,1.79,.05,X.dore,8,0)]
    for i in range(8): b=tau*i/8; O+=ici(fenetre(0,.0,.46,.74,0),(1.72*cos(pi/8)*cos(b),.6+1.72*cos(pi/8)*sin(b),h+.40),b+pi/2)
    O+=coupole((0,.6,h+1.60),1.74,1.72,32,11,8,1.15)
    # la terrasse : balustrade, plantes en pots
    for q in(((-1.75,-1.36),(1.75,-1.36)),((2.0,-1.1),(2.0,2.3))): O+=balustrade(*q,h+.55)
    for x,y,f in((-1.55,-1.02,'bleu'),(-1.05,-1.08,'blanc'),(1.52,-1.0,'bleu'),(1.62,-.45,'blanc'),(1.66,1.95,'bleu'),(-1.62,-.45,'jaune')): O+=pot((x,y,h+.55),.30,f)
    # le portique : quatre colonnes, fronton, grande porte
    O+=vantaux(0,H,1.15,2.05,-1.52)+arc_claveaux(0,H,1.15,2.05,-1.52,.22,.12)
    for x in(-1.45,-.86,.86,1.45): O+=colonne((x,-2.45,H),2.35,.165)
    O+=[boite('arch',-1.75,1.75,-2.72,-1.5,H+2.35,H+2.66,X.blanc,.03),boite('archf',-1.77,1.77,-2.745,-1.5,H+2.42,H+2.56,X.drap,0)]
    fr=ici([panneau('fronton',3.4,.02,.14,[],X.blanc,.92)],(0,-2.55,H+2.66)); O+=fr+toit_pignon(-1.7,1.7,-2.55,-1.3,H+2.68,.92,.22,.18)
    O+=coquille((0,-2.64,H+2.86),.44)+volute((.36,-2.64,H+2.80),.21,1)+volute((-.36,-2.64,H+2.80),.21,-1)
    O+=merlettes(9,3.0,(0,-2.76,H+2.71)); O+=ici(fanion(.50,1.75),(-1.86,-1.52,H+2.85))+ici(fanion(.50,1.75),(1.86,-1.52,H+2.85))+ici(fanion(.46,1.15),(2.17,-1.02,h-.35),pi/2)
    for s in(-1,1): O+=lucarne((s*.98,-2.02,H+3.02),s*pi/2,.40)
    for x in(2.55,3.35): O+=fenetre(x,.16,.42,.58,-2.92)
    for y in(-2.35,.55,1.35,2.15,2.95): O+=ici(fenetre(0,.16,.44,.60,0),(4.22,y,0),pi/2)
    for x in(-3.75,-3.05): O+=fenetre(x,.16,.42,.58,-2.92)
    O+=garde((-1.42,-2.72,H),0,1.05)+garde((1.42,-2.72,H),0,1.05)
    # aile gauche et sa tour
    O+=[boite('ailg',-4.0,-2.1,-.75,2.6,H,2.55,X.mur,.04)]+bandeau(-4.0,-2.1,-.75,2.6,2.50,False)+toit_croupe(-4.0,-2.1,-.75,2.6,2.82,.85,.20); O+=fenetre(-2.62,H+.62,.42,.85,-.77)
    O+=tour8((-3.45,-1.75,0),.80,4.1,1.0,1.0,False,(6,4),.85)
    # aile droite : loggia ouverte sur le flanc, et le clocher
    O+=[boite('aild',2.1,3.35,-.75,2.6,H,2.55,X.mur,.04),boite('ailp',2.1,4.0,-.75,2.6,H-.02,H+.06,X.pave2,.01)]+bandeau(2.1,4.0,-.75,2.6,2.50,False)+toit_croupe(2.1,4.0,-.75,2.6,2.82,.95,.20)+lucarne((3.62,.35,2.98),pi/2,.42)+lucarne((3.62,1.55,2.98),pi/2,.42)
    O+=ici([panneau('logg',3.35,1.85,.22,[(-1.08,0,.78,1.45),(0,0,.78,1.45),(1.08,0,.78,1.45)],X.mur)],(3.92,.925,H),pi/2)
    for y in(-1.08,0,1.08): O+=ici(arc_claveaux(y,0,.78,1.45,-.11,.12,.05,7,False),(3.92,.925,H),pi/2)+ici([boite('gar',y-.39,y+.39,-.06,.06,0,.34,X.blanc,.02)],(3.92,.925,H),pi/2)+ici(jardiniere(.70,(y,-.02,.34),0,('bleu','blanc','bleu')[int(y+1.1)]),(3.92,.925,H),pi/2)
    O+=ici([panneau('lgf',1.9,1.85,.2,[(0,0,.95,1.5)],X.mur)],(3.05,-.72,H)); O+=arc_claveaux(3.05,H,.95,1.5,-.83,.14,.06,7,False)
    O+=tour8((3.35,3.05,0),.82,4.55,1.15,1.0,True,(7,6),.9)+drapeau((-3.95,-2.72,H),2.2,1.0,.46,-TOUR+.12)
    # le grand escalier, la fontaine, le médaillon
    O+=ici(marches(2.5,6,H,.235),(0,-2.92,0));
    for x in(-1.72,1.72): O+=pilier((x,-4.42,0),1.05,.40)
    O+=fontaine((-2.95,-3.95,0),.78)+cascade((-1.98,-2.99,0),0,.58,.98)+cascade((1.98,-2.99,0),0,.58,.98)
    for x,y,t in((-1.05,-5.75,.15),(1.15,-5.65,-.1),(3.55,-4.75,.3),(5.55,.95,pi/2)): O+=etendard((x,y,0),t)
    def sol(x,y):
        d=math.hypot(x,y+4.75)
        if d<.86: return 0
        q=0
        if -6.15<y<-2.8 and abs(x)<1.65+.35*sin(y*3): q=1 if y>-5.7 else .6
        if -4.75<y<-2.8 and -3.9<x<3.6: q=max(q,.93 if abs(x)<3.2 else .6)
        if x>4.0 and -3.6<y<2.9: q=max(q,.95 if x<5.35 else .45)
        if x>3.2 and y<-2.8 and y>-4.4: q=max(q,.85 if x+(-y)<8.6 else .3)
        return q
    O+=dallage(sol,-4.6,6.2,-6.3,3.4,.42,X.pave); O+=rosace((0,-4.75,0),.98)
    O+=rocaille([(-5.2,-1.6,.34),(-5.35,.6,.42),(-5.1,1.9,.30),(-4.6,3.4,.38),(5.55,2.3,.36),(5.3,3.6,.42),(-3.9,-5.0,.30),(4.9,-4.6,.26),(2.55,-5.6,.22),(5.95,-1.9,.20)],1)
    # le marché : sur le flanc et devant, à droite
    O+=ici(auvent(2.3,1.0,1.15,1.62),(4.22,-1.45,0),pi/2)+ici(table(1.9,(0,-.62,0),0,0),(4.22,-1.45,0),pi/2); O+=caisse((5.45,-2.55,0),.40,.2,0)+caisse((5.10,-2.95,0),.38,-.3,2)+tonneau((4.55,-2.85,0),.21,.54)+jarre((4.62,.05,0),.62)+jarre((4.95,.12,0),.46,X.lin)+sac((5.42,-.35,0),.34)+sac((5.62,-.05,0),.30)
    O+=ici(auvent(1.75,.92,1.10,1.55,7),(3.05,-2.98,0))+table(1.35,(3.05,-3.52,0),0,1)+tonneau((4.18,-3.30,0),.20,.50)+caisse((2.05,-3.95,0),.36,.4,1)
    O+=drapeau((4.02,-2.72,H),2.5,1.05,.48,-TOUR+.10)
    # jardins
    for x,y,hh in((-4.6,-.1,2.0),(-4.7,1.0,2.5),(-4.75,2.3,2.2),(4.75,1.65,1.7),(4.85,2.75,2.1),(-3.2,4.4,3.0),(-1.6,4.5,3.6),(.4,4.6,3.9),(1.9,4.5,3.5),(4.9,4.0,2.6)): O+=cypres_((x,y,0),hh,.27)
    for x,y,l,f in((-4.75,-.95,.56,'bleu'),(-4.65,-2.75,.60,'blanc'),(-4.2,-3.55,.42,'bleu'),(5.1,1.0,.40,'bleu'),(5.2,3.0,.50,'blanc'),(-5.5,-.4,.42,None),(-4.8,2.3,.6,None),(4.9,3.0,.55,'bleu'),(4.85,-3.85,.46,'blanc'),(-3.95,-4.65,.44,'bleu'),(-2.05,-5.35,.42,'blanc'),(2.1,-4.95,.44,'bleu'),(1.75,-3.55,.30,'blanc')): O+=buisson_((x,y,0),l,f)
    O+=jardiniere(1.0,(-1.98,-2.62,H+.02))+jardiniere(1.0,(2.05,-2.62,H+.02),0,'blanc'); O+=lierre(1.5,1.5,(-3.05,-.80,2.5))+lierre(1.6,.75,(-3.0,-2.95,H))+lierre(1.6,1.7,(2.20,1.7,h),pi/2)+lierre(1.0,.8,(4.24,1.7,H),pi/2)
    O+=verdure(bord(5.75,5.7,95,.88,1.08,lambda x,y:-1.7<x<1.7 and y<-3,3)); O+=verdure(bord(4.9,4.8,45,.92,1.05,lambda x,y:x>3.9 or y<-3.2,4),.16,.30); return O
def caserne():
    graine(23); O=[]; a,b0,b1=3.95,-3.55,3.85; h=2.35
    O+=terre_battue(autour(6.5,6.35,.45,8),.72); O+=[boite('cour',-a,a,b0,b1,0,.07,X.sable,0)]
    # l'enceinte
    O+=rempart((-a,b0),(-1.35,b0),h)+rempart((1.35,b0),(a,b0),h)+rempart((a,b0),(a,b1),h)+rempart((a,b1),(-a,b1),h+.25)+rempart((-a,b1),(-a,b0),h)
    # le châtelet d'entrée
    g0,g1=-4.35,-2.55; hh=3.15; O+=[boite('chl',-1.42,-.62,g0,g1,0,hh,X.mur,.04),boite('chr',.62,1.42,g0,g1,0,hh,X.mur,.04),boite('cht',-.7,.7,g0+.45,g1,0,hh,X.mur,.02)]
    O+=ici([panneau('chf',2.84,hh,.30,[(0,0,1.30,2.15)],X.mur)],(0,g0-.10,0))+vantaux(0,0,1.30,2.15,g0+.40)+arc_claveaux(0,0,1.30,2.15,g0-.25,.24,.13,11)+[boite('seuil',-.9,.9,g0-.55,g0+.4,0,.10,X.pave2,.02)]
    O+=bandeau(-1.42,1.42,g0-.24,g1,hh)+ici([panneau('chfr',3.0,.02,.16,[],X.blanc,.95)],(0,g0-.10,hh+.28))+toit_pignon(-1.5,1.5,g0-.08,g1+.1,hh+.30,.95,.24,.20)
    for x in(-1.02,1.02): O+=ici(fanion(.46,1.65),(x,g0-.26,hh-.38))
    O+=coquille((0,g0-.20,hh+.46),.44)+volute((.36,g0-.20,hh+.42),.20,1)+volute((-.36,g0-.20,hh+.42),.20,-1)+lucarne((.80,g0+.95,hh+.72),pi/2,.40)+lucarne((-.80,g0+.95,hh+.72),-pi/2,.40)+garde((-1.05,g0-.72,0),0,1.2)+garde((1.05,g0-.72,0),0,1.2)+merlettes(9,2.5,(0,g0-.34,hh+.33))
    for x in(-1.80,1.80): O+=pilier((x,g0-.30,0),1.15,.42)
    # les murs : meurtrières, et vus de la cour, boucliers, étoffes et armes
    for x in(-3.0,-2.35,2.15,2.85): O+=meurtriere(x,1.10,b0-.36)
    for y in(-1.9,-.55,.25,1.75,2.55): O+=ici(meurtriere(0,1.10,0),(a+.36,y,0),pi/2)
    for y in(-1.2,-.2,2.05): O+=ici(bouclier_mur((0,0,1.35),.24),(-a+.40,y,0),pi/2)
    # les tours
    O+=tour8((-a,b0,0),.86,3.55,.95,1.0,False,(6,5),.85)+tour8((a,b1,0),.86,3.65,.95,1.0,False,(7,0),.85)+tour8((-a,b1,0),.90,3.75,1.0,1.05,False,(6,7),.9)
    # le bastion d'angle, bas, avec son feu
    q=.86; O+=[boite('bas',a-q,a+q*.55,b0-q*.55,b0+q,0,h+.45,X.mur,.05),boite('basp',a-q-.12,a+q*.55+.12,b0-q*.55-.12,b0+q+.12,0,.48,X.mur2,.06)]+bandeau(a-q,a+q*.55,b0-q*.55,b0+q,h+.30); c=[(a-q+.05,b0-q*.55+.02),(a+q*.55-.02,b0-q*.55+.02),(a+q*.55-.02,b0+q-.05),(a-q+.05,b0+q-.05)]
    for i in range(4): O+=creneaux(c[i],c[(i+1)%4],h+.58,X.mur,.34,.22,.12,.34,True)
    O+=ici(fanion(.52,1.55),(a-.13,b0-q*.55-.02,h-.0))+ici(fanion(.52,1.55),(a+q*.55+.02,b0+.18,h-.0),pi/2)+brasero((a-.12,b0+.14,h+.58),.42)
    # la cour : le dortoir contre le mur du fond, l'entraînement
    O+=[boite('dor',-3.0,3.3,2.25,3.5,0,1.75,X.blanc,.03)]+pan_tuiles((-3.2,2.02,1.72),(3.5,2.02,1.72),(3.5,3.55,2.55),(-3.2,3.55,2.55))+[boite('rivd',-3.15,3.45,2.0,2.10,1.58,1.72,X.poutre,.02)]
    for x in(-2.3,-.9,.5,1.9): O+=fenetre(x+.6,.62,.36,.62,2.25)
    O+=vantaux(.45,0,.62,1.25,2.24)+lucarne((-1.8,2.62,2.06),0,.42)+lucarne((.1,2.62,2.06),0,.42)+lucarne((2.0,2.62,2.06),0,.42)
    O+=ici(auvent(2.0,.95,1.05,1.45,8),(-3.60,.55,0),pi/2)+ratelier(1.6,(-3.45,.55,0),pi/2,7)+ratelier(1.5,(2.75,1.95,0),0,7,False)
    for x,y,k in((.30,.95,.3),(1.15,.25,-.2),(1.85,-.75,.5),(-.75,1.25,.1),(.35,-.35,.2)): O+=mannequin((x,y,.07),k-TOUR)
    O+=cible((2.35,1.55,.07),.42,-.35)+cible((3.05,1.45,.07),.42,-.45)+caisse((-1.55,1.75,.07),.42,.2)+caisse((-1.10,1.85,.07),.36,-.3)+lance((-1.9,1.9,.07),1.4,.18,-1.2)+lance((-2.02,1.9,.07),1.4,.16,-1.0)+tonneau((2.65,-1.75,.07),.22,.56)+tonneau((3.12,-1.95,.07),.20,.52)+caisse((-3.1,-1.7,.07),.44,.1)+caisse((-3.05,-1.7,.42),.34,.5)
    # dehors : allée, armes, jardins
    def sol(x,y):
        if y<g0-.4: return (1 if y>-6.0 else .5) if abs(x)<1.40+.25*sin(y*4) else 0
        if y<b0 and abs(x)<2.2: return .9
        return .35 if (b0-.95<y<b0 and abs(x)<4.2) or (a<x<a+.95 and b0<y<b1) else 0
    O+=dallage(sol,-4.6,5.2,-6.5,3.9,.42,X.pave)+rosace((0,-5.62,0),.62)
    O+=cascade((-a+.02,b0-.84,0),-.0,.62,1.55)+cascade((a+.84,b1-.30,0),pi/2,.62,1.55)
    for x,y,t in((-1.65,-5.75,.15),(1.75,-5.65,-.1)): O+=etendard((x,y,0),t)
    O+=rocaille([(-5.1,-3.1,.34),(-5.2,-1.6,.30),(-5.25,1.1,.42),(-4.9,2.9,.36),(5.3,-3.0,.36),(5.35,1.45,.26),(5.7,3.3,.36),(-3.55,-5.2,.28),(3.2,-5.05,.26)],2)
    O+=ratelier(1.5,(2.45,b0-.62,0),0,7)+ratelier(1.7,(a+.62,.9,0),pi/2,8)+brasero((-2.45,-4.25,0),.8)+brasero((a+.75,-1.05,0),.8); O+=ici(bouclier_mur((0,0,1.25),.27),(a+.40,2.15,0),pi/2)+ici(bouclier_mur((0,0,1.25),.27),(a+.40,-.35,0),pi/2)+bouclier_mur((-2.4,b0-.40,1.25),.27)
    O+=drapeau((-a,b1-.95,h+.35),2.0,1.15,.52,-TOUR+.12)+drapeau((a-.1,1.0,h+.1),1.9,1.05,.48,-TOUR+.08)
    for x,y,k in((-4.75,-1.0,1.9),(-4.85,.2,2.3),(-4.8,1.7,2.6),(4.95,2.15,1.7),(-2.4,4.7,3.2),(-.9,4.75,3.5),(1.1,4.75,3.3),(2.6,4.7,2.9)): O+=cypres_((x,y,0),k,.27)
    for x,y,l,f in((-2.9,-4.45,.50,'bleu'),(-4.95,-2.4,.56,'blanc'),(-3.4,-4.75,.34,'blanc'),(4.75,-3.9,.44,'bleu'),(5.05,-1.7,.36,'blanc'),(3.65,-4.65,.42,'blanc'),(5.0,-2.6,.46,'bleu'),(4.95,.05,.36,None),(5.0,3.35,.5,'blanc')): O+=buisson_((x,y,0),l,f)
    O+=lierre(1.5,1.2,(-3.0,b0-.38,h))+lierre(1.4,1.1,(a+.38,-2.0,h),pi/2)+verdure(bord(5.75,5.55,90,.88,1.08,lambda x,y:-1.5<x<1.5 and y<-4,8)); return O
# nom : (fonction, largeur, hauteur, ancre x, ancre y) en unités ; l'ancre est le centre de l'emprise
from chantier import chantier
from atlantes import PLANS_ATLANTES
import solariens, orques_bat, orques_bat2, mages_bat, mages_bat2, boreens_bat, boreens_bat2
import port as PORT
PLANS={**PLANS_ATLANTES,**{'solariens/'+k:v for k,v in solariens.PLANS_SOLARIENS.items()},'centre-ville':(centre_ville,17.4,14.8,7.6,9.0),'caserne':(caserne,17.0,15.8,7.6,10.3),
 **{f'chantier-grand-{e}':(lambda e=e:chantier(3.55,e),15.4,11.6,7.2,6.2) for e in range(3)},**{f'chantier-petit-{e}':(lambda e=e:chantier(2.25,e),11.0,9.4,5.2,5.0) for e in range(3)}}
def _port(phi,x,y):
    """tourné de phi degrés (0 : les pontons vers nous) et reculé pour que le bord du quai tombe sur le rivage : le bâtiment à terre, les pontons dans l'eau"""
    a=phi*pi/180; t=M.Rotation(-TOUR,4,'Z')@V((x,y,0)); return lambda: ici(PORT.port(.1-a),tuple(t),a-TOUR)
PLANS|={k:(_port(*q),17.4,15.6,8.7,9.0) for k,q in {'port':(10,0,.2),'port-sud-est':(50,-.67,1.04),'port-est':(80,-.75,0),'port-nord-est':(130,-.67,-1.04),'port-nord':(170,0,-.2),'port-nord-ouest':(-130,.67,-1.04),'port-ouest':(-80,.75,0),'port-sud-ouest':(-50,.67,1.04)}.items()}
PLANS|={'orques/'+k:v for k,v in orques_bat.PLANS_ORQUES.items()}|{'mages/'+k:v for k,v in mages_bat.PLANS_MAGES.items()}|{'boreens/'+k:v for k,v in boreens_bat.PLANS_BOREENS.items()}
PLANS|={q+'/'+k:v for q in('solariens','orques','mages','boreens') for k,v in list(PLANS.items()) if k.startswith(('chantier','port')) and q+'/'+k not in PLANS}   # les mêmes travaux, en grès
import morts_bat, morts_bat2, morts_port; PLANS|={'morts/'+k:v for k,v in morts_bat.PLANS_MORTS.items()}   # (leurs matières se préparent avec eux)
import samourais_bat, samourais_bat2, samourais_port; PLANS|={'samourais/'+k:v for k,v in samourais_bat.PLANS_SAM.items()}
import ocelans_bat; PLANS|={'ocelans/'+k:v for k,v in ocelans_bat.PLANS_OCE.items()}   # (de même)
def masque(noms,mats):   # tout en noir, l'équipe en blanc : une image à part, sans lumière
    for m in list(bpy.data.materials):
        if not m.node_tree: continue
        t=m.node_tree; o=[q for q in t.nodes if q.type=='OUTPUT_MATERIAL']
        if not o: continue
        if m.name.startswith('sable.') : continue
        e=t.nodes.new('ShaderNodeEmission'); i=[q for q in t.nodes if q.type=='TEX_IMAGE' and q.image]
        if m.name.startswith('mod-') and i:   # un modèle du jeu : son étoffe bleue est peinte dans sa texture
            s=t.nodes.new('ShaderNodeSeparateColor'); s.mode='HSV'; L(t,i[0].outputs[0],s.inputs[0]); x=plage(t,s.outputs[0],.53,.56,0,1); y=plage(t,s.outputs[1],.45,.60,0,1); k=t.nodes.new('ShaderNodeMath'); k.operation='MULTIPLY'; L(t,x,k.inputs[0]); L(t,y,k.inputs[1]); L(t,k.outputs[0],e.inputs[0]); t.links.new(e.outputs[0],o[0].inputs[0]); continue
        c=1.0 if m in mats else 0.0; e.inputs[0].default_value=(c,c,c,1); t.links.new(e.outputs[0],o[0].inputs[0])
if __name__=='__main__':
    nom=sys.argv[1]; ech=int(sys.argv[2]) if len(sys.argv)>2 else 32; K=float(sys.argv[3]) if len(sys.argv)>3 else 3; fils=int(sys.argv[4]) if len(sys.argv)>4 else 2; import time; t0=time.time()
    matieres_batis(); matieres_vives(); nom.startswith('solariens/') and solariens.matieres_sol(); nom.startswith('orques/') and orques_bat.matieres_orq(); nom.startswith('mages/') and mages_bat.matieres_mag(); nom.startswith('boreens/') and boreens_bat.matieres_bor(); 'port' in nom and PORT.matieres_port(); sc=eclaire(ech,fils); sc.cycles.use_denoising=bool(os.environ.get('NET')); appoint(); cap=capteur(sc,30); f,l,h,ax,ay=PLANS[nom]; avant=set(bpy.data.objects); O=f(); ici(O,(0,0,0),TOUR); perdus=[o for o in bpy.context.scene.objects if o not in avant and o not in set(O)]; print('égarés',len(perdus),{o.name.split('.')[0] for o in perdus} or ''); [bpy.data.objects.remove(o) for o in perdus]; pxm=MONDE*K; L_,H_=round(l*pxm),round(h*pxm)
    camera_jeu(sc,L_,H_,ax*pxm,ay*pxm,pxm); d=f'{S}/sortie/batiments'; os.makedirs(os.path.dirname(f'{d}/{nom}'),exist_ok=True); sc.cycles.max_bounces=5; sc.render.filepath=f'{d}/{nom}.png'; import json,fcntl; v=open(d+'/.verrou','w'); fcntl.flock(v,fcntl.LOCK_EX); pj=d+'/plans.json'; q=json.load(open(pj)) if os.path.exists(pj) else {}; q[nom]=(L_,H_,ax*pxm,ay*pxm,pxm); json.dump(q,open(pj,'w')); v.close(); print('objets',len(O),'montage',round(time.time()-t0),'s',flush=True)
    bpy.ops.render.render(write_still=True); print('image',round(time.time()-t0),'s',flush=True)
    sc.cycles.use_denoising=False; masque(nom,X.equipe); sc.view_settings.view_transform='Raw'; sc.view_settings.look='None'; cap.hide_render=True; sc.cycles.samples=12; sc.cycles.max_bounces=0; sc.world.node_tree.nodes['Background'].inputs[1].default_value=0; sc.render.filepath=f'{d}/{nom}-equipe.png'; bpy.ops.render.render(write_still=True); print('FINI',nom,L_,H_,round(time.time()-t0),'s',flush=True)
