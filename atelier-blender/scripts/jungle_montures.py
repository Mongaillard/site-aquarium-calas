# jungle_montures.py : les jaguars à la bataille. L'éclaireur : un jaguar seul, collier de jade et bandeau du camp ; le cavalier : le guerrier-jaguar en selle ; la tireuse : la chasseresse à la sarbacane, en selle.
# Le jaguar vient de jaguar.py, ses allures de celles du cheval (allures.py), les cavaliers de leurs propres fichiers : ils gardent leur tenue entière.
import mouvements3 as M3,harnais as HA,numpy as np
from boreens_betes import *
SELLE_J=dict(siege=(0,-.080,1.478),etrier=(.345,-.215,.710),garrot=(0,-.50,1.60))      # le creux de la selle, la semelle du pied gauche, le garrot
def en_selle():
    M3.SIEGE,M3.ETRIER,M3.GARROT=(np.array(SELLE_J[k],float) for k in('siege','etrier','garrot')); HA.ETRIER=M3.ETRIER
def monture_j(X):
    import jaguar as JG; from jungle import matieres_jungle; bleu=getattr(X,'bleu_j',None)
    if bleu is None: matieres_jungle(X)
    H=JG.jaguar_harnache(X); en_selle(); return H
def eclaireur_jaguar(X):
    """le jaguar seul : ni selle ni tapis"""
    import jaguar as JG,jaguar_harnais as JH; from jungle import matieres_jungle; matieres_jungle(X); matieres_monture(X); JH.matieres_harnais(X); H=JG.jaguar(X); return JG.nu(X,H,JH.collier_jade(H,X)+JG.bandeau(H,X))
def cavalier_j(X):
    """le guerrier-jaguar sur son jaguar"""
    from jungle_guerrier import guerrier_j; A=guerrier_j(X); O=A['O']; H=monture_j(X); return monte_(A,H,X,O)
def tireuse_j(X):
    """la chasseresse à la sarbacane sur son jaguar"""
    from jungle_chasse import chasseresse_j; A=chasseresse_j(X); O=A['O']; H=monture_j(X); return monte_(A,H,X,O)
