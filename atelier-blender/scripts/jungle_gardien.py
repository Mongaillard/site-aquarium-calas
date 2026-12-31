# jungle_gardien.py : le gardien de pierre des Océlans (sapeur) : un colosse de ruines que la mousse et le jade tiennent debout ; il abat les murs à coups de poing.
import bpy,os,hashlib; from jungle import *; from jungle import _joint; from jungle_taille import *; from humain import *; from humain import _descend; import gestes as G,gardien_forme as GF
FIN=bool(os.environ.get('PORTRAIT')); ICI=os.path.dirname(os.path.abspath(__file__))
def deplace(A,os_,d):
    """écarte une partie (bras, jambe) de tant, avec ses os"""
    N,B=A['N'],A['B']; fam=[n for n in N if n==os_ or _descend(B,n,os_)]; A['P']+=np.array(d)*A['W'][:,[N.index(n) for n in fam]].sum(1)[:,None]
    for n in fam: B[n][0]=np.array(B[n][0])+d; B[n][1]=np.array(B[n][1])+d
def charpente():
    """les proportions du colosse : épaules très larges, bras lourds, jambes courtes, pieds énormes"""
    A=anatomie(1.,1.,.2); B=A['B']
    for c,s in(('l',1),('r',-1)): grossir(A,'upperarm_'+c,1.14); grossir(A,'hand_'+c,1.95); deplace(A,'upperarm_'+c,(s*.184,0,-.030)); B['clavicle_'+c][1]=np.array(B['upperarm_'+c][0]); deplace(A,'thigh_'+c,(s*.072,0,0)); grossir(A,'thigh_'+c,.86); grossir(A,'foot_'+c,1.62)
    z=min(A['P'][A['I']['body'],2].min(),9); A['P'][:,2]-=z
    for n in B: B[n][0]=np.array(B[n][0],float)-[0,0,z]; B[n][1]=np.array(B[n][1],float)-[0,0,z]
    return A
POSE_=dict(main_l=('pend',15,2,16),main_r=('pend',15,2,16),doigts_l=(46,62,40),doigts_r=(46,62,40),epaule=0)      # les bras pendants où l'on sculpte
def articulations(C):
    """les articulations dans la pose de l'image (x, f, z), et de quoi ramener chaque bloc à la pose de repos"""
    D,ph=C.pose(dict(POSE_)); P=C.place(D,ph); f=lambda p:np.array((p[0],-p[1],p[2])); fd=lambda v:np.array((v[0],-v[1],v[2])); J={}; Dn=lambda n:D.get(n,np.eye(3)); bout=lambda n:P[n]+Dn(n)@(C.B[n][1]-C.B[n][0])
    for c in 'lr':
        m=C.main[c]; H=D['hand_'+c]; J[c]=dict(epaule=f(P['upperarm_'+c]),coude=f(P['lowerarm_'+c]),poignet=f(P['hand_'+c]),main=(fd(H@m['f']),fd(H@m['a']),fd(H@m['n']),float(m['L'])),doigts={f'{q}_0{i}':(f(P[f'{q}_0{i}_{c}']),f(P[f'{q}_0{i+1}_{c}']) if i<3 else f(bout(f'{q}_0{i}_{c}'))) for q in('index','middle','ring','pinky','thumb') for i in(1,2,3)},hanche=f(P['thigh_'+c]),genou=f(P['calf_'+c]),cheville=f(P['foot_'+c]),pointe=f(bout('ball_'+c)))
    return J,D,P
