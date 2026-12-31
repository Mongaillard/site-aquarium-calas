# jungle2.py : la suite de l'armée des Océlans : le colosse à la masse de pierre, torse nu et peint, deux têtes de jaguar en pierre aux épaules.
from jungle import *; from jungle import _joint,_poids,_brode,_bro,_tour,_axe,_sep,_g
import os; import pierre_jaguar as PJ
from boreens3 import muscles_,sculpte_torse,normales_
from samourais import pan_s; from visages import place,INFO
def pochoir_(m,poses,f='jun-tatouage',force=.90,co=(.010,.008,.008)):
    """des motifs peints, posés sur le corps au repos : [(centre, normale, haut, demi-largeur, demi-hauteur, (u0,u1,v0,v1))] ; chacun n'imprime que la peau qui le regarde"""
    t=m.node_tree; p=principe(m); b=p.inputs['Base Color']; k=b.links[0].from_socket; use=plage(t,bruitr(t,34,4,rug=.75),.30,.52,.55,1.); g=t.nodes.new('ShaderNodeAttribute'); g.attribute_name='nrepos'; r=repos_(t)
    def vec(op,a,q):
        n=t.nodes.new('ShaderNodeVectorMath'); n.operation=op; L(t,a,n.inputs[0]); n.inputs[1].default_value=tuple(q); return n.outputs['Value'] if op=='DOT_PRODUCT' else n.outputs[0]
    for c,n,h,lx,ly,(u0,u1,v0,v1) in poses:
        n=nzv(np.array(n,float)); h=np.array(h,float); h=nzv(h-n*(h@n)); d=np.cross(h,n); q=vec('SUBTRACT',r,c); x=mth(t,'ADD',mth(t,'MULTIPLY',vec('DOT_PRODUCT',q,d),.5/lx),.5); y=mth(t,'ADD',mth(t,'MULTIPLY',vec('DOT_PRODUCT',q,h),.5/ly),.5)
        de=mth(t,'MULTIPLY',mth(t,'MULTIPLY',mth(t,'GREATER_THAN',x,0.),mth(t,'LESS_THAN',x,1.)),mth(t,'MULTIPLY',mth(t,'GREATER_THAN',y,0.),mth(t,'LESS_THAN',y,1.))); de=mth(t,'MULTIPLY',de,mth(t,'LESS_THAN',mth(t,'ABSOLUTE',vec('DOT_PRODUCT',q,n)),.13)); fa=plage(t,vec('DOT_PRODUCT',g.outputs['Vector'],n),.05,.25,0,1)
        v=uv_(t,mth(t,'ADD',mth(t,'MULTIPLY',x,u1-u0),u0),mth(t,'ADD',mth(t,'MULTIPLY',y,v1-v0),v0)); w=mth(t,'MULTIPLY',mth(t,'MULTIPLY',rgb_(t,image_(t,f+'-rel',v,True,True))[1],de),mth(t,'MULTIPLY',fa,mth(t,'MULTIPLY',use,force))); k=mixc(t,w,k,co)
    L(t,k,b); return m
def peinte_(m,co,n,larg,dec,f='jun-tatouage',force=.90,c_=(.010,.008,.008)):
    """la même peinture, enroulée autour d'un membre"""
    t=m.node_tree; p=principe(m); b=p.inputs['Base Color']; a,z=co(t); y=mth(t,'DIVIDE',mth(t,'SUBTRACT',z,dec),larg); v=uv_(t,mth(t,'MULTIPLY',a,n/(2*pi)),y); de=mth(t,'MULTIPLY',mth(t,'GREATER_THAN',y,0.),mth(t,'LESS_THAN',y,1.)); use=plage(t,bruitr(t,34,4,rug=.75),.30,.52,.55,1.)
    L(t,mixc(t,mth(t,'MULTIPLY',mth(t,'MULTIPLY',rgb_(t,image_(t,f+'-rel',v,True,True))[1],de),mth(t,'MULTIPLY',use,force)),b.links[0].from_socket,c_),b); return m
