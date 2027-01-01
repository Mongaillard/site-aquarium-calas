# decolle360.py <noms…> : les facettes collées d'un membre à l'autre, décollées.
# La peau d'un modèle est d'un seul tenant : là où une manche touchait la hanche quand on l'a coulée, une membrane s'étire
# dès que le bras se lève. Une étoffe ne s'allonge pas : une facette dont un côté double et prend plus de quatorze
# centimètres (pour un corps de deux mètres quarante) est une colle. On lui rend un seul maître : ses coins suivent tous le même bout de peau,
# des sommets neufs à la même place. Bras baissé rien ne change ; bras levé, la manche part avec le bras et la robe reste.
# OTE=1 : la colle s'en va tout à fait (une corne pendue au ceinturon, dont le lien ferait des miettes).
#   DOSSIER (jeu/assets/vue360) SEUIL=.14 FOIS=2.4 ; GESTES=attaque,marche (tous) ; repasser ensuite vue-360/allege.mjs (la version du lointain s'en va)
import sys,os,json,zlib,numpy as np
ICI=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,ICI); import regarde360 as R
D=os.environ.get('DOSSIER') or f'{ICI}/../../jeu/assets/vue360'; SEUIL=float(os.environ.get('SEUIL','.14')); FOIS=float(os.environ.get('FOIS','2.4')); GESTES=[g for g in os.environ.get('GESTES','').split(',') if g]
def brut(nom,r):
    """les sommets tels qu'ils sont écrits : places et points en entiers, attaches, parts et normales en octets ; les facettes"""
    o=np.frombuffer(zlib.decompress(open(f'{D}/{nom}.bin','rb').read()),np.uint8); n,m=r['n'],r['i']; C=[]
    for c in range(5): e=o[2*c*n:2*c*n+n].astype(np.int64)|(o[2*c*n+n:2*c*n+2*n].astype(np.int64)<<8); C.append(np.cumsum(np.where(e&1,-((e+1)>>1),e>>1)))
    return np.stack(C,1),o[10*n+3*m:10*n+3*m+11*n].reshape(11,n).T.copy()
def ecrit(nom,C,S,T):
    """comme convertit.py : les sommets dans l'ordre où les facettes s'en servent, chaque suite de nombres par écarts"""
    t=T.ravel(); u,un=np.unique(t,return_index=True); ordre=u[np.argsort(un)]; rang=np.empty(len(C),np.int64); rang[ordre]=np.arange(len(ordre)); C,S,t=C[ordre],S[ordre],rang[t]; n,m=len(C),len(t); b=[]
    for c in range(5): x=np.diff(C[:,c],prepend=0); z=np.where(x<0,-2*x-1,2*x); b+=[z&255,z>>8]
    h=np.maximum.accumulate(np.r_[-1,t[:-1]])+1; z=h-t; assert (z>=0).all(); b+=[z&255,(z>>8)&255,z>>16]+list(S.T)
    open(f'{D}/{nom}.bin','wb').write(zlib.compress(np.concatenate(b).astype(np.uint8).tobytes(),9)); return n,m
def decolle(nom,M):
    r=M[nom]; m=R.lit(nom,D); T=m['T'].copy(); n=len(m['P']); C,S=brut(nom,r); assert (C[:,0]==np.rint((m['P'][:,0]-r['min'][0])/(r['max'][0]-r['min'][0] or 1)*8191)).all()
    W=np.zeros((n,r['os'])); [np.add.at(W,(np.arange(n),m['at'][:,k]),m['pa'][:,k]) for k in range(4)]
    X=[R.pose(m,g,i)[0].astype('f4') for g,v in r['gestes'].items() if not GESTES or g in GESTES or g=='marche' for i in range(0,v[1],1 if v[1]<20 else 2)]; X=np.stack(X)
    taille=max(1,float(np.ptp(m['P'][:,1]))/2.4); cotes=lambda Y,t:np.stack([np.linalg.norm(Y[:,t[:,a]]-Y[:,t[:,(a+1)%3]],axis=-1) for a in range(3)],-1)
    def juge(Y,t): l=cotes(Y,t); b=np.percentile(l,20,axis=0); return (l-b>SEUIL*taille)&(l>FOIS*b),l,b
    k,l,b=juge(X,T); dif=np.stack([np.abs(W[T[:,a]]-W[T[:,(a+1)%3]]).sum(1) for a in range(3)],1); F=np.nonzero((k&(dif>.5)).any((0,2)))[0]
    if not len(F): return 0,0
    if os.environ.get('OTE'): T=np.delete(T,F,0); r['n'],r['i']=ecrit(nom,C,S,T); r.pop('loin',None); return len(F),r['n']-n
    neuf={}; CC,SS=[C],[S]; total=n; varie=np.ptp(l,axis=0)
    for f in F:
        a=int(varie[f].argmin()); p,q=T[f,a],T[f,(a+1)%3]; z=(a+2)%3; c=T[f,z]; sol=varie[f,a]>SEUIL*taille            # (p et q vont ensemble ; c est de l'autre côté)
        pres=lambda v,l_:min(l_,key=lambda w:np.abs(m['P'][w]-m['P'][v]).sum())
        for coin,maitre in [(z,pres(c,(p,q)))]+([((a+1)%3,p)] if sol else []):
            if sol: maitre=p
            v=int(T[f,coin]); cle=(v,int(maitre))
            if cle not in neuf: s=S[v].copy(); s[:8]=S[maitre][:8]; CC.append(C[v][None]); SS.append(s[None]); neuf[cle]=total; total+=1
            T[f,coin]=neuf[cle]
    nn,mm=ecrit(nom,np.concatenate(CC),np.concatenate(SS),T); r['n'],r['i']=nn,mm; r.pop('loin',None); return len(F),nn-n
if __name__=='__main__':
    M=json.load(open(f'{D}/modeles.json'))
    for nom in sys.argv[1:]: print(nom,'%d facettes décollées, %d sommets de plus'%decolle(nom,M),flush=True)
    open(f'{D}/modeles.json','w').write(json.dumps(M,separators=(',',':'),ensure_ascii=False))
