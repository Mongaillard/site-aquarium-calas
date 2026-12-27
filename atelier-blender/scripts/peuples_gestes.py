# peuples_gestes.py : les gestes des orques et des mages. Une troupe reprend les gestes de l'Atlante du même rôle, avec son corps, sa taille et son allure.
import mouvements5 as MV
T_=MV.TROUPES
def comme(base,corps,**k): return {**T_[base],'corps':corps,'base':T_[base].get('base',base),**k}
T_.update({'orc-cogneur':comme('milicien','cogneur',echelle=1.10),
 'mage-mage':comme('pretresse','mage',portrait=(MV._R0,(1.50,.80,16,6)))})
